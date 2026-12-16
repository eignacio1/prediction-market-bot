"""W155.5 (GG-2060): t4-mlb is PAUSED in RUNTIME_REGISTRY.toml for the MLB off-season, and every restart path reads that one status.
Applies when: the registry entry for systemd|t4-mlb.service says status = "paused" (deploy policy, vps_deploy retry, healthcheck.sh, deploy_truth,
the stop task, the running inventory). Doesn't: prove the box service is stopped (that is the t4_mlb_stop box task's printed state)."""
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "ops"), str(ROOT / "src")]

import deploy_restart_policy as drp  # noqa: E402
import deploy_truth as dt  # noqa: E402
import running_inventory as ri  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


stop = _load("t4_mlb_stop", "scripts/t4_mlb_stop.py")
act = _load("activation_read", "scripts/activation_read.py")

REG = """[[component]]
key = "systemd|t4-mlb.timer"
status = "paused"

[[component]]
key = "systemd|t4-mlb.service"
kind = "systemd"
status = "{status}"
{extra}reviewed = true
purpose = "x"
"""


def _repo(tmp_path, status="paused", extra='paused_since = "2026-12-09"\npaused_reason = "MLB off-season, operator-approved"\n'):
    d = tmp_path / "02_ARCHITECTURE_DESIGN"
    d.mkdir(parents=True)
    (d / "RUNTIME_REGISTRY.toml").write_text(REG.format(status=status, extra=extra))
    return tmp_path


def test_the_repo_registry_has_t4_mlb_paused_with_the_operator_reason():
    paused, why = drp.t4_mlb_pause(ROOT)
    assert paused
    assert "MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training" in why and "2026-12-09" in why


def test_pause_reads_only_the_service_block_not_the_timer_next_to_it(tmp_path):
    assert drp.t4_mlb_pause(_repo(tmp_path, status="live", extra=""))[0] is False     # the timer above it is paused; the service is not


def test_pause_fails_safe_to_not_paused(tmp_path):
    assert drp.t4_mlb_pause(tmp_path) == (False, "")                                  # no registry file
    (tmp_path / "02_ARCHITECTURE_DESIGN").mkdir()
    (tmp_path / "02_ARCHITECTURE_DESIGN" / "RUNTIME_REGISTRY.toml").write_text("garbage = [")
    assert drp.t4_mlb_pause(tmp_path) == (False, "")


def test_policy_main_says_paused_and_never_looks_up_a_schedule(tmp_path, monkeypatch, capsys):
    out = tmp_path / "out"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setattr(drp, "fetch_schedule", lambda *a, **k: (_ for _ in ()).throw(AssertionError("schedule fetched while paused")))
    assert drp.main(["--repo", str(_repo(tmp_path / "r"))]) == 0
    assert "restart_t4=false" in out.read_text() and "verdict=paused" in out.read_text()
    assert "PAUSED" in capsys.readouterr().out
    out.write_text("")
    assert drp.main(["--repo", str(tmp_path / "r"), "--pending"]) == 0                 # the pending retry path says the same
    assert "verdict=paused" in out.read_text()


def test_check_paused_exit_codes_for_healthcheck(tmp_path, capsys):
    assert drp.main(["--check-paused", "--repo", str(_repo(tmp_path / "p"))]) == 0
    assert "PAUSED" in capsys.readouterr().out
    assert drp.main(["--check-paused", "--repo", str(_repo(tmp_path / "l", status="live", extra=""))]) == 1


def test_deploy_truth_drops_a_paused_service_and_shows_no_pending_alarm(tmp_path):
    repo = _repo(tmp_path / "p")
    assert dt.active_services(repo) == ("pmbot-web-dashboard",)
    live = _repo(tmp_path / "l", status="live", extra="")
    assert dt.active_services(live) == ("t4-mlb", "pmbot-web-dashboard")
    state = tmp_path / "state"
    state.mkdir()
    dt.marker_set(state, "skip_live_game", "abc", "was skipped")
    lines = dt.check(repo, state, "true", 6.0)                                          # systemctl "true": no service start time
    assert any(ln.startswith("OK t4-mlb PAUSED") for ln in lines)
    assert not any("PENDING" in ln for ln in lines)


def test_workflow_and_scripts_name_the_paused_verdict():
    wf = (ROOT / ".github/workflows/deploy.yml").read_text()
    assert "T4_VERDICT" in wf and "PAUSED (registry)" in wf and 'SERVICES="pmbot-web-dashboard"' in wf
    sh = (ROOT / "scripts/ops/vps_deploy.sh").read_text()
    assert '"$verdict" = "paused"' in sh and "paused)" in sh and "marker clear" in sh
    hc = (ROOT / "deploy/healthcheck.sh").read_text()
    assert "--check-paused" in hc and "continue" in hc


