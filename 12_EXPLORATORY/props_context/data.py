"""W175.5 data for props_context: loaders, the 2025 PAM backfill (in memory, never written to the PAM store) and the leaves for
12_EXPLORATORY/scorer_props/rows.csv. SEAL: no game starting on or after 2026-11-01 is loaded."""
import datetime as dt
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "src"), str(REPO / "12_EXPLORATORY"), str(REPO / "scripts")]
import data_store  # noqa: E402
from prediction_market_bot.decision_trees import props_context as PC  # noqa: E402
from prediction_market_bot.pam import nfl_pit_archetype as NFLA, nhl_pit_archetype as NHLA  # noqa: E402
from prediction_market_bot.pam.schema import ArchetypeWeight, Classifier, PamRecord  # noqa: E402
from prediction_market_bot.pam.store import PamStore  # noqa: E402

MAIN = Path("/Users/earlignacio/Documents/Claude/Projects/Prediction Markets")
PBP = data_store.path("exp_output/NFL_EVENTS/raw/pbp")
NFL_RAW = data_store.path("exp_output/NFL_EVENTS/raw/rosters", evidence_first=True).parent
SCHEDULES = PBP.parent / "schedules/schedules_20261125T055732Z.parquet"
NHL_STORE = MAIN / "exp_output/NHL_EVENTS"
LIVE = REPO / "qualitative_data/archive_vendor/snapshots/live"
PIT = REPO / "qualitative_data/pam_pit"
SEAL = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
ET = ZoneInfo("America/New_York")


def kickoffs():
    s = pd.read_parquet(SCHEDULES)
    s = s[s.season.isin([2025, 2026]) & s.gametime.notna()]
    out = {r.game_id: dt.datetime.fromisoformat(f"{r.gameday}T{r.gametime}").replace(tzinfo=ET) for r in s.itertuples()}
    return {k: v for k, v in out.items() if v < SEAL}


def _record(sport, pid, a, day, until):
    return PamRecord(record_id=f"backfill:{sport}:{day}:{pid}", sport=sport, player_id=str(pid),
                     archetypes=tuple(ArchetypeWeight(id=k, weight=v) for k, v in a["weights"].items()), tier="mass",
                     classified_by=Classifier(kind="model", name="mass", version="backfill"), effective_from=day,
                     effective_until=until, recorded_at=day, confidence=a["confidence"])


def _weekly(first, last):
    days = [first + dt.timedelta(days=7 * i) for i in range((last - first).days // 7 + 2)]
    return list(zip(days, days[1:]))


def nfl_backfill():
    """Weekly (Tuesday) snapshots over the 2025 season, with the committed fit_params (fitted on 2020-2025: the class
    boundaries saw all of 2025; each player's features did not see past the snapshot day)."""
    import json
    params = json.loads((PIT / "nfl/fit_params.json").read_text())
    cols = ["season", "week", "game_id", "game_date", "season_type", "posteam", "defteam", "pass_attempt", "rush_attempt",
            "qb_dropback", "qb_scramble", "qb_kneel", "sack", "qb_hit", "complete_pass", "air_yards", "yards_after_catch",
            "xyac_mean_yardage", "pass_location", "run_location", "yardline_100", "yards_gained", "passer_player_id",
            "rusher_player_id", "receiver_player_id"]
    pbp = pd.concat([pd.read_parquet(PBP / f"pbp_{s}.parquet", columns=cols) for s in (2024, 2025)], ignore_index=True)
    ros = pd.read_parquet(NFL_RAW / "rosters/roster_2025.parquet").dropna(subset=["gsis_id", "position"])
    pos = {"QB": "QB", "RB": "RB", "HB": "RB", "FB": "RB", "WR": "WR", "TE": "TE"}
    pm = {g: pos[p] for g, p in zip(ros.gsis_id, ros.position) if p in pos}
    out = []
    for day, until in _weekly(dt.date(2025, 9, 2), dt.date(2026, 2, 3)):
        for p, prof in NFLA.profiles_as_of(pbp, day, pm).items():
            if not prof.empty:
                out += [_record("nfl", i, a, day, until) for i, a in NFLA.assign(p, prof, params).iterrows()]
    return out


def nhl_backfill():
    """Weekly snapshots over the Feb-Jun 2026 rows (fit_params use profiles through 2026-06-30: same caveat)."""
    import json
    params = json.loads((PIT / "nhl/fit_params.json").read_text())
    tab = {t: pd.concat([pd.read_parquet(NHL_STORE / f"{t}_{s}.parquet") for s in (2024, 2025)], ignore_index=True)
           for t in ("games", "events", "box_players", "rosters")}
    shots = NHLA.shot_table(tab["events"])
    out = []
    for day, until in _weekly(dt.date(2026, 2, 23), dt.date(2026, 6, 15)):
        for g, prof in NHLA.profiles_as_of(tab, day, shots).items():
            if not prof.empty:
                out += [_record("nhl", i, a, day, until) for i, a in NHLA.assign(g, prof, params).iterrows()]
    return out


def sport_data(sport, backfill=True):
    store = PamStore(PIT)
    if sport == "nfl":
        ko = kickoffs()
        games, lines, names = PC.load_nfl([PBP / f"pbp_{s}.parquet" for s in (2024, 2025, 2026)],
                                          {**_prior_kickoffs(), **ko}, [NFL_RAW / f"rosters/roster_{s}.parquet" for s in range(2024, 2027)])
        pam = store.load("nfl") + (nfl_backfill() if backfill else [])
    else:
        games, lines, names = PC.load_nhl(NHL_STORE, (2024, 2025, 2026))
        games = [g for g in games if g.start < SEAL]
        keep = {g.gid for g in games}
        lines = [x for x in lines if x.gid in keep]
        pam = store.load("nhl") + (nhl_backfill() if backfill else [])
    return PC.SportData(sport, games, lines, names, pam, LIVE / sport)


def _prior_kickoffs():
    s = pd.read_parquet(SCHEDULES)
    s = s[(s.season == 2024) & s.gametime.notna()]
    return {r.game_id: dt.datetime.fromisoformat(f"{r.gameday}T{r.gametime}").replace(tzinfo=ET) for r in s.itertuples()}


def row_leaves():
    """rows.csv plus the six leaves at each row's quote time, the unknown reasons, and the game cluster key."""
    rows = pd.read_csv(REPO / "12_EXPLORATORY/scorer_props/rows.csv")
    out = []
    for sport, part in rows.groupby("sport"):
        data = sport_data(sport.lower())
        sides = {g.gid: (g.home, g.away) for g in data.games}
        for r in part.to_dict("records"):
            gid = str(int(float(r["game"]))) if sport == "NHL" else r["game"]
            if gid not in sides:
                out.append({**r, **{k: "unknown" for k in PC.LEAVES}, "why": {k: "game_not_in_store" for k in PC.LEAVES}, "pid": None})
                continue
            opp = next(t for t in sides[gid] if t != r["team"]) if r["team"] in sides[gid] else ""
            start = dt.datetime.fromtimestamp(r["start"], dt.timezone.utc)
            at = dt.datetime.fromtimestamp(r["quote_ts"], dt.timezone.utc)
            out.append({**r, **PC.props_context(r["player"], r["team"], opp, start, at, data)})
    return pd.DataFrame(out)
