# C3: Forecasting Engine
# Phase active: Phase 3+
# Produces calibrated p_estimate and confidence_interval for each market event.
# Null model: mid_price = (bid + ask) / 2
# Edge: edge = p_estimate - market_implied_prob - vig
# Model class: LogisticRegression + Platt scaling (Phase 3 baseline; confirmed at ADR-0004)
# Calibration requirement: ECE < 0.05
# See: METHODOLOGY.md, ARCHITECTURE_OVERVIEW.md

# W148.2 (B-149): the package no longer imports ``forecaster`` (pandas + sklearn, ~110 MB resident) just because a sibling module
# was imported. ``nhl_pregame`` needs numpy only, and ran on the box at 174-290 MB for that reason. ``ModelForecaster`` still
# resolves from the package: PEP 562 imports it on first attribute access.
__all__ = ["ModelForecaster"]


def __getattr__(name):
    if name == "ModelForecaster":
        from prediction_market_bot.c3_forecasting.forecaster import ModelForecaster
        return ModelForecaster
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
