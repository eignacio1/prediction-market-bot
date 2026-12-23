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
    for i in ids - set(ps.MERGE):
        assert out.count("\n| %s |" % i) + out.count("\n| %s (also " % i) == 1, i


def test_double_listed_hypotheses_collapse_and_keep_every_date_and_n():
    rows = ps.parse(ps.DOCTRINE.read_text())
    raw = {r["id"] for r in rows if ps.is_live(r["status"])}
    live = {r["id"]: r for r in ps.live_rows(rows)}
    for alias, targets in ps.MERGE.items():
        if alias not in raw:
            continue
        assert alias not in live, alias
        for t in targets:
            assert alias in [a["id"] for a in live[t]["also"]], (alias, t)
            merged = ps.row_facts(live[t], {})
            for a in live[t]["also"]:
                for own, joined in zip(ps.row_facts(dict(a, also=[]), {}), merged):
                    assert own == ps.NA or own in joined, (alias, t, own)


def test_each_counter_counts_the_sport_its_hypothesis_row_names():
    live = {r["id"]: r for r in ps.live_rows(ps.parse(ps.DOCTRINE.read_text()))}
    checked = [h for h in ps.COUNTERS if h in live]
    assert len(checked) >= 10
    for h in checked:
        assert tuple(sorted(ps.COUNTERS[h][0])) == ps.row_sports(live[h]["text"]), h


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
