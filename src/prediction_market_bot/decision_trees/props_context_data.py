"""W176.4: build ``props_context`` inputs from the box's own files and answer one ticker (12_EXPLORATORY/nba_props_path/SPEC.md).

Logged only (GG-2079): nothing here prices, sizes or routes. Switch ``PM_PROPS_CONTEXT`` (default OFF). ``context_fn()`` returns None when
OFF, else ``fn(ticker, decided_at) -> dict | None`` that NEVER raises: a failure is an ``{"error": ...}`` value on the row, not a lost row.
One sport's inputs are loaded on first use and kept for the run.

NBA rows also carry ``minutes_role``, ``out`` (team-mates listed Out before the decision), ``vacated_points`` and ``table_shift`` (the
2024-25 share table's expected change for this player's stat, only when a 24%-usage, 24-minute team-mate is out)."""
from __future__ import annotations

import dataclasses as dc
import datetime as dt
import json
import os
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Callable, Optional

from ..archive_intake.nba_refs import TEAM_CODE
from ..board_draws import legs as L
from ..c1_signal_ingestion import nba_injury_reports as I
from ..c1_signal_ingestion.nba_injury_reports import InjurySnapshots, norm_name
from ..c1_signal_ingestion.nba_ingest import kalshi_code
from ..pam.store import PamStore, resolve_as_of
from . import props_context as P
from .pam_splits import MIN_TOP, NBA_FAMILIES

SWITCH = "PM_PROPS_CONTEXT"
ROOT = Path(__file__).resolve().parents[3]
TRAIL, MIN_TRAIL, RECENT = 10, 5, 5
STAR_USG, STAR_MIN = 24.0, 24.0  # the share table was fit on these outs only
STAT_KEY = {"points": "points", "rebounds": "rebounds", "assists": "assists", "threes": "tpa"}


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "true", "on", "yes")


class Unknown(Exception):
    """A named reason why a row has no context."""


def _minutes_role(mins: float) -> str:
    return "starter" if mins >= 28 else "rotation" if mins >= 18 else "bench"


def _season(day: dt.date) -> int:
    return day.year if day.month >= 8 else day.year - 1


def _made_att(s) -> tuple:
    a, b = str(s).split("-")
    return float(a), float(b)


def _no_bet(shift: Optional[float], stat: str) -> dict:
    """The teammate-out leaf's arm (12_EXPLORATORY/nba_props_path/RESULT_W176_4.md): no side. The candidates are logged by name
    against the row's own quote; nothing reads them to order."""
    model = None if shift is None or shift == 0 else "yes" if shift > 0 else "no"
    why = ("teammate-out price test did not clear zero after spread and fee" if stat == "points"
           else "teammate-out price test not run for this stat")
    return {"arm": "NO_BET", "arm_reason": f"{why} (W176.4)",
            "candidate_arms": {"ride": "priced_side", "fade": "other_side", "model": model, "rest": model}}


def _total(played: list, key: str):
    return None if any(r[key] is None for _, r in played) else sum(r[key] for _, r in played)


