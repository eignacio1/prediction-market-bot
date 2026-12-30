"""NFL: who is listed out before the game (W187.2). One list, read by the margin and the player lines.

A row is one listed man for one team and week: unit, usual share of snaps, status and since when it was public.
Each (week, team) also carries one marker row, so "nobody listed" and "no report yet" are never the same thing.
Sources are nflverse releases: the injury report, snap counts, weekly rosters (status RES = reserve list; checked on
2024 to 2026: nobody on reserve in his first such week played), players and the schedule. A man on reserve is not on
the injury report. LOGGED ONLY and OFF unless PM_NFL_WHO_IS_OUT=on: nothing here moves a price until then.
"""
from __future__ import annotations

import csv
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Optional

FLAG = "PM_NFL_WHO_IS_OUT"
ROOT = Path(__file__).resolve().parents[3]
COMMITTED = ROOT / "data" / "reference" / "nfl_who_is_out.csv"
LIVE = ROOT / "exp_output" / "NFL" / "WHO_IS_OUT" / "list.csv"
MAX_AGE_DAYS = 7
SHARE_MIN, LOOKBACK, MIN_PLAYED, WINDOW_DAYS = 0.40, 6, 3, 400
STARTER_SHARE, STARTER_OF, STARTER_NEED = 0.60, 4, 3
P_QUESTIONABLE_MISSES = 0.2716213647595514     # measured: 12_EXPLORATORY/nfl_rating_180/chosen.json
LISTED = ("Out", "Doubtful", "Questionable")
SURE_OUT = ("Out", "Doubtful", "Reserve")      # the player lines move on these only; Questionable stays in
MARKERS = ("REPORT", "NO_DESIGNATIONS")
POS_UNIT = {"T": "OL", "G": "OL", "C": "OL", "OL": "OL", "OT": "OL", "OG": "OL", "WR": "SK", "TE": "SK", "RB": "SK",
            "FB": "SK", "DE": "DL", "DT": "DL", "NT": "DL", "DL": "DL", "CB": "CB", "LB": "BK", "ILB": "BK",
            "OLB": "BK", "MLB": "BK", "SS": "BK", "FS": "BK", "S": "BK", "DB": "BK", "QB": "QB"}
OFFENCE = ("OL", "SK", "QB")
ALIAS = {"JAC": "JAX", "OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA"}
FIELDS = ("season", "week", "team", "gsis", "man", "unit", "share", "played", "starter", "status", "known_since", "built_utc")


def on() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "on", "true", "yes")


def code(team: str) -> str:
    return ALIAS.get(team, team)


def _s(v) -> str:
    return v if isinstance(v, str) else ""


def _f(v) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return 0.0
    return x if x == x else 0.0


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


