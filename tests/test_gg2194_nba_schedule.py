"""GG-2194: the NBA cells kept a 21-day-old schedule after ESPN refused the box, ran out after the 12-24 slate, and the alarm called it "no games"."""
from datetime import datetime, timedelta, timezone

from prediction_market_bot.c1_signal_ingestion import nba_apisports as AP
from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS
from prediction_market_bot.pregame_shadow.nba_forecaster import NBAScheduleIndex
from prediction_market_bot.pregame_shadow.silent_arms import SPECS, ArmInput, evaluate_arm, schedule_ran_out

NOW = datetime(2026, 12, 25, 18, tzinfo=timezone.utc)
OLD = [dict(game_id="401", start_time_utc="2026-12-24T03:00Z", season=2027, season_type=2, state="STATUS_SCHEDULED", completed=False, neutral_site=False,
            home="LAL", away="DEN", home_score=None, away_score=None)]


def test_christmas_games_are_found_and_stored_games_are_untouched():
    before = NBAScheduleIndex(OLD)
    assert before.kickoff_for_event("KXNBAGAME-26DEC25OKCMIN") is None
    games = NS.fill_missing(OLD, NOW, 2027, extra=[])
    assert games[0] is OLD[0] and sum({g["home"], g["away"]} == {"LAL", "DEN"} and g["start_time_utc"][:10] == "2026-12-24" for g in games) == 1
    tip, src = NBAScheduleIndex(games).kickoff_for_event("KXNBAGAME-26DEC25OKCMIN")
    assert tip == datetime(2026, 12, 26, 1, tzinfo=timezone.utc) and src == NS.SOURCE_LABEL
    assert all(g["home_score"] is None and not g["completed"] for g in games[1:])
    assert len([g for g in games if g["start_time_utc"][:7] == "2027-03"]) > 150


def test_a_stored_row_without_teams_does_not_break_the_loader():
    torn = [{"game_id": "x", "start_time_utc": "2026-12-09T20:45Z", "season_type": 2}, {"game_id": "y"}]
    assert NS.fill_missing(torn, NOW, 2027, extra=[])[:2] == torn


def test_a_schedule_that_ends_mid_season_is_an_alarm():
    mine = ArmInput(SPECS["nba_shadow"], [NOW - timedelta(days=2)], NOW - timedelta(days=2))
    sib = ArmInput(SPECS["nba_engine_v3"], [NOW - timedelta(hours=1)], NOW - timedelta(hours=1))
    pre = ArmInput(SPECS["nba_preseason_shadow"], [NOW - timedelta(days=60)], None)
    got = schedule_ran_out([mine, sib, pre], [evaluate_arm(i, NOW) for i in (mine, sib, pre)], NOW)
    assert [a["status"] for a in got] == ["silent", "ok", "idle"] and "schedule ends 2026-12-23" in got[0]["text"]
    alone = schedule_ran_out([mine], [evaluate_arm(mine, NOW)], NOW)
    assert alone[0]["status"] == "idle"


def test_a_dash_for_minutes_is_zero_not_a_crash():
    assert AP._minutes("-") == 0.0 and AP._minutes("31:30") == 31.5


def test_a_finished_game_stored_twice_counts_once():
    from prediction_market_bot.c1_signal_ingestion.nba_pregame_features import NBAFeatureBuilder
    def g(i, day, done=True, src="espn"):
        return dict(game_id=f"{src}{i}", start_time_utc=f"2026-{day}T01:00Z", season_type=2, home="BOS", away="NYK", completed=done,
                    home_score=100 if done else None, away_score=99 if done else None)
    past = [g(i, f"11-{i:02d}") for i in range(2, 30, 3)]
    twice = past + [g(1, "12-10", False), g(1, "12-10", src="api"), g(2, "12-12", False)]
    tip = datetime(2026, 12, 12, 1, tzinfo=timezone.utc)
    f = lambda games: NBAFeatureBuilder(games).row("BOS", "NYK", tip, tip)["features"]
    assert f(twice)["h_3in4"] == 1.0                                                  # the defect
    kept = NS.fill_missing(twice, NOW, 2027, path="/nonexistent", extra=[])
    kept2 = NS.fill_missing(twice, NOW, 2027, extra=[])
    assert len([x for x in kept2 if x["home"] == "BOS" and x["start_time_utc"].startswith("2026-12-10") and x["away"] == "NYK"]) == 1
    assert f(kept2)["h_3in4"] in (0.0, 1.0) and f(kept)["h_3in4"] == 0.0
