"""After the single judging: which terms earned their place, the passer changes, the biggest gaps, what the close knows.
Usage: python3 analyze.py <data_dir>. Reads judge_games.csv; changes nothing that was judged."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

import build as B
from _fence import safe_out

HERE = Path(__file__).resolve().parent


class ZeroQB(dict):
    """A passer cache that says every passer is average: the rating with no quarterback in it."""

    def __init__(self, data):
        super().__init__()
        self.v = ({p: 0.0 for p in data.qb_i}, 0.0)

    def __contains__(self, k):
        return True

    def __getitem__(self, k):
        return self.v


def table(rows: list, cols: list) -> str:
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    return "\n".join(out) + "\n"


def main(d: Path) -> None:
    data = B.Data(d)
    c = B.chosen()
    prm, coef, p_q = c["params"], c["coef"], c["p_questionable_missed"]
    x = pd.read_csv(HERE / "judge_games.csv")
    games = data.games[data.games.game_id.isin(x.game_id)]
    inp = {r.game_id: data.inputs(r, p_q) for r in games.itertuples()}
    g = games.set_index("game_id").loc[x.game_id]

    # ---- terms
    print("== terms: MSE with the term minus without it (negative = earns its place), 95% by week")
    nq = B.walk(data, [2024, 2025, 2026], prm, coef, p_q, {}, ZeroQB(data))
    z = x.merge(nq[["game_id", "margin", "total"]].rename(columns={"margin": "wo_qm", "total": "wo_qt"}), on="game_id")
    for name in ("starters_out", "wind", "stakes", "rest"):
        z[f"wo_{name}_m"], z[f"wo_{name}_t"] = z.margin - z[f"m_{name}"], z.total - z[f"t_{name}"]
    for name, mc, tc in (("quarterback", "wo_qm", "wo_qt"), *((n, f"wo_{n}_m", f"wo_{n}_t") for n in ("starters_out", "wind", "stakes", "rest"))):
        for what, col in (("margin", mc), ("total", tc)):
            r = B.paired(z, what, col, f"y_{what}")
            moved = int(((z[what] - z[col]).abs() > 1e-9).sum())
            print(f"  {name:12s} {what:6s} {r['mse_diff']:+8.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}]  games moved {moved}")

    # ---- expected starter
    wrong = []
    for r in games.itertuples():
        i = inp[r.game_id]
        for side in ("home", "away"):
            team, actual = getattr(r, f"{side}_team"), getattr(r, f"{side}_qb_id")
            prior = [s for s in data.starts.get(team, []) if s[0] < r.day]
            wrong.append({"week1": r.week == 1, "ours": i[f"{side}_qb"] != actual, "last": (prior[-1][2] if prior else None) != actual})
    w = pd.DataFrame(wrong)
    print("== expected starter wrong: ours %.1f%% of %d team games (week 1 %.1f%%, later %.1f%%); plain last-start rule %.1f%%" % (
        100 * w.ours.mean(), len(w), 100 * w[w.week1].ours.mean(), 100 * w[~w.week1].ours.mean(), 100 * w["last"].mean()))

    # ---- per team view
    rows = []
    for r, m in zip(games.sort_values("day").itertuples(), x.set_index("game_id").loc[games.sort_values("day").game_id].itertuples()):
        for side, sgn in (("home", 1), ("away", -1)):
            rows.append({"team": getattr(r, f"{side}_team"), "season": r.season, "week": r.week, "day": r.day, "gid": r.game_id,
                         "exp": inp[r.game_id][f"{side}_qb"], "act": getattr(r, f"{side}_qb_id"), "why": inp[r.game_id][f"{side}_qb_why"],
                         "ours": sgn * m.margin, "close": sgn * m.close_margin, "lead": sgn * m.lead_margin})
    t = pd.DataFrame(rows)
    changes, qcache = [], {}
    for _, seq in t.groupby(["team", "season"]):
        seq = seq.sort_values("day").to_dict("records")
        for a, b in zip(seq, seq[1:]):
            if b["why"] == "last starter ruled out" and b["exp"] == b["act"] and b["exp"] != a["act"]:
                day = games[(games.season == b["season"]) & (games.week == b["week"])].day.min()
                if day not in qcache:
                    qcache[day] = data.passer_values(day, prm["prior_n"], prm["hl_q"])[0]
                v = qcache[day]
                changes.append({"game": b["gid"], "team": b["team"], "out": data.names.get(a["act"]), "in": data.names.get(b["act"]),
                                "passer_diff": v[b["act"]] - v[a["act"]],
                                "our_move": (b["ours"] - b["lead"]) - (a["ours"] - a["lead"]),
                                "close_move": (b["close"] - b["lead"]) - (a["close"] - a["lead"]),
                                "our_raw": b["ours"] - a["ours"], "close_raw": b["close"] - a["close"]})
    ch = pd.DataFrame(changes)
    print("== changes seen before kickoff: %d; correlation of close move with our move %.2f, with the passer difference %.2f; close pts per our passer pt %.2f; mean |close move| %.1f, |our move| %.1f, |passer diff| %.1f" % (
        len(ch), ch.close_move.corr(ch.our_move), ch.close_move.corr(ch.passer_diff),
        float(np.polyfit(ch.passer_diff, ch.close_move, 1)[0]), ch.close_move.abs().mean(), ch.our_move.abs().mean(), ch.passer_diff.abs().mean()))
    print("== raw moves (no lead subtracted): correlation %.2f, mean |close| %.1f, |ours| %.1f" % (
        ch.close_raw.corr(ch.our_raw), ch.close_raw.abs().mean(), ch.our_raw.abs().mean()))
    top = ch.reindex(ch.passer_diff.abs().sort_values(ascending=False).index).head(10)
    recs = [{**r, **{k: f"{r[k]:+.1f}" for k in ("passer_diff", "our_move", "close_move", "our_raw", "close_raw")}} for r in top.to_dict("records")]
    safe_out(HERE / "qb_table.md").write_text(
        "# Ten quarterback changes (2024 to 2026 before November)\n\nThe ten with the largest gap between the two passers' values, among all "
        f"{len(ch)} changes the expected-starter rule saw before kickoff (last starter ruled out, and the named man started).\n"
        "`passer_diff` = new passer's value minus old, points a game. `our_move` / `close_move` = how far our margin / the closing margin "
        "moved against the plain lead (which knows no quarterback) from the team's previous game. `our_raw` / `close_raw` = the plain change in each margin. All four carry the opponent's own changes. A starter coming back is not in this table.\n\n"
        + table(recs, ["game", "team", "out", "in", "passer_diff", "our_move", "close_move", "our_raw", "close_raw"]))

    # ---- twenty biggest differences
    big = []
    for r in x.assign(gap=(x.margin - x.close_margin)).sort_values("gap", key=abs, ascending=False).head(20).to_dict("records"):
        i = inp[r["game_id"]]
        why = [f"{n} {r['m_' + n]:+.1f}" for n in ("teams", "quarterback", "starters_out", "wind", "stakes") if abs(r["m_" + n]) >= 1.0]
        note = [f"{i[s + '_qb_name']} expected for {i[s]}" for s in ("home", "away") if i[s + "_qb"] != g.loc[r["game_id"], s + "_qb_id"]]
        big.append({"game": r["game_id"], "ours": f"{r['margin']:+.1f}", "close": f"{r['close_margin']:+.1f}", "result": f"{r['y_margin']:+.0f}",
                    "nearer": "us" if abs(r["margin"] - r["y_margin"]) < abs(r["close_margin"] - r["y_margin"]) else "close",
                    "why": "; ".join(why) or "home edge", "wrong passer": "; ".join(note) or "-"})
    near = sum(b["nearer"] == "us" for b in big)
    print("== twenty biggest margin differences: we were nearer the result in", near)
    safe_out(HERE / "differences.md").write_text(
        f"# Twenty games where our margin differs most from the close (home minus away)\n\nWe were nearer the result in {near} of 20. "
        "`why` = our terms of a point or more. `wrong passer` = the man we expected, who did not start.\n\n" + table(big, ["game", "ours", "close", "result", "nearer", "why", "wrong passer"]))

    # ---- what the close still knows
    changed = set(t[t.apply(lambda r: r.why == "last starter ruled out", axis=1)].gid)
    prev_start = {}
    for r in t.sort_values("day").itertuples():
        if r.team in prev_start and prev_start[r.team] != r.act:
            changed.add(r.gid)
        prev_start[r.team] = r.act

    def line(label, m):
        y = x[m]
        if len(y) == 0:
            return None
        ours, close = (y.margin - y.y_margin) ** 2, (y.close_margin - y.y_margin) ** 2
        return {"group": label, "games": len(y), "our miss": f"{np.sqrt(ours.mean()):.2f}", "close miss": f"{np.sqrt(close.mean()):.2f}",
                "mse gap": f"{(ours - close).mean():+.1f}", "avg |ours - close|": f"{(y.margin - y.close_margin).abs().mean():.2f}"}

    cols = ["group", "games", "our miss", "close miss", "mse gap", "avg |ours - close|"]
    groups = [line("all", x.index == x.index)]
    for lab, lo, hi in (("weeks 1-3", 1, 3), ("weeks 4-9", 4, 9), ("weeks 10-14", 10, 14), ("weeks 15-18", 15, 18), ("playoffs", 19, 30)):
        groups.append(line(lab, (x.week >= lo) & (x.week <= hi)))
    ch_mask = x.game_id.isin(changed)
    groups += [line("a passer changed", ch_mask), line("same passers", ~ch_mask)]
    for u in ("OL", "SK", "DL", "BK", "CB"):
        m = x.game_id.map(lambda k: max(inp[k]["home_out"].get(u, 0), inp[k]["away_out"].get(u, 0)) >= 1.0)
        groups.append(line(f"a side missing 1+ {u} starter", m))
    teams = t.assign(d=t.close - t.ours).groupby("team").d.agg(["mean", "count"]).sort_values("mean")
    tr = [{"team": k, "games": int(v["count"]), "close minus ours, pts": f"{v['mean']:+.2f}"} for k, v in pd.concat([teams.head(6), teams.tail(6)]).iterrows()]
    tot = (x.total - x.close_total)
    safe_out(HERE / "close_knows.md").write_text(
        "# What the closing line still knows (margin, 2024 to 2026 before November)\n\n" + table([r for r in groups if r], cols)
        + "\n## Teams the close rates most differently from us (negative: we rate them higher)\n\n" + table(tr, ["team", "games", "close minus ours, pts"])
        + f"\nTotals: ours minus close averages {tot.mean():+.2f} points, average size {tot.abs().mean():.2f}.\n")
    print((HERE / "close_knows.md").read_text())
    print((HERE / "qb_table.md").read_text())
    print((HERE / "differences.md").read_text())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
