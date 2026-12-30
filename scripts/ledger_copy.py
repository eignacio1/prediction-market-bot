#!/usr/bin/env python3
"""W184.1 (GG-2197): a second copy of the records that cannot be made again. A PULL from the operator's Mac; the server writes nothing.

  list    [--root DIR]                       what would be copied, by class, with bytes (the dry run)
  check   REL [--root DIR]                   one file through compress + decompress in memory: rows, sha256, peak memory; writes nothing
  send    REL [--root DIR] [--length N]      one file as a gzip stream on stdout; sha256 / rows / bytes as JSON on the last stderr line
  pull    --dest DIR (--host H | --root DIR) [--only REL]   copy what changed since the last pull; verify each file
  restore REL --dest DIR --out NEWDIR        one file back into a new folder; sha256 and rows compared with the copy's manifest
  status  --dest DIR                         age of the last complete pull; exit 1 when a copy is missed

Nothing is deleted: a changed source replaces the copy only when the new content begins with the old; otherwise the old copy is renamed and kept.
Never copied: secrets (by name and by content), symlinks, anything sealed (is_sealed, below). See 12_EXPLORATORY/second_copy_184/SPEC.md.
Stdlib only; the box runs it as it is.
"""
from __future__ import annotations

import argparse
import fnmatch
import gzip
import hashlib
import json
import os
import resource
import shlex
import subprocess
import sys
import zlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOX_ROOT = "/opt/prediction-market-bot"
BOX_PY = BOX_ROOT + "/venv/bin/python"
TOPS = ("exp_output", "logs", "data")
CHUNK = 1 << 20
STALE_DAYS = 8                     # a weekly pull plus one day; older = a copy was missed
MANIFEST = "manifest.json"

SECRET_DIRS = {"secrets", "vault", "credentials", ".ssh"}
SECRET_NAMES = (".env", ".env.*", "*.env", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa*", "id_ed25519*", "*secret*", "*credential*",
                "*token*", "*apikey*", "*api_key*", "*private_key*")
FETCH_AGAIN = ("exp_output/KALSHI_HISTORY/", "exp_output/NBA_EVENTS/", "exp_output/NHL_EVENTS/", "exp_output/NFL_EVENTS/")
NOT_COPIED = ("secret", "sealed", "fetch_again", "compute_again", "symlink")
SEALED_WORDS = ("settled", "sealed")


def is_sealed(rel: str) -> bool:
    """The one rule for results nobody may open early: any folder or file with "settled" or "sealed" anywhere in its name, upper or lower case.
    The server backup holds these back; the Mac data tool (data_store.py) puts them in its SEALED pack. Never write a second copy of it."""
    return any(w in rel.lower() for w in SEALED_WORDS)


def classify(rel: str) -> str:
    """'copy' | 'sealed' | 'fetch_again' | 'compute_again' | 'secret'. Unknown paths are copied."""
    parts = rel.split("/")
    name = parts[-1].lower()
    if SECRET_DIRS & {p.lower() for p in parts[:-1]} or any(fnmatch.fnmatch(name, g) for g in SECRET_NAMES):
        return "secret"
    if is_sealed(rel):
        return "sealed"
    if rel.startswith(FETCH_AGAIN):
        return "fetch_again"
    if rel.startswith("logs/") and name.endswith(".log"):
        return "compute_again"
    return "copy"


def resolve(root: Path, rel: str) -> Path:
    """The file for REL, only if it is one the copy may hold. Refuses escapes, symlinks and secrets."""
    parts = rel.split("/")
    if parts[0] not in TOPS or ".." in parts or "" in parts:
        raise SystemExit(f"REFUSED {rel}: not a record path under {'/'.join(TOPS)}")
    kind = classify(rel)
    if kind != "copy":
        raise SystemExit(f"REFUSED {rel}: {kind}")
    p = root / rel
    if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root.resolve()):
        raise SystemExit(f"REFUSED {rel}: not a plain file inside the project")
    with p.open("rb") as f:
        if b"PRIVATE KEY-----" in f.read(4096):
            raise SystemExit(f"REFUSED {rel}: secret (holds a private key)")
    return p


