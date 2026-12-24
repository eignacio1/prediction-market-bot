"""W176.2 - play the rest of an NBA game from any score and clock, and split a pre-game final into halves and quarters.

The segment table (``12_EXPLORATORY/nba_rest_of_game/segment_table.json``, fitted 2022-23..2024-25 by ``fit.py``) holds, per block
of regulation: the share of the scoring, the pull of the current margin and total surprise, and the spread of each block's margin and
total. The last two blocks (from 6:00 and 2:00) are resampled from games with a similar margin, which carries fouling and benches.
Halves and quarters exclude overtime. Team scores only, unless the caller passes ``path`` (W177.5, ``floor_path.py``): the points the
players on the floor add over each stretch of the time left, relative to the rotation the pre-game means already assume.

At tip the board keeps the engine's own final draws and calls ``periods_from_final``, so switching periods on moves no full-game price.
"""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

import numpy as np

from prediction_market_bot.board_draws.contract import GameDraws

MODEL_ID = "nba_rest_of_game_w176_2"
DEFAULT_TABLE = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nba_rest_of_game" / "segment_table.json"
BLOCKS = ((2880, 2160), (2160, 1440), (1440, 720), (720, 360), (360, 120), (120, 0))     # seconds of regulation left
LATE = {360: (6, 15), 120: (1, 4, 9)}                                                    # lower edges of the |margin| buckets
MAX_OT = 12


@lru_cache(maxsize=4)
def load_table(path: str = str(DEFAULT_TABLE)) -> dict:
    return json.loads(Path(path).read_text())  # ledger-read-ok: the static fit table (~100 kB)


def table_id(table: dict) -> str:
    return hashlib.sha256(json.dumps(table, sort_keys=True).encode()).hexdigest()[:16]


def bucket(start: int, margin: np.ndarray) -> np.ndarray:
    return np.searchsorted(LATE[start], np.abs(margin), side="right")


def _elapsed_share(shares, seconds_left: float) -> float:
    return float(sum(w * np.clip((s - seconds_left) / (s - e), 0.0, 1.0) for w, (s, e) in zip(shares, BLOCKS)))


