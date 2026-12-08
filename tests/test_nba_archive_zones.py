import json
from pathlib import Path

from prediction_market_bot.decision_trees.filters import nba_archive as na

ROOT = Path(__file__).resolve().parents[1]


def test_off_by_default(monkeypatch):
    monkeypatch.delenv(na.FLAG, raising=False)
    assert na.zone_filters("ATL", "BOS", "2026-01-10") == {}


def test_prior_season_only():
    assert na.prior_season_label("2026-01-10") == "2024-25"
    assert na.prior_season_label("2025-10-25") == "2024-25"
    assert na.prior_season_label("2026-11-05") == "2025-26"


def test_2026_27_is_unknown(monkeypatch):
    monkeypatch.setenv(na.FLAG, "1")
    assert na.zone_filters("ATL", "BOS", "2026-11-05") == {"zone_matchup@side": "unknown"}


def test_2025_26_resolves(monkeypatch):
    monkeypatch.setenv(na.FLAG, "1")
    assert na.zone_filters("ATL", "BOS", "2026-01-10")["zone_matchup@side"] in ("home_edge", "neutral", "away_edge")


def test_cuts_match_result():
    assert tuple(round(c, 4) for c in json.load(open(ROOT / "12_EXPLORATORY/archive_nba_split/result.json"))["cuts"]) == na.CUTS


def test_vendored_table_complete():
    t = na._profiles()
    assert len({k[0] for k in t if k[1] == "2024-25"}) == 30
