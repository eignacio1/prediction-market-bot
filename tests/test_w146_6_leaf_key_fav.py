"""W146.6: the favoured-side leaf key challenger (LEAF-KEY-FAV-FWD), built as pre-registered. v1 (retro_route.leaf_key) is untouched."""
import json
import re
import subprocess
import sys
from pathlib import Path

from prediction_market_bot.quant import leaf_key_fav as lkf
from prediction_market_bot.quant import leaf_map_forward as lmf
from prediction_market_bot.quant import retro_route as rr

REPO = Path(__file__).resolve().parents[1]


def _row(mid, move=None, mt="NFL_SPREAD", i=1, y=1.0, start="2026-12-06T18:00:00Z", band="T3", p=None, run="r1"):
    return {"sport": "NFL", "market_type": mt, "band": band, "market_ticker": "KXNFLSPREAD-G%d-T%d" % (i, i), "run_id": run,
            "event_ticker": "KXNFLSPREAD-G%d" % i, "mid": mid, "yes_bid": mid - 0.01, "yes_ask": mid + 0.01, "y": y,
            "ts_utc": "2026-12-06T10:00:00Z", "start_time_utc": start, "p_yes": p, "move": move}


def test_signed_on_the_favoured_side():
    assert lkf.fav_move_bin(_row(0.70, +0.02)) == "firmed"      # YES favoured, YES rose
    assert lkf.fav_move_bin(_row(0.70, -0.02)) == "weakened"
    assert lkf.fav_move_bin(_row(0.30, -0.02)) == "firmed"      # NO favoured (price 0.70), YES fell = NO rose
    assert lkf.fav_move_bin(_row(0.30, +0.02)) == "weakened"
    assert lkf.fav_move_bin(_row(0.70, 0.004)) == "flat" and lkf.fav_move_bin(_row(0.30, -0.004)) == "flat"
    assert lkf.fav_move_bin(_row(0.70, None)) == "na"


def test_flat_band_is_the_same_edge_on_both_sides():
    b = rr.FLAT_BAND
    for mid in (0.70, 0.30):
        assert lkf.fav_move_bin(_row(mid, b)) == lkf.fav_move_bin(_row(1 - mid, -b)) == ("firmed" if mid > 0.5 else "weakened")
    assert lkf.fav_move_bin(_row(0.70, b)) == "firmed" and lkf.fav_move_bin(_row(0.70, -b)) == "weakened"


def test_same_bins_and_cell_as_v1_only_the_move_differs():
    for mid in (0.12, 0.3, 0.45, 0.5, 0.55, 0.7, 0.9):
        for mv in (None, 0.0, 0.01, -0.01):
            r = _row(mid, mv)
            assert lkf.leaf_key_fav(r)[:4] == rr.leaf_key(r)[:4]


def test_v1_down_with_no_favoured_is_favoured_side_firmed_the_earned_leaf_case():
    r = _row(0.12, -0.02)          # NO favoured at 0.88, YES mid fell: v1 "down"; the favourite FIRMED
    assert rr.leaf_key(r)[3:] == (4, "down") and lkf.leaf_key_fav(r)[3:] == (4, "firmed")
    assert lkf.leaf_id_fav(r) == "NFL|NFL_SPREAD|T3|4|firmed"
    twin = _row(0.88, -0.02)       # YES favoured at 0.88, YES fell: v1 "down" too; the favourite WEAKENED
    assert rr.leaf_key(twin) == rr.leaf_key(r) and lkf.leaf_key_fav(twin)[4] == "weakened"


def test_every_yes_favoured_row_maps_one_to_one_from_v1():
    for mid in (0.5, 0.6, 0.85):
        for mv in (None, 0.0, 0.01, -0.01):
            r = _row(mid, mv)
            assert lkf.V1_TO_FAV_YES_FAVOURED[rr.move_bin(r)] == lkf.fav_move_bin(r)


def test_moneyline_check_is_measured_not_assumed():
    ok = [_row(0.62, mv, mt="NFL_MONEYLINE", i=i) for i, mv in enumerate((None, 0.0, 0.02, -0.02))]
    assert lkf.moneyline_check(ok)["unchanged"] is True
    both_under_half = _row(0.48, -0.02, mt="NFL_MONEYLINE", i=9)  # dedupe can keep a 0.48 when its twin is 0.47: NO-favoured, sign flips
    rep = lkf.moneyline_check(ok + [both_under_half])
    assert rep["unchanged"] is False and rep["no_favoured_rows"] == 1 and rep["relabelled_rows"] == 1
    assert lkf.moneyline_check([_row(0.3, -0.02)])["moneyline_rows"] == 0  # non-moneyline rows are not counted


def test_arms_are_untouched_and_pot_of_gold_only_where_priced():
    r = _row(0.9, -0.02, p=0.7)
    nets = lkf.all_arm_nets(r)
    assert {k: nets[k] for k in rr.ARMS} == rr.arm_nets(r)
    assert nets["POT_OF_GOLD"] == rr.extra_nets(r)["POT_OF_GOLD"] and nets["POT_OF_GOLD"] is not None
    assert lkf.all_arm_nets(_row(0.5, 0.0))["POT_OF_GOLD"] is None


def test_boot_pairs_equals_retro_route_boot_ci():
    by = {"g%d" % i: [0.1 * (i % 3) - 0.05, -0.02 * i, 0.03] for i in range(12)}
    pairs = {g: [sum(v), len(v)] for g, v in by.items()}
    a = rr.boot_ci(by, n=500, seed=146)
    b = lkf.boot_pairs(pairs, n=500, seed=146)
    assert all(abs(x - y) < 1e-12 for x, y in zip(a, b))


