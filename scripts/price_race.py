"""W188.1: the old price against the new one, game by game, on the same quote. Rule: ``12_EXPLORATORY/price_race_188/SPEC.md``.

Reads the two board ledgers, football's own-centre file, both sets of saved games and the final scores. Writes one line a game a night
(``GAMES.jsonl``), one line a sport (``SPORTS.jsonl``), the looks taken (``LOOKS.json``) and one plain page (``latest.md``). Sends nothing.

Seals: no spread or puck-line contract is read, at any date. No quote, fill or settlement of an NBA player prop from 2026-11-01 is read:
its result is the box score against the ticker's strike.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import board_ledger_settle as S  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

SPORTS = ("nba", "nfl", "nhl")
LOOK_N = {"nba": 75, "nhl": 75, "nfl": 48}     # SPEC: first look at N paired games, second at 2N
MIN_DAYS = 10                                  # and, at the first look, at least this many game days
RECENT_DAYS = 5
NBA_PROP_SEAL = "2026-11-01"
ET = timedelta(hours=-5)
NFL_CODES = {"JAX": "JAC"}                     # nflverse -> Kalshi
NFL_GAMES_URL = "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"
OUT = ROOT / "exp_output" / "PRICE_RACE"
KINDS = {"ml": "winner", "total": "total", "team_total": "team total", "player": "player stat"}


def day_of(game_key: str) -> str:
    """``nba:26DEC28CLEBOS`` -> ``2026-12-28`` ("" when the key carries no date)."""
    try:
        return datetime.strptime(game_key.split(":", 1)[1][:7], "%y%b%d").strftime("%Y-%m-%d")
    except (ValueError, IndexError):
        return ""


def sealed_prop(row: dict) -> bool:
    """An NBA player prop from 2026-11-01 on: nothing Kalshi says about it is read."""
    return (row.get("sport") == "nba" and (row.get("leg") or {}).get("kind") == "player"
            and (day_of(row.get("game_key") or "") or "9999") >= NBA_PROP_SEAL)


def is_spread(ticker: str) -> bool:
    return bool(S._SPREAD.match(str(ticker)))


def _ledger(path: Path, days: Optional[set]):
    """Board and shadow rows of one ledger, combos flagged, spreads flagged; ``days`` limits to games of those dates."""
    for r in S.rows_of(path):
        if days is None or day_of(r.get("game_key") or "") in days or r.get("row_source") == S.C.COMBO_SOURCE:
            yield r


def _before_tip(r: dict) -> bool:
    tip, ts = S.tip_of(r), S.parse_utc(r.get("ts"))
    return tip is None or ts is None or ts < tip


def _slim(r: dict) -> dict:
    """What the race keeps of one row. The quote of a sealed prop is never copied."""
    leg = r.get("leg") or {}
    hide = sealed_prop(r)
    return {"ts": r.get("ts"), "src": r.get("row_source") or "shadow", "ticker": r.get("ticker"), "sport": r.get("sport"),
            "game_key": r.get("game_key") or "", "kind": leg.get("kind"), "p": r.get("engine_p"),
            "bid": None if hide else r.get("yes_bid"), "ask": None if hide else r.get("yes_ask"),
            "as_of": (r.get("draws") or {}).get("as_of"), "sealed_prop": hide}


def read_side(path: Path, days: Optional[set], counts: dict) -> dict:
    """{ticker: {(ts, src): slim row}} of the rows written before the tip."""
    out: dict = {}
    for r in _ledger(path, days):
        if r.get("row_source") == S.C.COMBO_SOURCE:
            counts["combos_left_out"] += 1
            continue
        if r.get("sport") not in SPORTS or not _before_tip(r):
            continue
        if is_spread(r.get("ticker", "")):
            counts["spread_contracts_left_out"].add(r["ticker"])
            continue
        x = _slim(r)
        out.setdefault(x["ticker"], {})[(x["ts"], x["src"])] = x
    return out


def read_own(path: Path, tickers: set) -> dict:
    """{(ticker, ts): (own_p, our_margin)} from football's own-centre file, for ``tickers``."""
    out: dict = {}
    if not Path(path).exists():
        return out
    for line in io_jsonl.iter_ledger_lines(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("ticker") in tickers and r.get("own_p") is not None:
            out[(r["ticker"], r.get("ts"))] = (r["own_p"], r.get("our_margin"))
    return out


def outcomes_of(settled: Path, days: Optional[set]) -> dict:
    """{ticker: 0..1} from the first ledger's settled copy. Spreads and sealed props are skipped before their result is touched."""
    out: dict = {}
    for r in _ledger(settled, days):
        if r.get("row_source") == S.C.COMBO_SOURCE or is_spread(r.get("ticker", "")) or sealed_prop(r):
            continue
        if r.get("outcome") is not None:
            out[r["ticker"]] = float(r["outcome"])
    return out


# ---------------------------------------------------------------- box scores (the only result a sealed NBA prop gets)
def box_players(path: Path, keys: set) -> dict:
    """{game_key: {player code: [stat dict, ...]}} for the NBA games in ``keys``, from the props box store."""
    import engine_vs_kalshi_nightly as EVK
    from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
    from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname
    out: dict = {}
    if not keys or not Path(path).exists():
        return out
    for g in json.loads(Path(path).read_text()).values():  # ledger-read-ok: the props box store (~2 MB), as results_back reads it
        try:
            side = {h.split(":")[1]: kalshi_code(h.split(":")[0]) for h in g["hdr"]}
            key = f"nba:{EVK.suffix(str(g['date'])[:10], side['away'], side['home'])}"
        except (KeyError, IndexError, ValueError):
            continue
        if key not in keys:
            continue
        for team in g["box"].get("players") or []:
            for block in team.get("statistics") or []:
                names = block.get("keys") or []
                for a in block.get("athletes") or []:
                    if a.get("didNotPlay") or not a.get("stats"):
                        continue
                    s = dict(zip(names, a["stats"]))
                    try:
                        line = {"points": int(s["points"]), "rebounds": int(s["rebounds"]), "assists": int(s["assists"])}
                        line["threes"] = int(str(s["threePointFieldGoalsMade-threePointFieldGoalsAttempted"]).split("-")[0])
                        for k in ("steals", "blocks"):
                            if k in s:
                                line[k] = int(s[k])
                        if "freeThrowsMade-freeThrowsAttempted" in s:
                            line["free_throws"] = int(str(s["freeThrowsMade-freeThrowsAttempted"]).split("-")[0])
                    except (KeyError, ValueError):
                        continue
                    name = a["athlete"]["displayName"]
                    out.setdefault(key, {}).setdefault(_initial(name) + _norm_surname(name), []).append(line)
    return out


def prop_result(ticker: str, box: dict) -> Optional[float]:
    """1.0 / 0.0 from the box score, else None (did not play, two players share the code, a stat the box lacks)."""
    leg = L.parse_ticker(ticker)
    found = (box.get(leg.game_key) or {}).get(leg.player or "") or []
    if len(found) != 1:
        return None
    parts = L.DERIVED_STATS.get(leg.stat, (leg.stat,))
    if any(p not in found[0] for p in parts):
        return None
    return 1.0 if sum(found[0][p] for p in parts) >= leg.line else 0.0


# ---------------------------------------------------------------- final scores
def nfl_finals(path: Path) -> dict:
    """{game_key: (home margin, total)} from nflverse ``games.csv``."""
    import engine_vs_kalshi_nightly as EVK
    out: dict = {}
    if not Path(path).exists():
        return out
    for line in csv.DictReader(io.StringIO(Path(path).read_text(encoding="utf-8"))):  # ledger-read-ok: the nflverse schedule, one file of ~2 MB
        try:
            h, a = int(line["home_score"]), int(line["away_score"])
            away, home = (NFL_CODES.get(line[k], line[k]) for k in ("away_team", "home_team"))
            out[f"nfl:{EVK.suffix(line['gameday'], away, home)}"] = (h - a, h + a)
        except (KeyError, ValueError):
            continue
    return out


def fetch_nfl_games(path: Path) -> str:
    """Refresh the schedule file from nflverse (free, public). A failure keeps the old file and is reported."""
    from prediction_market_bot.c1_signal_ingestion import nfl_event_store as es
    try:
        data = es.http_get(NFL_GAMES_URL)[0]
        if not data.startswith(b"game_id"):
            return "failed:not_the_schedule"
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(data)
    except Exception as e:  # noqa: BLE001 - no scores for football tonight, said so on the page
        return f"failed:{type(e).__name__}"
    return "ok"


# ---------------------------------------------------------------- saved games
def game_numbers(root: str, game_key: str, as_of) -> Optional[tuple]:
    """(margin, total) means of one saved game, only when it is the cut the scored rows were priced from."""
    from prediction_market_bot.board_draws import store
    d = store.load(root, game_key)
    if d is None or (as_of and d.as_of != as_of):
        return None
    return float((d.home.astype(float) - d.away).mean()), float((d.home.astype(float) + d.away).mean())


# ---------------------------------------------------------------- pairing
def pick(first: dict, second: dict) -> tuple:
    """(old row, new row, stale) of one market: the latest common (ts, source), a board row before a shadow one. Both None: never shared."""
    common = set(first) & set(second)
    if not common:
        return None, None, False
    k = max(common, key=lambda k: (k[0], k[1] == "board"))
    return first[k], second[k], max(t for t, _ in first) > k[0]


def score_games(first: dict, second: dict, own: dict, outcomes: dict, box: dict, finals: dict, numbers) -> list:
    """One record a game. ``numbers(side, game_key, as_of)`` -> (margin, total) or None."""
    games: dict = {}
    for ticker in sorted(set(first) | set(second)):
        a, b = first.get(ticker) or {}, second.get(ticker) or {}
        old, new, stale = pick(a, b)
        some = next(iter((a or b).values()))
        key = some["game_key"]
        g = games.setdefault(key, {"game": key, "sport": some["sport"], "day": day_of(key), "markets": [], "unpaired": {}, "second_stale": 0,
                                   "first_rows": 0, "second_rows": 0, "_as_of": [None, None], "_own_margin": None})
        g["first_rows"] += bool(a)
        g["second_rows"] += bool(b)

        def drop(why):
            g["unpaired"][why] = g["unpaired"].get(why, 0) + 1

        if old is None:
            drop("no_second_row" if a else "no_first_row")
            continue
        g["second_stale"] += stale
        g["_as_of"] = [old["as_of"], new["as_of"]]
        p_new = new["p"]
        if some["sport"] == "nfl" and (ticker, new["ts"]) in own:
            p_new, margin = own[(ticker, new["ts"])]
            g["_own_margin"] = margin if margin is not None else g["_own_margin"]
        if old["p"] is None or p_new is None:
            drop("first_unpriced" if old["p"] is None else "second_unpriced")
            continue
        y = prop_result(ticker, box) if old["sealed_prop"] else outcomes.get(ticker)
        if y is None:
            drop("no_result")
            continue
        mid = None
        if old["bid"] is not None and old["ask"] is not None:
            mid = (old["bid"] + old["ask"]) / 2.0
        g["markets"].append({"ticker": ticker, "kind": old["kind"], "old": old["p"], "new": p_new, "mid": mid, "y": y, "ts": old["ts"]})
    return [_game_line(games[k], finals.get(k), numbers) for k in sorted(games)]


def _miss(p: float, y: float) -> float:
    return 100.0 * (p - y) ** 2


def _mean(values) -> Optional[float]:
    vs = list(values)
    return round(math.fsum(vs) / len(vs), 6) if vs else None


def _game_line(g: dict, final, numbers) -> dict:
    ms = g.pop("markets")
    as_of, own_margin = g.pop("_as_of"), g.pop("_own_margin")
    with_mid = [m for m in ms if m["mid"] is not None]
    g.update(paired=len(ms), old=_mean(_miss(m["old"], m["y"]) for m in ms), new=_mean(_miss(m["new"], m["y"]) for m in ms),
             diff=_mean(_miss(m["new"], m["y"]) - _miss(m["old"], m["y"]) for m in ms),
             kalshi_markets=len(with_mid), kalshi=_mean(_miss(m["mid"], m["y"]) for m in with_mid),
             old_vs_kalshi_markets=_mean(_miss(m["old"], m["y"]) for m in with_mid),
             new_vs_kalshi_markets=_mean(_miss(m["new"], m["y"]) for m in with_mid))
    g["pieces"] = {}
    for m in ms:
        piece = "tails" if min(m["old"], m["new"]) < 0.10 or max(m["old"], m["new"]) > 0.90 else "players" if m["kind"] == "player" else "game"
        c = g["pieces"].setdefault(f"{KINDS.get(m['kind'], m['kind'])}|{piece}", [0, 0.0])
        c[0] += 1
        c[1] += _miss(m["new"], m["y"]) - _miss(m["old"], m["y"])
    g["pieces"] = {k: [n, round(s / n, 6)] for k, (n, s) in sorted(g["pieces"].items())}
    worst = max(ms, key=lambda m: (_miss(m["new"], m["y"]) - _miss(m["old"], m["y"]), m["ticker"]), default=None)
    g["worst"] = None if worst is None else {k: worst[k] for k in ("ticker", "kind", "old", "new", "mid", "y")}
    g["rows"] = [{k: m[k] for k in ("ticker", "ts", "old", "new", "mid", "y")} for m in ms]
    old_n = numbers(0, g["game"], as_of[0]) if ms and final else None
    new_n = numbers(1, g["game"], as_of[1]) if ms and final else None
    if new_n and own_margin is not None:
        new_n = (float(own_margin), new_n[1])
    g["number_old"] = g["number_new"] = g["number_diff"] = None
    if old_n and new_n:
        g["number_old"] = round(abs(old_n[0] - final[0]) + abs(old_n[1] - final[1]), 6)
        g["number_new"] = round(abs(new_n[0] - final[0]) + abs(new_n[1] - final[1]), 6)
        g["number_diff"] = round(g["number_new"] - g["number_old"], 6)
    return g


# ---------------------------------------------------------------- the rule
def interval(games: list, field: str) -> Optional[list]:
    vals = {g["game"]: [g[field]] for g in sorted(games, key=lambda g: g["game"]) if g[field] is not None}
    if not vals:
        return None
    return [round(v, 4) for v in cluster_bootstrap(vals)]


def verdict_at(games: list) -> dict:
    """The two intervals of one look and what the SPEC calls them."""
    chance, number = interval(games, "diff"), interval(games, "number_diff")
    further = chance[1] > 0 or bool(number and number[1] > 0)
    return {"word": "further" if further else "closer" if chance[2] < 0 else "neither", "games": len(games), "chance": chance, "number": number}


def apply_looks(sport: str, games: list, looks: dict) -> dict:
    """Take a look the first time it is due, on the first N (or 2N) paired games, and keep it. -> the sport's standing."""
    games = sorted((g for g in games if g["paired"]), key=lambda g: (g["day"], g["game"]))
    n, days = len(games), len({g["day"] for g in games})
    have = looks.setdefault(sport, [])
    want = LOOK_N[sport]
    if not have and n >= want:
        cut = next((i for i in range(want, n + 1) if len({g["day"] for g in games[:i]}) >= MIN_DAYS), None)
        if cut is not None:
            day = games[cut - 1]["day"]                     # the whole of that morning's games
            have.append(dict(verdict_at([g for g in games if g["day"] <= day]), through=day))
    if len(have) == 1 and have[0]["word"] == "neither" and n >= 2 * want:
        day = games[2 * want - 1]["day"]
        have.append(dict(verdict_at([g for g in games if g["day"] <= day]), through=day))
    if not have:
        word = "too early"
    elif have[-1]["word"] != "neither":
        word = have[-1]["word"]
    else:
        word = "too early" if len(have) == 1 else "no difference shown"
    return {"sport": sport, "games": n, "game_days": days, "word": word, "look_at": want if not have else 2 * want, "looks": have}


def standing(sport: str, games: list, looks: dict) -> dict:
    mine = [g for g in games if g["sport"] == sport]
    out = apply_looks(sport, mine, looks)
    paired = [g for g in mine if g["paired"]]
    unpaired: dict = {}
    for g in mine:
        for k, v in g["unpaired"].items():
            unpaired[k] = unpaired.get(k, 0) + v
    out.update(old=_mean(g["old"] for g in paired), new=_mean(g["new"] for g in paired), diff=_mean(g["diff"] for g in paired),
               kalshi=_mean(g["kalshi"] for g in paired if g["kalshi"] is not None),
               kalshi_markets=sum(g["kalshi_markets"] for g in paired),
               old_vs_kalshi_markets=_mean(g["old_vs_kalshi_markets"] for g in paired if g["kalshi"] is not None),
               new_vs_kalshi_markets=_mean(g["new_vs_kalshi_markets"] for g in paired if g["kalshi"] is not None),
               number_old=_mean(g["number_old"] for g in paired if g["number_old"] is not None),
               number_new=_mean(g["number_new"] for g in paired if g["number_new"] is not None),
               number_games=sum(g["number_diff"] is not None for g in paired),
               paired_markets=sum(g["paired"] for g in mine), unpaired=dict(sorted(unpaired.items())),
               second_stale=sum(g["second_stale"] for g in mine),
               games_one_side=sorted(g["game"] for g in mine if not (g["first_rows"] and g["second_rows"])))
    spread = [g["diff"] for g in paired]
    out["sd"] = round(math.sqrt(sum((v - out["diff"]) ** 2 for v in spread) / (len(spread) - 1)), 4) if len(spread) > 1 else None
    pieces: dict = {}
    for g in paired:
        for k, (n, d) in g["pieces"].items():
            pieces.setdefault(k, {})[g["game"]] = d
    out["pieces"] = {k: [len(v), _mean(v.values())] for k, v in sorted(pieces.items())}
    return out


# ---------------------------------------------------------------- the page
def _f(v, places: int = 2) -> str:
    return "n/a" if v is None else f"{v:.{places}f}"


def page(night: str, games: list, sports: list, notes: list) -> str:
    out = [f"# Old price against new price: games of {night or 'no night yet'}", "",
           "Miss = (chance - what happened) squared, x100, averaged inside a game and then across games. Lower is closer. "
           "Game number = points or goals our margin and total were off. Kalshi is shown beside and decides nothing. "
           "Kalshi has no number for some markets, so it is compared only on the markets it priced, beside old and new on those same ones.", ""]
    out += [f"- {n}" for n in notes] + ([""] if notes else [])
    for s in sports:
        name = s["sport"].upper()
        if not s["games"]:
            why = "the second price wrote nothing for it" if not s["paired_markets"] else ""
            out += [f"## {name}: no second price to score", "", f"No paired game yet{'; ' + why if why else ''}. Unpaired markets: {s['unpaired'] or 'none'}.", ""]
            continue
        head = {"closer": "the new price is closer", "further": "the new price is further (the old one stays)",
                "too early": f"too early ({s['games']} games of {s['look_at']})", "no difference shown": "no difference shown (the old one stays)"}[s["word"]]
        out += [f"## {name}: {head}", "",
                f"All nights so far: {s['games']} games, {s['paired_markets']} markets. Miss old {_f(s['old'])}, new {_f(s['new'])}. "
                f"On the {s['kalshi_markets']} markets Kalshi priced: old {_f(s['old_vs_kalshi_markets'])}, new {_f(s['new_vs_kalshi_markets'])}, "
                f"Kalshi {_f(s['kalshi'])}. Game number off by: old {_f(s['number_old'])}, new {_f(s['number_new'])} ({s['number_games']} games).", "",
                f"Not scored: {s['unpaired'] or 'nothing'}. Markets where the first price moved again after the second: {s['second_stale']}. "
                f"Games priced on one side only: {', '.join(s['games_one_side']) or 'none'}.", "",
                "| Game | Markets | Old | New | Kalshi markets | Old on those | New on those | Kalshi | Game number old | new |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        tonight = [g for g in games if g["sport"] == s["sport"] and g["day"] == night]
        for g in tonight:
            out.append(f"| {g['game'].split(':')[1]} | {g['paired']} | {_f(g['old'])} | {_f(g['new'])} | {g['kalshi_markets']} | "
                       f"{_f(g['old_vs_kalshi_markets'])} | {_f(g['new_vs_kalshi_markets'])} | {_f(g['kalshi'])} | "
                       f"{_f(g['number_old'], 1)} | {_f(g['number_new'], 1)} |")
        if not tonight:
            out.append("| none this night | | | | | | | | | |")
        worst = sorted((g for g in tonight if g["worst"]), key=lambda g: (-_gap(g["worst"]), g["game"]))[:3]
        if worst:
            out += ["", "Worst misses of the new price this night (one a game):", ""]
            for g in worst:
                w = g["worst"]
                piece = "tails" if min(w["old"], w["new"]) < 0.10 or max(w["old"], w["new"]) > 0.90 else "players" if w["kind"] == "player" else "game"
                out.append(f"- {w['ticker']}: old {w['old']:.2f}, new {w['new']:.2f}, happened {'yes' if w['y'] >= 0.5 else 'no'}. Piece: {piece}.")
        out.append("")
    return "\n".join(out)


def _gap(m: dict) -> float:
    return _miss(m["new"], m["y"]) - _miss(m["old"], m["y"])


# ---------------------------------------------------------------- run
def run(*, ledger: Path, second: Path, own: Path, settled: Path, draws: str, draws_second: str, box: Path, finals: dict, out: Path,
        days: Optional[set] = None) -> dict:
    """Score what is on disk. Games of earlier runs stay as they were written (saved games are pruned after three days)."""
    out = Path(out)
    counts: dict = {"spread_contracts_left_out": set(), "combos_left_out": 0}
    first, new = read_side(ledger, days, counts), read_side(second, days, counts)
    outcomes = outcomes_of(settled, days)
    keys = {x["game_key"] for t in first.values() for x in t.values() if x["sealed_prop"]}
    roots = (draws, draws_second)
    games = score_games(first, new, read_own(own, set(new)), outcomes, box_players(box, keys), finals,
                        lambda side, key, as_of: game_numbers(roots[side], key, as_of))
    kept: dict = {}
    if (out / "GAMES.jsonl").exists():
        for line in io_jsonl.iter_ledger_lines(out / "GAMES.jsonl"):
            g = json.loads(line)
            kept[g["game"]] = g
    by_day: dict = {}
    waiting = []
    for g in games:
        rows = g.pop("rows")
        # a game with no final and nothing scored is still waiting; one that lost its saved game keeps the game number it had
        if g["game"] not in finals and not g["paired"]:
            waiting.append(g["game"])
            continue
        by_day.setdefault(g["day"], []).extend(dict(r, game=g["game"]) for r in rows)
        had = kept.get(g["game"])
        if had and g["number_diff"] is None:
            g.update({k: had[k] for k in ("number_old", "number_new", "number_diff")})
        if had and had["paired"] > g["paired"]:
            continue
        kept[g["game"]] = g
    games = [kept[k] for k in sorted(kept)]
    looks = json.loads((out / "LOOKS.json").read_text()) if (out / "LOOKS.json").exists() else {}  # ledger-read-ok: at most two looks a sport
    sports = [standing(s, games, looks) for s in SPORTS]
    night = max((g["day"] for g in games), default="")
    notes = []
    if not new:
        notes.append("No second price was written: there is nothing to race.")
    elif night and not any(g["paired"] for g in games if g["day"] == night):
        notes.append(f"The night of {night} has no second price on any market with a result.")
    if waiting:
        notes.append(f"Not scored yet, no result: {len(waiting)} games ({', '.join(waiting[:12])}{' ...' if len(waiting) > 12 else ''}).")
    notes.append(f"Left out, sealed: {len(counts['spread_contracts_left_out'])} spread and puck-line contracts. "
                 f"Combos left out: {counts['combos_left_out']} rows.")
    out.mkdir(parents=True, exist_ok=True)
    for day, rows in by_day.items():          # the scored markets of each night, for reading by hand
        if rows:
            (out / f"ROWS_{day}.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    (out / "GAMES.jsonl").write_text("".join(json.dumps(g, sort_keys=True) + "\n" for g in games))
    (out / "SPORTS.jsonl").write_text("".join(json.dumps(dict(s, night=night), sort_keys=True) + "\n" for s in sports))
    (out / "LOOKS.json").write_text(json.dumps(looks, sort_keys=True, indent=1))
    (out / "latest.md").write_text(page(night, games, sports, notes))
    return {"night": night, "games": len(games), "sports": sports, "notes": notes,
            "spread_contracts_left_out": len(counts["spread_contracts_left_out"])}


def summary_lines(res: dict) -> list:
    out = []
    for s in res["sports"]:
        out.append("RACE " + json.dumps({"night": res["night"], **{k: s[k] for k in (
            "sport", "word", "games", "paired_markets", "old", "new", "diff", "kalshi_markets", "old_vs_kalshi_markets", "new_vs_kalshi_markets", "kalshi", "number_old", "number_new", "unpaired", "second_stale")}},
            sort_keys=True))
    return out


def paths_beside(ledger: Path) -> dict:
    """Every input that sits beside the first ledger in ``exp_output``."""
    ledger = Path(ledger)
    exp = ledger.parent.parent
    return {"ledger": ledger, "second": ledger.with_name("BOARD_CHALLENGER_SECOND.jsonl"),
            "own": exp / "BOARD_OWN_CENTRE" / "BOARD_OWN_CENTRE.jsonl", "settled": S.settled_path(ledger),
            "draws": str(exp / "BOARD_DRAWS"), "draws_second": str(exp / "BOARD_DRAWS_SECOND")}


def recent_days(now: datetime) -> set:
    """The game dates a morning can still score: saved games are kept three days."""
    return {(now + ET - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(RECENT_DAYS)}


def morning(*, ledger: Path, box: Path, nhl: Path, nfl: Path, out: Path, days: Optional[set], fetch: bool) -> dict:
    """One scoring run over the files beside ``ledger``; prints one RACE line a sport."""
    import results_back as RB
    fetched = fetch_nfl_games(nfl) if fetch else "not_asked"
    finals = {**RB.nba_finals(Path(box)), **RB.nhl_finals(Path(nhl)), **nfl_finals(nfl)}
    res = run(**paths_beside(ledger), box=Path(box), finals=finals, out=Path(out), days=days)
    print("\n".join(summary_lines(res)))
    print(f"RACE_PAGE {Path(out) / 'latest.md'} nfl_schedule={fetched}")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ledger", default=str(ROOT / S.C.LEDGER))
    ap.add_argument("--box", default=str(ROOT / "data" / "raw" / "nba_props" / "box.json"))
    ap.add_argument("--nhl", default=str(ROOT / "data" / "raw" / "nhl"))
    ap.add_argument("--nfl", default=str(ROOT / "data" / "raw" / "nfl" / "games.csv"))
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--days", default="", help="comma list of game dates, or all; default the last few")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    days = None if a.days == "all" else set(a.days.split(",")) if a.days else recent_days(datetime.now(timezone.utc))
    morning(ledger=Path(a.ledger), box=Path(a.box), nhl=Path(a.nhl), nfl=Path(a.nfl), out=Path(a.out), days=days, fetch=not a.no_fetch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
