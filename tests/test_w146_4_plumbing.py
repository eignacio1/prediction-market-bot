"""W146.4 (PLUMBING): (a) demo_fill_markout_retire, (b) session_guard.sh --session-start stale-base refusal, (c) the session-end
landed gate (scripts/session_landed_check.sh + generate_session_artifacts.py). Git behaviour is tested on throwaway fixture repos
with a real bare `origin`, never on this checkout."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import box_tasks as bt  # noqa: E402
import demo_fill_markout_retire as rt  # noqa: E402

GUARD = ROOT / ".claude" / "hooks" / "session_guard.sh"
LANDED = ROOT / "scripts" / "session_landed_check.sh"
GENERATOR = ROOT / "scripts" / "generate_session_artifacts.py"

# --------------------------------------------------------------------------------------------------------------------
# (a) retire task
# --------------------------------------------------------------------------------------------------------------------
JOB = ("4-54/10 * * * * cd /opt/prediction-market-bot && PYTHONPATH=src /opt/prediction-market-bot/venv/bin/python "
       "scripts/demo_fill_markout_collector.py >> logs/demo_fill_markout.log 2>&1")
OTHER = "14,24,44,54 * * * * cd /opt/prediction-market-bot && venv/bin/python scripts/nba_player_points_t3.py"
CRON = "\n".join(["MAILTO=\"\"", OTHER, "# BEGIN W81.1-B DEMO FILL MARKOUT COLLECTOR", "# a comment", JOB,
                  "# END W81.1-B DEMO FILL MARKOUT COLLECTOR", "0 13 * * * /bin/true", ""])
AFTER = rt.NOT_BEFORE.replace(hour=10, minute=1)
BEFORE = rt.NOT_BEFORE.replace(hour=9, minute=59)


class Box:
    """An in-memory crontab with the three seams retire() takes."""
    def __init__(self, text, stick=False, backup_ok=True):
        self.text, self.stick, self.backup_ok, self.writes, self.backups = text, stick, backup_ok, [], []

    def read(self):
        return self.text

    def write(self, t):
        self.writes.append(t)
        if not self.stick:
            self.text = t

    def backup(self, cur):
        self.backups.append(cur)
        return Path("/b.bak") if self.backup_ok else None


def run_retire(box, now=AFTER):
    return rt.retire(now=now, read=box.read, write=box.write, backup=box.backup)


def test_refuses_before_the_gate_and_touches_nothing(capsys):
    box = Box(CRON)
    assert run_retire(box, BEFORE) == 0
    assert box.writes == [] and box.backups == [] and box.text == CRON
    assert "REFUSED: not before 2026-12-08T10:00Z" in capsys.readouterr().out


def test_gate_is_exactly_12_08_10_00z():
    assert rt.NOT_BEFORE == datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)


def test_retire_removes_only_the_line_and_its_empty_comment_block(capsys):
    box = Box(CRON)
    assert run_retire(box) == 0
    assert box.text == "\n".join(["MAILTO=\"\"", OTHER, "0 13 * * * /bin/true", ""])
    assert box.backups == [CRON]
    assert "READBACK OK" in capsys.readouterr().out


def test_retire_without_a_comment_block_removes_the_bare_line():
    box = Box("\n".join([OTHER, JOB, ""]))
    assert run_retire(box) == 0
    assert box.text == OTHER + "\n"


def test_keeps_a_block_that_still_holds_another_job():
    other_in_block = "1 * * * * /bin/other_job"
    text = "\n".join([rt.BEGIN, JOB, other_in_block, rt.END, ""])
    box = Box(text)
    assert run_retire(box) == 0
    assert box.text == "\n".join([rt.BEGIN, other_in_block, rt.END, ""])


def test_not_installed_writes_nothing(capsys):
    box = Box(OTHER + "\n")
    assert run_retire(box) == 0
    assert box.writes == [] and box.backups == []
    assert "NOT INSTALLED" in capsys.readouterr().out


def test_empty_crontab_writes_nothing():
    box = Box("")
    assert run_retire(box) == 0
    assert box.writes == []


def test_backup_failure_aborts_before_writing(capsys):
    box = Box(CRON, backup_ok=False)
    assert run_retire(box) == 0
    assert box.writes == [] and box.text == CRON
    assert "ABORTED" in capsys.readouterr().out


def test_readback_that_does_not_verify_is_an_error(capsys):
    box = Box(CRON, stick=True)  # the write does not take: the re-read still shows the line
    assert run_retire(box) == 1
    assert "ERROR: readback did not verify" in capsys.readouterr().out


def test_begin_without_end_refuses_rather_than_guess():
    box = Box("\n".join([rt.BEGIN, JOB, ""]))
    try:
        run_retire(box)
        raise AssertionError("expected SystemExit")
    except SystemExit as e:
        assert "without END" in str(e)
    assert box.writes == []


def test_the_retire_scripts_own_crontab_mentions_are_not_a_job_line():
    assert rt.is_job_line(JOB)
    assert not rt.is_job_line("# " + JOB)
    assert not rt.is_job_line("5 * * * * venv/bin/python scripts/demo_fill_markout_retire.py readback")
    assert not rt.is_job_line("5 * * * * venv/bin/python scripts/demo_fill_markout_collector.pyc")


def test_the_real_deploy_mirror_retires_to_an_empty_crontab():
    new, removed = rt.without_job((ROOT / "deploy" / "cron.demo_fill_markout").read_text())
    assert len(removed) == 1 and new == ""


def test_tasks_are_allowlisted_and_the_registry_is_retired_after_readback():
    assert bt.TASKS["demo_fill_markout_retire"].endswith("scripts/demo_fill_markout_retire.py retire")
    assert bt.TASKS["demo_fill_markout_retire_readback"].endswith("scripts/demo_fill_markout_retire.py readback")
    reg = (ROOT / "02_ARCHITECTURE_DESIGN" / "RUNTIME_REGISTRY.toml").read_text()
    i = reg.index('key = "cron|4-54/10 * * * *|scripts/demo_fill_markout_collector.py"')
    entry = reg[i:reg.index("[[component]]", i)]
    assert 'status = "retired"' in entry and "readback ABSENT" in entry  # flipped by the SW-10 D11 change after the readback


def test_the_collector_file_and_its_loaders_are_untouched_by_the_task():
    src = (ROOT / "scripts" / "demo_fill_markout_retire.py").read_text()
    for forbidden in ("unlink", "rmtree", "os.remove", "write_text", "RUNTIME_REGISTRY"):
        assert forbidden not in src.split('"""', 2)[2]
    assert (ROOT / "scripts" / "demo_fill_markout_collector.py").exists()


