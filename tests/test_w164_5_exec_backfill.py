"""W164.5: the execution backfill on hand-built books and tapes. Nothing touches a venue or the real archive."""
import gzip
import json
import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for p in (REPO / "src", REPO / "scripts", REPO / "12_EXPLORATORY" / "exec_backfill"):
    sys.path.insert(0, str(p))

import backfill as bf  # noqa: E402
import calibrate_read as cal  # noqa: E402
import data as dd  # noqa: E402
import net_read as nr  # noqa: E402
import sealed as sl  # noqa: E402
import exec_backfill_net_read as enr  # noqa: E402

T0 = 1_800_000_000.0
TK = "KXNBAGAME-26DEC20LALBOS-LAL"      # a PRINT_SERIES ticker: the tape captures it (spreads / totals are not captured)


def dec(side="yes", limit=0.40, contracts=1, ts=T0, arm="FADE"):
    return bf.Decision(TK, side, limit, arm, ts, 60.0, contracts)


def pr(dt, yes, n=1.0):
    return {"ts": T0 + dt, "yes": yes, "no": 100 - yes, "n": n, "taker": None}


# ---------------------------------------------------------------- taker
def test_taker_yes_pays_the_ask_and_the_fee():
    r = bf.backfill(dec(limit=None), [(T0 - 10, 0.40, 0.43)])
    assert r["taker_fill"] == "yes" and r["taker_price"] == 0.43 and r["taker_size_src"] == "quote" and r["book_age_s"] == 10
    assert r["fee"] is not None and r["fee"] > 0


def test_taker_no_side_pays_one_minus_the_bid():
    r = bf.backfill(dec(side="no", limit=None), [(T0 - 1, 0.40, 0.43)])
    assert r["taker_price"] == 0.60


def test_taker_not_marketable_when_ask_is_above_limit():
    r = bf.backfill(dec(limit=0.40), [(T0 - 1, 0.38, 0.43)])
    assert r["taker_fill"] == "no" and r["marketable"] is False


def test_taker_never_uses_a_future_or_stale_book():
    assert bf.backfill(dec(limit=None), [(T0 + 5, 0.40, 0.43)])["taker_fill"] == "no_book"          # future row
    assert bf.backfill(dec(limit=None), [(T0 - 301, 0.40, 0.43)])["taker_fill"] == "no_book"        # older than N
    assert bf.backfill(dec(limit=None), [(T0 - 301, 0.40, 0.43)], book_max_age_s=600)["taker_fill"] == "yes"


def test_taker_size_needs_a_depth_sample_beyond_one_contract():
    books = [(T0 - 10, 0.40, 0.43)]
    assert bf.backfill(dec(limit=None, contracts=5), books)["taker_fill"] == "unknown_depth"
    deep = [{"ts": T0 - 20, "yes_bid": 0.40, "yes_ask": 0.43, "size_yes_bid": 3, "size_no_bid": 9}]
    r = bf.backfill(dec(limit=None, contracts=5), books, deep)
    assert r["taker_fill"] == "yes" and r["taker_size_src"] == "depth"        # YES buyer reads the NO-bid size (9)
    r = bf.backfill(dec(side="no", limit=None, contracts=5), books, deep)
    assert r["taker_fill"] == "no"                                              # NO buyer reads the YES-bid size (3) < 5
    shifted = [{"ts": T0 - 20, "yes_bid": 0.30, "yes_ask": 0.33, "size_yes_bid": 3, "size_no_bid": 99}]
    assert bf.backfill(dec(limit=None, contracts=5), books, shifted)["taker_fill"] == "unknown_depth"  # depth for a different level


# ---------------------------------------------------------------- resting
def test_resting_sure_maybe_no():
    assert bf.backfill(dec(limit=0.40), [], [], [pr(5, 39)])["resting"] == "sure"        # strictly through
    r = bf.backfill(dec(limit=0.40), [], [], [pr(5, 40)])
    assert r["resting"] == "maybe" and r["resting_price"] == 0.40                        # at the limit only
    assert bf.backfill(dec(limit=0.40), [], [], [pr(5, 41)])["resting"] == "no"
    assert bf.backfill(dec(limit=0.40), [], [], [pr(61, 30)])["resting"] == "no"         # after the life
    assert bf.backfill(dec(limit=0.40), [], [], [pr(-1, 30)])["resting"] == "no"         # before the order
    assert bf.backfill(dec(limit=0.40), [], [], [pr(60, 39)])["resting"] == "sure"       # life is inclusive