# ---------------------------------------------------------------- the build
def build(injuries: Iterable[dict], snaps: Iterable[dict], players: Iterable[dict], rosters: Iterable[dict],
          games: Iterable[dict], seasons: Iterable[int], built: datetime) -> list:
    """Rows for every scheduled (week, team) of ``seasons``. Usual shares use only games before that game day."""
    seasons = set(int(s) for s in seasons)
    day, slots = {}, {}
    for g in games:
        d = _utc(_s(g["gameday"])).date()
        day[g["game_id"]] = d
        if int(_f(g["season"])) in seasons:
            for side in ("home_team", "away_team"):
                slots[(int(_f(g["season"])), int(_f(g["week"])), code(g[side]))] = d
    gsis_of, names = {}, {}
    for p in players:
        if _s(p.get("gsis_id")):
            names[p["gsis_id"]] = _s(p.get("display_name"))
            if _s(p.get("pfr_id")):
                gsis_of[p["pfr_id"]] = p["gsis_id"]
    per_game: dict = {}
    for r in snaps:
        unit, gsis, gid = POS_UNIT.get(_s(r.get("position"))), gsis_of.get(_s(r.get("pfr_player_id"))), r.get("game_id")
        if not unit or not gsis or gid not in day:
            continue
        share = _f(r.get("offense_pct") if unit in OFFENCE else r.get("defense_pct"))
        rec = per_game.setdefault((code(r["team"]), day[gid]), {})
        if share > 0:
            rec[gsis] = (unit, share)
    history: dict = {}
    for (team, d), rec in sorted(per_game.items()):
        history.setdefault(team, []).append((d, rec))
    report: dict = {}
    for r in injuries:
        key = (int(_f(r.get("season"))), int(_f(r.get("week"))), code(_s(r.get("team"))))
        if key not in slots:
            continue
        got = report.setdefault(key, {})
        if _s(r.get("report_status")) in LISTED:
            got[r["gsis_id"]] = (r["report_status"], _s(r.get("full_name")), _s(r.get("position")))
    reserve: dict = {}
    for r in rosters:
        key = (int(_f(r.get("season"))), int(_f(r.get("week"))), code(_s(r.get("team"))))
        if key in slots and _s(r.get("status")) == "RES" and _s(r.get("gsis_id")):
            reserve.setdefault(key, {})[r["gsis_id"]] = ("Reserve", _s(r.get("full_name")), _s(r.get("position")))

    out = []
    for key in sorted(slots):
        season, week, team = key
        d = slots[key]
        hist = [rec for day_, rec in history.get(team, []) if day_ < d and (d - day_).days <= WINDOW_DAYS][-LOOKBACK:]
        since = min(built, datetime(d.year, d.month, d.day, tzinfo=timezone.utc))
        stamp = {"season": season, "week": week, "team": team, "known_since": since.strftime("%Y-%m-%dT%H:%MZ"),
                 "built_utc": built.strftime("%Y-%m-%dT%H:%MZ")}
        listed = {**reserve.get(key, {}), **report.get(key, {})}
        for gsis, (status, name, pos) in sorted(listed.items()):
            seen = [rec[gsis] for rec in hist if gsis in rec]
            unit = seen[-1][0] if seen else POS_UNIT.get(pos, "")
            if not unit:
                continue
            share = sum(s for _, s in seen) / len(seen) if seen else 0.0
            starter = sum(1 for rec in hist[-STARTER_OF:] if gsis in rec and rec[gsis][1] >= STARTER_SHARE) >= STARTER_NEED
            out.append({**stamp, "gsis": gsis, "man": names.get(gsis) or name, "unit": unit, "share": f"{share:.3f}",
                        "played": len(seen), "starter": int(starter), "status": status})
        out.append({**stamp, "gsis": "", "man": "", "unit": "", "share": "", "played": "", "starter": "",
                    "status": "REPORT" if report.get(key) or (key in report and built.date() > d) else "NO_DESIGNATIONS"})
    return out


