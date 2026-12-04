"""W141.4 (EXP-NFLD1-001 s8): the NFL engine v3 challenger writes its own rows beside the frozen NFL rows and changes nothing else.

Covers: ladder -> market main lines; one pricing path for v2 / v3-neutral / v3-conditioned; PIT input stamps; skip reasons; the T1 stage;
the flag-off proof (frozen rows byte-identical, nothing created, stage never called); the silent-arm probe; the switch ships off.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.nfl_engine import board_v3 as b3  # noqa: E402
from prediction_market_bot.nfl_engine.board_v2 import price_board  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402
from prediction_market_bot.pregame_shadow import nfl_v3_challenger as v3  # noqa: E402
from prediction_market_bot.pregame_shadow import silent_arms as sa  # noqa: E402
from prediction_market_bot.pregame_shadow.contract import PregameForecast  # noqa: E402

NOW = datetime(2026, 12, 6, 17, 5, tzinfo=timezone.utc)
KICK = datetime(2026, 12, 7, 18, 0, tzinfo=timezone.utc)          # 24.9 h out: a T1 row
EV = "26DEC07NYGDAL"                                              # away NYG at home DAL
N = 2500                                                          # draws: enough for a signed effect, fast for a test


def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _mk(ticker, series, p, strike=None):
    return {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], "floor_strike": strike,
            "yes_bid_dollars": round(p - 0.01, 4), "yes_ask_dollars": round(p + 0.01, 4)}


def _slate(mu_m=3.0, sd_m=13.0, mu_t=45.0, sd_t=9.0):
    """Kalshi-shaped lists for one game whose market median spread is mu_m (home favoured) and median total mu_t."""
    spread = []
    for n in range(1, 9):
        s = n - 0.5
        spread.append(_mk(f"KXNFLSPREAD-{EV}-DAL{n}", "KXNFLSPREAD", 1 - _phi((s - mu_m) / sd_m), s))       # P(M > s)
        spread.append(_mk(f"KXNFLSPREAD-{EV}-NYG{n}", "KXNFLSPREAD", _phi((-s - mu_m) / sd_m), s))        # P(M < -s)
    total = [_mk(f"KXNFLTOTAL-{EV}-{n}", "KXNFLTOTAL", 1 - _phi((n - 0.5 - mu_t) / sd_t), n - 0.5) for n in range(38, 54)]
    game = [_mk(f"KXNFLGAME-{EV}-DAL", "KXNFLGAME", 0.60), _mk(f"KXNFLGAME-{EV}-NYG", "KXNFLGAME", 0.40)]
    tt = [_mk(f"KXNFLTEAMTOTAL-{EV}-DAL{n}", "KXNFLTEAMTOTAL", 1 - _phi((n - 0.5 - 24) / 7), n - 0.5) for n in (20, 24, 28)]
    return {"KXNFLSPREAD": spread, "KXNFLTOTAL": total, "KXNFLGAME": game, "KXNFLTEAMTOTAL": tt}


def _sched(seasons=(2022, 2023, 2024, 2025), per=270, seed=3):
    rng = np.random.default_rng(seed)
    rows = []
    for s in seasons:
        line = np.round(rng.normal(1.5, 6, per) * 2) / 2
        tl = np.round(rng.normal(45, 4, per) * 2) / 2
        m = np.round(line + rng.normal(0, 13, per))
        t = np.round(tl + rng.normal(0, 9, per)).clip(14, 90)
        t = t + (t - m) % 2
        rows.append(pd.DataFrame(dict(season=s, home_score=(t + m) / 2, away_score=(t - m) / 2, spread_line=line, total_line=tl)))
    return pd.concat(rows, ignore_index=True)


class _Book:
    def __init__(self, x=(0.0, 0.0, 0.0), y=(0.0, 0.0, 0.0)):
        self.h, self.a = x, y

    def cross(self, season, week, off, dfn, metric):
        v = self.h if off == "DAL" else self.a
        return v[("pass", "rush", "pressure").index(metric)]


class _Prov:
    """The slice of NflProviders the challenger uses."""

    def __init__(self, ctx=None, issued="2026-12-06T16:50:00+00:00", cross_h=(0.0, 0.0, 0.0), cross_a=(0.0, 0.0, 0.0), last_week=3):
        self.ctx = ctx or WeatherContext("none")
        self.issued = issued
        self.book = _Book(cross_h, cross_a)
        self.tg = pd.DataFrame({"season": [2026] * last_week + [2025], "week": list(range(1, last_week + 1)) + [18]})
        self.weather_calls = 0

    def game(self, row):
        if "NYGDAL" not in row["event_ticker"]:
            raise ValueError("nfl_game_not_in_schedule")
        return {"season": 2026, "week": 14, "home": "DAL", "away": "NYG"}

    def weather(self, row):
        self.weather_calls += 1
        return self.ctx, self.issued

    def terms(self, row):
        return None, None, "2026-11-10T06:00:00Z"

    def lines(self, row):
        return None, None


def _fc(prov=None, slate=None, **kw):
    return v3.NFLV3Challenger(_sched(), prov or _Prov(), slate or _slate(), n_draws=N, **kw)


# ---------------------------------------------------------------- ladder -> the market's own lines
def test_ladder_median_recovers_the_centre_of_a_normal_ladder():
    pts = [(n - 0.5, 1 - _phi((n - 0.5 - 3.0) / 13.0)) for n in range(-6, 12)]
    x, meta = v3.ladder_median(pts)
    assert x == pytest.approx(3.0, abs=0.05) and not meta["nonmonotone"]


def test_ladder_median_refuses_what_it_cannot_read():
    assert v3.ladder_median([(0.5, 0.9), (1.5, 0.8)])[1]["reason"] == "no_straddle"          # never extrapolates
    assert v3.ladder_median([(0.5, 0.9), (6.5, 0.1)])[1]["reason"] == "ladder_gap"           # points too far apart
    assert v3.ladder_median([])[1]["reason"] == "no_straddle"


def test_game_ladders_home_and_away_subjects_agree_and_wide_books_are_ignored():
    lad = v3.game_ladders(_slate(mu_m=3.0))[("2026-12-07", "NYG", "DAL")]
    home_pts = [pt for pt in lad["spread"] if pt[0] > 0 and pt[1] < 0.55]     # home subjects: P(M > s), s > 0
    assert len(lad["spread"]) == 16 and home_pts                              # both subjects are in the pooled ladder
    away_pts = [pt for pt in lad["spread"] if pt[0] < 0]                      # away subjects were flipped onto the same axis
    assert len(away_pts) == 8 and all(0 < g < 1 for _, g in away_pts)
    assert v3.ladder_median(lad["spread"])[0] == pytest.approx(3.0, abs=0.1)
    assert v3.ladder_median(lad["total"])[0] == pytest.approx(45.0, abs=0.1)
    s = _slate()
    for m in s["KXNFLTOTAL"]:
        m["yes_bid_dollars"], m["yes_ask_dollars"] = 0.01, 0.99                                # 49c half-spread: not a price
    assert v3.game_ladders(s)[("2026-12-07", "NYG", "DAL")]["total"] == []


def test_a_strike_that_disagrees_with_floor_strike_is_not_a_ladder_point():
    s = _slate()
    s["KXNFLTOTAL"][0]["floor_strike"] = 99.5
    assert len(v3.game_ladders(s)[("2026-12-07", "NYG", "DAL")]["total"]) == len(s["KXNFLTOTAL"]) - 1


# ---------------------------------------------------------------- one pricing path
def test_one_function_prices_every_board_and_home_plus_away_plus_tie_is_one():
    lib = v3.build_library(_sched(), before_season=2026)
    b = price_board(lib, 3.0, 45.0)
    ph, pa = v3.leg_p(b, f"KXNFLGAME-{EV}-DAL", "DAL", "NYG"), v3.leg_p(b, f"KXNFLGAME-{EV}-NYG", "DAL", "NYG")
    tie = b.p_margin_eq(0)
    assert ph + pa + tie == pytest.approx(1.0, abs=1e-9)
    assert v3.leg_p(b, f"KXNFLTOTAL-{EV}-46", "DAL", "NYG") == pytest.approx(b.p_total_ge(46))
    assert v3.leg_p(b, f"KXNFLSPREAD-{EV}-DAL3", "DAL", "NYG") == pytest.approx(b.p_margin_ge(3))
    assert v3.leg_p(b, f"KXNFLSPREAD-{EV}-NYG3", "DAL", "NYG") == pytest.approx(1 - b.p_margin_ge(-2))     # away by >= 3
    assert v3.leg_p(b, f"KXNFLTEAMTOTAL-{EV}-DAL24", "DAL", "NYG") == pytest.approx(b.p_team_ge(True, 24))
    assert v3.leg_p(b, f"KXNFLTOTAL-{EV}-46", "XXX", "YYY") == pytest.approx(b.p_total_ge(46))              # totals have no team
    assert v3.leg_p(b, f"KXNFLGAME-{EV}-ZZZ", "DAL", "NYG") is None                                         # a team not in this game


# ---------------------------------------------------------------- the challenger on one synthetic game
def _ask(fc, ticker):
    return fc.forecast(ticker, NOW)


def test_all_four_families_price_with_three_comparators_on_one_row():
    fc = _fc()
    for t in (f"KXNFLGAME-{EV}-DAL", f"KXNFLSPREAD-{EV}-DAL3", f"KXNFLTOTAL-{EV}-46", f"KXNFLTEAMTOTAL-{EV}-DAL24"):
        f = _ask(fc, t)
        assert isinstance(f, PregameForecast) and f.sport == "NFLV3" and 0 < f.p_yes < 1
        x = fc.row_extra_for(t)
        assert 0 < x["p_yes_v3_neutral"] < 1 and 0 < x["p_yes_board_v2"] < 1
        assert x["ml_tie_rule_unverified"] is (t.startswith("KXNFLGAME"))
    assert fc.model_id.startswith("nfl_board_v3@") and not fc.skips


def test_the_boards_are_anchored_to_the_markets_own_lines():
    fc = _fc(slate=_slate(mu_m=3.0, mu_t=45.0))
    _ask(fc, f"KXNFLTOTAL-{EV}-46")
    inp = fc.row_extra_for(f"KXNFLTOTAL-{EV}-46")["v3_inputs"]
    assert inp["main_spread_home"] == pytest.approx(3.0, abs=0.1) and inp["main_total"] == pytest.approx(45.0, abs=0.1)
    assert inp["line_source"] == "kalshi_ladder_mid_interp"
    # a total rung right at the market median prices near a coin on every board
    _ask(fc, f"KXNFLTOTAL-{EV}-45")
    x = fc.row_extra_for(f"KXNFLTOTAL-{EV}-45")
    assert x["p_yes_board_v2"] == pytest.approx(0.5, abs=0.07) and x["p_yes_v3_neutral"] == pytest.approx(0.5, abs=0.07)


def test_no_weather_and_no_matchup_makes_conditioned_equal_neutral_exactly():
    fc = _fc(prov=_Prov(WeatherContext("none")))
    f = _ask(fc, f"KXNFLTOTAL-{EV}-46")
    assert f.p_yes == pytest.approx(fc.row_extra_for(f"KXNFLTOTAL-{EV}-46")["p_yes_v3_neutral"], abs=1e-12)


def test_forecast_wind_moves_the_conditioned_over_down_and_leaves_neutral_alone():
    calm = _fc(prov=_Prov(WeatherContext("forecast", "outdoors", 55.0, 3.0, 0.0, 24.0)))
    wind = _fc(prov=_Prov(WeatherContext("forecast", "outdoors", 28.0, 26.0, 0.8, 24.0)))
    t = f"KXNFLTOTAL-{EV}-46"
    pc, pw = _ask(calm, t).p_yes, _ask(wind, t).p_yes
    assert pw < pc - 0.01                                                     # the draws moved, after anchoring
    assert calm.row_extra_for(t)["p_yes_v3_neutral"] == pytest.approx(wind.row_extra_for(t)["p_yes_v3_neutral"], abs=1e-12)
    w = wind.row_extra_for(t)["v3_inputs"]["weather"]
    assert w["used"] is True and w["source"] == "forecast" and w["wind_mph"] == 26.0 and w["exposure_wind"] > 0
    assert w["issued_utc"] == "2026-12-06T16:50:00+00:00" and w["lead_h"] == 24.0


def test_a_forecast_too_close_to_kickoff_is_refused_and_the_row_says_so():
    fc = _fc(prov=_Prov(WeatherContext("forecast", "outdoors", 20.0, 30.0, 2.0, 3.0)))        # issued 3h before kickoff
    t = f"KXNFLTOTAL-{EV}-46"
    f = _ask(fc, t)
    w = fc.row_extra_for(t)["v3_inputs"]["weather"]
    assert w["used"] is False and w["status"].startswith("refused") and w["source"] == "none"
    assert f.p_yes == pytest.approx(fc.row_extra_for(t)["p_yes_v3_neutral"], abs=1e-12)


def test_realised_weather_never_reaches_the_simulation():
    fc = _fc(prov=_Prov(WeatherContext("realised", "outdoors", 20.0, 30.0, 2.0, None)))
    t = f"KXNFLTOTAL-{EV}-46"
    _ask(fc, t)
    assert fc.row_extra_for(t)["v3_inputs"]["weather"]["used"] is False


def test_matchup_crosses_are_the_per_play_book_units_and_staleness_is_stamped():
    fc = _fc(prov=_Prov(cross_h=(0.08, 0.02, -0.01), cross_a=(-0.03, 0.0, 0.02), last_week=3))
    t = f"KXNFLTOTAL-{EV}-46"
    f = _ask(fc, t)
    m = fc.row_extra_for(t)["v3_inputs"]["matchup"]
    assert m["home_off"] == {"xp": 0.08, "xr": 0.02, "xk": -0.01} and m["away_off"] == {"xp": -0.03, "xr": 0.0, "xk": 0.02}
    assert m["game_week"] == 14 and m["last_week_in_book"] == 3 and m["weeks_missing"] == 10
    assert m["data_through_utc"] == "2026-11-10T06:00:00Z"
    assert f.p_yes != pytest.approx(fc.row_extra_for(t)["p_yes_v3_neutral"], abs=1e-9)          # the matchup term does move the draws


def test_inputs_are_stamped_for_audit_and_the_feature_hash_covers_them():
    fc = _fc()
    t = f"KXNFLSPREAD-{EV}-DAL3"
    f = _ask(fc, t)
    i = fc.row_extra_for(t)["v3_inputs"]
    assert i["sim"]["n_draws"] == N and i["sim"]["seed"] == v3.SEED and i["library"] == {"before_season": 2026, "n_games": 1080, "snapshot_sha256": "injected"}
    assert i["params_sha256"] == v3.params_sha256() == f.model_sha256 and {"wind", "cold", "precip"} <= set(i["kappa"])
    assert f.feature_row_sha256 == v3._sha(i)
    # one game is simulated once however many rungs ask
    fc2 = _fc()
    for n in (44, 45, 46, 47):
        _ask(fc2, f"KXNFLTOTAL-{EV}-{n}")
    assert len(fc2._games) == 1


def test_skip_reasons_are_counted_never_guessed():
    s = _slate()
    s["KXNFLTOTAL"] = []                                          # no total ladder: no main total
    fc = _fc(slate=s)
    assert _ask(fc, f"KXNFLGAME-{EV}-DAL") is None and fc.skips["total_no_straddle"] == 1
    fc = _fc(slate={"KXNFLSPREAD": [], "KXNFLTOTAL": []})
    assert _ask(fc, f"KXNFLGAME-{EV}-DAL") is None and fc.skips["no_ladder"] == 1
    fc = _fc(prov=_Prov())
    assert fc.forecast("KXNFLGAME-26DEC07KCBUF-KC", NOW) is None and fc.skips["no_ladder"] == 1
    assert fc.forecast("garbage", NOW) is None and fc.skips["unparsed_ticker"] == 1
    fc = _fc(budget_s=-1.0)
    assert _ask(fc, f"KXNFLGAME-{EV}-DAL") is None and fc.skips["time_budget"] == 1


def test_a_game_missing_from_the_snapshot_is_a_counted_skip():
    class P(_Prov):
        def game(self, row):
            raise ValueError("nfl_game_not_in_schedule")
    fc = _fc(prov=P())
    assert _ask(fc, f"KXNFLGAME-{EV}-DAL") is None and fc.skips["game_not_in_snapshot"] == 1


# ---------------------------------------------------------------- the T1 stage and the run_pregame_shadow wiring
class _Supply:
    def for_row(self, row):
        return {}, "stub"


@pytest.fixture
def quiet_router(monkeypatch):
    """The router keeps process-global state and the supply reaches for the network: stub both so ledger bytes are a pure function of inputs."""
    from prediction_market_bot.pregame_shadow import runner
    monkeypatch.setattr(runner, "router_fields", lambda *a, **k: {})
    monkeypatch.setattr(runner, "default_supply", lambda: _Supply())


CELLS = [("NFL_MONEYLINE", "KXNFLGAME"), ("NFL_SPREAD", "KXNFLSPREAD"), ("NFL_GAME_TOTAL", "KXNFLTOTAL"), ("NFL_TEAM_TOTAL", "KXNFLTEAMTOTAL")]


def _kick(ev):
    return (KICK, "test") if "NYGDAL" in ev else None


def test_stage_writes_every_family_to_its_own_dir_with_an_attempts_line(tmp_path, quiet_router):
    slate = _slate()
    calls = []
    prov = _Prov(WeatherContext("forecast", "outdoors", 40.0, 14.0, 0.0, 30.0))
    rec = v3.run_stage(list_markets=lambda s: (calls.append(s) or True, slate[s]), cells=CELLS, kickoff_for=_kick, library=(_sched(), "lib-sha"),
                       providers=prov, ledger_dir=tmp_path / "v3", run_id="R1", code_sha="abc", now_fn=lambda: NOW, n_draws=N)
    assert sorted(calls) == sorted(s for _, s in CELLS)                                       # one fresh list read per series
    assert rec["written"] == {"NFL_MONEYLINE:T1": 2, "NFL_SPREAD:T1": 16, "NFL_GAME_TOTAL:T1": 16, "NFL_TEAM_TOTAL:T1": 3}
    assert rec["games_priced"] == 1 and rec["games_in_window"] == 1 and rec["weather_warmed"] == 1 and rec["error"] is None
    files = sorted(p.name for p in (tmp_path / "v3").glob("*.jsonl"))
    assert files == ["NFLV3_NFL_GAME_TOTAL_T1.jsonl", "NFLV3_NFL_MONEYLINE_T1.jsonl", "NFLV3_NFL_SPREAD_T1.jsonl",
                     "NFLV3_NFL_TEAM_TOTAL_T1.jsonl", "_attempts.jsonl"]
    row = json.loads((tmp_path / "v3" / "NFLV3_NFL_GAME_TOTAL_T1.jsonl").read_text().splitlines()[0])
    assert row["sport"] == "NFLV3" and row["band"] == "T1" and row["model_id"].startswith("nfl_board_v3@")
    assert {"p_yes", "p_yes_v3_neutral", "p_yes_board_v2", "v3_inputs", "e_net_yes_k007"} <= set(row)
    assert json.loads((tmp_path / "v3" / "_attempts.jsonl").read_text())["peak_rss_mb"] > 0


def test_no_input_post_dates_its_row(tmp_path, quiet_router):
    """Weather is captured (warmed) BEFORE the row timestamp is taken; the row's ts is the second clock read."""
    clock = iter([NOW, NOW + timedelta(seconds=40), NOW + timedelta(seconds=90)])
    slate, prov = _slate(), _Prov(WeatherContext("forecast", "outdoors", 40.0, 14.0, 0.0, 30.0))
    v3.run_stage(list_markets=lambda s: (True, slate[s]), cells=CELLS, kickoff_for=_kick, library=(_sched(), "lib-sha"), providers=prov,
                 ledger_dir=tmp_path, run_id="R1", code_sha="abc", now_fn=lambda: next(clock), n_draws=N)
    row = json.loads((tmp_path / "NFLV3_NFL_GAME_TOTAL_T1.jsonl").read_text().splitlines()[0])
    assert row["ts_utc"] == (NOW + timedelta(seconds=40)).isoformat()
    assert prov.weather_calls >= 2                                                              # warm pass, then the pricing pass


