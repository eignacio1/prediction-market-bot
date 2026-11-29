"""W132.3: H-DEPTH-PAM-5 scorer (synthetic rows only), point-in-time archetype lookup, classified/unclassified counts."""
import datetime as dt
import importlib.util
import json
import math
import random
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pam5_score", ROOT / "scripts" / "pam5_score.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

TABLE = {"stats": {s: {"cells": {"PRF-7|anchor": {"f": 0.9}, "PRF-7|none": {"f": 1.05}}, "arch_only": {"PRF-7": {"f": 1.02}}}
                   for s in S.STATS}}


def _rows(n_games, edge, rng, stats=S.STATS):
    """edge>0: the cross probability is closer to the truth than S's; edge<0 the reverse; 0 identical."""
    rows = []
    for g in range(n_games):
        for st in stats:
            q = rng.uniform(0.2, 0.8)
            y = 1 if rng.random() < q else 0
            p_s = min(max(q + rng.uniform(-0.1, 0.1), 0.02), 0.98)
            p_c = min(max(p_s + edge * (q - p_s), 0.02), 0.98)
            rows.append(dict(game_id=f"g{g}", stat=st, y=y, p_s=p_s, p_cross=p_c, player_arch="PRF-7", opp_anchor="none"))
    return rows


def test_table_sha_checked_at_load(tmp_path):
    assert S.load_table()["version"] == "pam5-factors-w131.4-v1"           # the committed frozen file passes
    bad = tmp_path / "f.json"
    bad.write_text(json.dumps({"stats": {}}))
    with pytest.raises(ValueError, match="refusing to score"):
        S.load_table(bad)


def test_factor_fallback_cell_arch_one():
    assert S.factor_for(TABLE, "points", "PRF-7", "anchor") == 0.9
    assert S.factor_for(TABLE, "points", "PRF-7", "none") == 1.05
    assert S.factor_for({"stats": {"points": {"cells": {}, "arch_only": {"PRF-7": {"f": 1.02}}}}}, "points", "PRF-7", "anchor") == 1.02
    assert S.factor_for(TABLE, "points", "unclassified", "none") == 1.0


def test_row_d_sign_and_known_answer():
    assert S.row_d(0.5, 0.5, 1) == 0.0
    assert S.row_d(0.4, 0.6, 1) == pytest.approx(math.log(0.6 / 0.4))     # cross closer to a YES: positive
    assert S.row_d(0.4, 0.6, 0) < 0


def test_score_rows_prices_with_the_hook_and_drops_unpriceable():
    seen = []
    def cp(row, f):
        seen.append(f)
        return None if row["game_id"] == "bad" else 0.5
    rows = [dict(game_id="a", stat="points", y=1, p_s=0.4, player_arch="PRF-7", opp_anchor="anchor"),
            dict(game_id="bad", stat="points", y=1, p_s=0.4, player_arch="PRF-7", opp_anchor="anchor")]
    out = S.score_rows(rows, TABLE, cp)
    assert len(out) == 1 and seen == [0.9, 0.9] and out[0]["d"] == pytest.approx(S.row_d(0.4, 0.5, 1))


def test_refuses_below_judged_n():
    sc = S.score_rows(_rows(50, 0.9, random.Random(1)), TABLE)
    r = S.judge(sc)
    assert r["verdict"] == "NOT JUDGED" and r["n_games"] == 50 and "1100" in r["reason"]


def test_decision_rule_is_prereg_s5():
    assert S.decide(0.001, 0.0002, 4) == "SUPPORTED"
    assert S.decide(0.001, 0.0002, 3) == "SUPPORTED"
    assert S.decide(0.001, 0.0002, 2) == "NOT SUPPORTED"      # interval above zero but < 3 of 4 stats
    assert S.decide(0.0, 0.0, 4) == "NOT SUPPORTED"
    assert S.decide(-0.001, -0.002, 4) == "NOT SUPPORTED"
    assert S.decide(0.001, -0.0002, 4) == "UNDERPOWERED"


def test_judge_supported_on_a_synthetic_gain():
    sc = S.score_rows(_rows(120, 0.5, random.Random(2)), TABLE)
    r = S.judge(sc, min_games=100)
    assert r["verdict"] == "SUPPORTED" and r["D"] > 0 and r["ci90"][0] > 0 and r["stats_positive"] == 4
    assert r["brier_cross"] < r["brier_s"]


def test_judge_not_supported_on_a_synthetic_loss():
    sc = S.score_rows(_rows(120, -0.5, random.Random(3)), TABLE)
    r = S.judge(sc, min_games=100)
    assert r["verdict"] == "NOT SUPPORTED" and r["D"] < 0


def test_judge_identical_probabilities_is_not_supported_d_zero():
    sc = S.score_rows(_rows(120, 0.0, random.Random(4)), TABLE)
    r = S.judge(sc, min_games=100)
    assert r["D"] == 0 and r["verdict"] == "NOT SUPPORTED"