# --------------------------------------------------------------------------------------------------------------------
# fixture git repos
# --------------------------------------------------------------------------------------------------------------------
def git(cwd, *args, check=True):
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, check=check)


def commit(repo, name, text="x"):
    (Path(repo) / name).write_text(text)
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", name)
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def make_origin(tmp_path, n_main=3):
    """A bare origin with n_main commits on main; returns (bare path, seed clone)."""
    bare = tmp_path / "origin.git"
    seed = tmp_path / "seed"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    subprocess.run(["git", "clone", "-q", str(bare), str(seed)], check=True, capture_output=True)
    for c in ("user.email", "t@example.com"), ("user.name", "T"):
        git(seed, "config", *c)
    git(seed, "checkout", "-q", "-b", "main")
    for i in range(n_main):
        commit(seed, "m%d.txt" % i)
    git(seed, "push", "-q", "origin", "main")
    return bare, seed


def clone(tmp_path, bare, name="work", at=None):
    w = tmp_path / name
    subprocess.run(["git", "clone", "-q", str(bare), str(w)], check=True, capture_output=True)
    for c in ("user.email", "t@example.com"), ("user.name", "T"):
        git(w, "config", *c)
    if at:
        git(w, "reset", "-q", "--hard", at)
    return w


def install_guard(w):
    (w / ".claude" / "hooks").mkdir(parents=True, exist_ok=True)
    shutil.copy(GUARD, w / ".claude" / "hooks" / "session_guard.sh")
    (w / "04_EXECUTION").mkdir(exist_ok=True)


def run_guard(w, *args, max_behind="5"):
    env = dict(os.environ, PM_GUARD_MAX_BEHIND=max_behind)
    return subprocess.run(["bash", str(w / ".claude" / "hooks" / "session_guard.sh"), *args], cwd=str(w),
                          capture_output=True, text=True, timeout=60, env=env)


