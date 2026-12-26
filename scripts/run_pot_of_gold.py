"""W163.1: the ONE pot-of-gold runner. Replaces scripts/nba_combo_shadow.py, nfl_combo_shadow.py and nfl_multigame_combo_shadow.py (swap plan in
12_EXPLORATORY/pot_of_gold/RESULT_W163_1.md). Default OFF (PM_POT_OF_GOLD=on), registered PAUSED, installs nothing. EVALUATE-AND-LOG ONLY:
orders false, Kelly 0, and the demo RFQ path is asked with accept=False, so it never accepts a quote.

For each open Kalshi combo whose games all have draws in the store (board_draws/store.py, written by scripts/board_draws_produce.py):
  1. read each game's GameDraws and anchor it on the game's main lines (board_draws/anchor.py, the same anchor_fn the board challenger uses);
  2. price the combo with ``price.price_combo`` on the anchor's weights, two shapes side by side: ``engine`` (the draws' own joint, dependence kept)
     and ``standin`` (full-game legs jointly, each player leg its own anchored marginal, player legs independent of each other and of the game);
     ``--shape`` picks which one the entry rule and the RFQ ask are run on, so tonight's engine-vs-generic answer re-routes with a flag;
  3. evaluate the pot-of-gold entry rule at the combo's own quote: the flat rule already in nfl_combo_shadow.pick_arm (edge after ask + default fee
     >= combo_rfq_demo.EDGE_MARGIN; ask <= nfl_combo_shadow.POT_OF_GOLD_ASK). No constant is defined here;
  4. ask the demo for one RFQ answer through combo_rfq_demo.run (accept=False, on_answer) and put the answer beside the prices;
  5. append one ``row_source: "combo"`` row (board_draws/challenger.build_combo_row, ledger v2) to exp_output/POT_OF_GOLD/POT_OF_GOLD.jsonl.

  PM_POT_OF_GOLD=on PYTHONPATH=src:. python3 scripts/run_pot_of_gold.py --sport nba --draws-root DIR [--shape engine|standin] [--joint-version base]
        [--tips FILE.json] [--rfq] [--combos FILE.json] [--out DIR] [--now ISO]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.board_draws import pairs as PAIRS  # noqa: E402
from prediction_market_bot.board_draws import price as P  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.decision_trees import one_machine as OM  # noqa: E402

SWITCH = "PM_POT_OF_GOLD"
PAIR_SWITCH = "PM_POG_PAIR_PRICE"   # W181.6, default OFF: add the tested pair price (board_draws/pairs.py) to the row's ``rule`` block
PLAYERS_SWITCH = "PM_ONE_MACHINE_PLAYERS"   # W183.3, default OFF: a parlay is judged on the market's legs and tested links, not the engine joint
MAX_LEG_SPREAD = 0.10              # a leg's own book wider than this is no quote
MODEL_ID = "pot_of_gold_w163_1"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
PAGE_SIZE = 250                  # same page size the old writers settled on (W134.1, GG-2014: peak RSS)
MAX_PAGES = 1600
MAX_ROWS = 4000                  # rows held per run (a row is ~2 KB); the run reports capped
MAX_CACHED_GAMES = 4             # games (draws + anchor) held at once; combos are sorted by first game so the cache hits
ANCHOR_MAX_AGE_S = 2700          # = run_board_challenger.make_anchor_fn
LEDGER = "exp_output/POT_OF_GOLD/POT_OF_GOLD.jsonl"
SHAPES = ("engine", "standin")


def enabled() -> bool:
    return os.environ.get(SWITCH, "off").strip().lower() in ("on", "1", "true")


def pair_enabled() -> bool:
    return os.environ.get(PAIR_SWITCH, "off").strip().lower() in ("on", "1", "true")


def players_enabled() -> bool:
    return os.environ.get(PLAYERS_SWITCH, "off").strip().lower() == "on"


def market_price(legs: list, mids: dict) -> tuple:
    """(price of the combo, where it came from): the market's own leg mids, joined by the tested pair links when ``pairs.price`` prices the
    ticket, else multiplied (any number of legs). (None, "no_leg_quote") when a leg has no quote."""
    r = PAIRS.price(legs, mids)
    if r["status"] == "priced":
        return r["ours"], "market_links"
    if any(not 0 < (mids.get(t) or 0) < 1 for t, _ in legs):
        return None, "no_leg_quote"
    p = 1.0
    for t, side in legs:
        p *= mids[t] if side == "yes" else 1 - mids[t]
    return p, "market_product"


def archive_mids(quote_root: str):
    """``mids_for(tickers, ts) -> {ticker: mid}`` from the price archive: each leg's own two-sided book, at most ANCHOR_MAX_AGE_S old."""
    from prediction_market_bot.board_draws import quotes as Q

    def fn(tickers, ts):
        return {q.ticker: (q.yes_bid + q.yes_ask) / 2 for q in Q.quotes_at(tickers, ts, max_age_s=ANCHOR_MAX_AGE_S, root=quote_root)
                if q.yes_bid is not None and q.yes_ask is not None and q.yes_bid > 0 and q.yes_ask < 1 and q.yes_ask - q.yes_bid <= MAX_LEG_SPREAD + 1e-9}
    return fn


