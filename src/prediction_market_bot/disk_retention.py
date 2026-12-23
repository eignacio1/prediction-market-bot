"""W118.4 / B-102 Part B: disk retention as code. Append-only evidence is NEVER deleted -- old files are gzip-compressed, verified, then
the plain copy is replaced. Nothing here runs unless a person/cron calls ``--apply``; ``--dry-run`` (the default) changes nothing.

Safety rules (each one tested in tests/test_w118_4_retention.py):
  * only files not modified for ``min_age_days`` (an appender never has its file swapped under it);
  * the .gz is written to ``<name>.gz.tmp``, read back, its sha256 of the DECOMPRESSED bytes must equal the original's, and only then
    is the tmp renamed and the plain file removed -- so a reader that opens the decompressed stream sees byte-identical content
    (``Store.digest()`` hashes those bytes and is unchanged);
  * a target is compressed only when ``readers_verified`` is True: every reader of that tree reads ``X`` or ``X.gz`` through
    ``dated_files`` / ``open_text`` below. Targets whose readers are not taught yet are listed as HELD with the bytes they would free;
  * not enough free space to stage the .gz -> skip that file (reported), never half-write.

Readers: ``open_text(path)`` opens ``path`` or ``path + '.gz'`` transparently; ``dated_files(dir, pattern)`` lists the files matching a
glob (pattern WITHOUT the .gz suffix) once each, whether stored plain or gzipped.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import zlib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional

try:
    import tomllib
except ImportError:      # Python < 3.11 (developer Macs)
    import tomli as tomllib

GZ = ".gz"
SAMPLE_BYTES = 4 * 1024 * 1024
JOURNAL_CAP = "200M"
JOURNAL_DIR = "/var/log/journal"


# ---------------------------------------------------------------- reader helpers (implemented in io_jsonl; names kept for existing readers)
from prediction_market_bot.io_jsonl import jsonl_files as dated_files  # noqa: E402,F401  (pattern WITHOUT .gz; plain names)
from prediction_market_bot.io_jsonl import resolve  # noqa: E402,F401
from prediction_market_bot.io_jsonl import open_jsonl as open_text  # noqa: E402,F401


def read_bytes(path) -> bytes:
    with open_text(path, "rb") as fh:
        return fh.read()


# ---------------------------------------------------------------- policy
@dataclass(frozen=True)
class Target:
    name: str
    pattern: str               # glob under the project root (plain names; the .gz is what we create)
    min_age_days: float
    readers_verified: bool
    note: str
    season_gate: str = ""      # RUNTIME_REGISTRY.toml component key that must say status = "paused" (W171.3)


REGISTRY = "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml"
_T4 = "systemd|t4-mlb.service"
_T4_NOTE = ("W171.3: only while RUNTIME_REGISTRY.toml says t4-mlb is paused and the file is 7 days unchanged; every src/ + scripts/ reader "
            "reads plain or .gz (tests/test_w171_3_disk.py); appenders open in append mode and start a new plain file")


def season_paused(root: Path, key: str) -> bool:
    """True only when the registry says ``key`` is paused. Unreadable registry or unknown key = False (nothing is compressed)."""
    try:
        with open(root / REGISTRY, "rb") as fh:
            comps = tomllib.load(fh).get("component", [])
    except (OSError, ValueError):
        return False
    return any(c.get("key") == key and c.get("status") == "paused" for c in comps)


POLICY = (
    Target("kalshi_history_raw", "exp_output/KALSHI_HISTORY/raw/raw_????-??-??.jsonl", 3, True,
           "read by board_survey_sports_store.Store + gate.done_keys + thin_markets/efficiency.load via dated_files/open_text"),
    Target("kalshi_history_thin_raw", "exp_output/KALSHI_HISTORY/thin/raw_????-??-??.jsonl", 3, True,
           "same Store reader; kalshi_thin_history_fetch writes through Store"),
    Target("json_bak", "logs/*.json.bak", 14, True, "one-off migration backups; no reader"),
    Target("price_archive", "exp_output/PRICE_ARCHIVE/prices_????-??-??.jsonl", 14, True,
           "W119.4: every reader converted to io_jsonl (tests/test_w119_4_readers.py audits scripts/, 12_EXPLORATORY/, src/); the newest day stays plain"),
    Target("price_archive_depth", "exp_output/PRICE_ARCHIVE/depth_????-??-??.jsonl", 14, True,
           "W119.4: depth_* readers converted with prices_* (same audit)"),
    Target("frozen_evidence_check_pre", "12_EXPLORATORY/frozen_evidence_check/_cache/pre/*/prices_????-??-??.jsonl", 7, True,
           "W119.4: repro.py / resume.py / ladder_ride.load read via io_jsonl; subset + shard symlinks are made under the .gz name"),
    Target("data_offload_manifest", "exp_output/DATA_OFFLOAD/*/manifest_????-??.jsonl", 45, True,
           "W128.5: only scripts/data_offload.py Manifest reads these, and it globs manifest_????-??.jsonl* and opens .gz; the data files themselves are written gzip already"),
    Target("thin_capture_books", "exp_output/KALSHI_HISTORY/thin_capture/books_????-??-??.jsonl", 3, True,
           "W143.5 (GG-2049): one file per UTC day, closed after its day; readers = depth_stats.py (io_jsonl) and the capture's own byte cap (counts *.jsonl*); ~14% of plain size"),
    Target("thin_capture_candles", "exp_output/KALSHI_HISTORY/thin_capture/candles_????-??-??.jsonl", 3, True,
           "W143.5 (GG-2049): same store and readers as thin_capture_books; ~4% of plain size"),
    Target("ride_board_decisions", "logs/ride_board/decisions*.jsonl", 3, True,
           "W171.3: one file per UTC day (+ the closed pre-W171.3 decisions.jsonl); readers = state_of_the_bot and silent_arms, both plain or .gz"),
    Target("mlb_t4_audit", "logs/audit_mlb_t4.jsonl", 7, True, _T4_NOTE, _T4),
    Target("mlb_t4_edge_decisions", "logs/audit_mlb_t4_edge_decisions.jsonl", 7, True, _T4_NOTE, _T4),
    Target("mlb_t4_cycle_log", "logs/t4_mlb_cycle_log.jsonl", 7, True, _T4_NOTE, _T4),
    Target("mlb_t4_cron_log", "logs/t4_mlb_live_cron.log", 7, True, _T4_NOTE, _T4),
    Target("mlb_audit", "logs/audit_mlb.jsonl", 7, True, _T4_NOTE, _T4),
    Target("kalshi_history_rebuilt", "exp_output/KALSHI_HISTORY/rebuilt_*/candles/*.jsonl", 14, False,
           "HELD: analytics/kalshi_history.py reads these by byte offset (seek)"),
    Target("pregame_shadow_ledgers", "exp_output/PREGAME_SHADOW*/*.jsonl", 30, False,
           "HELD: 29 readers incl. live appenders (pregame_shadow/ledger.py), silent_arms and calibration_engine tails; the .lock siblings show them open"),
    Target("mlb_inplay_logs", "logs/t4_mlb_live*.log", 30, False,
           "HELD: 'idle' is not provable from file age while the cron still appends; needs a season-gated reader audit (MLB returns 2027)"),
    Target("audit_ledgers", "logs/audit_*.jsonl", 30, False,
           "HELD: live audit ledgers, many readers; MLB is idle until 2027 but the files are append-open"),
)


def _sha_stream(fh, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    while True:
        b = fh.read(chunk)
        if not b:
            return h.hexdigest()
        h.update(b)


def estimate_saved(path: str) -> int:
    """Bytes freed if compressed, estimated from a zlib pass over the first 4 MB (ratio applied to the whole file)."""
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        sample = fh.read(SAMPLE_BYTES)
    if not sample:
        return 0
    ratio = len(zlib.compress(sample, 6)) / len(sample)
    return max(0, int(size * (1 - ratio)))


def candidates(root: Path, now: datetime, targets=POLICY) -> list:
    """[(Target, path, size, age_days)] for every plain file matching a target that is old enough, sorted by size."""
    out = []
    seen = set()               # the first target that claims a file owns it (the MLB targets overlap two HELD globs)
    ts = now.timestamp()
    for t in targets:
        for p in glob.glob(str(root / t.pattern)):
            if p in seen or os.path.islink(p) or not os.path.isfile(p):
                continue
            st = os.stat(p)
            age = (ts - st.st_mtime) / 86400.0
            if age >= t.min_age_days:
                seen.add(p)
                out.append((t, p, st.st_size, age))
    out.sort(key=lambda r: -r[2])
    return out


def compress_verified(path: str, free_margin: int = 200 * 1024 * 1024) -> tuple:
    """gzip ``path`` -> ``path.gz`` with a sha256 round trip, then remove ``path``. Returns (ok, message, bytes_freed)."""
    size = os.path.getsize(path)
    free = shutil.disk_usage(os.path.dirname(path)).free
    if free < size // 2 + free_margin:
        return False, "skipped: only %d MB free to stage the .gz" % (free >> 20), 0
    tmp, dst = path + ".gz.tmp", path + GZ
    if os.path.exists(dst):    # W171.3: an appender restarted a plain file; replacing the .gz would destroy the archived rows
        return False, "skipped: %s already exists; original kept" % os.path.basename(dst), 0
    mtime = os.stat(path).st_mtime
    try:
        with open(path, "rb") as src, open(tmp, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=6, mtime=0) as gz:
            h = hashlib.sha256()
            while True:
                b = src.read(1 << 20)
                if not b:
                    break
                h.update(b)
                gz.write(b)
        with gzip.open(tmp, "rb") as back:
            if _sha_stream(back) != h.hexdigest():
                os.unlink(tmp)
                return False, "verify FAILED (sha mismatch); original kept", 0
        if os.stat(path).st_mtime != mtime or os.path.getsize(path) != size:
            os.unlink(tmp)
            return False, "skipped: file changed while compressing; original kept", 0
        os.replace(tmp, dst)
        os.utime(dst, (mtime, mtime))
        os.unlink(path)
    except OSError as e:
        if os.path.exists(tmp):
            os.unlink(tmp)
        return False, "error: %s; original kept" % e, 0
    return True, "compressed", size - os.path.getsize(dst)


def journal_usage_bytes() -> Optional[int]:
    """Bytes under /var/log/journal (None when absent)."""
    if not os.path.isdir(JOURNAL_DIR):
        return None
    out = subprocess.run(["du", "-sk", JOURNAL_DIR], capture_output=True, text=True).stdout.split("\t")[0]
    return int(out) * 1024 if out.isdigit() else None


def parse_size(s: str) -> int:
    return int(s[:-1]) * {"K": 1 << 10, "M": 1 << 20, "G": 1 << 30}[s[-1].upper()]


def plan(root: Path, now: datetime, targets=POLICY) -> dict:
    """Pure read: what ``--apply`` would do. {'compress': [...], 'held': [...], 'journal': {...}, totals}."""
    comp, held = [], []
    for t, p, size, age in candidates(root, now, targets):
        row = {"target": t.name, "path": os.path.relpath(p, root), "bytes": size, "age_days": round(age, 1), "saved": estimate_saved(p)}
        gate = not t.season_gate or season_paused(root, t.season_gate)
        note = t.note if gate else "HELD: season gate closed (%s is not paused in the registry)" % t.season_gate
        (comp if t.readers_verified and gate else held).append(row | {"note": note})
    ju = journal_usage_bytes()
    cap = parse_size(JOURNAL_CAP)
    j = {"usage": ju, "cap": cap, "saved": max(0, ju - cap) if ju else 0}
    rot = rotation_plan(root, now) if targets is POLICY else []
    return {"compress": comp, "held": held, "journal": j, "rotate": rot, "saved_rotate": sum(r["saved"] for r in rot),
            "saved_compress": sum(r["saved"] for r in comp), "saved_held": sum(r["saved"] for r in held), "saved_journal": j["saved"]}


def rotation_plan(root: Path, now: datetime) -> list:
    """W144.5: closed-prefix rotation of the four EXP-047 ledger families (see ledger_rotation). Pure read."""
    from prediction_market_bot import ledger_rotation as LR
    out = []
    for p in LR.targets(root):
        r = LR.rotate_file(p, now, apply=False)
        pre = r.get("prefix")
        if r["status"] == "planned" and pre:
            size = os.path.getsize(p)
            out.append({"path": os.path.relpath(p, root), "bytes": pre["bytes"], "rows": pre["rows"],
                        "saved": int(estimate_saved(str(p)) * pre["bytes"] / max(size, 1))})
    return out


def apply(root: Path, now: datetime, targets=POLICY) -> list:
    """Compress every verified-reader candidate, one file at a time, oldest-largest first. Returns [(path, ok, msg, freed)]."""
    res = []
    for t, p, _size, _age in candidates(root, now, targets):
        if not t.readers_verified or (t.season_gate and not season_paused(root, t.season_gate)):
            continue
        ok, msg, freed = compress_verified(p)
        res.append((os.path.relpath(p, root), ok, msg, freed))
    return res


def _mb(n: float) -> str:
    return "%.1f MB" % (n / 1048576.0)


def render(pl: dict) -> str:
    L = ["# disk_retention dry run (changes nothing)", "", "## would compress (readers verified): %d files, ~%s freed" % (
        len(pl["compress"]), _mb(pl["saved_compress"]))]
    L += ["%10s -> saves ~%10s  age %5.1fd  %s" % (_mb(r["bytes"]), _mb(r["saved"]), r["age_days"], r["path"]) for r in pl["compress"][:40]]
    L += ["", "## held (readers not taught yet): %d files, ~%s would free once they are" % (len(pl["held"]), _mb(pl["saved_held"]))]
    L += ["%10s -> ~%10s  %-24s %s" % (_mb(r["bytes"]), _mb(r["saved"]), r["target"], r["path"]) for r in pl["held"][:15]]
    L += ["", "## would rotate (W144.5, EXP-047 closed prefix into segments; lossless, under the writers' lock): %d files, ~%s freed" % (
        len(pl["rotate"]), _mb(pl["saved_rotate"]))]
    L += ["%10s -> saves ~%10s  %d rows  %s" % (_mb(r["bytes"]), _mb(r["saved"]), r["rows"], r["path"]) for r in pl["rotate"]]
    j = pl["journal"]
    L += ["", "## journald: %s used, cap %s -> frees ~%s" % (_mb(j["usage"]) if j["usage"] else "n/a", JOURNAL_CAP, _mb(j["saved"])),
          "", "TOTAL if applied now: ~%s (compress %s + rotate %s + journald %s); held adds ~%s" % (
              _mb(pl["saved_compress"] + pl["saved_rotate"] + pl["saved_journal"]), _mb(pl["saved_compress"]), _mb(pl["saved_rotate"]),
              _mb(pl["saved_journal"]), _mb(pl["saved_held"]))]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--apply", action="store_true", help="compress (default is a dry run)")
    a = ap.parse_args(argv)
    root, now = Path(a.root).resolve(), datetime.now(timezone.utc)
    if not a.apply:
        print(render(plan(root, now)))
        return 0
    freed = 0
    for rel, ok, msg, f in apply(root, now):
        print("%s %s: %s (%s freed)" % ("OK  " if ok else "SKIP", rel, msg, _mb(f)))
        freed += f
    from prediction_market_bot import ledger_rotation as LR
    for r in LR.run(root, now, apply=True):
        if r["status"] != "nothing":
            print("%s %s: %s rows=%s freed=%s %s" % ("OK  " if r["status"] == "rotated" else "SKIP", os.path.relpath(r["file"], root), r["status"],
                                                      r.get("rows", "-"), _mb(r.get("freed", 0)), r.get("error", "") or r.get("verify") or ""))
            freed += r.get("freed", 0)
    if shutil.which("journalctl"):
        r = subprocess.run(["journalctl", "--vacuum-size=" + JOURNAL_CAP], capture_output=True, text=True)
        print("journald vacuum --vacuum-size=%s: rc=%d %s" % (JOURNAL_CAP, r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:] or ""))
    print("compressed bytes freed: %s" % _mb(freed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
