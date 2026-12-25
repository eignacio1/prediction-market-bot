"""W179.2: on a saved slate written the way the box writes it (label NBAENG) every filter returns a value or its unknown count has
a written reason; tonight's minutes reach a demo order; the frozen props candidate's picks do not move when the filters load.
The slate is 2026-01-14's games replayed a year later (scripts/nba_prop_slate.py)."""
import collections
import json
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

from prediction_market_bot.decision_trees import filter_supply as FS
from prediction_market_bot.decision_trees import props_arm_orders as pao
from prediction_market_bot.decision_trees import shadow_route
from prediction_market_bot.decision_trees.filters.nba_props import make_props_supply
from prediction_market_bot.pregame_shadow.nba_engine_props_forecaster import SPORT
from prediction_market_bot.pregame_shadow.runner import run_once
from test_props_candidate_end_to_end import EV, TIP, TK
from test_w130_2_props_arm_orders import env, lines  # noqa: F401 - env is a fixture

SLATE = json.loads((Path(__file__).parent / "fixtures" / "nba_props_slate_w179_2.json").read_text())
LINEUP = "the prior-season team table has no lineup sample for 10 to 17 of the 30 teams"
# filter -> why it may answer "unknown" on more than 20% of this slate
MAY_BE_UNKNOWN = {
    **{f"{k}@{s}": LINEUP for k in ("shooting_lineup_offence_ppp", "defensive_lineup_defence_ppp", "shooters_vs_defenders_offence_ppp")
       for s in ("total", "side")},
    "depth:rest@side": "one of the three replayed games is not on the published 2026-27 schedule",
    "depth:density@total": "same",
    "depth:rotation_out@side": "no injury snapshot file in the test; the box writes one",
    "depth:rotation_out@total": "same",
}


def _answers():
    supply, seen = FS.FilterSupply(), collections.defaultdict(collections.Counter)
    for row in SLATE:
        flt, note = supply.for_row(row)
        assert note is None, note
        depth = supply.depth_for_row(row)
        assert depth is not None
        for k, v in list(flt.items()) + [("depth:" + k, v) for k, v in depth["leaves"].items()]:
            seen[k][str(v)] += 1
    return seen


def test_every_filter_answers_or_the_unknowns_are_counted():
    assert {r["sport"] for r in SLATE} == {"NBAENG"} and len(SLATE) == 220
    seen = _answers()
    assert len(seen) >= 68 + 6
    low = {k for k, c in seen.items() if c["unknown"] > 0.2 * len(SLATE)}
    assert low <= set(MAY_BE_UNKNOWN), {k: seen[k]["unknown"] for k in low - set(MAY_BE_UNKNOWN)}


def test_the_league_name_and_the_engine_name_get_the_same_filters():
    supply, row = FS.FilterSupply(), SLATE[0]
    assert supply.for_row(row) == supply.for_row({**row, "sport": "NBA"}) and row["sport"] == "NBAENG"


def test_frozen_candidate_picks_do_not_move_when_filters_load():
    supply = FS.FilterSupply()
    leaves = {"minutes_trend@player": "flat", "zone_defence@player": "soft", "pace@total": "mid", "rest@player": "normal"}
    for row in SLATE:
        series = row["event_ticker"].split("-")[0]
        a, b = (shadow_route.candidate_fields(row, series, None, f, None, None, props=leaves)["nba_props"]
                for f in (None, supply.for_row(row)[0]))
        assert a == b


