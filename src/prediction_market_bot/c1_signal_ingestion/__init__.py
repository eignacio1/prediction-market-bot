# C1: Signal Ingestion
# Phase active: Phase 3+
# Ingests DS-01 snapshots (Phase 3) and DS-02 live feed (Phase 6+)
# See: ARCHITECTURE_OVERVIEW.md, INTERFACES_CONTRACTS.md IF-C1-C2
# CRITICAL: All data entering C1 must have temporal_cutoff set.
# CRITICAL: Outcome data (DS-03) must NEVER enter this component — separate path only.

# W135.4 (GG-2014): lazy exports. The four clients below pull in pandas, nba_api (the whole stats endpoint list) and pyarrow
# (~75 MB resident on the 961 MB box); every cron runner that touched ANY c1 module paid for them. A name is imported on
# first access (PEP 562), so `from prediction_market_bot.c1_signal_ingestion import NBAIngestionClient` still works and
# nothing else changes. Pinned by tests/test_c1_lazy_exports.py.
import importlib

_LAZY = {
    "NBAIngestionClient": "prediction_market_bot.c1_signal_ingestion.ingestion",
    "MLBIngestionClient": "prediction_market_bot.c1_signal_ingestion.mlb_ingestion",
    "MLBTeamStatsStore": "prediction_market_bot.c1_signal_ingestion.mlb_team_stats_store",
    "MLBPitcherStatsStore": "prediction_market_bot.c1_signal_ingestion.mlb_pitcher_stats_store",
}

__all__ = list(_LAZY)


def __getattr__(name):
    mod = _LAZY.get(name)
    if mod is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    val = getattr(importlib.import_module(mod), name)
    globals()[name] = val
    return val
