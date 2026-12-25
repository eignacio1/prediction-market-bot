"""W177.1: who_plays — rotation, probabilities, stale inputs, one absence through the engine and the player layer."""
from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4 as V4, engine_v4_pam as VP, who_plays as WP

SEASON = date(2026, 10, 20)
TABLE = {"star_usg": 24.0, "star_min": 24.0,
         "stats": {s: {"drift": 0.0, "k": 0.5, "cells": {}} for s in ("points", "rebounds", "assists", "threes")}}
RATES = {"Unreported": 1.0, "Out": 0.0, "Questionable": 0.5}


def test_rotation_is_last_season_before_any_game_and_shrinks_in():
    prior = {"a one": 0.6, "b two": 0.4}
    assert WP.rotation([], prior) == pytest.approx(prior)
    w = WP.rotation([{"c three": 30.0}] * 5, prior)
    assert w["c three"] == pytest.approx(0.5) and w["a one"] == pytest.approx(0.3)
    assert WP.rotation([{"c three": 30.0}] * 12, prior) == pytest.approx({"c three": 1.0})


def test_rotation_drops_a_player_who_moved_from_the_old_part():
    assert WP.rotation([], {"a one": 0.6, "b two": 0.4}, gone={"a one"}) == pytest.approx({"b two": 1.0})
    assert WP.rotation([{"a one": 30.0, "b two": 10.0}] * 12, {}, gone={"a one"}) == pytest.approx({"b two": 1.0})


def test_probabilities_out_from_either_source_and_initial_match():
    w = {"jayson tatum": 0.5, "jaylen brown": 0.5}
    p = WP.probabilities(w, {"J. Tatum": "Out"}, None, RATES)
    assert p["jayson tatum"] == ("Out", 0.0)
    assert p["jaylen brown"] == ("Unreported", 1.0)
    assert WP.probabilities(w, None, {"Jaylen Brown": "out"}, RATES)["jaylen brown"] == ("Out", 0.0)


def test_match_refuses_an_ambiguous_initial():
    assert WP.match(["jalen williams", "jaylin williams"], {"J. Williams": "Out"}) == {}


def _rows(dates):
    return {("BOS", n): [(d, {"min": m}) for d in dates] for n, m in (("Star One", 36.0), ("Mate Two", 30.0), ("Sub Three", 14.0))}


PRIOR = {"rotation": {}, "ratings": {"star one": [8.0, "BOS"]}, "rates": RATES}


def test_stale_box_and_no_report_give_no_factors_and_say_why():
    rows = _rows(["2026-11-01"])
    assert WP.side_factors("BOS", "2026-11-30", rows, PRIOR, {}, None, SEASON) == (None, "stale_box")
    assert WP.side_factors("BOS", "2026-11-03", rows, PRIOR, None, None, SEASON) == (None, "no_report")


def test_one_team_failing_means_no_factors_for_the_game():
    x, meta = WP.game_factors("BOS", "NYK", "2026-11-03", _rows(["2026-11-01"]), PRIOR, {}, {}, SEASON)
    assert x == {} and meta["reason"]["home"] == "ok" and meta["reason"]["away"] != "ok"


def test_an_out_star_is_named_and_counted():
    d = ["2026-11-%02d" % i for i in range(1, 11)]
    got, why = WP.side_factors("BOS", "2026-11-12", _rows(d), PRIOR, {"Star One": "Out"}, None, SEASON)
    assert why == "ok" and got["exp_missing"] == pytest.approx(36 / 80)
    assert got["who_out"] == [{"name": "star one", "minutes": 108.0, "status": "Out"}]
    assert got["lineup_net"] == pytest.approx(36 / 80 * 8.0)


def test_engine_means_move_with_the_factors_and_not_without_them():
    p = V.V2Params(hca=2.0, tbias=0.0, sd_margin=12.0, sd_total=18.0, shift_margin={"d_exp_missing": -20.0},
                   shift_total={"s_exp_missing": -10.0}, platt={})
    cen = V3.Centers({f: 0.0 for f in (*V4.NAMES, *WP.FACTORS)})
    row = dict({f: 0.0 for f in VP.V4_NAMES}, mu_poss=100.0, ppp_h=112.0, ppp_a=112.0)
    base = VP.means(p, cen, row)
    hurt = VP.means(p, cen, dict(row, d_exp_missing=0.1, s_exp_missing=0.1))
    assert hurt[0] - base[0] == pytest.approx(-2.0) and hurt[1] - base[1] == pytest.approx(-1.0)


