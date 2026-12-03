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

import glob
import gzip
import json
import os
from pathlib import Path
from typing import Iterator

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
