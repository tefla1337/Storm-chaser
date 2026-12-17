# Backtest findings: bias (question 1), range (question 2) and snow-to-water ratio (question 3)

Second draft, Dec 15 2026, for review: `pipeline/backtest_score.py score … --reviewed` rerun at main 9ab6d0a (PRs 14,
15). Tables: `research-data`, `backtest/results/` (42d7136). Question 4 is not here; question 2 has its own section, and the
last section reads questions 1 and 2 per gauge. **The six-season section
adds six seasons of the Blend from NOAA's archive; a statement here that it changes says so.**
**Caution (Dec 15; rewritten Dec 16 from the reviewed per-gauge tables: the last section, "Per gauge"):** several
gauges are scored against a Blend grid point kilometres away: Copper 4.6 km, Grizzly Peak 4.2, Phillips Bench 8.9,
Tower 10.2, Castle Peak 22, Independence Pass 31. Only Loveland Basin, Berthoud Summit, Grand Targhee, the two Utah
gauges and the Collins stake sit within 2.5 km (0.1 to 2.4). Every Colorado and Jackson statement above that section
pools both kinds, so none is any one gauge's, still less a resort's. Per gauge at lead 1 on wet-forecast days (v4.1,
v4.2, then 2025–26), Loveland Basin fell under the Blend's 10th percentile on 35%, 26% and 36% (n=81, 46, 36) and
Berthoud Summit on 13%, 18% and 26% (n=92, 51, 38). Neither is a finding: the gauges read in 0.1" steps and most of
those misses are 0.0" readings on days when the 10th percentile was under 0.10" (a recount outside the scorer, Table
8). The scorer's own gauge-step column (Dec 16, Table 9) says the same: both depend on the gauge step (surely under on
0–8%, possibly on 31–65%). So the pooled low-end result is not established at either well-paired Colorado gauge. Gauge undercatch is not
tested by the scorer; the exploratory quick look (`research-data` `quicklook/QUICKLOOK.md`, not a finding) saw no sign
of it at Copper and some at Grand Targhee.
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
  (quartiles 0.10–0.61", n=20–25, 2024–25 only; six seasons: so at the gauges, slightly over at the stake, six-season section); **said 0.50" or more: 6–19 days
  a cell, see Table 3.** *3 to 6 days:* the six 0.50–1.00" cells with 20 days have medians 0.45–0.78" and 25th
  percentiles 0.08–0.41" (n=20–22): "a storm is likely", not an amount.
- **Alta/Snowbird, raw global models, 1 to 2 days [F]** (Table 2; GFS is refused past that). IFS 0.25 is too dry to
  quote: said 0.25–0.50", got a median 0.85" at the gauges and 0.90" at Collins (n=24, L1). GFS or GEM said 0.50–1.00":
  Collins got 0.96–1.18" (n=21–27), the gauges 0.70–0.80" at L1 and 0.40–0.50" at L2 (n=22–26), a swing smaller than the
  spread inside each cell. The two cannot be ranked. 2025–26: all thin.
- **Jackson: nothing here measures the resort.** The gauges are Phillips Bench on Teton Pass (8,170 ft) and the Grand
  Targhee SNOTEL, pooled: Phillips Bench is mismatched, Grand Targhee well paired, and Jackson Hole itself has no
  well-paired gauge ("Per gauge"). Blend said 0.50–1.00": a median 0.40" at L1 in both seasons (n=40, 31), 0.20–0.50" at L3–L6
  (n=24–36) [F]. Not evidence that the Blend runs high at Rendezvous Bowl, nor low.
- **Colorado, five sites [F], pooled over well-paired and mismatched gauges ("Per gauge"): a pool's figures, no one
  gauge's.** *1 to 2 days:* a Blend 0.50–1.00" gave 0.60" and 0.70" at L1 (n=33, 28), 0.50" and 0.55"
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
| Jackson, 2 gauges (pooled) | 0.50–1.00 | 0.40 [0.30, 0.60] n=40 · 0.40 [0.20, 0.60] n=31 | 0.40 [0.20, 0.53] n=28 · 0.50 [0.30, 0.70] n=30 | 0.30 [0.20, 0.55] n=27 · 0.50 [0.20, 0.78] n=26 | 0.20 [0.10, 0.57] n=30 · 0.50 [0.30, 0.80] n=29 | 0.30 [0.10, 0.60] n=33 · 0.40 [0.25, 0.65] n=27 | 0.35 [0.10, 0.70] n=36 · 0.40 [0.10, 0.62] n=24 |
| Colorado, 5 sites (pooled) | 0.50–1.00 | 0.60 [0.40, 1.10] n=33 · 0.70 [0.50, 1.00] n=28 | 0.50 [0.30, 0.93] n=31 · 0.55 [0.23, 0.97] n=22 | 0.40 [0.30, 0.60] n=31 · thin (n=19) | 0.30 [0.10, 0.60] n=29 · thin (n=14) | 0.28 [0.10, 0.47] n=22 · thin (n=15) | 0.35 [0.20, 0.50] n=26 · thin (n=11) |

Thin cells show n only. "approx.": the scorer's approximate table, which supports no proposal. Gauges report to 0.1".
"Pooled": well-paired and mismatched gauges together, no one gauge's figure ("Per gauge").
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
0.50–1.00", got a median 0.60" from all three (n=21–41); Jackson's gauges, GFS 0.50" [0.30, 0.80] n=51. Both are pooled over
well-paired and mismatched gauges and were not retested per gauge ("Per gauge").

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
   elsewhere: not shown in the pooled Colorado or Jackson gauge figures, n=21–51 [F]; well-paired and mismatched
   gauges together, not retested per gauge, "Per gauge").
