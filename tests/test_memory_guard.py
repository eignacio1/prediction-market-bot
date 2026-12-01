"""W134.2 (GG-2014): the memory alarm. Thresholds are derived in memory_guard.py; these pin their behaviour."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prediction_market_bot import memory_guard as mg  # noqa: E402

OOM = ("2026-11-29T05:01:11+0000 box kernel: Out of memory: Killed process 777 (python3) total-vm:1kB, anon-rss:246272kB, file-rss:0kB\n"
       "2026-11-29T06:01:11+0000 box kernel: Out of memory: Killed process 778 (python3) total-vm:1kB, anon-rss:102400kB, file-rss:0kB\n")


def _snap(avail=600.0, kills=0, top=None, killed=None):
    return {"mem_available_mb": avail, "oom_kills_24h": kills, "killed": killed, "top3": top or []}


def test_floor_is_250_and_exactly_at_it_is_ok():
    assert mg.FLOOR_MB == 250.0
    assert mg.verdict(_snap(250.0))[0] == "OK"
    assert mg.verdict(_snap(249.9))[0] == "FAIL"


def test_derivation_cites_its_stems():
    doc = mg.__doc__
    for stem in ("20261129T0217Z_box_memory_read", "20261129T0524Z_box_memory_read", "20261126T0452Z_box_memory_read"):
        assert stem in doc


def test_any_oom_kill_fails_and_names_the_killed_process():
    kills = mg.parse_oom(OOM)
    assert [k["pid"] for k in kills] == [777, 778] and kills[0]["anon_rss_mb"] == 240.5
    snap = _snap(600.0, len(kills), killed=max(kills, key=lambda k: k["anon_rss_mb"]))
    s, text = mg.verdict(snap)
    assert s == "FAIL" and "2 OOM kill(s)" in text and "largest killed: python3 24" in text and "at 2026-11-29T05:01:11" in text


def test_fail_text_names_top_three_by_rss():
    top = [{"what": "scripts/a.py", "rss_mb": 211.0, "pid": 1}, {"what": "scripts/b.py", "rss_mb": 150.0, "pid": 2},
           {"what": "scripts/c.py", "rss_mb": 130.0, "pid": 3}]
    text = mg.verdict(_snap(100.0, top=top))[1]
    assert "scripts/a.py 211 MB (pid 1); scripts/b.py 150 MB (pid 2); scripts/c.py 130 MB (pid 3)" in text


def test_unreadable_is_unknown_never_ok():
    assert mg.verdict({"mem_available_mb": None, "oom_kills_24h": 0})[0] == "UNKNOWN"
    assert mg.verdict(_snap(600.0, kills=None))[0] == "UNKNOWN"
    assert mg.budget_reason(_snap(600.0, kills=None)) is None


def test_budget_reason_only_on_fail():
    assert mg.budget_reason(_snap(600.0)) is None
    assert mg.budget_reason(_snap(100.0)).startswith("MEMORY MemAvailable 100 MB")


def test_parse_meminfo():
    assert mg.parse_meminfo("MemTotal: 984676 kB\nMemAvailable: 512000 kB\nBuffers: 1 kB\n") == {"MemTotal": 961.6, "MemAvailable": 500.0}


def test_top_processes_reads_proc_layout_and_skips_kernel_threads(tmp_path):
    for pid, name, rss, cmd in ((10, "python3", 211000, b"python3\0scripts/run_x.py\0--a"), (11, "web", 135000, b"python3\0-m\0prediction_market_bot.web"),
                                (12, "kthreadd", None, b"")):
        d = tmp_path / str(pid)
        d.mkdir()
        (d / "status").write_text("Name:\t%s\n" % name + ("VmRSS:\t%d kB\n" % rss if rss else ""))
        (d / "cmdline").write_bytes(cmd)
    (tmp_path / "self").mkdir()
    top = mg.top_processes(3, str(tmp_path))
    assert [t["pid"] for t in top] == [10, 11] and top[0]["what"] == "scripts/run_x.py" and top[0]["rss_mb"] == 206.1


def test_seven_day_low_reads_samples_tail(tmp_path):
    f = tmp_path / mg.SAMPLES_REL
    f.parent.mkdir(parents=True)
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    rows = [{"ts": (now - timedelta(days=d)).strftime("%Y-%m-%dT%H:%M:%SZ"), "mem_available_mb": v} for d, v in ((10, 5.0), (3, 80.0), (1, 300.0))]
    f.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    assert mg.min_available_7d(str(tmp_path), 400.0) == 80.0           # the 10-day-old 5 MB is outside the window
    assert mg.min_available_7d(None, 400.0) == 400.0


def test_main_record_and_json(tmp_path, monkeypatch, capsys):
    mi, lg = tmp_path / "mi", tmp_path / "lg"
    mi.write_text("MemTotal: 984676 kB\nMemAvailable: 102400 kB\n")
    lg.write_text("")
    monkeypatch.setenv("PMBOT_MEMINFO_FILE", str(mi))
    monkeypatch.setenv("PMBOT_OOM_LOG_FILE", str(lg))
    monkeypatch.setenv("PMBOT_PROC_DIR", str(tmp_path / "noproc"))
    mg.main([str(tmp_path), "--record", "--json"])
    d = json.loads(capsys.readouterr().out)
    assert d["status"] == "FAIL" and d["floor_mb"] == 250.0 and d["mem_available_mb"] == 100.0
    mg.main([str(tmp_path), "--record"])
    assert len((tmp_path / mg.SAMPLES_REL).read_text().splitlines()) == 1   # --json alone does not record; the second call does
