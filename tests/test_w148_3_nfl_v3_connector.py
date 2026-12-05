"""W148.3: NFL engine v3 credited in D1 (meta read off the code) and its weather / matchup inputs connected to the router row as logged-only splits."""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))


def test_v3_meta_matches_code():
    import nfl_v3_meta_build as mb
    assert (REPO / "models" / "nfl_board_v3_meta.json").read_text() == mb.render(mb.build()), "rebuild: python3 scripts/nfl_v3_meta_build.py"


def test_v3_meta_names_are_the_dataclass_fields():
    import dataclasses
    from prediction_market_bot.nfl_engine import board_v3 as b3
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    meta = json.loads((REPO / "models" / "nfl_board_v3_meta.json").read_text())
    for f in dataclasses.fields(WeatherContext):
        assert (f"weather_{f.name}" in meta["feature_names"]) == (f.name not in ("source", "lead_h"))
    for s in ("home", "away"):
        for c in dataclasses.fields(b3.SideCross):
            assert f"matchup_{s}_off_{c.name}" in meta["feature_names"]


def test_d1_credits_weather_and_matchup_to_nfl_v3():
    import distance_to_optimum as d
    rows = {r["id"]: r for r in d.depth_models(REPO)}
    r = rows["nfl_board_v3"]
    assert r["status"] == "OK", r
    assert r["classes"] == ["matchup", "weather"]
    assert rows["nfl_pregame_v1"]["classes"] == ["team"]       # v1 unchanged
