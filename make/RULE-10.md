# Terrain rule alone, simulation alone, or the mix (written Dec 24 2026)
Question: should each slope's wind score keep its WindNinja half? T = terrain rule (`m.py`), S = WindNinja plus drift step (`snow.py`), M = their average, as RULE-4.md built them. The page uses M.

## Already known, so not a test
RULE-4.md compared all three on the April 19 2019 flight and its result was read on Dec 23 (`result4.txt`). Rank correlation with snow depth after elevation and slope:
Copper T .31 S .28 M .31; Breckenridge T .21 S .42 M .32; A-Basin T .01 S .18 M .10. Mean T .18, S .30, M .24; after sun as well, T .20, S .31, M .27.
So on this flight the mix already beat the terrain rule alone, by the bar written then. Scoring it again cannot be a fresh test. IMPROVE.md's Dec 24 item asks for that comparison without citing this result.
Also known: WindNinja's wind did poorly at nine weather stations below the top (RULE-9.md). That is wind at a point; this is snow depth on a slope.

## Part 1: how steady is the 2019 gain? (a description, not a test)
- First reproduce the 18 correlations above to within 0.01. If that fails, stop and find out why.
- Same cells, scores and code as score4.py. Resample 1 km squares of ground with replacement within each mountain (the same drawn squares for T, S and M), 1,000 times, seed 1; square counts printed; ranks and the elevation, slope and sun fits redone each time. Report M-T, S-T and S-M for each mountain and for the mean of the three, with the middle 90%. Repeat with 2 km squares (Copper has about 6 of those, too few to read on its own). Also the mean with each mountain left out.
- Main figure: after elevation, slope and sun (sun and wind favor some of the same slopes). The figure without sun is printed beside it.
- "Steady" = the 90% range of the mean M-T lies above 0 at both sizes. "Not steady" otherwise. Either way the page keeps M; Part 2 decides. Three neighboring mountains, one winter, one day: a steady result still says nothing about other places or single storms.

## Part 2: the real test, on flights nobody here has opened
NASA snow depth, 50 m (ASO_50M_SD), near the peak of the season: Castle and Maroon creeks (Aspen Highlands side) Apr 7 2019; East River (Crested Butte) Mar 31 2018 and Apr 7 2019; Taylor River Mar 30 2018 and Apr 8 2019. The May and June flights are left out: melt, not wind. The Crested Butte file of Mar 30 2018 is the same ground as East River a day later; the 2015 and 2016 files lie far south or have no nearer high station checked.
- Boxes (W, S, E, N): Maroon -106.96 39.03 -106.80 39.17; East -107.05 38.87 -106.90 39.03; Taylor -106.75 38.92 -106.60 39.05. Cells with no depth in the file are dropped.
- Open ground: above 11,500 ft, slope 10 to 45 degrees, mapped canopy under 10% and more than 100 m from canopy of 30% or more, averaged to the file's 50 m cells, at least half open. Under 500 cells in a box: that flight gives no result.
- Wind: Nov 1 to the flight, hours in or within a day after snow at a nearby SNOTEL station (Maroon: Schofield Pass 737; East: Butte 380; Taylor: Upper Taylor 1141), weights by direction as in season.py. 2018-19: Red Cliff Pass (CCU) and Monarch Pass (MYP), each made to sum to 1, then averaged half and half. 2017-18: MYP alone, since CCU has big gaps that winter. The stations are far away. T, S and M share the same wind, though a wrong direction may not hurt T and S equally.
- T, S and M exactly as in 2019: same settings, 16 directions, 40 m mesh, scaled on each box's open ground. Nothing is tuned.
- Before any depth file is opened, checksums are saved of the scoring script (with the decision code), boxes, stations, weights and score maps.
- Figure: rank correlation with depth after elevation, slope and sun. A place with two winters counts once, as the average of its winters.
- Decision, on the mean over places, unrounded:
  1. mean(T-M) >= 0.03 and T-M > 0 at two or more places: the page goes to T alone.
  2. mean(M-T) >= 0.03 and M-T > 0 at two or more places: M stays, and the open item closes.
  3. All else: no difference shown; M stays because it did better in 2019, and the page's words don't change.
  Printed beside 1 to 3: if mean(S-M) >= 0.05 and S-M > 0 at two or more places, giving the simulation more weight becomes a proposal; it needs another fresh flight before it goes live.
  With only two places, both must agree. A place with one usable winter counts on that winter.
- Is the score any use at new places? For the score the page will use after the decision: a place passes if its winter-averaged correlation is at least 0.20 and higher than at least 6 of its 7 winter-averaged turned maps. Confirmed if two or more places pass. If not, the page says the score was not confirmed away from Summit County.
- Two more scores, added Dec 24 after Part 1 was read and before any new flight was opened. The second model found, on the 2019 file, that a plain hollow index (H = minus the height above the 100 m Gaussian mean of the ground) scored about 0.36 after sun against M's 0.27, and that M's lead over T disappears once hollows are controlled for. That was found by looking, so only new flights can test it. H knows nothing about wind. N = the average of T and H, each divided by its spread on open ground, as M is built.
  Printed beside 1 to 3, changing nothing live by itself: if mean(N-M) >= 0.03 and N-M > 0 at two or more places, replacing the WindNinja half with hollows becomes a proposal to build, review and put to Aybars. If mean(H-N) >= 0.03 as well and at two or more places, the page should also say that the shape of the ground matters more than the wind's side.
- Snow hours, changed before any flight was opened: the snow pillows flicker by 0.1 inch from hour to hour, so the 2019 rule (a 0.1 inch rise in 6 hours) marks 80 to 100% of all hours at these stations. Here a day counts when its middle value is 0.1 inch or more above the day before, and the wind is read from noon the day before to noon the day after.
- Fewer than two places with a result: undecided, M stays.
Ranges by 1 km squares are printed, not used in the decision. One read. No second setting on these files.
## What neither part can say
Whole-winter depth is not one storm. 50 m cells cannot see a single gully. A pass does not make the maps tested on the hill.

Reviewed before either part was run by a second model (Sonnet 5.6, Dec 24): its required fixes made (decision margins, the usefulness bar, a SNOTEL station that opened in 2024, the CCU gap, overlapping boxes, freezing the code too).
