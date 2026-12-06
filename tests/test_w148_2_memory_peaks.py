"""W148.2 (B-149): the evening NBA / NHL / passyds jobs stop loading what they do not use. Every change here is output-neutral, so each test
compares the new code with the old expression computed inline (or asserts what a process does NOT import). The big fixture replays that
measured the peaks are in tests/w148_2_replay_harness.py."""
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _loaded(stmt: str, *mods: str) -> dict:
    """Run ``stmt`` in a fresh interpreter and report which of ``mods`` ended up in sys.modules."""
    code = f"import sys; sys.path[:0] = [{str(ROOT / 'src')!r}, {str(ROOT / 'scripts')!r}, {str(ROOT)!r}]\n{stmt}\n" \
           f"print({{m: m in sys.modules for m in {mods!r}}})"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
    return eval(out.strip().splitlines()[-1])


# ---- import weight -----------------------------------------------------------------------------------------------------------------
def test_nhl_runner_imports_no_pandas_or_sklearn():
    got = _loaded("import run_nhl_shadow_staked", "pandas", "sklearn", "scipy")
    assert got == {"pandas": False, "sklearn": False, "scipy": False}, got


def test_nba_live_engines_import_no_scipy():
    got = _loaded("import prediction_market_bot.nba_engine.live_v2, prediction_market_bot.nba_engine.live", "scipy")
    assert got == {"scipy": False}, got


def test_passyds_snapshot_reads_kickoffs_without_pandas(tmp_path):
    pq_path = tmp_path / "s.parquet"
    pd.DataFrame({"gameday": ["2026-12-06"], "gametime": ["13:00"], "home_team": ["CHI"], "away_team": ["NE"],
                  "home_rest": [7], "away_rest": [7], "x": [1.0]}).to_parquet(pq_path)
    got = _loaded(f"import passyds_prekickoff_snapshot as s; i = s.load_kickoffs({str(pq_path)!r}); "
                  "assert i.kickoff_for_event('KXNFLGAME-26DEC06NECHI')[0].hour == 18", "pandas")
    assert got == {"pandas": False}, got


# ---- the lazy package attributes are the same objects ------------------------------------------------------------------------------
def test_lazy_package_attributes_resolve_to_the_same_objects():
    import prediction_market_bot.c2_feature_store as c2
    import prediction_market_bot.c3_forecasting as c3
    from prediction_market_bot.c2_feature_store.features import FeatureStore
    from prediction_market_bot.c3_forecasting.forecaster import ModelForecaster
    assert c3.ModelForecaster is ModelForecaster and c2.FeatureStore is FeatureStore
    with pytest.raises(AttributeError):
        c3.nope
    with pytest.raises(AttributeError):
        c2.nope


def test_nfl_forecaster_reexports_the_moved_names():
    from prediction_market_bot.pregame_shadow import nfl_forecaster as F, nfl_schedule_index as S
    for n in ("KALSHI_CODES", "KALSHI_TO_NFLVERSE", "NFLVERSE_TEAMS", "NFLScheduleIndex", "kalshi_to_nflverse", "parse_event_ticker",
              "parse_market_ticker"):
        assert getattr(F, n) is getattr(S, n), n


def test_ladder_lazy_norm_is_scipys_norm():
    from scipy.stats import norm
    from prediction_market_bot.quant import ladder as L
    x = np.linspace(-3, 3, 13)
    assert np.array_equal(L.norm.cdf(x), norm.cdf(x)) and np.array_equal(L.norm.ppf(x[1:-1] / 7 + 0.5), norm.ppf(x[1:-1] / 7 + 0.5))
    pts = [(220.0, 0.9), (225.0, 0.7), (230.0, 0.45), (235.0, 0.2), (240.0, 0.08)]
    # values returned by the pre-change module (eager scipy imports), read on origin/main e827408
    fn = L.fit_normal(pts)
    assert fn["mu"] == pytest.approx(229.08973751086853, abs=1e-9) and fn["sigma"] == pytest.approx(7.401320325889398, abs=1e-9)
    kn = L.fit_keynum(pts, 1.1, 1.05)                                       # reaches the deferred scipy.optimize import
    assert kn["n"] == 5 and kn["mu"] == pytest.approx(229.08973751086853, abs=1e-9) and kn["sigma"] == pytest.approx(7.401320325889398, abs=1e-9)


# ---- passyds: the kickoff index built from six columns == the one built from the whole frame ------------------------------------------
def test_passyds_kickoffs_equal_the_full_frame_index(tmp_path):
    import passyds_prekickoff_snapshot as snap
    from prediction_market_bot.pregame_shadow.nfl_forecaster import NFLScheduleIndex
    rows = []
    for i in range(60):
        d = datetime(2026, 9, 10) + timedelta(days=i)
        rows.append({"gameday": d.strftime("%Y-%m-%d"), "gametime": None if i % 7 == 0 else f"{13 + i % 8}:{(i % 4) * 15:02d}",
                     "home_team": ["CHI", "KC", "DAL", "NE"][i % 4], "away_team": ["NE", "BUF", "PHI", "GB"][i % 4],
                     "home_rest": 6.0 + i % 3, "away_rest": None if i % 5 == 0 else 7.0, "noise": float(i)})
    p = tmp_path / "sched.parquet"
    pd.DataFrame(rows).to_parquet(p)
    new, old = snap.load_kickoffs(p), NFLScheduleIndex(pd.read_parquet(p))
    assert new._g.keys() == old._g.keys()
    for k, g in old._g.items():
        n = new._g[k]
        assert n["kickoff_utc"] == g["kickoff_utc"] and (n["home"], n["away"]) == (g["home"], g["away"]), k
    assert any(g["kickoff_utc"] is None for g in new._g.values()) and any(g["kickoff_utc"] is not None for g in new._g.values())


