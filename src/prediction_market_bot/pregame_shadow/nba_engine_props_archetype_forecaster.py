"""H-DEPTH-PAM-5 forward arm (W130.4): EXP-047-S unchanged, plus the player archetype x opponent archetype cell for every
row, written to ``reasons``. p_yes is S's probability, bit for bit: the matchup-cross calibration is applied at JUDGING time
from a frozen factor table committed before the first 2026-27 row (12_EXPLORATORY/pam_archetype/PREREG.md section 4), so
this arm can never drift from S and places no order. EVALUATE-AND-LOG only. ``lookup(name, team, game_date)`` returns
(top archetype id or None, mixture weight of that archetype); it reads PIT records with ``known_at`` <= game_date."""
from __future__ import annotations

import dataclasses
import hashlib
import json
from datetime import datetime
from typing import Callable, Optional, Tuple

from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
from prediction_market_bot.pregame_shadow import nba_engine_props_shrunk_forecaster as SH
from prediction_market_bot.pregame_shadow.contract import PregameForecast

MODEL_ID = "nba_engine_v2_props_pam5_archetype_cell_w130_4"
ANCHOR = "PRF-9"
ANCHOR_MIN_W = 0.5
MODEL_SHA256 = hashlib.sha256(json.dumps(dict(base=SH.MODEL_SHA256, rule="s_prob_plus_archetype_cell", anchor=ANCHOR,
                                              anchor_w=ANCHOR_MIN_W), sort_keys=True).encode()).hexdigest()
Lookup = Callable[[str, str, str], Tuple[Optional[str], float]]


def make_pit_lookup(pit_root, name_map: dict, norm_name: Callable[[str], str], counts: Optional[dict] = None) -> Lookup:
    """Point-in-time archetype lookup (W132.3). For a game date ``d`` it reads ONLY records with ``recorded_at`` <= d and
    ``effective_from`` <= d < ``effective_until`` (``known_at=d`` in ``PamStore.as_of``): never a later snapshot. Every
    call is counted in ``counts`` as ``classified`` or ``unclassified_no_name`` (name not in name_map) /
    ``unclassified_no_record`` (no record in force on that date), so an unclassified player is a reported number."""
    from prediction_market_bot.pam.store import PamStore
    store = PamStore(pit_root)
    recs = store.load("nba")
    c = counts if counts is not None else {}

    def lookup(name, team, date):
        pid = name_map.get(norm_name(name))
        if not pid:
            c["unclassified_no_name"] = c.get("unclassified_no_name", 0) + 1
            return None, 0.0
        r = store.as_of("nba", pid, date, known_at=date, records=recs)
        if r is None:
            c["unclassified_no_record"] = c.get("unclassified_no_record", 0) + 1
            return None, 0.0
        c["classified"] = c.get("classified", 0) + 1
        top = max(r.archetypes, key=lambda x: x.weight)
        return top.id, top.weight
    return lookup


class NBAEnginePropsArchetype(SH.NBAEnginePropsShrunk):
    def __init__(self, *a, lookup: Optional[Lookup] = None, **k) -> None:
        super().__init__(*a, **k)
        self.lookup = lookup
        self._cross_factor: Optional[float] = None
        self.row_counts = {"player_classified": 0, "player_unclassified": 0}   # per logged row, the row's own player

    def _mu(self, ros: list, p: dict) -> dict:
        """Identity unless ``cross_p_yes`` is pricing the challenger (PREREG s4: challenger mean = f x S mean, nothing else changes)."""
        mu = super()._mu(ros, p)
        f = self._cross_factor
        if f is None or p.get("stat") not in mu or "initial" not in p:
            return mu
        hits = [i for i, (_, n, _) in enumerate(ros) if F._initial(n) == p["initial"] and F._norm_surname(n) == p["surname"]]
        if len(hits) != 1:
            return mu
        col = list(mu[p["stat"]])
        col[hits[0]] *= f
        return {**mu, p["stat"]: col}

    def cross_p_yes(self, market_ticker: str, as_of_utc: datetime, factor: float) -> Optional[float]:
        """JUDGING ONLY (never called by the logging arm): P(yes) with the player's expected stat multiplied by ``factor``.
        Same game draws (seeded by game), same split seed, same strike code as S; the split cache is bypassed so the scaled
        mean is not served from, and does not pollute, S's cache."""
        saved, self._split, self._cross_factor = self._split, {}, float(factor)
        try:
            fc = SH.NBAEnginePropsShrunk.forecast(self, market_ticker, as_of_utc)
        finally:
            self._split, self._cross_factor = saved, None
        return None if fc is None else fc.p_yes

    def cell(self, p: dict, name: str) -> Optional[tuple]:
        if self.lookup is None:
            return None
        arch, w = self.lookup(name, p["team"], p["game_date"])
        rc = getattr(self, "row_counts", None)
        if rc is not None:
            rc["player_classified" if arch else "player_unclassified"] += 1
        opp = p["away"] if p["team"] == p["home"] else p["home"]
        anchor = any((lambda r: r[0] == ANCHOR and r[1] >= ANCHOR_MIN_W)(self.lookup(n, opp, p["game_date"]))
                     for _, n, _ in self.roster(opp, p["game_date"]))
        return (("player_arch", arch or "unclassified", round(w, 4)), ("opp_anchor", "anchor" if anchor else "none", 0.0))

    def forecast(self, market_ticker: str, as_of_utc: datetime) -> Optional[PregameForecast]:
        fc = super().forecast(market_ticker, as_of_utc)
        if fc is None:
            return None
        p = F.parse_market_ticker(market_ticker)
        ros = self.roster(p["team"], p["game_date"])
        hits = [n for _, n, _ in ros if F._initial(n) == p["initial"] and F._norm_surname(n) == p["surname"]]
        return dataclasses.replace(fc, model_id=MODEL_ID, model_sha256=MODEL_SHA256,
                                   reasons=self.cell(p, hits[0]) if len(hits) == 1 else None)
