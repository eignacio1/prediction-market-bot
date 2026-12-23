#!/usr/bin/env python3
"""W171.1: the forward look ledger. One row per live hypothesis (``proof_scoreboard.live_rows``) with its recorder, ledger, newest row,
nights covered, n so far (distinct games), projected n at season end and ONE state. Read-only. It never reads or prints a price,
probability, outcome or score: a row contributes its timestamps, market type and event id; ``y`` is tested for presence only.

States, first match wins: RED-UNREAD (a release manifest whose cell and look are not in 04_EXECUTION/LOOKS_READ.json) · NO-RECORDER
(nothing installed writes its rows) · RED-SILENT (games in the last 3 days, no row) · RED-PAST (look date passed, n short) ·
UNREACHABLE (projected n at season end under n needed) · PER-LEAF (the need is games in ONE leaf, and this file counts only all games:
enough games overall does not show the leaf gets there) · OK.

Streaming: every ledger is read one line at a time. Python 3.9-safe.

  PYTHONPATH=src python3 scripts/forward_look_ledger.py [--repo DIR] [--today YYYY-MM-DD] [--json]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
import proof_scoreboard as ps  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.pregame_shadow import silent_arms as sa  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

ET = ZoneInfo("America/New_York")
STATES = ("RED-UNREAD", "RED-SILENT", "RED-PAST", "NO-RECORDER", "UNREACHABLE", "PER-LEAF", "OK")
SILENT_DAYS = 3
RATE_DAYS, MIN_RATE_DAYS = 14, 7
# Regular season: (first day, last day, total games, playoff games at most). The ceiling is used only where no ledger rate exists.
SEASONS = {"NFL": (date(2026, 9, 10), date(2027, 1, 10), 272, 13), "NBA": (date(2026, 10, 20), date(2027, 4, 11), 1230, 105),
           "NHL": (date(2026, 10, 6), date(2027, 4, 17), 1312, 105), "MLB": (date(2027, 3, 25), date(2027, 9, 30), 2430, 53)}

# Ledgers: (directory, file pattern); the directory's settled/ child is read too.
GAMES = (("exp_output/PREGAME_SHADOW", "*_T*.jsonl"), ("data/shadow/nhl", "NHL_*.jsonl"))   # NHL writes to its own folder (GG-2169)
SPORT_LABELS = {"NBAENG": "NBA", "NBAMIN": "NBA"}   # writers that label rows by engine, not sport
NFL_JOB, NBA_JOB, NHL_JOB = "run_pregame_shadow.py", "run_nba_pregame_shadow.py", "run_nhl_shadow_staked.py"
MLB_JOB = "run_mlb_pregame_shadow.py"
GAME_JOBS = {"NFL": NFL_JOB, "NBA": NBA_JOB, "NHL": NHL_JOB, "MLB": MLB_JOB}


def rec(sports, ledger=None, job=None, types=None, since=None, need=None, look=None, wait=None, demand=None):
    """``need`` = games needed (int) where the pre-registration states one; ``look`` = ISO date of the next look; ``wait`` = the switch or
    install a recorder waits on (set = no rows are expected yet); ``demand`` = sports whose games the silence test uses (default sports)."""
    return dict(sports=sports, ledger=ledger, job=job, types=types, since=since, need=need, look=look, wait=wait, demand=demand or sports)


def games(sports, types=None, since=None, need=None, look=None):
    return rec(sports, GAMES, tuple(GAME_JOBS[s] for s in sports if s in GAME_JOBS), types, since, need, look)


ALL3 = ("NFL", "NBA", "NHL")
FWD = (("logs/ride_board", "decisions*.jsonl"), ("logs/arm_orders", "orders.jsonl"))   # decisions.jsonl, or one file per UTC day (W171.3)
NFL_INPLAY = (("data/shadow/nfl_inplay", "[!p]*.jsonl"),)
NHL_INPLAY = (("data/shadow/nhl_inplay", "*.jsonl"),)
COMBO = "exp_output/COMBO_SHADOW"
EXP047 = (("exp_output/PREGAME_SHADOW_EXP047", "*.jsonl"),)

RECORDERS = {
    "H-ROUTER-2": games(ALL3, look=None),
    "H-POOLED-1": games(ALL3, ("NFL_SPREAD", "NBA_SPREAD", "NHL_PUCK_LINE"), "2026-12-14", 587),
    "EXP-W117.1": rec(ALL3, FWD, ("run_ride_board.py",), since="2026-11-18"),
    "EXP-W119.3": rec(ALL3, FWD, ("run_ride_board.py",), since="2026-11-18"),
    "H-EXEC-4": rec(ALL3, FWD, ("run_ride_board.py",), since="2026-11-20"),
    "H-EXEC-5": rec(ALL3, wait="the H-EXEC-5 challenger (OFF)"),
    "H-DEPTH-NBA-S1..S5": games(("NBA",), None, "2026-11-10", 238, "2027-05-22"),
    "H-DEPTH-NBA-S6": games(("NBA",), None, "2026-12-04", None, "2027-01-15"),
    "H-DEPTH-NBA-S7": rec(("NBA",), wait="the splits flag (OFF)", look="2027-01-15"),
    "EXP-NBAMATCHUP-001": rec(("NBA",), wait="the matchup flag (OFF)", need=238, look="2027-03-01"),
    "H-DEPTH-NHL-1": games(("NHL",), None, "2026-11-06", 370),
    "H-INPLAY-NHL-1": rec(("NHL",), NHL_INPLAY, ("nhl_inplay_shadow.py",), need=40),
    "EXP-NHLINPLAY-003": rec(("NHL",), wait="PM_NHL_INPLAY_FLOW (OFF)", need=40),
    "H-INPLAY-NFL-1": rec(("NFL",), NFL_INPLAY, ("run_nfl_inplay_shadow.py",), need=40, look="2026-12-15", since="2026-11-06"),
    "EXP-NHLINPLAY-002": rec(("NHL",), (("data/shadow/nhl_inplay", "*_T5.jsonl"),), ("nhl_inplay_shadow.py",), need=40, since="2026-12-05"),
    "EXP-NFLINPLAY-003": rec(("NFL",), wait="PM_NFL_INPLAY_ARITH_SOURCE=apisports (OFF)", need=40),
    "H-INPLAY-NFL-2": rec(("NFL",), wait="PM_NFL_INPLAY_SOURCE=apisports / PM_NFL_INPLAY_TIMER", need=40),
    "EXP-NFLCOMBO-001": rec(("NFL",), ((COMBO, "NFL_SAME_GAME_COMBO*.jsonl"),), ("nfl_combo_shadow.py",), need=40),
    "EXP-NFLCOMBO-002": rec(("NFL",), ((COMBO, "NFL_SAME_GAME_COMBO*.jsonl"),), ("nfl_combo_shadow.py",), need=40),
    "EXP-NFLCOMBO-003": rec(("NFL",), ((COMBO, "NFL_MULTI*.jsonl"),), ("nfl_multigame_combo_shadow.py",), need=40),
    "EXP-NBACOMBO-002": rec(("NBA",), ((COMBO, "NBA_SAME_GAME*.jsonl"),), ("nba_combo_shadow.py",), since="2026-12-04", need=40),
    "EXP-NBAMULTI-001": rec(("NBA",), wait="PM_MULTIGAME_COMBO (OFF)"),
    "EXP-NBAPROPS-001": rec(("NBA",), EXP047, ("run_nba_engine_props_shadow.py",), since="2026-11-20"),
    "H-PROPS-SHAPE-1": rec(("NBA",), wait="props_shape_orders_install (built OFF 12-21)", need=184),
    "H-DEPTH-PAM-4": games(("NBA",)),
    "H-DEPTH-PAM-5": games(("NBA",), None, "2026-11-28", 1100),
    "H-DEPTH-PAM-6": games(("NFL",)),
    "H-DEPTH-PAM-7": games(("NBA",), None, "2026-12-01", 1073),
    "H-DEPTH-PAM-8": games(("NHL",), None, "2026-11-30", 1073),
    "H-DEPTH-NFL-COV-1": games(("NFL",), None, "2026-12-04", 1073),
    "H-DEPTH-PAM-WR-1": games(("NFL",), None, "2026-12-05", 1073),
    "H-DEPTH-ARCH-1": games(("NBA",), None, "2026-12-01", 1073),
    "H-DEPTH-NFL-1": games(("NFL",), None, "2026-11-06"),
    "EXP-NFLD1-001": rec(("NFL",), wait="PM_NFL_ENGINE_V3 (OFF)", need=595),
    "EXP-POTEVID-001": rec(ALL3, wait="PM_POT_OF_GOLD (OFF)", need=30),
    "EXP-041": games(("NFL",), None, "2026-10-22", 500),
    "EXP-045": games(("NBA",), ("NBA_SPREAD", "NBA_GAME_TOTAL", "NBA_TEAM_TOTAL"), "2026-10-20", 165, "2027-01-12"),
    "EXP-047": rec(("NBA",), EXP047, ("run_nba_engine_props_shadow.py",), since="2026-11-10"),
    "MLB-2027": games(("MLB",)),
    "EXP-MLBENGINE-SPLIT-2027": games(("MLB",), since="2027-03-01", look="2027-04-13"),
    "EXP-038 (+W111.1 addendum)": games(("NFL", "NBA"), None, "2026-10-02"),
    "EXP-040": rec(("NBA",), (("exp_output/PREGAME_SHADOW_EXP040", "NBAMIN_*.jsonl"),), ("run_nba_pregame_shadow.py",), since="2026-10-12"),
    "EXP-043": games(ALL3, since="2026-10-28", look="2027-01-31"),
    "EXP-044b": rec(("NBA",), (("exp_output/NBA_ENGINE_LIVE_V2", "rows.jsonl"),), ("nba_engine.live_v2",), since="2026-10-28", need=1200,
                    look="2027-01-31"),
    "EXP-044c": rec(("NBA",), (("exp_output/NBA_ENGINE_LIVE_V3", "rows.jsonl"),), ("nba_engine.live_v3",), since="2026-10-30", need=1200,
                    look="2027-01-31"),
    "THIN-MARKET": rec(("NFL",), (("exp_output/KALSHI_HISTORY/thin_capture", "*.jsonl"), ("exp_output/PREGAME_SHADOW_PASSYDS", "*.jsonl")),
                       ("thin_market_depth_capture.py", "passyds_prekickoff_snapshot.py"), since="2026-10-20", need=60),
    "BLEND-TEST": games(("NBA",), None, "2026-12-29", None, "2026-12-29"),
    "EXP-MLBSIM-001": rec(("MLB",), wait="none: a held-out 2026 report, no forward recorder"),
    "W107.3 threshold": rec(("NBA",), (("exp_output/NBA_ENGINE_LIVE_V3", "rows.jsonl"),), ("nba_engine.live_v3",)),
    "NHL-TOTALS": games(("NHL",), ("NHL_GAME_TOTAL",), "2026-11-05"),
    "EXP-W119.1-NHL-GOALIE-ST": games(("NHL",), None, "2026-11-06", 370),
    "LEAF-KEY-FAV-FWD": games(ALL3, None, "2026-12-05"),
    "LEAF-MAP-V2-FWD": games(ALL3, None, "2026-12-04"),
    "LEAF-MAP-V2-FWD / POT": games(ALL3, None, "2026-12-05"),
    "E12": games(("NHL",), ("NHL_GAME_TOTAL", "NHL_MONEYLINE"), "2026-10-06", 2500),
    "E15": games(("MLB",), since="2027-03-01"),
    "R03": games(("MLB",), ("MLB_GAME_TOTAL",), "2027-03-25"),
    "R04": games(("MLB",), since="2027-03-25"),
    "L01": games(("MLB", "NFL"), since="2027-03-25"),
    "L02": games(("MLB",), since="2027-03-25"),
    "X04": rec(("NFL",), FWD, ("run_ride_board.py",), since="2026-11-06"),
    "X05": rec(("NBA",), FWD, ("run_ride_board.py",), since="2026-11-06"),
    "DESK-WHEN": games(ALL3, None, "2026-12-23", None, "2027-01-05"),
    "H-DESK-LATE-1": games(("NFL", "NBA"), ("NFL_TEAM_TOTAL", "NBA_TEAM_TOTAL"), "2026-12-23", 229, "2027-01-05"),
    "H-DESK-MID-1": games(ALL3, None, "2026-12-23", 48, "2027-01-05"),
    "H-DESK-LATE-MLB-1": games(("MLB",), None, "2027-03-25", 170, "2027-04-27"),
}

# The pre-registration states these needs per leaf. All games is a ceiling on a leaf's games, so it can prove UNREACHABLE but never OK.
PER_LEAF = {"H-DEPTH-NBA-S1..S5", "EXP-NBAMATCHUP-001", "EXP-NFLD1-001", "H-DEPTH-PAM-7", "H-DEPTH-PAM-8", "H-DEPTH-NFL-COV-1", "H-DEPTH-PAM-WR-1",
            "H-DEPTH-ARCH-1"}


# ── reading ────────────────────────────────────────────────────────────────

def ledger_paths(repo, ledger):
    out = set()
    for d, pattern in ledger:
        for base in (Path(repo) / d, Path(repo) / d / "settled"):
            if base.is_dir():
                out |= {str(p) for p in io_jsonl.ledger_files(base, pattern)} | set(io_jsonl.jsonl_files(base, pattern))
    return sorted(out)


def game_key(event):
    return hashlib.blake2b((event.split("-", 1)[1] if "-" in event else event).encode(), digest_size=8).digest()


def row_games(r):
    """Game hashes of one row. A combo row names its game(s) itself; its own market ticker is not a game."""
    named = r.get("games") or r.get("game")
    if named:
        return [game_key(str(x)) for x in (named if isinstance(named, list) else [named])]
    ev = r.get("event_ticker") or r.get("ticker") or r.get("market_ticker")
    if not isinstance(ev, str):
        return [None]
    return [game_key("-".join(ev.split("-")[:2]))]       # a market ticker's strike suffix is not a second game


def ticker_sport(ticker):
    """The sport a Kalshi series names (order and ride-board rows carry no sport field), else None."""
    m = re.match(r"KX(NFL|NBA|NHL|MLB)", ticker) if isinstance(ticker, str) else None
    return m.group(1) if m else None


def scan_file(path):
    """{(sport, market_type, game hash or None, night ET)} and the newest row time of one ledger. No value field is read."""
    seen, newest = set(), None
    for line in io_jsonl.iter_ledger_lines(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict):
            continue
        t = parse_ts(r.get("ts_utc") or r.get("ts") or r.get("timestamp") or r.get("retrieved_utc") or r.get("logged_at"))
        start = parse_ts(r.get("start_time_utc"))
        if t is None:
            t = start
        if t is None:
            continue
        if newest is None or t > newest:
            newest = t
        night, played = t.astimezone(ET).date(), (start or t).astimezone(ET).date()
        sport = SPORT_LABELS.get(r.get("sport"), r.get("sport")) or ticker_sport(r.get("ticker") or r.get("event_ticker") or r.get("market_ticker"))
        for g in row_games(r):
            seen.add((sport, r.get("market_type"), g, night, played))
    return seen, newest


class Reader:
    """Each ledger file is streamed once however many hypotheses share it."""

    def __init__(self, repo):
        self.repo, self.cache = Path(repo), {}

    def read(self, spec):
        nights, games_, newest = set(), {}, None
        since = date.fromisoformat(spec["since"]) if spec["since"] else date.min
        for path in ledger_paths(self.repo, spec["ledger"]):
            if path not in self.cache:
                self.cache[path] = scan_file(path)
            rows, last = self.cache[path]
            hit = False
            for sport, mtype, g, night, played in rows:
                if sport is not None and sport not in spec["sports"]:
                    continue
                if spec["types"] is not None and mtype not in spec["types"]:
                    continue
                if played < since:
                    continue
                hit = True
                nights.add(night)
                if g is not None:
                    games_[g] = min(played, games_.get(g, played))
            if hit and last is not None and (newest is None or last > newest):
                newest = last
        return nights, games_, newest


def game_starts(repo, sport, now):
    """Scheduled start times, or None when the schedule is unreadable."""
    fns = {"NFL": lambda: sa._nfl_starts(repo), "NBA": lambda: sa._nba_engine_starts(repo),
           "NHL": lambda: sa._nhl_starts(repo, now), "MLB": lambda: sa._mlb_starts(repo)}
    try:
        return fns[sport]() or None
    except Exception:
        return None


def read_looks(path):
    try:
        data = json.loads(Path(path).read_text())  # ledger-read-ok: repo-side list of looks, one short line per released look
    except (OSError, ValueError):
        return []
    return data.get("looks", [])


def unread_looks(repo):
    """['CELL.lookN', ...] released on disk and not recorded as read. A look at or below a read look of the same cell is read."""
    read = {}
    for r in read_looks(Path(repo) / "04_EXECUTION" / "LOOKS_READ.json"):
        read[r["cell"]] = max(int(r["look"]), read.get(r["cell"], 0))
    out = []
    for p in sorted((Path(repo) / "exp_output" / "CALIBRATION" / "release_manifests").glob("*.look*.json")):
        m = re.match(r"(.+)\.look(\d+)\.json$", p.name)
        if m and int(m.group(2)) > read.get(m.group(1), 0):
            out.append("%s.look%s" % (m.group(1), m.group(2)))
    return out


def look_owner(item):
    """The live hypothesis a release manifest belongs to (by the cell's sport prefix)."""
    return {"NFL": "EXP-038 (+W111.1 addendum)", "NFLQB": "EXP-038 (+W111.1 addendum)", "NBA": "EXP-038 (+W111.1 addendum)",
            "NHL": "E12", "MLB": "E15"}.get(item.split("_", 1)[0], "EXP-038 (+W111.1 addendum)")


def installed(repo, job_tokens, crontab, registry):
    """True when a crontab line (box) or, with no crontab, a live RUNTIME_REGISTRY entry runs one of the job tokens."""
    text = crontab if crontab is not None else registry
    return any(re.search(re.escape(tok) + r"(?![\w.])", text) for tok in job_tokens)


def registry_live(repo):
    """The keys and commands of RUNTIME_REGISTRY entries whose status is live (tomllib is absent below Python 3.11)."""
    try:
        text = (Path(repo) / "02_ARCHITECTURE_DESIGN" / "RUNTIME_REGISTRY.toml").read_text()  # ledger-read-ok: repo TOML, hand-written
    except OSError:
        return ""
    return "\n".join(b for b in re.split(r"^\[\[", text, flags=re.M) if re.search(r'^status\s*=\s*"live"', b, re.M))


# ── judgement ──────────────────────────────────────────────────────────────

def ceiling(sports, since, today):
    """Most games that can exist from max(since, today) to season end, pro rata, plus the playoff maximum. today=None
    counts from the start date (no ledger on this machine, so past rows cannot be ruled out)."""
    total = 0
    for s in sports:
        first, last, n, playoffs = SEASONS[s]
        lo = max(first, today or first, date.fromisoformat(since) if since else first)
        total += math.ceil(n * max(0, (last - lo).days + 1) / ((last - first).days + 1)) + playoffs
    return total


def project(spec, games_, today, seen=True):
    """(projected n at season end, how) - trailing-14-day rate where the ledger has 7+ days, else the schedule ceiling."""
    since = date.fromisoformat(spec["since"]) if spec["since"] else None
    in_season = [s for s in spec["sports"] if SEASONS[s][0] <= today <= SEASONS[s][1]]
    window = min(RATE_DAYS, (today - since).days) if since else RATE_DAYS
    n = len(games_)
    if in_season and window >= MIN_RATE_DAYS and games_:
        recent = sum(1 for d in games_.values() if today - timedelta(days=window) <= d < today)
        left = max((SEASONS[s][1] - today).days for s in in_season)
        return n + int(round(recent / window * left)), "rate %dd" % window
    if not seen:
        return ceiling(spec["sports"], spec["since"], None), "ceiling from start, ledger not on this machine"
    past = sum(1 for d in games_.values() if d < today)
    return past + ceiling(spec["sports"], spec["since"], today), "ceiling"


def judge(hid, spec, facts, reader, starts, unread, today, is_installed):
    start, _n, need_text, next_look, _modal = facts
    row = {"id": hid, "sport": "+".join(spec["sports"]) if spec else "?", "start": spec["since"] if spec and spec["since"] else start,
           "need": spec["need"] if spec and spec["need"] is not None else need_text, "next_look": next_look,
           "job": "-", "ledger": "-", "newest": None, "game_nights": None, "row_nights": None, "n": None, "projected": None,
           "projected_by": None, "why": ""}
    if unread:
        row["why"] = "unread: " + ", ".join(unread)
    if spec is None:
        row["state"], row["why"] = ("RED-UNREAD", row["why"]) if unread else ("NO-RECORDER", "no recorder mapped for this hypothesis")
        return row
    row["job"] = ", ".join(spec["job"] or ()) or "-"
    row["ledger"] = ", ".join("%s/%s" % x for x in spec["ledger"] or ()) or "-"
    look = spec["look"]
    dated = None if "epoch" in next_look else re.search(r"\d{4}-\d{2}-\d{2}", next_look)
    look_d = date.fromisoformat(look) if look else (date.fromisoformat(dated.group()) if dated else None)
    if look:
        row["next_look"] = look
    nights, games_, newest = reader.read(spec) if spec["ledger"] else (set(), {}, None)
    since = date.fromisoformat(spec["since"]) if spec["since"] else None
    demand = [t for s in spec["demand"] for t in (starts.get(s) or [])]
    unknown = [s for s in spec["demand"] if starts.get(s) is None]
    demand_dates = [t.astimezone(ET).date() for t in demand]
    row["game_nights"] = len({d for d in demand_dates if d < today and (since is None or d >= since)}) if demand else None
    row["row_nights"] = len({d for d in nights if d < today and (since is None or d >= since)})
    row["newest"] = newest.strftime("%Y-%m-%dT%H:%MZ") if newest else None
    row["n"] = len(games_)
    started = since is None or since <= today
    recent = [d for d in demand_dates if today - timedelta(days=SILENT_DAYS) <= d < today and (since is None or d >= since)]
    need = spec["need"]
    if need is not None:
        row["projected"], row["projected_by"] = project(spec, games_, today,
                                                         bool(spec["ledger"]) and bool(ledger_paths(reader.repo, spec["ledger"])))
    if unread:
        row["state"] = "RED-UNREAD"
    elif spec["wait"] or (not nights and not is_installed(spec["job"] or ())):
        row["state"], row["why"] = "NO-RECORDER", "waits on " + (spec["wait"] or "installing " + row["job"])
    elif started and recent and not any(d >= min(recent) for d in nights):
        row["state"], row["why"] = "RED-SILENT", "games on %s, newest row %s" % (max(recent).isoformat(), row["newest"] or "none")
        if look_d and look_d < today:
            row["why"] += "; look %s passed" % look_d
    elif look_d and look_d < today and (need is None or len(games_) < need):
        row["state"], row["why"] = "RED-PAST", "look %s passed, n=%d, needed %s" % (look_d, len(games_), need if need is not None else "unknown")
    elif need is not None and row["projected"] < need:
        row["state"], row["why"] = "UNREACHABLE", "projected %d (%s) < needed %d" % (row["projected"], row["projected_by"], need)
    elif hid in PER_LEAF:
        row["state"], row["why"] = "PER-LEAF", "projected %s games over ALL leaves; needs %s in one" % (row["projected"], need)
    else:
        row["state"] = "OK"
    if unknown and row["state"] == "OK":
        row["why"] = "schedule unreadable for %s: silence not checked" % ", ".join(unknown)
    return row


def build(repo, now, crontab=None):
    repo, today = Path(repo), now.astimezone(ET).date()
    doctrine = repo / ps.DOCTRINE.relative_to(ps.REPO)
    live = ps.live_rows(ps.parse((doctrine if doctrine.exists() else ps.DOCTRINE).read_text()))  # ledger-read-ok: markdown
    reader, registry = Reader(repo), registry_live(repo)
    starts = {s: game_starts(repo, s, now) for s in SEASONS}
    unread = {}
    for item in unread_looks(repo):
        unread.setdefault(look_owner(item), []).append(item)
    out = []
    for r in live:
        out.append(judge(r["id"], RECORDERS.get(r["id"]), ps.row_facts(r, {}), reader, starts, unread.pop(r["id"], []), today,
                         lambda tokens: installed(repo, tokens, crontab, registry)))
    for owner, items in unread.items():       # a release whose hypothesis is no longer listed live still turns red
        out.append(judge(owner, None, (ps.NA,) * 5, reader, starts, items, today, lambda tokens: False))
    return sorted(out, key=lambda r: (STATES.index(r["state"]), r["id"]))


def render(rows, today):
    head = ["state", "id", "sport", "start", "need", "next look", "job", "ledger", "newest row", "game nights", "row nights", "n",
            "projected", "why"]
    keys = ["state", "id", "sport", "start", "need", "next_look", "job", "ledger", "newest", "game_nights", "row_nights", "n",
            "projected", "why"]
    out = ["# Forward look ledger, %s" % today, "Games are counted; no price, probability, outcome or score is read.", "",
           "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join("-" if r[k] is None else str(r[k]).replace("|", "/") for k in keys) + " |")
    out += ["", "Counts: " + " · ".join("%s %d" % (s, sum(1 for r in rows if r["state"] == s)) for s in STATES) + " · total %d" % len(rows)
            + " · silence unchecked (schedule unreadable) %d" % sum(1 for r in rows if "silence not checked" in r["why"])]
    return "\n".join(out)


def _rss_mb():
    import resource
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / (1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0), 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument("--today", help="YYYY-MM-DD (tests and replays)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.combine(date.fromisoformat(a.today), time(12), ET) if a.today else datetime.now(timezone.utc)
    import running_inventory_read
    crontab = running_inventory_read.box_crontab() if Path(a.repo).resolve() == REPO else None
    if crontab is not None and "/opt/prediction-market-bot" not in crontab:
        crontab = None                              # this machine's own crontab says nothing about the box
    rows = build(a.repo, now, crontab)
    print(json.dumps(rows) if a.json else render(rows, now.astimezone(ET).date()))
    print("installed checked against: %s · peak RSS MB %.1f" % ("box crontab" if crontab is not None else "RUNTIME_REGISTRY live entries",
                                                             _rss_mb()), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
