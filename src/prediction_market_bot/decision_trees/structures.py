"""W183.5: one view of a game -> every structure that expresses it -> the best few. Research only: no order path reads this.

Rule, constants and their derivations: ``12_EXPLORATORY/structures_183/SPEC.md``. No result is read and nothing is fitted. A missing link
refuses the structure and names it; it is never read as independence.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from prediction_market_bot.board_draws import pairs
from prediction_market_bot.c4_risk_engine import slate_exposure as sx
from prediction_market_bot.decision_trees import one_machine
from prediction_market_bot.quant.money import fee_k007

COST_BAND = (0.10, 0.90)
TOP = 40              # candidates searched per game
MAX_LEGS = 3          # margin, total and one more: the game has two shared factors
SAME_OPINION = 0.8    # (1 + phi) / 2 = 90% of the variance of the same bet twice
KEEP = 0.8            # share of the best kept a set must reach
MIN_KEPT = 0.5        # below this the view cannot be expressed: choose nothing
OFFSET_PHI = -0.2
SEL_DRAWS = 4000
TAIL = 0.01
COMBO_TOP = 10        # combos are listed among the 10 candidates closest to the view
NO_QUOTE = "combo_has_no_venue_quote"


@dataclass(frozen=True)
class Structure:
    kind: str                                  # moneyline | main_line | other_line | team_total | prop | two_leg | three_leg | offset_pair | nothing
    legs: Tuple[Tuple[str, str], ...]          # (ticker, side)
    price: Optional[float] = None
    ours: Optional[float] = None               # our chance, only from engine draws
    cost: Optional[float] = None               # all-in price per contract (half spread + taker fee); None = not quoted
    refused: Optional[str] = None


@dataclass
class View:
    """One game: every structure, the chosen ones, and what was refused."""
    structures: List[Structure] = field(default_factory=list)
    chosen: List[dict] = field(default_factory=list)
    kept: float = 0.0
    best_kept: float = 0.0
    why_nothing: Optional[str] = None
    refusals: Counter = field(default_factory=Counter)
    links: Optional[tuple] = None              # (candidate legs, phi matrix): how each candidate wins and loses with the others


def cost_of(side: str, mid: float, spread: float) -> float:
    q = mid if side == "yes" else 1.0 - mid
    paid = min(q + spread / 2.0, 0.99)
    return float(min(paid + fee_k007(paid), 0.995))


def leg(ticker: str, side: str, mid: float, spread: float) -> dict:
    return {"ticker": ticker, "side": side, "price_yes": float(mid), "cost": cost_of(side, mid, spread), "stake_usd": 1.0}


def _kinds(quotes: Mapping[str, tuple]) -> Dict[str, str]:
    """The main line of a ladder is the strike priced nearest a half; the rest are other lines."""
    out: Dict[str, str] = {}
    ladders: Dict[tuple, list] = {}
    for t, (mid, _) in quotes.items():
        p = sx.parse(t)
        if not p:
            out[t] = "prop" if sx.parse_prop(t) else "unmodelled"
        elif p[1] in ("GAME", "TEAMTOTAL"):
            out[t] = "moneyline" if p[1] == "GAME" else "team_total"
        else:
            ladders.setdefault((p[1], p[3] if p[1] == "SPREAD" else ""), []).append((abs(mid - 0.5), t))
    for rungs in ladders.values():
        for i, (_, t) in enumerate(sorted(rungs)):
            out[t] = "main_line" if i == 0 else "other_line"
    return out


def game_wins(legs: Sequence[dict], quotes: Mapping[str, tuple], n: int, seed: int) -> Tuple[np.ndarray, List[Optional[str]]]:
    """(n_legs, n) wins on one game's shared draws, and why a leg has none. Lines come from the game's margin and total; a prop is drawn
    against every margin line of the game, one prop at a time, so its draws never depend on which other props are asked for."""
    frame = [{"ticker": t, "side": "yes", "price_yes": float(m)} for t, (m, _) in sorted(quotes.items()) if (p := sx.parse(t)) and p[1] in ("GAME", "SPREAD")]
    out = np.zeros((len(legs), n), bool)
    why: List[Optional[str]] = [None] * len(legs)
    lines = [i for i, b in enumerate(legs) if sx.parse(b["ticker"])]
    if lines:
        w = sx.win_matrix(frame + [legs[i] for i in lines], n, 0.0, True, seed)
        out[lines] = w[len(frame):]
    for i, b in enumerate(legs):
        if i in lines:
            continue
        prop = sx.parse_prop(b["ticker"])
        if not prop:
            why[i] = f"unmodelled_market:{b['ticker'].split('-', 1)[0]}"
        elif frame and sx.link_missing(b["ticker"], frame[0]["ticker"]):
            why[i] = sx.link_missing(b["ticker"], frame[0]["ticker"])
        else:
            out[i] = sx.win_matrix(frame + [b], n, 0.0, True, seed)[-1]
    return out, why


def view_profile(wins: np.ndarray) -> np.ndarray:
    """The view's profit across the draws: today's picks, one unit each, each less its own chance. Direction only."""
    w = wins.astype(float)
    return (w - w.mean(axis=1, keepdims=True)).sum(axis=0)


def _singles(quotes: Mapping[str, tuple], ours: Mapping[str, float]) -> List[Structure]:
    kinds, out = _kinds(quotes), []
    for t, (mid, spread) in sorted(quotes.items()):
        for side in ("yes", "no"):
            cost = cost_of(side, mid, spread)
            price = mid if side == "yes" else 1.0 - mid
            mine = None if t not in ours else (ours[t] if side == "yes" else 1.0 - ours[t])
            why = None if COST_BAND[0] <= cost <= COST_BAND[1] else "cost_outside_band"
            out.append(Structure(kinds[t], ((t, side),), float(price), mine, cost, why))
    return out


def express(quotes: Mapping[str, tuple], picks: Sequence[Tuple[str, str]], seed: int = 0, ours: Optional[Mapping[str, float]] = None,
            n: int = SEL_DRAWS) -> View:
    """``quotes`` {ticker: (yes mid, spread)} of ONE game; ``picks`` today's bets on it. -> every structure and the declared choice."""
    v = View()
    quotes = {t: q for t, q in quotes.items() if 0.0 < q[0] < 1.0 and q[1] == q[1]}
    base = [leg(t, s, *quotes[t]) for t, s in picks if t in quotes]
    singles = _singles(quotes, ours or {})
    legs = [leg(s.legs[0][0], s.legs[0][1], *quotes[s.legs[0][0]]) for s in singles]
    w, why = game_wins(legs, quotes, n, seed)
    singles = [Structure(s.kind, s.legs, s.price, s.ours, s.cost, why[i] or s.refused) for i, s in enumerate(singles)]
    v.structures = [Structure("nothing", ())] + singles
    bw, bwhy = game_wins(base, quotes, n, seed)
    modelled = [i for i in range(len(base)) if bwhy[i] is None]
    if len(modelled) < len(base):
        v.refusals["pick_left_out_of_view:unmeasured"] += len(base) - len(modelled)
    target = view_profile(bw[modelled]) if modelled else np.zeros(n)
    if not target.std() > 0:
        v.why_nothing = "no_view"
    idx = [i for i, s in enumerate(singles) if s.refused is None and w[i].std() > 0]
    if v.why_nothing is None and idx:
        x = w[idx] / np.asarray([singles[i].cost for i in idx])[:, None] - 1.0
        corr_v = np.asarray([np.corrcoef(r, target)[0, 1] for r in x])
        order = [k for k in np.argsort(-corr_v, kind="stable") if corr_v[k] > 0][:TOP]
        idx, x = [idx[k] for k in order], x[order]
        _choose(v, singles, idx, x, w[idx], target)
        _combos(v, singles, idx[:COMBO_TOP], quotes)
        _offsets(v, singles, idx[:COMBO_TOP], w)
    elif v.why_nothing is None:
        v.why_nothing = "no_priced_structure"
    v.refusals.update(s.refused for s in v.structures if s.refused)
    return v


