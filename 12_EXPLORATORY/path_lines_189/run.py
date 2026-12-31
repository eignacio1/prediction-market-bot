"""One saved night a sport through the lines part: answered, one voice, pushes, 20 rows by hand. Reads ``_raw/`` only (and the price archive for NFL).

    PYTHONPATH=src:. python3 12_EXPLORATORY/path_lines_189/run.py <price archive dir>

Row times are the saved game's ``as_of`` + 1 h (inside every band's limit); the age limit is measured apart (age.py) and tested."""
import json
import os
import random
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import numpy as np

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import own_centre as OC
from prediction_market_bot.board_draws import store
from prediction_market_bot.decision_trees import game_path as GP
from prediction_market_bot.decision_trees.game_path import lines
from prediction_market_bot.io_jsonl import open_jsonl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
RAW = HERE / "_raw"
MARKET = {"nba": {"GAME": "moneyline", "SPREAD": "spread", "TOTAL": "game_total", "TEAMTOTAL": "team_total"},
          "nfl": {"GAME": "moneyline", "SPREAD": "spread", "TOTAL": "game_total", "TEAMTOTAL": "team_total"},
          "nhl": {"GAME": "moneyline", "SPREAD": "puck_line", "TOTAL": "game_total"}}
HOURS = {"T1": 30.0, "T2": 6.0, "T3": 1.0}
PUSH_GAME = {"nba": 1.0, "nfl": 1.0, "nhl": 0.25}


def quotes(sport, archive):
    """Two-sided game-line quotes of the night: the saved runs' market lists; football's from the archive at the games' as_of."""
    if sport != "nfl":
        got = json.loads((RAW / "quotes" / f"{sport}_1228.json").read_text())
    else:
        latest = {}
        with open_jsonl(f"{archive}/prices_2026-12-29.jsonl") as fh:  # ledger-read-ok: streamed
            for line in fh:
                if '"KXNFL' not in line:
                    continue
                r = json.loads(line)
                if "2026-12-29T12:00:00Z" <= r["run_ts"] <= "2026-12-29T15:00:00Z":
                    latest[r["ticker"]] = r
        got = [{**r, "yes_bid": float(r["yes_bid"] or 0), "yes_ask": float(r["yes_ask"] or 0)} for r in latest.values()]
    pre = f"KX{sport.upper()}"
    out = []
    for q in got:
        series, bid, ask = q["ticker"].split("-")[0], q.get("yes_bid"), q.get("yes_ask")
        market = MARKET[sport].get(series[len(pre):]) if series.startswith(pre) else None
        if market and bid is not None and ask is not None and 0 < bid <= ask < 1:
            out.append((q["ticker"], market, float(bid), float(ask)))
    return sorted(out)


def rows(sport, qs, root, bands=HOURS):
    for ticker, market, bid, ask in qs:
        leg = L.parse_ticker(ticker)
        g = store.load(str(root), leg.game_key) if leg.kind else None
        if g is None:
            continue
        ts = (lines._time(g.as_of) + timedelta(hours=1)).isoformat()
        for band in bands:
            yield leg, {"sport": sport.upper(), "market_type": f"{sport.upper()}_{market.upper()}", "band": band, "market_ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0],
                        "yes_bid": bid, "yes_ask": ask, "ts_utc": ts, "horizon_hours_to_start": HOURS[band]}


def answer(row, root):
    got = GP.decide(row, {"draws_root": root, "prev_mid": (row["yes_bid"] + row["yes_ask"]) / 2, "ledger_path": "/nonexistent"}, env={"PM_GAME_PATH": "lines"})
    return got.get("game_decision")


