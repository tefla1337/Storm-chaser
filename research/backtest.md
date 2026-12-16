# Backtest findings: bias (question 1) and snow-to-water ratio (question 3)

Second draft, Dec 15 2026, for review: `pipeline/backtest_score.py score … --reviewed` rerun at main 9ab6d0a (PRs 14,
15). Tables: `research-data`, `backtest/results/` (42d7136). Questions 2 and 4 are not here. **The last section adds six
seasons of the Blend from NOAA's archive; a statement here that it changes says so.**
**Reading it.** Water in inches; a cell is "median [25th, 75th percentile] n"; under 20 site-days is "thin", not a
finding. **[F]** observed water given the forecast: days picked by what the model said, pooled by region (what a brief
needs). **[S]** by site, all days. **[W]** by site, days picked by what fell (any forecast reads low there: secondary).
**[D]**, **[T]** by 700 hPa flow direction and temperature (seasons pooled, descriptive). **[R]** the ratio. **Lead:**
L1 is the number about two days before each hour of the day (a 6 am scan the day before, from runs up to a day staler
than live), L2 three days, to L6 at a week; "1 to 2 days" is L1–L2, "3 to 6 days" L3–L6. "Before 2025–26" is 2024–25 for
the Blend, late January 2024 to April 2025 for the others.

