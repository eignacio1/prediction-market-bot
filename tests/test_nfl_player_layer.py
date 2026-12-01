"""W134.4 player layer: NB tail maths, conditional-on-game joint, correlation kept, flags, frozen hash, unpriced reasons."""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.nfl_engine import combo_price as CP
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine.board_v2 import Board

ROOT = Path(__file__).resolve().parents[1]
G = "26NOV29ATLMIN"


def art(enabled=True):
    st = {k: dict(coef=[0.0, 0.0, 0.0, 0.0], alpha=0.0, eps=1.0, enabled=enabled) for k in PL.STATS}
    # RECYDS: mu = exp(3 + 1.0*log(rate+eps)*0 + 1.5*log((own+3)/25)) -> rises steeply with own points
    st["RECYDS"] = dict(coef=[3.0, 0.0, 1.5, 0.0], alpha=0.2, eps=1.0, enabled=enabled)
    st["PASSYDS"] = dict(coef=[5.5, 0.0, 1.0, 0.0], alpha=0.1, eps=1.0, enabled=enabled)
    pri = {k: {"_all": 1.0} for k in PL.STATS}
    return {"priors": pri, "stats": st}


class FakeRoster:
    def __init__(self, recs): self.recs = recs
    def lookup(self, team, code):
        return self.recs.get((team, code), (None, "player_not_found")) if (team, code) not in self.recs else (self.recs[(team, code)], None)


def board():
    # home MIN margin m, total t: a high-scoring and a low-scoring game, equal weight
    m = np.array([3.0, 3.0, -3.0, -3.0]); t = np.array([60.0, 30.0, 60.0, 30.0]); p = np.array([0.25] * 4)
    return Board(m=m, t=t, p=p, ess=10.0)


def pricer(rec_rates=None):
    layer = PL.PlayerLayer(art())
    rec = dict(pid="x", n=10, last=(2026, 12), rates={k: 50.0 for k in PL.STATS})
    return PL.PlayerPricer(layer, FakeRoster({("MIN", "TJEFFERSON"): rec, ("ATL", "KPITTS"): rec, ("MIN", "SDARNOLD"): rec}))


def test_nb_sf_matches_scipy_and_poisson_limit():
    from scipy.stats import nbinom, poisson
    mu, alpha, k = 40.0, 0.3, 55
    r = 1 / alpha
    assert abs(float(PL.nb_sf(k, np.array(mu), alpha)) - nbinom.sf(k - 1, r, r / (r + mu))) < 1e-9
    assert abs(float(PL.nb_sf(3, np.array(2.0), 0.0)) - poisson.sf(2, 2.0)) < 1e-9
    assert float(PL.nb_sf(0, np.array(5.0), 0.3)) == 1.0


def test_parse_player_tail():
    assert PL.parse_player_tail("CARTMCMILLAN4", ("CAR", "TB")) == ("CAR", "TMCMILLAN", 4)
    assert PL.parse_player_tail("TBBIRVING7", ("CAR", "TB")) == ("TB", "BIRVING", 7)
    assert PL.parse_player_tail("XXYZ9", ("CAR", "TB")) is None
    assert PL.norm_code("T.McMillan") == "TMCMILLAN" and PL.norm_code("D.J. Moore") == "DJMOORE"


def test_player_leg_priced_given_game_draw_and_correlation_kept():
    b, pr = board(), pricer()
    leg = f"KXNFLRECYDS-{G}-MINTJEFFERSON18-100"
    r = CP.price_combo(b, "MIN", "ATL", [(leg, "yes")], players=pr, to_nfl=lambda c: c)
    assert r["p_all"] is not None and 0 < r["p_all"] < 1
    assert set(PL.PLAYER_FLAGS) <= set(r["flags"])
    # player leg + game total over 50: shootouts lift the player, so the joint exceeds the independent product
    r2 = CP.price_combo(b, "MIN", "ATL", [(leg, "yes"), (f"KXNFLTOTAL-{G}-50", "yes")], players=pr, to_nfl=lambda c: c)
    assert r2["lift"] > 1.05 and r2["p_all"] > r2["p_naive"]
    # YES + NO of the same leg partition the space
    rn = CP.price_combo(b, "MIN", "ATL", [(leg, "no")], players=pr, to_nfl=lambda c: c)
    assert abs(r["p_all"] + rn["p_all"] - 1.0) < 1e-9