def test_a_game_outside_t1_is_not_written(tmp_path, quiet_router):
    slate = _slate()
    v3.run_stage(list_markets=lambda s: (True, slate[s]), cells=CELLS, kickoff_for=lambda ev: (NOW + timedelta(hours=5), "t"),
                 library=(_sched(), "lib-sha"), providers=_Prov(), ledger_dir=tmp_path, run_id="R1", code_sha="abc", now_fn=lambda: NOW, n_draws=N)
    assert not list(tmp_path.glob("NFLV3_*.jsonl"))


def test_the_frozen_library_snapshot_matches_its_meta_and_builds_a_usable_library():
    """The T1 cron's schedule cache has no closing lines (found on the real slate run): the comparator reads this committed file."""
    frame, sha = v3.load_library_frame()
    meta = json.loads((v3.LIBRARY_CSV.with_name("nfl_board_library_meta.json")).read_text())
    assert sha == meta["csv_sha256"] and len(frame) == meta["rows"] and meta["game_type"] == "REG"
    assert frame.season.min() == 2011 and frame.season.max() == 2025
    assert frame[["home_score", "away_score", "spread_line", "total_line"]].notna().all().all()
    lib = v3.build_library(frame, before_season=2026)
    assert len(lib) == len(frame) and 20 < float(np.mean(lib.t)) < 60
    assert abs(float(np.mean(lib.m - lib.line))) < 1.0                       # home-favoured-positive line: the margin tracks it
    assert len(v3.build_library(frame, before_season=2020)) == int((frame.season < 2020).sum())     # PIT: later seasons never enter


