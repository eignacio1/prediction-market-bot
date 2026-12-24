"""W176.4 step 3 (SPEC.md): does the teammate's points price move toward the share table after a star is ruled out?
usage: PYTHONPATH=src python3 price.py reports|sample|pull|score"""
from __future__ import annotations

import datetime as dt
import json
import math
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from prediction_market_bot.atomic_io import atomic_write_text
from prediction_market_bot.c1_signal_ingestion import nba_injury_reports as I
from prediction_market_bot.pam.store import PamStore
from prediction_market_bot.quant.money import fee_k007

import share_table as S

OUT = S.REPO / "exp_output/NBA_W176_4"
INJ = S.REPO / "exp_output/NBA_INJ"
OLD_INJ = S.HERE.parent / "20261012_nba_points_minutes/inj"
ET = ZoneInfo("America/New_York")
ESPN = {"GS": "GSW", "NY": "NYK", "SA": "SAS", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS"}
SEED, N_GROUP, MATES, CALL_CAP, MAX_SEC = 1764, 145, 5, 1800, 45 * 60
API = "https://api.elections.kalshi.com/trade-api/v2"


def games_2026() -> dict:
    """{(et_date, home): {"tip": utc, "away": code, "gid": nba game id}} for the regular season before 2026-05-01."""
    sch = S.rd("schedule", 2026)
    sch = sch[sch["season_type"] == "regular-season"]
    ids = {(str(r.game_date)[:10], r.home_team_abbreviation): (r.game_id, r.away_team_abbreviation) for r in sch.itertuples()}
    out = {}
    for r in S.rd("espn_schedule", 2026).itertuples():
        tip = dt.datetime.fromisoformat(str(r.date).replace("Z", "+00:00"))
        day = str(tip.astimezone(ET).date())
        key = (day, ESPN.get(r.home_abbreviation, r.home_abbreviation))
        if key in ids and day < "2026-05-01":
            out[key] = {"tip": tip, "gid": ids[key][0], "away": ids[key][1]}
    return out


def reports() -> None:
    INJ.mkdir(parents=True, exist_ok=True)
    days = sorted({d for d, _ in games_2026()})
    fetched = missing = 0
    for d in days:
        f = INJ / f"{d}.json"
        if f.exists():
            continue
        old = OLD_INJ / f"inj_{d}.json"
        slots = json.loads(old.read_text()) if old.exists() else {}
        slots = {k: v for k, v in slots.items() if v}
        for h, ap in I.SLOTS:
            key = I.slot_key(h, ap)
            if key in slots:
                continue
            time.sleep(0.25)
            try:
                slots[key] = I.parse_pdf_bytes(I._http_get(I.url_for(d, h, ap)))
                fetched += 1
            except Exception:          # not published: a missing slot stays missing
                missing += 1
        atomic_write_text(f, json.dumps(slots, sort_keys=True))
    print("days", len(days), "fetched", fetched, "missing", missing)


def pregame_states(box):
    """Yield (date, {team: {pid: (name, trailing)}}) per game id: only players seen in the team's previous 5 games."""
    hist = defaultdict(lambda: deque(maxlen=S.TRAIL))
    recent = defaultdict(lambda: deque(maxlen=S.RECENT))
    names = {}
    for (date, gid), game in box.groupby(["date", "game_id"], sort=True):
        state = {}
        for team, _ in game.groupby("team_tricode"):
            seen = set().union(*recent[team]) if recent[team] else set()
            state[team] = {p: (names[p], t) for p in seen for t in [S.trailing(hist[(team, p)])] if t}
        yield gid, date, state
        for team, g in game.groupby("team_tricode"):
            played = g[g["min"] > 0]
            use = played["field_goals_attempted"] + 0.44 * played["free_throws_attempted"] + played["turnovers"]
            tu, tm = float(use.sum()), float(played["min"].sum())
            for r, u in zip(played.itertuples(), use):
                p = int(r.person_id)
                names[p] = r.name
                hist[(team, p)].append({"min": r.min, "points": float(r.points), "rebounds": float(r.rebounds_total),
                                        "assists": float(r.assists), "threes": float(r.three_pointers_made),
                                        "tpa": float(r.three_pointers_attempted), "use": float(u), "team_use": tu, "team_min": tm})
            recent[team].append(set(int(p) for p in played["person_id"]))


def p_over(mu: float, strike: float, r: float) -> float:
    """P(points > strike) under a negative binomial with mean mu and size r."""
    mu = max(mu, 0.05)
    p = r / (r + mu)
    term, cdf = p ** r, 0.0
    for k in range(int(math.floor(strike)) + 1):
        cdf += term
        term *= (k + r) / (k + 1) * (1 - p)
    return min(max(1 - cdf, 0.005), 0.995)


def predictions(table, team_state, outs, store, date) -> list:
    """Five teammates with their three mean points: no absence, C2 and the table."""
    stars = {p: v for p, v in team_state.items() if v[0] in outs and v[1]["usg"] >= S.STAR_USG and v[1]["min"] >= S.STAR_MIN}
    active = sorted(((p, v) for p, v in team_state.items() if v[0] not in outs), key=lambda pv: -pv[1][1]["min"])
    total = sum(v[1]["points"] for _, v in active[:10])
    gone = sum(v[1]["points"] for v in stars.values())
    st = table["stats"]["points"]
    out = []
    for p, (name, t) in active[:MATES]:
        fam, role = S.family(store, p, date), S.role(t["min"])
        c = st["cells"].get(f"{fam}|{role}", {"k": st["k"], "drift": st["drift"]})
        x = t["points"] * gone / total if total > 0 else 0.0
        out.append({"pid": p, "name": name, "fam": fam, "role": role, "trail": round(t["points"], 2),
                    "mu_table": round(max(t["points"] + c["drift"] + c["k"] * x, 0.0), 2),
                    "mu_c2": round(t["points"] + S.C2["points"] * x, 2)})
    return out


def sample() -> None:
    table = json.loads(S.TABLE.read_text())
    store = defaultdict(list)
    for r in PamStore(S.REPO / "qualitative_data" / "pam_pit").load("nba"):
        store[r.player_id].append(r)
    games = games_2026()
    by_gid = {g["gid"]: (d, home, g) for (d, home), g in games.items()}
    outs_games, control_games, why = [], [], defaultdict(int)
    for gid, date, state in pregame_states(S.season_box(2026)):
        if gid not in by_gid:
            continue
        d, home, g = by_gid[gid]
        f = INJ / f"{d}.json"
        slots = json.loads(f.read_text()) if f.exists() else {}
        if len(slots) < 2:
            why["fewer_than_two_slots"] += 1
            continue
        base = dt.datetime.fromisoformat(d).replace(tzinfo=ET)
        times = {k: base + dt.timedelta(hours=int(k[:2]), minutes=int(k[3:])) for k in slots}
        order = sorted((k for k in slots if times[k] <= g["tip"]), key=times.get)
        stars = {t: {v[0] for v in state.get(t, {}).values() if v[1]["usg"] >= S.STAR_USG and v[1]["min"] >= S.STAR_MIN}
                 for t in (home, g["away"])}
        any_out = {n for t in stars for n in stars[t] if any(slots[k].get(n) == "Out" for k in order)}
        flips = []
        for team, names in stars.items():
            for n in names:
                first = next((i for i, k in enumerate(order) if slots[k].get(n) == "Out"), None)
                if first:                       # None: never out. 0: already out at the first slot, so not news today
                    flips.append((times[order[first]], team, order[first]))
        meta = {"gid": gid, "date": d, "home": home, "away": g["away"], "tip": g["tip"].timestamp()}
        if flips:
            s_time, team, key = min(flips)
            if g["tip"] - s_time < dt.timedelta(minutes=75):
                why["news_too_close_to_tip"] += 1
                continue
            outs = {n for n, s in slots[key].items() if s == "Out"}
            outs_games.append(dict(meta, group="out", team=team, S=s_time.timestamp(),
                                   mates=predictions(table, state[team], outs, store, d)))
        elif not any_out and order:
            last = slots[order[-1]]
            outs = {n for n, s in last.items() if s == "Out"}
            control_games.append((meta, state, outs))
        else:
            why["star_out_before_first_slot"] += 1
    rng = random.Random(SEED)
    rng.shuffle(outs_games)
    rng.shuffle(control_games)
    n_out, n_ctl = len(outs_games), len(control_games)
    chosen = outs_games[:N_GROUP]
    leads = [g["tip"] - g["S"] for g in chosen]
    for meta, state, outs in control_games[:N_GROUP]:
        team = rng.choice([meta["home"], meta["away"]])
        chosen.append(dict(meta, group="control", team=team, S=meta["tip"] - rng.choice(leads),
                           mates=predictions(table, state[team], outs, store, meta["date"])))
    OUT.mkdir(parents=True, exist_ok=True)
    atomic_write_text(OUT / "sample.json", json.dumps(chosen))
    print("eligible out", n_out, "eligible control", n_ctl, "chosen", len(chosen), dict(why))


class Kalshi:
    def __init__(self):
        self.calls, self.t0, self.last = 0, time.time(), 0.0
        f = OUT / "calls.txt"
        self.calls = int(f.read_text()) if f.exists() else 0

    def get(self, path, params):
        for a in range(6):
            if self.calls >= CALL_CAP or time.time() - self.t0 > MAX_SEC:
                raise SystemExit(f"cap reached after {self.calls} calls")
            time.sleep(max(0.0, self.last + 1.0 - time.time()))
            self.last = time.time()
            self.calls += 1
            atomic_write_text(OUT / "calls.txt", str(self.calls))
            try:
                req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(params),
                                             headers={"User-Agent": "research-client"})
                return json.load(urllib.request.urlopen(req, timeout=60))
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return {}
                if e.code != 429 and e.code < 500:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
                pass
            time.sleep(3 + 3 * a)
        return {}


