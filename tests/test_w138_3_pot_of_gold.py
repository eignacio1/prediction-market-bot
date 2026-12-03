"""W138.3 (EXP-POTEVID-001): the pot-of-gold arm in router v2. Flag OFF is byte-identical to the pre-wave code; the betting
e-process is valid under a skewed null and beats the Gaussian one on a lottery payoff; forward-only scoring; the other four arms
are untouched when the flag is on."""
import json
import math
import os
import random
import sys
from datetime import timedelta

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import w138_3_fixture as F  # noqa: E402

from prediction_market_bot.decision_trees.evidence import betting as B  # noqa: E402
from prediction_market_bot.decision_trees.evidence import pipeline as P  # noqa: E402
from prediction_market_bot.decision_trees.evidence import sequential as S  # noqa: E402
from prediction_market_bot.decision_trees.evidence import weekly as W  # noqa: E402

# sha256 of the files the weekly cron writes on the fixed fixture, produced by the code at commit 1a11bb5 (BEFORE this wave).
GOLDEN_FLAG_OFF = {
    "2026-05-05.json": "86790f796b60ee9713f59dd213a96b9257289d70038f83adcac118196508d19c",
    "2026-05-05.md": "796f836d0f819aff67672aa0f118e28a3b63f15d49534483ebadf5bf1e0626aa",
    "2026-06-23.json": "f3c7154bec136076cd1327685470069ce774645433c024b341080d200954f753",
    "2026-06-23.md": "78e407beaef19a2f3062078d75def09fcbe53e1539936ea2748e90b2c52c6b22",
}
# state.json carries e-process floats whose last digit differs across Python versions (3.11 vs 3.13 log / sum), so it is compared
# after rounding every float to 9 significant digits. Value computed on the pre-wave code (1a11bb5) under 3.11 and 3.13 (SW-10, 12-03).
GOLDEN_STATE_NORM = "f18f7e2a33cee40ea9b776cb418836c863d0d80cfaa3fbf7efb95104623a8cf4"


