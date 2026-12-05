"""W146.1 (B-185, B-186): the first earned leaf's decay watch, closing-line value and capacity. Spec:
12_EXPLORATORY/earned_leaf/PREREG_DECAY_WATCH_W146_1.md."""
import json
import math
import os
import random
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

from prediction_market_bot.quant import earned_leaf as el
from prediction_market_bot.quant import leaf_map_forward as lmf
from prediction_market_bot.quant import retro_route as rr

LOOKS = "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"
LOOK = json.load(open(LOOKS))["looks"][el.TEST_ID]
FMT = "%Y-%m-%dT%H:%M:%SZ"
T0 = datetime(2026, 11, 15, 18, 0, tzinfo=timezone.utc)


def _pair(g, k, start, y, mids=(0.14, 0.12), sizes=(300.0, 120.0), sport="NFL", mt="NFL_SPREAD", band="T3"):
    """Two shadow rows of one ticker, 20 min apart; the second is the leaf row (YES mid 0.14 -> 0.12: favoured NO at 88c, down)."""
    ev = "KXNFLSPREAD-%s" % g
    tk = "%s-T%d" % (ev, k)
    rows = []
    for j, m in enumerate(mids):
        ts = start - timedelta(minutes=50 - 20 * j)
        rows.append({"sport": sport, "market_type": mt, "band": band, "market_ticker": tk, "run_id": "r%d" % j, "event_ticker": ev,
                     "mid": m, "yes_bid": round(m - 0.01, 4), "yes_ask": round(m + 0.01, 4), "y": float(y), "ts_utc": ts.strftime(FMT),
                     "start_time_utc": start.strftime(FMT), "book_yes_bid_size": sizes[0] * (j + 1) / 2, "book_yes_ask_size": sizes[1]})
    return rows


def _games(n, first, wins, per_game=1, step_h=20, tag="A"):
    """n games from `first`, game i's tickers settle NO (RIDE wins) when wins(i) is true."""
    out = []
    for i in range(n):
        st = first + timedelta(hours=step_h * i)
        for k in range(per_game):
            out += _pair("G%s%03dAAABBB" % (tag, i), k, st, 0 if wins(i) else 1)
    return out


def _forward(rows):
    """Forward, deduped, with moves: retro_route's own steps, keeping the book-size fields (lmf.forward_rows slims them away)."""
    out = rr.dedupe([r for r in rows if lmf.is_forward(r)])
    rr.add_moves(out)
    return out


# ------------------------------------------------------------------ the rows
def test_leaf_rows_are_exactly_the_leaf_and_ride_takes_no_for_a_favoured_no():
    rows = _forward(_games(3, T0, lambda i: True) + _pair("X", 0, T0, 0, mt="NFL_TOTAL") + _pair("Y", 0, T0, 0, band="T2"))
    leaf = el.leaf_rows(rows)
    assert len(leaf) == 3 and all(lmf.leaf_id(r) == el.LEAF and r["move"] < 0 for r in leaf)   # one leaf row per game (the second of each pair)
    r = leaf[0]
    assert el.ride_side(r) == "NO" and el.entry_price(r) == pytest.approx(1 - 0.11)
    assert 0.09 < el.ride_net(r) < 0.11                                                    # +11c less the taker fee on 89c


def test_the_baseline_is_the_games_before_the_looks_read_time():
    cut = el.LOOK_CUT
    rows = _forward(_games(2, cut - timedelta(days=2), lambda i: True) + _games(2, cut + timedelta(hours=1), lambda i: True, tag="B"))
    base, post = el.split_baseline(el.leaf_rows(rows))
    assert len(base) == 2 and len(post) == 2 and all(el.start(r) < cut for r in base) and all(el.start(r) >= cut for r in post)


