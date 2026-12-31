#!/usr/bin/env python3
"""W189.5: push each sport's game at the bottom and see which cells' decisions move (12_EXPLORATORY/push_189/SPEC.md).

    python3 scripts/push_test.py            # print every cell: moved, still, no answer or no part
    python3 scripts/push_test.py --write    # also commit that to PUSH_RESULT.json, which connection_map.py reads
    python3 scripts/push_test.py --whole    # W190.6: one whole game a sport through the board's five stages, six pushes, every string
    python3 scripts/push_test.py --slate    # W190.6: every saved line through the board: time and peak memory

One made-up game a sport (the engines' own test teams; no network, no data files) is built three times: as it is, pushed, and as it is with
another seed. Every cell a game_path part covers answers rows on all three. MOVED = its pick or lean differs between the game and the pushed
game by more than it differs between the two seeds. Nothing is graded on a result. No order of any kind."""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
import types
import time
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "tests", ROOT):
    sys.path.insert(0, str(p))

from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402

RESULT = ROOT / "12_EXPLORATORY/push_189/PUSH_RESULT.json"
SUFFIX = {"nba": "26DEC10BOSNYK", "nfl": "26DEC13ATLMIN", "nhl": "26DEC10COLTOR"}
TEAMS = {"nba": ("NYK", "BOS"), "nfl": ("MIN", "ATL"), "nhl": ("TOR", "COL")}          # (home, away)
VARIANTS = ("base", "pushed", "reseed")
BID, ASK = 0.48, 0.50
NOISE_FLOOR = 0.002                                                                   # dollars of edge


@contextmanager
def _env(**kw):
    old = {k: os.environ.get(k) for k in kw}
    os.environ.update(kw)
    try:
        yield
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


# ------------------------------------------------------------------ the made-up games: each push goes in at the bottom
def _nba(pushed: bool, seed: int, out: bool = False):
    import test_w160_2a_nba_board_draws as T
    from prediction_market_bot.nba_engine import follow_game as FG

    roster = T._roster()
    row, pace = dict(T.ROW, ppp_h=108.4, ppp_a=115.4), (99.0, 99.0, 99.0)
    if pushed:                                                                        # home shoots better, faster game, its first player plays more
        row.update(ppp_h=117.4, mu_poss=row["mu_poss"] * 1.06)
        pace = (99.0 * 1.06, 99.0, 99.0)
        roster = replace(roster, mpg=[roster.mpg[0] + 4.0] + list(roster.mpg[1:]))
    if out:                                                                           # home's first player does not play
        roster = replace(roster, mpg=[0.1] + list(roster.mpg[1:]))
    with _env(**{FG.PACE_SWITCH: "1"}):
        return T.B.build_game_draws(T._inp(row=row, seed=seed, usual_pts=(114, 114), pace=pace, home_roster=roster), T._model(n=20000))


def _nfl(pushed: bool, seed: int, out: bool = False):
    import test_nfl_v3_players as T
    from prediction_market_bot.nfl_engine import draws_adapter as DA

    roster = T.roster()
    if pushed:                                                                        # home's first receiver and back are used more
        for entries in roster.by_key.values():                                        # roster() is new on every call
            for e in entries:
                if e["pid"] in ("p_wr1_h", "p_rb_h"):
                    e["rates"] = {k: v * (1.6 if k in ("REC", "RSHATT") else 1.0) for k, v in e["rates"].items()}
    if out:                                                                           # home's first receiver does not play
        for entries in roster.by_key.values():
            for e in entries:
                if e["pid"] == "p_wr1_h":
                    e["rates"] = {k: v * (0.02 if k == "REC" else 1.0) for k, v in e["rates"].items()}
    margin, total = 2.0, 44.0
    with _env(**{DA.TEAM_FOLLOW_SWITCH: "1"}):
        g = DA.nfl_game_draws(T.cond(wind_mph=5, temp_f=60, precip_mm=0), margin, total, "MIN", "ATL", roster, "g", T.ASOF, n=10000, seed=seed,
                              stamps={"game_rating_margin": f"{margin + (5.0 if pushed else 0.0):g}"})
        return DA.team_follow(g, margin, total, (18.0, 21.0) if pushed else (23.0, 21.0))     # home scores above its usual by more


def _nhl(pushed: bool, seed: int, out: bool = False):
    import test_w160_4a_nhl_player_layer as T

    row = T._row()
    if pushed:
        row["f5_h"] *= 1.1                                                            # home's even-strength goal rate
    d = T.B.emit_game_draws(T.FIT, row, game_id="TOR-COL-2026-12-10", as_of=T.AS_OF, features_as_of=T.FEAT, n=20000, seed=seed, snapshot_rows=T.SNAP)
    ev = (0.02, 1, 1, 0.0001) if out else (3, 1, 1, 0.0001) if pushed else (2, 1, 1, 0.0001)
    return T._lay(d, ev=ev)                                                           # the first skater plays more, or not at all


