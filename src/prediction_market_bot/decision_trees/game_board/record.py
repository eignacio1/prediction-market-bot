"""W190.4, the record stage: what a string's orders did (``fills``) and what its trade was worth before (``worth``). Pure.

A thin string leans on its group: value = w x own + (1 - w) x parent, w = games / (games + K), applied from the broadest level that has any
game down to the string's own cell. Games are counted, never orders. Nothing is ranked and nothing is picked.

``ctx["records"]`` is a list mixing rows of ``scripts/fills_back.py`` (``kind`` "fills"; "sealed" and "no_string" rows are ignored) and lesson
rows of ``one_machine`` (``night:ARM:when`` -> that arm's take strings; ``rest_worth:side[:pLO-HI]`` -> every arm's waiting string on that side,
a replay one tick inside: a waiting bid is a way in, whichever arm chose the side).
A fill never writes a worth. 12_EXPLORATORY/board_record_190/SPEC.md."""
from __future__ import annotations

import math
import re
from typing import Any, Iterable, Mapping, Optional

from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.quant.variance import clustered_mean

K = 10.0                                        # games at which a cell weighs as much as its parent
LEVELS = ("all", "sport", "market", "market_price", "own", "own_price")      # broadest first
SCOPE = {"market_price": "market"}
_REPLAY = re.compile(r"^rest_worth:(over|under)(?::p(\d+)-(\d+))?$")


def way_of(how: str) -> str:
    return "rest" if str(how).startswith("rest") else "take"