def inventory(root: Path):
    """Yield (rel, kind, size, mtime_ns) for every file under the three record folders, one at a time."""
    for top in TOPS:
        for dp, dirs, files in os.walk(root / top, followlinks=False):
            dirs.sort()
            for n in sorted(files):
                p = Path(dp) / n
                rel = p.relative_to(root).as_posix()
                try:
                    st = p.lstat()
                except OSError:
                    continue                                    # rotated away while listing
                kind = "symlink" if p.is_symlink() else classify(rel)
                yield rel, kind, st.st_size, st.st_mtime_ns


def peak_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / (1024 * 1024 if sys.platform == "darwin" else 1024)


def snapshot_length(p: Path, size: int) -> int:
    """How much of ``p`` to copy: a .jsonl still being appended is cut after its last full line within ``size``."""
    if p.suffix != ".jsonl" or size == 0:
        return size
    with p.open("rb") as f:
        end = size
        while end > 0:
            start = max(0, end - CHUNK)
            f.seek(start)
            i = f.read(end - start).rfind(b"\n")
            if i >= 0:
                return start + i + 1
            end = start
    return 0


class Meter:
    """sha256, byte count and row count of the bytes as stored (rows: lines of a .jsonl or .jsonl.gz)."""

    def __init__(self, rel: str):
        self.sha, self.bytes, self.lines = hashlib.sha256(), 0, 0
        self.kind = "plain" if rel.endswith(".jsonl") else "gz" if rel.endswith(".jsonl.gz") else None
        self.inflate = zlib.decompressobj(31) if self.kind == "gz" else None

    def add(self, b: bytes) -> None:
        self.sha.update(b)
        self.bytes += len(b)
        if self.kind == "plain":
            self.lines += b.count(b"\n")
        elif self.kind == "gz":
            while b:
                out = self.inflate.decompress(b, CHUNK)
                self.lines += out.count(b"\n")
                b = self.inflate.unconsumed_tail
                if self.inflate.eof:                            # appended gzip members
                    b = self.inflate.unused_data
                    self.inflate = zlib.decompressobj(31)

    def meta(self) -> dict:
        return {"sha256": self.sha.hexdigest(), "bytes": self.bytes, "rows": self.lines if self.kind else None}


def send(root: Path, rel: str, out, length: int | None = None) -> dict:
    p = resolve(root, rel)
    left = snapshot_length(p, p.stat().st_size if length is None else length)
    m = Meter(rel)
    with p.open("rb") as f, gzip.GzipFile(fileobj=out, mode="wb", compresslevel=1, mtime=0) as z:
        while left > 0:
            b = f.read(min(CHUNK, left))
            if not b:
                raise SystemExit(f"FAILED {rel}: the file got shorter while it was read")
            m.add(b)
            z.write(b)
            left -= len(b)
    return m.meta()


def read_copy(stored: Path, rel: str, out=None, prefix: int | None = None) -> dict:
    """Decompress a stored copy: its meta, the sha256 of its first ``prefix`` bytes, and optionally the bytes into ``out``."""
    m, head, left = Meter(rel), hashlib.sha256(), prefix or 0
    with gzip.open(stored, "rb") as z:
        while True:
            b = z.read(CHUNK)
            if not b:
                break
            m.add(b)
            if left > 0:
                head.update(b[:left])
                left -= len(b[:left])
            if out is not None:
                out.write(b)
    return {**m.meta(), "prefix_sha256": head.hexdigest() if prefix is not None and left == 0 else None}


class _Count:
    def __init__(self):
        self.n, self.d = 0, zlib.decompressobj(31)
        self.sha = hashlib.sha256()

    def write(self, b):
        self.n += len(b)
        while b:
            out = self.d.decompress(b, CHUNK)
            self.sha.update(out)
            b = self.d.unconsumed_tail
        return 0

    def flush(self):
        pass


