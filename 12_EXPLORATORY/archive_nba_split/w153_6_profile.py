"""W153.6 step 1: rebuild the 2024-25 team shot-zone table exactly as W151.4's score.py did (logic copied line for line) from the archive chunks
fetched at the pinned SHA, and check that the fixed cuts reproduce from W151.4's first 198 games. Stops (exit 1) if they do not.
Run: python3 w153_6_profile.py   (cwd anywhere; paths relative to this file). Writes only inside 12_EXPLORATORY via safe_out."""
import glob, json, os, re, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
ARCH = os.path.join(HERE, "w153_6_data", "archive")
ZONES = ["restricted-area", "in-the-paint-non-ra", "mid-range", "corner-3", "above-the-break-3"]
PTS = dict(zip(ZONES, [2, 2, 2, 3, 3]))
LO, HI = -0.01591052000000004, 0.009643353333333613      # W151.4 result.json cuts, fixed
ARM = {"away_edge": "ride", "neutral": "no_bet", "home_edge": "ride"}  # W151.4 train_arm_by_leaf, fixed
SEASON = "2024-25"


def table():
    q = {}
    for l in open(os.path.join(ARCH, "QUEUE.md")):
        if "team shot zones" in l:
            p = [x.strip() for x in l.split("|")]
            q[int(p[1][2:])] = (p[4].split("=")[1], p[5])
    prof = {}
    for f in sorted(glob.glob(os.path.join(ARCH, "C-*.claims.jsonl"))):
        cid = int(re.search(r"C-(\d+)", f).group(1))
        if cid not in q or cid > 6129: continue
        team, season = q[cid]
        d = {}
        for r in map(json.loads, (x for x in open(f) if x.strip())):
            m = re.match(r".*-c\d+-(own|opp)-(.*)-(fgm|fga)$", r["id"])
            if m and m[2] in ZONES: d.setdefault(m[1], {}).setdefault(m[2], {})[m[3]] = r["value"]
        prof[(team, season)] = d
    share = lambda d: {z: d[z]["fga"] / sum(d[k]["fga"] for k in ZONES) for z in ZONES}
    fg = lambda d: {z: d[z]["fgm"] / d[z]["fga"] for z in ZONES}
    rows = []
    for (t, s), d in sorted(prof.items()):
        if len(d.get("own", {})) == 5 and len(d.get("opp", {})) == 5:
            r = dict(team=t, season=s)
            for k, dd in (("own", d["own"]), ("opp", d["opp"])):
                for z, v in share(dd).items(): r[f"{k}_share_{z}".replace("-", "_")] = round(v, 4)
                for z, v in fg(dd).items(): r[f"{k}_fg_{z}".replace("-", "_")] = round(v, 4)
            rows.append(r)
    return pd.DataFrame(rows)


def pps(o, dfn):
    return sum(getattr(o, "own_share_" + z.replace("-", "_")) * getattr(dfn, "opp_fg_" + z.replace("-", "_")) * PTS[z] for z in ZONES)


def profiles(tab=None):
    tab = table() if tab is None else tab
    return {r.team: r for r in tab.itertuples() if r.season == SEASON}


def dgap(P, home, away):
    return pps(P[home], P[away]) - pps(P[away], P[home])


def leaf(d):
    return "away_edge" if d < LO else ("home_edge" if d > HI else "neutral")


if __name__ == "__main__":
    tab = table(); tab.to_csv(safe_out(os.path.join(HERE, "team_zone_table_w153_6.csv")), index=False)
    P = profiles(tab); print("2024-25 teams:", len(P))
    g = pd.read_csv(os.path.join(HERE, "..", "nba_arch_w109", "applied_path_out_rows.csv.gz")).sort_values(["date", "game_id"]).reset_index(drop=True)
    g = g[[h in P and a in P for h, a in zip(g.home, g.away)]].reset_index(drop=True)
    g["d"] = [dgap(P, h, a) for h, a in zip(g.home, g.away)]
    tr = g.iloc[:len(g) // 2]
    lo, hi = tr.d.quantile([1 / 3, 2 / 3])
    print(f"games {len(g)} train {len(tr)}  refit cuts ({lo!r}, {hi!r})  fixed ({LO!r}, {HI!r})")
    ok = abs(lo - LO) < 1e-9 and abs(hi - HI) < 1e-9 and len(g) == 397 and len(tr) == 198
    print("CUTS REPRODUCE" if ok else "CUTS DO NOT REPRODUCE: STOP")
    sys.exit(0 if ok else 1)