def test_two_of_four_stats_positive_is_not_supported_even_with_a_pooled_gain():
    rng = random.Random(5)
    good = _rows(120, 0.9, rng, stats=("points", "rebounds"))
    flat = _rows(120, -0.01, rng, stats=("assists", "threes"))
    r = S.judge(S.score_rows(good + flat, TABLE), min_games=100)
    assert r["stats_positive"] == 2 and r["verdict"] == "NOT SUPPORTED"


def test_secondary_reports_present_and_bootstrap_is_seeded():
    sc = S.score_rows(_rows(110, 0.4, random.Random(6)), TABLE)
    r1, r2 = S.judge(sc, min_games=100), S.judge(sc, min_games=100)
    assert r1["ci90"] == r2["ci90"] and S.BOOT_SEED == 20261125 and S.BOOT_B == 2000
    assert set(r1["per_stat"]) == set(S.STATS) and "bh_q10" in r1["per_stat"]["points"]
    assert r1["rebounds_only_d"] == r1["per_stat"]["rebounds"]["d"] and "points|PRF-7|none" in r1["by_cell"]


def test_judged_n_matches_prereg():
    prereg = (ROOT / "12_EXPLORATORY" / "pam_archetype" / "PREREG.md").read_text()
    assert S.JUDGED_N_GAMES == 1100 and "judged n = 1,100 games" in prereg and S.FROZEN_SHA256 in prereg


# ---- point-in-time archetype lookup + counted unclassified ------------------------------------------------------
def _store(tmp_path):
    from prediction_market_bot.pam.schema import ArchetypeWeight, Basis, Classifier, PamRecord
    from prediction_market_bot.pam.store import PamStore
    st = PamStore(tmp_path)
    def rec(d, until, arch):
        day = dt.date.fromisoformat(d)
        return PamRecord(record_id=f"t:{d}:7", sport="nba", player_id="7", archetypes=(ArchetypeWeight(arch, 1.0),), tier="mass",
                         classified_by=Classifier(kind="model", name="mass", version="t"), effective_from=day,
                         effective_until=dt.date.fromisoformat(until) if until else None, recorded_at=day, confidence=0.5,
                         basis=Basis(seasons=("2025-26",), sources=("t",), text="t"), taxonomy_version="t")
    return st, [rec("2026-01-01", "2026-02-01", "PRF-1"), rec("2026-02-01", None, "PRF-9")]


def test_lookup_reads_only_records_known_by_the_game_date(tmp_path):
    from prediction_market_bot.pregame_shadow import nba_engine_props_archetype_forecaster as AR
    st, recs = _store(tmp_path)
    st.append(recs)
    counts = {}
    lk = AR.make_pit_lookup(tmp_path, {"jane doe": "7"}, lambda n: n.lower(), counts)
    assert lk("Jane Doe", "X", "2026-01-15") == ("PRF-1", 1.0)     # the Feb snapshot (a later one) is invisible
    assert lk("Jane Doe", "X", "2026-02-01") == ("PRF-9", 1.0)
    assert lk("Jane Doe", "X", "2027-01-10") == ("PRF-9", 1.0)     # open-ended last snapshot still in force
    assert lk("Jane Doe", "X", "2025-12-31") == (None, 0.0)        # before any record: unclassified, never a later snapshot
    assert counts == {"classified": 3, "unclassified_no_record": 1}


def test_unclassified_players_are_counted_not_defaulted(tmp_path):
    from prediction_market_bot.pregame_shadow import nba_engine_props_archetype_forecaster as AR
    st, recs = _store(tmp_path)
    st.append(recs)
    counts = {}
    lk = AR.make_pit_lookup(tmp_path, {"jane doe": "7"}, lambda n: n.lower(), counts)
    assert lk("Rookie Nobody", "X", "2026-03-01") == (None, 0.0)
    assert counts == {"unclassified_no_name": 1}
    class D:
        lookup = staticmethod(lk)
        row_counts = {"player_classified": 0, "player_unclassified": 0}
        def roster(self, t, d): return []
    f = AR.NBAEnginePropsArchetype.cell
    p = {"team": "HOM", "home": "HOM", "away": "OPP", "game_date": "2026-03-01"}
    assert f(D(), p, "Rookie Nobody")[0] == ("player_arch", "unclassified", 0.0)
    assert f(D(), p, "Jane Doe")[0][1] == "PRF-9"
    assert D.row_counts == {"player_classified": 1, "player_unclassified": 1}


def test_shipped_records_cover_2025_26_and_are_not_gitignored():
    import subprocess
    rec = ROOT / "qualitative_data" / "pam_pit" / "nba" / "records.jsonl"
    assert rec.exists() and rec.stat().st_size < 5_000_000
    first = json.loads(rec.read_text().splitlines()[0])
    assert first["tier"] == "mass" and first["sport"] == "nba"
    assert subprocess.run(["git", "check-ignore", "-q", str(rec)], cwd=ROOT).returncode == 1   # 1 = not ignored
