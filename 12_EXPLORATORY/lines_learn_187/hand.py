"""W187.4: three changed bets followed by hand, from the bet, to the nights behind it, to the answer.

    PYTHONPATH=src python3 12_EXPLORATORY/lines_learn_187/hand.py"""
from __future__ import annotations

import math

import pandas as pd

import common as C
import replay as R
from common import F, L
from prediction_market_bot.quant.money import fee_rate

PICK = ("KXNHLGAME-26APR04BOSTB-TB", "KXNHLGAME-26APR05STLCOL-COL", "KXNHLGAME-26APR09CARCHI-CHI")


def main():
    d = C.rows()
    before = d[d.date < R.CUT]
    long = L.longform(before)
    seen = {k: int(v) for k, v in before.groupby(["market", "band"]).sport_game.nunique().items()}
    base = R.start_doc(L.Fit(long), R.kept_on(long), "NHL", seen)
    nhl = d[(d.date >= R.CUT) & (d.sport == "NHL") & ~d.market.isin(C.SEALED)]
    nights = R.night_rows(nhl)
    for ticker in PICK:
        r = d[d.ticker == ticker]
        r = r[(r.market == "nhl_moneyline") & (r.band == "T1")].iloc[0]
        when = C.label(r.leaf)
        leaf = base["cells"]["nhl_moneyline|T1"]["leaves"][list(L.LEAVES).index(r.leaf)]
        arm = "FADE"
        mine = z = nhl[(nhl.market == r.market) & (nhl.band == r.band) & (nhl.leaf == r.leaf) & (nhl.date < r.date) & nhl[f"n_{arm}"].notna()]
        per_game = mine.groupby(["date", "sport_game"])[f"n_{arm}"].mean()
        by_night = per_game.groupby(level=0).agg(["mean", "size"])
        prior, g0 = leaf["arms"][arm]["net"], min(leaf["arms"][arm]["games"], F.PRIOR_GAMES_CAP)
        n = len(by_night)
        w = [s * 0.5 ** ((n - 1 - i) / F.HALF_LIFE_NIGHTS) for i, s in enumerate(by_night["size"])]
        total = g0 + sum(w)
        worth = (g0 * prior + sum(a * x for a, x in zip(w, by_night["mean"]))) / total
        se = F.UNIT_NOISE / math.sqrt(total)
        today = F.apply(base, [x for day, v in nights.items() if day < r.date for x in v])
        got = today["cells"]["nhl_moneyline|T1"]["leaves"][list(L.LEAVES).index(r.leaf)]
        won = r[f"n_{arm}"]
        fade_yes = (r.bid + r.ask) / 2 < 0.5      # FADE buys the underdog: the side the mid puts under 50c
        price = r.ask if fade_yes else 1 - r.bid
        by_hand = (r.y if fade_yes else 1 - r.y) - price - fee_rate("KXNHLGAME", round(float(price), 4), "taker")
        print(f"{ticker}  gap {r.gap:+.3f}  ladder gap {r.ladder_gap:+.3f}  bid/ask {r.bid}/{r.ask}  -> leaf {r.leaf}")
        print(f"  file (games before {R.CUT}): {arm} {prior:+.4f} on {leaf['arms'][arm]['games']} games, pick {leaf['pick']}")
        print(f"  lessons before {r.date}: {n} nights, {int(by_night['size'].sum())} games, plain mean {per_game.mean():+.4f}")
        print(f"  by hand, no neighbours, no 1c-a-week limit: worth {worth:+.4f}, error {se:.4f}, worth - 1.645 err {worth - 1.645 * se:+.4f}")
        a = got["arms"][arm]
        print(f"  the code: worth {a['net']:+.4f}, error {a['se']:.4f}, nights {a['fresh']['nights']}, on {a['fresh']['on']}, pick {got['pick']}")
        print(f"  the bet: {'YES' if fade_yes else 'NO'} at {price:.2f}, settled {int(r.y)}: by hand {by_hand:+.4f}, in the table {won:+.4f}\n")


if __name__ == "__main__":
    main()
