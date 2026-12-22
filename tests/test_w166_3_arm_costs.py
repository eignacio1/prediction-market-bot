"""W166.3: the frozen arm-cost table. Switch absent = today's routing byte for byte (hash pinned from the router BEFORE this change)."""
import hashlib
import json

import pytest

from prediction_market_bot.decision_trees import arm_costs
from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees.router import Evidence, Situation, route, route_record

GOLDEN_SHA256 = "63c038b5a8de429c5fdd508cffc67a24fd92aca3b4723a1fabf78c0234b9d47a"  # 1,200 routes, 86 of them not NO_BET


def _grid():
    lmap = lm.default_map()
    for sport, fam, mt in (("NBA", "KXNBATOTAL", "NBA_GAME_TOTAL"), ("NBA", "KXNBASPREAD", "NBA_SPREAD"), ("NFL", "KXNFLGAME", "NFL_MONEYLINE"),
                           ("NHL", "KXNHLGAME", "NHL_MONEYLINE"), ("MLB", "KXMLBHIT", "MLB_PLAYER_PROP_HITS")):
        for band in ("T1", "T2", "T3", "T4"):
            for mid in (0.08, 0.30, 0.50, 0.70, 0.92):
                for hs in (0.005, 0.03):
                    for mp in (None, 0.2, 0.8):
                        s = Situation(sport=sport, family=fam, ticker=f"{fam}-26DEC19AAABBB-X", event="E", tier="T0-2h", yes_bid=mid - hs,
                                      yes_ask=mid + hs, half_spread=hs, model_p=mp, market_type=mt, band=band, prev_mid=mid)
                        for ev in (Evidence(leaf_map=lmap), Evidence()):
                            yield s, ev


def _payload():
    out = []
    for s, ev in _grid():
        r = route(s, ev)
        out.append(route_record(r) | {"tree": r.tree, "side": r.side, "agreed": r.agreed})
    return out


def test_switch_absent_routing_is_byte_identical_to_before(monkeypatch):
    monkeypatch.delenv(arm_costs.SWITCH, raising=False)
    out = _payload()
    assert len(out) == 1200 and sum(1 for o in out if o["tree"] != "NO_BET") == 86
    assert hashlib.sha256(json.dumps(out, sort_keys=True, separators=(",", ":")).encode()).hexdigest() == GOLDEN_SHA256
    assert all(route(s, ev).arm_cost is None for s, ev in _grid())


def test_switch_on_with_the_shipped_empty_table_changes_nothing(monkeypatch):
    monkeypatch.setenv(arm_costs.SWITCH, "1")
    assert len(arm_costs.default_table()) == 0  # nothing measured yet: no number is invented
    out = _payload()
    assert hashlib.sha256(json.dumps(out, sort_keys=True, separators=(",", ":")).encode()).hexdigest() == GOLDEN_SHA256
    assert all(route(s, ev).arm_cost is None for s, ev in _grid())


def _table(*rows):
    return arm_costs.ArmCostTable({"version": "t", "label": "BACKFILL", "entries": list(rows)})


ROW = dict(arm="RIDE", family="KXNBATOTAL", taker_cost_cents=2.4, taker_fill_share=0.81, n_games=120, evidence_id="exec_backfill_net_read:test")


def test_switch_on_attaches_the_row_and_never_changes_tree_side_or_reasons(monkeypatch):
    monkeypatch.delenv(arm_costs.SWITCH, raising=False)
    base = {id_: route(s, ev) for id_, (s, ev) in enumerate(_grid())}
    monkeypatch.setenv(arm_costs.SWITCH, "on")
    monkeypatch.setattr(arm_costs, "default_table", lambda: _table(ROW))
    hit = 0
    for id_, (s, ev) in enumerate(_grid()):
        r, b = route(s, ev), base[id_]
        assert (r.tree, r.side, r.reasons, r.leaf) == (b.tree, b.side, b.reasons, b.leaf)
        if r.tree == "RIDE" and s.family == "KXNBATOTAL":
            assert r.arm_cost == ROW
            hit += 1
        else:
            assert r.arm_cost is None
    assert hit > 0


def test_no_bet_never_carries_a_cost_and_unmeasured_pair_is_not_free(monkeypatch):
    assert _table(ROW).lookup("FADE", "KXNBATOTAL") is None
    assert _table(ROW).lookup("RIDE", "KXNFLGAME") is None


def test_a_row_without_evidence_is_refused():
    for bad in ({**ROW, "evidence_id": ""}, {k: v for k, v in ROW.items() if k != "taker_cost_cents"}, {**ROW, "taker_fill_share": 1.2}):
        with pytest.raises(ValueError):
            _table(bad)
    with pytest.raises(ValueError):
        _table(ROW, ROW)


def test_switch_default_off(monkeypatch):
    monkeypatch.delenv(arm_costs.SWITCH, raising=False)
    assert arm_costs.enabled() is False
