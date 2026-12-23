"""W174.3 score: exclusivity, board sums, risk-free sales, resting seller at both queue bounds (SPEC.md).

Usage: score.py  (reads cache/, writes tables.json and boards.csv)
"""
import csv
import json
import random
import sys
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

import pull

ROOT = next(p for p in pull.HERE.parents if (p / "src").is_dir())
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.quant import money  # noqa: E402

EPS, LOT, DRAWS = 1e-9, 100, 4000
ET = ZoneInfo("America/New_York")


def value(m):
    sv = m["settlement_value_dollars"]
    return float(sv) if sv not in (None, "") else {"yes": 1.0, "no": 0.0}[m["result"]]


def num(x):
    return None if x in (None, "") else float(x)


def quote(candles, cut):
    """(bid, ask, candle end) from the last candle at or before cut, at most 6 h old."""
    best = None
    for end, bid, ask, _ in candles:
        if end <= cut and (best is None or end > best[0]):
            best = (end, num(bid), num(ask))
    if best is None or cut - best[0] > 6 * 3600:
        return None, None, None
    end, bid, ask = best
    return (bid if bid and bid > 0 else None), (ask if ask and ask < 1 else None), end


def prints(trades):
    """(ts, yes price, contracts, taker side) without block prints or repeated ids."""
    seen, out = set(), []
    for t in trades:
        if t.get("is_block_trade") or t["trade_id"] in seen:
            continue
        seen.add(t["trade_id"])
        out.append((pull.ts(t["created_time"]), float(t["yes_price_dollars"]), float(t["count_fp"]), t["taker_side"]))
    return out


def load():
    listed = {}
    for sport in pull.SERIES:
        bs, dropped = pull.boards(sport)
        listed[sport] = (bs, dropped)
    out = []
    for p in sorted((pull.CACHE / "b").glob("*.json")):
        b = json.loads(p.read_text())
        ms, _ = listed[b["sport"]][0][b["event"]]
        series = pull.SERIES[b["sport"]]
        lines = [{"ticker": m["ticker"], "name": m["yes_sub_title"], "v": value(m), "result": m["result"],
                  "c": b["lines"][m["ticker"]]["c"], "p": prints(b["lines"][m["ticker"]]["t"])} for m in ms]
        out.append({**b, "lines": lines, "series": series, "payout": sum(x["v"] for x in lines)})
    return listed, out


def exclusivity(listed):
    out = {}
    for sport, (bs, dropped) in listed.items():
        v = [[value(m) for m in ms] for ms, _ in bs.values()]
        yes = [sum(1 for m in ms if m["result"] == "yes") for ms, _ in bs.values()]
        tot = sorted(map(sum, v))
        sc = [value(m) for ms, _ in bs.values() for m in ms if m["result"] == "scalar"]
        n = len(tot)
        out[sport] = {"boards": n, "dropped": dict(dropped), "lines": sum(map(len, v)),
                      "no_yes": sum(1 for y in yes if y == 0), "one_yes": sum(1 for y in yes if y == 1),
                      "two_yes": sum(1 for y in yes if y > 1), "payout_mean": sum(tot) / n, "payout_max": tot[-1],
                      "payout_p95": tot[int(0.95 * n)], "over_1": sum(1 for t in tot if t > 1.001),
                      "over_1_10": sum(1 for t in tot if t > 1.101), "scalar_lines": len(sc),
                      "scalar_mean": sum(sc) / len(sc) if sc else 0, "scalar_max": max(sc, default=0)}
    return out


def board_sums(boards):
    rows, free = [], []
    for b in boards:
        for h in (6, 2, 0):
            cut = b["start"] - h * 3600
            q = [(x, *quote(x["c"], cut)) for x in b["lines"]]
            bids = [(x, bd, end) for x, bd, _, end in q if bd is not None]
            noask = sum(1 for _, _, a, _ in q if a is None)
            fees = sum(money.fee_rate(b["series"], bd, side="taker") for _, bd, _ in bids)
            sb = sum(bd for _, bd, _ in bids)
            row = {"event": b["event"], "sport": b["sport"], "half": b["half"], "h": h, "lines": len(q), "bid_lines": len(bids),
                   "no_ask": noask, "sum_bid": sb, "sum_ask": sum(a for _, _, a, _ in q if a is not None) if not noask else None,
                   "fees": fees, "payout": b["payout"]}
            rows.append(row)
            if sb - fees > 1 + EPS:
                top = cut - cut % 3600
                same = all(end >= top for _, _, end in bids)
                size = min(sum(n for t, p, n, _ in x["p"] if _ == "no" and top - 3600 < t <= top and p >= bd - EPS)
                           for x, bd, _ in bids)
                free.append({**row, "same_hour": same, "size": size, "dollars": size * (sb - fees - 1),
                             "after_payout_per_set": sb - fees - b["payout"]})
    return rows, free