# ------------------------------------------------------------------------------------------------------------------------------ pricing
def _mc_se(per: list) -> tuple:
    """(p, se, resolved) of a product of independent per-game joints, relative errors added in quadrature (as nba_combo_shadow.price_multigame)."""
    p, rel2, res = 1.0, 0.0, True
    for pj, se, r in per:
        p *= pj
        rel2 += (se / pj) ** 2 if (pj and se is not None) else 0.0
        res = res and bool(r)
    return p, p * rel2 ** 0.5, res


def summarize(pc: dict) -> dict:
    """``price.price_combo`` output -> the row's joint block. Cross-game se = product error propagation."""
    per = [(g["p_priced_subset"], g["mc_se"], g["resolved"]) for g in pc["per_game"].values() if g["p_priced_subset"] is not None]
    se = res = None
    if per:
        _, se, res = _mc_se(per)
    p_sub, p_nv = pc["p_priced_subset"], pc["p_naive"]
    return dict(p_all=pc["p_all"], p_priced_subset=p_sub, p_naive=p_nv, lift=(p_sub / p_nv if p_sub is not None and p_nv else None), mc_se=se,
                resolved=bool(res) and pc["p_all"] is not None, flags=list(pc["flags"]), legs_unpriced=list(pc["legs_unpriced"]))


def standin_joint(draws: dict, combo: L.Combo, weights: dict) -> dict:
    """The generic shape on the SAME anchored draws: a game's full-game legs priced jointly, each player leg by its own anchored marginal, player
    legs independent of each other and of the game (``p_naive`` over them). Cross-game: product of games, as the engine shape. Same-draws on both
    shapes isolates the dependence; it is not W162.2's ladder-anchored generic marginals (those need ladder quotes the runner does not hold)."""
    unpriced = [{"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": l.reason or "not_a_sport_leg"} for l in combo.legs if not l.game_key]
    per, flags = [], ["standin_players_independent"]
    for gk, legs in combo.games.items():
        g, w = draws.get(gk), (weights or {}).get(gk)
        if g is None:
            unpriced += [{"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": "no_draws_for_game"} for l in legs]
            continue
        game_legs = [l for l in legs if l.kind != "player"]
        p, rel2, res, any_p = 1.0, 0.0, True, False
        if game_legs:
            r = P.price_joint(g, game_legs, w)
            unpriced += r["legs_unpriced"]
            if r["p_priced_subset"] is not None:
                any_p = True
                p *= r["p_priced_subset"]
                rel2 += (r["mc_se"] / r["p_priced_subset"]) ** 2 if r["p_priced_subset"] and r["mc_se"] is not None else 0.0
                res = res and r["resolved"]
        for l in (x for x in legs if x.kind == "player"):
            r = P.price_leg(g, l, w)
            if r["p"] is None:
                unpriced.append({"ticker": l.ticker, "side": "yes" if l.yes else "no", "reason": r["reason"]})
                continue
            any_p = True
            p *= r["p"]
            rel2 += (r["mc_se"] / r["p"]) ** 2 if r["p"] and r["mc_se"] is not None else 0.0
            res = res and r["resolved"]
        if any_p:
            per.append((p, p * rel2 ** 0.5, res))
    if len(combo.games) > 1:
        flags.append("games_independent")
    if not per:
        return dict(p_all=None, p_priced_subset=None, p_naive=None, lift=None, mc_se=None, resolved=False, flags=flags, legs_unpriced=unpriced)
    p, se, res = _mc_se(per)
    full = not unpriced
    return dict(p_all=p if full else None, p_priced_subset=p, p_naive=None, lift=None, mc_se=se, resolved=bool(res) and full, flags=flags,
                legs_unpriced=unpriced)


