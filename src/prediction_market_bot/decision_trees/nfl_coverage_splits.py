"""W144.1: NFL defensive coverage / pressure tendency x offensive protection, as-of the weekly Sharp capture, as candidate router splits.

D1 (matchup class) / D5(b) NFL (seat N20 / N21). Reads ONLY the bot's own weekly captures (``scripts/source_capture_nfl.py``:
``exp_output/SOURCE_CAPTURE/<card>/<UTCstamp>.json``). It prices nothing, sizes nothing and never reads an outcome.

Point in time: a row at ``ts_utc`` sees, per card, the LATEST snapshot whose ``fetched_at`` (the moment the bot held it: ``known_utc``)
is <= ``ts_utc``. A snapshot dated after the row raises ``PITViolation`` (``use_snapshot``); none known, or the newest older than
``MAX_AGE_DAYS``, makes the leaf ``unknown`` (a counted outcome, never scored). The page's own ``as_of`` is never used for PIT: it is
the site's edit time, not when we held it.

Values are season-to-date rates for 32 teams. Each is turned into a league z-score within the same snapshot, then shrunk toward 0 by
``w = g / (g + K)``: g = games played (estimated from the capture date), K from the split-half reliability at six games in
``NFL_ENGINE/INDEX_ENTRY_COVERAGE_PRESSURE.md`` section 2 (man share 0.79, 5+ rusher 0.64, pressure 0.31): K = 6 (1 - r) / r.

Splits (9 leaves; PREREG ``12_EXPLORATORY/nfl_coverage_splits/PREREG.md``; terciles from the SAME snapshot's league distribution):
  nflcov_pressure@total  leaf press_low|press_mid|press_high  game pressure environment = mean over the two offences of
                         (shrunk z of the opposing defence's Pressure Rate + shrunk z of the offence's Pressure Rate Allowed)
  nflcov_pressure@side   leaf home_edge|even|away_edge        home offence's expected pressure minus away offence's (negative = home edge)
  nflcov_man@total       leaf man_low|man_mid|man_high         mean shrunk z of the two defences' Man Rate (low = zone-heavy)

What this is NOT: the QB's EPA response against man / zone / pressure needs a play-level source for 2026 (participation, GAP-1). The
Sharp cards carry the defence tendency and the offence's pressure ALLOWED only; the coverage leaf is therefore defence-only and the
pressure leaf uses protection as the offence-side response. Stated in the PREREG, not hidden.

Flag ``PM_NFL_COVERAGE_SPLITS`` (default OFF) gates the whole thing in ``FilterSupply``. A name absent from ``filter_splits.json`` is
looked up as ``untested``: logged, never split on, cannot change an arm (registered here like ``pam_splits.PAM_CELLS``).
"""
from __future__ import annotations

import glob
import json
import math
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

FLAG = "PM_NFL_COVERAGE_SPLITS"
UNKNOWN = "unknown"
PREFIX = "nflcov_"

CARD_COVERAGE, CARD_DLINE, CARD_OLINE = "sharp-coverage-schemes", "sharp-defensive-line-stats", "sharp-offensive-line-stats"
COL_MAN, COL_DPRESS, COL_OPRESS = "Man Rate", "Pressure Rate", "Pressure Rate Allowed"

MAX_AGE_DAYS = 9.0                                  # weekly capture (Tue 21:41Z): a game Sun-Mon is <= 7 d after it; one missed week still passes
SEASON_START = datetime(2026, 9, 10, tzinfo=timezone.utc)   # kickoff week; games played g = weeks since, clipped. An estimate (byes ignored).
G_MIN, G_MAX = 1, 18
RELIABILITY_6G = {"man": 0.79, "pressure": 0.31}    # INDEX_ENTRY_COVERAGE_PRESSURE.md section 2 (man share, pressure rate)
K_SHRINK = {k: 6.0 * (1.0 - r) / r for k, r in RELIABILITY_6G.items()}
MIN_TEAMS = 28                                      # a snapshot with fewer teams parsed is malformed: unknown

# series -> filters it receives (NFL game markets only; props and every other sport get nothing)
CELLS: Dict[str, Tuple[str, ...]] = {
    "KXNFLTOTAL": ("nflcov_pressure@total", "nflcov_man@total"),
    "KXNFLTEAMTOTAL": ("nflcov_pressure@total", "nflcov_man@total"),
    "KXNFLSPREAD": ("nflcov_pressure@side",),
    "KXNFLGAME": ("nflcov_pressure@side",),
}
ALL_LEAVES = {
    "nflcov_pressure@total": ("press_low", "press_mid", "press_high"),
    "nflcov_pressure@side": ("home_edge", "even", "away_edge"),
    "nflcov_man@total": ("man_low", "man_mid", "man_high"),
}

