"""Who plays: each player's effect on points for, points against and possession length, from five-man possessions (ridge, older
games decayed), and what tonight's expected minutes change against the minutes the team ratings were built on.

Both sides are priced net: an absence the team has already played through is in the ratings and cancels."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg

from data import rd

HALF = 365.0          # days, the player effects' own memory
REFIT = 14
LAM_EFF, LAM_DUR = 2500.0, 2500.0   # possessions of shrinkage toward an average player
BASE_HL, CARRY = 45.0, .35          # the team ratings' own memory


def stints(root, dates):
    cols = ["game_id", "points", "start_seconds_remaining", "end_seconds_remaining", "count_as_possession"] + \
        [f"{s}_player_{i}" for s in ("off", "def") for i in range(1, 6)]
    p = rd(root, "possessions", cols)
    p["game_id"] = p.game_id.astype(str).str.zfill(10)
    p = p[p.game_id.isin(dates)]
    p["dur"] = (p.start_seconds_remaining - p.end_seconds_remaining).clip(0, 60)
    return p.dropna(subset=cols[5:]).copy()


class Effects:
    def __init__(self, root, g):
        dates = dict(zip(g.game_id, (g.date - g.date.min()).dt.days))
        p = stints(root, dates)
        ids = p[[f"{s}_player_{i}" for s in ("off", "def") for i in range(1, 6)]].values.astype(np.int64)
        self.ids = np.unique(ids)
        self.n = len(self.ids)
        col = np.searchsorted(self.ids, ids)
        p["day"] = p.game_id.map(dates)
        order = np.argsort(p.day.values, kind="stable")
        self.col, self.day = col[order], p.day.values[order]
        self.pts, self.dur = p.points.values[order].astype(float), p.dur.values[order].astype(float)

    def walk(self, days):
        """{day: (offence, defence, duration) per player index}, each fitted on possessions before that day."""
        n, m = self.n, len(self.col)
        A = sparse.csr_matrix((n * 2, n * 2))
        B = sparse.csr_matrix((n, n))
        a, b = np.zeros(n * 2), np.zeros(n)
        sw = sy = sd = 0.0
        done, last, fit_day, cur, out = 0, None, None, None, {}
        for t in days:
            if fit_day is None or t - fit_day >= REFIT:
                hi = np.searchsorted(self.day, t)
                if last is not None:
                    f = .5 ** ((t - last) / HALF)
                    A, B, a, b, sw, sy, sd = A * f, B * f, a * f, b * f, sw * f, sy * f, sd * f
                if hi > done:
                    k = slice(done, hi)
                    w = .5 ** ((t - self.day[k]) / HALF)
                    c, rows = self.col[k], np.repeat(np.arange(hi - done), 10)
                    cc = c.copy()
                    cc[:, 5:] += n
                    X = sparse.csr_matrix((np.ones(cc.size), (rows, cc.ravel())), shape=(hi - done, 2 * n))
                    Z = sparse.csr_matrix((np.ones(c.size), (rows, c.ravel())), shape=(hi - done, n))
                    A = A + (X.T @ sparse.diags(w) @ X)
                    B = B + (Z.T @ sparse.diags(w) @ Z)
                    sw, sy, sd = sw + w.sum(), sy + w @ self.pts[k], sd + w @ self.dur[k]
                    # targets are kept raw; the mean is taken out at solve time through the column sums
                    a += X.T @ (w * self.pts[k])
                    b += Z.T @ (w * self.dur[k])
                    done = hi
                last, fit_day = t, t
                if sw > 0:
                    my, md = sy / sw, sd / sw
                    ra = a - my * A.diagonal()
                    rb = b - md * B.diagonal()
                    x = cg(A + sparse.identity(2 * n) * LAM_EFF, ra, rtol=1e-6, maxiter=300)[0]
                    z = cg(B + sparse.identity(n) * LAM_DUR, rb, rtol=1e-6, maxiter=300)[0]
                    cur = (100 * x[:n], 100 * x[n:], z / md)
            if cur is not None:
                out[t] = cur
        return out


def deltas(g, eff, share, played_minutes):
    """Per team-game row of ``g``: (d_off, d_def, d_pace): five times the change in the share-weighted effect of tonight's
    expected lineup against the lineups behind this team's rating."""
    day = (g.date - g.date.min()).dt.days.values
    fits = eff.walk(np.unique(day))
    pos = {p: i for i, p in enumerate(eff.ids)}
    out = np.zeros((len(g), 3))
    hist = {}
    for j, r in enumerate(g.itertuples()):
        t, key = day[j], (r.game_id, r.team_tricode)
        h = hist.setdefault(r.team_tricode, [])
        tonight, cur = share.get(key), fits.get(t)
        if tonight and cur is not None and h:
            w = np.array([.5 ** ((t - d) / BASE_HL) * (1.0 if s == r.season else CARRY) for d, s, _ in h])
            w /= w.sum()
            diff = dict(tonight)
            for wi, (_, _, sh) in zip(w, h):
                for p, v in sh.items():
                    diff[p] = diff.get(p, 0.0) - wi * v
            for p, v in diff.items():
                i = pos.get(int(p))
                if i is not None:
                    out[j] += 5 * v * np.array([cur[0][i], cur[1][i], cur[2][i]])
        got = played_minutes.get(key)
        if got:
            s = sum(got.values())
            h.append((t, r.season, {p: m / s for p, m in got.items()}))
            del h[:-90]
    return out
