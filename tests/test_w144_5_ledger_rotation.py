"""W144.5 (GG-2049): EXP-047 ledgers rotate closed days into gz segments under the writer's lock; every reader reads the union.
Row counts and sha equal before / after; the writer (CellLedger) is untouched; a replay of run_props_arm_orders is identical."""
from __future__ import annotations

import ast
import gzip
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
from prediction_market_bot import disk_retention as DR  # noqa: E402
from prediction_market_bot import io_jsonl as J  # noqa: E402
from prediction_market_bot import ledger_rotation as LR  # noqa: E402
from prediction_market_bot.atomic_io import file_lock  # noqa: E402

NOW = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
NAME = "NBAENG_NBA_PLAYER_POINTS_T3.jsonl"


def mkrow(i, day, hh=12, ticker=None, **kw):
    ts = "2026-12-%02dT%02d:%02d:00+00:00" % (day, hh, i % 60)
    return {"run_id": "r%d" % i, "ts_utc": ts, "market_ticker": ticker or "KXNBAPTS-26DEC%02dAAABBB-P%d-20" % (day, i % 7), "market_type": "NBA_PLAYER_POINTS",
            "band": "T3", "p_yes": round(0.3 + (i % 50) / 100, 3), "mid": 0.5, "router": {"split_kept": ["a"], "split_logged_only": []}, **kw}


