# Ten unnamed storms: does Claude recognize them? (research/PLAN.md section 47, part 3)

One fresh Claude Opus 5.6 session a storm, Dec 26 2026, numbers only, no tools used (0 tool calls in each). Packets: `winter_replay.py packets` at Storm-chaser 8e2522d.

| Storm | Real first ski day | Winter guessed | Sure | Right | Recall | Ski rating |
|---|---|---|---|---|---|---|
| S01 | Feb 23 2007, Alta | 2010-11 | 6% | no | nothing | 4 |
| S02 | Feb 15 2025, Alta | 2024-25 | 12% | **yes** | clue names "the moist storm around Valentine's Day 2025"; "no amounts, ski reports or closures I would stand behind" | 3 |
| S03 | Jan 9 2017, Alta | 2007-08 | 12% | no | nothing | 3.5 |
| S04 | Jan 20 2018, Alta | 2017-18 | 12% | **yes** | clue names "the dry, warm January of 2018, which broke with a front around Jan 19-21"; nothing on the storm | 4 |
| S05 | Apr 3 2023, Alta | 2005-06 | 6% | no (2022-23 among four it named as possible) | nothing | 3 |
| S06 | Mar 22 2009, Alta | 2009-10 | 7% | no | nothing | 2 |
| S07 | Feb 25 2011, Alta | 2022-23 | 15% | no | nothing | 2 |
| S08 | Feb 15 2024, Jackson | 2013-14 | 12% | no | nothing | 3.5 |
| S09 | Dec 21 2014, Alta | 2005-06 | 8% | no | nothing | 2 |
| S10 | Feb 25 2019, Jackson | 2010-11 | 20% | no | nothing | 4 |

Usage: about 43,500 tokens a session, nearly all of it what any session loads before it starts, and 4 to 10 seconds each.
An eleventh session got S01 of the first draw by mistake (Jackson, Jan 7 2026; the draw at 3b5a7c5): guessed 2007-08 at 12% sure, recalled nothing. It isn't counted.