def _round_floats(o):
    if isinstance(o, float):
        return float("%.9g" % o)
    if isinstance(o, dict):
        return {k: _round_floats(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_round_floats(v) for v in o]
    return o


def _state_norm_hash(path):
    import hashlib
    with open(path) as fh:
        d = json.load(fh)
    return hashlib.sha256(json.dumps(_round_floats(d), sort_keys=True).encode()).hexdigest()


NEED = math.log(10.0)


@pytest.fixture(autouse=True)
def _flag_off(monkeypatch):
    monkeypatch.delenv(P.POT_FLAG, raising=False)
    monkeypatch.delenv("PM_SPLIT_POOLING", raising=False)


# ------------------------------------------------------------------ flag off

def test_flag_off_is_byte_identical_to_pre_wave(tmp_path):
    got = F.run_two_looks(tmp_path)
    got.pop("state.json")
    assert got == GOLDEN_FLAG_OFF
    assert _state_norm_hash(tmp_path / "out" / "state.json") == GOLDEN_STATE_NORM


def test_flag_off_config_and_state_have_no_pot_arm():
    assert tuple(P.Config().arms) == P.ARMS and P.POT not in P.active_arms()
    j = P.State.new(P.ARMS).to_json()
    assert "bet" not in j and "pot_first_look" not in j


def test_flag_off_series_carry_no_pot_net():
    for series in W.series_of(F.build_rows()[:300]).values():
        assert all(P.POT not in o.nets for o in series)


# ------------------------------------------------------------------ the betting e-process

def _null_run(rng, c_of_game, games_per_look, looks, delta=0.0):
    st = [0.0, 0.0, 0.0, 0]
    run = best = 0.0
    for _ in range(looks):
        nets = {}
        for g in range(games_per_look):
            c = c_of_game(rng)
            nets[f"g{g}"] = [(1 - c) if rng.random() < c + delta else -c]
        rets = B.game_returns(nets)
        run += B.increment(st, rets)
        best = max(best, run)
        B.update(st, [x for x, _ in rets.values()], [q for _, q in rets.values()])
    return best


@pytest.mark.parametrize("c_of_game", [lambda r: 0.09, lambda r: r.choice((0.03, 0.06, 0.09, 0.15))])
def test_type_i_error_under_a_skewed_null_stays_under_alpha(c_of_game):
    rng = random.Random(11)
    hits = sum(_null_run(rng, c_of_game, 20, 20) >= NEED for _ in range(400))
    assert hits / 400 <= 0.10  # Ville bound; measured ~1-2%


def test_a_real_lottery_edge_is_found_far_more_often_than_by_the_gaussian_process():
    rng = random.Random(5)
    bet = sum(_null_run(rng, lambda r: 0.09, 39, 20, delta=0.04) >= NEED for _ in range(120)) / 120
    assert bet >= 0.6
    gauss = 0
    rng = random.Random(5)
    for _ in range(120):
        m, v, le, best = 0.0, 0.01, 0.0, 0.0
        for _k in range(20):
            nets = [(0.91 if rng.random() < 0.13 else -0.09) for _g in range(39)]
            mean = sum(nets) / 39
            se2 = max(sum((x - mean) ** 2 for x in nets) / 38 / 39, 0.09 * 0.91 / 39)  # sample var of the mean, floored at the binary null
            le += S.log_e_increment(mean, se2, m, v)
            best = max(best, le)
            p = 1 / v + 1 / se2
            m, v = (m / v + mean / se2) / p, 1 / p
        gauss += best >= NEED
    assert bet > gauss / 120


def test_bet_is_bounded_predictable_and_zero_without_positive_history():
    assert B.bet_fraction(-3.0, 5.0, 4.0) == 0.0 and B.bet_fraction(0.0, 0.0, 0.0) == 0.0
    assert B.bet_fraction(1e6, 1.0, 1.0) == B.LAM_MAX < 1.0
    stats = [4.0, 20.0, 10.0, 8, 0]
    rets_a = {"g1": (9.0, 1.0)}
    rets_b = {"g1": (-1.0, 1.0)}
    lam = B.bet_fraction(*stats[:3])
    assert B.increment(stats, rets_a) == pytest.approx(math.log1p(lam * 9.0))   # the look's own outcome never sets its bet
    assert B.increment(stats, rets_b) == pytest.approx(math.log1p(lam * -1.0))
    assert stats == [4.0, 20.0, 10.0, 8, 0]  # increment() does not mutate; update() is the caller's, after scoring


def test_return_on_stake_is_bounded_below_by_minus_one():
    nets = {"g": [-0.09] * 5, "h": [0.91, -0.09, -0.09], "i": [-0.31, -0.12]}
    for x, q in B.game_returns(nets).values():
        assert x >= -1.0 - 1e-12 and q > 0


# ------------------------------------------------------------------ flag on, through the weekly look

def _lottery_rows(weeks, p_win, per_week=30, seed=3, mid=0.07):
    rng = random.Random(seed)
    rows = []
    for w in range(F.BASE_WEEK, F.BASE_WEEK + weeks):
        for g in range(per_week):
            start = P.LOOK_ANCHOR + timedelta(weeks=w, days=1, hours=g % 5)
            ev = f"KXNBASPREAD-W{w}G{g}"
            rows.append({"sport": "NBA", "market_type": "NBA_SPREAD", "band": "T1", "event_ticker": ev, "market_ticker": ev + "-L",
                         "run_id": "r1", "yes_bid": mid - 0.01, "yes_ask": mid + 0.01, "mid": mid,
                         "y": 1.0 if rng.random() < p_win else 0.0, "p_yes": None,
                         "start_time_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "ts_utc": (start - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ"), "router": {"arm": "NO_BET"}})
    return rows


def _weekly(tmp_path, rows, looks):
    sh, nh = F.write_shadow(tmp_path, rows)
    out = str(tmp_path / "out")
    reps = [W.run(sh, nh, out, F.now_of(look)) for look in looks]
    return out, reps


def test_flag_on_a_planted_lottery_edge_earns_a_pot_leader_and_a_null_does_not(tmp_path, monkeypatch):
    monkeypatch.setenv(P.POT_FLAG, "1")
    # first look at BASE+3 fixes pot_first_look; the planted edge (win 0.20 at cost ~0.08) is forward of it
    _, reps = _weekly(tmp_path / "a", _lottery_rows(16, 0.20), [F.BASE_WEEK + 3, F.BASE_WEEK + 16])
    lead = [e for e in reps[-1]["series"]["NBA|board"]["e_leaders"] if e["arm"] == P.POT]
    assert lead and lead[0]["e"] >= 10 and lead[0]["node_games"] >= 30
    _, reps0 = _weekly(tmp_path / "b", _lottery_rows(16, 0.07), [F.BASE_WEEK + 3, F.BASE_WEEK + 16])  # win rate = price: net < 0 after the fee
    assert not [e for e in reps0[-1]["series"]["NBA|board"]["e_leaders"] if e["arm"] == P.POT and e["e"] >= 10]


