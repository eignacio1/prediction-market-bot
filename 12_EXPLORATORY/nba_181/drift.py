"""W181.1 step 5: why live player prices differ from the offline judge. The replay again with live handed one of the offline
judge's two extra reads at a time: (a) this season's listed positions (live has last season's), (b) the outs on the last report
before tip for who shares a missing star's volume (live has the report it had when it priced). Writes DRIFT.json.
Neither is a fix: (b) is not known four hours out. Run from the repo root: drift.py <NBA_EVENTS>."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay as RP  # noqa: E402

P = RP.P


def main(store: Path) -> None:
    S = RP.setup(store)
    R, norm = P.EP.R, P.EP.norm_name
    _shots, rbox, _sch, _codes = R.load(store)
    outs = R.pretip_outs(store)
    named = {pid: norm(n) for pid, n in zip(rbox.person_id, rbox.name)}
    game_of = {(q["ticker"]): str(S["rows"].game.iat[q["row"]]) for q in S["quotes"]}

    def run(positions: bool, late_outs: bool) -> dict:
        live = P.V2.NBAEnginePropsV2(S["raw"], S["tips"], S["feeds"], RP.CACHE / "parity_props.json", credit=dict(S["consts"]))
        d, moved = [], 0
        for q in S["quotes"]:
            pp = P.V2.parse_market_ticker(q["ticker"])
            if pp is None:
                continue
            as_of = S["tip_of"][str(q["game"]).lstrip("0")] - RP.timedelta(minutes=240)
            if positions:
                now = R.roles(rbox, pp["game_date"])
                live.credit["role"] = {**S["consts"].get("role", {}), **{named[p]: r for p, r in now.items() if p in named}}
                live._team.clear()
            if late_outs:
                live._team.clear()
                c = live.context(pp, as_of, live.joined(pp))
                if c is not None:
                    gone = outs.get(game_of[q["ticker"]], frozenset())
                    names = [c["shown"][n] for n in c["ros"]]
                    c["kept"] = [n for n in c["ros"] if n in c["trail"] and n not in c["star_ids"]
                                 and not R.listed_out(c["shown"][n], gone, names)]
            x = live.explain(q["ticker"], as_of)
            if x is None:
                continue
            i, s = q["row"], q["stat"]
            size = P.EP.V.size(S["r"][s]["v2"], S["rows"].sd_min.iat[i], S["rows"].min_if.iat[i])
            off = P.EP.V.at_least(float(S["rows"][f"v2_{s}"].iat[i]), size, int(q["strike"] + 0.5))
            d.append(abs(x["p_yes"] - off))
        d = np.array(d)
        return dict(priced=len(d), within_2c=round(float((d <= 0.02).mean()), 4), wider_than_2c=int((d > 0.02).sum()),
                    p95=round(float(np.quantile(d, 0.95)), 4), max=round(float(d.max()), 4))

    out = {"live as it runs": run(False, False), "with this season's positions": run(True, False),
           "with the last report's outs": run(False, True), "with both": run(True, True)}
    P.safe_out(HERE / "DRIFT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
