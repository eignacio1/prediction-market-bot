"""W161.5 item 4, key 1 (exploratory, REPORT ONLY, no verdict): raw engine p - market p, binned, net after costs under the router's FADE entry rule.

Rows: the 397 admissible 2025-26 NBA games (2026-02-11 .. 2026-04-12, before the GG-2075 floor 2026-11-06T01:03Z) that carry a real Kalshi moneyline
quote (bid / ask at tip - 1 h, ``nba_arch_w109/applied_path_out_rows.csv.gz``) AND a draw price (``ml_rows.json`` from ``build_delta_rows.py``).
Market p = the quote's mid (a one-sided quote pair is not devigged further: stated). ENTRY RULE = the router's own ``_fade``: ``quant.money.net_edge(p,
bid, ask)`` > 0 picks the side; the contract is bought at the ask (YES) or 1 - bid (NO), taker fee ``fee_k007``, settled to the outcome
(``money.fill_pnl``). The router's RIDE arm is table-driven (no ride table is read here), so only FADE entries are scored; a game with no entry scores 0
(no bet). Cluster = game (one moneyline per game, so the game-clustered interval is the bootstrap over games). Routes compared: p = raw engine draws vs
p = serving (EXP-038), same quote, same costs. Brier / log loss are NOT the verdict.
Run: python3 -I delta_split.py <ml_rows.json> <applied_path_out_rows.csv.gz> <out.json>
"""
import csv
import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.quant.money import fill_pnl, net_edge  # noqa: E402

Z80_ONE_SIDED_05 = 1.645 + 0.842          # 2.487: the house "2.5 x sd / sqrt(n)" detectable-effect convention
BINS = [(-1, -0.05, "engine << market (< -0.05)"), (-0.05, -0.02, "engine < market (-0.05..-0.02)"), (-0.02, 0.02, "agree (|d| <= 0.02)"),
        (0.02, 0.05, "engine > market (0.02..0.05)"), (0.05, 1, "engine >> market (> 0.05)")]
rng = np.random.default_rng(20261217)

def route(p, bid, ask, y):
    e = net_edge(p, bid, ask)
    if e["edge"] <= 0:
        return 0.0, None
    price = ask if e["side"] == "yes" else 1.0 - bid          # fill_pnl takes the YES-equivalent price for NO
    return fill_pnl(e["side"], ask if e["side"] == "yes" else bid, y), e["side"]

def boot(x, B=4000):
    x = np.asarray(x, float)
    if len(x) < 2:
        return None
    m = rng.choice(x, (B, len(x))).mean(1)
    return [float(np.percentile(m, 5)), float(np.percentile(m, 95))]

def need_n(sd, eff):
    return None if eff <= 0 or sd <= 0 else int(math.ceil((Z80_ONE_SIDED_05 * sd / eff) ** 2))

def main(rows_json, quotes_gz, out):
    ml = {int(r["gid"]): r for r in json.load(open(rows_json))["moneyline"]}
    q = {}
    for r in csv.DictReader(gzip.open(quotes_gz, "rt")):
        q[int(r["game_id"])] = r
    games = []
    for gid, r in ml.items():
        k = q.get(gid)
        if not k or not k["bid"] or not k["ask"]:
            continue
        bid, ask, y = float(k["bid"]), float(k["ask"]), float(r["y"])
        if not (0 < bid < ask < 1):
            continue
        mid = (bid + ask) / 2
        pe, sidee = route(r["pd"], bid, ask, y)
        ps_, sides = route(r["ps"], bid, ask, y)
        games.append(dict(gid=gid, date=k["date"], delta=r["pd"] - mid, delta_serving=r["ps"] - mid, net_engine=pe, side_engine=sidee, net_serving=ps_,
                          side_serving=sides, spread=ask - bid, mid=mid, y=y))
    n = len(games)
    out_ = dict(n_games=n, definition="market p = quote mid; FADE entry via quant.money.net_edge; taker fee fee_k007; no-entry games score 0",
                window=[min(g["date"] for g in games), max(g["date"] for g in games)], bins=[], pooled={})
    dn = np.array([g["net_engine"] - g["net_serving"] for g in games])
    sd_c = float(np.std(dn, ddof=1))
    out_["pooled"] = dict(
        engine_route_mean_net=float(np.mean([g["net_engine"] for g in games])), serving_route_mean_net=float(np.mean([g["net_serving"] for g in games])),
        contrast_mean=float(dn.mean()), contrast_ci90=boot(dn), contrast_sd_per_game=sd_c,
        engine_entries=sum(g["side_engine"] is not None for g in games), serving_entries=sum(g["side_serving"] is not None for g in games),
        games_where_routes_differ=int(np.sum(dn != 0)),
        engine_mean_net_per_entry=float(np.mean([g["net_engine"] for g in games if g["side_engine"]] or [0])),
        mean_abs_delta=float(np.mean([abs(g["delta"]) for g in games])), sd_delta=float(np.std([g["delta"] for g in games], ddof=1)))
    for lo, hi, lab in BINS:
        gs = [g for g in games if lo < g["delta"] <= hi] if lo > -1 else [g for g in games if g["delta"] <= hi]
        ent = [g for g in gs if g["side_engine"]]
        x = np.array([g["net_engine"] for g in gs])           # all games in the bin, no-bet = 0 (the route's per-game result)
        e = np.array([g["net_engine"] for g in ent])
        b = dict(bin=lab, n_games=len(gs), share=len(gs) / n, mean_delta=float(np.mean([g["delta"] for g in gs])) if gs else None,
                 n_entries=len(ent), fade_mean_net_per_game=float(x.mean()) if len(x) else None, fade_ci90_per_game=boot(x),
                 fade_mean_net_per_entry=float(e.mean()) if len(e) else None, fade_ci90_per_entry=boot(e),
                 sides={s: sum(g["side_engine"] == s for g in ent) for s in ("yes", "no")},
                 sd_per_game=float(x.std(ddof=1)) if len(x) > 1 else None, sd_per_entry=float(e.std(ddof=1)) if len(e) > 1 else None)
        sd = b["sd_per_entry"]
        b["n_entries_needed_80pct"] = {f"effect_{eff}": need_n(sd, eff) for eff in (0.02, 0.03, 0.05)} if sd else None
        b["entries_per_week_at_49_games"] = b["n_entries"] / n * 49
        out_["bins"].append(b)
    # pooled mechanism (B-198 unit): FADE only where |delta| > 0.05, one pool, not a per-bin verdict
    far = [g for g in games if abs(g["delta"]) > 0.05 and g["side_engine"]]
    fx = np.array([g["net_engine"] for g in far])
    sd = float(fx.std(ddof=1)) if len(fx) > 1 else None
    out_["pooled_far_split"] = dict(n_entries=len(far), mean_net=float(fx.mean()) if len(fx) else None, ci90=boot(fx), sd=sd,
                                    n_needed={f"effect_{e}": need_n(sd, e) for e in (0.02, 0.03, 0.05)} if sd else None,
                                    entries_per_week_at_49_games=len(far) / n * 49)
    safe_out(out).write_text(json.dumps(out_, indent=1))
    print(json.dumps(out_, indent=1))

if __name__ == "__main__":
    main(*sys.argv[1:4])