TEAM_CODE = {   # Sharp team name -> nflverse / Kalshi-parsed code (same table as c1_signal_ingestion.nfl_apisports.TEAM_CODE)
    "Arizona Cardinals": "ARI", "Atlanta Falcons": "ATL", "Baltimore Ravens": "BAL", "Buffalo Bills": "BUF",
    "Carolina Panthers": "CAR", "Chicago Bears": "CHI", "Cincinnati Bengals": "CIN", "Cleveland Browns": "CLE",
    "Dallas Cowboys": "DAL", "Denver Broncos": "DEN", "Detroit Lions": "DET", "Green Bay Packers": "GB",
    "Houston Texans": "HOU", "Indianapolis Colts": "IND", "Jacksonville Jaguars": "JAX", "Kansas City Chiefs": "KC",
    "Las Vegas Raiders": "LV", "Los Angeles Chargers": "LAC", "Los Angeles Rams": "LA", "Miami Dolphins": "MIA",
    "Minnesota Vikings": "MIN", "New England Patriots": "NE", "New Orleans Saints": "NO", "New York Giants": "NYG",
    "New York Jets": "NYJ", "Philadelphia Eagles": "PHI", "Pittsburgh Steelers": "PIT", "San Francisco 49ers": "SF",
    "Seattle Seahawks": "SEA", "Tampa Bay Buccaneers": "TB", "Tennessee Titans": "TEN", "Washington Commanders": "WAS",
}


class PITViolation(ValueError):
    """A capture the bot did not yet hold at the row's timestamp."""


