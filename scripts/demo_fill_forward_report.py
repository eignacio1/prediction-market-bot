"""W68.2 Part B / ADR-0072: the forward test reports itself. DEMO ONLY. Daily, after the 11:00 UTC T1 run.

Reads logs/demo_fill_policy.jsonl (the order/skip/cancel log) and, read-only against the Kalshi DEMO
API, each order's fill count and each filled market's settlement. Per book (paper = MLB T1/T4 orders,
shadow = SHADOW-cell flat stakes) and sport, per arm: orders, skips by reason, cancels and outcomes,
cancel success rate, fills, win rate on fills, settle minus price on fills, and fills per week projected
against the ADR-0072 judged n (~550 per arm in 8 weeks).

It also checks the ADR-0072 turn-off conditions. A tripped condition writes both switches as `off` to the untracked
deploy/demo_fill.override.env (read last by the policy; GG-587) and logs a `turn_off` event. Output:
exp_output/FORWARD_TEST/demo_fill_forward_report.json, plus one summary line on stdout.

Honest gaps (reported as such, never guessed): the 30-minute markout condition needs candle data this
job does not collect (NOT_EVALUABLE); the SHADOW control arm places no order by design (control_arm skip),
so shadow treatment-minus-control cannot be formed from fills.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import hashlib
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Optional

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
if __name__ == "__main__" and not {"--print-json"} & set(sys.argv):   # W175.3: one big job at a time; the cached print is tiny
    from prediction_market_bot.big_lock import acquire as _big_lock
    _big_lock("demo_fill_report", wait_s=900)
from prediction_market_bot.atomic_io import atomic_write_text  # noqa: E402  GG-754
from prediction_market_bot.c5_execution.demo_fill_policy import is_venue_transient  # noqa: E402  GG-841
from prediction_market_bot.timeparse import parse_ts  # noqa: E402  GG-1934 (box is Python 3.9)
from prediction_market_bot.c5_execution.placement.join import TAKER  # noqa: E402  W152.4 (GG-2064): the earned-leaf taker's placement tag
from prediction_market_bot import io_jsonl  # noqa: E402  B-103: logs may be stored plain or .gz

JUDGED_N = 550
WEEKS = 8
ENV_FILE = REPO / "deploy" / "demo_fill.env"
OUT = REPO / "exp_output" / "FORWARD_TEST" / "demo_fill_forward_report.json"
SWITCH_KEYS = ("DEMO_FILL_PLACEMENT_RULE", "SHADOW_FLAT_STAKE")
CANCEL_FAIL_MAX = 0.10
SKIP_RATE_MAX = 0.90
# ADR-0072 addendum 2026-10-14 (operator): listing skips are demo-catalog gaps (GG-564), not placement-rule skips.
# W73.1: the cancel path was fixed (GG-645/623) and the test re-armed at this instant (W72.1 read-back, 2026-10-14T00:44Z
# slice start). Cancel failures before it come from the superseded code; counting them re-tripped the turn-off at
# 2026-10-14T11:25Z on 10-13's 8/8 pre-fix failures. The ">10% in a day" rule is unchanged, evaluated on post-fix attempts.
CANCEL_PATH_FIX_EPOCH = datetime(2026, 10, 13, 23, 58, tzinfo=timezone.utc)
TOPUP_TS = datetime(2026, 10, 16, 5, 40, tzinfo=timezone.utc)  # W81.1: demo cash top-up (GG-840); descriptive split only
# GG-1771/GG-1770 (W103.4, operator "Restart" 2026-11-05 PT): NO orders before this instant were mirror-priced and scored
# backwards. ADR-0072 is scored only on rows at/after it (the box deploy of #431); nothing mixes across the cut.
GG1771_EPOCH = datetime(2026, 11, 6, 1, 3, 42, tzinfo=timezone.utc)
UNASSIGNED = "unassigned_pre_test"
LISTING_SKIP_REASONS = frozenset({"not_listed_on_demo"})
NO_OUTCOME_S = 15 * 60

SPORTS = (("KXMLB", "MLB"), ("KXNBA", "NBA"), ("KXNHL", "NHL"), ("KXNFL", "NFL"))


def sport_of(ticker: Any) -> str:
    t = str(ticker or "").upper()
    return next((s for p, s in SPORTS if t.startswith(p)), "OTHER" if t else "UNKNOWN")


def game_of(ticker: Any) -> str:
    """Game key = the event segment of the ticker (KXNHLGAME-26OCT12AAABBB-X -> sport|26OCT12AAABBB)."""
    parts = str(ticker or "").upper().split("-")
    return f"{sport_of(ticker)}|{parts[1] if len(parts) > 1 else parts[0]}"


def hash_assigned(position_id: str, seed: str, share: float) -> bool:
    """Same rule as demo_fill_policy.assigned(), with the seed/share given explicitly."""
    h = int.from_bytes(hashlib.sha256(f"{seed}|{position_id}".encode()).digest()[:8], "big") / 2**64
    return h < share


def assignment_check(events: list[dict], seed: str, share: float) -> dict:
    """Recompute the registered assignment for every armed shadow order; report any recorded-arm mismatch."""
    checked, bad = 0, []
    for r in events:
        if r.get("event") != "shadow_order" or r.get("arm") not in ("control", "treatment") or not r.get("row_id"):
            continue
        checked += 1
        want = "treatment" if hash_assigned(str(r["row_id"]), seed, share) else "control"
        if want != r["arm"]:
            bad.append({"row_id": r["row_id"], "recorded": r["arm"], "recomputed": want})
    paper_ids = {r.get("position_id") for r in events if r.get("event") == "cancel_scheduled" and book_of(r) == "paper" and r.get("position_id")}
    return {"seed": seed, "share": share, "checked": checked, "mismatches": len(bad), "examples": bad[:5],
            "paper_cancelled_position_ids": len(paper_ids),
            "paper_cancelled_not_hash_treatment": sum(1 for i in paper_ids if not hash_assigned(str(i), seed, share))}


def _ts(r: dict) -> Optional[datetime]:
    return parse_ts(r.get("ts"))  # GG-1934: tolerant of Z and 5-digit fractions


# W138.4 (GG-2030): the peak was the two ledgers parsed whole, every key of every row, both alive at once (events was never
# released before the arm-order log loaded). The report reads a fixed set of keys, so each row is cut to them at load. Output is
# byte-identical (tests/test_demo_fill_forward_report.py::test_slim_*); `keep=None` is the old full-row behaviour.
_POLICY_KEYS = ("ts", "event", "ok", "order_id", "ticker", "row_id", "position_id", "reason", "arm", "intended_side", "side",
                "venue_transient")
_INTERN = ("event", "ticker", "reason", "arm", "side", "intended_side")
_ARM_KEYS_MIN = ("ts", "event", "ok", "order_id", "side", "arm", "reason", "ticker")
_ARM_KEYS_PLACED = ("ts", "event", "ok", "order_id", "side", "arm", "reason", "ticker", "sport", "leaf_id", "placement", "entry_price",
                    "hours_to_start", "adr0072_assignment")  # placement.join.records / arm_orders_report / make_join_inputs read these
_BOOK_KEYS = ("yes_bid", "yes_ask", "own_touch_size")  # spread_at_submit / depth_at_submit


def _cut(r: dict, keys: tuple) -> dict:
    out = {}
    for k in keys:
        if k in r:
            v = r[k]
            out[k] = sys.intern(v) if (k in _INTERN and isinstance(v, str)) else v
    return out


def slim_policy_event(r: dict) -> dict:
    """The keys build_report / assignment_check / intended_sides read. `response` is only ever read for `error` (is_venue_transient,
    _historical_404_terminal); a non-dict response behaves as absent in both, so it is dropped."""
    out = _cut(r, _POLICY_KEYS)
    resp = r.get("response")
    if isinstance(resp, dict):
        out["response"] = {"error": resp["error"]} if "error" in resp else {}
    return out


class _SlotRow:
    """W157.4 (GG-2060): a slim row held as slots, not a dict (a dict of 8-12 keys is ~360 B, the slots object ~140 B; the policy log is
    ~340k rows, the arm-order log ~90k). The report reads rows only through ``get`` / ``[]``; a key the row never had reads as absent,
    exactly like the dict."""
    __slots__ = ()

    def get(self, k, default=None):
        return getattr(self, k, default)

    def __getitem__(self, k):
        try:
            return getattr(self, k)
        except AttributeError:
            raise KeyError(k) from None

    def __contains__(self, k):
        return hasattr(self, k)


class _PolicyRow(_SlotRow):
    __slots__ = _POLICY_KEYS + ("response",)


class _ArmMinRow(_SlotRow):
    __slots__ = _ARM_KEYS_MIN


_NO_ERROR_RESPONSE: dict = {}   # shared: the report only reads response["error"] (is_venue_transient, _historical_404_terminal); never mutated


def make_compact_policy_event() -> Callable[[dict], "_PolicyRow"]:
    """``slim_policy_event`` as a ``_PolicyRow``: same keys, same values (``response`` cut to ``error``). Repeated order / row / position ids
    (each order logs 3 rows) and identical error responses share one object; the memo dies with the returned function."""
    memo: dict = {}
    resp_memo: dict = {}

    def compact(r: dict) -> _PolicyRow:
        out = _PolicyRow()
        for k in _POLICY_KEYS:
            if k in r:
                v = r[k]
                if isinstance(v, str):
                    v = sys.intern(v) if k in _INTERN else memo.setdefault(v, v)
                setattr(out, k, v)
        resp = r.get("response")
        if isinstance(resp, dict):
            if "error" not in resp:
                out.response = _NO_ERROR_RESPONSE
            else:
                e = resp["error"]
                try:
                    out.response = resp_memo.setdefault(e, {"error": e})
                except TypeError:   # an unhashable error value: keep its own dict
                    out.response = {"error": e}
        return out
    return compact


def slim_arm_event(r: dict) -> dict:
    """Arm-order log row. Placed orders keep what the join reads; skips and would-orders are counted by (arm, reason) only."""
    if r.get("event") == "arm_order" and r.get("ok") and r.get("order_id"):
        out = _cut(r, _ARM_KEYS_PLACED)
        b = r.get("book_at_submit")
        if isinstance(b, dict):
            out["book_at_submit"] = {k: b[k] for k in _BOOK_KEYS if k in b}
        return out
    return _cut(r, _ARM_KEYS_MIN)


def slim_arm_event_compact(r: dict) -> Any:
    """``slim_arm_event`` with the skip / would-order rows (about 70% of the arm-order log, counted by (arm, reason) only) as slot rows.
    Placed orders stay dicts: placement.join and arm_orders_read take them whole."""
    if r.get("event") == "arm_order" and r.get("ok") and r.get("order_id"):
        return slim_arm_event(r)
    out = _ArmMinRow()
    for k in _ARM_KEYS_MIN:
        if k in r:
            v = r[k]
            setattr(out, k, sys.intern(v) if (k in _INTERN and isinstance(v, str)) else v)
    return out


def _cache_pairs(pairs: list) -> dict:
    """object_pairs_hook for the forward cache: the same dicts ``json.load`` builds, with the short repeated strings (status, side, ...)
    shared instead of one copy per order, and an entry's second long string (last_update == terminal_ts) the first one's object."""
    d: dict = {}
    long_seen = None
    for k, v in pairs:
        if isinstance(v, str):
            if len(v) < 16:
                v = sys.intern(v)
            elif v == long_seen:
                v = long_seen
            else:
                long_seen = v
        d[k] = v
    return d


class _Entry(tuple):
    """W175.3: one cache entry as (shape, value, ...) - ``shape`` maps key -> index and is shared by every entry with the same keys, so
    an entry costs a tuple instead of a 10-key dict. Read through ``get`` / ``[]`` / ``in`` like the dict it replaces; never mutated."""
    __slots__ = ()

    def get(self, k, default=None):
        i = tuple.__getitem__(self, 0).get(k)
        return default if i is None else tuple.__getitem__(self, i)

    def __getitem__(self, k):
        return tuple.__getitem__(self, tuple.__getitem__(self, 0)[k])

    def __contains__(self, k):
        return k in tuple.__getitem__(self, 0)

    def as_dict(self) -> dict:
        return {k: tuple.__getitem__(self, i) for k, i in tuple.__getitem__(self, 0).items()}


def _load_cache(path: Path) -> dict:
    """The forward cache with its entries packed (``_Entry``). An unreadable or absent file is an empty cache, as before."""
    shapes: dict = {}

    def pairs_hook(pairs: list):
        if pairs and pairs[0][1].__class__ is _Entry:
            return dict(pairs)  # the top-level order_id -> entry object
        d = _cache_pairs(pairs)
        shape = shapes.setdefault(tuple(d), {k: i for i, k in enumerate(d, 1)})
        return _Entry((shape, *d.values()))

    try:  # W157.4: read before the event log (its text is freed before the rows exist) and without a second whole-file string
        with open(path) as fh:
            cache = json.load(fh, object_pairs_hook=pairs_hook)  # ledger-read-ok: NOT tiny - the 31 MB forward cache (state_sizes_read 12-08), one pre-existing whole-file read moved off read_text() (was allowlisted); streamed from a handle, packed entries (W175.3)
    except (OSError, ValueError):
        return {}
    return cache if isinstance(cache, dict) else {}


def _cache_chunks(cache: dict):
    """The text ``json.dumps(cache)`` would return with every entry a plain dict, one entry at a time."""
    sep = "{"
    for k, v in cache.items():
        yield sep + json.dumps(k) + ": " + json.dumps(v.as_dict() if v.__class__ is _Entry else v)
        sep = ", "
    yield "{}" if sep == "{" else "}"


def _write_json_atomic(path: Path, obj: Any) -> None:
    """``atomic_write_text(path, json.dumps(obj))`` without building the whole text (the forward cache is ~30 MB of JSON and the string
    was a third copy at the run's peak). ``iterencode`` yields the same text ``dumps`` returns; same tmp + fsync + replace discipline."""
    from prediction_market_bot.atomic_io import _fsync_dir
    path = Path(path)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with open(tmp, "w") as fh:
            for chunk in _cache_chunks(obj):
                fh.write(chunk)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise
    _fsync_dir(path.parent)


def policy_keep(sides: dict, floor: datetime) -> Callable[[dict], Optional["_PolicyRow"]]:
    """W175.3: ``intended_sides`` filled while the log streams, and only the rows at or after ``floor`` kept - build_report drops the
    older ones anyway (``epoch_floor``), so holding them bought nothing."""
    compact = make_compact_policy_event()

    def keep(r: dict) -> Optional[_PolicyRow]:
        sides.update(intended_sides((r,)))
        return compact(r) if _ts(r) >= floor else None
    return keep


def load_events(path: Path, keep: Optional[Callable[[dict], Optional[dict]]] = None) -> list[dict]:
    out: list[dict] = []
    try:
        fh = io_jsonl.open_jsonl(path)
    except FileNotFoundError:
        return out
    with fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict) and _ts(r) is not None:
                row = keep(r) if keep else r
                if row is not None:
                    out.append(row)
    return out


