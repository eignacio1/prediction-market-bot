#!/usr/bin/env python3
"""W179.3, read-only: does this host hold what ``PM_NHL_TEAM_FORM`` reads, and what would the shift be for the next slate?

Prints one JSON line: the store files of the current and previous season, the skater value rows, the newest Muse NHL injury file, the
current season's form rows, and the next slate's shifts. Writes nothing, orders nothing, prints no score and no outcome. The switch is
read by nothing here: ``shift`` is called directly."""
import json
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.nhl_engine import frozen as F, team_form_nhl as T, who_plays_nhl as W  # noqa: E402


def main(store: Path, as_of: datetime) -> dict:
    from prediction_market_bot.archive_intake.snapshots import vendored_dir
    from prediction_market_bot.c1_signal_ingestion import nhl_event_store as es
    seasons = es.store_seasons(as_of.date())
    season = seasons[-1]
    out = {"store": str(store), "seasons": seasons,
           "missing_files": [f"{n}_{s}" for s in seasons for n in ("games", "events", "box_players", "rosters")
                             if not (store / f"{n}_{s}.parquet").exists()]}
    values = W.load_values(season)
    out["value_rows"] = len(values)
    injuries = vendored_dir("nhl", kind=W.INJURY_KIND)
    files = sorted(Path(injuries).glob(f"{W.INJURY_KIND}-*.jsonl")) if injuries else []
    out["injury_files"], out["newest_injury_file"] = len(files), files[-1].name if files else None
    rows = F.UpcomingRows(store, F.load_frozen(), seasons=seasons)
    teams, last = W.state_from_store(store, season, as_of, values, cap_skater=T.LIVE["skater_cap"])
    inputs = dict(results=T.season_results(rows, season, as_of), values=values, teams=teams, last_team=last, names=W.roster_names(store, season))
    out["form_games"] = len(inputs["results"])
    g = rows.schedule
    g = g[(g["season"] == season) & (g["game_type"] == 2) & (g["game_date_et"].astype(str) >= as_of.date().isoformat())
          & ~g["game_state"].isin(["OFF", "FINAL"])]
    date = str(g["game_date_et"].astype(str).min()) if len(g) else None
    out["slate"] = date
    slate = []
    for r in g[g["game_date_et"].astype(str) == date].itertuples() if date else []:
        s = T.shift(r.home, r.away, date, as_of, dict(inputs, injuries=W.injury_rows(date)))
        slate.append(dict(home=r.home, away=r.away, margin=round(s["margin"], 3), total=round(s["total"], 3), why=s["why"]))
    out["games"] = slate
    out["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024))
    return out


if __name__ == "__main__":
    store = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "exp_output" / "NHL_EVENTS"
    print(json.dumps(main(store, datetime.now(timezone.utc))))