def test_the_library_snapshot_is_tracked_by_git_not_swallowed_by_the_csv_ignore_rule():
    """*.csv is in .gitignore; the snapshot must be force-added or the box has no library and the stage fails there (found 12-04)."""
    import subprocess
    out = subprocess.run(["git", "ls-files", "--error-unmatch", str(v3.LIBRARY_CSV), str(v3.LIBRARY_CSV.with_name("nfl_board_library_meta.json"))],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr


def test_stage_defaults_to_the_snapshot_and_every_row_stamps_its_sha(tmp_path, quiet_router):
    slate = _slate()
    v3.run_stage(list_markets=lambda s: (True, slate[s]), cells=CELLS, kickoff_for=_kick, providers=_Prov(), ledger_dir=tmp_path,
                 run_id="R1", code_sha="abc", now_fn=lambda: NOW, n_draws=N)
    row = json.loads((tmp_path / "NFLV3_NFL_GAME_TOTAL_T1.jsonl").read_text().splitlines()[0])
    assert row["v3_inputs"]["library"]["snapshot_sha256"] == v3.load_library_frame()[1]
    assert row["v3_inputs"]["library"]["n_games"] == 3919


def _digest(d: Path) -> dict:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(d).glob("*.jsonl"))}


class _Adapter:
    def __init__(self, slate):
        self.slate, self.reads = slate, []

    def list_series_markets_raw(self, series):
        self.reads.append(series)
        return True, [dict(m, _quote_server_date="Sun, 06 Dec 2026 17:05:00 GMT") for m in self.slate[series]]


