"""Stage 5 (block 190.5): a game opens as a few stories; under each, the strings that tell it; which to use together; and one order of all the rest.

OPTIONS ARE ROUTED, NEVER REMOVED: every string that can act gets a place in the order, and "no bet" is one place in it. A story is a set of the
game's own draws, so its chance and every string's chance inside it are counts of the same draws; where the draws cannot tell it, it starts from the
market's own ladder. Rule declared in ``12_EXPLORATORY/board_routes_190/SPEC.md``. Writes only ``story`` and ``route``; adds no string; sends
nothing; Kelly 0. No result is read."""
from __future__ import annotations

from itertools import combinations
from typing import Any, Mapping, Optional

import numpy as np

from prediction_market_bot.board_draws import pairs as P
from prediction_market_bot.board_draws import price, store
from prediction_market_bot.board_draws.legs import parse_ticker
from prediction_market_bot.c4_risk_engine import paper_stake as stake
from prediction_market_bot.decision_trees import exit_rules
from prediction_market_bot.decision_trees.structures import SAME_OPINION

# Per sport: runs away by, close within, slow total at most, fast total at least (SPEC table).
EDGES = {"nba": (12, 5, 217, 241), "nfl": (14, 3, 37, 52), "nhl": (3, 1, 4, 8)}
MAN_STAT = {"nba": "points", "nfl": "RECYDS", "nhl": "points"}
MAN_OVER, NHL_MAN_POINTS = 1.3, 2
MIN_STORY = 0.02         # a story in fewer draws than this is not opened
TELLS, TELLS_TIMES, TELLS_FLOOR = 0.15, 2.0, 0.05   # wins this much more inside the story, or (a longshot) this many times as often
TOP, MAX_SET = 20, 3
ADDS = 0.05              # a second or third string wins this often when the others all lose
MIN_KEPT, KEEP = 0.3, 0.8
UNIT_USD = stake.FLOOR_USD
STEP = {"backed": 0, "view": 1, "open": 2, "no_bet": 3, "loses": 4}
UNKNOWN = "link not known"
OURS = "our game"


def stories(g, home: str = "home", away: str = "away") -> dict:
    """{name: {"what", "mask" (bool per draw), "chance", "market_total"}} for the stories these draws can hold."""
    by, within, slow, fast = EDGES[g.sport]
    margin, total = np.asarray(g.home) - np.asarray(g.away), np.asarray(g.home) + np.asarray(g.away)
    out = {f"{home} runs away": (f"{home} by {by}+", margin >= by), f"{away} runs away": (f"{away} by {by}+", -margin >= by),
           "close at the end": (f"decided by {within} or less", np.abs(margin) <= within),
           "slow game": (f"{slow} or fewer scored in all", total <= slow), "fast game": (f"{fast} or more scored in all", total >= fast)}
    for side, code in (("home", home), ("away", away)):
        men = {who: v for (s, who, st), v in g.players.items() if s == side and st == MAN_STAT[g.sport]}
        if not men:
            continue
        who = max(sorted(men), key=lambda w: float(np.mean(men[w])))
        x, mid = np.asarray(men[who]), float(np.median(men[who]))
        if g.sport == "nhl":
            out[f"{who} goes off"] = (f"{code} {who} has {NHL_MAN_POINTS}+ points", x >= NHL_MAN_POINTS)
        elif mid > 0:
            out[f"{who} goes off"] = (f"{code} {who} {MAN_STAT[g.sport]} at least {MAN_OVER} x their own middle draw of {mid:g}", x >= MAN_OVER * mid)
    theirs = g.sport == "nfl"
    return {name: {"what": what, "mask": mask, "chance": float(mask.mean()), "market_total": theirs and name in ("slow game", "fast game")}
            for name, (what, mask) in out.items() if mask.mean() >= MIN_STORY}


