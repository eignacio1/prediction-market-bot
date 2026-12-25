"""W112.1 Part A -- per-sport filter adapters: what the shadow writers hand the router as tree splits (D6 layer 3).

One adapter per sport, each returns ``(filters | None, note | None)`` for a shadow row from data known BEFORE the row's
timestamp. A data source that is newer than the row raises PITViolation inside the adapter, which the supply turns into
``(None, "pit_violation:...")``: a later game's filter is never handed to the router. Nothing here prices, sizes or orders.
Applies when: logging a row for NBA (prior-season team percentiles). NFL needs a weather FORECAST and a MatchupBook, neither
of which any runner stores yet: injected providers only, else ``filters_unavailable``. NHL calls 112.4's filters only if that
module is merged. MLB is idle until 2027 (no adapter). Never raises.
"""
from __future__ import annotations

import importlib
import json
import os
from datetime import datetime, timezone
from typing import Callable, Optional, Tuple

from prediction_market_bot.decision_trees.props_move import sport_of

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "filter_data")


class PITViolation(ValueError):
    """A filter input is dated after the row it would be attached to."""


def parse_ts(s) -> datetime:
    """Tolerant ISO-8601 parse (box Python is 3.9: fromisoformat rejects 'Z')."""
    if isinstance(s, datetime):
        d = s
    else:
        t = str(s).strip()
        if t.endswith("Z"):
            t = t[:-1] + "+00:00"
        d = datetime.fromisoformat(t)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def assert_pit(data_ts, row_ts, what: str = "filter input") -> None:
    if parse_ts(data_ts) > parse_ts(row_ts):
        raise PITViolation(f"{what} dated {parse_ts(data_ts).isoformat()} is after the row at {parse_ts(row_ts).isoformat()}")


def nba_game_teams(event_ticker: str) -> Optional[Tuple[str, str]]:
    """(away, home) for an NBA event ticker of a GAME series (parse_event_ticker) or a PLAYER-PROP series
    (KXNBAPTS / REB / AST / 3PT, W127.1 GG-2009: the game parser only knows the four game series, so every prop row logged
    nba_event_ticker_unparsed and carried no factor filters). None when neither form matches or a team code is unknown."""
    import re
    from prediction_market_bot.pregame_shadow.nba_forecaster import KALSHI_CODES, parse_event_ticker

    ev = parse_event_ticker(event_ticker or "")
    if ev is not None:
        return ev[2], ev[3]
    m = re.match(r"^KXNBA(?:PTS|REB|AST|3PT)-\d{2}[A-Z]{3}\d{2}([A-Z]{6})$", event_ticker or "")
    if not m:
        return None
    away, home = m.group(1)[:3], m.group(1)[3:]
    return (away, home) if away in KALSHI_CODES and home in KALSHI_CODES else None


_NBA: dict = {}


def nba_table(path: Optional[str] = None) -> dict:
    p = path or os.path.join(DATA_DIR, "nba_team_percentiles.json")
    if p not in _NBA:
        with open(p) as fh:
            _NBA[p] = json.load(fh)  # ledger-read-ok: repo-tracked file, 4-200 kB, cached per process
    return _NBA[p]


def nba_adapter(row: dict, table: Optional[dict] = None) -> Tuple[Optional[dict], Optional[str]]:
    """The 111.4 granularity-index leaves for the row's game: prior-season league percentiles of both teams."""
    from prediction_market_bot.archive_intake.nba_distance_filters import HIGHER_IS_BETTER, distance_filters  # lazy: package imports pandas
    from prediction_market_bot.nba_engine.filters import nba_filters

    t = table if table is not None else nba_table()
    assert_pit(t["data_through_utc"], row["ts_utc"], "NBA team percentile table")
    ah = nba_game_teams(row.get("event_ticker", ""))
    if ah is None:
        return None, "nba_event_ticker_unparsed"
    away, home = ah
    teams = t["teams"]
    if home not in teams or away not in teams:
        return None, "nba_team_not_in_percentile_table"
    out = nba_filters(teams[home], teams[away])
    # W114.1 (B-087): the 12 Muse-archive shot-distance entries. Their percentiles sit in the same table; only splits scored and
    # kept in filter_splits.json can move an arm, the rest are logged. A table without them (older build) just skips this.
    if all(k in teams[home] and k in teams[away] for k in HIGHER_IS_BETTER):
        out.update(distance_filters(teams[home], teams[away]))
    return out, None