def coverage_splits_on() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def _ts(s) -> datetime:
    if isinstance(s, datetime):
        d = s
    else:
        t = str(s).strip()
        d = datetime.fromisoformat(t[:-1] + "+00:00" if t.endswith("Z") else t)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def store_dir() -> str:
    return os.environ.get("SOURCE_CAPTURE_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "exp_output", "SOURCE_CAPTURE")


class Snapshot:
    """One parsed capture: ``known_utc`` (fetched_at) and ``{team code: {column: value}}``. Compact: 32 teams x <= 6 floats."""
    __slots__ = ("card", "known_utc", "teams")

    def __init__(self, card: str, known_utc: datetime, teams: Dict[str, Dict[str, float]]):
        self.card, self.known_utc, self.teams = card, known_utc, teams


def parse_snapshot(card: str, doc: dict) -> Optional[Snapshot]:
    try:
        known = _ts(doc["fetched_at"])
        teams = {}
        for r in doc["rows"]:
            code = TEAM_CODE.get(r["team"])
            if code is not None:
                teams[code] = {k: float(v) for k, v in r["values"].items() if isinstance(v, (int, float)) and math.isfinite(v)}
        return Snapshot(card, known, teams) if len(teams) >= MIN_TEAMS else None
    except (KeyError, TypeError, ValueError):
        return None


_CACHE: dict = {}


def load_store(path: Optional[str] = None) -> Dict[str, List[Snapshot]]:
    """{card: [Snapshot sorted by known_utc]} for the three cards this module reads. Cached per (dir, newest file mtime); never raises."""
    d = path or store_dir()
    files = {c: sorted(glob.glob(os.path.join(d, c, "*.json"))) for c in (CARD_COVERAGE, CARD_DLINE, CARD_OLINE)}
    key = (os.path.abspath(d), max([os.path.getmtime(p) for fs in files.values() for p in fs] or [0]))
    if _CACHE.get("key") == key:
        return _CACHE["v"]
    out: Dict[str, List[Snapshot]] = {}
    for card, fs in files.items():
        snaps = []
        for p in fs:
            try:
                with open(p, encoding="utf-8") as fh:  # ledger-read-ok: 6-8 KB capture JSON, not a ledger
                    s = parse_snapshot(card, json.load(fh))
            except (OSError, ValueError):
                s = None
            if s is not None:
                snaps.append(s)
        out[card] = sorted(snaps, key=lambda s: s.known_utc)
    _CACHE.clear()
    _CACHE.update(key=key, v=out)
    return out


def use_snapshot(snap: Snapshot, row_ts) -> Snapshot:
    """The PIT guard: a snapshot held after the row is never used."""
    if snap.known_utc > _ts(row_ts):
        raise PITViolation(f"{snap.card} capture known {snap.known_utc.isoformat()} is after the row at {_ts(row_ts).isoformat()}")
    return snap


def snapshot_as_of(snaps: List[Snapshot], row_ts) -> Optional[Snapshot]:
    """Latest snapshot known at the row's time and not older than MAX_AGE_DAYS; None otherwise."""
    t = _ts(row_ts)
    best = None
    for s in snaps:
        if s.known_utc <= t:
            best = s
    if best is None or t - best.known_utc > timedelta(days=MAX_AGE_DAYS):
        return None
    return use_snapshot(best, row_ts)


def games_played(known_utc: datetime) -> int:
    return max(G_MIN, min(G_MAX, int((known_utc - SEASON_START).days // 7)))


def _zshrunk(teams: Dict[str, Dict[str, float]], col: str, kind: str, g: int) -> Optional[Dict[str, float]]:
    vals = {t: v[col] for t, v in teams.items() if col in v}
    if len(vals) < MIN_TEAMS:
        return None
    m = sum(vals.values()) / len(vals)
    sd = math.sqrt(sum((x - m) ** 2 for x in vals.values()) / len(vals))
    if sd <= 0:
        return None
    w = g / (g + K_SHRINK[kind])
    return {t: w * (x - m) / sd for t, x in vals.items()}


def _quantile(xs: List[float], q: float) -> float:
    s = sorted(xs)
    i = q * (len(s) - 1)
    lo = int(math.floor(i))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


class AsOfState:
    """The shrunk z tables and the tercile cuts for one (coverage, dline, oline) snapshot triple. Built once per triple."""

    def __init__(self, cov: Optional[Snapshot], dl: Optional[Snapshot], ol: Optional[Snapshot]):
        self.man = self.dp = self.op = None
        self.cut_press: Optional[Tuple[float, float]] = None
        self.cut_side: Optional[float] = None
        self.cut_man: Optional[Tuple[float, float]] = None
        if cov is not None:
            self.man = _zshrunk(cov.teams, COL_MAN, "man", games_played(cov.known_utc))
        if dl is not None and ol is not None:
            g = games_played(max(dl.known_utc, ol.known_utc))
            self.dp = _zshrunk(dl.teams, COL_DPRESS, "pressure", g)
            self.op = _zshrunk(ol.teams, COL_OPRESS, "pressure", g)
            if self.dp is None or self.op is None:
                self.dp = self.op = None
        if self.man:
            ts = sorted(self.man)
            env = [(self.man[a] + self.man[b]) / 2.0 for i, a in enumerate(ts) for b in ts[i + 1:]]
            self.cut_man = (_quantile(env, 1 / 3), _quantile(env, 2 / 3))
        if self.dp and self.op:
            ts = sorted(set(self.dp) & set(self.op))
            self._ts = ts
            env = [(self.e(a, b) + self.e(b, a)) / 2.0 for i, a in enumerate(ts) for b in ts[i + 1:]]
            self.cut_press = (_quantile(env, 1 / 3), _quantile(env, 2 / 3))
            d = [round(self.e(a, b) - self.e(b, a), 9) for a in ts for b in ts if a != b]   # antisymmetric by construction; rounded so a tie at the cut is exact
            self.cut_side = _quantile(d, 2 / 3)

    def e(self, off: str, deff: str) -> float:
        """Expected pressure deviation on ``off``'s quarterback facing ``deff``: defence pressure z + offence protection-allowed z."""
        return self.dp[deff] + self.op[off]

    def leaves(self, home: str, away: str) -> Dict[str, str]:
        out = {k: UNKNOWN for k in ALL_LEAVES}
        if self.man and home in self.man and away in self.man and self.cut_man:
            v, (lo, hi) = (self.man[home] + self.man[away]) / 2.0, self.cut_man
            out["nflcov_man@total"] = "man_low" if v <= lo else "man_high" if v >= hi else "man_mid"
        if self.dp and self.op and all(t in self.dp and t in self.op for t in (home, away)) and self.cut_press:
            eh, ea = self.e(home, away), self.e(away, home)      # pressure on the home / away offence
            v, (lo, hi) = (eh + ea) / 2.0, self.cut_press
            out["nflcov_pressure@total"] = "press_low" if v <= lo else "press_high" if v >= hi else "press_mid"
            d = round(eh - ea, 9)
            out["nflcov_pressure@side"] = "home_edge" if d <= -self.cut_side else "away_edge" if d >= self.cut_side else "even"
        return out


_STATE: dict = {}


def state_for(row_ts, store: Optional[Dict[str, List[Snapshot]]] = None) -> AsOfState:
    st = store if store is not None else load_store()
    cov, dl, ol = (snapshot_as_of(st.get(c, []), row_ts) for c in (CARD_COVERAGE, CARD_DLINE, CARD_OLINE))
    key = tuple(id(s) if s is not None else None for s in (cov, dl, ol))
    hit = _STATE.get("k") == key and _STATE.get("store_id") == id(st)
    if not hit:
        _STATE.clear()
        _STATE.update(k=key, store_id=id(st), v=AsOfState(cov, dl, ol))
    return _STATE["v"]


def coverage_leaves(row: dict, store: Optional[Dict[str, List[Snapshot]]] = None) -> Optional[Dict[str, str]]:
    """{filter name: leaf} registered for this row's series, or None (not an NFL game market / ticker not parsed).
    Raises PITViolation only if a snapshot the bot did not yet hold were selected (it is not, by construction)."""
    series = str(row.get("event_ticker") or row.get("market_ticker") or "").split("-", 1)[0]
    names = CELLS.get(series)
    if not names:
        return None
    from prediction_market_bot.pregame_shadow.nfl_forecaster import parse_event_ticker
    ev = parse_event_ticker(str(row.get("event_ticker") or str(row.get("market_ticker", "")).rsplit("-", 1)[0]))
    if ev is None:
        return None
    _, _, away, home = ev
    allv = state_for(row["ts_utc"], store).leaves(home, away)
    return {n: allv[n] for n in names}
