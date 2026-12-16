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
  (quartiles 0.10–0.61", n=20–25, 2024–25 only; six seasons: so at the gauges, slightly over at the stake, last section); **said 0.50" or more: 6–19 days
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

## Six seasons of the Blend from NOAA's archive, split by Blend version (2020–21 to 2025–26)
Dec 15 2026, after PR 18: `blend_score.py score … --reviewed` at main 3d5ab4a; table: `research-data`,
`blend/score/results/q1_blend.md` (caf4618). **[F6]** is [F] in three columns by run date: **pre-patch** (before
2022-07-19: 2020–21, 2021–22), **post-patch** (2022–23 to 2024–25: v4.0 patched, v4.1, v4.2), **2025–26** (v4.3, held
out); **[S6]** is [S]. L1 is the 07z run (about midnight MT) the day before, L7 a week before. **Statements are [F6],
post-patch (Table 3), unless they name another.** "80%" is a cell's 10th–90th percentile; "mine", my arithmetic.

### What this means for Aybars
- **Today's Blend (v5.x, since spring 2026) is newer than anything in the table.** This is how the Blend has behaved,
  not a calibration of the number in a brief; nothing here is a correction to apply.
- **Alta, 1 to 2 days.** Said 0.50–1.00": the Collins stake got a median 0.90", 80% of days 0.37–0.42" to 1.43–1.58"
  (n=50, 57); the SNOTEL gauges 0.65–0.68", 80% 0.25" to 1.05–1.26" (n=52, 60). Said 1.00"+ at L1: stake 1.40", 80%
  0.85–2.13" (n=37); gauges 1.10", three days in four under the 1.50" mean forecast (n=41). It read low against the
  stake on 0.25–1.00" days (median minus mean forecast +0.03" to +0.23", mine), not above (-0.05" at L1, -0.11" at L2, n=29), not against the
  gauges (0.00" to -0.40"). **Each gap, stake to gauges too, is narrower than its cell's 25th–75th** (0.29–0.81").
- **Alta, 3 to 7 days.** Said 0.50–1.00": the stake's median held at 0.67–0.84" (gauges 0.45–0.65"; n=53–71); the low
  end goes: 10th percentile 0.29", 0.24", 0.07", 0.00", 0.00" from L3 to L7. Said 1.00"+ at L7: stake 0.77" (n=34).
- **Jackson (two gauges, not the resort) and Colorado.** A 0.50–1.00" day gave a median 0.50" at L1–L2 in both, nine
  days in ten at or under 0.90" (Jackson) or 1.10–1.30" (Colorado) (n=63–127), then 0.30–0.45" at L3–L7 (n=51–99).
- **2025–26, held out** (cells from 0.10" up). Alta, 1 to 2 days: untested (all thin, n=6–17). Alta, 3 to 7 days: lower,
  under the post-patch median in all 9 cells with 20+ days in both, under its 25th percentile in 5 (mine; shared storms,
  wide ranges; warm season or v4.3 both fit). Jackson and Colorado: inside the post-patch 25th–75th in 35 of 35 (mine).

### Table 3 [F6]. Cell: mean forecast: median [25th, 75th] 10th–90th n. "No range end": under 30 days, none is printed
| Observed at | Blend said | L1 | L2 | L3 | L4 | L5 | L6 | L7 | 2025–26, cells with 20+ days (all under 30: no range end) |
|---|---|---|---|---|---|---|---|---|---|
| Collins stake | 0.25–0.50 | 0.37: 0.45 [0.30, 0.68] 0.16–0.83 n=57 | 0.36: 0.39 [0.22, 0.60] 0.10–0.86 n=55 | 0.37: 0.52 [0.31, 0.85] 0.10–1.35 n=53 | 0.37: 0.38 [0.12, 0.74] 0.02–1.20 n=58 | 0.36: 0.43 [0.18, 0.79] 0.00–1.18 n=62 | 0.37: 0.35 [0.12, 0.74] 0.00–1.30 n=57 | 0.35: 0.37 [0.14, 0.86] 0.01–1.19 n=47 | L3 0.34: 0.13 [0.05, 0.70] n=23 · L7 0.40: 0.07 [0.00, 0.79] n=20; rest thin (n=6–19) |
| Collins stake | 0.50–1.00 | 0.74: 0.90 [0.60, 1.18] 0.37–1.43 n=50 | 0.67: 0.90 [0.69, 1.32] 0.42–1.58 n=57 | 0.70: 0.83 [0.49, 1.18] 0.29–1.78 n=53 | 0.71: 0.84 [0.49, 1.15] 0.24–1.42 n=53 | 0.69: 0.72 [0.30, 1.13] 0.07–1.41 n=53 | 0.71: 0.77 [0.24, 1.19] 0.00–1.46 n=71 | 0.69: 0.67 [0.24, 1.18] 0.00–1.46 n=62 | L7 0.64: 0.43 [0.02, 0.85] n=20; rest thin (n=15–19) |
| Collins stake | 1.00 or more | 1.45: 1.40 [1.01, 1.82] 0.85–2.13 n=37 | 1.40: 1.29 [0.99, 1.60] no range end n=29 | 1.42: 1.23 [0.98, 1.52] no range end n=28 | 1.43: 1.29 [0.92, 1.66] no range end n=28 | 1.34: 1.17 [0.78, 1.49] 0.47–1.93 n=30 | 1.38: 1.01 [0.62, 1.68] no range end n=22 | 1.29: 0.77 [0.29, 1.28] 0.03–1.89 n=34 | thin (n=3–10) |
| Utah, 2 gauges | 0.25–0.50 | 0.37: 0.35 [0.21, 0.50] 0.15–0.80 n=58 | 0.36: 0.35 [0.20, 0.59] 0.05–0.80 n=54 | 0.36: 0.42 [0.20, 0.69] 0.10–0.91 n=50 | 0.35: 0.40 [0.15, 0.80] 0.03–1.05 n=57 | 0.35: 0.40 [0.15, 0.80] 0.00–1.19 n=57 | 0.36: 0.28 [0.10, 0.70] 0.00–1.04 n=64 | 0.38: 0.30 [0.10, 0.65] 0.00–1.05 n=61 | L3 0.35: 0.10 [0.00, 0.38] n=23 · L4 0.37: 0.20 [0.05, 0.75] n=21 · L7 0.36: 0.08 [0.00, 0.33] n=20; rest thin (n=8–19) |
| Utah, 2 gauges | 0.50–1.00 | 0.70: 0.65 [0.45, 0.91] 0.25–1.05 n=52 | 0.68: 0.68 [0.35, 1.00] 0.25–1.26 n=60 | 0.73: 0.65 [0.40, 0.95] 0.23–1.41 n=57 | 0.72: 0.60 [0.38, 0.93] 0.19–1.21 n=59 | 0.66: 0.45 [0.19, 0.80] 0.05–1.02 n=56 | 0.67: 0.47 [0.25, 0.90] 0.05–1.25 n=70 | 0.69: 0.55 [0.32, 0.90] 0.14–1.40 n=59 | L7 0.63: 0.20 [0.00, 0.80] n=25; rest thin (n=13–19) |
| Utah, 2 gauges | 1.00 or more | 1.50: 1.10 [0.90, 1.35] 0.35–1.75 n=41 | 1.39: 1.10 [0.90, 1.35] 0.63–1.77 n=30 | 1.43: 1.15 [0.90, 1.35] no range end n=26 | 1.41: 1.12 [0.57, 1.46] no range end n=26 | 1.38: 0.90 [0.45, 1.35] 0.31–1.72 n=33 | 1.29: 0.90 [0.38, 1.18] no range end n=23 | 1.31: 0.45 [0.24, 0.90] 0.01–1.33 n=32 | thin (n=2–11) |
| Jackson, 2 gauges | 0.50–1.00 | 0.69: 0.50 [0.30, 0.70] 0.10–0.90 n=91 | 0.67: 0.50 [0.30, 0.70] 0.10–0.90 n=63 | 0.68: 0.40 [0.23, 0.70] 0.10–0.96 n=58 | 0.69: 0.30 [0.10, 0.60] 0.10–0.90 n=56 | 0.66: 0.30 [0.10, 0.60] 0.10–1.10 n=51 | 0.64: 0.35 [0.10, 0.70] 0.10–1.10 n=66 | 0.62: 0.30 [0.10, 0.50] 0.10–0.80 n=66 | L1 0.66: 0.45 [0.30, 0.70] n=28 · L2 0.66: 0.60 [0.35, 0.90] n=27 · L3 0.66: 0.70 [0.50, 0.90] n=23; rest thin (n=10–18) |
| Colorado, 5 sites | 0.50–1.00 | 0.69: 0.50 [0.30, 0.88] 0.10–1.30 n=127 | 0.65: 0.50 [0.20, 0.70] 0.10–1.10 n=114 | 0.66: 0.40 [0.15, 0.65] 0.00–1.14 n=99 | 0.66: 0.45 [0.30, 0.80] 0.10–1.20 n=91 | 0.67: 0.32 [0.10, 0.70] 0.10–1.15 n=86 | 0.65: 0.30 [0.10, 0.60] 0.00–1.00 n=99 | 0.64: 0.30 [0.10, 0.60] 0.00–1.00 n=89 | L1 0.72: 0.70 [0.41, 0.97] n=26 · L2 0.64: 0.70 [0.50, 1.00] n=23 · L3 0.67: 0.65 [0.20, 0.85] n=20 · L5 0.61: 0.32 [0.18, 0.72] n=20; rest thin (n=12–14) |

**The pre-patch column, and why not to use it.** [S6]: in its two seasons the mean forecast at Collins fell with lead,
0.13–0.14" at L1 to 0.05–0.07" at L7 (observed 0.18–0.19", n=151); flat since. The patch rewrote those totals at 54 to
168 h: a different Blend. Not low everywhere ([F6], pre-patch): Colorado, said 0.50–1.00" at L3–L7, got 0.10–0.30"
(n=34–82), post-patch 0.30–0.45". **The split resolves the old suspected error 4** (two Blends in one column).

### Against the two-season findings above, where they overlap
- **Agree.** Dry days at Alta (under 0.10", L1–L2: 75th percentile 0.00–0.05" there, 0.01–0.05" here, n=262–269). Alta,
  L3–L6, "a storm is likely, not an amount" (0.50–1.00": medians 0.45–0.78", 25th percentiles 0.08–0.41" there, n=20–22;
  0.45–0.84", 0.19–0.49" here, n=53–71). Jackson's gauges (0.50–1.00" at L1: 0.40" there, 0.50" here, n=91).
- **Partly disagree: "moderate numbers land at or under what they say"** (Alta, 0.25–0.50", L1–L2: 0.20–0.29" there,
  n=20–25, 2024–25). Here it holds at the gauges (0.35" against a 0.36–0.37" mean forecast, n=54–58); the stake is over
  by +0.03" to +0.08" (0.39–0.45", n=55–57), inside either spread, and 2024–25 is in both. It fails at the stake one bin
  up: 0.50–1.00" days ran +0.16" and +0.23" over the mean forecast (n=50, 57; mine).
- **Partly disagree: Colorado at L1** (0.50–1.00": 0.60", 0.70" there, n=33, 28; 0.50" here, n=127). **Disagree:
  Phillips Bench** (L1, n=152: 0.23" in [S] against 0.17", 0.15" observed; 0.18", 0.19" in [S6]; two-season proposal 6).

### Limits
- **No column is today's Blend; post-patch pools patched v4.0, v4.1 and v4.2.** Even at L1 (hours 23–53, short of the
  patch; mine) the Blend's share of Collins's water rose (about 0.7, 0.8, 0.95 in 2025–26; [S6], mine). **The patch's
  go-live date is from a scheduled notice. The SNOTEL day is matched two hours early, the stake day one hour late.
  Atwater has no data before 2022–23, Castle Peak none before 2024–25. Jackson has no observation at resort height.**
- **n overstates independent evidence:** days within a storm and sites within a region are correlated; stake and gauges
  share days. **A daily cell is not a trip total.** Flows are pooled. Jackson, Colorado at 1.00"+: thin (n=0–14).

### Proposals from the six seasons (nothing edited). Ladder: 20+ site-days, a held-out season that does not contradict
1. **"NBM in LCC" (To track): rewrite its backtest sentence.** Keep "holds most of the stake's water over a season"
   ([S6], L1: 0.23–0.30" a day against 0.27–0.37", n=152–153; 2025–26, 0.20" against 0.21": does not contradict). Narrow
   "moderate numbers land at or under what they say" to the gauges (it holds there; not at the stake, above). Replace "0.50"+ untested" with the Alta 1 to
   2 day bullet, `[backtest: n=37–60 a cell]`, "v4.0–4.2, not today's". 2025–26: too thin to tell (n=6–17).
2. **A range reading, description only; one day, not a trip.** Stake, said 0.50–1.00": 80% of days fell between 0.37"
   and 1.43" at L1, 0.42" and 1.58" at L2 (n=50, 57). 2025–26: too thin to tell (n=15–17); ladder condition not shown.
3. **Lead-time table, 4–6 day row: supported; widen its tag** (n=20–36 now). Stake, said 0.50–1.00" at L4–L6: 80% from
   0.00–0.24" up to 1.41–1.46" (n=53–71). "A likely storm" is weaker in Jackson and Colorado (25th percentile 0.10–0.30",
   n=51–99). 2025–26: too thin to tell at Alta (n=15–19).
4. **`sites/alta-snowbird.md`, candidate `observed` note: stake and SNOTEL differ.** [S6]: Collins above Snowbird SNOTEL
   in all six seasons (0.19–0.37" a day against 0.15–0.31", n=151–153); 2025–26 does not contradict.
5. **Cannot be tested, do not cite this page:** "Cold NW flow, Little Cottonwood" and `decide.md`'s "beats the blend"
   (no flow bins; pooled, the stake's cells under 1.00" lean its way, its 1.00"+ cells and every gauge row do not); the
   Teton cards (nothing at resort height); any card on flow, temperature, another model, an ensemble or snow.