def entry_rule(p, bid, ask) -> dict:
    """The pot-of-gold entry rule, evaluated and not placed. The rule and its two constants live in nfl_combo_shadow / combo_rfq_demo today; this
    reads them from there (lazy import: the old runner is retired by the swap, the three names move to src/ in that step, see RESULT_W163_1.md)."""
    import combo_rfq_demo as R
    import nfl_combo_shadow as N
    arm, ey, en = N.pick_arm(p, bid or 0.0, ask or 0.0)
    return dict(source="nfl_combo_shadow.pick_arm", arm=arm, edge_yes_after_fee=ey, edge_no_after_fee=en, margin=R.EDGE_MARGIN,
                pot_of_gold_ask=N.POT_OF_GOLD_ASK)


def fee(series: str, price) -> float | None:
    if price is None or not 0 < price < 1:
        return None
    from prediction_market_bot.quant.money import fee as money_fee
    return money_fee(series, price, 1)          # ONE contract (the demo RFQ size): costs.fee_per_contract amortises the centicent over 100 lots and differs by up to 0.0001


def _f(m: dict, k: str) -> float:
    try:
        return float(m.get(k) or 0)
    except (TypeError, ValueError):
        return 0.0


def quote_of(m: dict) -> dict:
    bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
    has_ask = 0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0
    has_bid = bid > 0 and _f(m, "yes_bid_size_fp") > 0
    return dict(yes_bid=bid if has_bid else None, yes_ask=ask if has_ask else None, last_price=_f(m, "last_price_dollars") or None,
                volume=_f(m, "volume_fp"), quote_state=("bid" if has_bid else "-") + ("ask" if has_ask else "-"))


# ------------------------------------------------------------------------------------------------------------------------------ fetch
def compact(m: dict) -> dict:
    keys = ("ticker", "mve_collection_ticker", "yes_bid_dollars", "yes_bid_size_fp", "yes_ask_dollars", "yes_ask_size_fp", "last_price_dollars", "volume_fp")
    out = {k: m.get(k) for k in keys}
    out["mve_selected_legs"] = [{k: l.get(k) for k in ("event_ticker", "market_ticker", "side")} for l in m["mve_selected_legs"]]
    return out


def store_keys(root: str, sports) -> set:
    out = set()
    for sp in sports:
        d = os.path.join(root, sp)
        if os.path.isdir(d):
            out |= {f"{sp}:{f[:-4]}" for f in os.listdir(d) if f.endswith(".npz") and not f.endswith(".tmp.npz")}
    return out


def fetch_open_combos(keys: set, http_get=None, seen: dict | None = None) -> list:
    """Open combos whose every leg is a game of ``keys`` (a game with draws), filtered WHILE paging so ~80,000 market dicts are never held (GG-2014)."""
    suffixes = {k.split(":", 1)[1] for k in keys}

    def get(url):
        return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60))
    http_get = http_get or get
    out, cur = [], ""
    for _ in range(MAX_PAGES):
        q = {"status": "open", "mve_filter": "only", "limit": PAGE_SIZE, **({"cursor": cur} if cur else {})}
        d = None
        for i in range(4):
            try:
                d = http_get(KALSHI + "/markets?" + urllib.parse.urlencode(q))
                break
            except Exception:  # noqa: BLE001
                time.sleep(2 + i)
        if d is None:
            break
        page = [m for m in d.get("markets", []) if m.get("mve_selected_legs")]
        if seen is not None:
            seen["fetched"] = seen.get("fetched", 0) + len(page)
        for m in page:
            evs = [str(l.get("event_ticker") or "").split("-", 1)[-1] for l in m["mve_selected_legs"]]
            if evs and all(e in suffixes for e in evs) and all(L.parse_ticker(l.get("market_ticker", "")).game_key in keys for l in m["mve_selected_legs"]):
                out.append(compact(m))
        cur = d.get("cursor") or ""
        if not cur:
            break
    return out


