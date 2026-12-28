"""W184.4 step 3: tonight's terms on top of recent form, one at a time, fit 2021-23, held 2023-24. Writes TONIGHT.json.
PYTHONPATH=src python tonight.py <NBA_EVENTS raw>"""
from __future__ import annotations

import collections
import json
import sys
from datetime import date as D
from pathlib import Path

import numpy as np
import pandas as pd

import fit as F
from _fence import safe_out

SV = F.SV
STATS = SV.STATS
STAR_USG, STAR_MIN = 24, 24


def terms(b: pd.DataFrame, raw: Path) -> pd.DataFrame:
    """opp_{s}: tries the opponent has allowed per minute to this player's position, against the league (shrunk by 10 games).
    vac_{s}: usual tries of non-star rotation team-mates not in tonight's box, over the team's usual. b2b."""
    sch = pd.concat([pd.read_parquet(raw / "schedule" / f"schedule_{s}.parquet", columns=["game_id", "home_team_id", "away_team_id"])
                     for s in sorted(b.season.unique())])
    other = {}
    for g, h, a in zip(sch.game_id, sch.home_team_id, sch.away_team_id):
        other[(g, h)], other[(g, a)] = a, h
    n = len(b)
    out = {f"{t}_{s}": np.zeros(n) for t in ("opp", "vac") for s in STATS}
    out["b2b"] = np.zeros(n)
    started = collections.defaultdict(collections.Counter)      # person -> positions he has started at, earlier games
    for season, cur in b.groupby("season", sort=True):
        allowed = collections.defaultdict(lambda: np.zeros(5))   # (defence, pos) -> minutes, four opportunities
        league = collections.defaultdict(lambda: np.zeros(5))
        games_of = collections.Counter()
        hist = collections.defaultdict(lambda: collections.defaultdict(list))   # team -> person -> (min, opps..., use, tm, tu)
        recent = collections.defaultdict(lambda: collections.deque(maxlen=5))
        last_day = {}
        for date, day in cur.groupby("date", sort=True):
            groups = list(day.groupby(["game_id", "team_id"], sort=True))
            for (gid, team), g in groups:
                opp = other.get((gid, team))
                here = set(g.person_id)
                team_use = collections.defaultdict(float)
                missing = np.zeros(4)
                h = hist[team]
                usual = np.zeros(4)
                for p, v in h.items():
                    if len(v) < 4 or not any(p in s for s in recent[team]):
                        continue
                    a = np.array(v)
                    mpg = a[:, 0].mean()
                    if mpg < 10:
                        continue
                    per = a[:, 1:5].mean(0)
                    usual += per
                    t = a[-10:]
                    use = 100 * t[:, 5].sum() * (t[:, 6].sum() / 5) / max(t[:, 0].sum() * t[:, 7].sum(), 1e-9)
                    if p not in here and not (use >= STAR_USG and t[:, 0].mean() >= STAR_MIN):
                        missing += per
                yesterday = last_day.get(team)
                b2b = 1.0 if yesterday and (D.fromisoformat(date) - yesterday).days == 1 else 0.0
                for i, p in zip(g.index, g.person_id):
                    pos = started[p].most_common(1)[0][0] if started[p] else None
                    out["b2b"][i] = b2b
                    for j, s in enumerate(STATS):
                        out[f"vac_{s}"][i] = missing[j] / usual[j] if usual[j] > 0 else 0.0
                        al, lg = allowed[(opp, pos)], league[pos]
                        if pos and al[0] > 0 and lg[1 + j] > 0:
                            k = games_of[opp]
                            out[f"opp_{s}"][i] = k / (k + 10) * ((al[1 + j] / al[0]) / (lg[1 + j] / lg[0]) - 1)
            for (gid, team), g in groups:
                opp = other.get((gid, team))
                games_of[team] += 1
                tm = float(g["min"].sum())
                use = g.field_goals_attempted + 0.44 * g.free_throws_attempted + g.turnovers
                tu = float(use.sum())
                vals = g[["min", "o_points", "o_rebounds", "o_assists", "o_threes"]].to_numpy()
                for p, row, u, position in zip(g.person_id, vals, use, g.position):
                    pos = started[p].most_common(1)[0][0] if started[p] else None
                    if pos:
                        allowed[(opp, pos)] += row
                        league[pos] += row
                    hist[team][p].append((*row, u, tm, tu))
                    if position:
                        started[p][position] += 1
                recent[team].append(set(g.person_id))
                last_day[team] = D.fromisoformat(date)
    return pd.concat([b, pd.DataFrame(out, index=b.index)], axis=1)


def design(t: pd.DataFrame, s: str, k: int, extra) -> np.ndarray:
    cols = [t[f"d5_{s}_{k}"].to_numpy(), t[f"d10_{s}_{k}"].to_numpy()]
    for e in extra:
        cols.append(np.ones(len(t)) if e == "level" else t["b2b"].to_numpy() if e == "rest" else t[f"{e}_{s}"].to_numpy())
    return np.column_stack(cols)


def score(d: pd.DataFrame, s: str, k: int, extra, fit_on=(2022, 2023), held=2024):
    tr = d[d.season.isin(fit_on) & d[f"rate_{s}"].notna()]
    te = d[(d.season == held) & d[f"rate_{s}"].notna()]
    base = lambda t: np.maximum((t[f"rate_{s}"] * t["min"]).to_numpy(), 0.05)
    c = F.solve(tr[F.COL[s]].to_numpy(), base(tr), design(tr, s, k, extra))
    mean = base(te) * np.clip(1 + design(te, s, k, extra) @ c, SV.LO, SV.HI)
    return (te[F.COL[s]].to_numpy() - mean) ** 2, te.game_id.to_numpy(), c


def main(raw: Path) -> None:
    fitted = json.loads((F.HERE / "FIT.json").read_text())
    d = terms(F.walk(F.box(raw, (2021,) + F.FIT)), raw)
    out = {}
    for s in STATS:
        k = fitted["form"][s]["k"]
        form, games, _ = score(d, s, k, [])
        res, kept = {}, []
        for term in ("level", "opp", "vac", "rest"):
            err, _g, c = score(d, s, k, [term])
            res[term] = dict(F.clustered(err - form, games), coef=round(float(c[2]), 4))
            if term != "level" and res[term]["mean"] < 0:
                kept.append(term)
        together = None
        if kept:
            err, _g, _c = score(d, s, k, kept)
            together = F.clustered(err - form, games)
        _e, _g, c = score(d, s, k, kept, fit_on=F.FIT)
        out[s] = {"one_at_a_time_vs_form": res, "kept": kept, "together_vs_form": together,
                  "final_coef": {n: round(float(v), 4) for n, v in zip(["a", "b"] + kept, c)}}
    safe_out(F.HERE / "TONIGHT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
