"""W175.3: the fit table. Sampler parsing, the 7-day window, the 200 MB rule, and every gated inventory item having an answer."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import job_memory_fit as jm  # noqa: E402

SAMPLE = """# x
  12-14 07: 90 MB at 07:01  old.py 500 MB  <floor
  12-20 07: 362 MB at 07:12  run_pregame_shadow.py 170 MB  + thin_market_depth_capture.py 100 MB
  12-21 07: 400 MB at 07:30  multipathd 27 MB
  12-23 10: 64 MB at 10:02  run_evidence_weekly.py 626 MB  + multipathd 27 MB  <floor
"""


def samples(tmp_path):
    p = tmp_path / "a_mem_sample_read.md"
    p.write_text(SAMPLE)
    return jm.parse([p])


def test_parse_and_seven_day_window(tmp_path):
    s = samples(tmp_path)
    assert s[("12-20", 7)] == (362, [("run_pregame_shadow.py", 170.0), ("thin_market_depth_capture.py", 100.0)])
    w = jm.window(s)
    assert ("12-14", 7) not in w and jm.lows(w)[7][0] == 362


def test_fit_keeps_200_spare(tmp_path):
    low = jm.lows(jm.window(samples(tmp_path)))
    assert jm.fit(low, (7,), 162)[0] == "fits"
    assert jm.fit(low, (7,), 163)[0] == "does not fit"
    assert jm.fit(low, (7, 10), 100)[0] == "fits some hours"
    assert jm.fit(low, (3,), 1)[0] == "no record"
    assert jm.cell(low, "new", None, (7,)) == "size needed: room 162 MB at 07Z"
    assert jm.cell(low, "inside", None, (7, 10)) == "does not fit 10Z; 07Z only if it adds <= 162-162 MB"


def test_replay_credits_only_the_changed_jobs(tmp_path):
    r = jm.replay(samples(tmp_path))
    assert r[("12-20", 7)][0] == 362 + 31
    assert r[("12-23", 10)][0] == 64 + 476
    assert r[("12-21", 7)][0] == 400


def test_every_off_piece_gated_on_memory_or_switch_has_an_answer():
    items = json.loads((ROOT / "02_ARCHITECTURE_DESIGN" / "RUNNING_INVENTORY.json").read_text())["items"]
    gated = {i["id"] for i in items
             if str(i.get("gate", "")).startswith(("memory", "switch")) or i["id"].startswith(("switch:", "install:"))
             and i.get("gate") in ("memory", "switch")}
    assert gated, "the inventory's gate names changed"
    from prediction_market_bot.decision_trees.logging_switches import DEAD_KEYS   # W174.6 removed these: no reader, so no size
    missing = gated - {row[0] for row in jm.ITEMS} - {f"switch:{k}" for k in DEAD_KEYS}
    assert not missing, sorted(missing)


def test_ad_hoc_question(tmp_path, capsys):
    samples(tmp_path)
    assert jm.main(["--results", str(tmp_path), "--peak", "100", "--hours", "7,10"]) == 0
    assert capsys.readouterr().out.strip() == "fits some hours: 07Z"
