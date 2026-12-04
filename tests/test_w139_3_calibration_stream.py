"""W139.3 (GG-2030): the daily calibration run (13:49Z) streams each cell's ledger instead of holding it; every field it reports is unchanged."""
import json
from datetime import datetime, timezone
from pathlib import Path

from prediction_market_bot.pregame_shadow import calibration_engine as ce, settled_schema

NOW = datetime(2026, 10, 7, tzinfo=timezone.utc)


def _old_jsonl(p: Path):
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def _ledger(tmp_path, rows, junk=True):
    p = tmp_path / "L.jsonl"
    lines = [json.dumps(r) for r in rows]
    if junk:
        lines[1:1] = ["{not json", "", "   "]
    p.write_text("\n".join(lines) + "\n")
    return p


def test_jsonl_and_ledger_summary_equal_the_whole_file_expressions(tmp_path):
    rows = [{"ts_utc": f"2026-10-0{1 + i % 5}T0{i % 9}:00:00Z", "k": i} for i in range(40)]
    p = _ledger(tmp_path, rows)
    old = _old_jsonl(p)
    assert ce._jsonl(p) == old
    assert ce.ledger_summary(p) == (len(old), max(r["ts_utc"] for r in old), min(r["ts_utc"] for r in old))
    assert ce.ledger_summary(tmp_path / "missing.jsonl") == (0, None, None) and ce._jsonl(tmp_path / "missing.jsonl") == []
    e = tmp_path / "empty.jsonl"
    e.write_text("")
    assert ce.ledger_summary(e) == (0, None, None)


def test_nhl_join_keeps_only_matched_ledger_rows_and_last_duplicate_wins(tmp_path):
    led = [{"run_id": "r1", "market_ticker": "M1", "ts_utc": "2026-10-01T00:00:00Z", "v": "first", "event_ticker": "E1"},
           {"run_id": "r1", "market_ticker": "M1", "ts_utc": "2026-10-01T00:01:00Z", "v": "last", "event_ticker": "E1"},
           {"run_id": "r2", "market_ticker": "M9", "ts_utc": "2026-10-01T00:02:00Z", "v": "unmatched", "event_ticker": "E9"}]
    lp = _ledger(tmp_path, led)
    sp = tmp_path / "S.jsonl"
    sp.write_text("".join(json.dumps(r) + "\n" for r in (
        {"run_id": "r1", "market_ticker": "M1", "outcome": 1}, {"run_id": "r1", "market_ticker": "NOPE", "outcome": 0})))
    got = ce.load_settled({"sport": "NHL", "ledger": lp, "settled": sp})
    # the old code: dict of every ledger row (last wins), settled rows without a ledger partner dropped
    old_led = {(r["run_id"], r["market_ticker"]): r for r in _old_jsonl(lp)}
    want = [n for n in (settled_schema.normalize(s, old_led.get((s.get("run_id"), s.get("market_ticker"))))
                        for s in _old_jsonl(sp) if old_led.get((s.get("run_id"), s.get("market_ticker"))) is not None) if n is not None]
    assert got == want and len(got) == 1 and got[0]["v"] == "last"


def test_run_reports_rows_last_row_and_projection_start_from_the_stream(tmp_path):
    d = tmp_path / "exp_output/PREGAME_SHADOW"
    (d / "settled").mkdir(parents=True)
    rows = [{"market_ticker": f"M{i}", "band": "T1", "ts_utc": f"2026-10-0{1 + i % 5}T00:{i % 60:02d}:00Z", "game_key": f"G{i:03d}", "p_yes": .6, "mid": .5,
             "yes_bid": .49, "yes_ask": .51, "y": float(i % 2), "p_clim": .5, "start_time_utc": "2026-10-01T00:00:00Z"} for i in range(30)]
    (d / "NFL_NFL_MONEYLINE_T1.jsonl").write_text("{bad\n" + "".join(json.dumps(r) + "\n" for r in rows))
    (d / "settled/NFL_NFL_MONEYLINE_T1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    c = next(x for x in ce.run(tmp_path, NOW)["cells"] if x["cell"] == "NFL_NFL_MONEYLINE_T1")
    assert c["rows"] == 30 and c["last_row"] == max(r["ts_utc"] for r in rows) and c["settled_games"] == 30
