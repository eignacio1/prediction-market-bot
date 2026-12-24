"""W177.6: shot matchup. A thin question borrows from the wider ones around it, and becomes points for tonight's player.

Two parts, both pure (arrays / DataFrames in, numbers out):
- the reader: ``ladder`` answers a question as a list of nested subsets, each shrunk to the level above it, and says what share
  of the answer came from each level;
- the projection: ``apply`` moves a team's per-player means by where each player shoots against how tonight's opponent guards
  those spots, from a small dated table (``data/reference/nba_shot_matchup_2025_26.json``). Only the difference from an
  average opponent moves a mean, and the points move is re-centred so the team's summed means are unchanged (the props stream
  splits the engine's team points by shares, so a common move never reaches a line). Means only (GG-2091).

Spec and measured error: 12_EXPLORATORY/nba_shot_matchup/. Challenger only; switch ``PM_NBA_SHOT_MATCHUP`` default OFF."""
from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

import numpy as np

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name

SWITCH = "PM_NBA_SHOT_MATCHUP"
ZONES2 = ("rim", "paint", "midrange")
ZONES3 = ("corner3", "above_break3")
ZONES = ZONES2 + ZONES3
ROLES = ("G", "F", "C")


def shrink(made, n, parent, k):
    """Beta-binomial posterior mean: the data's share is n/(n+k), the rest is the parent."""
    return (np.asarray(made, float) + k * np.asarray(parent, float)) / (np.asarray(n, float) + k)


def diet_type(counts: Mapping[str, float]) -> str:
    """A shooting type from where a player's shots came from (rule on past shots only, so it is point in time)."""
    n = sum(counts.get(z, 0) for z in ZONES)
    if n < 100:
        return "unknown"
    if counts.get("midrange", 0) / n >= 0.20:
        return "midrange"
    if (counts.get("corner3", 0) + counts.get("above_break3", 0)) / n >= 0.55:
        return "spacer"
    if counts.get("rim", 0) / n >= 0.45:
        return "rim"
    return "balanced"


def ladder(levels: Sequence[tuple], k: float, k_top: Optional[float] = None, seed: int = 0) -> dict:
    """``levels``: [(label, made, n, shift)] from the widest to the exact question. Level 0 is taken as is; level i is
    shrunk to (level i-1 estimate + shift_i), where ``shift`` is the league-wide effect of the condition that level adds.
    Returns the value, an 80% range and ``parts``: the share of the answer that came from each level (sums to 1)."""
    label0, made0, n0, _ = levels[0]
    est = made0 / n0
    weights = {label0: 1.0}
    n_eff = float(n0)
    for i, (label, made, n, shift) in enumerate(levels[1:], start=1):
        kk = k_top if (k_top is not None and i == 1) else k
        parent = min(max(est + shift, 1e-3), 1 - 1e-3)
        own = n / (n + kk)
        est = float(shrink(made, n, parent, kk))
        weights = {lab: w * (1 - own) for lab, w in weights.items()}
        weights[label] = own
        n_eff = n + kk
    a, b = est * n_eff, (1 - est) * n_eff
    draws = np.random.default_rng(seed).beta(max(a, 1e-3), max(b, 1e-3), 20000)
    lo, hi = np.quantile(draws, [0.10, 0.90])
    exact_n = int(levels[-1][2])
    return {"value": float(est), "lo": float(lo), "hi": float(hi), "own_n": exact_n,
            "own_rate": (levels[-1][1] / exact_n) if exact_n else None,
            "borrowed": float(1 - weights[levels[-1][0]]), "parts": {lab: float(w) for lab, w in weights.items()}}


# ---------------------------------------------------------------- projection (live side: table + box counts)

def player_entry(table: Mapping[str, Any], name: str) -> Optional[Mapping[str, Any]]:
    return table["players"].get(norm_name(name))


def delta(entry: Mapping[str, Any], defence: Mapping[str, Any], two_pa: float, three_pa: float) -> dict:
    """Change against an average defence for one player: points (field goals only; free throws stay as today) and made
    threes, at his own 2PA and 3PA. ``defence`` = {zone: {role: make-rate difference}, "freq": {zone: {role: ratio}}}."""
    role = entry["role"]
    out, by_zone = {"points": 0.0, "threes": 0.0}, {}
    for zones, value, att, mix_key in ((ZONES2, 2.0, two_pa, "mix2"), (ZONES3, 3.0, three_pa, "mix3")):
        mix = np.array([entry[mix_key][z] for z in zones], float)
        make = np.array([entry["make"][z] for z in zones], float)
        freq = np.array([defence["freq"][z][role] for z in zones], float)
        diff = np.array([defence["make"][z][role] for z in zones], float)
        mix_d = mix * freq / float((mix * freq).sum())
        per_zone = att * (mix_d * (make + diff) - mix * make)
        for z, d in zip(zones, per_zone):
            by_zone[z] = float(value * d)
        out["points"] += float(value * per_zone.sum())
        if value == 3.0:
            out["threes"] = float(per_zone.sum())
    out["by_zone"] = by_zone
    return out


