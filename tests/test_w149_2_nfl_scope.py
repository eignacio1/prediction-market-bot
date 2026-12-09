"""W149.2 (SW-10 D3/D13, GG-2063): PM_NFL_PER_LEAF_SCOPE. Proofs: (1) unset / unknown = byte-identical to the W148.1 golden (shipped withholding);
(2) earned_leaf + taker OFF never places the leaf (no resting order, ever); (3) earned_leaf + taker ON after the cutoff releases only the leaf's RIDE
rows, as taker orders; (4) lift_all releases the rest, the leaf still taker-only; (5) before the cutoff every value is withhold_all with the same
reason string; (6) nothing else in the process reads the switch."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import w148_1_replay as fx  # noqa: E402
from prediction_market_bot.decision_trees import arm_orders as ao  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402

GOLDEN = json.loads((Path(__file__).parent / "fixtures" / "w148_1_off_golden.json").read_text())
BASE = {"ARM_ORDERS": "on"}
TAKER = {elt.SWITCH_ENV: "on"}
BEFORE = datetime(2026, 12, 8, 9, 59, 59, tzinfo=timezone.utc)
LEAF_ROWS = {"n1", "n2", "n7", "n8"}   # the earned leaf's RIDE rows in the fixture slate


def nfl(out):
    return [r for r in out["results"] if r.get("sport") == "NFL" and str(r.get("row_id", "")).startswith("n")]


def placed(out):
    return {r["row_id"].split("|")[0] for r in nfl(out) if r.get("event") == "arm_order"}


@pytest.mark.parametrize("val", ["", "withhold_all", "WITHHOLD_ALL", "lift", "earned-leaf", "on", "true", "1", "earned_leaf please"])
@pytest.mark.parametrize("taker", [{}, TAKER])
def test_default_and_unrecognised_equal_golden(tmp_path, monkeypatch, val, taker):
    sw = {**BASE, **taker, **({ao.SCOPE_ENV: val} if val else {})}
    out = fx.replay(ao, monkeypatch, sw, tmp_path / "a")
    assert out == GOLDEN["shipped"]


def test_earned_leaf_scope_taker_off_never_places_the_leaf(tmp_path, monkeypatch):
    out = fx.replay(ao, monkeypatch, {**BASE, ao.SCOPE_ENV: "earned_leaf"}, tmp_path / "a")
    assert out == GOLDEN["shipped"]
    assert not (placed(out) & LEAF_ROWS)


def test_earned_leaf_scope_taker_on_releases_only_the_leaf_as_taker(tmp_path, monkeypatch):
    out = fx.replay(ao, monkeypatch, {**BASE, **TAKER, ao.SCOPE_ENV: "earned_leaf"}, tmp_path / "a")
    shipped = placed(GOLDEN["shipped"])
    assert placed(out) - shipped == LEAF_ROWS
    assert shipped <= placed(out)
    for r in nfl(out):
        if r["row_id"].split("|")[0] in LEAF_ROWS and r.get("event") == "arm_order":
            assert r["placement"] == elt.PLACEMENT
    # every neighbour leaf / other-arm row stays withheld with the same reason
    for r in nfl(out):
        if r["row_id"].split("|")[0] in ("n3", "n4"):
            assert r["reason"] == ao.NFL_PER_LEAF_REASON


def test_lift_all_taker_off_keeps_the_leaf_taker_only(tmp_path, monkeypatch):
    out = fx.replay(ao, monkeypatch, {**BASE, ao.SCOPE_ENV: "lift_all"}, tmp_path / "a")
    assert placed(out) & LEAF_ROWS == set()
    assert {"n3", "n4"} <= placed(out)
    assert not [r for r in nfl(out) if r.get("placement") == elt.PLACEMENT]


def test_lift_all_taker_on_releases_everything_leaf_as_taker(tmp_path, monkeypatch):
    out = fx.replay(ao, monkeypatch, {**BASE, **TAKER, ao.SCOPE_ENV: "lift_all"}, tmp_path / "a")
    assert placed(out) >= LEAF_ROWS | {"n3", "n4", "n5"}
    assert {r["row_id"].split("|")[0] for r in nfl(out) if r.get("placement") == elt.PLACEMENT} == LEAF_ROWS


@pytest.mark.parametrize("scope", ["earned_leaf", "lift_all"])
def test_before_cutoff_equals_withhold_all_with_a_refusal_field_only(tmp_path, monkeypatch, scope):
    out = fx.replay(ao, monkeypatch, {**BASE, **TAKER, ao.SCOPE_ENV: scope}, tmp_path / "a", now=BEFORE)
    gold = fx.replay(ao, monkeypatch, {**BASE, **TAKER}, tmp_path / "b", now=BEFORE)
    strip = lambda o: [{k: v for k, v in r.items() if k not in ("nfl_per_leaf_scope_refused", "nfl_per_leaf_scope")} for r in o["results"]]  # noqa: E731
    assert strip(out) == strip(gold)
    assert out["calls"] == gold["calls"]
    held = [r for r in nfl(out) if r.get("reason") == ao.NFL_PER_LEAF_REASON]
    assert held and all(r.get("nfl_per_leaf_scope_refused") == ao.SCOPE_REFUSAL for r in held)


def test_cutoff_is_exactly_the_taker_cutoff(tmp_path, monkeypatch):
    at = fx.replay(ao, monkeypatch, {**BASE, **TAKER, ao.SCOPE_ENV: "earned_leaf"}, tmp_path / "a", now=elt.NOT_BEFORE)
    assert placed(at) & LEAF_ROWS == LEAF_ROWS


def test_scope_value_reader():
    assert ao.per_leaf_scope("") == ao.per_leaf_scope("x") == "withhold_all"
    assert ao.per_leaf_scope(" Earned_Leaf ") == "earned_leaf" and ao.per_leaf_scope("LIFT_ALL") == "lift_all"


def test_the_switch_is_an_order_switch_not_a_logging_key():
    from prediction_market_bot.decision_trees import logging_switches as ls
    assert ao.SCOPE_ENV not in ls.LOGGING_KEYS
    env = (ROOT / "deploy" / "demo_fill.env").read_text().splitlines()
    # D13 flip (operator, demo, Kelly 0): shipped ON as scope earned_leaf; exactly one live line, never lift_all
    assert [l.strip() for l in env if l.startswith("PM_NFL_PER_LEAF_SCOPE")] == ["PM_NFL_PER_LEAF_SCOPE=earned_leaf"]


def test_only_arm_orders_reads_the_scope():
    hits = [p for p in (ROOT / "src").rglob("*.py") if "PM_NFL_PER_LEAF_SCOPE" in p.read_text()]
    assert {p.name for p in hits} == {"arm_orders.py"}


def _closure(start):
    import ast
    src, seen, stack = ROOT / "src", set(), [start]
    while stack:
        m = stack.pop()
        if m in seen:
            continue
        p = Path(m) if m.endswith(".py") else None
        if p is None:
            base = src / Path(*m.split("."))
            p = base.with_suffix(".py") if base.with_suffix(".py").exists() else (base / "__init__.py")
        if not p.exists():
            continue
        seen.add(m)
        for n in ast.walk(ast.parse(p.read_text())):
            names = [a.name for a in n.names] if isinstance(n, ast.Import) else (
                [n.module] + [n.module + "." + a.name for a in n.names] if isinstance(n, ast.ImportFrom) and n.module and n.level == 0 else [])
            stack += [x for x in names if x.startswith("prediction_market_bot") and x not in seen]
    return seen


@pytest.mark.parametrize("reader", ["scripts/look_3_cut.py", "scripts/ab_read.py", "scripts/exec_fills_export.py",
                                    "prediction_market_bot.c5_execution.placement.join", "prediction_market_bot.c5_execution.placement.ab_read",
                                    "prediction_market_bot.c5_execution.placement.fill_join", "prediction_market_bot.c5_execution.demo_fill_policy"])
def test_look_2_readers_do_not_import_arm_orders(reader):
    """arm_orders.py is outside H-EXEC-4 Look 2's import closure, so editing it cannot move Look 2's read."""
    start = str(ROOT / reader) if reader.endswith(".py") else reader
    assert not [m for m in _closure(start) if m.endswith("decision_trees.arm_orders")]
