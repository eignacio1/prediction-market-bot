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
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import anchor as A, legs as L, price as P, quotes as Q
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.quant.inference import cluster_bootstrap
from prediction_market_bot.quant.props_candles import make_fetch

SD_M = {"nba": 13.0, "nfl": 13.5, "nhl": 2.4}      # NHL (W166.5): goal margin sd ~2.4, total mean ~6.0 / sd ~2.4: generic league-scoring shape from before the season, fixed a priori, never fitted on outcomes
MU_T = {"nba": 225.0, "nfl": 45.0, "nhl": 6.0}
SD_T = {"nba": 18.0, "nfl": 10.5, "nhl": 2.4}
N = 20000
FLOORS = (0.05, 0.10, 0.25)
SERIES = {"nba": ["GAME", "SPREAD", "TOTAL", "TEAMTOTAL"], "nfl": ["GAME", "SPREAD", "TOTAL", "TEAMTOTAL"], "nhl": ["GAME", "SPREAD", "TOTAL", "TEAMTOTAL"]}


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
    if sp == "nhl":                                       # goals cannot be negative; a regulation tie is broken by one credited goal (OT / shootout), as Kalshi settles it
        h, a = np.maximum(h, 0), np.maximum(a, 0)
    if sp in ("nba", "nhl"):                              # no ties in NBA / NHL settlement: break them like board_draws_nba does
        tie = h == a
        up = r.random(N) < 0.5
        h = np.where(tie & up, h + 1, h)
        a = np.where(tie & ~up, a + 1, a)
    return GameDraws(h, a, {}, sport=sp, game_id=f"{sp}:{game['suffix']}", model_id="standin_generic_shape", as_of=game["decision"])


def _sealed_spread(g, spread_cap):
    """W167.4: True when this game's handicap line is sealed (H-POOLED-1, tips at or after ``spread_cap``): no settlement read, no leg scored."""
    return bool(spread_cap) and g["tip"] >= spread_cap


def settle_one(g, cache, fetch, spread_cap=None):
    """Fill ``cache`` with Kalshi's own settlement of every game-line event of ``g`` (already-cached events are not fetched again)."""
    for fam in SERIES[g["sport"]]:
        if fam == "SPREAD" and _sealed_spread(g, spread_cap):
            continue
        ev = f"KX{g['sport'].upper()}{fam}-{g['suffix']}"
        if ev in cache:
            continue
        got = {}
        for path in ("/markets", "/historical/markets"):          # settled events older than the live cutoff are served only by /historical
            d = fetch(f"{path}?event_ticker={ev}&limit=200")
            got.update({m["ticker"]: m.get("result") for m in (d or {}).get("markets", [])})
        cache[ev] = got or None


def settlements(games, cache_path, spread_cap=None):
    cache = json.load(open(cache_path)) if cache_path and os.path.exists(cache_path) else {}
    fetch = make_fetch(sleep=0.25)
    for g in games:
        settle_one(g, cache, fetch, spread_cap)
    if cache_path:
        json.dump(cache, open(safe_out(cache_path), "w"))
    return cache


