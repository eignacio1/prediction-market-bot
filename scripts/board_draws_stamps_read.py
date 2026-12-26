#!/usr/bin/env python3
"""Read-only: which price switches each saved board game was built with (the inputs stamps of its draws file). No draw array is loaded, nothing is written.

Usage: python3 scripts/board_draws_stamps_read.py [--root DIR] [--hours 12]
One line per game file newer than --hours: event, model id, as_of and the stamps that name who-plays, season shifts, team form, ratings or facts.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WANT = ("players_follow", "season_shift", "who", "avail", "form", "rating", "usage", "sim")


def read(root: Path, hours: float, now: float | None = None) -> list[dict]:
    now = time.time() if now is None else now
    out = []
    for p in sorted(root.glob("*/*.npz")):
        if p.name.endswith(".tmp.npz") or now - p.stat().st_mtime > hours * 3600:
            continue
        with np.load(p, allow_pickle=False) as z:  # ledger-read-ok: only the small __meta__ member is decompressed
            m = json.loads(str(z["__meta__"]))
        st = {k: str(v)[:160] for k, v in (m.get("inputs_stamp") or {}).items() if any(w in k.lower() for w in WANT)}
        out.append({"sport": m["sport"], "game": p.stem, "model_id": m["model_id"], "as_of": m["as_of"], "stamps": st})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT / "exp_output" / "BOARD_DRAWS"))
    ap.add_argument("--hours", type=float, default=12.0)
    a = ap.parse_args()
    rows = read(Path(a.root), a.hours)
    for r in rows:
        print(json.dumps(r))
    print(json.dumps({"games": len(rows)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
