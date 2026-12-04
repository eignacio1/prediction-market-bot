"""W141.2 -- LEAF-MAP-V2-FWD: the shadow challenger map. Routes nothing; v1 is byte-identical with it on or off."""
import hashlib
import json
import os

import pytest

from prediction_market_bot.decision_trees import coverage as cv
from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees import shadow_route as sr

D = os.path.dirname(lm.__file__)
CH = os.path.join(D, "leaf_maps", "leaf_map_challenger_w141.json")
SHA_V1 = "14cb271e963ae760c89592e8fa4c5b18c9cf2e6dbd755f62f523d12056da73ec"
SHA_V2 = "79f46cb4ae1fded6d01f5e8e59cb816848294b550061566c3b8779e7721bad5b"
SHA_CH = "c9817e45262dd7467c8c025e464429283c2150bcff620c91ee9bf829aff0134b"


def _sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _doc(p):
    with open(p) as fh:
        return json.load(fh)


def test_frozen_files_untouched_and_challenger_pinned():
    assert _sha(lm.DEFAULT_MAP) == SHA_V1
    assert _sha(lm.MAP_VERSIONS["v2"]) == SHA_V2
    assert _sha(CH) == SHA_CH


def test_exploratory_copy_matches_router_copy():
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "12_EXPLORATORY", "leaf_map_v2", "leaf_map_challenger_w141.json")
    assert _sha(here) == _sha(CH)


def test_keys_are_v2s_and_cover_v1s_and_every_arm_is_v2s_no_bet():
    ch, v2, v1 = _doc(CH), _doc(lm.MAP_VERSIONS["v2"]), _doc(lm.DEFAULT_MAP)
    assert set(ch["leaves"]) == set(v2["leaves"]) and len(ch["leaves"]) == 900
    assert set(v1["leaves"]) <= set(ch["leaves"])
    assert all(ch["leaves"][k]["arm"] == v2["leaves"][k]["arm"] == "NO_BET" for k in ch["leaves"])


def test_arm_is_never_chosen_from_fit_and_seen_leaves_keep_v1_fit_and_test():
    ch, v1 = _doc(CH), _doc(lm.DEFAULT_MAP)
    for k, r in v1["leaves"].items():
        c = ch["leaves"][k]
        assert (c["fit_rows"], c["fit_games"], c["thin"]) == (r["fit_rows"], r["fit_games"], r["thin"])
        if not r["thin"]:
            assert c["fit"] == r["fit"]
        if r["test"] and "test_mean" in r["test"]:
            assert c["test"] == r["test"]
    # v1's routed leaves carry a positive fit mean on their arm; the challenger does not copy that arm
    routed = [k for k, r in v1["leaves"].items() if r["arm"] != "NO_BET"]
    assert routed and all(ch["leaves"][k]["arm"] == "NO_BET" for k in routed)


def test_d6_layers_reads_the_challenger_and_credits_held_out_counts_and_moneyline_stumps():
    ch, v1 = _doc(CH), _doc(lm.DEFAULT_MAP)
    fs = {"nba", "nfl", "nhl"}
    a, b = cv.d6_layers(v1, filter_sports=fs), cv.d6_layers(ch, filter_sports=fs)

    def n(cells, i, sport):
        return sum(1 for c in cells if c["layers"][i] and c["sport"] == sport)
    # W143.1 / W142.5: layer 5 = held-out NET > 0 on a non-NO_BET leaf, never games logged. v1 (scored leaves): 5 / 5 / 7 profitable.
    # The challenger carries held-out game COUNTS only (no net) on its unscored leaves: games logged 12 / 10 / 9, layer 5 passes 0.
    assert [n(a, 4, s) for s in ("nba", "nfl", "nhl")] == [5, 5, 7]
    assert [n(b, 4, s) for s in ("nba", "nfl", "nhl")] == [0, 0, 0]
    assert [sum(1 for c in b if c["sport"] == s and c["l5"]["games_logged"]) for s in ("nba", "nfl", "nhl")] == [12, 10, 9]
    assert [n(b, 3, s) for s in ("nba", "nfl", "nhl")] == [12, 12, 9]
    ml = [c for c in b if c["market_type"] == "NBA_MONEYLINE" and c["band"] == "T1"][0]
    assert ml["layers"][3] and ml["l4_stump"] and ml["stump_arm"] == "NO_BET"
    assert not any(c["wired"] for c in b)  # layers 6-7 come from the box; the file alone wires nothing


