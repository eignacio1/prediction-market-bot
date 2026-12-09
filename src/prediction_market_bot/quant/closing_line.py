"""W147.3 (GG-2058, PROOF): an ARCHIVE closing line for the earned leaf, as a separate, descriptive measure.

Why. PREREG_DECAY_WATCH_W146_1.md s.2 (frozen) defines the close as the ticker's LAST SHADOW ROW. Every leaf row is its ticker's last
shadow row (116 of 116, box read 2026-12-05T17:25Z), so that CLV is "not measurable". The price archive (scripts/archive_market_prices.py,
one row per market per run, every ~20 min on NFL windows) keeps polling after the shadow runner stops, so it may hold a later mid.

What this is. CLV_archive = (the side's last archive mid strictly after the row and strictly before kickoff) minus the price paid
(clv_ask) or the side's mid at entry (clv_mid). A labelled measure BESIDE the pre-registered one; the pre-registered one stays
"not measurable" and this never replaces it. Descriptive only: H-MEAS-1 licensed closing-line value as a P&L stand-in in 1 of 50 cells,
so CLV here is never a verdict, an alarm, or a reason to size. It places nothing.

Pure pieces plus one streaming reader. The reader keeps ONE (ts, mid) per leaf ticker and never holds an archive day in memory; a .gz
day is read as a stream (io_jsonl.open_jsonl) and never decompressed to disk.

Limits, printed with every result: the archive's cadence (so the close is up to a poll before kickoff, not kickoff); the archive holds
only OPEN markets (a market that closed to trading before kickoff has no later row); the archive has no game start (kickoff comes from
the shadow row); gz days older than the retention window are read as they are, a missing day is counted, never filled.
"""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot import io_jsonl
from prediction_market_bot.quant import earned_leaf as el
from prediction_market_bot.quant import retro_route as rr
from prediction_market_bot.timeparse import parse_ts

LOW_COVERAGE = 0.50          # stated before the first run: below this share of rows with a usable archive close, CLV is NOT reported
FRESH_MINUTES = (30, 60)     # sensitivity cuts: the close was polled within this many minutes of kickoff
KICKOFF_AGREE_MIN = 10.0     # row.start_time_utc vs row.ts + horizon_hours_to_start: reported when they differ by more than this
ARCHIVE_PATTERN = "prices_????-??-??.jsonl"

_TICKER_RE = re.compile(r'"ticker"\s*:\s*"([^"]+)"')   # not "event_ticker" / "series_ticker": the quote before `ticker` is required
_DAY_RE = re.compile(r"prices_(\d{4}-\d{2}-\d{2})\.jsonl")


# ------------------------------------------------------------------ the archive line
def ticker_of(line: str) -> Optional[str]:
    m = _TICKER_RE.search(line)
    return m.group(1) if m else None