BUILD = {"nba": _nba, "nfl": _nfl, "nhl": _nhl}
SEED = {"nba": 3, "nfl": 7, "nhl": 7}


def _renamed(g) -> dict:
    """Player keys as a listing spells them (side, "HAAA"), the same in every variant."""
    names: dict = {}
    for side, who in sorted({(k[0], k[1]) for k in g.players}):
        names[(side, who)] = f"{side[0].upper()}AA{chr(65 + sum(1 for s, _w in names if s == side))}"
    return {(s, names[(s, w)], st): v for (s, w, st), v in g.players.items()}


@lru_cache(maxsize=None)
def _made(sport: str) -> dict:
    """{variant: draws}, built once a run."""
    out = {}
    for v in VARIANTS:
        g = BUILD[sport](v == "pushed", SEED[sport] + (1000 if v == "reseed" else 0))
        out[v] = replace(g, game_id=f"{sport}:{SUFFIX[sport]}", sport=sport, players=_renamed(g), as_of=datetime(2026, 12, 10, 20, tzinfo=timezone.utc))
    return out


def games(sport: str, root: Path) -> dict:
    """Save the three variants under ``root``. {variant: draws}."""
    from prediction_market_bot.board_draws import store

    out = _made(sport)
    for v, g in out.items():
        store.save(str(root / v), g)
    return out


# ------------------------------------------------------------------ the rows a writer would hand the socket
def cells() -> list:
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY

    return sorted({(m.value, b.value) for (m, b), x in MARKET_TYPE_REGISTRY.items() if x.status.value in ("shadow", "active")})


def _series(market_type: str) -> str:
    from prediction_market_bot.c5_execution import market_type_registry as R

    return next((s for m, s in R._SERIES_TICKER_BY_MARKET_TYPE.items() if m.value == market_type), "")


def _tickers(sport: str, market_type: str, series: str, base) -> list:
    """(ticker, line, side) for one cell: enough strikes either side of the made-up game that a real price is in play."""
    from prediction_market_bot.board_draws import legs as L

    home, away = TEAMS[sport]
    ev = f"{series}-{SUFFIX[sport]}"
    kind = market_type[len(sport) + 1:]
    total = base.home + base.away
    if kind == "moneyline":
        return [(f"{ev}-{t}", 0.0, s) for t, s in ((home, "home"), (away, "away"))]
    if kind in ("spread", "puck_line", "run_line"):
        ns = (2,) if sport == "nhl" else (1, 4, 8)
        return [(f"{ev}-{t}{n}", float(n), s) for t, s in ((home, "home"), (away, "away")) for n in ns]
    if kind == "game_total":
        m = int(round(float(total.mean())))
        return [(f"{ev}-{m + d}", float(m + d), "home") for d in ((0, 1) if sport == "nhl" else (-6, 0, 6))]
    if kind == "team_total":
        out = []
        for t, s in ((home, "home"), (away, "away")):
            m = int(round(float(getattr(base, s).mean())))
            out += [(f"{ev}-{t}{n}", float(n), s) for n in ((max(m, 1), m + 1) if sport == "nhl" else (m - 3, m + 3))]
        return out
    out = []
    listed = {"nba": {"player_points": "points", "player_rebounds": "rebounds", "player_assists": "assists", "player_threes": "threes",
                      "player_pra": "points"},
              "nfl": {"player_anytime_td": "TD", "player_pass_yds": "PASSYDS", "player_rec_yds": "RECYDS", "player_receptions": "REC",
                      "player_rush_yds": "RSHYDS"},
              "nhl": {"player_points": "points", "player_goals": "goals", "player_assists": "assists", "goalie_saves": "saves"}}
    stat = listed[sport].get(kind)
    for (side, who, st), v in sorted(base.players.items()):
        if st != stat or not v.any():
            continue
        t = home if side == "home" else away
        x = sum(base.players[(side, who, s)] for s in ("points", "rebounds", "assists")) if kind == "player_pra" else v
        med = int(round(float(x.mean())))
        ns = (1,) if stat == "TD" else sorted({max(med, 1), max(med, 1) + 1})
        out += [(f"{ev}-{t}{who}1-{n}", float(n), side) for n in ns]
    assert all(L.parse_ticker(tk, "yes").reason is None for tk, _n, _s in out)
    return out


