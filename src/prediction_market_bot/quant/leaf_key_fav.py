"""W146.6 (DEPTH D3): the challenger leaf key, with the move signed on the FAVOURED side. Pre-registration:
12_EXPLORATORY/leaf_key_fav/PREREG.md (LEAF-KEY-FAV-FWD). Nothing here switches an order, a size or a map.

The defect it answers: retro_route.leaf_key bins the favoured side's price (`fav_price`, always >= 0.5) but takes the move on the YES mid
(`move`, the ticker's mid minus its previous mid). So "down" means the favourite FIRMED when NO is favoured and WEAKENED when YES is
favoured: one v1 leaf holds two opposite situations. Here the same bins and the same flat band apply to the move on the favoured side:
    firmed   the favoured side's price rose by >= FLAT_BAND   (YES-favoured: move >= +band; NO-favoured: move <= -band)
    weakened the favoured side's price fell by >= FLAT_BAND
    flat     |move| < FLAT_BAND            na  no previous row for the ticker (as v1)
MONEYLINE is unchanged by construction (retro_route.dedupe keeps the higher-mid ticker, so it is YES-favoured): up->firmed,
down->weakened, flat->flat, na->na. `moneyline_check` verifies that on data rather than assuming it.

The arms themselves (`retro_route.arm_nets`, `extra_nets`) are untouched: MOMENTUM follows the YES-mid move, RIDE the favoured side.
Pure functions; scripts/leaf_key_fav_read.py does the (streaming, read-only) I/O. Python 3.9-safe (the box).
"""
from __future__ import annotations

import random
from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot.quant import retro_route as rr

FAV_MOVES = ("firmed", "flat", "weakened", "na")
V1_TO_FAV_YES_FAVOURED = {"up": "firmed", "down": "weakened", "flat": "flat", "na": "na"}  # a YES-favoured row: v1's label -> this key's
TEST_ARMS = rr.ARMS + ("POT_OF_GOLD",)  # the arms the forward test scores per leaf (POT_OF_GOLD only where priced)
N_LEAF_ARM = 15  # judged n: forward games on which the arm took a position, per (leaf, arm)
BOOT_N, BOOT_SEED, ALPHA, BH_Q = 2000, 146, 0.10, 0.10


def fav_sign(r: dict) -> int:
    """+1 when YES is favoured (mid >= 0.5, retro_route.fav_side), -1 when NO is."""
    return 1 if rr.fav_side(r) == "YES" else -1


def fav_move(r: dict) -> Optional[float]:
    """The ticker's mid move signed so that positive means the favoured side's price rose. None when v1's move is None."""
    m = r.get("move")
    return None if m is None else fav_sign(r) * m


def fav_move_bin(r: dict) -> str:
    m = fav_move(r)
    if m is None:
        return "na"
    return "firmed" if m >= rr.FLAT_BAND else "weakened" if m <= -rr.FLAT_BAND else "flat"


def leaf_key_fav(r: dict) -> tuple:
    return (r["sport"], r["market_type"], r["band"], rr._bin(rr.fav_price(r)), fav_move_bin(r))


def leaf_id_fav(r: dict) -> str:
    return "|".join(str(x) for x in leaf_key_fav(r))


def leaf_id_v1(r: dict) -> str:
    return "|".join(str(x) for x in rr.leaf_key(r))


def all_arm_nets(r: dict) -> Dict[str, Optional[float]]:
    """Net per contract after the exact taker fee, by arm, for TEST_ARMS (None = the arm takes no position on this row)."""
    out = dict(rr.arm_nets(r))
    out["POT_OF_GOLD"] = rr.extra_nets(r)["POT_OF_GOLD"]
    return out


class MoneylineCheck:
    """Does the favoured-side key leave MONEYLINE unchanged? It does when every kept row is YES-favoured. `dedupe` keeps the higher-mid
    ticker, which is YES-favoured unless BOTH tickers of the event are quoted below 0.5 (a wide or crossed pair): then the kept row is
    NO-favoured and its move flips sign. `relabelled` counts the rows whose move label differs from v1's under the YES-favoured map
    (up->firmed, down->weakened); `unchanged` is True only when that count is 0. Measured, not assumed."""

    def __init__(self):
        self.rows = self.no_favoured = self.relabelled = 0
        self.pairs: Dict[str, int] = defaultdict(int)

    def add(self, r: dict) -> None:
        if not r["market_type"].endswith("MONEYLINE"):
            return
        a, b = rr.move_bin(r), fav_move_bin(r)
        self.rows += 1
        self.no_favoured += rr.fav_side(r) != "YES"
        self.relabelled += V1_TO_FAV_YES_FAVOURED[a] != b
        self.pairs["%s>%s" % (a, b)] += 1

    def report(self) -> dict:
        return {"moneyline_rows": self.rows, "no_favoured_rows": self.no_favoured, "relabelled_rows": self.relabelled,
                "relabelled_share": round(self.relabelled / self.rows, 5) if self.rows else None,
                "pairs": dict(sorted(self.pairs.items())), "unchanged": self.rows > 0 and self.relabelled == 0}