def stale_fixture(tmp_path, behind=12):
    """A work clone that forked from main, then main moved `behind` commits; the clone has NOT fetched since."""
    bare, seed = make_origin(tmp_path, n_main=3)
    fork = git(seed, "rev-parse", "HEAD").stdout.strip()
    w = clone(tmp_path, bare, at=fork)
    for i in range(behind):
        commit(seed, "later%d.txt" % i)
    git(seed, "push", "-q", "origin", "main")
    install_guard(w)
    return bare, seed, w


# --------------------------------------------------------------------------------------------------------------------
# (b) session guard
# --------------------------------------------------------------------------------------------------------------------
def test_session_start_refuses_a_stale_base(tmp_path):
    _, _, w = stale_fixture(tmp_path, behind=12)
    r = run_guard(w, "--session-start")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "STALE BASE" in r.stdout and "behind origin/main by 12 commit(s)" in r.stdout
    assert "REFUSED: --session-start" in r.stdout and "new_session_worktree.sh" in r.stdout


def test_default_mode_reports_the_same_staleness_but_never_refuses(tmp_path):
    _, _, w = stale_fixture(tmp_path, behind=12)
    r = run_guard(w)
    assert r.returncode == 0
    assert "STALE BASE" in r.stdout and "REFUSED" not in r.stdout


def test_behind_is_measured_from_the_merge_base_with_unlanded_local_commits(tmp_path):
    _, _, w = stale_fixture(tmp_path, behind=10)
    for i in range(3):
        commit(w, "mine%d.txt" % i)
    r = run_guard(w, max_behind="50")
    assert "behind origin/main by 10 commit(s); 3 commit(s) here not on origin/main" in r.stdout, r.stdout
    assert "STALE BASE" not in r.stdout
    r = run_guard(w, "--session-start", max_behind="9")
    assert r.returncode == 1 and "behind origin/main by 10" in r.stdout