def evidence(s: Mapping[str, Any]) -> tuple:
    """(state, words) for one string. "backed": its own record (and fills, if it waits). "view": a view's price alone. "open". "loses"."""
    w, f, waits = s.get("worth"), s.get("fills"), str(s.get("how")).startswith("rest@")
    said = f"net {w['net'] * 100:+.1f}c, error {w['se'] * 100:.1f}c, {w['games']} games ({w['scope']})" if w else ""
    if w and w["games"] >= stake.MIN_GAMES and w["net"] <= 0:
        return "loses", f"its record loses: {said}"
    good = bool(w) and w["games"] >= stake.MIN_GAMES
    thin = f"open to explore: its record is thin, {said}" if w else "open to explore: no record for this arm here"
    if waits:
        if good and f and f.get("filled"):
            return "backed", f"{said}, {f['filled']} of {f['orders']} filled"
        return "open", thin if not good else "open to explore: it has a net, but no fill of a waiting bid"
    if s["arm"] != "MODEL_FADE":
        return ("backed", said) if good else ("open", thin)
    view, edge = s.get("view") or OURS, s.get("edge")
    whose = "our price" if view == OURS else f"the {view} price"
    if edge is None or edge <= 0:
        return "open", f"open to explore: {whose} does not clear its cost"
    if good:
        return "backed", f"{whose} edge {edge * 100:+.1f}c and {said}"
    return "view", f"{whose} only: edge {edge * 100:+.1f}c, no record"


def _mids(strings: list) -> dict:
    """{ticker: the yes middle}, read back from the strings' own prices (a take pays the ask, a waiting bid joins the bid)."""
    bids, asks = {}, {}
    for s in strings:
        if s["entry"] is None:
            continue
        rest, yes = s["how"] != "take", s["side"] == "YES"
        (bids if rest == yes else asks)[s["ticker"]] = s["entry"] if yes else 1 - s["entry"]
    return {t: (bids.get(t, asks.get(t)) + asks.get(t, bids.get(t))) / 2 for t in {*bids, *asks}}


def bets(strings: list, g) -> tuple:
    """Strings that are one quote taken one way are one bet, whatever arm or band asked for it. Every string that can act is in one.
    ([bet, ...], {sid: why the trade does not exist now})"""
    mids, out, no = _mids(strings), {}, {}
    for s in strings:
        if not s["can"]:
            no[s["sid"]] = s["why_not"]
            continue
        key = (s["ticker"], s["side"], s["how"])
        b = out.get(key)
        if b is None:
            leg = parse_ticker(s["ticker"], s["side"].lower())
            wins, why = (None, "no draws given") if g is None else price.leg_array(g, leg)
            cost = s["entry"] + s["fee"]
            mid = mids[s["ticker"]] if s["side"] == "YES" else 1 - mids[s["ticker"]]
            b = out[key] = {"key": key, "leg": leg, "wins": wins, "cant_settle": None if wins is not None else why, "cost": cost, "mid": mid,
                            "toll": (cost - mid) / cost, "win": mid if wins is None else float(wins.mean()), "edge": None, "arms": []}
        if s.get("edge") is not None:
            b["edge"] = s["edge"] if b["edge"] is None else max(b["edge"], s["edge"])
        b["arms"].append((s["arm"], *evidence(s), s))
    for b in out.values():
        b["arm"], b["state"], b["why"], b["string"] = min(b["arms"], key=lambda a: (STEP[a[1]], a[0], a[3]["sid"]))
        b["has_record"] = any(a[3].get("worth") or a[3].get("fills") for a in b["arms"])
    return list(out.values()), no


def _phi(a: np.ndarray, b: np.ndarray) -> float:
    pa, pb = a.mean(), b.mean()
    spread = np.sqrt(pa * (1 - pa) * pb * (1 - pb))
    return 0.0 if spread == 0 else float(((a & b).mean() - pa * pb) / spread)


def _man(x) -> tuple:
    return (x.team, x.player, x.jersey, x.stat)


