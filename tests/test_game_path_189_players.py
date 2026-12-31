"""W189.2: the player and hockey team-total cells ask the saved game first (PM_GAME_PATH, OFF). Both writers answer the same."""
import numpy as np
import pytest

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.decision_trees import game_path as GP
from prediction_market_bot.decision_trees import line_answers as LA
from prediction_market_bot.decision_trees import shadow_route as SR
from prediction_market_bot.decision_trees.game_path import players as PL
from prediction_market_bot.decision_trees.router import Evidence
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours

EV = "26DEC28CLEBOS"
NOW = "2026-12-28T20:00:00+00:00"
STATS = ("points", "rebounds", "assists")


def _draws(without=()):
    r, n = np.random.default_rng(7), 4000
    home, away = np.rint(115 + 11 * r.standard_normal(n)), np.rint(108 + 11 * r.standard_normal(n))
    players = {("home", pid, st): np.clip(np.rint(mu + 4 * r.standard_normal(n)), 0, None)
               for pid in ("JTATUM", "DWHITE") if pid not in without for st, mu in zip(STATS, (26, 8, 5))}
    return GameDraws(home, away, players, None, 7, "nba_engine_v2+joint", "nba", EV, "2026-12-28T19:00:00Z", {})


def _row(tk, mt, band="T2", bid=0.49, ask=0.51):
    return {"sport": "NBA", "market_type": mt, "band": band, "market_ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "yes_bid": bid,
            "yes_ask": ask, "half_spread": (ask - bid) / 2, "p_yes": 0.5, "horizon_hours_to_start": 4.0, "ts_utc": NOW}


PTS = _row(f"KXNBAPTS-{EV}-BOSJTATUM0-25", "NBA_PLAYER_POINTS")
PRA = _row(f"KXNBAPRA-{EV}-BOSJTATUM0-40", "NBA_PLAYER_PRA", "T1")


def test_the_cells_are_the_23_and_none_picks_a_bet():
    assert len(PL.COVERS) == 23 and "nhl_team_total|T1" in PL.COVERS
    picks = []

    def walk(x):
        if isinstance(x, dict):
            picks.extend([x["pick"]] if "pick" in x else [])
            x = list(x.values())
        for v in x if isinstance(x, list) else []:
            walk(v)
    for sport in ("nba", "nfl", "nhl"):
        walk(PL._choices(sport))
    assert picks and set(picks) == {"NO_BET"}


def test_points_rebounds_assists_price_from_the_joint_and_the_lean_pays_the_fee():
    d = _draws()
    got = PL.decide(PRA, {"draws": d, "now": NOW})
    want = sum(d.players[("home", "JTATUM", s)] for s in STATS) >= 40
    assert got["our_p"] == round(float(want.mean()), 6) and got["no_price"] is None and got["orders"] == "off"
    assert got["lean"]["side"] in ("YES", "NO", None) and got["lean"]["edge"] is not None and got["pick"] == "NO_BET"


def test_a_man_who_is_out_has_no_price_and_says_why():
    got = PL.decide(PTS, {"draws": _draws(without=("JTATUM",)), "now": NOW})
    assert got["our_p"] is None and got["no_price"] == "player_not_in_draws" and got["lean"]["side"] is None and got["pick"] == "NO_BET"
    assert PL.decide(PTS, {"draws": None, "now": NOW})["no_price"] == "no saved game"
    assert PL.decide(PTS, {"draws": _draws(), "now": "2026-12-31T20:00:00Z"})["no_price"] == "saved game too old"


@pytest.mark.parametrize("row", [PTS, PRA])
def test_both_writers_give_one_answer_and_the_old_fields_do_not_move(monkeypatch, row):
    d = _draws()
    monkeypatch.setattr(LA, "_game", lambda gk, root: (d, None, None))
    monkeypatch.delenv(GP.SWITCH, raising=False)
    older_off = SR.router_fields(dict(row), row["market_ticker"].split("-")[0], prev_mid=0.5)

    def board():
        out = []
        C.run([dict(row)], lambda gk: d, Evidence(skill={}), tier_for=lambda r: tier_for_hours(r.get("horizon_hours_to_start")),
              now_iso=NOW, append=out.append, force=True)
        return out[0]
    board_off = board()
    monkeypatch.setenv(GP.SWITCH, "on")
    older_on = SR.router_fields(dict(row), row["market_ticker"].split("-")[0], prev_mid=0.5)
    board_on = board()
    a, b = older_on.pop(GP.KEY), board_on.pop(GP.KEY)
    assert a == b and a["part"] == "players" and a["our_p"] is not None
    assert older_on == older_off and board_on == board_off and GP.KEY not in board_off
