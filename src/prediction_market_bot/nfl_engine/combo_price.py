"""Kalshi NFL same-game combo (MVE) pricing from the NFL engine's joint game distribution (W133.4, pot-of-gold arm).

A Kalshi combo market carries ``mve_selected_legs = [{market_ticker, side}]``; YES pays only if every leg resolves as selected.
The NFL engine (``board_v2``) is ONE joint distribution over (home margin, total) per game, so the combo probability is EXACT: the sum
of the board's probability over the support points where every leg holds (a NO leg is the negation). No Monte Carlo, no sampling error;
dependence between legs is whatever the board carries (key numbers, margin-total correlation), independence is the product (tested).

Legs the board draws: moneyline (KXNFLGAME), spread (KXNFLSPREAD), game total (KXNFLTOTAL), team total (KXNFLTEAMTOTAL), win-margin
buckets (KXNFLWINMARGIN: ``NYJ1TO6``, ``LAC7TO14``, ``JAC15PLUS``). Everything else is listed as ``unpriced: <reason>`` and makes
``p_all`` None (first-half / first-quarter markets, precise totals, first TD, the ``...PROT`` player-prop variants (RECYDSPROT, TDPROT, ...; exact
semantics unidentified), and player legs when no player layer is passed or a stat failed its frozen gate). With ``players`` (W134.4,
``player_layer.PlayerPricer``) player legs are priced conditionally on each board support point (EXP-NFLCOMBO-002) and the combo carries the PLAYER_FLAGS. ``p_priced_subset`` (the joint of the legs that are
priced) is an upper bound on the full combo, because dropping a leg can only raise a probability. Nothing is guessed.

Strike convention (checked against live markets 2026-11-29: KXNFLSPREAD-26NOV29NOCIN-CIN11 = "Cincinnati wins by over 10.5",
KXNFLTOTAL-26NOV29LVCLE-39 = "over 38.5", KXNFLTEAMTOTAL-26NOV29NOCIN-CIN22 = "over 21.5"): a ticker number N means ">= N" on the integer
outcome. NOTE forward_test.py's docstring says N means "> N"; that is a separate open question (see the W133.4 handoff), not used here.
Moneyline ties (about 0.3% of games) pay neither side here; the Kalshi tie rule is unverified and every ML leg carries the flag
``ml_tie_rule_unverified``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Sequence

import numpy as np

from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine.board_v2 import Board

_EVENT = re.compile(r"^(?P<series>KXNFL[A-Z0-9]*)-(?P<date>\d{2}[A-Z]{3}\d{2})(?P<teams>[A-Z]+)$")
_TEAM_N = re.compile(r"^([A-Z]+?)(\d+)$")
_WINMARGIN = re.compile(r"^([A-Z]+?)(\d+)(?:TO(\d+)|PLUS)$")

PRICED_SERIES = ("KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNFLTEAMTOTAL", "KXNFLWINMARGIN")
UNPRICED_REASONS = {
    "KXNFLTD": "player_td_not_drawn", "KXNFLFIRSTTD": "first_td_not_drawn", "KXNFLTEAMFIRSTTD": "first_td_not_drawn",
    "KXNFLFIRSTTDTEAM": "first_td_not_drawn", "KXNFLPASSYDS": "passing_yards_prop_not_drawn", "KXNFLRECYDS": "receiving_yards_prop_not_drawn",
    "KXNFLRSHYDS": "rushing_yards_prop_not_drawn", "KXNFLREC": "receptions_prop_not_drawn", "KXNFLPASSTDS": "passing_tds_prop_not_drawn",
    "KXNFLRSHATT": "rush_attempts_prop_not_drawn", "KXNFLPASSCOMP": "completions_prop_not_drawn", "KXNFLPASSINT": "interceptions_prop_not_drawn",
    "KXNFLPASSATT": "pass_attempts_prop_not_drawn", "KXNFLRRYDS": "rush_rec_yards_prop_not_drawn", "KXNFLPASSYDSPRECISE": "precise_prop_not_drawn",
    "KXNFL1H": "half_market_not_drawn", "KXNFL1HSPREAD": "half_market_not_drawn", "KXNFL1HTOTAL": "half_market_not_drawn",
    "KXNFL1HTEAMTOTAL": "half_market_not_drawn", "KXNFL1Q": "quarter_market_not_drawn", "KXNFL1QSPREAD": "quarter_market_not_drawn",
    "KXNFL1QTOTAL": "quarter_market_not_drawn", "KXNFLTOTALPRECISE": "precise_total_not_drawn",
}


def unpriced_reason(series: str) -> str:
    if series in UNPRICED_REASONS:
        return UNPRICED_REASONS[series]
    if series.endswith("PROT"):
        return "player_prop_prot_variant_not_drawn"
    return "unknown_series"


@dataclass(frozen=True)
class NflLeg:
    """A parsed Kalshi leg. ``kind`` is None when unpriceable (``reason`` says why; ``series`` always set when the ticker parsed)."""
    ticker: str
    yes: bool                       # False = NO side selected (the leg is negated)
    series: str = ""
    kind: Optional[str] = None      # ml | spread | total | team_total | winmargin
    team: str = ""                  # Kalshi team code the leg is about (ml / spread / team_total / winmargin)
    lo: float = 0.0                 # threshold N (>= N) or win-margin bucket low end
    hi: Optional[float] = None      # win-margin bucket high end (None = open: "PLUS")
    reason: Optional[str] = None
    stat: str = ""                  # player legs: player-layer stat key (PASSYDS, RECYDS, TD, ...)
    player: str = ""                # player legs: Kalshi player code (CARTMCMILLAN4)


def split_event(event_suffix: str, codes: Sequence[str]) -> Optional[tuple[str, str]]:
    """'ATLMIN' -> ('ATL', 'MIN') (away, home) using the known Kalshi team codes (2- or 3-letter)."""
    for i in (2, 3):
        a, h = event_suffix[:i], event_suffix[i:]
        if a in codes and h in codes:
            return a, h
    return None


def parse_leg(ticker: str, side: str) -> NflLeg:
    yes = side.lower() != "no"
    parts = ticker.split("-")
    if len(parts) < 3:
        return NflLeg(ticker, yes, reason="unparseable_ticker")
    ev = _EVENT.match("-".join(parts[:2]))
    if not ev:
        return NflLeg(ticker, yes, reason="unparseable_event")
    series, tail = ev["series"], parts[2:]
    if series in PL.SERIES:                      # player props: priced only through the player layer (price_combo ``players``)
        if len(tail) != 2 or not tail[1].isdigit():
            return NflLeg(ticker, yes, series, reason="unparseable_strike")
        return NflLeg(ticker, yes, series, "player", lo=float(tail[1]), stat=PL.SERIES[series], player=tail[0])
    if series not in PRICED_SERIES:
        return NflLeg(ticker, yes, series, reason=unpriced_reason(series))
    if len(tail) != 1:
        return NflLeg(ticker, yes, series, reason="unparseable_strike")
    t = tail[0]
    if series == "KXNFLGAME":
        return NflLeg(ticker, yes, series, "ml", team=t)
    if series == "KXNFLTOTAL":
        return NflLeg(ticker, yes, series, "total", lo=float(t)) if t.isdigit() else NflLeg(ticker, yes, series, reason="unparseable_strike")
    if series == "KXNFLWINMARGIN":
        m = _WINMARGIN.match(t)
        if not m:
            return NflLeg(ticker, yes, series, reason="unparseable_strike")
        return NflLeg(ticker, yes, series, "winmargin", team=m.group(1), lo=float(m.group(2)), hi=float(m.group(3)) if m.group(3) else None)
    m = _TEAM_N.match(t)
    if not m:
        return NflLeg(ticker, yes, series, reason="unparseable_strike")
    return NflLeg(ticker, yes, series, "spread" if series == "KXNFLSPREAD" else "team_total", team=m.group(1), lo=float(m.group(2)))


def _holds(board: Board, leg: NflLeg, home: str, away: str) -> Optional[np.ndarray]:
    """Boolean over the board's support points for one parsed leg (NO side negated); None when the leg's team is not in this game."""
    if leg.kind is None:
        return None
    m, t = board.m, board.t
    if leg.kind == "total":
        a = t >= leg.lo
    else:
        if leg.team not in (home, away):
            return None
        is_home = leg.team == home
        margin = m if is_home else -m                # this team's margin
        if leg.kind == "ml":
            a = margin >= 1
        elif leg.kind == "spread":
            a = margin >= leg.lo
        elif leg.kind == "winmargin":
            a = (margin >= leg.lo) if leg.hi is None else ((margin >= leg.lo) & (margin <= leg.hi))
        else:                                        # team_total
            pts = (t + m) // 2 if is_home else (t - m) // 2
            a = pts >= leg.lo
    return a if leg.yes else ~a


def price_combo(board: Optional[Board], home: str, away: str, legs: Sequence[tuple[str, str]], players=None, to_nfl=None) -> dict:
    """legs = [(market_ticker, 'yes'|'no'), ...] of one combo of ONE game (Kalshi team codes). ``board`` None = no board for the game
    (every leg unpriced, reason ``no_board``). ``players`` (a ``player_layer.PlayerPricer``, with ``to_nfl`` = Kalshi->nflverse team code)
    prices player legs conditionally on each support point of the board; None = player legs stay unpriced. Each leg contributes a vector
    over the support (0/1 for game legs, P(leg | point) for player legs); the joint is sum(p * prod(vectors)), so the game draw's
    dependence is kept and legs are independent only GIVEN the draw. Returns the joint and the bookkeeping (see the module docstring)."""
    parsed = [parse_leg(t, s) for t, s in legs]
    vecs, priced, unpriced, flags = [], [], [], []
    for p in parsed:
        a, why = None, None
        if board is not None and p.kind == "player":
            if players is None:
                why = unpriced_reason(p.series)
            else:
                a, why = players.leg_prob(p, board, home, away, to_nfl or (lambda c: c))
        elif board is not None:
            m = _holds(board, p, home, away)
            a = None if m is None else m.astype(float)
        if a is None:
            reason = why or p.reason or ("no_board" if board is None else "team_not_in_game")
            unpriced.append({"ticker": p.ticker, "side": "yes" if p.yes else "no", "series": p.series, "reason": reason})
        else:
            vecs.append(a)
            priced.append(p.ticker)
            if p.kind == "ml" and "ml_tie_rule_unverified" not in flags:
                flags.append("ml_tie_rule_unverified")
            if p.kind == "player":
                for f in PL.PLAYER_FLAGS:
                    if f not in flags:
                        flags.append(f)
    out = dict(n_legs=len(parsed), legs_priced=priced, legs_unpriced=unpriced, flags=flags,
               p_all=None, p_priced_subset=None, p_naive=None, lift=None, ess=(board.ess if board is not None else None))
    if not vecs:
        return out
    joint = np.multiply.reduce(vecs)
    pj = float(board.p @ joint)
    marg = [float(board.p @ v) for v in vecs]
    pn = float(np.prod(marg))
    out.update(p_priced_subset=pj, p_naive=pn, lift=(pj / pn if pn > 0 else None), p_marginals=marg)
    if not unpriced:
        out["p_all"] = pj
    return out
