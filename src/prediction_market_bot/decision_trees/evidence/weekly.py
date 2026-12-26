"""W121.1: the weekly look. Router v2's always-valid guarantee needs looks taken on schedule and CARRIED FORWARD.

One run = one cut (the latest Tuesday 10:00 UTC at or before `now`). Rows are box shadow rows settled through the cut,
grouped into whole-week looks (pipeline.look_index). Per sport and per map (v1, each candidate in `router_candidates`, plus
`board`: every arm on every row = what a refit router would earn) the saved State is advanced over the looks it has not
yet scored, in order, and saved again. Nothing is recomputed from scratch: the running e-process, the pending increment and
its frozen prior, and the posterior's leaf clusters all come from the previous look's state file.

A look already scored is never re-scored: a row that settles after its look was taken is COUNTED as late and left out of
that look (it would otherwise be chosen after seeing the outcome of the weekly cut). A week with no look taken is
reported (`missed_looks`, `catch_up`), never silently filled.

Wording: a leaf with no arm is "routed to no bet in this leaf yet"; nothing here closes a cell or a market.
"""
from __future__ import annotations

import collections
import glob
import json
import math
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot.decision_trees.candidate_arm import reader_arm
from prediction_market_bot.decision_trees.evidence import calendar as cal
from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.quant import retro_route as rr

SCHEMA = 1
BOARD = "board"
V1 = "v1"
SPLIT_FLAG = "PM_SPLIT_POOLING"  # W137.1: default OFF; off = series_of returns exactly the series it did before
SPLIT_PREFIX = "split:"
_NO_LEAF = (None, False, "", "unknown")
_COMPONENTS = re.compile(r"[>|]")   # separators of the PAM / archive composite leaves (home>away, family|opp, goalie|mix)


