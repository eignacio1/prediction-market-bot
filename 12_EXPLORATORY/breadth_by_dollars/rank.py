"""W174.5 ranking: out/families.json -> ranking.csv (one row per Kalshi family, ordered by dollars traded a day).

Reads prices and volumes only. Fees from quant/money.py. Nothing here is tested against a result.

    python3 rank.py
"""
import collections
import csv
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))

sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import legs  # noqa: E402
from prediction_market_bot.c5_execution import market_type_registry as reg  # noqa: E402
from prediction_market_bot.quant import money  # noqa: E402

PLAYER_NHL = re.compile(r"^KXNHL(GOAL|AST|PTS|SAVE|SAVES)$")
# W172.1 RESULT, "Family totals (maker net per contract, judge)", cents; positive = takers paid makers.
W172_MAKER = {"KXNBATOTAL": "+1.7", "KXNBATEAMTOTAL": "+4.2", "KXNBAPTS": "+1.7", "KXNBAREB": "+2.7", "KXNBA3PT": "-6.7",
              "KXNHLTOTAL": "+0.6", "KXNHLTEAMTOTAL": "+1.6", "KXNHLGOAL": "-0.8", "KXNFLTOTAL": "-2.3", "KXNFLTEAMTOTAL": "+1.2",
              "KXNFLTD": "-6.1", "KXNBAGAME": "-9.8", "KXNFLGAME": "-13.5", "KXNHLGAME": "+7.8"}


def kind(series):
    s = re.sub(r"^KX(MVE)?(NBA|NFL|NHL|MLB)", "", series)
    if series.startswith("KXMVE"):
        return "combo"
    if re.search(r"^(GAME)$", s):
        return "winner"
    if re.search(r"(SPREAD|TOTAL|WINMARGIN)", s):
        return "game_line"
    if re.search(r"(PTS|REB|AST|3PT|PRA|YDS|TDS|REC$|ATT|COMP|INT$|TD$|GOAL|SAVE|HIT|HR|KS|TB|RBI|STL|BLK|2D|3D|SACK)", s):
        return "player_prop"
    return "other"


def buyer(series, price, pregame_share):
    """Measured words where W172.1 sampled the family; an inference, labelled, everywhere else."""
    if series in W172_MAKER:
        head = f"W172.1 maker net {W172_MAKER[series]}c/contract (judge; only NHL totals' small-print cells passed)"
        if series == "KXNHLTOTAL":
            head = "measured: bettors under $10 an order, mostly in game, mostly buying over (W172.1)"
        return head
    k = kind(series)
    if k == "combo":
        return "inferred: retail parlay buyer"
    if k == "player_prop":
        return "inferred: retail ticket on a named player" + (" (longshot)" if price and price < 0.25 else "")
    if pregame_share is not None and pregame_share < 0.3:
        return "inferred: in-game trader"
    return "inferred: mixed retail and market makers"


def priceable(series):
    if PLAYER_NHL.match(series):
        if series in ("KXNHLGOAL", "KXNHLAST", "KXNHLPTS", "KXNHLSAVE", "KXNHLSAVES"):
            return "yes, behind PM_NHL_PLAYER_DRAWS (OFF)", ""
    why = legs.missing_piece(series)
    if why is None or why.startswith("registered before") or why.startswith("already registered"):
        return "yes", ""
    if why == "no_rule":
        return "not classified", "no draw rule names this series"
    return "no", why


def cells_by_series():
    out = collections.defaultdict(collections.Counter)
    for (mt, _band), cell in reg.MARKET_TYPE_REGISTRY.items():
        try:
            s = reg.series_ticker_for(mt)
        except KeyError:
            s = "(no series) " + mt.value
        out[s][cell.status.value] += 1
    return out


def tape_rates(tape):
    """Dollars a day by series from random one-page slices: mean over windows of (dollars / seconds) x 86400."""
    yes, taker = collections.Counter(), collections.Counter()
    for w in tape:
        for s, (_n, _c, y, t) in w["agg"].items():
            yes[s] += y / w["span"]
            taker[s] += t / w["span"]
    n = max(len(tape), 1)
    return {s: (yes[s] / n * 86400, taker[s] / yes[s] if yes[s] else None) for s in yes}


