"""W178.4: the season-piece join. Off is the board as it was; on with zero weights moves no price; a failing piece adds 0 and says so."""
from __future__ import annotations

import json
import math
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.board_draws.producers import parse_game
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4 as V4, engine_v4_pam as VP
from prediction_market_bot.nba_engine import season_shifts as SS, who_plays as WP

AS_OF = datetime(2026, 12, 21, 14, 30, tzinfo=timezone.utc)
NAMES = ["a one", "b two", "c three", "d four", "e five", "f six", "g seven", "h eight"]


class _Fc:
    pl: dict = {}

    def team_means(self, team, date, parsed, as_of):
        ros = [(30.0, f"{team} {n}", 1) for n in NAMES]
        return ros, {s: [10.0] * len(NAMES) for s in ("points", "rebounds", "assists", "threes")}

    def out_lookup(self, *_a):
        return ()


def _weights(form=(0, 0), stakes=(0, 0), value=(0, 0), rest=(0, 0), credit=(0, 0)):
    got = {"form": form, "stakes": stakes, "value": value, "credit": credit, "rest": rest}
    return json.dumps({"weights": {side: {n: w[i] for n, w in got.items()} for i, side in enumerate(("margin", "total"))}})


def _piece(margin, total):
    return lambda *_a: {"margin": margin, "total": total, "why": "stub"}


@pytest.fixture()
def build(tmp_path, monkeypatch):
    """One NBA game through ``_who_plays`` with stubbed inputs; returns (GameInputs, means, the late record)."""
    (tmp_path / "box.json").write_text("{}")
    monkeypatch.setattr(SS, "WEIGHTS_PATH", tmp_path / "w.json")
    real = SS.COEFFS_PATH
    monkeypatch.setattr(SS, "COEFFS_PATH", tmp_path / "no_coeffs.json")    # the join on one engine; the season file has its own test
    monkeypatch.setattr(WP, "load_prior", lambda: {"rotation": {}, "ratings": {}, "rates": {"Unreported": 1.0, "Out": 0.0}, "family": {}})
    monkeypatch.setattr(WP, "load_share_table", lambda: {"star_usg": 99.0, "star_min": 99.0,
                        "stats": {s: {"drift": 0.0, "k": 0.5, "cells": {}} for s in ("points", "rebounds", "assists", "threes")}})
    monkeypatch.setattr(WP, "moved_on", lambda *_a: set())
    monkeypatch.setattr(WP, "recently_played", lambda *_a: set())
    monkeypatch.setattr(WP, "usage", lambda *_a: {})
    monkeypatch.setattr(WP, "side_rotation", lambda team, *_a: (({f"{team.lower()} {n}": 1 / len(NAMES) for n in NAMES}, "2026-12-19"), "ok"))
    monkeypatch.setattr(BS, "tonight_news", lambda *_a: {"official": {"nobody": "Out"}, "official_at": AS_OF, "lineup": {}, "lineup_at": None})
    monkeypatch.setattr(BS.NbaBoxSource, "_season_shift", lambda self, g, d, a, fc: SS.apply(g.home, g.away, d, a, {}))
    cur = tmp_path / "team_game.parquet"
    ctx = dict(p=V.V2Params(hca=2.0, tbias=0.0, sd_margin=12.0, sd_total=18.0, shift_margin={}, shift_total={}, platt={}),
               centers=V3.Centers({f: 0.0 for f in (*V4.NAMES, *WP.FACTORS)}), art={"sha256": "a" * 64}, art4={"sha256": "b" * 64},
               stamp_through=cur, tg=__import__("pandas").DataFrame({"tip_latest": __import__("pandas").to_datetime([], utc=True)}))

    def run(switch):
        monkeypatch.setenv(SS.SWITCH, switch)
        monkeypatch.setenv(WP.SWITCH, "on")
        src = BS.NbaBoxSource("x", str(tmp_path))
        game = parse_game("nba", "26DEC21LALDEN", None)
        game = replace(game, tip_utc=datetime(2026, 12, 22, 0, 0, tzinfo=timezone.utc))
        row = dict({f: 0.0 for f in VP.V4_NAMES}, mu_poss=100.0, ppp_h=112.0, ppp_a=110.0)
        inp, model = src._who_plays(game, AS_OF, "2026-12-21", _Fc(), ctx, row)
        from prediction_market_bot.nba_engine import board_draws_nba as B
        return inp, B.team_means(model, inp.means)[:2], src.late[game.game_key]

    run.coeffs = real
    return run


