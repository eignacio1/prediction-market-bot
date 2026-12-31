"""W183.2: the questions of a game-line choice, answered the SAME way for the table and the live row. No order, no network.

``ladder_gap``: this line's mid minus the line a probit fit of the game's OTHER lines implies. ``gap_se``: a declared width of our price
(0.15 of a standard deviation on the game's mean), not a measured one; no leaf cuts on it.

``live`` (switch ``PM_ONE_MACHINE``, default OFF) answers a live row and reads its cell in ``choices/<sport>_lines.json``. It logs; it
decides nothing that any order job reads. Our price comes from the SHARED saved game (``board_draws``), never from the row's ``p_yes``.
No saved game, or one centred on the market's line, leaves ``gap`` unanswered."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from statistics import NormalDist
from typing import Optional

SWITCH = "PM_ONE_MACHINE"
ROOT = Path(__file__).resolve().parents[3]
CHOICES = Path(__file__).resolve().parent / "choices"
DRAWS = ROOT / "exp_output" / "BOARD_DRAWS"  # the challenger's saved games
LEAD_SWITCH = "PM_BOARD_SECOND_LEADS"        # W188.1, default OFF: which sports' choices read the second price; running it is PM_BOARD_SECOND_PRICE
SECOND_DRAWS = ROOT / "exp_output" / "BOARD_DRAWS_SECOND"
MAX_LINE_AGE_S = 90 * 60          # another line's mid older than this is not "now"
TAIL_BYTES = 400_000
_GAMES: dict = {}                 # (path, mtime) -> (draws, weights or None, why no price); one game at a time is held
_LINES: dict = {}                 # (path, size) -> {ticker: (ts, mid)}
_FILES: dict = {}                 # (path, mtime) -> choices document

_N = NormalDist()
MEAN_SE = 0.15


def _z(p: float) -> float:
    return _N.inv_cdf(min(max(float(p), 0.005), 0.995))


def gap_se(p: float) -> float:
    return MEAN_SE * _N.pdf(_z(p))


def implied(points: list, x: float) -> Optional[float]:
    """``points``: [(threshold, P(quantity > threshold))] from the OTHER lines. Least-squares probit line read at ``x``; None with
    fewer than two thresholds or a ladder that does not fall."""
    if len({k for k, _ in points}) < 2:
        return None
    zs = [(float(k), _z(p)) for k, p in points]
    mk, mz = sum(k for k, _ in zs) / len(zs), sum(z for _, z in zs) / len(zs)
    b = sum((k - mk) * (z - mz) for k, z in zs) / sum((k - mk) ** 2 for k, _ in zs)
    return None if b >= 0 else _N.cdf(mz + b * (x - mk))


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "on", "true", "yes")


def _choices(sport: str, root: Path) -> Optional[dict]:
    """The one file this block writes. Player and parlay files in the same folder ask other questions and are not read here."""
    from prediction_market_bot.decision_trees import one_machine as OM

    p = Path(root) / f"{sport.lower()}_lines.json"
    if not p.exists():
        return None
    key = (str(p), p.stat().st_mtime_ns)
    if key not in _FILES:
        d = json.loads(p.read_text(encoding="utf-8"))  # ledger-read-ok: a small committed file
        if OM.check_choices(d):
            raise ValueError(f"{p.name}: {OM.check_choices(d)[0]}")
        _FILES[key] = d
    return _FILES[key]


def _game(game_key: str, root: Path):
    """(draws, weights, why). ``why`` set = there is no price of OURS for this game."""
    from prediction_market_bot.board_draws import own_centre as OC
    from prediction_market_bot.board_draws import store

    path = Path(store.path_for(str(root), *game_key.split(":", 1)))
    if not path.exists():
        return None, None, "no saved game"
    key = (str(path), path.stat().st_mtime_ns)
    if key not in _GAMES:
        _GAMES.clear()
        d = store.load(str(root), game_key)
        if d is None:
            got = (None, None, "no saved game")
        elif "market_anchor" not in d.inputs_stamp:
            got = (d, None, None)
        else:  # football's saved games sit on the market's line: ours is the same games re-centred on our own margin
            margin, total = OC.our_margin(d), OC.market_total(d)
            if margin is None or total is None:
                got = (d, None, "saved game sits on the market line and carries no margin of ours")
            else:
                rw = OC.reweight(d, margin, total)
                got = (d, rw["w"], None) if rw["ess"] >= OC.MIN_ESS else (d, None, "too few games left after re-centring")
        _GAMES[key] = got
    return _GAMES[key]


def _default_root(game_key: str) -> Path:
    """The second price's saved game only with the LEAD switch naming the sport and never older than the first pass's."""
    want = os.environ.get(LEAD_SWITCH, "").strip().lower()          # "on" = every sport, or a list: "nhl,nfl"
    if want != "on" and game_key.split(":", 1)[0] not in {w.strip() for w in want.split(",")}:
        return DRAWS
    from prediction_market_bot.board_draws import store

    try:
        first, second = (Path(store.path_for(str(r), *game_key.split(":", 1))) for r in (DRAWS, SECOND_DRAWS))
        return SECOND_DRAWS if second.stat().st_mtime >= (first.stat().st_mtime if first.exists() else 0) else DRAWS
    except OSError:
        return DRAWS


def our_price(ticker: str, draws_root: Optional[Path] = None) -> tuple:
    """(p of YES, model id, as_of, why none)."""
    from prediction_market_bot.board_draws import legs as L
    from prediction_market_bot.board_draws import price as P

    leg = L.parse_ticker(ticker)
    if leg.kind is None:
        return None, None, None, f"leg: {leg.reason}"
    d, w, why = _game(leg.game_key, Path(draws_root) if draws_root else _default_root(leg.game_key))
    if why:
        return None, getattr(d, "model_id", None), None, why
    if w is not None and leg.kind == "total":   # re-centring sets OUR margin and keeps the market's total: a team total is then part ours, a total is not
        return None, d.model_id, str(d.as_of), "the total is still the market's"
    got = P.price_leg(d, leg, w)
    return got["p"], d.model_id, str(d.as_of), None if got["p"] is not None else str(got["reason"])


def _age_ok(then: Optional[str], now: Optional[str]) -> bool:
    try:
        a, b = (datetime.fromisoformat(str(x).replace("Z", "+00:00")) for x in (then, now))
        return 0 <= (b - a).total_seconds() <= MAX_LINE_AGE_S
    except (TypeError, ValueError):
        return False


def _tail(path: str) -> dict:
    try:
        size = os.path.getsize(path)
    except OSError:
        return {}
    if (path, size) not in _LINES:
        out = {}
        with open(path, "rb") as fh:  # ledger-read-ok: the last TAIL_BYTES only
            fh.seek(max(size - TAIL_BYTES, 0))
            data = fh.read().splitlines()
        for line in data[1:] if size > TAIL_BYTES else data:
            try:
                r = json.loads(line)
                out[r["market_ticker"]] = (r["ts_utc"], float(r["mid"]))
            except Exception:  # noqa: BLE001
                continue
        for k in [k for k in _LINES if k[0] == path]:
            del _LINES[k]
        _LINES[(path, size)] = out
    return _LINES[(path, size)]


def ladder_gap_of(ticker: str, mid: float, others: dict) -> Optional[float]:
    """``mid`` minus what ``others`` {ticker: mid}, the game's other lines as known at that minute, imply. Pure."""
    from prediction_market_bot.board_draws import legs as L

    me = L.parse_ticker(ticker)
    if me.kind not in ("ml", "spread", "total", "team_total"):
        return None
    want = "spread" if me.kind == "ml" else me.kind
    points = []
    for t, m in others.items():
        o = L.parse_ticker(t)
        if t == ticker or o.kind != want or o.game_key != me.game_key or o.period != me.period or (want == "team_total" and o.side != me.side):
            continue
        k = o.line - 0.5
        if want == "spread":  # every spread rung as a point on the HOME margin
            points.append((k, m) if o.side == "home" else (-k, 1.0 - m))
        else:
            points.append((k, m))
    if me.kind in ("ml", "spread"):
        x = 0.0 if me.kind == "ml" else (me.line - 0.5 if me.side == "home" else -(me.line - 0.5))
        q = implied(points, x)
        q = q if q is None or me.side == "home" else 1.0 - q
    else:
        q = implied(points, me.line - 0.5)
    return None if q is None else float(mid) - q


