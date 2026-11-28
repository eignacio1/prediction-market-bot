"""W131.4: build and freeze the H-DEPTH-PAM-5 factor table (12_EXPLORATORY/pam_archetype/PREREG.md section 4).

f_sc = (A + K) / (M + K) per stat s and cell c = (player PIT top archetype, opponent PRF-9 anchor flag).
A = sum of actual stat, M = sum of EXP-047-S's expected stat (the per-player mean the engine is fed, ``_mu``), K = 40 x the cell's
mean S expected stat.  Cells with < 200 training player-games pool into the player's archetype-only row; an archetype-only row
with < 200 is left at f = 1.0 (challenger = S there).  Training seasons 2022-23 .. 2025-26 ONLY; no row dated after
TRAIN_LAST_DATE may enter (``assert_training_window``).  The table is applied at JUDGING time; the forward arm never changes S's p_yes.

Usage: PYTHONPATH=src python3 scripts/pam_pit_factor_table.py <NBA_EVENTS root> [--write]
"""
from __future__ import annotations

import hashlib
import json
import sys
from bisect import bisect_right
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "12_EXPLORATORY" / "pam_archetype" / "factors_frozen.json"
TRAIN_SEASONS = (2023, 2024, 2025, 2026)          # season label = year the season ends: 2023 = 2022-23 ... 2026 = 2025-26
TRAIN_LAST_DATE = "2026-06-30"                    # nothing dated after this may train the table (operator block W131.4)
K_GAMES, MIN_CELL, ANCHOR, ANCHOR_MIN_W = 40.0, 200, "PRF-9", 0.5
STATS = ("points", "rebounds", "assists", "threes")
VERSION = "pam5-factors-w131.4-v1"


# ---------------------------------------------------------------- pure table logic (tested without data)
def assert_training_window(dates) -> str:
    """Raise if any training row is dated after TRAIN_LAST_DATE; return the latest date seen."""
    latest = max(str(d)[:10] for d in dates)
    if latest > TRAIN_LAST_DATE:
        raise ValueError(f"training row dated {latest} is after {TRAIN_LAST_DATE}: no 2026-27 row may enter the PAM5 table")
    return latest


def _f(a: float, m: float, n: int) -> float:
    k = K_GAMES * (m / n)
    return (a + k) / (m + k)


def fit_table(rows: pd.DataFrame) -> dict:
    """rows: one per (player-game, stat) with columns stat, arch, anchor ('anchor'|'none'), mu, y."""
    out: dict = {}
    for stat in STATS:
        x = rows[rows.stat == stat]
        cells, arch_only = {}, {}
        for arch, g in x.groupby("arch"):
            n, a, m = len(g), float(g.y.sum()), float(g.mu.sum())
            arch_only[arch] = dict(n=n, A=a, M=m, f=_f(a, m, n) if n >= MIN_CELL else 1.0, basis="arch" if n >= MIN_CELL else "s_only")
        for (arch, anc), g in x.groupby(["arch", "anchor"]):
            n, a, m = len(g), float(g.y.sum()), float(g.mu.sum())
            if n >= MIN_CELL:
                cells[f"{arch}|{anc}"] = dict(n=n, A=a, M=m, f=_f(a, m, n), basis="cell")
            else:
                cells[f"{arch}|{anc}"] = dict(n=n, A=a, M=m, f=arch_only[arch]["f"], basis="pooled_to_" + arch_only[arch]["basis"])
        out[stat] = dict(cells=cells, arch_only=arch_only)
    return out


def factor_for(table: dict, stat: str, arch: str, anchor: str) -> float:
    """Judging-time lookup: cell, else the archetype-only row, else 1.0 (S unchanged)."""
    t = table["stats"][stat]
    c = t["cells"].get(f"{arch}|{anchor}")
    if c is not None:
        return float(c["f"])
    a = t["arch_only"].get(arch)
    return float(a["f"]) if a is not None else 1.0


def canonical_bytes(table: dict) -> bytes:
    return (json.dumps(table, sort_keys=True, indent=1) + "\n").encode()


