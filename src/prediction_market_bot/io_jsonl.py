"""W119.4 / B-103: one place to read append-only JSONL evidence that may be stored plain (``X.jsonl``) or compressed
(``X.jsonl.gz``) by ``disk_retention``. Zero dependencies beyond the stdlib so a script can import it with only ``src/`` on the path.

  open_jsonl(path)          -> text handle (default) or bytes handle (mode 'rb') on ``path`` or ``path + '.gz'``; read-only.
  iter_jsonl(path)          -> yields each non-blank line parsed as JSON (blank lines skipped).
  jsonl_files(dir, pattern) -> sorted PLAIN names matching ``pattern`` (pattern WITHOUT '.gz'), each once, whether stored plain or .gz.
  glob_files(pattern)       -> same as jsonl_files for a full glob string.
  resolve(path)             -> the path that exists on disk (plain wins; else .gz); FileNotFoundError when neither.

Compression never deletes data and ``disk_retention`` verifies the decompressed bytes' sha256 before replacing a file, so a reader
that goes through this module sees byte-identical content before and after.
"""
from __future__ import annotations

import fnmatch
import glob
import gzip
import hashlib
import json
import os
from collections import deque
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

try:  # POSIX only; the readers below fall back to no lock
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]

GZ = ".gz"


def jsonl_files(directory, pattern: str) -> list:
    """Sorted plain-name paths matching ``pattern`` in ``directory``; a day stored only as ``.gz`` is listed under its plain name."""
    base = str(Path(directory) / pattern)
    names = set(glob.glob(base)) | {p[:-len(GZ)] for p in glob.glob(base + GZ)}
    return sorted(names)


def jsonl_paths(directory, pattern: str) -> list:
    """``jsonl_files`` returning ``pathlib.Path`` objects (for readers that iterate ``Path.glob`` results)."""
    return [Path(p) for p in jsonl_files(directory, pattern)]


def glob_files(pattern) -> list:
    """Like ``sorted(glob.glob(pattern))`` but a match stored only as ``.gz`` is listed under its plain name (pattern WITHOUT '.gz')."""
    base = str(pattern)
    names = set(glob.glob(base)) | {p[:-len(GZ)] for p in glob.glob(base + GZ)}
    return sorted(names)


def resolve(path) -> str:
    p = str(path)
    if os.path.exists(p):
        return p
    if os.path.exists(p + GZ):
        return p + GZ
    raise FileNotFoundError(p)


def exists(path) -> bool:
    """True when the ledger is on disk, plain or compressed."""
    p = str(path)
    return os.path.exists(p) or os.path.exists(p + GZ)


_TAILS: dict = {}


def gz_tail_lines(path, n: int = 0, nbytes: int = 0) -> list:
    """W171.3: the trailing lines of a compressed ledger (``path`` with or without '.gz'): the last ``n`` non-blank lines, or the
    complete lines inside the last ``nbytes``. A .gz has no seek-from-end, so the stream is decompressed once holding only the tail;
    the result is cached per (file, mtime, size) because a long-lived dashboard asks on every request."""
    real = resolve(path)
    st = os.stat(real)
    key = (real, st.st_mtime_ns, st.st_size, n, nbytes)
    if key not in _TAILS:
        keep: deque = deque(maxlen=n or None)
        held = 0
        with gzip.open(real, "rb") as fh:
            for raw in fh:
                ln = raw.rstrip(b"\r\n")
                if n and not ln.strip():
                    continue
                keep.append(ln)
                if nbytes:
                    held += len(ln) + 1
                    while keep and held > nbytes:
                        held -= len(keep.popleft()) + 1
        if len(_TAILS) >= 32:
            _TAILS.clear()
        _TAILS[key] = [x.decode("utf-8", "replace") for x in keep]
    return list(_TAILS[key])


def open_jsonl(path, mode: str = "r", encoding: str = "utf-8"):
    """Open ``path`` or ``path.gz`` for reading. ``mode`` is 'r' (text) or 'rb'. Passing a '.gz' path directly also works."""
    if mode not in ("r", "rt", "rb"):
        raise ValueError("open_jsonl is read-only; got mode %r" % mode)
    real = resolve(path)
    if real.endswith(GZ):
        return gzip.open(real, "rb") if "b" in mode else gzip.open(real, "rt", encoding=encoding)
    return open(real, "rb") if "b" in mode else open(real, "r", encoding=encoding)


