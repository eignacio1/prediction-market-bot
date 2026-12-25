#!/usr/bin/env python3
"""Distance to optimum, COMPUTED (W63.3, Hard Rule 12). Read-only; writes nothing.

Every measure defined in CLAUDE.md § "What winning looks like" → "Distance to optimum"
(B1-B4, D1-D3, E1-E3, P1-P3) is derived here from its source of truth, so the table cannot
drift from the data. Every value carries its source path and as-of timestamp. A missing input
prints UNAVAILABLE with the reason -- never a guess. D1 is checked against a declared manifest
(scripts/distance_to_optimum_d1_manifest.json); any mismatch is an ERROR, not a warning.

W136.4: E1/E2/E3 read ONE source, the newest successful box fill_join_read result (every post-epoch demo arm order joined to the
venue's fills and settlements), per sport and per book; D6 reads the newest box d6_read result. A row whose source ran more than
STALE_DAYS (7) ago prints "STALE (source ran <ran>, N d old > 7 d) - " at the front of its value. No second definition of either.

Alarm-only: exit code is 0 unless --strict is passed (then 1 if any measure is ERROR).
Usage: python3 scripts/distance_to_optimum.py [--repo PATH] [--json]
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

REPO = Path(__file__).resolve().parent.parent
MANIFEST_REL = "scripts/distance_to_optimum_d1_manifest.json"
REGISTRY_SRC = "src/prediction_market_bot/c5_execution/market_type_registry.py"
LOGGING = {"active", "shadow"}
# W111.1: the NFL game-total T1/T2 cells are now SHADOW (no arm is closed, DOCTRINE §1), so they count as logging on their own.
# The RULED_OUT branch below remains only so a cell that really cannot be traded is not miscounted as a gap.
# W100.2 (B-039): a RULED_OUT cell is a verdict, not a stop. The registry records that the ruled-out NFL game-total arms
# keep evaluating and logging (market_type_registry.py, EXP-037 first look: "nothing in the registry gates the shadow cron"),
# so B1/B2/B3 count them as logging. A ruled-out cell whose cron is actually stopped must be moved out of this set by a
# dated edit; the silent-arms probe (Hard Rule 14) is the check that a ruled-out arm is still writing.
RULED_OUT_STATUS = "ruled_out"
BANDS5 = ("T1", "T2", "T3", "T4", "T5")


def _iso(ts: Optional[float] = None) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if ts else \
        datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _mtime(p: Path) -> str:
    """As-of for a file: last commit time when tracked (a checkout's mtime is just clone time), else mtime."""
    import subprocess
    try:
        t = subprocess.run(["git", "-C", str(p.parent), "log", "-1", "--format=%cI", "--", p.name],
                           capture_output=True, text=True, timeout=10).stdout.strip()
        if t:
            return datetime.fromisoformat(t).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        pass
    return _iso(p.stat().st_mtime)


def m_ok(mid: str, value: str, source: str, as_of: str, **extra: Any) -> dict:
    return {"id": mid, "status": "OK", "value": value, "source": source, "as_of": as_of, **extra}


def m_na(mid: str, reason: str, source: str) -> dict:
    return {"id": mid, "status": "UNAVAILABLE", "value": "UNAVAILABLE", "reason": reason, "source": source, "as_of": None}


def m_err(mid: str, reason: str, source: str, as_of: Optional[str] = None) -> dict:
    return {"id": mid, "status": "ERROR", "value": "ERROR", "reason": reason, "source": source, "as_of": as_of}


# --------------------------------------------------------------------------- BREADTH
def registry_cells(repo: Path) -> list[tuple[str, str, str]]:
    """[(family_name, band_group, status_value)] from the real registry. Band groups: T1..T5; any T4* -> T4."""
    sys.path.insert(0, str(repo / "src"))
    from prediction_market_bot.c5_execution import market_type_registry as r
    out = []
    for c in r.MARKET_TYPE_REGISTRY.values():
        b = c.band.value
        out.append((c.market_type.name, "T4" if b.startswith("T4") else b, c.status.value))
    # families = every MarketType, including ones with no registered cell
    fams = {m.name for m in r.MarketType}
    return out, fams  # type: ignore[return-value]


def registry_closed_cells(repo: Path) -> Optional[int]:
    """Registry cells whose STATUS is ruled_out (a market that cannot be traded). None if the registry cannot be read."""
    try:
        cells, _ = registry_cells(repo)
    except Exception:
        return None
    return sum(1 for c in cells if c[2] == RULED_OUT_STATUS)


def breadth(repo: Path, cells_fams: Optional[tuple] = None) -> list[dict]:
    src = REGISTRY_SRC
    try:
        cells, fams = cells_fams or registry_cells(repo)
        p = repo / src
        as_of = _mtime(p) if p.exists() else _iso()
    except Exception as e:
        return [m_na(i, f"registry import failed: {type(e).__name__}: {e}", src) for i in ("B1", "B2", "B3", "B4")]
    logging_cells = [c for c in cells if c[2] in LOGGING or c[2] == RULED_OUT_STATUS]
    ruled_logging = sum(1 for c in logging_cells if c[2] == RULED_OUT_STATUS)
    lf = {c[0] for c in logging_cells}
    lb = {c[1] for c in logging_cells}
    props = sorted(f for f in fams if "PLAYER" in f)
    parl = sorted(f for f in fams if "PARLAY" in f or "COMBO" in f)   # SW-10 12-05: Kalshi parlays are the *_COMBO families
    pl, ql = [f for f in props if f in lf], [f for f in parl if f in lf]
    return [
        m_ok("B1", f"{len(logging_cells)} / {len(cells)}", src, as_of, note=f"registered cells logging (ACTIVE+SHADOW+RULED_OUT-still-logging) / registered cells; {ruled_logging} of the logging cells are RULED_OUT (verdict issued, arm still logging; W100.2)"),
        m_ok("B2", f"{len(lf)} / {len(fams)}", src, as_of, note="market families with a logging cell / registered families"),
        m_ok("B3", f"{len([b for b in BANDS5 if b in lb])} of 5 (missing: {', '.join(b for b in BANDS5 if b not in lb) or 'none'})",
             src, as_of, note="execution bands with a logging cell; T4 sub-bands collapsed to T4"),
        m_ok("B4", f"{len(pl)} · {len(ql)}", src, as_of,
             note=f"props families logging · parlay families logging (of {len(props)} props, {len(parl)} parlay registered)"),
    ]


# --------------------------------------------------------------------------- B1, HONEST (W146.3)
# The registry count above says "logging" for every SHADOW cell, including cells that have written nothing since their feed died (the
# 8 NFL in-play cells since ESPN began 403ing the box, GG-2037) and the NFL FLOW cells, which are an identity copy of ARITH. B1H counts a
# cell as WRITING only when its own ledger has a row inside the window that ends at "now" and starts GRACE_H before its sport's last game
# start. It is computed where the ledgers are (the box, in distance_read); anywhere else it is "n/a", never 0 and never a guess.
# Old B1 and B1H are both printed for one wave (W146.3), then the window decides which one stays.
HONEST_GRACE_H = 36.0            # pre-game cells write up to ~24-48 h before a start; in-play cells write during it. One window for all.
IDENTITY_COPY_BANDS = {"T4NFL-FLOW"}   # documented identity copy of ARITH (run_nfl_inplay_shadow.py: mode "flow_identity"); also detected from the row's own mode
# (ledger directory under the repo, filename prefix). The file for a cell is EXACTLY {prefix}{MARKET_TYPE}_{band}.jsonl in one of these: never a glob
# over a sport prefix, never a challenger's directory (GG-892: a neighbour's fresh rows must not make a dead arm look alive).
B1H_LEDGER_ROOTS = (
    ("exp_output/PREGAME_SHADOW", "MLB_"), ("exp_output/PREGAME_SHADOW", "NFL_"), ("exp_output/PREGAME_SHADOW", "NBA_"),
    ("exp_output/PREGAME_SHADOW_EXP047", "NBAENG_"),
    ("data/shadow/nhl", ""), ("data/shadow/nhl_inplay", ""), ("data/shadow/nfl_inplay", ""),
)
# Families whose ledger is not `{prefix}{MARKET_TYPE}_{band}.jsonl` (W146.3 first box read, 2026-12-05T17:13Z, listed them as "no rows": a map gap, not
# silence). W148.5 maps the two whose writers are in this repo, FROM THE WRITER'S CODE (a box listing is still owed, see below); MLB hits stay unmapped.
#   NBA_SAME_GAME_COMBO: scripts/nba_combo_shadow.py appends EVERY band to exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl. The band is the row's
#     (`pregame_shadow.bands.row_band`: the `band` field, else derived from `minutes_to_tip`), so the cell is that one file filtered by band.
#   NFL_PLAYER_PASS_YDS: scripts/passyds_prekickoff_snapshot.py appends daily snapshots exp_output/PREGAME_SHADOW_PASSYDS/snap_YYYY-MM-DD.jsonl, rows tagged
#     `slot`, not band. Only slot pre24h lies inside the T1 band (the writer's own comment: "pre30 / pre2h are not T1 and are never credited to it"),
#     so T1 = pre24h rows of the daily files; the newest PASSYDS_FILES files are read (a pre24h row is written the day before a slate).
#   MLB_PLAYER_PROP_HITS: the T1-T3 runners write portfolio JSON and logs, the T4M log is a log, not a cell ledger: stays unmapped, and while MLB has no game
#     inside the window it is reported "out of season" (nothing could be written), never "unverifiable" or silent. In season it is unverifiable again.
# NOT VERIFIED against the box: these paths and row fields are read from code. The box listing (box task `b1h_ledger_listing_read`) must run outside
# 16Z-04Z; until its result is in the repo, a cell mapped here that reads "no rows" is a map question first.
B1H_SPECIAL_LEDGERS = {
    "NBA_SAME_GAME_COMBO": ("exp_output/COMBO_SHADOW", "NBA_SAME_GAME_COMBO.jsonl"),
    "NFL_PLAYER_PASS_YDS": ("exp_output/PREGAME_SHADOW_PASSYDS", "snap_*.jsonl"),
}
# W180.6: cells whose only writer is the board chain. One file holds every cell, so rows are filtered on (market_type, band). Kept equal to
# market_type_registry.W180_6_BOARD_CELLS by tests/test_w180_6_whole_board.py.
B1H_BOARD_LEDGER = ("exp_output/BOARD_CHALLENGER", "BOARD_CHALLENGER.jsonl")
B1H_BOARD_CELLS = frozenset({(f"NFL_PLAYER_{s}", b) for s in ("ANYTIME_TD", "REC_YDS", "RECEPTIONS", "RUSH_YDS") for b in ("T1", "T2")}
                            | {("NBA_PLAYER_PRA", "T1"), ("NHL_TEAM_TOTAL", "T1")})
BOARD_TAIL_BYTES = 16 * 1024 * 1024      # a cell's rows are interleaved with every other board row
PASSYDS_SLOT_BAND = {"pre24h": "T1"}     # passyds_prekickoff_snapshot.SLOTS: only pre24h sits inside a band a registered cell has
PASSYDS_FILES = 3
B1H_UNMAPPED_FAMILIES = frozenset({"MLB_PLAYER_PROP_HITS"})


def _sport_of(market_type_name: str) -> str:
    return market_type_name.split("_", 1)[0]


def sport_last_starts(repo: Path, now: datetime) -> dict:
    """{sport: last scheduled start at or before now, or None} from the same schedule readers the silent-arms probe uses.
    A sport whose schedule cannot be read maps to the string 'unreadable', never to a guess."""
    sys.path.insert(0, str(repo / "src"))
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    fns = {"MLB": lambda: sa._mlb_starts(repo), "NFL": lambda: sa._nfl_starts(repo),
           "NBA": lambda: sa._nba_engine_starts(repo), "NHL": lambda: sa._nhl_starts(repo, now)}
    out: dict = {}
    for sp, fn in fns.items():
        try:
            past = [t for t in fn() if t <= now]
            out[sp] = max(past) if past else None
        except Exception:
            out[sp] = "unreadable"
    return out


def cell_ledger(repo: Path, mt_name: str, band: str) -> Optional[list]:
    """The live ledger path(s) for a cell from the exact-name map. None = no mapped root exists for this cell's sport (cannot be
    verified); [] = mapped roots exist and none holds a file of that exact name.
    W148.5: the name is tried as the enum name (NHL_MONEYLINE_T5.jsonl, the pre-game writers) AND lower case (nfl_moneyline_T5.jsonl: the NFL in-play
    writer files by the market type's VALUE). Linux file names are case-sensitive, so the upper-case-only lookup read every NFL in-play cell as 'no rows'
    whatever the directory held. Both are exact names, never a glob over a prefix (GG-892)."""
    from prediction_market_bot.io_jsonl import ledger_files
    if mt_name in B1H_UNMAPPED_FAMILIES:
        return None
    if mt_name in B1H_SPECIAL_LEDGERS:
        root, pat = B1H_SPECIAL_LEDGERS[mt_name]
        d = repo / root
        if not d.exists():
            return None
        files = ledger_files(d, pat)
        return files[-PASSYDS_FILES:] if mt_name == "NFL_PLAYER_PASS_YDS" else files
    if (mt_name, band) in B1H_BOARD_CELLS:
        root, pat = B1H_BOARD_LEDGER
        d = repo / root
        return ledger_files(d, pat) if d.exists() else None
    sp, found, mapped = _sport_of(mt_name), [], False
    for root, prefix in B1H_LEDGER_ROOTS:
        if prefix.startswith("NBAENG"):
            if sp != "NBA":
                continue
        elif prefix and not prefix.startswith(sp):
            continue
        d = repo / root
        if d.exists():
            mapped = True
            for nm in dict.fromkeys((mt_name, mt_name.lower())):
                found += ledger_files(d, f"{prefix}{nm}_{band}.jsonl")
    if not mapped:
        return None
    uniq: dict = {}
    for f in sorted(found):          # a case-insensitive filesystem (a Mac checkout) matches both spellings to ONE file: keep it once
        try:
            uniq.setdefault((f.stat().st_dev, f.stat().st_ino), f)
        except OSError:
            uniq.setdefault(("missing", str(f)), f)
    return list(uniq.values())


def cell_row_filter(mt_name: str, band: str):
    """None when every row of the cell's file(s) belongs to it; else row -> bool for the families whose file holds more than one cell."""
    if mt_name == "NBA_SAME_GAME_COMBO":
        from prediction_market_bot.pregame_shadow.bands import row_band
        return lambda r: row_band(r) == band
    if mt_name == "NFL_PLAYER_PASS_YDS":
        return lambda r: PASSYDS_SLOT_BAND.get(r.get("slot")) == band
    if (mt_name, band) in B1H_BOARD_CELLS:
        return lambda r: r.get("market_type") == mt_name and r.get("band") == band and not r.get("error")
    return None


def _last_row(files: list, until: datetime, row_ok=None, tail_bytes: int = 262144) -> tuple:
    """(newest row time <= until, that row's `mode`) across the files' tails. ``row_ok`` keeps only the rows that belong to the cell (one file, many
    cells); a filtered family reads a longer tail because its cell's rows are interleaved with the others'."""
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    best, mode = None, None
    for p in files:
        if not Path(p).exists():
            continue
        for ln in reversed(sa._tail_lines(Path(p), tail_bytes)):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if row_ok is not None and not row_ok(r):
                continue
            t = next((x for x in (sa._parse(r.get(k)) for k in ("ts_utc", "ts", "timestamp", "logged_at")) if x), None)
            if t and t <= until:
                if best is None or t > best:
                    best, mode = t, r.get("mode")
                break
    return best, mode


def classify_cells(cells: list, starts: dict, last_row_fn, grace_h: float = HONEST_GRACE_H, now: Optional[datetime] = None) -> dict:
    """cells: [(market_type_name, band_value, status_value)] the registry calls logging. last_row_fn(mt, band) -> 'unmapped' or
    (last_row_time_or_None, mode). Returns name lists: writing / stale / no_rows / unverifiable / out_of_season, and the same three for
    identity-copy cells. ``out_of_season`` (W148.5): an UNMAPPED cell of a sport with no game inside the window (``now`` given): nothing could be
    written, so it is neither silent nor unverifiable; it is not counted as writing either."""
    out: dict = {"writing": [], "stale": [], "no_rows": [], "unverifiable": [], "out_of_season": [],
                 "identity": {"writing": [], "stale": [], "no_rows": []}}
    for mt, band, _st in cells:
        name = f"{mt} / {band}"
        lr = last_row_fn(mt, band)
        if lr == "unmapped":
            sp_start = starts.get(_sport_of(mt))
            off = now is not None and _sport_of(mt) == "MLB" and (
                sp_start is None or (isinstance(sp_start, datetime) and now - sp_start > timedelta(hours=grace_h)))
            out["out_of_season" if off else "unverifiable"].append(name)
            continue
        last, mode = lr
        start = starts.get(_sport_of(mt))
        ident = band in IDENTITY_COPY_BANDS or mode == "flow_identity"
        if last is None:
            state = "no_rows"
        elif start == "unreadable":
            out["unverifiable"].append(name)
            continue
        elif start is None:
            state = "writing"           # the sport has had no game on its schedule yet: any row is current
        else:
            state = "writing" if last >= start - timedelta(hours=grace_h) else "stale"
        (out["identity"] if ident else out)[state].append(name)
    return out


def breadth_honest(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    src = "ledger files vs sport schedules (silent_arms readers); registry " + REGISTRY_SRC
    repo = Path(repo)
    now = now or datetime.now(timezone.utc)
    if not any((repo / r).exists() for r, _ in B1H_LEDGER_ROOTS):
        m = m_na("B1H", "n/a: no shadow ledger directory under this checkout (B1H is computed on the box, in distance_read)", src)
        m["value"] = "n/a"
        return [m]
    try:
        sys.path.insert(0, str(repo / "src"))
        from prediction_market_bot.c5_execution import market_type_registry as r
        logging = [(c.market_type.name, c.band.value, c.status.value) for c in r.MARKET_TYPE_REGISTRY.values()
                   if c.status.value in LOGGING or c.status.value == RULED_OUT_STATUS]
        total = len(r.MARKET_TYPE_REGISTRY)
        starts = sport_last_starts(repo, now)

        def last_row(mt, band):
            files = cell_ledger(repo, mt, band)
            if files is None:
                return "unmapped"
            ok = cell_row_filter(mt, band)
            tail = BOARD_TAIL_BYTES if (mt, band) in B1H_BOARD_CELLS else (4 * 1024 * 1024 if ok else 262144)
            return _last_row(files, now, ok, tail)
        c = classify_cells(logging, starts, last_row, now=now)
    except Exception as e:
        return [m_err("B1H", f"{type(e).__name__}: {e}", src)]
    idn = c["identity"]
    n_id = sum(len(v) for v in idn.values())
    val = (f"{len(c['writing'])} writing / {total} registered · {len(c['stale'])} stale · {len(c['no_rows'])} no rows · "
           f"{len(c['unverifiable'])} unverifiable (no ledger map) · {len(c['out_of_season'])} out of season (MLB, not counted) · "
           f"{n_id} identity-copy (not counted)")
    starts_txt = ", ".join(f"{k} {v.strftime('%m-%d %H:%MZ') if isinstance(v, datetime) else v}" for k, v in starts.items())
    m = m_ok("B1H", val, src, _iso(), note=f"WRITING = a row in the ledger newer than {HONEST_GRACE_H:g} h before the sport's last game start (W146.3). "
             f"Last game starts: {starts_txt}. Identity-copy cells (NFL FLOW) are shown, not counted.")
    m["detail"] = {**{k: c[k] for k in ("stale", "no_rows", "unverifiable", "out_of_season")}, "identity": idn}
    return [m]


# --------------------------------------------------------------------------- DEPTH
def classify_feature(f: str, manifest: dict) -> Optional[str]:
    for cls, names in manifest.get("exact_rules", {}).items():  # whole-name matches first (a bare "home" must not capture "home_*" team features)
        if f in names:
            return cls
    for cls in manifest["rule_order"]:
        if any(k in f for k in manifest["keyword_rules"][cls]):
            return cls
    return None


def depth_models(repo: Path, manifest: Optional[dict] = None) -> list[dict]:
    """Per model: {id, status, features, classes, qualitative, reason}. Mismatch with the declaration -> ERROR."""
    if manifest is None:
        manifest = json.loads((repo / MANIFEST_REL).read_text())
    rows = []
    for m in manifest["models"]:
        meta = repo / m["meta"]
        if not meta.exists():
            rows.append({"id": m["id"], "status": "UNAVAILABLE", "reason": f"{m['meta']} not present" + (" (VPS-only artifact)" if m.get("vps_only") else ""),
                         "source": m["meta"]})
            continue
        try:
            feats = list(json.loads(meta.read_text())[m["features_key"]])
        except Exception as e:
            rows.append({"id": m["id"], "status": "ERROR", "reason": f"cannot read {m['features_key']}: {e}", "source": m["meta"]})
            continue
        derived: dict[str, str] = {}
        unclassified = []
        for f in feats:
            c = classify_feature(f, manifest)
            (derived.__setitem__(f, c) if c else unclassified.append(f))
        got, decl = set(derived.values()), set(m["declared_classes"])
        errs = []
        if unclassified:
            errs.append(f"unclassifiable features {unclassified}")
        if got - decl:
            errs.append(f"model conditions on undeclared classes {sorted(got - decl)}")
        if decl - got:
            errs.append(f"declared classes absent from the model {sorted(decl - got)}")
        rows.append({"id": m["id"], "arm": m["arm"], "status": "ERROR" if errs else "OK", "reason": "; ".join(errs),
                     "features": len(feats), "classes": sorted(got), "declared": sorted(decl),
                     "qualitative": sum(1 for c in derived.values() if c == "qualitative"),
                     "source": m["meta"], "as_of": _mtime(meta)})
    return rows


def depth(repo: Path) -> list[dict]:
    try:
        manifest = json.loads((repo / MANIFEST_REL).read_text())
    except Exception as e:
        return [m_na(i, f"manifest unreadable: {e}", MANIFEST_REL) for i in ("D1", "D2")] + [d3(repo)]
    rows = depth_models(repo, manifest)
    all_classes = manifest["classes"]
    errs = [r for r in rows if r["status"] == "ERROR"]
    ok = [r for r in rows if r["status"] == "OK"]
    na = [r for r in rows if r["status"] == "UNAVAILABLE"]
    cls_txt = "; ".join(f"{r['id']}: {', '.join(r['classes']) or 'none'}" for r in ok)
    union = sorted({c for r in ok for c in r["classes"]})
    missing = [c for c in all_classes if c not in union]
    msrc = MANIFEST_REL + " + model metadata"
    if errs:
        d1 = m_err("D1", " | ".join(f"{r['id']}: {r['reason']}" for r in errs), msrc)
    elif not ok:
        d1 = m_na("D1", "no model metadata readable", msrc)
    else:
        d1 = m_ok("D1", f"{cls_txt}. Classes no live model conditions on: {', '.join(missing) or 'none'}", msrc,
                  max(r["as_of"] for r in ok), unavailable_models=[f"{r['id']} ({r['reason']})" for r in na])
    if ok:
        big = max(ok, key=lambda r: r["features"])
        d2 = m_ok("D2", f"{big['features']} ({big['id']}, {big['qualitative']} qualitative)", big["source"], big["as_of"],
                  note="largest readable pre-game feature set; " + (f"unreadable here: {', '.join(r['id'] for r in na)}" if na else "all models readable"))
    else:
        d2 = m_na("D2", "no model metadata readable", msrc)
    return [d1, d2, d3(repo)]


STATUS_LINE_RE = re.compile(r"^\*\*Status:?\*\*:?\s*(.*)$|^\*\*Status:\s*(.*)$", re.M)
LIVE_STATUS_RE = re.compile(r"\b(PROPOSED|ACCEPTED|FROZEN)\b")
ARM_RE = re.compile(r"^\*\*Arm:\*\*\s*(.+)$", re.M)
D3_DIRS = ("12_EXPLORATORY", "03_DECISIONS", "05_RESEARCH_EXPERIMENTS")


def _prereg_status(text: str) -> bool:
    """A pre-registration is live when its first `**Status:**` line (else its title) opens with PROPOSED|ACCEPTED|FROZEN."""
    m = STATUS_LINE_RE.search(text)
    head = (m.group(1) or m.group(2) or "")[:80] if m else (text.splitlines()[0] if text else "")
    return bool(LIVE_STATUS_RE.search(head))


def d3(repo: Path) -> dict:
    """Challenger pre-registrations, read from the pre-registration files themselves (GG-1100).

    A file counts when it sits under 12_EXPLORATORY/, 03_DECISIONS/ or 05_RESEARCH_EXPERIMENTS/, its name or its title
    (first line) says 'challenger', and its Status (the `**Status:**` line, else the title) opens PROPOSED, ACCEPTED or
    FROZEN. Arm from an `**Arm:**` line (else 'unspecified')."""
    src = "12_EXPLORATORY/ + 03_DECISIONS/ + 05_RESEARCH_EXPERIMENTS/ (pre-registrations naming a challenger, Status PROPOSED|ACCEPTED|FROZEN)"
    found: dict[str, list[str]] = defaultdict(list)
    newest = 0.0
    for sub in D3_DIRS:
        for p in sorted((repo / sub).rglob("*.md")) if (repo / sub).is_dir() else []:
            t = p.read_text(errors="replace")
            title = t.splitlines()[0] if t else ""
            if "challenger" not in p.name.lower() and "challenger" not in title.lower():
                continue
            if not _prereg_status(t):
                continue
            a = ARM_RE.search(t)
            found[a.group(1).strip() if a else "unspecified"].append(str(p.relative_to(repo)))
            newest = max(newest, p.stat().st_mtime)
    n = sum(len(v) for v in found.values())
    val = f"{n}" + (" (" + "; ".join(f"{a}: {len(v)}" for a, v in sorted(found.items())) + ")" if n else
                    " (no live challenger pre-registration found)")
    return m_ok("D3", val, src, _iso(newest) if newest else _iso(), files=sorted(x for v in found.values() for x in v))



# --------------------------------------------------------------------------- DEPTH D4 / D5 (ADR-0073, ADR-0075)
COMPONENTS_REL = "02_ARCHITECTURE_DESIGN/ARCHITECTURE_COMPONENTS.toml"
SEATS_REL = "02_ARCHITECTURE_DESIGN/SEATS"
SPORTS = ("nfl", "nba", "nhl", "mlb")
STAGES = ("aggregated", "interpreted", "applied")


def _toml(path: Path) -> dict:
    try:
        import tomllib
    except ModuleNotFoundError:  # python < 3.11: tomli if present, else the caller reports UNAVAILABLE
        import tomli as tomllib  # type: ignore
    return tomllib.loads(path.read_text())


def _exists(repo: Path, rel: str) -> bool:
    """A path counts only if it names a file that exists on this checkout. 'none'/empty never counts; nothing is guessed."""
    return bool(rel) and rel != "none" and (repo / rel).is_file()


def d4(repo: Path) -> list[dict]:
    """Engine stage per sport, from artifacts on disk: data layer, simulation scaffold, scaffold test."""
    src = COMPONENTS_REL + " [[engine]]"
    p = repo / COMPONENTS_REL
    if not p.is_file():
        return [m_na("D4", f"{COMPONENTS_REL} missing", src)]
    try:
        eng = {e["sport"]: e for e in _toml(p).get("engine", [])}
    except Exception as e:
        return [m_na("D4", f"cannot parse components file ({type(e).__name__})", src)]
    parts = []
    for s in SPORTS:
        e = eng.get(s, {})
        have = [k for k, lab in (("data_layer", "data layer"), ("engine", "engine scaffold"), ("engine_test", "scaffold test"))
                if _exists(repo, e.get(k, "none"))]
        parts.append(f"{s.upper()}: " + (" + ".join(lab for k, lab in (("data_layer", "data layer"), ("engine", "engine scaffold"),
                     ("engine_test", "scaffold test")) if k in have) or "none"))
    return [m_ok("D4", " · ".join(parts), src, _mtime(p))]


def d5(repo: Path) -> list[dict]:
    """(a) components per sport whose scaffold AND test exist on this checkout, of 8; (b) seat factors by stage per sport."""
    out: list[dict] = []
    p = repo / COMPONENTS_REL
    src_a = COMPONENTS_REL + " [[component]]"
    if not p.is_file():
        out.append(m_na("D5a", f"{COMPONENTS_REL} missing", src_a))
    else:
        try:
            comps = _toml(p).get("component", [])
            parts = []
            for s in SPORTS:
                rows = [c for c in comps if c["sport"] == s]
                ok = [c["component"] for c in rows if _exists(repo, c["scaffold"]) and _exists(repo, c["test"])]
                parts.append(f"{s.upper()} {len(ok)}/8" + (f" ({', '.join(ok)})" if ok else ""))
            out.append(m_ok("D5a", " · ".join(parts), src_a, _mtime(p)))
        except Exception as e:
            out.append(m_na("D5a", f"cannot read components ({type(e).__name__})", src_a))
    src_b = SEATS_REL + "/<sport>.toml [[factor]]"
    try:
        parts, newest = [], ""
        for s in SPORTS:
            sp = repo / SEATS_REL / f"{s}.toml"
            if not sp.is_file():
                parts.append(f"{s.upper()} no seat file")
                continue
            facs = _toml(sp).get("factor", [])
            if not facs:
                parts.append(f"{s.upper()} stub (no factors)")
                continue
            ok = [f for f in facs if f["stage"] == "none" or _exists(repo, f["evidence"]) or (repo / f["evidence"]).exists()]
            cnt = {st: sum(1 for f in ok if f["stage"] == st) for st in STAGES}
            parts.append(f"{s.upper()} " + "/".join(f"{cnt[st]} {st}" for st in STAGES) + f" of {len(facs)}")
            newest = max(newest, _mtime(sp))
        out.append(m_ok("D5b", " · ".join(parts), src_b, newest or _iso()))
    except Exception as e:
        out.append(m_na("D5b", f"cannot read seat files ({type(e).__name__})", src_b))
    return out


# --------------------------------------------------------------------------- EXECUTION (W136.4: the complete fill join)
BOX_D6_DIR = "04_EXECUTION/BOX_TASKS/results"   # every box task result (d6_read, fill_join_read) lands here
STALE_DAYS = 7          # a row whose source ran more than this long ago prints STALE in its value
FILL_JOIN_GLOB = "*_fill_join_read.md"
BOOK_TOP = 10           # books printed per measure in the text table; --json carries every book the result file lists
_RAN_RE = re.compile(r"^- ran: (\S+)", re.M)
_EXIT_RE = re.compile(r"^- exit code: (\d+)", re.M)
_N = r"[+-]?\d+(?:\.\d+)?|-"
_FJ_BODY = (
    r"placed\s+(?P<placed>\d+)\s+unres\s+(?P<unres>\d+)\s+filled\s+(?P<filled>\d+)\s+"
    r"\(full\s+(?P<full>\d+)/part\s+(?P<part>\d+)\)\s+rate\s+(?P<rate>" + _N + r")\s+n(?P<rate_n>\d+)\s+\|\s+"
    r"settled\s+(?P<settled>\d+)\s+E2\s+(?P<e2b>" + _N + r")/(?P<e2a>" + _N + r")\s+\(n(?P<e2n>[\d.]+)\)\s+\|\s+"
    r"E3 win fills\s+(?P<w_f>" + _N + r")\s+n(?P<n_f>\d+)\s+vs non-fills\s+(?P<w_n>" + _N + r")\s+n(?P<n_n>\d+)\s*$")
_FJ_LINE_RE = re.compile(r"^(?:ALL\s+)?(?P<name>\S+)\s+" + _FJ_BODY)
# W152.4 (GG-2064): the earned-leaf taker's own row ("TAKER NFL spread earned-leaf taker  placed ..."); a name with spaces, so its own pattern
_FJ_TAKER_RE = re.compile(r"^TAKER\s+(?P<name>.+?)\s+" + _FJ_BODY)
_FJ_HEAD_RE = re.compile(r"^fill join (\S+)\s+epoch (\S+)", re.M)
_FJ_PULL_RE = re.compile(r"venue fills pulled (\d+) in (\d+) pages complete=(\w+).*?settlements (\d+) complete=(\w+)", re.S)
_FJ_JOINED_RE = re.compile(r"orders joined (\d+)")
_FJ_BOOKS_RE = re.compile(r"^books total (\d+)", re.M)
_FJ_UNRES_RE = re.compile(r"orders before that horizon \(unresolvable\) (\d+)")


def _f(v: str) -> Optional[float]:
    return None if v == "-" else float(v)


def parse_fill_join(text: str) -> Optional[dict]:
    """Parse one box result file of fill_join_read (results/<stem>_fill_join_read.md; the script's render text). Returns
    {ran, read_utc, epoch, all, sports{}, books[], joined, fills_complete, settlements_complete, books_total, unresolvable}
    or None for anything that is not a complete, successful read (exit != 0, no ran line, no header, no ALL line)."""
    ran, ex = _RAN_RE.search(text), _EXIT_RE.search(text)
    if not ran or not ex or ex.group(1) != "0":
        return None
    try:
        datetime.strptime(ran.group(1), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    head = _FJ_HEAD_RE.search(text)
    if not head:
        return None
    sports: dict[str, dict] = {}
    books: list[dict] = []
    takers: list[dict] = []
    allrow: Optional[dict] = None
    in_books = False
    for line in text.splitlines():
        if line.startswith("TOP ") and "BOOKS" in line:
            in_books = True
            continue
        mt = _FJ_TAKER_RE.match(line)
        m = mt or _FJ_LINE_RE.match(line)
        if not m:
            continue
        g = m.groupdict()
        row = {"placed": int(g["placed"]), "unresolved": int(g["unres"]), "filled": int(g["filled"]),
               "filled_full": int(g["full"]), "filled_partial": int(g["part"]), "fill_rate": _f(g["rate"]),
               "fill_rate_n": int(g["rate_n"]), "settled": int(g["settled"]), "E2_before_fees": _f(g["e2b"]),
               "E2_after_fees": _f(g["e2a"]), "E2_contracts": float(g["e2n"]), "E3_win_fills": _f(g["w_f"]),
               "E3_n_fills": int(g["n_f"]), "E3_win_nonfills": _f(g["w_n"]), "E3_n_nonfills": int(g["n_n"])}
        if mt:
            takers.append({"book": g["name"], **row})
        elif line.startswith("ALL"):
            allrow = row
        elif in_books:
            books.append({"book": g["name"], **row})
        else:
            sports[g["name"]] = row
    if allrow is None:
        return None
    pull, joined, nb, un = (_FJ_PULL_RE.search(text), _FJ_JOINED_RE.search(text), _FJ_BOOKS_RE.search(text),
                            _FJ_UNRES_RE.search(text))
    return {"ran": ran.group(1), "read_utc": head.group(1), "epoch": head.group(2), "all": allrow, "sports": sports, "books": books, "taker": takers,
            "joined": int(joined.group(1)) if joined else None,
            "fills_complete": (pull.group(3) == "True") if pull else None,
            "settlements_complete": (pull.group(5) == "True") if pull else None,
            "books_total": int(nb.group(1)) if nb else len(books),
            "unresolvable": int(un.group(1)) if un else None}


def newest_box_result(repo: Path, pattern: str, parse) -> Optional[tuple[str, dict]]:
    """Newest successful box-task result matching ``pattern``, by the box's own 'ran' time (stems are not monotonic)."""
    best: Optional[tuple[str, dict]] = None
    for f in glob.glob(str(repo / BOX_D6_DIR / pattern)):
        try:
            r = parse(Path(f).read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            continue
        if r and (best is None or r["ran"] > best[1]["ran"]):
            best = (str(Path(f).relative_to(repo)), r)
    return best


def _age_days(ran: str, now: Optional[datetime] = None) -> int:
    t = datetime.strptime(ran, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return ((now or datetime.now(timezone.utc)) - t).days


def stale_prefix(ran: str, now: Optional[datetime] = None) -> str:
    """'STALE (source ran <ran>, N d old > 7 d) - ' when the source is older than STALE_DAYS, else ''. One rule for every row
    that reads a box result (D6, E1, E2, E3)."""
    age = _age_days(ran, now)
    return f"STALE (source ran {ran}, {age} d old > {STALE_DAYS} d) - " if age > STALE_DAYS else ""


def _pct(v: Optional[float]) -> str:
    return "n/a" if v is None else f"{100 * v:.1f}%"


def _usd(v: Optional[float]) -> str:
    return "n/a" if v is None else f"${v:+.3f}"


def _e1(b: dict) -> str:
    return f"{b['filled']} / {b['placed']} filled = {_pct(b['fill_rate'])} (n={b['fill_rate_n']}, {b['unresolved']} unresolved)"


def _e2(b: dict) -> str:
    return (f"{_usd(b['E2_before_fees'])} before / {_usd(b['E2_after_fees'])} after fees per filled contract "
            f"(n={b['E2_contracts']:g} contracts, {b['settled']} settled orders)")


def _e3(b: dict) -> str:
    return f"fills {_pct(b['E3_win_fills'])} (n={b['E3_n_fills']}) vs non-fills {_pct(b['E3_win_nonfills'])} (n={b['E3_n_nonfills']})"


def execution(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """E1 / E2 / E3 from ONE source: the newest successful box fill_join_read (every post-epoch demo arm order joined to the venue's
    fills and settlements; fees from the venue or the exact schedule). Per sport (and ALL) on the headline, per book (sport / family /
    arm / side) beneath. Nothing is read from the old MLB paper sidecars."""
    src_pat = f"{BOX_D6_DIR}/<UTC>_fill_join_read.md"
    box = newest_box_result(repo, FILL_JOIN_GLOB, parse_fill_join)
    if box is None:
        why = f"no successful box fill_join_read result under {BOX_D6_DIR}/ (run the fill_join_read box task)"
        return [m_na(i, why, src_pat) for i in ("E1", "E2", "E3")]
    rel, r = box
    pre = stale_prefix(r["ran"], now)
    warn = []
    if r["fills_complete"] is False or r["settlements_complete"] is False:
        warn.append("INCOMPLETE JOIN (fills/settlements paging did not finish)")
    if r["unresolvable"]:
        warn.append(f"{r['unresolvable']} orders predate the venue's fill horizon (left out of every rate)")
    ctx = f" [fill join read {r['read_utc']}, {r['joined']} orders joined, epoch {r['epoch']}" + ("; " + "; ".join(warn) if warn else "") + "]"
    out = []
    for mid, fmt in (("E1", _e1), ("E2", _e2), ("E3", _e3)):
        head = " · ".join([f"ALL: {fmt(r['all'])}"] + [f"{s}: {fmt(b)}" for s, b in r["sports"].items()])
        if r.get("taker"):  # W152.4: the earned-leaf taker is its own row, never inside ALL / a sport / a book (D14, GG-2064)
            head += " · OWN ROW, not in ALL: " + " · ".join(f"{t['book']}: {fmt(t)}" for t in r["taker"])
        books = [f"{b['book']}: {fmt(b)}" for b in r["books"]]
        notes = [f"book {x}" for x in books[:BOOK_TOP]]
        if r["books_total"] > BOOK_TOP:
            notes.append(f"... {r['books_total'] - BOOK_TOP} more books in the source ({len(books)} listed there; all in --json)")
        out.append(m_ok(mid, pre + head + ctx, rel, r["ran"], books_detail=notes, books=books, stale=bool(pre)))
    return out


# --------------------------------------------------------------------------- COUNTERFACTUAL (W155.2; outside E1-E3)
CF_LABEL = "COUNTERFACTUAL - production prints, NOT execution evidence (GG-527); in no E1-E3 row and no H-EXEC-4 row."
CF_GLOB = "*_prod_counterfactual_fill_read.md"
_CF_JSON_RE = re.compile(r"^SUMMARY_JSON: (\{.*\})\s*$", re.M)


def parse_cf(text: str) -> Optional[dict]:
    """One successful box prod_counterfactual_fill_read result with its SUMMARY_JSON line -> {ran, s}; None otherwise."""
    ran, ex = _RAN_RE.search(text), _EXIT_RE.search(text)
    if not ran or not ex or ex.group(1) != "0":
        return None
    try:
        datetime.strptime(ran.group(1), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    m = _CF_JSON_RE.search(text)
    if not m:
        return None
    try:
        s = json.loads(m.group(1))
    except ValueError:
        return None
    return {"ran": ran.group(1), "s": s} if isinstance(s, dict) and "families" in s else None


def counterfactual(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """COUNTERFACTUAL: per family, the share of sampled demo arm orders for which PRODUCTION printed at or through our limit during the rest
    (rule a) and a print at least our size (rule b), pooled over arms; a family whose match rate is under 50% reads 'no counterfactual'.
    Never an E1-E3 or H-EXEC-4 input (GG-527). The label comes first, whether or not a result exists."""
    src_pat = f"{BOX_D6_DIR}/<UTC>_prod_counterfactual_fill_read.md"
    box = newest_box_result(repo, CF_GLOB, parse_cf)
    if box is None:
        m = m_na("CF", f"no successful box prod_counterfactual_fill_read result under {BOX_D6_DIR}/ (TO RUN: the window files it)", src_pat)
        m["label"] = CF_LABEL
        return [m]
    rel, r = box
    s = r["s"]
    parts = []
    for f, fam in sorted(s["families"].items()):
        mt = f"{100 * fam['matched'] / fam['sampled']:.0f}%" if fam["sampled"] else "-"
        if not fam.get("counterfactual"):
            parts.append(f"{f} no counterfactual (match {mt}, n={fam['sampled']})")
            continue
        n = a = b = 0
        for k, c in s.get("cells", {}).items():
            if k.split("/", 1)[0] == f:
                n, a, b = n + c["n"], a + c["a"], b + c["b"]
        parts.append(f"{f} match {mt} · a {100 * a / n:.0f}% b {100 * b / n:.0f}% (n={n})" if n else f"{f} match {mt} · no read orders")
    val = (stale_prefix(r["ran"], now) + f"{s.get('sampled', 0)} sampled of {s.get('orders', 0)} orders {s.get('from')}..{s.get('to')}: " + "; ".join(parts)
           + " · a = production print at or through our limit in the rest, b = a print >= our size")
    m = m_ok("CF", val, rel, r["ran"], families=s["families"])
    m["label"] = CF_LABEL
    return [m]


# --------------------------------------------------------------------------- PROOF
EXPECT_REL = "12_EXPLORATORY/NFL_FIRST_LOOK_EXPECTATIONS.md"
MODAL_RE = re.compile(r"Vs market, every cell:\**\s*([A-Z][A-Z ]+?)\s*≈\s*(\d+)%")


def proof(repo: Path) -> list[dict]:
    cdir = repo / "exp_output" / "CALIBRATION"
    files = sorted(cdir.glob("engine_*.json")) if cdir.is_dir() else []
    src = "exp_output/CALIBRATION/engine_<UTC>.json"
    if not files:
        na = "no calibration-engine output present (VPS-only artifact)"
        return [m_na("P1", na, src), m_na("P2", na, src), m_na("P3", na, src)]
    f = files[-1]
    try:
        d = json.loads(f.read_text())
        cells = d["cells"]
    except Exception as e:
        return [m_err(i, f"engine file unreadable: {e}", f"exp_output/CALIBRATION/{f.name}") for i in ("P1", "P2", "P3")]
    s = f"exp_output/CALIBRATION/{f.name}"
    as_of = d.get("generated") or _mtime(f)
    scored = [c for c in cells if c.get("release") and c.get("verdict")]
    verdicts = [c for c in cells if c.get("verdict")]
    p1 = m_ok("P1", f"{len(scored)} / {len(cells)}", s, as_of, note="cells released at a scored look / cells the engine tracks")
    def _hyp(v) -> int:   # engine files carry a dict; older/flattened ones a bare label string. W112.2: a losing look closes a hypothesis, no arm
        label = v.get("verdict") if isinstance(v, dict) else v
        routing = (v.get("routing") if isinstance(v, dict) else None) or {}
        return len(routing.get("closed_hypotheses", ["EXP"] if label == "RULED_OUT" else []))
    closed_hyp = sum(_hyp(c["verdict"]) for c in verdicts)
    closed_cells = registry_closed_cells(repo)
    p2 = m_ok("P2", f"{len(verdicts)} verdicts, routed ({closed_hyp} closed hypotheses, 0 closed arms, {closed_cells if closed_cells is not None else '?'} closed cells)", s, as_of,
              note="W112.2 (ADR-0077/0078; DOCTRINE 1b): a losing look closes that hypothesis (parked for R&D) and no arm; the cell stays SHADOW and keeps logging; the frozen label is unchanged")
    dates = sorted((c["projection"]["date"], c["cell"]) for c in cells if (c.get("projection") or {}).get("date"))
    if not dates:
        return [p1, p2, m_na("P3", "engine projects no first-look date", s)]
    nxt = dates[0][0]
    n_same = sum(1 for x in dates if x[0] == nxt)
    ep = repo / EXPECT_REL
    modal = ""
    if ep.exists() and (mm := MODAL_RE.search(ep.read_text())):
        modal = f"; pre-registered modal outcome ({EXPECT_REL}): {mm.group(1).strip()} ~{mm.group(2)}%"
    else:
        modal = f"; modal outcome UNAVAILABLE ({EXPECT_REL} missing or unparseable)"
    return [p1, p2, m_ok("P3", f"{nxt} ({n_same} cell(s), e.g. {dates[0][1]}){modal}", s, as_of)]


# --------------------------------------------------------------------------- DEPTH D6 (ADR-0077)


def parse_box_d6(text: str) -> Optional[dict]:
    """Parse one box task result file (results/<stem>_d6_read.md). Returns {ran, summary} or None when the file is not a
    complete, successful d6_read (exit code != 0, no ran line, output cut off by the 60 KB cap, or no 'd6' block)."""
    ran, ex = _RAN_RE.search(text), _EXIT_RE.search(text)
    if not ran or not ex or ex.group(1) != "0":
        return None
    # the box may print a "[mem-wait] ..." line before the JSON (12-23: that line hid two fresh reads and D6 stayed at 12-04)
    fence = re.search(r"```[a-z]*\n(?:\[[^\n]*\n)*(\{.*\})\s*\n```", text, re.S)
    if not fence:
        return None
    try:
        doc = json.loads(fence.group(1))
        d6doc = doc["d6"]
        if "built" not in d6doc and "missing_exactly_one_layer" in doc:  # a read from before 12-23: wired + the cells that lack only layer 5
            d6doc["built"] = d6doc["wired"] + sum(m["missing"].startswith("5 ") for m in doc["missing_exactly_one_layer"])
        int(d6doc["wired"]), int(d6doc["registered"])
        datetime.strptime(ran.group(1), "%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, KeyError, TypeError):
        return None
    return {"ran": ran.group(1), "read_utc": doc.get("read_utc"), "summary": d6doc, "ledger_rows": doc.get("ledger_rows"),
            "arm_order_rows": doc.get("arm_order_rows")}


def newest_box_d6(repo: Path) -> Optional[tuple[str, dict]]:
    """Newest successful box d6_read by the box's own 'ran' time (not the file name: stems are not monotonic)."""
    best: Optional[tuple[str, dict]] = None
    for f in glob.glob(str(repo / BOX_D6_DIR / "*_d6_read.md")):   # never matches *_d6_trace_read.md
        try:
            r = parse_box_d6(Path(f).read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            continue
        if r and (best is None or r["ran"] > best[1]["ran"]):
            best = (str(Path(f).relative_to(repo)), r)
    return best


def _d6_parts(sm: dict) -> str:
    return " · ".join(f"{s} {d['wired']}/{d['registered']} (layers 1-7: {'/'.join(map(str, d['per_layer']))})"
                      for s, d in sorted(sm["by_sport"].items()))


def _d6_built(sm: dict) -> str:
    """Built (every layer but the net one) reported apart from winning (operator 12-23 17:26 PT: judged at optimum, not before)."""
    return f"BUILT {sm['built']} / {sm['registered']} (six layers present, profit not asked) · of those with a positive held-out net: " if "built" in sm else ""


def _l5_basis(sm: dict) -> str:
    """W143.1: layer 5 wording. Older box results (pre-W142.5) carry no layer5 fields: say so rather than invent a count."""
    l5 = sm.get("layer5_cells")
    if not l5:
        return " · layer 5: this read predates the W142.5 net rule (games-based count, not comparable)"
    return (f" · layer 5 = held-out net per arm after costs, basis {sm.get('layer5_basis', 'theoretical')} (shadow rows, not fills): cells with a "
            f"profitable leaf {l5['profitable']} / scored {l5['scored']} / games-logged {l5['games']} (games never pass)")


def d6(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """D6, ONE number (W129.5): the newest box d6_read (real arm orders, fills and shadow-ledger rows), dated. The repo-static count
    (coverage.d6_layers on leaf_map.json with no orders / fills / box rows, so layers 6-7 are 0 by construction) is printed beside it,
    labelled static, and is never the headline when a box read exists."""
    static_src = "src/prediction_market_bot/decision_trees/coverage.py d6_layers + leaf_map.json (static)"
    static, static_err = None, None
    sys.path.insert(0, str(repo / "src"))
    try:
        from prediction_market_bot.decision_trees import coverage
        static = coverage.d6_summary(coverage.d6_layers())
    except Exception as e:
        static_err = f"{type(e).__name__}: {e}"
    box = newest_box_d6(repo)
    if box is None:
        if static is None:
            return [m_na("D6", f"no box d6_read result and static count failed ({static_err})", static_src)]
        return [m_ok("D6", f"NO BOX READ - repo-static only (layers 6-7 read 0 by construction): {static['wired']} / {static['registered']} "
                           f"cells wired · " + _d6_parts(static) + _l5_basis(static), static_src, _mtime(lm) if (lm := repo / "src/prediction_market_bot/decision_trees/leaf_map.json").exists() else _iso())]
    rel, r = box
    sm = r["summary"]
    age = _age_days(r["ran"], now)
    note = f"box d6_read ran {r['ran']} ({age} d old), {r.get('arm_order_rows')} arm-order rows, {r.get('ledger_rows')} ledger rows"
    if static is not None:
        side = f"repo-static {static['wired']} / {static['registered']} (no orders / fills / box rows; layers 6-7 = 0 by construction, NOT the D6 number)"
        if static["registered"] != sm["registered"]:
            side += f"; REGISTRY MISMATCH box {sm['registered']} vs repo {static['registered']} (box checkout is behind or ahead of this commit)"
    else:
        side = f"repo-static UNAVAILABLE ({static_err})"
    return [m_ok("D6", stale_prefix(r["ran"], now) + _d6_built(sm) + f"{sm['wired']} / {sm['registered']} cells wired ({note}) · " + _d6_parts(sm) + _l5_basis(sm) + f" | {side}", rel, r["ran"])]


# --------------------------------------------------------------------------- PRIZE (W137.6)
CAPACITY_GLOB = "*_capacity_read.md"
PRIZE_BANKROLL = "10000"  # scenario knob, labelled as such in the row


def parse_capacity(text: str) -> Optional[dict]:
    """One successful box capacity_read result with a usable `fills` section -> {ran, cap}; None otherwise (exit != 0, no JSON, no fills)."""
    ran, ex = _RAN_RE.search(text), _EXIT_RE.search(text)
    if not ran or not ex or ex.group(1) != "0":
        return None
    try:
        datetime.strptime(ran.group(1), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    m = re.search(r"```\n(?:\[[^\n]*\n)*(\{.*\})\s*```", text, re.S)  # the box wraps stdout as ```\n<json>\n\n```
    if not m:
        return None
    try:
        cap = json.loads(m.group(1))
    except ValueError:
        return None
    f = cap.get("fills")
    if not isinstance(f, dict) or "arm_sport" not in f:
        return None
    return {"ran": ran.group(1), "cap": cap}


def prize(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """PRIZE: dollars per DAY at the $10k scenario bankroll (1% stake, $25 event cap: SCENARIO KNOBS), summed over every cell with a
    depth row, = opportunities/day x measured fill rate x contracts x filled-contract net (capacity_ceiling, W137.6). Point, 90%
    interval, cells judged. A ceiling, not a sizing rule: Kelly stays 0."""
    src_pat = f"{BOX_D6_DIR}/<UTC>_capacity_read.md"
    box = newest_box_result(repo, CAPACITY_GLOB, parse_capacity)
    if box is None:
        return [m_na("PRIZE", f"no successful box capacity_read result with fills under {BOX_D6_DIR}/ (run the capacity_read box task)", src_pat)]
    rel, r = box
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import capacity_ceiling as cc
    rows = cc.ceiling_rows(r["cap"], float(PRIZE_BANKROLL))
    used = [x for x in rows if x.get("usd_per_day") is not None]
    pt = sum(x["usd_per_day"] for x in used)
    lo = sum(x["usd_per_day_low"] for x in used)
    hi = sum(x["usd_per_day_high"] for x in used)
    f = r["cap"]["fills"]
    span = " (spans 0)" if lo < 0 < hi else ""
    val = (stale_prefix(r["ran"], now) + f"${pt:,.0f}/day [${lo:,.0f}, ${hi:,.0f}]{span} at ${int(PRIZE_BANKROLL):,} (scenario knobs: 1% stake, $25 event cap) "
           f"· cells judged {f.get('cells_judged', 0)} / {f.get('cells_total', 0)} with fills · {len(used)} cells priced, "
           f"{len(rows) - len(used)} without a net · ceiling, not a sizing rule; Kelly 0")
    return [m_ok("PRIZE", val, rel, r["ran"], usd_per_day=round(pt, 2), low=round(lo, 2), high=round(hi, 2),
                 cells_judged=f.get("cells_judged", 0))]


# --------------------------------------------------------------------------- PROOF throughput (W147.3)
CALENDAR_REL = "04_EXECUTION/PROOF_CALENDAR.md"
THRU_WINDOW_DAYS = 56          # the window the rate is counted over, from the calendar's own read date: 8 weeks
THRU_SPORTS = ("NFL", "NFLQB", "NBA", "NHL", "MLB")
_CAL_READ_RE = re.compile(r"from the box read of (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)")
_CAL_DATE_RE = re.compile(r"^(?:n=\d+ \(\d+ left\): )?(\d{4}-\d{2}-\d{2})")


def parse_calendar(text: str) -> Optional[dict]:
    """PROOF_CALENDAR.md (generated, never hand-edited) -> {read: ISO ts of the box read, tests: [{id, sport, open, next_look}]}.
    next_look = the earliest dated look strictly AFTER the read day among the second-look and projected-look cells (a date on or before
    the read day is a look already reached); None when no dated look exists. A closed hypothesis / retired row is open=False."""
    m = _CAL_READ_RE.search(text)
    if not m:
        return None
    read = m.group(1)
    read_day = read[:10]
    tests = []
    for line in text.splitlines():
        if not line.startswith("| ") or line.startswith("| Hypothesis") or line.startswith("|---"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split(" | ")]
        if len(c) < 9:
            continue
        ident, what, judged_n, second, proj = c[0], c[1], c[4], c[5], c[6]
        closed = proj.upper().startswith(("CLOSED", "HYPOTHESIS CLOSED")) or judged_n.lower() == "closed"
        first = ident.split("_", 1)[0]          # engine cells are <SPORT>_<...>; frozen EXP rows (EXP-041 ...) have no sport prefix
        dates = [mm.group(1) for mm in (_CAL_DATE_RE.match(second), _CAL_DATE_RE.match(proj)) if mm and mm.group(1) > read_day]
        tests.append({"id": ident, "sport": first if first in THRU_SPORTS else "FROZEN_EXP", "open": not closed,
                      "next_look": min(dates) if dates and not closed else None})
    return {"read": read, "tests": tests} if tests else None


def throughput_by_sport(cal: dict, window_days: int = THRU_WINDOW_DAYS) -> dict:
    """Per sport: open tests, tests with a dated next look, looks falling inside `window_days` of the calendar's read day, the rate per
    week over that window, and the soonest next look. A look is when a test reaches its pre-registered n and is scored: it is a count of
    scored looks the data can produce, the real limit on proof; it is not a count of verdicts and says nothing about their direction."""
    from datetime import date, timedelta
    read_day = date.fromisoformat(cal["read"][:10])
    end = (read_day + timedelta(days=window_days)).isoformat()
    out: dict = {}
    for t in cal["tests"]:
        if not t["open"]:
            continue
        b = out.setdefault(t["sport"], {"open_tests": 0, "dated_next_look": 0, "looks_in_window": 0, "next_look": None, "undated": 0})
        b["open_tests"] += 1
        if t["next_look"] is None:
            b["undated"] += 1
            continue
        b["dated_next_look"] += 1
        if t["next_look"] <= end:
            b["looks_in_window"] += 1
        if b["next_look"] is None or t["next_look"] < b["next_look"]:
            b["next_look"] = t["next_look"]
    for b in out.values():
        b["looks_per_week"] = round(b["looks_in_window"] / (window_days / 7.0), 2)
    return out


def calendar_text(repo: Path) -> tuple[Optional[str], str]:
    """(calendar markdown, source label). W151.3: THRU read STALE (source ran 31 d old) because the only source was the committed
    PROOF_CALENDAR.md, which a person regenerates; the box's checkout held the 11-05 file on 12-06. When a newer proof_calendar_read
    result is on disk (newest by the blob's own `generated` time, never by stem) the calendar is rendered from it, in memory, by
    proof_calendar.render: the same text the generator writes. Falls back to the committed file; never raises."""
    path = repo / CALENDAR_REL
    committed = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else None  # ledger-read-ok: one generated markdown table, ~60 KB
    have = _CAL_READ_RE.search(committed).group(1) if committed and _CAL_READ_RE.search(committed) else ""
    try:
        sys.path.insert(0, str(repo / "scripts"))
        sys.path.insert(0, str(repo / "src"))
        import proof_calendar as pc
        p = pc.newest_blob_path(repo)
        if p is not None and (pc.result_generated(p) or "") > have:
            return pc.render(pc.load_blob_file(p), repo), f"{CALENDAR_REL} regenerated in memory from {p.name}"
    except Exception:
        pass
    return committed, CALENDAR_REL


def throughput(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """THRU (PROOF, W147.3): judged tests per week per sport and each test's next look date, from the generated PROOF_CALENDAR. A forward
    count of scored looks the data can produce, per sport: the real limit on how fast proof arrives. STALE when the calendar's box read
    is over 7 days old (its dates were projected from that read; a date before today is a look to re-read, not a look taken)."""
    path = repo / CALENDAR_REL
    text, source = calendar_text(repo)
    if text is None:
        return [m_na("THRU", f"{CALENDAR_REL} missing (generated by scripts/proof_calendar.py from the proof_calendar_read box task)", CALENDAR_REL)]
    cal = parse_calendar(text)
    if cal is None:
        return [m_err("THRU", "PROOF_CALENDAR.md has no 'box read of <UTC>' header or no test rows", CALENDAR_REL)]
    by = throughput_by_sport(cal)
    now_day = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d")
    parts = []
    for sp in THRU_SPORTS + ("FROZEN_EXP",):
        b = by.get(sp)
        if not b:
            continue
        nxt = b["next_look"] or "none dated"
        due = " (before today: re-read)" if b["next_look"] and b["next_look"] < now_day else ""
        parts.append(f"{sp} {b['looks_per_week']}/wk ({b['looks_in_window']} of {b['open_tests']} open tests look within {THRU_WINDOW_DAYS // 7} wk; next {nxt}{due}; {b['undated']} undated)")
    ran = cal["read"]
    val = stale_prefix(ran, now) + "scored looks per week, " + " · ".join(parts)
    tests = [{k: t[k] for k in ("id", "sport", "next_look")} for t in cal["tests"] if t["open"]]
    return [m_ok("THRU", val, source, ran, by_sport=by, tests=tests,
                 note=f"window = {THRU_WINDOW_DAYS} days from the calendar's own box read; a look is a test reaching its pre-registered n; descriptive of data arrival, not of any verdict")]


# --------------------------------------------------------------------------- PROOF power (W151.3, P3)
POWER_LOOKS_DAYS = 28          # "judged tests per week" is counted over the last 4 weeks
SPORT_RE = re.compile(r"\b(NFL|NBA|NHL|MLB)\b")
ISO_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
POWER_ARTIFACTS = ("12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json", "12_EXPLORATORY/leaf_map_v2/LEAF_MAP_V2_FWD_LOOKS.json")
SD_TEXT_RE = re.compile(r"\bsd (\d+\.\d+)")


def earliest_iso(s: Any) -> Optional[str]:
    """The earliest decision date a test row states, as ISO; None when it states none ("weekly from 12-10", "no own clock",
    "end of the 2030 season"). A row of the form "<base> + N / r wk = <date> at 100% fill" is dated by the date AFTER the '='."""
    if not isinstance(s, str):
        return None
    if " = " in s:
        s = s.split(" = ", 1)[1]
    m = ISO_RE.search(s)
    return m.group(0) if m else None


def power_sport(test_id: str, given: Optional[str] = None) -> str:
    """The sport a test row belongs to: its own `sport` field, else the first sport named in its id, else ALL (cross-sport)."""
    if given:
        return given
    m = SPORT_RE.search(test_id)
    return m.group(1) if m else "ALL"


def power_rows(tbl: dict, mde_fn) -> list[dict]:
    """One record per open test from stepback_w150_1.build's table (tests + carried calendar rows). `mde_fn(sd, n, deff)` is the
    smallest |net| per contract the judged n can detect (look_power_note.mde: common rule 4). sd is the PREREG's or the published
    measurement's, never computed from forward rows; a row with no stated sd has no MDE (None), and says so."""
    out = []
    for t in tbl["tests"]:
        n = t["judged_n"] if isinstance(t["judged_n"], (int, float)) else None
        sd, deff = t.get("sd"), t.get("deff") or 1.0
        out.append({"id": t["id"], "sport": power_sport(t["id"], t.get("sport")), "unit": t["unit"], "judged_n": n, "n_now": t.get("n_now"),
                    "n_now_asof": t.get("asof_n"), "per_week": t.get("per_week"), "earliest": earliest_iso(t.get("earliest")),
                    "earliest_text": t.get("earliest"), "this_season": bool(t.get("this_season")), "status": t.get("status"),
                    "sd": sd, "deff": deff, "mde": (mde_fn(sd, n, deff) if (sd and n) else None)})
    for c in tbl["carried"]:
        n = c["judged_n"] if isinstance(c["judged_n"], (int, float)) else None
        m = SD_TEXT_RE.search(str(c.get("judged_n_src", "")))
        sd = float(m.group(1)) if m else None
        out.append({"id": c["id"], "sport": power_sport(c["id"]), "unit": c["unit"], "judged_n": n, "n_now": None, "n_now_asof": None,
                    "per_week": None, "earliest": earliest_iso(c.get("earliest")), "earliest_text": c.get("earliest"),
                    "this_season": bool(c.get("this_season")), "status": "CALENDAR", "sd": sd, "deff": 1.0,
                    "mde": (mde_fn(sd, n, 1.0) if (sd and n) else None)})
    for r in out:
        r["decides_this_season"] = bool(r["this_season"] and r["earliest"])
    return out


def judged_looks_by_sport(repo: Path, now: datetime, days: int = POWER_LOOKS_DAYS) -> dict:
    """Scored looks (one per leaf / family entry) recorded in the last `days` days, per sport, from the committed look artifacts' own
    `scored_at`. Reads dates and keys only. The sport is the key's second field (FAM|NFL|NFL_MONEYLINE)."""
    cut = (now - timedelta(days=days)).strftime("%Y-%m-%d")
    out: dict = defaultdict(int)
    for rel in POWER_ARTIFACTS:
        p = repo / rel
        if not p.exists():
            continue
        for k, v in json.loads(p.read_text()).get("looks", {}).items():  # ledger-read-ok: small committed look file (<100 KB)
            at = str(v.get("scored_at", ""))[:10]
            parts = k.split("|")
            if at >= cut and len(parts) > 1:
                out[parts[1]] += 1
    return dict(out)


def _day(iso: str, asof: str) -> str:
    return iso[5:] if iso[:4] == asof[:4] else iso


def power_lines(rows: list[dict], looks: dict, asof: str, days: int = POWER_LOOKS_DAYS) -> list[str]:
    """The sitrep form, one line per sport: "NFL: 3 of 10 open tests decide this season; first 12-14; scored looks last 4 wk: 45 (11.2/wk)"."""
    lines = []
    for sp in ("NFL", "NBA", "NHL", "MLB", "ALL"):
        mine = [r for r in rows if r["sport"] == sp]
        if not mine:
            continue
        dec = sorted(r["earliest"] for r in mine if r["decides_this_season"])
        first = f"first {_day(dec[0], asof)}" if dec else "none dated"
        k = looks.get(sp, 0)
        who = sp if sp != "ALL" else "ALL (cross-sport)"
        lines.append(f"{who}: {len(dec)} of {len(mine)} open tests decide this season; {first}; scored looks last {days // 7} wk: {k} ({k / (days / 7):.1f}/wk)")
    return lines


def power_test_lines(rows: list[dict]) -> list[str]:
    def f(x, spec="%g"):
        return "n/a" if x is None else spec % x
    out = []
    for r in sorted(rows, key=lambda r: (r["sport"], r["earliest"] or "9", r["id"])):
        now = "n/a" if r["n_now"] is None else f"{r['n_now']:g}" + (f" as of {r['n_now_asof']}" if r["n_now_asof"] else "")
        out.append(f"{r['sport']:4} {r['id'][:46]:46} | unit {r['unit'][:34]} | judged n {f(r['judged_n'])} | now {now} | {f(r['per_week'], '%.1f')}/wk | "
                   f"earliest {r['earliest'] or (r['earliest_text'] or 'none')[:30]} | season {'Y' if r['decides_this_season'] else 'N'} | "
                   + ("this n can only show |net| >= %.2f (sd %s%s)" % (r["mde"], r["sd"] if r["sd"] is None else "%.3f" % r["sd"],
                                                                            "" if r["deff"] == 1 else f", design factor {r['deff']:g}") if r["mde"] is not None
                      else "no |net| stated (no sd in its PREREG or measurement)"))
    return out


def power(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """POWER (PROOF P3, W151.3): per sport, how many open tests can decide this season and the first date, scored looks per week over the
    last 4 weeks; per open test its unit, judged n, n now, accrual, earliest decision date, season Y/N and the smallest |net| its judged n can
    detect. It imports stepback_w150_1.build (the W150.1 table), never copies it; counts and dates only, never a forward outcome."""
    now = now or datetime.now(timezone.utc)
    sys.path.insert(0, str(repo / "scripts"))
    sys.path.insert(0, str(repo / "src"))
    import proof_calendar as pc
    blob_path = pc.newest_blob_path(repo)
    if blob_path is None:
        return [m_na("POWER", "no proof_calendar_read result with a blob on disk (counts per sport come from it)", pc.RESULTS_REL)]
    import look_power_note as lp          # imports stepback_w150_1 (its functions, not copies)
    S = lp.S
    asof = now.date()
    blob, note = S.load_blob(str(blob_path))
    looks = S.leaf_look_stats(str(repo / "12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json"))
    reach_t, ratios = S.leaf_reach(str(repo / "12_EXPLORATORY/evidence_design/power_calendar.json"), asof)
    ex4 = S.exec4_counts(str(repo / "12_EXPLORATORY/edge_location/exec_fills/look_1_obf.json"))
    tbl = S.build(asof, blob, note, looks, reach_t, ratios, ex4, {})
    rows = power_rows(tbl, lp.mde)
    lines = power_lines(rows, judged_looks_by_sport(repo, now), asof.isoformat())
    ran = blob["generated"]
    dec = sum(1 for r in rows if r["decides_this_season"])
    val = stale_prefix(ran, now) + f"{dec} of {len(rows)} open tests can decide this season; per sport, then per test, below"
    m = m_ok("POWER", val, f"{blob_path.name} + 12_EXPLORATORY/edge_location/power_ledger/stepback_w150_1.py", ran, tests=rows, by_sport_lines=lines,
             note="counts, dates and PREREG / published sd only; the smallest |net| is (z_a + z_b) sd / sqrt(n / design factor), 80% power one-sided 0.05; "
                  "n now is as of the date shown on its row (hand-carried from a committed look or read, not live)")
    m["lines"] = lines + [""] + power_test_lines(rows)
    return [m]


# --------------------------------------------------------------------------- RUNNING R1 / R2 (W153.3)
def running(repo: Path, now: Optional[datetime] = None) -> list[dict]:
    """R1 = running / built per phase x kind (never pooled), R2 = every off / not-writing item with its gate and age.
    Source: the box readback (scripts/running_inventory_read.py, W170.7) over the committed inventory, the order streams, the board producers and
    the ``*_install`` keys. A component with no readback is UNKNOWN, never running."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import running_inventory as ri
    src = f"{ri.INVENTORY_REL} + scripts/running_inventory_read.py (box row times, file times, crontab)"
    inv_p = Path(repo) / ri.INVENTORY_REL
    if not inv_p.exists():
        return [m_na("R1", f"{ri.INVENTORY_REL} missing (python3 scripts/running_inventory.py --write)", src),
                m_na("R2", "no inventory", src)]
    import running_inventory_read as rr
    res, basis = rr.current(Path(repo), now)
    lines = rr.r1_by_kind(res["items"])
    r1 = m_ok("R1", " | ".join(" ".join(ln.split(" running ·")[0].split()[1:]) for ln in lines), src, _iso(),
              note="running / built per kind, never pooled; running = a readback shows a row inside B1H's grace window (GG-2013)")
    r1["lines"] = lines + [f"basis: {basis}"]
    r2rows = ri.r2_rows(res)
    r2 = m_ok("R2", f"{len(r2rows)} off or not writing", src, _iso())
    r2["lines"] = ri.r2_lines(r2rows, 10)
    return [r1, r2]


# --------------------------------------------------------------------------- assemble/render
def compute(repo: Path | str = REPO) -> dict:
    repo = Path(repo)
    ms: list[dict] = []
    for fn in (breadth, breadth_honest, depth, d4, d5, d6, execution, counterfactual, proof, prize, throughput, power, running):
        try:
            ms.extend(fn(repo))
        except Exception as e:  # one broken source never blanks the table
            ms.append(m_err(fn.__name__, f"{type(e).__name__}: {e}", fn.__name__))
    return {"generated": _iso(), "repo": repo.name, "measures": ms}


def render(res: dict) -> str:
    lines = [f"DISTANCE TO OPTIMUM — computed {res['generated']} (alarm-only; values only from sources, never typed)"]
    for m in res["measures"]:
        v = m["value"] if m["status"] == "OK" else f"{m['status']}: {m.get('reason')}"
        if m.get("label"):  # W155.2: a labelled measure prints its label FIRST (the counterfactual is outside E1-E3)
            v = f"{m['label']} {v}"
        lines.append(f"  {m['id']:3} {v}")
        lines.append(f"      source: {m['source']} · as of {m['as_of'] or 'n/a'}")
        for k in ("stale", "no_rows", "unverifiable", "out_of_season"):
            if m.get("detail", {}).get(k):
                lines.append(f"      {k}: " + "; ".join(m["detail"][k]))
        for k, v in (m.get("detail", {}).get("identity") or {}).items():
            if v:
                lines.append(f"      identity-copy {k}: " + "; ".join(v))
        for ln in m.get("lines") or []:
            lines.append(f"      {ln}")
        for k in ("unavailable", "unavailable_models", "books_detail"):
            if m.get(k):
                lines.append(f"      unavailable: {'; '.join(m[k])}" if k != "books_detail" else "\n".join(f"      {x}" for x in m[k]))
    return "\n".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any measure is ERROR (off by default; alarm-only)")
    a = ap.parse_args(argv)
    res = compute(a.repo)
    print(json.dumps(res, indent=1) if a.json else render(res))
    return 1 if a.strict and any(m["status"] == "ERROR" for m in res["measures"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
