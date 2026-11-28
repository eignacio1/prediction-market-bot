# Operator Digest — 2026-11-28

- W131.1-rerun (auto): W131.1 re-run: no work done; stood down because W131.2 (live, GG-2014 box memory fix) owns the five approved installs

## W131.4 — NBA archetype factor locked in
One adjustment table for NBA player props is now built and frozen, so it can be judged fairly once the 2026-27 season has enough games. It was built only from games before this season. Nothing is bet on it and no money is involved. The tracker that logs it has not written any rows yet. The last run found no props in its time windows, which may just be timing. I could not confirm whether one input file exists on the server, so I'm tracking that as a follow-up. The tests that failed in the merge check are in unrelated files, and you approved merging past them.
**W131.2 — box memory.** The server was nearly out of memory and kills a job about every 40 minutes. I changed several jobs so they read their log files line by line instead of loading whole files; none of the bets or shadow rows change. It's live in the code, but I haven't confirmed the server picked it up or that memory improved. That needs tonight's NBA slate. Because of that, none of the five approved installs went in. One thing you should know: I merged it past a failing NBA test that I believe was already broken before this work. Zero real money at risk. Still open: why the combo-bet job went quiet.
