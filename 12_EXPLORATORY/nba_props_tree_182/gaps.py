"""W182.1 add-on B, C, D: where our NBA prop price is wrong, whether our players add up to our own team price, threes.
Description only. Usage: gaps.py --prices <prices.json> --store <raw store>   -> GAPS.json, causes.csv, distance.csv,
team_games.csv beside this file."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "src")]
import analyze  # noqa: E402
import build  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import props_v2 as V  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

STATS = ("points", "rebounds", "assists", "threes")
SEASON_TABLE = HERE.parent / "nba_joined_run" / "season_table.csv.gz"
NBLOCKS = 6


def price(mean, size, strike):
    return np.array([V.at_least(float(m), float(k), int(s + 0.5)) if m > 0 else 0.0 for m, k, s in zip(mean, size, strike)])


def implied_mean(mid, size, strike):
    """The mean our own distribution needs to give Kalshi's middle."""
    out = []
    for p, k, s in zip(mid, size, strike):
        lo, hi = 1e-3, 90.0
        for _ in range(40):
            mu = (lo + hi) / 2
            lo, hi = (mu, hi) if V.at_least(mu, float(k), int(s + 0.5)) < p else (lo, mu)
        out.append((lo + hi) / 2)
    return np.array(out)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else None


def diff_ci(values, games):
    by = {}
    for v, g in zip(values, games):
        by.setdefault(g, []).append(float(v))
    return list(cluster_bootstrap(by))


# ── B ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def miss_split(d):
    out = {}
    for s, g in [("all", d)] + list(d.groupby("stat")):
        mins = (g.min_played - g.min_exp) * g.rate_exp
        rate = (g.rate_real - g.rate_exp) * g.min_played
        tot = mins + rate                                                   # = actual - mean_exp
        v = float(np.mean(tot ** 2))
        km = g.mean_k - g.mean_exp                                          # what Kalshi moved off our mean
        x = np.column_stack([np.ones(len(g)), mins, rate])
        coef = np.linalg.lstsq(x, km.to_numpy(), rcond=None)[0]
        out[s] = dict(n=len(g), rms_miss=rms(tot), rms_minutes_part=rms(mins), rms_rate_part=rms(rate),
                      share_minutes=float(np.mean(mins * tot) / v), share_rate=float(np.mean(rate * tot) / v),
                      bias_minutes=float(mins.mean()), bias_rate=float(rate.mean()),
                      rms_kalshi_mean_miss=rms(g.actual - g.mean_k),
                      kalshi_sees_of_our_minutes_miss=float(coef[1]), kalshi_sees_of_our_rate_miss=float(coef[2]))
    return out


def distance(d):
    keys = {"stat": d.stat, "role": d.role, "minutes_band": d.min_band, "star_out": d.stars_out > 0, "b2b": d.b2b,
            "month": d.date.str[:7], "kalshi_spread": d.spread_band, "season_type": d.season_type}
    rows = []
    for name, key in keys.items():
        for k, g in d.groupby(key, observed=True):
            rows.append(dict(cut=name, value=str(k), rows=len(g), games=g.game.nunique(),
                             rms_to_mid=rms(g.v2 - g.mid240), ours_minus_mid=float((g.v2 - g.mid240).mean()),
                             over_rate=float(g.over.mean()), ours=float(g.v2.mean()), mid=float(g.mid240.mean()),
                             brier_ours=float(g.b_ours.mean()), brier_mid240=float(g.b_mid.mean()),
                             brier_mid30=float(((g.mid30 - g.over) ** 2).mean()),
                             **dict(zip(("ours_minus_mid_brier", "lo", "hi"), diff_ci(g.b_ours - g.b_mid, g.game)))))
    return pd.DataFrame(rows)


def ratios(train):
    """(minutes ratio, rate ratio by stat) of what happened to what we expected."""
    one = train.drop_duplicates(["game", "player"])
    cm = one.min_played.sum() / one.min_exp.sum()
    cr = {s: g.actual.sum() / (g.rate_exp * g.min_played).sum() for s, g in train.groupby("stat")}
    return float(cm), cr


