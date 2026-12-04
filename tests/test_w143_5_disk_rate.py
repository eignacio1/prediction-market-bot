"""W143.5 / GG-2049: the thin_capture store is compressed when closed, every reader still sees byte-identical rows, the capture's
store cap still counts the compressed bytes, and the three registry lines that said `paused` while running say `live`."""
import gzip
import importlib.util
import json
import os
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from prediction_market_bot import disk_retention as dr  # noqa: E402


def _store(tmp_path):
    st = tmp_path / "exp_output" / "KALSHI_HISTORY" / "thin_capture"
    st.mkdir(parents=True)
    return st


def _row(i):
    return {"ticker": "KXT-%d" % i, "retrieved_utc": "2026-11-0%dT00:00:00Z" % (i % 9 + 1), "book": {"yes": [[50, 10]], "no": [[48, 5]]}}


def test_closed_days_compress_today_stays_plain_and_rows_are_identical(tmp_path):
    st = _store(tmp_path)
    old = st / "books_2026-11-01.jsonl"
    old.write_text("".join(json.dumps(_row(i)) + "\n" for i in range(200)))
    cnd = st / "candles_2026-11-01.jsonl"
    cnd.write_text("".join(json.dumps(_row(i)) + "\n" for i in range(50)))
    today = st / "books_2026-12-04.jsonl"
    today.write_text(json.dumps(_row(1)) + "\n")
    before = old.read_bytes()
    for p in (old, cnd):
        os.utime(p, (1_762_000_000, 1_762_000_000))   # 2025-11, old
    now = datetime.now(timezone.utc)
    os.utime(today, (now.timestamp(), now.timestamp()))
    res = dr.apply(tmp_path, now)
    names = {r[0].split("/")[-1]: r for r in res}
    assert names["books_2026-11-01.jsonl"][1] and names["candles_2026-11-01.jsonl"][1]
    assert not old.exists() and (st / "books_2026-11-01.jsonl.gz").exists() and today.exists()
    with gzip.open(st / "books_2026-11-01.jsonl.gz", "rb") as fh:
        assert fh.read() == before           # byte-identical after decompression
    assert "books_2026-12-04.jsonl" not in names


def test_depth_stats_reads_gz_days(tmp_path, monkeypatch):
    st = _store(tmp_path)
    spec = importlib.util.spec_from_file_location("depth_stats", REPO / "12_EXPLORATORY" / "thin_markets" / "depth_stats.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = [_row(i) for i in range(3)]
    with gzip.open(st / "books_2026-11-01.jsonl.gz", "wt") as fh:
        fh.write("".join(json.dumps(r) + "\n" for r in rows))
    (st / "books_2026-11-02.jsonl").write_text(json.dumps(_row(4)) + "\n")
    seen = [r["ticker"] for f in mod.glob_files(os.path.join(str(st), "books_*.jsonl")) for r in map(json.loads, mod.open_jsonl(f))]
    assert seen == ["KXT-0", "KXT-1", "KXT-2", "KXT-4"]


def test_capture_store_cap_counts_compressed_days(tmp_path):
    st = _store(tmp_path)
    (st / "books_2026-11-01.jsonl.gz").write_bytes(b"x" * 1000)
    (st / "books_2026-12-04.jsonl").write_bytes(b"y" * 500)
    spec = importlib.util.spec_from_file_location("thin_capture", REPO / "scripts" / "thin_market_depth_capture.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(REPO / "scripts"))
    spec.loader.exec_module(mod)
    now = datetime(2026, 12, 4, 12, tzinfo=timezone.utc).timestamp()
    w = mod.Writer(st, now, "sha")
    assert w.bytes_total == 1500 and w.bytes_today == 500


def test_registry_lines_that_ran_say_live():
    reg = tomllib.loads((REPO / "02_ARCHITECTURE_DESIGN" / "RUNTIME_REGISTRY.toml").read_text())
    by = {c["key"].split("|")[-1]: c for c in reg["component"]}
    for script in ("scripts/run_props_arm_orders.py", "scripts/nhl_inplay_shadow.py", "scripts/run_disk_retention.py"):
        assert by[script]["status"] == "live", script


def test_settle_alarms_are_one_line_per_cell_and_reason_with_the_full_list_on_request():
    sys.path.insert(0, str(REPO / "scripts"))
    from run_nba_pregame_shadow_settle import alarm_lines
    al = [{"cell": "C1", "market_ticker": "T%d" % i, "reason": "unparseable_ticker"} for i in range(500)]
    al += [{"cell": "C1", "market_ticker": "X", "reason": "no_final_past_game_end+24h"}, {"cell": "C2", "market_ticker": "Y", "reason": "unparseable_ticker"}]
    short = alarm_lines(al)
    assert len(short) == 3
    row = next(r for r in (json.loads(x.split(": ", 1)[1]) for x in short) if r["cell"] == "C1" and r["reason"] == "unparseable_ticker")
    assert row["n"] == 500 and row["examples"] == ["T0", "T1", "T2"]
    assert len(alarm_lines(al, full=True)) == 502
    assert alarm_lines([]) == []
