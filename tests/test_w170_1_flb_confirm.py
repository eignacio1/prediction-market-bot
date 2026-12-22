"""W170.1: H-FLB-TT-1 draft scorer and its box key."""
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sc = _load("scorer_flb_t", "12_EXPLORATORY/market_calibration/scorer_flb.py")
AFTER = sc.FORWARD_START.timestamp() + 86400


def _recs(n, y=1):
    return [sc.record("g%04d" % i, AFTER + i, 0.945, 0.955, y) for i in range(n)]


def test_cell_and_population():
    assert sc.record("g", sc.FORWARD_START.timestamp() - 1, 0.945, 0.955, 1) is None
    assert sc.record("g", AFTER, 0.87, 0.89, 1) is None       # mid under 0.90
    assert sc.record("g", AFTER, 0.85, 0.98, 1) is None       # too wide
    r = sc.record("g", AFTER, 0.945, 0.955, 1)
    assert 0.03 < r["net"] < 0.045


def test_counts_only_between_looks():
    assert sc.report(_recs(sc.LOOKS[0] - 1)) == {"games": sc.LOOKS[0] - 1, "looks_planned": list(sc.LOOKS), "looks": []}


def test_a_short_clean_sweep_does_not_cross_the_first_bound():
    """All wins at 33 games must not be a pass: the null variance, not the sample sd, is used."""
    g = sc.games_of(_recs(33))
    z = sum(x[2] for x in g) / sum(x[3] for x in g) ** 0.5
    assert z < sc.Z[-1]


def test_box_key_is_read_only_and_named():
    bt = _load("box_tasks_flb_t", "scripts/box_tasks.py")
    assert "scripts/flb_confirm_read.py" in bt.TASKS["flb_confirm_read"]
