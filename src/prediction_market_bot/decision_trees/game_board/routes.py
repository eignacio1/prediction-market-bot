"""Stage 5 (block 190.5): a game opens as a few stories; under each, the strings that tell it; then which to use together, or none and why.

A story is a set of the game's own draws, so its chance and every string's chance inside it are counts of the same draws. Rule declared in
``12_EXPLORATORY/board_routes_190/SPEC.md``. Writes only ``story`` and ``route``; adds no string; sends nothing; Kelly 0. No result is read."""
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
TELLS = 0.15             # chance inside the story minus chance overall
COST_BAND = (0.05, 0.95)
TOP, MAX_SET = 20, 3
ADDS = 0.05              # a second or third string wins this often when the others all lose
MIN_KEPT, KEEP = 0.3, 0.8
UNIT_USD = stake.FLOOR_USD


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
    """(state, words) for one string: "backed" (its own record or its fills), "price_alone", "open", "loses"."""
    arm, w, f = s["arm"], s.get("worth"), s.get("fills")
    good = bool(w) and w["games"] >= stake.MIN_GAMES and w["net"] > 0
    said = f"net {w['net'] * 100:+.1f}c, error {w['se'] * 100:.1f}c, {w['games']} games ({w['scope']})" if w else "no record"
    if arm == "REST":
        if not (w and f and f.get("filled")):
            return "open", "open to explore: a waiting bid needs fills and a net"
        return ("backed", f"{said}, {f['filled']} of {f['orders']} filled") if good else ("loses", f"its record: {said}")
    if arm == "MODEL_FADE":
        if s.get("edge") is None or s["edge"] <= 0:
            return "loses" if w else "open", "our price does not clear its cost"
        if w is None:
            return "price_alone", f"our price only: edge {s['edge'] * 100:+.1f}c, no record"
        return ("backed", f"edge {s['edge'] * 100:+.1f}c and {said}") if good else ("loses", f"its record: {said}")
    if w is None:
        return "open", "open to explore: no record for this arm here"
    return ("backed", said) if good else ("loses", f"its record: {said}")


_RANK = {"backed": 0, "price_alone": 1, "loses": 2, "open": 3}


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
    """Strings that are one quote taken one way are one bet, whatever arm or band asked for it.
    ([bet, ...], {sid: why it is not a bet})"""
    mids, out, no = _mids(strings), {}, {}
    for s in strings:
        if not s["can"]:
            no[s["sid"]] = s["why_not"]
            continue
        key = (s["ticker"], s["side"], s["how"])
        b = out.get(key)
        if b is None:
            leg = parse_ticker(s["ticker"], s["side"].lower())
            wins, why = price.leg_array(g, leg)
            if wins is None:
                no[s["sid"]] = f"the draws cannot settle it: {why}"
                continue
            cost = s["entry"] + s["fee"]
            mid = mids[s["ticker"]] if s["side"] == "YES" else 1 - mids[s["ticker"]]
            b = out[key] = {"key": key, "leg": leg, "wins": wins, "cost": cost, "toll": (cost - mid) / cost, "win": float(wins.mean()), "arms": []}
        b["arms"].append((s["arm"], *evidence(s), s))
    for b in out.values():
        b["arm"], b["state"], b["why"], b["string"] = min(b["arms"], key=lambda a: _RANK[a[1]])
        b["has_record"] = any(a[3].get("worth") or a[3].get("fills") for a in b["arms"])
    return list(out.values()), no


def _phi(a: np.ndarray, b: np.ndarray) -> float:
    pa, pb = a.mean(), b.mean()
    spread = np.sqrt(pa * (1 - pa) * pb * (1 - pb))
    return 0.0 if spread == 0 else float(((a & b).mean() - pa * pb) / spread)


