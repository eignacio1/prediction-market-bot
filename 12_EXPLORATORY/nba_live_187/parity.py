"""W187.1: the research walk against the live board before judging: a placeholder 12-28 game for the four slates' teams
(each team's last box), walked, and the walk's price printed for the named players. Writes PARITY.txt."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "nba_form_186"), str(HERE)]
from _fence import safe_out  # noqa: E402
import judge187 as P  # noqa: E402
import season2027  # noqa: E402
import walk  # noqa: E402

NAMES = ("nikola jokic", "jamal murray", "anthony edwards", "donovan mitchell", "jaylen brown", "devin booker", "stephen curry")

if __name__ == "__main__":
    raw = Path(sys.argv[1])
    games = json.loads((HERE / "_raw" / "props" / "box.json").read_text())
    def last(team):
        g = max((g for g in games.values() if g["date"] < "2026-12-28" and any(h.startswith(team + ":") for h in g["hdr"])),
                key=lambda g: g["date"])
        return next(t for t in g["box"]["players"] if t["team"]["abbreviation"] == team)
    for i, (away, home) in enumerate((("CLE", "BOS"), ("GS", "PHX"), ("MIN", "DEN"))):
        games[f"placeholder{i}"] = dict(date="2026-12-28", hdr=[f"{home}:home:1", f"{away}:away:1"],
                                        box=dict(players=copy.deepcopy([last(away), last(home)])))
    d = walk.build(season2027.write(raw, games, HERE / "_raw" / "parity2027"), (2027,))
    d = d[d.date == "2026-12-28"]
    out = ["placeholder 12-28: walk's expected minutes and price (mean), points and threes"]
    for n in NAMES:
        for r in d[d.key_name == n].drop_duplicates("key_name").itertuples():
            out.append(f"{n:20} games {r.games:.0f}  season {r.savg_points:.2f} in {r.s_min:.2f}  min_if {r.min_if:.2f}  "
                       f"price points {P.price(r, 'points'):.2f}  threes {P.price(r, 'threes'):.2f}")
    safe_out(HERE / "PARITY.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
