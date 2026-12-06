"""W148.4 (PROOF P3, DESCRIPTIVE): scripts/earned_leaf_stress_read.py. Fixtures only; no box data."""
import json
import os
import random
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.insert(0, "scripts")
import earned_leaf_stress_read as st  # noqa: E402
from prediction_market_bot.quant import earned_leaf as el  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402

LOOKS = "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"
MAPF = "src/prediction_market_bot/decision_trees/leaf_map.json"
FMT = "%Y-%m-%dT%H:%M:%SZ"
T0 = datetime(2026, 11, 15, 18, 0, tzinfo=timezone.utc)


def _rows(g, teams, strike, k, start, y, mids=(0.14, 0.12), sport="NFL", mt="NFL_SPREAD", band="T3", series="KXNFLSPREAD"):
    """Two rows of one ticker 20 min apart; the second is the leaf row when mids fall (YES 0.14 -> 0.12: favoured NO 88c, down)."""
    ev = "%s-%s%s" % (series, g, teams)
    tk = "%s-%s%d" % (ev, strike, k)
    out = []
    for j, m in enumerate(mids):
        out.append({"sport": sport, "market_type": mt, "band": band, "market_ticker": tk, "run_id": "r%d" % j, "event_ticker": ev, "mid": m,
                    "yes_bid": round(m - 0.01, 4), "yes_ask": round(m + 0.01, 4), "y": float(y), "ts_utc": (start - timedelta(minutes=50 - 20 * j)).strftime(FMT),
                    "start_time_utc": start.strftime(FMT)})
    return out


PAIRS = [("BUF", "NYJ"), ("KC", "LAC"), ("DEN", "SF"), ("GB", "NO"), ("LAR", "NE"), ("MIA", "MIN"), ("PHI", "PIT"), ("SEA", "TB"), ("TEN", "WAS"),
         ("ARI", "ATL"), ("BAL", "CAR"), ("CHI", "CIN"), ("CLE", "DAL"), ("DET", "HOU"), ("IND", "JAC"), ("LV", "NYG")]


def _games(n, first, wins, step_h=20, per_game=2, nfl=True, **kw):
    """n games, each its own event ticker (NFL: a distinct away/home pair, strike team = home), `per_game` strikes each."""
    out = []
    for i in range(n):
        s = first + timedelta(hours=step_h * i)
        away, home = PAIRS[i % len(PAIRS)]
        for k in range(per_game):
            if nfl:
                out += _rows(s.strftime("%y%b%d").upper(), away + home, home, 10 + k, s, 0 if wins(i) else 1, **kw)
            else:
                out += _rows(s.strftime("%y%b%d").upper() + "G%02d" % i, "", "", 10 + k, s, 0 if wins(i) else 1, **kw)
    return out


def _leaf(rows, sport="NFL"):
    return [dict(r, sport=sport, move=-0.02) for r in rows if r["ts_utc"] == max(x["ts_utc"] for x in rows if x["market_ticker"] == r["market_ticker"])]


# ------------------------------------------------------------------ parsing
@pytest.mark.parametrize("tk", ["KXNFLSPREAD-26OCT04DENSF-SF8", "KXNFLSPREAD-26NOV15BUFNYJ-NYJ14", "KXNFLSPREAD-26NOV15KCLAC-KC3",
                                "KXNFLSPREAD-26NOV15LARNE-LAR7", "KXNFLTEAMTOTAL-26NOV15GBNO-GB21", "KXNFLTOTAL-26NOV15GBNO-41", "junk"])
def test_ticker_parse_equals_the_forecasters_without_its_pandas_import(tk):
    pytest.importorskip("pandas")
    from prediction_market_bot.pregame_shadow import nfl_forecaster as nf
    mine, ref = st.parse_nfl_ticker(tk), nf.parse_market_ticker(tk)
    if ref is None or ref.get("subject") is None:
        assert mine is None
    else:
        assert (nf.kalshi_to_nflverse(mine["away"]), nf.kalshi_to_nflverse(mine["home"]), nf.kalshi_to_nflverse(mine["strike_team"])) == (
            ref["away"], ref["home"], ref["subject"])


