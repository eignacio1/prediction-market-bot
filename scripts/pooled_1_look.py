#!/usr/bin/env python3
"""H-POOLED-1 look scorer (W155.3, PROOF P3, B-198(b)). READ-ONLY on the ledgers; the only file it ever writes is one look file, once.

Spec (frozen): 12_EXPLORATORY/pooled_forward_1/PREREG_POOLED_1.md. Rule, in one paragraph: on every settled shadow row of NFL_SPREAD,
NBA_SPREAD and NHL_PUCK_LINE whose game starts at or after F, deduped as retro_route.dedupe, the MODEL_FADE arm (retro_route.arm_nets: buy the
side whose model probability beats the taker price plus the exact fee, held to settlement) gives a net per contract. Unit = the game: the mean
net over that game's MODEL_FADE positions; pooled statistic = the equal-weight mean over games with a position. Five looks at the first
n_k = 118 / 235 / 353 / 470 / 587 games with a position IN START ORDER (never more: a late read does not add games), one-sided boundaries from
the spending function, each look read exactly once.

Modes (the CLI has no way to print a statistic outside `--look`):
  --counts   counts only (safe any time): games, games with a position, positions per family, the next look's n and date rule.
             Structurally no outcome-dependent number: nets are never computed in this mode.
  --look [k] the look. REFUSES (exit 2, nothing printed but the refusal) unless now >= the look's date AND n >= the look's n; refuses a look
             already written (exit 3) BEFORE it reads anything; writes the look file with exclusive-create, then prints. Window task, look day only.

Before it parses anything else it drops every row whose start_time_utc is before F (counted, never read further): no pre-F row is scored.
It prints the POOLED statistic and counts only: nothing per leaf, no RIDE / FADE / MOMENTUM net, no per-family mean (LEAF-MAP-FWD's pending
leaves are scored first; PREREG section 6). CLV is not computed here (secondary, never a boundary, GG-2075).
Streams the ledgers once (io_jsonl.iter_ledger_rows), memory is one small tuple per kept (ticker, run_id) key. Python 3.9-safe (the box).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "12_EXPLORATORY"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402
from _fence import safe_out  # noqa: E402

PREREG = "12_EXPLORATORY/pooled_forward_1/PREREG_POOLED_1.md"
LOOKS_DIR = "12_EXPLORATORY/pooled_forward_1/looks"

# ---- the frozen parameters. tests/test_w155_3_pooled_1_look.py pins every one of them to the PREREG's parameter block. ----
F = datetime(2026, 12, 14, 0, 0, 0, tzinfo=timezone.utc)
FAMILIES = {"NFL": "NFL_SPREAD", "NBA": "NBA_SPREAD", "NHL": "NHL_PUCK_LINE"}   # sport -> market_type
N_LOOKS = (118, 235, 353, 470, 587)
BOUNDARIES = (4.23, 2.89, 2.30, 1.96, 1.74)       # one-sided z; Lan-DeMets a(t)=2(1-Phi(1.96/sqrt t)) at t=n_k/587 (PREREG section 3)
LOOK_HOUR_UTC = 10
LOOK_WEEKDAY = 1                                   # Tuesday (Monday = 0)
BOOT_N, BOOT_SEED, ALPHA = 2000, 111, 0.10         # 90% game-clustered interval, reported, not a boundary
MIN_SD_GAMES = 2
UNSETTLED_GRACE_H = 48      # a game with an unsettled row enters only 48 h after its start (its unsettled rows are then dropped)


class Refusal(RuntimeError):
    """The look may not be read yet (exit 2)."""


class AlreadyRead(RuntimeError):
    """That look's file exists (exit 3)."""


# ---------------------------------------------------------------------------------------------------------------- the rule
def first_tuesday_on_or_after(d):
    """The first Tuesday on or after date `d` (a datetime.date)."""
    return d + timedelta(days=(LOOK_WEEKDAY - d.weekday()) % 7)


def look_moment(start_of_nth_game: datetime) -> datetime:
    """PREREG section 3: the first Tuesday 10:00 UTC on or after the UTC day the n_k-th game (start order) started."""
    d = first_tuesday_on_or_after(start_of_nth_game.astimezone(timezone.utc).date())
    return datetime(d.year, d.month, d.day, LOOK_HOUR_UTC, 0, 0, tzinfo=timezone.utc)


