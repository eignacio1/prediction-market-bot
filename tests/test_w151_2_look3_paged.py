"""W151.2 (B-201): look_3_cut gets what W150.3 gave Look 2 - a paged twin, a count-only read - proved row for row.

Proved on a fixture big enough for >= 3 pages at the REAL page cap (45,000 B), through the real scripts' ``main`` with only the venue pull
replaced: (1) the pages concatenate to look_3_cut's unpaged rows byte for byte and the assembled header equals the unpaged header; (2) the D14
earned_leaf_taker drop count is identical in the unpaged header, every page header and the count read; (3) a missing, doubled, truncated, altered
or mixed-plan page makes the assembler refuse, with no rows; (4) the count read prints counts and bytes only; (5) the five box tasks are
allowlisted, read-only and exempt from the wait line; (6) nothing in Look 2's closure can see any of this."""
import ast
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import arm_orders_read as aor  # noqa: E402
import box_tasks  # noqa: E402
import exec_fills_export as ee  # noqa: E402
import look_3_count_read as cr  # noqa: E402
import look_3_cut as l3  # noqa: E402
import look_3_cut_paged as pg  # noqa: E402
from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402

BEFORE = "2026-12-14T12:00:00+00:00"
N_TAKER = 6


def order(i, *, placement="rest_touch", series="KXNBASPREAD"):
    m = i % 600
    return {"order_id": f"O{i}", "arm": ("RIDE", "FADE", "MOMENTUM")[i % 3], "sport": "NBA", "ts": BEFORE, "ticker": f"{series}-G{i}-AAA{i % 7}",
            "series": series, "side": "yes", "hours": 1.5 + (i % 40) / 3, "placement": placement, "filled": True, "contracts": 1.0,
            "fill_price": 0.2 + (i % 60) / 100, "fee_per_contract": 0.01, "won": [True, False, None][i % 3],
            "fill_ts": f"2026-12-{1 + i // 600 + 10:02d}T{m // 60:02d}:{m % 60:02d}:00+00:00"}


def fixture(n=1300, takers=N_TAKER):
    return [order(i) for i in range(n)] + [order(10_000 + i, placement=elt.PLACEMENT, series="KXNFLSPREAD") for i in range(takers)]


class FakeClient:
    _get = staticmethod(lambda *a, **k: {})


def wire(monkeypatch, tmp_path, records):
    log = tmp_path / "orders.jsonl"
    log.write_text("\n".join(json.dumps({"event": "arm_order", "ok": True, "order_id": r["order_id"], "ts": r["ts"]}) for r in records) + "\n")
    monkeypatch.setattr(ar, "SWITCH_REQUEST", tmp_path / "no_request.md")
    monkeypatch.setattr(ee, "LOG", log)
    monkeypatch.setattr(aor, "demo_client", lambda: (FakeClient(), None))
    monkeypatch.setattr(fj, "load_placed", lambda path: ([{"order_id": r["order_id"]} for r in records], {}))
    monkeypatch.setattr(fj, "run", lambda orders, get: {"records": records, "read_utc": "2026-12-15T10:00:00Z", "horizon": {"fixture": True}})


def run(capsys, main, *args):
    code = main(*args)
    return code, capsys.readouterr().out


@pytest.fixture
def world(monkeypatch, tmp_path, capsys):
    recs = fixture()
    wire(monkeypatch, tmp_path, recs)
    code, unpaged = run(capsys, l3.main)
    assert code == 0
    outs = [run(capsys, pg.main, ["--page", str(k)])[1] for k in range(1, 5)]
    return recs, unpaged, outs


def real_pages(outs):
    return [o for o in outs if json.loads(o.splitlines()[0])[pg.KEY]["page_exists"]]


