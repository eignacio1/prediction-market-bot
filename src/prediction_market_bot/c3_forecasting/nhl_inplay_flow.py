"""C3 -- NHL in-play FLOW adjustment for the T4NHL-FLOW band (W146.3, EXP-NHLINPLAY-003).

FLOW = the part of the Kalshi mid's recent move that the arithmetic price (T4NHL-ARITH) does NOT explain, shrunk and capped, added to
the arithmetic price:

    resid   = (mid_now - mid_then) - (p_arith_now - p_arith_then)        # same market, ``then`` ~ K_MIN minutes ago
    adj     = clip(SHRINK * resid, -CAP, +CAP)
    p_flow  = clip(p_arith_now + adj, EPS, 1 - EPS)

A goal or a penalty moves BOTH terms (the arithmetic price sees the state change), so they cancel; what is left is the market moving
on something the state arithmetic cannot see (a lineup / injury / momentum read, or flow). Mechanism and arm: EXP-NHLINPLAY-003.

K_MIN, SHRINK and CAP are FIXED in the pre-registration before any row exists. They are not fitted, here or anywhere. Changing one is a
new experiment id, not an edit. No history for the market (first passes of a game, a gap longer than the lookback tolerance) means NO
row: the pricer never writes an identity copy of ARITH under the FLOW name.

The history is its own small state (``data/shadow/nhl_inplay/_flow_history.json``): per ticker, the last few (epoch, mid, p_arith)
samples inside the lookback horizon, pruned every pass. It is never rebuilt from a ledger. Evaluate-and-log only: no order imports.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

EXPERIMENT = "EXP-NHLINPLAY-003"
BAND = "T4NHL-FLOW"
ENV_FLAG = "PM_NHL_INPLAY_FLOW"
HISTORY_FILE = "_flow_history.json"

# ---- FROZEN in the pre-registration (EXP-NHLINPLAY-003). Not fitted. ----
K_MIN = 10.0            # lookback, minutes
K_TOL_MIN = 3.0         # a usable ``then`` sample is K_MIN +/- K_TOL_MIN old; the one nearest K_MIN is used
SHRINK = 0.25           # fraction of the unexplained move carried into the price
CAP = 0.03              # largest adjustment, in probability points (either sign)
EPS = 0.001             # same clamp as the ARITH pricer
# ---- bounds on the state file (memory and disk), not parameters of the hypothesis ----
KEEP_MIN = K_MIN + K_TOL_MIN + 2.0    # samples older than this can never be a ``then``: dropped
MAX_SAMPLES_PER_TICKER = 12           # 2-minute polls over KEEP_MIN is ~8; the cap is a backstop against a runaway poll rate
IDLE_DROP_MIN = 30.0                  # a ticker with no sample for this long (game over) is dropped whole


def enabled(env) -> bool:
    return str(env.get(ENV_FLAG, "")).strip().lower() in ("1", "on", "true", "yes")


def pick_then(samples: list, now_ts: float) -> Optional[tuple]:
    """The sample whose age is closest to K_MIN inside K_MIN +/- K_TOL_MIN, or None. A sample is (epoch_s, mid, p_arith)."""
    best, best_gap = None, None
    for s in samples:
        age = (now_ts - s[0]) / 60.0
        gap = abs(age - K_MIN)
        if gap <= K_TOL_MIN and (best_gap is None or gap < best_gap):
            best, best_gap = s, gap
    return best


def flow_price(p_arith: float, mid: float, samples: list, now_ts: float) -> Optional[dict]:
    """The FLOW price and its parts, or None when there is no usable lookback sample (no row, never an identity copy)."""
    then = pick_then(samples, now_ts)
    if then is None:
        return None
    resid = (mid - then[1]) - (p_arith - then[2])
    adj = max(-CAP, min(CAP, SHRINK * resid))
    p = min(max(p_arith + adj, EPS), 1.0 - EPS)
    return {"p_yes": p, "p_arith": p_arith, "flow_resid": resid, "flow_adj": p - p_arith, "flow_adj_uncapped": SHRINK * resid,
            "flow_capped": abs(SHRINK * resid) > CAP, "flow_k_min_actual": round((now_ts - then[0]) / 60.0, 3),
            "flow_mid_then": then[1], "flow_p_arith_then": then[2], "flow_k_min": K_MIN, "flow_shrink": SHRINK, "flow_cap": CAP}


def record(history: dict, ticker: str, now_ts: float, mid: float, p_arith: float) -> None:
    """Append this pass's sample for a ticker, then prune that ticker (age and count)."""
    s = [x for x in history.get(ticker, []) if (now_ts - x[0]) / 60.0 <= KEEP_MIN and x[0] != now_ts]
    s.append([now_ts, mid, p_arith])
    history[ticker] = s[-MAX_SAMPLES_PER_TICKER:]


def prune(history: dict, now_ts: float) -> dict:
    """Drop every ticker that has had no sample for IDLE_DROP_MIN (the game is over), and out-of-horizon samples of the rest."""
    out = {}
    for t, s in history.items():
        s = [x for x in s if (now_ts - x[0]) / 60.0 <= KEEP_MIN]
        if s and (now_ts - s[-1][0]) / 60.0 <= IDLE_DROP_MIN:
            out[t] = s[-MAX_SAMPLES_PER_TICKER:]
    return out


def load_history(root: Path) -> dict:
    p = Path(root) / HISTORY_FILE
    try:
        d = json.loads(p.read_text()) if p.exists() else {}  # ledger-read-ok: the bounded flow-history state file (<= ~0.5 MB, pruned every pass), not a ledger
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_history(root: Path, history: dict) -> int:
    """Write the state; returns its size in bytes (reported every pass, so the file's growth is a number, not a hope)."""
    p = Path(root) / HISTORY_FILE
    p.parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(history, sort_keys=True, separators=(",", ":"))
    p.write_text(txt)
    return len(txt.encode())