def test_unknown_player_and_failed_gate_stay_unpriced_never_guessed():
    b = board()
    r = CP.price_combo(b, "MIN", "ATL", [(f"KXNFLRECYDS-{G}-MINZNOBODY1-50", "yes")], players=pricer(), to_nfl=lambda c: c)
    assert r["p_all"] is None and r["legs_unpriced"][0]["reason"] == "player_not_found"
    off = PL.PlayerPricer(PL.PlayerLayer(art(enabled=False)), FakeRoster({}))
    r = CP.price_combo(b, "MIN", "ATL", [(f"KXNFLRECYDS-{G}-MINTJEFFERSON18-50", "yes")], players=off, to_nfl=lambda c: c)
    assert r["legs_unpriced"][0]["reason"] == "player_stat_gate_failed_recyds"
    # PROT variants are never priced even with a layer
    r = CP.price_combo(b, "MIN", "ATL", [(f"KXNFLRECYDSPROT-{G}-MINTJEFFERSON18-50", "yes")], players=pricer(), to_nfl=lambda c: c)
    assert r["legs_unpriced"][0]["reason"] == "player_prop_prot_variant_not_drawn"
    # one unpriced leg means no p_all but the priced subset is still reported (an upper bound)
    r = CP.price_combo(b, "MIN", "ATL", [(f"KXNFLTOTAL-{G}-50", "yes"), (f"KXNFLRECYDS-{G}-MINZNOBODY1-50", "yes")], players=pricer(), to_nfl=lambda c: c)
    assert r["p_all"] is None and r["p_priced_subset"] == pytest.approx(0.5)


def test_frozen_artifact_hash_and_gate_recorded():
    layer = PL.load_frozen(ROOT / "models")
    assert layer.sha256 and set(layer.stats) == set(PL.STATS)
    for k, v in layer.art["stats"].items():          # every enabled stat passed its frozen gate; every disabled one failed it
        assert v["enabled"] == v["gate"]["passed"], k
        if v["enabled"]:
            assert v["gate"]["ece"] <= v["gate"]["ece_thr"] and abs(v["gate"]["mean_gap"]) <= v["gate"]["gap_thr"]


def test_hash_mismatch_refuses(tmp_path):
    for n in ("json", "sha256"):
        shutil.copy(ROOT / "models" / f"{PL.MODEL_ID}.{n}", tmp_path / f"{PL.MODEL_ID}.{n}")
    PL.load_frozen(tmp_path)
    p = tmp_path / f"{PL.MODEL_ID}.json"
    p.write_text(p.read_text() + " ")
    with pytest.raises(RuntimeError):
        PL.load_frozen(tmp_path)


def test_rates_are_point_in_time():
    rows = []
    for w, y in enumerate([10, 20, 30, 40, 500], start=1):
        rows.append(dict(player_id="p", season=2024, week=w, team="MIN", position_group="WR", player_name="T.Jefferson",
                         **{c: 0 for c in ("passing_yards", "passing_tds", "attempts", "completions", "passing_interceptions", "rushing_yards",
                                           "carries", "receptions", "rushing_tds", "receiving_tds")}, receiving_yards=y, code="TJEFFERSON"))
    d = pd.DataFrame(rows)
    out = PL.add_rates(d, {k: {"_all": 5.0} for k in PL.STATS})
    assert out["n_prior"].tolist() == [0, 1, 2, 3, 4]
    assert out["rate_RECYDS"].iloc[4] < 60 and out["rate_RECYDS"].iloc[0] == pytest.approx(5.0)   # the 500 never leaks into its own row


def test_yes_and_no_of_one_market_share_cache_without_leaking_side():
    b, pr = board(), pricer()
    t = f"KXNFLRECYDS-{G}-MINTJEFFERSON18-60"
    y = CP.price_combo(b, "MIN", "ATL", [(t, "yes")], players=pr, to_nfl=lambda c: c)["p_all"]
    n = CP.price_combo(b, "MIN", "ATL", [(t, "no")], players=pr, to_nfl=lambda c: c)["p_all"]
    y2 = CP.price_combo(b, "MIN", "ATL", [(t, "yes")], players=pr, to_nfl=lambda c: c)["p_all"]
    assert abs(y + n - 1.0) < 1e-9 and y == y2 and y != n
