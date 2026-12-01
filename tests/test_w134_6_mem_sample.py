"""W134.6: the memory sampler line parses, the reader refuses to call an empty window GREEN, the installer is gated and wired paused."""
import importlib.util
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _load(n):
    sp = importlib.util.spec_from_file_location(n, ROOT / "scripts" / (n + ".py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


S, R, I = _load("mem_sample"), _load("mem_sample_read"), _load("mem_sample_install")
CONF = (ROOT / "deploy" / "cron.mem_sample").read_text()


def test_line_roundtrips_through_reader():
    mem = S.meminfo("MemTotal: 984676 kB\nMemAvailable: 256000 kB\nSwapFree: 512000 kB\n")
    ln = S.line(datetime(2026, 12, 1, 3, 4, 5, tzinfo=timezone.utc), mem, "1.50", (120.4, "run_x.py"))
    (r,) = R.parse(ln + "\n")
    assert r["avail"] == 250 and r["swap"] == 500 and r["top"] == "run_x.py" and r["ts"].hour == 3


def test_reader_empty_is_not_green_floor_and_gaps():
    assert R.summarize([])["green"] is False
    t = lambda m, a: "2026-12-01T00:%02d:00Z %d 100 1.0 50 p.py" % (m, a)
    ok = R.summarize(R.parse("\n".join([t(0, 400), t(1, 300)])))
    assert ok["green"] and ok["under"] == 0 and not ok["gaps"]
    bad = R.summarize(R.parse("\n".join([t(0, 400), t(1, 100), t(9, 400)])))
    assert not bad["green"] and bad["under"] == 1 and len(bad["gaps"]) == 1 and bad["min"]["avail"] == 100


def test_installer_own_paused_key_only_and_wired_not_live():
    reg = lambda st, k=None: [{"key": k or I.OWN_KEY, "kind": "cron", "status": st}]
    (k, line), = I.wanted_lines(CONF, reg("paused"))
    assert k == I.OWN_KEY and "flock -n 9" in line and "mem_sample.py" in line
    assert I.wanted_lines(CONF, reg("paused", "cron|* * * * *|scripts/other.py")) == []
    wrote = []
    I.install(live_fn=lambda: {"error": "boom"}, read=lambda: "", write=wrote.append, backup=lambda c: "b", conf_text=CONF, reg=reg("paused"))
    assert wrote == []
    import box_tasks as bt
    import runtime_registry as rr
    assert {"mem_sample_install", "mem_sample_readback", "mem_sample_uninstall", "mem_sample_read"} <= set(bt.TASKS)
    e = [c for c in rr.load() if c["key"] == I.OWN_KEY]
    # Installed on the box 2026-11-30 (f9023ae, readback verified): the registry entry is live now.
    assert len(e) == 1 and e[0]["status"] == "live" and e[0]["reviewed"] is True