_DEPTH_PROF: dict = {}
DEPTH_SPLIT_LOGGED = ("lineup_status", "ref_crew@total")  # S3 / S5: computed and logged, never split on (thin; EXP-NBADEPTH-001)


def nba_depth_profiles(path: Optional[str] = None) -> dict:
    p = path or os.path.join(DATA_DIR, "nba_depth_profiles.json")
    if p not in _DEPTH_PROF:
        with open(p) as fh:
            _DEPTH_PROF[p] = json.load(fh)  # ledger-read-ok: repo-tracked file, 4-200 kB, cached per process
    return _DEPTH_PROF[p]


def nba_season_of(ts) -> int:
    """Season label = start year (2026 = 2026-27): Aug-Dec -> that year, Jan-Jul -> the year before."""
    d = parse_ts(ts)
    return d.year if d.month >= 8 else d.year - 1


def nba_depth_adapter(row: dict, prof: Optional[dict] = None, lineup_snap=None, rotation=None, crew=None,
                      refs_snap_at=None, rotation_out=None) -> Tuple[Optional[dict], Optional[str]]:
    """W119.2: {'leaves', 'logged_only', 'archive_sha', 'season'} for an NBA row from PRIOR-season archive profiles only.
    S1/S2/S4 leaves may split (when the switch is on); S3 lineup and S5 refs are computed when a point-in-time snapshot is
    passed in (no runtime source on the box yet: they are 'unknown') and are never split on. Raises PITViolation (wrapped by
    the supply) when the profile is not strictly before the row's season or a snapshot is after the row."""
    from prediction_market_bot.decision_trees.filters import nba_depth as nd

    prof = prof if prof is not None else nba_depth_profiles()
    ah = nba_game_teams(row.get("event_ticker", ""))
    if ah is None:
        return None, "nba_event_ticker_unparsed"
    away, home = ah
    try:
        leaves = nd.depth_filters(home, away, prof, row_season=nba_season_of(row["ts_utc"]), lineup_snap=lineup_snap,
                                  rotation=rotation, crew=crew, refs_snap_at=refs_snap_at, ts_utc=row["ts_utc"],
                                  rotation_out=rotation_out)
    except nd.PITViolation as e:
        raise PITViolation(str(e))
    logged = [k for k in DEPTH_SPLIT_LOGGED if k in leaves]
    split_leaves = {k: v for k, v in leaves.items() if k not in DEPTH_SPLIT_LOGGED}
    return {"leaves": split_leaves, "logged_only": {k: leaves[k] for k in logged},
            "archive_sha": prof.get("archive_sha"), "season": prof.get("season")}, None


def nfl_adapter(row: dict, providers=None) -> Tuple[Optional[dict], Optional[str]]:
    """110.1 weather + matchup + market-state leaves. ``providers`` has weather(row)->(WeatherContext, issued_utc),
    terms(row)->(Terms_home, Terms_away, data_through_utc) and lines(row)->(spread, total). None -> unavailable."""
    from prediction_market_bot.nfl_engine.filters import TESTED_SPLITS, nfl_filters, nfl_split_filters
    from prediction_market_bot.nfl_engine.providers import default_nfl_providers

    providers = providers if providers is not None else default_nfl_providers()   # W113.2: snapshots + live forecast
    if providers is None:
        return None, "nfl_weather_forecast_and_matchup_book_not_wired"

    ctx, issued = providers.weather(row)
    th, ta, through = providers.terms(row)
    try:
        assert_pit(issued, row["ts_utc"], "NFL weather forecast")
    except PITViolation:
        # W120.1: a forecast stamped after the row (beyond the capture grace) is NEVER used, but it no longer drops the
        # row's other filters: weather becomes "none" (leaf unknown) and the split verdicts are still logged.
        from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
        ctx = WeatherContext("none", getattr(ctx, "roof", None))
    assert_pit(through, row["ts_utc"], "NFL matchup book")
    spread, total = providers.lines(row)
    out = nfl_filters(ctx, th, ta, spread, total, min_lead_h=0.0)   # the row timestamp is the PIT bound
    if hasattr(providers, "splits"):   # W113.2 Part B/C: granularity-index split leaves (prior-season percentiles)
        ph, pa, pthrough = providers.splits(row)
        assert_pit(pthrough, row["ts_utc"], "NFL split percentiles")
        out.update(nfl_split_filters(ph, pa, keep=TESTED_SPLITS))
    return out, None


_NHL_ALIAS = {"LA": "LAK", "NJ": "NJD", "TB": "TBL", "SJ": "SJS"}  # Kalshi two-letter codes -> store abbreviations
_NHL_MONTHS = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
_NHL_STATE: dict = {}
NHL_GAME_COLS = ("game_id", "game_type", "start_time_utc", "game_date_et", "venue", "neutral_site", "home_team_id", "home",
                 "away_team_id", "away")


