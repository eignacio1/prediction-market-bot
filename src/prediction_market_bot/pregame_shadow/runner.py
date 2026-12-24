"""Sport-agnostic pregame shadow runner (EXP-037 / D2a). EVALUATE-AND-LOG ONLY.

Lists open markets per cell's series (read-only), forecasts at as_of=now, reads the
list-endpoint book, writes ONE row per (market, evaluation) to that cell's ledger.
Nothing here imports or calls any order / position / sizing / paper-trader code
(enforced by tests/test_pregame_shadow_safety.py).
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Callable, Optional

from prediction_market_bot.pregame_shadow.reasons import NO_REASONS_NOTE
from prediction_market_bot.pregame_shadow.bands import band_for_horizon
from prediction_market_bot.pregame_shadow.fees import e_net, fee_kmult, fee_k007
from prediction_market_bot.pregame_shadow.ledger import CellLedger
from prediction_market_bot.decision_trees import props_move  # GG-2175
from prediction_market_bot.decision_trees.shadow_route import router_fields  # W110.3: logging only
from prediction_market_bot.decision_trees.filter_supply import default_supply  # W112.1: PIT filters for the router, logging only


def _f(x) -> Optional[float]:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def quote_fields(m: dict, now_utc: datetime) -> dict:
    """Additive row fields (W88.2): the exchange's own time for this book read, and its age at evaluation.

    Source is the HTTP Date header of the list response (``_quote_server_date``), not our clock; the age is
    ``now_utc`` minus that, so it includes clock skew and request latency. None when the header is absent.
    """
    ts = None
    try:
        ts = parsedate_to_datetime(m["_quote_server_date"]).astimezone(timezone.utc)
    except (KeyError, TypeError, ValueError):
        pass
    return {"quote_ts_utc": ts.isoformat() if ts else None,
            "quote_age_s": round((now_utc - ts).total_seconds(), 3) if ts else None,
            "quote_ts_source": "kalshi_response_date" if ts else None}


_SIZE_KEYS = {"yes_bid": ("yes_bid_size_fp", "yes_bid_size"), "yes_ask": ("yes_ask_size_fp", "yes_ask_size")}


def book_fields(m: dict) -> dict:
    """W105.2 / GG-1794: top-of-book size on both sides, read from the market dict the runner already fetched
    (no new API call). None when the response carries no size, so an absent depth is visible, never a zero.
    YES bid size is the queue a YES buyer joins; YES ask size is the queue a NO buyer joins (NO bid = 1 - YES ask)."""
    out: dict = {}
    for name, keys in _SIZE_KEYS.items():
        val = None
        for k in keys:
            v = _f(m.get(k))
            if v is not None:
                val = v
                break
        out[f"book_{name}_size"] = val
    return out


def run_once(*, forecaster, cells: list[tuple[str, str]],
             list_markets: Callable[[str], tuple[bool, list[dict]]],
             kickoff_for: Callable[[str], Optional[tuple[datetime, str]]],
             ledger_dir: Path, run_id: str, now_utc: datetime, code_sha: str,
             raw_filter: Optional[Callable[[dict], bool]] = None,
             only_bands: Optional[set] = None, ledger_extra: Optional[dict] = None,
             kickoff_miss_reason: Optional[Callable[[str], str]] = None,
             on_row: Optional[Callable[[dict], None]] = None,
             row_extra_for: Optional[Callable[[str], dict]] = None,
             props_for: Optional[Callable[[dict], Optional[dict]]] = None,  # W121.2: NBA prop split leaves for a row (candidate only)
             filter_supply=None) -> dict:
    """cells = [(MarketType name, series_ticker)]. Returns {'written': {...}, 'skipped': {...}}."""
    written: Counter = Counter()
    skipped: Counter = Counter()
    ledgers: dict[tuple[str, str], CellLedger] = {}
    for mt_name, series in cells:
        ok, raw = list_markets(series)
        if not ok:
            skipped[f"{mt_name}:list_failed"] += 1
            continue
        for m in raw:
            tkr = m.get("ticker", "")
            ev = m.get("event_ticker", "")
            if raw_filter is not None and not raw_filter(m):
                skipped[f"{mt_name}:raw_filter"] += 1
                continue
            ko = kickoff_for(ev)
            if ko is None:
                why = kickoff_miss_reason(ev) if kickoff_miss_reason else "no_kickoff"
                skipped[f"{mt_name}:{why}"] += 1
                continue
            start, src = ko
            hours = (start - now_utc).total_seconds() / 3600.0
            band = band_for_horizon(hours)
            if band is None:
                skipped[f"{mt_name}:outside_band_windows"] += 1
                continue
            if only_bands is not None and band not in only_bands:
                skipped[f"{mt_name}:band_not_requested"] += 1
                continue
            bid, ask = _f(m.get("yes_bid_dollars")), _f(m.get("yes_ask_dollars"))
            if bid is None or ask is None or bid <= 0 or ask <= 0 or ask < bid or ask >= 1:
                skipped[f"{mt_name}:no_book"] += 1
                continue
            fc = forecaster.forecast(tkr, now_utc)
            if fc is None:
                skipped[f"{mt_name}:no_forecast"] += 1
                continue
            ey, en = e_net(fc.p_yes, bid, ask, fee_k007)
            row = {
                "run_id": run_id, "ts_utc": now_utc.isoformat(), "sport": fc.sport,
                "market_type": mt_name, "band": band, "horizon_hours_to_start": round(hours, 4),
                "event_ticker": ev, "market_ticker": tkr, "p_yes": fc.p_yes, "yes_bid": bid,
                "yes_ask": ask, "mid": (bid + ask) / 2.0, "half_spread": (ask - bid) / 2.0,
                "fee_k007": fee_k007((bid + ask) / 2.0), "fee_kmult": fee_kmult((bid + ask) / 2.0),
                "e_net_yes_k007": ey, "e_net_no_k007": en, "model_id": fc.model_id,
                "model_sha256": fc.model_sha256, "feature_row_sha256": fc.feature_row_sha256,
                "start_time_utc": start.isoformat(), "start_time_source": src, "code_sha": code_sha,
            }
            _sup = filter_supply or default_supply()
            flt, flt_note = _sup.for_row(row)  # W112.1: known before this row's ts_utc
            _depth = getattr(_sup, "depth_for_row", lambda r: None)(row)  # W119.2: NBA depth leaves + pinned archive SHA (None for other sports)
            led = ledgers.setdefault((mt_name, band), CellLedger(ledger_dir, fc.sport, mt_name, band, ledger_extra))
            # W98.3 (GG-1580): the top-3 factor contributions, logging only; an arm that cannot give them says so.
            why = ({"reasons": list(fc.reasons)} if getattr(fc, "reasons", None)
                   else {"reasons": None, "reasons_note": NO_REASONS_NOTE})
            _props = props_for(row) if props_for is not None else None
            rf = router_fields(row, series, filters=flt, filters_note=flt_note, depth=_depth, props=_props,
                               **({"props_prev_mid": props_move.prev_mid(row, led.path.parent)} if props_for is not None else {}))
            if led.append(row, {**quote_fields(m, now_utc), **book_fields(m), **why, **(row_extra_for(tkr) if row_extra_for else {}), **rf}):
                written[f"{mt_name}:{band}"] += 1
                if on_row is not None:  # post-persist observer; gets a copy, cannot alter the row
                    try:
                        on_row({**row, **book_fields(m), **rf})  # W112.3: the router decision rides along for the arm path
                    except Exception:  # noqa: BLE001 - observer failure never affects the shadow run
                        pass
            else:
                skipped[f"{mt_name}:duplicate"] += 1
    return {"written": dict(written), "skipped": dict(skipped)}
