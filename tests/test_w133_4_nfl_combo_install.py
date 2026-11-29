"""W133.4: the NFL combo shadow installer is gated, reversible, accepts only its own paused key, and installs nothing here."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("nfl_combo_inst", ROOT / "scripts" / "nfl_combo_shadow_install.py")
I = importlib.util.module_from_spec(spec)
spec.loader.exec_module(I)
CONF = (ROOT / "deploy" / "cron.nfl_combo_shadow").read_text()


def _reg(status, key=None):
    return [{"key": key or I.OWN_KEY, "kind": "cron", "status": status}]


def test_own_paused_key_wanted_other_not_and_line_is_evaluate_only():
    (k, line), = I.wanted_lines(CONF, _reg("paused"))
    assert k == I.OWN_KEY and "flock -n 9" in line and "PM_NFL_COMBO_SHADOW=on" in line and "BOT_ENV=paper" in line
    assert "kelly" not in line.lower() and "ORDER" not in line.upper()
    assert I.wanted_lines(CONF, _reg("paused", key="cron|1 * * * *|scripts/other.py")) == []
    assert I.wanted_lines(CONF, _reg("planned")) == []


def test_merge_remove_preserves_other_lines_and_red_budget_writes_nothing():
    cur = "0 1 * * * echo a\n"
    merged = I.merged_crontab(cur, I.wanted_lines(CONF, _reg("paused")))
    back, changed = I.without_block(merged)
    assert changed and back == cur and I.BEGIN in merged
    wrote = []
    I.install(live_fn=lambda: {"error": "boom"}, read=lambda: "", write=wrote.append, backup=lambda c: "b", conf_text=CONF, reg=_reg("paused"))
    assert wrote == []


def test_green_install_is_idempotent_and_registry_task_are_wired_but_not_live():
    state = {"c": "0 1 * * * echo a\n"}
    green = lambda: {"budget": "GREEN", "head": "x", "as_of": "t", "red": []}
    w = lambda t: state.update(c=t)
    I.install(live_fn=green, read=lambda: state["c"], write=w, backup=lambda c: "b", conf_text=CONF, reg=_reg("paused"))
    n = state["c"].count("nfl_combo_shadow.py")
    I.install(live_fn=green, read=lambda: state["c"], write=w, backup=lambda c: "b", conf_text=CONF, reg=_reg("paused"))
    assert n == 1 and state["c"].count("nfl_combo_shadow.py") == 1
    import box_tasks as bt
    import runtime_registry as rr
    assert {"nfl_combo_shadow_install", "nfl_combo_shadow_readback", "nfl_combo_shadow_uninstall"} <= set(bt.TASKS)
    e = [c for c in rr.load() if c["key"] == I.OWN_KEY]
    assert len(e) == 1 and e[0]["status"] == "paused" and e[0]["reviewed"] is True
