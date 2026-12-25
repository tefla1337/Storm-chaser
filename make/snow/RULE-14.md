# RULE-14: storm snowfall in inches by area (written Dec 24 2026, Mountain time, before any snow-depth change was compared with the method)
Asked by Aybars, Dec 24: forecast snowfall spread over the mountain in inches, as ranges, marked experimental. Test copy for Jackson and Alta/Snowbird only. Never touches GO / WATCH / SKIP or the live maps.
Seen before writing: file headers and dates of the Izas scans, and that site's weather. No snow-depth map or difference has been opened.

## Definition
inches(cell) = storm total at the stake x E(cell) x W(cell)
- **Stake**: where our totals are forecast and graded. Alta Collins 9,662 ft, Snowbird 9,840 ft, Jackson Rendezvous Bowl 9,580 ft (pipeline/obs.json).
- **E, height**: 1 + g x (height - stake height) / 1000 ft. g = slope of PRISM 1991-2020 December to March water on height, straight-line fit over the 800 m cells touching the map, divided by the fitted value at the stake.
  E is held to 0.4 to 1.3. Water, not depth: colder snow higher up is fluffier, so this leans small. A rain line is not modelled.
- **W, wind**: 1 + sum over snowy hours of [that hour's share of the snow x A(speed) x w(cell, direction)]. w is the live map's wind score, -1 to 1 (RULE-4, candidate B), straight-line mix of the two nearest of 8 directions (RULE-7).
  A = 0 below 12 mph on top, rising evenly to Amax at 30 mph and flat above. Amax starts at 0.6, a guess: a strong lee slope gets 1.6 times the stake, a scoured one 0.4. W is held to 0.3 to 2.
- The stake counts as a spot the wind neither loads nor strips. Only wind while it snows counts, not wind after.
- **Area value**: the mean over the mapped runs of the area. **Range**: center C = middle of the forecast range x E x W; half width = sqrt((half the forecast range x E x W)^2 + (total x e)^2), e = the spread the check below finds, 0.25 if it finds none. Whole inches.
- Not drawn: ground over 55 degrees, and away from mapped runs (as the live wind colors). Not in it: slides, skiers, grooming, settling, sun, snow caught in trees.

## Check (read once)
Izas, Spanish Pyrenees (Revuelto and others 2017, Zenodo 848277, CC BY): 55 ha treeless basin, 2,000 to 2,300 m, 1 m snow depth from a ground laser scanner, wind every 10 minutes. Stretches of 62 days or less where the weather says snow gained
and little melted (under 20 degree-days above freezing), chosen from the weather file alone: 2012-04-02 to 04-17, 2012-04-17 to 05-02, 2013-02-17 to 04-03, 2014-02-03 to 02-22, 2015-01-26 to 03-06. **These are two to six weeks of several storms, not one storm.**
- Same method: w from the scanner's bare ground set in Copernicus 30 m ground around it, 10 m grid; terrain rule and WindNinja as wind2.py, scaled on open ground of 10 to 45 degrees. E = 1 (300 m of height, no gradient known).
- Snow by the hour = rises of 2 cm or more in the 6-hour median of the station's snow depth, spread over those 6 hours. Wind = station speed x (WindNinja's mean over the highest 5% of ground / its value at the station) for that direction.
- Seen = depth change / its median, 10 m means of cells with both scans, then 50 m blocks (at least 60% covered). Predicted = W.
1. **Pattern passes** if the rank correlation of seen and predicted is above 0 in at least 4 of 5 stretches, averages 0.25 or more, and the true wind beats at least 6 of the 7 maps made with the wind turned by 45 to 315 degrees in at least 3 stretches.
2. **Amount**, only if 1 passes: Amax = 0.6 x the pooled slope of seen on predicted (each less its stretch's mean), held to 0.2 to 1.0. It must beat "same snow everywhere" in mean absolute miss with each stretch left out in turn, averaged over the five.
3. e = the standard deviation of seen minus predicted over 50 m blocks at that Amax, times 0.7 (areas are larger than blocks, but share errors; a judgment).
- If 1 fails: the map keeps Amax 0.6 and e 0.25 or the misses' spread if larger, and says plainly that the check failed. If 1 passes and 2 fails: which side is deeper is backed, the inches are not, and the page says so.
- One run. No second try on these scans. Bugs may be fixed if they are plainly bugs, and are logged here.
Limits known now: old snow settles more where it is deeper, which hides loading; the station sits in the basin, not on a ridge; one small basin; another snow climate.

## Log after the reading (Dec 24 2026, Mountain time)
- Read once: part 1 FAILED (correlation above 0 in 5 of 5 and 0.28 on average, but the true wind beat 6 of 7 turned winds in only 1 stretch, 3 needed). Part 2 does not count. Amax stays 0.6.
- Range: "the misses' spread" was first taken as 0.64 (0.92 x the 0.7 of part 3). The second-model review (Sonnet 5.6) read it as 0.92, the spread itself. The wording allows both; the wider one is used.
- The same review found no bug that would change the result, and matched 2,064 area values.
- Seen after, a description only: winds turned 45 to 90 degrees back from the measured one fit better in most stretches. The gauge sits in the basin. Not a reason to turn anything.