def nhl_store_dir() -> str:
    import os
    return os.environ.get("NHL_EVENT_STORE") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "exp_output", "NHL_EVENTS")


def _nhl_state(store: str):
    """Point-in-time state tables from the compiled NHL event store, built once per store directory (W113.1 Part B)."""
    import glob
    import os
    import pandas as pd
    from prediction_market_bot.nhl_engine import factors_w112 as fx
    from prediction_market_bot.c1_signal_ingestion.nhl_event_store import store_seasons
    key = (os.path.abspath(store), max([os.path.getmtime(p) for p in glob.glob(store + "/*.parquet")] or [0]))
    if _NHL_STATE.get("key") == key:
        return _NHL_STATE["v"]

    def load(kind, cols, filters=None, agg=None, arrow_agg=None):  # W116.3 (GG-1953): only the columns the factors read, one file at a time
        # W151.1 (B-149): streamed one row group at a time (a whole-file read + groupby held ~250 MB on the box-sized store). The same rows in the same
        # order; ``type`` comes back as a category (isin / == behave the same); ``agg`` is a sum, so per-batch partials re-summed are equal.
        import pyarrow as pa
        import pyarrow.compute as pc
        import pyarrow.parquet as pq
        out = []
        for p in sorted(f"{store}/{kind}_{y}.parquet" for y in store_seasons()):
            if not os.path.exists(p):
                continue
            parts = []
            pf = pq.ParquetFile(p)
            for i in range(pf.num_row_groups):  # use_threads=False: the threaded decode held ~70 MB of buffers per file on the 1 GB box
                t = pf.read_row_group(i, columns=cols, use_threads=False, use_pandas_metadata=False)
                for col, op, vals in (filters or []):
                    assert op == "in"
                    t = t.filter(pc.is_in(t[col], value_set=pa.array(vals)))
                if t.num_rows == 0:
                    continue
                if "type" in t.column_names:
                    t = t.set_column(t.column_names.index("type"), "type", t["type"].dictionary_encode())
                if arrow_agg is not None:  # per-group partial sums in arrow: a pandas groupby per group kept growing the heap
                    parts.append(arrow_agg(t).to_pandas())
                    continue
                d = t.to_pandas()
                parts.append(agg(d) if agg else d)
            if not parts:
                d = pf.schema_arrow.empty_table().to_pandas()
                parts.append(agg(d) if agg else d)
            d = pd.concat(parts, ignore_index=True)
            out.append(agg(d) if agg and len(parts) > 1 else d)
            del parts, d
        return pd.concat(out, ignore_index=True) if out else None
    g = load("games", list(NHL_GAME_COLS))
    ev = load("events", ["game_id", "type", "x", "y", "owner_team_id"], filters=[("type", "in", list(fx.UNBLOCKED))])
    # shift time per (game, team, skater) is all deployment_rolling sums; aggregating per file keeps one season's raw shifts at most
    sh = load("shifts", ["game_id", "team_id", "player_id", "duration_s"],
              agg=lambda d: d.groupby(["game_id", "team_id", "player_id"], as_index=False)["duration_s"].sum(),
              arrow_agg=lambda t: t.group_by(["game_id", "team_id", "player_id"]).aggregate([("duration_s", "sum")]).rename_columns(
                  ["game_id", "team_id", "player_id", "duration_s"]))
    box = load("box_players", ["game_id", "season", "team_id", "player_id", "group", "toi_s", "pim", "pp_goals", "shots_against",
                               "saves", "starter"])      # W119.1: goalie + special-teams classes; absent box = those leaves "unknown"
    if g is None or ev is None or sh is None:
        v = None
    else:
        g = g.drop_duplicates("game_id", keep="last")
        look = {(r.game_date_et, r.away, r.home): int(r.game_id) for r in g.itertuples()}
        v = {"fx": fx, "g": g.set_index("game_id"), "look": look, "sched": fx.schedule_context(g).set_index(["game_id", "team_id"]),
             "q": fx.shot_quality_rolling(ev, g), "d": fx.deployment_rolling(sh, g),
             "gl": fx.goalie_rolling(box, g) if box is not None else None,
             "stt": fx.special_teams_rolling(box, g) if box is not None else None}
        del ev, sh, box
    _NHL_STATE.clear()
    _NHL_STATE.update(key=key, v=v)
    return v


