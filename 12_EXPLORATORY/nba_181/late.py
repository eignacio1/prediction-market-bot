"""W181.1 step 3: starters' expected minutes late in the season. One row per (team game, player averaging 24+ who is not listed Out):
expected minutes an hour before tip (shared minutes function) against minutes played, with month period, standing and back-to-back."""
import pickle
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_180"))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from prediction_market_bot.nba_engine import late_season as LS  # noqa: E402

SEASONS = (2023, 2024, 2025, 2026)


def rows(info=None) -> pd.DataFrame:
    """``info``, if given, is filled with {(game key, team): (season, date, win share before the date, back-to-back)}."""
    m = pickle.loads((HERE / "cache" / "minutes.pkl").read_bytes())
    wl, last, out, season = defaultdict(lambda: [0, 0]), {}, [], None
    games = defaultdict(dict)                      # (season, day, gid) -> team -> minutes
    for s, day, gid, team, mins in m["played"]:
        games[(s, day, gid)][team] = mins
    tally = []                                     # results applied only after the whole date
    pts = pd.read_csv(HERE.parent / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    result = {g.lstrip("0"): (h, a, mg) for g, h, a, mg in zip(pts.game_id, pts.home, pts.away, pts.margin)}
    cur = None
    for (s, day, gid), sides in sorted(games.items()):
        if s != season:
            season, wl, last, tally, cur = s, defaultdict(lambda: [0, 0]), {}, [], None
        if day != cur:
            for w, l in tally:
                wl[w][0] += 1
                wl[l][1] += 1
            tally, cur = [], day
        key = gid.lstrip("0")
        for team, mins in sides.items():
            w, l = wl[team]
            share = w / (w + l) if w + l else 0.5
            prev = last.get(team)
            b2b = prev is not None and (date.fromisoformat(day) - date.fromisoformat(prev)).days == 1
            last[team] = day
            if info is not None:
                info[(key, team)] = (s, day, share, b2b)
            who = m["who"].get((key, team, 60))
            if not who:
                continue
            for n, v in who["players"].items():
                if v["season"] >= LS.MIN_SEASON_MPG and v["status"] != "Out" and v["n"] > 0:
                    out.append((s, day, key, team, n, v["exp_min"], mins.get(n, 0.0), LS.cell(day, share, b2b)))
        if key in result:
            h, a, mg = result[key]
            tally.append((h, a) if mg > 0 else (a, h))
    return pd.DataFrame(out, columns=["season", "date", "key", "team", "name", "expected", "played", "cell"])


if __name__ == "__main__":
    d = rows()
    d["cell"] = d.cell.fillna("before Feb")
    g = d.groupby(["cell", "season"])[["expected", "played"]].sum()
    print((g.played / g.expected).unstack().round(3).to_string())
    print(d.cell.value_counts().to_string())
