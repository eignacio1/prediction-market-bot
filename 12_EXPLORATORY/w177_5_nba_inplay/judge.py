"""W177.5 step 4: the in-game price with and without the floor on 2025-26, never fitted. Writes judge.json. Rules: SPEC.md."""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT / "src"), str(ROOT / "12_EXPLORATORY" / "nba_rest_of_game")]
from _fence import safe_out  # noqa: E402
from common import STEP, Usual, season_games  # noqa: E402
from prediction_market_bot.nba_engine import floor_path as F  # noqa: E402
from prediction_market_bot.nba_engine import rest_of_game as R  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from score_walk import CHECKPOINTS, MARKETS, logloss  # noqa: E402

CACHE = Path("/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/exp_output")


def day_values(book: dict, ids: list) -> dict:
    roles = book["roles"].astype(float)
    o, d = book["off"] + roles @ np.asarray(book["role_off"]), book["dfn"] + roles @ np.asarray(book["role_def"])
    return {p: (o[i], d[i]) for i, p in enumerate(ids)}


def side_state(tg: dict, usual: dict, values: dict, lineups: dict, elapsed: int, out: set) -> dict:
    """What the recorder would know at ``elapsed`` seconds (a multiple of 30): the five of the sample that just ended, fouls before."""
    k, src = elapsed // STEP, elapsed // STEP - 1
    on, pids = tg["on"], [str(p) for p in tg["pids"]]
    fouls = {p: int(tg["fouls"][i, k]) for i, p in enumerate(pids)}
    five = [p for i, p in enumerate(pids) if on[i, src]]
    off_secs = {}
    for p in usual:
        i = pids.index(p) if p in pids else None
        run = 0
        while run <= src and (i is None or not on[i, src - run]):
            run += 1
        off_secs[p] = run * STEP
    period = src * STEP // 720 + 1
    scale = F.factors(lineups, usual, fouls, off_secs, period)
    now, rest = F.side_delta(values, usual, five if len(five) == 5 else None, out, scale)
    return dict(now=now, rest=rest, kind="break" if elapsed % 720 == 0 else "live", period=period,
                unknown=sum(p not in values for p in five), gone=sum(v == 0.0 for v in scale.values()))


def main() -> None:
    table, lineups = R.load_table(), F.load_lineups()
    books = pickle.loads((CACHE / "NBA_FLOOR" / "books_2026.pkl").read_bytes())
    g = pd.read_parquet(CACHE / "NBA_REST_W176_2" / "games.parquet")
    g = g[g.season == 2026].reset_index(drop=True)
    rows = {str(r.game_id): (i, r) for i, r in enumerate(g.itertuples())}
    usual, recs, skipped = Usual(), [], {"no_usual": 0, "no_book": 0}
    for meta, home, away in season_games(2026):
        shares = [usual.shares(home), usual.shares(away)]
        usual.add(home)
        usual.add(away)
        hit = rows.get(str(meta["gid"]))
        if hit is None:
            continue
        i, r = hit
        book = books["books"].get(meta["date"])
        if book is None:
            skipped["no_book"] += 1
            continue
        if any(s is None for s in shares):
            skipped["no_usual"] += 1                     # no floor part for that side; the game is still scored
        values = day_values(book, books["ids"])
        sl, tl = float(np.round(r.m)) + 0.5, float(np.round(r.t)) + 0.5
        y = (r.hf > r.af, r.hf - r.af > sl, r.hf + r.af > tl)
        # a starter had left: an opening-five player with no second-half time (hindsight; used only to name the subset)
        left_early = any(tg["on"][[tg["pids"].index(p) for p in tg["starters"] if p in tg["pids"]], 48:].sum(axis=1).min(initial=1) == 0
                         for tg in (home, away))
        for j, (name, left) in enumerate(CHECKPOINTS):
            elapsed = 2880 - left
            h, a = int(getattr(r, f"h{left}")), int(getattr(r, f"a{left}"))
            sides = []
            for tg, sh in zip((home, away), shares):
                sh = {str(p): v for p, v in (sh or {}).items()}
                seen = tg["on"][:, :elapsed // STEP].any(axis=1)
                out = {str(p) for p in tg["out"]} | {p for p in sh if not any(str(q) == p and s for q, s in zip(tg["pids"], seen))}
                sides.append(side_state(tg, sh, values, lineups, elapsed, out))
            path = F.FloorPath(lineups, book["intercept"], r.t, left, h - a, *sides)
            seed = i * 8 + j
            for model, p_ in (("base", None), ("floor", path)):
                d = R.draw_rest(table, r.m, r.t, h, a, left, n=20000, seed=seed, path=p_)
                m, t = d.home - d.away, d.home + d.away
                probs = (np.mean(m > 0), np.mean(m > sl), np.mean(t > tl))
                for mkt, p, yy in zip(MARKETS, probs, y):
                    recs.append((r.game_id, name, mkt, model, float(p), bool(yy), logloss(float(p), yy), left_early))
            pm, pt = path.add(left, 0)
            recs.append((r.game_id, name, "size", "m", pm, False, 0.0, left_early))
            recs.append((r.game_id, name, "size", "t", pt, False, 0.0, left_early))
    d = pd.DataFrame(recs, columns=["game", "checkpoint", "market", "model", "p", "y", "ll", "left_early"])
    size = d[d.market == "size"]
    d = d[d.market != "size"]

    def block(d: pd.DataFrame) -> dict:
        out = {}
        for name, _ in CHECKPOINTS:
            wide = d[d.checkpoint == name].pivot_table(index=["game", "market"], columns="model", values="ll")
            diff = wide.floor - wide.base
            row = {}
            for mkt in MARKETS:
                x = wide.xs(mkt, level="market")
                mean, lo, hi = cluster_bootstrap({k: [v] for k, v in (x.floor - x.base).items()}, alpha=0.10)
                row[mkt] = dict(base=float(x.base.mean()), floor=float(x.floor.mean()), diff=mean, lo=lo, hi=hi)
            mean, lo, hi = cluster_bootstrap({k: [v] for k, v in diff.groupby("game").mean().items()}, alpha=0.10)
            row["all"] = dict(diff=mean, lo=lo, hi=hi)
            out[name] = row
        return out

    out = {"games": int(d.game.nunique()), "games_left_early": int(d[d.left_early].game.nunique()), "skipped": skipped,
           "all_games": block(d), "starter_left": block(d[d.left_early])}
    out["mean_abs_shift"] = {name: {k: float(size[(size.checkpoint == name) & (size.model == k)].p.abs().mean()) for k in "mt"}
                             for name, _ in CHECKPOINTS}
    below = sum(c["all"]["hi"] < 0 for c in out["all_games"].values())
    above = sum(c["all"]["lo"] > 0 for c in out["all_games"].values())
    out["pass"] = dict(below=below, above=above, passed=bool(below >= 2 and above == 0))
    d = d.assign(bin=np.minimum((d.p * 10).astype(int), 9))
    cal = d.groupby(["model", "market", "bin"]).agg(n=("y", "size"), mean_p=("p", "mean"), rate=("y", "mean"))
    gap = cal.assign(e=lambda c: c.n * (c.mean_p - c.rate).abs()).groupby(level=[0, 1]).agg({"e": "sum", "n": "sum"})
    out["mean_calibration_gap"] = {f"{m} {k}": float(v.e / v.n) for (m, k), v in gap.iterrows()}
    safe_out(HERE / "judge.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
