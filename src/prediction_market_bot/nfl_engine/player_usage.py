"""NFL player usage (W179.6): who is on the field, who gets the ball, how far he goes with it.

Volume (team), then share (player), then efficiency. Everything a row is priced with comes from games strictly before it, plus the
closing spread / total and the week's final injury status (its timestamp is not in the free files, so its timing is unproven).

Built OFF the box into a small weekly table (``12_EXPLORATORY/nfl_player_179/tables/usage_<season>.json``); ``v3_players.team_slots``
reads it only when ``PM_NFL_PLAYER_USAGE`` is on. Unset = the old slots, byte-identical. Kelly 0, no orders.

The share of an absent player moves once. ``history`` already holds the games he missed, so only the part of his share the teammates'
recent games did not yet contain is moved (``fresh``), by a measured absent-position x teammate-role table (``PARAMS["lam"]``).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

SWITCH = "PM_NFL_PLAYER_USAGE"
MODEL_ID = "nfl_board_v3_players_usage_v1"
ROOT = Path(__file__).resolve().parents[3]
TABLE_DIR = ROOT / "12_EXPLORATORY" / "nfl_player_179" / "tables"
SKILL = ("QB", "RB", "FB", "WR", "TE")
MAX_RANK = {"QB": 1, "RB": 3, "FB": 1, "WR": 4, "TE": 2}


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "true", "on", "yes")


def idx(season: int, week: int) -> int:
    return season * 18 + week


# ---------------------------------------------------------------- one player's history -> what to expect of him
def _weights(n: int, halflife) -> list:
    """Newest game last. ``halflife`` None = every game counts the same."""
    return [1.0] * n if halflife is None else [0.5 ** ((n - 1 - i) / halflife) for i in range(n)]


def summarise(games: list, P: dict) -> dict:
    """``games``: one dict per game the player was on the field, oldest first (snap, tshare, cshare, xshare, tgt, rec, recyd, air, car,
    rushyd, att, passyd). -> usage shares (recency weighted, moved toward the latest snap share) and efficiency sums."""
    w = _weights(len(games), P["h_share"])
    tot = sum(w)
    mean = {k: sum(wi * g[k] for wi, g in zip(w, games)) / tot for k in ("snap", "tshare", "cshare", "xshare")}
    ratio = games[-1]["snap"] / mean["snap"] if mean["snap"] > 0 else 1.0
    move = 1.0 + P["beta_snap"] * (min(max(ratio, 0.25), 2.0) - 1.0)
    we = _weights(len(games), P["h_eff"])
    sums = {k: sum(wi * g[k] for wi, g in zip(we, games)) for k in ("tgt", "rec", "recyd", "air", "car", "rushyd", "att", "passyd")}
    return dict(n_eff=tot, snap=mean["snap"], snap_last=games[-1]["snap"], move=move, sums=sums,
                raw={k: mean[k] * move for k in ("tshare", "cshare", "xshare")})


def rank_roles(players: list) -> None:
    """``role`` = position + depth by recency-weighted snap share among the team's players with a history (WR1 ... WR4, TE2, RB3)."""
    seen: dict = {}
    for p in sorted(players, key=lambda p: (-p["s"]["snap"], p["pid"])):
        seen[p["pos"]] = seen.get(p["pos"], 0) + 1
        p["role"] = f"{p['pos']}{min(seen[p['pos']], MAX_RANK[p['pos']])}"


def shares(p: dict, P: dict) -> dict:
    """The player's shares shrunk to his depth role's: (n_eff * own + k * role) / (n_eff + k)."""
    s, k = p["s"], P["k_share"]
    prior = P["role_prior"].get(p["role"], {"tshare": 0.0, "cshare": 0.0, "xshare": 0.0})
    return {key: (s["n_eff"] * s["raw"][key] + k * prior[key]) / (s["n_eff"] + k) for key in ("tshare", "cshare", "xshare")}


def adot_bin(adot: float, P: dict) -> int:
    return sum(adot > edge for edge in P["adot_edges"])


