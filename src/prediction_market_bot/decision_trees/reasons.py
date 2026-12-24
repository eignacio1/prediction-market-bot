"""W177.2: one score from all the reasons on a row; reasons that agree act, reasons that disagree mean no bet.

SPEC: 12_EXPLORATORY/reason_score/SPEC.md. NBA game contracts only (winner, spread, total, team total). Every reason is a function of a
row's ``facts`` and is oriented to the row's YES: a "team" value (+ helps the YES team) and a "points" value (+ means more points). The
score is a logit nudge on the market mid, with one shrunk weight per reason (``reason_weights.json``). A new reason is a new function in
``REASONS`` plus a refit; nothing else changes. Switch PM_REASON_SCORE, default OFF: with it unset the router never calls ``apply``.

It does not apply to: player props, other sports, in-play, or a one-sided book. It never reads a settled field. Nothing here orders.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional, Sequence

from prediction_market_bot.quant.money import fee_rate

SWITCH = "PM_REASON_SCORE"
WEIGHTS_PATH = Path(__file__).with_name("reason_weights.json")
FAMILIES = {"KXNBAGAME": "winner", "KXNBASPREAD": "spread", "KXNBATOTAL": "total", "KXNBATEAMTOTAL": "teamtotal"}
SPEAKS = 0.01          # a reason "speaks" when |weight x value| is at least this, in logit
AGAINST_SHARE = 0.5    # act only if what speaks against is at most this share of what speaks for
MIN_GROUPS = 2
TEAMS = dict(pair.split(":") for pair in (
    "ATL:Atlanta BOS:Boston BKN:Brooklyn CHA:Charlotte CHI:Chicago CLE:Cleveland DAL:Dallas DEN:Denver DET:Detroit "
    "GSW:Golden_State HOU:Houston IND:Indiana LAC:the_Clippers LAL:the_Lakers MEM:Memphis MIA:Miami MIL:Milwaukee "
    "MIN:Minnesota NOP:New_Orleans NYK:New_York OKC:Oklahoma_City ORL:Orlando PHI:Philadelphia PHX:Phoenix POR:Portland "
    "SAC:Sacramento SAS:San_Antonio TOR:Toronto UTA:Utah WAS:Washington").split())


def team_name(code: str) -> str:
    return TEAMS.get(code, code).replace("_", " ")


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "true", "yes", "on")


def _cap(x: float) -> float:
    return max(-1.0, min(1.0, x))


def _logit(p: float) -> float:
    return math.log(p / (1.0 - p))


def _expit(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


@dataclass(frozen=True)
class Reason:
    name: str
    group: str
    value: float
    known: bool
    words: str          # says what is true about the row; which side it helps is decided by value x weight


# ------------------------------------------------------------------------------------------------ reasons ----
# facts keys: family, yes (team code, None for a game total), home, away, bid, ask, move, miss {team: minutes|None},
# out {team: [words]}, burden {team: float|None}, rest_note {team: str}, pace {team}, league_pace, off3 {team}, def3 {team},
# league3, types {team: str}, engine_home_p, winner_home_mid. A missing key is an unknown, never a zero measurement.
def _sides(f):
    yes = f.get("yes")
    if yes is None:
        return None, None
    return yes, (f["away"] if yes == f["home"] else f["home"])


def _get(f, key, team):
    v = (f.get(key) or {}).get(team)
    return v


def _unknown(name, group):
    return Reason(name, group, 0.0, False, "")


def _is_team(f):
    return f["family"] in ("winner", "spread", "teamtotal")


def _is_points(f):
    return f["family"] in ("total", "teamtotal")


def _outs(f, teams):
    words = [w for t in teams for w in ((f.get("out") or {}).get(t) or [])]
    return "; ".join(words[:3])


def absence_team(f):
    yes, other = _sides(f)
    if not _is_team(f) or _get(f, "miss", yes) is None or _get(f, "miss", other) is None:
        return _unknown("absence_team", "absence")
    v = _cap((_get(f, "miss", other) - _get(f, "miss", yes)) / 70.0)
    return Reason("absence_team", "absence", v, True, _outs(f, (other, yes)))


def absence_points(f):
    teams = [f.get("yes")] if f["family"] == "teamtotal" else [f["home"], f["away"]]
    miss = [_get(f, "miss", t) for t in teams]
    if not _is_points(f) or any(m is None for m in miss):
        return _unknown("absence_points", "absence")
    v = _cap(-sum(miss) / 70.0)
    return Reason("absence_points", "absence", v, True, _outs(f, teams))


def rest_team(f):
    yes, other = _sides(f)
    if not _is_team(f) or _get(f, "burden", yes) is None or _get(f, "burden", other) is None:
        return _unknown("rest_team", "rest")
    v = _cap(_get(f, "burden", other) - _get(f, "burden", yes))
    note = _get(f, "rest_note", other if v > 0 else yes) or ""
    return Reason("rest_team", "rest", v, True, note)


def rest_points(f):
    a, b = _get(f, "burden", f["home"]), _get(f, "burden", f["away"])
    if not _is_points(f) or a is None or b is None:
        return _unknown("rest_points", "rest")
    v = _cap(-(a + b) / 2.0)
    note = "; ".join(x for x in (_get(f, "rest_note", f["home"]), _get(f, "rest_note", f["away"])) if x)
    return Reason("rest_points", "rest", v, True, note)


def pace_points(f):
    a, b, lg = _get(f, "pace", f["home"]), _get(f, "pace", f["away"]), f.get("league_pace")
    if not _is_points(f) or a is None or b is None or lg is None:
        return _unknown("pace_points", "pace_three")
    d = (a + b) / 2.0 - lg
    return Reason("pace_points", "pace_three", _cap(d / 4.0), True,
                  f"these two have played {abs(d):.1f} possessions a game {'faster' if d > 0 else 'slower'} than the league")


def _three(f, team, other):
    o, d = _get(f, "off3", team), _get(f, "def3", other)
    return None if o is None or d is None else (o + d) / 2.0


def three_points(f):
    a, b, lg = _three(f, f["home"], f["away"]), _three(f, f["away"], f["home"]), f.get("league3")
    if not _is_points(f) or a is None or b is None or lg is None:
        return _unknown("three_points", "pace_three")
    d = (a + b) / 2.0 - lg
    return Reason("three_points", "pace_three", _cap(d / 0.04), True,
                  f"the matchup points to {'more' if d > 0 else 'fewer'} threes than usual")


def three_team(f):
    yes, other = _sides(f)
    if not _is_team(f):
        return _unknown("three_team", "pace_three")
    a, b = _three(f, yes, other), _three(f, other, yes)
    if a is None or b is None:
        return _unknown("three_team", "pace_three")
    return Reason("three_team", "pace_three", _cap((a - b) / 0.06), True,
                  f"{team_name(yes if a > b else other)} has the better three-point matchup")


def _type_pair(name, first, second):
    def fn(f):
        yes, other = _sides(f)
        ty, to = _get(f, "types", yes), _get(f, "types", other)
        if not _is_team(f) or ty in (None, "unknown") or to in (None, "unknown"):
            return _unknown(name, "player_type")
        v = 1.0 if (ty, to) == (first, second) else -1.0 if (ty, to) == (second, first) else 0.0
        words = f"{team_name(yes)} plays through a {ty}, {team_name(other)} through a {to}" if v else ""
        return Reason(name, "player_type", v, True, words)
    fn.__name__ = name
    return fn


def engine_gap(f):
    yes, _other = _sides(f)
    p, mid = f.get("engine_home_p"), f.get("winner_home_mid")
    if not _is_team(f) or p is None or mid is None or not (0 < p < 1 and 0 < mid < 1):
        return _unknown("engine_gap", "engine")
    if yes != f["home"]:
        p, mid = 1 - p, 1 - mid
    v = _cap((_logit(p) - _logit(mid)) / 0.5)
    return Reason("engine_gap", "engine", v, True, f"the engine has {team_name(yes)} winning {p:.0%} against the market's {mid:.0%}")


def line_move(f):
    m = f.get("move")
    if m is None:
        return _unknown("line_move", "move")
    return Reason("line_move", "move", _cap(m / 0.05), True, f"this price has moved {m * 100:+.0f}c")


def book_width(f):
    bid, ask = f.get("bid"), f.get("ask")
    if bid is None or ask is None:
        return _unknown("book_width", "width")
    mid = (bid + ask) / 2.0
    lean = (mid > 0.5) - (mid < 0.5)
    return Reason("book_width", "width", _cap((ask - bid) / 0.05) * lean, True, f"the book is {(ask - bid) * 100:.0f}c wide")


REASONS = (absence_team, absence_points, rest_team, rest_points, pace_points, three_points, three_team,
           _type_pair("type_wing_big", "wing", "big"), _type_pair("type_wing_creator", "wing", "creator"),
           _type_pair("type_creator_big", "creator", "big"), engine_gap, line_move, book_width)
NAMES = tuple(fn.__name__ for fn in REASONS)


def reasons(facts: Mapping) -> list:
    return [fn(facts) for fn in REASONS]


# ------------------------------------------------------------------------------------------------ score and rule ----
def load_weights(path: Path = WEIGHTS_PATH) -> Mapping[str, float]:
    return json.loads(Path(path).read_text())["weights"]  # ledger-read-ok: one committed weights file of 13 numbers, never a ledger


def armed(path: Path = WEIGHTS_PATH) -> bool:
    """True only if the saved fit passed its held-out test. A score that failed it may describe a row but not choose for it."""
    return bool(json.loads(Path(path).read_text()).get("held_out_passes"))  # ledger-read-ok: one committed weights file of 13 numbers, never a ledger


FAILED = "the score failed its held-out test (W177.2): reasons recorded, no bet"


def score(found: Sequence[Reason], weights: Mapping[str, float]):
    """(total logit nudge toward YES, [(reason, contribution)])."""
    parts = [(r, weights.get(r.name, 0.0) * r.value) for r in found if r.known]
    return sum(c for _, c in parts), parts


def _rule(facts: Mapping, weights: Mapping[str, float], series: str, at=None) -> dict:
    """The record a row carries: score, side, arm, reasons for and against in words. ``action`` None = no bet, with ``why``."""
    bid, ask = facts.get("bid"), facts.get("ask")
    found = reasons(facts)
    total, parts = score(found, weights)
    unknown = [r.name for r in found if not r.known]
    base = {"score": round(total, 4), "action": None, "arm": "NO_BET", "p": None, "edge_c": None, "net_c": None,
            "for": [], "against": [], "unknown": unknown}
    if bid is None or ask is None or not (0 < bid <= ask < 1):
        return {**base, "why": "no two-sided book"}
    mid = (bid + ask) / 2.0
    p_yes = _expit(_logit(mid) + total)
    sign = 1.0 if total > 0 else -1.0
    side = "yes" if total > 0 else "no"
    price = ask if side == "yes" else 1.0 - bid
    p_side = p_yes if side == "yes" else 1.0 - p_yes
    net = p_side - price - fee_rate(series, price, at=at)
    speaking = [(r, c * sign) for r, c in parts if abs(c) >= SPEAKS]
    pro = sorted((x for x in speaking if x[1] > 0), key=lambda x: -x[1])
    con = sorted((x for x in speaking if x[1] < 0), key=lambda x: x[1])

    def said(x):
        r, c = x
        return {"reason": r.name, "words": r.words or r.name.replace("_", " "), "weight_c": round(abs(c) * mid * (1 - mid) * 100, 2)}

    rec = {**base, "p": round(p_yes, 4), "edge_c": round((p_yes - mid) * 100, 2), "net_c": round(net * 100, 2),
           "for": [said(x) for x in pro], "against": [said(x) for x in con], "lean": side if total else None}
    groups = {r.group for r, _ in pro}
    if len(groups) < MIN_GROUPS:
        return {**rec, "why": f"only {len(groups)} reason group(s) speak for a side"}
    if -sum(c for _, c in con) > AGAINST_SHARE * sum(c for _, c in pro):
        return {**rec, "why": "the reasons disagree"}
    if net <= 0:
        return {**rec, "why": "the score does not clear the price plus fee"}
    favourite = (mid if side == "yes" else 1.0 - mid) >= 0.5
    return {**rec, "action": side, "arm": "RIDE" if favourite else "FADE", "why": "reasons agree"}


def decide(facts: Mapping, weights: Mapping[str, float], series: str, at=None, armed: bool = True) -> dict:
    """The rule's record. Unarmed (the fit failed its held-out test): arm NO_BET, and ``would`` keeps what the rule would have said."""
    rec = _rule(facts, weights, series, at=at)
    if armed:
        return rec
    would = {"arm": rec["arm"], "side": rec["action"], "why": rec["why"]} if rec["action"] else None
    return {**rec, "action": None, "arm": "NO_BET", "would": would, "why": FAILED}