def test_flag_on_is_forward_only(tmp_path, monkeypatch):
    monkeypatch.setenv(P.POT_FLAG, "1")
    rows = _lottery_rows(14, 0.20)
    out, reps = _weekly(tmp_path, rows, [F.BASE_WEEK + 7])
    top = W.load_state(os.path.join(out, "state.json"))
    assert top["pot_first_look"] == F.BASE_WEEK + 7 and reps[0]["pot_first_look"] == F.BASE_WEEK + 7
    st = P.State.from_json(top["series"]["NBA|board"])
    assert P.POT in st.arms and st.bet[P.POT] == {} and st.run_e[P.POT] == {}  # looks before the cut were never scored for the arm
    sh, nh = str(tmp_path / "shadow"), str(tmp_path / "nhl")
    W.run(sh, nh, out, F.now_of(F.BASE_WEEK + 14))
    st = P.State.from_json(W.load_state(os.path.join(out, "state.json"))["series"]["NBA|board"])
    looks = {lk for h in st.hist[P.POT].values() for lk, _ in h}
    assert looks and min(looks) >= F.BASE_WEEK + 7


def test_flag_on_leaves_the_four_existing_arms_exactly_as_they_were(tmp_path, monkeypatch):
    rows = F.build_rows()
    off_dir = tmp_path / "off"
    sh, nh = F.write_shadow(off_dir, rows)
    for look in (F.BASE_WEEK + 7, F.BASE_WEEK + 14):
        W.run(sh, nh, str(off_dir / "o"), F.now_of(look))
    monkeypatch.setenv(P.POT_FLAG, "1")
    on_dir = tmp_path / "on"
    sh2, nh2 = F.write_shadow(on_dir, rows)
    for look in (F.BASE_WEEK + 7, F.BASE_WEEK + 14):
        W.run(sh2, nh2, str(on_dir / "o"), F.now_of(look))
    a = W.load_state(str(off_dir / "o" / "state.json"))
    b = W.load_state(str(on_dir / "o" / "state.json"))
    assert set(a["series"]) == set(b["series"])
    for name in a["series"]:
        for field in ("run_e", "hist", "pend", "pend_prior", "pend_null", "leaves"):
            for arm in P.ARMS:
                assert a["series"][name][field][arm] == b["series"][name][field][arm], (name, field, arm)
        assert a["series"][name]["looks"] == b["series"][name]["looks"]


def test_state_with_the_arm_round_trips_exactly_and_an_old_state_can_be_extended(tmp_path, monkeypatch):
    monkeypatch.setenv(P.POT_FLAG, "1")
    cfg = P.Config()
    assert tuple(cfg.arms) == P.ARMS + (P.POT,)
    obs = [P.Obs(("NBA", "S", "T1", 4, "na"), f"g{i}", F.BASE_WEEK + i // 6,
                 {"RIDE": -0.9, "FADE": 0.1 if i % 7 == 0 else -0.09, "MODEL_FADE": None, "MOMENTUM": None,
                  P.POT: 0.91 if i % 7 == 0 else -0.09}) for i in range(60)]
    st = P.advance(P.State.new(cfg.arms), obs, cfg)
    again = P.State.from_json(json.loads(json.dumps(st.to_json())))
    assert again.to_json() == st.to_json() and st.bet[P.POT]
    old = P.State.from_json(json.loads(json.dumps(P.State.new(P.ARMS).to_json())))
    old.extend_arms(cfg.arms)
    assert P.POT in old.arms and old.bet == {P.POT: {}} and old.run_e[P.POT] == {}


def test_judged_n_is_reported_for_a_pot_leader(tmp_path, monkeypatch):
    monkeypatch.setenv(P.POT_FLAG, "1")
    _, reps = _weekly(tmp_path, _lottery_rows(16, 0.20), [F.BASE_WEEK + 3, F.BASE_WEEK + 16])
    lead = [e for e in reps[-1]["series"]["NBA|board"]["e_leaders"] if e["arm"] == P.POT][0]
    assert {"node_games", "node_wins", "below_judged_n"} <= set(lead)
    assert lead["below_judged_n"] == (lead["node_games"] < 30 or lead["node_wins"] < 5)


def test_judged_n_gate_blocks_routing_below_30_games_and_5_wins(monkeypatch):
    monkeypatch.setenv(P.POT_FLAG, "1")
    key = ("NBA", "S", "T1", 4, "na")
    def route(n_games, p_win):
        cfg = P.Config(min_inc_games=1)
        rng = random.Random(2)
        obs = [P.Obs(key, f"g{i}", F.BASE_WEEK + i // 8, {"RIDE": None, "FADE": None, "MODEL_FADE": None, "MOMENTUM": None,
                     P.POT: 0.91 if rng.random() < p_win else -0.09}) for i in range(n_games)]
        return P.run(obs, cfg).route(key)
    big = route(200, 0.45)
    assert big["arm"] == P.POT
    small = route(24, 0.5)  # a strong run but under 30 games at every node
    assert small["arm"] == "NO_BET" and "POT_OF_GOLD" in small["source"]  # the e-process claim exists; the gate held it back
