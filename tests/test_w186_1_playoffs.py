"""W186.1: playoff games reach the live football inputs under PM_NFL_PLAYOFF_INPUTS. Default OFF. No network."""
import pandas as pd
import pytest

from prediction_market_bot.nfl_engine import playoffs

ROWS = pd.DataFrame({
    "season": [2025, 2026, 2026, 2026, 2026, 2026, 2026],
    "season_type": ["POST", "REG", "POST", "POST", "PRE", "POST", "REG"],
    "game_type": ["DIV", "REG", "WC", "SB", "PRE", "CON", "REG"],
})


def test_off_keeps_regular_season_only(monkeypatch):
    for value in (None, "", "0", "off"):
        if value is None:
            monkeypatch.delenv(playoffs.FLAG, raising=False)
        else:
            monkeypatch.setenv(playoffs.FLAG, value)
        for got in (playoffs.season_type_rows(ROWS), playoffs.schedule_rows(ROWS)):
            assert got.tolist() == [False, True, False, False, False, False, True]


def test_on_takes_the_four_rounds_from_2026_only(monkeypatch):
    monkeypatch.setenv(playoffs.FLAG, "on")
    want = [False, True, True, True, False, True, True]
    assert playoffs.season_type_rows(ROWS).tolist() == want
    assert playoffs.schedule_rows(ROWS).tolist() == want


@pytest.mark.parametrize("value,weeks", [("off", [18, 18]), ("on", [18, 18, 19])])
def test_player_rates_read_the_playoff_week(tmp_path, monkeypatch, value, weeks):
    from prediction_market_bot.nfl_engine import player_layer as PL

    frame = pd.DataFrame({c: [1, 2, 3] for c in PL.RUNTIME_COLS})
    frame["season"], frame["week"], frame["season_type"] = 2026, [18, 18, 19], ["REG", "REG", "POST"]
    frame["position"], frame["player_id"], frame["player_name"] = "WR", ["a", "b", "a"], ["A.One", "B.Two", "A.One"]
    pytest.importorskip("pyarrow")
    frame.to_parquet(tmp_path / "w2026.parquet")
    monkeypatch.setenv(playoffs.FLAG, value)
    got = PL.load_week_stats(tmp_path, [2026], columns=PL.RUNTIME_COLS)
    assert sorted(got.week.tolist()) == weeks


def test_the_bundle_turns_it_on():
    from pathlib import Path

    text = (Path(__file__).resolve().parents[1] / "deploy" / "board_switches_184.env").read_text()
    assert f"{playoffs.FLAG}=on" in text
