#!/usr/bin/env python3
"""W159.2 -- NHL routing v2 DRAFT builder. Offline. Reads committed files only; writes two files in this folder.

Not wired: nothing here is read by the router (decision_trees/leaf_map.py MAP_VERSIONS is untouched), nothing runs on the box,
no forward row is read. Inputs are the recorded 12-05 LEAF-MAP-FWD looks (LEAF_MAP_FORWARD_LOOKS.json), the frozen v1 map
(leaf_map.json, whose `test` field is the W110.5 held-out backward table), the committed power note, and two committed counts-only
box reads. COMMON_RULES_W159 rule 3: transcribe, never recompute from forward rows.

  python3 -I 12_EXPLORATORY/nhl_routing_v2/build_draft.py            # write the draft map + leaf_table.md, print the summary
  python3 -I 12_EXPLORATORY/nhl_routing_v2/build_draft.py --check    # rebuild in memory, fail if the committed files differ

THE RULE (stated once; the table cites it by code; written after the 12-05 looks were recorded, so it is a draft, not a test):
  H   NHL_PUCK_LINE leaf: keeps its live arm (block instruction: H-POOLED-1's population, until Earl rules otherwise).
  N1  any other leaf whose live arm's recorded forward 90% interval lies entirely below 0: NO_BET.
  N2  any other leaf: NO_BET, because nothing recorded supports an arm there: the forward interval spans 0, no BH rejection, and no
      recorded look or committed backward table gives this family a routable arm with a lower bound above 0 that also held forward.
      (The one backward lead in these two families, NHL moneyline MOMENTUM +0.074 [+0.015, +0.133] over 59 games in results.json, was
      scored forward as FAM|NHL|NHL_MONEYLINE: +0.0032 [-0.0429, +0.0528], 159 games, hypothesis closed.)
  Leaves with no live arm in v1 (64 of 94 NHL keys) stay NO_BET and are not touched.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402  the only sanctioned write path for 12_EXPLORATORY scripts
LOOKS = REPO / "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"
V1 = REPO / "src/prediction_market_bot/decision_trees/leaf_map.json"
POWER = REPO / "12_EXPLORATORY/edge_location/power_ledger/look_notes/retro_route__LEAF_MAP_FORWARD_LOOKS_power.md"
RESULTS = REPO / "12_EXPLORATORY/retro_route/results.json"
EXTRA = REPO / "12_EXPLORATORY/retro_route/results_extra.json"
SPLITS = REPO / "src/prediction_market_bot/decision_trees/filter_splits.json"
FUNNEL = REPO / "04_EXECUTION/BOX_TASKS/results/20261208T103537Z_arm_funnel_read.md"
OUT_MAP = HERE / "nhl_routing_v2_draft_map.json"
OUT_TABLE = HERE / "leaf_table.md"
OUT_DOC = HERE / "NHL_ROUTING_V2_DRAFT.md"
MARK = ("<!-- LEAF_TABLE -->", "<!-- /LEAF_TABLE -->")

HOLD_FAMILY = "NHL_PUCK_LINE"
FAMILY_ORDER = ["NHL_GAME_TOTAL", "NHL_MONEYLINE", "NHL_PUCK_LINE"]
SERIES = {"NHL_GAME_TOTAL": "KXNHLTOTAL", "NHL_MONEYLINE": "KXNHLGAME", "NHL_PUCK_LINE": "KXNHLSPREAD"}
FUNNEL_FAMILY = {"total": "NHL_GAME_TOTAL", "moneyline": "NHL_MONEYLINE", "spread": "NHL_PUCK_LINE"}


def propose(family: str, live_arm: str, hi90: float, release_hold: bool = False):
    """(proposed arm, code). The only decision in this file."""
    if family == HOLD_FAMILY and not release_hold:
        return live_arm, "H"
    if hi90 < 0:
        return "NO_BET", "N1"
    return "NO_BET", "N2"


def load_power():
    """{leaf key with '|': (n, sd, detectable)} transcribed from the committed power note (NHL leaf rows)."""
    out = {}
    for line in POWER.read_text().splitlines():
        if not line.startswith("| L/NHL/"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split(" | ")]
        key = "|".join(c[0].split("/")[1:])   # "L/NHL/NHL_GAME_TOTAL/T1/4/na" -> "NHL|NHL_GAME_TOTAL|T1|4|na"
        out[key] = (int(c[2]), float(c[3]), float(c[6]))
    return out


def load_funnel():
    """{(family, arm): dict(sent, filled)} for NHL, as printed in the committed 12-08 10:35Z arm_funnel_read (counts only)."""
    pat = re.compile(r"^\s+NHL/(\w+)/(\w+)\s+rows\s+(\d+) g\s+(\d+) \| routed\s+(\d+) g\s+(\d+) \| sent\s+(\d+) g\s+(\d+)"
                     r" \(refused (\d+), would (\d+)\) \| filled\s+(\S+) g\s+(\S+) \| settled")
    out = {}
    for line in FUNNEL.read_text().splitlines():
        m = pat.match(line)
        if not m or m.group(1) not in FUNNEL_FAMILY or m.group(2) in ("NO_BET", "UNROUTED", "ERROR"):
            continue
        filled = m.group(11)
        out[(FUNNEL_FAMILY[m.group(1)], m.group(2))] = {
            "rows": int(m.group(3)), "sent": int(m.group(7)), "sent_games": int(m.group(8)),
            "filled": 0 if filled == "-" else int(filled)}
    return out


def build():
    looks = json.load(open(LOOKS))["looks"]
    v1 = json.load(open(V1), object_pairs_hook=OrderedDict)
    power = load_power()
    rows = []
    for key, rec in v1["leaves"].items():
        if not key.startswith("NHL|") or rec["arm"] == "NO_BET":
            continue
        _, family, tier, fbin, move = key.split("|")
        lk = looks["L|" + key]
        assert lk["arm"] == rec["arm"], (key, lk["arm"], rec["arm"])      # the look scored the live arm
        n, sd, det = power[key]
        assert n == lk["games_with_position"], key
        arm, code = propose(family, rec["arm"], lk["hi90"])
        rel, rcode = propose(family, rec["arm"], lk["hi90"], release_hold=True)
        rows.append(dict(key=key, family=family, leaf=f"{tier}/{fbin}/{move}", live=rec["arm"], look=lk, n=n, sd=sd, det=det,
                         test=rec.get("test"), proposed=arm, code=code, if_released=rel, released_code=rcode, bh=rec.get("bh", False)))
    order = {f: i for i, f in enumerate(FAMILY_ORDER)}
    rows.sort(key=lambda r: (order[r["family"]], r["leaf"]))
    # the merged draft map: v1 for every other key (byte-for-byte records), NHL overrides only where the arm changes
    doc = json.loads(json.dumps(v1), object_pairs_hook=OrderedDict)
    for r in rows:
        rec = doc["leaves"][r["key"]]
        rec["basis"] = r["code"]
        if r["proposed"] != r["live"]:
            rec["arm_v1"] = rec["arm"]
            rec["arm"] = r["proposed"]
    doc["version"] = "nhl_routing_v2_DRAFT"
    doc["draft"] = ("W159.2 DRAFT, NOT WIRED. v1 map with the NHL leaves re-routed (see NHL_ROUTING_V2_DRAFT.md). Every non-NHL leaf and "
                    "every NHL leaf not listed in `basis` is byte-identical to v1. Approval is Earl's after Look 3; wiring is the window's.")
    doc["note"] = v1["note"] + " | W159.2 draft: NHL overrides carry `basis` (H / N1 / N2) and `arm_v1`."
    return rows, doc, v1


def pct(x):
    return f"{x:+.4f}"


def table(rows):
    L = []
    for fam in FAMILY_ORDER:
        fr = [r for r in rows if r["family"] == fam]
        L.append(f"**{fam} ({len(fr)} live leaves)**\n")
        L.append("| Leaf (tier/bin/move) | Live arm | Forward n | Forward mean net | 90% interval | sd | Detectable | "
                 "Backward held-out (live arm) | Proposed | Code | If Earl releases the hold |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in fr:
            lk, t = r["look"], r["test"]
            back = "none" if not t else f"{t['test_mean']:+.3f} [{t['test_lo']:+.3f}, {t['test_hi']:+.3f}], {t['test_n_games']} g"
            held = r["code"] == "H"
            L.append(f"| {r['leaf']} | {r['live']} | {r['n']} | {pct(lk['mean'])} | [{pct(lk['lo90'])}, {pct(lk['hi90'])}] | {r['sd']:.3f} | "
                     f"{r['det']:.3f} | {back} | {'**' + r['proposed'] + '** (keeps arm)' if held else '**' + r['proposed'] + '**'} | "
                     f"{r['code']} | {(r['if_released'] + ' (' + r['released_code'] + ')') if held else 'n/a'} |")
        L.append("")
    return "\n".join(L)


def summary(rows, doc, v1):
    funnel = load_funnel()
    changed = [r for r in rows if r["proposed"] != r["live"]]
    held = [r for r in rows if r["code"] == "H"]
    by = defaultdict(list)
    for r in rows:
        by[r["family"]].append(r)
    # family x arm: which funnel lines the draft removes entirely (every leaf that can carry the arm in that family changes)
    stream = []
    for (fam, arm), f in sorted(funnel.items()):
        carriers = [r for r in by[fam] if r["live"] == arm]
        kept = [r for r in carriers if r["proposed"] == arm]
        if carriers and not kept:
            eff = "stops (every leaf carrying this arm in the family goes NO_BET)"
        elif carriers and kept:
            eff = "partly (needs the per-leaf count)"
        elif not carriers:
            eff = "no live leaf carries it in v1 (split-armed or unlabelled; needs the per-leaf count)"
        else:
            eff = "unchanged"
        if fam == HOLD_FAMILY and carriers and kept and len(kept) == len(carriers):
            eff = "unchanged (held)"
        stream.append((fam, arm, f, eff))
    splits = defaultdict(int)
    for s in json.load(open(SPLITS))["splits"]:
        if s["sport"] == "NHL" and s["kept"]:
            splits[s["series"]] += 1
    diff_keys = [k for k in v1["leaves"] if v1["leaves"][k]["arm"] != doc["leaves"][k]["arm"]]
    return changed, held, stream, dict(splits), diff_keys


def verify_load():
    """The draft map loads with the router's own LeafMap class and routes: a changed leaf says NO_BET, a held leaf keeps its arm.
    Reads the class only; MAP_VERSIONS is not touched and nothing is switched."""
    sys.path.insert(0, str(REPO / "src"))
    from prediction_market_bot.decision_trees.leaf_map import LeafMap
    m = LeafMap.load(str(OUT_MAP))
    v1 = LeafMap.load(str(V1))
    bad = []
    for k, rec in m.leaves.items():
        if rec["arm"] != v1.leaves[k]["arm"] and not k.startswith("NHL|"):
            bad.append(k)
    assert not bad, bad
    assert set(m.leaves) == set(v1.leaves)
    ex = {}
    for key in ("NHL|NHL_GAME_TOTAL|T2|2|flat", "NHL|NHL_PUCK_LINE|T3|4|flat"):
        sport, mt, band, fbin, move = key.split("|")
        mid = {"2": 0.40, "3": 0.60, "4": 0.85}[fbin]
        prev = {"flat": mid, "down": mid + 0.05, "up": mid - 0.05, "na": None}[move]
        row = m.row_for(sport, mt, band, mid, prev, ticker="KXNHL" + ("TOTAL" if "TOTAL" in mt else "SPREAD") + "-26DEC20X-1", yes_bid=mid - 0.01, yes_ask=mid + 0.01)
        row_v1 = v1.decide(row, 0.9)
        d = m.decide(row, 0.9)
        ex[key] = (m.leaf_id(row), row_v1.arm, d.arm, d.reason)
    return ex


def embed(doc_text: str, table_text: str) -> str:
    a, b = MARK
    i, j = doc_text.index(a) + len(a), doc_text.index(b)
    return doc_text[:i] + "\n\n" + table_text.strip() + "\n\n" + doc_text[j:]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    rows, doc, v1 = build()
    changed, held, stream, splits, diff_keys = summary(rows, doc, v1)
    map_text = json.dumps(doc, indent=1) + "\n"
    table_text = table(rows) + "\n"
    if a.check:
        ok = (OUT_MAP.read_text() == map_text and OUT_TABLE.read_text() == table_text
              and OUT_DOC.read_text() == embed(OUT_DOC.read_text(), table_text))
        print("check:", "OK (committed draft equals a rebuild)" if ok else "DIFFERS")
        return 0 if ok else 1
    safe_out(OUT_MAP).write_text(map_text)
    safe_out(OUT_TABLE).write_text(table_text)
    safe_out(OUT_DOC).write_text(embed(OUT_DOC.read_text(), table_text))
    print(f"NHL keys in v1: {sum(1 for k in v1['leaves'] if k.startswith('NHL|'))}; live arms: {len(rows)}; "
          f"changed to NO_BET: {len(changed)} (N1 {sum(r['code'] == 'N1' for r in rows)}, N2 {sum(r['code'] == 'N2' for r in rows)}); held: {len(held)}")
    for k, v in verify_load().items():
        print("load+route check:", k, "->", v)
    print("arm-changed keys vs v1 (all in NHL):", len(diff_keys), all(k.startswith("NHL|") for k in diff_keys))
    print("kept NHL filter splits by series:", splits)
    for fam, arm, f, eff in stream:
        print(f"  {fam:16s} {arm:11s} sent {f['sent']:4d} filled {f['filled']:2d}  -> {eff}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
