#!/usr/bin/env python3
"""The price folder on the operator's Mac, kept small (GG-2198). OFF until the file ``price_keep_on`` exists in PM-data (the operator's yes).

    python3 scripts/price_keep.py status      sizes, and what ``trim`` would do; changes nothing
    python3 scripts/price_keep.py trim        only with the switch on: every day older than KEEP days stays as .gz and its unpacked twin goes
    python3 scripts/price_keep.py on          turns it on, only if the server backup is current and its restore test passed
    python3 scripts/price_keep.py args        what the health scan adds to its rsync, so the server's unpacked old days do not come back

No price is lost on this Mac: an unpacked file is removed only after its own .gz was unpacked and gave the same sha256. A day that has no .gz yet gets one
here first. Readers go through io_jsonl, which opens either form (tests/test_w119_4_readers.py). Stdlib only, Python 3.9 or later.
"""
from __future__ import annotations

import fcntl
import gzip
import hashlib
import os
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_store as ds  # noqa: E402

KEEP = 3                                    # whole days left unpacked, plus today
LOOK_BACK = 21                              # the server packs its own days after 14 (disk_retention.py); past this its .gz exists
DAY = re.compile(r"(?:prices|depth)_(\d{4}-\d{2}-\d{2})\.jsonl")


def sha(f) -> str:
    h = hashlib.sha256()
    for b in iter(lambda: f.read(1 << 20), b""):
        h.update(b)
    return h.hexdigest()


def old_days(d: Path, today: date) -> list:
    out = []
    for p in sorted(d.glob("*.jsonl")):
        m = DAY.fullmatch(p.name)
        if m and date.fromisoformat(m.group(1)) < today - timedelta(days=KEEP) and not p.is_symlink():
            out.append(p)
    return out


def trim(d: Path, today: date) -> tuple:
    """(files removed, bytes freed, [problems])."""
    n, freed, bad = 0, 0, []
    with (d / ".price_keep.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0, 0, ["another run is trimming"]
        for p in old_days(d, today):
            gz, size = p.with_name(p.name + ".gz"), p.stat().st_size
            try:
                with p.open("rb") as f:
                    want = sha(f)
                if not gz.exists():
                    part = gz.with_name(gz.name + ".part")
                    with p.open("rb") as i, gzip.open(part, "wb", 6) as o:
                        shutil.copyfileobj(i, o, 1 << 20)
                    os.utime(part, ns=(p.stat().st_atime_ns, p.stat().st_mtime_ns))
                    with gzip.open(part, "rb") as f:
                        if sha(f) != want:
                            part.unlink()
                            raise ValueError("the new .gz does not unpack to the same bytes")
                    os.replace(part, gz)
                with gzip.open(gz, "rb") as f:
                    if sha(f) != want:
                        raise ValueError("its .gz holds something else; both kept")
                if p.stat().st_size != size:
                    raise ValueError("it changed while it was checked; kept")
            except (OSError, ValueError, EOFError) as e:
                bad.append(f"{p.name}: {e}")
                continue
            p.unlink()
            n, freed = n + 1, freed + size
    return n, freed, bad


def rsync_args(d: Path, today: date) -> list:
    """Take every .gz, the newest unpacked days, and any recent day this Mac has no .gz of (it was asleep); leave the other unpacked days on the server."""
    days = [today - timedelta(days=i) for i in range(-1, LOOK_BACK)]
    want = [(x, k) for i, x in enumerate(days) for k in ("prices", "depth") if i <= KEEP + 1 or not (d / f"{k}_{x}.jsonl.gz").exists()]
    return ["--include=*.gz", *(f"--include={k}_{x}.jsonl" for x, k in want), "--exclude=prices_????-??-??.jsonl", "--exclude=depth_????-??-??.jsonl"]


def missing_days(d: Path, today: date) -> list:
    """Days inside the folder's own range with neither form: the filter must never leave a hole."""
    have = {m.group(1) for p in d.iterdir() for m in [DAY.fullmatch(p.name[:-3] if p.name.endswith(".gz") else p.name)] if m and p.name.startswith("prices")}
    if not have:
        return []
    a, out = date.fromisoformat(min(have)), []
    while a < today:
        out += [] if a.isoformat() in have else [a.isoformat()]
        a += timedelta(days=1)
    return out


def main(argv: list | None = None) -> int:
    cmd = (argv or sys.argv[1:] or ["status"])[0]
    main_dir = ds.main_folder()
    d, on, today = main_dir / "exp_output/PRICE_ARCHIVE", (ds.data_dir(main_dir) / "price_keep_on").exists(), datetime.now(timezone.utc).date()
    if cmd == "on":
        import server_backup
        if server_backup.alarm():
            print("NOT turned on: the server backup has to be current and restored first")
            return 1
        (ds.data_dir(main_dir) / "price_keep_on").write_text(datetime.now(timezone.utc).isoformat() + "\n")
        print("ON: the next health scan trims the price folder")
        return 0
    if cmd == "args":
        if on:
            print("\n".join(rsync_args(d, today)))
        return 0
    if not d.is_dir():
        print("price folder: none here")
        return 0
    if cmd == "trim":
        if not on:
            print("price folder: OFF (waits for the operator's yes)")
            return 0
        n, freed, bad = trim(d, today)
        print(f"price folder: {n} unpacked days removed, {freed / 1e9:.2f} GB" + "".join(f"\n  KEPT {x}" for x in bad))
        return 1 if bad else 0
    old, total = old_days(d, today), sum(p.stat().st_size for p in d.iterdir() if p.is_file())
    print(f"price folder: {total / 1e9:.2f} GB, {'ON' if on else 'OFF'}; trim would remove {len(old)} unpacked files, {sum(p.stat().st_size for p in old) / 1e9:.2f} GB "
          f"({sum(not p.with_name(p.name + '.gz').exists() for p in old)} need a .gz first); days missing: {', '.join(missing_days(d, today)[-5:]) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
