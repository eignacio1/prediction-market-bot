# Operator digest, 2026-12-21

**W167.1 (execution).** Built the demo order stream where the engine picks the side. It is off: nothing installed, no order placed, zero real money at risk.
The replay count is still missing until the change is merged. Waiting on the window: merge, freeze the test, run your approved install, set the families.
This moves the EXECUTION pillar's plumbing only; no measure has changed yet.

**W167.3 (DEPTH).** The NFL engine can now read who is listed inactive before kickoff, though no live run uses it yet. My first rule for handing a missing player's work to teammates made their prices worse, so it should not be switched on as it stands. It is waiting in PR #840. No real money at risk.

**W168.2 (Proof).** The bot's own board prices can now be matched to what actually happened and scored against simpler methods and the market.
Nothing is scored yet: the rows live on the server, and there may be few until the engine runner is scheduled. No money at risk, nothing for you to decide.