def _choose(v: View, singles: List[Structure], idx: List[int], x: np.ndarray, w: np.ndarray, target: np.ndarray) -> None:
    if not idx:
        v.why_nothing = "nothing_leans_with_the_view"
        return
    phi = np.atleast_2d(np.corrcoef(w.astype(float)))
    v.links = (tuple(singles[i].legs[0] for i in idx), phi)
    tick = [singles[i].legs[0][0] for i in idx]
    prop = [sx.parse_prop(t) is not None for t in tick]
    miss = [[sx.link_missing(a, b) if (prop[i] != prop[j]) else None for j, b in enumerate(tick)] for i, a in enumerate(tick)]
    cov = np.atleast_2d(np.cov(np.vstack([x, target]), bias=True))
    cs, ct, vt = cov[:-1, :-1], cov[:-1, -1], cov[-1, -1]
    sets, why = [], Counter()
    for k in range(1, MAX_LEGS + 1):
        for c in combinations(range(len(idx)), k):
            bad = None
            for i, j in combinations(c, 2):
                if tick[i] == tick[j]:
                    bad = "set:both_sides_of_one_market"
                elif abs(phi[i, j]) >= SAME_OPINION:
                    bad = "set:same_bet_twice" if phi[i, j] > 0 else "set:near_certain_pair"
                elif prop[i] and prop[j]:
                    bad = "set:two_player_legs_not_drawn_together"
                elif miss[i][j]:
                    bad = "set:" + miss[i][j]
                if bad:
                    break
            if bad:
                why[bad] += 1
                continue
            var = cs[np.ix_(c, c)].sum()
            if var > 0:
                sets.append((float(ct[list(c)].sum() / np.sqrt(var * vt)), c))
    v.refusals.update(why)
    v.best_kept = max((s for s, _ in sets), default=0.0)
    if v.best_kept < MIN_KEPT:
        v.why_nothing = "view_cannot_be_expressed"
        return
    worst = max(int(x.shape[1] * TAIL), 1)

    def tail(c: tuple) -> float:
        loss = -x[list(c)].mean(axis=0)
        return float(np.partition(loss, -worst)[-worst:].mean())

    ok = [(tail(c), len(c), -kept, c) for kept, c in sets if kept >= KEEP * v.best_kept]
    _, _, neg, pick = min(ok)
    v.kept = -neg
    v.chosen = [{"ticker": tick[i], "side": singles[idx[i]].legs[0][1], "kind": singles[idx[i]].kind,
                 "price": singles[idx[i]].price, "cost": singles[idx[i]].cost, "stake_usd": 1.0} for i in pick]
    for i, t in enumerate(tick):  # why a near miss was not added: the same opinion counted once
        if i not in pick and any(phi[i, j] >= SAME_OPINION for j in pick):
            v.refusals["candidate:same_opinion_as_a_chosen_leg"] += 1


