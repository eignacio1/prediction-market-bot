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


def rows(sport: str, root: Path, bands=("T3",), priced=True):
    g = store.load(str(root / "_raw/draws"), f"{sport}:{GAMES[sport]}")
    ts = (lines._time(g.as_of) + timedelta(hours=1)).isoformat()
    out = []
    for ticker, bid, ask in night(sport, root):
        series = ticker.split("-")[0]
        wins, why = price.leg_array(g, parse_ticker(ticker))
        for band in bands:
            row = {"sport": sport.upper(), "market_type": f"{sport.upper()}_{series[len('KX' + sport.upper()):]}", "band": band,
                   "market_ticker": ticker, "yes_bid": bid, "yes_ask": ask, "ts_utc": ts}
            our = None if wins is None or not priced else float(wins.mean())
            out.append((row, {"our_p": our, "no_price": why, "price_as_of": str(g.as_of)}))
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
        what = {"ml": f"{who} wins", "tie": "a tie"}.get(leg.kind)
        if what is None and leg.kind in ("spread", "team_total") and leg.line is not None:
            what = f"{who} wins by {leg.line:g}+" if leg.kind == "spread" else f"{who} scores {leg.line:g}+"
        what = what or leg.ticker
    period = f" ({leg.period})" if leg.period else ""
    how = "buy" if b["key"][2] == "take" else "wait to buy at"
    return f"{'' if yes else 'NOT: '}{what}{period}, {how} {b['cost']:.2f}"


def page(sport: str, root: Path) -> str:
    g, given = rows(sport, root)
    got = B.build(given, {"sport": sport.upper(), "game_key": f"{sport}:{GAMES[sport]}", "draws": g}, ENV)
    assert not got["notes"], got["notes"][:3]
    strings = got["strings"]
    p = R.plan(strings, g)
    R.annotate(strings, p)
    head = [f"# {p['away']} at {p['home']} ({sport.upper()}, {GAMES[sport]}), saved night, shadow only", "",
            f"Draws: {g.n:,} from `{g.model_id}` as of {g.as_of}. Strings: {len(strings):,}; {len(strings) - len(p['no']):,} can act and every one "
            f"has a place in the order below ({len(p['order']):,} distinct quotes and ways in). No arm record and no fill record is on main yet, so "
            "everything but our own price reads \"open to explore\". No combo quote exists. No result was read."]
    if not g.players:
        head.append("These saved draws hold no players: a man's story comes from the market's ladder (where one is listed), and our game "
                    "cannot settle player lines, so their link to anything is not known.")
    if sport == "nfl":
        head.append("The slow and fast stories are the market's total (Kalshi's), not ours.")
    route, size = p["route"], R.sizes(p)
    head += ["", "## The game's route", ""]
    if not route:
        head.append(f"**No bet:** {p['no_bet']['why']}.")
    else:
        head += ["| use | stories | flat $ | by-reason $ | what is behind it | way out |", "|---|---|---|---|---|---|"]
        for b in route:
            sz, out = size[b["key"]], R.way_out(b)
            shared = f" ({R.UNKNOWN})" if sz["shared_with"] else ""
            head.append(f"| {words(b)} | {', '.join(b['stories'])} | {sz['flat_usd']:.2f}{shared} | {sz['by_reason_usd']:.2f} | {b['why']} | {out['rule']}; {out['measured']} |")
        head.append(f"\n**The unwelcome truth: {p['price_alone']} of {len(route)} chosen strings rest on our price alone.**")
        phis = [(phi, a, b) for a, b in combinations(route, 2) for phi in [p["link"](a, b)[0]] if phi is not None]
        if phis:
            phi, a, b = max(phis, key=lambda t: t[0])
            head.append(f"Most alike two in the route (1.00 = one bet twice, {R.SAME_OPINION} is the line): {phi:.2f}, ({words(a)}) and ({words(b)}).")
        same = [x for x in R.parlays(p, g.model_id)
                if set.intersection(*(set(b["stories"]) for b in route if b["string"]["sid"] in x["legs"]))]
        if same:
            head += ["", "Pairs from one story as one ticket (never chosen: no combo quote):"]
        for x in same:
            a, c = (next(words(b) for b in route if b["string"]["sid"] == sid) for sid in x["legs"])
            said = "joint chance not given" if x["chance"] is None else f"{x['chance']:.3f} by the draws"
            head.append(f"- ({a}) + ({c}): {said}, {x['if_unrelated']:.3f} if unrelated; {x['link']}.")
    head += ["", "## Stories", "", "| story | from | rule | chance | strings that tell it | chosen | kept | all lose at once | best single alone loses | 183.5's rule would take |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for name, st in p["stories"].items():
        single = min((1 - b["win"] for b in st["set"]), default=None)
        head.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            name, st["from"], st["what"], "-" if st["chance"] is None else f"{st['chance']:.1%}", len(st["tellers"]),
            " + ".join(words(b) for b in st["set"]) or f"none: {st['why_none']}", "-" if st["kept"] is None else f"{st['kept']:.2f}",
            "-" if st["all_lose"] is None else f"{st['all_lose']:.2f}{' (worst case)' if st['link_unknown'] else ''}",
            "-" if single is None else f"{single:.2f}", " + ".join(words(b) for b in st["rule_1835"]) or "-"))
    for name, st in p["stories"].items():
        head += ["", f"### {name}: the {min(len(st['tellers']), 12)} that win most inside it per dollar, of {len(st['tellers'])} that tell it", ""]
        if not st["tellers"]:
            head.append("No listed string tells it.")
            continue
        head += ["| string | wins overall | inside story | outside | toll | evidence |", "|---|---|---|---|---|---|"]
        top = sorted(st["tellers"], key=lambda b: (-(b["inside"] or 0) / b["cost"], b["key"]))
        for b in top[:12]:
            num = lambda v: "-" if v is None else f"{v:.2f}"  # noqa: E731
            head.append(f"| {words(b)} | {b['win']:.2f} | {num(b['inside'])} | {num(b['out'][name])} | {b['toll']:+.3f} | {b['why']} |")
    place = {b["key"]: i for i, b in enumerate(p["order"])}
    head += ["", "## The whole order", "",
             "One line per quote and way in; the arms asking for it are named. \"win\" is the draws' count, or the market's middle price (m) where "
             "the draws cannot settle it.", "", "| # | string | arms | win | state | why it sits here |", "|---|---|---|---|---|---|"]
    for b in p["order"]:
        i = place[b["key"]] + 1
        if i == p["no_bet"]["at"]:
            head.append(f"| - | **no bet** (one option the trees can route to{', chosen' if p['no_bet']['chosen'] else ''}) | | | | {p['no_bet']['why']} |")
        arms = ", ".join(sorted({a[0] for a in b["arms"]}))
        used = b["string"]["route"]
        why = "**used**: " + used["why"] if used["use"] else used["why"]
        head.append(f"| {i} | {words(b)} | {arms} | {b['win']:.2f}{'m' if b['cant_settle'] else ''} | {b['state']} | {why.replace('|', '/')} |")
    if p["no_bet"]["at"] > len(p["order"]):
        head.append(f"| - | **no bet** (one option the trees can route to) | | | | {p['no_bet']['why']} |")
    dead = collections.Counter(p["no"].values())
    head += ["", "## Trades that do not exist right now", "", *(f"- {r}: {n} strings" for r, n in dead.most_common())]
    return "\n".join(head) + "\n"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for sport in GAMES:
        (HERE / f"PAGE_{sport}.md").write_text(page(sport, root))
        print(sport, "written")
