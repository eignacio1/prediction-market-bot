"""W137.4 (GG-2014): the two box memory hogs read less, and what they produce does not change."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from run_nba_pregame_shadow_settle import _first_rows, _have_keys  # noqa: E402
from prediction_market_bot.pregame_shadow.scoring import first_row_per_market  # noqa: E402
from prediction_market_bot.decision_trees.evidence import weekly as W  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402


def _rows(n=400, seed=3):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        ts = f"2026-11-{1 + rnd.randrange(5):02d}T{rnd.randrange(3):02d}:00:00"     # many ts ties
        out.append({"ts_utc": ts, "band": rnd.choice(["T1", "T2"]), "market_ticker": f"KXNBASPREAD-26NOV01AAABBB-AAA{rnd.randrange(30)}",
                    "n": i})
    return out


def test_first_rows_equal_first_row_per_market_in_order(tmp_path):
    rows = _rows()
    p = tmp_path / "NBA_X_T1.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows[:200]) + "\n\n" + "\n".join(json.dumps(r) for r in rows[200:]) + "\n")
    assert _first_rows(p, set()) == first_row_per_market(rows)
    have = {(r["market_ticker"], r["band"]) for r in rows[:50]}
    assert _first_rows(p, have) == [r for r in first_row_per_market(rows) if (r["market_ticker"], r["band"]) not in have]


def test_have_keys_streams_the_settled_file(tmp_path):
    p = tmp_path / "s.jsonl"
    assert _have_keys(p) == set()
    p.write_text(json.dumps({"market_ticker": "A", "band": "T1"}) + "\n\n" + json.dumps({"market_ticker": "B", "band": "T2"}) + "\n")
    assert _have_keys(p) == {("A", "T1"), ("B", "T2")}


def _shadow_row(i, with_candidates=True):
    mid = 0.3 + (i % 40) / 100
    r = {"run_id": f"r{i}", "ts_utc": f"2026-11-{1 + i % 20:02d}T00:00:{i % 60:02d}", "sport": "NBA", "market_type": "NBA_SPREAD",
         "band": "T2", "market_ticker": f"KXNBASPREAD-26NOV{1 + i % 20:02d}AAABBB-AAA{i % 7}", "event_ticker": f"KXNBASPREAD-26NOV{1 + i % 20:02d}AAABBB",
         "start_time_utc": f"2026-11-{1 + i % 20:02d}T23:00:00Z", "mid": mid, "yes_bid": mid - 0.02, "yes_ask": mid + 0.02, "p_yes": 0.5,
         "y": float(i % 2), "features": {"a": [1.0] * 50}, "reasons": ["x"] * 9, "router": {"arm": "RIDE", "leaf": "z", "more": [1, 2]}}
    if with_candidates:
        r["router_candidates"] = {"c1": {"arm": "FADE", "map_arm": "FADE", "why": "q" * 20}, "c2": {"arm": None}}
    return r


def test_slim_rows_give_the_same_series():
    full = [_shadow_row(i, with_candidates=i % 3 != 0) for i in range(300)]
    full_rows = rr.dedupe([dict(r) for r in full])
    rr.add_moves(full_rows)
    slim_rows = rr.dedupe([W._slim(r) for r in full])
    rr.add_moves(slim_rows)
    a, b = W.series_of(full_rows), W.series_of(slim_rows)
    assert a.keys() == b.keys() and len(a) > 1
    for k in a:
        assert a[k] == b[k]
    assert all("features" not in r and "reasons" not in r for r in slim_rows)


def test_slim_keeps_absence():
    r = {"market_ticker": "T", "y": 1.0}
    assert W._slim(r) == {"market_ticker": "T", "y": 1.0}
