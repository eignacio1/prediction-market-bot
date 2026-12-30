#!/usr/bin/env python3
"""W187.1: are two draw stores the same to the last digit? usage: cmp_draws.py A/draws B/draws"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np
from prediction_market_bot.board_draws import store

a, b = (sorted(p for p in Path(d).rglob("*") if p.is_file()) for d in sys.argv[1:3])
assert [p.name for p in a] == [p.name for p in b], ("files differ", len(a), len(b))
same = arrays = 0
for x, y in zip(a, b):
    if x.suffix == ".npz":
        u, v = np.load(x), np.load(y)
        assert sorted(u.files) == sorted(v.files), x.name
        for k in u.files:
            assert u[k].dtype == v[k].dtype and u[k].shape == v[k].shape and u[k].tobytes() == v[k].tobytes(), (x.name, k)
            arrays += 1
    else:
        assert x.read_bytes() == y.read_bytes(), x.name
    same += 1
print(f"IDENTICAL {same} files, {arrays} arrays")
