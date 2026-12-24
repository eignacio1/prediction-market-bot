#!/usr/bin/env python3
"""W176.1 delay: from a probe file (live state and winner quotes, ~3 s apart) measure
  seen_lag  = our fetch time of the first state carrying a new play, minus that play's stamp;
  move_vs_seen = first fetch time the home/first winner mid moved >= 3c around a score change, minus first fetch showing the score.
Negative move_vs_seen means the price moved BEFORE the feed showed the score."""
import bisect
import json
import statistics
import sys


def q(v, p):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(p * len(v)))], 1) if v else None


def pearson(pairs):
    x, y = zip(*pairs)
    mx, my = statistics.fmean(x), statistics.fmean(y)
    num = sum((a - mx) * (b - my) for a, b in pairs)
    return num / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5


def lag_scan(rows, step=5):
    """Correlate the winner mid's change over `step` seconds with the score margin's change, the price shifted by L
    seconds. The best L is where price and feed line up; negative L = the price moves first. Robust to many scores."""
    margin, mid = [], []
    for r in rows:
        d = ((r.get("state") or {}).get("live_data") or {}).get("details")
        if d and d.get("home_points") is not None:
            margin.append((r["t_state"], d["home_points"] - d["away_points"]))
        qs = sorted(r.get("quotes") or [], key=lambda x: x["ticker"])
        if qs:
            b, a = float(qs[0].get("yes_bid_dollars") or 0), float(qs[0].get("yes_ask_dollars") or 0)
            if 0 < b and a < 1:  # first ticker is the away team in the NBA / college probes: margin is flipped below
                mid.append((r["t_quote"], (a + b) / 2))
    if not margin or not mid:
        return None

    def at(series, ts, t):
        i = bisect.bisect_right(ts, t) - 1
        return series[i][1] if i >= 0 else None

    mt, qt = [t for t, _ in margin], [t for t, _ in mid]
    grid = [mt[0] + i * step for i in range(int((mt[-1] - mt[0]) // step))]
    res = {}
    for lag in range(-60, 31, step):
        pairs = []
        for t in grid:
            v = (at(margin, mt, t), at(margin, mt, t - step), at(mid, qt, t + lag), at(mid, qt, t - step + lag))
            if None not in v:
                pairs.append((-(v[0] - v[1]), v[2] - v[3]))
        if len(pairs) > 30 and len({a for a, _ in pairs}) > 1 and len({b for _, b in pairs}) > 1:
            res[lag] = round(pearson(pairs), 3)
    if not res:
        return None
    best = max(res, key=res.get)
    return {"best_lag_s": best, "best_corr": res[best], "corr_by_lag_s": res}


def main(path):
    rows = [json.loads(x) for x in open(path)]
    seen, lags, sources, mids, scores = set(), [], {}, [], []
    prev_score = None
    errors = 0
    for r in rows:
        d = ((r.get("state") or {}).get("live_data") or {}).get("details")
        quotes = r.get("quotes") or []
        if quotes:
            m = sorted(quotes, key=lambda x: x["ticker"])[0]
            b, a = float(m.get("yes_bid_dollars") or 0), float(m.get("yes_ask_dollars") or 0)
            if 0 < b and a < 1:
                mids.append((r["t_quote"], (a + b) / 2))
        if not d:
            errors += 1
            continue
        lp = d.get("last_play") or {}
        if isinstance(lp, str):  # NBA / txodds: the play is text; the only stamp is when Kalshi's event was created
            lp = {"occurence_ts": d.get("last_event_created_ts"), "occurence_ts_source": "last_event_created"}
        ts = lp.get("occurence_ts")
        if ts and ts not in seen:
            if seen:  # the first one seen may be old
                lags.append(r["t_state"] - ts)
                k = lp.get("occurence_ts_source") or "unstated"
                sources[k] = sources.get(k, 0) + 1
            seen.add(ts)
        score = (d.get("home_points"), d.get("away_points"))
        if prev_score is not None and score != prev_score:
            scores.append(r["t_state"])
        prev_score = score
    moves = []
    for t in scores:
        base = [m for u, m in mids if t - 120 <= u <= t - 60]
        if not base:
            continue
        first = next((u for u, m in mids if t - 60 < u <= t + 60 and abs(m - base[-1]) >= 0.03), None)
        if first is not None:
            moves.append(round(first - t, 1))
    out = {"polls": len(rows), "state_errors": errors, "minutes": round((rows[-1]["t_state"] - rows[0]["t_state"]) / 60, 1),
           "new_plays": len(lags), "stamp_sources": sources,
           "seen_lag_s": {"p50": q(lags, .5), "p90": q(lags, .9), "max": q(lags, 1.0), "min": q(lags, 0)},
           "score_changes": len(scores), "score_changes_with_3c_move": len(moves), "move_vs_seen_s": moves,
           "move_vs_seen_median_s": statistics.median(moves) if moves else None}
    out["lag_scan"] = lag_scan(rows)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