def held_out_fix(d, seg, base):
    """Mean for rows in seg scaled by the segment's own minutes and rate ratios, learned on the other date blocks."""
    mean = base.copy()
    b = d.assign(mean_exp=base, rate_exp=base / d.min_exp)
    for k in range(NBLOCKS):
        train, test = b[seg & (d.block != k)], (seg & (d.block == k)).to_numpy()
        if len(train) < 60 or not test.any():
            continue
        cm, cr = ratios(train)
        mean[test] = base[test] * cm * d.stat[test].map(cr).fillna(1.0).to_numpy()
    return mean


def recalibrated(d, p):
    """Logit a + b·logit(price) by stat, learned on the other date blocks: is the price too sure or not sure enough."""
    z = np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
    out, slopes = p.copy(), {}
    for s in STATS:
        here = (d.stat == s).to_numpy()
        for k in [None] + list(range(NBLOCKS)):
            train = here if k is None else here & (d.block != k).to_numpy()
            x = np.column_stack([np.ones(train.sum()), z[train]])
            y, beta = d.over.to_numpy()[train], np.zeros(2)
            for _ in range(30):
                mu = 1 / (1 + np.exp(-x @ beta))
                beta += np.linalg.solve(x.T @ (x * (mu * (1 - mu))[:, None]), x.T @ (y - mu))
            if k is None:
                slopes[s] = [float(beta[0]), float(beta[1])]
            else:
                test = here & (d.block == k).to_numpy()
                out[test] = 1 / (1 + np.exp(-(beta[0] + beta[1] * z[test])))
    return out, slopes


CAUSES = [  # name, rows (pre-game conditions only), the change it points to
    ("back after missed games", lambda d: d.games_missed >= 1, "minutes and rate after an absence: a ramp term by games missed"),
    ("minutes rising (last five 3+ over season)", lambda d: d.last5 - d.role_min >= 3, "weight recent minutes more"),
    ("minutes falling (last five 3+ under season)", lambda d: d.last5 - d.role_min <= -3, "weight recent minutes more"),
    ("star teammate out", lambda d: d.stars_out > 0, "who takes the minutes and shots when a star sits"),
    ("heavy team minutes missing", lambda d: d.vac_min >= d.vac_min.quantile(.75), "redistribute every absence, not stars only"),
    ("short history (under 10 games)", lambda d: d.games_n < 10, "stronger prior from last season and draft / contract role"),
    ("back-to-back", lambda d: d.b2b, "rest term in minutes"),
    ("starters (28+ a game)", lambda d: d.role_min >= 28, "starter minutes model (foul, blowout, rest)"),
    ("rotation (18 to 28)", lambda d: (d.role_min >= 18) & (d.role_min < 28), "rotation minutes model from lineups"),
    ("bench (under 18)", lambda d: d.role_min < 18, "bench minutes model: who is in the rotation tonight"),
    ("lopsided game expected (10+)", lambda d: d.eng_margin.abs() >= 10, "minutes depend on the expected margin"),
    ("playoffs", lambda d: d.season_type.isin(["playoffs", "play-in"]), "playoff rotation minutes and pace"),
    ("wide Kalshi spread (6c+)", lambda d: d.spread240 >= .06, "none in the model: thin market, read with care"),
    ("points", lambda d: d.stat == "points", "points: usage and shot volume"),
    ("rebounds", lambda d: d.stat == "rebounds", "rebounds: chances from both teams' shots"),
    ("assists", lambda d: d.stat == "assists", "assists: who handles the ball tonight"),
    ("threes", lambda d: d.stat == "threes", "threes: attempts first, then accuracy (section D)"),
]


