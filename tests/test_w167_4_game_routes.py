"""W167.4 — every row of the game route table is reproduced from the stored acceptance result; the NFL box source reads the archive's field names."""
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from prediction_market_bot.board_draws import game_routes as G

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "abf7ae69a3a2c04dae791ea78926d378d056a15a881fa2f00ff929716198bf6f"


def _stored(sport):
    return json.loads((ROOT / G.SOURCE.format(sport=sport)).read_text())["tables"]


def test_table_covers_every_sport_and_family():
    assert set(G.ROUTES) == {(s, f) for s in G.SPORTS for f in G.FAMILIES}


@pytest.mark.parametrize("sport,family", sorted(G.ROUTES))
def test_row_reproduces_from_stored_result(sport, family):
    r = G.ROUTES[(sport, family)]
    t = _stored(sport)[f"{sport}/{G.RESULT_FAMILY[family]}"]
    assert r["evidence"]["games"] == t["games"] and r["evidence"]["rows"] == t["legs"]
    for key, col in (("engine", "anchored"), ("generic", "anchored_standin"), ("mid", "mid")):
        assert r["evidence"]["logloss"][key] == pytest.approx(t[f"logloss_{col}"], abs=5e-5)
    diffs = [t[f"logloss_diff_{k}"] for k in ("anchored_minus_anchored_standin", "anchored_minus_mid", "anchored_standin_minus_mid")]
    for key, d in zip(("e_minus_g", "e_minus_m", "g_minus_m"), diffs):
        assert list(r[key]) == pytest.approx(d, abs=5e-5)
    assert (r["route"], r["status"]) == G.classify(*diffs, t["games"])


def test_table_is_frozen():
    assert G.table_digest() == DIGEST


def test_unmeasured_default():
    r = G.route_for("mlb", "total")
    assert (r["route"], r["status"]) == ("generic", "unmeasured")


def test_nfl_box_ladder_reads_archive_fields(tmp_path):
    """The archiver writes yes_bid / yes_ask and no floor_strike; the source must still build a priced rung."""
    from prediction_market_bot.board_draws.box_sources import NflBoxSource

    row = dict(run_ts="2026-12-01T17:00:00+00:00", series_ticker="KXNFLTOTAL", ticker="KXNFLTOTAL-26DEC01KCBUF-45", yes_bid=0.48, yes_ask=0.52)
    (tmp_path / "prices_2026-12-01.jsonl").write_text(json.dumps(row) + "\n")

    class Game:
        event = "26DEC01KCBUF"

    out = NflBoxSource(str(tmp_path)).ladders_at(Game(), datetime(2026, 12, 1, 17, 1, tzinfo=timezone.utc))
    m = out["KXNFLTOTAL"][0]
    assert (m["floor_strike"], m["yes_bid_dollars"], m["yes_ask_dollars"]) == (44.5, 0.48, 0.52)