class NbaContext:
    """``root`` = the repo root on the box: data/raw/nba_props/{box,tips}.json, data/raw/nba_injury (cache only, never fetched),
    qualitative_data/{pam_pit, archive_vendor/snapshots/live/nba}."""

    def __init__(self, root: Path = ROOT) -> None:
        root = Path(root)
        store = root / "data" / "raw" / "nba_props" / "box.json"
        if not store.exists():
            raise Unknown("no_nba_box_store")
        raw = json.loads(store.read_text())  # ledger-read-ok: the props runner's box store, the file it parses whole every run
        self.tips = {}
        tp = store.with_name("tips.json")
        for k, v in (json.loads(tp.read_text()) if tp.exists() else {}).items():  # ledger-read-ok: the box store's tip times, a small file
            ds, a, b = k.split("|")
            self.tips[(ds, frozenset((a, b)))] = P._stamp(v)
        self.muse = root / "qualitative_data" / "archive_vendor" / "snapshots" / "live" / "nba"
        pam_root = root / "qualitative_data" / "pam_pit"
        nm = pam_root / "nba" / "name_map.json"
        name_map = json.loads(nm.read_text()) if nm.exists() else {}  # ledger-read-ok: PAM name map, a small reference file
        pam = [r for r in PamStore(pam_root).load("nba")] if (pam_root / "nba" / "records.jsonl").exists() else []
        self.injuries = InjurySnapshots(root / "data" / "raw" / "nba_injury", fetch=_no_fetch)

        games, lines, self.names = [], [], {}
        self.hist = defaultdict(list)  # (team, pid) -> [(start, row)] oldest first
        for gid, g in raw.items():
            hdr = {kalshi_code(h.split(":")[0]): (h.split(":")[1], float(h.split(":")[2])) for h in g["hdr"]}
            home = next(c for c, v in hdr.items() if v[0] == "home")
            away = next(c for c in hdr if c != home)
            day = dt.date.fromisoformat(g["date"])
            start = dt.datetime.combine(day, dt.time(23, 0), dt.timezone.utc)  # a past game: any evening time orders it
            games.append(P.Game(gid, start, home, away, hdr[home][1], hdr[away][1]))
            for t in g["box"]["players"]:
                code = kalshi_code(t["team"]["abbreviation"])
                keys = t["statistics"][0]["keys"]
                ix = {k: i for i, k in enumerate(keys)}
                played = []
                for a in t["statistics"][0]["athletes"]:
                    st = a.get("stats") or []
                    try:
                        mins = 0.0 if a.get("didNotPlay") or not st else float(st[ix["minutes"]])
                    except ValueError:
                        mins = 0.0
                    if mins <= 0:
                        continue
                    pid = norm_name(a["athlete"]["displayName"])
                    self.names[pid] = a["athlete"]["displayName"]
                    use = fga = None
                    try:
                        fga = _made_att(st[ix["fieldGoalsMade-fieldGoalsAttempted"]])[1]
                        use = (_made_att(st[ix["fieldGoalsMade-fieldGoalsAttempted"]])[1]
                               + 0.44 * _made_att(st[ix["freeThrowsMade-freeThrowsAttempted"]])[1] + float(st[ix["turnovers"]]))
                    except (KeyError, ValueError):
                        pass  # games appended from the API-NBA source (nba_apisports.KEYS) carry no free throws or turnovers
                    made, tried = _made_att(st[ix["threePointFieldGoalsMade-threePointFieldGoalsAttempted"]])
                    played.append((pid, {"min": mins, "points": float(st[ix["points"]]), "rebounds": float(st[ix["rebounds"]]),
                                         "assists": float(st[ix["assists"]]), "threes": made, "tpa": tried, "use": use, "fga": fga}))
                tm = sum(r["min"] for _, r in played)
                tu, tf = _total(played, "use"), _total(played, "fga")
                for pid, r in played:
                    self.hist[(code, pid)].append((start, dict(r, team_min=tm, team_use=tu, team_fga=tf)))
                    lines.append(P.Line(gid, code, pid, r["points"], r["min"]))
        for v in self.hist.values():
            v.sort(key=lambda x: x[0])
        # PAM records are keyed by the league's player id; this store is keyed by name.
        by_id = defaultdict(list)
        for r in pam:
            by_id[str(r.player_id)].append(r)
        self.pam_by_name = {pid: [dc.replace(r, player_id=pid) for r in by_id[str(name_map[pid])]]
                            for pid in self.names if str(name_map.get(pid)) in by_id}
        self.data = P.SportData("nba", games, lines, self.names, ())
        self.data.by_pid = self.pam_by_name

    def _trail(self, team: str, pid: str, cutoff: dt.datetime, season: int) -> Optional[dict]:
        h = [r for s, r in self.hist.get((team, pid), ()) if s <= cutoff and P.season_of(s) == season][-TRAIL:]
        if len(h) < MIN_TRAIL:
            return None
        n = len(h)
        out = {k: sum(r[k] for r in h) / n for k in ("min", "points", "rebounds", "assists", "tpa")}
        out["usg"], out["usg_basis"] = None, None
        # full = FGA + 0.44 FTA + TOV (the share table's); shots = FGA only (91% of the same outs, results_usg_basis.json)
        for basis, k, tk in (("full", "use", "team_use"), ("shots", "fga", "team_fga")):
            if all(r[tk] is not None for r in h):
                use, mins = sum(r[k] for r in h), sum(r["min"] for r in h)
                out["usg"] = 100 * use * (sum(r["team_min"] for r in h) / 5) / max(mins * sum(r[tk] for r in h), 1e-9)
                out["usg_basis"] = basis
                break
        return out

    def _listed_out(self, team: str, day: str, tip: dt.datetime, decided_at: dt.datetime, roster: set) -> tuple:
        """(set of team-mate pids listed Out, None) from sources written before ``decided_at``, or (None, reason)."""
        out, covered = set(), False
        snap = self._report(tip, decided_at)
        if snap:
            hit = {n: s for n, s in snap.items() if n in roster}
            covered |= bool(hit)  # the report carries no team: a team counts as reported only when one of its players is on it
            out |= {n for n, s in hit.items() if s == "Out"}
        latest = None
        rows = []
        for at, r in P._lineup_rows(str(self.muse)) if self.muse.is_dir() else ():
            if at < decided_at and r.get("game_date") == day and TEAM_CODE.get(r.get("team")) == team:
                latest = at if latest is None or at > latest else latest
                rows.append((at, r))
        for at, r in rows:
            if at == latest:
                covered = True
                if str(r.get("status")).lower() == "out":
                    out.add(norm_name(r.get("player", "")))
        report = {}  # the Muse injury family, one row per player: the latest row before the decision wins
        for f in sorted(self.muse.glob("injuries-*.jsonl")):
            for line in f.read_text().splitlines():  # ledger-read-ok: repo-tracked Muse snapshot, capped at 1 MB a file
                r = json.loads(line) if line.strip() else {}
                at = P._stamp(r.get("report_at_utc"))
                if at and at < decided_at and decided_at - at <= P.MUSE_MAX_AGE and TEAM_CODE.get(r.get("team")) == team:
                    pid = norm_name(r.get("player", ""))
                    if pid not in report or at >= report[pid][0]:
                        report[pid] = (at, str(r.get("status")).lower())
        covered |= bool(report)
        out |= {p for p, (_, status) in report.items() if status == "out"}
        if not covered:
            return None, "team_not_in_report_or_lineups"
        return out, None

    def _report(self, tip: dt.datetime, decided_at: dt.datetime) -> Optional[dict]:
        """The latest cached official report on the game's ET date whose slot is at or before the decision and the tip. Not
        ``InjurySnapshots.snapshot``, which stops 4 hours before tip for the engine: a log of what was public needs late news."""
        d, limit = I.et_date(tip), min(decided_at, tip)
        for h, ap in reversed(I.SLOTS):
            hh, mm = I.slot_key(h, ap).split(":")
            if I.et_midnight_utc(d) + dt.timedelta(hours=int(hh), minutes=int(mm)) <= limit:
                snap = self.injuries._slot(d, h, ap)
                if snap is not None:
                    return snap
        return None

    def context(self, leg, decided_at: dt.datetime) -> dict:
        day = L_date(leg.game_key)
        tip = self.tips.get((day.isoformat(), frozenset((leg.away, leg.home))))
        if tip is None:
            raise Unknown("no_tip")
        team, opp = leg.team, leg.away if leg.team == leg.home else leg.home
        initial, surname = leg.player[:1], leg.player[1:]
        got = P.props_context(f"{initial} {surname}", team, opp, tip, decided_at, self.data)
        pid, season, cutoff = got["pid"], _season(day), min(decided_at, tip) - P.KNOWN_AFTER
        recent = self.data.team_games(team, season, cutoff)[-RECENT:]
        seen = {x.pid for g in recent for x in self.data.by_game.get(g.gid, ()) if x.team == team}
        roster = {p for (t, p) in self.hist if t == team}
        trail = {p: tr for p in seen if (tr := self._trail(team, p, cutoff, season))}
        mine = trail.get(pid)
        got["minutes_role"] = _minutes_role(mine["min"]) if mine else None
        listed, why = self._listed_out(team, day.isoformat(), tip, decided_at, roster)
        got["out"], got["vacated_points"], got["table_shift"], got["star_out"] = None, None, None, None
        got["usg_basis"] = (None if not trail else "shots" if any(t["usg_basis"] != "full" for t in trail.values()) else "full")
        if listed is None:
            got["mate_out"] = P.UNKNOWN
            got["why"]["mate_out"] = why
            return got
        listed = listed - {pid}
        got["out"] = sorted(self.names.get(p, p) for p in listed)
        games = self.data.team_games(team, season, cutoff)
        scored, mins = P._totals(self.data, games, team)
        key = (P._top(scored) | P._top(mins)) - {pid}
        if key:
            got["mate_out"] = "key_out" if key & listed else "full"
            got["why"].pop("mate_out", None)
        else:
            got["mate_out"] = P.UNKNOWN
            got["why"]["mate_out"] = "no_team_history"
        got["vacated_points"] = round(sum(trail[p]["points"] for p in listed if p in trail), 2)
        got["table_shift"] = self._shift(leg.stat, pid, mine, got["minutes_role"], trail, listed, day)
        got["star_out"] = any((trail[p]["usg"] or 0) >= STAR_USG and trail[p]["min"] >= STAR_MIN for p in listed if p in trail)
        if got["mate_out"] == "key_out" or got["star_out"]:  # the price test's definition is star_out; the leaf's is key_out
            got.update(_no_bet(got["table_shift"], leg.stat))
        return got

    def _shift(self, stat, pid, mine, role, trail: dict, listed: set, day: dt.date) -> Optional[float]:
        stars = [p for p in listed if p in trail and (trail[p]["usg"] or 0) >= STAR_USG and trail[p]["min"] >= STAR_MIN]
        if not mine or not stars or stat not in STAT_KEY:
            return None
        table = _share_table()["stats"][stat]
        r = resolve_as_of(self.pam_by_name.get(pid, []), "nba", pid, day, known_at=day)
        fam = "unknown"
        if r is not None:
            top = max(r.archetypes, key=lambda a: a.weight)
            fam = NBA_FAMILIES.get(top.id, "unknown") if top.weight >= MIN_TOP else "unknown"
        cell = table["cells"].get(f"{fam}|{role}", table)
        w = STAT_KEY[stat]
        active = sum(t[w] for p, t in trail.items() if p not in listed)
        if active <= 0:
            return None
        x = mine[w] * sum(trail[p][w] for p in stars) / active
        return round(cell["drift"] + cell["k"] * x, 3)


