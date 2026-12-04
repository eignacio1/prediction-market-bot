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


def test_hourly_min_names_its_top_process_and_cli_prints_it(tmp_path, capsys, monkeypatch):
    """W138.4 (GG-2030): each UTC hour reports the sample at its minimum with that sample's top process."""
    t = lambda h, m, a, top, mb: "2026-12-02T%02d:%02d:00Z %d 100 1.0 %d %s" % (h, m, a, mb, top)
    text = "\n".join([t(17, 0, 400, "a.py", 80), t(17, 1, 30, "demo_fill_forward_report.py", 560), t(17, 2, 300, "b.py", 90),
                      t(18, 0, 120, "other.py", 200), t(18, 1, 500, "c.py", 10)])
    s = R.summarize(R.parse(text))
    assert s["hour_rows"]["12-02 17"]["top"] == "demo_fill_forward_report.py" and s["hour_rows"]["12-02 18"]["top"] == "other.py"
    log = tmp_path / "mem_sample.log"
    log.write_text(text + "\n")
    monkeypatch.setattr(R, "LOG", log)
    assert R.main(["--since", "2026-12-02 17:30"]) == 0
    out = capsys.readouterr().out
    assert "12-02 18: 120 MB at 18:00  other.py 200 MB  <floor" in out and "demo_fill_forward_report.py" not in out
    assert R.main([]) == 0
    out = capsys.readouterr().out
    assert "12-02 17: 30 MB at 17:01  demo_fill_forward_report.py 560 MB" in out and "MIN MemAvailable 30 MB" in out


def test_w139_3_process_name_names_dash_m_modules_and_keeps_script_names():
    n = S.process_name
    py = "/opt/prediction-market-bot/venv/bin/python"
    assert n([py, "-m", "prediction_market_bot.nba_engine.live_v3", "--raw", "x"]) == "prediction_market_bot.nba_engine.live_v3"
    assert n([py, "-W", "ignore", "-m", "pkg.mod"]) == "pkg.mod" and n([py, "-mpkg.mod"]) == "pkg.mod"
    assert n([py, "-m", "pkg.mod", "--out", "r.py"]) == "pkg.mod"  # a later .py belongs to the module's own arguments
    # unchanged cases: script arguments, non-python commands, empty cmdline
    assert n([py, "scripts/run_x.py", "--a"]) == "run_x.py" and n([py, "-u", "/a/b/run_y.py"]) == "run_y.py"
    assert n(["/usr/sbin/sshd", "-D"]) == "sshd" and n([py]) == "python" and n([], "kworker") == "kworker"
    assert n([py, "-c", "import x"]) == "python_-c"
    assert " " not in n([py, "-m", "a b"]) and len(n([py, "-m", "m" * 80])) == 40


def test_w139_3_top_process_reads_fake_proc(tmp_path):
    for pid, rss, cmd in ((101, 90, ["/v/python", "scripts/small.py"]), (102, 300, ["/v/python", "-m", "pkg.big"])):
        d = tmp_path / str(pid)
        d.mkdir()
        (d / "status").write_text("Name:\tpython\nVmRSS:\t%d kB\n" % (rss * 1024))
        (d / "cmdline").write_bytes("\0".join(cmd).encode() + b"\0")
        (d / "comm").write_text("python\n")
    (tmp_path / "self").mkdir()
    assert S.top_process(tmp_path) == (300.0, "pkg.big")
    assert S.top_processes(tmp_path) == [(300.0, "pkg.big"), (90.0, "small.py")] and S.top_processes(tmp_path, 1) == [(300.0, "pkg.big")]


def test_w139_3_second_process_is_optional_and_old_lines_still_parse():
    now = datetime(2026, 12, 4, 1, 2, 3, tzinfo=timezone.utc)
    mem = {"MemAvailable": 100.0, "SwapFree": 200.0}
    new = S.line(now, mem, "1.0", (300.0, "pkg.big"), (90.0, "small.py"))
    old = S.line(now, mem, "1.0", (300.0, "pkg.big"))
    assert old.split() == new.split()[:6] and len(new.split()) == 8 and len(old.split()) == 6
    rn, ro = R.parse(new + "\n")[0], R.parse(old + "\n")[0]
    assert (rn["top"], rn["top_mb"], rn["top2"], rn["top2_mb"]) == ("pkg.big", 300.0, "small.py", 90.0) and ro["top2"] is None and ro["avail"] == 100
    out = R.summarize(R.parse(new + "\n" + old + "\n"))
    assert out["n"] == 2 and out["min"]["top"] == "pkg.big"
