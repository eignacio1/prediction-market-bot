"""EL-01: the conviction board ranks before it learns, takes one bet a game, and never lists a bet with no gap."""
import json
import random
from collections import Counter

import scripts.conviction_board as cb
from prediction_market_bot.research_desk import conviction as cv


def cand(night="2026-10-01", game="g", t="KXNBAGAME-g", p=0.6, bid=0.49, ask=0.51, y=1.0, fam="winner"):
    return cv.Candidate(night, "NBA", fam, game, t, p, bid, ask, y)


def test_side_price_and_net_are_what_a_taker_pays():
    k = cv.best_side(cand(p=0.6))
    fee = cv.fee_rate("KXNBAGAME", 0.51)
    assert k.side == "yes" and k.price == 0.51 and abs(k.edge - (0.09 - fee)) < 1e-9 and abs(k.net - (0.49 - fee)) < 1e-9
    n = cv.best_side(cand(p=0.3, y=1.0))
    assert n.side == "no" and abs(n.price - 0.51) < 1e-9 and n.net < -0.5


def test_one_bet_a_game_and_no_gap_means_no_place():
    c = [cand(t="KXNBAGAME-g-1", p=0.6), cand(t="KXNBAGAME-g-2", p=0.7), cand(game="h", t="KXNBAGAME-h", p=0.5), cand(game="i", t="KXNBAGAME-i", p=0.65)]
    b = cv.board(c, trusted=False)
    assert [(r, k.c.ticker) for r, k in b] == [(1, "KXNBAGAME-g-2"), (2, "KXNBAGAME-i")]


def test_trusted_ranks_a_night_before_seeing_its_results():
    first = [cand(game=f"a{i}", t=f"KXNBAGAME-a{i}", p=0.9, y=1.0) for i in range(50)]
    assert cv.board(first, trusted=True) == []                        # no record yet: nothing is trusted
    later = [cand(night="2026-10-02", game="z", t="KXNBAGAME-z", p=0.9, y=0.0)]
    got = cv.board(first + later, trusted=True)
    assert len(got) == 1 and got[0][1].c.game == "z" and 0 < got[0][1].trust < 1
    flipped = [cand(night="2026-10-02", game="z", t="KXNBAGAME-z", p=0.9, y=1.0)]
    assert cv.board(first + flipped, trusted=True)[0][1].edge == got[0][1].edge   # its own result never moves its rank


def _world(true_share, seed=5):
    rng, out = random.Random(seed), []
    for d in range(120):
        for g in range(12):
            mid, gap = 0.5, rng.uniform(-0.2, 0.2)
            y = 1.0 if rng.random() < mid + true_share * gap else 0.0
            out.append(cand(night=f"n{d:03d}", game=f"{d}-{g}", t=f"KXNBAGAME-{d}-{g}", p=mid + gap, y=y))
    return out


def test_it_can_tell_a_real_opinion_from_noise():
    real, noise = _world(1.0), _world(0.0)
    assert cv.slices(cv.board(real, False))["1-3"]["net"] > 0.08 and cv.slices(cv.board(real, False))["1-3"]["lo"] > 0
    assert cv.slices(cv.board(noise, False))["1-3"]["net"] < 0.03
    key = ("NBA", "winner")
    shares = [[cv.final_trust(_world(t, s))[key] for s in range(30)] for t in (0.0, 1.0)]
    for truth, got in zip((0.0, 1.0), shares):
        assert abs(sum(x[1] for x in got) / 30 - truth) < 0.08                     # right on average
        assert sum(lo <= truth <= hi for _, _, lo, hi in got) >= 22                # and its 90% range holds the truth most of the time


def test_box_reader_drops_what_a_frozen_test_could_own(tmp_path):
    s = tmp_path / "shadow" / "settled"
    s.mkdir(parents=True)
    base = {"sport": "NBA", "market_type": "NBA_TOTAL", "p_yes": 0.6, "yes_bid": 0.49, "yes_ask": 0.51, "y": 1.0, "run_id": "r"}
    rows = [dict(base, market_ticker="KXNBATOTAL-26NOV05AAABBB-200", ts_utc="2026-11-05T20:00:00Z", start_time_utc="2026-11-06T00:00:00Z", game_key="26NOV05AAABBB"),
            dict(base, market_ticker="KXNBATOTAL-26NOV05AAABBB-200", ts_utc="2026-11-05T22:00:00Z", start_time_utc="2026-11-06T00:00:00Z", game_key="26NOV05AAABBB", p_yes=0.9),
            dict(base, market_ticker="KXNBATOTAL-26DEC01AAABBB-200", ts_utc="2026-12-01T20:00:00Z", start_time_utc="2026-12-02T00:00:00Z", game_key="26DEC01AAABBB")]
    (s / "NBA_x.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    counts = Counter()
    got = cb.box(tmp_path / "shadow", tmp_path / "nhl", counts)
    assert [(c.ticker, c.p_yes) for c in got] == [("KXNBATOTAL-26NOV05AAABBB-200", 0.6)]     # first decision, sealed game gone
    assert counts["held back: a frozen test could own it"] == 1


def test_history_runs_and_prints_the_matrix(capsys):
    assert cb.main(["--history"]) == 0
    out = capsys.readouterr().out
    assert "The matrix: market by price" in out and "Track record" in out and "EXPLORATORY" in out


def test_box_reader_keeps_games_apart_when_game_key_is_a_date(tmp_path):
    """12-23 box run: 281 NBA winner contracts in "2 games", because a dated game_key was cut to its month."""
    s = tmp_path / "shadow" / "settled"
    s.mkdir(parents=True)
    base = {"sport": "NBA", "market_type": "NBA_MONEYLINE", "p_yes": 0.6, "yes_bid": 0.49, "yes_ask": 0.51, "y": 1.0, "run_id": "r"}
    rows = [dict(base, market_ticker=f"KXNBAGAME-26NOV0{d}{g}-AAA", ts_utc=f"2026-11-0{d}T20:00:00Z", start_time_utc=f"2026-11-0{d}T23:00:00Z",
                 game_key=f"2026-11-0{d}-{g}") for d in (5, 6) for g in ("AAABBB", "CCCDDD")]
    (s / "NBA_x.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert len({c.game for c in cb.box(tmp_path / "shadow", tmp_path / "nhl", Counter())}) == 4
