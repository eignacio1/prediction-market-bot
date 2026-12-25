"""W180.3 step 5: the game boards, each season graded by ending tables fitted without it (SPEC.md).
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/judge_games.py <games.csv> <pbp.pkl> <parts, comma separated>
Writes judge_games.json and judge_games.md beside itself."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.append(str(HERE.parent))
from _fence import safe_out  # noqa: E402
import common as C  # noqa: E402
import fit_v4 as F4  # noqa: E402
from prediction_market_bot.nfl_engine import board_v2 as B2  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import shape_v4 as S4  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

DRAWS_REG, DRAWS_PO, TOP = 100_000, 40_000, 24      # |margin| classes 0..TOP-1, then TOP+ pooled
PRIOR = 20                                           # games added to seen and expected of each class, so rare margins barely move


def rps(values, p, y, lo, hi) -> float:
    pmf = np.bincount((np.clip(values, lo, hi) - lo).astype(int), weights=p, minlength=hi - lo + 1)
    return float(((np.cumsum(pmf) - (np.arange(lo, hi + 1) >= y)) ** 2).sum())


def z2(v, p, y) -> float:
    mu = float(p @ v)
    return float((y - mu) ** 2 / (p @ (v - mu) ** 2))


def score(m, t, p, r) -> dict:
    hs, as_ = float(r.home_score), float(r.away_score)
    ym, yt = hs - as_, hs + as_
    h, a = (t + m) / 2, (t - m) / 2
    out = {"rps_m": rps(m, p, ym, -80, 80), "rps_t": rps(t, p, yt, 0, 140),
           "rps_tt": rps(h, p, hs, 0, 90) + rps(a, p, as_, 0, 90), "D_m": z2(m, p, ym), "D_t": z2(t, p, yt),
           "D_h": z2(h, p, hs), "D_a": z2(a, p, as_), "mu_t": float(p @ t) - yt}
    am = np.minimum(np.abs(m), TOP).astype(int)
    out["pk"] = np.bincount(am, weights=p, minlength=TOP + 1)
    out["yk"] = int(min(abs(ym), TOP))
    return out


def supports(g: pd.DataFrame, plays: pd.DataFrame, parts: tuple) -> dict:
    """(board, season, playoff) -> (margin, total, weight). v3 is one support for everything."""
    out = {}
    os.environ["PM_NFL_SIM_V4"] = "off"
    h, a = B3.simulate(None, 200_000, C.SEED, neutral=True)
    out["v3"] = C.support(h, a)
    for season in sorted(g.season.unique()) if parts else []:
        T = F4.tables(plays, exclude=int(season))
        for po, n in ((False, DRAWS_REG), (True, DRAWS_PO)):
            if ((g.season == season) & ((g.game_type != "REG") == po)).any():
                h, a = B3.simulate(None, n, C.SEED, neutral=True, v4=B3.V4(T, parts=parts, playoff=po))
                out[(int(season), po)] = C.support(h, a)
        print("season", season, "simulated", flush=True)
    return out


def main(games_path: str, pbp_path: str, parts: str) -> None:
    g = C.games(games_path)
    plays = pd.read_pickle(pbp_path)
    every = pd.read_csv(games_path, low_memory=False)
    every = every[(every.gameday.astype(str) < C.SEAL) & every.home_score.notna() & every.spread_line.notna()
                  & every.total_line.notna()].sort_values(["gameday", "game_id"]).reset_index(drop=True)
    parts = "" if parts == "none" else parts
    bases = ("v3", "v4") if parts else ("v3",)          # "none": the play rules are not re-run (they missed in the ablation)
    sup = supports(g, plays, tuple(p for p in parts.split(",") if p))
    cache, libs, dist = {}, {}, {**{b: [] for b in bases}, "v2": []}
    for r in g.itertuples():
        line, tot, po = float(r.spread_line), float(r.total_line), r.game_type != "REG"
        for name, key in (("v3", "v3"), ("v4", (int(r.season), po)))[:len(bases)]:
            k = (key, line, tot)
            if k not in cache:
                m, t, w = sup[key]
                cache[k] = (m, t, B2._tilt(w, m, t, line, tot)[0])
            dist[name].append(cache[k])
        lib = libs.setdefault(r.season, B2.build_library(every, before_season=r.season))
        b = B2.price_board(lib, line, tot)
        dist["v2"].append((b.m.astype(float), b.t.astype(float), b.p))
    print("tilted", flush=True)
    rows = list(g.itertuples())
    res = {n: [score(*d, r) for d, r in zip(dist[n], rows)] for n in dist}

    # the fallback: a multiplicative correction on |margin|, fitted on the other seasons
    season = g.season.to_numpy()
    full, facs = None, {}
    for base in bases:
        pk = np.array([x["pk"] for x in res[base]])
        yk = np.array([x["yk"] for x in res[base]])
        fac = {}
        for s in np.unique(season):
            other = season != s
            fac[s] = (np.bincount(yk[other], minlength=TOP + 1) + PRIOR) / (pk[other].sum(0) + PRIOR)
        if base == "v3":
            full = ((np.bincount(yk, minlength=TOP + 1) + PRIOR) / (pk.sum(0) + PRIOR)).round(4).tolist()
        done = {}
        facs[base] = fac
        name = base + "+corr"
        res[name] = []
        for (m, t, p), r in zip(dist[base], rows):
            k = (int(r.season), r.game_type != "REG", float(r.spread_line), float(r.total_line))
            if k not in done:
                done[k] = S4.correct_margins(p, m, t, k[2], k[3], fac[r.season])
            res[name].append(score(m, t, done[k], r))
    # shape_v4 (total widening under 40) on top of each
    low = [i for i, r in enumerate(rows) if r.total_line < S4.LOW_TOTAL]
    lows = {}
    for base in bases + tuple(b + "+corr" for b in bases):
        sc = []
        for i in low:
            m, t, p = dist[base.split("+")[0]][i]
            r = rows[i]
            if base.endswith("+corr"):
                p = S4.correct_margins(p, m, t, float(r.spread_line), float(r.total_line),
                                       facs[base.split("+")[0]][r.season])
            q = S4.widen_total(p, m, t, float(r.spread_line), float(r.total_line), S4.LOW_TOTAL_MULT)
            sc.append(score(m, t, q, r))
        lows[base] = {"off": float(np.mean([res[base][i]["D_t"] for i in low])), "on": float(np.mean([x["D_t"] for x in sc])),
                      "rps_t_off": float(np.mean([res[base][i]["rps_t"] for i in low])),
                      "rps_t_on": float(np.mean([x["rps_t"] for x in sc]))}

    n = len(rows)
    out = {"margin_factor": full, "games": n, "parts": parts or "none", "low_total_games": len(low), "low_total": lows, "boards": {}}
    for name, x in res.items():
        pk = np.array([v["pk"] for v in x])
        yk = np.array([v["yk"] for v in x])
        keys = {}
        for k in range(15):
            exp, seen = float(pk[:, k].mean()), float((yk == k).mean())
            se = float(np.sqrt((pk[:, k] * (1 - pk[:, k])).sum()) / n)
            keys[k] = {"expected": exp, "seen": seen, "z": (seen - exp) / se}
        b = {"keys": keys}
        for c in ("rps_m", "rps_t", "rps_tt", "D_m", "D_t", "D_h", "D_a", "mu_t"):
            b[c] = float(np.mean([v[c] for v in x]))
        if name != "v3":
            for c in ("rps_m", "rps_t", "rps_tt"):
                diff = {r.game_id: [x[i][c] - res["v3"][i][c]] for i, r in enumerate(rows)}
                b["d_" + c] = cluster_bootstrap(diff)
        out["boards"][name] = b
    safe_out(HERE / "judge_games.json").write_text(json.dumps(out, indent=1))
    names = list(res)
    md = [f"# Game boards: {n} games, {C.FIRST} to {C.SEAL}, ending parts {parts}, tables fitted without the graded season", "",
          "| winning margin | seen | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for k in range(15):
        md.append(f"| {k} | {out['boards']['v3']['keys'][k]['seen']:.2%} | " +
                  " | ".join(f"{out['boards'][m]['keys'][k]['expected']:.2%} (z {out['boards'][m]['keys'][k]['z']:+.1f})" for m in names) + " |")
    md += ["", "| score | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for c in ("rps_m", "rps_t", "rps_tt", "D_m", "D_t", "D_h", "D_a", "mu_t"):
        md.append(f"| {c} | " + " | ".join(f"{out['boards'][m][c]:.4f}" for m in names) + " |")
    for c in ("rps_m", "rps_t", "rps_tt"):
        md.append(f"| {c} minus v3 (95%) | " + " | ".join(
            "-" if m == "v3" else "{:+.4f} ({:+.4f}, {:+.4f})".format(*out["boards"][m]["d_" + c]) for m in names) + " |")
    md += ["", f"Totals under 40 ({len(low)} games), D of total and total RPS, shape_v4 off then on: " +
           "; ".join(f"{k}: D {v['off']:.3f} / {v['on']:.3f}, RPS {v['rps_t_off']:.4f} / {v['rps_t_on']:.4f}" for k, v in lows.items())]
    safe_out(HERE / "judge_games.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main(*sys.argv[1:4])
