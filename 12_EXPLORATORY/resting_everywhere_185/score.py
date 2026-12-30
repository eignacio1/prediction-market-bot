"""W185.3 steps 3-5 (SPEC.md): 184.3's rule, unchanged, on each new kind; Holm over every kind and side together. Judged once.
    python3.11 12_EXPLORATORY/resting_everywhere_185/score.py <raw>"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "resting_184"), str(HERE.parent / "nba_props_tree_182")]

import analyze  # noqa: E402
import resting as R  # noqa: E402  (184.3: quote, limit_price, first_fill, describe, judge)
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs.choice_cost import price_range  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402

PLACE, CANCEL, OFFER = 240, 30, "inside1"       # 184.3's setting; nothing else is judged
KINDS = {"KXNFLRECYDS": ("NFL", "NFL_PLAYER_REC_YDS"), "KXNFLRSHYDS": ("NFL", "NFL_PLAYER_RUSH_YDS"),
         "KXNFLPASSYDS": ("NFL", "NFL_PLAYER_PASS_YDS"), "KXNFLREC": ("NFL", "NFL_PLAYER_RECEPTIONS"),
         "KXNFLANYTD": ("NFL", "NFL_PLAYER_ANYTIME_TD"), "KXNHLPTS": ("NHL", "NHL_PLAYER_POINTS"),
         "KXNHLGOAL": ("NHL", "NHL_PLAYER_GOALS"), "KXNHLAST": ("NHL", "NHL_PLAYER_ASSISTS"),
         "KXNBATOTAL": ("NBA", "NBA_GAME_TOTAL"), "KXNBATEAMTOTAL": ("NBA", "NBA_TEAM_TOTAL")}


def orders(candles, start, day, settle, series):
    """The two orders of one market (none when there is no two-sided quote at the placing time)."""
    ts = [c[0] for c in candles]
    t, end = start - 60 * PLACE, start - 60 * CANCEL
    q = R.quote(candles, ts, t)
    if q is None:
        return
    q_end = R.quote(candles, ts, end)
    at = f"{day}T12:00:00+00:00"
    mid = (q[0] + q[1]) / 2
    for side in ("over", "under"):
        over = side == "over"
        pay = settle if over else 1 - settle

        def take(b, a):
            p = a if over else 1 - b
            return pay - p - fee_rate(series, round(p, 4), "taker", at=at)

        price = R.limit_price(OFFER, side, *q)
        if price is None:
            continue
        worst, best = R.first_fill(candles, ts, t, end, side, price)
        net = pay - price - fee_rate(series, price, "maker", at=at)
        row = dict(side=side, price=price, range=price_range(mid), net=net, worst=worst is not None, best=best is not None,
                   take_now=take(*q), take_late=take(*q_end) if q_end else 0.0, spread=q[1] - q[0], mid=mid, pay_yes=settle)
        row["contracts"] = 0.0 if worst is None else sum(c[5] for c in candles[R.bisect_right(ts, worst - 1):R.bisect_right(ts, end)])
        for k, f in (("worst", worst), ("best", best)):
            m = R.quote(candles, ts, f + 300) if f is not None else None
            row[f"move_{k}"] = None if m is None else ((m[0] + m[1]) / 2 if over else 1 - (m[0] + m[1]) / 2) - price
        yield row


def load(raw: Path):
    digest, rows, table = hashlib.sha256(), [], {}
    for f in sorted(raw.glob("N*/*.json.gz")):
        blob = f.read_bytes()
        digest.update(f.name.encode() + hashlib.sha256(blob).digest())
        g = json.loads(gzip.decompress(blob))
        game = f"{g['game']['sport']}:{g['game']['gid']}"
        if g["game"]["date"] >= "2026-08-01":
            raise SystemExit(f"a game outside 2025-26: {f}")
        for m in g["rows"]:
            c = m["candles"]
            t = table.setdefault(m["series"], {"markets": 0, "with_candles": 0, "quoted_at_240": 0, "settled": 0, "spreads": [],
                                              "trades_in_window": [], "games": set(), "first": "9", "last": "0"})
            t["markets"] += 1
            t["with_candles"] += bool(c)
            t["settled"] += m["settle"] is not None
            t["games"].add(game)
            t["first"], t["last"] = min(t["first"], g["game"]["date"]), max(t["last"], g["game"]["date"])
            start = g["game"]["start"]
            q = R.quote(c, [x[0] for x in c], start - 60 * PLACE)
            if q:
                t["quoted_at_240"] += 1
                t["spreads"].append(q[1] - q[0])
            t["trades_in_window"].append(sum(x[5] for x in c if start - 60 * PLACE < x[0] <= start - 60 * CANCEL))
            if m["settle"] is None:
                continue
            for r in orders(c, start, g["game"]["date"], float(m["settle"]), m["series"]):
                r.update(game=game, date=g["game"]["date"], stat=m["series"], ticker=m["ticker"])
                rows.append(r)
    for t in table.values():
        t["games"] = len(t["games"])
        t["median_spread"] = round(float(np.median(t.pop("spreads"))), 4) if t["quoted_at_240"] else None
        v = t.pop("trades_in_window")
        t["median_contracts_240_to_30"] = round(float(np.median(v)), 1)
    d = pd.DataFrame(rows)
    d["w_worst"] = np.where(d.worst, d.net, 0.0)
    d["w_best"] = np.where(d.best, d.net, 0.0)
    d["post_take"] = np.where(d.worst, d.net, d.take_late)
    d["block"] = 0
    for s in d.stat.unique():                          # six date blocks inside each kind's own season
        i = d.stat == s
        games = d.loc[i, ["game", "date"]].drop_duplicates()
        d.loc[i, "block"] = d.loc[i, "date"].map(dict(zip(games.date, analyze.blocks(games))))
    return d, table, digest.hexdigest()


def verdict(r: dict) -> str:
    """pass; fail = could have shown +2c (80% power at its own clustered error) and did not; else short."""
    return "pass" if r["pass"] else "fail" if r["games_needed_for_2c"] <= r["games"] else "short"


def main(raw: Path) -> None:
    d, table, digest = load(raw)
    kinds = R.judge(d)
    for r in kinds.values():
        r["verdict"] = verdict(r)
        r["se"] = None
    for k, r in kinds.items():
        s, side = k.split(":")
        t = d[(d.stat == s) & (d.side == side)]
        r["se"] = round(R.se_clustered(t, "w_worst"), 5)
        r["through"] = str(t.date.max())[:10]
    hit = {}
    for s, t in d[d.side == "over"].groupby("stat"):
        x = t.assign(gap=t.pay_yes - t.mid)
        hit[s] = {"markets": len(t), "games": int(t.game.nunique()), "mid": round(float(t.mid.mean()), 4),
                  "hit": round(float(t.pay_yes.mean()), 4), "hit_minus_mid": R.ci(x, "gap")}
    ranges = {f"{s}:{side}:{rg}": R.describe(t) for (s, side, rg), t in d.groupby(["stat", "side", "range"])}
    res = {"inputs_sha256": digest, "rule": [OFFER, PLACE, CANCEL], "tried": len(kinds), "orders": len(d), "kinds": kinds,
           "exists": table, "hit_rates": hit, "ranges": ranges}
    safe_out(HERE / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")
    for s, t in table.items():
        print(s, {k: v for k, v in t.items()})
    for k, r in sorted(kinds.items()):
        w = r["worth_worst"]
        print(f"{k:22s} g={r['games']:4d} n={r['orders']:5d} fill {r['fill_worst']:.3f}/{r['fill_best']:.3f} worth {100*w['mean']:+.2f}c "
              f"se {100*r['se']:.2f} lo {100*w['lo']:+.2f} best {100*r['worth_best']['mean']:+.2f} take {100*r['take_now']['mean']:+.2f} "
              f"p_holm {r['p_holm']} halves {r['halves']} need {r['games_needed_for_2c']} {r['verdict']}")
    for s, h in hit.items():
        print(s, "hit", h["hit"], "mid", h["mid"], h["hit_minus_mid"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
