"""W153.4: pure pieces of 12_EXPLORATORY/pam_nfl_spreads_2025/score.py. No network, no ledgers."""
import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("score_w153_4", REPO / "12_EXPLORATORY" / "pam_nfl_spreads_2025" / "score.py")
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)


def test_quote_forward_fills_and_none_before_first():
    c = [[100, 0.40, 0.44], [200, 0.50, 0.54]]
    assert sc.quote_at(c, 99) is None
    assert sc.quote_at(c, 150) == (0.40, 0.44)
    assert sc.quote_at(c, 500) == (0.50, 0.54)
    assert sc.quote_at([[100, None, 0.5]], 150) is None


def test_summ_detectable_is_2_5_sd_over_sqrt_n():
    g = {f"g{i}": [0.2 if i % 2 else -0.2] for i in range(16)}
    s = sc.summ(g)
    assert s["games"] == 16 and s["rows"] == 16
    assert abs(s["detectable"] - round(2.5 * s["sd_game"] / 4, 4)) < 1e-4


def test_summ_empty():
    assert sc.summ({}) == {"games": 0, "rows": 0}


def test_spec_constants_declared_before_scoring():
    assert (sc.LO, sc.HI, sc.TRAIN_FRAC, sc.MIN_TRAIN_GAMES, sc.T3) == (0.10, 0.90, 0.6, 10, 3300)
