"""How a sport's engine hands its draws to the one runner: ``<root>/<sport>/<event suffix>.npz``, one GameDraws per game.

An engine calls ``save(root, g)`` when it computes a game's draws (its own cadence, its own block); the challenger runner only calls
``load(root, game_key)``. The runner therefore imports no engine and simulates nothing. ``.npz`` holds the arrays; the scalar fields and
the point-in-time stamp ride in a JSON ``__meta__`` entry, so a file is self-describing (``as_of``, ``inputs_stamp``, ``model_id``, ``seed``).
Numeric dtypes are kept as given (an engine that wants smaller files casts before ``save``).
"""
from __future__ import annotations

import json
import os
from typing import Optional

import numpy as np

from prediction_market_bot.board_draws.contract import GameDraws


def path_for(root: str, sport: str, game_id: str) -> str:
    return os.path.join(root, sport, f"{game_id.split(':', 1)[-1]}.npz")


def save(root: str, g: GameDraws) -> str:
    if not (g.sport and g.game_id):
        raise ValueError("a stored GameDraws needs sport and game_id")
    arrays = {"home": np.asarray(g.home), "away": np.asarray(g.away)}
    keys = []
    for i, (k, v) in enumerate(sorted(g.players.items(), key=lambda kv: str(kv[0]))):
        arrays[f"p{i}"] = np.asarray(v)
        keys.append(list(k))
    periods = []
    for j, (name, (h, a)) in enumerate(sorted((g.periods or {}).items())):
        arrays[f"ph{j}"], arrays[f"pa{j}"] = np.asarray(h), np.asarray(a)
        periods.append(name)
    meta = {"seed": g.seed, "model_id": g.model_id, "sport": g.sport, "game_id": g.game_id, "as_of": g.as_of,
            "inputs_stamp": dict(g.inputs_stamp), "player_keys": keys, "periods": periods}
    p = path_for(root, g.sport, g.game_id)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp.npz"
    np.savez_compressed(tmp, __meta__=np.array(json.dumps(meta)), **arrays)
    os.replace(tmp, p)
    return p


def load(root: str, game_key: str) -> Optional[GameDraws]:
    """``game_key`` = ``<sport>:<event suffix>`` (as ``legs.Leg.game_key``). None when no file."""
    sport, _, suffix = game_key.partition(":")
    p = path_for(root, sport, suffix)
    if not os.path.exists(p):
        return None
    with np.load(p, allow_pickle=False) as z:  # ledger-read-ok: one game's draws file (<= a few MB), the unit the runner holds at a time
        m = json.loads(str(z["__meta__"]))
        players = {tuple(k): z[f"p{i}"] for i, k in enumerate(m["player_keys"])}
        periods = {n: (z[f"ph{j}"], z[f"pa{j}"]) for j, n in enumerate(m["periods"])} or None
        return GameDraws(z["home"], z["away"], players, periods, m["seed"], m["model_id"], m["sport"], m["game_id"], m["as_of"],
                         m["inputs_stamp"])
