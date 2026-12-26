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

``Leg.line`` is the inclusive threshold of the integer outcome (">= N"). GG-2084 settled it from SETTLED markets (W161.5, games before the
GG-2075 floor 2026-11-06T01:03Z; ``12_EXPLORATORY/anchored_delta/strike_rule_evidence.json``, method in ``strike_rule_check.py``): in every family
with a realised value the rows whose realised value EQUALS N settled YES and none settled NO, so YES iff value >= N, the titles' "N+" / "over
N-0.5". ``forward_test.py``'s "YES iff value > N" is the wrong statement. ``STRIKE_RULE_SETTLED`` names the series that evidence covers (with the
count of equality rows); every other series reads ">= N" from its title only (``rule_status``). Win-margin buckets: ``a TO b`` is inclusive at BOTH
ends and ``n PLUS`` is margin >= n (NBA and NFL, equality rows at both ends settled YES). Titles are still not the whole of settlement: the tie /
overtime rules per series are read from the contract terms by nobody yet (handoff, "not verified").

A leg the engine cannot or should not price keeps ``kind=None`` and a ``reason``; nothing is guessed. ``side`` (home / away) is read
from the event's AWAY-HOME order, so a leg needs no team table. A 5-letter team string (2+3 or 3+2 letters) is split with the sport's team
codes (``TEAM_CODES``), else with the tail's team code; if that is still ambiguous the leg is ``ambiguous_team_split`` and stays unpriced.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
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
    "nhl": {"PTS": "points", "GOAL": "goals", "AST": "assists", "SAVES": "saves", "SAVE": "saves"},   # Kalshi writes KXNHLSAVE (survey 2026-12-16)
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


# Kalshi team codes, only where a 5-letter event string is ambiguous (2+3 or 3+2 letters): the sports with 2-letter codes. NFL and MLB lists
# are the full leagues as the survey's ``KXNFLWINS-xx`` / ``KXMLBWINS-xx`` series name them (2026-12-16); NHL is the 32 clubs as Kalshi writes
# them in the survey's events (LA, NJ, SJ, TB two-letter). NBA codes are all three letters, so its events never need a table.
TEAM_CODES = {
    "nfl": set("ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAC KC LA LAC LAR LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS".split()),
    "mlb": set("ATH ATL AZ BAL BOS CHC CIN CLE COL CWS DET HOU KC LAA LAD MIA MIL MIN NYM NYY PHI PIT SD SEA SF STL TB TEX TOR WSH".split()),
    "nhl": set("ANA BOS BUF CAR CBJ CGY CHI COL DAL DET EDM FLA LA MIN MTL NJ NSH NYI NYR OTT PHI PIT SEA SJ STL TB TOR UTA VAN VGK WPG WSH".split()),
}


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Strike rule (GG-2084, W161.5). ONE convention, settled from settled markets: a strike suffix N settles YES iff the realised value >= N.
# Series whose EQUALITY rows (realised value == N) settled YES with no contradicting row, and how many equality rows decided it.
STRIKE_RULE = "gte"          # this season; last season: GG-2198 below
STRIKE_RULE_SETTLED = {
    "KXMLBHIT": 159, "KXMLBTOTAL": 68, "KXNBA1HSPREAD": 36, "KXNBA1HTOTAL": 41, "KXNBA1QTOTAL": 59, "KXNBA3PT": 273,
    "KXNBAAST": 214, "KXNBABLK": 245, "KXNBAPRA": 84, "KXNBAPTS": 72, "KXNBAREB": 199, "KXNBASPREAD": 38, "KXNBASTL": 513,
    "KXNBASTOCK": 176, "KXNBATEAMTOTAL": 41, "KXNBATOTAL": 27, "KXNFL1HSPREAD": 31, "KXNFL1HTOTAL": 9, "KXNFLPASSATT": 1,
    "KXNFLPASSCOMP": 1, "KXNFLPASSTDS": 20, "KXNFLREC": 123, "KXNFLRECYDS": 6, "KXNFLRSHYDS": 7, "KXNFLSPREAD": 43,
    "KXNFLTEAMTOTAL": 20, "KXNFLTOTAL": 102, "KXNHL1PSPREAD": 42, "KXNHL1PTOTAL": 259, "KXNHLGOAL": 170, "KXNHLSPREAD": 75,
    "KXNHLTEAMTOTAL": 675, "KXNHLTOTAL": 34,
}
# Series with rows consistent with ">= N" but NO equality row (strikes in steps wider than the stat moves), so the data cannot tell the two rules apart there.
STRIKE_RULE_UNDECIDED = ('KXNFLPASSYDS',)
# Win-margin buckets: equality rows at the low end, the high end and the PLUS end all settled YES (evidence file, ``winmargin_buckets``).
WINMARGIN_SETTLED = ("KXNBAWINMARGIN", "KXNFLWINMARGIN")