def together(a: dict, b: dict) -> tuple:
    """(phi or None, why they count as one and may not both be used or None, "draws" | "measured" | UNKNOWN)."""
    x, y = a["leg"], b["leg"]
    if x.ticker == y.ticker:
        return (1.0, "the same bet twice", "draws") if x.yes == y.yes else (-1.0, "the two sides of one line", "draws")
    men = (x.kind == "player") + (y.kind == "player")
    one_ladder = men == 2 and _man(x) == _man(y)
    if a["wins"] is None or b["wins"] is None:
        return (1.0, "two rungs of one ladder", "draws") if one_ladder else (None, None, UNKNOWN)
    phi, how = _phi(a["wins"], b["wins"]), "draws"
    if men and not one_ladder:
        rho, status, _ = P.LINKS.get(P.pair_key(x, y), (0.0, "untested", 0.0))
        how = "measured" if status == "accepted" else UNKNOWN
        if how == "measured" and x.sport == "nfl" and men == 2:  # GG-2189: the simulation links receivers far too strongly
            pa, pb = a["win"], b["win"]
            sign = (1 if x.yes else -1) * (1 if y.yes else -1)
            both = P.joint_all([pa, pb], P.matrix(2, [sign * rho]))
            spread = np.sqrt(pa * (1 - pa) * pb * (1 - pb))
            phi = 0.0 if spread == 0 else float((both - pa * pb) / spread)
    if phi >= SAME_OPINION:
        return phi, f"the same bet under two names (they win together, phi {phi:.2f})", how
    if phi <= -SAME_OPINION:
        return phi, f"opposite bets (phi {phi:.2f})", how
    return phi, None, how


def _alone(b: dict, mask: np.ndarray) -> float:
    """How much of the story one string keeps by itself (correlation over draws)."""
    w = b["wins"].astype(float)
    return 0.0 if w.std() == 0 or mask.std() == 0 else float(np.corrcoef(w, mask)[0, 1])


def _net_toll(b: dict) -> float:
    """What it costs to say it: the toll, less our positive edge per dollar (the one place our price enters a choice)."""
    return b["toll"] - max(b["edge"] or 0.0, 0.0) / b["cost"]


def _pool(tellers: list, states: tuple, mask: np.ndarray) -> list:
    """The strings one search looks at (a search limit, not a cut: all of them stay in the order)."""
    got = [b for b in tellers if b["state"] in states]
    takes = {b["key"][:2] for b in got if b["key"][2] == "take"}
    got = [b for b in got if b["key"][2] == "take" or b["state"] == "backed" or b["key"][:2] not in takes]
    return sorted(got, key=lambda b: (b["state"] != "backed", -_alone(b, mask), _net_toll(b), b["key"]))[:TOP]