def code_tag():
    """A short hash of the code and frozen artifact a cached per-game record depends on: a record made by other code is never reused."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "..", "..", "src", "prediction_market_bot")
    files = [os.path.join(here, "acceptance.py"), os.path.join(here, "engine_draws.py")]
    for d in ("board_draws", "nhl_engine"):
        dd = os.path.join(src, d)
        files += sorted(os.path.join(dd, f) for f in os.listdir(dd) if f.endswith(".py")) if os.path.isdir(dd) else []
    files += [os.path.join(here, "..", "..", "models", "nhl_engine_board_v1.json.sha256")]
    h = hashlib.sha256()
    for f in files:
        if os.path.exists(f):
            h.update(os.path.basename(f).encode())
            h.update(open(f, "rb").read())
    return h.hexdigest()[:16]


def load_records(path, tag):
    """{suffix: record} from a JSONL checkpoint whose first line carries ``tag``; a different tag (other code) means start over."""
    if not path or not os.path.exists(path):
        return {}
    with open(path) as fh:
        head = fh.readline()
        try:
            if json.loads(head).get("tag") != tag:
                return {}
        except ValueError:
            return {}
        out = {}
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:                               # a torn last line from a killed run: that game is redone
                continue
            out[r["suffix"]] = r
    return out


def ll(p, y):
    p = min(max(p, 0.005), 0.995)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def main(argv=None, source=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("coverage"); ap.add_argument("--out", required=True); ap.add_argument("--cache")
    ap.add_argument("--draws", default="standin")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sport", choices=["nba", "nfl", "nhl"], help="score one sport only (the engine runs are one box request per sport)")
    ap.add_argument("--corr", help="NBA only: a joint_version id (w161_4_nba_a); its draws are anchored the same way and scored as a second column")
    ap.add_argument("--alt", choices=["standin"], help="a second column: the generic-shape stand-in anchored to the same main lines (anchored_standin); with --draws engine this is engine vs stand-in")
    ap.add_argument("--rows-cache", help="W166.5: JSONL checkpoint of one record per game (resumable; settlements are fetched lazily, per admitted game, and saved as they come)")
    ap.add_argument("--deadline-s", type=float, default=0.0, help="stop starting new games after this many seconds and print STATUS: INCOMPLETE (a rerun resumes from --rows-cache)")
    ap.add_argument("--spread-cap", help="W167.4: games tipping at or after this ISO time have no spread / puck-line settlement read and no spread leg scored (H-POOLED-1)")
    ap.add_argument("--ml-holdout", action="store_true", help="W167.4: also score the moneyline legs, with every column anchored on the main spread and total ONLY")
    a = ap.parse_args(argv)
    if a.corr and a.alt:
        ap.error("--corr and --alt are two different second columns; give one")
    t_start = time.time()
    deadline = t_start + a.deadline_s if a.deadline_s else None
    cov = json.load(open(a.coverage))
    admit_in_loop = bool(cov.get("admit_in_loop"))           # NHL: the 3-main-lines + held-out-leg check runs here, before any settlement is read
    games = [g for g in cov["games"] if not a.sport or g["sport"] == a.sport]
    games = sorted(games, key=lambda g: g["decision"])[: a.limit or None]
    assert all(g["tip"] < cov["floor"] for g in games)
    alt_fn, alt_name = None, None
    if a.draws == "standin":
        draws_fn = standin
    elif a.draws == "engine":
        sys.path.insert(0, os.path.dirname(__file__))
        import engine_draws as ED
        assert a.sport, "--draws engine needs --sport"
        draws_fn = ED.make(a.sport, source=source)
        if a.corr:
            alt_fn, alt_name = ED.make(a.sport, a.corr), "anchored_corr"
    else:
        draws_fn = getattr(importlib.import_module(a.draws.split(":")[0]), a.draws.split(":")[1])
    if a.alt == "standin":
        alt_fn, alt_name = standin, "anchored_standin"
    lazy = bool(a.rows_cache)
    if lazy:
        cache = json.load(open(a.cache)) if a.cache and os.path.exists(a.cache) else {}
        fetch = make_fetch(sleep=0.25)
    else:
        cache = settlements(games, a.cache, *([a.spread_cap] if a.spread_cap else []))
    tag = code_tag() + (f"|cap={a.spread_cap}|ml={a.ml_holdout}" if a.spread_cap or a.ml_holdout else "")
    recs = load_records(a.rows_cache, tag) if lazy else {}
    if lazy and not recs:                                    # a new (or other-code) checkpoint: start the file with its tag
        with open(safe_out(a.rows_cache), "w") as fh:
            fh.write(json.dumps({"tag": tag}) + "\n")
    if lazy:
        print(f"[accept] checkpoint {a.rows_cache}: {len(recs)} of {len(games)} games already done (code tag {tag})", flush=True)
    todo_left = 0
    last_day = None
    for i, gm in enumerate(games):
        sp = gm["sport"]
        if gm["suffix"] in recs:
            continue
        if deadline and time.time() > deadline:
            todo_left = sum(1 for x in games[i:] if x["suffix"] not in recs)
            break
        rss = _rss_mb()
        if i % 20 == 0:
            print(f"[accept] game {i}/{len(games)} {gm['suffix']} rss={rss:.0f}MB t={time.time() - t_start:.0f}s", flush=True)
        if rss > RSS_LIMIT_MB:                               # W165.3: say so, with what was done, instead of being killed silently by the box's scope
            import gc
            Q.clear_cache(); gc.collect()
            if _rss_mb() > RSS_LIMIT_MB:
                if lazy and a.cache:
                    json.dump(cache, open(safe_out(a.cache), "w"))
                raise MemoryError(f"rss {_rss_mb():.0f} MB over the {RSS_LIMIT_MB} MB self-limit at game {i}/{len(games)} ({gm['suffix']}); stopping before the box scope kills it"
                                  + (f"; {len(recs)} games are checkpointed, a rerun resumes" if lazy else ""))
        if gm["decision"][:10] != last_day:              # memory: one archive day at a time (the quote cache otherwise holds every day it has read)
            Q.clear_cache(); last_day = gm["decision"][:10]
        tickers = gm["tickers"]                              # the archive's own tickers for the event (quotes never depend on the settlement listing)
        qs = Q.quotes_at(tickers, gm["decision"], max_age_s=Q.DEFAULT_MAX_AGE_S, root=a.root)
        main_q = A.select_main(qs)
        main_list = main_q["ml"] + main_q["spread"] + main_q["total"]
        main_t = {q.ticker for q in main_list}
        rec = dict(suffix=gm["suffix"], sport=sp, outcome="scored", rows=[])
        if admit_in_loop:
            held = [q for q in qs if q.ticker not in main_t and Q.two_sided(q) and L.parse_ticker(q.ticker).period is None
                    and L.parse_ticker(q.ticker).kind in ("spread", "total", "team_total")]
            if not (main_q["ml"] and main_q["spread"] and main_q["total"]):
                rec["outcome"] = "not_admissible:missing_main_line"
            elif not held:
                rec["outcome"] = "not_admissible:no_held_out_leg"
        if rec["outcome"] == "scored":
            if lazy:
                settle_one(gm, cache, fetch, *([a.spread_cap] if a.spread_cap else []))
                if a.cache and len(recs) % 10 == 0:
                    json.dump(cache, open(safe_out(a.cache), "w"))
            res = {}
            for fam in SERIES[sp]:
                res.update(cache.get(f"KX{sp.upper()}{fam}-{gm['suffix']}") or {})
            before = Counter(getattr(draws_fn, "skips", {}))
            g = draws_fn(gm)
            if g is None:                                     # engine could not build this game: counted, never replaced by a stand-in
                rec["outcome"] = "skipped_engine"
                rec["skip_reason"] = next(iter((Counter(getattr(draws_fn, "skips", {})) - before).elements()), "unknown")
            else:
                gc = alt_fn(gm) if alt_fn else None
                t0 = time.time()
                r = A.anchor(g, main_list, decision_ts=gm["decision"], ess_floor=1.0, max_age_s=Q.DEFAULT_MAX_AGE_S)
                rec["seconds"] = time.time() - t0
                rec["status"] = r.status
                a_ess = r.ess if r.status == "ok" else r.residuals.get("info:attempt_ess")
                rec["ess_frac"] = None if a_ess is None else a_ess / g.n
                floor = A.default_ess_floor(g.n)
                w = r.w if (r.status == "ok" and r.ess >= floor) else None
                rec["fallback_at_default_floor"] = bool(r.status == "ok" and r.ess < floor)
                wc = None
                if gc is not None:
                    rc = A.anchor(gc, main_list, decision_ts=gm["decision"], ess_floor=1.0, max_age_s=Q.DEFAULT_MAX_AGE_S)
                    wc = rc.w if (rc.status == "ok" and rc.ess >= A.default_ess_floor(gc.n)) else None
                    rec["alt_status"] = rc.status
                w_ml = wc_ml = None
                if a.ml_holdout:                              # W167.4: the moneyline is held out; anchor on the other main lines only
                    other = main_q["spread"] + main_q["total"]
                    rm = A.anchor(g, other, decision_ts=gm["decision"], ess_floor=1.0, max_age_s=Q.DEFAULT_MAX_AGE_S)
                    w_ml = rm.w if (rm.status == "ok" and rm.ess >= floor) else None
                    if gc is not None:
                        rmc = A.anchor(gc, other, decision_ts=gm["decision"], ess_floor=1.0, max_age_s=Q.DEFAULT_MAX_AGE_S)
                        wc_ml = rmc.w if (rmc.status == "ok" and rmc.ess >= A.default_ess_floor(gc.n)) else None
                for q in qs:
                    if not Q.two_sided(q) or res.get(q.ticker) not in ("yes", "no"):
                        continue
                    l = L.parse_ticker(q.ticker)
                    ml = a.ml_holdout and l.kind == "ml"
                    if l.period is not None or (not ml and (q.ticker in main_t or l.kind not in ("spread", "total", "team_total"))):
                        continue
                    if l.kind == "spread" and _sealed_spread(gm, a.spread_cap):
                        continue
                    wa, wb = (w_ml, wc_ml) if ml else (w, wc)
                    y = 1.0 if res[q.ticker] == "yes" else 0.0
                    pr = P.price_leg(g, l)["p"]
                    pa = P.price_leg(g, l, wa)["p"] if wa is not None else pr
                    mid = (q.yes_bid + q.yes_ask) / 2
                    row = dict(game=gm["suffix"], sport=sp, kind=l.kind, ticker=q.ticker, y=y, anchored=pa, raw=pr, mid=mid, anchored_used=wa is not None)
                    if gc is not None:
                        row[alt_name] = P.price_leg(gc, l, wb)["p"] if wb is not None else P.price_leg(gc, l)["p"]
                    rec["rows"].append(row)
        recs[gm["suffix"]] = rec
        if lazy:
            with open(safe_out(a.rows_cache), "a") as fh:
                fh.write(json.dumps(rec) + "\n")
    if lazy and a.cache:
        json.dump(cache, open(safe_out(a.cache), "w"))
    if todo_left:
        print(f"STATUS: INCOMPLETE {len(recs)} of {len(games)} games done, {todo_left} left; request the same key again (checkpoint {a.rows_cache}, {time.time() - t_start:.0f}s used)", flush=True)
        return "INCOMPLETE"
    skip_reasons = Counter()
    rows, esss, stat, times, skipped, admission = [], defaultdict(list), defaultdict(lambda: defaultdict(int)), [], defaultdict(int), defaultdict(lambda: defaultdict(int))
    for gm in games:
        rec = recs[gm["suffix"]]
        sp = rec["sport"]
        if rec["outcome"].startswith("not_admissible"):
            admission[sp][rec["outcome"].split(":", 1)[1]] += 1
            continue
        admission[sp]["admitted"] += 1
        if rec["outcome"] == "skipped_engine":
            skipped[sp] += 1
            skip_reasons[rec.get("skip_reason", "unknown")] += 1
            continue
        times.append(rec["seconds"])
        stat[sp][rec["status"]] += 1
        if rec["ess_frac"] is not None:
            esss[sp].append(rec["ess_frac"])
        if rec["fallback_at_default_floor"]:
            stat[sp]["fallback_at_default_floor"] += 1
        rows += rec["rows"]
    times = times or [float("nan")]                      # W165.3: zero built games (every game a counted skip) is a report, not a ValueError
    out = dict(status="COMPLETE", draws=a.draws, corr=a.corr, alt=a.alt, n_games=len(games), games_skipped=dict(skipped), skip_reasons=dict(skip_reasons),
               admission={k: dict(v) for k, v in admission.items()} if admit_in_loop else None, n_legs=len(rows), anchor_status={k: dict(v) for k, v in stat.items()},
               anchor_seconds_mean=float(np.nanmean(times)) if not np.isnan(times).all() else None, anchor_seconds_max=float(np.nanmax(times)) if not np.isnan(times).all() else None, maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e6 if sys.platform == "darwin" else 1e3),
               ess_share={sp: {q: float(np.quantile(v, q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95)} for sp, v in esss.items()},
               fallback_share_by_floor={sp: {str(f): float(np.mean([e < f for e in v])) for f in FLOORS} for sp, v in esss.items()}, tables={})
    for key in ["all"] + sorted({r["sport"] for r in rows}):
        for kind in ["all", "spread", "total", "team_total"] + (["ml"] if a.ml_holdout else []):
            rs = [r for r in rows if (key == "all" or r["sport"] == key) and (kind == "all" or r["kind"] == kind)]
            if not rs:
                continue
            t = dict(legs=len(rs), games=len({r["game"] for r in rs}))
            has_alt = bool(alt_name) and all(alt_name in r for r in rs)
            cols = ["anchored", "raw", "mid"] + ([alt_name] if has_alt else [])
            for m in cols:
                t[f"logloss_{m}"] = float(np.mean([ll(r[m], r["y"]) for r in rs]))
                t[f"brier_{m}"] = float(np.mean([(min(max(r[m], 0.005), 0.995) - r["y"]) ** 2 for r in rs]))
            pairs = [("anchored", "mid"), ("anchored", "raw")]
            if has_alt:
                pairs += [(alt_name, "mid"), (alt_name, "anchored")] if a.corr else [(alt_name, "mid"), ("anchored", alt_name)]
            for loss, f in (("logloss", lambda p, y: ll(p, y)), ("brier", lambda p, y: (min(max(p, .005), .995) - y) ** 2)):
                for x, z in pairs:
                    by = defaultdict(list)
                    for r in rs:
                        by[r["game"]].append(f(r[x], r["y"]) - f(r[z], r["y"]))
                    mean, lo, hi = cluster_bootstrap(by, b=2000, alpha=0.10)
                    t[f"{loss}_diff_{x}_minus_{z}"] = [mean, lo, hi]
            out["tables"][f"{key}/{kind}"] = t
    json.dump(out, open(safe_out(a.out), "w"), indent=1)
    print("STATUS: COMPLETE")
    print(json.dumps({k: v for k, v in out.items() if k != "tables"}, indent=1))
    for k, t in out["tables"].items():
        print(k, {m: round(v, 4) if isinstance(v, float) else v for m, v in t.items() if not isinstance(v, list)})
        print("    diffs", {m: [round(x, 4) for x in v] for m, v in t.items() if isinstance(v, list)})
    return "COMPLETE"


if __name__ == "__main__":
    main()
