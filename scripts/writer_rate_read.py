"""W143.5 / GG-2049: MB per day per writer from the rows' own timestamps (read-only; tail-sampled so the live box is not loaded;
not a df delta, so a one-time cut cannot hide in it).
Run on the box: nice -n 19 ionice -c3 python3 scripts/writer_rate_read.py [--min-mb 3]"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

IDLE_DAYS = 2.0
TS_KEYS = ("ts", "ts_utc", "timestamp", "captured_at", "recorded_at", "logged_at", "created_at", "snapshot_ts", "time", "t", "forecast_ts", "placed_at")


def _ts(r):
    if isinstance(r, dict):
        for k in TS_KEYS:
            v = r.get(k)
            if isinstance(v, (int, float)) and v > 1e9:
                return v / 1000 if v > 1e12 else float(v)
            if isinstance(v, str) and len(v) >= 19 and v[4] == "-":
                try:
                    return datetime.fromisoformat(v.replace("Z", "+00:00")).replace(tzinfo=None).replace(tzinfo=timezone.utc).timestamp()
                except ValueError:
                    pass
    return None


def tail_rate(p: Path, tail_mb: float = 8.0):
    """(MB/day, span_hours, n_rows) from the last ``tail_mb`` of a plain jsonl: bytes of complete lines / the span their own timestamps cover.
    None when no two timestamps parse. Reads only the tail, so the live box is not loaded."""
    size = p.stat().st_size
    with open(p, "rb") as f:
        f.seek(max(0, size - int(tail_mb * 1e6)))
        data = f.read()
    lines = data.split(b"\n")[1:-1] if size > tail_mb * 1e6 else data.split(b"\n")[:-1]
    ts, nbytes = [], 0
    for raw in lines:
        t = None
        try:
            t = _ts(json.loads(raw))
        except ValueError:
            pass
        if t:
            ts.append(t)
            nbytes += len(raw) + 1
    if len(ts) < 2 or max(ts) - min(ts) < 60:
        return None
    span_d = (max(ts) - min(ts)) / 86400.0
    return nbytes / 1e6 / span_d, span_d * 24, len(ts), max(ts)


def life_rate(p: Path, last_ts: float):
    """MB/day over the file's whole life: size / (last row ts - first row ts). A seasonal writer is under-stated while idle."""
    with open(p, "rb") as f:
        head = f.read(200000).split(b"\n")
    for raw in head[:-1]:
        try:
            t = _ts(json.loads(raw))
        except ValueError:
            t = None
        if t:
            d = (last_ts - t) / 86400.0
            return p.stat().st_size / 1e6 / d if d >= 1 else None
    return None


def sizes(root: Path) -> dict:
    """{path: bytes} for every file >= 0.3 MB under logs/, exp_output/, data/ -- two of these a day apart give the TRUE MB/day per file."""
    out = {}
    for sub in ("logs", "exp_output", "data"):
        for p in (root / sub).rglob("*"):
            try:
                if p.is_file() and not p.is_symlink() and p.stat().st_size >= 300000:
                    out[str(p)] = p.stat().st_size
            except OSError:
                pass
    return out


def diff(a: dict, b: dict, days: float, top: int = 40) -> list:
    """[(MB/day, path)] for files that grew between snapshot a and b (b - a) / days; new files count in full."""
    rows = [((b[k] - a.get(k, 0)) / 1e6 / days, k) for k in b if b[k] > a.get(k, 0)]
    return sorted(rows, reverse=True)[:top]


def main(argv):
    if "--sizes" in argv:
        print(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "files": sizes(Path("."))}))
        return
    min_mb = float(argv[argv.index("--min-mb") + 1]) if "--min-mb" in argv else 3.0
    root = Path(".")
    rows, undated = [], []
    now = datetime.now(timezone.utc).timestamp()
    for sub in ("logs", "exp_output", "data"):
        for p in sorted((root / sub).rglob("*.jsonl")):
            if not p.is_file() or "thin_capture" in str(p) or p.stat().st_size < min_mb * 1e6:
                continue
            r = tail_rate(p)
            if r is not None and now - r[3] > IDLE_DAYS * 86400:
                r = (0.0, r[1], r[2], r[3])            # idle: its last row is old, so today's rate is 0 (the tail span is history)
            if r is not None:
                r = r + (life_rate(p, r[3]),)
            if r is None:
                undated.append((p, p.stat().st_size))
            else:
                rows.append((r[0], str(p), p.stat().st_size / 1e6, r[1], r[2], r[4]))
    rows.sort(reverse=True)
    print("# writer_rate_read - uncompressed MB/day = bytes of the last <=8 MB of each file / the span its own row timestamps cover")
    print("# (a short span means the writer is busy NOW; a night-only or in-season writer is over-stated by 24/active-hours)")
    print("%8s  %8s  %9s  %7s  %s" % ("now/day", "life/day", "size MB", "span h", "file"))
    for rate, rel, mb, h, n, lr in rows[:40]:
        print("%8.1f  %8s  %9.1f  %7.1f  %s" % (rate, "-" if lr is None else "%.1f" % lr, mb, h, rel))
    by = {}
    for rate, rel, _mb, _h, _n, lr in rows:
        k = str(Path(rel).parent)
        a = by.setdefault(k, [0.0, 0.0])
        a[0] += rate
        a[1] += lr if lr is not None else 0.0
    print("BY STORE, MB/day (now = busy-window tail; life = whole-life average), every file not only the top 40:")
    for k, v in sorted(by.items(), key=lambda kv: -kv[1][1]):
        print("%8.1f %8.1f  %s" % (v[0], v[1], k))
    print("%8.1f %8.1f  TOTAL" % (sum(v[0] for v in by.values()), sum(v[1] for v in by.values())))
    print("UNDATED / single-row-state (no rate):")
    for p, sz in undated[:25]:
        print("  %8.1f MB  %s" % (sz / 1e6, p))


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])
