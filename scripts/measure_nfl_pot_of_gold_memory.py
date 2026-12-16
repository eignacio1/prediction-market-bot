#!/usr/bin/env python3
"""W159.4: memory and row-count cost of the two NFL pot-of-gold runners, on a FIXTURE, never on the box and never against Kalshi.

Runners measured (each in its own child process, so ru_maxrss is that runner's own peak):
  same_game   scripts/nfl_combo_shadow.py              (EXP-NFLCOMBO-001/-003, flag PM_NFL_COMBO_SHADOW)
  multigame   scripts/nfl_multigame_combo_shadow.py    (PR #786, EXP-NFLMULTI-001, flag on its cron line)
  nba_multigame_projection   scripts/nba_combo_shadow.py multigame_project (EXP-NBAMULTI-001, key PM_MULTIGAME_COMBO): ONLY the compact copies the
              flag makes the live hourly run retain while paging. The NBA game draws need the box's NBA store, so the draws and row-build cost
              are NOT measured here.

The Kalshi network call is replaced by a generator of synthetic pages (250 markets a page, the writers' PAGE_SIZE), so the paging code, the
`keep` filter, pricing and the ledger append are the real ones. Nothing is written outside --out. The fixture is a labelled ASSUMPTION about the
list's shape (composition from the 12-09 count in PREREG_DRAFT_MULTIGAME_POOLED.md section 1; filler fields stand in for the title / rules text a
real market dict carries). It measures the code's memory on that shape, not the box's.

  python3 scripts/measure_nfl_pot_of_gold_memory.py --repo <worktree> --stage <empty dir> --out <empty dir> [--multigame-from <path to nfl_multigame_combo_shadow.py>]
        [--combos 100000 400000] [--seed 7]
Child mode (internal): --child same_game|multigame --combos N --root <staged repo>
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import resource
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

TEAMS = "ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LV LAC LAR MIA MIN NE NO NYG NYJ PHI PIT SF SEA TB TEN WAS".split()
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
DAY = "2026-12-20"
NOW = "2026-12-20T17:20:00+00:00"           # 40 min before the 18:00Z (1 pm ET) kickoffs: inside multigame's T3 window (15-60 min)
KICKS = ["13:00"] * 9 + ["16:05"] * 3 + ["20:20"]      # ET; 9 early, 3 late, one night game (13 games; the 14th team pair is skipped)
PAGE = 250
PLAYERS = ("KXNFLPASSYDS", "KXNFLRECYDS", "KXNFLRUSHYDS", "KXNFLANYTD")


def slate() -> list[tuple[str, str, str, str]]:
    """[(suffix, away, home, gametime ET)] for the fixture game day."""
    out = []
    for i, ko in enumerate(KICKS):
        a, h = TEAMS[2 * i], TEAMS[2 * i + 1]
        out.append((f"26DEC20{a}{h}", a, h, ko))
    return out


def schedule_csv(path: Path) -> None:
    lines = ["season,game_type,gameday,gametime,home_team,away_team,home_score,away_score"]
    for _, a, h, ko in slate():
        lines.append(f"2026,REG,{DAY},{ko},{h},{a},,")
    path.write_text("\n".join(lines) + "\n")


def ladders(path: Path) -> None:
    def m(series, tk, strike, mid):
        return {"ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "floor_strike": strike, "yes_bid_dollars": str(round(mid - 0.01, 2)),
                "yes_ask_dollars": str(round(mid + 0.01, 2)), "series_ticker": series}
    sp, tt = [], []
    for suf, a, h, _ in slate():
        sp += [m("KXNFLSPREAD", f"KXNFLSPREAD-{suf}-{h}3", 2.5, 0.55), m("KXNFLSPREAD", f"KXNFLSPREAD-{suf}-{h}4", 3.5, 0.45)]
        tt += [m("KXNFLTOTAL", f"KXNFLTOTAL-{suf}-41", 40.5, 0.55), m("KXNFLTOTAL", f"KXNFLTOTAL-{suf}-42", 41.5, 0.45)]
    path.write_text(json.dumps({"KXNFLSPREAD": sp, "KXNFLTOTAL": tt}))


def _leg(ev: str, mk: str, side: str) -> dict:
    return {"event_ticker": ev, "market_ticker": mk, "side": side}


def _game_leg(rng: random.Random, g) -> dict:
    suf, a, h, _ = g
    k = rng.random()
    side = "yes" if rng.random() < 0.6 else "no"
    if k < 0.3:
        return _leg(f"KXNFLGAME-{suf}", f"KXNFLGAME-{suf}-{rng.choice((a, h))}", side)
    if k < 0.6:
        return _leg(f"KXNFLSPREAD-{suf}", f"KXNFLSPREAD-{suf}-{rng.choice((a, h))}{rng.randint(1, 10)}", side)
    if k < 0.9:
        return _leg(f"KXNFLTOTAL-{suf}", f"KXNFLTOTAL-{suf}-{rng.randint(38, 52)}", side)
    return _leg(f"KXNFLTEAMTOTAL-{suf}", f"KXNFLTEAMTOTAL-{suf}-{rng.choice((a, h))}{rng.randint(17, 30)}", side)


def _player_leg(rng: random.Random, g) -> dict:
    suf, a, h, _ = g
    s = rng.choice(PLAYERS)
    return _leg(f"{s}-{suf}", f"{s}-{suf}-{rng.choice((a, h))}P{rng.randint(1, 9)}-{rng.choice((40, 60, 80, 100, 250))}", "yes")


def make_combo(rng: random.Random, i: int, games: list) -> dict:
    """One synthetic combo market. Class mix (12-09 count): NFL multigame ~4.4%, NFL same-game ~4%, everything else (NBA / NHL / cross sport)."""
    r = rng.random()
    n_legs = min(2 + int(rng.expovariate(1 / 7)), 50)
    all_game_market = rng.random() < 0.154                  # share of NFL multigame combos with every leg a game market (12-09 count)
    quoted = rng.random() < 0.002
    if r < 0.044:
        ng = min(2 + int(rng.expovariate(1 / 3)), len(games))
        gs = rng.sample(games, ng)
        legs = [(_game_leg(rng, gs[j % ng]) if (all_game_market or rng.random() < 0.5) else _player_leg(rng, gs[j % ng])) for j in range(max(n_legs, ng))]
    elif r < 0.084:
        g = rng.choice(games)
        legs = [(_game_leg(rng, g) if (all_game_market or rng.random() < 0.5) else _player_leg(rng, g)) for _ in range(n_legs)]
        quoted = rng.random() < 0.001
    else:
        quoted = rng.random() < 0.01
        sport = rng.choice(("KXNBAPTS", "KXNHLGOAL", "KXNBAREB", "KXNFLANYTD", "KXMLBHIT"))
        legs = [_leg(f"{sport}-26DEC20AAABBB", f"{sport}-26DEC20AAABBB-P{rng.randint(1, 99)}-{rng.randint(1, 30)}", "yes") for _ in range(n_legs)]
        if sport == "KXNFLANYTD":                          # a cross-sport combo with one NFL leg is not a member of either runner
            legs[0] = _leg("KXNBAPTS-26DEC20AAABBB", "KXNBAPTS-26DEC20AAABBB-P1-20", "yes")
    m = {"ticker": f"KXMVECROSSCATEGORY-R{i:08d}", "mve_collection_ticker": "KXMVECROSSCATEGORY-R", "mve_selected_legs": legs,
         "status": "open", "yes_bid_dollars": "0", "yes_ask_dollars": "0", "yes_bid_size_fp": "0", "yes_ask_size_fp": "0",
         "last_price_dollars": "0", "volume_fp": "0",
         "title": "yes " + ", yes ".join(l["market_ticker"] for l in legs[:6]), "rules_primary": "x" * 400, "rules_secondary": "y" * 300,
         "open_time": "2026-12-14T00:00:00Z", "close_time": "2026-12-21T00:00:00Z", "expected_expiration_time": "2026-12-21T06:00:00Z"}
    if quoted:
        m.update(yes_ask_dollars=f"{rng.choice((0.04, 0.08, 0.12, 0.2)):.2f}", yes_ask_size_fp="10", yes_bid_dollars="0.02", yes_bid_size_fp="5")
    return m


def child(runner: str, n: int, root: Path, seed: int) -> None:
    import urllib.request
    games = slate()
    rng = random.Random(seed)
    state = {"i": 0, "pages": 0}

    class _Resp(io.BytesIO):
        pass

    def fake_urlopen(req, timeout=0):                       # the only network call either runner makes is the open-combo list
        i0 = state["i"]
        cnt = min(PAGE, n - i0)
        state["i"] += cnt
        state["pages"] += 1
        cur = f"c{state['pages']}" if state["i"] < n else ""
        body = json.dumps({"markets": [make_combo(rng, i0 + j, games) for j in range(cnt)], "cursor": cur}).encode()
        return _Resp(body)

    urllib.request.urlopen = fake_urlopen
    sys.path.insert(0, str(root / "scripts"))
    sys.path.insert(0, str(root / "src"))
    mod = __import__("nfl_combo_shadow" if runner == "same_game" else "nfl_multigame_combo_shadow")
    mod.enabled = lambda: True      # the harness forces the writer's own enabled() check; it neither sets nor reads an env switch
    out = root / "out_run"
    t0 = time.time()
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        rc = mod.main(["--schedule", str(root / "fixture_schedule.csv"), "--ladders", str(root / "fixture_ladders.json"), "--now", NOW,
                       "--out", str(out), "--no-players"])
    finally:
        sys.stdout = old
    ledger = out / ("NFL_SAME_GAME_COMBO.jsonl" if runner == "same_game" else "NFL_MULTIGAME_COMBO.jsonl")
    nrows = sum(1 for _ in open(ledger)) if ledger.exists() else 0     # ledger-read-ok: this run's own tmp fixture output
    last = [json.loads(l) for l in buf.getvalue().splitlines() if l.startswith("{")][-1]
    print(json.dumps({"runner": runner, "combos_streamed": n, "pages": state["pages"], "rc": rc, "seconds": round(time.time() - t0, 1),
                      "rows_written": nrows, "ledger_bytes": ledger.stat().st_size if ledger.exists() else 0, "run_line": last}))


NBA_DAY = "26DEC20"
NBA_GAMES = [f"{NBA_DAY}{a}{h}" for a, h in (("BOS", "LAL"), ("NYK", "MIA"), ("DEN", "PHX"), ("GSW", "SAC"), ("DAL", "HOU"), ("MIL", "CHI"))]


def make_nba_combo(rng: random.Random, i: int) -> dict:
    """12-04 count shape: NBA-only 2+ games ~29%, NBA single game ~16%, other ~55%; 2 games 93%; legs median ~10; 6.3% show an ask."""
    r = rng.random()
    n_legs = min(2 + int(rng.expovariate(1 / 8)), 41)
    quoted = rng.random() < 0.063
    if r < 0.294:
        ng = 2 if rng.random() < 0.93 else rng.randint(3, 5)
        gs = rng.sample(NBA_GAMES, ng)
    elif r < 0.45:
        gs = [rng.choice(NBA_GAMES)]
    else:
        gs = None
    if gs:
        legs = [{"event_ticker": f"KXNBAPTS-{gs[j % len(gs)]}", "market_ticker": f"KXNBAPTS-{gs[j % len(gs)]}-P{rng.randint(1, 99)}-{rng.randint(5, 40)}", "side": "yes"}
                for j in range(max(n_legs, len(gs)))]
    else:
        legs = [{"event_ticker": "KXNFLPASSYDS-26DEC20ATLMIN", "market_ticker": f"KXNFLPASSYDS-26DEC20ATLMIN-P{rng.randint(1, 99)}-250", "side": "yes"} for _ in range(n_legs)]
    m = {"ticker": f"KXMVECROSSCATEGORY-N{i:08d}", "mve_collection_ticker": "KXMVECROSSCATEGORY-R", "mve_selected_legs": legs, "status": "open",
         "yes_bid_dollars": "0", "yes_ask_dollars": "0", "yes_bid_size_fp": "0", "yes_ask_size_fp": "0", "last_price_dollars": "0", "volume_fp": "0",
         "title": "yes " + ", yes ".join(l["market_ticker"] for l in legs[:6]), "rules_primary": "x" * 400, "rules_secondary": "y" * 300}
    if quoted:
        m.update(yes_ask_dollars="0.1", yes_ask_size_fp="10")
    return m


def child_nba(n: int, root: Path, seed: int) -> None:
    """Page n synthetic combos through the NBA writer's own multigame_project (one page resident at a time, as the writer pages) and report what stays held."""
    import tracemalloc
    sys.path.insert(0, str(root / "scripts"))
    sys.path.insert(0, str(root / "src"))
    import nba_combo_shadow as N
    now = datetime.fromisoformat(NOW)
    rng = random.Random(seed)
    tracemalloc.start()
    t0 = time.time()
    kept, seen_multi = [], 0
    for i0 in range(0, n, PAGE):
        page = [make_nba_combo(rng, i0 + j) for j in range(min(PAGE, n - i0))]
        for m in page:
            seen_multi += N.multigame_games(m) is not None
            p = N.multigame_project(m, now)
            if p:
                kept.append(p)
        del page
    cur, peak = tracemalloc.get_traced_memory()
    held_bytes = sum(len(json.dumps(k)) for k in kept)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({"runner": "nba_multigame_projection", "combos_streamed": n, "pages": -(-n // PAGE), "rc": 0, "seconds": round(time.time() - t0, 1),
                      "rows_written": 0, "ledger_bytes": 0,
                      "run_line": {"nba_multigame_members_seen": seen_multi, "kept_compact": len(kept), "kept_json_bytes": held_bytes,
                                   "py_held_mb_after_paging": round(cur / 1e6, 1), "py_peak_mb": round(peak / 1e6, 1),
                                   "rss_peak_mb": round(rss / (1024 * 1024) if sys.platform == "darwin" else rss / 1024, 1)}}))


