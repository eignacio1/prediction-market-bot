"""W173.6 score, per SPEC.md. usage: score.py rows | part1 | fit | judge
rows: data/quotes.jsonl -> nfl_rows.csv.gz (the committed compact table). part1: the serving map on 2025 (one look).
fit: challenger on 2025, frozen to leaf_map_nfl_challenger_w173_6.json (2026 outcomes not read). judge: challenger on 2026, once."""
import collections, csv, gzip, json, math, os, sys, zlib
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from prediction_market_bot.decision_trees.leaf_map import LeafMap, DEFAULT_MAP
from prediction_market_bot.quant import money, retro_route as rr, variance

rr.FEE_VERSION = None  # today's fee table, not the frozen W92 one
TABLE = os.path.join(HERE, "nfl_rows.csv.gz")
FROZEN = os.path.join(HERE, "leaf_map_nfl_challenger_w173_6.json")
MTYPE = {"SPREAD": "NFL_SPREAD", "TOTAL": "NFL_GAME_TOTAL"}
ARMS = ("RIDE", "FADE", "MOMENTUM")
Z80 = 0.8416  # one-sided lower 80%, the Wave 173 convention
SPLITS = ("wind", "qb_change", "rest_diff", "div_game", "wide_spread")
COLS = ("game_id", "season", "gameday", "week", "market_type", "band", "market_ticker", "event_ticker", "kind", "strike", "yes_bid", "yes_ask",
        "mid", "move", "y", "wind", "qb_change", "rest_diff", "div_game", "wide_spread")


