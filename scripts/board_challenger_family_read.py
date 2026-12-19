#!/usr/bin/env python3
"""W166.5: read a board-mode challenger ledger and print, per family, what the engine priced and what it did not, with reasons. COUNTS ONLY, report only.

  python3 scripts/board_challenger_family_read.py --ledger exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl [--draws-root DIR --sport nhl]

Per family (series ticker, as the ledger's ``family``): rows, engine-priced (``engine_p`` not None), unpriced by ``engine_unpriced_reason``, anchored vs raw-engine route
(``engine_route_basis``), ``anchor_status`` counts, the engine route's side counts (``dual.engine.side``, None = the router picked no side), and the min / median / max of ``engine_p``. Never reads
an outcome. The ledger is streamed one line at a time (it is a ledger: never ``readlines``); with ``--draws-root`` it also prints the stored games' count and bytes
(what the producer wrote to that scratch store). Nothing is written.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot import io_jsonl  # noqa: E402


def summarize(lines, only_ts=None) -> dict:
    fam: dict = defaultdict(lambda: {"rows": 0, "priced": 0, "unpriced": Counter(), "basis": Counter(), "anchor": Counter(), "side": Counter(), "p": [], "errors": 0, "games": set()})
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        if only_ts is not None and r.get("ts") != only_ts:
            continue
        f = fam[r.get("family") or ("error" if r.get("error") else "?")]
        f["rows"] += 1
        if r.get("error"):
            f["errors"] += 1
            continue
        f["games"].add(r.get("game_key"))
        if r.get("engine_p") is None:
            f["unpriced"][r.get("engine_unpriced_reason") or "none"] += 1
        else:
            f["priced"] += 1
            f["p"].append(float(r["engine_p"]))
        f["basis"][str(r.get("engine_route_basis"))] += 1
        f["anchor"][str(r.get("anchor_status"))] += 1
        e = (r.get("dual") or {}).get("engine")
        f["side"][str(None if e is None else e.get("side"))] += 1
    out = {}
    for k, f in sorted(fam.items()):
        p = sorted(f["p"])
        out[k] = {"rows": f["rows"], "games": len(f["games"]), "engine_priced": f["priced"], "unpriced": dict(f["unpriced"]), "errors": f["errors"],
                  "route_basis": dict(f["basis"]), "anchor_status": dict(f["anchor"]), "engine_route_side": dict(f["side"]),
                  "engine_p": None if not p else {"min": round(p[0], 4), "median": round(statistics.median(p), 4), "max": round(p[-1], 4)}}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--draws-root")
    ap.add_argument("--sport")
    ap.add_argument("--last-run", action="store_true", help="only the rows of the newest run (the ledger is append-only; a run's rows share one ts)")
    a = ap.parse_args(argv)
    if not os.path.exists(a.ledger):
        print(json.dumps({"event": "BOARD_CHALLENGER_FAMILY_READ", "ledger": a.ledger, "error": "ledger_missing"}))
        return 0
    newest = None
    if a.last_run:
        with io_jsonl.open_jsonl(a.ledger) as fh:
            for line in fh:
                if line.strip():
                    t = json.loads(line).get("ts")
                    newest = t if newest is None or (t and t > newest) else newest
    with io_jsonl.open_jsonl(a.ledger) as fh:
        fams = summarize(fh, newest)
    res = {"event": "BOARD_CHALLENGER_FAMILY_READ", "ledger": a.ledger, "run_ts": newest, "rows": sum(f["rows"] for f in fams.values()),
           "engine_priced": sum(f["engine_priced"] for f in fams.values()), "families": fams}
    if a.draws_root and a.sport:
        d = os.path.join(a.draws_root, a.sport)
        files = [f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.endswith(".npz") and not f.endswith(".tmp.npz")]
        res["store"] = {"games": len(files), "bytes": sum(os.path.getsize(os.path.join(d, f)) for f in files)}
    print(json.dumps(res, sort_keys=True, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
