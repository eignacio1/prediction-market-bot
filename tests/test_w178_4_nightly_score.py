"""W178.4: the nightly score against Kalshi (no scheduled or played game goes unrecorded) and the two cron installers."""
from __future__ import annotations

import gzip
import json
from datetime import date, datetime, timezone

import engine_vs_kalshi_nightly as N
import w178_4_cron_install as CI

from prediction_market_bot.nba_engine import engine_v2 as V2

TIP = datetime(2026, 12, 26, 0, 0, tzinfo=timezone.utc)      # 25 Dec ET
DAY, TODAY = "2026-12-25", date(2026, 12, 26)
GAMES = {DAY: [("DEN", "GSW", TIP), ("NYK", "BOS", TIP), ("LAL", "PHX", TIP)]}
EV = "26DEC25DENGSW"


def _row(tk, ts, bid, ask):
    return json.dumps({"run_ts": ts, "ticker": tk, "yes_bid": str(bid), "yes_ask": str(ask)})


def _archive(tmp_path):
    rows = [_row(f"KXNBAGAME-{EV}-GSW", "2026-12-25T22:48:00Z", 0.60, 0.62),
            _row(f"KXNBAGAME-{EV}-GSW", "2026-12-25T23:08:00Z", 0.10, 0.12),     # after the price time: not read
            _row(f"KXNBASPREAD-{EV}-GSW4", "2026-12-25T22:48:00Z", 0.48, 0.50),
            _row(f"KXNBASPREAD-{EV}-GSW12", "2026-12-25T22:48:00Z", 0.20, 0.22),
            _row(f"KXNBATOTAL-{EV}-231", "2026-12-25T22:48:00Z", 0.00, 0.99),    # one-sided
            _row("KXNBAGAME-26DEC25NYKBOS-BOS", "2026-12-25T18:08:00Z", 0.5, 0.52)]   # too old
    (tmp_path / "prices_2026-12-25.jsonl.gz").write_bytes(gzip.compress(("\n".join(rows) + "\n").encode()))
    return tmp_path


def _params():
    return V2.V2Params(hca=0.0, tbias=0.0, sd_margin=13.0, sd_total=19.0)


def _variants(day, away, home, at):
    if away != "DEN":
        return (_params(), {"plain": (2.0, 228.0), "who": (2.0, 228.0), "ours": (2.0, 228.0)}, {"who_plays": True, "pieces": {}}) \
            if away == "NYK" else (None, None, {"missing": "no saved inputs"})
    return _params(), {"plain": (2.0, 228.0), "who": (5.0, 228.0), "+form": (5.0, 228.0), "ours": (5.0, 228.0)}, \
        {"who_plays": True, "pieces": {"form": [1.0, 0.0, 0.0]}}


def _run(tmp_path, results, today=TODAY):
    return N.run(tmp_path / "out", GAMES, results, _archive(tmp_path), _variants, today)


def _lines(tmp_path, name):
    return [json.loads(x) for x in (tmp_path / "out" / name).read_text().splitlines()]


RESULTS = {(DAY, "DEN", "GSW"): (7, 229), (DAY, "NYK", "BOS"): (-3, 210), (DAY, "LAL", "PHX"): (1, 220)}


def test_every_scheduled_game_is_scored_or_named(tmp_path):
    night = _run(tmp_path, RESULTS)[0]
    assert (night["scheduled"], night["scored"]) == (3, 1)
    assert sorted(night["missing"]) == ["LAL@PHX: no saved inputs", "NYK@BOS: no two-sided Kalshi quote an hour before tip"]
    g = next(x for x in _lines(tmp_path, "games.jsonl") if x["away"] == "DEN")
    assert g["markets"]["winner"]["mid"] == 0.61                  # the row after the price time is ignored
    assert g["markets"]["spread"]["ticker"].endswith("GSW4")      # nearest one half
    assert g["markets"]["spread"]["y"] == 1 and "total" not in g["markets"]
    assert night["no_market"] == ["DEN@GSW total"]
    assert night["line"].startswith("NBA 2026-12-25: 1 of 3 games scored.") and "form at weight 0" in night["line"]
    assert night["brier"]["winner"]["kalshi"] == round(100 * (0.61 - 1) ** 2, 3)


def test_rerun_writes_nothing(tmp_path):
    _run(tmp_path, RESULTS)
    before = (tmp_path / "out" / "games.jsonl").read_text()
    assert _run(tmp_path, RESULTS) == [] and (tmp_path / "out" / "games.jsonl").read_text() == before
    assert len(_lines(tmp_path, "nights.jsonl")) == 1


def test_a_game_with_no_final_is_waited_for_then_named(tmp_path):
    part = {k: v for k, v in RESULTS.items() if k[1] != "LAL"}
    assert _run(tmp_path, part) == [] and len(_lines(tmp_path, "games.jsonl")) == 2
    night = _run(tmp_path, part, today=date(2026, 12, 28))[0]      # third day: stop waiting
    assert "LAL@PHX: no final score" in night["missing"] and night["scheduled"] == 3


def test_a_played_game_outside_the_schedule_is_named(tmp_path):
    night = _run(tmp_path, {**RESULTS, (DAY, "MIL", "ORL"): (4, 200)})[0]
    assert "MIL@ORL: played but not in the schedule file (no tip time)" in night["missing"] and night["scheduled"] == 4


def test_settlement_is_from_the_contract_team():
    assert N.settled("spread", "away", 4, -4, 0) == 1 and N.settled("spread", "away", 4, -3, 0) == 0
    assert N.settled("total", None, 231, 0, 231) == 1 and N.settled("winner", "home", 1, -1, 0) == 0


def test_installers_append_only_their_block_and_remove_it():
    for t in CI.TARGETS.values():
        conf = (CI.ROOT / "deploy" / t["conf"]).read_text()
        lines = CI.wanted_lines(t, conf, CI.aci._rr().load())
        assert len(lines) == (2 if t["conf"] == "cron.nba_late_reprice" else 1)
        tab = ["1 * * * * keep-me\n"]
        live = lambda: {"budget": "GREEN", "head": "x", "as_of": "now", "red": []}
        assert CI.install(t, live_fn=live, read=lambda: tab[0], write=lambda x: tab.__setitem__(0, x), backup=lambda c: "b") == 0
        assert "keep-me" in tab[0] and CI.markers(t)[0] in tab[0]
        assert CI.uninstall(t, read=lambda: tab[0], write=lambda x: tab.__setitem__(0, x), backup=lambda c: "b") == 0
        assert tab[0] == "1 * * * * keep-me\n"