def nhl_game_id(event_ticker: str, look: dict) -> Optional[int]:
    import re
    m = re.search(r"-(\d\d)([A-Z]{3})(\d\d)([A-Z]+)$", event_ticker or "")
    if not m or m.group(2) not in _NHL_MONTHS:
        return None
    d, t = f"20{m.group(1)}-{_NHL_MONTHS[m.group(2)]:02d}-{m.group(3)}", m.group(4)
    for k in range(2, len(t) - 1):
        gid = look.get((d, _NHL_ALIAS.get(t[:k], t[:k]), _NHL_ALIAS.get(t[k:], t[k:])))
        if gid:
            return gid
    return None


NHL_PRECOMPUTE_FILE = "nhl_filters_precomputed.json"
NHL_PRECOMPUTE_VERSION = 1
_NHL_CODE_FILES = ("nhl_engine/filters.py", "nhl_engine/factors_w112.py", "decision_trees/filters/nhl_depth.py")  # their bytes are in the stamp: a code change invalidates the file
_NHL_PRE: dict = {}
NHL_PRECOMPUTE_COUNTS: dict = {"hit": 0, "fallback": 0}   # counted per process; ``fallback_reasons`` says why (one stderr line per reason)
NHL_PRECOMPUTE_REASONS: dict = {}
_NHL_PRE_BYPASS = False


def _nhl_precompute_stamp(store: str) -> dict:
    """What the precomputed file was built from: the store's parquet tables (name, size, mtime) and the modules that compute a
    leaf (sha256 of their bytes). Reads stat() and two small source files only; imports neither pandas nor pyarrow."""
    import hashlib
    import os
    tables = []
    try:
        for n in sorted(os.listdir(store)):
            if n.endswith(".parquet"):
                st = os.stat(os.path.join(store, n))
                tables.append([n, st.st_size, st.st_mtime_ns])
    except OSError:
        pass
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    h = hashlib.sha256()
    for rel in _NHL_CODE_FILES:
        with open(os.path.join(base, rel), "rb") as fh:
            h.update(fh.read())  # ledger-read-ok: a ~30 KB source file, hashed for the stamp
    return {"version": NHL_PRECOMPUTE_VERSION, "tables": tables, "code_sha": h.hexdigest()}


def _nhl_pre_fallback(reason: str) -> None:
    import sys
    NHL_PRECOMPUTE_COUNTS["fallback"] += 1
    n = NHL_PRECOMPUTE_REASONS[reason] = NHL_PRECOMPUTE_REASONS.get(reason, 0) + 1
    if n == 1:   # one line per reason per process; the counts are in NHL_PRECOMPUTE_COUNTS / NHL_PRECOMPUTE_REASONS
        print(json.dumps({"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "event": "NHL_PRECOMPUTE_FALLBACK", "reason": reason,
                          "note": "computing NHL filters from the event store (pandas path)"}), file=sys.stderr)


def _nhl_precomputed(store: str) -> Optional[dict]:
    """The precomputed per-game filters for ``store`` when the file exists and its stamp matches the store and the code; else None
    (counted, logged). W152.1: lets the evening runner skip pandas / pyarrow entirely."""
    import os
    if _NHL_PRE_BYPASS:   # the builder asks the compute paths for their answers; it must not read (or count a miss on) the file it is writing
        return None
    path = os.path.join(store, NHL_PRECOMPUTE_FILE)
    cached = _NHL_PRE.get("v")
    if cached is not None and _NHL_PRE.get("path") == path and _NHL_PRE.get("stamp") == _nhl_precompute_stamp(store):
        return cached
    if not os.path.exists(path):
        _NHL_PRE.clear()
        _nhl_pre_fallback("file_missing")
        return None
    try:
        with open(path) as fh:
            doc = json.load(fh)  # ledger-read-ok: the precomputed filter file, ~1 MB, not a ledger
        stamp = _nhl_precompute_stamp(store)
        if doc.get("stamp") != stamp:
            _NHL_PRE.clear()
            _nhl_pre_fallback("stamp_mismatch")
            return None
        v = {"look": {(d, a, h): int(g) for d, a, h, g in doc["look"]}, "filters": {int(k): x for k, x in doc["filters"].items()},
             "depth": doc["depth"]}
    except (OSError, ValueError, KeyError, TypeError):
        _NHL_PRE.clear()
        _nhl_pre_fallback("unreadable")
        return None
    _NHL_PRE.clear()
    _NHL_PRE.update(v=v, path=path, stamp=stamp)
    return v