def test_v4_names_are_engine_v4s():
    assert VP.V4_NAMES == V4.NAMES


def _roster():
    names = ("Star One", "Mate Two", "Sub Three")
    mpg = [36.0, 30.0, 14.0]
    mu = {s: [20.0, 10.0, 5.0] for s in ("points", "rebounds", "assists", "threes")}
    return names, mpg, mu


def test_a_star_absence_is_shared_once_by_the_table():
    names, mpg, mu = _roster()
    out, m, got = WP.apply_absences(names, mpg, mu, ["star one"], ["Star One"], ["Star One"], {}, TABLE)
    assert out == ("Mate Two", "Sub Three")
    assert got["points"] == pytest.approx([10 + 0.5 * (10 / 15) * 20, 5 + 0.5 * (5 / 15) * 20])
    assert m[0] > 30.0 and m[1] > 14.0


def test_a_non_star_absence_uses_the_availability_rule_only():
    names, mpg, mu = _roster()
    _o, _m, got = WP.apply_absences(names, mpg, mu, ["Star One"], ["Star One"], [], {}, TABLE)
    assert got["points"][0] == pytest.approx(10 + WP.AV.LAMBDA["points"] * (10 / 15) * 20)


def test_a_long_absence_is_removed_and_shared_with_nobody():
    names, mpg, mu = _roster()
    out, m, got = WP.apply_absences(names, mpg, mu, ["Star One"], [], ["Star One"], {}, TABLE)
    assert out == ("Mate Two", "Sub Three") and m == [30.0, 14.0] and got["points"] == [10.0, 5.0]


def test_ruled_out_reads_both_sources():
    names = ("Star One", "Mate Two", "Sub Three")
    assert WP.ruled_out(names, [], {"Mate Two": "Out"}, {"Sub Three": "out"}) == {"Mate Two", "Sub Three"}
    assert WP.ruled_out(names, [{"name": "star one"}], None, None) == {"Star One"}


def test_a_player_with_no_minutes_who_is_on_neither_feed_is_idle():
    names = ("Star One", "Mate Two", "Sub Three")
    assert WP.idle(names, {"mate two": 1.0}, {"Sub Three": "Available"}, None) == {"Star One"}
    assert WP.idle(names, {"star one": 0.5, "mate two": 0.3, "sub three": 0.2}, None, None) == set()


def _box(n, frees=True):
    keys = ["minutes", "fieldGoalsMade-fieldGoalsAttempted"] + (["freeThrowsMade-freeThrowsAttempted", "turnovers"] if frees else [])
    ath = lambda name, m, fga: {"athlete": {"displayName": name}, "stats": [str(m), f"0-{fga}"] + (["0-0", "0"] if frees else [])}
    game = lambda d: {"date": d, "box": {"players": [{"team": {"abbreviation": "BOS"},
                                                      "statistics": [{"keys": keys, "athletes": [ath("Star One", 36, 24), ath("Mate Two", 36, 8)]}]}]}}
    return {str(i): game("2026-11-%02d" % (i + 1)) for i in range(n)}


@pytest.mark.parametrize("frees", [True, False])
def test_usage_marks_the_star_on_both_bases(frees):
    used = WP.usage(_box(6, frees), "BOS", "2026-12-01", str)
    assert used["star one"][0] > used["mate two"][0]
    assert WP.stars(["Star One", "Mate Two"], used, TABLE) == {"Star One"}


def test_usage_needs_five_games():
    assert WP.usage(_box(4), "BOS", "2026-12-01", str) == {}


# ---------------------------------------------------------------- the box path: producer source, inputs file, late pass

import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.board_draws import box_sources as BS, producers as PR, store
from prediction_market_bot.nba_engine import availability as AV, board_draws_nba as B, live as L