def cents(block):
    v = (block or {}).get("close_dollars", (block or {}).get("close"))
    return None if v in (None, "") else float(v)


def quote_at(candles, t, max_age=3600):
    best = None
    for c in candles:
        if c[0] > t:
            break
        if c[1] is not None and c[2] is not None and 0 < c[1] < c[2] < 1:
            best = c
    if best is None or t - best[0] > max_age:
        return None
    return best[1], best[2]


def pull() -> None:
    games = json.loads((OUT / "sample.json").read_text())
    games.sort(key=lambda g: random.Random(f"{SEED}{g['gid']}").random())     # a capped pull stays balanced
    api = Kalshi()
    done_f = OUT / "rows.jsonl"
    done = {json.loads(x)["gid"] for x in done_f.read_text().splitlines()} if done_f.exists() else set()
    for g in games:
        if g["gid"] in done:
            continue
        d = dt.date.fromisoformat(g["date"])
        event = f"KXNBAPTS-{d:%y}{d.strftime('%b').upper()}{d:%d}{g['away']}{g['home']}"
        ms = api.get("/historical/markets", {"event_ticker": event, "limit": 1000}).get("markets") or []
        ladder = defaultdict(list)
        for m in ms:
            name = I.norm_name(str(m.get("no_sub_title") or m.get("yes_sub_title") or "").split(":")[0])
            if float(m.get("volume_fp") or 0) > 0 and m.get("floor_strike") is not None:
                ladder[name].append(m)
        rows = []
        for mate in g["mates"]:
            rungs = ladder.get(mate["name"])
            if not rungs:
                rows.append({"gid": g["gid"], "group": g["group"], "name": mate["name"], "miss": "no_market" if ms else "no_event"})
                continue
            m = min(rungs, key=lambda m: abs(float(m["floor_strike"]) + 0.5 - mate["trail"]))
            c = api.get(f"/historical/markets/{m['ticker']}/candlesticks",
                        {"start_ts": int(g["S"]), "end_ts": int(g["tip"]), "period_interval": 1}).get("candlesticks") or []
            candles = sorted([x["end_period_ts"], cents(x.get("yes_bid")), cents(x.get("yes_ask"))] for x in c)
            q1, q2 = quote_at(candles, g["S"] + 3600), quote_at(candles, g["S"] + 4200)
            last = quote_at(candles, g["tip"], max_age=10 ** 9)
            v = m.get("settlement_value_dollars")
            row = {"gid": g["gid"], "group": g["group"], "name": mate["name"], "ticker": m["ticker"],
                   "strike": float(m["floor_strike"]), "q1": q1, "q2": q2, "last": last,
                   "value": None if v in (None, "") else float(v), "result": m.get("result"), **mate}
            if not (q1 and q2 and last):
                row["miss"] = "no_quote"
            rows.append(row)
        with done_f.open("a") as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in rows) or json.dumps({"gid": g["gid"], "miss": "empty"}) + "\n")
    print("pulled; calls", api.calls, "seconds", int(time.time() - api.t0))


