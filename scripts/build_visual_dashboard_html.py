#!/usr/bin/env python3
"""Build the Visual Dashboard: one self-contained HTML file (no network) the operator opens in Safari.

Design: the operator's hand-built Visual Dashboard (Wave 42 era) — sidebar rail, hero, verdict forest,
cell matrix, wave timeline, desk. Its stylesheet is kept verbatim in 04_EXECUTION/visual_dashboard/head.html.
Content: body.html (narrative, edited by the strategic window at each wave close) + script.js (data arrays and
renderers). The cell matrix is read live from MARKET_TYPE_REGISTRY, so it is always the code's own truth.

Where the operator sees it (2026-10-21): the box serves it live at /visual (scripts/web_dashboard.py renders it from the
box's checkout, which deploy keeps at origin/main). "Open Visual Dashboard.command" opens the SSH tunnel and that page, so it
is never a stale copy. The old flow (the window copying a built file to the operator's Mac at each wave close) is retired:
it went stale whenever a copy was missed.

Usage (local check): python3 scripts/build_visual_dashboard_html.py [OUTPUT_PATH]
Default output: exp_output/VISUAL_DASHBOARD/PMBot Visual Dashboard.html (git-ignored).
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "04_EXECUTION" / "visual_dashboard"
sys.path.insert(0, str(ROOT / "src"))


def _engine_cells() -> list:
    """Newest calibration-engine output's cells ([] when none): the source of a cell's released verdict (W82.2)."""
    try:
        f = sorted((ROOT / "exp_output" / "CALIBRATION").glob("engine_*.json"))[-1]
        return json.loads(f.read_text()).get("cells", [])
    except Exception:
        return []


def cells() -> dict:
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY
    sys.path.insert(0, str(ROOT / "scripts"))
    import cell_display_state as cds

    engine = _engine_cells()
    out = {}
    for (mt, band), cell in MARKET_TYPE_REGISTRY.items():
        status = cell.status.value
        note = (cell.notes or cell.reason or "") if status != "not_implemented" else ""
        d = cds.display_state(status, cds.resolve_engine_cell(engine, mt.name, band.value))
        out[f"{mt.name}|{band.value}"] = {"s": status, "d": d, "n": note[:220]}
    return out


def runtime() -> list:
    """ADR-0074: the runtime registry, for the Process integrity section (same loader as the scan)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import runtime_registry as rr
    keep = ("key", "kind", "schedule", "purpose", "pillar", "alarm", "reviewed", "status", "writes", "source", "max_age_h")
    try:
        return [{k: c.get(k) for k in keep} for c in rr.load()]
    except Exception:
        return []


def runtime_live() -> dict:
    """W76.4: the last live box probe (scripts/runtime_registry.py live), if one is cached on this machine.
    {} when absent -- the page then says the live columns are not available instead of showing blanks."""
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import runtime_registry as rr
        ev = json.loads(rr.live_cache_path().read_text())
    except Exception:
        return {}
    if not isinstance(ev, dict) or "rows" not in ev:
        return {}
    return {"as_of": ev.get("as_of"), "head": ev.get("head"), "budget": ev.get("budget"), "reasons": ev.get("reasons", []),
            "counts": ev.get("counts", {}),
            "rows": {r["key"]: {"state": r["state"], "age_h": r.get("age_h"), "detail": r.get("detail") or ""}
                     for r in ev["rows"] if r.get("key")}}


def gg_agent() -> dict:
    """W78.1: the standing gap agent's burn-down (03_DECISIONS/GG_BURNDOWN.md), same parser as the scan and /project."""
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import gg_burndown
        return gg_burndown.summary(ROOT)
    except Exception as e:
        return {"ok": False, "error": e.__class__.__name__}