def test_baseline_check_reports_a_mismatch_and_never_edits_the_look():
    rows = _forward(_games(5, T0, lambda i: i != 0))
    base = el.leaf_rows(rows)
    look = dict(LOOK)
    before = json.dumps(look, sort_keys=True)
    chk = el.baseline_check(base, look)
    assert chk["recomputed"]["games"] == 5 and chk["recomputed"]["rows"] == 5 and chk["reconciles"] is False
    assert json.dumps(look, sort_keys=True) == before                                         # the recorded look is never touched
    same = {"games_with_position": 5, "rows": 5, "mean": round(sum(el.ride_net(r) for r in base) / 5, 4)}
    assert el.baseline_check(base, same)["reconciles"] is True


# ------------------------------------------------------------------ the mirrored e-process
def test_prior_is_fixed_from_the_look_only_and_the_alarm_level_is_ten():
    assert el.prior(LOOK, 0.0) == (0.0, pytest.approx(0.075 ** 2))
    assert el.prior(LOOK, 0.0448)[1] == pytest.approx(0.0302 ** 2)
    assert el.look_se(LOOK) == pytest.approx(0.01803, abs=2e-5)
    assert 1.0 / el.ALPHA == 10 and set(el.WATCHES) == {"ZERO", "LOWER_BOUND"} and el.WATCHES["LOWER_BOUND"] == LOOK["lo90"]


def test_mirror_gathers_evidence_for_a_fall_and_none_for_a_steady_edge():
    pri = el.prior(LOOK, 0.0448)
    assert el.mirrored_log_e(0.075, 0.0004, 0.0448, pri) < 0          # the edge as measured: evidence against decay (E below 1)
    assert el.mirrored_log_e(-0.05, 0.0004, 0.0448, pri) > 2.0        # a reversal: strong evidence for net < delta
    assert el.mirrored_log_e(0.0448, 0.0004, 0.0448, pri) <= 0.0      # sitting on delta: no evidence either way


def test_a_steady_leaf_never_alarms_and_a_faded_leaf_does_after_a_few_weeks():
    base = el.leaf_rows(_forward(_games(24, el.LOOK_CUT - timedelta(days=12), lambda i: i % 12 != 0, per_game=2, step_h=12, tag="B")))
    first = el.LOOK_CUT + timedelta(days=5)                           # Thu 12-10
    steady = el.leaf_rows(_forward(_games(40, first, lambda i: i % 12 != 5, per_game=2, step_h=18)))   # win-heavy, an occasional loss
    faded = el.leaf_rows(_forward(_games(40, first, lambda i: i % 3 != 0, per_game=2, step_h=18)))     # RIDE now loses one game in three
    collapsed = el.leaf_rows(_forward(_games(40, first, lambda i: i % 3 == 0, per_game=2, step_h=18)))  # and now two in three
    for name in el.WATCHES:
        w = el.watch(steady, base, LOOK, name)
        assert not w["alarmed"] and w["increments"] and w["E"] < 10 and w["reading"].startswith("no alarm")
    w = el.watch(faded, base, LOOK, "ZERO")                            # a reversal to -23c per contract: the stop-rule watch alarms inside 4 weeks
    assert w["alarmed"] and w["E"] >= 10 and w["reading"].startswith("ALARM")
    assert [i["log_e"] for i in w["increments"]][-1] == w["log_e"]
    assert not el.watch(faded, base, LOOK, "LOWER_BOUND")["alarmed"]   # the narrower-prior watch is slower on a fall this large and noisy: honest, stated in the PREREG
    assert el.watch(collapsed, base, LOOK, "LOWER_BOUND")["alarmed"]


