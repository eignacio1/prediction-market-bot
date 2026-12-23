"""W174.5 dry run: NHL board draws with the player layer on finished October games. No result is read.

    python3 dryrun.py --store DIR/exp_output/NHL_EVENTS --mode off   (then --mode on), then --report

Each mode runs in its own process so peak memory is that mode's own.
"""
import argparse
import gzip
import hashlib
import json
import os
import resource
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
QUOTES = ROOT / "12_EXPLORATORY/nhl_props_shape/out/collected_nhl_props.jsonl.gz"
GAMES = ["26OCT17EDMUTA", "26OCT24", "26OCT31PITMTL", "26OCT31CGYCOL", "26OCT31TORVAN"]   # "26OCT24": first game that day


def stored():
    rows = [json.loads(line) for line in gzip.open(QUOTES, "rt")]
    rows.sort(key=lambda r: r["suffix"])
    return [next(r for r in rows if r["suffix"].startswith(g) and r["families"]["KXNHLGOAL"].get("quotes")) for g in GAMES]


def run(mode: str, store: str) -> None:
    os.environ["PM_NHL_PLAYER_DRAWS"] = "1" if mode == "on" else "0"
    from prediction_market_bot.board_draws import box_sources as BS, legs as L, price as PR, producers as P
    src = BS.NhlBoxSource(store_root=store, muse_dir=str(ROOT / "qualitative_data/archive_vendor/snapshots/live/nhl"))
    games = []
    for rec in stored():
        t0 = time.time()
        game = P.parse_game("nhl", rec["suffix"])
        game = P.Game("nhl", game.event, game.away, game.home, src.tip_for(game))
        as_of = datetime.strptime(rec["decision"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        g = P.produce(game, as_of, source=src)
        out = dict(suffix=rec["suffix"], as_of=rec["decision"], n=g.n, player_rows=len(g.players),
                   players=len({(s, p) for s, p, _ in g.players}),
                   by_stat={k: sum(1 for x in g.players if x[2] == k) for k in ("goals", "assists", "points", "saves")},
                   team_sha=hashlib.sha256(g.home.tobytes() + g.away.tobytes()).hexdigest()[:16],
                   layer=g.inputs_stamp.get("player_layer"), seconds=round(time.time() - t0, 1), legs=[])
        for fam in ("KXNHLGOAL", "KXNHLPTS"):
            for q in rec["families"][fam]["quotes"]:
                r = PR.price_leg(g, L.parse_ticker(q["ticker"]))
                out["legs"].append(dict(fam=fam, ticker=q["ticker"], p=r["p"], why=r["reason"], bid=q["bid"], ask=q["ask"]))
        games.append(out)
        print(mode, rec["suffix"], out["player_rows"], f"{out['seconds']}s", flush=True)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mb = peak / (1024 * 1024 if sys.platform == "darwin" else 1024)
    safe_out(HERE / "out" / f"dryrun_{mode}.json").write_text(json.dumps(dict(mode=mode, peak_mb=round(peak_mb, 1), games=games), separators=(",", ":")))
    print(mode, "peak MB", round(peak_mb, 1))


def report() -> None:
    off, on = (json.loads((HERE / "out" / f"dryrun_{m}.json").read_text()) for m in ("off", "on"))
    print("peak MB off/on:", off["peak_mb"], on["peak_mb"])
    for a, b in zip(off["games"], on["games"]):
        print(a["suffix"], "rows", a["player_rows"], "->", b["player_rows"], "players", b["players"], b["by_stat"],
              "team draws same:", a["team_sha"] == b["team_sha"], "layer:", json.dumps(b["layer"])[:400])
    for fam in ("KXNHLGOAL", "KXNHLPTS"):
        legs = [x for g in on["games"] for x in g["legs"] if x["fam"] == fam]
        priced = [x for x in legs if x["p"] is not None]
        two = [x for x in priced if x["bid"] and x["ask"] and 0 < x["bid"] <= x["ask"] < 1]
        d = [x["p"] - (x["bid"] + x["ask"]) / 2 for x in two]
        why = {}
        for x in legs:
            if x["p"] is None:
                why[x["why"]] = why.get(x["why"], 0) + 1
        print(fam, "tickers", len(legs), "priced", len(priced), "two-sided", len(two), "unpriced", why,
              "off priced", sum(x["p"] is not None for g in off["games"] for x in g["legs"] if x["fam"] == fam))
        if d:
            print("   model - mid: mean %+.3f median %+.3f mean abs %.3f; within spread %d" % (
                statistics.mean(d), statistics.median(d), statistics.mean(map(abs, d)),
                sum(x["bid"] <= x["p"] <= x["ask"] for x in two)))
            sp = [x["ask"] - x["bid"] for x in two]
            print("   median spread %.3f; mean mid %.3f; mean model %.3f" % (
                statistics.median(sp), statistics.mean((x["bid"] + x["ask"]) / 2 for x in two), statistics.mean(x["p"] for x in two)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--store")
    ap.add_argument("--mode", choices=("on", "off"))
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    report() if a.report else run(a.mode, a.store)