def book_of(r: dict) -> str:
    """Shadow ids are `run_id|ticker`; paper position ids carry no '|'."""
    ident = str(r.get("row_id") or r.get("position_id") or "")
    return "shadow" if ("|" in ident or r.get("event", "").startswith("shadow_")) else "paper"


def ticker_of(r: dict) -> str:
    t = r.get("ticker")
    if t:
        return str(t)
    return str(r.get("row_id") or "").rsplit("|", 1)[-1] if "|" in str(r.get("row_id") or "") else ""


def effective_side(side: Any, action: Any) -> Any:
    """GG-1770/GG-1783: a NO buy comes back from the order GET as action="sell", side="yes" (v2 book_side
    "ask" sells YES == buys NO). Read it as the NO side it is, or won/lost inverts for every NO fill."""
    if str(action or "").lower() == "sell" and side in ("yes", "no"):
        return "no" if side == "yes" else "yes"
    return side


def normalize_timing_rows(rows: list) -> int:
    """GG-1783: put timing-audit rows on the side actually bought. Rows from the fixed collector carry
    side_normalized and are left alone; legacy rows with the wire `action` are flipped; legacy rows without
    it cannot be repaired and are counted (returned) so the caller can warn."""
    unknown = 0
    for r in rows:
        if r.get("side_normalized"):
            continue
        if "action" in r:
            r["side"] = effective_side(r.get("side"), r.get("action"))
            r["side_normalized"] = True
        else:
            unknown += 1
    return unknown


