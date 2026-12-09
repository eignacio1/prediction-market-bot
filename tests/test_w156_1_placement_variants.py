"""W156.1: placement variants beside the production counterfactual fill read. Fixtures only; a fake public API stands in for production."""
import json
import random
import re
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import _w156_1_golden_fixture as gold  # noqa: E402
import test_w155_2_prod_counterfactual as t  # noqa: E402
import prod_counterfactual_fill_read as pc  # noqa: E402

T0 = t.T0.timestamp()
TK = t.TK_NBA   # KXNBASPREAD-26NOV30AAABBB-AAA5 (spread family)


def _candles(*quotes):
    """[(dt, yes_bid, yes_ask)] -> normalised candles."""
    return [{"end": T0 + dt, "yes_bid": yb, "yes_ask": ya} for dt, yb, ya in quotes]


def _o(side="yes", ts=0.0, n=10, ticker=TK, arm="FADE", family="spread"):
    return {"side": side, "ts": T0 + ts, "end": T0 + ts + 60, "n": n, "ticker": ticker, "arm": arm, "family": family, "id": "x", "day": "2026-11-30"}


def _p(dt, yes, taker="no", n=5):
    return {"ts": T0 + dt, "yes": yes, "no": 100 - yes, "n": n, "taker": taker}


QUOTED = _candles((-30, 49, 51))   # touch at submit: bid 49 ask 51, mid 50


# ---------------------------------------------------------------- 155.2 stays byte-identical

def test_155_2_render_is_byte_identical_to_the_golden_captured_before_any_156_1_edit(tmp_path):
    assert gold.render_155_2(tmp_path) == (REPO / "tests" / "fixtures" / "w156_1_w155_2_render_golden.txt").read_text()


def test_default_candle_fetch_does_not_try_historical_after_an_empty_live_answer():
    fake = t.Prod({TK}, {}, {})   # live path answers with an empty candle list
    prod = t.prod_of(fake)
    out = pc.fetch_candles(prod, TK, T0, T0 + 600, pc.Budget(60))
    assert out == [] and not any("/historical/" in u for u in fake.urls)
    fake2 = t.Prod({TK}, {}, {})
    out2 = pc.fetch_candles(t.prod_of(fake2), TK, T0, T0 + 600, pc.Budget(60), retry_empty=True)
    assert out2 == [] and any("/historical/" in u for u in fake2.urls)


def test_default_stratified_sample_is_still_by_day():
    orders = [{"day": d, "family": "spread", "arm": "FADE", "ts": i, "id": str(i), "ticker": f"T{i}"} for i, d in enumerate(["2026-11-30", "2026-12-01"] * 3)]
    assert len(pc.stratified_sample(orders, 1)) == 2 and len(pc.stratified_sample(orders, 1, "week")) == 1


# ---------------------------------------------------------------- the touch at submit

def test_touch_is_the_last_candle_at_or_before_submit_never_a_later_one():
    cs = _candles((-90, 40, 42), (-30, 49, 51), (30, 10, 90))
    ends = [c["end"] for c in cs]
    assert pc.quote_at_submit(cs, ends, "yes", T0) == ((49, 51), None)
    assert pc.quote_at_submit(cs, ends, "yes", T0 - 40) == ((40, 42), None)   # the 30 s-ahead candle never prices an earlier order


def test_stale_missing_and_one_sided_quotes_are_counted_not_filled_in():
    assert pc.quote_at_submit(_candles((-200, 49, 51)), [T0 - 200], "yes", T0) == (None, "no_candle")   # older than 120 s
    assert pc.quote_at_submit([], [], "yes", T0) == (None, "no_candle")
    assert pc.quote_at_submit(_candles((-10, 0, 51)), [T0 - 10], "yes", T0) == (None, "one_sided")      # no bid
    assert pc.quote_at_submit(_candles((-10, 50, 50)), [T0 - 10], "yes", T0) == (None, "one_sided")      # locked
    assert pc.quote_at_submit(_candles((-10, 49, 100)), [T0 - 10], "yes", T0) == (None, "one_sided")     # no offer


def test_no_side_flips_the_book():
    assert pc.own_quote({"yes_bid": 47, "yes_ask": 51}, "no") == (49.0, 53.0)


# ---------------------------------------------------------------- variant prices and costs vs the mid

