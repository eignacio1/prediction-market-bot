
## W134.2 — memory guardrails (plumbing)
The server nearly running out of memory went unnoticed for days. Now it can't: the health check goes red if free memory drops under 250 MB or anything gets killed for lack of memory, and it names the culprit. A new job also has to prove it fits before it's installed, and a CI test blocks new code that loads whole giant log files. A design for splitting those logs into monthly pieces is written up (ADR-0079) but not built. Moves no pillar: plumbing. No money at risk; the memory problem itself isn't proven fixed until the box shows a green read.
