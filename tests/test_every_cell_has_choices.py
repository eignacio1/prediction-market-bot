"""W183.3: every player, parlay and NHL team-total cell has choices with all five arms; the switch is off by default and leaves game lines alone."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from prediction_market_bot.board_draws import challenger as C, legs as L
from prediction_market_bot.decision_trees import one_machine as OM

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import run_pot_of_gold as PG  # noqa: E402
import test_w163_1_pot_of_gold as F  # noqa: E402

PARTS = ("nba_players", "nfl_players", "nba_parlay", "nhl_teamtotal")
FIVE = set(OM.ARMS) - {"NO_BET"}                    # no bet is worth zero and is not scored


def cells():
    out = {}
    for p in PARTS:
        d = json.loads((Path(OM.__file__).parent / "choices" / f"{p}.json").read_text())
        assert OM.check_choices(d) == [], p
        out.update(d["cells"])
    return out


def test_all_24_cells_have_choices_and_every_leaf_lists_all_five_arms():
    c = cells()
    assert len({k.split("|")[0] for k in c}) == 12 and len(c) == 24
    for name, cell in c.items():
        for leaf in cell["leaves"]:
            assert FIVE <= set(leaf["arms"]), (name, leaf)


def test_a_cell_with_no_quotes_of_its_own_says_it_is_borrowed():
    c = cells()
    for k, cell in c.items():
        if k.startswith(("NFL_", "NHL_", "NBA_SAME_GAME_COMBO", "NBA_PLAYER_PRA")):
            assert "borrow" in json.dumps(cell).lower(), k


def _row(mt, band, bid=0.40, ask=0.44):
    return {"yes_bid": bid, "yes_ask": ask, "band": band, "horizon_hours_to_start": 3.0, "market_type": mt}


PLAYER = "KXNBAPTS-26DEC27BOSNYK-BOSJTATUM0-30"
GAME = "KXNBASPREAD-26DEC27BOSNYK-BOS3"


def test_switch_off_is_the_old_row_byte_for_byte(monkeypatch):
    monkeypatch.delenv(C.PLAYERS_SWITCH, raising=False)
    d = C.prop_decision(_row("NBA_PLAYER_POINTS", "T2"), L.parse_ticker(PLAYER), 0.55)
    assert d["arm"] == "NO_BET" and d["arm_reason"] == "no_tested_rule" and "choice" not in d


def test_switch_on_gives_a_player_row_five_scored_arms(monkeypatch):
    monkeypatch.setenv(C.PLAYERS_SWITCH, "on")
    d = C.prop_decision(_row("NBA_PLAYER_POINTS", "T2"), L.parse_ticker(PLAYER), 0.55)
    assert FIVE <= set(d["choice"]["arms"]) and d["arm"] == "NO_BET" and d["arm_reason"] == "choices_no_leaf_proven"


def test_switch_on_leaves_a_game_line_row_byte_identical(monkeypatch):
    monkeypatch.delenv(C.PLAYERS_SWITCH, raising=False)
    off = C.prop_decision(_row("NBA_SPREAD", "T2"), L.parse_ticker(GAME), 0.55)
    monkeypatch.setenv(C.PLAYERS_SWITCH, "on")
    on = C.prop_decision(_row("NBA_SPREAD", "T2"), L.parse_ticker(GAME), 0.55)
    assert json.dumps(on) == json.dumps(off)


def _mids(tickers, ts):
    return {t: 0.5 for t in tickers}


def _run(mids_for):
    d = F.nba_draws()
    return PG.run([F.combo(F.LEGS)], lambda gk: d if gk == F.GK else None, None, lambda gk: F.TIP, F.NOW, mids_for=mids_for)[0][0]


def test_parlay_is_judged_on_the_markets_legs_not_the_engine_joint(monkeypatch):
    monkeypatch.delenv(PG.PLAYERS_SWITCH, raising=False)
    off = _run(None)
    monkeypatch.setenv(PG.PLAYERS_SWITCH, "on")
    on = _run(_mids)
    r = on["rule"]
    assert "market_p" not in off["rule"] and r["price_source"] == "market_product"
    assert r["market_p"] == pytest.approx(0.125)
    assert r["engine_joint_p"] == off["routed_p"] == on["routed_p"]      # the engine's number is still on the row
    assert "pair_price" not in r


def test_parlay_with_a_missing_leg_quote_is_no_bet_never_the_engine_price(monkeypatch):
    monkeypatch.setenv(PG.PLAYERS_SWITCH, "on")
    r = _run(lambda tickers, ts: {})["rule"]
    assert r["price_source"] == "no_leg_quote" and r["market_p"] is None and r["arm"] == "no_bet"


def test_a_tested_link_is_used_when_the_pair_book_prices_the_ticket(monkeypatch):
    monkeypatch.setattr(PG.PAIRS, "price", lambda legs, mids: {"status": "priced", "ours": 0.31})
    assert PG.market_price(F.LEGS, {}) == (0.31, "market_links")


def test_a_parlay_inside_three_hours_carries_the_nba_cells_five_arms(monkeypatch):
    monkeypatch.setenv(PG.PLAYERS_SWITCH, "on")
    d = F.nba_draws()
    tip = F.NOW + __import__("datetime").timedelta(minutes=40)
    (row,), _ = PG.run([F.combo(F.LEGS)], lambda gk: d, None, lambda gk: tip, F.NOW, mids_for=_mids)
    assert row["band"] == "T3" and FIVE <= set(row["rule"]["choice"]["arms"])


def test_more_than_four_legs_multiply():
    legs = [(f"T{i}", "yes" if i else "no") for i in range(6)]
    p, how = PG.market_price(legs, {t: 0.6 for t, _ in legs})
    assert how == "market_product" and p == pytest.approx(0.4 * 0.6 ** 5)
