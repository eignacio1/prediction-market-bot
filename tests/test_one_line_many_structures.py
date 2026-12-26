"""W183.5: one view -> structures -> the best few under one budget. No network, no result read."""
import json
from datetime import datetime, timezone

import numpy as np

from prediction_market_bot.c4_risk_engine import slate_exposure as se
from prediction_market_bot.decision_trees import order_permit as op
from prediction_market_bot.decision_trees import order_permit_io as opm
from prediction_market_bot.decision_trees import structures as st

G = "26FEB01MINOKC"
ML, ML_OPP = f"KXNBAGAME-{G}-OKC", f"KXNBAGAME-{G}-MIN"
SPREADS = [f"KXNBASPREAD-{G}-OKC{n}" for n in (2, 5, 8, 11)]
TOTALS = [f"KXNBATOTAL-{G}-{n}" for n in (222, 228, 234)]
QUOTES = {ML: (0.66, 0.02), ML_OPP: (0.34, 0.02), **{t: (p, 0.03) for t, p in zip(SPREADS, (0.60, 0.52, 0.43, 0.35))},
          **{t: (p, 0.03) for t, p in zip(TOTALS, (0.62, 0.50, 0.38))}}
PICKS = [(ML, "yes"), (SPREADS[0], "yes"), (SPREADS[1], "yes"), (SPREADS[2], "yes")]
NOW = datetime(2026, 12, 26, 12, tzinfo=timezone.utc)


def view():
    return st.express(QUOTES, PICKS, seed=3)


def test_every_structure_is_listed_and_few_are_chosen():
    v = view()
    kinds = {s.kind for s in v.structures}
    assert {"nothing", "moneyline", "main_line", "other_line", "two_leg", "three_leg", "offset_pair"} <= kinds
    assert 1 <= len(v.chosen) <= st.MAX_LEGS < len(v.structures)
    assert all(c["stake_usd"] == 1.0 and st.COST_BAND[0] <= c["cost"] <= st.COST_BAND[1] for c in v.chosen)
    assert v.kept >= st.KEEP * v.best_kept >= st.KEEP * st.MIN_KEPT


def test_the_same_opinion_is_never_bought_twice():
    v = view()
    chosen = [{**c, "price_yes": QUOTES[c["ticker"]][0]} for c in v.chosen]
    assert len({c["ticker"] for c in chosen}) == len(chosen)
    if len(chosen) > 1:
        phi = np.corrcoef(se.win_matrix(chosen, 20000, 0.0, True, 9).astype(float))
        assert np.abs(phi[np.triu_indices(len(chosen), 1)]).max() < st.SAME_OPINION + 0.02


def test_a_combo_is_listed_with_why_and_never_chosen():
    v = view()
    combos = [s for s in v.structures if s.kind in ("two_leg", "three_leg")]
    assert combos and all(s.refused and s.cost is None for s in combos)
    assert all(c["kind"] not in ("two_leg", "three_leg") for c in v.chosen)


def test_a_prop_with_no_measured_link_is_refused_by_name_and_not_read_as_independent():
    prop = f"KXNBASTL-{G}-OKCSGILGEOUS2-2"
    v = st.express({**QUOTES, prop: (0.45, 0.04)}, PICKS, seed=3)
    mine = [s for s in v.structures if s.kind == "prop"] or [s for s in v.structures if s.legs and s.legs[0][0] == prop]
    assert mine and all(s.refused and ("unmeasured" in s.refused or "unmodelled" in s.refused) for s in mine)
    assert prop not in {c["ticker"] for c in v.chosen}


def test_no_view_chooses_nothing():
    v = st.express(QUOTES, [], seed=3)
    assert v.why_nothing == "no_view" and v.chosen == []


def test_lines_do_not_move_when_a_prop_is_added_to_the_question():
    legs = [st.leg(t, "yes", *QUOTES[t]) for t in SPREADS]
    a, _ = st.game_wins(legs, QUOTES, 2000, 4)
    b, why = st.game_wins(legs + [st.leg(f"KXNBAPTS-{G}-OKCSGILGEOUS2-30", "yes", 0.5, 0.04)], QUOTES, 2000, 4)
    assert (a == b[:len(legs)]).all()


def test_no_choices_files_means_the_old_map(tmp_path):
    assert st.picks_from_choices("NBA", [], root=tmp_path) is None


def order(ticker, side="yes", price=0.6, stake=1.0):
    return {"ticker": ticker, "side": side, "price_yes": price, "stake_usd": stake}


def test_one_budget_refuses_the_same_bet_twice_and_a_full_game():
    assert op.one_budget(order(ML, price=0.66), [], 5.0)["allow"]
    again = op.one_budget(order(SPREADS[0]), [order(ML, price=0.66)], 5.0)
    assert not again["allow"] and again["reason"] == "same_bet_twice"
    full = op.one_budget(order(TOTALS[1], price=0.5, stake=4.0), [order(ML, price=0.66, stake=4.0)], 5.0)
    assert not full["allow"] and full["reason"] == "game_budget"


def _logs(tmp_path, monkeypatch, switches):
    monkeypatch.setattr(opm.pol, "log_path", lambda: tmp_path / "shadow" / "orders.jsonl")
    monkeypatch.setattr(opm.pol, "switch_value", switches.get)


def test_switch_off_writes_nothing_and_changes_nothing(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch, {})
    assert opm.check("arm", order(ML), NOW) == (True, "off")
    assert list(tmp_path.rglob("*")) == []


def test_log_counts_every_stream_only_logs_and_forgets_what_it_refused(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch, {"PM_ONE_BUDGET": "log"})
    sent = tmp_path / "shadow" / "orders.jsonl"
    path = opm.order_logs()["ride"]
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"event": "ride_order", "ok": True, **order(ML, price=0.66)}) + "\n")
    assert opm.check("arm", order(SPREADS[0]), NOW) == (True, "off")  # a refusal by the budget still sends
    row = json.loads(opm.budget_log_path().read_text().splitlines()[-1])
    assert row["allow"] is False and row["reason"] == "same_bet_twice" and row["open_legs"] == 1
    path = opm.order_logs()["arm"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"event": "arm_order", "ok": True, **order(SPREADS[0])}) + "\n")
    opm.check("scorer_rest", order(TOTALS[1], price=0.5), NOW)
    row = json.loads(opm.budget_log_path().read_text().splitlines()[-1])
    assert row["open_legs"] == 1 and row["allow"] is True and not sent.exists()


def test_a_broken_budget_never_stops_an_order(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch, {"PM_ONE_BUDGET": "log"})
    monkeypatch.setattr(opm, "CONFIG_PATH", tmp_path / "missing.toml")
    assert opm.check("arm", order(ML), NOW) == (True, "off")
    assert json.loads(opm.budget_log_path().read_text())["reason"].startswith("budget_error")