def test_a_checkout_at_the_tip_passes(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    install_guard(w)
    r = run_guard(w, "--session-start")
    assert r.returncode == 0 and "up to date with origin/main" in r.stdout


def test_a_fresh_worktree_a_few_commits_behind_is_not_refused(tmp_path):
    _, _, w = stale_fixture(tmp_path, behind=3)
    r = run_guard(w, "--session-start", max_behind="200")
    assert r.returncode == 0 and "STALE BASE" not in r.stdout


def test_fetch_failure_warns_and_does_not_refuse(tmp_path):
    _, _, w = stale_fixture(tmp_path, behind=12)
    git(w, "fetch", "-q", "origin", "main")                      # a (stale-by-now) last-fetched ref exists...
    git(w, "remote", "set-url", "origin", str(tmp_path / "gone.git"))  # ...and the next fetch fails
    r = run_guard(w, "--session-start")
    assert r.returncode == 0, r.stdout
    assert "FETCH FAILED" in r.stdout and "REFUSED" not in r.stdout


# --------------------------------------------------------------------------------------------------------------------
# (c) landed gate
# --------------------------------------------------------------------------------------------------------------------
def stub_gh(tmp_path, merged_at=""):
    """A fake `gh` first on PATH so the tests never reach GitHub: `gh pr list ...` prints merged_at (or nothing)."""
    d = tmp_path / "bin"
    d.mkdir(exist_ok=True)
    g = d / "gh"
    g.write_text("#!/bin/sh\n%s\n" % ('echo "%s"' % merged_at if merged_at else "exit 0"))
    g.chmod(0o755)
    return str(d)


def run_landed(w, merged_at="", **env):
    path = stub_gh(Path(w).parent, merged_at) + os.pathsep + os.environ["PATH"]
    return subprocess.run(["bash", str(LANDED), str(w)], capture_output=True, text=True, timeout=60,
                          env=dict(os.environ, PATH=path, **env))


def test_landed_when_head_is_on_origin_main(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    r = run_landed(w)
    assert r.returncode == 0 and r.stdout.startswith("OK")


def test_refuses_an_unpushed_commit_and_names_it(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "W139_2.txt")
    r = run_landed(w)
    assert r.returncode == 1
    assert "REFUSED: 1 commit(s)" in r.stdout and "W139_2.txt" in r.stdout


def test_refuses_a_commit_pushed_to_a_branch_but_not_merged(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    git(w, "checkout", "-q", "-b", "session/x")
    commit(w, "work.txt")
    git(w, "push", "-q", "origin", "session/x")
    r = run_landed(w)
    assert r.returncode == 1 and "work.txt" in r.stdout          # `git branch -r --contains` finds origin/session/x, not origin/main


def test_landed_once_it_reaches_origin_main(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    git(w, "checkout", "-q", "-b", "session/x")
    commit(w, "work.txt")
    git(w, "push", "-q", "origin", "HEAD:main")
    r = run_landed(w)
    assert r.returncode == 0 and r.stdout.startswith("OK")


def test_refuses_on_the_stale_checkout_that_lost_w139_2(tmp_path):
    bare, _, w = stale_fixture(tmp_path, behind=12)
    commit(w, "W142_5.txt")
    r = run_landed(w)
    assert r.returncode == 1 and "W142_5.txt" in r.stdout


def test_fetch_failure_still_refuses_and_says_so(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "work.txt")
    git(w, "remote", "set-url", "origin", str(tmp_path / "gone.git"))
    r = run_landed(w)
    assert r.returncode == 1 and "fetch failed" in r.stdout


def test_override_exits_zero_but_is_loud(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "work.txt")
    r = run_landed(w, PM_SESSION_END_ALLOW_UNLANDED="1")
    assert r.returncode == 0 and "OVERRIDE PM_SESSION_END_ALLOW_UNLANDED=1" in r.stdout


def test_the_generator_refuses_to_write_while_commits_are_unlanded(tmp_path):
    bare, _ = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "work.txt")
    (w / "scripts").mkdir()
    shutil.copy(LANDED, w / "scripts" / "session_landed_check.sh")
    handoff = w / "SESSION_HANDOFF_x.md"
    handoff.write_text("no meta block\n")
    r = subprocess.run([sys.executable, str(GENERATOR), str(handoff)], cwd=str(w), capture_output=True, text=True, timeout=60)
    assert r.returncode != 0
    assert "REFUSED" in r.stdout + r.stderr and "not on origin/main" in r.stdout + r.stderr
    assert "session-meta parsed" not in r.stdout          # it stopped before reading the handoff or touching any nav file
    assert not (w / "04_EXECUTION").exists()


def _land_by_squash(seed, w, n):
    """What the PR flow does: main gets ONE new commit with the branch's net change and a different SHA."""
    git(seed, "fetch", "-q", str(w), "HEAD")
    git(seed, "merge", "--squash", "FETCH_HEAD") if n > 1 else git(seed, "cherry-pick", "--no-commit", "FETCH_HEAD")
    git(seed, "commit", "-q", "-m", "squash (#1)")   # a different message => a different SHA, as a GitHub squash has
    git(seed, "push", "-q", "origin", "main")


def test_a_one_commit_squash_merge_counts_as_landed_via_cherry(tmp_path):
    bare, seed = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "work.txt")
    _land_by_squash(seed, w, 1)
    r = run_landed(w)
    assert r.returncode == 0 and "patch-equivalent" in r.stdout, r.stdout


def test_a_multi_commit_squash_needs_the_merged_pr_proof(tmp_path):
    bare, seed = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "a.txt")
    commit(w, "b.txt")
    _land_by_squash(seed, w, 2)
    assert run_landed(w).returncode == 1                                   # no PR proof: refuse, never guess
    r = run_landed(w, merged_at="2026-12-05T17:00:00Z")
    assert r.returncode == 0 and "was merged at 2026-12-05T17:00:00Z" in r.stdout, r.stdout


def test_an_unmerged_commit_is_not_rescued_by_the_fallbacks(tmp_path):
    bare, seed = make_origin(tmp_path)
    w = clone(tmp_path, bare)
    commit(w, "a.txt")
    commit(w, "b.txt")
    commit(seed, "unrelated.txt")
    git(seed, "push", "-q", "origin", "main")
    r = run_landed(w)
    assert r.returncode == 1 and "REFUSED: 2 commit(s)" in r.stdout
