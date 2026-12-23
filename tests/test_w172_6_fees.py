"""W172.6: exact fee table from Kalshi's series endpoint, one fee in src/, frozen scorers unchanged."""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

from prediction_market_bot.c5_execution.placement import join as pj
from prediction_market_bot.quant import coherence, money, retro_route as rr

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "prediction_market_bot"
for _d in ("scripts", "12_EXPLORATORY/desk_confirm", "12_EXPLORATORY/exec_backfill"):
    sys.path.insert(0, str(ROOT / _d))


# ---- the table -------------------------------------------------------------------------------------------------------
def test_game_line_maker_fees_and_mlb_full():
    for s in ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNHLGAME", "KXMLBGAME"):
        assert (money.fee_multiplier(s), money.fee_multiplier(s, "maker")) == (1.0, 1.0), s
    for s in ("KXNBATEAMTOTAL", "KXNHLSPREAD", "KXNHLTOTAL", "KXMLBSPREAD", "KXMLBTOTAL", "KXNBAPTS"):
        assert (money.fee_multiplier(s), money.fee_multiplier(s, "maker")) == (1.0, 0.0), s


def test_a_past_trade_gets_the_fee_of_its_day():
    assert [money.fee_multiplier("KXMLBTOTAL", at=d) for d in ("2026-08-01T00:00:00Z", "2026-10-01T00:00:00Z", "2026-12-15T00:00:00Z")] \
        == [1.0, 0.5, 1.0]


def test_combo_ticker_and_shard_priced_as_their_series():  # GG-2167
    full = "KXMVECROSSCATEGORY-S1-ABCDEF-123"
    assert money.fee_rate(full, 0.5, "maker") == money.fee_rate("KXMVE", 0.5, "maker") > 0
    assert money.fee_rate("KXMVENBASINGLEGAME-X-1", 0.5, "maker") == 0.0


def test_unlisted_series_is_charged_and_counted(capsys):
    money.UNLISTED.clear()
    assert money.fee("KXNOTASERIES", 0.5, 100, "maker") > 0 and money.fee("KXNOTASERIES", 0.5, 100, "taker") == 1.75
    assert money.UNLISTED["KXNOTASERIES"] == 2
    assert capsys.readouterr().err.count("UNLISTED fee series KXNOTASERIES") == 1


# ---- one fee in the code ---------------------------------------------------------------------------------------------
SITES = [("run_t2_mlb_sameday.py", "KXMLBHIT"), ("run_mlb_pregame.py", "KXMLBHIT"), ("run_mlb_paper_trade.py", "KXMLBHIT"),
         ("run_paper_trade.py", "KXNBAPTS"), ("run_pregame.py", "KXNBAPTS"), ("run_t4_live.py", "KXNBAPTS"),
         ("run_t4_mlb_live.py", "KXMLBHIT"), ("c5_execution/paper_trader.py", "KXNBAPTS"), ("c5_execution/paper_trader.py", "KXMLBHIT")]


@pytest.mark.parametrize("path,series", SITES)
def test_site_uses_money_and_the_number_is_unchanged(path, series):
    assert "money.taker_rate(" in (SRC / path).read_text()
    for p in (0.02, 0.37, 0.5, 0.81, 0.99):
        assert money.taker_rate(series + "-26DEC23ABC-X10", p) == 0.07 * p * (1.0 - p)


def test_coherence_and_shadow_fees_unchanged():
    legs = [("KXNBATOTAL-26DEC23AB-200", "buy", 0.4), ("KXNBATOTAL-26DEC23AB-210", "sell", 0.3)]
    assert sum(money.taker_rate(t, p) for t, _, p in legs) == sum(coherence.fee(p) for _, _, p in legs)
    assert coherence.fee(0.4) == 0.07 * 0.4 * 0.6
    assert money.taker_rate(None, 0.4) == 0.07 * 0.4 * 0.6


