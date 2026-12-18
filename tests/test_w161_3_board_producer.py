"""W161.3: the producer (board_draws/producers.py), the evening script, store retention, challenger ledger v2 and board mode.

Applies when: draws are produced for a slate and read by the challenger. Does not apply to: the box loaders in board_draws/box_sources.py (their first
run is the box measurement; nothing here touches the box, the network or a ledger)."""
import dataclasses
import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as PR_
from prediction_market_bot.board_draws import producers as P
from prediction_market_bot.board_draws import store
from prediction_market_bot.decision_trees.router import Evidence
from prediction_market_bot.nba_engine import board_draws_nba as B
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4 as V4, joint as J
from prediction_market_bot.nhl_engine.model import Fitted

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import board_draws_produce as BDP  # noqa: E402

UTC = timezone.utc
AS_OF = datetime(2026, 12, 17, 22, 0, tzinfo=UTC)
TIP = AS_OF + timedelta(hours=3)


# ------------------------------------------------------------------ fakes (no box, no network)
PARAMS = V.V2Params(hca=2.0, tbias=0.0, sd_margin=13.0, sd_total=19.0, shift_margin={"d_mix": 5.0}, shift_total={"s_pace": 40.0})
CEN = V3.Centers({f: 0.0 for f in V4.NAMES})
ROW = dict(mu_poss=99.0, ppp_h=116.0, ppp_a=113.0, d_mix=0.01, s_mix=0.0, d_perim=0.02, s_perim=0.01, d_int=0.0, s_int=0.03, s_pace=0.002)


def _roster(scale=1.0):
    pts = (24.0, 18.0, 15.0, 13.0, 11.0, 9.0, 7.0, 5.0)
    mpg = (34.0, 32.0, 30.0, 28.0, 25.0, 22.0, 18.0, 14.0)
    mu = {"points": [p * scale for p in pts], "rebounds": [5.0, 7.0, 4.0, 6.0, 3.0, 4.0, 3.0, 2.0], "assists": [6.0, 3.0, 2.0, 4.0, 1.5, 1.0, 1.0, 0.5],
          "threes": [3.0, 1.5, 1.0, 1.2, 1.5, 0.8, 0.6, 0.4]}
    return J.JointRoster(tuple(f"p{i}" for i in range(8)), list(mpg), mu, 0.0)


H_NAMES = ("Jayson Tatum", "Jaylen Brown", "Derrick White", "Al Horford", "Payton Pritchard", "Sam Hauser", "Luke Kornet", "Xavier Tillman")
A_NAMES = ("Karl Towns", "Jalen Brunson", "Mikal Bridges", "OG Anunoby", "Josh Hart", "Mitchell Robinson", "Miles McBride", "Cam Payne")


class FakeSource:
    """Stands in for box_sources: the three sports' inputs, stamped before ``as_of`` unless a test says otherwise."""

    def __init__(self, stamp_after=False, tip=TIP):
        self.stamp_after, self.tip = stamp_after, tip
        self.calls = []

    def tip_for(self, game):
        return self.tip

    def _t(self):
        return AS_OF + timedelta(hours=1) if self.stamp_after else AS_OF - timedelta(hours=2)

    def nba(self, game, as_of):
        self.calls.append(("nba", game.game_key))
        st = {"team_ratings": ("store", self._t()), "rotation": ("box.json", AS_OF - timedelta(hours=2))}
        inp = B.GameInputs(game.game_key, game.tip_utc, as_of, B.MeansInput(ROW, {}, "no_pam_artifact"), _roster(), _roster(0.95), H_NAMES, A_NAMES, st)
        return inp, B.MeansModel(PARAMS, CEN, None, n_draws=2000)

    def nhl(self, game, as_of):
        self.calls.append(("nhl", game.game_key))
        row = pd.DataFrame([dict(game_id=1, sec5_h=3000.0, f5_h=2.4, f5_a=2.2, a5_h=2.2, a5_a=2.4, lg_f5_h=2.3, ppt_h=300.0, ppt_a=300.0, sht_h=300.0,
                                 sht_a=300.0, pp_h=7.0, pp_a=6.5, pk_h=6.5, pk_a=7.0, lg_pp_h=6.8, rest_h=2.0, rest_a=2.0, gs_h=0.0, gs_a=0.0)])
        fit = Fitted(coef=np.array([0.0, 1.0, 0.05, -0.05, 0.03, 0.0, -2.0]), k=40.0, p_home_ot=0.53, tie_odds=1.1)
        return {"fit": fit, "row": row, "features_as_of": self._t()}

    def nfl(self, game, as_of):
        self.calls.append(("nfl", game.game_key))
        nfl_t = _nfl_tests()
        return {"cond": nfl_t.cond(wind_mph=5, temp_f=60, precip_mm=0), "line": 3.0, "total": 45.0, "home": "MIN", "away": "ATL", "roster": nfl_t.roster(),
                "stamps": {"ladder_quotes": f"price_archive @ {(AS_OF - timedelta(minutes=20)).strftime('%Y-%m-%dT%H:%M:%SZ')}"}}