def test_variant_prices_and_costs_yes_and_no():
    r = pc.evaluate_variants(_o("yes"), [], QUOTED)
    assert [(v, r["v"][v]["price"], r["v"][v]["cost"]) for v in pc.VARIANTS] == [("X0", 51, 1.0), ("R20", 49, -1.0), ("R60", 49, -1.0),
                                                                                 ("R300", 49, -1.0), ("I60", 50.0, 0.0)]
    rn = pc.evaluate_variants(_o("no"), [], _candles((-30, 47, 51)))   # NO side: bid 49, ask 53, mid 51
    assert rn["quote"] == {"bid": 49.0, "ask": 53.0, "mid": 51.0}
    assert rn["v"]["X0"]["cost"] == 2.0 and rn["v"]["R60"]["cost"] == -2.0 and rn["v"]["I60"]["cost"] == -1.0


def test_one_tick_spread_leaves_no_room_inside_and_is_not_filled_in():
    r = pc.evaluate_variants(_o(), [_p(5, 49)], _candles((-30, 49, 50)))
    assert r["v"]["I60"]["placeable"] is False and r["v"]["I60"]["primary"] is None
    assert r["v"]["R60"]["placeable"] is True
    cell = pc.variant_cell([r], "I60", "k")
    assert cell["n"] == 0 and cell["no_room"] == 1


# ---------------------------------------------------------------- the fill rules

def test_resting_at_the_touch_fills_on_strictly_through_prints_only():
    at_only = pc.evaluate_variants(_o(), [_p(10, 49)], QUOTED)             # a print AT our 49: queue ahead of us may have it
    assert at_only["v"]["R60"]["thr"] is False and at_only["v"]["R60"]["at"] is True and at_only["v"]["R60"]["primary"] is False
    thru = pc.evaluate_variants(_o(), [_p(10, 48)], QUOTED)
    assert thru["v"]["R60"]["thr"] is True and thru["v"]["R60"]["at"] is True and thru["v"]["R60"]["primary"] is True


def test_inside_variant_counts_at_price_prints_as_its_main_fill():
    r = pc.evaluate_variants(_o(), [_p(10, 50)], QUOTED)                   # we rest at 50, alone at the price
    assert r["v"]["I60"]["at"] is True and r["v"]["I60"]["thr"] is False and r["v"]["I60"]["primary"] is True
    assert r["v"]["R60"]["thr"] is False                                   # the same print does not fill the at-the-touch rule (49)


def test_taker_side_decides_who_hit_whom():
    # a yes print at 48 with the taker buying YES hits asks, not our resting yes bid; taker NO (sold yes... bought no) hits our bid
    assert pc.evaluate_variants(_o(), [_p(10, 48, taker="yes")], QUOTED)["v"]["R60"]["thr"] is False
    assert pc.evaluate_variants(_o(), [_p(10, 48, taker="no")], QUOTED)["v"]["R60"]["thr"] is True
    assert pc.evaluate_variants(_o(), [_p(10, 48, taker=None)], QUOTED)["v"]["R60"]["thr"] is True
    # NO-side order: our limit is on the NO price; the hitting taker bought yes
    rn = pc.evaluate_variants(_o("no"), [_p(10, 52, taker="yes")], QUOTED)   # no price 48 < our no bid 49
    assert rn["v"]["R60"]["thr"] is True


def test_horizon_window_is_inclusive_and_nested_rest_times_never_lose_a_fill():
    r = pc.evaluate_variants(_o(), [_p(60, 48)], QUOTED)                   # exactly at +60 s
    assert [r["v"][v]["thr"] for v in ("R20", "R60", "R300")] == [False, True, True]
    r = pc.evaluate_variants(_o(), [_p(61, 48)], QUOTED)
    assert [r["v"][v]["thr"] for v in ("R20", "R60", "R300")] == [False, False, True]
    assert pc.evaluate_variants(_o(), [_p(-5, 48)], QUOTED)["v"]["R300"]["thr"] is False   # before submit
    rng = random.Random(7)
    for _ in range(200):
        prints = [_p(rng.uniform(-10, 400), rng.choice([47, 48, 49, 50, 51]), rng.choice(["no", "yes", None])) for _ in range(rng.randint(0, 6))]
        r = pc.evaluate_variants(_o(), prints, QUOTED)
        f = [r["v"][v]["thr"] for v in ("R20", "R60", "R300")]
        assert f == sorted(f)                                              # R20 <= R60 <= R300
        assert all(r["v"][v]["thr"] <= r["v"][v]["at"] for v in ("R20", "R60", "R300", "I60"))


def test_a_failed_trades_read_is_unread_not_a_no_fill():
    r = pc.evaluate_variants(_o(), None, QUOTED)
    assert r["v"]["R60"]["thr"] is None and r["v"]["R60"]["primary"] is None and r["v"]["X0"]["primary"] is True
    cell = pc.variant_cell([r], "R60", "k")
    assert cell["unread"] == 1 and cell["thr_n"] == 0 and cell["ev5_n"] == 0 and cell["ev_excl"] == 1
    assert r["v"]["R60"]["cost"] == -1.0                                   # the cost needs only the touch


