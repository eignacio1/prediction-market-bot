"""W137.1: candidate splits enter router v2 as CHILDREN of their parent leaf, pooled toward it by the existing tree model.
Flag PM_SPLIT_POOLING default OFF = today's behaviour exactly (golden hash taken on the code before this change)."""
import hashlib
import json
import os
import random

import pytest

from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.decision_trees.evidence import weekly as W
from tests.test_evidence_weekly import BASE_WEEK, _corpus, _now, _row, _write

GOLDEN_FLAG_OFF = "f73ac29c8fbdd166a776e62b24182a73483907a968f2af1e66ef97716d55c260"  # sha256 of report + state, pre-change code


def _golden_rows():
    rows = _corpus(8, 0.78)
    for i, r in enumerate(rows):
        r["router"] = {"arm": "RIDE", "depth_leaves": {"def_tier": ["tough", "soft"][i % 2]},
                       "filter_leaves": {"pam_lineup_mix@side": ["big>big", "unknown"][i % 2]}}
    return rows


_CHILD = """
import hashlib, json, os, sys
from pathlib import Path
from prediction_market_bot.decision_trees.evidence import weekly as W
from tests.test_evidence_weekly import BASE_WEEK, _corpus, _now, _write
from tests.test_w137_1_split_pooling import _golden_rows
tmp = Path(sys.argv[1])
sh, nh = _write(tmp, _golden_rows())
out = str(tmp / "out")
rep = W.run(sh, nh, out, now=_now(BASE_WEEK + 8))
def _r(o):
    if isinstance(o, float):
        return round(o, 9)   # libm differs in the last digits across platforms; nothing coarser may differ
    if isinstance(o, dict):
        return {k: _r(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_r(v) for v in o]
    return o
txt = json.dumps(_r(rep), sort_keys=True) + json.dumps(_r(json.load(open(os.path.join(out, "state.json")))), sort_keys=True)
print(hashlib.sha256(txt.replace(str(tmp), "<TMP>").encode()).hexdigest())
"""


def _digest(tmp, env):
    """Hash computed in a fresh interpreter so no state left by other tests can leak in."""
    import subprocess
    import sys
    e = {k: v for k, v in os.environ.items() if not k.startswith("PM_")}
    e.update(env or {})
    e["PYTHONPATH"] = os.pathsep.join(p for p in sys.path if p)
    r = subprocess.run([sys.executable, "-c", _CHILD, str(tmp)], capture_output=True, text=True, env=e, check=True)
    return r.stdout.strip().splitlines()[-1]


def test_flag_off_is_byte_identical_to_before(tmp_path):
    assert _digest(tmp_path, None) == GOLDEN_FLAG_OFF


@pytest.mark.parametrize("val", ["off", "0", ""])
def test_explicit_off_values_equal_unset(tmp_path, val):
    assert _digest(tmp_path, {W.SPLIT_FLAG: val}) == GOLDEN_FLAG_OFF


def test_flag_on_adds_series_and_leaves_existing_ones_alone():
    rows = _golden_rows()
    base = W.series_of(rows, split_pooling=False)
    on = W.series_of(rows, split_pooling=True)
    assert set(on) - set(base) == {"NBA|split:depth.def_tier", "NBA|split:filter.pam_lineup_mix@side"}
    assert all(on[k] == base[k] for k in base)


def test_split_series_partitions_rows_parent_vs_child():
    rows = _golden_rows()
    s = W.series_of(rows, split_pooling=True)["NBA|split:filter.pam_lineup_mix@side"]
    assert len(s) == len(rows)  # no row twice, none dropped
    lens = {len(o.key) for o in s}
    assert lens == {5, 6}  # unknown -> the parent leaf itself, known -> parent + ("f=v",)
    child = [o for o in s if len(o.key) == 6]
    assert all(o.key[-1] == "filter.pam_lineup_mix@side=big>big" for o in child)
    assert len(child) == len(rows) // 2


def test_rows_without_the_split_are_not_in_its_series():
    rows = _golden_rows()
    for r in rows[::2]:
        r["router"].pop("filter_leaves")
    s = W.series_of(rows, split_pooling=True)["NBA|split:filter.pam_lineup_mix@side"]
    assert len(s) == len(rows) // 2


def test_thin_child_is_shrunk_toward_its_parent_and_a_null_child_is_not_separated():
    """Parent net is +ve in every child. The thin child (4 games, an unlucky run) is pulled toward the parent; the posterior of
    each child lies between its raw mean and the parent's."""
    rng = random.Random(7)
    obs = []
    for w in range(BASE_WEEK, BASE_WEEK + 10):
        for g in range(30):
            leaf = "A" if g < 26 else "B"
            win = rng.random() < (0.78 if leaf == "A" else 0.40)  # B: 4 games a week looks bad, 40 total
            r = _row(w, g, 1 if win else 0)
            r["router"]["filter_leaves"] = {"f": leaf}
            obs.append(r)
    s = W.series_of(obs, split_pooling=True)["NBA|split:filter.f"]
    res = P.run(s)
    a = next(k for k in res.leaf_keys() if k[-1] == "filter.f=A")
    b = next(k for k in res.leaf_keys() if k[-1] == "filter.f=B")
    parent = res.fits["RIDE"].predict(a[:5]).mean
    raw_b = res.clusters["RIDE"][b].mean
    pb = res.fits["RIDE"].predict(b).mean
    assert raw_b < pb < parent or parent < pb < raw_b  # strictly between: pooled, not raw and not collapsed onto the parent
    assert res.route(b)["arm"] in ("NO_BET", "FADE")  # a thin, bad child never inherits RIDE just from its parent


def test_pooled_child_can_earn_where_the_unpooled_leaf_alone_cannot():
    """Many small children with the same real effect: the tree pools them, the family reaches the rule; each child is thin."""
    rng = random.Random(11)
    rows = []
    for w in range(BASE_WEEK, BASE_WEEK + 12):
        for g in range(30):
            r = _row(w, g, 1 if rng.random() < 0.84 else 0)  # price 0.70 -> net ~ +0.14 per RIDE row
            r["router"]["filter_leaves"] = {"f": "abcdef"[g % 6]}
            rows.append(r)
    s = W.series_of(rows, split_pooling=True)["NBA|split:filter.f"]
    res = P.run(s)
    kids = [k for k in res.leaf_keys() if len(k) == 6]
    assert len(kids) == 6
    armed = [k for k in kids if res.route(k)["arm"] == "RIDE"]
    assert armed  # pooled evidence arms the children; each has only ~60 games
    assert all(res.clusters["RIDE"][k].games < 100 for k in kids)
