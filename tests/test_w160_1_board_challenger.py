"""W160.1 items 5-6: the dual-p routing record leaves route() byte-identical; the one challenger runner is default OFF and orders nothing."""
import json
import os
import resource
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees import ride
from prediction_market_bot.decision_trees.router import Evidence, Situation, Skill, route, route_dual, route_record
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours

FIX = Path(__file__).parent / "fixtures" / "w160_1_route_golden.json"
EV_SUF = "26DEC16DALBKN"
MEMORY_LINE = {}


def evidences():
    return {"leaf_map": Evidence(ride=ride.load(), leaf_map=lm.default_map()),
            "legacy_skill": Evidence(skill={("NBA", "KXNBATOTAL"): Skill(0.3, 0.1, 500), ("NBA", "KXNBASPREAD"): Skill(0.3, 0.1, 500)}),
            "legacy_empty": Evidence()}


def situations():
    out = []
    for sport, fam, mt, band, tk in (("NBA", "KXNBATOTAL", "NBA_GAME_TOTAL", "T3", "KXNBATOTAL-26NOV12AAABBB-220"),
                                     ("NBA", "KXNBASPREAD", "NBA_SPREAD", "T2", "KXNBASPREAD-26NOV12AAABBB-AAA5"),
                                     ("NBA", "KXNBAGAME", "NBA_MONEYLINE", "T1", "KXNBAGAME-26NOV12AAABBB-AAA"),
                                     ("NHL", "KXNHLTOTAL", "NHL_GAME_TOTAL", "T3", "KXNHLTOTAL-26DEC01CGYDET-6"),
                                     ("NFL", "KXNFLSPREAD", "NFL_SPREAD", "T2", "KXNFLSPREAD-26NOV29NOCIN-CIN11")):
        for mid in (0.15, 0.45, 0.55, 0.7, 0.92):
            for p in (None, 0.3, 0.5, 0.8):
                for prev in (None, mid - 0.04, mid + 0.04):
                    out.append(Situation(sport, fam, tk, tk.rsplit("-", 1)[0], "T6-24h", mid - 0.01, mid + 0.01, 0.01, p, None, None, mt, band, prev))
    return out


def records(route_fn):
    out = {}
    for name, ev in evidences().items():
        out[name] = [route_record(route_fn(s, ev)) for s in situations()]
    return json.loads(json.dumps(out, sort_keys=True, default=str))


def test_serving_call_is_byte_identical_to_the_pre_w160_1_router():
    """FIX was captured from router.py at origin/main cc74c5a BEFORE route_dual existed; route() itself must still match it."""
    gold = json.load(open(FIX))
    assert records(route) == gold
    assert any(r["tree"] != "NO_BET" for rs in gold.values() for r in rs), "the golden must exercise real routes, not only NO_BET"


def test_route_dual_serving_half_equals_route_and_engine_half_differs_only_by_model_p():
    ev = evidences()["legacy_skill"]
    saw_diff = False
    for s in situations():
        d = route_dual(s, ev, 0.9)
        assert d.serving == route(s, ev)
        assert d.engine == route(Situation(**{**s.__dict__, "model_p": 0.9}), ev)
        rec = d.record()
        assert rec["serving_p"] == s.model_p and rec["engine_p"] == 0.9
        assert rec["same_tree"] == (rec["serving"]["tree"] == rec["engine"]["tree"])
        saw_diff |= rec["same_tree"] is False
        assert route_dual(s, ev, None).engine is None and route_dual(s, ev, None).record()["same_tree"] is None
    assert saw_diff, "an engine p on the other side of the market must be able to change the arm"


# ---------------- the runner ----------------
def _draws(n=20000, seed=3):
    r = np.random.default_rng(seed)
    z = r.standard_normal(n)
    return GameDraws(np.rint(112 + 11 * z + 9 * r.standard_normal(n)), np.rint(110 + 11 * z + 9 * r.standard_normal(n)),
                     {("home", "XPLAYER", "points"): np.clip(np.rint(20 + 6 * r.standard_normal(n)), 0, None)},
                     None, seed, "nba_engine_v2+joint", "nba", EV_SUF, "2026-12-16T00:00:00Z", {"means": "c2 @ 2026-12-15T23:00:00Z"})


def _row(tk, p=0.5, mid=0.55, mt="NBA_GAME_TOTAL", band="T3"):
    return {"sport": "NBA", "market_type": mt, "band": band, "market_ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "yes_bid": mid - 0.01,
            "yes_ask": mid + 0.01, "half_spread": 0.01, "p_yes": p, "horizon_hours_to_start": 8.0}


def _run(rows, draws=None, **kw):
    got = []
    out = C.run(rows, lambda gk: draws if draws is not None and gk == "nba:" + EV_SUF else None, evidences()["legacy_skill"],
                tier_for=lambda r: tier_for_hours(r.get("horizon_hours_to_start")), now_iso="2026-12-16T00:00:00Z", append=got.append, **kw)
    return out, got


def test_default_off_writes_nothing(monkeypatch):
    monkeypatch.delenv(C.SWITCH, raising=False)
    out, got = _run([_row(f"KXNBATOTAL-{EV_SUF}-222")], _draws())
    assert out == [] and got == [] and C.enabled() is False
    monkeypatch.setenv(C.SWITCH, "yes")
    assert C.enabled() is False
    monkeypatch.setenv(C.SWITCH, "on")
    assert C.enabled() is True and len(_run([_row(f"KXNBATOTAL-{EV_SUF}-222")], _draws())[0]) == 1


