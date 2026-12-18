"""W164.1: pot_of_gold_rfq_answers_read on a fixture ledger; run_pot_of_gold --dry-run writes nothing; the two box keys are filed."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import pot_of_gold_rfq_answers_read as RD  # noqa: E402
import box_tasks as BT  # noqa: E402


def _w(p, recs):
    p.write_text("".join(json.dumps(r) + "\n" for r in recs))


def test_reader_counts_rate_latency_and_price_gap(tmp_path):
    led = tmp_path / "L.jsonl"
    d1, d2 = "2026-12-01", "2026-12-02"
    _w(led, [
        dict(event="rfq_created", day=d1, ts_utc="2026-12-01T18:17:00Z", market_ticker="A"),
        dict(event="rfq_created", day=d1, ts_utc="2026-12-01T18:17:01Z", market_ticker="B"),
        dict(event="quote", day=d1, market_ticker="A", time_to_quote_s=4.0, buy_yes_price=0.12, engine_p=0.10, yes_minus_engine=0.02, yes_minus_product=0.01, overround=1.1),
        dict(event="no_quote", day=d1, market_ticker="B"),
        dict(event="not_listed_on_demo", day=d2, ts_utc="2026-12-02T18:17:00Z", market_ticker="C"),
        dict(event="rfq_failed", day=d2, market_ticker="D"),
    ])
    s = RD.summarize(RD.read(led))
    r1, r2 = s["rows"]
    assert (r1["sent"], r1["answered"], r1["answer_rate"], r1["no_quote"]) == (2, 1, 0.5, 1)
    assert r1["lat_med_s"] == 4.0 and r1["yes_minus_engine_med"] == 0.02 and r1["overround_med"] == 1.1
    assert (r2["sent"], r2["answered"], r2["answer_rate"], r2["not_listed"], r2["rfq_failed"]) == (0, 0, None, 1, 1)
    assert s["pooled"]["answer_rate"] == 0.5 and s["pooled"]["nights"] == 2
    assert s["first"] == "2026-12-01T18:17:00Z"


def test_reader_no_settlement_or_pnl_column():
    cols = set(RD.summarize(dict(nights={"d": dict(sent=1, answered=1, no_quote=0, not_listed=0, failed=0, lat=[1.0], yes_eng=[], yes_prod=[], over=[], buy_yes=[], eng=[])}, first=None, last=None))["rows"][0])
    assert not [c for c in cols if any(w in c for w in ("settle", "outcome", "pnl", "won", "result"))]


def test_reader_missing_ledger_is_a_line_not_a_crash(tmp_path, capsys):
    assert RD.main([str(tmp_path / "none.jsonl")]) == 0
    assert "ledger_missing" in capsys.readouterr().out


def test_dry_run_writes_no_ledger_and_asks_no_rfq(tmp_path, monkeypatch, capsys):
    import run_pot_of_gold as PG
    monkeypatch.setenv(PG.SWITCH, "on")
    out = tmp_path / "pog.jsonl"
    rc = PG.main(["--draws-root", str(tmp_path / "draws"), "--combos", str(_empty(tmp_path)), "--out", str(out), "--no-anchor", "--rfq", "--dry-run"])
    assert rc == 0 and not out.exists()
    line = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert line["dry_run"] is True and line["out"] is None and "peak_rss_mb" in line


def _empty(tmp_path):
    p = tmp_path / "c.json"
    p.write_text("[]")
    return p


def test_box_keys_filed_with_memory_caps():
    assert "MemoryMax=300M" in BT.TASKS["pot_of_gold_dry"] and "--dry-run" in BT.TASKS["pot_of_gold_dry"]
    assert "pot_of_gold_rfq_answers_read.py" in BT.TASKS["pot_of_gold_rfq_answers_read"]
