#!/usr/bin/env python3
"""Asset registry: every structural asset, its producer, its consumers, its freshness, and whether it reaches a decision tree.

Why (W135.1, WINDOW_RULES 25, operator 10-09 / 11-10 / 11-30): assets were built one at a time and nobody owned the whole. PAM archetypes,
the factor seats, Muse's archive and the engines each exist, and the registry shows which of them a decision tree actually reads. Same
pattern as scripts/runtime_registry.py (ADR-0074): one TOML, CI fails on drift.

Registry: 02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml - one [[asset]] per asset. Fields:
  id, kind, sport, status (live | shadow | static | superseded), producer (script / source), files (globs of the asset itself),
  match (regexes that mean "this code reads the asset"), consumers (code paths that READ it - confirmed by grep, never assumed),
  display_only (code that only draws it; never counts as a consumer), layer (DOCTRINE s1 layer 1-3 or "none"), reaches_tree (true only if a decision-tree split or
  router path reads it at run time), updated / cadence_days (fallback when git history is shallow; cadence 0 = frozen), notes.
Muse spokes are assets too (kind = "muse_group"); they carry web_states / web_notes so the dashboard draws the aggregation web from here.

Commands:
  check     CI. Exit 1 on: an asset file matching a discovery glob that no asset registers; a declared consumer that does not read the
            asset; reaches_tree = true with no tree reader; reaches_tree = false while code under decision_trees/ reads it; a NEW asset
            with no consumer (not in tests/asset_orphan_allowlist.txt); an allowlist entry that now has a consumer (it only shrinks) or
            that grew against origin/main. Prints the table. Stale assets are reported, never failed (time passes without a commit).
  table     print the table only.
  orphans   ids of non-superseded assets with no consumer (seed for the allowlist; never add to it afterwards)
  discover  per asset, the consumers the grep finds (use it to fill `consumers`, then read them).
"""
from __future__ import annotations

import datetime as _dt
import fnmatch
import glob
import re
import subprocess
import sys
from pathlib import Path

try:  # python3.11+ (CI); local dev machines may be 3.9
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "02_ARCHITECTURE_DESIGN" / "ASSET_REGISTRY.toml"
ALLOW = ROOT / "tests" / "asset_orphan_allowlist.txt"
SEARCH_DIRS = ("src", "scripts", "deploy", ".github")
TREE_PREFIX = "src/prediction_market_bot/decision_trees/"
REQUIRED = ("id", "kind", "status", "producer", "files", "match", "consumers", "layer", "reaches_tree", "notes")
KINDS = {"pam", "pam_table", "seat", "muse_group", "muse_web", "edge_map", "hypothesis", "fill_join", "engine", "tree_table", "tree_data"}
STATUS = {"live", "shadow", "static", "superseded"}
LAYERS = {"1", "2", "3", "none"}


def load() -> dict:
    if not REGISTRY.exists():
        return {"asset": [], "discovery": {}, "web": {}}
    return tomllib.loads(REGISTRY.read_text())


def _files(a: dict) -> set[str]:
    out: set[str] = set()
    for g in a.get("files", []):
        out |= {str(Path(p).relative_to(ROOT)) for p in glob.glob(str(ROOT / g), recursive=True) if Path(p).is_file()}
    return out


def _code_files() -> list[str]:
    out = []
    for d in SEARCH_DIRS:
        for p in (ROOT / d).rglob("*"):
            if p.is_file() and p.suffix in {".py", ".sh", ".yml", ".yaml", ".conf", ".service", ".timer"}:
                out.append(str(p.relative_to(ROOT)))
    return sorted(out)


_CACHE: dict[str, str] = {}


def _text(rel: str) -> str:
    if rel not in _CACHE:
        try:
            _CACHE[rel] = (ROOT / rel).read_text(errors="replace")  # ledger-read-ok: source code files
        except OSError:
            _CACHE[rel] = ""
    return _CACHE[rel]


def reads(rel: str, patterns: list[str]) -> bool:
    t = _text(rel)
    return any(re.search(p, t) for p in patterns)


