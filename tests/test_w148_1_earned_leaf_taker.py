"""W148.1 (SW-10 D12): the earned leaf's demo orders cross to the far touch. Built OFF.
Proofs: (1) switch OFF -> a 40-row replay is byte-identical to the golden recorded under origin/main's code before this change;
(2) ON changes only the leaf's RIDE rows, and only after the Look 2 read time; (3) ab_read drops taker orders whether or not T_switch
exists, and every other order's output is byte-identical; (4) the pinned constants (leaf id, tag, lifetime) and the switch's place."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
sys.path.insert(0, str(ROOT / "scripts"))
import w148_1_replay as fx  # noqa: E402
from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.decision_trees import arm_orders as ao  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402
from prediction_market_bot.decision_trees import placement_branch as pb  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

GOLDEN = json.loads((Path(__file__).parent / "fixtures" / "w148_1_off_golden.json").read_text())
BASE = {"ARM_ORDERS": "on"}
ON = {**BASE, elt.SWITCH_ENV: "on"}
LEAF = fx.LEAF
N_BASE = 32                                   # rows before the NFL rows in the slate


def leaf_idx(out):
    return [i for i, r in enumerate(out["results"]) if r["row_id"].startswith("n") and r.get("leaf_id") == LEAF and r.get("sport") == "NFL"
            and r.get("arm") in ("RIDE", "NO_BET")]


def orders(out):
    return [r for r in out["results"] if r.get("event") == "arm_order"]


# ---- (1) OFF is byte-identical to the pre-change code --------------------------------------------------------------------------------
@pytest.mark.parametrize("sw", [{}, {elt.SWITCH_ENV: ""}, {elt.SWITCH_ENV: "off"}, {elt.SWITCH_ENV: "dry"}, {elt.SWITCH_ENV: "1"},
                                {elt.SWITCH_ENV: "true"}, {elt.SWITCH_ENV: "ON please"}])
@pytest.mark.parametrize("lifted", [False, True])
def test_off_or_not_exactly_on_equals_golden(tmp_path, monkeypatch, sw, lifted):
    out = fx.replay(ao, monkeypatch, {**BASE, **sw}, tmp_path / "a", lifted=lifted)
    assert out == GOLDEN["lifted" if lifted else "shipped"]


def test_on_but_withholding_in_force_equals_golden(tmp_path, monkeypatch):
    """As shipped, every NFL per-leaf order is withheld BEFORE the taker's call: switching it on alone places nothing (D3 governs it)."""
    out = fx.replay(ao, monkeypatch, ON, tmp_path / "a", lifted=False)
    assert out == GOLDEN["shipped"]
    assert not [r for r in orders(out) if r.get("placement") == elt.PLACEMENT]


def test_on_before_look_2_is_refused_and_places_as_today(tmp_path, monkeypatch):
    early = datetime(2026, 12, 8, 9, 59, 59, tzinfo=timezone.utc)
    out = fx.replay(ao, monkeypatch, ON, tmp_path / "a", lifted=True, now=early)
    gold = fx.replay(ao, monkeypatch, BASE, tmp_path / "b", lifted=True, now=early)
    assert out["calls"] == gold["calls"] and out["cancels"] == gold["cancels"]
    refused = [r for r in out["results"] if r.get("earned_leaf_taker_refused")]
    assert refused and all(r["earned_leaf_taker_refused"] == elt.REFUSAL and r["placement"] == "rest_touch" for r in refused)
    for a, b in zip(out["results"], gold["results"]):  # only the refusal note differs
        assert {k: v for k, v in a.items() if k != "earned_leaf_taker_refused"} == b


def test_look_2_read_time_constant():
    assert elt.NOT_BEFORE == datetime(2026, 12, 8, 10, 0, 0, tzinfo=timezone.utc)
    at = datetime(2026, 12, 8, 10, 0, 0, tzinfo=timezone.utc)
    row = fx.nfl_rows()[0]
    plan = lambda now: elt.plan(row, row["router"], "RIDE", "no", {"yes_bid": 0.11, "yes_ask": 0.13}, now, "on")  # noqa: E731
    assert plan(at)["action"] == elt.ORDER
    assert plan(datetime(2026, 12, 8, 9, 59, 59, tzinfo=timezone.utc))["action"] == elt.REFUSED


# ---- (2) ON, after the lift and after Look 2: only the leaf's RIDE rows change ------------------------------------------------------
@pytest.fixture
def on(tmp_path, monkeypatch):
    return fx.replay(ao, monkeypatch, ON, tmp_path / "on", lifted=True)


