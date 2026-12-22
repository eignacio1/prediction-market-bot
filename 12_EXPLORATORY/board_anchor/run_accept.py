"""W162.1: one argument-free box run of the engine acceptance: ``run_accept.py nba|nfl|nhl`` (the box_tasks key bakes the sport in).

1. coverage (counted, no outcome read) -> box_out/coverage.json, reused if it exists (the population is fixed by the pre-floor schedule and the archive);
2. acceptance --draws engine --sport <sport> (NBA also scores the w161_4_nba_a correction as a second column); settlements cached in
   box_out/settle.json; result -> box_out/result_<sport>.json; summary + tables printed (that print is the box request's result).
NHL (W166.5): the population is the archived NHL events with a scheduled tip before 2026-12-14T00:00Z (coverage.py --sport nhl, tips from the NHL event
store), the second column is the generic-shape stand-in anchored to the same main lines (``--alt standin``), and the run is RESUMABLE: one checkpoint
record per game (``box_out/rows_nhl.jsonl``, tagged with a hash of the code it depends on) and a ``--deadline-s`` that stops under the box's 900 s limit
with ``STATUS: INCOMPLETE``; request the same key again until it prints ``STATUS: COMPLETE`` (the tables print only then). One NhlBoxSource is shared
by coverage and the engine so the store is compacted once.
Report only. Challenger path, no orders, Kelly 0. Writes only under 12_EXPLORATORY/board_anchor/box_out/ (the exploratory fence), untracked on the box.
"""
import faulthandler, os, signal, sys, time, traceback

T0 = time.time()

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, os.path.join(REPO, "src")]
OUT = os.path.join("12_EXPLORATORY", "board_anchor", "box_out")
CORR = {"nba": "w161_4_nba_a"}


def _say(msg):
    print(f"[run_accept] {msg}", flush=True)


def main():
    # W165.3 (GG-2161): the 04Z run exited 255 with no output at all. Every failure now prints: unbuffered stages, a traceback for any exception,
    # a line for a SIGTERM (the box's `timeout`), and faulthandler for a hard crash. A SIGKILL (the scope's OOM) cannot be caught; its trace is the
    # last `[run_accept]` / `[accept]` line printed, which carries the RSS.
    faulthandler.enable(file=sys.stdout)
    signal.signal(signal.SIGTERM, lambda *_: (_say("SIGTERM (timeout or kill) at " + _stage[0]), sys.stdout.flush(), os._exit(143)))
    try:
        _run()
    except SystemExit:
        raise
    except BaseException:                                # noqa: BLE001
        _say(f"FAILED in stage {_stage[0]}:")
        traceback.print_exc(file=sys.stdout)
        sys.stdout.flush()
        sys.exit(1)


_stage = ["start"]


def _run():
    sport = sys.argv[1]
    assert sport in ("nba", "nfl", "nhl"), sport
    import importlib.util as iu
    def load(name):                                   # by path: a bare `import coverage` would pick up the PyPI coverage package
        sp = iu.spec_from_file_location(f"board_anchor_{name}", os.path.join(HERE, f"{name}.py"))
        m = iu.module_from_spec(sp); sp.loader.exec_module(m); return m
    _stage[0] = "import"
    COV, ACC = load("coverage"), load("acceptance")
    root = os.path.join(REPO, "exp_output", "PRICE_ARCHIVE")
    cov = os.path.join(OUT, "coverage.json")
    if not os.path.isdir(root):
        raise SystemExit(f"[run_accept] no PRICE_ARCHIVE at {root}")
    if sport == "nhl":
        return _run_nhl(COV, ACC, root)
    if not os.path.exists(os.path.join(REPO, cov)):
        _stage[0] = "coverage"
        _say(f"coverage.json absent: building it (rss {ACC._rss_mb():.0f} MB)")
        COV.main([root, "--repo", REPO, "--out", cov])
        _say(f"coverage built (rss {ACC._rss_mb():.0f} MB)")
    _stage[0] = "acceptance"
    argv = [root, os.path.join(REPO, cov), "--out", os.path.join(OUT, f"result_{sport}.json"), "--cache", os.path.join(OUT, "settle.json"),
            "--draws", "engine", "--sport", sport]
    if sport in CORR:
        argv += ["--corr", CORR[sport]]
    ACC.main(argv)


DEADLINE_NHL_S = 780        # the box allows 900 s (box_tasks.TIMEOUT_S); the last game and the table need the rest


def _run_nhl(COV, ACC, root):
    from prediction_market_bot.board_draws.box_sources import NhlBoxSource
    _stage[0] = "nhl_source"
    src = NhlBoxSource()
    src._load()                                       # one store compaction for coverage and the engine; a missing store is a printed failure here, not a mid-run surprise
    _say(f"NHL store loaded (rss {ACC._rss_mb():.0f} MB)")
    cov = os.path.join(OUT, "coverage_nhl.json")
    if not os.path.exists(os.path.join(REPO, cov)):
        _stage[0] = "coverage"
        COV.main([root, "--repo", REPO, "--sport", "nhl", "--out", cov], nhl_tip_for=src.tip_for)
        _say(f"coverage built (rss {ACC._rss_mb():.0f} MB)")
    _stage[0] = "acceptance"
    argv = [root, os.path.join(REPO, cov), "--out", os.path.join(OUT, "result_nhl.json"), "--cache", os.path.join(OUT, "settle_nhl.json"),
            "--draws", "engine", "--sport", "nhl", "--alt", "standin", "--rows-cache", os.path.join(OUT, "rows_nhl.jsonl"), "--deadline-s", str(max(60, DEADLINE_NHL_S - (time.time() - T0)))]      # store load + coverage (first run) come out of the same 900 s
    ACC.main(argv, source=src)


if __name__ == "__main__":
    main()
