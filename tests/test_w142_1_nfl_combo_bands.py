"""W142.1: NFL combo shadow - GG-2045 (schedule + lines the box actually has) and the per-band tag (cells T1/T2/T3, EXP-NFLCOMBO-003)."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

pytest.importorskip("pyarrow")   # parquet engine (present on the box and in CI)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import nfl_combo_shadow as S  # noqa: E402

NOW = datetime(2026, 12, 5, 16, tzinfo=timezone.utc)
SUF = "26DEC07BUFNE"


def _sched(with_lines=False):
    d = {"season": [2026], "game_type": ["REG"], "gameday": ["2026-12-07"], "gametime": ["13:00"], "home_team": ["NE"], "away_team": ["BUF"],
         "home_score": [float("nan")], "away_score": [float("nan")]}
    if with_lines:
        d.update(spread_line=[3.0], total_line=[41.0])
    return pd.DataFrame(d)


def _m(series, tk, strike, mid):
    return {"ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "floor_strike": strike, "yes_bid_dollars": str(mid - 0.01),
            "yes_ask_dollars": str(mid + 0.01), "series_ticker": series}


LADDERS = {"KXNFLSPREAD": [_m("KXNFLSPREAD", f"KXNFLSPREAD-{SUF}-NE3", 2.5, 0.55), _m("KXNFLSPREAD", f"KXNFLSPREAD-{SUF}-NE4", 3.5, 0.45)],
           "KXNFLTOTAL": [_m("KXNFLTOTAL", f"KXNFLTOTAL-{SUF}-41", 40.5, 0.55), _m("KXNFLTOTAL", f"KXNFLTOTAL-{SUF}-42", 41.5, 0.45)]}


def test_default_schedule_is_the_box_file(tmp_path, monkeypatch):
    """GG-2045: the default path is the cache the box has, not the NFL_EVENTS store that is absent there."""
    assert S.SCHEDULE_CANDIDATES[0] == ("exp_output", "NFL", "cache_w47", "schedule_extended.parquet")
    monkeypatch.setattr(S, "ROOT", tmp_path)
    try:
        S.load_schedule(None)
        raise AssertionError("expected SystemExit")
    except SystemExit as e:
        assert "schedule_extended.parquet" in str(e) and "NFL_EVENTS" in str(e)     # names every path tried
    p = tmp_path.joinpath(*S.SCHEDULE_CANDIDATES[0])
    p.parent.mkdir(parents=True)
    _sched().to_parquet(p)
    assert len(S.load_schedule(None)) == 1


def test_ladder_lines_from_kalshi_ladders():
    ln = S.ladder_lines(LADDERS)
    assert set(ln) == {SUF} and abs(ln[SUF][0] - 3.0) < 1e-9 and abs(ln[SUF][1] - 41.0) < 1e-9


def test_ladder_that_does_not_straddle_gives_no_line():
    bad = {"KXNFLSPREAD": LADDERS["KXNFLSPREAD"], "KXNFLTOTAL": [_m("KXNFLTOTAL", f"KXNFLTOTAL-{SUF}-41", 40.5, 0.9)]}
    assert S.ladder_lines(bad) == {}


def test_slate_without_schedule_lines_uses_ladders_and_frozen_library():
    sl = S.Slate(_sched(), lines_override=S.ladder_lines(LADDERS))
    assert sl.line_source == {SUF: "kalshi_ladder"} and len(sl.lib) > 200
    b = sl.board(SUF)
    assert b is not None
    assert sl.tip(SUF) == datetime(2026, 12, 7, 18, tzinfo=timezone.utc)


def test_slate_game_without_ladder_has_no_board():
    sl = S.Slate(_sched(), lines_override={})
    assert sl.board(SUF) is None and sl.line_source == {}


def test_band_tag_follows_the_pregame_windows():
    leg = (f"KXNFLTOTAL-{SUF}-41", "yes")
    c = {"ticker": "KXMVE-X", "yes_ask_dollars": "0.2", "yes_bid_dollars": "0", "yes_ask_size_fp": "10", "yes_bid_size_fp": "0", "volume_fp": "0",
         "last_price_dollars": "0", "mve_selected_legs": [{"event_ticker": f"KXNFLTOTAL-{SUF}", "market_ticker": leg[0], "side": "yes"}]}
    got = {}
    for h, want in ((30.0, "T1"), (6.0, "T2"), (0.5, "T3"), (2.0, None), (10.0, None)):
        r = S.build_rows([c], lambda s: None, lambda s: ("BUF", "NE"), lambda s: NOW + timedelta(hours=h), NOW, "r", source_for=lambda s: "kalshi_ladder")
        assert len(r) == 1 and r[0]["band"] == want and r[0]["line_source"] == "kalshi_ladder" and r[0]["model_id"] == S.BAND_MODEL_ID
        got[h] = r[0]["band"]
    assert S.build_rows([c], lambda s: None, lambda s: None, lambda s: NOW + timedelta(hours=49), NOW, "r") == []   # beyond the T1 window


def test_player_week_column_read_is_identical(tmp_path):
    """W142.1 memory fix: reading only RUNTIME_COLS gives the same roster as reading all 150 columns (the box has 961 MB)."""
    import numpy as np
    from prediction_market_bot.nfl_engine import player_layer as PL
    rng = np.random.default_rng(0)
    rows = []
    for wk in range(1, 9):
        for pid, nm, pos in (("p1", "Pat Mahomes", "QB"), ("p2", "Travis Kelce", "TE")):
            r = {c: float(rng.integers(0, 80)) for spec in PL.STATS.values() for c in spec["cols"]}
            r.update(player_id=pid, player_name=nm, position_group=pos, season=2026, week=wk, season_type="REG", team="KC",
                     headshot_url="x" * 50, junk_a=1.0, junk_b=2.0)
            rows.append(r)
    pd.DataFrame(rows).to_parquet(tmp_path / "w2026.parquet")
    full = PL.load_week_stats(tmp_path, range(2026, 2027))
    slim = PL.load_week_stats(tmp_path, range(2026, 2027), columns=PL.RUNTIME_COLS)
    assert "junk_a" in full.columns and "junk_a" not in slim.columns
    layer = PL.load_frozen(Path(__file__).resolve().parent.parent / "models")
    a, b = PL.Roster(layer, full).by_key, PL.Roster(layer, slim).by_key
    assert a == b and ("KC", PL.norm_code("Pat Mahomes")) in a