## What this means for Aybars (two seasons, the provider's archive)
- **Alta/Snowbird, the Blend [F].** *1 to 2 days:* said under 0.10", nothing or a trace fell three days in four (75th
  percentile 0.00–0.05", n=87–107); said 0.25–0.50", the median day gave 0.20–0.29" at the gauges and the Collins stake
  (quartiles 0.10–0.61", n=20–25, 2024–25 only; six seasons disagree: last section); **said 0.50" or more: 6–19 days
  a cell, see Table 3.** *3 to 6 days:* the six 0.50–1.00" cells with 20 days have medians 0.45–0.78" and 25th
  percentiles 0.08–0.41" (n=20–22): "a storm is likely", not an amount.
- **Alta/Snowbird, raw global models, 1 to 2 days [F]** (Table 2; GFS is refused past that). IFS 0.25 is too dry to
  quote: said 0.25–0.50", got a median 0.85" at the gauges and 0.90" at Collins (n=24, L1). GFS or GEM said 0.50–1.00":
  Collins got 0.96–1.18" (n=21–27), the gauges 0.70–0.80" at L1 and 0.40–0.50" at L2 (n=22–26), a swing smaller than the
  spread inside each cell. The two cannot be ranked. 2025–26: all thin.
- **Jackson: nothing here measures the resort.** The gauges are Phillips Bench on Teton Pass (8,170 ft) and the Grand
  Targhee SNOTEL, pooled. Blend said 0.50–1.00": a median 0.40" at L1 in both seasons (n=40, 31), 0.20–0.50" at L3–L6
  (n=24–36) [F]. Not evidence that the Blend runs high at Rendezvous Bowl, nor low.
- **Colorado, five sites [F].** *1 to 2 days:* a Blend 0.50–1.00" gave 0.60" and 0.70" at L1 (n=33, 28), 0.50" and 0.55"
  at L2 (n=31, 22): inside what it said, low end by L2. *3 to 6 days:* 0.28–0.40", 75th percentile 0.47–0.60" (2024–25,
  n=22–31; 2025–26 thin): 65–77% of days at or under the bottom of the forecast (my count). Pooling hides Tower, where
  the Blend holds far less than fell: 0.19" a day against 0.25", then 0.14" against 0.20" (n=152, L1, [S]).
- **Cannot say from these two seasons:** a Blend 0.50"+ day at Alta at 1 to 2 days, or any forecast of 1.00"+ (Table 3
  has both for Alta); snow amounts, any ensemble, a brief's ranges, RRFS, HRRR; any resort stake but Alta's.

## Table 1: the Blend, observed water given the forecast [F]. Each cell: 2024–25 · 2025–26
| Observed at | Blend said | L1 | L2 | L3 | L4 | L5 | L6 |
|---|---|---|---|---|---|---|---|
| Utah, 2 gauges | 0.25–0.50 | 0.23 [0.15, 0.61] n=20 · thin (n=9) | 0.20 [0.10, 0.45] n=21 · thin (n=18) | 0.15 [0.10, 0.45] n=21 · 0.23 [0.05, 0.90] n=22 | 0.15 [0.05, 0.45] n=21 · thin (n=18) | thin (n=19) · 0.05 [0.00, 0.60] n=23 | 0.40 [0.15, 0.49] n=20 · thin (n=15) |
| Utah, 2 gauges | 0.50–1.00 | thin (n=14) · thin (n=19) | thin (n=16) · thin (n=18) | thin (n=14) · thin (n=17) | 0.62 [0.28, 0.83] n=20 · thin (n=17) | 0.45 [0.14, 0.79] n=20 · thin (n=19) | 0.55 [0.15, 0.90] n=20 · 0.65 [0.14, 0.90] n=22 |
| Collins stake | 0.25–0.50 | 0.25 [0.17, 0.48] n=25 · thin (n=7) | 0.29 [0.18, 0.53] n=22 · thin (n=18) | 0.24 [0.10, 0.68] n=21 · thin (n=18) | 0.24 [0.07, 0.56] n=23 · thin (n=18) | 0.46 [0.14, 0.74] n=25 · thin (n=19) | approx. |
| Collins stake | 0.50–1.00 | thin (n=12) · thin (n=18) | thin (n=15) · thin (n=17) | thin (n=15) · 0.78 [0.41, 1.18] n=21 | thin (n=18) · thin (n=18) | thin (n=16) · 0.48 [0.08, 0.82] n=20 | approx. |
| Jackson, 2 gauges | 0.50–1.00 | 0.40 [0.30, 0.60] n=40 · 0.40 [0.20, 0.60] n=31 | 0.40 [0.20, 0.53] n=28 · 0.50 [0.30, 0.70] n=30 | 0.30 [0.20, 0.55] n=27 · 0.50 [0.20, 0.78] n=26 | 0.20 [0.10, 0.57] n=30 · 0.50 [0.30, 0.80] n=29 | 0.30 [0.10, 0.60] n=33 · 0.40 [0.25, 0.65] n=27 | 0.35 [0.10, 0.70] n=36 · 0.40 [0.10, 0.62] n=24 |
| Colorado, 5 sites | 0.50–1.00 | 0.60 [0.40, 1.10] n=33 · 0.70 [0.50, 1.00] n=28 | 0.50 [0.30, 0.93] n=31 · 0.55 [0.23, 0.97] n=22 | 0.40 [0.30, 0.60] n=31 · thin (n=19) | 0.30 [0.10, 0.60] n=29 · thin (n=14) | 0.28 [0.10, 0.47] n=22 · thin (n=15) | 0.35 [0.20, 0.50] n=26 · thin (n=11) |

Thin cells show n only. "approx.": the scorer's approximate table, which supports no proposal. Gauges report to 0.1".
[F] prints what fell, not the mean forecast in a bin: it shows where outcomes sit against the bin, not a bias in inches.

## Table 2: three raw models at Alta, 1 to 2 days, before 2025–26 [F]
| Observed at | Model | said 0.10–0.25, L1 | said 0.25–0.50, L1 | 0.25–0.50, L2 | said 0.50–1.00, L1 | 0.50–1.00, L2 |
|---|---|---|---|---|---|---|
| 2 gauges | IFS 0.25 | 0.35 [0.16, 0.59] n=38 | 0.85 [0.60, 1.17] n=24 | thin (n=17) | thin (n=6) | thin (n=10) |
| 2 gauges | GFS | 0.23 [0.05, 0.45] n=36 | 0.38 [0.20, 0.60] n=28 | 0.60 [0.20, 0.90] n=33 | 0.80 [0.65, 1.10] n=25 | 0.40 [0.35, 0.72] n=22 |
| 2 gauges | GEM | 0.20 [0.12, 0.42] n=27 | 0.40 [0.25, 0.75] n=29 | 0.60 [0.33, 0.97] n=23 | 0.70 [0.38, 1.04] n=26 | 0.50 [0.34, 0.91] n=24 |
| Collins stake | IFS 0.25 | 0.64 [0.30, 1.15] n=32 | 0.90 [0.63, 1.27] n=24 | thin (n=16) | thin (n=5) | thin (n=10) |
| Collins stake | GFS | 0.30 [0.13, 0.43] n=37 | 0.55 [0.32, 0.90] n=27 | 0.58 [0.18, 1.05] n=32 | 1.18 [0.90, 1.46] n=27 | 0.96 [0.65, 1.24] n=21 |
| Collins stake | GEM | 0.29 [0.13, 0.48] n=30 | 0.58 [0.26, 1.09] n=30 | 0.65 [0.32, 1.24] n=29 | 0.96 [0.67, 1.20] n=22 | 1.01 [0.72, 1.21] n=21 |

**Season totals at Collins [S], L1, mean a day.** 2024–25, observed 0.27": IFS 0.08", GFS 0.15", GEM 0.19", Blend 0.23".
2025–26, observed 0.21": 0.08", 0.13", 0.14", 0.20" (n=152). IFS held about a third (my division), also in early 2024
(0.11" of 0.37", n=71). **Outside Utah the raw models do not read low in [F]** (L1, before 2025–26): Colorado said
0.50–1.00", got a median 0.60" from all three (n=21–41); Jackson's gauges, GFS 0.50" [0.30, 0.80] n=51.

## Ratio at Alta-Collins by temperature [R]: median daily snow ÷ water, days with both above zero
| 700 hPa, 24 h mean | water ≥ 0.25", before 2025–26 | stake ≥ 3", before 2025–26 | 2025–26, the two tests |
|---|---|---|---|
| cold, -10 to -15 °C | 16.1 [14.9, 18.0] n=27 | 16.7 [15.0, 20.0] n=33 | thin (n=4, 5) |
| cool, -5 to -10 °C | 11.3 [8.7, 12.8] n=51 | 11.7 [9.7, 13.3] n=51 | thin (n=8, 9) |
| mild, 0 to -5 °C | 8.1 [7.0, 10.1] n=23 | 8.3 [7.5, 10.5] n=22 | thin (n=14, 11) |

Cold and cool do not overlap in their quartiles, and the gap dwarfs the season-to-season change (cool, all days: 11.6
[10.0, 13.1] n=32, then 11.3 [8.6, 15.1] n=33). Cool and mild overlap; very cold and warm hold 0–6 days. **My
arithmetic:** half an inch of water is about 8" of snow cold (7.5–9.0" from the quartiles), 5.7" cool (4.4–6.4"), 4"
mild (3.5–5.1"). The temperature is what happened (lead-0 GFS), not a forecast; one stake, 04:00 to 04:00 MST.

## What cannot be concluded
- **Two seasons** (plus early 2024 for three models), one the warm outlier. n overstates the evidence (Limits, below).
- **Grid cells sit below the sites** (Jackson's by about 640–1,060 m; Alta's by 115–640 m outside the Blend). **Jackson
  has no observation at resort height at all.** SNOTEL sits lower than the resorts, on a PST day. **Stitched leads** are
  not one run: 22% of IFS hours and 14% of GFS hours are a day staler still.
- **IFS 0.25, the Canadian model and the Blend are trusted only in that the provider's archive agrees with itself.** GFS
  past 120 h passed that check and was wrong. GEM passed on the December sample alone.
- **[D] and [T]** pool every season, bin by the storm that happened and never cross direction with temperature ("cold NW
  flow" is not a cell); their all-day means rest on a minority of wet days (median daily error within 0.03" of zero).
  **[F]** pools sites that differ. Alta's 04:00 is assumed standard time after mid-March.

## Suspected errors (not treated as results)
1. **GEM at Grand Targhee.** Forecast mean 0.23–0.47" a day against 0.15–0.18" observed, three seasons, every lead
   (n=81–152, [S]); GEM's Jackson Hole point is 0.10–0.16". GEM's Jackson rows in [F] carry it and are not used.
2. **IFS 0.25, early 2024, L4–L6.** Its [S] forecast mean at Alta steps from 0.10–0.12" a day at L1–L3 to 0.17–0.18" at
   L5–L6 (n=66–71), likewise at Tower, Phillips Bench and Targhee; its full seasons at Alta are flat. Outside the scorer
   (raw columns, eight sites): in February 2024 `previous_day6` and `previous_day7` hold 1.8 and 2.2 times the water of
   `previous_day2`, against 0.7–1.25 in later winter months. No IFS statement here uses L4–L6 before 2025–26.
3. Grand Targhee SNOTEL: 94 of 152 days in 2025–26. Checked: counts match `backtest/coverage.md`; no impossible value.
4. **Six-season table: two Blends in one pooled column.** [S6]: in 2020–21 and 2021–22 the Blend's mean forecast at
   Collins fell with lead, 0.13–0.14" a day at L1 to 0.05–0.07" at L7 (observed 0.19"); the four later seasons are flat
   (L1 0.20–0.30", L7 0.19–0.27"); Snowbird and Tower likewise. At L1 it held about 0.7 of Collins's water in those two
   seasons, 0.8 in the next three, 0.95 in 2025–26 (my division). Outside the scorer (raw forecasts only, 2022–23 runs
   split at Jan 18 2023): a step at Steamboat's point (6 to 8 days ahead: 0.12" a day before, 0.21" after); at Alta's
   the fade ended before 2022–23, undated. "Before" cells at L3–L7 are no result for today's Blend; L1–L2 less so.

## Proposals from the two seasons (1, 2, 3 and 7 were applied to the playbook on Dec 15, 7d9a3cf)
1. **"Global models at any mountain site": applied** (`working` at Alta: Table 2 and the season totals; `prior`
   elsewhere: not shown at the Colorado or Jackson gauges, n=21–51 [F]).
2. **"NBM in LCC" (To track), a verdict line: applied; the six seasons amend it (last section, proposal 1).**
3. **Lead-time table, "4–6 days: agreement and trend matter more than any number": applied.** Table 1, L3–L6, said
   0.50–1.00": medians 0.20–0.78", 25th percentiles 0.08–0.41" (n=20–36). No fixed bias or range adjustment: a quartile
   is not the low end of a brief's range (10th percentiles of those cells: 0.00–0.10", my count).
4. **"Cold NW flow, Little Cottonwood" (`trusted`): cannot be tested; do not cite this page for it.** Descriptive rows
   agree in direction at L1 and fade by L4: all NW days at Collins, Blend 0.13" a day against 0.19" (L1), 0.17" against
   0.19" (L4), n=77 [D]; cold days 0.25" against 0.39" (L1, n=36) [T]. W flow is as short and grows (0.32" then 0.21"
   against 0.40", n=83). Against "blends run low" in general: Table 1.
5. **"Warm SW flow / AR" (`working`) and `decide.md`'s "Wasatch warm storms beat water forecasts": cannot be tested** (4
   warm wet days, [T]), **and what there is cuts the other way:** over all SW-flow days the Blend held more than fell at
   L1 (0.30" a day against 0.26" at Collins, n=78; 0.31" against 0.25" at Atwater, n=77) [D], as on mild days (0.25"
   against 0.21", n=98) [T]. The "low ratio" half is supported [R].
6. **Teton "Orographic forcing" (`trusted`) and "Teton orographic phases run high vs forecast": cannot be tested at the
   resort, and not supported at the two gauges at L1.** W flow [D]: Phillips Bench, Blend 0.31" a day against 0.20"
   (n=148), wet-day median error +0.15" [+0.03, +0.37] (n=46); Grand Targhee 0.22" against 0.21" (n=124), -0.10" [-0.18,
   +0.07] (n=33). Needs plot water at the Bowl. Phillips Bench here is the provider's copy (last section).
7. **Ratio: a candidate `observed` note for `sites/alta-snowbird.md`** citing the table (cold about 16, cool about 11,
   mild about 8, with quartiles); unchecked on 2025–26. **Not tested:** every other card. **First:** errors 1 and 2.

## Six seasons of the Blend from NOAA's archive (2020–21 to 2025–26)

Dec 15 2026: `pipeline/blend_score.py score … --reviewed` at main cc3b55d; tables: `research-data`,
`blend/score/results/q1_blend.md` (76179d3). Question 1, Blend only, no flow or temperature bins. **[F6]**, **[S6]**,
**[W6]** are [F], [S], [W] here; "before" is the five seasons to 2024–25. **Lead:** L1 is the 07z run of the morning
before, 7 to 13 hours fresher on average than the stitched L1 (my arithmetic). **The scorer prints no 10th percentile:
not available.**

### What this means for Aybars
- **Alta at 1 to 2 days, the cells that were too thin (Table 3) [F6].** At the Collins stake a Blend 0.50–1.00" day gave
  a median 0.88" and 0.90" (L1, L2; n=68, 71): three days in four reached the bottom of what it said, one in four beat
  the top. A 1.00"+ day gave 1.42" and 1.29" (n=45, 37). The two SNOTEL gauges, same runs: 0.60" and 0.55" (n=75, 79),
  the lower half of what it said; 1.10" for a 1.00"+ day (n=50, 38). As snow, 0.88" of water is about 10" cool, 14"
  cold, 7" mild (my arithmetic from the ratio table).
- **Not a fixed correction:** stake and gauges disagree; two of the five seasons are an older Blend that held less of
  Collins's water (suspected error 4), so the pooled cells probably overstate how low today's reads; 2025–26 is thin.
- **3 to 7 days: "before" mixes two different Blends (suspected error 4): described, not tabled, no result for
  today's.** As printed [F6], a 0.50–1.00" day gave 0.64–0.84" at the Collins stake, 0.45–0.60" at the gauges (n=67–80),
  0.30–0.40" at Jackson's gauges (n=94–110) and 0.20–0.30" in Colorado (n=123–181). A 1.00"+ day at Alta held to L4
  (stake 1.28–1.30", n=31–33) and fell to 0.77" [0.29, 1.21] n=35 at L7 (gauges 0.45" [0.25, 0.90] n=33).
- **2025–26, held out [F6].** Jackson and Colorado carry over, loosely: its median is inside the earlier 25th–75th range
  in 34 of 35 cells from 0.10" up with 20+ days in both (Colorado's 0.50–1.00" days ran higher, Table 3); the two-season
  [F] agreed (35 of 35, 32 of them Jackson and Colorado). **Alta: untested at 1 to 2 days; at L3–L7 it does not carry
  over,** lower in all 9 comparable cells, under the earlier 25th percentile in 6 (0.25–0.50" at L3, stake: 0.13" n=23
  against 0.47" [0.23, 0.81] n=77). My counts; shared days make 9 nearer 5. Warm season or version mix: either fits.

### Table 3: 1 to 2 days [F6]. Jackson is the pass and Targhee gauges, not the resort
| Observed at | Blend said | L1, before 2025–26 | L1, 2025–26 | L2, before 2025–26 | L2, 2025–26 |
|---|---|---|---|---|---|
| Collins stake | 0.25–0.50 | 0.43 [0.28, 0.65] n=84 | thin (n=6) | 0.37 [0.20, 0.61] n=73 | thin (n=13) |
| Collins stake | 0.50–1.00 | 0.88 [0.56, 1.19] n=68 | thin (n=17) | 0.90 [0.66, 1.34] n=71 | thin (n=15) |
| Collins stake | 1.00 or more | 1.42 [1.05, 1.84] n=45 | thin (n=10) | 1.29 [1.01, 1.60] n=37 | thin (n=8) |
| Utah, 2 gauges | 0.25–0.50 | 0.35 [0.20, 0.50] n=86 | thin (n=8) | 0.45 [0.20, 0.60] n=71 | thin (n=11) |
| Utah, 2 gauges | 0.50–1.00 | 0.60 [0.45, 0.85] n=75 | thin (n=15) | 0.55 [0.35, 1.00] n=79 | thin (n=16) |
| Utah, 2 gauges | 1.00 or more | 1.10 [0.90, 1.35] n=50 | thin (n=11) | 1.10 [0.86, 1.35] n=38 | thin (n=7) |
| Jackson, 2 gauges | 0.50–1.00 | 0.50 [0.30, 0.70] n=139 | 0.45 [0.30, 0.70] n=28 | 0.50 [0.30, 0.70] n=113 | 0.60 [0.35, 0.90] n=27 |
| Colorado, 5 sites | 0.50–1.00 | 0.50 [0.30, 0.78] n=186 | 0.70 [0.41, 0.97] n=26 | 0.40 [0.20, 0.70] n=180 | 0.70 [0.50, 1.00] n=23 |

### Against the two-season findings above
- **Agree:** dry days are dry (under 0.10" at Alta: 75th percentile 0.01–0.10", n=477–508); Collins's season means at L1
  (0.23", 0.20" a day in both; [S], [S6]); Collins's wet-day shortfall at L1 (-0.23" [-0.41, +0.05] n=45, -0.19" [-0.37,
  +0.05] n=30 [W6]; -0.25", -0.13" on the provider's copy [W]; -0.16" to -0.26" every season, n=30–61); a 0.50–1.00" day
  at L1 at Jackson's gauges (0.40" in Table 1, 0.45–0.50" in Table 3) and in Colorado (0.60–0.70", 0.50–0.70").
- **Disagree: "moderate numbers land at or under what they say" (the playbook's line).** Alta, said 0.25–0.50":
  0.20–0.29" in Table 1 (n=20–25, 2024–25 alone), 0.35–0.45" in Table 3 (n=71–86): less than either cell's quartile
  range, but the same way at both leads and both observations. Not separable: one season against five (two of an older
  Blend), a fresher run, window offsets, copies that differ day by day (NOAA ÷ provider at Alta: quartiles 0.68–1.27).
- **Disagree: Jackson's point against Phillips Bench.** Provider's copy: 0.23" a day against the gauge's 0.17" and 0.15"
  (L1, n=152, [S]). NOAA's: 0.18" and 0.19" [S6], within 0.04" of the gauge in all six seasons (NOAA ÷ provider there:
  median 0.75 at L1, 0.59 at L6). Proposal 6's Phillips Bench line belongs to the provider's copy.

### Limits
- **Clocks:** SNOTEL is matched two hours early, the stake one hour late, uncorrected: a storm edge at the boundary
  lands in the wrong day. **Gauge make-up:** Atwater starts 2022–23, Castle Peak 2024–25, so "Utah, 2 gauges" is
  Snowbird alone for two seasons (less than Atwater in three of four seasons) and Aspen is Independence Pass alone for
  four (Castle Peak got 0.12–0.13" a day against 0.06–0.08") [S6]: Utah's gauge cells can lean low, Colorado's shift up.
- **n overstates the evidence** (days in a storm, sites in a region, stake and gauges on shared days: 45 site-days are
  far fewer storms). **A daily cell is not a trip total;** [F6] has no mean forecast per bin: no bias in inches.
  **Versions:** suspected error 4. **Jackson:** nothing at resort height; its two Blend copies differ, unexplained.

### Proposals from the six seasons (nothing edited)
1. **"NBM in LCC" (To track): amend its backtest sentence, promote nothing:** "at 1 to 2 days its 0.50–1.00" days landed
   in the top half of what it said or above at the Collins stake (0.88–0.90"), the lower half at the SNOTEL gauges
   (0.55–0.60")" `[backtest: n=68–79 a cell]`. 2025–26 is thin (n=15–17): no contradiction, no test, not a pass.
2. **"Cold NW flow, Little Cottonwood" (`trusted`): still cannot be tested (no flow bins).** "Blends run low" is
   supported at the stake only, not as an amount: for, Table 3's stake rows and [W6]; against, its gauge rows and
   suspected error 4. **4–6 day row: keep its two-season tag** until the versions are split.
3. **Cannot be tested:** the Teton cards; any card on flow, temperature, another model or an ensemble. **Range: none
   justified.** Quartiles give a middle half (Collins, said 0.50–1.00" at L1: 0.56–1.19", n=68), not the low end of an
   80% range; no 10th percentile is printed; a day is not a trip.