def test_resting_through_volume_must_cover_the_order():
    assert bf.backfill(dec(limit=0.40, contracts=5), [], [], [pr(5, 39, 2), pr(9, 38, 2)])["resting"] == "maybe"   # 4 < 5
    assert bf.backfill(dec(limit=0.40, contracts=5), [], [], [pr(5, 39, 2), pr(9, 38, 3)])["resting"] == "sure"


def test_resting_no_side_reads_the_no_price():
    assert bf.backfill(dec(side="no", limit=0.55), [], [], [pr(5, 46)])["resting"] == "sure"    # no price 54 < 55
    assert bf.backfill(dec(side="no", limit=0.55), [], [], [pr(5, 44)])["resting"] == "no"      # no price 56


def test_resting_without_tape_is_unknown_not_no():
    r = bf.backfill(dec(limit=0.40), [], [], [], tape_covered=False)
    assert r["resting"] == "unknown_tape" and r["resting_price"] is None
    assert bf.backfill(dec(limit=None), [], [], [])["resting"] == "na"


def test_resting_fee_is_the_maker_fee():
    r = bf.backfill(dec(limit=0.40, contracts=10), [], [], [pr(5, 39)])
    taker_fee = bf.fee_of("KXNBAGAME", 0.40, 10, "taker")
    assert r["resting_fee"] is not None and r["resting_fee"] <= taker_fee


def test_net_per_contract():
    assert bf.net_per_contract(1.0, 0.43, 0.02, 2) == 1.0 - 0.43 - 0.01
    assert bf.net_per_contract(0.0, 0.43, None, 1) is None


# ---------------------------------------------------------------- loaders
def _gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(str(path) + ".gz", "wt") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def test_loaders_read_plain_dense_depth_and_tape(tmp_path):
    arch, dense, tape = tmp_path / "A", tmp_path / "D", tmp_path / "T"
    arch.mkdir()
    (arch / "prices_2026-12-10.jsonl").write_text(json.dumps({"run_ts": "2026-12-10T01:00:00Z", "ticker": TK, "yes_bid": "0.40", "yes_ask": "0.43"}) + "\n")
    _gz(dense / "games" / "2026-12-10.jsonl", [{"run_ts": "2026-12-10T01:05:00Z", "ticker": TK, "yes_bid_dollars": "0.41", "yes_ask_dollars": "0.44"},
                                                {"run_ts": "2026-12-10T01:06:00Z", "ticker": TK, "yes_bid_dollars": "0.50", "yes_ask_dollars": "0.40"}])  # crossed: dropped
    (arch / "depth_2026-12-10.jsonl").write_text(json.dumps({"run_ts": "2026-12-10T01:00:00Z", "ticker": TK, "usable": True, "mid_cents": 41.5, "half_spread_cents": 1.5,
                                                              "top_of_book_contracts": {"yes": 7, "no": 11}}) + "\n")
    _gz(tape / "2026-12-10.jsonl", [{"ticker": TK, "created_time": "2026-12-10T01:00:30Z", "yes_price_dollars": "0.39", "count_fp": "3.00", "taker_side": "no"},
                                    {"ticker": "OTHER", "created_time": "2026-12-10T01:00:31Z", "yes_price_dollars": "0.50", "count_fp": "1.00"}])
    days = ["2026-12-10"]
    books = dd.load_books(arch, dense, {TK}, days)
    assert [round(b[1], 2) for b in books[TK]] == [0.40, 0.41]
    depth = dd.load_depth(arch, {TK}, days)[TK][0]
    assert depth["size_yes_bid"] == 7 and depth["size_no_bid"] == 11 and abs(depth["yes_ask"] - 0.43) < 1e-9
    prints, alive = dd.load_prints(tape, {TK}, days)
    assert len(prints[TK]) == 1 and prints[TK][0]["yes"] == 39 and prints[TK][0]["n"] == 3.0 and "OTHER" not in prints
    assert len(alive) == 1
    ts = prints[TK][0]["ts"]
    assert dd.tape_covered(TK, ts, 60, alive, {"KXNBAGAME"}) and not dd.tape_covered(TK, ts, 60, alive, {"KXNBASPREAD"})
    assert not dd.tape_covered(TK, ts + 3600, 60, alive, {"KXNBAGAME"})


