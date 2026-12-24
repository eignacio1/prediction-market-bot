"""W176.6 box read: what PM_ORDER_PERMIT=on would have said about the logged demo orders. Read-only: writes nothing, places nothing.

Counts, permits and dollars at risk only. No fill, settlement, outcome or P&L field is read. The permit log is not needed: every
order is decided again, in time order, against the orders that would have been open. A "night" is the UTC day of (ts - 12 h).
Usage: PYTHONPATH=src python 12_EXPLORATORY/order_permit/replay.py [--days 7]
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from prediction_market_bot.c4_risk_engine import slate_exposure as se
from prediction_market_bot.decision_trees import order_permit as op
from prediction_market_bot.decision_trees import order_permit_io as opm

NIGHT_DRAWS = 4000  # the box has 1 GB: a night of ~2,000 orders stays under 100 MB


def when(ts) -> datetime | None:
    try:
        d = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def read_orders(since: datetime) -> tuple[list, Counter]:
    """(accepted orders since ``since`` in time order, rows left out by reason)."""
    out, left = [], Counter()
    for stream, path in opm.order_logs().items():
        for r in opm._rows(path):
            if r.get("event") not in opm.ORDER_EVENTS or not r.get("ok"):
                continue
            t = when(r.get("ts"))
            if t is None:
                left[f"{stream}: no timestamp"] += 1
                continue
            if t < since:
                continue
            o = {k: r.get(k) for k in (*opm.CARRIED, "side", "price_yes", "stake_usd")}
            if stream == "scorer_rest":
                o["side"], o["price_yes"] = o["side"] or "yes", r.get("price") if o["price_yes"] is None else o["price_yes"]
            out.append((t, stream, o))
    out.sort(key=lambda x: x[0])
    return out, left


def replay(orders: list, config: dict) -> list:
    """One (time, stream, order, permit or None) per order. None = the stream has no permit (it still counts against its game)."""
    opened: dict = defaultdict(list)
    used: dict = defaultdict(set)
    out = []
    for t, stream, o in orders:
        game = se.game_key(o.get("ticker"))
        p = None if stream not in op.STREAMS else op.decide(stream, o, config, [], opened[game] if game else [], used, t.date())
        if p is None or p.allow:
            if game:
                opened[game].append(o)
            for tid in (p.tests if p else ()):
                used[tid].add(p.game)
        out.append((t, stream, o, p))
    return out


def worst(orders: list) -> float:
    legs = [x for x in (op.make_leg(o.get("ticker"), o.get("side"), o.get("price_yes"), o.get("stake_usd")) for o in orders) if x]
    return se.report(legs, n=NIGHT_DRAWS)["expected_shortfall_1pct_usd"] if legs else 0.0


def summary(done: list, label: str) -> list:
    by = Counter((s, p.kind if p else "UNGATED", (p.test_id or "-") if p else "-") for _, s, _, p in done)
    lines = [f"== {label}: orders by stream, permit, test"] + [f"{s:18} {k:10} {t:20} {n}" for (s, k, t), n in sorted(by.items())]
    lines.append("== reasons an order would be withheld")
    why = Counter((s, p.reason.split(":")[0]) for _, s, _, p in done if p and not p.allow)
    lines += [f"{s:18} {r} : {n}" for (s, r), n in sorted(why.items())] or ["none"]
    nights: dict = defaultdict(list)
    for t, _, o, p in done:
        nights[(t - timedelta(hours=12)).date()].append((o, p))
    lines.append("== night: orders before -> after, worst 1% USD before -> after, unpriced")
    for night, rows in sorted(nights.items()):
        before = [o for o, _ in rows]
        after = [o for o, p in rows if p is None or p.allow]
        unpriced = sum(op.make_leg(o.get("ticker"), o.get("side"), o.get("price_yes"), o.get("stake_usd")) is None for o in before)
        lines.append(f"{night} {len(before):5} -> {len(after):5}   {worst(before):9.2f} -> {worst(after):9.2f}   {unpriced}")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    days = ap.parse_args(argv).days
    with opm.CONFIG_PATH.open("rb") as fh:
        config = op.load_config(opm.tomllib.load(fh))
    orders, left = read_orders(datetime.now(timezone.utc) - timedelta(days=days))
    print(f"order permit replay, last {days} days: {len(orders)} accepted demo orders; game limit {config['game_limit_usd']:.2f} USD")
    for stream, path in opm.order_logs().items():
        print(f"log {stream:18} {'present' if path.exists() else 'ABSENT'}  {sum(s == stream for _, s, _ in orders)}")
    for k, n in sorted(left.items()):
        print(f"left out: {k} {n}")
    print("\n".join(summary(replay(orders, config), "committed budgets")))
    # the one choice left to the window: the same orders with the serving-map entry under the per-game limit
    capped = {**config, "tests": [{**t, "cap_exempt": False} if t["id"] == "LEAF-MAP-FWD" else t for t in config["tests"]]}
    print("\n".join(summary(replay(orders, capped), "if LEAF-MAP-FWD were under the game limit")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
