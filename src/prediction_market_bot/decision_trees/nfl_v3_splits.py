"""W148.3: NFL engine v3's weather and matchup INPUTS (and its priced shift) as pre-registered, logged-only candidate splits on the NFL router row.

D1 (weather, matchup) / D5(b) NFL (seats N22, N23). PREREG ``12_EXPLORATORY/nfl_v3_splits/PREREG.md`` (H-DEPTH-NFL-V3-1). Flag ``PM_NFL_V3_SPLITS``
(default OFF, ``logging_switches.WAVE148_KEYS``, memory-gated by the window). With the flag off nothing here runs and the router row is byte-identical.

Where the inputs come from. v3 runs at T1 only (``nfl_v3_challenger.run_stage``), AFTER the frozen run's rows are written, into its own ledger. Each
priced game's recorded inputs (forecast weather, the two offences' matchup crosses, book staleness) and each market's combined shift
(``p_yes - p_yes_v3_neutral``: weather and matchup zeroed together, so only the COMBINED effect is a price) are written to a tiny carry file
``<v3 ledger dir>/_carry.json`` by ``write_carry`` (flag on only). A router row at ``ts_utc`` reads the latest entry whose own timestamp is <= ``ts_utc``
(point in time), with its AGE stamped; older than ``MAX_AGE_H`` it is ``unknown`` (a counted outcome, never scored). A game with no v3 entry yet
(the first T1 run of that game) is ``unknown:no_carry``. If the memory gate turns ``PM_NFL_ENGINE_V3`` off, nothing is written, the carry goes
stale and every row says so: there are no inputs to connect.

What this is NOT: a split the tree uses. The field is NOT put in ``filters`` (so ``filters_n`` / ``filters_fired`` / ``split_*`` are untouched) and
it cannot change an arm; it enters the tree only through a later, separately logged promotion under the kept rule, after its judged n.
The weather leaf is N22's own ``weather_leaf`` on the same Open-Meteo forecast (same a-priori thresholds): the PREREG says so.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

FLAG = "PM_NFL_V3_SPLITS"
FIELD = "nfl_v3"
CARRY_FILE = "_carry.json"
UNKNOWN = "unknown"
PREREG_ID = "H-DEPTH-NFL-V3-1"

MAX_AGE_H = 72.0              # a v3 entry older than this at the row is unknown (T1 is 12-48 h out; a carried value must still be the pre-game read)
MAX_WEEKS_MISSING = 1         # matchup book more than one completed week behind the game's week: matchup leaves unknown
SHIFT_FLAT = 0.01             # one Kalshi tick on the YES probability
KEEP_ENTRIES = 3              # per game / per market in the carry file
PRUNE_DAYS = 21.0

# cut points: terciles of the HISTORICAL matchup book (seasons 2024-25, point in time, 544 games); no logged v3 row used.
# Source and run: 12_EXPLORATORY/nfl_v3_splits/cuts.py -> cuts.json (a test pins these to that file).
PASS_SUM_LO, PASS_SUM_HI = -0.03399, 0.05025       # home xp + away xp (pass EPA per play, excess over league)
SIDE_DIFF_CUT = 0.07084                            # (home xp + xr) - (away xp + xr); symmetric tercile

# series -> filters it receives (NFL game markets only)
CELLS: Dict[str, tuple] = {
    "KXNFLTOTAL": ("nflv3_wx@total", "nflv3_xpass@total", "nflv3_shift@total"),
    "KXNFLTEAMTOTAL": ("nflv3_wx@total", "nflv3_xpass@total", "nflv3_shift@total"),
    "KXNFLSPREAD": ("nflv3_xside@side", "nflv3_shift@side"),
    "KXNFLGAME": ("nflv3_xside@side", "nflv3_shift@side"),
}
ALL_LEAVES = {
    "nflv3_wx@total": ("indoor", "calm", "windy", "cold", "wet"),
    "nflv3_xpass@total": ("xpass_low", "xpass_mid", "xpass_high"),
    "nflv3_xside@side": ("home_edge", "even", "away_edge"),
    "nflv3_shift@total": ("v3_down", "v3_flat", "v3_up"),
    "nflv3_shift@side": ("v3_down", "v3_flat", "v3_up"),
}


def v3_splits_on() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


# ------------------------------------------------------------------ leaves (pure, on the recorded inputs)
def wx_leaf(w: Optional[dict]) -> str:
    """N22's ``weather_leaf`` on the weather block v3 recorded. ``unknown`` when v3 did not use a forecast for the game."""
    if not w or not w.get("used"):
        return UNKNOWN
    from prediction_market_bot.nfl_engine.filters import weather_leaf
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    ctx = WeatherContext("forecast", w.get("roof"), w.get("temp_f"), w.get("wind_mph"), w.get("precip_mm"), w.get("lead_h"))
    return weather_leaf(ctx, 0.0)         # the row's own timestamp is the point-in-time bound (W113.2), as in v3 itself


