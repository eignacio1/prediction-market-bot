"""W139.4 (B-153): the botanical tree on /visual. tree_data() on fixtures, the page build, Safari-safe JS."""
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import visual_tree_data as vtd  # noqa: E402

NOW = dt.datetime(2026, 12, 4, 1, 0, tzinfo=dt.timezone.utc)
REG = {("NBA_SPREAD", "T1"): ("shadow", "n", "EXP-1"), ("NBA_SPREAD", "T2"): ("shadow", "", ""),
       ("NBA_PLAYER_POINTS", "T1"): ("shadow", "", ""), ("NHL_PUCK_LINE", "T1"): ("active", "", ""),
       ("MLB_RUN_LINE", "T1"): ("not_implemented", "", ""), ("CROSS_CATEGORY_COMBO", "T1"): ("not_implemented", "", "")}


def _silent(tmp, lines):
    d = tmp / "results"
    d.mkdir(exist_ok=True)
    (d / "20261204T000000Z_silent_arms_read.md").write_text(
        "# Box task\n\n- ran: 2026-12-04T00:00:00Z on box\n\n```\n" + "\n".join(lines) + "\n```\n")
    return d


def _tree(tmp, lines, cells_state=None, gap="OPEN"):
    d = _silent(tmp, lines)
    (tmp / "03_DECISIONS").mkdir(exist_ok=True)
    (tmp / "03_DECISIONS" / "GOVERNANCE_GAP_LOG.md").write_text(
        "### GG-2033 — ESPN returns 403; shadows silent since 2026-12-02 ~03:41Z\n**Status:** " + gap + " · **Severity:** HIGH\n")
    return vtd.tree_data(tmp, results_dir=d, now=NOW, registry=REG, cells_state=cells_state or {}, hyp=[], live={})


def test_every_registered_cell_once(tmp_path):
    t = _tree(tmp_path, ["[OK     ] NBA engine v1 (EXP-044): rows written"])
    assert sorted(t["cells"]) == sorted(a + "|" + b for a, b in REG)
    in_branches = [c for l in t["limbs"] for b in l["branches"] for c in b["cells"]]
    assert sorted(in_branches) == sorted(t["cells"]) and len(set(in_branches)) == len(in_branches)


def test_real_registry_every_cell_exactly_once():
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY
    t = vtd.tree_data(ROOT, results_dir=ROOT / "04_EXECUTION" / "BOX_TASKS" / "results", now=NOW, cells_state={}, hyp=[], live={})
    in_branches = [c for l in t["limbs"] for b in l["branches"] for c in b["cells"]]
    assert len(in_branches) == len(MARKET_TYPE_REGISTRY) == len(set(in_branches)) == len(t["cells"])


def test_green_only_on_fruit(tmp_path):
    t = _tree(tmp_path, [], cells_state={"NBA_SPREAD|T2": "wins"})
    assert [c for c, v in t["cells"].items() if v["fruit"]] == ["NBA_SPREAD|T2"]
    assert t["totals"]["fruit"] == 1
    js = (ROOT / "04_EXECUTION" / "visual_dashboard" / "tree.js").read_text()
    for line in js.splitlines():
        if "--good" in line:
            assert "fruit" in line.lower(), line[:120]
    css = (ROOT / "04_EXECUTION" / "visual_dashboard" / "head.html").read_text()
    tree_css = css[css.index("THE TREE (W139.4)"):]
    for line in tree_css.splitlines():
        for green in ("--good", "--s3", "--up"):
            if green in line:
                assert "fruit" in line, line[:120]
    assert "--s3" not in js and "--up)" not in js


def test_fully_silent_arm_is_silent_and_partial_is_degraded(tmp_path):
    all_silent = _tree(tmp_path, ["[SILENT ] NBA player props EXP-047-C2 is SILENT: 9 game(s) started in the last 12h but no rows for 13.2h"])
    c = all_silent["cells"]["NBA_PLAYER_POINTS|T1"]
    assert c["state"] == "silent" and c["arms_feeding"][0]["state"] == "SILENT"
    assert any(p["kind"] == "silent_arm" for p in all_silent["problems"])
    mixed = _tree(tmp_path, ["[SILENT ] NBA player props EXP-047-C2 is SILENT: no rows", "[OK     ] NBA player props EXP-047: rows written"])
    assert mixed["cells"]["NBA_PLAYER_POINTS|T1"]["state"] == "degraded"
    assert mixed["cells"]["NBA_SPREAD|T1"]["state"] == "ok"


