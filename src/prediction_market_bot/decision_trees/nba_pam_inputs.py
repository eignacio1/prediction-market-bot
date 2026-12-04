"""W142.2 (GG-2046): the NBA roster / rotation provider for the PAM (H-DEPTH-PAM-7) and archive (H-DEPTH-ARCH-1) candidate splits.

Two callables plug into ``FilterSupply(pam_inputs=..., archive_inputs=...)`` (``filter_supply.default_supply`` wires them):

  ``nba_pam_inputs(row)     -> {"home": [(pam_id, min)...], "away": [...], "player": pam_id|None, "opp": [(pam_id, min)...]} | None``
  ``nba_archive_inputs(row) -> {"home": [(name, min)...],   "away": [...], "opp": [(name, min)...]} | None``

Both return None for every sport but NBA and for a series that has no PAM / archive cell, so one callable per split serves NBA and NHL.
They price nothing, size nothing and read no outcome.

EXPECTED, NOT CONFIRMED. The rotation is the team's recent minutes, not tonight's lineup: no injury report, no starter news. A player who
sits out tonight shows up as a wrong leaf, never as unknown. The leaves are labelled by what they are: candidates, logged untested.

Point in time, from the bot's own NBA player store (``players_<season>.json``, ``nba_player_ingest`` shape; API-NBA games arrive in the
same shape once ``PM_NBA_BOX_SOURCE=apisports`` is switched). For the game a row is about, a team's *previous games* are those in the
store that started at least ``FINISHED_AFTER_H`` hours before the row's own ``ts_utc`` (a game still in progress when the row was logged was
not known then; the row's own game starts after ``ts_utc`` so it can never qualify). Of the team's last ``LAST_N`` previous games:

  rotation  each player's minutes summed over those games divided by the number of those games the TEAM played (an absence counts as 0,
            so a player who missed 4 of 10 carries 60% of his minutes), the top ``TOP_ROT`` by that mean, ties by player id.
            A team needs ``MIN_PRIOR_GAMES`` previous games in the CURRENT season file or its rotation is None (-> explicit ``unknown``).
            Last season's file is not read: rosters turn over, and a stale rotation would be a guess presented as a fact.
  ids       PAM records are keyed by NBA.com id, the store by ESPN id: the bridge is ``qualitative_data/pam_pit/nba/name_map.json``
            (normalised name -> NBA.com id). A rotation player with no map entry is left out of the PAM list (PamSplits needs
            ``MIN_COVERED`` classified players before a lineup leaf exists, else ``unknown``). The archive list is by name.
  player    props only: the ticker's team + first initial + surname resolved against the players the team's previous games used; exactly
            one match or None (never a guess; the same rule the props forecaster uses). ``opp`` (the defenders the player faces) needs only
            the ticker's team, so it is supplied even when the player does not resolve: the archive leaf does not depend on him.

Flags: the provider is only reached when ``PM_PAM_SPLITS`` / ``PM_ARCHIVE_SPLITS`` is on (``FilterSupply._with_pam`` / ``_with_archive``);
called directly with its flag off it returns None without touching the store. The store loads lazily on the first NBA row of a registered
series, only the current season, only the fields read here, and reloads when the file changes (box memory: ``scripts/w142_2_nba_pam_probe.py``).
"""
from __future__ import annotations

import json
import os
import re
from datetime import timedelta
from pathlib import Path
from typing import Optional

from prediction_market_bot.decision_trees import archive_splits as asp
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.decision_trees.filter_supply import nba_game_teams, nba_season_of, parse_ts

LAST_N = 10              # the team's last N previous games
TOP_ROT = 10             # rotation size
MIN_PRIOR_GAMES = 3      # previous games in the current season before a rotation exists
FINISHED_AFTER_H = 4.0   # a game that started less than this long before the row had not finished when the row was logged
_STATE: dict = {}

