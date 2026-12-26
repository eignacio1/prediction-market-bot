"""W182.7: the possessions total. Off is the board as it was; on moves the total and leaves the margin; a failure adds nothing."""
from __future__ import annotations

from datetime import date as Date, datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.board_draws.producers import parse_game
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4 as V4, engine_v4_pam as VP
from prediction_market_bot.nba_engine import total_v2 as TV, who_plays as WP

AS_OF = datetime(2026, 12, 21, 14, 30, tzinfo=timezone.utc)
NAMES = ["a one", "b two", "c three", "d four", "e five", "f six", "g seven", "h eight"]


class _Fc:
    pl: dict = {}

    def team_means(self, team, date, parsed, as_of):
        ros = [(30.0, f"{team} {n}", 1) for n in NAMES]
        return ros, {s: [10.0] * len(NAMES) for s in ("points", "rebounds", "assists", "threes")}

    def out_lookup(self, *_a):
        return ()


def _frame(ids, teams, days=40):
    """A current-season team-game table: every team plays every other day, same line for all."""
    rows, start = [], Date(2026, 10, 20)
    for d in range(0, days, 2):
        order = teams[d // 2 % len(teams):] + teams[:d // 2 % len(teams)]
        for g, (h, a) in enumerate(zip(order[::2], order[1::2])):
            for t, side in ((h, "home"), (a, "away")):
                rows.append(dict(game_id=f"{d}-{g}", team_id=ids[t], side=side, pts=115.0, pace=100.0, ortg=115.0,
                                 field_goals_made=42, three_pointers_made=13, three_pointers_attempted=36.0, season=2027,
                                 season_type="regular-season", game_date=(start + timedelta(d)).isoformat()))
    return pd.DataFrame(rows)


@pytest.fixture()
def build(tmp_path, monkeypatch):
    """One NBA game through ``_who_plays`` with stubbed inputs; returns (GameInputs, means, the late record)."""
    w = {n: 30.0 for n in NAMES}
    monkeypatch.setattr(WP, "load_prior", lambda: {"rotation": {}, "ratings": {}, "rates": {"Unreported": .9, "Out": 0.0}, "family": {}})
    monkeypatch.setattr(WP, "load_share_table", lambda: {})
    monkeypatch.setattr(WP, "side_rotation", lambda t, *_a: (({f"{t} {n}": v for n, v in w.items()}, "2026-12-20"), "ok"))
    for name, value in (("moved_on", set()), ("recently_played", set()), ("stars", set()), ("usage", {})):
        monkeypatch.setattr(WP, name, lambda *_a, _v=value: _v)
    monkeypatch.setattr(BS, "tonight_news", lambda *_a: dict(official={}, lineup={}, official_at=None, lineup_at=None))
    monkeypatch.delenv("PM_NBA_SEASON_SHIFTS", raising=False)
    (tmp_path / "box.json").write_text("{}")
    teams = TV.load_reference()["teams"]
    ids = {t: i for i, t in enumerate(teams)}
    frame = _frame(ids, teams)

    def read(path, *_a, **_k):                                  # no parquet engine needed: the one table this path reads
        if path.name != "cur.parquet":
            raise FileNotFoundError(path.name)
        return frame.copy()

    monkeypatch.setattr(pd, "read_parquet", read)

    def run(switch, current="cur.parquet"):
        monkeypatch.delenv(TV.SWITCH, raising=False)
        if switch:
            monkeypatch.setenv(TV.SWITCH, "1")
        src = BS.NbaBoxSource("x", str(tmp_path))
        ctx = dict(p=V.V2Params(hca=2.0, tbias=0.0, sd_margin=13.0, sd_total=18.0), centers=V3.Centers({n: 0.0 for n in V4.NAMES}), tg=pd.DataFrame({"tip_latest": pd.to_datetime([], utc=True)}),
                   art={"sha256": "a" * 64}, art4={"sha256": "b" * 64}, stamp_through=tmp_path / current, ids=ids)
        game = parse_game("nba", "KXNBAGAME-26DEC21BOSNYK", tip_utc=datetime(2026, 12, 21, 23, tzinfo=timezone.utc))
        row = dict(mu_poss=99.0, ppp_h=1.15, ppp_a=1.13, **{n: 0.0 for n in V4.NAMES})
        inp, model = src._who_plays(game, AS_OF, "2026-12-21", _Fc(), ctx, row)
        return inp, VP.means(model.params, model.centers, inp.means.row), src.late[game.game_key]

    return run


def test_off_is_the_board_as_it_was(build):
    inp, _means, rec = build(False)
    assert "season_total" not in rec["row"] and "nba_total_v2" not in rec["stamps"] and "nba_total_v2" not in inp.stamps


def test_on_moves_the_total_only_and_says_so(build):
    _i, off, _r = build(False)
    inp, on, rec = build(True)
    assert on[0] == off[0]
    assert rec["row"]["season_total"] != 0 and on[1] == pytest.approx(off[1] + rec["row"]["season_total"])
    assert inp.stamps["nba_total_v2"][0].startswith("total ")


def test_on_without_a_table_leaves_the_total_and_says_why(build):
    _i, off, _r = build(False)
    inp, on, rec = build(True, current="missing.parquet")
    assert on == off and "season_total" not in rec["row"]
    assert inp.stamps["nba_total_v2"][0].startswith("not applied")


def test_the_shipped_reference_prices_a_league_average_game():
    ref = TV.load_reference()
    model = TV.Ratings(ref["rows"] and TV.table(ref["rows"]), ref["params"])
    got = model.predict(TV.day_of("2026-10-21"), ref["season"], [("BOS", "NYK")])
    assert 200 < TV.points(got[0]) < 260 and 0 < ref["weight"] <= 1
    assert model.predict(TV.day_of("2026-10-21"), ref["season"], [("BOS", "XXX")]) is None


def test_an_absent_scorer_lowers_the_points_for_and_the_future_is_not_read():
    ref = {"prev_shares": {}, "carry": .35, "base_hl": 45, "effects": {"star": [3.0, 0.0, 0.0], "sub": [0.0, 0.0, 0.0]}}
    past = [("2026-12-01", {"star": 36.0, "sub": 12.0}), ("2027-01-01", {"sub": 48.0})]
    d_off, d_def, d_dur = TV.lineup_delta(ref, "BOS", TV.day_of("2026-12-21"), past, {"sub": 1.0})
    assert d_off == pytest.approx(5 * -.75 * 3.0) and d_def == 0 and d_dur == 0
    assert TV.lineup_delta(ref, "BOS", TV.day_of("2026-12-21"), past, {}) == (0.0, 0.0, 0.0)


def test_current_rows_reads_possessions_back_and_skips_half_games():
    f = _frame({"BOS": 1, "NYK": 2}, ["BOS", "NYK"], days=2)
    got = TV.current_rows(pd.concat([f, f.iloc[:1].assign(game_id="half")]), {1: "BOS", 2: "NYK"}, {}, 2027)
    assert got["team"] == ["BOS", "NYK"] and got["ps"] == pytest.approx([100.0, 100.0]) and got["ot"] == [0.0, 0.0]
    assert np.isnan(got["fta"]).all()
