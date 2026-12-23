"""W168.1: the two defects that left NFL board rows dead (GG-2164 player keys, GG-2165 start time). No network, no box inputs."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]

from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.board_draws import price as PR  # noqa: E402
from prediction_market_bot.board_draws import producers as P  # noqa: E402
from test_nfl_v3_players import cond, roster  # noqa: E402

AS_OF = datetime(2026, 12, 19, 15, 0, tzinfo=timezone.utc)
TIP = AS_OF + timedelta(hours=26)


class NflSource:
    def nfl(self, game, as_of):
        return dict(cond=cond(wind_mph=5, temp_f=60, precip_mm=0), line=3.0, total=45.0, home=game.home, away=game.away, roster=roster(),
                    stamps={"weather": "forecast@2026-12-19T12:00Z"})


def _draws():
    return P.produce_nfl(P.parse_game("nfl", "26DEC20ATLMIN", TIP), AS_OF, source=NflSource(), n_draws=2000)


def test_nfl_prop_rungs_find_their_player_by_kalshi_code():
    g = _draws()
    for ticker in ("KXNFLREC-26DEC20ATLMIN-MINJJEFFERSON18-5", "KXNFLRECYDS-26DEC20ATLMIN-ATLDLONDON5-60",
                   "KXNFLPASSYDS-26DEC20ATLMIN-ATLKCOUSINS18-250", "KXNFLRSHYDS-26DEC20ATLMIN-MINACOOK4-50",
                   "KXNFLTD-26DEC20ATLMIN-ATLBROBINSON7-1"):
        leg = L.parse_ticker(ticker)
        out = PR.price_leg(g, leg)
        assert (leg.side, leg.player, leg.stat) in g.players, ticker
        assert out.get("p") is not None and 0.0 < out["p"] < 1.0, (ticker, out)


def test_every_sport_neutral_stamp_carries_the_tip():
    assert _draws().inputs_stamp["tip_utc"] == "2026-12-20T17:00:00Z"


# ---------------------------------------------------------------- the runner and the chunked roster
def test_chunked_roster_equals_the_whole_frame_roster():
    import numpy as np
    import pandas as pd

    from prediction_market_bot.nfl_engine import draws_adapter as A
    from prediction_market_bot.nfl_engine import player_layer as PL

    rng = np.random.default_rng(0)
    cols = sorted({c for s in PL.STATS.values() for c in s["cols"]})
    rows = []
    for pid in range(50):
        for season in (2025, 2026):
            for week in range(1, 6 if pid % 7 else 3):
                rows.append(dict(player_id=f"00-{pid:04d}", player_display_name=f"P {pid}", code=f"P{pid}", team="ATL", season=season, week=week,
                                 position_group="WR", **{c: float(rng.integers(0, 40)) for c in cols}))
    d = pd.DataFrame(rows)
    layer = PL.load_frozen(ROOT / "models")
    whole, chunked = PL.Roster(layer, d), A.roster_asof(layer, d, 2027, 1)
    assert chunked.by_key == whole.by_key and chunked.now_idx == whole.now_idx


class FakeRunner:
    """Stands in for subprocess.run: one scripted (returncode, summary) per (sport, step)."""

    def __init__(self, script):
        self.script, self.calls = script, []

    def __call__(self, cmd, **kw):
        import json
        import types

        i = cmd.index("--child")
        step, args = cmd[i + 1], cmd[i + 3:]
        sport = args[args.index("--series") + 1][2:5].lower() if step == "quotes" else args[args.index("--sport") + 1]
        self.calls.append((sport, step, kw["env"]))
        code, summary = self.script[(sport, step)]
        lines = [json.dumps(summary)] if summary else []
        lines.append(json.dumps({"event": "BOARD_ENGINES_PEAK", "peak_mb": 100.0}))
        return types.SimpleNamespace(returncode=code, stdout="\n".join(lines) + "\n", stderr="")


def test_runner_counts_a_failed_sport_runs_the_next_and_never_retries(tmp_path, capsys):
    import json

    import run_board_engines as R

    made = {"event": "BOARD_DRAWS_PRODUCE", "written": 2, "games": 2, "slate_dates": ["26DEC22"], "skipped": {}}
    empty = {"event": "BOARD_DRAWS_PRODUCE", "written": 0, "games": 0, "slate_dates": [], "skipped": {}}
    priced = {"event": "BOARD_CHALLENGER_RUN", "rows": 40, "engine_priced": 30, "anchored": 20}
    fake = FakeRunner({("nfl", "quotes"): (1, None), ("nfl", "produce"): (137, None), ("nba", "produce"): (0, made),
                       ("nba", "challenge"): (0, priced), ("nhl", "produce"): (0, empty),
                       ("nba", "quotes"): (0, None), ("nhl", "quotes"): (0, None)})
    log = tmp_path / "RUNS.jsonl"
    assert R.main(["--log", str(log), "--draws-root", str(tmp_path / "d"), "--ledger", str(tmp_path / "l.jsonl")], runner=fake) == 0
    assert [(s, st) for s, st, _ in fake.calls] == [("nfl", "quotes"), ("nfl", "produce"), ("nba", "quotes"), ("nba", "produce"), ("nba", "challenge"),
                                                ("nhl", "quotes"), ("nhl", "produce")]
    assert fake.calls[0][2]["PM_BOARD_PROP_SHAPES"] == "on"
    out = capsys.readouterr().out.strip().splitlines()
    assert json.loads(out[-1])["sports"] == {"nfl": "failed", "nba": "ok", "nhl": "no_slate"}
    recs = [json.loads(x) for x in log.read_text().splitlines()]
    assert [r["status"] for r in recs if r["sport"] == "nfl"] == ["failed:exit_1", "failed:killed_memory_max"]
    got = {(r["sport"], r["step"]): r for r in R.read(str(log))}
    assert got[("nba", "challenge")]["rows"] == 40 and got[("nfl", "produce")]["status"] == "failed:killed_memory_max"


def test_wait_for_room_is_bounded():
    import run_board_engines as R

    slept = []
    assert R.wait_for_room(250, 30, 10, available=lambda: 100.0, sleep=slept.append) is False
    assert sum(slept) == 30
    assert R.wait_for_room(250, 30, 10, available=lambda: None, sleep=slept.append) is True


def test_install_adds_each_pass_once_and_uninstall_restores():
    """The cron mirror, the installer's key and the registry entry name the same line."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import board_engines_install as inst

    conf = inst.CRON_CONF.read_text()
    body = [l for l in conf.splitlines() if l and not l.startswith("#")]
    lines = [inst.aci._rr()._cron_key(l) for l in body]
    held = "cron|0 11 * * *|scripts/run_board_engines.py"            # operator 12-23: two passes now, 11:00Z after W175.3
    assert held in inst.OWN_KEYS and [k for k, _ in lines] == [k for k in inst.OWN_KEYS if k != held]
    assert [k for k, _ in inst.wanted_lines(conf, inst.aci._rr().load())] == [k for k, _ in lines]   # the installer adds exactly these
    before = "0 1 * * * echo keep\n"
    after = inst.merged_crontab(before, lines)
    assert after.startswith(before) and after.count("scripts/run_board_engines.py") == 2
    assert inst.without_block(after) == (before, True)
    assert inst.without_block(inst.merged_crontab(inst.merged_crontab(before, lines[:1]), lines[1:])) == (before, True)