def _round(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    return np.floor(x + rng.random(x.shape))            # unbiased integer points


def _regulation(table, m, t, home, away, seconds_left, n, seed, k_m=1.0, k_t=1.0, state_late=True, path=None):
    """Regulation scores at the end and at each quarter break still ahead: (h, a, {seconds_left_mark: (h, a)})."""
    rng = np.random.default_rng(seed)
    h, a = np.full(n, float(home)), np.full(n, float(away))
    marks = {seconds_left: (h.copy(), a.copy())}
    blocks = table["blocks"]
    w, u = [b["w"] for b in blocks], [b["u"] for b in blocks]
    for b, (start, end) in zip(blocks, BLOCKS):
        if end >= seconds_left:
            continue
        now = min(start, seconds_left)
        f = (now - end) / (start - end)
        x, s = h - a, h + a
        if start in LATE and state_late:
            dm, dt = np.empty(n), np.empty(n)
            which = bucket(start, x)
            sign = np.where(x == 0, rng.choice((-1.0, 1.0), n), np.sign(x))
            for i, pool in enumerate(b["pools"]):
                idx = np.flatnonzero(which == i)
                if idx.size == 0:
                    continue
                pick = rng.integers(0, len(pool["lead"]), idx.size)
                dm[idx] = sign[idx] * np.asarray(pool["lead"])[pick] * np.sqrt(f)
                dt[idx] = np.asarray(pool["total"])[pick] * np.sqrt(f)
        else:
            cov = np.array([[b["var_m"] * k_m ** 2, b["cov"] * k_m * k_t], [b["cov"] * k_m * k_t, b["var_t"] * k_t ** 2]])
            z = rng.multivariate_normal((0.0, 0.0), cov * f, n, method="cholesky" if k_m and k_t else "eigh")   # k = 0: no spread
            dm = b["beta"] * f * (x - _elapsed_share(w, now) * m) + z[:, 0]
            dt = b["gamma"] * f * (s - _elapsed_share(u, now) * t) + z[:, 1]
        dm, dt = dm + b["w"] * f * m, dt + b["u"] * f * t
        if path is not None:                            # expected floor value in this stretch (nba_engine/floor_path.py)
            pm, pt = path.add(now, end)
            dm, dt = dm + pm, dt + pt
        h = h + np.maximum(_round((dt + dm) / 2.0, rng), 0.0)
        a = a + np.maximum(_round((dt - dm) / 2.0, rng), 0.0)
        marks[end] = (h.copy(), a.copy())
    return h, a, marks


def _overtime(table, h, a, seed):
    rng = np.random.default_rng(seed)
    pool = np.asarray(table["ot"], dtype=float)
    h, a = h.copy(), a.copy()
    for _ in range(MAX_OT):
        idx = np.flatnonzero(h == a)
        if idx.size == 0:
            return h, a
        pick = pool[rng.integers(0, len(pool), idx.size)]
        swap = rng.random(idx.size) < 0.5                                   # overtime is symmetric between the two sides
        h[idx] += np.where(swap, pick[:, 1], pick[:, 0])
        a[idx] += np.where(swap, pick[:, 0], pick[:, 1])
    idx = np.flatnonzero(h == a)
    h[idx] += 1.0
    return h, a


def _scales(table, sd_margin: float, sd_total: float, state_late: bool) -> tuple:
    """(k_m, k_t, c_m, off_t) that make a game from tip match the engine. k scales the early blocks' spread to the pre-game SDs (late
    pools are kept as measured). The late pools hand points back to the trailer, which leaves a favourite's mean margin about 8% short
    of the pre-game mean and the total under a point short; c_m and off_t put both back."""
    t = table["mean_total"]
    t_reg = t - table["p_ot"] * table["ot_points"]

    def sim(m, k_m, k_t):
        h, a, _ = _regulation(table, m, t_reg, 0, 0, 2880, 40000, 17, k_m, k_t, state_late)
        h, a = _overtime(table, h, a, 18)
        return h - a, h + a

    var = [tuple(np.var(x) for x in sim(0.0, k, k)) for k in (0.0, 1.0)]
    k_m, k_t = (float(np.sqrt(max((target ** 2 - var[0][i]) / (var[1][i] - var[0][i]), 0.0)))
                for i, target in enumerate((sd_margin, sd_total)))
    hi, lo = sim(8.0, k_m, k_t), sim(-8.0, k_m, k_t)                             # same random numbers: the difference is all signal
    c_m = 16.0 / float(hi[0].mean() - lo[0].mean())
    off_t = t - float(hi[1].mean() + lo[1].mean()) / 2.0
    return k_m, k_t, c_m, off_t


def draw_rest(table: dict, margin_mean: float, total_mean: float, home_score: int, away_score: int, seconds_left: float, *,
              n: int = 20000, seed: int = 0, sd_margin: Optional[float] = None, sd_total: Optional[float] = None,
              state_late: bool = True, game_id: str = "", as_of: str = "", path=None) -> GameDraws:
    """Draw the rest of one game. ``margin_mean`` / ``total_mean`` are the PRE-GAME means (home minus away, both teams).

    ``seconds_left`` is regulation time left (2880 = tip, 1440 = half). With ``sd_margin`` and ``sd_total`` the spread is scaled to the
    engine's pre-game SDs and means (the engine-matching mode); without them it is the model as measured in the fit seasons, which
    is what RESULT_W176_2 scores. ``periods`` holds every half or quarter whose
    start score is known: the ones not yet started, and 1H up to the half. A score tied at 0:00 goes to overtime."""
    if not 0 <= seconds_left <= 2880:
        raise ValueError("seconds_left is regulation time left, 0..2880")
    k_m, k_t, c_m, off_t = 1.0, 1.0, 1.0, 0.0
    if sd_margin is not None and sd_total is not None:
        k_m, k_t, c_m, off_t = _scales(table, sd_margin, sd_total, state_late)
    # regulation is scored a little under the full-game total: overtime adds the rest
    t_reg = total_mean + off_t - table["p_ot"] * table["ot_points"]
    h, a, marks = _regulation(table, margin_mean * c_m, t_reg, home_score, away_score, seconds_left, n, seed, k_m, k_t, state_late, path)
    periods = {}
    zero = (np.zeros(n), np.zeros(n))

    def span(label, start, end):
        if seconds_left >= start:
            lo = zero if start == 2880 else marks[start]
            periods[label] = (marks[end][0] - lo[0], marks[end][1] - lo[1])

    for label, start, end in (("1Q", 2880, 2160), ("2Q", 2160, 1440), ("3Q", 1440, 720), ("4Q", 720, 0), ("2H", 1440, 0)):
        span(label, start, end)
    if seconds_left >= 1440:
        periods["1H"] = marks[1440]
    fh, fa = _overtime(table, h, a, seed + 1)
    return GameDraws(fh, fa, {}, periods, seed, MODEL_ID, "nba", game_id, as_of,
                     {"state": f"{home_score}-{away_score} with {seconds_left:g}s", "mean_margin_total": f"{margin_mean} / {total_mean}"})


def periods_from_final(table: dict, home_reg: np.ndarray, away_reg: np.ndarray, margin_mean: float, total_mean: float, *,
                       seed: int = 0) -> dict:
    """Split each draw's REGULATION score into quarters and halves (Gaussian bridge: quarter parts conditional on the final).

    The sums are exact on every draw, so a first half and a full game in one combo are correlated by construction."""
    rng = np.random.default_rng(seed)
    home_reg, away_reg = np.asarray(home_reg, float), np.asarray(away_reg, float)
    n = home_reg.size
    parts = []
    for key, share, var, final, mean in (("m", "w", "var_m", home_reg - away_reg, margin_mean),
                                         ("t", "u", "var_t", home_reg + away_reg, total_mean - table["p_ot"] * table["ot_points"])):
        b = table["blocks"]
        groups = ((0,), (1,), (2,), (3, 4, 5))
        mu = np.array([sum(b[i][share] for i in g) * mean for g in groups])
        v = np.array([sum(b[i][var] for i in g) for g in groups])
        z = rng.standard_normal((n, 4)) * np.sqrt(v)
        parts.append(mu + z + np.outer(final - mu.sum() - z.sum(axis=1), v / v.sum()))
    qm, qt = parts
    cum = []
    for total_q, final in (((qt + qm) / 2.0, home_reg), ((qt - qm) / 2.0, away_reg)):
        c = np.floor(np.cumsum(total_q, axis=1)[:, :3] + rng.random((n, 1)))
        c = np.maximum.accumulate(np.clip(c, 0.0, final[:, None]), axis=1)
        cum.append(np.column_stack([np.zeros(n), c, final]))
    ch, ca = cum
    periods = {f"{i + 1}Q": (ch[:, i + 1] - ch[:, i], ca[:, i + 1] - ca[:, i]) for i in range(4)}
    periods["1H"] = (ch[:, 2], ca[:, 2])
    periods["2H"] = (ch[:, 4] - ch[:, 2], ca[:, 4] - ca[:, 2])
    return periods