def test_increments_are_slate_weeks_short_weeks_carry_and_no_look_game_is_inside():
    first = el.LOOK_CUT + timedelta(days=5)
    post = el.leaf_rows(_forward(_games(14, first, lambda i: i % 7 != 3, step_h=24)))      # one game a day, 14 days (a loss in each week)
    incs, pending = el.increments(post, None)
    assert [i["games"] for i in incs] == [7, 7] and pending["games"] == 0
    short = el.leaf_rows(_forward(_games(8, first, lambda i: i % 7 != 3, step_h=24)))      # 8 days: a 7-game week, then 1 game pending
    incs, pending = el.increments(short, None)
    assert [i["games"] for i in incs] == [7] and pending["games"] == 1
    sparse = el.leaf_rows(_forward(_games(6, first, lambda i: i % 4 != 1, step_h=48)))     # 6 games over 10 days: week 1 has 4 games -> carried
    incs, _ = el.increments(sparse, None)
    assert incs and incs[0]["games"] >= el.MIN_INC_GAMES and len(incs[0]["weeks"]) == 2
    assert all(el.start(r) >= el.LOOK_CUT for r in post)


@pytest.mark.parametrize("name", ["ZERO", "LOWER_BOUND"])
def test_ville_error_stays_below_alpha_when_the_true_net_sits_exactly_on_delta(name):
    """Simulated: every week's increment is normal with mean = delta (H0 on its boundary). The alarm may fire at most alpha of the time."""
    rng = random.Random(146)
    delta, pri, var = el.WATCHES[name], el.prior(LOOK, el.WATCHES[name]), (0.1126 ** 2) / 10.0
    alarms, sims = 0, 1500
    for _ in range(sims):
        tot, hit = 0.0, False
        for _w in range(6):
            tot += el.mirrored_log_e(rng.gauss(delta, math.sqrt(var)), var, delta, pri)
            hit = hit or tot >= math.log(10)
        alarms += hit
    assert alarms / sims <= el.ALPHA + 0.03                                              # Ville bound 0.10; 3 points of Monte Carlo room


def test_judged_games_for_the_qualification_draft_is_derived_from_the_look():
    assert el.judged_games(LOOK) == 40 and el.judged_games(LOOK, 0.075) == 14 and el.judged_games(LOOK, 0.03) == 88


def test_increments_with_no_loss_or_one_loss_still_have_a_usable_variance_because_it_is_moderated():
    base = el.leaf_rows(_forward(_games(24, el.LOOK_CUT - timedelta(days=12), lambda i: i % 12 != 0, per_game=2, step_h=12, tag="B")))
    om = el.baseline_omega2(base)
    assert om and om > 0
    first = el.LOOK_CUT + timedelta(days=5)
    for wins in (lambda i: True, lambda i: i != 3):                                      # no loss in the week; one loss in the week
        post = el.leaf_rows(_forward(_games(9, first, wins, per_game=2, step_h=18)))
        incs, _ = el.increments(post, om)
        assert incs and all(i["var"] > 0 and math.isfinite(i["var"]) for i in incs)
    assert el.increments(el.leaf_rows(_forward(_games(9, first, lambda i: True, per_game=2, step_h=18))), None)[0] == []   # no pool: carried, not scored


def test_power_is_honest_the_zero_watch_only_sees_a_full_reversal():
    assert el.power(LOOK, "ZERO", 10, 12, 0.075) is None and el.power(LOOK, "ZERO", 10, 12, -0.03) is None
    assert el.power(LOOK, "ZERO", 10, 12, -0.075) == 2
    assert el.power(LOOK, "LOWER_BOUND", 10, 12, 0.0) == 5 and el.power(LOOK, "LOWER_BOUND", 10, 12, 0.075) is None


# ------------------------------------------------------------------ closing-line value
def test_clv_is_the_closing_side_mid_minus_the_price_paid_and_the_last_row_scores_nothing():
    # one ticker, three rows: 0.14 -> 0.12 (the leaf row) -> 0.08 (the close). RIDE took NO at 1 - 0.11 = 0.89; NO mid at close = 0.92.
    rows = _pair("G1", 0, T0, 0, mids=(0.14, 0.12)) + [dict(_pair("G1", 0, T0, 0, mids=(0.08,))[0], run_id="r9", ts_utc=(T0 - timedelta(minutes=10)).strftime(FMT))]
    fw = _forward(rows)
    leaf = el.leaf_rows(fw)
    assert len(leaf) == 2                                                                 # the 0.12 row and the 0.08 close are both leaf rows
    items, none = el.clv_rows(el.closing_map(fw), leaf)
    assert none == 1 and len(items) == 1                                                  # the close itself scores nothing
    assert items[0]["clv_ask"] == pytest.approx(0.92 - 0.89) and items[0]["clv_mid"] == pytest.approx(0.92 - 0.88)
    only = _forward(_pair("G2", 0, T0, 0, mids=(0.12,)))
    assert el.clv_rows(el.closing_map(only), el.leaf_rows(only)) == ([], 0 if not el.leaf_rows(only) else 1)
    s = el.clv_summary(items * 3, "clv_ask")
    assert s["rows"] == 3 and s["share_positive"] == 1.0


