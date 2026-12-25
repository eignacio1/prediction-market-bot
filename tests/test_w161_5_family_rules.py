"""W161.5: GG-2084 strike rule on real settled tickers, the survey's real sample tickers, and the families the draws price."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.board_draws import legs as L, price as PR
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.c5_execution import market_type_registry as R
from prediction_market_bot.execution_bands import ExecutionBand

ROOT = Path(__file__).resolve().parents[1]
EVID = json.load(open(ROOT / "12_EXPLORATORY/anchored_delta/strike_rule_evidence.json"))
SURVEY = json.load(open(ROOT / "12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.json"))


def _rows():
    for ser, f in EVID["families"].items():
        for rel, rows in f["examples"].items():
            for r in rows:
                yield pytest.param(ser, rel, r, id=r["ticker"])


@pytest.mark.parametrize("ser,rel,row", list(_rows()))
def test_rule_matches_every_settled_example(ser, rel, row):
    leg = L.parse_ticker(row["ticker"])
    assert leg.kind is not None, leg.reason
    assert L.settles_yes(leg, row["value"]) == (row["result"] == "yes")


def test_equality_rows_settled_yes_everywhere():
    eq = [(s, r) for s, f in EVID["families"].items() for r in f["examples"].get("==", [])]
    assert len(eq) >= 30 and all(r["result"] == "yes" for _, r in eq)
    for s, f in EVID["families"].items():
        assert f["n_contradicting"] == 0, s


def test_rule_table_equals_evidence():
    ev = {s: f["equality_rows"] for s, f in EVID["families"].items() if f["rule"] == "gte"}
    assert L.STRIKE_RULE_SETTLED == ev
    assert set(L.STRIKE_RULE_UNDECIDED) == {s for s, f in EVID["families"].items() if f["rule"] == "no_equality_rows"}
    assert L.rule_status("KXNFLPASSYDS") == "undecided_by_data" and L.rule_status("KXNBATOTAL") == "settled"
    assert L.rule_status("KXNFLFG") == "title_only"


def test_winmargin_buckets_inclusive_both_ends():
    b = EVID["winmargin_buckets"]
    for k in ("range|x==lo|yes", "range|x==hi|yes", "plus|x==lo|yes", "nfl_range|x==lo|yes", "nfl_range|x==hi|yes"):
        assert b[k] > 0
    assert not any(k.endswith("|no") and ("==" in k or "inside" in k or "x>lo" in k) for k in b)
    leg = L.parse_ticker("KXNBAWINMARGIN-26NOV04MIALAC-MIA6TO10")
    assert [L.settles_yes(leg, x) for x in (5, 6, 10, 11)] == [False, True, True, False]
    plus = L.parse_ticker("KXNBAWINMARGIN-26NOV04MIALAC-MIA21PLUS")
    assert [L.settles_yes(plus, x) for x in (20, 21, 40)] == [False, True, True]


def test_survey_samples_parse_to_stated_shapes():
    seen = 0
    for e in SURVEY["series"]:
        if not e["series"].startswith(("KXNBA", "KXNFL", "KXNHL")) or not e["samples"]:
            continue
        leg = L.parse_ticker(e["samples"][0]["ticker"])
        if not leg.game_key:
            continue
        seen += 1
        mp = L.missing_piece(e["series"])
        assert mp != "no_rule", e["series"]
        if mp is None:
            assert leg.kind is not None, (e["series"], leg.reason)
    assert seen > 100


def _nba_draws(n=2000):
    rng = np.random.default_rng(1)
    h, a = rng.normal(112, 12, n).round(), rng.normal(110, 12, n).round()
    p = {("home", "JTATUM", s): rng.poisson(m, n) for s, m in (("points", 25), ("rebounds", 8), ("assists", 5))}
    return GameDraws(h, a, p, game_id="nba:26DEC16BOSWAS", sport="nba")


def _nfl_draws(n=2000):
    rng = np.random.default_rng(2)
    h, a = rng.poisson(24, n), rng.poisson(21, n)
    p = {("home", "PMAHOMES", s): rng.poisson(m, n) for s, m in
         (("PASSTDS", 2), ("PASSATT", 35), ("PASSCOMP", 23), ("PASSINT", 1), ("RECYDS", 60), ("REC", 5), ("RSHYDS", 40), ("RSHATT", 9),
          ("RRYDS", 80), ("TD", 1))}
    return GameDraws(h, a, p, game_id="nfl:26DEC21NEKC", sport="nfl")


def _nhl_draws(n=2000):
    rng = np.random.default_rng(3)
    return GameDraws(rng.poisson(3, n), rng.poisson(3, n), {}, game_id="nhl:26DEC17CARUTA", sport="nhl")


def _nhl_player_draws(n=2000):
    g = _nhl_draws(n)
    rng = np.random.default_rng(4)
    p = {("home", "JDOE", s): rng.poisson(m, n) for s, m in (("points", 0.7), ("goals", 0.3), ("assists", 0.4))}
    return GameDraws(g.home, g.away, p, game_id=g.game_id, sport="nhl")


SAMPLES = {
    "KXNBAWINMARGIN": ("nba", _nba_draws, "KXNBAWINMARGIN-26DEC16BOSWAS-WAS1TO5"),
    "KXNBAPRA": ("nba", _nba_draws, "KXNBAPRA-26DEC16BOSWAS-WASJTATUM0-20"),
    "KXNFLWINMARGIN": ("nfl", _nfl_draws, "KXNFLWINMARGIN-26DEC21NEKC-KC1TO6"),
    **{f"KXNFL{s}": ("nfl", _nfl_draws, f"KXNFL{s}-26DEC21NEKC-KCPMAHOMES15-{n}") for s, n in
       (("PASSTDS", 2), ("PASSATT", 30), ("PASSCOMP", 20), ("PASSINT", 1), ("RECYDS", 50), ("REC", 4), ("RSHYDS", 30), ("RSHATT", 8),
        ("RRYDS", 60), ("TD", 1))},
    "KXNHLTEAMTOTAL": ("nhl", _nhl_draws, "KXNHLTEAMTOTAL-26DEC17CARUTA-UTA3"),
    **{f"KXNHL{s}": ("nhl", _nhl_player_draws, f"KXNHL{s}-26DEC17CARUTA-UTAJDOE9-1") for s in ("PTS", "GOAL", "AST")},
}


def test_every_priceable_family_has_a_sample_and_prices():
    assert {s for v in L.PRICEABLE_NOW.values() for s in v} == set(SAMPLES)
    for ser, (sport, mk, tk) in SAMPLES.items():
        leg = L.parse_ticker(tk)
        assert leg.kind is not None and leg.sport == sport, (ser, leg.reason)
        r = PR.price_leg(mk(), leg)
        assert r["p"] is not None and 0.0 <= r["p"] <= 1.0, (ser, r)


def test_missing_families_really_are_unpriced():
    """The claim 'cannot price yet' is tested against real draws, not asserted: each one comes back unpriced."""
    cases = [(_nba_draws(), "KXNBA1HTOTAL-26DEC16BOSWAS-110"), (_nba_draws(), "KXNBASTL-26DEC16BOSWAS-WASJTATUM0-2"),
             (_nba_draws(), "KXNBA2D-26DEC16BOSWAS-WASJTATUM0"), (_nfl_draws(), "KXNFL1HTOTAL-26DEC21NEKC-22"),
             (_nhl_draws(), "KXNHLSAVE-26DEC17CARUTA-UTAJDOE9-20")]
    for g, tk in cases:
        r = PR.price_leg(g, L.parse_ticker(tk))
        assert r["p"] is None, tk
        assert L.missing_piece(tk.split("-")[0]) not in (None, "no_rule"), tk


def test_nhl_period_keys_mismatch_is_real():
    """GG (W161.5): NHL draws key periods 1, 2, 3, 'OT'; legs read '1P'. Until one side changes, NHL period legs cannot price."""
    n = 500
    g = GameDraws(np.ones(n), np.ones(n), {}, periods={1: (np.ones(n), np.zeros(n)), 2: (np.zeros(n), np.ones(n)), 3: (np.zeros(n), np.zeros(n))},
                  game_id="nhl:26DEC15NYIUTA", sport="nhl")
    r = PR.price_leg(g, L.parse_ticker("KXNHL1PTOTAL-26DEC15NYIUTA-1"))
    assert r["p"] is None and r["reason"] == "period_not_in_draws"


NHL_PLAYERS = (R.MarketType.NHL_PLAYER_POINTS, R.MarketType.NHL_PLAYER_GOALS, R.MarketType.NHL_PLAYER_ASSISTS)   # W175.2: 171 -> 180 cells


NEW = [R.MarketType.NBA_WIN_MARGIN, R.MarketType.NBA_PLAYER_PRA, R.MarketType.NFL_WIN_MARGIN, R.MarketType.NHL_TEAM_TOTAL]


def test_registry_matches_priceable_now_and_is_not_logging():
    reg = {R.series_ticker_for(m) for m in (*R._W161_5_BOARD_FAMILIES, *NHL_PLAYERS)}
    assert reg == {s for v in L.PRICEABLE_NOW.values() for s in v}
    for mt in (*R._W161_5_BOARD_FAMILIES, *NHL_PLAYERS):
        assert R.market_type_for_series_ticker(R.series_ticker_for(mt)) is mt
        assert R.sport_for(mt) == L.SPORT_PREFIX[R.series_ticker_for(mt)[:5]]
        for b in (ExecutionBand.T1_MULTI_DAY, ExecutionBand.T2_SAME_DAY, ExecutionBand.T3_PRE_TIP):
            lit = (mt, b) in R.W180_6_BOARD_CELLS  # W180.6: logging on the board chain
            assert R.get_cell(mt, b).status is (R.CellStatus.SHADOW if lit else R.CellStatus.NOT_IMPLEMENTED)