def test_off_and_zero_weights_price_the_same_and_only_on_says_why(build, tmp_path, monkeypatch):
    monkeypatch.setattr(SS, "_provider", lambda module: _piece(3.0, 4.0))
    (tmp_path / "w.json").write_text(_weights())
    off, m_off, rec_off = build("")
    on, m_on, rec_on = build("on")
    assert m_on == m_off and (on.home_roster, on.away_roster, on.home_names) == (off.home_roster, off.away_roster, off.home_names)
    assert "season_shifts" not in off.stamps and "season" not in rec_off and "season_margin" not in off.means.row
    assert "form: stub" in rec_on["season"]["why"] and "season_shifts" in on.stamps
    assert {k: v for k, v in on.stamps.items() if k != "season_shifts"} == off.stamps


def test_a_weight_moves_the_price_and_the_residual_line_stays_the_plain_engine(build, tmp_path, monkeypatch):
    monkeypatch.setattr(SS, "_provider", lambda module: _piece(3.0, 4.0))
    (tmp_path / "w.json").write_text(_weights(form=(0.5, 1.5)))
    _, m_off, _ = build("")
    _, m_on, rec = build("on")
    assert m_on[0] - m_off[0] == pytest.approx(1.5) and m_on[1] - m_off[1] == pytest.approx(6.0)   # margin and total weigh apart
    assert rec["row"]["season_margin"] == pytest.approx(1.5)            # carried on the row the late pass re-prices from
    lines = [json.loads(x) for x in (tmp_path / SS.MORNING_NAME).read_text().splitlines()]
    assert lines[-1]["eng_margin"] == pytest.approx(m_off[0], abs=1e-3)


def test_inputs_that_cannot_be_built_add_zero_and_say_so(build, tmp_path, monkeypatch):
    def boom(*_a):
        raise KeyError("box")
    _, m_off, _ = build("")
    monkeypatch.setattr(BS.NbaBoxSource, "_season_shift", boom)
    _, m_on, rec = build("on")
    assert m_on == m_off and "inputs not built, adds 0 (KeyError" in rec["season"]["why"]


def test_a_missing_raising_or_non_number_piece_adds_zero_and_is_named(tmp_path, monkeypatch):
    (tmp_path / "w.json").write_text(_weights((1, 1), (1, 1), (1, 1)))

    def provider(module):
        if module.endswith("team_form"):
            raise ModuleNotFoundError(module)
        return _piece(float("nan"), 0.0) if module.endswith("season_stakes") else _piece(2.0, 1.0)

    monkeypatch.setattr(SS, "_provider", provider)
    got = SS.apply("LAL", "DEN", "2026-12-21", AS_OF, {}, tmp_path / "w.json")
    assert (got["margin"], got["total"]) == (2.0, 1.0)
    assert "form: failed, adds 0 (ModuleNotFoundError)" in got["why"] and "stakes: failed, adds 0 (ValueError)" in got["why"]


def test_unreadable_weights_are_all_zero_and_said(tmp_path, monkeypatch):
    monkeypatch.setattr(SS, "_provider", lambda module: _piece(2.0, 1.0))
    got = SS.apply("LAL", "DEN", "2026-12-21", AS_OF, {}, tmp_path / "absent.json")
    assert (got["margin"], got["total"]) == (0.0, 0.0) and "weights unreadable" in got["why"]


def test_committed_weights_are_the_joint_fit():
    weights, why = SS.load_weights()                                    # 12_EXPLORATORY/nba_price_179/weights.py
    assert not why and weights == {"form": (0.842, 1.005), "stakes": (0.831, 0.0), "value": (0.0, 0.0), "credit": (0.0, 0.0),
                               "rest": (1.0, 0.0)}


def test_the_season_coefficients_load_only_when_switched_on(build, tmp_path, monkeypatch):
    monkeypatch.setattr(SS, "COEFFS_PATH", build.coeffs)
    params, centers, sha = SS.load_coeffs()
    assert all(math.isfinite(v) for v in (params["hca"], params["tbias"], *centers.values()))
    monkeypatch.setattr(SS, "_provider", lambda module: _piece(0.0, 0.0))
    (tmp_path / "w.json").write_text(_weights())
    _, _, rec_off = build("")
    _, _, rec_on = build("on")
    assert rec_on["params"] == params and rec_on["centers"] == centers and rec_off["params"] != params
    assert sha[:12] in rec_on["stamps"]["v3_v4_frozen"][0]
    bad = json.loads(SS.COEFFS_PATH.read_text())
    bad["params"]["hca"] += 0.1
    (tmp_path / "bad.json").write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        SS.load_coeffs(tmp_path / "bad.json")
    monkeypatch.setattr(SS, "COEFFS_PATH", tmp_path / "bad.json")
    _, _, rec = build("on")
    assert rec["params"] == rec_off["params"] and "season coefficients not loaded" in rec["season"]["why"]


