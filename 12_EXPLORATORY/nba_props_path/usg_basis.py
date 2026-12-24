"""W176.4: the box's API-NBA games keep no free throws or turnovers, so the loader falls back to a shots-only usage rate (FGA in
place of FGA + 0.44 FTA + TOV). How often does it pick the same outs as the rate the share table was fit on? 2024-25 only.
usage: PYTHONPATH=src python3 12_EXPLORATORY/nba_props_path/usg_basis.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import share_table as S
from _fence import safe_out  # noqa: E402  (share_table puts its folder on the path)


def stars(box):
    return {(gid, team, pid) for gid, _, team, missing, _ in S.walk(box) for pid in missing}


if __name__ == "__main__":
    box = S.season_box(2024)
    full = stars(box)
    shots = stars(box.assign(free_throws_attempted=0, turnovers=0))
    both = len(full & shots)
    out = {"season": "2024-25", "full_basis_outs": len(full), "shots_only_outs": len(shots), "both": both,
           "share_of_full_found": round(both / len(full), 3), "share_of_shots_only_right": round(both / len(shots), 3)}
    safe_out(S.HERE / "results_usg_basis.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out)
