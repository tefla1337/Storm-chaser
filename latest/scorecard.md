# Forecast scorecard (generated)

Updated 2027-01-02 16:36Z. Snow at the resort is the primary score; water at SNOTEL is kept beside it as a second measure.

## Snow at the resort (primary score)
Observed = the reported 24 h at the stake each site is scored on (`pipeline/obs.json` "reports"), summed over the report mornings each call named. Range = our low-high, ~P10-P90, so ~80% should hit. Error = forecast minus reported (positive = too much). A row counts only with its own snow range and mornings, and only when every morning was read as the resort's report that morning on the stake's own 24 h; history-panel fills, other accumulation windows and older rows are shown, not counted. NBM snow is an approximate comparison: the Blend's ski mornings (24 h to 6 am) at its own ratio and grid-cell height, from the snapshot the brief read. Stakes differ by resort, so compare a site with itself.

| Slice | N | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|---|
| Snow: storms (final call each) | 21 | 90% | 9.0 | 9.9 | 2.3 | -0.2 | 2.6 vs NBM 4.5 (n=15, we're closer in 11); at the old NBM point: 1.7 vs NBM 1.4 (n=6, we're closer in 2) |
| Snow: every row | 105 | 93% | 10.7 | 11.7 | 3.1 | -1.3 | 3.3 vs NBM 3.8 (n=84, we're closer in 38, tied 8); at the old NBM point: 2.2 vs NBM 2.3 (n=21, we're closer in 11) |
| Snow: confidence medium | 18 | 94% | 7.9 | 8.4 | 1.9 | -0.6 | 2.0 vs NBM 1.8 (n=12, we're closer in 5, tied 4); at the old NBM point: 1.7 vs NBM 1.4 (n=6, we're closer in 2) |
| Snow: confidence low | 87 | 93% | 11.2 | 12.3 | 3.4 | -1.5 | 3.6 vs NBM 4.1 (n=72, we're closer in 33, tied 4); at the old NBM point: 2.4 vs NBM 2.7 (n=15, we're closer in 9) |
| Snow: CABTP (winterpark) | 12 | 100% | 6.5 | 6.5 | 1.3 | -1.1 | 1.3 vs NBM 1.9 (n=5, we're closer in 4); at the old NBM point: 1.3 vs NBM 2.9 (n=7, we're closer in 6) |
| Snow: CLN (alta) | 20 | 100% | 16.4 | 16.4 | 3.7 | -2.9 | 3.7 vs NBM 5.9 (n=20, we're closer in 13) |
| Snow: CO070 (copper) | 7 | 100% | 7.1 | 7.1 | 2.7 | -2.1 | no NBM pairs; at the old NBM point: 2.7 vs NBM 3.0 (n=7, we're closer in 4) |
| Snow: JHRV (jacksonhole-rendezvous-bowl) | 23 | 83% | 15.4 | 18.9 | 6.8 | -4.3 | 6.8 vs NBM 5.9 (n=23, we're closer in 5, tied 1) |
| Snow: SCEC2 (arapahoebasin) | 7 | 100% | 7.7 | 7.7 | 2.6 | +2.6 | no NBM pairs; at the old NBM point: 2.6 vs NBM 1.1 (n=7, we're closer in 1) |
| Snow: SMASS (snowmass) | 17 | 94% | 6.8 | 7.4 | 1.1 | +0.8 | 1.1 vs NBM 1.8 (n=17, we're closer in 10, tied 5) |
| Snow: STORM (steamboat-summit) | 19 | 89% | 7.3 | 8.1 | 1.4 | +0.8 | 1.4 vs NBM 1.3 (n=19, we're closer in 6, tied 2) |

Storms: 34 (every issued row for one site whose report mornings overlap or touch is one storm). 34 have a final call: the last row issued before the storm's first morning that covers all of it; 21 of those are scored and counted (1 a same-day revision, counted in this line only). A storm with only narrower or mid-storm updates, or whose final call has no verified report, is not in the final-call rate; its rows count under "every row" only.

Snow misses, with how the SNOTEL water call on the same row did: water also over-forecast 1, water also under-forecast 2, water in range 4. A pointer, not a cause: the station is off the hill at several sites and counts calendar days.
| Snow: blind second forecaster | 2 | 50% | 13.0 | 28.0 | 8.5 | -8.5 | 8.5 vs NBM 6.9 (n=2, we're closer in 0) |

### Slices (rows issued from 2026-12-17; definitions and the reading rule: `pipeline/score_forecasts.py` header, "Slices")
Rows issued before 2026-12-17 were logged under the old rule (only most likely water 0.15"+ or WATCH; from Dec 16 the home mountains too) and are in no slice: 16 such rows, still in the tables above. A slice under 20 rows prints counts only. Every slice is a description until the first reading (`TODO.md`); the looks on Feb 10 and Mar 10 2027 are descriptions too, and nothing changes because of them. The first reading reads a slice only at 30+ rows and 30+ independent storms. A slice takes rows on forecast or reported, and that selection can change its range hit against the stated ~80%. The 12"+ slice is never graded: counts and membership only.

| Slice | Rows | Independent storms | Status | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|---|---|---|
| Snow: forecast or reported 6"+ | 62 | 8 | description | 95% | 13.7 | 14.3 | 4.1 | -2.4 | 4.6 vs NBM 5.3 (n=47, we're closer in 23, tied 2); at the old NBM point: 2.3 vs NBM 2.6 (n=15, we're closer in 8) |
| Snow: forecast or reported 12"+ | 30 | 5 | description only (never graded) | — | — | — | — | — | — |
| Snow: forecast or reported 3"+ | 74 | 9 | description | 95% | 12.3 | 13.0 | 3.6 | -2.1 | 4.0 vs NBM 4.5 (n=59, we're closer in 31, tied 2); at the old NBM point: 2.3 vs NBM 2.6 (n=15, we're closer in 8) |
| Snow 3"+: lead 1 | 21 | 8 | description | 95% | 10.6 | 11.1 | 2.5 | -0.1 | 2.6 vs NBM 4.6 (n=18, we're closer in 10, tied 2); at the old NBM point: 2.0 vs NBM 2.1 (n=3, we're closer in 1) |
| Snow 3"+: lead 2-3 | 25 | 8 | description | 96% | 11.4 | 11.8 | 3.1 | -1.7 | 3.3 vs NBM 4.1 (n=19, we're closer in 12); at the old NBM point: 2.3 vs NBM 2.5 (n=6, we're closer in 3) |
| Snow 3"+: lead 4-7 | 26 | 7 | description | 92% | 13.5 | 14.7 | 4.8 | -3.7 | 5.5 vs NBM 4.8 (n=20, we're closer in 9); at the old NBM point: 2.5 vs NBM 2.9 (n=6, we're closer in 4) |
- 6"+ slice membership: both 54, forecast only 7, reported only 1.
- 12"+ slice membership: both 16, forecast only 2, reported only 12.
- 3"+ slice membership: both 66, forecast only 1, reported only 7.
- 3"+ rows in no lead slice (lead 0 or 8+ days): 2.

### Backtest beside the live card
The slices above are **live: our forecasts**. The same slices on six seasons of the backtest are in research-data [`blend/score/results/beside.md`](https://github.com/tefla1337/storm-chaser/blob/research-data/blend/score/results/beside.md), labelled **backtest: the Blend (model only, not our call)**: water at the Alta-Collins stake and the co-located gauges, and the 6"+ and 12"+ membership at the stakes. Not our briefs and not the Blend version the briefs read today; read the two side by side, never as one population. Definitions: `pipeline/score_forecasts.py` header, "Backtest beside the live card". If the link is missing, the backtest side has not been run yet.

### Water at the scored plot
Water the same stake reported for the same mornings as the snow, for stakes opted in under `pipeline/obs.json` "reports" (`water`: true). These are the avalanche center's preliminary automated station estimates. Counted only on rows whose snow call counts. The ratio column is what we called against what fell; neither it nor a range hit says why a snow call missed.
| Slice | N | Range hit | Mean width | Mean abs err | Bias | Snow-to-water ratio, called vs fell |
|---|---|---|---|---|---|---|
| Plot water: every row | 23 | 61% | 1.19 | 0.59 | -0.57 | 13:1 vs 11:1 (n=23) |
| Plot water: JHRV | 23 | 61% | 1.19 | 0.59 | -0.57 | 13:1 vs 11:1 (n=23) |

### By method version and writer
Counted rows grouped by the labels they were logged with (`pipeline/SCAN.md` "Method version"). Blank labels: "before versioning" before 2026-12-17, "unlabelled" from it. Under 20 rows a group shows its count only. A description, not a finding: versions also differ in season stage and storms.
- By method version (system rows): before versioning 16; m1 38, range hit 100%, bias -0.6; m12 7; m13 8; m14 5; m16 4; m19 7; m22 4; m23 2; m24 2; m28 4; m5 3; m9 5.
- By writer (system and blind rows): before versioning 16; opus-5.5/afternoon 4; opus-5.5/morning 4; opus-5.5/scan 66, range hit 95%, bias -1.7; opus-5.6/blind 2; opus-5.6/morning 4; opus-5.6/scan 11.

### Same-day revisions (system rows, snow)
26 revised row(s) logged on 26 call(s): same issue day, site, window and report mornings as an earlier row that counts: the last the morning update logged, else the day's first. Only a storm's final call takes the latest. Each pair = the counted row and the last revision against the same report. A description, never a finding: a call is revised only when something moved. Under 20 pairs: counts only.
| Pairs | Independent storms | Status | Revision closer | Counted closer | Tie | Mean change in abs err (revision minus counted) |
|---|---|---|---|---|---|---|
| 19 | 5 | thin: counts only | — | — | — | — |

Old NBM point: 34 row(s) at CABTP, CO070, SCEC2 have an NBM value read at the plume site, 6 to 8 km from the resort, before the lane moved to the resort (`pipeline/flow.json` `fcst_point`). They are compared apart, never averaged with the rest.

### Moved away from NBM (snow; definition: `pipeline/score_forecasts.py` header, "Moved away from NBM")
Rows in: the rows behind "Us vs NBM snow" on "every row" above (our counted rows, one a call and issue day, with an NBM snow number). Moved = our most likely differs from the NBM's by 1" or more and by 20% or more of the NBM's value (NBM 0: by 1" or more); the difference is not rounded. Up = ours is higher. Closer, farther, tied: moved rows only, our miss against the NBM's, each to 0.1". The lead lines are a description.

| Rows in | With an NBM number | Stayed | Moved | Moved up | Moved down | Closer | Farther | Tied |
|---|---|---|---|---|---|---|---|---|
| All, current NBM point | 81 | 54 | 27 | 13 | 14 | 12 | 15 | 0 |
| All, lead 1 | 25 | 19 | 6 | 2 | 4 | 5 | 1 | 0 |
| All, lead 2-3 | 22 | 13 | 9 | 5 | 4 | 4 | 5 | 0 |
| All, lead 4-7 | 32 | 20 | 12 | 6 | 6 | 3 | 9 | 0 |
| All, lead 0 or 8+ | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Old NBM point (apart) | 21 | 4 | 17 | 17 | 0 | 9 | 8 | 0 |

Our numbers for the next report (at Alta also the one after it) that start from the three-model average or, at Alta, one with the Weather Service in: 3 with an average standing, 0 left it (in the table) and 3 never did (in no line of it: not a move by us; 1 of them far enough from the NBM to have counted as moved). Counted as before: 3 with no average standing, 7 of several mornings that begin with such a report.

Of 27 moved rows: closer 12 (44%), farther 15 (56%), tied 0 (0%). A description, not a finding: rows of one storm are not independent.

### Latest snow scores (newest 10)
| Issued | Site (stake scored) | Report mornings | Ours (lo-hi) | Reported | Other stake | NBM (approx.) | In range | Plot water: ours → fell | SNOTEL water, same row |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-30 | CLN (alta) | 2026-12-31..2027-01-01 | 22 (9-38) | 16 | — | 39.3 | yes | — | — |
| 2026-12-30 | JHRV (jacksonhole-rendezvous-bowl) | 2026-12-31..2027-01-01 | 21 (12-32) | 23 | jacksonhole-raymer 21 | 27.0 | yes | 1.8 (1.1-2.7) → 2.2", error -0.40", in range; called 11.7:1, fell 10.5:1 | — |
| 2026-12-31 | CLN (alta) | 2027-01-01..2027-01-01 | 18 (13-29) | 16 | — | 27.0 | yes | — | — |
| 2026-12-31 | JHRV (jacksonhole-rendezvous-bowl) | 2027-01-01..2027-01-01 | 13 (9-22) | 11 | jacksonhole-raymer 9 | 13.0 | yes | 1.1 (0.6-1.9) → 1.1", error +0.00", in range; called 11.8:1, fell 10:1 | — |
| 2026-12-31 | STORM (steamboat-summit) | 2027-01-01..2027-01-01 | 0 (0-3) | 0 | steamboat-mid 0 | 0.0 | yes | — | — |
| 2026-12-31 | SMASS (snowmass) | 2027-01-01..2027-01-01 | 0 (0-3) | 0 | — | 0.0 | yes | — | — |
| 2026-12-31 (revision) | CLN (alta) | 2027-01-01..2027-01-01 | 16 (11-27) | 16 | — | 27.0 | yes | — | — |
| 2026-12-31 (revision) | JHRV (jacksonhole-rendezvous-bowl) | 2027-01-01..2027-01-01 | 13 (9-22) | 11 | jacksonhole-raymer 9 | 13.0 | yes | 1.1 (0.6-1.9) → 1.1", error +0.00", in range; called 11.8:1, fell 10:1 | — |
| 2026-12-31 (revision) | STORM (steamboat-summit) | 2027-01-01..2027-01-01 | 0 (0-3) | 0 | steamboat-mid 0 | 0.0 | yes | — | — |
| 2026-12-31 (revision) | SMASS (snowmass) | 2027-01-01..2027-01-01 | 0 (0-3) | 0 | — | 0.0 | yes | — | — |

## Experts and outside models against the same reports
Rows logged from the experts' and OpenSnow's own numbers (`pipeline/SCAN.md` Write step 4, "Expert rows"), issued from 2026-12-18 for report mornings after the issue day, scored like our snow rows: same stake, report mornings, error, range hit, width and interval score. Snow only; never in our tallies, slices, storms, version lines or the "no forecast logged" list. Range hit, width and interval score use rows with both ends given; "One end held" counts rows with one end only ("6+": reported >= 6; "up to 6": reported <= 6); error, bias and the pairs use rows with a most likely. "Ours" = our system row for the same issue day, site and mornings (several: the last the morning update logged, else the first), when it counts. Not an independent comparison: our same-day brief has usually read the expert's post before it issues, so "we're closer" compares a call made after seeing theirs. NBM = the NBM snow from the snapshot that day's brief read, same mornings (approx.). Each source's slices are ours (`pipeline/score_forecasts.py` header, "Slices"), taken on that source's own rows and storms, with our status rule: under 20 rows counts only, "reading size" at 30+ rows and 30+ independent storms, the 12"+ slice never graded. Our first-reading rule applies unchanged (header, "First reading"): a source's slice is read only at our first reading, which our 6"+ slice sets (a source at reading size doesn't bring it forward), only as a description, and only where the rows behind that statistic (its n) meet the same minimum. Few rows describe, they don't rank.

### Experts

**OpenSnow Daily Snow author (`opensnow`)**: 4 counted, 0 shown not counted, 0 waiting, 0 unscorable.
| Slice | N | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |
|---|---|---|---|---|---|---|---|---|---|
| every row | 4 | 25% (n=4) | 7.5 | 35.0 | — | 5.8 | -5.8 | n=4: 5.8 vs ours 4.0; they're closer in 1, we're closer in 2 | n=3: 7.7 vs NBM 5.1; closer than NBM in 0; at the old NBM point: n=1: 0.0 vs NBM 3.0; closer than NBM in 1 |
| CABTP (winterpark) | 1 | 100% (n=1) | 6.0 | 6.0 | — | 0.0 | +0.0 | n=1: 0.0 vs ours 1.0; they're closer in 1, we're closer in 0 | no NBM pairs; at the old NBM point: n=1: 0.0 vs NBM 3.0; closer than NBM in 1 |
| JHRV (jacksonhole-rendezvous-bowl) | 3 | 0% (n=3) | 8.0 | 44.7 | — | 7.7 | -7.7 | n=3: 7.7 vs ours 5.0; they're closer in 0, we're closer in 2 | n=3: 7.7 vs NBM 5.1; closer than NBM in 0 |

Slices: rows issued from 2026-12-17; rows issued before it in no slice: 0. Same definitions, thresholds and status as ours.
| Source slice | Rows | Independent storms | Status | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Snow: forecast or reported 6"+ | 4 | 2 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow: forecast or reported 12"+ | 2 | 1 | description only (never graded) | — | — | — | — | — | — | — | — |
| Snow: forecast or reported 3"+ | 4 | 2 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow 3"+: lead 1 | 2 | 1 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow 3"+: lead 2-3 | 2 | 2 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow 3"+: lead 4-7 | 0 | 0 | thin: counts only | — | — | — | — | — | — | — | — |
- 6"+ slice membership: both 4, forecast only 0, reported only 0.
- 12"+ slice membership: both 2, forecast only 0, reported only 0.
- 3"+ slice membership: both 4, forecast only 0, reported only 0.
- 3"+ rows in no lead slice (lead 0 or 8+ days): 0.

**NWS point forecast (`nws`)**: 66 counted, 0 shown not counted, 54 waiting, 31 unscorable.

Rebuilt by `pipeline/nws_rows.py` after their issue day, as of the brief's issue, from grids fetched by then: 30 of the 66 counted, 0 of the 54 waiting.

Read at the old point: 12 of the 66 counted (Copper, A-Basin and Winter Park read at the plume site, 6 to 8 km from the resort, before the lane moved to the resort). They are in "every row" and the slices, on their own line, and apart by site.
| Slice | N | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |
|---|---|---|---|---|---|---|---|---|---|
| every row | 66 | — | — | — | — | 4.1 | -2.7 | n=66: 4.1 vs ours 3.2; they're closer in 27, we're closer in 38 | n=54: 4.4 vs NBM 4.0; closer than NBM in 26; at the old NBM point: n=12: 2.5 vs NBM 2.5; closer than NBM in 6 |
| read at the old point | 12 | — | — | — | — | 2.5 | -1.0 | n=12: 2.5 vs ours 2.2; they're closer in 4, we're closer in 7 | no NBM pairs; at the old NBM point: n=12: 2.5 vs NBM 2.5; closer than NBM in 6 |
| every row but those | 54 | — | — | — | — | 4.4 | -3.1 | n=54: 4.4 vs ours 3.4; they're closer in 23, we're closer in 31 | n=54: 4.4 vs NBM 4.0; closer than NBM in 26 |
| rebuilt as of issue | 30 | — | — | — | — | 3.2 | -2.4 | n=30: 3.2 vs ours 2.4; they're closer in 10, we're closer in 19 | n=18: 3.7 vs NBM 3.6; closer than NBM in 8; at the old NBM point: n=12: 2.5 vs NBM 2.5; closer than NBM in 6 |
| made on the issue day | 36 | — | — | — | — | 4.8 | -3.0 | n=36: 4.8 vs ours 3.9; they're closer in 17, we're closer in 19 | n=36: 4.8 vs NBM 4.1; closer than NBM in 18 |
| CABTP (winterpark) | 4 | — | — | — | — | 1.9 | -1.9 | n=4: 1.9 vs ours 1.4; they're closer in 1, we're closer in 3 | n=4: 1.9 vs NBM 2.1; closer than NBM in 3 |
| CABTP (winterpark), old point | 4 | — | — | — | — | 1.6 | -1.6 | n=4: 1.6 vs ours 1.0; they're closer in 2, we're closer in 2 | no NBM pairs; at the old NBM point: n=4: 1.6 vs NBM 3.2; closer than NBM in 3 |
| CLN (alta) | 12 | — | — | — | — | 6.4 | -1.5 | n=12: 6.4 vs ours 3.9; they're closer in 4, we're closer in 8 | n=12: 6.4 vs NBM 6.3; closer than NBM in 5 |
| CO070 (copper), old point | 4 | — | — | — | — | 3.6 | -3.6 | n=4: 3.6 vs ours 3.0; they're closer in 0, we're closer in 3 | no NBM pairs; at the old NBM point: n=4: 3.6 vs NBM 3.6; closer than NBM in 2 |
| JHRV (jacksonhole-rendezvous-bowl) | 16 | — | — | — | — | 8.1 | -8.0 | n=16: 8.1 vs ours 6.3; they're closer in 4, we're closer in 12 | n=16: 8.1 vs NBM 5.5; closer than NBM in 4 |
| SCEC2 (arapahoebasin), old point | 4 | — | — | — | — | 2.3 | +2.3 | n=4: 2.3 vs ours 2.8; they're closer in 2, we're closer in 2 | no NBM pairs; at the old NBM point: n=4: 2.3 vs NBM 0.9; closer than NBM in 1 |
| SMASS (snowmass) | 10 | — | — | — | — | 1.0 | -0.8 | n=10: 1.0 vs ours 1.6; they're closer in 7, we're closer in 3 | n=10: 1.0 vs NBM 2.3; closer than NBM in 7 |
| STORM (steamboat-summit) | 12 | — | — | — | — | 1.4 | -0.6 | n=12: 1.4 vs ours 1.4; they're closer in 7, we're closer in 5 | n=12: 1.4 vs NBM 1.5; closer than NBM in 7 |

Slices: rows issued from 2026-12-17; rows issued before it in no slice: 0. Same definitions, thresholds and status as ours.
| Source slice | Rows | Independent storms | Status | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Snow: forecast or reported 6"+ | 45 | 7 | description | — | — | — | — | 5.4 | -3.6 | n=45: 5.4 vs ours 4.0; they're closer in 15, we're closer in 29 | n=34: 6.3 vs NBM 5.4; closer than NBM in 14; at the old NBM point: n=11: 2.6 vs NBM 2.7; closer than NBM in 5 |
| Snow: forecast or reported 12"+ | 21 | 4 | description only (never graded) | — | — | — | — | — | — | — | — |
| Snow: forecast or reported 3"+ | 58 | 8 | description | — | — | — | — | 4.6 | -3.1 | n=58: 4.6 vs ours 3.5; they're closer in 20, we're closer in 37 | n=46: 5.2 vs NBM 4.4; closer than NBM in 20; at the old NBM point: n=12: 2.5 vs NBM 2.5; closer than NBM in 6 |
| Snow 3"+: lead 1 | 18 | 8 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow 3"+: lead 2-3 | 24 | 7 | description | — | — | — | — | 4.2 | -3.8 | n=24: 4.2 vs ours 3.1; they're closer in 9, we're closer in 15 | n=18: 4.7 vs NBM 4.0; closer than NBM in 7; at the old NBM point: n=6: 2.6 vs NBM 2.5; closer than NBM in 3 |
| Snow 3"+: lead 4-7 | 16 | 6 | thin: counts only | — | — | — | — | — | — | — | — |
- 6"+ slice membership: both 28, forecast only 3, reported only 14.
- 12"+ slice membership: both 11, forecast only 0, reported only 10.
- 3"+ slice membership: both 47, forecast only 0, reported only 11.
- 3"+ rows in no lead slice (lead 0 or 8+ days): 0.

**Jim Steenburgh (Alta-Collins) (`steenburgh`)**: 0 counted, 0 shown not counted, 0 waiting, 0 unscorable.

**Seth Linden (`linden`)**: 0 counted, 0 shown not counted, 0 waiting, 0 unscorable.

- unscorable: nws 2026-12-18 CLN 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-18 JHRV 2026-12-19..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-18 STORM 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-18 SMASS 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-18 CABTP 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-18 SCEC2 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-18 CO070 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 CLN 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 JHRV 2026-12-20..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 STORM 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 SMASS 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 CABTP 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 SCEC2 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-19 CO070 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 CLN 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 JHRV 2026-12-21..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 JHRV 2026-12-25..2026-12-27: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 STORM 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 SMASS 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 CABTP 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 SCEC2 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-20 CO070 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 CLN 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 JHRV 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 JHRV 2026-12-25..2026-12-27: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 STORM 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 SMASS 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 CABTP 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 SCEC2 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 CO070 2026-12-22..2026-12-23: not from nws_rows.py: summed text periods count some 6 h steps twice
- unscorable: nws 2026-12-21 JHRV 2026-12-25..2026-12-27: not from nws_rows.py: summed text periods count some 6 h steps twice

### Outside models beside NBM

**OpenSnow per-resort model (snow-summary) (`opensnow-model`)**: 30 counted, 0 shown not counted, 20 waiting, 20 unscorable.

Built from the page's printed whole-inch ranges (their midpoints, summed), so it leans high: not OpenSnow's exact forecast.
| Slice | N | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |
|---|---|---|---|---|---|---|---|---|---|
| every row | 30 | — | — | — | — | 1.9 | +1.8 | no pairs | n=30: 1.9 vs NBM 1.2; closer than NBM in 11 |
| CABTP (winterpark) | 6 | — | — | — | — | 1.8 | +1.8 | no pairs | n=6: 1.8 vs NBM 1.2; closer than NBM in 3 |
| CO070 (copper) | 6 | — | — | — | — | 2.2 | +2.2 | no pairs | n=6: 2.2 vs NBM 0.8; closer than NBM in 1 |
| SCEC2 (arapahoebasin) | 6 | — | — | — | — | 2.1 | +2.1 | no pairs | n=6: 2.1 vs NBM 0.7; closer than NBM in 1 |
| SMASS (snowmass) | 6 | — | — | — | — | 0.7 | +0.2 | no pairs | n=6: 0.7 vs NBM 1.3; closer than NBM in 5 |
| STORM (steamboat-summit) | 6 | — | — | — | — | 2.9 | +2.9 | no pairs | n=6: 2.9 vs NBM 2.0; closer than NBM in 1 |

Slices: rows issued from 2026-12-17; rows issued before it in no slice: 0. Same definitions, thresholds and status as ours.
| Source slice | Rows | Independent storms | Status | Range hit (both ends) | Mean width | Interval score | One end held | Mean abs err | Bias | Vs our row (mean abs err) | Vs NBM snow (mean abs err) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Snow: forecast or reported 6"+ | 8 | 1 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow: forecast or reported 12"+ | 0 | 0 | description only (never graded) | — | — | — | — | — | — | — | — |
| Snow: forecast or reported 3"+ | 20 | 1 | description | — | — | — | — | 2.4 | +2.2 | no pairs | n=20: 2.4 vs NBM 1.6; closer than NBM in 9 |
| Snow 3"+: lead 1 | 20 | 1 | description | — | — | — | — | 2.4 | +2.2 | no pairs | n=20: 2.4 vs NBM 1.6; closer than NBM in 9 |
| Snow 3"+: lead 2-3 | 0 | 0 | thin: counts only | — | — | — | — | — | — | — | — |
| Snow 3"+: lead 4-7 | 0 | 0 | thin: counts only | — | — | — | — | — | — | — | — |
- 6"+ slice membership: both 2, forecast only 6, reported only 0.
- 12"+ slice membership: both 0, forecast only 0, reported only 0.
- 3"+ slice membership: both 15, forecast only 4, reported only 1.
- 3"+ rows in no lead slice (lead 0 or 8+ days): 0.

- unscorable: opensnow-model 2026-12-18 STORM 2026-12-19..2026-12-23: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-18 CABTP 2026-12-19..2026-12-23: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-18 SCEC2 2026-12-19..2026-12-23: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-18 CO070 2026-12-19..2026-12-23: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-18 SMASS 2026-12-19..2026-12-23: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-19 STORM 2026-12-20..2026-12-24: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-19 CABTP 2026-12-20..2026-12-24: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-19 SCEC2 2026-12-20..2026-12-24: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-19 CO070 2026-12-20..2026-12-24: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-19 SMASS 2026-12-20..2026-12-24: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-20 STORM 2026-12-21..2026-12-25: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-20 CABTP 2026-12-21..2026-12-25: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-20 SCEC2 2026-12-21..2026-12-25: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-20 CO070 2026-12-21..2026-12-25: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-20 SMASS 2026-12-21..2026-12-25: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-21 STORM 2026-12-22..2026-12-26: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-21 CABTP 2026-12-22..2026-12-26: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-21 SCEC2 2026-12-22..2026-12-26: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-21 CO070 2026-12-22..2026-12-26: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings
- unscorable: opensnow-model 2026-12-21 SMASS 2026-12-22..2026-12-26: not from opensnow_row.py: a 5-day page total covers other hours than these report mornings

### model: Utah Snow Ensemble at Alta, beside the NBM (definitions: `pipeline/score_forecasts.py` header, "Utah Snow Ensemble rows")
The University of Utah's 82-member ensemble, its own numbers for its grid point nearest Alta-Collins: most likely = the change in the cumulative median over the window, a proxy for the median 24 h amount, not that median. No range is graded: P10-P90 changes are not an 80% interval (they can cross), so range hit, width and interval score are withheld. Scored against Alta's report (the Collins plot) for one morning, at each lead 1-7 from the 00z run of the issue date, only if that run is shown to have been posted by the issue time, 10:00 MT (else the pair is dropped, never given an older run). The ensemble's 24 h is 12Z to 12Z: +1 h from the stake's 04:00 MST window, uncorrected. NBM: the Blend snapshot fetched by 10:00 MT that day, its 24 h to 06:00 MT (approx.). Model rows, not our forecasts: a description, never a finding. A slice under 20 rows prints counts only; the 12"+ slice is never graded.
Dropped by the posting check (one per site, morning and lead, with or without a report): 0 posted late; 14 not shown to be posted by the issue time; 0 posting log unreadable.
Rows counted: 87 (by lead 1-7: 14, 13, 14, 13, 12, 11, 10); scored but not counted (not a verified report): 2; built, no report on file: 6; runs kept: CLN 33.
No row (one per morning and lead): 28 before the archive's first run; 17 not archived.

| Slice | Rows | Independent storms | Status | Mean abs err (proxy median) | Bias | Ensemble vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|
| model: Utah Snow Ensemble: median or reported 6"+ | 18 | 3 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble: median or reported 12"+ | 12 | 2 | description only (never graded) | — | — | — |
| model: Utah Snow Ensemble: median or reported 3"+ | 27 | 4 | description | 4.5 | -3.2 | 4.5 vs NBM 4.6 (n=27, the ensemble is closer in 14) |
| model: Utah Snow Ensemble 3"+: lead 1 | 4 | 3 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble 3"+: lead 2-3 | 8 | 3 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble 3"+: lead 4-7 | 15 | 4 | thin: counts only | — | — | — |
- 6"+ slice membership: both 11, median only 0, reported only 7.
- 12"+ slice membership: both 0, median only 0, reported only 12.
- 3"+ slice membership: both 19, median only 2, reported only 6.

### model: Utah Snow Ensemble, GEFS mean (read from image) at seven plume sites, beside the NBM (pixel reading, unverified; definitions: `pipeline/score_forecasts.py` header, "Utah Snow Ensemble family means")
This family's mean line read by pixel from the ensemble's plume for each site (Accumulated Snow panel; `pipeline/utah_fam_read.py`). Nothing verifies the reading itself; each step is only checked for plausibility: at CLN against the same run's pooled Min-Max; at JHRV, STORM, CABTP, SCEC2, CO070, SMASS (no pooled text page) only the WEAKER check, inside the chart's own axis range; everywhere for not falling. Most likely = the change in the family mean over the window, which is exactly that family's mean 24 h amount. No range. Rows where the two thick lines overlapped carry both families the visible line's value (flag "overlap"). Each site against its own stake and report morning; run and window as the pooled rows, only if that site's picture is shown to have been posted by 10:00 MT on the issue date (else the pair is dropped, never given an older run). The pooled rows need the text page's time instead, so the two can cover different mornings: compare them only on mornings and leads both have. Window ends (+0 h, +1 h from each stake's report-time window, uncorrected; a stake with no stated report time has no rows); NBM and slices as the pooled rows, all sites pooled in each slice. Model rows, not our forecasts: a description, never a finding. A slice under 20 rows prints counts only; the 12"+ slice is never graded.

Old NBM point: 106 row(s) at CO070, SCEC2 have an NBM value read at the plume site, 6 to 8 km from the resort, before the lane moved to the resort (`pipeline/flow.json` `fcst_point`). They are compared apart, never averaged with the rest.
Rows with an overlap step: 245 of 538 scored (236 of 519 counted). Counted by site: CLN 97, JHRV 107, STORM 107, CABTP 0, SCEC2 104, CO070 104, SMASS 0.
Dropped by the posting check (one per site, morning and lead, with or without a report): 0 posted late; 805 not shown to be posted by the issue time; 0 posting log unreadable.
Rows counted: 519 (by lead 1-7: 75, 76, 82, 79, 74, 69, 64); scored but not counted (not a verified report): 19; built, no report on file: 32; runs kept: CABTP 76, CLN 76, CO070 76, JHRV 76, SCEC2 76, SMASS 76, STORM 76.
No row (one per morning and lead): 658 no report time for this stake in obs.json (report_mt); 140 before the archive's first run; 120 not archived; 2 no mean at 2026-12-21T12Z: outside the pooled Min-Max (0-0.1); 1 no mean at 2026-12-12T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-13T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-14T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-15T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-16T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-17T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-18T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-21T12Z: outside the pooled Min-Max (0-0).

| Slice | Rows | Independent storms | Status | Mean abs err (family mean) | Bias | Ensemble vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified]: mean or reported 6"+ | 57 | 9 | description | 5.7 | -2.3 | 5.9 vs NBM 4.9 (n=48, the family mean is closer in 17); at the old NBM point: 4.2 vs NBM 3.3 (n=7, the family mean is closer in 2) |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified]: mean or reported 12"+ | 30 | 4 | description only (never graded) | — | — | — |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified]: mean or reported 3"+ | 166 | 14 | description | 3.2 | -0.5 | 3.3 vs NBM 3.1 (n=130, the family mean is closer in 61, tied 2); at the old NBM point: 2.7 vs NBM 1.8 (n=26, the family mean is closer in 5, tied 1) |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified] 3"+: lead 1 | 19 | 10 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified] 3"+: lead 2-3 | 51 | 11 | description | 2.9 | -0.2 | 3.0 vs NBM 3.0 (n=38, the family mean is closer in 20); at the old NBM point: 2.9 vs NBM 2.1 (n=11, the family mean is closer in 3) |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified] 3"+: lead 4-7 | 96 | 14 | description | 3.5 | -0.6 | 3.6 vs NBM 3.2 (n=75, the family mean is closer in 31, tied 1); at the old NBM point: 2.6 vs NBM 1.6 (n=13, the family mean is closer in 1, tied 1) |
- 6"+ slice membership: both 24, mean only 7, reported only 26.
- 12"+ slice membership: both 7, mean only 4, reported only 19.
- 3"+ slice membership: both 77, mean only 44, reported only 45.

### model: Utah Snow Ensemble, ECMWF mean (read from image) at seven plume sites, beside the NBM (pixel reading, unverified; definitions: `pipeline/score_forecasts.py` header, "Utah Snow Ensemble family means")
This family's mean line read by pixel from the ensemble's plume for each site (Accumulated Snow panel; `pipeline/utah_fam_read.py`). Nothing verifies the reading itself; each step is only checked for plausibility: at CLN against the same run's pooled Min-Max; at JHRV, STORM, CABTP, SCEC2, CO070, SMASS (no pooled text page) only the WEAKER check, inside the chart's own axis range; everywhere for not falling. Most likely = the change in the family mean over the window, which is exactly that family's mean 24 h amount. No range. Rows where the two thick lines overlapped carry both families the visible line's value (flag "overlap"). Each site against its own stake and report morning; run and window as the pooled rows, only if that site's picture is shown to have been posted by 10:00 MT on the issue date (else the pair is dropped, never given an older run). The pooled rows need the text page's time instead, so the two can cover different mornings: compare them only on mornings and leads both have. Window ends (+0 h, +1 h from each stake's report-time window, uncorrected; a stake with no stated report time has no rows); NBM and slices as the pooled rows, all sites pooled in each slice. Model rows, not our forecasts: a description, never a finding. A slice under 20 rows prints counts only; the 12"+ slice is never graded.

Old NBM point: 73 row(s) at CO070, SCEC2 have an NBM value read at the plume site, 6 to 8 km from the resort, before the lane moved to the resort (`pipeline/flow.json` `fcst_point`). They are compared apart, never averaged with the rest.
Rows with an overlap step: 197 of 439 scored (189 of 423 counted). Counted by site: CLN 88, JHRV 85, STORM 94, CABTP 0, SCEC2 79, CO070 77, SMASS 0.
Dropped by the posting check (one per site, morning and lead, with or without a report): 0 posted late; 805 not shown to be posted by the issue time; 0 posting log unreadable.
Rows counted: 423 (by lead 1-7: 52, 56, 64, 68, 61, 61, 61); scored but not counted (not a verified report): 16; built, no report on file: 25; runs kept: CABTP 76, CLN 76, CO070 76, JHRV 76, SCEC2 76, SMASS 76, STORM 76.
No row (one per morning and lead): 658 no report time for this stake in obs.json (report_mt); 140 before the archive's first run; 120 not archived; 14 no mean at 2026-12-21T12Z: missing: line not found; 13 no mean at 2026-12-22T12Z: missing: line not found; 7 no mean at 2026-12-20T12Z: missing: line not found; 3 no mean at 2026-12-19T12Z: missing: line not found; 3 no mean at 2027-01-01T12Z: missing: line not found; 3 no mean at 2027-01-02T12Z: missing: line not found; 2 no mean at 2026-12-21T12Z: outside the pooled Min-Max (0-0.1); 2 no mean at 2026-12-27T12Z: overlap value above a later own reading (4.37); 2 no mean at 2026-12-31T12Z: overlap value above a later own reading (7.12); 2 no mean at 2026-12-11T12Z: missing: line not found; 2 no mean at 2026-12-18T12Z: missing: line not found; 2 no mean at 2026-12-19T12Z: falls below an earlier step (4.98); 2 no mean at 2026-12-27T12Z: overlap value above a later own reading (3.31); 2 no mean at 2026-12-27T12Z: overlap value above a later own reading (8.65); 2 no mean at 2027-01-01T12Z: overlap value above a later own reading (2.99); 2 no mean at 2026-12-17T12Z: overlap value above a later own reading (1.1); 2 no mean at 2026-12-17T12Z: overlap value above a later own reading (12.3); 2 no mean at 2026-12-19T12Z: overlap value above a later own reading (1.7); 2 no mean at 2026-12-19T12Z: overlap value above a later own reading (1.75); 2 no mean at 2026-12-21T12Z: falls below an earlier step (1.86); 2 no mean at 2026-12-24T12Z: overlap value above a later own reading (4.97); 2 no mean at 2026-12-24T12Z: overlap value above a later own reading (8.98); 2 no mean at 2026-12-25T12Z: missing: line not found; 2 no mean at 2026-12-29T12Z: overlap value above a later own reading (10.08); 2 no mean at 2027-01-01T12Z: falls below an earlier step (14.59); 2 no mean at 2026-12-29T12Z: falls below an earlier step (3.1); 2 no mean at 2026-12-29T12Z: overlap value above a later own reading (5.76); 2 no mean at 2026-12-25T12Z: falls below an earlier step (3.36); 2 no mean at 2026-12-30T12Z: falls below an earlier step (5.86); 2 no mean at 2027-01-01T12Z: falls below an earlier step (2.41); 1 no mean at 2026-12-12T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-13T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-13T12Z: overlap value above a later own reading (1.91); 1 no mean at 2026-12-14T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-15T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-16T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-17T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-18T12Z: no text run for the pooled Min-Max check; 1 no mean at 2026-12-21T12Z: outside the pooled Min-Max (0-0); 1 no mean at 2026-12-23T12Z: overlap value above a later own reading (1.7); 1 no mean at 2026-12-17T12Z: missing: line not found; 1 no mean at 2026-12-23T12Z: missing: line not found; 1 no mean at 2026-12-26T12Z: overlap value above a later own reading (3.31); 1 no mean at 2026-12-29T12Z: missing: line not found; 1 no mean at 2026-12-30T12Z: missing: line not found; 1 no mean at 2026-12-31T12Z: missing: line not found; 1 no mean at 2026-12-16T12Z: overlap value above a later own reading (12.3); 1 no mean at 2026-12-23T12Z: overlap value above a later own reading (8.98); 1 no mean at 2026-12-28T12Z: overlap value above a later own reading (10.08); 1 no mean at 2026-12-28T12Z: falls below an earlier step (3.1); 1 no mean at 2026-12-28T12Z: overlap value above a later own reading (5.76); 1 no mean at 2027-01-02T12Z: overlap value above a later own reading (3.26); 1 no mean at 2026-12-24T12Z: falls below an earlier step (3.36); 1 no mean at 2026-12-28T12Z: falls below an earlier step (5.86); 1 no mean at 2026-12-29T12Z: falls below an earlier step (5.86).

| Slice | Rows | Independent storms | Status | Mean abs err (family mean) | Bias | Ensemble vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified]: mean or reported 6"+ | 45 | 7 | description | 5.5 | -5.0 | 5.6 vs NBM 5.0 (n=40, the family mean is closer in 17); at the old NBM point: 3.6 vs NBM 3.7 (n=3, the family mean is closer in 1) |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified]: mean or reported 12"+ | 23 | 4 | description only (never graded) | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified]: mean or reported 3"+ | 122 | 13 | description | 3.2 | -1.8 | 3.3 vs NBM 3.4 (n=99, the family mean is closer in 52, tied 3); at the old NBM point: 2.8 vs NBM 2.0 (n=15, the family mean is closer in 6) |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified] 3"+: lead 1 | 13 | 9 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified] 3"+: lead 2-3 | 33 | 11 | description | 2.9 | -2.3 | 3.1 vs NBM 3.6 (n=25, the family mean is closer in 16, tied 1); at the old NBM point: 2.5 vs NBM 2.4 (n=6, the family mean is closer in 3) |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified] 3"+: lead 4-7 | 76 | 12 | description | 3.5 | -1.8 | 3.6 vs NBM 3.3 (n=61, the family mean is closer in 25, tied 2); at the old NBM point: 2.9 vs NBM 1.8 (n=9, the family mean is closer in 3) |
- 6"+ slice membership: both 13, mean only 3, reported only 29.
- 12"+ slice membership: both 0, mean only 0, reported only 23.
- 3"+ slice membership: both 68, mean only 19, reported only 35.
### Jackson Hole headline shadow (a test, not a call)
Source `shadow-jh155`: on issue days when the 06z NBM gives 6 to under 12" for Jackson's report mornings two and three days out, 1.55 x that, scored against the resort headline (`jacksonhole`), not Rendezvous Bowl, beside raw NBM on the same row. Definitions and the reading rule: this script's header, "Jackson Hole headline shadow".
Counted rows: 2; units (overlapping or touching mornings): 1; waiting: 0; not counted: 0.
Closed Dec 26 2026, unread: too few cases by April (needs 20). No new rows. Counts only.

### Tomorrow's number: the three-model average against NBM alone (trial)
The average of NBM, HRRR and the Utah RRFS chart is where the next morning's number starts at five resorts; NBM off the same run stands beside it. Two model numbers, not our call. Mornings on which a model said 3"+. Definitions: this script's header, "Three-model start".
**Storms: the average closer in 3, NBM closer in 2, even 0.** Read once, at 20 storms with a winner (5 so far) or on Apr 30 2027; until then a tally, not an answer.
Mornings compared: 8; waiting for a report: 5; no average (a model missing): 0; no usable report: 0; rows that can't be read: 0.

| Report (newest 10) | Site | Run | Average | NBM alone | Reported | Closer |
|---|---|---|---|---|---|---|
| 2026-12-26 | CLN | 06z | 4.5 | 3.9 | 4 | NBM |
| 2026-12-26 | JHRV | 12z | 4.1 | 2.4 | 12 | average |
| 2026-12-26 | STORM | 12z | 3.4 | 3.6 | 3 | average |
| 2026-12-27 | JHRV | 12z | 2.4 | 1.9 | 4 | average |
| 2026-12-31 | CLN | 06z | 6.4 | 8.4 | 0 | average |
| 2026-12-31 | JHRV | 12z | 14.3 | 13.3 | 12 | NBM |
| 2027-01-01 | CLN | 06z | 24.1 | 28.4 | 16 | average |
| 2027-01-01 | JHRV | 12z | 11.6 | 10.6 | 11 | NBM |


## Water at SNOTEL (diagnostic)
Water at SNOTEL (site mean over the stations fixed at issue), calendar days MT. Last full obs day: 2027-01-01. Rows logged: 228, 43 of them same-day revisions, not in the counts that follow; scored: 118; pending: 67; unscorable: 0.
Scored population: only the rows the brief logs (from Dec 17 2026 every site amount the brief gives; before that, most likely water ≥ 0.15" or the site at WATCH, plus Winter Park, A-Basin and Copper from Dec 16), so every number here is conditional on that rule; storms outside it show only in the last list.
Range = our low-high, logged as ~P10-P90, so ~80% should hit. Width = hi - lo. Interval score = width plus 10× the distance outside the range (lower is better). Error = forecast minus observed (positive = too wet). NBM comparisons require the recorded issue snapshot and complete hourly water over the same days. Shifted, legacy and unverified values are excluded. NBM water more than 36 h past its run comes from longer totals that run low since NBM v5.0, so beating it there on water says little.

| Slice | Rows | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM, mean abs err |
|---|---|---|---|---|---|---|---|
| All | 116 (23 storms) | 78% | 0.77 | 1.14 | 0.24 | +0.00 | 0.27 vs NBM 0.32 (n=86, we're closer in 48); at the plume site (gauge check): 0.03 vs NBM 0.06 (n=5, we're closer in 4); at the old NBM point: 0.15 vs NBM 0.09 (n=21, we're closer in 2) |
| Confidence medium | 24 (17 storms) | 62% | 0.51 | 1.15 | 0.21 | -0.06 | 0.20 vs NBM 0.18 (n=15, we're closer in 8); at the old NBM point: 0.14 vs NBM 0.14 (n=6, we're closer in 2) |
| Confidence low | 92 (16 storms) | 82% | 0.83 | 1.13 | 0.25 | +0.02 | 0.29 vs NBM 0.35 (n=71, we're closer in 40); at the plume site (gauge check): 0.03 vs NBM 0.06 (n=5, we're closer in 4); at the old NBM point: 0.15 vs NBM 0.07 (n=15, we're closer in 0) |
| Lead 1 day | 53 (23 storms) | 74% | 0.60 | 1.01 | 0.20 | +0.02 | 0.21 vs NBM 0.23 (n=38, we're closer in 22); at the plume site (gauge check): 0.04 vs NBM 0.07 (n=3, we're closer in 2); at the old NBM point: 0.15 vs NBM 0.12 (n=9, we're closer in 2) |
| Lead 2-3 days | 28 (14 storms) | 89% | 0.77 | 1.04 | 0.23 | -0.02 | 0.28 vs NBM 0.36 (n=20, we're closer in 14); at the plume site (gauge check): 0.00 vs NBM 0.05 (n=2, we're closer in 2); at the old NBM point: 0.15 vs NBM 0.07 (n=6, we're closer in 0) |
| Lead 4+ days | 35 (12 storms) | 74% | 1.01 | 1.40 | 0.32 | -0.02 | 0.36 vs NBM 0.42 (n=28, we're closer in 12); at the old NBM point: 0.15 vs NBM 0.06 (n=6, we're closer in 0) |
| Site CABTP | 12 (3 storms) | 83% | 0.38 | 0.47 | 0.08 | +0.06 | at the plume site (gauge check): 0.03 vs NBM 0.06 (n=5, we're closer in 4); at the old NBM point: 0.13 vs NBM 0.07 (n=7, we're closer in 1) |
| Site CLN | 23 (4 storms) | 83% | 1.25 | 1.47 | 0.26 | -0.10 | 0.24 vs NBM 0.44 (n=22, we're closer in 17) |
| Site CO070 | 7 (2 storms) | 86% | 0.44 | 0.54 | 0.15 | +0.15 | no NBM pairs; at the old NBM point: 0.15 vs NBM 0.08 (n=7, we're closer in 0) |
| Site JHRV | 27 (4 storms) | 74% | 1.10 | 1.53 | 0.42 | -0.08 | 0.45 vs NBM 0.41 (n=25, we're closer in 11) |
| Site SCEC2 | 7 (2 storms) | 86% | 0.48 | 0.53 | 0.17 | +0.17 | no NBM pairs; at the old NBM point: 0.17 vs NBM 0.11 (n=7, we're closer in 1) |
| Site SMASS | 18 (4 storms) | 94% | 0.48 | 0.49 | 0.10 | +0.06 | 0.10 vs NBM 0.11 (n=18, we're closer in 8) |
| Site STORM | 22 (4 storms) | 55% | 0.49 | 1.58 | 0.27 | +0.02 | 0.25 vs NBM 0.26 (n=21, we're closer in 12) |
| Blind second forecaster | 2 (2 storms) | 50% | 1.20 | 1.70 | 0.53 | -0.53 | 0.53 vs NBM 0.78 (n=2, we're closer in 2) |

Old NBM point: 21 row(s) at CABTP, CO070, SCEC2 have an NBM value read at the plume site, 6 to 8 km from the resort, before the lane moved to the resort (`pipeline/flow.json` `fcst_point`). They are compared apart, never averaged with the rest.

Gauge check: 5 row(s) at CABTP are compared with NBM water read at the plume site, where RRFS and HRRR are read, not at the resort. The resort read's water is beside it under "NBM water at two points"; NBM snow is always the resort read.

Storms: 36 (every logged row for one site whose days overlap or touch is one storm). 27 have a final call (the last row issued before the storm's first day that covers all of it and has all three water numbers); 14 of those are scored: 9 of 14 in range.

### Latest scored (newest 10)
| Issued | Site | Window | Ours (lo-hi) | Obs | NBM | Hit |
|---|---|---|---|---|---|---|
| 2026-12-30 | CLN | 2026-12-31..2026-12-31 | 1.5 (0.6-2.7) | 1.15 | 2.38 | yes |
| 2026-12-30 | JHRV | 2026-12-31..2026-12-31 | 1.0 (0.5-1.8) | 0.9 | 1.17 | yes |
| 2026-12-31 | CLN | 2026-12-31..2026-12-31 | 2.2 (1.2-3.4) | 1.15 | 1.81 | no |
| 2026-12-31 | JHRV | 2026-12-31..2026-12-31 | 1.0 (0.5-1.7) | 0.9 | 1.09 | yes |
| 2026-12-31 | STORM | 2026-12-31..2026-12-31 | 0 (0-0.3) | 0.0 | 0.0 | yes |
| 2026-12-31 | SMASS | 2026-12-31..2026-12-31 | 0 (0-0.3) | 0.0 | 0.0 | yes |
| 2026-12-31 (revision) | CLN | 2026-12-31..2026-12-31 | 2.0 (1.1-3.2) | 1.15 | 1.81 | yes |
| 2026-12-31 (revision) | JHRV | 2026-12-31..2026-12-31 | 1.0 (0.5-1.7) | 0.9 | 1.09 | yes |
| 2026-12-31 (revision) | STORM | 2026-12-31..2026-12-31 | 0 (0-0.3) | 0.0 | 0.0 | yes |
| 2026-12-31 (revision) | SMASS | 2026-12-31..2026-12-31 | 0 (0-0.3) | 0.0 | 0.0 | yes |

### RRFS rows (built by the scorer from the RRFS save; rule in score_forecasts.py's header)
RRFS rows: the ensemble mean only, so no range. The water rows are SNOTEL gauges, not the resort: the resort's reported snow is what a chase is judged on (DECISIONS.md Dec 16). Water against SNOTEL's own day (midnight to midnight PST, 08Z, an exact stored hour; the system's water rows are calendar days MT, 1 h earlier, uncorrected). Water runs: night-before = latest run covering the whole day and posted (start + 5 h) by 20:00 MT the day before; morning-of = by 06:00 MT that day. Snow against the stake's report clock (obs.json report_mt), one run per morning (latest-covering): the latest run that starts at or before the report time the morning before. For a 05:00 stake that is 12z the day before, on screen from about 10:00 MST that day (in daylight time 06z, from about 05:00 MDT); for Alta (04:00 MST all year) 06z, from about 04:00 MST. It is not the run on screen at 20:00 the night before. Pairing: each site line gives the distance from the saved model point to its gauge(s) or stake; co-located = within 2.5 km (blend_score.py's cuts; 5 km the wider one). Only co-located pairs enter the table; a far pair is not a test of RRFS. RRFS rows never count as a forecast logged in the list below. Cells under 20 rows print n only (ROADMAP §3).

| RRFS, single days, co-located pairs only (not storm windows: not comparable with the System tables) | Rows (days) | Mean abs err | Bias |
|---|---|---|---|
| RRFS NOAA water mean (rrfs), night-before run, every station day | 74 (37 days) | 0.14 | -0.01 |
| RRFS NOAA water mean (rrfs), night-before run, wet days | 50 (33 days) | 0.20 | -0.02 |
| RRFS NOAA water mean (rrfs), morning-of run, every station day | 74 (37 days) | 0.12 | -0.05 |
| RRFS NOAA water mean (rrfs), morning-of run, wet days | 49 (33 days) | 0.18 | -0.08 |
| RRFS model snow mean (rrfs-model), latest-covering run | 18 (18 days; under 20: no statistic) | — | — |
| RRFS Utah plume snow mean (rrfs-utah), latest-covering run | 15 (15 days; under 20: no statistic) | — | — |
- RRFS rrfs: rows built 1295, scored 518 (37 days).
  - RRFS rrfs CABTP: night-before n=37 (37 days) abs err 0.10 bias -0.04, morning-of n=37 (37 days) abs err 0.09 bias -0.06; model point to Berthoud Summit 0.9 km: co-located.
  - RRFS rrfs CLN: night-before n=37 (37 days) abs err 0.17 bias +0.01, morning-of n=37 (37 days) abs err 0.15 bias -0.04; model point to Atwater (Alta) 1.7 km, Snowbird 1.8 km: co-located.
  - RRFS rrfs CO070: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Copper Mountain 6.4 km: mismatched.
  - RRFS rrfs JHRV: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Phillips Bench (Teton Pass) 8.4 km: mismatched.
  - RRFS rrfs SCEC2: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Grizzly Peak 5.0 km, Loveland Basin 1.5 km: mismatched; within 5 km.
  - RRFS rrfs SMASS: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Castle Peak 24.4 km, Independence Pass 32.8 km: mismatched.
  - RRFS rrfs STORM: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Tower (Buffalo Pass) 9.5 km: mismatched.
  - RRFS rrfs, no row (one per site, day and run label): 21 not in the save.
- RRFS rrfs-model: rows built 465, scored 104 (21 days) (92 on a counted report).
  - RRFS rrfs-model CLN: latest-covering n=18 (18 days); model point to Alta-Collins plot (flow.json) 1.7 km: co-located.
  - RRFS rrfs-model CO070: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model JHRV: latest-covering n=19 (19 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model SCEC2: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model STORM: latest-covering n=19 (19 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model, no row (one per site, day and run label): 190 no report time for this stake in obs.json (report_mt); 10 not in the save.
- RRFS rrfs-utah: rows built 90, scored 86 (18 days) (86 on a counted report).
  - RRFS rrfs-utah CLN: latest-covering n=15 (15 days); model point to Alta-Collins plot (flow.json) 1.8 km: co-located.
  - RRFS rrfs-utah CO070: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah JHRV: latest-covering n=17 (17 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah SCEC2: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah STORM: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah, no row (one per site, day and run label): 370 chart absent; 190 no report time for this stake in obs.json (report_mt); 10 chart not read; 5 chart unverified.
- RRFS rrfs-utah chart-days (one per run, site and window): kept 90 (verified 90; NOAA water mean 0.13" (n=90)); left out 5 (unverified 5; NOAA water mean 0.20" (n=5)); no picture or not read 380 (absent 370, not read 10; NOAA water mean 0.13" (n=370)). A wetter mean on the left-out days would mean the verified-only score leans dry.
- RRFS points at SMASS: rrfs and rrfs-model read the site's grid point 39.2002, -106.9565; rrfs-utah the picture's, whose NOAA grid point is 39.1734, -106.9529 (3.0 km apart). Which one is scored is Aybars's call (DECISIONS.md Dec 16).

| RRFS row (newest 12) | Day | Run | Window (UTC) | RRFS | Observed | Error | Counted | Pairing |
|---|---|---|---|---|---|---|---|---|
| RRFS rrfs STORM morning-of | 2027-01-01 | 2027010106 | 2027-01-01T08Z..2027-01-02T08Z | 0 | 0.1 | -0.1 | yes | Tower (Buffalo Pass) 9.5 km: mismatched |
| RRFS rrfs STORM night-before | 2027-01-01 | 2026123118 | 2027-01-01T08Z..2027-01-02T08Z | 0 | 0.1 | -0.1 | yes | Tower (Buffalo Pass) 9.5 km: mismatched |
| RRFS rrfs-model CLN latest-covering | 2027-01-01 | 2026123106 | 2026-12-31T11Z..2027-01-01T11Z | 23.8265 | 16 | +7.8265 | yes | Alta-Collins plot (flow.json) 1.7 km: co-located |
| RRFS rrfs-model CO070 latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 0 | 0 | +0 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model JHRV latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 11.311 | 11 | +0.311 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model SCEC2 latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 0 | 0 | +0 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model STORM latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 0.0003 | 0 | +0.0003 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah CLN latest-covering | 2027-01-01 | 2026123106 | 2026-12-31T11Z..2027-01-01T11Z | 27.2187 | 16 | +11.2187 | yes | Alta-Collins plot (flow.json) 1.8 km: co-located |
| RRFS rrfs-utah CO070 latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 0 | 0 | +0 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah JHRV latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 9.8582 | 11 | -1.1418 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah SCEC2 latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 0 | 0 | +0 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah STORM latest-covering | 2027-01-01 | 2026123112 | 2026-12-31T12Z..2027-01-01T12Z | 0 | 0 | +0 | yes | stake: distance not measured: not co-located |

### HRRR rows and the same-day baseline (built by the scorer; rule in score_forecasts.py's header)
HRRR rows are built exactly as the RRFS rows above (same windows, same run for each label, same points), from HRRR's own numbers saved beside RRFS. One deterministic run, so no range; error = HRRR minus observed. Blend water (the NBM lane's snapshot newest by the same cutoffs) is scored on the same station days. None of these rows counts as a forecast logged. The pairing table puts the members on the same site-days only: a day missing any member is dropped from that set; one observation per site-day; co-located RRFS pairs only; cells under 20 rows print n only.

| HRRR, single days, co-located pairs only (not storm windows) | Rows (days) | Mean abs err | Bias |
|---|---|---|---|
| HRRR water (hrrr), night-before run, every station day | 74 (37 days) | 0.16 | +0.02 |
| HRRR water (hrrr), night-before run, wet days | 52 (33 days) | 0.22 | +0.03 |
| HRRR water (hrrr), morning-of run, every station day | 74 (37 days) | 0.12 | -0.05 |
| HRRR water (hrrr), morning-of run, wet days | 49 (33 days) | 0.17 | -0.08 |
| HRRR model snow (hrrr-model), latest-covering run | 18 (18 days; under 20: no statistic) | — | — |
- HRRR hrrr: rows built 1295, scored 518 (37 days).
  - HRRR hrrr CABTP: night-before n=37 (37 days) abs err 0.10 bias -0.01, morning-of n=37 (37 days) abs err 0.09 bias -0.03; model point to Berthoud Summit 0.9 km: co-located.
  - HRRR hrrr CLN: night-before n=37 (37 days) abs err 0.21 bias +0.05, morning-of n=37 (37 days) abs err 0.15 bias -0.07; model point to Atwater (Alta) 1.7 km, Snowbird 1.8 km: co-located.
  - HRRR hrrr CO070: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Copper Mountain 6.4 km: mismatched.
  - HRRR hrrr JHRV: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Phillips Bench (Teton Pass) 8.4 km: mismatched.
  - HRRR hrrr SCEC2: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Grizzly Peak 5.0 km, Loveland Basin 1.5 km: mismatched; within 5 km.
  - HRRR hrrr SMASS: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Castle Peak 24.4 km, Independence Pass 32.8 km: mismatched.
  - HRRR hrrr STORM: night-before n=37 (37 days), morning-of n=37 (37 days); model point to Tower (Buffalo Pass) 9.5 km: mismatched.
  - HRRR hrrr, no row (one per site, day and run label): 7 not in the save.
- HRRR hrrr-model: rows built 465, scored 104 (21 days) (92 on a counted report).
  - HRRR hrrr-model CLN: latest-covering n=18 (18 days); model point to Alta-Collins plot (flow.json) 1.7 km: co-located.
  - HRRR hrrr-model CO070: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model JHRV: latest-covering n=19 (19 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model SCEC2: latest-covering n=18 (18 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model STORM: latest-covering n=19 (19 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model, no row (one per site, day and run label): 188 no report time for this stake in obs.json (report_mt); 5 not in the save.
- Blend (blend): rows built 266, scored 266 (19 days); read at the site's own coordinates (Open-Meteo), cell not stored, so it takes the RRFS pair's co-location in the pairing.
  - Blend blend, no row (one per site, day and run label): 28 no hourly water for the site; 14 no Blend snapshot fetched by the cutoff.

NBM water at two points, a parallel check and not a test: the same snapshot read at the plume site (the read used above and in the pairing) and at the resort, on the same station days, each graded only at the site's gauges within 2.5 km of that point (none: no statistic). Two lines graded at different gauges don't compare the two points.

| Site, run | Read at | Distance to its gauge(s) | Rows (days) | Mean abs err | Bias |
|---|---|---|---|---|---|
| CABTP, night-before | plume site (Berthoud Pass) | Berthoud Summit 0.6 km | 10 (10 days; under 20: no statistic) | — | — |
| CABTP, night-before | resort (Winter Park) | Berthoud Summit 7.7 km | 10 (10 days; no gauge within 2.5 km: no statistic) | — | — |
| CABTP, morning-of | plume site (Berthoud Pass) | Berthoud Summit 0.6 km | 11 (11 days; under 20: no statistic) | — | — |
| CABTP, morning-of | resort (Winter Park) | Berthoud Summit 7.7 km | 11 (11 days; no gauge within 2.5 km: no statistic) | — | — |
| CO070, night-before | plume site (Vail Pass) | Copper Mountain 6.0 km | 10 (10 days; no gauge within 2.5 km: no statistic) | — | — |
| CO070, night-before | resort (Copper Mountain) | Copper Mountain 1.3 km | 10 (10 days; under 20: no statistic) | — | — |
| CO070, morning-of | plume site (Vail Pass) | Copper Mountain 6.0 km | 11 (11 days; no gauge within 2.5 km: no statistic) | — | — |
| CO070, morning-of | resort (Copper Mountain) | Copper Mountain 1.3 km | 11 (11 days; under 20: no statistic) | — | — |
| SCEC2, night-before | plume site (E Eisenhower Tunnel) | Grizzly Peak 5.1 km, Loveland Basin 0.9 km | 10 (10 days; under 20: no statistic) | — | — |
| SCEC2, night-before | resort (Arapahoe Basin) | Grizzly Peak 2.0 km, Loveland Basin 5.6 km | 10 (10 days; under 20: no statistic) | — | — |
| SCEC2, morning-of | plume site (E Eisenhower Tunnel) | Grizzly Peak 5.1 km, Loveland Basin 0.9 km | 11 (11 days; under 20: no statistic) | — | — |
| SCEC2, morning-of | resort (Arapahoe Basin) | Grizzly Peak 2.0 km, Loveland Basin 5.6 km | 11 (11 days; under 20: no statistic) | — | — |

| Newest, night-before run | Site | NBM at the plume site | NBM at the resort | SNOTEL, mean of the site's gauges |
|---|---|---|---|---|
| 2026-12-31 | CABTP | 0.00 | 0.00 | 0.00 |
| 2026-12-31 | CO070 | 0.00 | 0.00 | 0.00 |
| 2026-12-31 | SCEC2 | 0.00 | 0.00 | 0.00 |
| 2027-01-01 | CABTP | 0.00 | 0.00 | 0.00 |
| 2027-01-01 | CO070 | 0.00 | 0.00 | 0.10 |
| 2027-01-01 | SCEC2 | 0.00 | 0.00 | 0.00 |


| Same site-days (co-located RRFS pairs; one observation per site-day) | Member | Rows (days) | Mean abs err | Bias |
|---|---|---|---|---|
| water, night-before: rrfs + hrrr | RRFS water mean | 74 (37 days) | 0.14 | -0.01 |
| water, night-before: rrfs + hrrr | HRRR water | 74 (37 days) | 0.16 | +0.02 |
| water, night-before: rrfs + hrrr + blend | RRFS water mean | 38 (19 days) | 0.18 | +0.00 |
| water, night-before: rrfs + hrrr + blend | HRRR water | 38 (19 days) | 0.21 | +0.03 |
| water, night-before: rrfs + hrrr + blend | Blend water | 38 (19 days) | 0.18 | -0.02 |
| water, night-before: rrfs + hrrr + blend + system | RRFS water mean | 3 (3 days; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | HRRR water | 3 (3 days; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | Blend water | 3 (3 days; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | System call (water_ml) | 3 (3 days; under 20: no statistic) | — | — |
| water, morning-of: rrfs + hrrr | RRFS water mean | 74 (37 days) | 0.12 | -0.05 |
| water, morning-of: rrfs + hrrr | HRRR water | 74 (37 days) | 0.12 | -0.05 |
| water, morning-of: rrfs + hrrr + blend | RRFS water mean | 38 (19 days) | 0.14 | -0.04 |
| water, morning-of: rrfs + hrrr + blend | HRRR water | 38 (19 days) | 0.13 | -0.05 |
| water, morning-of: rrfs + hrrr + blend | Blend water | 38 (19 days) | 0.13 | -0.06 |
| snow, latest-covering: rrfs-model + hrrr-model | RRFS model snow mean | 18 (18 days; under 20: no statistic) | — | — |
| snow, latest-covering: rrfs-model + hrrr-model | HRRR model snow | 18 (18 days; under 20: no statistic) | — | — |

### RRFS and HRRR at two points
A parallel check and not a test: the same run read at the plume site (the read used in every table above) and at the resort, on the days both have a row. Water is graded only at the site's gauges within 2.5 km of that line's point (none: no statistic), so two lines graded at different gauges don't compare the two points; snow is graded against counted reports. Which point a later review leans on is settled by geography, not by these scores: snow at the resort, where the report is made; water in the pairing stays at the plume site. With snow or rain counts the days it fell (a reported 1" or more for snow, 0.1" of water or more at the line's gauges for water, or at the mean of the site's gauges where none is near); an average over mostly dry days says little about snow days. No snow rows at CABTP: no report time in `obs.json`.

| Model, site, run | Read at | Distance to its gauge(s) or stake | Rows (days) | With snow or rain | Mean abs err | Bias |
|---|---|---|---|---|---|---|
| RRFS water, CABTP, night-before | plume site (Berthoud Pass) | Berthoud Summit 0.9 km | 21 (21 days) | 13 | 0.11 | -0.04 |
| RRFS water, CABTP, night-before | resort (Winter Park) | Berthoud Summit 9.0 km | 21 (21 days; no gauge within 2.5 km: no statistic) | 13 | — | — |
| RRFS water, CABTP, morning-of | plume site (Berthoud Pass) | Berthoud Summit 0.9 km | 22 (22 days) | 14 | 0.10 | -0.06 |
| RRFS water, CABTP, morning-of | resort (Winter Park) | Berthoud Summit 9.0 km | 22 (22 days; no gauge within 2.5 km: no statistic) | 14 | — | — |
| RRFS water, CO070, night-before | plume site (Vail Pass) | Copper Mountain 6.4 km | 21 (21 days; no gauge within 2.5 km: no statistic) | 10 | — | — |
| RRFS water, CO070, night-before | resort (Copper Mountain) | Copper Mountain 2.1 km | 21 (21 days) | 10 | 0.08 | -0.00 |
| RRFS water, CO070, morning-of | plume site (Vail Pass) | Copper Mountain 6.4 km | 22 (22 days; no gauge within 2.5 km: no statistic) | 11 | — | — |
| RRFS water, CO070, morning-of | resort (Copper Mountain) | Copper Mountain 2.1 km | 22 (22 days) | 11 | 0.07 | -0.02 |
| RRFS water, SCEC2, night-before | plume site (E Eisenhower Tunnel) | Grizzly Peak 5.0 km, Loveland Basin 1.5 km | 21 (21 days) | 9 | 0.04 | +0.02 |
| RRFS water, SCEC2, night-before | resort (Arapahoe Basin) | Grizzly Peak 2.2 km, Loveland Basin 4.8 km | 21 (21 days) | 8 | 0.07 | -0.00 |
| RRFS water, SCEC2, morning-of | plume site (E Eisenhower Tunnel) | Grizzly Peak 5.0 km, Loveland Basin 1.5 km | 22 (22 days) | 10 | 0.03 | +0.01 |
| RRFS water, SCEC2, morning-of | resort (Arapahoe Basin) | Grizzly Peak 2.2 km, Loveland Basin 4.8 km | 22 (22 days) | 8 | 0.06 | -0.01 |
| RRFS snow, CO070, latest-covering | plume site (Vail Pass) | stake distance not measured | 18 (18 days; under 20: no statistic) | 6 | — | — |
| RRFS snow, CO070, latest-covering | resort (Copper Mountain) | stake distance not measured | 18 (18 days; under 20: no statistic) | 6 | — | — |
| RRFS snow, SCEC2, latest-covering | plume site (E Eisenhower Tunnel) | stake distance not measured | 18 (18 days; under 20: no statistic) | 7 | — | — |
| RRFS snow, SCEC2, latest-covering | resort (Arapahoe Basin) | stake distance not measured | 18 (18 days; under 20: no statistic) | 7 | — | — |
| HRRR water, CABTP, night-before | plume site (Berthoud Pass) | Berthoud Summit 0.9 km | 21 (21 days) | 13 | 0.11 | -0.02 |
| HRRR water, CABTP, night-before | resort (Winter Park) | Berthoud Summit 9.0 km | 21 (21 days; no gauge within 2.5 km: no statistic) | 13 | — | — |
| HRRR water, CABTP, morning-of | plume site (Berthoud Pass) | Berthoud Summit 0.9 km | 22 (22 days) | 14 | 0.10 | -0.05 |
| HRRR water, CABTP, morning-of | resort (Winter Park) | Berthoud Summit 9.0 km | 22 (22 days; no gauge within 2.5 km: no statistic) | 14 | — | — |
| HRRR water, CO070, night-before | plume site (Vail Pass) | Copper Mountain 6.4 km | 21 (21 days; no gauge within 2.5 km: no statistic) | 10 | — | — |
| HRRR water, CO070, night-before | resort (Copper Mountain) | Copper Mountain 2.1 km | 21 (21 days) | 10 | 0.08 | -0.00 |
| HRRR water, CO070, morning-of | plume site (Vail Pass) | Copper Mountain 6.4 km | 22 (22 days; no gauge within 2.5 km: no statistic) | 11 | — | — |
| HRRR water, CO070, morning-of | resort (Copper Mountain) | Copper Mountain 2.1 km | 22 (22 days) | 11 | 0.07 | -0.01 |
| HRRR water, SCEC2, night-before | plume site (E Eisenhower Tunnel) | Grizzly Peak 5.0 km, Loveland Basin 1.5 km | 21 (21 days) | 9 | 0.05 | +0.03 |
| HRRR water, SCEC2, night-before | resort (Arapahoe Basin) | Grizzly Peak 2.2 km, Loveland Basin 4.8 km | 21 (21 days) | 8 | 0.07 | +0.01 |
| HRRR water, SCEC2, morning-of | plume site (E Eisenhower Tunnel) | Grizzly Peak 5.0 km, Loveland Basin 1.5 km | 22 (22 days) | 10 | 0.04 | +0.02 |
| HRRR water, SCEC2, morning-of | resort (Arapahoe Basin) | Grizzly Peak 2.2 km, Loveland Basin 4.8 km | 22 (22 days) | 8 | 0.06 | -0.00 |
| HRRR snow, CO070, latest-covering | plume site (Vail Pass) | stake distance not measured | 18 (18 days; under 20: no statistic) | 6 | — | — |
| HRRR snow, CO070, latest-covering | resort (Copper Mountain) | stake distance not measured | 18 (18 days; under 20: no statistic) | 6 | — | — |
| HRRR snow, SCEC2, latest-covering | plume site (E Eisenhower Tunnel) | stake distance not measured | 18 (18 days; under 20: no statistic) | 7 | — | — |
| HRRR snow, SCEC2, latest-covering | resort (Arapahoe Basin) | stake distance not measured | 18 (18 days; under 20: no statistic) | 7 | — | — |

Winter Park's water against the observer in town, a description and not a test: does the model's water go up and down with what fell? The observer reads at 9,123 ft, about 1,200 ft below the resort's stake, where less falls, so this never says whether an amount is right, and no error is given. Forecast: the resort point, 6 am to 6 am MST; reading: about 8 am to 8 am. Both models on the same mornings. Weak on few storms: at 20 mornings a true correlation of 0.7 can come out anywhere from about 0.4 to 0.9. In no pooled number and no review's reading.

| Winter Park resort water | Observer from the model's point | Mornings | Town had 0.1"+ | Rank correlation | 0.1"+: both / forecast only / town only |
|---|---|---|---|---|---|
| RRFS | 1.4 km | 21 | 4 | 0.87 | 2 / 2 / 2 |
| HRRR | 1.4 km | 21 | 4 | 0.88 | 2 / 2 / 2 |

### Storms with no forecast logged (>= 0.5" water, last 30 days, since logging began)
- GTFM: 2026-12-24..2026-12-28, 1.0"

## Decision log (GO / WATCH / SKIP, what he did, worth it)
Definitions and the reading rule: `pipeline/score_forecasts.py` header, "Decision log". Rows issued from 2026-12-21. Counts are rows (units), a unit being consecutive ski days in one region. Under 20 rows a group prints counts only; every number is a description at any count, and no share is read before the first reading (the Slices' date). Grade = 6"+ at the resort's scored stake: the morning report first, beside it the same with the next morning's report added (an upper bound on the ski day's own snow). Headline (one per call and day) and all-resorts counts are never pooled; a region-wide SKIP names no resort, so it is in the headline count only.

| Group | Count | Morning report | With in-day snow (upper bound) |
|---|---|---|---|
| Tier 3 GO | headline | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) |
| Tier 3 GO | all resorts | 2 (1) [thin: counts only] right 2 (1), wrong 0 (0) | 2 (1) [thin: counts only] right 2 (1), wrong 0 (0) |
| Tier 3 SKIP | headline | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) |
| Tier 3 SKIP | all resorts | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) | 1 (1) [thin: counts only] right 1 (1), wrong 0 (0) |
| Final WATCH, tier 3 (unresolved) | headline | 0 | 0 |
| Final WATCH, tier 3 (unresolved) | all resorts | 0 | 0 |
| Skied, no call | resort skied | 2 (1) [thin: counts only] made 0 (0), not made 2 (1) | 2 (1) [thin: counts only] made 0 (0), not made 2 (1) |

- Missed days (a Colorado morning reported 6"+ with no Colorado GO or WATCH): 0.
- Worth, tier 3 GO: 1 (1) [thin: counts only] worth it 0 (0), even 1 (1), not worth it 0 (0).
- Worth, tier 3 WATCH: 0.
- Worth, tier 3 SKIP: 0.
- Worth, skied, no call: 2 (1) [thin: counts only] worth it 1 (1), even 1 (1), not worth it 0 (0).
- Tier 3 GO against worth, headline: morning report 1 (1) [thin: counts only] made and worth 4-5 0 (0), made and worth 1-3 1 (1), not made and worth 4-5 0 (0), not made and worth 1-3 0 (0). With in-day snow 1 (1) [thin: counts only] made and worth 4-5 0 (0), made and worth 1-3 1 (1), not made and worth 4-5 0 (0), not made and worth 1-3 0 (0).
- Tier 3 GO against worth, all resorts: morning report 2 (1) [thin: counts only] made and worth 4-5 0 (0), made and worth 1-3 2 (1), not made and worth 4-5 0 (0), not made and worth 1-3 0 (0). With in-day snow 2 (1) [thin: counts only] made and worth 4-5 0 (0), made and worth 1-3 2 (1), not made and worth 4-5 0 (0), not made and worth 1-3 0 (0).
- Asked-about days (GO and WATCH): 1 (1): answered 1 (1), waiting 0 (0), missing 0 (0) (missing = no answer after 7 days).

### Tiers 1-2, call by call (floor met or not, never right or wrong)
- 2026-12-25 Jackson SKIP, tier 2 (issued 2026-12-22 10:55): headline JHRV 2": 6" floor not met (with in-day snow: 14": 6" floor met).
- 2026-12-26 Jackson SKIP, tier 2 (issued 2026-12-22 10:55): headline JHRV 12": 6" floor met (with in-day snow: 16": 6" floor met).
- 2026-12-27 Jackson SKIP, tier 2 (issued 2026-12-22 10:55): headline JHRV 4": 6" floor not met (with in-day snow: 9": 6" floor met).
- 2026-12-31 Jackson SKIP, tier 2 (issued 2026-12-28 14:23): headline JHRV 12": 6" floor met (with in-day snow: 23": 6" floor met).
- 2026-12-31 Utah SKIP, tier 2 (issued 2026-12-28 14:23): headline CLN 0": 6" floor not met (with in-day snow: 16": 6" floor met).
- 2027-01-01 Jackson SKIP, tier 2 (issued 2026-12-28 14:23): headline JHRV 11": 6" floor met (with in-day snow: waiting).
- 2027-01-01 Utah SKIP, tier 2 (issued 2026-12-28 14:23): headline CLN 16": 6" floor met (with in-day snow: waiting).
- 2027-01-02 Jackson SKIP, tier 2 (issued 2026-12-31 04:34): headline JHRV waiting (with in-day snow: waiting).

### Tier 3, call by call
- 2026-12-22 Colorado GO, tier 3 (issued 2026-12-21 17:32): headline CABTP 6": right (with in-day snow: 9": right); SMASS 7": right (with in-day snow: 8": right). Skied CO070, worth 3 (even).
- 2026-12-26 Colorado SKIP, tier 3 (issued 2026-12-25 10:22): headline STORM 3" (3" since lifts closed): right (with in-day snow: 4": right).

### The morning pick against the pick that stood overnight
Did changing resort on the ski morning find more snow? Reported 24 h at each pick's scored stake; it includes snow from the day before's lift hours, so the snow since the lifts closed is beside it. A description that changes no grade above. The standing pick is from the last call before 3:00 am. The call graded above can be a later one, up to the region's cutoff (5:00 am in Colorado). Definitions: this script's header, "The morning pick".

| Day | Standing pick → morning pick | Reported 24 h | Of it, since the lifts closed | Difference | What he did |
|---|---|---|---|---|---|
| 2026-12-22 (known before the rule: in no count) | GO CABTP (Dec 21 17:32, afternoon) → GO CO070 (Dec 22 05:45, chat) | CABTP 6" → CO070 7" | not given → 5" | +1": neither | Skied CO070, worth 3 (even). |

- Switches from 2026-12-24 on, rows (units): 0. No share before 20 compared.
- Mornings the pick was kept: 0 (0). GO or WATCH turned SKIP, SKIP turned GO or WATCH, or put off to another day: 0 (0).

- skied, no call: 2026-12-25 Colorado. Morning report 0" not made, with in-day snow 2" not made. Skied CABTP, worth 4 (worth it).
- skied, no call: 2026-12-27 Colorado. Morning report 0" not made, with in-day snow 0" not made. Skied SCEC2, worth 3 (even).
- superseded GO, not graded (a newer row holds its day): Utah GO CLN, 2027-01-02..2027-01-04, best day 2027-01-03, tier 2, issued 2026-12-30 13:28.
- after the cutoff, not graded for 2026-12-22: Colorado GO CO070 CABTP, 2026-12-22..2026-12-22, best day 2026-12-22, tier 3, issued 2026-12-22 05:45.
- replaced by a later answer: 2026-12-22 Colorado. Skied CO070, worth 4 (worth it).
- replaced by a later answer: 2026-12-25 Colorado. Skied CABTP, worth — (no number).
- replaced by a later answer: 2026-12-27 Colorado. Skied SCEC2, worth — (no number).
- "Since lifts closed" is the resort's own number, part of the 24 h beside it (`live/reported.csv`, `snow_since_close`): a description, in no grade or count.

Spot-check of `live/reported.csv` (1 row in 10): drawn 20; checked 16, mismatches 2; unreadable 0; unavailable 3; no check logged 1: 2026-12-21 steamboat-summit.
