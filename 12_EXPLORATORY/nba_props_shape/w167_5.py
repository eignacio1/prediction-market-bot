"""W167.5: fit the availability rates, select the player-layer correction on the earlier dates, re-score on the later ones. REPORT ONLY.

  python3 w167_5.py fit      play rate by missed-game streak, games before 2026-03-20 (no prop quote or settlement read)
  python3 w167_5.py select   every on/off combination of the three corrections, scored on tips before 2026-04-02 only
  python3 w167_5.py diagnose the miss split per stat and per date split (w167_5_nba_a against base)
  python3 w167_5.py score    the registered version ``w167_5_nba_a`` on tips from 2026-04-02: vs best generic vs mid
Data: $W167_DATA (default out/w166/: the W166.4 inputs.pkl and nba_*of5.jsonl), player_box / team_box under $NBA_RAW.
"""
import glob, itertools, json, os, pickle, sys
from collections import defaultdict
from dataclasses import replace
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR, shape as SH  # noqa: E402
sys.path.append(os.path.join(HERE, "..", "..", "scripts"))
import data_store  # noqa: E402
from prediction_market_bot.board_draws import anchor as A, quotes as Q  # noqa: E402
from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname  # noqa: E402

DATA = os.environ.get("W167_DATA") or os.path.join(HERE, "out", "w166")
RAW = os.environ.get("NBA_RAW") or str(data_store.path("exp_output/NBA_EVENTS/raw", evidence_first=True))
STATS = ["points", "rebounds", "assists", "threes"]
SERIES_STAT = {"KXNBAPTS": "points", "KXNBAREB": "rebounds", "KXNBAAST": "assists", "KXNBA3PT": "threes"}
CUT, FIT_END, VERSION = "2026-04-02T00:00:00Z", "2026-03-20", "w167_5_nba_a"
FLAGS = ("blow_center", "avail", "three_floor")
code = lambda n: _initial(n) + _norm_surname(n)


def records():
    out = {}
    for p in glob.glob(os.path.join(DATA, "nba_*of*.jsonl")):
        for line in open(p):
            r = json.loads(line); out[r["suffix"]] = r
    return out


class Box:
    """Who appeared in each team game (minutes > 0), from player_box; team ids per (game, side) from team_box."""

    def __init__(self):
        pb = pd.read_parquet(os.path.join(RAW, "player_box", "player_box_2026.parquet"))
        pb = pb[pb.season_type_id.astype(str) == "2"]
        tb = pd.read_parquet(os.path.join(RAW, "team_box", "team_box_2026.parquet"), columns=["game_id", "team_id", "side"])
        self.side = {(int(r.game_id), r.side): int(r.team_id) for r in tb.itertuples()}
        self.mins, self.played, self.stat = {}, defaultdict(set), {}
        for r in pb.itertuples():
            m = str(r.minutes)
            v = 0.0 if m in ("nan", "None", "") else (int(m.split(":")[0]) + int(m.split(":")[1]) / 60 if ":" in m else float(m))
            if v > 0:
                c = code(f"{r.first_name} {r.family_name}".strip())
                self.mins[(int(r.game_id), c)] = v
                for st, col in (("points", "points"), ("rebounds", "rebounds_total"), ("assists", "assists"), ("threes", "three_pointers_made")):
                    self.stat[(int(r.game_id), c, st)] = float(getattr(r, col))
                self.played[(int(r.team_id), int(r.game_id))].add(c)
        self.games = defaultdict(set)
        for tm, gid in self.played:
            self.games[tm].add(gid)

    def missed(self, team, gid, player):
        """Consecutive team games just before ``gid`` without the player (game ids ascend with date inside a regular season's box)."""
        n = 0
        for g in sorted((g for g in self.games[team] if self.tip[g] < self.tip[gid]), key=self.tip.get, reverse=True):
            if player in self.played[(team, g)]:
                break
            n += 1
        return n


def load():
    d = pickle.load(open(os.path.join(DATA, "inputs.pkl"), "rb"))
    box = Box()
    sch = pd.read_parquet(os.path.join(RAW, "schedule", "schedule_2026.parquet"), columns=["game_id", "game_date"])
    box.tip = {int(r.game_id): str(r.game_date)[:10] for r in sch.itertuples()}
    return d, box


def with_play(inp, gid, box):
    ros = {}
    for side, names, r in (("home", inp.home_names, inp.home_roster), ("away", inp.away_names, inp.away_roster)):
        tm = box.side[(gid, side)]
        ros[side] = replace(r, p_play=[J.play_probability(box.missed(tm, gid, code(n))) for n in names])
    return replace(inp, home_roster=ros["home"], away_roster=ros["away"])