def _depth_store_doc(store: str):
    """What ``filters.nhl_depth.default_store(store)`` returns, as JSON-able data: None, or {"games": [[date, home, away]], "starts": [...]}.
    Whatever that function does today is what is stored (it returns None on this code: see the W152.1 handoff, GG for starts_from_tables)."""
    from prediction_market_bot.decision_trees.filters import nhl_depth as nd
    nd._STORE.clear()
    v = nd.default_store(store)
    if v is None:
        return None
    return {"games": sorted([list(g) for g in v.games]), "starts": [x for t in sorted(v.by_team) for x in v.by_team[t]]}


NHL_PRECOMPUTE_SINCE_DAYS = 3.0   # the runner only sees the open Kalshi board (upcoming or just played); ~0.3 s per game on a Mac


def precomputed_depth_store(store: str) -> Optional[dict]:
    """{"store": <depth_store_doc>} when the precomputed file is current for ``store``, else None (counted fallback)."""
    pre = _nhl_precomputed(store)
    return None if pre is None else {"store": pre["depth"]}


def build_nhl_precomputed(store: str, out_path: Optional[str] = None, since_days: Optional[float] = NHL_PRECOMPUTE_SINCE_DAYS,
                          now: Optional[datetime] = None) -> dict:
    """Write the per-game output of ``_nhl_filters_computed`` (W152.1). Built by the daily event-store refresh, right after the compile.
    ``since_days``: games starting within that many days before ``now`` or later (None = every game in the store; a two-season build
    is ~2,600 games, ~13 min of a ~160 MB heap on the box's daytime hour). The ``look`` table always carries every game. Atomic (written
    aside, renamed). A game whose leaves raise is left out and reported; a game outside the window is absent: in both cases the runner
    computes that game the old way (counted). Returns a small report dict."""
    global _NHL_PRE_BYPASS
    import os
    import pandas as pd
    _NHL_PRE_BYPASS = True
    try:
        return _build_nhl_precomputed(store, out_path, since_days, now, pd, os)
    finally:
        _NHL_PRE_BYPASS = False


def _build_nhl_precomputed(store, out_path, since_days, now, pd, os) -> dict:
    st = _nhl_state(store)
    if st is None:
        return {"status": "skipped:no_store_state", "games": 0}
    stamp = _nhl_precompute_stamp(store)
    cut = None if since_days is None else pd.Timestamp((now or datetime.now(timezone.utc))) - pd.Timedelta(days=since_days)
    if cut is not None and cut.tzinfo is None:
        cut = cut.tz_localize("UTC")
    filters, failed = {}, []
    for gid in sorted(st["look"].values()):
        if cut is not None:
            t0 = pd.Timestamp(st["g"].loc[gid]["start_time_utc"])
            if (t0.tz_localize("UTC") if t0.tzinfo is None else t0) < cut:
                continue
        try:
            filters[str(gid)] = _nhl_filters_computed(st, gid)
        except Exception as e:  # noqa: BLE001 - reported below; the runner falls back for this game
            failed.append([int(gid), type(e).__name__])
    doc = {"stamp": stamp, "look": [[d, a, h, int(g)] for (d, a, h), g in sorted(st["look"].items(), key=lambda kv: kv[1])], "filters": filters,
           "depth": _depth_store_doc(store)}
    out_path = out_path or os.path.join(store, NHL_PRECOMPUTE_FILE)
    tmp = out_path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(doc, fh, sort_keys=True)
    os.replace(tmp, out_path)
    return {"status": "built", "games": len(filters), "failed": failed, "bytes": os.path.getsize(out_path)}


def nhl_filters_for_row(row: dict, store: Optional[str] = None) -> Optional[dict]:
    """The twelve NHL filter leaves (nhl_engine.filters.nhl_filters) for a shadow row's game, from facts known before puck drop:
    schedule context plus as-of rolling shot quality / deployment and league percentiles at the start time (factors_w112.asof
    carries the point-in-time buffer). None when the game is not in the compiled store (the supply says why).
    W152.1: reads the file the daily refresh precomputed when its stamp matches (no pandas, no pyarrow); otherwise computes (counted)."""
    store = store or nhl_store_dir()
    pre = _nhl_precomputed(store)
    if pre is not None:
        gid = nhl_game_id(str(row.get("event_ticker") or ""), pre["look"])
        if gid is None:
            return None
        if gid in pre["filters"]:
            NHL_PRECOMPUTE_COUNTS["hit"] += 1
            return pre["filters"][gid]
        _nhl_pre_fallback("game_not_precomputed")
    st = _nhl_state(store)
    if st is None:
        return None
    gid = nhl_game_id(str(row.get("event_ticker") or ""), st["look"])
    if gid is None:
        return None
    if gid in st.setdefault("memo", {}):  # one game, one answer: facts are fixed at puck drop
        return st["memo"][gid]
    return _nhl_filters_computed(st, gid)


