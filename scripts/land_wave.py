#!/usr/bin/env python3
"""land_wave.py — build one integration PR from a wave's PRs (WINDOW_RULES 6, W170.6). It never merges to main.

    python3 scripts/land_wave.py 848 849 850              # worktree, merge, checks, push, open the PR
    python3 scripts/land_wave.py --no-push --base <sha> 848 849    # replay: local branch only

Three-way merges it does itself (git's `merge=union` is not trusted: it keeps a stale and a new line silently):
  - append-only logs: both sides' new lines, in order; a clash that rewrites or removes an existing line is a STOP;
  - nav files (PLAN / TODO_NEXT / MEMORY_BANK): both sides kept, markers removed;
  - gap log + archive: by entry id; the same entry changed two ways is a STOP; then retire once, arm index, id check;
  - box_tasks.py TASKS, RUNTIME_REGISTRY.toml components, deploy/*.env + env.template: by key; the same key two ways is a STOP;
  - a new GG id used by two PRs: the later PR's added lines are renumbered and reported.
Anything else that conflicts is a STOP. A STOP (exit 2) leaves the worktree as it is, with nothing pushed.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copies  # noqa: E402

try:
    import tomllib
except ModuleNotFoundError:  # python < 3.11
    import tomli as tomllib  # type: ignore

THESES = "12_EXPLORATORY/research_desk/theses.toml"
GAP_LOG = "03_DECISIONS/GOVERNANCE_GAP_LOG.md"
GAP_ARCHIVE = "03_DECISIONS/GOVERNANCE_GAP_LOG_ARCHIVE.md"
ARM_INDEX = "03_DECISIONS/GOVERNANCE_GAP_ARM_INDEX.md"
LOGS = {"03_DECISIONS/DECISION_LOG/DECISION_LOG.md", "04_EXECUTION/SESSION_CLAIMS.md", "04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md",
        "02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md"}  # the registry: added rows from both sides stay; an edited row in a conflict stops (SW-12)
NAV = {"04_EXECUTION/PLAN.md", "04_EXECUTION/TODO_NEXT.md", "11_MEMORY_HANDOFF/MEMORY_BANK.md"}
BOX_TASKS = "scripts/box_tasks.py"
REGISTRY = "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml"
ENV_RE = re.compile(r"^deploy/(?:[^/]+\.env|env\.template)$")
ASSETS = "02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml"
# Written from the code: either side is taken at a clash and the scripts below rewrite them at the end.
GENERATED = {"02_ARCHITECTURE_DESIGN/ASSET_BOARD.md": ("scripts/asset_board.py", "--write"), "02_ARCHITECTURE_DESIGN/CONNECTION_MAP.md": ("scripts/connection_map.py", "--write"),
             "02_ARCHITECTURE_DESIGN/CONNECTION_MAP.json": ("scripts/connection_map.py", "--write"), "02_ARCHITECTURE_DESIGN/RUNNING_INVENTORY.json": None}
MARKER = 41  # longer than any marker-like text a document quotes


class Stop(Exception):
    pass


def run(cwd, *args, check=True, input=None, env=None) -> subprocess.CompletedProcess:
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, input=input, env=env)
    if check and r.returncode:
        raise Stop(f"`{' '.join(args)}` failed: {(r.stderr or r.stdout).strip()}")
    return r


def git(cwd, *args, **kw) -> str:
    return run(cwd, "git", "-c", "core.quotepath=off", *args, **kw).stdout


def show(cwd, ref, path) -> str | None:
    r = run(cwd, "git", "show", f"{ref}:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


# ---------------------------------------------------------------- text three-way

def merge_file(ours: str, base: str, theirs: str) -> tuple[str, int]:
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for name, text in (("ours", ours), ("base", base), ("theirs", theirs)):
            p = Path(d, name)
            p.write_text(text)
            paths.append(str(p))
        r = subprocess.run(["git", "merge-file", "-p", "--diff3", f"--marker-size={MARKER}", *paths],
                           capture_output=True, text=True)
    if r.returncode < 0 or r.returncode > 127:
        raise Stop(f"git merge-file failed: {r.stderr.strip()}")
    return r.stdout, r.returncode


def merge_both(path: str, ours: str, base: str, theirs: str, allow_edits: bool) -> str:
    """Keep both sides of every conflict hunk. In a log (allow_edits False) every base line must survive on both sides."""
    ours, base, theirs = (t if not t or t.endswith("\n") else t + "\n" for t in (ours, base, theirs))
    merged, _ = merge_file(ours, base, theirs)
    out, hunk, part = [], None, None
    for line in merged.splitlines(keepends=True):
        if line.startswith("<" * MARKER):
            hunk, part = {"o": [], "b": [], "t": []}, "o"
        elif hunk is not None and line.startswith("|" * MARKER):
            part = "b"
        elif hunk is not None and line.rstrip("\n") == "=" * MARKER:
            part = "t"
        elif hunk is not None and line.startswith(">" * MARKER):
            o, b, t = hunk["o"], hunk["b"], hunk["t"]
            if not allow_edits:
                stamp = "**Last reviewed:**"             # each block rewrites this one line; the first PR's stays (Wave 182)
                if any(x.startswith(stamp) for x in b) and any(x.startswith(stamp) for x in o):
                    b, t = [x for x in b if not x.startswith(stamp)], [x for x in t if not x.startswith(stamp)]
                lost = [x for x in b if x.strip() and (x not in o or x not in t)]
                if lost:
                    raise Stop(f"{path}: an existing line of an append-only file was edited: {lost[0].strip()[:120]!r}")
            have = set(o)
            out += o + [x for x in t if not x.strip() or (x not in have and x not in b)]
            hunk = None
        elif hunk is not None:
            hunk[part].append(line)
        else:
            out.append(line)
    return "".join(out)


# ---------------------------------------------------------------- keyed three-way

def merge_keyed(label: str, base: dict, ours: dict, theirs: dict, norm=str.rstrip) -> tuple[dict, list[str], list[str]]:
    """Three-way by key. Returns (merged in ours order + theirs' additions, keys taken from theirs, clashing keys)."""
    n = lambda v: None if v is None else norm(v)
    merged, taken, clash = {}, [], []
    for k in list(ours) + [k for k in theirs if k not in ours]:
        b, o, t = base.get(k), ours.get(k), theirs.get(k)
        if n(o) == n(t) or n(t) == n(b):
            v = o
        elif n(o) == n(b):
            v = t
            taken.append(k)
        else:
            clash.append(f"{label}: {k} changed two ways")
            v = o
        if v is not None:
            merged[k] = v
    return merged, taken, clash


def split_box_tasks(text: str) -> tuple[str, str, dict[str, str]]:
    """(head up to and including `TASKS... = {`, tail from the closing brace, {key: source chunk incl. leading comments})."""
    lines = text.splitlines(keepends=True)
    for node in ast.parse(text).body:
        target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
        if getattr(target, "id", None) == "TASKS" and isinstance(node.value, ast.Dict):
            d = node.value
            break
    else:
        raise Stop(f"{BOX_TASKS}: no TASKS dict literal")
    start, chunks = d.lineno, {}
    for key, value in zip(d.keys, d.values):
        if not isinstance(key, ast.Constant) or key.lineno <= start or key.value in chunks:
            raise Stop(f"{BOX_TASKS}: TASKS has a computed, repeated or same-line key near line {value.lineno}")
        end = value.end_lineno
        while end < d.end_lineno - 1 and lines[end].lstrip().startswith(")"):  # ast leaves closing parens out
            end += 1
        chunks[key.value] = "".join(lines[start:end])
        start = end
    close = d.end_lineno - 1
    # comments after the last entry belong to the tail
    return "".join(lines[:d.lineno]), "".join(lines[start:close]) + "".join(lines[close:]), chunks


def split_registry(text: str) -> tuple[str, str, dict[str, str]]:
    parts = re.split(r"(?m)^(?=\[\[component\]\])", text)
    chunks = {}
    for p in parts[1:]:
        m = re.search(r'(?m)^key\s*=\s*(.+)$', p)
        if not m or m.group(1) in chunks or re.search(r"(?m)^\[(?!\[component\]\])", p):
            raise Stop(f"{REGISTRY}: component without a unique key, or another table between components")
        chunks[m.group(1)] = p.rstrip("\n") + "\n\n"
    return parts[0], "", chunks


def split_assets(text: str) -> tuple[str, str, dict[str, str]]:
    """The board's [[built]] rows, keyed by id (Wave 183: two blocks each added one). Everything before them is the head."""
    parts = re.split(r"(?m)^(?=\[\[built\]\])", text)
    chunks = {}
    for p in parts[1:]:
        m = re.search(r'(?m)^id\s*=\s*(.+)$', p)
        if not m or m.group(1) in chunks or re.search(r"(?m)^\[(?!\[built\]\])", p):
            raise Stop(f"{ASSETS}: a built row without a unique id, or another table between rows")
        chunks[m.group(1)] = p.rstrip("\n") + "\n\n"
    return parts[0], "", chunks


def split_theses(text: str) -> tuple[str, str, dict[str, str]]:
    """The research desk's theses, keyed by id (SW-12: five blocks each added one and every pair conflicted)."""
    parts = re.split(r"(?m)^(?=\[\[thesis\]\])", text)
    chunks = {}
    for p in parts[1:]:
        m = re.search(r'(?m)^id\s*=\s*(.+)$', p)
        if not m or m.group(1) in chunks or re.search(r"(?m)^\[(?!\[thesis\]\])", p):
            raise Stop(f"{THESES}: thesis without a unique id, or another table between theses")
        chunks[m.group(1)] = p.rstrip("\n") + "\n\n"
    return parts[0], "", chunks


def split_env(text: str) -> tuple[str, str, dict[str, str]]:
    chunks, pending = {}, []
    for line in text.splitlines(keepends=True):
        line = line if line.endswith("\n") else line + "\n"
        m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)=", line)
        if not m:
            pending.append(line)
            continue
        if m.group(1) in chunks:
            raise Stop(f"env file sets {m.group(1)} twice")
        chunks[m.group(1)] = "".join(pending) + line
        pending = []
    return "", "".join(pending), chunks