class _Idx:
    def __init__(self, sched):
        pass

    kickoff_for_event = staticmethod(_kick)


class _Frozen:
    """Stands in for NFLForecaster: a fixed p per ticker, so the frozen rows are a pure function of the listing."""
    sport = "NFL"

    def __init__(self, *a):
        pass

    def forecast(self, ticker, as_of):
        from prediction_market_bot.pregame_shadow.nfl_forecaster import parse_market_ticker
        p = parse_market_ticker(ticker)
        return PregameForecast("NFL", p["market_type"], p["event_ticker"], ticker, 0.55, as_of, "frozen_stub", "0" * 64, "1" * 64)


@pytest.fixture
def rig(tmp_path, monkeypatch, quiet_router):
    import run_pregame_shadow as rps
    from prediction_market_bot.nfl_engine import providers as prv
    sched = _sched()
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "schedule_extended.parquet").write_bytes(b"x")
    (cache / "team_stats.parquet").write_bytes(b"x")
    monkeypatch.setattr(rps, "CACHE", cache)
    monkeypatch.setattr(rps.pd, "read_parquet", lambda p, *a, **k: sched)
    monkeypatch.setattr(rps.NFLPregameModel, "load", classmethod(lambda cls, p: object()))
    monkeypatch.setattr(rps, "NFLScheduleIndex", _Idx)
    monkeypatch.setattr(rps, "NFLForecaster", _Frozen)
    monkeypatch.setattr(rps, "NFLPregameFeatureBuilder", lambda *a: None)
    monkeypatch.setattr(rps, "make_on_row", lambda ad: None)
    monkeypatch.setattr(rps, "code_sha", lambda: "sha")
    ad = _Adapter(_slate())
    monkeypatch.setattr(rps, "make_adapter", lambda: ad)
    monkeypatch.setattr(prv, "default_nfl_providers", lambda: _Prov(WeatherContext("forecast", "outdoors", 40.0, 14.0, 0.0, 30.0)))
    from prediction_market_bot.nfl_engine import matchup_book_v3 as mbv3   # W142.3: the stage now takes v3_providers()
    monkeypatch.setattr(mbv3, "v3_providers", lambda: _Prov(WeatherContext("forecast", "outdoors", 40.0, 14.0, 0.0, 30.0)))
    monkeypatch.setattr(v3, "N_DRAWS", N)
    monkeypatch.setattr(v3, "run_stage", _small(v3.run_stage))
    return rps, ad, tmp_path


