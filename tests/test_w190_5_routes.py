"""W190.5: stories of a game and the strings that tell them. Made-up draws, so every count can be done again by hand."""
from __future__ import annotations

import numpy as np

from prediction_market_bot.board_draws.contract import GameDraws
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
        if one["arm"] == "FADE" and one["ticker"].endswith("-NYK15") and one["side"] == "YES" and one["how"] == "take":
            one["worth"] = {"net": 0.02, "se": 0.01, "games": 40, "scope": "made up", "source": "made up"}
    p = R.plan(s, g)
    held = p["stories"]["NYK runs away"]["set"]
    assert held and any(b["state"] == "backed" for b in held)


def test_what_a_record_says():
    base = {"arm": "RIDE", "how": "take", "edge": None, "fills": None}
    rec = lambda net, games: {"net": net, "se": 0.01, "games": games, "scope": "x"}  # noqa: E731
    assert R.evidence({**base, "worth": rec(0.02, 40)})[0] == "backed"
    assert R.evidence({**base, "worth": rec(0.02, 9)})[0] == "open" and R.evidence({**base, "worth": rec(-0.02, 9)})[0] == "open"
    assert R.evidence({**base, "worth": rec(-0.02, 40)})[0] == "loses"
    waits = {**base, "how": "rest@0.4", "worth": rec(0.02, 40)}
    assert R.evidence(waits)[0] == "open"
    assert R.evidence({**waits, "fills": {"orders": 5, "filled": 2, "median_s": 1, "scope": "x"}})[0] == "backed"


def places(s):
    return {(one["ticker"], one["arm"], one["side"], one["how"], one["view"] if one["arm"] == "MODEL_FADE" else "-")
            for one in s if one["route"]["order"] is not None}


def test_without_our_price_only_the_model_arms_own_strings_leave_the_order():
    g = draws()
    priced = strings(g)
    bare = strings(g, [(row, {**d, "our_p": None}) for row, d in board(g)])
    gone = places(priced) - places(bare)
    assert gone and {(arm, view) for _, arm, _, _, view in gone} == {("MODEL_FADE", "our game")}
    assert not places(bare) - places(priced)


def test_every_string_that_can_act_has_its_own_place():
    g = draws()
    s = strings(g)
    got = sorted(one["route"]["order"] for one in s if one["can"])
    assert got == list(range(1, len(got) + 1))
    assert all(one["route"]["why"] for one in s)


def test_no_record_and_no_price_is_still_routed():
    g = draws()
    s = strings(g, [(row, {**d, "our_p": None}) for row, d in board(g)])
    p = R.plan(s, g)
    assert p["route"] and all(b["state"] == "open" for b in p["route"]) and not p["no_bet"]["chosen"] and p["price_alone"] == 0


def test_no_bet_is_taken_when_every_record_loses_and_the_strings_keep_their_places():
    g = draws()
    s = strings(g)
    for one in s:
        one["worth"] = {"net": -0.02, "se": 0.01, "games": 40, "scope": "made up", "source": "made up"}
    p = R.plan(s, g)
    assert p["route"] == [] and p["no_bet"]["chosen"] and p["no_bet"]["at"] == 1
    R.annotate(s, p)
    assert all(one["route"]["order"] for one in s if one["can"])


def test_an_unmeasured_player_pair_stays_and_shares_one_slice():
    rng = np.random.default_rng(1)
    g = draws({("home", "JBRUNSON", "rebounds"): rng.poisson(6, 4000).astype(float),
               ("away", "JTATUM", "rebounds"): rng.poisson(6, 4000).astype(float)})
    given = [quote("KXNBAREB", "-NYKJBRUNSON11-8", .2, .21, .35), quote("KXNBAREB", "-BOSJTATUM0-8", .2, .21, .35)]
    found = R.bets([s for s in strings(g, given) if s["arm"] == "MODEL_FADE" and s["how"] == "take"], g)[0]
    one, two = found[:2]
    assert one["leg"].player != two["leg"].player and one["wins"] is not None and two["wins"] is not None
    phi, why, link = R.together(one, two)
    assert why is None and link == R.UNKNOWN
    other = {**one, "key": ("third", "YES", "take")}
    link = lambda a, b: (0.0, None, "draws") if "third" in (a["key"][0], b["key"][0]) else R.together(a, b)  # noqa: E731
    got = R.sizes({"route": [one, two, other], "link": link})
    assert [got[b["key"]]["flat_usd"] for b in (one, two, other)] == [R.UNIT_USD / 4, R.UNIT_USD / 4, R.UNIT_USD / 2]


