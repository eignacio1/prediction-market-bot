#!/usr/bin/env python3
"""Working copies on the Mac that cannot pile up (operator 2026-12-29: the project "doesn't need to stack up").

    python3 scripts/copies.py launch <slug> --result FILE   # what new_session_worktree.sh calls
    python3 scripts/copies.py status                        # every counted copy and what holds it
    python3 scripts/copies.py retire <folder>               # save what it holds, then remove it (end_session_worktree.sh)
    python3 scripts/copies.py size                          # the project on this Mac, by part

One named copy per block; a folder never changes owner. At each launch, under one lock:
  1. finished copies are retired: PR merged or closed, last commit on GitHub, nothing touched for 6 hours;
  2. scratch of ended sessions, idle 24 hours, is cleared the same way (cap 2 GB);
  3. at 20 copies, or with the data folder full, the launch stops and names what holds each place.
Retiring moves first and removes second: files git does not hold, edits, unpushed commits and stashes go to the data folder
(scripts/data_store.py) with a sha256 manifest. Then ``git worktree remove``: never --force. If git refuses, it stops and reports.
Only copies this script marked are ever touched. Copies and scratch that were here before it are left alone and not counted.
Stdlib only, Python 3.9 or later.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_store as ds  # noqa: E402

CAP, IDLE_H, NO_PR_H = 20, 6, 72
SCRATCH_CAP, SCRATCH_IDLE_H = 2_000_000_000, 24
MARK = "pm_copy.json"
SPARSE = ["/*", "!/exp_output/PHASE0_SURVEY/", "!/exp_output/EXP-031-MKT-EFF-SURVEY/"]
CACHE_DIRS = {".pytest_cache", ".hypothesis", ".mypy_cache"}
SCRATCH_CACHES = CACHE_DIRS | {".ruff_cache", "node_modules"}
THROWAWAY = {"logs/session_end_timer_state"}
Stop = ds.Stop


def say(x: str) -> None:
    print(x, file=sys.stderr)


def git(cwd, *args, check=True, input=None, env=None) -> str:
    r = subprocess.run(["git", "--no-optional-locks", *args], cwd=cwd, capture_output=True, input=input, env={**os.environ, **(env or {})})
    if check and r.returncode:
        raise Stop(f"git {' '.join(args)[:120]}: {r.stderr.decode(errors='replace').strip()[-300:]}")
    return r.stdout.decode("utf-8", "surrogateescape") if r.returncode == 0 else ""


def git_dir(copy: Path) -> Path:
    return Path(git(copy, "rev-parse", "--path-format=absolute", "--git-dir").strip())


def common_dir(copy: Path) -> Path:
    return Path(git(copy, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())


class Lock:
    """One launch or retire at a time. The kernel drops it when the holder dies, so it cannot go stale (a lock folder can)."""

    def __init__(self, common: Path, wait: int = 600):
        self.p, self.wait = common / "pm_copies.lock", wait

    def __enter__(self):
        self.f, told, end = open(self.p, "a+"), False, time.time() + self.wait
        while True:
            try:
                fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.time() > end:
                    raise Stop(f"another launch has held the lock for {self.wait // 60} minutes ({self.p})")
                if not told:
                    say("another terminal is starting: waiting for it")
                    told = True
                time.sleep(0.2)
        return self

    def __exit__(self, *a):
        self.f.close()


# ----------------------------------------------------------------------------------------------------------- who is still using it
def newest_file(d: Path) -> float:
    t = 0.0
    for p in ds.files_in(d):
        try:
            t = max(t, p.lstat().st_mtime)
        except OSError:
            continue
    return t


def transcripts(home: Path, since: float):
    for p in (home / ".claude/projects").glob("**/*.jsonl"):
        try:
            if p.stat().st_mtime >= since:
                yield p
        except OSError:
            continue


def claude_used(home: Path, folder: str, since: float) -> bool:
    """A session worked in ``folder`` after ``since``. Terminals start in the MAIN folder, so a copy has no transcript folder of its own: read
    the lines themselves. Only the session's own folder (cwd) and its own commands count, not a listing that happens to print the path."""
    want, cut = folder.encode(), datetime.fromtimestamp(since, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S").encode()
    for p in transcripts(home, since):
        with p.open("rb") as f:
            for line in f:
                if want not in line:
                    continue
                at = re.search(rb'"timestamp"\s*:\s*"([^"]{19})', line)
                if at and at.group(1) < cut:
                    continue
                if re.search(rb'"cwd"\s*:\s*"' + re.escape(want), line) or re.search(rb'"type"\s*:\s*"assistant"', line):
                    return True
    return False


def open_in(folder: Path) -> bool:
    """A running process stands in ``folder``."""
    try:
        r = subprocess.run(["lsof", "-a", "-d", "cwd", "-Fn"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return sys.platform == "darwin"                            # on the Mac, not knowing counts as in use
    base = os.path.realpath(folder)
    return any(x[1:] == base or x[1:].startswith(base + "/") for x in r.stdout.splitlines() if x.startswith("n"))


def busy(copy: Path, gd: Path, home: Path, hours: float) -> str:
    since = time.time() - hours * 3600
    if any((gd / n).exists() and (gd / n).stat().st_mtime > since for n in ("logs/HEAD", "HEAD")):
        return f"a git action in the last {hours:g} h"
    if newest_file(copy) > since:
        return f"a file changed in the last {hours:g} h"
    if open_in(copy):
        return "a program is open in it"
    return f"a Claude session used it in the last {hours:g} h" if claude_used(home, str(copy), since) else ""


# ------------------------------------------------------------------------------------------------------------------ GitHub's side
def slug(main: Path) -> str:
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(\.git)?$", git(main, "remote", "get-url", "origin").strip())
    return m.group(1) if m else "eignacio1/prediction-market-bot"


def pr_state(main: Path, branch: str) -> str:
    """'open' | 'closed' (merged or closed) | 'none' | 'unknown'. A wave lands as one PR, so a block's own PR can be closed, not merged."""
    s = slug(main)
    r = ds.gh("api", f"repos/{s}/pulls?state=all&per_page=50&head={s.split('/')[0]}:{branch}", timeout=30)
    try:
        states = [p["state"] for p in json.loads(r.stdout)] if r.returncode == 0 else None
    except (ValueError, KeyError, TypeError):
        states = None
    return "unknown" if states is None else "none" if not states else "open" if "open" in states else "closed"


def github_tips(main: Path) -> list:
    """Every branch and PR head GitHub has NOW. A remote-tracking ref can outlive its branch, so it proves nothing."""
    out = git(main, "ls-remote", "origin", "refs/heads/*", "refs/pull/*/head").splitlines()
    if not out:
        raise Stop("GitHub returned no branches: nothing can be proven")
    return sorted({x.split()[0] for x in out})


def not_on_github(repo: Path, commits: list, tips: list) -> list:
    if not commits:
        return []
    have = git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype)", input="\n".join(tips + commits).encode()).splitlines()
    known = {x.split()[0] for x in have if x.endswith(" commit")}
    want = [c for c in commits if c in known]
    if not want:
        return []
    # "^tip", never "--not": the Mac's git refuses options on stdin (GG-2215)
    return git(repo, "rev-list", "--stdin", input="\n".join(want + ["^" + t for t in tips if t in known]).encode()).split()


# ------------------------------------------------------------------------------------------------------------------- save, then remove
def is_cache(rel: str, dirs=frozenset(CACHE_DIRS)) -> bool:
    parts = rel.split("/")
    return rel in THROWAWAY or bool(dirs & set(parts[:-1])) or ("__pycache__" in parts[:-1] and rel.endswith((".pyc", ".pyo")))


def inspect(copy: Path) -> dict:
    """Everything here that HEAD does not hold, found by comparing the disk with HEAD's own list. git status is not asked: it hides ignored
    files, skip-worktree files and files marked assume-unchanged."""
    head = {}
    for row in git(copy, "ls-tree", "-r", "-z", "HEAD").split("\0"):
        if row:
            meta, rel = row.split("\t", 1)
            head[rel] = meta.split()[::2]
    index, skip = {}, set()
    for row in git(copy, "ls-files", "-s", "-z").split("\0"):
        if row:
            meta, rel = row.split("\t", 1)
            index[rel] = meta.split()[1]
    for row in git(copy, "ls-files", "-v", "-z").split("\0"):
        if row[:1] in ("S", "s"):
            skip.add(row[2:])
    left, regular, changed = [], [], []
    seen = set()
    for p in ds.files_in(copy):
        rel = p.relative_to(copy).as_posix()
        if rel == ".git" or rel.startswith(".git/"):
            continue
        if rel not in head:
            left.append(rel)
            continue
        seen.add(rel)
        mode, blob = head[rel]
        if mode == "120000" or p.is_symlink():
            if not p.is_symlink() or mode != "120000" or hashlib.sha1(b"blob %d\0" % len(os.readlink(p).encode()) + os.readlink(p).encode()).hexdigest() != blob:
                changed.append(rel)
        elif bool(p.stat().st_mode & stat.S_IXUSR) != (mode == "100755"):
            changed.append(rel)
        else:
            regular.append(rel)
    if regular:
        got = git(copy, "hash-object", "--stdin-paths", input="\n".join(regular).encode("utf-8", "surrogateescape")).split()
        if len(got) != len(regular):
            raise Stop("could not compare every file with the last commit")
        changed += [r for r, h in zip(regular, got) if h != head[r][1]]
    gone = [r for r in head if r not in seen and r not in skip]
    staged = {r: h for r, h in index.items() if h != head.get(r, ("", ""))[1]}
    return {"left": left, "changed": sorted(changed), "gone": gone, "staged": staged, "extra_index": [r for r in index if r not in head]}


def move(src: Path, dest: Path, want: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.rename(src, dest)
    except OSError:
        shutil.copy2(src, dest, follow_symlinks=False)
        if ds.sha256(dest) != want:
            dest.unlink()
            raise Stop(f"{src}: the copy does not match; the original stays")
        src.unlink()
    if ds.sha256(dest) != want:
        raise Stop(f"{dest}: sha256 changed while moving")


class Saver:
    """One folder per finished copy. Every file is written into MANIFEST.json before it is moved, so a crash half way loses nothing."""

    def __init__(self, data: Path, name: str, origin: Path):
        self.d = data / "blocks" / name
        self.d.mkdir(parents=True, exist_ok=True)
        self.m = self.d / "MANIFEST.json"
        self.man = json.loads(self.m.read_text()) if self.m.exists() else {"copy": name, "from": str(origin), "files": []}  # ledger-read-ok: our own manifest on a developer machine
        n = 1
        while (self.d / (f"files-{n}" if n > 1 else "files")).exists():
            n += 1
        self.files = f"files-{n}" if n > 1 else "files"

    def note(self, **kw) -> None:
        self.man.update(kw, updated=datetime.now(timezone.utc).isoformat())
        tmp = self.m.with_name("MANIFEST.json.part")
        tmp.write_text(json.dumps(self.man, indent=1))
        os.replace(tmp, self.m)

    def take(self, root: Path, rels: list, kind: str, copy_only: bool = False) -> None:
        rows = [{"path": r, "at": f"{self.files}/{r}", "size": (root / r).lstat().st_size, "sha256": ds.sha256(root / r), "kind": kind} for r in rels]
        self.man["files"] += rows
        self.note()
        for x in rows:
            dest = self.d / x["at"]
            if copy_only:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / x["path"], dest, follow_symlinks=False)
                if ds.sha256(dest) != x["sha256"]:
                    raise Stop(f"{dest}: the copy does not match")
            else:
                move(root / x["path"], dest, x["sha256"])

    def put(self, name: str, content: bytes, kind: str) -> None:
        p, n = self.d / name, 2
        while p.exists():
            p, n = self.d / f"{Path(name).stem}-{n}{Path(name).suffix}", n + 1
        p.write_bytes(content)
        self.man["files"].append({"path": p.name, "at": p.name, "size": len(content), "sha256": ds.sha256(p), "kind": kind})
        self.note()


def commits_here(copy: Path, clone: bool, branch: str) -> list:
    """Every commit this copy's own log has seen, on any branch, plus stashes made in it. A separate clone gives everything it holds."""
    if clone:
        return git(copy, "rev-list", "--all", "--reflog").split()
    log = git_dir(copy) / "logs/HEAD"
    seen = {x for line in (log.read_text(errors="replace").splitlines() if log.exists() else []) for x in line.split()[:2]}  # ledger-read-ok: this copy's git log on a developer machine
    seen.add(git(copy, "rev-parse", "HEAD").strip())
    for row in git(copy, "stash", "list", "--format=%H %P%x09%gs").splitlines():
        ids, title = row.split("\t", 1)
        if set(ids.split()[1:]) & seen or re.search(rf"\bon {re.escape(branch)}:", title, re.I):
            seen.add(ids.split()[0])
    return sorted(x for x in seen if re.fullmatch(r"[0-9a-f]{40}", x) and set(x) != {"0"})


def save_checkout(copy: Path, saver: Saver, tips: list, clone: bool = False) -> dict:
    """7.3 steps 1 to 5: files, edits, unpushed commits and stashes. Afterwards the folder holds only what GitHub holds, plus caches."""
    look = inspect(copy)
    keep = [r for r in look["left"] if not is_cache(r)]
    branch = git(copy, "rev-parse", "--abbrev-ref", "HEAD").strip()
    if keep:
        saver.take(copy, keep, "not in git")
    edits = look["changed"] + look["gone"]
    if look["changed"]:
        saver.take(copy, look["changed"], "edited", copy_only=True)
    if edits:
        idx = saver.d / ".index"
        env = {"GIT_INDEX_FILE": str(idx)}
        git(copy, "read-tree", "HEAD", env=env)
        if look["changed"]:
            git(copy, "update-index", "-z", "--stdin", input="\0".join(look["changed"]).encode("utf-8", "surrogateescape"), env=env)
        if look["gone"]:
            git(copy, "update-index", "--force-remove", "-z", "--stdin", input="\0".join(look["gone"]).encode("utf-8", "surrogateescape"), env=env)
        saver.put("tracked_edits.patch", subprocess.run(["git", "diff", "--cached", "--binary", "HEAD"], cwd=copy, env={**os.environ, **env}, capture_output=True, check=True).stdout, "patch")
        idx.unlink()
    saved = {x["sha256"] for x in saver.man["files"]}
    for rel, blob in look["staged"].items():
        body = subprocess.run(["git", "cat-file", "blob", blob], cwd=copy, capture_output=True).stdout
        if hashlib.sha256(body).hexdigest() not in saved:
            saver.put("staged-" + re.sub(r"[^\w.-]", "_", rel), body, f"staged version of {rel}")
    parked = not_on_github(copy, commits_here(copy, clone, branch), tips)
    if parked:
        base = f"refs/pm-parked/{re.sub(r'[^A-Za-z0-9-]', '-', saver.d.name)}"
        parents = {x for row in git(copy, "rev-list", "--parents", "--no-walk", "--stdin", input="\n".join(parked).encode()).splitlines() for x in row.split()[1:]}
        refs = [f"{base}/{i}" for i, _ in enumerate(c for c in parked if c not in parents)]
        for ref, c in zip(refs, [c for c in parked if c not in parents]):
            git(copy, "update-ref", ref, c)
        have = [x.split()[0] for x in git(copy, "cat-file", "--batch-check=%(objectname) %(objecttype)", input="\n".join(tips).encode()).splitlines() if x.endswith(" commit")]
        bundle = saver.d / f"parked-{len(list(saver.d.glob('parked*.bundle'))) + 1}.bundle"
        try:
            git(copy, "bundle", "create", str(bundle), "--stdin", input="\n".join(refs + ["^" + t for t in have]).encode())
            git(copy, "bundle", "verify", str(bundle))
        finally:
            for r in refs:
                git(copy, "update-ref", "-d", r, check=False)
        saver.man["files"].append({"path": bundle.name, "at": bundle.name, "size": bundle.stat().st_size, "sha256": ds.sha256(bundle), "kind": "commits not on GitHub"})
    saver.note(branch=branch, head=git(copy, "rev-parse", "HEAD").strip(), commits_not_on_github=parked, edited=look["changed"], deleted=look["gone"])
    if look["extra_index"]:
        git(copy, "update-index", "--force-remove", "-z", "--stdin", input="\0".join(look["extra_index"]).encode("utf-8", "surrogateescape"))
    if edits:                                             # saved above; put HEAD's version back so git agrees the copy is clean
        body = "\0".join(edits).encode("utf-8", "surrogateescape")
        git(copy, "update-index", "--no-assume-unchanged", "-z", "--stdin", input=body)
        git(copy, "restore", "--source=HEAD", "--staged", "--worktree", "--pathspec-from-file=-", "--pathspec-file-nul", input=body, env={"GIT_LITERAL_PATHSPECS": "1"})
    elif look["staged"]:
        git(copy, "restore", "--source=HEAD", "--staged", "--pathspec-from-file=-", "--pathspec-file-nul", env={"GIT_LITERAL_PATHSPECS": "1"},
            input="\0".join(r for r in look["staged"] if r not in look["extra_index"]).encode("utf-8", "surrogateescape"))
    again = inspect(copy)
    rest = [r for r in again["left"] if not is_cache(r)] + again["changed"] + again["gone"] + list(again["staged"])
    if rest:
        raise Stop(f"{copy.name}: {len(rest)} item(s) still unsaved, first {rest[0]}; not removed")
    return {"moved": len(keep), "edited": len(edits), "commits": len(parked)}


def weight(copy: Path) -> int:
    look = inspect(copy)
    return sum((copy / r).lstat().st_size for r in look["left"] + look["changed"] if not is_cache(r) and (copy / r).exists())


def fit(data: Path, need: int) -> None:
    if ds.used(data) + need > ds.CAP_BYTES:
        ds.make_room(data, need)
    if ds.used(data) + need > ds.CAP_BYTES:
        raise Stop(f"the data folder has no room for {need / 1e6:.0f} MB more ({ds.used(data) / 1e9:.2f} of {ds.CAP_BYTES / 1e9:.0f} GB): its uploads must be proven first")


def drop_python_cache(copy: Path, home: Path) -> None:
    """macOS keeps compiled Python per folder path and never clears it (5 GB on 12-29). It rebuilds itself."""
    base = home / "Library/Caches/com.apple.python"
    p = base / str(copy).lstrip("/")
    if base in p.parents and p.is_dir() and not p.is_symlink():
        shutil.rmtree(p, ignore_errors=True)


def retire(main: Path, copy: Path, data: Path, home: Path, tips: list) -> dict:
    inside = [w for w in worktrees(main) if copy in w.parents]
    if inside:
        raise Stop(f"another copy lives inside it ({inside[0].name})")
    fit(data, weight(copy))
    got = save_checkout(copy, Saver(data, copy.name, copy), tips)
    git(main, "worktree", "remove", str(copy))
    drop_python_cache(copy, home)
    return got


# ------------------------------------------------------------------------------------------------------------------------- the pool
def worktrees(main: Path) -> list:
    return [Path(x[9:]) for x in git(main, "worktree", "list", "--porcelain").splitlines() if x.startswith("worktree ")]


def marked(main: Path) -> list:
    """[(folder, git dir, mark)] of the copies this script counts: only those made since it exists."""
    out = []
    for m in sorted((common_dir(main) / "worktrees").glob(f"*/{MARK}")):
        folder = Path((m.parent / "gitdir").read_text().strip()).parent  # ledger-read-ok: git's one-line pointer on a developer machine
        if folder.exists():
            out.append((folder, m.parent, json.loads(m.read_text())))  # ledger-read-ok: a one-line mark on a developer machine
    return out


def mark(copy: Path, branch: str) -> None:
    (git_dir(copy) / MARK).write_text(json.dumps({"name": copy.name, "branch": branch, "created": time.time()}))


def holds(main: Path, copy: Path, gd: Path, m: dict, home: Path, tips) -> str:
    """'' when the copy may be retired, else what holds it."""
    why = busy(copy, gd, home, IDLE_H)
    if why:
        return why
    now = git(copy, "rev-parse", "--abbrev-ref", "HEAD").strip()
    states = {pr_state(main, b) for b in {m["branch"], now} - {"HEAD"}}
    if "unknown" in states:
        return "GitHub could not be asked about its PR"
    if "open" in states:
        return "its PR is open"
    if "closed" not in states:
        h = (time.time() - m["created"]) / 3600
        return f"NO PR after {h:.0f} h: for Earl, never automatic" if h >= NO_PR_H else "no PR yet"
    if not_on_github(copy, [git(copy, "rev-parse", "HEAD").strip()], tips()):
        return "its last commit is not on GitHub"
    return ""


def retire_pass(main: Path, data: Path, home: Path) -> list:
    held, cached = [], []

    def tips():
        if not cached:
            cached.append(github_tips(main))
        return cached[0]
    for copy, gd, m in marked(main):
        try:
            why = holds(main, copy, gd, m, home, tips)
            if not why:
                got = retire(main, copy, data, home, tips())
                say(f"retired {copy.name}: {got['moved']} files, {got['edited']} edits and {got['commits']} unpushed commits saved in {data / 'blocks' / copy.name}")
                continue
        except (Stop, OSError, subprocess.SubprocessError, ValueError) as e:
            why = f"could not be retired: {e}"
        held.append((copy.name, why))
    return held


def launch(slug_: str, result: Path) -> int:
    main = ds.main_folder()
    data, home, parent = ds.data_dir(main), Path.home(), main.parent / "PM-worktrees"
    with Lock(common_dir(main)):
        data.mkdir(parents=True, exist_ok=True)
        held = retire_pass(main, data, home)
        try:
            scratch_pass(main, data, home)
        except (Stop, OSError, subprocess.SubprocessError, ValueError) as e:
            say(f"SCRATCH not cleared: {e}")
        if ds.used(data) >= ds.CAP_BYTES:
            ds.upload_once(data)
            ds.make_room(data)
        for x in ds.last_upload(data).get("failed", []):
            say(f"UPLOAD FAILED, nothing was removed: {x}")
        for name, why in held:
            if "Earl" in why or "could not" in why:
                say(f"  {name}: {why}")
        if ds.used(data) >= ds.CAP_BYTES:
            say(f"STOP: the data folder is full ({ds.used(data) / 1e9:.2f} of {ds.CAP_BYTES / 1e9:.0f} GB) and nothing more in it is proven on GitHub. No new copy until its uploads work: {data}")
            return 3
        if len(marked(main)) >= CAP:
            say(f"STOP: {len(marked(main))} working copies, the cap is {CAP}, and none can be retired. What holds each:")
            for name, why in held:
                say(f"  {name}: {why}")
            return 3
        while True:
            stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
            wt, branch = parent / f"{stamp}-{slug_}", f"session/{stamp}-{slug_}"
            if not wt.exists() and not git(main, "rev-parse", "-q", "--verify", f"refs/heads/{branch}", check=False):
                break
            time.sleep(0.5)
        parent.mkdir(parents=True, exist_ok=True)
        print(f"==> Creating isolated worktree\n    path   : {wt}\n    branch : {branch}  (from origin/main)", flush=True)
        git(main, "worktree", "add", "--no-checkout", "-b", branch, str(wt), "origin/main")
        mark(wt, branch)
        git(wt, "sparse-checkout", "set", "--no-cone", *SPARSE)
        git(wt, "checkout", "-q", branch)
        result.write_text(f"{wt}\n{branch}\n")
        say(f"working copies: {len(marked(main))} of {CAP} | data folder {ds.used(data) / 1e9:.2f} of {ds.CAP_BYTES / 1e9:.0f} GB | free disk {shutil.disk_usage(parent).free / 1e9:.1f} GB")
    if (data / "upload_on").exists():                              # the launch does not wait for it; the next one reports a failure
        with (data / "upload.log").open("a") as log:
            subprocess.Popen([sys.executable, str(Path(ds.__file__).resolve()), "upload"], cwd=main, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    return 0


# ----------------------------------------------------------------------------------------------------------------------- scratch
def scratch_dirs(home: Path) -> list:
    """One folder per session: ~/.claude/tmp/claude-<uid>/<group>/<session>."""
    return sorted(p for p in (home / ".claude/tmp").glob("claude-*/*/*") if p.is_dir() and not p.is_symlink())


def running_claude() -> list:
    """Start time of every running Claude Code process: [(pid, epoch)]."""
    r = subprocess.run(["ps", "-axo", "pid=,etime=,command="], capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines():
        m = re.match(r"\s*(\d+)\s+(?:(\d+)-)?(?:(\d+):)?(\d+):(\d+)\s+(.*)", line)
        if m and re.search(r"(^|/)claude(\s|$)", m.group(6)):
            d, h, mi, s = (int(x or 0) for x in m.groups()[1:5])
            out.append((int(m.group(1)), time.time() - (((d * 24 + h) * 60 + mi) * 60 + s)))
    return out


def live_scratch(home: Path, dirs: list) -> set:
    """Scratch of a session that is still open, however long it has been quiet. A running Claude whose session cannot be named protects every
    scratch folder made since it started."""
    procs, named, live = dict(running_claude()), {}, set()
    for p in (home / ".claude/sessions").glob("*.json"):
        try:
            d = json.loads(p.read_text())  # ledger-read-ok: a session marker on a developer machine
            if int(d["pid"]) in procs:
                named[int(d["pid"])] = str(d["sessionId"])
        except (ValueError, KeyError, TypeError, OSError):
            continue
    for pid, sid in named.items():
        hit = {d for d in dirs if d.name == sid}
        for q in (home / ".claude/projects").glob("**/*.jsonl"):
            if sid in str(q):
                with q.open("rb") as f:
                    for line in f:
                        hit |= {d for d in dirs if f"/{d.name}/".encode() in line or f'/{d.name}"'.encode() in line}
        live |= hit
        if hit:
            procs.pop(pid)
    if procs:
        first = min(procs.values()) - 60
        live |= {d for d in dirs if max(getattr(d.stat(), "st_birthtime", d.stat().st_ctime), newest_file(d)) >= first}
    return live


def scratch_pass(main: Path, data: Path, home: Path) -> None:
    base = data / "scratch_before.json"
    dirs = scratch_dirs(home)
    if not base.exists():                                          # the first run: what is here already waits for Earl's own list
        base.write_text(json.dumps(sorted(str(d) for d in dirs)))
        say(f"scratch: {len(dirs)} session folders were here before the cap; they are left alone")
        return
    old = set(json.loads(base.read_text()))  # ledger-read-ok: a short list of folder names on a developer machine
    new = [d for d in dirs if str(d) not in old]
    if not new:
        return
    live, tips = live_scratch(home, new), None
    for d in new:
        if d in live or time.time() - newest_file(d) < SCRATCH_IDLE_H * 3600 or open_in(d) or claude_used(home, str(d), time.time() - SCRATCH_IDLE_H * 3600):
            continue
        try:
            tips = tips or github_tips(main)
            clear_scratch(main, d, data, home, tips)
        except (Stop, OSError, subprocess.SubprocessError) as e:
            say(f"  scratch {d.name}: could not be cleared: {e}")
    size = sum(p.lstat().st_size for d in new if d.exists() for p in ds.files_in(d))
    if size > SCRATCH_CAP:
        say(f"SCRATCH OVER ITS CAP: {size / 1e9:.2f} of {SCRATCH_CAP / 1e9:.0f} GB, all of it from sessions still open or used in the last {SCRATCH_IDLE_H} h")


def scratch_cache(d: Path, rel: str) -> bool:
    """A plain cache: rebuilt or downloaded again by itself. A Python environment is known by its pyvenv.cfg."""
    parts = rel.split("/")
    return is_cache(rel, frozenset(SCRATCH_CACHES)) or any((d.joinpath(*parts[:i]) / "pyvenv.cfg").exists() for i in range(1, len(parts)))


def clear_scratch(main: Path, d: Path, data: Path, home: Path, tips: list) -> None:
    """Same steps as a finished copy. A checkout of our repo inside it gives up only what GitHub lacks; everything else that is not a cache moves."""
    ours, regs = slug(main), set(worktrees(main))
    checkouts = []
    for dp, sub, names in os.walk(d):
        if ".git" in sub + names:
            p = Path(dp)
            reg = p in regs or p.resolve() in {r.resolve() for r in regs}
            if reg or (".git" in sub and slug_of(p) == ours):
                checkouts.append((p, reg))
                sub[:] = []
    held = [p for p, _ in checkouts]
    plain = [r for r in (p.relative_to(d).as_posix() for p in ds.files_in(d) if not any(h in p.parents for h in held)) if not scratch_cache(d, r)]
    fit(data, sum((d / r).lstat().st_size for r in plain) + sum(weight(p) for p in held))
    name, n = f"scratch-{d.name}", 0
    for p, reg in checkouts:
        got = save_checkout(p, Saver(data, f"{name}--{re.sub(r'[^A-Za-z0-9.-]', '-', p.relative_to(d).as_posix())}", p), tips, clone=not reg)
        n += got["moved"] + got["edited"] + got["commits"]
        if reg:
            git(main, "worktree", "remove", str(p))
        else:
            shutil.rmtree(p)
        drop_python_cache(p, home)
    if plain:
        saver = Saver(data, name, d)
        saver.take(d, plain, "scratch")
    rest = [r for r in (p.relative_to(d).as_posix() for p in ds.files_in(d)) if not scratch_cache(d, r)]
    if rest:
        raise Stop(f"{len(rest)} file(s) appeared while it was being cleared; not removed")
    shutil.rmtree(d)
    say(f"cleared scratch {d.name}: {n + len(plain)} items saved in {data / 'blocks'}")


def slug_of(clone: Path) -> str:
    try:
        return slug(clone)
    except Stop:
        return ""


# ------------------------------------------------------------------------------------------------------------------------- reports
def du(p: Path) -> float:
    r = subprocess.run(["du", "-sk", str(p)], capture_output=True, text=True)
    return int(r.stdout.split()[0]) * 1024 / 1e9 if r.stdout.split() else 0.0


def size(main: Path) -> None:
    home, up, data = Path.home(), main.parent, ds.data_dir(main)
    new = {c for c, _, _ in marked(main)}
    old = [p for p in up.glob("PM-worktrees/*") if p not in new] + [p for p in up.iterdir() if re.match(r"(?i)pm[-_]", p.name) and p.name not in ("PM-worktrees", "PM-data")]
    rows = [("main: git history", [main / ".git"]), ("main: price archive", [main / "exp_output/PRICE_ARCHIVE"]),
            ("main: other data", [p for p in (main / "exp_output").glob("*") if p.name != "PRICE_ARCHIVE"] + [main / "logs", main / "data", main / "qualitative_data"]),
            ("main: environments", [main / ".venv", main / ".venv311"]), ("main: copies inside .claude", [main / ".claude/worktrees"]),
            ("working copies, counted", list(new)), ("old copies, waiting for Earl", old), ("data folder", [data]), ("scratch", [home / ".claude/tmp"]),
            ("session history", [home / ".claude/projects"]), ("evidence copy", [home / "PredictionMarketEvidence"]), ("mlb_store", [home / "mlb_store"]),
            ("PMBackup and PMOffloadTmp", [home / "PMBackup", home / "PMOffloadTmp"]), ("Python cache", [home / "Library/Caches/com.apple.python"])]
    total = 0.0
    for name, ps in rows:
        gb = sum(du(p) for p in ps if p.exists())
        total += gb
        print(f"{gb:8.2f} GB  {name}")
    print(f"{total:8.2f} GB  total (the main folder's code and documents add about 0.3)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("launch", "status", "retire", "size"))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--result", type=Path)
    a = ap.parse_args(argv)
    top = ds.main_folder()
    try:
        if a.cmd == "launch":
            return launch(a.arg or "session", a.result)
        if a.cmd == "size":
            size(top)
        elif a.cmd == "status":
            tips = []
            for copy, gd, m in marked(top):
                tips = tips or github_tips(top)
                print(f"{copy.name}: {holds(top, copy, gd, m, Path.home(), lambda: tips) or 'can be retired at the next launch'}")
            print(f"{len(marked(top))} of {CAP} counted copies")
        else:
            copy = Path(a.arg).resolve()
            if copy not in {c.resolve() for c, _, _ in marked(top)}:
                raise Stop(f"{copy.name} was here before the storage rules (or is not a working copy): it waits for Earl's list")
            with Lock(common_dir(top)):
                tips = github_tips(top)
                if not_on_github(copy, [git(copy, "rev-parse", "HEAD").strip()], tips):
                    raise Stop("its last commit is not on GitHub: push it first")
                got = retire(top, copy, ds.data_dir(top), Path.home(), tips)
            print(f"Removed worktree: {copy}\n  saved first: {got['moved']} files, {got['edited']} edits, {got['commits']} unpushed commits -> {ds.data_dir(top) / 'blocks' / copy.name}")
    except Stop as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
