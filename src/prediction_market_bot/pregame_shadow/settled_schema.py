"""One settled-row schema for NFL / NHL / MLB / NBA shadow cells (W59.2 Part C, GG-499).

Raw ledgers and settle outputs are never rewritten. Every reader normalises at read time through `normalize`,
which returns a NEW dict: all original keys kept, plus the canonical ones below.

  y          float 0/0.5/1   from `y` (NFL, MLB) or `outcome` (NHL)
  game_key   str             from `game_key` (NFL, MLB), else the row's or the joined ledger row's `event_ticker` (NHL)
  p_clim     float | absent  passed through where the sport has one; NEVER invented (MLB and NHL have none; NBA settle writes one)

A row with no resolvable y (or, for scoring, game_key) is unsettled/void and normalises to None.
"""
from __future__ import annotations

from typing import Any


SETTLE_SOURCES = ("finals", "kalshi_result")


def settle_source_of(row: dict, sport: str = "") -> str:
    """W146.5: where a settled row's y came from. A row written before the field existed has no stamp: NHL always settled
    from Kalshi's result, every other sport from a final score."""
    s = row.get("settle_source")
    if s:
        return s
    return "kalshi_result" if sport.upper() == "NHL" else "finals"


def settled_row_violations(row: dict, sport: str = "") -> list[str]:
    """W146.5 invariants for one settled row (alarm-only; returns reasons, empty = clean). NBA rows must carry p_clim and a
    dated game_key; any stamped settle_source must be a known one; y must be 0 / 0.5 / 1."""
    bad: list[str] = []
    y = settled_y(row)
    if y is None or y not in (0.0, 0.5, 1.0):
        bad.append(f"bad_y={y}")
    if row.get("settle_source") and row["settle_source"] not in SETTLE_SOURCES:
        bad.append(f"unknown_settle_source={row['settle_source']}")
    if sport.upper() == "NBA":
        if row.get("p_clim") is None:
            bad.append("missing_p_clim")
        if not row.get("game_key"):
            bad.append("missing_game_key")
    return bad


def settled_y(row: dict) -> float | None:
    """Outcome of a settled row under either historical field name, or None if unsettled."""
    v = row.get("y")
    if v is None:
        v = row.get("outcome")
    return None if v is None else float(v)


def normalize(row: dict, ledger_row: dict | None = None) -> dict | None:
    y = settled_y(row)
    if y is None:
        return None
    base = {**(ledger_row or {}), **row}                 # settled fields win over the joined ledger row
    gk = row.get("game_key") or base.get("event_ticker")
    if not gk:
        return None
    out: dict[str, Any] = {**base, "y": y, "game_key": gk}
    return out


def counts_toward_judged_n(row: dict) -> bool:
    """False for preseason / smoke-test rows (EXP-038 sec. 4): excluded_from_judged_n=true or season_phase=preseason.
    They may be banked and counted for the descriptive report, never scored and never counted toward judged n."""
    return not (row.get("excluded_from_judged_n") or row.get("season_phase") == "preseason")


def is_settled(row: dict) -> bool:
    return settled_y(row) is not None