def test_a_failed_candle_read_counts_the_order_and_prices_nothing():
    r = pc.evaluate_variants(_o(), [_p(10, 48)], None)
    assert r["quote"] is None and r["why"] == "read_failed" and r["v"] == {}


# ---------------------------------------------------------------- markouts

def test_markouts_run_from_fill_time_for_resting_variants_and_from_submit_for_cross():
    cs = _candles((-30, 49, 51), (130, 52, 54), (190, 53, 55), (430, 55, 57), (500, 56, 58))
    r = pc.evaluate_variants(_o(), [_p(40, 48)], cs)                       # R60 fills at +40 s at our price 49
    d = r["v"]["R60"]
    assert d["mk"][60] == 53.0 - 49.0                                      # first candle ending >= 130 s: 52/54 mid 53
    assert d["mk"][300] == 56.0 - 49.0                                     # first candle ending >= 370 s: 430 -> mid 56
    x = r["v"]["X0"]
    assert x["mk"][60] == 53.0 - 51.0 and x["mk"][300] == 56.0 - 51.0


def test_markout_with_no_candle_in_range_is_none_and_counted():
    cs = _candles((-30, 49, 51), (130, 52, 54))                            # nothing near +5 min
    r = pc.evaluate_variants(_o(), [_p(40, 48)], cs)
    assert r["v"]["R60"]["mk"][60] == 4.0 and r["v"]["R60"]["mk"][300] is None
    cell = pc.variant_cell([r], "R60", "k")
    assert cell["mk60_n"] == 1 and cell["mk300_n"] == 0 and cell["ev5_n"] == 0 and cell["ev_excl"] == 1   # a fill with no +5 min candle is excluded, not zero
    far = _candles((-30, 49, 51), (530, 52, 54))                     # a candle more than 180 s past the horizon is not a stand-in
    assert pc.evaluate_variants(_o(), [_p(40, 48)], far)["v"]["R60"]["mk"][60] is None


def test_unfilled_orders_carry_no_markout_and_count_zero_in_ev5():
    r = pc.evaluate_variants(_o(), [], _candles((-30, 49, 51), (400, 55, 57)))
    assert r["v"]["R60"]["primary"] is False and r["v"]["R60"]["mk"] == {}
    cell = pc.variant_cell([r], "R60", "k")
    assert cell["ev5"][0] == 0.0 and cell["ev5_n"] == 1 and cell["mk60_n"] == 0


# ---------------------------------------------------------------- the interval

def test_cluster_ci_is_deterministic_has_the_ratio_mean_and_needs_enough_games():
    pairs = [(f"g{i % 12}", float(i % 5)) for i in range(60)]
    a, b = pc.cluster_ci(pairs, "k"), pc.cluster_ci(pairs, "k")
    assert a == b and abs(a[0] - sum(v for _g, v in pairs) / len(pairs)) < 1e-12
    assert a[1] <= a[0] <= a[2] and a[3] == 12
    few = pc.cluster_ci([(f"g{i % 3}", float(i)) for i in range(30)], "k")
    assert few[1] is None and few[2] is None and few[3] == 3
    assert pc.cluster_ci([], "k") == (None, None, None, 0)
    same = pc.cluster_ci([(f"g{i}", 2.0) for i in range(20)], "k")
    assert same[0] == same[1] == same[2] == 2.0


def test_clustering_widens_the_interval_against_independent_rows():
    rng = random.Random(3)
    clustered = [(f"g{g}", float(g % 2)) for g in range(20) for _ in range(10)]   # every row of a game is identical
    indep = [(f"g{g}_{i}", float(rng.random() < 0.5)) for g in range(20) for i in range(10)]
    wc, wi = pc.cluster_ci(clustered, "a"), pc.cluster_ci(indep, "a")
    assert (wc[2] - wc[1]) > (wi[2] - wi[1])


def test_bootstrap_cost_stays_small_for_a_full_table():
    pairs = [(f"g{i % 80}", float(i % 7)) for i in range(400)]
    t0 = time.time()
    for i in range(300):                                                   # ~ cells x variants x printed metrics
        pc.cluster_ci(pairs, f"k{i}")
    assert time.time() - t0 < 60


# ---------------------------------------------------------------- the sample