def order_price_side(order: dict, intended_side: Optional[str] = None) -> tuple[Optional[str], Optional[float]]:
    """(side, per-contract price paid in dollars) from an order GET, defensive about cents/dollars.
    GG-1793: ``intended_side`` (logged at submit) wins over the wire reading when it is yes/no."""
    side = intended_side if intended_side in ("yes", "no") else effective_side(order.get("side"), order.get("action"))
    try:
        fc = float(order.get("fill_count_fp") or order.get("fill_count") or 0)
        cost = sum(float(order.get(k) or 0) for k in ("taker_fill_cost_dollars", "maker_fill_cost_dollars"))
        if fc > 0 and cost > 0:
            return side, cost / fc
        raw = order.get("yes_price_dollars") if side == "yes" else order.get("no_price_dollars")
        if raw is None:
            raw = order.get("yes_price") if side == "yes" else order.get("no_price")
            raw = None if raw is None else float(raw) / 100.0
        return side, None if raw is None else float(raw)
    except (TypeError, ValueError):
        return side, None


def lookup_fill(client: Any, order_id: str, ticker: str, cache: dict, intended_side: Optional[str] = None) -> dict:
    """Terminal results are cached so a settled order is never re-fetched.
    GG-1793: the side stored and scored is the INTENDED side logged at submit when known (the wire side is
    kept beside it as ``wire_side``); ``terminal_ts`` is the order's last update once it is terminal."""
    hit = cache.get(order_id)
    if hit and hit.get("settled"):
        return hit
    ok, data = client._get(f"/portfolio/orders/{order_id}", authenticated=True)
    if not ok or not isinstance(data, dict):
        return {"status": "unretrievable"}
    order = data.get("order", data)
    side, price = order_price_side(order, intended_side)
    try:
        fills = float(order.get("fill_count_fp") or order.get("fill_count") or 0)
    except (TypeError, ValueError):
        fills = 0.0
    rec: dict[str, Any] = {"status": order.get("status"), "fills": fills, "side": side, "price": price, "settled": False,
                           "last_update": order.get("last_update_time"),
                           "wire_side": effective_side(order.get("side"), order.get("action")),
                           "intended_side": intended_side if intended_side in ("yes", "no") else None}
    if str(order.get("status")).lower() in TERMINAL_STATUSES:
        rec["terminal_ts"] = order.get("last_update_time")
    if fills > 0:
        mok, mdata = client._get(f"/markets/{ticker}")
        m = (mdata.get("market", mdata) if mok and isinstance(mdata, dict) else {}) or {}
        res = str(m.get("result") or "").lower()
        if res in ("yes", "no") and side in ("yes", "no"):
            rec.update(settled=True, won=(res == side))
    elif str(order.get("status")) in ("canceled", "cancelled", "expired"):
        # Terminal and unfilled: the order itself cannot change. E3 (W76.1) also needs the counterfactual
        # outcome of the side it WOULD have bought; the order is re-read until its market has resolved.
        mok, mdata = client._get(f"/markets/{ticker}")
        m = (mdata.get("market", mdata) if mok and isinstance(mdata, dict) else {}) or {}
        res = str(m.get("result") or "").lower()
        if res in ("yes", "no") and side in ("yes", "no"):
            rec.update(settled=True, nf_won=(res == side))
        else:
            rec["nf_pending"] = True
            rec["settled"] = str(m.get("status")) in ("finalized", "settled") and not res  # voided: nothing to learn
    cache[order_id] = rec
    return rec


TERMINAL_STATUSES = ("executed", "filled", "canceled", "cancelled", "expired")


def intended_sides(events: list[dict]) -> dict[str, str]:
    """order_id -> the side the order was placed on, from the shadow_order rows (the submit-time record)."""
    out: dict[str, str] = {}
    for r in events:
        if r.get("event") == "shadow_order" and r.get("order_id"):
            sd = r.get("intended_side") or r.get("side")
            if sd in ("yes", "no"):
                out[r["order_id"]] = sd
    return out