def quote_mid(rec: dict) -> Optional[float]:
    """The YES mid of an UNCROSSED TWO-SIDED quote (0 < bid < ask < 1), the rule retro_route.dedupe applies to shadow rows; else None."""
    try:
        b, a = float(rec["yes_bid"]), float(rec["yes_ask"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (0.0 < b < a < 1.0):
        return None
    return (b + a) / 2.0


def archive_days(directory, first_day: str, last_day: str) -> Tuple[List[str], List[str]]:
    """(plain names of archive days between the two ISO dates inclusive, calendar days in that span with no file). Plain or .gz."""
    have: Dict[str, str] = {}
    for p in io_jsonl.jsonl_files(directory, ARCHIVE_PATTERN):
        m = _DAY_RE.search(Path(p).name)
        if m and first_day <= m.group(1) <= last_day:
            have[m.group(1)] = p
    d0, d1 = datetime.strptime(first_day, "%Y-%m-%d"), datetime.strptime(last_day, "%Y-%m-%d")
    span = [(d0.toordinal() + i) for i in range(max((d1 - d0).days + 1, 0))]
    missing = [datetime.fromordinal(o).strftime("%Y-%m-%d") for o in span if datetime.fromordinal(o).strftime("%Y-%m-%d") not in have]
    return [have[k] for k in sorted(have)], missing


def scan_closes(paths: Iterable[str], starts: Dict[str, str], stats: Optional[dict] = None) -> Dict[str, Tuple[str, float]]:
    """ticker -> (run_ts, YES mid) of the LAST archive quote with run_ts strictly before that ticker's kickoff (ISO UTC strings compare as
    time). Streams line by line; a ticker-set prefilter means only matching lines are parsed; one pair is kept per ticker."""
    import json
    stats = stats if stats is not None else {}
    needles = sorted({t.split("-")[0] for t in starts})
    last: Dict[str, Tuple[str, float]] = {}
    for p in paths:
        n_lines = n_hit = 0
        with io_jsonl.open_jsonl(p) as fh:
            for line in fh:
                n_lines += 1
                if not any(nd in line for nd in needles):
                    continue
                tk = ticker_of(line)
                if tk is None or tk not in starts:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    stats["bad_json"] = stats.get("bad_json", 0) + 1
                    continue
                n_hit += 1
                ts = rec.get("run_ts")
                m = quote_mid(rec)
                if not isinstance(ts, str) or m is None:
                    stats["unusable_quote"] = stats.get("unusable_quote", 0) + 1
                    continue
                if ts >= starts[tk]:
                    continue                                   # at or after kickoff: not a pre-game close
                if tk not in last or ts > last[tk][0]:
                    last[tk] = (ts, m)
        stats.setdefault("files", []).append({"day": _DAY_RE.search(Path(p).name).group(1), "lines": n_lines, "leaf_ticker_lines": n_hit})
    return last


# ------------------------------------------------------------------ per-row CLV and coverage
def _minutes(later: str, earlier: str) -> float:
    return (parse_ts(later) - parse_ts(earlier)).total_seconds() / 60.0


def kickoff_agreement(r: dict) -> Optional[float]:
    """Minutes between row.start_time_utc and row.ts + horizon_hours_to_start (None when the row has no horizon)."""
    h = r.get("horizon_hours_to_start")
    try:
        h = float(h)
    except (TypeError, ValueError):
        return None
    implied = parse_ts(r["ts_utc"]).timestamp() + h * 3600.0
    return (parse_ts(r["start_time_utc"]).timestamp() - implied) / 60.0


def clv_archive_rows(leaf: List[dict], closes: Dict[str, Tuple[str, float]]) -> Tuple[List[dict], dict]:
    """Per leaf row with an archive mid strictly after the row and before kickoff: closing side mid minus the taker price paid (clv_ask)
    and minus the side's mid at entry (clv_mid), plus how stale the close is (minutes before kickoff) and how long after the row it was
    polled. -> (scored rows, coverage). A row with no such mid scores nothing and is counted."""
    out: List[dict] = []
    no_ticker = no_later = 0
    for r in leaf:
        c = closes.get(r["market_ticker"])
        if c is None:
            no_ticker += 1
            continue
        if c[0] <= r["ts_utc"]:
            no_later += 1
            continue
        yes = el.ride_side(r) == "YES"
        close_side = c[1] if yes else 1.0 - c[1]
        enter_mid = float(r["mid"]) if yes else 1.0 - float(r["mid"])
        out.append({"game": rr.game_id(r), "ticker": r["market_ticker"], "clv_ask": close_side - el.entry_price(r), "clv_mid": close_side - enter_mid,
                    "min_before_kickoff": _minutes(r["start_time_utc"], c[0]), "min_after_row": _minutes(c[0], r["ts_utc"])})
    n = len(leaf)
    cov = {"rows": n, "rows_with_archive_close": len(out), "share": round(len(out) / n, 3) if n else None,
           "rows_ticker_not_in_archive_window": no_ticker, "rows_no_archive_mid_after_row": no_later,
           "tickers": len({r["market_ticker"] for r in leaf}), "tickers_with_close": len({o["ticker"] for o in out}),
           "min_before_kickoff": {"p25": el.pct([o["min_before_kickoff"] for o in out], .25), "median": el.pct([o["min_before_kickoff"] for o in out], .5),
                                  "p90": el.pct([o["min_before_kickoff"] for o in out], .9)},
           "min_after_row": {"median": el.pct([o["min_after_row"] for o in out], .5)}}
    for m in FRESH_MINUTES:
        k = sum(1 for o in out if o["min_before_kickoff"] <= m)
        cov["rows_close_within_%dmin_of_kickoff" % m] = k
    return out, cov


def is_low(cov: dict) -> bool:
    return cov.get("share") is None or cov["share"] < LOW_COVERAGE


def summarize(items: List[dict], games: Optional[set] = None, fresh: Optional[float] = None) -> dict:
    """el.clv_summary (90% game-clustered bootstrap, the look's seed) for ask and mid over the items in `games` (None = all) whose close
    was polled within `fresh` minutes of kickoff (None = any)."""
    sel = [i for i in items if (games is None or i["game"] in games) and (fresh is None or i["min_before_kickoff"] <= fresh)]
    return {"ask": el.clv_summary(sel, "clv_ask"), "mid": el.clv_summary(sel, "clv_mid")}


def measure(leaf: List[dict], closes: Dict[str, Tuple[str, float]]) -> dict:
    """The whole labelled measure for the leaf rows. When coverage is LOW (< LOW_COVERAGE) no CLV is reported: it would be a few rows."""
    items, cov = clv_archive_rows(leaf, closes)
    base, post = el.split_baseline(leaf)
    base_games = {rr.game_id(r) for r in base}
    post_games = {rr.game_id(r) for r in post}
    out = {"measure": "CLV_archive (descriptive; never a verdict, alarm or sizing input; H-MEAS-1 licensed CLV as a P&L stand-in in 1 of 50 cells)",
           "definition": "side's last ARCHIVE mid strictly after the row and strictly before kickoff, minus the taker price paid (ask) or the side's mid at entry (mid)",
           "coverage": cov, "low_coverage_threshold": LOW_COVERAGE}
    if is_low(cov):
        out["status"] = "LOW COVERAGE: below %.0f%% of rows have an archive close; CLV not reported" % (LOW_COVERAGE * 100)
        return out
    out["status"] = "reported"
    out["all"] = summarize(items)
    out["baseline_games"] = summarize(items, base_games)
    out["post_look_games"] = summarize(items, post_games)
    out["sensitivity_close_within_minutes_of_kickoff"] = {str(m): summarize(items, None, m) for m in FRESH_MINUTES}
    return out


def preregistered_beside(leaf: List[dict], shadow_closing: Dict[str, Tuple[str, float]]) -> dict:
    """The frozen PREREG s.2 measure, recomputed beside the new one so both print: close = the ticker's last SHADOW row."""
    items, none = el.clv_rows(shadow_closing, leaf)
    return {"definition": "PREREG_DECAY_WATCH_W146_1 s.2 (frozen): close = the ticker's last shadow row", "rows_scored": len(items),
            "leaf_rows_without_later_row": none,
            "reading": "not measurable (GG-2058)" if not items else "measurable on %d rows" % len(items)}


# ------------------------------------------------------------------ W154.4: every family x arm, rows BEFORE the leaf-map freeze (additive)
# Everything below is new in W154.4 (B-198(b), PROOF P3). Nothing above is changed: scripts/closing_line_read.py's output is byte-identical
# (tests/test_w154_4_clv_family.py pins it against a golden taken from the unmodified code).
#
# Why the opposite population. closing_line_read keeps FORWARD rows (start_time_utc >= leaf_map_forward.FREEZE) for one leaf. COMMON_RULES_W154
# rule 3 forbids a forward row of LEAF-MAP-FWD, LEAF-MAP-V2-FWD and the other listed tests in any score before their looks, so the family
# reader keeps rows that START BEFORE the freeze and nothing else: the v1 map's own fit and held-out corpus (W110.5), already published.
# Each row is labelled in-sample (its game is in the earliest 70% the v1 map was fit on) or held-out (the later 30%), by the same
# retro_route.split_games rule, so a reader of the result never mistakes a fitted leaf's CLV for an out-of-sample one.
FAMILY_ARMS = ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD", "MOMENTUM_OPEN")
IN_SAMPLE, HELD_OUT = "in_sample", "held_out"


def start_time(r: dict):
    """The row's start_time_utc as an aware datetime, or None when it is missing or unparseable."""
    try:
        return parse_ts(r["start_time_utc"])
    except (KeyError, TypeError, ValueError):
        return None


def is_pre_freeze(r: dict) -> bool:
    """True when the row's game STARTS before leaf_map_forward.FREEZE. The exact inverse of is_forward for a parseable start; a row with no
    parseable start is in NEITHER set (is_forward says False, this says False): it is counted by the caller and kept out of every score."""
    from prediction_market_bot.quant import leaf_map_forward as lmf
    t = start_time(r)
    return t is not None and t < lmf.FREEZE


def arm_side(r: dict, arm: str) -> Optional[str]:
    """'YES' | 'NO' | None: the side `arm` buys on row `r` (None = the arm takes no position). Mirrors retro_route.arm_nets (RIDE, FADE,
    MODEL_FADE, MOMENTUM) and retro_route.extra_nets (POT_OF_GOLD, MOMENTUM_OPEN) exactly; a test pins side_net(r, arm_side) to those nets.
    `r` carries `move` / `move_open` the way retro_route.add_moves annotates them."""
    if arm in ("RIDE", "FADE"):
        fs = rr.fav_side(r)
        return fs if arm == "RIDE" else ("NO" if fs == "YES" else "YES")
    if arm == "MODEL_FADE":
        p = r.get("p_yes")
        if p is None:
            return None
        ey, en = rr.side_net({**r, "y": float(p)}, "YES"), rr.side_net({**r, "y": float(p)}, "NO")
        return ("YES" if ey >= en else "NO") if max(ey, en) > 0 else None
    if arm in ("MOMENTUM", "MOMENTUM_OPEN"):
        m = r.get("move" if arm == "MOMENTUM" else "move_open")
        return ("YES" if m > 0 else "NO") if (m is not None and abs(m) >= rr.FLAT_BAND) else None
    if arm == "POT_OF_GOLD":
        from prediction_market_bot.quant.longshot_bias import BUY_LONGSHOT, route_side
        s = route_side(BUY_LONGSHOT, float(r["mid"]))
        return s.upper() if s else None
    raise ValueError("unknown arm %r" % (arm,))


def side_entry(r: dict, side: str) -> Tuple[float, float]:
    """(taker price paid, the side's mid at entry) for buying `side`: YES at the ask, NO at 1 - the YES bid."""
    if side == "YES":
        return float(r["yes_ask"]), float(r["mid"])
    return 1.0 - float(r["yes_bid"]), 1.0 - float(r["mid"])


def side_clv(r: dict, side: str, close_yes_mid: float) -> Tuple[float, float]:
    """(clv_ask, clv_mid) of buying `side` on row `r` against the archive close (a YES mid): the side's close minus the price paid, and minus
    the side's entry mid. The same two numbers clv_archive_rows gives the earned leaf."""
    paid, enter_mid = side_entry(r, side)
    close_side = close_yes_mid if side == "YES" else 1.0 - close_yes_mid
    return close_side - paid, close_side - enter_mid


def label_games(first_start: Dict[str, str], frac: float = 0.7) -> Tuple[set, set, Optional[str]]:
    """(fit games, held-out games, start of the LAST fit game) from {game: its earliest start_time_utc string}. retro_route.split_games on
    a dict: order by (first start, game), the earliest `frac` are the fit window."""
    order = sorted(first_start, key=lambda g: (first_start[g], g))
    cut = int(len(order) * frac)
    fit = set(order[:cut])
    return fit, set(order[cut:]), (first_start[order[cut - 1]] if cut else None)