def read_csv(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as f:  # ledger-read-ok: nflverse release or our own list, not a ledger
        return list(csv.DictReader(f))


def write(rows: list, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


# ---------------------------------------------------------------- the read
def load(paths: Optional[Iterable[Path]] = None) -> list:
    """The newest built of the server's list and the committed one; [] when neither reads."""
    best: list = []
    for p in (paths or (LIVE, COMMITTED)):
        try:
            rows = read_csv(Path(p))
        except OSError:
            continue
        if rows and (not best or rows[0]["built_utc"] > best[0]["built_utc"]):
            best = rows
    return best


def for_team(rows: list, season: int, week: int, team: str, as_of: datetime) -> tuple:
    """(listed men public by ``as_of``, what the list could say). The second is 'ok' or says why it is empty."""
    if not rows:
        return [], "EMPTY: no list"
    built = _utc(rows[0]["built_utc"])
    mine = [r for r in rows if int(r["season"]) == int(season) and int(r["week"]) == int(week) and r["team"] == code(team)]
    men = [r for r in mine if r["status"] not in MARKERS and _utc(r["known_since"]) <= as_of]
    if as_of - built > timedelta(days=MAX_AGE_DAYS):
        return men, f"STALE: list built {rows[0]['built_utc'][:10]}"
    if not mine:
        return men, "EMPTY: week not on the list"
    mark = [r for r in mine if r["status"] in MARKERS and _utc(r["known_since"]) <= as_of]
    if not any(r["status"] == "REPORT" for r in mark):
        return men, "EMPTY: no injury designations yet" + (", reserve only" if men else "")
    return men, "ok"


def units(men: list) -> dict:
    """{unit: usual snap share missing} for the margin: regulars only, the passer has his own term."""
    out: dict = {}
    for r in men:
        share = float(r["share"])
        if r["unit"] == "QB" or int(r["played"]) < MIN_PLAYED or share < SHARE_MIN:
            continue
        out[r["unit"]] = out.get(r["unit"], 0.0) + share * (P_QUESTIONABLE_MISSES if r["status"] == "Questionable" else 1.0)
    return out


def names_out(men: list) -> list:
    """Receivers, backs and tight ends who will not play, for the player lines. Passers go by the named-passer rule."""
    return [r["man"] for r in men if r["unit"] == "SK" and r["status"] in SURE_OUT]


def said(men: list, state: str) -> str:
    """The row stamp: who this price assumed out."""
    who = [f"{r['man']} {r['status']}" for r in men
           if r["unit"] != "QB" and int(r["played"]) >= MIN_PLAYED and float(r["share"]) >= SHARE_MIN]
    return (", ".join(who) or "none") + ("" if state == "ok" else f" [{state}]")


def verdict(rows: list, now: datetime) -> Optional[str]:
    """A RED line for the session scan, or None. In-season only: the caller decides."""
    if not rows:
        return "RED who-is-out list: none on disk"
    if now - _utc(rows[0]["built_utc"]) > timedelta(days=MAX_AGE_DAYS):
        return f"RED who-is-out list: built {rows[0]['built_utc'][:10]}, over {MAX_AGE_DAYS} days old"
    season = max(int(r["season"]) for r in rows)
    weeks = [int(r["week"]) for r in rows if int(r["season"]) == season and r["status"] not in MARKERS
             and _utc(r["known_since"]) <= now]
    due = [int(r["week"]) for r in rows if int(r["season"]) == season and _utc(r["known_since"]) <= now]
    if not weeks or max(weeks) < max(due, default=0):
        return f"RED who-is-out list: week {max(due, default=0)} of {season} has nobody on it"
    return None


# ---------------------------------------------------------------- the server's refresh
REFRESH_HOURS = 6
SWITCHES = ROOT / "deploy" / "board_switches_184.env"
_COLS = {"injuries": ("season", "week", "team", "gsis_id", "full_name", "position", "report_status"),
         "snaps": ("game_id", "team", "pfr_player_id", "position", "offense_pct", "defense_pct"),
         "rosters": ("season", "week", "team", "gsis_id", "full_name", "position", "status"),
         "players": ("gsis_id", "pfr_id", "display_name")}


def wanted(switches: Path = SWITCHES) -> bool:
    """The list is read by the second price (its switches file) or by this process's own switch."""
    if on():
        return True
    try:
        lines = Path(switches).read_text(encoding="utf-8").splitlines()  # ledger-read-ok: a small switch file
    except OSError:
        return False
    return any(x.split("#")[0].strip() in (f"{FLAG}=on", f"{FLAG}=1") for x in lines)


def refresh(season: int, out: Path = LIVE, now: Optional[datetime] = None, fetch=None) -> str:
    """Rebuild the server's list from the nflverse releases when it is older than REFRESH_HOURS. ``fetch(url)`` -> bytes."""
    import io

    import pandas as pd

    now = now or datetime.now(timezone.utc)
    out = Path(out)
    if out.exists():
        rows = read_csv(out)
        if rows and now - _utc(rows[0]["built_utc"]) < timedelta(hours=REFRESH_HOURS):
            return "fresh"
    if fetch is None:
        from prediction_market_bot.c1_signal_ingestion import nfl_event_store as es
        fetch = lambda url: es.http_get(url)[0]  # noqa: E731
    base = "https://github.com/nflverse/nflverse-data/releases/download"

    def table(path: str, kind: str) -> list:
        frame = pd.read_parquet(io.BytesIO(fetch(f"{base}/{path}")), columns=list(_COLS[kind]))
        return frame.to_dict("records")

    games = list(csv.DictReader(io.StringIO(fetch(f"{base}/schedules/games.csv").decode("utf-8"))))
    snaps = [r for y in (season - 1, season) for r in table(f"snap_counts/snap_counts_{y}.parquet", "snaps")]
    got = build(table(f"injuries/injuries_{season}.parquet", "injuries"), snaps,
                table("players/players.parquet", "players"), table(f"weekly_rosters/roster_weekly_{season}.parquet", "rosters"),
                [g for g in games if int(g["season"]) >= season - 2], [season], now)
    write(got, out)
    return f"built {len(got)} rows"


# ---------------------------------------------------------------- command line
def build_from_dir(raw: Path, season: int, built: datetime) -> list:
    games = read_csv(raw / "games.csv")
    snaps, rosters, injuries = [], [], read_csv(raw / f"injuries_{season}.csv")
    for y in (season - 1, season):
        snaps += read_csv(raw / f"snap_counts_{y}.csv")
    rosters = read_csv(raw / f"roster_weekly_{season}.csv")
    return build(injuries, snaps, read_csv(raw / "players.csv"), rosters,
                 [g for g in games if int(g["season"]) >= season - 2], [season], built)


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("raw", type=Path, help="directory holding the nflverse CSVs")
    ap.add_argument("--season", type=int, required=True)
    ap.add_argument("--out", type=Path, default=COMMITTED)
    args = ap.parse_args()
    got = build_from_dir(args.raw, args.season, datetime.now(timezone.utc))
    write(got, args.out)
    print(f"{len(got)} rows -> {args.out}")