def _nfl_tests():
    spec = importlib.util.spec_from_file_location("nfl_v3_players_fx", ROOT / "tests" / "test_nfl_v3_players.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def game(sport="nba", event="26DEC18BOSNYK", tip=TIP, away=None, home=None):
    away, home = away or event[7:10], home or event[10:13]
    return P.Game(sport, event, away, home, tip)


# ------------------------------------------------------------------ seeds, stamps, point in time
def test_seed_is_a_function_of_game_and_as_of_only():
    a = P.derive_seed("nba:26DEC18BOSNYK", AS_OF)
    assert a == P.derive_seed("nba:26DEC18BOSNYK", AS_OF.isoformat()) == P.derive_seed("nba:26DEC18BOSNYK", "2026-12-17T22:00:00Z")
    assert a != P.derive_seed("nba:26DEC18BOSNYK", AS_OF + timedelta(minutes=1)) and a != P.derive_seed("nba:26DEC18LALDEN", AS_OF)
    assert a != P.derive_seed("nba:26DEC18BOSNYK", AS_OF, "other")


@pytest.mark.parametrize("sport,ev", [("nba", "26DEC18BOSNYK"), ("nhl", "26DEC18TORCOL"), ("nfl", "26DEC21ATLMIN")])
def test_every_producer_keys_the_store_and_is_reproducible(sport, ev):
    g1 = P.produce(game(sport, ev), AS_OF, source=FakeSource(), n_draws=2000)
    g2 = P.produce(game(sport, ev), AS_OF, source=FakeSource(), n_draws=2000)
    assert g1.game_id == f"{sport}:{ev}" and g1.sport == sport and g1.as_of == "2026-12-17T22:00:00Z" and g1.inputs_stamp["joint_version"] == "base"
    assert np.array_equal(g1.home, g2.home) and np.array_equal(g1.away, g2.away)
    assert all(np.array_equal(g1.players[k], g2.players[k]) for k in g1.players)
    assert g1.n == 2000 and g1.home.dtype.kind == "i" and g1.home.itemsize <= 2
    assert (np.asarray(g1.home) >= 0).all()


def test_shrink_is_lossless_and_only_touches_ints():
    a = np.array([0, 5, 130, -4])
    assert P.shrink(a).dtype == np.int16 and np.array_equal(P.shrink(a), a)
    assert P.shrink(np.array([0, 3])).dtype == np.int8 and P.shrink(np.array([1.5, 2.0])).dtype.kind == "f"


def test_as_of_must_precede_the_tip_and_inputs_may_not_postdate_as_of():
    with pytest.raises(P.ProducerSkip) as e:
        P.produce(game(tip=AS_OF), AS_OF, source=FakeSource())
    assert e.value.reason == "as_of_not_pre_game"
    with pytest.raises(P.ProducerSkip) as e:
        P.produce(game(tip=None), AS_OF, source=FakeSource())
    assert e.value.reason == "no_tip"
    with pytest.raises(P.LookaheadError):                     # an input stamped one hour AFTER as_of
        P.produce(game(), AS_OF, source=FakeSource(stamp_after=True))
    with pytest.raises(P.LookaheadError):                     # the NHL feature stamp (features_as_of after as_of) is refused by the emitter, re-raised as a skip
        P.produce(game("nhl", "26DEC18TORCOL"), AS_OF, source=FakeSource(stamp_after=True))


def test_joint_version_base_is_the_default_layer_and_an_unknown_id_is_refused_not_priced_on_base():
    base = P.produce(game(), AS_OF, source=FakeSource(), n_draws=1000)
    same = P.produce(game(), AS_OF, source=FakeSource(), n_draws=1000, joint_version="base")
    assert all(np.array_equal(base.players[k], same.players[k]) for k in base.players)
    for sp, ev in (("nba", "26DEC18BOSNYK"), ("nhl", "26DEC18TORCOL"), ("nfl", "26DEC21ATLMIN")):
        with pytest.raises(P.UnsupportedJointVersion):
            P.produce(game(sp, ev), AS_OF, source=FakeSource(), n_draws=500, joint_version="corr_v2")


def test_mlb_is_registered_and_idle():
    assert "mlb" in P.PRODUCERS
    with pytest.raises(P.ProducerSkip) as e:
        P.produce(game("mlb", "26DEC18BOSNYK"), AS_OF, source=FakeSource())
    assert e.value.reason == "idle"


def test_parse_game_splits_teams_and_refuses_junk():
    g = P.parse_game("nfl", "KXNFLGAME-26DEC21NEKC")
    assert (g.away, g.home, g.game_key) == ("NE", "KC", "nfl:26DEC21NEKC")
    with pytest.raises(P.ProducerSkip):
        P.parse_game("nba", "KXNBAGAME-NOTANEVENT")


# ------------------------------------------------------------------ the NHL stretch: team totals and periods, end to end in board mode
def test_nhl_period_and_team_total_families_end_to_end_in_board_mode(tmp_path, monkeypatch):
    monkeypatch.setenv(C.SWITCH, "on")
    ev = "26DEC18TORCOL"
    g = P.produce(game("nhl", ev), AS_OF, source=FakeSource(), n_draws=20000)
    assert set(g.periods) == {"1P", "2P", "3P", "OT"}
    root = str(tmp_path / "draws")
    store.save(root, g)
    markets = [{"ticker": t, "event_ticker": t.rsplit("-", 1)[0], "yes_bid": 0.40, "yes_ask": 0.44} for t in (
        f"KXNHLTEAMTOTAL-{ev}-TOR2", f"KXNHLTEAMTOTAL-{ev}-COL3", f"KXNHL1PTOTAL-{ev}-2", f"KXNHL2PTOTAL-{ev}-1", f"KXNHLTOTAL-{ev}-6",
        f"KXNHLSPREAD-{ev}-TOR2", f"KXNHLGAME-{ev}-TOR", f"KXNHL1PSPREAD-{ev}-TOR1", f"KXNHLPROPFOO-{ev}-TOR")]
    rows, stats = C.board_rows(markets)
    assert stats["rows"] == len(rows) >= 7 and stats["unpriced"]                       # the unparseable series is counted, not logged
    out = C.run(rows, lambda gk: store.load(root, gk), Evidence(ride=None, leaf_map=None), tier_for=lambda r: None, now_iso="2026-12-17T22:00:00Z",
                append=lambda r: None, row_source="board")
    by = {r["ticker"]: r for r in out}
    for t in (f"KXNHLTEAMTOTAL-{ev}-TOR2", f"KXNHL1PTOTAL-{ev}-2", f"KXNHLTOTAL-{ev}-6", f"KXNHLGAME-{ev}-TOR"):
        r = by[t]
        assert 0.0 < r["engine_p"] < 1.0 and r["serving_p"] is None and r["row_source"] == "board" and r["engine_route_basis"] == "raw_engine"
        assert r["dual"]["serving"] is None and r["dual"]["engine_p"] == r["engine_p"]
    assert by[f"KXNHLTEAMTOTAL-{ev}-TOR2"]["engine_p"] > by[f"KXNHLTEAMTOTAL-{ev}-COL3"]["engine_p"] - 0.5   # sanity: both are real probabilities
    assert all(r["orders"] is False and r["kelly_fraction"] == 0 for r in out)


# ------------------------------------------------------------------ the store
def test_store_round_trip_keeps_mixed_period_keys_and_a_string_as_of(tmp_path):
    g = P.produce(game("nhl", "26DEC18TORCOL"), AS_OF, source=FakeSource(), n_draws=3000)
    p = store.save(str(tmp_path), g)
    back = store.load(str(tmp_path), g.game_id)
    assert back.as_of == g.as_of and set(back.periods) == set(g.periods) and np.array_equal(back.home, g.home)
    assert os.path.getsize(p) < 200_000
    nfl = P.produce(game("nfl", "26DEC21ATLMIN"), AS_OF, source=FakeSource(), n_draws=2000)       # NFL hands over a datetime as_of: finalize makes it ISO
    store.save(str(tmp_path), nfl)
    assert store.load(str(tmp_path), nfl.game_id).as_of == "2026-12-17T22:00:00Z"


def test_prune_deletes_only_old_files_and_dry_run_deletes_nothing(tmp_path):
    for i, age_d in enumerate((0.5, 2.0, 3.5, 10.0)):
        f = tmp_path / "nba" / f"g{i}.npz"
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(b"x" * 100)
        os.utime(f, (time.time() - age_d * 86400,) * 2)
    (tmp_path / "nba" / "stranded.tmp.npz").write_bytes(b"y")
    os.utime(tmp_path / "nba" / "stranded.tmp.npz", (time.time() - 5 * 86400,) * 2)
    assert store.prune(str(tmp_path), dry_run=True)["deleted"] == 3 and len(list((tmp_path / "nba").iterdir())) == 5
    r = store.prune(str(tmp_path))
    assert r == {"deleted": 3, "kept": 2, "bytes_freed": 201} and sorted(p.name for p in (tmp_path / "nba").iterdir()) == ["g0.npz", "g1.npz"]
    assert store.prune(str(tmp_path / "missing")) == {"deleted": 0, "kept": 0, "bytes_freed": 0}


# ------------------------------------------------------------------ the evening script
def test_run_writes_the_slate_and_counts_every_skip(tmp_path):
    events = ["26DEC18BOSNYK", "26DEC18LALDEN", "26DEC18XXXXXX1", "KXNBAGAME-26DEC19ATLMIA"]
    src = FakeSource()
    src.tip_for = lambda g: {"26DEC18BOSNYK": TIP, "26DEC18LALDEN": TIP + timedelta(hours=1), "26DEC19ATLMIA": AS_OF + timedelta(hours=40)}.get(g.event)
    s = BDP.run("nba", AS_OF, events, src, str(tmp_path), n_draws=1000, horizon_h=30)
    assert s["games"] == 2 and s["written"] == 2 and s["skipped"].get("outside_window") == 1 and sum(s["skipped"].values()) == 2
    assert s["bytes"] == store.size_bytes(str(tmp_path), "nba") and s["bytes_per_game"] > 0 and s["peak_rss_mb"] > 0 and s["seconds"] >= 0
    assert store.load(str(tmp_path), "nba:26DEC18BOSNYK").game_id == "nba:26DEC18BOSNYK"


def test_dry_run_builds_and_measures_but_leaves_the_store_empty(tmp_path):
    s = BDP.run("nba", AS_OF, ["26DEC18BOSNYK"], FakeSource(), str(tmp_path), dry_run=True, n_draws=1000)
    assert s["built"] == 1 and s["written"] == 0 and s["bytes"] > 0 and store.size_bytes(str(tmp_path)) == 0


def test_a_failing_game_is_a_counted_skip_not_a_stop(tmp_path):
    class Bad(FakeSource):
        def nba(self, game, as_of):
            if game.event == "26DEC18BOSNYK":
                raise KeyError("no team")
            return super().nba(game, as_of)
    s = BDP.run("nba", AS_OF, ["26DEC18BOSNYK", "26DEC18LALDEN"], Bad(), str(tmp_path), n_draws=500)
    assert s["written"] == 1 and s["skipped"] == {"error:KeyError": 1} and "26DEC18BOSNYK" in s["first_errors"][0]


def test_a_sport_whose_inputs_are_not_built_is_one_named_reason(tmp_path):
    class Blocked:
        blocked = "nhl_inputs_not_on_box"
    s = BDP.run("nhl", AS_OF, ["26DEC18TORCOL", "26DEC18BOSNYK"], Blocked(), str(tmp_path))
    assert s["games"] == 0 and s["skipped"] == {"nhl_inputs_not_on_box": 2}


def test_prune_flag_runs_after_the_write(tmp_path):
    old = tmp_path / "nba" / "26NOV01AAABBB.npz"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"z")
    os.utime(old, (time.time() - 9 * 86400,) * 2)
    s = BDP.run("nba", AS_OF, ["26DEC18BOSNYK"], FakeSource(), str(tmp_path), n_draws=500, prune=True)
    assert s["pruned"]["deleted"] == 1 and not old.exists()


