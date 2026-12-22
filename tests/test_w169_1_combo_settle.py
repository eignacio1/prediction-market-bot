"""W169.1: combo settlement by leg, on fixtures. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "pot_of_gold"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import combo_box_settle as B  # noqa: E402
import combo_public_settle as CP  # noqa: E402

COMBO = "KXMVECROSSCATEGORY-S1-A"


def test_combo_result_from_legs():
    legs = [("a", "yes"), ("b", "no")]
    assert B.combo_result(legs, {"a": "yes", "b": "no"}) == 1
    assert B.combo_result(legs, {"a": "no"}) == 0                      # one lost leg settles it, the other may still be open
    assert B.combo_result(legs, {"a": "yes", "b": ""}) is None
    assert B.combo_result(legs, {"a": "yes", "b": "scalar"}) is None   # void leg: not scored


def test_ts_takes_trimmed_fractions():
    assert CP.ts("2026-11-07T14:59:57.43587+00:00").microsecond == 435870
    assert CP.ts("2026-11-07T14:59:57Z").hour == 14


def quote(rfq_id, ticker):
    return {"event": "quote", "rfq_id": rfq_id, "market_ticker": ticker, "buy_yes_price": 0.45, "engine_p": 0.3, "n_legs": 2,
            "yes_bid": 0.45, "no_bid": 0.55, "day": "2026-11-25"}


def test_rfq_settles_from_our_ledger_when_the_demo_market_is_gone(tmp_path, capsys):
    ledger = tmp_path / "rfq.jsonl"
    ledger.write_text(json.dumps(quote("r1", COMBO)) + "\n" + json.dumps({"event": "no_quote", "rfq_id": "r2"}) + "\n")
    shadow = tmp_path / "COMBO_SHADOW"
    shadow.mkdir()
    row = {"market_ticker": COMBO, "n_legs": 2, "legs": [{"ticker": "L1", "side": "yes"}, {"ticker": "L2", "side": "yes"}]}
    (shadow / "x.jsonl").write_text(json.dumps(row) + "\n")
    cache = tmp_path / "settled.jsonl"
    fetch = lambda path, **q: {"markets": [{"ticker": t, "result": "yes"} for t in q["tickers"].split(",")]}  # noqa: E731
    B.rfq(ledger, cache, fetch=fetch, demo=lambda path, **q: {"markets": []}, ledgers=((shadow, "*.jsonl"),))
    assert "answered=1 settled=1 not_settled=0" in capsys.readouterr().out
    assert json.loads(cache.read_text())["y"] == 1


def test_leg_prices_takes_latest_row_at_or_before_the_trade(tmp_path, monkeypatch):
    d = tmp_path / "exp_output" / "PREGAME_SHADOW"
    d.mkdir(parents=True)
    rows = [{"ts_utc": f"2026-11-10T{h}:00:00+00:00", "market_ticker": "L1", "p_yes": p} for h, p in (("10", 0.2), ("12", 0.3), ("20", 0.9))]
    (d / "a.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(B, "ROOT", tmp_path)
    got = B.leg_prices({"L1": CP.ts("2026-11-10T15:00:00Z")})["L1"]
    assert max(got)[1] == 0.3
