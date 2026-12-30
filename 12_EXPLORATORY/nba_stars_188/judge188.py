"""W188.4 judge: 187.1's draw (today) against the same with the points solve (new). ``python3 judge188.py 2025`` (fit season) or
``2027`` (the judge). Rows, price and team draws are 187.1's. Writes JUDGE_<season>.txt."""
from __future__ import annotations

import sys

import numpy as np

import common188 as C
from _fence import safe_out

J187 = C.J187
ON = dict(blow_center=True, three_floor=True)
J187.ARMS = {"today": ON, "new": dict(ON, solve_points=True)}


def tails(x, label: str) -> str:
    out = [f"  {label}: {len(x)} star games; drawn - priced points today {(x.today_points - x.price_points).mean():+.2f}, "
           f"new {(x.new_points - x.price_points).mean():+.2f}; price - happened {(x.price_points - x.y_points).mean():+.2f}"]
    out += [f"    {m}+ points (percent): happened {100 * (x.y_points >= m).mean():.1f}, today {100 * x[f'today_p{m}'].mean():.1f}, "
            f"new {100 * x[f'new_p{m}'].mean():.1f}" for m in J187.MARKS]
    return "\n".join(out)


def main(season: int) -> None:
    d = J187.draws(C.rows(season))
    d["load"] = C.load_of(d)
    out: list = []
    parts = [(f"season ending {season}", d)]
    if season == 2027:
        late = d[d.date.astype(str).str.replace("-", "") > "20261227"]
        out.append(f"box scores run to {d.date.max()}; player-games after 12-27: {len(late)}")
        if len(late):
            parts.append(("after 12-27 only", late))
    for name, x in parts:
        J187.table(x, name, out)
        room = x["load"] <= 0.97            # the judge's stand-in total; the draw itself compares with the drawn mean
        out.append(f"  team-games solved {x[room].groupby(['game_id', 'team_id']).ngroups}, left as today (full) "
                   f"{x[~room].groupby(['game_id', 'team_id']).ngroups}")
        out.append(tails(x[x.star & room], "stars, games with room"))
        out.append(tails(x[x.star & ~room], "stars, full games"))
        rest = x[~x.star & room]
        out.append(f"  everyone else in games with room: drawn - priced today {(rest.today_points - rest.price_points).mean():+.3f}, "
                   f"new {(rest.new_points - rest.price_points).mean():+.3f}; largest gap for any man, new "
                   f"{(x[room].new_points - x[room].price_points).abs().max():.2f}")
    safe_out(C.HERE / f"JUDGE_{season}.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(int(sys.argv[1]))