def test_only_the_leaf_ride_rows_differ_from_todays_orders(on):
    gold = GOLDEN["lifted"]["results"]
    changed = {i for i, (a, b) in enumerate(zip(on["results"], gold)) if a != b}
    assert changed == {32, 33, 38, 39}   # n1, n2, n7, n8: the leaf's RIDE rows (NFL, leaf id, RIDE). n3 n4 n5 n6 are untouched
    taker_tk = {r["ticker"] for r in orders(on) if r.get("placement") == elt.PLACEMENT}
    assert len(taker_tk) == 4
    other = lambda calls: [c for c in calls if c["ticker"] not in taker_tk]  # noqa: E731
    assert other(on["calls"]) == other(GOLDEN["lifted"]["calls"])            # every other submit call is byte-identical
    assert [c["size_usd"] for c in on["calls"]] == [c["size_usd"] for c in GOLDEN["lifted"]["calls"]]   # and so is every size
    untouched = [i for i in range(len(gold)) if i not in changed]
    assert all(on["results"][i] == gold[i] for i in untouched)


def test_price_is_the_far_touch_for_both_sides(on):
    by = {r["row_id"].split("|")[0]: r for r in orders(on)}
    assert by["n1"]["side"] == "no" and by["n1"]["price_yes"] == 0.11 and by["n1"]["far_touch_paid"] == pytest.approx(0.89)   # NO: pay 1 - yes_bid
    assert by["n2"]["side"] == "yes" and by["n2"]["price_yes"] == 0.89 and by["n2"]["far_touch_paid"] == pytest.approx(0.89)  # YES: pay yes_ask
    assert by["n7"]["price_yes"] == 0.90 and by["n8"]["price_yes"] == 0.12
    for k in ("n1", "n2", "n7", "n8"):
        assert by[k]["placement"] == elt.PLACEMENT and by[k]["taker_lifetime_s"] == 20 == elt.LIFETIME_S


def test_calls_carry_the_far_touch_and_the_lifetime(on):
    call_by_tk = {c["ticker"]: c for c in on["calls"]}
    assert call_by_tk["KXNFLSPREAD-26DEC14BUFNYJ-T1"]["mid_price"] == 0.11
    assert call_by_tk["KXNFLSPREAD-26DEC14KCDEN-T2"]["mid_price"] == 0.89
    life = {c[1].split("|")[0]: c[3] for c in on["cancels"]}      # [order_id, rid, ticker, cancel_after, "{}"]
    assert [life[k] for k in ("n1", "n2", "n7", "n8")] == ["20", "20", "20", "20"]
    assert life["n3"] == "None" and life["n5"] == "None"          # every other order keeps today's 60 s default


def test_size_is_exactly_todays(on):
    gold = {r["row_id"]: r for r in GOLDEN["lifted"]["results"]}
    for r in orders(on):
        if r.get("placement") == elt.PLACEMENT:
            g = gold[r["row_id"]]
            assert r["stake_usd"] == g["stake_usd"] == 1.0
            assert all(r.get(k) == g.get(k) for k in ("size_for", "size_arm", "book_caps"))


def test_order_rows_carry_closing_line_key_names_and_the_row_values(on):
    rows = {f"{r['run_id']}|{r['market_ticker']}": r for r in fx.nfl_rows()}
    for r in orders(on):
        if r.get("placement") != elt.PLACEMENT:
            continue
        src = rows[r["row_id"]]
        assert all(r[k] == src[k] for k in elt.CLOSING_LINE_KEYS if k != "ts_utc")   # the SHADOW row's values, closing_line's own key names
        f = elt.plan(src, src["router"], "RIDE", r["side"], {"yes_bid": src["yes_bid"], "yes_ask": src["yes_ask"]}, fx.NOW, "on")["fields"]
        assert f["ts_utc"] == src["ts_utc"]                                  # (the replay fixture strips ts_utc from its results)
        assert r["taker_book_yes_bid"] == src["yes_bid"] and r["taker_book_yes_ask"] == src["yes_ask"]
        assert r["taker_fee_est"] is None or r["taker_fee_est"] > 0


def test_taker_orders_are_in_no_ab_half_even_with_the_branch_switch_on(tmp_path, monkeypatch):
    f = tmp_path / "LOOK_1.md"
    f.write_text("x")
    monkeypatch.setattr(pb.v2, "LOOK_RECORD", f)
    monkeypatch.setattr(pb, "is_on", lambda v, p=f: str(v).strip().lower() == "on" and p.exists())
    ab = {**BASE, pb.SWITCH_ENV: "on", pb.T_SWITCH_ENV: "2026-12-09T00:00:00Z"}
    with_taker = fx.replay(ao, monkeypatch, {**ab, elt.SWITCH_ENV: "on"}, tmp_path / "w", lifted=True)
    without = fx.replay(ao, monkeypatch, ab, tmp_path / "wo", lifted=True)
    tk = [r for r in orders(with_taker) if r.get("placement") == elt.PLACEMENT]
    assert len(tk) == 4 and all("ab_arm" not in r and "T_switch" not in r and "ab_game" not in r for r in tk)
    changed = {i for i, (a, b) in enumerate(zip(with_taker["results"], without["results"])) if a != b}
    assert changed == {32, 33, 38, 39}                                      # the A/B halves of every other order are unchanged
    assert all(with_taker["results"][i] == without["results"][i] for i in range(len(without["results"])) if i not in changed)


