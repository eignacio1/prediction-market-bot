"""The conviction board (EL-01, operator 2026-12-23 14:43 PT): rank a night's bets and ask whether the rank means anything.

A MEASURING TOOL. It prices nothing, routes nothing, sizes nothing and sends no order; Kelly is printed as information (0 until G6). Pure: no I/O.

A candidate is one contract at one decision time: our probability, the quote, the result. Its side is the one with the larger net edge at the
touch after the exact taker fee. Two rankings of the same candidates:
  raw      our gap as the engine states it;
  trusted  p = mid + w * (p_engine - mid), where w is how much of our gap came true in that (sport, family) on EARLIER nights only, pulled toward 0
           until there is evidence (PRIOR_GAMES). A market where our gap never paid ranks last however big the gap is.
A third ranking, beside the gap (W177.2): ``score_board`` ranks on the reason score (decision_trees/reasons.py), a logit nudge on the mid.
Only a positive gap after the fee gets on the list, so a night can have none. One bet a game: the best candidate of each game competes, so ten strikes of one opinion cannot fill the list.
"""
from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence, Tuple

from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.variance import clustered_mean

LIST_SIZE = 10
PRIOR_GAMES = 100          # w = sum(gap * miss) / (sum(gap^2) + PRIOR_GAMES * this family's mean gap^2 a game): half weight at 100 games
MIN_GAMES = 20             # a matrix cell under this many games prints its count, not a number
PRICE_BANDS = ((0.0, 0.10, "under 10c (+900 up)"), (0.10, 0.25, "10-25c"), (0.25, 0.50, "25-50c"), (0.50, 0.75, "50-75c"), (0.75, 1.01, "75c up"))
GAP_BANDS = ((-9.0, 0.02, "under 2c"), (0.02, 0.05, "2-5c"), (0.05, 0.10, "5-10c"), (0.10, 9.0, "10c up"))


@dataclass(frozen=True)
class Candidate:
    night: str
    sport: str
    family: str
    game: str
    ticker: str
    p_yes: float
    bid: float
    ask: float
    y: float               # settled value of YES, 0..1
    score: float = 0.0     # the reason score toward YES, in logit (0 = no score on this row)


@dataclass(frozen=True)
class Pick:
    c: Candidate
    side: str
    price: float           # paid on our side, dollars
    p: float               # our probability of our side, as ranked
    edge: float            # p - price - fee, per contract: the conviction
    net: float             # what it made, per contract, after the fee
    trust: float           # the w used (1.0 = raw)

    @property
    def kelly(self) -> float:
        """Full-Kelly fraction this edge would ask for. Information only."""
        return max(0.0, self.edge / (1.0 - self.price)) if self.price < 1 else 0.0


def valid(c: Candidate) -> bool:
    return 0 < c.bid < c.ask < 1 and 0 <= c.p_yes <= 1 and 0 <= c.y <= 1 and math.isfinite(c.p_yes)


def best_side(c: Candidate, w: float = 1.0) -> Pick:
    mid = (c.bid + c.ask) / 2
    p = min(1.0, max(0.0, mid + w * (c.p_yes - mid)))
    series = c.ticker.split("-")[0]
    out = []
    for side, price, prob, won in (("yes", c.ask, p, c.y), ("no", 1 - c.bid, 1 - p, 1 - c.y)):
        fee = fee_rate(series, price)
        out.append(Pick(c, side, price, prob, prob - price - fee, won - price - fee, w))
    return max(out, key=lambda k: k.edge)


def score_side(c: Candidate) -> Pick:
    """The side the reason score points to. Its ``p`` is the mid nudged by the score; ``edge`` may be at or below zero."""
    mid = (c.bid + c.ask) / 2
    p_yes = 1 / (1 + math.exp(-(math.log(mid / (1 - mid)) + c.score)))
    side, price, p, won = ("yes", c.ask, p_yes, c.y) if c.score > 0 else ("no", 1 - c.bid, 1 - p_yes, 1 - c.y)
    fee = fee_rate(c.ticker.split("-")[0], price)
    return Pick(c, side, price, p, p - price - fee, won - price - fee, 1.0)


def score_board(cands: Sequence[Candidate]) -> List[Tuple[int, Pick]]:
    """[(rank, pick)]: one pick a game, ranked by how hard the reasons push. A ranking test, so no price gate: every scored game is on it."""
    nights: Dict[str, Dict[tuple, Candidate]] = defaultdict(dict)
    for c in cands:
        if valid(c) and c.score:
            best = nights[c.night].get((c.sport, c.game))
            if best is None or (abs(c.score), c.ticker) > (abs(best.score), best.ticker):
                nights[c.night][(c.sport, c.game)] = c
    return [(i, score_side(c)) for night in sorted(nights)
            for i, c in enumerate(sorted(nights[night].values(), key=lambda c: (-abs(c.score), c.ticker)), 1)]


