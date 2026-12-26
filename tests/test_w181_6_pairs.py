"""W181.6: board_draws/pairs.py (the tested pair price) and its switch in scripts/run_pot_of_gold.py. Fixtures and committed JSON only."""
import json
import re
from pathlib import Path

import pytest

from prediction_market_bot.board_draws import pairs as P
from test_w163_1_pot_of_gold import GAME_ONLY, LEGS, NOW, PG, SUF, TIP, combo, nba_draws, run

HERE = Path(__file__).resolve().parent.parent / "12_EXPLORATORY" / "parlay_181"
G = "26OCT04KCBUF"
PY = (f"KXNFLPASSYDS-{G}-KCPMAHOMES15-250", "yes")
RY = (f"KXNFLRECYDS-{G}-KCTKELCE87-60", "yes")
MIDS = {PY[0]: 0.5, RY[0]: 0.4}


def test_table_is_the_judged_table():
    links = json.loads((HERE / "links.json").read_text())
    judge = json.loads((HERE / "judge.json").read_text())
    hockey = json.loads((HERE.parent / "parlay_182" / "hockey.json").read_text())["pairs"]       # W182.5
    links, judge["pairs"] = {**links, **hockey}, {**judge["pairs"], **hockey}
    assert {"|".join(k) for k in P.LINKS} == set(links)
    for k, (rho, status, cents) in P.LINKS.items():
        key = "|".join(k)
        assert rho == pytest.approx(links[key]["rho"], abs=1e-4)
        assert cents == pytest.approx(links[key]["cents"], abs=0.01)
        hi = judge["pairs"][key]["hi"]
        assert status == ("accepted" if hi < 0 else "refused"), key


def test_accepted_pair_moves_with_its_sign():
    up = P.price([PY, RY], MIDS)
    assert up["status"] == "priced" and up["product"] == pytest.approx(0.2) and up["ours"] > 0.23
    no = P.price([PY, (RY[0], "no")], MIDS)                                  # a NO leg flips the link
    assert no["ours"] < no["product"] == pytest.approx(0.3)
    assert no["ours"] + up["ours"] == pytest.approx(0.5, abs=0.003)


def test_refusals():
    opp = (f"KXNFLTD-{G}-BUFJCOOK4-1", "yes")
    mine = (f"KXNFLTD-{G}-KCTKELCE87-1", "yes")
    r = P.price([opp, mine], {opp[0]: 0.5, mine[0]: 0.4})
    assert r["status"] == "refused" and r["ours"] is None and r["product"] == pytest.approx(0.2)
    assert r["pairs"] == {"nfl|TD|TD|opps": "refused"}
    assert P.price([PY, RY], {PY[0]: 0.5})["reason"] == "leg_has_no_quote"
    assert P.price([PY, (PY[0], "no")], MIDS)["reason"] == "same_market_twice"
    assert P.price([PY], MIDS)["reason"] == "not_two_to_four_legs"
    assert P.price([(f"KXNHLGOAL-{G}-BOSDPASTRNAK88-1", "yes"), PY], MIDS)["status"] == "refused"


def test_hockey_pairs_price_on_measured_links():          # W182.5
    ml = (f"KXNHLGAME-26DEC03MTLTOR-TOR", "yes")
    pts = ("KXNHLPTS-26DEC03MTLTOR-TORAMATTHEWS34-1", "yes")
    ast = ("KXNHLAST-26DEC03MTLTOR-TORAMATTHEWS34-1", "yes")
    r = P.price([ml, pts], {ml[0]: 0.5, pts[0]: 0.6})
    assert r["status"] == "priced" and r["pairs"] == {"nhl|ml|points|own": "accepted"} and r["ours"] > r["product"]
    assert P.price([ml, ast], {ml[0]: 0.5, ast[0]: 0.6})["status"] == "refused"             # assists were never tested