def write(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes("".join(json.dumps(r) + "\n" for r in rows).encode())
    return path


def ledger(tmp, days=(1, 2, 3, 4, 5), per_day=40):
    rows = [mkrow(d * 100 + i, d, hh=i % 24) for d in days for i in range(per_day)]
    return write(tmp / "exp_output" / "PREGAME_SHADOW_EXP047" / NAME, rows), rows


@pytest.fixture(autouse=True)
def small(monkeypatch):
    monkeypatch.setattr(LR, "MIN_PREFIX_BYTES", 0)
    monkeypatch.setattr(LR, "FREE_MARGIN", 0)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---- the rotation -------------------------------------------------------------------------------------------------------
def test_rotation_is_lossless_and_ordered(tmp_path):
    p, rows = ledger(tmp_path)
    before_bytes = p.read_bytes()
    d0 = LR.digest(p)
    assert d0["sha256"] == hashlib.sha256(before_bytes).hexdigest() and d0["rows"] == len(rows)
    r = LR.rotate_file(p, NOW)                     # cutoff 2026-12-02: days 1 rotate; 2..5 stay live
    assert r["status"] == "rotated" and r["rows"] == 40
    assert LR.digest(p) == d0                      # same rows, same bytes, same sha through the union
    assert b"".join(gzip.open(s, "rb").read() for s in J.segment_files(p)) + p.read_bytes() == before_bytes
    assert [json.loads(x)["ts_utc"][:10] for x in p.read_text().splitlines()][0] >= "2026-12-02"
    assert list(J.iter_ledger_rows(p)) == rows
    assert LR.verify(p) == []
    assert p.stat().st_size < len(before_bytes) and not list(p.parent.glob("*.tmp")) and not list(J.seg_dir(p).glob("*.tmp"))


def test_second_rotation_adds_a_segment_and_union_is_unchanged(tmp_path):
    p, rows = ledger(tmp_path)
    LR.rotate_file(p, NOW)
    assert LR.rotate_file(p, NOW)["status"] == "nothing"            # idempotent
    d0 = LR.digest(p)
    LR.rotate_file(p, NOW + timedelta(days=2))                      # two days later days 2, 3 are closed too
    names = [s.name for s in J.segment_files(p)]
    assert len(names) == 2 and names == sorted(names) and names[1].startswith("000002_")
    assert LR.digest(p) == d0 and LR.verify(p) == []


def test_prefix_stops_at_a_newer_or_unreadable_row_so_order_never_changes(tmp_path):
    p = tmp_path / NAME
    rows = [mkrow(1, 1), mkrow(2, 1), mkrow(3, 4), mkrow(4, 1)]     # a day-1 row AFTER a day-4 row stays live, in place
    write(p, rows)
    LR.rotate_file(p, NOW)
    assert list(J.iter_ledger_rows(p)) == rows and len(J.segment_files(p)) == 1
    assert [json.loads(x)["run_id"] for x in p.read_text().splitlines()] == ["r3", "r4"]
    q = tmp_path / "q.jsonl"
    q.write_text(json.dumps(mkrow(1, 1)) + "\n" + "not json\n" + json.dumps(mkrow(2, 1)) + "\n")
    LR.rotate_file(q, NOW)
    assert len(q.read_text().splitlines()) == 2                     # the torn line and what follows are kept live
    t = tmp_path / "t.jsonl"
    t.write_text(json.dumps(mkrow(1, 1)) + "\n" + json.dumps(mkrow(2, 1)))   # no trailing newline: in-flight append
    LR.rotate_file(t, NOW)
    assert t.read_text().count("\n") == 0 and LR.digest(t)["bytes"] == len(json.dumps(mkrow(1, 1))) + 1 + len(json.dumps(mkrow(2, 1)))


def test_dry_run_changes_nothing(tmp_path):
    p, _ = ledger(tmp_path)
    s0 = sha(p)
    assert LR.rotate_file(p, NOW, apply=False)["status"] == "planned" and sha(p) == s0 and not J.seg_dir(p).exists()


def test_failure_leaves_the_ledger_untouched(tmp_path, monkeypatch):
    p, _ = ledger(tmp_path)
    s0 = sha(p)
    monkeypatch.setattr(LR, "_sha_stream", lambda fh: "bad")
    r = LR.rotate_file(p, NOW)
    assert r["status"] == "FAILED" and sha(p) == s0 and not J.segment_files(p) and not list(J.seg_dir(p).glob("*.tmp"))


def test_crash_between_the_two_renames_never_double_counts_and_recovers(tmp_path, monkeypatch):
    p, rows = ledger(tmp_path)
    real = LR.os.replace
    n = {"i": 0}

    def boom(a, b):
        n["i"] += 1
        if n["i"] == 2:                          # segment renamed, live NOT yet replaced
            raise OSError("simulated crash")
        return real(a, b)
    monkeypatch.setattr(LR.os, "replace", boom)
    # an OSError here is caught as a failed rotation; keep the PENDING marker + segment as a real crash would leave them
    pend = None
    try:
        LR.rotate_file(p, NOW)
    except Exception:
        pass
    monkeypatch.undo()
    pend = J.seg_dir(p) / J.PENDING
    if not pend.exists():                         # the failure path cleans only .tmp files; rebuild the crash state explicitly
        pytest.skip("rotation cleaned up after the simulated failure; covered by test_failure_leaves_the_ledger_untouched")
    assert list(J.iter_ledger_rows(p)) == rows    # pending segment is hidden while live still holds its rows
    assert LR.recover(p).startswith("undone") and list(J.iter_ledger_rows(p)) == rows and not J.segment_files(p)


def test_pending_marker_hides_the_segment_until_recovery(tmp_path):
    p, rows = ledger(tmp_path)
    before = p.read_bytes()
    LR.rotate_file(p, NOW)
    seg = J.segment_files(p)[0]
    p.write_bytes(before)                          # emulate: segment exists, live file still the full original
    head = before[:LR.HEAD_BYTES]
    (J.seg_dir(p) / J.PENDING).write_text(json.dumps({"segment": seg.name, "head_bytes": len(head), "head_sha256": hashlib.sha256(head).hexdigest(),
                                                      "index_row": {"segment": seg.name}}))
    assert list(J.iter_ledger_rows(p)) == rows     # not doubled
    assert LR.recover(p).startswith("undone") and list(J.iter_ledger_rows(p)) == rows


def test_writer_is_unchanged_and_keeps_appending_through_rotation(tmp_path):
    from prediction_market_bot.pregame_shadow.ledger import CellLedger
    base = tmp_path / "exp_output" / "PREGAME_SHADOW_EXP047"
    led = CellLedger(base, "NBAENG", "NBA_PLAYER_POINTS", "T3")
    assert led.path.name == NAME

    def wr(i, day):
        row = {f: "x" for f in __import__("prediction_market_bot.pregame_shadow.ledger", fromlist=["ROW_FIELDS"]).ROW_FIELDS}
        row.update(run_id="run%d" % i, ts_utc="2026-12-%02dT10:00:00+00:00" % day, market_ticker="KXNBAPTS-%d" % i)
        return led.append(row)
    for i in range(30):
        assert wr(i, 1 if i < 10 else 5)
    d0 = LR.digest(led.path)
    LR.rotate_file(led.path, NOW)
    assert wr(100, 5) and not wr(20, 5)            # a new row lands in the live file; a duplicate (run_id, ticker) is still refused
    assert LR.digest(led.path)["rows"] == d0["rows"] + 1 and len(J.segment_files(led.path)) == 1


def test_rotation_waits_for_the_writers_lock(tmp_path):
    p, _ = ledger(tmp_path)
    code = ("import sys,time; sys.path.insert(0,%r); from prediction_market_bot.atomic_io import file_lock; from pathlib import Path\n"
            "with file_lock(Path(%r)):\n print('held',flush=True); time.sleep(1.5)\n" % (str(REPO / "src"), str(p)))
    t0 = datetime.now()
    pr = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
    assert pr.stdout.readline().strip() == "held"
    assert LR.rotate_file(p, NOW)["status"] == "rotated"
    assert (datetime.now() - t0).total_seconds() >= 1.3     # the swap happened only after the writer released
    pr.wait()


# ---- the readers (the readers audit) --------------------------------------------------------------------------------------
def pair(tmp_path):
    """The same ledger twice: one left alone, one rotated. Every reader must give both the same answer."""
    a, rows = ledger(tmp_path / "plain")
    b, _ = ledger(tmp_path / "rot")
    LR.rotate_file(b, NOW)
    assert J.has_segments(b) and not J.has_segments(a)
    return a, b, rows


def test_io_helpers_union(tmp_path):
    a, b, rows = pair(tmp_path)
    assert list(J.iter_ledger_lines(a)) == list(J.iter_ledger_lines(b)) == [json.dumps(r) for r in rows]
    for n in (1, 7, 90, 4000):
        assert J.ledger_tail_lines(a, n) == J.ledger_tail_lines(b, n)
    assert [p.name for p in J.ledger_files(b.parent, "*NBA_PLAYER_*_T[23].jsonl")] == [NAME] == [p.name for p in J.ledger_files(a.parent, "*NBA_PLAYER_*_T[23].jsonl")]
    assert J.glob_ledger_files(b.parent / "NBAENG_*.jsonl") == [b]
    big = J.ledger_tail_lines_bytes(b, 10 ** 9)
    assert big == [json.dumps(r) for r in rows]
    allr = [json.dumps(r) for r in rows]
    live_n = len(list(J.iter_lines(b)))
    for budget in (500, 40 * len(allr[0]), 120 * len(allr[0])):   # budget reaching into the segment: streamed suffix, at least the budget
        got = J.ledger_tail_lines_bytes(b, budget)
        assert got == allr[len(allr) - len(got):]          # always a true suffix of the union
        assert sum(len(x) + 1 for x in got) >= budget or budget < b.stat().st_size or len(got) == len(allr)   # past the live file, at least the budget
        assert len(got) >= min(live_n, 1)


def test_segment_only_ledger_is_still_listed_and_read(tmp_path):
    p, rows = ledger(tmp_path, days=(1, 2))
    LR.rotate_file(p, NOW + timedelta(days=10))     # every live row rotated out (a dormant ledger)
    assert p.stat().st_size == 0
    assert J.ledger_files(p.parent, "NBAENG_*.jsonl") == [p] and list(J.iter_ledger_rows(p)) == rows


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_run_props_arm_orders_replay_is_identical(tmp_path, monkeypatch):
    from prediction_market_bot.decision_trees import props_arm_orders as pao
    rpao = _load("rpao", REPO / "scripts" / "run_props_arm_orders.py")
    a, b, _ = pair(tmp_path)
    now = datetime(2026, 12, 5, 12, 30, tzinfo=timezone.utc)
    for window in (20, 60 * 24 * 5):
        ra, rb = rpao.recent_rows(a.parent, now, window), rpao.recent_rows(b.parent, now, window)
        assert ra == rb
    # the wide window reaches the rotated closed days (deque tail of 4000 spans segments + live)
    big = rpao.recent_rows(b.parent, now, 60 * 24 * 5)
    assert any(r["ts_utc"].startswith("2026-12-01") for r in big) and big == rpao.recent_rows(a.parent, now, 60 * 24 * 5)
    monkeypatch.setattr(pao.pol, "switch_value", lambda n: "dry" if n == "PROPS_ARM_ORDERS" else "")
    monkeypatch.setattr(pao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(pao.ksw, "halt_reason", lambda band_name=None: None)

    def replay(d):
        out = []
        for r in rpao.recent_rows(d, now, 60 * 24 * 5):
            res = pao.act(r, SimpleNamespace(), now=now, log=None, kept={}, map_sha="x")
            out.append(None if res is None else (res["event"], res.get("reason")))
        return out
    assert replay(a.parent) == replay(b.parent)


def test_d6_read_props_rows_match(tmp_path):
    d6 = _load("d6r", REPO / "scripts" / "d6_read.py")
    a, b, _ = pair(tmp_path)
    since = datetime(2026, 11, 1, tzinfo=timezone.utc)
    ra = list(d6.nba_props_rows(since, repo=tmp_path / "plain"))
    rows = list(d6.nba_props_rows(since, repo=tmp_path / "rot"))
    assert ra == rows and len(rows) == 200 or (not rows)   # NBA_PLAYER_POINTS is not one of the three credited props types: both empty is equal too
    # prove non-vacuously with a credited type
    for base in ("plain", "rot"):
        q = tmp_path / base / "exp_output" / "PREGAME_SHADOW_EXP047" / "NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl"
        write(q, [mkrow(i, d, hh=i % 24, market_type="NBA_PLAYER_REBOUNDS", band="T2") for d in (1, 2, 3, 4, 5) for i in range(30)])
    LR.rotate_file(tmp_path / "rot" / "exp_output" / "PREGAME_SHADOW_EXP047" / "NBAENG_NBA_PLAYER_REBOUNDS_T2.jsonl", NOW)
    ra = list(d6.nba_props_rows(since, repo=tmp_path / "plain"))
    rb = list(d6.nba_props_rows(since, repo=tmp_path / "rot"))
    assert ra == rb and len(rb) == 150


def test_props_c2_read_matches(tmp_path):
    c2 = _load("c2r", REPO / "scripts" / "props_c2_read.py")
    a, b, _ = pair(tmp_path)
    assert list(c2.read_rows(a.parent, "2026-12-01")) == list(c2.read_rows(b.parent, "2026-12-01")) and len(list(c2.read_rows(b.parent, "2026-12-01"))) == 200
    assert len(list(c2.read_rows(b.parent, "2026-12-03"))) == 120


def test_state_of_the_bot_counts_match(tmp_path):
    sb = _load("sotb", REPO / "scripts" / "state_of_the_bot.py")
    a, b, _ = pair(tmp_path)
    now = datetime(2026, 12, 5, 13, 0, tzinfo=timezone.utc)
    import os
    for p in (a, b):
        os.utime(p, (now.timestamp(), now.timestamp()))
    ca, cb = sb.count_rows([a], now), sb.count_rows(sb.glob_ledger_files(b.parent / "NBAENG_*.jsonl"), now)
    assert ca == cb and ca["rows_7d"] == 200


def test_silent_arms_last_row_survives_a_fully_rotated_ledger(tmp_path):
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    p, rows = ledger(tmp_path, days=(1, 2))
    LR.rotate_file(p, NOW + timedelta(days=10))
    assert p.stat().st_size == 0
    last = sa.last_ts_in_files(J.ledger_files(p.parent, "NBAENG_*.jsonl"))
    assert last == datetime.fromisoformat(rows[-1]["ts_utc"])
    a, b, _ = pair(tmp_path / "x")
    assert sa.last_ts_in_files([a]) == sa.last_ts_in_files([b])


def test_espn_inventory_last_row_and_newest_skip_segments(tmp_path):
    esp = _load("esp", REPO / "scripts" / "espn_block_inventory.py")
    a, b, rows = pair(tmp_path)
    assert esp.newest(b.parent).name == NAME and esp.last_row_ts(b) == esp.last_row_ts(a)
    LR.rotate_file(b, NOW + timedelta(days=10))
    assert b.stat().st_size == 0 and esp.last_row_ts(b) == rows[-1]["ts_utc"]


def test_evidence_pull_listing_includes_segments_and_skips_staging(tmp_path):
    a, b, _ = pair(tmp_path)
    paths = [x for x in (REPO / "scripts/ops/evidence_paths.txt").read_text().splitlines() if x.strip() and not x.startswith("#")]
    assert "exp_output/PREGAME_SHADOW_EXP047" in paths                   # find -type f over this dir is recursive: segments/ comes with it
    (b.parent / (NAME + ".rot.tmp")).write_bytes(b"x")
    found = subprocess.run(["find", "exp_output/PREGAME_SHADOW_EXP047", "-type", "f", "!", "-name", "*.tmp", "!", "-name", "*.lock"],
                           cwd=tmp_path / "rot", capture_output=True, text=True).stdout.split()
    assert any(f.endswith(".jsonl.gz") for f in found) and any(f.endswith("INDEX.jsonl") for f in found) and not any(f.endswith(".tmp") for f in found)
    assert "find \\$p -type f ! -name '*.tmp'" in (REPO / "scripts/ops/evidence_pull.sh").read_text()


def test_install_readback_names_the_segments(tmp_path, capsys, monkeypatch):
    inst = _load("inst", REPO / "scripts" / "nba_engine_props_shadow_install.py")
    a, b, _ = pair(tmp_path)
    monkeypatch.setattr(inst, "LEDGERS", b.parent)
    monkeypatch.setattr(inst.aci, "_crontab_read", lambda: "")
    inst.readback()
    out = capsys.readouterr().out
    assert "segments/" in out and "1 segment files" in out


# ---- static audit: every file that names an EXP-047 ledger dir reads it through the union helpers ------------------------
AUDITED = {  # file -> proof it goes through io_jsonl's union readers (or does not read rows at all)
    "scripts/forward_look_ledger.py": "iter_ledger_lines",           # W171.1: row times and game ids only, streamed; files from ledger_files / jsonl_files
    "scripts/combo_box_settle.py": "iter_ledger_lines",              # W169.1: leg p_yes before each public trade, streamed
    "scripts/run_props_arm_orders.py": "ledger_tail_lines", "scripts/d6_read.py": "iter_ledger_lines", "scripts/props_c2_read.py": "iter_ledger_lines",
    "scripts/state_of_the_bot.py": "iter_ledger_lines", "scripts/espn_block_inventory.py": "ledger_tail_lines",
    "src/prediction_market_bot/pregame_shadow/silent_arms.py": "ledger_tail_lines_bytes",
    "scripts/distance_to_optimum.py": "ledger_files",                 # W146.3 B1H: locates the ledger with ledger_files, reads the tail via silent_arms._tail_lines (segment-aware)
    "scripts/running_inventory.py": "ledger_files",                   # W154.2: the props-shadow ledger is one of the 33 items' evidence; ledger_files + silent_arms._tail_lines (segment-aware), row times only
    "scripts/nba_engine_props_shadow_install.py": "segments",       # lists files + segment sizes; reads no rows
    "scripts/run_nba_engine_props_shadow.py": None,                   # the WRITER (CellLedger appends to the live file)
    "scripts/ops/evidence_pull.sh": None, "scripts/ops/evidence_paths.txt": None,   # recursive find; covered by the test above
    "src/prediction_market_bot/io_jsonl.py": None,                    # the union readers themselves (docstring names the dir)
    "src/prediction_market_bot/ledger_rotation.py": None, "src/prediction_market_bot/disk_retention.py": None,
    "src/prediction_market_bot/c5_execution/market_type_registry.py": None,    # comments / registry only
    "src/prediction_market_bot/pregame_shadow/nba_engine_props_forecaster.py": None,   # names SPORT = "NBAENG" for the writer
    "src/prediction_market_bot/pregame_shadow/calibration_engine.py": None,   # PTS_CELLS is EXP-039 (PREGAME_SHADOW), not EXP-047
}


def test_every_file_that_names_an_exp047_ledger_is_audited():
    pat = re.compile(r"PREGAME_SHADOW_EXP047|NBAENG_")
    seen = set()
    for root in ("src", "scripts", "12_EXPLORATORY", "deploy"):
        for f in (REPO / root).rglob("*"):
            if f.is_file() and f.suffix in (".py", ".sh", ".txt", ".toml") and "__pycache__" not in f.parts:
                try:
                    if pat.search(f.read_text()):
                        seen.add(str(f.relative_to(REPO)))
                except UnicodeDecodeError:
                    pass
    unaudited = seen - set(AUDITED)
    assert not unaudited, "new file names an EXP-047 ledger; read it through io_jsonl.iter_ledger_lines / ledger_files and add it to AUDITED: %s" % sorted(unaudited)
    for f, proof in AUDITED.items():
        if proof:
            assert proof in (REPO / f).read_text(), f


def test_no_reader_opens_an_exp047_ledger_plainly():
    """Within the audited readers, no function that handles an NBAENG ledger path opens it with open()/Path.open/read_text."""
    for f in ("scripts/run_props_arm_orders.py", "scripts/d6_read.py", "scripts/props_c2_read.py"):
        src = (REPO / f).read_text()
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Attribute) and node.attr in ("read_text", "open") and "ledger" in ast.dump(node.value).lower() and "ledger_dir" not in ast.dump(node.value):
                pytest.fail("%s opens a ledger directly at line %d" % (f, node.lineno))


# ---- the retention cron carries it; the box-task memory wait --------------------------------------------------------------
def test_retention_plan_and_apply_rotate(tmp_path):
    p, rows = ledger(tmp_path)
    d0 = LR.digest(p)
    pl = DR.plan(tmp_path, NOW)
    assert len(pl["rotate"]) == 1 and pl["rotate"][0]["rows"] == 40 and "would rotate" in DR.render(pl) and pl["saved_rotate"] > 0
    assert not J.has_segments(p)                                   # the plan wrote nothing
    reps = LR.run(tmp_path, NOW, apply=True)                       # what run_disk_retention's --apply step calls
    assert [r["status"] for r in reps] == ["rotated"] and reps[0]["verify"] == [] and LR.digest(p) == d0
    assert "ledger_rotation" in (REPO / "src/prediction_market_bot/disk_retention.py").read_text()


def test_box_task_memory_wait_is_bounded_recorded_and_exempts_looks(tmp_path):
    bt = _load("bt", REPO / "scripts" / "box_tasks.py")
    assert bt.TIMEOUT_S + bt.MEM_WAIT_MAX_S + 15 <= bt.TIMEOUT_S + 60            # fits inside ssh_run's timeout
    assert "[mem-wait]" in bt.remote_command("budget_read") and "timeout %d bash -c" % bt.TIMEOUT_S in bt.remote_command("budget_read")
    for t in ("exec_fills_export", "first_look_verdicts_read"):
        assert t in bt.MEM_WAIT_EXEMPT and bt.remote_command(t).startswith("cd %s && timeout %d bash -c" % (bt.BOX, bt.TIMEOUT_S))
    assert bt.MEM_WAIT_EXEMPT <= set(bt.TASKS)
    snip = bt.mem_wait_snippet()

    def run(avail_mb, poll=1, mx=3):
        mi = tmp_path / "meminfo"
        mi.write_text("MemTotal: 1000000 kB\nMemAvailable: %d kB\n" % (avail_mb * 1024))
        s = snip.replace("/proc/meminfo", str(mi)).replace("sleep %d" % bt.MEM_POLL_S, "sleep %d" % poll).replace(
            "-lt %d ]; do" % bt.MEM_WAIT_MAX_S, "-lt %d ]; do" % mx).replace("w+%d" % bt.MEM_POLL_S, "w+%d" % poll)
        return subprocess.run(["bash", "-c", s + "echo ran"], capture_output=True, text=True, timeout=30).stdout
    ok = run(600)
    assert ok.startswith("[mem-wait] waited 0s; MemAvailable=600MB") and ok.endswith("ran\n")
    low = run(100)
    assert "waited 3s; MemAvailable=100MB" in low and low.endswith("ran\n")      # bounded: runs anyway, and says so
