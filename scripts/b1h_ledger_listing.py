#!/usr/bin/env python3
"""W148.5 -- READ-ONLY listing of the ledger directories B1H reads, for the box (box task ``b1h_ledger_listing_read``; run outside 16Z-04Z).

For each directory B1H maps (and the unmapped MLB-hits places): the files, size, mtime, row count NOT computed (tail only), and the LAST row's
ts / band / slot / mode / market_type. It exists to turn "mapped from the writer's code" into "mapped from the box": a mapped cell that reads
'no rows' is a map question until this listing is in the repo. Streams nothing but each file's last ~4 KB; peak memory is a few MB."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

DIRS = ["data/shadow/nfl_inplay", "data/shadow/nhl_inplay", "data/shadow/nhl", "exp_output/COMBO_SHADOW", "exp_output/PREGAME_SHADOW_PASSYDS",
        "exp_output/PREGAME_SHADOW", "exp_output/PREGAME_SHADOW_EXP047"]
SKIP_ROWS = ("pass_log.jsonl",)
MAX_FILES = 60


def last_row(p: Path, nbytes: int = 4096) -> dict | None:
    with p.open("rb") as f:
        f.seek(0, os.SEEK_END)
        n = f.tell()
        f.seek(max(0, n - nbytes))
        lines = [x for x in f.read().decode("utf-8", "replace").splitlines() if x.strip()]
    for ln in reversed(lines):
        try:
            return json.loads(ln)
        except ValueError:
            continue
    return None


def describe(p: Path) -> str:
    st = p.stat()
    mt = datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%m-%d %H:%MZ")
    r = last_row(p) if p.suffix == ".jsonl" and st.st_size else None
    tag = "" if r is None else " | last: " + ", ".join(f"{k}={r[k]}" for k in ("ts_utc", "ts", "band", "slot", "mode", "market_type") if k in r)
    return f"  {p.name}  {st.st_size / 1024:.0f} KB  mtime {mt}{tag}"


def main() -> int:
    for d in DIRS:
        p = ROOT / d
        print(f"== {d}" + ("" if p.exists() else "  (absent)"))
        if not p.exists():
            continue
        files = sorted(x for x in p.iterdir() if x.is_file() and x.suffix in (".jsonl", ".gz") and x.name not in SKIP_ROWS)
        print(f"  {len(files)} ledger files" + (f" (newest {MAX_FILES} shown)" if len(files) > MAX_FILES else ""))
        for f in sorted(files, key=lambda x: x.stat().st_mtime)[-MAX_FILES:]:
            print(describe(f))
    print("== B1H view of the unmapped / special families")
    try:
        import distance_to_optimum as d
        for mt, band in (("NBA_SAME_GAME_COMBO", "T3"), ("NFL_PLAYER_PASS_YDS", "T1"), ("NFL_MONEYLINE", "T4NFL-ARITH"), ("NFL_MONEYLINE", "T5"),
                         ("MLB_PLAYER_PROP_HITS", "T1")):
            fl = d.cell_ledger(ROOT, mt, band)
            ok = d.cell_row_filter(mt, band)
            last = None if not fl else d._last_row(fl, datetime.now(timezone.utc), ok, 4 * 1024 * 1024 if ok else 262144)[0]
            print(f"  {mt} / {band}: files={'UNMAPPED' if fl is None else [x.name for x in fl]} last_row={last}")
    except Exception as e:  # noqa: BLE001 - a listing never fails the task
        print(f"  (B1H view unavailable: {type(e).__name__}: {e})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