def iter_lines(path) -> Iterator[str]:
    """W138.5 (GG-2014): stream a text ledger one line at a time, trailing newline removed. Yields exactly what
    ``path.read_text().splitlines()`` yields for any file whose rows are separated by ``\\n`` / ``\\r\\n`` (blank lines stay as ``""``),
    but holds one line in memory instead of the whole file."""
    with open_jsonl(path) as fh:
        for line in fh:
            yield line[:-1] if line.endswith("\n") else line


def last_line(path, block: int = 65536) -> str:
    """W138.5: the last non-blank line of a text file (stripped), reading blocks from the end. Equals
    ``path.read_text().strip().splitlines()[-1]``; raises IndexError when the file has no non-blank line (as that does)."""
    with open(resolve(path), "rb") as fh:
        fh.seek(0, os.SEEK_END)
        pos, buf = fh.tell(), b""
        while pos > 0:
            step = min(block, pos)
            pos -= step
            fh.seek(pos)
            buf = fh.read(step) + buf
            body = buf.rstrip()
            if body and (b"\n" in body or pos == 0):
                return body.rsplit(b"\n", 1)[-1].decode("utf-8").strip()
        body = buf.strip()
    if not body:
        raise IndexError("no non-blank line")
    return body.decode("utf-8")


def iter_jsonl(path) -> Iterator[dict]:
    with open_jsonl(path) as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


# ---------------------------------------------------------------------------------------------------------------------
# W144.5 / GG-2049: ROTATED LEDGERS. ``ledger_rotation`` moves the closed (older) PREFIX of a live ledger ``X.jsonl`` into immutable
# gzip segments under ``<dir>/segments/<stem>/NNNNNN_<first>_<last>.jsonl.gz`` while holding the writer's own ``X.jsonl.lock``. The
# writer is unchanged: it keeps appending to ``X.jsonl``. The UNION of the segments (in sequence order) and the live file is
# byte-identical to the file before rotation, so a reader that goes through the functions below sees every row, in the same order.
# A reader that opens ``X.jsonl`` directly sees only the live tail -- that is the failure the readers audit test exists to prevent.
SEG_DIRNAME = "segments"
PENDING = "PENDING.json"


def seg_dir(path) -> Path:
    p = Path(path)
    return p.parent / SEG_DIRNAME / p.stem


def _pending(path):
    f = seg_dir(path) / PENDING
    try:
        return json.loads(f.read_text())  # ledger-read-ok: PENDING marker, < 1 KB
    except (OSError, ValueError):
        return None


