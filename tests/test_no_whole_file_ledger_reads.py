"""W134.2 (GG-2014): no new code reads a ledger whole. CI fails on it.

Why: the box has 984,676 kB of RAM and its ledgers only grow (logs/arm_orders/orders.jsonl 190 MB, logs/demo_fill_policy.jsonl 114 MB,
12 NBA PREGAME_SHADOW cell files of 39-78 MB each). A reader that does ``read_text()`` / ``readlines()`` / ``json.load`` / ``f.read()`` on one
holds the whole file (several times over once parsed) and gets killed by the OOM killer; that is how GG-2014's 20-39 kills a day happened.
Stream instead (``for line in f``), read a tail, or read the index (ADR-0079, ledger rotation).

What is flagged: in src/ and scripts/, a whole-file read call (``.read_text()``, ``.read_bytes()``, ``.readlines()``, ``.read()`` with no
size, ``json.load(...)``) inside a function (or module body) that also names a ledger path: a string containing ``.jsonl``, ``logs/`` or
``exp_output``, or a module constant whose value does. The allowlist is ``tests/ledger_read_allowlist.txt``: ``path::function::call = n``.

Rules this test enforces:
  1. every offender found is in the allowlist (new offenders fail);
  2. every allowlist entry still matches code at the same count or higher (a fixed reader MUST be removed from the list: it only shrinks);
  3. the allowlist never grows against origin/main: no new key, no higher count (needs the origin/main ref; fetched if absent; if it cannot
     be had the test SKIPS with the reason, it does not pass silently).
Escape for a read that is bounded by construction (a tiny status file): put ``# ledger-read-ok: <why it is small>`` on the call's line.
Prune after fixing a reader: ``python tests/test_no_whole_file_ledger_reads.py --prune`` (it only ever removes or lowers entries).
"""
from __future__ import annotations

import ast
import subprocess
import sys
import warnings
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ALLOW = ROOT / "tests" / "ledger_read_allowlist.txt"
SCAN_DIRS = ("src", "scripts")
KEYS = (".jsonl", "logs/", "exp_output")
OK_MARK = "ledger-read-ok:"


def _strs(node) -> str:
    return " ".join(n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str))


def _call_kind(n: ast.Call):
    f = n.func
    if not isinstance(f, ast.Attribute):
        return None
    if f.attr in ("read_text", "read_bytes", "readlines"):
        return f.attr
    if f.attr == "read" and not n.args and not n.keywords:
        return "read"
    if f.attr == "load" and isinstance(f.value, ast.Name) and f.value.id == "json":
        return "json.load"
    return None


class _Walk(ast.NodeVisitor):
    """Each call belongs to its innermost function; strings and names are that function's own."""

    def __init__(self, consts):
        self.stack, self.found, self.consts = [], [], consts

    def _unit(self):
        return self.stack[-1] if self.stack else "<module>"

    def visit_FunctionDef(self, node):
        self.stack.append(node.name)
        for child in ast.iter_child_nodes(node):
            self.visit(child)
        self.stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):
        k = _call_kind(node)
        if k:
            self.found.append((self._unit(), k, node))
        self.generic_visit(node)


def _functions(tree):
    """{function name: node} for every function, plus '<module>' for the module body outside any function."""
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.setdefault(n.name, []).append(n)
    return out


def _flagged(path: Path):
    """[(unit, kind, node)] for every whole-file read the detector counts in ``path`` (marker-exempt calls excluded)."""
    src = path.read_text(encoding="utf-8", errors="replace")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")           # old scripts carry invalid-escape strings; not this test's business
            tree = ast.parse(src)
    except SyntaxError:
        return []
    lines = src.splitlines()
    consts = {t.id for n in tree.body if isinstance(n, ast.Assign) and any(k in _strs(n.value) for k in KEYS)
              for t in n.targets if isinstance(t, ast.Name)}
    w = _Walk(consts)
    w.visit(tree)
    ctx = {}
    for name, nodes in _functions(tree).items():
        s = " ".join(_strs(n) for n in nodes)
        names = {x.id for n in nodes for x in ast.walk(n) if isinstance(x, ast.Name)}
        ctx[name] = any(k in s for k in KEYS) or bool(names & consts)
    mod_only = ast.Module(body=[n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))],
                          type_ignores=[])
    ctx["<module>"] = any(k in _strs(mod_only) for k in KEYS)
    out = []
    for unit, kind, node in w.found:
        if not ctx.get(unit):
            continue
        if OK_MARK in lines[node.lineno - 1] or (node.lineno >= 2 and OK_MARK in lines[node.lineno - 2]):
            continue
        out.append((unit, kind, node))
    return out


def scan_file(path: Path) -> Counter:
    rel = path.relative_to(ROOT).as_posix()
    return Counter(f"{rel}::{unit}::{kind}" for unit, kind, _n in _flagged(path))


def flagged_calls(path: Path, root=None) -> set:
    """(lineno, col_offset) of every call this detector counts: tests/test_no_param_ledger_reads.py (W140.4) does not count them twice."""
    return {(n.lineno, n.col_offset) for _u, _k, n in _flagged(path)}


def scan_all() -> Counter:
    total = Counter()
    for d in SCAN_DIRS:
        for p in sorted((ROOT / d).rglob("*.py")):
            total.update(scan_file(p))
    return total


