"""GG-2175: a row written the way the box writes it (label NBAENG) reaches the props order path with a kept pick and a 6 to 18 hour move."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from prediction_market_bot.decision_trees import props_arm_orders as pao
from prediction_market_bot.decision_trees import props_move, shadow_route
from prediction_market_bot.pregame_shadow.nba_engine_props_forecaster import SPORT
from prediction_market_bot.pregame_shadow.runner import run_once

TK, EV = "KXNBAREB-26DEC25NOPGSW-NOPDQUEEN22-8", "KXNBAREB-26DEC25NOPGSW"
TIP = datetime(2026, 12, 26, 0, 30, tzinfo=timezone.utc)


def _run(tmp_path, now, mid):
    fc = SimpleNamespace(forecast=lambda tk, n: SimpleNamespace(sport=SPORT, p_yes=0.6, model_id="m", model_sha256="a",
                                                                feature_row_sha256="b", reasons=None))
    run_once(forecaster=fc, cells=[("NBA_PLAYER_REBOUNDS", "KXNBAREB")], kickoff_for=lambda e: (TIP, "t"), ledger_dir=tmp_path,
             list_markets=lambda s, **k: (True, [{"ticker": TK, "event_ticker": EV, "yes_bid_dollars": f"{mid - .01:.2f}",
                                     "yes_ask_dollars": f"{mid + .01:.2f}"}]),
             run_id=now.isoformat(), now_utc=now, code_sha="x", props_for=lambda r: {"rest@player": "normal"})
    rows = [json.loads(x) for p in sorted(tmp_path.glob("NBAENG_*.jsonl")) for x in p.read_text().splitlines()]
    return next(r for r in rows if r["run_id"] == now.isoformat())


def test_box_row_carries_an_eligible_pick(tmp_path, monkeypatch):
    monkeypatch.setattr(shadow_route, "_SEEN", {})
    first = _run(tmp_path, TIP - timedelta(hours=7), 0.55)       # T2 row, 6.5 h before the next one
    assert first["router_candidates"]["nba_props"]["leaf_id"].endswith("|na")
    _run(tmp_path, TIP - timedelta(hours=5), 0.70)               # inside 6 h: must not be the reference
    row = _run(tmp_path, TIP - timedelta(minutes=30), 0.62)
    rec = row["router_candidates"]["nba_props"]
    assert row["sport"] == "NBAENG" and rec["leaf_id"].startswith("NBA|NBA_PLAYER_REBOUNDS|T3|") and rec["leaf_id"].endswith("|up")
    kept, _ = pao.kept_entries()
    if rec["leaf_id"] == "NBA|NBA_PLAYER_REBOUNDS|T3|2|up":
        assert pao.eligibility(rec, kept)[0] is None
    else:
        raise AssertionError(rec["leaf_id"])


def test_only_the_props_candidate_reads_the_real_sport(tmp_path, monkeypatch):
    monkeypatch.setattr(shadow_route, "_SEEN", {})
    row = _run(tmp_path, TIP - timedelta(minutes=30), 0.62)
    assert "nba_depth" not in row["router_candidates"] and "nba_props" in row["router_candidates"]
    assert (row["router"].get("leaf_id") or "NBAENG").startswith("NBAENG")


def test_labels_and_missing_ledger(tmp_path):
    assert [props_move.sport_of(x) for x in ("NBAENG", "NBA", "nhl", None)] == ["NBA", "NBA", "NHL", ""]
    assert props_move.prev_mid({"ts_utc": "2026-12-25T00:00:00+00:00", "sport": "NBAENG", "market_type": "X", "market_ticker": "Y"},
                               tmp_path) is None