def _live_unswapped(path, pend: dict) -> bool:
    """True when a crash left a segment written but the live file not yet replaced (live still begins with the segment's bytes)."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(int(pend["head_bytes"]))
    except OSError:
        return False
    return hashlib.sha256(head).hexdigest() == pend["head_sha256"]


def segment_files(path) -> list:
    """Closed segments of the live ledger ``path`` in sequence (= row) order. Empty for a ledger that was never rotated."""
    d = seg_dir(path)
    try:
        names = sorted(n for n in os.listdir(d) if n.endswith(".jsonl.gz"))
    except OSError:
        return []
    pend = _pending(path)
    if pend and pend.get("segment") in names and _live_unswapped(path, pend):
        names.remove(pend["segment"])     # crash between the two renames: the live file still holds these rows
    return [d / n for n in names]


def has_segments(path) -> bool:
    return bool(segment_files(path))


@contextmanager
def _shared_lock(path):
    """Shared flock on the writer's own ``<path>.lock``: rotation holds it exclusively, so a reader can never list segments and open
    the live file on opposite sides of a swap. Held only while handles are opened, never while rows stream."""
    fd = None
    if fcntl is not None:
        p = Path(path)
        try:
            fd = os.open(str(p.with_suffix(p.suffix + ".lock")), os.O_RDONLY)
            fcntl.flock(fd, fcntl.LOCK_SH)
        except OSError:
            if fd is not None:
                os.close(fd)
            fd = None
    try:
        yield
    finally:
        if fd is not None:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)


def _open_union(path):
    """[binary handle] for every segment then the live file, opened as one snapshot (handles pin the inodes)."""
    hs = []
    try:
        with _shared_lock(path):
            for s in segment_files(path):
                hs.append(gzip.open(s, "rb"))
            try:
                real = resolve(path)
                hs.append(gzip.open(real, "rb") if real.endswith(GZ) else open(real, "rb"))
            except FileNotFoundError:
                if not hs:
                    raise
    except BaseException:
        for h in hs:
            h.close()
        raise
    return hs


def iter_ledger_lines(path) -> Iterator[str]:
    """Every line of the ledger, segments first then the live file: what ``iter_lines`` yields for the pre-rotation file."""
    for h in _open_union(path):
        with h:
            for raw in h:
                line = raw.decode("utf-8", "replace")
                yield line[:-1] if line.endswith("\n") else line


def iter_ledger_rows(path) -> Iterator[dict]:
    for line in iter_ledger_lines(path):
        if line.strip():
            yield json.loads(line)


def ledger_tail_lines(path, n: int) -> list:
    """The last ``n`` lines of the union (== ``deque(iter_lines(pre_rotation_file), maxlen=n)``), reading older segments only when the
    live file has fewer than ``n`` lines."""
    hs = _open_union(path)
    try:
        out: deque = deque(maxlen=n)
        for h in reversed(hs):
            need = n - len(out)
            if need <= 0:
                h.close()
                continue
            chunk: deque = deque(maxlen=need)
            with h:
                for raw in h:
                    line = raw.decode("utf-8", "replace")
                    chunk.append(line[:-1] if line.endswith("\n") else line)
            out.extendleft(reversed(chunk))
        return list(out)
    finally:
        for h in hs:
            h.close()


def ledger_tail_lines_bytes(path, nbytes: int) -> list:
    """Complete trailing lines of the union totalling at least ``nbytes`` (or all of them): a superset of the last-``nbytes``-of-the-file
    tail the byte-tail readers took before rotation. Live-file bytes are read from the end; segments only when the live file is shorter."""
    p = Path(path)
    size = p.stat().st_size if p.exists() else 0
    lines: list = []
    if size:
        with open(p, "rb") as fh:
            fh.seek(max(0, size - nbytes))
            data = fh.read().decode("utf-8", "replace")
        lines = data.splitlines()
        if size > nbytes and lines:
            lines = lines[1:]                       # first line may be cut mid-row
        if size > nbytes:
            return lines
    if not segment_files(p):
        return lines
    got = sum(len(x) + 1 for x in lines)
    older: list = []
    for s in reversed(segment_files(p)):
        need = nbytes - got
        keep: deque = deque()          # streamed: only the trailing lines that fit the byte budget stay resident
        held = 0
        with gzip.open(s, "rb") as h:
            for raw in h:
                ln = raw.decode("utf-8", "replace").rstrip("\n")
                keep.append(ln)
                held += len(ln) + 1
                while keep and held - (len(keep[0]) + 1) >= need:
                    held -= len(keep.popleft()) + 1
        older = list(keep) + older
        got += held
        if got >= nbytes:
            break
    return older + lines


def ledger_files(directory, pattern: str) -> list:
    """Like ``sorted(Path(directory).glob(pattern))`` for ledgers, plus ledgers that exist only as segments (every live row rotated out).
    ``pattern`` is a plain-name glob ending in ``.jsonl``; the result lists the LIVE paths (read them with ``iter_ledger_lines``)."""
    d = Path(directory)
    names = {p.name for p in d.glob(pattern)}
    try:
        for sd in (d / SEG_DIRNAME).iterdir():
            if sd.is_dir() and fnmatch.fnmatch(sd.name + ".jsonl", pattern):
                names.add(sd.name + ".jsonl")
    except OSError:
        pass
    return sorted(d / n for n in names)


def glob_ledger_files(pattern) -> list:
    """``ledger_files`` for one full glob string (``/repo/exp_output/PREGAME_SHADOW_EXP047/NBAENG_*.jsonl``)."""
    pp = Path(str(pattern))
    return ledger_files(pp.parent, pp.name)
