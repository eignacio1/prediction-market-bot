"""W160.5: the NFL player layer on board_v3's draws and its GameDraws adapter. Mechanics + conservation + same-index + contract, no network."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping, Optional

import numpy as np
import pytest

from prediction_market_bot.nba_engine import sgp_price as SP
from prediction_market_bot.nfl_engine import board_v3 as B3
from prediction_market_bot.nfl_engine import draws_adapter as DA
from prediction_market_bot.nfl_engine import v3_players as VP
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext

N = 6000
SEED = 20261201
ASOF = datetime(2026, 12, 20, 15, 0, tzinfo=timezone.utc)


@dataclass(frozen=True)
class StandInDraws:
    """Same fields as the W160 spec (board_draws/contract.GameDraws). Only the tests use it; 160.1's class is the one in production."""
    home: np.ndarray
    away: np.ndarray
    periods: Optional[dict]
    players: Mapping[tuple, np.ndarray]
    n: int
    seed: int
    model_id: str
    sport: str
    game_id: str
    as_of: datetime
    inputs_stamp: dict


class FakeRoster:
    def __init__(self, players, now_idx=2026 * 18 + 14):
        self.now_idx, self.by_key = now_idx, {}
        for team, code, pid, rates in players:
            self.by_key.setdefault((team, code), []).append(dict(pid=pid, n=10, last=(2026, 14), rates=rates))


def _rates(**kw):
    base = {k: 0.0 for k in ("PASSATT", "REC", "RSHATT")}
    base.update(kw)
    return base


def roster():
    return FakeRoster([
        ("MIN", "SDARNOLD", "p_qb_h", _rates(PASSATT=34.0)),
        ("MIN", "TJEFFERSON", "p_wr1_h", _rates(REC=6.0)), ("MIN", "JJEFFERSON", "p_wr2_h", _rates(REC=4.5)),
        ("MIN", "KOSTERTAG", "p_te_h", _rates(REC=3.0)), ("MIN", "ACOOK", "p_rb_h", _rates(REC=2.0, RSHATT=17.0)),
        ("MIN", "BHALL", "p_rb2_h", _rates(REC=1.0, RSHATT=7.0)), ("MIN", "OTHER1", "p_o_h", _rates(REC=1.5, RSHATT=1.0)),
        ("ATL", "KPITTS", "p_te_a", _rates(REC=3.5)), ("ATL", "DLONDON", "p_wr1_a", _rates(REC=5.5)),
        ("ATL", "KCOUSINS", "p_qb_a", _rates(PASSATT=33.0)), ("ATL", "BROBINSON", "p_rb_a", _rates(REC=2.5, RSHATT=18.0)),
        ("ATL", "OTHER2", "p_o_a", _rates(REC=2.0, RSHATT=2.0)),
    ])


def cond(**kw):
    return B3.GameConditions(WeatherContext(source="forecast", lead_h=24.0, roof="outdoors", **kw))


@pytest.fixture(scope="module")
def sim():
    sl = (VP.team_slots(roster(), "MIN"), VP.team_slots(roster(), "ATL"))
    h, a, tap = VP.simulate_with_players(cond(wind_mph=5, temp_f=60, precip_mm=0), sl, N, SEED)
    return sl, h, a, tap


def test_slots_from_roster():
    ts = VP.team_slots(roster(), "MIN")
    assert ts.qb["pid"] == "p_qb_h"
    pids = [x["pid"] for x in ts.players]
    assert set(pids) == {"p_wr1_h", "p_wr2_h", "p_te_h", "p_rb_h", "p_rb2_h", "p_o_h"} and len(pids) <= VP.K_SLOTS
    rb = next(x for x in ts.players if x["pid"] == "p_rb_h")
    assert abs(rb["rec"] - 2.0 / VP.TEAM_GAME_MEAN["REC"]) < 1e-9 and abs(rb["rush"] - 17.0 / VP.TEAM_GAME_MEAN["RSHATT"]) < 1e-9   # both shares, own rate / league mean
    assert abs(sum(x["rec"] for x in ts.players) + ts.rec_other - 1.0) < 1e-9 and ts.cdf("rec")[-1] == 1.0
    assert VP.team_slots(roster(), "XXX").qb is None                      # no eligible player -> no QB, no slots, never a made-up one
    stale = FakeRoster([("MIN", "SDARNOLD", "q", _rates(PASSATT=30.0))], now_idx=2026 * 18 + 14 + 9)
    assert VP.team_slots(stale, "MIN").qb is None                         # inactive > MAX_WEEKS_STALE