def merge_structured(path: str, split, base: str, ours: str, theirs: str) -> tuple[str, list[str]]:
    b, o, t = split(base), split(ours), split(theirs)
    skeleton = []
    for i, part in enumerate(("head", "tail")):
        text, n = merge_file(o[i], b[i], t[i])
        if n:
            raise Stop(f"{path}: conflict outside the keyed entries ({part})")
        skeleton.append(text)
    norm = str.strip if split is not split_env else (lambda v: v.strip().splitlines()[-1])
    chunks, taken, clash = merge_keyed(path, b[2], o[2], t[2], norm)
    if clash:
        raise Stop("; ".join(clash))
    text = skeleton[0] + "".join(chunks.values()) + skeleton[1]
    if split in (split_registry, split_theses):
        text = text.rstrip("\n") + "\n"
        tomllib.loads(text)
    elif split is split_box_tasks:
        ast.parse(text)
    added = [k for k in t[2] if k not in o[2] and k in chunks]
    return text, sorted(set(taken + added))


def splitter_for(path: str):
    if path == BOX_TASKS:
        return split_box_tasks
    if path == REGISTRY:
        return split_registry
    if path == THESES:
        return split_theses
    if path == ASSETS:
        return split_assets
    return split_env if ENV_RE.match(path) else None