def test_three_legs_price_only_where_judged():            # W182.5
    ml = (f"KXNFLGAME-{G}-KC", "yes")
    td = (f"KXNFLTD-{G}-KCIPACHECO10-1", "yes")
    r = P.price([PY, RY, (f"KXNFLTD-{G}-BUFJCOOK4-1", "yes")], {**MIDS, f"KXNFLTD-{G}-BUFJCOOK4-1": 0.5})
    assert r["status"] == "refused"                                          # QB yards x opponent TD was never tested
    r = P.price([PY, td, ml], {PY[0]: 0.5, td[0]: 0.5, ml[0]: 0.6})
    assert r["status"] == "priced" and r["ours"] > r["product"]             # NFL, one game, all pairs accepted, a link of 1c or more
    four = [PY, RY, td, ml]
    assert P.price(four, {PY[0]: 0.5, RY[0]: 0.4, td[0]: 0.5, ml[0]: 0.6})["status"] != "priced"
    n = [(f"KXNBAPTS-26NOV25LALPHX-LALLJAMES23-{k}", "yes") for k in ("20",)]
    n += [("KXNBAPTS-26NOV25LALPHX-LALLDONCIC77-30", "yes"), ("KXNBAPTS-26NOV25LALPHX-LALAREAVES15-15", "yes")]
    r = P.price(n, {t: 0.5 for t, _ in n})
    assert r["status"] == "unproven" and r["reason"].startswith("three_or_four")          # NBA: no set met the rule


def test_proven_three_matches_the_judged_files():
    nfl_nba = json.loads((HERE.parent / "parlay_182" / "three.json").read_text())
    nhl = json.loads((HERE.parent / "parlay_182" / "hockey.json").read_text())["three"]
    got = {s: v["all"] if "all" in v else v for s, v in {**nfl_nba, "nhl": nhl}.items()}
    assert set(P.PROVEN_THREE) == {s for s, v in got.items() if v["status"] == "proven"}


def test_prot_reads_as_the_plain_pair_and_says_so():
    prot = (f"KXNFLRECYDSPROT-{G}-KCTKELCE87-60", "yes")
    r = P.price([PY, prot], {PY[0]: 0.5, prot[0]: 0.4})
    assert r["approx"] is True and r["ours"] == pytest.approx(P.price([PY, RY], MIDS)["ours"])


def test_games_apart_are_the_product():
    a, b = (f"KXNBATOTAL-{SUF}-215", "yes"), ("KXNBATOTAL-26NOV25LALPHX-220", "yes")
    r = P.price([a, b], {a[0]: 0.5, b[0]: 0.5})
    assert r["status"] == "priced" and r["ours"] == pytest.approx(0.25, abs=0.003)


def test_runner_switch_off_changes_nothing_and_on_adds_only_rule_key(monkeypatch):
    monkeypatch.delenv(PG.PAIR_SWITCH, raising=False)
    assert not PG.pair_enabled()
    (off,), s_off = run([combo(LEGS)])
    assert "pair_price" not in off["rule"] and "pair_price" not in s_off
    d = nba_draws()
    mids = {t: 0.5 for t, _ in GAME_ONLY}
    (on,), s_on = PG.run([combo(GAME_ONLY)], lambda gk: d, None, lambda gk: TIP, NOW, mids_for=lambda tickers, ts: mids)
    (base,), _ = run([combo(GAME_ONLY)])
    pp = on["rule"].pop("pair_price")
    assert json.dumps(on, sort_keys=True, default=str) == json.dumps(base, sort_keys=True, default=str)
    assert pp["price_asked"] == pytest.approx(0.10) and pp["status"] == "refused" and pp["product"] == pytest.approx(0.25)
    assert sum(s_on["pair_price"].values()) == 1


def test_archive_mids_needs_a_tight_two_sided_book(tmp_path):
    from test_w163_1_pot_of_gold import ROOT  # noqa: F401
    fn = PG.archive_mids(str(tmp_path))
    assert fn(["KXNBATOTAL-X-1"], "2026-11-24T22:00:00Z") == {}
