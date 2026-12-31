"""One page a sport from a saved night: stories, strings, prices, the choice. No result is read; nothing is sent.
    python pages.py <path_lines_189 folder of the 189.1 copy>"""
from __future__ import annotations

import collections
import json
import sys
from datetime import timedelta
from itertools import combinations
from pathlib import Path

from prediction_market_bot.board_draws import price, store
from prediction_market_bot.board_draws.legs import parse_ticker
from prediction_market_bot.decision_trees import game_board as B
from prediction_market_bot.decision_trees.game_board import routes as R
from prediction_market_bot.decision_trees.game_path import lines

HERE = Path(__file__).resolve().parent
GAMES = {"nba": "26DEC28CLEBOS", "nfl": "27JAN03DETCHI", "nhl": "26DEC28TBCAR"}
ENV = {B.SWITCH: "arms,routes"}


def night(sport: str, root: Path):
    """[(ticker, bid, ask)] of the game: the saved quotes (every line listed), football's from the saved game-line rows."""
    if sport == "nfl":
        got = [json.loads(x) for x in (root / "night_nfl.jsonl").read_text().splitlines()]
        got = {r["ticker"]: (r["bid"], r["ask"]) for r in got}
    else:
        got = {q["ticker"]: (q.get("yes_bid"), q.get("yes_ask")) for q in json.loads((root / "_raw/quotes" / f"{sport}_1228.json").read_text())}
    return [(t, float(b), float(a)) for t, (b, a) in sorted(got.items())
            if t.split("-")[1] == GAMES[sport] and b is not None and a is not None and 0 < float(b) <= float(a) < 1]


def rows(sport: str, root: Path, bands=("T3",)):
    g = store.load(str(root / "_raw/draws"), f"{sport}:{GAMES[sport]}")
    ts = (lines._time(g.as_of) + timedelta(hours=1)).isoformat()
    out = []
    for ticker, bid, ask in night(sport, root):
        series = ticker.split("-")[0]
        wins, why = price.leg_array(g, parse_ticker(ticker))
        for band in bands:
            row = {"sport": sport.upper(), "market_type": f"{sport.upper()}_{series[len('KX' + sport.upper()):]}", "band": band,
                   "market_ticker": ticker, "yes_bid": bid, "yes_ask": ask, "ts_utc": ts}
            out.append((row, {"our_p": None if wins is None else float(wins.mean()), "no_price": why, "price_as_of": str(g.as_of)}))
    return g, out


def words(b: dict) -> str:
    leg, yes = b["leg"], b["key"][1] == "YES"
    who = leg.team or ""
    if leg.kind == "player":
        what = f"{who} {leg.player} {leg.stat} {leg.line:g}+"
    elif leg.kind == "total":
        what = f"total {leg.line:g}+"
    elif leg.kind == "winmargin":
        what = f"{who} wins by {leg.line:g}" + (f" to {leg.hi:g}" if leg.hi is not None else "+")
    else:
        what = {"ml": f"{who} wins", "spread": f"{who} wins by {leg.line:g}+", "team_total": f"{who} scores {leg.line:g}+", "tie": "a tie"}[leg.kind]
    period = f" ({leg.period})" if leg.period else ""
    how = "buy" if b["key"][2] == "take" else "wait to buy at"
    return f"{'' if yes else 'NOT: '}{what}{period}, {how} {b['cost']:.2f}"


