"""W180.6: one decision path for every live sport, game lines and props; facts under the game's own event name."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from prediction_market_bot.board_draws import challenger as C, legs as L
from prediction_market_bot.c5_execution import market_type_registry as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import board_ledger_settle as S  # noqa: E402
import distance_to_optimum as D  # noqa: E402


def _row(bid=0.40, ask=0.44, band="T1_MULTI_DAY", h=30.0):
    return {"yes_bid": bid, "yes_ask": ask, "band": band, "horizon_hours_to_start": h}


TICKERS = ["KXNFLGAME-26DEC27BUFMIA-BUF", "KXNFLSPREAD-26DEC27BUFMIA-BUF3", "KXNBAPRA-26DEC27BOSNYK-BOSJTATUM0-30", "KXNHLPTS-26DEC27BOSNYR-BOSDPASTRNAK88-1",
           "KXNHLTEAMTOTAL-26DEC27BOSNYR-BOS3", "KXNBAWINMARGIN-26DEC27BOSNYK-BOS1TO5"]


def test_every_live_sport_market_gets_no_bet_with_every_arm_priced():
    for tk in TICKERS:
        leg = L.parse_ticker(tk)
        assert leg.kind is not None, (tk, leg.reason)
        d = C.prop_decision(_row(), leg, 0.55, prev_mid=0.40)
        c = d["candidate_arms"]
        assert d["arm"] == "NO_BET" and d["arm_reason"] == "no_tested_rule", tk
        assert c["ride"] == {"side": "NO", "price": 0.6}                  # mid 0.42: the favourite is NO, bought at 1 - bid
        assert c["fade"] == {"side": "YES", "price": 0.44}
        assert c["momentum"] == {"side": "YES", "price": 0.44}            # mid moved 0.40 -> 0.42
        assert c["model"] == {"side": "YES", "price": 0.44}
        assert c["rest"] == {"side": "YES", "price": 0.4, "fill": "not_assumed"}


def test_momentum_without_a_previous_quote_says_so():
    leg = L.parse_ticker(TICKERS[0])
    assert C.prop_decision(_row(), leg, 0.55)["candidate_arms"]["momentum"]["reason"] == "no_previous_quote"
    assert C.prop_decision(_row(), leg, 0.55, prev_mid=0.42)["candidate_arms"]["momentum"]["reason"] == "no_move"


def test_props_ask_for_game_facts_under_the_games_own_name():
    for tk in TICKERS:
        leg = L.parse_ticker(tk)
        assert C.game_event_ticker(leg) == f"KX{leg.sport.upper()}GAME-{tk.split('-')[1]}"


class _Supply:
    def __init__(self):
        self.asked = []

    def for_row(self, row):
        self.asked.append(row)
        if row["sport"] == "nhl":
            raise RuntimeError("table gone")
        return {"leaf": "x"}, None


def test_game_facts_are_read_once_per_game_and_a_failure_is_a_note():
    s = _Supply()
    fn = C.game_facts_fn(s)
    for tk in ("KXNFLGAME-26DEC27BUFMIA-BUF", "KXNFLSPREAD-26DEC27BUFMIA-BUF3"):
        assert fn(L.parse_ticker(tk), "2026-12-26T14:30:00Z") == {"filters": {"leaf": "x"}, "note": None}
    assert len(s.asked) == 1
    assert fn(L.parse_ticker(TICKERS[3]), "2026-12-26T14:30:00Z") == {"filters": None, "note": "error:RuntimeError"}


def test_switch_off_means_no_facts(monkeypatch):
    monkeypatch.delenv(C.FACTS_SWITCH, raising=False)
    assert not C.facts_enabled()


def _cell_row(mt, band):
    """A row exactly as the one path writes it for the registered cell ``mt`` / ``band``."""
    series = next(s for s, m in _SERIES if m == mt)
    sport = series[2:5].lower()
    leg = {"nfl": "BUFMIA", "nba": "BOSNYK", "nhl": "BOSNYR"}[sport]
    tail = {"KXNFLTD": "BUFJALLEN17-1", "KXNFLRECYDS": "BUFJALLEN17-50", "KXNFLREC": "BUFJALLEN17-4", "KXNFLRSHYDS": "BUFJALLEN17-50",
            "KXNBAPRA": "BOSJTATUM0-30", "KXNHLTEAMTOTAL": "BOS3"}[series]
    tk = f"{series}-26DEC27{leg}-{tail}"
    rows, _ = C.board_rows([{"ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "yes_bid": 0.40, "yes_ask": 0.44,
                            "horizon_hours_to_start": {"T1": 30.0, "T2": 4.0}[band]}])
    out = C.run(rows, lambda g: None, C.Evidence(ride={}, leaf_map={}), tier_for=lambda r: "T>24h", now_iso="2026-12-26T14:30:00Z",
                append=lambda x: None, force=True, row_source="board", context_fn=lambda *a: None, facts_fn=None)
    return out[0]


_SERIES = (("KXNFLTD", "NFL_PLAYER_ANYTIME_TD"), ("KXNFLRECYDS", "NFL_PLAYER_REC_YDS"), ("KXNFLREC", "NFL_PLAYER_RECEPTIONS"),
           ("KXNFLRSHYDS", "NFL_PLAYER_RUSH_YDS"), ("KXNBAPRA", "NBA_PLAYER_PRA"), ("KXNHLTEAMTOTAL", "NHL_TEAM_TOTAL"))


def test_b1h_maps_exactly_the_registered_board_cells():
    assert D.B1H_BOARD_CELLS == {(m.name, b.value) for m, b in R.W180_6_BOARD_CELLS}


def test_every_registered_board_cell_passes_the_row_check():
    for m, b in sorted(R.W180_6_BOARD_CELLS, key=str):
        row = _cell_row(m.name, b.value)
        assert not row.get("error") and row["market_type"] == m.name and row["band"] == b.value, row
        assert D.cell_row_filter(m.name, b.value)(row) and row["arm"] == "NO_BET", row


def test_cell_counts_reads_no_result(tmp_path):
    ledger = tmp_path / "L.jsonl"
    ledger.write_text(json.dumps(_cell_row("NHL_TEAM_TOTAL", "T1")) + "\n")
    got = S.cell_counts(ledger, [("NBA_PLAYER_PRA", "T1")])["cells"]
    one = got["NHL_TEAM_TOTAL|T1"]
    assert one["rows"] == one["games"] == 1 and one["settled"] == 0 and one["games_needed_before_a_score"] > 0
    assert got["NBA_PLAYER_PRA|T1"]["rows"] == 0
    assert "outcome" not in json.dumps(got)
