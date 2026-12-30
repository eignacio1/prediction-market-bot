"""W142.3 (GG-2044): the dated NFL matchup book read only by the v3 challenger."""
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.nfl_engine import matchup_book_v3 as mb
from prediction_market_bot.nfl_engine.matchup_cross import MatchupBook, build_team_games
from prediction_market_bot.nfl_engine.providers import NflProviders

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)


def _pbp(games):
    """games: [(season, week, game_id, home, away, date)] -> 6 plays per team-game, deterministic."""
    rng = np.random.default_rng(7)
    rows = []
    for season, week, gid, h, a, date in games:
        for off, dfn in ((h, a), (a, h)):
            for i in range(6):
                rows.append(dict(season=season, season_type="REG", week=week, game_id=gid, game_date=date, posteam=off, defteam=dfn,
                                 play_type="pass" if i % 2 else "run", epa=float(rng.normal()), success=float(rng.integers(0, 2)),
                                 sack=float(i == 1), qb_hit=float(i == 3)))
    return pd.DataFrame(rows)


GAMES = [(2026, 1, "2026_01_A_B", "B", "A", "2026-09-10"), (2026, 1, "2026_01_C_D", "D", "C", "2026-09-13"),
         (2026, 2, "2026_02_A_C", "C", "A", "2026-09-17"), (2026, 2, "2026_02_B_D", "D", "B", "2026-09-20"),
         (2026, 3, "2026_03_A_D", "D", "A", "2026-09-27")]


def _sched(games, results=True):
    return pd.DataFrame([dict(game_id=g[2], season=g[0], week=g[1], game_type="REG", result=1.0 if results else np.nan) for g in games])


def _games_frame(pbp):
    return pbp.groupby("game_id").agg(season=("season", "first"), week=("week", "first"), game_date=("game_date", "max")).reset_index()


def test_week_frames_are_build_team_games_rows_stamped_with_when_the_week_was_known():
    pbp = _pbp(GAMES)
    frames = mb.build_weeks(pbp, {(2026, 1), (2026, 2)})
    assert set(frames) == {(2026, 1), (2026, 2)}                       # week 3 not asked for, so not built
    tg = build_team_games(pbp)
    got = pd.concat(frames.values())
    assert len(got) == len(tg[tg.week <= 2])
    f1 = frames[(2026, 1)]
    assert f1.known_utc.nunique() == 1 and f1.known_utc.iloc[0] == "2026-09-14T06:00:00Z"   # last game day 09-13 + 30 h
    m = f1.merge(tg, on=["season", "week", "game_id", "team"], suffixes=("", "_t"))
    assert np.allclose(m.pass_epa, m.pass_epa_t) and (m.pressured == m.pressured_t).all()


def test_a_week_with_any_scheduled_game_missing_from_the_pbp_is_never_written():
    pbp = _pbp(GAMES[:3])                                              # week 2 has only one of its two games
    ok, why = mb.complete_weeks(_games_frame(pbp), _sched(GAMES), NOW)
    assert ok == {(2026, 1)}
    assert "not in pbp" in why[(2026, 2)] and (2026, 3) in why


def test_a_game_without_a_result_is_finished_only_when_old_enough_like_the_cancelled_2022_game():
    pbp = _pbp(GAMES[:2])
    old = mb.complete_weeks(_games_frame(pbp), _sched(GAMES[:2], results=False), NOW)[0]
    assert old == {(2026, 1)}                                          # last play 09-13, three months back
    pbp["game_date"] = "2026-12-03"
    ok, why = mb.complete_weeks(_games_frame(pbp), _sched(GAMES[:2], results=False), NOW)
    assert ok == set() and "within two days" in why[(2026, 1)]


def test_rewrites_only_what_changed_and_reports_stale_files(tmp_path):
    pbp = _pbp(GAMES)
    r1 = mb.write_weeks(mb.build_weeks(pbp, {(2026, 1), (2026, 2)}), tmp_path, built_utc="2026-12-04T00:00:00Z")
    assert len(r1["written"]) == 2 and r1["unchanged"] == 0
    man1 = (tmp_path / mb.MANIFEST).read_text()
    r2 = mb.write_weeks(mb.build_weeks(pbp, {(2026, 1), (2026, 2)}), tmp_path, built_utc="2026-12-05T00:00:00Z")
    assert r2["written"] == [] and r2["unchanged"] == 2
    assert (tmp_path / mb.MANIFEST).read_text() == man1                # nothing changed -> nothing to commit
    r3 = mb.write_weeks(mb.build_weeks(pbp, {(2026, 1), (2026, 2), (2026, 3)}), tmp_path)
    assert r3["written"] == ["2026_w03.csv"] and r3["unchanged"] == 2
    r4 = mb.write_weeks(mb.build_weeks(pbp, {(2026, 1)}), tmp_path)
    assert r4["removed"] == ["2026_w02.csv", "2026_w03.csv"]           # reported, never silently kept in the manifest