# ------------------------------------------------------------------------------------------------------------------------------ run
class GameCache:
    """At most MAX_CACHED_GAMES (draws, anchor) pairs in hand, oldest out."""

    def __init__(self, draws_for, anchor_fn, ts):
        self.draws_for, self.anchor_fn, self.ts, self.d = draws_for, anchor_fn, ts, {}

    def get(self, gk):
        if gk not in self.d:
            while len(self.d) >= MAX_CACHED_GAMES:
                self.d.pop(next(iter(self.d)))
            g = self.draws_for(gk)
            a, err = None, None
            if g is not None and self.anchor_fn is not None:
                try:
                    a = self.anchor_fn(g, gk, self.ts)
                except Exception as e:  # noqa: BLE001
                    err = f"error:{type(e).__name__}"
            self.d[gk] = (g, a, err)
        return self.d[gk]


def price_combo_row(m: dict, cache: GameCache, *, shape: str, joint_version: str, ts: str, tip_for, window, skipped: Counter, mids_for=None):
    """-> (row, adapter) or None (counted in ``skipped``). ``adapter`` is the combo_rfq_demo row shape, built from the routed (anchored) p."""
    combo = L.parse_combo(m)
    if combo.n_unparsed or not combo.games:
        skipped["leg_not_a_sport_game_leg"] += 1
        return None
    now = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    tips = {gk: tip_for(gk) for gk in combo.games}
    if any(t is None for t in tips.values()):
        skipped["no_tip"] += 1
        return None
    mins = min((t - now).total_seconds() / 60.0 for t in tips.values())
    if not window[0] <= mins <= window[1]:
        skipped["outside_window"] += 1
        return None
    draws, weights, prov, anch = {}, {}, {}, {}
    for gk in combo.games:
        g, a, err = cache.get(gk)
        if g is None:
            skipped["no_draws"] += 1
            return None
        have = (g.inputs_stamp or {}).get("joint_version", "base")
        if have != joint_version:
            skipped["joint_version_mismatch"] += 1          # never priced on another version's player layer
            return None
        draws[gk] = g
        prov[gk] = {"model_id": g.model_id, "seed": g.seed, "n": g.n, "as_of": g.as_of, "inputs_stamp": dict(g.inputs_stamp)}
        st = err or (a.status if a is not None else "no_anchor")
        anch[gk] = {"status": st, "ess": None if a is None else float(a.ess), "on": [] if a is None else list(a.anchored_on)}
        if a is not None and a.status == "ok":
            weights[gk] = a.w
    raw = summarize(P.price_combo(draws, combo))
    a_eng = summarize(P.price_combo(draws, combo, weights))
    a_std = standin_joint(draws, combo, weights)
    routed = (a_eng if shape == "engine" else a_std)
    q = quote_of(m)
    rule = entry_rule(routed["p_all"], q["yes_bid"], q["yes_ask"])
    mids = None
    if mids_for is not None:
        legs = row_legs(m)
        mids = mids_for([t for t, _ in legs], ts)
        if pair_enabled() or not players_enabled():
            rule = {**rule, "pair_price": {**PAIRS.price(legs, mids), "price_asked": q["yes_ask"]}}
    ours, ours_is = routed["p_all"], None
    if players_enabled():
        ours, ours_is = market_price(row_legs(m), mids or {})
        rule = {**rule, **entry_rule(ours, q["yes_bid"], q["yes_ask"]), "market_p": ours, "price_source": ours_is, "engine_joint_p": routed["p_all"]}
        if combo.same_game and all(str(g).startswith("nba:") for g in combo.games) and _band(mins) == "T3" and ours is not None:
            rule["choice"] = OM.choose(OM.load_choices("nba"), "NBA_SAME_GAME_COMBO", "T3", {"price": ours})
    series = combo.collection
    row = C.build_combo_row(
        ticker=combo.ticker, collection=series, game_keys=list(combo.games), legs=[(l.ticker, "yes" if l.yes else "no") for l in combo.legs],
        same_game=combo.same_game, ts=ts, minutes_to_tip=round(mins, 1), band=_band(mins), shape=shape, joint_version=joint_version, draws=prov,
        anchor=anch, engine=raw, anchored_engine=a_eng, anchored_standin=a_std, quote=q, fee_at_ask=fee(series, q["yes_ask"]), rule=rule,
        rfq=_rfq("not_requested", "not_asked"))
    adapter = dict(market_ticker=combo.ticker, engine_p=ours, p_product_of_legs=a_eng["p_naive"], n_legs=len(combo.legs),
                   minutes_to_tip=round(mins, 1), quote_state=q["quote_state"], resolved=routed["resolved"], mc_se=routed["mc_se"],
                   flags=[f for f in routed["flags"] if f not in ("standin_players_independent", "games_independent")],   # independence across games is declared, not a defect
                   legs_unpriced=routed["legs_unpriced"], legs=[{"ticker": t, "side": s} for t, s in row_legs(m)])
    return row, adapter