def rescore_cache(cache: dict, intended: dict[str, str]) -> tuple[dict, dict]:
    """GG-1810: a NEW cache with every settled entry scored by its intended side. An entry stored under the
    wrong side has won / nf_won inverted (binary market: result == side flips with the side). The input is
    never mutated. Entries with no logged intended side, or already on it, are copied as-is."""
    out: dict = {}
    st = {"entries": len(cache), "flipped": 0, "already_right": 0, "no_intended": 0, "flipped_unsettled": 0}
    for oid, rec in cache.items():
        want = intended.get(oid)
        rec = dict(rec) if isinstance(rec, dict) else rec
        if not isinstance(rec, dict) or want is None:
            st["no_intended"] += 1
        elif rec.get("side") == want:
            st["already_right"] += 1
        else:
            rec["wire_side"] = rec.get("side")
            rec["side"] = rec["intended_side"] = want
            rec["rescored"] = True
            if rec.get("settled"):
                for k in ("won", "nf_won"):
                    if k in rec:
                        rec[k] = not rec[k]
                st["flipped"] += 1
            else:
                st["flipped_unsettled"] += 1
        out[oid] = rec
    return out, st


TERMINAL_SLACK_S = 30


def _historical_404_terminal(r: dict, fills_for: Optional[Callable[[str, str], dict]]) -> bool:
    """GG-596/GG-646: a logged cancel_failed whose response was HTTP 404 is already_terminal only when the
    order was terminal BEFORE the cancel attempt (last_update_time <= attempt ts + slack). An order that was
    exchange-canceled at market close hours after a failed 60s cancel is a real failure. No lookup, no
    timestamp, or an unparseable one stays a failure (unverified)."""
    resp = r.get("response")
    if fills_for is None or not (isinstance(resp, dict) and str(resp.get("error")) == "HTTP 404"):
        return False
    st = fills_for(r.get("order_id"), ticker_of(r))
    if str(st.get("status") or "").lower() not in TERMINAL_STATUSES:
        return False
    attempt = _ts(r)
    terminal_at = parse_ts(st.get("last_update"))  # GG-1934
    if terminal_at is None:
        return False
    if attempt is None:
        return False
    if terminal_at.tzinfo is None:
        terminal_at = terminal_at.replace(tzinfo=timezone.utc)
    if attempt.tzinfo is None:
        attempt = attempt.replace(tzinfo=timezone.utc)
    return terminal_at <= attempt + timedelta(seconds=TERMINAL_SLACK_S)


Z95 = 1.645  # one-sided 95%
REJECT_UPPER = 0.05
MIN_FILL_RATE_RATIO = 0.25
MARKOUT_DIR = REPO / "exp_output" / "FORWARD_TEST" / "markouts"


def _clustered(vals_by_game: dict) -> Optional[dict]:
    """Mean and variance of the mean with games as the clusters (ratio estimator, no resampling)."""
    n = sum(len(v) for v in vals_by_game.values())
    if n == 0:
        return None
    m = sum(sum(v) for v in vals_by_game.values()) / n
    var = sum((sum(v) - m * len(v)) ** 2 for v in vals_by_game.values()) / (n * n)
    return {"n": n, "games": len(vals_by_game), "mean": m, "var": var}


def _diff(t: Optional[dict], c: Optional[dict]) -> Optional[dict]:
    if not t or not c:
        return None
    d = t["mean"] - c["mean"]
    se = (t["var"] + c["var"]) ** 0.5
    return {"diff": d, "se": se, "lower95": d - Z95 * se, "upper95": d + Z95 * se}


def load_markouts(path: Path) -> list[dict]:
    rows: list[dict] = []
    try:
        with io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    continue
    except (OSError, EOFError):
        pass
    return rows


def markout_c(rows: list[dict], sport: str, epoch: Optional[datetime], book: str = "shadow") -> dict:
    """Criterion (c): treatment-minus-control 30-minute held-side markout, post-collection fills only.
    W102.2: filtered by (book, sport). Rows written before the book key existed have no 'book'; the collector only
    ever read `shadow_order` events, so they are all shadow and default to it."""
    by: dict[str, dict] = {"control": defaultdict(list), "treatment": defaultdict(list)}
    for r in rows:
        if r.get("sport") != sport or r.get("book", "shadow") != book or r.get("arm") not in by or r.get("h30") is None:
            continue
        ft = _ts({"ts": r.get("fill_ts")}) if r.get("fill_ts") else None
        if epoch is not None and (ft is None or ft < epoch):
            continue
        by[r["arm"]][r.get("game")].append(r["h30"])
    c, t = _clustered(by["control"]), _clustered(by["treatment"])
    out: dict[str, Any] = {"control_n": c["n"] if c else 0, "treatment_n": t["n"] if t else 0}
    d = _diff(t, c)
    out["diff"] = d
    judged = bool(c and t and c["n"] >= JUDGED_N and t["n"] >= JUDGED_N)
    out["judged"] = judged
    out["holds"] = (d["upper95"] >= 0) if (judged and d) else None  # fails only if the diff is credibly negative
    return out


def verdict_for(arms: dict, markout: dict) -> dict:
    """ADR-0072 (a)/(b)/(c) for one (book, sport). arms[arm] = {vals_by_game, orders_post, fills_post}."""
    c, t = arms.get("control"), arms.get("treatment")
    if not c or not t:
        return {"state": "NO VERDICT: one arm has no eligible orders", "judged": False}
    cs, ts_ = _clustered(c["vals_by_game"]), _clustered(t["vals_by_game"])
    d = _diff(ts_, cs)
    rate = lambda a: (a["fills_post"] / a["orders_post"]) if a["orders_post"] else None  # noqa: E731
    rc, rt = rate(c), rate(t)
    ratio = (rt / rc) if (rc and rt is not None) else None
    min_n = min(cs["n"] if cs else 0, ts_["n"] if ts_ else 0)
    out: dict[str, Any] = {
        "control_n": cs["n"] if cs else 0, "treatment_n": ts_["n"] if ts_ else 0,
        "control_games": cs["games"] if cs else 0, "treatment_games": ts_["games"] if ts_ else 0,
        "a_diff": d, "fill_rate_control": rc, "fill_rate_treatment": rt, "b_ratio": ratio,
        "c_markout": markout, "judged_n": JUDGED_N, "judged": min_n >= JUDGED_N}
    if min_n < JUDGED_N:
        out["state"] = f"NO VERDICT YET: judged n not reached (smaller arm n={min_n} of {JUDGED_N}); numbers are descriptive"
        return out
    a_holds = bool(d and d["lower95"] > 0)
    b_holds = bool(ratio is not None and ratio >= MIN_FILL_RATE_RATIO)
    out["a_holds"], out["b_holds"] = a_holds, b_holds
    if d and d["upper95"] < REJECT_UPPER:
        out["state"] = f"REJECT: upper 95% bound of treatment-minus-control {d['upper95']:+.3f} < +{REJECT_UPPER} at judged n"
    elif a_holds and not b_holds:
        out["state"] = "(a) holds but (b) fails: removed fills, not adverse selection"
    elif a_holds and b_holds:
        if not markout.get("judged"):
            out["state"] = "(a)/(b) hold, pending (c)"  # never ADOPT before (c) is judged
        elif markout.get("holds"):
            out["state"] = "ADOPT: (a), (b), (c) all hold at judged n"
        else:
            out["state"] = "(a)/(b) hold, (c) fails: not adopted"
    else:
        out["state"] = "INCONCLUSIVE at judged n: (a) lower bound not above 0 and not rejected"
    return out