def test_load_book_refuses_a_tampered_file_and_drops_weeks_known_after_as_of(tmp_path):
    mb.write_weeks(mb.build_weeks(_pbp(GAMES), {(2026, 1), (2026, 2), (2026, 3)}), tmp_path)
    tg, info = mb.load_book(tmp_path)
    assert info["last_week"] == 3 and len(tg) == 10
    tg, info = mb.load_book(tmp_path, as_of="2026-09-20T00:00:00Z")    # week 1 known 09-14; week 2 known 09-21
    assert info["last_week"] == 1 and info["dropped_after_as_of"] == ["2026_w02.csv", "2026_w03.csv"]
    with pytest.raises(FileNotFoundError):
        mb.load_book(tmp_path, as_of="2026-01-01T00:00:00Z")
    (tmp_path / "2026_w01.csv").write_text((tmp_path / "2026_w01.csv").read_text().replace("A", "Z", 1))
    with pytest.raises(ValueError, match="manifest sha256"):
        mb.load_book(tmp_path)


def test_a_game_is_priced_only_from_weeks_before_it(tmp_path):
    mb.write_weeks(mb.build_weeks(_pbp(GAMES), {(2026, 1), (2026, 2), (2026, 3)}), tmp_path)
    tg, _ = mb.load_book(tmp_path)
    book = MatchupBook(tg)
    only_before = MatchupBook(tg[tg.week < 2])
    for m in ("pass", "rush", "pressure"):
        assert book.cross(2026, 2, "A", "D", m) == only_before.cross(2026, 2, "A", "D", m)   # weeks 2 and 3 are invisible to a week-2 game
    assert book.cross(2026, 4, "A", "D", "pass") != only_before.cross(2026, 4, "A", "D", "pass")


def test_providers_use_the_dated_book_and_stamp_it_and_fall_back_visibly_when_it_is_absent(tmp_path, monkeypatch):
    live = NflProviders(live=False)
    d = tmp_path / "book"
    mb.write_weeks(mb.build_weeks(_pbp(GAMES), {(2026, 1), (2026, 2)}), d)
    p = mb.V3Providers(book_dir_=d, live=False)
    assert p.book_id.startswith("matchup_book_v3@") and p.tg.week.max() == 2 and len(p.tg) == 8
    live_csv = pd.read_csv(ROOT / "src/prediction_market_bot/decision_trees/filter_data/nfl_team_games.csv")
    assert live.tg.equals(live_csv) and not live.tg.equals(p.tg)   # the live parent still reads the live snapshot, byte for byte
    monkeypatch.setattr(mb, "load_book", lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError("none")))
    fb = mb.V3Providers(live=False)
    assert fb.book_id == "live_snapshot_fallback" and len(fb.tg) == len(live.tg)


def test_the_committed_book_is_intact_covers_through_week_12_and_matches_the_live_snapshot_where_it_must():
    tg, info = mb.load_book(ROOT / "data" / "nfl" / "matchup_book_v3")      # also verifies every file's sha256
    assert (info["last_season"], info["last_week"]) >= (2026, 12) and info["dropped_after_as_of"] == []
    live = pd.read_csv(ROOT / "src/prediction_market_bot/decision_trees/filter_data/nfl_team_games.csv")
    key = ["season", "week", "game_id", "team"]
    m = live.merge(tg, on=key, suffixes=("_o", "_n"), how="left", indicator=True)
    assert (m._merge == "both").all()                                       # every live row has a dated row
    assert (m.opp_o == m.opp_n).all() and (m.game_date_o == m.game_date_n).all() and (m.pressured_o == m.pressured_n).all()
    assert (m.pass_n_o != m.pass_n_n).sum() <= 10                           # upstream restated a handful of plays; EPA columns are documented, not asserted


def test_nothing_about_the_live_book_or_the_router_changed():
    """The live snapshot, filter_supply and the router stay as they were: only v3's stage reads the dated book."""
    assert "matchup_book_v3" not in (ROOT / "src/prediction_market_bot/decision_trees/filter_supply.py").read_text()
    assert "matchup_book_v3" not in (ROOT / "src/prediction_market_bot/nfl_engine/providers.py").read_text()
    users = subprocess.run(["git", "grep", "-l", "matchup_book_v3", "--", "src", "scripts"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert set(users) <= {"src/prediction_market_bot/nfl_engine/matchup_book_v3.py", "scripts/nfl_build_matchup_book_v3.py",
                          "scripts/nfl_matchup_book_v3_proof.py", "scripts/run_pregame_shadow.py",
                          "src/prediction_market_bot/pregame_shadow/nfl_v3_challenger.py",
                          "src/prediction_market_bot/board_draws/box_sources.py",
                          "scripts/nfl_store_staleness.py"}, users     # W186.1: reads the manifest's weeks to say the book is behind; prices nothing     # W161.3: the board producer reads the DATED book for NFL draws (not the live one)


def test_the_workflow_builds_then_force_adds_the_ignored_csvs():
    wf = (ROOT / ".github/workflows/nfl_event_store.yml").read_text()
    assert "scripts/nfl_build_matchup_book_v3.py" in wf and "git add -f data/nfl/matchup_book_v3" in wf
    assert wf.index("nfl_build_matchup_book_v3") > wf.index("tests/nfl_real_store")        # only after the store checks and PIT tests pass
    assert re.search(r"data/nfl/matchup_book_v3/\S*\.csv", subprocess.run(["git", "ls-files", "data/nfl/matchup_book_v3"], cwd=ROOT, capture_output=True, text=True).stdout)