REPO = Path(__file__).resolve().parents[1]
TIP = datetime(2026, 11, 13, 0, 0, tzinfo=timezone.utc)
MORNING = datetime(2026, 11, 12, 14, 30, tzinfo=timezone.utc)
EVENING = datetime(2026, 11, 12, 22, 0, tzinfo=timezone.utc)
MINUTES = (36.0, 34.0, 32.0, 30.0, 28.0, 26.0, 20.0, 18.0, 16.0)


def _names(team):
    return [f"{team} Player{c}" for c in "abcdefghi"]


class _FC:
    def __init__(self):
        days = ["2026-11-%02d" % i for i in range(1, 11)]
        self.pl = {(t, n): [(d, {"min": m}) for d in days] for t in ("BOS", "NYK") for n, m in zip(_names(t), MINUTES)}
        self.out_lookup = lambda *_a: ()

    def team_means(self, team, date_, parsed, as_of):
        ros = [(m, n, None) for n, m in zip(_names(team), MINUTES)]
        pts = [24.0, 20.0, 17.0, 14.0, 12.0, 10.0, 7.0, 6.0, 5.0]
        return ros, {"points": pts, "rebounds": [5.0] * 9, "assists": [3.0] * 9, "threes": [1.5] * 9}


def _source(tmp_path, monkeypatch, official):
    monkeypatch.syspath_prepend(str(REPO / "scripts"))
    (tmp_path / "box.json").write_text("{}")
    (tmp_path / "games.parquet").write_text("")
    src = BS.NbaBoxSource(str(tmp_path), str(tmp_path))
    fc = _FC()
    ctx = dict(p=V.V2Params(hca=2.0, tbias=0.0, sd_margin=12.0, sd_total=18.0, shift_margin={"d_exp_missing": -20.0},
                            shift_total={"s_exp_missing": -10.0}, platt={}),
               centers=V3.Centers({f: 0.0 for f in (*V4.NAMES, *WP.FACTORS)}),
               tg=pd.DataFrame({"tip_latest": [pd.Timestamp("2026-11-11T03:00:00Z")]}), lg={}, ids={"BOS": 1, "NYK": 2},
               art={"sha256": "a" * 64}, art4={"sha256": "b" * 64}, stamp_through=tmp_path / "games.parquet")
    monkeypatch.setattr(src, "_load", lambda: ctx)
    monkeypatch.setattr(src, "_forecaster", lambda now: fc)
    monkeypatch.setattr(L, "team_rating", lambda *a: None)
    monkeypatch.setattr(L, "game_means", lambda *a: {"mu_poss": 100.0, "ppp_h": 113.0, "ppp_a": 112.0})
    monkeypatch.setattr(V4, "profile_asof", lambda *a: None)
    monkeypatch.setattr(V4, "matchup_x", lambda *a: {f: 0.0 for f in V4.NAMES})
    monkeypatch.setattr(WP, "load_prior", lambda *a: {"rotation": {}, "ratings": {}, "rates": RATES, "family": {}})
    monkeypatch.setattr(WP, "news", lambda rec, snaps, now: {"official": dict(official), "official_at": now,
                                                              "lineup": {"home": None, "away": None}, "lineup_at": None})
    return src


GAME = PR.Game("nba", "26NOV12NYKBOS", "NYK", "BOS", TIP)


def _produce(src, root, as_of):
    inp, model = src.nba(GAME, as_of)
    g = PR.finalize(B.build_game_draws(replace(inp, game_id=GAME.game_key, as_of=as_of, tip_utc=TIP), model), GAME, as_of)
    src.save_late(store.save(root, g), g)
    return g