def window_errors() -> dict:
    """ADR-0074: rows and pattern tally of 04_EXECUTION/WINDOW_ERROR_LOG.md."""
    import re
    f = ROOT / "04_EXECUTION" / "WINDOW_ERROR_LOG.md"
    rows, tally = [], []
    if f.exists():
        section = "rows"
        for line in f.read_text().splitlines():
            if line.startswith("## Pattern tally"):
                section = "tally"
            if not line.startswith("| ") or line.startswith("|---") or line.startswith("| #") or line.startswith("| Pattern"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if section == "rows" and len(cells) >= 8:
                rows.append(dict(zip(("id", "date", "wave", "what", "cost", "caught", "pattern", "rule"), cells[:8])))
            elif section == "tally" and len(cells) >= 3:
                tally.append({"pattern": cells[0], "count": int(re.sub(r"\D", "", cells[1]) or 0), "last": cells[2]})
    return {"rows": rows, "tally": tally}


def governance() -> dict:
    """Live gap-log counts, so the Governance section never goes stale (ADR-0074 lesson)."""
    import re
    live = (ROOT / "03_DECISIONS" / "GOVERNANCE_GAP_LOG.md").read_text()
    arch = (ROOT / "03_DECISIONS" / "GOVERNANCE_GAP_LOG_ARCHIVE.md").read_text()
    sev, n_open, n_live = {}, 0, 0
    for line in live.splitlines():
        if not line.startswith("**Status:**"):
            continue
        n_live += 1
        st = re.match(r"\*\*Status:\*\* ([A-Z][A-Z \-]*?)(?: —| ·|$)", line)
        sv = re.search(r"\*\*Severity:\*\* ([A-Z]+)", line)
        if st and st.group(1).strip() == "OPEN":
            n_open += 1
            s = sv.group(1) if sv else "UNSPECIFIED"
            sev[s] = sev.get(s, 0) + 1
    retired = len(re.findall(r"^### GG-[0-9]", arch, re.M))
    return {"open": n_open, "live": n_live, "retired": retired, "ever": n_live + retired, "sev": sev}


MUSE_WEB_STATES = ("built", "pending", "future")


def muse_web() -> dict:
    """The aggregation web (operator 2026-10-21), drawn from the asset registry (W135.1): the `muse_group` assets and the [web] header
    in 02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml. MUSE_WEB.json is superseded (history only). Validated here; on any defect the
    section says so instead of drawing a wrong web."""
    f = ROOT / "02_ARCHITECTURE_DESIGN" / "ASSET_REGISTRY.toml"
    try:
        try:
            import tomllib
        except ModuleNotFoundError:  # python < 3.11
            import tomli as tomllib  # type: ignore
        reg = tomllib.loads(f.read_text())
        w = reg["web"]
        rings, sports = w["ring"], w["sports"]
        spokes = []
        for a in reg["asset"]:
            if a.get("kind") != "muse_group":
                continue
            sp = {"sport": a["sport"], "name": a["web_name"], "taxonomy": a.get("web_taxonomy"), "tickets": a["web_tickets"],
                  "states": list(a["web_states"]), "notes": list(a.get("web_notes") or [""] * len(rings))}
            if sp["sport"] not in sports:
                raise ValueError(f"unknown sport {sp['sport']!r}")
            if len(sp["states"]) != len(rings) or any(x not in MUSE_WEB_STATES for x in sp["states"]):
                raise ValueError(f"bad states on {sp['name']!r}")
            if len(sp["notes"]) != len(rings):
                raise ValueError(f"bad notes on {sp['name']!r}")
            spokes.append(sp)
        if not spokes:
            raise ValueError("no muse_group assets in the registry")
        order = {s_: i for i, s_ in enumerate(sports)}
        spokes.sort(key=lambda x: order[x["sport"]])  # stable: registry order inside a sport
        tax = {}
        for sp in spokes:
            key = sp.get("taxonomy")
            if key and key not in tax:
                tax[key] = muse_web_taxonomy(key)
        return {"ok": True, "as_of": w.get("as_of"), "archive_commit": w.get("archive_commit"), "about": w.get("about", ""),
                "rings": rings, "sports": sports, "spokes": spokes, "taxonomy": tax, "tickets": muse_web_tickets()}
    except Exception as e:
        return {"ok": False, "error": f"{e.__class__.__name__}: {e}"}


def muse_web_taxonomy(key: str) -> dict:
    """PAM layer-1 taxonomy for one sport, grouped for the graph: {status, groups:[{id, label, items:[{id, name, ...}]}]}.
    NBA's v4 file has no position groups, so its role factors form one group."""
    import re
    base = ROOT / "qualitative_data" / "pam" / key
    f = base / "taxonomy_v4depth.json"
    if not f.exists():
        f = base / "taxonomy.json"
    d = json.loads(f.read_text())
    labels = {}
    for tok in str(d.get("groups", "")).split(". ")[0].split(", "):
        m = re.match(r"^\s*([A-Z0-9]+)(?:\s*\((.+?)\))?\s*$", tok)
        if m:
            labels[m.group(1)] = f"{m.group(1)} · {m.group(2)}" if m.group(2) else m.group(1)

    def num(k: str) -> tuple:
        m = re.search(r"(\d+)$", k)
        return (k.rsplit("-", 1)[0], int(m.group(1)) if m else 0)

    groups: dict = {}
    for aid in sorted(d["archetypes"], key=num):
        a = d["archetypes"][aid]
        g = a.get("group") or "ROLE"
        groups.setdefault(g, {"id": g, "label": labels.get(g, "Role factors" if g == "ROLE" else g), "kind": "archetype",
                              "items": []})["items"].append({"id": aid, **a})
    order = list(labels)
    out = sorted(groups.values(), key=lambda g: order.index(g["id"]) if g["id"] in order else len(order))
    mods = [{"id": mid, **d["modifiers"][mid]} for mid in sorted(d.get("modifiers", {}), key=num)]
    if mods:
        out.append({"id": "MOD", "label": "Modifiers", "kind": "modifier", "items": mods})
    return {"status": str(d.get("status", d.get("version", ""))).split(" (")[0], "file": str(f.relative_to(ROOT)), "groups": out}


def muse_web_tickets() -> dict:
    """Muse's tickets from TO_MUSE.md: the latest heading per R-id, its title and the start of its text."""
    import re
    f = ROOT / "02_ARCHITECTURE_DESIGN" / "QUAL_ARCHIVE" / "TO_MUSE.md"
    out: dict = {}
    if not f.exists():
        return out
    parts = re.split(r"^### ", f.read_text(), flags=re.M)[1:]
    for p in parts:
        head, _, body = p.partition("\n")
        m = re.match(r"^(R-\d{3})\s*·\s*(.*)$", head.strip())
        if not m:
            continue
        segs = [x.strip() for x in m.group(2).split("·")]
        segs = [x for x in segs if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x)]
        text = re.sub(r"\*\*|`", "", " ".join(body.split()))
        out[m.group(1)] = {"title": " · ".join(segs), "text": text[:520] + ("…" if len(text) > 520 else "")}
    return out