# Copies of nba_player_points_forecaster._PLAYER / _initial / _norm_surname (that module imports the model stack; a routing process must not).
# tests/test_w142_2_nba_pam_inputs.py asserts they agree with the originals.
_PLAYER = re.compile(r"^([A-Z]{3})([A-Z])([A-Z]+?)(\d{1,2})$")
_SUFFIXES = {"JR", "SR", "II", "III", "IV", "V"}


def _norm_surname(name: str) -> str:
    toks = [t for t in re.split(r"\s+", name.strip()) if t]
    toks = [t for t in toks[1:] if re.sub(r"[^A-Za-z]", "", t).upper() not in _SUFFIXES] or toks[-1:]
    return re.sub(r"[^A-Z]", "", " ".join(toks).upper())


def _initial(name: str) -> str:
    return re.sub(r"[^A-Z]", "", name.strip().upper())[:1]


def season_file_label(ts) -> int:
    """The store's season label is the END year (``players_2027.json`` = 2026-27); ``filter_supply.nba_season_of`` is the start year."""
    return nba_season_of(ts) + 1


def nba_store_dir() -> str:
    return os.environ.get("NBA_PLAYER_STORE") or str(Path(__file__).resolve().parents[3] / "data" / "raw" / "nba")


def _name_map(path: Optional[str] = None) -> dict:
    p = Path(path) if path else Path(__file__).resolve().parents[3] / "qualitative_data" / "pam_pit" / "nba" / "name_map.json"
    try:
        return json.loads(p.read_text())  # ledger-read-ok: PAM name map, a small reference file (same read as run_nba_engine_props_shadow)
    except (OSError, ValueError):
        return {}


def _load(store_dir: str, season: int, names: Optional[dict] = None):
    """{team: [(start_utc, {espn_id: (name, minutes)}), ...] oldest first} for the current season, or None when the file is absent.
    Reloads when the file's mtime / size changes. Only played minutes are kept (a DNP row is nobody's rotation)."""
    p = Path(store_dir) / f"players_{season}.json"
    try:
        st = p.stat()
    except OSError:
        return None
    key = (str(p), st.st_mtime, st.st_size)
    if _STATE.get("key") == key:
        return _STATE["v"]
    raw = json.loads(p.read_text())  # ledger-read-ok: one season's player box store (~4 MB), parsed once per file change and reduced below
    by_team: dict = {}
    for g in (raw.get("games") or {}).values():
        try:
            start = parse_ts(g["start_time_utc"])
        except Exception:  # noqa: BLE001 - a game with no usable start is not a previous game
            continue
        per_team: dict = {}
        for r in g.get("rows") or ():
            if r.get("dnp") or not (r.get("minutes") or 0) > 0:
                continue
            per_team.setdefault(r["team"], {})[str(r["player_id"])] = (str(r.get("name", "")), float(r["minutes"]))
        for team in {r["team"] for r in g.get("rows") or ()}:
            by_team.setdefault(team, []).append((start, per_team.get(team, {})))
    for v in by_team.values():
        v.sort(key=lambda t: t[0])
    del raw
    _STATE.clear()
    _STATE.update(key=key, v=by_team)
    return by_team


def _previous(by_team: dict, team: str, row_ts):
    cutoff = row_ts - timedelta(hours=FINISHED_AFTER_H)
    return [g for g in by_team.get(team, ()) if g[0] <= cutoff]


def rotation(by_team: dict, team: str, row_ts) -> Optional[list]:
    """[(espn_id, name, mean_minutes)] for the team's expected rotation, or None (fewer than MIN_PRIOR_GAMES previous games)."""
    prev = _previous(by_team, team, row_ts)[-LAST_N:]
    if len(prev) < MIN_PRIOR_GAMES:
        return None
    tot: dict = {}
    for _s, players in prev:
        for pid, (name, mins) in players.items():
            t = tot.setdefault(pid, [name, 0.0])
            t[1] += mins
    ranked = sorted(((pid, nm, m / len(prev)) for pid, (nm, m) in tot.items()), key=lambda x: (-x[2], x[0]))
    return ranked[:TOP_ROT]


