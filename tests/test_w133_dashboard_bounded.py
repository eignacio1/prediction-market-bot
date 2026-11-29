"""W133.1 / GG-2014: the dashboard's shadow read keeps only what it shows and streams the settled copies."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("web_dashboard_w133", ROOT / "scripts" / "web_dashboard.py")
wd = importlib.util.module_from_spec(spec)
sys.modules["web_dashboard_w133"] = wd
spec.loader.exec_module(wd)


def test_tape_row_keeps_displayed_fields_and_router_arm():
    r = {"ts_utc": "2026-11-29T01:00:00Z", "sport": "NBA", "market_type": "x", "band": "T3", "market_ticker": "T",
         "p_yes": 0.4, "mid": 0.5, "e_net_yes_k007": 0.01, "e_net_no_k007": -0.01, "event_ticker": "E", "run_id": "r",
         "big": list(range(1000)), "router": {"arm": "fade", "leaf_id": "L1", "filters_fired": ["a"], "huge": [0] * 1000}}
    t = wd._tape_row(r)
    assert "big" not in t and "huge" not in t["router"]
    assert wd._router_arm(t) == "FADE" and t["router"]["leaf_id"] == "L1" and t["router"]["filters_fired"] == ["a"]
    assert wd._router_arm(wd._tape_row({"ts_utc": "x"})) is None


def test_settled_cell_keys_match_old_semantics(tmp_path):
    rows = [{"sport": "NHL", "market_type": "m", "band": "T3", "outcome": 1},
            {"sport": "NHL", "market_type": "m", "band": "T3"},
            {"sport": "NHL", "market_type": "m", "band": "T3", "outcome": 0}]
    p = tmp_path / "s.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\nbad\n")
    old = [f"{r['sport']}|{r['market_type']}|{r['band']}" for r in wd._load_jsonl(p, tail=100000)
           if wd._settled_y(r) is not None]
    assert wd._settled_cell_keys(p, 100000) == old and len(old) == 2
    assert len(wd._settled_cell_keys(p, 2)) == 1   # tail bound still applies (last 2 good lines: 1 settled)
