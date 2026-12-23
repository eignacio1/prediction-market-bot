"""GG-2169: hockey results sit in data/shadow/nhl/settled under `outcome`; the game counters must see them."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import forward_counts_read as fc  # noqa: E402
import proof_scoreboard as ps  # noqa: E402


def _ledgers(tmp_path):
    (tmp_path / "shadow" / "settled").mkdir(parents=True)
    d = tmp_path / "nhl" / "settled"
    d.mkdir(parents=True)
    base = {"market_type": "NHL_PUCK_LINE", "start_time_utc": "2026-12-15T00:00:00Z", "run_id": "r"}
    rows = [{**base, "market_ticker": "KXNHLSPREAD-26DEC14AAABBB-AAA1", "outcome": 1}, {**base, "market_ticker": "KXNHLSPREAD-26DEC14AAABBB-AAA2", "outcome": 0},
            {**base, "market_ticker": "KXNHLSPREAD-26DEC14CCCDDD-CCC1", "outcome": None}]
    (d / "NHL_PUCK_LINE_T1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path / "shadow", tmp_path / "nhl"


def test_forward_counts_sees_hockey_once_per_game(tmp_path):
    shadow, nhl = _ledgers(tmp_path)
    out = fc.stream(shadow, fc.Counts(datetime(2026, 12, 20, tzinfo=timezone.utc)), nhl).result()
    assert out["NHL|NHL_PUCK_LINE"]["games_settled_total"] == 1                       # two strikes, one game; the unsettled game is not counted
    assert out["NHL|NHL_PUCK_LINE"]["games_since"]["2026-12-14T00:00:00Z"] == 1


def test_scoreboard_counts_hockey_for_the_pooled_test(tmp_path):
    shadow, nhl = _ledgers(tmp_path)
    assert ps.counts(ps.game_index(shadow, nhl), {})["H-POOLED-1"] == "<=1 games"