# ---------------------------------------------------------------- gap log

HEADER_RE = re.compile(r"(?m)^### (GG-\d+) — (.*)$")


def gap_state(wt, ref) -> tuple[dict, dict]:
    """({file: preamble}, {id: location + '\\0' + entry block}) across the live log and the archive."""
    pre, entries = {}, {}
    for loc, path in (("L", GAP_LOG), ("A", GAP_ARCHIVE)):
        text = show(wt, ref, path) or ""
        heads = list(HEADER_RE.finditer(text))
        pre[loc] = text[: heads[0].start()] if heads else text
        for i, m in enumerate(heads):
            block = text[m.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            if m.group(1) in entries:
                raise Stop(f"{ref}: {m.group(1)} appears twice in the gap log / archive")
            entries[m.group(1)] = f"{loc}\0{block}"
    return pre, entries


def merge_gaps(wt, base_ref, theirs_ref) -> tuple[str, str, list[str]]:
    (bp, b), (op, o), (tp, t) = (gap_state(wt, r) for r in (base_ref, "HEAD", theirs_ref))
    merged, taken, clash = merge_keyed("gap log", b, o, t)
    if clash:
        raise Stop("; ".join(clash))
    texts = {}
    for loc in ("L", "A"):
        pre, n = merge_file(op[loc], bp[loc], tp[loc])
        if n:
            raise Stop(f"gap log: conflicting preamble edits ({loc})")
        blocks = [v.split("\0", 1)[1] for v in merged.values() if v[0] == loc]
        # an entry that was last in its file has no blank line after it
        blocks = [x if x.endswith("\n\n") else x.rstrip("\n") + "\n\n" for x in blocks[:-1]] + blocks[-1:]
        texts[loc] = pre + "".join(blocks)
    return texts["L"], texts["A"], sorted(set(taken + [k for k in t if k not in o]))


# ---------------------------------------------------------------- new-id collisions

def gap_titles(wt, ref) -> dict[str, str]:
    out = {}
    for path in (GAP_LOG, GAP_ARCHIVE):
        out.update({m.group(1): m.group(2).strip() for m in HEADER_RE.finditer(show(wt, ref, path) or "")})
    return out


def renumber_text(text: str, old_lines: set[str], mapping: dict[int, int]) -> str:
    def sub(m):
        nums = m.group(0)[3:]
        return "GG-" + re.sub(r"\d+", lambda n: str(mapping.get(int(n.group()), int(n.group()))), nums)
    # also covers the shorthand "GG-2162 / 2163"
    pat = re.compile(r"GG-\d+(?:\s*/\s*\d{3,}\b)*")
    return "".join(l if l in old_lines else pat.sub(sub, l) for l in text.splitlines(keepends=True))


def renumber(wt, head: str, mb: str, mapping: dict[int, int]) -> str:
    """A commit on top of `head` whose ADDED lines use the new ids (plumbing only: no checkout touched)."""
    changed = git(wt, "diff", "--name-only", "--no-renames", "--diff-filter=AM", mb, head).split("\n")
    with tempfile.TemporaryDirectory() as d:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(d, "index"))}
        git(wt, "read-tree", head, env=env)
        for path in filter(None, changed):
            raw = subprocess.run(["git", "show", f"{head}:{path}"], cwd=wt, capture_output=True).stdout
            try:
                text = raw.decode()
            except UnicodeDecodeError:
                continue
            new = renumber_text(text, set((show(wt, mb, path) or "").splitlines(keepends=True)), mapping)
            if new != text:
                blob = git(wt, "hash-object", "-w", "--stdin", input=new).strip()
                mode = git(wt, "ls-tree", head, "--", path).split()[0]
                git(wt, "update-index", "--cacheinfo", f"{mode},{blob},{path}", env=env)
        tree = git(wt, "write-tree", env=env).strip()
    msg = "land_wave: renumber " + ", ".join(f"GG-{a} -> GG-{b}" for a, b in mapping.items())
    return git(wt, "commit-tree", tree, "-p", head, "-m", msg).strip()


