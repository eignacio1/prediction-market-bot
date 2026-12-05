"""W145.3: NFL team WR archetype mix x opposing pass defence, as a candidate router split (H-DEPTH-PAM-WR-1).

D5(b) NFL / PAM consumer (layer 2). PREREG ``12_EXPLORATORY/nfl_pam_wr_splits/PREREG.md``. Reads the PAM NFL WR records (W75.1,
``qualitative_data/pam/nfl/records.jsonl``) and a small compact state file (``nfl_pam_wr_build.py`` writes it from nflverse depth charts and
player-week stats). It prices nothing, sizes nothing and never reads an outcome. Pure Python: importing this module adds no pandas to a router process.

Split ``nflwr_mix_x_pd@team``, leaf ``<offence>|<pass defence>`` for the team whose offence a market prices:
  offence   norec | vert_low | vert_mid | vert_high -- the team's depth-chart WR1-3 weighted by the PRIOR season's targets in their record;
            ``norec`` when fewer than MIN_REC of them have a record; else terciles of V = mix[WR-VERT] over the teams that have a mix on that date.
  pass def  pd_soft | pd_mid | pd_stout -- opposing defence's shrunk passing yards allowed per game (games strictly before the row date), terciles over 32 teams.
Point in time: a depth snapshot counts from its own ``dt`` (a later one raises ``PITViolation``), older than MAX_DEPTH_AGE_DAYS is unknown;
a record counts from its ``effective_from``; defence games are those played before the row date. ``unknown`` is a counted outcome, never a scored leaf.

Flag ``PM_NFL_PAM_WR_SPLITS`` (default OFF) gates everything in ``FilterSupply`` and the passing-yards row. A name absent from ``filter_splits.json`` is
looked up as ``untested``: logged, never split on, cannot change an arm (registered by the ``nflwr_`` prefix in ``filter_supply.candidate_leaves``).
"""
from __future__ import annotations

import bisect
import json
import math
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

FLAG = "PM_NFL_PAM_WR_SPLITS"
NAME = "nflwr_mix_x_pd@team"
PREFIX = "nflwr_"
UNKNOWN = "unknown"
CELLS = {"KXNFLTEAMTOTAL": (NAME,)}                      # series -> split names (team totals only; passing yards logs its own field)
ARCH = ("WR-VOL", "WR-MID", "WR-VERT", "WR-YAC")
OFF_LEAVES = ("vert_low", "vert_mid", "vert_high", "norec")
PD_LEAVES = ("pd_soft", "pd_mid", "pd_stout")
ALL_LEAVES = tuple(f"{o}|{p}" for o in OFF_LEAVES for p in PD_LEAVES)

MIN_REC = 2                 # of depth-chart WR1-3 with a record, else the team leaf is norec
N_SLOTS = 3
MAX_DEPTH_AGE_DAYS = 10.0   # depth charts are refreshed daily by nflverse; a missed week still passes
MIN_DEF_GAMES = 3
HALFLIFE, SHRINK_K = 6.0, 4.0   # the passyds_model constants (pinned equal in tests)
MIN_TEAMS = 24              # a tercile over fewer teams is malformed: unknown
STATE_SCHEMA = 1

REPO = Path(__file__).resolve().parents[3]
RECORDS_PATH = REPO / "qualitative_data" / "pam" / "nfl" / "records.jsonl"


class PITViolation(ValueError):
    """An input the bot did not hold at the row's time."""


def pam_wr_splits_on() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def state_dir() -> Path:
    return Path(os.environ.get("PAM_WR_STATE_DIR") or REPO / "exp_output" / "NFL" / "pam_wr_state")


def _ts(s) -> datetime:
    if isinstance(s, datetime):
        d = s
    else:
        t = str(s).strip()
        d = datetime.fromisoformat(t[:-1] + "+00:00" if t.endswith("Z") else t)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _quantile(xs: List[float], q: float) -> float:
    s = sorted(xs)
    i = q * (len(s) - 1)
    lo = int(math.floor(i))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def shrunk_mean(vals: List[float], prior: float) -> float:
    """Pure-Python twin of ``passyds_model._shrunk`` (vals oldest -> newest; newest weighted most). Pinned equal in tests."""
    n = len(vals)
    if n == 0:
        return prior
    w = [0.5 ** ((n - 1 - i) / HALFLIFE) for i in range(n)]
    sw = sum(w)
    m = sum(wi * v for wi, v in zip(w, vals)) / sw
    return (sw * m + SHRINK_K * prior) / (sw + SHRINK_K)


