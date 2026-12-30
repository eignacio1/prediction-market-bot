"""W188.1 step 6 inputs: final scores and the 12-28 NBA box, from the free public feeds. Writes only under this folder's _raw/.

The pricing copy of the box (``_raw/props_in``) stays as the saved night had it (ends 12-27); results go to ``_raw/results``.
"""
import io
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT), str(ROOT / "scripts"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_current_season as C  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nfl_event_store import http_get  # noqa: E402

PROPS = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees/20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw/props")
NHL_DATES = ("2026-12-19", "2026-12-28")


def main() -> None:
    raw = HERE / "_raw"
    for f in PROPS.iterdir():
        dst = safe_out(raw / "props_in" / f.name)
        if not dst.exists():
            shutil.copyfile(f, dst)
    nba_box(raw / "results" / "box.json")
    nhl_scores(raw / "results" / "nhl_finals.json")


def nba_box(out: Path) -> None:
    """sportsdataverse player box (GitHub release) -> the props box.json shape, the night of 12-28 only. ESPN itself is a blocked source."""
    blob, _ = http_get(f"{C.RELEASE_BASE}/espn_nba_player_boxscores/player_box_2027.parquet")
    pb = pd.read_parquet(io.BytesIO(blob))
    pb = pb[pb.game_date.astype(str) == "2026-12-28"]
    stats = {"points": "points", "rebounds": "rebounds", "assists": "assists", "steals": "steals", "blocks": "blocks"}
    pairs = {"threePointFieldGoalsMade-threePointFieldGoalsAttempted": ("three_point_field_goals_made", "three_point_field_goals_attempted"),
             "freeThrowsMade-freeThrowsAttempted": ("free_throws_made", "free_throws_attempted")}
    box = {}
    for gid, g in pb.groupby("game_id"):
        hdr, teams = [], []
        for _, t in g.groupby("team_id"):
            f = t.iloc[0]
            hdr.append(f"{f.team_abbreviation}:{f.home_away}:{int(f.team_score)}")
            athletes = []
            for _, r in t.iterrows():
                played = not r.did_not_play and pd.notna(r.points)
                line = [str(int(r[c])) for c in stats.values()] + [f"{int(r[m])}-{int(r[n])}" for m, n in pairs.values()] if played else []
                athletes.append({"athlete": {"displayName": r.athlete_display_name}, "stats": line, "didNotPlay": bool(r.did_not_play)})
            teams.append({"statistics": [{"keys": [*stats, *pairs], "athletes": athletes}]})
        box[str(gid)] = {"date": "2026-12-28", "hdr": hdr, "box": {"players": teams}}
    safe_out(out).write_text(json.dumps(box, sort_keys=True))
    print("nba 12-28 games:", sorted(v["hdr"] for v in box.values()))


def nhl_scores(out: Path) -> None:
    """MoneyPuck team game-by-game (free, non-commercial, credit MoneyPuck.com): the NHL API does not answer from this Mac."""
    blob, _ = http_get("https://moneypuck.com/moneypuck/playerData/careers/gameByGame/all_teams.csv")
    d = pd.read_csv(io.BytesIO(blob), usecols=["gameDate", "playerTeam", "opposingTeam", "home_or_away", "situation", "goalsFor", "goalsAgainst"])
    d = d[d.gameDate.isin([int(x.replace("-", "")) for x in NHL_DATES]) & (d.situation == "all") & (d.home_or_away == "HOME")]
    rows = [{"date": f"{str(r.gameDate)[:4]}-{str(r.gameDate)[4:6]}-{str(r.gameDate)[6:]}", "away": r.opposingTeam, "home": r.playerTeam,
             "home_goals": int(r.goalsFor), "away_goals": int(r.goalsAgainst)} for r in d.itertuples()]
    safe_out(out).write_text(json.dumps(sorted(rows, key=lambda r: (r["date"], r["home"])), indent=0))
    print("nhl games:", len(rows), "level after all play:", [r for r in rows if r["home_goals"] == r["away_goals"]])


if __name__ == "__main__":
    main()