def test_tap_does_not_move_scores(sim):
    sl, h, a, _ = sim
    h0, a0 = B3.simulate(cond(wind_mph=5, temp_f=60, precip_mm=0), N, SEED, neutral=False)
    assert np.array_equal(h, h0) and np.array_equal(a, a0)


def test_conservation_team_equals_sum_of_players(sim):
    _, _, _, t = sim
    T = t["team"]
    assert np.array_equal(t["rec"]["yds"].sum(axis=1), T["pyds"])           # receiver yards (incl. other bucket) == QB yards, draw by draw
    assert np.array_equal(t["rec"]["n"].sum(axis=1), T["cmp"])
    assert np.array_equal(t["rec"]["td"].sum(axis=1), T["ptd"])
    assert np.array_equal(t["rush"]["n"].sum(axis=1), T["ratt"])
    assert np.array_equal(t["rush"]["yds"].sum(axis=1), T["ryds"])
    assert np.array_equal(t["rush"]["td"].sum(axis=1), T["rtd"])
    assert (T["cmp"] <= T["att"]).all() and (T["int"] <= T["att"] - T["cmp"]).all()
    assert (T["att"].mean() > 15) and (T["ratt"].mean() > 10)               # a football game, not an empty one


def test_points_cover_touchdowns(sim):
    _, h, a, t = sim
    T = t["team"]
    assert (h.astype(int) >= 6 * (T["ptd"][0] + T["rtd"][0])).all() and (a.astype(int) >= 6 * (T["ptd"][1] + T["rtd"][1])).all()


def test_player_arrays_same_index_and_keys(sim):
    sl, h, a, t = sim
    pa = VP.player_arrays(t, sl)
    assert all(len(v) == N for v in pa.values())
    assert ("home", "p_qb_h", "PASSYDS") in pa and ("away", "p_te_a", "REC") in pa and ("home", "p_rb_h", "RRYDS") in pa
    assert np.array_equal(pa[("home", "p_rb_h", "RRYDS")], pa[("home", "p_rb_h", "RECYDS")] + pa[("home", "p_rb_h", "RSHYDS")])
    assert ("home", "p_wr1_h", "RSHATT") not in pa                           # share < 1%: no rush line (not a false zero)
    assert ("home", "p_rb_h", "REC") in pa and ("home", "p_rb_h", "RSHATT") in pa
    assert min(v.min() for v in pa.values()) >= 0


def test_shares_recovered_in_expectation(sim):
    sl, _, _, t = sim
    ts = sl[0]
    rec_n = t["rec"]["n"][0]
    for j, x in enumerate(ts.players):
        want = x["rec"] * t["team"]["cmp"][0].mean()
        assert abs(rec_n[j].mean() - want) < 0.08 * want + 0.05


def test_game_script_moves_players_together(sim):
    sl, h, a, t = sim
    pa = VP.player_arrays(t, sl)
    tot = (h.astype(int) + a)
    assert np.corrcoef(tot, pa[("home", "p_qb_h", "PASSYDS")])[0, 1] > 0.25     # shootouts lift the passer
    assert np.corrcoef(tot, pa[("home", "p_wr1_h", "RECYDS")])[0, 1] > 0.15
    marg = h.astype(int) - a
    assert np.corrcoef(marg, pa[("home", "p_rb_h", "RSHATT")])[0, 1] > 0.1      # leading teams run more (late-game script)


