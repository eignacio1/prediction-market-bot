"""W178.4: prop_shapes reads scipy.special (the late pass's memory); each curve equals the scipy.stats form it replaced."""
import subprocess
import sys
from pathlib import Path

import pytest
from scipy import stats

from prediction_market_bot.board_draws import prop_shapes as PS


@pytest.mark.parametrize("j", [-1, -0.5, 0, 0.5, 3, 24, 80.5])
@pytest.mark.parametrize("mu", [0.01, 1.3, 22.0, 300.0])
def test_count_tails_match_scipy_stats(j, mu):
    assert PS._poisson_sf(j, mu) == pytest.approx(float(stats.poisson.sf(j, mu)), abs=1e-12)
    for n in (0.7, 4.0, 55.5):
        p = n / (n + mu)
        assert PS._nbinom_sf(j, n, p) == pytest.approx(float(stats.nbinom.sf(j, n, p)), abs=1e-12)


@pytest.mark.parametrize("p_main", [0.02, 0.31, 0.5, 0.93])
@pytest.mark.parametrize("line", [1.0, 9.5, 27.0])
def test_continuous_curves_match_scipy_stats(p_main, line):
    import math
    pi0, sigma, k, main = 0.05, 0.6, 2.4, 15.0
    q = PS._q(PS._clip(p_main), pi0)
    m = math.log(main - 0.5) - sigma * stats.norm.isf(q)
    want = (1 - pi0) * stats.norm.sf((math.log(max(line - 0.5, 1e-9)) - m) / sigma)
    assert PS.p_hurdle_lognormal(main, p_main, line, pi0=pi0, sigma=sigma) == pytest.approx(float(want), abs=1e-12)
    scale = (main - 0.5) / stats.gamma.isf(q, k)
    want = (1 - pi0) * stats.gamma.sf(max(line - 0.5, 1e-9), k, scale=scale)
    assert PS.p_hurdle_gamma(main, p_main, line, pi0=pi0, k=k) == pytest.approx(float(want), abs=1e-12)


def test_importing_the_shapes_does_not_load_scipy_stats():
    src = str(Path(__file__).resolve().parent.parent / "src")
    code = f"import sys; sys.path.insert(0, {src!r}); import prediction_market_bot.board_draws.prop_shapes; print('scipy.stats' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip() == "False"
