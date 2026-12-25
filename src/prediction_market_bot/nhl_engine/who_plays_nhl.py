"""NHL who is playing (W178.5): missing skater value -> a goals shift for each side. Challenger, default OFF (``PM_NHL_WHO_PLAYS=on``).

The one judged form (12_EXPLORATORY/nhl_who_plays/SPEC.md, result RESULT_W178_5.md): value above replacement in goals per game
(``values.csv.gz``: 5v5 and power-play adjusted plus-minus plus shrunk finishing, from the two earlier seasons), summed over the positive-value
skaters who are out, MINUS the team's usual missing value this season (its ratings already carry that), times one coefficient, capped per side.
The study and the live path share the functions below. A team with no row in the injury file is UNKNOWN (no shift), never healthy. Penalty kill is
not valued. Never raises on missing input: it returns zero shifts with the reason.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd

from prediction_market_bot.decision_trees.filters.nhl_depth import norm_name

SWITCH = "PM_NHL_WHO_PLAYS"
VALUES = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nhl_who_plays" / "values.csv.gz"
B = 1.80                        # goals fit, 2022-23..2025-26 (RUN.md). The pass rule FAILED (RESULT_W178_5.md): switch stays OFF
CAP, FLOOR = 0.35, 0.3          # goals per side: largest shift, smallest expected goals
LOOKBACK, RECENT, HALF_LIFE = 40, 10, 40.0
INJURY_KIND = "injuries"
# W181.7: the NHL public API's own scratch lists, collected to a file and read beside the Muse rows. Default OFF. NOT judged: injured
# reserve is mostly not on these lists, so a team read from scratches alone can look healthier than usual (12_EXPLORATORY/news_181).
SCRATCH_SWITCH = "PM_NHL_SCRATCHES"
SCRATCH_DIR = Path(__file__).resolve().parents[3] / "data" / "raw" / "nhl_scratches"
NHL_API = "https://api-web.nhle.com/v1"
OUT_RE = re.compile(r"\b(out|ir|ltir|injured reserve|suspended|suspension|scratch|scratched)\b")
NOT_OUT_RE = re.compile(r"\b(day to day|questionable|doubtful|probable|game time decision|expected|available|returns?)\b")

_TEAMS = dict(ANA="anaheim ducks", BOS="boston bruins", BUF="buffalo sabres", CGY="calgary flames", CAR="carolina hurricanes",
              CHI="chicago blackhawks", COL="colorado avalanche", CBJ="columbus blue jackets", DAL="dallas stars", DET="detroit red wings",
              EDM="edmonton oilers", FLA="florida panthers", LAK="los angeles kings", MIN="minnesota wild", MTL="montreal canadiens",
              NSH="nashville predators", NJD="new jersey devils", NYI="new york islanders", NYR="new york rangers", OTT="ottawa senators",
              PHI="philadelphia flyers", PIT="pittsburgh penguins", SJS="san jose sharks", SEA="seattle kraken", STL="st louis blues",
              TBL="tampa bay lightning", TOR="toronto maple leafs", UTA="utah mammoth", VAN="vancouver canucks", VGK="vegas golden knights",
              WSH="washington capitals", WPG="winnipeg jets")
TEAM_CODES = {**{k.lower(): k for k in _TEAMS}, **{v: k for k, v in _TEAMS.items()}, **{v.rsplit(" ", 1)[-1]: k for k, v in _TEAMS.items()},
              "la": "LAK", "nj": "NJD", "sj": "SJS", "tb": "TBL", "utah hockey club": "UTA", "utah": "UTA", "maple leafs": "TOR",
              "blue jackets": "CBJ", "red wings": "DET", "golden knights": "VGK"}


def enabled() -> bool:
    return os.environ.get(SWITCH, "off").strip().lower() == "on"


def team_code(name) -> Optional[str]:
    return TEAM_CODES.get(norm_name(name))


def skater_parts(v: Optional[dict], toi_s: float) -> tuple:
    """(offence, defence) goals per game above replacement for a values row at ``toi_s`` a game; no row (no history) is replacement: (0, 0)."""
    if v is None:
        return 0.0, 0.0
    off = v["off5"] * toi_s * v["sh5"] / 3600 + v["offpp"] * toi_s * v["shpp"] / 3600 + v["fin"] - v["rep_off"]
    dfn = -v["def5"] * toi_s * v["sh5"] / 3600 - v["rep_dfn"]
    return float(off), float(dfn)


def missing_value(players, values: dict, cap_skater: float = None) -> tuple:
    """Sum of (offence, defence) over the out skaters with positive total value. ``players`` = {player_id: recent toi seconds}.
    ``cap_skater`` (W179.3): the most one skater can be worth in goals per game; offence and defence are scaled together."""
    o = d = 0.0
    who = []
    for pid, toi in players.items():
        po, pd_ = skater_parts(values.get(pid), toi)
        if po + pd_ > 0:
            if cap_skater is not None and po + pd_ > cap_skater:
                po, pd_ = po * cap_skater / (po + pd_), pd_ * cap_skater / (po + pd_)
            o, d = o + po, d + pd_
            who.append((pid, round(po + pd_, 3)))
    return o, d, who


class TeamState:
    """One team's season in date order: who dressed, recent ice time, and the decayed mean of its missing value (what its ratings already hold)."""

    def __init__(self) -> None:
        self.games: list = []           # sets of dressed skater ids, oldest first
        self.toi: dict = {}             # player -> last RECENT ice times for this team
        self.sum = [0.0, 0.0]
        self.weight = 0.0

    def known(self, last_team: dict, team) -> dict:
        """{player: recent toi} dressed for this team in its last LOOKBACK games and not for another team since."""
        ids = set().union(*self.games[-LOOKBACK:]) if self.games else set()
        return {p: sum(self.toi[p]) / len(self.toi[p]) for p in ids if last_team.get(p) == team}

    def base(self) -> Optional[tuple]:
        return (self.sum[0] / self.weight, self.sum[1] / self.weight) if self.weight else None

    def clean_out(self, dressed: dict, last_team: dict, team) -> dict:
        """The clean set: known skaters who dressed in neither the previous game nor this one."""
        prev = self.games[-1] if self.games else set()
        return {p: t for p, t in self.known(last_team, team).items() if p not in prev and p not in dressed}

    def fold(self, dressed: dict, last_team: dict, team, miss: tuple) -> None:
        if self.games:                  # the first game of a season has no clean set, so it does not enter the usual level
            decay = 0.5 ** (1.0 / HALF_LIFE)
            self.sum = [self.sum[0] * decay + miss[0], self.sum[1] * decay + miss[1]]
            self.weight = self.weight * decay + 1
        self.games.append(set(dressed))
        for p, t in dressed.items():
            if last_team.get(p) != team:
                self.toi[p] = []
                last_team[p] = team
            self.toi[p] = (self.toi.get(p, []) + [float(t)])[-RECENT:]