def L_date(game_key: str) -> dt.date:
    """``NBA:26NOV09NOPGSW`` -> 2026-11-09."""
    return dt.datetime.strptime(game_key.split(":", 1)[1][:7], "%y%b%d").date()


def _no_fetch(url: str) -> bytes:
    raise OSError("cache only")


@lru_cache(maxsize=1)
def _share_table() -> dict:
    return json.loads((ROOT / "12_EXPLORATORY" / "nba_props_path" / "SHARE_TABLE.json").read_text())


class NflContext:
    """exp_output/NFL/cache_w47/schedule_extended.parquet + exp_output/NFL_EVENTS/raw/{pbp,rosters}; current and prior season."""

    def __init__(self, root: Path = ROOT) -> None:
        import pandas as pd

        root = Path(root)
        sched = root / "exp_output" / "NFL" / "cache_w47" / "schedule_extended.parquet"
        raw = root / "exp_output" / "NFL_EVENTS" / "raw"
        pbp = sorted(raw.glob("pbp/*.parquet"))[-2:]
        rosters = sorted(raw.glob("rosters/*.parquet"))[-2:] or sorted(raw.glob("weekly_rosters/*.parquet"))[-2:]
        if not (sched.exists() and pbp and rosters):
            raise Unknown("no_nfl_pbp_or_roster_store")
        kickoffs, self.upcoming = {}, {}
        for r in pd.read_parquet(sched).itertuples():  # ledger-read-ok: the ~2 MB schedule snapshot the NFL runners read
            if not isinstance(r.gameday, str) or not isinstance(r.gametime, str):
                continue
            ko = pd.Timestamp(f"{r.gameday} {r.gametime}", tz="America/New_York").tz_convert("UTC").to_pydatetime()
            kickoffs[r.game_id] = ko
            self.upcoming[(r.gameday, _jac(r.away_team), _jac(r.home_team))] = ko
        games, lines, names = P.load_nfl(pbp, kickoffs, rosters)
        games = [P.Game(g.gid, g.start, _jac(g.home), _jac(g.away), g.home_score, g.away_score) for g in games]
        lines = [P.Line(x.gid, _jac(x.team), x.pid, x.scored, x.usage) for x in lines]
        muse = root / "qualitative_data" / "archive_vendor" / "snapshots" / "live" / "nfl"
        self.data = P.SportData("nfl", games, lines, names, _pam(root, "nfl"), muse if muse.is_dir() else None)

    def context(self, leg, decided_at: dt.datetime) -> dict:
        return _other(self, leg, decided_at)