# ---------------------------------------------------------------- data build (needs the event store)
def _pit_index(records) -> dict:
    """{player_id: ([effective_from...], [records...])} sorted; lookup mirrors pam.store.resolve_as_of (no supersedes in this store)."""
    by: dict = {}
    for r in records:
        by.setdefault(r.player_id, []).append(r)
    return {p: ([r.effective_from for r in rs], rs) for p, rs in ((p, sorted(v, key=lambda r: r.effective_from)) for p, v in by.items())}


def _lookup_factory(index: dict, name_to_pid: dict, norm_name):
    import datetime as dt

    def lookup(name: str, date: str):
        pid = name_to_pid.get(norm_name(name))
        if pid is None or pid not in index:
            return None, 0.0
        froms, rs = index[pid]
        i = bisect_right(froms, dt.date.fromisoformat(date)) - 1
        if i < 0:
            return None, 0.0
        r = rs[i]
        d = dt.date.fromisoformat(date)
        if r.effective_until is not None and d >= r.effective_until:
            return None, 0.0
        top = max(r.archetypes, key=lambda a: a.weight)
        return top.id, top.weight
    return lookup


def pit_records(games, season: int, params):
    """The builder's record logic (scripts/pam_pit_archetype_build.py) for one season label, with that season's own snapshot dates."""
    import datetime as dt
    from prediction_market_bot.pam import nba_pit_archetype as A, nba_pit_profile as P
    from prediction_market_bot.pam.schema import ArchetypeWeight, Basis, Classifier, PamRecord
    snaps = [f"{season-1}-11-01", f"{season-1}-12-01", f"{season}-01-01", f"{season}-02-01", f"{season}-03-01", f"{season}-04-01", f"{season}-05-01"]
    recs = []
    for i, d in enumerate(snaps):
        pr = P.profile_as_of(games, season, d, min_poss=800.0)
        if pr.empty:          # early-season snapshot with nobody at MIN_POSS_PIT: players stay unclassified until the next snapshot
            continue
        asg = A.assign(pr, params)
        until = dt.date.fromisoformat(snaps[i + 1]) if i + 1 < len(snaps) else None
        day = dt.date.fromisoformat(d)
        for pid, a in asg.iterrows():
            recs.append(PamRecord(
                record_id=f"nbapit:{A.VERSION}:{d}:{pid}", sport="nba", player_id=str(pid),
                archetypes=tuple(ArchetypeWeight(id=k, weight=v) for k, v in a["weights"].items()),
                tier="mass", classified_by=Classifier(kind="model", name="mass", version=A.VERSION),
                effective_from=day, effective_until=until, recorded_at=day, confidence=a["confidence"],
                basis=Basis(seasons=(f"{season-1}-{str(season)[2:]}",), sources=("nba_event_store:pbp+possessions+player_box",),
                            text=f"games strictly before {d}; fit on seasons 2022-2025 only"),
                taxonomy_version="pam_v4", id_map={"nba_person_id": str(pid)}, extra={}))
    return recs


