"""W148.5: the offline T5 dry run. Synthetic scoreboard from play-by-play, the real run_pass_apisports over it, the call-budget simulator."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import nfl_t5_dryrun as dr  # noqa: E402
import run_nfl_inplay_shadow as r  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap  # noqa: E402

UTC = timezone.utc
KO = datetime(2026, 11, 29, 18, 0, tzinfo=UTC)          # 13:00 ET
PLAYS = [{"elapsed": float(e), "qtr": q, "qsr": float(s), "hs": hs, "as": a_s}
         for e, q, s, hs, a_s in [(0, 1, 900, 0, 0), (600, 1, 300, 7, 0), (1800, 2, 0, 7, 3), (2700, 3, 0, 14, 3), (2760, 4, 840, 14, 3),
                                  (3300, 4, 300, 14, 10), (3600, 4, 0, 17, 10)]]
CSV = ("season,gameday,gametime,home_team,away_team,spread_line,total_line\n"
       "2026,2026-11-29,13:00,KC,ARI,6.5,47.5\n2026,2026-11-29,13:00,LA,SEA,-3.0,44.5\n2026,2026-11-29,20:20,DAL,NYG,3.0,42.0\n")


def test_state_at_walks_status_through_the_game():
    s = 2.95
    assert dr.state_at(PLAYS, -1, s)["status"] == "NS"
    assert dr.state_at(PLAYS, 100, s)["status"] == "Q1"
    assert dr.state_at(PLAYS, dr.wall_of(1800, s) + 60, s)["status"] == "HT"             # the 13 minutes after the second quarter
    assert dr.state_at(PLAYS, dr.wall_of(2760, s) + 1, s) == {"status": "Q4", "qsr": 840.0, "hs": 14, "as_": 3}
    assert dr.state_at(PLAYS, dr.wall_of(3600, s) + 1, s)["status"] == "FT"


def test_timeline_drops_games_before_kickoff_and_after_the_final_play():
    g = [{"api_id": 1, "home_name": "Kansas City Chiefs", "away_name": "Arizona Cardinals", "kickoff": KO, "plays": PLAYS}]
    tl = dr.build_timeline(g, KO - timedelta(hours=1), KO + timedelta(hours=6), 2.95)
    n_live = [len(x["payload"]["response"]) for x in tl]
    assert n_live[0] == 0 and n_live[-1] == 0 and max(n_live) == 1
    q4 = [x["payload"]["response"][0]["game"]["status"] for x in tl if x["payload"]["response"] and x["payload"]["response"][0]["game"]["status"]["short"] == "Q4"]
    assert q4 and all(s["timer"] is not None for s in q4)                                 # synthetic timer: whole minutes remaining
    parsed, unmapped = ap.parse_games(tl[len(tl) // 2]["payload"])
    assert unmapped == []


def test_fake_markets_are_parseable_two_sided_and_match_the_observed_shape():
    for series, n in dr.SHAPE.items():
        ms = dr.fake_markets(f"{series}-26NOV29ARIKC")
        assert len(ms) == n
        assert all(r.quote(m) is not None for m in ms)
        assert all(r.parse_market(m) is not None for m in ms)


def test_replay_writes_t5_rows_for_all_four_cells_and_counts_calls_per_utc_day(tmp_path):
    g = [{"api_id": 1, "home_name": "Kansas City Chiefs", "away_name": "Arizona Cardinals", "kickoff": KO, "plays": PLAYS}]
    tl = dr.build_timeline(g, KO - timedelta(hours=1), KO + timedelta(hours=5), 2.95)
    out = dr.replay(tl, CSV, tmp_path, "remaining")
    assert set(out["t5_rows_by_cell"]) == {"nfl_moneyline_T5", "nfl_spread_T5", "nfl_game_total_T5", "nfl_team_total_T5"}
    assert out["t5_rows_total"] > 0 and 0 < out["calls_total"] <= out["soft_cap"]
    row = json.loads((tmp_path / "nfl_moneyline_T5.jsonl").read_text().splitlines()[0])
    assert row["band"] == "T5" and row["timer_semantics"] == "remaining" and row["drive_term"] == "off" and row["line_pre_kickoff"] is True


def test_replay_without_a_declared_timer_writes_no_price(tmp_path):
    g = [{"api_id": 1, "home_name": "Kansas City Chiefs", "away_name": "Arizona Cardinals", "kickoff": KO, "plays": PLAYS}]
    tl = dr.build_timeline(g, KO - timedelta(hours=1), KO + timedelta(hours=5), 2.95)
    out = dr.replay(tl, CSV, tmp_path, "")
    assert out["t5_rows_total"] == 0 and "CLOCK_UNVERIFIED" in out["polled_recency"]


def test_budget_simulator_t5_alone_fits_and_a_two_minute_full_game_cadence_does_not():
    ks = dr.kickoffs_for(CSV, "2026-11-29")
    assert len(ks) == 3
    d0 = datetime(2026, 11, 29, 17, 0, tzinfo=UTC)
    t5 = dr.simulate_union(ks, d0, d0 + timedelta(hours=14), None)
    assert max(t5.values()) <= ap.SOFT_CAP
    every2 = dr.simulate_union(ks, d0, d0 + timedelta(hours=14), 120.0)
    assert max(every2.values()) > ap.HARD_CAP