def rows_for(sport: str, market_type: str, band: str, base) -> list:
    """(row, line, side). Every field any writer adds: a row missing one would read as a cell standing still."""
    ts = (base.as_of + timedelta(hours=1)).isoformat()
    in_game = band.startswith(("T4", "T5"))
    common = {"sport": sport, "market_type": market_type, "band": band, "series_ticker": _series(market_type), "yes_bid": BID, "yes_ask": ASK,
              "mid": (BID + ASK) / 2, "ts_utc": ts, "ts": ts, "quote_fetched_at_utc": ts, "state_fetched_at_utc": ts, "play_wallclock_utc": None,
              "minutes_left_reg": 40, "strength": "EV", "score_h": 1, "score_a": 1, "horizon_hours_to_start": -1.0 if in_game else 3.0}
    if market_type.endswith("same_game_combo"):
        home, _ = TEAMS[sport]
        total = int(round(float((base.home + base.away).mean())))
        star = next(who for (side, who, st), v in sorted(base.players.items()) if side == "home" and st == "points")
        legs = {"ml": {"ticker": f"KXNBAGAME-{SUFFIX[sport]}-{home}", "side": "yes"},
                "over": {"ticker": f"KXNBATOTAL-{SUFFIX[sport]}-{total}", "side": "yes"},
                "star": {"ticker": f"KXNBAPTS-{SUFFIX[sport]}-{home}{star}1-20", "side": "yes"}}
        return [({**common, "market_ticker": f"COMBO-{a}-{b}", "legs": [legs[a], legs[b]]}, 0.0, "home")
                for a, b in (("ml", "over"), ("ml", "star"), ("over", "star"))]
    return [({**common, "market_ticker": tk}, line, side) for tk, line, side in _tickers(sport, market_type, common["series_ticker"], base)]


def _ctx(row, line: float, side: str, g, draws_root: Path) -> dict:
    """What a writer holds beside the row. ``reprice`` is the football live writer's: our win chance from the game's starting margin
    and the score now (level on every row but a pushed one)."""
    sign = 1.0 if side == "home" else -1.0
    return {"draws_root": draws_root, "prev_mid": row["mid"], "ledger_path": None, "now": row["ts_utc"], "score_before": (row["score_h"], row["score_a"]),
            "reprice": lambda start_margin: 0.5 * (1 + math.erf((sign * (float(start_margin) + row["score_h"] - row["score_a"]) - line) / (13.0 * math.sqrt(2))))}


# ------------------------------------------------------------------ the push
def answer(row, line, side, g, root: Path) -> dict:
    from prediction_market_bot.decision_trees import line_answers as LA

    old, LA.DRAWS = LA.DRAWS, root                    # a part that finds its own saved game finds this one
    try:
        return GP.decide(dict(row), _ctx(row, line, side, g, root), env={GP.SWITCH: "on"}).get(GP.KEY) or {}
    finally:
        LA.DRAWS = old


def _edge(d: dict) -> float:
    """The lean as one signed number of dollars: + toward YES. A change of pick, side or price is caught apart."""
    return float(d["lean"]["edge"] or 0.0)


def judge(answers: list) -> tuple:
    """(status, why) from [(base, pushed, reseed)] over a cell's rows."""
    priced = [(a, b, c) for a, b, c in answers if a.get("our_p") is not None]
    if not priced:
        why = next((a.get("no_price") for a, _b, _c in answers if a), None)
        return "no answer", why or "the part returned nothing for every row"
    moves = [(abs(_edge(b) - _edge(a)), abs(_edge(c) - _edge(a)), (a["pick"], a["lean"]["side"]) != (b.get("pick"), (b.get("lean") or {}).get("side")))
             for a, b, c in priced if b.get("our_p") is not None]
    if not moves:
        return "no answer", "priced on the game but not on the pushed game"
    noise = max(NOISE_FLOOR, max(n for _m, n, _f in moves))
    if max(m for m, _n, _f in moves) > noise:
        return "moved", ""
    return "still", f"largest change {max(m for m, _n, _f in moves):.4f}, two seeds of the same game differ by {noise:.4f}"