def test_default_map_version_is_still_v1(monkeypatch):
    monkeypatch.delenv("PM_LEAF_MAP_VERSION", raising=False)
    assert lm.map_path() == lm.DEFAULT_MAP
    assert lm.map_path("challenger_w141") == CH


def _row(sport, mt, band, tk, bid=0.55, ask=0.59):
    return {"sport": sport, "market_type": mt, "band": band, "market_ticker": tk, "event_ticker": tk.rsplit("-", 1)[0],
            "yes_bid": bid, "yes_ask": ask, "half_spread": 0.02, "p_yes": 0.6, "horizon_hours_to_start": 20.0}


ROWS = [("NBA", "NBA_MONEYLINE", "T1", "KXNBAGAME-26DEC05AAABBB-AAA", "KXNBAGAME"),
        ("NFL", "NFL_MONEYLINE", "T2", "KXNFLGAME-26DEC07AAABBB-AAA", "KXNFLGAME"),
        ("NHL", "NHL_GAME_TOTAL", "T1", "KXNHLTOTAL-26DEC05AAABBB-4", "KXNHLTOTAL"),
        ("NBA", "NBA_SPREAD", "T1", "KXNBASPREAD-26DEC05AAABBB-AAA5", "KXNBASPREAD")]


@pytest.mark.parametrize("sport,mt,band,tk,series", ROWS)
def test_v1_block_identical_with_candidates_on_or_off_and_challenger_logs_no_bet(monkeypatch, sport, mt, band, tk, series):
    r = _row(sport, mt, band, tk)
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "off")
    sr._SEEN.clear()
    off = sr.router_fields(r, series, prev_mid=0.55)
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    sr._SEEN.clear()
    on = sr.router_fields(r, series, prev_mid=0.55)
    assert json.dumps(on["router"], sort_keys=True) == json.dumps(off["router"], sort_keys=True)
    assert on["router"]["orders"] == "off"
    c = on["router_candidates"]["leaf_challenger_w141"]
    assert c["arm"] == "NO_BET" and c["map_sha256"] == SHA_CH and c["map"] == "leaf_map_challenger_w141.json"
    assert c["leaf_id"] and "leaf_not_in_map" not in c["reason"]  # GG-2010: the leaf is found


def test_challenger_applies_to_mlb_rows_too_and_an_error_never_blocks(monkeypatch):
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    r = _row("MLB", "MLB_GAME_TOTAL", "T1", "KXMLBTOTAL-26APR01AAABBB-8")
    assert "leaf_challenger_w141" in sr.router_fields(r, "KXMLBTOTAL", prev_mid=0.55)["router_candidates"]
    monkeypatch.setitem(sr.CANDIDATES, "leaf_challenger_w141", ("nope", None, False))
    out = sr.router_fields(_row(*ROWS[0][:4]), "KXNBAGAME", prev_mid=0.55)
    assert out["router"]["branch"] != "ERROR" and out["router_candidates"]["leaf_challenger_w141"]["arm"] == "ERROR"


def test_bandless_row_never_logs_a_legacy_tree_as_the_challengers_arm(monkeypatch):
    """Box read 2026-12-04: 9 NHL rows logged RIDE from the challenger because a row without a band skips the map."""
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    r = _row("NHL", "NHL_MONEYLINE", None, "KXNHLGAME-26DEC05AAABBB-AAA", bid=0.60, ask=0.64)
    out = sr.router_fields(r, "KXNHLGAME", prev_mid=0.62)
    c = out["router_candidates"]["leaf_challenger_w141"]
    assert c["arm"] == "NO_BET" and c["side"] is None and c["leaf_id"] is None and c["reason"].startswith("map_not_applied_no_band")
    assert c["map_sha256"] == SHA_CH