def split_pooling_on() -> bool:
    return os.environ.get(SPLIT_FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def split_leaves_of(row: dict) -> Dict[str, str]:
    """{split name: leaf} for the candidate splits a settled row carries. Reads only what the row already logs:
    router.filter_leaves (the filter-supply hook: PAM / archive leaves; absent until the hook lands), router.depth_leaves,
    and the leaves logged beside a candidate (nba_props prop_leaves; nfl_splits / nhl_depth split_leaves).
    A name present with value unknown stays in the dict (the split applies to the row's cell; the leaf is unknown)."""
    out: Dict[str, str] = {}
    rt = row.get("router") or {}
    for src, blk in (("filter", rt.get("filter_leaves")), ("depth", rt.get("depth_leaves"))):
        if isinstance(blk, dict):
            for k, v in blk.items():
                # W141.1: the PAM / archive filters log composite leaves ("unknown>unknown", "creator>unknown", "wing|unknown"). A
                # composite with an unknown component is not one of the registered leaves (PREREG: unknown is a reported count,
                # never a scored leaf), so it pools at the parent exactly like a plain "unknown". Only the filter block is touched.
                if v in _NO_LEAF or (src == "filter" and "unknown" in _COMPONENTS.split(str(v))):
                    out[f"{src}.{k}"] = "unknown"
                else:
                    out[f"{src}.{k}"] = str(v)
    cands = row.get("router_candidates")
    if isinstance(cands, dict):
        for cname, field in (("nba_props", "prop_leaves"), ("nfl_splits", "split_leaves"), ("nhl_depth", "split_leaves")):
            blk = (cands.get(cname) or {}).get(field) if isinstance(cands.get(cname), dict) else None
            if isinstance(blk, dict):
                for k, v in blk.items():
                    out[f"{cname}.{k}"] = "unknown" if v in _NO_LEAF else str(v)
    return out


def cut_of(now: datetime) -> datetime:
    """Latest Tuesday 10:00 UTC at or before now (the looks are whole weeks from LOOK_ANCHOR, itself such a Tuesday)."""
    now = now.astimezone(timezone.utc)
    wk = int((now - P.LOOK_ANCHOR).total_seconds() // (7 * 86400))
    return P.LOOK_ANCHOR + timedelta(weeks=wk)


def cut_look(cut: datetime) -> int:
    """First look index NOT yet complete at the cut: looks < this are scored."""
    return int(round((cut - P.LOOK_ANCHOR).total_seconds() / (7 * 86400)))


# ---------------------------------------------------------------- rows -> per-map observations

def _jl(path: str) -> Iterable[dict]:
    try:
        fh = open(path, "r", encoding="utf-8", errors="ignore")
    except OSError:
        return
    with fh:
        for line in fh:
            if line.strip():
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


# W137.4: the only row fields anything after the load reads (retro_route.dedupe / add_moves / leaf_key / game_id / arm_nets and
# series_of). A shadow row also carries its whole feature block and reasons; holding those for every settled row of every
# sport is what put this job at 736 MB RSS on a 984 MB box. A field absent on the row stays absent, so KeyError / skip
# behaviour downstream is unchanged.
_KEEP = ("market_ticker", "run_id", "ts_utc", "sport", "market_type", "band", "event_ticker", "start_time_utc",
         "mid", "yes_bid", "yes_ask", "p_yes", "y", "move")


# W149.3: candidate rows kept out of the series because their own arm is unknown (legacy nba_depth / nba_props) or unrecoverable
EXCLUDED_OWN_ARM: collections.Counter = collections.Counter()


_ARM_RECS: Dict[object, dict] = {}   # W175.3: one shared, never-mutated {"arm": a} per arm instead of one per row and map


def _arm_rec(a) -> dict:
    rec = _ARM_RECS.get(a)
    if rec is None:
        rec = _ARM_RECS[a] = {"arm": a}
    return rec


def _slim(r: dict) -> dict:
    out = {k: (sys.intern(v) if type(v) is str else v) for k in _KEEP if k in r for v in (r[k],)}
    rt = r.get("router")
    if rt is not None:
        out["router"] = _arm_rec(rt.get("arm")) if isinstance(rt, dict) else rt
    cands = r.get("router_candidates")
    if cands is not None:  # W147.2 / W149.3 (GG-2057): each candidate's own arm (map_arm), not the post-split arm
        if isinstance(cands, dict):
            slim_c = {}
            for n, c in cands.items():
                if not isinstance(c, dict):
                    slim_c[n] = c
                    continue
                a, st = reader_arm(n, c)  # None = a legacy row whose own arm is unknown: no observation, counted below
                if a is None:
                    EXCLUDED_OWN_ARM[f"{str(r.get('sport')).upper()}|{n}|{st}"] += 1
                slim_c[sys.intern(n)] = _arm_rec(a)
            out["router_candidates"] = slim_c
        else:
            out["router_candidates"] = cands
    return out


def _sources(shadow_dir: str, nhl_dir: str) -> List[Tuple[str, bool]]:
    """(ledger path, needs the NHL outcome join), in the order the rows are read."""
    return ([(p, False) for p in sorted(glob.glob(os.path.join(shadow_dir, "settled", "*.jsonl")))]
            + [(p, True) for p in sorted(glob.glob(os.path.join(nhl_dir, "NHL_*.jsonl")))])


def sport_groups(shadow_dir: str, nhl_dir: str) -> Dict[str, List[List[Tuple[str, bool]]]]:
    """W175.3: the ledgers by sport, then by market type (a ledger file holds one of each, read from its first row), so the
    weekly run holds one market type's rows at a time: the dedupe and the price move never cross a market type. A file with
    no readable row is left out: it has nothing to load."""
    groups: Dict[str, Dict[object, List[Tuple[str, bool]]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    for p, join in _sources(shadow_dir, nhl_dir):
        first = next((r for r in _jl(p) if r.get("sport") is not None), None)
        if first is not None:
            groups[str(first["sport"]).upper()][first.get("market_type")].append((p, join))
    return {sport: list(by_type.values()) for sport, by_type in groups.items()}


def load_rows(shadow_dir: str, nhl_dir: str, sources: Optional[List[Tuple[str, bool]]] = None) -> List[dict]:
    """Settled rows. NFL / NBA / MLB: <shadow_dir>/settled/*.jsonl (already carry `y`). NHL: raw <nhl_dir>/NHL_*.jsonl joined to
    <nhl_dir>/settled/ on (market_ticker, run_id) via `outcome`. `sources` (from sport_groups) loads only those ledgers and
    leaves the excluded-row counts to accumulate."""
    rows: List[dict] = []
    if sources is None:
        EXCLUDED_OWN_ARM.clear()
        sources = _sources(shadow_dir, nhl_dir)
    for p, join in sources:
        if not join:
            rows += [_slim(r) for r in _jl(p)]
            continue
        out = {}
        for q in glob.glob(os.path.join(nhl_dir, "settled", os.path.basename(p))):
            for r in _jl(q):
                out[(r.get("market_ticker"), r.get("run_id"))] = r.get("outcome")
        for r in _jl(p):
            y = out.get((r.get("market_ticker"), r.get("run_id")))
            if y is not None:
                r["y"] = float(y)
                rows.append(_slim(r))
    rows = rr.dedupe(rows)
    rr.add_moves(rows)
    return rows


def _drain(rows: list):
    """Yield the rows in order, dropping each from the list as it goes, so rows and observations are not both held whole."""
    rows.reverse()
    while rows:
        yield rows.pop()


def _only(nets: dict, arm: Optional[str]) -> dict:
    return {a: (x if a == arm else None) for a, x in nets.items()}


def series_of(rows: Iterable[dict], split_pooling: Optional[bool] = None, pot_arm: Optional[bool] = None) -> Dict[str, List[P.Obs]]:
    """-> {"<SPORT>|<map>": [Obs]}. A map's series holds, per row, only the arm THAT MAP chose (its nets for other arms are None),
    so its e-process scores the map's own routing; `board` keeps every arm on every row. Rows without a map's block are not
    in that map's series (the candidates exist only on rows logged since W120.2).

    split_pooling (None = read PM_SPLIT_POOLING, default off; W137.1): per split name f, one more series "<SPORT>|split:<f>"
    in which each row with a known leaf v sits at the CHILD node leaf_key + ("f=v",) of its parent leaf, and a row whose leaf
    is unknown sits at the parent itself. Rows partition between parent and children (no row is counted twice), every arm is
    scored as in `board`, and model.fit_tree pools each child toward its parent by the tau^2 the data gives that depth.

    pot_arm (None = read PM_POT_OF_GOLD_ARM, default off; W138.3): every row's nets gain POT_OF_GOLD (retro_route.extra_nets: the
    lottery-ticket side on pot-bucket rows, else None). Off: the nets are exactly arm_nets, as before."""
    on = split_pooling_on() if split_pooling is None else split_pooling
    pot = P.pot_arm_on() if pot_arm is None else pot_arm
    out: Dict[str, List[P.Obs]] = collections.defaultdict(list)
    keys: Dict[tuple, tuple] = {}   # W175.3: one tuple per distinct leaf key
    for r in rows:
        try:
            k, g, lk, nets = rr.leaf_key(r), rr.game_id(r), P.look_index(r["start_time_utc"]), rr.arm_nets(r)
        except (KeyError, ValueError, TypeError):
            continue
        if pot:
            try:
                nets = dict(nets, **{P.POT: rr.extra_nets(r)[P.POT]})
            except (KeyError, ValueError, TypeError):
                nets = dict(nets, **{P.POT: None})
        k, g = keys.setdefault(k, k), sys.intern(g)
        by_arm: Dict[object, dict] = {}

        def only(arm, nets=nets, by_arm=by_arm):   # W175.3: maps that chose the same arm on a row share one dict
            d = by_arm.get(arm)
            if d is None:
                d = by_arm[arm] = _only(nets, arm)
            return d

        sp = str(r["sport"]).upper()
        out[f"{sp}|{BOARD}"].append(P.Obs(k, g, lk, nets))
        v1 = (r.get("router") or {}).get("arm")
        if v1 is not None:
            out[f"{sp}|{V1}"].append(P.Obs(k, g, lk, only(v1)))
        cands = r.get("router_candidates")
        if isinstance(cands, dict):
            for name, rec in cands.items():
                if isinstance(rec, dict) and rec.get("arm") is not None:
                    out[f"{sp}|{name}"].append(P.Obs(k, g, lk, only(rec["arm"])))
        if on:
            for f, v in sorted(split_leaves_of(r).items()):
                out[f"{sp}|{SPLIT_PREFIX}{f}"].append(P.Obs(k if v == "unknown" else k + (f"{f}={v}",), g, lk, nets))
    return out


# ---------------------------------------------------------------- state files

def load_state(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            j = json.load(fh)
    except (OSError, ValueError):
        return {"schema": SCHEMA, "last_look": None, "series": {}, "routes": {}}
    if j.get("schema") != SCHEMA:
        raise ValueError(f"state schema {j.get('schema')} != {SCHEMA}: refusing to carry forward a state of another shape")
    return j


def save_state(path: str, j: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(j, fh, sort_keys=True)
    os.replace(tmp, path)


# ---------------------------------------------------------------- one look

def _leaf_id(k: tuple) -> str:
    return "|".join(str(x) for x in k)


def _calendar(res: P.Result, cfg: P.Config, obs_all: List[P.Obs], now_look: int) -> dict:
    """Weeks to the first earned arm for unarmed leaves whose best pooled mean is positive, at the last 4 weeks' game rate.
    Assumes the true net equals that leaf's current posterior mean (a design number, not a forecast)."""
    recent: Dict[tuple, set] = collections.defaultdict(set)
    for o in obs_all:
        if o.look >= now_look - 4:
            for d in range(2, len(o.key) + 1):
                recent[o.key[:d]].add(o.game)
    rows = []
    for k in res.leaf_keys():
        if res.route(k)["arm"] != "NO_BET":
            continue
        best = max([a for a in cfg.arms if a != P.POT], key=lambda a: res.fits[a].predict(k).mean)  # POT: see the pot calendar script
        post = res.fits[best].predict(k)
        c = res.clusters[best].get(k)
        if post.mean <= 0 or not c or c.games < 2 or not c.var_cr():
            continue
        nodes = [k[:d] for d in range(2, len(k) + 1)]
        nulls = P.node_null_sd(obs_all, best, 2)
        cross = []
        for n in nodes:
            ncl = P.node_clusters(obs_all, best, 2).get(n)
            np_ = res.fits[best].predict(n)
            if ncl is None or ncl.games < 2 or not ncl.var_cr() or np_.mean <= 0:
                continue
            vg = max(ncl.var_cr() or 0.0, sum(v * v for v in nulls.get(n, {}).values()) / ncl.rows ** 2) * ncl.games
            hist = res.log_e[best].get(n, [])
            w = cal.weeks_to_cross(hist[-1][1] if hist else 0.0, (np_.mean, np_.var), np_.mean, vg,
                                   len(recent.get(n, ())) / 4.0, alpha=cfg.alpha / len(nodes))
            if w is not None:
                cross.append(w)
        vg = c.var_cr() * c.games
        bar = cal.weeks_to_bar((post.mean, post.var), post.mean, vg, len(recent.get(k, ())) / 4.0, cfg.bar)
        if cross and bar is not None:
            rows.append({"leaf": _leaf_id(k), "best_arm": best, "assumed_net": round(post.mean, 5),
                         "weeks_to_arm": max(min(cross), bar)})
    ws = sorted(r["weeks_to_arm"] for r in rows)
    return {"leaves_that_can_earn": len(ws), "soonest_weeks": ws[0] if ws else None,
            "median_weeks": ws[len(ws) // 2] if ws else None, "assumption": "true net = the leaf's current posterior mean",
            "soonest": sorted(rows, key=lambda r: r["weeks_to_arm"])[:5]}


def look_series(name: str, state_json: Optional[dict], obs: List[P.Obs], upto: int, cfg: P.Config,
                prev_last: Optional[int] = None, taken: Optional[Dict[str, int]] = None,
                pot_first_look: Optional[int] = None) -> Tuple[dict, dict, dict, Dict[str, int]]:
    """-> (new state json, report, routes, rows taken per look). Scores the looks after `prev_last` (the last week any series took)
    and before `upto`; rows for a week at or before prev_last that were not in it when it was taken are late and score nowhere."""
    st = P.State.from_json(state_json) if state_json else P.State.new(cfg.arms)
    if P.POT in cfg.arms:  # W138.3: a state saved without the arm gets it empty; it is scored from pot_first_look on, never before
        st.extend_arms(cfg.arms)
        if st.pot_first_look is None:
            st.pot_first_look = pot_first_look
    new = [o for o in obs if o.look < upto and (prev_last is None or o.look > prev_last)]
    taken = dict(taken or {})
    now_by_look = collections.Counter(o.look for o in obs if prev_last is not None and o.look <= prev_last)
    late = sum(max(0, n - taken.get(str(lk), 0)) for lk, n in now_by_look.items())
    for lk, n in collections.Counter(o.look for o in new).items():
        taken[str(lk)] = n
    P.advance(st, new, cfg)
    res = P.result_of(st, cfg)
    routes, armed = {}, collections.Counter()
    for k in res.leaf_keys():
        r = res.route(k)
        routes[_leaf_id(k)] = r["arm"]
        armed[r["arm"]] += 1
    leaders = []
    for k in res.leaf_keys():
        for a in cfg.arms:
            le, who = res.path_log_e(k, a)
            if who is not None and le > 0:
                lead = {"leaf": _leaf_id(k), "arm": a, "log_e": round(le, 3), "e": round(math.exp(min(le, 50)), 2),
                        "p_pos": round(res.fits[a].predict(k).p_pos, 4), "mean": round(res.fits[a].predict(k).mean, 5)}
                if a == P.POT:  # EXP-POTEVID-001 judged n: >= 30 games and >= 5 winning contracts at the node that earned the claim
                    nst = st.bet.get(a, {}).get(who) or [0, 0, 0, 0, 0]
                    lead.update({"node_games": int(nst[3]), "node_wins": int(nst[4]), "below_judged_n": nst[3] < 30 or nst[4] < 5})
                leaders.append(lead)
    leaders.sort(key=lambda x: -x["log_e"])
    games = len({o.game for o in obs if o.look < upto})
    rep = {"series": name, "looks_in_state": len(st.looks), "last_look": st.looks[-1] if st.looks else None,
           "looks_scored_now": sorted({o.look for o in new}), "rows_scored_now": len(new), "games_total": games,
           "late_rows_not_scored": late, "leaves": len(routes), "leaves_with_arm": sum(v != "NO_BET" for v in routes.values()),
           "arms": dict(armed), "e_leaders": leaders[:5], "calendar": _calendar(res, cfg, [o for o in obs if o.look < upto], upto)}
    return st.to_json(), rep, routes, taken


# ---------------------------------------------------------------- the whole run

def run(shadow_dir: str, nhl_dir: str, out_dir: str, now: Optional[datetime] = None, cfg: Optional[P.Config] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    cfg = cfg or P.Config()
    cut = cut_of(now)
    upto = cut_look(cut)
    state_path = os.path.join(out_dir, "state.json")
    top = load_state(state_path)
    prev_last = top["last_look"]
    if prev_last is not None and prev_last >= upto - 1:
        return {"schema": SCHEMA, "cut_utc": cut.strftime("%Y-%m-%dT%H:%M:%SZ"), "skipped": "look already taken for this cut",
                "last_look": prev_last}
    report = {"schema": SCHEMA, "cut_utc": cut.strftime("%Y-%m-%dT%H:%M:%SZ"), "cut_look": upto, "previous_last_look": prev_last,
              "catch_up": prev_last is not None and (upto - prev_last) > 1,
              "prior": f"root N(0, {cfg.root_sd}^2); no sportsbook prior; bar {cfg.bar}; alpha {cfg.alpha}; min_inc_games {cfg.min_inc_games}",
              "rows_loaded": 0, "series": {}, "earned": [], "lost": []}
    prev_routes = top.get("routes", {})
    if P.POT in cfg.arms:  # EXP-POTEVID-001: forward-only; the first cut at which the arm is on fixes the first scored look, once
        top.setdefault("pot_first_look", upto)
        report["pot_first_look"] = top["pot_first_look"]
    EXCLUDED_OWN_ARM.clear()
    looks_seen: set = set()
    groups = sport_groups(shadow_dir, nhl_dir)
    for sport in sorted(groups):   # W175.3: one sport's observations at a time; series names start with the sport, so the order is unchanged
        all_series: Dict[str, List[P.Obs]] = collections.defaultdict(list)
        for sources in groups[sport]:
            rows = load_rows(shadow_dir, nhl_dir, sources)
            report["rows_loaded"] += len(rows)
            for name, obs in series_of(_drain(rows)).items():
                all_series[name] += obs
        looks_seen.update(o.look for s in all_series.values() for o in s
                          if o.look < upto and (prev_last is None or o.look > prev_last))
        for name in sorted(all_series):
            if name in report["series"]:   # a mixed-sport ledger would score a series twice: stop before the state is saved
                raise RuntimeError(f"series {name} appears under two sports' ledgers")
            meta = top.setdefault("rows_taken", {})
            sj, rep, routes, meta[name] = look_series(name, top["series"].get(name), all_series[name], upto, cfg, prev_last, meta.get(name),
                                                      top.get("pot_first_look"))
            top["series"][name] = sj
            report["series"][name] = rep
            for leaf, arm in routes.items():
                before = prev_routes.get(f"{name}#{leaf}", "NO_BET")
                if before == "NO_BET" and arm != "NO_BET":
                    report["earned"].append({"series": name, "leaf": leaf, "arm": arm})
                elif before != "NO_BET" and arm == "NO_BET":
                    report["lost"].append({"series": name, "leaf": leaf, "was": before})
                prev_routes[f"{name}#{leaf}"] = arm
        del all_series
    looks_present = sorted(looks_seen)
    expected = list(range((prev_last + 1) if prev_last is not None else (looks_present[0] if looks_present else upto), upto))
    report["looks_scored"] = looks_present
    report["missed_looks"] = [k for k in expected if k not in looks_present]  # a week with no settled rows: reported, never filled
    if EXCLUDED_OWN_ARM:  # W149.3: only when non-empty, so a corpus with no excluded legacy rows reports byte-identically to before
        report["candidate_rows_excluded_own_arm_unknown"] = dict(sorted(EXCLUDED_OWN_ARM.items()))
    top["routes"] = prev_routes
    top["last_look"] = upto - 1  # every complete week up to the cut was taken (a week with no rows is reported in missed_looks)
    report["leaders"] = sorted((dict(e, series=n) for n, r in report["series"].items() for e in r["e_leaders"]),
                               key=lambda x: -x["log_e"])[:10]
    stamp = cut.strftime("%Y-%m-%d")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, f"{stamp}.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1, sort_keys=True)
    with open(os.path.join(out_dir, f"{stamp}.md"), "w", encoding="utf-8") as fh:
        fh.write(summary(report))
    save_state(state_path, top)  # last: a crash before this leaves the previous state, so the look reruns, never half-applies
    return report


def week_lessons(rep: dict, source: str) -> List[dict]:
    """W183.4: the look's answer as lessons (one_machine shape): per series, the leaves holding an arm and the games behind
    them. Counts only, never a net. se is 0 because a count is read, not estimated."""
    out = []
    for name, r in sorted(rep["series"].items()):
        sport, series = name.split("|", 1)
        if not r["games_total"]:
            continue
        out.append({"layer": "quant", "name": f"evidence_leaves_with_arm:{series}", "sport": sport, "market": "*", "band": "*",
                    "value": r["leaves_with_arm"], "se": 0.0, "games": r["games_total"], "through": rep["cut_utc"][:10],
                    "source": source})
    return out


def _counts(rep: dict) -> dict:
    return {"rows": rep["rows_loaded"], "games": sum(r["games_total"] for n, r in rep["series"].items() if n.endswith("|" + BOARD)),
            "armed": sum(r["leaves_with_arm"] for r in rep["series"].values())}


def changed_line(rep: dict, before: Optional[dict]) -> str:
    """One line: what moved since the last look taken (`before` = its report). Row counts and evidence state only."""
    now = _counts(rep)
    if not before:
        return (f"First look on file: {now['rows']} rows loaded, {now['games']} games, {now['armed']} leaves with an arm; "
                "nothing earlier to compare.")
    old = _counts(before)
    return (f"Since last look: rows loaded {now['rows']} ({now['rows'] - old['rows']:+d}), games {now['games']} "
            f"({now['games'] - old['games']:+d}), leaves with an arm {now['armed']} ({now['armed'] - old['armed']:+d}); "
            f"earned {len(rep['earned'])}, back to no bet {len(rep['lost'])}.")


def read_back(rep: dict, out_dir: str) -> str:
    """The look's reader: appends its count lessons to <out_dir>/lessons.jsonl and returns the changed-since line."""
    stamp = rep["cut_utc"][:10]
    before = None
    for p in sorted(glob.glob(os.path.join(out_dir, "????-??-??.json")), reverse=True):
        if os.path.basename(p)[:10] < stamp:
            with open(p, "r", encoding="utf-8") as fh:
                before = json.load(fh)  # ledger-read-ok: one dated report of per-series summaries, not ledger rows
            break
    with open(os.path.join(out_dir, "lessons.jsonl"), "a", encoding="utf-8") as fh:  # append-only; newest `through` wins on read
        for row in week_lessons(rep, os.path.join(out_dir, f"{stamp}.json")):
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    return changed_line(rep, before)


def summary(rep: dict) -> str:
    L = [f"# Weekly look, cut {rep['cut_utc']}", ""]
    if rep.get("skipped"):
        return "\n".join(L + [f"Skipped: {rep['skipped']} (last look {rep['last_look']})."]) + "\n"
    L.append(f"Looks scored: {rep['looks_scored'] or 'none (no new settled rows)'}"
             + (f" · missed (no settled rows): {rep['missed_looks']}" if rep["missed_looks"] else "")
             + (" · CATCH-UP: more than one week since the last look" if rep["catch_up"] else ""))
    L += [f"Rows loaded: {rep['rows_loaded']}. Prior: {rep['prior']}.", "",
          "| series | games | leaves | with an arm | late rows | soonest to arm (weeks) |", "|---|---|---|---|---|---|"]
    for n, r in rep["series"].items():
        L.append(f"| {n} | {r['games_total']} | {r['leaves']} | {r['leaves_with_arm']} | {r['late_rows_not_scored']} "
                 f"| {r['calendar']['soonest_weeks']} |")
    L += ["", f"Earned an arm this look: {len(rep['earned'])}. Routed back to no bet: {len(rep['lost'])}.", ""]
    for e in rep["earned"][:10]:
        L.append(f"- earned: {e['series']} {e['leaf']} -> {e['arm']}")
    for e in rep["lost"][:10]:
        L.append(f"- no bet again: {e['series']} {e['leaf']} (was {e['was']})")
    L += ["", "E-value leaders (path-averaged e-process; arm needs e >= 1/alpha AND P(net>0) >= bar):"]
    for e in rep["leaders"]:
        L.append(f"- {e['series']} {e['leaf']} {e['arm']}: e={e['e']} P(net>0)={e['p_pos']} mean={e['mean']}")
    return "\n".join(L) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shadow-dir", default=os.environ.get("PM_SHADOW_DIR", "exp_output/PREGAME_SHADOW"))
    ap.add_argument("--nhl-dir", default="data/shadow/nhl")
    ap.add_argument("--out-dir", default="exp_output/EVIDENCE_WEEKLY")
    ap.add_argument("--now", help="override the clock (UTC ISO), for tests and replays")
    a = ap.parse_args(argv)
    now = P.parse_ts(a.now) if a.now else None
    rep = run(a.shadow_dir, a.nhl_dir, a.out_dir, now)
    print(summary(rep))
    if not rep.get("skipped"):
        print(read_back(rep, a.out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
