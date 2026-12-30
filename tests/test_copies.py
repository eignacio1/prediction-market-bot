"""Working copies that cannot pile up (scripts/copies.py, data_store.py). Every test uses the real launcher on throwaway repos: a bare "GitHub",
a main folder with a space in its name, a home folder and a ``gh`` stand-in. SW-12's review, sections 6 and 12, is the list."""
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import copies  # noqa: E402
import data_store as ds  # noqa: E402

GH = """#!/usr/bin/env python3
import json, os, re, sys
a = " ".join(sys.argv[1:])
m = re.search(r"head=[^:]+:(\\S+)", a)
if os.path.exists(os.environ["FAKE"] + "/down"): sys.exit(1)
if m: print(json.dumps(json.load(open(os.environ["FAKE"] + "/prs.json")).get(m.group(1), [])))
else: sys.exit(1)
"""


class World:
    def __init__(self, t: Path, mp):
        self.t, self.main, self.origin, self.home, self.fake = t, t / "proj/Prediction Markets", t / "github.git", t / "home", t / "fake"
        self.data, self.wts = t / "proj/PM-data", t / "proj/PM-worktrees"
        for d in (self.main / "scripts", self.home / ".claude/projects/main", self.fake):
            d.mkdir(parents=True)
        (self.fake / "gh").write_text(GH)
        (self.fake / "gh").chmod(0o755)
        (self.fake / "ps").write_text("#!/bin/sh\ncat \"$FAKE/procs\" 2>/dev/null; exit 0\n")     # no Claude of the test machine's own
        (self.fake / "ps").chmod(0o755)
        self.prs({})
        for k, v in {"PATH": f"{self.fake}:{os.environ['PATH']}", "HOME": self.home, "COPIES_GH": self.fake / "gh", "FAKE": self.fake, "GIT_CONFIG_GLOBAL": self.fake / "gitconfig", "GIT_CONFIG_NOSYSTEM": 1}.items():
            mp.setenv(k, str(v))
        mp.delenv("MAC_DATA_DIR", raising=False)
        (self.fake / "gitconfig").write_text("[user]\n name=t\n email=t@t\n[init]\n defaultBranch=main\n")
        for f in ("copies.py", "data_store.py", "ledger_copy.py", "new_session_worktree.sh", "end_session_worktree.sh"):
            shutil.copy(ROOT / "scripts" / f, self.main / "scripts" / f)
        (self.main / ".gitignore").write_text("logs/\n*.jsonl\n__pycache__/\n.pytest_cache/\n.hypothesis/\nexp_output/PRICE_ARCHIVE/\n")
        (self.main / "code.py").write_text("a = 1\n")
        (self.main / "other.py").write_text("b = 1\n")
        (self.main / "exp_output/PHASE0_SURVEY").mkdir(parents=True)
        (self.main / "exp_output/PHASE0_SURVEY/big.txt").write_text("survey")
        self.sh("git init -q --bare .", self.mk(self.origin))
        self.sh(f"git init -q && git add . && git commit -qm base && git remote add origin '{self.origin}' && git push -q origin main", self.main)

    @staticmethod
    def mk(p):
        p.mkdir(parents=True, exist_ok=True)
        return p

    def sh(self, cmd, cwd, check=True):
        r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
        assert not check or r.returncode == 0, r.stderr
        return r.stdout.strip()

    def prs(self, d):
        (self.fake / "prs.json").write_text(json.dumps({k: [{"state": v}] for k, v in d.items()}))

    def launch(self, slug="w9-1-x"):
        return subprocess.run(["bash", str(self.main / "scripts/new_session_worktree.sh"), slug], capture_output=True, text=True, cwd=self.main)

    def copy(self, slug="w9-1-x"):
        r = self.launch(slug)
        assert r.returncode == 0, r.stderr
        return Path(r.stdout.split("path   : ")[1].splitlines()[0])

    def branch(self, c):
        return self.sh("git rev-parse --abbrev-ref HEAD", c)

    def work(self, c, pr="closed"):
        """A block: one commit, pushed, with a PR."""
        (c / "code.py").write_text("a = 2\n")
        self.sh("git commit -qam work && git push -q -u origin HEAD", c)
        if pr:
            self.prs({**{k: v[0]["state"] for k, v in json.loads((self.fake / "prs.json").read_text()).items()}, self.branch(c): pr})

    def age(self, c, hours=7):
        t = time.time() - hours * 3600
        gd = copies.git_dir(c) if (c / ".git").exists() else None
        for p in list(ds.files_in(c)) + ([gd / "logs/HEAD", gd / "HEAD"] if gd else []):
            os.utime(p, (t, t), follow_symlinks=False)

    def saved(self, c):
        d = self.data / "blocks" / c.name
        return d, json.loads((d / "MANIFEST.json").read_text())

    def transcript(self, folder, hours, kind="cwd", name="s1"):
        at = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() - hours * 3600))
        row = {"cwd": {"type": "user", "cwd": str(folder), "timestamp": at}, "listing": {"type": "user", "cwd": "/x", "toolUseResult": str(folder), "timestamp": at},
               "command": {"type": "assistant", "cwd": "/x", "input": f"cd {folder} && ls", "timestamp": at}}[kind]
        (self.home / f".claude/projects/main/{name}.jsonl").write_text(json.dumps(row) + "\n")


