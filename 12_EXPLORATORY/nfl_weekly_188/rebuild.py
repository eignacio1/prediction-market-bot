"""W188.3: the weekly football rebuild. Fetch, build into a scratch folder, check, and only then may the files be promoted.
  PYTHONHASHSEED=0 PYTHONPATH=src python3 12_EXPLORATORY/nfl_weekly_188/rebuild.py <data_dir> [--fetch] [--replies <dir>]
Writes only under _raw/out. Exit 1 = keep the old files (the reasons are printed). The workflow copies _raw/out over data/reference."""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE.parent, HERE.parent / "nfl_passer_181", ROOT / "src"):
    sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402

OUT = HERE / "_raw" / "out"
RELEASES = "https://github.com/nflverse/nflverse-data/releases/download"
SEASON = 2026
YEARS = range(2016, SEASON + 1)
MAX_STEP = 2.5      # points a team's offence or defence rating may move between two weekly states (seen: at most about 1.0)
REF = ROOT / "data" / "reference"
DATE_COLS = "id,season,week,game_date,kickoff_et,team,opponent,qb_before,qb_claimed,verdict,who_started,first_date,same_day,reason".split(",")
NEED_COLS = DATE_COLS[:9]
FROM_REPLY = ("verdict", "who_started", "first_date", "same_day", "reason")     # never a quote or page text: the repo is public


def files() -> dict:
    """release path -> local name."""
    out = {"schedules/games.csv": "games.csv", "players/players.csv": "players.csv",
           f"weekly_rosters/roster_weekly_{SEASON}.csv": f"roster_weekly_{SEASON}.csv"}
    for y in YEARS:
        out[f"pbp/play_by_play_{y}.csv.gz"] = f"pbp_{y}.csv.gz"
        for k in ("injuries", "snap_counts", "depth_charts"):
            out[f"{k}/{k}_{y}.csv"] = f"{k}_{y}.csv"
    return out


def qb_rows(body: bytes) -> bytes:
    """A depth chart is 90 MB and the passer reads only its quarterback rows; keep those (two column layouts)."""
    r = csv.DictReader(io.StringIO(body.decode()))
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=r.fieldnames, lineterminator="\n")
    w.writeheader()
    w.writerows(x for x in r if "QB" in (x.get("pos_abb"), x.get("depth_position")))
    return out.getvalue().encode()


def fetch(d: Path) -> None:
    for remote, local in files().items():
        with urllib.request.urlopen(f"{RELEASES}/{remote}", timeout=300) as r:
            body = r.read()
        if local.startswith("depth_charts"):
            body = qb_rows(body)
        part = safe_out(d / (local + ".part"))
        part.write_bytes(body)
        part.replace(safe_out(d / local))


def read(path: Path) -> list:
    with open(path, newline="") as f:  # ledger-read-ok: public nflverse files and small reference lists
        return list(csv.DictReader(f))


def source_problems(d: Path) -> list:
    """A source that has not caught up reads like a healthy team, so it is refused before the build."""
    bad = [f"missing or empty source: {n}" for n in files().values() if not (d / n).is_file() or (d / n).stat().st_size < 100]
    if bad:
        return bad
    done = [g for g in read(d / "games.csv") if g["season"] == str(SEASON) and g["home_score"] not in ("", "NA")]
    if not done:
        return []
    last = max(int(g["week"]) for g in done)
    ids = {g["game_id"] for g in done}
    snaps = {r["game_id"] for r in read(d / f"snap_counts_{SEASON}.csv")}
    if ids - snaps:
        bad.append(f"snap counts missing for {len(ids - snaps)} finished games")
    import pandas as pd
    plays = set(pd.read_csv(d / f"pbp_{SEASON}.csv.gz", usecols=["game_id"]).game_id)
    if ids - plays:
        bad.append(f"play-by-play missing for {len(ids - plays)} finished games")
    hurt = [r for r in read(d / f"injuries_{SEASON}.csv") if r["week"] == str(last) and r.get("report_status") in ("Out", "Doubtful")]
    if not hurt and last <= 18:
        bad.append(f"injury report for finished week {last} has nobody out: the source is behind or empty")
    return bad


def checks(new: dict, old: dict, games: list, who: list) -> list:
    """Every reason not to promote this build; [] = promote."""
    bad = []
    weeks = {int(w["week"]): w for w in new.get("weeks", []) if w.get("season") == SEASON}
    open_weeks = sorted({int(g["week"]) for g in games if g["season"] == str(SEASON) and g["home_score"] in ("", "NA")})[:2]
    code = PQ_code()
    for wk in open_weeks:
        want = {(code(g["home_team"]), code(g["away_team"])) for g in games if g["season"] == str(SEASON) and int(g["week"]) == wk}
        have = {(g["home"], g["away"]) for g in weeks.get(wk, {}).get("games", [])}
        if want - have:
            bad.append(f"week {wk}: {len(want - have)} scheduled games not in the file")
    before = [w for w in old.get("weeks", []) if w.get("season") == SEASON]
    last = max(before, key=lambda w: w["state"]["as_of_utc"])["state"] if before else None
    for wk in open_weeks:
        s = weeks.get(wk, {}).get("state")
        if not s:
            continue
        for side in ("off", "def"):
            vals = s.get(side, {})
            if len(vals) != 32 or not all(math.isfinite(v) for v in vals.values()):
                bad.append(f"week {wk}: {side} ratings do not cover 32 teams with numbers")
            elif last:
                big = {t: round(v - last[side][t], 2) for t, v in vals.items() if t in last[side] and abs(v - last[side][t]) > MAX_STEP}
                if big:
                    bad.append(f"week {wk}: {side} moved more than {MAX_STEP} points since the last file: {big}")
        for g in weeks[wk]["games"]:
            if not (g.get("home_qb_name") and g.get("away_qb_name")):
                bad.append(f"week {wk}: {g['away']} at {g['home']} has no named passer")
    if not who:
        bad.append("who-is-out list is empty")
    return bad


