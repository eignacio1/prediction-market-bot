"""W161.2 item 4: ACCEPTANCE of the anchor on held-out quoted legs. REPORT ONLY, no verdict.

For each admissible game (coverage.py) at decision = tip - 1 h:
  1. quotes_at -> select_main -> anchor() sees ONLY the main lines (moneylines, main spread, main total): every other quote is held out.
  2. every held-out full-game leg with a two-sided quote (alt spread, alt total, team total) is priced three ways:
        anchored p (draws reweighted to the main lines) | raw p (same draws, uniform weights) | the leg's own mid (the bar)
     and scored on Kalshi's own settlement (result yes / no) of that exact market, so push / overtime / tie rules are the venue's.
  3. log loss and Brier per leg, game-clustered 90% intervals (quant.inference.cluster_bootstrap) on the DIFFERENCES.
Draws source (``--draws``):
  standin  a GENERIC-SHAPE draw set, NOT an engine: margin ~ N(0, SD_M), total ~ N(MU_T, SD_T), independent, integer scores, constants fixed
           a priori per sport below (never fitted on outcomes). It carries no game-level information, so its RAW p is the league prior;
           the anchored p is then "market levels from the main lines + a generic shape", the baseline any engine's joint shape must beat.
  The engine draws (NBA ``board_draws_nba.BoardDrawsCache`` v4_pam, NFL ``nfl_game_draws``) need the 2026-27 feature stores that live on the
  box, not in a cloud checkout: ``--draws module:function`` (function(game dict) -> GameDraws) plugs them in; nothing else changes.
Settlement is read ONLY for games in the admissible population (tip before 2026-11-06T01:03Z).
Run: PYTHONPATH=src python3 12_EXPLORATORY/board_anchor/acceptance.py <PRICE_ARCHIVE> <coverage.json> --out result.json [--cache settle.json]
"""
import argparse, hashlib, importlib, json, math, os, resource, sys, time
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import anchor as A, legs as L, price as P, quotes as Q
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.quant.inference import cluster_bootstrap
from prediction_market_bot.quant.props_candles import make_fetch

SD_M = {"nba": 13.0, "nfl": 13.5}
MU_T = {"nba": 225.0, "nfl": 45.0}
SD_T = {"nba": 18.0, "nfl": 10.5}
N = 20000
FLOORS = (0.05, 0.10, 0.25)
SERIES = {"nba": ["GAME", "SPREAD", "TOTAL", "TEAMTOTAL"], "nfl": ["GAME", "SPREAD", "TOTAL", "TEAMTOTAL"]}


RSS_LIMIT_MB = float(os.environ.get("ACCEPT_RSS_LIMIT_MB", "340"))   # the box key's scope is MemoryMax=400M; stop 60 MB short and print why


def _rss_mb():
    """CURRENT resident set on the box (/proc); the peak where there is no /proc."""
    try:
        with open("/proc/self/statm") as f:
            return int(f.read().split()[1]) * os.sysconf("SC_PAGE_SIZE") / 1e6
    except OSError:                                          # no /proc (macOS): the peak is the best the stdlib gives, and only ever errs high
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e6 if sys.platform == "darwin" else 1e3)


def standin(game):
    s = int(hashlib.sha256(game["suffix"].encode()).hexdigest()[:8], 16)
    r = np.random.default_rng(s)
    sp = game["sport"]
    m = r.normal(0, SD_M[sp], N)
    t = r.normal(MU_T[sp], SD_T[sp], N)
    h, a = np.rint((t + m) / 2), np.rint((t - m) / 2)
    if sp == "nba":                                       # no ties in NBA settlement: break them like board_draws_nba does
        tie = h == a
        up = r.random(N) < 0.5
        h = np.where(tie & up, h + 1, h)
        a = np.where(tie & ~up, a + 1, a)
    return GameDraws(h, a, {}, sport=sp, game_id=f"{sp}:{game['suffix']}", model_id="standin_generic_shape", as_of=game["decision"])