def test_open_events_pages_until_the_cursor_ends():
    pages = [{"events": [{"event_ticker": "KXNBAGAME-26DEC18BOSNYK"}], "cursor": "c1"}, {"events": [{"event_ticker": "KXNBAGAME-26DEC18LALDEN"}], "cursor": ""}]
    it = iter(pages)
    assert BDP.open_events("nba", http_get=lambda url: next(it)) == ["KXNBAGAME-26DEC18BOSNYK", "KXNBAGAME-26DEC18LALDEN"]


# ------------------------------------------------------------------ challenger ledger v2
@pytest.fixture
def nba_store(tmp_path):
    g = P.produce(game(), AS_OF, source=FakeSource(), n_draws=4000)
    store.save(str(tmp_path), g)
    return str(tmp_path), g


def _shadow_row(tk="KXNBATOTAL-26DEC18BOSNYK-220", p=0.5):
    return {"market_ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "sport": "nba", "yes_bid": 0.47, "yes_ask": 0.51, "p_yes": p, "series_ticker": tk.split("-")[0]}


class _Anch:
    def __init__(self, w, status="ok", ess=None):
        self.w, self.status, self.ess = w, status, ess if ess is not None else 1.0 / float((np.asarray(w) ** 2).sum())
        self.anchored_on, self.quotes_stamp, self.method = ("KXNBATOTAL-26DEC18BOSNYK-220",), {"KXNBATOTAL-26DEC18BOSNYK-220": "price_archive @ 2026-12-17T21:40:00Z"}, "stub"


def _run(rows, store_root, **kw):
    out = []
    C.run(rows, lambda gk: store.load(store_root, gk), Evidence(ride=None, leaf_map=None), tier_for=lambda r: "T2", now_iso="2026-12-17T22:00:00Z",
          append=out.append, force=True, **kw)
    return out


def test_v1_fields_are_all_in_v2_rows_and_v2_rows_normalise(nba_store):
    root, _ = nba_store
    (r,) = _run([_shadow_row()], root)
    v1_keys = set(C.FIELDS) - set(C.V2_ONLY) - {"schema"}
    assert v1_keys <= set(r) and set(C.V2_ONLY) <= set(r)
    assert set(C.FIELDS) == set(r)                                 # the documented list is the emitted list
    assert r["schema"] == "board_challenger.v2" and r["row_source"] == "shadow"
    v1 = {k: v for k, v in r.items() if k not in C.V2_ONLY}
    v1["schema"] = C.SCHEMA_V1
    n = C.normalize_row(v1)
    assert n["row_source"] == "shadow" and n["anchored_p"] is None and set(C.V2_ONLY) <= set(n)
    with pytest.raises(ValueError):
        C.normalize_row({"schema": "board_challenger.v9"})


def test_without_an_anchor_the_v2_fields_are_none_and_the_route_is_raw_engine(nba_store):
    root, _ = nba_store
    (r,) = _run([_shadow_row()], root)
    assert r["engine_p"] is not None and r["anchored_p"] is None and r["anchor_status"] is None and r["engine_route_basis"] == "raw_engine"
    assert r["dual"]["serving_p"] == 0.5 and r["dual"]["engine_p"] == r["engine_p"] and r["orders"] is False and r["kelly_fraction"] == 0


def test_with_an_anchor_the_route_runs_on_anchored_p(nba_store, monkeypatch):
    root, g = nba_store
    n = g.n
    monkeypatch.setattr(PR_, "price_leg", lambda gd, leg, w=None: {"p": 0.61 if w is not None else 0.5, "reason": None, "mc_se": 0.01, "resolved": True})
    (r,) = _run([_shadow_row()], root, anchor_fn=lambda d, gk, ts: _Anch(np.full(n, 1.0 / n)))
    assert r["anchored_p"] == 0.61 and r["engine_p"] == 0.5 and r["anchor_status"] == "ok" and r["engine_route_basis"] == "anchored"
    assert r["dual"]["engine_p"] == 0.61 and r["quote_ts"] == "2026-12-17T21:40:00Z" and r["anchor_on"] == ["KXNBATOTAL-26DEC18BOSNYK-220"]


def test_non_uniform_weights_on_an_unweighted_pricer_are_flagged_not_silently_unweighted(nba_store, monkeypatch):
    root, g = nba_store
    w = np.random.default_rng(1).random(g.n)
    w /= w.sum()
    # 161.2 made board_draws.price weighted, so the guard is exercised with a pricer that genuinely takes no weights (the case it exists for).
    real = PR_.price_leg
    monkeypatch.setattr(PR_, "price_leg", lambda gd, leg: real(gd, leg))
    (r,) = _run([_shadow_row()], root, anchor_fn=lambda d, gk, ts: _Anch(w))
    assert r["anchored_p"] is None and r["anchor_status"] == "pricer_unweighted" and r["engine_route_basis"] == "raw_engine"
    monkeypatch.setattr(PR_, "price_leg", real)
    (k,) = _run([_shadow_row()], root, anchor_fn=lambda d, gk, ts: _Anch(w))   # the real (weighted) pricer prices the non-uniform weights
    assert k["anchored_p"] is not None and k["engine_route_basis"] == "anchored"
    (u,) = _run([_shadow_row()], root, anchor_fn=lambda d, gk, ts: _Anch(np.full(g.n, 1.0 / g.n)))
    assert u["anchored_p"] == pytest.approx(u["engine_p"], abs=1e-12) and u["engine_route_basis"] == "anchored"   # uniform weights price as the raw draws (weighted sum: float rounding only)


def test_anchor_failure_is_a_status_and_the_raw_route_still_records(nba_store):
    root, _ = nba_store

    def boom(d, gk, ts):
        raise RuntimeError("no quotes dir")
    (r,) = _run([_shadow_row()], root, anchor_fn=boom)
    assert r["anchor_status"] == "error:RuntimeError" and r["anchored_p"] is None and r["engine_route_basis"] == "raw_engine" and r["engine_p"] is not None
    (f,) = _run([_shadow_row()], root, anchor_fn=lambda d, gk, ts: _Anch(np.full(4000, 1 / 4000), status="no_quotes"))
    assert f["anchor_status"] == "no_quotes" and f["anchored_p"] is None


def test_off_by_default_and_a_bad_row_is_an_error_row(nba_store, monkeypatch):
    root, _ = nba_store
    monkeypatch.delenv(C.SWITCH, raising=False)
    assert C.run([_shadow_row()], lambda gk: None, Evidence(ride=None, leaf_map=None), tier_for=lambda r: None, now_iso="t", append=lambda r: 1 / 0) == []
    out = _run([{"event_ticker": "x"}, _shadow_row()], root)
    assert out[0]["error"].startswith("KeyError") and out[1]["engine_p"] is not None


def test_board_mode_has_no_serving_price_and_routes_only_the_engine(nba_store):
    root, _ = nba_store
    rows, stats = C.board_rows([{"ticker": "KXNBATOTAL-26DEC18BOSNYK-220", "yes_bid": 0.47, "yes_ask": 0.51}])
    (r,) = _run(rows, root, row_source="board")
    assert r["row_source"] == "board" and r["serving_p"] is None and r["dual"]["serving"] is None and r["dual"]["engine"] is not None
    assert r["family"] == "KXNBATOTAL" and r["market_type"] != "unregistered:KXNBATOTAL"


def test_board_rows_registry_names_and_unregistered_series():
    assert C.registry_names("KXNBATOTAL")[0] == "KXNBATOTAL"
    assert C.registry_names("KXNBAWINMARGINFOO") == ("unregistered:KXNBAWINMARGINFOO",) * 2
    rows, st = C.board_rows([{"ticker": "KXNBA1QTOTAL-26DEC18BOSNYK-55", "yes_bid": None, "yes_ask": 0.5}, {"ticker": "KXNBATOTALPRECISE-26DEC18BOSNYK-361"}])
    assert [r["market_ticker"] for r in rows] == ["KXNBA1QTOTAL-26DEC18BOSNYK-55"] and rows[0]["family"].startswith("unregistered:") or rows[0]["family"] == "KXNBA1QTOTAL"
    assert st["unpriced"] == {"precise_market_not_modelled": 1}


def test_board_rows_cap_keeps_whole_games_in_tip_order():
    mk = [{"ticker": f"KXNBATOTAL-26DEC18{g}-{n}", "yes_bid": 0.4, "yes_ask": 0.5} for g in ("AAABBB", "CCCDDD", "EEEFFF") for n in (200, 210, 220)]
    tips = {"nba:26DEC18AAABBB": "2", "nba:26DEC18CCCDDD": "1", "nba:26DEC18EEEFFF": "3"}
    rows, st = C.board_rows(mk, max_rows=7, tip_for=tips.get)
    assert [r["market_ticker"].split("-")[1] for r in rows[::3]] == ["26DEC18CCCDDD", "26DEC18AAABBB"] and len(rows) == 6
    assert st["dropped_games"] == 1 and st["dropped_rows"] == 3 and st["cap"] == 7


def test_the_one_script_runs_board_mode_end_to_end(nba_store, tmp_path, monkeypatch, capsys):
    root, _ = nba_store
    monkeypatch.setenv(C.SWITCH, "on")
    mk = tmp_path / "markets.json"
    mk.write_text(json.dumps([{"ticker": t, "event_ticker": t.rsplit("-", 1)[0], "yes_bid": 0.45, "yes_ask": 0.49} for t in (
        "KXNBATOTAL-26DEC18BOSNYK-220", "KXNBASPREAD-26DEC18BOSNYK-NYK3", "KXNBATOTAL-26DEC19LALDEN-220")]))
    import run_board_challenger as RB
    out = tmp_path / "led.jsonl"
    assert RB.main(["--board", "--sport", "nba", "--draws-root", root, "--markets", str(mk), "--out", str(out), "--no-anchor"]) == 0
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert summary["rows"] == 2 and summary["engine_priced"] == 2 and summary["raw_engine_route"] == 2 and summary["anchor"] == "none" and summary["mode"] == "board"
    rows = [json.loads(l) for l in out.read_text().splitlines()]
    assert {r["row_source"] for r in rows} == {"board"} and all(r["serving_p"] is None for r in rows)
    assert RB.board_series("nhl")[:4] == ["KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL", "KXNHLTEAMTOTAL"] and "KXNHL1PTOTAL" in RB.board_series("nhl")
