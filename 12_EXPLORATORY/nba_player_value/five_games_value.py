"""W178.3 step 5: 177.1's five games with one column added (news + value) and each absent player priced on their own.

Usage: PYTHONPATH=src:scripts:. python3 five_games_value.py <NBA_EVENTS root> <cache dir of repro_177.py> <kalshi candles dir>
Writes FIVE_GAMES_VALUE.md beside this file; 177.1's FIVE_GAMES.md is not touched. The value column goes through
``player_value.shift`` with values as of each game date and the weights fitted on 2022-23..2024-25.
"""
from __future__ import annotations

import json
import math
import pickle
import sys
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit as Fit  # noqa: E402  (puts nba_engine_v3, nba_availability and 12_EXPLORATORY on the path)
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(Fit.EXP / "nba_who_plays"))
import five_games as F5  # noqa: E402
from prediction_market_bot.nba_engine import player_value as PV, who_plays as WP  # noqa: E402


def values_at(days):
    """{day: the values dict ``player_value.shift`` reads, built from games before that day only}."""
    b = pickle.loads((Fit.CACHE / "build.pkl").read_bytes())
    _F, _rates, _rdf, names = pickle.loads((Fit.CACHE / "factors.pkl").read_bytes())
    st = pickle.loads((Fit.CACHE / "stints.pkl").read_bytes())
    ids = sorted({p for s in ("home", "away") for i in range(1, 6) for p in st[f"{s}{i}"].unique()})
    index = {p: i for i, p in enumerate(ids)}
    des, box = Fit.Design(st, index), Fit.Box(b, st, index)
    gm = b["gm"].copy()
    gm.index = gm.index.astype(str)
    season, day = gm.season.to_dict(), gm.day.to_dict()
    row_s, row_d = np.array([season[g] for g in des.game]), np.array([day[g] for g in des.game])
    box_s, box_d = np.array([season[g] for g in box.game]), np.array([day[g] for g in box.game])
    team = np.array([str(b["sid"].at[g, f"{s}_team_id"]) for g, s in zip(box.game, box.side)])
    fixed = Fit.fit_fixed(des, box, row_s, box_s, team)
    nm = names.assign(person_id=names.person_id.map(Fit.pid)).drop_duplicates("person_id").set_index("person_id")["norm_name"]
    weights = json.loads((HERE / "results.json").read_text())["versions"]["declared_value_and_minutes"]["margin_weights"]["2026"]
    vals = Fit.Values(des, box, row_s, row_d, box_s, box_d, fixed)
    out = {}
    for d, o, dd, mins in vals.walk(Fit.SEEN, days):
        players = {}
        for i in sorted(np.flatnonzero(mins > 0), key=lambda i: mins[i]):
            players[nm.get(ids[i], ids[i])] = {"o": float(o[i]), "d": float(dd[i])}
        out[d] = {"as_of": (d - timedelta(days=1)).isoformat(), "replacement": fixed["repl"], "pace": fixed["pace"],
                  "weights": {"margin": weights, "total": [0.0, 0.0]}, "players": players}
    return out


def main(root: Path, cache: Path, candles: Path):
    composed, drawn, games = [], [], []
    real_compose, real_draws, real_one = F5.WP.compose, F5.B.build_game_draws, F5.one

    def compose(*a, **k):
        composed.append(real_compose(*a, **k))
        return composed[-1]

    def draws(*a, **k):
        drawn.append(real_draws(*a, **k))
        return drawn[-1]

    def one(c, *a):
        lines = real_one(c, *a)
        games.append((c, lines, composed[-3][2], drawn[-1]))     # tonight's compose and tonight's draws
        return lines

    F5.WP.compose, F5.B.build_game_draws, F5.one, F5.safe_out = compose, draws, one, lambda p: _Null()
    F5.main(root, cache, candles)
    at = values_at(sorted({pd.Timestamp(c["date"]).date() for c, *_ in games}))

    doc = ["# 177.1's five games with player value added (W178.3)", "",
           "Columns as in `../nba_who_plays/FIVE_GAMES.md`, plus **News + value**: the news price moved by `player_value.shift`.",
           "Player points are the same draws as **news**: this block moves the margin; putting it inside the draws is 178.4's wiring.",
           "The total does not move (its fitted version failed, so the values file carries zero weight for it).",
           "**The shift failed its pass rule** (see RESULT). This table shows what it does, not that it is right.", ""]
    for c, lines, meta, after in games:
        d = pd.Timestamp(c["date"]).date()
        v = at[d]
        got = PV.shift(c["home"], c["away"], d, None, {"who_out": meta["who_out"]}, values=v)
        s = got["margin"]

        def winner(tk):
            k = math.floor(s)
            f = s - k
            p = [F5.PR.price_leg(replace(after, home=after.home + j, away=after.away), F5.L.parse_ticker(tk))["p"] for j in (k, k + 1)]
            return (1 - f) * p[0] + f * p[1]

        margin = float(np.mean(after.home) - np.mean(after.away)) + s
        h, a = float(np.mean(after.home)) + s / 2, float(np.mean(after.away)) - s / 2
        own = c["side"]
        for ln in lines:
            if not ln.startswith("|"):
                doc.append(ln)
                continue
            cells = [x.strip() for x in ln.strip("|").split("|")]
            label = cells[0]
            if label == "Line":
                new = "News + value"
            elif set(label) <= {"-"}:
                new = "---"
            elif label.startswith("Winner"):
                new = f"{winner(c['win']):.3f}"
            elif label.startswith("Spread"):
                new = f"{c['home']} {-margin:+.1f}"
            elif label.startswith("Team total"):
                team = label.rsplit(" ", 1)[1]
                new = f"{h if team == c['home'] else a:.1f}"
            else:
                new = "same"
            cells.insert(4, new)
            doc.append("| " + " | ".join(cells) + " |")
        w0, w1 = v["weights"]["margin"]
        doc += [f"Margin shift, {c['home']} positive: **{s:+.2f}**.", "",
                "| Ruled out | Min | Value per 100 | Points of value missing | What the shift does to their team's margin |", "|---|---|---|---|---|"]
        for side in ("home", "away"):
            for w in sorted(meta["who_out"].get(side, []), key=lambda w: -w["minutes"]):
                p = v["players"].get(WP.norm_name(w["name"]))
                val = None if p is None else p["o"] + p["d"]
                above = 0.0 if p is None else val - v["replacement"]["o"] - v["replacement"]["d"]
                pts = w["minutes"] / 48.0 * above * v["pace"] / 100.0
                effect = -w0 * pts - w1 * w["minutes"] / 48.0
                doc.append(f"| {w['name'].title()} ({c[side]}) | {w['minutes']:.0f} | {'unknown' if val is None else f'{val:+.1f}'} | {pts:+.1f} | {effect:+.2f} |")
        doc.append("")
    doc += ["## Reading it", "",
            f"- The shift is `-{w0:.2f} x points of value missing + {-w1:.2f} x (minutes / 48)` for the absent player's own team.",
            "- The second term hands back a little for every minute out, because `eng_margin` already charged for those minutes.",
            "  So a role player near replacement level moves the price slightly **toward** their own team.", ""]
    safe_out(HERE / "FIVE_GAMES_VALUE.md").write_text("\n".join(doc))
    print("\n".join(doc))


class _Null:
    def write_text(self, *_a):
        return 0


if __name__ == "__main__":
    main(*(Path(a).resolve() for a in sys.argv[1:4]))