def settlements(games, cache_path):
    cache = json.load(open(cache_path)) if cache_path and os.path.exists(cache_path) else {}
    fetch = make_fetch(sleep=0.25)
    for g in games:
        for fam in SERIES[g["sport"]]:
            ev = f"KX{g['sport'].upper()}{fam}-{g['suffix']}"
            if ev in cache:
                continue
            got = {}
            for path in ("/markets", "/historical/markets"):          # settled events older than the live cutoff are served only by /historical
                d = fetch(f"{path}?event_ticker={ev}&limit=200")
                got.update({m["ticker"]: m.get("result") for m in (d or {}).get("markets", [])})
            cache[ev] = got or None
    if cache_path:
        json.dump(cache, open(safe_out(cache_path), "w"))
    return cache


def ll(p, y):
    p = min(max(p, 0.005), 0.995)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("coverage"); ap.add_argument("--out", required=True); ap.add_argument("--cache")
    ap.add_argument("--draws", default="standin")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sport", choices=["nba", "nfl"], help="score one sport only (the engine runs are one box request per sport)")
    ap.add_argument("--corr", help="NBA only: a joint_version id (w161_4_nba_a); its draws are anchored the same way and scored as a second column")
    a = ap.parse_args(argv)
    cov = json.load(open(a.coverage))
    games = [g for g in cov["games"] if not a.sport or g["sport"] == a.sport]
    games = sorted(games, key=lambda g: g["decision"])[: a.limit or None]
    assert all(g["tip"] < cov["floor"] for g in games)
    corr_fn = None
    if a.draws == "standin":
        draws_fn = standin
    elif a.draws == "engine":
        sys.path.insert(0, os.path.dirname(__file__))
        import engine_draws as ED
        assert a.sport, "--draws engine needs --sport"
        draws_fn = ED.make(a.sport)
        corr_fn = ED.make(a.sport, a.corr) if a.corr else None
    else:
        draws_fn = getattr(importlib.import_module(a.draws.split(":")[0]), a.draws.split(":")[1])
    cache = settlements(games, a.cache)
    ev_tickers = {}
    rows, per_game, esss, stat, times = [], [], defaultdict(list), defaultdict(lambda: defaultdict(int)), []
    skipped, last_day = defaultdict(int), None
    for i, gm in enumerate(games):
        sp = gm["sport"]
        rss = _rss_mb()
        if i % 20 == 0:
            print(f"[accept] game {i}/{len(games)} {gm['suffix']} rss={rss:.0f}MB legs={len(rows)}", flush=True)
        if rss > RSS_LIMIT_MB:                               # W165.3: say so, with what was done, instead of being killed silently by the box's scope
            import gc
            Q.clear_cache(); gc.collect()
            if _rss_mb() > RSS_LIMIT_MB:
                raise MemoryError(f"rss {_rss_mb():.0f} MB over the {RSS_LIMIT_MB} MB self-limit at game {i}/{len(games)} ({gm['suffix']}); stopping before the box scope kills it")
        if gm["decision"][:10] != last_day:              # memory: one archive day at a time (the quote cache otherwise holds every day it has read)
            Q.clear_cache(); last_day = gm["decision"][:10]
        tickers = gm["tickers"]                              # the archive's own tickers for the event (quotes never depend on the settlement listing)
        res = {}
        for fam in SERIES[sp]:
            res.update(cache.get(f"KX{sp.upper()}{fam}-{gm['suffix']}") or {})
        qs = Q.quotes_at(tickers, gm["decision"], max_age_s=Q.DEFAULT_MAX_AGE_S, root=a.root)
        main_q = A.select_main(qs)
        main_list = main_q["ml"] + main_q["spread"] + main_q["total"]
        main_t = {q.ticker for q in main_list}
        g = draws_fn(gm)
        if g is None:                                     # engine could not build this game: counted, never replaced by a stand-in
            skipped[sp] += 1
            continue
        gc = corr_fn(gm) if corr_fn else None
        t0 = time.time()
        r = A.anchor(g, main_list, decision_ts=gm["decision"], ess_floor=1.0, max_age_s=Q.DEFAULT_MAX_AGE_S)
        times.append(time.time() - t0)
        stat[sp][r.status] += 1
        a_ess = r.ess if r.status == "ok" else r.residuals.get("info:attempt_ess")
        if a_ess is not None:
            esss[sp].append(a_ess / g.n)
        floor = A.default_ess_floor(g.n)
        w = r.w if (r.status == "ok" and r.ess >= floor) else None
        if r.status == "ok" and r.ess < floor:
            stat[sp]["fallback_at_default_floor"] += 1
        wc = None
        if gc is not None:
            rc = A.anchor(gc, main_list, decision_ts=gm["decision"], ess_floor=1.0, max_age_s=Q.DEFAULT_MAX_AGE_S)
            wc = rc.w if (rc.status == "ok" and rc.ess >= A.default_ess_floor(gc.n)) else None
        for q in qs:
            if q.ticker in main_t or not Q.two_sided(q) or res.get(q.ticker) not in ("yes", "no"):
                continue
            l = L.parse_ticker(q.ticker)
            if l.period is not None or l.kind not in ("spread", "total", "team_total"):
                continue
            y = 1.0 if res[q.ticker] == "yes" else 0.0
            pr = P.price_leg(g, l)["p"]
            pa = P.price_leg(g, l, w)["p"] if w is not None else pr
            mid = (q.yes_bid + q.yes_ask) / 2
            row = dict(game=gm["suffix"], sport=sp, kind=l.kind, ticker=q.ticker, y=y, anchored=pa, raw=pr, mid=mid, anchored_used=w is not None)
            if gc is not None:
                row["anchored_corr"] = P.price_leg(gc, l, wc)["p"] if wc is not None else P.price_leg(gc, l)["p"]
            rows.append(row)
    times = times or [float("nan")]                      # W165.3: zero built games (every game a counted skip) is a report, not a ValueError
    out = dict(draws=a.draws, corr=a.corr, n_games=len(games), games_skipped=dict(skipped), skip_reasons=dict(getattr(draws_fn, "skips", {})), n_legs=len(rows), anchor_status={k: dict(v) for k, v in stat.items()},
               anchor_seconds_mean=float(np.nanmean(times)) if not np.isnan(times).all() else None, anchor_seconds_max=float(np.nanmax(times)) if not np.isnan(times).all() else None, maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e6 if sys.platform == "darwin" else 1e3),
               ess_share={sp: {q: float(np.quantile(v, q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95)} for sp, v in esss.items()},
               fallback_share_by_floor={sp: {str(f): float(np.mean([e < f for e in v])) for f in FLOORS} for sp, v in esss.items()}, tables={})
    for key in ["all"] + sorted({r["sport"] for r in rows}):
        for kind in ["all", "spread", "total", "team_total"]:
            rs = [r for r in rows if (key == "all" or r["sport"] == key) and (kind == "all" or r["kind"] == kind)]
            if not rs:
                continue
            t = dict(legs=len(rs), games=len({r["game"] for r in rs}))
            cols = ["anchored", "raw", "mid"] + (["anchored_corr"] if a.corr and all("anchored_corr" in r for r in rs) else [])
            for m in cols:
                t[f"logloss_{m}"] = float(np.mean([ll(r[m], r["y"]) for r in rs]))
                t[f"brier_{m}"] = float(np.mean([(min(max(r[m], 0.005), 0.995) - r["y"]) ** 2 for r in rs]))
            for loss, f in (("logloss", lambda p, y: ll(p, y)), ("brier", lambda p, y: (min(max(p, .005), .995) - y) ** 2)):
                for x, z in [("anchored", "mid"), ("anchored", "raw")] + ([("anchored_corr", "mid"), ("anchored_corr", "anchored")] if "anchored_corr" in cols else []):
                    by = defaultdict(list)
                    for r in rs:
                        by[r["game"]].append(f(r[x], r["y"]) - f(r[z], r["y"]))
                    mean, lo, hi = cluster_bootstrap(by, b=2000, alpha=0.10)
                    t[f"{loss}_diff_{x}_minus_{z}"] = [mean, lo, hi]
            out["tables"][f"{key}/{kind}"] = t
    json.dump(out, open(safe_out(a.out), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "tables"}, indent=1))
    for k, t in out["tables"].items():
        print(k, {m: round(v, 4) if isinstance(v, float) else v for m, v in t.items() if not isinstance(v, list)})
        print("    diffs", {m: [round(x, 4) for x in v] for m, v in t.items() if isinstance(v, list)})



if __name__ == "__main__":
    main()