def _small(real):
    def run(**kw):
        kw["n_draws"] = N
        kw["now_fn"] = lambda: NOW
        return real(**kw)
    return run


def _run(rps, tmp_path, name, bands, monkeypatch, flag):
    d = tmp_path / name / "PREGAME_SHADOW"
    d.parent.mkdir()
    if flag is None:
        monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    else:
        monkeypatch.setenv("PM_NFL_ENGINE_V3", flag)
    argv = ["--now", NOW.isoformat(), "--ledger-dir", str(d)] + (["--bands", bands] if bands else [])
    assert rps.main(argv) == 0
    return d


def test_flag_off_leaves_the_frozen_rows_byte_identical_and_creates_nothing(rig, monkeypatch):
    rps, ad, tmp = rig
    called = []
    monkeypatch.setattr(rps, "_run_v3_stage", lambda *a, **k: called.append(1))
    base = _run(rps, tmp, "base", "T1", monkeypatch, None)
    off = _run(rps, tmp, "off", "T1", monkeypatch, "off")
    assert not called and not (tmp / "off" / "PREGAME_SHADOW_NFLV3").exists() and not (tmp / "base" / "PREGAME_SHADOW_NFLV3").exists()
    assert _digest(base) == _digest(off) and len(_digest(base)) == 4