def test_determinism_and_chunk_stream(sim):
    sl, h, a, t = sim
    h2, a2, t2 = VP.simulate_with_players(cond(wind_mph=5, temp_f=60, precip_mm=0), sl, N, SEED)
    assert np.array_equal(t["rec"]["yds"], t2["rec"]["yds"]) and np.array_equal(h, h2)


def test_wind_moves_the_passer():
    sl = (VP.team_slots(roster(), "MIN"), VP.team_slots(roster(), "ATL"))
    _, _, calm = VP.simulate_with_players(cond(wind_mph=5, temp_f=60, precip_mm=0), sl, N, SEED)
    _, _, wind = VP.simulate_with_players(cond(wind_mph=28, temp_f=25, precip_mm=2.0), sl, N, SEED)
    assert wind["team"]["pyds"].mean() < calm["team"]["pyds"].mean() - 8


def _draws(**kw):
    return DA.nfl_game_draws(cond(wind_mph=5, temp_f=60, precip_mm=0), kw.get("line", 3.0), kw.get("total", 45.0), "MIN", "ATL", roster(),
                             "26DEC20ATLMIN", ASOF, n=N, seed=SEED, stamps={"weather": "forecast@2026-12-19T12:00Z"}, contract_cls=StandInDraws)


def test_adapter_spec_fields_and_stamps():
    g = _draws()
    assert (g.n, g.seed, g.sport, g.game_id, g.model_id) == (N, SEED, "nfl", "26DEC20ATLMIN", DA.MODEL_ID)
    assert len(g.home) == len(g.away) == N and g.as_of == ASOF and g.periods is None
    for k in ("weather", "market_anchor", "v3_params", "player_rates", "weights", "player_flags", "player_codes"):
        assert k in g.inputs_stamp
    assert "availability_unchecked" in g.inputs_stamp["player_flags"]
    assert all(len(v) == N for v in g.players.values())


def test_adapter_anchors_to_the_market_like_v3():
    g = _draws(line=3.0, total=45.0)
    m = g.home.astype(int) - g.away
    assert abs(np.median(m) - 3.0) <= 1.0 and abs(np.median(g.home.astype(int) + g.away) - 45.0) <= 1.0
    ref = B3.price_board_v3(cond(wind_mph=5, temp_f=60, precip_mm=0), 3.0, 45.0, n=N, seed=SEED).board
    assert abs(float((m > 0).mean()) - ref.p_home_win()) < 0.03
    assert abs(float((g.home + g.away).mean()) - ref.mean_total()) < 1.2


def test_adapter_resampling_is_deterministic():
    a, b = _draws(), _draws()
    assert np.array_equal(a.home, b.home) and all(np.array_equal(a.players[k], b.players[k]) for k in a.players)


def test_combo_prices_through_the_shared_pricer():
    g = _draws()
    r = SP.price_combo(g, [SP.LegSpec("ml", side="home"), SP.LegSpec("player", line=250, side="home", player="p_qb_h", stat="PASSYDS")])
    assert 0 < r["p_joint"] < min(r["p_marginals"]) + 1e-9
    assert r["resolved"] and r["n_draws"] == N
    td = SP.price_combo(g, [SP.LegSpec("player", line=1, side="home", player="p_rb_h", stat="TD"),
                            SP.LegSpec("total", line=45.5)])
    assert td["lift"] > 1.0                                                  # a TD scorer rides with a high total: dependence the draw carries


def test_missing_contract_raises_not_invents(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules, "prediction_market_bot.board_draws", None)
    monkeypatch.setitem(sys.modules, "prediction_market_bot.board_draws.contract", None)
    with pytest.raises(DA.ContractMissing):
        DA.nfl_game_draws(cond(), 3.0, 45.0, "MIN", "ATL", roster(), "g", ASOF, n=500)


def test_naive_as_of_refused():
    with pytest.raises(ValueError):
        DA.nfl_game_draws(cond(), 3.0, 45.0, "MIN", "ATL", roster(), "g", datetime(2026, 12, 20), n=500, contract_cls=StandInDraws)