def made_up(name, wins, state, has_record=False):
    return {"key": (name, "YES", "take"), "wins": wins, "cost": float(wins.mean()) + 0.02, "toll": 0.04, "edge": None, "state": state,
            "has_record": has_record, "win": float(wins.mean())}


def unlinked(a, b):
    return 0.0, None, "draws"


def test_our_price_does_not_shut_out_the_string_that_says_the_story():
    mask = np.arange(1000) < 400
    loose = (np.arange(1000) >= 100) & (np.arange(1000) < 500)  # keeps 0.58: enough to pass, far short of the best
    got = R.choose([made_up("loose", loose, "view"), made_up("says_it", mask.copy(), "open")], mask, unlinked)
    assert [b["key"][0] for b in got["set"]] == ["says_it"]


def test_a_set_of_our_price_alone_is_refused_where_another_string_has_a_record():
    mask = np.arange(1000) < 400
    lost = made_up("lost", (np.arange(1000) >= 500) & (np.arange(1000) < 700), "loses", has_record=True)
    got = R.choose([made_up("ours", mask.copy(), "view"), lost], mask, unlinked)
    assert got["set"] == [] and "only our price" in got["why_none"]


def test_a_story_the_draws_cannot_tell_starts_from_the_ladder():
    g = draws()
    s = strings(g)
    p = R.plan(s, None, "nba")
    st = p["stories"]["NYK runs away"]
    assert st["from"] == "the market's ladder" and st["set"] and p["route"]
    by = {b["key"]: b for b in st["tellers"]}
    far = by[(f"KXNBASPREAD-{GAME}-NYK15", "YES", "take")]
    mids = R._mids(s)
    assert far["inside"] == min(mids[far["key"][0]] / mids[f"KXNBASPREAD-{GAME}-NYK12"], 1.0) and far["out"]["NYK runs away"] == 0.0


def test_news_opens_a_story_and_lists_the_strings_it_names():
    g = draws()
    t = f"KXNBATOTAL-{GAME}-236"
    p = R.plan(strings(g), g, news=[{"text": "a starter is out", "tickers": [t]}])
    st = p["stories"]["news: a starter is out"]
    assert st["chance"] is None and {b["key"][0] for b in st["tellers"]} == {t}


def test_one_bet_from_two_stories_keeps_the_cheaper_toll(monkeypatch):
    g = draws()
    s = strings(g)
    real = R.choose
    picks = iter([f"KXNBASPREAD-{GAME}-NYK11", f"KXNBASPREAD-{GAME}-NYK12"])

    def one_each(tellers, mask, link):
        want = next(picks, None)
        got = [b for b in tellers if b["key"] == (want, "YES", "take")]
        return {**real([], mask, link), "set": got}

    monkeypatch.setattr(R, "stories", lambda *a: {name: {"what": "", "mask": (g.home - g.away) >= n, "chance": c, "market_total": False}
                                                   for name, n, c in (("first", 12, 0.9), ("second", 11, 0.8))})
    monkeypatch.setattr(R, "choose", one_each)
    monkeypatch.setattr(R, "ladder_stories", lambda *a: {})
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


def test_without_draws_every_string_is_still_ordered():
    s = strings(draws())
    R.apply(s, {"sport": "NBA"})
    assert all(one["route"]["order"] for one in s if one["can"])