def test_flag_on_t1_writes_the_challenger_and_the_frozen_rows_do_not_move(rig, monkeypatch):
    rps, ad, tmp = rig
    off = _run(rps, tmp, "off", "T1", monkeypatch, "off")
    on = _run(rps, tmp, "on", "T1", monkeypatch, "on")
    assert _digest(off) == _digest(on)                                                   # frozen rows: identical bytes, flag on or off
    v3dir = tmp / "on" / "PREGAME_SHADOW_NFLV3"
    assert len(list(v3dir.glob("NFLV3_*.jsonl"))) == 4 and (v3dir / "_attempts.jsonl").exists()


@pytest.mark.parametrize("bands", ["", "T2", "T3", "T1,T2"])
def test_flag_on_but_not_a_t1_only_run_never_runs_the_challenger(rig, monkeypatch, bands):
    rps, ad, tmp = rig
    called = []
    monkeypatch.setattr(rps, "_run_v3_stage", lambda *a, **k: called.append(1))
    _run(rps, tmp, "x", bands, monkeypatch, "on")
    assert not called


def test_a_failing_challenger_never_touches_the_frozen_run(rig, monkeypatch):
    rps, ad, tmp = rig
    off = _run(rps, tmp, "off", "T1", monkeypatch, "off")

    def boom(**kw):
        raise RuntimeError("simulated failure")
    monkeypatch.setattr(v3, "run_stage", boom)
    on = _run(rps, tmp, "on", "T1", monkeypatch, "on")
    assert _digest(off) == _digest(on)
    att = [json.loads(x) for x in (tmp / "on" / "PREGAME_SHADOW_NFLV3" / "_attempts.jsonl").read_text().splitlines()]
    assert len(att) == 1 and "simulated failure" in att[0]["error"] and att[0]["ts_utc"] and att[0]["flag"] == "on"
    assert not list((tmp / "on" / "PREGAME_SHADOW_NFLV3").glob("NFLV3_*.jsonl"))


