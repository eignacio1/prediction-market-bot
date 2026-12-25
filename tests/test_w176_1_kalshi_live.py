"""W176.1: the Kalshi live-state reader, on real pages saved 2026-12-23 (trimmed) plus small synthetic edge cases."""
import copy
import io
import json
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

import pytest

from prediction_market_bot.c1_signal_ingestion import kalshi_live as kl

FX = Path(__file__).parent / "fixtures" / "kalshi_live"


def page(name):
    return json.loads((FX / f"{name}.json").read_text())


def game(sport, payload, home_id="H", away_id="A"):
    return kl.Game(sport, payload["milestone_id"], "KXGAME-26DEC23AWYHOM", datetime(2026, 12, 23, tzinfo=timezone.utc),
                   home_id, away_id, "HOM", "AWY")


def state(name, sport, **details):
    payload = copy.deepcopy(page(name)["live_data"])
    payload["details"].update(details)
    return kl.parse_live(payload, game(sport, payload), 1000.0)


@pytest.mark.parametrize("name,sport", [("live_NFL", "NFL"), ("live_NBA", "NBA"), ("live_NHL", "NHL"),
                                        ("live_NBA_2025_ot", "NBA"), ("live_NFL_unnamed", "NFL")])
def test_every_saved_page_parses(name, sport):
    st = state(name, sport)
    assert st.home_score >= 0 and st.away_score >= 0 and st.period >= 1 and st.fetch_time == 1000.0
    assert set(st.as_dict()) >= {"status", "secs_left_reg", "possession", "provider", "provider_time", "wall_clock_source"}


def test_blind_is_typed_never_guessed():
    for kind, details in [("unknown_status", {"status": "???"}), ("unknown_provider", {"provider": "new_vendor"}),
                          ("no_score", {"home_points": None})]:
        with pytest.raises(kl.LiveError) as e:
            state("live_NBA", "NBA", **details)
        assert e.value.kind == kind
    with pytest.raises(kl.LiveError) as e:
        state("live_NBA", "NBA", provider="", status="live")           # outside the NFL a LIVE game must name its provider (NFL: 12-25, unnamed)
    assert e.value.kind == "unknown_provider"
    with pytest.raises(kl.LiveError):
        kl.parse_live(page("live_NFL")["live_data"], game("NBA", page("live_NFL")["live_data"]), 0.0)


def test_nfl_live_possession_and_yard_line():
    sit = {"possession_team_id": "H", "side_team_id": "H", "yardline": 30, "down": 2, "yfd": 7}
    st = state("live_NFL", "NFL", status="inprogress", quarter=2, clock="5:00", situation=sit)
    assert (st.possession, st.down, st.distance, st.yards_to_endzone, st.secs_left_reg) == ("home", 2, 7, 70, 2100)
    st = state("live_NFL", "NFL", status="inprogress", quarter=4, clock="0:30", situation={**sit, "side_team_id": "A"})
    assert st.yards_to_endzone == 30
    assert state("live_NFL", "NFL", status="inprogress", quarter=2, clock="0:00", situation=sit).status == "break"


def test_stale_is_not_blind():
    st = state("live_NBA", "NBA", status="inprogress", period=2, period_remaining_time="4:00", last_event_created_ts=900)
    assert kl.stale_reason(st, 1010.0) is None
    assert kl.stale_reason(st, 1000.0 + kl.STALE_FETCH_S + 1) == "fetch_old"
    assert kl.stale_reason(st, 1089.0) is None
    old = state("live_NBA", "NBA", status="inprogress", period=2, period_remaining_time="4:00", last_event_created_ts=500)
    assert kl.stale_reason(old, 1010.0) == "newest_play_old"


@pytest.mark.parametrize("name,sport", [("stats_NFL", "NFL"), ("stats_NBA", "NBA"), ("stats_NHL", "NHL"),
                                        ("stats_NBA_2025_ot", "NBA")])
def test_plays_come_out_in_game_order(name, sport):
    plays = kl.parse_plays(page(name), sport)
    assert plays
    for a, b in zip(plays, plays[1:]):
        assert b.period > a.period or (b.period == a.period and b.clock_s <= a.clock_s + 30)


