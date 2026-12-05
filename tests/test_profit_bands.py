"""W145.1 (B-179): banded, regression-backed profit acceptance. Spec: 12_EXPLORATORY/profit_bands/PREREG.md."""
import json
import math
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

from prediction_market_bot.decision_trees import coverage
from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.decision_trees.evidence import profit_bands as pb
from prediction_market_bot.quant import retro_route as rr

BASE = datetime(2026, 10, 1, tzinfo=timezone.utc)
FMT = "%Y-%m-%dT%H:%M:%SZ"


def _row(i, mt, series, y, mid=0.60, ask=0.61, bid=0.59, start=None):
    start = start or (BASE + timedelta(minutes=30 * i))
    return {"market_ticker": f"{series}-G{i:04d}-A", "run_id": "r1", "ts_utc": (start - timedelta(hours=5)).strftime(FMT), "sport": "NBA",
            "market_type": mt, "band": "T1", "event_ticker": f"{series}-G{i:04d}", "start_time_utc": start.strftime(FMT),
            "mid": mid, "yes_bid": bid, "yes_ask": ask, "p_yes": None, "y": float(y)}


def _corpus(n=267):
    """Same games in three markets. A: RIDE wins 3 in 4 at every time (a real, steady edge). B: priced fairly (60% wins at a 0.60 mid). C: loses for the whole fit
    window and wins in the held-out window (the arm must NOT be picked from the held-out window)."""
    fit_n = int(n * 0.7)
    rows = []
    for i in range(n):
        rows.append(_row(i, "NBA_SPREAD", "KXNBASPREAD", 1 if i % 4 else 0))
        rows.append(_row(i, "NBA_TOTAL", "KXNBATOTAL", 1 if i % 5 < 3 else 0))   # priced fairly at 0.60: both sides lose the fee
        rows.append(_row(i, "NBA_ML", "KXNBAGAME", 0 if i < fit_n else 1))
    return rows


def _leaf(doc, mt):
    return [l for l in doc["leaves"] if l["market_type"] == mt]


# ---------------------------------------------------------------- constants are the pre-registered ones
def test_band_constants_are_the_ones_already_registered():
    assert pb.MIN_HELD_GAMES == coverage.MIN_HELD_GAMES == 10
    assert pb.STRICT_GAMES == rr.DRAFT_TEST_GAMES == 15
    assert pb.BH_Q == rr.BH_Q == 0.10
    assert pb.BAR == P.Config().bar == 0.90


# ---------------------------------------------------------------- the regression
def test_ols_cluster_recovers_known_coefficients_and_fixed_effects():
    X, y, g, fe = [], [], [], []
    for leaf, level in (("a", 1.0), ("b", -2.0), ("c", 0.5)):
        for i in range(30):
            x1, x2 = (i % 7) / 7.0, (i % 5) / 5.0
            X.append([x1, x2]); y.append(level + 0.5 * x1 - 0.25 * x2); g.append(f"{leaf}{i // 3}"); fe.append(leaf)
    r = pb.ols_cluster(X, y, g, fe)
    assert r["coef"] == pytest.approx([0.5, -0.25], abs=1e-9)
    assert r["se"] is not None and all(s < 1e-6 for s in r["se"])


def test_ols_cluster_se_matches_the_sandwich_by_hand_and_is_none_with_too_few_clusters():
    X = [[1.0], [2.0], [3.0], [4.0], [5.0], [6.0]]
    y = [1.0, 2.5, 2.0, 4.5, 4.0, 6.5]
    gr = ["a", "a", "b", "b", "c", "c"]
    r = pb.ols_cluster(X, y, gr)
    b = sum(x[0] * v for x, v in zip(X, y)) / sum(x[0] ** 2 for x in X)
    e = [v - b * x[0] for x, v in zip(X, y)]
    meat = sum(sum(x[0] * ei for (x, ei, gg) in zip(X, e, gr) if gg == g0) ** 2 for g0 in "abc")
    assert r["coef"][0] == pytest.approx(b)
    assert r["se"][0] == pytest.approx(math.sqrt(3 / 2.0 * meat / sum(x[0] ** 2 for x in X) ** 2))
    assert pb.ols_cluster(X, y, ["a", "a", "a", "b", "b", "b"])["se"] is None   # 2 clusters <= k + 1: refused, not guessed
    assert pb.ols_cluster([], [], [])["coef"] is None