def ladder_gap(row: dict, ledger_path: Optional[str] = None) -> Optional[float]:
    """This line's mid minus what the game's OTHER lines say, from the last rows written for them (this cell's file, and the spread
    or puck-line cell's for a moneyline), none older than MAX_LINE_AGE_S."""
    from prediction_market_bot.board_draws import legs as L

    me = L.parse_ticker(row["market_ticker"])
    if me.kind not in ("ml", "spread", "total", "team_total"):
        return None
    base = os.environ.get("PM_SHADOW_DIR", os.path.join("exp_output", "PREGAME_SHADOW"))
    sport, mt, band = str(row.get("sport", "")), str(row.get("market_type", "")), row.get("band")
    path = ledger_path or os.path.join(base, f"{sport}_{mt}_{band}.jsonl")
    if me.kind == "ml":
        line_type = "NHL_PUCK_LINE" if sport.upper() == "NHL" else f"{sport.upper()}_SPREAD"
        path = os.path.join(base, f"{sport}_{line_type}_{band}.jsonl")
    others = {t: mid for t, (ts, mid) in _tail(path).items() if _age_ok(ts, row.get("ts_utc"))}
    return ladder_gap_of(row["market_ticker"], row["mid"], others)


_TODAY: dict = {}                 # (sport, choices as_of, night files) -> today's choices