def efficiency(p: dict, P: dict) -> dict:
    """Catch rate and yards per catch shrunk to what players of his position and target depth do; yards per carry / attempt to position."""
    m, pos = p["s"]["sums"], p["pos"]
    ap = P["pos_adot"][pos]
    adot = (m["air"] + P["k_adot"] * ap) / (m["tgt"] + P["k_adot"])
    prior = P["depth_prior"][pos][adot_bin(adot, P)]
    return dict(adot=adot,
                catch=(m["rec"] + P["k_catch"] * prior["catch"]) / (m["tgt"] + P["k_catch"]),
                ypr=(m["recyd"] + P["k_ypr"] * prior["ypr"]) / (m["rec"] + P["k_ypr"]),
                ypc=(m["rushyd"] + P["k_ypc"] * P["pos_ypc"][pos]) / (m["car"] + P["k_ypc"]),
                ypa=(m["passyd"] + P["k_ypa"] * P["ypa"]) / (m["att"] + P["k_ypa"]))


def move_vacated(present: list, absent: list, P: dict, variant: str = "role") -> None:
    """Add to each present player's shares what the absent ones vacate. ``absent`` carry ``fresh`` = the fraction of the team's recent
    games (recency weighted) in which they played. ``variant``: "role" (measured share by teammate depth role), "prop" (position to
    position, split in proportion to share, the W168.4 form refitted), "none"."""
    if variant == "none" or not absent:
        return
    for kind, lam in (("tshare", P["lam"][variant]["tshare"]), ("cshare", P["lam"][variant]["cshare"])):
        vacated: dict = {}
        for a in absent:
            vacated[a["pos"]] = vacated.get(a["pos"], 0.0) + a["sh"][kind] * a["fresh"]
        group: dict = {}
        for p in present:
            group[p["pos"]] = group.get(p["pos"], 0.0) + p["base"][kind]
        for p in present:
            if variant == "role":
                gain = sum(lam.get(a, {}).get(p["role"], 0.0) * v for a, v in vacated.items())
            else:
                part = p["base"][kind] / group[p["pos"]] if group[p["pos"]] > 0 else 0.0
                gain = part * sum(lam.get(a, {}).get(p["pos"], 0.0) * v for a, v in vacated.items())
            p["sh"][kind] += gain
            p.setdefault("gain", {})[kind] = gain
    # the touchdown-chance share follows the same usage
    for p in present:
        old = p["base"]["tshare"] + p["base"]["cshare"]
        if old > 0:
            p["sh"]["xshare"] = p["base"]["xshare"] * (p["sh"]["tshare"] + p["sh"]["cshare"]) / old


def team_estimate(players: list, out_ids: set, P: dict, variant: str = "role", scale: bool | None = None) -> list:
    """``players``: dicts {pid, pos, s=summarise(...), fresh}. -> the present ones with ``role``, ``sh`` (final shares) and ``eff``."""
    rank_roles(players)
    for p in players:
        p["base"] = shares(p, P)
        p["sh"] = dict(p["base"])
        p.pop("gain", None)
    present = [p for p in players if p["pid"] not in out_ids]
    move_vacated(present, [p for p in players if p["pid"] in out_ids], P, variant)
    if P["scale"] if scale is None else scale:
        for key in ("tshare", "cshare", "xshare"):
            total = sum(p["sh"][key] for p in present if p["pos"] != "QB" or key != "tshare")
            if total > 0:
                f = (1.0 - P["other"][key]) / total
                for p in present:
                    p["sh"][key] *= f
    for p in present:
        p["eff"] = efficiency(p, P)
    return present


# ---------------------------------------------------------------- yards: who gets which of the simulated gains
def yard_tilts(share: list, ypg: list, mids: list, probs: list, iters: int = 200) -> list:
    """P(slot | gain bin) for the tap, one row per bin. ``share`` = each slot's share of completions / carries (last slot = everyone
    else), ``ypg`` = the yards per catch / carry wanted (None = no preference). Every play still goes to exactly one slot, so team yards
    stay the sum of the players; the slot shares stay put and a deep threat takes more of the long gains."""
    n = len(share)
    total = sum(share) or 1.0
    s = [x / total for x in share]
    base = sum(m * p for m, p in zip(mids, probs))
    var = sum((m - base) ** 2 * p for m, p in zip(mids, probs))
    want = [None if y is None else min(max(y, 0.6 * base), 1.6 * base) for y in ypg]
    a, t = list(s), [0.0] * n
    cond = [list(s) for _ in mids]
    for _ in range(iters):
        for b, m in enumerate(mids):
            raw = [a[j] * math.exp(t[j] * (m - base)) for j in range(n)]
            tot = sum(raw) or 1.0
            cond[b] = [x / tot for x in raw]
        for j in range(n):
            got = sum(cond[b][j] * probs[b] for b in range(len(mids)))
            if got <= 0:
                continue
            a[j] *= s[j] / got
            if want[j] is not None:
                mean = sum(cond[b][j] * probs[b] * mids[b] for b in range(len(mids))) / got
                t[j] = min(max(t[j] + 0.5 * (want[j] - mean) / var, -0.15), 0.15)
    return cond