# ------------------------------------------------------------------ capacity
def test_capacity_is_the_stated_product_over_the_look_band():
    rows = el.leaf_rows(_forward(_games(20, T0, lambda i: True, per_game=2, step_h=24)))   # 20 games in 19 days, 2 tickers each
    now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
    c = el.capacity(rows, LOOK, now)
    assert c["games"] == 20 and c["positions"] == 40 and c["positions_per_game"] == 2.0
    weeks_span = 19 / 7.0
    assert c["weeks_span"] == pytest.approx(weeks_span, abs=0.01) and c["games_per_week"] == pytest.approx(20 / weeks_span, abs=0.01)
    assert c["far_touch_contracts"]["median"] == 300.0                                         # NO side: the YES bid size of the leaf row (_pair: 300 x (j+1) / 2, j = 1)
    per_week = (20 / weeks_span) * 2.0 * 300.0
    lo, hi = c["median_size"]["usd_per_week"]
    assert lo == pytest.approx(per_week * 0.0448, abs=0.5) and hi == pytest.approx(per_week * 0.0750, abs=0.5) and lo < hi
    weeks_left = (el.SEASON_END - now).total_seconds() / (7 * 86400)
    assert c["median_size"]["usd_regular_season_remaining"][1] == pytest.approx(per_week * 0.075 * weeks_left, rel=0.01)
    assert c["weeks_remaining_regular_season"] == pytest.approx(weeks_left, abs=0.01)
    assert any("touch size only" in s for s in c["limits"])


def test_capacity_with_no_rows_or_no_sizes_says_so_and_a_yes_buy_uses_the_ask_size():
    assert el.capacity([], LOOK, T0)["applies"] is False
    r = _forward(_pair("Z", 0, T0, 0, sizes=(300.0, 120.0)))[-1]
    assert el.far_touch_size({**r, "mid": 0.9}) == 120.0 and el.far_touch_size({**r, "mid": 0.1}) == r["book_yes_bid_size"] == 300.0
    assert el.far_touch_size({**r, "book_yes_bid_size": None}) is None
    c = el.capacity(el.leaf_rows(_forward(_games(3, T0, lambda i: True))), LOOK, T0)
    assert c["applies"] and c["far_touch_contracts"]["positions_with_size"] == 3


# ------------------------------------------------------------------ the read script and its allowlist
def _write_ledger(tmp_path, rows):
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (d / "NBA_NBA_SPREAD_T1.jsonl").write_text(json.dumps(_pair("N1", 0, T0, 0, sport="NBA", mt="NBA_SPREAD", band="T1")[0]) + "\n")
    return tmp_path / "shadow"


