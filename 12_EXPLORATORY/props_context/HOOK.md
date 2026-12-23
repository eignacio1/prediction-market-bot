# The hook (NOT wired; the window wires it after 175.1 lands)

In the props row writer, after the row dict is built, with `sport_data` loaded once per run:

```python
if os.environ.get("PM_PROPS_CONTEXT", "").strip().lower() in ("1", "true", "on", "yes"):
    from prediction_market_bot.decision_trees.props_context import props_context
    row["context"] = props_context(player, team, opponent, start, decided_at, sport_data)  # logged only (GG-2079)
```

Wiring checklist:
- Classify `PM_PROPS_CONTEXT` in `scripts/running_inventory.py` in the same PR (default OFF).
- `start` and `decided_at` must be timezone-aware.
- `team` / `opponent` are nflverse or NHL market codes; NBA uses the full team names Muse writes.
- A leaf never changes an arm, size or price. The result also carries `why` (reason per unknown) and `pid`.
- `sport_data` is the part still to build on the box: games, player lines, names, PAM store and the Muse live folder. `data.py` shows the construction from Mac paths.
- A failure here must not drop the row: catch, log the reason, write the row without `context`.
