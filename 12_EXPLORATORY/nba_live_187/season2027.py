"""W187.1: this season's box.json (to 12-27) as the two parquet tables walk.py reads, beside links to 2025-26.
python season2027.py <NBA_EVENTS raw> writes _raw/season2027/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE.parents[1] / "src"))
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code as code  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402

OUT = HERE / "_raw" / "season2027"


def tables(raw: Path, games: dict) -> tuple:
    s = pd.read_parquet(raw / "schedule" / "schedule_2026.parquet")
    s = s[s.game_id.astype(str).str.startswith("002")]                       # regular season: no exhibition teams
    team = {code(a): i for side in ("home", "away") for a, i in zip(s[f"{side}_team_abbreviation"], s[f"{side}_team_id"])}
    assert len(team) == 30, sorted(team)
    old = pd.read_parquet(raw / "player_box" / "player_box_2026.parquet", columns=["person_id", "first_name", "family_name"])
    person = {norm_name(f"{a} {b}"): i for i, a, b in zip(old.person_id, old.first_name, old.family_name)}
    rows, sched = [], []
    for gid, g in sorted(games.items(), key=lambda kv: (kv[1]["date"], kv[0])):
        hdr = {code(h.split(":")[0]): (h.split(":")[1], float(h.split(":")[2])) for h in g["hdr"]}
        home, away = (next(c for c, v in hdr.items() if v[0] == side) for side in ("home", "away"))
        sched.append(dict(game_id=gid, game_date=g["date"], home_team_id=team[home], away_team_id=team[away]))
        for t in g["box"]["players"]:
            st = t["statistics"][0]
            ix = {k: i for i, k in enumerate(st["keys"])}
            for a in st["athletes"]:
                v = a.get("stats") or []
                if not v or a.get("didNotPlay"):
                    continue
                name = a["athlete"]["displayName"]
                first, _, family = name.partition(" ")
                pid = person.setdefault(norm_name(name), 9_000_000_000 + len(person))
                pos = (a["athlete"].get("position") or {}).get("abbreviation") or ""
                pair = lambda k: [float(x) for x in v[ix[k]].split("-")]
                fg, tp = (pair(k) for k in ("fieldGoalsMade-fieldGoalsAttempted",
                                            "threePointFieldGoalsMade-threePointFieldGoalsAttempted"))
                if "freeThrowsMade-freeThrowsAttempted" in ix:
                    fta, tov = pair("freeThrowsMade-freeThrowsAttempted")[1], float(v[ix["turnovers"]])
                else:            # short box (no free throws or turnovers): from points and shots; only usage reads these
                    fta, tov = max(float(v[ix["points"]]) - 2 * fg[0] - tp[0], 0.0) / 0.78, 0.13 * fg[1]
                rows.append(dict(game_id=gid, person_id=pid, team_id=team[code(t["team"]["abbreviation"])], first_name=first,
                                 family_name=family, position=pos[-1:] if a.get("starter") else "", minutes=str(v[ix["minutes"]]),
                                 field_goals_made=fg[0], field_goals_attempted=fg[1], three_pointers_made=tp[0],
                                 three_pointers_attempted=tp[1], free_throws_attempted=fta, points=float(v[ix["points"]]),
                                 rebounds_total=float(v[ix["rebounds"]]), assists=float(v[ix["assists"]]),
                                 turnovers=tov, season_type_id="2"))
    return pd.DataFrame(rows), pd.DataFrame(sched)


def write(raw: Path, games: dict, out: Path = OUT) -> Path:
    b, s = tables(raw, games)
    for sub, name, new in (("player_box", "player_box", b), ("schedule", "schedule", s)):
        link = safe_out(out / sub / f"{name}_2026.parquet")
        if not link.exists():
            link.symlink_to(raw / sub / f"{name}_2026.parquet")
        new.to_parquet(safe_out(out / sub / f"{name}_2027.parquet"))
    return out


if __name__ == "__main__":
    games = json.loads((HERE / "_raw" / "props" / "box.json").read_text())
    print(write(Path(sys.argv[1]), games))