def walk(games, values: dict, cap_skater: float = None):
    """``games`` = (game_id, team, {player: toi_s}) in date order for one season. Returns ({(game_id, team): row}, {team: TeamState}, last_team);
    every row is read before its own game is folded in."""
    teams: dict = {}
    last: dict = {}
    rows = {}
    for gid, team, dressed in games:
        st = teams.setdefault(team, TeamState())
        # a skater who has since dressed elsewhere is no longer known here; dressing tonight for this team is known tonight
        o, d, who = missing_value(st.clean_out(dressed, last, team), values, cap_skater)
        base = st.base()
        rows[(gid, team)] = dict(miss_off=o, miss_def=d, x_off=o - base[0] if base else 0.0, x_def=d - base[1] if base else 0.0, out=who)
        st.fold(dressed, last, team, (o, d))
    return rows, teams, last


def side_shift(lam: float, b: float, x_off_own: float, x_def_opp: float) -> float:
    """Goals added to one side: fewer for its own missing offence, more for the opponent's missing defence. Capped; expected goals floored."""
    d = max(-CAP, min(CAP, -b * x_off_own + b * x_def_opp))
    return max(lam + d, min(lam, FLOOR)) - lam


def load_values(season: int, path: Path = VALUES) -> dict:
    v = pd.read_csv(path)  # ledger-read-ok: small committed table
    v = v[v["season"] == season]
    return {int(r["player_id"]): r for r in v.to_dict("records")}


