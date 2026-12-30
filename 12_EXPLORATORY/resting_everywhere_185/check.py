"""W185.3 SPEC "Settlement check": 200 markets a sport, box score stat against strike, beside Kalshi's settlement. Run before score.py.
    python3.11 check.py --raw <raw> --stores <main checkout>/exp_output --nba <NBA_EVENTS/raw>"""
from __future__ import annotations

import argparse
import gzip
import json
import random
from pathlib import Path

import pull as P
from _fence import safe_out


def markets(raw: Path, sport: str):
    for f in sorted((raw / sport).glob("*.json.gz")):
        g = json.loads(gzip.decompress(f.read_bytes()))
        for r in g["rows"]:
            yield g["game"], r


def truth(o) -> dict:
    """(sport, series) -> function(game, row) -> the box score's number, or None when the player has no box row."""
    _, nfl = P.nfl_games(o.stores)
    _, nhl = P.nhl_games(o.stores)
    _, nba = P.nba_games(o.nba)
    nfl_i = nfl.drop_duplicates(["game_id", "key"]).set_index(["game_id", "key"])
    nhl_i = nhl.assign(gid=nhl.game_id.astype(str)).drop_duplicates(["gid", "key"]).set_index(["gid", "key"])
    nba_i = nba.set_index("game_id")

    def value(game, r):
        if game["sport"] == "NBA":
            x = nba_i.loc[game["gid"]]
            if r["series"] == "KXNBATOTAL":
                return float(x.home_pts + x.away_pts)
            return float(x.home_pts if r["who"] == game["home"] else x.away_pts)
        t, col = (nfl_i, P.NFL[r["series"]]) if game["sport"] == "NFL" else (nhl_i, P.NHL[r["series"]])
        k = (game["gid"], r["who"])
        return float(t.loc[k][col]) if k in t.index else None

    return value


def main() -> None:
    a = argparse.ArgumentParser()
    for k in ("--raw", "--stores", "--nba"):
        a.add_argument(k, required=True, type=Path)
    o = a.parse_args()
    value = truth(o)
    out = {}
    for sport in ("NFL", "NHL", "NBA"):
        every = [(g, r) for g, r in markets(o.raw, sport)]
        part = sum(r["settle"] not in (None, 0.0, 1.0) for _, r in every)
        drawn = random.Random(P.SEED).sample(every, min(200, len(every)))
        c = {"markets": len(every), "drawn": len(drawn), "no_settlement": 0, "part_paid_all_markets": part, "no_box_row": 0,
             "no_box_row_paid_yes": 0, "compared": 0, "differ": []}
        for g, r in drawn:
            v = value(g, r)
            if r["settle"] is None:
                c["no_settlement"] += 1
            elif v is None:
                c["no_box_row"] += 1
                c["no_box_row_paid_yes"] += r["settle"] == 1.0
            else:
                c["compared"] += 1
                if r["settle"] != float(v > r["strike"]):
                    c["differ"].append([r["ticker"], v, r["strike"], r["settle"]])
        out[sport] = c
    safe_out(Path(__file__).resolve().parent / "CHECK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