def _late():
    spec = importlib.util.spec_from_file_location("late", REPO / "scripts" / "run_nba_late_reprice.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_switch_off_never_reaches_who_plays_and_writes_no_inputs_file(tmp_path, monkeypatch):
    monkeypatch.delenv("PM_NBA_WHO_PLAYS", raising=False)
    monkeypatch.delenv(AV.SWITCH, raising=False)
    src = _source(tmp_path, monkeypatch, {"BOS Playera": "Out"})
    monkeypatch.setattr(src, "_who_plays", lambda *a: pytest.fail("called with the switch off"))
    g = _produce(src, tmp_path / "draws", MORNING)
    assert "who_out" not in g.inputs_stamp and not list((tmp_path / "draws").rglob("*.inputs.json"))


def test_late_price_equals_a_full_rebuild_and_names_who_is_out(tmp_path, monkeypatch):
    monkeypatch.setenv("PM_NBA_WHO_PLAYS", "on")
    official = {}
    src = _source(tmp_path, monkeypatch, official)
    root = tmp_path / "draws"
    morning = _produce(src, root, MORNING)
    late = _late()

    assert late.reprice(str(root), EVENING, snaps=object())[0]["status"] == "no_change"

    official["BOS Playera"] = "Out"
    monkeypatch.setattr(WP, "news", lambda rec, snaps, now: {"official": dict(official), "official_at": now,
                                                              "lineup": {"home": None, "away": None}, "lineup_at": None})
    got = late.reprice(str(root), EVENING, snaps=object())[0]
    assert got["status"] == "repriced" and got["moved"][0][:2] == ["BOS", "bos playera"]
    new = store.load(root, GAME.game_key)
    assert got["after"]["margin"] < got["before"]["margin"] and got["after"]["total"] < got["before"]["total"]
    assert "bos playera" in str(new.inputs_stamp["who_out"])

    rebuilt_src = _source(tmp_path, monkeypatch, official)
    inp, model = rebuilt_src.nba(GAME, EVENING)
    full = PR.finalize(B.build_game_draws(replace(inp, seed=morning.seed), model), GAME, EVENING)
    np.testing.assert_array_equal(new.home, full.home)
    np.testing.assert_array_equal(new.away, full.away)
    assert set(new.players) == set(full.players) and not any(k[1] == "BOS Playera" for k in new.players)
    for k, v in full.players.items():
        np.testing.assert_array_equal(new.players[k], v)

    assert late.reprice(str(root), EVENING, snaps=object())[0]["status"] == "repriced"     # rows still owed
    late.rows_written(str(root), [GAME.game_key])
    assert late.reprice(str(root), EVENING, snaps=object())[0]["status"] == "no_change"


def test_a_game_priced_before_any_report_is_repriced_by_a_clean_one(tmp_path, monkeypatch):
    monkeypatch.setenv("PM_NBA_WHO_PLAYS", "on")
    monkeypatch.delenv(AV.SWITCH, raising=False)
    src = _source(tmp_path, monkeypatch, {})
    none = {"official": None, "official_at": None, "lineup": {"home": None, "away": None}, "lineup_at": None}
    monkeypatch.setattr(WP, "news", lambda *a: none)
    root = tmp_path / "draws"
    morning = _produce(src, root, MORNING)
    assert "who_out" not in morning.inputs_stamp
    late = _late()
    assert late.reprice(str(root), EVENING, snaps=object())[0]["status"] == "cannot_price"
    monkeypatch.setattr(WP, "news", lambda *a: dict(none, official={}, official_at=EVENING))
    got = late.reprice(str(root), EVENING, snaps=object())[0]
    assert got["status"] == "repriced" and got["moved"] == []
    assert "who_out" in store.load(root, GAME.game_key).inputs_stamp


@pytest.mark.parametrize("switch", ["on", ""])
def test_w181_1_an_empty_report_folder_is_still_priced_when_the_switch_is_on(tmp_path, monkeypatch, switch):
    real_news = WP.news
    monkeypatch.setenv("PM_NBA_WHO_PLAYS", "on")
    monkeypatch.setenv(WP.NO_REPORT_SWITCH, switch)
    monkeypatch.delenv(AV.SWITCH, raising=False)
    src = _source(tmp_path, monkeypatch, {})
    monkeypatch.setattr(WP, "news", real_news)
    monkeypatch.setattr(BS, "ROOT", tmp_path)                    # data/raw/nba_injury under here holds nothing
    from prediction_market_bot.c1_signal_ingestion import nba_injury_reports as IR
    monkeypatch.setattr(IR.InjurySnapshots, "_slot", lambda self, d, h, ap: None)   # and nothing is published
    g = _produce(src, tmp_path / "draws", MORNING)
    if switch:
        assert g.inputs_stamp["report_state"].startswith(WP.NO_REPORT) and "who_out" in g.inputs_stamp
        assert _late().reprice(str(tmp_path / "draws"), EVENING)[0]["status"] == "cannot_price"   # no news yet: draws kept
    else:
        assert "report_state" not in g.inputs_stamp and "who_out" not in g.inputs_stamp
