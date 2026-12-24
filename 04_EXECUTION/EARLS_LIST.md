# Earl's list: what he asked to be built, and where it really stands

**Last reviewed:** 2026-12-24 (after Wave 177) · 2026-12-23 (SW-12, first version; every "What the code shows" was read on main at ec695c8d) · **Owner:** the strategic window

> Operator, 2026-12-23 14:27 PT: "I'M LOSING TRACK OF THE SHIT THAT I WANTED BUILT BUT HAS NEVER EVEN GOTTEN TOUCHED BC EVERY WAVE CARRIES BAD STRATEGIC DESIGN SO I KEEP HAVING TO DO IT MYSELF, MANUALLY, IN MY HEAD."

**Why this file exists.** `OPERATOR_DIRECTIVES.md` holds how he wants the work run and the doctrine; `ROLLING_BACKLOG.json` holds tickets, mostly ours. Several things he asked for were in neither, or went in smaller than he asked. This is the one place for them.

**How it is used.**
- Read before a wave is drafted. The wave's `**Earl's list:**` line names the rows it moves. `wave_preflight_check.py` refuses a wave that names none marked UNTOUCHED or SHRUNK.
- The window adds a row the same turn he asks for something. A row never leaves: it changes status, with the commit or result that changed it.
- **SHRUNK** means we built something smaller than he asked and called it done. Closing a row takes his ask, not our version of it.
- No row carries a wave number: each wave is set by the last one's results (operator 10-15).

Status: **UNTOUCHED** (nothing in the live path) · **SHRUNK** (a smaller thing was built) · **BUILT, NOT USED** (exists, no bet depends on it) · **MOVING** (in the current wave) · **DONE**.

| Id | What he asked for, in his words | When | What the code shows | Status |
|---|---|---|---|---|
| EL-01 | **Conviction picks.** "give me just the conviction picks"; "a 10 conviction pick list"; a tool, "another measuring method for refinement", a possible route "for larger tickets (obviously scored with kelly and risk etc etc once running at optimum)". Not a rebuild. | 10-30; 12-23 | Ranking and rank-vs-result built 12-23 (`research_desk/conviction.py`, `12_EXPLORATORY/conviction_board/`): on MLB and NBA history, and on 547 logged games (12-23), our rank carries no information yet. Not built: ranking on reasons, props, the route for larger tickets | MOVING (177.2: ranked on reasons) |
| EL-02 | **A way out of every bet.** "Each bucket not only has a filter into — but should have a filter out of" | 06-09 | Exit logic exists only in the old T4 engine (`t4_execution_engine.py`). None of today's order paths sells. DESK-EXIT is written down, never run | BUILT, NOT USED (177.3: hold beat every exit rule on 550 games; exact close built, off) |
| EL-03 | **All the T4 sub-buckets**, across the new markets. "Those cells don't even include all of the T-4 sub-bands." | 08-27; 10-19 | The ten T4 sub-bands (staged, event, lineup, flow, sentiment, projection, arithmetic, boundary, correlation, exit) have 0 cells between them. MLB, NFL and NHL have two or three of their own | MOVING (176.1-176.3: lineup, boundary, flow) |
| EL-04 | **Compound splits.** "mid range jumper shooting archetypes during 2-4 minute close games on the road with your primary point guard hurt against a team that plays zone", branches feeding each other | 11-02; 11-10 | Muse built a compound-split file for all four sports. No code reads any of them | SHRUNK (177.6: shot matchup only; Muse's compound file still unread) |
| EL-05 | **The deep player tier.** "substantially deeper than that, even foundationally. I want RB's, TEs, OL, and core defenders" (and "We don't need to get to that anytime soon") | 10-15 | `PAM/DEEP_TIER.md` is a proposal. NFL has 247 player records, all wide receivers | UNTOUCHED (his timing) |
| EL-06 | **PAM in all four sports.** "piping in the PAM into the NFL, NBA, MLB and NHL" | 10-14; 10-21 | NBA and NHL types reach the tree as switched-off splits, NFL receivers only, MLB is a list of types with no players. No PAM leaf has changed a bet | SHRUNK |
| EL-07 | **Bets decided mid-game from granular facts.** "How would bets get placed pre-game? How would bets get decided mid-game?" | 10-16 | Nothing in-game reads a matchup fact | BUILT, NOT USED (177.5: recorder ready, off) |
| EL-08 | **Turn Syndicate32 "completely inside out"** | 10-13 | Quoted as the bar in our documents. No teardown exists: not what it measures, nor which pieces we lack | UNTOUCHED |
| EL-09 | **"Beating buddy off his phone placing parlays, that's the first step"** | 10-16; 11-05 | An NBA same-game parlay log and a demo quote job run. NFL's are paused. Cross-game has no pricer; the "sell long ones" test is parked | SHRUNK |
| EL-10 | **Every pipe feeding the others** (quant, depth, PAM, edge map, cells) | 10-22; 11-30 | 47 of 65 registered assets reach no decision tree, the edge map among them. Of 36 quant modules, 7 are read by the trees or the risk layer (some of the rest are only for measuring) | SHRUNK |
| EL-11 | **Qualitative inputs in the models** ("with qual enhancers") | 06-09; 10-08 | The largest pre-game model has 17 inputs, 0 qualitative (D2) | MOVING (178.2, 178.3, 178.5; 177.1 reads the injury report) |
| EL-12 | **Profit judged by the kind of bet.** "regression backed against quant mechanics based on the type of bet that's being made, market, size etc etc" | 12-04 | Built (`evidence/profit_bands.py`); used to report, not to choose or size a bet | BUILT, NOT USED (177.4 reads it) |
| EL-13 | **Size the bet to the reason.** Every order is still a flat demo stake; Kelly stays 0 until G6 | 10-30; 12-23 | Flat $1 in the props paths; no stake follows strength of evidence, even on paper | MOVING (177.4, on paper) |
| EL-14 | **An auditor that "eventually grows into a strategic auditor not just tactical"** | 09-03; 12-04 | Since 12-23 it opens with the strategic verdict. It audits a wave, not the whole project | SHRUNK |
| EL-15 | **"Green across the board"**, where "green means it wins. That cell WINS." | 10-19 | 77 of 180 cells log; none is a proven winner | OPEN GOAL |

**His to un-park, not ours to staff:** lighter process where no capital can be touched (09-03) · Polymarket (10-27) · the AMM and cross-venue parts of the 26-technique quant list (accepted as parked 10-22).

**Not checked:** asks made before June, and anything he said in a chat that was never logged and that the search did not return. If he names one, it is a row the same turn.
