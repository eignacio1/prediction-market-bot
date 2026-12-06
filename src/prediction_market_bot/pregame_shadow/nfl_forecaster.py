"""NFL PregameForecaster (EXP-037 / D3): ticker -> game -> feature row -> one distribution -> p_yes."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Optional
from zoneinfo import ZoneInfo

import pandas as pd

from prediction_market_bot.c1_signal_ingestion.nfl_pregame_features import NFLPregameFeatureBuilder
from prediction_market_bot.c1_signal_ingestion.nfl_pregame_features import FEATURE_NAMES
from prediction_market_bot.pregame_shadow.contract import PregameForecast
from prediction_market_bot.pregame_shadow.reasons import ridge_reasons
from prediction_market_bot.pregame_shadow.nfl_model import NFLPregameModel, p_yes_for

from prediction_market_bot.pregame_shadow.nfl_schedule_index import (  # noqa: F401  W148.2: moved verbatim, names re-exported
    KALSHI_CODES, KALSHI_TO_NFLVERSE, NFLVERSE_TEAMS, NFLScheduleIndex, _EVENT, _MON, _REV, _SERIES_TO_TYPE, _SUFFIX,
    kalshi_to_nflverse, parse_event_ticker, parse_market_ticker)

class NFLForecaster:
    sport = "NFL"

    def __init__(self, model: NFLPregameModel, builder: NFLPregameFeatureBuilder,
                 schedule: NFLScheduleIndex) -> None:
        self.model, self.builder, self.schedule = model, builder, schedule

    def forecast(self, market_ticker: str, as_of_utc: datetime) -> Optional[PregameForecast]:
        p = parse_market_ticker(market_ticker)
        if p is None:
            return None
        g = self.schedule.game(p["game_date"], p["home"], p["away"])
        if g is None:
            return None
        row = self.builder.row(g["home"], g["away"], as_of_utc, g["home_rest"], g["away_rest"])
        if row is None:
            return None
        p_yes = p_yes_for(self.model, row["features"], p["market_type"],
                          subject_is_home=(p["subject"] == g["home"]) if p["subject"] else None,
                          strike=p["strike"])
        p_yes = min(max(p_yes, 1e-4), 1 - 1e-4)
        why = ridge_reasons(self.model.a, FEATURE_NAMES, row["features"], p["market_type"],
                            subject_is_home=(p["subject"] == g["home"]) if p["subject"] else None)
        return PregameForecast("NFL", p["market_type"], p["event_ticker"], market_ticker, p_yes,
                               as_of_utc, self.model.model_id, self.model.sha256, row["sha256"],
                               tuple(why) if why else None)