def test_row_schema_prices_from_the_draws_and_orders_nothing():
    d = _draws()
    rows = [_row(f"KXNBATOTAL-{EV_SUF}-222"), _row(f"KXNBAGAME-{EV_SUF}-BKN", mt="NBA_MONEYLINE", band="T1"),
            _row(f"KXNBAPTS-{EV_SUF}-BKNXPLAYER1-20", mt="NBA_PLAYER_POINTS"), _row(f"KXNBAPTS-{EV_SUF}-DALYNOBODY2-20"),
            _row("KXNBATOTAL-26DEC17ATLDEN-230"), _row(f"KXNBA2DPROT-{EV_SUF}-DALZ1-1")]
    out, got = _run(rows, d, force=True)
    assert got == out and len(out) == 6
    for r in out:
        assert r["schema"] == C.SCHEMA and r["orders"] is False and r["kelly_fraction"] == 0 and "error" not in r
        assert set(r) == set(C.FIELDS), set(r) ^ set(C.FIELDS)
    tot = out[0]
    want = float(np.mean((d.home + d.away) >= 222))
    assert tot["engine_p"] == pytest.approx(want, abs=1e-12) and tot["engine_resolved"] and tot["draws"]["n"] == 20000
    assert tot["draws"]["inputs_stamp"] == {"means": "c2 @ 2026-12-15T23:00:00Z"} and tot["game_key"] == "nba:" + EV_SUF
    assert tot["dual"]["serving_p"] == 0.5 and tot["dual"]["engine_p"] == tot["engine_p"]
    assert out[2]["engine_p"] == pytest.approx(float(np.mean(np.asarray(d.players[("home", "XPLAYER", "points")]) >= 20)), abs=1e-12)  # event DALBKN: BKN is home
    assert out[3]["engine_unpriced_reason"] == "player_not_in_draws"
    assert out[4]["engine_unpriced_reason"] == "no_draws_for_game"
    assert out[5]["engine_unpriced_reason"] == "prot_variant_undefined" and out[5]["dual"]["engine"] is None
    json.dumps(out)                                                     # every row is plain JSON


def test_one_bad_row_does_not_drop_the_batch():
    out, got = _run([{"market_ticker": f"KXNBATOTAL-{EV_SUF}-222"}, _row(f"KXNBATOTAL-{EV_SUF}-222")], _draws(), force=True)
    assert "error" in out[0] and out[0]["orders"] is False and "error" not in out[1] and len(got) == 2


def test_ledger_append_is_jsonl(tmp_path):
    p = str(tmp_path / "x" / "L.jsonl")
    out, _ = _run([_row(f"KXNBATOTAL-{EV_SUF}-222")], _draws(), force=True)
    w = C.append_jsonl(p)
    for r in out:
        w(r)
        w(r)
    assert len(open(p).read().strip().split("\n")) == 2 and json.loads(open(p).readline())["schema"] == C.SCHEMA


def test_memory_on_fixtures_one_line():
    d = _draws()
    rows = [_row(f"KXNBATOTAL-{EV_SUF}-{k}") for k in range(205, 245)] * 5            # 200 rows on one 20,000-draw game
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    out, _ = _run(rows, d, force=True)
    grew = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss - before            # bytes on macOS, KiB on Linux: report as read
    assert len(out) == 200
    MEMORY_LINE["line"] = f"200 rows x 1 game x 20000 draws: peak RSS grew {grew} (ru_maxrss units) over the process high-water mark"
    print(MEMORY_LINE["line"])


def test_store_round_trip_and_runner_script(tmp_path, monkeypatch):
    from prediction_market_bot.board_draws import store
    b = _draws()
    d = GameDraws(b.home, b.away, b.players, {"1H": (np.arange(20000), np.arange(20000))}, 3, "m", "nba", EV_SUF, "t", {"a": "b"})
    store.save(str(tmp_path), d)
    g = store.load(str(tmp_path), "nba:" + EV_SUF)
    assert np.array_equal(g.home, d.home) and np.array_equal(g.players[("home", "XPLAYER", "points")], d.players[("home", "XPLAYER", "points")])
    assert (g.seed, g.model_id, g.sport, g.game_id, g.as_of, dict(g.inputs_stamp)) == (3, "m", "nba", EV_SUF, "t", {"a": "b"})
    assert np.array_equal(g.periods["1H"][0], np.arange(20000)) and store.load(str(tmp_path), "nba:NOPE") is None
    ledger = tmp_path / "rows.jsonl"
    ledger.write_text("\n".join(json.dumps(_row(f"KXNBATOTAL-{EV_SUF}-{k}")) for k in (220, 230)) + "\n")
    import importlib.util
    import sys as _s
    spec = importlib.util.spec_from_file_location("run_board_challenger", Path(__file__).parent.parent / "scripts" / "run_board_challenger.py")
    mod = importlib.util.module_from_spec(spec)
    _s.modules["run_board_challenger"] = mod
    spec.loader.exec_module(mod)
    args = ["--rows", str(ledger), "--draws-root", str(tmp_path), "--out", str(tmp_path / "o.jsonl")]
    monkeypatch.delenv(C.SWITCH, raising=False)
    assert mod.main(args) == 0 and not (tmp_path / "o.jsonl").exists()                # OFF: nothing written
    monkeypatch.setenv(C.SWITCH, "on")
    assert mod.main(args) == 0
    rows = [json.loads(l) for l in open(tmp_path / "o.jsonl")]
    assert len(rows) == 2 and all(r["engine_p"] is not None and r["orders"] is False for r in rows)