class NhlContext:
    """exp_output/NHL_EVENTS (the two newest seasons present)."""

    def __init__(self, root: Path = ROOT) -> None:
        root = Path(root)
        store = root / "exp_output" / "NHL_EVENTS"
        years = sorted(int(f.stem.rsplit("_", 1)[1]) for f in store.glob("games_*.parquet"))
        years = [y for y in years if (store / f"box_players_{y}.parquet").exists() and (store / f"rosters_{y}.parquet").exists()][-2:]
        if not years:
            raise Unknown("no_nhl_store")
        import pandas as pd

        self.upcoming = {}
        for g in pd.read_parquet(store / f"games_{years[-1]}.parquet").itertuples():  # ledger-read-ok: one season's ~1.4k game table
            ko = P._stamp(g.start_time_utc)
            if ko:
                local = (ko - dt.timedelta(hours=8)).date().isoformat()
                self.upcoming[(local, P.NHL_TO_MARKET.get(g.away, g.away), P.NHL_TO_MARKET.get(g.home, g.home))] = ko
        games, lines, names = P.load_nhl(store, years)
        self.data = P.SportData("nhl", games, lines, names, _pam(root, "nhl"))

    def context(self, leg, decided_at: dt.datetime) -> dict:
        return _other(self, leg, decided_at)


