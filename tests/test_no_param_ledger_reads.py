"""W140.4 (GG-2034): whole-file reads whose path arrives as a parameter, a variable, a glob or a config.

Why a second detector: ``tests/test_no_whole_file_ledger_reads.py`` only fires inside a function that NAMES a ledger path (a ``.jsonl`` /
``logs/`` / ``exp_output`` string, or a module constant holding one). ``calibration_engine._jsonl(p)`` (``p.read_text().splitlines()``),
``nba_engine.live.read_archive(day, dir)`` and ``live_v3.read_snapshots`` take the path as an argument, so neither was on the allowlist and
neither was counted in W138.5's 30 -> 16 recurring readers. Two of them were the top process at hourly memory minima under the floor
(GG-2030, 20 OOM kills a day in GG-2014).

What is flagged (src/ and scripts/, inside a function or the module body), when the path is NOT a string literal or a constant built only from
literals (a fixed one-file read is the old detector's business and is bounded by what the file is):
  * ``X.read_text()`` / ``X.read_bytes()`` / ``X.readlines()`` / ``X.read()`` with no size, where X is ``Path(p)``, ``open(p)``, a name bound to one
    (``with open(p) as f``), a parameter, a loop variable, an attribute (``self.path``, ``args.input``) or a subscript (``cfg["x"]``);
  * ``json.load(f)``; ``pandas.read_csv / read_json / read_parquet / read_table / read_excel / read_feather / read_pickle / read_fwf`` with no
    ``nrows`` / ``chunksize`` / ``iterator``; ``numpy.load / loadtxt / genfromtxt``;
  * ``list(f)`` / ``tuple(f)`` / ``sorted(f)`` and an unconditional ``[... for line in f]`` over an opened file (the list-building loop GG-2034 names).
The old detector's own hits are not counted twice. ``# ledger-read-ok: <why small>`` on the call's line (or the line above) exempts one.

Not detected (stated, not hidden): an ``append`` loop that accumulates rows; a read through a wrapper whose body this scan cannot see
(``helper(p)`` returning ``p.read_text()`` is flagged once, inside ``helper``, not at each caller); ``f.read()`` on a handle whose origin is not an
``open`` / ``Path`` in the same function (sockets, pipes, ``urlopen``); dynamic ``getattr``; code outside src/ and scripts/.

The baseline is ``tests/ledger_read_param_baseline.txt``, one line per ``path::function::kind = n <mark>``; the mark is ``recurring`` (reachable from
a live or paused registry cron, a systemd service or the daily healthcheck: runs again, so memory is spent every time) or ``one-off`` (an
installer readback, a repair, a one-time analysis). It only shrinks. Rules enforced here:
  1. a hit not on the baseline fails (new code must not read a file whole behind a parameter);
  2. a baseline entry that no longer matches code fails: prune it (``python tests/test_no_param_ledger_reads.py --prune``);
  3. the baseline never grows against origin/main (skips, with the reason, if the ref cannot be had);
  4. every entry carries a mark.
Files that W140.1 / W140.2 / W140.3 are editing this wave are listed in ``EXEMPT`` and in the baseline; rules 1-3 do not apply to them until the
next batch removes them from ``EXEMPT`` (so their CI stays green mid-wave).

CLI (needs Python >= 3.11 for the registry): ``--report`` (every hit, with its mark), ``--bootstrap`` (write the baseline once), ``--prune``,
``--remark`` (recompute the marks for the entries that exist).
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
BASE = ROOT / "tests" / "ledger_read_param_baseline.txt"
SCAN_DIRS = ("src", "scripts")
OK_MARK = "ledger-read-ok:"
MARKS = ("recurring", "one-off")

# W140.1 / W140.2 / W140.3 own these this wave (ACTIVE_QUEUE.md). Rules 1-3 skip them; they stay on the baseline so the next batch sees them.
EXEMPT = frozenset({
    # W140.1 NFL resolution, injuries, in-play pricer
    "scripts/apply_resolved_nfl_game_markets.py", "scripts/capture_settlements.py", "scripts/nfl_injury_snapshot.py",
    "scripts/run_nfl_inplay_shadow.py", "scripts/run_pregame_shadow_settle.py",
    "src/prediction_market_bot/position_sweep.py", "src/prediction_market_bot/analytics/kalshi_history.py",
    "src/prediction_market_bot/c1_signal_ingestion/nfl_event_store.py",
    # W140.2 NBA box scores, schedule, PAM5 probe
    "scripts/espn_block_inventory.py", "scripts/run_nba_engine_props_shadow.py",
    "src/prediction_market_bot/c1_signal_ingestion/nba_ingest.py", "src/prediction_market_bot/c1_signal_ingestion/nba_player_ingest.py",
    "src/prediction_market_bot/pregame_shadow/silent_arms.py", "src/prediction_market_bot/c1_signal_ingestion/nba_static_schedule.py",
    # W140.3 leaf-map export and D6 reads
    "scripts/d6_read.py", "src/prediction_market_bot/decision_trees/coverage.py",
})

WHOLE_METHODS = ("read_text", "read_bytes", "readlines")
PD_READERS = {"read_csv", "read_json", "read_parquet", "read_table", "read_excel", "read_feather", "read_pickle", "read_fwf"}
PD_NAMES = {"pd", "pandas", "pq", "pyarrow"}
NP_READERS = {"load", "loadtxt", "genfromtxt"}
BOUNDING_KW = {"nrows", "chunksize", "iterator"}
OPENERS = {"open", "open_jsonl", "open_text", "ZipFile"}
PATHERS = {"Path", "PurePath", "PosixPath"}
RANK = {"literal": 0, "const": 0, "param": 1, "variable": 2}


def _worst(*kinds):
    kinds = [k for k in kinds if k is not None]
    return max(kinds, key=lambda k: RANK[k]) if kinds else "literal"


class _Scope:
    """One function (or the module body): its parameters and what each local name was bound to."""

    def __init__(self, node, module_consts):
        self.params, self.binds, self.loop_vars = set(), {}, set()
        self.seeked = set()                                # handles that are seek()ed: a tail / window read, bounded by the offset
        self.consts = module_consts
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            a = node.args
            self.params = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
            if a.vararg:
                self.params.add(a.vararg.arg)
            if a.kwarg:
                self.params.add(a.kwarg.arg)
        for sub in _own_nodes(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "seek" \
                    and isinstance(sub.func.value, ast.Name):
                self.seeked.add(sub.func.value.id)
            if isinstance(sub, ast.Assign):
                for t in sub.targets:
                    if isinstance(t, ast.Name):
                        self.binds.setdefault(t.id, []).append(sub.value)
            elif isinstance(sub, (ast.AnnAssign,)) and isinstance(sub.target, ast.Name) and sub.value is not None:
                self.binds.setdefault(sub.target.id, []).append(sub.value)
            elif isinstance(sub, (ast.With, ast.AsyncWith)):
                for it in sub.items:
                    if isinstance(it.optional_vars, ast.Name):
                        self.binds.setdefault(it.optional_vars.id, []).append(it.context_expr)
            elif isinstance(sub, (ast.For, ast.AsyncFor, ast.comprehension)):
                for n in ast.walk(sub.target):
                    if isinstance(n, ast.Name):
                        self.loop_vars.add(n.id)


def _own_nodes(root):
    """Every node of ``root`` that is not inside a nested function, class or lambda (those are their own scope)."""
    if root is None:
        return
    stack = [root]
    while stack:
        n = stack.pop()
        yield n
        for c in ast.iter_child_nodes(n):
            if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                stack.append(c)


def _call_name(call: ast.Call):
    f = call.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _path_kind(e, sc: _Scope, depth=0):
    """'literal' | 'const' | 'param' | 'variable' for the path an expression denotes."""
    if depth > 6 or e is None:
        return "variable"
    if isinstance(e, ast.Constant):
        return "literal"
    if isinstance(e, ast.JoinedStr):
        return _worst(*[_path_kind(v.value, sc, depth + 1) for v in e.values if isinstance(v, ast.FormattedValue)])
    if isinstance(e, ast.BinOp):
        return _worst(_path_kind(e.left, sc, depth + 1), _path_kind(e.right, sc, depth + 1))
    if isinstance(e, (ast.IfExp,)):
        return _worst(_path_kind(e.body, sc, depth + 1), _path_kind(e.orelse, sc, depth + 1))
    if isinstance(e, ast.BoolOp):
        return _worst(*[_path_kind(v, sc, depth + 1) for v in e.values])
    if isinstance(e, ast.Name):
        if e.id in sc.params:
            return "param"
        if e.id in sc.loop_vars:
            return "variable"
        if e.id in sc.binds:
            return _worst(*[_path_kind(v, sc, depth + 1) for v in sc.binds[e.id]])
        if e.id in sc.consts:
            return _path_kind(sc.consts[e.id], _Scope(None, {}), depth + 1) if _is_pathlike(sc.consts[e.id]) else "const"
        return "const"                                    # an imported / builtin name: a fixed constant, not a runtime parameter
    if isinstance(e, ast.Attribute):
        root = e
        while isinstance(root, ast.Attribute):
            root = root.value
        if isinstance(root, ast.Name) and (root.id in sc.params or root.id in sc.binds or root.id in sc.loop_vars):
            return "variable"                             # self.path, args.input, cfg.file
        return "const"                                    # module.CONSTANT
    if isinstance(e, ast.Subscript):
        return "variable"                                 # cfg["file"], sys.argv[1]
    if isinstance(e, ast.Call):
        name = _call_name(e)
        if name in PATHERS or name in {"join", "joinpath", "str", "fspath", "expanduser", "resolve", "with_suffix", "with_name", "parent"}:
            args = list(e.args) + [k.value for k in e.keywords]
            kinds = [_path_kind(a, sc, depth + 1) for a in args]
            if isinstance(e.func, ast.Attribute):
                kinds.append(_path_kind(e.func.value, sc, depth + 1))
            return _worst(*kinds) if kinds else "literal"
        return "variable"                                 # glob(...), sorted(...)[-1], a helper returning a path, environ.get
    if isinstance(e, (ast.Tuple, ast.List)):
        return _worst(*[_path_kind(x, sc, depth + 1) for x in e.elts])
    return "variable"


def _is_pathlike(v):
    return isinstance(v, (ast.Constant, ast.JoinedStr, ast.BinOp)) or (isinstance(v, ast.Call) and _call_name(v) in PATHERS | {"join"})


def _open_path(e, sc: _Scope, depth=0):
    """If ``e`` denotes an opened file or a Path, return the expression of its path (or the name's own origin); else None."""
    if depth > 6:
        return None
    if isinstance(e, ast.Call):
        n = _call_name(e)
        if n == "open" and isinstance(e.func, ast.Attribute):           # Path(p).open() / gzip.open(p) / io_jsonl.open_jsonl(p)
            if e.args and not (isinstance(e.func.value, ast.Call) and _call_name(e.func.value) in PATHERS):
                return e.args[0]                                         # gzip.open(p)
            return e.func.value
        if n in OPENERS:
            return e.args[0] if e.args else None
        if n in PATHERS:
            return e
        if n in {"fdopen", "TextIOWrapper"}:
            return None
        return None
    if isinstance(e, ast.Name):
        if e.id in sc.binds:
            for v in sc.binds[e.id]:
                r = _open_path(v, sc, depth + 1)
                if r is not None:
                    return r
            return None
        if e.id in sc.params:
            return e                                                     # a Path or file handed in
        if e.id in sc.loop_vars:
            return e
        return None
    if isinstance(e, ast.Attribute):
        return e
    if isinstance(e, ast.BinOp):                                         # base / "name"
        return e
    if isinstance(e, ast.Subscript):
        return e
    return None


def _is_file_handle(e, sc: _Scope, depth=0):
    """True when ``e`` is bound (here) to an open(...) call or a Path.open()."""
    if depth > 6:
        return False
    if isinstance(e, ast.Call):
        return _call_name(e) in OPENERS or (isinstance(e.func, ast.Attribute) and e.func.attr == "open")
    if isinstance(e, ast.Name) and e.id in sc.binds:
        return any(_is_file_handle(v, sc, depth + 1) for v in sc.binds[e.id])
    return False


def _call_kind(n: ast.Call, sc: _Scope):
    """(kind, path-expression-or-None) for a whole-file read call, else None."""
    f = n.func
    if isinstance(f, ast.Attribute):
        if f.attr in WHOLE_METHODS or (f.attr == "read" and not n.args and not n.keywords):
            recv = f.value
            if isinstance(recv, ast.Name) and recv.id in sc.seeked:
                return None                                              # seek() then read: a tail or window, not the whole file
            if f.attr == "read" and not _is_file_handle(recv, sc) and not (isinstance(recv, ast.Name) and recv.id in sc.params):
                return None                                              # .read() on a socket / pipe / unknown origin: not provably a file
            if f.attr == "read" and isinstance(recv, ast.Name) and recv.id in sc.params and not _is_file_handle(recv, sc):
                return f.attr, recv
            return f.attr, (_open_path(recv, sc) if _open_path(recv, sc) is not None else recv)
        if f.attr == "load" and isinstance(f.value, ast.Name):
            if f.value.id == "json" and n.args:
                a = n.args[0]
                if isinstance(a, ast.Call) and _call_name(a) not in OPENERS | PATHERS and not (
                        isinstance(a.func, ast.Attribute) and a.func.attr == "open"):
                    return None                                          # json.load(urlopen(...)) / a response object: not a file
                if isinstance(a, ast.Name) and a.id not in sc.params and not _is_file_handle(a, sc):
                    return None                                          # a name bound to something that is not an open(): a response, a pipe
                return "json.load", (_open_path(a, sc) if _open_path(a, sc) is not None else a)
            if f.value.id in {"np", "numpy"} and n.args and not any(k.arg in {"mmap_mode"} for k in n.keywords):
                return "np.load", n.args[0]
        if isinstance(f.value, ast.Name) and f.value.id in PD_NAMES and f.attr in PD_READERS and n.args:
            if not any(k.arg in BOUNDING_KW for k in n.keywords):
                return f"pd.{f.attr}", n.args[0]
        if isinstance(f.value, ast.Name) and f.value.id in {"np", "numpy"} and f.attr in NP_READERS - {"load"} and n.args:
            return f"np.{f.attr}", n.args[0]
    if isinstance(f, ast.Name) and f.id in {"list", "tuple", "sorted"} and len(n.args) == 1 and not n.keywords:
        a = n.args[0]
        if _is_file_handle(a, sc):
            return f"{f.id}(open)", _open_path(a, sc)
    return None


def _skip_io(path_expr):
    """pandas/np given an in-memory buffer or a URL string literal is not a file read of ours."""
    return isinstance(path_expr, ast.Call) and _call_name(path_expr) in {"StringIO", "BytesIO"}


def scan_file_calls(path: Path):
    """[(unit, kind, node, pathkind)] for every parametric whole-file read in ``path`` (before marker / old-detector filtering)."""
    src = path.read_text(encoding="utf-8", errors="replace")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(src)
    except SyntaxError:
        return [], []
    consts = {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    consts[t.id] = n.value
    out = []
    units = [("<module>", tree)] + [(n.name, n) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for name, node in units:
        sc = _Scope(node, consts)
        for sub in _own_nodes(node):
            if isinstance(sub, ast.Call):
                got = _call_kind(sub, sc)
                if got is None:
                    continue
                kind, pe = got
                if pe is None or _skip_io(pe):
                    continue
                pk = _path_kind(pe, sc)
                if pk in ("literal", "const"):
                    continue
                out.append((name, kind, sub, pk))
            elif isinstance(sub, ast.ListComp) and len(sub.generators) == 1 and not sub.generators[0].ifs:
                g = sub.generators[0]
                if _is_file_handle(g.iter, sc):
                    pe = _open_path(g.iter, sc)
                    if pe is not None and _path_kind(pe, sc) not in ("literal", "const"):
                        out.append((name, "listcomp(open)", sub, _path_kind(pe, sc)))
    return out, src.splitlines()


_OLD = {}


def scan_file(path: Path) -> Counter:
    hits, lines = scan_file_calls(path)
    if not hits:
        return Counter()
    if "old" not in _OLD:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_old_ledger_read_detector", ROOT / "tests" / "test_no_whole_file_ledger_reads.py")
        _OLD["old"] = importlib.util.module_from_spec(spec)
        sys.modules.setdefault("_old_ledger_read_detector", _OLD["old"])
        spec.loader.exec_module(_OLD["old"])
    old = _OLD["old"].flagged_calls(path, root=ROOT)
    out = Counter()
    rel = path.relative_to(ROOT).as_posix()
    for unit, kind, node, _pk in hits:
        ln = node.lineno
        if (ln, node.col_offset) in old:
            continue
        if OK_MARK in lines[ln - 1] or (ln >= 2 and OK_MARK in lines[ln - 2]):
            continue
        out[f"{rel}::{unit}::{kind}"] += 1
    return out


def scan_all() -> Counter:
    total = Counter()
    for d in SCAN_DIRS:
        for p in sorted((ROOT / d).rglob("*.py")):
            total.update(scan_file(p))
    return total


def _file_of(key: str) -> str:
    return key.split("::", 1)[0]


def parse_base(text: str) -> dict:
    """{key: (n, mark)}"""
    out = {}
    for ln in text.splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            k, _, rest = ln.rpartition(" = ")
            parts = rest.split()
            out[k] = (int(parts[0]), parts[1] if len(parts) > 1 else "")
    return out


def load_base() -> dict:
    return parse_base(BASE.read_text())


def _enforced(d: dict) -> dict:
    return {k: v for k, v in d.items() if _file_of(k) not in EXEMPT}


def _base_from_main():
    rel = BASE.relative_to(ROOT).as_posix()
    for attempt in (0, 1):
        r = subprocess.run(["git", "show", f"origin/main:{rel}"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            return parse_base(r.stdout), ""
        if "exists on disk, but not in" in r.stderr or "does not exist in" in r.stderr:
            return "FIRST", "origin/main has no baseline yet: this change introduces it and sets the starting point"
        if attempt == 0:
            subprocess.run(["git", "fetch", "--depth=1", "origin", "main"], cwd=ROOT, capture_output=True, text=True, timeout=120)
    return None, "origin/main is not available here (no remote ref and fetch failed)"


# ---------------------------------------------------------------- tests
def test_no_new_parametric_whole_file_reads():
    found, base = scan_all(), load_base()
    new = sorted(k for k, n in found.items() if _file_of(k) not in EXEMPT and n > base.get(k, (0, ""))[0])
    assert not new, ("whole-file read(s) behind a path parameter / variable not on tests/ledger_read_param_baseline.txt (stream the file with "
                     "io_jsonl.iter_lines, read a tail, or keep incremental state; a bounded tiny file may carry '# ledger-read-ok: <why>'):\n  "
                     + "\n  ".join(f"{k} ({found[k]})" for k in new))


def test_param_baseline_has_no_stale_entries_so_it_only_shrinks():
    found, base = scan_all(), load_base()
    stale = sorted(k for k, (n, _m) in _enforced(base).items() if found.get(k, 0) < n)
    assert not stale, ("baseline entries that no longer match code (reader fixed: remove or lower them, "
                       "`python tests/test_no_param_ledger_reads.py --prune`):\n  " + "\n  ".join(stale))


def test_param_baseline_never_grows_against_origin_main():
    base_main, why = _base_from_main()
    if base_main is None:
        pytest.skip("baseline growth NOT verified: " + why)
    if base_main == "FIRST":
        return
    cur = _enforced(load_base())
    grew = sorted(k for k, (n, _m) in cur.items() if n > base_main.get(k, (0, ""))[0])
    assert not grew, "the baseline may only shrink; grew vs origin/main:\n  " + "\n  ".join(
        f"{k} {base_main.get(k, (0, ''))[0]} -> {cur[k][0]}" for k in grew)


def test_every_baseline_entry_is_marked_recurring_or_one_off_and_the_file_is_sorted():
    text = BASE.read_text()
    assert text.startswith("#") and "only shrink" in "\n".join(text.splitlines()[:3])
    base = parse_base(text)
    bad = sorted(k for k, (_n, m) in base.items() if m not in MARKS)
    assert not bad, "entries without a recurring / one-off mark:\n  " + "\n  ".join(bad)
    keys = [ln.rpartition(" = ")[0] for ln in text.splitlines() if ln and not ln.startswith("#")]
    assert keys == sorted(keys)


def test_exempt_files_exist():
    missing = sorted(p for p in EXEMPT if not (ROOT / p).exists())
    assert not missing, "EXEMPT names files that do not exist (renamed? remove them):\n  " + "\n  ".join(missing)


def test_scanner_sees_what_it_claims_and_ignores_what_it_should(tmp_path, monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_no_whole_file_ledger_reads.py").write_text((Path(__file__).parent / "test_no_whole_file_ledger_reads.py").read_text())
    _OLD.clear()
    f = tmp_path / "scripts" / "x.py"
    f.parent.mkdir(parents=True)
    f.write_text(
        "import json\nimport pandas as pd\nfrom pathlib import Path\nFIXED = Path('models/prod.json')\nCFG = {'p': 'x'}\n"
        "def a(p):\n    return p.read_text().splitlines()\n"                                   # parameter: flagged read_text
        "def b(day, d):\n    return Path(d) / f'{day}.json'\n"                                 # no read: nothing
        "def c(p):\n    with open(p) as fh:\n        return json.load(fh)\n"                  # json.load behind a parameter
        "def d(p):\n    with open(p) as fh:\n        return fh.read()\n"                      # f.read() behind a parameter
        "def e(p):\n    return list(open(p))\n"                                              # list(open)
        "def g(p):\n    with open(p) as fh:\n        return [json.loads(x) for x in fh]\n"    # unconditional listcomp
        "def h(p):\n    with open(p) as fh:\n        return [x for x in fh if x]\n"           # filtered: not flagged
        "def i(p):\n    with open(p) as fh:\n        for ln in fh:\n            pass\n"        # streamed: not flagged
        "def j(p):\n    return pd.read_csv(p)\n"                                             # pandas, no bound
        "def k(p):\n    return pd.read_csv(p, nrows=10)\n"                                    # bounded: not flagged
        "def l():\n    return FIXED.read_text()\n"                                            # constant path: not this detector's business
        "def m():\n    return Path('models/prod.json').read_text()\n"                          # literal: not flagged
        "def n(p):\n    return p.read_text()  # ledger-read-ok: 40 bytes\n"                    # marker: not flagged
        "def o(d):\n    return [q.read_text() for q in Path(d).glob('*.json')]\n"              # glob loop variable: flagged
        "def q(sock):\n    return sock.read()\n"                                              # a parameter .read(): flagged (a handle handed in)
        "def r():\n    import urllib.request as u\n    return u.urlopen('http://x').read()\n"    # urlopen: not a file
        "def s(p):\n    with open(p) as fh:\n        return fh.read(4096)\n"                   # bounded read: not flagged
        "def t(p):\n    return open('logs/x.jsonl').readlines()\n"                             # old detector's hit: not counted twice
    )
    got = scan_file(f)
    assert got == Counter({
        "scripts/x.py::a::read_text": 1, "scripts/x.py::c::json.load": 1, "scripts/x.py::d::read": 1, "scripts/x.py::e::list(open)": 1,
        "scripts/x.py::g::listcomp(open)": 1, "scripts/x.py::j::pd.read_csv": 1, "scripts/x.py::o::read_text": 1, "scripts/x.py::q::read": 1,
    }), got


# ---------------------------------------------------------------- CLI (Python >= 3.11 for the registry)
def _closure_marks(keys):
    """{file: 'recurring' | 'one-off'} using the same reachability W138.5 used: static import closure from each live or paused registry
    entry (cron script, ``-m`` module, systemd ExecStart) and the daily healthcheck. A dynamic import is missed (stated in BURN_DOWN.md)."""
    import re
    import tomllib
    reg = tomllib.loads((ROOT / "02_ARCHITECTURE_DESIGN" / "RUNTIME_REGISTRY.toml").read_text())["component"]
    roots = set()
    mod_to_file = {}
    for d in SCAN_DIRS:
        for p in (ROOT / d).rglob("*.py"):
            rel = p.relative_to(ROOT).as_posix()
            if d == "src":
                m = rel[len("src/"):-3].replace("/", ".")
                mod_to_file[m] = rel
                if m.endswith(".__init__"):
                    mod_to_file[m[:-9]] = rel
            mod_to_file[p.stem] = mod_to_file.get(p.stem, rel) if d == "src" else rel
    for c in reg:
        if c.get("status") == "retired":
            continue
        cmd = c.get("command", "") + " " + c.get("key", "")
        if c.get("kind") == "systemd":
            for sv in (ROOT / "deploy").glob("*" + c["key"].split("|")[-1].replace(".service", "").replace(".timer", "") + "*.service"):
                cmd += " " + sv.read_text()
        for t in re.findall(r"[\w./-]+\.py", cmd):
            if (ROOT / t).exists():
                roots.add(t)
        for t in re.findall(r"-m\s+([\w.]+)", cmd):
            if t in mod_to_file:
                roots.add(mod_to_file[t])
    for extra in ("scripts/healthcheck.py", "scripts/box_healthcheck.py"):
        if (ROOT / extra).exists():
            roots.add(extra)
    seen, stack = set(), list(roots)
    while stack:
        f = stack.pop()
        if f in seen:
            continue
        seen.add(f)
        try:
            tree = ast.parse((ROOT / f).read_text(encoding="utf-8", errors="replace"))
        except (SyntaxError, FileNotFoundError):
            continue
        for n in ast.walk(tree):
            names = []
            if isinstance(n, ast.Import):
                names = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module:
                names = [n.module] + [f"{n.module}.{a.name}" for a in n.names]
                if n.level:                                                    # relative: resolve against this file's package
                    pkg = f[len("src/"):-3].replace("/", ".").rsplit(".", n.level)[0] if f.startswith("src/") else ""
                    names = [f"{pkg}.{n.module}"] + [f"{pkg}.{n.module}.{a.name}" for a in n.names] + [f"{pkg}.{a.name}" for a in n.names]
            for nm in names:
                tgt = mod_to_file.get(nm)
                if tgt and tgt not in seen:
                    stack.append(tgt)
    return {_file_of(k): ("recurring" if _file_of(k) in seen else "one-off") for k in keys}


def _write(entries: dict, head: list):
    BASE.write_text("\n".join(head + [f"{k} = {n} {m}" for k, (n, m) in sorted(entries.items())]) + "\n")


HEAD = ["# W140.4 (GG-2034): whole-file reads whose path is a parameter / variable. This list may only shrink (tests/test_no_param_ledger_reads.py).",
        "# Format: path::function::kind = count mark   (mark: recurring = reachable from a live or paused registry job, service or healthcheck;",
        "# one-off = not). Fix a reader, then `python tests/test_no_param_ledger_reads.py --prune`. Files in EXEMPT (W140.1-3) are listed, not enforced."]


def _cli_report():
    found = scan_all()
    marks = _closure_marks(found)
    for k in sorted(found):
        print(f"{k} = {found[k]} {marks[_file_of(k)]}{'  [exempt]' if _file_of(k) in EXEMPT else ''}")
    print(f"# {len(found)} entries, {sum(found.values())} reads; recurring {sum(1 for k in found if marks[_file_of(k)] == 'recurring')} entries")


def _cli_bootstrap():
    if BASE.exists():
        sys.exit("baseline exists; it may only shrink (use --prune)")
    found = scan_all()
    marks = _closure_marks(found)
    _write({k: (n, marks[_file_of(k)]) for k, n in found.items()}, HEAD)
    print(f"baseline written: {len(found)} entries, {sum(found.values())} reads")


def _cli_prune():
    found, base = scan_all(), load_base()
    kept = {k: (min(n, found.get(k, 0)), m) for k, (n, m) in base.items() if found.get(k, 0) > 0}
    _write(kept, HEAD)
    print(f"baseline: {len(base)} -> {len(kept)} entries ({sum(n for n, _ in base.values())} -> {sum(n for n, _ in kept.values())} reads)")


def _cli_remark():
    base = load_base()
    marks = _closure_marks(base)
    _write({k: (n, marks[_file_of(k)]) for k, (n, _m) in base.items()}, HEAD)


if __name__ == "__main__":
    {"--report": _cli_report, "--bootstrap": _cli_bootstrap, "--prune": _cli_prune, "--remark": _cli_remark}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