def page(sport: str, root: Path) -> str:
    g, given = rows(sport, root)
    got = B.build(given, {"sport": sport.upper(), "game_key": f"{sport}:{GAMES[sport]}", "draws": g}, ENV)
    assert not got["notes"], got["notes"][:3]
    strings = got["strings"]
    p = R.plan(strings, g)
    head = [f"# {p['away']} at {p['home']} ({sport.upper()}, {GAMES[sport]}), saved night, shadow only", "",
            f"Draws: {g.n:,} from `{g.model_id}` as of {g.as_of}. Strings: {len(strings):,}; distinct quotes (bets): {len(p['bets']):,}. "
            "No arm record and no fill record is on main yet, so ride, fade, momentum, longshot and waiting bids all read "
            "\"open to explore\"; only our own price can back a string here. No combo quote exists. No result was read."]
    if not g.players:
        head.append("These saved draws hold no players: there is no man story, and player lines cannot be settled.")
    if sport == "nfl":
        head.append("The slow and fast stories are the market's total (Kalshi's), not ours.")
    route = p["route"]
    head += ["", "## The game's route", ""]
    if not route:
        head.append("**None.** No string has evidence behind it that also keeps a story.")
    else:
        head += ["| use | stories | flat $ | by-reason $ | backed by | way out |", "|---|---|---|---|---|---|"]
        for b in route:
            sz, out = R.sizes(b, len(route)), R.way_out(b)
            head.append(f"| {words(b)} | {', '.join(b['stories'])} | {sz['flat_usd']:.2f} | {sz['by_reason_usd']:.2f} | {b['why']} | {out['rule']}; {out['measured']} |")
        head.append(f"\n**The unwelcome truth: {p['price_alone']} of {len(route)} chosen strings rest on our price alone.**")
        # pairs the route took from one story; every other pair is in R.parlays too
        same = [x for x in R.parlays(route, p["links"], g.model_id)
                if set.intersection(*(set(b["stories"]) for b in route if b["string"]["sid"] in x["legs"]))]
        phis = [(p["links"].get((a["key"], b["key"]), R.together(a, b))[0], a, b) for a, b in combinations(route, 2)]
        if phis:
            phi, a, b = max(phis, key=lambda t: t[0])
            head.append(f"Most alike two in the route (1.00 = one bet twice, {R.SAME_OPINION} is the line): {phi:.2f}, ({words(a)}) and ({words(b)}).")
        if same:
            head += ["", "Pairs from one story as one ticket (never chosen: no combo quote):"]
        for x in same:
            a, c = (next(words(b) for b in route if b["string"]["sid"] == sid) for sid in x["legs"])
            head.append(f"- ({a}) + ({c}): {x['chance']:.3f} by us, {x['if_unrelated']:.3f} if unrelated.")
    head += ["", "## Stories", "", "| story | rule | chance | strings that tell it | chosen | kept | all lose at once | best single alone loses | 183.5's rule would take |",
             "|---|---|---|---|---|---|---|---|---|"]
    for name, st in p["stories"].items():
        single = min((1 - b["win"] for b in st["set"]), default=None)
        head.append("| {} | {} | {:.1%} | {} | {} | {} | {} | {} | {} |".format(
            name + (" (market's total)" if st["market_total"] else ""), st["what"], st["chance"], len(st["tellers"]),
            " + ".join(words(b) for b in st["set"]) or f"none: {st['why_none']}", "-" if st["kept"] is None else f"{st['kept']:.2f}",
            "-" if st["all_lose"] is None else f"{st['all_lose']:.2f}", "-" if single is None else f"{single:.2f}",
            " + ".join(words(b) for b in st["rule_1835"]) or "-"))
    for name, st in p["stories"].items():
        head += ["", f"### {name}: {st['chance']:.1%} of draws", ""]
        if not st["tellers"]:
            head.append("No listed string tells it.")
            continue
        head += ["| string | wins overall | inside story | outside | toll | evidence |", "|---|---|---|---|---|---|"]
        top = sorted(st["tellers"], key=lambda b: (-b["inside"] / b["cost"], b["key"]))
        for b in top[:12]:
            head.append(f"| {words(b)} | {b['win']:.2f} | {b['inside']:.2f} | {b['out'][name]:.2f} | {b['toll']:+.3f} | {b['why']} |")
        if len(top) > 12:
            head.append(f"| ... {len(top) - 12} more tell it (all listed below) | | | | | |")
    R.annotate(strings, p)
    why: dict = collections.defaultdict(list)
    for b in p["bets"]:
        if b not in route:
            why[b["string"]["route"]["why"]].append(words(b))
    head += ["", "## Every other quote, with its reason", ""]
    for reason, got_ in sorted(why.items(), key=lambda kv: -len(kv[1])):
        head.append(f"**{reason}** ({len(got_)}): " + "; ".join(got_) + "\n")
    dead = collections.Counter(p["no"].values())
    head += ["## Strings that are not a bet at all", "", *(f"- {r}: {n} strings" for r, n in dead.most_common())]
    return "\n".join(head) + "\n"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for sport in GAMES:
        (HERE / f"PAGE_{sport}.md").write_text(page(sport, root))
        print(sport, "written")