def causes(d, team, store):
    """One row per cause. Units: Brier x 10,000 per judged quote (lower Brier is nearer the results).
    distance_share: of our whole squared distance to Kalshi's middle, the part on these rows. ours_minus_kalshi: our
    Brier minus Kalshi's inside the group. gain: held-out gain over ALL quotes from the simple fix, learned on the other
    date blocks, against our price as it stands (not on top of another fix). distance_cut: how much the same fix shrinks our squared distance to Kalshi over all quotes."""
    pts = 1e4 / len(d)
    brier = lambda p: float(((p - d.over) ** 2).sum()) * pts
    sq = lambda p: float(((p - d.mid240) ** 2).sum())
    base_sq = sq(d.v2)
    mean0 = d.mean_exp.to_numpy()
    level = held_out_fix(d, pd.Series(True, index=d.index), mean0)
    p_level = price(level, d.nb_size, d.strike)
    p_raw = price(mean0, d.nb_size, d.strike)
    assert np.abs(p_raw - d.v2).max() < 1e-4, "our price is not rebuilt from mean and size (the file keeps mean to 4 places)"
    p_cal, slopes = recalibrated(d, p_raw)
    excess = lambda seg: float((d.b_ours - d.b_mid)[seg].mean()) * 1e4
    everyone = pd.Series(True, index=d.index)

    def interval(p):
        """90% interval of the gain, games drawn whole."""
        x = (((d.v2 - d.over) ** 2) - (p - d.over) ** 2) * 1e4
        g = x.groupby(d.game).agg(["sum", "count"]).to_numpy()
        draws = np.random.default_rng(182).integers(0, len(g), (2000, len(g)))
        boot = g[draws, 0].sum(1) / g[draws, 1].sum(1)
        return dict(gain_lo=float(np.quantile(boot, .05)), gain_hi=float(np.quantile(boot, .95)))

    row = lambda name, seg, gain, cut, change, **k: dict(cause=name, rows=int(seg.sum()),
                                                        distance_share=float(((d.v2 - d.mid240) ** 2)[seg].sum()) / base_sq,
                                                        ours_minus_kalshi=excess(seg), gain=gain, distance_cut=cut,
                                                        change=change, **k)
    rows = [row("level: mean too high or low, every row, by stat", everyone, brier(d.v2) - brier(p_level),
                1 - sq(p_level) / base_sq, "rescale minutes and rate by stat", **interval(p_level)),
            row("shape: price too sure or not sure enough", everyone, brier(d.v2) - brier(p_cal),
                (base_sq - sq(p_cal)) / base_sq, "widen the count distribution by the fitted logit slope", **interval(p_cal))]
    for name, pick, change in CAUSES:
        seg = pick(d)
        if not seg.sum():
            continue
        fixed = held_out_fix(d, seg, mean0)
        moved = seg.to_numpy()
        p_fix = p_raw.copy()
        p_fix[moved] = price(fixed[moved], d.nb_size[moved], d.strike[moved])
        g = d[seg]
        rows.append(row(name, seg, brier(d.v2) - brier(p_fix), (base_sq - sq(p_fix)) / base_sq, change,
                        minutes_bias=float((g.min_played - g.min_exp).mean()),
                        rate_bias_pct=float(g.actual.sum() / (g.rate_exp * g.min_played).sum() - 1),
                        rms_to_mid=rms(g.v2 - g.mid240), **interval(p_fix)))
    # C: each team's players scaled, before the game, to 240 minutes and to our own team price
    key = pd.MultiIndex.from_frame(d[["game", "team"]])
    by = team.set_index(["game", "tri"])
    for name, factor, change in (("team sum: minutes scaled to 240", 240 / by.minutes, "players in a team add to 240 minutes"),
                                 ("team sum: points scaled to our team price", by.team / by.ours,
                                  "players in a team add to the team price")):
        f = factor.reindex(key).fillna(1.0).to_numpy()
        p = price(mean0 * f, d.nb_size, d.strike)
        rows.append(row(name, everyone, brier(d.v2) - brier(p), (base_sq - sq(p)) / base_sq, change, **interval(p)))
    # D: threes mean moved by the three things results and Kalshi both see, fitted on the other date blocks
    h = d[["game", "player"]].merge(three_history(store), on=["game", "player"], how="left")
    feats = np.column_stack([np.ones(len(d)), (h.att_rate_last5 - h.att_rate).fillna(0),
                             (h.pct_season_raw - h.pct).fillna(0), (d.stars_out > 0).astype(float)])
    is3 = (d.stat == "threes").to_numpy()
    mean = mean0.copy()
    for k in range(NBLOCKS):
        fit, test = is3 & (d.block != k).to_numpy(), is3 & (d.block == k).to_numpy()
        beta = np.linalg.lstsq(feats[fit], (d.actual - mean0).to_numpy()[fit], rcond=None)[0]
        mean[test] = np.maximum(mean0[test] + feats[test] @ beta, 0.05)
    p = price(mean, d.nb_size, d.strike)
    rows.append(row("threes: recent tries, hot accuracy, star out", d.stat == "threes", brier(d.v2) - brier(p),
                    (base_sq - sq(p)) / base_sq, "add recent tries, shrink accuracy harder, cut the star-out boost", **interval(p)))
    ceil = {}
    for name, mean in (("minutes known", d.rate_exp * d.min_played), ("rate known", d.rate_real * d.min_exp),
                       ("Kalshi mean", d.mean_k)):
        p = price(mean, d.nb_size, d.strike)
        ceil[name] = dict(gain=brier(d.v2) - brier(p), distance_cut=1 - sq(p) / base_sq)
    return pd.DataFrame(rows), ceil, slopes


