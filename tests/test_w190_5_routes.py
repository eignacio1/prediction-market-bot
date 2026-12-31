"""W190.5: stories of a game and the strings that tell them. Made-up draws, so every count can be done again by hand."""
from __future__ import annotations

import numpy as np

from prediction_market_bot.board_draws import GameDraws
from prediction_market_bot.decision_trees import game_board as B
from prediction_market_bot.decision_trees.game_board import routes as R
from prediction_market_bot.decision_trees.structures import SAME_OPINION

GAME = "26DEC10BOSNYK"


def draws(players=None):
    rng = np.random.default_rng(5)
    home, away = rng.normal(115, 10, 4000).round(), rng.normal(113, 10, 4000).round()
    return GameDraws(home=home, away=away, players=players or {}, periods={}, seed=5, model_id="made_up", sport="nba", game_id=GAME,
                     as_of="2026-12-10T20:00:00+00:00", inputs_stamp={}, n=4000)


def quote(series, tail, bid, ask, our_p):
    row = {"sport": "NBA", "market_type": f"NBA_{series[5:]}", "band": "T3", "market_ticker": f"{series}-{GAME}{tail}",
           "yes_bid": bid, "yes_ask": ask, "ts_utc": "2026-12-10T21:00:00+00:00"}
    return row, {"our_p": our_p, "price_as_of": "2026-12-10T20:00:00+00:00"}


def board(g, mark=0.08):
    """A ladder of lines priced at our own draws' chance less ``mark``: every take on YES has an edge."""
    m, tot = g.home - g.away, g.home + g.away
    out = []
    for n in (6, 9, 11, 12, 15):
        for team, side in (("NYK", m), ("BOS", -m)):
            p = float((side >= n).mean())
            out.append(quote("KXNBASPREAD", f"-{team}{n}", round(p - mark - .01, 2), round(p - mark, 2), p))
    for n in (218, 228, 236, 242):
        p = float((tot >= n).mean())
        out.append(quote("KXNBATOTAL", f"-{n}", round(p - mark - .01, 2), round(p - mark, 2), p))
    return [(r, d) for r, d in out if r["yes_bid"] > 0.01]


def strings(g, given=None, env=None):
    got = B.build(given or board(g), {"sport": "NBA", "draws": g}, env or {B.SWITCH: "arms,routes"})
    assert not got["notes"], got["notes"]
    return got["strings"]


def chosen(p):
    return [s["set"] for s in p["stories"].values()] + [p["route"]]


def test_story_chance_is_a_count_of_the_draws():
    g = draws()
    st = R.stories(g, "NYK", "BOS")
    assert st["NYK runs away"]["chance"] == ((g.home - g.away) >= 12).mean()
    assert st["close at the end"]["chance"] == (np.abs(g.home - g.away) <= 5).mean()
    assert st["slow game"]["chance"] == ((g.home + g.away) <= 217).mean()


def test_no_set_holds_one_bet_twice():
    g = draws()
    p = R.plan(strings(g), g)
    assert p["route"], "the made-up board has edges, so something is chosen"
    for one in chosen(p):
        for i, a in enumerate(one):
            for b in one[i + 1:]:
                assert a["key"] != b["key"]
                phi = float(np.corrcoef(a["wins"], b["wins"])[0, 1])
                assert abs(phi) < SAME_OPINION, (a["key"], b["key"], phi)


def test_near_rungs_are_refused_together():
    g = draws()
    by = {b["key"]: b for b in R.bets(strings(g), g)[0]}
    a, b = (by[(f"KXNBASPREAD-{GAME}-NYK{n}", "YES", "take")] for n in (11, 12))
    assert "same bet" in R.together(a, b)[1]


def test_our_price_alone_never_beats_a_record():
    g = draws()
    s = strings(g)
    for one in s:
        if one["arm"] == "RIDE" and one["ticker"].endswith("-NYK15") and one["side"] == "YES" and one["how"] == "take":
            one["worth"] = {"net": 0.02, "se": 0.01, "games": 40, "scope": "made up", "source": "made up"}
    p = R.plan(s, g)
    held = p["stories"]["NYK runs away"]["set"]
    assert held and any(b["state"] == "backed" for b in held)


