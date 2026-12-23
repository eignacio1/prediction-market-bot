#!/usr/bin/env python3
"""W139.4 (B-153): the data behind the botanical tree at the bottom of /visual.

One JSON-able document, built from small files only (no ledger, no log is read; the ledger-read allowlist does not grow):
  - the cell registry (code),
  - the newest BOX_TASKS result files: d6_read, silent_arms_read, capacity_read, fill_join_read, mem_sample_read,
  - decision_trees/leaf_map.json (the v1 router map, 365 leaves),
  - 04_EXECUTION/PROOF_CALENDAR.md, RUNTIME_REGISTRY.toml, ASSET_REGISTRY.toml, the gap log's GG-2033 entry,
  - HYPOTHESIS_DOCTRINE.md's registry (parsed by build_visual_dashboard_html.hypotheses()).

Mapping (operator 2026-12-03, W139.4): ROOTS = data sources, TRUNK = the seven D6 layers, LIMBS = sports, BRANCHES = market
types (families), TWIGS = bands, LEAVES = cells, FRUIT = a cell whose pre-registered test says it wins
(scripts/cell_display_state.py, the one definition of green). Green appears nowhere else.

Every number carries its source file and date: `sources` maps an id to {file, date, age_h}; nodes cite ids.
A source that is missing says so (`ok: false`) instead of drawing a blank or a guess.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = ROOT / "04_EXECUTION" / "BOX_TASKS" / "results"

SPORT_ORDER = ("NFL", "NBA", "MULTI", "NHL", "MLB")
SPORT_LABEL = {"NFL": "NFL", "NBA": "NBA", "NHL": "NHL", "MLB": "MLB", "MULTI": "Combos"}
LAYER_NAMES = ["1 model p", "2 market state", "3 factor filters", "4 tree arm", "5 held-out net", "6 sizing", "7 fills"]
# registry status -> tree display state. `not_implemented` is a bud (registered, not built).
DISPLAY = {"shadow": "logging", "active": "active", "blocked": "blocked", "dark": "dark", "not_implemented": "bud",
           "ruled_out": "dark"}

# Which silent_arms lines feed which cells (name regex, sport, market-type prefixes, band prefix or None).
# A cell is `silent` only when every arm that feeds it is silent; `degraded` when some are (the leaf says which).
ARM_RULES = [
    (r"NBA player (props|points)", "NBA", ("NBA_PLAYER_",), None),
    (r"NBA combo", "NBA", ("NBA_SAME_GAME_COMBO",), None),
    (r"NBA (engine|regular-season|preseason)", "NBA", ("NBA_GAME_TOTAL", "NBA_MONEYLINE", "NBA_SPREAD", "NBA_TEAM_TOTAL"), None),
    (r"^NHL in-play", "NHL", ("NHL_",), "T4NHL"),
    (r"^NHL shadow", "NHL", ("NHL_GAME_TOTAL", "NHL_MONEYLINE", "NHL_PUCK_LINE"), None),
    (r"^NFL passing-yards", "NFL", ("NFL_PLAYER_PASS_YDS",), None),
    (r"^NFL (shadow|QB)", "NFL", ("NFL_GAME_TOTAL", "NFL_MONEYLINE", "NFL_SPREAD", "NFL_TEAM_TOTAL"), None),
    (r"^MLB game-market", "MLB", ("MLB_GAME_TOTAL", "MLB_MONEYLINE", "MLB_RUN_LINE", "MLB_TEAM_TOTAL", "MLB_PARTIAL_GAME"), None),
]

# Data sources. `rt` = substrings of RUNTIME_REGISTRY keys / writes that deliver it; `feeds` = limbs it feeds.
ROOT_SPECS = [
    {"key": "kalshi", "label": "Kalshi markets & depth", "feeds": ["NFL", "NBA", "NHL", "MLB", "MULTI"],
     "rt": ["archive_market_prices", "thin_market_depth_capture", "run_ride_board"], "evidence": r"^(Ride/fade board|Arm orders)"},
    {"key": "nba_store", "label": "NBA event store & box scores", "feeds": ["NBA", "MULTI"],
     "rt": ["nba_backfill", "nba_player_box_backfill", "NBA_EVENTS"], "evidence": r"^nba_player_box_"},
    {"key": "nba_lineups", "label": "NBA lineups & injuries", "feeds": ["NBA"], "rt": ["nba_lineup_window_capture", "nba_ir_relay"]},
    {"key": "nhl_store", "label": "NHL event store", "feeds": ["NHL"], "rt": ["run_nhl_event_store_refresh"]},
    {"key": "nhl_goalies", "label": "NHL goalie confirmations", "feeds": ["NHL"], "rt": ["nhl_goalie_probe"]},
    {"key": "nfl_store", "label": "NFL event store & injuries", "feeds": ["NFL"],
     "rt": ["nfl_event_store", "source_capture_nfl", "nfl_injury_snapshot"]},
    {"key": "mlb_data", "label": "MLB features & games cache", "feeds": ["MLB"],
     "rt": ["mlb_features_sync", "mlb_games_cache_sync", "run_mlb_pregame_shadow"], "idle_sport": "MLB"},
    {"key": "pam", "label": "PAM (player attribute matrix)", "feeds": ["NFL", "NBA", "NHL"], "asset_kinds": ["pam", "pam_table"]},
    {"key": "muse", "label": "Muse archive", "feeds": [], "asset_kinds": ["muse_group"], "dormant_until": "2026-12-07",
     "dormant_source": "04_EXECUTION/ACTIVE_QUEUE.md W139.4 block (operator 12-03)"},
    {"key": "espn", "label": "ESPN (tip-offs, scoreboards)", "feeds": ["NBA", "MULTI"], "gap": "GG-2033"},
]


# ---------------------------------------------------------------------------------------------- small readers
def _utc(s):
    try:
        return dt.datetime.strptime(s.strip().replace("+00:00", "Z"), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def _age_h(iso, now):
    d = _utc(iso) if iso else None
    return round((now - d).total_seconds() / 3600.0, 1) if d else None


def _result_files(results_dir, task):
    """Result files for one box task, newest last (names start with the UTC stamp)."""
    return sorted(pathlib.Path(results_dir).glob("*_" + task + ".md"))


def _fenced(text):
    parts = text.split("```")
    return parts[1].strip("\n") if len(parts) >= 3 else ""


def _ran(text):
    m = re.search(r"^- ran: (\S+)", text, re.M)
    return m.group(1) if m else None


def _newest(results_dir, task, parse):
    """(parsed, file name, ran-utc) of the newest result file for `task` that `parse` accepts; (None, None, None) if none."""
    for f in reversed(_result_files(results_dir, task)):
        try:
            text = f.read_text()
            got = parse(text)
        except Exception:
            continue
        if got is not None:
            return got, f.name, _ran(text)
    return None, None, None


def _parse_json_body(text):
    body = _fenced(text)
    try:
        return json.loads(body)
    except ValueError:
        for line in body.splitlines():
            if line.startswith("{"):
                return json.loads(line)
    return None


def _parse_d6(text):
    j = _parse_json_body(text)
    return j if isinstance(j, dict) and "d6" in j and "unwired_cause" in j else None


def _parse_capacity(text):
    j = _parse_json_body(text)
    return j if isinstance(j, dict) and isinstance(j.get("fills"), dict) and "cells" in j["fills"] else None


def _parse_silent(text):
    rows = []
    for line in _fenced(text).splitlines():
        m = re.match(r"^\[(\w+)\s*\]\s+(.*)$", line)
        if not m:
            continue
        name, _, detail = m.group(2).partition(": ")
        name = m.group(2) if not detail else name
        rows.append({"state": m.group(1).upper(), "name": re.sub(r" is SILENT$", "", name).strip(), "detail": detail or m.group(2)})
    return rows or None


def _parse_fill_join(text):
    """GG-2065: every row of the fill join (ALL, sports, books, the earned-leaf TAKER row), through the one parser distance_to_optimum
    uses, so the two readers cannot drift. A taker row is nested under its sport as its own row, never added into the sport's numbers."""
    here = str(pathlib.Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import distance_to_optimum as dto
    r = dto.parse_fill_join(text)
    if r is None:
        return None

    def row(x):
        return {"placed": x["placed"], "filled": x["filled"], "e2_gross": "-" if x["E2_before_fees"] is None else str(x["E2_before_fees"]),
                "e2_net": "-" if x["E2_after_fees"] is None else str(x["E2_after_fees"]), "e2_n": x["E2_contracts"]}

    out = {"ALL": row(r["all"])}
    out.update({sport: row(x) for sport, x in r["sports"].items()})
    for x in r["taker"]:
        sport = x["book"].split()[0]
        out.setdefault(sport, {}).setdefault("taker", []).append(dict(row(x), name=x["book"]))
    if r["books"]:
        out["books"] = [dict(row(x), name=x["book"]) for x in r["books"]]
    return out


def _parse_mem(text):
    m = re.search(r"MIN MemAvailable (\d+) MB at (\S+ \S+)", text)
    u = re.search(r"samples under 250 MB: (\d+)", text)
    return {"min_mb": int(m.group(1)), "at": m.group(2), "under_250": int(u.group(1)) if u else None} if m else None


def _leaf_map(root):
    f = root / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def _proof_calendar(root):
    """{(market_type_name, band): row} from 04_EXECUTION/PROOF_CALENDAR.md, and its generated-from date."""
    f = root / "04_EXECUTION" / "PROOF_CALENDAR.md"
    try:
        text = f.read_text()
    except OSError:
        return None, None
    m = re.search(r"box read of (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)", text)
    rows = {}
    for line in text.splitlines():
        if not line.startswith("| ") or line.startswith("|---") or line.startswith("| Hypothesis"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 9:
            continue
        rows[c[0]] = {"id": c[0], "tests": c[1], "rows": c[2], "judged_n": c[4], "second_look": c[5], "projected": c[6],
                      "modal": c[7], "note": c[8]}
    return rows, (m.group(1) if m else None)


def _calendar_row(cal, mt, band):
    if not cal:
        return None
    suffix = "_" + mt + "_" + band
    hits = [r for k, r in cal.items() if k.endswith(suffix)]
    return hits[0] if len(hits) == 1 else None


def _toml(path):
    try:
        import tomllib  # type: ignore
    except ModuleNotFoundError:
        import tomli as tomllib  # type: ignore
    return tomllib.loads(path.read_text())


def _gap_status(root, gg):
    """(status word, title) of one gap-log entry, from its heading and the first Status line after it; (None, None) if absent."""
    f = root / "03_DECISIONS" / "GOVERNANCE_GAP_LOG.md"
    try:
        text = f.read_text()
    except OSError:
        return None, None
    m = re.search(r"^### " + re.escape(gg) + r"\b(.*)$", text, re.M)
    if not m:
        return None, None
    st = re.search(r"^\*\*Status:\*\* ([A-Z][A-Z \-]*?)(?: —| ·|$)", text[m.end():m.end() + 600], re.M)
    return (st.group(1).strip() if st else None), m.group(1).strip(" —")


# ---------------------------------------------------------------------------------------------- the tree
def sport_of(mt_name):
    p = mt_name.split("_", 1)[0]
    return p if p in ("NFL", "NBA", "NHL", "MLB") else "MULTI"


def family_label(mt_name):
    s = sport_of(mt_name)
    body = mt_name.split("_", 1)[1] if s != "MULTI" else mt_name
    return body.replace("_", " ").capitalize()


_FAM_KEYS = {
    "GAME_TOTAL": r"(?<!team )(?<!team-)\btotals?\b", "TEAM_TOTAL": r"team[ -]total", "MONEYLINE": r"moneyline|\bml\b",
    "SPREAD": r"spread", "RUN_LINE": r"run line", "PUCK_LINE": r"puck line", "PLAYER_POINTS": r"\bpts\b|points|props?",
    "PLAYER_REBOUNDS": r"\breb\b|rebounds|props?", "PLAYER_ASSISTS": r"\bast\b|assists|props?", "PLAYER_THREES": r"threes|props?",
    "PLAYER_PASS_YDS": r"pass(ing)?[ -]y", "SAME_GAME_COMBO": r"combo|parlay", "PLAYER_PROP_HITS": r"hits|props?",
}


def _hyp_matches(sport, mt_name, rows):
    """Registry rows whose locus names this sport and this family (text match; a family with no match gets none)."""
    body = mt_name.split("_", 1)[1] if sport != "MULTI" else mt_name
    key = next((k for k in _FAM_KEYS if body == k or body.endswith(k)), None)
    out = []
    for r in rows:
        loc = (r.get("locus", "") + " " + r.get("claim", "")).lower()
        if sport != "MULTI" and sport.lower() not in loc:
            continue
        if sport == "MULTI" and not re.search(r"combo|parlay|pot.of.gold", loc):
            continue
        if key and re.search(_FAM_KEYS[key], loc):
            out.append({"id": r["id"], "status": r["status"], "next": (r.get("next") or "")[:260],
                        "claim": (r.get("claim") or "")[:200]})
    return out[:6]


def tree_data(root=ROOT, results_dir=None, now=None, registry=None, cells_state=None, hyp=None, live=None):
    """The whole tree as one dict. Every parameter has a default that reads the real files; tests pass fixtures."""
    root = pathlib.Path(root)
    results_dir = pathlib.Path(results_dir) if results_dir else root / "04_EXECUTION" / "BOX_TASKS" / "results"
    now = now or dt.datetime.now(dt.timezone.utc)
    sources = {}

    def src(sid, file, date, note=""):
        sources[sid] = {"file": file, "date": date, "age_h": _age_h(date, now) if date and "T" in date else None,
                        "ok": file is not None, "note": note}

    # ---- registry (code) --------------------------------------------------------------------------------
    if registry is None:
        sys.path.insert(0, str(root / "src"))
        from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY
        registry = {(mt.name, band.value): (cell.status.value, (cell.notes or cell.reason or "") if cell.status.value != "not_implemented" else "",
                                            getattr(cell, "citing_decision", None) or "")
                    for (mt, band), cell in MARKET_TYPE_REGISTRY.items()}
    if cells_state is None:  # {"MT|BAND": display_state}; "wins" is fruit
        sys.path.insert(0, str(root / "scripts"))
        try:
            import build_visual_dashboard_html as bvd
            cells_state = {k: v["d"] for k, v in bvd.cells().items()}
        except Exception:
            cells_state = {}
    src("registry", "src/prediction_market_bot/c5_execution/market_type_registry.py", now.strftime("%Y-%m-%d"), "code at this build")

    # ---- box reads ---------------------------------------------------------------------------------------
    d6, d6_file, d6_ran = _newest(results_dir, "d6_read", _parse_d6)
    cap, cap_file, cap_ran = _newest(results_dir, "capacity_read", _parse_capacity)
    sil, sil_file, sil_ran = _newest(results_dir, "silent_arms_read", _parse_silent)
    fj, fj_file, fj_ran = _newest(results_dir, "fill_join_read", _parse_fill_join)
    mem, mem_file, mem_ran = _newest(results_dir, "mem_sample_read", _parse_mem)
    for sid, f, ran, task in (("d6", d6_file, d6_ran, "d6_read"), ("capacity", cap_file, cap_ran, "capacity_read"),
                              ("silent", sil_file, sil_ran, "silent_arms_read"), ("fills", fj_file, fj_ran, "fill_join_read"),
                              ("mem", mem_file, mem_ran, "mem_sample_read")):
        src(sid, ("04_EXECUTION/BOX_TASKS/results/" + f) if f else None, ran, "" if f else "no " + task + " result file parsed")
    d6_date = (d6 or {}).get("read_utc") or d6_ran
    sources["d6"]["date"], sources["d6"]["age_h"] = d6_date, _age_h(d6_date, now)
    cap_date = (cap or {}).get("as_of_utc") or cap_ran
    sources["capacity"]["date"], sources["capacity"]["age_h"] = cap_date, _age_h(cap_date, now)

    lm = _leaf_map(root)
    src("leaf_map", "src/prediction_market_bot/decision_trees/leaf_map.json" if lm else None, None,
        "v1 router map, frozen (W110.5 retro-route); v2 is a shadow challenger")
    cal, cal_date = _proof_calendar(root)
    src("calendar", "04_EXECUTION/PROOF_CALENDAR.md" if cal else None, cal_date, "generated from that box read; rows are not re-measured here")

    # ---- per-cell inputs --------------------------------------------------------------------------------
    first_block = {}        # "MT|BAND" -> layer name that first stops it
    wired = set()
    if d6:
        for w in d6.get("wired_cells", []):
            wired.add(w["market_type"] + "|" + w["band"])
        for sp, by_layer in (d6.get("unwired_cause") or {}).items():
            for layer, ids in by_layer.items():
                for cid in ids:
                    first_block[cid] = layer
    one_short = {m["market_type"] + "|" + m["band"]: m["missing"] for m in (d6 or {}).get("missing_exactly_one_layer", [])}

    leaves_by_cell, arm_counts = {}, {}
    for k, v in ((lm or {}).get("leaves") or {}).items():
        _sp, mt, band, fav, mv = k.split("|")
        cid = mt + "|" + band
        leaves_by_cell.setdefault(cid, []).append([fav, mv, v.get("arm"), bool(v.get("bh")), bool(v.get("thin")), v.get("fit_games")])
        a = arm_counts.setdefault(cid, {})
        a[v.get("arm")] = a.get(v.get("arm"), 0) + 1

    fills_by_cell = {}
    for k, v in ((cap or {}).get("fills", {}).get("cells") or {}).items():
        parts = k.split("|")
        if len(parts) != 4:
            continue
        _sp, mt, band, arm = parts
        judged = bool(v.get("judged"))
        row = {"arm": arm, "n_fills": v.get("n_fills"), "n_games": v.get("n_games"), "placed": v.get("placed"),
               "fill_rate": v.get("fill_rate"), "judged": judged, "need_games": v.get("judged_n_required_games")}
        if judged:  # the net and its interval are shown only at the judged-n flag (capacity_read)
            row.update({"net": v.get("net"), "lo": v.get("lo"), "hi": v.get("hi"), "spans_zero": v.get("spans_zero")})
        fills_by_cell.setdefault(mt + "|" + band, []).append(row)

    # ---- silent arms -> cells ----------------------------------------------------------------------------
    arms = []
    for r in sil or []:
        arms.append(dict(r, matched=[rule for rule in range(len(ARM_RULES)) if re.search(ARM_RULES[rule][0], r["name"])]))

    def arms_for(mt, band):
        out = []
        for a in arms:
            for i in a["matched"]:
                _pat, _sp, prefixes, bprefix = ARM_RULES[i]
                if any(mt.startswith(p) for p in prefixes) and (bprefix is None or band.startswith(bprefix)):
                    out.append({"name": a["name"], "state": a["state"], "detail": a["detail"][:160]})
                    break
        return out

    # ---- cells -------------------------------------------------------------------------------------------
    hyp = hyp if hyp is not None else _hyp_rows(root)
    cells, by_branch = [], {}
    for (mt, band), (status, note, citing) in sorted(registry.items(), key=lambda kv: (SPORT_ORDER.index(sport_of(kv[0][0])), kv[0][0], _band_key(kv[0][1]))):
        cid = mt + "|" + band
        disp = DISPLAY.get(status, "dark")
        fruit = cells_state.get(cid) == "wins"
        c_arms = arms_for(mt, band) if disp in ("logging", "active") else []
        silent_n = sum(1 for a in c_arms if a["state"] == "SILENT")
        ok_n = sum(1 for a in c_arms if a["state"] == "OK")
        state = "ok"
        if silent_n and not ok_n:
            state = "silent"
        elif silent_n:
            state = "degraded"
        if cid in wired:
            passed, blocked_at = 7, None
        elif cid in first_block:
            blocked_at = first_block[cid]
            passed = int(blocked_at.split(" ", 1)[0]) - 1
        else:
            passed, blocked_at = None, None   # d6 has no word on this cell
        cal_row = _calendar_row(cal, mt, band)
        cells.append({
            "id": cid, "sport": sport_of(mt), "mt": mt, "band": band, "status": status, "display": disp, "state": state,
            "fruit": fruit, "note": (note or "")[:240], "citing": citing,
            "d6": {"passed": passed, "blocked_at": blocked_at, "wired": cid in wired, "one_short": one_short.get(cid)},
            "arms_feeding": c_arms,
            "router": {"arms": arm_counts.get(cid, {}), "leaves": leaves_by_cell.get(cid, [])},
            "fills": fills_by_cell.get(cid, []),
            "look": cal_row,
        })
        by_branch.setdefault((sport_of(mt), mt), []).append(cid)

    # ---- limbs / branches ---------------------------------------------------------------------------------
    fj = fj or {}
    limbs = []
    for sp in SPORT_ORDER:
        mts = sorted({mt for (s, mt) in by_branch if s == sp})
        if not mts:
            continue
        # a limb's arms: every arm feeding one of its cells, plus the sport's own arms by name (MULTI has only the first kind)
        feeding = {a["name"]: a for c in cells if c["sport"] == sp for a in c["arms_feeding"]}
        for a in arms:
            if sp != "MULTI" and re.match(r"^" + sp + r"\b", a["name"]):
                feeding.setdefault(a["name"], a)
        sport_arms = list(feeding.values())
        n_ok = sum(1 for a in sport_arms if a["state"] == "OK")
        n_sil = sum(1 for a in sport_arms if a["state"] == "SILENT")
        n_idle = sum(1 for a in sport_arms if a["state"] == "IDLE")
        has_live = any(c["display"] in ("logging", "active") for c in cells if c["sport"] == sp)
        sap = ("writing" if n_ok else ("silent" if n_sil else ("idle" if n_idle else "unknown"))) if has_live else "bud"
        counts = {}
        for c in cells:
            if c["sport"] == sp:
                counts[c["display"]] = counts.get(c["display"], 0) + 1
                if c["state"] != "ok":
                    counts[c["state"]] = counts.get(c["state"], 0) + 1
                if c["fruit"]:
                    counts["fruit"] = counts.get("fruit", 0) + 1
        branches = []
        for mt in mts:
            ids = by_branch[(sp, mt)]
            branches.append({"id": mt, "label": family_label(mt), "cells": ids, "hyps": _hyp_matches(sp, mt, hyp)})
        limbs.append({"sport": sp, "label": SPORT_LABEL[sp], "sap": sap, "counts": counts, "branches": branches,
                      "arms": [{"name": a["name"], "state": a["state"], "detail": a["detail"][:160]} for a in sport_arms],
                      "fills": fj.get(sp)})

    # ---- trunk ---------------------------------------------------------------------------------------------
    trunk = {"ok": d6 is not None, "layers": [], "registered": None, "wired": None}
    if d6:
        by = d6["d6"]["by_sport"]
        for i, name in enumerate(d6["d6"].get("layer_names") or LAYER_NAMES):
            trunk["layers"].append({"n": i + 1, "name": name, "passing": sum(v["per_layer"][i] for v in by.values()),
                                    "by_sport": {s.upper(): v["per_layer"][i] for s, v in by.items()},
                                    "first_blocked": sum(len(v.get(name, [])) for v in d6["unwired_cause"].values())})
        trunk.update({"registered": d6["d6"]["registered"], "wired": d6["d6"]["wired"],
                      "ledger_rows": d6.get("ledger_rows"), "arm_order_rows": d6.get("arm_order_rows")})

    # ---- roots ----------------------------------------------------------------------------------------------
    roots = _roots(root, now, arms, live if live is not None else _live(root), src)

    # ---- things broken (shown above the tree) --------------------------------------------------------------------
    problems = []
    for a in arms:
        if a["state"] == "SILENT":
            problems.append({"kind": "silent_arm", "text": a["name"] + " is silent", "detail": a["detail"][:140], "src": "silent"})
    for r in roots:
        if r["status"] == "cut":
            problems.append({"kind": "cut_root", "text": r["label"] + " is cut", "detail": r["note"], "src": r.get("src")})
    for sid, lim_h in (("d6", 36), ("silent", 36), ("capacity", 72), ("fills", 72)):
        s = sources[sid]
        if not s["ok"]:
            problems.append({"kind": "missing_source", "text": sid + " read missing", "detail": s["note"], "src": sid})
        elif s["age_h"] is not None and s["age_h"] > lim_h:
            problems.append({"kind": "stale_source", "text": sid + " read is " + str(round(s["age_h"] / 24, 1)) + " days old",
                             "detail": s["file"], "src": sid})
    if sources["calendar"]["ok"] and sources["calendar"]["age_h"] and sources["calendar"]["age_h"] > 24 * 7:
        problems.append({"kind": "stale_source", "text": "proof calendar is " + str(round(sources["calendar"]["age_h"] / 24)) + " days old",
                         "detail": "next-look dates come from it", "src": "calendar"})
    n_blocked = sum(1 for c in cells if c["display"] == "blocked")
    if n_blocked:
        problems.append({"kind": "blocked_cells", "text": str(n_blocked) + " cells blocked", "detail": "registry status blocked", "src": "registry"})
    if mem and mem.get("under_250"):
        problems.append({"kind": "box_memory", "text": "box memory low point " + str(mem["min_mb"]) + " MB",
                         "detail": "at " + str(mem["at"]) + "Z; " + str(mem["under_250"]) + " samples under 250 MB in the window of that read", "src": "mem"})

    return {"built": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "sources": sources, "roots": roots, "trunk": trunk, "limbs": limbs,
            "cells": {c["id"]: c for c in cells}, "problems": problems, "mem": mem,
            "totals": {"cells": len(cells), "fruit": sum(1 for c in cells if c["fruit"]),
                       "by_display": _tally(c["display"] for c in cells)},
            "sport_order": [s for s in SPORT_ORDER if any(l["sport"] == s for l in limbs)]}


def _tally(it):
    out = {}
    for x in it:
        out[x] = out.get(x, 0) + 1
    return out


def _band_key(b):
    m = re.match(r"T(\d)(.*)", b)
    return (int(m.group(1)), m.group(2)) if m else (9, b)


def _hyp_rows(root):
    try:
        sys.path.insert(0, str(root / "scripts"))
        import build_visual_dashboard_html as bvd
        h = bvd.hypotheses()
        return [r for p in h.get("programs", []) for r in p["rows"]]
    except Exception:
        return []


def _live(root):
    try:
        sys.path.insert(0, str(root / "scripts"))
        import build_visual_dashboard_html as bvd
        return bvd.runtime_live()
    except Exception:
        return {}


def _roots(root, now, arms, live, src):
    try:
        sys.path.insert(0, str(root / "scripts"))
        import runtime_registry as rr
        comps = rr.load()
    except Exception:
        comps = []
    assets = []
    try:
        assets = _toml(root / "02_ARCHITECTURE_DESIGN" / "ASSET_REGISTRY.toml").get("asset", [])
    except Exception:
        pass
    src("runtime_registry", "02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml" if comps else None, now.strftime("%Y-%m-%d"), "code at this build")
    src("asset_registry", "02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml" if assets else None, now.strftime("%Y-%m-%d"), "code at this build")
    live_rows = (live or {}).get("rows", {})
    out = []
    for spec in ROOT_SPECS:
        node = {"key": spec["key"], "label": spec["label"], "feeds": list(spec["feeds"]), "status": "unknown", "note": "",
                "last": None, "src": "runtime_registry"}
        if spec.get("rt"):
            hit = [c for c in comps if any(t in (c.get("key") or "") or any(t in w for w in (c.get("writes") or [])) for t in spec["rt"])]
            states = [c.get("status") for c in hit]
            if not hit:
                node["note"] = "no runtime component found for " + ", ".join(spec["rt"])
            elif "live" in states:
                node["status"], node["note"] = "feeding", "%d of %d components live (RUNTIME_REGISTRY)" % (states.count("live"), len(hit))
            else:
                node["status"] = "dormant"
                node["note"] = "every component is %s (RUNTIME_REGISTRY)" % "/".join(sorted(set(str(s) for s in states)))
            ages = [live_rows[c["key"]]["age_h"] for c in hit if c.get("key") in live_rows and live_rows[c["key"]].get("age_h") is not None]
            if ages:
                node["last"] = {"age_h": min(ages), "as_of": live.get("as_of"), "src": "runtime live probe"}
            if spec.get("idle_sport") and node["status"] == "feeding":
                sp_arms = [a for a in arms if a["name"].startswith(spec["idle_sport"])]
                if sp_arms and all(a["state"] == "IDLE" for a in sp_arms):
                    node["status"], node["note"] = "dormant", spec["idle_sport"] + " is out of season; every " + spec["idle_sport"] + " arm reads IDLE"
        if spec.get("evidence"):
            ev = [a for a in arms if re.search(spec["evidence"], a["name"])]
            if ev:
                bad = [a for a in ev if a["state"] == "SILENT"]
                node["note"] += ("; " if node["note"] else "") + ("%d of %d evidence arms silent" % (len(bad), len(ev)) if bad
                                                                  else "%d evidence arms writing rows (silent_arms_read)" % len(ev))
        if spec.get("asset_kinds"):
            hit = [a for a in assets if a.get("kind") in spec["asset_kinds"]]
            sports = sorted({a["sport"].upper() for a in hit if a.get("sport")})
            if spec["key"] == "muse":
                node["feeds"] = [s for s in SPORT_ORDER if s in sports]
            newest = max([str(a.get("updated")) for a in hit if a.get("updated")] or [""])
            node["last"] = {"date": newest or None, "src": "ASSET_REGISTRY.toml"}
            node["src"] = "asset_registry"
            node["status"] = "feeding" if hit else "unknown"
            node["note"] = "%d asset rows (ASSET_REGISTRY)" % len(hit)
        if spec.get("dormant_until"):
            until = spec["dormant_until"]
            node["status"] = "dormant"
            node["note"] = "dormant until " + until + " (" + spec["dormant_source"] + ")"
            if now.strftime("%Y-%m-%d") >= until:
                node["note"] += "; that date has passed, confirm it has started"
            node["until"] = until
        if spec.get("gap"):
            st, title = _gap_status(root, spec["gap"])
            node["src"] = "gap_log"
            if st is None:
                node["note"] = spec["gap"] + " not found in the gap log"
            elif st == "OPEN":
                node["status"], node["note"] = "cut", spec["gap"] + " OPEN: " + (title or "")[:160]
                m = re.search(r"silent since (\d{4}-\d{2}-\d{2} ~?\d{2}:\d{2}Z)", title or "")
                node["last"] = {"date": m.group(1) if m else None, "src": "gap log title"}
            else:
                node["status"], node["note"] = "feeding", spec["gap"] + " is " + st + "; confirm tip-offs are arriving"
        out.append(node)
    src("gap_log", "03_DECISIONS/GOVERNANCE_GAP_LOG.md", now.strftime("%Y-%m-%d"), "GG-2033 entry read at this build")
    return out


if __name__ == "__main__":
    print(json.dumps(tree_data(), indent=1)[:4000])
