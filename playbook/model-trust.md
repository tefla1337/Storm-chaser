# Model trust

Which tools to lean on, by setup and lead time. Rule cards per `ROADMAP.md`; numbers live in
the cited cases. How the Utah Snow Ensemble is built and read: `sources.md` (Tool notes).

## By lead time
| Lead | Lean on | Use for |
|---|---|---|
| 7–14 days | ECMWF / AIFS / GFS / WeatherNext ensembles (00z and 12z) | Pattern and storm-signal probability. Never totals. Tier 1 radar. |
| 4–6 days | Ensembles + deterministic runs; run-to-run trend | WATCH. Agreement and trend matter more than any number. |
| 2–3 days | Utah Snow Ensemble, NWS discussions, expert write-ups, PEAKS | COMMIT / SKIP. Phases, snow levels, density. |
| 0–2.5 days (≤60 h) | RRFS ensemble, HRRR, obs, avalanche forecasts | Timing, intensity, wind, closures; totals inside the Utah ensemble range (below). Not lake-effect placement. |

The 4–6 day row is supported by the backtest: at 3 to 6 days an NBM day of 0.50–1.00" of water marked a
likely storm, not an amount, and supports no fixed correction or range change; "likely" is firmest at the
Alta stake and weaker in the pooled Jackson and Colorado gauge figures (well-paired and mismatched gauges
together; untested per gauge). That was NBM v4: since v5.0 (May 2026) its water past 36 h of the run is low, and
`latest/nbm.md` leaves it out, so this doesn't carry to today's NBM. `[backtest: n=53–71 per cell at the stake, six seasons, research/backtest.md]`

## Inside 60 hours
- RRFS and HRRR are good inside about 24 h and much less reliable beyond it; HRRR is the better of the two
  on total water, RRFS on the rain/snow line. `[expert: Seth Linden, 2026-12-15]` `[prior]` (Aybars weighs
  this moderately to heavily; day 1 against day 2 and the water comparison are tests in `research/PLAN.md` §6)
  The rain/snow half was tried and didn't show: the night before, both were right in 94% of rain or snow hours at western airports, can't tell
  `[backtest: 531 disagreements in 24 blocks, 88 runs, research/backtest.md "Does RRFS place the rain/snow line"]`. As a description, RRFS's freezing
  level was nearer the balloons, by 48 ft the night before (659 balloons) and 151 ft two days out (662).
  HRRR's morning-before snow was closer than its two-mornings-before snow at Arapahoe Basin, Copper, the Colorado
  pool and Jackson's headline, all days; not established on 3"+ days or at the Collins stake; the edge may partly
  be day 1 saying less. `[backtest: 163–189 non-tied blocks a series, 2025–26 agrees,
  research/backtest.md short range]`
**Rule:** timing (arrival, peak, end, snow-level drop, wind at peak) leans on the RRFS ensemble and HRRR,
and can move the ski window by itself. Amounts: the Utah Snow Ensemble keeps the range; RRFS moves the
most likely or widens the range only on a like-for-like comparison (quantity, elevation, valid hours)
with a stated reason and corroboration (`SCAN.md`). Six raw-grid members: never their spread as the range.  **Status:** prior (trial; Aybars signed off Dec 14 2026;
reweigh Jan 3)  **Not for:** the next morning's amount at the five resorts of "Tomorrow morning's number" (below), which starts from an average that holds both.  **Evidence:** `[expert: Jim Steenburgh, 2024-11-05]` `[yours]`  **Reviewed:** 2026-12-14

## Wasatch

### Cold NW flow, Little Cottonwood (orographic)
**Rule:** lean to the upper half of the ensemble range for upper LCC; blends run low, even for
weak fronts.  **Status:** trusted (3 seasons)
**When:** very cold post-frontal NW flow with lasting westerly component. In shallow northerly flow
the best totals shift down-canyon (Snowbird, White Pine) `[expert: Evan Thayer, 2025-02-19]`.
**Evidence:** `[case:8 utah-2026-12-12, utah-2026-01-02, utah-2025-12-24, utah-2023-04-03, utah-2024-12-13, utah-2025-03-17, utah-2018-02-18, utah-2021-02-11]`  **Against:** `[contradicted: 1 utah-2022-11-28]`
(NW flow lasted only half a day; the HRRR's upper end was far high. Duration may be the missing condition;
~48 h of moist, unstable NW flow gave the largest LCC outcome on file, far above NWS and the blend `[case:1 utah-2021-02-11]`.)
**Named reason to go above NBM (Aybars, Dec 22 2026):** forecast 700 mb wind 280 to 340 deg and -10 C or colder, averaged over the Collins report's 24 h, with NBM at 1"+. NBM ran low on such days by more than on other-flow days, cold and direction not separated `[backtest: 25 storms, research/backtest.md "Four flow claims"]` (v4, wind that happened; v5 and forecast wind unproven). Never a multiplier; the miss is much smaller over a whole storm than on the flagged days themselves. Northwest wind warmer than -10 C gets no support for snow above NBM.
On the one verified live call, three lean-high steps all stopped short and even the RRFS mean ran ~30% low `[case:1 utah-2026-12-12]`.  **Reviewed:** 2026-12-15

