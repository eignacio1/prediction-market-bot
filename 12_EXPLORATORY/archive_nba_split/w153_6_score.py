"""W153.6: score the W151.4 shot-zone split (fixed cuts, fixed arm map, 2024-25 profiles) on held-out 2025-26 NBA games, per SPEC_W153_6.md.
Run: python3 w153_6_score.py [T3_minutes=60]   Held-out = game date > 2026-03-17. Writes RESULT_TABLE_W153_6.md / result_w153_6.json (60 min only) via safe_out."""
import json, os, re, sys
from collections import defaultdict
from datetime import date
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
import w153_6_profile as PR  # noqa: E402
from w153_6_fetch import ev_date, DATA  # noqa: E402
T3 = int(sys.argv[1]) if len(sys.argv) > 1 else 60
CUT_D, ML_END = date(2026, 3, 17), date(2026, 4, 12)
BAND, MAXSPREAD = (0.25, 0.75), 0.10
fee = lambda p: 0.07 * p * (1 - p)
P = PR.profiles()
funnel = defaultdict(int)


def quote(c, cut):
    best = None
    for ts, b, a in c:
        if ts <= cut and b is not None and a is not None: best = (float(b), float(a))
    return best


def arms(y, b, a):
    m = (a + b) / 2
    yes = y - a - fee(a); no = (1 - y) - (1 - b) - fee(1 - b)
    return (yes, no) if m >= 0.5 else (no, yes)   # (ride, fade_comp)


def ml_rows():
    g = pd.read_csv(os.path.join(HERE, "..", "nba_arch_w109", "applied_path_out_rows.csv.gz")).sort_values(["date", "game_id"])
    out = []
    for r in g.itertuples():
        d = date.fromisoformat(r.date)
        if d <= CUT_D: continue
        if r.home not in P or r.away not in P: funnel["ml_unmapped"] += 1; continue
        ride, fc = arms(r.y, r.bid, r.ask)
        ey = r.p_t3 - r.ask - fee(r.ask); en = (1 - r.p_t3) - (1 - r.bid) - fee(1 - r.bid)
        ft = (r.y - r.ask - fee(r.ask) if ey >= en else (1 - r.y) - (1 - r.bid) - fee(1 - r.bid)) if max(ey, en) > 0 else 0.0
        out.append(dict(type="moneyline", game=(r.date, r.home, r.away), date=d, ride=ride, fade_comp=fc, fade_tree=ft, no_bet=0.0))
    funnel["ml_games"] = len(out)
    return out


def home_away():  # (date, team pair) -> (home, away) from the 397 rows, to check the ticker order
    g = pd.read_csv(os.path.join(HERE, "..", "nba_arch_w109", "applied_path_out_rows.csv.gz"))
    return {(r.date, r.home, r.away) for r in g.itertuples()}


def mk_rows(series, known):
    per = defaultdict(list); order_ok = order_flip = 0
    for l in open(os.path.join(DATA, f"candles_{series}.jsonl")):
        r = json.loads(l); funnel[series + "_markets"] += 1
        q = quote(r["c"], r["start"] - T3 * 60)
        if q is None: funnel[series + "_noquote"] += 1; continue
        b, a = q
        if not (0 < b < a < 1 and a - b <= MAXSPREAD): funnel[series + "_badquote"] += 1; continue
        if not BAND[0] <= (a + b) / 2 <= BAND[1]: funnel[series + "_outband"] += 1; continue
        m = re.match(r"KX\w+-\d\d[A-Z]{3}\d\d([A-Z]{3})([A-Z]{3})", r["event"]); aw, hm = m[1], m[2]
        d = ev_date(r["event"]); ds = d.isoformat()
        if (ds, hm, aw) in known: order_ok += 1
        elif (ds, aw, hm) in known: order_flip += 1
        per[(ds, hm, aw)].append(arms(1.0 if r["result"] == "yes" else 0.0, b, a))
    funnel[series + "_order_ok"], funnel[series + "_order_flipped"] = order_ok, order_flip
    out = []
    for k, v in per.items():
        d = date.fromisoformat(k[0])
        if k[1] not in P or k[2] not in P: funnel[series + "_unmapped_games"] += 1; continue
        out.append(dict(type="spread" if "SPREAD" in series else "total", game=k, date=d, ride=np.mean([x[0] for x in v]), fade_comp=np.mean([x[1] for x in v]), no_bet=0.0, rows=len(v)))
    funnel[series + "_games"] = len(out)
    return out