def moneyline_check(rows: Iterable[dict]) -> dict:
    c = MoneylineCheck()
    for r in rows:
        c.add(r)
    return c.report()


# ---- game-clustered bootstrap over (sum, count) per game: the same estimator as retro_route.boot_ci, without per-row lists ----
def boot_pairs(by_game: Dict[str, List[float]], n: int = BOOT_N, seed: int = BOOT_SEED, alpha: float = ALPHA):
    """by_game: game -> [sum_of_nets, row_count]. Returns (mean, lo, hi, p_one_sided_gt0); identical to rr.boot_ci on the same data."""
    sums = [(v[0], v[1]) for v in by_game.values()]
    tot = sum(s for s, _ in sums)
    cnt = sum(c for _, c in sums)
    mean = tot / cnt
    rng = random.Random(seed)
    k = len(sums)
    ms = []
    for _ in range(n):
        s = c = 0
        for _ in range(k):
            a, b = sums[rng.randrange(k)]
            s += a
            c += b
        ms.append(s / c)
    ms.sort()
    lo, hi = ms[int(n * alpha / 2)], ms[min(n - 1, int(n * (1 - alpha / 2)))]
    p = (sum(1 for m in ms if m <= 0) + 1) / (n + 1)
    return mean, lo, hi, p


def add_net(acc: Dict[str, List[float]], game: str, x: float) -> None:
    v = acc.get(game)
    if v is None:
        acc[game] = [x, 1]
    else:
        v[0] += x
        v[1] += 1


def summarize(acc: Dict[str, List[float]], seed: int = BOOT_SEED) -> dict:
    mean, lo, hi, p = boot_pairs(acc, seed=seed)
    return {"mean": round(mean, 4), "lo90": round(lo, 4), "hi90": round(hi, 4), "p_gt0": round(p, 4),
            "rows": int(sum(v[1] for v in acc.values())), "games": len(acc)}


# ---- the forward test (LEAF-KEY-FAV-FWD) ----
def forward_accumulate(rows: List[dict], acc: Dict[tuple, Dict[str, List[float]]], games: Dict[str, set]) -> None:
    """Fold forward rows (deduped, moves annotated) into per-(leaf id, arm) per-game sums and per-leaf game sets. Nothing is scored or
    printed here: `due` decides which (leaf, arm) pairs have reached their judged n, and only those are ever summarized."""
    for r in rows:
        lid = leaf_id_fav(r)
        g = rr.game_id(r)
        games[lid].add(g)
        for arm, x in all_arm_nets(r).items():
            if x is not None:
                add_net(acc.setdefault((lid, arm), {}), g, x)


def due(acc: Dict[tuple, Dict[str, List[float]]], looks: dict) -> List[tuple]:
    """(leaf id, arm) pairs with >= N_LEAF_ARM forward games with a position and no recorded look."""
    return sorted(k for k, v in acc.items() if len(v) >= N_LEAF_ARM and "LF|%s|%s" % k not in looks)


def test_id(leaf: str, arm: str) -> str:
    return "LF|%s|%s" % (leaf, arm)


def first_looks(acc: Dict[tuple, Dict[str, List[float]]], looks: dict, now: Optional[str] = None) -> dict:
    """First look on every due (leaf, arm); a test already in `looks` is carried and never re-scored. BH q 0.10 over every scored
    test (recorded + this run). Returns {test id: record}."""
    new = {}
    for leaf, arm in due(acc, looks):
        s = summarize(acc[(leaf, arm)])
        new[test_id(leaf, arm)] = {"leaf": leaf, "arm": arm, **s}
    pool = {t: v["p_gt0"] for t, v in looks.items() if v.get("scored")}
    pool.update({t: v["p_gt0"] for t, v in new.items()})
    rejected = rr.bh_reject(pool, BH_Q) if pool else set()
    for t, v in new.items():
        v["scored"] = True
        v["bh"] = t in rejected
        v["reading"] = reading(v)
        if now:
            v["scored_at"] = now
    return new


def reading(v: dict) -> str:
    """The PREREG's reading, in the doctrine's words (a routing result; never 'no edge')."""
    if v["lo90"] > 0 and v["bh"]:
        return "earned: interval above 0 and BH-rejected; a candidate arm for the next map (switches nothing; operator decides)"
    if v["lo90"] > 0:
        return "interval above 0, not BH-rejected: not earned; hypothesis closed for this look (LEAF-KEY-FAV-FWD, parked for R&D)"
    return "arm routed away in this leaf (ride / no bet); hypothesis closed for this look (LEAF-KEY-FAV-FWD, parked for R&D)"


# ---- constants frozen by the PREREG's freeze record ----
from datetime import datetime, timezone  # noqa: E402

FORWARD_FREEZE = datetime(2026, 12, 5, 16, 42, 15, tzinfo=timezone.utc)  # the commit time of PREREG.md (ae42024)
CORPUS_CUT = datetime(2026, 11, 12, 0, 25, 0, tzinfo=timezone.utc)  # v1's forward start: the look-back stops here, as the brief says