# ---------------------------------------------------------------- the bands
def _rec(arm="RIDE", games=20, mean=0.05, lo=0.01, p_pos=0.95):
    return {"arm": arm, "held_games": games, "mean": mean, "lo": lo, "p_pos": p_pos}


def test_band_rules_each_threshold():
    assert pb.bands_of(_rec(), True) == {"loose": True, "middle": True, "strict": True}
    assert pb.bands_of(_rec(games=9), True) == {"loose": False, "middle": False, "strict": False}      # below judged n: nothing
    assert pb.bands_of(_rec(games=12), True) == {"loose": True, "middle": True, "strict": False}        # 10-14 games: never strict
    assert pb.bands_of(_rec(p_pos=0.89), True)["middle"] is False and pb.bands_of(_rec(p_pos=0.89), True)["loose"] is True
    assert pb.bands_of(_rec(lo=-0.01), True)["strict"] is False                                         # interval spans 0
    assert pb.bands_of(_rec(), False)["strict"] is False                                                # not BH-rejected
    assert pb.bands_of(_rec(mean=-0.01, lo=-0.1, p_pos=0.2), True) == {"loose": False, "middle": False, "strict": False}
    assert pb.bands_of(_rec(arm="NO_BET"), True) == {"loose": False, "middle": False, "strict": False}
    assert pb.bands_of(_rec(games=3, mean=0.0, lo=-0.1, p_pos=0.5), False, judged_forward=True)["strict"] is True   # LEAF-MAP-FWD judged leaf
    assert pb.highest({"loose": True, "middle": False, "strict": False}) == "loose" and pb.highest({}) is None


def test_synthetic_corpus_steady_edge_reaches_every_band_and_noise_reaches_none():
    doc = pb.leaf_results(pb._prep(_corpus()))
    a = _leaf(doc, "NBA_SPREAD")
    assert len(a) == 1 and a[0]["arm"] == "RIDE" and a[0]["flags"] == {"loose": True, "middle": True, "strict": True}
    assert a[0]["held_games"] >= 80 and a[0]["lo"] > 0 and a[0]["bh"] and a[0]["mde80"] > 0
    assert all(not any(l["flags"].values()) for l in _leaf(doc, "NBA_TOTAL"))


def test_arm_is_chosen_on_the_fit_window_only_a_late_winner_is_not_picked():
    doc = pb.leaf_results(pb._prep(_corpus()))
    c = _leaf(doc, "NBA_ML")
    assert c and all(l["arm"] != "RIDE" for l in c)                      # the fit window says FADE; the held-out winner (RIDE) is not seen
    assert all(not any(l["flags"].values()) for l in c)                  # and FADE then loses held out: no band


def test_a_leaf_with_no_fit_rows_is_never_banded():
    rows = [_row(i, "NBA_SPREAD", "KXNBASPREAD", 1, mid=0.60) for i in range(100)] + \
           [_row(100 + i, "NBA_SPREAD", "KXNBASPREAD", 1, mid=0.90, ask=0.91, bid=0.89) for i in range(40)]   # a price bin seen only late
    doc = pb.leaf_results(pb._prep(rows))
    late = [l for l in doc["leaves"] if l["leaf"].split("|")[3] == "4"]
    assert not late or all(l["arm"] == "NO_BET" for l in late)


