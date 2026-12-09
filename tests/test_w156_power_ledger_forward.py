"""W156 power ledger, forward section + counts reader. Synthetic rows only; no ledger, no forward outcome."""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PL_DIR = ROOT / "12_EXPLORATORY" / "edge_location" / "power_ledger"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(PL_DIR))
import forward_counts_read as fc  # noqa: E402
import power_ledger as pl  # noqa: E402
import pooled_1_look as p1  # noqa: E402

NOW = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


def row(game, start, sport="NBA", mt="NBA_SPREAD", y=1.0, **kw):
    r = {"sport": sport, "market_type": mt, "event_ticker": "KX-%s" % game, "start_time_utc": start, "y": y, "yes_bid": 0.4, "yes_ask": 0.5, "p_yes": 0.9}
    r.update(kw)
    return r


def ledger(tmp_path, rows, name="a"):
    d = tmp_path / name / "settled"
    d.mkdir(parents=True)
    with open(str(d / "x.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return str(tmp_path / name)


def run_counts(d, capsys):
    assert fc.main(["--shadow", d, "--now", "2026-12-09T12:00:00Z"]) == 0
    out = json.loads(capsys.readouterr().out)
    out.pop("peak_rss_mb")
    return out


# ---------------------------------------------------------------------------------------------------------- the counts reader
def test_counts_reader_is_blind_to_outcome_values(tmp_path, capsys):
    rows = lambda ys: [row("G%d" % i, "2026-12-0%dT20:00:00Z" % (1 + i % 8), y=ys[i % len(ys)]) for i in range(8)]
    a = run_counts(ledger(tmp_path, rows([1.0, 0.0]), "a"), capsys)
    b = run_counts(ledger(tmp_path, rows([0.0, 0.5, 1.0]), "b"), capsys)
    assert a == b, "counts must not depend on any y value (rule 3)"
    txt = json.dumps(a)
    assert "mean" not in txt and "net" not in txt and "p_yes" not in txt


def test_counts_games_since_and_trailing_rate(tmp_path, capsys):
    rows = [row("A", "2026-11-01T20:00:00Z"), row("A", "2026-11-01T20:00:00Z"), row("B", "2026-11-13T20:00:00Z"), row("C", "2026-12-01T20:00:00Z"), row("D", "2026-12-06T20:00:00Z"),
            row("E", "2026-12-07T20:00:00Z"), row("F", "2026-12-08T20:00:00Z", y=None), row("G", "2026-12-08T20:00:00Z", sport="MLB")]
    f = run_counts(ledger(tmp_path, rows), capsys)["families"]["NBA|NBA_SPREAD"]
    assert f["games_settled_total"] == 5                       # A counted once, F unsettled, G is MLB
    assert f["games_since"]["2026-11-12T00:25:00Z"] == 4 and f["games_since"]["2026-12-05T00:00:00Z"] == 2 and f["games_since"]["2026-12-14T00:00:00Z"] == 0
    assert f["games_trailing_14d"] == 3 and f["per_week_trailing_14d"] == 1.5


# --------------------------------------------------------------------------------------------------------------- arithmetic
def test_fwd_reach_constant_rate_and_season_end():
    hit, by_end = pl.fwd_reach(date(2026, 12, 9), 0, 14, {"NFL": 7.0}, date(2026, 12, 9))
    assert hit == date(2026, 12, 23)                            # 7 a week: 14 units on day 14
    assert by_end == pytest.approx(7.0 * 32 / 7.0)             # accrues to the NFL regular-season end 2027-01-10 and stops
    assert pl.fwd_reach(date(2026, 12, 9), 0, 10_000, {"NFL": 7.0})[0] is None
    # a start in the future: nothing counts before it
    hit2, _ = pl.fwd_reach(date(2026, 12, 9), 0, 7, {"NHL": 7.0}, date(2026, 12, 14))
    assert hit2 == date(2026, 12, 21)
    # two sports: the one that has ended stops adding
    _, e = pl.fwd_reach(date(2027, 1, 5), 0, 10_000, {"NFL": 7.0, "NBA": 7.0}, date(2027, 1, 5))
    assert e == pytest.approx(5 + 97)     # NFL adds 5 days to 01-10, NBA 97 days (01-06 .. 04-12)


def test_power_at_matches_the_fixed_sample_formula():
    assert pl.power_at(None, 0.3, 0.05, False) is None and pl.power_at(100, None, 0.05, False) is None
    # n = ((1.645 + 0.8416) sd / delta)^2 gives 80%
    n = ((1.6449 + 0.8416) * 0.3 / 0.05) ** 2
    assert pl.power_at(n, 0.3, 0.05, False) == pytest.approx(0.80, abs=0.005)
    assert pl.power_at(n * pl.SEQ_INFLATION, 0.3, 0.05, True) == pytest.approx(0.80, abs=0.005)


# ---------------------------------------------------------------------------------------------------------- the forward section
STEP = json.load(open(str(PL_DIR / "stepback_w150_1.json")))


def test_before_count_is_the_stored_stepback_flags_and_nothing_moves_without_new_counts():
    f = pl.forward_build(date(2026, 12, 9), STEP, None)
    stored = sum(1 for t in STEP["tests"] if t["this_season"] is True) + sum(1 for c in STEP["carried"] if c["this_season"])
    assert f["before"] == {"asof": STEP["asof"], "decides": stored, "total": len(STEP["tests"]) + len(STEP["carried"])}
    assert f["changed_since_stepback"] == []                    # same rule, same rates: the recount reproduces the 12-06 flags
    assert f["after"]["total"] == f["before"]["total"] + len(pl.ADDED) and f["after"]["decides"] >= f["before"]["decides"]
    assert f["counts_source"].startswith("none")


def test_h_pooled_1_row_matches_the_frozen_prereg():
    f = pl.forward_build(date(2026, 12, 9), STEP, None)
    r = next(x for x in f["rows"] if x["id"].startswith("H-POOLED-1"))
    assert [l["n"] for l in r["looks"]] == list(p1.N_LOOKS) and r["judged_n"] == p1.N_LOOKS[-1]
    assert r["n_now"] == 0 and r["decides_this_season"] and r["looks"][0]["date"] >= "2026-12-14"   # nothing counts before F
    assert "IS the pooled family" in r["pool"]
    assert 0.9 < r["power_at_season_end"] <= 1.0


def test_counts_override_the_rate_and_name_their_source():
    counts = {"asof": "2026-12-09T12:00:00Z", "families": {"NHL|NHL_PUCK_LINE": {"games_settled_total": 99, "games_since": {"2026-12-14T00:00:00Z": 0}, "games_trailing_14d": 10, "per_week_trailing_14d": 5.0}}}
    f = pl.forward_build(date(2026, 12, 9), STEP, counts)
    nhl = next(x for x in f["rows"] if x["id"].startswith("EXP-NHLINPLAY"))
    assert nhl["rates"] == {"NHL": 5.0} and "counts" in nhl["rate_src"]
    assert nhl["reach_date"] > "2026-12-20"                      # 40 games at 5 a week, not 51.5
    assert f["counts_source"] == "box forward_counts_read"


def test_cannot_reach_rows_are_flagged_and_name_a_pool():
    f = pl.forward_build(date(2026, 12, 9), STEP, None)
    ids = {c["id"] for c in f["cannot_reach"]}
    assert any(i.startswith("H-DEPTH-NFL-COV-1") for i in ids) and any(i.startswith("LEAF-KEY-FAV-FWD") for i in ids)
    assert all(c["pool"] for c in f["cannot_reach"])
    assert all(not r["decides_this_season"] for r in f["rows"] if r["id"] in ids)


def test_markdown_carries_source_date_and_the_before_after_line():
    f = pl.forward_build(date(2026, 12, 9), STEP, None)
    md = pl.forward_md(f)
    assert "as of 2026-12-09" in md and "Counts only" in md and "TO RUN forward_counts_read" in md
    assert "%d of %d (%s) -> %d of %d (2026-12-09)" % (f["before"]["decides"], f["before"]["total"], f["before"]["asof"], f["after"]["decides"], f["after"]["total"]) in md
    assert "Cannot reach judged n this season" in md and "upper bound" in md
