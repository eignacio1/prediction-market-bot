"""W135.2: PAM point-in-time archetypes as candidate splits for the router's filter supply (D5(b) PAM applied, D6 layer 3).

One standard adapter for any sport whose PAM records follow ``pam/schema.py``. It turns a record set into leaves of the shape the
filter supply already carries (``{filter_name: leaf}``). It prices nothing, sizes nothing and never reads an outcome.

Point in time: a game on date D sees, per player, only the record with ``effective_from <= D < effective_until`` AND
``recorded_at <= D`` (what was known that day). A player with no such record is ``unknown`` and is never guessed.

Candidates (all UNTESTED until forward 2026-27 rows are judged; see 12_EXPLORATORY/pam_splits/PREREG.md). Until a scored,
kept entry exists in filter_splits.json for a (series, filter, leaf), ``FilterSplits.lookup`` returns it as ``untested`` and the
router logs it without changing the arm. A split that does not earn its leaf is routed, not deleted.

  pam_lineup_mix@side    leaf "<home family>><away family>": dominant archetype family of each lineup (minutes-weighted mix)
  pam_lineup_mix@total   leaf "<family>": dominant family of both lineups pooled
  pam_player_x_opp@player leaf "<player family>|<opposing lineup family>"   (props)
  pam_goalie_danger@total leaf "<STRONG|NEUTRAL|WEAK>|<mix_low|mix_mid|mix_high>" (NHL, H-DEPTH-PAM-8; 12_EXPLORATORY/pam_nhl/PREREG.md)

Roster / minutes inputs come from an injected provider (``inputs(row) -> {"home": [...], "away": [...], "player": id,
"opp": [...]}``, each list of ids or (id, minutes) pairs). With no provider every leaf is ``unknown``: reported coverage, not a
guess. Flag ``PM_PAM_SPLITS`` (default OFF) gates the whole thing in ``FilterSupply``; with it off nothing here is called.
"""
from __future__ import annotations

import bisect
import datetime as dt
import os
from typing import Callable, Iterable, Mapping, Optional, Sequence, Tuple

FLAG = "PM_PAM_SPLITS"
UNKNOWN, MIXED = "unknown", "mixed"
MIN_TOP = 0.40        # a lone player whose top archetype weight is below this is "mixed", not assigned
MIN_SHARE = 0.30      # a lineup whose leading family holds less than this share is "mixed"
MIN_COVERED = 3       # classified players needed before a lineup leaf exists (else unknown)

# NBA taxonomy (qualitative_data/pam/nba/taxonomy.json) folded into four role families so a cell has <= 16 leaves.
# PRF-10 and PRF-13 are unbuilt in the PIT store; they are listed so the map is complete when they land.
NBA_FAMILIES = {
    "PRF-1": "creator", "PRF-2": "creator", "PRF-3": "creator",
    "PRF-4": "wing", "PRF-5": "wing", "PRF-11": "wing", "PRF-13": "wing", "PRF-14": "wing",
    "PRF-6": "big", "PRF-7": "big", "PRF-8": "big", "PRF-9": "big", "PRF-12": "big",
    "PRF-10": "role", "PRF-15": "role",
}

# Which (series -> filters) a cell receives. Registered here, not in filter_splits.json: that file holds SCORED entries
# (fit/test games, held-out net) and nothing is scored before the first forward row; a lookup miss is already "untested".
PAM_CELLS: Mapping[str, Mapping[str, Tuple[str, ...]]] = {
    "NBA": {
        "KXNBASPREAD": ("pam_lineup_mix@side",), "KXNBAGAME": ("pam_lineup_mix@side",),
        "KXNBATOTAL": ("pam_lineup_mix@total",), "KXNBATEAMTOTAL": ("pam_lineup_mix@total",),
        "KXNBAPTS": ("pam_player_x_opp@player",), "KXNBAREB": ("pam_player_x_opp@player",),
        "KXNBAAST": ("pam_player_x_opp@player",),
    },
    # W137.3: the ONE NHL split H-DEPTH-PAM-8 pre-registered (NHL_GAME_TOTAL = KXNHLTOTAL). Nothing else is registered for NHL.
    "NHL": {"KXNHLTOTAL": ("pam_goalie_danger@total",)},
}