def position_net(r: dict, with_outcome: bool):
    """MODEL_FADE exactly as retro_route.arm_nets (a test pins it): the expected net uses p_yes in place of y, the position is the better
    side only when that is > 0, the realised net is side_net on the settled y. Returns (has_position, net); net is 0.0 and unused when
    with_outcome is False (counts mode never computes an outcome-dependent number). No other arm is evaluated."""
    p = r.get("p_yes")
    if p is None:
        return False, 0.0
    ey = rr.side_net({**r, "y": float(p)}, "YES")
    en = rr.side_net({**r, "y": float(p)}, "NO")
    if not max(ey, en) > 0:
        return False, 0.0
    if not with_outcome:
        return True, 0.0
    return True, rr.side_net(r, "YES" if ey >= en else "NO")


class Pool:
    """Streaming per-game aggregate of the deduped, settled, post-F rows of the three families."""

    def __init__(self, with_outcome: bool, now: datetime = None):
        self.with_outcome = with_outcome
        self.now = now
        self.stats = {}
        self._seen = set()
        self.unsettled = {}   # game_id -> rows seen without y (a game with any enters only after UNSETTLED_GRACE_H)
        self.games = {}   # game_id -> [first_start_epoch, sport, n_pos, sum_net, n_rows]

    def _count(self, k):
        self.stats[k] = self.stats.get(k, 0) + 1

    def add(self, r):
        self._count("lines")
        if not isinstance(r, dict):
            self._count("not_a_row")
            return
        t = parse_ts(r.get("start_time_utc"))            # FIRST and ONLY field read before the F cut
        if t is None:
            self._count("start_unparseable")
            return
        if t < F:
            self._count("before_F_dropped_unread")
            return
        sport, mt = r.get("sport"), r.get("market_type")
        if FAMILIES.get(sport) != mt:
            self._count("other_family")
            return
        ts = parse_ts(r.get("ts_utc"))
        if ts is None or ts >= t:
            self._count("not_pre_game_or_ts_unparseable")   # PREREG: pre-game shadow rows only (row time strictly before kickoff)
            return
        if r.get("y") is None and r.get("event_ticker") is not None:
            self.unsettled[rr.game_id(r)] = self.unsettled.get(rr.game_id(r), 0) + 1
        if any(r.get(k) is None for k in ("market_ticker", "run_id", "event_ticker", "yes_bid", "yes_ask", "y", "mid")):
            self._count("missing_or_unsettled")          # an unsettled row (no y) never blocks a settled duplicate, as retro_route.dedupe
            return
        try:
            bid, ask = float(r["yes_bid"]), float(r["yes_ask"])
            float(r["y"])
        except (TypeError, ValueError):
            self._count("missing_or_unsettled")
            return
        if not (0.0 < bid < ask < 1.0):                  # retro_route.dedupe: two-sided, uncrossed quote only
            self._count("crossed_or_one_sided")
            return
        k = hashlib.blake2b(("%s\x1f%s" % (r["market_ticker"], r["run_id"])).encode(), digest_size=8).digest()
        if k in self._seen:                              # first seen wins, as retro_route.dedupe (setdefault)
            self._count("duplicate_ticker_run")
            return
        self._seen.add(k)
        g = rr.game_id(r)
        has, net = position_net(r, self.with_outcome)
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

    # ---- views
    def _complete(self, g, a):
        if not self.unsettled.get(g):
            return True
        return self.now is not None and self.now.timestamp() >= a[0] + UNSETTLED_GRACE_H * 3600

    def positioned(self):
        """[(start_epoch, game_id, sport, n_pos, mean_net)] for games with a position, in start order (ties by game id)."""
        out = [(a[0], g, a[1], a[2], (a[3] / a[2]) if self.with_outcome else None) for g, a in self.games.items() if a[2] > 0 and self._complete(g, a)]
        out.sort(key=lambda x: (x[0], x[1]))
        return out

    def counts(self):
        pos = self.positioned()
        per = {s: {"games": 0, "games_with_position": 0, "positions": 0} for s in FAMILIES}
        for g, a in self.games.items():
            per[a[1]]["games"] += 1
            if a[2]:
                per[a[1]]["games_with_position"] += 1
                per[a[1]]["positions"] += a[2]
        return {"games_settled": len(self.games), "games_with_position": len(pos),
                "games_without_position": len(self.games) - len(pos), "per_family": per, "rows": dict(sorted(self.stats.items()))}


def _nhl_key(r) -> bytes:
    return hashlib.blake2b(("%s\x1f%s" % (r.get("market_ticker"), r.get("run_id"))).encode(), digest_size=8).digest()


