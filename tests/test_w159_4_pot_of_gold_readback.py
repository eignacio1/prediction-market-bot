"""W159.4: the pot-of-gold readback is read-only, counts and memory only, and its per-day row check catches a ledger that disagrees with the run lines."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import nfl_pot_of_gold_readback as R  # noqa: E402
import box_tasks as bt  # noqa: E402

DAY = "2026-12-20"


def _tree(tmp, rows_in_ledger, rows_claimed):
    (tmp / "exp_output" / "COMBO_SHADOW").mkdir(parents=True)
    (tmp / "logs").mkdir()
    led = tmp / "exp_output" / "COMBO_SHADOW" / "NFL_MULTIGAME_COMBO.jsonl"
    led.write_text("".join(json.dumps(dict(ts_utc=f"{DAY}T17:41:00+00:00", engine_p=(0.1 if i % 2 else None), yes_ask=(0.2 if i == 0 else None), yes_bid=None,
                                           arm="pot_of_gold", edge_yes_after_fee=0.5)) + "\n" for i in range(rows_in_ledger)))
    (tmp / "logs" / "nfl_multigame_combo_shadow.log").write_text(
        "noise\n" + json.dumps({"event": "NFL_MULTIGAME_COMBO_RUN", "ts": f"{DAY}T17:41:00+00:00", "rows": rows_claimed, "capped": 2,
                                "truncated": False, "rss_peak_mb": 301.5}) + "\nTraceback (most recent call last):\n")


def test_agreeing_ledger_and_run_lines(tmp_path, capsys):
    _tree(tmp_path, 4, 4)
    assert R.main(["--root", str(tmp_path), "--day", DAY]) == 0
    out = capsys.readouterr().out
    mg = next(l for l in out.splitlines() if l.startswith("  " + DAY) and "ledger_rows=4" in l)
    assert "[AGREE]" in mg and "fully_priced=2" in mg and "quoted=1" in mg and "eligible=0" in mg and "rss_peak_max_mb=301.5" in mg and "capped=2" in mg and "tracebacks=1" in mg


def test_disagreement_is_flagged_and_no_value_is_printed(tmp_path, capsys):
    _tree(tmp_path, 3, 5)
    R.main(["--root", str(tmp_path), "--day", DAY])
    out = capsys.readouterr().out
    assert "[DISAGREE]" in out
    assert "pot_of_gold" not in out and "0.5" not in out and "0.1" not in out.replace("0.1.", "")   # no arm, edge or engine_p value ever reaches the output


def test_absent_files_do_not_raise_and_task_is_read_only(tmp_path, capsys):
    assert R.main(["--root", str(tmp_path), "--days", "1"]) == 0 and "(ledger absent)" in capsys.readouterr().out
    cmd = bt.TASKS["nfl_pot_of_gold_readback"]
    assert "MemoryMax=120M" in cmd and not any(w in cmd for w in (" install", "uninstall", "crontab", "rm ", "git "))