@pytest.fixture
def w(tmp_path, monkeypatch):
    return World(tmp_path, monkeypatch)


# ------------------------------------------------------------------------------------------------ test 1: section 6's sequences, a to f
def test_1a_quiet_but_still_open_session_keeps_its_copy(w):
    c = w.copy()
    w.work(c)
    w.age(c)
    w.transcript(c, 1)
    w.launch("next")
    assert c.exists(), "its session worked in it an hour ago"
    w.transcript(c, 1, "command")
    w.launch("next")
    assert c.exists(), "its session ran a command in it an hour ago"
    w.transcript(c, 1, "listing")
    w.launch("next")
    assert not c.exists(), "a listing that prints the path is not use"


def test_1a_dead_laptop_then_resume_finds_its_own_name_or_nothing(w):
    c = w.copy()
    w.work(c)
    (c / "logs").mkdir()
    (c / "logs/half_done.jsonl").write_text("{}\n")
    w.age(c)
    n = w.copy("other-block")
    assert not c.exists() and n != c and w.saved(c)[0].joinpath("files/logs/half_done.jsonl").exists()


def test_1b_only_copy_of_a_result_in_logs_is_saved(w):
    c = w.copy()
    w.work(c)
    for rel, text in {"logs/result.jsonl": '{"x": 1}\n', "logs/session_end_timer_state": "1", "exp_output/PRICE_ARCHIVE/p.jsonl": "row\n", "notes with space.txt": "n",
                      "__pycache__/a.pyc": "c", "__pycache__/kept.txt": "not a cache"}.items():
        (c / rel).parent.mkdir(parents=True, exist_ok=True)
        (c / rel).write_text(text)
    w.age(c)
    w.launch("next")
    d, man = w.saved(c)
    got = {x["path"]: x for x in man["files"]}
    assert not c.exists() and set(got) == {"logs/result.jsonl", "exp_output/PRICE_ARCHIVE/p.jsonl", "notes with space.txt", "__pycache__/kept.txt"}
    assert all(ds.sha256(d / x["at"]) == x["sha256"] for x in got.values())