def together(a: dict, b: dict) -> tuple:
    """(phi of the two win patterns, why they may not both be used or None)."""
    x, y = a["leg"], b["leg"]
    if x.ticker == y.ticker:
        return (1.0, "the same bet twice") if x.yes == y.yes else (-1.0, "the two sides of one line")
    phi = _phi(a["wins"], b["wins"])
    men = (x.kind == "player") + (y.kind == "player")
    if men and not (men == 2 and (x.team, x.player, x.jersey, x.stat) == (y.team, y.player, y.jersey, y.stat)):
        rho, status, _ = P.LINKS.get(P.pair_key(x, y), (0.0, "untested", 0.0))
        if status != "accepted":
            return phi, "nothing has measured how these two move together"
        if x.sport == "nfl" and men == 2:  # GG-2189: the simulation links receivers far too strongly
            pa, pb = a["win"], b["win"]
            sign = (1 if x.yes else -1) * (1 if y.yes else -1)
            both = P.joint_all([pa, pb], P.matrix(2, [sign * rho]))
            spread = np.sqrt(pa * (1 - pa) * pb * (1 - pb))
            phi = 0.0 if spread == 0 else float((both - pa * pb) / spread)
    if phi >= SAME_OPINION:
        return phi, f"the same bet under two names (they win together, phi {phi:.2f})"
    if phi <= -SAME_OPINION:
        return phi, f"opposite bets (phi {phi:.2f})"
    return phi, None


def choose(tellers: list, mask: np.ndarray, links: dict) -> dict:
    """The strings of one story to use together. {"set", "kept", "toll", "all_lose", "rule_1835", "why_none"}"""
    none = {"set": [], "kept": None, "toll": None, "all_lose": None, "rule_1835": [], "why_none": None}
    ok = [b for b in tellers if b["state"] in ("backed", "price_alone")]
    if not ok:
        return {**none, "why_none": "no string that tells it has evidence behind it" if tellers else "no listed string tells it"}
    ok.sort(key=lambda b: (b["state"] != "backed", -b["inside"] / b["cost"], b["key"]))
    ok = ok[:TOP]
    need_record = any(b["has_record"] for b in tellers)
    pay = np.array([b["wins"] / b["cost"] - 1.0 for b in ok], dtype=float)
    cov = np.atleast_2d(np.cov(np.vstack([pay, mask.astype(float)]), bias=True))
    cross, var_s = cov[:-1, -1], cov[-1, -1]
    found = []
    for k in range(1, min(MAX_SET, len(ok)) + 1):
        for ix in combinations(range(len(ok)), k):
            if any(links[(ok[i]["key"], ok[j]["key"])][1] for i, j in combinations(ix, 2)):
                continue
            if need_record and not any(ok[i]["state"] == "backed" for i in ix):
                continue
            var = cov[np.ix_(ix, ix)].sum()
            if var <= 0 or var_s <= 0:
                continue
            kept = float(cross[list(ix)].sum() / np.sqrt(var * var_s))
            if k > 1 and any(_adds(ok, ix, i) < ADDS for i in ix):
                continue
            found.append((ix, kept))
    if not found:
        return {**none, "why_none": "only our price says this here, while other strings that tell it have a record"}
    best = max(kept for _, kept in found)
    if best < MIN_KEPT:
        return {**none, "why_none": f"nothing keeps enough of the story (best {best:.2f}, needs {MIN_KEPT})"}
    near = [(ix, kept, float(np.mean([ok[i]["toll"] for i in ix])), float((~np.logical_or.reduce([ok[i]["wins"] for i in ix])).mean()))
            for ix, kept in found if kept >= KEEP * best]
    ix, kept, toll, lose = min(near, key=lambda c: (round(c[2], 4), len(c[0]), -c[1]))
    old = min(near, key=lambda c: (round(c[3], 4), len(c[0]), -c[1]))[0]
    return {"set": [ok[i] for i in ix], "kept": kept, "toll": toll, "all_lose": lose, "rule_1835": [ok[i] for i in old], "why_none": None}


def _adds(ok: list, ix: tuple, i: int) -> float:
    """How often string i wins in the draws where the others of the set all lose."""
    rest = ~np.logical_or.reduce([ok[j]["wins"] for j in ix if j != i])
    return float(ok[i]["wins"][rest].mean()) if rest.any() else 0.0


