#!/usr/bin/env python3
"""W184.2 step 6: one game a sport, every price and choice that changed, and which switch changed it.

Takes a dry run of the two-price runner (old.jsonl, new.jsonl) and re-prices the old run's own market list with the bundle's switches
added one at a time, in the file's order (cumulative: some switches need an earlier one). Step "none" must reproduce the old prices and
the last step the new ones; both counts are printed in each game file. No result of any game is read.

Usage: PYTHONPATH=src python3 attribute.py <dry dir holding nba/ nfl/ nhl/ and quotes/> [sport ...]
"""
import contextlib
import io
import json
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import board_draws_produce as P  # noqa: E402
import run_board_challenger as C  # noqa: E402
import run_board_engines as R  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402


def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if HERE != p and HERE not in p.parents:
        raise PermissionError(f"refusing to write outside {HERE}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p

BASE = {"PM_BOARD_LOW_MEM": "on", "PM_ONE_MACHINE": "on", "PM_ONE_MACHINE_PLAYERS": "on"}


def rows(path) -> dict:
    return {r["ticker"]: r for r in map(json.loads, open(path)) if r.get("ticker")}


def choice(r) -> str:
    """What the row would do on the engine's own price: tree and side."""
    e = ((r or {}).get("dual") or {}).get("engine") or {}
    return f"{e.get('tree')}{' ' + e['side'] if e.get('side') else ''}" if e else "-"


def key(r) -> tuple:
    return (r.get("engine_p"), choice(r))


def price(sport: str, env: dict, as_of: str, ts: str, markets: str, quotes: str) -> dict:
    def run(script, *argv):   # in this process: both runners read their switches from os.environ when called
        saved = dict(os.environ)
        os.environ.clear()
        os.environ.update(env)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = script.main(list(argv))
        finally:
            os.environ.clear()
            os.environ.update(saved)
        if code:
            raise RuntimeError(f"{script.__name__} returned {code}: {out.getvalue()[-2000:]}")

    with tempfile.TemporaryDirectory(prefix="attr_") as d:
        run(P, "--sport", sport, "--next-slate", "--part-slate", "--root", f"{d}/draws", "--archive-dir", quotes, "--as-of", as_of)
        run(C, "--board", "--sport", sport, "--draws-root", f"{d}/draws", "--quote-root", quotes,
            "--markets", str(markets), "--out", f"{d}/out.jsonl", "--now", ts)
        return rows(f"{d}/out.jsonl")


def main() -> int:
    dry = Path(sys.argv[1]).resolve()
    os.chdir(ROOT)
    lines = R.switch_lines()
    for sport in sys.argv[2:] or ["nba", "nfl", "nhl"]:
        old, new = rows(dry / sport / "old.jsonl"), rows(dry / sport / "new.jsonl")
        ts = next(iter(old.values()))["ts"]
        saved = sorted((dry / sport / "draws" / sport).glob("*.npz"))[-1]
        as_of = store.load(str(dry / sport / "draws"), f"{sport}:{saved.stem}").as_of   # the draws' seed is (game, as_of)
        mine = [k for k in lines if k.startswith(f"PM_{sport.upper()}_")]
        base = R.step_env(dict(os.environ, **BASE))
        steps = []
        with tempfile.TemporaryDirectory(dir=HERE, prefix=".attr_") as t:
            mk = safe_out(f"{t}/markets.json")
            json.dump([{"ticker": k, "event_ticker": r.get("event"), "yes_bid": r.get("yes_bid"), "yes_ask": r.get("yes_ask")}
                       for k, r in old.items()], open(mk, "w"))
            env = dict(base)
            steps.append(("none", price(sport, env, as_of, ts, mk, str(dry / "quotes"))))
            for k in mine:
                env[k] = lines[k]
                steps.append((k, price(sport, env, as_of, ts, mk, str(dry / "quotes"))))
        same_old = sum(key(steps[0][1].get(k)) == key(r) for k, r in old.items() if k in steps[0][1])
        same_new = sum(key(steps[-1][1].get(k)) == key(r) for k, r in new.items() if k in steps[-1][1])
        game = Counter(r["game_key"] for r in old.values()).most_common(1)[0][0]
        here = sorted(k for k, r in old.items() if r["game_key"] == game)
        table, moved = [], Counter()
        for k in here:
            a, b = old[k], new[k]
            by = [name for (_, before), (name, after) in zip(steps, steps[1:]) if key(before.get(k)) != key(after.get(k))]
            moved.update(by)
            if key(a) != key(b):
                table.append((k, a.get("mid"), a.get("engine_p"), b.get("engine_p"), choice(a), choice(b), ", ".join(by) or "?"))
        fmt = lambda v: "-" if v is None else f"{v:.3f}"  # noqa: E731
        flips = sum(x[4] != x[5] for x in table)
        out = [f"# {sport.upper()} {game}: old price beside new (decision time {ts})", "",
               f"{len(here)} markets in the game; {len(table)} changed price or choice ({flips} changed choice); {len(here) - len(table)} unchanged.",
               f"Rebuild check, all games: no switches reproduces the old rows {same_old}/{len(old)}; all switches reproduces the new rows {same_new}/{len(new)}.",
               "", "Markets each switch moved when added (this game): " + (", ".join(f"`{n}` {c}" for n, c in moved.items()) or "none"),
               "Switches that moved none of them: " + (", ".join(f"`{n}`" for n in mine if not moved[n]) or "none"), "",
               "| market | mid | old p | new p | old choice | new choice | moved by |", "|---|---|---|---|---|---|---|"]
        out += [f"| {k} | {fmt(m)} | {fmt(p)} | {fmt(q)} | {c} | {d} | {by} |" for k, m, p, q, c, d, by in table]
        safe_out(HERE / f"GAME_{sport.upper()}.md").write_text("\n".join(out) + "\n")
        print("\n".join(out[:8]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
