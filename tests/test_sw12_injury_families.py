"""Muse's injury files (from 12-23): a full row passes, a dropped key is refused, a no-games marker passes."""
import json

import pytest

from prediction_market_bot.archive_intake import snapshots as sn

ROW = {"snapshot_at_utc": "2026-12-25T19:00:00Z", "game_id": "g", "home_team": "H", "away_team": "A", "source_url": "u",
       "team": "H", "player": "P", "status": "Out", "reason": None, "report_at_utc": None}


@pytest.mark.parametrize("sport", ["nba", "nhl"])
def test_injury_rows(sport):
    def bad(r):
        return sn.validate_rows(sport, "injuries", json.dumps(r).encode())
    assert bad(ROW) == [] and bad({k: v for k, v in ROW.items() if k != "reason"})
    assert bad({"snapshot_at_utc": "2026-12-25T19:00:00Z", "status": "NO_GAMES", "source_url": "u"}) == []
