"""W80R.1: scripts/box_tasks.py (allowlist, request parsing, redaction, bounding) and scripts/thin_capture_install.py
(GREEN gate, idempotent append). No network, no ssh."""
from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


bt = _load("box_tasks", "scripts/box_tasks.py")
ci = _load("thin_capture_install", "scripts/thin_capture_install.py")


def _req(tmp_path, text, stem="20261016T1600Z_budget_read"):
    p = tmp_path / f"{stem}.toml"
    p.write_text(text)
    return p


def test_allowlist_v1_names():
    assert set(bt.TASKS) >= {"budget_read", "silent_arms_read", "deploy_truth_read", "capture_install",
                             "capture_readback", "nba_opening_preflight"}
    for name in bt.TASKS:
        assert bt.NAME_RE.match(name)


def test_only_capture_install_can_change_the_box():
    writers = {n for n, c in bt.TASKS.items() if any(w in c for w in ("crontab - ", "crontab -e", " install", " uninstall", "rm ", "systemctl restart",
                                                                     "git pull", "git checkout", "t4_mlb_stop"))}
    own = {"props_shape_orders_install", "props_shape_orders_uninstall", "board_engines_install",     # W167.2, W168.1; kept off the set below, which the W159.5 patches use as context
           "scorer_rest_install", "scorer_rest_uninstall",
           "nba_inplay_install", "nba_inplay_lineups_install", "nba_inplay_uninstall",                                             # W175.4
           "nba_late_reprice_install", "nba_late_reprice_uninstall", "engine_vs_kalshi_nightly_install", "engine_vs_kalshi_nightly_uninstall",   # W178.4
           "fills_back_install", "fills_back_uninstall"}   # W183.6, not run
    assert own <= writers
    writers -= own
    assert writers == {"parlay_log_install", "parlay_log_uninstall",   # W182.5, not run
                       "nhl_late_reprice_install", "nhl_late_reprice_uninstall",   # W187.3, not run
                       "resting_forward_install", "resting_forward_uninstall",   # W185.1, not run
                       "results_back_install", "results_back_uninstall",   # W183.4, not run
                       "board_near_start_install", "board_near_start_uninstall",   # W181.5, not run
                       "t4_mlb_stop", "capture_install", "capture_uninstall", "source_capture_install", "source_capture_uninstall",
                       "archive_cron_install", "archive_cron_uninstall", "engine_arm_orders_install", "engine_arm_orders_uninstall",
                       "nba_engine_cron_install", "nba_engine_cron_uninstall",
                       "nba_engine_v3_cron_install", "nba_engine_v3_cron_uninstall", "nba_engine_catchup_install", "nba_engine_catchup_uninstall", "picks_sheet_cron_install", "picks_sheet_cron_uninstall",
                       "news_burst_capture_install", "news_burst_capture_uninstall", "t3_lock_stagger_install", "t3_lock_stagger_uninstall", "ride_board_install",
                       "nba_engine_props_shadow_install", "nba_engine_props_shadow_uninstall", "props_arm_orders_install", "props_arm_orders_uninstall", "nba_combo_shadow_install", "nba_combo_shadow_uninstall", "nfl_combo_shadow_install", "nfl_combo_shadow_uninstall", "mem_sample_install", "mem_sample_uninstall", "nhl_event_store_install", "nhl_event_store_uninstall", "nhl_inplay_install", "nhl_inplay_uninstall", "nfl_inplay_install", "nfl_inplay_switch_install", "nfl_inplay_uninstall", "disk_retention_install", "disk_retention_uninstall", "archive_dense_install", "archive_dense_uninstall", "mlb_board_install", "mlb_board_uninstall", "data_offload_install", "data_offload_uninstall", "evidence_weekly_install", "evidence_weekly_uninstall",
                       "install_batch_w99_install", "install_batch_w99_uninstall", "dashboard_memmax_install"}
    import re
    for name, c in bt.TASKS.items():      # the only redirections allowed are stderr ones; nothing writes a file
        if name == "health_rerun":        # the one exception: appends to logs/health.log exactly as the cron line does
            assert re.sub(r"2>&1|2>/dev/null|>> logs/health\.log", "", c).count(">") == 0, name
            continue
        if name == "nhl_event_store_refresh_once":   # appends the refresh log exactly as the cron line does; the lock fd is 9>
            assert re.sub(r"2>&1|>> logs/nhl_event_store_refresh\.log|9>/tmp/nhl_event_store_refresh\.lock", "", c).count(">") == 0
            continue
        assert not re.search(r">", re.sub(r"2>&1|2>/dev/null", "", c)), name


def test_valid_request(tmp_path):
    assert bt.parse_request(_req(tmp_path, 'task = "budget_read"\nnote = "after #281"\n')) == ("budget_read", "after #281")