def _inline_fee_lines(tree: ast.AST) -> list:
    """Lines of products holding a fee coefficient and a (1 - price) factor: the fee formula written out by hand."""
    out = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult)):
            continue
        parts, stack = [], [node]
        while stack:
            x = stack.pop()
            if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Mult):
                stack += [x.left, x.right]
            else:
                parts.append(x)
        coef = any((isinstance(x, ast.Constant) and x.value in (0.07, 0.035, 0.0175))
                   or (isinstance(x, ast.Name) and x.id in ("K007", "KALSHI_FEE_RATE", "FEE_K")) for x in parts)
        comp = any(isinstance(x, ast.BinOp) and isinstance(x.op, ast.Sub) and isinstance(x.left, ast.Constant) and x.left.value == 1
                   for x in parts)
        if coef and comp:
            out.append(node.lineno)
    return out


def test_the_detector_sees_a_hand_written_fee():
    assert _inline_fee_lines(ast.parse("f = 0.07 * mid * (1.0 - mid)\n")) and _inline_fee_lines(ast.parse("f = K007 * q * (1 - q)\n"))


def test_no_inline_fee_formula_in_src():
    hits = [f"{p.relative_to(SRC)}:{n}" for p in SRC.rglob("*.py") if p.relative_to(SRC).as_posix() != "quant/money.py"
            for n in _inline_fee_lines(ast.parse(p.read_text()))]
    assert not hits, f"write fees through quant.money, not by hand: {hits}"


# ---- frozen scorers: same numbers as before W172.6 (literals = the old table: MLB pre-start 0.5) ---------------------
def _row(series, **kw):
    r = {"market_ticker": series + "-26DEC23ABCDEF-X", "event_ticker": series + "-26DEC23ABCDEF", "yes_bid": 0.38, "yes_ask": 0.40, "y": 1.0}
    r.update(kw)
    return r


@pytest.mark.parametrize("series,fee", [("KXNFLSPREAD", 0.0168), ("KXNBASPREAD", 0.0168), ("KXNHLSPREAD", 0.0168), ("KXMLBTOTAL", 0.0084)])
def test_retro_route_and_pooled_1_unchanged(series, fee):  # leaf_map_forward, leaf_map_v2_forward and pooled_1_look score through side_net
    import pooled_1_look as pl
    assert rr.side_net(_row(series), "YES") == pytest.approx(1 - 0.40 - fee, abs=1e-12)
    assert pl.position_net(_row(series, p_yes=0.9), True) == (True, rr.side_net(_row(series), "YES"))


@pytest.mark.parametrize("series,cost", [("KXNFLTEAMTOTAL", 0.4168), ("KXNBATEAMTOTAL", 0.4168), ("KXMLBTEAMTOTAL", 0.4084), ("KXMLBSPREAD", 0.4084)])
def test_h_desk_scorer_unchanged(series, cost):
    import scorer
    assert scorer._cost(series + "-26DEC23ABCDEF-X", "yes", 0.38, 0.40) == pytest.approx(cost, abs=1e-12)


def test_h_exec_4_export_fee_unchanged():
    own = {"is_taker": True, "fee_cost_dollars": "0.0123", "created_time": "2026-12-20T00:00:00Z"}
    assert pj.fee_of_fill(own, "KXMLBTOTAL", 0.4, 10) == 0.0123
    bare = {"is_taker": True, "created_time": "2026-12-20T00:00:00Z"}
    with pj.fee_version("w92"):
        assert pj.fee_of_fill(bare, "KXMLBTOTAL", 0.4, 10) == 0.084
        assert pj.fee_of_fill(dict(bare, is_taker=False), "KXNBASPREAD", 0.4, 10) == 0.0
    assert pj.fee_of_fill(bare, "KXMLBTOTAL", 0.4, 10) == 0.168  # outside the pin: the fee charged that day
    assert pj.fee_of_fill(dict(bare, is_taker=False), "KXNBASPREAD", 0.4, 10) == 0.042
    for s in ("scripts/exec_fills_export.py", "scripts/look_3_cut.py"):
        assert 'fee_version("w92")' in (ROOT / s).read_text(), s
