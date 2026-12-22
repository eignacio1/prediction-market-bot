"""W167.6: thesis registry matches HYPOTHESIS_DOCTRINE II.10; paired replay is paired, clustered, BH'd and never touches a sealed row."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.research_desk import replay as rp  # noqa: E402
from prediction_market_bot.research_desk import theses as th  # noqa: E402

PRE = datetime(2026, 11, 11, 20, tzinfo=timezone.utc)


def test_every_desk_row_has_an_entry():
    ids = th.doctrine_desk_ids()
    assert len(ids) >= 6
    assert set(ids) == set(th.load())


@pytest.mark.parametrize("field", ["mechanism", "baseline"])
def test_entry_without_mechanism_or_baseline_fails(tmp_path, field):
    text = th.REGISTRY.read_text()
    line = next(x for x in text.splitlines() if x.startswith(field + " = "))
    p = tmp_path / "t.toml"
    p.write_text(text.replace(line, field + ' = ""', 1))
    with pytest.raises(ValueError):
        th.load(p)


def _opp(game, y=1.0, side="yes", start=PRE, arm="RIDE", market_type="NBA_MONEYLINE", p=0.6):
    return {"ticker": "KXNBAGAME-%s-A" % game, "series": "KXNBAGAME", "side": side, "arm": arm, "ts": start.timestamp() - 3600,
            "yb": 0.48, "ya": 0.52, "p_yes": p, "y": y, "game": game, "family": "NBA " + market_type, "market_type": market_type,
            "start": start}


def test_policy_values():
    o = _opp("g")
    thru = [{"ts": o["ts"] + 30, "yes": 47, "no": 53, "n": 5, "taker": "no"}]
    at = [{"ts": o["ts"] + 30, "yes": 48, "no": 52, "n": 5, "taker": "no"}]
    yes = lambda s: True  # noqa: E731
    base = rp.value(rp.taker, o, None, yes)
    assert base[0] == pytest.approx(1 - 0.52 - rp.bf.fee_of("KXNBAGAME", 0.52, 1, "taker"))
    rest = rp.rest_touch(60)
    sure = rp.value(rest, o, thru, yes)
    assert sure[0] == sure[1] > base[0]
    maybe = rp.value(rest, o, at, yes)
    assert maybe[0] == 0.0 and maybe[1] > 0
    assert rp.value(rp.rest_touch(20), o, thru, yes) == (0.0, 0.0)          # print after the order was cancelled
    assert rp.value(rest, o, thru, lambda s: False) is None                  # no tape: unknown, never "no fill"
    assert rp.rest_inside(60)(o).limit == pytest.approx(0.49)
    assert rp.value(rp.cross_if_edge, _opp("g", p=0.50), None, yes) == (0.0, 0.0)
    assert rp.value(rp.cross_if_edge, o, None, yes) == base
    assert rp.value(rp.cross_if_edge, _opp("g", p=None), None, yes) is None


def test_paired_difference_is_clustered_by_game():
    opps = [_opp("g%02d" % i, p=0.50) for i in range(20) for _ in range(3)]   # every order declined, taker always wins
    rows = rp.summarise(rp.run(opps, {"cross_if_edge": rp.cross_if_edge}, lambda o: None, lambda o, s: False))
    r = next(r for r in rows if r["cell"] == "NBA NBA_MONEYLINE|RIDE")
    assert (r["n"], r["games"]) == (60, 20)
    assert r["sure"]["diff"] == pytest.approx(-r["baseline_net"], abs=1e-4)
    assert r["sure"]["lo"] <= r["sure"]["diff"] <= r["sure"]["hi"]
    assert r["sure"]["bh_reject"] and not r["survivor"]                       # worse than taker: rejected, not a survivor


def test_under_min_games_has_no_interval_and_no_bh():
    rows = rp.summarise(rp.run([_opp("g1")], {"c": rp.taker}, lambda o: None, lambda o, s: False))
    assert all("survivor" not in r and "lo" not in r["sure"] for r in rows)


def test_sealed_rows_are_excluded():
    lm = rp.sl.LEAF_MAP_FWD_FREEZE
    later = datetime(2026, 12, 15, tzinfo=timezone.utc)
    sealed = [_opp("s1", start=lm), _opp("s2", start=later, arm="MODEL_FADE", market_type="NBA_SPREAD")]
    assert rp.run(sealed, {"c": rp.taker}, lambda o: None, lambda o, s: False).cells == {}
    mixed = rp.run(sealed + [_opp("ok")], {"c": rp.taker}, lambda o: None, lambda o, s: False)
    assert set(mixed.cells[("c", "ALL|ALL")]["g"]) == {"ok"}


def test_script_end_to_end_skips_sealed_rows(tmp_path):
    import desk_explore as de
    base = {"sport": "NBA", "market_type": "NBA_MONEYLINE", "band": "T1", "mid": 0.5, "yes_bid": 0.48, "yes_ask": 0.52, "p_yes": 0.7,
            "y": 1.0, "horizon_hours_to_start": 2.0, "run_id": "r1"}
    rows = [dict(base, market_ticker="KXNBAGAME-26NOV0%dAAABBB-AAA" % d, event_ticker="KXNBAGAME-26NOV0%dAAABBB" % d,
                 ts_utc="2026-11-0%dT22:00:00Z" % d, start_time_utc=s)
            for d, s in ((1, "2026-11-02T00:00:00Z"), (2, "2026-12-01T00:00:00Z"))]
    (tmp_path / "settled").mkdir()
    (tmp_path / "settled" / "NBA_T1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    res = de.run_round("DESK-HOW", shadow=tmp_path, nhl=tmp_path / "nhl", tape=tmp_path / "tape")
    assert res["counts"]["rows_read"] == 2 and res["counts"]["sealed_not_computed"] == 1
    assert res["counts"].get("opportunities", 0) + res["counts"].get("no_position", 0) == 1
    assert all(c["label"] == "EXPLORATORY" for c in res["cells"])
    assert all("EXPLORATORY" in ln for ln in de.render(res).splitlines() if ln and not ln.startswith("|---") and not ln.startswith("| label"))


# W168.3: DESK-WHEN / DESK-WHAT
def test_timing_policies_hold_the_side_and_act_on_the_later_quote():
    from prediction_market_bot.research_desk import rounds as rd
    o = _opp("g")                                        # decided 1 h before start
    o["ts"] = PRE.timestamp() - 30 * 3600
    o["later"] = [(PRE.timestamp() - 5 * 3600, 0.44, 0.46), (PRE.timestamp() - 3600, 0.60, 0.62)]
    yes = lambda s: False  # noqa: E731
    base = rp.value(rp.taker, o, None, yes)
    wait = rp.value(rd.WHEN_CANDIDATES["wait_h2_6"], o, None, yes)
    assert wait[0] - base[0] == pytest.approx((0.52 + rp.bf.fee_of("KXNBAGAME", 0.52, 1, "taker")) - (0.46 + rp.bf.fee_of("KXNBAGAME", 0.46, 1, "taker")))
    assert rp.value(rd.WHEN_CANDIDATES["wait_h6_24"], o, None, yes) is None      # no quote in the bucket: unknown
    assert rp.value(rd.WHEN_CANDIDATES["wait_h24_plus"], o, None, yes) is None   # already there: not a comparison
    assert rd.WHEN_CANDIDATES["wait_move_5t"](o).quote == o["later"][0]
    o["later"] = []
    assert rp.value(rd.WHEN_CANDIDATES["wait_move_2t"], o, None, yes) == (0.0, 0.0)


def test_subset_policies_are_tested_only_where_they_split():
    from prediction_market_bot.research_desk import rounds as rd
    opps = [_opp("g%02d" % i, y=0.0) for i in range(20)]
    opps += [_opp("p%02d" % i, y=1.0, market_type="NBA_PLAYER_POINTS") for i in range(20)]
    rows = rp.summarise(rp.run(opps, rd.WHAT_CANDIDATES, lambda o: None, lambda o, s: False), subsets=True)
    by = {(r["candidate"], r["cell"]): r for r in rows}
    pooled = by[("props_only", "ALL|ALL")]
    assert (pooled["n"], pooled["taken"]) == (40, 20) and pooled["survivor"]     # dropping the losers beats trading all
    assert "survivor" not in by[("props_only", "NBA NBA_MONEYLINE|RIDE")]        # empty subset
    assert "survivor" not in by[("non_longshot_only", "ALL|ALL")]                # subset is everything


def test_first_decision_per_ticker_is_the_baseline():
    import desk_explore as de
    early, late = _opp("g"), _opp("g")
    early["ts"], late["ts"] = PRE.timestamp() - 7200, PRE.timestamp() - 3600
    after = dict(_opp("h"), ts=PRE.timestamp() + 60)
    assert de.first_decisions([late, early, after]) == [early]


def test_shortlist_ranks_survivors_first():
    import desk_explore as de
    cell = lambda name, lo, s: {"candidate": name, "cell": "F|RIDE", "survivor": s, "sure": {"lo": lo, "diff": lo + 0.01}}  # noqa: E731
    res = {"cells": [cell("a", 0.05, False), cell("b", 0.01, True), cell("c", -0.1, False), {"candidate": "untested"}]}
    assert [c["candidate"] for c in de.shortlist(res)] == ["b", "a", "c"]
