"""W185.1: the resting scorer's installer is gated, reversible, accepts only its own paused key, and installs nothing here."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("rest_inst", ROOT / "scripts" / "resting_forward_install.py")
I = importlib.util.module_from_spec(spec)
spec.loader.exec_module(I)

CONF = (ROOT / "deploy" / "cron.resting_forward").read_text()


def _reg(status, key=None):
    return [{"key": key or I.OWN_KEY, "kind": "cron", "status": status}]


def test_only_its_own_paused_key_is_wanted():
    (k, line), = I.wanted_lines(CONF, _reg("paused"))
    assert k == I.OWN_KEY and "flock -n 9" in line and "--run" in line and "ORDERS" not in line.upper()
    assert I.wanted_lines(CONF, _reg("paused", key="cron|1 * * * *|scripts/other.py")) == []


def test_merge_then_remove_preserves_every_other_line():
    cur = "0 1 * * * echo a\n5 2 * * * echo b\n"
    merged = I.merged_crontab(cur, I.wanted_lines(CONF, _reg("paused")))
    back, changed = I.without_block(merged)
    assert I.BEGIN in merged and changed and back == cur


def test_an_unreadable_budget_writes_nothing():
    wrote = []
    rc = I.install(live_fn=lambda: {"error": "boom"}, read=lambda: "", write=wrote.append, backup=lambda c: "b",
                   conf_text=CONF, reg=_reg("paused"))
    assert rc == 0 and wrote == []


def test_the_registry_holds_the_key_and_the_tasks_are_allowlisted():
    import box_tasks as bt
    import runtime_registry as rr
    assert {"resting_forward_run", "resting_forward_read", "resting_forward_install"} <= set(bt.TASKS)
    e = [c for c in rr.load() if c["key"] == I.OWN_KEY]
    assert len(e) == 1 and e[0]["status"] in ("paused", "live") and e[0]["reviewed"] is True