def build_report(events: list[dict], now: datetime, fills_for: Optional[Callable[[str, str], dict]],
                 window_note: str = "", since: Optional[datetime] = None,
                 assign: Optional[tuple[str, float]] = None, markout_dir: Path = MARKOUT_DIR,
                 epoch_floor: Optional[datetime] = None) -> dict:
    if epoch_floor is not None:
        events = [r for r in events if _ts(r) >= epoch_floor]
    if since is not None:
        events = [r for r in events if _ts(r) >= since]
    cells: dict[tuple[str, str, str], dict[str, Any]] = defaultdict(lambda: {
        "orders": 0, "rejected": 0, "skips": Counter(), "control_skips": 0,
        "cancel_scheduled": 0, "cancel_ok": 0, "cancel_failed": 0, "cancel_failed_venue": 0,
        "cancel_already_terminal": 0, "no_outcome": 0,
        "fill_orders": [], "first_ts": None, "games": set(), "orders_pre": 0, "orders_post": 0})
    outcome: dict[str, str] = {}
    sched: dict[str, tuple[datetime, str, str]] = {}
    for r in events:
        ev = r.get("event")
        if ev in ("cancel_ok", "cancel_failed", "cancel_already_terminal"):
            outcome[r.get("order_id")] = ev
    day_cancel: dict[str, Counter] = defaultdict(Counter)
    day_skip: dict[str, Counter] = defaultdict(Counter)
    # W81.1: an arm label is only ever the recorded one, at/after the test start (ADR-0072 addendum 2026-10-14);
    # anything without a recorded arm, or before the start, is its own row and never folds into "treatment".
    armed_by_oid = {r.get("order_id"): r["arm"] for r in events
                    if r.get("event") == "shadow_order" and r.get("arm") in ("control", "treatment")
                    and r.get("order_id") and _ts(r) >= CANCEL_PATH_FIX_EPOCH}
    for r in events:
        ev, ts = r.get("event"), _ts(r)
        if ev == "shadow_order":
            arm = r["arm"] if (r.get("arm") in ("control", "treatment") and ts >= CANCEL_PATH_FIX_EPOCH) else UNASSIGNED
        elif ev == "shadow_skip" and r.get("reason") == "control_arm" and ts >= CANCEL_PATH_FIX_EPOCH:
            arm = "control"
        elif book_of(r) == "shadow":
            arm = armed_by_oid.get(r.get("order_id"), UNASSIGNED)
        else:
            arm = UNASSIGNED  # paper rows record no arm
        key = (book_of(r), sport_of(ticker_of(r)), arm)
        c = cells[key]
        if c["first_ts"] is None or ts < c["first_ts"]:
            c["first_ts"] = ts
        day = ts.date().isoformat()
        if ev == "shadow_order":
            if r.get("ok"):
                c["orders"] += 1
                c["orders_pre" if ts < TOPUP_TS else "orders_post"] += 1
                c["games"].add(game_of(ticker_of(r)))
                if r.get("order_id"):
                    c["fill_orders"].append((r["order_id"], ticker_of(r), ts))
            else:
                c["rejected"] += 1
            day_skip[day]["orders"] += 1
        elif ev in ("shadow_skip", "skip"):
            reason = str(r.get("reason"))
            if reason == "control_arm":
                c["control_skips"] += 1
            elif reason in LISTING_SKIP_REASONS:
                c["skips"][reason] += 1
                day_skip[day]["listing_skips"] += 1
            else:
                c["skips"][reason] += 1
                day_skip[day]["skips"] += 1
        elif ev == "cancel_scheduled":
            c["cancel_scheduled"] += 1
            if book_of(r) == "paper":
                c["orders"] += 1
                c["orders_pre" if ts < TOPUP_TS else "orders_post"] += 1
                c["games"].add(game_of(ticker_of(r)))
                day_skip[day]["orders"] += 1
                c["fill_orders"].append((r["order_id"], ticker_of(r), ts))
            oid = r.get("order_id")
            # GG-754: epoch-gated like the cancel-failure check - a pre-fix orphan must not re-trip the turn-off forever
            if oid not in outcome and ts >= CANCEL_PATH_FIX_EPOCH and (now - ts).total_seconds() > NO_OUTCOME_S:
                c["no_outcome"] += 1
        elif ev in ("cancel_ok", "cancel_failed", "cancel_already_terminal"):
            if ev == "cancel_failed" and _historical_404_terminal(r, fills_for):
                ev = "cancel_already_terminal"  # GG-596: pre-fix rows; the order was already terminal
            if ev == "cancel_failed" and (r.get("venue_transient") or is_venue_transient(r.get("response"))):
                ev = "cancel_failed_venue"  # ADR-0072 addendum 2026-10-15: exchange 5xx / network, reported apart
            c[ev] += 1
            if ts >= CANCEL_PATH_FIX_EPOCH:
                day_cancel[day][ev] += 1
    cell_out = []
    verdict_in: dict[tuple[str, str], dict] = defaultdict(dict)
    for (book, sport, arm), c in sorted(cells.items()):
        if c["first_ts"] is None:
            continue
        rows = [fills_for(oid, tk) for oid, tk, _ in c["fill_orders"]] if fills_for else []
        fill_meta = [m for m, x in zip(c["fill_orders"], rows) if x.get("fills", 0) > 0]
        per_game = Counter(game_of(tk) for _, tk, _ in fill_meta)
        pg = sorted(per_game.values())
        nonfill = [x for x in rows if x.get("fills", 0) <= 0 and "nf_won" in x]
        nf_wins = sum(1 for x in nonfill if x["nf_won"])
        filled = [x for x in rows if x.get("fills", 0) > 0]
        settled = [x for x in filled if x.get("settled") and x.get("price") is not None]
        wins = sum(1 for x in settled if x.get("won"))
        if fills_for and book == "shadow" and arm in ("control", "treatment"):
            vbg: dict = defaultdict(list)  # W81.1-B: only orders submitted at/after the top-up count toward the verdict
            fills_post_n = 0
            for (_, tk, ots), x in zip(c["fill_orders"], rows):
                if ots < TOPUP_TS or x.get("fills", 0) <= 0:
                    continue
                fills_post_n += 1
                if x.get("settled") and x.get("price") is not None:
                    vbg[game_of(tk)].append((1.0 if x["won"] else 0.0) - x["price"])
            verdict_in[(book, sport)][arm] = {"vals_by_game": dict(vbg), "orders_post": c["orders_post"], "fills_post": fills_post_n}
        attempts = c["cancel_ok"] + c["cancel_failed"]
        days = max((now - c["first_ts"]).total_seconds() / 86400.0, 1.0)
        per_week = len(filled) / days * 7.0 if fills_for else None
        cell_out.append({
            "book": book, "sport": sport, "arm": arm,
            "orders": c["orders"], "rejected": c["rejected"],
            "distinct_games": len(c["games"]),
            "fills_per_game_max": max(pg) if pg else None,
            "fills_per_game_median": statistics.median(pg) if pg else None,
            "orders_pre_topup": c["orders_pre"], "orders_post_topup": c["orders_post"],
            "fills_pre_topup": (sum(1 for _, _, t in fill_meta if t < TOPUP_TS) if fills_for else None),
            "fills_post_topup": (sum(1 for _, _, t in fill_meta if t >= TOPUP_TS) if fills_for else None),
            "skips_by_reason": dict(c["skips"]), "control_arm_skips": c["control_skips"],
            "cancels": {"scheduled": c["cancel_scheduled"], "ok": c["cancel_ok"], "failed": c["cancel_failed"],
                        "failed_venue_transient": c["cancel_failed_venue"],
                        "already_terminal": c["cancel_already_terminal"],
                        "no_outcome_over_15m": c["no_outcome"]},
            "cancel_success_rate": (c["cancel_ok"] / attempts) if attempts else None,
            "fills": len(filled) if fills_for else None,
            "fills_settled": len(settled) if fills_for else None,
            "win_rate_on_fills": (wins / len(settled)) if settled else None,
            "settle_minus_price_on_fills": (sum((1.0 if x["won"] else 0.0) - x["price"] for x in settled) / len(settled)) if settled else None,
            "non_fills_resolved": len(nonfill),
            "win_rate_on_non_fills": (nf_wins / len(nonfill)) if nonfill else None,
            "fills_per_week": per_week,
            "projected_fills_8wk": None if per_week is None else per_week * WEEKS,
            "on_pace_for_550_in_8wk": None if per_week is None else per_week * WEEKS >= JUDGED_N,
            "observed_days": round(days, 2),
            "control_note": ("SHADOW control arm (W69.1/GG-586): model-mid order, no cancel; treatment-minus-control formable from fills"
                             if book == "shadow" else "paper control orders are not in this log"),
        })
    # ---- ADR-0072 turn-off conditions ----
    trips: list[dict] = []
    checks: dict[str, Any] = {}
    last_days = sorted(day_cancel)[-2:]
    worst = max(((d, day_cancel[d]["cancel_failed"] / max(1, day_cancel[d]["cancel_ok"] + day_cancel[d]["cancel_failed"]))
                 for d in last_days), key=lambda x: x[1], default=(None, 0.0))
    checks["cancel_fail_rate_gt_10pct_in_a_day"] = {"worst_day": worst[0], "rate": worst[1],
                                                  "venue_transient_failures_by_day": {d: day_cancel[d]["cancel_failed_venue"] for d in last_days},
                                                  "scope": "our-side failures only; exchange 5xx / network errors reported in their own line", "epoch": CANCEL_PATH_FIX_EPOCH.isoformat(),
                                                  "tripped": worst[1] > CANCEL_FAIL_MAX}
    sk_days = [d for d in sorted(day_skip) if d != now.date().isoformat()][-3:]
    rates = [day_skip[d]["skips"] / (day_skip[d]["skips"] + day_skip[d]["orders"]) for d in sk_days
             if day_skip[d]["skips"] + day_skip[d]["orders"] > 0]
    checks["skip_rate_gt_90pct_three_days"] = {"days": sk_days, "rates": rates,
                                               "scope": "policy skips only; listing skips reported separately",
                                               "listing_skips_by_day": {d: day_skip[d]["listing_skips"] for d in sk_days},
                                               "tripped": len(sk_days) == 3 and len(rates) == 3 and all(x > SKIP_RATE_MAX for x in rates)}
    n_no = sum(x["cancels"]["no_outcome_over_15m"] for x in cell_out)
    checks["scheduled_cancel_no_outcome_15m"] = {"count": n_no, "tripped": n_no > 0}
    mrows = load_markouts(markout_dir / "markouts.jsonl")
    epoch = None
    try:
        epoch = _ts({"ts": json.loads((markout_dir / "EPOCH.json").read_text())["collection_start"]})  # ledger-read-ok: EPOCH.json is a one-line status file (collection_start)
    except (OSError, ValueError, KeyError):
        pass
    # W109.6: the markout check is epoch-gated like the cancel-failure / orphan checks (GG-754 pattern). Fills before the
    # GG-1771 epoch had NO-side prices mirrored, so their held-side markouts are not evidence; the floor is the later of
    # the collector's EPOCH.json and the report's epoch_floor. Without this a pre-epoch NO-side artifact tripped the
    # turn-off on 2026-11-05 and kept it tripped (the store is append-only, so it re-tripped daily).
    if epoch_floor is not None and (epoch is None or epoch_floor > epoch):
        epoch = epoch_floor
    mk = {sp: markout_c(mrows, sp, epoch, "shadow") for _, sp in SPORTS}
    mk_tripped = [sp for sp, m in mk.items() if m["judged"] and m["holds"] is False]
    checks["treatment_markout_30m_worse_than_control"] = {
        "tripped": bool(mk_tripped), "tripped_sports": mk_tripped,
        "status": ("COLLECTING" if epoch else "NOT_EVALUABLE"),
        "collection_start": epoch.isoformat() if epoch else None,
        "n_by_sport": {sp: {"control": m["control_n"], "treatment": m["treatment_n"], "judged": m["judged"]} for sp, m in mk.items()},
        "reason": ("forward collector (W81.1-B); judged at the same n rule on post-collection fills" if epoch
                   else "collector has not written EPOCH.json yet")}
    checks["order_on_non_demo_host"] = {"tripped": False, "status": "GUARDED",
                                        "reason": "demo_host_ok() refuses at the order path; this job reads demo only"}
    for name, ch in checks.items():
        if ch.get("tripped"):
            trips.append({"condition": name, **ch})
    return {"generated_utc": now.isoformat(), "judged_n_per_arm": JUDGED_N, "weeks": WEEKS,
            "since": since.isoformat() if since else None, "cells": cell_out, "turn_off_checks": checks, "tripped": trips, "note": window_note,
            "test_start_utc": CANCEL_PATH_FIX_EPOCH.isoformat(), "topup_utc": TOPUP_TS.isoformat(),
            "verdicts": {f"{b}|{sp}": verdict_for(arms, mk.get(sp, {})) for (b, sp), arms in sorted(verdict_in.items())},
            "verdict_rules": {"unit": "per (book, sport)", "eligible_fills": f"order submitted at/after {TOPUP_TS.isoformat()} (cash-starved days excluded; earlier fills are descriptive only)",
                              "(c)": "forward-collected 30-min markout; never ADOPT before (c) is judged"},
            "assignment_check": assignment_check(events, *assign) if assign else None}


