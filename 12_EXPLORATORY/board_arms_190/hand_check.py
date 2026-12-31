"""20 strings a sport worked again by hand: side, price, fee and edge from the raw quote and the fee table, not through arms.py.

  python3.11 hand_check.py PRICES.jsonl DRAWS_DIR UNTIL > HAND_CHECK.md      (run from the repo root)
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
spec = importlib.util.spec_from_file_location("run_game_board", ROOT / "scripts" / "run_game_board.py")
RUN = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RUN)
from prediction_market_bot.quant import money  # noqa: E402  (only for where the fee table file is)

TABLE = json.loads(Path(money._FEE_TABLE_PATH).read_text())
GAMES = {"NBA": "26DEC28CLEBOS", "NFL": "27JAN03BUFMIA", "NHL": "26DEC28TBCAR"}


def fee(series, price, way):
    entry = TABLE["series"].get(series) or TABLE["series"][TABLE["aliases"][series]]
    m, kind = entry["m"], entry["type"]
    if way == "rest":
        m = m if kind == "quadratic_with_maker_fees" else 0
    return float(m) * float(TABLE["coefficients"]["maker" if way == "rest" else "taker"]) * price * (1 - price)


def by_hand(s, bid, ask, prev, measured):
    """(side, price, fee, edge) from the quote alone, plus the view's own probability."""
    series, mid, way = s["ticker"].split("-")[0], (bid + ask) / 2, "take" if s["how"] == "take" else "rest"
    p = s["ours"] if s["ours"] is None or s["side"] == "YES" else 1 - s["ours"]
    if s["arm"] == "RIDE":
        side = "YES" if mid >= 0.5 else "NO"
    elif s["arm"] == "FADE":
        side = "NO" if mid >= 0.5 else "YES"
    elif s["arm"] == "MOMENTUM":
        side = "YES" if mid > prev else "NO"
    elif s["arm"] == "POT_OF_GOLD":
        side = "YES" if mid < 0.5 else "NO"
    else:
        side = "YES" if p - ask - fee(series, ask, "take") >= bid - p - fee(series, 1 - bid, "take") else "NO"
    own_bid, own_ask = (bid, ask) if side == "YES" else (round(1 - ask, 4), round(1 - bid, 4))
    if way == "take":
        price = own_ask
    elif measured:
        price = round(own_bid + 0.01, 4)
    else:
        price = own_bid if own_bid > 0 else 0.01
    f = fee(series, price, way)
    ours = None if p is None else (p if side == "YES" else 1 - p)
    return side, price, round(f, 5), None if ours is None else round(ours - price - f, 4)


def main(quotes, draws, until):
    print("# 20 strings a sport, worked by hand\n\nPrice, side, fee and edge recomputed from the raw quote and the fee table. Nothing is graded on results.\n")
    wrong = 0
    for sport, game in GAMES.items():
        ((newest, prev, notes),) = RUN.newest_of(RUN.quote_passes([quotes], "T2", game, until), 12)
        ((_, _, out),) = RUN.board(newest, prev, draws, until, notes)
        cans = sorted((s for s in out["strings"] if s["can"]), key=lambda s: s["sid"])
        kinds = sorted({(s["arm"], "take" if s["how"] == "take" else "rest") for s in cans})
        picks = []
        for i in range(20):
            pool = [s for s in cans if (s["arm"], "take" if s["how"] == "take" else "rest") == kinds[i % len(kinds)]]
            picks.append(pool[(i // len(kinds) * 7919 + i * 131) % len(pool)])
        print(f"## {sport} {game}\n\n| line | arm | way | view | bid/ask | side | price | fee | edge | agrees |\n|---|---|---|---|---|---|---|---|---|---|")
        for s in picks:
            row = newest[(s["ticker"], "T2")]
            got = by_hand(s, row["yes_bid"], row["yes_ask"], prev.get((s["ticker"], "T2")), "rest" in s and s["how"] != "take")
            made = (s["side"], s["entry"], s["fee"], s["edge"])
            same = got[0] == made[0] and abs(got[1] - made[1]) < 1e-9 and abs(got[2] - made[2]) < 2e-5 and (
                got[3] == made[3] if None in (got[3], made[3]) else abs(got[3] - made[3]) <= 2e-4)
            wrong += not same
            print(f"| {s['ticker'].split('-', 2)[0]} {s['ticker'].rsplit('-', 1)[-1]} | {s['arm']} | {s['how']} | {s['view']} | "
                  f"{row['yes_bid']:g}/{row['yes_ask']:g} | {s['side']} | {s['entry']:g} | {s['fee']} | {s['edge']} | {'yes' if same else f'NO {got}'} |")
        print()
    print(f"{60 - wrong} of 60 agree.")


if __name__ == "__main__":
    main(*sys.argv[1:4])