def push(todo: list | None = None, build=None) -> dict:
    """{"market_type|band": {"status", "why", "part"}} for every logging cell (or ``todo``)."""
    covered = GP.covered()
    out, built, rows, answers = {}, {}, {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for market_type, band in (todo if todo is not None else cells()):
            key, sport = f"{market_type}|{band}", market_type.split("_", 1)[0]
            if key not in covered:
                out[key] = {"status": "no part", "why": "no part of the game path covers this cell", "part": None}
                continue
            out[key] = {"status": "no answer", "why": "", "part": covered[key]}
            try:
                if sport not in built:
                    built[sport] = (build or games)(sport, Path(tmp) / sport)
                rows[key] = (sport, rows_for(sport, market_type, band, built[sport]["base"]))
            except Exception as e:  # noqa: BLE001 - one broken cell is named, the rest are still pushed
                out[key]["why"] = f"{type(e).__name__}: {e}"[:160]
        # one saved game at a time: line_answers holds one, so a sport's cells are all asked of one variant before the next is opened
        for sport in built:
            for v in VARIANTS:
                for key, (s, rs) in rows.items():
                    if s == sport:
                        answers.setdefault(key, []).append([answer(row, line, side, built[s][v], Path(tmp) / s / v) for row, line, side in rs])
        for key, got in answers.items():
            status, why = judge(list(zip(*got))) if got[0] else ("no answer", "no row could be made for this cell: push_test.py does not know its ticker")
            out[key].update(status=status, why=why)
    return {k: out[k] for k in sorted(out)}


# ------------------------------------------------------------------ W190.6: one whole game through the game board's five stages
# 12_EXPLORATORY/board_proof_190/SPEC.md. A STRING is turned (side, way in or route differs), re-priced (only a number) or still, and a
# still one names the first stage where the push stopped. "real" uses only the stages that are in the tree; the plants use stand-ins.
PUSHES = ("price", "out", "run", "hurt", "fill")
PRICE_ARMS = ("RIDE", "FADE", "MOMENTUM", "POT_OF_GOLD")
SPORTS = ("nba", "nfl", "nhl")


def in_game(band: str) -> bool:
    return band.startswith(("T4", "T5"))


@lru_cache(maxsize=None)
def _out(sport: str):
    g = BUILD[sport](False, SEED[sport], out=True)
    return replace(g, game_id=f"{sport}:{SUFFIX[sport]}", sport=sport, players=_renamed(g), as_of=datetime(2026, 12, 10, 20, tzinfo=timezone.utc))


@lru_cache(maxsize=None)
def answered(sport: str) -> tuple:
    """(rows, {variant: [the game path's decision a row]}). Variants: base, pushed, reseed, out, run (the same game, home 10 points on)."""
    from prediction_market_bot.board_draws import store

    with tempfile.TemporaryDirectory() as tmp:
        built = games(sport, Path(tmp))
        built["out"] = _out(sport)
        store.save(str(Path(tmp) / "out"), built["out"])
        rows = []
        for market_type, band in cells():
            if market_type.split("_", 1)[0] == sport:
                rows += rows_for(sport, market_type, band, built["base"])
        got = {v: [answer(row, line, side, built[v], Path(tmp) / v) for row, line, side in rows] for v in (*VARIANTS, "out")}
        got["run"] = [answer(_scored(row), line, side, built["base"], Path(tmp) / "base") if in_game(row["band"]) else d
                      for (row, line, side), d in zip(rows, got["base"])]
    return [r for r, _l, _s in rows], got


def _scored(row: dict) -> dict:
    return {**row, "score_h": row["score_h"] + (2 if row.get("sport") == "nhl" else 10)} if in_game(row["band"]) else row


def book(row: dict, before, after) -> dict:
    """The row with a two-cent book halfway between our chance before and after, so a connected wire has to turn a side."""
    if before is None or after is None or abs(before - after) <= NOISE_FLOOR:
        return row
    mid = min(max((before + after) / 2, 0.03), 0.97)
    return {**row, "yes_bid": mid - 0.01, "yes_ask": mid + 0.01, "mid": mid}


def inputs(push_name: str, rows: list, got: dict) -> tuple:
    """(rows before, rows after, decisions before, decisions after, ctx before, ctx after) for the real frame."""
    ctx = {"now": rows[0]["ts_utc"], "prev_mid": {r["market_ticker"]: r["mid"] - 0.03 for r in rows}, "news": [], "feed": None, "records": []}
    before, after, a, b = rows, rows, got["base"], got["base"]
    news = {"price": "home side is stronger than the game assumed", "out": "home's first player is ruled out before the start",
            "hurt": "home's first player is hurt during the game", "run": "home has scored 10 unanswered"}.get(push_name)
    after_ctx = {**ctx, "news": [{"as_of": ctx["now"], "text": news, "side": "home", "fact": push_name}] if news else []}
    if push_name in ("price", "out"):
        b = got["pushed" if push_name == "price" else "out"]
    if push_name == "price":
        before = after = [book(r, x.get("our_p"), y.get("our_p")) for r, x, y in zip(rows, a, b)]
        ctx["prev_mid"] = after_ctx["prev_mid"] = {r["market_ticker"]: r["mid"] - 0.03 for r in before}   # the last mid is the new book's
    if push_name in ("run", "hurt"):
        state = {"state": "in", "period": 2, "seconds_left": 1500, "score_h": 1, "score_a": 1, "fetched_at_utc": ctx["now"], "injuries": []}
        ctx["feed"] = state
        after_ctx["feed"] = {**state, "score_h": 3 if rows[0].get("sport") == "nhl" else 11} if push_name == "run" else {**state, "injuries": [{"side": "home", "player": "HAAA"}]}
        keep = [i for i, r in enumerate(rows) if in_game(r["band"])]
        a, b = [a[i] for i in keep], [got["run" if push_name == "run" else "base"][i] for i in keep]
        before = [rows[i] for i in keep]
        after = [_scored(r) for r in before] if push_name == "run" else before
    if push_name == "fill":
        after_ctx["records"] = [{"cell": f"{r['market_type']}|{r['band']}", "ticker": r["market_ticker"], "orders": 1, "filled": 1, "median_s": 60,
                                 "scope": "planted"} for r in rows]
    return before, after, a, b, ctx, after_ctx


def _yes(s: dict):
    return None if s["ours"] is None else s["ours"] if s["side"] == "YES" else 1 - s["ours"]


def _key(s: dict) -> tuple:
    """A string's identity without its side and price: line, horizon, arm, way in, and whose view (only when it is not our game's)."""
    return (s["ticker"], s["band"], s["arm"], str(s["how"]).split("@")[0] if s["how"] else "take", s["view"] if s["view"] not in (None, "our game") else "")


def compare(push_name: str, before: list, after: list, ran: list, noise: dict) -> dict:
    """{"turned", "repriced", "still", "still_by": {"stage: why": n}} over strings matched on line, horizon and arm."""
    key = _key
    old = {key(s): s for s in before}
    moved_line = set()
    for s in after:
        o = old.get(key(s))
        if o and (o["can"], o["side"]) == (s["can"], s["side"]) and None not in (o["ours"], s["ours"]) \
                and abs(o["ours"] - s["ours"]) <= noise.get(s["ticker"], NOISE_FLOOR):
            continue
        if o and (o["ours"], o["can"]) != (s["ours"], s["can"]):
            moved_line.add(key(s)[:2])
    out = {"turned": 0, "repriced": 0, "still": 0, "still_by": {}}
    for s in after:
        o = old.get(key(s))
        kind = lambda x: (x["can"], x["side"], str(x["how"]).split("@")[0], x.get("route"))  # noqa: E731
        if o is None or kind(o) != kind(s):
            out["turned"] += 1
            continue
        numbers = None not in (o["ours"], s["ours"]) and abs(o["ours"] - s["ours"]) > noise.get(s["ticker"], NOISE_FLOOR)
        if numbers or any(o.get(f) != s.get(f) for f in ("worth", "fills", "story")):
            out["repriced"] += 1
            continue
        out["still"] += 1
        why = str(s.get("why_not") or "")
        if push_name == "fill":
            at = "record: not built" if "record" not in ran else "record: did not read it"
        elif not s["can"] and why.startswith("facts ") and "old" in why:
            at = f"clock: {why}"
        elif not s["can"] and ("book" in why or "two-sided" in why or "longshot" in why or "moved" in why or "earlier price" in why):
            at = f"arms: {why}"
        elif key(s)[:2] not in moved_line:
            at = "facts: not built" if "facts" not in ran and push_name == "hurt" else (
                f"facts: {why}" if not s["can"] else "facts: the answer did not change")
        elif s["arm"] in PRICE_ARMS:
            at = "arms: a price arm, reads no chance of ours"
        else:
            at = "arms: the changed answer did not reach this string"
        out["still_by"][at] = out["still_by"].get(at, 0) + 1
    return out


@contextmanager
def stand_ins(cut: str | None):
    """Stand-in stages that carry every push (``cut`` None), or drop it at ``cut``. They prove the test, never the bot."""
    from prediction_market_bot.decision_trees import game_board as B

    def plan(row, ctx):
        return {"budget_ms": 1, "depth": 1, "max_age_h": 1e9}

    def update(row, decision, ctx, plan_):
        if ctx.get("price_taken"):                                                    # the sixth push: a stand-in gives no price back
            return dict(decision)
        p = decision.get("our_p")
        p = 0.4 if p is None else p
        if cut != "facts" and (ctx.get("news") or ctx.get("feed", {}) and (ctx["feed"].get("injuries") or ctx["feed"].get("score_h") != 1)):
            mid = (row["yes_bid"] + row["yes_ask"]) / 2
            p = min(max(mid + 0.1 if p < mid else mid - 0.1, 0.01), 0.99)             # the other side of the price
        return {**decision, "our_p": p, "price_as_of": ctx["now"]}

    def record(strings, ctx):
        by = {r["ticker"]: r for r in ctx.get("records") or []} if cut != "record" else {}
        return [{**s, "fills": {k: by[s["ticker"]][k] for k in ("orders", "filled", "median_s", "scope")}} if s["ticker"] in by else s
                for s in strings]

    def routes(strings, ctx):
        return [{**s, "story": None, "route": {"way": "rest" if s["fills"] else "take"} if cut != "routes" else {"way": "take"}}
                for s in strings]

    real = B.stage("arms").expand

    def expand(row, decision, ctx):                                                   # error W214: no price of ours, so no waiting bid
        got = real(row, decision, ctx)
        return got if (decision or {}).get("our_p") is not None else [s for s in got if not str(s["how"]).startswith("rest")]

    def only_priced(strings, ctx):
        return [{**s, "story": None, "route": None} for s in strings if s["ours"] is not None or not ctx.get("price_taken")]

    made = {"clock": {"plan": plan}, "facts": {"update": update}, "record": {"apply": record}, "routes": {"apply": routes}}
    if cut == "noprice-arms":
        made["arms"] = {"expand": expand}
    if cut == "noprice-routes":
        made["routes"] = {"apply": only_priced}
    old = {n: sys.modules.get(f"{B.__name__}.{n}") for n in made}
    for n, fns in made.items():
        sys.modules[f"{B.__name__}.{n}"] = types.SimpleNamespace(**fns)
    try:
        yield
    finally:
        for n, m in old.items():
            sys.modules.pop(f"{B.__name__}.{n}", None) if m is None else sys.modules.__setitem__(f"{B.__name__}.{n}", m)


def whole(sport: str, push_name: str) -> dict:
    """One made-up game, one push, the frame as it stands (or under ``stand_ins``)."""
    from prediction_market_bot.decision_trees import game_board as B

    planted = isinstance(sys.modules.get(f"{B.__name__}.facts"), types.SimpleNamespace)
    rows, got = answered(sport)
    if planted and not any(in_game(r["band"]) for r in rows):                         # no in-game cell logs: plants only get made rows
        made = [i for i, r in enumerate(rows) if r["band"] == "T1"]
        rows = rows + [{**rows[i], "band": "T4"} for i in made]
        got = {v: d + [d[i] for i in made] for v, d in got.items()}
    r0, r1, a, b, c0, c1 = inputs(push_name, rows, got)
    base_ctx = {"sport": sport.upper(), "game_key": f"{sport}:{SUFFIX[sport]}"}
    env = {B.SWITCH: "on"}
    if planted:                                                                       # the push must travel through the stand-ins alone
        r1, b = r0, a
    old = B.build(zip(r0, a), {**c0, **base_ctx}, env)
    new = B.build(zip(r1, b), {**c1, **base_ctx}, env)
    noise = {}
    if push_name in ("price", "out") and not planted:
        for r, x, y in zip(rows, got["base"], got["reseed"]):
            if x.get("our_p") is not None and y.get("our_p") is not None:
                noise[r["market_ticker"]] = max(NOISE_FLOOR, abs(x["our_p"] - y["our_p"]), noise.get(r["market_ticker"], 0.0))
    res = compare(push_name, old["strings"], new["strings"], new["stages"], noise)
    res.update(strings=len(new["strings"]), rows=len(r1), stages=new["stages"],
               notes=sorted({n.split(" ")[0].rstrip(":") + ": " + n.split(": ", 1)[1] for n in new["notes"]})[:5])
    return res


# ------------------------------------------------------------------ the sixth push: take our price away
def _no_price(pairs: list) -> list:
    return [(r, {**(d or {}), "our_p": None, "no_price": "our price is taken away",
                 "views": {k: v for k, v in ((d or {}).get("views") or {}).items() if k != "our game"}}) for r, d in pairs]


def lost(before: list, after: list) -> list:
    """Keys of the strings that are gone, or can no longer act. Only the model arm's "our game" string may go."""
    have = {_key(s): s["can"] for s in after}
    return [_key(s) for s in before if not (s["arm"] == "MODEL_FADE" and s["view"] in (None, "our game"))
            and (_key(s) not in have or (s["can"] and not have[_key(s)]))]


def without_price(sport: str, pairs: list, game_key: str) -> dict:
    """One game with and without our price. A string lost is named with the first stage that lost it."""
    from prediction_market_bot.decision_trees import game_board as B

    ctx = {"sport": sport.upper(), "game_key": game_key, "now": pairs[0][0]["ts_utc"],
           "prev_mid": {r["market_ticker"]: (r["yes_bid"] + r["yes_ask"]) / 2 - 0.03 for r, _d in pairs}}   # planted, so momentum is tried
    before = B.build(pairs, ctx, {B.SWITCH: "on"})["strings"]
    bare, ctx = _no_price(pairs), {**ctx, "price_taken": True}
    after = B.build(bare, ctx, {B.SWITCH: "on"})
    gone = set(lost(before, after["strings"]))
    by: dict = {}
    left = set(gone)
    for stage, on in (("arms", "arms"), ("clock", "clock,arms"), ("facts", "clock,facts,arms"), ("record or routes", "on")):
        if not left:
            break
        here = left & set(lost(before, B.build(bare, ctx, {B.SWITCH: on})["strings"]))
        if here:
            by[stage] = len(here)
            left -= here
    if left:
        by["unnamed"] = len(left)
    for note in after["notes"]:                                                        # the frame refuses a later stage that removes a string
        if "dropped or added a string" in note:
            by[f"{note.split(':')[0]}: tried to remove strings, refused"] = 1
    ways: dict = {}
    for s in after["strings"]:
        if s["can"]:
            ways.setdefault((s["ticker"], s["band"], s["arm"], s["view"]), set()).add(str(s["how"]).split("@")[0])
    old = {_key(s): s for s in before}
    return {"lines": len(pairs), "strings_with": len(before), "strings_without": len(after["strings"]), "lost": len(gone), "lost_by": by,
            "one_way": sum(w != set(B.WAYS) for w in ways.values()),
            "changed": sum(1 for s in after["strings"] if _key(s) in old and s["can"] and (s["side"], s["entry"]) != (old[_key(s)]["side"], old[_key(s)]["entry"])),
            "longshot": sum(1 for s in after["strings"] if s["arm"] == "POT_OF_GOLD" and s["can"])}


def _made_pairs(sport: str) -> list:
    """The made-up game with every second line on a longshot book, so that arm is tried."""
    rows, got = answered(sport)
    return [({**r, "yes_bid": 0.08, "yes_ask": 0.10, "mid": 0.09} if i % 2 else r, d) for i, (r, d) in enumerate(zip(rows, got["base"]))]


def noprice(sport: str) -> dict:
    """{"made_up": one game, "saved": every game of the real night summed}."""
    out = {"made_up": without_price(sport, _made_pairs(sport), f"{sport}:{SUFFIX[sport]}")}
    total: dict = {}
    for game, pairs in saved_rows(sport).items():
        one = without_price(sport, pairs, f"{sport}:{game}")
        for k, v in one.items():
            if k == "lost_by":
                for stage, n in v.items():
                    total.setdefault(k, {})[stage] = total.get(k, {}).get(stage, 0) + n
            else:
                total[k] = total.get(k, 0) + v
    out["saved"] = {"lost_by": {}, **total}
    return out


SAVED = ROOT / "12_EXPLORATORY/path_lines_189"


def saved_rows(sport: str) -> dict:
    """{game: [(row, decision)]} from the real night 189.1 saved: real books, our prices of that moment. No result is in it."""
    out: dict = {}
    for text in (SAVED / f"night_{sport}.jsonl").read_text(encoding="utf-8").splitlines():  # ledger-read-ok: saved quotes, no outcome
        r = json.loads(text)
        market_type, band = r["cell"].split("|")
        row = {"market_ticker": r["ticker"], "market_type": market_type, "band": band, "yes_bid": r["bid"], "yes_ask": r["ask"],
               "ts_utc": r.get("price_as_of")}
        out.setdefault(r["ticker"].split("-")[1], []).append((row, r))
    return out


def slate(planted: bool = False) -> dict:
    """Every saved line of three nights through the board with every stage that is there: strings, time, peak memory."""
    import resource

    from prediction_market_bot.decision_trees import game_board as B

    games_ = [(s, g, rows) for s in SPORTS for g, rows in saved_rows(s).items()]
    n, ran, t = 0, set(), time.perf_counter()
    with stand_ins(None) if planted else _env():
        for sport, game, rows in games_:
            got = B.build(rows, {"now": rows[0][0]["ts_utc"], "sport": sport.upper(), "game_key": f"{sport}:{game}"}, {B.SWITCH: "on"})
            n += len(got["strings"])
            ran |= set(got["stages"])
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"games": len(games_), "rows": sum(len(r) for _s, _g, r in games_), "strings": n, "seconds": round(time.perf_counter() - t, 2),
            "peak_mb": round(peak / (1024 * 1024 if sys.platform == "darwin" else 1024)), "stages": [s for s in B.STAGES if s in ran]}


