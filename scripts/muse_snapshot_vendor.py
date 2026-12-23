#!/usr/bin/env python3
"""W153.5 / B-134: vendor Muse's daily snapshot files into the repo at a PINNED archive SHA (read-only to the archive).

  python3 scripts/muse_snapshot_vendor.py --sha <40-hex> --sport nhl --kinds goalies,refs [--out DIR]   # vendor (needs gh auth; run by the window, never on the box)
  python3 scripts/muse_snapshot_vendor.py --live [--families nhl:goalies,nba:refs] [--days 45]           # W160.6: daily refresh of live/ from the archive head
  python3 scripts/muse_snapshot_vendor.py --verify [--out DIR]                                          # re-check against the manifest, no network
  python3 scripts/muse_snapshot_vendor.py --latency --days 3                                            # when Muse wrote each file (commit time); read-only

Reads the archive through ``gh api`` contents at the pin, file by file (COMMON_RULES_W153 rule 10). Never clones, never writes to the
archive. ``--sha`` has no default: this script never moves a pin by itself, and a pin bump past H-DEPTH-NHL-1's ``ab9951c`` is Earl's PREREG
amendment. BUILT OFF: nothing reads the output until PM_MUSE_SNAPSHOT_VENDOR=on and NHL_MUSE_DIR points at it (his approval, by name).

``--live`` (W160.6) is the one mode that follows the archive head, and it only ever writes ``snapshots/live/``. It resolves master to a SHA once, reads
everything at that SHA through the contents API (read-only, no clone), skips a file whose git blob id already matches, refuses a file that breaks the
family's row contract (the previous copy stays; exit 3 after everything else is written), rolls the window to ``--days``, and records the SHA, the run
clock and the archive's newest day per family in the manifest, plus ``live/HEARTBEAT.json`` (when Muse's snapshot jobs last ran) for the freshness
alarm (scripts/muse_freshness.py). A pin under ``pinned/`` is never touched. Auth is whatever ``gh`` has: in CI, GH_TOKEN = ARCHIVE_READ_TOKEN.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.archive_intake import snapshots as sn  # noqa: E402


def gh(path: str, raw: bool = False) -> bytes:
    cmd = ["gh", "api"] + (["-H", "Accept: application/vnd.github.raw"] if raw else []) + [path]
    p = subprocess.run(cmd, capture_output=True, timeout=120)
    if p.returncode != 0:
        raise RuntimeError(f"gh api {path.split('?')[0]}: {p.stderr.decode()[:160]}")
    return p.stdout


def vendor(sha: str, sport: str, kinds: tuple, out: Path) -> dict:
    if not sn.SHA_RE.match(sha):
        raise SystemExit("--sha must be a full 40-hex commit")
    listing = json.loads(gh(f"repos/{sn.ARCHIVE_REPO}/contents/L3-snapshots/{sport}?ref={sha}"))
    files, total = {}, 0
    for e in sn.wanted(listing, sport, kinds):
        if e["size"] > sn.MAX_FILE_BYTES or total + e["size"] > sn.MAX_TOTAL_BYTES:
            raise SystemExit(f"over the byte caps at {e['name']}")
        body = gh(f"repos/{sn.ARCHIVE_REPO}/contents/{e['path']}?ref={sha}", raw=True)
        if len(body) != e["size"]:
            raise SystemExit(f"size mismatch {e['name']}: {len(body)} vs {e['size']}")
        files[e["name"]] = body
        total += len(body)
    if not files:
        raise SystemExit("nothing matched: no file written")
    return sn.write_vendor(out, sha, files)


def live_refresh(families: list, out_root: Path, now: datetime, days: int = sn.LIVE_DAYS, head: str = None, fetch=None) -> dict:
    """Refresh ``out_root/<sport>/`` for the named ``sport:kind`` families at the archive head. Returns {"written": [...], "refused": [...]}.
    ``fetch(path, raw)`` defaults to ``gh``; tests pass a stub."""
    fetch = fetch or gh
    fam = []
    for f in families:
        sport, _, kind = f.strip().lower().partition(":")
        if (sport, kind) not in sn.FAMILIES:
            raise SystemExit(f"unknown family {f!r}: refused, not guessed (known: {', '.join(f'{a}:{b}' for a, b in sorted(sn.FAMILIES))})")
        fam.append((sport, kind))
    head = head or json.loads(fetch(f"repos/{sn.ARCHIVE_REPO}/branches/master"))["commit"]["sha"]
    today, stamp = now.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%dT%H:%M:%SZ")
    result = {"head": head, "written": [], "refused": [], "skipped_sports": []}
    for sport in sorted({s for s, _ in fam}):
        kinds = tuple(sorted(k for s, k in fam if s == sport))
        try:
            listing = json.loads(fetch(f"repos/{sn.ARCHIVE_REPO}/contents/L3-snapshots/{sport}?ref={head}"))
        except RuntimeError as e:
            result["skipped_sports"].append(f"{sport}: {e}")
            continue
        d = out_root / sport
        files, newest = {}, {}
        for e in sn.live_window(listing, sport, kinds, today, days):
            kind, day = sn.parse_name(e["name"])
            newest[kind] = max(newest.get(kind, ""), day)
            name = f"{kind}-{day}.jsonl"  # a -v2 re-emit is stored under the day's plain name: readers open that exact name
            local = d / name
            if local.is_file() and sn.git_blob_sha(local.read_bytes()) == e["sha"]:  # ledger-read-ok: repo-tracked snapshot file, capped at 1 MB by snapshots.MAX_FILE_BYTES
                files[name] = local.read_bytes()  # ledger-read-ok: repo-tracked snapshot file, capped at 1 MB by snapshots.MAX_FILE_BYTES
                continue
            if e["size"] > sn.MAX_FILE_BYTES:
                raise SystemExit(f"over the byte cap at {e['name']}")
            body = fetch(f"repos/{sn.ARCHIVE_REPO}/contents/{e['path']}?ref={head}", True)
            if len(body) != e["size"]:
                raise SystemExit(f"size mismatch {e['name']}: {len(body)} vs {e['size']}")
            bad = sn.validate_rows(sport, kind, body)
            if bad:
                result["refused"].append(f"{sport}/{e['name']}: {'; '.join(bad[:3])}")
                if local.is_file():
                    files[name] = local.read_bytes()  # the previous good copy stays  # ledger-read-ok: repo-tracked snapshot file, capped at 1 MB by snapshots.MAX_FILE_BYTES
                continue
            files[name] = body
        if not files:
            result["skipped_sports"].append(f"{sport}: no file in the last {days} days")
            continue
        extra = {"mode": "live", "w": "W160.6", "refreshed_at_utc": stamp, "window_days": days,
                 "families": [f"{sport}:{k}" for k in kinds], "archive_newest_day": newest,
                 "refused": result["refused"]}
        man = sn.write_vendor(d, head, files, extra=extra, prune=True)
        bad = sn.verify(d)
        if bad:
            raise SystemExit(f"manifest does not verify after write: {bad[:3]}")
        result["written"].append(f"{sport}: {len(man['files'])} files {man['total_bytes']} bytes")
    hb = sn.parse_heartbeat(fetch(f"repos/{sn.ARCHIVE_REPO}/contents/HEARTBEAT.md?ref={head}", True).decode("utf-8", "replace"), now)
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / sn.HEARTBEAT_FILE).write_text(json.dumps({"archive_sha": head, "fetched_at_utc": stamp, "snapshot_jobs_utc": hb}, indent=1, sort_keys=True) + "\n")
    return result


def latency(days: int) -> list:
    """One row per snapshot file of the last ``days`` slate days: Muse's commit time (when the file reached the archive) and the
    in-file snapshot stamp. Head of master is read for TIMING only; no file content is ingested."""
    head = json.loads(gh(f"repos/{sn.ARCHIVE_REPO}/branches/master"))["commit"]["sha"]
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    rows = []
    for sport in sn.SPORT_DIRS:
        try:
            listing = json.loads(gh(f"repos/{sn.ARCHIVE_REPO}/contents/L3-snapshots/{sport}?ref={head}"))
        except RuntimeError:
            continue
        for e in listing:
            p = sn.parse_name(e["name"])
            if not p or p[1] < since:
                continue
            cm = json.loads(gh(f"repos/{sn.ARCHIVE_REPO}/commits?sha=master&path={e['path']}&per_page=20"))
            _rows, lo, hi = sn.snapshot_range(gh(f"repos/{sn.ARCHIVE_REPO}/contents/{e['path']}?ref={head}", raw=True))
            rows.append({"sport": sport, "kind": p[0], "day": p[1], "bytes": e["size"], "snapshot_first": lo, "snapshot_last": hi,
                         "commits_utc": sorted(c["commit"]["committer"]["date"] for c in cm), "archive_head": head})
    return sorted(rows, key=lambda r: (r["day"], r["sport"], r["kind"]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sha")
    ap.add_argument("--sport", choices=sn.SPORT_DIRS)
    ap.add_argument("--kinds", default="goalies,refs")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--latency", action="store_true")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--families", default=",".join(f"{a}:{b}" for a, b in sorted(sn.FAMILIES)))
    ap.add_argument("--now", help="ISO UTC clock override (tests)")
    ap.add_argument("--days", type=int, default=None, help="--latency: slate days (default 3); --live: window (default 45)")
    a = ap.parse_args()
    if a.latency:
        print(json.dumps(latency(a.days or 3), indent=1))
        return 0
    if a.live:
        now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
        r = live_refresh([f for f in a.families.split(",") if f.strip()], a.out or sn.LIVE_ROOT, now, a.days or sn.LIVE_DAYS)
        print(f"LIVE sha={r['head'][:10]} written={r['written']} skipped={r['skipped_sports']}")
        for x in r["refused"]:
            print("REFUSED", x)
        return 3 if r["refused"] else 0
    if a.verify:
        dirs = [a.out] if a.out else sorted(sn.LIVE_ROOT.glob("*")) + sorted(sn.PINNED_ROOT.glob("*"))
        bad = [(d.name, p) for d in dirs if d.is_dir() for p in sn.verify(d)]
        print("VERIFY", "clean" if not bad else bad)
        return 0 if not bad else 1
    if not (a.sha and a.sport):
        ap.error("--sha and --sport are required to vendor")
    out = a.out or sn.LIVE_ROOT / a.sport  # a pin is written only with an explicit --out under pinned/<test-id>/
    man = vendor(a.sha, a.sport, tuple(a.kinds.split(",")), out)
    print(f"VENDORED sha={man['archive_sha'][:10]} files={len(man['files'])} bytes={man['total_bytes']} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