def test_buds_have_no_arm_state_and_bud_limb_has_no_sap(tmp_path):
    t = _tree(tmp_path, ["[SILENT ] NBA combo pot-of-gold shadow is SILENT: no rows"])
    assert t["cells"]["MLB_RUN_LINE|T1"]["display"] == "bud" and t["cells"]["MLB_RUN_LINE|T1"]["state"] == "ok"
    assert next(l for l in t["limbs"] if l["sport"] == "MULTI")["sap"] == "bud"


def test_cut_root_when_gap_open_and_restored_when_not(tmp_path):
    t = _tree(tmp_path, [])
    espn = next(r for r in t["roots"] if r["key"] == "espn")
    assert espn["status"] == "cut" and "GG-2033" in espn["note"]
    assert any(p["kind"] == "cut_root" for p in t["problems"])
    assert next(r for r in _tree(tmp_path, [], gap="RESOLVED")["roots"] if r["key"] == "espn")["status"] == "feeding"
    muse = next(r for r in t["roots"] if r["key"] == "muse")
    assert muse["status"] == "dormant" and "2026-12-07" in muse["note"]


def test_missing_sources_say_so(tmp_path):
    t = vtd.tree_data(tmp_path, results_dir=tmp_path / "none", now=NOW, registry=REG, cells_state={}, hyp=[], live={})
    assert not t["sources"]["d6"]["ok"] and any(p["kind"] == "missing_source" for p in t["problems"])
    assert all(c["d6"]["passed"] is None for c in t["cells"].values())


def test_net_shown_only_when_judged(tmp_path):
    d = tmp_path / "results"
    d.mkdir()
    cap = {"as_of_utc": "2026-12-03T01:00:00Z", "fills": {"cells": {
        "NBA|NBA_SPREAD|T1|FADE": {"judged": False, "net": 0.4, "lo": 0.1, "hi": 0.7, "n_fills": 5, "n_games": 3, "judged_n_required_games": 150},
        "NBA|NBA_SPREAD|T2|FADE": {"judged": True, "net": 0.05, "lo": 0.01, "hi": 0.09, "n_fills": 500, "n_games": 150, "judged_n_required_games": 150}}}}
    (d / "20261203T010000Z_capacity_read.md").write_text("- ran: 2026-12-03T01:00:00Z\n\n```\n" + json.dumps(cap) + "\n```\n")
    t = vtd.tree_data(tmp_path, results_dir=d, now=NOW, registry=REG, cells_state={}, hyp=[], live={})
    assert "net" not in t["cells"]["NBA_SPREAD|T1"]["fills"][0]
    assert t["cells"]["NBA_SPREAD|T2"]["fills"][0]["net"] == 0.05


def test_page_builds_with_tree():
    import build_visual_dashboard_html as b
    html, _ = b.render()
    assert 'id="trSvg"' in html and "__TREE__" not in html and "The tree" in html
    m = re.search(r"var TREE = (\{.*?\});\n", html, re.S)
    assert m, "TREE payload not found in the page"
    assert json.loads(m.group(1).replace("<\\/", "</"))["totals"]["cells"] > 0


def test_tree_js_is_safari_safe():
    js = (ROOT / "04_EXECUTION" / "visual_dashboard" / "tree.js").read_text()
    code = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    for bad in (r"\?\.", r"\?\?", r"\.at\(", r"replaceAll", r"\(\?<[=!]", r"structuredClone", r"\bclass\s+\w+\s*\{", r"\bawait\b", r"\bimport\b"):
        # strip string literals/regex-ish noise crudely: only flag when outside quotes on the line
        for line in code.splitlines():
            stripped = re.sub(r"'[^']*'|\"[^\"]*\"", "''", line)
            assert not re.search(bad, stripped), (bad, line[:100])
    jsc = pathlib.Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc")
    if jsc.exists():
        tmp = pathlib.Path(__import__("tempfile").mkdtemp()) / "t.js"
        tmp.write_text("function __chk(){" + js.replace("__TREE__", "null") + "}")
        r = subprocess.run([str(jsc), "-e", 'load("%s"); print("ok")' % tmp], capture_output=True, text=True)
        shutil.rmtree(tmp.parent)
        assert "ok" in r.stdout, r.stdout + r.stderr