def test_minutes_to_a_placed_demo_order(tmp_path, monkeypatch, env):  # noqa: F811
    monkeypatch.setattr(shadow_route, "_SEEN", {})
    days = [date(2026, 12, d).isoformat() for d in (14, 16, 18, 20, 23)]
    games = {str(i): {"date": d, "home": "GSW", "away": "NOP"} for i, d in enumerate(days)}
    players = {("NOP", "Derik Queen"): [(d, {"min": m}) for d, m in zip(days, (24.0, 25.0, 24.0, 25.0, 24.0))]}
    supply = make_props_supply(games, players, FS.nba_depth_profiles())
    fc = SimpleNamespace(forecast=lambda tk, n: SimpleNamespace(sport=SPORT, p_yes=0.6, model_id="m", model_sha256="a",
                                                                feature_row_sha256="b", reasons=None))
    logdir = tmp_path / "rows"
    for now, mid in ((TIP - timedelta(hours=7), 0.55), (TIP - timedelta(minutes=30), 0.62)):
        run_once(forecaster=fc, cells=[("NBA_PLAYER_REBOUNDS", "KXNBAREB")], kickoff_for=lambda e: (TIP, "t"), ledger_dir=logdir,
                 list_markets=lambda s, **k: (True, [{"ticker": TK, "event_ticker": EV, "yes_bid_dollars": f"{mid - .01:.2f}",
                                                      "yes_ask_dollars": f"{mid + .01:.2f}"}]),
                 run_id=now.isoformat(), now_utc=now, code_sha="x", props_for=supply, filter_supply=FS.FilterSupply())
    row = next(r for p in logdir.glob("NBAENG_*.jsonl") for r in map(json.loads, p.read_text().splitlines())
               if r["run_id"] == now.isoformat())
    assert row["router"]["filters_n"] > 0
    assert row["router_candidates"]["nba_props"]["prop_leaves"]["minutes_trend@player"] == "flat"
    # :42 is 18 minutes before an on-the-hour tip (inside the 15 minute floor); :47 is 13 and is refused
    at_47 = pao.act(row, env.client, now=TIP - timedelta(minutes=13), log=env.log)
    assert at_47["reason"] == "outside_band" and not env.client.calls
    placed = pao.act(row, env.client, now=TIP - timedelta(minutes=18), log=env.log)
    assert placed["event"] == pao.ORDER_EVENT and placed["kelly_fraction"] == 0 and len(env.client.calls) == 1
    after = pao.act({**row, "run_id": "late"}, env.client, now=TIP + timedelta(minutes=1), log=env.log)
    assert after["reason"] == "tip_passed" and len(env.client.calls) == 1


def test_tonights_minutes_match_the_judged_rule():
    from prediction_market_bot.nba_engine import prop_minutes as PM
    fit = json.loads((Path(__file__).parents[1] / "12_EXPLORATORY/nba_props_179/FIT.json").read_text())
    assert list(PM.COEF) == fit["minutes"]
    rot = [("Star Guard", [34] * 6), ("Back Guard", [18] * 6), ("Big Man", [28] * 6)]
    roles = {"Star Guard": "G", "Back Guard": "G", "Big Man": "C"}
    full, short = PM.expected(rot, set(), roles, "Back Guard"), PM.expected(rot, {"Star Guard"}, roles, "Back Guard")
    assert short["exp_min"] > full["exp_min"] and short["vacated_min"] == 34
    assert PM.expected(rot, {"Back Guard"}, roles, "Back Guard") == {"listed_out": True, "season_min": 18.0}


def test_no_injury_report_is_an_error_not_nobody_out(monkeypatch, tmp_path):
    from prediction_market_bot.nba_engine import prop_minutes as PM
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    assert PM.row_fn(None, tmp_path, None, None, None, None) is None  # default OFF
    monkeypatch.setenv(PM.SWITCH, "on")
    # No network: this used to ask the league's site, and went red by itself on 12-25, two hours after the fixture's day had a real report.
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots
    monkeypatch.setattr(InjurySnapshots, "_slot", lambda self, d, h, ap: None)
    pl = {("BOS", "Jay Star"): [(f"2026-12-0{i}", {"min": 30.0}) for i in range(1, 6)]}
    fc = SimpleNamespace(pl=pl, tip_for=lambda p: TIP, roster=lambda t, d: [(30.0, "Jay Star", {})])
    parse = lambda t: {"team": "BOS", "game_date": "2026-12-20", "initial": "J", "surname": "STAR"}
    fn = PM.row_fn(fc, tmp_path, TIP - timedelta(hours=2), parse, F._initial, F._norm_surname)
    assert fn("x") == {"error": "no_injury_report"}