# ---------------------------------------------------------------- calibration
def test_compare_counts_agreement_and_the_direction_of_the_miss():
    books = {TK: [(T0 - 5, 0.38, 0.43)]}
    prints = {TK: [pr(10, 39)]}          # a print through a 0.40 resting bid: backfill says SURE
    decs = [{"id": "o1", "ts": T0, "ticker": TK, "side": "yes", "limit": 0.40, "arm": "FADE", "sport": "NBA", "contracts": 1, "placement": "rest", "life": 60.0},
            {"id": "o2", "ts": T0, "ticker": TK, "side": "yes", "limit": 0.40, "arm": "FADE", "sport": "NBA", "contracts": 1, "placement": "rest", "life": 60.0}]
    actual = {"o1": {"n": 1.0, "taker": False, "yes": 40, "no": 60}}      # o1 filled on demo, o2 did not
    res = cal.compare(decs, actual, T0 - 1000, lambda day, tickers: (books, {}, prints, {int(T0 // 60)}))
    c = res["table"]["FADE|rest"]
    assert c["orders"] == 2 and c["demo_filled"] == 1
    assert c["lo_TP"] == 1 and c["lo_FP"] == 1           # o2: backfill filled, demo did not = over-fill
    r = cal.rates(res["table"])["FADE|rest"]["lo"]
    assert r["agree"] == 0.5 and r["overfill"] == 0.5 and r["underfill"] == 0.0
    assert res["price_gap_cents"]["FADE|rest"] == (0.0, 1)
    assert res["coverage"]


def test_compare_leaves_unresolved_and_undecidable_out_of_the_rates():
    decs = [{"id": "o1", "ts": T0, "ticker": TK, "side": "yes", "limit": 0.40, "arm": "RIDE", "sport": "NBA", "contracts": 1, "placement": "rest", "life": 60.0}]
    res = cal.compare(decs, {}, T0 + 10_000, lambda d, t: ({}, {}, {}, set()))           # order older than the oldest fill the venue returns
    assert res["table"]["RIDE|rest"]["unresolved"] == 1 and "lo_TN" not in res["table"]["RIDE|rest"]
    res = cal.compare(decs, {}, T0 - 10, lambda d, t: ({}, {}, {}, set()))               # no book, no tape: the history cannot say
    c = res["table"]["RIDE|rest"]
    assert c["lo_undecidable"] == 1 and c.get("lo_TN", 0) == 0


def test_calibrate_reads_no_outcome_fields():
    import ast
    tree = ast.parse((REPO / "12_EXPLORATORY/exec_backfill/calibrate_read.py").read_text())
    strings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            strings.append(node.value)
    doc_ids = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef)) and n.body
               and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant)}
    code_strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc_ids]
    for banned in ("/portfolio/settlements", "market_result", "settled_time", "revenue", "/markets/" ):
        assert not any(banned in x for x in code_strings), banned


# ---------------------------------------------------------------- seals and net
def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def test_seal_rules_match_the_verified_populations():
    assert sl.seal_of("MODEL_FADE", "NHL_PUCK_LINE", _utc(2026, 12, 14)) == "H-POOLED-1"
    assert sl.seal_of("RIDE", "NHL_PUCK_LINE", _utc(2026, 12, 14)) == "LEAF-MAP-FWD"           # not pooled-1, but a v1 leaf from the freeze
    assert sl.seal_of("RIDE", "NBA_GAME_TOTAL", _utc(2026, 11, 12, 0, 24)) is None            # fit / held-out data, never forward
    assert sl.seal_of("RIDE", "NBA_GAME_TOTAL", _utc(2026, 11, 12, 0, 25)) == "LEAF-MAP-FWD"
    assert sl.seal_of("MODEL_FADE", "NFL_SPREAD", _utc(2026, 11, 7)) is None                    # post-floor, pre-freeze: usable
    assert sl.seal_of("FADE", "MLB_MONEYLINE", _utc(2026, 10, 1)) is None