def test_size_sample_respects_the_ticker_cap_and_is_deterministic():
    pop = [{"day": f"2026-11-{d:02d}", "family": "spread", "arm": a, "ts": float(d * 100 + i), "id": f"{d}-{a}-{i}", "ticker": f"KXNBASPREAD-{d}-{a}{i}"}
           for d in range(6, 28) for a in ("FADE", "RIDE") for i in range(12)]
    k = pc.size_sample(pop, 40)
    assert k >= 1 and len({o["ticker"] for o in pc.stratified_sample(pop, k, "week")}) <= 40 or k == 1
    assert pc.size_sample(pop, 40) == k
    assert pc.size_sample(pop, 10_000) == 60 or len(pop) <= 60 * 6 * 2
    assert pc.size_sample(pop, 1) == 1
    assert pc.stratified_sample(pop, k, "week") == pc.stratified_sample(list(reversed(pop)), k, "week")


def test_ticker_order_is_fixed_and_not_alphabetical():
    tks = [f"KXNBASPREAD-26NOV{d:02d}AAABBB-A" for d in range(1, 30)]
    assert pc.ticker_order(tks) == pc.ticker_order(list(reversed(tks))) != sorted(tks)


# ---------------------------------------------------------------- end to end

def _rows(n_games=10, per=2, quoted=True, arm="FADE", fam_tk="KXNBASPREAD-26NOV{d:02d}AAABBB-AAA5"):
    rows = []
    for g in range(n_games):
        for k in range(per):
            o = _o(ticker=fam_tk.format(d=g + 1), arm=arm)
            o["id"] = f"{g}-{k}"
            rows.append((o, pc.evaluate_variants(o, [_p(10, 48)] if k == 0 else [], QUOTED if quoted else _candles((-500, 49, 51)))))
    return rows


def _res(rows, **kw):
    base = {"read_utc": "2026-12-16T06:00:00Z", "from": "2026-11-06", "to": "2026-12-14", "population": len(rows) * 3, "orders_meta": {"logged": 1},
            "sampled": len(rows), "per_stratum": 3, "period": "week", "max_tickers": 600, "tickers": len(rows), "rows": rows, "skipped": {}, "prod_stats": {"calls": 1}}
    base.update(kw)
    return base


def test_render_prints_the_label_first_and_last_the_sample_n_and_every_variant():
    txt = pc.render_variants(_res(_rows()))
    lines = txt.splitlines()
    assert lines[0] == pc.LABEL and lines[-1] == pc.LABEL
    assert re.search(r"spread/FADE\s+20\s+20\s+10\b", txt)                 # sampled 20, quoted 20, games 10 (n per family x arm)
    for v in pc.VARIANTS:
        assert re.search(rf"spread/FADE\s+{v}\s+20\s+10\b", txt), v
    s = json.loads(re.search(r"^SUMMARY_JSON: (.*)$", txt, re.M).group(1))
    assert s["mode"] == "variants" and s["cells"]["spread/FADE"] == {"sampled": 20, "quoted": 20, "games": 10}
    assert "NOT execution evidence (GG-527)" in txt and "strictly" in txt.lower() or "STRICTLY" in txt


def test_a_family_under_half_quoted_gets_no_variant_row():
    txt = pc.render_variants(_res(_rows(quoted=False)))
    assert "no counterfactual" in txt and not re.search(r"spread/FADE\s+R60", txt)
    assert re.search(r"spread/FADE\s+20\s+0\s+0", txt)                     # still counted in the sample table


def test_only_counts_prices_and_markouts_are_printed_no_outcome_columns():
    txt = pc.render_variants(_res(_rows()))
    for banned in ("pnl", "P&L", "settle", "outcome", "win rate", "net per"):
        assert banned.lower() not in txt.lower().replace("no outcome", "").replace("no demo fill, no outcome", ""), banned


def test_output_stays_under_the_bridge_cap_with_label_and_json_intact(monkeypatch):
    full = None
    rows = []
    for fam_tk in ("KXNBASPREAD-26NOV{d:02d}AAABBB-A", "KXNBATOTAL-26NOV{d:02d}AAABBB-A", "KXNFLGAME-26NOV{d:02d}AAABBB-A", "KXNHLSPREAD-26NOV{d:02d}AAABBB-A"):
        for arm in [f"ARM{i}" for i in range(14)]:
            fam = pc.family_of(pc.series_of(fam_tk.format(d=1)))
            for o, r in _rows(12, 2, arm=arm, fam_tk=fam_tk):
                o["family"] = fam
                rows.append((o, r))
    full = pc.render_variants(_res(rows))
    assert len(full) <= pc.MAX_OUT                                         # the real 4 x 14 x 5 table fits the 55 KB cap
    monkeypatch.setattr(pc, "MAX_OUT", 12_000)
    txt = pc.render_variants(_res(rows))
    assert len(txt) <= 12_000 + 200
    assert txt.splitlines()[0] == pc.LABEL and txt.splitlines()[-1] == pc.LABEL and "SUMMARY_JSON:" in txt
    assert "cut by the output cap" in txt


