"""W180.3: 179.6's weekly usage table plus each team's recent target volume, so the simulated game can give a team its own number of
throws. Use in place of `study.py <data_dir> table:S:W`. Writes the same file.
PYTHONPATH=src python3 -I 12_EXPLORATORY/nfl_sim_180/build_table.py <data_dir> <season> <week> [out_dir]"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nfl_player_179"))
sys.path.append(str(HERE.parent))
sys.path.append(str(HERE.parents[1] / "src"))


def add_volume(F, season: int, week: int, path: Path) -> None:
    """Add "pre_targets" per team and the targets regression to a table study.build_table has just written."""
    import study as S
    from _fence import safe_out
    table = json.loads(path.read_text())  # ledger-read-ok: the table this run just wrote
    table["params"]["volume_targets"] = json.loads((S.HERE / "params.json").read_text())["params"]["volume"]["targets"]
    t = F.T[(F.T.season == season) & (F.T.week == week)]
    table["pre_targets"] = {r.team: round(float(r.pre_targets), 4) for r in t.itertuples()}
    safe_out(path).write_text(json.dumps(table, separators=(",", ":")))


def main(data: str, season: int, week: int, out: str | None = None) -> None:
    sys.argv = ["study", data]
    import study as S
    if out:
        S.PU.TABLE_DIR = Path(out).resolve()
    stats, T, g, report = S.load()
    TW = S.team_weeks(T, g, report)
    A = S.actual_map(g)
    F = S.Fit(stats, T, g, report, TW, A, S.old_table(stats, g, T, report))
    S.build_table(F, stats, season, week)
    add_volume(F, season, week, S.PU.TABLE_DIR / f"usage_{season}.json")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:5])