def check(root: Path, rel: str) -> dict:
    sink = _Count()
    meta = send(root, rel, sink)
    ok = sink.sha.hexdigest() == meta["sha256"]
    return {"file": rel, **meta, "compressed_bytes": sink.n, "round_trip": "MATCH" if ok else "DIFFERS", "peak_mb": round(peak_mb(), 1)}


def load_manifest(dest: Path) -> dict:
    p = dest / MANIFEST
    return json.loads(p.read_text()) if p.exists() else {"files": {}, "last_complete_utc": None}  # ledger-read-ok: our own manifest, one short entry per copied file, not a ledger


def save_manifest(dest: Path, man: dict) -> None:
    tmp = dest / (MANIFEST + ".part")
    tmp.write_text(json.dumps(man, indent=1, sort_keys=True))
    os.replace(tmp, dest / MANIFEST)


def command(host: str | None, root: Path | None, args: list) -> list:
    if host:
        return ["ssh", host, " ".join(["cd", BOX_ROOT, "&&", BOX_PY, "scripts/ledger_copy.py", *map(shlex.quote, args)])]
    return [sys.executable, str(Path(__file__).resolve()), *args, "--root", str(root)]


def fetch(cmd: list, rel: str, dest: Path, old: dict | None, now: datetime) -> dict:
    """Receive one file, verify it against the sender's figures, then put it in place without losing the previous copy."""
    final = dest / "files" / (rel + ".copy.gz")
    final.parent.mkdir(parents=True, exist_ok=True)
    part = final.with_name(final.name + ".part")
    with part.open("wb") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE)
    err = r.stderr.decode("utf-8", "replace").strip().splitlines()
    if r.returncode:
        raise RuntimeError(err[-1] if err else f"exit {r.returncode}")
    sent = json.loads(err[-1])
    got = read_copy(part, rel, prefix=old["bytes"] if old else None)
    if any(got[k] != sent[k] for k in ("sha256", "bytes", "rows")):
        raise RuntimeError(f"received copy differs from the source: sent {sent}, got {got}")
    if old and final.exists() and got["prefix_sha256"] != old["sha256"]:
        kept = final.with_name(f"{final.name}.{now.strftime('%Y%m%dT%H%M%S%fZ')}.kept")
        os.rename(final, kept)
    os.replace(part, final)                                     # the old content, if any, is inside the new or renamed above
    return sent


def pull(dest: Path, host: str | None, root: Path | None, only: str | None = None) -> int:
    dest.mkdir(parents=True, exist_ok=True)
    os.chmod(dest, 0o700)
    man, now = load_manifest(dest), datetime.now(timezone.utc)
    r = subprocess.run(command(host, root, ["list", "--json"]), capture_output=True, text=True)
    if r.returncode:
        print("FAILED to list the source:", r.stderr.strip()[-300:])
        return 1
    rows = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
    todo = [x for x in rows if x["kind"] == "copy" and (only is None or x["rel"] == only)]
    if only and not todo:
        print(f"FAILED: {only} is not a file the copy holds")
        return 1
    copied, unchanged, failed = 0, 0, []
    for x in todo:
        rel, old = x["rel"], man["files"].get(x["rel"])
        if old and old["source_size"] == x["size"] and old["source_mtime_ns"] == x["mtime_ns"] and (dest / "files" / (rel + ".copy.gz")).exists():
            unchanged += 1
            continue
        try:
            sent = fetch(command(host, root, ["send", rel, "--length", str(x["size"])]), rel, dest, old, now)
        except (RuntimeError, ValueError, OSError, EOFError, zlib.error) as e:
            failed.append(rel)
            print(f"FAILED {rel}: {e}")
            continue
        man["files"][rel] = {**sent, "source_size": x["size"], "source_mtime_ns": x["mtime_ns"], "copied_utc": now.isoformat()}
        save_manifest(dest, man)
        copied += 1
    if not failed and only is None and rows:
        man["last_complete_utc"] = now.isoformat()
        save_manifest(dest, man)
    print(f"copied {copied} | unchanged {unchanged} | failed {len(failed)} | copier peak {peak_mb():.0f} MB (this machine)")
    return 1 if failed else 0