### Long cold NW flow at Alta: lean on the RRFS mean (trial)
**Rule:** in long cold NW flow at Alta the RRFS ensemble mean is the floor for the most likely, not the middle.  **Status:** observed (trial; Aybars adopted Dec 16 2026; reweigh after the next verified long NW-flow storm)
**When:** ≥24 h of the card above's NW flow forecast, and the RRFS read passes the "Inside 60 hours" checks as `SCAN.md` writes them: like for like (Collins point, same valid hours) and corroborated. A high RRFS mean standing alone is still only a closer look.  **Do:** put the most likely at or above the RRFS mean and the range top past its top member; if the global families split, side with neither. Only the anchor and the upper end change; the rest of "Inside 60 hours" holds.
**Evidence:** `[case:1 utah-2026-12-12]`  **Against:** `[contradicted: 0]`; our call there ended Sat evening and the observed total runs to Sun morning, so the size of the miss at the call's own cutoff is unknown (`IMPROVE.md`). Short fronts untested.  **Reviewed:** 2026-12-16

### Westerly orographic storms (weak dynamics)
**Rule:** when orographic lift does the work, lean above the blend and even above NWS's upper
percentiles; the Teton orographic rule holds here too.  **Status:** working
**Evidence:** `[case:2 utah-2024-02-15, utah-2023-02-26]`  **Against:** `[contradicted: 0]`  **Reviewed:** 2026-12-10

### Lake-effect bands
**Rule:** don't trust any run's band placement; 3-km models can't resolve the bands and are "band
happy". Use the ensemble range plus climatology (upper Cottonwoods favored over many events).
**Status:** working  **Evidence:** `[expert: Jim Steenburgh, 2026-12-10]` `[expert: Evan Thayer, 2026-12-10]`
`[case:3 utah-2026-12-12, utah-2022-11-28, utah-2018-02-18]` (forecast bands missed LCC or added little; the band that
mattered in 2018 wasn't forecast; in Dec 2026 the CAMs placed the band right, Davis County, and LCC's snow was orographic). In extreme cold (650 hPa below ~-20°C) SLR runs lower and band
amounts disappoint `[expert: Jim Steenburgh, 2018-02-19]`.
U of U lake-effect probabilities mean "favorable", not "a band will hit" `[prior]`.  **Reviewed:** 2026-12-15

### Frontal passage
**Rule:** lay out RRFS ensemble range and mean, HRRR, GFS and the Utah Snow Ensemble; call the
middle with modest expectations when they disagree.  **Status:** expert
When they cluster tightly a day out, the middle has verified; a stalling front puts the most snow
near its pivot, which may not be the Cottonwoods `[case:1 utah-2023-02-21]`.
**Evidence:** `[expert: Jim Steenburgh, 2026-12-10]`  **Reviewed:** 2026-12-10

### Warm SW flow / AR
**Rule:** forecast the water high and the SLR low; place the rain line with the wet-bulb-zero
height, not model snowfall (HRRR snowfall ignores rain losses).  **Status:** working (two seasons)
**When:** subtropical SW flow; graupel-heavy storms cap snow even with big water. Not LCC in WSW
flow with the plume aimed north: there the water can come in below every member.
**Evidence:** `[case:4 utah-2025-12-24, utah-2026-01-02, utah-2025-12-05, utah-2019-02-02]` `[expert: Jim Steenburgh, 2025-12-24]`  **Against:** `[contradicted: 1 utah-2017-02-06]`  **Reviewed:** 2026-12-15

### Dense layers inside multi-day cycles
**Rule:** when HRRR and GFS both show a warm-advection dense layer, believe it; they differ only in degree.
**Status:** observed  **Evidence:** `[case:1 utah-2024-01-12]`  **Reviewed:** 2026-12-10

### Utah Snow Ensemble at 5–7 days
**Rule:** the mean has run low on big wet or strongly orographic cycles; look at the upper members
and the control.  **Status:** observed  **Evidence:** `[case:1 utah-2026-01-02]`
Possible reason (untested): climatological downscaling and graupel SLR errors.  **Reviewed:** 2026-12-10

## Tetons

### Orographic forcing vs warm-front waves
**Rule:** lean high on orographic phases (W–WNW flow into the range, cold or mild) and low on
warm-front waves. Full AR plumes have verified near forecast.  **Status:** trusted
**When:** flow roughly perpendicular to the range, moist, cold or mild, with the jet over or south of
the Tetons; vs. a warm-advection wave. Not under a ridge-topping jet (next card).
**Evidence:** `[case:10 jackson-2025-12-04, jackson-2025-02-13, jackson-2025-12-24, jackson-2026-01-03, jackson-2023-01-26, jackson-2025-01-10, jackson-2024-01-09, jackson-2019-02-23, jackson-2020-01-08, jackson-2021-02-02]` `[expert: Alan Smith, 2025-02-08]`
**Against:** `[contradicted: 2 jackson-2017-12-27, jackson-2026-12-16]` (mild, stable, jet to the north; WNW cycle: bowl at the bottom of the range while Raymer and Targhee ran high, so in WNW flow lean high on the west side, see `sites/jackson.md`). Mild but moist SW–W flow under a strong 700 mb jet still ran high (jackson-2019-02-23).  **Reviewed:** 2026-12-18