# H-DEPTH-PAM-8 (PREREG sections 1 and 7). Goalie primary archetype -> STOP / LEAK; every other id is NEUTRAL.
NHL_GOALIE_STOP = frozenset({"PIT-NHL-G-HD", "PIT-NHL-G-CTRL"})
NHL_GOALIE_LEAK = frozenset({"PIT-NHL-G-LEAK"})
# Shot-danger terciles frozen in the PREREG commit (12_EXPLORATORY/pam_nhl/danger_cuts.json, 2025-26 only): LOW <= lo, HIGH >= hi.
NHL_DANGER_CUTS = (0.4946, 0.5110)
FAMILIES_BY_SPORT: Mapping[str, Mapping[str, str]] = {"NBA": NBA_FAMILIES}


def enabled() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def _day(ts) -> dt.date:
    if isinstance(ts, dt.datetime):
        return ts.date()
    if isinstance(ts, dt.date):
        return ts
    s = str(ts).strip()
    return dt.date.fromisoformat(s[:10])


class PamSplits:
    """Point-in-time archetype index over ``PamRecord`` objects of ONE sport."""

    def __init__(self, records: Iterable, families: Optional[Mapping[str, str]] = None):
        self.families = dict(families) if families else None   # None = identity (leaf is the archetype id)
        by: dict = {}
        for r in records:
            by.setdefault(str(r.player_id), []).append(r)
        self._idx = {p: ([r.effective_from for r in rs], rs)
                     for p, rs in ((p, sorted(v, key=lambda r: (r.effective_from, r.recorded_at))) for p, v in by.items())}

    # ---- point-in-time read -------------------------------------------------------------------------------
    def record_as_of(self, player_id, as_of):
        d = _day(as_of)
        froms, rs = self._idx.get(str(player_id), ([], []))
        for i in range(bisect.bisect_right(froms, d) - 1, -1, -1):   # newest effective_from first
            r = rs[i]
            if r.recorded_at <= d and (r.effective_until is None or d < r.effective_until):
                return r
        return None

    def _fam(self, archetype_id: str) -> str:
        return self.families.get(archetype_id, archetype_id) if self.families else archetype_id

    def family_vector(self, player_id, as_of) -> Optional[dict]:
        r = self.record_as_of(player_id, as_of)
        if r is None:
            return None
        v: dict = {}
        for a in r.archetypes:
            v[self._fam(a.id)] = v.get(self._fam(a.id), 0.0) + float(a.weight)
        return v

    # ---- leaves --------------------------------------------------------------------------------------------
    def player_leaf(self, player_id, as_of) -> str:
        v = self.family_vector(player_id, as_of) if player_id is not None else None
        if not v:
            return UNKNOWN
        top, w = max(sorted(v.items()), key=lambda kv: kv[1])
        return top if w >= MIN_TOP else MIXED

    def lineup_mix(self, players: Optional[Sequence], as_of) -> Tuple[dict, int]:
        """(family -> minutes-weighted share summing to 1, classified player count). ``players`` holds ids or (id, minutes)."""
        acc: dict = {}
        tot, n = 0.0, 0
        for p in players or ():
            pid, m = (p if isinstance(p, (tuple, list)) else (p, 1.0))
            v = self.family_vector(pid, as_of)
            if not v or not (m and m > 0):
                continue
            n += 1
            tot += m
            for k, w in v.items():
                acc[k] = acc.get(k, 0.0) + m * w
        return ({k: w / tot for k, w in acc.items()} if tot > 0 else {}), n

    def lineup_leaf(self, players: Optional[Sequence], as_of) -> str:
        mix, n = self.lineup_mix(players, as_of)
        if n < MIN_COVERED or not mix:
            return UNKNOWN
        top, share = max(sorted(mix.items()), key=lambda kv: kv[1])
        return top if share >= MIN_SHARE else MIXED

    # ---- NHL: goalie-pair class x game shot-danger tercile (H-DEPTH-PAM-8) --------------------------------
    def goalie_class(self, player_id, as_of) -> str:
        """STOP / LEAK / NEUTRAL from the goalie's PRIMARY archetype (highest weight, ties by id) at ``as_of``; unknown with no record."""
        r = self.record_as_of(player_id, as_of) if player_id is not None else None
        if r is None or not r.archetypes:
            return UNKNOWN
        top = max(sorted(r.archetypes, key=lambda a: a.id), key=lambda a: float(a.weight)).id
        return "STOP" if top in NHL_GOALIE_STOP else "LEAK" if top in NHL_GOALIE_LEAK else "NEUTRAL"

    def goalie_danger_leaf(self, goalies: Optional[Sequence], danger_mix, as_of) -> str:
        """``<STRONG|NEUTRAL|WEAK>|mix_<low|mid|high>``. ``goalies`` = the two CONFIRMED starters' NHL ids (the provider passes None
        for an unconfirmed or unmatched starter); a missing / unrecorded goalie or a missing mix is ``unknown``: a reported count,
        never a leaf (PREREG section 1)."""
        try:
            gs = list(goalies or ())
            if len(gs) != 2 or danger_mix is None:
                return UNKNOWN
            cls = [self.goalie_class(g, as_of) for g in gs]
            if UNKNOWN in cls:
                return UNKNOWN
            score = sum(c == "STOP" for c in cls) - sum(c == "LEAK" for c in cls)
            pair = "STRONG" if score >= 1 else "WEAK" if score <= -1 else "NEUTRAL"
            lo, hi = NHL_DANGER_CUTS
            m = float(danger_mix)
            return f"{pair}|{'mix_low' if m <= lo else 'mix_high' if m >= hi else 'mix_mid'}"
        except Exception:  # noqa: BLE001 - a PAM leaf never blocks a shadow row
            return UNKNOWN

    # ---- the candidate splits -----------------------------------------------------------------------------
    def candidates(self, sport: str, series: Optional[str], as_of, inputs: Optional[Mapping] = None) -> dict:
        """{filter_name: leaf} for one row's cell. {} when the cell is not registered for PAM splits. Never raises."""
        try:
            names = PAM_CELLS.get(str(sport).upper(), {}).get(str(series or ""), ())
            if not names:
                return {}
            inp = inputs or {}
            out = {}
            for name in names:
                if name == "pam_lineup_mix@side":
                    out[name] = f"{self.lineup_leaf(inp.get('home'), as_of)}>{self.lineup_leaf(inp.get('away'), as_of)}"
                elif name == "pam_lineup_mix@total":
                    out[name] = self.lineup_leaf(list(inp.get("home") or ()) + list(inp.get("away") or ()), as_of)
                elif name == "pam_player_x_opp@player":
                    out[name] = f"{self.player_leaf(inp.get('player'), as_of)}|{self.lineup_leaf(inp.get('opp'), as_of)}"
                elif name == "pam_goalie_danger@total":
                    out[name] = self.goalie_danger_leaf(inp.get("goalies"), inp.get("danger_mix"), as_of)
            return out
        except Exception:  # noqa: BLE001 - a PAM leaf never blocks a shadow row
            return {}