def _nhl_filters_computed(st: dict, gid: int) -> dict:
    """The pandas path: the twelve leaves for one game from the state tables (memoised per game)."""
    import pandas as pd
    from prediction_market_bot.nhl_engine.filters import nhl_filters
    if gid in st.setdefault("memo", {}):
        return st["memo"][gid]
    fx, r = st["fx"], st["g"].loc[gid]
    start = pd.Timestamp(r["start_time_utc"])

    def pct(state, col):
        vals = {t: fx.asof(state, int(t), start, (col,)).get(col) for t in state["team_id"].unique()}
        ser = pd.Series({t: v for t, v in vals.items() if v is not None})
        return ser.rank(pct=True, method="average").to_dict() if len(ser) >= 8 else {}
    p = {"hd_for": pct(st["q"], "hd_for"), "hd_against": pct(st["q"], "hd_against"), "top_share": pct(st["d"], "top_share"),
         "goalie_sv": pct(st["gl"], "goalie_sv") if st.get("gl") is not None else {},
         "pp_for": pct(st["stt"], "pp_for") if st.get("stt") is not None else {},
         "pim_taken": pct(st["stt"], "pim_taken") if st.get("stt") is not None else {}}
    sides = {}
    for side, tid in (("home", r["home_team_id"]), ("away", r["away_team_id"])):
        sd = st["sched"].loc[(gid, tid)].to_dict()
        for k in p:
            sd[k] = p[k].get(tid)
        sides[side] = sd
    st["memo"][gid] = nhl_filters(sides["home"], sides["away"])
    return st["memo"][gid]


def nhl_adapter(row: dict) -> Tuple[Optional[dict], Optional[str]]:
    """NHL filters per row (W113.1 Part B): nhl_engine.filters.nhl_filters over the point-in-time store state."""
    try:
        out = nhl_filters_for_row(row)
    except ImportError:
        return None, "filters_unavailable:nhl_engine_not_importable"
    return (out, None) if out else (None, "filters_unavailable:nhl_game_not_in_store")


def _pam_on() -> bool:
    return os.environ.get("PM_PAM_SPLITS", "").strip().lower() in ("1", "true", "on", "yes")


def _archive_on() -> bool:
    return os.environ.get("PM_ARCHIVE_SPLITS", "").strip().lower() in ("1", "true", "on", "yes")


def _nfl_coverage_on() -> bool:
    return os.environ.get("PM_NFL_COVERAGE_SPLITS", "").strip().lower() in ("1", "true", "on", "yes")


def _nfl_pam_wr_on() -> bool:
    return os.environ.get("PM_NFL_PAM_WR_SPLITS", "").strip().lower() in ("1", "true", "on", "yes")


LEAVES_FLAG = "PM_FILTER_LEAVES"


