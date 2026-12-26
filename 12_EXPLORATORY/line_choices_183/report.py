"""W183.2 report: the nudge, the arms old and new, one game a sport. Reads rows.csv.gz and the three choices files. Decides nothing.

Run from this folder: ``PYTHONPATH=../../src python3 report.py`` -> report.json and printed tables."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.decision_trees import shadow_route as SR

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
CHOICES = {s: json.loads((SR_DIR / f"{s.lower()}_lines.json").read_text()) for SR_DIR in [Path(OM.__file__).resolve().parent / "choices"] for s in ("NBA", "NFL", "NHL")}


def answers(x, shift=0.0):
    def v(a):
        return None if pd.isna(a) else float(a)
    gap = v(x.gap)
    return {"price": x.mid, "spread": x.spread, "move": v(x.move), "hours": x.hours, "gap": None if gap is None else gap + shift,
            "gap_se": v(x.gap_se), "ladder_gap": v(x.ladder_gap)}


def new(x, shift=0.0):
    return OM.choose(CHOICES[x.sport], x.market, x.band, answers(x, shift))


def old(x):
    SR._SEEN.clear()
    r = SR.route_row(dict(sport=x.sport, market_type=x.market.upper(), band=x.band, market_ticker=x.ticker, event_ticker=x.ticker.rsplit("-", 1)[0],
                          yes_bid=float(x.bid), yes_ask=float(x.ask), half_spread=(x.ask - x.bid) / 2, p_yes=None,
                          horizon_hours_to_start=float(x.hours)), x.ticker.split("-")[0],
                     prev_mid=None if pd.isna(x.move) else x.mid - float(x.move), ledger_path="/nonexistent")
    return f"{r.get('arm')}:{r.get('side') or 'none'}"


def main():
    d = pd.read_csv(HERE / "rows.csv.gz", dtype={"game": str})
    out = {}
    # the nudge: 200 real priced rows, spread evenly over sport x market; our price moved three points each way
    priced = d[d.gap.notna()]
    cells = priced.groupby(["sport", "market"])
    sample = cells.sample(n=int(np.ceil(200 / cells.ngroups)), random_state=183).sample(n=200, random_state=183)
    nudge = {}
    for x in sample.itertuples():
        a, k = new(x), f"{x.sport} {x.market}"
        n = nudge.setdefault(k, Counter())
        n["rows"] += 1
        for name, s in (("up", 0.03), ("down", -0.03)):
            b = new(x, s)
            n[f"leaf_changed_{name}"] += int(a["leaf"] != b["leaf"])
            n[f"choice_changed_{name}"] += int(a["pick"] != b["pick"])
    out["nudge"] = nudge
    # leaves that ask about our price, and cells whose PICK answers to it
    leaves = [(s, c, leaf) for s, doc in CHOICES.items() for c, v in doc["cells"].items() for leaf in v["leaves"]]
    by_cell = {}
    for s, c, leaf in leaves:
        by_cell.setdefault(c, {}).setdefault("gap" in leaf["when"], set()).add(leaf["pick"])
    out["cells"] = len(by_cell)
    out["cells_borrowed"] = sorted(c for doc in CHOICES.values() for c, v in doc["cells"].items() if v.get("borrowed"))
    out["leaves"] = len(leaves)
    out["leaves_asking_our_price"] = sum("gap" in leaf["when"] for _, _, leaf in leaves)
    out["cells_whose_pick_answers_to_our_price"] = sum(len(set().union(*g.values())) > 1 for g in by_cell.values())
    out["picks"] = Counter(leaf["pick"] for _, _, leaf in leaves)
    d["old"] = [old(x) for x in d.itertuples()]
    d["new"] = [(new(x) or {}).get("pick") for x in d.itertuples()]
    out["arms_old"] = {s: dict(Counter(a.split(":")[0] if not a.endswith(":none") else "NO_SIDE" for a in g.old)) for s, g in d.groupby("sport")}
    out["arms_new"] = {s: dict(Counter(g.new)) for s, g in d.groupby("sport")}
    # one game a sport, every line, at T3: the one with the most lines, first by name
    games = {}
    for s, g in d[d.band == "T3"].groupby("sport"):
        size = g.groupby("game").size()
        gid = sorted(size[size == size.max()].index)[0]
        games[s] = [dict(ticker=x.ticker, mid=round(x.mid, 3), our_gap=None if pd.isna(x.gap) else round(x.gap, 3),
                         lines_gap=None if pd.isna(x.ladder_gap) else round(x.ladder_gap, 3), old=x.old, new=x.new, leaf=new(x)["leaf"], y=int(x.y))
                    for x in g[g.game == gid].sort_values("ticker").itertuples()]
    out["one_game"] = games
    safe_out(HERE / "report.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "one_game"}, sort_keys=True))
    for s, rows in games.items():
        print(s, len(rows), "lines")
        print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