def PQ_code():
    import common as C
    return C.B.SS.code


def needs_date(new: dict, games: list, dates: list) -> list:
    """Coming starters who are not the man that started the team's last game and have no dated row."""
    code = PQ_code()
    done, sched = {}, {}
    for g in sorted(games, key=lambda g: g["gameday"]):
        if g["season"] != str(SEASON):
            continue
        for side, other in (("home", "away"), ("away", "home")):
            team = code(g[f"{side}_team"])
            if g["home_score"] in ("", "NA"):
                sched[(int(g["week"]), team)] = (g, code(g[f"{other}_team"]))
            else:
                done[team] = g[f"{side}_qb_name"]
    have = {(str(r["season"]), str(r["week"]), code(r["team"])) for r in dates}
    rows = []
    for w in new["weeks"]:
        for g in w["games"]:
            for side in ("home", "away"):
                team, named = g[side], g.get(f"{side}_qb_name")
                key = (w["week"], team)
                if w["season"] != SEASON or key not in sched or team not in done or not named or named == done[team]:
                    continue
                if (str(SEASON), str(w["week"]), team) in have:
                    continue
                s, opp = sched[key]
                rows.append(dict(id=f"N{SEASON}-{w['week']:02d}-{team}", season=SEASON, week=w["week"], game_date=s["gameday"],
                                 kickoff_et=s["gametime"], team=team, opponent=opp, qb_before=done[team], qb_claimed=named))
    return rows


def flow(needs: list, asked: list, replies: list) -> tuple:
    """(rows to add to the dates file, rows still needing a date). A change with no published date stays out."""
    wanted = {r["id"]: r for r in [*asked, *needs]}
    got = {}
    for r in replies:
        row = wanted.get(r.get("id"))
        day = str(r.get("first_date") or "")
        if row and r.get("verdict") == "CONFIRMED" and len(day) == 10 and day <= str(row["game_date"]):
            got[row["id"]] = {**{k: row[k] for k in NEED_COLS}, **{k: r.get(k, "") for k in FROM_REPLY}}
    return list(got.values()), [r for i, r in wanted.items() if i not in got]


def replies_in(d: Path) -> list:
    out = []
    for f in sorted(d.glob("*.jsonl")) if d and d.is_dir() else []:
        out += [json.loads(x) for x in f.read_text().splitlines() if x.strip()]  # ledger-read-ok: Muse replies, fields filtered in flow()
    return out


def table(rows: list, cols: list) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def dates_step(new: dict, games: list, replies: list) -> str:
    dates = read(REF / "nfl_qb_change_dates.csv")
    old_needs = read(REF / "nfl_qb_needs_date.csv") if (REF / "nfl_qb_needs_date.csv").is_file() else []
    have = {r["id"] for r in dates}
    asked = [r for r in old_needs if r["id"] not in have]
    add, left = flow(needs_date(new, games, dates), asked, replies)
    text = (REF / "nfl_qb_change_dates.csv").read_text()  # ledger-read-ok: reference file committed to git
    if add:
        text += table(add, DATE_COLS).split("\n", 1)[1]
    safe_out(OUT / "nfl_qb_change_dates.csv").write_text(text)
    safe_out(OUT / "nfl_qb_needs_date.csv").write_text(table(left, NEED_COLS))
    return f"quarterback dates: {len(add)} added, {len(left)} waiting for a published date: " + ", ".join(r["id"] for r in left)


def build(d: Path, now: datetime) -> tuple:
    """(new ratings document, who-is-out rows). The unchanged maths of weekly.py and who_is_out.py."""
    import common as C
    import weekly as W
    from prediction_market_bot.nfl_engine import who_is_out as WHO
    C.B.PREP = safe_out(OUT / "prep.pkl")
    C.B.prep(d)
    W.main(d, out=OUT, now=now)
    WHO.write(WHO.build_from_dir(d, SEASON, now), safe_out(OUT / "nfl_who_is_out.csv"))
    return json.loads((OUT / "nfl_game_ratings.json").read_text()), read(OUT / "nfl_who_is_out.csv")  # ledger-read-ok: our own output


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--replies", type=Path)
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    if a.fetch:
        fetch(a.data)
    bad = source_problems(a.data)
    if not bad:
        old = json.loads((REF / "nfl_game_ratings.json").read_text())  # ledger-read-ok: reference file committed to git
        new, who = build(a.data, now)
        games = read(a.data / "games.csv")
        bad = checks(new, old, games, who)
    if bad:
        print("REFUSED, the old files stay:\n  " + "\n  ".join(bad))
        return 1
    print(dates_step(new, games, replies_in(a.replies)))
    print(f"OK: {len(new['weeks'])} weeks, {len(who)} who-is-out rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