# ---------------------------------------------------------------- no peeking
def test_forward_rows_are_never_read(tmp_path):
    cut = P.parse_ts(pb.CUT_UTC)
    rows = [_row(1, "NBA_SPREAD", "KXNBASPREAD", 1, start=cut - timedelta(minutes=1)),
            _row(2, "NBA_SPREAD", "KXNBASPREAD", 1, start=cut), _row(3, "NBA_SPREAD", "KXNBASPREAD", 1, start=cut + timedelta(days=3))]
    assert [r["event_ticker"] for r in pb.corpus(rows)] == ["KXNBASPREAD-G0001"]
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    (d / "NBA_NBA_SPREAD_T1.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    prep = pb.load_prepared(str(tmp_path / "shadow"), str(tmp_path / "nhl"))
    assert len(prep) == 1 and prep[0][1] == "NBA:G0001"


def test_post_cut_fills_are_not_read_by_the_size_placement_fit():
    def rec(i, ft, size=1, spread=0.02):
        return {"filled": True, "won": i % 2 == 0, "fill_price": 0.5, "fee_per_contract": 0.01, "contracts": size, "maker_share": 1.0, "hours": 3.0,
                "arm": "FADE", "ticker": f"KXNBASPREAD-G{i:03d}-A", "order_id": f"o{i}", "fill_ts": ft}
    pre = "2026-11-15T12:00:00+00:00"
    recs = [rec(i, pre, size=1 + i % 3) for i in range(60)] + [rec(100 + i, "2026-11-20T20:00:00+00:00") for i in range(30)] + \
           [rec(200 + i, "2026-11-25T20:00:00+00:00") for i in range(30)]
    sp = {r["order_id"]: 0.02 for r in recs}
    out = pb.fill_mechanics(recs, sp)
    assert out["fills_settled_pre_cut"] == 60 and out["n"] == 60 and out["games"] == 60 and "DESCRIPTIVE" in out["basis"]
    assert pb.fill_mechanics(recs, {}).get("n") == 0   # no spread logged -> counted as skipped, not guessed
    assert pb.fill_mechanics(recs, {})["skipped_missing_spread_or_size"] == 60


def test_realised_block_publishes_loose_only_from_a_look_output():
    look = {"cut": "2026-11-20T20:00:00+00:00", "n_fwd": 33, "forward": [
        {"arm": "FADE", "series": "KXNBASPREAD", "bucket": "0-2h", "fills": 21, "games": 12, "net": 0.03, "lo": -0.15, "hi": 0.25, "judgeable": True},
        {"arm": "FADE", "series": "KXNBASPREAD", "bucket": "2-6h", "fills": 7, "games": 5, "net": 0.2, "lo": 0.1, "hi": 0.3, "judgeable": False}]}
    b = pb.realised_block(look)
    assert b["basis"] == "realised" and b["loose_cells"] == 1 and b["cells"][1]["loose"] is False   # 5 games: below the judged n
    assert all(c["middle"] is None and c["strict"] is None for c in b["cells"])
    assert pb.realised_block(None)["cells"] == []


def test_mechanics_regression_finds_a_spread_cost():
    rows = []
    for i in range(200):
        wide = i % 2
        ask, bid = (0.64, 0.56) if wide else (0.61, 0.59)
        rows.append(_row(i, "NBA_SPREAD", "KXNBASPREAD", 1 if i % 3 else 0, ask=ask, bid=bid))
    doc = pb.leaf_results(pb._prep(rows))
    m = doc["mechanics"]["RIDE"]
    assert m["features"][0] == "spread_c" and m["coef"][0] < 0   # a wider spread costs a taker contract net
    assert m["se"] is not None and m["held_rows"] > 0 and m["skill"] is not None


# ---------------------------------------------------------------- D6 reads it lazily and the old rules are unchanged
def test_importing_shadow_route_does_not_load_the_module():
    code = ("import sys; import prediction_market_bot.decision_trees.shadow_route as s; "
            "import prediction_market_bot.decision_trees.coverage; "
            "sys.exit(1 if any(m.endswith('evidence.profit_bands') for m in sys.modules) else 0)")
    assert subprocess.run([sys.executable, "-c", code], env={**os.environ, "PYTHONPATH": "src"}, cwd=os.getcwd()).returncode == 0


def _fl(doc_cells):
    return {"schema": pb.SCHEMA, "cells": doc_cells}


def test_d6_layers_without_a_doc_is_byte_identical_and_with_a_doc_adds_the_band():
    base = coverage.d6_layers()
    assert all("l5_band" not in c and "wired_by_band" not in c for c in base)
    mt, band = base[0]["market_type"], base[0]["band"]
    doc = _fl({f"{mt}|{band}": {"sport": base[0]["sport"], "flags": {"loose": True, "middle": False, "strict": False}, "highest": "loose"}})
    withb = coverage.d6_layers(profit_bands_doc=doc)
    strip = lambda cs: [{k: v for k, v in c.items() if k not in ("l5_band", "wired_by_band")} for c in cs]
    assert strip(withb) == base   # layers, wired, l5: unchanged; the range is additive
    c0 = withb[0]
    assert c0["l5_band"]["loose"] is True and c0["l5_band"]["strict"] is False
    assert all(c["l5_band"]["highest"] is None for c in withb[1:])
    s = coverage.d6_summary(withb)
    assert s["layer5_bands"] == {"loose": 1, "middle": 0, "strict": 0}
    assert set(s["wired_range"]) == {"strict", "middle", "loose"} and s["wired_point_estimate_old"] == s["wired"]
    assert "wired_range" not in coverage.d6_summary(base)


def test_wired_by_band_needs_the_other_six_layers():
    cells = [{"sport": "NBA", "layers": [True] * 7, "wired": True, "n_layers": 7,
              "l5_band": {"loose": True, "middle": True, "strict": False}, "wired_by_band": {"loose": True, "middle": True, "strict": False}},
             {"sport": "NBA", "layers": [True, True, True, True, True, True, False], "wired": False, "n_layers": 6,
              "l5_band": {"loose": True, "middle": False, "strict": False}, "wired_by_band": {"loose": False, "middle": False, "strict": False}}]
    s = coverage.d6_summary(cells)
    assert s["wired_range"] == {"strict": 0, "middle": 1, "loose": 1} and s["layer5_bands"]["loose"] == 2


def test_cell_flags_and_load(tmp_path):
    doc = _fl({"NBA_SPREAD|T1": {"sport": "NBA", "flags": {"loose": True, "middle": True, "strict": False}, "highest": "middle"}})
    assert pb.cell_flags(doc)[("NBA_SPREAD", "T1")]["middle"] is True
    assert pb.cell_flags(None) == {}
    p = tmp_path / "r.json"
    p.write_text(json.dumps(doc))
    assert pb.load(str(p))["schema"] == pb.SCHEMA and pb.load(str(tmp_path / "missing.json")) is None
    p.write_text(json.dumps({"schema": 99}))
    assert pb.load(str(p)) is None


# ---------------------------------------------------------------- the read script and its allowlist
def test_read_script_writes_its_own_result_file_and_prints_counts(tmp_path):
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    by_file = {}
    for r in _corpus():
        by_file.setdefault(f"NBA_{r['market_type']}_T1.jsonl", []).append(r)
    for name, rs in by_file.items():
        (d / name).write_text("\n".join(json.dumps(r) for r in rs) + "\n")
    out = tmp_path / "res" / "result.json"
    r = subprocess.run([sys.executable, "scripts/profit_bands_read.py", "--shadow-dir", str(tmp_path / "shadow"), "--nhl-dir", str(tmp_path / "nhl"),
                        "--out", str(out), "--look-dir", str(tmp_path), "--no-fills", "--forward-looks", str(tmp_path / "none.json")], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    brief = json.loads(r.stdout)
    doc = json.loads(out.read_text())
    assert brief["cells"]["strict"] == 1 and doc["range_cells"] == [1, 1, 1] and len(r.stdout) < 30000
    assert "leaves" in doc and "cells" in doc and brief["fills_mechanics"].startswith("fills skipped")


def test_box_task_is_allowlisted_and_read_only():
    sys.path.insert(0, "scripts")
    import box_tasks
    assert box_tasks.TASKS["profit_bands_read"].endswith("scripts/profit_bands_read.py")


# ---------------------------------------------------------------- W146.1: a LEAF-MAP-FWD leaf that earned its arm is strict
def _look(tid="L|NFL|NFL_SPREAD|T3|4|down", **kw):
    v = {"kind": "leaf", "scored": True, "bh": True, "lo90": 0.0448, "hi90": 0.1041, "mean": 0.075, "p_gt0": 0.0005, "games": 39,
         "rows": 116, "arm": "RIDE", "scored_at": "2026-12-05T08:50Z"}
    v.update(kw)
    return {tid: v}


def test_forward_earned_takes_only_bh_rejected_scored_leaf_tests_with_the_interval_above_zero():
    looks = {"looks": {**_look(),
                       **_look("L|NFL|NFL_SPREAD|T3|3|down", bh=False, lo90=0.0113),           # interval above 0, not BH-rejected
                       **_look("L|NFL|NFL_TEAM_TOTAL|T3|3|up", lo90=-0.01),                    # BH flag set but interval spans 0
                       **_look("FAM|NFL|NFL_MONEYLINE", kind="family"),                         # a family lead is not a leaf
                       **_look("L|NHL|NHL_PUCK_LINE|T3|2|up", scored=False)}}                   # reached n, took no position
    assert list(pb.forward_earned(looks)) == ["NFL|NFL_SPREAD|T3|4|down"]
    assert list(pb.forward_earned(looks["looks"])) == ["NFL|NFL_SPREAD|T3|4|down"]              # the inner dict works too
    assert pb.forward_earned(None) == {} and pb.forward_earned({}) == {}


def test_forward_earned_leaf_is_all_three_bands_whatever_v2_chose_for_it():
    assert pb.bands_of(_rec(arm="NO_BET", games=0, mean=None, lo=None, p_pos=None), False, judged_forward=True) == \
        {"loose": True, "middle": True, "strict": True}
    assert pb.bands_of(_rec(games=0, mean=None, lo=None, p_pos=None), False)["strict"] is False   # without the look: unchanged


def test_leaf_results_marks_the_earned_leaf_and_adds_it_when_the_pre_cut_corpus_never_saw_it():
    fwd = pb.forward_earned(_look())
    doc = pb.leaf_results(pb._prep(_corpus()), judged_forward=fwd)       # the synthetic corpus has no NFL leaf at all
    nfl = [l for l in doc["leaves"] if l["leaf"] == "NFL|NFL_SPREAD|T3|4|down"]
    assert len(nfl) == 1 and nfl[0]["from_forward"] and nfl[0]["flags"] == {"loose": True, "middle": True, "strict": True}
    assert nfl[0]["highest"] == "strict" and nfl[0]["forward"]["lo90"] == 0.0448 and nfl[0]["forward"]["games"] == 39
    assert doc["forward_earned"] == ["NFL|NFL_SPREAD|T3|4|down"]
    other = [l for l in doc["leaves"] if l["leaf"] != nfl[0]["leaf"]]
    base = pb.leaf_results(pb._prep(_corpus()))
    assert [l["flags"] for l in other] == [l["flags"] for l in base["leaves"]]   # nothing else moves


def test_build_counts_the_earned_cell_at_the_strict_end_of_the_range():
    fwd = pb.forward_earned(_look())
    plain = pb.build(pb.leaf_results(pb._prep(_corpus())), {}, None, "2026-12-05T00:00:00Z")
    earned = pb.build(pb.leaf_results(pb._prep(_corpus()), judged_forward=fwd), {}, None, "2026-12-05T00:00:00Z")
    assert [c - p for c, p in zip(earned["range_cells"], plain["range_cells"])] == [1, 1, 1]
    assert earned["cells"]["NFL_SPREAD|T3"]["highest"] == "strict" and earned["counts"]["by_sport"]["NFL"]["strict"] == 1
    assert pb.summary(earned)["forward_earned_leaves"] == ["NFL|NFL_SPREAD|T3|4|down"]
    assert pb.cell_flags(earned)[("NFL_SPREAD", "T3")]["highest"] == "strict"


def test_the_recorded_looks_file_gives_the_one_earned_leaf():
    got = pb.load_forward_looks(pb.FORWARD_LOOKS)
    assert list(got) == ["NFL|NFL_SPREAD|T3|4|down"] and got["NFL|NFL_SPREAD|T3|4|down"]["arm"] == "RIDE"
    assert pb.load_forward_looks("/nonexistent/looks.json") == {}


def test_read_script_passes_the_recorded_looks_in_so_the_earned_leaf_is_strict(tmp_path):
    looks = tmp_path / "looks.json"
    looks.write_text(json.dumps({"looks": _look()}))
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    by_file = {}
    for r in _corpus():
        by_file.setdefault(f"NBA_{r['market_type']}_T1.jsonl", []).append(r)
    for name, rs in by_file.items():
        (d / name).write_text("\n".join(json.dumps(r) for r in rs) + "\n")
    out = tmp_path / "res" / "result.json"
    r = subprocess.run([sys.executable, "scripts/profit_bands_read.py", "--shadow-dir", str(tmp_path / "shadow"), "--nhl-dir", str(tmp_path / "nhl"),
                        "--out", str(out), "--look-dir", str(tmp_path), "--no-fills", "--forward-looks", str(looks)], capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    brief = json.loads(r.stdout)
    assert brief["cells"]["strict"] == 2 and brief["range_cells"] == [2, 2, 2]                 # the NBA spread cell + the earned NFL cell
    assert brief["forward_earned_leaves"] == ["NFL|NFL_SPREAD|T3|4|down"]