def _cross(m: Optional[dict], side: str) -> Optional[tuple]:
    c = (m or {}).get(side)
    try:
        return float(c["xp"]), float(c["xr"]), float(c["xk"])
    except (TypeError, KeyError, ValueError):
        return None


def _matchup_ok(m: Optional[dict]) -> bool:
    return bool(m) and _cross(m, "home_off") is not None and _cross(m, "away_off") is not None \
        and int(m.get("weeks_missing", 99)) <= MAX_WEEKS_MISSING


def xpass_leaf(m: Optional[dict]) -> str:
    if not _matchup_ok(m):
        return UNKNOWN
    s = _cross(m, "home_off")[0] + _cross(m, "away_off")[0]
    return "xpass_low" if s <= PASS_SUM_LO else "xpass_high" if s >= PASS_SUM_HI else "xpass_mid"


def xside_leaf(m: Optional[dict]) -> str:
    if not _matchup_ok(m):
        return UNKNOWN
    h, a = _cross(m, "home_off"), _cross(m, "away_off")
    d = round((h[0] + h[1]) - (a[0] + a[1]), 9)
    return "home_edge" if d >= SIDE_DIFF_CUT else "away_edge" if d <= -SIDE_DIFF_CUT else "even"


def shift_leaf(shift: Optional[float]) -> str:
    if shift is None:
        return UNKNOWN
    return "v3_up" if shift >= SHIFT_FLAT else "v3_down" if shift <= -SHIFT_FLAT else "v3_flat"


# ------------------------------------------------------------------ the carry file
def _ts(s) -> datetime:
    if isinstance(s, datetime):
        d = s
    else:
        t = str(s).strip()
        d = datetime.fromisoformat(t[:-1] + "+00:00" if t.endswith("Z") else t)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def game_key(game_date: str, away: str, home: str) -> str:
    return f"{game_date}|{away}|{home}"


def carry_dir() -> Path:
    return Path(os.environ.get("NFL_V3_CARRY_DIR") or Path(__file__).resolve().parents[3] / "exp_output" / "PREGAME_SHADOW_NFLV3")


def _slim_inputs(inputs: dict) -> dict:
    w, m = inputs.get("weather") or {}, inputs.get("matchup") or {}
    return {"weather": {k: w.get(k) for k in ("used", "status", "roof", "temp_f", "wind_mph", "precip_mm", "lead_h", "issued_utc")},
            "matchup": {"home_off": m.get("home_off"), "away_off": m.get("away_off"), "weeks_missing": m.get("weeks_missing"),
                        "data_through_utc": m.get("data_through_utc"), "book_id": m.get("book_id")}}


def write_carry(ledger_dir, games: dict, shifts: dict, ts_utc, *, now: Optional[datetime] = None) -> dict:
    """Append this T1 stage's per-game inputs and per-market shifts to ``_carry.json`` (atomic replace; history capped, old games pruned).
    ``games`` = {game_key: v3 inputs dict}; ``shifts`` = {market_ticker: p_yes - p_yes_v3_neutral}. Never raises into the stage: returns counts or {'error'}."""
    try:
        d = Path(ledger_dir)
        d.mkdir(parents=True, exist_ok=True)
        path = d / CARRY_FILE
        cur = json.loads(path.read_text()) if path.exists() else {}   # ledger-read-ok: a few-hundred-kB carry file, not a ledger
        g, mk = cur.get("games", {}), cur.get("markets", {})
        t = _ts(ts_utc)
        for k, inp in games.items():
            g.setdefault(k, []).append({"ts_utc": t.isoformat(), **_slim_inputs(inp)})
            g[k] = g[k][-KEEP_ENTRIES:]
        for k, s in shifts.items():
            mk.setdefault(k, []).append({"ts_utc": t.isoformat(), "shift": round(float(s), 6)})
            mk[k] = mk[k][-KEEP_ENTRIES:]
        horizon = (now or t).timestamp() - PRUNE_DAYS * 86400.0
        g = {k: v for k, v in g.items() if v and _ts(v[-1]["ts_utc"]).timestamp() >= horizon}
        mk = {k: v for k, v in mk.items() if v and _ts(v[-1]["ts_utc"]).timestamp() >= horizon}
        tmp = d / (CARRY_FILE + ".tmp")
        tmp.write_text(json.dumps({"schema": 1, "games": g, "markets": mk}, sort_keys=True))
        os.replace(tmp, path)
        _CACHE.clear()
        return {"games": len(games), "markets": len(shifts)}
    except Exception as e:  # noqa: BLE001 - the carry is a logging aid; a failure never reaches the stage's exit code
        return {"error": f"{type(e).__name__}: {e}"}


