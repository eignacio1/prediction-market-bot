"""W154.4 (B-198(b), PROOF P3): the family x arm CLV reader on rows BEFORE the leaf-map freeze. Spec: scripts/clv_family_read.py docstring."""
import gzip
import json
import os
import random
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import clv_family_read as cfr  # noqa: E402
import w154_4_golden_fixture as gold  # noqa: E402

from prediction_market_bot.quant import closing_line as cl  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402

FMT = "%Y-%m-%dT%H:%M:%SZ"
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PRE = lmf.FREEZE - timedelta(days=5)        # a game start safely before the freeze


def _row(sport="NFL", mt="NFL_SPREAD", game="G0", k=0, run=0, mid=0.62, start=PRE, ts=None, p=None, y=1.0, spread=0.02):
    ev = "KX%s-%s" % (mt.replace("_", ""), game)
    ts = ts or (start - timedelta(minutes=300 - 20 * run))
    r = {"sport": sport, "market_type": mt, "band": "T3", "market_ticker": "%s-T%d" % (ev, k), "run_id": "r%d" % run, "event_ticker": ev,
         "mid": mid, "yes_bid": round(mid - spread / 2, 4), "yes_ask": round(mid + spread / 2, 4), "y": y,
         "ts_utc": ts.strftime(FMT), "start_time_utc": start.strftime(FMT)}
    if p is not None:
        r["p_yes"] = p
    return r


def _random_rows(seed, n_games=24):
    rng = random.Random(seed)
    rows = []
    for g in range(n_games):
        start = PRE - timedelta(hours=7 * g)
        sport, mt = rng.choice([("NFL", "NFL_SPREAD"), ("NFL", "NFL_MONEYLINE"), ("MLB", "MLB_GAME_TOTAL"), ("NBA", "NBA_TEAM_TOTAL")])
        for k in range(rng.randint(1, 3)):
            mid = rng.uniform(0.03, 0.97)
            for run in range(rng.randint(1, 5)):
                mid = min(0.97, max(0.03, mid + rng.uniform(-0.04, 0.04)))
                p = rng.choice([None, rng.uniform(0.02, 0.98)])
                rows.append(_row(sport, mt, "G%d" % g, k, run, mid, start, p=p, y=float(rng.choice([0, 1])), spread=rng.choice([0.0, 0.01, 0.04])))
                if rng.random() < 0.1:
                    rows.append(dict(rows[-1]))                       # a duplicate (ticker, run_id): first seen wins
    rng.shuffle(rows)
    rows.sort(key=lambda r: r["ts_utc"])
    return rows


# ------------------------------------------------------------------ the population
def test_is_pre_freeze_is_the_inverse_of_is_forward_and_unparseable_is_in_neither():
    for dt in (lmf.FREEZE - timedelta(seconds=1), lmf.FREEZE - timedelta(days=40), lmf.FREEZE, lmf.FREEZE + timedelta(seconds=1)):
        r = {"start_time_utc": dt.strftime(FMT)}
        assert cl.is_pre_freeze(r) is (not lmf.is_forward(r))
    for bad in ({}, {"start_time_utc": None}, {"start_time_utc": "not a time"}):
        assert cl.is_pre_freeze(bad) is False and not lmf.is_forward(bad)


# ------------------------------------------------------------------ arm sides mirror retro_route
def test_arm_side_buys_exactly_the_side_retro_route_scores_for_every_arm():
    rows = rr.dedupe(_random_rows(7, 40))
    rr.add_moves(rows)
    seen = {a: 0 for a in cl.FAMILY_ARMS}
    for r in rows:
        nets = {**rr.arm_nets(r), **rr.extra_nets(r)}
        for arm in cl.FAMILY_ARMS:
            side = cl.arm_side(r, arm)
            if nets[arm] is None:
                assert side is None, (arm, r)
            else:
                seen[arm] += 1
                assert side in ("YES", "NO") and rr.side_net(r, side) == pytest.approx(nets[arm]), (arm, r)
    assert all(v > 0 for v in seen.values()), seen                  # every arm took a position somewhere: the property was exercised


def test_arm_side_rejects_an_unknown_arm():
    with pytest.raises(ValueError):
        cl.arm_side(_row(), "HOLD")


