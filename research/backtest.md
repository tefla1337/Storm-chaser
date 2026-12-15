# Backtest findings: bias (question 1) and snow-to-water ratio (question 3)

Second draft, Dec 15 2026, for review: `pipeline/backtest_score.py score … --reviewed` rerun at main 9ab6d0a (PRs 14,
15). Tables: `research-data`, `backtest/results/` (42d7136). The playbook is unchanged. Questions 2 and 4 are not here.
**Reading it.** Water in inches; a cell is "median [25th, 75th percentile] n"; under 20 site-days is "thin", not a
finding. **[F]** observed water given the forecast: days picked by what the model said, pooled by region (what a brief
needs). **[S]** by site, all days. **[W]** by site, days picked by what fell (any forecast reads low there: secondary).
**[D]**, **[T]** by 700 hPa flow direction and temperature (seasons pooled, descriptive). **[R]** the ratio. **Lead:**
L1 is the number about two days before each hour of the day (a 6 am scan the day before, from runs up to a day staler
than live), L2 three days, to L6 at a week; "1 to 2 days" is L1–L2, "3 to 6 days" L3–L6. "Before 2025–26" is 2024–25 for
the Blend, late January 2024 to April 2025 for the others.

## What this means for Aybars
- **Overall.** The Blend's water is not a low number waiting for a fixed correction: its dry days are dry and its
  moderate days land at or under what it says. At 3 to 6 days a Blend 0.50–1.00" day reached half an inch about half the
  time at Alta and mostly less often elsewhere. For 0.50"+ at Alta at 1 to 2 days there are too few days to say
  anything.
- **Alta/Snowbird, the Blend [F].** *1 to 2 days:* said under 0.10", nothing or a trace fell three days in four (75th
  percentile 0.00–0.05", n=87–107); said 0.25–0.50", the median day gave 0.20–0.29" at the gauges and the Collins stake
  (quartiles 0.10–0.61", n=20–25, 2024–25 only); **said 0.50" or more: 6–19 days a cell, no finding.** *3 to 6 days:*
  the six 0.50–1.00" cells with 20 days have medians 0.45–0.78" and 25th percentiles 0.08–0.41" (n=20–22): "a storm is
  likely", not an amount.
- **Alta/Snowbird, raw global models, 1 to 2 days [F]** (Table 2; GFS is refused past that). IFS 0.25 is too dry to
  quote: said 0.25–0.50", got a median 0.85" at the gauges and 0.90" at Collins (n=24, L1). GFS or GEM said 0.50–1.00":
  Collins got 0.96–1.18" (n=21–27), the gauges 0.70–0.80" at L1 and 0.40–0.50" at L2 (n=22–26), a swing smaller than the
  spread inside each cell. The two cannot be ranked. 2025–26: all thin.
- **Jackson: nothing here measures the resort.** The gauges are Phillips Bench on Teton Pass (8,170 ft) and the Grand
  Targhee SNOTEL, pooled. Blend said 0.50–1.00": a median 0.40" at L1 in both seasons (n=40, 31), 0.20–0.50" at L3–L6
  (n=24–36) [F]. The Blend's point averages 0.23" a day against 0.17" and 0.15" at Phillips Bench (L1, n=152, [S]): a
  pass gauge is a poor yardstick. Not evidence that the Blend runs high at Rendezvous Bowl, nor low.
- **Colorado, five sites pooled [F].** *1 to 2 days:* a Blend 0.50–1.00" gave a median 0.60" and 0.70" at L1 (n=33, 28),
  0.50" and 0.55" at L2 (n=31, 22): inside what it said, at the low end by L2. *3 to 6 days:* 0.28–0.40", 75th
  percentile 0.47–0.60" (2024–25, n=22–31; 2025–26 thin): two days in three to three in four at or under the bottom of
  the forecast (65–77% by lead: 20 of 31, 20 of 29, 17 of 22, 20 of 26; my count from the scorer's rows).
  Pooling hides gauges where the Blend holds far less than fell: Tower, 0.19" a day against 0.25", then 0.14" against
  0.20" (n=152, L1, [S]).
- **Cannot say:** a Blend 0.50"+ day at Alta at 1 to 2 days; any forecast of 1.00"+ (at most 10 days a Blend cell); snow
  amounts, any ensemble, a brief's ranges, RRFS, HRRR; any resort stake but Alta's; a fresh day-before run.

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

## 2025–26 (record warm), on its own
The second value in Table 1. In the 35 Blend cells of [F] from 0.10" up with 20+ days in both seasons, the 2025–26
median sits inside the earlier 25th–75th range every time: lower in 16, equal in 10, higher in 9 (my count). A weak
test: the ranges are wide, and **32 of the 35 cells are Jackson and Colorado; Utah has 3** (30 wet days against 45 at
Collins, [W]). Plainly: at the Jackson and Colorado gauges 2024–25 was a fair guide to 2025–26, within wide ranges; at
Alta there is too little to tell, and [R] cannot test the warm season at all.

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
- **Two seasons** (plus early 2024 for three models), one the warm outlier: nothing moves a status. **n overstates the
  evidence:** days in a storm and sites in a region are correlated; 30 site-days may be a handful of storms.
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

## Proposals (nothing edited; for Aybars and the coordinator)
1. **"Global models at any mountain site" (`prior`): supported at Alta, not shown elsewhere.** Table 2; IFS a third of
   Collins's water, three seasons (n=71–152, [S]). Limit: Colorado, Jackson [F] (n=21–51). Add: raw IFS 0.25 is no
   amount at Alta.
2. **"NBM in LCC" (To track): a verdict line,** "holds most of the stake's water over a season; moderate numbers land at
   or under what they say; 0.50"+ at 1 to 2 days untested" ([S] n=152 a season; Table 1).
3. **Lead-time table, "4–6 days: agreement and trend matter more than any number": supported.** Table 1, L3–L6, said
   0.50–1.00": medians 0.20–0.78", 25th percentiles 0.08–0.41" (n=20–36). **No fixed bias adjustment to the Blend is
   justified, and no range adjustment is proposed:** a quartile is not the low end of a brief's range (the 10th
   percentiles of those cells are 0.00–0.10", my count), days are correlated, and a daily cell is not a trip total.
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
   +0.07] (n=33). Needs plot water at the Bowl.
7. **Ratio: a candidate `observed` note for `sites/alta-snowbird.md`** citing the table (cold about 16, cool about 11,
   mild about 8, with quartiles); unchecked on 2025–26. **Not tested:** every other card. **First:** errors 1 and 2.

## What differs from the first draft
- **GFS at L3–L6** was a suspected error; it is a confirmed archive fault and refused. **"Raw global models are low and
  stay low"** holds for IFS 0.25; for GFS and GEM (L1–L2 only now), against the stake only.
- **"Short on wet days" was the Alta headline.** Still true in [W]: at Collins the Blend's median error on days with
  0.25"+ was -0.25" [-0.41, -0.05] (2024–25, n=45) and -0.13" [-0.37, +0.03] (2025–26, n=30) at L1. [F] shows why that
  is no correction: when the Blend named a moderate amount (0.25–0.50", n=20–25), the outcome landed at or under it.
- **"2024–25 understated the Blend's L3–L5 shortfall by a quarter to a half"** was a difference of means (Atwater L3,
  -0.18" then -0.33"). The medians are -0.26" [-0.41, +0.04] (n=42) and -0.30" [-0.54, -0.04] (n=29): withdrawn.
- **The stake and the ratio are no longer provisional;** the ratio medians did not move. **IFS statements at L4–L6 that
  drew on early 2024** (the "fixed terrain bias" line) are withdrawn (error 2).
