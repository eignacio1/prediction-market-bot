"""Build NHL point-in-time PAM mass-tier archetype records for skaters (F, D) and goalies (G) (W136.2). Fit on 2025-26 only
(profiles dated <= 2026-06-30); write one snapshot per 2026-27 regular-season game date to
qualitative_data/pam_pit/nhl/records.jsonl (append-only). Public NHL API data in the event store, $0.
Usage: PYTHONPATH=src python3 scripts/pam_nhl_pit_build.py [--write]"""
from __future__ import annotations
import dataclasses as dc, datetime as dt, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_store  # noqa: E402
from prediction_market_bot.pam import nhl_pit_archetype as A
from prediction_market_bot.pam.schema import ArchetypeWeight, Basis, Classifier, PamRecord
from prediction_market_bot.pam.store import PamStore

STORE = data_store.path("exp_output/NHL_EVENTS", evidence_first=True)
OUT_ROOT = Path(__file__).resolve().parents[1] / "qualitative_data" / "pam_pit"
TRAIN_DATES = [dt.date(2026, 1, 15), dt.date(2026, 4, 1), dt.date(2026, 6, 1)]   # 2025-26 only; all <= FIT_CUTOFF
EVAL = 2026
CONF_STEP = 0.10
W_STEP = 0.10


def _same(w0: dict, w1: dict) -> bool:
    """Same archetype ids and every weight within W_STEP."""
    return set(w0) == set(w1) and all(abs(w0[k] - w1[k]) < W_STEP for k in w0)


def load() -> dict[str, pd.DataFrame]:
    out = {}
    for t, k in (("games", "games"), ("events", "events"), ("box_players", "box_players"), ("rosters", "rosters")):
        out[k] = pd.concat([pd.read_parquet(STORE / f"{t}_{s}.parquet") for s in (2025, 2026)], ignore_index=True)
    return out


def build(tab: dict[str, pd.DataFrame], root_date: dt.date | None = None):
    shots = A.shot_table(tab["events"])
    train = {g: [] for g in A.GROUPS}
    for d in TRAIN_DATES:
        for g, t in A.profiles_as_of(tab, d, shots).items():
            train[g].append((d, t))
    params = A.fit(train)
    gm = tab["games"]
    gm = gm[(gm["season"] == EVAL) & (gm["game_type"] == 2) & gm["game_state"].isin(["OFF", "FINAL"])]
    days = sorted(set(pd.to_datetime(gm["game_date_et"]).dt.date))
    ros = tab["rosters"].drop_duplicates("player_id", keep="last").set_index("player_id")
    nm = {int(i): f"{r['first']} {r['last']}" for i, r in ros.iterrows()}
    # change-only emission: a player gets a new record on a game date only when the mixture (ids / weights) changes or confidence
    # moved >= CONF_STEP since the last record; each record stays valid until that player's next one (open for the last), so
    # resolve_as_of(D) is still "the mixture computed from games before D". Keeps the file near the size of the NBA / NFL stores.
    last: dict[str, tuple] = {}
    prior: dict[str, int] = {}
    recs: list[PamRecord] = []
    for day in days:
        asof = day + dt.timedelta(days=1)   # profile through the games ON `day`; effective the next calendar day (no same-day leak)
        for g, prof in A.profiles_as_of(tab, asof, shots).items():
            if prof.empty:
                continue
            asg = A.assign(g, prof, params)
            for pid, a in asg.iterrows():
                key = str(pid)
                prev = last.get(key)
                if prev is not None and _same(prev[0], a["weights"]) and abs(prev[1] - a["confidence"]) < CONF_STEP:
                    continue
                if key in prior:
                    old = recs[prior[key]]
                    recs[prior[key]] = dc.replace(old, effective_until=asof)
                vals = {k: (None if pd.isna(prof.loc[pid, k]) else round(float(prof.loc[pid, k]), 2)) for k in A.FEATURES[g]}
                prior[key] = len(recs)
                last[key] = (a["weights"], a["confidence"])
                recs.append(PamRecord(
                    record_id=f"nhlpit:{A.VERSION}:{asof}:{pid}", sport="nhl", player_id=key,
                    archetypes=tuple(ArchetypeWeight(id=k, weight=v) for k, v in a["weights"].items()),
                    tier="mass", classified_by=Classifier(kind="model", name="mass", version=A.VERSION),
                    effective_from=asof, effective_until=None, recorded_at=asof, confidence=a["confidence"],
                    basis=Basis(seasons=(str(EVAL - 1), str(EVAL)), sources=("nhl:api-web:events", "nhl:api-web:boxscore"),
                                text=f"games through {day}"),
                    taxonomy_version="pam_v4", id_map={"nhl_id": key},
                    extra={"g": g, "profile": vals, "volume": a["volume"], "profile_version": A.VERSION}))
    nm = {str(k): v for k, v in nm.items()}
    import pathlib
    (OUT_ROOT / "nhl").mkdir(parents=True, exist_ok=True)
    params["unbuilt_archetypes"] = list(A.UNBUILT)
    params["name_map_n"] = len(nm)
    build.name_map = nm
    return recs, params


if __name__ == "__main__":
    recs, params = build(load())
    byg = {}
    for r in recs:
        byg.setdefault(r.extra["g"], set()).add(r.player_id)
    print(len(recs), "records;", {k: len(v) for k, v in byg.items()}, "distinct players by group")
    if "--write" in sys.argv:
        print("written", PamStore(OUT_ROOT).append(recs))
        used = {r.player_id for r in recs}
        (OUT_ROOT / "nhl" / "name_map.json").write_text(json.dumps({k: v for k, v in build.name_map.items() if k in used}, sort_keys=True))
        (OUT_ROOT / "nhl" / "fit_params.json").write_text(json.dumps(params, sort_keys=True, indent=1))
