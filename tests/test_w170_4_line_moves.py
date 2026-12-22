"""W170.4 DESK-MOVE: sealed games never enter, moves use only past snapshots, sides are paired against RIDE."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "12_EXPLORATORY" / "line_moves"))

import line_moves as lmv  # noqa: E402


def _row(ticker, run_ts, bid, ask):
    return {"series_ticker": ticker.split("-")[0], "ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0],
            "run_ts": run_ts, "yes_bid": "%.4f" % bid, "yes_ask": "%.4f" % ask}


def _archive(tmp_path, rows):
    (tmp_path / "prices_2026-11-10.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return str(tmp_path)


def test_mlb_start_is_eastern_from_the_ticker():
    assert lmv.start_of("KXMLBGAME", "KXMLBGAME-26AUG012310SFSD", {}) == datetime(2026, 8, 2, 3, 10, tzinfo=timezone.utc)
    assert lmv.start_of("KXNFLGAME", "KXNFLGAME-26OCT04DETCAR", {}) is None


def test_sealed_and_in_play_snapshots_never_enter(tmp_path):
    old, new, post = "KXNBASPREAD-26NOV10AAABBB-X1", "KXNBASPREAD-26NOV13AAABBB-X1", "KXNBASPREAD-26NOV10CCCDDD-X1"
    starts = {lmv.game_key("KXNBASPREAD", old.rsplit("-", 1)[0]): datetime(2026, 11, 10, 20, tzinfo=timezone.utc),
              lmv.game_key("KXNBASPREAD", new.rsplit("-", 1)[0]): datetime(2026, 11, 13, 20, tzinfo=timezone.utc),
              lmv.game_key("KXNBASPREAD", post.rsplit("-", 1)[0]): datetime(2026, 11, 10, 1, tzinfo=timezone.utc)}
    rows = [_row(t, "2026-11-10T10:00:00Z", 0.40, 0.42) for t in (old, new, post)]
    q = lmv.load_quotes(_archive(tmp_path, rows), "KXNBASPREAD", starts, {old: 1.0, new: 1.0, post: 1.0})
    assert list(q) == [old]   # NOV13 is sealed; the NOV10 01:00Z game had already started


def test_first_qualifying_move_only_and_no_lookahead():
    start = 100_000.0
    quotes = [(start - 3 * 3600 + 1200 * i, 0.40 + 0.03 * i, 0.42 + 0.03 * i) for i in range(4)]
    got = [(k, w, b, ts, round(m, 4)) for k, w, b, ts, _yb, _ya, m in lmv.moves_of(quotes, start)]
    assert len({(k, w, b) for k, w, b, _ts, _m in got}) == len(got)
    assert (2, "15m", "h2_6", quotes[1][0], 0.03) in got
    assert (4, "1h", "h2_6", quotes[3][0], 0.09) in got
    cut = [(k, w, b, ts, round(m, 4)) for k, w, b, ts, _yb, _ya, m in lmv.moves_of(quotes[:2], start)]
    assert cut == [g for g in got if g[3] <= quotes[1][0]]


def test_sides():
    assert lmv.sides(0.60, 0.62, -0.05) == {"ride": "yes", "follow": "no", "fade": "yes", "no_bet": None}
    assert lmv.sides(0.20, 0.22, 0.05) == {"ride": "no", "follow": "yes", "fade": "no", "no_bet": None}


def test_market_types_match_the_seal_names():
    assert lmv.market_type_of("KXNHLSPREAD") == "NHL_PUCK_LINE"
    assert lmv.market_type_of("KXNFLSPREAD") == "NFL_SPREAD"
    assert lmv.market_type_of("KXNBAGAME") == "NBA_MONEYLINE"


def test_fast_bootstrap_matches_the_harness_bootstrap():
    from prediction_market_bot.quant.inference import cluster_bootstrap
    by = {"g%d" % i: [((i * 7) % 11 - 5) / 100.0] * (1 + i % 4) for i in range(40)}
    assert lmv.fast_bootstrap(by, b=500) == pytest.approx(cluster_bootstrap(by, b=500), abs=1e-12)