def test_book_unusable_is_a_skip_not_an_order():
    row = fx.nfl_rows()[0]
    now = fx.NOW
    for book in (None, {}, {"yes_bid": None, "yes_ask": 0.5}, {"yes_bid": 0.5, "yes_ask": 0.5}, {"yes_bid": 0.0, "yes_ask": 0.5},
                 {"yes_bid": 0.4, "yes_ask": 1.0}, {"yes_bid": 0.6, "yes_ask": 0.4}):
        p = elt.plan(row, row["router"], "RIDE", "no", book, now, "on")
        assert p == {"action": elt.SKIP, "reason": elt.SKIP_BOOK}, book


def test_plan_is_none_for_every_other_row():
    now = fx.NOW
    rows = fx.nfl_rows()
    bk = {"yes_bid": 0.11, "yes_ask": 0.13}
    for i in (2, 3, 4, 5):                                                  # neighbour leaf, FADE arm, non-per-leaf, NBA row with the leaf id
        r = rows[i]
        assert elt.plan(r, r["router"], r["router"]["arm"], "no", bk, now, "on") is None
    assert elt.plan(rows[0], rows[0]["router"], "RIDE", "no", bk, now, "off") is None
    assert elt.plan(rows[0], rows[0]["router"], "RIDE", "no", bk, now, None) is None


def test_gates_before_the_taker_still_apply_and_skips_are_counted_by_reason(tmp_path, monkeypatch):
    """A taker order passes book_caps / cap_reason / cash_skip_reason like any other: a capped leaf row never reaches the taker."""
    ev = "KXNFLSPREAD-26DEC14BUFNYJ"
    out = fx.replay(ao, monkeypatch, ON, tmp_path / "c", lifted=True, skip={ev: "demo_book_event_cap"})
    n1 = out["results"][32]
    assert n1["event"] == "arm_skip" and n1["reason"] == "demo_book_event_cap" and "placement" not in n1
    counts = elt.skip_counts(out["results"])
    assert counts == {"skip:demo_book_event_cap": 1, "placed": 3, "placed_taker": 3}


def test_skip_counts_sees_withheld_rows_by_their_pre_rule_arm(tmp_path, monkeypatch):
    out = fx.replay(ao, monkeypatch, ON, tmp_path / "d", lifted=False)
    c = elt.skip_counts(out["results"])
    assert c == {"skip:" + ao.NFL_PER_LEAF_REASON: 4}


# ---- (3) ab_read drops taker orders, with or without T_switch -----------------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).parent))
from test_w145_2_ab_read import T, build, split_fixture, rec  # noqa: E402


def taker_recs(n=6, filled=True):
    out = []
    for i in range(n):
        r, _ = rec(f"tk{i}", f"TG{i}", "branch", arm="RIDE", sport="NFL", series="KXNFLSPREAD", placement=elt.PLACEMENT, filled=filled)
        out.append(r)
    return out                                                              # no ab fields: the module never writes any


def test_tag_matches_the_module():
    assert ar.TAKER_PLACEMENT == elt.PLACEMENT == "earned_leaf_taker"


def test_cut_drops_taker_orders_when_no_t_switch_exists():
    recs, ab = split_fixture(games=3, per=4)
    keep0, info0 = ar.look_3_cut(recs, {}, None)
    keep1, info1 = ar.look_3_cut(recs + taker_recs(), {}, None)
    assert info0["t_switch"] is None
    assert keep1 == keep0 == recs                                           # the early return no longer lets a tag-only order through
    assert info1["dropped_earned_leaf_taker"] == 6 and info1["dropped_earned_leaf_taker_filled"] == 6
    assert {k: v for k, v in info1.items() if not k.startswith("dropped_earned_leaf_taker")} == info0


def test_cut_drops_taker_orders_when_t_switch_is_set_and_everything_else_is_identical():
    recs, ab = split_fixture(games=3, per=4)
    mixed = recs + taker_recs()
    keep0, info0 = ar.look_3_cut(recs, ab, T)
    keep1, info1 = ar.look_3_cut(mixed, ab, T)
    assert json.dumps(keep1, sort_keys=True) == json.dumps(keep0, sort_keys=True)
    assert {k: v for k, v in info1.items() if not k.startswith("dropped_earned_leaf_taker")} == info0
    assert info1["dropped_earned_leaf_taker"] == 6


