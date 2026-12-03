"""W138.3 read-only summary of POT_OF_GOLD net per contract on the settled shadow rows (descriptive; NOT a scored look).
Streams the box's settled rows (memory-light: only pot rows are kept, as per-game tuples), applies the same dedupe key as
quant/retro_route.dedupe except the MONEYLINE keep-higher-mid rule (moneyline pot rows are 0.2% of the pot rows), and the
same net as quant/retro_route.extra_nets["POT_OF_GOLD"]. Output JSON: per (sport, market_type) family the moments of the
per-contract net and one [look, s_g, B_g, n_g] tuple per game: s_g = sum of nets, B_g = sum of all-in costs (the stake at
risk), n_g = rows. Run on the box:  nice python3 scripts/w138_3_pot_summary.py > pot_summary.json   (PYTHONPATH=src)."""
import collections
import glob
import json
import math
import os
import sys

from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.quant import retro_route as rr
from prediction_market_bot.quant.longshot_bias import BUY_LONGSHOT, route_side


def _rows(shadow_dir, nhl_dir):
    for p in sorted(glob.glob(os.path.join(shadow_dir, "settled", "*.jsonl"))):
        with open(p, errors="ignore") as fh:
            for line in fh:
                if line.strip():
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    yield r, r.get("y")
    for p in sorted(glob.glob(os.path.join(nhl_dir, "NHL_*.jsonl"))):
        out = {}
        for q in glob.glob(os.path.join(nhl_dir, "settled", os.path.basename(p))):
            with open(q, errors="ignore") as fh:
                for line in fh:
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    out[(r.get("market_ticker"), r.get("run_id"))] = r.get("outcome")
        with open(p, errors="ignore") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                yield r, out.get((r.get("market_ticker"), r.get("run_id")))


def moments(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else float("nan")
    sk = (sum((x - m) ** 3 for x in xs) / n) / sd ** 3 if n > 2 and sd > 0 else float("nan")
    wins = sum(1 for x in xs if x > 0)
    return {"rows": n, "mean": round(m, 5), "sd": round(sd, 5), "skew": round(sk, 3), "win_share": round(wins / n, 5),
            "zero_or_loss_share": round(1 - wins / n, 5), "max": round(max(xs), 4), "min": round(min(xs), 4)}


def main(shadow_dir="exp_output/PREGAME_SHADOW", nhl_dir="data/shadow/nhl"):
    seen, per = set(), collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0]))
    nets = collections.defaultdict(list)
    seen_rows = 0
    for r, y in _rows(shadow_dir, nhl_dir):
        try:
            if r.get("yes_bid") is None or r.get("yes_ask") is None or y is None:
                continue
            b, a = float(r["yes_bid"]), float(r["yes_ask"])
            if not (0.0 < b < a < 1.0):
                continue
            k = (r["market_ticker"], r.get("run_id"))
            if k in seen:
                continue
            seen.add(k)
            seen_rows += 1
            side = route_side(BUY_LONGSHOT, float(r["mid"]))
            if not side:
                continue
            x = rr.side_net({"market_ticker": r["market_ticker"], "yes_bid": b, "yes_ask": a, "y": float(y)}, side.upper())
            c = min(0.99, max(0.01, 1.0 - x if x > 0 else -x))
            fam = f"{str(r['sport']).upper()}|{r['market_type']}"
            g = per[fam][(rr.game_id(r), P.look_index(r["start_time_utc"]))]
            g[0] += x
            g[1] += c
            g[2] += 1
            nets[fam].append(x)
        except (KeyError, ValueError, TypeError):
            continue
    out = {"schema": 1, "rows_deduped_all": seen_rows, "families": {}}
    for fam, d in sorted(per.items()):
        out["families"][fam] = {"net": moments(nets[fam]), "games": len(d),
                                "per_game": sorted([lk, round(s, 6), round(bb, 6), n] for (_, lk), (s, bb, n) in d.items())}
    json.dump(out, sys.stdout, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