def restore(rel: str, dest: Path, out: Path) -> int:
    rec = load_manifest(dest)["files"].get(rel)
    if not rec:
        print(f"FAILED: no copy of {rel}")
        return 1
    target = out / rel
    if target.exists():
        print(f"REFUSED: {target} exists; restore goes to a new folder")
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as f:
        got = read_copy(dest / "files" / (rel + ".copy.gz"), rel, out=f)
    ok = got["sha256"] == rec["sha256"] and got["rows"] == rec["rows"]
    print(f"{'MATCH' if ok else 'DIFFERS'} {rel}: rows {got['rows']} (copy {rec['rows']}), sha256 {got['sha256'][:16]} (copy {rec['sha256'][:16]}) -> {target}")
    return 0 if ok else 1


def status(dest: Path, now: datetime | None = None) -> tuple:
    """(ok, one line). Judged on the last pull in which every file arrived, not on when the job last ran."""
    now = now or datetime.now(timezone.utc)
    try:
        last = load_manifest(dest)["last_complete_utc"]
    except (ValueError, KeyError, OSError) as e:
        return False, f"ALARM ledger copy: manifest unreadable at {dest} ({type(e).__name__})"
    if not last:
        return False, f"ALARM ledger copy: no complete copy at {dest} (GG-2197)"
    age = (now - datetime.fromisoformat(last)).total_seconds() / 86400
    head = "OK" if age <= STALE_DAYS else "ALARM"
    return age <= STALE_DAYS, f"{head} ledger copy: last complete pull {last[:16]}Z, {age:.1f} days ago (limit {STALE_DAYS})"


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("list", "check", "send", "pull", "restore", "status"):
        s = sub.add_parser(name)
        if name in ("check", "send", "restore"):
            s.add_argument("rel")
        if name in ("pull", "restore", "status"):
            s.add_argument("--dest", type=Path, required=True)
        if name in ("list", "check", "send", "pull"):
            s.add_argument("--root", type=Path, default=None)
        if name == "list":
            s.add_argument("--json", action="store_true")
        if name == "send":
            s.add_argument("--length", type=int, default=None)
        if name == "pull":
            s.add_argument("--host", default=None)
            s.add_argument("--only", default=None)
        if name == "restore":
            s.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "pull":
        if bool(a.host) == bool(a.root):
            ap.error("pull needs exactly one of --host or --root")
        return pull(a.dest, a.host, a.root, a.only)
    if a.cmd == "restore":
        return restore(a.rel, a.dest, a.out)
    if a.cmd == "status":
        ok, line = status(a.dest)
        print(line)
        return 0 if ok else 1
    root = a.root or ROOT
    if a.cmd == "send":
        meta = send(root, a.rel, sys.stdout.buffer, a.length)
        print(json.dumps(meta), file=sys.stderr)
        return 0
    if a.cmd == "check":
        res = check(root, a.rel)
        print(json.dumps(res))
        return 0 if res["round_trip"] == "MATCH" else 1
    totals: dict = {}
    folders: dict = {}
    for rel, kind, size, mtime_ns in inventory(root):
        if a.json:
            print(json.dumps({"rel": rel, "kind": kind, "size": size, "mtime_ns": mtime_ns}))
            continue
        t = totals.setdefault(kind, [0, 0])
        t[0] += 1
        t[1] += size
        d = folders.setdefault(("/".join(rel.split("/")[:-1][:2]), kind), [0, 0])
        d[0] += 1
        d[1] += size
    if not a.json:
        for kind, (n, b) in sorted(totals.items()):
            print(f"{kind:14s} {n:7d} files {b / 1e9:8.3f} GB")
        print("-- by folder")
        for (d, kind), (n, b) in sorted(folders.items(), key=lambda kv: -kv[1][1]):
            print(f"{b / 1e6:10.1f} MB {n:6d} {kind:14s} {d}")
        print(f"peak memory {peak_mb():.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