rows = ml_rows() + mk_rows("KXNBASPREAD", home_away()) + mk_rows("KXNBATOTAL", home_away())
for r in rows:
    r["d"] = PR.dgap(P, r["game"][1], r["game"][2]); r["leaf"] = PR.leaf(r["d"])
    r["routed"] = r[PR.ARM[r["leaf"]]]
df = pd.DataFrame(rows)
rng = np.random.default_rng(7)


def stat(x, B=4000):
    x = np.asarray(x, float); G = len(x)
    if G < 2: return G, float("nan"), float("nan"), float("nan"), float("nan"), float("nan")
    bs = np.percentile(rng.choice(x, (B, G)).mean(1), [2.5, 97.5]); sd = x.std(ddof=1)
    return G, x.mean(), bs[0], bs[1], sd, 2.5 * sd / np.sqrt(G)


def fmt(label, arm, x):
    G, m, lo, hi, sd, det = stat(x)
    return f"| {label} | {arm} | {G} | {m:+.4f} | [{lo:+.4f}, {hi:+.4f}] | {sd:.3f} | {det:.3f} |"


def scopes(d):
    pooled = d.groupby("game")[["ride", "fade_comp", "no_bet", "routed"]].mean().reset_index().merge(d.groupby("game")[["leaf"]].first().reset_index(), on="game")
    st = d[d.type != "moneyline"]
    spt = st.groupby("game")[["ride", "fade_comp", "no_bet", "routed"]].mean().reset_index().merge(st.groupby("game")[["leaf"]].first().reset_index(), on="game")
    return {"spread+total only (SPEC section 6 read)": spt, "moneyline": d[d.type == "moneyline"], "spread": d[d.type == "spread"], "total": d[d.type == "total"], "pooled (game-level mean of types present)": pooled}


HEAD = ["| scope | arm | games | net | 95% game CI | per-game sd | detectable |net| |", "|---|---|---|---|---|---|---|"]
res, md = {"T3_min": T3, "funnel": dict(funnel)}, []
for view, d in (("FULL (game date > 2026-03-17, spreads/totals to end of playoffs)", df), ("LIKE-FOR-LIKE (<= 2026-04-12)", df[df.date <= ML_END])):
    md += [f"\n## {view}, T3 = start - {T3} min\n"]
    for name, s in scopes(d).items():
        md += [f"\n### {name}: pooled over leaves\n"] + HEAD
        for a in ["ride", "fade_comp", "no_bet"] + (["fade_tree"] if name == "moneyline" else []):
            md.append(fmt(name, a, s[a]))
        md += [f"\n### {name}: per leaf (leaves under 30 games are listed, not read)\n"] + HEAD
        for lf in ["away_edge", "neutral", "home_edge"]:
            t = s[s.leaf == lf]
            for a in ["ride", "fade_comp"] + (["fade_tree"] if name == "moneyline" else []):
                md.append(fmt(f"{name} {lf}", a, t[a]))
        md += [f"\n### {name}: routed (away=ride, neutral=no_bet, home=ride) and the gain over single-arm ride\n"] + HEAD
        md.append(fmt(name, "routed", s["routed"]))
        gain = (s["routed"] - s["ride"]).values
        md.append(fmt(name, "GAIN routed-ride", gain))
        res[f"{view[:4]}|{name}"] = dict(games=len(s), leaf_games=s.leaf.value_counts().to_dict(), ride=stat(s["ride"]), routed=stat(s["routed"]), gain=stat(gain))
if T3 == 60:
    safe_out(os.path.join(HERE, "RESULT_TABLE_W153_6.md")).write_text("\n".join(md) + "\n")
    safe_out(os.path.join(HERE, "result_w153_6.json")).write_text(json.dumps(res, indent=1, default=float))
print(json.dumps(res["funnel"], indent=1)); print("\n".join(md))
