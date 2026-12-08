"""W152.4 (GG-2064, GG-2061): earned-leaf taker orders are their own row in every descriptive reader; the join labels cancel rules by lifetime.

No network. One fixture of MIXED placements (resting RIDE / FADE orders plus earned_leaf_taker RIDE / NFL / KXNFLSPREAD orders) is run through the
real fill join against a fake venue, then through every reader GG-2064 lists and every one the W152.4 trace added. Each test states the
"before" (what the pooled reader printed with the taker rows folded in) and the "after".
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import arm_funnel_read as afr  # noqa: E402
import arm_orders_read as aor  # noqa: E402
import capacity_read as cap  # noqa: E402
import demo_fill_forward_report as dfr  # noqa: E402
import distance_to_optimum as dto  # noqa: E402
import fill_join_read as fjr  # noqa: E402
import placement_brief_read as pbr  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_model as fm  # noqa: E402
from prediction_market_bot.c5_execution.placement import join as pj  # noqa: E402
from prediction_market_bot.c5_execution.placement import model as pm  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402

TAKER = pj.TAKER
E = fj.EPOCH
T0 = E + timedelta(days=30)          # after the 12-08 flip is not needed: the readers key on the tag, not the date
NOW = T0 + timedelta(days=2)
NFL = "KXNFLSPREAD-26DEC07AAABBB-AAA3"
NBA = "KXNBAGAME-26DEC07CCCDDD-CCC"


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def order(oid, tk=NFL, side="yes", arm="RIDE", sport="nfl", dt=0, placement=None, py=0.5, **extra):
    r = {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(T0 + timedelta(minutes=dt)), "arm": arm, "sport": sport,
         "ticker": tk, "side": side, "entry_price": py if side == "yes" else 1 - py, "price_yes": py, "stake_usd": 10.0,
         "leaf_id": "L|NFL|NFL_SPREAD|T3|4|down", "hours_to_start": 3.0, **extra}
    if placement:
        r["placement"] = placement
    return r


def taker(oid, side="yes", dt=0):
    return order(oid, side=side, dt=dt, placement=TAKER, taker_lifetime_s=20)


def fill(oid, price, n, t, is_taker=False):
    return {"order_id": oid, "created_time": iso(t), "yes_price_dollars": str(price), "no_price_dollars": str(round(1 - price, 4)),
            "count_fp": str(n), "is_taker": is_taker, "ticker": "x", "fee_cost_dollars": "0.02"}


class Venue:
    def __init__(self, fills, setts, page=3):
        self.fills, self.setts, self.page = fills, setts, page

    def get(self, path, params=None, authenticated=False):
        if path in ("/portfolio/fills", "/portfolio/settlements"):
            key = path.split("/")[-1]
            data = self.fills if key == "fills" else self.setts
            i = int((params or {}).get("cursor") or 0)
            return True, {key: data[i:i + self.page], "cursor": str(i + self.page) if i + self.page < len(data) else None}
        return False, {"error": "404"}


# resting book: r1 filled win, r2 unfilled (would have won), r3 NO filled lose, f1 FADE unfilled, n1 NBA RIDE filled lose
REST = [order("r1", dt=1), order("r2", dt=2), order("r3", side="no", dt=3), order("f1", arm="FADE", dt=4),
        order("n1", tk=NBA, sport="nba", dt=5)]
# taker book (the earned leaf): t1 win, t2 NO lose, t3 win; every one fills (it crosses)
TAKE = [taker("t1", dt=6), taker("t2", side="no", dt=7), taker("t3", dt=8)]
FILLS = [fill("zzz", 0.5, 1, T0 - timedelta(minutes=1)),  # sets the venue horizon before every order
         fill("r1", 0.50, 20, T0 + timedelta(minutes=2)), fill("r3", 0.50, 20, T0 + timedelta(minutes=4)),
         fill("n1", 0.50, 20, T0 + timedelta(minutes=6)),
         fill("t1", 0.62, 16, T0 + timedelta(minutes=7), True), fill("t2", 0.62, 16, T0 + timedelta(minutes=8), True),
         fill("t3", 0.62, 16, T0 + timedelta(minutes=9), True)]
SETTS = [{"ticker": NFL, "market_result": "yes"}, {"ticker": NBA, "market_result": "no"}]


def run(orders):
    slim = [{**o, "ordered": fj.ordered_contracts(o)} for o in orders]
    return fj.run(slim, Venue(FILLS, SETTS).get, NOW)


def pooled(res):
    return {k: res[k] for k in ("books", "sports", "all")}


# ---------------------------------------------------------------- the shared predicate

def test_tag_matches_the_taker_module_and_rest_default():
    assert TAKER == elt.PLACEMENT
    assert pj.is_taker({"placement": TAKER}) and not pj.is_taker({"placement": "rest_touch"}) and not pj.is_taker({})


# ---------------------------------------------------------------- (E1-E3) fill_join.tables, the source of distance_to_optimum

def test_fill_join_pooled_tables_byte_identical_and_taker_on_its_own_row():
    base, mixed = run(REST), run(REST + TAKE)
    assert "earned_leaf_taker" not in base                                    # no taker order: the output has no new key at all
    assert json.dumps(pooled(mixed), sort_keys=True) == json.dumps(pooled(base), sort_keys=True)   # byte-identical for non-taker rows
    t = mixed["earned_leaf_taker"]
    assert [x["label"] for x in t] == ["NFL spread earned-leaf taker"]
    assert (t[0]["placed"], t[0]["filled"], t[0]["fill_rate"]) == (3, 3, 1.0)
    assert t[0]["E3_win_fills"] == round(2 / 3, 4) and t[0]["E3_n_fills"] == 3 and t[0]["E3_win_nonfills"] is None
    assert t[0]["E2_before_fees"] is not None and t[0]["E2_after_fees"] < t[0]["E2_before_fees"]


def test_fill_join_counts_add_up_and_before_after():
    mixed = run(REST + TAKE)
    # BEFORE: the taker tag erased (what the reader did) pools the crossing orders into the resting RIDE NFL spread book
    old = fj.tables([{**r, "placement": "rest_touch"} for r in mixed["records"]])
    new = {k: mixed[k] for k in ("books", "sports", "all")}
    key = lambda t: next(b for b in t["books"] if (b["sport"], b["family"], b["arm"], b["side"]) == ("NFL", "spread", "RIDE", "yes"))  # noqa: E731
    assert (key(old)["placed"], key(old)["filled"], key(old)["fill_rate"]) == (4, 3, 0.75)    # pooled: a crossing fill rate
    assert (key(new)["placed"], key(new)["filled"], key(new)["fill_rate"]) == (2, 1, 0.5)     # after: the resting book alone
    assert old["all"]["placed"] == 8 and new["all"]["placed"] + mixed["earned_leaf_taker"][0]["placed"] == 8   # counts add up
    assert new["all"]["placed"] == 5 and mixed["horizon"]["orders_joined"] == 8


def test_fill_join_read_render_prints_taker_row_only_when_one_exists():
    base, mixed = run(REST), run(REST + TAKE)
    for r in (base, mixed):
        r.pop("records"); r["orders"] = {"placed_pre_epoch": 0}
    assert "TAKER" not in fjr.render(base) and "earned-leaf" not in fjr.render(base)
    txt = fjr.render(mixed)
    assert fjr.render(mixed).split("\n\nEARNED-LEAF TAKER")[0] == fjr.render({k: v for k, v in mixed.items() if k != "earned_leaf_taker"})
    assert "TAKER NFL spread earned-leaf taker" in txt and txt.count("\nTAKER ") == 1


def _fj_md(body):
    return f"# Box task `fill_join_read` - x\n\n- ran: 2026-12-09T05:00:00Z on box\n- exit code: 0\n- command: `fill_join_read.py`\n\n```\n{body}\n```\n"


def test_distance_to_optimum_prints_the_taker_row_separately(tmp_path):
    mixed = run(REST + TAKE)
    mixed.pop("records"); mixed["orders"] = {"placed_pre_epoch": 0}
    p = tmp_path / dto.BOX_D6_DIR
    p.mkdir(parents=True)
    (p / "20261209T050000Z_fill_join_read.md").write_text(_fj_md(fjr.render(mixed)))
    r = dto.parse_fill_join(_fj_md(fjr.render(mixed)))
    assert [t["book"] for t in r["taker"]] == ["NFL spread earned-leaf taker"] and r["taker"][0]["filled"] == 3
    assert r["all"]["placed"] == 5 and all("taker" not in b["book"] for b in r["books"]) and "NFL spread earned-leaf taker" not in r["sports"]
    m = {x["id"]: x for x in dto.execution(tmp_path, now=datetime(2026, 12, 10, tzinfo=timezone.utc))}
    for k in ("E1", "E2", "E3"):
        v = m[k]["value"]
        assert "ALL:" in v and " · OWN ROW, not in ALL: NFL spread earned-leaf taker: " in v
    assert "3 / 3 filled = 100.0%" in m["E1"]["value"].split("OWN ROW")[1]
    assert "ALL: 3 / 5 filled" in m["E1"]["value"]


def test_distance_to_optimum_old_result_without_taker_unchanged(tmp_path):
    base = run(REST)
    base.pop("records"); base["orders"] = {"placed_pre_epoch": 0}
    r = dto.parse_fill_join(_fj_md(fjr.render(base)))
    assert r["taker"] == []
    p = tmp_path / dto.BOX_D6_DIR
    p.mkdir(parents=True)
    (p / "20261209T050000Z_fill_join_read.md").write_text(_fj_md(fjr.render(base)))
    assert all("OWN ROW" not in x["value"] for x in dto.execution(tmp_path, now=datetime(2026, 12, 10, tzinfo=timezone.utc)))


# ---------------------------------------------------------------- (1) join.per_arm (arm_orders_read, forward report, props reader)

def test_per_arm_pooled_rows_byte_identical_and_taker_row_labelled():
    base, mixed = run(REST)["records"], run(REST + TAKE)["records"]
    for by in ("arm", "option"):
        b, m = pj.per_arm(base, by=by), pj.per_arm(mixed, by=by)
        assert {k: v for k, v in m.items() if TAKER not in k} == b                      # every non-taker row identical
        assert json.dumps({k: v for k, v in m.items() if TAKER not in k}, sort_keys=True) == json.dumps(b, sort_keys=True)
    m = pj.per_arm(mixed)
    k = f"RIDE|{TAKER}|post_epoch_all_sides"
    assert m[k]["E1_orders"] == 3 and m[k]["E1_fills"] == 3 and m[k]["label"] == "NFL spread earned-leaf taker" and m[k]["placement"] == TAKER
    # before: the pooled RIDE row held the taker's 3 fills
    assert pj.per_arm([{**r, "placement": "rest_touch"} for r in mixed])["RIDE|post_epoch_all_sides"]["E1_orders"] == 7
    assert m["RIDE|post_epoch_all_sides"]["E1_orders"] == 4


# ---------------------------------------------------------------- (2) model.fill_table / selection_table / summary

def test_model_tables_split_the_taker_cell_and_leave_the_rest_identical():
    base = pj.model_records(run(REST)["records"])
    mixed = pj.model_records(run(REST + TAKE)["records"])
    for by in (("arm",), ("arm", "sport"), ("arm", "leaf")):
        b, m = pm.summary(base, by), pm.summary(mixed, by)
        for table in ("fill", "selection", "options"):
            assert {c: v for c, v in m[table].items() if not pm.is_taker_cell(c)} == b[table]
        assert any(pm.is_taker_cell(c) for c in m["fill"]) and any(pm.is_taker_cell(c) for c in m["selection"])
        assert not any(pm.is_taker_cell(c) for c in m["options"])                       # options compare RESTING placements only
    f = pm.fill_table(mixed, ("arm",))
    assert f[f"RIDE|{TAKER}"] == {"n": 3, "fills": 3, "p_fill": 1.0, "lo": f[f"RIDE|{TAKER}"]["lo"], "hi": 1.0}
    assert f["RIDE"]["n"] == 4                                                           # r1 r2 r3 + the NBA RIDE order, not 7
    assert pm.option_table(mixed, ("arm",))["RIDE"]["no_place"]["n"] == pm.option_table(base, ("arm",))["RIDE"]["no_place"]["n"] == 4
    # placement as a key already separates it: no double suffix
    assert set(pm.fill_table(mixed, ("arm", "placement"))) == {"RIDE|rest_touch", f"RIDE|{TAKER}", "FADE|rest_touch"}


# ---------------------------------------------------------------- (3) fill_model.cell_key / fill_model

def test_fill_model_taker_cell_is_separate_listed_and_never_pooled():
    base = pj.model_records(run(REST)["records"])
    mixed = pj.model_records(run(REST + TAKE)["records"])
    b, m = fm.fill_model(base, min_orders=1), fm.fill_model(mixed, min_orders=5)
    tk = [c for c in m["cells"] if pm.is_taker_cell(c)]
    assert tk == [f"RIDE|spread|1-6h|{TAKER}"] and m["cells"][tk[0]]["n"] == 3        # listed although 3 < min_orders 5
    assert "pooled" not in m["cells"][tk[0]]
    assert fm.fill_model(mixed, min_orders=1)["arm_pool"] == b["arm_pool"]
    assert {c: v for c, v in fm.fill_model(mixed, min_orders=1)["cells"].items() if not pm.is_taker_cell(c)} == b["cells"]


def test_taker_fee_fallback_is_the_taker_fee():
    r = {"filled": True, "won": True, "price": 0.62, "fee_per_contract": None, "placement": TAKER, "series": "KXNFLSPREAD"}
    rest = {**r, "placement": "rest_touch"}
    assert fm.net_per_filled(r) < fm.net_per_filled(rest)                              # taker fee > maker fee


# ---------------------------------------------------------------- GG-2061: the join's cancel label

def test_gg2061_cancel_rule_follows_the_orders_own_lifetime():
    rows = [order("rest", dt=1), order("cross", dt=2, placement="branch_cross", placement_branch={"option": "cross", "lifetime_s": 20}),
            order("rest2", dt=3, placement="branch_rest", placement_branch={"option": "rest", "lifetime_s": None}), taker("tk", dt=4)]
    fills = [fill("zzz", 0.5, 1, T0 - timedelta(minutes=1))]
    recs = pj.records(rows, fills, lambda tk: {"result": "yes", "status": "settled"}, None, NOW)
    by = {r["order_id"]: r for r in recs}
    assert "lifetime_s" not in by["rest"] and "lifetime_s" not in by["rest2"]            # a 60 s rest order's record is unchanged
    assert by["cross"]["lifetime_s"] == 20.0 and by["tk"]["lifetime_s"] == 20.0
    mr = {r["order_id"]: r for r in pj.model_records(recs)}
    assert [mr[k]["cancel_rule"] for k in ("rest", "rest2", "cross", "tk")] == ["cancel_60s", "cancel_60s", "cancel_20s", "cancel_20s"]
    assert pm.same_cancel_rule(mr["rest"]) and not pm.same_cancel_rule(mr["cross"]) and not pm.same_cancel_rule(mr["tk"])
    # a record that never carried a lifetime keeps the old label
    assert pj.cancel_rule_of({}) == "cancel_60s" and pj.cancel_rule_of({"lifetime_s": 45.0}) == "cancel_45s"


def test_gg2061_a_crossed_order_is_not_a_60s_rest_estimate():
    """Before: a 20 s crossed order carried cancel_60s and entered the rest_touch option row. After: it is outside it."""
    crossed = {**order("c", dt=1, placement="rest_touch", taker_lifetime_s=20)}      # the tag a reader sees is the placement; lifetime decides the rule
    recs = pj.records([crossed, order("r", dt=2)], [fill("c", 0.5, 20, T0 + timedelta(minutes=2)), fill("zzz", 0.5, 1, T0 - timedelta(minutes=1))],
                      lambda tk: {"result": "yes", "status": "settled"}, None, NOW)
    mr = pj.model_records(recs)
    opt = pm.option_table(mr, ("arm",), min_n=1)["RIDE"]
    assert opt["rest_touch"]["n"] == 1                                                  # only the 60 s order; the 20 s one is excluded
    old = pm.option_table([{**r, "cancel_rule": "cancel_60s"} for r in mr], ("arm",), min_n=1)["RIDE"]
    assert old["rest_touch"]["n"] == 2


def test_gg2061_load_placed_carries_the_lifetime_as_one_scalar(tmp_path):
    p = tmp_path / "o.jsonl"
    rows = [order("a", dt=1), taker("b", dt=2), order("c", dt=3, placement="branch_cross", placement_branch={"lifetime_s": 20, "big": "x" * 500})]
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    orders, _ = fj.load_placed(p)
    by = {o["order_id"]: o for o in orders}
    assert "lifetime_s" not in by["a"] and by["b"]["lifetime_s"] == 20.0 and by["c"]["lifetime_s"] == 20.0
    assert "placement_branch" not in by["c"]                                            # the slim order stays slim
    res = fj.run(orders, Venue(FILLS, SETTS).get, NOW)
    assert {r["order_id"]: r.get("lifetime_s") for r in res["records"]} == {"a": None, "b": 20.0, "c": 20.0}


# ---------------------------------------------------------------- raw-row readers (arm_orders_read, demo_fill_forward_report)

def _ff(ids):
    return lambda oid, tk: {"fills": 20, "settled": True, "won": True, "price": 0.5} if oid in ids else {"fills": 0, "nf_won": True}


def test_arm_orders_read_counts_and_fills_report_split_the_taker():
    base_rows, mixed_rows = REST, REST + TAKE
    cb, cm = aor.counts(base_rows), aor.counts(mixed_rows)
    assert {k: v for k, v in cm["per_epoch_arm_sport"].items() if TAKER not in k} == cb["per_epoch_arm_sport"]
    assert cm["per_epoch_arm_sport"][f"post_epoch_all_sides|RIDE|nfl|{TAKER}"] == {"orders": 3}
    ff = _ff({"r1", "t1", "t2", "t3"})
    fb, fm_ = aor.fills_report(base_rows, ff), aor.fills_report(mixed_rows, ff)
    assert {k: v for k, v in fm_.items() if TAKER not in k} == fb
    assert fm_[f"RIDE|{TAKER}|post_epoch_all_sides"]["E1_fills"] == 3 and fm_[f"RIDE|{TAKER}|post_epoch_all_sides"]["placement"] == TAKER


def test_forward_report_arm_orders_report_splits_the_taker():
    ff = _ff({"r1", "t1", "t2", "t3"})
    b, m = dfr.arm_orders_report(REST, ff)["by_arm"], dfr.arm_orders_report(REST + TAKE, ff)["by_arm"]
    assert {k: v for k, v in m.items() if TAKER not in k} == b
    assert m[f"RIDE|{TAKER}|post_epoch_all_sides"]["fills"] == 3 and m[f"RIDE|{TAKER}|post_epoch_all_sides"]["placement"] == TAKER


def test_arm_orders_read_trim_always_keeps_the_taker_cell():
    mr = pj.model_records(run(REST + TAKE)["records"])
    out = aor._trim(pm.summary(mr, ("arm", "leaf")), 10)
    assert any(pm.is_taker_cell(c) for c in out["fill"]) and not any(not pm.is_taker_cell(c) for c in out["fill"])


# ---------------------------------------------------------------- the readers the trace added (not in GG-2064's list)

def test_fill_cause_taker_is_its_own_book_and_outside_sport_totals():
    mixed = run(REST + TAKE)
    orders = [{**o, "ordered": fj.ordered_contracts(o)} for o in REST + TAKE]
    a = fc.analyse(mixed["records"], orders, {}, None, sample=0)
    names = {(b["sport"], b["family"], b["arm"], b["side"]) for b in a["books"]}
    assert ("NFL", "spread", f"RIDE [{TAKER}]", "yes") in names and ("NFL", "spread", "RIDE", "yes") in names
    assert fc.sport_totals(a["books"])["NFL"]["placed"] == 4                           # r1 r2 r3 f1, never the 3 taker orders
    base = fc.analyse(run(REST)["records"], [{**o, "ordered": fj.ordered_contracts(o)} for o in REST], {}, None, sample=0)
    assert [b for b in a["books"] if b.get("placement") != TAKER] == base["books"]


def test_capacity_fills_table_keys_the_taker_apart():
    recs = run(REST + TAKE)["records"]
    t = cap.fills_table(recs, {})
    assert f"RIDE [{TAKER}]|nfl" in t["arm_sport"] and "RIDE|nfl" in t["arm_sport"]
    assert t["arm_sport"]["RIDE|nfl"]["placed"] == 3 and t["arm_sport"][f"RIDE [{TAKER}]|nfl"]["placed"] == 3
    base = cap.fills_table(run(REST)["records"], {})
    assert t["arm_sport"]["RIDE|nfl"] == base["arm_sport"]["RIDE|nfl"]


def test_arm_funnel_fills_by_cell_keeps_the_taker_out_of_the_resting_cell():
    recs = run(REST + TAKE)["records"]
    fb = afr.fills_by_cell(recs)
    assert fb[("NFL", "spread", f"RIDE [{TAKER}]")]["placed"] == 3 and fb[("NFL", "spread", "RIDE")]["placed"] == 3
    assert afr.fills_by_cell(run(REST)["records"])[("NFL", "spread", "RIDE")] == fb[("NFL", "spread", "RIDE")]
    assert afr.fill_games(recs) == afr.fill_games(run(REST)["records"])               # games are counted from resting orders only


def test_placement_brief_leaves_taker_orders_out_and_counts_them():
    recs = run(REST + TAKE)["records"]
    orders = [{**o, "ordered": fj.ordered_contracts(o)} for o in REST + TAKE]
    rows, meta = pbr.build_rows(recs, orders, {}, {}, T0 - timedelta(days=1))
    assert all(r["oid"] not in {"t1", "t2", "t3"} for r in rows)
    assert "earned_leaf_taker" in json.dumps(meta, default=str) and "3" in json.dumps(meta, default=str)


# ---------------------------------------------------------------- Look 2's frozen scorers read the same rows as before

def test_frozen_export_rows_do_not_see_the_new_record_key():
    """exec_fills_export.export_rows reads fixed COLS: the one new record key (lifetime_s, crossed / taker orders only) changes no exported row,
    and a log with no crossed or taker order produces records with exactly the keys they had before."""
    import exec_fills_export as ee
    recs = run(REST + TAKE)["records"]
    assert not any("lifetime_s" in r for r in recs if not pj.is_taker(r))
    stripped = [{k: v for k, v in r.items() if k != "lifetime_s"} for r in recs]
    assert ee.export_rows(recs) == ee.export_rows(stripped)
    assert "lifetime_s" not in ee.COLS