def test_cut_with_no_taker_orders_adds_no_key_and_changes_nothing():
    recs, ab = split_fixture(games=3, per=4)
    _, info = ar.look_3_cut(recs, ab, T)
    assert not any("taker" in k for k in info)
    _, info_none = ar.look_3_cut(recs, {}, None)
    assert not any("taker" in k for k in info_none)


def test_read_ab_excludes_taker_orders_and_every_other_number_is_identical():
    recs, ab = split_fixture(games=40, per=10)
    base = ar.read_ab(recs, ab, T, n_fill=100, n_net=20, b=200)
    mixed = ar.read_ab(recs + taker_recs(), ab, T, n_fill=100, n_net=20, b=200)
    pop = mixed["population"]
    assert pop.pop("earned_leaf_taker_excluded") == 6
    assert json.dumps(mixed, sort_keys=True, default=str) == json.dumps(base, sort_keys=True, default=str)
    assert "earned_leaf_taker_excluded" not in base["population"]


def test_read_ab_with_only_taker_orders_reads_as_no_ab_orders():
    recs = taker_recs()
    _, ab = split_fixture(games=1, per=2)
    res = ar.read_ab(recs, ab, T, n_fill=100, n_net=20, b=100)
    assert res["population"]["ab_orders"] == 0 and res["population"]["no_ab_fields_not_in_ab"] == 0


# ---- CLV at the fill ----------------------------------------------------------------------------------------------------------------
def test_clv_at_fill_scores_close_minus_the_price_paid_in_the_sides_frame():
    fills = [{"order_id": "a", "ticker": "T1", "side": "yes", "filled": True, "fill_price": 0.85},
             {"order_id": "b", "ticker": "T2", "side": "no", "filled": True, "fill_price": 0.88},
             {"order_id": "c", "ticker": "T3", "side": "yes", "filled": False, "fill_price": None},
             {"order_id": "d", "ticker": "T9", "side": "yes", "filled": True, "fill_price": 0.80}]
    closes = {"T1": ("2026-12-14T23:00:00Z", 0.87), "T2": ("2026-12-14T23:00:00Z", 0.10), "T3": ("2026-12-14T23:00:00Z", 0.9)}
    rows, cov = elt.clv_at_fill(fills, closes)
    assert [(r["order_id"], r["clv_fill"]) for r in rows] == [("a", pytest.approx(0.02)), ("b", pytest.approx(0.02))]
    assert cov == {"orders": 4, "scored": 2, "unfilled": 1, "no_archive_close": 1}


# ---- (4) pinned constants and where the switch lives ---------------------------------------------------------------------------------
def test_leaf_id_is_the_earned_leaf():
    from prediction_market_bot.quant import earned_leaf as el
    assert elt.LEAF_ID == el.LEAF == LEAF and elt.ARM == el.ARM
    assert elt.CLOSING_LINE_KEYS == ("market_ticker", "ts_utc", "mid", "yes_bid", "yes_ask", "start_time_utc")


def test_lifetime_is_the_derived_crossed_order_lifetime():
    from prediction_market_bot.decision_trees import placement_v2 as v2
    assert elt.LIFETIME_S == v2.LIFETIME_S == 20


def test_switch_is_an_order_switch_never_a_logging_key():
    from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS
    assert elt.SWITCH_ENV == "PM_EARNED_LEAF_TAKER" and elt.SWITCH_ENV not in LOGGING_KEYS


def test_shipped_env_line_is_on_after_the_d13_flip():
    """Shipped OFF (commented) in W148.1; flipped ON by the D13 change (operator, demo only, Kelly 0). Exactly one live line."""
    lines = (ROOT / "deploy" / "demo_fill.env").read_text().splitlines()
    assert [l.strip() for l in lines if l.strip().startswith("PM_EARNED_LEAF_TAKER")] == ["PM_EARNED_LEAF_TAKER=on"]
    assert "#PM_EARNED_LEAF_TAKER=on" not in lines


def test_arm_orders_calls_the_taker_once_after_the_withholding_return():
    src = (ROOT / "src" / "prediction_market_bot" / "decision_trees" / "arm_orders.py").read_text()
    assert src.count("elt.plan(") == 1
    assert src.index("is_nfl_per_leaf(row, router):") < src.index("elt.plan(") < src.index("client.submit_order(")
    assert src.index("elt.plan(") > src.index("cap_reason(row.get") and src.index("elt.plan(") > src.index("cash_skip_reason(client")
