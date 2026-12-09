#!/usr/bin/env python3
"""W153.5 / B-134: vendor Muse's daily snapshot files into the repo at a PINNED archive SHA (read-only to the archive).

  python3 scripts/muse_snapshot_vendor.py --sha <40-hex> --sport nhl --kinds goalies,refs [--out DIR]   # vendor (needs gh auth; run by the window, never on the box)
  python3 scripts/muse_snapshot_vendor.py --verify [--out DIR]                                          # re-check against the manifest, no network
  python3 scripts/muse_snapshot_vendor.py --latency --days 3                                            # when Muse wrote each file (commit time); read-only

Reads the archive through ``gh api`` contents at the pin, file by file (COMMON_RULES_W153 rule 10). Never clones, never writes to the
archive. ``--sha`` has no default: this script never moves a pin by itself, and a pin bump past H-DEPTH-NHL-1's ``ab9951c`` is Earl's PREREG
amendment. BUILT OFF: nothing reads the output until PM_MUSE_SNAPSHOT_VENDOR=on and NHL_MUSE_DIR points at it (his approval, by name).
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
    ap.add_argument("--days", type=int, default=3)
    a = ap.parse_args()
    if a.latency:
        print(json.dumps(latency(a.days), indent=1))
        return 0
    if a.verify:
        bad = [(d.name, p) for d in ([a.out] if a.out else sorted(sn.VENDOR_ROOT.glob("*"))) if d.is_dir() for p in sn.verify(d)]
        print("VERIFY", "clean" if not bad else bad)
        return 0 if not bad else 1
    if not (a.sha and a.sport):
        ap.error("--sha and --sport are required to vendor")
    out = a.out or sn.VENDOR_ROOT / a.sport
    man = vendor(a.sha, a.sport, tuple(a.kinds.split(",")), out)
    print(f"VENDORED sha={man['archive_sha'][:10]} files={len(man['files'])} bytes={man['total_bytes']} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
