"""W166.1: the route table on the box path: the runner's prop-shape hook, the game-anchor base of an engine_rung row, and the NBA reproduction."""
import glob
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from prediction_market_bot.board_draws import anchor as A, challenger as C, legs as L, price as P, prop_shapes as PS, quotes as Q, store  # noqa: E402
from prediction_market_bot.board_draws.contract import GameDraws  # noqa: E402

TS = "2026-12-18T20:00:00Z"
GAME = "26DEC18NYGPHI"


def _draws(n=6000, seed=11):
    rng = np.random.default_rng(seed)
    home, away = rng.poisson(24, n), rng.poisson(21, n)
    x = np.floor(rng.gamma(2.5, 14.0, n) * np.exp(0.04 * (home + away - 45)))             # the player's yards ride the game total (so the game anchor moves them)
    return GameDraws(game_id=f"nfl:{GAME}", sport="nfl", model_id="t", seed=seed, n=n, as_of=TS, home=home, away=away,
                     players={("away", "JDANIELS", "RECYDS"): x}, periods=None, inputs_stamp={})


def _ladder(rungs=((20, 0.78, 0.82), (40, 0.46, 0.50), (60, 0.22, 0.26), (80, 0.08, 0.12))):
    return [Q.Quote(f"KXNFLRECYDS-{GAME}-NYGJDANIELS12-{n}", b, a, TS, None, "test") for n, b, a in rungs]


def _game_quotes(g, shift=0.05):
    """A game-total quote band centred ``shift`` away from the raw engine's own P(total >= 45), so the game anchor really tilts (and stays feasible)."""
    p = float(np.mean((np.asarray(g.home) + np.asarray(g.away)) >= 45))
    m = min(max(p + shift, 0.2), 0.8)
    return [Q.Quote(f"KXNFLTOTAL-{GAME}-45", m - 0.01, m + 0.01, TS, None, "test")]


def test_engine_rung_in_the_hook_starts_from_the_game_anchor_weights():
    g = _draws()
    qs = _ladder() + _game_quotes(g)
    fn = PS.prop_shape_fn_from(lambda gk, ts: qs, on=True)
    leg = L.parse_ticker(qs[1].ticker)
    r = fn(g, leg, TS)
    ar = A.anchor(g, qs, decision_ts=TS, ess_floor=0.1 * g.n, max_age_s=2700, player_rungs=False)
    assert ar.status == "ok" and not np.allclose(ar.w, 1.0 / g.n)                               # the game anchor really tilted the draws
    assert r["shape"] == "engine_rung" and r["status"] == "ok" and r["base"] == "game_anchor:ok" and r["route_status"] == "routed"
    x = g.players[("away", "JDANIELS", "RECYDS")]
    ind = x >= 40
    p0 = float((ar.w * ind).sum())
    w1 = np.where(ind, ar.w * 0.48 / p0, ar.w * 0.52 / (1 - p0))
    for q in qs[:4]:
        assert r["prices"][q.ticker] == pytest.approx(float((w1 * (x >= L.parse_ticker(q.ticker).line)).sum()), abs=1e-9)
    assert r["p"] == r["prices"][qs[1].ticker]
    uni = PS.price_prop_ladder(g, "nfl", "RECYDS", [q.ticker for q in qs[:4]], qs, decision_ts=TS)    # without the base the answer differs (the base is not a no-op)
    assert max(abs(uni["prices"][q.ticker] - r["prices"][q.ticker]) for q in qs[:4]) > 1e-3


def test_hook_off_returns_none_and_a_generic_row_has_no_base():
    g = _draws()
    qs = _ladder()
    assert PS.prop_shape_fn_from(lambda gk, ts: qs, on=False)(g, L.parse_ticker(qs[1].ticker), TS) is None
    nhl = [Q.Quote(f"KXNHLGOAL-{GAME}-NYGJDANIELS12-{n}", b, a, TS, None, "test") for n, b, a in ((1, 0.2, 0.24), (2, 0.04, 0.06))]
    r = PS.prop_shape_fn_from(lambda gk, ts: nhl, on=True)(None, L.parse_ticker(nhl[0].ticker), TS)
    assert r["shape"] == "poisson" and r["base"] is None and r["route_status"] == "routed"


def test_a_failed_game_anchor_gives_a_uniform_base_and_says_so(monkeypatch):
    g = _draws()
    qs = _ladder() + _game_quotes(g)
    uni = PS.price_prop_ladder(g, "nfl", "RECYDS", [q.ticker for q in qs[:4]], qs, decision_ts=TS)

    real = A.anchor

    def flaky(*a, **k):
        if not k.get("player_rungs"):
            raise RuntimeError("anchor down")                      # only the game-lines anchor fails; the point-quote tilt still works
        return real(*a, **k)
    monkeypatch.setattr(A, "anchor", flaky)
    r = PS.prop_shape_fn_from(lambda gk, ts: qs, on=True)(g, L.parse_ticker(qs[1].ticker), TS)
    assert r["base"] == "game_anchor:error:RuntimeError" and r["shape"] == "engine_rung" and r["status"] == "ok"
    for q in qs[:4]:                                                # a uniform base: exactly the 163.2 form
        assert r["prices"][q.ticker] == pytest.approx(uni["prices"][q.ticker], abs=1e-9)