def state_from_store(root, season: int, as_of: datetime, values: dict, cap_skater: float = None):
    """This season's TeamStates from the event store: finished games only (start + 4 h <= as_of). Box scores are read as inputs, never scores."""
    root = Path(root)
    g = pd.read_parquet(root / f"games_{season}.parquet",  # ledger-read-ok: one season's schedule
                        columns=["game_id", "game_type", "game_state", "start_time_utc", "home_team_id", "home", "away"])
    t0 = pd.to_datetime(g["start_time_utc"], utc=True)
    g = g[g["game_type"].isin([2, 3]) & g["game_state"].isin(["OFF", "FINAL"]) & (t0 + pd.Timedelta(hours=4) <= pd.Timestamp(as_of))]
    bx = pd.read_parquet(root / f"box_players_{season}.parquet", columns=["game_id", "is_home", "player_id", "group", "toi_s"])  # ledger-read-ok: one season's box, four columns
    bx = bx[bx["game_id"].isin(g["game_id"]) & (bx["group"] != "goalies") & (bx["toi_s"] > 0)]
    by = {k: dict(zip(d["player_id"].astype(int), d["toi_s"])) for k, d in bx.groupby(["game_id", "is_home"])}
    games = [(r.game_id, code, by[(r.game_id, is_home)]) for r in g.sort_values(["start_time_utc", "game_id"]).itertuples()
             for is_home, code in ((True, r.home), (False, r.away)) if (r.game_id, is_home) in by]
    _, teams, last = walk(games, values, cap_skater)
    return teams, last


def roster_names(root, season: int) -> dict:
    """{player_id: (normalized name, position)} from this season's and last season's rosters (goalies included, so they are not 'unmatched')."""
    out = {}
    for s in (season - 1, season):
        p = Path(root) / f"rosters_{s}.parquet"
        if p.exists():
            r = pd.read_parquet(p, columns=["player_id", "first", "last", "position"]).drop_duplicates("player_id", keep="last")  # ledger-read-ok: one season's roster, four columns
            out.update({int(a): (norm_name(f"{b} {c}"), d) for a, b, c, d in r.itertuples(index=False)})
    return out


def _json_rows(path: Path) -> list:
    """The player rows of one jsonl file; a line that does not parse is skipped."""
    rows = []
    for line in path.read_text().splitlines():  # ledger-read-ok: one day's injury or scratch file
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and r.get("player"):
            rows.append(r)
    return rows


def scratches_enabled() -> bool:
    return os.environ.get(SCRATCH_SWITCH, "off").strip().lower() == "on"


