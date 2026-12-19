#!/usr/bin/env python3
"""READ-ONLY (W164.1): how often does the Kalshi DEMO answer a combo RFQ, and how fast, and at what price versus ours?

Streams exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl once (cron ``combo_rfq_demo.py`` writes it, one record per event) and prints, per UTC night
since the first record (= since it was installed): RFQs SENT (rfq_created), ANSWERED (a ``quote`` record), no_quote (waited out the poll window),
not_listed_on_demo, rfq_failed; answer rate = answered / sent; answer latency (``time_to_quote_s``: median, p90, max); and the answered price versus
ours: the YES price we would pay (1 - no_bid) minus our engine_p, and minus the legs' product, plus the overround of the two-sided answer.
COUNTS AND PRICES ONLY: no settlement, outcome or P&L column (rule 3). Writes nothing. One pooled line at the end, one PRICE line per night.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
LEDGER = REPO / "exp_output" / "COMBO_RFQ_DEMO" / "COMBO_RFQ_DEMO.jsonl"


def _q(xs: list, p: float):
    if not xs:
        return None
    s = sorted(xs)
    return s[min(len(s) - 1, int(p * (len(s) - 1) + 0.5))]


def _med(xs):
    return _q(xs, 0.5)


def read(path: Path = LEDGER) -> dict:
    from prediction_market_bot.io_jsonl import iter_lines
    nights: dict = defaultdict(lambda: dict(sent=0, answered=0, no_quote=0, not_listed=0, failed=0, lat=[], yes_eng=[], yes_prod=[], over=[], buy_yes=[], eng=[]))
    first = last = None
    if not path.exists():
        return dict(nights={}, first=None, last=None, ledger=str(path), exists=False)
    for line in iter_lines(path):                       # streamed: one record held at a time
        try:
            r = json.loads(line)
        except ValueError:
            continue
        day, ev = r.get("day"), r.get("event")
        if not day:
            continue
        first = first or r.get("ts_utc")
        last = r.get("ts_utc") or last
        n = nights[day]
        if ev == "rfq_created":
            n["sent"] += 1
        elif ev == "quote":
            n["answered"] += 1
            if r.get("time_to_quote_s") is not None:
                n["lat"].append(float(r["time_to_quote_s"]))
            if r.get("yes_minus_engine") is not None:
                n["yes_eng"].append(float(r["yes_minus_engine"]))
            if r.get("yes_minus_product") is not None:
                n["yes_prod"].append(float(r["yes_minus_product"]))
            if r.get("overround") is not None:
                n["over"].append(float(r["overround"]))
            if r.get("buy_yes_price") is not None:
                n["buy_yes"].append(float(r["buy_yes_price"]))
                if r.get("engine_p") is not None:
                    n["eng"].append(float(r["engine_p"]))
        elif ev == "no_quote":
            n["no_quote"] += 1
        elif ev == "not_listed_on_demo":
            n["not_listed"] += 1
        elif ev == "rfq_failed":
            n["failed"] += 1
    return dict(nights=dict(nights), first=first, last=last, ledger=str(path), exists=True)


def _r(x, k=4):
    return None if x is None else round(x, k)


def summarize(res: dict) -> dict:
    rows, tot = [], defaultdict(list)
    sent = answered = 0
    for day in sorted(res["nights"]):
        n = res["nights"][day]
        sent += n["sent"]
        answered += n["answered"]
        for k in ("lat", "yes_eng", "yes_prod", "over", "buy_yes", "eng"):
            tot[k] += n[k]
        rows.append(dict(day=day, sent=n["sent"], answered=n["answered"], answer_rate=_r(n["answered"] / n["sent"], 3) if n["sent"] else None,
                         no_quote=n["no_quote"], not_listed=n["not_listed"], rfq_failed=n["failed"],
                         lat_med_s=_r(_med(n["lat"]), 1), lat_p90_s=_r(_q(n["lat"], 0.9), 1), lat_max_s=_r(max(n["lat"]) if n["lat"] else None, 1),
                         answered_yes_price_med=_r(_med(n["buy_yes"])), our_engine_p_med=_r(_med(n["eng"])),
                         yes_minus_engine_med=_r(_med(n["yes_eng"])), yes_minus_product_med=_r(_med(n["yes_prod"])), overround_med=_r(_med(n["over"]))))
    pooled = dict(nights=len(rows), sent=sent, answered=answered, answer_rate=_r(answered / sent, 3) if sent else None,
                  not_listed=sum(r["not_listed"] for r in rows), rfq_failed=sum(r["rfq_failed"] for r in rows), no_quote=sum(r["no_quote"] for r in rows),
                  lat_med_s=_r(_med(tot["lat"]), 1), lat_p90_s=_r(_q(tot["lat"], 0.9), 1),
                  yes_minus_engine_med=_r(_med(tot["yes_eng"])), yes_minus_product_med=_r(_med(tot["yes_prod"])), overround_med=_r(_med(tot["over"])))
    return dict(rows=rows, pooled=pooled, first=res["first"], last=res["last"])


def main(argv=None) -> int:
    path = Path(argv[0]) if argv else LEDGER
    res = read(path)
    if not res["exists"]:
        print(json.dumps({"event": "POT_OF_GOLD_RFQ_ANSWERS", "error": "ledger_missing", "ledger": res["ledger"]}))
        return 0
    s = summarize(res)
    print(f"RFQ answers since {s['first']} (last {s['last']}); ledger {res['ledger']}")
    print("day         sent answered rate  no_quote not_listed failed  lat_med lat_p90 lat_max  yes_px  eng_p  yes-eng yes-prod overround")
    for r in s["rows"]:
        print(f"{r['day']}  {r['sent']:4d} {r['answered']:8d} {str(r['answer_rate']):>5}  {r['no_quote']:8d} {r['not_listed']:10d} {r['rfq_failed']:6d}  "
              f"{r['lat_med_s']!s:>7} {r['lat_p90_s']!s:>7} {r['lat_max_s']!s:>7}  {r['answered_yes_price_med']!s:>6} {r['our_engine_p_med']!s:>6} "
              f"{r['yes_minus_engine_med']!s:>7} {r['yes_minus_product_med']!s:>8} {r['overround_med']!s:>8}")
    print("POT_OF_GOLD_RFQ_ANSWERS_JSON " + json.dumps(s["pooled"], sort_keys=True))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from prediction_market_bot.memory_guard import peak_rss_mb
    print(f"peak_rss_mb={peak_rss_mb()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
