"""W174.3 step 5: live snapshot of open season and margin boards. Quotes and touch size only, no outcome."""
import json
import urllib.error
from datetime import datetime, timezone

import pull

SERIES = ["KXSB", "KXNBA", "KXNHL", "KXMLB", "KXNFLAFCCHAMP", "KXNFLNFCCHAMP", "KXNBAEAST", "KXNBAWEST",
          "KXNHLEAST", "KXNHLWEST", "KXMLBAL", "KXMLBNL", "KXNFLMVP", "KXNBAMVP", "KXNFLOROTY", "KXNFLDROTY",
          "KXMLBALMVP", "KXMLBNLMVP", "KXMLBALCY", "KXMLBNLCY", "KXNFLAFCEAST", "KXNFLNFCEAST",
          "KXNFLWINMARGIN", "KXNBAWINMARGIN"]
RATE = 0.04


def main():
    def fetch():
        out = {}
        for s in SERIES:
            d = pull.get(f"/events?series_ticker={s}&status=open&with_nested_markets=true&limit=200")
            out[s] = d.get("events", [])
        return {"at": datetime.now(timezone.utc).isoformat(), "series": out}
    snap = pull.cached("season.json", fetch)
    at = pull.ts(snap["at"])
    rows = []
    for s, events in snap["series"].items():
        for e in events:
            ms = [m for m in e.get("markets", []) if m.get("status") == "active"]
            if not ms:
                continue
            bid = [float(m.get("yes_bid_dollars") or 0) for m in ms]
            ask = [float(m.get("yes_ask_dollars") or 0) for m in ms]
            quoted = [(b, a) for b, a in zip(bid, ask) if 0 < a < 1]
            end = max(pull.ts(m.get("expected_expiration_time") or m["close_time"]) for m in ms)
            months = max(0.0, (end - at) / 86400 / 30.44)
            fees = sum(pull_fee(s, b) for b in bid if b > 0)
            # touch: dollars of premium on the offer and bid sides
            ask_usd = sum(float(m.get("yes_ask_size_fp") or 0) * a for m, a in zip(ms, ask) if 0 < a < 1)
            bid_usd = sum(float(m.get("yes_bid_size_fp") or 0) * b for m, b in zip(ms, bid) if b > 0)
            bid_min = min((float(m.get("yes_bid_size_fp") or 0) for m, b in zip(ms, bid) if b > 0), default=0)
            sb, sa = sum(bid), sum(a for _, a in quoted)
            # a seller of every line holds $1 of collateral per board set, less the premium already received
            carry = max(0.0, 1 - sb) * RATE * months / 12
            rows.append({"series": s, "event": e["event_ticker"], "flag_exclusive": e.get("mutually_exclusive"),
                         "lines": len(ms), "no_ask": len(ms) - len(quoted), "sum_bid": round(sb, 3), "sum_ask": round(sa, 3),
                         "taker_fees": round(fees, 3), "bid_min_contracts": bid_min, "ask_touch_usd": round(ask_usd),
                         "bid_touch_usd": round(bid_usd), "months": round(months, 1), "carry_at_4pct": round(carry, 4)})
    pull.safe_out(pull.HERE / "season_boards.json").write_text(json.dumps({"at": snap["at"], "rows": rows}, indent=1))
    print(snap["at"], "empty series:", [s for s, e in snap["series"].items() if not e])
    agg = {}
    for r in rows:
        agg.setdefault(r["series"], []).append(r)
    for s, rs in agg.items():
        m = lambda k: sum(r[k] for r in rs) / len(rs)
        print(f"{s:16} boards {len(rs):3} flag {rs[0]['flag_exclusive']} lines {m('lines'):5.1f} bids {m('sum_bid'):.3f} asks {m('sum_ask'):.3f} "
              f"fees {m('taker_fees'):.3f} noask {m('no_ask'):.1f} min_bid_ct {m('bid_min_contracts'):.0f} ask$ {m('ask_touch_usd'):.0f} "
              f"bid$ {m('bid_touch_usd'):.0f} months {m('months'):.1f} carry {m('carry_at_4pct'):.4f}")


def pull_fee(series, price):
    import sys
    root = next(p for p in pull.HERE.parents if (p / "src").is_dir())
    sys.path.insert(0, str(root / "src"))
    from prediction_market_bot.quant import money
    return money.fee_rate(series, price, side="taker")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        raise SystemExit(str(e))
