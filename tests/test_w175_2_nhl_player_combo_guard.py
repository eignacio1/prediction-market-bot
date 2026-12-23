"""W175.2: no joint or combo holding two or more legs of one NHL game prices when one is a player leg (GG-2155). Singles, NHL team legs, NBA and NFL
are unchanged."""
from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from prediction_market_bot.board_draws import legs as L, price as PR
from prediction_market_bot.board_draws.contract import GameDraws


def _draws(sport: str, stat: str) -> GameDraws:
    rng = np.random.default_rng(1)
    home, away = rng.poisson(3.0, 2000), rng.poisson(2.8, 2000)
    players = {("home", "AMATTHEWS", stat): rng.poisson(0.9, 2000), ("away", "CMCDAVID", stat): rng.poisson(1.1, 2000)}
    return GameDraws(game_id=f"{sport}:26OCT20EDMTOR", sport=sport, home=home, away=away, n=2000, players=players, periods={}, inputs_stamp={})


def _leg(ticker: str, sport: str, **kw) -> L.Leg:
    return L.Leg(ticker=ticker, sport=sport, game_key=f"{sport}:26OCT20EDMTOR", **kw)


def _player(sport: str, stat: str, side="home", who="AMATTHEWS") -> L.Leg:
    return _leg(f"P-{sport}-{who}", sport, kind="player", side=side, stat=stat, player=who, line=1.0)


def _ml(sport: str) -> L.Leg:
    return _leg(f"ML-{sport}", sport, kind="ml", side="home")


def _total(sport: str) -> L.Leg:
    return _leg(f"T-{sport}", sport, kind="total", line=6.0)


def _refused(r: dict) -> bool:
    return (r["p_all"] is None and r["p_priced_subset"] is None and not r["legs_priced"]
            and {u["reason"] for u in r["legs_unpriced"]} == {PR.NHL_PLAYER_COMBO})


def test_single_nhl_player_leg_still_prices():
    g, leg = _draws("nhl", "points"), _player("nhl", "points")
    assert PR.price_leg(g, leg)["p"] is not None
    assert PR.price_joint(g, [leg])["p_all"] == PR.price_leg(g, leg)["p"]


@pytest.mark.parametrize("other", [_ml("nhl"), _total("nhl"), _player("nhl", "points", "away", "CMCDAVID"), _player("nhl", "points")])
def test_nhl_player_joint_is_refused(other):
    g = _draws("nhl", "points")
    assert _refused(PR.price_joint(g, [_player("nhl", "points"), other]))
    assert _refused(PR.price_joint(g, [other, _player("nhl", "points")], np.full(g.n, 1.0 / g.n)))


def test_nhl_player_combo_is_refused_and_cross_game_singles_are_not():
    g = _draws("nhl", "points")
    legs = [_player("nhl", "points"), _ml("nhl")]
    same = L.Combo(ticker="C", collection="x", same_game=True, legs=legs, games={"nhl:26OCT20EDMTOR": legs})
    assert PR.price_combo({"nhl:26OCT20EDMTOR": g}, same)["p_all"] is None
    other = _leg("P2", "nhl", kind="player", side="home", stat="points", player="AMATTHEWS", line=1.0)
    other = L.Leg(**{**other.__dict__, "game_key": "nhl:26OCT21EDMTOR"})
    g2 = dataclasses.replace(g, game_id="nhl:26OCT21EDMTOR")
    cross = L.Combo(ticker="C2", collection="x", same_game=False, legs=[legs[0], other],
                    games={"nhl:26OCT20EDMTOR": [legs[0]], "nhl:26OCT21EDMTOR": [other]})
    assert PR.price_combo({"nhl:26OCT20EDMTOR": g, "nhl:26OCT21EDMTOR": g2}, cross)["p_all"] is not None


def test_nhl_team_legs_still_price_together():
    assert PR.price_joint(_draws("nhl", "points"), [_ml("nhl"), _total("nhl")])["p_all"] is not None


@pytest.mark.parametrize("sport,stat", [("nba", "points"), ("nfl", "receptions")])
def test_other_sports_player_joints_are_the_plain_joint(sport, stat):
    g = _draws(sport, stat)
    legs = [_player(sport, stat), _ml(sport)]
    want = float(np.mean((g.players[("home", "AMATTHEWS", stat)] >= 1) & (g.home - g.away >= 1)))
    r = PR.price_joint(g, legs)
    assert r["p_all"] == want and not r["legs_unpriced"] and PR.refused_together(legs) is None