# ---- (1) byte-for-byte --------------------------------------------------------------------------------------------------------------------
def test_pages_concatenate_to_the_unpaged_output_byte_for_byte(world):
    _, unpaged, outs = world
    head_u, *rows_u = unpaged.splitlines()
    pages = real_pages(outs)
    assert len(pages) >= 3                                                                   # the fixture needs three pages at the real cap
    assert json.loads(head_u)["fits_bridge_cap"] is False and json.loads(head_u)["use"] == "look_3_cut_paged"
    joined = [x for o in pages for x in o.splitlines()[1:]]
    assert joined == rows_u and "\n".join(joined) == "\n".join(rows_u)                       # same rows, same order, same bytes
    for o in pages:
        h = json.loads(o.splitlines()[0])
        assert h[pg.KEY]["page_row_bytes"] <= pg.PAGE_CAP and len(o.encode()) < 60_000       # each page clears the bridge's cut line
        assert {k: v for k, v in h.items() if k != pg.KEY} == json.loads(head_u)             # the paged header IS the unpaged header + the page object
    head, rows, meta = pg.assemble(pages)
    assert head == json.loads(head_u) and rows == rows_u and meta["pages"] == len(pages)
    assert "\n".join([json.dumps(head, default=str), *rows]) + "\n" == unpaged               # the assembled output is the unpaged output
    p = [json.loads(o.splitlines()[0])[pg.KEY] for o in pages]
    assert [x["page"] for x in p] == list(range(1, len(pages) + 1)) and {x["pages"] for x in p} == {len(pages)}
    assert p[0]["row_from"] == 1 and all(b["row_from"] == a["row_to"] + 1 for a, b in zip(p, p[1:])) and p[-1]["row_to"] == len(rows_u)
    assert len({x["plan_sha"] for x in p}) == 1 and {x["total_rows"] for x in p} == {len(rows_u)}


def test_a_page_past_the_plan_is_a_clean_not_a_page_and_the_assembler_ignores_it(world):
    _, unpaged, outs = world
    extra = outs[-1]
    assert not json.loads(extra.splitlines()[0])[pg.KEY]["page_exists"] and len(extra.splitlines()) == 1
    head, rows, _ = pg.assemble(outs)                                                         # all four given, page 4 does not exist: fine
    assert rows == unpaged.splitlines()[1:]


def test_the_paged_twin_uses_look_3_cuts_own_row_function():
    assert pg.l3 is l3 and l3.cut_rows.__module__ == "look_3_cut"
    src = (ROOT / "scripts" / "look_3_cut_paged.py").read_text()
    assert "look_3_cut(" not in src.replace("l3.cut_rows", "") and "export_rows" not in src.split('"""')[2]   # no second copy of the cut or the row build


# ---- (2) D14 --------------------------------------------------------------------------------------------------------------------------------
def test_d14_exclusion_count_is_identical_everywhere(world, monkeypatch, capsys):
    _, unpaged, outs = world
    cut = json.loads(unpaged.splitlines()[0])["look_3_cut"]
    assert cut["dropped_earned_leaf_taker"] == N_TAKER and cut["dropped_earned_leaf_taker_filled"] == N_TAKER
    for o in real_pages(outs):
        assert json.loads(o.splitlines()[0])["look_3_cut"] == cut
    assert not any("KXNFLSPREAD" in x for o in outs for x in o.splitlines())                  # no taker row on any page
    code, out = run(capsys, cr.main)
    d = json.loads(out)
    assert code == 0 and d["dropped_earned_leaf_taker"] == N_TAKER and d["dropped_earned_leaf_taker_filled"] == N_TAKER
    assert d["dropped_orders"] == cut["dropped_orders"] and d["kept_orders"] == cut["kept_orders"]


# ---- (3) the assembler refuses ------------------------------------------------------------------------------------------------------------
def refused(outs, match):
    with pytest.raises(pg.PagesRefused, match=match):
        pg.assemble(outs)


def test_a_missing_page_is_refused(world):
    _, _, outs = world
    pages = real_pages(outs)
    refused(pages[:1] + pages[2:], "missing")
    refused(pages[:-1], "missing")
    refused([], "no pages")