def price_band(price: Optional[float]) -> str:
    """The own price in 20c bands: "p00-20" ... "p80-100". "" when no price."""
    if price is None or not 0 < price < 1:
        return ""
    lo = min(80, int(price * 100 + 1e-9) // 20 * 20)
    return f"p{lo:02d}-{lo + 20}"


def _key(level: str, r: Mapping) -> Optional[tuple]:
    """The group of ``level`` that a record or a string belongs to; None when it cannot belong to one."""
    head = (r["arm"], r["way"])
    side = r["side"] if r.get("sided") else ""          # over and under are different trades; only replay rows say which
    if level == "all":
        return head + (side,)
    if level == "sport":
        return (r["sport"],) + head + (side,)
    if level == "market":
        return (r["sport"], r["market"]) + head + (side,)
    if level == "market_price":
        return (r["sport"], r["market"]) + head + (side, r["price"]) if r.get("sided") and r.get("price") else None
    if r.get("sided") or not r.get("band"):
        return None
    own = (r["sport"], r["market"], r["band"], "" if r.get("sideless") else r["side"]) + head
    if level == "own":
        return own
    return own + (r["price"],) if r.get("price") else None


def lean(chain: list, k: float = K) -> Optional[tuple]:
    """[(level, value, se, games)] broadest first -> (value, se, games, scope) of the narrowest level, leaned on those above."""
    out = None
    for level, value, se, games in chain:
        if out is None:
            out = (value, se, games, level)
            continue
        w = games / (games + k)
        out = (w * value + (1 - w) * out[0], math.sqrt((w * se) ** 2 + ((1 - w) * out[1]) ** 2), games, level)
    return out


def rate_of(rows: list) -> dict:
    """Fill record of a group: orders and filled are counts, games are clusters, se never under the add-one binomial on games."""
    games: dict = {}
    secs: list = []
    for r in rows:
        for g, (n, f) in r["by_game"].items():
            a = games.setdefault(g, [0, 0])
            a[0], a[1] = a[0] + n, a[1] + f
        secs += r.get("secs") or []
    orders, filled, n = sum(a[0] for a in games.values()), sum(a[1] for a in games.values()), len(games)
    y = [1.0] * filled + [0.0] * (orders - filled)
    who = [g for g, a in games.items() for _ in range(a[1])] + [g for g, a in games.items() for _ in range(a[0] - a[1])]
    se = clustered_mean(y, who)["se"] if n > 1 else 0.0
    p = (sum(a[1] / a[0] for a in games.values()) + 1) / (n + 2)
    secs.sort()
    median = None if not secs else (secs[(len(secs) - 1) // 2] + secs[len(secs) // 2]) / 2
    return {"orders": orders, "filled": filled, "games": n, "rate": filled / orders, "se": max(se, math.sqrt(p * (1 - p) / (n + 2))), "median_s": median}


def worth_of(rows: list) -> dict:
    """Worth of a group of settled rows: games-weighted net. Rows that share games do not shrink the error."""
    total = sum(r["games"] for r in rows)
    named = set().union(*(r.get("codes") or set() for r in rows))
    distinct = len(named) + sum(r["games"] for r in rows if not r.get("codes"))
    net = sum(r["games"] * r["value"] for r in rows) / total
    se = math.sqrt(sum((r["games"] * r["se"]) ** 2 for r in rows)) / total * math.sqrt(max(1.0, total / distinct))
    return {"net": net, "se": se, "games": distinct, "sources": sorted({r["source"] for r in rows})}


def worth_rows(records: Iterable[Mapping]) -> list:
    """Lesson rows -> one shape. Night rows are taking the ask; replay rows are a bid waiting one tick inside (the newest of each kept)."""
    night, replay = {}, {}
    for r in records:
        name = str(r.get("name", ""))
        if r.get("layer") != "execution" or r.get("value") is None or not r.get("games") or r.get("se") is None:
            continue
        base = {"sport": str(r["sport"]).upper(), "market": str(r["market"]).upper(), "value": float(r["value"]), "se": float(r["se"]), "games": int(r["games"])}
        hit = _REPLAY.match(name)
        if name.startswith("night:"):
            arm = name[len("night:"):].split(":", 1)[0]
            codes = {t.split("-")[1] for t in r.get("tickers") or () if "-" in t}
            night[(base["sport"], base["market"], r["band"], name, str(r.get("through")))] = dict(
                base, arm=arm, way="take", band=r["band"], side="", sideless=True, price="", codes=codes, source="settled night rows")
        elif hit:
            side = "YES" if hit.group(1) == "over" else "NO"
            price = f"p{hit.group(2)}-{hit.group(3)}" if hit.group(2) else ""
            key, when = (base["sport"], base["market"], side, price), (str(r.get("through")), base["games"])
            if key not in replay or when > replay[key][0]:
                replay[key] = (when, dict(base, arm=OM.REST, way="rest", band=None, side=side, sided=True, price=price,
                                          source="resting replay, one tick inside"))
    # a night row is "sideless": it says what the arm did, whichever side that was
    return list(night.values()) + [v for _, v in replay.values()]


def _groups(rows: list) -> dict:
    out: dict = {}
    for r in rows:
        for level in LEVELS:
            key = _key(level, r)
            # a bucketed replay row is a slice of the unbucketed one: it counts in its bucket only
            if key is not None and not (r.get("sided") and r.get("price") and level != "market_price"):
                out.setdefault((level, key), []).append(r)
    return out


def _band_of(entry: Optional[float], rows: dict, s: Mapping) -> str:
    """The replay's own price buckets are not ours (p00-15, p15-35 ...): the one that holds this entry."""
    if entry is None:
        return ""
    for level, key in rows:
        if level == "market_price" and key[:-1] == (s["sport"], s["market"], s["arm"], s["way"], s["side"]):
            lo, hi = key[-1][1:].split("-")
            if int(lo) <= entry * 100 < int(hi):
                return key[-1]
    return ""


def _chain(s: Mapping, groups: dict, summarise, value: str) -> tuple:
    found = {}
    for level in LEVELS:
        key = _key(level, s)
        if key is not None and (level, key) in groups:
            found[level] = summarise(groups[(level, key)])
    chain = [(level, found[level][value], found[level]["se"], found[level]["games"]) for level in LEVELS if level in found]
    return lean(chain), found


def apply(strings: list, ctx: Mapping[str, Any]) -> list:
    """Set ``fills`` and ``worth`` on each string from ``ctx["records"]``; None where nothing at any level. Every other field as given."""
    records = ctx.get("records")
    if records is None:
        raise ValueError("records not given")
    sport = str(ctx.get("sport", "")).upper()
    fill_groups = _groups([r for r in records if r.get("kind") == "fills"])
    worth_groups = _groups(worth_rows(records))
    for s in strings:
        market, band = s["cell"].split("|")[0].upper(), s["cell"].split("|")[-1]
        way = way_of(s["how"])
        me = {"sport": sport, "market": market, "band": band, "arm": s["arm"], "side": s["side"] or "", "way": way}
        s["fills"] = s["worth"] = None

        got, found = _chain(dict(me, price=price_band(s["entry"])), fill_groups, rate_of, "rate")
        if got:
            rate, se, games, level = got
            raw = found[level]
            s["fills"] = {"orders": raw["orders"], "filled": raw["filled"], "median_s": raw["median_s"], "rate": round(rate, 4),
                          "se": round(se, 4), "games": games, "scope": "demo:" + SCOPE.get(level, level)}

        sided = way == "rest"
        probe = dict(me, arm=OM.REST if sided else me["arm"], sided=sided, sideless=not sided, price="")
        if sided:
            probe["price"] = _band_of(s["entry"], worth_groups, probe)
        got, found = _chain(probe, worth_groups, worth_of, "net")
        if got:
            net, se, games, level = got
            s["worth"] = {"net": round(net, 5), "se": round(se, 5), "games": games, "scope": SCOPE.get(level, level),
                          "source": "; ".join(found[level]["sources"])}
    return strings
