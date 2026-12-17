"""W161.1: the NBA legacy pricers (``sgp_price.price_combo`` / ``build_leg``, ``combo_price.price_kalshi_combo``) are thin shims over
``board_draws.price``: same import paths, signatures and outputs. The golden file was captured from the PRE-shim code (git 8138ccd) by
``python tests/test_w161_1_nba_pricer_shims.py --capture`` on every case below; the tests compare the shims to it at 1e-9.

Cases cover every caller shape found by the consumer sweep (GG-072): 2- and 3-leg ``LegSpec`` combos of every kind with YES and NO
sides, ties in the draws, an unresolvable joint, a zero-probability leg (lift NaN), the 2-3 leg ValueError, the missing-player KeyError,
and ``price_kalshi_combo`` as ``scripts/nba_combo_shadow.py`` calls it (YES/NO legs, unpriced legs with reasons, cross-stat flag,
all-unpriced -> no ``p_marginals`` key)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.nba_engine import combo_price as CP
from prediction_market_bot.nba_engine import sgp_price as SP

GOLDEN = Path(__file__).parent / "fixtures" / "w161_1_nba_pricer_golden.json"
G = "26NOV24BOSWAS"      # away BOS, home WAS


def _draws(contract=False):
    r = np.random.default_rng(20261217)
    n = 6000
    shared = r.integers(-6, 7, n)
    home = 100 + r.integers(0, 24, n) + shared
    away = 100 + r.integers(0, 24, n) - shared
    away[:400] = home[:400]                                               # ties are in the draws on purpose
    pts = np.clip(8 + (home - 100) // 2 + r.integers(0, 22, n), 0, None)
    players = {("away", "JTATUM", "points"): pts, ("away", "JTATUM", "threes"): np.clip(r.integers(0, 7, n) + shared // 4, 0, None),
               ("away", "JTATUM", "rebounds"): r.integers(0, 14, n), ("away", "JTATUM", "assists"): r.integers(0, 10, n),
               ("home", "ADAVIS", "rebounds"): np.clip(r.integers(0, 16, n) + (home - away) // 5, 0, None),
               ("home", "ADAVIS", "points"): np.clip(r.integers(0, 30, n), 0, None), ("home", "BBEAL", "assists"): r.integers(0, 12, n)}
    if contract:
        from prediction_market_bot.board_draws.contract import GameDraws
        return GameDraws(home, away, players, sport="nba", game_id=f"nba:{G}")
    return SP.GameDraws(home, away, players)


def _spec_cases():
    L = SP.LegSpec
    return {
        "ml_total": [L("ml"), L("total", 215)],
        "ml_away_spread": [L("ml", side="away"), L("spread", 3, "home")],
        "spread_both": [L("spread", 5, "away"), L("spread", 5, "home")],
        "team_total_pair": [L("team_total", 110, "home"), L("team_total", 108, "away"), L("total", 215)],
        "player_pair": [L("player", 20, "away", "JTATUM", "points"), L("player", 3, "away", "JTATUM", "threes")],
        "three_kinds": [L("ml", side="away"), L("total", 205), L("player", 8, "home", "ADAVIS", "rebounds")],
        "unresolvable": [L("total", 10_000), L("ml")],
        "float_lines": [L("total", 214.5), L("spread", 2.5, "home")],
        "zero_leg_nan_lift": [L("total", 10_000), L("team_total", 90, "home")],
        "player_cross_team": [L("player", 25, "home", "ADAVIS", "points"), L("player", 6, "away", "JTATUM", "assists"),
                              L("ml", side="home")],
    }


KALSHI_CASES = {
    "ml_total_reb": [(f"KXNBAGAME-{G}-WAS", "yes"), (f"KXNBATOTAL-{G}-215", "yes"), (f"KXNBAREB-{G}-WASADAVIS23-7", "yes")],
    "same_player_cross_stat": [(f"KXNBAPTS-{G}-BOSJTATUM0-18", "yes"), (f"KXNBA3PT-{G}-BOSJTATUM0-3", "yes")],
    "no_side": [(f"KXNBATOTAL-{G}-215", "no"), (f"KXNBAGAME-{G}-WAS", "yes")],
    "yes_side": [(f"KXNBATOTAL-{G}-215", "yes"), (f"KXNBAGAME-{G}-WAS", "yes")],
    "single_ml": [(f"KXNBAGAME-{G}-WAS", "yes")],
    "single_ml_away": [(f"KXNBAGAME-{G}-BOS", "no")],
    "unpriced_steals": [(f"KXNBAGAME-{G}-WAS", "yes"), (f"KXNBASTL-{G}-BOSJTATUM0-2", "yes")],
    "all_unpriced": [(f"KXNBASTL-{G}-BOSJTATUM0-2", "yes"), (f"KXNBAPTSPROT-{G}-BOSJTATUM0-20", "yes"), (f"KXNBA1HTOTAL-{G}-110", "yes")],
    "spread_teamtotal": [(f"KXNBASPREAD-{G}-WAS4", "yes"), (f"KXNBATEAMTOTAL-{G}-BOS108", "yes"), (f"KXNBATOTAL-{G}-210", "no")],
    "player_not_in_draws": [(f"KXNBAPTS-{G}-WASZZZZ1-20", "yes"), (f"KXNBAGAME-{G}-BOS", "yes")],
    "unparseable": [("KXNBAGAME-NOPE", "yes"), (f"KXNBAGAME-{G}-ZZZ", "yes"), (f"KXNBAGAME-{G}-BOS", "yes")],
    "three_players": [(f"KXNBAREB-{G}-WASADAVIS23-9", "yes"), (f"KXNBAAST-{G}-WASBBEAL3-6", "no"), (f"KXNBAAST-{G}-BOSJTATUM0-5", "yes")],
    "empty": [],
}


def _run_all():
    out = {"sgp": {}, "sgp_contract": {}, "kalshi": {}, "kalshi_contract": {}, "build_leg": {}}
    for tag, contract in (("", False), ("_contract", True)):
        g = _draws(contract)
        for k, specs in _spec_cases().items():
            out["sgp" + tag][k] = SP.price_combo(g, specs)
        for k, legs in KALSHI_CASES.items():
            out["kalshi" + tag][k] = CP.price_kalshi_combo(g, legs)
    g = _draws()
    for k, spec in {"ml_h": SP.LegSpec("ml"), "ml_a": SP.LegSpec("ml", side="away"), "spread": SP.LegSpec("spread", 5, "away"),
                    "total": SP.LegSpec("total", 195), "tt": SP.LegSpec("team_total", 105, "away"),
                    "pl": SP.LegSpec("player", 18, "away", "JTATUM", "points")}.items():
        out["build_leg"][k] = SP.build_leg(g, spec).tolist()
    return out


def _clean(x):
    """JSON-safe, exact: floats as repr strings so 1e-9 is checked on the true value, NaN as 'nan'."""
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return repr(float(x))
    return x


def _same(a, b, path=""):
    if isinstance(a, dict):
        assert isinstance(b, dict) and a.keys() == b.keys(), (path, sorted(a), sorted(b))
        for k in a:
            _same(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), path
        for i, (u, v) in enumerate(zip(a, b)):
            _same(u, v, f"{path}[{i}]")
    elif isinstance(a, str) and isinstance(b, str) and a != b and _isnum(a) and _isnum(b):
        x, y = float(a), float(b)
        assert (math.isnan(x) and math.isnan(y)) or abs(x - y) <= 1e-9, (path, x, y)
    else:
        assert a == b and type(a) is type(b), (path, a, b)


def _isnum(s):
    try:
        float(s)
        return True
    except (TypeError, ValueError):
        return False


@pytest.fixture(scope="module")
def golden():
    return json.loads(GOLDEN.read_text())


def test_shims_equal_the_pre_shim_golden_to_1e9(golden):
    _same(golden, _clean(_run_all()))


def test_the_two_draw_types_price_identically():
    a, b = _draws(False), _draws(True)
    for specs in _spec_cases().values():
        _same(_clean(SP.price_combo(a, specs)), _clean(SP.price_combo(b, specs)))
    for legs in KALSHI_CASES.values():
        _same(_clean(CP.price_kalshi_combo(a, legs)), _clean(CP.price_kalshi_combo(b, legs)))


def test_error_behaviour_is_kept():
    g = _draws()
    with pytest.raises(ValueError, match="2 or 3 legs"):
        SP.price_combo(g, [SP.LegSpec("ml")])
    with pytest.raises(ValueError, match="2 or 3 legs"):
        SP.price_combo(g, [SP.LegSpec("ml")] * 4)
    with pytest.raises(KeyError):
        SP.price_combo(g, [SP.LegSpec("ml"), SP.LegSpec("player", 5, "home", "NOBODY", "points")])
    with pytest.raises(KeyError):
        SP.build_leg(g, SP.LegSpec("player", 5, "home", "NOBODY", "points"))
    with pytest.raises(ValueError, match="unknown leg kind"):
        SP.build_leg(g, SP.LegSpec("moneyline"))


def test_the_shims_route_through_board_draws_price(monkeypatch):
    """No arithmetic of their own: break the board pricer and the shims must break with it."""
    from prediction_market_bot.board_draws import price as PR

    def boom(*a, **k):
        raise RuntimeError("board pricer reached")
    monkeypatch.setattr(PR, "price_joint", boom)
    with pytest.raises(RuntimeError, match="board pricer reached"):
        SP.price_combo(_draws(), [SP.LegSpec("ml"), SP.LegSpec("total", 200)])
    with pytest.raises(RuntimeError, match="board pricer reached"):
        CP.price_kalshi_combo(_draws(), [(f"KXNBAGAME-{G}-WAS", "yes")])


if __name__ == "__main__" and "--capture" in sys.argv:
    GOLDEN.parent.mkdir(exist_ok=True)
    GOLDEN.write_text(json.dumps(_clean(_run_all()), indent=1, sort_keys=True))
    print("captured", GOLDEN)