def choose(tellers: list, mask: np.ndarray, link) -> dict:
    """The strings of one story to use together. {"set", "kept", "toll", "all_lose", "link_unknown", "rule_1835", "why_none"}"""
    none = {"set": [], "kept": None, "toll": None, "all_lose": None, "link_unknown": False, "rule_1835": [], "why_none": None}
    need_record = any(b["has_record"] for b in tellers)
    reason = "every string that tells it has a losing record" if tellers else "no listed string tells it"
    for states in (("backed",), ("view", "open")):
        ok = _pool(tellers, states, mask)
        if not ok:
            continue
        pay = np.array([b["wins"] / b["cost"] - 1.0 for b in ok], dtype=float)
        cov = np.atleast_2d(np.cov(np.vstack([pay, mask.astype(float)]), bias=True))
        cross, var_s = cov[:-1, -1], cov[-1, -1]
        found = []
        for k in range(1, min(MAX_SET, len(ok)) + 1):
            for ix in combinations(range(len(ok)), k):
                if any(link(ok[i], ok[j])[1] for i, j in combinations(ix, 2)):
                    continue
                if need_record and all(ok[i]["state"] == "view" for i in ix):
                    continue
                var = cov[np.ix_(ix, ix)].sum()
                if var <= 0 or var_s <= 0:
                    continue
                kept = float(cross[list(ix)].sum() / np.sqrt(var * var_s))
                if k > 1 and any(_adds(ok, ix, i) < ADDS for i in ix):
                    continue
                found.append((ix, kept))
        if not found:
            reason = "only our price says this here, while other strings that tell it have a record"
            continue
        best = max(kept for _, kept in found)
        if best < MIN_KEPT:
            reason = f"nothing keeps enough of the story (best {best:.2f}, needs {MIN_KEPT})"
            continue
        near = [(ix, kept, float(np.mean([_net_toll(ok[i]) for i in ix])), float((~np.logical_or.reduce([ok[i]["wins"] for i in ix])).mean()))
                for ix, kept in found if kept >= KEEP * best]
        ix, kept, _, lose = min(near, key=lambda c: (round(c[2], 4), len(c[0]), -c[1]))
        toll = float(np.mean([ok[i]["toll"] for i in ix]))
        old = min(near, key=lambda c: (round(c[3], 4), len(c[0]), -c[1]))[0]
        unknown = any(link(ok[i], ok[j])[2] == UNKNOWN for i, j in combinations(ix, 2))
        if unknown:  # worst case: they all lose as often as the likeliest loser allows
            lose = min(1 - ok[i]["win"] for i in ix)
        return {**none, "set": [ok[i] for i in ix], "kept": kept, "toll": toll, "all_lose": lose, "link_unknown": unknown,
                "rule_1835": [ok[i] for i in old]}
    return {**none, "why_none": reason}


def choose_rung(tellers: list, st: Mapping[str, Any]) -> dict:
    """A story with no draws behind it: one ladder is one bet, so one rung, by the same keep-then-net-toll rule as a set."""
    none = {"set": [], "kept": None, "toll": None, "all_lose": None, "link_unknown": False, "rule_1835": [], "why_none": None}
    if st["from"] == "news":
        return {**none, "why_none": "news names no price rule; its strings are listed"}
    c, reason = st["chance"], "every string that tells it has a losing record" if tellers else "no listed string tells it"

    def keeps(b):  # correlation of "the rung wins" with "the story happens", from the two chances
        spread = np.sqrt(b["mid"] * (1 - b["mid"]) * c * (1 - c))
        return 0.0 if spread == 0 else float((b["inside"] - b["mid"]) * c / spread)

    for states in (("backed",), ("view", "open")):
        ok = [b for b in tellers if b["state"] in states]
        best = max((keeps(b) for b in ok), default=0.0)
        if best < MIN_KEPT:
            reason = f"nothing keeps enough of the story (best {best:.2f}, needs {MIN_KEPT})" if ok else reason
            continue
        b = min((b for b in ok if keeps(b) >= KEEP * best), key=lambda b: (b["key"][2] != "take", round(_net_toll(b), 4), -keeps(b), b["key"]))
        return {**none, "set": [b], "kept": keeps(b), "toll": b["toll"], "all_lose": 1 - b["mid"]}
    return {**none, "why_none": reason}


def _adds(ok: list, ix: tuple, i: int) -> float:
    """How often string i wins in the draws where the others of the set all lose."""
    rest = ~np.logical_or.reduce([ok[j]["wins"] for j in ix if j != i])
    return float(ok[i]["wins"][rest].mean()) if rest.any() else 0.0