def _combos(v: View, singles: List[Structure], top: List[int], quotes: Mapping[str, tuple]) -> None:
    """Two and three legs priced by the measured pair links. A combo is listed, never chosen: no venue quote."""
    mids = {t: m for t, (m, _) in quotes.items()}
    for k, kind in ((2, "two_leg"), (3, "three_leg")):
        for c in combinations(top, k):
            legs = tuple(singles[i].legs[0] for i in c)
            if len({t for t, _ in legs}) != k:
                continue
            got = pairs.price(list(legs), mids)
            why = got["reason"] if got["ours"] is None else NO_QUOTE
            v.structures.append(Structure(kind, legs, got["product"], got["ours"], None, why))


def _offsets(v: View, singles: List[Structure], top: List[int], w: np.ndarray) -> None:
    """A leg close to the view with any priced leg on another market that offsets it. Listed, never chosen: chosen legs lean one way."""
    others = [i for i, s in enumerate(singles) if s.refused is None and w[i].std() > 0]
    if not top or not others:
        return
    z = w.astype(float)
    z -= z.mean(axis=1, keepdims=True)
    z /= np.where((d := np.linalg.norm(z, axis=1, keepdims=True)) > 0, d, 1.0)
    phi, seen = z[top] @ z[others].T, set()
    for r, i in enumerate(top):
        for c, j in enumerate(others):
            key = frozenset((i, j))
            if key not in seen and singles[i].legs[0][0] != singles[j].legs[0][0] and phi[r, c] <= OFFSET_PHI:
                seen.add(key)
                v.structures.append(Structure("offset_pair", (singles[i].legs[0], singles[j].legs[0])))


def picks_from_choices(sport: str, rows: Iterable[Mapping], root=None) -> Optional[Tuple[list, Counter]]:
    """Picks from the sport's ``choices/`` files, or None when there are none (the caller then uses the old map). ``rows``: ticker, mid,
    spread, move, hours, market_type, band. A pick that needs our model's side cannot be turned into a side here and is counted."""
    ch = one_machine.load_choices(sport, **({} if root is None else {"root": root}))
    if ch is None:
        return None
    out, left = [], Counter()
    for r in rows:
        got = one_machine.choose(ch, r["market_type"], r["band"], {"price": r["mid"], "spread": r["spread"], "move": r.get("move"), "hours": r.get("hours")})
        arm = got and got["pick"]
        side = None
        if arm in ("RIDE", "FADE") and r["mid"] != 0.5:
            side = "yes" if (r["mid"] > 0.5) == (arm == "RIDE") else "no"
        elif arm == "MOMENTUM" and r.get("move"):
            side = "yes" if r["move"] > 0 else "no"
        if side:
            out.append((r["ticker"], side))
        else:
            left["no_cell_or_answer" if got is None else f"no_side:{arm}"] += 1
    return out, left
