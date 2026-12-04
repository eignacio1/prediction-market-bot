"""W142.4: read a job's schedule out of deploy/cron* so a silent-arm probe can follow it (GG-2042).

A probe that guesses "N hours" for a once-a-day job reads SILENT for most of every day. This module turns the cron lines
that actually carry a job into the instants it runs, so a probe can ask "should a scheduled run have written by now?".
Reads files only. Cron fields are minute hour dom month dow; ``*``, lists, ranges and ``/step`` are supported. A line whose
dom / month field is not ``*`` is skipped and reported by ``unparsed_lines`` (never guessed). Times are UTC (the box runs UTC).
Draft files (``*draft*``) are not installed lines and are ignored.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Optional

_BOUNDS = ((0, 59), (0, 23), (1, 31), (1, 12), (0, 6))


def _field(spec: str, lo: int, hi: int) -> Optional[set]:
    out: set = set()
    for part in spec.split(","):
        step = 1
        if "/" in part:
            part, s = part.split("/", 1)
            if not s.isdigit() or int(s) < 1:
                return None
            step = int(s)
        if part in ("*", ""):
            a, b = lo, hi
        elif "-" in part:
            x, y = part.split("-", 1)
            if not (x.isdigit() and y.isdigit()):
                return None
            a, b = int(x), int(y)
        elif part.isdigit():
            a = int(part)
            b = hi if step > 1 else a
        else:
            return None
        if a < lo or b > hi or a > b:
            return None
        out.update(range(a, b + 1, step))
    return out


def parse_line(line: str):
    """(minutes, hours, dows) for one cron line, or None if it is not a plain daily/weekly schedule line."""
    s = line.strip()
    if not s or s.startswith("#") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", s):
        return None
    f = s.split(None, 5)
    if len(f) < 6:
        return None
    if f[2] != "*" or f[3] != "*":
        return None
    mi, hr = _field(f[0], *_BOUNDS[0]), _field(f[1], *_BOUNDS[1])
    dow = _field(f[4].replace("7", "0") if f[4] != "*" else "*", *_BOUNDS[4])
    if mi is None or hr is None or dow is None:
        return None
    return mi, hr, dow


def cron_files(repo: Path) -> list:
    d = Path(repo) / "deploy"
    return sorted(p for p in d.glob("cron*") if p.is_file() and "draft" not in p.name.lower())


def job_lines(repo: Path, token: str, exclude: Iterable[str] = ()) -> list:
    """Cron lines (installed-shape files only) that mention ``token`` and none of ``exclude``."""
    out = []
    for p in cron_files(repo):
        for ln in p.read_text(errors="replace").splitlines():  # ledger-read-ok: a cron file, a few KB
            if ln.lstrip().startswith("#") or token not in ln or any(x in ln for x in exclude):
                continue
            out.append((p.name, ln))
    return out


def unparsed_lines(repo: Path, token: str, exclude: Iterable[str] = ()) -> list:
    return [(n, ln) for n, ln in job_lines(repo, token, exclude) if parse_line(ln) is None]


def runs_between(lines: Iterable, start: datetime, end: datetime) -> list:
    """Every scheduled instant in [start, end] (UTC) for the given (file, line) pairs, sorted, de-duplicated."""
    start = start.astimezone(timezone.utc) if start.tzinfo else start.replace(tzinfo=timezone.utc)
    end = end.astimezone(timezone.utc) if end.tzinfo else end.replace(tzinfo=timezone.utc)
    parsed = [p for p in (parse_line(ln) for _, ln in lines) if p]
    out = set()
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    while day <= end:
        cron_dow = (day.weekday() + 1) % 7          # python Mon=0 -> cron Mon=1, Sun=0
        for mi, hr, dow in parsed:
            if cron_dow not in dow:
                continue
            for h in hr:
                for m in mi:
                    t = day.replace(hour=h, minute=m)
                    if start <= t <= end:
                        out.add(t)
        day += timedelta(days=1)
    return sorted(out)


def max_gap_hours(lines: Iterable, week_start: Optional[datetime] = None) -> Optional[float]:
    """Longest wait between two consecutive scheduled runs across a full week (wrapping). None = no parsable run."""
    lines = list(lines)
    a = week_start or datetime(2026, 1, 5, tzinfo=timezone.utc)      # a Monday; any week gives the same cyclic gaps
    runs = runs_between(lines, a, a + timedelta(days=14))
    if len(runs) < 2:
        return None
    gaps = [(y - x).total_seconds() / 3600 for x, y in zip(runs, runs[1:])]
    return round(max(gaps), 2)
