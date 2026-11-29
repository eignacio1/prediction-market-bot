"""H-DEPTH-PAM-5 frozen scorer (W132.3), exactly as 12_EXPLORATORY/pam_archetype/PREREG.md sections 4-5 specify.

NOT RUN ON 2026-27 ROWS in W132.3: the first look is at judged n = 1,100 games (end of 2026-27). ``judge`` refuses to issue a
verdict below that, whatever the rows say. Unit-tested on SYNTHETIC rows only (tests/test_pam5_score.py).

A row (one per player-game, stat, threshold) is a dict:
  game_id, stat in {points, rebounds, assists, threes}, y (0/1 outcome), p_s (S's p_yes, logged), player_arch (id or
  "unclassified"), opp_anchor ("anchor" | "none"), and either ``p_cross`` (already priced) or the keys ``cross_prob`` needs.
The challenger's probability is priced by ``cross_prob(row, factor)``; the engine-backed version is
``NBAEnginePropsArchetype.cross_p_yes`` (same game draws, same strike code, mean x factor).

D = LL(S) - LL(cross) per row; positive means the cross is better. The verdict statistic is a log-loss difference on an INPUT;
it is not money, and the factor is applied in the tree only when scored per leaf on net after costs (ADR-0077).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Callable, Iterable, Mapping, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.quant import inference as INF   # noqa: E402

FROZEN_PATH = ROOT / "12_EXPLORATORY" / "pam_archetype" / "factors_frozen.json"
FROZEN_SHA256 = "b7e51d99a53a60ebe2232903b771ad5a5c632fd54bb1cabd81190002117570cc"   # PREREG s4 freeze line
STATS = ("points", "rebounds", "assists", "threes")
JUDGED_N_GAMES = 1100            # PREREG s5: MDE 0.000538 at this n; no earlier look is a verdict
BOOT_B, BOOT_SEED, BOOT_ALPHA = 2000, 20261125, 0.10      # 90% game-clustered bootstrap
MIN_STATS_POSITIVE = 3
EPS = 1e-4                       # same clip as the engine's p_yes


def load_table(path: Path = FROZEN_PATH, expected_sha: str = FROZEN_SHA256) -> dict:
    """Load the frozen factor table; raise if its sha256 is not the one frozen in PREREG s4."""
    raw = Path(path).read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != expected_sha:
        raise ValueError(f"factor table sha256 {got} != frozen {expected_sha}: refusing to score (PREREG s4)")
    return json.loads(raw)


def factor_for(table: Mapping, stat: str, arch: str, anchor: str) -> float:
    """Cell, else the archetype-only row, else 1.0 (S unchanged) - same fallback as scripts/pam_pit_factor_table.py."""
    t = table["stats"][stat]
    c = t["cells"].get(f"{arch}|{anchor}")
    if c is not None:
        return float(c["f"])
    a = t["arch_only"].get(arch)
    return float(a["f"]) if a is not None else 1.0


def log_loss(p: float, y: int) -> float:
    p = min(max(float(p), EPS), 1 - EPS)
    return -(math.log(p) if y else math.log(1 - p))


def row_d(p_s: float, p_cross: float, y: int) -> float:
    return log_loss(p_s, y) - log_loss(p_cross, y)


def score_rows(rows: Iterable[Mapping], table: Mapping,
               cross_prob: Optional[Callable[[Mapping, float], Optional[float]]] = None) -> list[dict]:
    """Attach factor, p_cross and d to each row. Rows whose challenger cannot be priced are dropped and COUNTED by the caller."""
    out = []
    for r in rows:
        f = factor_for(table, r["stat"], r["player_arch"], r["opp_anchor"])
        pc = r.get("p_cross")
        if pc is None and cross_prob is not None:
            pc = cross_prob(r, f)
        if pc is None:
            continue
        out.append({**r, "factor": f, "p_cross": pc, "d": row_d(r["p_s"], pc, int(r["y"]))})
    return out


def _by_game(scored: Iterable[Mapping]) -> dict[str, list[float]]:
    g: dict[str, list[float]] = {}
    for r in scored:
        g.setdefault(str(r["game_id"]), []).append(r["d"])
    return g


def _interval(scored: list[Mapping]) -> tuple[float, float, float]:
    return INF.cluster_bootstrap(_by_game(scored), b=BOOT_B, seed=BOOT_SEED, alpha=BOOT_ALPHA)


def decide(d: float, lo: float, positive_stats: int) -> str:
    """PREREG s5. NOT SUPPORTED: D <= 0 or fewer than 3 of 4 stats positive. SUPPORTED: interval wholly above zero and
    >= 3 of 4 stats positive. UNDERPOWERED: D > 0 with the interval including 0."""
    if not d > 0 or positive_stats < MIN_STATS_POSITIVE:
        return "NOT SUPPORTED"
    return "SUPPORTED" if lo > 0 else "UNDERPOWERED"


def judge(scored: list[Mapping], sd_game: Optional[float] = None, min_games: int = JUDGED_N_GAMES) -> dict:
    """Primary verdict + secondary reports. Refuses below ``min_games`` distinct games (the judged n)."""
    games = {str(r["game_id"]) for r in scored}
    n_games = len(games)
    if n_games < min_games:
        return {"verdict": "NOT JUDGED", "reason": f"{n_games} games < judged n {min_games} (PREREG s5: no earlier look is a verdict)",
                "n_games": n_games, "n_rows": len(scored)}
    d, lo, hi = _interval(scored)
    per_stat = {}
    for s in STATS:
        rs = [r for r in scored if r["stat"] == s]
        if not rs:
            per_stat[s] = {"d": float("nan"), "n_rows": 0}
            continue
        m, slo, shi = _interval(rs)
        p = INF.pooled_cluster_test([(str(r["game_id"]), r["d"]) for r in rs], b=BOOT_B, seed=BOOT_SEED)["p_one_sided"]
        per_stat[s] = {"d": m, "lo": slo, "hi": shi, "p_one_sided": p, "n_rows": len(rs)}
    present = [s for s in STATS if per_stat[s]["n_rows"]]
    bh = INF.benjamini_hochberg([per_stat[s]["p_one_sided"] for s in present], q=0.10) if present else []
    for s, flag in zip(present, bh):
        per_stat[s]["bh_q10"] = flag
    positive = sum(1 for s in STATS if per_stat[s]["n_rows"] and per_stat[s]["d"] > 0)
    verdict = decide(d, lo, positive)
    cells: dict[str, list] = {}
    for r in scored:
        cells.setdefault(f"{r['stat']}|{r['player_arch']}|{r['opp_anchor']}", []).append(r["d"])
    out = {"verdict": verdict, "D": d, "ci90": [lo, hi], "n_games": n_games, "n_rows": len(scored), "stats_positive": positive,
           "per_stat": per_stat, "rebounds_only_d": per_stat["rebounds"].get("d"),
           "by_cell": {k: {"d": sum(v) / len(v), "n": len(v)} for k, v in sorted(cells.items())},
           "brier_s": sum((r["p_s"] - r["y"]) ** 2 for r in scored) / len(scored),
           "brier_cross": sum((r["p_cross"] - r["y"]) ** 2 for r in scored) / len(scored)}
    if verdict == "UNDERPOWERED" and d > 0:
        mde = INF.mde_paired(sd_game, n_games) if sd_game else None
        out["n_games_needed"] = math.ceil(n_games * (mde / d) ** 2) if mde else None
    return out


if __name__ == "__main__":
    print(__doc__)
    print("Library only: run it from a judging script at judged n; it refuses below", JUDGED_N_GAMES, "games.")