# ── C ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def team_sums(roster, store):
    b = pd.read_parquet(store / "player_box" / "player_box_2026.parquet", columns=["game_id", "team_id", "team_tricode", "person_id", "minutes",
                                                                                   "points"])
    b["game"] = b.game_id.astype(str).str.lstrip("0")
    scored = {(g, p): x for g, p, x in zip(b.game, b.person_id, b.points)}
    actual = b.groupby(["game", "team_id"], as_index=False).agg(actual=("points", "sum"), tri=("team_tricode", "first"))
    r = pd.DataFrame(roster)
    r = r[~r.listed_out]
    on_court = {(g, p) for g, p, m in zip(b.game, b.person_id, b.minutes.map(build.minutes)) if m > 0}
    r = r.assign(got=[scored.get((g, p), 0) for g, p in zip(r.game, r.player)],
                 absent=[(g, p) not in on_court for g, p in zip(r.game, r.player)])
    r["absent_min"] = r.min_exp * r.absent
    ours = r.groupby(["game", "team_id"], as_index=False).agg(ours=("points", "sum"), minutes=("min_exp", "sum"),
                                                               players=("player", "size"), counted_scored=("got", "sum"),
                                                               absent=("absent", "sum"), absent_min=("absent_min", "sum"))
    s = pd.read_csv(SEASON_TABLE, dtype={"game_id": str, "season": str})
    s = s[s.season == "2026"].assign(game=lambda x: x.game_id.str.lstrip("0"))
    sides = pd.concat([s.assign(tri=s.home, team=(s.eng_total + s.eng_margin) / 2, at="home"),
                       s.assign(tri=s.away, team=(s.eng_total - s.eng_margin) / 2, at="away")])
    t = sides.merge(actual, on=["game", "tri"]).merge(ours, on=["game", "team_id"])
    # the sign of eng_margin, checked on results
    sign = float(np.corrcoef(s.margin, s.eng_margin)[0, 1])
    t["ours_240"] = t.ours * 240 / t.minutes
    kind = pd.read_parquet(store / "schedule" / "schedule_2026.parquet", columns=["game_id", "season_type"])
    t["season_type"] = t.game.map(dict(zip(kind.game_id.astype(str).str.lstrip("0"), kind.season_type)))
    return t[["season_type", "game", "date", "tri", "at", "ours", "ours_240", "team", "actual", "minutes", "players", "counted_scored",
              "absent", "absent_min", "eng_margin", "eng_total"]], sign


