"""W166.2: w166_2_nfl_a is selectable, default unchanged, factors are mean-one, marginal variance is kept."""
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.nfl_engine import player_layer as PLY

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def layer():
    return PLY.load_frozen(REPO / "models")


def test_base_is_bit_identical(layer):
    own, opp = np.arange(0.0, 40.0), np.full(40, 20.0)
    for st in ("REC", "RECYDS", "TD", "PASSYDS"):
        mu, al = PLY.joint_v2_mu_alpha(layer, st, 4.0, own, opp, PLY.joint_v2_spec("base"))
        assert np.array_equal(mu, layer.stats[st].mu(4.0, own, opp)) and al == layer.stats[st].alpha


def test_unknown_version_raises():
    with pytest.raises(KeyError):
        PLY.joint_v2_spec("nope")


def test_nodes_mean_one():
    z, w = PLY.joint_v2_nodes(0.5)
    assert abs(float((z * w).sum()) - 1.0) < 1e-6 and abs(float(w.sum()) - 1.0) < 1e-12
    z0, w0 = PLY.joint_v2_nodes(0.0)
    assert z0.tolist() == [1.0] and w0.tolist() == [1.0]


def test_marginal_mean_and_variance_kept(layer):
    spec = PLY.joint_v2_spec("w166_2_nfl_a")
    rng = np.random.default_rng(0)
    n = 400_000
    own, opp = np.full(n, 24.0), np.full(n, 21.0)
    zt = np.exp(spec["s_team"] * rng.standard_normal(n) - 0.5 * spec["s_team"] ** 2)
    zp = np.exp(spec["s_player"] * rng.standard_normal(n) - 0.5 * spec["s_player"] ** 2)
    sm = layer.stats["REC"]
    mu, al = PLY.joint_v2_mu_alpha(layer, "REC", 5.0, own, opp, spec, zt, zp)
    y = rng.negative_binomial(1.0 / al, 1.0 / (1.0 + al * mu))
    base = sm.mu(5.0, own[:1], opp[:1])[0]
    var_base = base + sm.alpha * base ** 2
    assert abs(y.mean() / base - 1) < 0.02
    assert abs(y.var() / var_base - 1) < 0.08
