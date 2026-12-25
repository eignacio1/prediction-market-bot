"""W179.4 step 4: does the board's whole distribution fit what happened? (SPEC.md, declared before this ran.)
  PYTHONPATH=src /usr/bin/python3 12_EXPLORATORY/nfl_price_179/shape_test.py <nflverse games.parquet>
Writes SHAPE.md and shape_scores.json beside itself. Reads no final score of a game on or after SEAL."""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from math import erfc, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nfl_engine import board_v2 as B2
from prediction_market_bot.nfl_engine import board_v3 as B3
from prediction_market_bot.quant.multiplicity import holm

HERE = Path(__file__).resolve().parent
SEAL, FIRST, DRAWS, SEED = "2026-11-01", 2016, 200_000, 20261201
KEYS = (3, 6, 7, 10, 14)
BLOWOUT = 17


def load(path: str) -> pd.DataFrame:
    g = pd.read_parquet(path)
    g = g[g.gameday.astype(str) < SEAL]                       # the seal: nothing later is even held
    g = g[g.home_score.notna() & g.spread_line.notna() & g.total_line.notna()]
    return g.sort_values(["gameday", "game_id"]).reset_index(drop=True)


def backup_flags(g: pd.DataFrame) -> list:
    """True when either starter is not his team's most frequent starter in its EARLIER games that season (3+ of them)."""
    seen: dict = {}
    out = []
    for r in g.itertuples():
        flag = False
        for team, qb in ((r.home_team, r.home_qb_id), (r.away_team, r.away_qb_id)):
            c = seen.setdefault((r.season, team), Counter())
            if sum(c.values()) >= 3 and c[qb] < max(c.values()):
                flag = True
            c[qb] += 1
        out.append(flag)
    return out


def support() -> tuple:
    """Neutral v3 draws collapsed to (margin, total, weight). The same draws serve every game; only the tilt differs."""
    h, a = B3.simulate(None, DRAWS, SEED, neutral=True)
    pairs = np.stack([(h - a).astype(int), (h + a).astype(int)], axis=1)
    uniq, cnt = np.unique(pairs, axis=0, return_counts=True)
    return uniq[:, 0].astype(float), uniq[:, 1].astype(float), cnt / cnt.sum()


def rps(values: np.ndarray, p: np.ndarray, y: float, lo: int, hi: int) -> float:
    pmf = np.bincount((np.clip(values, lo, hi) - lo).astype(int), weights=p, minlength=hi - lo + 1)
    return float(((np.cumsum(pmf) - (np.arange(lo, hi + 1) >= y)) ** 2).sum())


def moments(v: np.ndarray, p: np.ndarray) -> tuple:
    mu = float(p @ v)
    return mu, float(p @ (v - mu) ** 2)


def score_game(m: np.ndarray, t: np.ndarray, p: np.ndarray, r) -> dict:
    ym, yt = float(r.home_score - r.away_score), float(r.home_score + r.away_score)
    mu_m, var_m = moments(m, p)
    mu_t, var_t = moments(t, p)
    home_fav = r.spread_line >= 0
    fav = (t + m) / 2 if home_fav else (t - m) / 2
    dog = t - fav
    y_fav = r.home_score if home_fav else r.away_score
    y_dog = yt - y_fav
    mu_f, var_f = moments(fav, p)
    mu_d, var_d = moments(dog, p)
    out = {"z2m": (ym - mu_m) ** 2 / var_m, "z2t": (yt - mu_t) ** 2 / var_t,
           "z2fav": (y_fav - mu_f) ** 2 / var_f, "z2dog": (y_dog - mu_d) ** 2 / var_d,
           "rf": y_fav - mu_f, "rd": y_dog - mu_d, "vf": var_f, "vd": var_d, "cfd": float(p @ ((fav - mu_f) * (dog - mu_d))),
           "rps_m": rps(m, p, ym, -80, 80), "rps_t": rps(t, p, yt, 0, 140),
           "blow_p": float(p[np.abs(m) >= BLOWOUT].sum()), "blow_y": float(abs(ym) >= BLOWOUT)}
    for k in KEYS:
        out[f"k{k}_p"] = float(p[np.abs(m) == k].sum())
        out[f"k{k}_y"] = float(abs(ym) == k)
    return out


def price_all(g: pd.DataFrame) -> pd.DataFrame:
    m, t, w = support()
    cache: dict = {}
    rows = []
    for r in g.itertuples():
        key = (float(r.spread_line), float(r.total_line))
        if key not in cache:
            cache[key] = B2._tilt(w, m, t, *key)[0]
        rows.append(score_game(m, t, cache[key], r))
    return pd.concat([g, pd.DataFrame(rows)], axis=1)


def price_v2(g: pd.DataFrame, everything: pd.DataFrame) -> pd.DataFrame:
    """board_v2 (empirical kernel, earlier seasons only), reported beside."""
    libs, rows = {}, []
    for r in g.itertuples():
        lib = libs.setdefault(r.season, B2.build_library(everything, before_season=r.season))
        b = B2.price_board(lib, float(r.spread_line), float(r.total_line))
        rows.append(score_game(b.m.astype(float), b.t.astype(float), b.p, r))
    return pd.concat([g, pd.DataFrame(rows)], axis=1)


