"""W179.4: the low-total shape fix. Synthetic support, no simulator."""
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.nfl_engine import shape_v4 as V4
from prediction_market_bot.nfl_engine.board_v2 import _median_gap, _tilt


def _support():
    h, a = np.meshgrid(np.arange(0, 56), np.arange(0, 56))
    m, t = (h - a).ravel().astype(float), (h + a).ravel().astype(float)
    w = np.exp(-((h.ravel() - 20) ** 2 + (a.ravel() - 18) ** 2) / (2 * 8.0 ** 2))
    return m, t, _tilt(w / w.sum(), m, t, 2.5, 37.5)[0]


def test_low_total_is_widened_and_others_left_alone():
    assert V4.shape_for(39.5).total_sd_mult == V4.LOW_TOTAL_MULT and "under 40" in V4.shape_for(39.5).reason
    assert V4.shape_for(40.0).total_sd_mult == 1.0


def test_widen_total_hits_the_width_and_keeps_the_centre():
    m, t, w = _support()
    q = V4.widen_total(w, m, t, 2.5, 37.5, 1.16)
    a, b = V4.moments(w, m, t), V4.moments(q, m, t)
    assert q.sum() == pytest.approx(1.0)
    assert b["sd_total"] / a["sd_total"] == pytest.approx(1.16, abs=0.01)
    assert b["sd_margin"] == pytest.approx(a["sd_margin"], rel=0.05)
    assert b["corr"] > a["corr"]
    assert abs(_median_gap(t, q, 37.5)) < 0.02 and abs(_median_gap(m, q, 2.5)) < 0.02


def test_multiplier_one_is_identity_and_narrowing_is_refused():
    m, t, w = _support()
    assert V4.widen_total(w, m, t, 2.5, 37.5, 1.0) is w
    with pytest.raises(ValueError):
        V4.widen_total(w, m, t, 2.5, 37.5, 0.9)


def test_shape_v4_is_called_by_nothing():
    root = Path(__file__).resolve().parents[1]
    users = [p for d in ("src", "scripts") for p in (root / d).rglob("*.py")
             if p.name != "shape_v4.py" and "shape_v4" in p.read_text(errors="ignore")]
    assert users == []
