"""W169.1, BOX, read-only on every ledger; public GETs only; no order. Price vs engine vs result on combos.

  combo_box_settle.py rfq     every ANSWERED demo RFQ in COMBO_RFQ_DEMO.jsonl: quoted YES (1 - no_bid), the engine_p logged at the RFQ, and
                              the result settled leg by leg on the production exchange (legs read from the demo combo market). Settled rows are cached (exp_output/COMBO_RFQ_SETTLE/settled.jsonl), so each run
                              only asks for the unsettled ones and n grows as nights settle.
  combo_box_settle.py public  the committed public sample (w169_1_public_combos.jsonl.gz): the traded price, OUR PRICE = the product of the latest
                              shadow-ledger p of each leg at or before the trade (p or 1 - p by side), and the result. A product is not the joint
                              engine: exact only if legs are independent, so same-game combos are tabled apart.
Descriptive: no pre-registration, no verdict rule, nothing is routed by this file.
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "12_EXPLORATORY" / "pot_of_gold"))
sys.path.insert(0, str(ROOT / "src"))
import combo_public_settle as CP  # noqa: E402
from prediction_market_bot.io_jsonl import iter_ledger_lines, iter_lines, ledger_files  # noqa: E402
from prediction_market_bot.memory_guard import peak_rss_mb  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

RFQ_LEDGER = ROOT / "exp_output" / "COMBO_RFQ_DEMO" / "COMBO_RFQ_DEMO.jsonl"
CACHE = ROOT / "exp_output" / "COMBO_RFQ_SETTLE" / "settled.jsonl"
SHADOW = (("exp_output/PREGAME_SHADOW", "*.jsonl"), ("exp_output/PREGAME_SHADOW_EXP047", "NBAENG_*.jsonl"), ("data/shadow/nhl", "*.jsonl"))
DEMO = "https://external-api-read.demo.kalshi.co/trade-api/v2"
LEG_LEDGERS = ((ROOT / "exp_output" / "COMBO_SHADOW", "*.jsonl"), (ROOT / "exp_output" / "POT_OF_GOLD", "*.jsonl"))
COMBO_RE = re.compile(r'"(?:market_)?ticker":\s*"(KXMVE[^"]+)"')
STUB = (0.45, 0.55)          # (yes_bid, no_bid) the demo maker posts on most RFQs, whatever the combo
TICKER_RE = re.compile(r'"market_ticker":\s*"([^"]+)"')


def versus(rows: list) -> dict:
    """price and engine against the result on the same rows. d_brier = engine - price (negative = engine closer), night-clustered 90%."""
    out = CP.stats(rows)
    by_d, by_g = defaultdict(list), defaultdict(list)
    for r in rows:
        by_d[r["night"]].append((r["engine"] - r["y"]) ** 2 - (r["price"] - r["y"]) ** 2)
        by_g[r["night"]].append(r["y"] - r["engine"])
    out["mean_engine"] = round(sum(r["engine"] for r in rows) / len(rows), 4)
    out["engine_brier"] = round(sum((r["engine"] - r["y"]) ** 2 for r in rows) / len(rows), 4)
    out["engine_log_loss"] = round(sum(CP.logloss(r["engine"], r["y"]) for r in rows) / len(rows), 4)
    out["d_brier_engine_minus_price"] = [round(x, 4) for x in cluster_bootstrap(by_d, alpha=0.10)]
    out["gap_hit_minus_engine"] = [round(x, 4) for x in cluster_bootstrap(by_g, alpha=0.10)]
    return out


def table(title: str, rows: list, key) -> None:
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    print(f"\n== {title}")
    for k, v in sorted(groups.items()):
        s = versus(v)
        print(f"{k:>12} n={s['n']} nights={s['nights']} price={s['mean_price']} engine={s['mean_engine']} hit={s['hit']} "
              f"hit-price={s['gap_hit_minus_price']} hit-engine={s['gap_hit_minus_engine']} brier price/engine={s['brier']}/{s['engine_brier']} "
              f"ll={s['log_loss']}/{s['engine_log_loss']} d_brier={s['d_brier_engine_minus_price']} other_side_net={s['other_side_net']}")


def fetch_demo(path: str, **q) -> dict:
    """Public GET on the DEMO exchange: the RFQ combos were minted there, production does not know their tickers."""
    return CP.get(path, base=DEMO, **q)


def markets(tickers: list, fetch) -> dict:
    out = {}
    for i in range(0, len(tickers), CP.BATCH):
        for m in fetch("/markets", tickers=",".join(tickers[i:i + CP.BATCH]), limit=1000).get("markets", []):
            out[m["ticker"]] = m
    return out


def combo_result(legs: list, results: dict):
    """Result from the legs: 0 as soon as one leg finished against its side, 1 when every leg finished for it, None while open or void."""
    res = [(results.get(t), side) for t, side in legs]
    if any(r in ("yes", "no") and r != side for r, side in res):
        return 0
    return 1 if all(r == side for r, side in res) else None


def ledger_legs(wanted: set, ledgers=LEG_LEDGERS) -> dict:
    """{combo ticker: [(leg ticker, side)]} from our own combo ledgers, which outlive the demo exchange (it purges combo markets)."""
    out: dict = {}
    for d, pat in ledgers:
        for f in ledger_files(d, pat):
            for line in iter_ledger_lines(f):
                m = COMBO_RE.search(line)
                if not m or m.group(1) not in wanted or m.group(1) in out:
                    continue
                try:
                    r = json.loads(line)
                    legs = [(l["ticker"], l["side"]) for l in r["legs"]]
                except (ValueError, KeyError, TypeError):
                    continue
                if legs and len(legs) == r.get("n_legs"):          # a short list would settle a different combo
                    out[m.group(1)] = legs
    return out


def rfq(ledger: Path = RFQ_LEDGER, cache: Path = CACHE, fetch=CP.get, demo=fetch_demo, ledgers=LEG_LEDGERS) -> int:
    if not ledger.exists():
        print(json.dumps({"event": "COMBO_RFQ_SETTLE", "error": "ledger_missing"}))
        return 0
    quotes = {}
    for line in iter_lines(ledger):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("event") == "quote" and r.get("buy_yes_price") is not None and r.get("engine_p") is not None:
            quotes[r["rfq_id"]] = {k: r.get(k) for k in ("market_ticker", "buy_yes_price", "engine_p", "n_legs", "yes_bid", "no_bid", "day")}
    done = CP.done_keys(cache, "ticker")                       # {combo ticker: {legs, y, demo_result}} once final
    todo = sorted({q["market_ticker"] for q in quotes.values()} - set(done))
    legs = ledger_legs(set(todo), ledgers)
    combos = markets(todo, demo)
    for t, m in combos.items():                                # the exchange's own leg list wins when it still has the market
        ls = [(l["market_ticker"], l["side"]) for l in m.get("mve_selected_legs") or []]
        if ls:
            legs[t] = ls
    found = markets(sorted({t for ls in legs.values() for t, _ in ls}), fetch)        # leg results come from the REAL exchange
    results = {t: m.get("result") for t, m in found.items()}
    cache.parent.mkdir(parents=True, exist_ok=True)
    with cache.open("a") as fh:
        for t, ls in sorted(legs.items()):
            y = combo_result(ls, results) if ls else None
            if y is not None:                                  # only a final answer is cached
                done[t] = {"ticker": t, "legs": ls, "y": y, "demo_result": combos.get(t, {}).get("result")}
                fh.write(json.dumps(done[t]) + "\n")
    rows = []
    for q in sorted(quotes.values(), key=lambda q: (q["day"], q["market_ticker"])):
        m = done.get(q["market_ticker"])
        if m is None:
            continue
        rows.append({"price": float(q["buy_yes_price"]), "engine": float(q["engine_p"]), "y": m["y"], "night": q["day"],
                     "n_legs": int(q["n_legs"]), "ticker": q["market_ticker"],
                     "quote": "stub_45_55" if (q.get("yes_bid"), q.get("no_bid")) == STUB else "other"})
    no_legs = sum(t not in legs for t in todo)
    print(f"answered={len(quotes)} settled={len(rows)} not_settled={len(quotes) - len(rows)} of_which_no_leg_list={no_legs}")
    differ = [r["ticker"] for r in rows if done[r["ticker"]].get("demo_result") in ("yes", "no") and (done[r["ticker"]]["demo_result"] == "yes") != bool(r["y"])]
    print(f"demo_exchange_result_differs_from_legs={len(differ)} {differ[:10]}")
    print("night ticker legs quote_yes engine_p result quote_kind")
    for r in rows:
        print(f"{r['night']} {r['ticker']} {r['n_legs']} {r['price']} {r['engine']} {'yes' if r['y'] else 'no'} {r['quote']}")
    if rows:
        table("all", rows, lambda r: "all")
        table("quote kind (stub = the demo maker's fixed 0.45 / 0.55, not a retail price)", rows, lambda r: r["quote"])
        table("legs", rows, lambda r: CP.leg_bucket(r["n_legs"]))
    return 0


def leg_prices(wanted: dict) -> dict:
    """{market_ticker: [(ts_utc, p_yes), ...]} from the shadow ledgers, only tickers in ``wanted`` (ticker -> latest trade ts that needs it)."""
    out: dict = defaultdict(list)
    for rel, pat in SHADOW:
        for f in ledger_files(ROOT / rel, pat):
            for line in iter_ledger_lines(f):
                m = TICKER_RE.search(line)
                if not m or m.group(1) not in wanted:
                    continue
                try:
                    r = json.loads(line)
                    at, p = CP.ts(r["ts_utc"]), float(r["p_yes"])
                except (ValueError, KeyError, TypeError):
                    continue
                if at <= wanted[m.group(1)]:
                    out[m.group(1)].append((at, p))
    return out


def public() -> int:
    with gzip.open(CP.SAMPLE, "rt") as fh:
        meta, *sample = [json.loads(line) for line in fh]
    wanted: dict = {}
    for r in sample:
        at = CP.ts(r["ts"])
        for t, _ in r["legs"]:
            wanted[t] = max(at, wanted.get(t, at))
    have = leg_prices(wanted)
    rows, miss = [], Counter()
    for r in sample:
        at, p = CP.ts(r["ts"]), 1.0
        for t, side in r["legs"]:
            before = [x for x in have.get(t, ()) if x[0] <= at]
            if not before:
                miss[r["sport"]] += 1
                break
            q = max(before)[1]
            p *= q if side == "yes" else 1.0 - q
        else:
            rows.append(r | {"engine": p})
    print(f"sample={len(sample)} every_leg_priced={len(rows)} unpriced_by_sport={dict(miss)} legs_wanted={len(wanted)} legs_found={len(have)}")
    if rows:
        kind = lambda r: "same_game" if r["games"] == 1 else "multi_game"  # noqa: E731
        table("independence-exact (multi_game) vs same_game", rows, kind)
        multi = [r for r in rows if r["games"] > 1]
        if multi:
            table("multi_game by leg count", multi, lambda r: CP.leg_bucket(r["n_legs"]))
            table("multi_game by taker side", multi, lambda r: f"taker_{r['taker']}")
            table("multi_game by sport", multi, lambda r: r["sport"])
    return 0


def main(argv=None) -> int:
    cmd = (argv or ["rfq"])[0]
    rc = {"rfq": rfq, "public": public}[cmd]()
    print(f"peak_rss_mb={peak_rss_mb()}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