def build_rows():
    games = list(csv.DictReader(open(os.path.join(HERE, "data", "games.csv"))))
    prev_qb, qbchg = {}, {}
    for g in sorted(games, key=lambda g: (g["gameday"], g["gametime"])):
        ch = 0
        for side in ("away", "home"):
            t, qb = g[side + "_team"], g[side + "_qb_id"]
            if qb:
                ch |= int(t in prev_qb and prev_qb[t] != qb)
                prev_qb[t] = qb
        qbchg[g["game_id"]] = ch
    G = {g["game_id"]: g for g in games}
    out = []
    for line in open(os.path.join(HERE, "data", "quotes.jsonl")):
        fam = json.loads(line)
        g = G[fam["game_id"]]
        mt = MTYPE[fam["family"]]
        windy = int(mt == "NFL_GAME_TOTAL" and g["roof"] in ("outdoors", "open") and g["wind"] != "" and float(g["wind"]) >= 10)
        for r in fam["rungs"]:
            prev = None
            for band in ("T1", "T2", "T3"):
                q = r["q"][band]
                if q is None:
                    prev = None
                    continue
                b, a = q
                mid = (a + b) / 2
                out.append({"game_id": g["game_id"], "season": g["season"], "gameday": g["gameday"], "week": g["week"], "market_type": mt, "band": band,
                            "market_ticker": r["ticker"], "event_ticker": fam["event"], "kind": r["kind"], "strike": r["strike"], "yes_bid": b, "yes_ask": a,
                            "mid": round(mid, 5), "move": "" if prev is None else round(mid - prev, 5), "y": int(r["result"] == "yes"), "wind": windy,
                            "qb_change": qbchg[g["game_id"]], "rest_diff": int(abs(int(g["away_rest"]) - int(g["home_rest"])) >= 3),
                            "div_game": int(g["div_game"] or 0), "wide_spread": int(a - b > 0.02 + 1e-9)})
                prev = mid
    with gzip.open(TABLE, "wt", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(out)
    print("rows", len(out), collections.Counter((r["season"], r["market_type"], r["band"]) for r in out))


def load(season):
    out = []
    for r in csv.DictReader(gzip.open(TABLE, "rt")):
        if r["season"] != season:
            continue
        for k in ("yes_bid", "yes_ask", "mid", "y", "strike"):
            r[k] = float(r[k])
        r["move"] = None if r["move"] == "" else float(r["move"])
        for k in SPLITS:
            r[k] = int(r[k])
        r["sport"] = "NFL"
        r["nets"] = {s: rr.side_net(r, s) for s in ("YES", "NO")}
        out.append(r)
    return out


def price(r, side):
    return r["yes_ask"] if side == "YES" else 1 - r["yes_bid"]


def ci(pairs):
    """pairs = [(game, net)] -> cents, 90% game-clustered."""
    by = collections.defaultdict(list)
    for g, v in pairs:
        by[g].append(v)
    if len(by) < 2:
        return {"n": len(pairs), "games": len(by), "net_c": round(100 * sum(v for _, v in pairs) / len(pairs), 2) if pairs else None}
    m, lo, hi, p = rr.boot_ci(by)
    return {"n": len(pairs), "games": len(by), "net_c": round(100 * m, 2), "lo90_c": round(100 * lo, 2), "hi90_c": round(100 * hi, 2), "p_gt0": round(p, 4)}


def serving(rows, lm):
    """[(row, arm, side)] for every row the serving map bets; counts of why it did not."""
    bets, why = [], collections.Counter()
    for r in rows:
        d = lm.decide(r)
        if d.side:
            bets.append((r, d.arm, d.side.upper()))
        else:
            why[d.reason] += 1
    return bets, why


def stat(vals):
    """vals = [(game, net, price)] -> (mean, game-clustered se floored, games)."""
    c = variance.clustered_mean([v for _, v, _ in vals], [g for g, _, _ in vals])
    G = c["n_clusters"]
    q = sum(p for _, _, p in vals) / len(vals)
    se = 0.0 if math.isnan(c["se"]) else c["se"]
    return c["mean"], max(se, math.sqrt(max(q * (1 - q), 0.01) / G)), G


def pooled(cells):
    """{key: (mean, se)} of one family x arm -> {key: (shrunk mean, lower 80%)}."""
    if len(cells) < 2:
        return {k: (m, m - Z80 * s) for k, (m, s) in cells.items()}
    res = variance.partial_pool(cells)["cells"]
    return {c["cell"]: (c["shrunk"], c["shrunk"] - Z80 * c["post_se"]) for c in res}


def part1():
    rows = load("2025")
    doc = json.load(open(DEFAULT_MAP))
    lm = LeafMap(doc)
    bets, why = serving(rows, lm)
    net = lambda r, s: r["nets"][s]
    res = {"rows": len(rows), "games": len({r["game_id"] for r in rows}), "not_bet": dict(why), "all": ci([(r["game_id"], net(r, s)) for r, _, s in bets])}
    fam = lambda mt: [(r, a, s) for r, a, s in bets if r["market_type"] == mt]
    for mt in MTYPE.values():
        res[mt] = ci([(r["game_id"], net(r, s)) for r, _, s in fam(mt)])
        res[mt + "_claimed_c"] = round(100 * sum(doc["leaves"][lm.leaf_id(r)]["fit"][a][0] for r, a, _ in fam(mt)) / len(fam(mt)), 2)
    res["claimed_c"] = round(100 * sum(doc["leaves"][lm.leaf_id(r)]["fit"][a][0] for r, a, _ in bets) / len(bets), 2)
    res["by_arm"] = {f"{mt}|{arm}": ci([(r["game_id"], net(r, s)) for r, a, s in fam(mt) if a == arm])
                     for mt in MTYPE.values() for arm in ARMS if any(a == arm for _, a, _ in fam(mt))}
    res["ride_every_row"] = {mt: ci([(r["game_id"], net(r, "YES" if r["mid"] >= 0.5 else "NO")) for r in rows if r["market_type"] == mt]) for mt in MTYPE.values()}
    by = collections.defaultdict(list)
    for r, a, s in bets:
        by[(r["market_type"], a, lm.leaf_id(r))].append((r["game_id"], net(r, s), price(r, s)))
    stats = {k: stat(v) for k, v in by.items()}
    leaves = []
    for mt in MTYPE.values():
        for arm in ARMS:
            keys = [k for k in by if k[:2] == (mt, arm)]
            pp = pooled({k[2]: stats[k][:2] for k in keys if stats[k][2] >= 20})
            for k in keys:
                m, se, G = stats[k]
                lb = pp.get(k[2], (None, None))[1]
                leaves.append({"leaf": k[2], "arm": arm, "claimed_c": round(100 * doc["leaves"][k[2]]["fit"][arm][0], 2), "made_c": round(100 * m, 2), "games": G,
                               "bets": len(by[k]), "pooled_lb80_c": None if lb is None else round(100 * lb, 2), "still_bet": bool(lb is not None and lb > 0)})
    armed = [k for k, v in doc["leaves"].items() if k.startswith(("NFL|NFL_SPREAD|", "NFL|NFL_GAME_TOTAL|")) and v["arm"] != "NO_BET" and not v.get("thin")]
    res["armed_leaves"] = len(armed)
    res["armed_leaves_no_row"] = sorted(set(armed) - {x["leaf"] for x in leaves})
    res["leaves"] = sorted(leaves, key=lambda x: x["leaf"])
    pos = [x["claimed_c"] - x["made_c"] for x in leaves]
    res["leaves_positive"] = sum(x["made_c"] > 0 for x in leaves)
    res["mean_claim_gap_c"] = round(sum(pos) / len(pos), 2)
    json.dump(res, open(safe_out(os.path.join(HERE, "part1.json")), "w"), indent=1)
    print(json.dumps(res, indent=1))


def side_for(r, arm):
    fs = "YES" if r["mid"] >= 0.5 else "NO"
    if arm == "RIDE":
        return fs
    if arm == "FADE":
        return "NO" if fs == "YES" else "YES"
    if arm == "MOMENTUM" and r["move"] is not None and abs(r["move"]) >= rr.FLAT_BAND:
        return "YES" if r["move"] > 0 else "NO"
    return None


def lid(r):
    return "|".join(str(x) for x in rr.leaf_key(r))


def arm_vals(rows, arm):
    out = []
    for r in rows:
        s = side_for(r, arm)
        if s:
            out.append((r["game_id"], r["nets"][s], price(r, s)))
    return out


def grow(groups, barred):
    """groups = {node_id: rows}. Per family x arm partial pool; node takes the best arm with 20+ games and pooled lower 80% > 0.
    Returns {node_id: (arm, shrunk mean, lb, games, rows)}."""
    cand = collections.defaultdict(dict)
    for mt in MTYPE.values():
        for arm in ARMS:
            if (mt, arm) in barred:
                continue
            cells = {}
            for node, rows in groups.items():
                if node.split("|")[1] == mt:
                    v = arm_vals(rows, arm)
                    if v and len({g for g, _, _ in v}) >= 20:
                        cells[node] = (stat(v), len(v))
            pp = pooled({n: s[0][:2] for n, s in cells.items()})
            for node, (s, n) in cells.items():
                cand[node][arm] = (pp[node][0], pp[node][1], s[2], n, s[0])
    out = {}
    for node in groups:
        ok = {a: c for a, c in cand.get(node, {}).items() if c[1] > 0}
        arm = max(ok, key=lambda a: ok[a][0]) if ok else "NO_BET"
        out[node] = (arm, cand.get(node, {}))
    return out


def fit():
    rows = load("2025")
    lm = LeafMap.load()
    bets, _ = serving(rows, lm)
    barred = []
    for mt in MTYPE.values():
        for arm in ARMS:
            v = [(r["game_id"], r["nets"][s]) for r, a, s in bets if a == arm and r["market_type"] == mt]
            c = ci(v) if v else {}
            if c.get("hi90_c") is not None and c["hi90_c"] < 0:
                barred.append((mt, arm))
    base = collections.defaultdict(list)
    for r in rows:
        base[lid(r)].append(r)

    def total(rs, arm):
        return 0.0 if arm == "NO_BET" else sum(v for _, v, _ in arm_vals(rs, arm))

    weeks = sorted({int(r["week"]) for r in rows})
    fold = {w: i % 5 for i, w in enumerate(weeks)}
    splits, scored = {}, []
    for node, rs in sorted(base.items()):
        mt = node.split("|")[1]
        best = None
        for sp in SPLITS:
            if sp == "wind" and mt != "NFL_GAME_TOTAL":
                continue
            sides = {v: [r for r in rs if r[sp] == v] for v in (0, 1)}
            if any(len({r["game_id"] for r in sides[v]}) < 20 for v in (0, 1)):
                continue
            gain, held = 0.0, []
            for f in range(5):
                tr = {k: [r for r in v if fold[int(r["week"])] != f] for k, v in base.items()}
                te = [r for r in rs if fold[int(r["week"])] == f]
                unsplit = grow(tr, barred)[node][0]
                sub = {k: v for k, v in tr.items() if k != node}
                for v in (0, 1):
                    sub[f"{node}|{v}"] = [r for r in tr[node] if r[sp] == v]
                g2 = grow(sub, barred)
                gain -= total(te, unsplit)
                for v in (0, 1):
                    arm = g2[f"{node}|{v}"][0]
                    part = [r for r in te if r[sp] == v]
                    gain += total(part, arm)
                    if arm != "NO_BET":
                        held += [(r_g, x, p) for r_g, x, p in arm_vals(part, arm)]
            if gain > 0 and held:
                m, se, _ = stat(held)
                if m - Z80 * se > 0 and (best is None or gain > best[0]):
                    best = (gain, sp, round(100 * m, 2))
        if best:
            splits[node] = best[1]
            scored.append({"leaf": node, "split": best[1], "folded_gain_total_dollars": round(best[0], 2), "folded_net_c": best[2]})
    final = {}
    for node, rs in base.items():
        if node in splits:
            for v in (0, 1):
                final[f"{node}|{v}"] = [r for r in rs if r[splits[node]] == v]
        else:
            final[node] = rs
    grown = grow(final, barred)
    leaves = {}
    for node, rs in sorted(final.items()):
        arm, cand = grown[node]
        leaves[node] = {"arm": arm, "fit_rows": len(rs), "fit_games": len({r["game_id"] for r in rs}), "thin": len({r["game_id"] for r in rs}) < 20,
                        "fit": {a: [round(c[4], 5), c[3]] for a, c in cand.items()}, "pooled": {a: [round(c[0], 5), round(c[1], 5)] for a, c in cand.items()},
                        "test": None, "bh": False}
    # smallest effect the 2026 judge can see: game spread of the challenger's 2025 bets, scaled to the 2026 game count
    by = collections.defaultdict(list)
    for node, rs in final.items():
        if leaves[node]["arm"] != "NO_BET":
            for g, v, _ in arm_vals(rs, leaves[node]["arm"]):
                by[g].append(v)
    n26 = len({r["game_id"] for r in load_features_only("2026")})
    mde = None
    if len(by) > 2:
        m = sum(map(sum, by.values())) / sum(map(len, by.values()))
        nbar = sum(map(len, by.values())) / len(by)
        sd_g = math.sqrt(sum((sum(v) - m * len(v)) ** 2 for v in by.values()) / (len(by) - 1)) / nbar
        mde = round(100 * 2.486 * sd_g / math.sqrt(n26 * len(by) / len({r["game_id"] for r in rows})), 1)
    doc = {"key": "sport|market_type|band|favprice_bin|move_bin[|split value]", "splits": splits, "barred": barred, "fit_games": len({r["game_id"] for r in rows}),
           "detectable_c_on_judge": mde, "judge_games_available": n26, "note": "W173.6 challenger, fit on 2025 only. Not served.",
           "split_checks": scored, "leaves": leaves}
    json.dump(doc, open(safe_out(FROZEN), "w"), indent=1)
    print("barred", barred, "\nsplits", scored, "\narmed", {k: v["arm"] for k, v in leaves.items() if v["arm"] != "NO_BET"}, "\ndetectable_c", mde, "n26", n26)


def load_features_only(season):
    """Game ids of a season without reading outcomes or quotes (for the detectable effect stated before the judge look)."""
    return [{"game_id": r["game_id"]} for r in csv.DictReader(gzip.open(TABLE, "rt")) if r["season"] == season]


def judge():
    rows = load("2026")
    doc = json.load(open(FROZEN))
    lm = LeafMap.load()
    old, _ = serving(rows, lm)
    old = {(r["market_ticker"], r["band"]): r["nets"][s] for r, _, s in old}
    new, newarm = {}, collections.defaultdict(list)
    for r in rows:
        k = lid(r)
        if k in doc["splits"]:
            k = f"{k}|{r[doc['splits'][k]]}"
        leaf = doc["leaves"].get(k)
        if leaf and not leaf["thin"] and leaf["arm"] != "NO_BET":
            s = side_for(r, leaf["arm"])
            if s:
                x = r["nets"][s]
                new[(r["market_ticker"], r["band"])] = x
                newarm[(k, leaf["arm"])].append((r["game_id"], x))
    res = {}
    for label, sub in (("all", rows), ("september", [r for r in rows if r["gameday"] < "2026-10-01"])):
        key = lambda r: (r["market_ticker"], r["band"])
        out = {"challenger": ci([(r["game_id"], new[key(r)]) for r in sub if key(r) in new]),
               "serving": ci([(r["game_id"], old[key(r)]) for r in sub if key(r) in old])}
        for mt in MTYPE.values():
            out[mt] = {"challenger": ci([(r["game_id"], new[key(r)]) for r in sub if key(r) in new and r["market_type"] == mt]),
                       "serving": ci([(r["game_id"], old[key(r)]) for r in sub if key(r) in old and r["market_type"] == mt])}
        d = variance.paired_within_cluster([(r["game_id"], new.get(key(r), 0.0), old.get(key(r), 0.0)) for r in sub])
        out["paired_new_minus_serving_c"] = {"mean": round(100 * d["mean_diff"], 2), "lo90": round(100 * d["lo"], 2), "hi90": round(100 * d["hi"], 2), "rows": d["n_rows"], "games": d["n_games"]}
        res[label] = out
    lv = {f"{k}|{a}": ci(v) for (k, a), v in newarm.items()}
    pv = {k: c["p_gt0"] for k, c in lv.items() if c["games"] >= 15}
    res["leaves"] = lv
    res["bh_q10_pass"] = sorted(rr.bh_reject(pv)) if pv else []
    json.dump(res, open(safe_out(os.path.join(HERE, "judge.json")), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"rows": build_rows, "part1": part1, "fit": fit, "judge": judge}[sys.argv[1]]()
