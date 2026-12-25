"""W163.5 (GG-2090): the frozen NHL fit, the upcoming-game feature row, and NhlBoxSource.

Applies when: the NHL board producer builds a game's draws on the box. Does not apply to: the box run itself (its first number is the box
measurement); the store-backed tests skip when exp_output/NHL_EVENTS is absent (CI has no store)."""
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.board_draws import producers as P
from prediction_market_bot.nhl_engine import frozen as F
from prediction_market_bot.nhl_engine import inputs as I

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "exp_output" / "NHL_EVENTS"
UTC = timezone.utc
PINNED_SHA256 = "49d949c64b8879bde815e152658dc7c6b1f074ebdb589aac7b5ed3573217dafc"          # the frozen artifact's canonical hash: a refit is a new artifact id and a new pin, never an edit


def test_frozen_artifact_hash_is_pinned():
    fz = F.load_frozen(expect_sha=PINNED_SHA256)
    assert fz.sha256 == PINNED_SHA256 and fz.fit_id == f"nhl_engine_board_v1@{PINNED_SHA256[:12]}"
    assert (ROOT / "models" / "nhl_engine_board_v1.sha256").read_text().split()[0] == PINNED_SHA256


def test_frozen_artifact_is_before_2026_27_and_complete():
    b = json.loads((ROOT / "models" / "nhl_engine_board_v1.json").read_text())
    tw = b["training_window"]
    assert max(tw["store_seasons"]) <= 2025 and max(tw["glm_seasons"]) <= 2025          # season labels are start years: 2026 = 2026-27
    assert pd.Timestamp(tw["last_game_start_utc"]) < pd.Timestamp("2026-07-01", tz="UTC")
    assert set(b["xg_models"]) == {"2025", "2026"} and b["xg_models"]["2026"]["train_seasons"] == [2021, 2022, 2023, 2024, 2025]
    assert b["xg_models"]["2025"]["train_seasons"] == [2021, 2022, 2023, 2024]
    assert len(b["xg_models"]["2026"]["coef"]) == 5 + len(I.SHOT_TYPES)
    assert len(b["fit"]["coef"]) == 7 and abs(sum(b["period_shares"]) - 1) < 1e-9 and all(x > 0 for x in b["period_shares"])
    assert 0.3 < b["fit"]["p_home_ot"] < 0.7 and b["level_adjust"] == "off"


def test_edited_artifact_is_refused(tmp_path):
    p = tmp_path / "nhl_engine_board_v1.json"
    shutil.copy(ROOT / "models" / "nhl_engine_board_v1.json", p)
    shutil.copy(ROOT / "models" / "nhl_engine_board_v1.sha256", p.with_suffix(".sha256"))
    F.load_frozen(p)
    b = json.loads(p.read_text())
    b["fit"]["p_home_ot"] = 0.9
    p.write_text(json.dumps(b))
    with pytest.raises(ValueError, match="sha256"):
        F.load_frozen(p)


def test_kalshi_codes_map_to_the_store_codes():
    assert [F.store_code(x) for x in ("LA", "NJ", "SJ", "TB", "BOS")] == ["LAK", "NJD", "SJS", "TBL", "BOS"]


def _tg(extra_result: bool) -> pd.DataFrame:
    """Six finished games between teams 1,2,3, then game 99 (team 1 home vs team 2) either as a zero placeholder or with a big real result."""
    rows = []
    t0 = pd.Timestamp("2026-10-01", tz="UTC")
    for i, (h, a) in enumerate([(1, 2), (2, 3), (3, 1), (1, 3), (2, 1), (3, 2)]):
        for side, team in ((True, h), (False, a)):
            rows.append(dict(game_id=i + 1, season=2026, start=t0 + pd.Timedelta(days=2 * i), is_home=side, team_id=team, s5v5=3000.0, spp=240.0, spk=200.0,
                             xf5=2.0 + 0.1 * team, xfpp=0.5, xfpk=0.1, xa5=2.2, xa_on_our_pk=0.4, xa_on_our_pp=0.1, reg_goals=3.0))
    big = 9.0 if extra_result else 0.0
    for side, team in ((True, 1), (False, 2)):
        rows.append(dict(game_id=99, season=2026, start=t0 + pd.Timedelta(days=20), is_home=side, team_id=team, s5v5=3000.0 * (extra_result), spp=0.0, spk=0.0,
                         xf5=big, xfpp=big, xfpk=0.0, xa5=big, xa_on_our_pk=big, xa_on_our_pp=0.0, reg_goals=big))
    return pd.DataFrame(rows)