def discover(a: dict, code: list[str] | None = None) -> list[str]:
    """Code files (not tests, not the producer, not the asset's own files) that match the asset's read patterns."""
    code = code if code is not None else _code_files()
    own = _files(a) | {a.get("producer", "")} | set(a.get("producer_also", []))
    return [c for c in code if c not in own and c != "scripts/asset_registry.py" and reads(c, a["match"])]


def _git_last_update(files: set[str]) -> str | None:
    if not files or subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT, capture_output=True, text=True).stdout.strip() != "false":
        return None
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *sorted(files)[:200]], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def freshness(a: dict, today: _dt.date) -> tuple[str, bool]:
    upd = _git_last_update(_files(a)) or a.get("updated", "")
    cad = int(a.get("cadence_days", 0))
    if not upd:
        return "?", cad > 0
    try:
        age = (today - _dt.date.fromisoformat(upd)).days
    except ValueError:
        return upd, False
    return upd, bool(cad and age > cad)


def allowlist(text: str | None = None) -> set[str]:
    if text is None:
        text = ALLOW.read_text() if ALLOW.exists() else ""
    return {ln.split("#")[0].strip() for ln in text.splitlines() if ln.split("#")[0].strip()}


def _origin_allow() -> tuple[set[str] | None, str]:
    for _ in range(2):
        r = subprocess.run(["git", "show", "origin/main:tests/asset_orphan_allowlist.txt"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            return allowlist(r.stdout), ""
        # the file may not exist on origin/main yet (first introduction) or the ref may be absent
        has_ref = subprocess.run(["git", "rev-parse", "--verify", "-q", "origin/main"], cwd=ROOT, capture_output=True).returncode == 0
        if has_ref:
            return None, "first introduction (allowlist absent on origin/main)"
        if subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "main"], cwd=ROOT, capture_output=True).returncode != 0:
            break
    return None, "origin/main unavailable"


def problems(reg: dict | None = None, today: _dt.date | None = None, origin: tuple | None = None) -> list[str]:
    reg = reg if reg is not None else load()
    assets = reg.get("asset", [])
    bad: list[str] = []
    code = _code_files()
    allow = allowlist()
    ids = [a.get("id") for a in assets]
    for i in {x for x in ids if ids.count(x) > 1}:
        bad.append(f"{i}: duplicate id")
    claimed: set[str] = set()
    for a in assets:
        aid = a.get("id", "?")
        miss = [f for f in REQUIRED if f not in a]
        if miss:
            bad.append(f"{aid}: missing fields {miss}")
            continue
        if a["kind"] not in KINDS:
            bad.append(f"{aid}: unknown kind {a['kind']!r}")
        if a["status"] not in STATUS:
            bad.append(f"{aid}: unknown status {a['status']!r}")
        if str(a["layer"]) not in LAYERS:
            bad.append(f"{aid}: layer must be one of {sorted(LAYERS)}")
        claimed |= _files(a)
        if a["status"] != "superseded" and not _files(a) and a["kind"] != "muse_group":
            bad.append(f"{aid}: no file matches {a['files']}")
        found = set(discover(a, code))
        for c in a["consumers"]:
            if not (ROOT / c).exists():
                bad.append(f"{aid}: declared consumer {c} does not exist")
            elif not reads(c, a["match"]):
                bad.append(f"{aid}: declared consumer {c} does not read it (no match for {a['match']})")
        tree_found = sorted(c for c in found if c.startswith(TREE_PREFIX))
        tree_decl = [c for c in a["consumers"] if c.startswith(TREE_PREFIX)]
        if a["reaches_tree"] and not tree_decl:
            bad.append(f"{aid}: reaches_tree = true but no declared consumer is under decision_trees/")
        if not a["reaches_tree"] and tree_found:
            bad.append(f"{aid}: reaches_tree = false but {tree_found[0]} (decision_trees/) reads it - fix the registry")
        if a["reaches_tree"] and str(a["layer"]) == "none":
            bad.append(f"{aid}: reaches_tree = true needs a layer 1-3")
        for c in a.get("display_only", []):
            if not (ROOT / c).exists():
                bad.append(f"{aid}: display_only file {c} does not exist")
        for pth in [a["producer"], *a.get("producer_also", [])]:
            if Path(pth).suffix in {".py", ".md", ".json", ".toml"} and not (ROOT / pth).exists():
                bad.append(f"{aid}: producer {pth} does not exist")
        orphan = not a["consumers"]
        listed = aid in allow
        if orphan and not listed and a["status"] != "superseded":
            bad.append(f"{aid}: NEW asset with no consumer (wire one, or it does not count; the allowlist cannot take new entries)")
        if listed and not orphan:
            bad.append(f"{aid}: has a consumer now - remove it from tests/asset_orphan_allowlist.txt (it only shrinks)")
    for aid in sorted(allow - set(ids)):
        bad.append(f"{aid}: in the allowlist but not in the registry - remove it")
    disc = reg.get("discovery", {})
    ignore = disc.get("ignore", [])
    for g in disc.get("globs", []):
        for p in glob.glob(str(ROOT / g), recursive=True):
            rel = str(Path(p).relative_to(ROOT))
            if Path(p).is_file() and rel not in claimed and not any(fnmatch.fnmatch(rel, ig) for ig in ignore):
                bad.append(f"unregistered asset file {rel} (matches discovery glob {g}); add an [[asset]]")
    prev, why = origin if origin is not None else _origin_allow()
    if prev is None:
        print(f"SKIP allowlist-growth check: {why}")
    elif (grown := sorted(allow - prev)):
        bad.append(f"allowlist grew against origin/main: {grown}")
    return bad


