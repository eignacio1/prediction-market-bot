"""W186.2 step 6: one December slate on the server's producer (scripts/board_draws_produce.run), dry, low memory on: every line, player and pair
before and after this block. One process per arm, so each peak is its own:
  slate.py before STORE_ROOT DATE SCRATCH_DIR HH:MM > SCRATCH_DIR/before.json
  slate.py after  STORE_ROOT DATE SCRATCH_DIR HH:MM > SCRATCH_DIR/after.json
  slate.py compare DATE SCRATCH_DIR HH:MM NAME.md          (NAME is written beside this file)"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "scripts"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
BASE = {"PM_BOARD_LOW_MEM": "on", "ARROW_DEFAULT_MEMORY_POOL": "system", "PM_NHL_TEAM_FORM": "on", "PM_NHL_ENDGAME": "on",
        "PM_NHL_PLAYER_DRAWS": "1", "PM_NHL_PLAYER_USAGE": "1", "PM_MUSE_SNAPSHOT_VENDOR": "on"}
ARMS = {"before": {}, "after": {"PM_NHL_SOURCE_STAMP": "on"}}


def produce(store_root, date, out, hhmm):
    """One arm, its switches already in the environment."""
    import pandas as pd
    import board_draws_produce as P
    from prediction_market_bot.board_draws import box_sources as BS
    from prediction_market_bot.nhl_engine.frozen import KALSHI_TO_STORE
    back = {v: k for k, v in KALSHI_TO_STORE.items()}
    g = pd.read_parquet(Path(store_root) / "games_2026.parquet", columns=["game_date_et", "home", "away", "start_time_utc"])
    g = g[g.game_date_et.astype(str).str[:10] == date]
    y, m, d = date.split("-")
    mon = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()[int(m) - 1]
    events = [f"KXNHLGAME-{y[2:]}{mon}{d}{back.get(r.away, r.away)}{back.get(r.home, r.home)}" for r in g.itertuples()]
    as_of = P.PR.utc(f"{date}T{hhmm}:00Z")
    r = P.run("nhl", as_of, events, BS.NhlBoxSource(store_root=store_root), out, dry_run=False, horizon_h=20.0)
    print(json.dumps(r, sort_keys=True, default=str))


def legs_for(g):
    from prediction_market_bot.board_draws.legs import Leg
    key = g.game_id if g.game_id.startswith("nhl:") else "nhl:" + g.game_id.split(":")[-1]

    def leg(t, kind, **kw):
        return Leg(ticker=t, sport="nhl", game_key=key, kind=kind, **kw)

    lines = [leg(f"ML-{s}", "ml", side=s) for s in ("home", "away")]
    lines += [leg(f"SPREAD-{s}-{x}", "spread", side=s, line=x) for s in ("home", "away") for x in (2, 3)]
    lines += [leg(f"TOTAL-{x}", "total", line=x) for x in (5, 6, 7)]
    lines += [leg(f"TEAMTOT-{s}-{x}", "team_total", side=s, line=x) for s in ("home", "away") for x in (3, 4)]
    lines += [leg(f"P{p}-TOTAL-2", "total", line=2, period=p) for p in (1, 2, 3)]
    players = [leg(f"{s}:{who}:{stat}", "player", side=s, player=who, stat=stat, line=1) for (s, who, stat) in sorted(g.players)]
    return lines, players


def pairs_for(g, lines, players):
    """For each side the two likeliest scorers: with each other, across sides, with the winner and the total; plus three kinds that stay refused."""
    from prediction_market_bot.board_draws import price as PR
    by = {l.ticker: l for l in lines}
    top = {}
    for s in ("home", "away"):
        mine = [l for l in players if l.side == s and l.stat == "points"]
        top[s] = sorted(mine, key=lambda l: -PR.price_leg(g, l)["p"])[:2]
    out = []
    for s, o in (("home", "away"), ("away", "home")):
        if len(top[s]) < 2 or not top[o]:
            continue
        a, b, c = top[s][0], top[s][1], top[o][0]
        out += [("teammates", a, b), ("skater_team winner", a, by[f"ML-{s}"]), ("skater_team total", a, by["TOTAL-6"])]
        if s == "home":
            out.append(("opponents", a, c))
        goals = [l for l in players if l.side == s and l.player == a.player and l.stat == "goals"]
        saves = [l for l in players if l.stat == "saves" and l.side == o]
        assists = [l for l in players if l.side == s and l.player == b.player and l.stat == "assists"]
        out += [("same player", a, x) for x in goals] + [("goalie saves", a, x) for x in saves[:1]] + [("assists", a, x) for x in assists]
    return out


def main(date, scratch, hhmm, name):
    scratch = Path(scratch)
    runs = {arm: json.loads((scratch / f"{arm}.json").read_text().strip().splitlines()[-1]) for arm in ARMS}
    import numpy as np
    from prediction_market_bot.board_draws import price as PR, store
    now_ids = PR.NHL_SHAPE_MODEL_IDS
    files = {arm: sorted((scratch / arm).rglob("*.npz")) or sorted(p for p in (scratch / arm).rglob("*") if p.is_file()) for arm in ARMS}
    md = [f"# W186.2 step 6: the {date} slate at {hhmm}Z, producer run dry with {' '.join(f'{k}={v}' for k, v in BASE.items() if k.startswith('PM_'))}", "",
          "Before = the code on main (pairs refused on end-game draws, no source stamp). After = this block. Fair values from the draws; no order, no quote read.", ""]
    for arm, r in runs.items():
        md.append(f"- {arm}: {r['written']} of {r['games']} games built, skipped {r['skipped']}, peak {r['peak_rss_mb']} MB, {r['seconds']} s")
    moved = n_lines = n_players = 0
    kinds, rows, stamps = {}, [], []
    for fb, fa in zip(files["before"], files["after"]):
        key = f"nhl:{fa.stem}" if ":" not in fa.stem else fa.stem
        gb, ga = store.load(str(scratch / "before"), key), store.load(str(scratch / "after"), key)
        if gb is None or ga is None:
            raise SystemExit(f"could not load {key} from {fa}")
        lines, players = legs_for(ga)
        for l in lines + players:
            moved += PR.price_leg(gb, l)["p"] != PR.price_leg(ga, l)["p"]
        n_lines += len(lines)
        n_players += len(players)
        st = ga.inputs_stamp
        stamps.append(f"| {ga.game_id} | {st['goalie'].get('file')} | {st['goalie'].get('age_hours')} | {st['goalie'].get('home') and st['goalie']['home'].get('name')} "
                      f"| {st['goalie'].get('away') and st['goalie']['away'].get('name')} | {st['goalie'].get('rate_source')} | {st['absences']['status']} |")
        for kind, a, b in pairs_for(ga, lines, players):
            PR.NHL_SHAPE_MODEL_IDS = now_ids - {"nhl_engine_board_draws_endgame_v1"}
            before = PR.price_joint(gb, [a, b])
            PR.NHL_SHAPE_MODEL_IDS = now_ids
            after = PR.price_joint(ga, [a, b])
            k = kinds.setdefault(kind, [0, 0, 0, []])
            k[0] += 1
            k[1] += before["p_all"] is not None
            if after["p_all"] is not None:
                k[2] += 1
                k[3].append(100 * (after["p_all"] - after["p_naive"]))
            rows.append(f"| {ga.game_id} | {kind} | {a.ticker} + {b.ticker} | refused | " +
                        (f"{after['p_all']:.3f} (legs apart {after['p_naive']:.3f}) |" if after["p_all"] is not None else f"refused: {after['legs_unpriced'][0]['reason']} |"))
    md += ["", f"Lines priced per arm: {n_lines}; player legs: {n_players}; prices that differ between the arms: {moved}.", "",
           "| pair kind | tried | priced before | priced after | mean cents from legs-apart |", "|---|---|---|---|---|"]
    md += [f"| {k} | {v[0]} | {v[1]} | {v[2]} | {np.mean(v[3]):+.2f} |" if v[3] else f"| {k} | {v[0]} | {v[1]} | 0 | - |" for k, v in kinds.items()]
    md += ["", "| game | goalie file | age h | home goalie | away goalie | rate from | absences |", "|---|---|---|---|---|---|---|", *stamps,
           "", "Every pair tried:", "", "| game | kind | legs | before | after |", "|---|---|---|---|---|", *rows, ""]
    safe_out(HERE / name).write_text("\n".join(md))
    print("\n".join(md[:30 + len(stamps)]))


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        main(*sys.argv[2:6])
    else:
        arm, store_root, date, scratch, hhmm = sys.argv[1:6]
        os.environ.update({**BASE, **ARMS[arm]})
        produce(store_root, date, Path(scratch) / arm, hhmm)
