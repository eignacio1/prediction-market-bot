#!/usr/bin/env python3
"""W157.1: transcribe LEAF-MAP-FWD first looks that a box result's 60 KB bound cut from the printed table.

Reads a committed box-result .md whose JSON `new_looks` tail survived the cut, extracts every complete
`"<test id>": {...}` entry, rounds the numeric fields to 4 dp (the convention of the 83 entries recorded first:
"values as printed, 4 dp") and merges ONLY test ids that are not already in the looks file. Nothing is scored: this
copies numbers a committed look artifact already holds (COMMON_RULES_W157 rule 3). A recorded test is never changed
(PREREG: a recorded test is not re-scored); a tail entry that disagrees with a recorded one at 4 dp aborts the run.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _fence import safe_out  # noqa: E402

ID_RE = re.compile(r'"((?:L|FAM|POOLED)\|[^"]+)": \{')
FLOATS = ("mean", "lo90", "hi90", "p_gt0")
FIELDS = ("arm", "bh", "games", "games_with_position", "hi90", "judged_n", "kind", "lo90", "mean", "p_gt0",
          "reading", "rows", "scored", "scored_at", "source")


NOTE = ("LEAF-MAP-FWD first looks, one entry per test (112 recorded: 3 family, 107 leaf, 2 pooled). A test in this file is never "
        "re-scored (PREREG: a later look needs a new pre-registration). All 112 were scored in one run on the same 66,857 forward rows "
        "(box task 20261205T0849Z, 2026-12-05T08:50Z). 83 entries were copied from that run's printed table (values as printed, 4 dp); "
        "the other 29 (27 leaves + POOLED|NBA, POOLED|NHL) were cut from the printed table at the box's 60 KB bound and are transcribed "
        "from the same result file's JSON tail, rounded to 4 dp (W157.1, 12_EXPLORATORY/retro_route/transcribe_cut_tail.py). "
        "Nothing was re-scored.")


def parse_tail(text: str) -> dict:
    """Every complete test entry after the box's '[... N bytes cut ...]' marker (the whole text if no marker)."""
    m = re.search(r"\[\.\.\. \d+ bytes cut \.\.\.\]", text)
    tail = text[m.end():] if m else text
    dec = json.JSONDecoder()
    out = {}
    for hit in ID_RE.finditer(tail):
        try:
            obj, _ = dec.raw_decode(tail[hit.end() - 1:])
        except ValueError:
            continue  # the entry the cut sliced through has no id and no braces; a bad tail entry is not guessed at
        out[hit.group(1)] = obj
    return out


def to_entry(obj: dict, source: str) -> dict:
    e = {k: obj[k] for k in FIELDS if k in obj and k != "source"}
    for k in FLOATS:
        e[k] = round(e[k], 4)
    e["source"] = source
    return {k: e[k] for k in sorted(e)}


def merge(looks: dict, tail: dict, source: str):
    """Returns (looks_with_new, added_ids). Aborts if the tail disagrees with a recorded entry at 4 dp."""
    merged, added = dict(looks), []
    for tid, obj in sorted(tail.items()):
        e = to_entry(obj, source)
        if tid in looks:
            for k in FIELDS:
                if k in ("source", "scored_at"):
                    continue
                if k == "reading" and looks[tid].get(k) != e.get(k):
                    print("WARNING recorded reading differs (numbers agree; entry left as recorded): %s %r" % (tid, looks[tid].get(k)))
                    continue
                if looks[tid].get(k) != e.get(k):
                    raise SystemExit("DISAGREES with recorded %s: %s %r != %r" % (tid, k, e.get(k), looks[tid].get(k)))
            continue
        merged[tid] = e
        added.append(tid)
    return merged, added


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", required=True)
    ap.add_argument("--looks", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    doc = json.load(open(a.looks))
    merged, added = merge(doc["looks"], parse_tail(open(a.result).read()), a.source)
    print("tail entries added: %d; recorded now: %d" % (len(added), len(merged)))
    if a.write:
        doc["looks"] = dict(sorted(merged.items()))
        doc["note"] = NOTE
        with open(safe_out(a.looks), "w") as fh:
            json.dump(doc, fh, indent=1)  # same bytes layout as the file's first 83 entries: indent 1, no trailing newline
    return 0


if __name__ == "__main__":
    sys.exit(main())