def team_report(t):
    gap = t.ours - t.team
    wide = gap.abs() >= 3
    mae = lambda x, g: float((g[x] - g.actual).abs().mean())
    part = lambda g: dict(team_games=len(g), mae_ours=mae("ours", g), mae_ours_240=mae("ours_240", g),
                          mae_team_price=mae("team", g), mean_actual=float(g.actual.mean()), mean_ours=float(g.ours.mean()),
                          mean_team_price=float(g.team.mean()), points_by_players_we_left_out=float((g.actual - g.counted_scored).mean()),
                          counted_players_really_scored=float(g.counted_scored.mean()),
                          counted_players_who_did_not_play=float(g.absent.mean()), minutes_we_gave_them=float(g.absent_min.mean()))
    cuts = {"month": t.date.astype(str).str[:7], "minutes_summed": pd.cut(t.minutes, [0, 220, 240, 260, 280, 999]).astype(str),
            "season_type": pd.Series(t.season_type),
            "players_counted": pd.cut(t.players, [0, 9, 10, 12, 30]).astype(str),
            "lopsided": (t.eng_margin.abs() >= 10).astype(str)}
    games = t.assign(g=gap).groupby("game").g.sum()
    return dict(all=part(t), apart_3plus=part(t[wide]), share_apart_3plus=float(wide.mean()),
                share_240_apart_3plus=float(((t.ours_240 - t.team).abs() >= 3).mean()),
                share_game_total_apart_3plus=float((games.abs() >= 3).mean()), mean_gap=float(gap.mean()),
                sd_gap=float(gap.std()), mean_minutes_summed=float(t.minutes.mean()),
                nearer_ours_when_apart=float(((t.ours - t.actual).abs() < (t.team - t.actual).abs())[wide].mean()),
                by={n: {str(k): dict(part(g), share_apart=float(wide[g.index].mean()), mean_gap=float(gap[g.index].mean()))
                        for k, g in t.groupby(key)} for n, key in cuts.items()})


# ── D ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def three_history(store):
    """Per player and game, from earlier games only: attempts per minute (season, last five), accuracy shrunk to .36."""
    frames = []
    for y in (2025, 2026):
        b = pd.read_parquet(store / "player_box" / f"player_box_{y}.parquet")
        s = pd.read_parquet(store / "schedule" / f"schedule_{y}.parquet", columns=["game_id", "game_date"])
        b = b.merge(s.drop_duplicates("game_id"), on="game_id")
        frames.append(b.assign(season=y, game=b.game_id.astype(str).str.lstrip("0"), date=b.game_date.astype(str).str[:10],
                               min=b.minutes.map(build.minutes)))
    b = pd.concat(frames)
    b = b[b["min"] > 0].sort_values(["person_id", "date"])
    cols = dict(att="three_pointers_attempted", made="three_pointers_made")
    last = b[b.season == 2025].groupby("person_id")[list(cols.values())].sum()
    prior_pct = (last[cols["made"]] + .36 * 100) / (last[cols["att"]] + 100)
    c = b[b.season == 2026].copy()
    g = c.groupby("person_id")
    for k, col in {**cols, "mins": "min"}.items():
        c[f"s_{k}"] = g[col].cumsum() - c[col]
        c[f"l_{k}"] = g[col].transform(lambda x: x.shift(1).rolling(5, min_periods=1).sum())
    c["prior_pct"] = c.person_id.map(prior_pct).fillna(.36)
    c["att_rate"] = c.s_att / c.s_mins
    c["att_rate_last5"] = c.l_att / c.l_mins
    c["pct"] = (c.s_made + c.prior_pct * 100) / (c.s_att + 100)
    c["pct_season_raw"] = c.s_made / c.s_att.where(c.s_att > 0)
    c["pct_last5"] = c.l_made / c.l_att.where(c.l_att > 0)
    faced = c.groupby(["game", "team_id"], as_index=False).agg(att=("three_pointers_attempted", "sum"), date=("date", "first"))
    other = faced.merge(faced[["game", "team_id"]], on="game", suffixes=("", "_def"))
    other = other[other.team_id != other.team_id_def].sort_values("date")
    other["opp_allows"] = other.groupby("team_id_def").att.transform(lambda x: x.shift(1).expanding().mean())
    c = c.merge(other[["game", "team_id", "opp_allows"]], on=["game", "team_id"], how="left")
    return c.rename(columns={"person_id": "player"})[["game", "player", "three_pointers_attempted", "att_rate",
                                                       "att_rate_last5", "pct", "prior_pct", "pct_season_raw", "pct_last5",
                                                       "opp_allows"]]