def parse_allow(text: str) -> dict:
    out = {}
    for ln in text.splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            k, _, n = ln.rpartition(" = ")
            out[k] = int(n)
    return out


def load_allow() -> dict:
    return parse_allow(ALLOW.read_text())


def _base_allow():
    """The allowlist on origin/main, or (None, reason)."""
    rel = ALLOW.relative_to(ROOT).as_posix()
    for attempt in (0, 1):
        r = subprocess.run(["git", "show", f"origin/main:{rel}"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            return parse_allow(r.stdout), ""
        if "exists on disk, but not in" in r.stderr or "does not exist in" in r.stderr:
            return "FIRST", "origin/main has no allowlist yet: this change introduces it and sets the baseline"
        if attempt == 0:
            subprocess.run(["git", "fetch", "--depth=1", "origin", "main"], cwd=ROOT, capture_output=True, text=True, timeout=120)
    return None, "origin/main is not available here (no remote ref and fetch failed)"


def test_no_new_whole_file_ledger_reads():
    found, allow = scan_all(), load_allow()
    new = sorted(k for k, n in found.items() if n > allow.get(k, 0))
    assert not new, ("whole-file ledger read(s) not on the allowlist (stream the file, read a tail, or read the index; a bounded "
                     "tiny file may carry '# ledger-read-ok: <why>'):\n  " + "\n  ".join(f"{k} ({found[k]})" for k in new))


def test_allowlist_has_no_stale_entries_so_it_only_shrinks():
    found, allow = scan_all(), load_allow()
    stale = sorted(k for k, n in allow.items() if found.get(k, 0) < n)
    assert not stale, ("allowlist entries that no longer match code (reader fixed: remove or lower them, "
                       "`python tests/test_no_whole_file_ledger_reads.py --prune`):\n  " + "\n  ".join(stale))


def test_allowlist_never_grows_against_origin_main():
    base, why = _base_allow()
    if base is None:
        pytest.skip("allowlist growth NOT verified: " + why)
    if base == "FIRST":
        return                                    # the introduction defines the baseline; every later change is compared to it
    allow = load_allow()
    grew = sorted(k for k, n in allow.items() if n > base.get(k, 0))
    assert not grew, "the allowlist may only shrink; grew vs origin/main:\n  " + "\n  ".join(f"{k} {base.get(k, 0)} -> {allow[k]}" for k in grew)


def test_scanner_flags_what_it_claims_and_honours_the_marker(tmp_path, monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
    f = tmp_path / "scripts" / "x.py"
    f.parent.mkdir(parents=True)
    f.write_text(
        "import json\nfrom pathlib import Path\nLEDGER = 'logs/orders.jsonl'\n"
        "def a():\n    return Path('logs/o.jsonl').read_text()\n"
        "def b():\n    return open(LEDGER).readlines()\n"
        "def c(p):\n    with open(p) as f:\n        return json.load(f)\n"                 # no ledger path in c: not flagged
        "def d():\n    return Path('logs/s.jsonl').read_text()  # ledger-read-ok: 40 bytes\n"
        "def e():\n    with open('exp_output/x.jsonl') as f:\n        for ln in f:\n            pass\n"      # streamed: not flagged
        "def g():\n    return open('logs/x.jsonl').read(4096)\n"                                              # bounded read: not flagged
    )
    got = scan_file(f)
    assert got == Counter({"scripts/x.py::a::read_text": 1, "scripts/x.py::b::readlines": 1})


def test_the_allowlist_exists_and_is_sorted_and_documented():
    text = ALLOW.read_text()
    assert text.startswith("#") and "only shrink" in text.splitlines()[0] + text.splitlines()[1]
    keys = [ln.rpartition(" = ")[0] for ln in text.splitlines() if ln and not ln.startswith("#")]
    assert keys == sorted(keys)


def _prune():
    found, allow = scan_all(), load_allow()
    kept = {k: min(n, found.get(k, 0)) for k, n in allow.items() if found.get(k, 0) > 0}
    out, pending = [], []                      # W138.5: comments stay where they are; a '# one-off' line goes with its entry
    for ln in ALLOW.read_text().splitlines():
        if ln.startswith("# one-off"):
            pending = [ln]
        elif ln.startswith("#"):
            out.append(ln)
        elif ln.strip():
            k = ln.rpartition(" = ")[0]
            if k in kept:
                out += pending + [f"{k} = {kept[k]}"]
            pending = []
    ALLOW.write_text("\n".join(out) + "\n")
    print(f"allowlist: {len(allow)} -> {len(kept)} entries ({sum(allow.values())} -> {sum(kept.values())} reads)")


def _bootstrap():
    """One-time: write the initial allowlist from today's code. Refuses if one exists (it may only shrink)."""
    if ALLOW.exists():
        sys.exit("allowlist exists; it may only shrink (use --prune)")
    found = scan_all()
    head = ["# W134.2 (GG-2014): existing whole-file ledger readers. This list may only shrink (tests/test_no_whole_file_ledger_reads.py).",
            "# Format: path::function::call = count. Fix a reader, then `python tests/test_no_whole_file_ledger_reads.py --prune`. W134.6 removes the first ones."]
    ALLOW.write_text("\n".join(head + [f"{k} = {found[k]}" for k in sorted(found)]) + "\n")
    print(f"allowlist written: {len(found)} entries, {sum(found.values())} reads")


if __name__ == "__main__":
    {"--prune": _prune, "--bootstrap": _bootstrap}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