def _seen_players(by_team: dict, team: str, row_ts) -> dict:
    """{espn_id: name} of everyone who played for the team in a previous game this season (prop-player resolution)."""
    out: dict = {}
    for _s, players in _previous(by_team, team, row_ts):
        for pid, (name, _m) in players.items():
            out[pid] = name
    return out


def _norm(name: str) -> str:
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name   # the key the PAM name_map was built with
    return norm_name(name)


def _prop_player(ticker: str, by_team: dict, row_ts):
    """(team, espn_id, name) for a prop market ticker KXNBAPTS-26DEC05NYKBOS-NYKJBRUNSON11-25, or (team|None, None, None)."""
    parts = str(ticker or "").split("-")
    m = _PLAYER.match(parts[2]) if len(parts) >= 3 else None
    if not m:
        return None, None, None
    team, ini, sur = m.group(1), m.group(2), m.group(3)
    hits = [(pid, nm) for pid, nm in _seen_players(by_team, team, row_ts).items() if _initial(nm) == ini and _norm_surname(nm) == sur]
    return (team, hits[0][0], hits[0][1]) if len(hits) == 1 else (team, None, None)


def _context(row: dict, store: Optional[str]):
    """(by_team, home, away, row_ts) for an NBA row on a registered series, else None. Never touches the store for anything else."""
    if str(row.get("sport", "")).upper() != "NBA":
        return None
    series = str(row.get("event_ticker", "")).split("-")[0]
    if series not in ps.PAM_CELLS["NBA"] and series not in asp.ARCHIVE_CELLS["NBA"]:
        return None
    ts = parse_ts(row["ts_utc"])
    by_team = _load(store or nba_store_dir(), season_file_label(ts))
    ah = nba_game_teams(str(row.get("event_ticker") or ""))
    if by_team is None or ah is None:
        return {"by_team": None, "home": None, "away": None, "ts": ts}
    return {"by_team": by_team, "away": ah[0], "home": ah[1], "ts": ts}


def nba_pam_inputs(row: dict, store: Optional[str] = None, name_map: Optional[dict] = None, engine=None) -> Optional[dict]:
    """PAM inputs ({"home", "away", "player", "opp"}) for an NBA row, else None. ``store`` / ``name_map`` / ``engine`` are test injection
    points (store directory; the name map; a stand-in whose truthiness lifts the flag gate)."""
    try:
        if engine is None and not ps.enabled():
            return None                                   # flag off: the store is never touched
        c = _context(row, store)
        if c is None or str(row.get("event_ticker", "")).split("-")[0] not in ps.PAM_CELLS["NBA"]:
            return None
        empty = {"home": None, "away": None, "player": None, "opp": None}
        if c["by_team"] is None:
            return empty
        nm = name_map if name_map is not None else _name_map()

        def ids(team):
            rot = rotation(c["by_team"], team, c["ts"])
            return None if rot is None else [(nm[_norm(n)], m) for _p, n, m in rot if _norm(n) in nm]
        home, away = ids(c["home"]), ids(c["away"])
        out = {"home": home, "away": away, "player": None, "opp": None}
        team, pid, pname = _prop_player(row.get("market_ticker"), c["by_team"], c["ts"])
        if team is not None:
            out["player"] = nm.get(_norm(pname)) if pname is not None else None
            out["opp"] = away if team == c["home"] else home if team == c["away"] else None   # the ticker's team is enough for the defenders faced
        return out
    except Exception:  # noqa: BLE001 - a provider never blocks a shadow row; no inputs = an explicit unknown leaf
        return None