def _get(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pmbot-nhl-shadow/1"}), timeout=10) as r:
        return json.load(r)


def scratch_rows(date_et: str, now: datetime, fetch=_get) -> list:
    """One row per scratched player of the day's games. ``snapshot_at_utc`` is OUR read time: the source gives no publication time."""
    stamp = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for g in fetch(f"{NHL_API}/score/{date_et}").get("games", []):
        try:
            info = fetch(f"{NHL_API}/gamecenter/{g['id']}/right-rail").get("gameInfo") or {}
        except (OSError, ValueError, KeyError):
            continue
        for side in ("home", "away"):
            for p in (info.get(f"{side}Team") or {}).get("scratches") or []:
                name = f"{(p.get('firstName') or {}).get('default', '')} {(p.get('lastName') or {}).get('default', '')}".strip()
                if name:
                    rows.append({"snapshot_at_utc": stamp, "publication_time": "unknown", "game_id": g["id"], "game_date": date_et,
                                 "team": g[f"{side}Team"]["abbrev"], "player": name, "player_id": p.get("id"), "status": "scratch",
                                 "game_state": g.get("gameState"), "source_url": f"{NHL_API}/gamecenter/{g['id']}/right-rail"})
    return rows


def collect_scratches(date_et: str, now: datetime, directory: Path = SCRATCH_DIR, fetch=_get) -> int:
    """Append players not seen before to ``scratches-<date>.jsonl``, so each row keeps the FIRST time we read it. Returns rows added."""
    path = Path(directory) / f"scratches-{date_et}.jsonl"
    seen = {(r.get("game_id"), r.get("player_id")) for r in (_json_rows(path) if path.is_file() else [])}
    new = [r for r in scratch_rows(date_et, now, fetch) if (r["game_id"], r["player_id"]) not in seen]
    if new:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a") as fh:
            fh.writelines(json.dumps(r, sort_keys=True) + "\n" for r in new)
    return len(new)


def injury_rows(date_et: str, directory: Optional[Path] = None, scratch_dir: Optional[Path] = None) -> list:
    """Muse ``nhl:injuries`` rows of one day (latest version of the file); [] while the family is off or nothing is there.
    With ``PM_NHL_SCRATCHES=on`` the day's collected scratch rows are added."""
    extra = []
    if scratches_enabled():
        path = Path(scratch_dir or SCRATCH_DIR) / f"scratches-{date_et}.jsonl"
        extra = _json_rows(path) if path.is_file() else []
    if directory is None:
        from prediction_market_bot.archive_intake.snapshots import vendored_dir
        directory = vendored_dir("nhl", kind=INJURY_KIND)
    files = sorted(Path(directory).glob(f"{INJURY_KIND}-{date_et}*.jsonl"), key=lambda p: (len(p.name), p.name)) if directory else []
    return (_json_rows(files[-1]) if files else []) + extra


def _utc(s) -> Optional[datetime]:
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else None


def who_plays(home: str, away: str, *, as_of: datetime, rows: list, teams: dict, last_team: dict, names: dict, values: dict,
              lam: tuple = None, b: float = None, cap_skater: float = None) -> dict:
    """The live shift for one game. ``rows`` = injury rows of the day; only rows snapshotted by ``as_of`` count. Returns
    {"home": goals, "away": goals, "out": {team: [[name, value]]}, "counts": {...}, "why": str}. Never raises for a missing input."""
    b = B if b is None else b
    as_of = as_of if as_of.tzinfo else as_of.replace(tzinfo=timezone.utc)
    counts = dict(rows=0, after_as_of=0, not_out=0, unknown_status=0, unmatched_team=0, unmatched_player=0, goalie=0, not_recent=0)
    listed = {home: {}, away: {}}
    seen = set()
    for r in rows:
        at = _utc(r.get("snapshot_at_utc"))
        if at is None or at > as_of:
            counts["after_as_of"] += 1
            continue
        code = team_code(r.get("team"))
        if code is None:
            counts["unmatched_team"] += 1
            continue
        if code not in listed:
            continue
        counts["rows"] += 1
        seen.add(code)
        status = norm_name(r.get("status"))
        if NOT_OUT_RE.search(status):
            counts["not_out"] += 1
            continue
        if not OUT_RE.search(status):
            counts["unknown_status"] += 1
            continue
        nm = norm_name(r.get("player"))
        st = teams.get(code)
        known = st.known(last_team, code) if st else {}
        hit = [p for p in known if names.get(p, ("",))[0] == nm]
        if len(hit) == 1:
            listed[code][hit[0]] = known[hit[0]]
            continue
        anyone = [p for p, (n, _) in names.items() if n == nm]
        if not anyone:
            counts["unmatched_player"] += 1
        elif any(names[p][1] == "G" for p in anyone):
            counts["goalie"] += 1
        else:
            counts["not_recent"] += 1          # not dressed for this team lately: the ratings already hold the absence
    x, out, unknown = {}, {}, []
    for code in (home, away):
        st = teams.get(code)
        base = st.base() if st else None
        if code not in seen or base is None:
            x[code] = (0.0, 0.0)
            unknown.append(code)
            continue
        o, d, who = missing_value(listed[code], values, cap_skater)
        x[code] = (o - base[0], d - base[1])
        out[code] = [[names.get(p, (str(p),))[0], v] for p, v in who]
    lam = lam or (3.0, 3.0)
    why = ("unknown: " + ",".join(unknown)) if unknown else "ok"
    return {"home": side_shift(lam[0], b, x[home][0], x[away][1]), "away": side_shift(lam[1], b, x[away][0], x[home][1]),
            "out": out, "counts": counts, "why": why, "b": b, "x": x}


def for_game(store_root, season: int, home: str, away: str, date_et: str, as_of: datetime, lam: tuple = None) -> Optional[dict]:
    """The box hook: None while the switch is off (nothing is read); otherwise ``who_plays`` from the store and the day's Muse file."""
    if not enabled():
        return None
    try:
        values = load_values(season)
        teams, last = state_from_store(store_root, season, as_of, values)
        return who_plays(home, away, as_of=as_of, rows=injury_rows(date_et), teams=teams, last_team=last,
                         names=roster_names(store_root, season), values=values, lam=lam)
    except (OSError, KeyError, ValueError) as e:
        return {"home": 0.0, "away": 0.0, "out": {}, "counts": {}, "why": f"input missing: {type(e).__name__}: {e}"[:200], "b": B}


if __name__ == "__main__":          # by hand: python -m ...who_plays_nhl 2026-12-26   (writes the first-seen file; prices nothing)
    import sys

    day, at = sys.argv[1], datetime.now(timezone.utc)
    print(f"{at:%Y-%m-%dT%H:%M:%SZ} {day}: {collect_scratches(day, at)} new scratch rows")
