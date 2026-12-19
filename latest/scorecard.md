# Forecast scorecard (generated)

Updated 2026-12-19 01:12Z. Snow at the resort is the primary score; water at SNOTEL is kept beside it as a second measure.

## Snow at the resort (primary score)
Observed = the reported 24 h at the stake each site is scored on (`pipeline/obs.json` "reports"), summed over the report mornings each call named. Range = our low-high, ~P10-P90, so ~80% should hit. Error = forecast minus reported (positive = too much). A row counts only with its own snow range and mornings, and only when every morning was read as the resort's report that morning on the stake's own 24 h; history-panel fills, other accumulation windows and older rows are shown, not counted. NBM snow is an approximate comparison: the Blend's ski mornings (24 h to 6 am) at its own ratio and grid-cell height, from the snapshot the brief read. Stakes differ by resort, so compare a site with itself.

| Slice | N | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|---|
| Snow: storms (final call each) | 5 | 80% | 4.0 | 6.0 | 1.6 | +0.0 | 1.6 vs NBM 1.5 (n=5, we're closer in 3) |
| Snow: every row | 5 | 80% | 4.0 | 6.0 | 1.6 | +0.0 | 1.6 vs NBM 1.5 (n=5, we're closer in 3) |
| Snow: confidence medium | 5 | 80% | 4.0 | 6.0 | 1.6 | +0.0 | 1.6 vs NBM 1.5 (n=5, we're closer in 3) |
| Snow: CABTP (winterpark) | 1 | 100% | 4.0 | 4.0 | 1.0 | +1.0 | 1.0 vs NBM 0.6 (n=1, we're closer in 0) |
| Snow: CO070 (copper) | 1 | 100% | 4.0 | 4.0 | 2.0 | +2.0 | 2.0 vs NBM 0.3 (n=1, we're closer in 0) |
| Snow: SCEC2 (arapahoebasin) | 1 | 100% | 4.0 | 4.0 | 1.0 | +1.0 | 1.0 vs NBM 1.3 (n=1, we're closer in 1) |
| Snow: SMASS (snowmass) | 1 | 100% | 3.0 | 3.0 | 0.0 | +0.0 | 0.0 vs NBM 0.1 (n=1, we're closer in 1) |
| Snow: STORM (steamboat-summit) | 1 | 0% | 5.0 | 15.0 | 4.0 | -4.0 | 4.0 vs NBM 5.0 (n=1, we're closer in 1) |

Storms: 12 (every issued row for one site whose report mornings overlap or touch is one storm). 12 have a final call: the last row issued before the storm's first morning that covers all of it; 5 of those are scored and counted. A storm with only narrower or mid-storm updates, or whose final call has no verified report, is not in the final-call rate; its rows count under "every row" only.

Snow misses, with how the SNOTEL water call on the same row did: water also under-forecast 1. A pointer, not a cause: the station is off the hill at several sites and counts calendar days.

### Slices (rows issued from 2026-12-17; definitions and the reading rule: `pipeline/score_forecasts.py` header, "Slices")
Rows issued before 2026-12-17 were logged under the old rule (only most likely water 0.15"+ or WATCH; from Dec 16 the home mountains too) and are in no slice: 5 such rows, still in the tables above. A slice under 20 rows prints counts only. Every slice is a description until the first reading (`TODO.md`), and is read there only at 30+ rows and 30+ independent storms. A slice takes rows on forecast or reported, and that selection can change its range hit against the stated ~80%. The 12"+ slice is never graded: counts and membership only.

No counted rows issued from 2026-12-17 yet.

### Backtest beside the live card
The slices above are **live: our forecasts**. The same slices on six seasons of the backtest are in research-data [`blend/score/results/beside.md`](https://github.com/tefla1337/storm-chaser/blob/research-data/blend/score/results/beside.md), labelled **backtest: the Blend (model only, not our call)**: water at the Alta-Collins stake and the co-located gauges, and the 6"+ and 12"+ membership at the stakes. Not our briefs and not the Blend version the briefs read today; read the two side by side, never as one population. Definitions: `pipeline/score_forecasts.py` header, "Backtest beside the live card". If the link is missing, the backtest side has not been run yet.

### By method version and writer
Counted rows grouped by the labels they were logged with (`pipeline/SCAN.md` "Method version"). Blank labels: "before versioning" before 2026-12-17, "unlabelled" from it. Under 20 rows a group shows its count only. A description, not a finding: versions also differ in season stage and storms.
- By method version (system rows): before versioning 5.
- By writer (system and blind rows): before versioning 5.

### Latest snow scores (newest 10)
| Issued | Site (stake scored) | Report mornings | Ours (lo-hi) | Reported | Other stake | NBM (approx.) | In range | Plot water: ours → fell | SNOTEL water, same row |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-15 | STORM (steamboat-summit) | 2026-12-16..2026-12-16 | 5 (3-8) | 9 | steamboat-mid 5 (far apart) | 4.0 | no | — | water also under-forecast |
| 2026-12-15 | SMASS (snowmass) | 2026-12-16..2026-12-16 | 2 (1-4) | 2 | — | 2.1 | yes | — | — |
| 2026-12-15 | SCEC2 (arapahoebasin) | 2026-12-16..2026-12-16 | 5 (3-7) | 4 | — | 2.7 | yes | — | — |
| 2026-12-15 | CO070 (copper) | 2026-12-16..2026-12-16 | 5 (3-7) | 3 | — | 3.3 | yes | — | — |
| 2026-12-15 | CABTP (winterpark) | 2026-12-16..2026-12-16 | 4 (2-6) | 3 | — | 2.4 | yes | — | — |
| 2026-12-13 | CLN (alta) | 2026-12-15..2026-12-17 | 4 (no range) | 8 | — | 3.0 | legacy | — | — |
| 2026-12-13 | STORM (steamboat-summit) | 2026-12-15..2026-12-17 | 8 (no range) | 19 | steamboat-mid 13.5 | 5.2 | legacy | — | — |
| 2026-12-14 | CLN (alta) | 2026-12-16..2026-12-17 | 2 (no range) | 7 | — | 1.7 | legacy | — | — |
| 2026-12-14 | JHRV (jacksonhole-rendezvous-bowl) | 2026-12-16..2026-12-17 | 5 (no range) | 4 | jacksonhole-raymer 7 | 5.5 | legacy | no call → 0.35" (11.4:1) | — |
| 2026-12-14 | STORM (steamboat-summit) | 2026-12-16..2026-12-17 | 5 (no range) | 11 | steamboat-mid 8 | 5.1 | legacy | — | — |

## Experts and outside models against the same reports
Rows logged from the experts' and OpenSnow's own numbers (`pipeline/SCAN.md` Write step 4, "Expert rows"), issued from 2026-12-18 for report mornings after the issue day, scored like our snow rows: same stake, report mornings, error, range hit, width and interval score. Snow only; never in our tallies, slices, storms, version lines or the "no forecast logged" list. Range hit, width and interval score use rows with both ends given; "One end held" counts rows with one end only ("6+": reported >= 6; "up to 6": reported <= 6); error, bias and the pairs use rows with a most likely. "Ours" = our system row for the same issue day, site and mornings (several: the last logged), when it counts. Not an independent comparison: our same-day brief has usually read the expert's post before it issues, so "we're closer" compares a call made after seeing theirs. NBM = the NBM snow from the snapshot that day's brief read, same mornings (approx.). Each source's slices are ours (`pipeline/score_forecasts.py` header, "Slices"), taken on that source's own rows and storms, with our status rule: under 20 rows counts only, "reading size" at 30+ rows and 30+ independent storms, the 12"+ slice never graded. Our first-reading rule applies unchanged (header, "First reading"): a source's slice is read only at our first reading, which our 6"+ slice sets (a source at reading size doesn't bring it forward), only as a description, and only where the rows behind that statistic (its n) meet the same minimum. Few rows describe, they don't rank.

### Experts

**OpenSnow Daily Snow author (`opensnow`)**: 0 counted, 0 shown not counted, 0 waiting, 0 unscorable.

**NWS point forecast (`nws`)**: 0 counted, 0 shown not counted, 7 waiting, 0 unscorable.

**Jim Steenburgh (Alta-Collins) (`steenburgh`)**: 0 counted, 0 shown not counted, 0 waiting, 0 unscorable.

**Seth Linden (`linden`)**: 0 counted, 0 shown not counted, 0 waiting, 0 unscorable.

### Outside models beside NBM

**OpenSnow per-resort model (snow-summary) (`opensnow-model`)**: 0 counted, 0 shown not counted, 5 waiting, 0 unscorable.

### model: Utah Snow Ensemble at Alta, beside the NBM (definitions: `pipeline/score_forecasts.py` header, "Utah Snow Ensemble rows")
The University of Utah's 82-member ensemble, its own numbers for its grid point nearest Alta-Collins: most likely = the change in the cumulative median over the window, a proxy for the median 24 h amount, not that median. No range is graded: P10-P90 changes are not an 80% interval (they can cross), so range hit, width and interval score are withheld. Scored against Alta's report (the Collins plot) for one morning, at each lead 1-7 from the 00z run of the issue date (issue 10:00 MT; that the run is on screen by then is assumed, its text page's posting time is not logged). The ensemble's 24 h is 12Z to 12Z: +1 h from the stake's 04:00 MST window, uncorrected. NBM: the Blend snapshot fetched by 10:00 MT that day, its 24 h to 06:00 MT (approx.). Model rows, not our forecasts: a description, never a finding. A slice under 20 rows prints counts only; the 12"+ slice is never graded.
Rows counted: 11 (by lead 1-7: 2, 2, 2, 2, 2, 1, 0); scored but not counted (not a verified report): 3; built, no report on file: 0; runs kept: CLN 11.
No row (one per morning and lead): 28 before the archive's first run; 7 not archived.

| Slice | Rows | Independent storms | Status | Mean abs err (proxy median) | Bias | Ensemble vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|
| model: Utah Snow Ensemble: median or reported 6"+ | 2 | 1 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble: median or reported 12"+ | 0 | 0 | description only (never graded) | — | — | — |
| model: Utah Snow Ensemble: median or reported 3"+ | 2 | 1 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble 3"+: lead 1 | 0 | 0 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble 3"+: lead 2-3 | 1 | 1 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble 3"+: lead 4-7 | 1 | 1 | thin: counts only | — | — | — |
- 6"+ slice membership: both 0, median only 0, reported only 2.
- 12"+ slice membership: both 0, median only 0, reported only 0.
- 3"+ slice membership: both 1, median only 0, reported only 1.

### model: Utah Snow Ensemble, GEFS mean (read from image) at seven plume sites, beside the NBM (pixel reading, unverified; definitions: `pipeline/score_forecasts.py` header, "Utah Snow Ensemble family means")
This family's mean line read by pixel from the ensemble's plume for each site (Accumulated Snow panel; `pipeline/utah_fam_read.py`). Nothing verifies the reading itself; each step is only checked for plausibility: at CLN against the same run's pooled Min-Max; at JHRV, STORM, CABTP, SCEC2, CO070, SMASS (no pooled text page) only the WEAKER check, inside the chart's own axis range; everywhere for not falling. Most likely = the change in the family mean over the window, which is exactly that family's mean 24 h amount. No range. Rows where the two thick lines overlapped carry both families the visible line's value (flag "overlap"). Each site against its own stake and report morning; runs and window as the pooled rows (+0 h, +1 h from each stake's report-time window, uncorrected; a stake with no stated report time has no rows); NBM and slices as the pooled rows, all sites pooled in each slice. Model rows, not our forecasts: a description, never a finding. A slice under 20 rows prints counts only; the 12"+ slice is never graded.
Rows with an overlap step: 27 of 69 scored (21 of 59 counted). Counted by site: CLN 11, JHRV 13, STORM 13, CABTP 0, SCEC2 11, CO070 11, SMASS 0.
Rows counted: 59 (by lead 1-7: 12, 12, 10, 10, 10, 5, 0); scored but not counted (not a verified report): 10; built, no report on file: 1; runs kept: CABTP 11, CLN 11, CO070 11, JHRV 11, SCEC2 11, SMASS 11, STORM 11.
No row (one per morning and lead): 140 before the archive's first run; 98 no report time for this stake in obs.json (report_mt); 35 not archived.

| Slice | Rows | Independent storms | Status | Mean abs err (family mean) | Bias | Ensemble vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified]: mean or reported 6"+ | 7 | 3 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified]: mean or reported 12"+ | 0 | 0 | description only (never graded) | — | — | — |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified]: mean or reported 3"+ | 21 | 4 | description | 3.4 | -2.1 | 3.4 vs NBM 2.9 (n=21, the family mean is closer in 3, tied 1) |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified] 3"+: lead 1 | 2 | 2 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified] 3"+: lead 2-3 | 13 | 3 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, GEFS mean (read from image) [pixel reading, unverified] 3"+: lead 4-7 | 6 | 4 | thin: counts only | — | — | — |
- 6"+ slice membership: both 0, mean only 1, reported only 6.
- 12"+ slice membership: both 0, mean only 0, reported only 0.
- 3"+ slice membership: both 6, mean only 3, reported only 12.

### model: Utah Snow Ensemble, ECMWF mean (read from image) at seven plume sites, beside the NBM (pixel reading, unverified; definitions: `pipeline/score_forecasts.py` header, "Utah Snow Ensemble family means")
This family's mean line read by pixel from the ensemble's plume for each site (Accumulated Snow panel; `pipeline/utah_fam_read.py`). Nothing verifies the reading itself; each step is only checked for plausibility: at CLN against the same run's pooled Min-Max; at JHRV, STORM, CABTP, SCEC2, CO070, SMASS (no pooled text page) only the WEAKER check, inside the chart's own axis range; everywhere for not falling. Most likely = the change in the family mean over the window, which is exactly that family's mean 24 h amount. No range. Rows where the two thick lines overlapped carry both families the visible line's value (flag "overlap"). Each site against its own stake and report morning; runs and window as the pooled rows (+0 h, +1 h from each stake's report-time window, uncorrected; a stake with no stated report time has no rows); NBM and slices as the pooled rows, all sites pooled in each slice. Model rows, not our forecasts: a description, never a finding. A slice under 20 rows prints counts only; the 12"+ slice is never graded.
Rows with an overlap step: 21 of 60 scored (16 of 51 counted). Counted by site: CLN 11, JHRV 8, STORM 13, CABTP 0, SCEC2 10, CO070 9, SMASS 0.
Rows counted: 51 (by lead 1-7: 9, 10, 9, 9, 9, 5, 0); scored but not counted (not a verified report): 9; built, no report on file: 1; runs kept: CABTP 11, CLN 11, CO070 11, JHRV 11, SCEC2 11, SMASS 11, STORM 11.
No row (one per morning and lead): 140 before the archive's first run; 98 no report time for this stake in obs.json (report_mt); 35 not archived; 2 no mean at 2026-12-18T12Z: missing: line not found; 2 no mean at 2026-12-17T12Z: overlap value above a later own reading (1.1); 2 no mean at 2026-12-17T12Z: overlap value above a later own reading (12.3); 1 no mean at 2026-12-13T12Z: overlap value above a later own reading (1.91); 1 no mean at 2026-12-17T12Z: missing: line not found; 1 no mean at 2026-12-16T12Z: overlap value above a later own reading (12.3).

| Slice | Rows | Independent storms | Status | Mean abs err (family mean) | Bias | Ensemble vs NBM snow (approx.), mean abs err |
|---|---|---|---|---|---|---|
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified]: mean or reported 6"+ | 6 | 2 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified]: mean or reported 12"+ | 0 | 0 | description only (never graded) | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified]: mean or reported 3"+ | 17 | 4 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified] 3"+: lead 1 | 2 | 2 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified] 3"+: lead 2-3 | 10 | 3 | thin: counts only | — | — | — |
| model: Utah Snow Ensemble, ECMWF mean (read from image) [pixel reading, unverified] 3"+: lead 4-7 | 5 | 3 | thin: counts only | — | — | — |
- 6"+ slice membership: both 0, mean only 0, reported only 6.
- 12"+ slice membership: both 0, mean only 0, reported only 0.
- 3"+ slice membership: both 8, mean only 0, reported only 9.

## Water at SNOTEL (diagnostic)
Water at SNOTEL (site mean over the stations fixed at issue), calendar days MT. Last full obs day: 2026-12-17. Rows logged: 41; scored: 11; pending: 30; unscorable: 0.
Scored population: only the rows the brief logs (from Dec 17 2026 every site amount the brief gives; before that, most likely water ≥ 0.15" or the site at WATCH, plus Winter Park, A-Basin and Copper from Dec 16), so every number here is conditional on that rule; storms outside it show only in the last list.
Range = our low-high, logged as ~P10-P90, so ~80% should hit. Width = hi - lo. Interval score = width plus 10× the distance outside the range (lower is better). Error = forecast minus observed (positive = too wet). NBM comparisons require the recorded issue snapshot and complete hourly water over the same days. Shifted, legacy and unverified values are excluded.

| Slice | Rows | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM, mean abs err |
|---|---|---|---|---|---|---|---|
| All | 11 (7 storms) | 27% | 0.35 | 1.73 | 0.30 | -0.20 | 0.24 vs NBM 0.25 (n=8, we're closer in 4) |
| Confidence medium | 11 (7 storms) | 27% | 0.35 | 1.73 | 0.30 | -0.20 | 0.24 vs NBM 0.25 (n=8, we're closer in 4) |
| Lead 1 day | 11 (7 storms) | 27% | 0.35 | 1.73 | 0.30 | -0.20 | 0.24 vs NBM 0.25 (n=8, we're closer in 4) |
| Site CABTP | 1 (1 storms) | 0% | 0.18 | 0.78 | 0.13 | +0.13 | 0.13 vs NBM 0.12 (n=1, we're closer in 0) |
| Site CLN | 2 (1 storms) | 0% | 0.36 | 2.12 | 0.40 | -0.40 | 0.25 vs NBM 0.32 (n=1, we're closer in 1) |
| Site CO070 | 1 (1 storms) | 0% | 0.19 | 0.89 | 0.14 | +0.14 | 0.14 vs NBM 0.12 (n=1, we're closer in 0) |
| Site JHRV | 2 (1 storms) | 100% | 0.55 | 0.55 | 0.12 | +0.08 | 0.20 vs NBM 0.24 (n=1, we're closer in 1) |
| Site SCEC2 | 1 (1 storms) | 0% | 0.20 | 0.50 | 0.11 | +0.11 | 0.11 vs NBM 0.11 (n=1, we're closer in 0) |
| Site SMASS | 1 (1 storms) | 100% | 0.20 | 0.20 | 0.08 | -0.08 | 0.08 vs NBM 0.09 (n=1, we're closer in 1) |
| Site STORM | 3 (1 storms) | 0% | 0.43 | 3.77 | 0.60 | -0.60 | 0.53 vs NBM 0.49 (n=2, we're closer in 1) |

Storms: 14 (every logged row for one site whose days overlap or touch is one storm). 12 have a final call (the last row issued before the storm's first day that covers all of it); 5 of those are scored: 0 of 5 in range.

### Latest scored (newest 10)
| Issued | Site | Window | Ours (lo-hi) | Obs | NBM | Hit |
|---|---|---|---|---|---|---|
| 2026-12-13 | CLN | 2026-12-14..2026-12-16 | 0.30 (0.12-0.55) | 0.85 | 0.22 (shifted) | no |
| 2026-12-13 | STORM | 2026-12-14..2026-12-16 | 0.45 (0.20-0.80) | 1.2 | 0.29 (shifted) | no |
| 2026-12-14 | CLN | 2026-12-15..2026-12-16 | 0.15 (0.05-0.35) | 0.4 | 0.08 | no |
| 2026-12-14 | JHRV | 2026-12-15..2026-12-16 | 0.40 (0.20-0.70) | 0.2 | 0.44 | yes |
| 2026-12-14 | STORM | 2026-12-15..2026-12-16 | 0.30 (0.15-0.55) | 0.8 | 0.28 | no |
| 2026-12-15 | STORM | 2026-12-15..2026-12-16 | 0.25 (0.15-0.45) | 0.8 | 0.33 | no |
| 2026-12-15 | SMASS | 2026-12-15..2026-12-16 | 0.12 (0.05-0.25) | 0.2 | 0.11 | yes |
| 2026-12-15 | SCEC2 | 2026-12-16..2026-12-16 | 0.16 (0.08-0.28) | 0.05 | 0.16 | no |
| 2026-12-15 | CO070 | 2026-12-16..2026-12-16 | 0.14 (0.07-0.26) | 0.0 | 0.12 | no |
| 2026-12-15 | CABTP | 2026-12-16..2026-12-16 | 0.13 (0.06-0.24) | 0.0 | 0.12 | no |

### RRFS rows (built by the scorer from the RRFS save; rule in score_forecasts.py's header)
RRFS rows: the ensemble mean only, so no range. The water rows are SNOTEL gauges, not the resort: the resort's reported snow is what a chase is judged on (DECISIONS.md Dec 16). Water against SNOTEL's own day (midnight to midnight PST, 08Z, an exact stored hour; the system's water rows are calendar days MT, 1 h earlier, uncorrected). Water runs: night-before = latest run covering the whole day and posted (start + 5 h) by 20:00 MT the day before; morning-of = by 06:00 MT that day. Snow against the stake's report clock (obs.json report_mt), one run per morning (latest-covering): the latest run that starts at or before the report time the morning before. For a 05:00 stake that is 12z the day before, on screen from about 10:00 MST that day (in daylight time 06z, from about 05:00 MDT); for Alta (04:00 MST all year) 06z, from about 04:00 MST. It is not the run on screen at 20:00 the night before. Pairing: each site line gives the distance from the saved model point to its gauge(s) or stake; co-located = within 2.5 km (blend_score.py's cuts; 5 km the wider one). Only co-located pairs enter the table; a far pair is not a test of RRFS. RRFS rows never count as a forecast logged in the list below. Cells under 20 rows print n only (ROADMAP §3).

| RRFS, single days, co-located pairs only (not storm windows: not comparable with the System tables) | Rows (days) | Mean abs err | Bias |
|---|---|---|---|
| RRFS NOAA water mean (rrfs), night-before run, every station day | 44 (22 days) | 0.10 | -0.04 |
| RRFS NOAA water mean (rrfs), night-before run, wet days | 32 (20 days) | 0.13 | -0.05 |
| RRFS NOAA water mean (rrfs), morning-of run, every station day | 44 (22 days) | 0.10 | -0.07 |
| RRFS NOAA water mean (rrfs), morning-of run, wet days | 31 (20 days) | 0.14 | -0.10 |
| RRFS model snow mean (rrfs-model), latest-covering run | 4 (4 days; under 20: no statistic) | — | — |
| RRFS Utah plume snow mean (rrfs-utah), latest-covering run | 4 (4 days; under 20: no statistic) | — | — |
- RRFS rrfs: rows built 1085, scored 308 (22 days).
  - RRFS rrfs CABTP: night-before n=22 (22 days) abs err 0.10 bias -0.04, morning-of n=22 (22 days) abs err 0.09 bias -0.06; model point to Berthoud Summit 0.9 km: co-located.
  - RRFS rrfs CLN: night-before n=22 (22 days) abs err 0.10 bias -0.04, morning-of n=22 (22 days) abs err 0.11 bias -0.07; model point to Atwater (Alta) 1.7 km, Snowbird 1.8 km: co-located.
  - RRFS rrfs CO070: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Copper Mountain 6.4 km: mismatched.
  - RRFS rrfs JHRV: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Phillips Bench (Teton Pass) 8.4 km: mismatched.
  - RRFS rrfs SCEC2: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Grizzly Peak 5.0 km, Loveland Basin 1.5 km: mismatched; within 5 km.
  - RRFS rrfs SMASS: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Castle Peak 24.4 km, Independence Pass 32.8 km: mismatched.
  - RRFS rrfs STORM: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Tower (Buffalo Pass) 9.5 km: mismatched.
  - RRFS rrfs, no row (one per site, day and run label): 21 not in the save.
- RRFS rrfs-model: rows built 390, scored 34 (7 days) (22 on a counted report).
  - RRFS rrfs-model CLN: latest-covering n=4 (4 days); model point to Alta-Collins plot (flow.json) 1.7 km: co-located.
  - RRFS rrfs-model CO070: latest-covering n=4 (4 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model JHRV: latest-covering n=5 (5 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model SCEC2: latest-covering n=4 (4 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model STORM: latest-covering n=5 (5 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-model, no row (one per site, day and run label): 160 no report time for this stake in obs.json (report_mt); 10 not in the save.
- RRFS rrfs-utah: rows built 16, scored 16 (4 days) (16 on a counted report).
  - RRFS rrfs-utah CLN: latest-covering n=4 (4 days); model point to Alta-Collins plot (flow.json) 1.8 km: co-located.
  - RRFS rrfs-utah CO070: latest-covering n=3 (3 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah JHRV: latest-covering n=3 (3 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah SCEC2: latest-covering n=3 (3 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah STORM: latest-covering n=3 (3 days); model point to stake: distance not measured: not co-located.
  - RRFS rrfs-utah, no row (one per site, day and run label): 370 chart absent; 160 no report time for this stake in obs.json (report_mt); 10 chart not read; 4 chart unverified.
- RRFS rrfs-utah chart-days (one per run, site and window): kept 16 (verified 16; NOAA water mean 0.11" (n=16)); left out 4 (unverified 4; NOAA water mean 0.00" (n=4)); no picture or not read 380 (absent 370, not read 10; NOAA water mean 0.13" (n=370)). A wetter mean on the left-out days would mean the verified-only score leans dry.
- RRFS points at SMASS: rrfs and rrfs-model read the site's grid point 39.2002, -106.9565; rrfs-utah the picture's, whose NOAA grid point is 39.1734, -106.9529 (3.0 km apart). Which one is scored is Aybars's call (DECISIONS.md Dec 16).

| RRFS row (newest 12) | Day | Run | Window (UTC) | RRFS | Observed | Error | Counted | Pairing |
|---|---|---|---|---|---|---|---|---|
| RRFS rrfs-model STORM latest-covering | 2026-12-17 | 2026121612 | 2026-12-16T12Z..2026-12-17T12Z | 1.2866 | 2 | -0.7134 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah CLN latest-covering | 2026-12-17 | 2026121606 | 2026-12-16T11Z..2026-12-17T11Z | 0 | 0 | +0 | yes | Alta-Collins plot (flow.json) 1.8 km: co-located |
| RRFS rrfs-utah CO070 latest-covering | 2026-12-17 | 2026121612 | 2026-12-16T12Z..2026-12-17T12Z | 0.0403 | 0 | +0.0403 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah JHRV latest-covering | 2026-12-17 | 2026121612 | 2026-12-16T12Z..2026-12-17T12Z | 0.0201 | 0 | +0.0201 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah SCEC2 latest-covering | 2026-12-17 | 2026121612 | 2026-12-16T12Z..2026-12-17T12Z | 0.171 | 0 | +0.171 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah STORM latest-covering | 2026-12-17 | 2026121612 | 2026-12-16T12Z..2026-12-17T12Z | 0.8144 | 2 | -1.1856 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model CLN latest-covering | 2026-12-18 | 2026121706 | 2026-12-17T11Z..2026-12-18T11Z | 0 | 0 | +0 | yes | Alta-Collins plot (flow.json) 1.7 km: co-located |
| RRFS rrfs-model CO070 latest-covering | 2026-12-18 | 2026121712 | 2026-12-17T12Z..2026-12-18T12Z | 0.0091 | 0 | +0.0091 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model JHRV latest-covering | 2026-12-18 | 2026121712 | 2026-12-17T12Z..2026-12-18T12Z | 0.0626 | 0.1 | -0.0374 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model SCEC2 latest-covering | 2026-12-18 | 2026121712 | 2026-12-17T12Z..2026-12-18T12Z | 0.1871 | 0 | +0.1871 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-model STORM latest-covering | 2026-12-18 | 2026121712 | 2026-12-17T12Z..2026-12-18T12Z | 0.0322 | 0 | +0.0322 | yes | stake: distance not measured: not co-located |
| RRFS rrfs-utah CLN latest-covering | 2026-12-18 | 2026121706 | 2026-12-17T11Z..2026-12-18T11Z | 0 | 0 | +0 | yes | Alta-Collins plot (flow.json) 1.8 km: co-located |

### HRRR rows and the same-day baseline (built by the scorer; rule in score_forecasts.py's header)
HRRR rows are built exactly as the RRFS rows above (same windows, same run for each label, same points), from HRRR's own numbers saved beside RRFS. One deterministic run, so no range; error = HRRR minus observed. Blend water (the NBM lane's snapshot newest by the same cutoffs) is scored on the same station days. None of these rows counts as a forecast logged. The pairing table puts the members on the same site-days only: a day missing any member is dropped from that set; one observation per site-day; co-located RRFS pairs only; cells under 20 rows print n only.

| HRRR, single days, co-located pairs only (not storm windows) | Rows (days) | Mean abs err | Bias |
|---|---|---|---|
| HRRR water (hrrr), night-before run, every station day | 44 (22 days) | 0.11 | -0.01 |
| HRRR water (hrrr), night-before run, wet days | 33 (20 days) | 0.14 | -0.02 |
| HRRR water (hrrr), morning-of run, every station day | 44 (22 days) | 0.11 | -0.06 |
| HRRR water (hrrr), morning-of run, wet days | 31 (20 days) | 0.15 | -0.09 |
| HRRR model snow (hrrr-model), latest-covering run | 4 (4 days; under 20: no statistic) | — | — |
- HRRR hrrr: rows built 315, scored 308 (22 days).
  - HRRR hrrr CABTP: night-before n=22 (22 days) abs err 0.10 bias +0.00, morning-of n=22 (22 days) abs err 0.08 bias -0.02; model point to Berthoud Summit 0.9 km: co-located.
  - HRRR hrrr CLN: night-before n=22 (22 days) abs err 0.11 bias -0.03, morning-of n=22 (22 days) abs err 0.13 bias -0.10; model point to Atwater (Alta) 1.7 km, Snowbird 1.8 km: co-located.
  - HRRR hrrr CO070: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Copper Mountain 6.4 km: mismatched.
  - HRRR hrrr JHRV: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Phillips Bench (Teton Pass) 8.4 km: mismatched.
  - HRRR hrrr SCEC2: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Grizzly Peak 5.0 km, Loveland Basin 1.5 km: mismatched; within 5 km.
  - HRRR hrrr SMASS: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Castle Peak 24.4 km, Independence Pass 32.8 km: mismatched.
  - HRRR hrrr STORM: night-before n=22 (22 days), morning-of n=22 (22 days); model point to Tower (Buffalo Pass) 9.5 km: mismatched.
  - HRRR hrrr, no row (one per site, day and run label): 21 not in the save.
- HRRR hrrr-model: rows built 115, scored 34 (7 days) (22 on a counted report).
  - HRRR hrrr-model CLN: latest-covering n=4 (4 days); model point to Alta-Collins plot (flow.json) 1.7 km: co-located.
  - HRRR hrrr-model CO070: latest-covering n=4 (4 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model JHRV: latest-covering n=5 (5 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model SCEC2: latest-covering n=4 (4 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model STORM: latest-covering n=5 (5 days); model point to stake: distance not measured: not co-located.
  - HRRR hrrr-model, no row (one per site, day and run label): 50 no report time for this stake in obs.json (report_mt); 10 not in the save.
- Blend (blend): rows built 56, scored 56 (4 days); read at the site's own coordinates (Open-Meteo), cell not stored, so it takes the RRFS pair's co-location in the pairing.
  - Blend blend, no row (one per site, day and run label): 28 no hourly water for the site; 14 no Blend snapshot fetched by the cutoff.

| Same site-days (co-located RRFS pairs; one observation per site-day) | Member | Rows (days) | Mean abs err | Bias |
|---|---|---|---|---|
| water, night-before: rrfs + hrrr | RRFS water mean | 44 (22 days) | 0.10 | -0.04 |
| water, night-before: rrfs + hrrr | HRRR water | 44 (22 days) | 0.11 | -0.01 |
| water, night-before: rrfs + hrrr + blend | RRFS water mean | 8 (4 days; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend | HRRR water | 8 (4 days; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend | Blend water | 8 (4 days; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | RRFS water mean | 1 (1 day; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | HRRR water | 1 (1 day; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | Blend water | 1 (1 day; under 20: no statistic) | — | — |
| water, night-before: rrfs + hrrr + blend + system | System call (water_ml) | 1 (1 day; under 20: no statistic) | — | — |
| water, morning-of: rrfs + hrrr | RRFS water mean | 44 (22 days) | 0.10 | -0.07 |
| water, morning-of: rrfs + hrrr | HRRR water | 44 (22 days) | 0.11 | -0.06 |
| water, morning-of: rrfs + hrrr + blend | RRFS water mean | 8 (4 days; under 20: no statistic) | — | — |
| water, morning-of: rrfs + hrrr + blend | HRRR water | 8 (4 days; under 20: no statistic) | — | — |
| water, morning-of: rrfs + hrrr + blend | Blend water | 8 (4 days; under 20: no statistic) | — | — |
| snow, latest-covering: rrfs-model + hrrr-model | RRFS model snow mean | 4 (4 days; under 20: no statistic) | — | — |
| snow, latest-covering: rrfs-model + hrrr-model | HRRR model snow | 4 (4 days; under 20: no statistic) | — | — |

### Storms with no forecast logged (>= 0.5" water, last 30 days, since logging began)
- none
