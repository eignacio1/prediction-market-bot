"""W176.4 step 5: one real KXNBAPTS contract through the seven layers. Every value is read from a file or computed by the named
function; nothing is typed. The contract is picked by rule, not by result: in the price test's teammate-out rows, the tightest
quote at the decision minute. usage: PYTHONPATH=src python3 12_EXPLORATORY/nba_props_path/trace.py"""
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import price as PR
import share_table as S
from _fence import safe_out

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.decision_trees import props_context_data as D
from prediction_market_bot.quant.money import fee_k007

ESPN_KEYS = ["minutes", "fieldGoalsMade-fieldGoalsAttempted", "points", "rebounds", "assists",
             "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "freeThrowsMade-freeThrowsAttempted", "turnovers"]


def build_root(root: Path, meta: dict, slots: dict) -> None:
    """A box-shaped root from the event store (games before this one) and the cached official reports for the day."""
    box, sch = S.season_box(2026), PR.games_2026()
    tips, hdr = {}, {}
    for (day, home), g in sch.items():
        hdr[g["gid"]] = (home, g["away"])
    games = {}
    for gid, g in box[box["date"] < meta["date"]].groupby("game_id"):
        if gid not in hdr:
            continue
        players = []
        for team, rows in g.groupby("team_tricode"):
            ath = [{"athlete": {"displayName": r.name}, "didNotPlay": r.min <= 0,
                    "stats": [] if r.min <= 0 else [str(r.min), f"{r.field_goals_made}-{r.field_goals_attempted}", str(r.points),
                                                    str(r.rebounds_total), str(r.assists),
                                                    f"{r.three_pointers_made}-{r.three_pointers_attempted}",
                                                    f"{r.free_throws_made}-{r.free_throws_attempted}", str(r.turnovers)]}
                   for r in rows.itertuples()]
            players.append({"team": {"abbreviation": team}, "statistics": [{"keys": ESPN_KEYS, "athletes": ath}]})
        home, away = hdr[gid]
        pts = g.groupby("team_tricode")["points"].sum()
        games[gid] = {"date": str(g["date"].iloc[0]), "box": {"players": players},
                      "hdr": [f"{home}:home:{int(pts.get(home, 0))}", f"{away}:away:{int(pts.get(away, 0))}"]}
    tips[f"{meta['date']}|" + "|".join(sorted((meta["home"], meta["away"])))] = dt.datetime.fromtimestamp(
        meta["tip"], dt.timezone.utc).isoformat()
    raw = root / "data" / "raw"
    (raw / "nba_props").mkdir(parents=True)
    (raw / "nba_injury").mkdir()
    safe_out(raw / "nba_props" / "box.json").write_text(json.dumps(games))
    safe_out(raw / "nba_props" / "tips.json").write_text(json.dumps(tips))
    for key, snap in slots.items():
        safe_out(raw / "nba_injury" / f"inj_{meta['date']}_{key.replace(':', '')}.json").write_text(json.dumps(snap))
    (root / "qualitative_data").symlink_to(S.REPO / "qualitative_data")


def agreement(rows: list) -> dict:
    """Over every teammate-out row of the price test: what the hook itself says at the same minute."""
    sample = {g["gid"]: g for g in json.loads((PR.OUT / "sample.json").read_text())}
    got, roots = {}, {}
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        for x in (r for r in rows if r.get("group") == "out" and not r.get("miss")):
            meta = sample[x["gid"]]
            if x["gid"] not in roots:
                root = Path(tmp) / x["gid"]
                build_root(root, meta, json.loads((PR.INJ / f"{meta['date']}.json").read_text()))
                roots[x["gid"]] = D.context_fn(root, force=True)
            c = roots[x["gid"]](x["ticker"], dt.datetime.fromtimestamp(meta["S"] + 4200, dt.timezone.utc)) or {}
            key = "error_or_unknown" if c.get("mate_out") in (None, "unknown") else \
                f"key_out={c['mate_out'] == 'key_out'},star_out={c['star_out']}"
            got[key] = got.get(key, 0) + 1
    return got


def main() -> None:
    rows = [json.loads(x) for x in (HERE / "price_rows.jsonl").read_text().splitlines()]
    pick = min((x for x in rows if x.get("group") == "out" and not x.get("miss") and x.get("value") is not None),
               key=lambda x: (x["q2"][1] - x["q2"][0], x["ticker"]))
    meta = next(g for g in json.loads((PR.OUT / "sample.json").read_text()) if g["gid"] == pick["gid"])
    slots = json.loads((PR.INJ / f"{meta['date']}.json").read_text())
    decided = dt.datetime.fromtimestamp(meta["S"] + 4200, dt.timezone.utc)
    leg = L.parse_ticker(pick["ticker"])
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        build_root(Path(tmp), meta, slots)
        ctx = D.context_fn(Path(tmp), force=True)(pick["ticker"], decided)
    r = json.loads(S.TABLE.read_text())["points_r"]
    bid, ask = pick["q2"]
    p_table, p_c2 = PR.p_over(pick["mu_table"], pick["strike"], r), PR.p_over(pick["mu_c2"], pick["strike"], r)
    side = "yes" if p_table > (bid + ask) / 2 else "no"
    cost = ask if side == "yes" else 1 - bid
    out = {"ticker": pick["ticker"], "game_date": meta["date"], "decided_at_utc": decided.isoformat(),
           "news_slot_utc": dt.datetime.fromtimestamp(meta["S"], dt.timezone.utc).isoformat(),
           "leg": {k: getattr(leg, k) for k in ("team", "player", "stat", "line")},
           "1_price": {"mu_table": pick["mu_table"], "p_table": round(p_table, 4), "mu_c2": pick["mu_c2"], "p_c2": round(p_c2, 4),
                       "from": "price.predictions / price.p_over"},
           "2_market": {"yes_bid": bid, "yes_ask": ask, "from": "price.quote_at over cached Kalshi 1-minute candles"},
           "3_factors": dict(ctx, **{"from": "props_context_data.NbaContext.context"}),
           "4_arm": {"arm": ctx.get("arm", "no rule: not the teammate-out leaf"), "candidate_arms": ctx.get("candidate_arms"),
                     "table_side": side, "from": "props_context_data._no_bet"},
           "5_leaf_net": {"teammate_out_net_per_contract": json.loads((HERE / "results_price.json").read_text())["out"]["net"],
                          "from": "results_price.json (price.score): mean, 2.5%, 97.5%, by game"},
           "6_size": {"contracts": 0, "kelly_fraction": 0, "from": "arm NO_BET; CLAUDE.md Hard Rule 2"},
           "7_order_fill": {"order": None, "would_have_cost": round(cost + fee_k007(cost), 4), "from": "quant.money.fee_k007"},
           "hook_on_all_teammate_out_rows": agreement(rows),
           "settled": {"result": pick["result"], "yes_value": pick["value"], "from": "Kalshi market settlement_value (price.pull)"}}
    safe_out(HERE / "trace.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
