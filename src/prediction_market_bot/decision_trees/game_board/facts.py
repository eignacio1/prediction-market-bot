"""The state of a game as of one moment, and the game's answer again when it changed (block 190.2, SPEC ``12_EXPLORATORY/board_facts_190/SPEC.md``). No order, no network.

A FACT is {name: {"value", "known_at", "source", "effect"}}. Nothing is priced on before its ``known_at``. ``effect``:
  "moves"                a model of ours re-priced on it
  "already in the price" the saved game had it
  "in the score"         score and banked points carry it (runs, streaks, cold spells): adding it again counts it twice
  "no effect measured"   written for the next window to explore
  "waits"                we have no way to price on it here; our price is cleared and says why
A man out is ONE mechanism: the saved game is rebuilt without him by the sport's own pre-game machinery and the same seed, written beside the saved games
(``<draws_root>/_without/<hash>/``), and every string of the game reads it. In-game, the rest of the game is played from the score and clock on top.

CTX read here: now · draws_root · news · feed. ``news`` is a list of {"kind": "out"|"left"|"goalie"|"qb"|<any>, "team", "player", "by" (replacement), "known_at", "at", "source"}.
``feed`` is what ``feed_from_plays`` returns, plus "state_fetched_at_utc". ``reprice`` (football, M -> p) is used when the caller gives one.
``reconstruction`` true: a fact with no time is priced and the string says "time not known" (a replay of saved files, never a live pass)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import zlib
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Optional

import numpy as np

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import store
from prediction_market_bot.decision_trees import game_path as GP
from prediction_market_bot.decision_trees import line_answers as LA
from prediction_market_bot.decision_trees.game_path import inplay as IP
from prediction_market_bot.pregame_shadow.fees import fee_k007

ROOT = Path(__file__).resolve().parents[4]
FOUL_LIMIT = 6                  # NBA
RUN_PTS = 8                     # unanswered points worth writing down
STATS = ("points", "rebounds", "assists", "threes")
_ASSIST = re.compile(r"\(([^()]+?) assists\)")
_BUILT: dict = {}               # (saved file, mtime, change) -> (root, None) or (None, why)
_SCRIPTS: dict = {}


def pkey(name: str) -> str:
    """"J.Tatum" -> "JTATUM", the saved game's player key."""
    return re.sub(r"[^A-Z]", "", str(name).upper())


def _epoch(x: Any) -> Optional[float]:
    return IP._epoch(x) if x else None