### Jackson: a mild storm tends to fall short of the number
**Rule:** four to eight mornings out, Jackson's mild storms have mostly come in under our number, and its cold ones have had a better chance of a big one. Words only: the number, the range and the call stay.  **Status:** prior (backtest; words only)
**When:** a Jackson storm of 6"+ of ours over 2 or 3 report mornings where `fam_total.py JHRV` prints STORM TEMPERATURE as COLD or MILD. In between, or no such line: say nothing.  **Do:** one sentence in Jackson's Why, as past storms and never as a new number. Mild: they beat our number less than half the time, and 12"+ came a quarter of the time where we had said a third or more. Cold: they beat it five or six times in ten, and half again as much came about three times in ten. Never a factor: a lean of 3% a degree made the odds 1% better on 24 winters, not clear of 0.
**Evidence:** `[backtest: 395 mild and 2,895 cold calls of 6"+, 24 winters, research/backtest.md "Which findings never reached the forecast?"]`: mild 28% of older and 46% of recent reports above our number, 12"+ said 34 and 38%, came 20 and 29%; cold 49 and 63% above, 12"+ said 37 and 36%, came 39 and 51%. Temperature as a miss of its own: same file, "Which other kinds of storm does our number miss the same way at Alta and Jackson?".
**Against:** 18 of the winters rest on five members of the American ensemble standing in for our number; mild storms are 7% of calls; the computed number against Rendezvous Bowl, not our call. It says nothing on "Orographic forcing", which is about other people's forecasts.  **Reviewed:** 2026-12-30

### Ridge-topping jet (mild NW–WSW flow)
**Rule:** when Teton snow depends on a jet riding over a West Coast ridge, in mild air with warm
advection, treat even a consensus total as low confidence; misses run low (downslope, too little lift).
**Status:** observed  **Do:** WATCH, not GO; commit only on obs that the jet and cold air are sagging south.
**Evidence:** `[case:1 jackson-2017-12-27]`  **Reviewed:** 2026-12-10

### Warm SW flow / AR
**Rule:** for snow levels, trust Alan Smith over NWS Riverton (RIW has run 1,000–2,000 ft low).
Gridded maps overdo valley snow near the rain line `[expert: Alan Smith, 2025-12-17]`. Jet-streak
divergence can push heavy precip into the valleys `[expert: Alan Smith, 2025-12-18]`.
**Status:** working  **Evidence:** `[case:2 jackson-2025-12-24, jackson-2025-02-01]`; valley spillover as heavy snow, not rain, `[case:1 jackson-2024-03-01]`  **Reviewed:** 2026-12-10

### Wind
**Rule:** trim ~10% off extreme blend gusts (forecast >100, observed 90); Alan's own summit-point
gust forecasts have verified untrimmed. Wind-board and closure thresholds: see patterns P6.
**Status:** working  **Evidence:** `[case:3 jackson-2025-12-17, jackson-2026-03-10, jackson-2026-12-16]`; Wasatch: Jim's >100 → 94 mph `[case:1 utah-2017-02-06]`  **Reviewed:** 2026-12-11

### Jet-streak bands (marginal moisture)
**Rule:** with a cold front under the jet's left exit, models showing light precipitation can run
3–4x low; mention upside in the brief, don't chase it (Tier 3: check the morning report).  **Status:** working
**Evidence:** `[case:2 jackson-2026-03-10, colorado-2026-03-06]` (one wave, both regions) `[expert: Alan Smith, 2026-03-11]`  **Reviewed:** 2026-12-11

## Colorado

