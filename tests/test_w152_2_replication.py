"""W152.2: pure pieces of the earned-leaf replication (12_EXPLORATORY/earned_leaf/replication/replicate.py). No network, no ledgers."""
import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("replicate_w152_2", REPO / "12_EXPLORATORY" / "earned_leaf" / "replication" / "replicate.py")
rep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rep)

from prediction_market_bot.quant import retro_route as rr  # noqa: E402


def test_quote_at_forward_fills_and_is_none_before_first():
    c = [[100, "0.10", "0.14"], [200, "0.12", "0.16"], [900, "0.20", "0.25"]]
    assert rep.quote_at(c, 99) is None
    assert rep.quote_at(c, 100) == (0.10, 0.14)
    assert rep.quote_at(c, 650) == (0.12, 0.16)       # sparse candles: the last one carries forward
    assert rep.quote_at(c, 10_000) == (0.20, 0.25)


def test_two_sided_rejects_one_sided_crossed_and_empty():
    assert rep.two_sided((0.10, 0.14))
    assert not rep.two_sided((0.0, 0.14)) and not rep.two_sided((0.10, 1.0))
    assert not rep.two_sided((0.15, 0.14)) and not rep.two_sided((None, 0.14)) and not rep.two_sided(None)


def _write(tmp, rows):
    p = tmp / "candles_KXNFLSPREAD.jsonl"
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_rule_row_is_the_v1_leaf_and_no_side_nets_ride(tmp_path, monkeypatch):
    """One NO-favoured ladder wing whose YES mid falls 8c -> 6c between T2 and T3 and settles NO: leaf (NFL, NFL_SPREAD, T3, 4, down)."""
    s = 1_800_000_000
    mk = {"ticker": "KXNFLSPREAD-25OCT05AAABBB-AAA7", "event": "KXNFLSPREAD-25OCT05AAABBB", "start": s, "result": "no", "strike": 7.5,
          "c": [[s - 470 * 60, "0.07", "0.09"], [s - 56 * 60, "0.05", "0.07"]]}
    _write(tmp_path, [mk])
    monkeypatch.setattr(rep, "DATA", str(tmp_path))
    drops = {"markets": 0, "no_t3_quote": 0, "no_t2_quote": 0}
    from collections import defaultdict
    drops = defaultdict(int)
    rows = rr.dedupe(rep.build_rows("KXNFLSPREAD", "NFL", "NFL_SPREAD", 55, 465, drops))
    rr.add_moves(rows)
    r = [x for x in rows if x["band"] == "T3"][0]
    assert rr.leaf_key(r) == ("NFL", "NFL_SPREAD", "T3", 4, "down")
    # RIDE the NO favourite at 1 - yes_bid = 0.95, settles NO: gross +0.05 minus the exact taker fee
    from prediction_market_bot.quant.money import fee
    assert abs(rr.side_net(r, rr.fav_side(r)) - (0.05 - fee("KXNFLSPREAD", 0.95, 1))) < 1e-9
    res = rep.stats([r])
    assert res["games"] == 1 and res["rows"] == 1 and res["win_rate"] == 1.0 and res["mean"] < 0.05 and "lo90" not in res  # < 5 games: no interval


def test_missing_t2_quote_gives_no_move():
    from collections import defaultdict
    import tempfile, os
    s = 1_800_000_000
    with tempfile.TemporaryDirectory() as d:
        Path(d, "candles_KXNFLSPREAD.jsonl").write_text(json.dumps({"ticker": "KXNFLSPREAD-25OCT05AAABBB-AAA7", "event": "KXNFLSPREAD-25OCT05AAABBB",
                                                                  "start": s, "result": "no", "strike": 7.5, "c": [[s - 56 * 60, "0.05", "0.07"]]}) + "\n")
        old = rep.DATA
        rep.DATA = d
        try:
            drops = defaultdict(int)
            rows = rr.dedupe(rep.build_rows("KXNFLSPREAD", "NFL", "NFL_SPREAD", 55, 465, drops))
            rr.add_moves(rows)
        finally:
            rep.DATA = old
    assert drops["no_t2_quote"] == 1
    assert [r["move"] for r in rows if r["band"] == "T3"] == [None]