def rule_status(series: str) -> str:
    """"settled" (equality rows decided it), "undecided_by_data" (rows consistent, no equality row) or "title_only" (nothing settled was read)."""
    if series in STRIKE_RULE_SETTLED or series in WINMARGIN_SETTLED:
        return "settled"
    return "undecided_by_data" if series in STRIKE_RULE_UNDECIDED else "title_only"


def settles_yes(leg: Leg, value: float) -> Optional[bool]:
    """Whether the leg's YES side settles given the realised ``value`` (player stat; a team's points; the named team's margin for spread / win
    margin; the sum for a total), by the one rule: YES iff value >= line; a win-margin bucket is lo <= margin <= hi (hi inclusive), PLUS = margin >= lo.
    None for a leg with no strike (ml / tie / unpriceable) so a caller never treats it as a threshold."""
    if leg.kind in ("spread", "total", "team_total", "player"):
        return value >= leg.line
    if leg.kind == "winmargin":
        return value >= leg.line and (leg.hi is None or value <= leg.hi)
    return None


# ---------------------------------------------------------------------------------------------------------------------------------------------
# What the CURRENT draws price end to end (W161.5; a test builds a draw set per sport and prices one real sample ticker of each) and, for every other
# game-scoped Kalshi series, the one missing piece. The registry's new cells (market_type_registry, "anchored draws" price source) are exactly PRICEABLE_NOW.
PRICEABLE_NOW = {
    "nba": ("KXNBAWINMARGIN", "KXNBAPRA"),      # team draws; points + rebounds + assists on one draw index
    "nfl": ("KXNFLWINMARGIN", "KXNFLPASSTDS", "KXNFLPASSATT", "KXNFLPASSCOMP", "KXNFLPASSINT", "KXNFLRECYDS", "KXNFLREC", "KXNFLRSHYDS",
            "KXNFLRSHATT", "KXNFLRRYDS", "KXNFLTD"),   # board_v3 team draws + v3_players.player_arrays
    "nhl": ("KXNHLTEAMTOTAL", "KXNHLPTS", "KXNHLGOAL", "KXNHLAST"),   # team goals; players need PM_NHL_PLAYER_DRAWS (W175.2)
}
_MISSING = (
    (r"^KXNFL(?:FIRSTTD|TEAMFIRSTTD|FIRSTTDTEAM|1HTD|1HFT|DSTTD|LONGESTTD)$", "first / longest scorer is not drawn (board_v3 draws totals, margins and per-player counts, not the order of scores)"),
    (r"^KXNFL(?:TEAMSACK|TEAMYDS|FG|FFPTS|FFPTSLADDER|BOTH|EQBTTS|SFTY|ROLE|DELAY)$", "team yardage / sacks / field goals / fantasy points / safeties are not drawn"),
    (r"^KXNFL(?:LONGREC|LONGRSH|MOSTRSHYDS|LADDER\w+|ESCALATOR\w+)$", "ladder / longest / most-yards variants of a player stat: no tail grammar verified, longest-play and ranking draws not emitted"),
    (r"^KX(?:NBA|NFL|NHL)(?:RACE|PTSLEADER|ESCALATOR\w+)$", "race-to / leader / escalator markets: no tail grammar verified, no first-to-N draw order"),
    (r"^KX\w+PROT$", "PROT = the plain prop with the same N+ strike, protected: a player who plays the first half but not the second settles at the pre-tip fair price unless the stat is already met (Kalshi rules text, NBAPLAYERSTATCOVERED terms); needs a per-draw second-half-participation indicator the player layers do not emit"),
    (r"^KX\w+PRECISE$", "PRECISE = the plain total ladder (\"over N-0.5 total points\") extended in unit steps far into the tail (strikes ~360 vs a ~230 mean); same grammar as TOTAL, no settled pre-floor market to test the rule on, and tail probabilities below ~1e-3 are unresolved at 4,000 draws (needs a tilted / closed-form tail)"),
    (r"^KXNBA(?:STL|BLK|STOCK)$", "steals / blocks per player: nba_engine.joint STATS = points, rebounds, assists, threes only"),
    (r"^KXNBA[23]D$", "double / triple double needs steals and blocks per player: not in nba_engine.joint STATS"),
    (r"^KXNBA(?:OT|1H|2H|1Q|2Q|3Q|4Q|2HSPREAD|2HTOTAL|1HSPREAD|1HTOTAL|1HTEAMTOTAL|[1-4]Q(?:SPREAD|TOTAL))$", "period score draws: nba_engine.board_draws_nba emits periods=None (no half / quarter model)"),
    (r"^KXNFL(?:1H|2H|[1-4]Q)(?:SPREAD|TOTAL|TEAMTOTAL)?$", "period score draws: nfl_engine.draws_adapter emits periods=None (no half / quarter model)"),
    (r"^KXNHL[1-3]P(?:SPREAD|TOTAL)?$", "period draws: nhl board_draws_v1 keys periods 1, 2, 3, 'OT' (legs / price read '1P'..'3P') and its shares are uniform_unmeasured unless supplied"),
    (r"^KXNHLSAVE$", "saves rule: the player layer draws saves independently of the drawn goals, and no saves family is registered"),
    (r"^KX(?:NBA|NFL|NHL|MLB)OT$|^KXNHLOT$|^KXNFLOT$|^KXNFLTIE$|^KXNHLF10G$", "special market (overtime / tie / first-ten-minutes): not drawn"),
    (r"^KX(?:NBA|NFL|NHL|MLB)(?:GAME|SPREAD|TOTAL|TEAMTOTAL)$|^KXNBA(?:PTS|REB|AST|3PT)$", "registered before W161.5 (priced by its serving model; the draws price it too)"),
    (r"^KXNFLPASSYDS$", "already registered (NFL_PLAYER_PASS_YDS, EXP-037 serving price); its challenge is a follow-up, not a new family"),
    (r"^KXNFL(?:1Q|2Q|3Q|4Q)BTTS$", "btts tail unverified (price.py leaves it unpriced)"),
)


