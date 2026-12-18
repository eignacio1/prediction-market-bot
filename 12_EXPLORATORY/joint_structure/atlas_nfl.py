"""W161.4 item 1, NFL (data-supported subset): realised vs the player layer's implied dependence, REG games of 2022-2025 (all before the 2026-11-06 floor).
The layer (nfl_engine/player_layer.py, frozen artifact models/nfl_player_layer_v1.json) draws each player stat as an independent NegBin GIVEN the game's (own, opp) points,
so every dependence between two players of one team passes through the game draw alone (flags teammate_residual_correlation_unmodelled, same_player_cross_stat_unmodelled).
Draws side here = that exact conditional model (StatModel.mu + alpha) on a PROXY board: margin ~ N(spread_line, 13.5), total ~ N(total_line, 13.0), points integer >= 0 (the real board,
board_v2, is not run: no market quote history for it locally) and a trailing-8-game mean as the rate (the layer's shrunk recency rate is not rebuilt). Both are flagged; they set levels,
not the question asked here (is there a teammate dependence the game draw cannot carry?). PASSYDS / RECYDS / RSHYDS are DISABLED in the artifact (gate failed): measured, not priced.
Players are picked from PRIOR games only (QB: most attempts last game; WR1: highest trailing receiving yards, WR/TE; RB1: highest trailing carries). Run: PYTHONPATH=src python3 atlas_nfl.py <passyds_cache dir> [--out json]"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO / "src")]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A
from prediction_market_bot.nfl_engine import player_layer as PLY

SEASONS = (2022, 2023, 2024, 2025)
STATC = {"PASSATT": "attempts", "PASSCOMP": "completions", "REC": "receptions", "RSHATT": "carries", "PASSYDS": "passing_yards", "RECYDS": "receiving_yards", "RSHYDS": "rushing_yards"}
TRAIL = 8


PASS_STATS = {("QB", "PASSATT"), ("QB", "PASSCOMP"), ("QB", "PASSYDS"), ("WR1", "REC"), ("WR1", "RECYDS")}


def run(cache, n=3000, n_boot=1000, seasons=SEASONS, s_pass=0.0):
    """``s_pass`` > 0: one log-normal (mean one) passing-volume factor per team-game, shared by the QB's attempts / completions / yards and the receiver's catches / yards."""
    brier = defaultdict(list)
    cache = Path(cache)
    layer = PLY.load_frozen(REPO / "models")
    g = pd.read_parquet(cache / "games.parquet")
    g = g[g.season.isin(seasons) & (g.game_type == "REG")]
    w = pd.concat([pd.read_parquet(cache / f"w{s}.parquet", columns=["player_id", "player_name", "position", "season", "season_type", "week", "team", "game_id"] + list(STATC.values())) for s in SEASONS])
    w = w[w.season_type == "REG"].copy()
    w["t"] = w.season * 100 + w.week
    w = w.sort_values("t")
    by_team = {k: d for k, d in w.groupby("team")}
    hist = {}
    for pid, d in w.groupby("player_id"):
        hist[pid] = d
    rng = np.random.default_rng(0)
    units, used = [], 0
    for r in g.itertuples():
        t = r.season * 100 + r.week
        rows = []
        for team, side in ((r.home_team, "home"), (r.away_team, "away")):
            td = by_team.get(team)
            if td is None:
                continue
            prior = td[td.t < t]
            if prior.empty:
                continue
            last_t = prior.t.max()
            qbp = prior[(prior.position == "QB") & (prior.t == last_t)].sort_values("attempts", ascending=False)
            pw = prior[prior.t >= prior.t.unique()[-TRAIL:].min()] if prior.t.nunique() >= 1 else prior
            wr = pw[pw.position.isin(["WR", "TE"])].groupby("player_id").receiving_yards.mean().sort_values(ascending=False)
            rb = pw[pw.position.isin(["RB", "FB"])].groupby("player_id").carries.mean().sort_values(ascending=False)
            if qbp.empty or wr.empty or rb.empty:
                continue
            ids = dict(QB=qbp.iloc[0].player_id, WR1=wr.index[0], RB1=rb.index[0])
            cur = w[(w.t == t) & (w.team == team)].set_index("player_id")
            got = {}
            ok = True
            for role, pid in ids.items():
                if pid not in cur.index:
                    ok = False
                    break
                hp = hist[pid]
                hp = hp[hp.t < t].tail(TRAIL)
                if len(hp) < 3:
                    ok = False
                    break
                got[role] = (cur.loc[pid], {s: float(hp[c].mean()) for s, c in STATC.items()})
            if ok:
                rows.append((side, got))
        if not rows:
            continue
        mu_m, mu_t = float(r.spread_line), float(r.total_line)
        m = rng.normal(mu_m, 13.5, n)
        tot = np.maximum(rng.normal(mu_t, 13.0, n), 10.0)
        hp_, ap_ = np.maximum(np.rint((tot + m) / 2), 0), np.maximum(np.rint((tot - m) / 2), 0)
        for side, got in rows:
            own, opp = (hp_, ap_) if side == "home" else (ap_, hp_)
            real_own = float(r.home_score if side == "home" else r.away_score)
            real_opp = float(r.away_score if side == "home" else r.home_score)
            dr, rl = {}, {}
            z = np.exp(s_pass * rng.standard_normal(n) - 0.5 * s_pass ** 2) if s_pass > 0 else 1.0
            for role, (cur, rates) in got.items():
                for s, c in STATC.items():
                    sm = layer.stats[s]
                    mu = sm.mu(max(rates[s], 0.0), own, opp) * (z if (role, s) in PASS_STATS else 1.0)
                    dr[(role, s)] = rng.negative_binomial(1.0 / sm.alpha, 1.0 / (1.0 + sm.alpha * mu)).astype(float)
                    rl[(role, s)] = float(cur[c])
                    if (role, s) in PASS_STATS:
                        k0 = int(round(dr[(role, s)].mean()))
                        for o in (-2, 0, 2) if s in ("PASSATT", "PASSCOMP", "REC") else (-20, 0, 20):
                            kk = max(1, k0 + o)
                            brier[(role, s)].append(((min(max(float(np.mean(dr[(role, s)] >= kk)), 1e-4), 1 - 1e-4)) - float(rl[(role, s)] >= kk)) ** 2)
            dr["own"], rl["own"] = own, real_own
            dr["margin"], rl["margin"] = own - opp, real_own - real_opp
            gid = r.game_id
            rr = lambda x: max(1, int(round(float(x.mean()))))

            def unit(pair, a, b):
                xd, yd = dr[a], dr[b]
                kx, ky = rr(xd), rr(yd)
                u = A.make_unit(pair, gid, xd, yd, rl[a], rl[b], xd >= kx, yd >= ky, rng, None, f"{side}", rl[a] >= kx, rl[b] >= ky)
                if u: units.append(u)
            unit("QB_att_x_WR1_rec", ("QB", "PASSATT"), ("WR1", "REC"))
            unit("QB_comp_x_WR1_rec", ("QB", "PASSCOMP"), ("WR1", "REC"))
            unit("QB_passyds_x_WR1_recyds_[layer_disabled]", ("QB", "PASSYDS"), ("WR1", "RECYDS"))
            unit("QB_att_x_RB1_carries", ("QB", "PASSATT"), ("RB1", "RSHATT"))
            unit("RB1_carries_x_margin", ("RB1", "RSHATT"), "margin")
            unit("QB_att_x_own_points", ("QB", "PASSATT"), "own")
            unit("WR1_rec_x_own_points", ("WR1", "REC"), "own")
            unit("RB1_carries_x_own_points", ("RB1", "RSHATT"), "own")
            used += 1
    return dict(n_team_games=used, s_pass=s_pass, marginal_brier={f"{k[0]}_{k[1]}": float(np.mean(v)) for k, v in brier.items()}, pairs=A.summarize(units, n_boot),
                flags=dict(board="proxy N(spread_line,13.5) x N(total_line,13.0)", rate="trailing-8 mean, not the layer's shrunk rate", seasons=list(SEASONS)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cache"); ap.add_argument("--out"); ap.add_argument("--seasons", default="2022,2023,2024,2025"); ap.add_argument("--s_pass", type=float, default=0.0)
    a = ap.parse_args()
    r = run(a.cache, seasons=tuple(int(x) for x in a.seasons.split(",")), s_pass=a.s_pass)
    for k, v in r["pairs"].items():
        print(f"{k:44s} n={v['n_units']:5d} real={v['rho_real']:+.3f}[{v['rho_real_lo90']:+.3f},{v['rho_real_hi90']:+.3f}] draws={v['rho_draws']:+.3f} gap={v['gap']:+.3f}[{v['gap_lo90']:+.3f},{v['gap_hi90']:+.3f}] impact_c={v['price_impact_c']:.2f} liftErr_c={v.get('parlay_lift_err_c', float('nan')):+.2f}")
    if a.out: safe_out(a.out).write_text(json.dumps(r, indent=1, default=float))
