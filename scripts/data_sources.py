#!/usr/bin/env python3
"""W142.4: the data-source registry guard. One entry in 02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml per external host the bot calls.

  python3 scripts/data_sources.py --check     exit 1 if a host in code has no entry, an entry is incomplete, or an entry names a host
                                              no code mentions (a stale entry hides what the bot really depends on)
  python3 scripts/data_sources.py --report    per entry: hosts, callers, scheduled runs/day measured from deploy/cron*, the SPOF list

A host is any ``http(s)://host`` literal in src/ scripts/ .github/ deploy/ (py, sh, yml, conf, env, service files). Libraries that
fetch on their own (``nba_api``) are checked by import and must be named in an entry's ``libraries``. Reads files only; it calls no host.
Runs/day come from the cron lines of the scripts that name the host DIRECTLY; a caller reached only through an import is not traced,
and calls per run are stated per entry (``calls_per_run`` is a number only where someone read the code; otherwise "not read").
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:      # pragma: no cover - python < 3.11
    import tomli as tomllib      # type: ignore

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

REGISTRY = ROOT / "02_ARCHITECTURE_DESIGN" / "DATA_SOURCES.toml"
SCAN_DIRS = ("src", "scripts", ".github", "deploy")
SCAN_SUFFIXES = {".py", ".sh", ".yml", ".yaml", ".conf", ".env", ".service", ".timer", ".plist"}
SKIP_PARTS = {"__pycache__", "node_modules", ".git", "venv"}
URL_RE = re.compile(r"https?://([A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,})")
# hosts that are never a data call: XML namespaces / DTDs, placeholders, a git author address, and claude.ai (a `Claude-Session:` link
# inside a commit-message trailer in scripts/window/boxtask.sh; text, not a request)
IGNORED = {"www.w3.org", "www.apple.com", "example.com", "www.example.com", "users.noreply.github.com", "claude.ai"}
# libraries that fetch from a host with no URL literal in our code: import name -> hosts they call (they must be named in an entry)
FETCHER_LIBRARIES = {"nba_api": ("stats.nba.com", "cdn.nba.com"), "pybaseball": (), "nfl_data_py": (), "nflreadpy": ()}
REQUIRED = ("id", "hosts", "role", "feeds", "terms", "budget", "single_point_of_failure")
ROLES = {"data", "venue", "documentation_link", "reference_only"}


def _files(root: Path):
    for d in SCAN_DIRS:
        base = root / d
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.is_file() and p.suffix in SCAN_SUFFIXES and not (set(p.parts) & SKIP_PARTS):
                yield p


def hosts_in_code(root: Path = ROOT) -> dict:
    """host -> sorted repo-relative files that carry a URL literal for it."""
    out: dict = {}
    for p in _files(root):
        try:
            text = p.read_text(errors="replace")  # ledger-read-ok: one source file, small; CI and hand runs only
        except OSError:
            continue
        for h in set(URL_RE.findall(text)):
            h = h.lower().rstrip(".")
            if h not in IGNORED:
                out.setdefault(h, set()).add(str(p.relative_to(root)))
    return {h: sorted(f) for h, f in sorted(out.items())}


def libraries_in_code(root: Path = ROOT) -> dict:
    out: dict = {}
    pat = re.compile(r"^\s*(?:import|from)\s+(%s)\b" % "|".join(FETCHER_LIBRARIES), re.M)
    for p in _files(root):
        if p.suffix != ".py":
            continue
        try:
            for lib in set(pat.findall(p.read_text(errors="replace"))):  # ledger-read-ok: one source file, small; CI and hand runs only
                out.setdefault(lib, set()).add(str(p.relative_to(root)))
        except OSError:
            continue
    return {k: sorted(v) for k, v in out.items()}


def load(path: Path = REGISTRY) -> list:
    return tomllib.loads(path.read_text()).get("source", [])  # ledger-read-ok: the registry toml, ~15 KB


def check(root: Path = ROOT, path: Path = REGISTRY) -> list:
    """Problems, as plain sentences. Empty list = the registry matches the code."""
    problems = []
    entries = load(path)
    listed: dict = {}
    for e in entries:
        miss = [k for k in REQUIRED if k not in e or e[k] in ("", [], None)]
        if miss:
            problems.append(f"entry {e.get('id', '?')}: missing {', '.join(miss)}")
            continue
        if e["role"] not in ROLES:
            problems.append(f"entry {e['id']}: role {e['role']!r} not in {sorted(ROLES)}")
        if not isinstance(e["single_point_of_failure"], bool):
            problems.append(f"entry {e['id']}: single_point_of_failure must be true or false")
        elif not e["single_point_of_failure"] and not str(e.get("second_source", "")).strip():
            problems.append(f"entry {e['id']}: not a single point of failure, so it must name its second_source")
        if e["role"] in ("data", "venue") and "calls_per_run" not in e:
            problems.append(f"entry {e['id']}: calls_per_run missing (a number, or \"not read\")")
        for h in e["hosts"]:
            if h in listed:
                problems.append(f"host {h} listed twice ({listed[h]} and {e['id']})")
            listed[h] = e["id"]
    code = hosts_in_code(root)
    for h, files in code.items():
        if h not in listed:
            problems.append(f"host {h} is called in code ({files[0]}{' +%d more' % (len(files) - 1) if len(files) > 1 else ''}) "
                            f"but has no entry in DATA_SOURCES.toml")
    for h, eid in listed.items():
        if h not in code:
            problems.append(f"entry {eid} lists {h}, which no code mentions (remove it or the entry is hiding a real dependency)")
    libs = libraries_in_code(root)
    named = {l for e in entries for l in e.get("libraries", [])}
    for lib, files in libs.items():
        if lib not in named:
            problems.append(f"library {lib} (fetches on its own; imported in {files[0]}) is not named in any entry's `libraries`")
    return problems


def runs_per_day(root: Path, files: list) -> dict:
    """script basename -> scheduled runs per day, summed over the cron lines (deploy/cron*, no drafts) that name it."""
    from prediction_market_bot.pregame_shadow import cron_schedule as cs
    from datetime import datetime, timedelta, timezone
    a = datetime(2026, 1, 5, tzinfo=timezone.utc)
    out = {}
    for f in files:
        name = Path(f).name
        if not name.endswith((".py", ".sh")):
            continue
        lines = cs.job_lines(root, name)
        if not lines:
            continue
        if any(cs.parse_line(ln) is None for _, ln in lines):
            out[name] = "unparsed cron line"
            continue
        out[name] = round(len(cs.runs_between(lines, a, a + timedelta(days=7) - timedelta(seconds=1))) / 7, 1)
    return out


def report(root: Path = ROOT, path: Path = REGISTRY) -> str:
    code = hosts_in_code(root)
    lines = []
    spof = []
    for e in load(path):
        files = sorted({f for h in e["hosts"] for f in code.get(h, [])})
        rpd = runs_per_day(root, files)
        lines.append(f"{e['id']}  [{e['role']}]  hosts: {', '.join(e['hosts'])}")
        lines.append(f"    feeds: {e['feeds']}")
        lines.append(f"    callers naming the host: {len(files)} file(s); scheduled runs/day of those with a cron line: "
                     f"{', '.join(f'{k}={v}' for k, v in sorted(rpd.items())) or 'none (manual / import only)'}")
        lines.append(f"    calls per run: {e.get('calls_per_run', '-')} | budget: {e['budget']} | terms: {e['terms']}")
        lines.append(f"    second source: {e.get('second_source') or 'NONE'} | SPOF: {e['single_point_of_failure']}")
        if e["single_point_of_failure"] and e["role"] in ("data", "venue"):
            spof.append(e["id"])
    lines.append("")
    lines.append("SINGLE POINTS OF FAILURE: " + (", ".join(spof) or "none"))
    return "\n".join(lines)


def main(argv: list) -> int:
    if "--report" in argv:
        print(report())
        return 0
    probs = check()
    for p in probs:
        print("DATA_SOURCES: " + p)
    if probs:
        print(f"DATA_SOURCES: {len(probs)} problem(s). Add or fix the entry in 02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml.")
        return 1
    print(f"DATA_SOURCES: ok, {len(hosts_in_code())} host(s) in code, every one has an entry")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
