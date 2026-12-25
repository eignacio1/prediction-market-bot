"""W179.5: measured base-running, point-in-time team form, and the yardstick bar (W173.3's engine Brier)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine import team_form_mlb as tf

REFIT = Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "tree_refit_mlb"


def _pitch(ab, outs, event, score, post, on_1b=False, inning=1, top="Top"):
    return dict(game_pk=1, game_date="2025-04-01", at_bat_number=ab, pitch_number=1, inning=inning, inning_topbot=top,
                away_score=score, home_score=0, post_away_score=post, post_home_score=0, on_1b=on_1b, on_2b=False,
                on_3b=False, outs_when_up=outs, events=event)


def test_transition_runs_from_one_pa_start_to_the_next():
    p = pd.DataFrame([_pitch(1, 0, "single", 0, 0), _pitch(2, 0, "home_run", 0, 2, on_1b=True),
                      _pitch(3, 0, "strikeout", 2, 2)])
    t = tf.pa_transitions(p)
    assert t.runs.tolist() == [0, 2, 0]
    assert t.state.tolist() == [0, 3, 0]
    assert t.next_state.tolist() == [3, 0, tf.END]


def test_chain_game_has_a_winner_and_first_five_within_total():
    cls = np.array([0, 1, 2, 3, 4, 5, 6])
    states, classes = np.meshgrid(np.arange(24), cls, indexing="ij")
    states, classes = states.ravel(), classes.ravel()
    # every PA is an out, except a home run, which scores one and leaves the state
    hr = classes == 5
    nxt = np.where(hr, states, np.where(states % 3 == 2, tf.END, states + 1))
    t = pd.DataFrame({"state": states, "cls": classes, "next_state": nxt, "runs": hr.astype(int)})
    cum = tf.transition_cum(t)
    P = np.zeros((2, 2, 9, 7))
    P[..., 6], P[..., 5] = 0.9, 0.1
    r = tf.simulate_chain(P, np.array([22.0, 22.0]), cum, 500, seed=1)
    assert (r["home_runs"] != r["away_runs"]).all()
    assert (r["runs_f5"][:, 0] <= r["away_runs"]).all()


def test_rating_uses_only_earlier_dates():
    # 2024 sets the league reference for 2025 (the first season is centred on itself: warm-up, never judged)
    tg = pd.DataFrame({"team": "A", "game_date": pd.to_datetime(["2024-04-01", "2025-04-01", "2025-04-01", "2025-04-02"]),
                       "game_pk": [0, 1, 2, 3], "off": [0.30, 0.30, 0.40, 0.50], "def": 0.30})
    base = tf.moving_rating(tg).set_index("game_pk")
    assert base.r_off[1] == base.r_off[2]                 # a doubleheader's second game does not see the first
    changed = tf.moving_rating(tg.assign(off=[0.30, 0.30, 0.40, 0.90])).set_index("game_pk")
    assert changed.r_off[3] == base.r_off[3]              # its own game never enters


def test_starter_change_needs_starts_before_the_recent_window():
    pg = pd.DataFrame({"pitcher": 7, "started": True, "game_pk": range(1, 6),
                       "game_date": pd.date_range("2025-04-01", periods=5, freq="5D"),
                       "k": [2, 2, 2, 2, 9], "bf": 20, "fbv": 950.0, "fbn": 10})
    d = tf.starter_change(pg).set_index("game_pk")
    assert d.d_k[[1, 2, 3, 4]].eq(0).all()                # fewer than four earlier starts: no "before" to compare with
    assert d.d_k[5] == 0.0                                # game 5's own strikeouts are not in its row


def test_yardstick_reproduces_w173_3_brier():
    q = pd.read_csv(REFIT / "quotes.csv.gz")
    q = q[(q.hrs == 0) & (q.date > "2026-07-15")]
    shift = json.loads((REFIT / "fit_frozen.json").read_text())["correction"]
    for kind, family, want in (("total", "total", 0.2479), ("winner", "winner", 0.2429)):
        g = q[q.kind.str.startswith(kind)]
        p = g.p_raw.clip(0.001, 0.999)
        corrected = 1 / (1 + np.exp(-(np.log(p / (1 - p)) + shift[family]["shift"])))
        assert abs(((corrected - g.y) ** 2).mean() - want) < 0.001
