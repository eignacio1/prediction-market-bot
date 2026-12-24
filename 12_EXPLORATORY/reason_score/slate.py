"""W177.2: one command turns a saved night into rows with score, arm and reasons in words, a card, and the orders the draft would send.

  PYTHONPATH=../../src python3 slate.py scores              writes oof_scores.csv.gz and fold_weights.json (each month weighed on earlier months)
  PYTHONPATH=../../src python3 slate.py replay              the draft rule over every out-of-sample night: orders and what they made
  PYTHONPATH=../../src python3 slate.py 2026-03-10          the night's card, 60 min before tip (--band H2|T1|T2|T3, --rows PATH for every row)

A replay. No result is read to build the card, and nothing is ordered.
"""
from __future__ import annotations

import argparse
import json
import math
import sys

import numpy as np
import pandas as pd

import facts as F
from _fence import safe_out
import fit as W
from prediction_market_bot.decision_trees import reasons as R
from prediction_market_bot.quant.money import fee_rate

SCORES = F.HERE / "oof_scores.csv.gz"
FOLDS = F.HERE / "fold_weights.json"
STAKE = 100.0


def scores() -> None:
    d = F.Slate().rows()
    X = np.array([W.vector(f) for f in d.facts])
    mid = ((d.bid + d.ask) / 2).to_numpy()
    off, y = np.log(mid / (1 - mid)), d.y.to_numpy(float)
    game, _ = d.game.factorize()
    sw = 1 / np.bincount(game)[game]
    month = d.date.str[:7].to_numpy()
    folds = {m: {n: round(float(v), 4) for n, v in zip(R.NAMES, W.fit(X[month < m], off[month < m], y[month < m], sw[month < m]))} for m in W.TEST}
    d["score"] = np.round(W.out_of_fold(X, off, y, sw, month), 5)
    d["yes"] = d.yes.fillna("")
    d.dropna(subset=["score"])[["date", "game", "family", "band", "ticker", "strike", "yes", "bid", "ask", "y", "score"]].to_csv(
        safe_out(SCORES), index=False, compression={"method": "gzip", "mtime": 0})
    safe_out(FOLDS).write_text(json.dumps(folds, indent=1) + "\n")


def weights_for(night: str) -> tuple:
    folds = json.loads(FOLDS.read_text()) if FOLDS.exists() else {}
    if night[:7] in folds:
        return folds[night[:7]], "weights learned on earlier months only"
    return dict(R.load_weights()), "weights learned on the whole season, this night included (in sample)"


def pick_words(r, side: str) -> str:
    g, t, line = r.facts, r.facts["yes"], r.strike
    match = f"{R.team_name(g['away'])} at {R.team_name(g['home'])}"
    if r.family == "total":
        return f"{'Over' if side == 'yes' else 'Under'} {line:g} points, {match}"
    other = g["away"] if t == g["home"] else g["home"]
    if r.family == "winner":
        return f"{R.team_name(t if side == 'yes' else other)} to win, {match}"
    if r.family == "teamtotal":
        return f"{R.team_name(t)} {'over' if side == 'yes' else 'under'} {line:g} points, {match}"
    return (f"{R.team_name(t)} to win by more than {line:g}" if side == "yes" else f"{R.team_name(other)} +{line:g}") + f", {match}"


def said(rows: list) -> list:
    """Each sentence once: two reasons can rest on the same fact (rest for the team and for the points)."""
    return list(dict.fromkeys(part for x in rows for part in x["words"].split("; ")))


def slate(night: str, band: str = "T3", weights=None) -> list:
    """One dict per row of that night: ticker, score, arm, reasons in words, and ``would`` (what the rule says if it were armed)."""
    d = F.Slate().rows(on=night)
    d = d[d.band == band]
    weights = weights or weights_for(night)[0]
    armed = R.armed()
    out = []
    for r in d.itertuples():
        rec = R.decide(r.facts, weights, r.series, armed=armed)
        would = rec.get("would") or ({"arm": rec["arm"], "side": rec["action"]} if rec["action"] else None)
        side = rec.get("lean") or "yes"
        price = r.ask if side == "yes" else 1 - r.bid
        out.append(dict(game=r.game, ticker=r.ticker, family=r.family, bid=r.bid, ask=r.ask, score=rec["score"], arm=rec["arm"],
                        why=rec["why"], side=side, would=would, price=round(price, 2),
                        pays=round(STAKE / (price + fee_rate(r.series, price))), pick=pick_words(r, side),
                        reasons_for=said(rec["for"]), reasons_against=said(rec["against"])))
    return out