def threes(d, store):
    t = d[d.stat == "threes"].merge(three_history(store), on=["game", "player"], how="left").dropna(
        subset=["att_rate", "att_rate_last5", "pct"])
    t = t[(t.att_rate > 0) & (t.pct > 0)].copy()
    t["att_exp"] = t.mean_exp / t.pct
    att = t.three_pointers_attempted
    parts = {"minutes": (t.min_played - t.min_exp) * t.rate_exp,
             "attempts_per_minute": (att / t.min_played - t.att_exp / t.min_exp) * t.min_played * t.pct,
             "accuracy": t.actual - att * t.pct}
    miss = t.actual - t.mean_exp
    v = float(np.mean(miss ** 2))
    who = pd.cut(t.att_exp, [0, 3, 6, 99], labels=["under 3 tries", "3 to 6", "6 or more"]).astype(str)
    split = {}
    for name, g in [("all", t)] + list(t.groupby(who)):
        m = miss[g.index]
        split[name] = dict(rows=len(g), bias=float(m.mean()), rms_miss=rms(m), rms_kalshi=rms(g.actual - g.mean_k),
                           share={k: float(np.mean(x[g.index] * m) / np.mean(m ** 2)) for k, x in parts.items()},
                           rms_to_mid=rms(g.v2 - g.mid240), ours_minus_mid_brier=float((g.b_ours - g.b_mid).mean()),
                           over_rate=float(g.over.mean()), ours=float(g.v2.mean()), mid=float(g.mid240.mean()))
    feats = pd.DataFrame({"recent tries per minute minus season": t.att_rate_last5 - t.att_rate,
                          "season accuracy minus our shrunk": t.pct_season_raw.fillna(t.pct) - t.pct,
                          "last five accuracy minus our shrunk": t.pct_last5.fillna(t.pct) - t.pct,
                          "last season accuracy": t.prior_pct,
                          "threes the opponent allows": t.opp_allows.fillna(t.opp_allows.mean()),
                          "recent minutes minus season": t.last5 - t.role_min,
                          "games missed": t.games_missed.clip(upper=10), "star teammate out": (t.stars_out > 0).astype(float),
                          "our expected tries": t.att_exp, "our expected minutes": t.min_exp})
    z = (feats - feats.mean()) / feats.std()
    x = np.column_stack([np.ones(len(t)), z.to_numpy()])
    seen = {}
    for label, y in (("kalshi_mean_minus_ours", t.mean_k - t.mean_exp), ("result_minus_ours", miss)):
        beta = np.linalg.lstsq(x, y.to_numpy(), rcond=None)[0]
        boot, games, rng = [], t.game.to_numpy(), np.random.default_rng(182)
        ids = {g: np.flatnonzero(games == g) for g in np.unique(games)}
        keys = list(ids)
        for _ in range(400):
            i = np.concatenate([ids[keys[j]] for j in rng.integers(0, len(keys), len(keys))])
            boot.append(np.linalg.lstsq(x[i], y.to_numpy()[i], rcond=None)[0])
        sd = np.std(boot, axis=0)
        seen[label] = dict(r2=float(1 - np.var(y - x @ beta) / np.var(y)),
                           per_sd={c: [float(beta[i + 1]), float(sd[i + 1])] for i, c in enumerate(z.columns)})
    return dict(split=split, att_exp_mean=float(t.att_exp.mean()), att_real_mean=float(att.mean()), features=seen)


