"""W165.4 engine columns for NBA props: nba_engine.board_draws_nba.BoardDrawsCache (v4_pam means + the joint player layer), anchored on the game's
own ML / main spread / main total at tip - 1 h (board_draws.anchor), priced at every rung.

  engine           anchored draws, priced raw at each rung (no player level information)
  engine_rung      the same weighted draws tilted so the player's MAIN rung equals its mid (engine SHAPE at the market's LEVEL), ppl.engine_rung_p
                   (163.2's tilt: #820's ``anchor(..., player_rungs=True)`` had not landed on this tree)
  engine_corr_rung ``joint_version='w161_4_nba_a'`` draws, same tilt
Inputs come from build_inputs.py (W161.4's recipe, vendored as nba_inputs.py). v4_pam carries no injury-report shift: the roster is the expected rotation,
not tonight's lineup (flag availability_unchecked). Top 5 players per team by expected minutes carry legs in the inputs' ``real`` map; the draws hold the
whole roster.
"""
import os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl  # noqa: E402,F401
from prediction_market_bot.board_draws import anchor as A, quotes as Q  # noqa: E402
from prediction_market_bot.nba_engine import board_draws_nba as B  # noqa: E402

CORR = "w161_4_nba_a"


class Engine:
    def __init__(self, path=os.path.join(HERE, "out", "inputs.pkl")):
        d = pickle.load(open(path, "rb"))
        self.model = d["model"]
        self.by = {gm["inp"].game_id.split(":", 1)[1]: gm for gm in d["games"]}
        self.caches = {"engine": B.BoardDrawsCache(self.model), "engine_corr": B.BoardDrawsCache(self.model, CORR)}

    def columns(self, suffix, main_quotes, decision):
        """{col: (GameDraws|None, weights|None, status)}"""
        gm = self.by.get(suffix)
        out = {}
        for col, cache in self.caches.items():
            if gm is None:
                out[col] = (None, None, "no_inputs"); continue
            try:
                g = cache.get(gm["inp"])
            except Exception as e:  # noqa: BLE001
                out[col] = (None, None, f"build_failed:{type(e).__name__}"); continue
            sel = A.select_main(main_quotes, g)
            r = A.anchor(g, sel["ml"] + sel["spread"] + sel["total"], decision_ts=decision, ess_floor=A.default_ess_floor(g.n), max_age_s=Q.DEFAULT_MAX_AGE_S)
            out[col] = (g, r.w if r.status == "ok" else None, r.status)
        return out
