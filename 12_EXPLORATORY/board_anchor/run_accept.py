"""W162.1: one argument-free box run of the engine acceptance: ``run_accept.py nba|nfl`` (the box_tasks key bakes the sport in).

1. coverage (counted, no outcome read) -> box_out/coverage.json, reused if it exists (the population is fixed by the pre-floor schedule and the archive);
2. acceptance --draws engine --sport <sport> (NBA also scores the w161_4_nba_a correction as a second column); settlements cached in
   box_out/settle.json; result -> box_out/result_<sport>.json; summary + tables printed (that print is the box request's result).
Report only. Challenger path, no orders, Kelly 0. Writes only under 12_EXPLORATORY/board_anchor/box_out/ (the exploratory fence), untracked on the box.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, os.path.join(REPO, "src")]
OUT = os.path.join("12_EXPLORATORY", "board_anchor", "box_out")
CORR = {"nba": "w161_4_nba_a"}


def main():
    sport = sys.argv[1]
    assert sport in ("nba", "nfl"), sport
    import importlib.util as iu
    def load(name):                                   # by path: a bare `import coverage` would pick up the PyPI coverage package
        sp = iu.spec_from_file_location(f"board_anchor_{name}", os.path.join(HERE, f"{name}.py"))
        m = iu.module_from_spec(sp); sp.loader.exec_module(m); return m
    COV, ACC = load("coverage"), load("acceptance")
    root = os.path.join(REPO, "exp_output", "PRICE_ARCHIVE")
    cov = os.path.join(OUT, "coverage.json")
    if not os.path.exists(os.path.join(REPO, cov)):
        COV.main([root, "--repo", REPO, "--out", cov])
    argv = [root, os.path.join(REPO, cov), "--out", os.path.join(OUT, f"result_{sport}.json"), "--cache", os.path.join(OUT, "settle.json"),
            "--draws", "engine", "--sport", sport]
    if sport in CORR:
        argv += ["--corr", CORR[sport]]
    ACC.main(argv)


if __name__ == "__main__":
    main()