def boot_diff(a: list, b: list, n=4000, seed=SEED):
    rng = np.random.default_rng(seed)
    a, b = np.array(a), np.array(b)
    d = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(n)]
    return [round(float(a.mean() - b.mean()), 5), round(float(np.quantile(d, .025)), 5), round(float(np.quantile(d, .975)), 5)]


def boot_mean(a: list, n=4000, seed=SEED):
    rng = np.random.default_rng(seed)
    a = np.array(a)
    d = [a[rng.integers(0, len(a), len(a))].mean() for _ in range(n)]
    return [round(float(a.mean()), 5), round(float(np.quantile(d, .025)), 5), round(float(np.quantile(d, .975)), 5)]


def score() -> None:
    table = json.loads(S.TABLE.read_text())
    r = table["points_r"]
    src = OUT / "rows.jsonl" if (OUT / "rows.jsonl").exists() else S.HERE / "price_rows.jsonl"     # the committed copy re-runs the score
    rows = [json.loads(x) for x in src.read_text().splitlines()]
    miss = defaultdict(int)
    per = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))   # group -> metric -> game -> values
    for x in rows:
        if x.get("miss"):
            miss[x["miss"]] += 1
            continue
        mid = lambda q: (q[0] + q[1]) / 2
        pt, pc = p_over(x["mu_table"], x["strike"], r), p_over(x["mu_c2"], x["strike"], r)
        side = 1 if pt > mid(x["q1"]) else -1
        g, m = x["gid"], per[x["group"]]
        m["move"][g].append((mid(x["last"]) - mid(x["q2"])) * side)
        m["abs_move"][g].append(abs(mid(x["last"]) - mid(x["q2"])))
        m["gap"][g].append(pt - mid(x["q1"]))
        m["spread"][g].append(x["q2"][1] - x["q2"][0])
        if x["value"] is not None:
            price = x["q2"][1] if side > 0 else 1 - x["q2"][0]
            value = x["value"] if side > 0 else 1 - x["value"]
            m["value_minus_mid"][g].append((x["value"] - mid(x["q2"])) * side)
            m["net"][g].append(value - price - fee_k007(price))
            m["over_minus_mid"][g].append(x["value"] - mid(x["q2"]))
        if x["result"] in ("yes", "no"):
            y = x["result"] == "yes"
            ll = lambda p: -math.log(p if y else 1 - p)
            m["ll_table_minus_c2"][g].append(ll(pt) - ll(pc))
            m["ll_table_minus_mid"][g].append(ll(pt) - ll(mid(x["q2"])))
    game = lambda grp, k: [float(np.mean(v)) for _, v in sorted(per[grp][k].items())]
    res = {"rows": len(rows), "miss": dict(miss), "games": {g: len(per[g]["move"]) for g in ("out", "control")},
           "primary_move_out_minus_control": boot_diff(game("out", "move"), game("control", "move"))}
    for grp in ("out", "control"):
        res[grp] = {k: boot_mean(game(grp, k)) for k in
                    ("move", "abs_move", "gap", "spread", "value_minus_mid", "net", "over_minus_mid",
                     "ll_table_minus_c2", "ll_table_minus_mid")}
    atomic_write_text(S.HERE / "results_price.json", json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"reports": reports, "sample": sample, "pull": pull, "score": score}[sys.argv[1]]()