def test_2_and_1c_four_launches_at_once_get_four_folders(w):
    ps = [subprocess.Popen(["bash", str(w.main / "scripts/new_session_worktree.sh"), "same-name"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]
    out = [p.communicate(timeout=120) for p in ps]
    assert [p.returncode for p in ps] == [0] * 4, out
    paths = {o[0].split("path   : ")[1].splitlines()[0] for o in out}
    assert len(paths) == 4 and len({w.branch(p) for p in paths}) == 4


def test_1d_unpushed_commit_on_another_branch_is_bundled_and_listed(w):
    c = w.copy()
    w.work(c)
    b = w.branch(c)
    w.sh("git checkout -qb side && echo z > side.py && git add side.py && git commit -qm side", c)
    side = w.sh("git rev-parse HEAD", c)
    w.sh(f"git checkout -q {b}", c)
    w.age(c)
    r = w.launch("next")
    d, man = w.saved(c)
    assert not c.exists() and side in man["commits_not_on_github"] and "1 unpushed commits" in r.stderr
    fresh = w.t / "fresh"
    w.sh(f"git clone -q '{w.origin}' '{fresh}' && cd '{fresh}' && git fetch -q '{d}/parked-1.bundle' '+refs/*:refs/restored/*' && git cat-file -e {side}:side.py", w.t)


def test_1e_stash_made_in_the_copy_is_bundled(w):
    c = w.copy()
    w.work(c)
    (c / "other.py").write_text("stashed = 1\n")
    w.sh("git stash -q", c)
    s = w.sh("git rev-parse 'stash@{0}'", c)
    w.age(c)
    w.launch("next")
    assert not c.exists() and s in w.saved(c)[1]["commits_not_on_github"] and w.sh("git stash list", w.main), "saved, and the shared stash is not dropped"


def test_1f_assume_unchanged_staged_and_deleted_edits_are_saved(w):
    c = w.copy()
    w.work(c)
    w.sh("git update-index --assume-unchanged other.py", c)
    (c / "other.py").write_text("hidden = 1\n")
    (c / "new.py").write_text("staged = 1\n")
    w.sh("git add new.py", c)
    (c / "new.py").write_text("staged = 2\n")
    (c / ".gitignore").unlink()
    assert "other.py" not in w.sh("git status --porcelain", c)
    w.age(c)
    w.launch("next")
    d, man = w.saved(c)
    assert not c.exists() and man["edited"] == ["other.py"] and man["deleted"] == [".gitignore"]
    assert (d / "files/other.py").read_text() == "hidden = 1\n" and (d / "files/new.py").read_text() == "staged = 2\n" and (d / "staged-new.py").read_text() == "staged = 1\n"
    patch = (d / "tracked_edits.patch").read_text()
    assert "+hidden = 1" in patch and "deleted file" in patch and "PHASE0" not in patch


# --------------------------------------------------------------------------------------------------------------------- tests 3 to 8
def test_3_copy_21_is_refused_with_reasons_then_works(w, monkeypatch):
    src = (w.main / "scripts/copies.py").read_text()
    assert "CAP, IDLE_H, NO_PR_H = 20, 6, 72" in src
    made = [w.copy(f"b{i}") for i in range(20)]
    r = w.launch("b21")
    assert r.returncode != 0 and "the cap is 20" in r.stderr and r.stderr.count("in the last 6 h") == 20 and "cd " not in r.stdout
    assert len(list(w.wts.iterdir())) == 20
    w.work(made[3])
    w.age(made[3])
    r = w.launch("b21")
    assert r.returncode == 0 and not made[3].exists()


def test_old_copies_are_neither_counted_nor_touched(w):
    old = w.wts / "20261101T000000Z-old"
    w.sh(f"git worktree add -q -b session/old '{old}' && cd '{old}' && git push -q origin HEAD", w.main)
    w.prs({"session/old": "closed"})
    (old / "data.jsonl").write_text("x")
    w.age(old, 900)
    r = w.launch("next")
    assert "working copies: 1 of 20" in r.stderr and (old / "data.jsonl").exists()
    r = subprocess.run(["bash", str(w.main / "scripts/end_session_worktree.sh"), str(old)], capture_output=True, text=True)
    assert r.returncode != 0 and "exist nowhere in git" in r.stderr and (old / "data.jsonl").exists()


def test_4_next_block_finds_a_retired_copys_data(w):
    c = w.copy()
    w.work(c)
    rel = "exp_output/NEW_STORE/rows.jsonl"
    (c / rel).parent.mkdir(parents=True)
    (c / rel).write_text("a\nb\n")
    want = ds.sha256(c / rel)
    w.age(c)
    n = w.copy("next")
    import session_start as S
    got = dict(S.data_places(f"use {rel} and exp_output/NEW_STORE", n, w.main))
    assert ds.sha256(Path(got[rel])) == want and str(c) not in got[rel] and Path(got["exp_output/NEW_STORE"]).is_dir()


class Remote:
    def __init__(self, d, fail=None, spoil=False):
        self.d, self.fail, self.spoil = d, fail, spoil
        d.mkdir(exist_ok=True)

    def put(self, p):
        if self.fail:
            raise ds.Stop(self.fail)
        shutil.copy(p, self.d / p.name)
        if self.spoil:
            t = self.d / "x"
            t.write_text("wrong")
            with tarfile.open(p) as f:
                names = f.getnames()
            with tarfile.open(self.d / p.name, "w:gz") as f:
                for n in names:
                    f.add(t, arcname=n)

    def fetch(self, name, to):
        return Path(shutil.copy(self.d / name, to / name))


def test_5_failed_upload_loses_nothing_and_stops_only_when_full(w, monkeypatch):
    c = w.copy()
    w.work(c)
    (c / "rows.jsonl").write_text("r" * 5000)
    w.age(c)
    w.launch("next")
    d, _ = w.saved(c)
    (w.data / "upload_on").touch()
    for bad in (Remote(w.t / "r1", fail="network down"), Remote(w.t / "r2", spoil=True)):
        out = ds.upload(w.data, bad)
        assert out["failed"] and out["proven"] == 0 and ds.make_room(w.data, 10**12) == 0 and (d / "files/rows.jsonl").exists()
    (w.data / "upload_on").unlink()
    assert w.launch("still-room").returncode == 0
    s = w.main / "scripts/data_store.py"
    s.write_text(s.read_text().replace("CAP_BYTES = 3_000_000_000", "CAP_BYTES = 1_000"))
    r = w.launch("full")
    assert r.returncode != 0 and "data folder is full" in r.stderr and (d / "files/rows.jsonl").exists()
    s.write_text(s.read_text().replace("CAP_BYTES = 1_000", "CAP_BYTES = 6_000"))
    (w.data / "upload_on").touch()
    good = ds.upload(w.data, Remote(w.t / "r3"))
    assert good["proven"] >= 2 and not good["failed"]
    assert ds.make_room(w.data, 10**12) >= 5000 and not (d / "files/rows.jsonl").exists() and (d / "MANIFEST.json").exists()


def test_a_changed_file_is_not_cleared_on_an_old_proof(w):
    p = w.data / "blocks/b/files/x.jsonl"
    p.parent.mkdir(parents=True)
    p.write_text("one")
    (w.data / "upload_on").touch()
    ds.upload(w.data, Remote(w.t / "r"))
    p.write_text("two")
    assert ds.make_room(w.data, 10**12) == 0 and p.exists()


def test_6_open_pr_unknown_pr_no_pr_and_unpushed_are_never_retired(w):
    c = w.copy()
    w.work(c, "open")
    w.age(c, 500)
    w.launch("n1")
    assert c.exists()
    w.prs({w.branch(c): "closed"})
    (w.fake / "down").touch()
    w.launch("n2")
    assert c.exists(), "GitHub not reachable"
    (w.fake / "down").unlink()
    (c / "code.py").write_text("a = 3\n")
    w.sh("git commit -qam unpushed", c)
    w.age(c, 500)
    w.launch("n3")
    assert c.exists(), "last commit not on GitHub"
    w.sh("git push -q", c)
    w.prs({})
    m = copies.git_dir(c) / copies.MARK
    m.write_text(json.dumps({**json.loads(m.read_text()), "created": time.time() - 80 * 3600}))
    w.age(c, 500)
    r = w.launch("n4")
    assert c.exists() and "NO PR after 80 h: for Earl" in r.stderr


def test_7_closed_not_merged_pr_is_retired_even_after_its_branch_is_deleted(w):
    c = w.copy()
    w.work(c)
    b, sha = w.branch(c), w.sh("git rev-parse HEAD", c)
    w.sh(f"git update-ref refs/pull/7/head {sha} && git update-ref -d refs/heads/{b}", w.origin)
    w.age(c)
    w.launch("next")
    assert not c.exists() and w.saved(c)[1]["commits_not_on_github"] == []


def test_a_stale_tracking_ref_does_not_prove_a_push(w):
    c = w.copy()
    w.work(c)
    w.sh(f"git update-ref -d refs/heads/{w.branch(c)}", w.origin)
    w.age(c)
    w.launch("next")
    assert c.exists(), "origin/<branch> is still here, but GitHub no longer has the commit"


def test_8_nothing_reaches_the_public_repo(w):
    c = w.copy()
    w.work(c)
    before = None
    w.sh("git checkout -qb side && git commit -q --allow-empty -m side && git checkout -q -", c)
    (c / "rows.jsonl").write_text("r")
    before = w.sh("git for-each-ref && git count-objects -v", w.origin)
    w.age(c)
    w.launch("next")
    assert not c.exists() and w.sh("git for-each-ref && git count-objects -v", w.origin) == before and not w.sh("git for-each-ref refs/pm-parked", w.main)
    assert ds.DATA_REPO.endswith("/prediction-market-data") and "prediction-market-bot" not in (ROOT / "scripts/data_store.py").read_text().split('"""', 2)[2]


def test_8_upload_refuses_a_repo_that_is_not_private(w, monkeypatch):
    calls = []

    def fake(*a, **k):
        calls.append(a)
        return subprocess.CompletedProcess(a, 0, b"false\n", b"")
    monkeypatch.setattr(ds, "gh", fake)
    with pytest.raises(ds.Stop, match="private"):
        ds.GitHub().put(w.t / "x.tar.gz")
    assert len(calls) == 1


def test_secrets_are_held_and_sealed_rows_go_in_their_own_pack(w):
    d = w.data / "blocks/b/files"
    for rel, text in {".env": "K=1", "a.txt": "x ghp_" + "a" * 36, "exp_output/sealed/t.jsonl": "s", "ok.jsonl": "o"}.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(text)
    (w.data / "upload_on").touch()
    out = ds.upload(w.data, Remote(w.t / "r"))
    assert sorted(out["held"]) == ["blocks/b/files/.env", "blocks/b/files/a.txt"] and out["proven"] == 2
    assert sorted(p.name.startswith(ds.SEALED) for p in (w.t / "r").iterdir()) == [False, True]


def test_sealed_by_name_goes_in_the_sealed_pack(w):
    d = w.data / "blocks/b/files"
    hidden = ("nhl_settled/a.jsonl", "settled/a.jsonl", "Sealed_x/a.json", "x_settled.jsonl")
    for rel in (*hidden, "logs/arm_orders/orders.jsonl"):
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(rel)
    (w.data / "upload_on").touch()
    assert ds.upload(w.data, Remote(w.t / "r"))["proven"] == 5
    packs = {}
    for p in (w.t / "r").iterdir():
        with tarfile.open(p) as t:
            packs[p.name.startswith(ds.SEALED)] = {n.split("/files/")[1] for n in t.getnames()}
    assert packs == {True: set(hidden), False: {"logs/arm_orders/orders.jsonl"}}


def test_launcher_output_is_what_wave_186_reads(w):
    out = w.launch("w186-1-nfl-playoffs").stdout
    c = out.split("path   : ")[1].splitlines()[0]
    assert f'  cd "{c}"\n' in out and "branch : session/" in out and "✅ Isolated session worktree ready." in out and "(from origin/main)" in out
    assert not (Path(c) / "exp_output/PHASE0_SURVEY").exists() and w.sh("git status --porcelain", c) == ""


def test_seed_copies_and_never_moves_or_replaces(w):
    copy, rel = ds.SEED[1]
    src = w.wts / copy / rel
    src.mkdir(parents=True)
    (src / "a.parquet").write_text("one")
    run = lambda: subprocess.run([sys.executable, str(w.main / "scripts/data_store.py"), "seed"], capture_output=True, text=True)  # noqa: E731
    r = run()
    assert (src / "a.parquet").exists() and (w.data / "store" / rel / "a.parquet").read_text() == "one" and r.stdout.count("MISSING") == 4 and r.returncode == 1
    (src / "a.parquet").write_text("two")
    r = run()
    assert r.returncode == 2 and "nothing replaced" in r.stderr and (w.data / "store" / rel / "a.parquet").read_text() == "one"


def test_get_checks_the_sha256(w, monkeypatch):
    src = w.t / "pack.tar.gz"
    (w.t / "row.csv").write_text("r")
    with tarfile.open(src, "w:gz") as f:
        f.add(w.t / "row.csv", arcname="Prediction Markets/exp_output/S/row.csv")
    good = ds.sha256(w.t / "row.csv")

    def fake(*a, **k):
        shutil.copy(src, Path(a[a.index("-D") + 1]) / "pack.tar.gz")
        return subprocess.CompletedProcess(a, 0, b"", b"")
    monkeypatch.setattr(ds, "gh", fake)
    w.data.mkdir()
    for sha in ("0" * 64, good):
        monkeypatch.setattr(ds, "remote_manifests", lambda d, fetch=True: [{"release": "r", "asset": "pack.tar.gz", "files": [{"path": "Prediction Markets/exp_output/S/row.csv", "size": 1, "sha256": sha}]}])
        if sha != good:
            with pytest.raises(ds.Stop, match="wrong sha256"):
                ds.get("exp_output/S", w.data)
            assert not list((w.data / "store").rglob("row.csv*"))
        else:
            assert (ds.get("exp_output/S", w.data) / "row.csv").read_text() == "r"


def test_half_finished_retire_is_picked_up_again(w, monkeypatch):
    c = w.copy()
    w.work(c)
    for n in ("a.jsonl", "b.jsonl"):
        (c / n).write_text(n)
    w.age(c)
    real, n = copies.move, []

    def dies(*a):
        if n:
            raise OSError("power cut")
        n.append(1)
        real(*a)
    monkeypatch.setattr(copies, "move", dies)
    assert copies.retire_pass(w.main, w.data, w.home)[0][1].startswith("could not be retired")
    monkeypatch.setattr(copies, "move", real)
    assert c.exists() and copies.retire_pass(w.main, w.data, w.home) == [] and not c.exists()
    d, man = w.saved(c)
    assert {x["path"] for x in man["files"] if (d / x["at"]).exists() and ds.sha256(d / x["at"]) == x["sha256"]} == {"a.jsonl", "b.jsonl"}


def test_python_cache_of_a_retired_copy_goes_and_no_other(w):
    c = w.copy()
    w.work(c)
    base = w.home / "Library/Caches/com.apple.python"
    mine, other = base / str(c).lstrip("/"), base / str(w.main).lstrip("/")
    for d in (mine, other):
        d.mkdir(parents=True)
        (d / "x.pyc").write_text("c")
    w.age(c)
    w.launch("next")
    assert not mine.exists() and (other / "x.pyc").exists()


# ----------------------------------------------------------------------------------------------------------------------------- scratch
def _scratch(w, sid, hours, mb=0, files=None):
    d = w.home / f".claude/tmp/claude-501/s/{sid}/scratchpad"
    d.mkdir(parents=True)
    for i in range(mb // 100):
        with (d / f"big{i}.bin").open("wb") as f:
            f.write(sid.encode() + bytes([i]))
            f.truncate(100_000_000)
    for rel, text in (files or {}).items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(text)
    t = time.time() - hours * 3600
    for p in ds.files_in(d):
        os.utime(p, (t, t))
    return d.parent


def test_scratch_past_2_gb_comes_back_under_without_touching_live(w):
    before = _scratch(w, "before", 900, files={"old.txt": "waits for Earl"})
    w.launch("first")
    ended = [_scratch(w, f"ended{i}", 30, mb=700, files={"only.txt": f"unique {i}", "node_modules/m.js": "cache"}) for i in range(3)]
    live = _scratch(w, "live", 0, mb=300, files={"now.txt": "in use"})
    recent = _scratch(w, "recent", 20, files={"r.txt": "ended, idle 20 h"})
    talk = _scratch(w, "talking", 30, files={"t.txt": "quiet files, busy session"})
    w.transcript(talk, 2, "command")
    size = lambda: sum(p.lstat().st_size for d in copies.scratch_dirs(w.home) if d != before for p in ds.files_in(d))  # noqa: E731
    was = size()
    assert was > copies.SCRATCH_CAP
    r = w.launch("next")
    assert r.returncode == 0 and size() < copies.SCRATCH_CAP, r.stderr
    assert not any(d.exists() for d in ended) and all(d.exists() for d in (before, live, recent, talk)) and (live / "scratchpad/now.txt").read_text() == "in use"
    for i in range(3):
        assert (w.data / f"blocks/scratch-ended{i}/files/scratchpad/only.txt").read_text() == f"unique {i}"
        assert not (w.data / f"blocks/scratch-ended{i}/files/scratchpad/node_modules").exists()
    print(f"scratch {was / 1e9:.2f} GB -> {size() / 1e9:.2f} GB")


def test_scratch_of_an_open_but_quiet_session_is_kept(w, monkeypatch):
    w.launch("first")
    a, b = _scratch(w, "aaa", 60, files={"x.txt": "a"}), _scratch(w, "bbb", 60, files={"x.txt": "b"})
    monkeypatch.setattr(copies, "running_claude", lambda: [(4242, time.time() - 90 * 3600)])
    assert copies.live_scratch(w.home, [a, b]) == {a, b}, "a running session that cannot be named protects everything since it started"
    (w.home / ".claude/sessions").mkdir()
    (w.home / ".claude/sessions/4242.json").write_text(json.dumps({"pid": 4242, "sessionId": "sess-1"}))
    (w.home / ".claude/projects/main/sess-1.jsonl").write_text(json.dumps({"timestamp": "2026-01-01T00:00:00Z", "text": f"{a}/scratchpad"}))
    assert copies.live_scratch(w.home, [a, b]) == {a}


def test_a_running_claude_protects_scratch_end_to_end(w):
    w.launch("first")
    d = _scratch(w, "open", 60, files={"x.txt": "a"})
    (w.fake / "procs").write_text("  77 04-00:00:00 /opt/homebrew/bin/claude\n  78 00:01 /Applications/Claude.app/Contents/MacOS/Claude\n")
    assert [p for p, _ in copies.running_claude()] == [77]
    w.launch("n1")
    assert d.exists()
    (w.fake / "procs").unlink()
    w.launch("n2")
    assert not d.exists() and (w.data / "blocks/scratch-open/files/scratchpad/x.txt").exists()


def test_end_script_saves_then_removes_a_copy_of_ours(w):
    c = w.copy()
    w.work(c, None)
    (c / "rows.jsonl").write_text("r")
    r = subprocess.run(["bash", str(w.main / "scripts/end_session_worktree.sh"), str(c)], capture_output=True, text=True)
    assert r.returncode == 0 and not c.exists() and (w.saved(c)[0] / "files/rows.jsonl").exists(), r.stderr


def test_repo_copies_inside_scratch_are_saved_like_any_other(w):
    w.launch("first")
    d = _scratch(w, "ses", 1)
    wt, cl = d / "scratchpad/fin", d / "scratchpad/clone"
    w.sh(f"git worktree add -q --detach '{wt}' && cd '{wt}' && git commit -q --allow-empty -m only-here && git clone -q '{w.origin}' '{cl}' && cd '{cl}' && git commit -q --allow-empty -m clone-only", w.main)
    (wt / "r.jsonl").write_text("r")
    one, two = w.sh("git rev-parse HEAD", wt), w.sh("git rev-parse HEAD", cl)
    copies_slug = copies.slug
    t = time.time() - 30 * 3600
    for p in ds.files_in(d):
        os.utime(p, (t, t))
    assert copies_slug(w.main) == copies_slug(cl)
    r = w.launch("next")
    assert not d.exists(), r.stderr
    got = [json.loads((w.data / f"blocks/scratch-ses--scratchpad-{n}/MANIFEST.json").read_text())["commits_not_on_github"] for n in ("fin", "clone")]
    assert one in got[0] and two in got[1] and (w.data / "blocks/scratch-ses--scratchpad-fin/files/r.jsonl").exists()


def test_no_git_option_goes_through_stdin():
    """GG-2215: git before 2.42 refuses "--not" on rev-list's stdin. CI's git is newer, so only this test sees it."""
    src = (Path(__file__).resolve().parents[1] / "scripts" / "copies.py").read_text()
    assert '["--not"]' not in src