def rest(b, hours, under=0.0, keep=lambda p: True):
    """Offer LOT contracts on every line with an ask `hours` before start. Per line: (price, v, filled worst, filled best)."""
    post = b["start"] - hours * 3600
    out = []
    for x in b["lines"]:
        bid, ask, _ = quote(x["c"], post)
        if ask is None:
            continue
        p = round(max(ask - under, (bid or 0) + 0.01) if under else ask, 4)
        if not 0 < p < 1 or not keep(p):
            continue
        got = [(px, n) for t, px, n, side in x["p"] if side == "yes" and post < t <= b["start"]]
        worst = min(LOT, sum(n for px, n in got if px > p + EPS))
        best = min(LOT, sum(n for px, n in got if px >= p - EPS))
        out.append((p, x["v"], worst, best))
    return out


def seller(boards, hours=2, under=0.0, keep=lambda p: True, free=()):
    """Per board: {bound: (net dollars, dollars sold, contracts, lines filled, lines offered)}."""
    out = []
    for b in boards:
        lines = rest(b, hours, under, keep)
        r = {"event": b["event"], "offered": len(lines)}
        for k, i in (("worst", 2), ("best", 3)):
            net = prem = n = hit = 0
            for line in lines:
                p, v, f = line[0], line[1], line[i]
                if f <= 0:
                    continue
                net += f * (p - v) - (0.0 if b["series"] in free else money.fee(b["series"], p, f, side="maker"))
                prem += f * p
                n += f
                hit += 1
            r[k] = (net, prem, n, hit)
        out.append(r)
    return out


def hit_bids(boards, hours=2):
    """Added after the SPEC (the block's power line names it): sell one contract to every bid, taker fee, per dollar."""
    pairs = []
    for b in boards:
        net = sold = 0.0
        for x in b["lines"]:
            bid = quote(x["c"], b["start"] - hours * 3600)[0]
            if bid is not None:
                net += bid - x["v"] - money.fee_rate(b["series"], bid, side="taker")
                sold += bid
        pairs.append((net, sold))
    return {"boards": len(pairs), "per_dollar": ratio(pairs), "sold": sum(p for _, p in pairs)}


def ratio(pairs):
    """(net / dollars, 5th, 95th percentile) with boards as the clusters."""
    pairs = list(pairs)
    d = sum(p for _, p in pairs)
    if d <= 0:
        return None
    rng = random.Random(pull.SEED)
    draws = []
    for _ in range(DRAWS):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        den = sum(p for _, p in s)
        if den > 0:
            draws.append(sum(n for n, _ in s) / den)
    draws.sort()
    return [sum(n for n, _ in pairs) / d, draws[int(0.05 * len(draws))], draws[int(0.95 * len(draws))]]


def fill_rates(boards, hours=2):
    """Share of offered lines that filled, split by whether the line then paid half a dollar or more."""
    lines = [x for b in boards for x in rest(b, hours)]
    out = {}
    for name, side in (("paid", [x for x in lines if x[1] >= 0.5]), ("did not pay", [x for x in lines if x[1] < 0.5])):
        out[name] = {"lines": len(side), "worst": sum(1 for x in side if x[2] > 0) / max(1, len(side)),
                     "best": sum(1 for x in side if x[3] > 0) / max(1, len(side))}
    return out


def summary(boards, **kw):
    res = seller(boards, **kw)
    out = {"boards": len(res)}
    for k in ("worst", "best"):
        r = ratio((x[k][0], x[k][1]) for x in res)
        top = sorted(res, key=lambda x: -x[k][0])[3:]
        out[k] = {"per_dollar": r, "net": sum(x[k][0] for x in res), "sold": sum(x[k][1] for x in res),
                  "contracts": sum(x[k][2] for x in res), "lines_filled": sum(x[k][3] for x in res),
                  "lines_offered": sum(x["offered"] for x in res), "winning_boards": sum(1 for x in res if x[k][0] > 0),
                  "without_best3": ratio((x[k][0], x[k][1]) for x in top)}
    return out


BUCKETS = (("under 5c", 0, 0.05), ("5-10c", 0.05, 0.10), ("10-20c", 0.10, 0.20), ("20c+", 0.20, 1.01))
TIMES = (("over 6h", 6, 1e9), ("6h to 2h", 2, 6), ("last 2h", 0, 2))


