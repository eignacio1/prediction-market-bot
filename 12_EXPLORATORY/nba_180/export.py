"""W180.1 step 7: write what the live ``credit`` piece reads. Worth after 2025-26 (team.py's walk, unchanged) and last season's
minutes and positions. Run from the repo root after walk.py: export.py <NBA_EVENTS>. Writes to cache/; copy both files to data/reference/."""
from __future__ import annotations

import collections
import json
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE))
import team as T  # noqa: E402
import walk as WK  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_ingest import ESPN_TO_KALSHI  # noqa: E402
from prediction_market_bot.nba_engine import player_credit as PC  # noqa: E402


def main(store: Path, last: int = 2026, state_path: Path = HERE / "cache" / PC.STATE_PATH.name, consts_path: Path = HERE / "cache" / PC.CONSTS_PATH.name) -> None:
    minutes = pickle.loads((HERE / "cache" / "minutes.pkl").read_bytes())
    d = T.table()
    worths, _missing = T.walk(d[d.season <= last].reset_index(drop=True), minutes)
    w = worths["players"]
    w.through = max(date for season, date, *_ in minutes["played"] if season == last)
    w.save(state_path)
    box = WK.read_box(store)
    final = box[box.season == last].sort_values("date")
    team = final.groupby("name").team_tricode.last()
    mpg = collections.defaultdict(dict)
    for n, m in final.groupby("name")["min"].mean().items():
        mpg[ESPN_TO_KALSHI.get(team[n], team[n])][n] = round(float(m), 2)
    pos = box[(box.season <= last) & box.position.isin(["G", "F", "C"])].groupby("name").position.agg(lambda x: x.value_counts().sort_index().idxmax())
    role = {n: p for n, p in pos.items()}
    safe_out(consts_path).write_text(json.dumps(dict(version=PC.VERSION, through=w.through, last_mpg=mpg, role=role), sort_keys=True) + "\n")
    print("\nthrough", w.through, "players", len(w.keys), "teams", len(mpg))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
