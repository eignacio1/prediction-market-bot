"""Build NFL point-in-time PAM mass-tier archetype records for QB/RB/WR/TE (W133.3). Fit on seasons <= 2025 only
(end-of-season profiles dated <= 2026-03-01); write one snapshot per 2026 regular-season game week to
qualitative_data/pam_pit/nfl/records.jsonl (append-only). Public nflverse stats only.
Usage: PYTHONPATH=src python3 scripts/pam_nfl_pit_build.py [--write]"""
from __future__ import annotations
import datetime as dt, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_store  # noqa: E402
from prediction_market_bot.pam import nfl_pit_archetype as A
from prediction_market_bot.pam.schema import ArchetypeWeight, Basis, Classifier, PamRecord
from prediction_market_bot.pam.store import PamStore

RAW = data_store.path("exp_output/NFL_EVENTS/raw/rosters", evidence_first=True).parent
PBP_DIR = data_store.path("exp_output/NFL_EVENTS/raw/pbp")
OUT_ROOT = Path(__file__).resolve().parents[1] / "qualitative_data" / "pam_pit"
COLS = ["season", "week", "game_id", "game_date", "season_type", "posteam", "defteam", "pass_attempt", "rush_attempt", "qb_dropback",
        "qb_scramble", "qb_kneel", "sack", "qb_hit", "complete_pass", "air_yards", "yards_after_catch", "xyac_mean_yardage",
        "pass_location", "run_location", "yardline_100", "yards_gained", "passer_player_id", "rusher_player_id", "receiver_player_id"]
TRAIN_SEASONS, EVAL = [2020, 2021, 2022, 2023, 2024, 2025], 2026
POSMAP = {"QB": "QB", "RB": "RB", "HB": "RB", "FB": "RB", "WR": "WR", "TE": "TE"}


def load_pbp() -> pd.DataFrame:
    fr = [pd.read_parquet(PBP_DIR / f"pbp_{s}.parquet", columns=COLS) for s in range(2019, EVAL + 1)]
    return pd.concat(fr, ignore_index=True)


def pos_map(season: int) -> dict[str, str]:
    r = pd.read_parquet(RAW / "rosters" / f"roster_{season}.parquet")
    r = r.dropna(subset=["gsis_id", "position"])
    return {g: POSMAP[p] for g, p in zip(r["gsis_id"], r["position"]) if p in POSMAP}


def names(season: int) -> dict[str, str]:
    r = pd.read_parquet(RAW / "rosters" / f"roster_{season}.parquet").dropna(subset=["gsis_id"])
    c = "full_name" if "full_name" in r.columns else "player_name"
    return dict(zip(r["gsis_id"], r[c]))


def build(pbp: pd.DataFrame):
    train = {p: [] for p in A.POSITIONS}
    for s in TRAIN_SEASONS:
        d = dt.date(s + 1, 3, 1)
        for pos, t in A.profiles_as_of(pbp, d, pos_map(s)).items():
            train[pos].append((d, t))
    params = A.fit(train)
    pm = pos_map(EVAL)
    g = pbp[(pbp["season"] == EVAL) & (pbp["season_type"] == "REG")]
    wk = g.groupby("week")["game_date"].min().sort_index()
    snaps = [(int(w), pd.to_datetime(d).date()) for w, d in wk.items()]
    recs = []
    for i, (w, day) in enumerate(snaps):
        until = snaps[i + 1][1] if i + 1 < len(snaps) else None
        for pos, prof in A.profiles_as_of(pbp, day, pm).items():
            if prof.empty:
                continue
            asg = A.assign(pos, prof, params)
            for pid, a in asg.iterrows():
                vals = {k: (None if pd.isna(prof.loc[pid, k]) else round(float(prof.loc[pid, k]), 4)) for k in A.FEATURES[pos]}
                recs.append(PamRecord(
                    record_id=f"nflpit:{A.VERSION}:{day}:{pid}", sport="nfl", player_id=str(pid),
                    archetypes=tuple(ArchetypeWeight(id=k, weight=v) for k, v in a["weights"].items()),
                    tier="mass", classified_by=Classifier(kind="model", name="mass", version=A.VERSION),
                    effective_from=day, effective_until=until, recorded_at=day, confidence=a["confidence"],
                    basis=Basis(seasons=(str(EVAL - 1), str(EVAL)), sources=("nflverse:play_by_play", "nflverse:rosters"),
                                text=f"regular-season plays in {EVAL-1}-{EVAL} strictly before {day} (week {w}); fit on seasons 2020-2025 only"),
                    taxonomy_version="pam_v4", id_map={"gsis_id": str(pid)},
                    extra={"position": pos, "week": w, "profile": vals, "volume": a["volume"], "profile_version": A.VERSION,
                           "unbuilt_archetypes": list(A.UNBUILT), "fit_n": params["pos"][pos]["n_train"]}))
    return recs, params


if __name__ == "__main__":
    recs, params = build(load_pbp())
    byp = {}
    for r in recs:
        byp.setdefault(r.extra["position"], set()).add(r.player_id)
    print(len(recs), "records;", {k: len(v) for k, v in byp.items()}, "distinct players by position")
    if "--write" in sys.argv:
        print("written", PamStore(OUT_ROOT).append(recs))
        (OUT_ROOT / "nfl" / "fit_params.json").write_text(json.dumps(params, sort_keys=True, indent=1))
        nm = names(EVAL)
        (OUT_ROOT / "nfl" / "name_map.json").write_text(json.dumps({k: nm.get(k) for s in byp.values() for k in s if nm.get(k)}, sort_keys=True))