# ---------------------------------------------------------------- merging one head

class Landing:
    def __init__(self, wt: Path, max_gg: int):
        self.wt, self.next_gg = wt, max_gg + 1
        self.merges, self.resolutions, self.renumbers = [], [], []
        self.gaps_touched = False

    def collisions(self, head: str, mb: str) -> dict[int, int]:
        known, ours, theirs = gap_titles(self.wt, mb), gap_titles(self.wt, "HEAD"), gap_titles(self.wt, head)
        mapping = {}
        for gid, title in theirs.items():
            if gid not in known and gid in ours and ours[gid] != title:
                mapping[int(gid[3:])] = self.next_gg
                self.next_gg += 1
        return mapping

    def merge(self, label: str, head: str, may_renumber: bool = True):
        wt = self.wt
        if run(wt, "git", "merge-base", "--is-ancestor", head, "HEAD", check=False).returncode == 0:
            self.merges.append(f"{label} ({head[:9]}): already contained, nothing to merge")
            return
        mb = git(wt, "merge-base", "HEAD", head).strip()
        mapping = self.collisions(head, mb)
        target = head
        if mapping:
            if not may_renumber:  # ids on main are published; never rewrite them
                raise Stop(f"{label} took the same new gap id(s) while this ran: "
                           + ", ".join(f"GG-{a}" for a in mapping) + "; remove the worktree and branch, then rerun")
            names = git(wt, "diff", "--name-only", "--diff-filter=A", mb, head).split("\n")
            self.renumbers += [f"{label}: file name still carries GG-{a} (not renamed): {n}"
                               for a in mapping for n in names if re.search(rf"GG[-_]?{a}(?!\d)", n, re.I)]
            target = renumber(wt, head, mb, mapping)
            self.renumbers += [f"{label}: new GG-{a} already taken -> renumbered GG-{b}" for a, b in mapping.items()]
        changed = lambda ref: set(filter(None, git(wt, "diff", "--name-only", "--no-renames", mb, ref).split("\n")))
        ours_changed, theirs_changed = changed("HEAD"), changed(target)
        both = ours_changed & theirs_changed
        gap_files = {GAP_LOG, GAP_ARCHIVE}
        merged_files: dict[str, str] = {}
        stops = []
        # Computed from the three committed versions BEFORE git merges: a clean git merge can still hold a duplicate key.
        for path in sorted(both - gap_files - {ARM_INDEX}):
            split = splitter_for(path)
            if not (split or path in LOGS or path in NAV):
                continue
            b, o, t = (show(wt, r, path) for r in (mb, "HEAD", target))
            if o is None or t is None:
                stops.append(f"{path}: deleted on one side, changed on the other")
                continue
            try:
                if split:
                    merged_files[path], keys = merge_structured(path, split, b or split_empty(path), o, t)
                    self.resolutions.append(f"{label}: {path} merged by key (from this PR: {', '.join(keys) or 'none'})")
                else:
                    merged_files[path] = merge_both(path, o, b or "", t, allow_edits=path in NAV)
                    self.resolutions.append(f"{label}: {path} both sides kept")
            except (Stop, SyntaxError, ValueError) as e:
                stops.append(str(e) if isinstance(e, Stop) else f"{path}: the merged or an input file does not parse: {e}")
        gaps = None
        if theirs_changed & gap_files:
            self.gaps_touched = True
            try:
                gaps = merge_gaps(wt, mb, target)
                self.resolutions.append(f"{label}: gap log merged by id (from this PR: {', '.join(gaps[2]) or 'none'})")
            except Stop as e:
                stops.append(str(e))

        r = run(wt, "git", "merge", "--no-ff", "--no-commit", target, check=False)
        unmerged = set(filter(None, git(wt, "diff", "--name-only", "--diff-filter=U").split("\n")))
        if r.returncode and not unmerged:
            stops.append(f"git merge failed: {(r.stderr or r.stdout).strip()}")
        handled = set(merged_files) | gap_files | {ARM_INDEX} | set(GENERATED)
        stops += [f"{p}: conflict in a file with no safe merge rule" for p in sorted(unmerged - handled)]
        if stops:
            raise Stop(f"{label}:\n  " + "\n  ".join(stops))
        if gaps:
            merged_files[GAP_LOG], merged_files[GAP_ARCHIVE] = gaps[0], gaps[1]
        for path, text in merged_files.items():
            Path(wt, path).write_text(text)
            git(wt, "add", "--", path)
        if ARM_INDEX in unmerged:  # regenerated at the end
            git(wt, "checkout", "--ours", "--", ARM_INDEX)
            git(wt, "add", "--", ARM_INDEX)
        for path in sorted(unmerged & set(GENERATED)):
            git(wt, "checkout", "--ours", "--", path)
            git(wt, "add", "--", path)
        leftover = git(wt, "diff", "--name-only", "--diff-filter=U").strip()
        if leftover:
            raise Stop(f"{label}: still unmerged: {leftover}")
        git(wt, "commit", "--no-edit", "-m", f"land_wave: merge {label} ({head[:9]})")
        self.merges.append(f"{label} ({head[:9]})")

    def finish_gaps(self):
        if not self.gaps_touched:
            return
        wt = self.wt
        retire = Path(wt, "scripts/retire_resolved_gaps.py")
        out = run(wt, sys.executable, str(retire), "--src", GAP_LOG, "--archive", GAP_ARCHIVE, "--apply",
                  "--out-src", GAP_LOG, "--out-archive", GAP_ARCHIVE).stdout
        moved = re.search(r"WOULD move: (\d+)", out)
        self.resolutions.append(f"retire step run once: {moved.group(1) if moved else '?'} entries moved")
        run(wt, sys.executable, "scripts/generate_gap_arm_index.py")
        r = run(wt, sys.executable, "scripts/lib/gg_id_uniqueness_check.py", check=False)
        if r.returncode:
            raise Stop("gap id uniqueness check failed:\n" + r.stdout)
        opened = len(re.findall(r"(?m)^\*\*Status:\*\* OPEN\b", Path(wt, GAP_LOG).read_text()))  # ledger-read-ok: the committed markdown gap log, not a ledger
        self.resolutions.append(f"arm index regenerated; ids unique; OPEN gaps: {opened}")
        for cmd in sorted({c for c in GENERATED.values() if c and Path(wt, c[0]).is_file()}):
            run(wt, sys.executable, *cmd)
        git(wt, "add", "--", GAP_LOG, GAP_ARCHIVE, ARM_INDEX, *(p for p in GENERATED if Path(wt, p).is_file()))
        if git(wt, "diff", "--cached", "--name-only").strip():
            git(wt, "commit", "-m", "land_wave: retire resolved gaps once, regenerate arm index")


