"""GG-2084 (W161.5): does a Kalshi strike suffix N settle YES iff value >= N (titles: "N+", "over N-0.5") or value > N (forward_test.py)?

Method. Every settled market of ``strike_rule_fetch.py`` (games that closed before the GG-2075 floor 2026-11-06T01:03Z) is compared with a REALISED
value that does not come from its own ticker or title:
  * ``kalshi_ev``  : Kalshi's own ``expiration_value`` where it is a number AND (totals, team totals, player counts, period lines) it is the stat;
  * ``nflverse``   : public nflverse stats_player_week / schedules (NFL spread, team total, passing / receiving / rushing yards, passing TDs);
  * ``join``       : NHL spread margin = the two teams' ``KXNHLTEAMTOTAL`` expiration_values of the same event.
The decisive rows are the EQUALITY rows (value == N): ">= N" settles them YES, "> N" settles them NO. Per family: rows below / equal / above N by
result, the inferred rule, and the contradicting rows (any row that disagrees with the inferred rule is listed, not dropped).
Run: python3 -I strike_rule_check.py <settled_raw.json> <nflverse_dir> <out.json>
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

NFLV = {"JAC": "JAX", "WAS": "WAS", "LA": "LA", "LAR": "LA", "LV": "LV", "WSH": "WAS"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        m = re.search(r":\s*(-?\d+)\s", str(x or ""))      # MLB player rows: "Sal Frelick: 0 hits"
        return float(m[1]) if m else None


def strike(t):
    suf = t.split("-")[-1]
    if "TO" in suf or "PLUS" in suf or suf == "TIE":
        return None
    m = re.search(r"(\d+)$", suf)
    return float(m.group(1)) if m else None


def verdict(c):
    eq = {r: n for (rel, r), n in c.items() if rel == "=="}
    below_yes = sum(n for (rel, r), n in c.items() if rel == "<" and r == "yes")
    above_no = sum(n for (rel, r), n in c.items() if rel == ">" and r == "no")
    if not eq:
        return "no_equality_rows", below_yes + above_no
    y, n = eq.get("yes", 0), eq.get("no", 0)
    bad = below_yes + above_no
    if y and not n and not bad:
        return "gte", 0
    if n and not y and not bad:
        return "gt", 0
    return "mixed", bad + min(y, n)


def nfl_maps(d):
    games, players, gday = {}, defaultdict(dict), {}
    for r in csv.DictReader(open(f"{d}/games.csv")):
        if r["season"] == "2026" and r["home_score"] not in ("", "NA"):
            games[(r["gameday"], r["away_team"], r["home_team"])] = (float(r["away_score"]), float(r["home_score"]))
            gday[r["game_id"]] = r["gameday"]
    for r in csv.DictReader(open(f"{d}/ps.csv")):
        if r["season"] == "2026" and r["season_type"] == "REG":
            toks = [t for t in r["player_display_name"].upper().split() if t.strip(".") not in ("JR", "SR", "II", "III", "IV", "V")]
            if len(toks) >= 2:
                key = toks[0][0] + re.sub(r"[^A-Z]", "", "".join(toks[1:]))        # Kalshi: first initial + surname, suffix dropped
                players[(r["team"], key)][gday.get(r["game_id"], "")] = r
    return games, players


LEADER_ONLY = {"KXNFL1HSPREAD"}   # ev = the leading team's margin on every ladder of the event (trailing ladders are all NO, wrong sign)
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def ev_date(ev):
    m = re.match(r"^(\d{2})([A-Z]{3})(\d{2})", ev)
    return f"20{m[1]}-{MON[m[2]]:02d}-{m[3]}"


def main(raw, nfld, out):
    d = json.load(open(raw))
    games, players = nfl_maps(nfld)
    res = {"floor": d["floor"], "families": {}}
    # NHL team-total expiration values by (event, team) for the spread join
    nhl_tt = {}
    for m in d["series"].get("KXNHLTEAMTOTAL", {}).get("markets", []):
        mm = re.match(r"^KXNHLTEAMTOTAL-(\w+)-([A-Z]+?)(\d+)$", m["ticker"])
        if mm and num(m["expiration_value"]) is not None and m["result"] == "no":     # a NO market's ev is the FINAL value
            nhl_tt[(mm[1], mm[2])] = num(m["expiration_value"])

    def team_pts(ev, team):
        date = ev_date(ev)
        for (gd, a, h), (sa, sh) in games.items():
            if gd != date:
                continue
            ca, ch = (NFLV.get(a, a), NFLV.get(h, h))
            if team in (a, h, ca, ch):
                tm = NFLV.get(team, team)
                if tm in (a, ca) or team == a:
                    return sa, sh
                return sh, sa
        return None

    PSTAT = {"KXNFLPASSYDS": "passing_yards", "KXNFLRECYDS": "receiving_yards", "KXNFLRSHYDS": "rushing_yards", "KXNFLPASSTDS": "passing_tds",
             "KXNFLREC": "receptions", "KXNFLPASSCOMP": "completions", "KXNFLPASSATT": "attempts"}
    for s, v in d["series"].items():
        c, bad, ex, src = Counter(), [], {}, None   # ex: rel -> up to 3 real rows
        lad = defaultdict(bool)
        for m in v["markets"]:
            lad[(m["event_ticker"], re.sub(r"\d+$", "", m["ticker"].split("-")[-1]))] |= (m["result"] == "yes")
        for m in v["markets"]:
            N = strike(m["ticker"])
            if N is None:
                continue
            if s in LEADER_ONLY and not lad[(m["event_ticker"], re.sub(r"\d+$", "", m["ticker"].split("-")[-1]))]:
                continue                                              # the trailing team's ladder carries the leader's margin: sign differs
            ev = m["event_ticker"].split("-")[-1]
            val = None
            if s in ("KXNFLSPREAD", "KXNFLTEAMTOTAL"):
                mm = re.match(r"^KXNFL\w+-\w+-([A-Z]+?)(\d+)$", m["ticker"])
                tp = team_pts(ev, mm[1]) if mm else None
                if tp:
                    val = tp[0] - tp[1] if s == "KXNFLSPREAD" else tp[0]
                    src = "nflverse"
            elif s in PSTAT:
                mm = re.match(r"^KXNFL\w+-\w+-([A-Z]{2,3}?)([A-Z][A-Z\.\-']+?)\d{0,2}-\d+$", m["ticker"])
                if mm:
                    for tm in {mm[1], NFLV.get(mm[1], mm[1])}:
                        r = players.get((tm, mm[2]), {}).get(ev_date(ev))
                        if r is not None:
                            val, src = num(r[PSTAT[s]]) or 0.0, "nflverse"
                            break
            elif s == "KXNHLSPREAD":
                mm = re.match(r"^KXNHLSPREAD-(\w+)-([A-Z]+?)(\d+)$", m["ticker"])
                if mm:
                    away_home = re.match(r"^\d{2}[A-Z]{3}\d{2}([A-Z]+)$", mm[1])[1]
                    for k in range(1, len(away_home)):
                        a, h = away_home[:k], away_home[k:]
                        o = h if mm[2] == a else a if mm[2] == h else None
                        if o and (mm[1], mm[2]) in nhl_tt and (mm[1], o) in nhl_tt:
                            val, src = nhl_tt[(mm[1], mm[2])] - nhl_tt[(mm[1], o)], "join"
                            break
            else:
                val, src = num(m["expiration_value"]), "kalshi_ev"
            if val is None:
                continue
            rel = "<" if val < N else "==" if val == N else ">"
            c[(rel, m["result"])] += 1
            if len(ex.setdefault(rel, [])) < 3:                      # fixture rows for the tests: real tickers, realised value, settled result
                ex[rel].append({"ticker": m["ticker"], "value": val, "result": m["result"]})
            if (rel == "<" and m["result"] == "yes") or (rel == ">" and m["result"] == "no"):
                bad.append((m["ticker"], val, N, m["result"]))
        v_, nb = verdict(c) if c else ("no_realised_value", 0)
        res["families"][s] = dict(source=src, rows=sum(c.values()), counts={f"{a}|{b}": n for (a, b), n in sorted(c.items())}, rule=v_,
                                  equality_rows=sum(n for (a, _), n in c.items() if a == "=="), contradicting=bad[:10], n_contradicting=len(bad),
                                  examples=ex)
        print(f"{s:16s} src={src!s:9s} rows={sum(c.values()):5d} eq={res['families'][s]['equality_rows']:4d} rule={v_} contra={len(bad)}")
    # NBA win margin buckets: the realised margin of the named team = the ev of a NO market of that team's KXNBASPREAD ladder (a NO market's ev
    # is the FINAL value). Bucket "aTOb" is tested for both ends: yes iff a <= margin <= b (inclusive) vs a < margin < b / a <= margin < b.
    marg = {}
    for m in d["series"].get("KXNBASPREAD", {}).get("markets", []):
        mm = re.match(r"^KXNBASPREAD-(\w+)-([A-Z]{2,3}?)(\d+)$", m["ticker"])
        if mm and m["result"] == "no" and num(m["expiration_value"]) is not None:
            marg[(mm[1], mm[2])] = num(m["expiration_value"])
    wm = Counter()
    for m in d["series"].get("KXNBAWINMARGIN", {}).get("markets", []):
        mm = re.match(r"^KXNBAWINMARGIN-(\w+)-([A-Z]{2,3}?)(\d+)(?:TO(\d+)|PLUS)$", m["ticker"])
        if not mm or (mm[1], mm[2]) not in marg:
            continue
        x, lo, hi = marg[(mm[1], mm[2])], float(mm[3]), (float(mm[4]) if mm[4] else None)
        if hi is None:
            wm[("plus", "x==lo" if x == lo else "x>lo" if x > lo else "x<lo", m["result"])] += 1
        else:
            edge = "x==lo" if x == lo else "x==hi" if x == hi else "inside" if lo < x < hi else "outside"
            wm[("range", edge, m["result"])] += 1
    for m in d["series"].get("KXNFLWINMARGIN", {}).get("markets", []):
        mm = re.match(r"^KXNFLWINMARGIN-(\w+)-([A-Z]{2,3}?)(\d+)(?:TO(\d+)|PLUS)$", m["ticker"])
        tp = team_pts(mm[1], mm[2]) if mm else None
        if not tp:
            continue
        x, lo, hi = tp[0] - tp[1], float(mm[3]), (float(mm[4]) if mm[4] else None)
        if hi is None:
            wm[("nfl_plus", "x==lo" if x == lo else "x>lo" if x > lo else "x<lo", m["result"])] += 1
        else:
            edge = "x==lo" if x == lo else "x==hi" if x == hi else "inside" if lo < x < hi else "outside"
            wm[("nfl_range", edge, m["result"])] += 1
    res["winmargin_buckets"] = {"|".join(k): n for k, n in sorted(wm.items())}
    print("NBA win margin buckets:", res["winmargin_buckets"])
    safe_out(out).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