def _fwd_rows(n_games, arm_mid=0.12):
    return [_row(arm_mid, -0.02, i=i, y=0.0) for i in range(n_games)]


def test_nothing_is_summarized_below_judged_n_and_a_recorded_look_is_never_rescored():
    acc, games = {}, {}
    from collections import defaultdict
    games = defaultdict(set)
    lkf.forward_accumulate(_fwd_rows(lkf.N_LEAF_ARM - 1), acc, games)
    assert lkf.due(acc, {}) == [] and lkf.first_looks(acc, {}) == {}
    acc, games = {}, defaultdict(set)
    lkf.forward_accumulate(_fwd_rows(lkf.N_LEAF_ARM), acc, games)
    new = lkf.first_looks(acc, {}, now="2026-12-06T00:00Z")
    t = lkf.test_id("NFL|NFL_SPREAD|T3|4|firmed", "RIDE")
    assert t in new and new[t]["games"] == lkf.N_LEAF_ARM and new[t]["scored"] is True and new[t]["scored_at"]
    assert lkf.first_looks(acc, {t: {**new[t]}}) .get(t) is None   # recorded: carried, never re-scored


def test_bh_pool_includes_recorded_looks():
    acc = {}
    from collections import defaultdict
    lkf.forward_accumulate(_fwd_rows(20, 0.12), acc, defaultdict(set))   # RIDE of a 0.88 NO-favourite that loses (y=0 means YES lost = NO won)
    recorded = {"LF|X|RIDE": {"scored": True, "p_gt0": 0.9}}
    new = lkf.first_looks(acc, recorded)
    assert all(v["bh"] in (True, False) for v in new.values())


def test_freeze_constants_match_the_prereg_freeze_record():
    text = (REPO / "12_EXPLORATORY/leaf_key_fav/PREREG.md").read_text()
    assert "Freeze record" in text
    assert lkf.FORWARD_FREEZE.strftime("%Y-%m-%dT%H:%M:%SZ") in text
    assert lkf.CORPUS_CUT == lmf.FREEZE


def test_v1_leaf_key_and_frozen_maps_are_untouched():
    import hashlib
    sha = hashlib.sha256((REPO / "src/prediction_market_bot/decision_trees/leaf_map.json").read_bytes()).hexdigest()
    assert sha == lmf.MAP_SHA256
    src = (REPO / "src/prediction_market_bot/quant/retro_route.py").read_text()
    assert re.search(r"def leaf_key\(r: dict\) -> tuple:\n    return \(r\[\"sport\"\], r\[\"market_type\"\], r\[\"band\"\], _bin\(fav_price\(r\)\), move_bin\(r\)\)", src)


def _write(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def test_script_streams_joins_history_across_bands_and_reads_no_between_rows(tmp_path):
    """Settled = one row per ticker (the Mac copy's layout); history in the raw ledger; a ticker's move crosses band files."""
    base = tmp_path / "PREGAME_SHADOW"
    nhl = tmp_path / "nhl"
    pre = "2026-11-01T18:00:00Z"
    def r(i, run, ts, mid, band, start=pre, **kw):
        x = _row(mid, None, i=i, band=band, start=start, run=run)
        x.update(ts_utc=ts, mid=mid, yes_bid=mid - 0.01, yes_ask=mid + 0.01, **kw)
        x.pop("move"); x.pop("y")
        return x
    t3 = [r(1, "a", "2026-10-30T10:00:00Z", 0.12, "T3"), r(2, "a", "2026-10-30T10:00:00Z", 0.12, "T3", start="2026-11-20T18:00:00Z")]
    t2 = [r(1, "b", "2026-10-31T10:00:00Z", 0.10, "T2")]
    _write(base / "NFL_NFL_SPREAD_T3.jsonl", t3)
    _write(base / "NFL_NFL_SPREAD_T2.jsonl", t2)
    _write(base / "settled" / "NFL_NFL_SPREAD_T3.jsonl", [{**t3[0], "y": 0.0}, {**t3[1], "y": 0.0}])
    _write(base / "settled" / "NFL_NFL_SPREAD_T2.jsonl", [{**t2[0], "y": 0.0}])
    out = tmp_path / "out" / "result.json"
    p = subprocess.run([sys.executable, str(REPO / "scripts/leaf_key_fav_read.py"), "--shadow", str(base), "--nhl", str(nhl),
                        "--looks", str(tmp_path / "none.json"), "--out", str(out)], capture_output=True, text=True, cwd=str(REPO))
    assert p.returncode == 0, p.stderr
    res = json.loads(out.read_text())
    lb = res["lookback_pre_cut_descriptive_not_a_verdict"]
    assert res["skipped"].get("between_cut_and_freeze") == 2          # the 2026-11-20 game (a row in settled and in the raw ledger) is LEAF-MAP-FWD's, dropped unread
    by_leaf = {t["v1_leaf"]: t for t in lb["split_table"]}
    # ticker 1's T2 row follows its T3 row: mid 0.12 -> 0.10 is a YES move of -0.02, a NO-favoured "down" = favourite firmed, across two band files
    assert by_leaf["NFL|NFL_SPREAD|T2|4|down"]["children"]["firmed"]["no_fav_rows"] == 1
    assert by_leaf["NFL|NFL_SPREAD|T3|4|na"]["rows"] == 1
    assert res["forward"]["rows_after_dedupe"] == 0 and res["forward"]["new_looks"] == {}
    assert "peak RSS" in p.stdout and res["peak_rss_mb"] > 0
