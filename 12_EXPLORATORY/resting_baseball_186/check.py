"""W186.4 SPEC "Settlement": 200 drawn markets a sport, box stat against strike beside Kalshi's settlement. Run before the score.
    python3 check.py --nfl <w179_6_nflverse>"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import pull as P
from _fence import safe_out


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--nfl", required=True, type=Path)
    o = a.parse_args()
    stats = P.nfl_stats(o.nfl)[1][2026].set_index(["game_id", "player_id"])
    stats = stats[~stats.index.duplicated()]
    out = {}
    for sport in ("MLB", "NFL"):
        every = []
        for f in sorted((P.RAW / sport).glob("*.json.gz")):
            g = P.load(f)
            every += [(g["game"], r) for r in g["rows"]]
        drawn = random.Random(P.SEED).sample(every, min(200, len(every)))
        c = {"markets": len(every), "drawn": len(drawn), "no_settlement": 0, "no_box_row": 0, "no_box_row_settled": [],
             "compared": 0, "differ": [], "part_paid_all_markets": sum(r["settle"] not in (None, 0.0, 1.0) for _, r in every)}
        box = {}
        for game, r in drawn:
            if sport == "MLB":
                if game["gid"] not in box:
                    box[game["gid"]] = {x["pid"]: x for x in P.load(P.RAW / "mlb_box" / f"{game['gid']}.json.gz")}
                x = box[game["gid"]].get(r["pid"], {})
                v = x.get("k") if r["series"] == "KXMLBKS" else x.get(P.MLB[r["series"]]) if x.get("pa") else None
            else:
                key = (game["gid"], r["pid"])
                v = float(stats.loc[key][P.NFL[r["series"]]]) if key in stats.index else None
            if r["settle"] is None:
                c["no_settlement"] += 1
            elif v is None:
                c["no_box_row"] += 1
                c["no_box_row_settled"].append(r["settle"])
            else:
                c["compared"] += 1
                if r["settle"] != float(v > r["strike"]):
                    c["differ"].append([r["ticker"], v, r["strike"], r["settle"]])
        v = c.pop("no_box_row_settled")
        c["no_box_row_paid_yes"], c["no_box_row_paid_part"] = sum(x == 1.0 for x in v), sum(x not in (0.0, 1.0) for x in v)
        out[sport] = c
    safe_out(Path(__file__).resolve().parent / "CHECK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