def _rec(arm, game, seal, take=0.05, rest=None):
    return (arm, "NBA NBA_SPREAD", "leaf1", game, "post", seal,
            {"taker_net": take, "taker_state": "yes", "rest_net": rest, "rest_state": "sure" if rest is not None else "no", "ts": T0})


def test_sealed_populations_reach_only_the_file_and_its_hash(tmp_path):
    recs = [_rec("RIDE", "g%d" % i, None, 0.04) for i in range(20)] + [_rec("MODEL_FADE", "s%d" % i, "H-POOLED-1", 0.9876) for i in range(20)]
    handle = enr.sealed_writer(tmp_path / "sealed", _utc(2026, 12, 19, 5))(recs)
    p = Path(handle["path"])
    assert set(handle) == {"path", "sha256"} and len(handle["sha256"]) == 64
    assert stat.S_IMODE(os.stat(p).st_mode) == 0o600
    import hashlib
    assert hashlib.sha256(p.read_bytes()).hexdigest() == handle["sha256"]
    assert "0.9876" in p.read_text()
    res = nr.summarise([r for r in recs if not r[5]])
    res.update(schema=nr.SCHEMA, label="L", floor="F", rows_read=1, skipped={}, min_games_for_interval=15, sealed_file=handle, sealed_rules=[("H-POOLED-1", "MODEL_FADE", ("NBA_SPREAD",), "2026-12-14T00:00:00Z")])
    res["routing_words_by_arm"] = {k: nr.survives(v) for k, v in res["by_arm"].items()}
    res["routing_words_by_family_arm"] = {k: nr.survives(v) for k, v in res["by_family_arm"].items()}
    out = nr.render(res)
    assert "0.9876" not in out and "s0" not in out and "MODEL_FADE|" not in out.split("EBN_LEAVES_JSON")[0].split("BY ARM")[1]
    assert handle["sha256"] in out
    assert "survives costs as a taker" in out         # 20 games at +0.04, no variance: interval above 0


def test_no_sealed_rows_writes_nothing(tmp_path):
    assert enr.sealed_writer(tmp_path / "s", _utc(2026, 12, 19))([_rec("RIDE", "g", None)]) is None
    assert not (tmp_path / "s").exists()


def test_summarise_columns_and_the_pooled_fills():
    recs = [_rec("FADE", "g%d" % i, None, take=0.10, rest=0.20) for i in range(16)]
    cell = nr.summarise(recs)["by_arm"]["FADE"]
    assert cell["taker"]["fills"] == 16 and cell["sure_rest"]["fills"] == 16 and cell["taker_plus_sure_rest"]["fills"] == 32
    assert abs(cell["taker_plus_sure_rest"]["net"] - 0.15) < 1e-9 and cell["taker"]["games"] == 16


def test_backfill_row_replay_sure_rest_needs_the_tape():
    row = {"market_ticker": TK, "ts_utc": datetime.fromtimestamp(T0, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "yes_bid": 0.40, "yes_ask": 0.43, "y": 1.0}
    a = nr.backfill_row(row, "RIDE", "yes")
    assert a["taker_net"] is not None and a["rest_state"] == "unknown_tape" and a["rest_net"] is None
    b = nr.backfill_row(row, "RIDE", "yes", [pr(5, 39)], True)
    assert b["rest_state"] == "sure" and b["rest_net"] is not None and b["rest_net"] > a["taker_net"]    # maker pays 0.40 not 0.43
    c = nr.backfill_row(row, "RIDE", "yes", [pr(5, 40)], True)
    assert c["rest_state"] == "maybe" and c["rest_net"] is None                                          # only sure fills count


def test_box_keys_are_allowlisted_read_only():
    import box_tasks
    for k, script in (("exec_backfill_calibrate_read", "12_EXPLORATORY/exec_backfill/calibrate_read.py"), ("exec_backfill_net_read", "scripts/exec_backfill_net_read.py")):
        cmd = box_tasks.TASKS[k]
        assert script in cmd and "MemoryMax" in cmd and "install" not in cmd and ">>" not in cmd
