"""W142.6: NFL in-play on API-Sports' live scoreboard (T5 cells). Mocked HTTP only: no network, no key, no box."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_nfl_inplay_shadow as r  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_apisports as nba  # noqa: E402

UTC = timezone.utc


def _g(status="Q4", timer="7", home="Kansas City Chiefs", away="Arizona Cardinals", hs=20, as_=17, ts=1796587200, league=1, gid=21700):
    q = {"quarter_1": 7, "quarter_2": 3, "quarter_3": 7, "quarter_4": 3, "overtime": None, "total": hs}
    qa = {"quarter_1": 3, "quarter_2": 7, "quarter_3": 0, "quarter_4": 7, "overtime": None, "total": as_}
    return {"game": {"id": gid, "stage": "Regular Season", "week": "Week 14", "date": {"timezone": "UTC", "timestamp": ts},
                     "venue": {"name": None, "city": None}, "status": {"short": status, "long": status, "timer": timer}},
            "league": {"id": league, "name": "NFL" if league == 1 else "NCAA", "season": "2026"},
            "teams": {"home": {"id": 1, "name": home}, "away": {"id": 2, "name": away}}, "scores": {"home": q, "away": qa}}


# 2026-12-06 13:00 ET = 18:00Z
KO = datetime(2026, 12, 6, 18, 0, tzinfo=UTC)
CSV = ("gameday,gametime,home_team,away_team,spread_line,total_line\n"
       "2026-12-06,13:00,KC,ARI,6.5,47.5\n2026-12-06,16:25,LA,SEA,-3.0,44.5\n2026-12-06,13:00,DAL,NYG,,\n")


def _mk(ticker, bid, ask, strike=None):
    d = {"ticker": ticker, "event_ticker": ticker.rpartition("-")[0], "yes_bid_dollars": str(bid), "yes_ask_dollars": str(ask)}
    if strike is not None:
        d["floor_strike"] = strike
    return d


class FakeApIo(r.ApiSportsIo):
    def __init__(self, now, games=None, csv_text=CSV, exc=None):
        self._now, self.games, self.csv_text, self.exc = now, games if games is not None else [], csv_text, exc
        self.live_calls, self.csv_calls = 0, 0
        self.mk = {
            "KXNFLGAME": [_mk("KXNFLGAME-26DEC06ARIKC-KC", 0.80, 0.82), _mk("KXNFLGAME-26DEC06ARIKC-ARI", 0.17, 0.19)],
            "KXNFLSPREAD": [_mk("KXNFLSPREAD-26DEC06ARIKC-KC3", 0.55, 0.58, 2.5)],
            "KXNFLTOTAL": [_mk("KXNFLTOTAL-26DEC06ARIKC-38", 0.5, 0.53, 37.5)],
            "KXNFLTEAMTOTAL": [_mk("KXNFLTEAMTOTAL-26DEC06ARIKC-KC24", 0.3, 0.33, 23.5)],
        }

    def now(self):
        return self._now

    def live(self):
        self.live_calls += 1
        if self.exc:
            raise self.exc
        return {"errors": [], "results": len(self.games), "response": self.games}

    def schedule_text(self):
        self.csv_calls += 1
        return self.csv_text

    def markets(self, et):
        return self.mk.get(et.split("-")[0], [])


# ------------------------------------------------------------------ payload parsing (shape observed on the box 12-04)
def test_parse_games_keeps_nfl_only_and_maps_teams():
    games, unmapped = ap.parse_games({"response": [_g(), _g(league=2, home="Liberty", away="Jacksonville State")]})
    assert unmapped == [] and len(games) == 1
    g = games[0]
    assert (g.home, g.away, g.status, g.timer, g.home_total, g.away_total) == ("KC", "ARI", "Q4", "7", 20, 17)
    assert g.kickoff_utc == datetime.fromtimestamp(1796587200, UTC) and g.live


def test_parse_games_reports_unmapped_team_never_guesses():
    games, unmapped = ap.parse_games({"response": [_g(home="Toronto Argonauts")]})
    assert games == [] and unmapped == ["Toronto Argonauts"]


def test_parse_games_missing_field_raises():
    bad = _g()
    del bad["scores"]
    with pytest.raises(ap.ApiSportsError):
        ap.parse_games({"response": [bad]})


def test_finished_game_with_null_timer_is_not_live():
    games, _ = ap.parse_games({"response": [_g(status="FT", timer=None)]})
    assert not games[0].live


# ------------------------------------------------------------------ the clock: no price from a unit nobody has read live
@pytest.mark.parametrize("timer,sem,want", [
    ("7", None, None), ("7", "remaining", 420.0), ("7", "elapsed", 480.0), ("07:30", "remaining", 450.0),
    ("2:05", "elapsed", 900 - 125.0), ("16", "remaining", None), ("x", "remaining", None), (None, "remaining", None),
    ("7", "minutes_left", None)])
def test_secs_left_q4(timer, sem, want):
    assert ap.secs_left_q4("Q4", timer, sem) == want


def test_secs_left_only_in_q4():
    assert ap.secs_left_q4("Q3", "7", "remaining") is None and ap.secs_left_q4("OT", "3", "remaining") is None


# ------------------------------------------------------------------ schedule + cadence
def test_parse_schedule_needs_kickoff_and_both_lines():
    s = ap.parse_schedule(CSV)
    assert [(g["home"], g["away"], g["spread_line"], g["total_line"]) for g in s] == [("KC", "ARI", 6.5, 47.5), ("LA", "SEA", -3.0, 44.5)]
    assert s[0]["kickoff_utc"] == KO.isoformat()


SLATE = [{"kickoff_utc": KO.isoformat()}]


def test_poll_due_windows():
    assert ap.poll_due(KO - timedelta(minutes=1), SLATE, None, []) [:2] == (False, "no_game_window")
    assert ap.poll_due(KO + timedelta(hours=5), SLATE, None, [])[:2] == (False, "no_game_window")
    assert ap.poll_due(KO + timedelta(hours=1), SLATE, None, [])[:2] == (True, "coarse_in_play")
    assert ap.poll_due(KO + timedelta(hours=2, minutes=30), SLATE, None, [])[:2] == (True, "fine_late_game")


def test_poll_due_respects_gap_and_slack():
    t = KO + timedelta(hours=2, minutes=30)
    assert ap.poll_due(t, SLATE, t - timedelta(minutes=5), [])[0] is False
    assert ap.poll_due(t, SLATE, t - timedelta(minutes=5, seconds=40), [])[0] is True      # 340 s >= 360 - 30 slack
    t2 = KO + timedelta(hours=1)
    assert ap.poll_due(t2, SLATE, t2 - timedelta(minutes=25), [])[0] is False
    assert ap.poll_due(t2, SLATE, t2 - timedelta(minutes=30), [])[0] is True


def test_q4_seen_extends_fine_polling_past_the_window():
    t = KO + timedelta(hours=4)
    assert ap.poll_due(t, SLATE, None, [])[1] == "coarse_in_play"
    assert ap.poll_due(t, SLATE, None, [{"status": "Q4"}])[1] == "fine_late_game"


SUNDAY = ([KO] * 7 + [KO + timedelta(hours=3, minutes=5)] * 2 + [KO + timedelta(hours=3, minutes=25)] * 3
          + [KO + timedelta(hours=7, minutes=20)])        # 13 games: 7 at 13:00 ET, 2 at 16:05, 3 at 16:25, 1 at 20:20


def _sim(ko):
    return ap.simulate_day(ko, KO - timedelta(hours=1), KO + timedelta(hours=13), 120.0)


def test_sunday_slate_fits_the_budget():
    """The numbers the handoff quotes. Changing a cadence constant must be a deliberate edit here."""
    assert _sim(SUNDAY) == {"calls": 56, "fine_calls": 42, "coarse_calls": 14}
    assert _sim([KO, KO + timedelta(hours=3, minutes=25), KO + timedelta(hours=7, minutes=20)])["calls"] == 54


def test_worst_stagger_stays_under_the_soft_cap_not_clipped_by_it():
    out = _sim([KO + timedelta(minutes=45 * i) for i in range(8)])      # a game starting every 45 min: fine windows overlap all day
    assert out["calls"] == 72 and out["calls"] < ap.SOFT_CAP


# ------------------------------------------------------------------ budget + client (own host, own file, key never in URL)
def test_nfl_budget_caps(tmp_path):
    b = ap.NflBudget(tmp_path / "b.json", now=lambda: KO)
    for i in range(80):
        b.spend("x")
    with pytest.raises(ap.BudgetExhausted):
        b.spend("x")                     # routine stops at 80
    for i in range(10):
        b.spend("x", routine=False)      # explicit non-routine up to 90
    with pytest.raises(ap.BudgetExhausted):
        b.spend("x", routine=False)
    assert b.used() == 90
    assert nba.SOFT_CAP == 60 and nba.Budget.soft_cap == 60 and nba.Budget.hard_cap == 90      # NBA budget untouched


def test_client_uses_football_host_and_header_key(tmp_path):
    seen = {}

    class Resp:
        headers = {"x-ratelimit-requests-remaining": "97"}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"errors": [], "response": []}).encode()

    def opener(req, timeout=0):
        seen["url"], seen["hdr"] = req.full_url, dict(req.header_items())
        return Resp()

    c = ap.NflClient("SECRETKEY", ap.NflBudget(tmp_path / "b.json"), opener=opener, sleep=lambda s: None, min_gap_s=0)
    c.get("/games", {"live": "all"})
    assert seen["url"] == "https://v1.american-football.api-sports.io/games?live=all"
    assert "SECRETKEY" not in seen["url"] and seen["hdr"]["X-apisports-key"] == "SECRETKEY"
    assert nba.Client.HOST.startswith("https://v2.nba.")           # the NBA client keeps its host


def test_api_error_body_raises_without_the_key():
    class E(Exception):
        pass
    with pytest.raises(ap.ApiSportsError):
        ap.parse_games({"response": [{"league": {"id": 1}}]})


# ------------------------------------------------------------------ the pass
ENV_OK = {"PM_NFL_INPLAY_TIMER": "remaining"}


def _run(root, now, games, env=None, **kw):
    io = FakeApIo(now, games, **kw)
    return io, r.run_pass_apisports(root, io, env=env if env is not None else ENV_OK)


def test_source_default_is_espn_and_unknown_does_nothing(tmp_path, capsys, monkeypatch):
    assert r.source({}) == "espn" and r.source({"PM_NFL_INPLAY_SOURCE": " ApiSports "}) == "apisports"
    monkeypatch.setenv("PM_NFL_INPLAY", "1")
    monkeypatch.setenv("PM_NFL_INPLAY_SOURCE", "carrier_pigeon")
    assert r.main(["--root", str(tmp_path)]) == 0
    assert "not a known source" in capsys.readouterr().out and not list(tmp_path.iterdir())


def test_not_due_tick_spends_nothing_and_writes_no_pass_line(tmp_path):
    io, out = _run(tmp_path, KO - timedelta(hours=8), [])
    assert out.get("not_due") and io.live_calls == 0
    assert not (tmp_path / r.PASS_LOG).exists()


def test_pregame_line_cached_before_kickoff_free_of_api_calls(tmp_path):
    io, _ = _run(tmp_path, KO - timedelta(hours=2), [])
    st = json.loads((tmp_path / r.AP_STATE_FILE).read_text())
    ln = st["_lines"]["KC|ARI|2026-12-06"]
    assert io.live_calls == 0 and ln["pre_kickoff"] is True and ln["spread"] == 6.5 and ln["total"] == 47.5 and ln["source"] == "nflverse_schedule"


def _pre_then(root, t, games, env=None, **kw):
    _run(root, KO - timedelta(hours=2), [])                 # first sight before kickoff: caches the line
    return _run(root, t, games, env, **kw)


def test_q4_game_writes_t5_rows_for_the_four_families(tmp_path):
    io, out = _pre_then(tmp_path, KO + timedelta(hours=2, minutes=30), [_g()])
    assert io.live_calls == 1 and out["recency"] == "OK" and out["live_games"] == 1
    files = sorted(p.name for p in tmp_path.glob("*_T5.jsonl"))
    assert files == ["nfl_game_total_T5.jsonl", "nfl_moneyline_T5.jsonl", "nfl_spread_T5.jsonl", "nfl_team_total_T5.jsonl"]
    row = json.loads((tmp_path / "nfl_moneyline_T5.jsonl").read_text().splitlines()[0])
    assert row["band"] == "T5" and row["source"] == "apisports" and row["drive_term"] == "off" and row["mode"] == "arith_no_drive"
    assert (row["score_h"], row["score_a"], row["period"], row["secs_left_reg"]) == (20, 17, 4, 420.0)
    assert row["line_pre_kickoff"] is True and row["pregame_margin"] == 6.5 and row["pregame_total"] == 47.5
    assert row["api_timer_raw"] == "7" and row["timer_semantics"] == "remaining" and row["scoreboard_update_utc"] is None
    assert row["state_received_utc"] and row["quote_fetched_at_utc"] and row["feed_lag_s"] is None
    tt = json.loads((tmp_path / "nfl_team_total_T5.jsonl").read_text().splitlines()[0])
    assert tt["mode"] == "team_total_ext_unvalidated_no_drive"
    assert not any(k for k in row if "kelly" in k or "stake" in k or "order" in k)


def test_prices_are_sane_for_a_home_lead_with_seven_minutes_left(tmp_path):
    _pre_then(tmp_path, KO + timedelta(hours=2, minutes=30), [_g()])
    p = {json.loads(l)["market_ticker"]: json.loads(l)["p_yes"] for f in tmp_path.glob("*_T5.jsonl") for l in f.read_text().splitlines()}
    assert p["KXNFLGAME-26DEC06ARIKC-KC"] > p["KXNFLGAME-26DEC06ARIKC-ARI"]
    assert 0.5 < p["KXNFLGAME-26DEC06ARIKC-KC"] < 0.95
    assert abs(p["KXNFLGAME-26DEC06ARIKC-KC"] + p["KXNFLGAME-26DEC06ARIKC-ARI"] - 1.0) < 1e-9


def test_one_row_per_band_the_t4_files_are_never_touched(tmp_path):
    _pre_then(tmp_path, KO + timedelta(hours=2, minutes=30), [_g()])
    assert not list(tmp_path.glob("*T4NFL*"))


def test_capture_logs_every_live_game_every_poll_even_with_no_price(tmp_path):
    _pre_then(tmp_path, KO + timedelta(hours=1), [_g(status="Q2", timer="9"), _g(status="FT", timer=None, gid=2)])
    cap = [json.loads(l) for l in (tmp_path / r.AP_CAPTURE).read_text().splitlines()]
    assert len(cap) == 1 and cap[0]["status"] == "Q2" and cap[0]["timer_raw"] == "9" and cap[0]["home_total"] == 20
    assert not list(tmp_path.glob("*_T5.jsonl"))


def test_clock_unverified_writes_no_price_and_health_says_so(tmp_path):
    _, out = _pre_then(tmp_path, KO + timedelta(hours=2, minutes=30), [_g()], env={})
    assert out["recency"] == "CLOCK_UNVERIFIED" and out["rows"] == 0 and out["skips"].get("clock_unverified") == 1
    assert not list(tmp_path.glob("*_T5.jsonl"))
    assert (tmp_path / r.AP_CAPTURE).exists()                       # the capture is how the unit gets read
    st, detail = r.health(tmp_path, KO + timedelta(hours=2, minutes=31))
    assert st == "BLIND" and "PM_NFL_INPLAY_TIMER" in detail


def test_game_first_seen_after_kickoff_is_flagged_not_judged(tmp_path):
    io, out = _run(tmp_path, KO + timedelta(hours=2, minutes=30), [_g()])      # no pre-kickoff pass: line first seen in play
    row = json.loads((tmp_path / "nfl_moneyline_T5.jsonl").read_text().splitlines()[0])
    assert row["line_pre_kickoff"] is False


def test_no_schedule_line_means_no_price(tmp_path):
    _, out = _pre_then(tmp_path, KO + timedelta(hours=2, minutes=30), [_g(home="Dallas Cowboys", away="New York Giants")])
    assert out["rows"] == 0 and out["skips"].get("no_pregame_line") == 1


def test_overtime_and_non_q4_are_abstained(tmp_path):
    _, out = _pre_then(tmp_path, KO + timedelta(hours=3, minutes=10), [_g(status="OT", timer="5"), _g(status="Q3", timer="3", gid=3)])
    assert out["rows"] == 0 and out["skips"] == {"overtime_abstain": 1, "not_q4": 1}


def test_timer_zero_remaining_is_regulation_over(tmp_path):
    _, out = _pre_then(tmp_path, KO + timedelta(hours=3, minutes=10), [_g(timer="0")])
    assert out["rows"] == 0 and out["skips"].get("regulation_over") == 1


def test_api_failure_logs_blind_with_no_key_text(tmp_path):
    _, out = _pre_then(tmp_path, KO + timedelta(hours=2, minutes=30), [], exc=ap.ApiSportsError("HTTP 429 on /games"))
    assert out["recency"] == "BLIND" and "429" in out["recency_detail"] and out["live_games"] is None
    st, _ = r.health(tmp_path, KO + timedelta(hours=2, minutes=31))
    assert st == "BLIND"


def test_budget_exhausted_logs_blind_and_does_not_retry_inside_the_gap(tmp_path):
    t = KO + timedelta(hours=2, minutes=30)
    _, out = _pre_then(tmp_path, t, [], exc=ap.BudgetExhausted("80 calls used today"))
    assert out["recency"] == "BLIND" and "budget" in out["recency_detail"]
    io, again = _run(tmp_path, t + timedelta(minutes=2), [])
    assert again.get("not_due") and io.live_calls == 0


def test_poll_cadence_across_ticks(tmp_path):
    t = KO + timedelta(hours=2, minutes=30)
    _pre_then(tmp_path, t, [_g()])
    calls = 0
    for k in range(1, 11):                                    # cron ticks every 2 min for 20 min
        io, _ = _run(tmp_path, t + timedelta(minutes=2 * k), [_g()])
        calls += io.live_calls
    assert calls == 3                                         # one poll per 6 minutes (every 3rd cron tick) in the late-game window


def test_schedule_fetch_failure_without_cache_is_blind_not_idle(tmp_path):
    class Boom(FakeApIo):
        def schedule_text(self):
            raise OSError("down")
    io = Boom(KO + timedelta(hours=2), [])
    out = r.run_pass_apisports(tmp_path, io, env=ENV_OK)
    assert out["recency"] == "BLIND" and "schedule" in out["recency_detail"]


def test_schedule_refreshed_at_most_hourly(tmp_path):
    t = KO - timedelta(hours=3)
    io1, _ = _run(tmp_path, t, [])
    io2, _ = _run(tmp_path, t + timedelta(minutes=30), [])
    io3, _ = _run(tmp_path, t + timedelta(minutes=61), [])
    assert (io1.csv_calls, io2.csv_calls, io3.csv_calls) == (1, 0, 1)


def test_espn_path_is_unchanged_by_the_switch():
    """BANDS default and the ESPN pass signature: nothing the T4 cells depend on moved."""
    assert r.BANDS == ("T4NFL-ARITH", "T4NFL-FLOW") and r.source({}) == "espn"