def test_a_truncated_page_is_refused(world):
    _, _, outs = world
    pages = real_pages(outs)
    lines = pages[1].splitlines()
    refused([pages[0], "\n".join(lines[:-1]) + "\n", *pages[2:]], "truncated")                # last row gone
    refused([pages[0], "\n".join(lines)[: len("\n".join(lines)) // 2], *pages[2:]], "truncated|do not match|malformed|not the JSON")  # cut mid-line
    refused([pages[0], lines[0] + "\n", *pages[2:]], "truncated")                             # header only
    refused([pages[0], "\n".join(lines[: len(lines) // 2]) + "\n", *pages[2:]], "truncated")  # the bridge cut the middle


def test_a_doubled_or_altered_or_mixed_page_is_refused(world, monkeypatch, tmp_path, capsys):
    recs, _, outs = world
    pages = real_pages(outs)
    refused([pages[0], pages[0], *pages[1:]], "twice")
    lines = pages[0].splitlines()
    bad = json.loads(lines[1])
    bad[ee.COLS.index("won")] = not bad[ee.COLS.index("won")]
    refused(["\n".join([lines[0], json.dumps(bad, separators=(",", ":")), *lines[2:]]) + "\n", *pages[1:]], "sha256")   # a row changed, same length
    refused([pages[0].replace("\n" + lines[1] + "\n", "\n" + lines[2] + "\n" + lines[2] + "\n", 1), *pages[1:]], "truncated|sha256")
    # a fill lands between two page runs: the plans differ, so the pages are refused, not scored
    later = recs + [{**order(777_777), "fill_ts": "2026-12-14T23:59:00+00:00"}]
    wire(monkeypatch, tmp_path, later)
    fresh = [run(capsys, pg.main, ["--page", str(k)])[1] for k in (1, 2, 3)]
    refused([pages[0], fresh[1], pages[2]], "disagree on")
    refused([pages[0], pages[1], "{}\n"], "no look_3_cut_paged|disagree|malformed")


def test_a_refused_run_or_a_garbled_header_is_refused(world):
    _, _, outs = world
    pages = real_pages(outs)
    refused([json.dumps({"look_3_cut": "REFUSED", "reason": "T_switch conflict"}) + "\n", *pages[1:]], "refused or errored")
    refused([json.dumps({"error": "no demo client"}) + "\n", *pages[1:]], "refused or errored")
    refused(["not json\n", *pages[1:]], "not the JSON header")
    refused(["", *pages[1:]], "empty")
    refused(["[1,2]\n", *pages[1:]], "not a JSON object")


def test_the_assemble_cli_prints_a_refusal_and_no_rows_never_a_partial_score(world, tmp_path, capsys):
    _, unpaged, outs = world
    pages = real_pages(outs)
    files = []
    for k, o in enumerate(pages):
        f = tmp_path / f"p{k + 1}.txt"
        f.write_text(o)
        files.append(str(f))
    code, out = run(capsys, pg.main, ["--assemble", *files])
    assert code == 0 and out == unpaged
    code, out = run(capsys, pg.main, ["--assemble", *files[:-1]])
    assert code == 2 and len(out.splitlines()) == 1 and "REFUSED" in out and "missing" in out
    code, out = run(capsys, pg.main, ["--assemble", *files, str(tmp_path / "nope.txt")])
    assert code == 2 and "REFUSED" in out


def test_a_refusal_in_the_cut_refuses_every_page_and_the_count_read(monkeypatch, tmp_path, capsys):
    log = tmp_path / "orders.jsonl"
    log.write_text(json.dumps({"event": "arm_order", "ok": True, "order_id": "A", "ab_arm": "branch", "T_switch": "2026-12-15T00:00:00Z", "ab_game": "G"}) + "\n")
    monkeypatch.setattr(ar, "SWITCH_REQUEST", tmp_path / "nope.md")
    monkeypatch.setattr(ee, "LOG", log)
    for main, args in ((pg.main, ["--page", "1"]), (cr.main, ())):
        code, out = run(capsys, main, *([args] if args else []))
        assert code == 2 and "REFUSED" in out and len(out.splitlines()) == 1


# ---- small plans ------------------------------------------------------------------------------------------------------------------------
def test_a_small_export_is_one_page_and_look_3_cut_says_use_itself(monkeypatch, tmp_path, capsys):
    wire(monkeypatch, tmp_path, fixture(40))
    _, unpaged = run(capsys, l3.main)
    h = json.loads(unpaged.splitlines()[0])
    assert h["fits_bridge_cap"] is True and h["use"] == "look_3_cut"
    _, p1 = run(capsys, pg.main, ["--page", "1"])
    assert p1.splitlines()[1:] == unpaged.splitlines()[1:] and json.loads(p1.splitlines()[0])[pg.KEY]["pages"] == 1
    assert pg.assemble([p1])[1] == unpaged.splitlines()[1:]


def test_no_forward_rows_is_one_empty_page_and_assembles_to_nothing(monkeypatch, tmp_path, capsys):
    wire(monkeypatch, tmp_path, [])
    _, p1 = run(capsys, pg.main, ["--page", "1"])
    head, rows, _ = pg.assemble([p1])
    assert rows == [] and head["rows"] == 0


def test_a_row_over_the_page_cap_is_refused_not_cut():
    with pytest.raises(ValueError, match="over the"):
        pg.plan_pages(["x" * 600], 500)


# ---- (4) the count read ---------------------------------------------------------------------------------------------------------------
def test_count_read_is_one_line_of_counts_and_bytes_only(world, monkeypatch, tmp_path, capsys):
    _, unpaged, outs = world
    code, out = run(capsys, cr.main)
    assert code == 0 and len(out.strip().splitlines()) == 1
    d = json.loads(out)
    head_u = json.loads(unpaged.splitlines()[0])
    assert d["rows"] == head_u["rows"] and d["row_bytes"] == head_u["row_bytes"] and d["use"] == "look_3_cut_paged"
    assert d["pages"] == len(real_pages(outs)) >= 3 and d["enough_page_tasks"] is True
    assert d["run"] == [f"look_3_cut_paged_p{k}" for k in range(1, d["pages"] + 1)]
    assert d["plan_sha"] == json.loads(outs[0].splitlines()[0])[pg.KEY]["plan_sha"]           # the count read and the pages agree on the plan
    assert d["headroom_bytes"] == l3.CAP - d["row_bytes"] and d["fits_bridge_cap"] is False
    for k in ("won", "fill_price", "fee_per_contract", "markout", "fill_ts", "KXNBASPREAD", "KXNFLSPREAD", "sha"):   # no outcome, price, ticker or hash
        assert k not in out.replace("plan_sha", ""), k
    wire(monkeypatch, tmp_path, fixture(40))
    d2 = json.loads(run(capsys, cr.main)[1])
    assert d2["use"] == "look_3_cut" and d2["run"] == ["look_3_cut"] and d2["fits_bridge_cap"] is True and d2["pages"] == 1


def test_count_read_says_when_the_four_page_tasks_are_not_enough(monkeypatch, tmp_path, capsys):
    wire(monkeypatch, tmp_path, fixture(4_200))
    d = json.loads(run(capsys, cr.main)[1])
    assert d["pages"] > pg.PAGE_TASKS and d["enough_page_tasks"] is False


# ---- (5) tasks --------------------------------------------------------------------------------------------------------------------------
def test_the_five_tasks_are_allowlisted_read_only_and_exempt_from_the_wait_line():
    want = {"look_3_count_read": "scripts/look_3_count_read.py", **{f"look_3_cut_paged_p{k}": f"scripts/look_3_cut_paged.py --page {k}" for k in range(1, 5)}}
    assert pg.PAGE_TASKS == 4
    for t, tail in want.items():
        assert box_tasks.TASKS[t].endswith(tail) and t in box_tasks.MEM_WAIT_EXEMPT           # first output line is the JSON header
        assert not any(w in box_tasks.TASKS[t] for w in (">", "rm ", "systemctl", "git ", "tee", "|"))
    for name in ("look_3_cut_paged.py", "look_3_count_read.py"):
        src = (ROOT / "scripts" / name).read_text()
        assert not any(w in src for w in ("open(", "write_text", ".write(", "os.remove", "subprocess", "unlink"))
    assert "look_3_cut" in box_tasks.TASKS and box_tasks.TASKS["look_3_cut"].endswith("scripts/look_3_cut.py")   # the single export stays


# ---- (6) Look 2 cannot see any of this -------------------------------------------------------------------------------------------------
LOOK_2_CLOSURE = ("scripts/exec_fills_export.py", "scripts/arm_orders_read.py", "scripts/demo_fill_forward_report.py",
                  "scripts/demo_fill_markout_collector.py", "src/prediction_market_bot/c5_execution/placement/fill_join.py",
                  "src/prediction_market_bot/c5_execution/placement/join.py", "src/prediction_market_bot/c5_execution/demo_fill_policy.py",
                  "src/prediction_market_bot/quant/inference.py", "12_EXPLORATORY/edge_location/exec_fills/exec_fills.py",
                  "12_EXPLORATORY/edge_location/exec_fills/look_1_run.py")


def test_nothing_in_look_2s_closure_imports_the_look_3_scripts():
    for rel in LOOK_2_CLOSURE:
        p = ROOT / rel
        if not p.exists():
            continue
        names = set()
        for n in ast.walk(ast.parse(p.read_text())):
            if isinstance(n, ast.Import):
                names |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names |= {n.module or ""} | {a.name for a in n.names}
        assert not [x for x in names if x.startswith("look_3")], rel