def nba_archive_inputs(row: dict, store: Optional[str] = None, engine=None) -> Optional[dict]:
    """Archive inputs ({"home", "away", "opp"}: (name, minutes) lists) for an NBA row, else None. ``opp`` = the defenders a prop's player faces."""
    try:
        if engine is None and not asp.enabled():
            return None
        c = _context(row, store)
        if c is None or str(row.get("event_ticker", "")).split("-")[0] not in asp.ARCHIVE_CELLS["NBA"]:
            return None
        if c["by_team"] is None:
            return {"home": None, "away": None, "opp": None}

        def names(team):
            rot = rotation(c["by_team"], team, c["ts"])
            return None if rot is None else [(n, m) for _p, n, m in rot]
        home, away = names(c["home"]), names(c["away"])
        team, _pid, _pname = _prop_player(row.get("market_ticker"), c["by_team"], c["ts"])
        opp = (away if team == c["home"] else home if team == c["away"] else None) if team is not None else None
        return {"home": home, "away": away, "opp": opp}
    except Exception:  # noqa: BLE001
        return None


# ---------------------------------------------------------------------------------------------------------------- W143.4: S7 rotation-out input
def nba_injury_dir() -> str:
    return os.environ.get("NBA_INJURY_DIR") or str(Path(__file__).resolve().parents[3] / "data" / "raw" / "nba_injury")


def _cache_only(_url: str) -> bytes:
    raise OSError("S7 reads the injury-report cache only: a routing process never calls the league's server")


def nba_rotation_inputs(row: dict, store: Optional[str] = None, injury_dir: Optional[str] = None, engine=None) -> Optional[dict]:
    """S7 input for ``nba_depth.rotation_out_leaves``: {"home": [names Out], "away": [...], "slot_utc": iso} or None.

    For each team, the top ``nba_depth.TOP_ROT_OUT`` players of the EXPECTED rotation (this module's ``rotation``: mean minutes over the
    last ``LAST_N`` previous games) whose ``norm_name`` the league's injury report lists as ``Out`` at the latest slot
    <= min(row ts, tip - 4 h) (``InjurySnapshots.snapshot``, cached files only, never the network). A side is None (unknown) when its
    rotation is None (< ``MIN_PRIOR_GAMES``), the tip is not in the vendored schedule, or no readable report exists; an EMPTY report is
    unknown too (a parse failure and "nobody listed" look the same, and the first is not a leaf). Reached only when a store-backed split
    switch is on (PM_PAM_SPLITS / PM_ARCHIVE_SPLITS): the same store load the box's memory gate covers. Never raises, never prices."""
    try:
        if engine is None and not (ps.enabled() or asp.enabled()):
            return None                                   # flags off: neither the store nor the injury cache is touched
        if str(row.get("sport", "")).upper() != "NBA":
            return None
        from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots, norm_name
        from prediction_market_bot.decision_trees.filters import nba_depth as nd

        ts = parse_ts(row["ts_utc"])
        ah = nba_game_teams(str(row.get("event_ticker") or ""))
        by_team = _load(store or nba_store_dir(), season_file_label(ts))
        idx = nd._schedule_index(ts)
        if ah is None or by_team is None or not idx:
            return None
        away, home = ah
        g = nd.schedule_game(idx, home, away, ts)
        if g is None:
            return None
        snap, _label, slot = InjurySnapshots(Path(injury_dir or nba_injury_dir()), fetch=_cache_only).snapshot(g[0], ts)
        if not snap:                                       # no slot published yet at row time, or an empty parse
            return None
        out: dict = {"slot_utc": slot.isoformat()}
        for side, team in (("home", home), ("away", away)):
            rot = rotation(by_team, team, ts)
            out[side] = None if rot is None else [n for _p, n, _m in rot[:nd.TOP_ROT_OUT] if snap.get(norm_name(n)) == nd.OUT_STATUS]
        return out
    except Exception:  # noqa: BLE001 - a provider never blocks a shadow row; no input = explicit unknown leaves
        return None
