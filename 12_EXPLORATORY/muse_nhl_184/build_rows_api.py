"""Muse jobs P and Q (12-29): this season's skater absences, and goalie absences 2022-23 to now, from the NHL's own game logs.

Played = the player has a line in his game log for that game. Skater absence: 3+ straight team games without one (this season's top 225 by points
per game, 10+ games). Goalie absence: 5+ straight team games without an appearance, for goalies with 15+ appearances that season (8+ this season).
A goalie may be healthy and benched: the job asks for the reason and does not assume injury.
Usage: python build_rows_api.py <today, YYYY-MM-DD>   writes MUSE_NHL_NOW_ROWS.csv, MUSE_GOALIE_ROWS.csv (both read by Muse) and key_api.csv (never committed)."""
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
API = "https://api-web.nhle.com/v1/"
C = HERE / "_cache"
TEAMS = "ANA ARI BOS BUF CAR CBJ CGY CHI COL DAL DET EDM FLA LAK MIN MTL NJD NSH NYI NYR OTT PHI PIT SEA SJS STL TBL TOR UTA VAN VGK WPG WSH".split()


def get(path):
    f = C / (path.replace("/", "_") + ".json")
    if not f.exists():
        for i in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "pmbot-nhl-shadow/1"}), timeout=30) as r:
                    safe_out(f).write_bytes(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                time.sleep(3 * (i + 1))
        time.sleep(.5)
    return json.loads(f.read_text()) if f.exists() else None


def season(s, today):
    y, out, rng = f"{s}{s + 1}", [], random.Random(s)
    now = s == 2026
    sched, sk, gl = {}, {}, {}
    for t in TEAMS:
        d, st = get(f"club-schedule-season/{t}/{y}"), get(f"club-stats/{t}/{y}/2")
        if not d or not st or not d.get("games"):
            continue
        g = [x for x in d["games"] if x["gameType"] == 2 and x["gameState"] in ("OFF", "FINAL") and x["gameDate"] < today]
        sched[t] = [(x["id"], x["gameDate"], x["awayTeam"]["abbrev"] if x["homeTeam"]["abbrev"] == t else x["homeTeam"]["abbrev"]) for x in g]
        for p in st["skaters"] if now else []:
            a = sk.setdefault(p["playerId"], [p["firstName"]["default"] + " " + p["lastName"]["default"], p["positionCode"], 0, 0])
            a[2] += p["gamesPlayed"]
            a[3] += p["points"]
        for p in st["goalies"]:
            a = gl.setdefault(p["playerId"], [p["firstName"]["default"] + " " + p["lastName"]["default"], "G", 0])
            a[2] += p["gamesPlayed"]
    top = sorted((k for k in sk if sk[k][2] >= 10), key=lambda k: -sk[k][3] / sk[k][2])[:225]
    who = [("SKATER", k, sk[k], 3) for k in top] + [("GOALIE", k, v, 5) for k, v in gl.items() if v[2] >= (8 if now else 15)]
    for kind, pid, a, need in who:
        log = sorted((x["gameDate"], x["gameId"], x["teamAbbrev"]) for x in (get(f"player/{pid}/game-log/{y}/2") or {}).get("gameLog", []) if x["gameDate"] < today)
        lab, runs = f"{s}-{(s + 1) % 100}", []
        for i, (d0, g0, t) in enumerate(log):
            ids = [x[0] for x in sched.get(t, [])]
            if g0 not in ids:
                continue
            k0 = ids.index(g0)
            if i + 1 < len(log):
                if log[i + 1][2] != t or log[i + 1][1] not in ids:
                    continue                                          # changed team: not an absence
                k1, back = ids.index(log[i + 1][1]), log[i + 1][0]
            else:
                k1, back = len(ids), None
            if k1 - k0 - 1 >= need:
                f = sched[t][k0 + 1]
                runs.append((kind, lab, t, a[0], a[1], d0, f[1], f[2], k1 - k0 - 1, back, "OUT"))
        out += runs
        if len(log) > 14 and rng.random() < (.08 if kind == "SKATER" else .2):
            i = rng.randrange(3, len(log) - 1)
            z, t = log[i + 1], log[i][2]
            hit = [x for x in sched.get(t, []) if x[0] == z[1]]
            if hit and z[2] == t:
                out.append((kind, lab, t, a[0], a[1], log[i][0], z[0], hit[0][2], 0, z[0], "PLAYED"))
    return out


today = sys.argv[1]
rows = [r for s in (2026, 2025, 2024, 2023, 2022) for r in season(s, today)]
k = pd.DataFrame(rows, columns="kind season team player pos last_played game_claimed_missed opponent missed back truth".split())
k = k.sample(frac=1, random_state=185).sort_values(["season", "player"], ascending=[False, True], kind="stable")
parts = []
for kind, pre, name in (("SKATER", "P", "MUSE_NHL_NOW_ROWS.csv"), ("GOALIE", "Q", "MUSE_GOALIE_ROWS.csv")):
    x = k[k.kind == kind].reset_index(drop=True)
    x.insert(0, "id", [f"{pre}{i + 1:04d}" for i in range(len(x))])
    x.drop(columns=["kind", "missed", "back", "truth"]).to_csv(safe_out(HERE / name), index=False)
    parts.append(x)
k = pd.concat(parts)
k.to_csv(safe_out(HERE / "key_api.csv"), index=False)
print(k.groupby(["kind", "season", "truth"]).size().to_string(), "\nplayers", k.groupby("kind").player.nunique().to_dict())
print(k[k.kind == "GOALIE"].sort_values("missed", ascending=False).head(6).to_string())