# ---- passyds model: projected + filtered read == read everything, concat, then filter ----------------------------------------------------
def test_passyds_model_runtime_frames_equal_the_full_read(tmp_path, monkeypatch):
    from prediction_market_bot.pregame_shadow import passyds_model as pm
    rng = np.random.default_rng(3)
    cache = tmp_path / "exp_output" / "NFL" / "passyds_cache"
    cache.mkdir(parents=True)
    now = datetime(2026, 12, 6, 17, tzinfo=timezone.utc)
    games = []
    for season in range(2018, 2027):      # Runtime reads every season from 2018 on
        rows = []
        for week in range(1, 12):
            gid = f"{season}_{week}_NE_CHI"
            games.append({"game_id": gid, "gameday": f"{season}-{9 + week // 5:02d}-{(week * 2) % 28 + 1:02d}", "home_team": "CHI",
                          "away_team": "NE", "extra": 1.0})
            for team, opp in (("CHI", "NE"), ("NE", "CHI")):
                for k in range(6):
                    rows.append({"player_id": f"{team}{k}", "player_display_name": f"Qb {team}" if k == 0 else f"P {team}{k}",
                                 "position": "QB" if k < 2 else "WR", "team": team, "opponent_team": opp, "season": season, "week": week,
                                 "season_type": "POST" if (week == 11 and k == 0) else "REG", "game_id": gid,
                                 "attempts": float(rng.integers(0, 45)), "passing_yards": float(rng.normal(240, 50)),
                                 "stat_a": float(rng.random()), "stat_b": "x"})
        pd.DataFrame(rows).to_parquet(cache / f"w{season}.parquet")
    pd.DataFrame(games).to_parquet(cache / "games.parquet")
    monkeypatch.setattr(pm, "_fetch", lambda url, dest, max_age: dest)

    rt = pm.Runtime(tmp_path, ROOT / "models", now)

    ws = pd.concat([pd.read_parquet(cache / f"w{y}.parquet") for y in range(2018, 2027) if (cache / f"w{y}.parquet").exists()], ignore_index=True)
    ws = ws[ws["season_type"] == "REG"]
    sched = pd.read_parquet(cache / "games.parquet")
    pd.testing.assert_frame_equal(rt.qg, pm.qb_games(ws, sched))
    pd.testing.assert_frame_equal(rt.dg, pm.defense_games(ws, sched))
    assert len(rt.qg) > 5 and len(rt.dg) > 5


# ---- NBA history: dropping seasons below the window changes no number built from the kept ones ---------------------------------------------
def _nba_store(raw: Path) -> None:
    rng = np.random.default_rng(5)
    teams = ["ATL", "BOS", "CHI", "DAL", "DEN", "MIA"]
    for season in (2022, 2023, 2024, 2025):
        sch, esp, box = [], [], []
        for d in range(40):
            day = datetime(season - 1, 11, 1, tzinfo=timezone.utc) + timedelta(days=d)
            for g in range(3):
                h, a = (d + g * 2) % 6, (d + g * 2 + 1 + d % 3) % 6
                if h == a:
                    a = (a + 1) % 6
                gid = f"{season}{d:03d}{g}"
                sch.append({"game_id": gid, "season": season, "season_type": "regular-season", "game_date": day.strftime("%Y-%m-%d"),
                            "home_team_id": h + 1, "home_team_abbreviation": teams[h], "away_team_id": a + 1, "away_team_abbreviation": teams[a]})
                esp.append({"date": (day + timedelta(hours=24)).isoformat(), "home_abbreviation": teams[h], "away_abbreviation": teams[a]})
                for side, t in (("home", h), ("away", a)):
                    box.append({"game_id": gid, "team_id": t + 1, "side": side, "points": float(rng.integers(95, 130)), "minutes": "240:00",
                                "field_goals_attempted": float(rng.integers(80, 100)), "field_goals_made": float(rng.integers(35, 50)),
                                "three_pointers_attempted": float(rng.integers(25, 45)), "three_pointers_made": float(rng.integers(8, 18)),
                                "free_throws_attempted": float(rng.integers(15, 30)), "rebounds_offensive": float(rng.integers(6, 14)),
                                "turnovers": float(rng.integers(8, 18)), "unused": 1.0})
        for name, rows in (("schedule", sch), ("espn_schedule", esp), ("team_box", box)):
            (raw / name).mkdir(parents=True, exist_ok=True)
            pd.DataFrame(rows).to_parquet(raw / name / f"{season}.parquet")


def test_load_history_min_season_equals_the_full_history_restricted(tmp_path):
    from prediction_market_bot.nba_engine import live as L, ratings as R
    _nba_store(tmp_path)
    full = L.load_history(str(tmp_path))
    cut = L.load_history(str(tmp_path), min_season=2024)
    kept = full[full["season"] >= 2024].reset_index(drop=True)
    assert set(cut["season"]) == {2024, 2025} and len(cut) == len(kept) > 0
    pd.testing.assert_frame_equal(cut, kept)
    # the ratings a window of (season, season-1) reads are the same with or without the older seasons
    a = R.add_ratings(full[full["season"] <= 2025])
    b = R.add_ratings(cut)
    a = a[a["season"] == 2025].reset_index(drop=True)
    b = b[b["season"] == 2025].reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)
    assert L.load_history(str(tmp_path), min_season=None).equals(full)