def report() -> dict:
    """{"made_up": {sport: {push: result}}, "plants": {...}, "baseball": cells with no part}. Printed by --whole."""
    out = {"made_up": {s: {p: whole(s, p) for p in PUSHES} for s in SPORTS}, "plants": {}}
    cut_at = {"price": "facts", "out": "facts", "run": "facts", "hurt": "facts", "fill": "record"}
    for s in SPORTS:
        for p in PUSHES:
            with stand_ins(None):
                live = whole(s, p)
            with stand_ins(cut_at[p]):
                dead = whole(s, p)
            out["plants"][f"{s} {p}"] = {"live": live, "dead": dead, "cut": cut_at[p]}
        with stand_ins("routes"):                                                     # the fill reaches the strings, no route reads it
            out["plants"][f"{s} fill-routes"] = {"live": out["plants"][f"{s} fill"]["live"], "dead": whole(s, "fill"), "cut": "routes"}
    out["noprice"] = {s: noprice(s) for s in SPORTS}
    for s in SPORTS:
        for name, cut in (("live", None), ("dead-arms", "noprice-arms"), ("dead-routes", "noprice-routes")):
            with stand_ins(cut):
                out.setdefault("noprice_plants", {})[f"{s} {name}"] = without_price(s, _made_pairs(s), f"{s}:{SUFFIX[s]}")
    covered = GP.covered()
    mlb = [f"{m}|{b}" for m, b in cells() if m.startswith("mlb_")]
    out["baseball"] = {"logging_cells": len(mlb), "with_a_part": sum(c in covered for c in mlb)}
    return out


