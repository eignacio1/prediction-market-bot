"""NFL player layer on the board_v3 draws (W160.5): player stat arrays on the SAME draw index as v3's home / away scores.

board_v2's layer (``player_layer.PlayerPricer``) prices a player leg ANALYTICALLY, given each board support point, as a NegBin on
(own pts, opp pts): the player's draw is never in the same array as the game's. Here the v3 simulation itself carries the players.
Each scrimmage play in ``board_v3._simulate_chunk`` is observed by a ``PlayerTap`` (a read-only hook with its OWN rng, so v3's scores
are byte-identical with and without it, tested):
  * a pass attempt (a dropback that is not a sack) is thrown by the team's starting QB: PASSATT, PASSCOMP, PASSYDS, PASSTDS, PASSINT;
  * its target is drawn from the team's target shares (nflverse reception rate per game, shrunk and recency-weighted, point in time);
    a completion credits that receiver REC and the play's yards RECYDS (RECTD on a touchdown);
  * a run goes to a rusher drawn from the carry shares: RSHATT, RSHYDS, rushing TD.
Yards and touchdowns are the simulated play's own, so team passing yards = QB yards = sum of receiver yards (incl. the "other" bucket),
exactly (tested), and a shootout, a blowout (run-heavy late), wind or a pressure matchup move every player together because they move the
plays. Anytime TD = rush TD + receiving TD; RRYDS = rush + receiving yards.

NOT in the draw (flags on every price): ``receiver_depth_unmodelled`` (every receiver draws yards from the same completion bank, so a deep
threat and a slot receiver have the same yards per catch), ``target_share_not_matchup_specific`` (shares come from the player's own
history, not from the defender), ``qb_only_passer`` (the starting QB throws every pass; a mid-game QB change is a 0 here),
``availability_unchecked`` (no injury / snap data until the QB-availability slice; a player who sits is a 0 in life and a miss here),
``overtime_player_stats_unmodelled`` (v3 resolves overtime as a coin; no player stat is credited in it), ``kicking_and_returns_unmodelled``.
Frozen gates: NONE yet. board_v2's v1 layer gated each stat on a 2025 holdout; this layer has not been gated against actuals (the draws
of a past game need its forecast weather and matchup crosses, not stored), so every stat here is shadow-only until a PREREG scores it.

Memory: per chunk of 5,000 draws the tap holds ~80 int32 rows (~1.6 MB); the whole slate game at n = 20,000 is ~6.4 MB of player arrays.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine import player_usage as PU

K_REC = 5            # top receivers tracked per team
K_RUSH = 3           # top rushers tracked per team (union with the receivers: at most K_SLOTS players, plus an "other" bucket)
K_SLOTS = K_REC + K_RUSH
# League mean per team-game, nflverse regular seasons 2019-2024, 3,198 team-games (receptions == completions). The share denominator: a
# player's share of the team = his own shrunk rate / this. (The first cut divided by the sum of every eligible player's shrunk rate;
# those rates are pulled toward a position prior, so the sum overshoots and every tracked player came out 25-35% low against board_v2's
# layer in 12_EXPLORATORY/nfl_player_v3/COMPARE_V2.md. Dividing by the league mean keeps a player's mean at his own rate in an average game.)
TEAM_GAME_MEAN = {"REC": 21.967, "RSHATT": 26.809}
TAP_SEED_OFFSET = 7919   # the tap's rng stream is seed + this: independent of v3's own uniforms and of its overtime stream (seed + 1)
LINK_SEED_OFFSET = 1823
LINKS_SWITCH = "PM_NFL_LINKS"
LINK_KAPPA = (20.0, 10.0)              # (targets, carries); chosen on 2021-23, see 12_EXPLORATORY/nfl_182

PLAYER_FLAGS = ("receiver_depth_unmodelled", "target_share_not_matchup_specific", "qb_only_passer", "availability_unchecked",
                "overtime_player_stats_unmodelled", "kicking_and_returns_unmodelled", "not_gated_against_actuals")


# ---------------------------------------------------------------- team slots from the point-in-time Roster
MIN_SHARE = 0.01     # a stat line (REC / RSHATT) is emitted for a player only when his share of the team's receptions / carries is at least this


@dataclass
class TeamSlots:
    """``players``: the union of the top K_REC receivers and top K_RUSH rushers (<= K_SLOTS), each with BOTH shares, so RRYDS and TD are
    complete (a back's receiving yards are never missing from his rush+rec line). Slot j of the tap arrays is ``players[j]``; slot K_SLOTS
    (the last) is "everyone else"."""
    team: str
    qb: Optional[dict] = None                  # {pid, code, rates}
    players: list = field(default_factory=list)   # {pid, code, rec, rush}: shares of team receptions / carries
    rec_other: float = 1.0
    rush_other: float = 1.0
    # W179.6, only with PM_NFL_PLAYER_USAGE on: (gain bin edges, cumulative slot shares per bin). None = one share for every gain.
    rec_yards: Optional[tuple] = None
    rush_yards: Optional[tuple] = None

    def cdf(self, kind: str) -> np.ndarray:
        """Cumulative shares over [slot 0 .. K_SLOTS-1, other] (padded slots have share 0), ending at exactly 1.0."""
        sh = [p[kind] for p in self.players] + [0.0] * (K_SLOTS - len(self.players))
        c = np.cumsum(sh + [self.rec_other if kind == "rec" else self.rush_other])
        return c / c[-1]


def eligible(roster: "PL.Roster", nfl_team: str) -> list:
    """Players of ``nfl_team`` the layer would price (same rules as Roster.lookup: unique code, >= MIN_PRIOR games, active recently)."""
    out = []
    for (team, code), recs in roster.by_key.items():
        if team != nfl_team or len(recs) != 1:
            continue
        r = recs[0]
        if r["n"] < PL.MIN_PRIOR or roster.now_idx - (r["last"][0] * 18 + r["last"][1]) > PL.MAX_WEEKS_STALE:
            continue
        out.append(dict(pid=r["pid"], code=code, rates=r["rates"]))
    return out


def volume_factor(volume: Optional[dict], margin: float, total: float) -> float:
    """W180.3: how many more (or fewer) catches this team makes than the game gives an average team at this spread and total. 1.0 when
    either side of the ratio is missing. The receiver shares are scaled by it; "everyone else" takes the difference."""
    from prediction_market_bot.nfl_engine import board_v3 as B3
    c = B3.sim_completions() if B3.nfl_sim_v4_on() else None      # part of the W180.3 switch: off leaves the shares alone
    if not volume or c is None:
        return 1.0
    sim = c[0] + c[1] * margin + c[2] * total
    return float(min(max(PU.expected_catches(volume, margin, total) / sim, 0.8), 1.2)) if sim > 0 else 1.0


def team_slots(roster: "PL.Roster", nfl_team: str, game: Optional[tuple] = None) -> TeamSlots:
    """Starting QB = highest pass-attempt rate; tracked players = top K_REC by reception rate union top K_RUSH by carry rate; a player's
    share is his shrunk rate over the league team-game mean (TEAM_GAME_MEAN); "other" is what is left. Shares above 0.97 in total are
    scaled to 0.97."""
    el = eligible(roster, nfl_team)
    info = None
    if PU.enabled():          # W179.6: the weekly usage table changes the RATES, before any share is computed
        el, info = PU.adjust_rates(el, nfl_team, roster.now_idx, getattr(roster, "out", set()), TEAM_GAME_MEAN)
    ts = TeamSlots(team=nfl_team)
    if not el:
        return ts
    qb = max(el, key=lambda x: x["rates"]["PASSATT"])
    if qb["rates"]["PASSATT"] >= 5.0:
        ts.qb = qb
    chosen = {}
    for stat, k in (("REC", K_REC), ("RSHATT", K_RUSH)):
        for x in sorted(el, key=lambda x: -x["rates"][stat])[:k]:
            if x["rates"][stat] > 0:
                chosen[x["pid"]] = x
    ts.players = [dict(pid=x["pid"], code=x["code"], rec=max(x["rates"]["REC"], 0.0) / TEAM_GAME_MEAN["REC"],
                       rush=max(x["rates"]["RSHATT"], 0.0) / TEAM_GAME_MEAN["RSHATT"]) for x in chosen.values()]
    if info and game is not None:          # game = (this team's spread, home-favoured positive for the home side; the total)
        k = volume_factor(info.get("volume"), *game)
        for p in ts.players:
            p["rec"] *= k
    for kind in ("rec", "rush"):
        tracked = sum(p[kind] for p in ts.players)
        if tracked > 0.97:
            for p in ts.players:
                p[kind] *= 0.97 / tracked
        other = max(1.0 - sum(p[kind] for p in ts.players), 0.03)
        if kind == "rec":
            ts.rec_other = other
        else:
            ts.rush_other = other
    if info:
        by_pid = {x["pid"]: x for x in el}
        ts.rec_yards = _yard_cdfs(ts, "rec", "ypr", by_pid, info["yards"]["rec"])
        ts.rush_yards = _yard_cdfs(ts, "rush", "ypc", by_pid, info["yards"]["rush"])
    return ts


def _yard_cdfs(ts: TeamSlots, kind: str, field_: str, by_pid: dict, dist: dict) -> tuple:
    pad = K_SLOTS - len(ts.players)
    share = [p[kind] for p in ts.players] + [0.0] * pad + [ts.rec_other if kind == "rec" else ts.rush_other]
    want = [by_pid[p["pid"]].get(field_) for p in ts.players] + [None] * (pad + 1)
    rows = np.cumsum(np.array(PU.yard_tilts(share, want, dist["mids"], dist["probs"])), axis=1)
    return np.array(dist["edges"]), rows / rows[:, -1:]


# ---------------------------------------------------------------- the tap
class PlayerTap:
    """Observes every step of one chunk of ``n`` draws; accumulates team and player counters indexed [side, slot, draw]."""

    TEAM = ("att", "cmp", "pyds", "ptd", "int", "ratt", "ryds", "rtd")

    def __init__(self, n: int, slots: tuple, seed: int, offset: int, kappa: Optional[tuple] = None):
        self.n = n
        self.cdf = [(s.cdf("rec"), s.cdf("rush")) for s in slots]
        self.by_yards = [(s.rec_yards, s.rush_yards) for s in slots]
        # one rng per chunk, keyed on (seed, first draw index): a chunk's stream does not depend on chunk size elsewhere
        self.rng = np.random.default_rng([seed + TAP_SEED_OFFSET, offset])
        # W182.3: per-draw share multipliers, a game's own split of the targets / carries (Dirichlet around the slot shares).
        # Its own stream, so the uniforms above are the same with and without it. None = today's fixed shares.
        self.mult = None
        if kappa is not None:
            g = np.random.default_rng([seed + LINK_SEED_OFFSET, offset])
            self.mult, self.pmf = [], []
            for c in self.cdf:
                pm = [np.clip(np.diff(x, prepend=0.0), 1e-9, None) for x in c]
                self.pmf.append(pm)
                self.mult.append([g.gamma(k * q, 1.0 / (k * q), size=(n, len(q))) for k, q in zip(kappa, pm)])
        self.idx = np.arange(n)
        self.team = {k: np.zeros((2, n), np.int32) for k in self.TEAM}
        self.rec = {k: np.zeros((2, K_SLOTS + 1, n), np.int32) for k in ("n", "yds", "td")}
        self.rush = {k: np.zeros((2, K_SLOTS + 1, n), np.int32) for k in ("n", "yds", "td")}

    def _slot(self, poss: np.ndarray, which: int, u: np.ndarray) -> np.ndarray:
        """Draw index of the target / rusher per draw, from the possessing team's cdf."""
        k0 = np.searchsorted(self.cdf[0][which], u)
        k1 = np.searchsorted(self.cdf[1][which], u)
        return np.where(poss == 0, k0, k1)

    def _slot_by_yards(self, poss: np.ndarray, which: int, u: np.ndarray, gain: np.ndarray, out: np.ndarray) -> np.ndarray:
        """The same uniform read against the slot shares for this play's gain; a side without them keeps ``out``."""
        for side in (0, 1):
            tilt = self.by_yards[side][which]
            if tilt is None:
                continue
            edges, rows = tilt
            b = np.searchsorted(edges, gain)
            for k in range(len(rows)):
                m = (poss == side) & (b == k)
                out[m] = np.searchsorted(rows[k], u[m])
        return out

    def _slot_shared(self, poss: np.ndarray, which: int, u: np.ndarray, gain: np.ndarray) -> np.ndarray:
        """As ``_slot`` / ``_slot_by_yards``, with each draw's own shares."""
        out = np.zeros(self.n, dtype=np.intp)
        for side in (0, 1):
            tilt = self.by_yards[side][which]
            w = self.pmf[side][which][None, :]
            if tilt is not None:
                edges, rows = tilt
                pm = np.stack([np.clip(np.diff(r, prepend=0.0), 0.0, None) for r in rows])
                w = pm[np.minimum(np.searchsorted(edges, gain), len(rows) - 1)]
            c = np.cumsum(w * self.mult[side][which], axis=1)
            k = (c < (u * c[:, -1])[:, None]).sum(axis=1)
            out = np.where(poss == side, k, out)
        return out

    def __call__(self, *, poss, scr, is_pass, sack, cmp_, intc, td, yds, yl):
        n, i = self.n, self.idx
        ut, ur = self.rng.random(n), self.rng.random(n)         # drawn every step: the stream never depends on the play outcomes
        att = scr & is_pass & ~sack
        comp = scr & cmp_
        rush = scr & ~is_pass
        gain = np.where(td, np.minimum(yds, yl), yds).astype(np.int32)      # a touchdown credits the yards to the goal line
        pos = poss.astype(np.intp)
        tgt = np.minimum(self._slot(pos, 0, ut), K_SLOTS)
        rsh = np.minimum(self._slot(pos, 1, ur), K_SLOTS)
        if self.mult is not None:
            tgt = np.minimum(self._slot_shared(pos, 0, ut, gain), K_SLOTS)
            rsh = np.minimum(self._slot_shared(pos, 1, ur, gain), K_SLOTS)
        elif any(x is not None for pair in self.by_yards for x in pair):
            tgt = np.minimum(self._slot_by_yards(pos, 0, ut, gain, tgt), K_SLOTS)
            rsh = np.minimum(self._slot_by_yards(pos, 1, ur, gain, rsh), K_SLOTS)
        t = self.team
        a = att; t["att"][pos[a], i[a]] += 1
        a = comp; t["cmp"][pos[a], i[a]] += 1; t["pyds"][pos[a], i[a]] += gain[a]
        a = comp & td; t["ptd"][pos[a], i[a]] += 1
        a = scr & intc; t["int"][pos[a], i[a]] += 1
        a = rush; t["ratt"][pos[a], i[a]] += 1; t["ryds"][pos[a], i[a]] += gain[a]
        a = rush & td; t["rtd"][pos[a], i[a]] += 1
        a = comp
        self.rec["n"][pos[a], tgt[a], i[a]] += 1; self.rec["yds"][pos[a], tgt[a], i[a]] += gain[a]
        a = comp & td; self.rec["td"][pos[a], tgt[a], i[a]] += 1
        a = rush
        self.rush["n"][pos[a], rsh[a], i[a]] += 1; self.rush["yds"][pos[a], rsh[a], i[a]] += gain[a]
        a = rush & td; self.rush["td"][pos[a], rsh[a], i[a]] += 1


def _cat(taps: list, getter) -> np.ndarray:
    return np.concatenate([getter(t) for t in taps], axis=-1)


class _Both:
    """Today's tap and the shared-split tap observing the same plays (one simulation)."""

    def __init__(self, a: PlayerTap, b: PlayerTap):
        self.a, self.b = a, b
        self.team, self.rec, self.rush = a.team, a.rec, a.rush

    def __call__(self, **kw):
        self.a(**kw)
        self.b(**kw)


REORDER_BINS = (4, 7)     # margin and total widths: values change hands only between games with nearly the same score


def score_groups(home, away) -> np.ndarray:
    h, a = np.asarray(home, int), np.asarray(away, int)
    return (h - a) // REORDER_BINS[0] * 1000 + (h + a) // REORDER_BINS[1]


def reorder(base: dict, moved: dict, groups: Optional[np.ndarray] = None) -> dict:
    """Each array keeps today's exact values (so no single price moves) and takes the order of the shared-split run, ties broken by the
    player's rush-plus-receive yards there, so a touchdown stays with the big day. ``groups`` (``score_groups`` of the same draws): values
    move only inside a group, so a price re-weighted by the score moves almost nothing either. A player's RRYDS is reordered on its own, so
    it is no longer rush plus receive yards draw by draw."""
    out = {}
    for key, v in base.items():
        m = moved.get(key)
        if m is None or len(m) != len(v):
            out[key] = v
            continue
        g = np.zeros(len(v), int) if groups is None else groups
        r = np.empty_like(v)
        r[np.lexsort((moved.get((key[0], key[1], "RRYDS"), m), m, g))] = v[np.lexsort((v, g))]
        out[key] = r
    return out


def simulate_with_players(cond, slots: tuple, n: int = 20000, seed: int = 20261201, P: Optional[dict] = None,
                          kappa: Optional[tuple] = None, moved: Optional[list] = None):
    """CONDITIONED run of board_v3 with the tap. Returns (home, away, tap_arrays) where scores are exactly ``board_v3.simulate(cond, n, seed)``
    and every array of ``tap_arrays`` shares its draw axis. ``slots`` = (home TeamSlots, away TeamSlots)."""
    from prediction_market_bot.nfl_engine import board_v3 as B3
    taps: list = []
    def make(k, done):
        t = PlayerTap(k, slots, seed, done)
        return t if kappa is None else _Both(t, PlayerTap(k, slots, seed, done, kappa))

    h, a = B3.simulate(cond, n, seed, neutral=False, P=P, tap_factory=make, taps=taps)

    def arrays(ts):
        return dict(team={k: _cat(ts, lambda t, k=k: t.team[k]) for k in PlayerTap.TEAM},
                    rec={k: _cat(ts, lambda t, k=k: t.rec[k]) for k in ("n", "yds", "td")},
                    rush={k: _cat(ts, lambda t, k=k: t.rush[k]) for k in ("n", "yds", "td")})

    if kappa is not None and moved is not None:
        moved.append(arrays([t.b for t in taps]))
    return h, a, arrays([t if kappa is None else t.a for t in taps])


# ---------------------------------------------------------------- tap arrays -> {(side, player_id, stat): (n,) array}
def player_arrays(tap_out: dict, slots: tuple, sides: tuple = ("home", "away")) -> dict:
    """The (side, pid, stat) -> (n,) mapping of the GameDraws spec, named as ``player_layer.STATS`` / Kalshi's series
    (PASSYDS, PASSTDS, PASSATT, PASSCOMP, PASSINT, RSHYDS, RSHATT, RECYDS, REC, RRYDS, TD). Yardage is clipped at 0 like the v1 layer
    (a strike is >= N >= 1). A player in both lists (a back who rushes and catches) has RRYDS and TD summed over both; REC / RSHATT lines are emitted only at a share of 1% or more."""
    res: dict = {}
    for s, (side, ts) in enumerate(zip(sides, slots)):
        t = tap_out["team"]
        if ts.qb is not None:
            q = ts.qb["pid"]
            res[(side, q, "PASSATT")] = t["att"][s]
            res[(side, q, "PASSCOMP")] = t["cmp"][s]
            res[(side, q, "PASSYDS")] = np.maximum(t["pyds"][s], 0)
            res[(side, q, "PASSTDS")] = t["ptd"][s]
            res[(side, q, "PASSINT")] = t["int"][s]
        z = np.zeros_like(t["att"][s])
        for j, x in enumerate(ts.players):
            ry = np.maximum(tap_out["rec"]["yds"][s, j], 0)
            ru = np.maximum(tap_out["rush"]["yds"][s, j], 0)
            pid = x["pid"]
            if x["rec"] >= MIN_SHARE:
                res[(side, pid, "REC")] = tap_out["rec"]["n"][s, j]
                res[(side, pid, "RECYDS")] = ry
            if x["rush"] >= MIN_SHARE:
                res[(side, pid, "RSHATT")] = tap_out["rush"]["n"][s, j]
                res[(side, pid, "RSHYDS")] = ru
            res[(side, pid, "RRYDS")] = ry + ru
            res[(side, pid, "TD")] = tap_out["rec"]["td"][s, j] + tap_out["rush"]["td"][s, j]
    return res


def player_codes(slots: tuple, sides: tuple = ("home", "away")) -> dict:
    """(side, pid) -> norm code, so a Kalshi ticker tail (team + code + jersey) can find its array."""
    out = {}
    for side, ts in zip(sides, slots):
        for x in ([ts.qb] if ts.qb else []) + ts.players:
            out[(side, x["pid"])] = x["code"]
    return out