def stage(repo: Path, multigame_from: Path | None, dest: Path) -> Path:
    """A throwaway copy of scripts/ (+ the PR's multigame script) with src / models linked read-only, so ROOT-relative paths resolve and no repo file moves."""
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copytree(repo / "scripts", dest / "scripts", dirs_exist_ok=True)
    for d in ("src", "models"):
        if not (dest / d).exists():
            (dest / d).symlink_to(repo / d)
    if multigame_from is not None:
        shutil.copy(multigame_from, dest / "scripts" / "nfl_multigame_combo_shadow.py")
    schedule_csv(dest / "fixture_schedule.csv")
    ladders(dest / "fixture_ladders.json")
    return dest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--stage")
    ap.add_argument("--out")
    ap.add_argument("--multigame-from")
    ap.add_argument("--combos", nargs="+", type=int, default=[100000, 400000])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--child")
    ap.add_argument("--root")
    ap.add_argument("--n", type=int)
    a = ap.parse_args()
    if a.child:
        (child_nba(a.n, Path(a.root), a.seed) if a.child == "nba_multigame_projection" else child(a.child, a.n, Path(a.root), a.seed))
        return 0
    repo, dest = Path(a.repo).resolve(), Path(a.stage).resolve()
    mg = Path(a.multigame_from).resolve() if a.multigame_from else None
    if mg is None and not (repo / "scripts" / "nfl_multigame_combo_shadow.py").exists():
        raise SystemExit("nfl_multigame_combo_shadow.py is not in the repo yet (PR #786); pass --multigame-from <file>")
    root = stage(repo, mg, dest)
    results = []
    for n in a.combos:
        for runner in ("same_game", "multigame", "nba_multigame_projection"):
            shutil.rmtree(root / "out_run", ignore_errors=True)
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--child", runner, "--n", str(n), "--root", str(root), "--seed", str(a.seed)],
                               capture_output=True, text=True, env={**os.environ, "PYTHONHASHSEED": "0"})
            if p.returncode != 0:
                raise SystemExit(f"{runner} n={n} failed:\n{p.stderr[-2000:]}")
            results.append(json.loads(p.stdout.strip().splitlines()[-1]))
    base = subprocess.run([sys.executable, "-c", "import resource,sys;sys.path.insert(0,sys.argv[1]);import pandas,numpy;from prediction_market_bot.nfl_engine import combo_price;"
                           "r=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;print(r/(1024*1024) if sys.platform=='darwin' else r/1024)", str(root / "src")],
                          capture_output=True, text=True).stdout.strip()
    doc = {"fixture": {"now": NOW, "games": len(slate()), "page": PAGE, "seed": a.seed, "platform": sys.platform, "python": sys.version.split()[0],
                       "import_only_rss_mb": round(float(base), 1) if base else None, "player_layer": "NOT loaded (--no-players): its footprint is not measured here"},
           "results": results}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "memory_fixture.json").write_text(json.dumps(doc, indent=1))
    for r in results:
        rl = r["run_line"]
        print(f"{r['runner']:9s} n={r['combos_streamed']:>7} rss_peak_mb={rl.get('rss_peak_mb')} py_peak_mb={rl.get('py_peak_mb')} rows={r['rows_written']} bytes={r['ledger_bytes']} s={r['seconds']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