# ---------------------------------------------------------------- records ----------------------------------------------------------
class Records:
    """PAM WR records by player: ``{gsis: [(effective_from, targets, {archetype: weight}, record_id)]}`` sorted by effective_from."""

    def __init__(self, rows: List[dict]):
        self.by_player: Dict[str, list] = {}
        for r in rows:
            try:
                tg = float(r["extra"]["features"]["targets"])
                w = {a["id"]: float(a["weight"]) for a in r["archetypes"]}
                eff = date.fromisoformat(str(r["effective_from"])[:10])
                pid = str(r["player_id"])
            except (KeyError, TypeError, ValueError):
                continue
            if tg > 0 and w:
                self.by_player.setdefault(pid, []).append((eff, tg, w, str(r.get("record_id", ""))))
        for v in self.by_player.values():
            v.sort(key=lambda x: x[0])

    def as_of(self, gsis: str, day: date):
        """The latest record whose effective_from <= day (never a later season's), else None."""
        best = None
        for rec in self.by_player.get(str(gsis), ()):
            if rec[0] <= day:
                best = rec
        return best


def load_records(path: Optional[Path] = None) -> Records:
    rows = []
    try:
        with open(path or RECORDS_PATH, encoding="utf-8") as fh:  # ledger-read-ok: PAM record file, 247 lines, committed to git
            for ln in fh:
                if ln.strip():
                    rows.append(json.loads(ln))
    except (OSError, ValueError):
        pass
    return Records(rows)


# ---------------------------------------------------------------- state ------------------------------------------------------------
class WrState:
    """Compact state: ``depth[team] = [[first dt, [gsis rank1, rank2, rank3], last dt seen], ...]`` ascending (an identical lineup seen on later days extends the span), ``defence[team] = [[gameday, yards allowed], ...]``."""

    def __init__(self, doc: dict, records: Optional[Records] = None):
        self.built_utc = doc.get("built_utc")
        self.depth: Dict[str, Tuple[List[datetime], List[List[str]], List[datetime]]] = {}
        for t, snaps in (doc.get("depth") or {}).items():
            ss = sorted(((_ts(e[0]), list(e[1]), _ts(e[2]) if len(e) > 2 else _ts(e[0])) for e in snaps), key=lambda x: x[0])
            self.depth[t] = ([s[0] for s in ss], [s[1] for s in ss], [s[2] for s in ss])
        self.defence: Dict[str, List[Tuple[date, float]]] = {
            t: sorted((date.fromisoformat(str(d)[:10]), float(y)) for d, y in games) for t, games in (doc.get("defence") or {}).items()}
        self.records = records if records is not None else load_records()
        self._cache: dict = {}

    # -- depth chart, point in time
    def snapshot(self, team: str, ts) -> Optional[Tuple[datetime, List[str]]]:
        """Latest depth snapshot of ``team`` taken at or before ``ts`` and not older than MAX_DEPTH_AGE_DAYS; None when none qualifies."""
        t = _ts(ts)
        dts, lineups, lasts = self.depth.get(team, ([], [], []))
        i = bisect.bisect_right(dts, t)
        # age runs from the latest snapshot of this lineup that was already taken at ``t`` (a span's later days carry the same ids)
        if i == 0 or t - min(t, lasts[i - 1]) > timedelta(days=MAX_DEPTH_AGE_DAYS):
            return None
        if dts[i - 1] > t:   # unreachable by construction; the guard is the contract
            raise PITViolation(f"depth snapshot {dts[i - 1].isoformat()} is after the row at {t.isoformat()}")
        return dts[i - 1], lineups[i - 1]

    def mix(self, team: str, ts) -> Optional[dict]:
        """{'mix': {archetype: share}, 'n_rec': k, 'recs': [ids], 'dt': iso} for the team's WR1-3 as of ``ts``; None when no depth snapshot qualifies."""
        snap = self.snapshot(team, ts)
        if snap is None:
            return None
        dt, ids = snap
        day = _ts(ts).date()
        recs = [r for r in (self.records.as_of(g, day) for g in ids[:N_SLOTS]) if r is not None]
        out = {"n_rec": len(recs), "dt": dt.isoformat(), "recs": [r[3] for r in recs], "ids": ids[:N_SLOTS], "mix": None}
        if len(recs) >= MIN_REC:
            tot = sum(r[1] for r in recs)
            out["mix"] = {a: sum(r[1] * r[2].get(a, 0.0) for r in recs) / tot for a in ARCH}
        return out

    # -- pass defence, point in time
    def defence_dev(self, team: str, day: date, season_floor: date) -> Optional[float]:
        games = self.defence.get(team, [])
        vals = [y for d, y in games if season_floor <= d < day]
        if len(vals) < MIN_DEF_GAMES:
            return None
        pool = [y for g in self.defence.values() for d, y in g if season_floor <= d < day]
        prior = sum(pool) / len(pool)
        return shrunk_mean(vals, prior) - prior

    def _cuts(self, ts) -> dict:
        t = _ts(ts)
        day = t.date()
        sel = tuple(sorted((tm, (self.snapshot(tm, t) or (None,))[0]) for tm in self.depth))
        key = (day, sel)
        if self._cache.get("k") == key:
            return self._cache["v"]
        floor = date(day.year - 1, 3, 1) if day.month >= 3 else date(day.year - 2, 3, 1)   # current + previous season
        vs = [m["mix"]["WR-VERT"] for m in (self.mix(tm, t) for tm in self.depth) if m and m["mix"]]
        devs = {tm: self.defence_dev(tm, day, floor) for tm in self.defence}
        dv = [x for x in devs.values() if x is not None]
        v = {"floor": floor, "devs": devs,
             "vert": (_quantile(vs, 1 / 3), _quantile(vs, 2 / 3)) if len(vs) >= MIN_TEAMS // 2 else None,
             "pd": (_quantile(dv, 1 / 3), _quantile(dv, 2 / 3)) if len(dv) >= MIN_TEAMS else None}
        self._cache.clear()
        self._cache.update(k=key, v=v)
        return v

    def parts(self, team: str, opp: str, ts) -> dict:
        """The two components and their evidence for one team offence vs ``opp`` defence at ``ts`` (each may be 'unknown')."""
        c = self._cuts(ts)
        m = self.mix(team, ts)
        off = UNKNOWN
        if m is not None:
            if m["mix"] is None:
                off = "norec"
            elif c["vert"] is not None:
                lo, hi = c["vert"]
                v = m["mix"]["WR-VERT"]
                off = "vert_low" if v <= lo else "vert_high" if v >= hi else "vert_mid"
        dv = c["devs"].get(opp)
        pd = UNKNOWN
        if dv is not None and c["pd"] is not None:
            lo, hi = c["pd"]
            pd = "pd_stout" if dv <= lo else "pd_soft" if dv >= hi else "pd_mid"
        return {"off": off, "pd": pd, "mix": m, "opp_dev": dv}

    def leaf(self, team: str, opp: str, ts) -> str:
        p = self.parts(team, opp, ts)
        return UNKNOWN if UNKNOWN in (p["off"], p["pd"]) else f"{p['off']}|{p['pd']}"