def _files(d, pattern):
    return sorted({str(p) for p in io_jsonl.ledger_files(Path(d), pattern)} | set(io_jsonl.jsonl_files(Path(d), pattern)))


def stream_nhl(nhl_dir, pool: Pool) -> Pool:
    """Amendment 1 (GG-2169): NHL quotes live in ``data/shadow/nhl`` and results beside them in ``settled/`` as ``outcome``, joined here on
    (market_ticker, run_id). A quote with no result goes in without ``y``, so the 48 h rule treats it like any other unsettled row."""
    y = {}
    for f in _files(Path(nhl_dir) / "settled", "NHL_PUCK_LINE*.jsonl"):
        for r in io_jsonl.iter_ledger_rows(f):
            t = parse_ts(r.get("start_time_utc")) if isinstance(r, dict) else None
            if t is not None and t >= F and r.get("outcome") is not None:
                y.setdefault(_nhl_key(r), r["outcome"])
    for f in _files(nhl_dir, "NHL_PUCK_LINE*.jsonl"):
        for r in io_jsonl.iter_ledger_rows(f):
            t = parse_ts(r.get("start_time_utc")) if isinstance(r, dict) else None
            pool.add({**r, "y": y.get(_nhl_key(r))} if t is not None and t >= F else r)
    return pool


def stream(shadow_dir, pool: Pool, nhl_dir=None) -> Pool:
    settled = Path(shadow_dir) / "settled"
    for f in sorted({str(p) for p in io_jsonl.ledger_files(settled, "*.jsonl")} | set(io_jsonl.jsonl_files(settled, "*.jsonl"))):
        for r in io_jsonl.iter_ledger_rows(f):
            pool.add(r)
    return stream_nhl(nhl_dir, pool) if nhl_dir else pool


# ---------------------------------------------------------------------------------------------------------------- looks
def looks_written(looks_dir):
    d = Path(looks_dir)
    return sorted(int(p.stem.split("_")[1]) for p in d.glob("LOOK_*.json")) if d.is_dir() else []


def look_path(looks_dir, k):
    return Path(looks_dir) / ("LOOK_%d.json" % k)


