"""W171.3: per-day ride-board log, season-gated MLB log compression, and every reader of those logs reading plain or .gz."""
import gzip
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import disk_retention as dr          # noqa: E402
from prediction_market_bot import io_jsonl as io                # noqa: E402

MLB = ["logs/audit_mlb_t4.jsonl", "logs/audit_mlb_t4_edge_decisions.jsonl", "logs/t4_mlb_cycle_log.jsonl",
       "logs/t4_mlb_live_cron.log", "logs/audit_mlb.jsonl"]


def _registry(root, status):
    p = root / dr.REGISTRY
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('[[component]]\nkey = "systemd|t4-mlb.service"\nstatus = "%s"\n' % status)


def _file(root, rel, days, rows=40):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps({"i": i, "pad": "x" * 50}) + "\n" for i in range(rows)))
    t = time.time() - days * 86400
    os.utime(p, (t, t))
    return p


def _apply(root):
    return dr.apply(root, datetime.now(timezone.utc))


def test_mlb_logs_compress_only_when_paused_and_idle_seven_days(tmp_path):
    for rel in MLB:
        _file(tmp_path, rel, 8)
    fresh = _file(tmp_path, "logs/fresh/audit_mlb.jsonl", 8)     # not a named target
    for status, registry in (("live", True), ("paused", False)):
        if registry:
            _registry(tmp_path, status)
        else:
            (tmp_path / dr.REGISTRY).unlink()
        assert _apply(tmp_path) == []
        assert all((tmp_path / rel).exists() for rel in MLB)
    _registry(tmp_path, "paused")
    _file(tmp_path, MLB[0], 6)                                   # still being written 6 days ago
    res = _apply(tmp_path)
    assert sorted(r[0] for r in res) == sorted(MLB[1:]) and all(r[1] for r in res)
    assert (tmp_path / MLB[0]).exists() and fresh.exists()


def test_closed_gate_is_reported_held_and_no_file_is_listed_twice(tmp_path):
    for rel in MLB:
        _file(tmp_path, rel, 40)
    _registry(tmp_path, "live")
    pl = dr.plan(tmp_path, datetime.now(timezone.utc))
    held = [r["path"] for r in pl["held"]]
    assert pl["compress"] == [] and sorted(held) == sorted(MLB)


def test_appender_starts_a_new_plain_file_and_the_archive_is_never_replaced(tmp_path):
    from prediction_market_bot.c6_audit_logger.audit_logger import AuditLogger
    p = _file(tmp_path, "logs/audit_mlb.jsonl", 8)
    before = p.read_bytes()
    _registry(tmp_path, "paused")
    assert [r[1] for r in _apply(tmp_path)] == [True]
    gz = tmp_path / "logs/audit_mlb.jsonl.gz"
    AuditLogger(p, min_severity="INFO").info("w171_3_test", "test", {"a": 1})
    assert len(p.read_text().splitlines()) == 1 and gzip.decompress(gz.read_bytes()) == before
    t = time.time() - 8 * 86400
    os.utime(p, (t, t))
    (res,) = _apply(tmp_path)
    assert res[1] is False and "already exists" in res[2]
    assert p.exists() and gzip.decompress(gz.read_bytes()) == before


def test_tail_readers_give_the_same_rows_before_and_after_compression(tmp_path):
    from prediction_market_bot.c8_dashboard.dashboard import read_audit_log, read_jsonl_generic
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    import edge_rate_trend
    import project_ops
    import web_dashboard as wd
    p = _file(tmp_path, "logs/t4_mlb_cycle_log.jsonl", 8, rows=300)

    def snap():
        return (read_audit_log(str(p)), read_jsonl_generic(str(p)), wd._load_jsonl(p, tail=20), wd._load_tail(p, n=5),
                sa._tail_lines(p, 700), list(sa._iter_tail_lines(p, 700)), edge_rate_trend._load_entries(p),
                project_ops._tail(p, 5), project_ops._mtime(p))

    plain = snap()
    assert all(plain[:8])
    ok, msg, _ = dr.compress_verified(str(p), free_margin=0)
    assert ok, msg
    assert not p.exists() and io.exists(p)
    assert snap() == plain


def test_gz_tail_lines(tmp_path):
    p = tmp_path / "a.log"
    with gzip.open(str(p) + ".gz", "wt") as fh:
        fh.write("one\ntwo\n\nthree\n")
    assert io.gz_tail_lines(p, n=2) == ["two", "three"]
    assert io.gz_tail_lines(p, nbytes=6) == ["three"]
    assert io.gz_tail_lines(p, nbytes=10_000) == ["one", "two", "", "three"]


def test_remote_scripts_read_the_gz(tmp_path):
    """The aggregator and the order-write detector ship Python source to the box; run that source against a compressed tree."""
    import subprocess
    import cron_log_aggregator as cla
    for name in ("t4_mlb_cycle_log.jsonl", "audit_mlb_t4_edge_decisions.jsonl", "audit_mlb_t4.jsonl"):
        with gzip.open(tmp_path / (name + ".gz"), "wt") as fh:
            fh.write('{"game_date": "2000-01-01", "timestamp": "2000-01-01T00:00:00Z"}\n')
    (tmp_path / "paper_mlb_cron.log").write_text("")
    r = subprocess.run([sys.executable, "-", "3", str(tmp_path)], input=cla.REMOTE_SCRIPT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_ride_board_writes_one_file_per_utc_day(tmp_path):
    import run_ride_board as rb
    for ts in ("2026-12-22T23:59:00+00:00", "2026-12-23T00:01:00+00:00"):
        rb.append_decision({"ts": ts, "decision_id": ts}, tmp_path)
    assert sorted(f.name for f in tmp_path.glob("decisions*")) == ["decisions_2026-12-22.jsonl", "decisions_2026-12-23.jsonl"]


def test_ride_board_readers_see_daily_files_the_old_file_and_gz(tmp_path):
    import state_of_the_bot as sob
    now = datetime.now(timezone.utc)
    d = tmp_path / "logs" / "ride_board"
    d.mkdir(parents=True)
    with gzip.open(d / "decisions.jsonl.gz", "wt") as fh:
        fh.write(json.dumps({"ts": now.isoformat()}) + "\n")
    (d / ("decisions_%s.jsonl" % now.date())).write_text(json.dumps({"ts": now.isoformat()}) + "\n")
    files = io.jsonl_paths(d, "decisions*.jsonl")
    assert len(files) == 2
    assert sob.count_rows(files, now)["rows_24h"] == 2