def arm_orders_report(rows: list[dict], fills_for: Optional[Callable[[str, str], dict]],
                      markouts: Optional[list[dict]] = None, epoch: datetime = GG1771_EPOCH) -> dict:
    """W112.3 (ADR-0072 addendum 2026-11-12): router-arm orders, reported PER ARM and on their own rows, never folded into
    treatment / control. Rows are the arm-order log (logs/arm_orders/orders.jsonl: arm_order, arm_skip, arm_would_order).
    Split by data epoch (GG-1771): `pre_epoch_yes_only` (NO-side fills before the epoch were mirror-priced and are dropped)
    and `post_epoch_all_sides`. Per arm: orders, fills, fill rate, P&L per filled contract before fees (settle minus price),
    win rate on fills vs the counterfactual win rate of unfilled orders (E3, adverse selection), 30-minute markout where the
    markout collector wrote one for that order_id (it does not yet read arm orders: n_markout 0 says so)."""
    mk = {m["order_id"]: m for m in (markouts or []) if m.get("order_id") and m.get("h30") is not None}
    out: dict[str, Any] = {}
    for r in rows:
        if r.get("event") != "arm_order" or not r.get("ok") or not r.get("order_id"):
            continue
        ts = _ts(r)
        post = ts >= epoch
        if not post and r.get("side") != "yes":
            continue  # pre-epoch NO side: mirror-priced, not evidence
        tk = r.get("placement") == TAKER  # W152.4 (GG-2064): an earned-leaf taker order is its own row, never pooled into the arm's
        key = f"{r.get('arm')}|{TAKER + '|' if tk else ''}{'post_epoch_all_sides' if post else 'pre_epoch_yes_only'}"  # resting E1 / E2 / E3
        c = out.setdefault(key, {"arm": r.get("arm"), "epoch": "post_epoch_all_sides" if post else "pre_epoch_yes_only",
                                 "orders": 0, "fills": 0, "pnl": [], "won": [], "nf_won": [], "markout": [],
                                 "assignment": Counter(), "placement": TAKER if tk else None})
        c["orders"] += 1
        c["assignment"][r.get("adr0072_assignment")] += 1
        f = fills_for(r["order_id"], r.get("ticker")) if fills_for else None
        if f and (f.get("fills") or 0) > 0:
            c["fills"] += 1
            if f.get("settled") and f.get("won") is not None:
                c["won"].append(1.0 if f["won"] else 0.0)
                price = float(f.get("price") if f.get("price") is not None else r.get("entry_price"))
                c["pnl"].append((1.0 - price) if f["won"] else -price)
            if r["order_id"] in mk:
                c["markout"].append(float(mk[r["order_id"]]["h30"]))
        elif f and f.get("nf_won") is not None:
            c["nf_won"].append(1.0 if f["nf_won"] else 0.0)
    mean = lambda v: (sum(v) / len(v)) if v else None  # noqa: E731
    res = {}
    for k, c in sorted(out.items()):
        res[k] = {"arm": c["arm"], "epoch": c["epoch"], "orders": c["orders"], "fills": c["fills"],
                  "fill_rate": (c["fills"] / c["orders"]) if c["orders"] else None,
                  "pnl_per_filled_contract_before_fees": mean(c["pnl"]), "n_settled_fills": len(c["pnl"]),
                  "win_rate_fills": mean(c["won"]), "win_rate_nonfills_counterfactual": mean(c["nf_won"]),
                  "n_nonfills_resolved": len(c["nf_won"]), "markout_30m_mean": mean(c["markout"]),
                  "n_markout": len(c["markout"]), "assignment_it_would_have_had": dict(c["assignment"])}
        if c["placement"]:
            res[k]["placement"] = c["placement"]
    skips = Counter((r.get("arm"), r.get("reason")) for r in rows if r.get("event") == "arm_skip" and _ts(r) >= epoch)
    would = Counter(r.get("arm") for r in rows if r.get("event") == "arm_would_order" and _ts(r) >= epoch)
    return {"by_arm": res, "dry_run_would_orders_by_arm": dict(would),
            "skips_by_arm_reason": {f"{a}|{b}": n for (a, b), n in sorted(skips.items(), key=str)},
            "note": "own rows; the treatment/control placement comparison is read on shadow_order rows only (ADR-0072 addendum 2026-11-12)"}