def plan(strings: list, g) -> dict:
    """One game: its stories, the strings under each, the set for each, and one route across them."""
    found, no = bets(strings, g)
    home = next((b["leg"].home for b in found if b["leg"].home), "home")
    away = next((b["leg"].away for b in found if b["leg"].away), "away")
    links: dict = {}

    def link(a, b):
        k = (a["key"], b["key"])
        if k not in links:
            links[k] = links[(b["key"], a["key"])] = together(a, b)
        return links[k]

    out, route = {}, []
    for name, st in sorted(stories(g, home, away).items(), key=lambda kv: -kv[1]["chance"]):
        mask, tellers = st["mask"], []
        for b in found:
            inside = float(b["wins"][mask].mean())
            b.setdefault("in", {})[name] = inside
            b.setdefault("out", {})[name] = float(b["wins"][~mask].mean()) if (~mask).any() else 0.0
            if inside - b["win"] >= TELLS and COST_BAND[0] <= b["cost"] <= COST_BAND[1]:
                tellers.append({**b, "inside": inside, "src": b})
        ready = sorted((b for b in tellers if b["state"] in ("backed", "price_alone")),
                       key=lambda b: (b["state"] != "backed", -b["inside"] / b["cost"], b["key"]))[:TOP]
        for a, b in combinations(ready, 2):
            link(a, b)
        picked = choose(tellers, mask, links)
        out[name] = {**{k: v for k, v in st.items() if k != "mask"}, "tellers": tellers, **picked}
        for b in picked["set"]:
            src = b["src"]
            clash = next(((c, why) for c in route for _, why in [link(c, src)] if why), None)
            if clash is None:
                src["stories"] = [name]
                route.append(src)
            elif link(clash[0], src)[0] >= SAME_OPINION:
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
    return {"stories": out, "route": route, "bets": found, "no": no, "home": home, "away": away, "links": links,
            "price_alone": sum(b["state"] == "price_alone" for b in route)}


def parlays(route: list, links: dict, model_id: str = "") -> list:
    """Each usable pair of the route as one ticket: our joint chance beside the product. No venue quote exists, so none is ever chosen."""
    out = []
    for a, b in combinations(route, 2):
        phi, why = links.get((a["key"], b["key"])) or together(a, b)
        if why or price.refused_together([a["leg"], b["leg"]], model_id):
            continue
        pa, pb = a["win"], b["win"]
        out.append({"legs": [a["string"]["sid"], b["string"]["sid"]], "chance": pa * pb + phi * float(np.sqrt(pa * (1 - pa) * pb * (1 - pb))),
                    "if_unrelated": pa * pb, "why_not": "no combo quote"})
    return out


def sizes(b: dict, n: int) -> dict:
    """Paper only: the game's unit split evenly, beside the stake its own record would give it."""
    w = b["string"].get("worth")
    rec = stake.Record(w["net"], w["games"], w["se"]) if w else None
    by = stake.size(True, rec, b["cost"], b["key"][1].lower())
    return {"flat_usd": round(UNIT_USD / n, 4), "by_reason_usd": round(by.usd / n, 4), "by_reason_why": by.why, "kelly": 0.0}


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
    """Write ``story`` and ``route`` on every string from one game's plan."""
    by_sid = {a[3]["sid"]: (b, a) for b in p["bets"] for a in b["arms"]}
    on = {b["key"] for b in p["route"]}
    for s in strings:
        if s["sid"] not in by_sid:
            s["story"], s["route"] = None, {"use": False, "why": p["no"].get(s["sid"], "not a bet")}
            continue
        b, (arm, state, why, _) = by_sid[s["sid"]]
        tells = [n for n, st in p["stories"].items() if any(t["key"] == b["key"] for t in st["tellers"])]
        s["story"] = {"win": b["win"], "tells": tells, "in": {n: b["in"][n] for n in tells}, "out": {n: b["out"][n] for n in tells}}
        if b["key"] in on and b["string"]["sid"] == s["sid"]:
            s["route"] = {"use": True, "why": why, "stories": b["stories"], "size": sizes(b, len(p["route"])), "exit": way_out(b)}
            continue
        if b["key"] in on:
            said = f"this quote is already used, under {b['arm']}"
        elif not COST_BAND[0] <= b["cost"] <= COST_BAND[1]:
            said = f"costs {b['cost']:.2f}: outside {COST_BAND[0]} to {COST_BAND[1]}"
        elif not tells:
            said = "tells no story here"
        elif state not in ("backed", "price_alone"):
            said = why
        elif b.get("left"):
            said = b["left"]
        else:
            said = next((f"passed over: {w} ({c['key'][0]})" for c in p["route"] for w in [p["links"].get((c["key"], b["key"]), (0, None))[1]] if w),
                        "passed over: the chosen set keeps the story for less toll")
        s["route"] = {"use": False, "why": said}
    return strings


def apply(strings: list, ctx: Mapping[str, Any]) -> list:
    g = _draws(ctx)
    if g is None:
        for s in strings:
            s["story"], s["route"] = None, {"use": False, "why": "the game's draws are not given"}
        return strings
    games: dict = {}
    for s in strings:
        games.setdefault(s["game"], []).append(s)
    for one in games.values():
        annotate(one, plan(one, g))
    return strings