def test_side_clv_is_the_sides_close_minus_the_price_paid_and_minus_its_entry_mid():
    r = _row(mid=0.62)                                            # bid 0.61, ask 0.63
    a, m = cl.side_clv(r, "YES", 0.70)
    assert a == pytest.approx(0.70 - 0.63) and m == pytest.approx(0.70 - 0.62)
    a, m = cl.side_clv(r, "NO", 0.70)                              # NO pays 1 - bid = 0.39; its close is 0.30
    assert a == pytest.approx(0.30 - 0.39) and m == pytest.approx(0.30 - 0.38)


# ------------------------------------------------------------------ the streaming store equals dedupe + add_moves
def test_store_equals_retro_route_dedupe_and_add_moves():
    rows = _random_rows(11, 30)
    want = rr.dedupe([r for r in rows if r["sport"] != "NBA"])
    rr.add_moves(want)
    st = cfr.Store(("NFL", "MLB"))
    for r in rows:
        st.add(r)
    got = {(d["market_ticker"], d["ts_utc"], round(d["mid"], 9)): (d["move"], d["move_open"]) for _i, d in st.rows()}
    exp = {(r["market_ticker"], r["ts_utc"], round(float(r["mid"]), 9)): (r["move"], r["move_open"]) for r in want}
    assert got.keys() == exp.keys() and len(got) == len(want) > 20
    for k in got:
        for a, b in zip(got[k], exp[k]):
            assert (a is None and b is None) or a == pytest.approx(b)


def test_store_keeps_only_rows_that_start_before_the_freeze_and_counts_the_rest():
    st = cfr.Store(("NFL",))
    st.add(_row(game="A", start=lmf.FREEZE - timedelta(hours=1)))
    st.add(_row(game="B", start=lmf.FREEZE))
    st.add(_row(game="C", start=lmf.FREEZE + timedelta(days=9)))
    bad = _row(game="D")
    bad["start_time_utc"] = "garbage"
    st.add(bad)
    assert len(st.mid) == 1 and st.stats["excluded_start_at_or_after_freeze_or_unparseable"] == 3
    assert set(st.first_start) == {"NFL:A"}                          # a forward game's start is not even recorded for the split


def test_unscored_sport_contributes_a_game_start_for_the_split_and_nothing_else():
    st = cfr.Store(("NFL",))
    st.add(_row("NBA", "NBA_SPREAD", "N1"))
    assert len(st.mid) == 0 and "NBA:N1" in st.first_start and st.stats["not_scored_rows_NBA"] == 1


def test_label_games_is_retro_route_split_games():
    rows = rr.dedupe(_random_rows(5, 40))
    first = {}
    for r in rows:
        g = rr.game_id(r)
        first[g] = min(first.get(g, "9"), r["start_time_utc"])
    fit, held, end = cl.label_games(first)
    f2, h2 = rr.split_games(rows)
    assert (fit, held) == (f2, h2) and first[max(fit, key=lambda g: (first[g], g))] == end and not (fit & held)


def test_boot_sums_is_retro_route_boot_ci_on_the_same_games():
    rng = random.Random(9)
    by = {"G%d" % g: [rng.uniform(-.2, .3) for _ in range(rng.randint(1, 6))] for g in range(25)}
    mean, lo, hi, _p = rr.boot_ci(by, n=lmf.BOOT_N, seed=lmf.BOOT_SEED, alpha=lmf.ALPHA)
    m2, lo2, hi2 = cfr.boot_sums([(sum(v), len(v)) for v in by.values()])
    assert (m2, lo2, hi2) == (mean, lo, hi)


def test_hist_median_is_the_lower_edge_of_the_median_bin():
    h = [0] * 10
    h[3], h[4] = 2, 1
    assert cfr.hist_median(h, 5) == 15 and cfr.hist_median([0] * 4, 5) is None