def frame(prices_path, store):
    q = build.read()
    s = pd.read_csv(SEASON_TABLE, dtype={"game_id": str})
    q["eng_margin"] = q.game.str.lstrip("0").map(dict(zip(s.game_id.str.lstrip("0"), s.eng_margin)))
    q["block"] = analyze.blocks(q)  # the SPEC's blocks, the same ones the weight and tree use
    d = q[q.played & q.mid240.notna()].copy()
    d["game"] = d.game.str.lstrip("0")
    d["role"] = pd.cut(d.role_min, [-1, 18, 28, 99], right=False, labels=["bench", "rotation", "starter"]).astype(str)
    d["min_band"] = pd.cut(d.min_exp, [-1, 20, 28, 34, 99], labels=["under 20", "20-28", "28-34", "34+"]).astype(str)
    d["spread_band"] = pd.cut(d.spread240, [0, .025, .045, .065, .105, 1], labels=["1-2c", "3-4c", "5-6c", "7-10c", "11c+"]).astype(str)
    d = d.reset_index(drop=True)
    d["b_ours"], d["b_mid"] = (d.v2 - d.over) ** 2, (d.mid240 - d.over) ** 2
    d["mean_k"] = implied_mean(d.mid240, d.nb_size, d.strike)
    return q, d


def main(prices: Path, store: Path) -> None:
    q, d = frame(prices, store)
    two = q[q.mid240.notna()]
    out = {"coverage": dict(rows=len(q), games=q.game.nunique(), two_sided_at_240=len(two), judged_rows=len(d),
                            judged_games=d.game.nunique(), did_not_play=int((~q.played).sum()),
                            did_not_play_two_sided=int((~two.played).sum()),
                            did_not_play_ours_minus_mid=float((two.v2 - two.mid240)[~two.played].mean()),
                            settle_disagrees_with_box=int(((q.over.notna()) & (q.settle != q.over)).sum()),
                            strike_from_50c={f"p{p}": float(np.percentile((two.mid240 - .5).abs(), p)) for p in (50, 90)}),
           "overall": dict(rms_to_mid=rms(d.v2 - d.mid240), brier_ours=float(d.b_ours.mean()),
                           brier_mid240=float(d.b_mid.mean()), ours_minus_mid_brier=diff_ci(d.b_ours - d.b_mid, d.game),
                           over_rate=float(d.over.mean()), ours=float(d.v2.mean()), mid=float(d.mid240.mean())),
           "miss_split": miss_split(d)}
    distance(d).to_csv(safe_out(HERE / "distance.csv"), index=False, float_format="%.5f")
    roster = json.loads(prices.read_text())["roster"]
    t, sign = team_sums(roster, store)
    table, ceil, slopes = causes(d, t, store)
    table.sort_values("gain", ascending=False).to_csv(safe_out(HERE / "causes.csv"), index=False, float_format="%.4f")
    out.update(ceilings=ceil, shape_logit=slopes)
    t.to_csv(safe_out(HERE / "team_games.csv"), index=False, float_format="%.3f")
    out["team"] = dict(team_report(t), corr_margin_eng_margin=sign)
    out["threes"] = threes(d, store)
    safe_out(HERE / "GAPS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("coverage", "overall", "miss_split", "ceilings", "shape_logit", "team", "threes")}, indent=1))
    print(table.sort_values("gain", ascending=False).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prices", type=Path, required=True)
    ap.add_argument("--store", type=Path, required=True)
    a = ap.parse_args()
    main(a.prices, a.store)