def dispersion(z2: pd.Series) -> dict:
    n = len(z2)
    if n < 2:                                                  # a thin situation in one season: nothing can be said
        return {"n": n, "D": float("nan"), "sd_off": float("nan"), "p": 1.0}
    d = float(z2.mean())
    se = float(z2.std(ddof=1) / sqrt(n))
    return {"n": n, "D": d, "sd_off": sqrt(d) - 1, "p": erfc(abs(d - 1) / se / sqrt(2))}


def key_test(f: pd.DataFrame, k: int) -> dict:
    p, y = f[f"k{k}_p"], f[f"k{k}_y"]
    z = (y.sum() - p.sum()) / sqrt(float((p * (1 - p)).sum()))
    return {"k": k, "expected": float(p.mean()), "seen": float(y.mean()), "p": erfc(abs(z) / sqrt(2))}


def situations(f: pd.DataFrame) -> dict:
    windy = f.roof.isin(["outdoors", "open"]) & (f.wind >= 15)
    return {"overall": (f, "z2m"), "S1 favourite 10+": (f[f.spread_line.abs() >= 10], "z2m"),
            "S2 total under 40": (f[f.total_line < 40], "z2t"), "S3 backup QB": (f[f.backup], "z2m"),
            "S4 wind 15+": (f[windy], "z2t")}


def shape_table(f: pd.DataFrame) -> dict:
    out = {}
    for name, (s, col) in situations(f).items():
        out[name] = {"judged": "margin" if col == "z2m" else "total", **dispersion(s[col]),
                     "D_other": float(s["z2t" if col == "z2m" else "z2m"].mean()),
                     "D_fav": float(s.z2fav.mean()), "D_dog": float(s.z2dog.mean()),
                     "corr_board": float(s.cfd.mean() / sqrt(s.vf.mean() * s.vd.mean())),
                     "corr_seen": float(np.corrcoef(s.rf, s.rd)[0, 1]) if len(s) > 2 else float("nan"),
                     "blow_p": float(s.blow_p.mean()), "blow_y": float(s.blow_y.mean()),
                     "rps_m": float(s.rps_m.mean()), "rps_t": float(s.rps_t.mean())}
    return out


def cached(name: str, make) -> pd.DataFrame:
    """SHAPE_CACHE=<dir> keeps the per-game scores, so a rerun of the tables does not price every game again."""
    d = os.environ.get("SHAPE_CACHE")
    path = Path(d) / f"shape_{name}.parquet" if d else None
    if path and path.exists():
        return pd.read_parquet(path)  # ledger-read-ok: this script's own per-game scores (<3k rows)
    f = make()
    if path:
        f.to_parquet(path)
    return f


def main() -> None:
    every = load(sys.argv[1])
    every["backup"] = backup_flags(every)
    g = every[every.season >= FIRST].reset_index(drop=True)
    f = cached("v3", lambda: price_all(g))
    table = shape_table(f)
    adj = holm([v["p"] for v in table.values()])
    for v, h in zip(table.values(), adj):
        v["p_holm"] = h["p_adj"]
        v["fails"] = bool(h["p_adj"] < 0.05 and abs(v["sd_off"]) >= 0.05)
    keys = [key_test(f, k) for k in KEYS]
    for x, h in zip(keys, holm([x["p"] for x in keys])):
        x["p_holm"] = h["p_adj"]
    v2 = cached("v2", lambda: price_v2(g, every))
    v2t = shape_table(v2)
    fresh = shape_table(f[f.season == 2026])
    old_po = every[every.game_type != "REG"].reset_index(drop=True)
    po = dispersion(cached("po", lambda: price_all(old_po)).z2m)
    res = {"games": len(f), "tables": table, "keys": keys, "board_v2": v2t, "season_2026": fresh, "playoffs_1999": po,
           "key_v2": [key_test(v2, k) for k in KEYS]}
    (HERE / "shape_scores.json").write_text(json.dumps(res, indent=1))
    lines = [f"# The shape test: {len(f)} games, {FIRST} to {SEAL} (closing line as centre)", "",
             "D = actual squared miss / the board's variance. 1.00 is right; above 1 the board is too narrow.", "",
             "| test | scored on | games | D | sd off | p | p Holm | verdict | D other | D fav pts | D dog pts | corr board / seen | 17+ board / seen | v2 D |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in table.items():
        lines.append(f"| {k} | {v['judged']} | {v['n']} | {v['D']:.3f} | {v['sd_off']:+.1%} | {v['p']:.3f} | {v['p_holm']:.3f} | "
                     f"{'FAILS' if v['fails'] else 'holds'} | {v['D_other']:.3f} | {v['D_fav']:.3f} | {v['D_dog']:.3f} | "
                     f"{v['corr_board']:+.3f} / {v['corr_seen']:+.3f} | {v['blow_p']:.1%} / {v['blow_y']:.1%} | {v2t[k]['D']:.3f} |")
    lines += ["", "| winning margin | board | seen | p | p Holm | board_v2 |", "|---|---|---|---|---|---|"]
    lines += [f"| {x['k']} | {x['expected']:.2%} | {x['seen']:.2%} | {x['p']:.4f} | {x['p_holm']:.4f} | {y['expected']:.2%} |"
              for x, y in zip(keys, res["key_v2"])]
    lines += ["", "2026 only (not in the simulator's fit): " + "; ".join(f"{k} D {v['D']:.3f} (n {v['n']})" for k, v in fresh.items()),
              "", f"Playoffs 1999 to January 2026, margin: n {po['n']}, D {po['D']:.3f}, sd off {po['sd_off']:+.1%}, p {po['p']:.3f}."]
    (HERE / "SHAPE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
