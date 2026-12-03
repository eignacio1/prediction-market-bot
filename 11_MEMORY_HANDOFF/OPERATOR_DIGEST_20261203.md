
## W137.4 — box memory (plain English)
The box was running out of memory on two nightly jobs. I made both read much less at a time. On test data of realistic size, one dropped from about 1.2 GB to 0.2 GB and the other from about 1.1 GB to 0.4 GB. Their outputs came out identical before and after. The fix is on the box now, but no real slate has run on it yet, so memory is not GREEN and I'm not calling it that. A third job (the demo fill report) also uses a lot of memory and needs its own block. No real money touched; nothing changed in any bet or result.

## W137.3 — NHL goalie/shot-danger split wired in (off)
The NHL side of the router can now be offered one pre-registered idea: how strong the two starting goalies are against how dangerous the game's shots are, on NHL totals only. It is switched off and can't change any bet. Right now it has no data feeding it, so it does nothing until the next block adds that. No real money involved. Moves DEPTH (NHL). A test that broke on the date rolling over was already fixed by another session; our merge sat blocked for about 40 minutes because it conflicted with the main branch.
- W137.6 (auto): W137.6: PRIZE row in distance_to_optimum = $163/day [-213, 539] at $10k from real fills, 0/54 cells judged; ceiling is not a sizing rule
