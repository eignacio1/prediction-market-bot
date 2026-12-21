"""W166.2 item 2: NFL same-game dependence atlas, 2025 + 2026 to date (REG, every game with a final score; the layer was fitted on 2019-24, so all of it is out of sample).
Realised vs the player layer's draws, game-clustered, same machinery as W161.4 (12_EXPLORATORY/joint_structure/atlas_lib.py: normal-score correlation, PIT inside the game's own draws).
Draws = the frozen layer's conditional model (nfl_player_layer_v1 StatModel.mu + alpha, the layer's own shrunk recency rate from add_rates) on a PROXY board: margin ~ N(spread_line, 13.5),
total ~ N(total_line, 13.0), integer points. Not the live board_v3 and no player-level rung anchoring: the rung anchor moves LEVELS, and this statistic reads the draws' own marginals (PIT), so a level
shift moves neither side; the dependence is what is compared. Flagged in RESULT. Roles come from the team's PRIOR game roster (QB: top prior attempts rate; WR1: top receiving-yards rate among WR/TE;
RB1: top carries rate among RB/FB); a role player who does not play is dropped (the layer prices a leg only for a rostered player; W161.4 did the same).
Anytime TD = rushing + receiving TD >= 1 for the role player. Margin / own points are the player's team's.
Run: PYTHONPATH=src python3 atlas.py <passyds_cache dir> --out result_atlas.json [--sel 2025] [--version w166_2_nfl_a]"""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO / "src"), str(HERE.parent / "joint_structure"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
import atlas_lib as A  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PLY  # noqa: E402

HIST = (2022, 2023, 2024, 2025, 2026)
STATS_USED = ("PASSATT", "PASSCOMP", "PASSYDS", "REC", "RECYDS", "RSHATT", "RSHYDS", "TD")
COLS = ["player_id", "player_name", "position", "position_group", "season", "season_type", "week", "team", "game_id",
        "attempts", "completions", "passing_yards", "carries", "rushing_yards", "receptions", "receiving_yards", "rushing_tds", "receiving_tds", "passing_tds", "passing_interceptions"]
SIG_M, SIG_T = 13.5, 13.0

PAIRS = {  # name: (role_a, stat_a, role_b, stat_b); "own"/"margin" are team points / margin
    "QB_passyds_x_WR1_recyds": (("QB", "PASSYDS"), ("WR1", "RECYDS")),
    "WR1_recyds_x_team_total": (("WR1", "RECYDS"), "own"),
    "WR1_rec_x_WR1_recyds_(same_player)": (("WR1", "REC"), ("WR1", "RECYDS")),
    "RB1_rushyds_x_margin": (("RB1", "RSHYDS"), "margin"),
    "RB1_anytime_td_x_team_total": (("RB1", "TD"), "own"),
    "WR1_anytime_td_x_team_total": (("WR1", "TD"), "own"),
    "QB_att_x_WR1_rec": (("QB", "PASSATT"), ("WR1", "REC")),
    "QB_comp_x_WR1_rec": (("QB", "PASSCOMP"), ("WR1", "REC")),
    "QB_passyds_x_team_total": (("QB", "PASSYDS"), "own"),
    "RB1_carries_x_margin": (("RB1", "RSHATT"), "margin"),
}


def load(cache):
    layer = PLY.load_frozen(REPO / "models")
    w = PLY.load_week_stats(Path(cache), range(HIST[0], HIST[-1] + 1), columns=tuple(COLS))
    w = PLY.add_rates(w, layer.priors)
    w["t"] = w.season * 100 + w.week
    g = pd.read_parquet(Path(cache) / "games.parquet")
    g = g[(g.game_type == "REG") & g.season.isin((2025, 2026)) & g.home_score.notna()].sort_values(["season", "week"])
    return layer, w, g


def roles(prior, cur):
    """Role players from the team's most recent prior game, kept only if they played this game (current row carries their pre-game rates)."""
    last = prior[prior.t == prior.t.max()]
    out = {}
    q = last[last.position == "QB"].sort_values("rate_PASSATT", ascending=False)
    wr = last[last.position.isin(["WR", "TE"])].sort_values("rate_RECYDS", ascending=False)
    rb = last[last.position.isin(["RB", "FB"])].sort_values("rate_RSHATT", ascending=False)
    for role, d in (("QB", q), ("WR1", wr), ("RB1", rb)):
        if d.empty:
            return None
        pid = d.iloc[0].player_id
        c = cur[cur.player_id == pid]
        if c.empty or int(c.iloc[0].n_prior) < PLY.MIN_PRIOR:
            return None
        out[role] = c.iloc[0]
    return out


def team_games(layer, w, g, n=4000, seed=0, spec=None):
    """Yield one record per (game, team side): draws of every used stat, realised values, own / margin."""
    rng = np.random.default_rng(seed)
    byt = {k: d for k, d in w.groupby("team")}
    for r in g.itertuples():
        t = r.season * 100 + r.week
        mu_m, mu_t = float(r.spread_line), float(r.total_line)
        m = rng.normal(mu_m, SIG_M, n)
        tot = np.maximum(rng.normal(mu_t, SIG_T, n), 10.0)
        hp, ap = np.maximum(np.rint((tot + m) / 2), 0), np.maximum(np.rint((tot - m) / 2), 0)
        for team, side in ((r.home_team, "home"), (r.away_team, "away")):
            td = byt.get(team)
            if td is None:
                continue
            prior, cur = td[td.t < t], td[td.t == t]
            if prior.empty or cur.empty:
                continue
            ro = roles(prior, cur)
            if ro is None:
                continue
            own, opp = (hp, ap) if side == "home" else (ap, hp)
            ro_own = float(r.home_score if side == "home" else r.away_score)
            ro_opp = float(r.away_score if side == "home" else r.home_score)
            dr, rl = {}, {}
            ctr = (float((own - opp).mean()), float((own + opp).mean()))
            zt = np.exp(spec["s_team"] * rng.standard_normal(n) - 0.5 * spec["s_team"] ** 2) if spec else 1.0
            for role, row in ro.items():
                zp = np.exp(spec["s_player"] * rng.standard_normal(n) - 0.5 * spec["s_player"] ** 2) if spec else 1.0
                for s in STATS_USED:
                    mu, alpha = PLY.joint_v2_mu_alpha(layer, s, float(row["rate_" + s]), own, opp, spec, zt, zp, ctr if spec else None)
                    dr[(role, s)] = rng.negative_binomial(1.0 / alpha, 1.0 / (1.0 + alpha * mu)).astype(float)
                    y = {"PASSATT": "attempts", "PASSCOMP": "completions", "PASSYDS": "passing_yards", "REC": "receptions", "RECYDS": "receiving_yards",
                         "RSHATT": "carries", "RSHYDS": "rushing_yards"}.get(s)
                    rl[(role, s)] = float(max(row[y], 0)) if y else float(row["rushing_tds"] + row["receiving_tds"])
            dr["own"], rl["own"] = own, ro_own
            dr["margin"], rl["margin"] = own - opp, ro_own - ro_opp
            yield dict(gid=r.game_id, season=int(r.season), week=int(r.week), side=side, dr=dr, rl=rl)


def leg(x, s):
    """The typical parlay leg for a stat: >= the rounded mean (>= 1 for TD / win)."""
    if s == "TD":
        return 1
    return max(1, int(round(float(x.mean()))))


def units_of(tg, pairs=PAIRS):
    rng = np.random.default_rng(1)
    for rec in tg:
        dr, rl = rec["dr"], rec["rl"]
        for name, (a, b) in pairs.items():
            xd, yd = dr[a], dr[b]
            sa = a[1] if isinstance(a, tuple) else None
            sb = b[1] if isinstance(b, tuple) else None
            ka = leg(xd, sa) if sa else (max(1, int(round(float(xd.mean())))) if b == "own" or a == "own" else 1)
            kb = leg(yd, sb) if sb else (1 if b == "margin" else max(1, int(round(float(yd.mean())))))
            u = A.make_unit(name, rec["gid"], xd, yd, rl[a], rl[b], xd >= ka, yd >= kb, rng, None, f"{rec['season']}-{rec['week']}", rl[a] >= ka, rl[b] >= kb)
            if u:
                u.update(season=rec["season"], week=rec["week"])
                yield u


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cache"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    layer, w, g = load(a.cache)
    tgs = list(team_games(layer, w, g))     # base layer (spec None)
    us = list(units_of(tgs))
    res = dict(n_team_games=len(tgs), seasons={2025: sum(t["season"] == 2025 for t in tgs), 2026: sum(t["season"] == 2026 for t in tgs)}, max_week_2026=int(g[g.season == 2026].week.max()),
               pairs=A.summarize(us, 1000))
    for k, v in res["pairs"].items():
        print(f"{k:38s} n={v['n_units']:4d} real={v['rho_real']:+.3f}[{v['rho_real_lo90']:+.3f},{v['rho_real_hi90']:+.3f}] draws={v['rho_draws']:+.3f} gap={v['gap']:+.3f} impact_c={v['price_impact_c']:.2f} liftErr_c={v.get('parlay_lift_err_c', float('nan')):+.2f}")
    safe_out(a.out).write_text(json.dumps(res, indent=1, default=float))
