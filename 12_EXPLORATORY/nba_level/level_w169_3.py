"""W169.3: fit the NBA level correction on earlier game dates, score it on later ones (engine without vs with vs mid), and re-score the four game
families under 167.4's rule on the later dates.

usage: level_w169_3.py --inputs <tree with exp_output/NBA_EVENTS and data/raw/nba_props> --rows <rows_nba.jsonl> --coverage <coverage_nba_nfl.json>
                       --archive <PRICE_ARCHIVE> --settled <dir> [<dir> ...] --cache <prop_rows.jsonl>
Writes level_w169_3.json here and adds the key ``w169_3_level_rescore`` to board_anchor/result_w167_4_nba.json (the stored 167.4 tables are not touched).
Population: 167.4's NBA games 2026-10-28 .. 12-20; spread rows from 12-14 stay sealed (H-POOLED-1). No fee, spread or fill is applied."""
from __future__ import annotations

import argparse, json, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import box_sources as BS, game_routes as GR, legs as L, price as PX, producers as PR  # noqa: E402
from prediction_market_bot.nba_engine import level_correction as LC  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

SERIES = ("KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT")
MONTHS = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
TIGHT = 0.10
MAX_AGE = timedelta(hours=6)


def day_of(suffix):
    return f"20{suffix[:2]}-{MONTHS[suffix[2:5]]:02d}-{suffix[5:7]}"


def ts(s):
    t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def settled(dirs):
    out = {}
    for d in dirs:
        for s in SERIES:
            f = Path(d) / f"{s}.json"
            if f.exists():
                for k, v in json.loads(f.read_text()).items():     # two cache shapes: {"result": ..} and [result, value, status]
                    r = v.get("result") if isinstance(v, dict) else (v[0] if v else None)
                    if r in ("yes", "no"):
                        out[k] = r
    return out


def quotes(archive, decisions):
    best = {}
    for f in io_jsonl.glob_files(str(Path(archive) / "prices_2026-1*")):
        for line in io_jsonl.iter_lines(f):
            if "KXNBA" not in line:
                continue
            d = json.loads(line)
            if d.get("series_ticker") not in SERIES:
                continue
            dec = decisions.get(d["ticker"].split("-")[1])
            if dec is None:
                continue
            t = ts(d["run_ts"])
            if dec - MAX_AGE <= t <= dec and (d["ticker"] not in best or t > best[d["ticker"]][0]):
                best[d["ticker"]] = (t, d.get("yes_bid"), d.get("yes_ask"))
    out = {}
    for tk, (_, b, a) in best.items():
        if b is None or a is None:
            continue
        b, a = float(b), float(a)
        if a > 1.0:
            b, a = b / 100, a / 100
        if 0 < b <= a < 1:
            out[tk] = (b, a)
    return out


def prop_rows(a, games):
    cache = safe_out(a.cache)  # must lie inside 12_EXPLORATORY/
    if cache.exists():
        return [json.loads(l) for l in cache.read_text().splitlines()]
    res = settled(a.settled)
    px = quotes(a.archive, {g["suffix"]: ts(g["decision"]) for g in games})
    by_game = defaultdict(list)
    for tk in px:
        if tk in res:
            by_game[tk.split("-")[1]].append(tk)
    root = Path(a.inputs)
    src = BS.NbaBoxSource(str(root / "exp_output/NBA_EVENTS/raw"), str(root / "data/raw/nba_props"), str(root / "exp_output/NBA_EVENTS/current"))
    rows, skips = [], defaultdict(int)
    for g in games:
        try:
            gd = PR.produce(PR.parse_game("nba", g["suffix"], PR.utc(g["tip"])), g["decision"], source=src)
        except PR.ProducerSkip as e:
            skips[getattr(e, "reason", None) or str(e)] += 1
            continue
        for tk in sorted(by_game.get(g["suffix"], ())):
            leg = L.parse_ticker(tk)
            r = PX.price_leg(gd, leg)
            if r["p"] is None:
                skips["leg:" + str(r["reason"])] += 1
                continue
            b, ask = px[tk]
            rows.append(dict(game=g["suffix"], key=leg.stat, ticker=tk, y=1.0 if res[tk] == "yes" else 0.0, raw=r["p"], mid=(b + ask) / 2,
                             tight=ask - b <= TIGHT))
    print("prop skips", dict(skips), flush=True)
    cache.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return rows


