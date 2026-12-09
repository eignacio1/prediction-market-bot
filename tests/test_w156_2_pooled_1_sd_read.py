"""W156.2 / GG-2076: fixtures for scripts/pooled_1_sd_read.py. Every row is synthetic; no ledger, no forward row."""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import pooled_1_look as pl  # noqa: E402
import pooled_1_sd_read as sdr  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402

SERIES = {"NBA": "KXNBASPREAD", "NFL": "KXNFLSPREAD", "NHL": "KXNHLSPREAD"}


def utc(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def row(game, start, sport="NBA", run="r1", suffix="T1", bid=0.40, ask=0.44, p=0.60, y=1.0, mt=None, **kw):
    mt = mt or pl.FAMILIES[sport]
    ticker = "%s-%s-%s" % (SERIES[sport], game, suffix)
    r = {"sport": sport, "market_type": mt, "band": "T3", "market_ticker": ticker, "run_id": run, "event_ticker": "%s-%s" % (SERIES[sport], game),
         "mid": (bid + ask) / 2, "yes_bid": bid, "yes_ask": ask, "y": y, "p_yes": p,
         "ts_utc": (utc(start) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"), "start_time_utc": start}
    r.update(kw)
    return r


def write(tmp_path, rows):
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True, exist_ok=True)
    with open(str(d / "x.jsonl"), "w") as fh:
        for r in rows:
            fh.write((r if isinstance(r, str) else json.dumps(r)) + "\n")
    return str(tmp_path / "shadow")


def yes_net(y, bid=0.40, ask=0.44):
    return rr.side_net({"market_ticker": "KXNBASPREAD-X-T1", "yes_bid": bid, "yes_ask": ask, "y": y}, "YES")


def test_uses_the_scorers_own_position_rule():
    assert sdr.pl is pl and sdr.FAMILIES is pl.FAMILIES
    r = row("G1", "2026-11-01T00:00:00Z")
    has, net = pl.position_net(r, True)
    assert has and net == pytest.approx(rr.arm_nets(r)["MODEL_FADE"])


def test_rows_at_or_after_the_latest_cut_are_dropped_unread(tmp_path):
    bad = '{"start_time_utc": "2026-11-12T00:25:00Z", "sport": 1, "market_type": [], "y": "boom"}'      # junk past the cut must never be parsed
    d = write(tmp_path, [bad, row("G1", "2026-11-12T00:25:00Z"), row("G2", "2026-12-20T00:00:00Z"), row("G3", "2026-11-11T23:00:00Z")])
    g = sdr.stream(d, sdr.Games(max(max(p.values()) for p in sdr.POLICIES.values())))
    assert g.stats["at_or_after_cut_dropped_unread"] == 3 and list(g.games) == ["NBA:G3"]


def test_nfl_strict_cut_is_per_sport(tmp_path):
    rows = [row("N1", "2026-10-20T18:00:00Z", sport="NFL"), row("N2", "2026-10-30T18:00:00Z", sport="NFL"), row("B1", "2026-10-30T18:00:00Z", sport="NBA")]
    g = sdr.stream(write(tmp_path, rows), sdr.Games(sdr.CUT_LEAF_MAP_FWD))
    means = g.game_means()
    a = sdr.policy_report(means, sdr.POLICIES["GG2076_AS_WRITTEN"], 2.53)
    s = sdr.policy_report(means, sdr.POLICIES["GG2075_STRICT"], 2.53)
    assert a["all_admissible_games"]["per_sport"]["NFL"]["games"] == 2
    assert s["all_admissible_games"]["per_sport"]["NFL"]["games"] == 1            # N2 started after L01's 10-28 forward start
    assert s["all_admissible_games"]["per_sport"]["NBA"]["games"] == 1            # NBA keeps the 11-12 cut


def test_other_families_non_pre_game_unsettled_and_duplicates_are_not_counted(tmp_path):
    rows = [row("G1", "2026-11-01T00:00:00Z"), row("G1", "2026-11-01T00:00:00Z"),                        # exact duplicate (ticker, run)
            row("G1", "2026-11-01T00:00:00Z", run="r2"),                                              # a different run_id is a different snapshot
            row("G2", "2026-11-01T00:00:00Z", mt="NBA_GAME_TOTAL"),
            row("G3", "2026-11-01T00:00:00Z", ts_utc="2026-11-01T00:30:00Z"),                           # row time after kickoff
            row("G4", "2026-11-01T00:00:00Z", y=None), row("G5", "2026-11-01T00:00:00Z", bid=0.5, ask=0.5)]
    g = sdr.stream(write(tmp_path, rows), sdr.Games(sdr.CUT_LEAF_MAP_FWD))
    assert g.stats["duplicate_ticker_run"] == 1 and g.stats["other_family"] == 1 and g.stats["not_pre_game_or_ts_unparseable"] == 1
    assert g.stats["missing_or_unsettled"] == 1 and g.stats["crossed_or_one_sided"] == 1
    assert g.games["NBA:G1"][4] == 2


def test_equal_weight_sd_by_hand(tmp_path):
    # three games; game B has two positions (y = 1 and 0) so its mean is the average, and it weighs the same as the one-row games
    rows = [row("A", "2026-11-01T00:00:00Z", y=1.0), row("B", "2026-11-02T00:00:00Z", y=1.0, suffix="T1"), row("B", "2026-11-02T00:00:00Z", y=0.0, suffix="T2"),
            row("C", "2026-11-03T00:00:00Z", y=0.0)]
    g = sdr.stream(write(tmp_path, rows), sdr.Games(sdr.CUT_LEAF_MAP_FWD))
    m = [x[4] for x in g.game_means()]
    exp = [yes_net(1.0), (yes_net(1.0) + yes_net(0.0)) / 2, yes_net(0.0)]
    assert m == pytest.approx(exp)
    mean = sum(exp) / 3
    assert sdr.sd(m) == pytest.approx(math.sqrt(sum((x - mean) ** 2 for x in exp) / 2))
    # the row-pooled scale weights game B twice: it differs from the equal-weight sd
    rs = sdr.clustered_row_scale([(1, exp[0]), (2, exp[1]), (1, exp[2])])
    assert rs is not None and abs(rs - sdr.sd(m)) > 1e-4


def test_clustered_row_scale_formula():
    rows = [(2, 0.10), (1, -0.20), (3, 0.05)]
    C = 6
    m = (2 * 0.10 + 1 * -0.20 + 3 * 0.05) / C
    se = math.sqrt(sum((n * x - m * n) ** 2 for n, x in rows)) / C
    assert sdr.clustered_row_scale(rows) == pytest.approx(se * math.sqrt(3))
    assert sdr.clustered_row_scale([(1, 0.1)]) is None and sdr.sd([0.1]) is None


def test_n_max_recovers_the_frozen_plan_from_the_frozen_sd():
    psi = sdr.psi_design()
    n = sdr.n_max_for(sdr.FROZEN_SD, psi)
    assert abs(n - sdr.FROZEN_N_MAX_EXACT) / sdr.FROZEN_N_MAX_EXACT < 0.01
    assert sdr.n_max_for(None, psi) is None and sdr.n_max_for(float("nan"), psi) is None
    # n_max scales with sd squared: +15% sd -> +32% games (the PREREG's own sensitivity line: 10 to 15% -> 21 to 32%)
    assert sdr.n_max_for(0.287 * 1.15, psi) / n == pytest.approx(1.15 ** 2, rel=0.01)
    assert sdr.looks_for(587)[-1] == 587 and len(sdr.looks_for(587)) == 5


def test_split_is_per_sport_earlier_70_percent_fit():
    lst = [(float(i), 1, 0.0) for i in range(10)]
    fit, held = sdr.split_fit_heldout(lst)
    assert [x[0] for x in fit] == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0] and [x[0] for x in held] == [7.0, 8.0, 9.0]


def test_cli_prints_the_pooled_statistic_only(tmp_path, capsys):
    rows = []
    for s in ("NFL", "NBA", "NHL"):
        for i in range(6):
            rows.append(row("%s%d" % (s, i), "2026-10-%02dT18:00:00Z" % (3 + i), sport=s, y=float(i % 2)))
    rc = sdr.main(["--shadow", write(tmp_path, rows)])
    out = json.loads(capsys.readouterr().out)
    assert rc == 0 and set(out["policies"]) == {"GG2076_AS_WRITTEN", "GG2075_STRICT"}
    txt = json.dumps(out)
    for banned in ("RIDE", "FADE\"", "MOMENTUM", "leaf"):
        assert banned not in txt.replace("MODEL_FADE", "")
    a = out["policies"]["GG2076_AS_WRITTEN"]["all_admissible_games"]
    assert a["pooled_games"] == 18 and a["n_max_from_forward_mix"] > 0 and len(a["n_looks_from_forward_mix"]) == 5