def _fake_book(n_games=3):
    markets, trades, candles = set(), {}, {}
    for g in range(n_games):
        tk = f"KXNBASPREAD-26NOV30AAAB{g}B-AAA5"
        markets.add(tk)
        trades[tk] = [t.trade(10, 48)]
        candles[tk] = [t.candle(-30, 49, 51), t.candle(130, 52, 54), t.candle(430, 55, 57)]
    return markets, trades, candles


def test_run_variants_end_to_end_uses_only_production_public_and_reads_no_outcome(tmp_path):
    markets, trades, candles = _fake_book()
    fake = t.Prod(markets, trades, candles)
    orders = [t.order_row(f"o{g}", f"KXNBASPREAD-26NOV30AAAB{g}B-AAA5", dt=0) for g in range(3)]
    op, pp = t.write(tmp_path, orders, [(f"o{g}", 60) for g in range(3)])
    res = pc.run_variants(op, pp, t.prod_of(fake), "2026-11-30", "2026-11-30", 600, 600.0)
    assert fake.urls and all(u.startswith(pc.bs.API) for u in fake.urls) and not any("demo" in u or "portfolio" in u for u in fake.urls)
    assert len(res["rows"]) == 3 and all(r["quote"] for _o, r in res["rows"])
    assert all(r["v"]["R60"]["thr"] is True for _o, r in res["rows"])     # the 48 print is strictly through our 49
    txt = pc.render_variants(res)
    assert txt.splitlines()[0] == pc.LABEL and txt.splitlines()[-1] == pc.LABEL


def test_a_candle_failure_skips_the_trades_call_and_is_counted(tmp_path):
    class Down(t.Prod):
        def __call__(self, url):
            self.urls.append(url)
            if "candlesticks" in url:
                raise t.urllib.error.HTTPError(url, 404, "nf", {}, None)
            return super().__call__(url)
    fake = Down(set(), {}, {})                                             # candle calls 404
    orders = [t.order_row("o1", TK)]
    op, pp = t.write(tmp_path, orders, [("o1", 60)])
    res = pc.run_variants(op, pp, t.prod_of(fake), "2026-11-30", "2026-11-30", 600, 600.0)
    assert res["rows"][0][1]["why"] == "read_failed"
    assert not any("/markets/trades" in u for u in fake.urls)


def test_the_wall_clock_budget_cuts_tickers_and_counts_them(tmp_path):
    markets, trades, candles = _fake_book()
    orders = [t.order_row(f"o{g}", f"KXNBASPREAD-26NOV30AAAB{g}B-AAA5") for g in range(3)]
    op, pp = t.write(tmp_path, orders, [(f"o{g}", 60) for g in range(3)])
    res = pc.run_variants(op, pp, t.prod_of(t.Prod(markets, trades, candles)), "2026-11-30", "2026-11-30", 600, 0.0)
    assert res["skipped"]["budget_orders"] == 3 and res["rows"] == []
    assert "not fetched (budget) 3" in pc.render_variants(res)


def test_family_filter_keeps_one_family(tmp_path):
    markets, trades, candles = _fake_book()
    op, pp = t.write(tmp_path, [t.order_row("o1", "KXNBASPREAD-26NOV30AAAB0B-AAA5"), t.order_row("f1", t.TK_NFL, sport="nfl")], [("o1", 60), ("f1", 60)])
    res = pc.run_variants(op, pp, t.prod_of(t.Prod(markets, trades, candles)), "2026-11-30", "2026-11-30", 600, 600.0, family="moneyline")
    assert res["population"] == 1 and res["sampled"] == 1 and res["family"] == "moneyline" and res["rows"][0][0]["family"] == "moneyline"


def test_the_variants_box_task_is_allowlisted_read_only_and_155_2s_task_is_unchanged():
    import box_tasks
    cmd = box_tasks.TASKS["prod_counterfactual_placement_variants"]
    assert cmd.endswith("scripts/prod_counterfactual_fill_read.py --variants") and ">>" not in cmd and "install" not in cmd and ";" not in cmd
    assert box_tasks.TASKS["prod_counterfactual_fill_read"].endswith("scripts/prod_counterfactual_fill_read.py")