def load_state(path: Optional[Path] = None, records: Optional[Records] = None) -> Optional[WrState]:
    """The compact state file, or None when it is missing, malformed or a different schema. Cached per (path, mtime). Never raises."""
    p = Path(path) if path else state_dir() / "state.json"
    try:
        key = (str(p), p.stat().st_mtime)
        hit = _LOADED.get(key)
        if hit is not None and records is None:
            return hit
        with open(p, encoding="utf-8") as fh:  # ledger-read-ok: compact state file (<1 MB), not a ledger
            doc = json.load(fh)
        if doc.get("schema") != STATE_SCHEMA:
            return None
        st = WrState(doc, records)
        if records is None:
            _LOADED.clear()
            _LOADED[key] = st
        return st
    except (OSError, ValueError, KeyError, TypeError):
        return None


_LOADED: dict = {}


# ---------------------------------------------------------------- row adapters -----------------------------------------------------
def wr_leaves(row: dict, state: Optional[WrState] = None) -> Optional[Dict[str, str]]:
    """{split name: leaf} for a team-total row, or None (not a team-total market / unparsed). With no state file the leaf is ``unknown``."""
    series = str(row.get("event_ticker") or row.get("market_ticker") or "").split("-", 1)[0]
    names = CELLS.get(series)
    if not names:
        return None
    from prediction_market_bot.pregame_shadow.nfl_forecaster import parse_market_ticker
    pm = parse_market_ticker(str(row.get("market_ticker") or ""))
    if pm is None or not pm.get("subject"):
        return None
    team = pm["subject"]
    opp = pm["home"] if team == pm["away"] else pm["away"]
    st = state if state is not None else load_state()
    leaf = UNKNOWN if st is None else st.leaf(team, opp, row["ts_utc"])
    return {n: leaf for n in names}


def passyds_field(factor_inputs: Optional[dict], now: datetime, state: Optional[WrState] = None) -> dict:
    """The logged ``pam_wr`` field of a KXNFLPASSYDS row: the QB's team offence leaf vs the opposing defence. Logged only; no model_p, sizing or arm reads it."""
    try:
        fi = factor_inputs or {}
        team, opp = fi.get("qb_team"), fi.get("opp")
        if not team or not opp:
            return {"status": "unknown", "reason": "no_qb_team"}
        st = state if state is not None else load_state()
        if st is None:
            return {"status": "unknown", "reason": "no_state"}
        p = st.parts(team, opp, now)
        m = p["mix"]
        leaf = UNKNOWN if UNKNOWN in (p["off"], p["pd"]) else f"{p['off']}|{p['pd']}"
        return {"status": "ok" if leaf != UNKNOWN else "unknown", "split": NAME, "leaf": leaf, "off": p["off"], "pd": p["pd"],
                "opp_dev": None if p["opp_dev"] is None else round(p["opp_dev"], 2), "n_rec": m["n_rec"] if m else None,
                "mix": {a: round(x, 3) for a, x in m["mix"].items()} if m and m["mix"] else None,
                "depth_dt": m["dt"] if m else None, "records": m["recs"] if m else None, "state_built_utc": st.built_utc}
    except Exception as e:  # noqa: BLE001 - a logged field never blocks a shadow row
        return {"status": "error", "reason": type(e).__name__ + ":" + str(e)[:80]}
