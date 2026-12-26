"""W183.4: which link a settled price's miss belongs to (SPEC.md). Pure: rows and final scores in, records and lesson rows out. No file, no network.

A record is judged at the FIRST pre-start row of (ticker, price version), so that news arriving later can be read as the mid's move to the last
pre-start row. ``dual`` (the old map's arm, LEAF-MAP-FWD's rows) is never read. A lesson is a measured number with its error and game count,
not a test: it arms nothing."""
from __future__ import annotations

import math
import re
from collections import defaultdict
from datetime import datetime, timezone
from typing import Iterable, Mapping, Optional

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.quant.variance import clustered_mean, partial_pool

GAME_KINDS = ("ml", "spread", "total", "team_total")
LATE_MOVE = 0.05          # a mid move of 5c or more toward the result counts as news that arrived after the price
GAME_MISS = {"nba": (13.0, 18.0), "nfl": (13.0, 13.5), "nhl": (2.4, 2.4)}   # about one sd of (margin, total) miss
MIN_GAMES = 2
SOURCE = "W183.4 attribution of board_ledger_settle rows"


def _num(x) -> Optional[float]:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def parse_utc(x) -> Optional[datetime]:
    try:
        d = datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def stamps(row: Mapping) -> Mapping:
    return (row.get("draws") or {}).get("inputs_stamp") or {}


def our_price(row: Mapping) -> tuple:
    """(price, which) = prop_shape_p, else anchored_p, else engine_p."""
    for key, which in (("prop_shape_p", "shape"), ("anchored_p", "anchored"), ("engine_p", "engine")):
        v = _num(row.get(key))
        if v is not None:
            return v, which
    return None, None


def price_version(row: Mapping) -> str:
    """Which model and switches built the price: never a timestamp or a fitted value."""
    d, s = row.get("draws") or {}, stamps(row)
    _, which = our_price(row)
    parts = [str(which), str(d.get("model_id") or "no_model")]
    sha = re.search(r"sha\s+(\w{4,})", str(s.get("engine_params", "")))
    if sha:
        parts.append(sha.group(1)[:7])
    if s.get("means"):
        parts.append(str(s["means"]).split(" (")[0].replace(" ", "_"))
    if s.get("players_follow_game"):
        parts.append(str(s["players_follow_game"]).split(" ")[0])
    if s.get("season_shifts") and not str(s["season_shifts"]).startswith("not applied"):
        parts.append("shifts")
    return "+".join(parts)


def mid_of(row: Mapping) -> Optional[float]:
    b, a = _num(row.get("yes_bid")), _num(row.get("yes_ask"))
    b, a = b or 0.0, 1.0 if a is None else a
    if (b <= 0 and a >= 1) or a < b:
        return None
    return (b + a) / 2


def tip_of(row: Mapping) -> Optional[datetime]:
    return parse_utc(stamps(row).get("tip_utc"))


def pre_start(row: Mapping) -> bool:
    """Priced before the game began. A row with no start time is kept only when it says its horizon is positive."""
    tip, ts = tip_of(row), parse_utc(row.get("ts"))
    if ts is None:
        return False
    if tip is not None:
        return ts < tip
    h = _num(row.get("horizon_hours_to_start"))
    return row.get("band") is not None or (h is not None and h > 0)


def select(rows: Iterable[Mapping], sealed=lambda r: False) -> tuple:
    """(judged, counts). One row per (ticker, price version): the first pre-start one, carrying ``last_mid`` (the ticker's last pre-start mid)."""
    first: dict = {}
    last: dict = {}
    n: dict = defaultdict(int)
    for r in rows:
        if sealed(r):
            n["sealed"] += 1
            continue
        if r.get("row_source") == "combo" or _num(r.get("outcome")) is None:
            n["no_outcome_or_combo"] += 1
            continue
        if not pre_start(r):
            n["not_pre_start"] += 1
            continue
        tk, ts, mid = r["ticker"], str(r.get("ts")), mid_of(r)
        if mid is not None and (tk not in last or ts > last[tk][0]):
            last[tk] = (ts, mid)
        if our_price(r)[0] is None:
            n["no_price"] += 1
            continue
        key = (tk, price_version(r))
        if key not in first or ts < str(first[key].get("ts")):
            first[key] = {k: r.get(k) for k in ("ticker", "ts", "sport", "game_key", "family", "band", "leg", "outcome", "yes_bid", "yes_ask",
                                                "prop_shape_p", "anchored_p", "engine_p", "draws", "arm", "candidate_arms")}
    out = []
    for key in sorted(first):
        r = first[key]
        seen = last.get(key[0])
        out.append({**r, "last_mid": seen[1] if seen and seen[0] > str(r.get("ts")) else None})
    n["judged"] = len(out)
    return out, dict(n)