def test_backed_team_is_the_other_team_on_a_no_and_the_strike_team_on_a_yes():
    no = _leaf(_rows("26NOV15", "BUFNYJ", "NYJ", 14, T0, 0))[0]                      # YES 12c: favoured NO, strike team NYJ (home)
    assert st.backed_team(no) == ("BUF", "away")
    yes = dict(no, mid=0.88, yes_bid=0.87, yes_ask=0.89)                              # favoured YES: backs the strike team
    assert st.backed_team(yes) == ("NYJ", "home")
    assert st.backed_team(dict(no, market_ticker="KXNFLSPREAD-junk")) == (None, "unparsed")


# ------------------------------------------------------------------ the numbers
def _mk(nets_by_game, start=T0, band="T3"):
    """One leaf-shaped row per net; net is set through y (NO wins -> about +0.11, loses -> about -0.89)."""
    rows = []
    for i, (g, ys) in enumerate(nets_by_game.items()):
        for k, y in enumerate(ys):
            r = _leaf(_rows(g, "BUFNYJ", "NYJ", k, start + timedelta(days=7 * (i // 3)), y))[0]
            rows.append(dict(r, move=-0.02))
    return rows


def test_summarize_withholds_the_interval_below_five_games_and_has_no_p_value():
    s = st.summarize(_mk({"26NOV15": [0, 0], "26NOV16": [0, 1]}))
    assert s["games"] == 2 and s["rows"] == 4 and "lo90" not in s and "p" not in s and "interval" in s
    big = st.summarize(_mk({"26NOV%02d" % d: [0, 0] for d in range(10, 20)}))
    assert big["lo90"] <= big["mean"] <= big["hi90"] and big["win_rate"] == 1.0 and 0.85 < big["mean_price_paid"] < 0.9


def test_leave_one_week_out_names_the_week_whose_removal_hurts_most():
    # weeks 0..: games 0-2 in week A, 3-5 in B; week A holds the only wins
    rows = _mk({"26NOV10": [0], "26NOV11": [0], "26NOV12": [0], "26NOV13": [1], "26NOV14": [1], "26NOV15": [1]})
    lo = st.leave_one_out(rows, lambda r: [el.week_index(el.start(r))])
    assert lo["groups"] == 2 and lo["min"]["mean"] < 0 < lo["max"]["mean"]
    assert lo["min"]["games"] == 3 and lo["min"]["dropped_games"] == 3
    assert [d["games"] for d in lo["all"]] == [3, 3]


def test_leave_one_team_out_drops_every_game_the_team_plays():
    a = _mk({"26NOV10": [0], "26NOV11": [0]})
    b = [dict(r, market_ticker=r["market_ticker"].replace("BUFNYJ", "KCLAC").replace("NYJ", "KC"), event_ticker=r["event_ticker"].replace("BUFNYJ", "KCLAC"))
         for r in _mk({"26NOV12": [1]})]
    lo = st.leave_one_out(a + b, lambda r: list(st.game_teams(r)))
    by = {d["group"]: d for d in lo["all"]}
    assert set(by) == {"BUF", "NYJ", "KC", "LAC"} and by["BUF"]["games"] == 1 and by["KC"]["games"] == 2
    assert lo["min"]["group"] in ("BUF", "NYJ") and lo["min"]["mean"] < 0 < by["KC"]["mean"]     # dropping BUF leaves the one loss


def test_concentration_top5_share_and_losses():
    games = {"26NOV%02d" % d: [0, 0] for d in range(1, 9)}
    games["26NOV20"] = [1]
    rows = _mk(games)
    c = st.concentration(rows)
    assert len(c["top_games"]) == 5 and c["losing_rows"] == 1 and c["losing_games"] == 1 and c["avg_loss"] < -0.8
    assert c["top_share_of_total"] > 0.5 and c["without_top"]["games"] == 4


def test_cut_tables_label_every_row_once():
    rows = _mk({"26NOV%02d" % d: [0, 0, 1] for d in range(10, 16)})
    for key in ("by_favourite_price", "by_backed_team_home_away", "by_side", "by_size_of_move", "by_week"):
        t = st.stress(rows)[key]
        assert sum(v["rows"] for v in t.values()) == len(rows), key


# ------------------------------------------------------------------ placebos never peek
def test_placebo_rows_keep_out_protected_leaves_the_own_leaf_and_late_games():
    c = {"NFL_GAME_TOTAL": []}
    keep = _leaf(_rows("26NOV15", "BUFNYJ", "", 41, T0, 0, mt="NFL_GAME_TOTAL", series="KXNFLTOTAL"))[0]
    back = dict(keep, start_time_utc=(lmf.FREEZE - timedelta(days=3)).strftime(FMT), market_ticker="KXNFLTOTAL-25OCT05BUFNYJ-41")
    late = dict(keep, start_time_utc=(st.PLACEBO_END + timedelta(hours=1)).strftime(FMT))
    other_band = dict(keep, band="T2")
    c["NFL_GAME_TOTAL"] = [keep, back, late, other_band]
    fwd, bk, ex = st.placebo_rows(c, "NFL", "NFL_GAME_TOTAL", "T3", set(), el.LEAF, lmf.FREEZE, st.PLACEBO_END)
    assert [r["market_ticker"] for r in fwd] == [keep["market_ticker"]] and len(bk) == 1 and ex == {"rows_in_protected_leaves": 0, "rows_in_the_earned_leaf": 0}
    lid = lmf.leaf_id(dict(keep, sport="NFL"))
    fwd, bk, ex = st.placebo_rows(c, "NFL", "NFL_GAME_TOTAL", "T3", {lid}, el.LEAF, lmf.FREEZE, st.PLACEBO_END)
    assert fwd == [] and len(bk) == 1 and ex["rows_in_protected_leaves"] == 1            # forward row of an unlooked leaf is never read
    own = _leaf(_rows("26NOV16", "BUFNYJ", "NYJ", 14, T0, 0))[0]
    fwd, bk, ex = st.placebo_rows({"NFL_SPREAD": [own]}, "NFL", "NFL_SPREAD", "T3", set(), el.LEAF, lmf.FREEZE, st.PLACEBO_END)
    assert fwd == [] and ex["rows_in_the_earned_leaf"] == 1                                 # the look's own rows are never a placebo


def test_protected_leaves_are_the_routed_tests_without_a_recorded_look():
    doc, looks = json.load(open(MAPF)), json.load(open(LOOKS))["looks"]
    prot = st.protected_leaves(doc, looks)
    routed = lmf.routed_leaves(doc)
    assert prot <= set(routed) and el.LEAF not in prot and all(("L|" + p) not in looks for p in prot)
    assert set(routed) - prot == {k[2:] for k in looks if k[2:] in routed}


# ------------------------------------------------------------------ the whole read
def _ledger(tmp_path, nfl, nba=()):
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in nfl) + "\n")
    if nba:
        (d / "NBA_NBA_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in nba) + "\n")
    return tmp_path / "shadow"


def _fixture(tmp_path):
    base = _games(12, el.LOOK_CUT - timedelta(days=8), lambda i: i % 4 != 0, step_h=15)                       # the look's population
    post = _games(6, el.LOOK_CUT + timedelta(days=3), lambda i: False, step_h=15)                              # decay-watch games: never read
    old = _games(8, lmf.FREEZE - timedelta(days=30), lambda i: True, step_h=15)                                # look-back
    nba = _games(7, T0, lambda i: True, nfl=False, sport="NBA", mt="NBA_SPREAD", series="KXNBASPREAD", step_h=10)
    return _ledger(tmp_path, base + post + old, nba)


def test_run_reads_the_looks_rows_only_labels_itself_and_changes_nothing(tmp_path):
    shadow = _fixture(tmp_path)
    before = (open(LOOKS, "rb").read(), open(MAPF, "rb").read(), sorted(os.listdir(tmp_path)), sorted(os.listdir(shadow / "settled")))
    r = subprocess.run([sys.executable, "scripts/earned_leaf_stress_read.py", "--shadow", str(shadow)], capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert len(r.stdout) < 60000 and out["label"] == "DESCRIPTIVE - not a test" and "p_gt0" not in r.stdout
    a = out["A"]
    assert a["baseline_check"]["reconciles"] is False                      # synthetic baseline is not the real look: said, not hidden
    assert a["stress"]["all"]["games"] == 12 and a["stress"]["all"]["rows"] == 24 and a["stress"]["distinct_tickers"] == 24
    assert a["side_tally_freeze_to_look"]["by_side"] == {"NO": 24, "YES": 0}
    cells = {c["cell"]: c for c in out["B"]["cells"]}
    t3 = cells["NFL|NFL_SPREAD|T3"]
    assert t3["lookback"]["games"] == 8 and "forward_unused" not in t3            # the leaf's own cell: look-back only
    assert cells["NBA|NBA_SPREAD|T3"]["forward_unused"]["games"] == 7
    assert out["peak_rss_mb"] > 0 and out["peak_rss_within_bound"] is True
    assert (open(LOOKS, "rb").read(), open(MAPF, "rb").read(), sorted(os.listdir(tmp_path)), sorted(os.listdir(shadow / "settled"))) == before


def test_the_compact_path_equals_earned_leaf_reads_leaf_rows(tmp_path):
    """collect() must give the same leaf rows and nets as earned_leaf_read.build on the look's population (dups, crossed quotes, shuffled)."""
    import earned_leaf_read as elr
    rows = _games(14, lmf.FREEZE + timedelta(days=2), lambda i: i % 3 != 1, step_h=17, per_game=3)
    rows += [dict(r, mid=0.5) for r in rows[:5]]                         # duplicate (ticker, run_id): first wins
    rows += [dict(rows[7], run_id="rx", yes_bid=0.30, yes_ask=0.20)]     # crossed: dropped
    random.Random(2).shuffle(rows)
    d = tmp_path / "settled"
    d.mkdir()
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    leaf, _closing, _n = elr.build(elr.stream_rows(d, {}), {})
    s = {}
    got = st.collect(lambda: st.stream(d, "NFL", {"NFL_SPREAD"}, s), el.LOOK_CUT, s)["NFL_SPREAD"]
    mine = [dict(r, sport="NFL") for r in got if lmf.leaf_id(dict(r, sport="NFL")) == el.LEAF]
    key = lambda r: (r["market_ticker"], r["run_id"])  # noqa: E731
    assert sorted(map(key, mine)) == sorted(map(key, leaf)) and len(mine) > 10
    assert sorted(round(el.ride_net(r), 9) for r in mine) == sorted(round(el.ride_net(r), 9) for r in leaf)


def test_over_the_row_cap_the_family_is_reported_unread_never_partial(tmp_path):
    d = tmp_path / "settled"
    d.mkdir()
    rows = _games(10, T0, lambda i: True, step_h=10)
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    s = {}
    assert st.collect(lambda: st.stream(d, "NFL", {"NFL_SPREAD"}, s), el.LOOK_CUT, s, max_rows=5) == {"truncated": True}
    assert s["truncated_at_rows"] == 5


def test_render_prints_the_label_first_and_the_tables(tmp_path):
    shadow = _fixture(tmp_path)
    out = st.run(shadow / "settled", st.LOOKS, st.MAP, datetime(2026, 12, 6, 5, 0, tzinfo=timezone.utc))
    md = st.render_md(json.loads(json.dumps(out)))
    assert md.splitlines()[0] == "DESCRIPTIVE - not a test"
    for need in ("Leave one slate week out", "Leave one team out", "Concentration", "Favoured-side tally", "Placebos", "NFL|NFL_SPREAD|T2"):
        assert need in md, need
    assert "NO - read every number" in md                                    # the failed reconcile is printed, not hidden


def test_source_never_writes_a_file_and_the_box_task_is_allowlisted():
    src = open("scripts/earned_leaf_stress_read.py").read()
    assert "'w'" not in src and '"w"' not in src and ".write_text" not in src and "to_csv" not in src
    import box_tasks
    assert box_tasks.TASKS["earned_leaf_stress_read"].endswith("scripts/earned_leaf_stress_read.py")


def test_peak_memory_stays_under_the_bound_on_a_large_stream(tmp_path):
    """About 30k NFL spread rows (a season is a fraction of this) through both passes: the script's own peak RSS stays inside 60 MB."""
    rng = random.Random(5)
    lines = []
    for g in range(1200):
        s = lmf.FREEZE + timedelta(hours=3 * g)
        away, home = PAIRS[g % len(PAIRS)]
        for k in range(8):
            for row in _rows(s.strftime("%y%b%d").upper() + "%d" % (g // 100), away + home, home, 10 + k, s, rng.randint(0, 1), mids=(0.14 + 0.001 * k, 0.12 + 0.001 * k, 0.13)):
                lines.append(json.dumps(row))
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(lines) + "\n")
    r = subprocess.run([sys.executable, "scripts/earned_leaf_stress_read.py", "--shadow", str(tmp_path / "shadow")], capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "src"})
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert out["stream"]["NFL"]["lines"] >= 57000 and out["peak_rss_mb"] <= 60.0, out["peak_rss_mb"]