def test_a_thin_or_losing_record_backs_nothing():
    base = {"arm": "RIDE", "edge": None, "fills": None}
    assert R.evidence({**base, "worth": {"net": 0.02, "se": 0.01, "games": 9, "scope": "x"}})[0] == "loses"
    assert R.evidence({**base, "worth": {"net": -0.02, "se": 0.01, "games": 40, "scope": "x"}})[0] == "loses"
    assert R.evidence({**base, "worth": None})[0] == "open"
    rest = {"arm": "REST", "edge": None, "worth": {"net": 0.02, "se": 0.01, "games": 40, "scope": "x"}, "fills": None}
    assert R.evidence(rest)[0] == "open"


def test_nothing_behind_any_string_is_none():
    g = draws()
    given = [(row, {**d, "our_p": None}) for row, d in board(g)]
    s = strings(g, given)
    p = R.plan(s, g)
    assert p["route"] == [] and all(not st["set"] for st in p["stories"].values())
    assert all(st["why_none"] for st in p["stories"].values())
    assert all(one["route"]["use"] is False and one["route"]["why"] for one in s)


def test_an_unmeasured_player_pair_is_refused():
    rng = np.random.default_rng(1)
    g = draws({("home", "NYKJBRUNSON11", "points"): rng.poisson(27, 4000).astype(float),
               ("away", "BOSJTATUM0", "points"): rng.poisson(27, 4000).astype(float)})
    given = [quote("KXNBAPTS", "-NYKJBRUNSON11-30", .2, .21, .35), quote("KXNBAPTS", "-BOSJTATUM0-30", .2, .21, .35)]
    one, two = R.bets([s for s in strings(g, given) if s["arm"] == "MODEL_FADE"], g)[0][:2]
    assert one["leg"].player != two["leg"].player
    assert R.P.LINKS.get(R.P.pair_key(one["leg"], two["leg"]), (0, "untested", 0))[1] != "accepted"
    assert "measured" in R.together(one, two)[1]


def test_one_bet_from_two_stories_keeps_the_cheaper_toll(monkeypatch):
    g = draws()
    s = strings(g)
    real = R.choose
    picks = iter([f"KXNBASPREAD-{GAME}-NYK11", f"KXNBASPREAD-{GAME}-NYK12"])

    def one_each(tellers, mask, links):
        want = next(picks, None)
        got = [b for b in tellers if b["key"] == (want, "YES", "take")]
        return {**real([], mask, links), "set": got}

    monkeypatch.setattr(R, "stories", lambda *a: {name: {"what": "", "mask": (g.home - g.away) >= n, "chance": c, "market_total": False}
                                                   for name, n, c in (("first", 12, 0.9), ("second", 11, 0.8))})
    monkeypatch.setattr(R, "choose", one_each)
    p = R.plan(s, g)
    assert len(p["route"]) == 1 and p["route"][0]["stories"] == ["first", "second"]
    pair = {b["key"][0]: b["toll"] for b in p["bets"] if b["key"][1:] == ("YES", "take") and b["key"][0].endswith(("NYK11", "NYK12"))}
    assert p["route"][0]["toll"] == min(pair.values())


def test_the_stage_writes_only_story_and_route_and_stays_paper():
    g = draws()
    given = board(g)
    before = [(dict(r), dict(d)) for r, d in given]
    base, got = strings(g, given, {B.SWITCH: "arms"}), strings(g, given)
    assert given == before
    drop = lambda rows: [{k: v for k, v in s.items() if k not in ("story", "route")} for s in rows]  # noqa: E731
    assert drop(base) == drop(got)
    used = [s["route"] for s in got if s["route"]["use"]]
    assert used and all(u["size"]["kelly"] == 0.0 and u["exit"]["rule"] == "hold" for u in used)
    assert abs(sum(u["size"]["flat_usd"] for u in used) - R.UNIT_USD) < 0.01


def test_without_draws_the_route_says_so():
    s = strings(draws())
    R.apply(s, {})
    assert all(one["route"] == {"use": False, "why": "the game's draws are not given"} for one in s)