def test_dry_run_never_writes_the_real_v3_dir(rig, monkeypatch):
    rps, ad, tmp = rig
    d = tmp / "dry" / "PREGAME_SHADOW"
    d.parent.mkdir()
    monkeypatch.setenv("PM_NFL_ENGINE_V3", "on")
    assert rps.main(["--now", NOW.isoformat(), "--ledger-dir", str(d), "--bands", "T1", "--dry-run"]) == 0
    assert not (tmp / "dry" / "PREGAME_SHADOW_NFLV3").exists()


def test_challenger_reads_after_the_frozen_run_and_orders_nothing(rig, monkeypatch):
    rps, ad, tmp = rig
    _run(rps, tmp, "on", "T1", monkeypatch, "on")
    assert ad.reads[:4] == [s for _, s in CELLS] and len(ad.reads) == 8                       # frozen lists, then the stage's own fresh lists
    src = (ROOT / "src/prediction_market_bot/pregame_shadow/nfl_v3_challenger.py").read_text()
    assert "on_row" not in src and "submit_order" not in src and "kelly" not in src


# ---------------------------------------------------------------- the switch and the silent-arm probe
def test_the_switch_ships_off():
    cfg = dict(ln.split("=", 1) for ln in (ROOT / "deploy" / "demo_fill.env").read_text().splitlines() if ln.strip() and not ln.startswith("#"))
    assert cfg["PM_NFL_ENGINE_V3"] == "on"                                              # SW-10 12-04: operator switched it on (D9)
    assert not b3.nfl_engine_v3_on()                                                    # the module default with the key absent is off