### East wind: half of the ensembles' number at Winter Park
**Rule:** on a report morning three to eight out with an east wind forecast, the ensembles' number at Winter Park counts half.  **Status:** prior (trial; Aybars, Dec 27 2026; graded after April 30 2027)
**When:** `flow` `latest/trend.md` names the morning EAST (`pipeline/east_wind.py`: the American ensemble's average wind at 700 mb over Steamboat). "Not known": cut nothing and say so in Data gaps.  **Do:** split the ensembles' number (`fam_total.py CABTP`'s start, 70% of the European and 30% of the American, split or not) by report morning, count half of each named one, add up, and start the most likely there. NBM and forecasters' amounts are weighed as usual and never cut; on a named morning NBM above that start is no reason by itself to go back up. Lean low, with no factor: Winter Park where the line has the wind in the control run but not in the average, or two days out; Copper, A-Basin and Highlands wherever Winter Park is cut or leans. Why says which morning was cut and from what, and when the number moved because a morning became named, stopped being named or came inside three days: the rule's jump, not the storm's. An east wind is never a reason to raise Winter Park, Copper or A-Basin: the plains side gets that snow.
**Evidence:** `[backtest: 86 forecasts of 37 mornings in 24 spells, six winters, research/backtest.md "Does our snow number miss in a steady way at the Colorado resorts?"]`: average miss 3.49 to 1.59", nearer in every winter, 24 of 25 false 6"+ mornings gone and 1 of 6 right ones. `[case:1 colorado-2024-04-27]`
**Against:** this wind was chosen after seeing four kinds of morning; 15 older winters show the miss by less (0.78, not half, sorted by the control run, so they back the miss, not this way of picking mornings); the computed number only, not a call.  **Reviewed:** 2026-12-28

### Steamboat: a mild storm tends to fall short of the number
**Rule:** two to eight mornings out, Steamboat's mild storms have come in at about three quarters of the number, its cold ones a little over it. Words only: the number, the range and the call stay.  **Status:** prior (backtest; words only)
**When:** a Steamboat storm of 3"+ of ours where every snowy day in `flow` `latest/summary.md` (Storm Peak Lab's table, the °C) is -5 or milder in both models, or every one is -9 or colder in both. A day one model has dry goes by the other; a storm one model has dry throughout, days that differ, or anything in between: say nothing.  **Do:** one sentence in Steamboat's Why, as past storms and never as a new number. Mild: they fell short of what was said about six times in ten, and came in under half of it nearly half the time. Cold: about as likely over as under, and half again as much came about three times in ten. Never a factor: a cut would lose most of the 6"+ mornings called right. *The next morning (trial, its own When; afternoon and evening updates only):* `three_way.py`'s "Start from" at Steamboat is 2" up to but not 6" ("NO AVERAGE": its NBM number), and in `flow` `latest/STORM.md`, of the four rows ending at 5 am tomorrow, the wettest in each model (a tie: the later) has a middle °C of -9 or colder (a model under 20% wet in all four goes by the other; both: say nothing). Then one sentence in Why: past nights like it brought 6"+ at mid-mountain about one time in four, milder ones one in sixteen, most of them in two winters of four. Anything else: say nothing.
**Evidence:** `[backtest: 580 mild and 962 cold forecasts of 2"+ on single mornings, up to six winters, research/backtest.md "Does our snow number miss in a steady way at the Colorado resorts?"]`: fell over said 0.70 and 0.77 mild, 1.05 and 1.16 cold (two to four, three to eight out), mild below cold every winter; 15 older winters agree, on the gauge's water. Next morning: 13 of 48 cold evenings and 4 of 63 milder ones got 6"+, and fell over said was 1.28 and 0.72 (four winters, picked and graded on the same evenings: same file, "What did the evening miss").
**Against:** for the next morning, 12 of the 13 came in the first two of four winters (the last two: 1 of 19 cold, 1 of 28 milder), and this December every wet night was this cold; mild storms do no worse there than the ones between (0.74 and 0.70), so nothing is said of them; weaker in January and February alone; the computed numbers against the mid-mountain report, not our call at the summit stake; sorted by the American control run, not the two models of the table.  **Reviewed:** 2026-12-30

### Fast NW-flow front: families split by side of the Divide
**Rule:** when ECMWF and GEFS split on a fast cold front, expect ECMWF-plus west of the Divide (Park Range, Elks)
and GEFS or less along it; widen each side's range past its family, not to the envelope.  **Status:** observed
**Evidence:** `[case:1 colorado-2026-12-12]` (Fri night wave). Three days later unforecast NW-flow fluff favored the Divide (Mon night): a lesson about this front's track, not about NW flow.  **Reviewed:** 2026-12-15

## Both regions

### Split or northern-track troughs
**Rule:** the track picks the destination: a northern track or inland split favors the Tetons; a
southern track or AR into the Great Basin favors the Wasatch (wetter, warmer, more closures) while the
Tetons stay cold and lighter. At D-1 to D-3 compare destinations on the track, not the blend.  **Status:** working
**Evidence:** `[case:7 jackson-2025-12-24, utah-2025-12-24, utah-2024-12-13, jackson-2024-01-09, utah-2024-01-12, utah-2025-12-05, jackson-2017-02-06]` (ENS beat GEFS on a northern AR track, Dec 2025; Feb 2017 AR: Tetons hammered, LCC skunked) `[expert: Evan Thayer, 2025-12-27]`  **Reviewed:** 2026-12-11

### Warm vs cold solutions at D-3
**Rule:** when several global models agree and the GFS is the lone outlier, side with the consensus.
**Status:** observed  **Evidence:** `[case:2 jackson-2025-02-01, utah-2021-02-11]` (arctic GFS folded to the ECMWF/Canadian by D-1)  **Reviewed:** 2026-12-13

### Tomorrow morning's number: start from three models (trial)
**Rule:** at Alta, Jackson, Steamboat, Arapahoe Basin and Copper, the number for the next morning's report starts from the plain average of NBM, HRRR and the Utah RRFS chart, not from NBM alone.  **Status:** prior (trial; Aybars, Dec 23 2026; when it is read and what ends it: `TODO.md`)
**When:** the next report only; two or more mornings out, and every other resort, nothing changes (Alta: the next card). `pipeline/three_way.py` prints it; a model missing there means no average, and the start is NBM.  **Do:** take the average as the most likely, then move off it, either way, only for a named reason: a card here for the setup (the Alta northwest-flow cards go first), what the gauges show has already fallen, a newer NBM or HRRR run that changes the storm, a forecaster's reasoned case. One of the three sitting high or low is no reason: it is already in. At 10 am the run may be six hours older than the one tested.
**Evidence:** `[backtest: 94 resort mornings in 36 storms, research/backtest.md "Past RRFS snow at Utah's ratio", table 5]`: one day out, closer than NBM in 24 storms to 5, typical miss 1.7" against 2.2".
**Against:** looked at after that test's result, so a lead, not proof; it used RRFS water at a fixed ratio, not the charts themselves; NBM averaged with HRRR alone was nearly as good; at Jackson and Steamboat it was graded on the headline stake, not the Bowl or summit we forecast; the 06z run at the 5 am resorts (10 am updates, and all of daylight time) was not tested. 24 to 48 h out: a coin flip. 12"+: too few to say, and it did not fix the missed big days.  **Reviewed:** 2026-12-24

### Alta: the Weather Service in the start (trial)
**Rule:** at Alta the start for tomorrow's report is the average of four, the Salt Lake office's own snow grid beside NBM, HRRR and the Utah RRFS chart; for the report after it, the average of NBM and that grid.  **Status:** prior (trial; Aybars, Dec 30 2026; to Apr 30 2027, when the script goes back by itself)
**When:** Alta, those two reports, single or as the first two of a longer storm. `pipeline/three_way.py` prints both; a missing number means the old start. Not Jackson: there it made no difference, and Riverton by itself missed by more than NBM.  **Do:** start there, then move off it only for a named reason, as in the card above. The office is in the number already, so its being high or low is no reason to go further its way. Either start at 18" or more for its morning: look for a reason to be under it (Against).
**Evidence:** `[backtest: 246 and 264 storm mornings, four and five winters, research/backtest.md "Do the Weather Service's written peak forecasts bring our snow number closer?"]`: average miss 3.44" against 3.67" tomorrow, 3.75" against 4.16" the morning after, smaller in every winter.
**Against:** NBM's older version, and no Utah RRFS in the start tested. After the result: with 18"+ said, about 21" said brought 17.5" tomorrow (19 mornings) and 14.7" the morning after (18); where the office stood 5"+ over us, the snow came nearer ours (22 of 35); 5"+ under us, nearer the office (15 of 19): a lead, not a rule. The start reads the office's grid at Collins, about 9,440 ft; its 9,800 ft forecast was the one tested, and in past winters the lower point ran 2 to 4% higher, on some storms more.  **Reviewed:** 2026-12-30

### The rest of a falling storm
**Rule:** once a storm's first morning is reported, what is left of it starts from the newest NBM for the mornings left, never from our call less what has fallen.  **Status:** prior (trial; Aybars took it by merging PR 294; graded after April 30 2027)
**When:** a storm of ours with a report morning come and one still ahead.  **Do:** start the most likely at `python3 pipeline/rest_of_storm.py` (for tomorrow's report at the five resorts above, their average; at Alta both starts of the card above), and the range at the one it prints; then move either only for a named reason, as in the card above. A call already reached doesn't mean the storm is done, and one running short doesn't owe the rest. No scaling for a storm that has run hot or cold.
**Evidence:** `[backtest: 119 storms, six winters, five resorts, research/backtest.md "What is left of a falling storm"]`: off by 3.5" against 5.5", closer in 96 storms to 23. With the call reached, 6.1" more fell on average.
**Against:** the call tested was NBM's own, not ours; older NBM; Winter Park, Snowmass and Targhee untested. The range's top was passed 17 to 18% of the time at Alta and Jackson and hardly ever at Copper and A-Basin.  **Reviewed:** 2026-12-26

### NBM calling 6" to under 12" the day before
**Rule:** NBM's next-morning calls of 6" to under 12" came in at or above the report more often than not, so a number above one needs a named reason.  **Status:** prior (a description of older NBM, no correction tested)
**When:** NBM calls 6" to under 12" for tomorrow morning's report (lead 1 only).  **Do:** when our most likely sits above NBM, name the evidence for it (a card here, a like-for-like tool, an expert). No scaling by hand; NBM does not become the default. Where the card above gives an average, the average is evidence enough to be above NBM; going above the average needs its own.
**Evidence:** `[backtest: median report ÷ NBM 0.87 (90% interval 0.83–0.96), n=335 rows in 155 storm blocks, eight sites pooled, research/backtest.md "Big-day under-call"]`; older NBM (patched v4.0 to v4.3; briefs read v5.x), its 06z run, the resort headline (not our stake at Jackson or Steamboat).
**Against:** not every site. Only Steamboat's interval is wholly under 1.00, and that is its mid-mountain headline (about a fifth of the rows), not the summit stake we score. The medians at Winter Park, Snowmass and Jackson are above 1.00, with intervals that include it. Two mornings added at lead 2 ran the other way pooled, NBM low, clearest at Jackson, not at every site. Per site: same page, Tables D1 and D3.  **Reviewed:** 2026-12-21

### ECMWF and GEFS far apart, 3 to 8 days out
**Rule:** when the Utah Snow Ensemble's two families split, the ensembles' one number is the middle of the two, never GEFS alone.  **Status:** prior (trial; the test's own split rule read "not decided")
**When:** a storm total of 2 or 3 mornings, the first 3 to 8 days after the run's date and the last 9 at most, with the families 1.5+ times and 4"+ apart (`fam_total.py` prints SPLIT).  **Do:** run it on the mornings of the total you will log; a single morning inside it gets no middle of its own, and a longer storm is checked on its 3 consecutive mornings with the most snow (the two families added; the earliest on a tie), the other mornings weighed as before. Start the most likely at the middle printed (at Alta and in Colorado, at the start printed under it, their own cards), then weigh NBM, NWS and the experts as usual; show both families. The NW-flow cards ("Long cold NW flow at Alta", "Fast NW-flow front") go first. GEFS about a fifth above ECMWF at Alta or Jackson is its usual habit, not a split.
**Evidence:** `[backtest: 88 and 102 split storms, three winters, research/backtest.md "ECMWF against GEFS"]`: GEFS alone missed by more than the middle; ECMWF alone about equal to it. The test's windows start 4 mornings after the run; morning 3 is covered because its days 1 to 2 read the same way (59 storms, counted after the result).  **Against:** water at gauges after a correction the charts don't have; the 4" floor stands for 0.30" of water at about 13:1.  **Reviewed:** 2026-12-22

### Colorado's start: 70% European, 30% American
**Rule:** at the Colorado resorts the ensembles' one number is 70% of the Utah Snow Ensemble's European average and 30% of its American one, split or not.  **Status:** prior (trial; Aybars, Dec 30 2026; graded after April 30 2027)
**When:** Steamboat, Winter Park, Copper, A-Basin or Snowmass (Highlands goes by Snowmass's), a storm total of 2 or 3 mornings, the first 3 to 8 days after the run's date and the last 9 at most. `fam_total.py` prints COLORADO'S START.  **Do:** start the most likely there (inside it, when a range is printed), then weigh NBM, NWS and the experts as usual; quote both families as Utah draws them. Where this card moved our number and the models didn't, say so in Why. A single morning or a longer storm in those days: the same shares, by judgment. No such line on the page: weigh what it gives, with the European counting for more. "East wind" halves a named morning of it at Winter Park; "Fast NW-flow front" goes first. When the line says the American is the one with far more, one sentence in Why: past storms like it beat this number one time in four and came in under half of it four times in ten (Snowmass: beat it four times in ten, so say nothing there). No further cut for it: one would lose a third of the 6"+ storms called right. One European run far above the start is no reason to go up: at Steamboat such runs said 17" on average, this start 10", and 9" came (82 totals, two winters).
**Evidence:** `[backtest: 21,715 totals in 94 ten-day blocks, six winters, research/backtest.md "Which findings never reached the forecast?"]`: average miss 3.0% smaller than the plain middle's (2.1 to 3.9), in all six winters, more of the 6"+ and 12"+ storms called right; 10% smaller on splits. Against the start as it ran before, with its rounding and the east-wind cut, 2.2% and 6%.
**Against:** small, and last winter it gained 0.4%; at Steamboat 1.1%, just reaching 0; not tested: Highlands, single mornings, longer storms, storms under 3"; past winters read before; the rebuilt charts use this fall's level; the sentence on the American was found after the result.  **Reviewed:** 2026-12-30

### Alta's start: the 15-day chart's middle, but in warm storms
**Rule:** at Alta, November 18 to April 10, the ensembles' one number is the middle of the 15-day chart's European and American averages, split or not; in a warm storm it stays the middle of the Utah Snow Ensemble's two families, plus a tenth from January 1 to April 10.  **Status:** prior (trial; Aybars took it Dec 26 2026, for totals first due January 4 2027 or later; graded after April 30 2027)
**When:** a storm total of 2 or 3 mornings, the first 3 to 8 days after the run's date and the last 9 at most. Warm: -7 C or warmer 400 m above the stake over those mornings, the model's own temperature, averaged by water. `fam_total.py` prints ALTA'S START and where it comes from. Where the chart isn't used (a warm storm, its middle under 5", no saved run of the last two days) a line says why, and Utah's middle stands, a tenth higher where it is 5"+ from January 1 to April 10. A total first due before January 4 2027 starts that way too, with no such line. Without a usable Utah run the command refuses, chart or not.  **Do:** start the most likely there, then weigh NBM, NWS and the experts as usual; quote both families as Utah draws them. The tenth never goes on the chart's number, which has our own water and ratio. Don't add either start to the lean of "Cold NW flow", "Westerly orographic storms" or "Utah Snow Ensemble at 5–7 days": where one applies, start from whichever is higher, this number or where that card puts you (not tested on those flows). "Long cold NW flow at Alta" still goes first. When the start changed sides since the last update (warm then, not now, or the other way), say so in Why: the jump is the rule's, not the storm's.
**Evidence:** *The chart* `[backtest: calls of 6"+ in six recent winters, research/backtest.md "Do our odds of a big storm run short?"]`: about as good as Utah's start, not sharper (average miss 7.29" against 7.32"; 12"+ said 53% and came 56%, where Utah's start said 46%; odds score 3.5% lower, not clear of 0). That is with the model's own temperature, which the command uses since `m21`; read back from the snow ratio, as it did before, 7.33", 54% and 3.3%. Its case is one set of numbers, our call's and the app's. *The tenth* `[backtest: 2,838 rebuilt totals in 57 ten-day blocks, six winters, research/backtest.md "Why our European reads twice Utah's at Alta"]`: over all storms from January, 65% of reports beat Utah's middle, 59% beat it plus a tenth, average miss 4.5% smaller; by the rougher rebuild 62%, 56% and 2.8%.
**Against:** *The chart:* on 15 older winters a stand-in for it, read from five members, missed by more (7.62" against 7.18") and said about 3 points too much for 12"+; the six recent ones had been read before; totals first due 3 mornings out weren't in the test. It held 1.44 times what fell in warm storms (same page, "Where our snow number starts"), and with the temperature read back from the chart's snow ratio, as before `m21`, nearly half the warm totals of past forecasts would have got it all the same: about 1 C too cold near the line there, 0 to 0.8 on two live runs (`research/PLAN.md` section 75). A run saved before that holds no temperature and is still read back; the line printed says so. 5% of runs a day apart change sides, and our number then moves 3" at the median, one in ten by 8" or more. Where today's start is under 6" and the chart 5"+ (one total in seven), which the test left out, it missed by about as much (5.6" against 5.5"). *The tenth:* its whole-season test read "closed", and the months and the size were chosen after it; in warm storms from January, the only ones that get it, the start ran 1.03 times what fell with it and 0.94 without, and missed by about as much (4.72" against 4.67"; 380 totals in 23 ten-day blocks, too few to choose by); Utah's past charts are rebuilt, none from these months. On totals that don't split, either start also replaces judgment, which was not compared.  **Reviewed:** 2026-12-28

### Ranges widen with distance
**Rule:** the further out a storm total, the wider its range around the most likely, and a big storm needs less extra width than a middling one.  **Status:** prior (trial)
**When:** a total of 6"+ most likely whose first report morning is 4 to 9 days after today.  **Do:** set the most likely first, then start the range at `python3 pipeline/band_score.py --range <most likely> <days to the first report morning>`. Move an end only for a reason the brief names; when ECMWF and GEFS are split, wider only. Never quote that range alone, in the opening either: its likely band and odds go with it. Nearer, further, smaller and single-morning amounts: by judgment.
**Evidence:** `[backtest: 1,558 windows, 3 winters, research/backtest.md "How wide should a range be"]`: the starting ranges held 79 and 80%, and 80 and 82% on three older winters not used to set them; a flat 0.5 to 1.7 times held 54 to 68%.
**Against:** water at gauges, not inches; the size step was found after the result; tested on 3-morning totals first due 4 or 7 mornings out only, the rest is filled in.  **Reviewed:** 2026-12-22

### Colorado's ranges come from past storms
**Rule:** in Colorado the range around our number starts from what past storms with a number like it brought.  **Status:** prior (trial; Aybars, Dec 30 2026; graded after April 30 2027)
**When:** (a) Steamboat, Winter Park, Copper, A-Basin or Snowmass, a total of 2 or 3 mornings first due 3 to 8 days after today, most likely 3 to 24"; (b) the same but A-Basin, tomorrow's report by itself, most likely 2 to 15".  **Do:** set the most likely first, then start the range at `python3 pipeline/band_score.py --range <most likely> <days to the first report morning> --at <site code> <mornings>` (tomorrow's report: `--range 4 1 --at CABTP 1`), in place of "Ranges widen with distance". Move an end only for a reason the brief names; the European and American being split is not one (tested, it added nothing). The band and odds follow from the range as always. Codes: STORM, CABTP, CO070, SCEC2, SMASS. What is left of a falling storm keeps its own card's range. Any other call, Highlands and A-Basin's tomorrow too: as before.
**Evidence:** `[backtest: 23,880 totals in 94 ten-day blocks, six winters, and 686 next mornings in 71, four winters, research/backtest.md "Are Colorado's odds of 6" and 12" honest"]`: the odds that follow score 1.3% better (0.8 to 1.8) in all six winters and 6.3% (4.5 to 8.0) for tomorrow's. A 3" call for tomorrow made 6" 23% of the time where we said 5% (all five mountains); totals' 12"+ was said 19% and came 15%.
**Against:** the storm gain is small, and by the range's own score 1.8%, under the 3% asked; first due 7 or 8 out, 18% of reports came in under the bottom (10% is right); the next morning rests partly on the NBM replaced in May 2026, and today's range there on five rows of ours; graded on computed starts, not our calls; Steamboat's report is mid-mountain; using the range alone, and leaving out A-Basin's tomorrow, were chosen after the result.  **Reviewed:** 2026-12-30

### Trends
**Rule:** a steady upward trend over the last three days before a storm has verified; a run of waves
that keep getting cut and still miss warns the next one will too.
**Status:** observed  **Evidence:** `[case:2 jackson-2025-12-17, jackson-2017-12-27]` (one each way)  **Reviewed:** 2026-12-10

### Global models at any mountain site
**Rule:** ~25 km global models smooth terrain and undercount orographic precipitation; prefer
downscaled or site-calibrated products. Jackson has no Utah-style downscaled ensemble.  **Status:** working at Alta, prior elsewhere
**When:** reading water from a raw global-model grid at a mountain site.  **Do:** at Alta, raw IFS 0.25° water is not an amount (it held about a third of the stake's); use the downscaled ensemble, or NBM within 36 h of its run.
**Evidence:** `[backtest: n=71–152 a season, 3 seasons, research/backtest.md]`  **Against:** not shown in the pooled Colorado or Jackson gauge figures (n=21–51; well-paired and mismatched gauges together, untested per gauge).  **Reviewed:** 2026-12-15

## To track (no verdict yet)
- **GEFS vs ECMWF ENS at Alta in post-frontal NW flow** (Utah Snow Ensemble): the GEFS cluster ran
  ~3–4x wetter for three straight runs; verified, the storm landed between the clusters, about equally far
  from each, with the RRFS mean closest on water (utah-2026-12-12). Guess: GFS parameterized showers fill the
  grid box and the downscaling multiplies them up. Don't side with either family on "the calibrated tools
  agree with ENS" alone. Log the family split vs observed in `live/` whenever the plume image shows one
  (`latest/alta.md` SKEW is only a cue to look). Anchoring on the RRFS mean is a trial card (Wasatch, above).
- **Snow ratio at the Rendezvous Bowl plot:** in a cold WNW cycle NBM's and the Utah plume's water verified
  at the bowl but their snow ran high (NBM ~22:1, plume 17–19:1 on Sat vs ~12:1 measured); Raymer matched
  NBM's snow on twice the bowl's water (jackson-2026-12-16). Log plot water beside snow at Jackson.
- **Fine-scale downslope holes** (CAIC 2 km WRF over Summit/Grand in a slow, stalled low): one
  miss, the hole filled in with >12" (colorado-2026-03-06). Log CAIC WRF vs observed.
- **OpenSnow PEAKS** (ML model; PEAKS-AIFS means, PEAKS + NBM blend). Log its numbers in `live/`.
  One hit so far: 15" for Alta on Jan 1–2 2026, observed 15" (utah-2026-01-02).
- **Convection-allowing ensembles** (NCAR ensemble then, RRFS ensemble now) are less
  underdispersive than GEFS or ECMWF ENS for mountain precip `[expert: Jim Steenburgh, 2017-02-08]`;
  still missed LCC low in WSW flow (utah-2017-02-06).
- **AI ensembles** (AIFS ENS, AI GFS ensemble, WeatherNext 2) vs physics ensembles at 4–10 days.
  What ECMWF says about AIFS ENS `[expert: ECMWF Newsletter 185, 2025-10]`: up to 25% more skill than
  IFS ENS on upper-air fields (the large-scale pattern), better 2 m temperature and early-range
  precipitation; worse 10 m wind, weaker on precipitation extremes (~30 km grid), occasional anomalies
  and cold biases over mountains, overdispersive aloft. So: lean on it for pattern and timing at 5–15
  days, not for mountain totals or wind. On Open-Meteo's raw grid both ECMWF ensembles gave Alta less
  than half the downscaled water (live/utah-2026-12-12).
- **NBM in LCC:** said to do well there because it bias-corrects `[expert: Evan Thayer, 2025-03-15]`;
  it was the closest guidance in utah-2025-03-17. Log NBM vs blend for LCC in `live/`. Backtest, v4.0–4.2
  (not today's NBM): it holds most of the stake's water over a season; at 1 to 2 days a 0.50–1.00" day
  gave the stake about 0.9" and 1.00"+ days were not low; moderate numbers land at or under what they
  say at the gauges only. 2025–26 too thin to check. `[backtest: n=37–60 a cell, research/backtest.md]`