def _jac(team: str) -> str:
    return "JAC" if team == "JAX" else team


def _pam(root: Path, sport: str) -> list:
    f = root / "qualitative_data" / "pam_pit" / sport / "records.jsonl"
    return list(PamStore(root / "qualitative_data" / "pam_pit").load(sport)) if f.exists() else []


def _other(ctx, leg, decided_at: dt.datetime) -> dict:
    day = L_date(leg.game_key)
    tip = ctx.upcoming.get((day.isoformat(), leg.away, leg.home))
    if tip is None:
        raise Unknown("no_tip")
    return P.props_context(f"{leg.player[:1]} {leg.player[1:]}", leg.team, leg.away if leg.team == leg.home else leg.home,
                           tip, decided_at, ctx.data)


LOADERS = {"nba": NbaContext, "nfl": NflContext, "nhl": NhlContext}


def context_fn(root: Path = ROOT, force: bool = False) -> Optional[Callable]:
    """None when the switch is OFF; else ``fn(ticker, decided_at) -> dict | None`` (None = not a player prop of these sports)."""
    if not (force or enabled()):
        return None
    loaded: dict = {}

    def fn(ticker: str, decided_at) -> Optional[dict]:
        try:
            leg = L.parse_ticker(ticker)
            if leg.kind != "player" or leg.sport not in LOADERS:
                return None
            if leg.sport not in loaded:
                try:
                    loaded[leg.sport] = LOADERS[leg.sport](root)
                except Unknown as e:
                    loaded[leg.sport] = e
                except Exception as e:  # noqa: BLE001  (a broken store is a reason on the row, loaded once)
                    loaded[leg.sport] = Unknown(f"load_error:{type(e).__name__}")
            if isinstance(loaded[leg.sport], Unknown):
                return {"error": str(loaded[leg.sport])}
            if isinstance(decided_at, str):
                decided_at = P._stamp(decided_at)
            got = loaded[leg.sport].context(leg, decided_at)
            got.pop("pid", None)
            return got
        except Unknown as e:
            return {"error": str(e)}
        except Exception as e:  # noqa: BLE001  (never a lost row)
            return {"error": f"{type(e).__name__}: {e}"[:120]}

    return fn