def fit():
    d, box = load()
    k, n = [0] * 4, [0] * 4
    for gm in d["games"]:
        if gm["tip"][:10] >= FIT_END:
            continue
        for side, names in (("home", gm["inp"].home_names), ("away", gm["inp"].away_names)):
            tm = box.side[(gm["gid"], side)]
            for name in names:
                b = min(box.missed(tm, gm["gid"], code(name)), 3)
                n[b] += 1; k[b] += code(name) in box.played[(tm, gm["gid"])]
    print("games", sum(g["tip"][:10] < FIT_END for g in d["games"]), "n", n, "rate", [round(a / b, 4) for a, b in zip(k, n)])


def rung_rows(d, box, recs, variants, want):
    """One row per held-out rung on the games ``want`` accepts; for each variant ``name`` the raw engine p and the tilted-to-main-rung p."""
    by = {g["inp"].game_id.split(":", 1)[1]: g for g in d["games"]}
    rows, status = [], defaultdict(int)
    for suf, rec in sorted(recs.items()):
        if not want(rec["tip"]) or suf not in by:
            continue
        gm = by[suf]
        inp = with_play(gm["inp"], gm["gid"], box)
        draws = {}
        for name, params in variants.items():
            g = B.build_game_draws(inp, replace(d["model"], joint=params))
            sel = A.select_main(BR._quotes(rec["main"]), g)
            r = A.anchor(g, sel["ml"] + sel["spread"] + sel["total"], decision_ts=rec["decision"], ess_floor=A.default_ess_floor(g.n), max_age_s=Q.DEFAULT_MAX_AGE_S)
            status[f"{name}:{r.status}"] += 1
            if r.status == "ok":
                draws[name] = (g, r.w)
        if len(draws) != len(variants):
            continue
        for s in ppl.SERIES["nba"]["props"]:
            f = rec["families"].get(s)
            if not f or not f["markets"]:
                continue
            stat = SERIES_STAT[s]
            for (side, player, _), rungs in BR.ladders_of(rec, s).items():
                if len(rungs) < 2:
                    continue
                main = ppl.pick_main(rungs)
                for rung in rungs:
                    if rung is main:
                        continue
                    row = dict(game=suf, tip=rec["tip"], stat=stat, player=player, line=rung["line"], main_line=main["line"], main_mid=main["mid"], mid=rung["mid"], y=rung["y"])
                    for name, (g, w) in draws.items():
                        x = g.players.get((side, player, stat))
                        if x is not None:
                            row[name] = ppl.engine_p(np.asarray(x), rung["line"], w)
                            row[name + "_rung"] = ppl.engine_rung_p(np.asarray(x), main["line"], main["mid"], rung["line"], w)
                    rows.append(row)
    return rows, dict(status)


def variants_all():
    base = J.JointParams()
    return {("base" if not any(c) else "+".join(f for f, on in zip(FLAGS, c) if on)): replace(base, **dict(zip(FLAGS, c))) for c in itertools.product((False, True), repeat=3)}


def select():
    d, box = load(); v = variants_all()
    rows, status = rung_rows(d, box, records(), v, lambda t: t < CUT)
    full = [r for r in rows if all(r.get(n) is not None and r.get(n + "_rung") is not None for n in v)]
    out = dict(rows=len(rows), rows_scored=len(full), games=len({r["game"] for r in full}), anchor_status=status, logloss={})
    for stat in STATS + ["all"]:
        s = [r for r in full if stat in ("all", r["stat"])]
        out["logloss"][stat] = dict(n=len(s), mid=float(np.mean([ppl.ll(r["mid"], r["y"]) for r in s])),
                                    **{n + suf: float(np.mean([ppl.ll(r[n + suf], r["y"]) for r in s])) for n in v for suf in ("", "_rung")})
    json.dump(out, open(BR.safe_out(os.path.join(HERE, "result_w167_5_select.json")), "w"), indent=1)
    for stat, t in out["logloss"].items():
        print(stat, t["n"], {k: round(x, 4) for k, x in t.items() if k != "n"})