_CACHE: dict = {}


def load_carry(path: Optional[Path] = None) -> dict:
    p = Path(path) if path else carry_dir() / CARRY_FILE
    try:
        key = (str(p), p.stat().st_mtime_ns)
    except OSError:
        return {}
    if _CACHE.get("key") != key:
        try:
            _CACHE.clear()
            _CACHE.update(key=key, v=json.loads(p.read_text()))   # ledger-read-ok: carry file, not a ledger
        except (OSError, ValueError):
            return {}
    return _CACHE["v"]


def _latest(entries: list, row_ts: datetime) -> Optional[dict]:
    """Newest entry known at the row's time (entry ts <= row ts). A later entry is never used."""
    best = None
    for e in entries or []:
        if _ts(e["ts_utc"]) <= row_ts and (best is None or _ts(e["ts_utc"]) > _ts(best["ts_utc"])):
            best = e
    return best


# ------------------------------------------------------------------ the router-row field
def router_field(row: dict, series: str, carry: Optional[dict] = None) -> Optional[dict]:
    """The ``nfl_v3`` block for one NFL game-market router row, or None (not an NFL game series / ticker not parsed). Never raises."""
    names = CELLS.get(series)
    if not names:
        return None
    try:
        from prediction_market_bot.pregame_shadow.nfl_forecaster import parse_event_ticker
        ev = parse_event_ticker(str(row.get("event_ticker") or str(row.get("market_ticker", "")).rsplit("-", 1)[0]))
        if ev is None:
            return None
        key = game_key(ev[1], ev[2], ev[3])
        t = _ts(row["ts_utc"])
        c = carry if carry is not None else load_carry()
        out = {"prereg": PREREG_ID, "key": key, "leaves": {n: UNKNOWN for n in names}}
        g = _latest((c.get("games") or {}).get(key), t)
        if g is None:
            future = any(_ts(e["ts_utc"]) > t for e in (c.get("games") or {}).get(key, []))
            return {**out, "status": "unknown:pit_not_yet_held" if future else "unknown:no_carry"}
        age = (t - _ts(g["ts_utc"])).total_seconds() / 3600.0
        out.update(v3_ts_utc=g["ts_utc"], age_h=round(age, 3))
        if age > MAX_AGE_H:
            return {**out, "status": "unknown:stale"}
        mk = _latest((c.get("markets") or {}).get(str(row.get("market_ticker", ""))), t)
        shift = mk["shift"] if mk is not None and abs((_ts(mk["ts_utc"]) - _ts(g["ts_utc"])).total_seconds()) < 3600.0 else None
        w, m = g.get("weather"), g.get("matchup")
        full = {"nflv3_wx@total": wx_leaf(w), "nflv3_xpass@total": xpass_leaf(m), "nflv3_xside@side": xside_leaf(m),
                "nflv3_shift@total": shift_leaf(shift), "nflv3_shift@side": shift_leaf(shift)}
        out["leaves"] = {n: full[n] for n in names}
        out["inputs"] = {"wind_mph": (w or {}).get("wind_mph"), "temp_f": (w or {}).get("temp_f"), "precip_mm": (w or {}).get("precip_mm"),
                         "roof": (w or {}).get("roof"), "weather_used": (w or {}).get("used"),
                         "home_off": (m or {}).get("home_off"), "away_off": (m or {}).get("away_off"),
                         "weeks_missing": (m or {}).get("weeks_missing"), "book_id": (m or {}).get("book_id"), "shift": shift}
        return {**out, "status": "ok"}
    except Exception as e:  # noqa: BLE001 - a logged-only field never blocks a shadow row
        return {"prereg": PREREG_ID, "status": f"error:{type(e).__name__}", "leaves": {n: UNKNOWN for n in names}}
