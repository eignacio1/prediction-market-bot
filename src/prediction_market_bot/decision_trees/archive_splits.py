"""W136.1: archive-derived candidate splits for the NBA router (Muse defense dashboard), behind ``PM_ARCHIVE_SPLITS`` (default OFF).

Same adapter pattern as ``pam_splits.py``: ``FilterSupply._with_archive`` adds NEW filter keys only, never raises, never changes an
existing filter. A leaf here is a *candidate*: ``leaf_map.FilterSplits`` logs it ``untested`` until a pre-registered look scores it
(``12_EXPLORATORY/archive_intake/PREREG.md``), and an untested leaf cannot change an arm.

Data: ``qualitative_data/archive_vendor/nba/defense_dashboard_<season>.jsonl`` (pinned archive SHA, MANIFEST.json). Every row is
upstream ``verification: REPORTED`` (the bot has not recomputed it), so these splits stay shadow / candidate.

Point in time, all three required: a game on day D sees a season's rows only if ``asof < D`` and ``source_date <= D``, and only the
MOST RECENT completed season that qualifies. Early-season games before the scrape date therefore get ``unknown`` rather than a
silent peek (the file was scraped 2026-10-28/29, after the 2026-27 opener).

Player tier = DIFF% (defended FG% minus shooters' normal FG%, points; negative = good defense) shrunk toward 0 by defended-shot
volume: ``diff * n / (n + K)``, ``n = gp * dfga`` in that category, ``K = 300``, minimum 15 games. Tier cuts are frozen terciles of
that statistic over the vendored 2025-26 table (constants below; a test recomputes them). Lineup tier = minutes-weighted mean of
the shrunk diffs, requires >= 60% of minutes covered, cut at the same constants.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import unicodedata
from pathlib import Path
from typing import Iterable, Mapping, Optional

FLAG = "PM_ARCHIVE_SPLITS"
UNKNOWN = "unknown"
K_SHOTS = 300.0
MIN_GP = 15
MIN_COVERAGE = 0.6
# Frozen 2025-26 terciles of the shrunk DIFF% (computed once from the vendored table; recomputed by tests/test_archive_splits.py).
CUTS = {"overall": (-0.465, 1.203), "lt6": (-0.21, 1.392)}
TOUGH, MID, SOFT = "tough", "mid", "soft"
FILTER_CATS = {"arch_def_overall": "overall", "arch_def_rim": "lt6"}

ARCHIVE_CELLS = {"NBA": {
    "KXNBASPREAD": ("{f}@side",), "KXNBAGAME": ("{f}@side",),
    "KXNBATOTAL": ("{f}@total",), "KXNBATEAMTOTAL": ("{f}@total",),
    "KXNBAPTS": ("{f}@player",), "KXNBAREB": ("{f}@player",), "KXNBAAST": ("{f}@player",),
}}


def enabled() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def norm_name(s) -> str:
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def _day(ts) -> dt.date:
    if isinstance(ts, dt.datetime):
        return ts.date()
    if isinstance(ts, dt.date):
        return ts
    return dt.date.fromisoformat(str(ts).strip()[:10])


def shrunk(row: Mapping) -> Optional[float]:
    """Shrunk DIFF% of one (player, category) row, or None when it is too thin or incomplete."""
    try:
        gp, dfga, diff = row.get("gp"), row.get("dfga"), row.get("diff_pct")
        if gp is None or dfga is None or diff is None or gp < MIN_GP:
            return None
        n = float(gp) * float(dfga)
        return float(diff) * n / (n + K_SHOTS)
    except (TypeError, ValueError):
        return None


def tier(value: Optional[float], cat: str) -> str:
    if value is None:
        return UNKNOWN
    lo, hi = CUTS[cat]
    return TOUGH if value < lo else (SOFT if value > hi else MID)


class ArchiveSplits:
    """Point-in-time index over vendored defense-dashboard rows (any number of seasons)."""

    def __init__(self, rows: Iterable[Mapping]):
        # asof -> source_date -> name -> {cat: row}. W142.2 (GG-2048): the snapshot used to be keyed (asof, source_date) as one unit, but the
        # vendored 2025-26 file carries its `overall` rows at source_date 10-28 and every other category at 10-29: two "snapshots", the later
        # one without `overall`, so every arch_def_overall leaf read unknown. The PREREG rule is per ROW (asof < D and source_date <= D).
        self._by: dict = {}
        for r in rows:
            self._by.setdefault(r["asof"], {}).setdefault(r["source_date"], {}).setdefault(norm_name(r["player"]), {})[r["cat"]] = r
        self._cache: dict = {}

    def table_as_of(self, as_of) -> Optional[dict]:
        """name -> {cat: row} from the most recent season with asof < D that has any row with source_date <= D (that season's rows
        with source_date <= D only), else None. No peeking at a later scrape, and no falling back to an older season once a newer qualifies."""
        d = _day(as_of)
        for asof in sorted((a for a in self._by if dt.date.fromisoformat(a) < d), reverse=True):
            cut = max((sd for sd in self._by[asof] if dt.date.fromisoformat(sd) <= d), default=None)
            if cut is None:
                continue
            if (asof, cut) not in self._cache:
                tbl: dict = {}
                for sd in sorted(self._by[asof]):
                    if sd <= cut:
                        for name, cats in self._by[asof][sd].items():
                            tbl.setdefault(name, {}).update(cats)
                self._cache[(asof, cut)] = tbl
            return self._cache[(asof, cut)]
        return None

    def lineup_value(self, lineup, cat: str, as_of) -> Optional[float]:
        """Minutes-weighted mean shrunk DIFF% of ``lineup`` ((name, minutes) pairs or bare names), or None below coverage."""
        tbl = self.table_as_of(as_of)
        if tbl is None or not lineup:
            return None
        tot = got = acc = 0.0
        for item in lineup:
            name, mins = (item if isinstance(item, (tuple, list)) else (item, 1.0))
            mins = float(mins or 0)
            tot += mins
            row = tbl.get(norm_name(name), {}).get(cat)
            v = shrunk(row) if row else None
            if v is not None:
                got += mins
                acc += v * mins
        return acc / got if tot > 0 and got / tot >= MIN_COVERAGE and got > 0 else None

    def lineup_leaf(self, lineup, cat: str, as_of) -> str:
        return tier(self.lineup_value(lineup, cat, as_of), cat)

    def candidates(self, sport: str, series: Optional[str], as_of, inputs: Optional[Mapping] = None) -> dict:
        """{filter_name: leaf} for one row's cell. {} when the cell is not registered. Never raises.
        inputs: {"home": [...], "away": [...]} for game cells; {"opp": [...]} (defenders the player faces) for player cells."""
        try:
            pats = ARCHIVE_CELLS.get(str(sport).upper(), {}).get(str(series or ""), ())
            if not pats:
                return {}
            inp = inputs or {}
            out = {}
            for f, cat in FILTER_CATS.items():
                for p in pats:
                    name = p.format(f=f)
                    if name.endswith("@side"):
                        h = self.lineup_value(inp.get("home"), cat, as_of)
                        a = self.lineup_value(inp.get("away"), cat, as_of)
                        out[name] = f"{tier(h, cat)}>{tier(a, cat)}"   # home defense tier > away defense tier
                    elif name.endswith("@total"):
                        both = list(inp.get("home") or ()) + list(inp.get("away") or ())
                        out[name] = self.lineup_leaf(both, cat, as_of)
                    elif name.endswith("@player"):
                        out[name] = self.lineup_leaf(inp.get("opp"), cat, as_of)
            return out
        except Exception:  # noqa: BLE001 - an archive leaf never blocks a shadow row
            return {}


def load_vendor(root: Optional[str] = None) -> Optional[ArchiveSplits]:
    """ArchiveSplits over qualitative_data/archive_vendor/nba/defense_dashboard_*.jsonl, or None when absent / manifest-less."""
    base = Path(root) if root else Path(__file__).resolve().parents[3] / "qualitative_data" / "archive_vendor"
    files = sorted((base / "nba").glob("defense_dashboard_*.jsonl"))
    if not files or not (base / "MANIFEST.json").exists():
        return None
    rows = []
    for p in files:
        with p.open() as fh:   # streamed (ledger-read guard)
            rows.extend(json.loads(line) for line in fh if line.strip())
    return ArchiveSplits(rows)