def flow(boards):
    """Every pre-start print where the taker bought YES: what they paid, what it returned, both sides after fees."""
    cells = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))  # key -> board -> [paid, returned, buyer fee, maker fee]
    for b in boards:
        for x in b["lines"]:
            for t, p, n, side in x["p"]:
                if side != "yes" or t > b["start"]:
                    continue
                h = (b["start"] - t) / 3600
                keys = ["all", "sport " + b["sport"], "half " + b["half"]]
                keys += ["price " + name for name, lo, hi in BUCKETS if lo <= p < hi]
                keys += ["time " + name for name, lo, hi in TIMES if lo <= h < hi]
                fees = (money.fee(b["series"], p, n, side="taker"), money.fee(b["series"], p, n, side="maker"))
                for k in keys:
                    c = cells[k][b["event"]]
                    c[0] += n * p
                    c[1] += n * x["v"]
                    c[2] += fees[0]
                    c[3] += fees[1]
    out = {}
    for k, per in cells.items():
        v = list(per.values())
        out[k] = {"boards": len(v), "paid": sum(c[0] for c in v), "returned": sum(c[1] for c in v),
                  "maker_seller": ratio((c[0] - c[1] - c[3], c[0]) for c in v),
                  "buyer": ratio((c[1] - c[0] - c[2], c[0]) for c in v)}
    return out


def main():
    listed, boards = load()
    judge = [b for b in boards if b["half"] == "judge"]
    rows, free = board_sums(boards)
    t = {"drawn": {s: {h: sum(1 for b in boards if b["sport"] == s and b["half"] == h) for h in ("fit", "judge")}
                   for s in pull.SERIES},
         "calls": pull.calls(), "exclusivity": exclusivity(listed), "risk_free": free}
    sums = {}
    for s in pull.SERIES:
        for h in (6, 2, 0):
            r = [x for x in rows if x["sport"] == s and x["h"] == h]
            full = sorted(x["sum_ask"] for x in r if x["sum_ask"] is not None)
            bid = sorted(x["sum_bid"] for x in r)
            sell = sorted(x["sum_bid"] - x["fees"] for x in r)
            med = lambda a: a[len(a) // 2] if a else None
            sums[f"{s} {h}h"] = {"boards": len(r), "bid_med": med(bid), "bid_max": bid[-1], "ask_full_boards": len(full),
                                 "ask_med": med(full), "bid_over_1": sum(1 for v in bid if v > 1),
                                 "after_fee_over_1": sum(1 for v in sell if v > 1), "fee_med": med(sorted(x["fees"] for x in r))}
    t["sums"] = sums
    t["primary"] = summary(judge)
    t["secondary"] = {
        "post 6h": summary(judge, hours=6), "one cent under": summary(judge, under=0.01),
        "NHL maker fee at venue type (none)": summary(judge, free=("KXNHLFIRSTGOAL",)),
        "fit boards": summary([b for b in boards if b["half"] == "fit"]), "all boards": summary(boards),
        **{"judge " + s: summary([b for b in judge if b["sport"] == s]) for s in pull.SERIES},
        **{"judge " + n: summary(judge, keep=lambda p, lo=lo, hi=hi: lo <= p < hi) for n, lo, hi in BUCKETS}}
    t["hit_bids"] = {"judge": hit_bids(judge), "all": hit_bids(boards)}
    t["flow"] = flow(boards)
    t["fill_rates"] = fill_rates(judge)
    nights = {}
    for s, (bs, _) in listed.items():
        days = defaultdict(int)
        for _, st in bs.values():
            days[datetime.fromtimestamp(st, ET).date()] += 1
        nights[s] = {"boards_per_night": sum(days.values()) / len(days), "nights": len(days)}
    for s in pull.SERIES:
        res = seller([b for b in judge if b["sport"] == s])
        nights[s]["net_per_night"] = {k: sum(x[k][0] for x in res) / max(1, len(res)) * nights[s]["boards_per_night"]
                                      for k in ("worst", "best")}
    t["nights"] = nights
    pull.safe_out(pull.HERE / "tables.json").write_text(json.dumps(t, indent=1, default=str))
    with open(pull.safe_out(pull.HERE / "boards.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})
    print(json.dumps({k: t[k] for k in ("drawn", "calls", "sums", "primary", "nights")}, default=str))
    for k, v in t["secondary"].items():
        print(k, v["boards"], "worst", v["worst"]["per_dollar"], v["worst"]["sold"], "best", v["best"]["per_dollar"])
    for k, v in sorted(t["flow"].items()):
        print(k, "paid %.0f returned %.0f maker %s buyer %s" % (v["paid"], v["returned"], v["maker_seller"], v["buyer"]))
    print("hit bids", t["hit_bids"])
    print("fill rates", t["fill_rates"])
    print("risk-free", len(free))
    for r in free[:20]:
        print({k: r[k] for k in ("event", "h", "half", "sum_bid", "fees", "same_hour", "size", "dollars", "after_payout_per_set", "payout", "bid_lines", "lines")})


if __name__ == "__main__":
    main()