def test_placeholder_row_features_do_not_contain_the_game():
    gs = pd.DataFrame({"game_id": [], "team_id": [], "prev_gsax_per_shot": []}).astype({"game_id": "int64", "team_id": "int64"})
    a = I.game_features(_tg(False), gs)
    b = I.game_features(_tg(True), gs)
    ra, rb = a[a["game_id"] == 99].drop(columns=["start"]), b[b["game_id"] == 99].drop(columns=["start"])
    pd.testing.assert_frame_equal(ra.reset_index(drop=True), rb.reset_index(drop=True))     # the game's own result changes nothing about its row
    assert len(ra) == 1


class _FakeRows:
    seasons = [2025, 2026]

    def __init__(self, sched=None, err=None):
        self.sched, self.err = sched, err

    def lookup(self, date, home, away):
        self.last = (date, home, away)
        return self.sched

    def row_for(self, m, as_of, tip):
        if self.err:
            raise LookupError(self.err)
        return pd.DataFrame({"game_id": [1]}), as_of - timedelta(hours=1)


def _src(rows):
    s = BS.NhlBoxSource()
    s._frozen, s._rows = F.load_frozen(), rows
    return s


def test_box_source_skips_are_named_never_blocked():
    g = P.parse_game("nhl", "26DEC19TBNJ", datetime(2026, 12, 20, 0, tzinfo=UTC))
    assert not hasattr(BS.NhlBoxSource, "blocked")                      # the old "nhl_inputs_not_on_box" blanket refusal is gone
    s = _src(_FakeRows(None))
    with pytest.raises(P.ProducerSkip) as e:
        s.nhl(g, datetime(2026, 12, 19, 12, tzinfo=UTC))
    assert e.value.reason == "game_not_in_schedule" and s._rows.last == ("2026-12-19", "NJD", "TBL")       # Kalshi codes -> store codes, ticker date
    s = _src(_FakeRows(pd.Series({"x": 1}), err="no_team_history:UTA"))
    with pytest.raises(P.ProducerSkip) as e:
        s.nhl(g, datetime(2026, 12, 19, 12, tzinfo=UTC))
    assert e.value.reason == "no_team_history"


def test_goalies_come_from_the_refreshed_folder_not_the_frozen_test_folder(tmp_path, monkeypatch):
    """GG-2188: the box's NHL_MUSE_DIR points at a frozen test's files; the board must not read them while a refreshed folder exists."""
    from prediction_market_bot.archive_intake import snapshots as S
    live, frozen = tmp_path / "live", tmp_path / "frozen"
    for d, name in ((live, "new"), (frozen, "old")):
        d.mkdir()
        (d / "goalies-2026-12-26.jsonl").write_text(json.dumps({"home_goalie": name}) + "\n")
    monkeypatch.setenv("NHL_MUSE_DIR", str(frozen))
    monkeypatch.setattr(S, "vendored_dir", lambda sport, root=None, kind=None: live)
    assert [r["home_goalie"] for r in BS.NhlBoxSource()._muse_rows("2026-12-26")] == ["new"]
    monkeypatch.setattr(S, "vendored_dir", lambda sport, root=None, kind=None: None)
    assert [r["home_goalie"] for r in BS.NhlBoxSource()._muse_rows("2026-12-26")] == ["old"]


def test_muse_rows_come_from_the_game_date_file_and_late_ones_are_dropped(tmp_path):
    (tmp_path / "goalies-2026-12-19.jsonl").write_text(json.dumps({"game_id": "NJD-TBL-2026-12-19", "home_goalie": "A", "home_confirmed": True,
                                                                     "away_goalie": "B", "away_confirmed": False, "snapshot_at_utc": "2026-12-19T22:00:00Z"}) + "\n")
    s = BS.NhlBoxSource(muse_dir=str(tmp_path))
    rows = s._muse_rows("2026-12-19")
    assert len(rows) == 1 and s._muse_rows("2026-12-18") == []
    from prediction_market_bot.nhl_engine.board_draws_v1 import starter_from_snapshot
    assert starter_from_snapshot(rows, "NJD-TBL-2026-12-19", datetime(2026, 12, 19, 21, tzinfo=UTC))["present"] is False      # snapshot is after as_of
    assert starter_from_snapshot(rows, "NJD-TBL-2026-12-19", datetime(2026, 12, 19, 23, tzinfo=UTC))["present"] is True