def offset(rows, col):
    """The log-odds constant that maximises likelihood: mean shifted price = observed yes rate."""
    want = sum(r["y"] for r in rows)
    lo, hi = -3.0, 3.0
    for _ in range(60):
        c = (lo + hi) / 2
        lo, hi = (c, hi) if sum(LC.shift(r[col], c) for r in rows) < want else (lo, c)
    return (lo + hi) / 2


def ll(p, y):
    import math
    p = min(max(p, LC.CLIP), 1 - LC.CLIP)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def diff(rows, x, z):
    by = defaultdict(list)
    for r in rows:
        by[r["game"]].append(ll(r[x], r["y"]) - ll(r[z], r["y"]))
    return [round(v, 5) for v in cluster_bootstrap(by, b=2000, alpha=0.10)]


def table(rows, cols, pairs):
    if not rows:
        return dict(n=0)
    o = dict(n=len(rows), games=len({r["game"] for r in rows}), yes_rate=round(sum(r["y"] for r in rows) / len(rows), 4))
    o["logloss"] = {c: round(sum(ll(r[c], r["y"]) for r in rows) / len(rows), 5) for c in cols}
    o["mean_p"] = {c: round(sum(r[c] for r in rows) / len(rows), 4) for c in cols}
    for x, z in pairs:
        o[f"{x}_minus_{z}"] = diff(rows, x, z)
    return o


def main():
    ap = argparse.ArgumentParser()
    for x in ("inputs", "rows", "coverage", "archive", "cache"):
        ap.add_argument("--" + x, required=True)
    ap.add_argument("--settled", nargs="+", required=True)
    a = ap.parse_args()
    games = [g for g in json.loads(Path(a.coverage).read_text())["games"] if g["sport"] == "nba"]
    early = lambda r: day_of(r["game"]) <= LC.FIT_THROUGH

    props = [r for r in prop_rows(a, games) if r["tight"]]
    fam = []
    for line in Path(a.rows).read_text().splitlines():
        for r in json.loads(line).get("rows") or []:
            fam.append(dict(r, key="moneyline" if r["kind"] == "ml" else r["kind"]))

    offs, out = {}, dict(fit_through=LC.FIT_THROUGH, props={}, games={})
    for key in ("points", "rebounds", "assists", "threes", "moneyline", "spread", "total", "team_total"):
        sel = props if key in ("points", "rebounds", "assists", "threes") else fam
        fit, test = [r for r in sel if r["key"] == key and early(r)], [r for r in sel if r["key"] == key and not early(r)]
        offs[key] = offset(fit, "raw")
        for r in test:
            r["level"] = LC.shift(r["raw"], offs[key])
        out["props" if sel is props else "games"][key] = dict(offset=round(offs[key], 4), fit_n=len(fit), fit_games=len({r["game"] for r in fit}),
                                                             test=table(test, ("raw", "level", "mid"), (("level", "raw"), ("level", "mid"), ("raw", "mid"))))
    out["props"]["all"] = dict(test=table([r for r in props if not early(r)], ("raw", "level", "mid"), (("level", "raw"), ("level", "mid"), ("raw", "mid"))))

    rescore = {}
    for key, kind in (("moneyline", "ml"), ("spread", "spread"), ("total", "total"), ("team_total", "team_total")):
        fit, test = [r for r in fam if r["key"] == key and early(r)], [r for r in fam if r["key"] == key and not early(r)]
        c = offset(fit, "anchored")
        for r in test:
            r["e"], r["g"], r["m"] = LC.shift(r["anchored"], c), r["anchored_standin"], r["mid"]
        t = table(test, ("e", "anchored", "g", "m"), (("e", "g"), ("e", "m"), ("g", "m"), ("e", "anchored")))
        route, status = GR.classify(t["e_minus_g"], t["e_minus_m"], t["g_minus_m"], t["games"])
        frozen = GR.ROUTES[("nba", key)]
        rescore[key] = dict(offset_on_anchored=round(c, 4), dates=f"after {LC.FIT_THROUGH} .. 2026-12-20", route=route, status=status,
                            frozen_route=frozen["route"], frozen_status=frozen["status"], **t)
    out["game_route_rescore"] = rescore
    safe_out(HERE / "level_w169_3.json").write_text(json.dumps(out, indent=1))
    res = HERE.parent / "board_anchor" / "result_w167_4_nba.json"
    d = json.loads(res.read_text())
    d["w169_3_level_rescore"] = rescore
    safe_out(res).write_text(json.dumps(d, indent=1))
    print("OFFSETS", json.dumps({k: round(v, 4) for k, v in offs.items()}))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
