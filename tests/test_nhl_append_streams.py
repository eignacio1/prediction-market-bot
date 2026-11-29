"""W132.1 / GG-2014: nhl_shadow_eval.append_rows dedups by streaming the cell file (no whole-file read)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import nhl_shadow_eval as ev


def _row(t):
    return {"run_id": "R1", "market_ticker": t, "market_type": "nhl_game_total", "band": "T3"}


def test_dedup_is_idempotent_and_never_reads_whole_file(tmp_path, monkeypatch):
    assert ev.append_rows([_row("A"), _row("B")], tmp_path) == {"nhl_game_total_T3": 2}
    monkeypatch.setattr(Path, "read_text", lambda *a, **k: (_ for _ in ()).throw(AssertionError("whole-file read")))
    assert ev.append_rows([_row("A"), _row("B"), _row("C")], tmp_path) == {"nhl_game_total_T3": 1}
    lines = (tmp_path / "nhl_game_total_T3.jsonl").open().read().splitlines()
    assert [json.loads(l)["market_ticker"] for l in lines] == ["A", "B", "C"]
