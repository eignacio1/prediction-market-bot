"""W132.4: NBA engine v4 (v3 + matchup class): training fence, frozen artifact, factor known answers, as-of parity, flag-off equivalence."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.nba_engine import engine_v3 as V3, engine_v4 as E4, live_v3 as L3, ratings as R

LG = dict(pace=99.0, r3=0.40, or3=0.40, p3=0.36, op3=0.36, p2=0.54, op2=0.54)


def _prof(**kw):
    return {**LG, **kw}


def _synth_tg():
    rng = np.random.default_rng(3)
    rows = []
    for season in (2025, 2026):
        t0 = pd.Timestamp(f"{season - 1}-10-25", tz="UTC")
        for team in (1, 2):
            for g in range(14):
                tip = t0 + pd.Timedelta(days=3 * g + team)
                r = dict(game_id=f"{season}-{team}-{g}", team_id=team, season=season, tip_earliest=tip, tip_latest=tip + pd.Timedelta(minutes=5),
                         side="home", pace=rng.normal(99, 2), ortg=rng.normal(112, 3), drtg=rng.normal(112, 3))
                for c in E4.SHOT_STATS:
                    r[c] = rng.normal(LG[c], 0.02)
                rows.append(r)
    return pd.DataFrame(rows)


def test_training_fence_raises_on_post_cutoff_rows():
    ok = pd.DataFrame(dict(season=[2025, 2026], tip_earliest=pd.to_datetime(["2025-12-01", "2026-04-13"])))
    E4.assert_training_frame(ok)
    with pytest.raises(ValueError, match="season"):
        E4.assert_training_frame(pd.DataFrame(dict(season=[2026, 2027], tip_earliest=pd.to_datetime(["2026-04-13", "2026-11-01"]))))
    with pytest.raises(ValueError, match="2026-06-30"):
        E4.assert_training_frame(pd.DataFrame(dict(season=[2026], tip_earliest=pd.to_datetime(["2026-07-01"]))))
    with pytest.raises(ValueError, match="2026-06-30"):   # tz-aware, as the store carries them
        E4.assert_training_frame(pd.DataFrame(dict(season=[2026], tip_earliest=pd.to_datetime(["2026-10-30 23:00"], utc=True))))


def test_training_frame_and_fit_refuse_forward_rows():
    tg = _synth_tg().assign(season=2027)
    with pytest.raises(ValueError):
        E4.training_frame(tg)
    bad = pd.DataFrame(dict(season=[2027], tip_earliest=pd.to_datetime(["2026-11-01"])))
    with pytest.raises(ValueError):
        E4.fit(bad, dict(sha256="x"))


def test_frozen_artifact_hash_pairing_and_training_window(tmp_path):
    v3 = L3.load_frozen()
    art = E4.load_frozen(L3.V4_FROZEN, v3)
    assert art["version"] == "v4-matchup-1" and art["base_v3_sha256"] == v3["sha256"]
    assert max(art["train_seasons"]) <= E4.TRAIN_MAX_SEASON
    assert pd.Timestamp(art["train_max_tip"]).tz_localize(None) <= E4.TRAIN_CUTOFF
    assert set(art["shift_margin"]) | set(art["shift_total"]) == set(E4.NAMES)
    bad = json.loads(L3.V4_FROZEN.read_text())
    bad["shift_margin"]["d_mix"] += 1.0
    f = tmp_path / "bad.json"
    f.write_text(json.dumps(bad, sort_keys=True, indent=1))
    with pytest.raises(ValueError, match="hash"):
        E4.load_frozen(f, v3)
    with pytest.raises(ValueError, match="different v3"):
        E4.load_frozen(L3.V4_FROZEN, dict(v3, sha256="0" * 64))


def test_matchup_known_answer_and_side_symmetry():
    h = _prof(r3=0.46, p3=0.38)
    a = _prof(or3=0.44, op3=0.40)
    x = E4.matchup_x(h, a, LG)
    vol3 = 0.5 * (h["r3"] + a["or3"])
    assert x["d_mix"] - x["s_mix"] == pytest.approx(-2 * E4._term(a, h, LG)[0])
    mh, ph, ih = E4._term(h, a, LG)
    assert mh == pytest.approx((0.46 - 0.40) * (0.44 - 0.40))
    assert ph == pytest.approx(vol3 * 3 * ((0.38 - 0.36) + (0.40 - 0.36)))
    assert ih == pytest.approx((1 - vol3) * 2 * 0.0)
    flip = E4.matchup_x(a, h, LG)                     # swap the sides: d_ flips sign, s_ is unchanged
    for f in E4.NAMES:
        assert flip[f] == pytest.approx(-x[f] if f.startswith("d_") else x[f])
    assert E4.matchup_x(_prof(), _prof(), LG) == {f: 0.0 for f in E4.NAMES}   # league-average teams move nothing


def test_profile_asof_equals_add_ratings_over_match_stats():
    tg = _synth_tg()
    hat = R.add_ratings(tg, k=E4.K, stats=E4.MATCH_STATS)
    row = hat[(hat["season"] == 2026) & (hat["team_id"] == 1)].sort_values("tip_earliest").iloc[7]
    got = E4.profile_asof(tg, 1, 2026, row["tip_earliest"])
    for c in E4.MATCH_STATS:
        assert got[c] == pytest.approx(row[c + "_hat"])
    assert got["n_prior"] == row["n_prior"]


def test_profile_uses_only_games_completed_before_the_tip():
    tg = _synth_tg()
    cut = tg[(tg.season == 2026) & (tg.team_id == 1)].sort_values("tip_earliest")["tip_earliest"].iloc[5]
    before = E4.profile_asof(tg, 1, 2026, cut)
    later = tg.copy()
    later.loc[(later.season == 2026) & (later.tip_earliest >= cut), list(E4.MATCH_STATS)] *= 10   # change the future
    assert E4.profile_asof(later, 1, 2026, cut) == before


def test_game_stats_needs_shot_columns():
    with pytest.raises(ValueError, match="shot-profile"):
        E4.game_stats(pd.DataFrame(dict(field_goals_attempted=[80.0])))


def test_v4_with_no_matchup_input_prices_exactly_v3():
    v3 = L3.load_frozen()
    p3, c3 = L3.build_model(v3)
    p4, c4 = E4.build_model(v3, E4.load_frozen(L3.V4_FROZEN, v3))
    x3 = dict(d_exp_missing=0.10, s_exp_missing=0.62, d_lineup_net=-0.3, s_lineup_net=0.2)
    assert V3.game_means(p4, c4, 111.0, 108.0, x3) == V3.game_means(p3, c3, 111.0, 108.0, x3)
    assert p4.platt == p3.platt and p4.sd_margin == p3.sd_margin and p4.hca == p3.hca


def test_flag_is_off_unless_exactly_on(monkeypatch):
    monkeypatch.delenv(L3.V4_FLAG, raising=False)
    assert L3.v4_enabled() is False
    for v in ("", "0", "off", "true", "1", "yes"):
        monkeypatch.setenv(L3.V4_FLAG, v)
        assert L3.v4_enabled() is False
    monkeypatch.setenv(L3.V4_FLAG, "ON")
    assert L3.v4_enabled() is True


def test_v4_code_path_is_only_reachable_behind_the_flag():
    """Static check of the flag-off claim: ``main`` reaches ``run(..., v4=True)`` only inside ``if v4_enabled():`` and ``run`` defaults v4=False."""
    src = Path(L3.__file__).read_text()
    assert "def run(" in src and "v4: bool = False" in src
    assert len(re.findall(r"v4=True", src)) == 1
    assert re.search(r"if v4_enabled\(\):[^\n]*\n\s+with attempt\(\"v4\", V4_OUT_DIR\):\n\s+print\(json\.dumps\(run\([^\n]*v4=True", src)
    assert L3.V4_OUT_DIR != L3.OUT_DIR