# ---------------------------------------------------------------- the weekly table the runtime reads
def load_table(season: int, folder: Path | None = None) -> dict | None:
    p = Path(folder or TABLE_DIR) / f"usage_{season}.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text())  # ledger-read-ok: weekly table committed to git, under 200 kB
    except (OSError, ValueError):
        return None


def adjust_rates(players: list, team: str, roster_idx: int, roster_out: set, means: dict, table: dict | None = None, named: str | None = None) -> tuple:
    """(players, info). ``players`` = v3_players.eligible(): {pid, code, rates}. Returns new dicts whose REC / RSHATT rates carry the
    table's target / carry share (times the league team-game mean, so team_slots reproduces the share) plus ``catch`` / ``ypr`` /
    ``ypc``. Rates other steps already scaled (season stakes, availability) keep their ratio to the table's base rate, so those steps
    still act. An absent player is moved ONCE: by the availability step if it listed him (``roster_out``), else here.
    ``info`` is None when the table is missing, not built for one of the two weeks after the roster's last stats (two: a price made
    before the week in between has been played), or has no such team."""
    table = table if table is not None else load_table((roster_idx - 1) // 18)
    if not table or not 1 <= idx(table["season"], table["week"]) - roster_idx <= 2 or team not in table["teams"]:
        return players, None
    P, rows = table["params"], [dict(p) for p in table["teams"][team]]
    have = {p["pid"] for p in players}
    out_here = {r["pid"] for r in rows if r["out"]}
    moved_elsewhere = {r["pid"] for r in rows if (team, r["code"]) in roster_out}
    for r in rows:
        r["sh"] = dict(r["base"])
    present = [r for r in rows if r["pid"] not in out_here | moved_elsewhere]
    move_vacated(present, [r for r in rows if r["pid"] in out_here - moved_elsewhere], P, P["variant"])
    if P["scale"]:
        everyone = sum(r["sh"]["tshare"] for r in present if r["pos"] != "QB"), sum(r["sh"]["cshare"] for r in present)
        for key, total in zip(("tshare", "cshare"), everyone):
            if total > 0:
                for r in present:
                    r["sh"][key] *= (1.0 - P["other"][key]) / total
    by_pid = {r["pid"]: r for r in present}
    res = []
    for p in players:
        if p["pid"] in out_here | moved_elsewhere:
            continue
        r = by_pid.get(p["pid"])
        rates = dict(p["rates"])
        if r is None:                       # on the roster but not in the table (gone, or no recent snap): no usage
            rates["REC"], rates["RSHATT"] = 0.0, 0.0
            res.append(dict(p, rates=rates))
            continue
        for stat, key in (("REC", "tshare"), ("RSHATT", "cshare")):
            base = r["base_rate"][stat]
            ratio = min(max(p["rates"][stat] / base, 0.0), 3.0) if base > 0 else 1.0
            # the tap shares out COMPLETIONS: a reception share is the target share times his catch rate over the league's
            mult = r["catch"] / P["catch_all"] if stat == "REC" else 1.0
            rates[stat] = r["sh"][key] * mult * means[stat] * ratio
        res.append(dict(p, rates=rates, catch=r["catch"], ypr=r["ypr"], ypc=r["ypc"]))
    starter = named or next((r["pid"] for r in present if r.get("starter")), None)   # W187.2: a dated named passer outranks the weekly table
    if starter in have:
        for x in res:
            if x["pid"] == starter:
                x["rates"]["PASSATT"] = max(x["rates"]["PASSATT"], 30.0)
            elif x["rates"]["PASSATT"] >= 5.0:
                x["rates"]["PASSATT"] = 0.0
    info = dict(week=table["week"], yards=P["yards"])
    pre = table.get("pre_targets", {}).get(team)
    if pre is not None and "volume_targets" in P:      # W180.3: this team's own throwing volume
        info["volume"] = dict(coefs=P["volume_targets"], pre=pre, catch_all=P["catch_all"])
    return res, info


def expected_catches(volume: dict, margin: float, total: float) -> float:
    """Receptions the table model expects of a team (W180.3): its targets regression on (1, spread, total, recent targets) x catch rate."""
    c = volume["coefs"]
    return (c[0] + c[1] * margin + c[2] * total + c[3] * volume["pre"]) * volume["catch_all"]
