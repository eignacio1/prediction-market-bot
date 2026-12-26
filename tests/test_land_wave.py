"""W170.6: scripts/land_wave.py on throwaway repos — safe merges happen, unsafe ones stop, nothing reaches main."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/land_wave.py"
LOG = "03_DECISIONS/GOVERNANCE_GAP_LOG.md"
ARCHIVE = "03_DECISIONS/GOVERNANCE_GAP_LOG_ARCHIVE.md"
DLOG = "03_DECISIONS/DECISION_LOG/DECISION_LOG.md"
BOX = "scripts/box_tasks.py"
REG = "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml"
ENV = "deploy/env.template"


def gap(n, title, status="OPEN", note="x"):
    return f"### GG-{n} — {title}\n**Status:** {status} · **Severity:** LOW\n**What:** {note}\n\n"


def box(*entries):
    return ('PY = "python3"\nTASKS: dict[str, str] = {\n' + "".join(entries)
            + '}\nMEM_WAIT_EXEMPT = frozenset({"a"})\n')


A = '    "a": f"{PY} a.py",  # first\n'
MULTI = '    "multi": (\n        "one "\n        "two"\n    ),\n'


class Repo:
    def __init__(self, path: Path):
        self.path = path
        path.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        for rel in ("scripts/retire_resolved_gaps.py", "scripts/generate_gap_arm_index.py",
                    "scripts/lib/gg_id_uniqueness_check.py"):
            self.write(rel, (ROOT / rel).read_text())
        self.write("03_DECISIONS/GOVERNANCE_GAP_ARM_SEED.txt", "")
        self.write(LOG, "# Log\n\n" + gap(1, "one") + gap(2, "two") + gap(3, "three"))
        self.write(ARCHIVE, "# Archive\n\n")
        self.write(DLOG, "| d | row |\n| 1 | base |\n")
        self.write(BOX, box(A, MULTI))
        self.write(REG, '# header\n\n[[component]]\nkey = "cron|a"\nowner = "x"\n')
        self.write(ENV, "# head\nPM_A=1\n")
        self.write("src/app.py", "VALUE = 1\n")
        self.commit("base")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.path, check=True, capture_output=True, text=True).stdout

    def write(self, rel, text):
        p = self.path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def read(self, rel, ref):
        return self.git("show", f"{ref}:{rel}")

    def commit(self, msg):
        self.git("add", ".")
        self.git("commit", "-q", "-m", msg)

    def pr(self, name, files: dict):
        self.git("checkout", "-q", "-b", name, "main")
        for rel, text in files.items():
            self.write(rel, text)
        self.commit(name)
        self.git("checkout", "-q", "main")

    def land(self, *heads, extra=("--no-push", "--no-prepush"), env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(self.path), "--base", "main", "--wave", "9",
             "--worktree", str(self.path.parent / "wt"), *extra, *heads],
            capture_output=True, text=True, env=env)


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path / "repo")


def ok(r):
    assert r.returncode == 0, r.stdout + r.stderr
    return r


def test_append_only_union_keeps_both_sides_in_order(repo):
    base = repo.read(DLOG, "main")
    repo.pr("p1", {DLOG: base + "| 2 | from p1 |\n"})
    repo.pr("p2", {DLOG: base + "| 3 | from p2 |\n"})
    ok(repo.land("p1", "p2"))
    assert repo.read(DLOG, "w9-land-all") == base + "| 2 | from p1 |\n| 3 | from p2 |\n"
    assert repo.git("rev-parse", "main") != repo.git("rev-parse", "w9-land-all")


def test_append_only_row_edited_under_another_append_stops(repo):
    repo.pr("p1", {DLOG: "| d | row |\n| 1 | base |\n| 2 | from p1 |\n"})
    repo.pr("p2", {DLOG: "| d | row |\n| 1 | REWRITTEN |\n"})
    r = repo.land("p1", "p2")
    assert r.returncode == 2 and "append-only file was edited" in r.stderr


def test_gap_log_merges_by_id_when_both_sides_retired(repo):
    head = "# Log\n\n"
    repo.pr("p1", {LOG: head + gap(2, "two", note="edited by p1") + gap(3, "three"),
                   ARCHIVE: "# Archive\n\n" + gap(1, "one", "RESOLVED")})
    repo.pr("p2", {LOG: head + gap(2, "two"),
                   ARCHIVE: "# Archive\n\n" + gap(1, "one", "RESOLVED") + gap(3, "three", "RESOLVED")})
    r = ok(repo.land("p1", "p2"))
    live, arch = repo.read(LOG, "w9-land-all"), repo.read(ARCHIVE, "w9-land-all")
    assert "edited by p1" in live and "GG-1 " not in live and "GG-3 " not in live
    assert arch.count("### GG-1 ") == 1 and arch.count("### GG-3 ") == 1
    assert "OPEN gaps: 1" in r.stdout
    assert "GG-2" in repo.read("03_DECISIONS/GOVERNANCE_GAP_ARM_INDEX.md", "w9-land-all")


def test_gap_entry_edited_both_ways_stops(repo):
    for name in ("p1", "p2"):
        repo.pr(name, {LOG: repo.read(LOG, "main").replace("**What:** x", f"**What:** {name}", 1)})
    r = repo.land("p1", "p2")
    assert r.returncode == 2 and "GG-1 changed two ways" in r.stderr


def test_keyed_files_take_the_union(repo):
    reg, env = repo.read(REG, "main"), repo.read(ENV, "main")
    for n in ("b", "c"):
        repo.pr(f"p{n}", {BOX: box(A, MULTI, f'    # for {n}\n    "{n}": "{n}.py",\n'),
                          REG: reg + f'\n[[component]]\nkey = "cron|{n}"\nowner = "x"\n',
                          ENV: env + f"# {n}\nPM_{n.upper()}=1\n"})
    ok(repo.land("pb", "pc"))
    scope = {}
    exec(repo.read(BOX, "w9-land-all"), scope)
    assert list(scope["TASKS"]) == ["a", "multi", "b", "c"] and scope["TASKS"]["multi"] == "one two"
    assert repo.read(REG, "w9-land-all").count("[[component]]") == 3
    assert "# b\nPM_B=1\n# c\nPM_C=1\n" in repo.read(ENV, "w9-land-all")


def test_same_key_edited_two_ways_stops(repo):
    repo.pr("p1", {BOX: box(A.replace("a.py", "one.py"), MULTI)})
    repo.pr("p2", {BOX: box(A.replace("a.py", "two.py"), MULTI)})
    r = repo.land("p1", "p2")
    assert r.returncode == 2 and "a changed two ways" in r.stderr


def test_same_env_key_added_with_two_values_stops(repo):
    repo.pr("p1", {ENV: repo.read(ENV, "main") + "PM_N=1\n"})
    repo.pr("p2", {ENV: repo.read(ENV, "main") + "PM_N=2\n"})
    r = repo.land("p1", "p2")
    assert r.returncode == 2 and "PM_N changed two ways" in r.stderr


def test_duplicate_new_gap_id_is_renumbered_in_the_later_pr(repo):
    live, dlog = repo.read(LOG, "main"), repo.read(DLOG, "main")
    repo.pr("p1", {LOG: live + gap(4, "from p1"), DLOG: dlog + "| 2 | GG-4 |\n"})
    repo.pr("p2", {LOG: live + gap(4, "from p2") + gap(5, "also p2"), DLOG: dlog + "| 3 | GG-4 / 5 |\n",
                   "src/app.py": "VALUE = 1  # GG-4\n"})
    r = ok(repo.land("p1", "p2"))
    out = repo.read(LOG, "w9-land-all")
    assert "### GG-4 — from p1" in out and "### GG-6 — from p2" in out and "### GG-5 — also p2" in out
    assert "| 2 | GG-4 |\n| 3 | GG-6 / 5 |\n" in repo.read(DLOG, "w9-land-all")
    assert "# GG-6" in repo.read("src/app.py", "w9-land-all")
    assert "GG-4 already taken -> renumbered GG-6" in r.stdout


def test_non_append_conflict_stops_and_lists_the_file(repo):
    repo.pr("p1", {"src/app.py": "VALUE = 2\n"})
    repo.pr("p2", {"src/app.py": "VALUE = 3\n"})
    r = repo.land("p1", "p2")
    assert r.returncode == 2 and "src/app.py: conflict in a file with no safe merge rule" in r.stderr
    again = repo.land("p1")
    assert again.returncode == 2 and "already exists" in again.stderr


def test_push_path_opens_a_draft_pr_with_every_fail_line(repo, tmp_path):
    repo.write("scripts/prepush_check.py",
               "print('ok   guard: a')\nprint('FAIL  guard: b')\nprint('      why b')\n"
               + "print('noise\\n' * 200)\nprint('FAIL  tests/t.py::x')\nprint('PRE-EXISTING tests/t.py::y')\n"
               + "print('prepush_check: FIX FIRST: 2')\nraise SystemExit(1)\n")
    repo.commit("stub prepush")
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    repo.git("remote", "add", "origin", str(origin))
    repo.git("push", "-q", "origin", "main")
    repo.pr("p1", {"src/app.py": "VALUE = 2\n"})
    gh = tmp_path / "bin/gh"
    gh.parent.mkdir()
    gh.write_text(f"#!{sys.executable}\nimport json, sys\n"
                  f"json.dump([sys.argv[1:], sys.stdin.read()], open({str(tmp_path / 'gh.json')!r}, 'w'))\n"
                  "print('https://example.invalid/pr/1')\n")
    gh.chmod(0o755)
    before = repo.git("ls-remote", "origin", "main")
    r = repo.land("p1", extra=(), env={**os.environ, "PATH": f"{gh.parent}{os.pathsep}{os.environ['PATH']}"})
    assert r.returncode == 1, r.stdout + r.stderr
    argv, _ = json.loads((tmp_path / "gh.json").read_text())
    # the PR is opened through the REST API (gh api .../pulls), never GraphQL (`gh pr create`), and is a draft when prepush isn't clean
    assert argv[:2] == ["api", "repos/{owner}/{repo}/pulls"] and "draft=true" in argv
    body = next(a[len("body="):] for a in argv if a.startswith("body="))
    for line in ("FAIL  guard: b", "why b", "FAIL  tests/t.py::x", "PRE-EXISTING tests/t.py::y"):
        assert line in body
    assert "noise" not in body
    assert "w9-land-all" in repo.git("ls-remote", "origin")
    assert repo.git("ls-remote", "origin", "main") == before


def test_two_theses_added_on_two_branches_both_survive():
    from scripts import land_wave as lw
    t = lambda *ids: "# desk\n\n" + "".join(f'[[thesis]]\nid = "{i}"\nzone = "EXPLORE"\n\n' for i in ids)
    text, added = lw.merge_structured(lw.THESES, lw.splitter_for(lw.THESES), t("A"), t("A", "B"), t("A", "C"))
    assert [text.count(f'id = "{i}"') for i in "ABC"] == [1, 1, 1] and added == ['"C"']


def test_two_blocks_rewriting_the_last_reviewed_line_is_not_a_clash():
    import importlib.util
    sp = importlib.util.spec_from_file_location("land_wave", SCRIPT)
    lw = importlib.util.module_from_spec(sp)
    sys.modules["land_wave"] = lw
    sp.loader.exec_module(lw)
    base = "# T\n\n**Last reviewed:** old\nbody\n| a |\n"
    ours, theirs = base.replace("old", "W182.2"), base.replace("old", "W182.4") + "| b |\n"
    got = lw.merge_both("x.md", ours, base, theirs, allow_edits=False)
    assert got.count("**Last reviewed:**") == 1 and "W182.2" in got and "| b |" in got
