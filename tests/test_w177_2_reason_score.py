"""W177.2: the reason score. Switch off = every route unchanged; an unarmed score records and changes no route; an armed one has the
last word, NO_BET included; disagreeing reasons mean no bet; every reason says why in words."""
import csv
import gzip
import json
from pathlib import Path

import pytest

from prediction_market_bot.decision_trees import reasons as R
from prediction_market_bot.decision_trees import router
from prediction_market_bot.research_desk import conviction as cv
from tests.test_w160_1_board_challenger import evidences, situations

ROWS = situations()[:2000]
FACTS = {"home": "DET", "away": "ORL", "family": "spread", "yes": "DET", "bid": 0.39, "ask": 0.41, "move": 0.05,
         "miss": {"DET": 0.0, "ORL": 70.0}, "out": {"ORL": ["Orlando's second-best scorer A B is out"], "DET": []},
         "burden": {"DET": 0.0, "ORL": 1.25}, "rest_note": {"ORL": "Orlando played last night and is on the road", "DET": ""}}
WEIGHTS = {"absence_team": 0.2, "rest_team": 0.2, "line_move": 0.05}


def nba(**facts):
    f = {**FACTS, **facts}
    return router.Situation("NBA", "KXNBASPREAD", "KXNBASPREAD-26MAR10ORLDET-DET3", "KXNBASPREAD-26MAR10ORLDET", "T6-24h", f["bid"], f["ask"],
                            0.01, 0.5, None, None, "NBA_GAME_SPREAD", "T3", None, facts=f)


def weights_file(tmp_path, passes):
    p = tmp_path / "w.json"
    p.write_text(json.dumps({"held_out_passes": passes, "weights": WEIGHTS}))
    return p


def use(monkeypatch, tmp_path, passes):
    p = weights_file(tmp_path, passes)
    monkeypatch.setattr(R, "load_weights", lambda path=p: WEIGHTS)
    monkeypatch.setattr(R, "armed", lambda path=p: passes)
    monkeypatch.setenv(R.SWITCH, "1")


def saved_rows(n=2000):
    path = Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "tree_refit_nba" / "rows_w173_1.csv.gz"
    with gzip.open(path, "rt") as fh:
        for r, _ in zip(csv.DictReader(fh), range(n)):
            series, bid, ask = r["ticker"].split("-")[0], float(r["bid"]), float(r["ask"])
            yield router.Situation("NBA", series, r["ticker"], r["ticker"].rsplit("-", 1)[0], "T6-24h", bid, ask, (ask - bid) / 2, 0.5,
                                   None, None, f"NBA_{R.FAMILIES[series].upper()}", r["band"], None)


def test_switch_off_leaves_2000_saved_rows_byte_identical(monkeypatch):
    monkeypatch.delenv(R.SWITCH, raising=False)
    rows = list(saved_rows())
    for ev in evidences().values():
        off = [json.dumps(router.route_record(router.route(s, ev)), sort_keys=True, default=str) for s in rows]
        core = [json.dumps(router.route_record(router._route_core(s, ev)), sort_keys=True, default=str) for s in rows]
        assert len(off) == 2000 and off == core and not any('"reason":' in x for x in off)


def test_the_shipped_score_failed_so_it_changes_no_route(monkeypatch):
    assert R.armed() is False and set(R.load_weights()) == set(R.NAMES)
    monkeypatch.setenv(R.SWITCH, "1")
    ev = router.Evidence()
    for s in [*ROWS, nba()]:
        got, core = router.route(s, ev), router._route_core(s, ev)
        assert (got.tree, got.side, got.reasons) == (core.tree, core.side, core.reasons)
    rec = router.route(nba(), ev).reason
    assert rec["arm"] == "NO_BET" and rec["why"] == R.FAILED and rec["for"]


def test_agreeing_reasons_pick_side_and_arm_in_words(monkeypatch, tmp_path):
    use(monkeypatch, tmp_path, True)
    r = router.route(nba(), router.Evidence())
    assert (r.tree, r.side) == (router.FADE, "yes") and r.reasons[0] == "reason_score:reasons agree"
    said = [x["words"] for x in r.reason["for"]]
    assert "Orlando's second-best scorer A B is out" in said and "Orlando played last night and is on the road" in said
    assert router.route_record(r)["reason"] == r.reason


@pytest.mark.parametrize("facts, why", [
    (dict(miss={"DET": 70.0, "ORL": 0.0}), "the reasons disagree"),
    (dict(burden={"DET": 0.0, "ORL": 0.0}, move=0.0), "only 1 reason group(s) speak for a side"),
    (dict(bid=0.39, ask=0.60, miss={"DET": 30.0, "ORL": 45.0}), "the score does not clear the price plus fee"),
])
def test_no_bet_wins_over_the_core_route(monkeypatch, tmp_path, facts, why):
    use(monkeypatch, tmp_path, True)
    r = router.route(nba(**facts), router.Evidence())
    assert r.tree == router.NO_BET and r.side is None and r.reason["why"] == why


def test_an_unarmed_record_keeps_what_the_rule_would_have_said():
    rec = R.decide(FACTS, WEIGHTS, "KXNBASPREAD", armed=False)
    assert rec["action"] is None and rec["would"] == {"arm": "FADE", "side": "yes", "why": "reasons agree"}


def test_without_a_feed_the_game_reasons_are_unknown():
    s = router.Situation("NBA", "KXNBAGAME", "KXNBAGAME-26MAR10ORLDET-DET", "KXNBAGAME-26MAR10ORLDET", "T6-24h", 0.49, 0.51,
                         0.01, 0.5, None, None, "NBA_GAME_WINNER", "T3", None)
    rec = R.decide(R.facts_from_situation(s), WEIGHTS, s.family)
    assert rec["arm"] == "NO_BET" and "absence_team" in rec["unknown"] and "rest_team" in rec["unknown"]
    assert R.facts_from_situation(router.Situation("NHL", "KXNHLGAME", "t", "e", "T6-24h", 0.4, 0.42, 0.01, 0.5, None, None, None, None, None)) is None


def test_the_score_ranking_takes_one_pick_a_game_by_the_size_of_the_push():
    c = lambda game, t, score: cv.Candidate("2026-03-10", "NBA", "winner", game, t, 0.5, 0.49, 0.51, 1.0, score)
    got = cv.score_board([c("g", "KXNBAGAME-g-1", 0.02), c("g", "KXNBAGAME-g-2", -0.09), c("h", "KXNBAGAME-h", 0.05), c("i", "KXNBAGAME-i", 0.0)])
    assert [(r, k.c.ticker, k.side) for r, k in got] == [(1, "KXNBAGAME-g-2", "no"), (2, "KXNBAGAME-h", "yes")]


def test_router_weights_are_the_fit_script_output():
    root = Path(__file__).resolve().parents[1]
    fitted = root / "12_EXPLORATORY" / "reason_score" / "reason_weights.json"
    assert R.WEIGHTS_PATH.read_bytes() == fitted.read_bytes()