def committed() -> dict:
    return json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.exists() else {}  # ledger-read-ok: committed result


def server_read(root: Path = ROOT, hours: float = 48.0) -> dict:
    """{cell: [rows with game_decision, of those with a price of ours, latest ts]} from ledger lines written in the last ``hours``. Read-only,
    one line at a time. Prints no price and no outcome."""
    since = time.time() - hours * 3600
    out: dict = {}
    for top in ("exp_output", "data", "05_RESEARCH_EXPERIMENTS", "12_EXPLORATORY"):
        for path in sorted((root / top).rglob("*.jsonl")):
            if path.stat().st_mtime < since:
                continue
            with open(path, encoding="utf-8", errors="ignore") as f:  # ledger-read-ok: counts rows only
                for line in f:
                    if f'"{GP.KEY}"' not in line:
                        continue
                    try:
                        row = json.loads(line)
                        d, ts = row[GP.KEY], str(row.get("ts_utc") or row.get("ts") or "")
                        cell = f"nba_same_game_combo|{row.get('band')}" if d.get("part") == "combos" else GP.cell_of(row)
                    except (ValueError, KeyError, TypeError, AttributeError):
                        continue
                    if ts and ts < datetime.fromtimestamp(since, timezone.utc).isoformat()[:19]:
                        continue
                    got = out.setdefault(cell, [0, 0, ""])
                    got[0] += 1
                    got[1] += d.get("our_p") is not None
                    got[2] = max(got[2], ts)
    return out