def ladder_stories(found: list, sport: str, have: Mapping[str, Any]) -> dict:
    """Stories the draws cannot tell, from the market's own ladder: chance = the line's middle price; only rungs of that ladder tell it,
    nested, so each rung's chance inside and outside follows from the two prices."""
    by, _, slow, fast = EDGES[sport]
    yes = [b for b in found if b["leg"].yes and b["leg"].line is not None and b["leg"].period is None]

    def near(group: list, line: float):
        at = min(group, key=lambda b: (abs(b["leg"].line - line), b["leg"].line, b["key"]), default=None)
        return at if at is not None and abs(at["leg"].line - line) <= 1.0 else None

    wanted = []  # (name, what, the ladder's rungs, the line, True when the story is the line NOT being reached)
    for team in sorted({b["leg"].team for b in yes if b["leg"].kind == "spread"}):
        wanted.append((f"{team} runs away", f"{team} by {by}+", [b for b in yes if b["leg"].kind == "spread" and b["leg"].team == team], by, False))
    totals = [b for b in yes if b["leg"].kind == "total"]
    wanted += [("fast game", f"{fast} or more scored in all", totals, fast, False), ("slow game", f"{slow} or fewer scored in all", totals, slow + 1, True)]
    men = [b for b in yes if sport == "nhl" and b["leg"].kind == "player" and b["leg"].stat == MAN_STAT[sport]
           and near([b], NHL_MAN_POINTS) is not None]
    for team in sorted({b["leg"].team for b in men}):
        top = max((b for b in men if b["leg"].team == team), key=lambda b: (b["mid"], b["key"]))
        rungs = [b for b in yes if b["leg"].kind == "player" and _man(b["leg"]) == _man(top["leg"])]
        wanted.append((f"{top['leg'].player} goes off", f"{team} {top['leg'].player} has {NHL_MAN_POINTS}+ points", rungs, NHL_MAN_POINTS, False))
    out = {}
    for name, what, rungs, line, under in wanted:
        at = near(rungs, line)
        if name in have or at is None:
            continue
        over = at["mid"]
        chance = 1 - over if under else over
        if not MIN_STORY <= chance < 1:
            continue
        tickers, inside = {b["leg"].ticker for b in rungs}, {}
        for b in (b for b in found if b["leg"].ticker in tickers):
            p, n = b["mid"] if b["leg"].yes else 1 - b["mid"], b["leg"].line  # p: the middle price of the line being reached
            past = n >= at["leg"].line
            # chance of the rung's YES given the story's line is reached, and given it is not
            hit, miss = (min(p / over, 1.0), 0.0) if past else (1.0, min(max((p - over) / (1 - over), 0.0), 1.0))
            here, there = (miss, hit) if under else (hit, miss)
            inside[b["key"]] = (here, there) if b["leg"].yes else (1 - here, 1 - there)
        out[name] = {"what": what, "chance": float(chance), "market_total": True, "from": "the market's ladder", "rungs": inside}
    return out


def news_stories(found: list, news) -> dict:
    """A dated fact about the game as a story with no chance given: the strings on the lines it names are listed under it."""
    out = {}
    for item in news or []:
        if not isinstance(item, Mapping) or not item.get("text"):
            continue
        keys = {b["key"]: (None, None) for b in found if b["leg"].ticker in set(item.get("tickers") or ())}
        if keys:
            out[f"news: {item['text']}"] = {"what": "from news; no chance given", "chance": None, "market_total": False, "from": "news", "rungs": keys}
    return out


def _tells(inside: float, win: float) -> bool:
    return inside - win >= TELLS or (inside >= TELLS_FLOOR and inside >= TELLS_TIMES * win)


