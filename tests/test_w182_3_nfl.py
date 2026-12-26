"""W182.3: the NFL price at our margin (PM_NFL_OWN_CENTRE) and the corrected starters (PM_NFL_STARTER_FIX). Both OFF by default. No network."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.board_draws import own_centre as OC
from prediction_market_bot.board_draws import producers as PR
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.decision_trees.router import Evidence, Skill
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours
from prediction_market_bot.nfl_engine import draws_adapter as DA
from prediction_market_bot.nfl_engine import game_rating as GR
from prediction_market_bot.nfl_engine import passer as P

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_engine_arm_orders as ARM  # noqa: E402
import run_props_shape_orders as SHAPE  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_nfl_v3_players import ASOF, N, SEED, StandInDraws, cond, roster  # noqa: E402

GAME = "26DEC20ATLMIN"
NOW = "2026-12-20T15:00:00Z"


def _adapter():
    return DA.nfl_game_draws(cond(wind_mph=5, temp_f=60, precip_mm=0), 3.0, 45.0, "MIN", "ATL", roster(), GAME, ASOF, n=N, seed=SEED,
                             contract_cls=StandInDraws)


def _draws(margin="6.000", n=20000):
    r = np.random.default_rng(5)
    z = r.standard_normal(n)
    home = np.clip(np.rint(23 + 6 * z + 8 * r.standard_normal(n)), 0, None).astype(np.int16)
    away = np.clip(np.rint(20 + 6 * z + 8 * r.standard_normal(n)), 0, None).astype(np.int16)
    yds = np.clip(np.rint(240 + 40 * z + 50 * r.standard_normal(n)), 0, None).astype(np.int16)
    stamps = {"market_anchor": "line=3;total=43;tilt_a=0.00000;tilt_b=0.00000"}
    if margin is not None:
        stamps[OC.STAMP_MARGIN] = margin
    return GameDraws(home, away, {("home", "p1", "PASSYDS"): yds}, None, 5, "m", "nfl", GAME, NOW, stamps)


def test_reweight_moves_the_margin_keeps_the_total_and_counts_games():
    d = _draws()
    m = d.home.astype(int) - d.away
    t = d.home.astype(int) + d.away
    near = OC.reweight(d, 4.0, 43.0)
    far = OC.reweight(d, 20.0, 43.0)

    def med(x, w):
        o = np.argsort(x, kind="stable")
        return x[o][np.searchsorted(np.cumsum(w[o]), 0.5)]

    assert abs(med(m, near["w"]) - 4.0) <= 1.0 and abs(med(t, near["w"]) - 43.0) <= 1.0
    assert abs(near["w"].sum() - 1.0) < 1e-9 and 0 < far["ess"] < near["ess"] <= d.n


def _ev():
    return Evidence(skill={("NFL", "KXNFLSPREAD"): Skill(0.3, 0.1, 500)})


def _board_row(tk, mt, mid=0.5):
    return {"sport": "NFL", "market_type": mt, "band": "T3", "market_ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "yes_bid": mid - 0.01,
            "yes_ask": mid + 0.01, "half_spread": 0.01, "p_yes": mid, "horizon_hours_to_start": 8.0}


ROWS = [_board_row(f"KXNFLGAME-{GAME}-MIN", "NFL_MONEYLINE"), _board_row(f"KXNFLSPREAD-{GAME}-MIN3", "NFL_SPREAD")]


def _run(tmp_path, name, draws):
    led = tmp_path / name / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"
    C.run(ROWS, lambda gk: draws, _ev(), tier_for=lambda r: tier_for_hours(r.get("horizon_hours_to_start")), now_iso=NOW,
          append=C.append_jsonl(str(led)), force=True)
    return led


def test_off_writes_nothing_and_both_order_jobs_see_the_same_rows_on(tmp_path, monkeypatch):
    own = tmp_path / "own" / "BOARD_OWN_CENTRE.jsonl"
    monkeypatch.setattr(OC, "ROOT", tmp_path / "own_root")
    monkeypatch.delenv(OC.SWITCH, raising=False)
    off = _run(tmp_path, "off", _draws())
    assert not (tmp_path / "own_root").exists()
    monkeypatch.setenv(OC.SWITCH, "1")
    on = _run(tmp_path, "on", _draws())
    assert off.read_bytes() == on.read_bytes()
    now = datetime(2026, 12, 20, 15, 1, tzinfo=timezone.utc)
    assert list(ARM.recent_rows(off.parent, now, 10)) == list(ARM.recent_rows(on.parent, now, 10))
    assert SHAPE.recent_rows(off, now, 10) == SHAPE.recent_rows(on, now, 10)
    got = [json.loads(x) for x in (tmp_path / "own_root" / OC.LEDGER).read_text().splitlines()]
    assert got[-1]["status"] == "run" and got[-1]["rows"] == len(got) - 1 == 2
    assert all(r["orders"] is False and r["kelly_fraction"] == 0 for r in got)
    assert got[0]["own_p"] > got[0]["games_p"]                                    # our margin 6 sits above the games' own centre
    assert not own.exists()


def test_no_rating_gives_no_row_and_is_counted(tmp_path, monkeypatch):
    monkeypatch.setenv(OC.SWITCH, "1")
    rows = [{"ticker": f"KXNFLGAME-{GAME}-MIN", "game_key": "nfl:" + GAME, "sport": "NFL"}]
    counts = OC.side_log(rows, lambda gk: _draws(margin=None), NOW, path=str(tmp_path / "o.jsonl"))
    assert counts["no_rating"] == 1 and counts["rows"] == 0
    assert json.loads((tmp_path / "o.jsonl").read_text())["no_rating"] == 1


def test_a_failure_never_reaches_the_run(tmp_path, monkeypatch):
    monkeypatch.setenv(OC.SWITCH, "1")

    def boom(gk):
        raise RuntimeError("x")

    counts = OC.side_log([{"ticker": f"KXNFLGAME-{GAME}-MIN", "game_key": "nfl:" + GAME}], boom, NOW, path=str(tmp_path / "o.jsonl"))
    assert counts["failed"] == 1


def test_corrected_starters_off_is_identical_and_on_replaces_only_the_listed_name(tmp_path, monkeypatch):
    """GG-2191: PM_NFL_STARTER_FIX hands back the same table when off; on, it changes a starter only where the listed id still stands."""
    games = pd.DataFrame({"game_id": ["g1", "g2"], "home_team": ["MIN", "BUF"], "away_team": ["ATL", "NE"],
                          "home_qb_id": ["listed", "other"], "away_qb_id": ["a1", "a2"]})
    path = tmp_path / "fix.csv"
    path.write_text("game_id,team,listed_id,true_id\ng1,MIN,listed,true\ng2,BUF,listed,true\n")
    monkeypatch.delenv(P.STARTER_SWITCH, raising=False)
    assert P.corrected_starters(games, str, path) is games
    monkeypatch.setenv(P.STARTER_SWITCH, "1")
    out = P.corrected_starters(games, str, path)
    assert list(out.home_qb_id) == ["true", "other"] and list(out.away_qb_id) == ["a1", "a2"]
    assert list(games.home_qb_id) == ["listed", "other"]
    with pytest.raises(FileNotFoundError):
        P.corrected_starters(games, str, tmp_path / "missing.csv")


def test_copied_tilt_equals_board_v2():
    from prediction_market_bot.nfl_engine import board_v2
    r = np.random.default_rng(3)
    m, t = r.integers(-30, 31, 400).astype(float), r.integers(17, 80, 400).astype(float)
    w = r.random(400)
    w /= w.sum()
    ours, theirs = OC._tilt(w, m, t, 4.3, 46.5), board_v2._tilt(w, m, t, 4.3, 46.5)
    assert np.allclose(ours[0], theirs[0]) and ours[1:] == pytest.approx(theirs[1:])


def test_playoff_draws_reweighted_have_no_tie_and_a_neutral_site_has_no_home_edge():
    d = PR._no_tie(_draws())
    rw = OC.reweight(d, 3.0, 43.0)
    assert not (d.home == d.away).any() and abs(rw["w"].sum() - 1.0) < 1e-9
    state = {"off": {"A": 0.0, "B": 0.0}, "def": {"A": 0.0, "B": 0.0}, "qb": {}, "mu": 22.0, "hfa": 2.0}
    game = {"home": "A", "away": "B"}
    assert GR.rate(state, game)["margin"] == 2.0 and GR.rate(state, {**game, "neutral": True})["margin"] == 0.0
