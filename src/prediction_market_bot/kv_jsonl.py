"""W141.6 (GG-2014, B-149): a key -> JSON-value store that is NOT held whole in memory.

Why: a reader that keeps a cache as one JSON document must parse all of it (``json.loads(path.read_text())``) and write all of it back
(``json.dumps(cache)``) every run, so peak memory grows with the cache and a run that changes ten keys still rewrites every key.
The demo-fill forward report's cache is 30.7 MB on the box (12-04) and that report is the largest process in the hourly memory minima.

Format: one line per write, ``{"k": key, "v": value}``; the last line for a key wins; a torn or unparseable line is skipped. In memory:
only ``key -> byte offset`` (a few bytes per key). ``get`` seeks and parses ONE line. ``__setitem__`` appends one line. ``compact`` rewrites
the file once when dead (overwritten) lines outnumber live ones, atomically (temp + os.replace), keeping first-seen key order.

Drop-in for the dict calls the forward report makes: ``get``, ``[]``, ``[]=``, ``in``, ``len``, ``items``. Keys must be strings.
Not thread-safe; one writer at a time (the forward report runs from one daily cron). Stdlib only, Python 3.9.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Iterator, Optional

COMPACT_MIN_DEAD = 1000


class KeyedJsonl:
    def __init__(self, path: Path, legacy_json: Optional[Path] = None):
        self.path = Path(path)
        self._off: dict[str, int] = {}
        self._lines = 0
        self._size = 0
        self._rfh = None
        self._wfh = None
        if self.path.exists():
            self._index()
        elif legacy_json is not None and Path(legacy_json).exists():
            self._migrate(Path(legacy_json))

    # -- open ---------------------------------------------------------------------------------------------------
    def _index(self) -> None:
        off = 0
        with open(self.path, "rb") as fh:
            for raw in fh:
                n = len(raw)
                try:
                    rec = json.loads(raw)
                    key = rec["k"]
                    rec["v"]
                except (ValueError, KeyError, TypeError):
                    off += n
                    continue
                if isinstance(key, str):
                    self._off[key] = off
                    self._lines += 1
                off += n
        self._size = off

    def _migrate(self, legacy: Path) -> None:
        """One-time: a legacy single-document cache becomes the first lines of the keyed file (the legacy file is left as it is).
        An unreadable legacy file is an empty cache, as before."""
        try:
            old = json.loads(legacy.read_text())  # ledger-read-ok: one-time migration of the legacy single-document cache
        except (OSError, ValueError):
            return
        if not isinstance(old, dict):
            return
        tmp = self.path.with_name(self.path.name + ".tmp")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "wb") as out:
            for k, v in old.items():
                out.write(self._line(k, v))
        os.replace(tmp, self.path)
        del old
        self._index()

    @staticmethod
    def _line(key: str, value: Any) -> bytes:
        return (json.dumps({"k": key, "v": value}, separators=(",", ":")) + "\n").encode("utf-8")

    # -- dict surface ---------------------------------------------------------------------------------------------
    def get(self, key: str, default: Any = None) -> Any:
        off = self._off.get(key)
        if off is None:
            return default
        if self._wfh is not None:
            self._wfh.flush()
        if self._rfh is None:
            self._rfh = open(self.path, "rb")
        self._rfh.seek(off)
        return json.loads(self._rfh.readline())["v"]

    def __getitem__(self, key: str) -> Any:
        if key not in self._off:
            raise KeyError(key)
        return self.get(key)

    def __contains__(self, key: object) -> bool:
        return key in self._off

    def __len__(self) -> int:
        return len(self._off)

    def __setitem__(self, key: str, value: Any) -> None:
        line = self._line(key, value)
        if self._wfh is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._wfh = open(self.path, "ab")
            if self._size and not self._ends_with_newline():
                self._wfh.write(b"\n")        # a torn last line must not swallow this record
                self._size += 1
        self._wfh.write(line)
        self._off[key] = self._size
        self._size += len(line)
        self._lines += 1

    def _ends_with_newline(self) -> bool:
        with open(self.path, "rb") as fh:
            fh.seek(-1, os.SEEK_END)
            return fh.read(1) == b"\n"

    def items(self) -> Iterator[tuple]:
        for k in list(self._off):
            yield k, self.get(k)

    # -- housekeeping -----------------------------------------------------------------------------------------------
    @property
    def dead_lines(self) -> int:
        return self._lines - len(self._off)

    def compact(self, force: bool = False) -> bool:
        """Rewrite with one line per key when dead lines outnumber live ones (and there are at least COMPACT_MIN_DEAD)."""
        if not force and not (self.dead_lines >= COMPACT_MIN_DEAD and self.dead_lines > len(self._off)):
            return False
        keys = list(self._off)
        tmp = self.path.with_name(self.path.name + ".tmp")
        with open(tmp, "wb") as out:
            for k in keys:
                out.write(self._line(k, self.get(k)))
        self.close()
        os.replace(tmp, self.path)
        self._off.clear()
        self._lines = 0
        self._index()
        return True

    def close(self) -> None:
        for fh in (self._wfh, self._rfh):
            if fh is not None:
                fh.close()
        self._wfh = self._rfh = None
