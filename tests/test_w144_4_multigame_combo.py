"""W144.4 (EXP-NBAMULTI-001): NBA-only multi-game combos, own ledger + MODEL_ID, behind PM_MULTIGAME_COMBO (OFF).
The same-game ledger path is proven unchanged by a golden captured from the pre-W144.4 writer."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import nba_combo_shadow as W  # noqa: E402
from prediction_market_bot.nba_engine.sgp_price import GameDraws  # noqa: E402

NOW = datetime(2026, 11, 24, 22, 0, tzinfo=timezone.utc)
A, B, C = "26NOV24BOSWAS", "26NOV24LALDEN", "26NOV25MIAATL"


def _ev(series, suf):
    return f"{series}-{suf}"


def _leg(series, suf, tail, side="yes"):
    return {"event_ticker": _ev(series, suf), "market_ticker": f"{_ev(series, suf)}-{tail}", "side": side}


def _combo(legs, t="MG1", **kw):
    return {"ticker": t, "mve_collection_ticker": "KXMVECROSSCATEGORY-R", "mve_selected_legs": legs, **kw}


def _g(seed):
    r = np.random.default_rng(seed)
    return GameDraws(100 + r.integers(0, 20, 20000), 100 + r.integers(0, 20, 20000), {})


# ---- same-game ledger unchanged (fixture proof) ----
def test_same_game_rows_are_byte_identical_to_the_pre_w144_4_golden():
    SUF = "26NOV24BOSWAS"
    ml, tot, stl = f"KXNBAGAME-{SUF}-WAS", f"KXNBATOTAL-{SUF}-215", f"KXNBASTL-{SUF}-BOSJTATUM0-2"
    mk = lambda t, legs, **kw: {"ticker": t, "mve_selected_legs": [{"event_ticker": l.split("-")[0] + "-" + SUF, "market_ticker": l, "side": s} for l, s in legs], **kw}
    cs = [mk("C1", [(ml, "yes"), (tot, "no")], yes_ask_dollars="0.2", yes_ask_size_fp="30"), mk("C2", [(ml, "yes"), (stl, "yes")], yes_bid_dollars="0.01", yes_bid_size_fp="5")]
    r = np.random.default_rng(0)
    g = GameDraws(100 + r.integers(0, 20, 5000), 100 + r.integers(0, 20, 5000), {})
    rows = W.build_rows(cs, lambda s: g, lambda s: NOW + timedelta(minutes=30), NOW, "r1")
    golden = json.load(open(ROOT / "tests/fixtures/w144_4_same_game_rows_golden.json"))
    assert json.loads(json.dumps(rows, sort_keys=True)) == golden
    assert W.MODEL_ID == "nba_combo_shadow_w128_2" and W.MODEL_ID != W.MULTI_MODEL_ID
    assert all(r["model_id"] == W.MODEL_ID for r in rows)
    assert W.MULTI_LEDGER != "NBA_SAME_GAME_COMBO.jsonl"


def test_switch_is_off_by_default(monkeypatch):
    monkeypatch.delenv("PM_MULTIGAME_COMBO", raising=False)
    assert W.multigame_enabled() is False
    monkeypatch.setenv("PM_MULTIGAME_COMBO", "on")
    assert W.multigame_enabled() is True


# ---- ticker grammar guards ----
@pytest.mark.parametrize("legs,expect", [
    ([_leg("KXNBAGAME", A, "WAS"), _leg("KXNBAPTS", B, "LALLJAMES0-25")], tuple(sorted((A, B)))),
    ([_leg("KXNBAGAME", A, "WAS"), _leg("KXNBATOTAL", A, "215")], None),                      # one game = the same-game ledger's
    ([_leg("KXNBAGAME", A, "WAS"), {"event_ticker": "KXNBAMVP-26", "market_ticker": "KXNBAMVP-26-X", "side": "yes"}], None),   # futures leg
    ([_leg("KXNBAGAME", A, "WAS"), {"event_ticker": "KXNFLGAME-26NOV24BUFKC", "market_ticker": "x", "side": "yes"}], None),   # other sport
    ([_leg("KXNBAGAME", A, "WAS"), {"event_ticker": "KXNBAGAME", "market_ticker": "x", "side": "yes"}], None),   # no '-' : would IndexError in same_game
    ([_leg("KXNBAGAME", A, "WAS"), {"market_ticker": "x"}], None),                              # missing event ticker
    ([], None),
])
def test_multigame_games_never_raises_and_only_admits_nba_game_legs(legs, expect):
    assert W.multigame_games(_combo(legs)) == expect
    assert W.multigame_games({"ticker": "x"}) is None and W.multigame_games({"mve_selected_legs": None}) is None


def test_project_keeps_compact_copy_drops_untraded_outside_sample_and_far_dates():
    big = _combo([_leg("KXNBAGAME", A, "WAS"), _leg("KXNBAGAME", B, "DEN")], yes_ask_dollars="0.1", yes_ask_size_fp="5", title="x" * 5000)
    p = W.multigame_project(big, NOW)
    assert p is not None and "title" not in p and set(p["mve_selected_legs"][0]) == {"event_ticker", "market_ticker", "side"}
    far = _combo([_leg("KXNBAGAME", "26DEC20BOSWAS", "WAS"), _leg("KXNBAGAME", "26DEC21LALDEN", "DEN")], yes_ask_dollars="0.1", yes_ask_size_fp="5")
    assert W.multigame_project(far, NOW) is None
    kept = sum(W.multigame_project(_combo(big["mve_selected_legs"], t=f"U{i}"), NOW) is not None for i in range(2000))
    assert 40 < kept < 170        # ~5% of 2000 unquoted
    assert W.multigame_project(_combo(big["mve_selected_legs"][:1]), NOW) is None


# ---- pricing: product across games, independence declared ----
def test_joint_is_the_product_of_per_game_joints():
    ga, gb = _g(1), _g(2)
    la, lb = ("KXNBAGAME-%s-WAS" % A, "yes"), ("KXNBAGAME-%s-DEN" % B, "no")
    legs = [(la[0], la[1], A), (lb[0], lb[1], B)]
    r = W.price_multigame({A: ga, B: gb}, legs)
    pa = W.CP.price_kalshi_combo(ga, [la])["p_all"]
    pb = W.CP.price_kalshi_combo(gb, [lb])["p_all"]
    assert r["p_all"] == pytest.approx(pa * pb) and r["resolved"] and r["unpriced"] == [] and r["n_priced"] == 2
    assert r["mc_se"] > 0


def test_unpriced_leg_makes_p_all_none_but_logs_the_subset_product():
    ga, gb = _g(1), _g(2)
    legs = [(f"KXNBAGAME-{A}-WAS", "yes", A), (f"KXNBASTL-{B}-LALLJAMES0-2", "yes", B)]
    r = W.price_multigame({A: ga, B: gb}, legs)
    assert r["p_all"] is None and r["p_priced_subset"] is not None and r["unpriced"] == [(f"KXNBASTL-{B}-LALLJAMES0-2", "steals_not_modelled")]
    assert W.price_multigame({A: ga, B: gb}, [(legs[1][0], "yes", B), (f"KXNBASTL-{A}-BOSJTATUM0-2", "yes", A)])["p_priced_subset"] is None


# ---- row builder ----
def _mg(t="MG1", **kw):
    return _combo([_leg("KXNBAGAME", A, "WAS"), _leg("KXNBATOTAL", B, "215", "no")], t=t, yes_ask_dollars="0.2", yes_ask_size_fp="30", **kw)


def _tips(m_a, m_b):
    return lambda s: NOW + timedelta(minutes={A: m_a, B: m_b}[s])


def test_row_shape_window_and_model_id():
    rows, st = W.build_multigame_rows([_mg()], lambda g: _g(3), _tips(30, 200), NOW, "r1", box_latest="2026-11-23")
    (r,) = rows
    assert r["model_id"] == W.MULTI_MODEL_ID and r["band"] == "T3" and r["minutes_to_tip"] == 30.0 and r["games"] == [A, B]
    assert r["collection"] == "KXMVECROSSCATEGORY-R" and r["independence_across_games"] == "assumed" and r["inputs_box_latest"] == "2026-11-23"
    assert 0 < r["engine_p"] < 0.5 and r["quote_state"] == "-ask" and r["fee_multiplier_verified"] is False and r["n_legs"] == 2 and len(r["legs"]) == 2
    assert not any(k in r for k in ("order", "stake", "kelly_fraction", "position"))
    for mins in (14.9, 60.0, 61, 5):      # T3 is [15, 60) on the EARLIEST leg
        assert W.build_multigame_rows([_mg()], lambda g: _g(3), _tips(mins, 400), NOW, "r1")[0] == []
    assert W.build_multigame_rows([_mg()], lambda g: _g(3), _tips(400, 30), NOW, "r1")[0] != []   # earliest may be either leg's game


def test_undrawn_game_skips_the_combo_and_never_computes_draws():
    asked = []
    def cached(g):
        asked.append(g)
        return _g(3) if g == A else None
    rows, st = W.build_multigame_rows([_mg()], cached, _tips(30, 100), NOW, "r1")
    assert rows == [] and st["undrawn"] == 1


def test_missing_tip_and_non_members_are_counted_not_raised():
    odd = _combo([_leg("KXNBAGAME", A, "WAS"), {"event_ticker": "KXNBAMVP-26", "market_ticker": "KXNBAMVP-26-X", "side": "yes"}], t="F")
    rows, st = W.build_multigame_rows([odd, _mg()], lambda g: _g(3), lambda s: None if s == B else NOW + timedelta(minutes=30), NOW, "r1")
    assert rows == [] and st["not_member"] == 1 and st["no_tip"] == 1


def test_run_cap_keeps_quoted_first_and_counts_the_rest():
    rows, st = W.build_multigame_rows([_mg(f"M{i}") for i in range(20)], lambda g: _g(3), _tips(30, 100), NOW, "r1")
    one = st["bytes"] // 20
    rows2, st2 = W.build_multigame_rows([_mg(f"M{i}") for i in range(20)], lambda g: _g(3), _tips(30, 100), NOW, "r1", run_cap_bytes=one * 5 + 10)
    assert len(rows2) == 5 and st2["capped"] == 15 and st2["bytes"] <= one * 5 + 10
    unq = _combo(_mg()["mve_selected_legs"], t="UNQ", volume_fp="0")
    first, _ = W.build_multigame_rows([unq, _mg("Q")], lambda g: _g(3), _tips(30, 100), NOW, "r1", run_cap_bytes=one + 100)
    assert [r["market_ticker"] for r in first] == ["Q"]


def test_day_budget_resets_on_a_new_utc_date():
    assert W.day_budget({}, NOW) == W.MULTI_DAY_CAP_BYTES
    assert W.day_budget({"date": "2026-11-24", "bytes": 900_000}, NOW) == 100_000
    assert W.day_budget({"date": "2026-11-24", "bytes": 2_000_000}, NOW) == 0
    assert W.day_budget({"date": "2026-11-23", "bytes": 999_999}, NOW) == W.MULTI_DAY_CAP_BYTES
    assert W.MULTI_DAY_CAP_BYTES == 1_000_000 and W.MULTI_RUN_CAP_BYTES * 4 == W.MULTI_DAY_CAP_BYTES


# ---- main(): OFF writes nothing new; ON writes the own ledger only ----
class _FC:
    games = {"1": {"date": "2026-11-23"}}
    _draws: dict = {}
    def kickoff_for_event(self, ev):
        suf = ev.split("-", 1)[1]
        return (NOW + timedelta(minutes={A: 30, B: 100}[suf]), "x") if suf in (A, B) else None


def _run_main(monkeypatch, tmp_path, env):
    monkeypatch.setenv("PM_COMBO_SHADOW", "on")
    for k, v in env.items():
        monkeypatch.setenv(k, v) if v else monkeypatch.delenv(k, raising=False)
    sg = {"ticker": "S1", "mve_selected_legs": [_leg("KXNBAGAME", A, "WAS"), _leg("KXNBATOTAL", A, "215", "no")], "yes_ask_dollars": "0.2", "yes_ask_size_fp": "30"}
    sgb = {"ticker": "S2", "mve_selected_legs": [_leg("KXNBAGAME", B, "DEN"), _leg("KXNBATOTAL", B, "215", "no")], "yes_ask_dollars": "0.2", "yes_ask_size_fp": "30"}
    page = [sg, sgb, _mg()]
    calls = []
    def fake_fetch(limit_pages=320, keep=None, seen=None, project=None):
        calls.append({"keep": keep is not None, "project": project is not None})
        if project is not None:
            return [x for x in (project(m) for m in page) if x is not None]
        return [m for m in page if keep(m)]
    monkeypatch.setattr(W, "fetch_open_combos", fake_fetch)
    monkeypatch.setattr(W, "make_forecaster", lambda raw, now: _FC())
    monkeypatch.setattr(W, "make_tip_for", lambda raw: lambda suf: (t := _FC().kickoff_for_event("KXNBAPTS-" + suf)) and t[0])
    monkeypatch.setattr(W, "game_draws", lambda fc, suf, n, now=None: (_g(5), None))
    assert W.main(["--no-refresh", "--out", str(tmp_path), "--now", NOW.isoformat()]) == 0
    return calls


def test_main_off_compacts_while_paging_and_writes_no_multigame_ledger(monkeypatch, tmp_path):
    calls = _run_main(monkeypatch, tmp_path, {"PM_MULTIGAME_COMBO": None})
    assert calls == [{"keep": False, "project": True}]
    assert (tmp_path / "NBA_SAME_GAME_COMBO.jsonl").exists() and not (tmp_path / W.MULTI_LEDGER).exists()


def test_main_on_writes_own_ledger_from_cached_draws_and_same_game_rows_are_the_same(monkeypatch, tmp_path):
    off = tmp_path / "off"; on = tmp_path / "on"
    off.mkdir(); on.mkdir()
    _run_main(monkeypatch, off, {"PM_MULTIGAME_COMBO": None})
    calls = _run_main(monkeypatch, on, {"PM_MULTIGAME_COMBO": "on"})
    assert calls == [{"keep": False, "project": True}]
    f = lambda d: [json.loads(l) for l in open(d / "NBA_SAME_GAME_COMBO.jsonl")]
    assert f(on) == f(off) and len(f(on)) == 2
    mg = [json.loads(l) for l in open(on / W.MULTI_LEDGER)]
    assert len(mg) == 1 and mg[0]["model_id"] == W.MULTI_MODEL_ID and mg[0]["games"] == [A, B]
    st = json.loads((on / W.MULTI_STATE).read_text())
    assert st["date"] == "2026-11-24" and 0 < st["bytes"] <= W.MULTI_DAY_CAP_BYTES


def test_registry_multigame_cells_stay_not_implemented_until_a_row_exists():
    """The flip to SHADOW is made the turn the first row lands in NBA_MULTIGAME_COMBO.jsonl (PM_MULTIGAME_COMBO is OFF at merge); a SHADOW cell with no
    row would claim logging that is not happening."""
    from prediction_market_bot.c5_execution.market_type_registry import CellStatus, MarketType, get_cell
    from prediction_market_bot.execution_bands import ExecutionBand as Bd
    for b in (Bd.T1_MULTI_DAY, Bd.T2_SAME_DAY, Bd.T3_PRE_TIP):
        assert get_cell(MarketType.MULTIGAME_COMBO, b).status is CellStatus.NOT_IMPLEMENTED
