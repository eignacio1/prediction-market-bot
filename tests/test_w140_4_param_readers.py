"""W140.4 (GG-2034): the two recurring ledger readers the parametric detector found are streamed, and give the same answer.

Each test runs the CURRENT code and the replaced expression (``path.read_text().splitlines()``, swapped back in by monkeypatching the
streaming helper the converted code now calls) on one fixture and compares: torn lines, blank lines, rows of other days / other events,
a missing file, and CRLF endings. The converted functions only read a ledger; nothing else about them changed.
"""
from __future__ import annotations

import json
import sys
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT / "scripts"), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import combo_rfq_demo as crd  # noqa: E402
import run_band_monitor as rbm  # noqa: E402
from tests.test_band_monitor import _t4_ledger_row  # noqa: E402


def _old(path):
    """The replaced expression, exactly."""
    return Path(path).read_text().splitlines()


def _rfq_ledger(path: Path, n: int = 40, torn: bool = True, crlf: bool = False):
    rows = [json.dumps({"event": "rfq_created", "day": "2026-12-03" if i % 3 else "2026-12-02", "i": i}) for i in range(n)]
    rows += [json.dumps({"event": "quote", "day": "2026-12-03"}), "", "   "]
    if torn:
        rows.append('{"event": "rfq_created", "day": "2026-12-03", "tru')     # a row cut short by a crash: json error, skipped
    path.write_text(("\r\n" if crlf else "\n").join(rows) + "\n")


def test_nightly_remaining_matches_the_whole_file_expression(tmp_path, monkeypatch):
    for crlf in (False, True):
        led = tmp_path / f"c{int(crlf)}" / "COMBO_RFQ_DEMO.jsonl"
        led.parent.mkdir()
        _rfq_ledger(led, crlf=crlf)
        new = {d: crd.nightly_remaining(led, d) for d in ("2026-12-03", "2026-12-02", "2026-12-01")}
        monkeypatch.setattr(crd, "iter_lines", _old)
        old = {d: crd.nightly_remaining(led, d) for d in ("2026-12-03", "2026-12-02", "2026-12-01")}
        monkeypatch.undo()
        assert new == old
        assert new["2026-12-01"] == crd.R.MAX_RFQS_PER_NIGHT and new["2026-12-03"] < new["2026-12-01"]    # the fixture does count rows
    assert crd.nightly_remaining(tmp_path / "missing.jsonl", "2026-12-03") == crd.R.MAX_RFQS_PER_NIGHT


def test_nightly_remaining_peak_memory_is_a_small_fraction_of_the_file(tmp_path, monkeypatch):
    led = tmp_path / "COMBO_RFQ_DEMO.jsonl"
    row = json.dumps({"event": "quote", "day": "2026-12-03", "pad": "x" * 180}) + "\n"
    led.write_text(row * 40000)                          # ~8 MB
    size = led.stat().st_size

    def peak():
        tracemalloc.start()
        crd.nightly_remaining(led, "2026-12-03")
        _cur, pk = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        return pk

    new = peak()
    monkeypatch.setattr(crd, "iter_lines", _old)
    old = peak()
    assert size > 7_000_000
    assert new < 0.1 * size, (new, size)
    assert old > 1.0 * size and old > 10 * new, (old, new)


def test_load_t4_ledger_matches_the_whole_file_expression(tmp_path, monkeypatch):
    rows = [_t4_ledger_row(f"T{i}", direction="NO" if i % 2 else "YES", outcome="WIN" if i % 3 else "LOSS") for i in range(30)]
    rows.append(_t4_ledger_row("VOID", outcome="VOID"))                      # not WIN / LOSS: skipped
    rows.append({**_t4_ledger_row("NOP"), "model_p": None})                  # no model_p: skipped
    rows.append({k: v for k, v in _t4_ledger_row("NOMIP").items() if k != "mip"})   # no mip: skipped
    p = tmp_path / "t4_mlb_resolved_ledger.jsonl"
    body = "\n".join(json.dumps(r) for r in rows[:10]) + "\n\n   \n" + "\r\n".join(json.dumps(r) for r in rows[10:]) + "\n"
    p.write_text(body)
    new = rbm.load_t4_ledger(p)
    monkeypatch.setattr(rbm, "iter_lines", _old)
    old = rbm.load_t4_ledger(p)
    assert new == old and len(new) == 30
    assert rbm.load_t4_ledger(tmp_path / "nope.jsonl") == []


def test_load_t4_ledger_still_raises_on_a_corrupt_row_as_before(tmp_path, monkeypatch):
    """The ledger is written by json.dumps, so a corrupt row is a real fault; the old code raised and so does the streamed one."""
    import pytest
    p = tmp_path / "l.jsonl"
    p.write_text(json.dumps(_t4_ledger_row("A")) + "\n{not json\n")
    with pytest.raises(ValueError):
        rbm.load_t4_ledger(p)
    monkeypatch.setattr(rbm, "iter_lines", _old)
    with pytest.raises(ValueError):
        rbm.load_t4_ledger(p)