def filter_leaves_on() -> bool:
    """W138.2: log the candidate-split leaf values on each routed row (``router.filter_leaves``). Default OFF."""
    return os.environ.get(LEAVES_FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def candidate_leaves(filters: Optional[dict]) -> dict:
    """{split name: leaf string} for the PAM and archive candidate splits in a supply's ``filters`` dict. "unknown" is KEPT (it is
    a counted outcome: the split applies to the row's cell, its input was missing); None / "" become "unknown". The tested NBA / NFL /
    NHL filters are not candidates and are not listed. PAM names start ``pam_``; archive names are ``<FILTER_CATS key>@side|total|player``."""
    if not filters:
        return {}
    from prediction_market_bot.decision_trees.archive_splits import FILTER_CATS
    out = {}
    for k, v in filters.items():
        if str(k).startswith(("pam_", "nflcov_", "nflwr_")) or str(k).split("@", 1)[0] in FILTER_CATS:
            out[str(k)] = "unknown" if v in (None, "") else str(v)
    return out

def _labelled(row: dict) -> dict:
    """GG-2175 (W179.2): an engine stream writes its engine's name as the sport (``NBAENG``), and every adapter and roster provider
    below compares with the league. Returns a copy under the league name (``props_move.sport_of``); the logged row is not changed."""
    return {**row, "sport": sport_of(str(row.get("sport", "")).upper())}



class FilterSupply:
    def __init__(self, nba_table_: Optional[dict] = None, nfl_providers=None,
                 nhl: Optional[Callable[[dict], Tuple[Optional[dict], Optional[str]]]] = None,
                 depth_profiles: Optional[dict] = None, depth_inputs: Optional[Callable[[dict], dict]] = None,
                 pam=None, pam_inputs: Optional[Callable[[dict], dict]] = None,
                 archive=None, archive_inputs: Optional[Callable[[dict], dict]] = None, coverage_store=None, pam_wr_state=None):
        self.pam_wr_state = pam_wr_state  # W145.3: a WrState injected in tests; None -> the compact state file on the box (exp_output/NFL/pam_wr_state)
        self.coverage_store = coverage_store  # W144.1: {card: [Snapshot]} injected in tests; None -> the box's exp_output/SOURCE_CAPTURE
        self.archive, self.archive_inputs = archive, archive_inputs  # W136.1: ArchiveSplits + roster provider; only when PM_ARCHIVE_SPLITS is on
        self.pam, self.pam_inputs = pam, pam_inputs  # W135.2: PamSplits engine + roster provider; used only when PM_PAM_SPLITS is on
        self.nba_table, self.nfl_providers, self.nhl = nba_table_, nfl_providers, nhl or nhl_adapter
        self.depth_profiles, self.depth_inputs = depth_profiles, depth_inputs  # depth_inputs(row) -> lineup/crew snapshot kwargs (S3/S5)

    def depth_for_row(self, row: dict) -> Optional[dict]:
        """W119.2: NBA depth block for the row, or None (other sports, unparsed ticker, PIT problem). Never raises; a PIT
        violation or load failure yields None so the row is logged without depth rather than with a later season's profile."""
        row = _labelled(row)
        if row["sport"] != "NBA":
            return None
        try:
            d, _ = nba_depth_adapter(row, self.depth_profiles, **(self.depth_inputs(row) if self.depth_inputs else {}))
            return d
        except Exception:  # noqa: BLE001 - depth never blocks a shadow row
            return None

    def _with_pam(self, row: dict, sport: str, out: Tuple[Optional[dict], Optional[str]]) -> Tuple[Optional[dict], Optional[str]]:
        """W135.2: add the PAM candidate leaves (logged / untested until scored). Only reached when PM_PAM_SPLITS is on.
        Never raises and never removes or alters an existing filter: on any problem ``out`` is returned unchanged."""
        filters, note = out
        if filters is None:
            return out
        try:
            from prediction_market_bot.decision_trees import pam_splits as ps
            engine = self.pam if self.pam is not None else ps.load_pit_cached(sport)
            series = str(row.get("event_ticker", "")).split("-")[0]
            if engine is None:
                engine = ps.PamSplits([], ps.FAMILIES_BY_SPORT.get(sport))   # no records: every leaf is explicitly unknown
            inputs = self.pam_inputs(row) if self.pam_inputs else None
            extra = engine.candidates(sport, series, parse_ts(row["ts_utc"]), inputs)
            return ({**filters, **{k: v for k, v in extra.items() if k not in filters}}, note) if extra else out
        except Exception:  # noqa: BLE001 - PAM never blocks a shadow row
            return out

    def _with_archive(self, row: dict, sport: str, out: Tuple[Optional[dict], Optional[str]]) -> Tuple[Optional[dict], Optional[str]]:
        """W136.1: add the archive (Muse defense dashboard) candidate leaves, untested until scored. Only reached when
        PM_ARCHIVE_SPLITS is on. Never raises, never alters an existing filter; on any problem ``out`` is returned unchanged."""
        filters, note = out
        if filters is None:
            return out
        try:
            from prediction_market_bot.decision_trees import archive_splits as asp
            engine = self.archive if self.archive is not None else asp.load_vendor()
            series = str(row.get("event_ticker", "")).split("-")[0]
            if engine is None:
                engine = asp.ArchiveSplits([])   # nothing vendored: every leaf is explicitly unknown
            inputs = self.archive_inputs(row) if self.archive_inputs else None
            extra = engine.candidates(sport, series, parse_ts(row["ts_utc"]), inputs)
            return ({**filters, **{k: v for k, v in extra.items() if k not in filters}}, note) if extra else out
        except Exception:  # noqa: BLE001 - archive splits never block a shadow row
            return out

    def _with_nfl_coverage(self, row: dict, out: Tuple[Optional[dict], Optional[str]]) -> Tuple[Optional[dict], Optional[str]]:
        """W144.1: add the as-of coverage / pressure candidate leaves (``nflcov_*``; untested until scored, so logged and never split on).
        Only reached when PM_NFL_COVERAGE_SPLITS is on. Never raises, never removes or alters an existing filter: on any problem (no
        capture held at the row's time, PIT, unparsed ticker) ``out`` is returned unchanged."""
        filters, note = out
        if filters is None:
            return out
        try:
            from prediction_market_bot.decision_trees import nfl_coverage_splits as ncs
            extra = ncs.coverage_leaves(row, self.coverage_store)
            return ({**filters, **{k: v for k, v in extra.items() if k not in filters}}, note) if extra else out
        except Exception:  # noqa: BLE001 - coverage splits never block a shadow row (a PITViolation lands here: the leaf is not added)
            return out

    def _with_nfl_pam_wr(self, row: dict, out: Tuple[Optional[dict], Optional[str]]) -> Tuple[Optional[dict], Optional[str]]:
        """W145.3: add the team WR archetype mix x opposing pass defence candidate leaf (``nflwr_*``; untested until scored, so logged and never split on).
        Only reached when PM_NFL_PAM_WR_SPLITS is on. Never raises, never removes or alters an existing filter: on any problem (no state file,
        PIT, unparsed ticker) ``out`` is returned unchanged."""
        filters, note = out
        if filters is None:
            return out
        try:
            from prediction_market_bot.decision_trees import nfl_pam_wr_splits as npw
            extra = npw.wr_leaves(row, self.pam_wr_state)
            return ({**filters, **{k: v for k, v in extra.items() if k not in filters}}, note) if extra else out
        except Exception:  # noqa: BLE001 - this split never blocks a shadow row
            return out

    def for_row(self, row: dict) -> Tuple[Optional[dict], Optional[str]]:
        row = _labelled(row)
        sport = row["sport"]
        try:
            if sport == "NBA":
                out = nba_adapter(row, self.nba_table)
                out = self._with_pam(row, sport, out) if _pam_on() else out
                return self._with_archive(row, sport, out) if _archive_on() else out
            if sport == "NFL":
                out = nfl_adapter(row, self.nfl_providers)   # W144.1: coverage / pressure candidate leaves only when PM_NFL_COVERAGE_SPLITS is on; off returns it untouched
                out = self._with_nfl_coverage(row, out) if _nfl_coverage_on() else out
                return self._with_nfl_pam_wr(row, out) if _nfl_pam_wr_on() else out   # W145.3: team WR mix x pass defence, only under PM_NFL_PAM_WR_SPLITS
            if sport == "NHL":
                out = self.nhl(row)   # W137.3: PAM candidate (H-DEPTH-PAM-8) only when PM_PAM_SPLITS is on; off returns self.nhl(row) untouched
                return self._with_pam(row, sport, out) if _pam_on() else out
            return None, f"no_filter_adapter:{sport.lower() or 'unknown'}"
        except PITViolation as e:
            return None, f"pit_violation:{e}"
        except Exception as e:  # noqa: BLE001 - a filter failure never blocks a shadow row
            return None, f"filters_error:{type(e).__name__}"


_DEFAULT: Optional[FilterSupply] = None


def _default_pam_inputs(row: dict) -> Optional[dict]:
    """W138.2 / W142.2: the PAM roster provider by sport: NHL goalies + danger mix, NBA rotation ids (None for every other sport).
    Imported on first call, which only happens under PM_PAM_SPLITS."""
    if str(row.get("sport", "")).upper() == "NBA":
        from prediction_market_bot.decision_trees.nba_pam_inputs import nba_pam_inputs
        return nba_pam_inputs(row)
    from prediction_market_bot.decision_trees.pam_inputs import pam_inputs
    return pam_inputs(row)


def _default_archive_inputs(row: dict) -> Optional[dict]:
    """W142.2: the NBA rotation by name for the archive defense tiers (None for every other sport). Only reached under PM_ARCHIVE_SPLITS."""
    from prediction_market_bot.decision_trees.nba_pam_inputs import nba_archive_inputs
    return nba_archive_inputs(row)


def _default_depth_inputs(row: dict) -> dict:
    """W143.4 (S7): the only depth input the default supply carries. S3 (lineup) / S5 (refs) stay unknown, as before."""
    from prediction_market_bot.decision_trees.nba_pam_inputs import nba_rotation_inputs
    return {"rotation_out": nba_rotation_inputs(row)}


def default_supply() -> FilterSupply:
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = FilterSupply(pam_inputs=_default_pam_inputs, archive_inputs=_default_archive_inputs, depth_inputs=_default_depth_inputs)
    return _DEFAULT