class Trust:
    """Per (sport, family): how much of our gap came true, learned from nights already finished."""

    def __init__(self, prior_games: float = PRIOR_GAMES):
        self.prior, self.xy, self.xx, self.games = prior_games, defaultdict(float), defaultdict(float), defaultdict(int)

    def weight(self, key: Tuple[str, str]) -> float:
        if not self.games[key] or self.xx[key] <= 0:
            return 0.0
        return min(1.0, max(0.0, self.xy[key] / (self.xx[key] * (1 + self.prior / self.games[key]))))

    def learn(self, cands: Iterable[Candidate]) -> None:
        by_game: Dict[tuple, list] = defaultdict(list)
        for c in cands:
            mid = (c.bid + c.ask) / 2
            by_game[(c.sport, c.family, c.game)].append((c.p_yes - mid, c.y - mid))
        for (sport, fam, _), v in by_game.items():       # one game counts once, however many strikes it lists
            self.xy[(sport, fam)] += sum(a * b for a, b in v) / len(v)
            self.xx[(sport, fam)] += sum(a * a for a, _ in v) / len(v)
            self.games[(sport, fam)] += 1


def board(cands: Sequence[Candidate], trusted: bool) -> List[Tuple[int, Pick]]:
    """[(rank, pick)] over every night, one pick a game, rank 1 = most conviction. The trusted board ranks a night before learning from it."""
    nights: Dict[str, list] = defaultdict(list)
    for c in cands:
        if valid(c):
            nights[c.night].append(c)
    trust, out = Trust(), []
    for night in sorted(nights):
        top: Dict[tuple, Pick] = {}
        for c in nights[night]:
            k = best_side(c, trust.weight((c.sport, c.family)) if trusted else 1.0)
            g = (c.sport, c.game)
            if k.edge > 0 and (g not in top or (k.edge, k.c.ticker) > (top[g].edge, top[g].c.ticker)):
                top[g] = k
        out += [(i, k) for i, k in enumerate(sorted(top.values(), key=lambda k: (-k.edge, k.c.ticker)), 1)]
        trust.learn(nights[night])
    return out


def final_trust(cands: Sequence[Candidate], z: float = 1.645) -> Dict[tuple, tuple]:
    """{(sport, family): (games, share of our gap that came true, low, high)} over the whole record, unshrunk, game-clustered 90%.
    For reading, never for ranking."""
    games: Dict[tuple, dict] = defaultdict(lambda: defaultdict(list))
    for c in cands:
        if valid(c):
            mid = (c.bid + c.ask) / 2
            games[(c.sport, c.family)][c.game].append((c.p_yes - mid, c.y - mid))
    out = {}
    for key, by_game in games.items():
        xy = [sum(a * b for a, b in v) / len(v) for v in by_game.values()]
        xx = [sum(a * a for a, _ in v) / len(v) for v in by_game.values()]
        if sum(xx) <= 0:
            continue
        share = sum(xy) / sum(xx)
        se = math.sqrt(sum((a - share * b) ** 2 for a, b in zip(xy, xx))) / sum(xx)
        out[key] = (len(xy), share, share - z * se, share + z * se)
    return out


def everything(cands: Sequence[Candidate]) -> List[Pick]:
    """What the bot does today: every contract whose net edge is above zero."""
    return [k for c in cands if valid(c) for k in (best_side(c),) if k.edge > 0]


def stat(picks: Sequence[Pick]) -> dict:
    """Net per contract and per dollar staked, game-clustered 90% interval."""
    if not picks:
        return {"n": 0, "games": 0}
    games = [(k.c.sport, k.c.game) for k in picks]
    m = clustered_mean([k.net for k in picks], games) if len(set(games)) > 1 else {}
    n = len(picks)
    return {"n": n, "games": len(set(games)), "hit": sum(k.net > 0 for k in picks) / n, "price": sum(k.price for k in picks) / n,
            "said": sum(k.edge for k in picks) / n, "net": sum(k.net for k in picks) / n, "lo": m.get("lo"), "hi": m.get("hi"),
            "per_dollar": sum(k.net for k in picks) / sum(k.price for k in picks)}


def slices(ranked: Sequence[Tuple[int, Pick]]) -> Dict[str, dict]:
    """Rank buckets, then the two questions: does the top half of the list beat the bottom half, do the ten beat the rest."""
    def cut(lo, hi):
        return [k for r, k in ranked if lo <= r <= hi]
    return {"1-3": stat(cut(1, 3)), "4-10": stat(cut(4, LIST_SIZE)), "11+": stat(cut(LIST_SIZE + 1, 10**6)), "the ten": stat(cut(1, LIST_SIZE))}


def band(v: float, bands) -> str:
    return next(name for lo, hi, name in bands if lo <= v < hi)


def matrix(picks: Sequence[Pick], row, col) -> Dict[tuple, dict]:
    cells: Dict[tuple, list] = defaultdict(list)
    for k in picks:
        cells[(row(k), col(k))].append(k)
    return {key: stat(v) for key, v in cells.items()}


def by_market(k: Pick) -> str:
    return f"{k.c.sport} {k.c.family}"


def by_price(k: Pick) -> str:
    return band(k.price, PRICE_BANDS)


def by_gap(k: Pick) -> str:
    return band(k.edge, GAP_BANDS)
