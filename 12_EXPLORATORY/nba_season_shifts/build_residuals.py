"""W178.4 step 2: ``data/reference/nba_residuals_2026_27.csv``, built once, off the box.

Every completed regular-season game of 2026-27 is priced with the SERVER's own code (``NbaBoxSource.nba``: frozen coefficients, PM_NBA_WHO_PLAYS
on, no season piece), twice: ``eng_margin`` / ``eng_total`` as of 14:30Z on its game day (the morning board), and ``eng_margin_news`` /
``eng_total_news`` as of an hour before tip. The league's first injury report slot is 11:30 ET, so the morning has no official report:
there who-plays builds only from a lineup snapshot. The box store it reads is rebuilt from the sportsdataverse player box (a GitHub release, the
permitted source; ESPN is not read), the team table from ``nba_current_season``, injury reports from the NBA's own PDFs.

Where who-plays cannot build a game (opening week: no rotation yet) the line is the plain engine and ``who_plays`` is 0.
The final score is the INPUT the pieces condition on (a later game's feature). Nothing is fitted or judged here.

Usage (repo root): PYTHONPATH=src:scripts python3 12_EXPLORATORY/nba_season_shifts/build_residuals.py \
    <player_box_2027.parquet> <NBA_EVENTS/raw> <current-season dir> <work dir> <out csv>

The exploratory fence refuses writes outside 12_EXPLORATORY: give a work dir and an out csv under this folder (delete the work dir after),
then copy the csv to ``data/reference/``."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from prediction_market_bot.board_draws import box_sources as BS, producers as P
from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
from prediction_market_bot.nba_engine import board_draws_nba as B, season_shifts as SS

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

START = "2026-10-20"
MADE_ATT = (("threePointFieldGoalsMade-threePointFieldGoalsAttempted", "three_point_field_goals"),
            ("fieldGoalsMade-fieldGoalsAttempted", "field_goals"), ("freeThrowsMade-freeThrowsAttempted", "free_throws"))
PLAIN = ("minutes", "points", "rebounds", "assists", "turnovers")


def _num(v) -> str:
    return "" if pd.isna(v) else str(int(v))


def to_box(pb: pd.DataFrame) -> dict:
    """sportsdataverse player box -> the ESPN-shaped store the props forecaster reads (``parse_box``)."""
    out = {}
    for gid, g in pb[pb.season_type == 2].groupby("game_id"):
        teams, hdr = [], []
        for abbr, t in g.groupby("team_abbreviation"):
            athletes = [dict(athlete={"displayName": r.athlete_display_name}, didNotPlay=bool(r.did_not_play),
                             stats=[] if pd.isna(r.minutes) else [_num(getattr(r, c)) for c in PLAIN]
                             + [f"{_num(getattr(r, c + '_made'))}-{_num(getattr(r, c + '_attempted'))}" for _k, c in MADE_ATT])
                        for r in t.itertuples()]
            teams.append(dict(team={"abbreviation": abbr}, statistics=[dict(keys=list(PLAIN) + [k for k, _c in MADE_ATT], athletes=athletes)]))
            first = t.iloc[0]
            hdr.append(f"{abbr}:{first.home_away}:{int(first.team_score)}")
        if len(teams) == 2:
            out[str(gid)] = dict(date=str(g.game_date.iloc[0])[:10], box={"players": teams}, hdr=hdr)
    return out


def sides(g: dict) -> tuple:
    """(away, home, margin, total) in Kalshi codes from the header."""
    s = {h.split(":")[1]: (kalshi_code(h.split(":")[0]), int(h.split(":")[2])) for h in g["hdr"]}
    return s["away"][0], s["home"][0], s["home"][1] - s["away"][1], s["home"][1] + s["away"][1]


def main(player_box: str, raw: str, current: str, work: str, out: str) -> None:
    os.environ["PM_NBA_WHO_PLAYS"] = "on"
    os.environ.pop(SS.SWITCH, None)
    wd = safe_out(Path(work).resolve() / "box.json").parent          # the fence: work dir and output stay under 12_EXPLORATORY
    box = to_box(pd.read_parquet(player_box))
    last = max(g["date"] for g in box.values())
    safe_out(wd / "box.json").write_text(json.dumps(box))
    tips = NS.tips_for(datetime.now(timezone.utc), START, last)
    safe_out(wd / "tips.json").write_text(json.dumps(tips))
    safe_out(wd / SS.MORNING_NAME).unlink(missing_ok=True)                  # the source writes its morning lines beside its box store
    src = BS.NbaBoxSource(raw, str(wd), current)
    rows, why = [], {}
    for gid, g in sorted(box.items(), key=lambda kv: (kv[1]["date"], kv[0])):
        away, home, margin, total = sides(g)
        day = datetime.strptime(g["date"], "%Y-%m-%d")
        game = P.Game("nba", day.strftime("%y%b%d").upper() + away + home, away, home)
        morning = datetime(day.year, day.month, day.day, 14, 30, tzinfo=timezone.utc)
        m, t, used = price(src, game, morning, why)
        tip = src.tip_for(game)
        mn, tn, used_news = price(src, game, tip - timedelta(minutes=60), why) if tip else (m, t, used)
        rows.append(dict(game_id=gid, date=g["date"], home=home, away=away, eng_margin=round(float(m), 3), eng_total=round(float(t), 3),
                         margin=margin, total=total, who_plays=int(used), eng_margin_news=round(float(mn), 3),
                         eng_total_news=round(float(tn), 3), who_plays_news=int(used_news)))
    d = pd.DataFrame(rows).sort_values(["date", "game_id"])
    d.to_csv(safe_out(Path(out).resolve()), index=False, lineterminator="\n")
    print(f"games {len(d)} {d.date.min()}..{d.date.max()}, who_plays morning {int(d.who_plays.sum())}, hour before tip "
          f"{int(d.who_plays_news.sum())}, plain after skip {why}")
    gap = (d.eng_margin_news - d.eng_margin).abs()                  # engine against engine: no settled result is summarised
    print(f"morning against hour-before-tip margin: mean |difference| {gap.mean():.2f}, over 1 point on {int((gap > 1).sum())} games")


def price(src, game, as_of, why: dict) -> tuple:
    """(margin, total, who-plays built) from the server's own build; a game it cannot roster is priced from ratings and matchup."""
    src.late.pop(game.game_key, None)
    try:
        inp, model = src.nba(game, as_of)
    except P.ProducerSkip as e:
        key = str(e).split(":")[0]
        why[key] = why.get(key, 0) + 1
        return (*plain_means(src, game, as_of), False)
    built = game.game_key in src.late and src.late[game.game_key].get("p") is not None and "who_out" in inp.stamps
    return (*B.team_means(model, inp.means)[:2], built)


def plain_means(src, game, as_of) -> tuple:
    """Ratings plus matchup only: the row ``nba()`` builds before it needs a roster."""
    from prediction_market_bot.nba_engine import engine_v4 as V4, live as L
    c, cut = src._load(), pd.Timestamp(as_of)
    h, a = c["ids"][game.home], c["ids"][game.away]
    row = {**L.game_means(L.team_rating(c["tg"], h, L.SEASON, cut), L.team_rating(c["tg"], a, L.SEASON, cut)),
           **V4.matchup_x(V4.profile_asof(c["tg"], h, L.SEASON, cut), V4.profile_asof(c["tg"], a, L.SEASON, cut), c["lg"])}
    return B.team_means(B.MeansModel(c["p"], c["centers"], None), B.MeansInput(row, {}, "no_pam_artifact"))[:2]


if __name__ == "__main__":
    main(*sys.argv[1:6])