def build_rows(root: Path) -> pd.DataFrame:
    sys.path.insert(0, str(ROOT / "src"))
    for sub in ("12_EXPLORATORY/nba_props_shrunk", "12_EXPLORATORY/nba_props_role", "12_EXPLORATORY"):
        sys.path.insert(0, str(ROOT / sub))
    import run_c2 as RC
    import run_shrunk as RS
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
    from prediction_market_bot.nba_engine import shrunk_means as S
    from prediction_market_bot.pam import nba_pit_archetype as A, nba_pit_profile as P
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    from prediction_market_bot.pregame_shadow import nba_engine_props_shrunk_forecaster as SF
    R, W = RC.R, RC.W
    assert F.ROTATION == 10, "PREREG s3: opponent anchor = top 10 by prior minutes"

    def load(s):
        r = lambda t: pd.read_parquet(root / "raw" / t / f"{t}_{s}.parquet")
        return P.game_table(r("pbp"), r("possessions"), r("player_box"), r("schedule"))
    archetype_train = [2022, 2023, 2024, 2025]            # the archetype mixture's own fit seasons (same as the builder)
    games_tab = pd.concat([load(s) for s in archetype_train + [2026]], ignore_index=True)
    params = A.fit(pd.concat([P.profile_as_of(games_tab, s, f"{s}-07-01", min_poss=1500) for s in archetype_train]))
    recs = [r for s in TRAIN_SEASONS for r in pit_records(games_tab, s, params)]
    index = _pit_index(recs)
    del games_tab

    reg, tips, pb = R.load(root)
    inj = W.load_inj()
    rows, nodata = [], dict(no_report=0, games=0, dnp_excluded=0)
    for s in TRAIN_SEASONS:
        cur, prv = (f"{s-1}-08-01", f"{s}-07-31"), (f"{s-2}-08-01", f"{s-1}-07-31")
        prev = RS.prev_table(pb[pb.game_id.isin([g for g in reg.index if prv[0] <= str(reg.loc[g, "game_date"])[:10] <= prv[1]])])
        league = S.league_band_rates(prev)
        pb_s, games, pl, att = RC.season_inputs(reg, pb, *cur)
        pb_ok = pb_s[pb_s.m > 0]
        lookup = _lookup_factory(index, {norm_name(n): str(int(p)) for n, p in zip(pb_ok["name"], pb_ok["person_id"])}, norm_name)
        fc0 = F.NBAEngineProps(games, pl, {})
        fc = SF.NBAEnginePropsShrunk(games, pl, {}, lambda p, t: (), att, prev=prev, league=league)
        actual = {(g, n): r for g, gg in pb_ok.groupby("game_id") for n, r in
                  zip(gg["name"], gg[["points", "rebounds_total", "assists", "three_pointers_made"]].to_dict("records"))}
        for gid, g, team, ros, onames in RC.team_games(games, tips, inj, fc0, nodata):
            if g["date"] > TRAIN_LAST_DATE:
                continue
            opp = g["away"] if team == g["home"] else g["home"]
            anchor = "anchor" if any((lambda r: r[0] == ANCHOR and r[1] >= ANCHOR_MIN_W)(lookup(n, g["date"]))
                                     for _, n, _ in fc0.roster(opp, g["date"])) else "none"
            fc._out = frozenset(onames)
            mu = fc._mu(ros, dict(game_date=g["date"], home=g["home"], away=g["away"], team=team))
            for i, (_, n, _) in enumerate(ros):
                if norm_name(n) in onames:
                    continue
                act = actual.get((gid, n))
                if act is None:
                    nodata["dnp_excluded"] += 1
                    continue
                arch = lookup(n, g["date"])[0] or "unclassified"
                for stat in STATS:
                    rows.append((s, g["date"], gid, team, n, arch, anchor, stat, float(mu[stat][i]), float(act[RC.COL[stat]])))
        print("season", s, "rows", len(rows), flush=True)
    df = pd.DataFrame(rows, columns=["season", "date", "game_id", "team", "player", "arch", "anchor", "stat", "mu", "y"])
    df.attrs["nodata"] = nodata
    return df


def main(argv) -> int:
    root = Path(argv[0])
    df = build_rows(root)
    latest = assert_training_window(df.date)
    table = dict(version=VERSION, prereg="12_EXPLORATORY/pam_archetype/PREREG.md section 4",
                 training_seasons=["2022-23", "2023-24", "2024-25", "2025-26"], training_first_date=str(df.date.min())[:10],
                 training_last_date=latest, train_last_date_cap=TRAIN_LAST_DATE, k_games=K_GAMES, min_cell_rows=MIN_CELL,
                 anchor=dict(archetype=ANCHOR, min_weight=ANCHOR_MIN_W, top_n=10), n_player_games=int(len(df) // len(STATS)),
                 n_team_games_dropped_no_report=int(df.attrs["nodata"]["no_report"]), stats=fit_table(df))
    data = canonical_bytes(table)
    print("sha256", hashlib.sha256(data).hexdigest(), "player_games", table["n_player_games"], "window", table["training_first_date"], latest)
    if "--write" in argv:
        sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
        from _fence import safe_out
        safe_out(OUT).write_bytes(data)
        print("written", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
