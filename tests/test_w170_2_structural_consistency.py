"""W170.2: the ladder consistency checker. Every portfolio family is brute-forced over final scores: its payoff never falls below the floor."""
import itertools
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
for p in (REPO / "src", REPO / "12_EXPLORATORY" / "exec_backfill", REPO / "12_EXPLORATORY" / "structural_consistency"):
    sys.path.insert(0, str(p))

import ladder_check as lc  # noqa: E402
import ladder_run as lr  # noqa: E402
import sealed  # noqa: E402

ZERO = lambda series, price: 0.0  # noqa: E731


def c(ticker, kind, side, line, bid=0.0, ask=1.0):
    return lc.C(ticker, "KXNBA" + kind, kind, side, line, bid, ask)


def payoff(k, side, h, a):
    m = (h - a) if k.side == "home" else (a - h)
    if k.kind == "ml":
        v = 0.5 if m == 0 else float(m > 0)
    elif k.kind == "spread":
        v = float(m >= k.line)
    elif k.kind == "total":
        v = float(h + a >= k.line)
    else:
        v = float((h if k.side == "home" else a) >= k.line)
    return v if side == lc.YES else 1.0 - v


def universe():
    out = []
    for s in ("home", "away"):
        out.append(c("ML" + s, "ml", s, 1.0))
        out += [c("SP%s%d" % (s, n), "spread", s, n) for n in (1, 2, 3, 5)]
        out += [c("TT%s%d" % (s, n), "team_total", s, n) for n in (2, 3, 4, 6)]
    out += [c("T%d" % n, "total", None, n) for n in range(2, 14)]
    return out


@pytest.mark.parametrize("sport,ties", [("nba", False), ("nhl", False), ("nfl", True)])
def test_every_portfolio_the_checker_can_form_pays_its_floor_in_every_score(sport, ties):
    """Make every side nearly free, record every portfolio the masks admit, then replay each over a score grid."""
    seen = []
    orig = lc._Acc.add

    def spy(self, pair, cols, cond=None):
        for idx in itertools.product(*[range(len(x.cs)) for x in cols]):
            if cond is None or bool(cond(*[x.cs[i].line for x, i in zip(cols, idx)])):
                seen.append((pair, [(x.cs[i], x.side) for x, i in zip(cols, idx)]))

    lc._Acc.add = spy
    try:
        lc.check_snapshot(universe(), sport, ZERO)
    finally:
        lc._Acc.add = orig
    scores = [(h, a) for h in range(12) for a in range(12) if ties or h != a]
    assert {p for p, _ in seen} == set(lc.PAIRS)
    for pair, legs in seen:
        worst = min(sum(payoff(k, s, h, a) for k, s in legs) for h, a in scores)
        assert worst >= 1.0 - 1e-9, (pair, [(k.ticker, s) for k, s in legs], worst)


def test_a_coherent_book_has_no_violation_and_an_inverted_ladder_has_one():
    fair = [c("T200", "total", None, 200, 0.58, 0.60), c("T210", "total", None, 210, 0.38, 0.40)]
    assert lc.check_snapshot(fair, "nba", ZERO)[0] == []
    bad = [c("T200", "total", None, 200, 0.48, 0.50), c("T210", "total", None, 210, 0.57, 0.59)]
    (h,), tested = lc.check_snapshot(bad, "nba", ZERO)
    assert h.pair == "mono_total" and h.net == pytest.approx(0.07) and h.n_combos == 1
    assert dict(h.legs) == {"T200": lc.YES, "T210": lc.NO} and tested["mono_total"] and not tested["excl_ml"]


def test_the_fee_is_charged_on_every_leg_and_can_erase_a_gross_violation():
    ml = [c("H", "ml", "home", 1, 0.40, 0.49), c("A", "ml", "away", 1, 0.40, 0.49)]
    assert lc.check_snapshot(ml, "nba", ZERO)[0][0].net == pytest.approx(0.02)
    assert lc.check_snapshot(ml, "nba", lambda s, p: 0.0175)[0] == []