def load_pit(sport: str, root: Optional[str] = None) -> Optional[PamSplits]:
    """PamSplits over qualitative_data/pam_pit/<sport>/records.jsonl, or None if the file is absent (NBA's is box-side only)."""
    from pathlib import Path
    from prediction_market_bot.pam.schema import PamRecord
    import json

    base = Path(root) if root else Path(__file__).resolve().parents[3] / "qualitative_data" / "pam_pit"
    p = base / sport.lower() / "records.jsonl"
    if not p.exists():
        return None
    with p.open() as fh:   # streamed, not read whole (ledger-read guard)
        recs = [PamRecord.from_dict(json.loads(line)) for line in fh if line.strip()]
    return PamSplits(recs, FAMILIES_BY_SPORT.get(sport.upper()))


_PIT_CACHE: dict = {}


def load_pit_cached(sport: str, root: Optional[str] = None) -> Optional[PamSplits]:
    """``load_pit`` memoised per (file, mtime, size): the records are re-read only when the file changes, not on every shadow row (W138.2)."""
    from pathlib import Path

    base = Path(root) if root else Path(__file__).resolve().parents[3] / "qualitative_data" / "pam_pit"
    p = base / sport.lower() / "records.jsonl"
    try:
        st = p.stat()
    except OSError:
        return None
    key = (str(p), st.st_mtime, st.st_size)
    if _PIT_CACHE.get("key") != key:
        _PIT_CACHE.clear()
        _PIT_CACHE.update(key=key, v=load_pit(sport, root))
    return _PIT_CACHE["v"]
