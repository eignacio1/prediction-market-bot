#!/usr/bin/env python3
"""W189.2: one game built twice with one seed, a star in and then ruled out; what the part says on the same real quotes. No outcome is read.
usage: star.py nba|nfl EVENT "Name" ROWS.jsonl SAVED OUT_DIR   (football: W189_TEAM = his team)
NBA: SAVED is the draws root holding <event>.inputs.json; both builds read an empty injury report, one of them naming the star Out.
NFL: SAVED is the as-of time; both builds go through the who-is-out path, one of them with the star's name on the list."""
import json
import os
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402


def build_nba(event, name, saved, out, rows):
    import night  # noqa: F401 - the night's switches and paths
    from prediction_market_bot.board_draws import producers as PR
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
    from prediction_market_bot.nba_engine import board_draws_nba as B, who_plays as WP

    rec = json.loads((Path(saved) / "nba" / f"{event}.inputs.json").read_text())  # ledger-read-ok: one game's inputs record
    as_of = datetime.fromisoformat(night.AS_OF.replace("Z", "+00:00"))
    prior, table = WP.load_prior(), WP.load_share_table()
    got = []
    for official in ({}, {norm_name(name): "Out"}):
        tonight = {"official": official, "official_at": as_of, "lineup": {"home": None, "away": None}, "lineup_at": None}
        inp, model, meta = WP.compose(rec, prior, tonight, as_of, table)
        if inp is None:
            raise SystemExit(f"cannot price: {meta['reason']}")
        inp = replace(inp, usual_pts=tuple(rec["usual_pts"]) if rec.get("usual_pts") else None)
        g = B.build_game_draws(inp, model)
        game = PR.Game("nba", event, rec["away"], rec["home"], datetime.fromisoformat(rec["tip"]))
        got.append(PR.finalize(g, game, as_of, joint_version=rec.get("joint_version", "base")))
    return got


def build_nfl(event, name, as_of, out, rows):
    import football
    from prediction_market_bot.board_draws import store
    from prediction_market_bot.nfl_engine import who_is_out as W

    os.environ["PM_NFL_WHO_IS_OUT"] = "1"
    man = {"man": name, "unit": "SK", "status": sorted(W.SURE_OUT)[0], "share": 0.9, "played": 12}   # a regular starter, surely out
    team_of = os.environ["W189_TEAM"]
    got = []
    for label, gone in (("in", []), ("out", [man])):
        W.load = lambda *a, **k: []
        W.for_team = lambda _rows, _s, _w, team, _t, gone=gone: (gone if team == team_of else [], "ok")
        sys.argv = ["football.py", str(out / label), as_of, event]
        football.main()
        got.append(store.load(str(out / label / "draws"), f"nfl:{event}"))
    return got


def main() -> int:
    sport, event, name, rows_path, saved, out = sys.argv[1:7]
    out = Path(out)
    rows = []
    with open(rows_path) as fh:  # ledger-read-ok: this block's own scratch rows
        for line in fh:
            r = json.loads(line)
            r.setdefault("market_ticker", r.get("ticker"))
            if f"-{event}-" in r["market_ticker"]:
                rows.append(r)
    before, after = (build_nba if sport == "nba" else build_nfl)(event, name, saved, out, rows)

    import numpy as np
    from prediction_market_bot.board_draws import legs as L, price as P
    from prediction_market_bot.decision_trees.game_path import players as PL

    now = before.as_of
    mates, gone_rows, lines = [], 0, []
    for r in sorted(rows, key=lambda x: x["market_ticker"]):
        t = r["market_ticker"]
        leg = L.parse_ticker(t)
        if f"{str(r.get('market_type')).lower()}|{r.get('band')}" in PL.COVERS and leg.player:
            a, b = (PL.decide(r, {"draws": d, "now": now}) for d in (before, after))
            if a["our_p"] is None:
                continue
            if b["our_p"] is None:
                gone_rows += 1
                continue
            mates.append((t, a, b))
        elif not leg.player:
            ps = []
            for d in (before, after):
                got = P.price_leg(d, leg, PL._weights(d)[0])
                ps.append(None if got["p"] is None else (got["p"] if leg.yes else 1 - got["p"]))
            if None not in ps:
                lines.append((t, r.get("yes_bid"), r.get("yes_ask"), ps[0], ps[1]))

    def means(d):
        w = PL._weights(d)[0]
        w = np.full(d.n, 1 / d.n) if w is None else w
        return float(w @ np.asarray(d.home, float)), float(w @ np.asarray(d.away, float))

    flips = [(t, a, b) for t, a, b in mates if a["lean"]["side"] != b["lean"]["side"]]
    moved = sorted(mates, key=lambda x: -abs(x[2]["our_p"] - x[1]["our_p"]))
    say = lambda s: s or "none"  # noqa: E731
    h0, a0 = means(before)
    h1, a1 = means(after)
    page = [f"# {name} in, then ruled out: {event}", "",
            f"Same seed ({before.seed} and {after.seed}), {before.n} games each, the same quotes. Shadow only: no order, no outcome read.", "",
            f"- Team score, home / away: in {h0:.1f} / {a0:.1f}, out {h1:.1f} / {a1:.1f}",
            f"- His own rows: {gone_rows} stop answering",
            f"- Teammates' and opponents' rows answered both ways: {len(mates)}; price moves 2c or more on {sum(abs(b['our_p'] - a['our_p']) >= 0.02 for _, a, b in mates)}; "
            f"lean changes on {len(flips)}", "", "## Leans that change", "",
            "| ticker | ask | ours in | ours out | lean in | lean out |", "|---|---|---|---|---|---|"]
    ask = {r["market_ticker"]: r.get("yes_ask") for r in rows}
    page += [f"| {t} | {ask[t]} | {a['our_p']:.3f} | {b['our_p']:.3f} | {say(a['lean']['side'])} | {say(b['lean']['side'])} |" for t, a, b in flips[:40]]
    page += ["", "## Ten largest price moves", "", "| ticker | ours in | ours out |", "|---|---|---|"]
    page += [f"| {t} | {a['our_p']:.3f} | {b['our_p']:.3f} |" for t, a, b in moved[:10]]
    page += ["", "## Team lines", "", "| ticker | ask | ours in | ours out |", "|---|---|---|---|"]
    big = sorted(lines, key=lambda x: -abs(x[4] - x[3]))
    page += [f"| {t} | {ask_} | {p0:.3f} | {p1:.3f} |" for t, _bid, ask_, p0, p1 in big[:12]]
    page += ["", f"{len(lines)} team-line rows priced both ways; {sum(abs(x[4] - x[3]) >= 0.02 for x in lines)} move 2c or more."]
    target = safe_out(HERE / f"STAR_OUT_{sport.upper()}.md")
    target.write_text("\n".join(page) + "\n")
    print("\n".join(page[:9]))
    print(page[-1], "->", target, "stamps:", after.inputs_stamp.get("who_is_out"), after.inputs_stamp.get("who_is_out_applied"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