def engine_means(row: Mapping) -> Optional[tuple]:
    m = re.match(r"\s*(-?[\d.]+)\s*/\s*(-?[\d.]+)", str(stamps(row).get("mean_margin_total", "")))
    return (float(m.group(1)), float(m.group(2))) if m else None


def game_miss(row: Mapping, final: Optional[tuple]) -> Optional[tuple]:
    """(margin miss, total miss) in points: final minus the engine's mean. None when either side is missing."""
    means = engine_means(row)
    return None if means is None or final is None else (final[0] - means[0], final[1] - means[1])


def split(row: Mapping, final: Optional[tuple] = None) -> dict:
    """One judged row against what happened. ``final`` = (home margin, total) or None. The ladder: information, game, price; else unexplained.
    A link is named only when a field shows it moved."""
    y, p, mid = float(row["outcome"]), our_price(row)[0], mid_of(row)
    leg = row.get("leg") or {}
    err = y - p
    miss = game_miss(row, final)
    rec = {"ticker": row["ticker"], "sport": row.get("sport"), "market": row.get("family") or "?", "band": row.get("band") or "*",
           "game": row.get("game_key") or row["ticker"], "version": price_version(row), "p": p, "y": y, "err": err, "mid": mid,
           "ll_vs_mid": None if mid is None else _ll(p, y) - _ll(mid, y), "did_not_play": None, "late_move": None,
           "game_miss": miss, "choice": "not read", "fill": "not read", "tip": tip_of(row)}
    if leg.get("kind") == "player":
        rec["did_not_play"] = 1.0 if 0.0 < y < 1.0 else 0.0
    if mid is not None and row.get("last_mid") is not None:
        rec["late_move"] = row["last_mid"] - mid
    arm, cands = row.get("arm"), row.get("candidate_arms") or {}
    if arm:
        c = cands.get(arm) or {}
        price, side = _num(c.get("price")), c.get("side")
        rec["choice"] = "no bet" if arm == "NO_BET" or price is None else "net %+.4f" % ((y if side == "YES" else 1 - y) - price - fee(price))
    sd = GAME_MISS.get(rec["sport"])
    late = rec["late_move"]
    if rec["did_not_play"]:
        link = "information"
    elif late is not None and abs(late) >= LATE_MOVE and late * err > 0:
        link = "information"
    elif miss and sd and leg.get("kind") in GAME_KINDS and _beyond(leg, miss, sd):
        link = "information+game"
    elif mid is not None and abs(err) > abs(y - mid) + 1e-9:
        link = "price"
    else:
        link = "unexplained"
    rec["link"] = link
    return rec


def _beyond(leg: Mapping, miss: tuple, sd: tuple) -> bool:
    kind = leg.get("kind")
    if kind in ("ml", "spread"):
        return abs(miss[0]) > sd[0]
    if kind == "total":
        return abs(miss[1]) > sd[1]
    return abs(miss[0]) > sd[0] or abs(miss[1]) > sd[1]


def _ll(p: float, y: float) -> float:
    p = min(max(p, 0.005), 0.995)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def fee(price: float) -> float:
    return math.ceil(7 * price * (1 - price) - 1e-9) / 100.0


def by_link(records: Iterable[Mapping]) -> dict:
    """{sport: {link: {rows, games, share of squared error}}}."""
    out: dict = defaultdict(lambda: defaultdict(lambda: [0, set(), 0.0]))
    for r in records:
        c = out[r["sport"]][r["link"]]
        c[0] += 1
        c[1].add(r["game"])
        c[2] += r["err"] ** 2
    res = {}
    for sport, links in sorted(out.items()):
        tot = sum(c[2] for c in links.values()) or 1.0
        res[sport] = {k: {"rows": c[0], "games": len(c[1]), "share": round(c[2] / tot, 3)} for k, c in sorted(links.items())}
    return res


# ---------------------------------------------------------------- lessons
def _measure(recs: list, field: str) -> Optional[tuple]:
    """(mean, se, games) of ``field``, clustered by game; the se is floored at a binary's own noise over that many games."""
    got = [r for r in recs if r.get(field) is not None]
    if not got:
        return None
    m = clustered_mean([r[field] for r in got], [r["game"] for r in got])
    g = m["n_clusters"]
    if g < MIN_GAMES:
        return None
    if field == "ll_vs_mid":
        floor = 1e-4
    elif field == "did_not_play":
        floor = math.sqrt(max(m["mean"] * (1 - m["mean"]), 0.01) / g)
    else:
        floor = math.sqrt(sum(r["p"] * (1 - r["p"]) for r in got) / len(got) / g)
    return m["mean"], max(m["se"], floor), g