def card(night: str, band: str, rows: list, note: str) -> str:
    best = {}
    for x in sorted(rows, key=lambda x: (-abs(x["score"]), x["ticker"])):
        best.setdefault(x["game"], x)
    orders = {}
    for x in sorted(rows, key=lambda x: (-abs(x["score"]), x["ticker"])):
        if x["would"]:
            orders.setdefault(x["game"], x)
    lines = [f"# NBA, {night}, {band}: the reason board (replay)", "",
             f"**Not a bet list.** This score failed its held-out test (W177.2), so every row's arm is NO_BET. {note[0].upper()}{note[1:]}.", "",
             f"One pick a game, strongest first. \"Pays\" is what ${STAKE:.0f} returns if it wins, after the fee. {len(rows)} rows, {len(best)} games.", ""]
    for i, x in enumerate(sorted(best.values(), key=lambda x: (-abs(x["score"]), x["ticker"])), 1):
        lines += [f"**{i}. {x['pick']}** at {x['price'] * 100:.0f}c, $100 pays ${x['pays']}",
                  f"- for: {'; '.join(x['reasons_for']) or 'nothing strong enough to name'}",
                  f"- against: {'; '.join(x['reasons_against']) or 'nothing'}", ""]
    lines += [f"## Orders the draft rule would have sent: {len(orders)} (none sent)", ""]
    for x in orders.values():
        lines.append(f"- {x['would']['arm']} {x['would']['side']} `{x['ticker']}` at {x['price'] * 100:.0f}c, flat $1: {'; '.join(x['reasons_for'])}")
    if not orders:
        lines.append("- none: no game had two kinds of reason agreeing and clearing the price plus fee.")
    return "\n".join(lines) + "\n"


def replay(band: str = "T3") -> dict:
    """The draft rule over every out-of-sample night: how often it would order, at what price, and what that made (secondary, not in SPEC)."""
    d = F.Slate().rows()
    d = d[(d.band == band) & d.date.str[:7].isin(W.TEST)]
    folds = json.loads(FOLDS.read_text())
    best = {}
    for r in d.itertuples():
        rec = R.decide(r.facts, folds[r.date[:7]], r.series)
        if rec["action"] and (r.game not in best or abs(rec["score"]) > best[r.game][0]):
            price = r.ask if rec["action"] == "yes" else 1 - r.bid
            won = r.y if rec["action"] == "yes" else 1 - r.y
            best[r.game] = (abs(rec["score"]), price, won - price - fee_rate(r.series, float(price)), rec["arm"])
    v = np.array([b[2] for b in best.values()])
    draws = v[np.random.default_rng(W.SEED).integers(0, len(v), (2000, len(v)))].mean(axis=1)
    out = dict(band=band, games_seen=int(d.game.nunique()), games_with_an_order=len(v), mean_price=round(float(np.mean([b[1] for b in best.values()])), 3),
               net_c=round(100 * float(v.mean()), 2), lo90=round(100 * float(np.quantile(draws, 0.05)), 2),
               hi90=round(100 * float(np.quantile(draws, 0.95)), 2), sd_c=round(100 * float(v.std(ddof=1)), 1),
               arms={a: sum(b[3] == a for b in best.values()) for a in ("RIDE", "FADE")})
    safe_out(F.HERE / "replay.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("night", help="YYYY-MM-DD, or 'scores', or 'replay'")
    ap.add_argument("--band", default="T3", choices=list(F.HOURS))
    ap.add_argument("--rows", help="write every row (score, arm, reasons) as JSON lines")
    ap.add_argument("--out", help="write the card to this file as well")
    a = ap.parse_args(argv)
    if a.night == "scores":
        return scores()
    if a.night == "replay":
        return print(json.dumps(replay(a.band), indent=1))
    weights, note = weights_for(a.night)
    rows = slate(a.night, a.band, weights)
    if not rows:
        sys.exit(f"no saved rows for {a.night}")
    if a.rows:
        safe_out(Path(a.rows).resolve()).write_text("".join(json.dumps(x) + "\n" for x in rows))
    text = card(a.night, a.band, rows, note)
    print(text)
    if a.out:
        safe_out(Path(a.out).resolve()).write_text(text)


if __name__ == "__main__":
    main()