def row_legs(m):
    return [(l["market_ticker"], l["side"]) for l in m["mve_selected_legs"]]


def _band(mins):
    from prediction_market_bot.pregame_shadow.bands import band_for_horizon
    return band_for_horizon(mins / 60.0)


def _rfq(status: str, reason=None, **kw) -> dict:
    return dict(status=status, reason=reason, rfq_id=None, time_to_quote_s=None, buy_yes_price=None, buy_no_price=None, overround=None,
                fee_at_buy_yes=None, fee_at_buy_no=None, yes_minus_routed=None, accept_possible=None, **kw)


def rfq_from_records(recs: list, series: str) -> dict:
    """The ledger records combo_rfq_demo wrote for one combo -> the row's ``rfq`` block."""
    by = {r["event"]: r for r in recs}
    if "quote" in by:
        q = by["quote"]
        return _rfq("quote", None, ) | dict(rfq_id=q.get("rfq_id"), time_to_quote_s=q.get("time_to_quote_s"), buy_yes_price=q.get("buy_yes_price"),
                                            buy_no_price=q.get("buy_no_price"), overround=q.get("overround"), fee_at_buy_yes=fee(series, q.get("buy_yes_price")),
                                            fee_at_buy_no=fee(series, q.get("buy_no_price")), yes_minus_routed=q.get("yes_minus_engine"),
                                            accept_possible=q.get("accept_possible"))
    if "no_quote" in by:
        return _rfq("no_answer", f"waited_{by['no_quote'].get('waited_s')}s", ) | dict(rfq_id=by["no_quote"].get("rfq_id"))
    if "not_listed_on_demo" in by:
        return _rfq("not_listed", "not_listed_on_demo")
    if "rfq_failed" in by:
        return _rfq("failed", str((by["rfq_failed"].get("resp") or {}).get("status")))
    return _rfq("not_requested", "no_record")


def ask_rfqs(client, pairs: list, combos: dict, now: datetime, out_dir: Path, **kw) -> dict:
    """One batch through combo_rfq_demo.run (accept=False). Fills each pair's row['rfq']. -> summary."""
    import combo_rfq_demo as R
    recs: dict = {}
    adapters = [a for _, a in pairs]
    summary = R.run(client, adapters, combos, now, out_dir, accept=False, on_answer=lambda r: recs.setdefault(r["market_ticker"], []).append(r), **kw)
    elig = {a["market_ticker"] for a in adapters if R.eligible(a)}
    for row, a in pairs:
        t = a["market_ticker"]
        if t in recs:
            row["rfq"] = rfq_from_records(recs[t], row["collection"])
        else:
            row["rfq"] = _rfq("not_requested", "budget_or_sample" if t in elig else "ineligible_for_rfq")
    return summary


def run(combos: list, draws_for, anchor_fn, tip_for, now: datetime, *, shape: str = "engine", joint_version: str = "base", window=None, client=None,
        out_dir: Path | None = None, rfq_kw: dict | None = None, mids_for=None) -> tuple:
    """Pure-ish core (tested). -> (rows, summary). ``client`` None = no RFQ asked (status not_requested / rfq_off)."""
    if shape not in SHAPES:
        raise ValueError(f"shape must be one of {SHAPES}")
    if window is None:
        import combo_rfq_demo as R
        window = R.WINDOW_MIN
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    skipped: Counter = Counter()
    cache = GameCache(draws_for, anchor_fn, ts)

    def order(m):
        q = quote_of(m)
        return (str(sorted({l["event_ticker"] for l in m["mve_selected_legs"]})[0]), 0 if (q["yes_ask"] or q["yes_bid"] or q["volume"]) else 1,
                hashlib.sha256(m["ticker"].encode()).hexdigest())
    pairs, byt = [], {}
    for m in sorted(combos, key=order):
        if len(pairs) >= MAX_ROWS:
            skipped["capped"] += 1
            continue
        r = price_combo_row(m, cache, shape=shape, joint_version=joint_version, ts=ts, tip_for=tip_for, window=window, skipped=skipped, mids_for=mids_for)
        if r:
            pairs.append(r)
            byt[m["ticker"]] = m
    cache.d.clear()
    summary = dict(combos_in=len(combos), rows=len(pairs), skipped=dict(skipped), shape=shape, joint_version=joint_version,
                   priced=sum(r["routed_p"] is not None for r, _ in pairs), arms=dict(Counter(r["rule"]["arm"] for r, _ in pairs)), rfq=None)
    if client is not None and pairs:
        summary["rfq"] = ask_rfqs(client, pairs, byt, now, out_dir or Path(ROOT / "exp_output" / "COMBO_RFQ_DEMO"), **(rfq_kw or {}))
    else:
        for r, _ in pairs:
            r["rfq"] = _rfq("not_requested", "rfq_off")
    summary["rfq_status"] = dict(Counter(r["rfq"]["status"] for r, _ in pairs))
    if mids_for is not None and all("pair_price" in r["rule"] for r, _ in pairs):
        summary["pair_price"] = dict(Counter(r["rule"]["pair_price"]["reason"] or r["rule"]["pair_price"]["status"] for r, _ in pairs))
    return [r for r, _ in pairs], summary


