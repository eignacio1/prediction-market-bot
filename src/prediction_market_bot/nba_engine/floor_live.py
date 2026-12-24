"""W177.5: what tonight's floor looks like to the in-game recorder, from the feed payload and the lineup rows. Pure functions.

Players are keyed by ``norm_name``. A five is shown only when the feed gave one for the period being played (mid first quarter with no
entry yet: the listed opening five); otherwise the side is stale and its current-five part is zero. Fouls are counted from the foul
events. A team's usual rotation is learned from games the recorder has itself seen finish.
"""
from __future__ import annotations

from typing import Mapping, Optional

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
from prediction_market_bot.nba_engine import floor_path as F
from prediction_market_bot.nba_engine import floor_state as S

GONE_AFTER = 720           # a usual player not yet on the floor by this many game seconds is treated as not playing
MIN_GAMES, KEEP_GAMES = 3, 10


def history(payload: Mapping, home_id: str, away_id: str) -> tuple[dict, dict]:
    """({side: [(game_seconds, period, frozenset of keys)]} in time order, {key: name as the feed writes it}). Where the feed lists
    two rotation entries at one clock, the first listed (the newest) is kept; where it lists two lineup changes, the last."""
    source, rows = S.feed_floors(payload, home_id, away_id)
    out, names = {"home": [], "away": []}, {}
    for r in rows:
        t = S.game_seconds(r["period"], r["clock"])
        keys = []
        for n in r["names"]:
            keys.append(norm_name(n))
            names[keys[-1]] = n
        side = out[r["side"]]
        if side and side[-1][:2] == (t, r["period"]):
            if source != "rotations":
                side[-1] = (t, r["period"], frozenset(keys))
            continue
        side.append((t, r["period"], frozenset(keys)))
    return out, names


def five_now(side: list, elapsed: float, period: int, status: str, opening: list) -> tuple[Optional[frozenset], str]:
    """(the five on the floor, how it is known) or (None, why not)."""
    seen = [h for h in side if h[1] == period and h[0] <= elapsed + 0.5]
    if seen:
        five, how = seen[-1][2], "break" if status == "break" else "feed"
    elif period == 1 and status != "break" and len(set(opening)) == 5:
        five, how = frozenset(opening), "opening_list"
    else:
        return None, "five_stale"
    return (five, how) if len(five) == 5 else (None, "five_not_five")


def off_seconds(side: list, elapsed: float, opening: list) -> dict:
    """{key: game seconds since last on the floor}; a player never on is not listed."""
    past = [h for h in side if h[0] <= elapsed + 0.5]
    if not past:
        return {}
    spans = [(0.0, past[0][0], frozenset(opening) if len(set(opening)) == 5 else past[0][2])]
    spans += [(h[0], past[i + 1][0] if i + 1 < len(past) else elapsed, h[2]) for i, h in enumerate(past)]
    last: dict = {}
    for start, end, five in spans:
        for p in five:
            last[p] = max(last.get(p, 0.0), end if end > start else start)
    return {p: max(0.0, elapsed - t) for p, t in last.items()}


def fouls(payload: Mapping, known: set) -> tuple[dict, int]:
    """({key: personal fouls}, foul events that named no one player we know). Descriptions start with the player, written in full
    ("Paul Reed shooting foul") or as initial and surname ("C.White ...")."""
    short: dict = {}
    for k in known:
        first, _, rest = k.partition(" ")
        if rest:
            short.setdefault(f"{first[0]} {rest}", set()).add(k)
    counts, unmatched = {}, 0
    pbp = payload.get("pbp", payload)
    for period in pbp.get("periods", []):
        for e in period.get("events", []):
            kind = str(e.get("event_type", ""))
            if not kind.endswith("foul") or kind.startswith("technical"):
                continue
            text = norm_name(e.get("description", "")) + " "
            hit = {k for k in known if text.startswith(k + " ")}
            if not hit:
                hit = {k for s, ks in short.items() if text.startswith(s + " ") for k in ks}
            if len(hit) == 1:
                k = hit.pop()
                counts[k] = counts.get(k, 0) + 1
            else:
                unmatched += 1
    return counts, unmatched


def shares(side: list, opening: list) -> Optional[dict]:
    """A finished game's share of regulation per player, over the quarters the feed listed any five for (None under a half)."""
    secs, total = {}, 0.0
    for p in range(1, 5):
        rows = [h for h in side if h[1] == p]
        if not rows:
            continue
        start, end = (p - 1) * 720.0, p * 720.0
        first = frozenset(opening) if p == 1 and len(set(opening)) == 5 else rows[0][2]
        spans = [(start, rows[0][0], first)] + [(h[0], rows[i + 1][0] if i + 1 < len(rows) else end, h[2])
                                                for i, h in enumerate(rows)]
        for a, b, five in spans:
            for k in five:
                secs[k] = secs.get(k, 0.0) + max(0.0, b - a)
        total += 720.0
    return None if total < 1440 else {k: round(v / total, 4) for k, v in secs.items()}


def usual(games: list) -> dict:
    """Mean share over a team's last games ([{"gid", "shares"}]); empty until MIN_GAMES have been seen."""
    if len(games) < MIN_GAMES:
        return {}
    keys = {k for g in games for k in g["shares"]}
    return {k: sum(g["shares"].get(k, 0.0) for g in games) / len(games) for k in keys}


def side_state(lineups: Mapping, book: Mapping, values: Mapping, team: str, side: list, usual_shares: Mapping, games_seen: int,
               opening: list, listed_out: list, counted: Mapping, elapsed: float, period: int, status: str, fresh: bool = True) -> dict:
    """One side as ``floor_path.FloorPath`` needs it (now, rest, kind, period) plus what the row reports."""
    five, how = five_now(side, elapsed, period, status, opening) if fresh else (None, "feed_old")
    if five is not None and any(counted.get(k, 0) >= F.FOULED_OUT for k in five):
        five, how = None, "five_holds_fouled_out"
    off = off_seconds(side, elapsed, opening)
    out = set(listed_out)
    if off and elapsed >= GONE_AFTER:
        out |= {k for k in usual_shares if k not in off}
    scale = F.factors(lineups, usual_shares, counted, {k: off.get(k, elapsed) for k in usual_shares}, period)
    in_play = set(five or ()) | {k for k, s in usual_shares.items() if s > 0 and k not in out}
    ids = {k: S.resolve(book, k, team) for k in in_play}
    v = {k: values[i] for k, i in ids.items() if i is not None}
    now, rest = F.side_delta(v, usual_shares, None if five is None else list(five), out, scale)
    gone = sorted((out & set(usual_shares)) | {k for k, m in scale.items() if m == 0.0})
    return {"now": now, "rest": rest, "kind": "break" if status == "break" else "live", "period": period,
            "five": five, "how": how, "gone": gone, "cut": {k: round(m, 2) for k, m in scale.items() if 0.0 < m < 1.0},
            "unknown": sorted(k for k, i in ids.items() if i is None), "games_seen": games_seen}
