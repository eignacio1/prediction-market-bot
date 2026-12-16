"""Kalshi ticker -> ``Leg`` for every REGISTERED family plus the combo (MVE) and multigame leg forms (W160.1 item 2).

One grammar for the four sports. A game market ticker is ``<SERIES>-<EVENT>-<TAIL>`` where ``EVENT = <DDMMMYY>[HHMM]<AWAY><HOME>``
(away team first; MLB carries the first-pitch time, NBA / NFL / NHL do not) and the tail depends on the family:

    moneyline        KXNBAGAME-26NOV24BOSWAS-WAS                tail = team (a period winner may also end ``TIE``)
    spread           KXNBASPREAD-26NOV24BOSWAS-BOS19            ``TEAM N`` = that team wins by >= N
    total            KXNBATOTAL-26NOV24BOSWAS-219               N = total >= N  (Kalshi "Over N-0.5")
    team total       KXNBATEAMTOTAL-26NOV24BOSWAS-BOS110        ``TEAM N`` = that team scores >= N
    win margin       KXNFLWINMARGIN-26NOV29NOCIN-CIN1TO6        ``TEAM a TO b`` / ``TEAM n PLUS``
    player           KXNBAPTS-26NOV24BOSWAS-BOSJTATUM0-30       ``<TEAM><INITIAL><SURNAME><JERSEY>-N`` = stat >= N
    period           KXNBA1HSPREAD / KXNHL1PTOTAL / KXMLBF5 ... the same shapes, scoped to a period (``Leg.period``)

``Leg.line`` is the inclusive threshold of the integer outcome (">= N"), verified against live market titles for NBA and NFL
(``nba_engine/combo_price.py``, ``nfl_engine/combo_price.py``); NHL and MLB follow the same suffix grammar and the survey samples
(``12_EXPLORATORY/board_draws/``), but their settlement text was not read market by market (see the handoff, "not verified").

A leg the engine cannot or should not price keeps ``kind=None`` and a ``reason``; nothing is guessed. ``side`` (home / away) is read
from the event's AWAY-HOME order, so a leg needs no team table. A 5-letter team string (2+3 or 3+2 letters) is split with the tail's team
code; if that is ambiguous the leg is ``ambiguous_team_split`` and stays unpriced.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Optional, Sequence

SPORT_PREFIX = {"KXNBA": "nba", "KXNFL": "nfl", "KXNHL": "nhl", "KXMLB": "mlb"}

_EVENT = re.compile(r"^(?P<date>\d{2}[A-Z]{3}\d{2})(?P<time>\d{4})?(?P<teams>[A-Z]{4,6})$")
_SERIES = re.compile(r"^(?P<pre>KX(?:NBA|NFL|NHL|MLB))(?P<period>1H|2H|[1-4]Q|[1-3]P|F3|F5|F7)?(?P<fam>[A-Z0-9]*)$")
_NUM = re.compile(r"^\d+(?:\.\d+)?$")
_TEAM_N = re.compile(r"^([A-Z]{2,3}?)(\d+)$")
_WINMARGIN = re.compile(r"^([A-Z]{2,3}?)(\d+)(?:TO(\d+)|PLUS)$")

# period-less / period family -> kind
GAME_FAMILIES = {"GAME": "ml", "WINNER": "ml", "": "ml", "SPREAD": "spread", "TOTAL": "total", "TEAMTOTAL": "team_total",
                 "WINMARGIN": "winmargin", "BTTS": "btts"}
# player series suffix -> (stat, ...) per sport; NFL stats mirror nfl_engine.player_layer.SERIES (a test pins them)
PLAYER_SERIES = {
    "nba": {"PTS": "points", "REB": "rebounds", "AST": "assists", "3PT": "threes", "STL": "steals", "BLK": "blocks", "STOCK": "stocks",
            "PR": "pr", "PA": "pa", "RA": "ra", "PRA": "pra", "FTM": "free_throws"},
    "nfl": {"PASSYDS": "PASSYDS", "PASSTDS": "PASSTDS", "PASSATT": "PASSATT", "PASSCOMP": "PASSCOMP", "PASSINT": "PASSINT",
            "RSHYDS": "RSHYDS", "RSHATT": "RSHATT", "RECYDS": "RECYDS", "REC": "REC", "RRYDS": "RRYDS", "TD": "TD"},
    "nhl": {"PTS": "points", "GOAL": "goals", "AST": "assists", "SAVES": "saves"},
    "mlb": {"HIT": "hits", "HR": "home_runs", "RBI": "rbis", "KS": "strikeouts", "TB": "total_bases", "HRR": "hits_runs_rbis",
            "SB": "stolen_bases", "WALK": "walks", "OUTS": "outs"},
}
# combined stats an NBA draw set can derive from its components (same draw index, so the sum is exact)
DERIVED_STATS = {"pra": ("points", "rebounds", "assists"), "pr": ("points", "rebounds"), "pa": ("points", "assists"),
                 "ra": ("rebounds", "assists"), "stocks": ("steals", "blocks")}
STATS = tuple(sorted({s for d in PLAYER_SERIES.values() for s in d.values()}))
# game-scoped series that exist but are not a priced leg shape here -> reason
UNMODELLED = {"PROT": "prot_variant_undefined", "PRECISE": "precise_market_not_modelled", "2D": "double_double_not_modelled",
              "3D": "triple_double_not_modelled", "FIRSTBASKET": "first_scorer_not_modelled", "FIRSTGOAL": "first_scorer_not_modelled",
              "FIRSTTD": "first_scorer_not_modelled", "ANYGOAL": "special_market_not_modelled", "OT": "special_market_not_modelled",
              "OVERTIME": "special_market_not_modelled", "RFI": "special_market_not_modelled", "INNINGWIN": "special_market_not_modelled",
              "INNINGTOTAL": "special_market_not_modelled", "EXTRAS": "special_market_not_modelled"}


@dataclass(frozen=True)
class Leg:
    ticker: str
    yes: bool = True                    # False = the NO side is selected (the leg is negated)
    sport: str = ""
    series: str = ""
    game_key: str = ""                  # "<sport>:<event suffix>", joins legs of one game across series
    kind: Optional[str] = None          # ml | tie | spread | total | team_total | winmargin | btts | player ; None = unpriceable
    side: Optional[str] = None          # home | away (the team the leg is about; None for totals / btts)
    team: str = ""
    line: float = 0.0                   # inclusive threshold: outcome >= line (winmargin: bucket low end)
    hi: Optional[float] = None          # winmargin bucket high end (None = open)
    stat: Optional[str] = None
    player: Optional[str] = None        # "<INITIAL><SURNAME>" as Kalshi writes it, e.g. "JTATUM"
    jersey: Optional[str] = None
    period: Optional[str] = None        # None = full game; else 1H 2H 1Q..4Q 1P..3P F3 F5 F7
    away: str = ""
    home: str = ""
    reason: Optional[str] = None


@dataclass(frozen=True)
class Combo:
    """A Kalshi combo (MVE) market: YES pays only if every leg resolves as selected."""
    ticker: str
    collection: str
    legs: tuple
    games: Mapping[str, tuple] = field(default_factory=dict)   # game_key -> its legs (only legs that parsed to a game)
    same_game: bool = False
    cross_game: bool = False
    n_unparsed: int = 0                 # legs that are not a parseable sports game leg (futures, politics, ...)


def _split_teams(teams: str, hint: str = "") -> Optional[tuple]:
    """'BOSWAS' -> ('BOS','WAS'). 4 letters = 2+2, 6 = 3+3, 5 = 2+3 or 3+2: chosen by ``hint`` (a team code, or a player tail that
    starts with one); no unique answer -> None."""
    n = len(teams)
    cands = {4: [(2, 2)], 6: [(3, 3)], 5: [(2, 3), (3, 2)]}.get(n, [])
    ok = [(teams[:a], teams[a:]) for a, _ in cands]
    if len(ok) == 1:
        return ok[0]
    if hint:
        good = [p for p in ok if hint in p or hint.startswith(p[0]) or hint.startswith(p[1])]
        if len(good) == 1:
            return good[0]
        exact = [p for p in ok if hint in p]
        if len(exact) == 1:
            return exact[0]
    return None


def _bad(ticker: str, yes: bool, reason: str, **kw) -> Leg:
    return Leg(ticker, yes, reason=reason, **kw)


def parse_ticker(ticker: str, side: str = "yes") -> Leg:
    """One market ticker (+ the side a combo selected) -> Leg. Never raises."""
    yes = str(side).lower() != "no"
    parts = ticker.split("-")
    if len(parts) < 3:
        return _bad(ticker, yes, "not_a_game_market")
    sm = _SERIES.match(parts[0])
    if not sm:
        return _bad(ticker, yes, "not_a_sport_leg")
    sport = SPORT_PREFIX[sm["pre"]]
    series, period, fam = parts[0], sm["period"], sm["fam"]
    pstat = PLAYER_SERIES[sport].get(parts[0][len(sm["pre"]):])    # a player series wins over the period reading (KXNBA3PT is not period 3P + "T")
    if pstat is not None:
        period, fam = None, ""
    ev = _EVENT.match(parts[1])
    base = dict(sport=sport, series=series, period=period)
    if not ev:
        return _bad(ticker, yes, "not_a_game_event", **base)
    teams, tail = ev["teams"], parts[2:]
    suffix = parts[1]
    gk = f"{sport}:{suffix}"
    base["game_key"] = gk
    if pstat is None:
        for key, why in UNMODELLED.items():
            if fam == key or fam.endswith(key):
                return _bad(ticker, yes, why, **base)

    def split(hint: str = ""):
        return _split_teams(teams, hint)

    if pstat is not None:
        if len(tail) != 2 or not _NUM.match(tail[1]):
            return _bad(ticker, yes, "unparseable_strike", **base)
        code = tail[0]
        sp = None
        for cand in ([(teams[:a], teams[a:]) for a in (2, 3) if 2 <= len(teams) - a <= 3]):
            if code.startswith(cand[0]) or code.startswith(cand[1]):
                sp = sp or cand
                if sp != cand and sp is not None:
                    return _bad(ticker, yes, "ambiguous_team_split", **base)
        if sp is None:
            return _bad(ticker, yes, "unparseable_player", **base)
        team = sp[0] if code.startswith(sp[0]) else sp[1]
        rest = code[len(team):]
        m = re.match(r"^([A-Z])([A-Z\.\-']+?)(\d{0,2})$", rest)
        if not m:
            return _bad(ticker, yes, "unparseable_player", **base)
        return Leg(ticker, yes, sport, series, gk, "player", "home" if team == sp[1] else "away", team, float(tail[1]), None,
                   pstat, m.group(1) + m.group(2), m.group(3) or None, None, sp[0], sp[1])
    if fam not in GAME_FAMILIES:
        return _bad(ticker, yes, "unknown_series", **base)
    kind = GAME_FAMILIES[fam]
    if len(tail) != 1:
        return _bad(ticker, yes, "unparseable_strike", **base)
    t = tail[0]
    if kind == "total":
        sp = split()
        away, home = sp if sp else ("", "")
        return (Leg(ticker, yes, sport, series, gk, "total", None, "", float(t), None, None, None, None, period, away, home)
                if _NUM.match(t) else _bad(ticker, yes, "unparseable_strike", **base))
    if kind == "btts":
        return _bad(ticker, yes, "btts_tail_unverified", **base)
    if kind == "winmargin":
        m = _WINMARGIN.match(t)
        sp = split(m.group(1) if m else "")
        if not m or not sp or m.group(1) not in sp:
            return _bad(ticker, yes, "unparseable_strike" if not m else "ambiguous_team_split", **base)
        return Leg(ticker, yes, sport, series, gk, "winmargin", "home" if m.group(1) == sp[1] else "away", m.group(1), float(m.group(2)),
                   float(m.group(3)) if m.group(3) else None, None, None, None, period, sp[0], sp[1])
    if kind == "ml":
        if t == "TIE":
            sp = split()
            return Leg(ticker, yes, sport, series, gk, "tie", None, "", 0.0, None, None, None, None, period, *(sp or ("", "")))
        sp = split(t)
        if not sp or t not in sp:
            return _bad(ticker, yes, "ambiguous_team_split" if len(teams) == 5 else "unknown_team", **base)
        return Leg(ticker, yes, sport, series, gk, "ml", "home" if t == sp[1] else "away", t, 1.0, None, None, None, None, period, sp[0], sp[1])
    m = _TEAM_N.match(t)                       # spread / team_total: TEAM N
    if not m:
        return _bad(ticker, yes, "unparseable_strike", **base)
    sp = split(m.group(1))
    if not sp or m.group(1) not in sp:
        return _bad(ticker, yes, "ambiguous_team_split" if len(teams) == 5 else "unknown_team", **base)
    return Leg(ticker, yes, sport, series, gk, kind, "home" if m.group(1) == sp[1] else "away", m.group(1), float(m.group(2)),
               None, None, None, None, period, sp[0], sp[1])


def parse_combo(market: Mapping) -> Combo:
    """A Kalshi combo market dict (``mve_selected_legs`` = [{market_ticker, side, event_ticker}], ``mve_collection_ticker``) -> Combo."""
    legs = tuple(parse_ticker(l.get("market_ticker", ""), l.get("side", "yes")) for l in (market.get("mve_selected_legs") or []))
    games: dict = {}
    for l in legs:
        if l.game_key:
            games.setdefault(l.game_key, []).append(l)
    n_unparsed = sum(1 for l in legs if not l.game_key)
    coll = str(market.get("mve_collection_ticker") or market.get("ticker", "")).split("-")[0]
    return Combo(str(market.get("ticker", "")), coll, legs, {k: tuple(v) for k, v in games.items()},
                 same_game=(len(games) == 1 and n_unparsed == 0), cross_game=(len(games) > 1 or n_unparsed > 0), n_unparsed=n_unparsed)