@pytest.mark.parametrize("text,why", [
    ('task = "rm_rf"\n', "allowlist"),
    ('task = "budget_read"\ncmd = "rm -rf /"\n', "extra keys"),
    ('task = "budget_read"\nargs = ["--x"]\n', "extra keys"),
    ('task = "budget_read"\nnote = "' + "x" * 201 + '"\n', "note"),
    ('task = "budget_read"\nnote = "a\\nb"\n', "note"),
    ('task = budget_read\n', "TOML"),
])
def test_bad_requests_are_refused(tmp_path, text, why):
    with pytest.raises(bt.BadRequest, match=why):
        bt.parse_request(_req(tmp_path, text))


def test_bad_file_name_refused(tmp_path):
    with pytest.raises(bt.BadRequest, match="file name"):
        bt.parse_request(_req(tmp_path, 'task = "budget_read"\n', stem="budget_read; rm -rf"))


def test_refused_request_never_runs(tmp_path):
    called = []
    out = tmp_path / "r.md"
    bt.run(_req(tmp_path, 'task = "evil"\n'), out, "k", runner=lambda *a, **k: called.append(a))
    assert not called and "REFUSED" in out.read_text() and "Nothing was run" in out.read_text()


def test_run_uses_exactly_the_allowlisted_command(tmp_path):
    seen = {}

    def runner(cmd, **kw):
        seen["cmd"], seen["stdin"] = cmd, kw.get("stdin")
        return subprocess.CompletedProcess(cmd, 0, "SURFACE BUDGET GREEN\nAPI_KEY=abc123\n", "")
    out = tmp_path / "r.md"
    bt.run(_req(tmp_path, 'task = "budget_read"\n'), out, "/k", runner=runner)
    remote = seen["cmd"][-1]
    assert seen["cmd"][:4] == ["ssh", "-n", "-i", "/k"] and bt.HOST in seen["cmd"]
    assert seen["stdin"] is subprocess.DEVNULL          # run 2 regression: ssh swallowed the request list
    assert remote.startswith(f"cd {bt.BOX} && ") and f"timeout {bt.TIMEOUT_S} bash -c " in remote   # W144.5: memory wait precedes the timeout
    assert "[mem-wait]" in remote
    assert "runtime_registry.py live" in remote
    txt = out.read_text()
    assert "SURFACE BUDGET GREEN" in txt and "abc123" not in txt and "API_KEY=[REDACTED]" in txt


def test_quoting_keeps_command_one_argument():
    q = bt._sh_quote("echo 'a' && echo b")
    assert subprocess.run(["bash", "-c", f"printf %s {q}"], capture_output=True, text=True).stdout == "echo 'a' && echo b"


def test_redaction():
    raw = ("KALSHI_API_KEY_ID=1234-5678\nexport DB_PASSWORD: hunter2\nAuthorization: Bearer abcdefghijklmnop\n"
           "-----BEGIN OPENSSH PRIVATE KEY-----\nAAAA\n-----END OPENSSH PRIVATE KEY-----\n"
           "token ghp_" + "a" * 30 + "\nbox HEAD 9544c988 ok\n")
    out = bt.redact(raw)
    for secret in ("1234-5678", "hunter2", "abcdefghijklmnop", "AAAA", "ghp_aaaa"):
        assert secret not in out
    assert "box HEAD 9544c988 ok" in out


def test_bound():
    s = "x" * 200_000
    b = bt.bound(s, 1000)
    assert len(b.encode()) < 1200 and "bytes cut" in b
    assert bt.bound("short") == "short"