def _repo(tmp_path, flag=None, since_h=None):
    (tmp_path / "deploy").mkdir(parents=True, exist_ok=True)
    (tmp_path / "deploy" / "demo_fill.env").write_text(f"X=1\n{'PM_NFL_ENGINE_V3=' + flag + chr(10) if flag else ''}")
    return tmp_path


def test_probe_flag_reader_follows_the_file_the_cron_sources(tmp_path, monkeypatch):
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    assert sa.nfl_v3_flag_on(_repo(tmp_path)) is False
    assert sa.nfl_v3_flag_on(_repo(tmp_path, "off")) is False
    assert sa.nfl_v3_flag_on(_repo(tmp_path, "on")) is True
    (tmp_path / "deploy" / "demo_fill.env").write_text("PM_NFL_ENGINE_V3=on\nPM_NFL_ENGINE_V3=off\n")
    assert sa.nfl_v3_flag_on(tmp_path) is False                                         # last assignment wins, as xargs exports it


def test_probe_spec_is_t1_only_and_covered():
    s = sa.SPECS["nfl_v3_challenger"]
    assert s.t1_window_h == (12.0, 48.0) and s.window_h == 12
    assert "nfl_v3_challenger" in sa.WRITER_COVERAGE["run_pregame_shadow.py"][1]


def _v3_in(tmp_path, now):
    return {i.spec.key: i for i in sa.load_inputs(tmp_path, now=now)}["nfl_v3_challenger"]


def test_probe_is_idle_while_the_switch_is_off(tmp_path, monkeypatch):
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    monkeypatch.setattr(sa, "_nfl_starts", lambda repo: [NOW - timedelta(hours=2)])
    inp = _v3_in(_repo(tmp_path, "off"), NOW)
    assert inp.game_starts == [] and sa.evaluate_arm(inp, NOW)["status"] == "idle"


def test_probe_goes_silent_when_on_and_a_game_started_with_no_rows(tmp_path, monkeypatch):
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    start = NOW - timedelta(hours=2)
    monkeypatch.setattr(sa, "_nfl_starts", lambda repo: [start])
    repo = _repo(tmp_path, "on")
    d = repo / "exp_output" / "PREGAME_SHADOW_NFLV3"
    d.mkdir(parents=True)
    # the stage has been failing for days: attempts lines exist, no cell rows; _attempts.jsonl must not count as a row
    (d / "_attempts.jsonl").write_text(json.dumps({"ts_utc": (NOW - timedelta(days=3)).isoformat(), "error": "boom"}) + "\n")
    inp = _v3_in(repo, NOW)
    assert inp.last_row_ts is None
    assert sa.evaluate_arm(inp, NOW)["status"] == "silent"


def test_probe_is_ok_when_a_row_landed_in_the_games_own_t1_window(tmp_path, monkeypatch):
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    start = NOW - timedelta(hours=2)
    monkeypatch.setattr(sa, "_nfl_starts", lambda repo: [start])
    repo = _repo(tmp_path, "on")
    d = repo / "exp_output" / "PREGAME_SHADOW_NFLV3"
    d.mkdir(parents=True)
    (d / "_attempts.jsonl").write_text(json.dumps({"ts_utc": (NOW - timedelta(days=3)).isoformat()}) + "\n")
    (d / "NFLV3_NFL_MONEYLINE_T1.jsonl").write_text(json.dumps({"ts_utc": (start - timedelta(hours=20)).isoformat()}) + "\n")
    assert sa.evaluate_arm(_v3_in(repo, NOW), NOW)["status"] == "ok"


def test_probe_excuses_games_the_challenger_could_not_have_served_yet(tmp_path, monkeypatch):
    """Flipped on 5h ago: a game that started 2h ago had its whole T1 window before the flip. That is not a silent arm."""
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    monkeypatch.setattr(sa, "_nfl_starts", lambda repo: [NOW - timedelta(hours=2)])
    repo = _repo(tmp_path, "on")
    d = repo / "exp_output" / "PREGAME_SHADOW_NFLV3"
    d.mkdir(parents=True)
    (d / "_attempts.jsonl").write_text(json.dumps({"ts_utc": (NOW - timedelta(hours=5)).isoformat()}) + "\n")
    inp = _v3_in(repo, NOW)
    assert inp.game_starts == [] and sa.evaluate_arm(inp, NOW)["status"] == "idle"