def diagnose():
    """Per stat, per split: the parts of the engine's log-loss miss, the minutes vs per-minute-rate split of the player mean error, variance and zero mass."""
    d, box = load(); recs = records(); by = {g["inp"].game_id.split(":", 1)[1]: g for g in d["games"]}
    v = {"base": J.JointParams(), "corr": J.params_for(VERSION)}
    rows, _ = rung_rows(d, box, recs, v, lambda t: True)
    acc = defaultdict(list)
    for suf, rec in sorted(recs.items()):
        if suf not in by:
            continue
        gm = by[suf]; inp = with_play(gm["inp"], gm["gid"], box)
        gs = {n: B.build_game_draws(inp, replace(d["model"], joint=p)) for n, p in v.items()}
        for side, names, ros in (("home", inp.home_names, inp.home_roster), ("away", inp.away_names, inp.away_roster)):
            for i, name in enumerate(names):
                m = box.mins.get((gm["gid"], code(name)))
                if m is None:
                    continue
                for st in STATS:
                    x = {n: gs[n].players.get((side, code(name), st)) for n in v}
                    a = box.stat.get((gm["gid"], code(name), st))
                    if x["base"] is None or a is None:
                        continue
                    for n in v:
                        dr = np.asarray(x[n], float)
                        acc[(st, n, rec["tip"] >= CUT)].append((a, dr.mean(), dr.var(), (dr == 0).mean(), float(ros.mpg[i]), m))
    out = {}
    for stat in STATS:
        for late, split in ((False, "earlier"), (True, "later")):
            s = [r for r in rows if r["stat"] == stat and (r["tip"] >= CUT) == late and all(r.get(c) is not None for c in ("base", "base_rung", "corr", "corr_rung"))]
            L = {c: float(np.mean([ppl.ll(r[c], r["y"]) for r in s])) for c in ("base", "base_rung", "corr", "corr_rung", "mid")}
            t = dict(rungs=len(s), miss_vs_mid=L["base"] - L["mid"], fixed_by_correction=L["base"] - L["corr"],
                     player_level_left=L["corr"] - L["corr_rung"], shape_and_other=L["corr_rung"] - L["mid"])
            for n in v:
                a = np.array(acc[(stat, n, late)])
                act, mu, var, p0, me, ma = a.T
                rate = mu / me
                em, er = (ma - me) * rate, act - ma * rate           # act - mu = minutes part + per-minute-rate part
                t[n] = dict(player_games=len(a), actual=act.mean(), engine=mu.mean(), minutes_expected=me.mean(), minutes_actual=ma.mean(),
                            mse=((act - mu) ** 2).mean(), bias=(mu - act).mean(), bias_minutes=-em.mean(), bias_rate=-er.mean(), mse_minutes=(em ** 2).mean(), mse_rate=(er ** 2).mean(), mse_cross=2 * (em * er).mean(),
                            var_ratio=((act - mu) ** 2).mean() / var.mean(), zero_engine=p0.mean(), zero_actual=(act == 0).mean())
            out[f"{stat}/{split}"] = t
    json.dump(out, open(BR.safe_out(os.path.join(HERE, "result_w167_5_diagnose.json")), "w"), indent=1, default=float)
    for k, t in out.items():
        print(k, {a: round(b, 4) for a, b in t.items() if a not in v})
        for n in v:
            print("   ", n, {a: round(float(b), 3) for a, b in t[n].items()})


def score():
    d, box = load(); recs = records()
    v = {"base": J.JointParams(), "corr": J.params_for(VERSION)}
    rows, status = rung_rows(d, box, recs, v, lambda t: True)
    sel = [r for r in rows if r["tip"] < CUT]
    for r in rows:
        r["normal"] = SH.normal_p(r["stat"], r["main_line"], r["main_mid"], r["line"])
    chosen = {st: SH.select([r for r in sel if r["stat"] == st], st)[0] for st in STATS}
    for r in rows:
        c = chosen[r["stat"]]
        r["better"] = SH.price(c["family"], c["params"], r["main_line"], r["main_mid"], r["line"])
    cols = ["base", "base_rung", "corr", "corr_rung", "better", "mid"]
    pairs = [("base", "mid"), ("corr", "mid"), ("corr", "base"), ("corr", "better"), ("corr_rung", "mid"), ("corr_rung", "better"), ("corr_rung", "base_rung"), ("base_rung", "better"), ("base_rung", "mid"), ("better", "mid")]
    out = dict(version=VERSION, anchor_status=status, families={k: (c["family"], c["params"]) for k, c in chosen.items()}, tables={})
    for stat in STATS + ["all"]:
        out["tables"][stat] = ppl.table([r for r in rows if r["tip"] >= CUT and stat in ("all", r["stat"])], cols, pairs)
    json.dump(out, open(BR.safe_out(os.path.join(HERE, "result_w167_5_nba.json")), "w"), indent=1, default=float)
    for stat, t in out["tables"].items():
        print(f"\n{stat} rows {t['rows']} games {t['games']} dropped {t['rows_dropped_missing_column']}")
        print("  ll", {c: round(t[f"logloss_{c}"], 4) for c in cols})
        for a, c in pairs:
            print(f"  {a}-{c}: ll {[round(x, 4) for x in t[f'logloss_diff_{a}_minus_{c}']]} brier {[round(x, 4) for x in t[f'brier_diff_{a}_minus_{c}']]}")


if __name__ == "__main__":
    {"fit": fit, "select": select, "diagnose": diagnose, "score": score}[sys.argv[1]]()