def _rss_mb() -> float:
    from prediction_market_bot.memory_guard import peak_rss_mb
    return peak_rss_mb()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sport", action="append", choices=("nba", "nfl", "nhl"), help="repeat for a cross-sport slate (default nba)")
    ap.add_argument("--draws-root", required=True)
    ap.add_argument("--shape", choices=SHAPES, default="engine")
    ap.add_argument("--joint-version", default="base")
    ap.add_argument("--tips", help="JSON {game_key: ISO tip}")
    ap.add_argument("--combos", help="JSON list of compact open combos (default: fetch Kalshi public)")
    ap.add_argument("--rfq", action="store_true", help="ask the demo for one RFQ answer per eligible combo (needs PM_COMBO_RFQ_DEMO=on and demo creds)")
    ap.add_argument("--out", default=str(ROOT / LEDGER))
    ap.add_argument("--quote-root", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    ap.add_argument("--no-anchor", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="price the slate, write no ledger rows, ask no RFQ; prints the run line with peak RSS (W164.1 pot_of_gold_dry)")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    if not enabled():
        print(json.dumps({"event": "POT_OF_GOLD_OFF", "reason": f"{SWITCH} is not on"}))
        return 0
    t0 = time.time()
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    now = now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    sports = a.sport or ["nba"]
    keys = store_keys(a.draws_root, sports)
    seen: dict = {}
    combos = json.load(open(a.combos)) if a.combos else fetch_open_combos(keys, seen=seen)   # ledger-read-ok: saved compact combo list
    tips = json.load(open(a.tips)) if a.tips else {}   # ledger-read-ok: a game->tip map, not a ledger
    anchor_fn = None
    if not a.no_anchor:
        import run_board_challenger as RBC
        anchor_fn = RBC.make_anchor_fn(a.quote_root)
        if anchor_fn is not None:
            for m in combos:
                for t, _ in row_legs(m):
                    gk = L.parse_ticker(t).game_key
                    if gk and L.parse_ticker(t).kind in ("ml", "spread", "total") and L.parse_ticker(t).period is None:
                        anchor_fn.tickers_by_game.setdefault(gk, set()).add(t)
            anchor_fn.tickers_by_game = {k: sorted(v) for k, v in anchor_fn.tickers_by_game.items()}
    client = None
    if a.rfq and not a.dry_run:
        import combo_rfq_demo as R
        if R.enabled():
            from prediction_market_bot.c5_execution import kalshi_rfq as K
            client = K.DemoRfqClient.from_env()

    def tip_for(gk):
        t = tips.get(gk)
        return None if t is None else datetime.fromisoformat(t.replace("Z", "+00:00"))
    rows, summary = run(combos, lambda gk: store.load(a.draws_root, gk), anchor_fn, tip_for, now, shape=a.shape, joint_version=a.joint_version, client=client,
                        mids_for=archive_mids(a.quote_root) if pair_enabled() or players_enabled() else None)
    if not a.dry_run:
        w = C.append_jsonl(a.out)
        for r in rows:
            w(r)
    print(json.dumps({"event": "POT_OF_GOLD_RUN", **summary, "fetched": seen.get("fetched"), "out": None if a.dry_run else a.out, "dry_run": a.dry_run, "seconds": round(time.time() - t0, 1),
                      "peak_rss_mb": _rss_mb()}, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