def facts_from_situation(s) -> Optional[dict]:
    """What a router Situation can say: the row's own book and move, plus any ``facts`` the caller built as of the row's time.
    Without a facts feed the game reasons are unknown and the layer can only say no bet."""
    family = FAMILIES.get(s.family)
    if s.sport.upper() != "NBA" or family is None:
        return None
    given = dict(getattr(s, "facts", None) or {})
    return {"home": None, "away": None, **given, "family": family, "bid": s.yes_bid, "ask": s.yes_ask,
            "move": given.get("move", s.move_1h)}


def apply(s, r):
    """The router layer: runs after every split. Armed (the fit passed): its arm is the route and its NO_BET wins (GG-2079).
    Unarmed: the record rides on the route and no route changes. Rows it does not cover keep their route."""
    from dataclasses import replace

    from prediction_market_bot.decision_trees import router

    facts = facts_from_situation(s)
    if facts is None or (r.tree == router.NO_BET and r.reasons and r.reasons[0] in ("no_two_sided_book", "price_extreme", "started_or_unparseable")):
        return r
    live = armed()
    rec = decide(facts, load_weights(), s.family, armed=live)
    if not live:
        return replace(r, reason=rec)
    tree = {"RIDE": router.RIDE, "FADE": router.FADE, "NO_BET": router.NO_BET}[rec["arm"]]
    return replace(r, tree=tree, side=rec["action"], reasons=(f"reason_score:{rec['why']}",) + tuple(r.reasons), reason=rec)