def plan(strings: list, g, sport: str = "", news=None) -> dict:
    """One game: its stories, the strings under each, the set for each, one route across them, and one order of every bet."""
    found, no = bets(strings, g)
    sport = (g.sport if g is not None else sport or next((b["leg"].sport for b in found if b["leg"].sport), "")).lower()
    home = next((b["leg"].home for b in found if b["leg"].home), "home")
    away = next((b["leg"].away for b in found if b["leg"].away), "away")
    links: dict = {}

    def link(a, b):
        k = (a["key"], b["key"])
        if k not in links:
            links[k] = links[(b["key"], a["key"])] = together(a, b)
        return links[k]

    have = {} if g is None else {n: {**st, "from": "the market's total" if st["market_total"] else "our game"}
                                 for n, st in stories(g, home, away).items()}
    if sport in EDGES:
        have.update(ladder_stories(found, sport, have))
    have.update(news_stories(found, news))
    for b in found:
        b["in"], b["out"], b["tells"], b["lift"] = {}, {}, [], 0.0
    out, route = {}, []
    for name, st in sorted(have.items(), key=lambda kv: -(kv[1]["chance"] or 0)):
        mask, tellers = st.get("mask"), []
        for b in found:
            if mask is not None:
                if b["wins"] is None:
                    continue
                inside = float(b["wins"][mask].mean())
                outside = float(b["wins"][~mask].mean()) if (~mask).any() else 0.0
                win = b["win"]
            elif b["key"] in st["rungs"]:
                inside, outside = st["rungs"][b["key"]]
                win = b["mid"]
            else:
                continue
            b["in"][name], b["out"][name] = inside, outside
            if inside is None or _tells(inside, win):
                b["tells"].append(name)
                b["lift"] = max(b["lift"], (inside or 0.0) / b["cost"])
                tellers.append({**b, "inside": inside, "src": b})
        if mask is not None:
            picked = choose(tellers, mask, link)
        else:
            picked = choose_rung(tellers, st)
        out[name] = {**{k: v for k, v in st.items() if k not in ("mask", "rungs")}, "tellers": tellers, **picked}
        for b in picked["set"]:
            src = b["src"]
            clash = next(((c, why) for c in route for why in [link(c, src)[1]] if why), None)
            if clash is None:
                src["stories"] = [name]
                route.append(src)
            elif (link(clash[0], src)[0] or 0) >= SAME_OPINION:
                kept = clash[0]
                # one bet twice: the cheaper toll stays (SPEC 8), if it can sit with everything else already in the route
                if src is not kept and src["toll"] < kept["toll"] and not any(link(c, src)[1] for c in route if c is not kept):
                    src["stories"] = [*kept["stories"], name]
                    route[route.index(kept)] = src
                    kept["left"] = f"the same bet as a cheaper one in the route ({src['key'][0]})"
                else:
                    kept["stories"].append(name)
                    if src is not kept:
                        src["left"] = f"the same bet as one already in the route ({kept['key'][0]})"
            else:
                src["left"] = f"left out of the game's route: {clash[1]} ({clash[0]['key'][0]})"
    on = {b["key"]: i for i, b in enumerate(route)}
    order = sorted(found, key=lambda b: (b["key"] not in on, on.get(b["key"], 0), STEP[b["state"]], not b["tells"], -b["lift"],
                                         -(b["edge"] if b["edge"] is not None else 0.0), b["toll"], b["key"]))
    at = next((i for i, b in enumerate(order) if b["key"] not in on and STEP[b["state"]] > STEP["no_bet"]), len(order))
    reasons = sorted({st["why_none"] for st in out.values() if st["why_none"]})
    no_bet = {"at": 1 if not route else at + 1, "chosen": not route,
              "why": ("; ".join(reasons) or "no story could be opened") if not route else "below the route and every string not shown to lose"}
    return {"stories": out, "route": route, "bets": found, "order": order, "no_bet": no_bet, "no": no, "home": home, "away": away, "link": link,
            "price_alone": sum(b["state"] == "view" and (b["string"].get("view") or OURS) == OURS for b in route)}


def parlays(p: dict, model_id: str = "") -> list:
    """Each pair of the route as one ticket: the joint chance beside the product. No venue quote exists, so none is ever chosen."""
    out = []
    for a, b in combinations(p["route"], 2):
        phi, _, how = p["link"](a, b)
        refused = price.refused_together([a["leg"], b["leg"]], model_id)
        pa, pb = a["win"], b["win"]
        both = None if phi is None or refused else pa * pb + phi * float(np.sqrt(pa * (1 - pa) * pb * (1 - pb)))
        out.append({"legs": [a["string"]["sid"], b["string"]["sid"]], "chance": both, "if_unrelated": pa * pb, "link": how,
                    "why_not": "no combo quote" if not refused else f"no combo quote; {refused}"})
    return out