def backlog() -> dict:
    """The rolling backlog (operator 2026-10-30): 04_EXECUTION/ROLLING_BACKLOG.json via scripts/rolling_backlog.py. On any
    defect the panel says so (visible error) instead of drawing a wrong or empty list."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import rolling_backlog
    return rolling_backlog.load(ROOT)


def hypotheses() -> dict:
    """The hypothesis tracker (operator 2026-11-20 10:17 PT: "I'd like to see a running tracker on our hypotheses"), parsed from
    02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md Part II at build time, so the page follows the registry with no hand copy. On any
    parse failure the panel says so instead of drawing a wrong list."""
    import re as _re
    path = ROOT / "02_ARCHITECTURE_DESIGN" / "HYPOTHESIS_DOCTRINE.md"
    try:
        text = path.read_text()
    except OSError as exc:
        return {"error": f"cannot read {path.name}: {exc}"}
    reviewed = (_re.search(r"\*\*Last reviewed:\*\* (\d{4}-\d{2}-\d{2})", text) or [None, ""])[1]
    part = text.split("## Part II", 1)[-1].split("## Part III", 1)[0]

    def norm(status: str) -> str:
        u = status.upper()
        for key, out in (("PARKED", "PARKED"), ("NOT SUPPORTED", "NOT SUPPORTED"), ("UNDERPOWERED", "UNDERPOWERED"),
                         ("SUPPORTED", "SUPPORTED"), ("LOOKING", "LOOKING"), ("IN_SAMPLE", "COLLECTING"),
                         ("COLLECTING", "COLLECTING"), ("PRE-REGISTERED", "PRE-REGISTERED"), ("WORKING NULL", "WORKING NULL"),
                         ("SUPERSEDED", "SUPERSEDED"), ("REVISIT", "REVISIT"), ("STATED", "STATED")):
            if key in u:
                return out
        return "OTHER"

    programs, cur, header = [], None, None
    for line in part.splitlines():
        h = _re.match(r"^### II\.\d+ (.+)$", line)
        if h:
            cur = {"title": h.group(1).strip(), "rows": []}
            programs.append(cur)
            header = None
            continue
        if cur is None:
            continue
        if line.startswith("|") and "---" not in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0] == "ID":
                header = [c.lower() for c in cells]
                continue
            if header and len(cells) >= len(header) - 1:
                row = dict(zip(header, cells))
                st = row.get("status", "")
                cur["rows"].append({"id": row.get("id", ""), "claim": row.get("claim (mechanism)", row.get("claim", "")),
                                    "locus": row.get("locus", ""), "arm": row.get("arm", ""), "test": row.get("test", ""),
                                    "status_raw": st, "status": norm(st), "evidence": row.get("evidence", ""),
                                    "next": row.get("consequence / reopen", row.get("notes", ""))})
            continue
        b = _re.match(r"^- \*\*(.+?)\*\*\s*[—-]+\s*(.+)$", line)
        if b:
            st = b.group(2)
            cur["rows"].append({"id": b.group(1), "claim": "", "locus": "", "arm": "", "test": "", "status_raw": st,
                                "status": norm(st), "evidence": "", "next": ""})
    rows = [r for p_ in programs for r in p_["rows"]]
    if not rows:
        return {"error": "no registry rows parsed from HYPOTHESIS_DOCTRINE.md Part II"}
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"reviewed": reviewed, "programs": programs, "counts": counts, "total": len(rows)}


def edge_map() -> dict:
    """The edge map (W107.1, B-059): 12_EXPLORATORY/edge_map/edge_map.json. Missing, unparseable or malformed returns ok=False
    with the reason so the panel says so instead of drawing a wrong picture."""
    path = ROOT / "12_EXPLORATORY" / "edge_map" / "edge_map.json"
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return {"ok": False, "error": f"edge_map.json: {type(e).__name__}"}
    need = ("id", "family", "hypothesis", "sport", "gross", "cost", "net", "n", "interval", "status", "next_look", "held_out_net_positive")
    rows = doc.get("rows") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or not rows:
        return {"ok": False, "error": "edge_map.json: no rows"}
    for r in rows:
        if not isinstance(r, dict) or any(k not in r for k in need):
            return {"ok": False, "error": "edge_map.json: a row is missing required fields"}
    return {"ok": True, "built": doc.get("built", ""), "green_rule": doc.get("green_rule", ""), "rows": rows}


def calendar_age() -> dict:
    """Generated-at time and age of PROOF_CALENDAR.md (W102.4 Part C); red when older than one day."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import proof_calendar_age
    return proof_calendar_age.load(ROOT)