2. **"NBM in LCC" (To track), a verdict line: applied; the six seasons amend it (six-season section, proposal 1).**
3. **Lead-time table, "4–6 days: agreement and trend matter more than any number": applied.** Table 1, L3–L6, said
   0.50–1.00": medians 0.20–0.78", 25th percentiles 0.08–0.41" (n=20–36; the span includes the pooled Jackson and
   Colorado rows). No fixed bias or range adjustment: a quartile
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
   +0.07] (n=33). Needs plot water at the Bowl. Phillips Bench here is the provider's copy (six-season section).
   Phillips Bench is a mismatched gauge, so its row is evidence for neither side; Grand Targhee is the one well-paired
   gauge, and Jackson Hole has none ("Per gauge").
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
- **Jackson (two gauges, not the resort) and Colorado, both pooled over well-paired and mismatched gauges ("Per
  gauge").** A 0.50–1.00" day gave a median 0.50" at L1–L2 in both, nine
  days in ten at or under 0.90" (Jackson) or 1.10–1.30" (Colorado) (n=63–127), then 0.30–0.45" at L3–L7 (n=51–99).
  Per gauge at L1, the well-paired cells with 20 days: Berthoud Summit 0.60" (n=21), Grand Targhee 0.40" (n=46).
- **2025–26, held out** (cells from 0.10" up). Alta, 1 to 2 days: untested (all thin, n=6–17). Alta, 3 to 7 days: lower,
  under the post-patch median in all 9 cells with 20+ days in both, under its 25th percentile in 5 (mine; shared storms,
  wide ranges; warm season or v4.3 both fit). Jackson and Colorado (pooled): inside the post-patch 25th–75th in 35 of 35 (mine);
  per gauge that is testable only at 0.10–0.25", where both well-paired Colorado gauges land inside ("Per gauge").

### Table 3 [F6]. Cell: mean forecast: median [25th, 75th] 10th–90th n. "No range end": under 30 days, none is printed
| Observed at | Blend said | L1 | L2 | L3 | L4 | L5 | L6 | L7 | 2025–26, cells with 20+ days (all under 30: no range end) |
|---|---|---|---|---|---|---|---|---|---|
| Collins stake | 0.25–0.50 | 0.37: 0.45 [0.30, 0.68] 0.16–0.83 n=57 | 0.36: 0.39 [0.22, 0.60] 0.10–0.86 n=55 | 0.37: 0.52 [0.31, 0.85] 0.10–1.35 n=53 | 0.37: 0.38 [0.12, 0.74] 0.02–1.20 n=58 | 0.36: 0.43 [0.18, 0.79] 0.00–1.18 n=62 | 0.37: 0.35 [0.12, 0.74] 0.00–1.30 n=57 | 0.35: 0.37 [0.14, 0.86] 0.01–1.19 n=47 | L3 0.34: 0.13 [0.05, 0.70] n=23 · L7 0.40: 0.07 [0.00, 0.79] n=20; rest thin (n=6–19) |
| Collins stake | 0.50–1.00 | 0.74: 0.90 [0.60, 1.18] 0.37–1.43 n=50 | 0.67: 0.90 [0.69, 1.32] 0.42–1.58 n=57 | 0.70: 0.83 [0.49, 1.18] 0.29–1.78 n=53 | 0.71: 0.84 [0.49, 1.15] 0.24–1.42 n=53 | 0.69: 0.72 [0.30, 1.13] 0.07–1.41 n=53 | 0.71: 0.77 [0.24, 1.19] 0.00–1.46 n=71 | 0.69: 0.67 [0.24, 1.18] 0.00–1.46 n=62 | L7 0.64: 0.43 [0.02, 0.85] n=20; rest thin (n=15–19) |
| Collins stake | 1.00 or more | 1.45: 1.40 [1.01, 1.82] 0.85–2.13 n=37 | 1.40: 1.29 [0.99, 1.60] no range end n=29 | 1.42: 1.23 [0.98, 1.52] no range end n=28 | 1.43: 1.29 [0.92, 1.66] no range end n=28 | 1.34: 1.17 [0.78, 1.49] 0.47–1.93 n=30 | 1.38: 1.01 [0.62, 1.68] no range end n=22 | 1.29: 0.77 [0.29, 1.28] 0.03–1.89 n=34 | thin (n=3–10) |
| Utah, 2 gauges | 0.25–0.50 | 0.37: 0.35 [0.21, 0.50] 0.15–0.80 n=58 | 0.36: 0.35 [0.20, 0.59] 0.05–0.80 n=54 | 0.36: 0.42 [0.20, 0.69] 0.10–0.91 n=50 | 0.35: 0.40 [0.15, 0.80] 0.03–1.05 n=57 | 0.35: 0.40 [0.15, 0.80] 0.00–1.19 n=57 | 0.36: 0.28 [0.10, 0.70] 0.00–1.04 n=64 | 0.38: 0.30 [0.10, 0.65] 0.00–1.05 n=61 | L3 0.35: 0.10 [0.00, 0.38] n=23 · L4 0.37: 0.20 [0.05, 0.75] n=21 · L7 0.36: 0.08 [0.00, 0.33] n=20; rest thin (n=8–19) |
| Utah, 2 gauges | 0.50–1.00 | 0.70: 0.65 [0.45, 0.91] 0.25–1.05 n=52 | 0.68: 0.68 [0.35, 1.00] 0.25–1.26 n=60 | 0.73: 0.65 [0.40, 0.95] 0.23–1.41 n=57 | 0.72: 0.60 [0.38, 0.93] 0.19–1.21 n=59 | 0.66: 0.45 [0.19, 0.80] 0.05–1.02 n=56 | 0.67: 0.47 [0.25, 0.90] 0.05–1.25 n=70 | 0.69: 0.55 [0.32, 0.90] 0.14–1.40 n=59 | L7 0.63: 0.20 [0.00, 0.80] n=25; rest thin (n=13–19) |
| Utah, 2 gauges | 1.00 or more | 1.50: 1.10 [0.90, 1.35] 0.35–1.75 n=41 | 1.39: 1.10 [0.90, 1.35] 0.63–1.77 n=30 | 1.43: 1.15 [0.90, 1.35] no range end n=26 | 1.41: 1.12 [0.57, 1.46] no range end n=26 | 1.38: 0.90 [0.45, 1.35] 0.31–1.72 n=33 | 1.29: 0.90 [0.38, 1.18] no range end n=23 | 1.31: 0.45 [0.24, 0.90] 0.01–1.33 n=32 | thin (n=2–11) |
| Jackson, 2 gauges (pooled) | 0.50–1.00 | 0.69: 0.50 [0.30, 0.70] 0.10–0.90 n=91 | 0.67: 0.50 [0.30, 0.70] 0.10–0.90 n=63 | 0.68: 0.40 [0.23, 0.70] 0.10–0.96 n=58 | 0.69: 0.30 [0.10, 0.60] 0.10–0.90 n=56 | 0.66: 0.30 [0.10, 0.60] 0.10–1.10 n=51 | 0.64: 0.35 [0.10, 0.70] 0.10–1.10 n=66 | 0.62: 0.30 [0.10, 0.50] 0.10–0.80 n=66 | L1 0.66: 0.45 [0.30, 0.70] n=28 · L2 0.66: 0.60 [0.35, 0.90] n=27 · L3 0.66: 0.70 [0.50, 0.90] n=23; rest thin (n=10–18) |
| Colorado, 5 sites (pooled) | 0.50–1.00 | 0.69: 0.50 [0.30, 0.88] 0.10–1.30 n=127 | 0.65: 0.50 [0.20, 0.70] 0.10–1.10 n=114 | 0.66: 0.40 [0.15, 0.65] 0.00–1.14 n=99 | 0.66: 0.45 [0.30, 0.80] 0.10–1.20 n=91 | 0.67: 0.32 [0.10, 0.70] 0.10–1.15 n=86 | 0.65: 0.30 [0.10, 0.60] 0.00–1.00 n=99 | 0.64: 0.30 [0.10, 0.60] 0.00–1.00 n=89 | L1 0.72: 0.70 [0.41, 0.97] n=26 · L2 0.64: 0.70 [0.50, 1.00] n=23 · L3 0.67: 0.65 [0.20, 0.85] n=20 · L5 0.61: 0.32 [0.18, 0.72] n=20; rest thin (n=12–14) |

**The pre-patch column, and why not to use it.** [S6]: in its two seasons the mean forecast at Collins fell with lead,
0.13–0.14" at L1 to 0.05–0.07" at L7 (observed 0.18–0.19", n=151); flat since. The patch rewrote those totals at 54 to
168 h: a different Blend. Not low everywhere ([F6], pre-patch): Colorado (pooled), said 0.50–1.00" at L3–L7, got 0.10–0.30"
(n=34–82), post-patch 0.30–0.45". **The split resolves the old suspected error 4** (two Blends in one column).

### Against the two-season findings above, where they overlap
- **Agree.** Dry days at Alta (under 0.10", L1–L2: 75th percentile 0.00–0.05" there, 0.01–0.05" here, n=262–269). Alta,
  L3–L6, "a storm is likely, not an amount" (0.50–1.00": medians 0.45–0.78", 25th percentiles 0.08–0.41" there, n=20–22;
  0.45–0.84", 0.19–0.49" here, n=53–71). Jackson's gauges, pooled in both (0.50–1.00" at L1: 0.40" there, 0.50" here, n=91).
- **Partly disagree: "moderate numbers land at or under what they say"** (Alta, 0.25–0.50", L1–L2: 0.20–0.29" there,
  n=20–25, 2024–25). Here it holds at the gauges (0.35" against a 0.36–0.37" mean forecast, n=54–58); the stake is over
  by +0.03" to +0.08" (0.39–0.45", n=55–57), inside either spread, and 2024–25 is in both. It fails at the stake one bin
  up: 0.50–1.00" days ran +0.16" and +0.23" over the mean forecast (n=50, 57; mine).
- **Partly disagree: Colorado at L1, pooled in both** (0.50–1.00": 0.60", 0.70" there, n=33, 28; 0.50" here, n=127).
  **Disagree: Phillips Bench, a mismatched gauge** (L1, n=152: 0.23" in [S] against 0.17", 0.15" observed; 0.18", 0.19" in
  [S6]; two-season proposal 6).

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
   0.00–0.24" up to 1.41–1.46" (n=53–71). "A likely storm" is weaker in the pooled Jackson and Colorado figures (25th percentile
   0.10–0.30", n=51–99; well-paired and mismatched gauges together, untested per gauge: the per-gauge tables stop at
   lead 2). 2025–26: too thin to tell at Alta (n=15–19).
4. **`sites/alta-snowbird.md`, candidate `observed` note: stake and SNOTEL differ.** [S6]: Collins above Snowbird SNOTEL
   in all six seasons (0.19–0.37" a day against 0.15–0.31", n=151–153); 2025–26 does not contradict.
5. **Cannot be tested, do not cite this page:** "Cold NW flow, Little Cottonwood" and `decide.md`'s "beats the blend"
   (no flow bins; pooled, the stake's cells under 1.00" lean its way, its 1.00"+ cells and every gauge row do not); the
   Teton cards (nothing at resort height); any card on flow, temperature, another model, an ensemble or snow.

## The daily range test (question 2)
Dec 15 2026: `blend_score.py score … --reviewed` at main d413b2d; output: `research-data`, `blend/score/results/q2_range.md`
(96a3ccf). L1 is the 06z run of the day before; a wet day has a forecast median of 0.10" or more. **Read as fixed beforehand
(`research/PLAN.md`): v4.1 and v4.2 each answer, a reading counts only if both show it; 2025–26 (v4.3) is the check.**
**Rerun Dec 16 at main cff0a64 with the gauge-step column (`research-data` aaa5716; every reported cell unchanged). Each
range verdict below now says whether it survives the column, by the rule fixed before the run (`research/PLAN.md`,
"Gauge-step column"). A pair "surely–possibly" is the share outside whatever the true water was within the gauge's 0.1"
step, and the share that could be outside: bounds, not estimates. A tail over 10% counts only at its surely share, a
clean tail only at its possibly share; otherwise it "depends on the gauge step": neither a finding nor a clean bill.
"The same test" for a tail over 10% is this page's chance test on the printed counts (exact binomial, 1 in 40, days as
independent; mine); "within 10%" is read from the possibly count itself, as the rule says. In short: no gauge tail over
10% survives and no stepped gauge gets a clean bill: at the Alta gauges, pooled, no statistically significant excess is
detected even at the possibly share, but whether their tails stay within 10% depends on the gauge step (reworded Dec 17
after review; was "clean bill"); the stake has no column and stands as it was.**
### What this means for Aybars ([Q2w]: the wet-day table, which decides width; v4.1 and v4.2 unless marked; "mine": my arithmetic)
- **The test.** The Blend gives each day's water a 10th and a 90th percentile: its claim that 80% of such days land
  between them. This counts how often they did. **Today's Blend (v5.x) is newer than every column, and this is the
  Blend's percentile product, not the ensemble envelope the briefs build their ranges from**: no brief is measured.
- **Alta: about 80% inside; the stake's misses lean high.** Stake: inside on 76–89% of wet-forecast days; above the 90th
  on 13–19% at L1–L4 (the claim: 10% at most), below the 10th on 0–8% (n=53–95). Not a finding: v4.2 alone is within
  chance; 2025–26 has 13% at L3, 6–9% elsewhere (n=45–47). SNOTEL gauges: inside 82–93%, no tail past chance (n=52–100).
  **Gauge-step column:** the stake has none (read to 0.01"). The pooled gauges: no statistically significant excess detected, the
  possibly shares (v4.1, v4.2: below 1–17%, above 9–16%) being past chance in no cell of v4.1, v4.2 or 2025–26 (nearest: 15 of 91
  above at L3, P 0.036; 9 of 44 below at L1 in 2025–26, P 0.028; mine). That is "not shown over 10%", not "shown
  within 10%", and not a clean bill: the possibly count is over a tenth of n in 13 of the 20 v4.1 and v4.2 cells
  (mine), so whether those tails stay within 10% depends on the gauge step.
- **Colorado and Jackson gauges, pooled, a day out: the pool's low end failed as counted, and under the gauge-step
  column that depends on the gauge step: neither a finding nor a clean bill (reworded Dec 16; was "the pool's low end
  failed"). It carries to no well-paired gauge either ("Per gauge"): the two in Colorado and Grand Targhee each depend
  on the gauge step (Table 9); Jackson Hole has no well-paired gauge.** Under the 10th percentile on 21–28% of wet-forecast
  days at L1 in Colorado (n=244–420) and 21% at Jackson (n=112–185), inside 63–69%, not 80%: past chance in both
  versions under both tests below. **L2 (17–26%, 15–23%) and Colorado's L3 (18–19%) pass only if days are independent;
  counting each day once they do not pass in both versions.** 2025–26: Colorado agrees (26% at L1, n=183); Jackson's 14% (n=78) fits 10% and
  21% alike (mine). It fades with lead: 3–10% below by L5, the 10th percentile zero on 39–59% of days.
  **Gauge-step column, L1 (v4.1, v4.2):** surely under the 10th percentile on 17 of 420 and 8 of 244 site-days in
  Colorado (4%, 3%) and 11 of 185 and 5 of 112 at Jackson (6%, 4%); possibly on 50%, 36% and 41%, 38%. The surely share
  shows no tail over 10%; the possibly share shows none within it. The same at L2 and Colorado's L3 (surely 2–4%) and
  in 2025–26 (Colorado, 7 of 183). The fade with lead shows in all three counts; "3–10% by L5" itself depends on the
  step (possibly 12–23%).
- **How wide, then?** It counts misses, not sizes: which end failed and how often, never the inches to add. This product
  shows no established need to widen at Alta; the pooled Colorado and Jackson figures, as counted, needed a lower bottom
  a day out, which depends on the gauge step and is established at no well-paired gauge ("Per gauge"); the top there is
  no finding (above 6–10% in v4.1, 11–15% in v4.2: they disagree; nor are 2025–26's two bold
  Jackson cells, one season), and with the step no clean bill either (L1–L2: surely above 4–9%, possibly 15–24%).
  **Against what the project
  expects:** no sign a range must widen at both ends; Jackson's pooled gauges missed low more than high (L1–L2: 15–23%,
  9–15%). Both depend on the gauge step: surely low 3–6%, surely high 4–7%, so which end missed more is not resolved.
- **Reading a tail (the output's header; the chance bounds are mine).** Each 10% tail is a ceiling: ties count as inside
  and a zero 10th percentile removes the lower tail, so inside over 80% does not show a range too wide. "Inside under 80%"
  says a tail ran over 10% in that sample: not which end, how much water, or beyond chance. Exact binomial, a tail truly
  at 10% shows this in under 1 cell in 40: 20% at n=50, 17% at n=100, 15% at n=200, 13% at n=400. Days are correlated, so
  real bounds are wider: counting each day once (bounds at n/5, n/2: 17–20%), only L1 at both pooled gauge groups stays past in both
  (as counted; at its surely share no pooled gauge cell is past chance at any lead, days independent or not).
- **Limits.** Percentile product only; **no column is today's Blend**; a column is a set of winters as well as a version
  (v4.0's three are history, unused). Leads 1 to 5; single days of water. Period matched within 6 h: gauges 2 h early at
  L1–L2, 4 h late at L3–L5; stake 1 h late (the output's offsets). Gauges are not resort stakes; **Jackson has nothing
  at resort height.** Days in a storm, sites in a region and the five leads share weather: n overstates the evidence.
  **Gauges read in 0.1" steps and most low misses are days they read zero; the independent review of PR 22 recounted
  L1 where the 10th percentile is at least 0.10" (Colorado 30%, 21%; Jackson 23%, 23%) and allowing ±0.1" (29%, 20%;
  23%, 21%): by those counts the result stood for the pools (its counts, not the scorer's; its ±0.1" figure weights
  the interval, an estimate on those days, where the scorer's column is a bound on all of them and the fixed rule reads
  the bound: by it the pools' low end depends on the gauge step, above); it carries to no one gauge: the same
  check gauge by gauge is in "Per gauge", Table 8. Not tested: wind undercatch at the gauges, which
  would look the same as a Blend that runs high.**
### Table 4 [Q2w]. Cell, top to bottom: v4.1, v4.2, 2025–26; each "n: inside/below/above" in %. Bold: a tail at or past chance (mine). None thin. "Pooled": well-paired and mismatched gauges together ("Per gauge"). Bold marks the reported share: no bold gauge cell is past chance at its surely share (`q2_range.md`); the stake row has no step column
| Observed at (period end minus day end) | L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|
| Collins stake (+1 h) | 95: 81/3/16<br>53: 79/8/13<br>47: 85/6/9 | 94: 81/1/**18**<br>58: 76/5/19<br>47: 87/6/6 | 91: 81/1/**18**<br>62: 79/3/18<br>46: 80/7/13 | 89: 84/1/15<br>55: 85/2/13<br>45: 84/7/9 | 86: 86/0/14<br>56: 89/0/11<br>45: 87/4/9 |
| Utah, 2 gauges (−2 h at L1–L2, +4 h at L3–L5) | 100: 83/7/10<br>53: 89/4/8<br>44: 80/11/9 | 97: 86/4/10<br>52: 87/6/8<br>46: 85/9/7 | 91: 86/3/11<br>62: 82/5/13<br>46: 87/4/9 | 89: 87/1/12<br>55: 84/4/13<br>45: 87/2/11 | 86: 93/0/7<br>56: 89/0/11<br>45: 82/2/16 |
| Jackson, 2 gauges (as Utah; pooled) | 185: 69/**21**/10<br>112: 63/**21**/15<br>78: 74/14/12 | 182: 75/**15**/9<br>111: 62/**23**/14<br>79: 72/14/14 | 177: 79/14/7<br>114: 73/12/15<br>78: 67/14/**19** | 175: 83/10/7<br>117: 79/9/11<br>75: 67/**19**/15 | 169: 91/3/6<br>107: 81/7/12<br>80: 76/12/11 |
| Colorado, 5 sites (as Utah; pooled) | 420: 64/**28**/8<br>244: 66/**21**/14<br>183: 62/**26**/12 | 389: 65/**26**/9<br>231: 71/**17**/12<br>173: 72/**17**/10 | 376: 74/**19**/7<br>233: 71/**18**/11<br>167: 75/13/12 | 372: 77/**15**/8<br>241: 77/12/11<br>161: 75/12/13 | 358: 83/10/7<br>214: 79/7/13<br>146: 80/10/10 |
### Proposals from the range test (nothing edited). Ladder: 20+ site-days, a held-out season that does not contradict
1. **`IMPROVE.md` stopgap ("a quarter past each family's end"): neither supported nor refuted; the test cannot speak to
   the ensemble envelope at all** (another product; misses, not distances). Reword the item to stop waiting on it. What
   would settle it: the ensemble runs kept on `runs-<season>` scored against outcomes, and the live scorecard's ranges.
2. **Withdrawn Dec 16: the well-paired gauges do not support it ("Per gauge"); Aybars withdrew the Colorado note
   (`DECISIONS.md`), and the Jackson half rested on a pool with a mismatched gauge. The gauge-step column agrees: both
   pools' low end depends on the gauge step.** As proposed, from the pooled
   gauges: a brief's low end at Colorado and Jackson gauges, a day out: candidate note, `working` at
   most: "the Blend's 10th percentile is not a floor" (for quoted Blend percentiles; not an ensemble-built range).
   [Q2w] L1 below: 28%, 21%
   (Colorado, n=420, 244); 21%, 21% (Jackson, n=185, 112). 2025–26: Colorado agrees (26%, n=183); Jackson unclear (14%, n=78).
3. **Alta: nothing to change** (stake inside 76–89%, n=53–95; 2025–26 agrees: 80–87%, n=45–47; the pooled gauges
   show no statistically significant excess under the gauge-step column; whether their tails stay within 10% depends
   on the gauge step, so no finding and no clean bill). **Do not cite this page**
   for an envelope, a snow or storm-total range, "Cold NW flow" (a lean within chance) or the Teton cards (gauges only).
## Per gauge (questions 1 and 2)
Dec 16 2026: `blend_score.py score … --reviewed` at main f90f80c; `research-data`, `blend/score/results/per_gauge.md` (da50d95).
Rerun Dec 16 at main cff0a64 with the gauge-step column (aaa5716; reported cells unchanged): Table 9, read by the rule in the range section's opening.
- **What this means for Aybars: these are gauges.** A chase is judged on the resort's official snowfall, and a gauge even one grid
  cell from a resort is not that resort. Today's Blend (v5.x) is newer than every column. Nothing here is a resort's number. **The
  low misses at the two Colorado gauges are mostly a little snow forecast and none measured at the gauge, not a storm coming in far
  under its range:** of 84 misses, 54 are a 0.0" reading against a low end under 0.10"; 12 fall short by 0.10" or more (Table 8).
- **Loveland Basin gauge (A-Basin's point): no finding; the first version's "no floor" is withdrawn after PR 27's review.** Said
  0.25–0.50" a day out: median 0.25" (n=46); 0.50"+: too few (n=17). Under the low end (10th percentile) on 35%, 26% and, in
  2025–26, 36% of wet-forecast days: passes the range rule as counted. But 20, 8 and 8 of those 28, 12 and 13 misses lie under a low
  end its 0.1" steps cannot resolve; the days it can resolve number 14, 8 and 11; and under the 5 km cut v4.2 does not pass.
  Scorer's gauge-step column: surely under on 3 of 81, 2 of 46 and 3 of 36, possibly on 53, 18 and 22: depends on the gauge step.
- **Berthoud Summit gauge (Winter Park's point): no finding.** Said 0.25–0.50": 0.40" (n=47); said 0.50–1.00": 0.60" (n=21):
  mid-range, not the top. Under the low end on 13%, 18% and 26%: neither version passes. Gauge-step column: surely 0 of 92,
  2 of 51, 2 of 38; possibly 38, 16, 18: not shown over 10%, not shown within it (depends on the gauge step). What separates the two gauges is zero
  readings: Loveland Basin read 0.0" on 26%, 24%, 31% of wet-forecast days, Berthoud on 12%, 14%, 16%.
- **Grand Targhee gauge: passed the range rule as counted; under the gauge-step column it depends on the gauge step (reworded
  Dec 16; was "passes the range rule, with limits").** Said 0.50–1.00": 0.40" (n=46). Under the low end on 29%, 25%;
  2025–26's 19% (n=31) does not contradict. Surely under on 9 of 93 and 4 of 57 (10%, 7%; P 0.59, 0.83, mine), possibly on 40 and
  23 (43%, 40%). Limits as before: the 2.5 km cut alone, not testable under either neighbouring cut; one gauge, not Jackson Hole.
  **Alta's three:** 0.90", 0.70", 0.60" on 0.50–1.00"; no tail past chance as counted. The stake has no step column and stands.
  At lead 1 Atwater's high tail and Snowbird's low tail depend on the gauge step (possibly past chance in both versions); at Atwater's
  low and Snowbird's high no statistically significant excess is detected in v4.1 and v4.2 (2025–26: Atwater's is past chance,
  possibly 11 of 44), but the possibly counts are over a tenth of n (12 of 100, 8 of 53; 12 of 100, 6 of 53), so whether they
  stay within 10% depends on the gauge step too (Table 9).
### Table 5 (the bullets' "low end" numbers): `per_gauge.md`, wet-day range test, co-located gauges. Cell "n: inside/below/above" in %; below = under the Blend's 10th percentile. P (mine): exact binomial chance of that many low misses or more if the tail were truly 10%, days taken as independent (they are not; counts = n × the printed %). Bold: P under 1 in 40
| Gauge (km to its forecast point; label; the site `pipeline/obs.json` pairs it with) | Lead 1: v4.1 | v4.2 | 2025–26, the check | P, low tail (mine) | Lead 2, below % (n), same order | Range rule, then the three cuts (2.5 km was not set blind) |
|---|---|---|---|---|---|---|
| Alta-Collins stake (0.06; same cell; Alta/Snowbird) | 95: 81/3/16 | 53: 79/8/13 | 47: 85/6/9 | high tail instead: 0.050, 0.28, 0.70 | 1, 5, 6 (94, 58, 47) | nothing past chance. Same cell (the stake alone) and 2.5 km (all three): the same; none added within 5 km: not testable there |
| Loveland Basin (0.13; same cell; A-Basin) | 81: 62/**35**/4 | 46: 70/**26**/4 | 36: 64/**36**/0 | <0.0001, 0.0015, <0.0001; v4.2 at half the n: 0.023 | 29, 23, 25 (72, 43, 36) | passes on this count. Same cell: this gauge alone. 2.5 km: one Colorado gauge of two (next row). 5 km: **does not hold**, v4.2 fails at Grizzly Peak (Table 7). Withdrawn on the step check (Table 8). Gauge-step column: depends on the gauge step under all three cuts (Table 9) |
| Berthoud Summit (1.36; co-located, 0.03 of a cell past its point's cell edge, mine; Winter Park) | 92: 82/13/5 | 51: 73/18/10 | 38: 71/**26**/3 | 0.21, 0.064, 0.0034; v4.2 and 2025–26 also fit Loveland Basin's rates (0.11, 0.14) | 12, 12, 15 (80, 49, 39) | does not pass (neither version past chance). No same-cell gauge, none added within 5 km: not testable under either. Suspected error, unused by the rule: in 2021–22 (a v4.0 history column) its daily water follows Loveland Basin's of the day before at 0.55, against 0.06–0.29 in the other five seasons (recount, both codes): a one-day timing slip in part of the record |
| Atwater (1.64; co-located; Alta/Snowbird) | 100: 80/7/13 | 53: 85/4/11 | 44: 80/14/7 | no tail under 0.19 | 5, 6, 11 (97, 52, 46) | as the stake, as counted. Gauge-step column: the high tail depends on the gauge step; the low tail: no statistically significant excess detected in v4.1 and v4.2 (2025–26 is past chance), within 10% depends on the gauge step (Table 9) |
| Snowbird (1.90; co-located; Alta/Snowbird) | 100: 87/8/5 | 53: 87/11/2 | 44: 84/9/7 | no tail under 0.19 | 9, 10, 9 (97, 52, 46) | as the stake, as counted. Gauge-step column: the low tail depends on the gauge step; the high tail: no statistically significant excess detected, within 10% depends on the gauge step (Table 9) |
| Grand Targhee (2.44; co-located; Grand Targhee) | 93: 62/**29**/9 | 57: 60/**25**/16 | 31: 68/19/13 | <0.0001, 0.0012, 0.083; v4.2 at half the n: 0.018 | 22, 27, 18 (91, 55, 33) | passed as counted (both versions; 2025–26 does not contradict). Gauge-step column: **depends on the gauge step** (Table 9). 2.5 km cut only; no same-cell gauge, none added within 5 km: not testable under either |
### Table 6 (the bullets' "said" numbers): `per_gauge.md`, observed water given the forecast, lead 1, co-located gauges, post-patch column. Cell "mean forecast: median [25th, 75th] n"; bins with 20+ days. In 2025–26 every cell from 0.25" up is thin or empty at all six (n=0–17): by the ladder, description only. Last column: `q1_blend.md`, by site, lead 1, all days, its "err mean" (n=151–153 a season; Targhee 94 in 2025–26): the two Colorado gauges sit on opposite sides of the Blend, which the pooled tables hid
| Gauge | Blend said 0.10–0.25 | 0.25–0.50 | 0.50–1.00 | 1.00 or more | 2025–26, said 0.10–0.25 | Blend minus gauge, mean a day, each of six seasons |
|---|---|---|---|---|---|---|
| Alta-Collins stake | 0.16: 0.21 [0.10, 0.34] n=50 | 0.37: 0.45 [0.30, 0.68] n=57 | 0.74: 0.90 [0.60, 1.18] n=50 | 1.45: 1.40 [1.01, 1.82] n=37 | thin (n=12) | −0.013 to −0.072 |
| Loveland Basin | 0.16: 0.10 [0.00, 0.20] n=74 | 0.34: 0.25 [0.10, 0.40] n=46 | thin (n=17) | none | 0.16: 0.10 [0.00, 0.20] n=24: inside the post-patch 25th–75th | +0.012 to +0.022 in five seasons, −0.001 in 2024–25 |
| Berthoud Summit | 0.16: 0.20 [0.10, 0.30] n=73 | 0.34: 0.40 [0.10, 0.50] n=47 | 0.67: 0.60 [0.40, 1.00] n=21 | none | 0.16: 0.10 [0.10, 0.30] n=28: inside it, on its lower edge | −0.023 to −0.049 in all six |
| Atwater (four seasons) | 0.17: 0.15 [0.00, 0.40] n=44 | 0.37: 0.40 [0.20, 0.60] n=58 | 0.70: 0.70 [0.40, 0.90] n=52 | 1.50: 1.20 [0.90, 1.50] n=41 | thin (n=10) | −0.018 to +0.017 |
| Snowbird | 0.17: 0.10 [0.00, 0.30] n=44 | 0.37: 0.30 [0.20, 0.50] n=58 | 0.70: 0.60 [0.38, 0.80] n=52 | 1.50: 1.00 [0.80, 1.30] n=41 | thin (n=10) | −0.018 to +0.032 |
| Grand Targhee | 0.17: 0.10 [0.00, 0.20] n=76 | 0.37: 0.20 [0.10, 0.40] n=70 | 0.67: 0.40 [0.20, 0.60] n=46 | thin (n=4) | thin (n=13) | −0.007 to +0.025 |
### Table 7: `per_gauge.md`, the two mismatched gauges within 5 km, for the wider cut only and for no finding (wet-day range test, as Table 5)
| Gauge (km; shares the forecast point of) | v4.1 | v4.2 | 2025–26 | P, low tail (mine) | Wider cut |
|---|---|---|---|---|---|
| Grizzly Peak (4.20; Loveland Basin) | 81: 48/**47**/5 | 46: 63/20/17 | 36: 50/**47**/3 | <0.0001, 0.036, <0.0001 | v4.2 does not pass (short of 1 in 40), so Loveland Basin's reading does not hold with this gauge added. Step check (recount, as Table 8): 28, 7, 10 of its 38, 9, 17 misses are below the step, leaving 12%, 4%, 19% |
| Copper Mountain (4.56; no co-located gauge) | 78: 59/**37**/4 | 46: 57/**39**/4 | 30: 53/**43**/3 | all <0.0001 | passes on this count; no co-located finding for it to test. Step check (recount, as Table 8): 19, 12, 10 of its 29, 18, 13 misses are below the step, leaving 13%, 13%, 10% |
### Table 8: the gauge-step check, lead 1, wet-forecast days; v4.1, v4.2, 2025–26. **A recount outside the scorer** (the author's code and the PR 27 reviewer's, written independently, agree on every figure both computed; Grand Targhee's "below the step", "n kept" and large-miss cells and Berthoud's "n kept" are the author's alone): a reason to withdraw, not a finding. Every SNOTEL daily value in the data is a whole 0.1" step. "Below the step": a low miss on a day whose 10th percentile is under 0.10" (each is a 0.0" reading). "Resolvable days": 10th percentile at least 0.10". On the below-the-step days at the two Colorado gauges the forecast median was 0.14–0.17" of water and the 10th percentile 0.01–0.03" (medians of each cell). P as Table 5
| Gauge | Low misses (Tables 5, 7) | Below the step | Rate without them, n kept (P) | Resolvable days: misses of n (P) | Misses short by 0.10" or more | 0.0" readings, share of wet-forecast days |
|---|---|---|---|---|---|---|
| Loveland Basin | 28, 12, 13 | 20, 8, 8 | 10%, 9%, 14% (0.57, 0.69, 0.29) | 8 of 14, 4 of 8, 5 of 11: all thin | 3, 2, 3 | 26%, 24%, 31% |
| Berthoud Summit | 12, 9, 10 | 10, 3, 5 | 2%, 12%, 13% (1.00, 0.40, 0.33) | 2 of 18, 6 of 18, 5 of 12: all thin | 0, 2, 2 | 12%, 14%, 16% |
| Grand Targhee | 27, 14, 6 | 13, 4, 1 | 15%, 18%, 16% (0.08, 0.05, 0.19) | 14 of 36, 10 of 33 (<0.0001, 0.0011); 5 of 14: thin | 9, 5, 3 | 17%, 12%, 13% |
- **Reading Table 8.** Colorado: at chance with unresolvable days counted as inside (the least the rate can be only if
  non-zero readings are exact; if the gauge truncates, some of the remaining misses are step effects too), thin without them
  (the two gauges summed, mine, grouped after the fact: 10 of 32, 10 of 26, 10 of 23): no finding, and the low end not cleared
  either. Targhee: 15%, 18% the first way (short of 1 in 40); 39%, 30% on 33+ days the second. What is left in Colorado is a
  difference in zero readings; with Table 6's last column it fits light days Loveland Basin's gauge misses, or a wet Blend there.
### Table 9: the scorer's gauge-step column (`per_gauge.md`, aaa5716), lead 1, wet-forecast days. Cell: surely–possibly outside, of n; v4.1, v4.2, 2025–26. P (mine) as Table 5, on these counts. It replaces neither recount in Table 8 (`research/PLAN.md`): it bounds each rate on the cell's own days. The stake has no column
| Gauge | Under the 10th percentile | Over the 90th | Verdict by the fixed rule, with the cuts |
|---|---|---|---|
| Loveland Basin | 3–53 of 81, 2–18 of 46, 3–22 of 36 | 1–5, 2–7, 0–1 | low tail (35%, 26% as counted): surely 4%, 4% (P 0.99, 0.95): **depends on the gauge step**. Same cell: this gauge, the same. 2.5 km: so does Berthoud. 5 km: so do Grizzly Peak (6–55 of 81, 2–20 of 46, 2–23 of 36) and Copper (4–47 of 78, 2–23 of 46, 1–17 of 30) |
| Berthoud Summit | 0–38 of 92, 2–16 of 51, 2–18 of 38 | 2–10, 2–10, 1–1 | low tail (no reading before): not over 10% at the surely share, not within it at the possibly share (41%, 31%): **depends on the gauge step**. No same-cell gauge, none added within 5 km: not testable under either |
| Atwater | 2–12 of 100, 1–8 of 53, 1–11 of 44 | 11–21, 4–11, 3–4 | "no tail past chance": the high tail **depends on the gauge step** (possibly 21 of 100, 11 of 53; P 0.0008, 0.015). The low tail: no statistically significant excess detected in either version (P 0.30, 0.16; 2025–26 is past chance: 11 of 44, P 0.003), but possibly 12 of 100 and 8 of 53 are over a tenth, so within 10% depends on the gauge step |
| Snowbird | 3–19 of 100, 2–14 of 53, 2–9 of 44 | 3–12, 1–6, 3–4 | "no tail past chance": the low tail **depends on the gauge step** (possibly 19 of 100, 14 of 53; P 0.005, 0.0005). The high tail: no statistically significant excess detected (P 0.30, 0.44; 2025–26: 4 of 44), but possibly 12 of 100 and 6 of 53 are over a tenth, so within 10% depends on the gauge step |
| Grand Targhee | 9–40 of 93, 4–23 of 57, 3–14 of 31 | 4–14, 6–12, 1–5 | low tail (29%, 25% as counted; "passes"): surely 10%, 7% (9 of 93 is under a tenth; P 0.59, 0.83): **depends on the gauge step**. 2.5 km cut only: not testable under the other two |
- **Reading Table 9.** No tail over 10% survives at any gauge within 5 km, and no Colorado or Targhee low end is cleared: at
  Loveland Basin, Berthoud Summit and Grand Targhee it is neither a finding nor a clean bill. The surely counts match Table 8's "short by 0.10" or
  more" (3, 2, 3; 0, 2, 2; 9, 5, 3) but for one Targhee day in v4.2 (most likely short by exactly 0.10", a tie, which counts as
  inside; not checked). **Against reading it as a
  clean bill:** the bounds are worst cases, not equally likely: a day is "possibly inside" if 0.1" more water than the gauge
  showed would reach the low end, and Table 8's Targhee recount on resolvable days (14 of 36, 10 of 33) still stands beside it.
  **Against reading it as a finding:** by the rule set before the run, a reading counts only at the surely share, and that is
  0–10% here. One gauge is one place; none is a resort; days share storms.
- **No well-paired gauge** (km to its forecast point; none to a resort is printed): Copper (4.56), Steamboat (10.21), Aspen/Snowmass
  (22.26, 30.89), Jackson Hole (8.90). There, and for any resort's number, the yardstick is the resorts' own snow history (PLAN §6).
- **Against the pooled statements.** *Range, low end at "Colorado and Jackson gauges":* at no co-located Colorado gauge once the
  step is allowed for; at Targhee as counted, where it now depends on the gauge step too (Table 9); the rest is mismatched. Its "the result stands" is the PR 22 review's step check of
  the pool, never run per gauge or on co-located gauges alone (at most 32, recount, of its 132 v4.1 site-days): it carries to no
  gauge. *Top end; Alta:* agree. *Colorado 0.50–1.00":* 73 of 127 site-days are Tower's and the Snowmass proxies'. *"35 of 35":* per
  gauge, testable only at 0.10–0.25", where both Colorado gauges land inside (Table 6). *Quick look:* same counts.
- **Reworded Dec 16, as listed (committed directly with the coordinator's own check; Aybars: no PR).** Here: every "Colorado" or "Jackson" bullet, row and proposal above;
  the range Limits line "the
  result stands" (the pool, not a gauge); range proposal 2 (withdraw); two-season proposals 1, 6 and six-season 3.
  `playbook/model-trust.md`: the "Against" line of "Global models at any mountain site"; the lead-time table's "weaker at the
  Jackson and Colorado gauges". `IMPROVE.md`, range item: "at the Colorado and Jackson gauges the day-before low end failed".
- **Proposals.** (1) **The evidence does not support the Colorado note Aybars approved as "working at most"** at either well-paired
  gauge. No card; Aybars withdrew the approval Dec 16 (`DECISIONS.md`). (2) **A gauge-step column in the scorer's range tables,** per gauge and
  for co-located gauges: a low miss counts only where the gauge can resolve the 10th percentile. It would test the pooled
  statement. Its results have been seen and Table 8's two treatments differ, so its definition needs review first. Built with a
  different definition (bounds on every day, not a subset: PR 36) and run Dec 16: Table 9 and the range section. **For Aybars,
  nothing applied:** (3) **No card and no playbook change follows.** After the column this page supports no statement, either
  way, about the low end of the Blend's range at any Colorado or Teton gauge; the pooled Alta gauges and the stake are as before. Wording
  that still leans on it: `IMPROVE.md`'s range item ("the day-before low end failed") should add "as counted; depends on the
  gauge step". (4) **The gauges cannot settle a wet-day tail by this rule:** the ±0.10" interval is wider than the typical low
  end tested (median 10th percentile 0.05–0.07" on wet days at L1–L2 in Colorado and at Jackson, the PR 22 review's count), so
  the bounds sit far apart (surely 0–11%, possibly 3–65% across the co-located cells at lead 1). What could: the resorts' own snow history
  (PLAN §6), a gauge read finer than 0.1", or a weighted treatment of the step (as PR 22's review used), written and reviewed
  before it is run. His call whether any is worth building.
