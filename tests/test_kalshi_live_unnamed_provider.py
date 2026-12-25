"""Live NFL games name no provider (seen 2026-12-25 01:46Z, HOU at PHI): the reader refused every one and the recorder stayed blind."""
import copy
from datetime import datetime, timezone

import pytest

from prediction_market_bot.c1_signal_ingestion import kalshi_live as K

# the real payload of that minute, description shortened
LIVE = {"type": "football_game", "milestone_id": "m", "details": {
    "away_points": 7, "away_timeouts_remaining": 3, "clock": "00:34", "home_points": 0, "home_timeouts_remaining": 3,
    "last_play": {"description": "punt", "occurence_ts": 1798163172, "occurence_ts_source": "provider", "received_ts_ms": 1798163186695},
    "last_updated_ts": 1798163206, "quarter": 1, "situation": {"down": 1, "goal_to_go": False, "possession_team_id": "h", "side_team_id": "h",
                                                                 "yardline": 26, "yfd": 10}, "status": "inprogress", "widget_status": "live", "winner": ""}}


def _game(sport="NFL"):
    f = {k: "" for k in K.Game.__dataclass_fields__}
    f.update(sport=sport, milestone_id="m", event_ticker="KXNFLGAME-26DEC24HOUPHI", home="PHI", away="HOU", home_team_id="h", away_team_id="a",
             start=datetime(2026, 12, 25, 1, 15, tzinfo=timezone.utc))
    return K.Game(**f)


def test_live_nfl_without_a_provider_is_read():
    s = K.parse_live(LIVE, _game(), 1798163206.0)
    assert (s.status, s.period, s.secs_left_period, s.home_score, s.away_score) == ("live", 1, 34.0, 0, 7)
    assert (s.possession, s.down, s.distance, s.yards_to_endzone, s.provider) == ("home", 1, 10, 74, "")
    assert K.stale_reason(s, 1798163206.0) is None


@pytest.mark.parametrize("change", [{"provider": "someone_new"}, {"situation": None}, {"quarter": None}, {"clock": "drop"}])
def test_a_new_name_or_a_missing_field_is_still_refused(change):
    p = copy.deepcopy(LIVE)
    p["details"].update(change)
    if change.get("clock") == "drop":
        del p["details"]["clock"]
    with pytest.raises(K.LiveError):
        K.parse_live(p, _game(), 1798163206.0)