def picks() -> dict:
    """Tonight's and yesterday's picks (W97.3, B-026): exp_output/PICKS_SHEET/ JSON from scripts/build_picks_sheet.py.
    A missing, unparseable or empty file returns ok=False with the reason so the panel says so instead of drawing blank."""
    d = ROOT / "exp_output" / "PICKS_SHEET"

    def load(path):
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError) as e:
            return None, f"{path.name}: {type(e).__name__}"
        return (doc, None) if isinstance(doc, dict) and "games" in doc else (None, f"{path.name}: not a picks sheet")

    today, err = load(d / "picks_latest.json")
    if today is None:
        return {"ok": False, "error": err}
    prev = None
    try:
        y = (dt.date.fromisoformat(today["date"]) - dt.timedelta(days=1)).isoformat()
        prev, _ = load(d / f"picks_{y}.json")
    except (KeyError, ValueError):
        pass
    return {"ok": True, "today": today, "yesterday": prev}


def tree_data() -> dict:
    """W139.4 (B-153): the botanical tree at the bottom of /visual (roots = data sources, trunk = the seven D6 layers, limbs = sports,
    branches = families, twigs = bands, leaves = cells, fruit = cells that win). Built from the registry and the newest small box-result
    files only (scripts/visual_tree_data.py); never a ledger. A failure says so on the page instead of drawing a wrong tree."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        import visual_tree_data
        return visual_tree_data.tree_data(ROOT)
    except Exception as e:  # the page must still build
        return {"error": f"{e.__class__.__name__}: {str(e)[:200]}"}


def wave_chip() -> str:
    import re
    q = (ROOT / "04_EXECUTION" / "ACTIVE_QUEUE.md").read_text()
    now = re.search(r"^## ⬛ NOW — Wave (\d+)", q, re.M)
    closed = re.search(r"^### ✅ WAVE (\d+) — CLOSED", q, re.M)
    return (f"Wave {closed.group(1)} closed · " if closed else "") + (f"{now.group(1)} in flight" if now else "")


def asset_board() -> str:
    """The board of built prices and tools as HTML, from scripts/asset_board.py (operator 2026-12-25)."""
    import html as h
    import re
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import asset_board as ab
    d = ab.load(ROOT)
    on = ab.switched_on(ROOT)
    colour = {"on": "var(--good,#2f9e6e)", "part on": "var(--good,#2f9e6e)", "built, off": "var(--warn,#c98a1b)"}

    def cell(x: str) -> str:
        t = re.sub(r"\*", "", x)
        return f'<td style="color:{colour.get(t, "var(--bad,#c94f4f)")};font-weight:600">{h.escape(t.lower())}</td>'
    top = "".join(f"<tr><td>{h.escape(s)}</td>{''.join(cell(x) for x in c)}</tr>" for s, c in ab.matrix(d, on))
    rows = "".join(f"<tr><td>{h.escape(b['sport'])}</td><td>{h.escape(b['does'])}</td><td>{h.escape(b['better'])}</td><td>{h.escape(b['verdict'])}</td>"
                   f"<td>{h.escape(ab.state(b, on))}</td><td>{h.escape('; '.join(b['next']))}</td></tr>" for b in d["built"])
    wrap = '<div style="overflow-x:auto"><table class="tbl" style="width:100%;border-collapse:collapse;font-size:13px;line-height:1.5" cellpadding="7">'
    return (wrap + "<thead><tr><th align=left>What it knows</th>" + "".join(f"<th align=left>{s}</th>" for s in ab.SPORTS) + f"</tr></thead><tbody>{top}</tbody></table></div><br>"
            + wrap + "<thead><tr><th align=left>Sport</th><th align=left>What it does</th><th align=left>How much better</th><th align=left>Verdict</th><th align=left>State</th>"
            f"<th align=left>Should feed next</th></tr></thead><tbody>{rows}</tbody></table></div>")


def render() -> tuple[str, str]:
    """The whole page as one HTML string, and the commit it was built at."""
    sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=7", "HEAD"],
                         capture_output=True, text=True).stdout.strip() or "unknown"
    date = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    body = (SRC / "body.html").read_text().replace("__SHA__", sha).replace("__DATE__", date).replace(
        "__WAVECHIP__", wave_chip()).replace("__ASSETBOARD__", asset_board())

    def js(obj) -> str:
        return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")

    script = ((SRC / "script.js").read_text().replace("__CELLS__", js(cells())).replace("__RUNTIME__", js(runtime())).replace("__LIVE__", js(runtime_live()))
              .replace("__WINERR__", js(window_errors())).replace("__GAGENT__", js(gg_agent())).replace("__GOV__", js(governance())).replace("__MUSEWEB__", js(muse_web())).replace("__BACKLOG__", js(backlog())).replace("__PICKS__", js(picks())).replace("__CALAGE__", js(calendar_age())).replace("__EDGEMAP__", js(edge_map())).replace("__HYP__", js(hypotheses())))
    script += "\n" + (SRC / "tree.js").read_text().replace("__TREE__", js(tree_data()))
    html = (SRC / "head.html").read_text() + body + "\n<script>\n" + script + "\n</script>\n</body>\n</html>\n"
    return html, sha


def build(out: pathlib.Path) -> None:
    html, sha = render()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(f"wrote {out} ({len(html):,} bytes) at {sha}")


if __name__ == "__main__":
    build(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "exp_output" / "VISUAL_DASHBOARD" / "PMBot Visual Dashboard.html")