def test_collect_only_added_request_files(tmp_path):
    g = lambda *a: subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True, text=True).stdout.strip()
    g("init", "-q", "-b", "main"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (tmp_path / "a.md").write_text("a"); g("add", "-A"); g("commit", "-qm", "a"); before = g("rev-parse", "HEAD")
    d = tmp_path / bt.REQ_DIR; d.mkdir(parents=True)
    (d / "20261016T1600Z_budget_read.toml").write_text('task = "budget_read"\n')
    (tmp_path / "b.md").write_text("b"); g("add", "-A"); g("commit", "-qm", "b"); after = g("rev-parse", "HEAD")
    assert bt.collect(before, after, cwd=tmp_path) == [f"{bt.REQ_DIR}/20261016T1600Z_budget_read.toml"]


def test_dispatch_writes_a_parseable_request(tmp_path):
    p = bt.dispatch("budget_read", 'why "quoted" \\ back', cwd=tmp_path)
    assert bt.parse_request(p)[0] == "budget_read"
    with pytest.raises(bt.BadRequest):
        bt.dispatch("Bad Name; rm", "", cwd=tmp_path)


# ---- thin_capture_install ----
FRAG = (REPO / "deploy" / "cron.thin_capture").read_text()


def test_install_refuses_when_red():
    writes = []
    rc = ci.install(live_fn=lambda: {"budget": "RED", "reasons": ["BEHIND systemd|t4-mlb.service: x"]},
                    read=lambda: "0 * * * * a\n", write=writes.append)
    assert rc == 0 and writes == []


def test_install_refuses_when_unreadable():
    writes = []
    ci.install(live_fn=lambda: {"error": "ssh"}, read=lambda: "", write=writes.append)
    assert writes == []


def test_install_appends_once_and_keeps_every_line():
    state = {"cron": "5 * * * * cd /x && run a\n# comment\n0 1 * * * b\n"}
    green = lambda: {"budget": "GREEN", "reasons": []}  # noqa: E731
    assert ci.install(live_fn=green, read=lambda: state["cron"], write=lambda t: state.update(cron=t)) == 0
    after = state["cron"]
    assert after.startswith("5 * * * * cd /x && run a\n# comment\n0 1 * * * b\n")
    assert after.count(ci.BEGIN) == 1 and "51 * * * * cd" in after
    ci.install(live_fn=green, read=lambda: state["cron"], write=lambda t: state.update(cron=t))
    assert state["cron"] == after                    # idempotent


def test_fragment_block_is_the_registered_line():
    blk = ci.fragment_block(FRAG)
    assert blk[0] == ci.BEGIN and blk[-1] == ci.END
    assert any("scripts/thin_market_depth_capture.py" in l and l.startswith("51 * * * *") for l in blk)


def test_uninstall_removes_only_the_block_and_is_idempotent():
    base = "5 * * * * a\n# c\n"
    state = {"cron": base}
    ci.install(live_fn=lambda: {"budget": "GREEN"}, read=lambda: state["cron"], write=lambda t: state.update(cron=t))
    assert ci.BEGIN in state["cron"]
    ci.uninstall(read=lambda: state["cron"], write=lambda t: state.update(cron=t))
    assert state["cron"] == base
    writes = []
    ci.uninstall(read=lambda: state["cron"], write=writes.append)
    assert writes == []


def test_markout_book_proof(tmp_path):
    import json
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import markout_book_proof_read as m
    (tmp_path / "l.jsonl").write_text(json.dumps({"event": "shadow_order", "order_id": "a"}) + "\n")
    (tmp_path / "m.jsonl").write_text(json.dumps({"order_id": "a"}) + "\n" + json.dumps({"order_id": "b", "book": "shadow"}) + "\n")
    out = m.proof(tmp_path / "m.jsonl", tmp_path / "l.jsonl")
    assert out["legacy_no_book"] == 1 and out["legacy_in_shadow_order"] == 1 and out["legacy_not_shadow_order"] == 0
    assert "markout_book_proof_read" in __import__("box_tasks").TASKS


def test_health_read_is_read_only_and_shows_last_run(tmp_path):
    import subprocess
    cmd = bt.TASKS["health_read"]
    assert not any(w in cmd for w in ("crontab", " install", "rm ", "systemctl", "git ", ">"))
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "health.log").write_text(
        "=== VPS Health Check (W72.3) ===\n[FAIL] old fault\n=== UNHEALTHY: 1 fault(s), 0 warning(s) ===\n"
        "=== VPS Health Check (W72.3) ===\n[OK] fine\n[FAIL] disk 91% used\n[WARN] x\n=== UNHEALTHY: 1 fault(s), 1 warning(s) ===\n")
    out = subprocess.run(cmd, shell=True, cwd=tmp_path, capture_output=True, text=True).stdout
    assert "[FAIL] disk 91% used" in out and "[WARN] x" in out
    assert "old fault" not in out and "[OK]" not in out


def test_health_rerun_runs_the_cron_line_and_prints_the_run(tmp_path):
    import subprocess
    cmd = bt.TASKS["health_rerun"]
    assert "bash deploy/healthcheck.sh >> logs/health.log 2>&1" in cmd and "crontab" not in cmd and "install" not in cmd
    (tmp_path / "logs").mkdir()
    (tmp_path / "deploy").mkdir()
    (tmp_path / ".env").write_text("A=1\n")
    (tmp_path / "logs" / "health.log").write_text("=== VPS Health Check (W72.3) ===\n[FAIL] old\n")
    (tmp_path / "deploy" / "healthcheck.sh").write_text(
        "echo '=== VPS Health Check (W72.3) ==='; echo '[OK] x'; echo '[WARN] disk 85% used'; echo '=== HEALTHY: 0 faults ==='; exit 0\n")
    out = subprocess.run(cmd, shell=True, cwd=tmp_path, capture_output=True, text=True).stdout
    assert "[WARN] disk 85% used" in out and "HEALTHY: 0 faults" in out and "old" not in out and "[OK]" not in out
    assert (tmp_path / "logs" / "health.log").read_text().count("=== VPS Health Check") == 2  # appended, like the cron line


def test_nfl_live_feed_probe_is_allowlisted_read_only():
    c = bt.TASKS["nfl_live_feed_probe"]
    assert c.endswith("scripts/nfl_live_feed_probe.py") and ">" not in c
    src = open("scripts/nfl_live_feed_probe.py").read()
    assert "open(" not in src and "write_text" not in src   # the probe writes nothing