def arm_orders_join(rows: list[dict], client: Any, now: datetime) -> dict:
    """W116.2: placement.join over the arm-order log (scripts/arm_orders_read.make_join_inputs supplies the read-only GETs)."""
    import importlib.util
    from prediction_market_bot.c5_execution.placement import join as pj
    spec = importlib.util.spec_from_file_location("arm_orders_read", Path(__file__).with_name("arm_orders_read.py"))
    aor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(aor)
    fills, market_of, candles_of, note = aor.make_join_inputs(rows, client, now)
    recs = pj.records(rows, fills, market_of, candles_of, now)
    return {"note": note, "health": pj.join_health(recs), "per_arm": pj.per_arm(recs),
            "per_arm_option": pj.per_arm(recs, by="option")}


def _override_for(env_path: Path) -> Path:
    return env_path.with_name("demo_fill.override.env")


def switches_active(env_path: Path = ENV_FILE) -> bool:
    """Effective state: a switch is active when the tracked config sets it AND the untracked
    override (W69.1/GG-587) does not set that key to ``off``."""
    if not env_path.exists():
        return False
    ov = {}
    try:
        for l in _override_for(env_path).read_text().splitlines():  # ledger-read-ok: env file of KEY=value lines (a few hundred bytes)
            if "=" in l and not l.lstrip().startswith("#"):
                k, v = l.split("=", 1)
                ov[k.strip()] = v.strip()
    except OSError:
        pass
    return any(l.split("=", 1)[0].strip() in SWITCH_KEYS and not l.lstrip().startswith("#")
               and ov.get(l.split("=", 1)[0].strip(), "x") != "off"
               for l in env_path.read_text().splitlines() if "=" in l)  # ledger-read-ok: env file of KEY=value lines (a few hundred bytes)


def turn_off(trips: list[dict], now: datetime, env_path: Path = ENV_FILE, log: Optional[Callable[[dict], None]] = None) -> bool:
    """W69.1/GG-587: write ``<switch>=off`` to the untracked, git-ignored deploy/demo_fill.override.env,
    which the policy reads last. The tracked demo_fill.env is NOT touched, so the VPS tree stays clean and
    vps_deploy.sh's dirty-tree guard never trips. Idempotent. Returns True if it changed the override."""
    if not trips or not switches_active(env_path):
        return False
    why = ",".join(t["condition"] for t in trips)
    atomic_write_text(
        _override_for(env_path),
        f"# TURNED OFF {now.isoformat()} by demo_fill_forward_report ({why}). Delete this file to re-enable.\n"
        + "".join(f"{k}=off\n" for k in SWITCH_KEYS))
    if log:
        log({"event": "turn_off", "conditions": [t["condition"] for t in trips], "env_file": str(_override_for(env_path))})
    return True