def split_empty(path: str) -> str:
    if path == BOX_TASKS:
        return "TASKS = {\n}\n"
    return ""


def marker_files(wt, base: str) -> list[str]:
    bad = []
    for path in filter(None, git(wt, "diff", "--name-only", "--diff-filter=AM", base, "HEAD").split("\n")):
        added = git(wt, "diff", "-U0", base, "HEAD", "--", path)
        if re.search(r"(?m)^\+(<{7}|>{7}|\|{7})( |$)", added):
            bad.append(path)
    return bad


# ---------------------------------------------------------------- main

def resolve_head(repo, arg: str, allow_closed: bool) -> tuple[str, str, str]:
    """(label, sha, text used to find the wave number) for a PR number or a git ref."""
    if not arg.isdigit():
        return arg, git(repo, "rev-parse", "--verify", f"{arg}^{{commit}}").strip(), arg
    # REST, not `gh pr view` (GraphQL is unavailable from some sessions; SW-11 hit it on the first real run, 12-22)
    raw = json.loads(run(repo, "gh", "api", f"repos/{{owner}}/{{repo}}/pulls/{arg}").stdout)
    info = {"state": raw["state"].upper(), "title": raw["title"], "headRefName": raw["head"]["ref"], "headRefOid": raw["head"]["sha"]}
    if info["state"] != "OPEN" and not allow_closed:
        raise Stop(f"PR #{arg} is {info['state']}; only open PRs are landed (--no-push allows a replay)")
    git(repo, "fetch", "-q", "origin", f"pull/{arg}/head")
    sha = git(repo, "rev-parse", "FETCH_HEAD").strip()
    if sha != info["headRefOid"]:
        raise Stop(f"PR #{arg}: fetched {sha[:9]} but GitHub reports head {info['headRefOid'][:9]}; retry")
    return f"#{arg}", sha, f"{info['title']} {info['headRefName']}"