def test_an_empty_or_crossed_side_is_not_a_price():
    assert lc.price_of(c("x", "total", None, 1, 0.0, 1.0), lc.YES) is None
    assert lc.price_of(c("x", "total", None, 1, 0.0, 1.0), lc.NO) is None
    assert lc.price_of(c("x", "total", None, 1, 0.6, 0.5), lc.YES) is None
    assert lc.price_of(c("x", "total", None, 1, 0.3, 0.35), lc.NO) == pytest.approx(0.70)


def test_persistence_depth_and_lag_are_counted_per_game():
    from collections import defaultdict
    import random
    bad = [c("T200", "total", None, 200, 0.48, 0.50), c("T210", "total", None, 210, 0.57, 0.59)]
    fair = [c("T200", "total", None, 200, 0.58, 0.60), c("T210", "total", None, 210, 0.38, 0.40)]
    cells = defaultdict(lr.new_cell)
    depth = {(0.0, "T200"): (5.0, 5.0), (0.0, "T210"): (5.0, 5.0)}
    lr.run_game("nba:G", {0.0: bad, 1200.0: bad, 2400.0: fair}, 3600.0, depth, cells, lc, ZERO, random.Random(1))
    x = cells[("nba", "mono_total")]
    assert (x["tested"], x["snaps"], x["next_seen"], x["next_still"]) == (3, 2, 2, 1)
    assert x["episodes"] == [1200.0] and (x["depth_ok"], x["depth_unknown"]) == (1, 1)
    assert x["lag"]["nba:G"][1] < 0


def test_bh_keeps_only_what_clears_its_rank():
    assert lr.bh({"a": 0.01, "b": 0.5, "c": 0.04}) == {"a", "c"}
    assert lr.bh({"a": 0.9}) == set()


def test_seals_this_check_computes_no_frozen_population():
    """H-POOLED-1 and LEAF-MAP-FWD score v1 router arms on shadow rows. This check assigns none of those arms and reads no row or outcome."""
    assert lc.ARM not in ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD")
    start = datetime(2026, 12, 20, tzinfo=timezone.utc)
    assert sealed.seal_of(lc.ARM, "NBA_SPREAD", start) != "H-POOLED-1"
    for f in ("ladder_check.py", "ladder_run.py"):
        src = (REPO / "12_EXPLORATORY" / "structural_consistency" / f).read_text()
        for word in ("shadow_ledger", "SHADOW_LEDGER", "settled", "settlement_value", "decision_trees", "leaf_map"):
            assert word not in src.split('"""', 2)[2], (f, word)


def test_print_check_needs_both_legs_traded_at_whole_size():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "12_EXPLORATORY/structural_consistency/print_check.py"
    spec = importlib.util.spec_from_file_location("w170_print_check", path)
    pc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pc)

    def row(ticker, side, sec, price, count):
        return {"ticker": ticker, "taker_side": side, "created_time": f"2026-11-22T19:05:{sec:08.5f}Z",
                side + "_price_dollars": str(price), "count_fp": str(count)}

    at = pc.epoch("2026-11-22T19:05:30Z")
    rows = [row("A", "yes", 30, 0.70, 5), row("B", "no", 31, 0.26, 0.01), row("B", "no", 45, 0.24, 100),
            row("B", "yes", 30, 0.10, 100)]
    a, b = pc.leg_prints(rows, "A", "yes", at, 900), pc.leg_prints(rows, "B", "no", at, 900)
    assert len(b) == 2                                   # the other side's trade is not a way to buy this leg
    free = lambda _p: 0.0
    assert pc.closest(a, b, free, free, 0.0)[0] == 1.0   # a fraction of a contract
    assert pc.closest(a, b, free, free, 1.0)[0] == 15.0  # whole contracts on both legs
    assert pc.closest(a, b, lambda _p: 0.5, free) is None
