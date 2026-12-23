"""W64.2 / ADR-0072 (PROPOSED): demo fill placement policy. DEMO ONLY, OFF BY DEFAULT.

Why: 63.3 found resting demo orders fill mostly when the market moves against us (fills win
24-28% vs 49-52% for never-filled; settle-minus-price -0.25 T4 / -0.39 T1 on fills). Orders rest
40-100 min at the model mid.

R1  cancel an unfilled order after N seconds (DEMO_FILL_CANCEL_AFTER_S, default 60).
R2  price from the live venue book at submit, not the model mid: rest at OUR side's best bid
    (join the queue, never cross), because a stale model mid is the price most likely to be hit
    only after the market has already moved. Skip when the book is one-sided or the model mid
    and the book mid differ by more than DEMO_FILL_MAX_MID_GAP (the model and market disagree
    about where the market is, so neither price is trustworthy).

Switch: DEMO_FILL_PLACEMENT_RULE. Only the exact value ``book_anchor_cancel`` turns it ON; unset,
empty or anything else is OFF (fail closed) and the caller's behaviour is byte-identical to today.
Assignment: DEMO_FILL_ASSIGN_SHARE of eligible orders (default 1.0), chosen by a seeded hash of
position_id, so the arm is reproducible and the rest are an untouched control.

Sizing is never touched here. Every skip / cancel is appended to a JSONL log with its reason.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

SWITCH_ENV = "DEMO_FILL_PLACEMENT_RULE"
SWITCH_ON_VALUE = "book_anchor_cancel"
CANCEL_AFTER_ENV = "DEMO_FILL_CANCEL_AFTER_S"
MAX_GAP_ENV = "DEMO_FILL_MAX_MID_GAP"
SHARE_ENV = "DEMO_FILL_ASSIGN_SHARE"
SEED_ENV = "DEMO_FILL_SEED"
LOG_ENV = "DEMO_FILL_POLICY_LOG"

DEFAULT_CANCEL_AFTER_S = 60.0
DEFAULT_MAX_MID_GAP = 0.05
DEFAULT_SHARE = 1.0
DEFAULT_SEED = "w64-2"
DEFAULT_LOG = Path("logs/demo_fill_policy.jsonl")

LISTING_TTL_ENV = "DEMO_LISTING_TTL_S"
DEFAULT_LISTING_TTL_S = 300.0
CASH_TTL_ENV = "DEMO_CASH_TTL_S"
DEFAULT_CASH_TTL_S = 2.0
_CASH_CACHE: list[Any] = [None, 0.0]  # [balance_usd, monotonic ts]
_REFUSAL_CACHE: list[Any] = [None, 0.0]  # [balance dict, monotonic ts]; logging only, never read by a gate
REFUSAL_BAL_TTL_S = 15.0  # a refusal burst is one GET, not one per refused order
_LISTING_CACHE: dict[str, tuple[bool, float]] = {}  # ticker -> (listed, monotonic ts); unknown is never cached


OVERRIDE_FILE_ENV = "DEMO_FILL_OVERRIDE_FILE"
OVERRIDE_NAME = "demo_fill.override.env"


def override_path() -> Path:
    """W69.1/GG-587: untracked, git-ignored override the turn-off writes. Read LAST: a key present
    here beats the tracked deploy/demo_fill.env and the process environment."""
    return Path(os.environ.get(OVERRIDE_FILE_ENV) or Path(__file__).resolve().parents[3] / "deploy" / OVERRIDE_NAME)


def read_override() -> dict[str, str]:
    try:
        text = override_path().read_text()  # ledger-read-ok: the git-ignored deploy override: a few KEY=value lines
    except OSError:
        return {}
    out: dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def switch_value(name: str) -> str:
    """Effective value of a switch: override file (if it sets the key) else the environment."""
    ov = read_override()
    return (ov[name] if name in ov else os.environ.get(name, "")).strip()


def is_enabled() -> bool:
    return switch_value(SWITCH_ENV) == SWITCH_ON_VALUE


BOOK_PRICING_ENV = "DEMO_BOOK_PRICING"  # W157.2 / GG-2073 / T-114: which venue's book prices a demo order. Default OFF = production.
BOOK_PRICING_ON_VALUE = "demo_book"


def book_pricing_on() -> bool:
    """W157.2: True only when DEMO_BOOK_PRICING is exactly ``demo_book`` (override file beats environment, like every switch here).
    Unset, empty, ``on``, ``true`` or anything else = OFF (fail closed): ``decide`` reads the PRODUCTION book through
    ``client.get_market_book`` exactly as before. ON: it reads the authenticated DEMO book through ``client.get_demo_market_book``
    and never falls back to production. Applies to every caller of ``decide`` (arm orders, props orders, shadow flat stake, paper trader)."""
    return switch_value(BOOK_PRICING_ENV) == BOOK_PRICING_ON_VALUE


CROSSING_ENV = "DEMO_BOOK_CROSSING"  # W163.3 / E1-E3: cross the DEMO book for an edge arm when the edge pays the spread and the fee. Default OFF.
CROSSING_ON_VALUE = "edge"
POP_TAKER, POP_RESTING = "taker", "resting"  # the order row's population label (PREREG_DRAFT_DEMO_BOOK_EXEC_1 s1), present only when the switch is ON


def crossing_on() -> bool:
    """W163.3: True only when DEMO_BOOK_CROSSING is exactly ``edge`` AND DEMO_BOOK_PRICING is on (a crossing price is only meaningful
    against the demo book the order will meet; with production pricing the branch does not exist). Override file beats environment,
    like every switch here. Unset, empty, ``on``, ``true`` or anything else = OFF (fail closed): the order stream is byte-identical to today."""
    return switch_value(CROSSING_ENV) == CROSSING_ON_VALUE and book_pricing_on()


def crossing_plan(arm: str, edge_arms: Any, side: str, p_yes: Any, meta: Optional[dict], taker_fee: Optional[float]) -> dict[str, Any]:
    """W163.3: the placement branch for ONE order, pure, from the demo book ``decide`` already read (no API call).
    Cross (take the far touch) only when ALL of: the book is the DEMO book and two-sided; the far touch shows a known size > 0; the arm is an
    edge arm (FADE / MODEL_FADE enter on a model edge, so they have an edge to pay a spread with; RIDE / MOMENTUM / POT_OF_GOLD enter on
    tree state and rest); and  own_p - own_ask - taker_fee > 0  (the same test as  edge_vs_mid - half_spread - fee > 0, strict).
    Otherwise rest. Returns {"cross": bool, "reason": str, "fields": {...}}; ``fields`` is merged into the order row (only when the switch is ON)."""
    m = meta or {}
    f: dict[str, Any] = {"demo_cross_reason": None, "demo_cross_net": None, "demo_edge_vs_mid": None, "demo_half_spread": None,
                         "demo_taker_fee": None, "demo_far_touch_size": None}

    def rest(reason: str) -> dict[str, Any]:
        f["demo_cross_reason"] = reason
        return {"cross": False, "reason": reason, "fields": f}

    if m.get("book_source") != "demo":
        return rest("not_demo_book")
    try:
        bid, ask = float(m["yes_bid"]), float(m["yes_ask"])
    except (KeyError, TypeError, ValueError):
        return rest("book_unusable")
    if side not in ("yes", "no") or not (0.0 < bid < ask < 1.0):
        return rest("one_sided_or_unusable_book")  # never cross a one-sided book
    far_size = m.get("yes_ask_size") if side == "yes" else m.get("yes_bid_size")
    try:
        far_size = None if far_size is None else float(far_size)
    except (TypeError, ValueError):
        far_size = None
    f["demo_far_touch_size"] = far_size
    if far_size is None:
        return rest("far_touch_size_unknown")
    if far_size <= 0:
        return rest("far_touch_empty")
    if str(arm) not in set(edge_arms):
        return rest("arm_has_no_model_edge")
    if p_yes is None or taker_fee is None:
        return rest("no_model_p" if p_yes is None else "no_taker_fee")
    own_p = float(p_yes) if side == "yes" else 1.0 - float(p_yes)
    own_bid, own_ask = (bid, ask) if side == "yes" else (1.0 - ask, 1.0 - bid)
    half = (own_ask - own_bid) / 2.0
    edge_mid = own_p - (own_bid + own_ask) / 2.0
    net = own_p - own_ask - float(taker_fee)
    f.update(demo_cross_net=round(net, 4), demo_edge_vs_mid=round(edge_mid, 4), demo_half_spread=round(half, 4), demo_taker_fee=round(float(taker_fee), 5))
    if round(net, 9) > 0.0:  # rounded so float noise at an exact tie cannot cross
        f["demo_cross_reason"] = f"edge {edge_mid:+.3f} > fee {float(taker_fee):.3f} + half-spread {half:.3f}"
        return {"cross": True, "reason": "cross", "fields": f}
    return rest("edge_below_cost")


ADOPT_ENV = "DEMO_FILL_ADOPT_BOOK_SPORT"  # W102.2: per-(book, sport) placement switch, default OFF everywhere
_ADOPT_SPORTS = (("KXMLB", "MLB"), ("KXNBA", "NBA"), ("KXNHL", "NHL"), ("KXNFL", "NFL"))


def sport_of_ticker(ticker: Any) -> str:
    t = str(ticker or "").upper()
    return next((s for p, s in _ADOPT_SPORTS if t.startswith(p)), "OTHER" if t else "UNKNOWN")


def adopt_on(book: str, sport: str) -> bool:
    """W102.2 / ADR-0072 addendum (PROPOSED): True only if ``book:SPORT`` is listed in
    DEMO_FILL_ADOPT_BOOK_SPORT (comma-separated, e.g. ``shadow:NFL``). Unset/empty/anything
    unlisted = OFF (fail closed). Applies the treatment placement rule (book-anchored post,
    cancel at the configured seconds) to every order of that (book, sport), whatever its
    forward-test hash arm. Does not itself enable the placement rule: that switch must be ON."""
    want = f"{book}:{sport}".strip().lower()
    return want in {x.strip().lower() for x in switch_value(ADOPT_ENV).split(",") if x.strip()}


def _float_env(name: str, default: float) -> float:
    try:
        v = float(os.environ.get(name, ""))
    except ValueError:
        return default
    return v if v == v and v >= 0 else default


def log_path() -> Path:
    return Path(os.environ.get(LOG_ENV) or DEFAULT_LOG)


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


LOG_WRITE_FAILURES = 0  # GG-675: audit rows this process could not write


def append_log(event: dict[str, Any]) -> None:
    """Append one audit row. A logging failure never blocks or alters an order, but it is printed to stderr with the
    row itself (so the journal keeps it) and counted in LOG_WRITE_FAILURES."""
    try:
        p = log_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a") as fh:
            fh.write(json.dumps({"ts": _utcnow(), **event}, default=str) + "\n")
    except OSError as e:
        global LOG_WRITE_FAILURES
        LOG_WRITE_FAILURES += 1
        print(f"DEMO_FILL_LOG_WRITE_FAILED count={LOG_WRITE_FAILURES} error={e!r} row={json.dumps(event, default=str)}",
              file=sys.stderr, flush=True)


def assigned(position_id: str) -> bool:
    """Seeded, deterministic share assignment (same id + seed -> same arm)."""
    share = min(1.0, _float_env(SHARE_ENV, DEFAULT_SHARE))
    seed = os.environ.get(SEED_ENV) or DEFAULT_SEED
    h = hashlib.sha256(f"{seed}|{position_id}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2**64 < share


def listing_skip_reason(client: Any, ticker: str) -> Optional[str]:
    """W67.2/GG-564. None = the ticker is listed on the demo venue (go on). Otherwise the skip
    reason: ``not_listed_on_demo`` (404) or ``demo_listing_unknown`` (read failed -- fail closed,
    never assume listed). Call BEFORE ``assigned``: the skip is arm-blind, so both arms lose the
    same unlistable orders and E1 can be reported over all intended orders and demo-listed only.
    Cached per ticker for DEMO_LISTING_TTL_S (a listing changes rarely within a game)."""
    ttl = _float_env(LISTING_TTL_ENV, DEFAULT_LISTING_TTL_S)
    hit = _LISTING_CACHE.get(ticker)
    now = time.monotonic()
    if hit is not None and now - hit[1] < ttl:
        listed = hit[0]
    else:
        try:
            listed = client.is_listed_on_demo(ticker)
        except Exception:  # noqa: BLE001 - a failed read is a skip, never an order
            listed = None
        if listed is None:
            return "demo_listing_unknown"
        _LISTING_CACHE[ticker] = (listed, now)
    return None if listed else "not_listed_on_demo"


def cash_skip_reason(client: Any, stake_usd: float) -> Optional[str]:
    """W77.1/GG-840. None = go on. ``insufficient_demo_cash`` only when a successful balance read
    says cash < stake. Arm-blind like the listing check (call BEFORE ``assigned``): both arms lose
    the same orders, and these are orders the venue would have rejected anyway (insufficient_balance),
    so the placed count per arm is unchanged -- only the wasted venue call and the noisy rejection go.
    A failed or malformed read fails OPEN (the venue still decides); the cash read is cached
    DEMO_CASH_TTL_S so a burst of candidates is one GET."""
    ttl = _float_env(CASH_TTL_ENV, DEFAULT_CASH_TTL_S)
    now = time.monotonic()
    bal = _CASH_CACHE[0] if _CASH_CACHE[0] is not None and now - _CASH_CACHE[1] < ttl else None
    if bal is None:
        try:
            ok, data = client.get_balance()
            bal = float(data["balance_usd"]) if ok else None
        except Exception:  # noqa: BLE001 - an unreadable balance never blocks an order
            bal = None
        if bal is None:
            return None
        _CASH_CACHE[0], _CASH_CACHE[1] = bal, now
    return "insufficient_demo_cash" if bal < float(stake_usd) else None


def refusal_context(client: Any, open_positions: Any) -> dict[str, Any]:
    """W96.3/GG-1481: demo balance and open exposure to log beside a refused order. LOGGING ONLY: it feeds no
    gate and never raises. Balance is its own short cache (REFUSAL_BAL_TTL_S, with its age logged) so it
    cannot change what ``cash_skip_reason`` sees. ``open_exposure_usd`` is the bot's own open_positions
    stakes; cash reserved by resting orders from other books is what the venue balance read reflects."""
    ctx: dict[str, Any] = {}
    try:
        now = time.monotonic()
        cached = _REFUSAL_CACHE[0]
        if cached is None or now - _REFUSAL_CACHE[1] >= REFUSAL_BAL_TTL_S:
            ok, data = client.get_balance()
            cached = data if ok and isinstance(data, dict) else None
            if cached is not None:
                _REFUSAL_CACHE[0], _REFUSAL_CACHE[1] = cached, now
        if cached is not None:
            ctx["demo_balance_usd"] = cached.get("balance_usd")
            ctx["demo_portfolio_value_usd"] = cached.get("portfolio_value_usd")
            ctx["demo_balance_age_s"] = round(now - _REFUSAL_CACHE[1], 1)
        else:
            ctx["demo_balance_usd"] = None
    except Exception as e:  # noqa: BLE001
        ctx["demo_balance_usd"] = None
        ctx["demo_balance_error"] = str(e)[:120]
    try:
        stakes = [float(p.get("size_usd") or 0.0) for p in (open_positions or [])]
        ctx["open_exposure_usd"] = round(sum(stakes), 2)
        ctx["open_positions_n"] = len(stakes)
    except Exception:  # noqa: BLE001
        ctx["open_exposure_usd"] = None
    return ctx


@dataclass
class Decision:
    action: str                 # "SUBMIT" | "SKIP"
    mid_price: float            # YES-frame price handed to submit_order (== caller's when unchanged)
    reason: str
    meta: dict[str, Any] = field(default_factory=dict)


def decide(client: Any, ticker: str, direction: str, mid_price: float, position_id: str) -> Decision:
    """R2. Pure given the book read. Never raises: a failed read is a skip, not a fallback order."""
    demo = book_pricing_on()  # W157.2: OFF = the lines below behave exactly as before (production book, same reasons, same meta)
    ok, book = client.get_demo_market_book(ticker) if demo else client.get_market_book(ticker)
    if not ok:
        if demo:  # no production fallback: a demo order is never priced off production because the demo read failed
            return Decision("SKIP", mid_price, "demo_book_read_failed", {"book_source": "demo", "error": (book or {}).get("error")})
        return Decision("SKIP", mid_price, "book_read_failed")
    bid, ask = float(book.get("yes_bid", 0)), float(book.get("yes_ask", 0))
    if demo and (bid <= 0 or ask <= 0 or any(book.get(k) is not None and float(book[k]) <= 0 for k in ("yes_bid_size", "yes_ask_size"))):
        # an empty demo side (no price, or a reported resting size of 0) is "no order", counted under its own reason
        return Decision("SKIP", mid_price, "demo_book_empty", {"book_source": "demo", "yes_bid": bid, "yes_ask": ask,
                                                               "yes_bid_size": book.get("yes_bid_size"), "yes_ask_size": book.get("yes_ask_size")})
    if bid <= 0 or ask <= 0 or ask <= bid:
        return Decision("SKIP", mid_price, "one_sided_or_crossed_book", {"yes_bid": bid, "yes_ask": ask})
    book_mid = (bid + ask) / 2.0
    gap = abs(mid_price - book_mid)
    max_gap = _float_env(MAX_GAP_ENV, DEFAULT_MAX_MID_GAP)
    meta = {"yes_bid": bid, "yes_ask": ask, "model_mid": mid_price, "book_mid": book_mid, "gap": gap,
            "spread": round(ask - bid, 4), "yes_bid_size": book.get("yes_bid_size"), "yes_ask_size": book.get("yes_ask_size")}
    if demo:
        meta["book_source"] = "demo"  # only when ON, so OFF rows are byte-identical; submit_context carries it into book_at_submit
    if gap > max_gap:
        return Decision("SKIP", mid_price, "mid_gap_above_threshold", {**meta, "max_gap": max_gap})
    # submit_order buys YES at mid_price, or NO at 1 - mid_price. Our side's best bid:
    # YES -> yes_bid; NO -> 1 - yes_ask  (so the YES-frame value to pass is yes_ask).
    anchored = bid if direction.lower() == "yes" else ask
    return Decision("SUBMIT", anchored, "book_anchored_best_bid", meta)


def schedule_cancel(client: Any, order_id: str, position_id: str, ticker: str,
                    cancel_after_s: Optional[float] = None) -> Optional[threading.Timer]:
    """R1. Durable pending record first (so sweep_overdue can finish the job after a restart),
    then an in-process timer. The timer is a daemon: it never keeps a process alive."""
    n = _float_env(CANCEL_AFTER_ENV, DEFAULT_CANCEL_AFTER_S) if cancel_after_s is None else float(cancel_after_s)  # W135.3: None = unchanged
    append_log({"event": "cancel_scheduled", "order_id": order_id, "position_id": position_id,
                "ticker": ticker, "cancel_after_s": n, "due_ts": datetime.now(timezone.utc).timestamp() + n})
    t = threading.Timer(n, cancel_now, args=(client, order_id, position_id, ticker, "unfilled_after_N"))
    t.daemon = True
    t.start()
    return t


TERMINAL_ORDER_STATUSES = frozenset({"executed", "filled", "canceled", "cancelled", "expired"})
CANCEL_DONE_EVENTS = ("cancel_ok", "cancel_failed", "cancel_already_terminal")


def _already_terminal_status(client: Any, order_id: str, data: Any) -> Optional[str]:
    """GG-596: a cancel answered HTTP 404 on an order that is already filled/canceled/expired is not a
    failure. Only a 404 whose follow-up GET shows a terminal status qualifies; anything else (other
    error, GET failed, order still resting) stays a failure. Returns the terminal status or None."""
    if not (isinstance(data, dict) and str(data.get("error")) == "HTTP 404"):
        return None
    try:
        ok, od = client.get_order(order_id)
    except Exception:  # noqa: BLE001 - a failed GET leaves the cancel classified as failed
        return None
    if not ok or not isinstance(od, dict):
        return None
    status = str((od.get("order", od) or {}).get("status") or "").lower()
    return status if status in TERMINAL_ORDER_STATUSES else None


CANCEL_5XX_RETRIES_ENV = "DEMO_CANCEL_5XX_RETRIES"
CANCEL_5XX_BACKOFF_ENV = "DEMO_CANCEL_5XX_BACKOFF_S"
DEFAULT_CANCEL_5XX_RETRIES = 3
DEFAULT_CANCEL_5XX_BACKOFF_S = 1.0
SWEEP_MAX_TRANSIENT = 6  # venue-transient cancel failures per order after which the sweeper stops re-trying it
CANCEL_MAX_ATTEMPTS = 3  # GG-675: tries per order for a non-venue cancel failure before it is final
_TRANSIENT_EXC_NAMES = frozenset({"Timeout", "ReadTimeout", "ConnectTimeout", "ConnectionError", "ChunkedEncodingError"})


def is_venue_transient(data: Any) -> bool:
    """GG-841 / ADR-0072 addendum 2026-10-15: a failure that is the exchange's or the network's, not ours:
    HTTP 5xx, a request timeout/connection error, or the client's own 'transient error' exhaustion text.
    A 4xx, an auth failure, a host refusal or any code-side exception is NOT transient."""
    if not isinstance(data, dict):
        return False
    err = str(data.get("error") or "")
    if err.startswith("HTTP 5") and err[5:].strip()[:3].isdigit():
        return True
    return err in _TRANSIENT_EXC_NAMES or err.startswith("transient error")


def cancel_now(client: Any, order_id: str, position_id: str, ticker: str, reason: str, prior_failures: int = 0) -> bool:
    """Cancel one order. GG-841: an exchange 5xx / network blip is retried with exponential backoff
    (DEMO_CANCEL_5XX_RETRIES extra attempts); if it still fails, the cancel_failed row carries
    ``venue_transient: true`` so sweep_overdue keeps the order open and the report counts it apart.
    GG-675: any other failure is written as ``cancel_failed_retry`` (still pending, so the sweeper tries again)
    until CANCEL_MAX_ATTEMPTS, when it is written as the final ``cancel_failed``."""
    retries = int(_float_env(CANCEL_5XX_RETRIES_ENV, DEFAULT_CANCEL_5XX_RETRIES))
    backoff = _float_env(CANCEL_5XX_BACKOFF_ENV, DEFAULT_CANCEL_5XX_BACKOFF_S)
    attempt = 0
    while True:
        try:
            ok, data = client.cancel_order(order_id, market_ticker=ticker or None)
        except Exception as e:  # noqa: BLE001 - a cancel failure is logged, never raised into the order path
            ok, data = False, {"error": type(e).__name__, "detail": str(e)}
        if ok or attempt >= retries or not is_venue_transient(data):
            break
        attempt += 1
        append_log({"event": "cancel_retry_5xx", "order_id": order_id, "position_id": position_id,
                    "ticker": ticker, "reason": reason, "attempt": attempt, "response": data})
        time.sleep(backoff * (2 ** (attempt - 1)))
    if not ok:
        terminal = _already_terminal_status(client, order_id, data)
        if terminal:
            append_log({"event": "cancel_already_terminal", "order_id": order_id, "position_id": position_id,
                        "ticker": ticker, "reason": reason, "order_status": terminal, "response": data})
            return True
    row = {"event": "cancel_ok" if ok else "cancel_failed", "order_id": order_id,
           "position_id": position_id, "ticker": ticker, "reason": reason, "response": data}
    if not ok and is_venue_transient(data):
        row["venue_transient"] = True
    elif not ok:
        row["attempt"] = prior_failures + 1
        if prior_failures + 1 < CANCEL_MAX_ATTEMPTS:
            row["event"] = "cancel_failed_retry"
    if not ok:
        print(f"DEMO_FILL_CANCEL_FAILED event={row['event']} order_id={order_id} ticker={ticker} response={data}",
              file=sys.stderr, flush=True)
    append_log(row)
    return ok


def pending_cancels(p: Optional[Path] = None) -> dict[str, dict]:
    """Scheduled cancels with no final outcome. A cancel_failed with ``venue_transient`` is NOT final until
    SWEEP_MAX_TRANSIENT of them have accrued for the order (GG-841: it used to count as done and never retry)."""
    p = p or log_path()
    if not p.exists():
        return {}
    sched: dict[str, dict] = {}
    done: set[str] = set()
    transient: Counter = Counter()
    failed: Counter = Counter()  # GG-675: cancel_failed_retry rows per order
    # W131.2 / GG-2014: stream the log (the sweeper calls this every 10 s). W153.1 / GG-2060: hold only what is still pending.
    # The old loop kept the full cancel_scheduled record of EVERY order ever logged and filtered at the end (121 MB heap on a
    # 116 MB log of 88k orders). Now a record is dropped the moment its order is done, and a scheduled row for an order already
    # done is never kept; the result is the same set of records, since "done" wins whatever the row order. Lines without a
    # '"cancel_' substring cannot be a cancel event (json.dumps writes ``"event": "cancel_..."``), so they are not parsed.
    with p.open() as fh:
        for line in fh:
            if '"cancel_' not in line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            ev = r.get("event")
            oid = r.get("order_id")
            if ev == "cancel_scheduled":
                oid = r["order_id"]
                if oid not in done:
                    sched[oid] = r
            elif ev == "cancel_failed" and r.get("venue_transient"):
                transient[oid] += 1
                if transient[oid] >= SWEEP_MAX_TRANSIENT:
                    done.add(oid)
                    sched.pop(oid, None)
            elif ev == "cancel_failed_retry":
                failed[oid] += 1
            elif ev in CANCEL_DONE_EVENTS:
                done.add(oid)
                sched.pop(oid, None)
    for oid, k in failed.items():
        if oid in sched:
            sched[oid]["failures"] = k
    return sched


def sweep_overdue(client: Any, now_ts: Optional[float] = None) -> int:
    """Cancel scheduled orders whose due time passed with no final outcome (process restarted before the
    timer fired, or the last attempt hit an exchange 5xx -- GG-841). Returns count attempted."""
    now_ts = now_ts if now_ts is not None else datetime.now(timezone.utc).timestamp()
    n = 0
    for oid, r in pending_cancels().items():
        if r.get("due_ts", 0) <= now_ts:
            cancel_now(client, oid, r.get("position_id", ""), r.get("ticker", ""), "sweep_overdue",
                       prior_failures=r.get("failures", 0))
            n += 1
    return n
