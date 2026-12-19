"""W163.1: scripts/run_pot_of_gold.py on fixtures. Parity with the three old runners (every difference named), both shapes, the RFQ hook, memory.
Fixtures only: no network, no demo, no box."""
import json
import math
import resource
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import combo_rfq_demo as RFQ
import nba_combo_shadow as NBA
import nfl_combo_shadow as NFL
import run_pot_of_gold as PG
from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as P
from prediction_market_bot.board_draws import store
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.nba_engine import combo_price as CP
from prediction_market_bot.nfl_engine import combo_price as NCP
from prediction_market_bot.nfl_engine.board_v2 import Board

SUF = "26NOV24BOSWAS"
GK = f"nba:{SUF}"
NOW = datetime(2026, 11, 24, 22, 0, tzinfo=timezone.utc)
TIP = NOW + timedelta(minutes=90)


def nba_draws(version="base", n=6000):
    r = np.random.default_rng(20261217)
    shared = r.integers(-6, 7, n)
    home = 100 + r.integers(0, 24, n) + shared
    away = 100 + r.integers(0, 24, n) - shared
    pts = np.clip(8 + (home - 100) // 2 + r.integers(0, 22, n), 0, None)
    pl = {("away", "JTATUM", "points"): pts, ("away", "JTATUM", "rebounds"): r.integers(0, 14, n),
          ("home", "ADAVIS", "rebounds"): np.clip(r.integers(0, 16, n) + (home - away) // 5, 0, None)}
    return GameDraws(home, away, pl, sport="nba", game_id=GK, model_id="fx", seed=1, as_of="2026-11-24T20:00:00Z", inputs_stamp={"joint_version": version})


def combo(legs, tk="KXMVE-A", ask="0.10", bid="0.05", vol="3"):
    return {"ticker": tk, "mve_collection_ticker": "KXMVENBASINGLEGAME-26", "yes_ask_dollars": ask, "yes_bid_dollars": bid, "yes_ask_size_fp": "10",
            "yes_bid_size_fp": "10", "volume_fp": vol, "last_price_dollars": "0.08",
            "mve_selected_legs": [{"event_ticker": t.rsplit("-", 1)[0] if t.count("-") == 2 else "-".join(t.split("-")[:2]), "market_ticker": t, "side": s} for t, s in legs]}


LEGS = [(f"KXNBAGAME-{SUF}-WAS", "yes"), (f"KXNBATOTAL-{SUF}-215", "yes"), (f"KXNBAREB-{SUF}-WASADAVIS23-7", "yes")]
GAME_ONLY = [(f"KXNBATOTAL-{SUF}-215", "yes"), (f"KXNBASPREAD-{SUF}-WAS4", "no")]


def run(combos, draws=None, anchor_fn=None, shape="engine", jv="base", client=None, tmp=None):
    d = draws or nba_draws()
    return PG.run(combos, lambda gk: d if gk == GK else None, anchor_fn, lambda gk: TIP, NOW, shape=shape, joint_version=jv, client=client, out_dir=tmp)


# --------------------------------------------------------------------------------------------------------------------------- parity
def test_parity_nba_same_game_engine_is_the_old_pricer_to_1e9():
    """No anchor: the new row's raw ``engine`` block equals nba_engine.combo_price (old nba_combo_shadow path) at 1e-9. Nothing else differs."""
    d = nba_draws()
    for legs in (LEGS, GAME_ONLY, [LEGS[1]]):
        old = CP.price_kalshi_combo(d, legs)
        (row,), _ = run([combo(legs)])
        e = row["engine"]
        assert e["p_all"] == pytest.approx(old["p_all"], abs=1e-9)
        assert e["p_naive"] == pytest.approx(old["p_naive"], abs=1e-9)
        assert e["mc_se"] == pytest.approx(old["mc_se"], abs=1e-9)
        assert e["flags"] == old["flags"] and len(e["legs_unpriced"]) == len(old["legs_unpriced"])
        assert row["anchored_engine"]["p_all"] == pytest.approx(old["p_all"], abs=1e-12)    # no anchor_fn -> weights absent -> identical


def test_parity_with_old_runner_rows():
    """nba_combo_shadow.build_rows on the same draws, same combo: engine_p / p_product_of_legs / lift identical; the old row has no anchor, fee or RFQ."""
    d = nba_draws()
    m = combo(LEGS)
    old = NBA.build_rows([m], lambda s: d, lambda s: TIP, NOW, "r")[0]
    (row,), _ = run([m])
    assert row["engine"]["p_all"] == pytest.approx(old["engine_p"], abs=1e-9)
    assert row["engine"]["p_naive"] == pytest.approx(old["p_product_of_legs"], abs=1e-9)
    assert row["engine"]["lift"] == pytest.approx(old["lift"], abs=1e-9)
    assert row["fee_at_ask"] == pytest.approx(old["fee_at_ask_default"], abs=1e-9)        # one fee source (quant/costs) == the old default 0.07 formula
    assert row["band"] == old["band"] and row["minutes_to_tip"] == old["minutes_to_tip"]


def test_fee_source_equals_default_fee_on_a_grid():
    for p in np.linspace(0.01, 0.99, 99):
        assert PG.fee("KXMVENBASINGLEGAME", float(p)) == pytest.approx(NBA.fee_default(float(p)), abs=1e-9)


def test_parity_nba_multigame_product():
    d1, d2 = nba_draws(), nba_draws()
    g2 = "26NOV24LALDEN"
    d2 = GameDraws(d2.home[::-1].copy(), d2.away[::-1].copy(), {}, sport="nba", game_id=f"nba:{g2}", inputs_stamp={"joint_version": "base"})
    legs = [(f"KXNBATOTAL-{SUF}-215", "yes"), (f"KXNBASPREAD-{g2}-DEN3", "yes")]
    old = NBA.price_multigame({SUF: d1, g2: d2}, [(t, s, g) for (t, s), g in zip(legs, (SUF, g2))])
    pc = PG.summarize(P.price_combo({GK: d1, f"nba:{g2}": d2}, L.parse_combo(combo(legs))))
    assert pc["p_all"] == pytest.approx(old["p_all"], abs=1e-9) and pc["mc_se"] == pytest.approx(old["mc_se"], rel=1e-9)
    assert "games_independent" in pc["flags"]       # old: field independence_across_games="assumed"; new: the pricer's flag, same declaration


def test_parity_nfl_exact_board_vs_draws_within_mc_error():
    """DIFFERENCE (named): nfl_combo_shadow prices an exact (margin, total) board; the new runner prices the store's draws. Same distribution sampled
    -> agree within 4 MC se. Not byte-equal and cannot be: one is exact, one is a sample."""
    board = Board(np.array([3, -3, 10, -7]), np.array([41, 41, 51, 45]), np.array([.3, .3, .2, .2]), 100.0)
    g = "26NOV29ATLMIN"
    r = np.random.default_rng(7)
    n = 200_000
    idx = r.choice(4, size=n, p=board.p)
    m, t = board.m[idx], board.t[idx]
    d = GameDraws(((t + m) // 2).astype(int), ((t - m) // 2).astype(int), {}, sport="nfl", game_id=f"nfl:{g}", inputs_stamp={"joint_version": "base"})
    legs = [(f"KXNFLTOTAL-{g}-50", "yes"), (f"KXNFLSPREAD-{g}-MIN3", "no")]
    old = NCP.price_combo(board, "MIN", "ATL", legs)
    new = PG.summarize(P.price_combo({f"nfl:{g}": d}, L.parse_combo({"ticker": "X", "mve_selected_legs": [{"market_ticker": t_, "side": s} for t_, s in legs]})))
    assert old["p_all"] is not None and new["p_all"] is not None
    assert abs(new["p_all"] - old["p_all"]) <= 4 * new["mc_se"] + 1e-9, (old["p_all"], new["p_all"], new["mc_se"])


def test_anchoring_is_the_named_difference_old_runners_never_anchored():
    """With an anchor_fn the anchored block moves off the raw block; raw stays the old runners' number."""
    d = nba_draws()
    from prediction_market_bot.board_draws.anchor import AnchoredDraws
    w = np.ones(d.n)
    w[d.home - d.away > 0] *= 3.0           # tilt toward home wins
    w /= w.sum()

    def fn(g, gk, ts):
        return AnchoredDraws(g, w, float(1 / (w ** 2).sum()), "ok", ("KXNBAGAME",), {}, {})
    (row,), _ = run([combo(GAME_ONLY)], anchor_fn=fn)
    old = CP.price_kalshi_combo(d, GAME_ONLY)
    assert row["engine"]["p_all"] == pytest.approx(old["p_all"], abs=1e-9)
    assert row["anchored_engine"]["p_all"] != pytest.approx(old["p_all"], abs=1e-4)
    assert row["anchor"][GK]["status"] == "ok"


# --------------------------------------------------------------------------------------------------------------------------- shapes
def test_two_shapes_are_both_recorded_and_the_flag_reroutes():
    m = combo(LEGS)
    (e,), _ = run([m], shape="engine")
    (s,), _ = run([m], shape="standin")
    assert e["anchored_engine"] == s["anchored_engine"] and e["anchored_standin"] == s["anchored_standin"]
    assert e["routed_p"] == e["anchored_engine"]["p_all"] and s["routed_p"] == s["anchored_standin"]["p_all"]
    assert e["anchored_engine"]["p_all"] != s["anchored_standin"]["p_all"]            # the player legs are dependent on the game in the draws
    assert "standin_players_independent" in s["anchored_standin"]["flags"]
    with pytest.raises(ValueError):
        run([m], shape="other")


def test_standin_equals_engine_when_no_player_legs_and_one_leg():
    (r,), _ = run([combo([LEGS[1]])])
    assert r["anchored_standin"]["p_all"] == pytest.approx(r["anchored_engine"]["p_all"], abs=1e-12)


def test_joint_version_mismatch_is_skipped_never_priced_on_another_version():
    rows, summ = run([combo(LEGS)], draws=nba_draws(version="w161_4_nba_a"), jv="base")
    assert rows == [] and summ["skipped"] == {"joint_version_mismatch": 1}
    rows, _ = run([combo(LEGS)], draws=nba_draws(version="w161_4_nba_a"), jv="w161_4_nba_a")
    assert len(rows) == 1 and rows[0]["joint_version"] == "w161_4_nba_a"


def test_unpriced_leg_is_null_not_guessed():
    m = combo(LEGS + [(f"KXNBASTL-{SUF}-BOSJTATUM0-2", "yes")])
    (r,), _ = run([m])
    assert r["routed_p"] is None and r["anchored_engine"]["p_all"] is None and r["anchored_engine"]["p_priced_subset"] is not None
    assert r["rule"]["arm"] == "no_bet"


# --------------------------------------------------------------------------------------------------------------------------- row contract
def test_row_is_combo_source_orders_false_kelly_zero_and_matches_fields():
    (r,), s = run([combo(LEGS)])
    assert set(r) == set(C.COMBO_FIELDS)
    assert r["row_source"] == "combo" and r["orders"] is False and r["kelly_fraction"] == 0 and r["schema"] == C.SCHEMA
    assert r["rfq"]["status"] == "not_requested" and r["rfq"]["reason"] == "rfq_off"
    assert C.normalize_row(r)["row_source"] == "combo"
    assert r["rule"]["margin"] == RFQ.EDGE_MARGIN and r["rule"]["pot_of_gold_ask"] == NFL.POT_OF_GOLD_ASK     # no new constants
    json.dumps(r)


def test_entry_rule_is_the_flat_rule_unchanged():
    for p, bid, ask in ((0.3, 0.0, 0.05), (0.2, 0.45, 0.5), (0.2, 0.19, 0.21), (None, 0, 0)):
        assert PG.entry_rule(p, bid, ask)["arm"] == NFL.pick_arm(p, bid, ask)[0]


def test_window_and_no_tip_are_counted():
    d = nba_draws()
    rows, s = PG.run([combo(LEGS)], lambda gk: d, None, lambda gk: NOW + timedelta(minutes=5), NOW)
    assert rows == [] and s["skipped"] == {"outside_window": 1}
    rows, s = PG.run([combo(LEGS)], lambda gk: d, None, lambda gk: None, NOW)
    assert s["skipped"] == {"no_tip": 1}


def test_off_by_default(monkeypatch, capsys):
    monkeypatch.delenv(PG.SWITCH, raising=False)
    assert PG.main(["--draws-root", "x"]) == 0 and "POT_OF_GOLD_OFF" in capsys.readouterr().out


def test_store_roundtrip_end_to_end(tmp_path, monkeypatch):
    store.save(str(tmp_path / "draws"), nba_draws())
    cj, tj = tmp_path / "c.json", tmp_path / "t.json"
    cj.write_text(json.dumps([PG.compact(combo(LEGS))]))
    tj.write_text(json.dumps({GK: TIP.isoformat()}))
    monkeypatch.setenv(PG.SWITCH, "on")
    out = tmp_path / "o.jsonl"
    assert PG.main(["--draws-root", str(tmp_path / "draws"), "--combos", str(cj), "--tips", str(tj), "--no-anchor", "--now", NOW.isoformat(), "--out", str(out)]) == 0
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert len(rows) == 1 and rows[0]["engine"]["p_all"] is not None and rows[0]["draws"][GK]["seed"] == 1


# --------------------------------------------------------------------------------------------------------------------------- RFQ
class Fake:
    def __init__(self, mode="quote"):
        self.mode, self.n, self.sent = mode, 0, {"create": 0, "accept": 0}
        self.accepted = 0

    def market(self, t): return {"ok": True, "status": 200, "body": {}}
    def create_combo(self, c, legs): return {"ok": False, "status": 400, "body": {}}

    def create_rfq(self, t):
        self.n += 1
        return {"ok": True, "status": 201, "body": {"id": f"r{self.n}"}}

    def quotes(self, rid):
        q = [{"id": "q" + rid, "yes_bid_dollars": "0.10", "no_bid_dollars": "0.80"}] if self.mode == "quote" else []
        return {"ok": True, "status": 200, "body": {"quotes": q}}

    def accept(self, *a):
        self.accepted += 1
        return {"ok": True, "status": 204, "body": {}}

    def cancel_rfq(self, rid): return {"ok": True, "status": 204, "body": {}}


def _rfq_run(tmp_path, mode, combos):
    t = [0.0]
    d = nba_draws()
    fake = Fake(mode)
    rows, s = PG.run(combos, lambda gk: d, None, lambda gk: TIP, NOW, client=fake, out_dir=tmp_path,
                     rfq_kw=dict(sleep=lambda x: t.__setitem__(0, t[0] + x), clock=lambda: t[0]))
    return rows, s, fake


def test_rfq_answer_sits_beside_the_prices_and_never_accepts(tmp_path):
    rows, s, fake = _rfq_run(tmp_path, "quote", [combo(LEGS, tk="A"), combo(GAME_ONLY, tk="B")])
    assert fake.accepted == 0 and s["rfq"]["accepted"] == 0
    for r in rows:
        q = r["rfq"]
        assert q["status"] == "quote" and q["buy_yes_price"] == pytest.approx(0.20) and q["buy_no_price"] == pytest.approx(0.90)
        assert q["fee_at_buy_yes"] == pytest.approx(PG.fee("KXMVENBASINGLEGAME", 0.20)) and q["accept_possible"] in (True, False)
        assert q["yes_minus_routed"] == pytest.approx(0.20 - r["routed_p"], abs=1e-4)
    assert s["rfq_status"] == {"quote": 2}


def test_rfq_no_answer_and_ineligible_are_reported_not_dropped(tmp_path):
    flagged = combo(LEGS + [(f"KXNBASTL-{SUF}-BOSJTATUM0-2", "yes")], tk="C")           # unpriced leg -> ineligible for an RFQ
    rows, s, _ = _rfq_run(tmp_path, "none", [combo(LEGS, tk="A"), flagged])
    by = {r["ticker"]: r["rfq"] for r in rows}
    assert by["A"]["status"] == "no_answer" and by["C"]["status"] == "not_requested" and by["C"]["reason"] == "ineligible_for_rfq"
    assert s["rfq_status"] == {"no_answer": 1, "not_requested": 1}


def test_rfq_hook_defaults_leave_combo_rfq_demo_unchanged(tmp_path):
    """run() with no new arguments still accepts on an engine edge and calls nobody back (the old caller's contract)."""
    t = [0.0]
    fake = Fake("quote")
    r = dict(market_ticker="A", engine_p=0.5, p_product_of_legs=0.4, n_legs=2, minutes_to_tip=60, quote_state="bid", resolved=True, mc_se=0.005, flags=[],
             legs_unpriced=[], legs=[])
    RFQ.run(fake, [r], {}, NOW, tmp_path, sleep=lambda x: t.__setitem__(0, t[0] + x), clock=lambda: t[0])
    assert fake.accepted == 1


# --------------------------------------------------------------------------------------------------------------------------- memory
MEMORY_LINE = {}


FIXTURE_CODE = """
import sys, resource, json
from datetime import datetime, timedelta, timezone
import numpy as np
sys.path[:0] = ['{r}/src', '{r}/scripts']
SUF = '26NOV24BOSWAS'
NOW = datetime(2026, 11, 24, 22, 0, tzinfo=timezone.utc)
TIP = NOW + timedelta(minutes=90)
LEGS = [('KXNBAGAME-%s-WAS' % SUF, 'yes'), ('KXNBATOTAL-%s-215' % SUF, 'yes'), ('KXNBAREB-%s-WASADAVIS23-7' % SUF, 'yes')]
def combo(tk):
    return {{'ticker': tk, 'mve_collection_ticker': 'KXMVENBASINGLEGAME-26', 'yes_ask_dollars': '0.10', 'yes_bid_dollars': '0.05', 'yes_ask_size_fp': '10',
            'yes_bid_size_fp': '10', 'volume_fp': '3', 'last_price_dollars': '0.08',
            'mve_selected_legs': [{{'event_ticker': '-'.join(t.split('-')[:2]), 'market_ticker': t, 'side': s}} for t, s in LEGS]}}
def draws(GameDraws, n=20000):
    r = np.random.default_rng(20261217)
    sh = r.integers(-6, 7, n)
    home = 100 + r.integers(0, 24, n) + sh
    away = 100 + r.integers(0, 24, n) - sh
    pl = {{('away', 'JTATUM', 'points'): np.clip(8 + (home - 100) // 2 + r.integers(0, 22, n), 0, None), ('away', 'JTATUM', 'rebounds'): r.integers(0, 14, n),
          ('home', 'ADAVIS', 'rebounds'): np.clip(r.integers(0, 16, n) + (home - away) // 5, 0, None)}}
    return GameDraws(home, away, pl, sport='nba', game_id='nba:' + SUF, model_id='fx', seed=1, as_of='2026-11-24T20:00:00Z', inputs_stamp={{'joint_version': 'base'}})
from prediction_market_bot.memory_guard import peak_rss_mb as rss
combos = [combo('K%d' % i) for i in range(200)]
base = rss()
if sys.argv[1] == 'new':
    import run_pot_of_gold as PG
    from prediction_market_bot.board_draws.contract import GameDraws
    after_import = rss()
    d = draws(GameDraws)
    PG.run(combos, lambda gk: d, None, lambda gk: TIP, NOW)
else:
    import nba_combo_shadow as N
    from prediction_market_bot.board_draws.contract import GameDraws
    after_import = rss()
    d = draws(GameDraws)
    N.build_rows(combos, lambda s: d, lambda s: TIP, NOW, 'r')
heavy = sorted(m for m in ('pandas', 'scipy', 'pyarrow', 'sklearn', 'pytest') if m in sys.modules)
print(json.dumps(dict(base=base, after_import=after_import, peak=rss(), heavy=heavy)))
"""


def test_memory_new_runner_vs_old_nba_runner_import_and_slate():
    """Peak RSS of the runner on a fixture slate, one clean process each. NOT through this test module: importing it pulls pytest, the NFL engine and
    pandas / scipy / pyarrow, which is what CI measured at 1,209 MB (W164.1). The NBA path of the runner must not load the NFL engine at all."""
    import subprocess
    code = FIXTURE_CODE.format(r=ROOT)
    out = {}
    for w in ("new", "old"):
        res = subprocess.run([sys.executable, "-c", code, w], capture_output=True, text=True, cwd=str(ROOT), timeout=300)
        assert res.returncode == 0, res.stderr[-800:]
        out[w] = json.loads(res.stdout.strip().splitlines()[-1])
    n, o = out["new"], out["old"]
    MEMORY_LINE["line"] = (f"200 combos x 1 game x 20000 draws, clean process: new runner import {n['after_import']:.0f} MB, peak {n['peak']:.0f} MB, heavy modules {n['heavy']}; "
                           f"old nba_combo_shadow peak {o['peak']:.0f} MB, heavy {o['heavy']}")
    print(MEMORY_LINE["line"])
    assert "pandas" not in n["heavy"] and "pyarrow" not in n["heavy"], n          # the NFL engine stays out of an NBA run
    assert n["peak"] < 700, n


def test_peak_rss_is_this_process_not_the_parents(tmp_path):
    """W165.2: ru_maxrss is inherited through fork+exec on Linux (a bare child read the parent's 1.2 GB peak in CI). peak_rss_mb reads VmHWM."""
    import subprocess
    from prediction_market_bot.memory_guard import peak_rss_mb
    f = tmp_path / "status"
    f.write_text("Name:\tx\nVmPeak:\t  999999 kB\nVmHWM:\t   20480 kB\nVmRSS:\t   10240 kB\n")
    assert peak_rss_mb(str(f)) == 20.0
    ballast = bytearray(400 * 1024 * 1024)                      # parent's own high-water mark, well above a bare interpreter
    ballast[::4096] = b"\x01" * len(ballast[::4096])
    code = f"import sys; sys.path.insert(0, {str(ROOT / 'src')!r}); from prediction_market_bot.memory_guard import peak_rss_mb; print(peak_rss_mb())"
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr[-400:]
    assert float(res.stdout.strip().splitlines()[-1]) < 150, res.stdout
    del ballast
