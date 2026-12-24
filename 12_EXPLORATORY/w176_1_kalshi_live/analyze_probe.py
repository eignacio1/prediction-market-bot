#!/usr/bin/env python3
"""W176.1 delay: from a probe file (live state and winner quotes, ~3 s apart) measure
  seen_lag  = our fetch time of the first state carrying a new play, minus that play's stamp;
  move_vs_seen = first fetch time the home/first winner mid moved >= 3c around a score change, minus first fetch showing the score.
Negative move_vs_seen means the price moved BEFORE the feed showed the score."""
import json
import statistics
import sys


def q(v, p):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(p * len(v)))], 1) if v else None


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
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
