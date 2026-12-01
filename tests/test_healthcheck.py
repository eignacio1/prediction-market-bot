"""deploy/healthcheck.sh (W72.3 / GG-669): green when healthy, red only on a real fault."""
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "deploy" / "healthcheck.sh"

pytest.importorskip("sklearn")
pytest.importorskip("joblib")

CRON = """\
3-58/5 * * * * bash scripts/ops/vps_deploy.sh
0 14 * * * python scripts/run_mlb_pregame.py
0 9 * * * python scripts/run_resolve_mlb.py
*/10 * * * * python scripts/archive_market_prices.py
0 17 * * * bash deploy/healthcheck.sh
"""


def _git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


@pytest.fixture
def rig(tmp_path):
    proj = tmp_path / "proj"
    for d in ("models", "deploy", "logs", "scripts/ops"):
        (proj / d).mkdir(parents=True)
    (proj / "src").symlink_to(REPO / "src")
    shutil.copy(REPO / "scripts/ops/deploy_truth.py", proj / "scripts/ops/deploy_truth.py")
    (proj / "models/mlb_v1_model.joblib").write_bytes(b"x")
    (proj / "models/mlb_v1_model_meta.json").write_text("{}")
    (proj / ".env").write_text("BOT_ENV=paper\nVENUE_API_KEY=abc123\n")
    os.chmod(proj / ".env", 0o600)
    (proj / "deploy/demo_fill.env").write_text("X=1\n")
    os.chmod(proj / "deploy/demo_fill.env", 0o644)
    for cron in ("cron.conf",):
        (proj / "deploy" / cron).write_text(CRON)
    _git(proj, "init", "-q")
    _git(proj, "add", "-A")
    _git(proj, "commit", "-qm", "init")

    sysctl = tmp_path / "systemctl"
    sysctl.write_text('#!/bin/sh\nif [ "$1" = is-active ]; then echo "${FAKE_ACTIVE:-active}"; '
                      'else echo "${FAKE_NR:-0}"; fi\n')
    sysctl.chmod(sysctl.stat().st_mode | stat.S_IXUSR)
    crontab = tmp_path / "crontab.txt"
    crontab.write_text(CRON)
    return proj, sysctl, crontab


def _mem(proj, avail_mb=600, oom=""):
    """W134.2: a fake /proc/meminfo and kernel OOM log so the memory check is deterministic, never the host's."""
    mi = proj.parent / "meminfo"
    mi.write_text("MemTotal: 984676 kB\nMemAvailable: %d kB\nSwapTotal: 0 kB\nSwapFree: 0 kB\n" % (avail_mb * 1024))
    lg = proj.parent / "oom.log"
    lg.write_text(oom)
    return {"PMBOT_MEMINFO_FILE": str(mi), "PMBOT_OOM_LOG_FILE": str(lg)}


def run(rig, **extra):
    proj, sysctl, crontab = rig
    if "PMBOT_MEMINFO_FILE" not in extra:
        extra = {**_mem(proj), **extra}
    env = {**os.environ, "PMBOT_DIR": str(proj), "PMBOT_PYTHON": sys.executable,
           "PMBOT_SYSTEMCTL": str(sysctl), "PMBOT_CRONTAB_CMD": f"cat {crontab}",
           "PMBOT_SKIP_NET": "1", "PMBOT_MIN_OPENSSL": "0", "PMBOT_DISK_FAKE_PCT": "40", **extra}   # W118.4: not the host's real disk
    r = subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True)
    return r.returncode, r.stdout


def test_healthy_is_green(rig):
    rc, out = run(rig)
    assert rc == 0, out
    assert "HEALTHY: 0 faults" in out
    assert "[FAIL]" not in out


def test_live_bot_env_is_red(rig):
    proj = rig[0]
    (proj / ".env").write_text("BOT_ENV=live\nVENUE_API_KEY=abc123\n")
    rc, out = run(rig)
    assert rc == 1 and "BOT_ENV=live" in out


def test_env_mode_open_is_red(rig):
    os.chmod(rig[0] / ".env", 0o644)
    rc, out = run(rig)
    assert rc == 1 and ".env mode 644" in out