def sizes(p: dict) -> dict:
    """Paper only, {bet key: size}. The game's unit is split evenly over the route; strings whose link is not known are taken to be one
    bet (the worst case) and share one slice."""
    groups: list = []
    for b in p["route"]:
        mine = [g for g in groups if any(p["link"](b, c)[2] == UNKNOWN for c in g)]
        groups = [g for g in groups if g not in mine] + [[b, *(c for g in mine for c in g)]]
    out = {}
    for group in groups:
        for b in group:
            w, n = b["string"].get("worth"), len(groups) * len(group)
            by = stake.size(True, stake.Record(w["net"], w["games"], w["se"]) if w else None, b["cost"], b["key"][1].lower())
            out[b["key"]] = {"flat_usd": round(UNIT_USD / n, 4), "by_reason_usd": round(by.usd / n, 4), "by_reason_why": by.why, "kelly": 0.0,
                             "shared_with": len(group) - 1}
    return out


def way_out(b: dict) -> dict:
    measured = b["leg"].sport == "nba" and b["leg"].kind == "ml"
    return {"rule": exit_rules.RULE_MAP[exit_rules.kind_of(b["string"]["entry"])],
            "measured": "held beat every way out on NBA winners (W177.3, old prices)" if measured else "not measured"}


def _draws(ctx: Mapping[str, Any]):
    g = ctx.get("draws")
    if g is None and ctx.get("draws_root") and ctx.get("game_key"):
        g = store.load(str(ctx["draws_root"]), ctx["game_key"])
    return g


def annotate(strings: list, p: dict) -> list:
    """Write ``story`` and ``route`` on every string from one game's plan. Every string that can act gets its place in the game's order."""
    by_sid = {a[3]["sid"]: (b, a) for b in p["bets"] for a in b["arms"]}
    place = {b["key"]: i for i, b in enumerate(p["order"])}
    ranked = sorted(by_sid, key=lambda sid: (place[by_sid[sid][0]["key"]], sid != by_sid[sid][0]["string"]["sid"], STEP[by_sid[sid][1][1]], sid))
    order = {sid: i + 1 for i, sid in enumerate(ranked)}
    on, size = {b["key"] for b in p["route"]}, sizes(p)
    for s in strings:
        if s["sid"] not in by_sid:
            s["story"], s["route"] = None, {"use": False, "order": None, "why": p["no"][s["sid"]]}
            continue
        b, (arm, state, why, _) = by_sid[s["sid"]]
        s["story"] = {"win": b["win"], "tells": b["tells"], "in": {n: b["in"][n] for n in b["tells"]},
                      "out": {n: b["out"][n] for n in b["tells"]}} if b["cant_settle"] is None or b["tells"] else None
        head = {"order": order[s["sid"]], "of": len(order), "state": state}
        if b["key"] in on and b["string"]["sid"] == s["sid"]:
            unknown = any(p["link"](b, c)[2] == UNKNOWN for c in p["route"] if c is not b)
            s["route"] = {"use": True, "why": why, **head, "stories": b["stories"], "link": UNKNOWN if unknown else "known",
                          "size": size[b["key"]], "exit": way_out(b)}
            continue
        if b["key"] in on:
            said = f"this quote is already used, under {b['arm']}"
        elif b.get("left"):
            said = b["left"]
        else:
            said = next((f"behind the route: {w} ({c['key'][0]})" for c in p["route"] for w in [p["link"](c, b)[1]] if w), why)
        if b["cant_settle"]:
            said += f"; {UNKNOWN}: the draws cannot settle it ({b['cant_settle']})"
        elif not b["tells"]:
            said += "; tells none of the stories"
        s["route"] = {"use": False, "why": said, **head}
    return strings


def apply(strings: list, ctx: Mapping[str, Any]) -> list:
    g = _draws(ctx)
    games: dict = {}
    for s in strings:
        games.setdefault(s["game"], []).append(s)
    for one in games.values():
        annotate(one, plan(one, g, str(ctx.get("sport") or ""), ctx.get("news")))
    return strings