needs_store = pytest.mark.skipif(not (STORE / "games_2026.parquet").exists(), reason="no local NHL event store (CI)")


@needs_store
def test_row_for_equals_the_one_shot_frame_on_finished_games():
    fz = F.load_frozen()
    u = F.UpcomingRows(STORE, fz, [2025, 2026])
    g, ev, bx = F.read_tables(STORE, [2025, 2026])
    g = F.finished(g)
    ev = ev[ev["game_id"].isin(g["game_id"])]
    sx = F.xg_apply(I.shots(ev), fz.xg)
    tg = I.team_game_table(g, sx[sx["game_id"].isin(g["game_id"])], ev)
    fr = I.game_features(tg, I.previous_starter_gsax(g, bx, sx))
    done = g[(g["season"] == 2026) & (g["game_type"] == 2)].sort_values("start_time_utc")
    cols = [c for c in fr.columns if c not in ("game_id", "start")]
    for _, m in done.iloc[[0, len(done) // 2, -1]].iterrows():
        tip = pd.Timestamp(m["start_time_utc"]).to_pydatetime()
        row, feat = u.row_for(m, tip - timedelta(minutes=1), tip)
        ref = fr[fr["game_id"] == m["game_id"]]
        assert np.allclose(row[cols].to_numpy(float), ref[cols].to_numpy(float), atol=1e-9, equal_nan=True)
        assert feat <= tip - timedelta(minutes=1)


@needs_store
def test_produce_nhl_end_to_end_on_the_store():
    src = BS.NhlBoxSource(store_root=str(STORE), muse_dir=str(ROOT / "qualitative_data" / "archive_vendor" / "snapshots" / "live" / "nhl"))
    sched = src._load()[1].schedule
    nxt = sched[(sched["game_state"] == "FUT") & (sched["game_type"] == 2)].sort_values("start_time_utc").iloc[0]
    inv = {"LAK": "LA", "NJD": "NJ", "SJS": "SJ", "TBL": "TB"}
    d = pd.Timestamp(nxt["game_date_et"])
    ev = f"{d:%y}{BS.MON[d.month - 1]}{d:%d}{inv.get(nxt['away'], nxt['away'])}{inv.get(nxt['home'], nxt['home'])}"
    game = P.parse_game("nhl", ev)
    game = P.Game("nhl", game.event, game.away, game.home, src.tip_for(game))
    as_of = game.tip_utc - timedelta(hours=3)
    g = P.produce(game, as_of, source=src, n_draws=2000)
    assert g.sport == "nhl" and g.inputs_stamp["period_shares"]["source"].startswith("frozen_fit:nhl_engine_board_v1@")
    assert g.inputs_stamp["rates"]["lam_h"] > 1.5 and g.inputs_stamp["goalie"]["rate_source"]
    again = P.produce(game, as_of, source=src, n_draws=2000)
    assert np.array_equal(g.home, again.home) and np.array_equal(g.away, again.away)         # same inputs, same draws
    with pytest.raises(P.ProducerSkip):                                                      # a game that has tipped is never priced
        P.produce(game, game.tip_utc + timedelta(minutes=1), source=src)


@needs_store
def test_named_starter_gsax_is_the_same_quantity_as_the_previous_starter_proxy():
    fz = F.load_frozen()
    u = F.UpcomingRows(STORE, fz, [2025, 2026])
    done = u.schedule[(u.schedule["season"] == 2026) & (u.schedule["game_type"] == 2) & (u.schedule["game_state"] == "OFF")].sort_values("start_time_utc")
    m = done.iloc[len(done) // 2]
    tip = pd.Timestamp(m["start_time_utc"]).to_pydatetime()
    as_of = tip - timedelta(minutes=1)
    row, _ = u.row_for(m, as_of, tip)
    table = u.goalie_gsax(as_of)
    fin = F.finished(u.schedule, as_of)
    prev = fin[((fin["home_team_id"] == m["home_team_id"]) | (fin["away_team_id"] == m["home_team_id"]))].sort_values("start_time_utc").iloc[-1]
    st = u._bx[(u._bx["game_id"] == prev["game_id"]) & (u._bx["team_id"] == m["home_team_id"])]
    name = u._names[int(st["player_id"].iloc[0])]
    assert name in table and abs(table[name] - float(row["gs_h"].iloc[0])) < 1e-9