def main():
    with open(os.path.join(HERE, "out", "families.json")) as fh:
        doc = json.load(fh)
    days = doc["days"]
    cells = cells_by_series()
    tape = tape_rates(doc["tape"])
    by_kind = collections.defaultdict(list)
    for f in doc["families"]:
        if "price_per_contract" in f:
            by_kind[kind(f["series"])].append(f["price_per_contract"])
    fallback = {k: statistics.median(v) for k, v in by_kind.items()}
    every = statistics.median([p for v in by_kind.values() for p in v])

    rows = []
    for f in doc["families"]:
        s = f["series"]
        price = f.get("price_per_contract")
        assumed = price is None
        p = price if price is not None else fallback.get(kind(s), every)
        game = f["game_contracts"] * p / days
        other = f["other_contracts_24h"] * p
        contracts = f["game_contracts"] / days + f["other_contracts_24h"]
        pre = f.get("pregame_dollar_share")
        can, why = priceable(s)
        c = cells.get(s, collections.Counter())
        rows.append(dict(
            series=s, league=f["league"], kind=kind(s), title=f["title"],
            dollars_per_day=round(game + other), contracts_per_day=round(contracts), price_per_contract=round(p, 3),
            price_assumed="yes" if assumed else "",
            pregame_dollars_per_day="" if pre is None else round(game * pre),
            ingame_dollars_per_day="" if pre is None else round(game * (1 - pre)),
            futures_dollars_24h=round(other),
            tape_dollars_per_day=round(tape.get(s, (0, None))[0]),
            taker_to_yes_dollars="" if tape.get(s, (0, None))[1] is None else round(tape[s][1], 2),
            games_in_window=f["game_events"], open_boards=f["open_events"], open_markets=f["open_markets"],
            open_two_sided=f["open_two_sided"],
            spread_pregame="" if "pregame_spread_median" not in f else round(f["pregame_spread_median"], 3),
            fee_multiplier=f.get("fee_multiplier"), fee_type=f.get("fee_type"),
            taker_fee_cents=round(100 * money.fee_rate(s, p, "taker"), 2),
            maker_fee_cents=round(100 * money.fee_rate(s, p, "maker"), 2),
            buyer=buyer(s, price, f.get("pregame_contract_share")), engine=can, engine_missing=why,
            exclusive="yes" if f["events_seen"] and f["exclusive_events"] > f["events_seen"] / 2 else "no",
            cells_registered=sum(c.values()), cells_not_built=c["not_implemented"],
            cells_logging=c["active"] + c["shadow"], truncated="yes" if f["truncated"] else ""))

    listed = {r["series"] for r in rows}
    for s, (dollars, ratio) in tape.items():
        if s.startswith("KXMVE") and s not in listed:
            c = cells.get(s, collections.Counter())
            rows.append(dict(series=s, league="combo", kind="combo", title="combo (from the trade tape)",
                             dollars_per_day=round(dollars), tape_dollars_per_day=round(dollars),
                             taker_to_yes_dollars=round(ratio, 2) if ratio else "", buyer=buyer(s, None, None),
                             engine="no", engine_missing="no combo pricer on the box; needs joint draws",
                             cells_registered=sum(c.values()), cells_not_built=c["not_implemented"],
                             cells_logging=c["active"] + c["shadow"]))
    rows.sort(key=lambda r: -r["dollars_per_day"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    cols = ["rank"] + [k for k in rows[0] if k != "rank"]
    for r in rows:
        cols += [k for k in r if k not in cols]
    with open(safe_out(os.path.join(HERE, "ranking.csv")), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, restval="")
        w.writeheader()
        w.writerows(rows)

    print("pulled", doc["pulled_at"], "calls", doc["calls_this_run"], "rows", len(rows))
    for r in rows[:45]:
        print(f"{r['rank']:>3} {r['series']:<30} ${r['dollars_per_day']:>12,} tape ${r.get('tape_dollars_per_day', 0):>12,} "
              f"pre {r.get('pregame_dollars_per_day', '')!s:>10} reg {r['cells_registered']}/{r['cells_not_built']} "
              f"{r['engine'][:3]} {r.get('spread_pregame', '')!s:>5} {'X' if r.get('exclusive') == 'yes' else ''}")
    print("-- cells by series (registered / not built / logging)")
    for s, c in sorted(cells.items()):
        print(s, sum(c.values()), c["not_implemented"], c["active"] + c["shadow"], dict(c))
    tot = collections.Counter()
    for r in rows:
        tot[r["league"], "listed" if r["cells_registered"] else "unlisted"] += r["dollars_per_day"]
    print(dict(tot))


if __name__ == "__main__":
    main()
