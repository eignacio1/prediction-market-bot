"""W188.3 step 5: one week 18 game priced on the file in git (hand-built 12-25) and on the weekly job's file. Only the ratings file differs.
Stand-ins, both said in the output: week 18 has no market line yet, and the Friday 01-08 build cannot be run before week 17 is played,
so today's rebuild is re-stamped to that day. No network is asked for by this script, no ledger. usage: one_game.py <passyds_cache dir>  -> ONE_GAME.md"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent / "nfl_out_187"), str(HERE.parent)]
import two_games as TG                                                   # noqa: E402
from _fence import safe_out                                              # noqa: E402
from prediction_market_bot.nfl_engine import game_rating as GR           # noqa: E402

GID, LINE, TOTAL = "2026_18_DET_GB", 2.5, 47.5       # LINE/TOTAL: made-up market centre (home margin, total)
TG.HERE = HERE                                       # its scratch and fake root land in this folder
GIT_FILE = ROOT / "data" / "reference" / "nfl_game_ratings.json"


def main(stats: Path) -> None:
    link = HERE / "_raw" / "stats"                      # a link to read through; safe_out follows links, so make it only once
    if not link.is_symlink():
        safe_out(link)
        link.symlink_to(stats)
    doc = json.loads((HERE / "_raw" / "out" / "nfl_game_ratings.json").read_text())  # ledger-read-ok: our own output
    for wk in doc["weeks"]:
        if wk["week"] == 18:
            wk["state"]["as_of_utc"] = "2027-01-08T00:00:00Z"
    fresh = safe_out(HERE / "_raw" / "fresh_0108.json")
    fresh.write_text(json.dumps(doc))
    sched = pd.read_csv(HERE / "_raw" / "data" / "games.csv").set_index("game_id")
    sched.loc[GID, ["spread_line", "total_line"]] = [LINE, TOTAL]
    pbp = pd.concat([pd.read_csv(HERE / "_raw" / "data" / f"pbp_{y}.csv.gz", usecols=TG.COLS, low_memory=False) for y in range(2022, 2027)])
    TG.B.ROOT = TG.fake_root()
    got = {}
    for name, path in (("git file (12-25)", GIT_FILE), ("weekly file (01-08)", fresh)):
        GR.RATINGS_PATH = path
        g, _, _ = TG.price(GID, True, pbp, sched)
        ours = TG.OC.our_margin(g)
        mw = TG.OC.reweight(g, LINE, TOTAL)["w"]                      # the market's centre; it stands when there is no second price
        w = mw if ours is None else TG.OC.reweight(g, ours, TOTAL)["w"]
        got[name] = (g, w, ours, mw)
    (g0, w0, m0, mw), (g1, w1, m1, _) = got.values()
    market = TG.game_prices(g0, mw, LINE, TOTAL)
    a, b = TG.game_prices(g0, w0, LINE, TOTAL), TG.game_prices(g1, w1, LINE, TOTAL)
    rows = [(k, market[k], a[k], b[k], market[k]) for k in market]
    for k, v in g0.players.items():
        if k in g1.players:
            x = float(np.median(v))
            rows.append((f"{k[0]} {k[1]} {k[2]} over {x:.1f}", float(mw[v > x].sum()), float(w0[v > x].sum()), float(w1[g1.players[k] > x].sum()), 0.5))
    assert not g0.players == {}, "no player rows: check the parquet reader"
    moved = [r for r in rows if abs(r[3] - r[2]) >= 0.005]
    gained = [r for r in moved if r[4] != 0.5]                  # game lines: no side before (the market stood), a side now
    flips = [r for r in moved if r[4] == 0.5 and (r[2] > 0.5) != (r[3] > 0.5)]
    f = lambda v: "" if v is None else f"{100 * v:.1f}"
    said = [f"- {n}: our margin {m}; " + "; ".join(f"{k}: {g.inputs_stamp[k]}" for k in ("game_rating", "game_rating_qb", "named_passer") if k in g.inputs_stamp)
            for n, (g, _, m, _) in got.items()]
    lines = [f"# One week 18 game: {GID} priced at 01-10 10:00 ET (W188.3 step 5)", "",
             f"Stand-ins: market centre home {LINE:+.1f}, total {TOTAL} (no line posted yet); the weekly file is today's rebuild stamped 01-08.",
             "Second price only: no order or served choice reads it. A choice = which side of the market price (players: of 50%) the second price is on.", "",
             *said, "", f"{len(rows)} prices; {len(moved)} moved by half a cent or more; {len(gained)} game lines gained a side and {len(flips)} player choices flipped; "
             f"{len(set(g0.players) ^ set(g1.players))} player rows priced by one file only.", "",
             "| price | market-anchored | git file | weekly file |", "|---|---|---|---|"]
    lines += [f"| {k} | {f(m)} | {f(x)} | {f(y)} |" for k, m, x, y, _ in rows]
    safe_out(HERE / "ONE_GAME.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:30]))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