def _today(doc: dict, sport: str, choices_root: Path) -> dict:
    from prediction_market_bot.decision_trees.arm_costs import fresh as FRESH

    files = tuple((p.name, p.stat().st_mtime_ns) for p in sorted(Path(FRESH.NIGHTS_DIR).glob("*.jsonl")))
    key = (sport.lower(), str(choices_root), doc.get("as_of"), str(FRESH.NIGHTS_DIR), files)
    if key not in _TODAY:
        _TODAY.clear()
        _TODAY[key] = FRESH.today(doc, sport, FRESH.NIGHTS_DIR)
    return _TODAY[key]


def live(row: dict, prev_mid: Optional[float] = None, ledger_path: Optional[str] = None, *,
         draws_root: Optional[Path] = None, choices_root: Path = CHOICES) -> Optional[dict]:
    """The logged block for a game-line row, or None when no choices cell covers it. Raises on a defect; the caller keeps its own try."""
    from prediction_market_bot.decision_trees import one_machine as OM

    sport, market, band = str(row.get("sport", "")), str(row.get("market_type", "")).lower(), str(row.get("band"))
    doc = _choices(sport, choices_root)
    if not doc or f"{market}|{band}" not in doc["cells"]:
        return None
    mid = float(row["mid"])
    answers = {"price": mid, "spread": float(row["yes_ask"]) - float(row["yes_bid"]),
               "move": None if prev_mid is None else mid - float(prev_mid), "hours": row.get("horizon_hours_to_start"),
               "ladder_gap": ladder_gap(row, ledger_path)}
    p, model_id, as_of, why = our_price(row["market_ticker"], draws_root)
    answers["gap"], answers["gap_se"] = (None, None) if p is None else (p - mid, gap_se(p))
    from prediction_market_bot.decision_trees.arm_costs import fresh as FRESH

    frozen = OM.choose(doc, market, band, answers)
    got = OM.choose(_today(doc, sport, choices_root), market, band, answers) if FRESH.enabled() else frozen
    pick = got and got["pick"]
    if got and not doc["cells"][f"{market}|{band}"]["leaves"][got["leaf"]]["when"]:
        pick = "NO_BET"                        # W187.4: a leaf with no price of ours never carries a bet
    out = {"pick": pick, "leaf": got and got["leaf"], "answers": {k: None if v is None else round(float(v), 4) for k, v in answers.items()},
            "our_p": None if p is None else round(p, 4), "price_model": model_id, "price_as_of": as_of, "no_price": why,
            "choices_as_of": doc.get("as_of"), "orders": "off"}
    if FRESH.enabled() and got:                # the row says the frozen worth, today's worth and the nights behind it
        out["worth"] = {"frozen_pick": frozen["pick"], "arms": {
            arm: {"frozen": x["fresh"]["frozen"], "today": x["net"], "nights": x["fresh"]["nights"], "on": x["fresh"]["on"]}
            for arm, x in got["arms"].items() if x and "fresh" in x}}
    return out
