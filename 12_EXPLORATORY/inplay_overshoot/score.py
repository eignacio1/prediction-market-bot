"""W172.3 score: jumps, fade / follow net, per SPEC.md. Reads raw/ (or jumps.csv with --from-table).

  python3 12_EXPLORATORY/inplay_overshoot/score.py [--from-table]   # writes jumps.csv and results.json
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.inference import benjamini_hochberg, cluster_bootstrap  # noqa: E402


def fee_each(price):
    """Taker fee per contract, W172 fee addendum (Kalshi series endpoint, read 12-23).

    Same for every NBA, NFL, NHL and MLB series. kalshi_fees.json is stale (block 172.6 owns it).
    """
    return 0.07 * price * (1 - price)

SEED, MOVE, SPLIT = 1723, 0.08, datetime(2026, 7, 1, tzinfo=timezone.utc).timestamp()
DUR = {"NBA": 150, "NHL": 160, "NFL": 190, "MLB": 170}
EXITS = {"settle": None, "10m": 600, "30m": 1800}
EPS = 1e-9
_N = NormalDist()


def grid(candles: list) -> dict:
    """{minute close ts: (bid, ask, volume)}; a missing minute or missing side carries the last quote, volume 0."""
    rows = {int(c[0]): c for c in candles}
    if not rows:
        return {}
    out, bid, ask = {}, None, None
    for t in range(min(rows), max(rows) + 60, 60):
        c = rows.get(t)
        if c:
            bid = c[1] if c[1] is not None else bid
            ask = c[2] if c[2] is not None else ask
        if bid is not None and ask is not None:
            out[t] = (bid, ask, (c[3] or 0.0) if c else 0.0)
    return out


def usable(q) -> bool:
    if q is None or not (q[0] > 0 and q[1] < 1 and q[1] >= q[0]):
        return False
    return 0.05 - EPS <= (q[0] + q[1]) / 2 <= 0.95 + EPS


def find_jumps(g: dict, start: float, close: float) -> list:
    """[(t, k, signed move, mid before, mid at t)], first three, >= 10 minutes apart."""
    out = []
    for t in sorted(g):
        if t > close or len(out) == 3:
            break
        if (out and t - out[-1][0] < 600) or not usable(g[t]):
            continue
        mid = (g[t][0] + g[t][1]) / 2
        best = None
        for k in (1, 2, 3):
            s = t - 60 * k
            if s < start or not usable(g.get(s)):
                continue
            ref = (g[s][0] + g[s][1]) / 2
            if abs(mid - ref) >= MOVE - EPS and (best is None or abs(mid - ref) > abs(best[2]) + EPS):
                best = (t, k, mid - ref, ref, mid)
        if best:
            out.append(best)
    return out


def trade(g: dict, series: str, buy_yes: bool, entry_ts: int, close: float, y: float) -> dict | None:
    """Net per contract by exit for one side bought at the touch of the quote closing at entry_ts."""
    if entry_ts > close or entry_ts not in g:
        return None
    bid, ask, _ = g[entry_ts]
    q = ask if buy_yes else round(1.0 - bid, 4)
    if not 0 < q < 1:
        return None
    cost = q + fee_each(q)
    settle = y if buy_yes else 1.0 - y
    res = {"q": q}
    for name, h in EXITS.items():
        x = None if h is None else entry_ts + h
        if x is None or x > close or x not in g:
            res[name] = settle - cost
        else:
            v = g[x][0] if buy_yes else round(1.0 - g[x][1], 4)
            v = min(1.0, max(0.0, v))
            res[name] = v - cost - (fee_each(v) if 0 < v < 1 else 0.0)
    return res


def build_table() -> tuple[list, dict]:
    raw = os.path.join(HERE, "raw")
    mk = {m["event"]: m for m in map(json.loads, open(os.path.join(raw, "markets.jsonl")))}
    rows, counts = [], Counter()
    for line in open(os.path.join(raw, "candles.jsonl")):
        d = json.loads(line)
        m = mk[d["event"]]
        sport = m["sport"]
        fit = m["start"] < SPLIT
        counts[f"{sport} pulled"] += 1
        if d["err"] or not d["c"]:
            counts[f"{sport} no_candles"] += 1
            continue
        if m["y"] is None:
            counts[f"{sport} no_outcome"] += 1
            continue
        y, g = float(m["y"]), grid(d["c"])
        counts[f"{sport} {'fit' if fit else 'judge'}_games"] += 1
        jumps = find_jumps(g, m["start"], m["close"])
        counts[f"{sport} {'fit' if fit else 'judge'}_games_with_jump"] += bool(jumps)
        for t, k, move, before, at in jumps:
            up = move > 0
            elapsed = (t - m["start"]) / 60
            r = {"event": d["event"], "sport": sport, "fit": int(fit), "t": t, "k": k, "move": round(move, 4),
                 "before": round(before, 4), "p_side": round(at if up else 1 - at, 4), "won": y if up else 1 - y,
                 "quarter": min(4, int(elapsed / DUR[sport] * 4) + 1), "elapsed_min": round(elapsed, 1)}
            e = g.get(t + 60)
            r["spread"] = round(e[1] - e[0], 4) if e and t + 60 <= m["close"] else ""
            r["entry_volume"] = e[2] if e and t + 60 <= m["close"] else ""
            for side, buy_yes in (("fade", not up), ("follow", up)):
                for tag, delay in (("", 60), ("_late", 120)):
                    res = trade(g, m["series"], buy_yes, t + delay, m["close"], y)
                    for ex in EXITS:
                        r[f"{side}_{ex}{tag}"] = "" if res is None else round(res[ex], 6)
            rows.append(r)
    return rows, dict(counts)


def stats(rows: list, col: str, boot: int = 2000) -> dict:
    games = defaultdict(list)
    for r in rows:
        if r[col] != "":
            games[r["event"]].append(float(r[col]))
    n, g = sum(map(len, games.values())), len(games)
    if g < 2:
        return {"n": n, "games": g, "net": None, "lo": None, "hi": None, "se": None, "p": None, "mde": None}
    mean, lo, hi = cluster_bootstrap(games, b=boot, seed=SEED, alpha=0.10)
    se = math.sqrt(sum((sum(v) - len(v) * mean) ** 2 for v in games.values()) / (g - 1) * g) / n
    return {"n": n, "games": g, "net": mean, "lo": lo, "hi": hi, "se": se,
            "p": 1 - _N.cdf(mean / se) if se > 0 else None, "mde": (1.645 + 0.842) * se}


def size_of(r: dict) -> str:
    a = abs(float(r["move"]))
    return "8-12c" if a < 0.12 - EPS else "12-20c" if a < 0.20 - EPS else "20c+"


def toward(r: dict) -> str:
    before, up = float(r["before"]), float(r["move"]) > 0
    return "favourite" if (before >= 0.5 if up else before < 0.5) else "underdog"


def spread_of(r: dict) -> str | None:
    if r["spread"] == "":
        return None
    s = float(r["spread"])
    return "<=1c" if s <= 0.01 + EPS else "2c" if s <= 0.02 + EPS else "3c+"


DIMS = {"sport": lambda r: r["sport"], "size": size_of, "toward": toward, "quarter": lambda r: f"Q{r['quarter']}",
        "spread": spread_of}


def score(rows: list) -> dict:
    for r in rows:
        r["fit"] = int(r["fit"])
    fit, judge = [r for r in rows if r["fit"]], [r for r in rows if not r["fit"]]
    out = {"pooled": {}, "cells": [], "calibration": {}, "by_sport_pooled": {}}
    for name, part in (("fit", fit), ("judge", judge)):
        out["pooled"][name] = {f"{s}_{x}{t}": stats(part, f"{s}_{x}{t}")
                               for s in ("fade", "follow") for x in EXITS for t in ("", "_late")}
        cal = [dict(r, gap=float(r["p_side"]) - float(r["won"])) for r in part]
        buckets = {"all": cal}
        for r in cal:
            buckets.setdefault(f"p{min(9, int(float(r['p_side']) * 10)) / 10:.1f}", []).append(r)
        out["calibration"][name] = {
            k: {"n": len(v), "games": len({r["event"] for r in v}),
                "p": sum(float(r["p_side"]) for r in v) / len(v), "won": sum(float(r["won"]) for r in v) / len(v),
                "p_minus_won": stats(v, "gap")} for k, v in sorted(buckets.items()) if v}
        out["by_sport_pooled"][name] = {
            s: {side: stats([r for r in part if r["sport"] == s], f"{side}_settle") for side in ("fade", "follow")}
            for s in DUR}
    for dim, key in DIMS.items():
        for level in sorted({key(r) for r in rows if key(r) is not None}):
            f = [r for r in fit if key(r) == level]
            j = [r for r in judge if key(r) == level]
            for side in ("fade", "follow"):
                for ex in EXITS:
                    col = f"{side}_{ex}"
                    a = stats(f, col)
                    c = {"dim": dim, "level": level, "side": side, "exit": ex, "fit": a, "judge": stats(j, col),
                         "late": stats(j, col + "_late"),
                         "chosen": bool(a["net"] is not None and a["net"] > 0 and a["games"] >= 30)}
                    out["cells"].append(c)
    tested = [c for c in out["cells"] if c["chosen"] and c["judge"]["games"] >= 30 and c["judge"]["p"] is not None]
    flags = benjamini_hochberg([c["judge"]["p"] for c in tested], 0.10) if tested else []
    for c in out["cells"]:
        c["bh"] = c["survives"] = False
    for c, f in zip(tested, flags):
        c["bh"] = bool(f)
        c["survives"] = bool(f and c["judge"]["lo"] > 0 and (c["late"]["net"] or 0) > 0)
    out["family"] = {"cells": len(out["cells"]), "chosen": sum(c["chosen"] for c in out["cells"]), "tested": len(tested),
                     "bh": sum(c["bh"] for c in out["cells"]), "survivors": sum(c["survives"] for c in out["cells"])}
    return out


def main() -> None:
    table = os.path.join(HERE, "jumps.csv")
    if "--from-table" in sys.argv:
        rows = list(csv.DictReader(open(table)))
        counts = json.load(open(os.path.join(HERE, "results.json")))["counts"]
    else:
        rows, counts = build_table()
        with open(safe_out(table), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    out = score(rows)
    out["counts"], out["jumps"] = counts, len(rows)
    with open(safe_out(os.path.join(HERE, "results.json")), "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)

    def fmt(s):
        if s["net"] is None:
            return f"n={s['n']} g={s['games']}"
        return f"{100 * s['net']:+.2f}c [{100 * s['lo']:+.2f},{100 * s['hi']:+.2f}] n={s['n']} g={s['games']} mde={100 * s['mde']:.2f}c"

    print(json.dumps(counts, sort_keys=True), "jumps", len(rows), "family", out["family"])
    for part in ("fit", "judge"):
        for k, s in out["pooled"][part].items():
            print(part, "pooled", k, fmt(s))
        for k, v in out["calibration"][part].items():
            print(part, "cal", k, v["n"], round(v["p"], 4), round(v["won"], 4), fmt(v["p_minus_won"]))
        for sport, v in out["by_sport_pooled"][part].items():
            print(part, "sport", sport, "fade", fmt(v["fade"]), "| follow", fmt(v["follow"]))
    for c in out["cells"]:
        if c["chosen"]:
            print("CHOSEN", c["dim"], c["level"], c["side"], c["exit"], "fit", fmt(c["fit"]), "judge", fmt(c["judge"]),
                  "late", fmt(c["late"]), "bh", c["bh"], "SURVIVES" if c["survives"] else "")


if __name__ == "__main__":
    main()
