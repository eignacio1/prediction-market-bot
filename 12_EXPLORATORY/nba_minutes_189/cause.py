"""W189.4 step 2: why a team's expected minutes do not add to 240. python cause.py -> CAUSE.txt. Research list = men who played
(player_credit minutes, walk.py); production list = build.py's (team_means / roster)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from _fence import safe_out  # noqa: E402


def load(seasons) -> pd.DataFrame:
    d = pd.concat([pd.read_pickle(HERE / "_raw" / f"list_{s}.pkl") for s in seasons], ignore_index=True)  # ledger-read-ok: build.py's own output
    d["played"] = d.m_real > 0
    d["tg"] = d.gid.astype(str) + ":" + d.team
    return d


def teams(d: pd.DataFrame) -> pd.DataFrame:
    g = d.assign(extra_min=np.where(d.played, 0.0, d.m_base), listed_min=d.m_base,
                 wrong=np.where(d.played, d.m_base - d.m_real, 0.0), listed_real=d.m_real,
                 tries=d.m_tries.where(d.played)).groupby("tg")
    t = g[["extra_min", "listed_min", "wrong", "listed_real"]].sum()
    for c in ("unlisted", "game_min", "listed", "n"):
        t[c] = g[c].first()
    t["tries_min"] = g.tries.sum(min_count=1)
    t["research_real"] = d[d.played & d.m_tries.notna()].groupby("tg").m_real.sum()
    t["after_abs"] = d[d.played].groupby("tg").m_abs.sum()
    return t


def table(t: pd.DataFrame, title: str, out: list) -> None:
    out.append(f"\n== {title}: {len(t)} team-games. listed = extra + real(listed) + wrong; real team = real(listed) + unlisted")
    out.append(f"  {'listed sum/240':16}{'n':>6}{'listed':>8}{'extra':>7}{'wrong':>7}{'unlisted':>9}{'team real':>10}{'after absences':>15}{'research':>10}")
    load = t.listed_min / 240
    for name, m in (("under 0.90", load < 0.9), ("0.90-0.97", (load >= 0.9) & (load < 0.97)), ("within 3%", (load >= 0.97) & (load <= 1.03)),
                    ("1.03-1.10", (load > 1.03) & (load <= 1.1)), ("over 1.10", load > 1.1), ("all", load > 0)):
        x = t[m]
        out.append(f"  {name:16}{len(x):>6}{x.listed_min.mean():>8.1f}{x.extra_min.mean():>7.1f}{x.wrong.mean():>+7.1f}{x.unlisted.mean():>9.1f}"
                   f"{x.game_min.mean():>10.1f}{x.after_abs.mean():>15.1f}{x.tries_min.mean():>10.1f}")
    for name, m in (("over 240", load > 1), ("under 240", load <= 1)):
        x = t[m]
        gap = x.listed_min - 240
        parts = {"extra men": x.extra_min, "wrong minutes": x.wrong, "missing names": -x.unlisted, "overtime": x.game_min - 240}
        out.append(f"  {name}: {100 * len(x) / len(t):.0f}% of team-games, gap {gap.mean():+.1f} = "
                   + ", ".join(f"{k} {v.mean():+.1f}" for k, v in parts.items()))
    out.append(f"  list size after absences: " + ", ".join(f"{n}: {100 * v:.0f}%" for n, v in t.n.value_counts(normalize=True).sort_index().items() if v > .005))


if __name__ == "__main__":
    out: list = []
    for title, seasons in (("fit, 2021-22 to 2024-25", (2022, 2023, 2024, 2025)), ("2026-27 to 12-27 (check)", (2027,))):
        table(teams(load(seasons)), title, out)
    safe_out(HERE / "CAUSE.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
