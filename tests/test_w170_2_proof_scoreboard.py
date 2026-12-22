"""W170.2 add-on (c): the PROOF scoreboard lists every live doctrine row and counts games without reading outcomes."""
import importlib.util
import json
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("proof_scoreboard", REPO / "scripts" / "proof_scoreboard.py")
ps = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ps)


def test_every_live_doctrine_row_is_listed():
    rows = ps.parse(ps.DOCTRINE.read_text())
    out = ps.render(rows, {}, date(2026, 12, 22))
    ids = {r["id"][:-len(" prereg")] if r["id"].endswith(" prereg") else r["id"] for r in rows if ps.is_live(r["status"])}
    assert {"H-POOLED-1", "H-DESK-LATE-1", "E12"} <= ids   # E12 (NHL, EXP-036) runs to 2028; E02 closed at its second look 12-22
    for i in ids:
        assert out.count("\n| %s |" % i) == 1, i


def test_counter_is_blind_to_outcomes_and_filters_start(tmp_path):
    def run(y):
        d = tmp_path / str(y) / "settled"
        d.mkdir(parents=True)
        rows = [{"sport": "NFL", "market_type": "NFL_SPREAD", "event_ticker": "KX-G%d" % i, "start_time_utc": s, "y": y}
                for i, s in enumerate(["2026-12-13T18:00:00Z", "2026-12-20T18:00:00Z", "2026-12-21T01:00:00Z"])]
        (d / "NFL_x.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        return ps.counts(ps.game_index(d.parent), {})

    a = run(0)
    assert a == run(1)
    assert a["H-POOLED-1"] == "<=2 games"


def test_past_date_is_flagged():
    assert "passed" not in ps.due("post-fix rows (epoch 2026-11-06T01:03:42Z)", date(2026, 12, 22))
    assert "passed" in ps.due("2026-12-15 (est.)", date(2026, 12, 22))
    assert "passed" not in ps.due("2027-01-05", date(2026, 12, 22))


def test_main_runs_the_counting_path(tmp_path, capsys):
    (tmp_path / "settled").mkdir()
    assert ps.main(["--shadow", str(tmp_path), "--today", "2026-12-22"]) == 0
    out = capsys.readouterr().out
    assert "0 games" in out and "Run the box key" not in out