def test_env_bak_copy_is_red_and_secret_not_echoed(rig):
    (rig[0] / ".env.bak.20260915T055650Z").write_text("BOT_ENV=paper\nVENUE_API_KEY=abc123\n")
    os.chmod(rig[0] / ".env.bak.20260915T055650Z", 0o600)
    rc, out = run(rig)
    assert rc == 1 and ".env.bak.20260915T055650Z" in out
    assert "abc123" not in out


def test_env_secret_not_echoed(rig):
    rc, out = run(rig)
    assert "abc123" not in out


def test_missing_model_is_red(rig):
    (rig[0] / "models/mlb_v1_model.joblib").unlink()
    rc, out = run(rig)
    assert rc == 1 and "model" in out


def test_service_inactive_is_red(rig):
    rc, out = run(rig, FAKE_ACTIVE="failed")
    assert rc == 1 and "t4-mlb is not active" in out


def test_service_restarts_only_warn(rig):
    rc, out = run(rig, FAKE_NR="3")
    assert rc == 0 and "[WARN] t4-mlb active but NRestarts=3" in out


def test_missing_cron_arm_is_red(rig):
    rig[2].write_text(CRON.replace("run_resolve_mlb.py", "other.py"))
    rc, out = run(rig)
    assert rc == 1 and "MISSING from crontab: run_resolve_mlb.py" in out


def test_commented_cron_arm_does_not_count(rig):
    rig[2].write_text(CRON.replace("0 17 * * * bash deploy/healthcheck.sh", "# 0 17 * * * bash deploy/healthcheck.sh"))
    rc, out = run(rig)
    assert rc == 1 and "healthcheck.sh" in out


def test_cron_mirror_drift_warns_not_fails(rig):
    rig[2].write_text(CRON + "5 5 * * * python scripts/new_unmirrored.py\n")
    rc, out = run(rig)
    assert rc == 0 and "new_unmirrored.py" in out and "[WARN] cron-mirror drift" in out


def test_edited_demo_fill_env_is_red(rig):
    (rig[0] / "deploy/demo_fill.env").write_text("X=2\n")
    rc, out = run(rig)
    assert rc == 1 and "differs from git HEAD" in out


def test_world_writable_demo_fill_env_is_red(rig):
    os.chmod(rig[0] / "deploy/demo_fill.env", 0o666)
    rc, out = run(rig)
    assert rc == 1 and "writable" in out


def test_failed_deploy_status_is_red(rig, tmp_path):
    # deploy_truth.py reads STATE_DIR; default is /var/lib/pmbot-deploy, which a test must not touch,
    # so only assert that an ALARM line, when present in the check output, becomes a FAIL.
    proj = rig[0]
    stub = proj / "scripts/ops/deploy_truth.py"
    stub.write_text("print('DEPLOY TRUTH (stub)')\nprint('  ALARM last deploy gate_red')\n")
    rc, out = run(rig)
    assert rc == 1 and "[FAIL] deploy truth: ALARM last deploy gate_red" in out


def test_old_openssl_is_red(rig):
    rc, out = run(rig, PMBOT_MIN_OPENSSL="99")
    assert rc == 1 and "OpenSSL < 3" in out


def test_demo_fill_stall_warns_not_fails(rig):
    """W109.6: 0 demo orders in 24h while an arm logged rows -> WARN naming the override file; never a fault."""
    from datetime import datetime, timedelta, timezone
    proj = rig[0]
    now = datetime.now(timezone.utc)
    (proj / "logs").mkdir(exist_ok=True)
    (proj / "logs/demo_fill_policy.jsonl").write_text(
        '{"ts": "%s", "event": "shadow_order"}\n' % (now - timedelta(days=6)).isoformat())
    led = proj / "exp_output/PREGAME_SHADOW"
    led.mkdir(parents=True, exist_ok=True)
    (led / "NBA_NBA_MONEYLINE_T1.jsonl").write_text('{"ts_utc": "%s"}\n' % (now - timedelta(hours=1)).isoformat())
    (proj / "deploy/demo_fill.override.env").write_text(
        "# TURNED OFF by demo_fill_forward_report (treatment_markout_30m_worse_than_control).\n"
        "DEMO_FILL_PLACEMENT_RULE=off\n")
    rc, out = run(rig)
    assert "[WARN] demo-fill stall: DEMO ORDERS = 0" in out
    assert "demo_fill.override.env" in out and "treatment_markout_30m_worse_than_control" in out
    assert "[FAIL] demo" not in out


