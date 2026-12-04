"""W140.1: nfl_resolution_proof compares Kalshi's settlement with the nflverse outcome on settled NFL shadow rows."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("nfl_resolution_proof", ROOT / "scripts" / "nfl_resolution_proof.py")
proof = importlib.util.module_from_spec(_spec)
sys.modules["nfl_resolution_proof"] = proof
_spec.loader.exec_module(proof)

ML = "KXNFLGAME-26OCT04ARINYG-NYG"
SP = "KXNFLSPREAD-26OCT04ARINYG-NYG3"
TOT = "KXNFLTOTAL-26OCT04ARINYG-44"


def _shadow(d: Path, rows: list) -> None:
    d.mkdir(parents=True, exist_ok=True)
    (d / "NFL_NFL_MONEYLINE_T1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def _store(d: Path, rows: list) -> None:
    d.mkdir(parents=True, exist_ok=True)
    (d / "settlements_2026-10-05.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def _k(t, result, value=None):
    return {"ticker": t, "result": result, "settlement_value_dollars": value, "content_sha256": "h" + t,
            "retrieved_utc": "2026-10-05T00:00:00Z"}


def _no_net(*_a, **_k):
    raise AssertionError("the network must not be touched when the capture store has every ticker")


def test_identical_on_100_percent_reads_the_store_only(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 1.0}, {"market_ticker": SP, "band": "T1", "y": 0.0},
                             {"market_ticker": TOT, "band": "T1", "y": 0.5}])
    _store(tmp_path / "k", [_k(ML, "yes"), _k(SP, "no"), _k(TOT, "scalar", "0.5")])
    rep = proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=_no_net, state_fn=_no_net)
    assert rep["identical_on_100pct"] and rep["matched"] == 3 and rep["kalshi_source_counts"] == {"capture_store": 3}
    assert rep["verdict"].startswith("IDENTICAL ON 100%") and proof.exit_code(rep) == 0


def test_mismatch_is_listed_with_both_values(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 1.0}, {"market_ticker": SP, "band": "T1", "y": 1.0}])
    _store(tmp_path / "k", [_k(ML, "yes"), _k(SP, "no")])
    rep = proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=_no_net, state_fn=_no_net)
    assert not rep["identical_on_100pct"] and rep["mismatched"] == 1 and rep["matched"] == 1
    assert rep["mismatches"][0]["ticker"] == SP and "y=1.0" in rep["mismatches"][0]["reason"] and "'no'" in rep["mismatches"][0]["reason"]
    assert rep["verdict"].startswith("MISMATCH") and proof.exit_code(rep) == 1


def test_tie_needs_scalar_at_half():
    assert proof.compare(0.5, {"result": "scalar", "value": 0.5}) is None
    assert proof.compare(0.5, {"result": "scalar", "value": 0.4}) is not None
    assert proof.compare(0.5, {"result": "yes", "value": 1.0}) is not None
    assert proof.compare(1.0, {"result": "scalar", "value": 1.0}) is not None


def test_unresolved_is_never_counted_as_a_match(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 1.0}, {"market_ticker": SP, "band": "T1", "y": 0.0}])
    _store(tmp_path / "k", [_k(ML, "yes")])
    rep = proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=lambda s, n: ({}, 1),
                      state_fn=lambda t: ("unknown", {}), pause_s=0)
    assert rep["matched"] == 1 and rep["unresolved"] == 1 and not rep["identical_on_100pct"]
    assert rep["unresolved_list"][0]["ticker"] == SP and "unknown" in rep["unresolved_list"][0]["why"]
    assert rep["verdict"].startswith("NOT PROVEN") and "100%" in rep["verdict"] and "IDENTICAL" not in rep["verdict"]
    assert proof.exit_code(rep) == 2


def test_live_fallback_is_used_when_the_store_lacks_a_ticker(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 0.0}])
    rep = proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=lambda s, n: ({}, 1),
                      state_fn=lambda t: ("settled", {"result": "no"}), pause_s=0)
    assert rep["identical_on_100pct"] and rep["kalshi_source_counts"] == {"kalshi_single": 1}


def test_budget_exhaustion_is_reported_not_hidden(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 1.0}, {"market_ticker": SP, "band": "T1", "y": 0.0}])
    ticks = iter(range(0, 1000, 100))
    rep = proof.prove(tmp_path / "s", tmp_path / "k", budget_s=150, bulk_fn=lambda s, n: ({}, 1),
                      state_fn=lambda t: ("settled", {"result": "yes"}), clock=lambda: next(ticks), pause_s=0)
    assert rep["unresolved"] >= 1 and any(u["why"] == "budget_exhausted" for u in rep["unresolved_list"])
    assert not rep["identical_on_100pct"]


def test_y_conflict_inside_the_shadow_rows_blocks_the_claim(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 1.0}, {"market_ticker": ML, "band": "T2", "y": 0.0}])
    _store(tmp_path / "k", [_k(ML, "yes")])
    rep = proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=_no_net, state_fn=_no_net)
    assert rep["y_conflicts_within_shadow"] == 1 and not rep["identical_on_100pct"] and proof.exit_code(rep) == 1


def test_no_rows_is_nothing_to_compare_not_a_pass(tmp_path):
    rep = proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=_no_net, state_fn=_no_net)
    assert not rep["identical_on_100pct"] and rep["verdict"].startswith("NOTHING TO COMPARE") and proof.exit_code(rep) == 4


def test_read_only_every_input_byte_identical(tmp_path):
    _shadow(tmp_path / "s", [{"market_ticker": ML, "band": "T1", "y": 1.0}])
    _store(tmp_path / "k", [_k(ML, "yes")])

    def snap():
        return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(tmp_path.rglob("*")) if p.is_file()}
    before = snap()
    proof.prove(tmp_path / "s", tmp_path / "k", bulk_fn=_no_net, state_fn=_no_net)
    assert snap() == before


def test_box_task_is_allowlisted_read_only():
    import box_tasks
    cmd = box_tasks.TASKS["nfl_resolution_proof_read"]
    assert cmd.startswith(box_tasks.PY) and "scripts/nfl_resolution_proof.py" in cmd
    assert ">" not in cmd and "install" not in cmd and "--apply" not in cmd
    assert box_tasks.NAME_RE.match("nfl_resolution_proof_read")