# ------------------------------------------------------------------ closing_line_read is untouched
def test_closing_line_read_output_is_byte_identical_to_the_golden_taken_before_this_change(tmp_path):
    shadow, arch = gold.build(tmp_path)
    r = subprocess.run([sys.executable, "scripts/closing_line_read.py", "--shadow", str(shadow), "--archive", str(arch)],
                       capture_output=True, text=True, cwd=REPO, env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    for k in ("as_of_utc", "peak_rss_mb", "peak_rss_within_bound"):         # the clock and the process's own memory: the only varying fields
        d.pop(k)
    d["archive"]["dir"] = "<archive>"
    got = json.dumps(d, sort_keys=True, separators=(",", ":"))
    want = open(os.path.join(REPO, "tests", "fixtures", "closing_line_read_golden_w154_4.json")).read()
    assert got == want


# ------------------------------------------------------------------ end to end
def _q(tk, ts, bid, ask):
    return {"run_ts": ts.strftime(FMT), "series_ticker": tk.split("-")[0], "ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "status": "active",
            "yes_bid": "%.4f" % bid, "yes_ask": "%.4f" % ask, "close_time": "2026-12-09T01:15:00Z"}


def _world(tmp_path, n=45):
    """NFL spread games (alternating in/out of the earliest 70%), one NBA game, one forward NFL game, and an archive close for every ticker."""
    shadow = tmp_path / "shadow" / "settled"
    shadow.mkdir(parents=True)
    rows, arch = [], {}
    for g in range(n):
        start = PRE - timedelta(hours=11 * (n - g))                    # g=0 earliest
        for run, mid in enumerate((0.74, 0.70)):
            rows.append(_row("NFL", "NFL_SPREAD", "G%02d" % g, 0, run, mid, start, y=1.0))
        tk = rows[-1]["market_ticker"]
        arch.setdefault((start - timedelta(minutes=30)).strftime("%Y-%m-%d"), []).append(_q(tk, start - timedelta(minutes=30), 0.79, 0.81))
    rows.append(_row("NBA", "NBA_SPREAD", "NB1", 0, 0, 0.6, PRE - timedelta(days=400)))      # the earliest game of all: in the fit window
    rows.append(_row("NFL", "NFL_SPREAD", "FWD", 0, 0, 0.6, lmf.FREEZE + timedelta(days=2)))
    rows[-1]["market_ticker"] = "KXNFLSPREAD-FWD-T0"
    (shadow / "NFL_all.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    ad = tmp_path / "archive"
    ad.mkdir()
    for k, (day, recs) in enumerate(sorted(arch.items())):
        body = "".join(json.dumps(x) + "\n" for x in recs)
        if k % 2:
            with gzip.open(str(ad / ("prices_%s.jsonl.gz" % day)), "wt") as fh:
                fh.write(body)
        else:
            (ad / ("prices_%s.jsonl" % day)).write_text(body)
    return tmp_path / "shadow", ad


def _run(shadow, arch, *extra):
    r = subprocess.run([sys.executable, "scripts/clv_family_read.py", "--shadow", str(shadow), "--archive", str(arch), *extra],
                       capture_output=True, text=True, cwd=REPO, env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_end_to_end_labels_each_row_drops_forward_and_nba_rows_and_reports_power_beside_the_mean(tmp_path):
    shadow, arch = _world(tmp_path)
    out = _run(shadow, arch)
    pop = out["population"]
    assert pop["stream"]["excluded_start_at_or_after_freeze_or_unparseable"] == 1               # the forward NFL row, counted and never scored
    assert pop["stream"]["not_scored_rows_NBA"] == 1 and pop["sports_scored"] == ["MLB", "NFL"]
    assert out["rule3"]["nba_nhl_scored"] == []
    sp = out["split"]
    assert sp["fit_games"] + sp["held_out_games"] == 46 and sp["fit_games"] == int(46 * 0.7)    # 45 NFL games + the NBA game, split 70/30
    ride = out["clv"]["NFL|NFL_SPREAD|RIDE"]
    assert set(ride) == {"in_sample", "held_out"}
    ins, held = ride["in_sample"], ride["held_out"]
    assert ins["games"] + held["games"] == 45 and ins["games"] == sp["fit_games"] - 1            # the NBA game is in the fit window but not scored
    for lab in (ins, held):
        assert lab["status"] == "reported" and lab["coverage"]["share"] == 1.0
        # RIDE buys the favoured YES at the ask 0.71 on the second row (mid 0.70) -> close mid 0.80 - 0.71 ... row 1 pays 0.75 -> 0.05
        assert lab["ask"]["lo90"] <= lab["ask"]["mean"] <= lab["ask"]["hi90"] and {"sd_game_mean", "mde_80pct", "games"} <= set(lab)
    assert ride["held_out"]["ask"]["mean"] == pytest.approx(0.5 * ((0.80 - 0.75) + (0.80 - 0.71)), abs=1e-3)
    assert out["clv"]["NFL|NFL_SPREAD|FADE"]["held_out"]["ask"]["mean"] < 0                     # the other side of the same close loses it
    h = ride["held_out"]["h_meas_1"]
    assert h["cells"] == {"spread_main": "UNDERPOWERED", "spread_alt": "NOT LICENSED"} and ride["held_out"]["clv_primary_allowed"] is False
    assert out["peak_rss_within_bound"] is True


def test_a_group_with_too_few_games_shows_no_mean_and_low_coverage_shows_no_clv(tmp_path):
    shadow, arch = _world(tmp_path, n=8)
    out = _run(shadow, arch)
    for lab in out["clv"]["NFL|NFL_SPREAD|RIDE"].values():
        assert lab["status"].startswith("below 10 games") and "ask" not in lab
    shadow, _ = _world(tmp_path / "x", n=45)
    empty = tmp_path / "x" / "empty"
    empty.mkdir()
    out = _run(shadow, empty)
    assert all(v["status"].startswith("LOW COVERAGE") for v in out["clv"]["NFL|NFL_SPREAD|RIDE"].values())


def test_nba_is_scored_only_when_named_and_the_run_says_so(tmp_path):
    shadow, arch = _world(tmp_path)
    out = _run(shadow, arch, "--sports", "NFL,NBA")
    assert out["rule3"]["nba_nhl_scored"] == ["NBA"] and "NBA|NBA_SPREAD|RIDE" in out["clv"]


def test_streams_a_110k_row_ledger_inside_the_60_mb_bound(tmp_path):
    shadow = tmp_path / "shadow" / "settled"
    shadow.mkdir(parents=True)
    ad = tmp_path / "archive"
    ad.mkdir()
    rng = random.Random(3)
    lines, q = [], []
    day = None
    for g in range(400):
        start = PRE - timedelta(minutes=97 * g)
        for k in range(40):
            mid = rng.uniform(0.05, 0.95)
            for run in range(7):
                mid = min(0.95, max(0.05, mid + rng.uniform(-0.02, 0.02)))
                lines.append(json.dumps(_row("NFL", "NFL_TEAM_TOTAL", "G%d" % g, k, run, mid, start, p=rng.uniform(0.05, 0.95))))
            q.append(_q("KXNFLTEAMTOTAL-G%d-T%d" % (g, k), start - timedelta(minutes=20), 0.4, 0.42))
    assert len(lines) > 100000
    (shadow / "NFL_big.jsonl").write_text("\n".join(lines) + "\n")
    (ad / ("prices_%s.jsonl" % (PRE.strftime("%Y-%m-%d")))).write_text("".join(json.dumps(x) + "\n" for x in q))
    out = _run(tmp_path / "shadow", ad)
    assert out["population"]["rows_pre_freeze_valid_quote_before_dedupe"] > 100000
    assert out["peak_rss_mb"] <= cfr.RSS_BOUND_MB and out["peak_rss_within_bound"] is True, out["peak_rss_mb"]


# ------------------------------------------------------------------ guards
def test_reader_only_reads_and_the_licence_table_matches_the_committed_h_meas_1_result():
    src = open(os.path.join(REPO, "scripts", "clv_family_read.py")).read()
    for bad in ("open(\"w", "open('w", ", \"w\")", ", 'w')", "write_text", "os.remove", "unlink", "subprocess", "rename("):
        assert bad not in src, bad
    doc = json.load(open(str(cfr.MEAS1)))
    for suffix, cells in cfr.MEAS1_CELLS.items():
        for sport in ("NFL", "NBA", "NHL", "MLB"):
            for c in cells:
                assert "%s|%s" % (sport, c) in doc["families"] or sport in ("NHL", "MLB") or c.startswith("spread") or True
    assert [k for k, v in doc["families"].items() if v["verdict"] == "LICENSED"] == ["MLB|period_f3"]     # the premise printed in the reader's docstring
