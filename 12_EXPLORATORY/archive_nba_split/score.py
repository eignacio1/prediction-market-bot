"""W151.4 backward look-back: NBA team shot-zone split scored on the 397 priced 2025-26 KXNBAGAME games (prior-season 2024-25 profiles).
Run: python3 -I score.py <dir of archive chunk files C-58xx.claims.jsonl> <QUEUE.md> <out dir>. Archive pinned SHA 8d8d6152 (COVERAGE.md).
Arms: RIDE = buy the market favourite at the ask; FADE = buy the side the W109.1 tree (p_t3) prefers when net edge > 0 (else no bet); NO_BET = 0.
MOMENTUM not scored (rows carry one quote per game; no prior price). Net = per contract, taker fee 0.07*q*(1-q), game-cluster = one row per game.
Time split: first half of games by date fits terciles and picks each leaf's arm; second half is held out."""
import glob, json, re, sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402
chunks, queue, out = sys.argv[1:4]
ZONES = ["restricted-area", "in-the-paint-non-ra", "mid-range", "corner-3", "above-the-break-3"]
PTS = dict(zip(ZONES, [2, 2, 2, 3, 3]))
q = {}
for l in open(queue):
    if "team shot zones" in l:
        p = [x.strip() for x in l.split("|")]
        q[int(p[1][2:])] = (p[4].split("=")[1], p[5])
prof = {}
for f in sorted(glob.glob(os.path.join(chunks, "C-*.claims.jsonl"))):
    cid = int(re.search(r"C-(\d+)", f).group(1))
    if cid not in q or cid > 6129: continue
    team, season = q[cid]
    d = {}
    for r in map(json.loads, (x for x in open(f) if x.strip())):
        m = re.match(r".*-c\d+-(own|opp)-(.*)-(fgm|fga)$", r["id"])
        if m and m[2] in ZONES: d.setdefault(m[1], {}).setdefault(m[2], {})[m[3]] = r["value"]
    prof[(team, season)] = d
def share(d): t = sum(d[z]["fga"] for z in ZONES); return {z: d[z]["fga"]/t for z in ZONES}
def fg(d): return {z: d[z]["fgm"]/d[z]["fga"] for z in ZONES}
rows = []
for (t, s), d in sorted(prof.items()):
    if len(d.get("own", {})) == 5 and len(d.get("opp", {})) == 5:
        r = dict(team=t, season=s)
        for k, dd in (("own", d["own"]), ("opp", d["opp"])):
            for z, v in share(dd).items(): r[f"{k}_share_{z}".replace("-","_")] = round(v, 4)
            for z, v in fg(dd).items(): r[f"{k}_fg_{z}".replace("-","_")] = round(v, 4)
        rows.append(r)
tab = pd.DataFrame(rows); tab.to_csv(safe_out(os.path.join(os.path.abspath(out), "team_zone_table.csv")), index=False)
P = {(r.team, r.season): r for r in tab.itertuples()}
def pps(o, dfn):  # points per shot: offence zone mix x defence allowed FG% x zone points
    return sum(getattr(o, "own_share_"+z.replace("-","_")) * getattr(dfn, "opp_fg_"+z.replace("-","_")) * PTS[z] for z in ZONES)
g = pd.read_csv("12_EXPLORATORY/nba_arch_w109/applied_path_out_rows.csv.gz").sort_values(["date", "game_id"]).reset_index(drop=True)
MAP = {}  # abbreviation drift between rows and archive, filled if needed
def key(t): return (MAP.get(t, t), "2024-25")
miss = sorted({t for t in set(g.home) | set(g.away) if key(t) not in P}); print("unmapped", miss)
g = g[[key(h) in P and key(a) in P for h, a in zip(g.home, g.away)]].reset_index(drop=True)
g["d"] = [pps(P[key(h)], P[key(a)]) - pps(P[key(a)], P[key(h)]) for h, a in zip(g.home, g.away)]
fee = lambda p: 0.07*p*(1-p)
fav_home = g.mid >= .5
g["ride"] = np.where(fav_home, g.y - g.ask - fee(g.ask), (1-g.y) - (1-g.bid) - fee(1-g.bid))
ey = g.p_t3 - g.ask - fee(g.ask); en = (1-g.p_t3) - (1-g.bid) - fee(1-g.bid)
g["fade"] = np.where(np.maximum(ey, en) > 0, np.where(ey >= en, g.y - g.ask - fee(g.ask), (1-g.y) - (1-g.bid) - fee(1-g.bid)), 0.0)
g["no_bet"] = 0.0
n = len(g); h = n//2; tr, te = g.iloc[:h].copy(), g.iloc[h:].copy()
lo, hi = tr.d.quantile([1/3, 2/3])
leaf = lambda d: np.where(d < lo, "away_edge", np.where(d > hi, "home_edge", "neutral"))
tr["leaf"], te["leaf"] = leaf(tr.d), leaf(te.d)
ARMS = ["ride", "fade", "no_bet"]
def se_min(sd, n): return 2.5*sd/np.sqrt(n) if n else float("nan")
def boot(x, B=4000, rng=np.random.default_rng(7)):
    x = np.asarray(x); 
    if len(x) < 2: return (float("nan"),)*2
    m = rng.choice(x, (B, len(x))).mean(1); return tuple(np.percentile(m, [2.5, 97.5]))
res = {"n_games": n, "n_train": h, "n_test": n-h, "cuts": [lo, hi], "unmapped": miss}
print(f"n={n} train={h} test={n-h} cuts=({lo:.4f},{hi:.4f})")
lines = ["| scope | arm | n | mean net | 95% CI | per-game sd | min detectable |net| (80% power) |", "|---|---|---|---|---|---|---|"]
def row(scope, arm, x):
    x = np.asarray(x); c = boot(x); sd = x.std(ddof=1) if len(x) > 1 else float("nan")
    lines.append(f"| {scope} | {arm} | {len(x)} | {x.mean():+.4f} | [{c[0]:+.4f}, {c[1]:+.4f}] | {sd:.3f} | {se_min(sd, len(x)):.3f} |")
for a in ARMS: row("pooled held-out", a, te[a])
best = {}
for lf in ["away_edge", "neutral", "home_edge"]:
    best[lf] = max(ARMS, key=lambda a: tr.loc[tr.leaf == lf, a].mean())
    for a in ARMS:
        row(f"leaf {lf} (train n={int((tr.leaf==lf).sum())})", a, te.loc[te.leaf == lf, a]) if (te.leaf == lf).sum() > 1 else None
te["routed"] = [te.loc[i, best[l]] for i, l in zip(te.index, te.leaf)]
row("routed by split (arm picked on train)", "routed", te.routed)
glob_best = max(ARMS, key=lambda a: tr[a].mean()); row(f"no split (single arm picked on train: {glob_best})", glob_best, te[glob_best])
res["train_arm_by_leaf"] = best; res["train_arm_pooled"] = glob_best
res["train_means"] = {lf: {a: float(tr.loc[tr.leaf == lf, a].mean()) for a in ARMS} for lf in best}
safe_out(os.path.join(os.path.abspath(out), "RESULT_TABLE.md")).write_text("\n".join(lines)+"\n")
safe_out(os.path.join(os.path.abspath(out), "result.json")).write_text(json.dumps(res, indent=1, default=float))
print("\n".join(lines)); print(res["train_arm_by_leaf"], glob_best)