def _pooled(children: dict, parent: Optional[tuple]) -> dict:
    """{label: (value, se)}: each child shrunk toward the level above. tau comes from the siblings; with one child it takes the parent's noise."""
    if parent is None:
        return {k: v[:2] for k, v in children.items()}
    mu, se_mu = parent[0], parent[1]
    tau2 = 0.0
    if len(children) >= 2:
        tau2 = partial_pool({k: v[:2] for k, v in children.items()})["tau"] ** 2
    out = {}
    for k, (m, s, _) in children.items():
        b = s * s / (s * s + tau2)
        out[k] = (b * mu + (1 - b) * m, math.sqrt((1 - b) * s * s + b * b * se_mu * se_mu))
    return out


def lessons(records: Iterable[Mapping], layer: str, name: str, field: str) -> list:
    """Lesson rows of ``field`` by sport, then market, then band, per price version (in ``name``), each shrunk toward the level above."""
    records = [r for r in records if r.get(field) is not None]
    out: list = []
    versions = sorted({(r["sport"], r["version"]) for r in records})
    for sport, version in versions:
        mine = [r for r in records if r["sport"] == sport and r["version"] == version]
        through = max((r["tip"] for r in mine if r["tip"]), default=None)
        if through is None:
            continue

        def row(market, band, value, se, games, sport=sport, version=version, through=through):
            return {"layer": layer, "name": f"{name}:{version}", "sport": sport, "market": market, "band": band, "value": round(value, 5),
                    "se": round(se, 5), "games": games, "through": through.strftime("%Y-%m-%d"), "source": SOURCE}

        top = _measure(mine, field)
        if top is None:
            continue
        out.append(row("*", "*", top[0], top[1], top[2]))
        markets = {m: got for m in sorted({r["market"] for r in mine}) if (got := _measure([r for r in mine if r["market"] == m], field))}
        shrunk = _pooled(markets, top)
        for m, (value, se) in shrunk.items():
            out.append(row(m, "*", value, se, markets[m][2]))
            sub = [r for r in mine if r["market"] == m]
            bands = {b: got for b in sorted({r["band"] for r in sub} - {"*"}) if (got := _measure([r for r in sub if r["band"] == b], field))}
            for b, (bv, bse) in _pooled(bands, (value, se)).items():
                out.append(row(m, b, bv, bse, bands[b][2]))
    return out


def all_lessons(records: list) -> dict:
    """{"game": [...], "information": [...]} for the two files."""
    return {"game": lessons(records, "game", "price_error", "err") + lessons(records, "game", "ll_vs_mid", "ll_vs_mid"),
            "information": lessons(records, "information", "did_not_play", "did_not_play") + lessons(records, "information", "late_move", "late_move")}


def kalshi_from_final(ticker: str, margin: float, total: float) -> Optional[int]:
    """The result a final score implies for a full-game ticker (home margin, total), else None."""
    leg = L.parse_ticker(ticker)
    if leg.kind not in GAME_KINDS or leg.period is not None:
        return None
    if leg.kind == "total":
        return int(L.settles_yes(leg, total))
    mine = margin if leg.side == "home" else -margin
    if leg.kind == "ml":
        return int(mine > 0) if mine else None
    return int(L.settles_yes(leg, mine if leg.kind == "spread" else (total + mine) / 2))


def truth_check(outcomes: Mapping[str, float], finals: Mapping[str, tuple]) -> dict:
    """N of M: Kalshi's settlement against the final score, per sport. ``outcomes`` = {ticker: result}; ``finals`` = {game_key: (margin, total)}."""
    out: dict = defaultdict(lambda: {"checked": 0, "differ": 0, "examples": []})
    for tk, y in sorted(outcomes.items()):
        leg = L.parse_ticker(tk)
        final = finals.get(leg.game_key or "")
        if final is None or y not in (0, 1):
            continue
        want = kalshi_from_final(tk, *final)
        if want is None:
            continue
        c = out[leg.sport]
        c["checked"] += 1
        if want != int(y):
            c["differ"] += 1
            if len(c["examples"]) < 5:
                c["examples"].append(tk)
    return dict(out)


def correct(p: float, rows: list, sport: str, market: str, band: str, version: str) -> Optional[dict]:
    """The test cell: the narrowest price-error lesson a cell can use, and the price it moves to. A cell with none of its own takes the next level up."""
    from prediction_market_bot.decision_trees.one_machine import lesson
    got = lesson(rows, "game", f"price_error:{version}", sport, market, band)
    if got is None:
        return None
    return {"p": min(max(p + got["value"], 0.005), 0.995), "move": got["value"], "se": got["se"], "games": got["games"],
            "from": (got["sport"], got["market"], got["band"])}
