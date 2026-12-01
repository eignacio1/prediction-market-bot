#!/usr/bin/env python3
"""W136.1 archive intake: vendor selected Muse archive tables at a PINNED archive SHA (point in time).

Source: eignacio1/sports-intel-archive (private), read through ``gh api`` raw contents at an explicit commit SHA
(HEAD moves daily; a pin is the only reproducible read). Never a clone.

Family vendored: NBA player defense dashboard, ``L3-split/nba/defense-dashboard-<season>.claims.jsonl``
(strict gate clean, STATUS_ARCHIVE R-043). The upstream file is ~50 MB (5 claim rows per player per category, each row carrying
the NBA.com glossary), over the 5 MB per-file cap. So we vendor a COMPACT PROJECTION: one row per (player, category) with the
five published values copied verbatim (no recomputation), the date each describes (``asof``, ``source_date``), the claim ids,
and the sha256 of the upstream file. Deviation from "copy the claims file" is recorded in the manifest.

Every row is verification REPORTED upstream: it feeds candidate shadow splits only, never a model (archive_splits.py).

Usage: python3 scripts/archive_intake.py --sha <40-hex> [--season 2025-26] [--out qualitative_data/archive_vendor]
       python3 scripts/archive_intake.py --verify      # re-check vendored files against the manifest, no network
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "eignacio1/sports-intel-archive"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "qualitative_data" / "archive_vendor"
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_TOTAL_BYTES = 20 * 1024 * 1024
MAX_UPSTREAM_BYTES = 120 * 1024 * 1024

FAMILY = "nba_defense_dashboard"
CATS = {  # upstream split label -> short key
    "defense dashboard: Overall": "overall",
    "defense dashboard: 2 Pointers": "2pt",
    "defense dashboard: 3 Pointers": "3pt",
    "defense dashboard: Less Than 6 Ft": "lt6",
    "defense dashboard: Less Than 10 Ft": "lt10",
    "defense dashboard: Greater Than 15 Ft": "gt15",
}
METRICS = {  # upstream metric prefix -> projected field
    "frequency %": "freq",
    "defended field goals made": "dfgm",
    "defended field goals attempted": "dfga",
    "defended field goal percentage": "dfg_pct",
    "defended FG% minus": "diff_pct",
}
_SHA = re.compile(r"^[0-9a-f]{40}$")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch_raw(sha: str, path: str) -> bytes:
    p = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw",
                        f"repos/{REPO}/contents/{path}?ref={sha}"], capture_output=True, check=False)
    if p.returncode != 0:
        raise SystemExit(f"gh api failed for {path}@{sha}: {p.stderr.decode()[:300]}")
    if len(p.stdout) > MAX_UPSTREAM_BYTES:
        raise SystemExit(f"upstream {path} exceeds {MAX_UPSTREAM_BYTES} bytes")
    return p.stdout


def _metric_field(metric: str) -> str | None:
    for pre, f in METRICS.items():
        if metric.startswith(pre):
            return f
    return None


def project(raw: bytes) -> list[dict]:
    """Upstream claim rows -> one row per (player, category). Values verbatim; unknown shapes are skipped and counted."""
    rows: dict[tuple, dict] = {}
    for line in raw.decode("utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        cat = CATS.get(r.get("split"))
        field = _metric_field(str(r.get("metric", "")))
        if cat is None or field is None or r.get("value") is None:
            continue
        key = (r["player"], cat)
        o = rows.setdefault(key, {"player": r["player"], "team": r.get("team"), "cat": cat, "asof": r["asof"],
                                  "source_date": r["source_date"], "season": r.get("applies_to"), "ids": []})
        # one (asof, source_date) per (player, cat): the latest source_date (a re-scrape never moves an earlier one back)
        if (r["source_date"], r["asof"]) > (o["source_date"], o["asof"]):
            o["source_date"], o["asof"] = r["source_date"], r["asof"]
        o[field] = r["value"]
        o["ids"].append(r["id"].rsplit("-", 1)[-1])
        m = re.search(r"GP (\d+)", r.get("notes") or "")
        if m:
            o["gp"] = int(m.group(1))
    out = sorted(rows.values(), key=lambda x: (x["cat"], x["player"]))
    for o in out:
        o["ids"] = sorted(set(o["ids"]), key=int)
    return out


def write_jsonl(path: Path, rows: list[dict]) -> bytes:
    body = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows).encode()
    if len(body) > MAX_FILE_BYTES:
        raise SystemExit(f"{path.name} is {len(body)} bytes, over the {MAX_FILE_BYTES} per-file cap (split by season)")
    path.write_bytes(body)
    return body


def intake(sha: str, season: str, out: Path) -> dict:
    if not _SHA.match(sha):
        raise SystemExit("--sha must be a full 40-hex commit SHA (a pin, not a branch name)")
    up_path = f"L3-split/nba/defense-dashboard-{season}.claims.jsonl"
    raw = fetch_raw(sha, up_path)
    rows = project(raw)
    if not rows:
        raise SystemExit("projection produced no rows; refusing to vendor an empty family")
    d = out / "nba"
    d.mkdir(parents=True, exist_ok=True)
    fname = f"defense_dashboard_{season}.jsonl"
    body = write_jsonl(d / fname, rows)
    entry = {"path": f"nba/{fname}", "bytes": len(body), "sha256": sha256_bytes(body), "rows": len(rows),
             "players": len({r["player"] for r in rows}), "upstream_path": up_path,
             "upstream_bytes": len(raw), "upstream_sha256": sha256_bytes(raw),
             "asof": sorted({r["asof"] for r in rows}), "source_date": sorted({r["source_date"] for r in rows}),
             "verification": "REPORTED (upstream); strict gate clean per STATUS_ARCHIVE R-043"}
    manifest = {
        "archive_repo": REPO, "archive_sha": sha, "family": FAMILY, "w": "W136.1",
        "deviation": ("Upstream claims files exceed the 5 MB per-file cap (defense dashboard ~50 MB / season), so a compact "
                      "projection is vendored: one row per (player, category), the five published values copied verbatim, "
                      "ids = upstream claim-id suffixes. Upstream sha256 is recorded so the projection is re-derivable."),
        "point_in_time": "a game dated D may use a row only if asof < D and source_date <= D (archive_splits.py)",
        "files": [entry], "total_bytes": entry["bytes"],
    }
    if manifest["total_bytes"] > MAX_TOTAL_BYTES:
        raise SystemExit("total vendored size over the 20 MB cap")
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def verify(out: Path) -> list[str]:
    errs: list[str] = []
    mp = out / "MANIFEST.json"
    if not mp.exists():
        return ["MANIFEST.json missing"]
    m = json.loads(mp.read_text())
    if not _SHA.match(m.get("archive_sha", "")):
        errs.append("manifest archive_sha is not a 40-hex pin")
    total = 0
    for f in m["files"]:
        p = out / f["path"]
        if not p.exists():
            errs.append(f"missing {f['path']}")
            continue
        b = p.read_bytes()
        total += len(b)
        if len(b) > MAX_FILE_BYTES:
            errs.append(f"{f['path']} over per-file cap")
        if sha256_bytes(b) != f["sha256"] or len(b) != f["bytes"]:
            errs.append(f"{f['path']} does not match manifest")
    if total > MAX_TOTAL_BYTES:
        errs.append("total over cap")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sha")
    ap.add_argument("--season", default="2025-26")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    if a.verify:
        e = verify(out)
        print("OK" if not e else "\n".join(e))
        return 1 if e else 0
    if not a.sha:
        ap.error("--sha required")
    m = intake(a.sha, a.season, out)
    f = m["files"][0]
    print(f"vendored {f['path']} {f['bytes']} bytes, {f['rows']} rows, {f['players']} players @ {a.sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