def schedule(pos, n_looks=N_LOOKS):
    """Per look: n, whether n is reached, and (when reached) the moment it opens. `pos` is Pool.positioned()."""
    out = []
    for k, n in enumerate(n_looks, 1):
        if len(pos) >= n:
            out.append({"look": k, "n": n, "reached": True, "opens_utc": look_moment(datetime.fromtimestamp(pos[n - 1][0], timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")})
        else:
            out.append({"look": k, "n": n, "reached": False, "opens_utc": None, "games_short": n - len(pos)})
    return out


def gate(k, pos, now: datetime, written, n_looks=N_LOOKS):
    """Raise Refusal unless look k is the next unread look, n is reached and today (UTC) is on or after its opening moment."""
    if k < 1 or k > len(n_looks):
        raise Refusal("look %s is not one of 1..%d" % (k, len(n_looks)))
    if k > 1 and (k - 1) not in written:
        raise Refusal("look %d needs look %d read first (looks are read in order)" % (k, k - 1))
    n = n_looks[k - 1]
    if len(pos) < n:
        raise Refusal("look %d needs n >= %d games with a position; %d so far (%d short)" % (k, n, len(pos), n - len(pos)))
    opens = look_moment(datetime.fromtimestamp(pos[n - 1][0], timezone.utc))
    if now < opens:
        raise Refusal("look %d opens %s (first Tuesday %02d:00Z on or after the day game %d started); now is %s"
                      % (k, opens.strftime("%Y-%m-%dT%H:%MZ"), LOOK_HOUR_UTC, n, now.strftime("%Y-%m-%dT%H:%MZ")))
    return opens


def statistic(game_means):
    """Equal-weight mean over games, running sd, z = mean / (s / sqrt n), 90% game-clustered bootstrap interval (seed 111)."""
    n = len(game_means)
    mean = sum(game_means) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in game_means) / (n - 1)) if n >= MIN_SD_GAMES else float("nan")
    z = mean / (sd / math.sqrt(n)) if sd and sd > 0 else float("nan")
    _, lo, hi, _p = rr.boot_ci({i: [x] for i, x in enumerate(game_means)}, n=BOOT_N, seed=BOOT_SEED, alpha=ALPHA)
    return {"mean_net_per_contract": mean, "sd_per_game": sd, "z": z, "interval90_lo": lo, "interval90_hi": hi,
            "smallest_net_80pct_power": 2.485 * sd / math.sqrt(n) if sd == sd else None}


def do_look(shadow_dir, looks_dir, k, now: datetime, n_looks=N_LOOKS, boundaries=BOUNDARIES, *, nhl_dir=None):
    written = looks_written(looks_dir)
    if k is not None and k in written:                                   # once-guard BEFORE any ledger is opened
        raise AlreadyRead("look %d is already written (%s); a look is read once" % (k, look_path(looks_dir, k)))
    if k is None:
        k = len(written) + 1
        if k > len(n_looks):
            raise AlreadyRead("all %d looks are written" % len(n_looks))
    if k > 1 and (k - 1) not in written:
        raise Refusal("look %d needs look %d read first (looks are read in order)" % (k, k - 1))
    pool = stream(shadow_dir, Pool(with_outcome=True, now=now), nhl_dir)
    pos = pool.positioned()
    opens = gate(k, pos, now, written, n_looks)
    n = n_looks[k - 1]
    cut = pos[:n]                                                        # exactly the first n games in start order; a late read adds none
    st = statistic([c[4] for c in cut])
    last_start = datetime.fromtimestamp(cut[-1][0], timezone.utc)
    doc = {"hypothesis": "H-POOLED-1", "prereg": PREREG, "look": k, "n": n, "boundary_z": boundaries[k - 1],
           "read_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "opened_utc": opens.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "F_utc": F.strftime("%Y-%m-%dT%H:%M:%SZ"), "last_game_start_in_cut_utc": last_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "statistic": "pooled MODEL_FADE, equal-weight mean over games of the per-game mean net per contract after the exact taker fee, held to settlement",
           **st, "boundary_crossed": bool(st["z"] == st["z"] and st["z"] >= boundaries[k - 1]),
           "counts": {**pool.counts(), "games_in_cut": n, "games_settled_beyond_cut_not_scored": len(pos) - n},
           "not_here": "no per-leaf number, no RIDE / FADE / MOMENTUM net, no per-family mean; CLV is secondary and is not computed here"}
    path = look_path(looks_dir, k)
    try:                                                                 # the default dir is inside 12_EXPLORATORY: go through its write fence
        path = safe_out(path)
    except PermissionError:                                              # an explicit --looks-dir elsewhere (fixtures): same exclusive create
        path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path), "x") as fh:                                     # exclusive create: a second writer fails, never overwrites
        json.dump(doc, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return doc


def do_counts(shadow_dir, now: datetime, looks_dir=LOOKS_DIR, n_looks=N_LOOKS, *, nhl_dir=None):
    pool = stream(shadow_dir, Pool(with_outcome=False, now=now), nhl_dir)
    pos = pool.positioned()
    return {"mode": "counts_only", "hypothesis": "H-POOLED-1", "F_utc": F.strftime("%Y-%m-%dT%H:%M:%SZ"), "now_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "looks_written": looks_written(looks_dir), "schedule": schedule(pos, n_looks), **pool.counts(),
            "note": "counts only; no statistic is computed in this mode"}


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
    ap.add_argument("--nhl", default=str(REPO / "data" / "shadow" / "nhl"), help="NHL quotes, with settled/ beside them (Amendment 1)")
    ap.add_argument("--looks-dir", default=str(REPO / LOOKS_DIR))
    ap.add_argument("--counts", action="store_true", help="counts only (safe any time)")
    ap.add_argument("--look", nargs="?", const=0, type=int, default=None, help="the look (window task, look day only); no number = the next unread look")
    ap.add_argument("--now", default=None, help="test hook: ISO UTC time to use as now")
    a = ap.parse_args(argv)
    if a.counts == (a.look is not None):
        ap.error("give exactly one of --counts or --look")
    now = parse_ts(a.now) if a.now else datetime.now(timezone.utc)
    try:
        if a.counts:
            out = do_counts(a.shadow, now, a.looks_dir, nhl_dir=a.nhl)
        else:
            out = do_look(a.shadow, a.looks_dir, a.look or None, now, nhl_dir=a.nhl)
    except Refusal as e:
        print(json.dumps({"refused": str(e)}))
        return 2
    except AlreadyRead as e:
        print(json.dumps({"already_read": str(e)}))
        return 3
    out["peak_rss_mb"] = _rss_mb()
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