def test_overtime_numbered_from_one_does_not_collide_with_the_first_quarter():
    assert max(p.period for p in kl.parse_plays(page("stats_NBA_2025_ot"), "NBA")) == 6


def test_blank_row_is_counted_and_any_other_clockless_row_fails():
    skipped = []
    kl.parse_plays(page("stats_NFL_unnamed"), "NFL", skipped)
    assert len(skipped) == 1
    bad = {"pbp": {"periods": [{"period_number": 1, "events": [{"type": "basketball_play", "clock": "", "description": "Foul"}]}]}}
    with pytest.raises(kl.LiveError):
        kl.parse_plays(bad, "NBA")


def test_clock_usable_needs_two_to_five_hours_and_never_backwards():
    def plays(*stamps):
        return [kl.Play(1, 0, 0, 0, "", s, "x", "", "", 0, 0, "", i) for i, s in enumerate(stamps)]
    assert kl.clock_usable(plays(0.0, 2500.0, 5000.0, 7500.0))
    assert not kl.clock_usable(plays(0.0, 1000.0, 2600.0))                 # under two hours
    assert not kl.clock_usable(plays(0.0, 9000.0, 8999.0))                 # backwards
    assert not kl.clock_usable(plays(0.0, 9000.0, None, None))             # too few stamped
    assert not kl.clock_usable(plays(0.0, 1500.0, 3000.0, 13000.0))         # one jump of hours


def test_pregame_line_from_the_ladder():
    def m(ticker, strike, mid):
        return {"ticker": ticker, "floor_strike": strike, "yes_bid_dollars": f"{mid - 0.01:.2f}", "yes_ask_dollars": f"{mid + 0.01:.2f}"}
    spread = [m("S-E-HOM3", 2.5, 0.60), m("S-E-HOM7", 6.5, 0.40), m("S-E-AWY3", 2.5, 0.20)]
    assert kl.implied_margin(spread, "HOM", "AWY") == pytest.approx(4.5)
    assert kl.implied_total([m("T-E-44", 43.5, 0.60), m("T-E-48", 47.5, 0.40)]) == pytest.approx(45.5)
    assert kl.implied_total([m("T-E-44", 43.5, 0.40)]) is None
    g = kl.with_codes(game("NFL", page("live_NFL")["live_data"]), ["KXGAME-26DEC23AWYHOM-AWY", "KXGAME-26DEC23AWYHOM-HOM"])
    assert (g.home, g.away) == ("HOM", "AWY")


def test_older_milestones_without_a_main_ticker_are_still_matched():
    m = {"id": "x", "start_date": "2026-03-01T00:00:00Z", "primary_event_tickers": ["KXNBAGAME-26MAR01PORATL"],
         "details": {"league": "NBA", "home_team_id": "H", "away_team_id": "A"}}
    assert [g.event_ticker for g in kl.parse_games({"milestones": [m]}, "NBA")] == ["KXNBAGAME-26MAR01PORATL"]


def client(replies):
    calls = []

    def opener(url, timeout):
        calls.append(url)
        r = replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return io.BytesIO(json.dumps(r).encode())
    return kl.KalshiLive(opener=opener, sleep=lambda s: None, monotonic=lambda: 0.0, wall=lambda: 1000.0), calls


def http(code):
    return urllib.error.HTTPError("u", code, "x", {}, None)


def test_one_retry_then_a_typed_failure():
    for code, kind, n in [(429, "rate_limited", 2), (503, "http", 2), (404, "http", 1)]:
        cli, calls = client([http(code), http(code)])
        with pytest.raises(kl.LiveError) as e:
            cli.get("/x")
        assert (e.value.kind, len(calls)) == (kind, n)


def test_every_game_in_a_batch_is_a_state_or_a_counted_reason():
    payload = page("live_NHL")["live_data"]
    g = game("NHL", payload)
    other = kl.Game("NHL", "missing", "KXGAME-X", g.start, "H", "A")
    cli, calls = client([{"live_datas": [payload]}])
    states, blind = cli.live([g, other])
    assert list(states) == [g.milestone_id] and blind == {"missing": "not_in_batch"} and len(calls) == 1
    cli, _ = client([OSError("down"), OSError("down")])
    assert cli.live([g, other])[1] == {g.milestone_id: "unreachable", "missing": "unreachable"}