def main(argv: list) -> int:
    if "--server-read" in argv:
        got = server_read()
        for cell, (rows, priced, latest) in sorted(got.items()):
            print(f"RUNNING|{cell}|{rows}|{priced}|{latest}")
        print(f"RUNNING_TOTAL|cells={len(got)}|rows={sum(v[0] for v in got.values())}")
        return 0
    if "--slate" in argv:
        print("SLATE", json.dumps(slate()))
        return 0
    if "--whole" in argv:
        t = time.time()
        got = report()
        for sport, by in got["made_up"].items():
            for p, r in by.items():
                print(f"{sport} {p:5} rows {r['rows']:4} strings {r['strings']:5} turned {r['turned']:4} re-priced {r['repriced']:4} still {r['still']:5} stages {','.join(r['stages'])}")
                for why, n in sorted(r["still_by"].items(), key=lambda x: -x[1]):
                    print(f"        {n:5} {why}")
        for name, x in got["plants"].items():
            print(f"PLANT {name:9} live turned {x['live']['turned']} re-priced {x['live']['repriced']} | dead at {x['cut']}: turned {x['dead']['turned']} re-priced {x['dead']['repriced']} {x['dead']['still_by']}")
        for sport, by in got["noprice"].items():
            for name, r in by.items():
                print(f"{sport} noprice {name:7} {json.dumps(r)}")
        for name, r in got["noprice_plants"].items():
            print(f"PLANT noprice {name:15} lost {r['lost']:4} {r['lost_by']} one way in {r['one_way']}")
        print("BASEBALL", got["baseball"], f"{time.time() - t:.1f} s")
        return 0
    t = time.time()
    got = push()
    for k, v in got.items():
        print(f"{v['status']:9} {k:42} {v['part'] or ''} {v['why']}")
    n = {s: sum(v["status"] == s for v in got.values()) for s in ("moved", "still", "no answer", "no part")}
    print(n, f"{time.time() - t:.1f} s")
    if "--write" in argv:
        RESULT.write_text(json.dumps(got, indent=1, sort_keys=True) + "\n", encoding="utf-8")  # ledger-read-ok: committed result
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