def _script(name: str):
    if name not in _SCRIPTS:
        spec = importlib.util.spec_from_file_location(f"_facts_{name}", ROOT / "scripts" / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _SCRIPTS[name] = mod
    return _SCRIPTS[name]


def feed_from_plays(stats: Mapping[str, Any], home: str, away: str, home_id: str, upto: float, state_at: str) -> dict:
    """What a saved or live basketball feed says up to wall-clock second ``upto``: score, fouls, players' counts, the five last listed, the current run."""
    banked: dict = {}
    team_of: dict = {}
    fouls: dict = {}
    events = []
    five: dict = {}
    for period in (stats.get("pbp") or {}).get("periods") or []:
        seen = [e for e in period.get("events") or [] if e.get("wall_clock") and e["wall_clock"] <= upto]
        events += seen
        if seen and period.get("rotations"):
            last = min((_secs(e.get("clock")) for e in seen), default=720.0)
            rot = [r for r in period["rotations"] if _secs(r.get("clock")) >= last]
            if rot:
                r = min(rot, key=lambda x: _secs(x.get("clock")))
                five = {"home": r.get("home"), "away": r.get("away")}
    events.sort(key=lambda e: (e["wall_clock"], e.get("sequence") or 0))

    def add(name: str, side: str, stat: str, n: int = 1) -> None:
        k = pkey(name)
        team_of[k] = side
        banked.setdefault(k, {}).setdefault(stat, 0)
        banked[k][stat] += n

    run_side, run_pts, score = None, 0, (0, 0)
    for e in events:
        side = "home" if e.get("attribution") == home_id else "away"
        kind, name = str(e.get("event_type") or ""), e.get("player_name")
        now = (e.get("home_points", score[0]), e.get("away_points", score[1]))
        if now != score:
            by = "home" if now[0] - score[0] > now[1] - score[1] else "away"
            got = max(now[0] - score[0], now[1] - score[1])
            run_side, run_pts, score = by, (run_pts + got if by == run_side else got), now
        if not name:
            continue
        if kind in ("twopointmade", "threepointmade", "freethrowmade"):
            add(name, side, "points", {"twopointmade": 2, "threepointmade": 3, "freethrowmade": 1}[kind])
            if kind == "threepointmade":
                add(name, side, "threes")
            helper = _ASSIST.search(str(e.get("description") or ""))
            if helper:
                add(helper.group(1), side, "assists")
        elif kind == "rebound":
            add(name, side, "rebounds")
        elif kind in ("personalfoul", "shootingfoul"):
            fouls[pkey(name)] = fouls.get(pkey(name), 0) + 1
            team_of[pkey(name)] = side
    codes = {"home": home, "away": away}
    return {"state_fetched_at_utc": state_at, "fouls": fouls, "banked": banked, "team_of": {k: codes[v] for k, v in team_of.items()}, "five": five,
            "run": None if run_pts < RUN_PTS else {"team": codes[run_side], "points": run_pts}, "score": list(score)}


def _secs(clock: Any) -> float:
    try:
        m, _, s = str(clock).partition(":")
        return 60.0 * float(m) + float(s) if s else float(m)
    except ValueError:
        return 720.0


def in_game(row: Mapping[str, Any]) -> bool:
    return str(row.get("band") or "").startswith(("T4", "T5")) and (row.get("secs_left_reg") is not None or row.get("minutes_left_reg") is not None
                                                                    or row.get("score_h") is not None or row.get("period") is not None)


def read(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> tuple:
    """(facts, changes): the game's facts at this row's moment, and those that may re-price it. A change is (name, news item)."""
    moment = _epoch(row.get("ts_utc") or ctx.get("now"))
    facts: dict = {}
    changes: list = []

    def fact(name: str, value: Any, known_at: Any, source: str, effect: str) -> None:
        facts[name] = {"value": value, "known_at": known_at or "time not known", "source": source, "effect": effect}

    feed = ctx.get("feed") or {}
    seen = row.get("state_fetched_at_utc") or feed.get("state_fetched_at_utc")
    if in_game(row):
        if row.get("score_h") is None or row.get("score_a") is None:
            fact("score", "BLIND", seen, "game state", "waits")
        else:
            fact("score", [row["score_h"], row["score_a"]], seen, "game state", "moves")
        left = row.get("secs_left_reg", row.get("minutes_left_reg"))
        fact("clock", "BLIND" if left is None else {"period": row.get("period"), "left": left}, seen, "game state", "waits" if left is None else "moves")

    news = ctx.get("news")
    if news is None:
        fact("news", "not given", ctx.get("now"), "caller", "no effect measured")
    elif not news:
        fact("news", "BLIND: an empty list is not 'nothing happened'", ctx.get("now"), "caller", "no effect measured")
    for n in news or []:
        kind, known = str(n.get("kind") or "note"), n.get("known_at")
        k = _epoch(known)
        if k is not None and moment is not None and k > moment:
            continue                                        # not known yet
        name = f"{kind}:{n.get('team') or ''} {n.get('player') or n.get('value') or ''}".strip()
        usable = k is not None or bool(ctx.get("reconstruction"))
        moves = kind in ("out", "left", "goalie", "qb")
        fact(name, {x: n[x] for x in ("by", "at", "value") if n.get(x) is not None} or True, known, str(n.get("source") or "news"),
             "no effect measured" if not moves or not usable else "moves")
        if moves and usable:
            changes.append((name, n))

    for k, count in (feed.get("fouls") or {}).items():
        team = (feed.get("team_of") or {}).get(k, "")
        if count >= FOUL_LIMIT:
            name = f"fouled out:{team} {k}"
            fact(name, count, seen, "play feed", "moves")
            changes.append((name, {"kind": "left", "team": team, "player": k, "known_at": seen}))
        elif count >= FOUL_LIMIT - 2:
            fact(f"fouls:{team} {k}", count, seen, "play feed", "no effect measured")
    if feed.get("five"):
        fact("on the floor", feed["five"], seen, "play feed", "no effect measured")
    if feed.get("run"):
        fact("run", feed["run"], seen, "play feed", "in the score")
    for key, value in (("possession", row.get("possession")), ("down", row.get("down")), ("strength", row.get("strength"))):
        if in_game(row) and value not in (None, ""):
            fact(key, value, seen, "game state", "moves" if key != "possession" or row.get("down") is not None else "no effect measured")
    return facts, changes


# -------------------------------------------------------------------------------------------------- a man out: the game again without him

def _keyed(changes: list, path: Path) -> tuple:
    what = json.dumps(sorted((str(n.get("kind")), str(n.get("team")), str(n.get("player")), str(n.get("by"))) for _, n in changes))
    return (str(path), path.stat().st_mtime_ns, what)


def nba_without(game_key: str, root: Path, changes: list, out_root: Path) -> tuple:
    """(root holding the game without these men, None) · (None, None) when the saved game already had every one out · (None, why)."""
    from prediction_market_bot.board_draws import producers as PR
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
    from prediction_market_bot.nba_engine import board_draws_nba as B
    from prediction_market_bot.nba_engine import who_plays as WP

    suffix = game_key.split(":", 1)[1]
    old = store.load(str(root), game_key)
    note = Path(store.path_for(str(root), "nba", suffix)).with_name(f"{suffix}.inputs.json")
    if old is None or not note.exists():
        return None, "no saved game with its inputs: it cannot be rebuilt without him"
    rec = json.loads(note.read_text())  # ledger-read-ok: one game's inputs record
    stamp = str((old.inputs_stamp or {}).get("who_out") or "")
    listed = json.loads(stamp.rsplit(" @ ", 1)[0])["out"] if stamp else {}
    already = {pkey(e[0]) for side in listed.values() for e in side} | {pkey(e[0].split()[0][0] + e[0].split()[-1]) for side in listed.values() for e in side}
    fresh = [(name, n) for name, n in changes if pkey(n.get("player")) not in already]
    if not fresh:
        return None, None
    names = [p for side in ("home", "away") for p in rec["base"][side]["players"]]
    official = {norm_name(e[0]): "Out" for side in listed.values() for e in side}
    for _, n in fresh:
        hit = [p for p in names if pkey(n["player"]) in (pkey(p), pkey(p.split()[0][0] + p.split()[-1]))]
        if len(hit) != 1:
            return None, f"{n['player']}: {'not in the saved rotation' if not hit else 'two men match that name'}"
        official[norm_name(hit[0])] = "Out"
    tip = datetime.fromisoformat(rec["tip"])
    base_at = datetime.fromisoformat(str(old.as_of).replace("Z", "+00:00"))
    told = [datetime.fromisoformat(str(n["known_at"]).replace("Z", "+00:00")) for _, n in fresh if n.get("known_at")]
    # The game's inputs stay pre-game. A man leaving during it changes who plays, not what was known about anyone else.
    as_of = max([base_at] + [t for t in told if t < tip])
    inp, model, meta = WP.compose(rec, WP.load_prior(), {"official": official, "official_at": as_of, "lineup": {"home": None, "away": None}, "lineup_at": None},
                                  as_of, WP.load_share_table())
    if inp is None:
        return None, f"the game cannot be priced without him: {meta.get('reason')}"
    inp = replace(inp, usual_pts=tuple(rec["usual_pts"]) if rec.get("usual_pts") else None)
    g = B.build_game_draws(inp, model)
    g = PR.finalize(g, PR.Game("nba", suffix, rec["away"], rec["home"], tip), as_of, joint_version=rec.get("joint_version", "base"))
    store.save(str(out_root), g)
    return out_root, None


def nhl_without(game_key: str, root: Path, changes: list, out_root: Path) -> tuple:
    """A replaced goalie, by the late goalie re-price's own rebuild."""
    from prediction_market_bot.nhl_engine import frozen as F

    goalies = [n for _, n in changes if n.get("kind") == "goalie" and n.get("by")]
    if not goalies:
        return None, "no way to take a skater out of this saved game"
    suffix = game_key.split(":", 1)[1]
    note = Path(store.path_for(str(root), "nhl", suffix)).with_name(f"{suffix}.inputs.json")
    if not note.exists():
        return None, "no saved inputs for this game: the goalie cannot be changed"
    rec = json.loads(note.read_text())  # ledger-read-ok: one game's inputs record
    late = _script("run_nhl_late_reprice")
    frozen = F.load_frozen(None)
    if frozen.fit_id != rec["fit_id"]:
        return None, "the fit changed since this game was saved"
    base_at, tip = (datetime.fromisoformat(str(rec[k]).replace("Z", "+00:00")) for k in ("as_of", "tip"))
    told = [datetime.fromisoformat(str(n["known_at"]).replace("Z", "+00:00")) for n in goalies if n.get("known_at")]
    as_of = max([base_at] + [t for t in told if t < tip])          # as basketball: the inputs stay pre-game
    known = as_of.isoformat()
    row = {"game_id": rec["snapshot_key"], "snapshot_at_utc": known, "home_goalie": None, "away_goalie": None, "home_confirmed": False, "away_confirmed": False}
    for n in goalies:
        side = "home" if n.get("team") == rec["home"] else "away" if n.get("team") == rec["away"] else None
        if side is None:
            return None, f"{n.get('team')} is not in this game"
        row.update({f"{side}_goalie": n["by"], f"{side}_confirmed": True})
    kept = dict(os.environ)
    try:
        late.use_switches(rec)
        g = late.rebuild(rec, [row], as_of, frozen, store_root=rec.get("store_root", ""))
    finally:
        os.environ.clear()
        os.environ.update(kept)
    store.save(str(out_root), g)
    return out_root, None


def without(game_key: str, root: Path, changes: list) -> tuple:
    """Built once a saved game and a set of changes; every later string reads the file."""
    path = Path(store.path_for(str(root), *game_key.split(":", 1)))
    if not path.exists():
        return None, "no saved game"
    key = _keyed(changes, path)
    if key not in _BUILT:
        build = {"nba": nba_without, "nhl": nhl_without}.get(game_key.split(":", 1)[0])
        out = Path(root) / "_without" / hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]
        if build is None:
            _BUILT[key] = (None, "no way to rebuild this sport's saved game without him")
        elif Path(store.path_for(str(out), *game_key.split(":", 1))).exists():
            _BUILT[key] = (out, None)
        else:
            try:
                _BUILT[key] = build(game_key, Path(root), changes, out)
            except Exception as e:  # noqa: BLE001  (the rebuild failing costs our price, never the facts)
                _BUILT[key] = (None, f"rebuild failed: {type(e).__name__}: {e}"[:160])
    return _BUILT[key]


# ------------------------------------------------------------------------------------------------------------------- football's quarterback

def qb_shift(change: Mapping[str, Any], moment: Optional[float]) -> tuple:
    """(points the team's margin moves, None) or (None, why), from the game rating's quarterback worth as built before the fact was known."""
    from prediction_market_bot.nfl_engine import game_rating as GR

    weeks = (GR.load() or {}).get("weeks") or []
    ids: dict = {}
    for w in weeks:                                          # who a name is, not what he is worth: any week may say it
        ids.update(w.get("state", {}).get("qb_names") or {})
    known = _epoch(change.get("known_at")) or moment
    before = [w["state"] for w in weeks if known is not None and (_epoch(w["state"].get("as_of_utc")) or 9e18) <= known]
    if not before:
        return None, "no quarterback values built before this was known"
    state = max(before, key=lambda s: _epoch(s["as_of_utc"]))
    old, new = change.get("player"), change.get("by")
    if not old or not new:
        return None, "who left or who replaced him is not given"
    # a passer the rating holds no worth for counts as its unknown quarterback, as in the pre-game number
    worth = lambda who: state["qb"].get(ids.get(who), state["qb_unknown"])  # noqa: E731
    return float(worth(new) - worth(old)), None


def _nfl_reprice(row: Mapping[str, Any], ctx: Mapping[str, Any]):
    """The recorder's own from-our-margin pricer, rebuilt from the row."""
    if ctx.get("reprice"):
        return ctx["reprice"]
    run = _script("run_nfl_inplay_shadow")
    from prediction_market_bot.quant import inplay_nfl as q
    info = run.parse_market({"ticker": row["market_ticker"], "floor_strike": row.get("floor_strike")})
    st = type("State", (), {"home_score": row.get("score_h"), "away_score": row.get("score_a"), "secs_left_reg": row.get("secs_left_reg"),
                            "yards_to_endzone": row.get("yards_to_endzone"), "down": row.get("down"), "possession": row.get("possession")})()
    ev = {"home": row.get("home"), "away": row.get("away")}
    series = str(row["market_ticker"]).split("-", 1)[0]

    def reprice(start: float) -> Optional[float]:
        got = None if info is None else run.price_market(series, info, st, ev, start, row.get("pregame_total"))
        return None if got is None else q.flow_adjustment(got[0])

    return reprice


# ------------------------------------------------------------------------------------------------------------------------- the stage

def player_line(leg: L.Leg, row: Mapping[str, Any], g: Any, feed: Mapping[str, Any], departed: bool) -> tuple:
    """(p, why): points banked so far, plus each drawn count of the whole game thinned to the time left. The rest of a line is NOT measured."""
    left = row.get("secs_left_reg")
    if leg.stat not in STATS or left is None or int(row.get("period") or 1) > 4:
        return None, "no in-game price for this player line"
    if not feed.get("banked"):
        return None, "BLIND: no player lines in the feed"
    have = feed["banked"].get(leg.player, {}).get(leg.stat, 0)
    if departed:
        add = np.zeros(1, dtype=int)
    else:
        arr = None if g is None else g.players.get((leg.side, leg.player, leg.stat))
        if arr is None:
            return None, "he is not in the saved game"
        share = min(max(float(left) / IP.GAME_CLOCK_S["nba"], 0.0), 1.0)
        add = np.random.default_rng(zlib.crc32(leg.ticker.encode())).binomial(np.asarray(arr, int), share)
    p = float(np.mean(have + add >= leg.line))
    return min(max(p, 0.01), 0.99), None


def update(row: Mapping[str, Any], decision: dict, ctx: Mapping[str, Any], plan: Any = None) -> dict:
    """The game's answer again when something changed. Always returns the facts; clears ``our_p`` with a reason when our game cannot answer."""
    d = dict(decision)
    facts, changes = read(row, ctx)
    d["facts"], d["facts_as_of"] = facts, row.get("ts_utc") or ctx.get("now")
    leg = L.parse_ticker(str(row.get("market_ticker") or ""))
    if not leg.game_key:
        return d
    live = in_game(row)
    root = Path(ctx.get("draws_root") or LA._default_root(leg.game_key))
    feed = ctx.get("feed") or {}
    moment = _epoch(row.get("ts_utc") or ctx.get("now"))

    def answer(p: Optional[float], why: Optional[str], as_of: Any = None, model: Any = None) -> dict:
        d["our_p"], d["no_price"] = None if p is None else round(float(p), 4), None if p is not None else why
        if as_of:
            d["price_as_of"] = str(as_of)
        if model:
            d["price_model"] = model
        bid, ask = row.get("yes_bid"), row.get("yes_ask")
        if live and IP.quote_age_problem(row, ctx.get("score_before")):
            bid = ask = None
        fees = [float(fee_k007(x)) if x is not None and 0 < x < 1 else 0.0 for x in (ask, None if bid is None else 1 - bid)]
        d["lean"] = GP.lean(d["our_p"], bid, ask, *fees)
        d.setdefault("pick", "NO_BET")
        if p is None:
            d["pick"] = "NO_BET"
        return d

    def waits(names: list, why: str) -> dict:
        for name in names:
            facts[name] = {**facts[name], "effect": "waits"}
        return answer(None, why)

    mine = [(n, c) for n, c in changes if c.get("team") in (leg.home, leg.away, None, "")]
    departed = leg.kind == "player" and any(pkey(c.get("player")) in (leg.player, pkey(str(c.get("player"))[:1] + str(c.get("player")).split()[-1]))
                                           and c.get("team") == leg.team for _, c in mine if c.get("kind") in ("out", "left"))
    if departed and not live:
        return answer(None, "ruled out: no line of his to price")

    use, rebuilt = root, False
    men = [(n, c) for n, c in mine if c.get("kind") != "qb"]
    if leg.sport != "nba":                                   # only basketball can take a man out; hockey can change its goalie
        kept = [(n, c) for n, c in men if leg.sport == "nhl" and c.get("kind") == "goalie" and c.get("by")]
        for name, _ in men:
            if name not in {n for n, _ in kept}:
                facts[name] = {**facts[name], "effect": "no effect measured"}
        men = kept
    if departed and live and leg.sport != "nba":
        return answer(None, "he left the game: no in-game price for his line")
    if men and not departed:
        got, why = without(leg.game_key, root, men)
        if why:
            return waits([n for n, _ in men], why)
        if got is None:
            for n, _ in men:
                facts[n] = {**facts[n], "effect": "already in the price"}
        else:
            use, rebuilt = got, True

    qbs = [(n, c) for n, c in mine if c.get("kind") == "qb"]
    if qbs and leg.sport == "nfl":
        if not live:
            return waits([n for n, _ in qbs], "the quarterback changed and this saved game has no way to play it")
        shift = 0.0
        for name, c in qbs:
            pts, why = qb_shift(c, moment)
            if why:
                return waits([name], why)
            shift += pts if c.get("team") == leg.home else -pts
        start = ctx.get("start") or IP.start_of(leg.game_key, use)
        if "why" in start:
            return waits([n for n, _ in qbs], start["why"])
        start = {**start, "start": start["start"] + shift}
        for name, _ in qbs:
            facts[name] = {**facts[name], "value": {**facts[name]["value"], "margin_shift_home": round(shift, 2), "measured": "whole games only"}}
        got = IP.decide(row, {**ctx, "draws_root": use, "start": start, "reprice": _nfl_reprice(row, ctx)})
        return answer(got["our_p"], got["no_price"], row.get("state_fetched_at_utc"), got.get("price_model"))

    if rebuilt:
        for n, _ in men:
            facts[n] = {**facts[n], "value": {"numbers": "from whole games, used for part of a game, not measured there" if live else "from whole games"}}

    if live:
        if leg.kind == "player":
            if leg.sport != "nba":
                return d
            p, why = player_line(leg, row, None if departed else store.load(str(use), leg.game_key), feed, departed)
            facts["player line"] = {"value": "points so far plus the drawn count thinned to the time left", "known_at": row.get("state_fetched_at_utc"),
                                    "source": "saved game and play feed", "effect": "no effect measured"}
            return answer(p, why, row.get("state_fetched_at_utc"))
        if not rebuilt and d.get("our_p") is not None:
            return d                                            # the path's in-game answer already stands on this score and clock
        start = None
        if rebuilt:
            start = IP.start_of(leg.game_key, use)
            base = IP.start_of(leg.game_key, root)
            if "why" in start or "why" in base:
                return waits([n for n, _ in men], start.get("why") or base.get("why"))
            start = {**start, "as_of": base["as_of"]}           # the guard reads when the game was first made: a rebuild during it is not a leak
        c = {**ctx, "draws_root": use}
        if start:
            c["start"] = start
        if leg.sport == "nfl":
            c["reprice"] = _nfl_reprice(row, ctx)
        got = IP.decide(row, c)
        return answer(got["our_p"], got["no_price"], row.get("state_fetched_at_utc"), got.get("price_model"))

    path = Path(store.path_for(str(use), *leg.game_key.split(":", 1)))
    if not path.exists():
        return d
    p, model, as_of, why = LA.our_price(leg.ticker, use)
    newer = (_epoch(as_of) or 0) > (_epoch(d.get("price_as_of")) or 0)
    if not rebuilt and not newer:
        return d
    if rebuilt:
        known = [str(c["known_at"]) for _, c in men if c.get("known_at")]
        as_of = max([str(as_of)] + known, key=lambda x: _epoch(x) or 0)
    return answer(p, why, as_of, model)