def push(sport, root, out):
    """The same night with the home side stronger: 1 point, or a goal in a quarter of the draws. A tie the push makes goes to the home side.
    Football's saved game is re-centred on our margin, so its push moves that margin."""
    rng = random.Random(189)
    for p in sorted((root / sport).glob("*.npz")):
        g = store.load(str(root), f"{sport}:{p.stem}")
        if sport == "nfl":
            new = replace(g, inputs_stamp={**g.inputs_stamp, "game_rating_margin": str(float(g.inputs_stamp["game_rating_margin"]) + PUSH_GAME[sport])})
        else:
            add = np.array([1 if sport == "nba" or rng.random() < PUSH_GAME[sport] else 0 for _ in g.home], dtype=g.home.dtype)
            home = g.home + add
            home = home + ((home == g.away) & (add > 0)).astype(home.dtype)
            new = replace(g, home=home)
        store.save(str(out), new)


def flips(d, row, fee_of):
    """Does moving our price 3c either way change the lean's side?"""
    side = d["lean"]["side"]
    return any(GP.lean(d["our_p"] + step, row["yes_bid"], row["yes_ask"], *fee_of)["side"] != side for step in (0.03, -0.03))


def fees(ticker, bid, ask):
    from prediction_market_bot.quant.money import fee_rate
    s = ticker.split("-")[0]
    return fee_rate(s, ask), fee_rate(s, 1 - bid)


def one_voice(priced):
    """``priced``: {ticker: (leg, our_p)} of one game. A ladder never rises with its strike, the winner is at least every "wins by over N",
    and the two winners sum to 1 (football: at most 1, a tie pays neither)."""
    bad, ladders, ml = [], defaultdict(list), {}
    for t, (leg, p) in priced.items():
        if leg.kind == "ml":
            ml[leg.side] = p
        else:
            ladders[leg.kind, leg.side].append((leg.line, p, t))
    for key, rung in ladders.items():
        rung.sort()
        bad += [f"{b[2]} above {a[2]}" for a, b in zip(rung, rung[1:]) if b[1] > a[1] + 1e-9]
    for side, p in ml.items():
        bad += [f"{t} above its winner" for line, q, t in ladders.get(("spread", side), []) if line >= 1 and q > p + 1e-9]
    if len(ml) == 2 and not 0.97 <= sum(ml.values()) <= 1.0 + 2e-4:
        bad.append(f"winners sum to {sum(ml.values()):.4f}")
    return bad


def by_hand(leg, root, sport):
    """our_p from the raw arrays: no price_leg, no line_answers."""
    g = store.load(str(root), leg.game_key)
    w = np.ones(len(g.home))
    if "market_anchor" in g.inputs_stamp:
        w = OC.reweight(g, OC.our_margin(g), OC.market_total(g))["w"]
    home, away = g.home.astype(float), g.away.astype(float)
    mine, other = (home, away) if leg.side == "home" else (away, home)
    hit = {"ml": lambda: mine > other, "spread": lambda: mine - other >= leg.line, "total": lambda: home + away >= leg.line,
           "team_total": lambda: mine >= leg.line}[leg.kind]()
    return float((w * hit).sum() / w.sum())