def test_stop_task_refuses_unless_the_registry_says_paused(tmp_path):
    calls = []
    assert stop.main(_repo(tmp_path / "l", status="live", extra=""), sh=lambda *a: calls.append(a) or "") == 2
    assert calls == []                                                                  # nothing touched
    assert stop.main(_repo(tmp_path / "p"), sh=lambda *a: calls.append(a) or "ok") == 0
    assert ("systemctl", "stop", "t4-mlb.service") in calls and ("systemctl", "disable", "t4-mlb.service") in calls
    assert all(c[1] in ("stop", "disable", "show", "is-active", "is-enabled") for c in calls)
    assert not any("restart" in c or "start" == c[1] for c in calls)


def test_stop_and_activation_tasks_are_allowlisted_and_nothing_else_changed():
    import box_tasks
    assert box_tasks.TASKS["t4_mlb_stop"].endswith("scripts/t4_mlb_stop.py")
    assert box_tasks.TASKS["activation_read"].endswith("scripts/activation_read.py")


def test_inventory_counts_t4_mlb_as_built_off_with_gate_season():
    inv = json.loads((ROOT / ri.INVENTORY_REL).read_text())
    it = next(i for i in inv["items"] if i["id"] == "install:systemd|t4-mlb.service")
    assert it["cfg"] == "off" and it["gate"] == "season" and "MLB off-season" in it["text"]
    assert "season" in ri.GATES
    res = ri.evaluate(inv, ROOT)
    row = next(i for i in res["items"] if i["id"] == "install:systemd|t4-mlb.service")
    assert row["state"] == "off" and row["gate"] == "season"                            # built-OFF, not out_of_season, not running


def test_arm_book_caps_has_an_evidence_path_and_is_not_listed_no_path():
    assert "switch:ARM_BOOK_CAPS" in ri.EVIDENCE_PATHS and "switch:ARM_BOOK_CAPS" not in ri.NO_PATH
    ev = ri.EVIDENCE_PATHS["switch:ARM_BOOK_CAPS"]
    assert ev["field"] == "book_caps" and ev["equals"] == "raised"


# ---- activation_read ----
def _t(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def test_head_at_is_the_last_deploy_at_or_before_the_run():
    dec = [{"ts": "2026-12-09T04:00:00Z", "after": "a" * 40}, {"ts": "2026-12-09T10:00:00Z", "after": "b" * 40}]
    assert act.head_at(dec, _t("2026-12-09T03:00:00Z")) == "?"
    assert act.head_at(dec, _t("2026-12-09T05:00:00Z")) == "aaaaaaaa"
    assert act.head_at(dec, _t("2026-12-09T12:00:00Z")) == "bbbbbbbb"


def test_sightings_reads_top_and_second_process_since_the_deploy(tmp_path):
    log = tmp_path / "mem_sample.log"
    log.write_text("2026-12-09T03:00:00Z 300 900 1.0 206 run_nhl_shadow_staked.py 120 demo_cancel_sweeper.py\n"
                   "2026-12-09T05:00:00Z 400 900 1.0 76 run_nhl_shadow_staked.py 40 demo_cancel_sweeper.py\n"
                   "2026-12-09T06:00:00Z 400 900 1.0 90 nba_engine.live_v2\n"
                   "bad line\n")
    s = act.sightings(log, _t("2026-12-09T04:00:00Z"))
    assert s["run_nhl_shadow_staked.py"] == [(_t("2026-12-09T05:00:00Z"), 76.0)]
    assert s["demo_cancel_sweeper.py"] == [(_t("2026-12-09T05:00:00Z"), 40.0)]
    assert s["nba_engine.live_v2"] == [(_t("2026-12-09T06:00:00Z"), 90.0)]


def test_fallback_counts_only_since_the_deploy_by_reason(tmp_path):
    log = tmp_path / "nhl.log"
    row = lambda ts, r: json.dumps({"ts": ts, "event": "NHL_PRECOMPUTE_FALLBACK", "reason": r})   # noqa: E731
    log.write_text("\n".join([row("2026-12-09T03:00:00Z", "file_missing"), row("2026-12-09T05:00:00Z", "stamp_mismatch"),
                              row("2026-12-09T06:00:00Z", "stamp_mismatch"), "not json NHL_PRECOMPUTE_FALLBACK"]) + "\n")
    assert act.fallback_counts(log, _t("2026-12-09T04:00:00Z")) == {"stamp_mismatch": 2}
    assert act.fallback_counts(tmp_path / "missing.log", None) == {}


def test_project_page_shows_paused_t4_mlb_as_ok_not_bad(tmp_path):
    import project_ops
    stopped = "NRestarts=0\nActiveState=inactive\nActiveEnterTimestamp=n/a\n"
    run = lambda cmd, *a, **k: stopped if cmd[:2] == ["systemctl", "show"] else None   # noqa: E731
    rows = project_ops.sec_services(ROOT, datetime.now(timezone.utc), run=run)["rows"]
    t4 = next(r for r in rows if r["label"] == "t4-mlb service")
    assert t4["state"] == "ok" and t4["value"].startswith("PAUSED")
    dash = next(r for r in rows if r["label"] == "pmbot-web-dashboard service")
    assert dash["state"] == "bad"                                                       # a stopped service that is NOT paused is still bad
