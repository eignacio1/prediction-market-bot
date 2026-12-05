"""W145.2 (B-142): the Look 3 cut and the A/B reader. Fixtures with a KNOWN split are recovered; Look 2's output is unchanged."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.decision_trees import placement_branch as pb  # noqa: E402
import box_tasks  # noqa: E402

T = "2026-12-09T00:00:00Z"
EARLY, LATE = "2026-12-08T12:00:00+00:00", "2026-12-09T06:00:00+00:00"


def rec(oid, game, half, *, arm="FADE", sport="NBA", filled=True, price=0.4, fee=0.0, won=True, k=1.0, ts=LATE, hours=3.0, placement=None,
        series="KXNBASPREAD"):
    r = {"order_id": oid, "arm": arm, "sport": sport, "ts": ts, "ticker": f"{series}-{game}-AAA5", "series": series, "side": "yes",
         "hours": hours, "placement": placement or "rest_touch", "filled": filled, "contracts": k if filled else 0.0,
         "fill_price": price if filled else None, "fee_per_contract": fee if filled else None, "won": won}
    ab = {"ab_arm": half, "T_switch": T, "ab_game": game}
    return r, ab


def build(specs):
    recs, ab = [], {}
    for s in specs:
        r, a = rec(**s)
        recs.append(r)
        ab[r["order_id"]] = a
    return recs, ab


def split_fixture(f_branch=(3, 5), f_control=(0, 2), won_branch=True, won_control=True, games=40, per=10, **kw):
    """Known split: branch fills 4 of 10 orders per game on average (alternating 3 / 5), control 1 of 10 (0 / 2). Net per contract is
    constant per half (0.6 when won at 0.4, no fee; -0.4 when lost) so the net difference is exact."""
    specs = []
    n = 0
    for g in range(games):
        for half, fs, won in (("branch", f_branch, won_branch), ("control", f_control, won_control)):
            f = fs[g % 2]
            for i in range(per):
                n += 1
                specs.append(dict(oid=f"o{n}", game=f"G{half[0]}{g}", half=half, filled=i < f, won=won, **kw))
    return build(specs)


# ---- the A/B reader recovers a known split ------------------------------------------------------------------------------------------
def test_known_split_is_recovered_and_passes():
    recs, ab = split_fixture()
    res = ar.read_ab(recs, ab, T, n_fill=100, n_net=20, b=500)
    c = res["comparison"]["ALL fade+model_fade"]
    assert c["orders_branch"] == c["orders_control"] == 400 and c["games_branch"] == c["games_control"] == 40
    assert c["fill_diff"]["est"] == pytest.approx(0.30, abs=1e-9) and c["fill_diff"]["lo"] > 0.2
    assert c["net_diff"]["est"] == pytest.approx(0.0, abs=1e-9) and c["net_diff"]["lo"] > -ar.DELTA
    assert c["p1_pass"] and c["p2_pass"] and c["verdict"].startswith("pass") and not c["harm_boundary_crossed"]


def test_net_loss_beyond_delta_is_not_passed_and_crosses_the_harm_boundary():
    recs, ab = split_fixture(won_branch=False)  # branch nets -0.4, control +0.6: a 1.0 loss
    c = ar.read_ab(recs, ab, T, n_fill=100, n_net=20, b=500)["comparison"]["ALL fade+model_fade"]
    assert c["net_diff"]["est"] == pytest.approx(-1.0) and c["p1_pass"] and not c["p2_pass"]
    assert c["verdict"] == "not passed" and c["harm_boundary_crossed"]


def test_unjudged_below_n_hides_the_fill_rate():
    recs, ab = split_fixture()
    res = ar.read_ab(recs, ab, T, n_fill=2108, n_net=15462, b=200)
    c = res["comparison"]["ALL fade+model_fade"]
    assert c["verdict"] == "unjudged" and c["p1_pass"] is None and c["p2_pass"] is None and c["fill_diff"] is None
    assert "unjudged" in ar.render(res) and "fill-rate diff unjudged" in ar.render(res)
    assert c["net_diff"] is not None  # net is an interval at every look


def test_judged_n_defaults_are_the_preregistered_numbers():
    assert (ar.N_FILL_RATE, ar.N_NET, ar.DELTA, ar.Q, ar.LEAD_CONTRACTS, ar.LEAD_GAMES) == (2108, 15462, 0.02, 0.10, 310, 30)


def test_invariance_arms_are_a_check_not_in_the_comparison():
    recs, ab = split_fixture()
    r2, a2 = split_fixture(arm="RIDE", games=10)
    for r in r2:
        r["order_id"] = "R" + r["order_id"]
    ab.update({"R" + k: v for k, v in a2.items()})
    res = ar.read_ab(recs + r2, ab, T, n_fill=100, n_net=20, b=300)
    assert res["comparison"]["ALL fade+model_fade"]["orders_branch"] == 400  # RIDE not counted
    inv = res["invariance_check"]["NBA"]
    assert inv["orders_branch"] == 100 and "p1" not in inv and "p2" not in inv


def test_pre_switch_and_unlabelled_orders_are_not_in_the_ab():
    recs, ab = split_fixture(games=4)
    recs[0]["order_id"] = "x1"
    ab["x1"] = {"ab_arm": "pre_switch", "T_switch": T, "ab_game": "Z"}
    recs.append({**recs[1], "order_id": "x2"})  # an order with no ab fields at all
    res = ar.read_ab(recs, ab, T, n_fill=1, n_net=1, b=100)
    assert res["population"]["pre_switch_not_in_ab"] == 1 and res["population"]["no_ab_fields_not_in_ab"] == 1


def test_unresolved_is_excluded_not_counted_unfilled():
    recs, ab = split_fixture(games=2, per=4)
    for r in recs[:4]:
        r["filled"] = None
    res = ar.read_ab(recs, ab, T, n_fill=1, n_net=1, b=100)
    assert res["population"]["unresolved_excluded_from_rates"] == 4
    assert sum(c["orders_branch"] + c["orders_control"] for k, c in res["comparison"].items() if k == "ALL fade+model_fade") == 12


def test_bh_controls_the_family():
    assert ar.bh({"a": 0.001, "b": 0.04, "c": 0.5}, 0.10) == {"a": True, "b": True, "c": False}
    assert ar.bh({"a": 0.2, "b": 0.3}, 0.10) == {"a": False, "b": False}


# ---- the named NBA MODEL_FADE 2-6 h crossed candidate --------------------------------------------------------------------------------
def lead_specs(games, k, hours=3.0, placement="branch_cross", half="branch", won=True, sport="NBA"):
    return [dict(oid=f"L{g}{half}{placement}", game=f"LG{g}", half=half, arm="MODEL_FADE", placement=placement, hours=hours, k=k, won=won,
                 sport=sport) for g in range(games)]


def test_lead_is_descriptive_below_310_contracts_or_30_games():
    for games, k in ((40, 7.0), (20, 20.0)):  # 280 contracts / 40 games; 400 contracts / 20 games
        recs, ab = build(lead_specs(games, k) + split_fixture(games=3)[0:0] if False else lead_specs(games, k))
        ld = ar.read_ab(recs, ab, T, n_fill=1, n_net=1, b=200)["lead_nba_model_fade_2_6h_crossed"]
        assert not ld["judged"] and ld["result"] == "descriptive (below n)"


def test_lead_is_judged_at_310_contracts_and_30_games_and_only_branch_cross_counts():
    specs = lead_specs(40, 8.0) + lead_specs(40, 50.0, placement="rest_touch") + lead_specs(40, 50.0, half="control") \
        + lead_specs(40, 50.0, hours=7.0) + lead_specs(40, 50.0, sport="NHL")
    for s in specs[40:]:
        s["oid"] += "z" + str(id(s))
    recs, ab = build(specs)
    ld = ar.read_ab(recs, ab, T, n_fill=1, n_net=1, b=300)["lead_nba_model_fade_2_6h_crossed"]
    assert ld["contracts"] == 320.0 and ld["games"] == 40 and ld["judged"]
    assert ld["net"]["est"] == pytest.approx(0.6) and ld["result"] == "supports"


def test_lead_does_not_support_when_interval_is_below_zero():
    recs, ab = build(lead_specs(40, 8.0, won=False))
    assert ar.read_ab(recs, ab, T, n_fill=1, n_net=1, b=300)["lead_nba_model_fade_2_6h_crossed"]["result"].startswith("does not support")


# ---- look_3_cut ---------------------------------------------------------------------------------------------------------------------
def cut_fixture():
    specs = [dict(oid="a", game="G1", half="pre_switch", ts=EARLY), dict(oid="b", game="G2", half="branch", ts=LATE),
             dict(oid="c", game="G3", half="control", ts=LATE), dict(oid="d", game="G4", half="control", ts=EARLY)]  # d: label says A/B, ts early
    recs, ab = build(specs)
    return recs, ab


def test_cut_drops_every_order_from_t_switch_on_and_every_ab_labelled_order():
    recs, ab = cut_fixture()
    kept, info = ar.look_3_cut(recs, ab, T)
    assert [r["order_id"] for r in kept] == ["a"] and all(not (set(ar.AB_KEYS) & set(r)) for r in kept)
    assert info["dropped_orders"] == 3 and info["dropped_by_ts"] == 2 and info["dropped_by_ab_label_only"] == 1 and info["t_switch"] == T
    assert not pb.placed_before_switch(LATE, T) and pb.placed_before_switch(EARLY, T)


def test_cut_refuses_when_orders_carry_the_switch_and_none_is_given():
    recs, ab = cut_fixture()
    with pytest.raises(ar.CutRefused, match="no T_switch was given"):
        ar.look_3_cut(recs, ab, None)
    with pytest.raises(ar.CutRefused):  # one order with only ab_arm is enough
        ar.look_3_cut(recs, {"a": {"ab_arm": "branch", "T_switch": None, "ab_game": None}}, None)


def test_cut_refuses_when_sources_disagree():
    recs, ab = cut_fixture()
    with pytest.raises(ar.CutRefused, match="request says"):
        ar.look_3_cut(recs, ab, "2026-12-10T00:00:00Z")
    ab["a"]["T_switch"] = "2026-12-11T00:00:00Z"
    with pytest.raises(ar.CutRefused, match="different T_switch"):
        ar.look_3_cut(recs, ab, T)
    with pytest.raises(ar.CutRefused, match="not evidenced"):
        ar.look_3_cut(recs, {"a": {k: None for k in ar.AB_KEYS}}, T)
    with pytest.raises(ar.CutRefused, match="not ISO"):
        ar.look_3_cut(recs, ab, "tuesday")


def test_cut_with_no_switch_anywhere_changes_nothing():
    recs, _ = cut_fixture()
    kept, info = ar.look_3_cut(recs, {r["order_id"]: {k: None for k in ar.AB_KEYS} for r in recs}, None)
    assert kept == recs and info["t_switch"] is None and info["dropped_orders"] == 0


def test_switch_request_file(tmp_path):
    p = tmp_path / "SWITCH_REQUEST.md"
    assert ar.read_switch_request(p) is None
    p.write_text("# Switch\nApproved by Earl.\nT_switch: 2026-12-09T00:00:00Z\n")
    assert ar.read_switch_request(p) == T
    p.write_text("no time here")
    with pytest.raises(ar.CutRefused):
        ar.read_switch_request(p)
    p.write_text("T_switch: 2026-12-09T00:00:00Z\nT_switch: 2026-12-10T00:00:00Z\n")
    with pytest.raises(ar.CutRefused, match="more than one"):
        ar.read_switch_request(p)


def test_load_ab_fields_reads_the_log_by_order_id(tmp_path):
    log = tmp_path / "orders.jsonl"
    rows = [{"event": "arm_order", "ok": True, "order_id": "A", "ab_arm": "branch", "T_switch": T, "ab_game": "G1", "ts": LATE},
            {"event": "arm_order", "ok": True, "order_id": "B", "ts": EARLY},
            {"event": "arm_order", "ok": False, "order_id": "C", "ab_arm": "branch"}, {"event": "other", "order_id": "D"}]
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    got = ar.load_ab_fields(log)
    assert set(got) == {"A", "B"} and got["A"] == {"ab_arm": "branch", "T_switch": T, "ab_game": "G1"} and got["B"]["ab_arm"] is None


def test_ab_keys_are_exactly_what_arm_orders_writes():
    a = pb.assignment("KXNBASPREAD-26DEC10PHIATL", T, datetime(2026, 12, 9, 1, tzinfo=timezone.utc))
    assert set(a) == set(ar.AB_KEYS)


def test_no_ab_yet_is_a_clean_read():
    recs, _ = cut_fixture()
    res = ar.read_ab(recs, {r["order_id"]: {k: None for k in ar.AB_KEYS} for r in recs}, None)
    assert res["status"].startswith("no A/B yet") and "no A/B yet" in ar.render(res)


# ---- scripts, allowlist, and Look 2 untouched -----------------------------------------------------------------------------------------
def test_script_refuses_before_any_venue_call(tmp_path, monkeypatch, capsys):
    import ab_read as script
    import look_3_cut as l3
    log = tmp_path / "orders.jsonl"
    log.write_text(json.dumps({"event": "arm_order", "ok": True, "order_id": "A", "ab_arm": "branch", "T_switch": T, "ab_game": "G"}) + "\n")
    monkeypatch.setattr(ar, "SWITCH_REQUEST", tmp_path / "nope.md")
    monkeypatch.setattr(script, "LOG", log)
    assert script.main() == 2 and "REFUSED" in capsys.readouterr().out
    monkeypatch.setattr(l3.ee, "LOG", log)
    assert l3.main() == 2 and '"REFUSED"' in capsys.readouterr().out


def test_script_with_no_switch_exits_clean(tmp_path, monkeypatch, capsys):
    import ab_read as script
    log = tmp_path / "orders.jsonl"
    log.write_text(json.dumps({"event": "arm_order", "ok": True, "order_id": "A", "ts": EARLY}) + "\n")
    monkeypatch.setattr(ar, "SWITCH_REQUEST", tmp_path / "nope.md")
    monkeypatch.setattr(script, "LOG", log)
    assert script.main() == 0 and "no A/B yet" in capsys.readouterr().out


def test_allowlisted_read_only_and_look_3_cut_is_exempt_from_the_wait_line():
    assert box_tasks.TASKS["ab_read"].endswith("scripts/ab_read.py") and box_tasks.TASKS["look_3_cut"].endswith("scripts/look_3_cut.py")
    assert "look_3_cut" in box_tasks.MEM_WAIT_EXEMPT  # its first output line is the JSON header the Look 3 parser reads
    for t in ("ab_read", "look_3_cut"):
        assert not any(w in box_tasks.TASKS[t] for w in (">", "rm ", "systemctl", "git ", "tee"))


def test_look_2_output_is_byte_identical_and_the_cut_with_no_switch_matches_the_export(tmp_path, monkeypatch):
    """Look 2 imports exec_fills.py, look_1_run.py, exec_fills_export.py and fill_join.py; none is edited. Re-running Look 1's runner over the
    committed fixture reproduces, byte for byte, the output recorded before this block's first edit, and the Look 3 export with no switch is the Look 2 export."""
    d = ROOT / "12_EXPLORATORY" / "edge_location" / "exec_fills"
    monkeypatch.syspath_prepend(str(d))
    monkeypatch.syspath_prepend(str(ROOT / "12_EXPLORATORY"))
    import look_1_run as l1
    out = tmp_path / "r.json"
    monkeypatch.setattr(l1, "safe_out", lambda p: p)
    l1.main(str(d / "look_1_recs.json"), str(out))
    golden = json.loads((ROOT / "tests" / "fixtures" / "w145_2_look2_golden.json").read_text())  # recorded before any W145.2 edit
    assert hashlib.sha256(out.read_text().encode()).hexdigest() == golden["sha256"]
    import exec_fills_export as ee
    recs = [json.loads(x) for x in (d / "look_1_recs.json").read_text().splitlines() if x.strip()]
    kept, _ = ar.look_3_cut(recs, {}, None)
    assert ee.export_rows(kept) == ee.export_rows(recs)