def test_form_reads_the_news_column_where_the_file_has_one(tmp_path):
    (tmp_path / "r.csv").write_text("game_id,date,home,away,eng_margin,eng_total,margin,total,eng_margin_news,eng_total_news\n"
                                    "g1,2026-12-01,LAL,DEN,1,220,5,230,3,218\ng2,2026-12-02,BOS,NYK,1,220,5,230,,\n")
    rows = SS.residuals("2026-12-30", None, tmp_path / "r.csv", tmp_path / "none.jsonl")
    assert [(r["eng_margin"], r["eng_total"]) for r in rows] == [(3.0, 218.0), (1.0, 220.0)]


def test_residuals_join_the_committed_file_and_later_lines(tmp_path):
    (tmp_path / "r.csv").write_text("game_id,date,home,away,eng_margin,eng_total,margin,total\ng1,2026-12-01,LAL,DEN,1,220,5,230\n")
    for margin in (2.0, 3.0):                                            # the last line for a game wins
        SS.record_morning(dict(date="2026-12-24", home="BOS", away="NYK", eng_margin=margin, eng_total=210.0), tmp_path / "m.jsonl")
    finals = {("2026-12-24", "NYK", "BOS"): (-4, 219)}
    rows = SS.residuals("2026-12-30", finals, tmp_path / "r.csv", tmp_path / "m.jsonl")
    assert [(r["date"], r["eng_margin"], r["margin"]) for r in rows] == [("2026-12-01", 1.0, 5.0), ("2026-12-24", 3.0, -4.0)]
    assert SS.residuals("2026-12-24", finals, tmp_path / "r.csv", tmp_path / "m.jsonl") == rows[:1]


def test_the_nightly_score_reads_the_saved_inputs_back(build, tmp_path, monkeypatch):
    """The record the producer saves is what the score prices from: plain, who plays, each piece at its weight, and ours."""
    import engine_vs_kalshi_nightly as N
    monkeypatch.setattr(SS, "_provider", lambda module: _piece(3.0, 4.0))
    (tmp_path / "w.json").write_text(_weights(form=(0.5, 0.5)))
    _inp, means, rec = build("on")
    (tmp_path / "nba").mkdir()
    (tmp_path / "nba" / "26DEC21LALDEN.inputs.json").write_text(json.dumps(rec))
    _p, got, meta = N.Saved(tmp_path, tmp_path)("2026-12-21", "LAL", "DEN", AS_OF)
    assert meta["who_plays"] and got["ours"] == pytest.approx(means)
    assert got["ours"] == pytest.approx((got["who"][0] + 1.5, got["who"][1] + 2.0))
    assert got["+form"] == pytest.approx(got["ours"])
    assert got["+stakes"] == pytest.approx(got["who"]) and got["plain"] == pytest.approx(got["who"])  # nobody in the rotation is out


def test_the_shipped_residual_file_is_there_and_reads_the_news_columns():
    """W179.1: a path that names no file reads as no form at all, silently."""
    rows = SS.residuals("2099-01-01", {})
    assert SS.RESIDUALS_PATH.is_file() and len(rows) > 300
    assert any(abs(r["eng_margin"] - float(r["eng_margin_news"])) < 1e-9 for r in rows if r.get("eng_margin_news"))


def test_the_rest_term_reads_the_night_before_and_nothing_else():
    games = {"1": dict(date="2027-01-05", home="BOS", away="NYK"), "2": dict(date="2027-01-04", home="MIA", away="DEN")}
    at = lambda h, a, d="2027-01-06": SS.shift(h, a, d, None, dict(games=games))["margin"]
    assert at("BOS", "DEN") == -2.293 and at("DEN", "NYK") == 2.473           # home tired, then away tired
    assert at("BOS", "NYK") == pytest.approx(0.18) and at("MIA", "DEN") == 0.0
    assert SS.shift("BOS", "NYK", "2027-01-06", None, {})["margin"] == 0.0