def prepush(wt, base: str) -> tuple[bool, list[str]]:
    r = subprocess.run([sys.executable, "scripts/prepush_check.py", "--base", base], cwd=wt, capture_output=True, text=True)
    out = r.stdout + r.stderr
    log = Path(git(wt, "rev-parse", "--absolute-git-dir").strip(), "land_wave_prepush.log")
    log.write_text(out)
    lines = out.splitlines()
    # every verdict line, plus the 6-space detail lines prepush prints under a failure
    keep = [l for l in lines if re.match(r"(FAIL|PRE-EXISTING|ENV-SKIP|prepush_check:|note:|Traceback| {6}\S)", l)]
    print(f"--- prepush_check (exit {r.returncode}; full output: {log}) ---")
    print("\n".join(keep or lines))
    return r.returncode == 0, keep or lines[-20:]


def pr_body(land: Landing, clean: bool, lines: list[str]) -> str:
    section = lambda title, rows: f"## {title}\n" + ("\n".join(f"- {r}" for r in rows) or "- none") + "\n\n"
    text = (section("Merged, in order", land.merges) + section("Resolutions", land.resolutions)
            + section("Renumbered gap ids", land.renumbers)
            + f"## prepush_check: {'CLEAN' if clean else 'FIX FIRST'}\n```\n" + "\n".join(lines) + "\n```\n"
            + "\nBuilt by scripts/land_wave.py. It never merges to main.\n\n🤖 Generated with Claude Code\n")
    return text if len(text) < 60000 else text[:59000] + "\n\n(truncated: see land_wave_prepush.log)\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prs", nargs="+", help="PR numbers (or git refs), merged in this order")
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--wave", help="wave number; default: the single W<n> named by the PRs")
    ap.add_argument("--worktree", type=Path, help="default: ../PM-worktrees/<branch>")
    ap.add_argument("--branch", help="default: w<wave>-land-all")
    ap.add_argument("--no-push", action="store_true", help="local branch only: no push, no PR")
    ap.add_argument("--no-prepush", action="store_true", help="tests only; requires --no-push")
    a = ap.parse_args(argv)
    if a.no_prepush and not a.no_push:
        ap.error("--no-prepush requires --no-push")
    repo = a.repo.resolve()
    wt = None
    try:
        if run(repo, "git", "remote", "get-url", "origin", check=False).returncode == 0:
            git(repo, "fetch", "-q", "origin")
        heads = [resolve_head(repo, p, allow_closed=a.no_push) for p in a.prs]
        wave = a.wave
        if not wave:
            found = [set(re.findall(r"(?i)\bw(\d{2,4})(?![0-9])", h[2])) for h in heads]
            waves = set().union(*found)
            if len(waves) != 1:
                raise Stop(f"cannot tell the wave from the PRs (found {sorted(waves)}); pass --wave")
            wave = waves.pop()
        branch = a.branch or f"w{wave}-land-all"
        base = git(repo, "rev-parse", "--verify", f"{a.base}^{{commit}}").strip()
        common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent
        wt = (a.worktree or common.parent / "PM-worktrees" / branch).resolve()
        if wt.exists() or run(repo, "git", "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False).returncode == 0:
            raise Stop(f"branch {branch} or worktree {wt} already exists; look at it, then remove it or pass --branch")
        if not a.no_push and git(repo, "ls-remote", "--heads", "origin", branch).strip():
            raise Stop(f"origin already has {branch}; pass --branch")
        git(repo, "worktree", "add", "-q", "-b", branch, str(wt), base)
        copies.mark(wt, branch)                 # a landing copy counts and is retired like any other (scripts/copies.py)

        ids = [int(g[3:]) for ref in [base] + [h[1] for h in heads] for g in gap_titles(wt, ref)]
        land = Landing(wt, max(ids, default=0))
        for label, sha, _ in heads:
            land.merge(label, sha)
        if not a.no_push:  # W119: main moves while a wave lands
            git(wt, "fetch", "-q", "origin", "main")
            moved = git(wt, "rev-parse", "FETCH_HEAD").strip()
            land.merge("origin/main", moved, may_renumber=False)
            base = moved
        land.finish_gaps()
        bad = marker_files(wt, base)
        if bad:
            raise Stop("conflict markers in added lines: " + ", ".join(bad))

        clean, lines = (True, ["not run (--no-prepush)"]) if a.no_prepush else prepush(wt, base)
        body = pr_body(land, clean, lines)
        print(f"\n{body}\nworktree: {wt}\nbranch: {branch}")
        if not a.no_push:
            git(wt, "push", "-q", "-u", "origin", branch)
            title = f"Wave {wave} land-all: " + " ".join(h[0] for h in heads)
            cmd = ["gh", "api", "repos/{owner}/{repo}/pulls", "-f", f"title={title}", "-f", f"head={branch}", "-f", "base=main",
                   "-f", f"body={body}", "--jq", ".html_url"] + ([] if clean else ["-F", "draft=true"])
            print(run(wt, *cmd).stdout.strip())
        return 0 if clean else 1
    except Stop as e:
        print(f"STOP (nothing pushed to main; no PR opened): {e}", file=sys.stderr)
        if wt and wt.exists():
            print(f"worktree left for inspection: {wt}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
