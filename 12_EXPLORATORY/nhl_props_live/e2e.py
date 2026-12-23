"""W175.2 end to end: ten finished October games through the chain's producer (board_draws_produce.run) and challenger (run_board_challenger.py).

    S=DIR/exp_output/NHL_EVENTS
    for m in off on; do for s in produce challenge; do PM_NHL_PLAYER_DRAWS=$([ $m = on ] && echo 1 || echo 0) PM_BOARD_CHALLENGER=on \
        python3 e2e.py --store $S --mode $m --step $s; done; done; python3 e2e.py --store $S --step report      (writes out/e2e.json)

Each step is its own process so peak memory is per step. Scratch files go to out/work (inside the research fence; delete after).

The stored open-market quotes stand in for the Kalshi list; no site is read, no anchor (no price archive here), no result is read.
"""
import argparse
import contextlib
import gzip
import io
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "12_EXPLORATORY")]
from _fence import safe_out  # noqa: E402

QUOTES = ROOT / "12_EXPLORATORY/nhl_props_shape/out/collected_nhl_props.jsonl.gz"


def ten_games() -> list:
    """Every k-th finished game of 15-31 October with goal quotes, in ticker order: ten games, chosen without reading any price or result."""
    rows = [json.loads(line) for line in gzip.open(QUOTES, "rt")]
    oct_ = sorted((r for r in rows if "26OCT15" <= r["suffix"][:7] <= "26OCT31" and r["families"].get("KXNHLGOAL", {}).get("quotes")),
                  key=lambda r: r["suffix"])
    return [oct_[i * len(oct_) // 10] for i in range(10)]


def produce(store: str, work: Path) -> list:
    import board_draws_produce as BP
    from prediction_market_bot.board_draws import box_sources as BS, producers as PR
    src = BS.NhlBoxSource(store_root=store, muse_dir=str(ROOT / "qualitative_data/archive_vendor/snapshots/live/nhl"))
    out = []
    for rec in ten_games():
        out.append(BP.run("nhl", PR.utc(rec["decision"]), [rec["suffix"]], src, str(work / "draws")))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True)
    ap.add_argument("--mode", choices=("off", "on"))
    ap.add_argument("--step", choices=("produce", "challenge", "report"), required=True)
    a = ap.parse_args()
    from prediction_market_bot.board_draws import legs as L, store as ST
    recs = ten_games()
    markets = [dict(ticker=q["ticker"], event_ticker=q["ticker"].rsplit("-", 2)[0], yes_bid=q["bid"], yes_ask=q["ask"])
               for r in recs for f in ("KXNHLGOAL", "KXNHLPTS") for q in r["families"].get(f, {}).get("quotes", [])]
    if a.step != "report":
        w = safe_out(HERE / "out" / "work" / a.mode / "markets.json").parent
        if a.step == "produce":
            safe_out(w / "produced.json").write_text(json.dumps(produce(a.store, w)))
        else:
            import run_board_challenger as CH
            safe_out(w / "markets.json").write_text(json.dumps(markets))
            safe_out(w / "ledger.jsonl").unlink(missing_ok=True)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                CH.main(["--board", "--sport", "nhl", "--no-anchor", "--markets", str(w / "markets.json"), "--draws-root", str(w / "draws"),
                         "--out", str(w / "ledger.jsonl"), "--max-rows", "20000"])
            safe_out(w / "challenged.json").write_text(buf.getvalue().strip().splitlines()[-1])
        return
    result = dict(games=[r["suffix"] for r in recs], tickers_listed=len(markets))
    for mode in ("off", "on"):
        w = HERE / "out" / "work" / mode
        prod, ch = (json.loads((w / n).read_text()) for n in ("produced.json", "challenged.json"))
        rows = [json.loads(line) for line in open(w / "ledger.jsonl")]
        by = {}
        for stat in ("goals", "points"):
            x = [r for r in rows if r.get("leg", {}).get("stat") == stat]
            by[stat] = dict(listed=len(x), priced=sum(r.get("engine_p") is not None for r in x),
                            unpriced=dict(Counter(r.get("engine_unpriced_reason") for r in x if r.get("engine_p") is None)),
                            market_types=sorted({r.get("market_type") for r in x}),
                            players_listed=len({(r["game_key"], r["leg"]["player"]) for r in x}),
                            players_priced=len({(r["game_key"], r["leg"]["player"]) for r in x if r.get("engine_p") is not None}))
        missed = sorted({f"{r['game_key'].split(':')[1]} {r['ticker'].split('-')[2]}" for r in rows
                         if r.get("leg", {}).get("kind") == "player" and r.get("engine_p") is None})
        draws = Counter()
        for r in recs:
            g = ST.load(str(w / "draws"), "nhl:" + r["suffix"])
            if g is not None:
                draws.update(s for _, _, s in g.players)
        result[mode] = dict(games_built=sum(p["built"] for p in prod), skipped=[p["skipped"] for p in prod if p["skipped"]],
                            producer_peak_rss_mb=max(p["peak_rss_mb"] for p in prod), bytes_per_game=max(p["bytes_per_game"] or 0 for p in prod),
                            challenger_peak_rss_mb=ch["peak_rss_mb"], challenger_rows=ch["rows"], errors=ch["errors"],
                            player_arrays_by_stat=dict(draws), tickers_by_stat=by, names_missed=missed)
    assert {L.parse_ticker(m["ticker"]).kind for m in markets} == {"player"}
    safe_out(HERE / "out" / "e2e.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
