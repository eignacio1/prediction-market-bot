"""W185.2: one row per listed NBA prop market, with the under order the server's hourly run would have declared (SPEC.md)."""
from __future__ import annotations

import gzip
import json
import sys
from bisect import bisect_right
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "resting_184"), str(HERE.parent / "nba_props_tree_182")]

import analyze  # noqa: E402
import build  # noqa: E402
import resting  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402


def order_time(tip: int) -> int:
    """The last HH:39 at least 240 minutes before tip."""
    return (tip - 14400 - 39 * 60) // 3600 * 3600 + 39 * 60


def table(raw: Path) -> pd.DataFrame:
    pop = build.read()
    pop = pop[pop.settle.notna() & pop.v2.notna()]
    facts = {(str(r.game), r.ticker): r for r in pop.itertuples()}
    rows = []
    for f in sorted(raw.glob("g*.json.gz")):
        g = json.loads(gzip.decompress(f.read_bytes()))
        for m in g["markets"]:
            q = facts.get((str(g["game"]), m["ticker"]))
            if q is None:
                continue
            t, candles = order_time(g["tip"]), m["candles"]
            ts = [c[0] for c in candles]
            book = resting.quote(candles, ts, t)
            r = dict(game=str(g["game"]), date=g["date"], stat=m["stat"], ticker=m["ticker"], v2=float(q.v2), sure=float(q.sd_min) / float(q.min_exp) if q.min_exp else float("nan"),
                     star=float(q.stars_out) > 0, hours=(g["tip"] - t) / 3600, settle=float(m["settle"]), order=False, o_order=False)
            if book:
                bid, ask = book
                r.update(bid=bid, ask=ask, spread=round(ask - bid, 4), mid=(bid + ask) / 2)
                r["gap"] = r["v2"] - r["mid"]
                for side, key in (("under", ""), ("over", "o_")):
                    price = resting.limit_price("inside1", side, bid, ask)
                    if price is None:
                        continue
                    fill, _ = resting.first_fill(candles, ts, t, g["tip"] - 1800, side, price)
                    pay = r["settle"] if side == "over" else 1 - r["settle"]
                    net = pay - price - fee_rate(m["ticker"].split("-")[0], price, "maker")
                    r.update({key + "order": True, key + "price": price, key + "filled": fill is not None, key + "worth": net if fill is not None else 0.0})
            rows.append(r)
    d = pd.DataFrame(rows)
    for c in ("worth", "o_worth"):
        d[c] = d[c].fillna(0.0)
    games = d[["game", "date"]].drop_duplicates()
    d["block"] = d.game.map(dict(zip(games.game, analyze.blocks(games))))
    return d