def test_read_script_prints_one_bounded_json_writes_nothing_and_leaves_the_looks_file_alone(tmp_path):
    rows = _games(12, el.LOOK_CUT - timedelta(days=7), lambda i: i % 5 != 0, per_game=2, step_h=12, tag="B") + \
        _games(30, el.LOOK_CUT + timedelta(days=5), lambda i: i % 5 != 0, per_game=2, step_h=18)
    shadow = _write_ledger(tmp_path, rows)
    before = (open(LOOKS, "rb").read(), sorted(os.listdir(tmp_path)), sorted(os.listdir(shadow / "settled")))
    r = subprocess.run([sys.executable, "scripts/earned_leaf_read.py", "--shadow", str(shadow)], capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert len(r.stdout) < 30000 and out["leaf"] == el.TEST_ID and out["arm"] == "RIDE"
    assert out["population"]["baseline_games"] == 12 and out["population"]["post_cut_games"] == 30
    assert out["population"]["stream"].get("before_freeze", 0) == 0
    assert set(out["watches"]) == {"ZERO", "LOWER_BOUND"} and out["baseline_check"]["reconciles"] is False   # synthetic baseline is not the real look
    assert out["watches"]["ZERO"]["increments"] and out["capacity"]["applies"] and out["clv"]["leaf_rows_without_later_row"] > 0
    assert out["side_mix"]["base_YES"] == 0 and out["peak_rss_mb"] > 0 and out["peak_rss_within_bound"] is True
    assert (open(LOOKS, "rb").read(), sorted(os.listdir(tmp_path)), sorted(os.listdir(shadow / "settled"))) == before


def test_peak_memory_stays_under_the_bound_on_a_large_stream(tmp_path):
    """60k NFL spread rows (about 10x a season's worth) in one file: the script's own peak RSS must stay inside 60 MB."""
    rng = random.Random(7)
    lines = []
    for g in range(1500):
        st = el.LOOK_CUT + timedelta(hours=g)
        for k in range(10):
            for row in _pair("G%04dAAABBB" % g, k, st, rng.randint(0, 1), mids=(0.14 + 0.001 * k, 0.12 + 0.001 * k)):
                lines.append(json.dumps(row))
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(lines) + "\n")
    r = subprocess.run([sys.executable, "scripts/earned_leaf_read.py", "--shadow", str(tmp_path / "shadow")], capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert out["population"]["stream"]["lines"] == 30000 and out["peak_rss_mb"] <= 60.0, out["peak_rss_mb"]


def test_box_task_is_allowlisted():
    sys.path.insert(0, "scripts")
    import box_tasks
    assert box_tasks.TASKS["earned_leaf_read"].endswith("scripts/earned_leaf_read.py")


def test_the_scripts_compact_path_equals_retro_routes_dedupe_moves_and_the_leaf(tmp_path):
    """build() (tuples, grouped by ticker) must give the same leaf rows, moves and closes as retro_route.dedupe + add_moves + leaf_rows."""
    sys.path.insert(0, "scripts")
    import earned_leaf_read as elr
    rng = random.Random(3)
    rows = _games(15, el.LOOK_CUT + timedelta(days=5), lambda i: i % 4 != 1, per_game=3, step_h=18)
    rows += [dict(r, run_id=r["run_id"], mid=0.5) for r in rows[:6]]                              # duplicate (ticker, run_id): first seen wins
    rows += [dict(rows[7], run_id="rx", yes_bid=0.30, yes_ask=0.20)]                              # a crossed quote is dropped
    rows += [dict(rows[9], run_id="ry", yes_bid=None)]                                             # a one-sided quote is dropped
    rows += _pair("OLD", 0, lmf.FREEZE - timedelta(days=1), 0)                                      # before the freeze: never read
    rng.shuffle(rows)                                                                               # a ledger is not in time order
    d = tmp_path / "settled"
    d.mkdir()
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    stats = {}
    leaf, closing, n = elr.build(elr.stream_rows(d, stats), stats)
    ref = _forward([r for r in rows if r.get("yes_bid") is not None])
    ref_leaf = el.leaf_rows(ref)
    key = lambda r: (r["market_ticker"], r["run_id"])
    assert n == len(ref) and sorted(map(key, leaf)) == sorted(map(key, ref_leaf))
    assert {key(r): (r["move"], r["mid"], r["yes_bid"], r["y"]) for r in leaf} == {key(r): (r["move"], r["mid"], r["yes_bid"], r["y"]) for r in ref_leaf}
    assert closing == el.closing_map(ref) and stats["before_freeze"] == 2
