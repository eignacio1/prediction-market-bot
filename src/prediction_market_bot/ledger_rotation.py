"""W144.5 / GG-2049: rotate the CLOSED prefix of a live, append-only JSONL ledger into immutable gzip segments, offline, under the writer's
own lock. ADR-0079 (PROPOSED) item 4 holds: the writer is not touched -- it keeps appending one line to ``X.jsonl`` (``CellLedger.append``
opens the path fresh for every row, so replacing the file is invisible to it) -- only this job changes the layout.

What one rotation does to ``<dir>/X.jsonl`` (rows carry ``ts_utc``):
  1. (no lock) find the longest PREFIX of rows whose UTC date is older than ``keep_days`` days; stop at the first newer or unparseable row, so
     row ORDER is never changed. gzip it to ``<dir>/segments/X/NNNNNN_<first>_<last>.jsonl.gz.tmp`` and read it back.
  2. (writer lock ``X.jsonl.lock``, exclusive) re-hash the live file's prefix (append-only, so unchanged unless something rewrote it -- then
     abort), copy the rest to ``X.jsonl.rot.tmp``, and require sha256(segment as decompressed + rest) == sha256(live file before). Only then:
     PENDING marker, rename segment into place, rename the rest over ``X.jsonl``, index line, drop the marker.
  3. Nothing is deleted. Segments are immutable. ``verify`` re-hashes every segment against ``INDEX.jsonl``.
Every reader goes through ``io_jsonl.iter_ledger_lines`` / ``ledger_files`` / ``ledger_tail_lines`` and sees the pre-rotation bytes."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from prediction_market_bot.atomic_io import file_lock
from prediction_market_bot.io_jsonl import PENDING, SEG_DIRNAME, seg_dir

KEEP_DAYS = 3                                   # the live file keeps today and the 3 days before it
MIN_PREFIX_BYTES = 1 << 20                      # not worth a segment under 1 MB
FREE_MARGIN = 200 * 1024 * 1024
HEAD_BYTES = 65536
# The four EXP-047 families named by W144.5 (base, C2, S, PAM5). C1 is covered by the same readers; add it here when it is worth it.
DIRS = ("exp_output/PREGAME_SHADOW_EXP047", "exp_output/PREGAME_SHADOW_EXP047_C2", "exp_output/PREGAME_SHADOW_EXP047_S",
        "exp_output/PREGAME_SHADOW_EXP047_PAM5")
PATTERN = "NBAENG_*.jsonl"
_TS = re.compile(rb'"ts_utc":\s*"(\d{4}-\d{2}-\d{2})')


def row_date(line: bytes) -> Optional[str]:
    """UTC date (YYYY-MM-DD) of a row, or None when it has none we can read (that row stops a prefix)."""
    m = _TS.search(line[:400])
    if m:
        return m.group(1).decode()
    try:
        v = json.loads(line)["ts_utc"]
        return str(v)[:10] if re.match(r"\d{4}-\d{2}-\d{2}", str(v)) else None
    except (ValueError, KeyError, TypeError):
        return None


def find_prefix(path: Path, cutoff: str) -> Optional[dict]:
    """{'bytes','rows','first','last'} of the longest prefix of complete rows dated < ``cutoff``; None when empty."""
    n = rows = 0
    first = last = None
    with open(path, "rb") as fh:
        for raw in fh:
            if not raw.endswith(b"\n"):
                break                       # a torn / in-flight last line is never rotated
            if raw.strip():
                d = row_date(raw)
                if d is None or d >= cutoff:
                    break
                first, last = first or d, d
                rows += 1
            n += len(raw)
    return {"bytes": n, "rows": rows, "first": first, "last": last} if rows else None


def _next_seq(sd: Path) -> int:
    seqs = [int(x[:6]) for x in os.listdir(sd) if re.match(r"\d{6}_.*\.jsonl\.gz$", x)] if sd.is_dir() else []
    return (max(seqs) + 1) if seqs else 1


def _sha_file(path, nbytes=None) -> str:
    h, left = hashlib.sha256(), nbytes
    with open(path, "rb") as fh:
        while left is None or left > 0:
            b = fh.read(1 << 20 if left is None else min(1 << 20, left))
            if not b:
                break
            h.update(b)
            left = None if left is None else left - len(b)
    return h.hexdigest()


def recover(path: Path) -> Optional[str]:
    """Finish or undo a rotation a crash interrupted (PENDING marker present). Returns what it did, or None."""
    sd = seg_dir(path)
    pf = sd / PENDING
    if not pf.exists():
        return None
    pend = json.loads(pf.read_text())  # ledger-read-ok: PENDING marker, < 1 KB
    seg = sd / pend["segment"]
    with open(path, "rb") as fh:
        head = fh.read(pend["head_bytes"])
    if hashlib.sha256(head).hexdigest() == pend["head_sha256"]:      # live not swapped: undo (the live file still holds every row)
        if seg.exists():
            seg.unlink()
        pf.unlink()
        return "undone: %s removed, live file untouched" % pend["segment"]
    _index(sd, pend["index_row"])                                     # live swapped: the segment is real, index line may be missing
    pf.unlink()
    return "completed: %s indexed" % pend["segment"]


def _index(sd: Path, row: dict) -> None:
    ix = sd / "INDEX.jsonl"
    have = set()
    if ix.exists():
        have = {json.loads(l)["segment"] for l in ix.read_text().splitlines() if l.strip()}   # ledger-read-ok: segment index, one line per segment
    if row["segment"] not in have:
        with open(ix, "a") as fh:
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            os.fsync(fh.fileno())


def rotate_file(path: Path, now: datetime, keep_days: int = KEEP_DAYS, apply: bool = True) -> dict:
    """Rotate one live ledger. Returns a report dict; ``status`` is rotated / nothing / skipped / planned / FAILED."""
    path = Path(path)
    cutoff = (now.astimezone(timezone.utc) - timedelta(days=keep_days)).strftime("%Y-%m-%d")
    rep = {"file": str(path), "cutoff": cutoff, "status": "nothing"}
    if not path.exists():
        return rep
    if apply and (seg_dir(path) / PENDING).exists():
        with file_lock(path):
            rep["recovered"] = recover(path)
    pre = find_prefix(path, cutoff)
    if not pre or pre["bytes"] < MIN_PREFIX_BYTES:
        rep["prefix"] = pre
        return rep
    rep["prefix"] = pre
    size0 = path.stat().st_size
    if not apply:
        rep["status"] = "planned"
        return rep
    sd = seg_dir(path)
    sd.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(sd).free < pre["bytes"] // 2 + (size0 - pre["bytes"]) + FREE_MARGIN:
        rep["status"] = "skipped: not enough free space to stage"
        return rep
    name = "%06d_%s_%s.jsonl.gz" % (_next_seq(sd), pre["first"], pre["last"])
    seg, segtmp, resttmp = sd / name, sd / (name + ".tmp"), Path(str(path) + ".rot.tmp")
    try:
        # 1. outside the lock: compress the closed prefix, hash it, read it back
        hp = hashlib.sha256()
        with open(path, "rb") as src, open(segtmp, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=6, mtime=0) as gz:
            left = pre["bytes"]
            while left > 0:
                b = src.read(min(1 << 20, left))
                if not b:
                    raise OSError("file shrank while compressing")
                hp.update(b)
                gz.write(b)
                left -= len(b)
        with gzip.open(segtmp, "rb") as back:
            if _sha_stream(back) != hp.hexdigest():
                raise OSError("segment read-back sha mismatch")
        # 2. under the writer's lock: confirm, build the remainder, compare whole-file shas, swap
        with file_lock(path):
            size1 = path.stat().st_size
            if size1 < pre["bytes"]:
                raise OSError("live file is shorter than the prefix; something rewrote it")
            whole, check = hashlib.sha256(), hashlib.sha256()
            with gzip.open(segtmp, "rb") as back:
                while True:
                    b = back.read(1 << 20)
                    if not b:
                        break
                    check.update(b)
            with open(path, "rb") as src, open(resttmp, "wb") as rest:
                left = pre["bytes"]
                head = b""
                while left > 0:
                    b = src.read(min(1 << 20, left))
                    whole.update(b)
                    if len(head) < HEAD_BYTES:
                        head += b[:HEAD_BYTES - len(head)]
                    left -= len(b)
                if whole.hexdigest() != hp.hexdigest():
                    raise OSError("prefix changed since it was compressed; aborted, nothing swapped")
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    whole.update(b)
                    check.update(b)
                    rest.write(b)
                rest.flush()
                os.fsync(rest.fileno())
            if whole.hexdigest() != check.hexdigest():
                raise OSError("segment + remainder != original (sha)")
            idx = {"segment": name, "rows": pre["rows"], "bytes_plain": pre["bytes"], "bytes_gz": segtmp.stat().st_size,
                   "sha256_plain": hp.hexdigest(), "first": pre["first"], "last": pre["last"], "live_sha256_before": whole.hexdigest(),
                   "live_bytes_before": size1, "rotated_at": now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
            (sd / PENDING).write_text(json.dumps({"segment": name, "head_bytes": len(head), "head_sha256": hashlib.sha256(head).hexdigest(),
                                                  "index_row": idx}))
            os.replace(segtmp, seg)
            os.replace(resttmp, path)
            _index(sd, idx)
            (sd / PENDING).unlink()
        rep.update(status="rotated", segment=name, rows=pre["rows"], bytes_plain=pre["bytes"], bytes_gz=idx["bytes_gz"],
                   freed=pre["bytes"] - idx["bytes_gz"])
    except OSError as e:
        for t in (segtmp, resttmp):
            if t.exists():
                t.unlink()
        rep.update(status="FAILED", error=str(e))
    return rep


def _sha_stream(fh) -> str:
    h = hashlib.sha256()
    while True:
        b = fh.read(1 << 20)
        if not b:
            return h.hexdigest()
        h.update(b)


def digest(path: Path) -> dict:
    """{'rows','bytes','sha256'} of the UNION (segments then live) -- equal before and after any rotation of the same ledger."""
    from prediction_market_bot.io_jsonl import _open_union
    h, rows, n = hashlib.sha256(), 0, 0
    for fh in _open_union(path):
        with fh:
            while True:
                b = fh.read(1 << 20)
                if not b:
                    break
                h.update(b)
                n += len(b)
                rows += b.count(b"\n")
    return {"rows": rows, "bytes": n, "sha256": h.hexdigest()}


def verify(path: Path) -> list:
    """Problems with the segments of ``path`` (empty list = every segment matches its index line and the index lists every segment)."""
    sd, bad = seg_dir(path), []
    if not sd.is_dir():
        return bad
    ix = sd / "INDEX.jsonl"
    rows = [json.loads(l) for l in ix.read_text().splitlines() if l.strip()] if ix.exists() else []   # ledger-read-ok: segment index
    by = {r["segment"]: r for r in rows}
    for n in sorted(x for x in os.listdir(sd) if x.endswith(".jsonl.gz")):
        r = by.get(n)
        if r is None:
            bad.append("%s: not in INDEX.jsonl" % n)
            continue
        with gzip.open(sd / n, "rb") as fh:
            h, c = hashlib.sha256(), 0
            for raw in fh:
                h.update(raw)
                c += 1
        if h.hexdigest() != r["sha256_plain"] or c != r["rows"]:
            bad.append("%s: sha/rows differ from the index" % n)
    for n in by:
        if not (sd / n).exists():
            bad.append("%s: indexed but missing" % n)
    if (sd / PENDING).exists():
        bad.append("PENDING marker present (a rotation was interrupted; the next run recovers it)")
    return bad


def targets(root: Path) -> list:
    out = []
    for d in DIRS:
        out += sorted((root / d).glob(PATTERN))
    return out


def run(root: Path, now: datetime, apply: bool = False) -> list:
    reps = [rotate_file(p, now, apply=apply) for p in targets(root)]
    for r in reps:
        if r["status"] == "rotated":
            r["verify"] = verify(Path(r["file"]))
    return reps


def render(reps: list) -> str:
    L = ["# ledger_rotation (%s)" % ("APPLIED" if any(r["status"] in ("rotated", "FAILED") for r in reps) else "dry run / nothing to do")]
    for r in reps:
        pre = r.get("prefix") or {}
        L.append("%-9s %s  cutoff<%s  rows=%s bytes=%s %s" % (
            r["status"], os.path.relpath(r["file"]), r["cutoff"], pre.get("rows", 0), pre.get("bytes", 0),
            ("freed=%d error=%s" % (r.get("freed", 0), r.get("error", ""))) if r["status"] in ("rotated", "FAILED") else ""))
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verify", action="store_true", help="re-hash every segment against its index; nonzero exit on any problem")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    if a.verify:
        bad = [b for p in targets(root) for b in ["%s: %s" % (p.name, x) for x in verify(p)]]
        print("\n".join(bad) or "all segments verify")
        return 1 if bad else 0
    reps = run(root, datetime.now(timezone.utc), apply=a.apply)
    print(render(reps))
    return 1 if any(r["status"] == "FAILED" for r in reps) else 0


if __name__ == "__main__":
    sys.exit(main())