def test_big_crontab_does_not_make_a_present_arm_read_missing(rig):
    """W117.3: echo|grep -q under pipefail reported run_mlb_pregame.py MISSING on the box (crontab > 64KB pipe buffer)."""
    filler = "".join("%d * * * * cd /x && %s scripts/z%d.py\n" % (i % 60, "y" * 700, i) for i in range(300))
    rig[2].write_text(CRON + filler)
    rc, out = run(rig)
    assert "cron arm MISSING" not in out, out
    assert "cron arm present: run_mlb_pregame.py" in out


def _disk_health(days_pcts):
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    return "".join("=== VPS Health Check (W72.3) ===\n%s\n\n[OK] disk %d%% used\n" % (
        (now - timedelta(days=d)).strftime("%Y-%m-%dT%H:%M:%SZ"), p) for d, p in days_pcts)


def test_disk_growth_warns_when_90_is_within_14_days(rig):
    """W118.4: 82% now, +2 pct/day over the last 6 days -> 90% in 4 days -> WARN (never a FAIL), and one sample is recorded."""
    proj = rig[0]
    (proj / "logs/health.log").write_text(_disk_health([(6, 70), (0, 82)]))
    rc, out = run(rig, PMBOT_DISK_FAKE_PCT="82")
    assert "[WARN] disk growth:" in out and "90% in 4.0 days" in out and "[FAIL] disk" not in out
    assert (proj / "logs/disk_samples.jsonl").read_text().count("\n") == 1


def test_disk_growth_is_ok_when_slow_or_unknown(rig):
    proj = rig[0]
    rc, out = run(rig)                                  # no history at all (40% fake disk)
    assert rc == 0 and "[OK] disk growth: disk" in out and "[WARN] disk growth" not in out
    (proj / "logs/health.log").write_text(_disk_health([(6, 50), (0, 51)]))
    rc, out = run(rig, PMBOT_DISK_FAKE_PCT="51")
    assert "[WARN] disk growth" not in out and "[OK] disk growth" in out


OOM_LINE = ("2026-11-30T03:12:09+0000 box kernel: Out of memory: Killed process 4242 (python3) total-vm:400000kB, "
            "anon-rss:246272kB, file-rss:0kB, shmem-rss:0kB, UID:0 pgtables:900kB oom_score_adj:0\n")


def test_memory_ok_names_the_floor(rig):
    rc, out = run(rig)
    assert rc == 0 and "[OK] memory: MemAvailable 600 MB (floor 250 MB), 0 OOM kills in 24 h" in out


def test_low_memory_is_red(rig):
    rc, out = run(rig, **_mem(rig[0], avail_mb=137))
    assert rc == 1 and "[FAIL] memory: MemAvailable 137 MB < 250 MB floor" in out and "top 3 by RSS" in out


def test_exactly_at_the_floor_is_ok(rig):
    rc, out = run(rig, **_mem(rig[0], avail_mb=250))
    assert rc == 0 and "[FAIL]" not in out


def test_an_oom_kill_in_24h_is_red_even_with_free_memory(rig):
    rc, out = run(rig, **_mem(rig[0], avail_mb=600, oom=OOM_LINE))
    assert rc == 1 and "1 OOM kill(s) in 24 h, largest killed: python3 240 MB anon-rss at 2026-11-30T03:12:09" in out


def test_unreadable_memory_warns_never_passes_silently(rig):
    rc, out = run(rig, PMBOT_MEMINFO_FILE="/nonexistent/meminfo")
    assert rc == 0 and "[WARN] memory: MemAvailable could not be read" in out
