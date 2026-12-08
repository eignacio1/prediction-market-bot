"""W151.5: engine_v4_pam inputs are point in time (shuffled / injected future rows change nothing), flag is OFF, v4 is untouched."""
import datetime as dt
import random

import numpy as np

from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.nba_engine import engine_v4_pam as VP
from prediction_market_bot.pam.schema import PamRecord

D0 = dt.datetime(2026, 1, 1, 0, 0)


def _rec(pid, arch, frm, rec):
    return PamRecord.from_dict({"record_id": f"r{pid}{frm}", "sport": "NBA", "player_id": str(pid), "tier": "mass",
                                "archetypes": [{"id": arch, "weight": 1.0}], "effective_from": frm, "recorded_at": rec,
                                "classified_by": {"kind": "model", "name": "t", "version": "1"}, "basis": {"seasons": ["2025-26"], "sources": ["t"], "text": "t"}, "id_map": {}})


def _world(future_arch="PRF-6"):
    L = "abcdefghi"
    nm = {f"pa {L[i]}x": str(i) for i in range(1, 7)}
    recs = [_rec(i, "PRF-1" if i <= 3 else "PRF-6", "2025-12-01", "2025-12-01") for i in range(1, 7)]
    recs.append(_rec(1, future_arch, "2026-03-01", "2026-03-01"))            # known only in March
    by = {10: [], 20: []}
    for g in range(6):                                                         # six finished games in January
        start = D0 + dt.timedelta(days=g)
        by[10].append((start, {str(i): (f"Pa {L[i]}x", 30.0) for i in (1, 2, 3)}))
        by[20].append((start, {str(i): (f"Pa {L[i]}x", 30.0) for i in (4, 5, 6)}))
    return by, ps.PamSplits(recs, ps.NBA_FAMILIES), nm


def test_future_rows_and_records_change_nothing():
    by, pam, nm = _world()
    row_ts, asof = dt.datetime(2026, 1, 20, 18), dt.date(2026, 1, 20)
    base = VP.game_x(by, pam, nm, 10, 20, row_ts, asof)
    assert base and base["d_pam_creator"] == 1.0 and base["d_pam_big"] == -1.0
    by2, pam2, _ = _world(future_arch="PRF-1")                                 # a different March record for player 1
    rnd = random.Random(0)
    for team in by2:                                                           # future games, shuffled, with other players
        for k in range(8):
            by2[team].append((dt.datetime(2026, 2, 1) + dt.timedelta(days=k), {str(rnd.randint(1, 6)): ("Pa ix", 48.0)}))
        rnd.shuffle(by2[team])
        by2[team].sort(key=lambda t: t[0])                                     # rotation() reads the store sorted, as _load does
    assert VP.game_x(by2, pam2, nm, 10, 20, row_ts, asof) == base


def test_game_started_inside_four_hours_is_not_known():
    by, pam, nm = _world()
    row_ts = dt.datetime(2026, 1, 20, 18)
    before = VP.rotation_ids(by, 10, row_ts, nm)
    by[10].append((row_ts - dt.timedelta(hours=1), {"6": ("Pa fx", 48.0)}))      # still in progress when the row was logged
    assert VP.rotation_ids(by, 10, row_ts, nm) == before


def test_missing_mix_means_no_shift():
    assert VP.pam_x(None, {"creator": .1, "wing": .1, "big": .1}) == {}
    assert VP.shift_means({"centers": {}, "shift_margin": {}, "shift_total": {}}, {}) == (0.0, 0.0)


def test_ridge_shrinks_and_noise_gets_small_shifts():
    rng = np.random.default_rng(0)
    n = 500
    cols = {f: rng.normal(0, .1, n) for f in VP.NAMES}
    y = rng.normal(0, 12, n)
    a = VP.fit_shifts(y, y, cols, 100.0)
    b = VP.fit_shifts(y, y, cols, 0.0)
    assert sum(abs(v) for v in a["shift_margin"].values()) < sum(abs(v) for v in b["shift_margin"].values())


def test_flag_off_by_default(monkeypatch):
    monkeypatch.delenv(VP.FLAG, raising=False)
    assert VP.enabled() is False
    monkeypatch.setenv(VP.FLAG, "1")
    assert VP.enabled() is True