def summary_line(rep: dict) -> str:
    parts = []
    for c in rep["cells"]:
        f = "n/a" if c["fills"] is None else str(c["fills"])
        s = "n/a" if c["settle_minus_price_on_fills"] is None else f"{c['settle_minus_price_on_fills']:+.2f}"
        parts.append(f"{c['book']}/{c['sport']}/{c.get('arm', '?')}: orders={c['orders']} fills={f} games={c.get('distinct_games', 'n/a')} s-p={s}")
    t = [x["condition"] for x in rep["tripped"]]
    v = "; ".join(f"{k}: {x['state'].split(':')[0]}" for k, x in (rep.get("verdicts") or {}).items())
    if v:
        parts.append("VERDICT[" + v + "]")
    return ("FORWARD-TEST (ADR-0072) " + rep["generated_utc"][:16] + "Z | " + ("; ".join(parts) or "no events yet")
            + " | turn-off: " + ("TRIPPED " + ",".join(t) if t else "none tripped"))


def print_cached(path: Path) -> int:
    """W82.2: print a report JSON this script already wrote (no demo-API fetch, no switch edit). Bridge-safe."""
    try:
        rep = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"NO CACHED REPORT at {path}: {type(e).__name__}")
        return 1
    print(f"generated_utc={rep.get('generated_utc')} test_start={rep.get('test_start_utc')} topup={rep.get('topup_utc')}")
    print("assignment_check=" + json.dumps(rep.get("assignment_check"), default=str))
    print("tripped=" + json.dumps(rep.get("tripped"), default=str))
    for c in rep.get("cells", []):
        print("CELL " + json.dumps(c, default=str))
    for k, v in (rep.get("verdicts") or {}).items():
        print(f"VERDICT {k} " + json.dumps(v, default=str))
    print("verdict_rules=" + json.dumps(rep.get("verdict_rules"), default=str))
    return 0


def _assign_params(env_path: Path) -> Optional[tuple[str, float]]:
    kv: dict[str, str] = {}
    try:
        for line in env_path.read_text().splitlines():  # ledger-read-ok: env file of KEY=value lines (a few hundred bytes)
            k, sep, v = line.partition("=")
            if sep and not k.strip().startswith("#"):
                kv[k.strip()] = v.strip().strip("\"'")
        return kv["DEMO_FILL_SEED"], float(kv["DEMO_FILL_ASSIGN_SHARE"])
    except (OSError, KeyError, ValueError):
        return None


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=None)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--env-file", default=str(ENV_FILE))
    ap.add_argument("--no-fills", action="store_true", help="skip demo API reads (log-only counts)")
    ap.add_argument("--since", default=None, help="ISO ts; read-back window (e.g. the cancel-path re-arm epoch)")
    ap.add_argument("--no-act", action="store_true", help="report only; never edit the switch config")
    ap.add_argument("--rescore-cache", action="store_true",
                    help="GG-1810: write demo_fill_forward_cache_rescored.json (intended-side scoring); never touches the raw cache")
    ap.add_argument("--print-json", default=None, help="print an already-written report JSON and exit (no fetch, no act)")
    a = ap.parse_args(argv)
    if a.print_json:
        return print_cached(Path(a.print_json))
    os.environ["BOT_ENV"] = "paper"  # demo only; .env must not flip the host
    from prediction_market_bot.c5_execution import demo_fill_policy as pol
    now = datetime.now(timezone.utc)
    outp = Path(a.out)
    cache_p = outp.with_name("demo_fill_forward_cache.json")
    cache = _load_cache(cache_p)
    sides: dict[str, str] = {}
    events = load_events(Path(a.log) if a.log else REPO / pol.DEFAULT_LOG, policy_keep(sides, GG1771_EPOCH))
    if a.rescore_cache:
        new, st = rescore_cache({k: v.as_dict() if v.__class__ is _Entry else v for k, v in cache.items()}, sides)
        atomic_write_text(cache_p.with_name("demo_fill_forward_cache_rescored.json"), json.dumps(new))
        print(json.dumps(st))
        return 0
    fills_for = None
    client = None
    note = ""
    if not a.no_fills:
        try:
            from prediction_market_bot import t4_fill_status as tf
            tf._load_dotenv_if_needed(REPO / ".env")
            os.environ["BOT_ENV"] = "paper"
            from prediction_market_bot.c5_execution.kalshi_client import KalshiMarketClient
            from prediction_market_bot.c5_execution.shadow_flat_stake import demo_host_ok
            client = KalshiMarketClient.from_env()
            if not demo_host_ok():
                note = "fills skipped: host is not demo"
            elif not client.has_signing_key():
                note = "fills skipped: no signing key"
            else:
                fills_for = lambda oid, tk: lookup_fill(client, oid, tk, cache, sides.get(oid))  # noqa: E731
        except Exception as e:  # noqa: BLE001 - report must still be written from the log
            note = f"fills skipped: {type(e).__name__}"
    since = parse_ts(a.since) if a.since else None
    rep = build_report(events, now, fills_for, note, since, _assign_params(Path(a.env_file)), epoch_floor=GG1771_EPOCH)
    del events  # W138.4: not read again; release it before the arm-order log loads (the two used to be alive together)
    rep["gg1771_epoch"] = GG1771_EPOCH.isoformat()
    try:  # W112.3: per-arm E1/E2/E3 + markout on the arm-order log; a failure never blocks the main report
        arm_rows = load_events(REPO / "logs" / "arm_orders" / "orders.jsonl" if not a.log else Path(a.log).parent / "arm_orders" / "orders.jsonl", slim_arm_event_compact)
        sides.update({r["order_id"]: r["side"] for r in arm_rows if r.get("event") == "arm_order" and r.get("order_id") and r.get("side")})  # intended side, read by fills_for
        rep["arm_orders"] = arm_orders_report(arm_rows, fills_for, load_markouts(MARKOUT_DIR / "markouts.jsonl"))
    except Exception as e:  # noqa: BLE001
        rep["arm_orders"] = {"error": type(e).__name__}
    if fills_for is not None:
        try:  # W116.2: the one-pull per-order join - E1/E2/E3 + markouts per arm and per placement option, epochs never pooled
            rep["arm_orders_join"] = arm_orders_join(arm_rows, client, now)
        except Exception as e:  # noqa: BLE001 - never blocks the main report
            rep["arm_orders_join"] = {"error": type(e).__name__}
    if since is not None:
        a.no_act = True  # a windowed read-back never edits the switch config
    if not a.no_act and turn_off(rep["tripped"], now, Path(a.env_file), pol.append_log):
        rep["switches_turned_off"] = True
    rep["switches_active"] = switches_active(Path(a.env_file))
    outp.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(outp, json.dumps(rep, indent=2, default=str) + "\n")
    try:
        _write_json_atomic(cache_p, cache)
    except OSError:
        pass
    print(summary_line(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
