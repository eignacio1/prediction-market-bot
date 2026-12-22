"""W170.7: R1 / R2 from box readbacks. Guards: rows (not config) make a component running; no readback is UNKNOWN; a skip row is not an order;
the 48 h count; an install key is read off the crontab; R1 is never pooled; the printed lines carry no outcome and parse back."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))

import running_inventory as ri  # noqa: E402
import running_inventory_read as rr  # noqa: E402

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)


def _iso(hours_ago: float) -> str:
    return (NOW - timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _write(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    newest = NOW.timestamp()
    os.utime(path, (newest, newest))


def _box(tmp_path: Path) -> Path:
    """A minimal box checkout: an empty inventory and one B1H ledger root so it reads as the box."""
    (tmp_path / ri.INVENTORY_REL).parent.mkdir(parents=True)
    (tmp_path / ri.INVENTORY_REL).write_text(json.dumps({"items": []}))
    (tmp_path / "data/shadow/nhl").mkdir(parents=True)
    return tmp_path


def _items(res: dict) -> dict:
    return {i["id"]: i for i in res["items"]}


def test_an_order_row_counts_and_a_skip_row_does_not(tmp_path):
    repo = _box(tmp_path)
    ev = rr.order_event_names()["stream:props_arm_orders"]
    _write(repo / "logs/props_arm_orders/orders.jsonl",
           [{"ts_utc": _iso(100), "event": ev}, {"ts_utc": _iso(30), "event": ev}, {"ts_utc": _iso(2), "event": ev},
            {"ts_utc": _iso(1), "event": "arm_skip", "price": 0.5}])
    _write(repo / "logs/engine_arm_orders/orders.jsonl", [{"ts": _iso(1), "event": "arm_skip"}])
    got = _items(rr.read(repo, NOW, ""))
    props, engine = got["stream:props_arm_orders"], got["stream:engine_arm_orders"]
    assert props["state"] == "running" and props["rows48h"] == 2 and props["last_row"] == "2026-12-22T10:00Z"
    assert engine["state"] == "not_writing" and engine["rows48h"] == 0 and engine["gate"] == "defect"


def test_a_board_producer_runs_only_on_its_own_ok_produce_rows(tmp_path, monkeypatch):
    import distance_to_optimum as dto
    monkeypatch.setattr(dto, "sport_last_starts", lambda repo, now: {s: now for s in ("MLB", "NFL", "NBA", "NHL")})
    repo = _box(tmp_path)
    _write(repo / "exp_output/BOARD_ENGINES/RUNS.jsonl",
           [{"sport": "nba", "step": "produce", "status": "ok", "run_at": _iso(3)},
            {"sport": "nfl", "step": "quotes", "status": "ok", "run_at": _iso(3)},
            {"sport": "nhl", "step": "produce", "status": "failed: x", "run_at": _iso(3)}])
    got = _items(rr.read(repo, NOW, ""))
    assert got["producer:board_nba"]["state"] == "running" and got["producer:board_nba"]["rows48h"] == 1
    assert got["producer:board_nfl"]["state"] == "not_writing"
    assert got["producer:board_nhl"]["state"] == "not_writing"


def test_an_unreadable_schedule_is_unknown_even_with_rows(tmp_path, monkeypatch):
    import distance_to_optimum as dto
    monkeypatch.setattr(dto, "sport_last_starts", lambda repo, now: {s: "unreadable" for s in ("MLB", "NFL", "NBA", "NHL")})
    repo = _box(tmp_path)
    _write(repo / "exp_output/BOARD_ENGINES/RUNS.jsonl", [{"sport": "nba", "step": "produce", "status": "ok", "run_at": _iso(3)}])
    assert _items(rr.read(repo, NOW, ""))["producer:board_nba"]["state"] == "unverifiable"


def test_no_readback_is_unknown_and_never_running(tmp_path):
    repo = _box(tmp_path)
    got = _items(rr.read(repo, NOW, ""))        # no order log directory at all
    line = rr.render_line(got["stream:props_arm_orders"])
    assert got["stream:props_arm_orders"]["state"] != "running" and "|UNKNOWN|" in line
    assert "1 UNKNOWN" in rr.r1_by_kind([got["stream:props_arm_orders"]])[0]


def test_install_key_is_read_off_the_crontab(tmp_path):
    begin, markers, _ = rr.install_keys(REPO)["props_arm_orders_install"]
    cron = f"{begin}\n5 * * * * cd /x && python {markers[0]} >> logs/p.log 2>&1\n{begin.replace('BEGIN', 'END')}\n"

    def state(crontab):
        it = [i for i in rr.install_items(REPO, crontab) if i["id"] == "key:props_arm_orders_install"][0]
        return ri.evaluate({"items": [it]}, tmp_path, NOW)["items"][0]

    (tmp_path / "data/shadow/nhl").mkdir(parents=True)
    assert state("")["state"] == "off" and state("")["gate"] == "approval"
    assert state("# " + cron.splitlines()[1])["state"] == "off"          # a commented line is not installed
    assert state(cron)["state"] == "not_writing"                          # installed, its log never written
    _write(tmp_path / "logs/p.log", [{}])
    os.utime(tmp_path / "logs/p.log", ((NOW - timedelta(minutes=10)).timestamp(),) * 2)
    assert state(cron)["state"] == "running"
    assert state(None)["state"] == "unverifiable"                         # crontab unreadable: UNKNOWN


def test_a_marker_does_not_match_a_longer_module_name():
    cron = "1 * * * * python -m prediction_market_bot.nba_engine.live_v3 >> a.log\n"
    assert rr.cron_lines(cron, None, ["prediction_market_bot.nba_engine.live"]) == []
    assert rr.cron_lines(cron, None, ["prediction_market_bot.nba_engine.live_v3"])


def test_r1_is_per_kind_and_lines_round_trip_with_pipes_in_the_id():
    base = dict(phase="incident", last_row=None, rows48h=None, gate=None, age_days=None)
    items = [dict(base, id="install:cron|7 */6 * * *|x.py --bands T1", kind="box_install", state="off", gate="switch", age_days=80),
             dict(base, id="b", kind="order_path", state="running", last_row="2026-12-22T10:00Z", rows48h=4)]
    lines = rr.r1_by_kind(items)
    by_kind = {ln.split()[2]: ln for ln in lines}
    assert len(lines) == 2 and "1 / 1" in by_kind["order_path"] and "0 / 1" in by_kind["box_install"]
    back = rr.parse_lines("\n".join(rr.render_line(i) for i in items))
    assert [b["id"] for b in back] == [i["id"] for i in items]
    assert back[0]["age_days"] == 80 and back[0]["gate"] == "switch" and back[1]["rows48h"] == 4


def test_distance_table_takes_the_newest_box_readback(tmp_path):
    import distance_to_optimum as dto
    (tmp_path / ri.INVENTORY_REL).parent.mkdir(parents=True)
    (tmp_path / ri.INVENTORY_REL).write_text(json.dumps({"items": []}))
    res_dir = tmp_path / ri.RESULTS_REL
    res_dir.mkdir(parents=True)
    (res_dir / "20261201T000000Z_running_inventory_read.md").write_text("C|old|order_path|incident|running|-|-|-|-\n")
    (res_dir / "20261222T000000Z_running_inventory_read.md").write_text("C|new|order_path|incident|off|-|-|approval|7\n")
    ms = {m["id"]: m for m in dto.running(tmp_path, NOW)}
    assert ms["R1"]["value"] == "incident order_path 0 / 1"
    assert ms["R2"]["value"].startswith("1 ") and "gate approval" in ms["R2"]["lines"][1] and "7 d" in ms["R2"]["lines"][1]


def test_box_key_is_capped_and_read_only():
    import box_tasks
    cmd = box_tasks.TASKS["running_inventory_read"]
    assert "MemoryMax=200M" in cmd and cmd.endswith("scripts/running_inventory_read.py")
