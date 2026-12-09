#!/usr/bin/env python3
"""W156.2 / GG-2076: the equal-weight per-game sd of H-POOLED-1's statistic, measured on admissible pre-cut games. READ-ONLY.

H-POOLED-1 (frozen, PREREG_POOLED_1.md) judges the equal-weight mean over games of the per-game mean MODEL_FADE net on NFL_SPREAD, NBA_SPREAD and
NHL_PUCK_LINE. Its power (n_max 587) rests on 0.287, a ROW-pooled, game-clustered scale from W110.5's held-out tables. This read measures the scale of
the statistic actually tested (one number per game, equal weight) and the n_max it implies. n_max may be re-planned only BEFORE F (2026-12-14).

What it reads: settled shadow rows of those three families only, deduped as retro_route.dedupe, MODEL_FADE by `pooled_1_look.position_net` (the very function
the scorer uses, so the statistic cannot drift). The first field read of every row is start_time_utc; a row at or after the LATEST cut is dropped unread, so no
forward row of any test is touched (COMMON_RULES_W156 rule 3; GG-2075 ruling, DECISION_LOG "Wave 156 window decisions").
Two cut policies are reported side by side, from one pass:
  GG2076_AS_WRITTEN  every sport: games that started before 2026-11-12T00:25Z (LEAF-MAP-FWD's freeze)
  GG2075_STRICT      NFL: before 2026-10-28T00:00Z (L01 reads NFL KXNFLTOTAL forward from 10-28; the ruling is per sport, "any family of that sport");
                     NBA, NHL: before 2026-11-12T00:25Z
Each is split per sport 70/30 by start order (the earlier 70% is in-sample to any fit that used it, the later 30% held-out; retro_route.split_games' convention,
applied per sport inside the three families, so it is close to but not the W110.5 global split). Output is counts, means and sds of the backward
statistic with the family labelled; no per-leaf number, no other arm.

Streams the ledgers once; memory is one 5-field list per game plus one 8-byte key per (ticker, run_id). Python 3.9-safe (the box).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402
import pooled_1_look as pl  # noqa: E402

FAMILIES = pl.FAMILIES                                   # sport -> market_type, exactly H-POOLED-1's
CUT_LEAF_MAP_FWD = datetime(2026, 11, 12, 0, 25, 0, tzinfo=timezone.utc)
CUT_NFL_L01 = datetime(2026, 10, 28, 0, 0, 0, tzinfo=timezone.utc)
POLICIES = {
    "GG2076_AS_WRITTEN": {"NFL": CUT_LEAF_MAP_FWD, "NBA": CUT_LEAF_MAP_FWD, "NHL": CUT_LEAF_MAP_FWD},
    "GG2075_STRICT": {"NFL": CUT_NFL_L01, "NBA": CUT_LEAF_MAP_FWD, "NHL": CUT_LEAF_MAP_FWD},
}
FWD_GAMES_PER_WEEK = {"NFL": 14.5, "NBA": 45.5, "NHL": 51.5}   # STEPBACK_W150_1 s.2 (box read 2026-12-05), as power_table.py
DELTA_DESIGN = 0.03
FROZEN_SD, FROZEN_N_MAX_EXACT, FROZEN_LOOKS = 0.287, 583.7, (118, 235, 353, 470, 587)
FIT_FRAC = 0.7
POWER_TABLE_JSON = REPO / "12_EXPLORATORY" / "pooled_forward_1" / "power_table.json"


def psi_design():
    """The standardised drift for 80% power at the last of 5 looks, from the committed power table (Monte Carlo; 2.5301 at freeze)."""
    return float(json.load(open(str(POWER_TABLE_JSON)))["psi_design"])


class Games:
    """Streaming per-game aggregate of deduped, settled, pre-game MODEL_FADE rows of the three families, started before the latest cut."""

    def __init__(self, latest_cut: datetime):
        self.latest_cut = latest_cut
        self.stats = {}
        self._seen = set()
        self.games = {}   # game_id -> [start_epoch, sport, n_pos, sum_net, n_rows]

    def _count(self, k):
        self.stats[k] = self.stats.get(k, 0) + 1

    def add(self, r):
        self._count("lines")
        if not isinstance(r, dict):
            self._count("not_a_row")
            return
        t = parse_ts(r.get("start_time_utc"))            # FIRST and ONLY field read before the cut
        if t is None:
            self._count("start_unparseable")
            return
        if t >= self.latest_cut:
            self._count("at_or_after_cut_dropped_unread")
            return
        sport, mt = r.get("sport"), r.get("market_type")
        if FAMILIES.get(sport) != mt:
            self._count("other_family")
            return
        ts = parse_ts(r.get("ts_utc"))
        if ts is None or ts >= t:
            self._count("not_pre_game_or_ts_unparseable")
            return
        if any(r.get(k) is None for k in ("market_ticker", "run_id", "event_ticker", "yes_bid", "yes_ask", "y", "mid")):
            self._count("missing_or_unsettled")
            return
        try:
            bid, ask = float(r["yes_bid"]), float(r["yes_ask"])
            float(r["y"])
        except (TypeError, ValueError):
            self._count("missing_or_unsettled")
            return
        if not (0.0 < bid < ask < 1.0):
            self._count("crossed_or_one_sided")
            return
        k = hashlib.blake2b(("%s\x1f%s" % (r["market_ticker"], r["run_id"])).encode(), digest_size=8).digest()
        if k in self._seen:
            self._count("duplicate_ticker_run")
            return
        self._seen.add(k)
        g = rr.game_id(r)
        has, net = pl.position_net(r, True)
        a = self.games.get(g)
        if a is None:
            a = self.games[g] = [t.timestamp(), sport, 0, 0.0, 0]
        elif t.timestamp() < a[0]:
            a[0] = t.timestamp()
        a[4] += 1
        if has:
            a[2] += 1
            a[3] += net
        self._count("rows_kept")

    def game_means(self):
        """[(start_epoch, game_id, sport, n_pos, mean_net)] for games with a position, start order (ties by game id)."""
        out = [(a[0], g, a[1], a[2], a[3] / a[2]) for g, a in self.games.items() if a[2] > 0]
        out.sort(key=lambda x: (x[0], x[1]))
        return out


def stream(shadow_dir, games: Games) -> Games:
    settled = Path(shadow_dir) / "settled"
    for f in sorted({str(p) for p in io_jsonl.ledger_files(settled, "*.jsonl")} | set(io_jsonl.jsonl_files(settled, "*.jsonl"))):
        for r in io_jsonl.iter_ledger_rows(f):
            games.add(r)
    return games


# ------------------------------------------------------------------------------------------------------------- statistics
def sd(xs):
    n = len(xs)
    if n < 2:
        return None
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def clustered_row_scale(rows):
    """Row-pooled mean's game-clustered scale, se x sqrt(G): the quantity power_table.py took from the W110.5 bootstrap (0.287).
    rows = [(n_pos, mean_net)] per game; the row-pooled mean weights each game by its positions."""
    G = len(rows)
    C = sum(n for n, _ in rows)
    if G < 2 or C == 0:
        return None
    m = sum(n * x for n, x in rows) / C
    se = math.sqrt(sum((n * x - m * n) ** 2 for n, x in rows)) / C
    return se * math.sqrt(G)


def n_max_for(sd_value, psi):
    if sd_value is None or sd_value != sd_value:
        return None
    return int(math.ceil((psi * sd_value / DELTA_DESIGN) ** 2))


def looks_for(n_max):
    return [int(math.ceil(n_max * k / 5.0)) for k in range(1, 6)] if n_max else None


def summarise(means_by_sport, psi):
    """means_by_sport = {sport: [(start_epoch, n_pos, mean)]} for one subset (all / fit / held-out). Equal-weight, per game."""
    per = {}
    for s, lst in means_by_sport.items():
        xs = [m for _, _, m in lst]
        per[s] = {"games": len(xs), "mean": (sum(xs) / len(xs)) if xs else None, "sd_equal_weight": sd(xs),
                  "sd_row_pooled_clustered": clustered_row_scale([(n, m) for _, n, m in lst]), "positions": sum(n for _, n, _ in lst)}
    allx = [m for lst in means_by_sport.values() for _, _, m in lst]
    out = {"per_sport": per, "pooled_games": len(allx), "pooled_mean_unweighted": (sum(allx) / len(allx)) if allx else None,
           "sd_all_games_unweighted": sd(allx)}
    ok = [s for s in FWD_GAMES_PER_WEEK if per.get(s, {}).get("sd_equal_weight") is not None]
    if len(ok) == len(FWD_GAMES_PER_WEEK):
        w = {s: FWD_GAMES_PER_WEEK[s] / sum(FWD_GAMES_PER_WEEK.values()) for s in ok}
        mu = sum(w[s] * per[s]["mean"] for s in ok)
        out["sd_rms_within_sport_mix_weighted"] = math.sqrt(sum(w[s] * per[s]["sd_equal_weight"] ** 2 for s in ok))       # power_table.py's recipe, equal-weight sds
        out["sd_forward_mix"] = math.sqrt(sum(w[s] * (per[s]["sd_equal_weight"] ** 2 + (per[s]["mean"] - mu) ** 2) for s in ok))  # also counts between-sport spread
        out["sd_row_pooled_clustered_mix_weighted"] = math.sqrt(sum(w[s] * per[s]["sd_row_pooled_clustered"] ** 2 for s in ok if per[s]["sd_row_pooled_clustered"] is not None))
        for key in ("sd_rms_within_sport_mix_weighted", "sd_forward_mix"):
            nm = n_max_for(out[key], psi)
            out[key.replace("sd_", "n_max_from_")] = nm
            out[key.replace("sd_", "n_looks_from_")] = looks_for(nm)
            out[key.replace("sd_", "ratio_to_frozen_sd_")] = out[key] / FROZEN_SD
    else:
        out["note"] = "a sport has fewer than 2 games with a position: mix-weighted sds not computed"
    return out


def split_fit_heldout(sport_games):
    """Per sport, by start order: the earlier 70% in-sample, the later 30% held-out (retro_route.split_games' convention)."""
    lst = sorted(sport_games, key=lambda x: x[0])
    cut = int(len(lst) * FIT_FRAC)
    return lst[:cut], lst[cut:]


def policy_report(means, policy, psi):
    """means = Games.game_means(); keep a game only if it started before its sport's cut in `policy`."""
    by = {s: [] for s in FAMILIES}
    for start, _g, sport, n_pos, m in means:
        if start < policy[sport].timestamp():
            by[sport].append((start, n_pos, m))
    fit, held = {}, {}
    for s, lst in by.items():
        fit[s], held[s] = split_fit_heldout(lst)
    return {"cuts_utc": {s: policy[s].strftime("%Y-%m-%dT%H:%M:%SZ") for s in policy},
            "all_admissible_games": summarise(by, psi), "in_sample_70pct": summarise(fit, psi), "held_out_30pct": summarise(held, psi)}


def run(shadow_dir):
    latest = max(max(p.values()) for p in POLICIES.values())
    g = stream(shadow_dir, Games(latest))
    means = g.game_means()
    psi = psi_design()
    return {"read": "GG-2076 equal-weight per-game sd of H-POOLED-1's statistic, backward, admissible games only",
            "statistic": "per-game mean MODEL_FADE net per contract after the exact taker fee (pooled_1_look.position_net); NFL_SPREAD, NBA_SPREAD, NHL_PUCK_LINE",
            "frozen": {"sd_row_pooled": FROZEN_SD, "n_max_exact": FROZEN_N_MAX_EXACT, "n_looks": list(FROZEN_LOOKS), "psi_design": psi, "design_effect": DELTA_DESIGN},
            "rule": "n_max = ceil((psi_design x sd / 0.03)^2); a re-plan may be ruled only before F = 2026-12-14T00:00Z (PREREG section 3)",
            "policies": {name: policy_report(means, pol, psi) for name, pol in POLICIES.items()},
            "ledger_counts": {"games_with_a_position_before_latest_cut": len(means), "games_seen": len(g.games), "rows": dict(sorted(g.stats.items()))}}


def _rss_mb():
    try:
        import resource
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(r / (1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0), 1)
    except Exception:  # pragma: no cover
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    a = ap.parse_args(argv)
    out = run(a.shadow)
    out["peak_rss_mb"] = _rss_mb()
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
