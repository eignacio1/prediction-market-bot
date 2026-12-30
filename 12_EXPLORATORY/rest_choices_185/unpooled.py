"""W185.2, added after the first look (not declared): the same steps with no pooling, each leaf judged on its own orders.
``python3.11 unpooled.py <raw dir>`` from the repo root."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import steps
from table import HERE, table
from _fence import safe_out


def alone(cells, level=0.90):
    """``partial_pool``'s shape with no pooling."""
    return {"cells": [{"cell": k, "shrunk": m, "post_se": s, "B": 0.0} for k, (m, s) in cells.items()]}


def main(raw: Path) -> None:
    d = table(raw)
    steps.partial_pool = alone
    got = {"S0": steps.simple(d), **{k: steps.held_out(d, steps.STEPS[k]) for k in ("S1", "S2", "S3")}}
    res = {"steps": {k: steps.score(d, v) for k, v in got.items()},
           "paired": {f"{a}-{b}": steps.paired(d, got[a], got[b]) for a, b in (("S1", "S0"), ("S2", "S1"), ("S3", "S2"), ("S3", "S0"))}}
    safe_out(HERE / "unpooled.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