def table(reg: dict | None = None, today: _dt.date | None = None) -> str:
    reg = reg if reg is not None else load()
    today = today or _dt.date.today()
    code = _code_files()
    rows, stale_n, tree_n, orph_n = [], 0, 0, 0
    allow = allowlist()
    assets = [a for a in reg.get("asset", []) if a.get("kind") != "muse_group"]
    groups = [a for a in reg.get("asset", []) if a.get("kind") == "muse_group"]
    for a in assets:
        upd, stale = freshness(a, today)
        stale_n += stale
        tree_n += bool(a.get("reaches_tree"))
        orph_n += not a.get("consumers")
        cons = ", ".join(Path(c).name for c in a.get("consumers", [])) or "NONE"
        rows.append((a["id"], cons if len(cons) < 70 else cons[:67] + "...", "yes" if a.get("reaches_tree") else "no", f"{upd}{' STALE' if stale else ''}"))
    w = [max(len(r[i]) for r in rows + [("asset", "consumers", "tree", "updated")]) for i in range(4)]
    lines = ["  ".join(h.ljust(w[i]) for i, h in enumerate(("asset", "consumers", "tree", "updated")))]
    lines += ["  ".join(c.ljust(w[i]) for i, c in enumerate(r)) for r in rows]
    g_orph = sum(not g.get("consumers") for g in groups)
    lines.append("")
    lines.append(
        f"assets {len(assets)} (+{len(groups)} Muse spokes) | reaching a tree {tree_n} | orphans {orph_n} (+{g_orph} spokes) | stale {stale_n} | "
        f"allowlist {len(allow)}"
    )
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "check"
    reg = load()
    if cmd == "table":
        print(table(reg))
        return 0
    if cmd == "discover":
        code = _code_files()
        for a in reg["asset"]:
            if "match" in a:
                print(a["id"], "->", ", ".join(discover(a, code)) or "NONE")
        return 0
    if cmd == "orphans":
        for a in reg["asset"]:
            if not a.get("consumers") and a.get("status") != "superseded":
                print(a["id"])
        return 0
    if cmd == "check":
        print(table(reg))
        bad = problems(reg)
        for b in bad:
            print("FAIL:", b)
        print("asset registry:", "RED" if bad else "GREEN")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