def main(archive):
    draws, pushed = RAW / "draws", RAW / "pushed"
    report = {}
    for sport in ("nba", "nfl", "nhl"):
        push(sport, draws, pushed)
        qs = quotes(sport, archive)
        n, reasons, moved, game_moved, pick_moved = Counter(), Counter(), Counter(), Counter(), Counter()
        price_moved = Counter()
        games, sample, mismatch = defaultdict(dict), [], []
        all_rows = list(rows(sport, qs, draws))
        moved_game = [answer(row, pushed) for _, row in all_rows]
        with safe_out(HERE / f"night_{sport}.jsonl").open("w") as before, safe_out(HERE / f"night_{sport}_pushed.jsonl").open("w") as after:
            for (leg, row), e in zip(all_rows, moved_game):
                cell = GP.cell_of(row)
                d = answer(row, draws)
                key = (row["market_type"].lower().split("_", 1)[1], row["band"])
                if d is None:
                    n["uncovered", key] += 1
                    continue
                n["rows", key] += 1
                before.write(json.dumps({"cell": cell, "ticker": row["market_ticker"], "bid": row["yes_bid"], "ask": row["yes_ask"], **{k: d.get(k) for k in ("our_p", "pick", "no_price", "lean", "price_as_of", "basis")}}) + "\n")
                if d["our_p"] is None:
                    reasons[key[0], d["no_price"]] += 1
                    continue
                n["answered", key] += 1
                if row["band"] == "T3":
                    games[leg.game_key][row["market_ticker"]] = (leg, d["our_p"])
                    sample.append((leg, row, d))
                if 0.05 < d["our_p"] < 0.95:
                    n["inside", key] += 1
                    moved[key] += flips(d, row, fees(row["market_ticker"], row["yes_bid"], row["yes_ask"]))
                after.write(json.dumps({"cell": cell, "ticker": row["market_ticker"], **{k: e.get(k) for k in ("our_p", "pick", "no_price", "lean")}}) + "\n")
                price_moved[key] += e["our_p"] is not None and e["our_p"] != d["our_p"]
                if e["our_p"] is not None and 0.05 < d["our_p"] < 0.95:
                    n["pushed", key] += 1
                    game_moved[key] += e["lean"]["side"] != d["lean"]["side"]
                    pick_moved[key] += e["pick"] != d["pick"]
        random.Random(189).shuffle(sample)
        hand = []
        for leg, row, d in sample[:20]:
            p = by_hand(leg, draws, sport)
            fy, fn = fees(row["market_ticker"], row["yes_bid"], row["yes_ask"])
            yes, no = p - row["yes_ask"] - fy, row["yes_bid"] - p - fn
            side = ("YES" if yes >= no else "NO") if max(yes, no) > 0 else None
            ok = abs(p - d["our_p"]) < 2e-4 and side == d["lean"]["side"] and abs(max(yes, no) - d["lean"]["edge"]) < 2e-4
            hand.append(f"{row['market_ticker']} bid {row['yes_bid']} ask {row['yes_ask']} p {p:.4f} fee {fy:.4f}/{fn:.4f} -> {side} {max(yes, no):+.4f} {'ok' if ok else 'MISMATCH ' + json.dumps(d['lean'])}")
            mismatch += [] if ok else [row["market_ticker"]]
        broken = [b for priced in games.values() for b in one_voice(priced)]
        total = lambda c, what: sum(v for (w, _), v in c.items() if w == what)
        print(f"\n== {sport}: games {len(games)}, rows {total(n, 'rows')}, answered {total(n, 'answered')}, uncovered rows {total(n, 'uncovered')}")
        for market in MARKET[sport].values():
            for band in HOURS:
                k = (market, band)
                if n["rows", k]:
                    print(f"  {market:10} {band}: rows {n['rows', k]:4} answered {n['answered', k]:4} | 3c moves lean {moved[k]}/{n['inside', k]} | game push moves our_p {price_moved[k]}/{n['answered', k]}, lean side {game_moved[k]}/{n['pushed', k]}, pick {pick_moved[k]}")
                elif n["uncovered", k]:
                    print(f"  {market:10} {band}: {n['uncovered', k]} rows uncovered")
        inside = sum(v for (w, _), v in n.items() if w == "inside")
        print(f"  3c push: {sum(moved.values())}/{inside} = {sum(moved.values()) / max(inside, 1):.0%} · game push ({PUSH_GAME[sport]}): {sum(game_moved.values())}/{total(n, 'pushed')} = {sum(game_moved.values()) / max(total(n, 'pushed'), 1):.0%} · picks moved {sum(pick_moved.values())}")
        print("  reasons:", dict(reasons))
        print(f"  one voice: {len(broken)} contradictions over {len(games)} games", broken[:5])
        print(f"  by hand: {len(hand) - len(mismatch)}/{len(hand)} agree")
        report[sport] = hand
    safe_out(HERE / "by_hand.txt").write_text("".join(f"== {s}\n" + "\n".join(h) + "\n" for s, h in report.items()))


if __name__ == "__main__":
    os.environ.pop("PM_ONE_MACHINE", None)
    main(sys.argv[1])