def missing_piece(series: str) -> Optional[str]:
    """None when the current draws price ``series`` (``PRICEABLE_NOW``); else the one missing piece, or "no_rule" when no rule classifies it."""
    for lst in PRICEABLE_NOW.values():
        if series in lst:
            return None
    for pat, why in _MISSING:
        if re.match(pat, series):
            return why
    return "no_rule"


def _split_teams(teams: str, hint: str = "", codes=None) -> Optional[tuple]:
    """'BOSWAS' -> ('BOS','WAS') (away, home). 4 letters = 2+2, 6 = 3+3, 5 = 2+3 or 3+2: chosen by the sport's known codes when exactly one
    split has both parts known, else by ``hint`` (a team code, or a player tail that starts with one); no unique answer -> None."""
    cands = {4: (2,), 6: (3,), 5: (2, 3)}.get(len(teams), ())
    ok = [(teams[:a], teams[a:]) for a in cands]
    if len(ok) == 1:
        return ok[0]
    if codes:
        v = [p for p in ok if p[0] in codes and p[1] in codes]
        if len(v) == 1:
            return v[0]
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


# GG-2198: Kalshi renumbered between seasons. Through the 2025-26 NBA and NFL seasons a game line's suffix N meant "over N.5" (value >= N + 1); from
# August 2026 it means "over N-0.5" (value >= N). Read from ``floor_strike`` on 17,000 NBA rows (10-2025 to 06-2026) and 8,700 NFL rows of both seasons.
OLD_SUFFIX_UNTIL = "2026-08-01"
_MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def old_suffix(leg: Leg) -> bool:
    m = re.match(r"\w+:(\d\d)([A-Z]{3})(\d\d)", leg.game_key or "")
    return bool(m) and leg.sport in ("nba", "nfl") and leg.period is None and leg.kind in ("spread", "total", "team_total") and m[2] in _MON \
        and f"20{m[1]}-{_MON[m[2]]:02d}-{m[3]}" < OLD_SUFFIX_UNTIL


def parse_ticker(ticker: str, side: str = "yes") -> Leg:
    """One market ticker (+ the side a combo selected) -> Leg, its line the inclusive threshold under the numbering of that season. Never raises."""
    leg = _parse_ticker(ticker, side)
    return replace(leg, line=leg.line + 1.0) if old_suffix(leg) else leg


def _parse_ticker(ticker: str, side: str = "yes") -> Leg:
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
        return _split_teams(teams, hint, TEAM_CODES.get(sport))

    if pstat is not None:
        if len(tail) != 2 or not _NUM.match(tail[1]):
            return _bad(ticker, yes, "unparseable_strike", **base)
        code = tail[0]
        sp = split(code)
        if sp is None:
            return _bad(ticker, yes, "ambiguous_team_split" if len(teams) == 5 else "unparseable_player", **base)
        team = sp[1] if code.startswith(sp[1]) else sp[0] if code.startswith(sp[0]) else None
        if team is None:
            return _bad(ticker, yes, "unparseable_player", **base)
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
    if kind == "winmargin" and t == "TIE":
        sp = split()
        return Leg(ticker, yes, sport, series, gk, "tie", None, "", 0.0, None, None, None, None, period, *(sp or ("", "")))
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