def apply(table: Mapping[str, Any], mu: Mapping[str, Sequence[float]], names: Sequence[str], opp: str,
          attempts: Sequence[Optional[tuple]], base_points: Optional[Sequence[float]] = None) -> tuple:
    """New (mu, reasons) for one team against ``opp``. ``attempts[i]`` = (2PA, 3PA) per game from this season's prior games.
    ``base_points`` = means before today's usage shift, so a teammate's absence scales the matchup with the player's volume.
    Players with no entry or no attempts keep their mean. Nothing to do (unknown opponent) returns ``mu`` itself."""
    defence = table["defences"].get(opp)
    if defence is None:
        return mu, {}
    w = table["weights"]
    reb_factor = float(table["rebound_factor"].get(opp, 1.0))
    d_pts, d_thr, deltas = np.zeros(len(names)), np.zeros(len(names)), {}
    for i, name in enumerate(names):
        e = player_entry(table, name)
        if e is None or attempts[i] is None or mu["points"][i] <= 0:
            continue
        d = delta(e, defence, *attempts[i])
        scale = mu["points"][i] / base_points[i] if base_points is not None and base_points[i] > 0 else 1.0
        d_pts[i], d_thr[i] = d["points"] * scale, d["threes"] * scale
        deltas[i] = (e, d)
    pts = np.asarray(mu["points"], float)
    new_pts = np.maximum(pts + w["points"] * d_pts, 0.0)
    if new_pts.sum() > 0:
        new_pts *= pts.sum() / new_pts.sum()
    out = {s: list(v) for s, v in mu.items()}
    out["points"] = [float(x) for x in new_pts]
    out["threes"] = [float(max(m + w["threes"] * d, 0.0)) for m, d in zip(mu["threes"], d_thr)]
    out["rebounds"] = [float(m * (1 + w["rebounds"] * (reb_factor - 1))) for m in mu["rebounds"]]
    reasons = {}
    for i, name in enumerate(names):
        moved = {s: out[s][i] - mu[s][i] for s in ("points", "threes", "rebounds")}
        e_d = deltas.get(i)
        reasons[name] = reason(opp, moved, e_d, defence, reb_factor, table["as_of"])
    return out, reasons


def reason(opp: str, moved: Mapping[str, float], entry_delta, defence: Mapping[str, Any], reb_factor: float,
           as_of: str) -> str:
    parts = [f"vs {opp}: points {moved['points']:+.2f}, threes {moved['threes']:+.2f}, rebounds {moved['rebounds']:+.2f}"]
    if entry_delta:
        e, d = entry_delta
        role = e["role"]
        zone = max(d["by_zone"], key=lambda z: abs(d["by_zone"][z]))
        share = e["mix2"].get(zone, e["mix3"].get(zone))
        kind = "2s" if zone in ZONES2 else "3s"
        parts.append(f"biggest spot {zone} ({share:.0%} of this player's {kind}): {opp} allows {role}s "
                     f"{defence['make'][zone][role]:+.1%} on makes and {defence['freq'][zone][role] - 1:+.0%} on share of shots")
    else:
        parts.append("no shooting history for this player: points move only with the team re-centring")
    parts.append(f"{opp} rebound environment {reb_factor - 1:+.1%}; table as of {as_of}")
    return "; ".join(parts)


def parse_fg_attempts(raw: Mapping[str, Any], code_of) -> dict:
    """ESPN raw box store -> {(team code, name): [(date, 2PA, 3PA)]} for players with minutes."""
    out: dict = {}
    for g in raw.values():
        for t in g["box"]["players"]:
            code = code_of(t["team"]["abbreviation"])
            ix = {k: i for i, k in enumerate(t["statistics"][0]["keys"])}
            for a in t["statistics"][0]["athletes"]:
                st = a.get("stats") or []
                if not st or a.get("didNotPlay"):
                    continue
                try:
                    if float(st[ix["minutes"]]) <= 0:
                        continue
                    fga = float(st[ix["fieldGoalsMade-fieldGoalsAttempted"]].split("-")[1])
                    tpa = float(st[ix["threePointFieldGoalsMade-threePointFieldGoalsAttempted"]].split("-")[1])
                except (ValueError, IndexError, KeyError):
                    continue
                out.setdefault((code, a["athlete"]["displayName"]), []).append((g["date"], fga - tpa, tpa))
    return out


def prior_attempts(att: Mapping, team: str, name: str, before: str) -> Optional[tuple]:
    rows = [(two, three) for d, two, three in att.get((team, name), ()) if d < before]
    if not rows:
        return None
    a = np.asarray(rows, float)
    return float(a[:, 0].mean()), float(a[:, 1].mean())