def _runner():
    spec = importlib.util.spec_from_file_location("run_board_challenger_w166_1", Path(ROOT) / "scripts" / "run_board_challenger.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FakeAnchor:
    tickers_by_game: dict = {}

    def __call__(self, draws, game_key, decision_ts):
        return None


def test_the_runner_reports_prop_rows_by_sport_stat_shape_and_route(tmp_path, monkeypatch, capsys):
    RB = _runner()
    g = _draws()
    store.save(str(tmp_path / "draws"), g)
    qs = _ladder() + _game_quotes(g)
    mk = tmp_path / "markets.json"
    mk.write_text(json.dumps([{"ticker": q.ticker, "event_ticker": q.ticker.rsplit("-", 2)[0] + "-" + GAME, "yes_bid": q.yes_bid, "yes_ask": q.yes_ask} for q in qs]))
    monkeypatch.setenv(C.SWITCH, "on")
    monkeypatch.setattr(RB, "make_anchor_fn", lambda root: _FakeAnchor())
    monkeypatch.setattr(Q, "quotes_at", lambda tickers, ts, max_age_s, root: qs)
    argv = ["--board", "--sport", "nfl", "--draws-root", str(tmp_path / "draws"), "--markets", str(mk), "--out", str(tmp_path / "off.jsonl")]
    monkeypatch.delenv(PS.SWITCH, raising=False)
    assert RB.main(argv) == 0
    off = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert off["prop_shapes"] == "off" and off["prop_rows"] == {} and off["prop_status"] == {}
    assert all(json.loads(l)["prop_shape"] is None for l in (tmp_path / "off.jsonl").read_text().splitlines())
    monkeypatch.setenv(PS.SWITCH, "on")
    argv[-1] = str(tmp_path / "on.jsonl")
    assert RB.main(argv) == 0
    on = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert on["prop_shapes"] == "on" and on["prop_rows"] == {"nfl|RECYDS|engine_rung|routed": 4} and on["prop_status"] == {"ok": 4}
    rows = [json.loads(l) for l in (tmp_path / "on.jsonl").read_text().splitlines()]
    props = [r for r in rows if r["prop_shape"]]
    assert len(props) == 4 and {r["prop_shape_evidence"] for r in props} == {"W163.2 n=30g"} and all(r["orders"] is False and r["kelly_fraction"] == 0 for r in rows)
    assert all(r["engine_route_basis"] == "prop_shape" for r in props)
    game_row = [r for r in rows if r["ticker"].startswith("KXNFLTOTAL")][0]
    assert game_row["prop_shape"] is None and game_row["prop_shape_route"] is None        # a game line is not a prop


# ---------------------------------------------------------------------------------------------------------------- reproduction of 165.4 (NBA)
def _nba_cache():
    for p in (os.environ.get("PM_W165_4_CACHE"), os.path.join(ROOT, "12_EXPLORATORY", "nba_props_shape", "out"),
              os.path.join(ROOT, "..", "PM-worktrees", "20261219T045247Z-w165-4-big-lock", "12_EXPLORATORY", "nba_props_shape", "out"),
              "/Users/earlignacio/Documents/Claude/Projects/PM-worktrees/20261219T045247Z-w165-4-big-lock/12_EXPLORATORY/nba_props_shape/out"):
        if p and glob.glob(os.path.join(p, "nba_*of*.jsonl")) and os.path.exists(os.path.join(p, "inputs.pkl")):
            return p
    return None


EXPLORATORY_NAMES = ("ppl", "base_run", "score", "shape", "engine", "nba_inputs", "collect", "reproduce_163_2", "reproduce_165_4_nba")


def _purge():
    """163.2's and 165.4's exploratory folders reuse the module names ppl / shape / score / engine: drop them so each reproduction imports its own."""
    for n in EXPLORATORY_NAMES:
        sys.modules.pop(n, None)
    for p in [q for q in sys.path if q.endswith(("nfl_props_shape", "nba_props_shape"))]:
        sys.path.remove(p)


@pytest.fixture(scope="module")
def nba_repro():
    d = _nba_cache()
    if d is None:
        pytest.skip("165.4's cached ladders and inputs.pkl are not on this machine; set PM_W165_4_CACHE")
    _purge()
    try:
        sys.path.insert(0, os.path.join(ROOT, "12_EXPLORATORY", "prop_shapes"))
        import reproduce_165_4_nba as R
    except Exception as e:  # noqa: BLE001  (165.4's modules need the NBA engine inputs)
        _purge()
        pytest.skip(f"165.4 harness not importable here: {type(e).__name__}: {e}")
    yield R, d
    _purge()


def test_reproduces_165_4_nba_rebounds_engine_rung_column_on_two_games(nba_repro):
    R, d = nba_repro
    rows, cnt, _ = R.compare(d, ("rebounds",), games=2)
    assert len(rows) > 20 and {r["shape"] for r in rows} == {"engine_rung"} and {r["status"] for r in rows} == {"ok"}
    assert max(abs(r["p"] - r["ref"]) for r in rows) < 1e-9


def test_full_nba_reproduction_result_is_checked_in_and_matches_the_165_4_json():
    d = json.load(open(os.path.join(ROOT, "12_EXPLORATORY", "prop_shapes", "result_w166_1_nba_reproduce.json")))
    from test_w165_5_prop_shapes import digest_before_w175_1
    assert d["table_digest"] == digest_before_w175_1()
    reb = d["rebounds_engine_rung"]
    assert (reb["rows"], reb["games"], reb["priced"]) == (486, 42, 486) and reb["max_abs_diff"] < 1e-9 and reb["n_over_1e_5"] == 0
    assert reb["logloss_selector"] == pytest.approx(reb["json_165_4"]["logloss_engine_rung"], abs=1e-9)
    assert reb["shapes"] == {"engine_rung": 486}
    for stat, r in d["by_stat_selector_vs_165_4_route_column"].items():                       # the generic rows equal 165.4's ``better`` column
        assert r["priced"] == r["rows"] and r["n_over_1e_5"] == 0 and r["max_abs_diff"] < 1e-6, stat
