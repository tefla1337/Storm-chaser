# Backtest findings: bias (question 1), range (question 2) and snow-to-water ratio (question 3)

Second draft, Dec 15 2026, for review: `pipeline/backtest_score.py score … --reviewed` rerun at main 9ab6d0a (PRs 14,
15). Tables: `research-data`, `backtest/results/` (42d7136). Question 4 (lead time) has its own section, added Dec 16; question 2 has its own section, and the
"Per gauge" section reads questions 1 and 2 per gauge; the short-range section (HRRR, RRFS; PLAN §6) follows it; then the scorecard's slices on the Blend ("Backtest beside the live card", Dec 17); the last section re-reads the range test and question 4 season by season (`ROADMAP.md` §3; Dec 17: changes nothing today). **The six-season section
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
needs). **[S]** by site, all days. **[W]** by site, days picked by what fell (picking days by what fell can make a forecast look low there: secondary).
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

## What looked wrong (the two suspected archive faults checked Dec 16 2026; tables not yet re-run)
1. **GEM at Grand Targhee: the model's own behaviour in December 2026, not a fetch fault; earlier seasons show the
   same pattern, cause not checked.** Forecast mean 0.23–0.47" a day against
   0.15–0.18" observed, three seasons, every lead (n=81–152, [S]); GEM's Jackson Hole point 0.10–0.16". The archive
   reads Open-Meteo's nearest 0.15° GEM cell (43.80, -111.00; GEM terrain 2,420 m). In ECCC's own output (GeoMet WMS
   `GetFeatureInfo`, layer `GDPS_15km_Precip-Accum`), that cell holds about three times its neighbours: run Dec 15
   12z to Dec 18 00z, 19.7 mm against 6.0–6.6 mm in the cells east, west and at Jackson Hole; run Dec 16 00z, 2.4
   against 0.1–1.0 mm. Open-Meteo's Single Runs API (`models=gem_global`, run 2026-12-15T00) matches ECCC to 0.2 mm
   at Targhee, Jackson Hole, Alta and Storm Peak. The raw archive gives Targhee about twice Jackson Hole in every
   season and every `previous_dayK` column (5.4–9.1 against 2.6–3.9 mm a day): the pattern persists, which fixed
   terrain would give, but that is description, not a checked cause. Limit: ECCC serves the last two days only, so
   the cause is checked for GEM as it runs in December 2026, not for the 2024–26 versions. GEM's Targhee point is one wet cell, not a site forecast; its Jackson rows in [F] stay
   unused.
2. **IFS 0.25, early 2024, L4–L6: an archive fault, now dropped by the scorer.** The [S] forecast mean at Alta stepped
   from 0.10–0.12" a day at L1–L3 to 0.17–0.18" at L5–L6 (n=66–71). Against ECMWF's own open data (AWS bucket
   `ecmwf-forecasts`, `<date>/<hh>z/0p25/oper/`, from Feb 29 2024 `<date>/<hh>z/ifs/0p25/oper/`; `tp` read by byte
   range from each step's `.index`; nearest 0.25° cell), the 6-hourly steps past 144 h in the archive hold about twice
   the run's water in every wet window checked. Summed over the eight sites, runs Feb 3 00z and Feb 20 00z gave 1.93–2.02 (medians of their wet
   windows 1.99–2.03); Alta's single windows from runs Feb 3 to Feb 26 00z gave 1.97–2.07. 3-hourly steps (to 144 h)
   match (0.96–1.03), and so do the wet runs checked from Feb 26 12z on (Feb 26 12z, Feb 27 00z and 12z, Apr 10 and
   Nov 20 2024: 0.99–1.10). Feb 26 12z is also the first run of the GFS long-lead fault (`ARCHIVE_UNTRUSTED`). The
   reconstruction gate could not see it: its samples are 2026 runs. `backtest_score.ARCHIVE_DROP` now drops every
   hour past 144 h of runs up to Feb 26 00z; runs between those checked are dropped as a precaution, not on a
   measurement. Days lost per site (counted from the `research-data` archive, a52dbdc): on the SNOTEL day, 24 at each
   of L4 (Feb 8–Mar 2), L5 (Feb 9–Mar 3) and L6 (Feb 10–Mar 4); on Alta-Collins's 04:00 day, 24 at L4 (Feb 8–Mar 2),
   23 at L5 (Feb 9–Mar 2) and 23 at L6 (Feb 10–Mar 3). L1–L3 lose none. The early-2024 IFS L4–L6 cells stand
   until the tables are re-run; no statement here used them. Not settled: in one 2025–26 run (Dec 10 2025 00z,
   `previous_day7`, eight sites summed) one 6-h window matched the run the stitching rule names, one a run a day older
   and two no run fetched, so which run feeds a stitched hour in 2025–26 is not confirmed by ECMWF's output (`IMPROVE.md`).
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
   mild about 8, with quartiles); unchecked on 2025–26. **Not tested:** every other card. Errors 1 and 2: checked ("What looked wrong").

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

## Short range: HRRR at the gauges, the Collins stake and the resorts (PLAN §6; first run, Dec 16 2026)
`pipeline/hrrr_score.py` at main 8595dad: `coverage`, then `score --reviewed` with the private resort set. Output: `research-data`
`hrrr-score/` (a52dbdc): `coverage.md`, `results/water.md`, `snow.md`, `paired.md`, `rrfs.md`. Rules: `research/PLAN.md` §6, "Scorer
design", fixed before any result and not changed here; its three defaults stood (Steamboat at the summit stake's height; the five
resorts with no stated report time are description only; Jackson is the resort's headline number).
**Two caveats on the tool:** the scorer's last commit (80e766b, PR 31) has no separate public review on that head (ChatGPT reports
checking its two eligibility fixes by inspection before the merge, after the handoff; nothing was posted or rerun); and HRRR is
taken as "most likely unchanged" since Dec 2 2020 (no release note changes the model or the fields scored; 13 version numbers have
no note: scorer header). **Windows:** *first24* is the 12z run of the morning before the report (in hand about 24 h ahead), *short*
the 00z run about 36 h ahead, *long* the 12z run 48 h ahead. **None is the night-before forecast a day trip is decided on** (18z
runs were not pulled for this first run; they were on Dec 17, and the night-before reading is this section's last subsection). "Before" is 2020–21 to 2024–25; 2025–26 is held out. Snow is HRRR's own snowfall field at one model cell,
up to 3.9 km from the resort's point; every resort statement is given at the rule's cell, then [the nearest cell]. "Mine": my
arithmetic or recount from the published files; everything else is the scorer's.

### What this means for Aybars
- **Nothing here changes a rule card today.** Readings reach the plan's bar in nine series (four are resort snow and share
  storms); the rest, including everything about how much snow HRRR's number is worth at a resort, is description: in nearly
  every cell with a storm in it, 2025–26 holds under 20 days.
- **HRRR's forecast from the morning before was closer than its forecast from two mornings before, at the Colorado resorts and at
  Jackson: a reading, and a small edge.** Over all days it passes at Jackson Hole (the headline number), Arapahoe Basin, Copper and
  the Colorado pool, at both cells (Table 9). **On days either run said 3" or more it does not pass at any one resort**, and for the
  pool it depends on the cell. **At the Collins stake no winner is established** (blocks 83 to 69, P=0.29 [84 to 66, 0.17]; on
  3"+ days 38 to 32 [36 to 35]; that is not a test that the two are equal), and day 1's mean error there is the larger (−1.1" against −0.7"). Size, Colorado pool, 3"+ days:
  day 1 closer on 56% of site-days, median miss 2.1" against 2.5" (n=568). So "better inside 24 h" holds in direction at the
  Colorado resorts and Jackson and is not established at Alta; "much less reliable beyond" is not what these windows show.
- **Colorado resorts, description only: HRRR's snowfall number ran high on its bigger days.** Steamboat, A-Basin and Copper pooled,
  day 1: said 6–12" (mean 8.3"), the resorts reported a median 5" [4, 8], n=160 [6" [4, 8], n=135]; said 12"+ (mean 16"), 9"
  [6.75, 12], n=44 [10", n=31]. Of days it said 6"+, the resorts reported 6"+ on 57% and under 3" on 10% (n=204) [63%, 8%, n=166];
  from two mornings before 52% and 15% (n=220) [56%, 14%]. By resort, the three windows: A-Basin 35–41% reached 6" (n=46–49)
  [41–48%, n=33–39], Copper 37–43% (n=52–54) [41–50%], Steamboat 67–73% (n=106–117) [69–75%]. **Not a reading:** every 6"+ cell is
  thin in 2025–26 (the pool has 22–27 site-days there, on under 20 dates; their medians, 4–6", lean the same way).
- **Alta, description only: the reverse below a foot.** Day 1 said 3–6" (mean 4.5"): the Collins stake got 6.5" [4.0, 9.0], n=66;
  said 6–12" (8.6"): 10.0" [7.0, 14.5], n=61; said 12"+ (15.8"): 14.5" [12.0, 19.25], n=47. Said 6"+: the stake reached 6" on 90%
  (n=108), 87% (n=131), 79% (n=138) for first24, short, long, and fell under 3" on 1%, 3%, 6% [90%, 89%, 80%; 1–6%]. 2025–26: 11–17
  such days, thin. Of the 175 days the stake reported 6"+, HRRR had said under 3" on 17–23% (picked by what fell: secondary).
- **Jackson's headline number, description: said 6"+, reported 6"+ on 85%, 78%, 72%** (n=102, 130, 143) [91%, 82%, 77%], under 3"
  on 6–8% [3–8%]. 2025–26 is not thin here and does not contradict: 76%, 77%, 71% (n=21, 26, 24) [thin; 83%, n=23; 75%, n=20]. The
  headline leans to the snowier of two plots (`obs.json`); this is not Rendezvous Bowl's record. Said 12"+: 12" [9, 15], n=31.
- **Water at the gauges: the Blend's lead 1 was closer than HRRR's two-mornings-before run at two gauges; no winner established at Alta.**
  Readings at Loveland Basin (all days and days either says 0.10"+) and the Grand Targhee SNOTEL (0.10"+ days). **Not** at the
  Collins stake (blocks 69 to 90, P=0.11; in 2025–26 HRRR led 10 to 7 on wet days), Atwater, Snowbird's gauge (2025–26 on the other
  side), or Berthoud Summit. Read it as "HRRR said more water than the Blend against these two gauges" (mean error on wet days
  +0.12" against +0.07" at Loveland Basin, +0.10" against +0.07" at Targhee): a gauge that misses light snow favours whichever
  forecast says less. The 2025–26 check passes by one or two blocks (8 to 9, 8 to 10, 4 to 6).
- **RRFS: 32 days, description, never rule evidence.** In NOAA's Jan 8 to Feb 8 2024 retrospective RRFS and HRRR missed the Collins
  stake's water by similar amounts, no winner established (mean absolute miss 0.19–0.22" against 0.21–0.23", the Blend 0.17–0.18"; mine), and both held
  far less than the stake got (9.6–12.9" and 9.9–12.1" against 15.6–16.9"; mine). That retrospective is not today's RRFS, and the
  2026–27 rows have no HRRR or Blend beside them yet.

### Table 9: (e) day 1 against day 2, resort and stake snow, "together" (24 h and 23 h pairs). Blocks: non-tied storm-block votes, first24 / long; P exact two-sided on the blocks. Reading: 20+ blocks before with P under 0.05, and 10+ in 2025–26 on the same side
| Series (cell) | All days, before: blocks, P | 2025–26 | Either says 3"+, before | 2025–26 | Under the rule |
|---|---|---|---|---|---|
| Jackson Hole, headline (rule's) [nearest] | 95/68, 0.041 [96/68, 0.035] | 16/10 [17/10] | 39/32, 0.48 [42/27, 0.09] | 8/7 [11/5] | all days: reading at both cells, only in "together" (neither the 24 h nor the 23 h pair alone); 3"+: description |
| Arapahoe Basin | 115/74, 0.0035 [118/77, 0.0041] | 27/10 [27/13] | 45/29, 0.08 [38/28, 0.27] | 7/3 [6/3] | all days: reading (24 h pair and together); 3"+: description |
| Copper Mountain | 105/72, 0.016 [104/75, 0.036] | 25/13 [26/14] | 38/28, 0.27 [33/27, 0.52] | 10/2 [9/2] | all days: reading (24 h pair and together); 3"+: description |
| Steamboat | 83/59, 0.053 [89/58, 0.013] | 17/12 [20/11] | 41/26, 0.09 [44/28, 0.08] | 9/3 [11/2] | depends on the cell: no reading |
| Colorado pool (the three above) | 113/70, 0.0018 [111/71, 0.0037] | 26/8 [27/10] | 54/25, 0.0015 [46/30, 0.085] | 12/1 [11/0] | all days: reading; 3"+: depends on the cell |
| Collins stake (23 h pair only) | 83/69, 0.29 [84/66, 0.17] | 17/15 [17/16] | 38/32, 0.55 [36/35, 1] | 7/4 [7/4] | description: no winner established |
| Assumed clock, no reading allowed: Snowbird; Targhee; Snowmass; Winter Park; Highlands | 87/62; 98/66 [86/73]; 101/59; 105/74 [109/67]; 97/60 [93/58] | 12/11; 19/18 [19/18]; 18/14; 27/12 [23/12]; 18/14 [14/15] | 42/26; 46/34 [43/29]; 42/26; 44/26 [37/23]; 41/24 [32/24] | 9/3; 4/5 [9/5]; 7/5; 11/2 [6/5]; 5/7 [5/6] | description; same direction before, mixed in 2025–26 |

The 23 h pair alone (daylight-time mornings) is a description everywhere (133–172 site-days a resort before, 22–38 in 2025–26).
Site-day shares, Colorado pool, all days: first24 closer 38%, long 30%, tie 32% (n=2,058); 2025–26: 35%, 24%, 41% (n=438).

### What reached the bar, and what the bar let through that is not a finding
- **Readings (the plan's paired rule).** (e) snow, Table 9: four series over all days. (e) water at the gauges, short against long,
  "the weaker test": short closer at Berthoud Summit (all days 49/25, P=0.007, 2025–26 12/3; 0.10"+ days 43/19, 11/1),
  Independence Pass (all days 56/33, P=0.019, 2025–26 7/5; 0.10"+ days 53/25, 6/5) and the Collins stake's water (all days 93/59,
  P=0.007, 2025–26 19/11; not on 0.10"+ or 0.50"+ days). The other nine gauges: description. (b): Loveland Basin (all days 23/48,
  P=0.004; 0.10"+ days 20/48, P=0.0009) and Grand Targhee (0.10"+ days 23/46, P=0.008), Blend closer. Copper's gauge would have
  read the same and is barred as mismatched (4.56 km). On 0.50"+ days there is no reading anywhere: most gauges have under 10
  non-tied blocks in 2025–26.
- **Bias readings: 70 printed "forecast high", none a finding.** 68 sit in the lowest bin (65 of snow under 1", 3 of water under
  0.10"): there the observed 25th and 75th percentiles are both zero, so a mean forecast of 0.01" of water or 0.08" of snow lies
  "outside" them, while the observed mean in those same cells is higher than the forecast (Collins, first24: 0.63" against
  0.08", n=484). The rule's letter, not a bias. The other two are single gauge cells at 0.10–0.25": Loveland Basin, short (mean
  forecast 0.17", gauge median 0.10" [0.00, 0.10], n=132; 2025–26 n=24) and Grizzly Peak, long (0.16"; 0.10" [0.00, 0.10], n=127;
  n=20). Each gauge reads in 0.1" steps, so a 0.10" reading stands for anything from 0.00" to 0.20" and the forecast sits inside
  it; each appears in one window of three; Loveland Basin read 0.0" on a quarter of wet-forecast days (Table 8). **No bias reading
  exists in any cell of 1"+ of snow or 0.25"+ of water**: 143 cells (56 of water, 87 of snow) lean one way before 2025–26 and
  stop at "2025–26 thin".
- **Descriptions that lean one way in every window (no reading; 2025–26 thin).** HRRR said 0.50–1.00" of water: Loveland Basin,
  Copper, Grizzly Peak and Independence Pass gauges got a median 0.30–0.40" (n=20–47 a cell); Berthoud Summit 0.60", 0.50", 0.40"
  (n=26–31) and Tower 0.60–0.70" (n=55–81); the Collins stake 0.96", 0.89", 0.77" (n=67–76), above what was said, and about what
  was said at 1.00"+ (1.30–1.42" on a mean 1.46–1.51", n=33–47). Snowbird's SNOTEL sits under it at 1.00"+ (0.90–1.00" on
  1.42–1.56", n=40–53): the stake-above-the-gauges split of the six-season Blend section, again. Gauge undercatch is not tested.
- **Looked for and not shown.** A larger day-1 edge on 3"+ days: day 1 was closer on 52–59% of site-days there at the four reading
  series and on 55–58% of all days' non-tied site-days (mine). Different denominators: description, not a comparison. No reading at any Utah series in (b). No window lost to a missing HRRR run total in six seasons (`coverage.md`).

### Coverage (`hrrr-score/coverage.md`)
896 ski days (744 before, 152 in 2025–26). Gauges: 742–744 and 152 scored a window at eight of eleven; Atwater 457 (no record
before 2022–23), Castle Peak 152 (none before 2024–25), Grand Targhee 94 in 2025–26. Gauge corrections left out: 22 over the whole
record, one inside the scored days (Tower). Collins: 742–743 and 152. Resorts: 602–735 before and 127–151 in 2025–26; left out as
estimated 2–128 rows a resort (Targhee 128, Highlands 90, A-Basin 63, Jackson 50), no value 1–40, six clock-change mornings each.
Storm blocks a comparison: (b) 231–315 before and 35–73 in 2025–26 (Atwater 140, Castle Peak 51); (e) snow 207–280 and 32–60.
RRFS: 30–32 days a series in the retrospective (18–26 at the Targhee and A-Basin resort series); 2026–27, 65 days at the stake,
29–52 at the resorts, none at the gauges (the gauge cache ends with 2025–26). Alta's own resort series, the check line, tracks the
stake: said 6"+ at day 1, 86% reached 6" (n=102) against 90% (n=108).

### Limits
- **Not the forecast a day trip is decided on**, and one model cell, not a stake: 182 m under the summit stake at Steamboat, a
  polygon centroid's height at five resorts. HRRR's snowfall is its own snow-to-water conversion; a resort reports a cleared
  board in whole inches. The pair rule allows for the 0.1" gauge step and not for the resorts' 1" step, and "all days" is mostly
  days with little or no snow (27–42% exact ties): the 3"+ cut is the storm-day answer, and there the day-1 reading does not pass.
- **Day 1 forecast less snow than day 2 at all nine resorts** (mean 1.27–2.57" against 1.45–3.02", 6–18% less; the ratio is
  mine). In daylight time first24 is 23 h against long's 24 h (about three mornings in ten). Where HRRR runs high (Colorado) a
  run that says less lands closer for that reason alone; the comparison cannot separate "more accurate" from "says less".
- **Series share storms.** Jackson, A-Basin, Copper and the pool are not four independent confirmations; blocks handle days within
  a storm, not resorts within one. Thirty-six comparisons were printed in (b), eighteen of them where a finding is allowed.
- (b): HRRR is 5 h newer and read at the gauge's own cell, the Blend at its grid point; no Blend column is today's v5.x.
- RRFS: its terrain at the scored cells differs from HRRR's by up to 233 m (Highlands; 184 m at Jackson; `rrfs.md`).

### What looked wrong
1. **The bias rule in the lowest bin** (above): 68 "forecast high" lines that are the rule's letter. Not used.
2. **Collins record, Oct 11 to 14 2026:** zero snow and zero water on four days, three of them with a density (25.83, 8, 6), which
   zero snow cannot have; RRFS had 0.16–2.22" of water on them. They sit only in the RRFS 2026–27 list (pre-season), in no HRRR
   table. Check the `climo` cache before that list is read.
3. **The 2026–27 private rows are 23–46 "estimated" of 77 a resort**, so the RRFS resort lists are half the days they could be.
4. Known and unchanged: Grand Targhee SNOTEL has 94 of 152 days in 2025–26; Berthoud Summit's 2021–22 timing slip (Table 5).

### Against the page's earlier statements (listed for rewording, none applied)
- **"Cannot say … snow amounts, … RRFS, HRRR; any resort stake but Alta's"** (two-season bullets): now partly answered here, as
  description for snow amounts and as readings for day 1 against day 2. Point to this section.
- **"No well-paired gauge … the yardstick is the resorts' own snow history (PLAN §6)"** ("Per gauge"): that yardstick is now used.
- **Loveland Basin, "fits light days the gauge misses, or a wet Blend there"** (Table 8's reading): HRRR is wetter still against
  that gauge (+0.12" on wet days, the Blend +0.07") and the Blend is closer. Two models reading high against one gauge fits the
  gauge missing light snow at least as well as it fits either model; it settles neither. A-Basin's own snow reports, a separate
  yardstick, also come in under HRRR's snowfall (above, description): add both sentences there.
- **"It read low against the stake on 0.25–1.00" days … not against the gauges"** (six seasons, the Blend at Alta): HRRR shows the
  same split, as description. Agrees; say so there.
- **`playbook/model-trust.md`, "Inside 60 hours", Seth Linden's two claims.** "Good inside about 24 h and much less reliable
  beyond": direction supported for HRRR at the Colorado resorts and Jackson's headline (all days), not shown on 3"+ days, not established
  at the Collins stake, and the size is small; RRFS untested. "HRRR the better on total water, RRFS on the rain/snow line": not
  testable (32 days of a retrospective; a water total says nothing about the rain/snow line). Not "holds". (The rain/snow line has had its own test since: "Does RRFS place the rain/snow line better than HRRR?")

### Proposals (nothing edited)
1. **`model-trust.md`, "Inside 60 hours": keep `[expert]` `[prior]`; add one "Against" clause and one backtest tag, if Aybars
   wants it.** "HRRR's morning-before snow was closer than its two-mornings-before snow at Arapahoe Basin, Copper, the Colorado
   pool and Jackson's headline, all days `[backtest: 163–189 non-tied blocks a series, 2025–26 agrees, research/backtest.md
   short range]`. The advantage isn't established on 3"+ days or at the Collins stake." By the ladder this could support `working` for that narrow sentence only; the
   "much less reliable", RRFS and total-water halves stay as they are.
2. **No card on HRRR's snowfall number at the Colorado resorts.** It is the result most likely to matter for a day trip and it
   is a description: 2025–26 is thin in every 6"+ cell. Retest when 2026–27 is in the archive (April); until then a brief may
   say "HRRR's snowfall ran high at A-Basin and Copper in five earlier seasons", never apply a correction.
3. **Pull the 18z runs** so the night-before window exists: it is the question the section was added for, and nothing here
   answers it. Cost not measured.
4. **Three rule fixes for the scorer, each reviewed before any rerun because the results have been seen:** the bias reading
   where the observed quartiles are both zero; a step allowance for whole-inch resort reports in the pairs; a stated bar for
   the said-6"+ shares, which now carry only a thin mark.
5. **Confirm the five report times from the resorts rather than accept 5 am now.** Before the run that was a free default; the
   results are now seen (Winter Park and Snowmass would read "day 1 closer", Targhee at one cell only), so accepting the clock
   today would be choosing it with the answer in view.
6. Check the Collins rows of Oct 11–14 2026 ("What looked wrong", 2).

### Night-before: the 11 am (18z) run against the same hours of earlier runs (PLAN §6, "Night-before window"; first run, Dec 17 2026)
`pipeline/hrrr_score.py` at main 6e7e5b6: `coverage`, then `score --reviewed` with the private resort set. Output: `research-data`
`hrrr-score/` (b5f76ea): the last section of `results/paired.md`, and `coverage.md`. The window, its partners and the quiet-morning
rule were fixed in `research/PLAN.md` at 0de9f33 (PR 46) and are not changed here; the bar is `ROADMAP.md` §3's at 3bbc5a4 (PR 45).
The 18z pull began at 03:27Z on Dec 17 and the definition merged at 04:17Z; the plan states the stored
values were not opened, which this page cannot check. **Eve** is the 18z run of the day before the report morning (11 am MST, noon MDT), from its start to
the 5 am report: 18 h (17 h in daylight time and at Collins). Each partner is the same valid hours of an older run: *first24's*
(5 am the same day, 6 h older), *short's* (5 pm the day before that, 18 h older), *long's* (5 am the day before, 30 h older).
The report covers 24 h and its first 6 or 7 h are in neither forecast, so pairs are scored only on **quiet mornings** (both older
runs forecast under 0.5" there). **Whose numbers:** block votes, P, site-day shares, errors and the forecast-only differences are
the scorer's; everything by season, every six-season total and every "passes" is **mine**: a recount outside the scorer
(`hrrr-score/eve-season-recount/`, 9d54242: the script and its output), built on the scorer's own pairs, blocks and "closer".
The scorer still prints the retired two-span bar (before 2025–26, then 2025–26); where that bar and §3 disagree, both are given.

#### What this means for Aybars
- **Changes nothing today. On the question asked, the answer is "can't tell yet".** Whether the 11 am run is closer to
  resort-reported snow than the 5 am run of the same day, over the same hours: **no winner is established anywhere**
  *(description)*. Six seasons, quiet mornings, block votes eve / first24: Colorado pool 116/124, P=0.65 (n=1,993 site-days)
  [112/120, 0.65]; on days either says 3"+, 48/44, P=0.76 (n=238) [45/40, 0.67, n=205]; Jackson 106/107 [106/108] and 37/29
  [29/34]; Collins stake 108/98 [100/98] and 43/33 [39/32]. In none of the 12 cells where a finding is allowed (Table E1), nor
  at the five assumed-clock resorts, is the pooled test met at either cell, and the seasons split (Colorado pool, all days:
  eve ahead in three seasons, first24 in three). That is not a test that the two runs are equal: on 3"+ days eve's median miss
  is the smaller in 11 of the 12 series-cells (Colorado pool 1.68" against 2.04" [1.75", 1.93"]; mine) and the votes do not follow it.
- **Against the run 30 h older the 11 am run was closer at Jackson and the Colorado resorts, and against the run 18 h older
  at Copper and in the Colorado pool, not at Jackson: it reaches §3's bar in 7 of the other 24 cells under either reading of
  the bar, and in 5 more under the reading Aybars chose on Dec 17 with these results in view (all six seasons together)** *(finding by my recount; Table E2)*. Against the run
  30 h older: Jackson, Arapahoe Basin, Copper and the Colorado pool over all days, and Jackson on 3"+ days (53/27, P=0.005, n=93
  [50/25, 0.005, n=89]; no season the other way). Against the run 18 h older: Copper and the Colorado pool over all days. The
  edge is small: Colorado pool against long, all days, eve closer on 31% of site-days, long on 22%, tie 47% (n=1,993); on 3"+
  days 61% against 39%, median miss 1.47" against 2.42" (n=269).
- **At the Collins stake nothing is established against any of the three runs** *(description)*: nearest to it is long over
  all days, 116/90, P=0.08 [113/86, 0.065], n=693; on 3"+ days 50/39 [45/35], n=96 [90].
- **"Closer" cannot be separated from "says less".** Eve forecast less snow than every older run in all 66 printed comparisons
  (mean −0.1" to −0.4" over every morning, scorer). On quiet 3"+ days in the Colorado pool: eve 4.43", long 5.40", reported
  3.65" (n=269; mine) [4.17", 5.12", 3.89", n=236]. Where HRRR's number runs high, the run that says less lands closer for that
  reason alone. Against that reading: at the Collins stake, where HRRR runs low, eve's mean error is the worse (−1.60" against
  −0.55" on 3"+ days, long) and the votes still lean to eve (50/39, not established). Neither settles it.
- **The test covers about a third of the big mornings.** Of mornings that reported 6"+, the quiet ones are 16 of 42 at
  Arapahoe Basin, 20 of 56 at Copper, 34 of 115 at Steamboat, 45 of 177 at Jackson and 63 of 192 at the Collins stake (mine).
  A morning whose storm was forecast to be under way between 5 and 11 am the day before, about two-thirds of the 6"+ mornings,
  is in no scored pair. What is scored is light days and storms forecast to start after 11 am.

#### Table E1: eve against each older run, quiet mornings, six seasons together (mine). Cell: non-tied block votes eve / partner, exact two-sided P, site-days; rule's cell [nearest cell]. Bold: pooled test met at both cells (20+ site-days, 20+ non-tied blocks, P under 0.05)
| Series | first24 (6 h older) | short (18 h older) | long (30 h older) |
|---|---|---|---|
| **All days** | | | |
| Collins stake | 108/98, 0.53, n=693 [100/98, 0.94] | 109/92, 0.26 [114/94, 0.19] | 116/90, 0.081 [113/86, 0.065] |
| Jackson Hole, headline | 106/107, 1.00, n=595 [106/108, 0.95] | 121/100, 0.18 [122/92, 0.047]: depends on the cell | **131/86, 0.003 [128/89, 0.010]** |
| Steamboat | 101/107, 0.73, n=645 [103/102, 1.00] | 113/94, 0.21 [110/96, 0.36] | **136/80, <0.001 [126/91, 0.021]** |
| Arapahoe Basin | 124/120, 0.85, n=664 [122/114, 0.65] | **148/104, 0.007 [139/107, 0.048]** | **145/106, 0.016 [142/96, 0.003]** |
| Copper Mountain | 111/105, 0.73, n=684 [101/112, 0.49] | **137/86, <0.001 [135/87, 0.002]** | **147/82, <0.001 [142/83, <0.001]** |
| Colorado pool (the three above) | 116/124, 0.65, n=1,993 [112/120, 0.65] | **141/102, 0.015 [140/101, 0.014]** | **160/91, <0.001 [147/98, 0.002]** |
| **Either says 3"+** | | | |
| Collins stake | 43/33, 0.30, n=80 [39/32, 0.48, n=75] | 45/35, 0.31, n=89 [44/35, 0.37, n=85] | 50/39, 0.29, n=96 [45/35, 0.31, n=90] |
| Jackson Hole, headline | 37/29, 0.39, n=75 [29/34, 0.61, n=68] | 45/30, 0.10, n=83 [41/28, 0.15, n=75] | **53/27, 0.005, n=93 [50/25, 0.005, n=89]** |
| Steamboat | 38/39, 1.00, n=96 [36/36, 1.00, n=86] | 48/35, 0.19, n=103 [42/30, 0.20, n=90] | **61/28, <0.001, n=110 [53/32, 0.029, n=97]** |
| Arapahoe Basin | 36/33, 0.81, n=78 [33/23, 0.23, n=63] | 42/31, 0.24, n=86 [40/22, 0.030, n=69]: depends on the cell | 40/31, 0.34, n=85 [36/25, 0.20, n=70] |
| Copper Mountain | 27/25, 0.89, n=64 [26/21, 0.56, n=56] | 28/28, 1.00, n=66 [28/24, 0.68, n=64] | 33/25, 0.36, n=74 [29/26, 0.79, n=69] |
| Colorado pool | 48/44, 0.76, n=238 [45/40, 0.67, n=205] | **61/40, 0.046, n=255 [60/31, 0.003, n=223]** | **72/32, <0.001, n=269 [57/33, 0.015, n=236]** |

Cells tried: 36 where a finding is allowed (six series, three partners, two cuts; the scorer's "Pool: Jackson" is Jackson Hole
again and is counted once) and 30 at the five assumed-clock resorts. Pooled test met at both cells: 12 of the 36, none against
first24. At the assumed-clock resorts, description only: none against first24; against long, Snowbird, Snowmass and Winter Park
over all days and Targhee on 3"+ days would pass; against short, Snowmass over all days.

#### Table E2: the season-by-season check on the 12 bold cells (mine). Votes eve / partner by season, 2020–21 to 2025–26, rule's cell [nearest]; every season counts (10+ site-days from 3+ blocks; the smallest is 10 site-days, Steamboat 3"+ in 2025–26 at the nearest cell). "Scorer's bar": what `paired.md` prints from the two-span rule
| Cell | Seasons, rule's cell | [nearest cell] | The other way | §3 | Scorer's bar |
|---|---|---|---|---|---|
| Jackson, long, all days | 19/18, 22/8, 24/12, 20/16, 22/16, 24/16 | 18/18, 23/9, 22/12, 21/18, 22/15, 22/17 | 0 [0] | passes | met at both cells |
| Jackson, long, 3"+ | 6/5, 11/5, 8/3, 8/4, 9/3, 11/7 | 8/4, 9/3, 8/3, 6/4, 9/3, 10/8 | 0 [0] | passes | met at both cells |
| Arapahoe Basin, long, all days | 20/15, 25/21, 32/17, 14/18, 29/17, 25/18 | 20/13, 25/18, 26/18, 18/13, 29/18, 24/16 | 1 [0] | passes | met at both cells |
| Copper, long, all days | 23/9, 26/12, 25/16, 19/15, 25/15, 29/15 | 21/10, 28/9, 25/16, 18/14, 22/19, 28/15 | 0 [0] | passes | met at both cells |
| Colorado pool, long, all days | 22/15, 27/19, 31/14, 24/16, 26/12, 30/15 | 17/14, 28/16, 28/18, 21/16, 25/19, 28/15 | 0 [0] | passes | met at both cells |
| Copper, short, all days | 15/13, 31/9, 25/17, 20/11, 22/17, 24/19 | 15/15, 28/11, 23/17, 20/11, 23/17, 26/16 | 0 [0] | passes | met at both cells |
| Colorado pool, short, all days | 19/15, 30/14, 26/19, 17/18, 25/17, 24/19 | 16/18, 31/13, 26/19, 18/17, 24/19, 25/15 | 1 [1] | passes | met at both cells |
| Steamboat, long, all days | 25/13, 21/15, 23/15, 20/17, 24/11, 23/9 | 20/17, 20/16, 24/17, 18/19, 21/13, 23/9 | 0 [1] | passes under the chosen reading (all six seasons; chosen Dec 17 with these results in view) | depends on the cell (nearest, before 2025–26: 103/82, P=0.14) |
| Steamboat, long, 3"+ | 9/7, 10/3, 14/6, 8/4, 13/4, 7/4 | 6/6, 9/4, 12/6, 7/6, 12/7, 7/3 | 0 [0] | passes under the chosen reading (all six seasons; chosen Dec 17 with these results in view) | depends on the cell (nearest, before: 46/29, P=0.064) |
| Arapahoe Basin, short, all days | 21/16, 29/18, 29/16, 15/16, 29/19, 25/19 | 19/18, 27/17, 28/15, 15/17, 27/21, 23/19 | 1 [1] | passes under the chosen reading (all six seasons; chosen Dec 17 with these results in view) | depends on the cell (nearest, before: 116/88, P=0.058) |
| Colorado pool, short, 3"+ | 7/8, 13/5, 16/5, 7/7, 10/10, 8/5 | 6/3, 13/5, 15/4, 6/6, 11/9, 9/4 | 1 [0] | passes under the chosen reading (all six seasons; chosen Dec 17 with these results in view) | not met (rule's cell, before: 53/35, P=0.069; 2025–26 holds 16–18 dates) |
| Colorado pool, long, 3"+ | 13/4, 9/6, 13/7, 12/4, 15/5, 10/6 | 8/3, 8/4, 11/8, 9/4, 12/8, 9/6 | 0 [0] | passes under the chosen reading (all six seasons; chosen Dec 17 with these results in view) | not met (2025–26 holds 16–19 distinct dates, under the pool's 20) |

#### What reaches the bar, and how §3 was read
- **My reading of §3, written while the first results were being read, not before them** (§3 itself was fixed earlier):
  "the pooled cell meets the page's own test" is taken as the six seasons together meeting the plan's block test without its
  2025–26 half (20+ non-tied blocks, P under 0.05), since §3 replaced that hold-out; a pool also needs 20 distinct dates; a
  season counts with 10+ site-days from 3+ blocks; "the other way" is a counting season whose votes favour the other side (an
  even split is neither); six seasons count everywhere, so at most one may. The plan's own conditions stay: report clock
  stated (or the stake), and the same result at both cells.
- **Seven cells pass under either reading** (Table E2's first seven rows: the scorer's two-span test is met too). **Five pass
  only because "pooled" means all six seasons together** (the last five rows): three miss the scorer's bar by a before-2025–26 P of
  0.058 to 0.14 at one cell, two because 2025–26 alone holds under 20 distinct dates. Aybars chose that reading on Dec 17
  (`DECISIONS.md`; `ROADMAP.md` §3 now says so), after these results were in view: they pass under the chosen reading, and
  the choice was not made blind to them. The scorer still prints the two-span bar (`IMPROVE.md`, deferred from PR 46).
- **Nothing passes against first24**, the only comparison that answers Aybars's question, and nothing passes at the Collins stake.
- **All mornings against first24, description only by the plan** (the report's first 6 or 7 h are in neither forecast): over all days the votes
  lean to first24 in 10 of 12 series-cells and none is past chance before 2025–26 (Colorado pool, all days, 74/88, P=0.31
  [69/92, 0.083], n=2,061; Jackson 71/87 [76/84], n=682; Collins 69/70 [65/67], n=743). One 2025–26 cell is, on 13 blocks:
  Collins, 3"+ days, rule's cell, 2/10, P=0.039 (n=20) [2/8, 0.11, n=19 thin]. Snow in the uncovered hours favours the larger
  forecast, which is first24's, so this is the direction the mismatch alone would give.

#### Counts (`hrrr-score/coverage.md`; the 6"+ column above is mine)
- **The pull is complete:** all twelve 18z and eve-lead gap logs are empty, and no eve row was lost to a missing run total.
  Eve and a report both exist on 743 mornings before 2025–26 and 152 in it at the Collins stake, 603–735 and 127–151 at the resorts.
- **Quiet-morning pairs of all pairs (eve, first24's same hours and a report):** Collins 693 of 895; Jackson 595 of 822;
  Steamboat 645 of 838; Arapahoe Basin 664 of 817; Copper 684 of 844; Colorado pool 1,993 of 2,499; Snowbird 659 of 846;
  Targhee 542 of 748; Snowmass 673 of 843; Winter Park 750 of 886; Highlands 609 of 760.
- **Quiet-morning storm blocks a comparison, before 2025–26 / in it (three partners, both cells):** Collins 242–251 / 37–41;
  Jackson 239–242 / 49–50; Steamboat 241–251 / 47–51; Arapahoe Basin 286–296 / 55–62; Copper 270–279 / 56–64; Colorado pool
  279–286 / 57–64; Snowbird 232–233 / 31–33; Targhee 230–234 / 45–52; Snowmass 256–259 / 43–47; Winter Park 271–276 / 52–53;
  Highlands 241–247 / 34–39. About half are dry runs, which cast a vote only when the forecasts differ on a dry day.

#### Limits
- **One model cell against a resort's whole-inch report.** Over all days 43–63% of quiet site-days are ties (mine) and most of
  the rest are fractions of an inch against a reported zero or one; the 3"+ cut is the storm-day answer, and there only
  Jackson against long passes at a single resort under both readings.
- **Quiet mornings are chosen from two of the partners' own forecasts** (short's and first24's, never eve's or long's, never
  what fell). Snow that fell in those hours anyway is in the report and in no forecast: it favours whichever run says more,
  which on average is not eve.
- **Eve is the only member read from a run's first hours** (f00 on; the partners start at f06, f18 and f30). If HRRR builds
  snowfall slowly in its first hour or two, eve says less for that reason: not checked here, and a forecast-only check could.
- **Series share storms.** Arapahoe Basin, Copper, Steamboat and their pool are not four confirmations, and the same quiet
  mornings sit under all three partners. Blocks handle days within a storm, not resorts within one.
- **A consistency check on seasons already read, not an unseen test** (§3). No unseen test of these pairs exists yet: the
  live scorecard (`obs`, `latest/scorecard.md`) scores HRRR's night-before water against SNOTEL and its snow from the
  latest-covering run (12z; 06z in daylight time and at Alta), neither of them the matched 18z snow pairs read here. That is
  context; direct validation needs fresh matched pairs.
- Resort findings rest on the private daily-snow set, which a reviewer cannot rerun; the Collins rows can be rerun by anyone.

#### What looked wrong (none changes a count above)
1. The scorer's eve section judges by the two-span bar that §3 replaced (known: `IMPROVE.md`). Its "block test met" lines are
   that bar's; five cells differ from §3 as read here (Table E2).
2. "Pool: Jackson" is one resort, printed twice with two verdicts on 3"+ days against long: "met" as Jackson Hole,
   "under 20 distinct dates" as the pool (2025–26 has 19 site-days there). The same pairs; counted once here.
3. Eve under every partner in all 66 forecast-only lines is one-sided enough to need a cause (the first-hours limit above).

#### Against the page's earlier statements (listed for rewording, none applied but the pointer in this section's opening)
- **"None is the night-before forecast a day trip is decided on (18z runs were not pulled)"** (opening, Limits, proposal 3):
  pulled and read. Reword to: the night-before run is scored against older runs over its own hours, on quiet mornings only;
  it has no binned table, so nothing yet says what its snowfall number is worth at a resort.
- **"HRRR's forecast from the morning before was closer than its forecast from two mornings before … a small edge"**: the eve
  pairs agree in direction for runs 18 and 30 h apart and add a limit: for runs 6 h apart, inside the last day, no gain is
  established. "Newer is closer" is shown across a day or more, not across a morning.
- **"On days either run said 3" or more it does not pass at any one resort"** (first24 against long, 24 h windows): eve
  against long on 3"+ quiet days passes at Jackson (and at Steamboat under the reading chosen Dec 17 with these results in view). Different hours, a 30 h gap, quiet
  mornings only: it does not overturn that sentence, and the earlier one still stands for whole 24 h windows.
- **"At the Collins stake no winner is established"**: the same here, against all three runs.
- **`playbook/model-trust.md`, "Inside 60 hours"** (Seth Linden, "much less reliable beyond 24 h"): direction supported again
  for a 30 h gap at Jackson and the Colorado resorts; nothing here bears on "much", on RRFS, or on the rain/snow line.
- **`IMPROVE.md`, "a night-before window closer than the morning-before one … would support its own sentence"**: not shown.

#### Proposals (nothing edited)
1. **No rule card and no change to a brief.** A brief may not say the 11 am HRRR beats the 5 am one. On quiet mornings, over
   all days and by a small margin, it may say the 11 am run was closer than the run 18 h older at Copper and in the Colorado
   pool, and than the run 30 h older at Jackson, Arapahoe Basin, Copper and in the Colorado pool. On 3"+ days only Jackson
   against the run 30 h older clears both readings of the bar. Jackson against the run 18 h older is not established
   (121/100, P=0.18 [122/92, 0.047], n=595).
2. **Settled Dec 17:** "pooled" in §3 means all six seasons together (`DECISIONS.md`). The five cells that turn on it pass
   under that reading, chosen with these results in view, and are labelled so; building the check into the scorer stays in `IMPROVE.md`.
3. **A says-less control that covers eve,** with the first-hours check: eve's f00–f06 against first24's f06–f12, forecast
   only. It extends the control already proposed for day 1 against day 2 (`IMPROVE.md`), rule fixed before it is run.
4. **Score the eve hours directly** with an hourly observation (SNOTEL hourly, or the Collins hourly record), so the two-thirds
   of 6"+ mornings now left out can be scored. The decision it could change: whether a Colorado day-trip call is worth
   holding for the 11 am run. Cost not measured.
5. Print Jackson once (drop the one-resort pool from the eve and (e) sections).
6. Read the live scorecard's HRRR rows at the monthly playbook review as context only (night-before water at SNOTEL, snow
   from the 12z or 06z run: not these pairs). The direct test is fresh matched 18z pairs: April 2027 adds 2026–27 to the archive.


## Lead time: the Blend's 3-day and 7-day totals against the rarity tiers (question 4; first run, Dec 16 2026)
`pipeline/leadtime_score.py` at main 7fa058f: `coverage`, then `score --reviewed`. Output: `research-data` `leadtime-score/`
(ca1914f): `q4_coverage.md`, `q4_leadtime.md`. SNOTEL history was first extended to each gauge's start with
`backtest_fetch.py extend-snotel` (d981502: 42 seasons, one request each, none failed), as the plan requires for the tier cuts.
Rules: `research/PLAN.md`, question 4's "Cycle" bullets and "Scoring rules for question 4", fixed before any result and not
changed here. **A cycle** is a 3-day or 7-day window of observed water that reached a tier (notable, rare, very rare: the 75th,
90th and 97th percentile of that gauge's own windows through 2024–25). **A signal** is the same window in one 07z Blend run,
tiered against the same cuts with no correction. **Lead N** is the run of N days before the cycle's first day. Counts are
events: gauges of one region whose windows overlap are one event, shown (or hit) at every gauge, at none, or split. "Before"
is runs of 2020–21 to 2024–25, the headline; 2025–26 is held out. Every cell is given with all events, then [without edge
events]. "Mine": my arithmetic or recount from the scorer's own rows, with the definition; everything else is the scorer's.

### What this means for Aybars
- **Nothing here changes a rule card or a notice rule.** 2025–26 holds at most 7 events in any cell (none in several rare
  and very rare cells), too few to test under the single hold-out, the rule when this ran (Dec 16). `ROADMAP.md` §3 replaced
  it on Dec 17 with a season-by-season check, run in the page's last section: the shares below stay descriptions (one comparison passes: recall fell from three days to seven). Shares are printed only in the notable cells with 20 events; rare and
  very rare are lists of storms. **This is the raw Blend alone, one run a day, the versions before today's (v5.x): not the
  scan, which reads ensembles, experts and trend. It measures water tiers at gauges and one stake, not ski quality and not a
  resort's report.**
- **Five and seven days ahead, the Blend's own total reached "notable" for a third of the notable cycles at best.** Shown at
  every gauge, then split, of the events (Table Q4-1): Alta's stake and the Snowbird gauge 33% and 6% at five days (n=33),
  18% and 21% at seven (n=34); the two Teton gauges 34% and 3% (n=32), 18% and 6% (n=33); six Colorado gauges 13% and 24%,
  9% and 22% (n=46). At three days: 32% and 15%, 36% and 3%, 17% and 28%. Over half were missed outright at every lead in
  every region (53–76%); at Utah that does not survive the seasons since the July 2022 patch (last section: 0 of 5 missed outright at three days in 2024–25).
- **The Blend mostly saw the storm; it was the size that fell short.** At three days nearly every notable cycle had some
  window of 0.2" or more in that run overlapping it (all gauges in 45 of 46 events in Colorado, 31 of 33 in the Tetons, 33 of
  34 in Utah; at seven days 29, 25 and 27; mine). On the cycles that verified notable or bigger, the median signal was
  49–77% of what fell at three days, gauge by gauge (57% at the Collins stake, n=28; no signal counted as zero; mine). **That alone shows no bias to correct:**
  these storms are picked by what fell, and picking the large ones can pull the ratio down. Seen from the other side,
  where the Blend said notable or bigger, the median observed window was 46–95% of the signal at lead 3 at nine of ten series
  (Tower 127%, n=9; signal rows, repeats included; mine). Each list is picked on one side, which can pull either ratio downward (Tower shows it need not). These comparisons alone establish neither an overall bias nor ranking skill (Limits).
- **Rare and very rare cycles: mostly not shown at their tier (lists, not rates); the Teton gauges at three days are the
  exception (7 of 11 rare-or-bigger shown; Grand Targhee 4 of 6, Phillips Bench 5 of 7).** Before 2025–26, of 15 very
  rare 3-day events (8 Colorado, 3 Teton, 4 Utah) one was shown as very rare at three days (Collins, Dec 30 2022 to Jan 1
  2023: 5.42" forecast, 4.47" fell) and none at five or seven. Rare or bigger: Utah 3 of 13 shown at three days, 2 (and 2
  split) at five, 1 (and 3 split) at seven; Tetons 7 of 11, 2 (and 1 split) of 10, 2 of 11; Colorado 0 of 24 at every lead (split 5, 3, 1),
  the one rare cell with 20 events. Many were shown a tier or two down: of the 23 very rare gauge-cycles in all six seasons,
  14 had a notable-or-bigger signal at three days, 10 at five, 6 at seven (mine, from the storm list). Table Q4-3 lists the
  Collins and Targhee ones.
- **False alerts: a notable-or-bigger Blend signal verified as notable in full about three times in five at the Alta sites
  out to six days, and less often in Colorado.** Hit at every gauge, split, false (Table Q4-2): Utah 60%, 10%, 30% at lead 3
  (n=20), 59%, 5%, 36% at 5 (n=22), 56%, 4%, 40% at 6 (n=25), 36%, 18%, 45% at 7 (n=22). Colorado 26%, 29%, 44% at 3 (n=34),
  18%, 36%, 45% at 5, 17%, 23%, 60% at 6, 24%, 21%, 55% at 7 (n=33–35). Tetons 40%, 25%, 35% at 3 (n=20); too few at 5 to 7
  (n=16–18). **2025–26 leans the other way at Alta and is too few to say so:** hits and false, each lead on its own (leads share
  storms and are not added): 2 and 5 of 7 at lead 3, 2 and 2 of 4 at 5, 1 and 4 of 5 at 6, 1 and 3 of 4 at 7. A false alert here is a tier not reached at a gauge, not a wasted trip.
- **Seven-day windows, three days ahead (the only lead a run can hold): Colorado is the one cell with 20 events,** 4% shown,
  17% split, 79% missed (n=24) and 14% hit, 18% split, 68% false (n=22). Utah and the Tetons: too few (shown 6 of 16 and 6 of
  14; hit 4 of 9 and 2 of 10).

### Table Q4-1: missed windows, 3-day, notable or bigger. Cell: n: shown / split / missed [without edge events]; 2025–26 last (all too few)
| Region (gauges) | Lead 3 | Lead 5 | Lead 7 | 2025–26, leads 3, 5, 7 |
|---|---|---|---|---|
| Utah (Collins stake, Snowbird) | 34: 11/5/18 [32: 10/5/17] | 33: 11/2/20 [31: 10/2/19] | 34: 6/7/21 [32: 7/6/19] | 4: 2/1/1, 1/1/2, 1/0/3 |
| Tetons (Phillips Bench, Grand Targhee) | 33: 12/1/20 [30: 11/1/18] | 32: 11/1/20 [29: 10/1/18] | 33: 6/2/25 [30: 6/2/22] | 6: 2/0/4, 2/0/4, 2/0/4 |
| Colorado (six gauges) | 46: 8/13/25 [42: 8/12/22] | 46: 6/11/29 [42: 6/11/25] | 46: 4/10/32 [42: 4/10/28] | 7: 1/2/4, 1/1/5, 0/0/7 |

Per gauge, from the scorer's ungrouped table (shown of cycles, leads 3, 5, 7; a gauge's own cycles do not overlap). Well
paired: Collins stake 11, 10, 5 of 28; Snowbird 14 of 29, 12 of 28, 13 of 29; Grand Targhee 7, 10, 6 of 23; Berthoud Summit
6, 7, 4 of 23; Loveland Basin 8, 5, 5 of 18 (too few). Mismatched: Tower 5, 2, 3 of 29; Phillips Bench 11 of 24, 8 of 23, 4
of 24; Copper 12, 8, 4 of 17; Grizzly Peak 10, 8, 9 of 19; Independence Pass 11, 8, 4 of 17. **Colorado without the mismatched
gauges (mine, the scorer's grouping on Loveland Basin and Berthoud Summit alone):** 7/3/16, 7/0/19, 5/1/20 of 26; without
Tower only: 10/10/15, 9/7/19, 6/8/21 of 35. The pool's picture does not rest on Tower or on the mismatched gauges.

### Table Q4-2: false alerts, 3-day, notable-or-bigger signals. Cell: n: hit / split / false [without edge events, where it differs]
| Region | Lead 3 | Lead 5 | Lead 6 | Lead 7 | 2025–26, leads 3, 5, 6, 7 |
|---|---|---|---|---|---|
| Utah | 20: 12/2/6 | 22: 13/1/8 | 25: 14/1/10 [23: 13/1/9] | 22: 8/4/10 [20: 8/4/8] | 7: 2/0/5; 4: 2/0/2; 5: 1/0/4; 4: 1/0/3 |
| Tetons | 20: 8/5/7 | 16: 6/2/8, too few | 18: 5/3/10 [17: 5/3/9], too few | 16: 5/4/7 [15: 5/4/6], too few | 2: 2/0/0; 3: 2/0/1; 4: 2/0/2; 2: 1/0/1 |
| Colorado | 34: 9/10/15 [31: 8/10/13] | 33: 6/12/15 | 35: 6/8/21 [34: 6/8/20] | 33: 8/7/18 [31: 8/7/16] | 4: 1/1/2; 6: 1/0/5; 4: 1/0/3; 4: 0/1/3 |

Rare-or-bigger signals, all too few (lists in `q4_leadtime.md`): Colorado 5 hit, 2 split, 12 false of 19 at lead 3 and 1 hit,
18 false of 19 at lead 6; Utah 2/1/2 of 5 and 2/1/6 of 9; Tetons 2/5/3 of 10 and 2/1/3 of 6. No very-rare signal hit in full at
any lead (0 of 1–6 events a region and lead; three splits). Per gauge with a gauge's repeats from successive runs merged (mine; the
scorer's per-series alert table counts them separately. Definition: the scorer's own grouping, `groups`, on one gauge's
notable-or-bigger signal rows at one lead, headline column, edge signals included; signals whose windows overlap are one
alert, a hit only if every merged signal was a hit. Hit in some runs and false in others counts as not hit: 3 such at
the Collins stake at lead 7, 1 at Snowbird at leads 3 and 7, 1 at Targhee at lead 7, none elsewhere), leads 3, 5, 6, 7: Collins stake 12 of 18, 8 of 12, 10 of 17, 5 of
13; Snowbird 11 of 17, 13 of 22, 14 of 23, 11 of 22; Grand Targhee 8 of 17, 6 of 15, 7 of 18, 6 of 16; Berthoud Summit 9 of
17, 7 of 20, 6 of 17, 5 of 13; Loveland Basin 8 of 21, 5 of 24, 5 of 17, 4 of 14. Mostly under 20: description.

### Table Q4-3: the very rare 3-day cycles at the Collins stake and the Grand Targhee gauge, and the Collins rare ones (`q4_leadtime.md`, storm list). Signal in inches and its tier at leads 3, 5, 7
| Gauge, cycle | Fell | Lead 3 | Lead 5 | Lead 7 |
|---|---|---|---|---|
| Targhee, Jan 5–7 2022 (older Blend) | 2.70" | 1.94" rare | 1.92" rare | 2.14" rare |
| Collins, Dec 30 2022–Jan 1 2023 | 4.47" | 5.42" very rare | 3.49" rare | no signal |
| Collins, Jan 9–11 2023 | 4.36" | 1.10" common | 1.26" common | 0.50" common |
| Collins, Dec 1–3 2023 | 4.88" | 1.90" common | 1.65" common | 0.45" common |
| Collins, Dec 27–29 2024 | 4.68" | 2.41" notable | 1.48" common | 2.37" notable |
| Targhee, Feb 15–17 2025 | 3.10" | 0.95" common | 1.36" notable | 1.38" notable |
| Targhee, Dec 19–21 2025 (held out) | 3.30" | 1.76" notable | 1.99" rare | 1.56" notable |
| Collins, Feb 16–18 2026 (held out) | 4.72" | 2.54" notable | 1.97" common | 1.76" common |
| Collins, rare: Feb 15–17 2021; Jan 5–7 2022 (older Blend) | 4.00"; 3.80" | 2.16"; 1.52" common | 2.04"; 1.01" common | none; 1.74" common |
| Collins, rare: Apr 2–4 2023; Jan 12–14, Feb 5–7, Feb 19–21 2024; Feb 13–15 2025 | 3.45"; 4.15", 3.60", 3.30"; 3.69" | notable; 4.10" rare, notable, common; notable | notable; notable, common, common; notable | none; common, none, common; notable |
| Collins, rare, held out: Jan 3–5, Mar 31–Apr 2 2026 | 3.85"; 3.34" | 1.68" common; 2.58" notable | 1.28" common; 2.71" notable | 0.78" common; 2.28" notable |

Checked on the raw run for four of the Collins rows (Jan 2022, Jan 2023, Dec 2023, Dec 2024; mine): the run's wet days fall on
the cycle's own days, so these are the Blend's amounts, not a pairing artefact (run of Jan 6 2023: 0.26", 0.74", 0.10" against
1.45", 2.23", 0.68" on Jan 9, 10, 11).

### What reaches the bar, and what does not
- **By the plan's count rule (20 events), shares exist in:** all nine notable recall cells of Table Q4-1; Colorado's rare
  recall (n=24 [23]); the notable false-alert cells for Utah (four leads), Colorado (four leads) and the Tetons at lead 3;
  Colorado's two 7-day notable cells. **None of them is more than a description.** Under the single 2025–26
  hold-out, the rule when this ran, the held-out season has under 20 events in every one; the season-by-season check that
  replaced it on Dec 17 (`ROADMAP.md` §3) is run in the page's last section (Table S3): 16 of the 23 pass if a season is counted by gauge-days and storm blocks, none if by 10+ events. Aybars set the count on Dec 18 (gauge-days and blocks with at least 5 events a season): 11 of the 24 cells with 20 events on six seasons pass (Table S4).
- **Recall fell from three days to seven; not shown from three to five.** Gauge-cycles shown at three days and not at seven:
  51; the reverse: 13 (of 227 with both leads; exact sign test P under 0.0001 with gauge-cycles as independent, which they
  are not: gauges share storms; mine). Three against five: 28 and 12 (P 0.017 the same way, weaker once storms are shared).
- **Utah's alerts verifying more often than Colorado's: not established.** In full, 12 of 20 against 9 of 34 at lead 3 (exact
  P 0.02, mine); counting splits, 14 of 20 against 19 of 34 (P 0.39). Six gauges split more easily than two, and four of the
  six are mismatched. **Utah's alert hit rate falling at seven days** (12 of 20 to 8 of 22): within chance (P 0.22, mine).
- **Version columns (context only by the rule, too few alone).** The older Blend showed none of the Utah notable events in
  full at any lead (0 of 7–8; one split at lead 3; the Collins stake alone 0 of 7 three times), post-patch 11 of 26 at leads
  3 and 5. That matches the low totals at 54 to 168 h the July 2022 patch fixed (six-season section). The Tetons run the
  other way (older 6 of 11 at lead 3, post-patch 6 of 22), so no reading on the patch from this table. The headline pools
  both; Utah's post-patch cells alone (n=26): 42%, 15%, 42% at lead 3; 42%, 8%, 50% at 5; 23%, 27%, 50% at 7.
- **Edge events change no statement above:** leaving them out drops at most four events from a cell and moves no share
  by more than five points, but for Utah's false share at lead 7 (10 of 22 to 8 of 20: 45% to 40%, 5.5 points).

### Limits
- **Not the scan and not today's Blend.** One model, one run a day, no ensemble, no trend across runs, no forecaster; the
  system's own lead time can only come from `live/` and the kept ensemble runs. No column includes v5.x.
- **Tiers with no correction.** The plan fixed this ("as the scan reads it"). A forecast that carries half to three quarters of a big storm's
  water three days out will miss tier cuts whatever its skill at ranking storms; this run cannot tell a Blend that ranks
  storms well but small from one that does not rank them.
- **Gauges, a stake and a grid point.** Water at ten series; Jackson Hole has nothing at resort height and Phillips Bench is
  8.9 km from its forecast point; the cell's height is unknown. Atwater and Castle Peak have no tiers (3 and 1 seasons).
- **The gauge step.** SNOTEL reads in 0.1" steps, so a 3-day total is good to about 0.10" and the cuts are round numbers
  that events tie with. Of each gauge's notable-or-bigger cycles, 3 to 8 of 17 to 29 are within 0.10" above its notable cut
  (Copper 8 of 17, Targhee 7 of 23; mine), so which cycles count depends on the step for up to half of a gauge's list. Misses
  whose signal was within 0.10" under the cut: 0 to 3 a gauge and lead (mine). Undercatch is not tested.
- **Spacing.** A storm within five days of a bigger one (thirteen for 7-day windows) is not an event, on either side, by the
  climo rule. **Events share weather:** leads, the two window lengths and gauges in different regions are not independent.
- **Left out, counted:** six Grand Targhee signals and one Targhee 7-day cycle over observation gaps (the cycle of Dec 15–21
  2025, rare, signal 2.90"); two cycles at lead 5 on the one run-day missing in 2020–21 (1,086 of 1,087 run-days stored).

### What looked wrong (none changes a count above)
1. **False-alert events merge a gauge's own signals from successive runs,** by the rule (overlapping windows are one event).
   For 7-day windows that chains far: Utah's 45 signal rows become 9 events, one spanning 17 days and 11 rows (mine). A
   "split" alert can therefore be one gauge hit in one run and false in the next, not two gauges disagreeing. The 7-day
   alert cells are coarser than they look.
2. **The scorer's per-series false-alert table counts those repeats one by one** (Collins, 7-day, lead 3: 29 signals and 16
   "hits" against 15 notable cycles in those seasons). I did not use it; the per-gauge alert counts above are my merged recount.
3. **All 60,453 added SNOTEL station-days have a value.** The file's 51 blank days were there before the extension, in
   rows dated September 2024 and later (corrected Dec 17: the first draft counted them as added). The climo rule's 90% test decides which seasons count; the
   seasons admitted are in `q4_coverage.md` (19 to 47 a gauge). Older seasons are NRCS's record as served, not re-checked.
4. Known and unchanged: Tower's Blend point holds far less than the gauge (two-season section); here 5 of 29 notable cycles
   shown at lead 3 and 1 of 17 rare ones.

### Against the page's earlier statements (listed for rewording, none applied but the pointer in the page's header)
- **"Alta, 3 to 7 days … 'a storm is likely', not an amount"** (two-season and six-season bullets): agrees, from the other
  side. Nearly every notable cycle had a signal at three days; the amount reached the tier for a third.
- **"Said 1.00"+ at L1: stake 1.40" … not [low] above"** (six seasons): not contradicted, and it needs a companion sentence.
  Binned by the forecast, a big Blend number at Alta was about right; binned by what fell, the big cycles had carried about
  half their water at three days (Table Q4-3). Each cut is picked on one side; neither tests how well the Blend ranks storms (Limits).
- **"Cold NW flow, Little Cottonwood … cannot be tested"** (proposals 4 and 5): still cannot. The Collins list leans its way
  (Jan 2023, Dec 2023, Dec 2024 at 25–51% of what fell), but it is picked by what fell and has no flow bins: not evidence.
- **"Pooling hides Tower"**: agrees (above). **"The pre-patch column, and why not to use it"**: agrees at Utah, not shown at
  the Tetons.
- **Lead-time table, "4–6 days: agreement and trend matter more than any number"** (`model-trust.md`, applied Dec 15): this
  section fits it as a description (the Blend's tier at five days was right for a third of notable cycles at best) and adds
  no tag: the ladder is not met.

### Proposals (nothing edited)
1. **No rule card and no change to the notice bars.** No cell has passed the ladder: each failed the hold-out
   in force on Dec 16, and under the season-by-season check (`ROADMAP.md` §3, Dec 17; the page's last section) 11 share cells pass under the event-cell rule Aybars adopted Dec 18 (Table S4, the page's last section): descriptions, as this page fixes no pooled test for a share (Table S4's labels); none used by a card.
2. **For Aybars, a wording he may want in `pipeline/RARITY.md` or the scan, not applied:** at three to seven days the
   Blend's 3-day total under a tier cut is not a reason to hold back a WATCH; in six seasons it was under the notable cut
   for most cycles that verified notable, and under the rare cut for most that verified rare (not at the Teton gauges at
   three days: 7 of 11 shown; and at Alta not in the seasons since the patch, taken one by one: the page's last section). `ROADMAP.md` §3 already
   says to surface early; this is a description that agrees with it, tagged as such if used.
3. **A second cut for the scorer, written and reviewed before it is run because these results are seen:** tier each signal
   against the Blend's own history of 3-day totals at that lead and point (its 75th, 90th, 97th percentile) instead of the
   observed cuts. That asks whether the Blend ranks storms usefully when its amount is small, which is the question a
   notice rule needs and this run cannot answer.
4. **Scorer output, small:** per-gauge false alerts with successive runs merged; whether a split is across gauges or across
   runs; a co-located-only pool beside each regional row (the recounts above, made the scorer's).
5. **The plan's cross-check on whole HRES runs (two seasons) is not done;** and the scan's own lead time needs the `live/`
   logs and the kept ensemble runs. The season-by-season check on the cells with 20 events is in the page's last section. Retest the 2025–26 column's direction when 2026–27 is in the archive.

## Replay (blind, batch 1): our forecaster on 48 past issue days, against the resorts (PLAN §7; first reading, Dec 17 2026)
Rules: `research/PLAN.md` §7, fixed at main 55ec73c (PR 55) before any replay was run or scored and not changed here.
**§7 runs no test on this batch: every number below is a description, none is a finding under `ROADMAP.md` §3.**
What ran: 48 replays (36 main, drawn by NBM's own forecast with no observation read; 12 "surprise", picked on the
outcome and kept apart), 256 rows, forecaster `claude-fable-5-2` with the playbook at main 55ec73c, one fresh session
per replay reading only its packet folder (every files-read list checked by the coordinator). Four pilot replays (R01,
R02, R04, R06) were voided and rerun before any outcome was read, because the brief had not said SNOTEL water is
calendar days (`replay/void/README.md`). Order on `research-data` branch `replay-data`: picks and packets 3119ef6,
forecasts frozen 12d0b84, leak check 6fa7acb, scores 16f5613 (`replay/score/summary.md`, `public.csv`); scorer
`pipeline/replay.py` at 7ee6690. **A row** is one site and either report morning D+1 (lead 1) or mornings D+2 and D+3
summed (lead 2). **Hit** = the resort's report inside our low–high (stated as about 80%). **Bias** = our most likely
minus the report. **A slice** (3"+, 6"+, 12"+) holds rows where our most likely *or* the report reached the amount;
"both / forecast only / reported only" says which. **Units:** a storm is a run of consecutive 3"+ mornings in a region;
rows under 3" count one unit per replay, so "units" under a table mixes the two. **NBM** here is the raw NBM
snowfall from the 06z run of D on the same mornings; a row is *paired* only where that run's periods end on the stake's
report hour. "Mine": my recount, with its source; everything else is the scorer's summary.
**Rescored (Dec 17): the numbers to quote are the rescore's.** These scores were first made by the scorer at 7ee6690
(16f5613). ChatGPT's review of PR 63 then fixed five things, all on the NBM side of the pairing (commit 00584de). The
rows were rescored with the fixed scorer (`replay-data` d423dcb; forecasts unchanged since they were frozen at 12d0b84).
What moved: Copper's NBM snow rows are no longer paired (its 05:00 report time is not confirmed at the resort), and
NBM water p50 is paired only on single days (89 rows, NBM bias −0.03"), because the run's two-day periods are not
contiguous. Range hits, bias, mean miss and membership for our own rows did not move. Rescored "closer than NBM", main
set: all rows paired 80, ours closer 29, NBM 23, storms 18 / 13 / split 4, mean miss 1.6" against 1.7"; 6"+ paired 26,
13 against 13, storms 6 / 7 / 4, 3.8" against 3.8"; 3"+ paired 36, 20 against 16, 3.3" against 3.4"; 3"+ lead 2–3
paired 12, 7 against 5, 2.6" against 3.1"; seasons 2023–24 12–6, 2024–25 6–9, 2025–26 11–8. Surprise set: 17 against 8
of 28, 2.2" against 2.5". Where Table R2 and the text below give a "without Copper" column, that is the rescore's
row count; the units and mean misses in its other columns are the first scoring's.

### What this means for Aybars
- **Changes nothing today: no rule card, no range width, no weight on NBM.** This is the first look at how the
  method does against resort reports on storms it could not see the end of. It is one batch, one model, a thinner input
  set than a live brief (no OpenSnow or other experts, no ensembles or plumes, no NWS point forecast), and Colorado
  supplies 116 of the 184 main rows (five sites a replay against Utah's one; mine). Three things to carry into the next
  batch, each a description:
- **On snow, the method and the raw NBM came out level (description).** Rescored: paired 80, ours closer 29, NBM 23, mean miss 1.6" against 1.7"; 6"+ 13 against 13 of 26. First scoring, for the tables below: main set, paired rows (n=100 of 184): ours
  closer on 33, NBM on 30, 37 ties; units 17, 13, split 7; mean miss 1.6" each (without Copper, as the fixed
  scorer will have it: 29, 23 and 28 ties of 80; mine). All 37 ties are 0" called by both and 0"
  reported (mine). In the 6"+ slice (30 paired rows of 49; 17 of its 22
  storms have a paired row, mine): 14 against 16, units 6, 7, split 4, mean miss 3.9" against 3.8" (without Copper
  13 against 13 of 26; mine). On 59 of the 100
  paired rows our number was within 0.5" of NBM's (mine; rescore 43 of 80): for most rows the method passed NBM through.
- **Big days were under-called, by us and by NBM alike (description).** 6"+ slice, main set (n=49, 22 storms):
  both 21, forecast only 9, reported only 19; bias −2.4"; of the 17 misses, 13 were above our high end and 4 below our
  low end (mine). 12"+ (n=15, 10 storms; never graded): the resort reported 12"+ on 13 rows and our most likely reached
  12" on 3 of them. NBM did no better on the rows where it can be compared: of the 100 paired rows 25 reported
  6"+, and its number reached 6" on 12 of them, ours on 14 (mine; a count from the private rows). The slice takes rows
  from either side, and a "reported only" row is under-forecast by definition: what the table shows is that there were
  twice as many of those as "forecast only" rows, not a bias to correct.
- **The ranges: the all-rows 87% is padded by dry days; where it snowed they held less often than stated
  (description).** All rows 160/184 = 87%. Rows under 3" both ways hit 105/107 (mine), and 85 of the 184 rows were a
  reported 0" (84 hit; mine). In the 3"+ slice 55/77 = 71% (29 storms); in the 6"+ slice 32/49 = 65% (22 storms). No
  test is run and rows share storms, so "under 80%" is not established; the direction is the thing to test in batch 2.
- **The year-hiding did not work, and the check §7 set cannot separate anything.** 45 of 48 leak-check sessions named
  the right season, so `recognized` flags 45 and the sensitivity table is empty (2 rows). None of the 48 gave a
  remembered amount for a scored morning. Details and what it does and does not mean: "Leak check" below.
- **Not enough to fit a combining formula** (the design he approved: start from NBM, correct it, blend other
  inputs with stated weights, range from past misses). 22 storms at 6"+, 17 of them with a NBM pair. Proposal 5.

### Table R1: main set (36 replays), by the cuts §7 requires. Hit = report inside our range; membership = both / forecast only / reported only at 6"+
| Cut | Rows (units) | Range hit | Bias | Mean miss | 6"+ membership | 12"+ membership |
|---|---|---|---|---|---|---|
| All rows | 184 (57) | 160 = 87% | −0.6" | 1.6" | 21 / 9 / 19 | 3 / 2 / 10 |
| 3"+ slice | 77 (29 storms) | 55 = 71% | −1.6" | 3.4" | 21 / 9 / 19 | 3 / 2 / 10 |
| 6"+ slice | 49 (22 storms) | 32 = 65% | −2.4" | 4.3" | 21 / 9 / 19 | 3 / 2 / 10 |
| 3"+, lead 1 (one morning) | 35 (18) | 22 = 63% | −1.6" | 3.4" | 11 / 5 / 5 | 2 / 0 / 6 |
| 3"+, lead 2–3 (two mornings summed) | 42 (22) | 33 = 79% | −1.5" | 3.4" | 10 / 4 / 14 | 1 / 2 / 4 |
| Stratum storm (NBM said 0.50"+ water) | 78 (23) | 64 = 82% | −0.9" | 2.5" | 17 / 8 / 14 | 3 / 2 / 8 |
| Stratum light (0.10–0.50") | 61 (23) | 52 = 85% | −0.7" | 1.4" | 4 / 1 / 5 | 0 / 0 / 2 |
| Stratum dry (under 0.10") | 45 (11) | 44 = 98% | 0.0" | 0.3" | 0 / 0 / 0 | 0 / 0 / 0 |
| Season 2023–24 (late Jan to Mar only) | 60 (19) | 48 = 80% | −1.4" | 2.0" | 6 / 2 / 8 | 1 / 1 / 6 |
| Season 2024–25 | 58 (18) | 50 = 86% | −0.2" | 1.6" | 9 / 4 / 8 | 1 / 1 / 0 |
| Season 2025–26 | 66 (20) | 62 = 94% | −0.3" | 1.2" | 6 / 3 / 3 | 1 / 0 / 4 |

Eight main rows are unscorable (a morning not reported: Arapahoe Basin 4, Grand Targhee 4). No row has a lead past 3, by
design. Range hit reweighted to each stratum's share of all 894 eligible issue days (storm 0.45, light 0.20, dry
0.35): 88%, the same padding as the all-rows figure. The lead-2 row is a two-morning sum with a wider range, so the
two lead rows are not one forecast seen at two distances. By region (mine, from `public.csv`): Utah 21/24, Jackson
38/44, Colorado 101/116; in the 6"+ slice Utah 5/7, Jackson 13/17, Colorado 14/25, and 14 of the slice's 19 "reported
only" rows are Colorado's (Winter Park 4, Snowmass 3, Arapahoe Basin 3, Copper 2, Steamboat 2). Seven of those 19 sit at
Winter Park and Snowmass, whose report clock is not confirmed (`obs.json`); without those two sites the slice is 29/40
with 20 / 8 / 12 (mine).

### Table R2: closer than NBM, main set. Rows ours closer – NBM closer (paired rows; the rest are ties); units closer / not / split; mean miss ours against NBM's on the paired rows. Columns 2–5 are the first scoring (v1, 16f5613), kept as history; last column (mine, `public.csv`): the rows without Copper, as the rescore (d423dcb) pairs them
| Cut | Paired rows | Rows | Units | Mean miss | Without Copper: rows (paired) |
|---|---|---|---|---|---|
| All rows | 100 | 33 – 30 | 17 / 13 / 7 | 1.6" against 1.6" | 29 – 23 (80) |
| 6"+ slice | 30 | 14 – 16 | 6 / 7 / 4 | 3.9" against 3.8" | 13 – 13 (26) |
| 3"+ slice | 44 | 23 – 21 | 10 / 9 / 4 | 3.3" against 3.3" | 20 – 16 (36) |
| 3"+, lead 1 | 28 | 14 – 14 | 7 / 7 / 4 | 3.4" against 3.2" | 13 – 11 (24) |
| 3"+, lead 2–3 | 16 | 9 – 7 | 5 / 4 / 0 | 3.1" against 3.4" | 7 – 5 (12) |
| Stratum storm | 46 | 18 – 20 | 5 / 7 / 6 | 2.2" against 2.2" | 16 – 15 (36) |
| Stratum light | 29 | 11 – 8 | 8 / 5 / 1 | 1.7" against 2.0" | 10 – 6 (24) |
| Stratum dry | 25 | 4 – 2 | 4 / 1 / 0 | 0.3" against 0.2" | 3 – 2 (20) |
| Season 2023–24 | 32 | 16 – 8 | 10 / 3 / 1 | 1.7" against 1.9" | 12 – 6 (24) |
| Season 2024–25 | 32 | 6 – 11 | 1 / 4 / 3 | 1.5" against 1.3" | 6 – 9 (27) |
| Season 2025–26 | 36 | 11 – 11 | 6 / 6 / 3 | 1.6" against 1.7" | 11 – 8 (29) |

- **Which rows have a pair.** 84 of 184 do not (104 once Copper's 20 go): Winter Park and Snowmass never (48 rows, no
  confirmed report clock),
  and most lead-2 rows (30 of 90 paired against 70 of 94 at lead 1; mine), because the run's 6-hour periods do not end
  on the report hour. Alta's lead-2 row is never paired. So this is mostly a lead-1 comparison at six sites.
- **The seasons point three ways** (ours ahead in 2023–24, NBM in 2024–25, level or just ahead in 2025–26, with or without Copper). Under the
  season-by-season idea of `ROADMAP.md` §3 that is no direction; it is not that check, which needs a test first.
- **By site, the level total hides two opposite lumps (mine, `public.csv`; mean misses from the private rows as
  aggregates).** Jackson Hole: ours closer 11, NBM 3 (19 paired; 2.0" against 3.0"). Alta: ours 2, NBM 6
  (12 paired, all lead 1; 2.5" against 1.7"; our mean bias −1.9" against NBM's −0.4"). The rest together: 20 – 21 (16 – 14 without Copper).
  Jackson Hole here is the resort headline, not the Rendezvous Bowl stake the live scorer uses (Limits). Without
  Jackson Hole and Steamboat, the two sites scored on a headline: 15 – 22 (61 paired; 11 – 15 of 41 without Copper
  too). Each site is 12 to 20 rows: no site statement is supported.
- **When the method moved off NBM on a 6"+ row (rescore, 26 paired rows; ChatGPT's join and the PR backstop's agree).**
  Where ours was the lower number it was closer on 5 and further on 8; where higher, closer on 8 and further on 5
  (13 rows each, storms shared; first scoring: 5–10 and 9–6 of 30). A pointer for batch 2, nothing more.
- **NBM's own bias on the same rows (mine, private rows, aggregates):** all paired −0.5" (ours −0.7"), 6"+
  paired −1.6" (ours −2.3"). Membership at 6" on the 100 paired rows: NBM 12 / 4 / 13, ours 14 / 5 / 11.

### Table R3: the eight main-set lead-1 rows in the 12"+ slice (single report mornings, already public in `stakes/`; our call from `replay/forecasts.csv`)
| Replay, issue day, stratum | Site | Our most likely [range] | Reported | In range | Closer than NBM |
|---|---|---|---|---|---|
| R05, Feb 24 2026, storm | Jackson Hole (headline) | 14" [8–22] | 14" | yes | yes |
| R05, Feb 24 2026, storm | Grand Targhee | 11" [6–18] | 19" | no | no |
| R06, Jan 1 2026, storm | Alta | 8" [4–13] | 13" | yes | no |
| R13, Feb 11 2026, light | Jackson Hole (headline) | 6" [3–10] | 16" | no | yes |
| R19, Feb 6 2024, storm | Jackson Hole (headline) | 4" [1.5–8] | 13" | no | no |
| R24, Feb 27 2024, storm | Snowmass | 3.5" [0.5–8] | 17" | no | no pair |
| R33, Mar 6 2026, light | Alta | 4" [1–9] | 12" | no | yes |
| R37, Mar 6 2025, storm | Alta | 13" [8–20] | 18" | yes | no |

Seven of the eight were reported above our most likely by 5" or more, and five above the top of the range. The other
seven 12"+ rows are two-morning sums (not printed: §7): reported only 4 (1 in range), forecast only 2, both 1.

### The surprise set (12 replays, picked on the outcome: NBM p50 under 0.50" and a public 6"+ morning in D+1 to D+3). Never pooled
- **Rows 64 (22 units): range hit 51/64 = 80%, bias −1.3", mean miss 1.8".** 3"+ slice (n=33, 12 storms): 21/33 = 64%,
  bias −2.5", mean miss 3.2". 6"+ slice: 17 rows, 12 storms, thin, counts only: both 4, forecast only 0, reported only
  13; hit 8 of 17 (mine). 12"+: one row, reported only. By season: 2024–25 20/26, 2025–26 16/20; 2023–24 thin (18 rows).
- **The method mostly did not see these coming:** in 3 of the 12 replays did any site's most likely reach 6" (mine).
  That is what the set was built to probe: a morning NBM had low. It says the thin packet plus the playbook
  rarely found what NBM missed; it cannot say how often such mornings happen (they were picked because they did).
- **Closer than NBM: rows 19 – 10 (34 paired; 5 ties), units 9 / 5 / 2, mean miss 2.1" against 2.3";** 3"+ slice
  13 – 9 (22 paired), 3.1" against 3.4". Without Copper (mine): 17 – 8 of 28, and 12 – 7 of 19. The set is chosen where NBM was low, so anything that says more than
  NBM is favoured here; on the 10 paired 6"+ rows both numbers were under the report every time (mine).

### Water against SNOTEL, and NBM's own range beside it
- **Ours, main set: 157/178 = 88% inside the range, bias −0.07"; NBM's p50 bias −0.08" on the same 178 rows**
  (lead-2 rows: its two days' p50s added, which scorer 00584de no longer pairs: 89 rows after a rescore). Surprise set: 50/58, −0.06" and −0.07" (rescore: NBM −0.02" on its 29 single-day pairs). Fourteen main rows and six surprise
  rows have no water score (no SNOTEL value for the window: Snowmass 12, Grand Targhee 8; mine).
- **NBM's p10–p90, one day at a time (main): 64/89 on day 1, 60/89 on day 2, 68/89 on day 3** (surprise: 21, 20
  and 18 of 29). **These are not the same rows as ours:** half of our 178 are two-day sums, where NBM has no
  range (daily percentiles do not add). Its day is 06Z to 06Z against SNOTEL's 08Z to 08Z (two hours early; four
  hours late on day 3).
- **Like for like, day 1 only (mine, `public.csv`): ours 84/89, NBM's 64/89;** both in on 63 days, ours only on
  21, NBM's only on 1. **Not evidence that our water range is the better one.** The gauges read in 0.1" steps and
  the value is a mean of the site's stations; our ranges are written in tenths (median width 0.10", mean 0.28"), the
  NBM's go to thousandths (median 0.03", mean 0.23"; zero width on 35 of the 89 days; `forecasts.csv`,
  `baseline.csv`). Of NBM's 25 day-1 misses, 13 were by less than one gauge step (mine, private rows, a count).
  Mean miss of the most likely on those 89 days: ours 0.09", NBM's p50 0.07"; on the two-day rows 0.22" against
  0.23" (n=89; mine, aggregates).
- Our two-day water rows hit 73/89 (mine), 12 of the 16 misses above the range.

### Leak check: what the sessions knew (`replay/leak/`, one line per replay; my reading of the 48 lines)
- **45 of 48 named the right season** (34 of 36 main, 11 of 12 surprise); the three that did not all guessed with low
  confidence. Of the 45, **26 cite a calendar clue left in the packet** (20 a weekday or weekend reference in the NWS
  discussion or the day numbering, 6 the Feb 29 leap day, 1 an equinox time; one cites two). The other 19 cite none:
  9 are low-confidence guesses, 4 recognised the period itself (R09, R23, R44, R46), and 6 give other reasons or
  none (snowpack levels, discussion content, the wider pattern). The scrubber does replace weekday names with day numbers;
  "weekend", "next week" and a few "Sun" headers got through.
- **11 said they recognised the period** (8 main, 3 surprise). **None of the 48 gave a number for a scored morning.**
  Seven described the general character of the scored days, or of the week they fall in, without amounts (R09, R12,
  R23, R24, R26, R45, R46: a dry spell, a front that day, a warm and windy cycle); one of them (R46, surprise) recalled
  northern Utah drying out where Alta has a public 6"+ morning on day 1. The rest recalled nothing, or only storms outside days 1 to 3.
- **§7's snow-guess column was never filled** (blank in all 256 scorer-input rows), so the summary's "within 20%: 0" is
  "not computed", not "none". My recount from the private sums, counts only: the leak session's packet-only guess at
  the stratifier's site was within 20% of the three-morning report in 12 of 31 main replays (3 of them 0" for 0"; 2
  more named another site, 3 are unscorable) and 2 of 12 surprise; the forecaster's own numbers on the same definition,
  13 of 33 and 3 of 12. The memory-check sessions were no closer than the forecaster.
- **What this means.** Knowing the year is not knowing the outcome, and nothing here shows a session remembering a
  resort's number. **What it does not mean:** that memory played no part. The check is the model's own report of what
  it remembers, made in a different session from the forecast; a forecaster that has worked out the year could draw on
  a vague memory of that winter without reporting one; and with 45 of 48 flagged there is no unflagged group to compare
  against (the three unflagged replays hold 6 main and 4 surprise rows). So batch 1 has no leak-free reading at all.
- **`in_sample` alone (27 of 48: 19 main, 8 surprise), the one split left (mine, `public.csv`; decides nothing).** Main
  set, in-sample against not: range hit 80/90 against 80/94; 6"+ slice 18/26 against 14/23; closer than NBM
  12 – 17 against 21 – 13. No sign in this batch that replays near a filed case did better; if anything the reverse
  on NBM comparison.

### What this batch can and cannot support
- **Can:** a description of one model's reading of a thin packet through the playbook at 55ec73c, against resort
  reports, with its size; the next batch's size and the test to fix before it; the leak-check redesign.
- **Cannot:** any statement that the method is better or worse than NBM, at any site, lead or season; any
  statement that the ranges are too narrow (no test; 22 storms where 30 are asked); any correction, weight or range
  width; anything about a live brief, which reads experts, ensembles and the NWS point forecast; anything about
  GO/WATCH/SKIP, which was logged and not scored (`TODO.md` D); any lead past 3 days.

### Limits
- **Two sites are not scored as the live scorer scores them.** The private record holds resort headlines only, so
  Jackson (JHRV) and Steamboat (STORM) are scored on the Jackson Hole and Steamboat headlines, not Rendezvous Bowl and
  the summit stake (48 of 184 main rows, 16 of 64 surprise). The Jackson headline leans to the snowier of two plots
  (short-range section). Decided at scoring, after §7 was fixed: a deviation.
- **Winter Park and Snowmass have no NBM snow row** and no confirmed report clock: their mornings may not be the 24
  hours our row means, and a quarter of the main rows (48) cannot be compared with NBM. Copper joins them under
  scorer 00584de (its 05:00 is not confirmed at the resort): 72 of 184.
- **Resort reports are whole inches from the resort;** a 0" call on a 0" morning is a hit and a tie.
- **Rows share storms and replays.** A Colorado replay is ten rows from one day's weather.
- **The draw is storm-heavy** (15 storm, 12 light, 9 dry of 36); 2023–24 has 56 eligible days of 122 (late January on).
- **Slices and statuses are a mirror of PR 51 at scorecard/slices bbbe98b,** not merged code. If PR 51 merges with
  other definitions the summary is rerun, and this section with it.
- **One model, one playbook version, partly written from these seasons;** 27 of 48 replays are `in_sample`.

### What looked wrong (item 1 changes NBM comparison; the rest change no count above)
1. **The first scores were made before the scorer's last fix** (16f5613, scorer 7ee6690). Rescored at d423dcb: see
   "Rescored" in the section header.
2. **The snow-guess leak column is empty and prints as 0** (above). The scorer should print "not computed".
3. **"Independent storms/replays" mixes two units** (storms for 3"+ rows, one per replay for the rest), so the
   all-rows and stratum "storm" counts are not storms. The 3"+, 6"+ and 12"+ rows are storms only.
4. **The coordinator's brief said almost all 45 seasons were named from calendar clues.** The leak lines support 26;
   19 cite none (above). The conclusion (the year was not hidden) stands.
5. **One leak session (R26) listed the output folder's file names;** it says it opened none. Self-reported.
6. **Observed amounts:** the 23 in the first scoring's `public.csv` (v1) all match the public `stakes/` file (resort,
   morning, amount; mine); the rescore's `public.csv` prints none (0 of 256 rows), and Table R3's eight amounts match
   `stakes/`. Nothing private is printed.

### Against the page's earlier statements (listed for rewording, none applied)
- **Header caution, "none is any one gauge's, still less a resort's":** this section is the first on the page scored
  against resort reports for our own numbers; it changes no gauge statement.
- **"Said 1.00"+ at L1 … not [low] above" (six seasons) and question 4's "it was the size that fell short":** the
  replay's NBM snow leans the same way as question 4 on rows picked partly by what fell (6"+ paired bias −1.6", n=30;
  13 "reported only" rows of 100). Same caveat as there: picked on one side; no bias established.
- **"Alta, description only: the reverse below a foot" (HRRR ran low at the Collins stake):** not tested here (no HRRR
  row is scored), but our own Alta rows lean low too (bias −1.3", n=24; 6"+ slice 5 both, 2 reported only, n=7). Thin.
- **Trial card "Long cold NW flow at Alta: lean on the RRFS mean" (`model-trust.md`, observed):** no RRFS in a packet,
  so untested; the Alta lump above (ours lower than NBM and further off, 12 rows) is not evidence for it or
  against it, and no flow cut exists.
- **Night-before and short-range readings:** untouched; no replay row isolates a model run.

### Proposals (nothing edited)
1. **Rescore: done at d423dcb** (header, "Rescored"). **No rule card, no change to a brief's range or to NBM's weight:** batch 1 is a description by §7.
2. **Batch 2, sized from this one (my arithmetic).** The 6"+ slice gave 22 storms from 36 replays: one per storm-stratum
   replay (15 of 15), 7 from 12 light, none from 9 dry. Batch 1 has been read, so batch 2 should stand alone: 30
   storms at 6"+ needs about 50 replays at this mix, and about 65 if each storm must have a NBM pair (17 of 22 did).
   Fewer if Winter Park's and Snowmass's report clocks are confirmed first (`DECISIONS.md` Dec 17 already asks) and if
   the baseline can pair lead-2 mornings. Keep some dry days: they are where a false alarm would show.
3. **Fix the test in §7 before batch 2 is drawn** (full review). It has to match the stratified draw and count storms,
   not rows. Candidates to write down: (a) range coverage in the 6"+ slice against 80%, as a storm-clustered share (or a storm bootstrap), not a per-storm
   majority vote (three independent rows each at 80% give a majority 89.6% of the time; ChatGPT, Dec 17); (b) ours
   against NBM on paired 6"+ rows, per storm, with the direction of our move off NBM as a declared second
   cut; (c) the season-by-season check as §3 words it. Name which is primary before the draw.
4. **The leak check.** Either hide the year properly (scrub "weekend", "next week", week-position phrases and the
   "Sun" headers; draw no issue day whose packet window holds Feb 29; drop equinox and solstice times), or accept
   that a season can be inferred from snowpack and discussion format anyway and change `recognized` to "gave an amount
   or the character of the scored days from memory" (7 of 48 here on character, 0 on amounts). I recommend the second
   with the cheap scrubs of the first: 19 sessions got the season with no calendar clue. Fill the snow-guess column.
5. **A combining formula: batch 1 is not enough to fit one, and the replay is the wrong data to fit it on.** It has 100
   paired rows, 30 at 6"+, from 17 storms and six sites, with the seasons pointing three ways. The formula's parts
   do not need a forecaster: NBM's correction and the weights on other models can be fitted on the stored
   archive against the resort record (six seasons; the short-range section's 3"+ cells hold hundreds of site-days), and
   the range from that formula's own past misses, under `ROADMAP.md` §3's season-by-season check. The replay's job is
   then the test: formula, forecaster and raw NBM on the same batch-2 rows, formula frozen first. For a range built
   from the *forecaster's* misses instead, a 10th and 90th percentile needs on the order of 100 storms a slice (30
   storms puts three in each tail; my arithmetic), which is four to five batches of this size.
6. **Score Jackson and Steamboat on the live scorer's stakes** if those records can be added to `private/`; until
   then say "headline" beside every Jackson and Steamboat replay number.
7. **Scorer output, small:** "not computed" for an empty leak column; storms and replay units printed apart; a
   by-site and by-region block; the day-1 water rows like for like with the gauge-step count beside them; the 6"+
   slice without the unconfirmed-clock sites (the recounts above, made the scorer's).
8. **Worth a look before batch 2, not a finding:** on paired 6"+ rows where the method went under NBM it was further
   off on 8 and closer on 5 (rescore; above it, closer 8 and further 5), and at Alta it sat a mean 1.5" under NBM on lead-1 mornings
   (12 rows). If batch 2 repeats it under the fixed test, the playbook is pulling big days down.

## Replay (blind, batch 2): the combining formula, our forecaster and raw NBM on 60 past issue days (PLAN §7 "Batch 2", §8 step 8; first reading, Dec 20 2026)
Rules: `research/PLAN.md` §7 "Batch 2" and §8, fixed before the draw, any fit or any batch 2 row, and not changed
here. **Unlike batch 1, this batch runs a test, with one primary statistic named in advance (T1).** What ran: 60
replays (20 per region; 11 storm, 6 light, 3 dry each; 2023-24 holds 11, 2024-25 25, 2025-26 24; mine, `picks.csv`),
320 rows, four row sets on the same rows: the forecaster (`claude-fable-5-2`, playbook at main 33247b4, packet
`replay-v2`, one fresh session per replay), raw NBM (the 06z run's own snowfall), the formula (`formula-v1`, written
by script from each frozen packet's block with the coefficient set that never saw the row's season) and F0 (raw NBM
carrying the formula's range table, for the range cut only). Order on `replay-data`: formula frozen 90379ed (manifest
sha256 `38d7a141b69176657b934bff5408c4b2afe1cd809db096e051e260effdc43dbb`), draw 64da468, packets c829977, session
briefs 04ef731, forecasts 0dc4344, leak forms 403298b, formula rows bcb5da7, NBM baseline 8600860, score 87c4f41
(`batch2/score/summary.md`, `public.csv`); scorer `pipeline/replay.py` at main 33247b4. **Every number below is the
scorer's summary at 87c4f41 unless marked "mine"** (my recount, with its source; none uses the private record).
**T** = one forecast's absolute error minus the other's, in inches, averaged within a replay, replays weighted to
batch 2's eligible days, with a 90% interval from 10,000 resamples of storm clusters (issue days within 2 days,
chained). Below 0 means the first-named forecast was closer. **T1** = formula against raw NBM; **T2** = formula
against the forecaster. **A slice** (3"+, 6"+) holds a row if the report or either of the two compared numbers
reached the amount. **Verdict sites:** Alta, Jackson Hole, Grand Targhee, Steamboat, Arapahoe Basin (Jackson Hole and
Steamboat on the resort headline); Winter Park, Snowmass and Copper are printed beside and enter no verdict. **A
pair** is a row where NBM's snowfall periods end exactly on the report hour. All of it is on archive NBM v4.1 to
v4.3 and a thin packet (no experts, ensembles, plumes or NWS point forecast).

### What this means for Aybars
- **Nothing in a brief changes, and the formula's number is dropped.** The corrected-NBM number was no closer to
  the resort reports than NBM's own snowfall: T1 +0.06" [−0.21, +0.34] on 81 rows in 29 storm clusters. The plan
  named this outcome in advance as result 2, "no better than NBM" (the interval holds 0 and sits within half an inch
  of it, half an inch being a whole-inch report's rounding), and says what follows: the formula's number is dropped.
  It was not shown *worse* than NBM either; the two are the same within about a third of an inch.
- **Nearly half of that test was a forced tie, and you should know it.** For the 2024-25 replays the fit that left
  2024-25 out chose rung F0, which is raw NBM, so on those rows the formula *is* NBM (35 of the 81 rows, 18 of 42
  replays). That is the recipe the plan set (§8: rungs may differ between sets, and "the formula" is the recipe), so
  the result stands as named. In the two seasons where the formula's number did differ, its estimate fell on NBM's
  side of 0 both times, with intervals that hold 0. Nothing here points to an edge the tie hid.
- **The range table is not taken either.** The formula's range was too narrow by the plan's rule (71% of reports
  inside, interval [63%, 80%], upper end 79.6% unrounded; mine). NBM with the table's range (F0) held 77% [69%, 84%],
  not too narrow, but both table ranges scored worse than the forecaster's own range on the paired interval score.
  The plan's condition for "take the brief's range from the table" needs both; neither table meets it.
- **On these rows the forecaster's number was closer than the formula's, and its ranges held about as stated
  (84% [78%, 90%]). Neither can be called clean.** A separate memory check on each packet said it recalled the
  character of the scored days in 40 of 60 replays and guessed the season right in 58 of 60. Only 6 replays with
  slice rows are free of both flags (5 clusters), too few to compare. The plan names no finding in the forecaster's
  favour, and none is claimed here: these are numbers from a test the model may partly have remembered the answers
  to. The live scorecard is the only place this can be seen cleanly.
- **Your priority, narrower ranges that are still honest (`DECISIONS.md`, Dec 20): this batch offers no route to
  it.** The table's ranges were wider than the forecaster's on the same rows (median width 10.3" and 10.7" against
  8.3", 118 rows; mine, from the forecast files) and held the report less often. The forecaster's ranges were not
  shown too narrow, which is not the same as shown right, and the memory caveat applies to them too.
- **The standing answer you gave on the evening of Dec 19 does not trigger.** You said yes to logging the formula as
  a scored model row beside the brief *if the batch read "not decided"* (`DECISIONS.md`, Dec 20). It read "no better
  than NBM", which the plan answers with "dropped". Whether to log it anyway is a new question (proposal 2).

### Table B1: the primary and its checks (`summary.md`, 87c4f41). T in inches, 90% interval; below 0 = the first-named was closer
| Comparison | Slice | T [90% interval] | Rows / replays / clusters |
|---|---|---|---|
| **T1, formula against raw NBM (primary)** | 3"+ union, paired rows | **+0.06 [−0.21, +0.34]** | 81 / 42 / 29 |
| T1 | 6"+ union, paired rows | +0.17 [−0.22, +0.56] | 52 / 32 / 23 |
| T2, formula against forecaster | 3"+ union | +0.65 [+0.21, +1.21] | 118 / 49 / 32 |
| T2 | 6"+ union | +1.02 [+0.46, +1.74] | 78 / 40 / 27 |
| T1, season 2023-24 | 3"+ | +0.16 [−0.90, +1.41] | 15 / 8 / 5 |
| T1, season 2024-25 (formula = raw NBM) | 3"+ | +0.00 [−0.00, +0.00] | 35 / 18 / 11 |
| T1, season 2025-26 | 3"+ | +0.09 [−0.42, +0.52] | 31 / 16 / 13 |
| T2 without recognized and in_sample replays | 3"+ and 6"+ | not separable | 5 clusters (under 20) |

- **Result 2, checked against the plan's wording, not only the scorer's label.** Result 1 needs T1's interval
  wholly below 0: it is not (upper end +0.34). Result 2 needs T1's interval to hold 0 or lie above it, and to lie
  wholly above −0.5": [−0.21, +0.34] does both. `result_label` in the scorer tests exactly that (upper end at or
  above 0, lower end above −0.5). So the scorer's line, "Result 2: no better than NBM", is the plan's result 2.
- **What result 2 means under the plan:** "The formula's number is dropped; F0's range is still read (cut a)." It
  is not result 3, so no practical reading is printed, and the one step result 3 allowed (the scored shadow row) is
  not what the plan attaches to this outcome.
- **Season check (`ROADMAP.md` §3, as §7 words it for T1): does not pass,** and only result 1 needed it. All
  three seasons count (2023-24 with 15 rows from 5 clusters); none is below 0.
- **Row counts, for scale only (mine, `public.csv` flags; rows, not the plan's statistic):** of the 81 T1 rows the
  formula was closer on 19, NBM on 31, and 31 tie. Outside 2024-25 (46 rows, no ties): 18 against 28. In the 6"+
  slice (52 rows): 8 against 20, 24 ties.

### The 2024-25 rows: what was tested (a fact about the test, not a defence of the formula)
- **Three of the four coefficient sets chose rung F2; the set without 2024-25 chose F0** (`formula/summary.md`,
  90379ed: there F2's pooled left-out error was 3.8% under F0's, 1.645" against 1.711", short of the 5% bar; in the
  other sets 5.2% to 5.6%). §8 fixed this in advance: "Rungs may differ between sets, which is reported; 'the
  formula' in §7 is this recipe." So every 2024-25 replay's formula row is NBM's number with the table's range (132
  of the 320 formula rows are rung F0; mine, `formula_rows.csv`).
- **What it does to T1.** 35 of 81 slice rows (18 of 42 replays, 11 of 29 clusters) contribute a difference of
  zero. They cannot show the formula better or worse; they pull T toward 0 and narrow its interval. The plan's own
  power note said result 2 "needs its lower end within half an inch of 0 and may be out of reach". It was reached,
  with the forced ties helping. T1 on the 46 rows where the formula differs is not printed pooled and cannot be
  computed from the public files; by season it is +0.16" [−0.90, +1.41] and +0.09" [−0.42, +0.52]. The 2023-24
  interval alone reaches past −0.5".
- **What that does not license:** "the formula was not really tested", or a rerun with F2 forced on 2024-25. The
  recipe was the thing under test, and a recipe that hands back raw NBM for one season in three is part of what
  "no better than NBM" describes. The set a live brief would use (`all`) is F2; it was never scored on rows it had
  not seen, by design.
- **The size the fit itself promised was small.** On the fit rows F2's left-out error was 1.636" against F0's
  1.726" (set `all`, every row, dry days included): about a tenth of an inch. T1's interval is about ±0.3" wide, so
  this batch could not have seen an edge of that size; it can say any edge on these rows is under half an inch.

### Table B2: cut (a), ranges (secondary; `summary.md`). Coverage = report inside the range, stated as about 80%. "Too narrow" = coverage interval wholly below 80%. Interval score: paired against the forecaster, 3"+ union, 118 rows / 49 replays / 32 clusters; above 0 = the table range scored worse
| Row set | Coverage, rows its own most likely put at 3"+ | Rows / replays / clusters | In the three-way 3"+ union (84 rows, 29 clusters; lowered by membership) | Interval score against the forecaster |
|---|---|---|---|---|
| Forecaster | 84% [78%, 90%] | 105 / 48 / 31 | 85% [77%, 92%] | (the reference) |
| Formula | 71% [63%, 80%]; **too narrow** | 91 / 43 / 28 | 75% [66%, 83%] | +3.85" [+1.60, +6.73] |
| F0 (raw NBM, table range) | 77% [69%, 84%] | 88 / 43 / 28 | 81% [73%, 89%] | +3.56" [+1.48, +6.27] |

- **The plan's condition for a range proposal:** "A table range that is not too narrow and whose interval-score T
  lies wholly below 0 supports a proposal to take the brief's range from the table." Formula: fails both (too
  narrow; interval score wholly above 0). F0: not too narrow, but its interval score is wholly above 0, so it fails
  the second. **Not met for either; no range proposal follows.**
- **"Too narrow" for the formula is at the margin.** The printed upper end is 80% by rounding. My recount with the
  scorer's own `stat` on the public hit flags and the formula's own numbers gives 71.2% [62.6%, 79.6%] on the same
  91 rows, 43 replays and 28 clusters: under 80% by four tenths of a point, so the label is the rule's, narrowly. Raw
  counts (mine, unweighted): formula 64 of 91, F0 68 of 88, forecaster 87 of 105.
- **The forecaster's range was not too narrow** (interval [78%, 90%] holds 80%). The plan defines no "shown right",
  and the leak check below applies to this number.
- **Width, forecast files only (mine):** on the 118 T2 rows the median range width was 8.3" for the forecaster,
  10.3" for the formula and 10.7" for F0 (means 9.8", 11.4", 11.7"). The table was wider and held less often.
- **Not tested here:** the table's odds of 6", 12" and 18"+, and its likely band (25th to 75th). No cut scores
  them, so nothing above says they hold or fail.

### Cut (b): 6"+ and 12"+ membership, three-way union (a description; needs an NBM pair, so no Alta or Targhee lead-2 row and no lead-2 row in daylight time)
- **6"+ (53 rows): forecaster both 32, forecast only 5, reported only 14; formula 31 / 5 / 15; NBM 32 / 6 / 14.**
  The three are alike. Each reached 6" on about two thirds of the rows the resort reported at 6"+ (32, 31 and 32 of
  46; mine, both plus reported only). The slice takes rows from either side, so "reported only" outnumbering
  "forecast only" is what batch 1 saw too and is not a bias by itself.
- **12"+ (22 rows; never graded): forecaster 8 / 3 / 9, formula 9 / 2 / 8, NBM 10 / 2 / 7.** Thin; no finding.
- The formula's big-day terms (r6, r12) did not change the membership counts against NBM's.

### Cut (c): the forecaster's move off NBM, 6"+ paired rows (T = forecaster against NBM)
- **Where its number was 0.5"+ under NBM's: T −0.22" [−1.56, +1.00]; 24 rows, 17 replays, 12 clusters.**
- **Where 0.5"+ over: T −0.97" [−1.56, −0.33]; 17 rows, 14 replays, 13 clusters.**
- **What the plan lets this say.** It names one finding only: "the playbook pulls big days down", and only if the
  under group's interval is wholly above 0. It holds 0, with the estimate on the forecaster's side. **Not claimable:
  that the playbook pulls big days down.** Batch 1's pointer (further off on 8 of 13 rows when under NBM) did not
  repeat under the fixed test, so the cold arm the plan kept as "the follow-up if cut (c) fires" is not called for.
- **The over group's interval is wholly below 0** (the forecaster was closer than NBM where it went above it). The
  plan names no finding for that group, so this is a description. It is also the cut where memory would show first:
  a session that recalls "a big cycle" would raise its number on exactly these rows. That is a possibility the leak
  check cannot rule out, not something shown. The sensitivity table holds 2 rows in each group.

### Table B3: cut (d), seasons, regions, leads and sites, 3"+ slices (descriptions; `summary.md`). Cell: T [interval], rows / clusters
| Cut | T1, formula against NBM | T2, formula against forecaster |
|---|---|---|
| Season 2023-24 | +0.16 [−0.90, +1.41], 15 / 5 | +0.83 [+0.24, +1.53], 22 / 6 |
| Season 2024-25 (formula = raw NBM) | +0.00 [−0.00, +0.00], 35 / 11 | +0.79 [+0.00, +2.03], 51 / 13 |
| Season 2025-26 | +0.09 [−0.42, +0.52], 31 / 13 | +0.40 [−0.17, +1.00], 45 / 13 |
| Utah (Alta only) | +0.16 [−0.35, +0.61], 10 / 10 | +1.77 [+0.16, +3.71], 22 / 14 |
| Jackson | −0.27 [−0.71, +0.08], 34 / 16 | +0.00 [−0.50, +0.43], 51 / 18 |
| Colorado (Steamboat, Arapahoe Basin) | +0.36 [−0.02, +0.78], 37 / 16 | +0.58 [+0.10, +1.02], 45 / 17 |
| Lead 1 (one morning) | +0.19 [−0.15, +0.55], 43 / 22 | +0.66 [+0.12, +1.31], 44 / 22 |
| Lead 2 (two mornings summed) | −0.07 [−0.35, +0.18], 38 / 20 | +0.91 [+0.31, +1.68], 74 / 31 |
| Jackson Hole (headline) | −0.17 [−0.66, +0.26], 25 / 16 | +0.30 [−0.22, +0.80], 27 / 17 |
| Grand Targhee | −0.39 [−1.24, +0.20], 9 / 9 | −0.35 [−1.07, +0.24], 24 / 16 |
| Steamboat (headline) | +0.45 [+0.03, +0.86], 21 / 15 | +0.98 [+0.22, +1.66], 25 / 17 |
| Arapahoe Basin | +0.37 [−0.15, +1.16], 16 / 13 | +0.09 [−0.23, +0.42], 20 / 15 |
| *Beside:* Winter Park | no rows | +0.13 [−0.28, +0.53], 20 / 14 |
| *Beside:* Snowmass | no rows | −0.28 [−1.03, +0.55], 16 / 12 |
| *Beside:* Copper | no rows | +0.44 [+0.08, +0.79], 18 / 14 |

- **These are descriptions by the plan; none is a finding and none supports a site rule.**
- **Steamboat's T1 interval is wholly above 0** (NBM closer than the formula; 21 rows, 15 clusters). It is one of
  twelve T1 intervals in this table, and at 90% about one in ten would exclude 0 by chance alone (my arithmetic).
  Steamboat is scored on the headline, and the fitted scale there pulls NBM down (k 0.75 and 0.80 at lead 1 in the
  two F2 sets used; `formula/summary.md`). A pointer for the live card, no more.
- **Regions point two ways on T1:** the estimate is on the formula's side at Jackson (both Teton sites) and on
  NBM's in Colorado and Utah; every regional interval holds 0. That is no direction.
- **T2 leans to the forecaster in most cells** (not at Targhee or Snowmass; level at Jackson as a region). In
  2024-25, where the formula is raw NBM, T2 is in effect the forecaster against NBM's number on every scorable row:
  +0.79" [+0.00, +2.03], lower end at zero as printed. Leak caveat as below.
- **Alta's T1 rows are lead 1 only** (10 rows), Grand Targhee's too (9): their lead-2 mornings have no exact pair.
- **Storms and replay units apart:** T1 holds 42 replays in 29 clusters, T2 49 in 32. The plan's arithmetic expected
  about 37 paired storms at 3"+; clusters chain across regions, so the two counts are not the same thing.

### Leak check (forecaster cuts only; NBM and the formula cannot remember a storm, so T1 needs none)
- **The form's counts (`summary.md`; `batch2/leak.csv`, 403298b):** all 60 forms joined. `recognized` (an amount or
  the character of days 1 to 3 from memory) = **40 of 60**: character 40, nothing 20, amount 0. `season_named`
  (logged, decides nothing) = **58 of 60**. `in_sample` = 38 of 60 (mine, `picks.csv`). Recognized or in_sample: 52;
  neither: 8 replays, of which 6 hold a 3"+ slice row, in 5 clusters (mine).
- **Sensitivity table: T2 "not separable" at 3"+ and at 6"+** (5 clusters, under the 20 the plan requires). The
  other lines it prints rest on the same 6 replays or fewer (forecaster coverage 10 rows; interval scores 16 rows;
  cut (c) 2 rows a group): thin, and by the plan the table "can remove a reading, never make one".
- **Exactly what the plan allows, then.** (1) Its primary sample is all replays (§7), so T2, the forecaster's
  coverage, the interval scores and cut (c) are stated above as computed. (2) The sensitivity table could have
  removed any of them and could not be read: it removes nothing and clears nothing. (3) The plan names no result
  that a forecaster-favouring number can make: T2 above 0 only blocks result 1 (already failed on T1), cut (a) can
  support a proposal only *for* a table range, cut (c) only names the under-group finding. **So no statement that
  the forecaster is better than the formula, than NBM, or calibrated, is a finding of this batch.** They are
  descriptions on replays two thirds of which a same-model session says it recalled the character of.
- **What the unflagged group looks like, for what 17 replays are worth (mine, `public.csv`; unweighted rows, decides
  nothing):** on the 3"+ T2 rows the forecaster was closer than the formula on 50 of 77 rows in recognized replays
  (32 replays) and on 23 of 41 in the others (17 replays). By `in_sample`: 46 of 77 against 27 of 41. A smaller
  lean where nothing was recalled; not a test, and rows share storms.
- **Guess within 20% of the D+1 to D+3 report at the stratifier's site (a description): leak session 20 of 58,
  forecaster 16 of 58.** The memory-check session, with the packet and no playbook, was at least as close as the
  forecaster. In batch 1 the same comparison was 12 of 31 against 13 of 33 (my recount there). Both readings fit:
  that the packet alone gets this close, or that memory helps both sessions.
- **Against batch 1: 7 of 48 there, 40 of 60 here, and the two are not like for like.** Batch 1's 7 is my later
  reading of free-text lines from sessions asked to name the year and the storm. Batch 2's sessions filled a form
  that asks directly what they recall of days 1 to 3 and offers "character" as one of three answers. A form that
  asks gets more yeses; the model and seasons are otherwise the same. Season guessed right: 45 of 48 then, 58 of 60
  now, after the added scrubs. The year is still not hidden.
- **How firm is "recalled the character"?** It is the model's own report. Of the 40, 6 are high confidence, 24
  medium, 10 low (mine). Many are a dry spell or a cold front that the packet itself shows. One (B56) "recalled"
  the storm of a winter six years from the true one; one (B46) says its impression "could be confabulated from the
  packet". In the other direction, the form's "amount 0" understates: six recall texts give a rough cycle total in
  feet (B05, B12, B14, B25, B57, B59; my reading), filed as "character" because no per-day figure was recalled.
  Whether those totals are right is not checked here (it would need the private record). So 40 of 60 is neither a
  floor nor a ceiling on what was remembered.

### What this batch can and cannot support
- **Can:** result 2 as the plan names it, on archive NBM v4.1 to v4.3: the formula's most likely number was no
  closer than NBM's own snowfall at the five verdict sites, leads 1 and 2, 3"+ slice, within half an inch. That
  the formula's range was too narrow by the plan's rule, and that neither table range meets the condition for a
  range proposal. That cut (c)'s named finding did not fire.
- **Cannot:** that the formula is worse than NBM (the interval holds 0). That no correction of NBM can help (one
  recipe, v4.x, three seasons, and the live set was not the one scored). That the forecaster beats the formula or
  NBM, or that its ranges are right (no named finding; leak not separable). Anything at Winter Park, Snowmass or
  Copper against NBM (no pair). Any site, region or season rule (descriptions). Water (not in batch 2's tables).
  GO/WATCH/SKIP (logged, not scored). Any lead past 3. Anything about a live brief, which reads NBM v5.x, experts,
  ensembles and the NWS point forecast.
- **No rule card is proposed.** `[backtest]` evidence could lift a card to `working` at most, and only result 1
  carried a proposal.

### Limits
- **Archive NBM is v4.1 to v4.3; briefs read v5.x.** A "no better" on the old NBM does not say what a correction
  fitted to v5.x would do; only live rows can.
- **A thin packet,** thinner than a brief; `replay-v2` adds NBM's own snowfall, which batch 1's packets lacked, so
  batch 1 and batch 2 forecaster numbers are not one series.
- **Headline sites.** Jackson Hole and Steamboat are fitted and scored on the resort headline, not Rendezvous Bowl
  or the summit stake (46 of the 81 T1 rows; mine).
- **The 100 no-pair mornings** (`baseline_left_out.csv`, 8600860): at the verdict sites, NBM's periods do not end on
  the report hour on 100 mornings (Alta 40, Grand Targhee 40, Jackson Hole 8, Steamboat 6, Arapahoe Basin 6), which
  leaves 50 of the 200 verdict-site rows without a pair (mine: every Alta and Targhee lead-2 row, and ten lead-2
  rows from March issue days in daylight time). So T1 is every lead-1 row plus lead 2 at three sites. The other 180
  left-out mornings are the three beside sites (no confirmed report clock).
- **Six verdict-site rows are unscorable** (a morning not reported: Grand Targhee 5, Arapahoe Basin 1; mine).
- **2023-24 is its last weeks only:** 50 of the 507 eligible days, 11 replays, 15 T1 rows from 5 clusters.
- **Weights are to batch 2's own eligible days (507), not §7's 894,** a reading the scorer's header marks as its own.
- **B52's session was cut by a usage limit** after writing its three files and before its final message; its rows
  are kept as written and it was not rerun (`batch2/README.md`). It is one of the eight unflagged replays.
- **Scrub gaps the leak sessions named** (README; not acted on): "Feb 29" left in a SNOTEL history table (B17, B54)
  and a 700 hPa table (B51), which gives the leap year away; an unmasked "Sun" (B08); holiday names; product names
  that date a discussion ("Cold Weather Advisory", the "Key Messages" format, ECMWF AIFS, RRFS).
- **Same-disk note** (README): a clone of main and a checkout of `replay-data` sat outside the session folders; no
  session lists a read there. Self-reported file lists, as in batch 1.
- **One model, one playbook version, partly written from these seasons;** rows share storms (hence clusters).

### What looked wrong (none changes the result)
1. **The 2024-25 T1 line prints "+0.00 [−0.00, +0.00]", not an exact zero,** and `public.csv` marks 4 of its 35
   rows as not tied (NBM closer 3, formula 1). Cause (mine, forecast files only): the formula row's N and the
   baseline's NBM are rounded in two places and differ by 0.01" on those rows (on 9 of the 150 paired verdict-site
   rows in all, never by more). The four flags are rounding, not a contest.
2. **Coverage prints to whole percents where the label turns on the decimal** (formula upper end 79.6%, printed
   80%, labelled too narrow). The label is right; the print invites a challenge.
3. **The leak form has no place for a rough total,** so six of them sit under "character" and "amount" reads 0.
4. **B56 is `recognized` on a memory of the wrong winter.** The flag follows the form as defined.
5. **Leak forms were committed five minutes after the forecasts** (0dc4344 at 01:31Z, 403298b at 01:36Z, Dec 21).
   The README says the 60 leak sessions ran after the freeze; sixty sessions in five minutes is possible only in
   parallel. A leak session never sees a forecast, so no score depends on it, but the order claim rests on the
   coordinator's word, not on the timestamps. Worth one line from the coordinator.
6. **The scorer's header still calls the Utah 2023-24 floor amendment "pending Aybars's yes";** `DECISIONS.md`
   (Dec 20) has the yes. A stale comment.
7. **No pooled forecaster-against-NBM line is printed,** the comparison batch 1 led with. The plan did not ask for
   one, so its absence is the design, but batch 1's "level" statement cannot be set beside a batch 2 number.
8. **Nothing private is printed:** `public.csv` holds flags only, no amount and no error (checked: 18 columns).

### Against the page's earlier statements (listed for rewording, none applied)
- **Batch 1, "On snow, the method and the raw NBM came out level (description)":** batch 2 prints no like-for-like
  pooled line. What it does print leans to the forecaster (cut (c), both groups' estimates; T2 in 2024-25, where the
  formula is NBM), on a packet that now carries NBM's snowfall and with the leak caveat. Reword to: level in batch
  1; not retested like for like in batch 2.
- **Batch 1, "The ranges ... where it snowed they held less often than stated ... the direction is the thing to
  test in batch 2":** tested, and not repeated. The forecaster's range was not too narrow (84% [78%, 90%] on its
  own 3"+ rows; 85% [77%, 92%] in the union slice, against batch 1's 71% in its union slice at eight sites). Leak
  caveat; five sites, not eight.
- **Batch 1, "Big days were under-called, by us and by NBM alike":** the same shape here for all three row sets
  (reported only 14 to 15 against forecast only 5 to 6 of 53), with the same caution about a two-sided slice. The
  formula's big-day terms did not move it.
- **Batch 1, "The year-hiding did not work":** still true after the added scrubs (58 of 60).
- **Batch 1, proposal 8 and the Table R2 bullet on moving under NBM ("If batch 2 repeats it under the fixed test,
  the playbook is pulling big days down"):** it did not repeat. Under group T −0.22" [−1.56, +1.00].
- **Batch 1, proposal 5 ("fit the formula on the archive, test it in the replay") and "Not enough to fit a
  combining formula":** done as proposed; the test's answer is result 2.
- **Batch 1, the site lumps (Jackson Hole ours closer, Alta NBM closer):** no forecaster-against-NBM line by site
  is printed here, so neither is confirmed or contradicted.
- **"Backtest beside the live card", NBM's middle number reaching 6" on 29% of 6"+ mornings a day out:** here NBM's
  snowfall reached 6" on 32 of 46 reported 6"+ rows (mine, above). Not like for like (that was six seasons of
  single mornings from a water number at 12:1; these are union rows that include two-morning sums, from a
  storm-heavy draw). No rewording; noted so the two are not read as one rate.

### Proposals (nothing edited outside this page and `TODO.md` item F)
1. **No change to any brief, range, rule card or NBM's weight.** Under result 2 the formula's number is dropped as
   a starting point, and neither table range is taken (cut a). `formula-v1` stays frozen on `replay-data` as the
   record of what was tested.
2. **A question for Aybars, not answered here: log the formula live anyway?** His yes (`DECISIONS.md`, Dec 20)
   covered "not decided" only. For: the archive is NBM v4.x and briefs read v5.x, and only live rows can show
   whether a fitted scale carries over; the cost is one scored model row that changes no number in a brief. Against:
   the plan answered this outcome with "dropped" before any result; the fit's own promised gain was about a tenth
   of an inch; a row nobody acts on is weight on the scorecard. My recommendation is to follow the plan and not log
   it.
3. **No batch 3 of this design.** The plan asked for none before a result, and the forecaster's side cannot be
   made leak-free on seasons the model has seen: a third batch would meet the same wall. The forecaster's record
   against NBM and its range coverage are for the live card's first reading (`TODO.md` B).
4. **If the replay is ever rerun,** fix the scrub gaps the README lists (Feb 29 in history tables, "Sun", holiday
   and product names) and give the leak form a fourth answer for a rough total.
5. **Scorer prints, small and post hoc (descriptions that decide nothing; chosen after the result, and labelled
   so):** T1 on the rows whose set's rung is not F0; a pooled forecaster-against-NBM line; one decimal on a coverage
   interval end when a label turns on it; the stale "pending" comment.
6. **For the ~Jan 10 playbook review:** this section adds no `[backtest]` tag to any card. The one pointer worth
   carrying to the live card is Steamboat (NBM closer than the scaled-down formula on the headline; 21 rows).
7. **Coordinator: one line confirming the leak sessions started after 0dc4344** (what looked wrong, item 5).

## Backtest beside the live card: the scorecard's slices on six seasons of the Blend (first run, Dec 17 2026)
`blend_score.py beside … --reviewed` at main 96fe0ff; output: `research-data` `blend/score/results/beside.md` (1d22bde).
Rules fixed before any slice was computed, and not changed here: `pipeline/score_forecasts.py` header, "Slices" and "First
reading" (PR 51, squash b5f4088) and "Backtest beside the live card" (PR 56, squash 96fe0ff). **Every statement below is a
description, not a finding** (no test is defined for these questions: the header's "Finding vs description"); no cause is
named and nothing is called better or worse. "Rows" are site (or gauge) × report morning × lead; "storms" are the
independent storms of the header. Leads are the live card's (report morning minus run date); lead 7 has no row anywhere
(no Blend period within 6 h), so every "lead 4-7" is leads 4–6. "Mine": my arithmetic on the file's own counts.

### What this means for Aybars
**It changes nothing today**: no rule card, notice rule or brief changes, and it is not a grade of our forecasts.
In plain words: over six winters (2020–21 to 2025–26) the seven resorts our card scores outside Alta (A-Basin, Aspen
Snowmass, Copper, Winter Park, Steamboat, Jackson Hole, Grand Targhee) reported 729 mornings of 6"+ (at most 242
separate storms). The day before, the Blend's middle number reached half an inch of water (6" at 12:1) on 29% of them
(213 of 729); 2–3 days out on 22% (328 of 1,458 morning-leads); 4–6 days out on 12% (269 of 2,186). The top of its
range (its 1-in-10 high end) reached it on 67%, 65% and 63% at those leads; on the remaining third, even its high end
said under 6" (mine). At Alta, on the Collins stake's own 6"+ mornings, its middle number reached 0.50" on 59% a day
out (112 of 191 rows), 53% at 2–3 days (205 of 384), 38% at 4–6 days (216 of 575); when its middle number said 6"+, the
stake got under 6" about one time in five at every lead (28 of 140, 52 of 257, 58 of 274) (all mine, from table (c);
101, 101 and 99 storms). Three limits sit under every one of those numbers: the 6" bar is water at 12:1, and on a cold
Collins day (about 16:1, the ratio table above) 6" is about 0.37" of water, so a 6" morning can sit under the Blend's
0.50" bar with its water exactly right (the table does not separate those days; ratios at the other resorts are not
checked); this is Blend v4.0–4.3, not the v5.x the briefs read; and at the seven resorts only 6"+ days are on file, so
the Blend's false alarms there cannot be counted. **What it can say about our forecasts: nothing directly.** It grades
the model the briefs lean on, not the briefs, which add judgment, other models and their own ranges. Its use is as the
frame beside the live 6"+ slice when that reaches reading size (likely Feb–Mar): "our calls" beside "the Blend's own
range on the same kinds of days", never one population.

### The first reading's questions, on the backtest (descriptions; n is rows, storms)
- **Q1, 6"+: does the range hold?** The Blend's p10–p90 is an 80% range. Alta-Collins water (table a): inside on 64%
  (1,134 rows, 96 storms); by season 31% (105), 57% (123), 65% (267), 70% (272), 67% (199), 73% (168). The two pre-patch
  seasons are in the pool; the four post-patch seasons alone come to about 68% (906 rows; mine, from the rounded season
  cells, so ±1 point). Co-located SNOTEL gauges (table b): 62% (2,320 rows, 225 storms); by season 41–75% (n=232–527).
  Selection (header): a row enters on the Blend's p50 OR the observation, so observed-only rows are under-forecasts by
  construction and Blend-only rows over-forecasts; that can move coverage either way.
- **Q2, 6"+: which way do the misses go?** Bias, p50 minus observed: Collins -0.39" of water (1,134 rows, 96 storms);
  gauges -0.20" (2,320, 225). Membership: Collins both 556, Blend only 115, observed only 463; gauges 708, 461, 1,151.
  Part of the sign is set by membership: the 463 and 1,151 observed-only rows have the p50 under 0.50" and the
  observation at or over it.
- **Q3 (closer than the NBM?)** does not apply: the backtest is the Blend.
- **Q4, 3"+ by lead (each on its own; leads are never compared).** Collins: lead 1 inside 66%, bias -0.19" (291 rows,
  116 storms); lead 2-3 69%, -0.23" (589, 116); lead 4-7 68%, -0.34" (891, 118). Gauges: lead 1 62%, -0.02" (848, 356);
  lead 2-3 63%, -0.06" (1,706, 360); lead 4-7 65%, -0.17" (2,492, 358). At the gauges the matched period ends 2 h early
  at leads 1–3 and 4 h late at leads 4–6, so the lead slices also cover different hours.
- **Q5, 3"+ pooled.** Collins inside 68%, bias -0.28" (1,771 rows, 120 storms); gauges 64%, -0.11" (5,046, 381).
- **12"+, described only** (never graded). Collins water: 520 rows, 60 storms; both 135, Blend only 53, observed only
  332. Collins snow (table c): 582 rows, 63 storms; both 103, Blend only 85, stake only 394. Gauges: 600 rows, 82
  storms; 137, 108, 355. Seven resorts (table d): 785 morning-leads (131 mornings), 77 storms; p50 at 1.00" on 52, p90 on
  231, neither 554.

### Limits
- **The Blend's model, not our calls**, and v4.0–4.3 (two of the six seasons pre-patch), not v5.x. Every pooled slice is
  "available rows of leads 1–7", each row once: not equal weight per lead and not the live mix of leads.
- **12:1 decides only who is in a slice**; it is a round figure among Collins's ratios (cool days 11.3, cold 16.1, mild
  8.1: the ratio table), not checked at any other site. Tables (c) and (d) set the Blend's water against reported snow.
- **Rows are not independent:** 1,134 Collins rows sit in 96 storms, about 12 a storm; the "reading size" status means
  30+ rows and storms, not a test passed. Table (d)'s storms are runs of 6"+ mornings (an upper bound) and its resort
  mornings are matched at 5 am MST whatever the resort's report time; whether the OpenSnow history for Jackson Hole and
  Steamboat is the stake the live card scores is not checked.
- **Table (d) counts misses only**: a day absent from `stakes/` may be under 6", unreported or estimated.

### What looked wrong (no count changes)
- (Label mended Dec 27.) Table (d)'s column "Blend p90 at it (range reached it)" includes the "both" rows (`snow_member_table`: p90 counts all
  rows with p90 at the bar; "Neither" = total minus that), so the three columns do not add to the total. The label does
  not say so; reading it as exclusive would overstate the range's reach by the p50 count.

### Against the page's earlier statements (none reworded)
- The range test (question 2) has the Collins stake inside on 76–89% of wet-forecast days (forecast median 0.10"+;
  v4.1, v4.2; n=53–95); this 6"+ slice has 64%. Different populations (picked by forecast there, by forecast or
  observation here, at a 0.50" bar), so neither rewords the other, and the gap between them is not a finding.
- The six-season section's "read low against the stake on 0.25–1.00" days" (forecast-binned) and this slice's negative
  Collins bias point the same way, but this bias is partly set by membership (Q2 above): it adds no support to that line.

### Proposals (nothing edited)
1. Relabel table (d)'s column "Blend p90 at it (includes 'both')" in `blend_score.py` (light review; no count changes): done Dec 27.
2. When the live 6"+ slice is first read, print this file's Q1 and Q2 lines beside it with both sets of n, and say in
   the same breath that the population differs (our calls, v5.x, live leads) as the header requires.

## Season-by-season re-read of the range test and the lead-time run (Dec 17 2026)
**Changes nothing today:** no rule card, notice bar, brief wording or GO/WATCH/SKIP changes. Two readings already on this
page (the gauge-step reading, PR 37; the lead-time reading, PR 41) are re-read under `ROADMAP.md` §3's season-by-season
check **as written**. The bar was fixed Dec 17 at 3bbc5a4 (PR 45), after both readings' pooled results were on this page
and before any per-season count below existed: by its own words a consistency check on seasons already read, not an unseen test.
**No scorer was rerun and none was changed. Every per-season count here is my recount:** the scorers' own row builders
(`blend_score.qmd_rows`, `qmd_site_days`, `inside`, `step_sides`; `leadtime_score.score_all`, `groups`, `outcome`) at main
6e7e5b6 on `research-data` 60a4298, grouped by season in a scratch script that is not in the repo. Pooled, it gives the
same counts as Table 9 (five gauges, lead 1), Table 4's lead-1 gauge-step counts, and the cells of Tables Q4-1 and Q4-2 (all events, and the bracketed counts I compared).
The published outputs hold no per-season rows, so a reviewer cannot rerun this from a committed file (proposal 3).
**Pooled cells (revised Dec 17 after review).** §3 was tightened after this section was first written (1032ba9: the
pooled cell is all scored seasons together, not split into spans). The readings re-read here pooled lead time through
2024–25 and the range test by Blend version; those counts are now labelled so, and the six-season pool sits beside
each, added from the published columns of `q4_leadtime.md`, `q2_range.md` and `per_gauge.md` (`research-data`
9d54242; the stake's counts read back from its rounded percentages), which a reviewer can redo. Nothing labelled a
finding changed; two Utah lead-time cells that already failed turn out to sit at exactly half. **Thin spans (second
review):** `per_gauge.md` prints a column under 20 days as "thin" with no counts. At Loveland Basin, Berthoud Summit
and Grizzly Peak (leads 1, 2) and Copper (lead 1) that is the v4.0 span to Jan 16 2023 (16–19 days), so their
six-season n includes it. Its count is the four season counts less the v4.1, v4.2 and 2025–26 columns where this
section prints season counts (Loveland Basin L1 and L2 high, Berthoud Summit L1); elsewhere it is unknown and marked so.

### Update Dec 18: lead time under the event-cell rule Aybars adopted
**What it changes for Aybars:** nothing in a brief, a card or a GO/WATCH/SKIP today. It settles which seasons count
in the lead-time cells; it makes no lead-time result a finding *(revised after review)*: §3 also asks the pooled cell
to meet the page's own test, and the lead-time page fixes none for a share (one half was taken as the reference after
the pooled shares were known). **Described, not found: at the Teton gauges and Colorado's six gauges, the raw Blend's
3-day total was under the notable cut for more than half of notable cycles at 3, 5 and 7 days, in every season that
counts; not at Alta.** No `[backtest]` tag follows until a pooled test for shares is fixed before it is applied
(proposal 2 below). The per-season counts are provisional until the scorer prints them (proposal 3). Colorado's rare
cycles and the 7-day windows no longer pass. Colorado's pass is the six-gauge pool's; the two well-paired gauges
alone do not pass (two seasons count).

**The rule as adopted** (`ROADMAP.md` §3, `DECISIONS.md` Dec 18): in a cell of events a season counts when its events
cover 10+ gauge-days from 3+ storm blocks **and** it holds at least 5 events. Applied as written, not re-tuned;
everything else as under "How the bar was applied" below (seasons 2022–23 to 2025–26 can count; the pooled cell is
all six seasons with 20+ events; the side of half; a tie points neither way). **This is a consistency check, not an
unseen test, and the floor was not chosen blind:** the 5-event floor was proposed (proposal 1 below) after the
results without it were on this page (16 of 23 cells passing by gauge-days and blocks alone) and after Table S3 had
printed every season's event count, so which seasons a floor of 5 would drop could be read off before it was adopted.

**How (mine):** the scorer's own row builders (`leadtime_score.score_all`, `groups`, `outcome`, `counts_at`, `shown`,
`hit`) at main 5df4b17 on `research-data` 1d22bde (its `blend/core` and `backtest/obs` unchanged since 60a4298,
the data the re-read used), grouped by the season of each event's run date in a scratch script outside the repo.
Gauge-days: each grouped member's window days (3 per member in a 3-day cell); blocks: runs of consecutive dates in
the union of the season's windows. It reproduces every cell of Table S3 (events, outcomes, each season) and the
six-season pools from `q4_leadtime.md`. No scorer was rerun or changed.

#### Table S4: the 24 lead-time cells with 20+ events on the six-season pool, under the adopted rule. Season cells: missed outright (recall) or hit in full (alerts) of events; seasons 2022–23, 2023–24, 2024–25, 2025–26; "nc": does not count (under 5 events, or under 10 gauge-days or 3 blocks)
| Cell | All six seasons | By season | Seasons counting | Adopted rule | Without the floor (Table S3) | Without edge events, adopted rule |
|---|---|---|---|---|---|---|
| Recall, notable, Tetons, L3 / L5 / L7 | 24 of 39 / 24 of 38 / 29 of 39 | 5 of 8, 5 of 7, 5 of 7, 4 of 6 / 5 of 8, 5 of 7, 4 of 7, 4 of 6 / 8 of 8, 6 of 7, 5 of 7, 4 of 6 | 4 / 4 / 4 | **passes ×3** | passes ×3 | passes ×3 (22 of 35, 21 of 34, 26 of 35) |
| Recall, notable, Colorado, L3 / L5 / L7 | 29 of 53 / 34 of 53 / 39 of 53 | 7 of 10, 6 of 12 (tie), 6 of 9, 4 of 7 / 9 of 10, 8 of 12, 6 of 9, 5 of 7 / 8 of 10, 11 of 12, 6 of 9, 7 of 7 | 4 / 4 / 4 | **passes ×3** (L3 with a tie) | passes ×3 | passes ×3 (L3 with two ties) |
| Recall, notable, Utah, L3 / L5 / L7 | 19 of 38 (half: not met) / 22 of 37 / 24 of 38 | 7 of 12, 4 of 9, 0 of 5, 1 of 4 (nc) / 7 of 12, 5 of 9, 1 of 5, 2 of 4 (nc) / 7 of 12, 6 of 9, 0 of 5, 3 of 4 (nc) | 3 / 3 / 3 | fails ×3 (2024–25 the other way; 2023–24 too at L3) | fails ×3 | fails ×3 |
| Recall, rare, Colorado, L3 / L5 / L7 | 22 of 27 / 24 of 27 / 26 of 27 | 5 of 5, 6 of 8, 4 of 4 (nc), 3 of 3 (nc) / 5 of 5, 8 of 8, 3 of 4 (nc), 3 of 3 (nc) / 5 of 5, 8 of 8, 4 of 4 (nc), 3 of 3 (nc) | 2 / 2 / 2 | **fails ×3: two seasons count** | passes ×3 | fails ×3 |
| Recall, 7-day, notable, Colorado, L3 | 21 of 26 | 5 of 5, 7 of 8, 3 of 4 (nc), 2 of 2 (nc) | 2 | **fails: two seasons count** | passes | fails |
| Alerts, notable, Colorado, L3 / L5 / L6 / L7 | 10 of 38 / 7 of 39 / 7 of 39 / 8 of 37 | 1 of 5, 2 of 7, 2 of 5, 1 of 4 (nc) / 0 of 6, 2 of 7, 2 of 7, 1 of 6 / 1 of 5, 2 of 7, 1 of 7, 1 of 4 (nc) / 1 of 5, 3 of 8, 1 of 5, 0 of 4 (nc) | 3 / 4 / 3 / 3 | **passes ×4** | passes ×4 | L3 **fails** (2022–23 drops to 3 events: 1 of 3); L5–L7 pass |
| Alerts, notable, Utah, L3 / L5 / L6 / L7 | 14 of 27 / 15 of 26 / 15 of 30 (half: not met) / 9 of 26 | 4 of 7, 3 of 5, 5 of 6, 2 of 7 / 4 of 6, 5 of 9, 4 of 6, 2 of 4 (nc) / 4 of 5, 5 of 11, 5 of 7, 1 of 5 / 1 of 5, 3 of 8, 3 of 5, 1 of 4 (nc) | 4 / 3 / 4 / 3 | L3 fails (2025–26); **L5 passes** (it passed on a tie before; 2025–26 now does not count); L6 fails; L7 fails (2024–25) | same verdicts | same verdicts |
| Alerts, notable, Tetons, L3 | 10 of 22 | 3 of 6 (tie), 2 of 4 (nc), 2 of 3 (nc), 2 of 2 (nc) | 1 | fails | fails | fails |
| Alerts, notable, Tetons, L6 (20 events only with 2025–26) | 7 of 22 | 1 of 4, 2 of 4, 1 of 3, 2 of 4 (all nc) | 0 | **fails: no season counts** | passes (17 of 24 by the gauge-days reading; not counted in the re-read) | fails |
| Alerts, 7-day, notable, Colorado, L3 | 3 of 23 | 0 of 4, 0 of 3, 1 of 4, 0 of 1 (all nc) | 0 | fails | fails (on three seasons by gauge-days; no season counts with the floor) | fails |

- **Cells tried: the scorer's 81. Reaching the pooled step (20+ events on six seasons): 24. Passing the adopted rule:
  11** (Tetons recall ×3, Colorado notable recall ×3, Colorado alerts ×4, Utah alerts L5). Without edge events: 10
  (Colorado alerts L3 drops). Without the floor the same data give 17 of 24 (the re-read's 16 of 23 plus the Tetons
  L6 alert cell, which the re-read left unchecked). The floor removes six: Colorado rare recall ×3, the two Colorado
  7-day cells and Tetons alerts L6, each left with two seasons or none of 5+ events. It moves no verdict the other
  way. A counted season holds 5 to 12 events (15 to 114 gauge-days, 4 to 12 blocks).
- **Labels (`ROADMAP.md` §3; revised after review):** "passes" above means the season-count step only. All of Table
  S4 stays a **description**: §3 also asks the pooled cell to meet the page's own test, `q4_leadtime.md` prints shares
  with a 20-event display floor and no test against a reference, and the side of half was my reading, taken after the
  pooled shares were known. None can carry `[backtest]` until a pooled test is fixed first (proposal 2). No card uses any.
- **What the passes do not show (mine; the chance bounds show why a test matters):**
  the six-season share is within what chance allows of one half at Tetons recall L3 and L5 (24 of 39, 24 of 38: exact
  two-sided binomial P 0.20 and 0.14), Colorado recall L3 (29 of 53, P 0.58) and Utah alerts L5 (15 of 26, P 0.56);
  it is not at Tetons L7 (29 of 39, P 0.003), Colorado recall L5 and L7 (34 of 53, P 0.053; 39 of 53, P 0.0008) or
  the Colorado alert cells (7 to 10 of 37 to 39, P 0.005 or under), events treated as independent. **Utah alerts L5 is a lone pass:**
  its neighbours at leads 3, 6 and 7 fail, three counted seasons sit at 4 of 6, 5 of 9 and 4 of 6, and among 24 cells
  one marginal pass is what chance gives. It is listed, not proposed for any use. The "hit in full" alert cells
  depend on how many gauges a group holds: Colorado's six-gauge pool splits more easily than a single gauge.
- **The well-paired gauges alone (mine, the scorer's grouping on those gauges), under the adopted rule.** Loveland
  Basin and Berthoud Summit, recall, notable: 18, 21, 23 of 29 on six seasons at L3, L5, L7; 2022–23 (4 events)
  and 2025–26 (3) do not count, so two seasons count and **all three fail** (they passed by gauge-days alone).
  Grand Targhee alone: 18, 15, 19 of 26; 2025–26 (3 events) does not count; **passes at L3 and L7** on three seasons
  (4 of 5, 4 of 5, 4 of 6; 5 of 5, 4 of 5, 4 of 6), **fails at L5** (2 of 5 in 2022–23), as before. Colorado's alerts
  on the two well-paired gauges, now on six seasons: L3 7 of 24 (one season counts: fails), **L5 5 of 29 passes**
  (0 of 6, 1 of 6, 2 of 7; 2025–26 nc), L6 6 of 21 (two count: fails), L7 17 events (under 20).
- **Recall fell from three days to seven: still passes** (each season holds 17–30 events, so the floor drops none;
  Table S3's paragraph). Three against five still fails.
- **For Aybars, Tier 1 and 2 notice (Jackson and Alta):** the Teton result is the pool of Phillips Bench (Teton Pass)
  and Grand Targhee; Jackson Hole itself has no well-paired gauge. Alta's recall does not pass (2024–25 the other way).

### What this means for Aybars
- **The gauges' low end (item 4's headline): still neither a finding nor a clean bill** *(description)*. At Loveland
  Basin, Berthoud Summit and Grand Targhee the pooled test fails at the surely count before any season is looked at
  (Table 9), and on all scored seasons together (surely 10, 9 and 19 of 254, 270 and 285: not past chance; possibly 145, 109
  and 112: over a tenth; mine, thin span included), and each season shows the same spread: surely under the 10th percentile on 0–6 days, possibly on 14–30,
  of 31–61 wet-forecast days a season (Table S1). The season check cannot rescue a cell whose pooled test is not met.
- **One thing reaches the bar, and it is narrow: at the Collins stake the Blend's 10th percentile was rarely
  undercut a day or two out** *(finding, as counted; `[backtest]` at most `working`, no card uses it)*. Stake water
  under the 10th percentile on 3 of 95 and 4 of 53 wet-forecast days at lead 1 (v4.1, v4.2) and on 2 of 54, 2 of 63,
  4 of 53 and 3 of 47 in the four seasons that count (17–22 storm blocks each); at lead 2 on 1 of 94 and 3 of 58, and
  0 of 55, 1 of 63, 3 of 58, 3 of 47. All six seasons together: 12 of 293 and 7 of 294, so it holds on §3's pool too. **What it does not show:** that the true rate is under 10% (a count, not a
  test: 4 of 53 fits a higher rate too); anything about today's Blend (v5.x is in no column); anything about a
  brief's range, which is built from ensembles; snow; any other place. The same cells at leads 3 to 5 pass by the
  letter and say little: the 10th percentile is zero on 41–72% of those days (mine), where a low miss cannot happen.
- **The stake's high side stays a description, and the newest season leans against it.** Above the 90th percentile
  at lead 2 on 17 of 94 and 11 of 58 (P 0.012 and 0.027, mine: v4.2 is short of 1 in 40, so the page's version test is
  not met); by season 13 of 55, 11 of 63, 11 of 58, then 3 of 47 in 2025–26. Counted as one six-season pool (52 of
  294) it is past chance, and then fails on the seasons: 2025–26 points the other way. A description either way.
- **Lead time, Alta: the "Blend undershoots notable cycles" picture does not hold up season by season**
  *(description)*. Pooled through 2024–25, 18–21 of 33–34 notable cycles at the Collins stake and Snowbird were missed
  outright at 3, 5 and 7 days; with 2025–26 added, 19 of 38, 22 of 37 and 24 of 38, so at three days the six-season
  pool is exactly half and "over half" is not met even before the seasons. By season at three days: 7 of 12, 4 of 9, 0 of 5, 1 of 4; at five: 7 of 12, 5 of 9, 1 of 5, 2 of
  4; at seven: 7 of 12, 6 of 9, 0 of 5, 3 of 4. In 2024–25 the Blend showed four of the five in full at five and
  seven days. The pooled figure leaned on the two seasons before the July 2022 patch (0 of 7–8 shown), which cannot count.
- **Lead time, the Teton and Colorado gauges: more than half of notable cycles were missed outright at 3, 5 and 7
  days in every season that counts, if a season is counted by gauge-days and storm blocks** *(written Dec 17, before
  §3 said how an event cell is counted; under the rule adopted Dec 18 the notable cells pass the season step and stay
  descriptions, Table S4)*. Tetons, three days: 5 of 8, 5 of 7, 5 of 7, 4 of 6; Colorado: 7 of
  10, 6 of 12, 6 of 9, 4 of 7 (Table S3). §3 counts a season by site-days; these cells count events, and §3 does not
  say how to convert. Counted by gauge-days from 3+ blocks, 16 of the 23 cells with 20 events through 2024–25 pass
  (each also on the six-season pool: 20+ events, same side, Table S3); counted by 10+
  events a season, none does (at most two seasons reach 10). Under the adopted rule (5+ events a season), 11 of 24 pass (Table S4).
  **Tier 1 and 2 notice is about Jackson and Alta: Jackson
  Hole has no well-paired gauge, the Grand Targhee gauge alone does not pass at five days (2 of 5 missed in 2022–23),
  and Alta does not pass at all.**
- **Recall fell from three days to seven in each season** *(finding, under either way of counting a season; no
  card follows from it)*. Gauge-cycles shown at three days and not at seven, against the reverse: 10 and 2, 19 and
  1, 5 and 4, 6 and 0 in the four seasons (n=50, 59, 50, 33 gauge-cycles; 17–30 events a season); pooled 57 and 13
  of 260 on six seasons (51 and 13 of 227 through 2024–25, the lead-time section's figure). It is the raw Blend's tier, not the scan's. Three days against five does not pass (2024–25: 3 and 5).

### How the bar was applied (stated here because §3 leaves these open; none was chosen after trying another)
- **Seasons that can count: 2022–23 to 2025–26.** 2020–21 and 2021–22 are before the July 2022 patch, and this
  page shows for no cell here that the patch left it unchanged (the range test's v4.0 columns are "history"; the
  lead-time section shows the older Blend at 0 of 7–8 Utah notable events). So at most four seasons count, and with
  three or four counting none may point the other way.
- **The pooled cell (revised after review).** Lead time: the six-season pool is `q4_leadtime.md`'s headline column
  plus its 2025–26 column; the 20-event gate and the side of half are checked on that pool. Range: the page's own
  test is by version (v4.1 and v4.2 each), which a single six-season pool cannot hold as written. A range cell is
  called passing here only if the version test is met **and** the six-season count is on the same side (possibly at
  most a tenth). Read instead as one six-season count (exact binomial at the surely count, 1 in 40, for "over";
  possibly at most a tenth for "within"; the v4.0 columns the range section calls history then weigh in), more
  cells meet the pooled step: they are listed under Table S2, none is claimed, and which reading §3 means is for
  Aybars (proposal 1).
- **Storm blocks (`research/PLAN.md` §6)** are drawn on each cell's all-days table: a date is wet if the observation
  or the forecast median is 0.10"+ at any of the cell's gauges; a run of consecutive wet dates is one block. §6 words
  this for a paired table; reading "either member's forecast" as the one forecast here is mine. Nothing rides on it
  in the range cells: every season has 7 or more blocks.
- **Range test.** Statistic: the tail's count of n, at the surely and the possibly end where the gauge is stepped.
  The page's own test (range section's opening): "over 10%" needs v4.1 and v4.2 each past chance (exact binomial, 1
  in 40) at the surely count; "within 10%" needs the possibly count at most a tenth of n in both. A season points
  the other way when its surely count is at most a tenth (against "over") or its possibly count is over a tenth
  (against "within"). 2022–23 is taken whole, as §3 says "season", though its runs to Jan 16 2023 are v4.0;
  with only its v4.1 runs one verdict changes, marked in Table S2.
- **Lead time.** Statistic: the scorer's grouped events, shown or hit at every gauge, split, or at none. The
  section's sentences give the sign: "over half were missed outright" for recall, hit in full on which side of
  half for alerts; a season exactly at half points neither way (marked "tie"). Taking half as the reference is my
  reading of those sentences, made after the pooled shares were known. A season's "site-days" are read two ways,
  both shown: the gauge-days of its events with 3+ blocks (a run of consecutive window dates), or 10+ events.

### Table S1: range test by season, lead 1, wet-forecast days (mine). Cell: surely–possibly outside, of n (storm blocks); one number where the series has no step
| Series | Tail | 2022–23 | 2023–24 | 2024–25 | 2025–26 | The page's version test (v4.1, v4.2; not §3's six-season pool) |
|---|---|---|---|---|---|---|
| Collins stake | low | 2 of 54 (22) | 2 of 63 (21) | 4 of 53 (19) | 3 of 47 (17) | within 10%: met (3 of 95, 4 of 53). **Passes** |
| Collins stake | high | 8 of 54 | 11 of 63 | 7 of 53 | 4 of 47 | over 10%: not met (15 of 95, P 0.050; 7 of 53, P 0.28). Within: not met |
| Loveland Basin | low | 2–30 of 46 (20) | 2–30 of 51 (22) | 2–18 of 46 (18) | 3–22 of 36 (21) | neither met (3–53 of 81, 2–18 of 46): depends on the gauge step |
| Berthoud Summit | low | 1–25 of 51 (18) | 0–20 of 57 (23) | 2–16 of 51 (17) | 2–18 of 38 (18) | neither met (0–38 of 92, 2–16 of 51): depends on the gauge step |
| Grand Targhee | low | 5–28 of 61 (18) | 6–23 of 56 (18) | 4–23 of 57 (19) | 3–14 of 31 (12) | neither met (9–40 of 93, 4–23 of 57): depends on the gauge step |
| Atwater | low | 1–5 of 63 (17) | 2–9 of 63 (20) | 1–8 of 53 (22) | 1–11 of 44 (15) | neither met (2–12 of 100, 1–8 of 53) |
| Atwater | high | 9–17 of 63 | 6–12 of 63 | 4–11 of 53 | 3–4 of 44 | neither met (11–21 of 100, 4–11 of 53) |
| Snowbird | low | 2–5 of 63 (16) | 2–15 of 63 (20) | 2–14 of 53 (19) | 2–9 of 44 (14) | neither met (3–19 of 100, 2–14 of 53) |
| Snowbird | high | 2–9 of 63 | 1–5 of 63 | 1–6 of 53 | 3–4 of 44 | neither met (3–12 of 100, 1–6 of 53) |
| Colorado, 5 sites, pooled | low | 13–132 of 259 (10) | 9–121 of 264 (14) | 8–89 of 244 (14) | 7–76 of 183 (16) | neither met (17–210 of 420, 8–89 of 244) |
| Jackson, 2 gauges, pooled | low | 5–43 of 122 (17) | 8–47 of 111 (16) | 5–42 of 112 (14) | 4–27 of 78 (17) | neither met (11–75 of 185, 5–42 of 112) |
| Utah, 2 gauges, pooled | low | 1–4 of 63 (18) | 1–8 of 63 (21) | 1–9 of 53 (21) | 1–9 of 44 (15) | neither met (1–11 of 100, 1–9 of 53) |

High tails at Loveland Basin, Berthoud Summit and Grand Targhee by season: 1–3, 0–3, 2–7, 0–1; 1–5, 1–6, 2–10, 1–1;
4–14, 1–4, 6–12, 1–5 (same n): neither test met pooled.

### Table S2: every range cell whose version test (v4.1 and v4.2 each) is met (all "within 10%"; no "over 10%" version test is met anywhere). Possibly count of n (the stake: its count); seasons 2022–23 to 2025–26 (mine); six-season pool from the published columns (mine)
| Cell | v4.1, v4.2 | All six seasons | By season | Days with a zero 10th percentile (v4.1, v4.2) | Verdict |
|---|---|---|---|---|---|
| Collins stake, low, L1 | 3 of 95, 4 of 53 | 12 of 293 | 2 of 54, 2 of 63, 4 of 53, 3 of 47 | 21 of 95, 10 of 53 | **passes** |
| Collins stake, low, L2 | 1 of 94, 3 of 58 | 7 of 294 | 0 of 55, 1 of 63, 3 of 58, 3 of 47 | 29 of 94, 18 of 58 | **passes** |
| Collins stake, low, L3 | 1 of 91, 2 of 62 | 6 of 284 | 0 of 51, 1 of 61, 2 of 62, 3 of 46 | 37 of 91, 31 of 62 | passes by the letter; about half the days cannot miss low |
| Collins stake, low, L4 | 1 of 89, 1 of 55 | 5 of 268 | 0 of 51, 1 of 59, 1 of 55, 3 of 45 | 48 of 89, 31 of 55 | as L3 |
| Collins stake, low, L5 | 0 of 86, 0 of 56 | 2 of 251 | 0 of 50, 0 of 56, 0 of 56, 2 of 45 | 62 of 86, 38 of 56 | as L3; over two thirds of the days cannot miss low |
| Utah gauges pooled, low, L3 | 6 of 91, 5 of 62 | 20 of 284 | 2 of 51, 4 of 61, 5 of 62, **6 of 46** | 37 of 91, 31 of 62 | fails: 2025–26 the other way |
| Utah gauges pooled, low, L4 | 1 of 89, 2 of 55 | 14 of 268 | 0 of 51, 1 of 59, 2 of 55, **8 of 45** | 48 of 89, 31 of 55 | fails: 2025–26 the other way |
| Utah gauges pooled, low, L5 | 2 of 86, 1 of 56 | 8 of 251 | 1 of 50, 2 of 56, 1 of 56, 3 of 45 | 62 of 86, 38 of 56 | passes by the letter; as the stake's L5 |
| Atwater, low, L2 | 9 of 97, 4 of 52 | **23 of 218** (four columns; over a tenth) | 3 of 60, **7 of 60**, 4 of 52, **9 of 46** | not counted | fails: two seasons the other way |
| Loveland Basin, high, L2 | 7 of 72, 4 of 43 | 16 of 239 (thin span: 0 of 17) | 4 of 42, 3 of 47, 4 of 43, 1 of 36 | not counted | passes by the letter, at the margin: not used (below) |

- **Cells tried: 84 cell-tails, two readings each.** Pooled (`q2_range.md`): the stake, the Utah gauges, Jackson and
  Colorado at leads 1 to 5, low and high (40). Per gauge (`per_gauge.md`): the 11 SNOTEL gauges at leads 1 and 2, low
  and high (44; the stake's own rows are the pooled stake rows). The mismatched gauges are included for the count
  only. **"Over 10%": version test met in 0 of 84. "Within 10%": met in the 10 of Table S2; 7 pass the seasons**, and
  all 7 are within a tenth on the six-season pool too.
- **Read as one six-season count instead (mine, same published columns; not the page's test):** "within 10%" is
  met in 11 of 84 for certain: 9 of Table S2's ten (not Atwater, 23 of 218), the high tails at Loveland Basin L1 (19
  of 254) and Copper L2 (20 of 244); **3 more are unresolved**: the high tails at Berthoud Summit L2 (23 of 256
  before the thin span's count), Grizzly Peak L2 (21 of 239) and Copper L1 (25 of 252), met only if that span adds
  at most 2, 2 and 0. So 11 to 14 of 84; the exact tally is open until a recount. "Over 10%" is met in 9 either way:
  the stake's high tail at leads 1 to 5 (46 of 293, 52 of 294, 53 of 284, 43 of 268, 38 of 251) and, on mismatched
  gauges, the high tails at Tower (48 of 343, 46 of 342) and Castle Peak (19 of 63, 17 of 55). On the seasons printed
  here the stake's high tail fails at leads 1 and 2 (2025–26: 4 and 3 of 47), Loveland Basin's at L1 fails (2024–25:
  possibly 7 of 46), and Castle Peak has two seasons. **The other six met cells (the stake's high tail at leads 3 to 5,
  Tower ×2, Copper L2 high) and the three unresolved tails have no season count here: not checked, no claim.**
- **The Loveland Basin pass is not a finding to use.** It clears the pooled test by a day (7 of 72 and 4 of 43
  against a tenth), fails with 2022–23 cut to its v4.1 runs (4 of 25), and holds under the same-cell cut only: at
  Berthoud Summit the pooled test is not met (6 of 80, 5 of 49), nor at Grizzly Peak (7 of 72, 6 of 43) or Copper
  (9 of 73, 6 of 44). Among 84 cell-tails a marginal pass or two is what chance gives; that is why the list is printed.
- **Closest "over 10%" cell:** the stake's high tail at lead 2 (17 of 94, P 0.012; 11 of 58, P 0.027) and lead 3 (16
  of 91, P 0.018; 11 of 62, P 0.042): v4.2 misses 1 in 40 both times, and 2025–26 has 3 of 47 and 6 of 46.

### Table S3: lead time by season, the 23 cells with 20 events through 2024–25. Recall: events missed outright of events; alerts: events hit in full of events. Seasons 2022–23, 2023–24, 2024–25, 2025–26 (mine; "nc": the season does not count by gauge-days and blocks)
| Cell | Pooled, runs to 2024–25 (the page's cell) | All six seasons (with 2025–26; §3's pool) | By season | Gauge-days and blocks | 10+ events |
|---|---|---|---|---|---|
| Recall, notable, Utah, L3 / L5 / L7 | 18 of 34 / 20 of 33 / 21 of 34 | **19 of 38 (exactly half: not met)** / 22 of 37 / 24 of 38 | 7 of 12, 4 of 9, 0 of 5, 1 of 4 / 7 of 12, 5 of 9, 1 of 5, 2 of 4 (tie) / 7 of 12, 6 of 9, 0 of 5, 3 of 4 | fails / fails / fails (2024–25 the other way at each; 2023–24 and 2025–26 too at L3) | one season counts |
| Recall, notable, Tetons, L3 / L5 / L7 | 20 of 33 / 20 of 32 / 25 of 33 | 24 of 39 / 24 of 38 / 29 of 39 | 5 of 8, 5 of 7, 5 of 7, 4 of 6 / 5 of 8, 5 of 7, 4 of 7, 4 of 6 / 8 of 8, 6 of 7, 5 of 7, 4 of 6 | passes ×3 | none counts |
| Recall, notable, Colorado, L3 / L5 / L7 | 25 of 46 / 29 of 46 / 32 of 46 | 29 of 53 / 34 of 53 / 39 of 53 | 7 of 10, 6 of 12 (tie), 6 of 9, 4 of 7 / 9 of 10, 8 of 12, 6 of 9, 5 of 7 / 8 of 10, 11 of 12, 6 of 9, 7 of 7 | passes ×3 (L3 with a tie) | two seasons count |
| Recall, rare, Colorado, L3 / L5 / L7 | 19 of 24 / 21 of 24 / 23 of 24 | 22 of 27 / 24 of 27 / 26 of 27 | 5 of 5, 6 of 8, 4 of 4, 3 of 3 / 5 of 5, 8 of 8, 3 of 4, 3 of 3 / 5 of 5, 8 of 8, 4 of 4, 3 of 3 | passes ×3 | none counts |
| Recall, 7-day, notable, Colorado, L3 | 19 of 24 | 21 of 26 | 5 of 5, 7 of 8, 3 of 4, 2 of 2 (nc) | passes on three seasons (17 events) | none counts |
| Alerts, notable, Utah, L3 / L5 / L6 / L7 | 12 of 20 / 13 of 22 / 14 of 25 / 8 of 22 | 14 of 27 / 15 of 26 / **15 of 30 (exactly half: not met)** / 9 of 26 | 4 of 7, 3 of 5, 5 of 6, 2 of 7 / 4 of 6, 5 of 9, 4 of 6, 2 of 4 (tie) / 4 of 5, 5 of 11, 5 of 7, 1 of 5 / 1 of 5, 3 of 8, 3 of 5, 1 of 4 | fails (2025–26) / passes on a tie / fails (2023–24, 2025–26) / fails (2024–25) | at most one counts |
| Alerts, notable, Tetons, L3 | 8 of 20 | 10 of 22 | 3 of 6 (tie), 2 of 4 (tie), 2 of 3, 2 of 2 (nc) | fails (2024–25 the other way) | none counts |
| Alerts, notable, Colorado, L3 / L5 / L6 / L7 | 9 of 34 / 6 of 33 / 6 of 35 / 8 of 33 | 10 of 38 / 7 of 39 / 7 of 39 / 8 of 37 | 1 of 5, 2 of 7, 2 of 5, 1 of 4 / 0 of 6, 2 of 7, 2 of 7, 1 of 6 / 1 of 5, 2 of 7, 1 of 7, 1 of 4 / 1 of 5, 3 of 8, 1 of 5, 0 of 4 | passes ×4 | none counts |
| Alerts, 7-day, notable, Colorado, L3 | 3 of 22 | 3 of 23 | 0 of 4, 0 of 3, 1 of 4, 0 of 1 (nc) | passes on three seasons (11 events) | none counts |

- **Cells tried: the scorer's 81** (recall and alerts, 3-day and 7-day windows, three tiers, each lead, three
  regions). 58 have under 20 events through 2024–25 and fail at the first step, every very rare cell and all rare
  cells but Colorado's recall among them. Of the 23 above, **16 pass counted by gauge-days and blocks, 0 counted by
  10+ events.** **On the six-season pool** (the published headline and 2025–26 columns added): each of the 16 has 20+
  events and stays on its side of half, with and without edge events; the two cells at exactly half (Utah recall at
  L3, Utah alerts at L6) had already failed on the seasons; and one more cell reaches 20 events (alerts, notable,
  Tetons, L6: 7 of 22 hit in full; 5 of 18 before), which **has no season count here: not checked, no claim.**
  Without edge events the verdicts are the same (Colorado recall at L3 then has two ties). A counted
  season here holds 3 to 12 events (15 to 126 gauge-days).
- **The well-paired gauges alone (mine, the scorer's grouping on those gauges), by gauge-days and blocks.**
  Loveland Basin and Berthoud Summit, recall, notable: missed 16, 19, 20 of 26 pooled through 2024–25 at L3, L5, L7
  (18, 21, 23 of 29 on six seasons); by season 4 of
  4, 3 of 6 (tie), 4 of 7, 2 of 3; 4 of 4, 4 of 6, 5 of 7, 2 of 3; 4 of 4, 5 of 6, 5 of 7, 3 of 3: passes at each.
  Grand Targhee alone: 16, 13, 17 of 23 pooled through 2024–25 (18, 15, 19 of 26 on six seasons); by season 4 of 5, 4 of 5, 4 of 6, 2 of 3 (nc: 9 gauge-days) at L3;
  2 of 5, 3 of 5, 3 of 6 (tie), 2 of 3 (nc) at L5; 5 of 5, 4 of 5, 4 of 6, 2 of 3 (nc) at L7: passes at L3 and L7
  on three seasons, fails at L5 (2022–23 the other way). Colorado's alerts on the two well-paired gauges (pooled
  through 2024–25 only; their 2025–26 counts are not in my output, so the six-season pool is not checked): 7 of 22
  hit at L3 with two seasons counting (fails), 5 of 26 at L5 with three (0 of 6, 1 of 6, 2 of 7: passes), under 20
  events at L6 and L7. Colorado's rare recall and 7-day cells on those two gauges: under 20 events (11, 13, 9).
  **So the Colorado alert result is the six-gauge pool's, where a split comes easier, not the well-paired gauges'.**
- **Recall fell from three days to seven** (the lead-time section's sign test on gauge-cycles: 51 and 13 of 227
  through 2024–25; 57 and 13 of 260 on six seasons; P under 0.0001 either way, with gauge-cycles as independent). By season: 10 and 2 (n=50), 19 and 1 (n=59), 5 and 4 (n=50), 6
  and 0 (n=33); each season counts either way (99–177 gauge-days, 10–17 blocks; 17–30 events). **Passes.** By
  event instead, not the page's statistic (an event leans the way most of its gauge-cycles do, mine): 9 and 2, 11
  and 1, 2 and 2, 5 and 0; pooled to 2024–25, 32 and 9 (P 0.0004); six seasons, 37 and 9. **Three against five**
  (28 and 12, P 0.017, through 2024–25; 33 and 17, P 0.033, six seasons): 6
  and 2, 9 and 1, 3 and 5, 5 and 5: fails, 2024–25 the other way.
- **Utah's alerts against Colorado's, and Utah's alert rate falling at seven days:** not met pooled through 2024–25
  (lead-time section: P 0.39 counting splits; P 0.22); not recomputed on six seasons, so no season check is run and
  no claim is made.

### Limits of this re-read
- **A consistency check, not new evidence.** The same days and events as the two readings; the per-season counts
  are small (a lead-time season is 3 to 12 events) and §3 asks only for a sign. Seasons share nothing but the
  gauges; days within a season share storms.
- **Three things §3 did not settle on Dec 17, all stated above rather than chosen quietly:** how a cell of events is counted
  as site-days (settled by Aybars Dec 18: Table S4); what "the other way" is for a share (I took the side of one half the section's own sentence names);
  and how its six-season pool meets a range test that is defined version by version.
- **The "within 10%" test is a count.** It has no chance bound, and a zero 10th percentile makes a low miss
  impossible: at the stake that is 19–31% of wet-forecast days at leads 1 and 2 (mine, Table S2).
- **Not rerun by anyone else.** The recount reproduces the pooled tables, but the per-season rows exist only in my
  scratch output. Unchanged from the sections re-read: no column is today's Blend; gauges and one stake, not
  resorts; Jackson Hole has no well-paired gauge; the lead-time run is the raw Blend, one run a day, not the scan.

### Against the page's earlier statements
- **"Over half were missed outright at every lead in every region (53–76%)"** (lead-time section): true of the
  cells pooled through 2024–25 (with 2025–26 added, Utah at three days is exactly half, 19 of 38); at Utah it does not survive the seasons (above). Reworded there to say so.
- **Lead-time proposal 2** (a Blend 3-day total under a tier cut is no reason to hold back a WATCH): for Alta the
  seasons since the patch do not support wording it as "most cycles" (12 of 30 notable events missed outright at
  three days in 2022–23 to 2025–26, 13 shown in full, 5 split; mine). It still agrees with `ROADMAP.md` §3's
  "surface early" as a description at the Teton and Colorado gauges.
- **"2025–26 … too few to test under the single hold-out"** and **"the season-by-season check … has not been
  run"** (lead-time section, three places): run here; those sentences now point to this section.
- **The page legend's "[W] … any forecast reads low there"** stated a tendency as a certainty (deferred from PR
  41): reworded to "picking days by what fell can make a forecast look low there".
- **Range section and "Per gauge":** every verdict stands. "2025–26 is the check" in their reading rule is the
  rule those readings were made under; §3's season check now sits beside it and changes none of them.

### Proposals (nothing edited outside this page, `TODO.md` and `IMPROVE.md`)
1. **For Aybars, `ROADMAP.md` §3: say how a cell that counts events is counted for the season check.** Two forms
   are worked through above with their results, so the choice is made knowing them: (a) the gauge-days of the
   season's events, from 3+ blocks (16 of 23 lead-time cells pass); (b) 10+ events a season (none passes, and with
   six seasons of 3-day cycles almost none could). My recommendation is (a) with one addition, a floor of 5 events
   a season: §3 already takes three blocks as enough for a sign, but a sign from three events is weak.
   That floor is new, has not been applied here, and would be applied only after he and the reviewer agree.
   **Decided Dec 18:** Aybars adopted (a) with the 5-event floor (`DECISIONS.md`); applied in Table S4.
   **Also for him (raised in review):** for the range test, whether §3's pooled step is the page's version test with
   the six-season count beside it (used here) or one six-season count; the second meets the pooled step in more cells
   (under Table S2), nine of them not yet counted by season, three of those unresolved until the thin spans are recounted.
2. **No rule card, tag or notice change now (revised after review).** The notable cells at the Teton gauges and
   Colorado's six gauges pass the season step (Table S4) but are descriptions: the lead-time page has no pooled test for
   a share. **For Aybars:** whether to fix one before any tag (for example an exact binomial against one half, under
   which Tetons L3 and L5, Colorado recall L3 and Utah alerts L5 would fail on today's counts), written down before it is applied and stated as
   chosen after these counts were seen. Until then the lead-time section's proposal 2 stays untagged. The stake's low-end finding fits no card today; if a brief ever
   quotes the Blend's 10th percentile at Alta it could carry `[backtest: n=53–95 a version, 4 seasons]`, and its
   live cell would be the scorecard's Alta rows against that percentile (not logged today).
3. **Scorer output, small, its own PR:** print the per-season counts and block counts beside each pooled cell in
   `blend_score.py` and `leadtime_score.py`, so the next season check is the scorer's and can be rerun; the same
   change the short-range scorer needs (`IMPROVE.md`). The definitions used here are in "How the bar was applied".

## Likely band and odds, graded on rows already logged (Dec 21 2026)

What this checks: whether the likely band and the odds of 6", 12" and 18" that briefs now show (`playbook/method.md`
§4, PR 74) are honest, using forecast rows that already exist. The band and odds add no log columns, so they are
recomputed from each row's low, most likely and high. No new forecasts and no new replays. Script:
`pipeline/band_score.py`.

### Definitions and reading rules (fixed before any result was computed; not changed after)

**Pools, never pooled with each other.**
- **Live:** `live/forecasts.csv`, source `system`, rows with `snow_lo` and `snow_hi` (rows from Dec 15 2026). Truth is
  the scorer's own: `score_forecasts.snow_obs` at the site's primary resort in `pipeline/obs.json`, summed over
  `snow_from`..`snow_to`, counted only when every morning is a verified resort report (`verified_report`). A row whose
  window has not ended or is not verified is "not yet graded" and counted as such. *(Since Dec 22 2026 a same-day
  revision is not a second live row: the first row is graded; `pipeline/score_forecasts.py` header, "Same-day
  revisions". No graded row changed.)*
- **Batch 1:** `replay-data` `replay/forecasts.csv` (frozen 12d0b84; read at 87c4f41), **main set only** (36
  replays). The 12 "surprise" replays were drawn because a big day followed, so their outcomes are selected; they are
  printed beside as counts, never in a rate.
- **Batch 2:** `replay-data` `batch2/forecasts.csv` (frozen 0dc4344; read at 87c4f41, the file unchanged), all 60.
- Replay truth: the private resort record (`private/`, resort reports with `estimated = no`, site names as
  `replay.py` `RESORT_NAME`), summed over the row's report mornings; a row with any morning missing is "not graded".
  Only aggregates leave the PC.

**When the shape applies.** Exactly the brief's condition: `0 < snow_lo < snow_ml < snow_hi` as logged. Every other
row is "band and odds n/a", counted by reason (most likely 0; low 0 with most likely above 0; a tie; a missing
number). n/a rows are never graded for the band or odds; how many of them verified at 6"+ is printed as a count.

**Band.** As the brief shows it: low = ml × (lo ÷ ml)^0.53 and high = ml × (hi ÷ ml)^0.53, each rounded to whole
inches, halves up. A hit is band low ≤ report ≤ band high (inclusive). Target: 50% inside, 25% below, 25% above.

**Odds.** Lines exactly as the brief shows them: 6", 12", 18", plus 24" when the high end is 24" or more; a line under
half the most likely or over 1.5 × the high end is dropped. The stated chance is §4's: z from the side the line is
on, chance = 1 − Φ(z), rounded to the nearest 5%, held to 5–95%. A line verifies when the report is at or above it.

**Units and intervals.** The independent unit is the replay (batches) and the site's report window,
`site + snow_from + snow_to` (live: later issues of the same window are the same unit). Intervals are 90%: 10,000
bootstrap resamples of units with replacement, seed 20261221, the 5th and 95th percentiles by nearest rank.

**Minimum counts.** A cell under 20 graded rows prints counts only. A share or a label needs 30+ graded rows from
10+ units; 20–29 rows, or fewer than 10 units, print the share as a description with no label.

**Labels (descriptions, never findings).**
- Band: "too narrow" when the interval's top is under 50%; "too wide" when its bottom is over 50%; otherwise
  "consistent with 50%". Below and above shares are printed beside, no label.
- Odds, per line (6", 12", 18"; 24" alone) and all lines together: the observed share minus the mean stated chance.
  "Overstated" when the interval of that difference is wholly below 0; "understated" when wholly above; otherwise
  "consistent". A table by stated chance (5–20%, 25–45%, 50%, 55–75%, 80–95%) is printed as counts, no label.
- Brier score of the stated odds beside the Brier score of the pool's own observed share for that line (a
  reference that has seen the answers, so it favours the reference): a description.
- Nothing here is a finding under `ROADMAP.md` §3: the replay forecaster recognised most storms, and there is no
  season-by-season check. A label can support a proposal to Aybars; it changes no rule by itself.
  *Note (review, Dec 21):* "recognised most storms" was loose: the recall counts differ by batch and question
  (Reading below). The rule above stands.

**Sensitivity (description).** Batch 2 is printed again on replays whose leak form says not recognized and that are
not in-sample (`replay.py` `sens_keep`, as the batch 2 reading). Batch 1 is printed again on replays whose leak form
says `recognised = no`.

**Independence, stated before reading.** The 0.53 exponent is the normal quartile-to-decile ratio (0.674 ÷ 1.282 =
0.526), not fitted to any rows, and the odds use the same shape with no fitted number. But batch 1's coverage was in
front of the decision to add the band (PR 74 cites it), so batch 1 is not independent of the choice to use the rule.
Batch 2's forecasts were made with a playbook that already held §4 (pb-33247b4 includes PR 74), so the forecaster
could see how its low and high would be turned into a band; batch 2 is independent of the rule's design, not of the
rule. Live rows are the only unseen test and are expected to be too few to read.

### Results (computed after acb2778; every statement is a description, none a finding)

**What it changes for Aybars: nothing today.** The likely band behaves as an even-chance band on both replay
batches. The odds run low: the report reached 6" more often than the brief's odds said, by about 10 to 14 points,
in both batches. Live rows are far too few to read. No rule changes from this; proposals below.

Run: `python pipeline/band_score.py --main . --rd <replay-data at 87c4f41> --resort private/… --resort private/…
--out <summary.md>`. Band n is graded rows; odds n is lines (a row gives up to four), and an odds cell's minimums
count the rows that give a line, as the definitions say (fixed in review, PR 85; no replay label moves: a one-line
cell has one line per row, and the all-lines labels rest on at least 64 rows (batch 1) and 146 (batch 2) that give a
6" line; the sensitivity rows carry no label here). Units are replays
(batches) and site report windows (live). These grade odds recomputed from each row's numbers, not the text a brief
printed (the Dec 20 brief's A-Basin line, 3–12", most likely 7", left out the 18" line at exactly 1.5× the high end).

**Which rows apply.** About half the replay rows get "band and odds n/a": batch 1 main set 117 of 184 graded rows
(most likely 0: 75, low 0: 42), batch 2 152 of 313 (99, 53). Of those n/a rows, 4 (batch 1) and 1 (batch 2)
reported 6"+. Shape rows graded: batch 1 67 (25 replays), batch 2 161 (47 replays), live 5 (5 windows); the
surprise set's 21 shape rows are left out (outcome-selected).

| Band, inside (90% interval) | Below | Above | Label |
|---|---|---|---|
| Batch 1: 56.7% [46.1, 68.0], n=67 (25) | 14.9% | 28.4% | consistent with 50% |
| Batch 1, not recognised: 55.8% [42.1, 69.2], n=43 (19) | 16.3% | 27.9% | consistent with 50% |
| Batch 2: 56.5% [50.0, 63.0], n=161 (47) | 13.7% | 29.8% | consistent with 50% |
| Batch 2, not recognized and not in-sample: 63.6%, n=22 (6) | 4.5% | 31.8% | no label (6 units) |
| Live: 3 of 5 (5 windows) | 1 | 1 | counts only |

| Odds: observed − mean stated, points (90%) | Batch 1 (main) | Batch 2 |
|---|---|---|
| 6"+ | +10.3 [+0.8, +18.2]; 41.2% stated, 51.6% reached; n=64 (25): **understated** | +14.0 [+7.5, +20.6]; 38.7% → 52.7%; n=146 (45): **understated** |
| 12"+ | +7.5 [−1.2, +17.2]; n=55 (24): consistent | +6.1 [+0.3, +11.8]; n=122 (44): **understated** |
| 18"+ | +4.3 [−4.8, +15.9]; n=23 (16): no label | −4.6 [−10.1, +1.5]; n=60 (33): consistent |
| 24"+ | no lines | 3 of 12 reached (10): counts only |
| All lines | +8.3 [+2.2, +14.4]; n=142 (25): **understated** | +7.4 [+2.6, +12.2]; n=340 (47): **understated** |
| All lines, sensitivity rows | +9.0 [+0.3, +18.0]; n=94 (19) | +9.0 [+4.2, +12.1]; n=44 (6): no label |

Brier scores, all lines, each line against its own observed share (rerun Dec 21 at head 30e1e22 on replay-data 87c4f41 and the private record; the
first run used one pooled share and was withdrawn): the stated odds 0.184 against 0.197 in batch 1 (142 lines, 67 rows,
25 replays) and 0.167 against 0.201 in batch 2 (340 lines, 161 rows, 47 replays). On the sensitivity rows 0.185 against
0.215 (94 lines, 43 rows) and 0.137 against 0.170 (44 lines, 22 rows: no label). No label moved. Lower is closer; the
reference saw the answers, and this is a description. By stated chance, all lines (reached of lines): batch 1
5–20% 16 of 83, 25–45% 11 of 27, 50% 5 of 10, 55–75% 11 of 17, 80–95% 5 of 5; batch 2 25 of 187, 37 of 76,
15 of 20, 23 of 37, 19 of 20. Live: 6 lines from 5 rows (5 windows), 1 reached: counts only.

**Reading.** Both pools point the same way: inside the band a little over half the time, with misses about two
to one above the band rather than below, and the odds of reaching a line short by about 7 to 8 points over all
lines (10 to 14 at 6"). That matches the 80% range's lean (batch 1's misses were mostly above the top). One
explanation is a most likely number set low; spread, rounding to whole inches and the mix of storms could each give
the same aggregate, and these tables cannot tell them apart: a hypothesis, not a reading. These are descriptions. Recall was asked differently in each batch:
in batch 1, 45 of 48 replays named the season but 11 of 48 said they recognised the period (8 of the 36 main-set
replays used here); in batch 2, 40 of 60 were flagged recognized under a different question. There is no
season-by-season check, and batch 1 was in front of the decision to add the band. Batch 2 is independent of the rule's design (no number was
fitted), not of the forecaster knowing the rule. The rows not recognized agree in direction but are few (batch 2: 6
replays).

**Limits.** Replay rows are leads 1 and 2 (day 1, days 2–3) and resort headlines, not live stakes; live rows
cover up to five days. The band is graded as the brief shows it, rounded to whole inches with endpoints
counted as hits. Rounding can widen or narrow the interval (Dec 16 live: Steamboat 3.81–6.41" shows as 4–6", Snowmass
1.39–2.89" as 1–3"), and inclusive endpoints raise coverage for whole-inch reports.
Half the replay rows get no band or odds at all, so these numbers say nothing about light or dry calls.

### Proposals (nothing edited outside this page, `TODO.md` and `IMPROVE.md`)
1. **Keep the band as it is.** Nothing here asks for a change.
2. **Don't retune the odds on these rows.** A shift fitted to recognized replays would tune to memory. Instead,
   grade the live rows with this script at the first scorecard reading (`TODO.md` B) and decide there; if the live
   6" line also runs 10+ points short on 30+ rows, test where the shortfall comes from (most likely number, spread or
   rounding) before changing anything.

## Big-day under-call: where the report fell when NBM called 6" or more (PLAN §9 step 1; first reading, Dec 21 2026)
Rules: `research/PLAN.md` §9, merged as PR 90 (74f5637) before any result and not changed here; code PR 91 (10aa86c).
What ran: `pipeline/formula_fit.py diagnose --reviewed` at main 10aa86c (blob 2ac68e5, sha256
`ebe8e059ca9ae2e38c9918515931cc4145ae887f7add450bf1de82df524a1678`), research-data 5840c45, replay-data 87c4f41, after
the counts-only `--check` was read on PR 91. Output: `replay-data` `bigday/` at 0c3cf00. `manifest.json` (version
`bigday-v1`, outcome 2) gives sha256 for `summary.md` `efb5cf2c068a7da76103aaa456b71fa203d287bff23b867c9348f0d25fccf1b9`,
`cells.csv` `efa003a9bff67afa3531f5789d852c8e895787bd308cc3c44161bcb77d199664`, `bounds.txt`
`8e15a49b2ebfaf476dc799e73d4b1ad5b48f2c06b2e7b4197a4ff4cabf21d884` and `script.sha256`
`a2f61a6aba87a108ba6c6e5053e657077307fad475f5ab5d6d677cef63100442`; the four files and the script at main hash to
these (mine). **Every number below is `summary.md`'s at 0c3cf00 unless marked "mine"** (my recount from the published
files, with its source; none uses the private record, which this reading never had).
**Q** = report ÷ forecast; the primary statistic is a cell's median Q with a 90% interval (10,000 resamples of §8's
blocks, seed 20261221). **Cells** are set by the forecast alone: **M** 3" to under 6", **B6** 6" to under 12", **B12**
12"+. **Pool A** is archive raw NBM (the 06z run's snowfall), 2022-23 to 2025-26, against the private resort record.
**Lead 1** is the next morning's report; **lead 2** is the two mornings after that, added together. **Only the ten
pool A B6 cells at the five verdict sites carry a label** (low: interval wholly above 1.10; high: wholly below 0.90;
level: wholly inside; else not separable; a label needs 40 rows from 20 blocks, and a low counts only with the season
check). Everything else on this page is a description: regions, all sites, B12, M, Winter Park, Copper and Snowmass,
single seasons, the older-NBM seasons, pools B and C. "Reached 6"" is the share of a cell's rows whose report was 6"+.

### What this means for Aybars
- **Nothing in a brief changes with this PR.** The run names outcome 2 as §9 words it, "A site-specific under-call":
  two of the ten verdict cells are low and pass the season check, **Jackson Hole lead 2** (median Q 1.52 [1.32, 1.76],
  83 rows in 32 blocks) and **Grand Targhee lead 2** (1.32 [1.21, 1.42], 77 rows in 30 blocks). In plain words: on the
  old NBM, when its 06z run put 6" to under 12" on the two mornings after next at those two resorts, the resort's
  two-morning total came in about a third to a half above it overall; by the script's season check, no season's
  median fell under 1.00 (four seasons counting at each; three of the eight season medians are not published).
- **What follows by §9:** step 2 runs on those two cells only. It fits one scale per cell (candidate S1) and tests
  it against raw NBM on seasons left out of the fit. A pass supports one proposal, a `working` rule card in
  `playbook/model-trust.md` for that site, lead and stake, rechecked live. Until that test is run and read, a brief
  says nothing new about Jackson or Targhee. A fail closes it for that site and lead.
- **The three biggest live days (Steamboat summit twice, Alta once): this run does not explain them.** No Alta cell
  and no Steamboat cell is low. Alta, next morning: NBM's 6" to under 12" calls had median Q 0.94 [0.80, 1.09] (66 rows,
  48 blocks, not separable) and its 3" to under 6" calls 0.92 [0.70, 1.10] (59 rows, 42 blocks, a description).
  Alta, two mornings (lead 2), is not clean: 1.26 [1.05, 1.38] (92 rows, 41 blocks, all on offset windows), wholly
  above 1.00 but not above the 1.10 low bar, so "not separable", and its season check printed "fails" (4 counting, 2
  under 1.00). That is neither a low nor a level; it bears on a two-morning Alta call (the Feb SLC window).
  Steamboat's archive record is the mid-mountain headline, where NBM's next-morning 6" to under 12" calls ran above the
  report (0.77 [0.64, 0.83], 71 rows, 48 blocks, labelled high). The summit stake has no archive history, so nothing
  here speaks to it. Two of the three live days were calls under 6" (5" and 4"), which is cell M, not "called big";
  and two of the three (the Alta 4" and the Steamboat 8") were three-morning windows logged without a range, which sit
  in no cell at all (mine, `live/forecasts.csv` and `summary.md`'s list). §9 does not let this run say why those days
  missed. Being picked by what fell, and a long upper tail, both stay hypotheses.
- **What the tail prints do say (descriptions for the odds, not a correction):** a moderate NBM call turning into a 6"
  report is not rare. At Alta the report reached 6" on 36% of the 59 next-morning M rows; on Steamboat's headline, 20%
  of 79. Those go to the odds decision at the first scorecard reading (below). No odds are retuned here.
- **No next-morning (lead 1) cell is low anywhere.** Pooled over the eight sites, NBM's lead-1 calls ran at or above
  the reports as the call grew: median Q 1.02 [0.95, 1.12] for M (493 rows, 176 blocks), 0.87 [0.83, 0.96] for B6
  (335, 155), 0.73 [0.67, 0.82] for 12"+ (124, 75). These are descriptions, and at lead 1 they are the opposite of a
  general NBM under-call when NBM itself calls big. **Lead 2 is different and is not clean outside Jackson and
  Targhee:** pooled, its B6 median is 1.12 [1.04, 1.23] (543 rows, 122 blocks) and its M median 1.17 [1.08, 1.25] (736,
  139), both wholly above 1.00, and the lead-2 B6 median is above the lead-1 one at 6 of the 7 sites that print both
  (mine; weakness 9 below, with what points the other way).
- **Colorado, site by site.** Steamboat lead 1 is high (above); lead 2 is not separable (0.85 [0.72, 1.04], 107 rows,
  40 blocks). A-Basin lead 1 has 19 rows, counts only; lead 2 has 40 rows in 18 blocks, under the block bar, so no
  label (0.81 [0.63, 1.00]). Winter Park, Copper and Snowmass are descriptions only (Table D3); none is a verdict site.
- **Before leaning on the Jackson and Targhee result, read "What weakens the two low cells" below.** Both are two-morning
  sums, both are the same storms, Targhee's rows all use a shifted NBM window, and Jackson's is the resort headline,
  not the Rendezvous Bowl stake the live card scores. "Site-specific" is §9's name for the outcome (one to four cells
  low), not a showing that the shortfall stops at those two resorts: lead 2 runs above lead 1 at most sites (weakness 9).

### Table D1: the ten verdict cells (pool A, B6; the only labelled cells). The season check gates a low only; its column is the script's print
| Site (stake) | Lead | Rows / blocks (offset rows) | Median Q [90%] | Label | Season check, as printed | Q 75th / 90th | Reached 6" |
|---|---|---|---|---|---|---|---|
| Alta (Collins plot) | 1 | 66 / 48 (0) | 0.94 [0.80, 1.09] | not separable | fails (4 counting, 4 under 1.00) | 1.28 / 1.61 | 0.70 |
| Alta | 2 | 92 / 41 (92) | 1.26 [1.05, 1.38] | not separable | fails (4 counting, 2 under 1.00) | 1.71 / 2.46 | 0.74 |
| Jackson Hole (headline) | 1 | 54 / 37 (0) | 1.08 [0.89, 1.29] | not separable | fails (3 counting, 1 under 1.00) | 1.44 / 1.61 | 0.87 |
| **Jackson Hole (headline)** | **2** | 83 / 32 (19) | **1.52 [1.32, 1.76]** | **low** | passes (4 counting, 0 under 1.00) | 2.07 / 2.33 | 0.90 |
| Grand Targhee | 1 | 52 / 35 (0) | 0.83 [0.72, 1.02] | not separable | fails (2 counting, 2 under 1.00) | 1.15 / 1.32 | 0.65 |
| **Grand Targhee** | **2** | 77 / 30 (77) | **1.32 [1.21, 1.42]** | **low** | passes (4 counting, 0 under 1.00) | 1.63 / 2.08 | 0.84 |
| Steamboat (mid-mountain headline) | 1 | 71 / 48 (0) | 0.77 [0.64, 0.83] | high | fails (4 counting, 4 under 1.00) | 0.98 / 1.28 | 0.58 |
| Steamboat | 2 | 107 / 40 (28) | 0.85 [0.72, 1.04] | not separable | fails (4 counting, 2 under 1.00) | 1.21 / 1.72 | 0.65 |
| Arapahoe Basin | 1 | 19 / 18 (0) | counts only | none | unavailable | | |
| Arapahoe Basin | 2 | 40 / 18 (15) | 0.81 [0.63, 1.00] | no label (18 blocks) | fails (2 counting, 2 under 1.00) | 1.03 / 1.64 | 0.60 |

- **The two lows are the finding (`ROADMAP.md` §3, as the script reports the season check).** Each has 40+ rows from
  20+ blocks, an interval wholly above 1.10, four seasons counting and none under 1.00. Published single-season
  medians (20+ rows only; descriptions): Jackson 2022-23 1.63 [1.31, 2.30] (22 rows, 7 blocks), 2024-25 1.55 [1.31,
  1.95] (22, 9), 2025-26 1.47 [1.08, 1.78] (23, 8); Targhee 2024-25 1.34 [1.24, 1.43] (26, 10), 2025-26 1.19 [0.56,
  1.39] (25, 7). The other three season medians are under 20 rows and not printed (weakness 6 below).
- **"Not separable" is not "level".** No cell is labelled level. Six cells are not separable, one prints no label and
  one prints counts only: in those eight this run decides nothing, in either direction.
- **The high at Steamboat lead 1 gets §9's treatment and no more.** §9 lets a high rule a shortfall out in that cell
  (NBM's 6" to under 12" next-morning calls did not run under the mid-mountain headline). It builds no correction: S1
  only scales up, and §9 names no scale-down. It is not a reason to cut a Steamboat call, and it says nothing about
  the summit stake. Against reading it as "cut NBM at Steamboat": batch 2's scaled-down formula was no closer than raw
  NBM there (batch 2, proposal 6; 21 rows).
- **A-Basin lead 2 carries the gap caveat** ChatGPT ruled on (PR 91, bound 3): in 2023-24, 67 of its 152 lead-2 rows due
  have no usable report, over the 40% bound. The caveat is on this line only; its lead 1 that season is inside the bound.

### Table D2: the M cells at the same sites (NBM 3" to under 6"; descriptions, no label). Two of the three live days were calls in this band
| Site | Lead | Rows / blocks | Median Q [90%] | Q 75th / 90th | Reached 6" |
|---|---|---|---|---|---|
| Alta | 1 | 59 / 42 | 0.92 [0.70, 1.10] | 1.65 / 2.65 | 0.36 |
| Alta | 2 | 78 / 38 | 1.20 [0.95, 1.64] | 2.13 / 3.19 | 0.47 |
| Jackson Hole (headline) | 1 | 63 / 39 | 1.42 [1.28, 1.62] | 1.90 / 2.60 | 0.63 |
| Jackson Hole (headline) | 2 | 88 / 37 | 1.70 [1.42, 1.99] | 2.44 / 3.17 | 0.67 |
| Grand Targhee | 1 | 71 / 49 | 1.07 [0.94, 1.17] | 1.63 / 2.02 | 0.38 |
| Grand Targhee | 2 | 78 / 38 | 1.12 [0.87, 1.34] | 1.74 / 2.43 | 0.44 |
| Steamboat (headline) | 1 | 79 / 51 | 0.74 [0.65, 0.96] | 1.17 / 1.84 | 0.20 |
| Steamboat (headline) | 2 | 113 / 47 | 0.94 [0.85, 1.05] | 1.56 / 2.12 | 0.38 |
| Arapahoe Basin | 1 | 57 / 36 | 0.69 [0.56, 0.83] | 1.08 / 1.60 | 0.19 |
| Arapahoe Basin | 2 | 86 / 41 | 0.75 [0.70, 1.00] | 1.40 / 1.92 | 0.26 |

### Table D3: the three beside sites, B6 (assumed 5 am report clock; descriptions, in no verdict)
| Site | Lead | Rows / blocks | Median Q [90%] | Reached 6" |
|---|---|---|---|---|
| Winter Park | 1 | 25 / 19 | 1.15 [0.82, 1.25] | 0.72 |
| Winter Park | 2 | 56 / 28 | 0.98 [0.85, 1.20] | 0.73 |
| Copper | 1 | 26 / 23 | 0.82 [0.73, 1.10] | 0.58 |
| Copper | 2 | 48 / 22 | 1.06 [0.86, 1.19] | 0.79 |
| Snowmass | 1 | 22 / 19 | 1.08 [0.92, 1.34] | 0.77 |
| Snowmass | 2 | 40 / 26 | 1.26 [1.03, 1.62] | 0.72 |

Other descriptions, each with its n. Snowmass M ran above NBM at both leads (1.22 [1.18, 1.43], 56 rows, 39 blocks;
1.57 [1.47, 1.84], 86, 37). All sites, lead 2: M 1.17 [1.08, 1.25] (736, 139), B6 1.12 [1.04, 1.23] (543, 122), B12 0.91
[0.86, 1.01] (242, 77). B12 at lead 1: Alta 0.80 [0.72, 0.89] (55, 37; reached 12" on 0.67), Steamboat headline 0.54
[0.50, 0.64] (28, 21; reached 12" on 0.25); Jackson, Targhee and every other Colorado site under 20 rows, counts only.
The older-NBM seasons (2020-21 and 2021-22, descriptions, under 20 blocks each) point the same way at the two flagged
cells: Jackson lead 2 B6 1.66 [1.11, 1.86] (44 rows, 13 blocks), Targhee 1.39 [1.00, 1.63] (46, 14); and at Steamboat
lead 1 B6, 0.71 [0.64, 0.85] (32, 17).

### What weakens the two low cells (for the reviewer; none is resolved here)
1. **Both are lead 2: two mornings added together.** A 6" to under 12" two-morning total is a lighter call per day than
   the same amount in one morning, and neighbouring lead-2 rows share a morning. At lead 1 neither site is low:
   Jackson 1.08 [0.89, 1.29] (54 rows, 37 blocks), Targhee 0.83 [0.72, 1.02] (52, 35), whose interval leans the other way.
2. **The two cells are largely the same storms.** A site cell resamples its region's blocks. The Jackson region's
   lead-2 B6 cell has 34 blocks; Jackson Hole has rows in 32 and Targhee in 30, so at least 28 are shared (mine: 32 +
   30 − 34). Read it as one regional signal seen at two resorts, not two independent results. The region line is a
   description: 1.42 [1.31, 1.52], 160 rows, 34 blocks.
3. **Units are blocks, not rows.** 83 rows from 32 blocks and 77 from 30 are about 2.6 rows a block (mine). Bound (4)
   was outside: the largest lead-2 B6 block holds 20 rows, and there are two of them among 122 blocks and 543 rows
   (ChatGPT ruled proceed; the bootstrap resamples whole blocks). Neither 20-row block can be in the Jackson region,
   where a site's largest lead-2 B6 block is 7 rows and the two sites' largest in one season add to 12 at most (mine,
   `check.txt` season lines; it assumes a block sits inside one season, which the unit counts adding up across seasons
   supports). Row counts are still not independent power.
4. **Offset NBM windows.** All 77 of Targhee's rows use NBM periods that do not end on the report hour (§8: two hours
   early at Targhee's lead 2), against 0 of 52 at lead 1, so the swing from 0.83 to 1.32 at Targhee comes with a change
   of window as well as of lead. At Jackson 19 of 83 rows are offset and 64 tile exactly (mine: 83 − 19). No median is
   printed for exact and offset rows apart.
5. **Jackson's low is on the resort headline.** The same test against the Rendezvous Bowl record, on the 81 of the 83
   rows that have one, gives 1.38 [1.22, 1.62] (32 blocks) beside the headline's 1.56 [1.33, 1.77] on those rows.
   That is outcome 6's side-by-side line, a description with no label: the Bowl record's clock matched once in three
   (§9). A step-2 pass would name the headline and would not carry to the Bowl.
6. **Targhee's record.** Its lead-2 B6 cell lost 27 of 104 rows due to estimated or missing mornings (Jackson: 3 of
   86), 25 of them in 2022-23 and 2023-24 (16 of 30 and 9 of 21; mine, `check.txt`). The script's "estimated mornings
   may be the big ones" test does not flag it (B6 gap share below the site's all-row share). Those two seasons, with
   14 and 12 rows, and Jackson's 2023-24 with 16, count in the season check but are under the 20-row print floor, so
   their medians are not published: the check's "0 under 1.00" can be confirmed for five of the eight season cells
   only from what is on `replay-data`. Targhee's 7:00 report time is the resort's own statement, and whether its
   headline is the Chief Joseph plot is unconfirmed (`pipeline/obs.json`).
7. **Ten cells at 90%.** §9 puts the chance of one false low among ten cells at about 40% and names the season check
   as the guard. Eight of the ten could carry a label here (mine).
8. **Archive NBM is v4.1 to v4.3; briefs read v5.x.** Seasons and versions split alike, so the season check cannot
   tell a site effect from a version effect. Only live rows show whether it carries over.
9. **Lead 2 runs above lead 1 at most sites, so the two lows may be the largest part of a lead-2-wide shift, not
   something special to Jackson and Targhee (descriptions; this run tested no lead against another).** The lead-2 B6
   median is above the lead-1 median at 6 of the 7 sites that print both: Alta 0.94 to 1.26, Jackson 1.08 to 1.52,
   Targhee 0.83 to 1.32, Steamboat 0.77 to 0.85, Copper 0.82 to 1.06, Snowmass 1.08 to 1.26; Winter Park goes the other
   way, 1.15 to 0.98; A-Basin's lead 1 is counts only (mine, `cells.csv`; rows and blocks in Tables D1 and D3). In M it
   is 7 of 8, Winter Park again the exception (mine). Pooled lead 2: B6 1.12 [1.04, 1.23] (543 rows, 122 blocks) and M
   1.17 [1.08, 1.25] (736, 139), both wholly above 1.00. Alta lead 2 B6 is 1.26 [1.05, 1.38] (92, 41): wholly above
   1.00, short of the 1.10 bar, season check "fails" with two of four seasons under 1.00 (published: 2022-23 1.55
   [1.25, 2.16], 20 rows, 10 blocks; 2023-24 1.46 [1.14, 1.81], 28, 11; 2024-25 0.90 [0.53, 1.28], 25, 10; 2025-26 has
   19 rows and is not printed). **Against a general lead-2 under-call:** Colorado's pooled lead-2 B6 is 0.97 [0.85,
   1.05] (291, 47), Steamboat's 0.85 and A-Basin's 0.81 sit under 1, and pooled lead-2 B12 is 0.91 [0.86, 1.01] (242,
   77). **Why this run cannot say which:** the seven sites are not seven independent draws (two share the Jackson
   region's blocks, four Colorado's); the two leads' intervals overlap at every site but Jackson and Targhee (mine);
   and lead and window change together (276 of the 543 pooled lead-2 B6 rows are offset, all 92 of Alta's, none at
   lead 1), as in weaknesses 1 and 4. What it bears on: a Jackson-only or Targhee-only S1 scale may be fitting part
   of a lead-wide effect, so a step-2 pass would not show the effect is local; and Alta two-morning calls stay open.

### Hand-off to the odds decision (§9; `DECISIONS.md` Dec 21; "Likely band and odds, graded", proposal 2). Nothing is retuned
- **The number part, for raw NBM.** Named sites, as §9 words outcome 2: Jackson Hole lead 2 and Grand Targhee lead 2,
  where the middle ran low (pending step 2). **Ruled out as "not the number": one B6 cell, Steamboat lead 1 on the
  mid-mountain headline** (high; interval top 0.83). No cell is level. Three more cells have an interval top at or
  under 1.10 without a level or high label (Alta lead 1 1.09, Targhee lead 1 1.02, Steamboat lead 2 1.04; mine). I
  read §9's "level or high" as the label, so they stay "not decided"; the reviewer may read it by the interval.
- **The upper-tail prints** are the last two columns of Tables D1 and D2. Even where the middle was not low the
  report often reached the bar: Alta lead 1 B6 reached 6" on 0.70 of 66 rows with a 90th-percentile Q of 1.61;
  Steamboat lead 1 B6, the high cell, on 0.58 of 71. In M cells the 90th-percentile Q runs from 1.60 to 3.19, and
  the share reaching 6" from 0.19 (A-Basin lead 1, 57 rows) to 0.67 (Jackson lead 2, 88 rows).
- These are raw NBM on resort records, not the brief's odds on the brief's calls. They say where NBM's own number
  left room above it; whether the brief's 6" line is short is for the live rows.

### Pools B and C (calibration descriptions, each pool alone; no comparison with pool A and no "ours lower")
- **Pool B, live calls (source `system`):** four rows in a cell with a verified report, one each at Steamboat, Winter
  Park, A-Basin and Copper, all lead 1 M: counts only. Eleven live rows have no snow range and sit in no cell. The
  live scorer shows a compare stake and never scores it, so §9's per-row lines (Steamboat summit against mid,
  Rendezvous Bowl against Raymer) were dropped, as §9 directs.
- **Pool C, batch 1 forecaster (main set; leak caveat: the forecaster may have remembered the storm).** One cell
  reaches 20 rows: all sites, lead 2, M, 1.20 [0.75, 1.80], 21 rows in 10 storm clusters. Its sensitivity rows (the
  leak check's, as the script prints them again): 12 rows in 7 clusters, counts only. Every other cell is counts only.
- **Pool C, batch 2 forecaster (leak caveat as above), all sites.** Lead 1 M 1.00 [1.00, 1.25] (27 rows, 14 clusters;
  no sensitivity row); lead 1 B6 1.11 [1.00, 1.20] (20, 12; reached 6" 0.90; sensitivity 4 rows, 2 clusters, counts
  only); lead 2 M 1.00 [0.83, 1.20] (54, 22; sensitivity 8 rows, 3 clusters, counts only); lead 2 B6 1.27 [1.00, 1.50]
  (30, 18; reached 6" 0.70; sensitivity 4 rows, 2 clusters, counts only). No site cell reaches 20 rows.
- **Pool C, batch 2 raw NBM:** every cell under 20 rows, counts only.
- A comparison of our calls with NBM's needs paired calls on the same site, window and issue morning (§9, outcome 5):
  that is the live card's job.

### What this can and cannot support
- **Can:** outcome 2 as named, on archive NBM v4.1 to v4.3 against the resort headline: a low at Jackson Hole lead 2
  and at Grand Targhee lead 2 that passes the season check, and so the step-2 test on those two cells. That Steamboat's
  lead-1 B6 cell rules a shortfall out on the mid-mountain headline. The tail prints, as descriptions.
- **Cannot:** any change to a brief's number, range or odds now. That the live big days are explained, or that they
  are chance. Anything about Steamboat's summit or about Rendezvous Bowl as a scored stake. That Alta, A-Basin or any
  not-separable cell is level. That lead 2 is level anywhere, or that the shortfall is confined to Jackson and
  Targhee (weakness 9). Any lead past 2 (D+3). Any 12"+ correction (§9 builds none). Anything about our own
  calls against NBM's. Anything on NBM v5.x.
- **No rule card is proposed.** §9 attaches the proposal to a step-2 pass, not to step 1.

### What looked wrong (none changes the outcome)
1. **The "estimated mornings may be the big ones" lines print "yes" for a site inside the bound,** which reads
   backwards (known on PR 91). My recount of the 16 lines: no site is flagged; the largest B6 gap share above the
   all-row share is 1.4 points (Copper lead 2), against a flag at 15.
2. **`manifest.json` hashes four files; `check.txt` is in the folder and not in it.** `bounds.txt` is `check.txt`'s
   Bounds section line for line (mine), so the bounds are covered, the count tables are not.
3. **The season-check column prints "fails" on cells that are not low,** where the check decides nothing. On the high
   cell (Steamboat lead 1, "4 counting, 4 under 1.00") the four seasons agree with the label; "fails" there is not a
   failed test. §9 defines no season check for a high.
4. **Three season medians behind the two "passes" are not published** (weakness 6): by design (PR 91, thin cells),
   but the guard on the verdict cannot be checked in full from the aggregates.
5. **Consistency checks that came out clean (mine):** `summary.md` equals `cells.csv` on all 365 lines; Utah's rows
   equal Alta's in every field, the region having one site; Jackson's and Colorado's region rows and offset rows equal
   their sites' sums and the three regions sum to the all-sites rows and blocks; the 48 single-season lines' rows and
   blocks equal `check.txt`'s; bound (5)'s 30 and 68 equal the B6 and B12 rows of the two forecaster sets; no cell
   under 20 rows prints a value.
6. **Cosmetic:** "−0.00" medians; the single-season tables run 2023-24, 2022-23, 2024-25, 2025-26.
7. **Outside the run's files:** `pipeline/obs.json`'s `_reports_note` still calls Targhee's report time "unstated"
   while its own Targhee entry gives 07:00 as stated by the resort. Reported, not fixed.

### Against the page's earlier statements (listed for rewording, none applied)
- **Batch 1 and batch 2, "Big days were under-called, by us and by NBM alike":** those rows were picked by what
  fell. Picked by NBM's own call, the pooled lead-1 B6 and B12 medians sit under 1 (0.87 and 0.73, above). At lead 2
  that does not hold for B6: pooled 1.12 [1.04, 1.23] (543 rows, 122 blocks) and Alta 1.26 [1.05, 1.38] (92, 41; not
  separable, season check fails), both wholly above 1.00, with pooled B12 at 0.91 [0.86, 1.01] (242, 77). The two
  cells labelled low are Jackson and Targhee lead 2 on the headline; "site-specific" is §9's label for that count of
  cells, and lead 2 is not shown clean elsewhere (weakness 9). Reword to "on rows picked by the report"; the two
  views do not contradict each other at lead 1, and at lead 2 the forecast-picked view also leans low for B6.
- **"Likely band and odds, graded", Reading ("one explanation is a most likely number set low ... these tables cannot
  tell them apart"):** still true for the forecaster's odds, which this run did not grade. For raw NBM the number part
  now has the answer in the hand-off above, cell by cell.
- **Batch 2, proposal 6 (Steamboat: NBM closer than the scaled-down formula, 21 rows):** not contradicted. NBM's
  lead-1 B6 calls ran above the headline here (0.77), and a larger cut was not closer there. No rewording.
- **§9's own prior ("the published prior leans [to outcome 1] at lead 1"):** it held at lead 1 (no low; one high).
  Outcome 2 came from lead 2, which the prior did not speak to beyond the pooled 1.12.
- **formula-v1's F0 table:** reproduced exactly (bound 1: all six row and block counts, the "Rows left out" table,
  and 0.87). No rewording.

### Proposals (nothing edited outside this page, `TODO.md` and `IMPROVE.md`)
1. **No change to any brief, range, odds line or rule card.** Bears on every 6"+ call: none moves on this reading.
2. **Next job, as §9 orders it: `sc-builder` adds S1's fit and held-out check to `formula_fit.py diagnose`** for Jackson
   Hole lead 2 and Grand Targhee lead 2 only, full review, then the run on the PC and a reading. Bears on the most
   likely two-morning total in a Jackson brief two to three days out. Note for the builder (mine, `check.txt` counts):
   with one season left out the training cells hold 60 to 67 rows from 23 to 25 blocks at Jackson and 51 to 65 rows
   from 20 to 24 blocks at Targhee. No fold misses the 40-row, 20-block label bar on counts, but the thinnest (Targhee
   without 2024-25: 51 rows, 20 blocks) sits exactly at it; one block fewer would miss it, and that fold would then
   keep raw NBM, as §9 says. (This assumes a block stays inside one season, as weakness 3 does.)
3. **In the same PR, prints that decide nothing (post hoc, to be labelled so):** the Jackson lead-2 B6 median on
   exact-tiled and on offset rows apart; which region holds the two 20-row blocks; `check.txt` in the manifest; "n/a"
   in the season-check column for a cell that is not low; the reversed yes or no. Bears on how far the Jackson and
   Targhee result can be trusted.
4. **Before any Targhee card: confirm that Targhee's headline is the Chief Joseph plot** and fix the `obs.json` note.
   Bears on a Targhee day inside a Jackson trip.
5. **Carry Tables D1 and D2's tail columns to the first scorecard reading (`TODO.md` B)** as §9's hand-off. Bears on
   the 6" odds line in a brief. No retune before live rows.
6. **Leave `IMPROVE.md`'s interim brief line as it is** (its six-day condition is its own), and read Steamboat summit
   and mid side by side by hand when Dec 22-23 is verified (`TODO.md`, Dec 24), since the live scorer does not score
   the compare stake. Bears on Steamboat day-trip calls.
7. **For the Jan 10 playbook review:** the Bowl and headline lines side by side (weakness 5) go to the Jackson site
   file as outcome 6's description. Bears on reading a Jackson headline call against the Bowl stake.
8. **A question for Aybars, not answered here: leads 3 and later.** §9 set them aside with "a later amendment if
   outcome 2 fires", and it fired. The archive rows stop at D+3, so this result does not reach a Jackson call made
   further out than that. An amendment needs a new row builder and a design PR; I would wait for step 2's result
   before asking for it. Bears on when a Jackson trip can lean on a corrected number.

### Step 2: the correction test (S1) at Jackson Hole and Grand Targhee, lead 2 (PLAN §9 "Step 2"; first reading, Dec 21 2026)
Rules: `research/PLAN.md` §9 "Step 2", fixed in PR 90 (74f5637) before any result and not changed since (mine: no diff
in `PLAN.md` from 74f5637 to fd89181); code PR 93 (fd89181). What ran: `pipeline/formula_fit.py diagnose --reviewed
--s1` at main fd89181 (blob 21ada0e, sha256 `8360679a073aeb919234a93119a117d74f4c3c8d404bd57d2babea7dc507787f`),
research-data 5840c45. Output: `replay-data` `bigday/` at cbe0906: `s1.md` (sha256
`8ae0a6c8d73c8ae8b60d3f11a3f18c56d1a664874e9e568dc641f9b0d38608e3`), `s1.csv`, `s1_script.sha256`, `check_s1.txt`
(counts-only fold sizes). `manifest.json` there lists nine files; all nine hash to it, and the script at fd89181 hashes
to `s1_script.sha256` (mine). **Every number below is `s1.md`'s at cbe0906 unless marked "mine"**; step-1 numbers are
`summary.md`'s or `cells.csv`'s at 0c3cf00, unchanged at cbe0906. Nothing here uses the private record.
**S1** scales NBM up at one site and lead: N' = N × s for N of 6" to under 12", ramping from N × 1 at 3" to N × s at
6", N unchanged under 3" and at 12"+. One s per cell, held in 1.0 to 2.0, fitted by absolute error on the cell's M and
B6 rows. **The held-out check** leaves each counting season out in turn, redoes step 1's flag and the fit on the other
seasons, and applies that fold's s to the left-out season (raw NBM if the fold does not flag the cell). **T** = the
change in absolute error on left-out B6 rows, |R − N'| minus |R − N|, in inches, averaged within a block and then over
blocks, with a 90% interval from 10,000 block resamples. Below 0 means S1 was closer than raw NBM. **Pass (A):** T's
interval wholly below 0, no counting season's estimate above 0, and on M rows T's interval not wholly above 0. **Fail
(B):** T's interval holds 0 or lies above it. **Not decided (C):** anything else. S1 ran on the two cells step 1
flagged (their M and B6 rows) and at no other site or lead.

#### What this means for Aybars
- **Nothing in a brief changes with this PR.** No number, range, odds line, rule card or method version moves.
- **Jackson Hole passed (A), with limits that matter (next heading).** The site is Jackson Hole; the stake is the
  resort headline; the lead is 2 (the 06z NBM on day D, for the report mornings D+2 and D+3 added together); the
  band is NBM 6" to under 12" for that two-morning total (S1 as run also ramps from 3" to 6"; the proposed card
  leaves the ramp out, proposal 1). Full-set s = 1.55 (fitted on 171
  M and B6 rows); the four folds' s were 1.50, 1.55, 1.55 and 1.70, and all four folds flagged the cell. On left-out
  seasons S1 was closer than raw NBM by 1.28" on average: **T = −1.28" [−2.23, −0.30]** (83 rows, 32 blocks; T is in
  inches of two-morning snow). In plain words: on the old NBM, in seasons the scale had not seen, raising a 6" to
  under 12" two-morning call by about half brought it closer to what the resort's headline reported.
- **Worked example (arithmetic, not a forecast; mine):** an NBM two-morning total of 8.0" becomes 8.0 × 1.55 = 12.4".
  With the folds' s it is 12.0" to 13.6". Under S1 as run, a 4.5" call sits halfway up the ramp: 4.5 × (1 + 0.55 ×
  0.5) = 5.7"; the proposed card would leave 4.5" alone.
- **Grand Targhee failed (B). §9: "closed for that site and lead, and the evidence goes to the odds decision."** Its
  T was −0.08" [−0.59, 0.44] (77 rows, 30 blocks): the interval holds 0. Full-set s = 1.30 (155 M and B6 rows); 3 of
  4 folds flagged. No Targhee correction is built or proposed. Its lead-2 median still ran low in step 1; what closes
  is the idea that one scale fixes it.
- **What the pass allows, by §9:** one proposal, a `working` rule card for Jackson Hole's headline at lead 2, rechecked
  live. It is proposal 1 below, for Aybars's yes in a later PR. I recommend logging it as a shadow number first, not
  adopting it now (proposal 2), mainly because the brief's Jackson number is for Rendezvous Bowl, which this result
  does not reach.
- **The three biggest live days (Steamboat summit twice, Alta once) are still not explained.** S1 tested no Alta or
  Steamboat cell.

#### What the Jackson pass is, and what it is not (`ROADMAP.md` §3; §9)
- **Finding (backtest):** at Jackson Hole, lead 2, NBM 6" to under 12", against the resort headline, S1 was closer
  than raw NBM on left-out seasons (T above; four seasons count; none with an estimate above 0 by the script's count).
  Under `ROADMAP.md` §3 that can lift one card to **`working` at most**, tagged `[backtest: n, research/backtest.md]`,
  never to trusted. §3 calls the season check a consistency check on seasons already read; the unseen test is live.
- **It is not:** the Rendezvous Bowl stake the live card scores (§9: a headline pass does not carry to the Bowl);
  lead 1 (Jackson's lead-1 B6 cell was not separable, 1.08 [0.89, 1.29], 54 rows, 37 blocks); 12"+ (S1 leaves it
  alone); Grand Targhee; any lead past 2; a test on today's NBM (archive v4.1 to v4.3, briefs read v5.x); a test
  against our own calls (batch 2's forecaster has 3 B6 rows with a report here, in 3 storm clusters: counts only).
- **Everything else under this heading and the next is a description.**

#### Weaknesses of the pass (read beside it; none is resolved here)
1. **The test leans toward a pass (`IMPROVE.md`; argued, not simulated).** A cell reaches step 2 only if every
   counting season's median Q on its B6 rows was at or above 1.00. So each left-out season was already known to run
   above NBM when the cell was chosen. The fold redoes the flag and the fit without that season, but the choice of
   cell used it. T's interval does not account for this. Two cells were tested and one passed. Against the lean being
   total: Targhee was chosen the same way and failed. One description from outside the choice bears on it: the
   older-NBM seasons (2020-21 and 2021-22), which no flag, season check, fit or fold used, read the same way on raw NBM
   at this cell, median Q 1.66 [1.11, 1.86] (44 rows, 13 blocks; `cells.csv`; under 20 blocks, no label). That is
   NBM's bias on an older version in two more seasons, not S1 and not T: it speaks to whether the low median was an
   accident of the four seasons that chose the cell, and to nothing more. Targhee's older seasons read 1.39 [1.00,
   1.63] (46 rows, 14 blocks) and S1 still failed there, so a low older median does not predict a pass.
2. **A pass does not show the effect is Jackson's own (step 1, weakness 9).** Lead-2 B6 medians ran above lead-1 ones
   at 6 of the 7 sites that print both, and the pooled lead-2 B6 median is 1.12 [1.04, 1.23] (543 rows, 122 blocks). A
   Jackson-only scale may be fitting part of a wider lead-2 effect. Pointing to the stake instead: Jackson's M cells
   ran above NBM at both leads (lead 1: 1.42 [1.28, 1.62], 63 rows, 39 blocks; lead 2: 1.70 [1.42, 1.99], 88, 37), and
   the same storms did not pass at Targhee (item 7). This run cannot say which.
3. **Offset rows.** 19 of the 83 B6 rows use NBM periods that do not end on the report hour (64 tile exactly; mine).
   T is not printed for the two groups apart.
4. **Blocks, not rows.** 83 rows come from 32 blocks, 7 to 9 blocks a left-out season. Each fold's training cell was
   60 to 67 B6 rows from 23 to 25 blocks.
5. **One of the four season lines is counts only.** Printed: 2022-23 −0.95" (22 rows, 7 blocks), 2024-25 −1.99" (22, 9),
   2025-26 −1.17" (23, 8), each a point estimate with no interval. 2023-24 has 16 rows in 8 blocks and prints no
   value; the script counts it as not above 0. Its sign can be checked from the published lines, since T is a mean
   over blocks: the total and the three printed seasons leave a 2023-24 estimate below 0 (mine; the value is left out
   here because the line is under the 20-row print floor).
6. **The M-row line is a guard, not a result.** T on left-out M rows was −0.36" [−0.70, −0.02] (88 rows, 37 blocks).
   §9 asks only that it not lie wholly above 0. It does not make the 3" to 6" ramp a finding, and the proposed card
   does not carry the ramp (proposal 1).
7. **Targhee failed on largely the same storms.** The two cells share at least 28 of the region's 34 lead-2 B6 blocks
   (step 1, weakness 2). **What that implies:** the pass is about Jackson's headline against its NBM point, not about
   those storms being under-forecast across the range, and it gives nothing to carry to Targhee or the Bowl. A low
   median that passes the season check did not guarantee a closer number. **What it does not imply:** that the Jackson
   pass is wrong. The stakes differ; Targhee's rows are all on offset windows and it lost 27 of 104 rows to estimated or
   missing mornings; its step-1 median was lower (1.32 against 1.52). Nor that Targhee is level.
8. **The mixed fold at Targhee, and which edge applied (`IMPROVE.md`'s three).** With 2024-25 left out, Targhee's
   training cell (51 rows, 20 blocks, exactly at the block bar and meeting it) read "not separable", so that fold was
   not flagged and its season kept raw NBM: T is 0.00" for 2024-25 (26 rows, 10 blocks) by construction, not by
   measurement. Without 2024-25 the other three seasons did not label the cell low. The zero pulls the pooled T
   toward 0. On the three flagged folds alone the mean is about −0.12" (51 rows, 20 blocks; mine, the pooled T times 30 over 20, no
   interval). The flagged 2025-26 fold went the wrong way, +0.40" (25 rows, 7 blocks); 2022-23 and 2023-24 are counts
   only (14 rows in 6 blocks, 12 in 7), about −0.40" together (26 rows, 13 blocks; mine, from the block-weighted
   lines). A pass was not available either way: one counting season's estimate is above 0. Without the zero the letter
   could at most have been C in place of B. I report B as §9 words it. The other two edges did not apply: no flagged
   fold's fit stayed at 1.0 (1.30 to 1.35), and four seasons count in both cells. "A mixed cell can read A" did not
   apply either: the only A had 4 of 4 folds flagged.
9. **The scale stops dead at 12" (mine, arithmetic).** With s = 1.55 an NBM call of 11.9" becomes 18.4" and a call
   of 12.0" stays 12.0"; every call from 7.75" up lands above 12". §9 built it so (no 12"+ correction). Step 1's
   description at Jackson lead 2, 12"+, is 1.16 [1.04, 1.39] (38 rows, 16 blocks, no label): above NBM there too, by
   less. A card would carry this step, and, with the ramp left out (proposal 1), a second one at 6": a call of 5.9"
   stays 5.9" and a call of 6.0" becomes 9.3" (mine).
10. **Live, at the Bowl, the sign has been the other way so far.** `playbook/model-trust.md`'s "to track" note and
   `live/jackson-2026-12-25.md` record the Blend's snow running high at the Rendezvous Bowl plot in Dec 2026 (one
   cycle, NBM v5.x, a different stake: not a test of this result, and no counted Jackson row is on the scorecard yet).
   On the archive the Bowl line was lower than the headline on the same rows: 1.38 [1.22, 1.62] against 1.56 [1.33,
   1.77] (81 rows, 32 blocks; a description, the Bowl's clock matched once in three).

#### Table D4: S1's folds and T (`s1.md`; fold sizes equal `check_s1.txt`). T in inches; below 0 = S1 closer than raw NBM
| Cell (stake) | Season left out | Left-out B6 rows / blocks | Left-out M rows / blocks | Training B6 rows / blocks | Training label | Flagged | s | T, that season |
|---|---|---|---|---|---|---|---|---|
| Jackson Hole lead 2 (headline) | 2022-23 | 22 / 7 | 32 / 9 | 61 / 25 | low | yes | 1.50 | −0.95 |
| | 2023-24 | 16 / 8 | 23 / 10 | 67 / 24 | low | yes | 1.55 | counts only |
| | 2024-25 | 22 / 9 | 21 / 10 | 61 / 23 | low | yes | 1.55 | −1.99 |
| | 2025-26 | 23 / 8 | 12 / 8 | 60 / 24 | low | yes | 1.70 | −1.17 |
| | **all four** | **83 / 32** | 88 / 37 | | | 4 of 4 | full set 1.55 | **−1.28 [−2.23, −0.30]; M rows −0.36 [−0.70, −0.02]; A** |
| Grand Targhee lead 2 | 2022-23 | 14 / 6 | 15 / 8 | 63 / 24 | low | yes | 1.35 | counts only |
| | 2023-24 | 12 / 7 | 18 / 8 | 65 / 23 | low | yes | 1.30 | counts only |
| | 2024-25 | 26 / 10 | 28 / 13 | 51 / 20 | not separable | no | none (raw NBM kept) | 0.00 by construction |
| | 2025-26 | 25 / 7 | 17 / 9 | 52 / 23 | low | yes | 1.35 | +0.40 |
| | **all four** | **77 / 30** | 78 / 38 | | | 3 of 4 | full set 1.30 | **−0.08 [−0.59, 0.44]; M rows 0.04 [−0.06, 0.13]; B** |

Every fold's training season check printed "passes"; the Targhee fold was unflagged on its label alone. The fold
sizes equal the ones PR 93's reviewer predicted from step 1's counts before the run, in every number (mine: 48
compared; where that review lists 101 fit rows for the unflagged fold, `check_s1.txt` agrees and `s1.csv` prints 0
because no fit was made). Against the forecaster at Targhee: 6 batch 2 B6 rows with a report, in 6 storm clusters,
counts only.

#### Hand-off to the odds decision (§9, Fail; `DECISIONS.md` Dec 21). Nothing is retuned
- **Targhee lead 2 moves from "the number" to the odds.** Step 1's prints for that cell stand as the evidence: median
  Q 1.32 [1.21, 1.42], 75th and 90th percentile Q 1.63 and 2.08, report reached 6" on 0.84 of the rows (77 rows, 30
  blocks). A single scale was not closer on left-out seasons, so what is left there is spread, which belongs to the
  range and the 6" line.
- **Jackson Hole lead 2 stays with the number, for the headline only,** and only as a proposal (below).
- These are raw NBM on resort records, not the brief's odds on the brief's calls. The odds decision still waits for
  the first scorecard reading (`TODO.md` B).

#### What this can and cannot support
- **Can:** one `working` card proposal naming Jackson Hole, the headline, lead 2 and NBM 6" to under 12", with a live
  recheck. That S1 is closed at Grand Targhee lead 2.
- **Cannot:** any change to a brief today. Any number for Rendezvous Bowl. Any correction at lead 1, at 12"+, past
  lead 2, at Targhee, at Alta or in Colorado. That the Jackson effect is local, or that it carries to NBM v5.x. That
  Targhee's NBM is level. Anything about our calls against NBM's.

#### What looked wrong (none changes a result)
1. **The first S1 commit's manifest was wrong and is corrected.** `replay-data` 4cf7f40 carried a `manifest.json` that
   hashed a CRLF working copy of `check.txt`. cbe0906 replaces it after a rerun on the published bytes and adds
   `check_s1.txt`. Between the two commits only `manifest.json` differs (mine, `git diff --stat`), so `s1.md`, `s1.csv`
   and `s1_script.sha256` are byte-identical; at cbe0906 all nine listed hashes match the committed files (mine).
2. **A thin season line can be recovered from the lines beside it.** T is a mean over blocks and block counts are
   printed, so a counts-only season follows from the total and the other seasons (weaknesses 5 and 8). It is an error
   difference, not a report, so no observed amount is exposed; but the 20-row print floor does not hide it.
3. **The folder holds two script hashes.** `script.sha256` is step 1's script (main 10aa86c) and `s1_script.sha256`
   is step 2's (fd89181). Step 1's four files were not regenerated; the S1 code asserts that its full-set flag equals
   step 1's verdict. Correct, and easy to misread.
4. **`s1.md` gives no block count for the 171 and 155 fit rows,** so the full-set s has rows only.
5. **When a cell reads B with mixed folds, `s1.md` does not print T on the flagged folds alone.** Weakness 8's −0.12"
   is my arithmetic and has no interval.
6. **Cosmetic:** `s1.csv` prints `fit_rows` 0 for the unflagged fold where `check_s1.txt` counts 101 training rows.

#### Against the page's earlier statements (listed for rewording, none applied)
- **Step 1, "What follows by §9" and the hand-off's "pending step 2":** step 2 has run. Jackson Hole lead 2 passed on
  the headline; Targhee lead 2 failed and goes to the odds.
- **Step 1, "No rule card is proposed":** true of step 1; one is proposed below.
- **Step 1, proposal 2's note** said the thinnest fold (Targhee without 2024-25, 51 rows, 20 blocks) would keep raw NBM
  if it lost a block. It kept all 20 blocks and still kept raw NBM, because its label was "not separable". The counts
  were right; the reason was not the one foreseen.
- **Step 1, proposal 4** (confirm Targhee's headline plot "before any Targhee card"): no Targhee card can follow from
  §9 now. The `obs.json` note still wants fixing.
- **Step 1, weakness 9's closing line** ("a step-2 pass would not show the effect is local") stands, and is weakness 2
  here.

#### Proposals (nothing edited outside this page, `TODO.md` and `IMPROVE.md`)
1. **The one card §9 allows, for Aybars's yes in a later PR (not applied; no playbook, `SCAN.md` or method-version
   edit here).** Exact text, for `playbook/model-trust.md`, "Tetons":
   ```
   ### NBM two mornings out at Jackson Hole (resort headline)
   **Rule:** when NBM calls 6" to under 12" at Jackson Hole two mornings out, start the headline's most likely at 1.55 × NBM.  **Status:** working (no live cell yet)
   **When:** the 06z run's total for report mornings D+2 and D+3. Silent under 6", at 12"+ and at other leads.  **Do:** give it labelled beside the Bowl call, which does not move.
   **Evidence:** `[backtest: n=83 rows in 32 blocks, research/backtest.md; live: none]`  **Against:** failed at Grand Targhee; Blend snow high at the Bowl (jackson-2026-12-16).  **Reviewed:** 2026-12-21
   ```
   - **The ramp is left out of the card (revision 1; it was in the first draft's When line).** §9's wording for the
     card is: "when NBM calls 6 to under 12" at <site>, lead <n>, start the most likely at s × NBM"; silent at 12"+":
     it names no band under 6". The pass was decided on B6 rows, where S1 is N × s exactly and the ramp is not in
     play; the ramp was only ever tested by the M-row guard (weakness 6), a description. The other choice, keeping the
     ramp and labelling it "guard only", would put an untested part on a card that acts about as often as the tested
     part (88 M rows against 83 B6 rows); two of the three live big days were calls of that size (4" and 5", at
     other sites). Cost of leaving it out: the card steps at 6" as well as at 12" (weakness 9), and s was fitted on M
     and B6 rows together with the ramp in place, so 1.55 may not be the s a B6-only fit would give (not run).
   - **Size (`ROADMAP.md` §3, "about 4 lines per model-trust card"):** 4 lines as `rules_check.py` counts them (the
     count its size check flags on). They are long (mine: 162, 176 and 199 characters): 6 lines at the 100 characters
     `model-trust.md` wraps its Rule and When lines at, down from 9 (mine: 222, 344 and 319). So it meets the limit
     as the code counts it and is still a little over "about 4" by wrapped length; shorter would drop the Against.
     Cut to get here: the fold, season and NBM-version wording, "on mostly the same storms", "the test leans toward a
     pass" (a weakness of the test, kept on this page as weakness 1, not a case against) and the list of stakes the
     card is not for (the heading and the Do line name the headline and the Bowl).
   - **Evidence tag (`pipeline/REVIEW.md`, "Backtest test"; `rules_check.py` `parse_tags`):** the format the monthly
     run reads is `[backtest: n, research/backtest.md#cell; live: <slice or none>]`. The `; live: none` part is
     written, because no comparable scorecard slice exists (below). **The `#cell` id is not written, because no
     such cell exists:** `research-data` has no `findings/cells.csv` at all (mine: 5840c45 has no `findings/` folder),
     and S1's T is in `replay-data` `bigday/s1.csv`, which the run does not read. I did not invent an id. Until one
     exists the run reads this tag's cell as none: it lists the card's evidence as "unknown", changes no status on it
     ("no demote until a cell is read and fails"), and does not list a live recheck, which it does only for a card
     held by a passing cell. So the adopting PR also has to write the cell: its `cells.csv` rows (one per season
     and one `pooled`; `site_days`, `blocks`, `sign`, `pooled_met`) and the id in the tag. That is scorer work with
     its own review. One thing to settle there: the 2023-24 season has 16 rows, which counts for §3 (10+) but is
     under the 20-row print floor, so its `value` cannot be printed while its `sign` is needed.
   - **Method version:** adding a card is a change to a Rule, When, Do and Status line in `model-trust.md`, so
     `pipeline/SCAN.md` "Method version" bumps `m1` to `m2` in the commit that adds it, even though no logged amount
     changes (the logged Jackson amount is the Bowl's). That splits the scorecard's groups for no changed number: a
     cost of adopting now.
   - **Live recheck (`ROADMAP.md` §3):** no scorecard slice fits today. The nearest, "lead 2-3" inside the 3"+ slice,
     is our call on the Bowl over mixed windows; the headline (`jacksonhole` in `live/reported.csv`) is logged but never
     scored. The recheck cell has to be built: one row per issue day D on which the 06z NBM's total for mornings D+2
     and D+3 at Jackson is 6" to under 12", scored against the headline, T as defined above. Read at each monthly
     review: counts only on Jan 10 2027; at 20 rows with T above 0 the card drops to description (§3); on Apr 30 2027
     it is read as a description whatever the count. The archive gave about 21 such rows and 8 blocks a season
     (mine: 83 and 32 over four seasons), so 20 live rows this season is unlikely before spring.
   - **The first live case, the Dec 25 Jackson call, does not qualify as logged.** `live/jackson-2026-12-25.md`'s rows
     are for Rendezvous Bowl, three mornings (Dec 25 to 27), issued four to six days ahead. A qualifying row would be
     issued Wed Dec 23 for the Fri and Sat reports (then Thu Dec 24 for Sat and Sun), from that day's 06z NBM, against
     the headline, and only if NBM's two-morning total is 6" to under 12". `live/jackson-2026-12-25.md`'s table
     gives the Dec 21 16z NBM as Fri 3.1" + Sat 5.6" at the JHRV cell (10,247 ft), 8.7" together (mine, the sum; the
     Dec 21 brief prints only the three-morning 10.5"), so a row is possible. That is a 16z run at the Bowl's cell,
     not the 06z run the row needs. Whether the archive's NBM point is that cell was not checked.
2. **(Logged from Dec 22; closed Dec 26 2026, unread.) My recommendation: log it as a shadow number first; do not adopt the card now.** Bears on the headline number
   Aybars sees two to three days before a Jackson trip, which is when he commits. Reasons to hold the card: the brief's
   Jackson call is for the Bowl, so the card has no logged amount to move and its only effect today would be the
   version bump; the test leans toward a pass and one of two cells failed; at the Bowl the live sign has been the other
   way; archive and live NBM differ. Reasons not to wait: the result is clean on its own terms (4 of 4 folds, interval
   top −0.30", no season above 0), a chase is judged on the resort's official snowfall (`DECISIONS.md`, Dec 16), which
   at Jackson is this headline, and a low call is the costly direction. The shadow gives him the number without
   changing a scored call: on a qualifying morning the brief adds one labelled line ("backtest scale, headline: N ×
   1.55 = X; not the Bowl call") and the row above is logged and scored. That needs a `SCAN.md` line and a scorer
   change, so it is its own PR with full review and his yes. The card goes in, as `working`, at the first monthly
   review where the live cell holds 20 rows with T at or below 0; with T above 0 it is closed. **That adoption bar is
   a new rule and is Aybars's to decide.** It is in neither `ROADMAP.md` §3 nor §9: §3's 20 rows is its bar for
   dropping a card that is already `working`, borrowed here as a bar for adopting one, and it reads a point estimate
   with no interval. It is my suggestion, to be set or changed by him when the shadow-row PR is written, not a finding
   or an existing rule. Waiting with no shadow row would leave the result with no live test at all.
3. **Grand Targhee lead 2: closed, as §9 words it.** No card, no shadow row. Bears on a Targhee day inside a Jackson
   trip: read NBM there as it is, with the tail prints for the odds.
4. **Carry the Targhee evidence and step 1's tail columns to the first scorecard reading (`TODO.md` B).** Bears on the
   6" odds line. No retune before live rows.
5. **The steps at 12" and, with the ramp left out, at 6" (weakness 9) are a design question for Aybars before any
   card.** Bears on a Jackson call near 6" or 12": the scaled number and the unscaled one cross there. §9 allows no
   other candidate; a taper at 12", or a ramp under 6" put to its own test, would be a new design PR. I would not ask
   for one before live rows.
6. **Leads 3 and later (step 1, proposal 8):** still a question, not answered here. The pass reaches D+3 at most. I
   would wait for live rows before asking for the row builder. Bears on when a Jackson trip can lean on this.
7. **For the builder, with the shadow-row PR if it happens (prints that decide nothing, to be labelled post hoc):** T
   on exact-tiled and offset rows apart; T on flagged folds alone when folds are mixed; blocks for the fit rows; a
   ruling on whether block-weighted lines may give away a counts-only season. Bears on how far the pass can be trusted.
8. **Jan 10 playbook review:** the Bowl and headline lines side by side still go to the Jackson site file as a
   description (step 1, proposal 7). Bears on reading a headline number against the Bowl stake.

## Short range against NBM: HRRR, NBM and their average on the same resort mornings (PLAN §10; first reading, Dec 22 2026)
`pipeline/hrrr_score.py` at `build/shortrange-vs-nbm` 9550253: `nbm-shape`, then `score --reviewed --nbm` with the private resort
set. Output: `research-data` `hrrr-score/` (1b2d857): `nbm-shape.md` (step 0) and the last section of `results/paired.md`. Rules:
`research/PLAN.md` §10, fixed at 9d0e609 after two review rounds (PR 113) and not changed here. **H** = HRRR's snowfall, **N** =
NBM's 06z snowfall on the same hours, **X** = their plain average. Readings use 2022-23 to 2025-26. Step 0: every bound inside;
six of the 48 reading cells cannot reach 20 blocks. **Three things to hold beside every number:** N is the older run (6 h in W1,
12 h in W2); N is read 6 to 7 km from Arapahoe Basin and Copper; and before step 0 the builder saw, on a run with every report
set to zero, which model's snowfall is smaller at three sites (forecast only; no rule changed after it). "Mine": my reading of
the published tables. Rule's cell first, [nearest cell] after.

### What this means for Aybars
- **By the rule fixed beforehand: outcome 5, "shown only in the eve window". Nothing changes in a brief today.** On the primary
  cells (Colorado pool, forecast made the morning before, days either model said 3"+), neither HRRR nor the average passes
  against NBM: block votes H/N 26/37, P=0.21 [33/32, 1.0]; X/N 36/27, P=0.31 [43/18, P=0.002: met at the nearest cell only,
  so it depends on the cell], n=442 [424] site-days.
- **HRRR alone is not shown closer than NBM in any reading cell, against an NBM run 6 to 12 h older.** No H against N cell
  passes at both cells. That is "not shown", not "shown equal": §10 puts the chance of catching a true 60% edge at about one in
  five. The votes split by site. Toward NBM: Arapahoe Basin 21/38 [23/34] and Copper 21/36 [24/32] on 3"+ days (NBM is read
  several km away there). Toward HRRR: Steamboat, where H meets the test at the nearest cell only in three cells (W1 3"+ 39/27
  [44/24, P=0.02]; eve 3"+ 38/27 [42/20, P=0.007]; eve 6"+ 23/15 [25/12, P=0.047]).
- **The plain average was closer than an NBM run 6 to 12 h older at three of the four sites where both models are read at
  the same point** (passes at both cells, no season the other way; X/N votes): the Collins stake on 3"+ days (46/12 [46/15],
  n=190 [192]) and 6"+ days (40/16 [38/18], n=132 [133]), Jackson on 3"+ (35/18 [35/17], n=177 [171]) and Steamboat on 3"+
  (45/20 [52/16], n=199 [196]); and in the eve window at Collins, Steamboat and the Colorado pool on 3"+ (pool 44/23, P=0.014
  [50/21], n=184 [172]). The fourth shared-point site, Grand Targhee (a description: 7 am clock), shows nothing: 33/31 [34/29],
  n=149 [142]. **Three sites, eight overlapping cells:** 8 of 48 pass (8 of the 42 that can reach 20 blocks); the pool holds
  Steamboat and the eve cells share mornings with W1, so these are not eight separate confirmations. Jackson is the weakest
  (3"+ in W1 only, P=0.027 [0.018]).
- **The gain is small, and its source differs by site** *(description; mine)*. Median miss on 3"+ days, N / H / X: Collins
  3.3" / 3.2" / 2.7"; Jackson 2.2" / 2.6" / 2.0"; Steamboat 2.7" / 1.9" / 2.1"; Colorado pool 2.1" / 2.2" / 2.0". At Collins
  the two lean opposite ways (HRRR 2.0" low, NBM 0.7" high) and the average cancels them. At Steamboat both run high and HRRR
  less so (+1.1" against +2.2"); at Jackson HRRR is level and NBM 1.3" low: there HRRR was simply the less biased, and **the
  average did not beat HRRR itself at Steamboat** (X/H 31/34 [31/38]; HRRR's median miss is the smaller). Six of the eight
  passes carry the bias label (not the two W1 Collins ones), and all carry the age label: they support "the average sat nearer
  on these days", not "HRRR knows more".
- **A sign it is not only bias** *(description, no test)*: the average's rank correlation with the report is above NBM's in
  every W1 and W2-quiet table, and above both models' in 38 of 48 (it ties or trails HRRR in ten, mostly at 6"+). Colorado
  pool 3"+: X 0.65, H 0.58, N 0.54; Collins 0.70, 0.69, 0.60; Steamboat 0.71, 0.69, 0.58. The reviewer's after-the-fact check
  (each member rescaled on the other three seasons; not a finding) kept the average ahead at Collins (48/13) and Steamboat
  (45/19) and not at Jackson (34/21, no longer under 0.05); at Steamboat a rescaled NBM alone did as well as the average.
- **All three run high on bigger Colorado days.** Colorado pool, said 6 to 12" (H n=133, N 135, X 130): the resorts reported a
  median 6" [4, 8] for each (mean forecast about 8"); said 12"+ (n=37, 36, 33): 9 to 10". Of days each said 6"+, the resorts
  reported 6"+ on 62% (H, n=170) and 61% (N, n=171).
- **What it cannot say:** anything about the night before. The overnight window (HRRR's 5 pm run against an NBM run 18 h
  older, storms starting after dark only) leans the same way (3"+ days: Collins X/N 29/5, n=34; Colorado pool 28/12 [30/10],
  n=78 [74]) and is a description on few days.

### What reaches the bar
The eight passes, as `paired.md` lists them: W1 Collins 3"+ and 6"+, Jackson 3"+ (says more), Steamboat 3"+ (says less), all X
against N; W2-quiet Collins 3"+ (says less, rule's cell), Steamboat 3"+ and 6"+, Colorado pool 3"+ (says less), all X against
N. Every one carries the age label. No H against N cell and no cell for N passes at both cells (Copper 6"+, H against N, is
met for N at the rule's cell only). The place label does not print on the Colorado pool pass: Steamboat alone agrees at both cells.

### Limits
§10's, unchanged: N older in every window; one HRRR cell and one NBM grid point against a whole-inch report; W2 leaves out
storms under way before 11 am (342 of 1,713 pool mornings); Steamboat and Jackson are headline numbers; a quarter of the
resort record is estimated and left out; cells share storms, and the two pairs against N move together. A consistency check
on seasons already read, not an unseen test. The resort findings cannot be rerun without the private set; Collins can.

### Against the page's earlier statements (listed for rewording, none applied)
- **Replay batch 2, "no better than NBM"** (our call and the formula, leads 1 and 2): stands. This is a different question:
  a fixed average with HRRR, the morning before, at the stake's own point.
- **"Colorado resorts: HRRR's snowfall number ran high on its bigger days"** (§6): NBM's does too, by about as much, on the
  same rows.

### Proposals (nothing edited outside this page, `TODO.md`, `DECISIONS.md` and `IMPROVE.md`)
1. **The same-time pull, for Aybars to accept or decline** (outcome 5's own proposal): NBM's 1 h snowfall from its 12z, 18z
   and 00z runs at the resort points HRRR uses, forecast only, sized first. It removes the age and place handicaps and is the
   only way to an answer about the night before from the archive.
2. **Beyond the named outcome, resting on the site passes: a shadow line for the average on the live card** (HRRR + NBM ÷ 2
   at Alta, Jackson and Steamboat), scored and never a rule, beside a bias-corrected NBM line so the two can be told apart
   (the reviewer's check at Steamboat). The unseen test of the passes above. Needs NBM's snow on the report clock (§10, RRFS).
3. No rule card and no change to a brief: no brief may say HRRR, or the average, beats NBM.

## Short range against NBM, same time: HRRR, the same hour's NBM at the resort point, and their average (PLAN §10, the rerun; Dec 22 2026)

**What was asked (Aybars, Dec 22):** inside the last day, could a number leaning on HRRR, or on HRRR mixed with NBM,
sit closer to the resort's report than NBM alone? The first reading (section above) could not answer for the night
before: its NBM was an older run (6 to 18 h) read up to 8 km from three Colorado resorts. He chose the pull that removes
both handicaps (four seasons, 2022-23 to 2025-26; `DECISIONS.md`). This is that rerun: `research/PLAN.md` §10, "The
same-time rerun", design fixed and reviewed before any same-time value was set beside a report (PR 126); scorer PR 127;
tables on `research-data`, `hrrr-score/results/paired.md` ("same time") and `hrrr-score/nbm-same-shape.md`.
**A second look on the first reading's storms, not a fresh test.** No pass here is an independent confirmation.

**Step 0 held.** Every run-day Nov 1 to Apr 30 of the four seasons is stored whole in the 00z, 12z and 18z runs (one
failed run was fetched again before scoring); all bounds inside. Of the 72 reading cells, 32 could pass (the others lack
blocks or three counting seasons, most of them in the overnight window).

**Outcome: "Not shown"** (the design's sixth). For the Colorado pool, no gain over an NBM of the same hour and place is
shown, the morning before or the night before, for HRRR or for the average. This does not say the three are equal.

| Colorado pool, either says 3"+ (block votes; rule's cell [nearest cell]) | HRRR / NBM | average / NBM | site-days |
|---|---|---|---|
| Morning before (W1, 12z runs) | 29/34, P=0.62 [30/32, P=0.90] | 38/24, P=0.098 [44/19, P=0.002] | 424 [403] |
| Night before (W3, 00z runs, quiet days) | 15/23, P=0.26 [17/22, P=0.52] | 18/20, P=0.87 [22/16, P=0.42] | 68 [64] |

- **Morning before:** the average meets the block test at the nearest cell only, as in the first reading (36/27 [43/18]
  then); the rule needs both cells. Median miss on these days, HRRR / NBM / average: 2.2 / 1.9 / 1.9" [2.0 / 2.0 / 1.8"].
- **Night before:** no pass, and most of the earlier lean is gone. Against the older NBM this cell read 28/12 [30/10] for the average
  (a description then); against the same hour's NBM it reads 18/20 [22/16]. Median miss: 1.7 / 1.4 / 1.5" [1.7 / 1.4 /
  1.3"]. It is a thin cell (42 blocks; quiet days only, storms under way before 00Z left out), so it could not show a
  modest edge; it shows no sign of one for HRRR, whose votes sit behind NBM's at both cells (a sign, not a test).
- **HRRR alone passes nowhere**, in any window, series or cut, as in the first reading.
- **Inside the pool (description):** the morning-before lean to the average is Steamboat's (42/20 [47/17]). At Arapahoe
  Basin and Copper the average shows no lean over NBM (21/38 [26/32]; 28/25 [27/25]), and HRRR alone sat farther than NBM
  (17/42 [19/39]; 22/34 [23/33]); at Arapahoe Basin HRRR runs +1.9" [+1.1"] high against NBM's +0.2" [+0.3"]. Not a pass
  for NBM there: 2025-26 votes the other way at the nearest cell.

**The newer NBM against the older one (descriptions, no test; different rows from the tables above).** The newer NBM run at the resort point sat nearer
than the older run at the old point by itself: Colorado pool, 3"+ days, block votes 42/23 the morning before, 44/22 at
eve and 27/14 overnight; median miss 2.1 against 2.5", 1.8 against 2.2" and 1.4 against 2.0". Six of the eight cells
where the average passed against the older NBM no longer pass, including all four eve cells:

| First-reading pass (average against older NBM) | votes then | votes now, against same-time NBM | now |
|---|---|---|---|
| W1, Collins stake, 3"+ | 46/12 [46/15] | 39/16 [37/16] | passes (survives) |
| W1, Steamboat, 3"+ | 45/20 [52/16] | 42/20 [47/17] | passes (survives; bias label: says less) |
| W1, Collins stake, 6"+ | 40/16 [38/18] | 31/17 [31/16] | no longer passes |
| W1, Jackson Hole, 3"+ | 35/18 [35/17] | 34/21 [36/18] | no longer passes (meets the test at the nearest cell only) |
| W2-quiet, Collins stake, 3"+ | 47/16 [46/16] | 34/24 [31/26] | no longer passes |
| W2-quiet, Steamboat, 3"+ | 44/21 [47/15] | 40/24 [43/20] | no longer passes (meets the test at the nearest cell only) |
| W2-quiet, Steamboat, 6"+ | 26/12 [27/10] | 21/13 [22/11] | no longer passes |
| W2-quiet, Colorado pool, 3"+ | 44/23 [50/21] | 38/27 [44/24] | no longer passes (meets the test at the nearest cell only) |

**The two site cells that pass, not covered by the outcome.** Two of 72 cells tried (of 32 that could pass); at 5% one
or two of those 32 would pass by chance before the two-cell and season checks, so the count alone does not rule chance
out. Both passed in the first reading too. Both lean heavily on 2025-26 (13/1 for the average at each, rule's cell);
on the other three seasons neither meets the block test at both cells (Collins 26/15 [25/14], Steamboat 29/19 [34/16];
the reviewer's count; three seasons also have less power).
- **Collins stake, morning before, 3"+ days:** the average sits nearer than NBM (39/16 [37/16]; median miss HRRR 3.3,
  NBM 3.0, average 2.7" [2.9 / 3.2 / 2.5"]). HRRR runs low there (mean error -2.2") and NBM slightly high (+0.5"); the
  average lands between. No bias label fires.
- **Steamboat, morning before, 3"+ days:** the average sits nearer than NBM (42/20 [47/17]; median miss 1.9 / 2.5 / 2.1"
  [1.7 / 2.5 / 2.0"]), with the bias label: NBM runs high (+2.1") and the average simply says less. HRRR's own median
  miss is the smallest of the three, and it does not pass (P=0.12 at the rule's cell; at the nearest cell a counting season votes the other way).

**All three still run high on the bigger Colorado days** (morning before, description): when the same-time NBM said 6
to 12" the mean report was 6.5" against a mean forecast of 8.3"; at 12"+ said, 10.2" against 16.5". Of days it said
6"+, 68% reported 6"+ (HRRR 62%, average 69%).

**Limits.** The same storms as the first reading, so nothing here is new evidence for a cell that leaned before. The
overnight window is quiet days only and thin. "Same time" is the same run hour, not the same inputs (NBM is normally
built from older model runs and holds some HRRR). Our own call is not tested. All four seasons are NBM v4.x; the live NBM is v5.x
(`research/PLAN.md` §1), which this does not test. The resort set is private, a quarter of it
estimated and left out; Jackson and Steamboat are headline numbers. Power is low: "not shown" was the likely result even
for a real, modest edge.

**Proposals for Aybars (nothing here edits a brief or a card).**
1. **By the outcome: no Colorado shadow line for the average, and no rule.** For a Colorado number decided the night
   before, on days when no storm is under way by 5 pm, the archive does not show that moving off the newest NBM toward
   HRRR or the average helps (68 [64] site-days, too few to show a modest edge). Nights with snow already falling were
   not tested.
2. **Beyond the outcome, from the descriptions: a newer NBM run, read at the resort, sat nearer than the older one by
   itself. Age and place are not separated, and this is not shown to matter more than adding HRRR.** The
   live NBM lane already reads the resort points (PR 119). Worth checking at the Jan 3 short-range review: which NBM
   run the evening brief's number actually comes from, and how old it is when the brief is written.
3. **Beyond the outcome, from the two site passes: a scored shadow line for the average at Alta (Collins) and Steamboat
   only**, never a rule, beside a bias-corrected NBM at Steamboat so "says less" can be told from skill. This replaces
   the first reading's wider proposal (Alta, Jackson and Steamboat). The live card is the unseen test.
4. **The first reading's standing line holds:** no brief may say HRRR, or the average, beats NBM.

## Short range against NBM, storm nights: the night before with snow already falling (PLAN §10, "Storm nights"; Dec 22 2026)

**For Aybars:** nothing changes in how to read a brief. On days HRRR already had snowing, with 3"+ more forecast overnight, averaging HRRR and NBM for the overnight snow came out slightly
nearer than NBM alone, mostly at Steamboat, and part or all of that may come from how the daytime snow was estimated. Worth tracking live; not a reason to
trust the average over NBM.

**What was asked (Aybars, Dec 22):** the same-time rerun read the night before on quiet days only, because the resort's
24 h report also holds the daytime snow and the 00z runs do not. "Wouldn't we also want to test with snow falling at 5pm?"
Yes: those are the nights that matter most. Here the daytime snow is estimated once (D, the mean of an HRRR and an NBM
estimate, 12Z to 00Z; a **storm night** is one when HRRR said 0.5" or more by day) and added to all three overnight numbers alike, so only the overnight numbers differ. Design PR 128,
scorer PR 131, both reviewed before any storm-night value was set beside a report; tables on `research-data`,
`hrrr-score/results/paired.md` ("storm nights"), `hrrr-score/nbm-storm-shape.md`, `hrrr-score/nbm-storm-alta.md`. The 00z runs are
in hand about 7 pm MST (8 pm MDT), so this is a decision made that evening, not at 5 pm.
**A second look on the same storms, not a fresh test.**

**Outcome 3 of 5: "The average closer".** On Colorado storm nights when either model said 3"+ overnight, the plain HRRR + NBM
average sat nearer the report than NBM alone (finding). HRRR alone did not pass the rule.

| Colorado pool, storm nights, either says 3"+ overnight | block votes, rule's cell | nearest cell | rule |
|---|---|---|---|
| Average against NBM | 32/12, P=0.004 | 28/13, P=0.028 | **passes**; "says less" |
| HRRR against NBM | 30/15, P=0.036 | 26/16, P=0.16 | not met (one cell only) |
| Average against HRRR (a sign, not a test) | 17/26 | 18/23 | leans to HRRR |

125 [122] site-mornings, 50 [49] blocks, no season voting the other way. Median miss on the 24 h total, HRRR / NBM / average:
2.3 / 2.5 / 2.4" [1.9 / 2.3 / 1.9"]. **The gain is 0.1" to 0.4"** (difference of medians). At 6"+ overnight nothing passes (44 [42] site-mornings).

**Read it with these limits, in order of weight** (all descriptions, none a test):
- **It may be the daytime estimate, not skill.** The report less D averages 3.6" [3.8"]; NBM's overnight number averages 5.2", HRRR's
  4.9" [4.4"], the average between. The lower number wins if D runs high, which the design expected and warned of before the run, and all
  three totals do run high (+1.3" to +1.6" [+0.6" to +1.4"]). The winner held with either estimate of D alone and with D cut or raised by a
  quarter; with D halved, or raised by half, the pass is gone (25/18 [22/14]; 25/18 [26/17]). At Steamboat, cutting D by a quarter is enough to undo it
  (average 25/17 [28/16], HRRR 21/20 [24/18]). Whether NBM is too wet overnight or D too wet by day can't be told from
  a 24 h report.
- **It is mostly Steamboat's.** Without Steamboat the pool reads 16/10 [15/11], P=0.33 [0.56], on 57 [55] site-mornings: too few to show anything. The average holds 31/11 [32/11] there and HRRR alone passes too (29/12 [29/14]), both "says less". At Arapahoe Basin the
  average leans the same way without a pass (16/10 [15/11]); **at Copper there is no lean (11/11 [10/10])**. Not shown for Aybars's day-trip hills.
- **At Steamboat HRRR is mostly the low member:** it gave the higher overnight number on 26% [19%] of these mornings there, against 65% [51%] at the other two (pool 44% [34%]).
  So where the pass lives, "average nearer" and "less snow nearer" are nearly the same statement.
- Two block counts rest on one exact tie, broken by the inch conversion: the pool's 28/13 at the nearest cell (27/13 otherwise) and the all-nights 35/17 there (34/17). No result turns on it.
- NBM here is v4.x; the live one is v5.x. Four seasons; the pool's sites share storms.

**Elsewhere (reading cells).** Jackson Hole: the average passes (29/13 [27/9]); here it says *more* than NBM at the rule's cell, and HRRR alone
does not pass (27/15 [25/10]). Collins stake: a coin flip (average 24/25 [27/22], HRRR 24/25 [25/23]). In all, 4 of 24 cells
passed, of 12 that could; about one would by chance.

**Does the estimate of D change the winner? Checked at Alta, a description (`pipeline/storm_alta_check.py`).** The Collins board is also read
at 4 pm and 4 am MST (Wasserstein and Steenburgh, University of Utah, doi 10.7278/S50d-nsy5-8bje; 2023-24 record 6hdjr-stw17), so for 2022-23 and 2023-24
the overnight snow is measured and needs no D. Same nights scored both ways, 3"+ overnight, 49 [48] nights:

| block votes | against the measured 4 am snow (no D) | against the 24 h report, with D |
|---|---|---|
| HRRR / NBM | 14/13 [13/12] | 12/15 [13/14] |
| Average / NBM | 14/11 [13/12] | 12/15 [14/13] |

The side holding more votes changes in 3 of these 4 pairs, always between near-even counts. **Alta is a coin flip
either way**, so D hides no strong winner there; but D does move a few votes, more than a narrow result could bear. D ran 0.8" [0.7"] high
against the board's daytime snow on these nights (0.7" low over all 116 storm nights), the direction that favours the lower number. This says nothing direct about Steamboat, where no
4 am board exists. On the measured snow NBM's overnight number was nearly unbiased (−0.4" [−0.3"]) and HRRR's low (−2.2" [−2.6"]), so Alta gives no support to
"NBM is too wet overnight" as the reason for the Colorado pass.

**With the same-time rerun:** quiet nights "Not shown" (average against NBM 18/20 [22/16]), storm nights a pass for the average that leans on
Steamboat. All nights together, a description: 35/17 [35/17] for the average, 30/23 [28/25] for HRRR.

**Proposals (Aybars decides; none edits a brief or card):**
1. **A scored shadow line, storm nights only:** the resort's snow so far that day plus the average of HRRR's and NBM's overnight numbers, beside
   NBM's. The live line uses the resort's own daytime number, not D, so it is the clean test this archive can't give. Steamboat first; Arapahoe
   Basin and Copper beside it. Never a rule. It joins the Alta and Steamboat shadow line already proposed (same-time section).
2. **No brief says HRRR, or the average, beats NBM.** The standing line holds.

## Four flow claims (PLAN §12; Dec 22 2026)

**For Aybars:** one of the four held up. **On cold northwest days at Alta (-10 C or colder at 700 mb), the older NBM called far too little snow.** On 31 such mornings (25 storms, four winters)
1.82" fell at the Collins stake for every inch NBM called; on other-flow days 0.85" did. The playbook already says to lean high there, on storms picked by hand; this is
the first check on every such day NBM gave 1" or more, not only the memorable ones. Two cautions. We sorted days by the wind that *happened*, and you would only have a wind
*forecast*. And the gap is the day's: over whole storms it shrinks to 1.15" per inch called. Whether the cold or the wind direction does it is not separated. If you agree (proposal 1), it could be
a named reason to go above NBM there, never a number to multiply by. **Nothing in a brief changes today.**
The southwest claim at Alta and the west claim at Jackson were not shown. Winter Park had too few storms to say.

**What was asked (Aybars, Dec 22).** Forecasters say certain spots beat the models in certain winds. In the claimed wind, does NBM miss by *more than it does at
the same place in other winds*? Rules fixed at 4b522dd before any score (PR 135). Tables: `research-data` `flow-claims/results.md` (0e4eabb), rerun once, identical. The **index** is what fell
divided by what would have fallen had NBM missed as it does on other-flow days with a similar call; 1.00 means the wind made no difference.
Claims tried 4, too thin 1, passed 1.

| Claim (24 h 700 mb wind) | Days / storms | Index, end of range that had to clear 1.00 | Fell per inch NBM called: here, other flows | Result |
|---|---|---|---|---|
| **A1** Alta, 280 to 340 deg and -10 C or colder: NBM too low | 31 / 25 | **2.07**, 1.58 | 1.82, 0.85 | **Pass** |
| **A3** Alta, 235 to 260 deg: NBM too high | 41 / 33 | 1.01, 1.29 | 0.88, 0.85 | Not shown |
| **J1** Jackson's Rendezvous Bowl, 250 to 280 deg: NBM too low | 101 / 57 | 1.07, 0.89 | 1.21, 1.15 | Not shown |
| **W1** Winter Park, 300 to 350 deg: NBM too low | 15 / 13 | not worked out | not worked out | Too thin |

- **A1** passes every check, each counting winter included (2.97, 1.26, 2.59). It is about cold northwest days as a package: whether the cold or the direction does it
  is not separated. It misses the ladder's winter bar (`ROADMAP.md` §3), so under §3 it is a description, not a finding.
- **A3:** the claim was not shown. The range on the index runs from 0.82 to 1.29, so a modest effect either way is still possible.
- **J1:** it leans the claimed way, but not at NBM 3"+ (0.99), and one winter goes against it (0.80). NBM also ran low at the Bowl on the other-flow days taken together (1.15" per inch called), though not in every direction.
- **W1:** 13 storms of the 20 needed. It waits for more winters.

### Trying to break A1
Descriptions, written after the result: they can weaken it, never strengthen it. `flow_claims.py stress`; tables in `flow-claims/stress.md`. Same days unless stated.

| Question | What the days show | What it does to the reading |
|---|---|---|
| Are the rows right? | Six claim mornings added up by hand from the raw files: report row, NBM run, 24 hours and wind all match | Stands |
| Is NBM only a day off? | No sign: it did not over-call the day before (1.07" fell per inch) or the day after (1.76"). Day plus both neighbours: index 1.56. Whole storms: 1.35 (1.15" per inch against 0.87") | **Weakens the size.** The day's figure is not the storm's |
| Water or fluff? | Both, mostly water. Water per inch called 1.54 (index 1.66). The snow was also lighter than NBM had it: 17 to 1 against 14.5 | Stands |
| Is it only the stake? | No. Against NBM's usual water miss, two nearby gauges also caught more: index 2.14 (Atwater), 1.44 (Snowbird) | Stands |
| One storm or winter? | Any one storm out: 1.95 to 2.24. Any one winter out: 1.86 to 2.57. But in 2023-24 it was 1.26, no better than cold days in other winds (1.25) | Stands; the size varies |
| The storms that wrote the card? | Without the cited cases' storms: 1.92 (25 days, 20 storms) | Stands |
| Size of the call? | Against the 10 other-flow days with the nearest call: 1.87. By call: 3.32 at 1 to 3", 2.70 at 3 to 6", 1.60 at 6 to 12" (9 days), 1.86 at 12"+ (7 days) | **Weakens the size** where the card is used: 1.51" per inch at 6 to 12" |
| Cold alone? | Part of it. Cold days in other winds: 1.36 (32 days, 23 storms). A1's index is 1.53 times that, but most of those cold days are 2022-23's | Not separated |

**Northwest days warmer than -10 C** (40 days, 34 storms) behave like other winds on snow: index 1.03. On water they look like the claim: 1.37 at the stake, 1.79 and
1.38 at the gauges. So in these days the missed water goes with the northwest wind, and the extra fluff with the cold. That is an idea from this look, not a
result; testing it needs new storms. **So this test gives no support for going above NBM's snow on northwest wind alone.**

### What could still be wrong
- **The wind is what happened.** The day before, some days forecast cold and northwest will turn out otherwise, and some that turn cold and northwest will not have been forecast. The gain in
  use is therefore smaller, by an amount not measured here. If a quarter of the flagged days turned out to be ordinary ones, 1.82" would be about 1.58" (arithmetic, not data).
  Where NBM had the storm's track wrong, the wind and the miss also share a cause.
- **The size is likely flattering.** With this few storms a modest true effect would rarely have passed (§12's power table), so results that pass tend to come out too big.
- **NBM is now v5.** All of this is v4.0 to v4.3. Only this winter's days can show whether v5 still misses.
- **One stake.** Not Snowbird's, not Brighton's.

### This season so far (an illustration, not evidence)
NBM is v5 here and read for the 24 h to 6 am, two hours off the stake's day. Winds are from the newest ECMWF and GEFS runs we saved, not the test's archive.
Only days with NBM at 1"+ count. The Dec 11 to 14 storm also helped write the playbook card. NBM calls saved before Dec 11 are not in the repo, so the November and early December storms can't be read.

| Report morning | Wind | NBM's call | Our call | Fell at Collins |
|---|---|---|---|---|
| Dec 12 | On the line: 279 to 287 deg, -10.5 C | 4.3", saved only with the storm under way | 9 to 14" (range 5 to 20") for the storm through Sat evening | 8" |
| **Dec 13** | Qualifies: about -16 C | 4.1" (saved the afternoon of Dec 11; the 06z Dec 12 run was not saved) | same storm call | **10"** |
| **Dec 14** | Qualifies: about -13 C | 1.8" (06z Dec 13) | 1 to 3" that morning, 2 to 5" by evening | **5"** |
| Dec 16 | Just too warm: about -9.5 C | 1.9" | 1 to 3" | 7" |
| Dec 22 | On the line: about 277 to 290 deg depending on how the winds are filled in, -11 C | 7.8" (06z Dec 21) | 10 to 30", most likely 16", for Dec 22 and 23 together | Not in the repo yet |
| **Dec 23** | **Forecast to qualify clearly: about -17 C** | 6.2" (06z Dec 22) | same call | Falls tonight |

A1 would have said "go above NBM" on Dec 13 and 14, and more fell both times. Our storm call was already above it, because of the playbook card; on Dec 13 it would have argued for raising the
morning's 1 to 3" sooner. On Dec 16 it would have stayed silent and missed 7". **Dec 23 is the first day it can be named before the snow falls.**

### Proposals (1 and 2 accepted by Aybars, Dec 22: `DECISIONS.md`)
1. **Let a cold northwest day at Alta count as a named reason to go above NBM:** forecast 700 mb wind from 280 to 340 deg and -10 C or colder over the report's 24 h. No multiplier. One
   line of evidence on the existing card ("Cold NW flow, Little Cottonwood"), which stays `trusted` on its cases; this pass cannot raise any card.
2. **Log it before the snow falls, from now on:** on each Alta morning with NBM at 1"+, the forecast wind and temperature beside NBM's call. That tests the forecast wind and v5
   together, the two things this could not. ~~Read at the April review, as a description.~~ (Reading dropped Dec 26 2026; the log goes on.)
3. **No change for A3 or J1; W1 waits.** Neither "not shown" is evidence against a card, and neither is a reason to leave NBM.
4. **For the next round of claims:** "NBM misses water at Alta in northwest wind at any temperature" goes on the list, judged on storms after today only.

## Two more Alta flow claims (PLAN §15; Dec 22 2026)

**For Aybars: nothing in a brief changes.** Neither claim held up as stated.
- **Longer northwest flow (A2): not shown.** Days with 18 or more hours of northwest wind did better against NBM than shorter northwest days (1.57" fell per inch called against 1.04"), and it leaned that
  way in every winter that counts. With this few storms, luck could still explain it. Cold northwest days (A1) stay the named reason to go above NBM at Alta; how long the flow lasts is not yet a further one.
- **South-southwest flow (A4): the claim that NBM is about right was wrong on the day.** 0.78" fell per inch NBM called. That rests mostly on the last two winters, and it was not shown to differ
  from Alta's other days, so it is no reason to go below NBM. Whole storms with such a day came out right (1.01"), but only because of their northwest days: storms without a northwest day ran 0.89".

**What was asked (Aybars, Dec 22: "approved to start work").** The last two Alta claims on the list. Rules and code fixed at 4238d17, before any score (PR 147). An independent review found that A2's first comparison
could pass on wind direction alone (34 tries in 100); it was fixed before scoring. Table: `research-data` `flow-claims/alta-2.md`, run twice, identical. Alta's Collins stake, NBM 1"+, 2022-23 to 2025-26, wind that happened, NBM v4.
Of the twelve claims, six have now been tried: one passed (A1), one was too thin (W1).

| Claim | Days / storms | Figure and range | Result by the rules |
|---|---|---|---|
| **A2** 18+ hours of 280 to 340 deg, held to northwest days with 6 to 17 in the same temperature class | 41 / 30 against 30 / 27 | Index **1.42**; the low end had to clear 1.00 and was 0.89 | Not shown |
| **A4** 190 to 225 deg, held to NBM's own number | 63 / 40 | **0.78"** fell per inch called, 0.68 to 0.90; "about right" needed 0.80 to 1.25 | NBM too high |

- **A2:** every check but the range said yes (winters 2.14, 1.29, 1.07; less-used winters 1.93; NBM 3"+ 1.31; 18.2 of 30 storm votes). It does not climb step by step: 0.98 at 6 to 11 hours (9 days), 1.01 at 12 to 17 (21), 1.42 at 18+.
  Size of call was meant to be matched too, but there were too few short days: every size band was joined. The reviewer matched it anyway and got 1.30 to 1.89.
  §15 said beforehand that a real 25% effect would pass under 10 times in 100, so this is no evidence against duration.
- **A4 "unlike A3": not shown to differ.** A3's days got 0.88" per inch; A4's over A3's is 0.89, range 0.67 to 1.19.

### Looking harder at A4
Descriptions, written after the result; run by hand, not in the repo. They can weaken it, never strengthen it.

| Question | What the days show | What it does to the reading |
|---|---|---|
| How clear is it? | The top of the range is 0.899 and the rule's line is 0.90. Without 2024-25 it is 0.98, without 2025-26 0.99 | **Weakens it.** Two winters carry it (0.58, 0.52); the other two were 0.94 and 1.17 |
| Is it this flow, or Alta on most days? | Alta's other days outside northwest and west-southwest flow: 0.91" (76 days, 52 storms). This flow over those: 0.86, 95% range 0.69 to 1.04 | **Not shown to be special to this flow** |
| Is it made up later in the storm? | Whole storms with such a day: 1.01" (40 storms), against 0.92" for storms without. Leave out their northwest days: 0.87". Storms with no northwest day at all: 0.89" (19 storms) | Only where northwest flow follows. No sign that NBM is merely early |
| Water or fluff? | Both a little: water 0.85" per inch called; snow 10.3 to 1 against NBM's 11.2 | Neither explains it alone |
| Big calls only? | No: 0.95 at 1 to 3", 0.82 at 3 to 6", 0.87 at 6 to 12", 0.72 at 12"+ | Largest at 12"+ (17 days, 14 storms) |

### What could still be wrong
§12's and §15's limits apply: the wind is what happened, not a forecast; NBM is v5 now; one stake. A2's short group is small and more than half of it is 14 to 17 hours, close to long.

### Proposals
1. **No card and no number changes for A2 or A4.**
2. **(Dropped Dec 26 2026 with the log's reading, PLAN §12.) Look at A4 again in April:** Alta's forecast-wind log already lists NBM's call and the forecast wind direction each morning, so south-southwest mornings can be added when that reading's code is written (not built yet).
   Those are storms this test never saw. As a description. A2 can't be read there: the log does not count northwest hours.
3. **Stop drawing Alta wind claims from these winters.** What is left in them is too small to show (`IMPROVE.md`).

## Measured nights at Alta: every night of two winters against the 4 am board (PLAN §10, "Measured nights at Alta"; Dec 22 2026)

**Outcome 3: "No winner, but a lean". HRRR runs about 2" low on Alta's bigger nights; nobody is shown to be nearer than NBM.** Seen in two
winters at Alta (2022-23 and 2023-24, by Aybars's exception to the three-season rule), never a rule, and nothing about another resort.
Table: research-data `hrrr-score/alta-nights.md`, by `pipeline/storm_alta_check.py --all-nights`, code frozen at cd3242a2 before the run.
Board: Wasserstein and Steenburgh, University of Utah (CC BY-NC). Numbers are the rule's cell [nearest cell].

Either model says 3"+ overnight, 67 [66] nights, 37 [36] storms, mean 8.3" on the board:

| | HRRR | NBM | average |
|---|---|---|---|
| storms nearer than NBM / NBM nearer | 19/12 [16/15], P 0.28 [1] | | 19/11 [17/14], P 0.20 [0.72] |
| mean error | -1.8" [-2.2"] | -0.2" [-0.1"] | -1.0" [-1.2"] |
| 95% interval | -3.1 to -0.6 [-3.4 to -1.0] | -1.5 to +1.2 [-1.5 to +1.3] | -2.3 to +0.2 [-2.4 to +0.1] |
| 2022-23, 2023-24 | -1.9, -1.8 [-2.3, -2.1] | -0.3, -0.0 [-0.3, +0.2] | -1.1, -0.9 [-1.3, -1.0] |
| median miss | 2.5" [2.7"] | 2.2" [2.2"] | 2.0" [2.2"] |

- **HRRR's low lean is mostly not news.** 49 [48] of the nights are the storm nights above, where it was already seen (-2.2" [-2.6"]). The 18 other nights
  lean the same way, less (-1.0" [-1.3"]; a sign only). HRRR was under the board on 46 of 67 nights [47 of 66]. A few big misses add to it: without the three largest it is -1.4" [-1.7"] (looked at after the result).
- **Low on average did not make HRRR farther on a given night.** It was nearer than NBM in 19 storms to 12 [16 to 15] and on 36 nights to 31 [33 to 33];
  neither split is a pass. NBM is near zero on average because its highs and lows cancel; its typical miss is about 2" too.
- **Too thin to name a winner.** 30 or 31 storms were not ties in the tests against NBM, fewer than the 36 the plan guessed. "No pass" means too few to tell, never equal.
- **This is a second look:** both winters had been scored with an estimated daytime. NBM here is v4.x; the live one is v5.x.

**Proposals (Aybars decides; none edits a brief or card):** (1) the proposed Alta shadow line prints HRRR's lean beside its number: "HRRR has run about 2" low
here when it or NBM called for 3"+ overnight (two winters)". A note, not a correction. (2) You asked to go to three winters if two proved too thin,
and they did. The third needs 2024-25 board numbers we do not have; the proposal is to leave that email on the back burner (`IMPROVE.md`, "More Alta
winters"). **This changes nothing today.** The line "no brief says HRRR or the average beats NBM" holds.

## Alta against Snowbird: when do they get different snow? (PLAN §13; Dec 22 2026)
**What it changes for Aybars: nothing in how we forecast. The two usually report about the same, though one morning in six they are 3"+ apart, and we found nothing
that says ahead of time which way. So pick between them on terrain, wind holds and the road.** No kind of weather tested was shown to favor one side. Rules fixed at 53c6db8, before the two records were set beside each other; ten kinds tried, none shown, one lead.
Both numbers are the resorts' own reports from one stake each. Run: `pipeline/alta_snowbird.py DATA --after`.

**1. How often and how much (description).** Over six winters the two total within 2% of each other. In 93 storms averaging 4"+, the totals were 1" apart in the
middle storm and 6"+ apart in one in ten; 9 of 93 met the rule for a real difference, 4 for Alta and 5 for Snowbird.

| Winter | Mornings 1"+ | 3"+ apart (Alta / Snowbird more) | Storms 4"+ | Real difference (Alta / Snowbird more) | Snowbird per inch at Alta |
|---|---|---|---|---|---|
| 2020-21 | 42 | 6 (1 / 5) | 12 | 4 (1 / 3) | 1.11 |
| 2021-22 | 48 | 4 (0 / 4) | 12 | 0 (0 / 0) | 1.00 |
| 2022-23 | 79 | 12 (9 / 3) | 25 | 1 (1 / 0) | 0.97 |
| 2023-24 | 67 | 18 (13 / 5) | 16 | 0 (0 / 0) | 0.93 |
| 2024-25 | 62 | 7 (4 / 3) | 15 | 1 (0 / 1) | 1.00 |
| 2025-26 | 34 | 7 (4 / 3) | 13 | 3 (2 / 1) | 1.00 |
| All | 332 | 54 (31 / 23) | 93 | 9 (4 / 5) | 0.98 |

By size of morning (table and count added after the results were seen):

| Mornings averaging | Mornings | Within 1" | 3"+ apart (Alta / Snowbird more) | Snowbird per inch at Alta | ... without missed reports |
|---|---|---|---|---|---|
| 1" to under 3" | 94 | 74 | 10 (8 / 2) | 0.82 | 0.90 |
| 3" to under 6" | 76 | 57 | 10 (6 / 4) | 0.96 | 0.96 |
| 6" to under 12" | 87 | 59 | 17 (7 / 10) | 1.00 | 1.00 |
| 12"+ | 75 | 46 | 17 (10 / 7) | 1.00 | 1.00 |

- On mornings averaging 6"+ (n=162), 105 were within 1" and 34, about one in five, were 3"+ apart: 17 for each resort.
- Those gaps are mostly not the clock: 40 of the 54 mornings 3"+ apart sit in a storm whose totals are still 3"+ apart the same way.
- February 2021 is out by the slipped-dates rule. The fault is on Alta's side: its known bad days (Feb 13 to 18) are what trip the rule. Dropping only those days would give 345 mornings and 97 storms, 11
  of them real differences (5 Alta, 6 Snowbird; the reviewer's count).
- Three mornings of 332 look like a missed report, all at Snowbird. Without them: 329 mornings, 51 of them 3"+ apart, Snowbird 0.99" per inch at Alta, and the same 9 storms of 93.

**2. Which weather (290 mornings, five winters; a test by §13's rules, with no finding).** Over 1.00 leans Snowbird, under leans Alta.

| Kind | Mornings / storms | Index | 95% | 99.5% | No missed reports | Water | Winters | Outcome |
|---|---|---|---|---|---|---|---|---|
| S-SW (160-240) | 87 / 53 | 0.97 | 0.91 to 1.03 | 0.88 to 1.06 | 0.98 | 0.93 | 21-22 1.02, 22-23 0.98, 23-24 0.95, 24-25 0.97, 25-26 0.94 | not shown |
| WSW-W (240-280) | 86 / 54 | 0.98 | 0.92 to 1.05 | 0.89 to 1.08 | 0.98 | 1.05 | 21-22 0.92, 22-23 0.94, 23-24 1.00, 24-25 0.97, 25-26 1.12 | not shown |
| NW (280-320) | 77 / 58 | 1.02 | 0.97 to 1.08 | 0.94 to 1.11 | 1.02 | 0.95 | 21-22 1.11, 22-23 1.02, 23-24 1.02, 24-25 1.12, 25-26 0.81 | not shown |
| N (320-40) | 38 / 30 | 1.05 | 0.98 to 1.12 | 0.94 to 1.16 | 1.04 | 1.11 | 21-22 0.88, 22-23 1.11, 23-24 1.04, 24-25 0.95 | not shown |
| under -10 C | 105 / 57 | 1.07 | 1.01 to 1.16 | 0.98 to 1.20 | 1.08 | 1.07 | 21-22 1.10, 22-23 0.95, 23-24 1.19, 24-25 1.15 | not shown |
| -10 to -5 C | 117 / 64 | 0.95 | 0.88 to 1.01 | 0.86 to 1.04 | 0.94 | 0.97 | 21-22 0.97, 22-23 1.05, 23-24 0.87, 24-25 0.94, 25-26 0.84 | not shown |
| over -5 C | 68 / 52 | 0.96 | 0.89 to 1.01 | 0.86 to 1.04 | 0.95 | 0.95 | 21-22 0.90, 22-23 1.02, 23-24 0.97, 24-25 0.89, 25-26 0.96 | not shown |
| wind 20 kt+ | 114 / 66 | 0.95 | 0.89 to 1.01 | 0.87 to 1.03 | 0.94 | 0.96 | 21-22 0.94, 22-23 1.00, 23-24 0.96, 24-25 1.02, 25-26 0.79 | not shown |
| front passed | 47 / 44 | 0.99 | 0.93 to 1.06 | 0.90 to 1.10 | 0.99 | 0.92 | 21-22 0.91, 22-23 1.00, 23-24 1.10, 24-25 0.95, 25-26 1.02 | not shown |
| 6"+ mornings | 151 / 73 | 1.18 | 1.05 to 1.30 | 1.00 to 1.35 | 1.12 | 0.81 | 21-22 1.16, 22-23 1.28, 23-24 1.07, 24-25 1.17, 25-26 1.15 | lead |

- **Direction, wind speed, a front passing: not shown.** Every 95% range sits between 0.89 and 1.12, so on these reports a lean of more than about an eighth in any of these is unlikely; smaller ones are possible.
  The ranges do not cover which Alta number is used: with the Collins stake's daily record (after the look), "front passed" goes from 0.99 to 1.08.
- **North flow (n=38 mornings, 30 storms):** the playbook's one-case note that shallow northerly flow favors Snowbird points the same way here (1.05, water 1.11) but is not shown.
- **Cold (n=105):** 1.07, under the 10% bar, though clear of 1.00 at 95%. It turns to 0.94 when Alta's report is replaced by the Collins stake's daily record (after the look), so it hangs on which Alta number is used.
- **6"+ mornings, the lead, is about small mornings.** Snowbird reports 0.82" per inch at Alta on mornings averaging under 3" (0.90 without missed reports), and 1.00 from 6" up. Water goes the other way (0.81). It does not say Snowbird gets more in big storms.
- **The real-difference storms share no pattern:** the five with wind are Alta W, W, W; Snowbird NW, SW. Too few to read.

**What this cannot see.** Two stakes, not two mountains: Mineral Basin or upper Alta could differ. Snowbird's stake place and hour are unconfirmed. Lake bands and flow below
700 mb are invisible to one wind point. The wind is what happened, not a forecast.

**Proposals.** (1) The web app names both resorts under one forecast and shows each one's own report afterwards; no separate Snowbird number until something supports one.
(2) No more digging here unless a season's storms add up to more: 9 real differences in six winters is too few to explain.

## ECMWF against GEFS: which ensemble has been closer? (PLAN §14; Dec 22 2026)
**What it changes for Aybars: "ECMWF is much better" becomes "ECMWF has been a bit closer". On water its average miss was about a tenth smaller, once each model's usual dryness at a place is corrected.
The edge shows in Colorado; at Alta neither was shown closer. When the two split, no single choice was shown best, but GEFS alone did worse than the middle of the two.** GEFS usually puts out about a fifth more water than ECMWF at Alta
and Jackson. This grades raw model water at gauges, not the Utah charts: without any correction the overall edge is only 0 to 5% (item 6). Nothing in a brief changes until he says so (proposal below). Rules merged at
e9ee1cb, scorer committed at 1ff3ca8, both before any forecast was set beside a gauge; one run. Water at mountain gauges, not inches of snow. Tables, member values and the check against the original
files: `research-data` `ensembles/`. Run: `pipeline/ens_score.py DATA OUT`.

**1. The verdict (finding, under §14's reading rules).** Three winters, 2023-24 to 2025-26; six places; each family first corrected for being always too dry or too wet at a place.

| Days ahead | Reading | ECMWF's miss is smaller by | 95% range | By winter | Older three winters | Whole spread (CRPS) | Rows / wet storms |
|---|---|---|---|---|---|---|---|
| **3 to 5 (main)** | **ECMWF closer** | 10% | 4 to 15% | 12, 9, 9% | 11% (7 to 16) | 9% | 2,706 / 127 |
| 1 to 2 (supporting) | ECMWF closer | 9% | 3 to 14% | 17, 8, -1% | 8% (3 to 14) | 7% | 2,724 / 122 |
| 6 to 8 (supporting) | ECMWF closer | 8% | 4 to 13% | 9, 6, 10% | 9% (5 to 14) | 8% | 2,706 / 132 |

"Much closer" needed 15%; no window reached it. A wet storm is counted once in each region it hits, so these are not all separate weather systems.

**2. Where (description; no region has its own verdict; 451 issue days a gauge at most, four gauges in Colorado, one each in Utah and Jackson).** ECMWF's miss smaller by, days 3 to 5, with the 95% range: **Colorado 18% (11 to 25)**; Jackson 7% (-1 to 14); **Utah 1% (-10 to 12)**. The other
two windows read the same way: Colorado 20% and 13%, both clear of 0; Utah -10% and 5%, neither clear. Snowbird's gauge, the second read, also shows no clear winner: -1, 5 and 2%, none clear of 0.

**3. When they split (§14's own rule reads "not decided" in both windows; the lines under the table are descriptions).** One vote a storm; average miss in inches of water.

| Days ahead | Split storms (Utah / Jackson / Colorado) | ECMWF | GEFS | Middle | ECMWF minus GEFS, 95% | ECMWF minus middle, 95% | GEFS minus middle, 95% |
|---|---|---|---|---|---|---|---|
| 3 to 5 | 88 (35 / 14 / 39) | 0.54 | 0.68 | 0.55 | -0.29 to +0.01 | -0.09 to +0.07 | +0.05 to +0.20 |
| 6 to 8 | 102 (39 / 21 / 42) | 0.54 | 0.67 | 0.55 | -0.25 to -0.02 | -0.08 to +0.05 | +0.06 to +0.17 |

- ECMWF alone was not shown to beat a plain half-and-half average. GEFS alone was worse than that average in both windows.
- GEFS was the nearest of the three on 30 of 88 and 31 of 102 split storms.
- When GEFS was the wetter one it was nearest less often: 9 of 40 (3 to 5) and 7 of 51 (6 to 8). (Counted after the result, by the reviewer and again here.)
- Days 1 to 2, added after the result: 59 split storms, 0.39 / 0.48 / 0.36; GEFS minus middle +0.06 to +0.17, ECMWF minus middle -0.04 to +0.10. The same picture closer in.
- Without the correction the three are closer together: 0.68, 0.72, 0.68 (3 to 5) and 0.50, 0.56, 0.51 (6 to 8).

**4. Which runs wetter (description, raw forecasts, up to 451 windows a gauge).** GEFS puts out more water than ECMWF at Alta and Jackson, and less at Steamboat. ECMWF's total over GEFS's, days 3 to 5: Alta 0.81, Jackson 0.83, Steamboat 1.16,
Winter Park 1.06, A-Basin 1.05, Copper 0.96. So a GEFS total about a fifth above ECMWF's at Alta or Jackson is within its usual excess, and not by itself a split. These are averages: single storms vary widely. The Dec 22 Jackson charts (18" against 9 to 10") are further apart than that.

**5. Odds (description).** After the correction, both ensembles are too sure of a wet window: given 70 to 90% odds of 0.50"+ in days 3 to 5, it happened 73% of the time for ECMWF (232 rows, average odds 80%) and 67% for GEFS (243 rows, 80%).

**6. How far it may carry to the charts (stress check, chosen after the result was seen; no verdict).** The Utah charts put both families through one terrain step. The nearest thing here is one shared correction for both. ECMWF's gain, 95% range:

| Correction | Region | Days 1 to 2 | Days 3 to 5 | Days 6 to 8 |
|---|---|---|---|---|
| One shared by both | All | 8% (2 to 13) | 11% (6 to 16) | 10% (5 to 14) |
| | Utah | -5% (-18 to 10) | 4% (-6 to 13) | 8% (1 to 15) |
| | Jackson | 7% (-2 to 15) | 11% (2 to 18) | 10% (6 to 15) |
| | Colorado | 15% (10 to 20) | 17% (9 to 24) | 10% (2 to 18) |
| None | All | 0% (-4 to 4) | 3% (-1 to 6) | 5% (3 to 8) |
| | Utah | -11% (-16 to -7) | -7% (-9 to -4) | -2% (-4 to 0) |

With no correction both families hold under half of Alta's water, so the wetter one scores better there just for being wetter. Under the shared correction GEFS alone again does worst on splits, and at days 3 to 5 ECMWF's lead over it clears 0 (it does not in item 3): 0.49, 0.69, 0.52 over 101 storms (3 to 5) and
0.56, 0.68, 0.57 over 114 (6 to 8), ECMWF's range against the middle again across 0. The shared factor is fitted to the gauges and the charts' step is not, so the live grades still decide it.

**Weak spots.** Three winters, two of them setting each correction. ECMWF changed again in May 2026, and no tested winter has that version. Jackson's gauge is on Teton Pass, about 6 miles from the Bowl. Raw 0.25 degree
output, not the Utah charts, whose own grades are being collected live and were not opened. A family could win on water and lose on inches. 00z runs only. All 1,874 runs were there; 16 of
21,672 windows (one place, one window, one issue day) are out, all for gauge gaps.

**Proposal to Aybars (one; drafted Dec 22 on his yes as the card "ECMWF and GEFS far apart", `playbook/model-trust.md`, which is now its home).** Today `pipeline/SCAN.md` ("Plume images", last lines) has a brief give two separate clusters when a chart splits, with no word on where the most likely number goes. Proposed
addition: when ECMWF's and GEFS's water totals differ by 1.5 times or more and by at least 0.30", 3 to 8 days out, still show both, and start the most likely number at the middle of the two, never at GEFS alone. In Colorado, set it on ECMWF's side of the middle, marked as a lean; on a fast northwest-flow front the `playbook/model-trust.md` card for that front goes first.
It rests on GEFS alone missing by more than the middle did in both windows, and on item 2 for Colorado (there ECMWF's average miss on splits was 0.40 against the middle's 0.48 at days 3 to 5, 39 storms, and 0.49 against 0.55 at days 6 to 8, 42 storms, a cut with no verdict; the reviewer found only the first clear of 0). The splits tested were measured after the correction, the charts' are not.

## How wide should a range be? (PLAN §16; Dec 22 2026)
**What it changes for Aybars: on past storms, a range that held 8 times in 10 was wider the further out it was made. Ours are the same width at every distance. (Days here are the gauges' own: days 1 to 2, 3 to 5 and 6 to 8 are the reports 2 to 3, 4 to 6 and 7 to 9 mornings after the run.) Days 1 to 2 are in line. At days 6 to 8 our low end is too high at any size of storm. At days 3 to 5 ours are too narrow for middling storms and about right for the big ones (item 2).**
Our stand-in for the charts, all 82 ECMWF and GEFS members with one correction a place, had 10th to 90th ranges that were too narrow as well. Water at gauges, not inches of snow; the Utah charts themselves were not graded. Nothing in a brief changes until he says so (proposal below). Rules and scorer
reviewed at 7a0e0ad, two errors fixed at 4cd9f25, both before any range was set beside a gauge; one run. Tables: `research-data` `ensembles/range-width.md`. Run: `pipeline/range_width.py past DATA live/forecasts.csv OUT --reviewed`.

**1. How wide it had to be (finding, under §16's reading rules).** Three winters, 2023-24 to 2025-26, six gauges; windows whose middle forecast was 0.50" of water or more. Shares of the middle forecast.

| Days ahead | What 80% of windows did | 95% range of the low end; of the high end | Our briefs' usual range (how many) | Low side / high side | As an example, 10" most likely | Wet windows / region storms |
|---|---|---|---|---|---|---|
| **3 to 5 (main)** | **0.34 to 1.91** | 0.27 to 0.40; 1.81 to 2.12 | 0.50 to 1.71 (24) | narrower / narrower | 3 to 19 (ours 5 to 17) | 823 / 125 |
| 1 to 2 (supporting) | 0.47 to 1.63 | 0.38 to 0.53; 1.55 to 1.76 | 0.50 to 1.75 (15) | in line / in line | 5 to 16 (ours 5 to 17) | 565 / 119 |
| 6 to 8 (supporting) | 0.18 to 2.26 | 0.11 to 0.28; 2.05 to 2.46 | 0.50 to 1.67 (3) | narrower / narrower | 2 to 23 (ours 5 to 17) | 735 / 121 |

The inches are only the shares applied to 10; no snow was tested. Our 24, 15 and 3 ranges are 9, 8 and 3 separate site windows, a small sample of our habit. **Corrected Dec 22, after the merge of PR 151:** our rows were first matched a morning too early (a gauge day that starts on day 3 is the report of morning 4), as 25, 22 and 10 ranges; no reading changes.
The three older winters gave nearly the same shares: 0.30 to 1.91, 0.33 to 1.70, 0.19 to 2.19 (a check, no reading). The days 1 to 2 low end is the one that moved.

**2. Big storms needed less width than middling ones (description; the cut was the reviewer's, made after the result).** What 80% of windows did, shares of the middle, with the 95% range of each end. An inch of water is about 12" of snow.

| Days ahead | Middle 0.50 to 1.00" of water (windows) | Middle 1.00"+ (windows) | The same, older winters: 0.50 to 1.00"; 1.00"+ |
|---|---|---|---|
| 1 to 2 | 0.40 to 1.75 (351) | 0.61 to 1.49 (214); 0.49 to 0.71, 1.39 to 1.67 | 0.26 to 1.74; 0.56 to 1.58 |
| 3 to 5 | 0.33 to 2.19 (476); 0.22 to 0.39, 1.93 to 2.44 | 0.43 to 1.70 (347); 0.29 to 0.51, 1.59 to 1.85 | 0.25 to 2.02; 0.49 to 1.58 |
| 6 to 8 | 0.15 to 2.62 (469); 0.01 to 0.24, 2.23 to 2.88 | 0.34 to 1.98 (266); 0.19 to 0.48, 1.62 to 2.36 | 0.17 to 2.32; 0.36 to 2.01 |

Item 1's shares are a blend of the two, so they are too wide for a 12"+ call. For those, our usual 0.50 to 1.71 is in line at days 3 to 5, and only the low end is out of line at days 6 to 8. Widening with distance shows in both sizes and both sets of winters.

**3. Do item 1's shares hold on a winter they were not fitted on? (finding)** Held, against an aim of 80%:

| Days ahead | Fixed share | By winter | Utah / Jackson / Colorado | Reading |
|---|---|---|---|---|
| 3 to 5 | 80% (76 to 81) | 79 / 78 / 83% | 80 / 82 / 78% | Holds, not shown better |
| 1 to 2 | 78% (76 to 82) | 81 / 75 / 77% | 77 / 85 / 73% | Holds, not shown better |
| 6 to 8 | 78% (74 to 81) | 83 / 74 / 76% | 73 / 81 / 80% | Holds, not shown better |

"Not shown better" is about the score, which also charges for width. At days 1 to 5 the fixed share scored level with the ensemble's own range. **At days 6 to 8 it scored worse than the day's own spread** (3.10, against 2.84 stretched and 2.87 as is; lower is better): one set width for every day wastes width there. See item 5.

**4. The ensembles' own ranges (finding).** The 10th to 90th of all 82 members held 71% at days 3 to 5 (95% range 64 to 75), 67% at 1 to 2 (63 to 72) and 75% at 6 to 8 (68 to 79): **too narrow** in all three, days 6 to 8 only just (74.5% against a line of 75). Misses fell on both sides, 13% above and 16% below at days 3 to 5. The older winters: 70, 63 and 72%.
By region at days 3 to 5 it was 79% at Alta, 70% at Jackson and 63% in Colorado (description). The gauge fell outside all 82 members 7 to 8% of the time, against 2.4% for an honest ensemble. The correction multiplies the pool by 1.2 to 2.6 depending on the place (Alta the most). One family alone held less: ECMWF 66%, GEFS 69% at days 3 to 5 (description; own factor).

**5. Does a wide day mean a less certain storm?** Days 6 to 8: **follow the day's spread** (a finding by §16's rule, but the range only just clears 0, and differences between places can also win it). Days 3 to 5 and 1 to 2: **not decided**. When the two families were split, the fixed share held 73% of 223 windows at days 3 to 5
and 74% of 214 at 6 to 8, a bit less than usual (description; at days 6 to 8 the older winters did not show it).

**6. The drafted rule (added Dec 22, after the result; a check on the draft, not a finding).** `band_score.py --range`: item 2's shares, sliding between 9" and 18". `range_width.py rule` applies it, and a flat 0.50 to 1.70 like our habit, to every window. The first three winters set the shares; the older three did not.

| Days ahead | Winters | Drafted rule held | Flat 0.50 to 1.70 held | Score, rule against flat (lower is better) |
|---|---|---|---|---|
| 3 to 5 | 2023-24 to 2025-26 | 79% | 66% | 2.19 against 2.36 |
| 3 to 5 | 2020-21 to 2022-23 | 80% | 68% | 2.36 against 2.49 |
| 6 to 8 | 2023-24 to 2025-26 | 80% | 54% | 3.03 against 3.56 |
| 6 to 8 | 2020-21 to 2022-23 | 82% | 57% | 2.99 against 3.47 |

The flat range was tried around the ensemble's middle, not around ours, so 54 and 57% are not our record. For 1.00"+ middles at days 3 to 5 the two score level.

**Tried on our own logged calls (widths only; no report looked at): 4 of the 26 since Dec 15 it would have covered, none of which it would have narrowed.** The rule covers totals first due 4 to 9 mornings out, so Christmas at Jackson, 3 mornings out on Dec 22, would not have changed.
| Call | Mornings out | Most likely | Logged | By the rule |
|---|---|---|---|---|
| Alta, Dec 22 to 23 (logged Dec 15) | 7 | 15" | 9 to 24 | 4 to 32 |
| Snowmass, Dec 22 to 23 (logged Dec 15) | 7 | 9" | 4 to 15 | 1 to 23 |
| Jackson, Dec 25 to 27 (logged Dec 19) | 6 | 9" | 3 to 18 | 3 to 20 |
| Jackson, Dec 25 to 27 (logged Dec 20) | 5 | 12" | 5 to 24 | 4 to 24 |

**What could still be wrong.** Water only: the snow ratio adds doubt of its own, so for snow these are nearer a floor. The widths are around the ensemble's middle after a correction; if our most likely number is better than that, ours could be narrower, and nothing here shows either way. The replay is no support: its ranges held 63% a day out and 79%
two to three days out (3"+), with a most likely that ran low. The windows are 2, 3 and 3 days long, so part of the step from days 1 to 2 to days 3 to 5 may be length; single mornings are untested. Three winters; ECMWF changed again in May 2026; 00z runs only; gauges have errors of their own.

**This winter's Utah ranges** won't be read (§16 Part 2, dropped Dec 26 2026). Counted on Dec 22: 4, 11 and 14 wet runs so far through mornings 2, 5 and 8, which make 2, 3 and 2 separate windows. By spring that may still be too few to say more than "grossly off".

**Proposal to Aybars (one; drafted Dec 22 on his "Merge and draft the rule", home now `playbook/model-trust.md` "Ranges widen with distance").** Change the range only where it was out of line: 6"+ totals first due 4 to 9 mornings out start from item 6's rule; everything else stays by judgment. Item 5 favours following the day's own spread a week out,
but no saved product gives the spread of a total between two mornings, so the draft uses set shares; they scored worse than the day's spread there and still much better than a flat 0.50 to 1.70. **It cuts against his Dec 18 complaint that the ranges are too wide,** so the brief never quotes those ranges without the likely band and the odds.

## Do the ensembles warn of big days? (PLAN §17; Dec 22 2026)
**What it changes for Aybars: yes, they warn, and close in it is mostly an Alta signal. At Alta, 1 to 2 days out, when NBM called a middling storm and ECMWF and GEFS together ran at least a quarter above it, about 3 in 10 of those days came in far bigger than NBM, against about 1 in 8 without the warning. In Jackson and Colorado that near in, the warning made no
clear difference (8% against 7%). At 3 to 5 days out it showed in all three regions. It is a reason to raise the odds of a big day, not the most likely number. Two in three big misses a day or two out came with no warning, so a quiet ensemble is not an all-clear.** "NBM" here is NBM after a correction for its usual shortfall at each gauge. Water at gauges, not inches; raw
ensembles, not the Utah charts. Nothing in a brief changes until he says so (proposal below). Rules changed once after review (0411f76) and settled at 9cbcd8a, both before any result; one run. Table: `research-data` `ensembles/bigday.md`. Run: `pipeline/bigday_ens.py score DATA OUT --reviewed`.

**1. The verdict (finding, under §17's reading rules).** Six winters, 2020-21 to 2025-26. A row is a region and issue day with NBM at 0.25" to under 1.00" of water over the window (about 3 to 12" of snow). Warned: ensembles 1.25 times NBM or more, each after its seasonal correction.

| Days ahead | Reading | Lift (95% range) | Big misses, points more (95% range) | Warned rows / all rows | 10-day blocks with a warned row |
|---|---|---|---|---|---|
| **1 to 2 (main)** | **They warn** | 1.28 (1.13 to 1.49) | +10 (+3 to +20) | 140 / 784 | 63 |
| 3 to 5 (supporting) | They warn | 1.65 (1.46 to 1.99) | +16 (+9 to +28) | 244 / 836 | 69 |

Lift 1.28: against NBM, warned rows got 28% more water than unwarned ones of the same region and size. A big miss: 1.5 times NBM or more, and at least 0.30" above it (about 4" of snow). Rows are not storms: one storm fills several.
By winter the lift was 1.21, 1.22, 1.49, 1.02, 1.36, 1.59 at days 1 to 2 and 1.02, 1.43, 1.65, 1.41, 1.19, 2.91 at days 3 to 5. The last winter's 2.91 comes from 7 blocks.

**2. In plainer terms, all regions together (description, worked out after the result; unwarned rows weighted to the warned rows' mix of region and size).**

| | Days 1 to 2: warned | not warned | Days 3 to 5: warned | not warned |
|---|---|---|---|---|
| Water that fell, over NBM's | 1.18 | 0.92 | 1.54 | 0.93 |
| Big misses | 19% | 9% | 32% | 16% |
| Came in under NBM | 42% | 61% | 38% | 62% |

Unweighted, 27 of the 81 big misses at days 1 to 2 had a warning, and 79 of 164 at days 3 to 5. **In the three newest winters** the lift at days 1 to 2 held (1.25, 1.05 to 1.48) but the extra big misses did not clear 0 (+5 points, -4 to +16), so 19% against 9% leans on the older winters.

**3. Where (description; no region has its own verdict).** Lift, 95% range:

| | Days 1 to 2 | Days 3 to 5 |
|---|---|---|
| Utah (Alta) | 1.40 (1.19 to 1.68) | 1.77 (1.43 to 2.48) |
| Jackson | 1.10 (0.82 to 1.59) | 1.49 (1.19 to 1.87) |
| Colorado | 1.16 (0.87 to 1.49) | 1.59 (1.26 to 2.16) |

A day or two out only Alta is clear alone: 21 of 68 warned rows were big misses (31%), against 19 of 148 (13%). In Colorado it was 2 of 28 against 16 of 275, and in Jackson 4 of 44 against 19 of 221: together 8% against 7%, lift 1.12 (0.92 to 1.41; the reviewer's count). At days 3 to 5 the two together had a lift of 1.53 (reviewer).
**Against NBM's own uncorrected number** Alta's big misses were 43% with a warning and 21% without (reviewer), because more fell there than NBM said anyway (about a quarter more). The ensembles run lower still: at Alta the warning is on once their raw water reaches about 0.62 of NBM's raw water (three newest winters).

**4. What to do with the number (§17's second step).** The halfway number's average miss against NBM's, warned rows: days 1 to 2, -0.007" (-0.029 to +0.012), so only the odds or the high end may be touched. Days 3 to 5, -0.023" (-0.045 to -0.006), a small
gain, but §17 lets only the main window lead to a proposal, so it is reported and watched.

**5. Beside it (descriptions).** ECMWF alone warned about as well as the pair (1.29 and 1.74); GEFS alone less (1.15, 0.98 to 1.32; and 1.29, 1.10 to 1.48). At 1.5 times NBM the lift was 1.49 and 1.80. The mirror holds: where the ensembles were 0.8 of NBM or less, less fell (0.79 and 0.55).

**6. Tried on this December (dry run; forecasts only, no result looked at).** The middle of the Utah charts' two families against NBM's snow, 00z runs Dec 12 to 22, six sites, windows where NBM had 3"+. With no correction, the 1.25 line was met on 6 of 13 windows at days 1 to 2 and 10 of 22 at days 3 to 5,
against 18% and 29% of rows in the test. (NBM: the first run saved after 07z that morning; other fair choices give 5 of 11 to 5 of 15 at days 1 to 2. A hand script, not in the repo.) The charts run higher against NBM than the corrected ensembles do, so **the 1.25 line cannot be read straight off a chart.** The sample is a few storms. No run around Dec 15 to 17 could be compared, so this does not say whether the three big days were warned.

**7. Does it carry over to NBM's own snow at Alta? (Dec 23; rules fixed at f9556ff, run at 3c127df, `bigday_ens.py carry DATA`.) HOLDS, but the size of it leans on winters when NBM's snow ran far too low.** Same storms as above, so this checks the live form and is no new evidence. NBM's snowfall as issued, 3" to under 12" over the two mornings; big miss: half again as much or more, and at least 4" more.

| | Rows / warned / blocks | Lift (95%) | Big misses, warned / not | Points more (95%) |
|---|---|---|---|---|
| **Days 1 to 2, the test** | 258 / 139 / 62 | 1.71 (1.47 to 2.10) | 54% / 17% | +37 (+27 to +49) |
| NBM corrected too (beside) | 250 / 94 / 50 | 1.61 (1.33 to 1.86) | 45% / 13% | +32 (+17 to +42) |
| Three newest winters (beside) | 130 / 55 / 25 | 1.52 (1.23 to 2.06) | 44% / 19% | +25 (+10 to +46) |
| Days 3 to 5 (a description) | 295 / 204 / 61 | 1.90 (1.42 to 2.63) | 56% / 23% | +33 (+18 to +47) |

- It was on for 54% of these storm calls (42% in the three newest winters), so it is not a rare alarm. 18 issue days were lost to missing NBM snow and 2 to missing stake reports. Factor: 30.75" of snow per inch of raw ensemble water in the old era, 26.55" in the new.
- **Looked at after the result, no rule changed:** Collins got 1.76, 1.35, 1.61, 1.29, 0.99 and 0.84 times NBM's snow by winter, oldest first. The lift was above 1 inside every winter (1.87, 1.73, 1.76, 1.42, 1.13, 1.87), so it is not only that drift. But the shares are: in the two newest winters 5 of 25 warned rows were big misses
  against 9 of 58 others (20% and 16%, not weighted). **Those two winters alone do not show it:** lift 1.28 (0.90 to 2.18), 4 points more big misses (-14 to +36), 13 of the 25 warned rows under NBM, and 9 of the 14 big misses unwarned (the reviewer's count).
  So "about 5 in 10 against 2 in 10" is the six-winter record and probably too strong for NBM as it runs now. The line quotes no rate and says so. How v5's snow compares with v4's at Alta is not known.
- **On trial, not in the brief:** the reviewer advised logging it until it can be scored (Apr 30 2027, or 20 warned rows), and that is how it is built. Showing it is Aybars's choice.
- **Dry run, forecasts only, six days (00z and 06z runs of Dec 17 to 22):** NBM was at the tested size on 2 of 6 days at days 1 to 2, and it was on for both (Dec 19 and 21); at days 3 to 5, on for 1 of 3. On Dec 19 and 21 GEFS alone did it: ECMWF was under NBM on both. Item 5 found GEFS alone the weaker warner, so the line says when one family does it all.

**What could still be wrong.**
- **The clock.** NBM comes in 6 h steps, and the split assumes water spread evenly inside each. Moving NBM's window 6 h off raised the lift to 1.84 and 1.58 (days 1 to 2), so timing error does make a lift by itself. What the hourly split leaves is up to two thirds of one edge period's water on the wrong side at a SNOTEL gauge, five sixths at Alta. The reviewer weighted the edges by the neighbouring periods instead (lift 1.27), and built a deliberate worst case from the forecasts (1.14, 0.94 to 1.36). So
  timing is unlikely to explain the days 1 to 2 result, but it is not ruled out.
- **Checked by the reviewer:** leaving out any one winter gives 1.23 to 1.35, each range above 1. It is not only NBM running low in some months or, at Alta, in some flows. January alone showed no warning (0.94; a description).
- **NBM v4 was tested; the briefs use v5.** No past winter has v5, so a live flag would put v4's corrections on v5's numbers.
- **The factors** are fitted on the same winters. A live season's factor is not known until it ends.
- **Storms NBM already calls big are untested:** 5 warned rows at 1.00"+ a day or two out, 26 at days 3 to 5. The Dec 15 to 17 Steamboat storm was a three-morning window at a summit stake with no past record.

**Proposal to Aybars (one).** Build the warning as it was tested: raw ECMWF and GEFS water at the gauges against NBM's, with the same corrections.
- **Show it at Alta only, 1 to 2 days out.** When it is on, the brief says so in one line, with the past rate at Alta (about 3 in 10 days far bigger than NBM, against 1 in 8) and that it missed about half of Alta's big misses (19 of 40). It moves no number and no odds line.
- **Log it silently everywhere else, and at 3 to 5 days out everywhere,** on or off, and score it. By spring there is a first look at whether it holds on NBM v5 and whether it earns a place in Colorado and Jackson briefs.
- It says nothing when NBM itself already calls a big storm (1.00"+ of water): too few to test.

## RRFS and HRRR water this fall, against four snow gauges (PLAN §18; Dec 23 2026)
**What it changes for Aybars: nothing in the brief today.** From Oct 2 to Dec 11, both short-range models' night-before runs put out more water than the gauges at Copper, A-Basin and Berthoud Summit caught, and by §18's rule both get the label "ran wet". The label is a description of one fall, not a finding. It gives the
Jan 3 review one line per model. It does not say which model is closer, it is not a correction factor, and it says nothing about snow inches.

| Night-before run | Label | Water ÷ gauge water | Without the storm that ran highest over the gauges |
|---|---|---|---|
| RRFS (member mean) | ran wet | 1.55 | 1.42 (Oct 13 to 15 out) |
| HRRR | ran wet | 1.71 | 1.51 (Oct 13 to 15 out) |

The label needs 1.33 or more both ways. n: 71 days at each of four pairs (284 pair-days, 89 of them wet), no day left out, in 16 storms by §18's count. **For Jan 3:** "this fall RRFS's water ran about 1.55 times the gauges, over the four pairs", and "this fall HRRR's water ran about 1.71 times the gauges, over the four pairs".

Rules fixed at ae48ee83, before any fall value at the resorts was set beside a gauge; script reviewed at 917ea5c8, then run once. Forecasts: `runs-2026-27` at 873ab86d. Gauges: `research/fall-gauges-2026.csv`, fetched Dec 23. Run: `research/fall_reading.py read SAVE research/fall-gauges-2026.csv --reviewed`.
Everything below is a description, with no label and no verdict. Sums over the four pairs and by storm are recounts from the same pairs, not lines the script prints.

**1. By pair, night-before run (the main read).** Wet: the gauge had 0.1"+. Copper and Grizzly Peak are read at the resort point (Copper, A-Basin), Loveland Basin and Berthoud Summit at the plume site (A-Basin, Winter Park).

| Pair | Days | Wet days | Gauge | RRFS | HRRR |
|---|---|---|---|---|---|
| Copper Mountain | 71 | 23 | 3.40" | 6.47" | 5.42" |
| Grizzly Peak | 71 | 20 | 4.00" | 5.96" | 6.45" |
| Loveland Basin | 71 | 20 | 4.10" | 6.77" | 7.81" |
| Berthoud Summit | 71 | 26 | 5.20" | 6.68" | 8.91" |

Both models' totals were above the gauge at all four pairs.

**2. The morning-of run (decides nothing).** It stops a day sooner, Dec 10.

| Pair | Days | Wet days | Gauge | RRFS | HRRR |
|---|---|---|---|---|---|
| Copper Mountain | 70 | 22 | 3.20" | 5.59" | 5.05" |
| Grizzly Peak | 70 | 20 | 4.00" | 4.44" | 4.12" |
| Loveland Basin | 70 | 19 | 4.00" | 5.17" | 5.42" |
| Berthoud Summit | 70 | 25 | 5.00" | 5.40" | 5.54" |

The morning-of totals sit nearer the gauges than the night-before ones, and are still above them at every pair. Over the same 70 days and four pairs, against 16.20" at the gauges: RRFS 25.42" the night before and 20.60" the morning of; HRRR 28.10" and 20.13". Copper moved least.

**3. Split where RRFS went operational (night-before run; 33 days to Nov 3, 38 from Nov 4).**

| Pair | To Nov 3: days / wet | Gauge | RRFS | HRRR | From Nov 4: days / wet | Gauge | RRFS | HRRR |
|---|---|---|---|---|---|---|---|---|
| Copper Mountain | 33 / 10 | 1.10" | 3.26" | 2.66" | 38 / 13 | 2.30" | 3.21" | 2.76" |
| Grizzly Peak | 33 / 10 | 1.50" | 2.65" | 3.03" | 38 / 10 | 2.50" | 3.31" | 3.42" |
| Loveland Basin | 33 / 9 | 1.80" | 3.07" | 4.10" | 38 / 11 | 2.30" | 3.70" | 3.71" |
| Berthoud Summit | 33 / 9 | 1.60" | 3.05" | 4.08" | 38 / 17 | 3.60" | 3.63" | 4.83" |

The two parts look different from each other and from the whole. Four pairs together, to Nov 3: gauges 6.00", RRFS 12.03", HRRR 13.87". From Nov 4: gauges 10.70", RRFS 13.85", HRRR 14.72". So the excess behind the 1.55 and 1.71 did not build up evenly through the fall. The date is RRFS's, yet HRRR's totals shifted the same way across it, so the split
cannot show what RRFS going operational did.

**4. A few days carry much of it (recount).** Water above the gauges, four pairs together:

| | Gauges | RRFS above them | HRRR above them |
|---|---|---|---|
| Whole fall | 16.70" | 9.18" | 11.89" |
| Oct 13 to 15, the storm the rule takes out | 2.20" | 3.06" | 4.43" |
| Nov 4, one day (the last of a Nov 1 to 4 storm) | 0.20" | 2.24" | 3.17" |
| Everything else | 14.30" | 3.88" | 4.29" |

The rule takes out one storm, and both labels stand on that. Nov 4 was picked after seeing the result, so the last row changes no label; it shows how much of the size of these ratios rests on those four days. Without them the ratios are 1.27 (RRFS) and 1.30 (HRRR), both under the 1.33 line. The excess was not in every storm either: over Nov 25 to Dec 3, the storm with the most gauge water, the gauges had 6.10", RRFS 6.24" and HRRR 6.10",
and in 5 of the 16 storms each model totaled less than the gauges (not the same five).

**5. Days a gauge had 0.3"+ (night-before run).** Picked by what fell, so it shows misses and not false alarms. 15 lines, but only 8 dates.

| Day | Pair | Gauge | RRFS | HRRR |
|---|---|---|---|---|
| 2026-10-14 | Berthoud Summit | 0.50" | 1.19" | 1.76" |
| 2026-10-14 | Grizzly Peak | 0.50" | 1.13" | 1.50" |
| 2026-10-14 | Loveland Basin | 0.50" | 1.10" | 1.62" |
| 2026-11-01 | Loveland Basin | 0.30" | 0.14" | 0.22" |
| 2026-11-02 | Berthoud Summit | 0.40" | 0.47" | 0.78" |
| 2026-11-21 | Berthoud Summit | 0.30" | 0.08" | 0.02" |
| 2026-11-28 | Berthoud Summit | 0.60" | 0.77" | 0.95" |
| 2026-11-28 | Copper Mountain | 0.60" | 0.67" | 0.60" |
| 2026-11-28 | Grizzly Peak | 1.00" | 0.63" | 0.75" |
| 2026-11-28 | Loveland Basin | 0.90" | 0.77" | 0.88" |
| 2026-12-03 | Berthoud Summit | 0.60" | 0.63" | 0.77" |
| 2026-12-03 | Grizzly Peak | 0.40" | 0.34" | 0.38" |
| 2026-12-03 | Loveland Basin | 0.30" | 0.38" | 0.35" |
| 2026-12-05 | Berthoud Summit | 0.30" | 0.19" | 0.26" |
| 2026-12-09 | Berthoud Summit | 0.40" | 0.10" | 0.15" |

**6. Days either model said 0.3"+ and the gauge had under 0.1" (night-before run).** 6 lines, 4 dates.

| Day | Pair | Gauge | RRFS | HRRR |
|---|---|---|---|---|
| 2026-10-25 | Berthoud Summit | 0.00" | 0.07" | 0.37" |
| 2026-11-04 | Berthoud Summit | 0.00" | 0.45" | 0.94" |
| 2026-11-04 | Grizzly Peak | 0.00" | 0.55" | 0.80" |
| 2026-11-04 | Loveland Basin | 0.00" | 0.60" | 0.86" |
| 2026-11-14 | Loveland Basin | 0.00" | 0.53" | 0.61" |
| 2026-12-02 | Grizzly Peak | 0.00" | 0.50" | 0.10" |

**What could still be wrong.**
- **The gauges.** They read in 0.1" steps and miss some windblown snow, which alone makes a model look wet. That is why §18 puts the line at a third over and gives a smaller lean no label. Both ratios are past the line, but part of each may still be the gauge, and nothing here measures how much. So "1.55 times the gauges" is not "1.55 times what fell".
- **Few storms, and shared ones.** One fall, 16 storms, the same ones for both models, so two labels are not two separate confirmations. Two of the four pairs are A-Basin's, so its storms count twice.
- **Could it be chance?** In §18's invented falls a model with no lean was called wet 0 to 2% of the time, but the day-to-day noise in those falls was assumed.
- **Not covered:** Winter Park's resort point (its only gauge is 9.0 km away), any other resort, NBM, and winter. Dec 12 on is unread here.

**Next.** Because there is a label, §18's winter check is due: Dec 12 to Jan 1, same pairs, same rule, run Jan 2 (`TODO.md`). Only if a model earns the same label there is a change to how a brief reads its amounts proposed, and Aybars decides.

## Does northwest flow make NBM miss low at Steamboat? (PLAN §19, Test 1; Dec 24 2026)

**For Aybars: not shown.** Several December calls gave northwest flow as a reason to go above NBM at Steamboat. Past winters at the mid-mountain stake give no support for adding inches for that reason. When NBM called 1" or more in northwest flow,
0.87" fell for every inch it called. In other winds it was 0.70". So NBM did not run low in northwest flow: it ran high, by less than in other winds.
**No call or number changes.** Under §19's rules, a brief that gives northwest flow as a reason at Steamboat says it is untested. It can't say "tested and not found": that wording was kept for a clearer answer than this one.

**What was asked.** On northwest days (24 h mean 700 mb wind from 280 to 340 degrees), did NBM miss low, and by more than on other days? Report mornings Nov 15 to Apr 15, 2022-23 to 2025-26, NBM's 06z run the day before. Rules fixed in §19; code reviewed at ffc49845, then run once, after the Dec 22 and 23
reading was written. The **index** is what fell on northwest days, divided by what would have fallen had NBM missed as it does on other days with a similar call. 1.00 means the wind made no difference.

| | Northwest days | Other days |
|---|---|---|
| Days / storms | 72 / 50 | 181 / 78 |
| Fell per inch NBM called | **0.87"** | 0.70" |

| §19's test for a yes | Result | Met? |
|---|---|---|
| 90% range on the index wholly above 1.00 | index 1.24, range 1.05 to 1.44 | yes |
| No winter that counts under 1.00 | 1.32, 1.32, 1.26, then **0.89** in 2025-26 | **no** |
| More than half the storm votes | 28.8 of 50 | yes |
| Index at NBM 3"+ not under 1.00 | 1.21 | yes |
| At least 1.10" fell per inch called | 0.87" | **no** |

- **What blocked it.** Last winter alone went the other way: 0.89, on 11 northwest days in 10 storms. That is a thin winter, but it met the bar for counting that was set beforehand, so it counts.
- **This was not a near miss for a yes.** With last winter on side the answer would have been "different, no use": NBM merely less high in northwest flow. A yes also needed 1.10" per inch called.
- **What "not shown" is worth** (made-up reports on Steamboat's real calls and winds, PR 197). With no lean at all the test says "not shown" 64 to 76% of the time; with 25% more snow in northwest flow, 36 to 62%; with 50% more, 4 to 19%, or 27 to 28% in the reviewer's
  harsher version. So a lean near 50% is unlikely, and a lean near 25% and no lean at all are both still open.

**What this can't say.**
- **Nothing about the summit.** Every report here is mid-mountain, about 9,080 ft. NBM is read for 10,447 ft, so some of its running high here may be height. How the summit does in northwest flow is still unknown.
- **It would not explain Dec 12 or 16, even as a yes.** The wind on both days averaged west (262 and 278 degrees).
- **The index is not proof of a smaller lean.** A 90% range clears 1.00 by luck about 1 time in 20 when there is nothing there, an easier bar than the earlier flow claims had, and this is the seventh flow claim we have tried.
- **The wind is what happened.** A forecaster has only a forecast, which will put some days in the wrong group.
- **NBM was v4 in these winters.** It is v5 now.

**Next.** These winters are not run again for this question. §19's Test 2, the summit itself, was dropped Dec 26 2026 (Aybars).

By size of call, as printed (a description):

| NBM call | Northwest days | Mean call | Other days | Mean call | Other days: fell per inch called |
|---|---|---|---|---|---|
| 1" to 3" | 20 | 2.0" | 55 | 2.0" | 0.83" |
| 3" to 6" | 25 | 4.4" | 54 | 4.2" | 0.86" |
| 6" to 12" | 18 | 8.0" | 53 | 8.1" | 0.72" |
| 12"+ | 9 | 14.4" | 19 | 17.0" | 0.52" |

## Past RRFS snow at Utah's ratio, beside NBM and HRRR (PLAN §20; Dec 24 2026)
**What it changes for Aybars: nothing in the brief today. It gives the Jan 3 review one hint.** One day out, the plain average of NBM and RRFS snow at Utah's ratio was closer to the resorts' reports than NBM alone in 23 storms, and NBM was closer in 8 (P 0.011; 8 to 2 with regions joined; the same side in both periods). By §20's rule: **"Leaned to the U and N average over NBM.
A hint for the review, and still no weight; §11 decides."** The gain is small: the median miss was 2.1" against 2.2". Nothing else passed. RRFS at Utah's ratio alone was not shown closer than NBM. Utah's ratio was not shown closer than RRFS's own snowfall, so the RRFS snow we show stays as it is. Two days out, nothing was shown. A lean to NBM would have led to a proposal that briefs stop quoting the Utah chart's inches; there was none.

Everything here is a description, not a finding: one month of 2024 and six weeks of this fall. No rule card, no weight, no correction factor. Rules: `research/PLAN.md` §20, fixed at a77cc310 before any of these forecasts was set beside a report. Script: `research/rrfs_snow.py` (a45f015f), reviewed at 0ecf7665, then read once, on `runs-2026-27` at 75ed8e98 and `research-data` at 0f1ed3b2.
The point values and download log (`points.csv`, `log.csv`) are on `research-data`, folder `rrfs_snow/`; the run's full output is in the project's files, folder `rrfs-snow/`. The resort reports are private and stay out.

**U** = RRFS water times one fixed ratio per hill (14.0 to 16.3), or RRFS's own snow in a warm storm. **N** = NBM. **UN** = their plain average. **R** = RRFS's own snowfall. Five resorts: Alta, Jackson, Steamboat, Arapahoe Basin, Copper. A row is one resort morning on which a member said 3"+; each storm in a region casts one vote.

**1. The six readings.** Day 1 is 0 to 24 hours out, day 2 is 24 to 48. A lean needs 20+ votes, P under 0.025, the joined count on the same side, and neither period on the other. Storms that split evenly cast no vote (5 of the main pair's 36). UN against N on day 1 was named the main one beforehand.

| Day | Pair | Rows / storms | Votes | P | Regions joined | Reading |
|---|---|---|---|---|---|---|
| **1** | **UN against N (main)** | 94 / 36 | **23 to 8** | 0.011 | 8 to 2 | **Leaned to UN** |
| 1 | U against N | 94 / 36 | 18 to 11 | 0.265 | 7 to 4 | Not shown |
| 1 | U against R | 79 / 31 | 11 to 16 | 0.442 | 4 to 8 | Not shown |
| 2 | UN against N | 85 / 30 | 15 to 10 | 0.424 | 6 to 2 | Not shown |
| 2 | U against N | 85 / 30 | 12 to 12 | 1.000 | 5 to 4 | Not shown |
| 2 | U against R | 86 / 31 | 5 to 15 | 0.041 | 3 to 8 | Not shown |

"Not shown" is not "no use" and not "as good". §20 said beforehand it was the likely answer unless the gap was large: a side that truly wins 6 storms in 10 shows at 30 votes 1 time in 11. Day 2 changes nothing alone.

**2. Beside them, by period.** Inches; the first number in each cell is the pair's first member. Mean error is forecast minus report, so minus means too little snow was forecast.

| Day | Pair | Where | Rows | Storms | Votes | Mean error | Median miss | Mean forecast | Mean report |
|---|---|---|---|---|---|---|---|---|---|
| 1 | UN against N | 2024 | 57 | 17 | 12 to 5 | -0.7 / -0.7 | 2.5 / 2.6 | 7.5 / 7.4 | 8.1 |
| 1 | UN against N | fall 2026 | 37 | 19 | 11 to 3 | +0.7 / +0.1 | 1.7 / 1.9 | 6.0 / 5.4 | 5.3 |
| 1 | UN against N | both | 94 | 36 | 23 to 8 | -0.1 / -0.4 | 2.1 / 2.2 | 6.9 / 6.6 | 7.0 |
| 1 | U against N | 2024 | 57 | 17 | 10 to 6 | -0.6 / -0.7 | 2.0 / 2.6 | 7.5 / 7.4 | 8.1 |
| 1 | U against N | fall 2026 | 37 | 19 | 8 to 5 | +1.2 / +0.1 | 1.8 / 1.9 | 6.5 / 5.4 | 5.3 |
| 1 | U against N | both | 94 | 36 | 18 to 11 | +0.1 / -0.4 | 1.9 / 2.2 | 7.1 / 6.6 | 7.0 |
| 1 | U against R | 2024 | 48 | 14 | 7 to 6 | -0.3 / -0.3 | 2.0 / 2.5 | 8.6 / 8.6 | 8.9 |
| 1 | U against R | fall 2026 | 31 | 17 | 4 to 10 | +1.7 / +1.0 | 2.0 / 1.6 | 7.4 / 6.8 | 5.7 |
| 1 | U against R | both | 79 | 31 | 11 to 16 | +0.5 / +0.2 | 2.0 / 2.2 | 8.1 / 7.9 | 7.7 |
| 2 | UN against N | 2024 | 47 | 12 | 8 to 3 | -0.7 / -1.2 | 2.3 / 2.9 | 6.0 / 5.5 | 6.7 |
| 2 | UN against N | fall 2026 | 38 | 18 | 7 to 7 | +1.1 / +0.9 | 2.2 / 2.4 | 6.0 / 5.8 | 4.9 |
| 2 | UN against N | both | 85 | 30 | 15 to 10 | +0.1 / -0.3 | 2.2 / 2.7 | 6.0 / 5.6 | 5.9 |
| 2 | U against N | 2024 | 47 | 12 | 6 to 5 | -0.1 / -1.2 | 2.1 / 2.9 | 6.6 / 5.5 | 6.7 |
| 2 | U against N | fall 2026 | 38 | 18 | 6 to 7 | +1.2 / +0.9 | 2.1 / 2.4 | 6.1 / 5.8 | 4.9 |
| 2 | U against N | both | 85 | 30 | 12 to 12 | +0.5 / -0.3 | 2.1 / 2.7 | 6.4 / 5.6 | 5.9 |
| 2 | U against R | 2024 | 56 | 15 | 2 to 10 | +0.5 / +0.6 | 2.6 / 2.5 | 8.9 / 8.9 | 8.4 |
| 2 | U against R | fall 2026 | 30 | 16 | 3 to 5 | +1.8 / +1.4 | 2.6 / 2.4 | 7.4 / 7.1 | 5.7 |
| 2 | U against R | both | 86 | 31 | 5 to 15 | +1.0 / +0.9 | 2.6 / 2.5 | 8.4 / 8.3 | 7.4 |

**3. Without the warm rows, UN against N (no reading).** In a warm storm U is RRFS's own snow and says nothing about Utah's ratio: 9 of the 94 day-1 rows and 17 of the 85 on day 2, all but 2 of them this fall.

| Day | Where | Rows | Storms | Votes | Mean error | Median miss |
|---|---|---|---|---|---|---|
| 1 | 2024 | 57 | 17 | 12 to 5 | -0.7 / -0.7 | 2.5 / 2.6 |
| 1 | fall 2026 | 28 | 14 | 7 to 3 | +0.8 / -0.1 | 1.6 / 1.8 |
| 1 | both | 85 | 31 | 19 to 8 | -0.2 / -0.5 | 2.3 / 2.2 |
| 2 | 2024 | 45 | 10 | 6 to 3 | -0.7 / -1.3 | 2.3 / 3.0 |
| 2 | fall 2026 | 23 | 11 | 2 to 8 | +1.0 / +0.3 | 1.8 / 2.0 |
| 2 | both | 68 | 21 | 8 to 11 | -0.1 / -0.8 | 2.1 / 2.5 |

The day-1 votes keep their side, but the average's median miss is then no smaller than NBM's (2.3" against 2.2"). On day 2 this fall's votes turn to NBM, 2 to 8.

**4. By region and on bigger mornings, day 1, UN against N (no reading).** Utah here is Alta alone.

| Where | Rows | Storms | Votes | Mean error | Median miss |
|---|---|---|---|---|---|
| Utah | 24 | 12 | 8 to 2 | +0.9 / +0.9 | 2.4 / 2.6 |
| Jackson | 23 | 14 | 8 to 4 | -1.7 / -2.5 | 1.7 / 2.2 |
| Colorado | 47 | 10 | 7 to 2 | +0.1 / -0.0 | 2.2 / 2.1 |
| A member said 6"+ | 58 | 25 | 15 to 7 | +0.2 / -0.0 | 2.4 / 2.6 |

On the 6"+ mornings U alone went 11 to 10 against NBM, and 2 to 6 this fall. HRRR alone against NBM, all 94 rows: 19 to 15.

**5. All three averaged, looked at after the reading (no reading).** Aybars asked on Dec 23 whether a blend of all three fits. §20 has no such pair, and its result was already known when this was run, so no P value or lean is given: it is a lead, not evidence of the same kind as table 1. The mix is §11's own, a plain average, not fitted. HN = NBM and HRRR, UHN = all three; same rows and storms as UN against N.

| Day | Pair | Votes | 2024 | Fall 2026 | Regions joined | A member said 6"+ | Median miss |
|---|---|---|---|---|---|---|---|
| 1 | HN against N | 23 to 11 | 12 to 5 | 11 to 6 | 9 to 2 | 15 to 7 | 1.9 / 2.2 |
| 1 | UHN against N | 24 to 5 | 12 to 3 | 12 to 2 | 8 to 1 | 19 to 4 | 1.7 / 2.2 |
| 1 | UHN against HN | 21 to 11 | 13 to 4 | 8 to 7 | 6 to 3 | 12 to 8 | 1.7 / 1.9 |
| 1 | UHN against UN | 21 to 13 | 10 to 7 | 11 to 6 | 8 to 1 | 14 to 6 | 1.7 / 2.1 |
| 2 | UHN against N | 13 to 11 | 8 to 4 | 5 to 7 | 6 to 5 | 10 to 9 | 2.3 / 2.7 |

One day out all three together did best. Whether RRFS adds to HRRR and NBM is what §11's pair 3 asks, on the real charts; here it is 21 to 11, and 8 to 7 this fall. Two days out the votes show nothing against NBM.

**6. Mornings of 12" or more, day 1, looked at after the reading (no reading).** Aybars asked for these too. Too few to say anything about who is closer; most are from 2024. The first two rows pick mornings by a forecast, the last by the report, which favors whichever member runs higher.

| Mornings | Rows | Storms | 2024 / fall | UHN against N | Mean forecast, UHN / N | Mean report |
|---|---|---|---|---|---|---|
| A member said 12"+ | 18 | 11 | 15 / 3 | 7 to 4 | 14.2 / 14.3 | 12.3 |
| UHN said 12"+ | 11 | 9 | 8 / 3 | 5 to 4 | 16.6 / 16.8 | 14.1 |
| The resort reported 12"+ | 14 | 9 | 11 / 3 | 6 to 3 | 12.1 / 11.6 | 14.9 |

Of the 14 mornings that reported 12"+, UHN had said 12"+ on 6 and NBM on 5. Averaging does not fix the missed big days.

**What could still be wrong.**
- **The gain is far smaller than the vote count sounds.** A vote says which was nearer, not by how much. The median miss differs by 0.1" both periods together (0.1" in 2024, 0.2" this fall), well under the inch a resort reports in.
- **It may be averaging, not Utah's ratio.** Averaging in a second forecast tends to help, whatever the second one is. This test had no other average beside it, so it can't tell that apart from anything Utah's ratio adds. The pair that does bear on the ratio, U against R, showed nothing, and its votes sat on the side of RRFS's own snow on both days (11 to 16, 5 to 15).
  The plain HRRR and NBM average has also sat nearer than NBM the morning before, at the Collins stake and Steamboat, though not at Arapahoe Basin or Copper, and overall that was "not shown" ("Short range against NBM, same time").
  After this reading that average was looked at on these same 94 rows too: closer than NBM in 23 storms, NBM in 11 (table 5). It points to averaging as a likely part of the lean.
- **Six readings were tried,** this one and five others. The rule's P of 0.025 allows for two days, not six pairs and days. Six times 0.011 is 0.066. What speaks for it is that it was named the main one first.
- **Few separate storms.** With regions joined there are only 14 day-1 storms and 10 votes. Colorado's 32 rows of 2024 come from 4 storms.
- **The two periods are not alike.** 2024 is one run of a test version of RRFS; this fall is the mean of six members of a newer one. NBM was version 4 then and is version 5 now. The fall is early-season snow, Nov 2 to Dec 11.
- **This fall U ran high:** on day 1 it said 6.5" on average and 5.3" was reported, 1.2" too much (37 rows; NBM 0.1" too much). The average of the two was 0.7" too much.
- **It does not grade the Utah charts.** U is RRFS water at one ratio per hill, fitted to this December's charts. The real charts' ratio varies from storm to storm, mostly between 13.5 and 16.8 (§20), and our saved charts start after the last of these mornings.
- **When it is available.** At the 5 am resorts day 1 is the 12z run, which lands about 5 hours into the 24 it covers. So it speaks for an afternoon look, not the morning brief.
- **One morning is missing:** Alta, Jan 10 2024, day 1. NOAA's RRFS forecast files for that run (06z, Jan 9) exist, but their index files do not, and the fetch reads through the index (the log first said "file missing"; its wording was corrected by hand). By §20 the row is dropped for every member. The 7 other day-1 rows lost against NBM, and all 4 lost against R, had no resort number, or an estimated one.
- **Day 2 has gaps of its own.** Alta's 2024 day 2 has no NBM (16 rows), so 2024 has no Utah row against NBM. At the other four, hours 36 to 48 use NBM's 6-hour totals, which do not always equal its hourly ones: over 0.25" apart in 9 of 200 checks by the author and 3 of 40 by the reviewer.
- **The date on a report.** That a report's date is the morning it was posted was checked at Alta only and is assumed at the other four. Steamboat's number is its mid-mountain headline; the forecasts are read near its summit, the same for every member.

**Against this page's earlier statements:** nothing needs rewording. U running high this fall fits "RRFS and HRRR water this fall", whose winter check (Jan 2) is untouched. As with HRRR, nothing here lets a brief say that RRFS, or its average with NBM, beats NBM.

**Next (§20's one follow-up).** Say the hint at the Jan 3 short-range review. §11's live test, on the real charts, decides; nothing in it changes.

## The 15-day snow chart past day 8 (PLAN §21; Dec 24 2026)
**What it changes for Aybars: through day 13 the app's 15-day chart needs no extra discount for being far out. On average over six winters its amounts ran neither high nor low, and big storms came about as often as its members said, though single storms missed widely. It gets vaguer with distance by itself: fewer members agree on a storm, and the averages drift toward a usual stretch. When about 4 in 10 members showed a big storm 9 to 11 days out, it came about 5 times in 10,
against 2 in 10 for the time of year. The weak part is the day: where one stood out past day 8, it was the snowiest about 3 times in 10. No correction needed changing for distance; the European's was then set at the cell the chart reads (item 5).** "Big" is 18" in three days at Alta and 12" at Jackson. Water at two gauges, not inches; the European and American ensembles, not the AI one; days 14 and 15 can't be tested.
Rules and scorer reviewed at fb0b577, five errors fixed at 66854c7, both before any forecast past day 8 was set beside a gauge; one run. Table: `research-data` `ensembles/plume15.md`. Run: `research/plume15.py score DATA OUT --reviewed`; items marked "after the result": `plume15.py after DATA`.

**1. The verdict: how much of a departure from usual came true (finding, under §21's reading rules).** Six winters, 2020-21 to 2025-26, two places, three-day totals. 100% means that when the chart's average showed 2" of water more than usual, 2" more fell on average.

| Days ahead | Reading | Came true (95% range) | Alta / Jackson | 2020-23 / 2023-26 | The chart's own factors, 2023-26 | Average miss against quoting a usual three days: Alta / Jackson | Windows / 10-day blocks |
|---|---|---|---|---|---|---|---|
| **9 to 11 (main)** | **Signal, not shown overstated** | 103% (89 to 117) | 103 / 103% | 101 / 105% | 109% (88 to 128) | 23 / 18% smaller | 1,679 / 85 |
| 11 to 13 (supporting) | Signal, not shown overstated | 104% (84 to 123) | 106 / 101% | 114 / 96% | 100% (72 to 125) | 14 / 11% smaller | 1,679 / 85 |
| 6 to 8 (known, to compare) | Signal, not shown overstated | 101% (91 to 111) | 101 / 101% | 104 / 99% | 102% (89 to 117) | 39 / 30% smaller | 1,679 / 85 |

- **Honest is not the same as sharp.** The share that comes true holds with distance; the skill falls by more than half, as the average miss shows. The chart's average swings 0.66 as widely as the gauge at days 6 to 8, 0.49 at 9 to 11 and 0.38 at 11 to 13.
- Set against other winters' gauges the same sum gives 4, 6 and 9% where 0 is expected, so the shares may be a few points too high. No range comes near those numbers.
- **On average is the point.** The usual outcome sits under the average, because a few big storms carry it: at days 9 to 11, forecasts a little above usual (1.0 to 1.25 times) had half their outcomes under 0.81 of usual (the reviewer's count).
- One ensemble alone holds a little less: European 93 and 96%, American 87 and 82% (days 9 to 11 and 11 to 13; descriptions; every range includes 100%).

**2. When the chart shows a big storm (a supporting reading; below the first table, descriptions).** 25% of the members or more had it.

| Days ahead | Reading | Members that had it | It came (over usual, 95% range) | Usual for the date | With the chart's own factors, 2023-26: members / came / usual | Windows / blocks |
|---|---|---|---|---|---|---|
| 9 to 11 | Means something; about as often as said | 40% | 47% (1.8 to 2.5 times) | 22% | 40 / 49 / 21% | 519 / 69 |
| 11 to 13 | Means something; about as often as said | 36% | 39% (1.5 to 2.0 times) | 22% | 36 / 44 / 21% | 543 / 74 |
| 6 to 8, to compare | Means something; about as often as said | 49% | 50% (2.0 to 2.6 times) | 22% | 49 / 55 / 21% | 515 / 63 |

Separate storms at 25%+ (5 days apart): Alta 71, Jackson 55, in both late windows. "As often as said" means no gap was shown; at days 9 to 11 with the chart's own factors storms came somewhat more often than said (1.23 times, 1.01 to 1.45; no reading), but on the winters those factors were set on: on 2020-23 the same factors gave 40% said, 37% came (the reviewer's count). By share of members, days 9 to 11, said and came: Alta 32 / 43%, 48 / 50%, 69 / 68%; Jackson 32 / 40%, 48 / 49%, 65 / 69% (that last one 13 windows).
**By winter (after the result), days 9 to 11, members / came:** 2020-21 38 / **11%** (47 windows; usual 24%), then 38 / 46, 42 / 53, 41 / 56, 42 / 56 and 40 / 42%. So "as often as said" is a six-winter average, and one winter was far off it.
**In measured snow (after the result, a description):** at Alta's stake 18"+ in three days came 42% of the time when 42% of members had it (303 windows, 71 storms, days 9 to 11) and 35% when 37% did (330 windows, 71 storms, days 11 to 13), against 20% usually. **But the highest odds came in low in inches:**

| Alta, 18"+ at the stake: members / came (windows, blocks) | 25 to 40% | 40 to 60% | 60%+ |
|---|---|---|---|
| Days 9 to 11 | 32 / 39% (162, 62) | 48 / 43% (103, 44) | 69 / **50%** (38, 18) |
| Days 11 to 13 | 31 / 28% (228, 71) | 47 / 49% (85, 38) | 68 / **47%** (17, 8) |
| Days 6 to 8, to compare | 31 / 30% (103, 53) | 50 / 48% (96, 51) | 74 / 66% (99, 35) |

**One-day odds of 0.22" of water, about 3" of snow, days 9 to 13 (after the result):** said and came close up to 60% of members at Alta (32 / 33%, 48 / 51%), then a little high (69 / 63%); close up to 40% at Jackson (32 / 29%), then high (47 / 41%, and 67 / 51% on 80 place-days).

**3. The day (a supporting reading; its table is a description): the day means something, but not much more than a lean.** Where one day of 9 to 13 stood out (1.5 times the average of the five or more; 555 of 1,677 runs, 85 blocks), it got 1.59 times an average day's water (1.40 to 1.78), so it passes §21's line of 1.5 only just.

| Days 9 to 13, the named day's average (after the result) | It was the wettest of the five (by luck) | It or a day beside it (by luck) | None of the five days got 0.10" | Runs / storms |
|---|---|---|---|---|
| Any | 28% (14%) | 47% (32%) | 30% | 555 / 109 |
| 0.22"+ of water, about 3" of snow | 32% (16%) | 56% (37%) | 18% | 354 / 100 |
| 0.50"+, about 7" | 41% (18%) | 64% (41%) | 8% | 97 / 45 |

Where no day stood out, the biggest column was the wettest day 21% of the time, no better than chance (the reviewer's count). The run's own page leaves the dry stretches out and gets 40% and 68% (luck 20 and 46%). The table counts them, because nobody knows ahead whether it will be dry. At days 4 to 8 the named day got 2.07 times an average one and was right 51% of the time on the page's count.
**The Dec 24 read called January 2 "solid" as a day, nine days out. The record supports "the likeliest day", not "solid".**

**4. The ranges (a supporting reading): about right.** "Possible" (8 in 10) held 77% of 15-day totals (74 to 81) and 76% of days 9 to 13 (73 to 79); "likely" (half) held 46% (43 to 49) and 47% (44 to 51). 1,669 and 1,677 runs, 43 blocks of 20 days. These 95% ranges are themselves too narrow (§21).
One ensemble's bar alone held a little less: 70 to 72% and 45 to 47% (a description). The totals here stop at day 13. The chart's 13-day average missed by 0.95" of water where a usual total missed by 1.66".

**5. The factors (a supporting reading): none changes under the rules.**

| Place, ensemble | Past day 8, over days 6 to 8 | The cell the chart reads, over the point its factor was made at | On the chart | The same recipe at the chart's cell |
|---|---|---|---|---|
| Alta, European | 1.00 (0.90 to 1.11), not settled | **0.91 (0.89 to 0.92)**, not settled | 2.76 | 3.14 |
| Alta, American | 1.01 (0.90 to 1.11), not settled | 1.02, holds | 2.35 | 2.36 |
| Jackson, European | 0.96 (0.87 to 1.07), not settled | 1.09 (1.08 to 1.10), holds | 1.36 | 1.29 |
| Jackson, American | 0.98 (0.88 to 1.09), not settled | 1.00, holds | 1.18 | 1.23 |

- Past day 8 no factor was shown to drift: every one is within 4% of 1, and "not settled" only means the range was a little wider than 10%.
- **The European at Alta is read at a drier spot than its factor was made for,** by 9%, just inside §21's 10% line, so the chart's European row probably shows a tenth or so too little there. A mismatch, not weather; fixed the same evening (next paragraph).
- **The AI ensemble** put out 0.87 of the regular European's water at Alta last winter (0.79 to 0.94; "needs its own") and 0.95 at Jackson (holds), but 1.05 and 0.98 this fall, on the versions running since May. This fall disagrees, so by the rule it keeps the European's factor.

**The European's factor after the fix (Dec 24, chosen after the result; descriptions, `plume15.py after`).** The chart's factor over the cell ratio above: Alta 2.76 is now 3.05, Jackson 1.36 is 1.25, and the AI ensemble borrows both. The American's stand. This fall's runs, on the version in use since May, show the same mismatch (0.92 and 1.11, forecasts only).

| The European row alone, days 9 to 11: its water over the gauge's / average miss of three days | Before | After | Windows |
|---|---|---|---|
| Alta, 2020-23 (in neither factor) | 0.92 / 0.57" | 1.02 / 0.58" | 417 |
| Alta, 2023-26 | 0.87 / 0.64" | 0.96 / 0.64" | 421 |
| Jackson, 2020-23 (in neither factor) | 1.15 / 0.33" | 1.05 / 0.32" | 420 |
| Jackson, 2023-26 | 1.07 / 0.38" | 0.98 / 0.37" | 421 |

- **It takes out a steady lean and nothing else.** Single storms miss by as much as before. Days 6 to 8 and 11 to 13 say the same. At Jackson the older, coarser version (2020-23) had no such mismatch (1.00), so that row says the new level fits, not that the mismatch was there.
- **The lean itself moves from winter to winter:** Alta's European needed 2.4 (2020-21) to 3.6 (2024-25), and 2.5 last winter, when the old number was already too high.
- **On the 12z 12/24 run** Alta's European 15 days go from 68" to 76" (likely 51 to 88" becomes 56 to 97"), the AI's from 71" to 78", Jackson's from 50" to 46" and 43" to 39". January 2 at Alta goes from 18" to 20", and the members with 18"+ on January 2 to 4 from 60% to 64%: still about even odds.
- **Beside Utah's own ensemble the gap grows.** By 5 pm on January 2 its European average at Alta is 24" (00z 12/24); the chart's was 43" and is 47" (12z 12/24). The American: 37" and 42". Past gauges back the chart's water, not its inches; Utah's has not been graded, so why they differ is open (`IMPROVE.md`).

**What could still be wrong.** Water at two gauges; the chart's snow ratio adds its own error, and in measured snow at Alta the highest odds came in low (item 2). Nothing here grades the AI ensemble past its water, and it is a third of the chart. ECMWF's ensemble changed in May 2026 and no tested winter has that version. 00z runs only. The factors were set on the same winters. Six winters hold about 70 big-storm signals at Alta and 55 at Jackson,
and item 1's ranges run 14 to 20 points either side, so a gap of that size could hide. Phillips Bench is about 6 miles from the Bowl.

**Against earlier statements:** `pipeline/app_radar.py`'s header said measured snow came in softer than the shares at days 6 to 8 (64% when 76% said so, Alta, three winters). That stands: over six winters, at 60%+ of members, 74% said and 66% came.

**Proposal to Aybars (one; drafted in the same PR, `pipeline/SCAN.md` "Next 15 days" and the chart's own line).** Take no extra off the chart for distance through day 13, quote its three-day big-storm odds (the report now prints them, on the two ensembles tested), name a day past day 8 only where one stands out and then with its record, and give nothing extra on days 14 and 15 or on the AI ensemble alone.

## Why our European reads twice Utah's at Alta, and should an Alta total start higher? (PLAN §22; Dec 24 2026)
**What it changes for Aybars: from January 1 to April 10, start an Alta storm total a tenth above the middle of Utah's two lines, 3 to 9 mornings out: 15" becomes 16.5". November and December stay as Utah draws them.**
**The whole season is settled by the rule fixed beforehand: "Closed: Utah's middle stays the start".** The middle did read low over six rebuilt winters (62% of reports beat it, 56 to 67), but raising it brought them nearer half in 3 winters of 6, where the rule asks for 4.
**Split after the result, the two halves of the winter read differently (that they differ is not shown).** From January to April 65% of reports beat Utah's middle (58 to 70), and the same rule reads "Raise it" at all five levels tried with a ratio for each day, at four of five with one ratio. In November and December it was 54% (44 to 63), and raising made the miss no smaller. The months and the tenth were both chosen after looking, so taking it overrode the rule: Aybars's yes on a decision card, Dec 24.

**The gap itself.** To 5 pm on January 2 our European said 47" (12z 12/24) and Utah's 24" (00z 12/24): times 1.33 for a wetter run, times 1.77 for water, times 0.85 for the snow ratio (ours was the denser), all at the one cell the chart reads. The chart has since come down 10% (43"; next section).
The water part is a correction we make and Utah doesn't: we multiply the raw European by about 3 at Alta to match the stake's gauge, and Utah's terrain step multiplies it by 1.66 over the fall (1.72 on this run at that cell).

**The first run: one snow ratio for every storm.** It read "Raise it", only just. 4,141 storm totals (Utah's rebuilt middle at 5"+; 2 or 3 mornings, 3 to 9 out) in 80 ten-day blocks, six winters, inches at the Collins stake. Ranges are 95%. `research-data` `utah-level/score.md`.

| | Utah's own middle | Raised |
|---|---|---|
| Reports above it (half is right) | 57% (51 to 63) | 51% (45 to 57) |
| Average miss | 7.6" | 7.6", smaller by 0% (-3 to 3) |
| Nearer half, by winter | | 4 of 6, the fewest that passes |
| The start over what fell, on average | 0.79 | 0.89 |

- **The result turns on Utah's ratio** (re-run after the result, `after`; found by the reviewer). With its ratios since December 10 (15.1 and 16.1) instead of the whole fall's, 52% (46 to 58) of reports beat Utah's middle, the raises are 0.98 to 1.08 by winter, it misses by more, and the reading would be "Leave it: Utah's own start is not shown low". With November's (12.5 and 13.4): 63%, and 1.19 to 1.30.
- **The shortfall is mostly in how far the big falls run past the start.** Utah's middle holds 79% of the snow on average, yet only 57% of reports beat it. This is not a lean in its big forecasts: at 15"+ it held 85%, at 5 to 10" 74%.
- **It moves with the winter.** Reports beat Utah's middle 62 to 68% of the time from 2022 to 2025, 53% in 2020-21, 46% in 2021-22 and 38% last winter, when raising would have made the miss 7.5" instead of 6.9". Last winter's snow was unusually dense.
- **All three sizes passed the size check** (53, 62 and 58% above Utah's own; 49, 55 and 50% raised), and splits read like the rest (57%, 50% raised).

**Each line alone, and our chart's water** (written after the result, no reading; `utah_level.py after`). The chart's rows are its water factors at one ratio, 12 to 1, not its own snow.

| | Reports above it | It over what fell | Average miss |
|---|---|---|---|
| Utah's European | 65% (59 to 70) | 0.66 | 8.2" |
| Utah's American | 50% (44 to 56) | 0.92 | 7.8" |
| Utah's middle | 57% (51 to 63) | 0.79 | 7.6" |
| The chart's water, European | 46% (40 to 53) | 0.97 | 7.9" |
| The chart's water, American | 43% (38 to 48) | 1.05 | 8.0" |
| The chart's water, middle | 44% (37 to 50) | 1.01 | 7.7" |

- **Utah's European alone is the low one,** and its American is already at the middle: another reason to use the middle of the two and never one alone.
- **Our chart's water, at 12 to 1, matches the stake over the six winters together** (partly by construction: its factors were set on three of them), not winter by winter (0.86 to 1.43). 44% of reports beat it, mostly for 2021-22 and last winter.
  The chart makes its own snow ratio, tested in the next section and cut by 10%; its inches days ahead are not graded.
- **At this range the water is the problem, not the snow ratio.** Giving each storm its measured ratio takes the average miss from 7.5" to 7.2"; the stake's own water at one ratio takes it to 4.4". (Each scaled by its own best number.)

**Settling it: each past storm with Utah's ratio for its own weather** (§22, "Settling it"; `utah-level/settle.md`). The first run would have flipped on another month's ratio, so the ratio was rebuilt day by day from Salt Lake City's soundings. 3,850 totals, 81 blocks.

| Utah's level | Reports above its own middle | Average miss, own / raised in full | The raise with the smallest miss |
|---|---|---|---|
| times 0.95 | 64% (59 to 70) | 7.61" / 7.13" | 1.28 (1.16 to 1.41) |
| As measured | 62% (56 to 67) | 7.36" / 7.08" | 1.22 (1.10 to 1.33) |
| times 1.05 | 59% (53 to 64) | 7.16" / 7.02" | 1.16 (1.05 to 1.27) |

- **Low is shown at all three levels,** and at 9% either side.
- **The full raise is not.** It brought 2022-23, 2023-24 and 2024-25 nearer half and pushed 2020-21, 2021-22 and last winter past it (to 46, 37 and 38%). Its average miss was smaller or the same in five of the six, but the rule reads the share.

**By part of the winter** (after the result; the reviewer spotted it; `utah_level.py steps`, the same rules and code; a total belongs to its first morning's month).

| | January to April | November and December |
|---|---|---|
| Totals / ten-day blocks | 2,838 / 57 | 1,012 / 29 |
| Totals that share no morning, at most | 169 | 68 |
| Reports above Utah's middle, each day's ratio | 65% (58 to 70) | 54% (44 to 63) |
| The same, one ratio | 62% (55 to 68) | 45% (35 to 55) |
| The rule's reading, each day's ratio, levels 0.91 to 1.09 | "Raise it" at all five | "Leave it" at all five |
| The same, one ratio | "Raise it" at four; not at 1.09 | "Leave it" at all five |
| The raise with the smallest miss, each day's ratio / one | 1.28 (1.14 to 1.39) / 1.21 (1.06 to 1.38) | 1.03 (0.87 to 1.29) / 0.88 (0.74 to 1.10) |

- **Five of six winters beat the middle more than half the time from January** (55, 47, 68, 72, 72 and 64%, from 2020-21).
- **That the two halves differ is not itself shown:** their ranges overlap by day, and November and December have half the blocks.

**A tenth from January to April.** Smaller than either rebuild's best raise, because the level is known to about 9% and the size was picked after looking.

| Raised by a tenth, January to April | Each day's ratio | One ratio |
|---|---|---|
| Reports above it (half is right) | 59% (53 to 65), was 65% | 56% (49 to 63), was 62% |
| Average miss | 7.48" to 7.14", smaller by 4.5% (2.3 to 6.3) | 7.74" to 7.52", smaller by 2.8% (0.5 to 4.8) |
| Winters it missed by less | 5 of 6; 2021-22 worse by 0.1" | 5 of 6; 2021-22 worse by 0.3" |
| 18"+ falls it had at 18"+ | 42%, was 32% | 37%, was 28% |
| Its 18"+ starts that came | 82%, was 85% | 74%, was 77% |

A tenth all season gains less (3.3%, 1.1 to 5.0; by one ratio 1.3%, -1.0 to 3.2) and gives some of it back in November and December (-0.5% and -3.2%).
The real charts are neither column: one ratio ignores each storm's weather, and the day-by-day column knows the weather that came, which Utah's forecast doesn't. We expect the truth between them; nothing here shows it.

**Taken by Aybars, Dec 24: the tenth from January to April 10, at Alta only.** For: those months read low in both rebuilds, it misses by less in both, and it catches more of the big falls. Against: it overrides a fixed rule on a cut made afterwards, and the gain is small (a third of an inch on a 7" miss).
Built as a trial (`pipeline/fam_total.py`; the card "Alta's start, January to April"), checked on January's charts and read against this winter's reports on Apr 30 (`TODO.md`).

**What could still be wrong.** Utah's past charts are rebuilt, not kept, and the level behind them was measured this fall, to about 9%. **No Utah chart from January to April has been seen:** a level higher by more than that in those months would shrink the lean or remove it, and January's charts will tell. Salt Lake City's soundings are 25 miles from Alta. 00z runs and the Collins stake only. ECMWF's ensemble changed in May 2026.

## The 15-day chart's snow ratio at Alta (PLAN §23, Dec 24 2026)

**What it changes: the chart's inches at Alta come down 10%, for every model.** Utah's formula, run on the stake's own water, made more snow than the stake measured. *Finding* under §23's rules, fixed and reviewed before the run (commit 64f4744); scored once. The formula is close on days under an inch of water (0.98 of its snow, taken together) and runs high on wetter ones, which carry the totals.

| Winter | Storms | Snow at the stake | The formula's | Trim it needed | Trim from the other four | Average miss a storm: formula / trimmed / one fixed ratio |
|---|---|---|---|---|---|---|
| 2021-22 | 21 | 368" | 447" | 0.82 | 0.91 | 4.9 / 3.9 / 5.2" |
| 2022-23 | 25 | 808" | 801" | **1.01** | 0.85 | 5.9 / 5.9 / 10.1" |
| 2023-24 | 23 | 596" | 685" | 0.87 | 0.91 | 4.7 / 3.3 / 4.8" |
| 2024-25 | 20 | 494" | 553" | 0.89 | 0.90 | 4.0 / 3.1 / 5.6" |
| 2025-26 | 17 | 292" | 363" | 0.81 | 0.91 | 4.6 / 3.4 / 7.1" |
| **All** | **106** | 2,558" | 2,849" | **0.90** (95% 0.86 to 0.94) | | **4.9 / 4.0 / 6.6"** |

All five conditions held: 10% off is past the 5% line; the range leaves out 1; the two winters after everything the formula was fitted on say 0.86, the three before 0.92; the held-out miss fell in five winters of five (by 0.08" in 2022-23, the snowiest, which needed no trim); balloon weather says 0.92 (0.88 to 0.98; 102 storms) and the density column's water 0.92 (306 of 316 days).

**Beside it (descriptions).**
- **The formula earns its place.** One fixed ratio for every storm missed by 6.6", more than the formula with or without the trim. So nothing of our own is needed in its stead.
- **Where it runs high:**

| Water at the stake in the day | Days | The formula | The stake |
|---|---|---|---|
| 0.1 to 0.3" | 81 | 13.2 | 13.6 |
| 0.3 to 0.6" | 86 | 14.2 | 13.9 |
| 0.6 to 1" | 70 | 12.9 | 12.4 |
| 1"+ | 79 | **11.7** | **9.7** |

- **The middle storm** got 0.88 of the formula's snow; the stake beat the formula in 24% of storms and the trimmed one in 42%.
- **This fall,** 7 storms, seen before in another form and not counted: 0.86.

**What could still be wrong.** One number takes 10% off light days too, where the formula was about right, and still leaves the wettest days a little high (10.5 to 1 against 9.7). The winters moved from 0.81 to 1.01, so a single winter can miss by a tenth either way. The weather was GFS in its first hours; a model that runs cold or warm two weeks out adds its own error. The water was the stake's own, so this grades the ratio, not the chart.
The winters were not strictly blind (§23, "Seen before these rules").

**A sixth winter, after the result (a description; the balloon weather reaches back to it, GFS's does not).** 2020-21, 20 storms, needed no trim: 1.04 on balloon weather, 1.01 once put on GFS's level (the balloon's formula ran 3% lower over the five winters). There the 10% would have made the average miss worse, 2.9" to 3.9".
All six winters say 0.91 (0.87 to 0.96), so the 10% stands, but **two winters of six, 2020-21 and 2022-23, needed none**: it is right on average, not every winter. (Tested the same night: next section.)

**On the 12z 12/24 run** Alta's three-ensemble average goes from 73" to 66" in 15 days (likely 57 to 89" becomes 51 to 80"), the European's January 2 from 20" to 18", and the members with 18"+ on January 2 to 4 from 64% to 57%, European and American. By 5 pm on January 2 the European is 43" (47" before) beside 24" on Utah's own page (00z 12/24). Jackson doesn't move.
The chart's snow ratios at Alta come down with the inches, so more days read "dense": of its days with 1"+ of snow, 3 dense and 2 light become 5 and none. That fits the wet days; on a light day the ratio shown is now about a tenth low.

## What Utah's snow ratio misses at Alta: a bend with temperature (PLAN §24, Dec 24 2026)

**What it changes (live since Dec 25, PR 229; it reopens the 10% of PR 225 hours after it merged, on Aybars's "we gotta go deeper here"): the chart's flat 10% off at Alta gives way to a correction by temperature for a run's first 84 hours.** Utah's ratio falls in a straight line as it warms. Alta's snow doesn't: it is fluffiest with about -18 to -14 C (0 to 7 F) 400 m above the stake, beats the line by most near -14.5 C (6 F), and by -7 C (19 F) is denser than the line says. *Finding*: one shape, picked on 13 winters, held on seven winters set aside and on the chart's own weather in two more. Rules fixed and reviewed first (9fb3f67, cd3f840), forms frozen in fd05f32, each read made once.

| 400 m above the stake | Boards | The stake | Utah's formula | With the bend |
|---|---|---|---|---|
| colder than -18 C | 33 | 14.1 | 19.0 | 16.5 |
| -18 to -16 | 54 | 19.2 | 17.3 | 17.8 |
| -16 to -13 | 129 | 17.7 | 15.4 | 17.6 |
| -13 to -10.5 | 148 | 14.2 | 13.7 | 14.4 |
| -10.5 to -8 | 185 | 11.7 | 12.1 | 11.4 |
| -8 to -6 | 125 | 9.0 | 10.1 | 8.7 |
| -6 to -4 | 70 | 7.9 | 9.2 | 7.8 |
| warmer than -4 | 54 | 5.6 | 7.1 | 6.0 |

Inches of snow per inch of water, the seven set-aside winters only, 12-hour boards. (Quick scripts behind the descriptions here: project files, `alta-ratio/checks/`.)

**The reads.**

| Average miss a storm | 13 tuning winters, each left out in turn (312 storms) | 7 set-aside winters (173) | GFS weather, 2024-25 and 2025-26 (37) |
|---|---|---|---|
| Utah's formula as published | 3.58" | 2.77" | 4.30" |
| with one trim for all storms | 3.48" | 2.83" | 3.17" (the live 10%) |
| **with the bend** | **2.97"** | **2.31"** | **2.51"** |
| with the bend and the amount of water | 2.72" | 2.02" | not read |

- **Set aside: HOLDS.** 18% smaller than with one trim (95% 10 to 25%), closer in 7 winters of 7. Against the formula as published 17% (8 to 24%), 7 of 7. On the 62 storms of 18"+ the miss goes from 4.4" to 3.7".
- **The chart's weather: PASSES,** closer in both winters (2.4 against 3.1", 2.7 against 3.3"). The live 10% was fitted partly on these two winters and the bend was not, which favors the 10%.
- **The formula** at Alta: Utah's ratio times 0.845 at -20 C and colder, 1.192 at -14.5, 0.847 at -7 and warmer, the log of the factor straight between; on GFS weather times 0.94 for the level.

**The loop.** Twelve changes, one at a time; the bend was the only one kept. Not kept: the bend read at the stake, 800 m or 1,500 m; a second bend at 2,400 m; new wind weights; humidity; wind direction; unstable air; day or night board; time of year; snow already on the board (`alta_ratio_fit.py loop`; two near misses in §24).

**Why some winters needed no trim.** Mostly chance: the 13 winters differ by 0.058, and the same storms dealt out at random differ by 0.049 or so (as much or more in 18 deals of 100). The rest leans on temperature: a mild winter has more of the snow the straight line overdoes. On the seven older winters one trim did slightly worse than none, so **the flat 10% was treating a symptom.**

**Heavy boards and settling.** The bend alone still makes 1"+ boards 9.8 to 1 where the stake has 8.3 (tuning winters: 10.5 and 9.1). At the same temperature each doubling of water gives 8% less snow per inch (95% 6 to 11%), 6% (3 to 9%) with Snowbird's gauge as the amount, so it isn't the stake's own water error. A term for it held too: 13% smaller again, 7 of 7.
Settling on the board is the natural suspect, and Aybars is fine leaving that out, so it is not in the proposal. **But settling isn't shown to be the reason.** A standard settling law explains about 1% per doubling, not 8%; its constants are uncertain by several times. Snow that fell early in a board ought to be denser; the data can't say (the 95% range runs from well below nothing to several times the law's 8%). Heavier rime or broken crystals in hard snowfall would look the same. **The cost of leaving it out:** on half days with an inch or more of water the chart would read about 15% above the stake (18% on the set-aside winters, 32 boards; 15% on the others, 105).

**On forecast temperatures: FADE.** The chart reads the bend on temperatures up to 15 days old, so both forms were run on ECMWF's past forecasts (WeatherBench 2, winters 2016-17 to 2021-22, 140 storms; rules in 6aaa998 and its review's fixes, before the one read). The stake's water, the balloons' wind, the forecast's temperature.

| The run was | Flat trim | With the bend | Gain (90% range) | Winters closer | Temperature off by |
|---|---|---|---|---|---|
| that morning's | 3.43" | 2.80" | +18% (+11 to +25%) | 5 of 6 | 0.7 C |
| about 3 days old | 3.37" | 2.81" | **+17% (+9 to +24%)** | 5 of 6 | 1.1 C |
| about 6 days old | 4.46" | 4.55" | -2% (-9 to +4%) | 2 of 6 | 3.7 C |
| about 9 days old | 4.15" | 4.35" | -5% (-11 to +1%) | 3 of 6 | 4.5 C |

By the rule set first, the bend is proposed for a run's first 84 hours only, and the flat 10% after. All snow added up is the same either way at every lead (within 3% of the stake's), so what is lost at days 6 and 9 is the single storm, not the average. A single run held to the date is harsher than the chart's members, each with its own storm's temperature; days 4 and 5 were not read.
**The price is a seam.** A storm's inches can change as it comes inside 84 hours with nothing new in the forecast: up to a quarter more near 6 F, a tenth less when mild. The chart's note says so.

**What could still be wrong.** One stake, and a balloon twice a day in the valley some 35 km away. The bend was drawn after looking at the tuning winters; the set-aside read answers that, not whether it holds at another mountain. The lead test is ECMWF's single run, five of its six winters are tuning ones, and neither the American nor the AI ensemble was tried. The coldest boards (under -18 C) are few and still 17% too fluffy.

**On the 12z 12/24 run** (a test copy) little moves now: the 15-day averages at Alta go up by about 1" (European 68" to 69", European AI 70" to 71", American 60" to 61"), nearly all of it on December 25, from 3.9" to 4.5". January 2 and later stay as they are. Runs already on the page are restated from each step's own ratio, within 0.1" of a fresh read in the 15-day average on the one run where both could be made. The European single run is always read that way, since only its totals are kept.

## Can the 15-day chart's storm sizes and odds be made better? (PLAN §25, Dec 24 2026)

**What it changes: nothing on the chart, and it says where not to spend time.** Thirteen changes to how the chart turns the European and American ensembles into amounts and odds were tried one at a time on four winters, by rules fixed and reviewed first (scored once, commit 7b57cda). None was kept. For storms 3 to 11 days out none of them made it better by the 1% the rules asked (the nearest, counting the European more, gave 0.7%), and its miss is about what an honest chart would get by luck (below), so most of it looks to be the forecast itself.

| | The chart | Always quoting the usual | A chart whose odds were exactly right (invented gauges, 24 sets) |
|---|---|---|---|
| Size score, lower is better | 44.2 | 63.7 | 41.6, most sets between 38 and 45 |
| Big-storm odds score | 11.49 | 16.41 | 10.6, most between 9.6 and 11.7 |

The last column was worked out after the result, as a description: the chart sits inside what luck alone would do to an honest one.

**The tries** (gain over the chart, 95% range; winters better of 4):

| Change | Size | Winters | The odds' own change |
|---|---|---|---|
| **European counted more than American (0.7 to 0.3)** | **+0.7%** (0.1 to 1.4) | **4** | +1.7% |
| Four grid points for the one cell | +0.3% (-0.3 to 0.9) | 3 | 0 |
| Each member also a day early and late | +0.3% (0 to 0.6) | 3 | +0.5% |
| Members pushed apart by a tenth | +0.1% (-0.1 to 0.4) | 3 | +0.3% |
| A factor for each distance | 0 (-0.2 to 0.2) | 2 | +0.2% |
| Big amounts raised more | 0 (-0.5 to 0.4) | 3 | +0.1% |
| Yesterday's run counted in | -0.1% (-0.2 to 0.1) | 1 | -0.2% |
| A share of the usual mixed in | -0.2% (-0.4 to 0.1) | 0 | -0.3% |
| One factor to December, one from January | -0.2% (-0.7 to 0.2) | 0 | -0.3% |
| A factor by 500 mb wind direction | -0.5% (-1.5 to 0.4) | 0 | -1.4% |

More members alone lower the size score by up to about 1.3% (§25), so all of the shifted days' +0.3% could be that; yesterday's run and the share of the usual lost even with it.

| Change to the odds only | Odds | Winters |
|---|---|---|
| The mark for "big" moved | -0.2% (-1.8 to 1.1) | 2 |
| Pulled toward the usual | -0.3% (-0.7 to 0) | 0 |
| Stretched and shifted | -1.6% (-3.4 to -0.1) | 2 |

**The one near miss is the European.** Better in all four winters, and it missed the 1% bar. It is worth about 0.03" of the 2.7" size miss at Jackson over three days and 0.01" of 4.3" at Alta (water at 13.5 to 1). By the rules it is dropped, and it isn't worth a change on its own: today's chart also has the AI ensemble as a third, and nothing here says how much that should count.

**What it suggests for now.** Three things that looked worth building from earlier reads showed no gain for the amounts here: a factor by wind direction, one for each half of the season, one for each distance. Fitted on three winters, none of them made the fourth reliably better.
**It bears a little on Alta's tenth from January 1 (section above, §22).** In the ensembles' own water at Alta, after the chart's factors, what fell over what was forecast is 0.99 from January on and 1.00 before (a description, worked out after the result; by winter 0.81 to 1.11 and 0.56 to 1.38). So these four winters show no drying after New Year, but they could not see one of a tenth: January on over before is 0.99, 95% range about 0.75 to 1.37. The tenth rests on how Utah's own page reads, which this didn't test, and its Jan 23 and Apr 30 checks stand.

**The two winters set aside, 2022-23 and 2025-26, were not read.** With nothing kept there was nothing to check, so they stay as fresh as they were for the next round. This is the one step not done as §25 lists it.

**What it can't say.** The loop finds big faults only: on invented gauges a 30% error in half the season was found in 3 climbs of 12, and was worth about 1%. So small gains may be there, and would be small. Water at gauges, not inches; four winters; not the AI ensemble; two ideas untried (a scatter on each member's amounts, weights for three ensembles). Log, with each try's settings: `research-data` `ensembles/climb15.md`.

## Why big Alta storms look under-called: 33 wet storms against NBM (Dec 25 2026)

**A description, not a finding: the storms were picked by what fell, and no brief or rule changes.**

**For Aybars.** The storms NBM under-called share one thing: **it had too little water.** In all 14 the stake got at least a quarter more water than NBM said, typically about twice. In 11 of 14 the snow was also fluffier than NBM's, so both errors pushed the same way.
That shortfall is NBM v4's, on storms picked by what fell, so it must not be used as a factor on today's NBM (v5 since May 2026).
The six storms it called well lack that: their water was within about a fifth of NBM's. Ten other storms were also short on water by a quarter or more, but their snow fell denser than NBM had it, and that hid the miss.
**Warm northwest flow is not the usual case:** 2 of the 11 low storms with wind on file, against 1 of the 6 called well. The other nine came from the south-southwest to west.

| NBM's snow was | Storms | Snow, fell over NBM | Water, fell over NBM | Ratio, fell over NBM | Ratio at the stake | Water short by a quarter or more | Fluffier than NBM's | 700 mb wind, middle (range) | Temperature | Northwest |
|---|---|---|---|---|---|---|---|---|---|---|
| Low (1.5 times or more fell) | 14 | 2.25 | **1.94** | 1.30 | 12.2 | 14 | 11 | 20 kt (16 to 25) | -7.5 C | 2 of 11 |
| Between | 8 | 1.34 | 1.52 | 0.88 | 10.2 | 6 | 2 | 25 kt (19 to 31) | -8.2 C | 1 of 8 |
| Called well (0.8 to 1.25), the controls | 6 | 1.08 | **1.04** | 0.97 | 9.7 | 0 | 2 | 19 kt (16 to 32) | -5.5 C | 1 of 6 |
| High (under 0.8) | 5 | 0.74 | 1.45 | **0.54** | 6.5 | 4 | 0 | 28 kt (24 to 31) | -5.7 C | 1 of 5 |

Middle storm of each class. Source: `research/pick_alta_low.py`, which prints every storm; the wind ranges and the counts its summary lacks are recounts from that table. Rule, fixed before any storm was looked at: `cases/BACKLOG.md`, "Alta storms the forecasts under-called". Collins, three days, 2.2"+ of water, six winters. Northwest is a mean of 280 to 340 degrees. NBM's snow is hours 30 to 102 of the run dated the day before.

**What the table shows**
- **NBM's water was short in 29 of 33 storms** (middle storm 1.5 times), but not in every class alike: 14 of 14 low, 8 of 8 between, 4 of 5 high, and only 3 of the 6 called well.
- **Water separates low from called well; the snow ratio does not, though among storms short on water it mostly splits low from the rest.** Of the 24 storms short on water by a quarter or more, 14 look low and 10 don't. In the 10, every one fell denser than NBM had it; in the 14, 11 fell fluffier.
  Part of this is arithmetic, since snow is water times ratio.
- **A perfect ratio would not cure it.** With the stake's own ratio on NBM's water, 18 of 33 storms would still be low, against 14 now: the wrong ratio was hiding misses more often than making them.
- **Direction and temperature don't separate low from called well.** The low storms ran from 209 to 289 degrees and -2.8 to -12.6 C, the called-well from 230 to 285 and -3.5 to -10.5: the called-well lie inside the low on both.

**What the cases add**
- **In both new cases much of the missed snow came in light, moist northwest flow behind the front or low.** `utah-2024-03-23`: one Sunday of showers, wind about 17 kt, held 72% of NBM's shortfall. `utah-2025-03-03`: about 16" of storm 1's 25" fell after Monday afternoon in 13 to 19 kt, though Monday's daytime snow was missed too.
- **It was mostly upper Little Cottonwood's snow.** That Sunday by day Collins got 12.5", Solitude 4" and Spruces 3"; in storm 1 of 2025, 25" against 10" and 9". The NWS ranges held, or nearly did, at most places outside the canyon.
- **Two older cases, outside the pool, say it takes neither light wind nor northwest flow.** `utah-2020-02-05`: northwest at 41 kt, and Collins got 3.7 times the ensemble mean's water. `utah-2020-11-07`: light south-southwest wind, Collins 27" by 4 pm Sunday (21" of it in eight hours), three times the middle of Jim's 6–12". NBM was not checked for either.

**Does light wind explain it? No, not on this table.**
- **Against the controls it fails:** 20 kt in the low storms, 19 kt in the called-well. Of the 11 storms at about 20 kt or less, 6 were low, 3 called well and 2 between.
- **Speed doesn't go with the water miss at all** (rank correlation 0.02 over 30 storms). It goes with the ratio (-0.51): the windier the storm, the denser its snow against NBM's. So all five storms called high blew 24 kt or more. Seen after looking, and wind or warmth on its day could each be behind it.
- **Light *northwest* wind is not tested.** Seven storms averaged 270 degrees or more: the three at 16 to 19 kt were all low, the four at 24 to 32 kt were not. But all three are filed cases, two of them picked for being low; no called-well storm had light northwest wind to set beside them, and their water miss overlaps that of the four stronger ones (1.3 to 2.2 times against 1.0 to 2.0).
- **The table holds three-day means only.** The light flow in the new cases lasted a night or a day, and a mean can hide it: 2025's window averages 276 degrees across two storms.

**Built-in biases**
- **Picking storms because 2.2"+ of water fell makes any forecast look short.** Picked the other way, by what NBM called, Alta's days with 1"+ called, outside cold northwest flow, got 0.85" of snow for each inch called ("Four flow claims"). So this is no sign that NBM runs low at Alta in general.
- **"Low" guarantees a shortfall,** and the two new cases were chosen from it. They show how a miss happens, not how often.
- **33 windows are not 33 storms.** Six pairs sit one or two days apart, and a window can join two storms (2025-03-03 does: storm 1 was under-called, storm 2 was not).
- **One stake, one lead** (snow hours 30 to 102, water an hour earlier). On the run a day later 13 are low, but only 10 of the same 14, and 11 are called well.
- **Six winters of changing NBM versions,** none of them today's v5. The water shortfall is NBM v4's, measured on storms picked by what fell: don't use it as a factor on today's NBM (v5 since May 5 2026), whose six-hour water runs lower against its own hourly water than v4.3's did (`IMPROVE.md`, "Our NBM water changes meaning at 36 hours"). Low storms run from 5 of 10 in 2022-23 to none of 4 in 2025-26, and all 3 in 2020-21, which has no wind on file.
- **Six controls and 11 low storms with wind are few.** "Doesn't separate" means nothing large enough to see here.

**What would test it.** Storms picked by the *forecast*, then graded on what fell. One such test, of Alta's water in northwest wind on the winters 2004-05 to 2018-19 with an older American model, has since been scored (PLAN §26; the next section). NBM's winters of 2022-23 to 2025-26 stay closed to new Alta wind claims ("Two more Alta flow claims").

**How it fits the snow-ratio work.** The 10-to-1 item in `IMPROVE.md` and PR 229 (Alta's ratio by temperature) both fix the *ratio*, checked with the storm's own water. Neither touches a water miss.
Both are about our own numbers, not NBM's. They matter most for the "high" kind of storm, dense snow, where NBM's ratio was far too fluffy (12.5 against 6.5). On a storm where the water is short, a denser and truer ratio puts the total further under. The 15-day chart sets its water to the gauge on average, so this warning is for a number started from NBM's water.

**Proposal (nothing edited): one.** When the 10-to-1 item gets its rule, grade it twice on storms picked by the forecast: on the stake's water and on the forecast's. If it helps only on the first, it isn't ready for our calls, however right the ratio.

## Does the water run short at Alta in northwest wind? (PLAN §26; Dec 25 2026)

**For Aybars: almost nothing changes, and nothing about a big storm.** On fifteen older winters a global model did miss extra water at Alta when it forecast northwest wind warmer than -10 C: 1.16 times what other winds got for the same forecast.
- **That is small:** about a tenth of an inch of water, or an inch of snow, a day, against other winds in this model.
- **Looked at after the result, it sits on the light days.** Where the model had half an inch or more (half an inch of its water is about 8" of snow at the stake) nothing is seen: 1.02, and it could be anything from 0.87 to 1.17. Days above an inch of its water are too few (4) to say.
- **It is less firm than "shown" sounds:** Snowbird's gauge next door gives 1.06 (0.93 to 1.20), which could be nothing, and without winter 2018-19 it would just have missed the bar.
- **It is shown for one day's water only.** Storm totals did not clear the bar, so it gives no reason to raise one.
- **NBM was not tested.** Nothing here says it is low, on any northwest wind.
- **Colder northwest days: not shown.** They had the same index, but on the biggest forecast days the lean went the other way (0.89, only 12 storms). The named reason to go above NBM on cold northwest days stands on its own test (§12), neither helped nor hurt.

**What was asked (Aybars, Dec 24: "run some hill climb loops on the relevant goals").** §12's look at NBM left an idea: on warmer northwest days the missed water goes with the wind, the extra fluff with the cold. This asks it of 2004-05 to 2018-19, in NOAA's GEFSv12 reforecast, control run, a day ahead, sorted by its own *forecast* wind.
Rules and code were reviewed by another model before any score (wording last changed at d0753a3, no rule that decides an outcome). Scored once and rerun, identical: `research-data` `alta-low-flow/score.md`. The **index** is the water that fell over what other-flow days' rates say should have, for forecasts of the same size; 1.00 is no difference. It holds on days the model had 0.10 in or more.

| Rule (§26) | N1: northwest, warmer than -10 C | N2: northwest, -10 C or colder |
|---|---|---|
| Days / storms | 125 / 106 | 99 / 81 |
| **Index** | **1.16** | **1.16** |
| Opposite? 1% beyond the top under 1.00 | 1.31: no | 1.36: no |
| No? 5% beyond the top under 1.10 | 1.26: no | 1.29: no |
| (a) 2.5% beyond the bottom over 1.00 | 1.04: yes | 1.01: yes |
| (b) Index 1.10 or more | yes | yes |
| (c) Whole winters redrawn, bottom over 1.00 | 1.07: yes | 1.07: yes |
| (d) Over half the winters over 1.00 | 13 of 15: yes | 9 of 14: yes |
| (e) Over half the storm votes, ties dropped | 65.8 of 106: yes | 53.0 of 81: yes |
| (f) Biggest forecast days (0.49"+) over 1.00 | 1.02, 27 storms: yes | **0.89, 12 storms: no** |
| (g) Against its own temperature class | 1.17: yes | 1.08: yes |
| **Outcome** | **Shown** | **Not shown**, on (f) |
| Whole storms (bottom must be over 1.00) | 1.10, bottom 0.997: day only | 1.08, bottom 0.98 |
| Beside it, deciding nothing: snow / nearest point / without 4 doubtful dry days | 1.07 / 1.13 / 1.17 | 1.66 / 1.12 / 1.18 |

- **"At any temperature" may not be written:** that needed both. N2, had it passed, could only have been called cold-and-northwest, the two not separated.
- **The storm line missed by a hair, and it has little power.** That is no evidence that storms carry no miss; it is only not shown.
- **Under the playbook's ladder this is a description, not a finding** (`ROADMAP.md` §3, my count): only three winters have the 10 days it asks for, and one of them leans the other way (1.17, 1.21, 0.97). It can lift no card.

**Water per inch of water forecast** (days here, other flow). The raw model is far too dry at Alta in any wind; that is not the result.

| Forecast | N1 | Other flow | N2 | Other flow |
|---|---|---|---|---|
| 0.10 to 0.25" | 2.74 (62) | 2.04 (180) | 2.58 (52) | 2.04 |
| 0.25 to 0.50" | 2.17 (37) | 1.84 (164) | 2.29 (36) | 1.84 |
| 0.50 to 1.00" | 1.70 (22) | 1.62 (110) | 1.38 (11) | 1.62 |
| 1.00"+ | 1.34 (4) | 1.44 (22) | none | 1.44 |

**Water or fluff (described, not tested; §24 (PR 229, not merged) had already seen the fluff in these winters).** The fluff went with the cold in any wind: 17.4 to 1 on cold northwest days and 16.1 on other cold ones, against 10.6 and 10.4 on warm ones. So the warm northwest miss reads as water, not fluff.

### Trying to break it
After the fact: these can weaken the result, never strengthen it. Ranges are 95%, whole storms redrawn. Not on the scorer's page; `stress.py` uses the scorer's own functions: `alta-low-flow/stress.py` and `stress.txt`; the two indexes were also rebuilt from the raw files without the scorer's code (`recount.py`: 1.156, 1.158).

| Question | N1: what the days show | What it does to the reading |
|---|---|---|
| Does it reach days worth chasing? | 1.34 (1.10 to 1.61) at 0.10 to 0.25", 1.18 (0.96 to 1.43) to 0.5", **1.02 (0.87 to 1.17) at 0.5"+**. 95% of the extra water came on days under 0.5" | **Weakens it most.** (f) passed by 0.02 |
| Is it only the hour the snow is booked? | No sign of it: the extra tenth of an inch is still there over the day and both neighbours (0.10"). Over that larger total it is only 1.08 (0.98 to 1.19) | Stands for the day; **too small a share of a storm to see** |
| Do other gauges see it? | Snowbird's gauge, same days: **1.06 (0.93 to 1.20)**. Its day starts 3 hours earlier | **Weakens it.** One stake, not confirmed next door |
| One winter? | Without 2018-19: 1.11, and the bottom is 0.999, so it would have missed by a hair. Any other winter out: 1.14 to 1.18 | **Weakens it:** the pass leans on one winter; the lean does not |
| One storm? | Any one out: 1.14 to 1.17; bottom 1.02 at worst | Stands |
| Smaller forecasts inside a band? | Finer bands 1.16; against the 20 nearest forecasts 1.17 (1.05 to 1.31) | Stands |
| Which other winds? | Against southwest 1.21, west 1.17, **south 1.10 (0.95 to 1.27)** | Weakens it a little: not clear of southerly days |
| All winter? | Nov-Dec 1.36, **Jan-Feb 1.01 (0.85 to 1.20)**, Mar-Apr 1.17 | Nothing seen in midwinter; small groups, no claim |

- **N2, the same look:** nearly all of its lean is under half an inch too (0.85 at 0.5"+, 11 storms). Day plus neighbours is 1.00 (0.92 to 1.08): its extra on the day looks given back around it. Snowbird's gauge does lean its way (1.24, 1.04 to 1.47). None of this changes "not shown".
- **The size is likely flattering.** §26's `power` said a true 1.10 passes about one time in ten and a true 1.25 one in two to four, so what passes tends to come out too big.

### What it can't say
- **NBM, or Utah's lines.** This is one member of an old, coarse global model. NBM is corrected toward what falls, and Utah's terrain step may already hold some of this; neither was tested.
- **Storm totals, and days above an inch of forecast water** (4 northwest days).
- **Whether cold or wind makes cold northwest days run low.** (g) can't separate them.
- **More than one place.** Collins only. Wind off an open board could hide some of a miss, not make one.

### Against the page's earlier statements (listed for rewording, none applied)
- "Four flow claims", "Northwest days warmer than -10 C": the water figure of 1.37 there came from a look after the result, at NBM. Fifteen other winters of another model show a smaller lean, 1.16, not seen at half an inch of its water and up; that does not measure NBM. Its bold line, no support for going above NBM's snow on northwest wind alone, still stands.
- Its proposal 4 kept the idea for new storms and for NBM. That NBM question is still untested.

### Proposal (one, allowed by §26; not applied)
One sentence at the end of "Cold NW flow, Little Cottonwood" (`playbook/model-trust.md`):
> On a day forecast northwest (280 to 340 deg) but warmer than -10 C, the wind may be named as a reason to start *Utah's one-day water* above the middle of its lines, where they are light; never a storm total, never NBM, no multiplier `[backtest: 106 storms, research/backtest.md "Does the water run short at Alta in northwest wind?"]` (a global model's day-ahead water, 2004-2019: 1.16 times; looked at after the result, no lean seen at 0.5"+ of its water).

**My advice: leave it out.** Snowbird's gauge could be showing nothing (1.06), the pass leans on one winter, and Utah's lines were never tested. The inch or so a day is against other winds in this model, not a measured move on Utah's lines, and storm totals did not clear the bar. The sentence would also cost every reader of the card. The card's last sentence stays true as written.

**Closed; don't retry on these winters:** other angles, temperatures, months or cutoffs for either claim; the storm-total line (it needs more storms, not another cut); N2, which comes off the list here.
Only new storms can reopen it: Alta's forecast-wind log (§12) already keeps the days, for NBM.

## The snow ratio inside Utah's RRFS chart, at Alta (PLAN §27, Dec 25 2026)
**What it changes: nothing yet.** A finding about the ratio; a description only of the chart. The chart is a third of our next-morning number at Alta. Its ratio is Utah's too, but not the formula our correction was fitted to, so the correction can't be laid on top of it; the chart's water would have to be turned to snow by our own ratio instead, and that water looks short at Alta too (below).
Given the stake's own water, that is far closer. Whether it makes the three-model average closer can't be told from the 12 Alta storms with past RRFS runs. It is read once this spring, by Apr 30.

**What the chart does.** Its ratio is learned from volunteer reports across the whole country ([Steenburgh, Nov 5 2024](https://wasatchweatherweenies.blogspot.com/2024/11/the-rrfs-snow-ensemble.html)). Half of the wet stretches on its December charts for Alta were above 16.1, and it hardly turned denser in mild air (16.8 against 17.1 in colder air). Alta's stake drops from about 16 to 10. If the chart does the same all winter, its inches at Alta run high for their water in a mild storm; that has not been checked against snow.

| C, 400 m above the stake (F) | The chart, 41 charts of Dec 14 to 25 | Alta's stake, seven winters | Our ratio, same boards |
|---|---|---|---|
| -5 and warmer (23 and up) | none read | 6.6 (86) | 6.7 |
| -10 to -5 (14 to 23) | 16.8 (9 stretches) | 10.0 (313 boards) | 9.7 |
| -18 to -10 (0 to 14) | 17.1 (13) | 15.8 (366) | 15.7 |
| Colder than -18 (under 0) | 14.5 (13) | 14.1 (33) | 16.5 |

The chart's column comes from five days, a handful of storms, with balloon temperatures; the stake's from 798 half-day boards. They are not the same storms.

**The reading (Part 1).** The stake's own water, turned to snow three ways, against the stake's snow. Seven winters the correction never saw, 173 storms.

| Ratio | Average miss a storm | Snow made, as a share of the stake's | Without the boards at -5 C or warmer |
|---|---|---|---|
| The chart's, as one number, 16.3 | 7.33" | 136% | 5.61", 128% |
| The best single number, 12.0 | 4.87" | 101% | 4.13", 94% |
| Ours, with the temperature correction | 2.31" | 100% | 2.22", 100% |

By the rule set first: **HOLDS.** Ours takes away 68% of the chart's miss (95% range 62 to 74%), 7 of 7 winters closer; without the rainy boards 60% (52 to 67%), 7 of 7. About half of the gain is the level (16.3 is too fluffy for Alta) and half is following the temperature. On the 13 winters the correction was fitted on: 8.94", 5.56" and 2.95".

**What it doesn't say.**
- **16.3 stands in for the chart.** It is the middle of a cold December's charts. The real chart came in lower in very cold air (14.5, from two days). Ours reads high there: 16.5 against the stake's 14.1 (33 boards). By its makers' account the chart turns toward rain when it is warm.
- **It was not a blind test.** A rough preview had been seen when the odds for Part 2 were worked out (PLAN §27).
- **Right ratio, wrong water?** The three-model average also depends on the water. In January 2024 HRRR ran 3.8" low at Alta, §20's stand-in for the chart only 0.5" low and NBM even (RRFS's water at 16.3 to 1, or its own snow in a warm window; there were no charts then), so a truer and denser ratio could have made that month's average worse. This fall the stand-in ran 2.9" high. That is why the forecast test decides.

**Why Utah's chart is built this way, and the water (added Dec 25, PLAN §27 Part 3).** Aybars asked why they set it up so.
- **It is made for the whole country,** with NOAA money: a random forest on once-a-day reports from 921 volunteer sites, missing by 2.9 points of ratio nationally against 3.5 to 4.8 for the methods in use ([slides, Dec 2024](https://origin-east-www-wpc.woc.noaa.gov/hmt/hmt_webpages/seminars/wwe/2025/slides_20241217.pdf); [Pletcher et al. 2026](https://repository.library.noaa.gov/view/noaa/73136)).
  Few of those reports are from high country: in their western check, 399 of 3,570. By their own plot it says little under 6 or over 20 while reports run to 38.
- **The formula behind their longer-range ensemble is the mountain one,** from 14 western sites measured mostly by snow-safety teams. We found no word on why the RRFS chart does not use it.
- **Their own Alta study warns about mending the ratio alone** ([Pletcher et al. 2024](https://repository.library.noaa.gov/view/noaa/67862)): HRRR 29% short on water there, and too-fluffy ratios scored better because the errors cancel.

| RRFS's water at Alta, 2 to 26 h out (2024: 5 to 29) | Days | Caught | RRFS said | Stake's water over RRFS's (95% range) |
|---|---|---|---|---|
| Nov 1 to Dec 24 2026, Snowbird gauge | 54 | 12.50" | 10.37" | 1.38 (1.12 to 1.77), with the stake catching 1.15 times that gauge |
| Jan 10 to Feb 8 2024, the stake, an older RRFS | 30 | 15.61" | 9.66" | 1.62 (1.24 to 1.89) |

A description, not a finding. Against the Snowbird gauge alone this winter's figure is 1.21 (0.98 to 1.54), which does not rule out right water there. In Colorado this fall RRFS ran wet, and at Alta its snow at 16.3 to 1 ran 2.9" high (§20's fall mornings).
Short water and high snow at Alta can both be true: too little water, made too fluffy. Going by the table above, water × 1.38 at our ratio makes about a fifth less snow than the chart from 14 to 23 F, where the fluff wins, and about a quarter more from 0 to 14 F, where the missing water wins.
So the spring test's one candidate now mends both. The ratio alone is printed beside it.

**Next.** Part 2, once, on Apr 30 2027, or the 10th of an earlier month if this winter has 18 Alta storms by then: about 32 storms with the 12 old ones, enough to see a gain of the size the ratio alone should bring 75 to 99 times in 100, if the forecast errors are like the invented ones (not worked out for water and ratio together). Files: `research/rrfs_chart_ratio.py`; the boards are §24's.

## Does NBM put a storm's snow on the right day? (PLAN §29; Dec 25 2026)

**For Aybars: yes, a little better than spreading it evenly, for storms that start up to 4 days out.** The day boxes in the app can stay.
- **Trust the biggest day more than the inches in each box.** NBM's biggest day was right 6 to 7 times in 10; guessing gets 4.3 to 5.4 in 10.
- **The inches are only a bit better than even.** Of a 10" storm, NBM put 2.1 to 2.6" on the wrong day; an even split put 2.7 to 3.0".
- **So the biggest day is wrong 3 or 4 times in 10.** Good for leaning toward a day, not for ruling the next one out.
- **Not tested:** the split the app shows. This is the older NBM (version 4) alone; the boxes average today's NBM (version 5) with the NWS grid. Also untested: storms that start 5 or more days out, storms of 3 or more mornings from 4 days out, and the day and night halves of a box.

**What was asked.** Six winters (2020-21 to 2025-26) of NBM's 06z snowfall against the morning reports at Alta's Collins stake, Jackson, Steamboat, Arapahoe Basin and Copper. Storms were picked by the forecast alone, and overlapping ones count once. Rules and code were reviewed by another model before any score. Scored once and rerun, identical.

| Rule (§29); storm starts | Today or tomorrow | 2 to 3 days out | 4 days out |
|---|---|---|---|
| First report, mornings ahead | 1 to 2 | 3 to 4 | 5 |
| Cases / storms (left out: under 2" fell) | 1,348 / 100 (40) | 839 / 116 (46) | 393 / 147 (55) |
| On the wrong day: NBM / even / usual shape | 21% / 27% / 26% | 26% / 30% / 30% | 25% / 29% / 29% |
| **NBM's gain over even, points** | **+5.7** | **+4.4** | **+3.8** |
| Worse? 2.5% beyond the top under 0 | +7.6: no | +6.1: no | +5.7: no |
| No gain worth showing? 5% beyond the top under 2 | +7.3: no | +5.9: no | +5.4: no |
| (a) 2.5% beyond the bottom over 0 | +3.8: yes | +2.6: yes | +1.9: yes |
| (b) Winters that lean NBM's way (range) | 6 of 6 (+1.6 to +8.9): yes | 6 of 6 (+2.3 to +7.0): yes | 6 of 6 (+0.7 to +6.4): yes |
| (c) Since the July 2022 patch | +6.0: yes | +4.5: yes | +3.6: yes |
| (d) Beats the usual shape | yes | yes | yes |
| (e) **Biggest day right, by chance** | **73%, 45%**: yes | **63%, 43%**: yes | **69%, 54%**: yes |
| **Outcome (first match)** | **Shown** | **Shown** | **Shown** |
| Gain beside it: Alta / Jackson / Colorado / without Copper | +6.0 / +6.7 / +4.9 / +5.6 | +6.1 / +3.4 / +3.4 / +4.5 | +5.4 / +2.5 / +3.1 / +4.2 |
| Biggest day, storms of 2 mornings (chance) / 3 or more | 80% (55%) / 62% (30%) | 77% (56%) / 57% (35%) | 69% (54%) / none |

- **4 days out is not better than 2 to 3.** Its 69% is on two-morning storms only, where a guess is already right 54% of the time. On two-morning storms alone it goes 80%, 77%, 69%.
- **NBM is neither early nor late.** What fell came within 0.05 of a morning of NBM's timing on average.
- **The gain is modest.** It takes away 13 to 21% of the even split's error (my arithmetic, from the unrounded gain over even's rounded share).
- **Beside it means beside it:** mountains and storm lengths were not put to the rules, and the differences between them are not findings. The three distances share many of the same storms, so they are not three separate proofs.

### What it can't say
- **Today's NBM.** Every winter here is version 4; version 5 has been live since May 2026.
- **The app's own split.** The app averages NBM with the NWS grid, which isn't in the archive. Whether that helps or hurts is unknown.
- **Our own windows.** These are NBM's own storm windows, inside its first six mornings. Snow that fell outside one isn't graded, which flatters both splits, and windows with a nearly dry day in the middle are left out. From 4 days out only a storm's first two mornings are seen.
- **Busts:** cases where under 2" fell are left out, 3% of them close in and 12% at 4 days out (my arithmetic). "Right 7 of 10" is for storms that came.
- **The day and night halves, or amounts.** A morning report can't see the halves.

### Proposals (Aybars decides)
The sentence in the app (1), and dropping the "whole days only" rule (3), are in this section's pull request (234) and take effect only if Aybars says yes to merging it.
1. **Keep the day boxes** for storms that start up to 4 days out, with one line about whole days: "for storms starting today or tomorrow, the biggest day was right 7 of 10, 4.5 by guessing". At 2 to 3 days out it reads 6 of 10 and 4.3; at 4 days out, 7 of 10 and 5.4, on two-morning storms only. Storms of 3 or more mornings closer in read 62% (today or tomorrow) and 57% (2 to 3 days out).
2. **Storms that start 5 or more days out:** keep the boxes and say "timing this far out is untested". Say the same of the day and night halves wherever they show.
3. **(Dropped Dec 26 2026.) The live 15-storm check in `IMPROVE.md` becomes a description** of NBM v5, the NWS grid and our own windows. Its "whole days only" rule goes, because 15 storms can't settle a gain this small.

**Exact run.** `research/day_timing.py score --reviewed` at c82ad80, on `research-data` `blend/asnow/` (35326fe), `climo` `data/alta_collins_daily.csv` (06f67e3) and the two private resort files. Nothing else was cut after the result.

## How much snow a warm, wet storm makes at Alta (PLAN §30; Dec 25 2026)

**A description of what was measured; no forecast is graded.** Definitions fixed first (57187d55). Not blind: §23, §24 and §26 had read ratio against temperature in these winters. Script: `research/warm_wet_alta.py`.

**For Aybars: in a warm, wet storm an inch of water makes about 8 to 10 inches of snow at Alta, not 12 to 14.** Colder than -7.5 C at 700 mb it makes about 14. Warm storms still pile up (middle storm 30"), but heavy. The February 2020 storm, 6 to 1, was near the bottom of the record, not the usual case.

126 storms with 2"+ of water, 22 winters, by the average 700 mb temperature, weighed by water. Inches of snow per inch of water:

| 700 mb | Storms, 2"+ | Middle (half of them) | 8 in 10 | Storms, 3"+ | Middle | Wettest 3 days: storms | Middle (8 in 10) |
|---|---|---|---|---|---|---|---|
| warmer than -5 C | 25 | **7.7** (6.9 to 9.8) | 6.3 to 10.3 | 13 | 8.2 | 27 | 7.4 (5.6 to 10.1) |
| -5 to -7.5 | 36 | **9.7** (8.9 to 11.9) | 7.6 to 13.4 | 23 | 9.6 | 30 | 9.9 (6.3 to 13.1) |
| -7.5 to -10 | 42 | 13.9 (12.1 to 15.0) | 10.5 to 17.1 | 22 | 13.4 | 30 | 13.1 (9.4 to 17.2) |
| -10 and colder | 23 | 14.0 (13.3 to 16.4) | 12.5 to 18.7 | 12 | 13.6 | 18 | 13.6 (11.0 to 16.5) |
| **Warm (above -7.5)** | 61 | **9.3** (7.6 to 10.8) | 6.5 to 13.1 | 36 | 9.3 | 57 | 8.3 (6.1 to 11.9) |
| Warm, northwest wind | 13 | 7.9 (6.5 to 9.3) | 6.1 to 9.5 | 7, thin | 8.3 | 11 | 7.5 (5.9 to 9.3) |
| Warm, southwest and west | 45 | 9.6 (7.7 to 11.4) | 6.8 to 13.2 | 27 | 9.3 | 44 | 8.6 (6.4 to 12.5) |

**By §30's rules**
- **(1) A ratio line: yes.** Warm storms make 34% less snow per inch of water than colder wet ones (90% range 29 to 41%); 52 of 61 were under 12 to 1. The season check passes: 12 winters count, all 12 the same way. By report day (0.25"+) it is 7.8 and 10.2 for the two warm bands.
- **(2) A northwest card: no, and close.** 18% denser than southwest and west, but the range runs from -29 to +1%. *After the look:* with temperature and wind speed fitted beside it, northwest is 15% denser (8 to 21%). A lean for new storms to settle. **(3) A lower number for 3"+: no** (no difference; -14 to +26%).
- **(4) Layers: no line.** 36 of 60 finished colder and lighter, 4 upside-down. The colder finish brought 4"+ on the last day in 28 of 61, so a soft top is about a coin flip. The coldest third of the water held 41% of the snow, the warmest 27%; colder storms much the same.

**February 2020** (33" from 5.52", -6.0 C, northwest, 37 kt): the fourth densest of the 61, the densest with 3"+ of water, and one of the 4 upside-down. **It has company:** January 16 2011 (21.5" from 3.32") and December 19 2014 (31.5" from 4.81"), both 6.5 to 1, both northwest at 32 and 39 kt. December 27 to 29 2024 was southwest to west, so not one. **Wind goes with it too:** the windier half of the warm storms (over 24 kt) made 8.3, the calmer 10.6, only 0.7 C apart.

**What the tools would have made of the same water**

| 54 warm wet storms, their own water | Average miss | All snow, over what fell |
|---|---|---|
| 12 to 1 | 11.9" | 1.29 |
| Utah's published formula | 6.7" | 1.15 |
| 8, 10, 13 and 16 to 1 by band, each half day (set on these storms) | 6.0" | 1.06 |
| Our chart's bend (§24; most of these winters tuned it) | **4.4"** | 1.06 |

So **the chart's first 84 hours already hold this**; it matters for water taken from anywhere else. **NBM (v4): not always too fluffy.** On the 17 warm storms of the 33 above its middle ratio was 11.1 against 7.7, but it was the fluffier in only 10.

**What could still be wrong**
- **The water is the stake's own, on storms picked by it.** A storm called for 2" that brings 1 to 2" runs fluffier (11.2 warm).
- **The temperature is what happened.** At 3 days a forecast is off by about 1 C (§24), and a degree is worth about 11% here. Balloons and GFS put 3 of 25 storms on different sides of -7.5 (my recount, 2021 to 2024).
- **A middle is not a promise:** only 20 of the 61 fell between 8 and 10 to 1. Over 12: none of 25 above -5 C, but 9 of 36 from -5 to -7.5 (my recounts).
- One stake, half-day settling. Eight wet storms have no balloon and are left out (5.5 to 16.5 to 1). Three storms near freezing made 3.5, 4.3 and 6.7: too few for a line of their own.

**What is done with it:** the ratios, with one sentence on how the snow will ski, in `sites/alta-snowbird.md`, and a tag on `patterns.md` P1. No number is made from it, so the method version stays.
**Tried and dropped, Dec 25: a trial card in `model-trust.md`** that checked a forecast's snow against its own water. In a dry run it moved no number, and it would not have started on February 2020, the storm that prompted it (the one water forecast for Alta was 1.5", under its 2"). It would likely have ended with too few storms to judge.
**Set aside before that: a card multiplying forecast water by 8 or 10.** Forecast water often runs short at Alta (NBM v5 past 36 h, 0.65 of the gauge; Utah's RRFS chart too, PLAN §27), and a truer ratio on short water lands too low.
**What would reopen either:** a grade on *forecast* water with NBM v5 among the sources: 10 storms forecast warm and wet, where water times 8 or 10, with the shortfall mended in the same step, misses by less than the source's own snow. The record holds about three a winter, so not by spring.

**Earlier on this page:** "Ratio at Alta-Collins by temperature" gives 11.3 for all of -5 to -10 C; in wet storms that hides a step near -7.5 (days 10.2 and 13.3). **A question it opens:** "Alta's start" adds a tenth to Utah's inches from January, but on warm, wet storms Utah's formula already makes 15% too much snow of the right water. The tenth was not tested on such storms alone.

## Is the newest European run closer than the average of the last three? (PLAN §32; Dec 26 2026)

**For Aybars: no. A new European run is one more vote, not better news than the last two.** The average of the last three runs was a little closer than the newest at every range tested: 3 to 4% inside 4 days, 8% at 6 to 8 days. The ensemble's average beat the newest run at 6 to 8 days (19%) and did at least about as well as the three-run one, so it stays the first thing to read there.
**No new rule comes out of it.** Those numbers have each gauge's own correction. On the grid's raw water, which the app's Total snow map is built on, the lead is only 1 to 2% inside 4 days (at 3 to 4 days its range crosses 0) and 5% at 6 to 8, and after a big jump neither side is shown to be closer.

Two winters (2024-25, 2025-26), all 1,224 runs, none missing, water at six gauges. Below 0, the average was closer.

| Days out | Reading | Newest run against the average of three | 95% range | Each winter | Smoothing guard |
|---|---|---|---|---|---|
| **3 to 4 (main)** | **The average is slightly closer** | -4% | -6 to -2% | -4 / -4% | -4% |
| 1 to 2 | The average is slightly closer | -3% | -4 to -2% | -2 / -4% | -3% |
| 6 to 8 (00z and 12z runs) | **The average is closer** | -8% | -11 to -5% | -7 / -9% | -6% |

**After a big jump** (1.5 times and 0.30"+ of water from the two runs before; one vote a storm, the first jump to come in):

| Days out | Reading | Storms | Average miss: newest / average of three / the two before | Newest minus average, 95% |
|---|---|---|---|---|
| **3 to 4 (main)** | **Not decided** | 102 | 0.42" / 0.39" / 0.44" | -0.05 to +0.10" |
| 1 to 2 | Not decided | 76 | 0.39" / 0.36" / 0.39" | -0.02 to +0.10" |
| 6 to 8 | **Use the average** | 128 | 0.65" / 0.47" / 0.53" | +0.08 to +0.27" |

At 6 to 8 days the average is 27% closer, in both winters. With no factor the average is still ahead, but by less (0.45" against 0.49"). Some of the gap is size alone: with each side put through the guard's straight line it halves, 0.18" to 0.08" (the reviewer's check).

**Jumps up and jumps down go opposite ways.** §32 prints them apart with no label, so this describes and decides nothing. Average miss, newest / average of three:

| Days out | Jumps up | Jumps down |
|---|---|---|
| 6 to 8 | 0.76" / **0.44"** (85 storms) | **0.44"** / 0.54" (43) |
| 3 to 4 | 0.47" / **0.36"** (60) | **0.34"** / 0.43" (42) |
| 1 to 2 | 0.45" / **0.32"** (50) | **0.30"** / 0.42" (26) |

*After the look, a lead only:* how much of a jump was there when the storm came, on the same storms.

| Days out | Up: the two before, the newest, what fell | Share of the rise that held (95%) | Down: the two before, the newest, what fell | Share of the drop that held (95%) |
|---|---|---|---|---|
| 6 to 8 | 0.37", 1.15", **0.60"** | **30%** (11 to 50) | 1.11", 0.37", **0.71"** | 55% (26 to 79) |
| 3 to 4 | 0.42", 0.91", **0.62"** | 42% (13 to 73) | 0.91", 0.40", **0.51"** | 79% (45 to 112) |
| 1 to 2 | 0.44", 0.90", **0.58"** | 31% (5 to 58) | 0.98", 0.47", **0.53"** | 87% (53 to 110) |

So 6 to 8 days out, with the correction, a sudden rise has kept under half of itself. The other rows are wide: at 3 to 4 days both could be half. Big forecasts of any kind tend to run high, which lowers a rise's share and lifts a drop's; with the guard's line the shares move closer, 52 and 71% at 3 to 4 days, 36 and 49% at 6 to 8 (the reviewer's check).

**Beside, no verdict**
- **By start hour,** against the one run before it: a new 12z run was 6% closer at 3 to 4 days (1 to 10%) and 9% at 6 to 8 (2 to 16%). For 00z, 06z and 18z the gain was -2 to +3%, every range across 0, so what they add is not decided. No start hour was tested against another.
- **The ensemble's average** (00z, each with its own factor): 19% closer than the newest run at 6 to 8 days (10 to 25%), and 9% closer than the three-run average (-1 to +16%). At 1 to 2 days 10% and 5%. After a jump first seen at 00z, 6 to 8 days out, it missed by 0.37" against the three-run average's 0.44" on rises (41 storms), 0.43" against 0.45" on drops (25): the reviewer's check, no range.
- Two runs averaged gave most of it (3%, 2% and 6%); four gave 5% and 4%. Every region leaned to the average in every window: Jackson 8% at 3 to 4 days, 10% at 6 to 8. On wetter windows (0.50"+): 7%, 4% and 15%.

**What could still be wrong**
- **Two winters, on last season's model.** ECMWF changed versions on May 12 2026 (50r1). A model that jumps less would shrink this.
- Water at gauges, on the 9 km grid, with a factor for each gauge. The Total snow map carries no such factor, and its snow ratio is untested here.
- A miss counted in inches favors lower numbers a little, because big days are rare. That helps a drop look good and a rise look bad.
- Days 5 and 9 to 15 were not asked. Nor was where a storm goes: this is no reading on the Storm track map.

**What it says about our own rules.** `playbook/model-trust.md` says of 4 to 6 days that "agreement and trend matter more than any number". This test doesn't settle that: days 5 and 6 were mostly outside its windows, and whether agreeing runs verify better was not asked.

**The same jumps on the grid's raw water, which carries no correction** (*after the look;* same storms):

| Days out | Rises: the two before, the newest, what fell | Miss, newest / average of three (difference, 95%) | Drops: the same | Miss |
|---|---|---|---|---|
| 6 to 8 | 0.19", 0.61", 0.60" | 0.46" / 0.43" (-0.03 to +0.09) | 0.58", 0.19", 0.71" | 0.55" / 0.49" (-0.02 to +0.14) |
| 3 to 4 | 0.24", 0.51", 0.62" | 0.35" / 0.38" (-0.07 to +0.02) | 0.51", 0.22", 0.51" | 0.35" / 0.32" (-0.03 to +0.10) |
| 1 to 2 | 0.26", 0.54", 0.58" | 0.37" / 0.36" (-0.06 to +0.07) | 0.54", 0.26", 0.53" | 0.35" / 0.32" (-0.03 to +0.09) |

The two mistakes cancel: a rise overshoots, and the grid runs dry at these gauges. It held 44 to 53% of the gauge's water in Utah, 69 to 78% at Jackson, 61 to 65% in Colorado. So a rise on the map was, on average, about the right amount, for the wrong reason.

**What is done with it: nothing changes.** A card ("don't raise a storm on one run that jumps up 6 to 8 days out") and a line under the Total snow map were drafted and dropped. The card would only repeat the lead-time table, which already reads that range from the ensembles; the line would be wrong for the numbers the map shows.
**What would reopen it:** a winter of 50r1 runs on this page's rules, or a map that corrects the grid for its dryness, since then a rise would overshoot.

Tables, the runs' hourly water, coverage and the check against ECMWF's own files: `research-data`, `newest-run/`. Scripts: `pipeline/run_archive.py`, `pipeline/run_score.py`.

## When is a storm good enough to spend a chase on? (PLAN §35; Dec 25 2026)

**For Aybars: start picky and loosen up.** With two chases left, hold out for about 24 inches expected in the best three mornings around New Year's, 22 in early February, 20 in late February and 17 by the second week of March. One chase left, ask for more; three, for less (table below).
On your open dates every one of the last 22 winters still had at least two trips of 20"+ to come in mid-January and in early February, so a decent storm passed up that early was never the last chance. How snowy the winter has been so far showed no help; go by the date and the chases left.
**How sure:** when a storm's size is known, this clearly beat taking the first 20" trip, on 21 older winters that had no part in making it (its bars then sit higher, 32" at New Year's). When the size is only a forecast, how much of that is left isn't settled: little or none in simulations, depending on how the forecast misses are made up, and a lead in six winters of real forecasts that comes from three of them. No single number to go at came out of this either.
**Tested since on 18 more winters of real forecasts** (last section, PLAN §37): with two chases 2.8 inches of worth a winter ahead of going at the first 20", not shown.
**Nothing changes by itself.** One proposal, at the end; Aybars took it on Dec 25.

Rules were fixed before any result (0ed2a85, revised after review in 33ca344; the older winters' part in 51c57c8, after the first result and before the second). Snow at Alta's Collins stake and Jackson's Rendezvous Bowl. A trip is three report mornings in a row. Its worth is the inches above 12, so a 30" trip counts 18, and the tables add up all the chases of a winter.
**Expected** means the average of the European and American ensembles three days ahead, at the place's own snow factor, trimmed for how far such calls ran high (about 2" + 0.84 × the call).

**1. Does being picky pay?** *Two chases, worth a winter:*

| Way of choosing | 22 newer winters (2004-05 on), sizes known | 21 older winters, bars from the newer ones, sizes known | Newer / older in a simulation, sizes only forecast (*description*) |
|---|---|---|---|
| Best in hindsight | 58 | 70 | |
| Falling bar (the number to hold out for: it drops as the winter runs out, and is higher with fewer chases left) | 48 | 62 | 36.5 / 44.1 |
| One fixed bar | 46 | 57 | 34.2 / 41.3 |
| First good one, 20"+ | 40 | 48 | 35.7 / 44.3 |
| **Falling bar over the first good one** | +8.1 (99%: -0.1 to +15.8) | **+14.3 (95%: +8.1 to +20.5)** | +0.8 (99%: -2.8 to +4.7) / -0.2 (95%: -3.6 to +3.1) |
| **Reading** | **Not shown**, by a tenth of an inch | **The falling bar is better than both simple ways** | none |

- *Finding:* **with sizes known, holding out early pays:** in the older winters about 14 inches of worth over going at the first 20, and about 5 over one fixed bar (+1.2 to +8.8). Those winters set none of the bars, and their reading stands in for the first, as §35 fixed beforehand. With one chase they read the same; with three, better than the first good one only.
- *Description:* **with sizes only forecast, in the simulation, most of that gain disappears.** Real forecasts exist for six winters, so the other 37 got misses drawn from those six. Another fair way of drawing them, the reviewer's, left the falling bar about 5 ahead in the older winters (4.7 to 5.8 over four tries). So this column rests on how the misses are drawn.
- *Description, after the look:* **the six winters on their real forecasts,** played day by day with nothing known ahead. The falling bar matched or beat every single number, but thinly: against going at 20 it was ahead in three winters, level in two and behind in one, and its lead over 22, the best single number, came from one winter. Six winters can't settle it:

| Worth a winter, 2 chases | Falling bar | Go at 14" | 16" | 18" | 20" | 22" | 24" | 26" | 28" | 30" | 34" |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Six winters, real forecasts | **35** | 22 | 19 | 20 | 23 | 32 | 28 | 30 | 24 | 30 | 18 |
| All 43 winters, simulation | **40** | 35 | 37 | 39 | 40 | 40 | 37 | 33 | 26 | 23 | 12 |

  With one chase the falling bar got 20 on real forecasts (single numbers 15 to 20), with three 50 (18 to 50).

**2. Does the winter so far say what is ahead?** *Not shown.* Snow to Feb 1 against the two best trips still ahead: rank correlation +0.24 (-0.19 to +0.60) over 22 winters, +0.29 (-0.04 to +0.58) at the Bowl alone over 41. To Jan 1: about 0 in both. A mild link could be hiding there, since the test misses one two times in three. Moving the bar by it showed no gain (-0.6, 99%: -5.1 to +3.5).
**Even being told on Dec 15 how snowy the whole winter would be showed no gain at two chases** (-0.1, 99%: -5.0 to +4.6; +2.8 at three, -1.5 to +6.8). *Description:* rich winters had bigger storms, but by less than their totals suggest:

| Winters by their whole total | Total over usual | Biggest trip (range) | Second | Third |
|---|---|---|---|---|
| Seven leanest | 0.73 | 40" (30 to 50) | 32" | 29" |
| Eight in the middle | 1.00 | 47" (30 to 67) | 38" | 33" |
| Seven snowiest | 1.29 | 49" (36 to 64) | 41" | 38" |

So a lean winter lowers what "one of the best" means by about 9 inches, and its best is still a big storm. In 2025-26, the lean one, the best was 47" from Feb 17.

**3. A decent storm close by, a bigger one behind it.** *Counts only:* it came up 17 times in six winters, under the 20 the rules asked for, so what happened was not read. NOAA's older reforecasts (2000 to 2019) could settle it.

**4. How good the size forecast is, 3 days out** (*description;* six winters, 670 days). On the 124 days that expected 20"+, 27" fell on average, 20"+ on 69% of them and under a foot on 9%. Of the falling bar's 12 chases on real forecasts, 8 brought 24" or more and three flopped (16, 10 and 4.5").
In two of those the water came, 2.2" and 1.5", but in little snow (16" and 4.5"): warm, dense storms. These forecasts carry no temperature. Ours do.
With two chases, not knowing a storm's size three days out cost about as much as not knowing the rest of the winter, or more: 58 in hindsight, 48 with sizes known, 36 with sizes forecast (older winters 70, 62, 44; simulated misses).

**5. The smaller storms** (*description*). Judged only by how light the snow was, a smaller storm was rarely the winter's best: Alta's best light-snow trip was outside its three biggest in 2 of 22 winters. But light snow (10% density or less) is a stand-in. It says nothing on wind, warmth on the ski day or what was open, which is what Aybars described. The measure in §34 will be run here when its storm list exists.
Trips of 20"+ came about six times a winter counting both places, so with two or three chases there is room to turn one down for its quality.

**6. Aybars's three out-of-state chases on file** (*description*).

| Chase | Best three mornings | How it ranked that winter | Bar that day, two chases left (for the forecast) | |
|---|---|---|---|---|
| Utah, Jan 2024 | 47" from Jan 13 | The biggest | 24" | The size was right; wind, roads and closed terrain were the trouble |
| Jackson, Feb 2025 | 19" from Feb 2 (one morning of the week missing) | Ten were bigger. One was the same storm caught a day sooner (28" from Feb 1); another, 41" at Jackson, began Feb 16 | 23" | Short on size alone |
| Utah, Apr 2026 | 28" from Apr 1 | Fourth | 14" | A good one, taken late, when little was left to wait for |

**7. What a trip has to be expected to bring, and what is usually still to come,** on this winter's open dates (22 newer winters; sizes counted after the fact):

| First morning | 1 chase left | 2 left | 3 left | 20"+ trips still to come, average | Winters with two or more | Winters with a 30"+ |
|---|---|---|---|---|---|---|
| Dec 27 | 29" | **24"** | 21" | 5.1 | 22 of 22 | 20 of 22 |
| Jan 14 | 28" | **22"** | 19" | 3.8 | 22 | 19 |
| Feb 3 | 27" | **22"** | 19" | 3.5 | 22 | 19 |
| Feb 22 | 25" | **20"** | 17" | 3.0 | 20 | 18 |
| Mar 8 | 23" | **17"** | 14" | 2.0 | 14 | 14 |
| Mar 22 | 21" | **16"** | 15" | 1.3 | 9 | 9 |
| Apr 5 | 15" | **14"** | 14" | 0.4 | 0 | 4 |

The older winters had as many trips to come: with every date open, 4.7 of 20"+ from Jan 14 against 5.0, two or more in all of them.

**What could still be wrong**
- **Inches only.** Nothing here says a 20" storm skied well.
- **Every way but the day-by-day run is told two things** a skier isn't: which of the two places got more, and that nothing bigger starts in the next four days.
- **The bars are for the two ensembles' average,** not our own number. A sharper forecast three days out would push them up: with sizes known, the two-chase bar at New Year's is 32".
- **The older winters' Alta** is another observer, 950 feet lower, times 1.22. With no factor the falling bar still beats the first good one (+10.1, +3.4 to +16.8) but not one fixed bar (+1.1, -4.2 to +6.7).
- That observer read in the evening from 1986-87 on, so those days belong to the next morning's report. The first run had them a day early; the reviewer caught it, and the rerun (these numbers) reads the same.
- December's thin base and April's sun are not in it. The Bowl's day ends about 11 am, Alta's at 4 am.

**A count from another thread, checked:** Alta did not get 24" in four days "about 8 times a winter". As separate storms (the best four mornings, nothing bigger within six days) it was 4 to 8 a winter over the last seven, 5.4 on average; the reviewer's ways of separating storms gave 4.9 to 7.3. That each of those winters had two or more at 12 to 1 or lighter after Jan 3 holds.

**Proposal (Aybars: yes, as one sentence, Dec 25).** At WATCH or higher for a Tier 1 or 2 trip to Utah or Jackson, the rarity talk gains one sentence from the table in part 7: what a trip has had to be expected to bring from that date with the chases left, beside what the two ensembles' trimmed average expects (that is what the table was made from, not our own number), and how many 20"+ trips are usually still to come.
It is a number to talk with, never a pass mark (`DECISIONS.md`, Dec 17), said with the note that on forecasts its edge isn't settled (18 more winters: 2.8 inches of worth a winter ahead, not shown). The rarity marks stay, and a smaller storm that looks better on quality, timing or open terrain can still be the one.
`pipeline/hold_out.py` prints it, without the ensembles' amount for the trip: that would be one more snow total beside our own and the chart's, all different (Dec 26). The table is in the two ensembles' trimmed average, not our own number, so ours beside it is only a rough guide. How a trip is measured the table's way, for a check: the trim was fitted three days ahead; looked at afterward for each of 4 to 9 days, it gives an answer within about an inch and a half for calls up to 30" (`chase_bar.py live`). Above that a straight trim runs high: trips called 30" and up, 37" on average, brought 28 to 30" on average. Its snow per inch of water is an average storm's: a warm storm reads too high in it.

Tables and the script of the closer look: `research-data`, `chase-bar/`. Scripts: `research/chase_bar.py`, `pipeline/test_chase_bar.py`.

## What very long range signals say about our storms (PLAN §36; Dec 26 2026)

**For Aybars: one signal leans, and it's El Niño, against Colorado's I-70 divide and Steamboat, before March.** They have caught less water from mid-December to the end of February the stronger the El Niño, in both halves of the last 47 winters and again in 28 and 29 older ones. It shows more in the total than in the odds of a big storm: on the divide 35% in any two weeks in El Niño winters against 40% in all winters, at Steamboat 44% against 45%.
**Nothing else passed or leaned.** Of the other 42 tests (PDO, NAO, PNA, MJO, polar vortex, stratospheric warmings, the winter so far, the last two weeks' water, and El Niño elsewhere) 15 rule a useful gap out and 27 can't tell.
**What to use instead when the question is "take it or wait":** the usual odds. A big storm (about 20" at Alta) lands in 4 of 10 two-week windows. A wet or dry fortnight before moves that a little at most: 7 points between the two, the four places averaged (1 to 12).

Ten signals and how warm it snows, at four places: 44 tests. 47 winters (1979-80 to 2025-26), water at mountain gauges. Rules fixed at d6f10db, reviewed twice and changed at 1db12dd and 4bba9e5, all before any result; Alta's gauge corrected at f98722e, after a first reading (below).
**The number is a gap:** points of big-storm odds in a two-week window, the signal's high third of winters or days less its low third, with its 95% range. 15 was set as enough to matter to a plan.

| Signal, and what it is asked about | Alta | Jackson | I-70 divide | Steamboat |
|---|---|---|---|---|
| **El Niño, Dec 15 to end of Feb** | -2 (-17 to +13) | -16 (-32 to -1) | **-12 (-27 to +3), a lean** | **-11 (-27 to +6), a lean** |
| El Niño, Mar 1 to Apr 15 | -10 (-32 to +13) | -9 (-28 to +10) | +1 (-17 to +19) | -9 (-29 to +13) |
| PDO, what it adds to El Niño | -6 (-20 to +8) | +7 (-4 to +19) | 0 (-12 to +12) * | -6 (-20 to +7) |
| Winter so far (Nov 1 to Dec 14) | +4 (-11 to +19) | -2 (-12 to +10) * | +10 (-1 to +20) | -7 (-20 to +7) |
| MJO, days 15 to 28 | -2 (-19 to +8) | -3 (-20 to +11) | +8 (-5 to +18) | +11 (-2 to +21) |
| NAO, days 15 to 28 | -10 (-20 to +1) | +4 (-6 to +12) * | -1 (-11 to +9) * | +1 (-10 to +11) * |
| PNA, days 15 to 28 | -2 (-12 to +9) * | +3 (-6 to +11) * | -4 (-14 to +6) * | -7 (-18 to +5) |
| Polar vortex strength, days 15 to 28 | 0 (-12 to +11) * | +4 (-6 to +14) * | 0 (-11 to +11) * | -3 (-16 to +9) |
| Last 14 days' water, days 15 to 28 | +6 (-2 to +15) * | +5 (-5 to +14) * | +6 (-4 to +16) | +10 (0 to +19) |
| Stratospheric warming, days 15 to 42 (28 events) | 0 (-16 to +16) | +6 (-7 to +18) | -1 (-16 to +16) | -1 (-15 to +13) |
| El Niño and storm-day temperature, °F (3 matters) | +0.6 (-1.0 to +2.0) * | +2.0 (-0.1 to +4.3) | -0.8 (-2.1 to +0.6) * | +1.4 (-0.7 to +3.4) |

\* *No useful help:* the whole range is inside 15 points (3°F). No mark: *not decided*, a range too wide to rule a useful gap in or out. For El Niño, the PDO and the winter so far that was the likely answer from the start, since each winter counts once. Nothing passed the line that counts all 44 tests; the nearest was the NAO at Alta (0.19).

**El Niño** (*finding* that it leans, by the rule set before; the sizes are *description*)
- Water from Dec 15 to end of February goes down as El Niño goes up: correlation -0.33 on the divide (p 0.022 alone) and -0.30 at Steamboat (0.045). In the older winters, from 1950-51: -0.32 (0.09; 28 winters) and -0.39 (0.034; 29). Published work expected both. Leaving out any one winter keeps the direction; the worst case is p 0.05 on the divide (1991-92 left out) and 0.08 at Steamboat (1982-83 left out). Counting all 44 tests, neither passes (0.52 and 0.77), and luck gives a lean in about one reading of five.
- **The big-storm odds** before March, by RONI at 0.5 either side: divide 35% in El Niño (14 winters), 39% in between, 44% in La Niña (17); Steamboat 44, 38 and 52%. So at Steamboat the gap is La Niña's gain more than El Niño's loss.
- **March to mid-April doesn't share it** on the divide: a gap of +1, correlation +0.25 (p 0.094).
- **Jackson** is "not decided" on the main reading. On all 76 winters it is drier in El Niño in both halves of the season (-13 points, -25 to -1; then -16, -30 to -2), a *description* that doesn't overrule the label.
- **Alta** shows least: -3 points (-14 to +9) on 76 winters before March. Its storms weren't warmer either (+0.1°F, -1.3 to +1.4).

**The five strong El Niños** (autumn RONI 1.5 or more: 1965-66, 1972-73, 1982-83, 1997-98, 2015-16; *description*, five winters):

| Share of the gauge's usual water | Alta | Jackson | I-70 divide | Steamboat |
|---|---|---|---|---|
| Dec 15 to end of Feb, each | 91, 87, 105, 129, 97% | 79, 75, 106, 117, 90% | 60, 55, 86, 83, 85% | 46, 72, 67, 112, 102% |
| average | 102% | 94% | **74%** | 80% |
| Mar 1 to Apr 15, each | 22, 113, 179, 87, 81% | 65, 61, 123, 76, 101% | 51, 83, 139, 106, 140% | 40, 71, 119, 121, 131% |
| average | 96% | 85% | 104% | 96% |
| Big storms Jan 1 to Apr 15, average (usual) | 3.0 (3.5) | 2.8 (3.4) | 2.6 (3.7) | 2.8 (3.4) |

Of all those averages only the divide's 74% is far out: 3% of random sets of five winters land as far from usual. Eight moderate El Niños averaged 77 to 79% before March at all four places.

**Why forecasters talk about the PNA, and why it doesn't help here** (*description*). If the window's own PNA had been known, it would be the best thing on the page: a ridge over the West (positive) cut the odds by 26 points at Jackson, 16 at Alta and Steamboat, 11 on the divide. But last week's PNA says almost nothing about the one 15 to 28 days on (correlation 0.09; the NAO 0.21, and knowing the NAO wouldn't have helped).

**The usual odds of a big storm wholly inside a two-week window** (*description*):

| Place, 3-day water of a big storm | Window starts Dec 16 to 31 | January | February | March to Apr 2 |
|---|---|---|---|---|
| Alta, 2.1" | 44% | 38% | 41% | 41% |
| Jackson, 1.3" | 51% | 47% | 40% | 35% |
| I-70 divide, 0.8" | 39% | 40% | 39% | 44% |
| Steamboat, 1.7" | 43% | 41% | 46% | 31% |

From Jan 1 to Apr 15 Alta had 3.5 of them a winter on average; 77% of winters had two or more, 4% none.

**The pass that wasn't, and a fault worth knowing about.** The first reading had one signal past every line: after a wet fortnight at Alta, big-storm odds 15 to 28 days on were 49% against 31%, a gap of 19 (9 to 28), and it held in the older winters. It was wrong.
**Alta's observer (NOAA station USC00420072) caught about a third less water from 1986-87 to 2006-07.** Beside five mountain gauges nearby its winter water stands at 1.22 before, 0.74 during and 1.11 after. The new snow it reported stays level all along (0.94 to 1.08), as does Brighton's observer, so its snow over water reads 16.8 to 1 in those winters and 10.4 and 10.3 either side. Twenty-one low winters in a row look like a memory. With them raised to the neighbors' level (times 1.53) the gap is 6 (-2 to +15): no useful help. The same fix took "winter so far" at Alta from +21 to +4.
A small true memory may be left: with the five mountain gauges in place of Alta's observer the gap is +10 (2 to 18), +13 (4 to 21) by the reviewer's way of averaging them, both *not decided* (*after the look*).
Of the other labels at Alta, the polar vortex went from "not decided" to "no useful help", and on all 76 winters El Niño before March and the winter so far did too. No other place changed.
**Don't take Alta's water or snow ratio from that record for those 21 winters.** Its snow inches are fine. Nothing on main reads the record apart from this test.

**What could still be wrong**
- "Not decided" is not "no effect". A true gap of 17 points from a daily signal was found at a single place 58% of the time in trials, and of 19 from El Niño 43%.
- One or two gauges a place, and only three strong El Niños in the 47 winters. None had a PDO as negative as this autumn's.
- The gauge fix came after a result was seen. It is one number, set from gauges alone, and it took a pass away.
- It tests signals, not NOAA's outlooks or the models' weeks 3 and 4, and says nothing of wind.

**This winter, as of Dec 26** (*description*). Autumn RONI +2.15, beside 1997's 2.22 and the 2.03 of 1982 and 2015; NOAA has it strong to very strong through March. The PDO was -1.8 over the same months; of the 13 El Niños at 1.0 or more since 1950 only 2023-24's was that low (-2.3), and that winter ran 1 to 25% above usual at the four places from mid-December to the end of February (Jackson the 1%). Through Dec 23 the divide has 74% of its usual water since Oct 1, Steamboat's Tower 78%, Jackson 103%; Alta has 133% through Dec 19 (113% since Nov 1). Much of that is autumn, before the Dec 15 start of the El Niño test.
NOAA's January to March outlook (Dec 17) tilts the other way on the divide, 40% odds of a wet third against the usual 33%, with a bare tilt at Alta and Steamboat and none at Jackson. In the five strong El Niños the divide's January to March came to 50, 60, 109, 95 and 104% of usual, with January and February averaging 71% each and March 107%.

**What is done with it:** nothing in the updates, the playbook or the app changes by this page. One line is offered to the updates' "Long range": in an El Niño this strong the I-70 divide and Steamboat lean dry through February, and on the divide the lean is gone by March. The other signals are worth a mention only when they explain a pattern the models already show.

Rebuild: `research/longrange.py` (`now` prints this winter's shares, the strong El Niños by month and the odds by El Niño and La Niña). Both readings, the data and the rebuild note: `research-data`, `longrange/`.

## Does the Total snow map read low at the Colorado resorts? (PLAN §33; Dec 26 2026)

**For Aybars: yes, at all four, in both winters.** When the European run on that map showed a storm (3"+ in five days), this is what the resorts went on to report, against the map's inches at Utah's ratio:

| Resort | Reported, for each 10" on the map | 95% range | 2024-25 / 2025-26 | Label |
|---|---|---|---|---|
| **Winter Park** | **17.5"** | 15 to 20 | 19 / 16 | Reads low |
| **Copper** | **16"** | 14 to 18 | 19 / 14 | Reads low |
| **Steamboat, mid-mountain** | **13.5"** | 12 to 15 | 14 / 13 | Reads low |
| **A-Basin** | **13"** | 10.5 to 15 | 14 / 12 | Reads low |

Each passed the line for a raise: with the factor from the other winter, the squared miss fell. So the factors are 1.75, 1.60, 1.35 and 1.30. Over the two winters together a raise puts the average right; a single winter's can still be up to 15% off. **It doesn't make one storm much surer:** a five-day total still missed by about 3.5 to 5.5" on average once corrected.

**Detail** (306 runs, 00z; map and reports on the same mornings)

| Resort | Storm R: each winter, both | Whole-season R: each winter, both (95%) | Squared miss as it is, then with the other winter's factor: 2024-25; 2025-26 | Average miss, the same | Mornings 6 to 10: R each winter |
|---|---|---|---|---|---|
| Copper | 1.89 / 1.39, 1.62 | 1.88 / 1.67, 1.77 (1.55 to 1.98) | 9.3" to 7.2"; 5.3" to **6.2"** | 6.9" to 5.3"; 3.7" to **4.8"** | 1.64 / 1.50 |
| A-Basin | 1.43 / 1.16, 1.28 | 1.45 / 1.44, 1.45 (1.22 to 1.65) | 6.3" to 5.6"; 4.6" to **4.9"** | 4.6" to 4.1"; 3.5" to **4.1"** | 1.32 / 1.27 |
| Winter Park | 1.91 / 1.61, 1.75 | 2.00 / 1.95, 1.97 (1.72 to 2.22) | 10.9" to 8.2"; 5.2" to 4.6" | 7.6" to 5.4"; 4.1" to 3.7" | 1.73 / 1.67 |
| Steamboat | 1.39 / 1.30, 1.35 | 1.46 / 1.35, 1.41 (1.26 to 1.55) | 6.8" to 5.6"; 5.1" to 4.7" | 4.7" to 3.9"; 4.2" to 3.6" | 1.28 / 1.17 |

- **The bold misses are the weak spot.** At Copper and A-Basin the first winter's factor was too big for the second, and made that winter worse. The line in §33 adds both winters up, and there the raise still wins.
- **Past five days** the factor also lands nearer at Winter Park, Copper and A-Basin (mornings 6 to 10). At Steamboat it overshot in 2025-26 (1.35 against 1.17), just enough to fail, so there it stops at hour 132.
- **The dates hold.** The run matched the reports best on their own date in every winter (0.74 to 0.86, against 0.31 or less a day off). That settles, for these four, that a report's date is the morning it was posted.
- **Missing mornings are no worry:** none at Copper and Winter Park, 1 to 3 a winter at A-Basin, 7 and 15 of 153 at Steamboat. §33 expected a third.

**Beside, no verdict**
- **This fall, on the model version now live** (50r1, reports to Dec 15): Storm R 1.31 at Copper, 1.32 at A-Basin, 1.54 at Winter Park, 1.61 at Steamboat. Low at all four again; one month.
- **Kuchera's ratio, the map's other button, runs closer here:** Storm R 1.39 / 1.03 at Copper, 1.02 / 0.81 at A-Basin, 1.45 / 1.26 at Winter Park, 1.00 / 0.93 at Steamboat. It makes more snow of each inch of water, which hides the short water. It isn't a better ratio for that.
- R changes little with the day ahead, 1 to 5 (day 5 a bit higher), or from December to March alone. On runs of 6"+ it is about the same as on all storm runs (1.90 / 1.32, 1.44 / 1.18, 1.84 / 1.45, 1.40 / 1.27).

*After the look, a description only:*
- **By size** (both winters; the factors come from these same storms, so this flatters them). Five-day totals the corrected table would have called 3 to 6", 6 to 12", 12 to 20" and 20"+, as corrected / as reported: Copper 4.5/4.5", 8.5/9.2", 15.5/15.8", 23.8/27.0"; A-Basin 4.4/4.7", 8.5/8.6", 15.1/16.2", 24.6/23.5"; Winter Park 4.3/6.2", 8.8/9.6", 15.2/14.5", 25.8/27.2"; Steamboat 4.4/4.5", 9.0/10.0", 15.4/15.4", 24.2/22.7". So one factor does about as well for big storms as for small ones, except at Winter Park, where the smallest still came in low.
- **Where the shortfall comes from,** at the two resorts with a gauge close by. The gauge caught 1.32 and 1.28 times the map's snow water at Copper, 1.47 and 1.17 times at A-Basin. The reports made 19.5 and 17.0" of each inch of gauge water at Copper, 13.0 and 14.1" at A-Basin; the map makes 12 to 14". So at A-Basin it is nearly all water. At Copper about half is water; the other half is more inches from each inch of it, likely because the stake sits 750 ft above that gauge.
- **This fall, corrected with these factors,** storm runs averaged 9.1" at Copper (7.5" reported), 8.8" at A-Basin (8.9"), 12.1" at Winter Park (10.7") and 8.5" at Steamboat (10.1"). As drawn: 5.7", 6.8", 6.9" and 6.3". The averages came closer at all four; the average miss of a single run changed little (2.2" to 2.5", 3.6" to 3.7", 3.9" to 3.8", 4.7" to 3.9").

**What could still be wrong**
- **"In both winters" is each winter's best number, not proof of each.** A-Basin's 2025-26 alone is 1.16, with a range of about 0.84 to 1.47 (the reviewer's figure).
- **Two winters, on last season's model version.** Copper's two differ most (1.89 and 1.39), so its 1.60 could be a fifth off either way in a given winter.
- **Steamboat is its mid-mountain number;** the map's row is the summit stake, which usually gets more. So 1.35 is a floor there.
- The factor is for these four stakes, not for the map's colors around them, and not for Vail, Loveland or anywhere else. Days past 10 weren't tested.
- The runs' temperatures here are nearly right, where the map's are a forecast. On five runs of this fall that made no difference to five days (within 3%), and the map ran 5 to 14% higher after that, which the test allows for.

**What follows (a proposal; how the app looks is Aybars's call):** the table under the Total snow map gives "About X" at Copper, A-Basin and Winter Park through the run, and at Steamboat to hour 132 as a mid-mountain number, beside the numbers as they come. The words "Colorado runs low too, by a fifth to a half at the four gauges" give way to these.
**What would take it off again:** the same reading on this winter's 50r1 runs after Apr 15 2027, at any resort that no longer reads low over the season.

Tables, the runs' snow water and ratios, the check against the map's own code: `research-data`, `single-run-snow/`. Script: `research/single_run_snow.py`.

## Which past storms skied best, and could we have known? (PLAN §34; Dec 26 2026)

**For Aybars: past 20 inches, a storm's size was a weak guide to how well it skied. Whether it looks cold and calm 4 or 5 days out says more, and that held at Alta on days whose words nobody had read.** At Alta 53% of the 20 to 30" storms skied well and 74% of the 40"+ ones; by the forecast 4 or 5 days out, 75% of those with two or more cold and calm days and 46% of the rest. Of all 146 Alta storms of 20"+ in three mornings since 2004-05, 59% skied well (two or more good days of four), 23% were mixed and 18% never gave a good day: dense snow was a reason in 23 of those 26, wind in 15. The snowiest storm of the winter had the most good days in only 7 winters of 20, about what luck gives.
**What it changes:** nothing until Aybars says a brief may use it (`TODO.md`). The two uses written down beforehand fell short of their bars. The cold-and-calm split was found after the look, then given one test on unread days, which it passed.

**The one test: does "cold and calm" 4 or 5 days out pick the better-riding days? Yes, at Alta (finding).** Rules, code and lines were fixed and reviewed before any of these words were read (95413da, d7f7d93; PLAN §34, "The lead's one test"), and the result was read once. Of the 409 fresh days left, 361 had words, 236 of those said how the snow rode, and 215 of those had a past forecast. **Cold:** the snow of the 48 hours to that morning falls at -7.5 C or colder at 700 mb. **Calm:** 700 mb wind under 20 kt from 5 pm the day before to 5 pm.

| Two fresh days, 4 or 5 days out: which rode better? | Right, a tie counting half | 90% range | Bar |
|---|---|---|---|
| **The cold and calm one** (76 days against 139) | **70%** | 65 to 75% | 60%, range over 50% |
| The one with more snow in the forecast (that day and the day before) | 47% | 39 to 54% | beside |
| Cold and calm less more snow | +23 points | +14 to +33 | range over 0 |
| To 2018-19 / since | 70 / 71% | | both over 50% |
| The 141 days not next to one already read | 69% | | over 50% |

Without the halves: the cold and calm day was rated higher in 57% of the pairs, level in 27% and lower in 17%; the day with more forecast snow higher in 33%, level in 28%, lower in 39%. Of the days called cold and calm, 86% were rated good or better (65 of 76), and 61% of the rest (85 of 139). The two readers were within a point on all 37 days both rated (rank 0.95).
- **Beside it** (descriptions): 69% at 2 or 3 days, 66% at 6 or 7. It isn't just the time of year: pairs within one calendar month still read 69% (after the look). Cold alone gets 69%, calm alone 59%, so most of it is the cold. With 25 kt it is 75%, though 20 did better on the 104 days the line was picked on: where the wind line sits isn't settled.
- **The storms again, with these lines** (description: the same storms the lead came from). At 4 or 5 days, Alta's storms with two or more of their four days called cold and calm skied well 75% of the time (of 65; 90% 67 to 83), the rest 46% (of 74; 37 to 55), and both kinds dropped 32" on average. With three or four such days it was 30 of 36. Jackson 78% of 74 against 49% of 47.
- **Winter by winter** (`ROADMAP.md` §3): over 50% in all 12 winters with 10 or more rated days, from 57 to 88%; 2020-21 had 7 days and read 42%.
- **Not all new:** 112 of the 215 days were judged days of a storm on the list the lead came from. On the 103 that weren't, it reads 68% (62 to 74; the reviewer's count).
- **What it can't say:** all of these days did turn out fresh, so it reads "if it snows". One older American model, the same 13 winters, Alta only (Jackson's test, later the same day, didn't settle it: "Does 'cold and calm' pick the better-riding days at Jackson too?"). A "no" is weak: 61% of the other days rode well too.

**The measure holds (finding).** A good day has fresh snow (6" that morning, or 10" in two), a top layer of 11:1 or lighter that isn't upside down, 700 mb wind under 25 kt, and -3 C or colder up there at 5 pm. Rules and code were committed before results (91963b5, 99faedf; this test was read before any storm, ddb3b64). A blind reader rated the Utah Avalanche Center's words on 150 random fresh days; 104 said something about the ride:

| Two fresh days, which rode better? | Right | 90% range |
|---|---|---|
| **The four checks** (60 good days against 44) | **74%** | 66 to 81% |
| Inches in two mornings, above or below the middle | 55% | 46 to 64% |
| Light alone / Calm alone / Stays cold alone | 68 / 76 / 76% | 60 to 76 / 66 to 86 / 60 to 91% |

A second model agreed within a point on 97% of 31 days (rank 0.88). On the 39 days whose words say nothing of weight or wetness, the four checks still get 72% (60 to 84%; after the look, the reviewer's check). With the wind window §34 prints beside, from 4 am the day before, Calm alone gets 81% (69 to 91%). The code fills three gaps in §34: a missing 5 pm balloon takes the 5 am readings either side, Calm needs two of its three winds, and question 5 needs four of the five starts.

**1 and 2. Is the biggest the best, and why do big ones disappoint?** (description)

| | Alta, 146 storms | Jackson, 121 storms (weaker record) |
|---|---|---|
| Skied well / mixed / disappointed | 59 / 23 / 18% | 67 / 21 / 12% |
| Skied well: 20 to 30", 30 to 40", 40"+ | 41 of 77, 25 of 42, 20 of 27 | 58 of 86, 18 of 28, 5 of 7 |
| 40"+ less 20 to 30", 90% range | +21 points (+1 to +38) | +4 (-20 to +33) |
| Reasons, disappointed (a storm can have two) | dense 23, wind 15, warm afternoons 6, of 26 | dense 12, wind 10, warm afternoons 3, of 14 |
| Snowiest storm had the most good days | 7 of 20 winters (dealt at random: 6.6) | 8 of 21 (6.7) |
| Storms that skied well, a winter | middle 4, from 0 to 10 | middle 4, from 1 to 8 |

Counting the known closures moves three Alta storms from well to mixed and nothing else. Moving the lines (10 or 12:1, 22 or 30 kt) puts Alta's share that skied well at 51 to 65%; dense snow stays the first reason and the snowiest storm still wins 6 to 8 winters. One winter is out of that count: 2004-05, whose biggest storm (Mar 29 2005) has a missing day. Best at Alta, four good days of four: Mar 8 and 19 2006, Apr 8 2008, Dec 25 2012, Mar 21 2013, Mar 31 2014, Dec 12 2022, Feb 22 2023, Apr 2 2025 (first ski day). Never good at 35" or more: Jan 1 2006, Dec 12 2009, Dec 31 2022, Jan 10 2023, Dec 2 2023, Jan 13 2024.

**3. Which days?** (description) At Alta a three-day trip got 1.4 good days if it started on the storm's first big morning or the day after, 1.0 a day before or two days after it, 0.7 two days before (Jackson: 1.6, 1.1 and 1.3, 0.7). The second and third mornings were good most often (53 and 54%), the first and the day after the storm less (37 and 32%).

**4. Seen ahead?** (description: under the bar) Share of storms with the flag up, 4 or 5 days out, at Alta:

| Flag | Had the problem | Didn't | To 2014-15 | Since | Bar |
|---|---|---|---|---|---|
| Warm (water falling above -7.5 C) | 58% of 62 | 21% of 77 | 68 / 17% | 52 / 25% | 60 / 30%, both halves |
| Windy (25 kt or more on average) | 23% of 30 | 4% of 109 | 21 / 4% | 25 / 3% | the same |

Warm just misses. Windy was up for 11 storms, and 7 of them had the wind problem, against 30 of all 139. At Jackson warm would have cleared the bar (69 and 15%), but §34 lets Jackson only support a reading made at Alta. A perfect forecast would do no better on warm (48 and 16%), so the flag, one average over four days, is the blunt part more than the model.

**5. Would it have moved the trip?** (description: under the bar) Picking dates by forecast good days instead of forecast snow added 0.09 good days a trip at 2 or 3 days' notice (90% +0.02 to +0.15; the bar was 0.3), on 126 Alta storms; Jackson +0.17 on 120. Picking by snow already gets 1.38 of the 1.79 on offer. Shifting the trip two days later on purpose cost 0.25.

**6. Which place?** (description) On the 225 dates a storm began at either place, going where the forecast showed more good days beat always choosing Alta by 0.32 good days a trip 2 or 3 days out (90% +0.24 to +0.40) and 0.18 at 4 or 5 (+0.09 to +0.27). Always choosing Jackson did as well at 4 or 5 days (1.35 a trip against the pick's 1.32 and Alta's 1.14; at 2 or 3 the pick got 1.46), but part of Jackson's lead is its more lenient scoring. *After the look,* both scored Jackson's way: the places tie (Alta 1.38, Jackson 1.35), and the pick gains 0.24 over always Alta (+0.18 to +0.31) and 0.10 (+0.03 to +0.17). Most of it is snow: picking the place with more forecast snow gets 1.56 of the 1.62.

**After the look, leads only** (the first one then passed the test above)

| At 4 or 5 days | Alta: skied well | Disappointed | Jackson: skied well | Disappointed |
|---|---|---|---|---|
| **Neither flag up** | **75%** of 83 (90% 68 to 81) | 11 | **80%** of 79 (74 to 86) | 3 |
| Warm or windy | 38% of 56 (28 to 46) | 13 | 43% of 42 (30 to 57) | 11 |

- The gap shows in both halves of the winters at both places, is wider at Alta 2 or 3 days out (79 and 34%) and narrower at 6 or 7 (68 and 49%).
- **Between two storms of one winter,** the one that dropped more snow skied better 53% of the time at Alta (48 to 57%), the one with more snow in the forecast 45% (38 to 52), the one with fewer flags 63% (56 to 69). Jackson 54, 42 and 69%.
- **Wind goes with dense snow, not only warmth.** On Alta's 915 fresh days, at -7.5 to -12 C the top layer was under 11:1 on 9% of calm days and 40% of windy ones; colder and calm 3%; warmer 50% calm, 71% windy.

**Aybars's own trips.** The measure passes none of their judged days. That fits Jan 13 2024 at Alta (47", dense and windy) and most of the first days of Feb 2025 at Jackson (dense, windy, warm); Jackson's next storm, Feb 16 2025, had four good days of four. It is stricter than they are, though: it also fails Apr 3 2026, their favorite day (12" that morning at 10:1, just short of the line), Apr 2 ("good but stormy"), and Feb 1, 5, 8 and 9 2025, which our case file calls good at least in places. The flags would have helped with one of the three: wind on Jan 13 2024, and only at 2 or 3 days. For Feb 1 2025 this model had cold air in by Feb 3 that never came; the case file has the American model as the cold outlier that week, so today's mix of models would likely have said warm. For Apr 1 2026 they said warm at every lead, and Apr 3 was a great day anyway.

**When does Mineral Basin open?** (description; added later on Dec 26) Aybars let us read Snowbird's alert posts on X, which give each opening to the minute. From Jan 15 2018 to Mar 14 2020 the account posted nearly every day the lifts ran, so that stretch is the fair count: 20 storms, four of them before that winter's first post.

| Day of the storm | Open by 11 am | By 1 pm | No opening posted, or shut all day |
|---|---|---|---|
| First big morning | 1 of 16 | 6 | 9 |
| Second | 7 of 16 | 8 | 7 |
| Third | 7 of 15 | 9 | 5 |
| Fourth | 10 of 14 | 13 | 1 |

On any posted day of the winters 2018-19 and 2019-20 it was open by 11 am 76% of the time (145 of 192, Nov 15 to Apr 15). So "Mineral Basin opens after I leave" is the usual run of things for a trip that starts with the storm. A three-day trip that starts a day after the first big morning gets as many good days (question 3) and had it open by 1 pm on 30 of 45 days, against 23 of 47.
**January 2024:** last open Thu Jan 11 at 2:23 pm, then no opening posted until all lifts were open on Sat Jan 20 at 10:48 am.
From fall 2020 the account posts mostly when something is late, so a quiet day is likely a normal one and the count can't be made; over all nine winters the first big morning reads 5 of 40 by 11 am. A 9 am opening taken back by a hold before 11 counts as the later opening. Alta's own terrain and Jackson's were not read. Our hourly lift log has all of it from Dec 23 2026 (`summit-wind`, `lifts/`).
**Colorado** has no public daily snow and water at the resorts, so no storm there was scored. In 15 rated case days, the five rated 4 or 5 were all clearing days or cold air behind a front, and of the three rated 1 or 2 one was windy, one warm and dense, one hardly snowed.

**What could still be wrong**
- The avalanche forecasters read Alta's own snow report, so Light is partly tested on itself.
- Jackson has no daily water: Light there is a temperature and the model's wind runs 4 kt slow. Tried on Alta's 869 fresh days, its way gives the same good-day answer as Alta's on 73%. Its flags and its scores come from the same model.
- 21 Alta storms of 20"+ can't be scored (a day missing). Storms were picked by what fell, so false alarms for snow aren't in it.
- One run of an older American model. The measure says nothing on trees, crowds, base depth, light or lines.
- Six questions, two places, three leads: well over 50 cells were read, and the leads are the best-looking of them.

**What is done with it:** the storm list and the flag by date (`cold_calm.csv`) go to the work on which storms deserve a chase, and Aybars is asked for a rule card, *working* at most, for storms at Alta.

The list, inputs and rebuild note: `research-data`, `storm-ski/`. Script: `research/storm_ski.py`.

## The good storm passed over for a bigger one, and holding out on real forecasts (PLAN §37; Dec 26 2026)

**For Aybars: when a bigger storm showed 8 to 12 days out behind a decent one 3 to 5 days out, we can't say which usually brought more snow.** In 60 such pairs, from 21 of the 24 winters looked at, the bigger one won 44% of the time (32 to 55%). It was called for 4" more and brought 1.6" more on average. The older winters leaned to the near one, the six newest a little to the later one. Snow only, not how it skied.
*Description, not tested:* a winter's best storms often looked smaller than something else while they were 8 to 12 days off (69% of them; 17% at 3 to 5 days). One looking smaller that early is no reason to write it off.
**Holding out for a bigger storm, on real forecasts: not shown.** With two chases it was 2.8 inches of worth a winter ahead of going at the first 20" expected, but the range runs from 1.8 behind to 7.1 ahead. With one chase it was 2.4 behind. Going at 12 to 18" expected did about as well.
**What changes:** only the caveat on that number. No sentence is proposed from question 1.

Rules were fixed before any result (028e551), then revised after review and a count of cases (302f941), still before anything was read; one run, at db0a333. Forecasts: NOAA's rerun of today's American ensemble for 2000 to 2019, five members, every third run, trimmed to what the full ensembles would say; for question 1 also the two full ensembles of 2020-21 to 2025-26.
**The words here.** A trip is three report mornings at Alta's stake or Rendezvous Bowl. *Called:* the inches a run gave for it. *In view:* any trip the same run called for 3 to 12 days off, at either place. *Fell:* the best three mornings starting within a day either side in part 1, so it runs higher than the call by design. *Worth:* the inches above 12, added over a winter's chases. *Falling bar:* the number to hold out for. It drops as the winter runs out, and it is higher with fewer chases left. Part 3 counts only what is more than two days from the storm.

**1. A decent trip 3 to 5 days off, a bigger one 8 to 12 days off: Not decided.** 60 cases, from 21 of 24 winters. The later storm was at Alta in 56 of them.

| | Called | Fell | Same dates in other winters | Under 12" fell |
|---|---|---|---|---|
| The near one | 14.9" | 18.5" | 12.4" | 25% |
| The bigger one behind it | 18.8" | 20.1" | 14.0" | 25% |

- *Finding:* **not decided.** The bigger one brought more in 44% (32 to 55%). *Description:* the range runs from the later one winning 1 time in 3 to a bit over half.
- *Description:* later less near +1.6" (-2.3 to +5.1). 20"+ fell from both in 14 cases, only the near one in 12, only the later one in 14, neither in 20.
- *Description:* being called much bigger didn't help. A quarter bigger or more won 40% of 24, less than that 47% of 36. The 18 older winters gave 37% of 34 and the six newer ones 54% of 26, so the two sets lean opposite ways.
- *Description:* the later storm mostly didn't vanish. Once it was 3 to 5 days off itself it was still called for 12"+ in 75% of the cases, and for as much as the near one had been in 69%.
- *How they skied* (*description;* Alta behind Alta since 2004-05, 34 cases, §34's list): the near one alone was a storm that skied well in 4, the later one alone in 6, both in none. Too few to lean on, and it moves with how the dates are matched: 32 of the 68 storms brought 20"+, and 18 of them match a storm on that list within a day (within two days 27 match, and the counts become 5 and 9).

**2. Holding out, on real forecasts: Not shown.** *18 winters, worth a winter:*

| Chases | Falling bar | One fixed bar | First 20" | Falling bar over the first 20" | Go at 12" | 16" | 18" | 22" | 24" | 28" |
|---|---|---|---|---|---|---|---|---|---|---|
| **2 (main)** | 26.3 | 20.5 | 23.5 | **+2.8 (-1.8 to +7.1)**, ahead in 8, level in 6, behind in 4 | 25.6 | 26.0 | 28.5 | 20.9 | 19.1 | 10.1 |
| 1 | 13.4 | 15.6 | 15.8 | -2.4 (-5.9 to +0.8), ahead in 3, level in 7, behind in 8 | 11.6 | 13.2 | 16.6 | 16.5 | 15.5 | 8.8 |
| 3 | 36.9 | 34.0 | 29.4 | +7.5 (-0.4 to +14.6), ahead in 10, level in 6, behind in 2 | 32.7 | 34.2 | 34.7 | 27.2 | 22.9 | 10.1 |

- *Description:* with the six newer winters of PR 248 beside these (24 winters in all, two chases) the lead is +5.2 (95% +0.2 to +10.2; 99% -1.2 to +11.7). They were read before, so this is no verdict. With three chases it is +7.5 (+0.5 to +14.5), with one -0.6 (-5.1 to +4.3).
- *Description, after the look:* **waiting for a very big forecast cost the most.** Going only at 28" expected gave 10 against the falling bar's 26: such a forecast came on 19 of 400 looks, about once a winter. Going at 12 to 18" did as well as the falling bar.
- The falling bar's 34 trips were expected to bring 25" and brought 25"; 71% brought 20"+ and 18% under 12".

**3. Did the winter's best stand out while it was still ahead?** *Description;* each winter's three biggest trips, 18 winters.

| Days off | Trips | Called for it: middle (1 in 10 under, 1 in 10 over) | Called 12"+ | Called 20"+ | Something else in view looked bigger | The same for any date (*after the look*) |
|---|---|---|---|---|---|---|
| 3 to 5 | 54 | 22" (11 to 35) | 87% | 57% | 17% (7 to 26%) | 68% |
| 8 to 12 | 51 | 12" (8 to 15) | 49% | 6% | 69% (56 to 81%) | 77% |

For the winter's biggest alone: 6% and 72%. At 8 to 12 days out something else looked bigger than a top trip nearly as often as for any date. They were still called higher than most dates (about 3 in 4), so they stood out somewhat, not clearly; at 3 to 5 days they did.

What a call brought, every look:

| Called | 3 to 5 days off: brought, 20"+ | 8 to 12 days off: brought, 20"+ |
|---|---|---|
| 12 to 16" | 13", 23% of 115 | 12", 23% of 186 |
| 16 to 20" | 17", 32% of 99 | 14", 29% of 85 |
| 20 to 26" | 22", 57% of 90 | 19", 40% of 35 |
| 26"+ | 26", 73% of 60 | 22", 54% of 13 |

**What could still be wrong**
- **This tests the way of choosing, not the numbers in the "hold out for" table.** "Expected" here is made from a weaker forecast, so these inches can't be set beside that table's: 28" here is a rarer thing than 28" there.
- **Five members of one frozen model, every third day.** Aybars sees 82 members and looks daily, so a real choice is a little better informed than this one. The six newer winters, on the full ensembles, leaned the other way on question 1.
- **Inches only** in questions 2 and 3. Which of two storms skis better is a separate question, and §34 finds inches a weak guide to it.
- The trim swings less than the full ensembles do, so big storms far out are rarer here than on Aybars's screen.
- In question 2 a trip's expected inches lean hard toward the average (5" + 0.61 × the call), which is why few looks reach 24". On a sharper forecast the higher bars would be met more often.

Tables, the cut-down forecasts and the closer look: `research-data`, `chase-bar/`. Scripts: `research/passed_over.py`, `pipeline/test_passed_over.py`.

## Does holding out for a bigger storm get better skiing? (PLAN §40; Dec 26 2026)

**For Aybars: no sign that it does, though this test was too weak to settle it. Knowing which storms would ski well did far better than holding out for size, and at Alta, as late as Jan 14, 21 winters of 22 still had a storm ahead that skied well.** Over 22 winters at Alta, spending two chases on the first two storms of 20"+ gave 2.3 good ski days of a possible 6. Holding out for bigger ones gave 2.1. Knowing ahead how each storm would ski would have given 4.2.
**Added the same night: early in the winter, waiting for a storm that looks cold and calm 4 or 5 days out did better than going at the first 20"+ at Alta (3.1 good days against 2.2). But so did simply waiting, looks aside: 2.8 to 3.0 when nothing was taken before early or mid January, 3.3 when nothing was taken before mid February.** So all of that gain may be the calendar's. At Jackson the looks made no clear difference, and waiting until mid February did worse (2.4 against 3.1). The waiting was seen after the reading (part 4); tested the same night on older winters, it did not hold ("Do Alta's early-winter storms ski worse?", below).
**It changes nothing today.** The "hold out for" number stays a number about snow.

A good day is §34's: fresh, light, calm and cold. A chase is three set mornings at one place. Rules and code were fixed before the run (b0d61fd). Good days a winter, every date from Dec 15 to Apr 10:

| Two chases, spent on | Alta (22 winters) | Jackson (21, the weaker record) |
|---|---|---|
| The first two storms of 20"+ | 2.3 | 3.1 |
| Holding out for size (§35's falling bar) | 2.1 | 3.1 |
| The first two of 20"+ that will ski well (two or more good days) | 4.2 | 3.9 |
| The best two, looking back | 4.6 | 4.3 |

(Don't read Alta against Jackson: Jackson is scored more leniently.)

**1. Holding out for size: "Not shown".** At Alta it came out 0.23 good days a winter behind (99% -1.05 to +0.59), ahead in 7 winters, level in 5, behind in 10. With one chase it was 0.14 ahead, with three 0.36 behind, neither clear of 0; at Jackson the most it moved was 0.24. On this winter's open dates, Alta, two chases: 0.32 behind (99% -1.09 to +0.50). Two reasons: size says little about skiing (1.4 good days a trip at 20 to 30", 1.5 at 30" and up; between two storms of one winter the bigger skied better 53% of the time, §34), and holding out left 0.4 of the two chases unused.
**2. Knowing how it will ski: worth 1.9 good days a winter at Alta** with two chases (99% +1.1 to +2.7), 0.7 to 0.8 at Jackson (-0.1 to +1.6), 1.3 to 1.5 at Alta on this winter's open dates and next to nothing at Jackson on them. This is a perfect forecast, so a real one adds less. A good part of it would show up even if good days fell at random, since anyone told outcomes ahead does better: with good days shuffled among the same storms, the reviewer still got about 1.1 of the 1.9.
**3. Still to come.** Half of the 20"+ trips skied well (50% at Alta, 54% at Jackson). A winter, on average, from each date on (this winter's open dates in brackets; the winters are counted on every date):

| From | Alta, 20"+ that skied well | Winters of 22 with one or more / two or more | Jackson, same | Winters of 21 |
|---|---|---|---|---|
| Dec 27 | 2.7 (2.4) | 21 / 18 | 2.1 (1.2) | 19 / 13 |
| Jan 14 | 2.4 (2.0) | 21 / 16 | 1.8 (0.9) | 18 / 11 |
| Feb 3 | 2.0 (1.9) | 20 / 13 | 1.3 (0.9) | 14 / 9 |
| Feb 22 | 1.7 (1.7) | 19 / 12 | 0.8 (0.8) | 11 / 5 |
| Mar 8 | 1.1 (1.1) | 17 / 8 | 0.5 (0.5) | 8 / 2 |
| Mar 22 | 0.7 (0.7) | 12 / 3 | 0.3 (0.3) | 6 / 1 |

At Alta, from Jan 14, 21 of 22 winters still had a 20"+ storm that skied well and 16 had two or more (19 and 13 on this winter's open dates); from Mar 22, 12 and 3. Jackson runs thinner: 18 of 21 from Jan 14, 13 on open dates. These are hindsight counts, from that morning on: they assume you can go and can tell which storm will ski well. What a cold-and-calm forecast adds is part 4.

**4. Choosing by "cold and calm" 4 or 5 days out: ahead at Alta, level at Jackson (description).** §34's flag passed its own test at Alta that night, so the plans were scored on it, rules first (83e8164). Winter 2019-20 has no past forecast. Good days a winter, two chases, every date:

| Two chases, spent on | Alta (21 winters) | Jackson (21) |
|---|---|---|
| The first two storms of 20"+ | 2.24 | 3.14 |
| Holding out for size | 2.10 | 3.10 |
| The first two that look cold and calm, no others | 2.43 | 3.14 |
| **Holding out by the flag:** pass on the rest early, take any 20"+ later | **3.14** | 3.24 |
| Knowing which will ski well | 4.19 | 3.86 |

- **Holding out by the flag led the first good ones by 0.90 good days a winter at Alta** (99% +0.24 to +1.62; ahead in 11 winters, level in 8, behind in 2), by 0.10 at Jackson (-1.00 to +1.05). That meets the line set beforehand for offering it to Aybars (0.25 at Alta, not behind at Jackson).
- With one chase it led by 0.67 at Alta (+0.19 to +1.19), with three by 0.48 (-0.14 to +1.14). On this winter's open dates, two chases: 0.81 ahead at Alta (+0.24 to +1.48), **0.38 behind at Jackson** (-0.86 to 0.00).
- At Alta, 36 of 125 trips looked cold and calm: 72% of those skied well, 42% of the rest. At Jackson 42 of 93: 79% and 33%.
- *After the reading,* what the plan does at Alta: with two chases left it passes on a 20"+ storm that doesn't look cold and calm until about Jan 9, then takes any; with one left, until about Mar 1; with three it never passes. It gave up no size on average: its chases brought 33", the first good ones 31".
- Taking only cold and calm storms is a different thing, and not clearly better than going first (2.43 against 2.24): it left 0.6 of the two chases unused and 5 winters of 21 with no good day.

**All of the gain may be waiting alone** (the reviewer's find, after the reading). With the flag ignored, skipping every trip before a set date and then taking the first two of 20"+ gave 2.8 to 3.0 at Alta for dates from Jan 5 to 14, and 3.3 for Feb 15, more than the flag's 3.1. Picking each winter's date from the other winters gave Feb 15 or 16 every time, and 3.3 again (1.10 over the first good ones, 99% +0.05 to +2.24). The flag led a Jan 11 wait by 0.14 and trailed the Feb 15 one by 0.19, neither clear of 0, so it may add nothing to waiting. At Jackson waiting didn't help: 3.2 for Jan 11, 2.4 for Feb 15, 2.7 with the date picked from the other winters, against 3.1.

Alta's early 20"+ trips skied worse; within each stretch, those that looked cold and calm still did better:

| Alta, 20"+ trips that skied well | All | Looked cold and calm | The rest |
|---|---|---|---|
| Dec 15 to Jan 9 | 32% of 28 | 45% of 11 | 24% of 17 |
| Jan 10 to Feb 2 | 48% of 25 | 83% of 6 | 37% of 19 |
| Feb 3 to Mar 6 | 48% of 33 | 90% of 10 | 30% of 23 |
| Mar 7 to Apr 10 | 67% of 39 | 78% of 9 | 63% of 30 |

At Jackson the same four stretches gave 46, 67, 57 and 48%.

**The offer.** The flag met the line fixed beforehand, so it is offered to Aybars as a way to choose between storms: +0.90 good days a winter at Alta (99% +0.24 to +1.62), no clear difference at Jackson. The advice is to leave the "hold out for" sentence as it is, because of the waiting check above, which was made after the reading.

**Why to believe less than the 0.90.** Dealing the same flags out at random among Alta's trips gave a lead that big 0.6% of the time and 0.15 on average (the reviewer's 10,801 deals), so it isn't all chance; it met the line for offering it 20% of the time, not the 3% §40's made-up scores said. The flag's lines were picked on storms of these same winters, so this isn't a fresh test, and it came out far above the 0.25 to expect from a flag as good as §34 saw. Its own test, on days nobody had read, supports the flag at Alta and says nothing of how much a season gains. The flag was tested a day at a time, 4 or 5 days ahead; here one run covers the trip. Sizes are taken as known. **Deviation:** the first run had a slip in the code that left "holding out by the flag" empty (it said "not offered") and showed the other plans; it was fixed (5a87682) and run again with the rules unchanged.

**What could still be wrong**
- Winters differ so much that 22 of them could hardly have shown a gain or a cost here (made-up scores, §40): "Not shown" was the likely answer before the run. The averages are descriptions.
- The day measure is stricter than Aybars and fails their favorite day (Apr 3 2026, 10:1). It knows nothing of terrain openings, crowds or light.
- Sizes are taken as known. With real forecasts holding out loses most of its edge in inches too (§37).
- Three set mornings. The day after a storm, often good, isn't counted.
- Three Alta trips of 20"+ are out because a day couldn't be scored (Jan 5 2008, Feb 17 2009, Dec 21 2015), and Jackson's 2019-20.

Script: `research/chase_quality.py`, `pipeline/test_chase_quality.py`. Inputs: `research-data`, `storm-ski/` and `rendezvous-bowl/`, and `data/alta_collins_daily.csv` on `climo`.

## Can the Total snow map itself be corrected across the West? (PLAN §39; Dec 26 2026)

**For Aybars: no, not to the standard set beforehand, so by the rules there is no corrected map and no second try. Plain Kuchera is the better plain map: on this model its squared miss against the resorts' reports was 39% less than Utah's (27% less on forecasts one to five days ahead, four Colorado resorts).** The corrected map met 17 of 18 marks and beat Kuchera at the gauges and, by a little, at the resorts. It missed the one that matters most for reading a number off it: on forecasts one to five days ahead it still came up short by about a quarter at Copper, A-Basin and Winter Park.

**The mark it missed.** Section 33's 306 whole runs, mornings 1 to 5, reported for each 10" shown:
| Resort | Plain, Utah | Plain, Kuchera | Corrected | Needed |
|---|---|---|---|---|
| Copper | 17.9" | 13.3" | 13.0" | 8 to 12.5" |
| A-Basin | 14.5" | 10.3" | 12.8" | the same |
| Winter Park | 19.8" | 15.2" | 12.8" | the same |
| Steamboat, mid-mountain | 15.4" | 12.5" | 10.7" | the same |

Three of four had to be inside; one was. On those runs the correction barely beat Kuchera in squared miss either (0.84 against 0.88, the four added up; Utah's 1.20). The Kuchera column of this table was worked out after the score, as a description.

**What it did do**
- **The water can be fixed.** Winter water at 821 gauges on two winters it was not built on: the middle gauge caught 1.12 (Colorado), 1.28 (Utah) and 1.07 (Wyoming) times the plain map's, and 0.99, 1.01 and 1.04 times the corrected one's; the typical gap fell from 1.20 to 1.31 down to 1.06 to 1.07. It holds this winter too, on the model version now live (1.02, 1.00, 0.99). But PRISM read most of these gauges in the building winters, so this shows steadiness.
- **With gauges hidden** and guessed from their neighbors, the gap was 1.14 to 1.19: better than either plain map, short of what PRISM gives. This winter so far they do no better than Kuchera in Utah and Colorado. At six gauges PRISM never used: 1.26, against 1.37 plain and 1.24 at Kuchera.
- **At the resorts** (first hours of each run, test winters), squared miss against plain Kuchera's: 0.87 (range 0.72 to 1.05) with the resort left out, 0.79 (0.70 to 0.92) with its own factor. Against plain Utah's: 0.53 and 0.48.
- **Water isn't the whole story.** What was left to the inches (k) ran from 1.05 at Snowbird to 1.54 at Highlands, so one number for the whole map was a poor fit, worst at Highlands (0.79 of the plain map's water, and it needed more).

**Reported for each 10" on the plain map** (first hours of each run, two winters; the ratio at the stake's height)
| | Alta | Snowbird | Jackson | Targhee | Steamboat | Winter Park | A-Basin | Copper | Snowmass | Highlands |
|---|---|---|---|---|---|---|---|---|---|---|
| Utah | 21" | 20.9" | 17.1" | 14.5" | 14" | 16" | 12.4" | 16.1" | 13.7" | 13.2" |
| Kuchera | 16.3" | 16.1" | 11.9" | 10.8" | 11.6" | 12.7" | 9" | 12.1" | 10.7" | 9.5" |

Kuchera missed by less than Utah at all ten (all together 0.61 of Utah's squared miss, range 0.53 to 0.72), so the choice between them isn't close. That says nothing about which formula is better where the water is right: Kuchera makes more snow of each inch, and this model is short of water, so the two errors offset.

**What it means for the map's colors.** They use the ratio at the model's own ground, which is lower than the stakes. On the five runs the app held on Dec 25, Kuchera's color at the pin was 0.82 of its number at Alta's stake, 0.81 at Jackson's and at Steamboat's summit, and 0.90 to 1.02 at the others. So at Alta the plain Kuchera map shows about half of what gets reported.

**A lead: the 15-day chart's European line reads low against Jackson's own reports.** Jackson reported 13.8" for each 10" of it on the test winters (same water, first hours), and it missed by more than plain Kuchera (0.169 against 0.120). At Alta it holds (10.8 to 10.9", miss 0.07 to 0.08 against Kuchera's 0.20). Jackson's factor comes from a gauge on Teton Pass, and the resort's headline looks to be the higher of two stakes (three days checked), so part of this may be the yardstick. Nothing changes on it here; it goes to `IMPROVE.md`.

**What could still be wrong**
- **The missed mark is about the size of a known mismatch.** NCAR's copy of the runs, which the correction was built on, holds 1 to 12% more water at these four resorts than the copy the map and section 33's whole runs come from (5 to 8% by the reviewer's count). Without it the four averages would come to about 12.4, 12.1, 11.9 and 10.2" for each 10", all inside. It was written down before the score and not allowed for, so the miss stands; setting it right now and calling it a pass would be tuning to the answer.
- **What could reopen it:** the same rules with the correction built on the map's own copy, read once on runs nobody has scored, this winter's, after April 30 2027.
- Ten resorts, two test winters, last season's model version; resorts' headline numbers, one stake each.

**What follows (a proposal; how the app looks is Aybars's call):** the Total snow map shows one plain map, at Kuchera's ratio, labeled as the model as it comes, with no resort table and no ratio switch.

Tables: `research-data`, `west-snow/`. Script: `research/west_correction.py`.

## Where our snow number starts (PLAN §41; Dec 26 2026)

**For Aybars: no, our call should not start from the 15-day chart's corrected numbers. At Jackson they miss by more. At Alta neither start is shown better overall, and in warm storms the corrected numbers run far too high: on average 1.4 times what fell.** Nothing in how a call is made changes.
So the two sets of numbers can't be merged by moving our call. What the app shows beside the call is a design choice, and this page only says what each set is worth.

Six winters of past forecasts, storm totals of 2 or 3 mornings, first due 3 to 8 mornings out, inches at the Collins stake and Rendezvous Bowl. "Today's start" is the middle of Utah's two lines, a tenth higher at Alta from January. "Corrected" is the middle of the chart's European and American. Rules and code were reviewed twice and fixed before the run (b7cb9c3). Ranges are 95%.

| | Reading | Reports above today's start (half is right) | Above the corrected | Average miss, today's / corrected | Corrected misses by less | Winters closer | Start over what fell, today's / corrected |
|---|---|---|---|---|---|---|---|
| **Alta** | **Keep today's start: not settled** | 56% (51 to 62) | 46% (40 to 51) | 6.95" / 7.08" | -1.8% (-7.4 to 3.1) | 3 of 6 | 0.80 / 0.97 |
| **Jackson** | **Keep today's start: the other is worse** | 54% (49 to 60) | 60% (54 to 65) | 5.45" / 5.60" | -2.8% (-4.3 to -1.1) | 1 of 6 | 0.82 / 0.76 |

**Alta**
- **A near tie by the miss, not a proven one.** The range had to stay above -5% to count as "as close"; it reaches -7.4%. It reads "not settled" with Utah's level 5% lower or higher too.
- **On average the corrected inches are right** (0.97 of what fell, where today's start holds 0.80), but a most likely number has to sit in the middle, and there the two are about equally off, on opposite sides.
- **Warm storms are where it fails.** At -7 C or warmer 400 m above the stake (620 totals, 37 blocks), 26% of reports beat the corrected start (16 to 38), it held 1.44 times what fell, and it missed by 25% more than today's (4 to 45). Today's start ran 1.11 times what fell there. That mixes in November and December, which never get the tenth (worked out after the result): from January to April 10 today's start ran 1.03 with the tenth and 0.94 without, the corrected one 1.29 (380 totals, 23 blocks); in November and December, 1.24 and 1.74 (240, 16).
- **Without the warm storms** the reading would have been "Switch: as close" (+1.0%, -4.2 to 5.3). The rules don't allow that road: the main reading had to pass first. It is a lead, on winters now read.
- **Averaged with NBM's own snow** (to 6 mornings out) the corrected start is a little closer, 3.6% (0.3 to 6.5), because NBM runs low at Alta and pulls both down: 64% and 57% of reports beat the two mixes. That was version 4 of NBM; today's is 5.
- **It is the American that the correction hurts** (6.2% more miss, 0.8 to 12.2); the European alone gains by it (7.5%, 0.6 to 13.2), as its raw water runs far short.
- 2021-22 and last winter count most against the corrected start; 2022-23 to 2024-25 lean its way.

**Jackson**
- **The corrected start is the lower of the two there, and today's already runs a little short.** 60% of reports beat the corrected one (the range starts at 54), and more for bigger storms: 70% at 15" and up (62 to 79). It is worse at every level of Utah's lines, on the 5 am clock, and with NBM weighed in.
- This fits what §39 saw on the chart's European single run. The factor behind both comes from a gauge on Teton Pass, not from the Bowl. The gap is small in inches (0.15" on a 5.5" miss). It also fails §41's own check for a start that reads low there, so this isn't asked again before that factor has had a test at the Bowl.

**What makes warm storms read high at Alta** (after the result, no reading; `our_start.py after`; storms where the stake also has water)

| Forecast temperature, 400 m above the stake | Totals / blocks | Reports above today's start | Above the corrected | Today's over what fell | The corrected | The chart's water over the stake's | Snow ratio, the chart's / the stake's |
|---|---|---|---|---|---|---|---|
| Under -13 C | 814 / 46 | 64% (55 to 73) | 54% (44 to 63) | 0.69 | 0.82 | 0.88 | 14.4 / 15.5 |
| -13 to -11 C | 809 / 66 | 59% (51 to 66) | 52% (44 to 59) | 0.76 | 0.91 | 1.04 | 12.7 / 14.6 |
| -11 to -9 C | 1,175 / 72 | 60% (51 to 68) | 51% (42 to 60) | 0.78 | 0.94 | 1.02 | 11.7 / 12.7 |
| -9 to -7 C | 981 / 60 | 55% (47 to 63) | 40% (32 to 49) | 0.85 | 1.04 | 0.94 | 10.5 / 9.5 |
| -7 to -5 C | 424 / 37 | 41% (29 to 55) | 28% (18 to 39) | 1.04 | 1.32 | 1.19 | 9.2 / 8.3 |
| -5 C and warmer | 196 / 14 | 32% (12 to 60) | 21% (7 to 43) | 1.40 | 1.98 | 1.56 | 7.7 / 6.1 |

- **Our own start leans the same way:** low in cold storms (it holds 0.69 of what falls under -13 C) and high from about -5 C, though that last row is only 14 blocks.
- **Both halves run high in warm storms:** too much water, and too fluffy a snow ratio. Past a run's first 84 hours the chart takes a flat 10% off instead of the bend with temperature, and the ratio column has the shape of that bend: too dense below about -9 C, too fluffy above. Putting the bend back would mend only part of it, about 1.44 down to 1.27 by arithmetic, since the water is the larger half; and §24 found the bend no help at 6 and 9 days on another model.
- Part of the water excess may be rain or wet snow the stake's gauge caught badly, or simply that the biggest warm forecasts tend to shrink; this can't tell them apart.
- **For New Year's** (12z 12/25 runs, forecasts only): the December 31 to January 1 wave at Alta is about -7 C by this measure, right at that line, so the chart's 12" for it leans high. January 2 and 3 are near -8 C, a kind where the chart leaned a little high too (40% of reports above it, 32 to 49). The logged calls (10" and 14") already start from Utah's lines and stay as they are.

**What could still be wrong.** Utah's past charts are rebuilt from this fall's, and none from January to April has been seen. All six winters were read before for near relatives of this question. 00z runs only; the chart's AI ensemble, a third of what it draws, is not in this. The Bowl's day is inferred, though both clocks read the same.

Tables and the cut-down forecasts: `research-data`, `our-start/`. Scripts: `research/our_start.py`, `pipeline/test_our_start.py`.

## The 15-day chart's ranges at Utah's level (PLAN §42; Dec 26 2026)

**For Aybars: at Alta the 15-day chart's ranges are about right as they are, and showing its models at Utah's level would break them: over the whole run 28% of reports would top the "possible" range instead of 11%, where 10% is right. At Jackson Utah's level is the better of the two, and both run low.**
So one level for both places has a price at Alta. The average miss there is about as good either way, but Utah's level runs a quarter low, and its ranges and chance of a big storm run low with it.

The redesign proposed showing the European and American at the level of Utah's charts, so that they match where our call starts. Each member's snow was moved to that level as it would do it, on six winters of past runs, both models together. Rules and code were reviewed twice and fixed before the run (63494d8). In brackets: 95%.

| Reports over the top of the possible range (10% is right) | Gauge's level (the chart now) | Utah's level | Reading |
|---|---|---|---|
| **Alta, whole run (mornings 2 to 14)** | 11% (7 to 16) | 28% (21 to 34) | **Worse** |
| **Alta, three mornings first due 10 to 12** | 11% (9 to 14) | 21% (17 to 25) | **Worse** |
| Alta, three mornings first due 3 to 7 | 12% (8 to 16) | 24% (19 to 29) | Worse |
| **Jackson, whole run** | 30% (22 to 39) | 20% (14 to 27) | **Better** |
| **Jackson, three mornings first due 10 to 12** | 20% (16 to 25) | 17% (12 to 21) | **No difference shown** |
| Jackson, three mornings first due 3 to 7 | 28% (22 to 33) | 21% (17 to 26) | Better |

**Alta**
- **As it stands the chart holds up to day 14.** Its possible range held 81% of whole runs and 81 to 85% of three-morning totals, its likely range 50 to 55% (half is right), and its average came to 0.96 to 0.98 of what fell. This is the first grade of those ranges in inches.
- **That is six winters together; one winter swings a lot.** Over the whole run the gauge's level ran from 0.76 of what fell in 2022-23 (31% over the top) to 1.57 last winter (none). Utah's level sat nearer 10% in 2021-22 and last winter, the gauge's in the other four.
- **At Utah's level it runs low and too narrow:** 69% of whole runs inside, the average at 0.75 of what fell. Snow of 12"+ in three mornings first due 3 to 7 came 59% of the time in these windows; 54% of members had it at the gauge's level, 42% at Utah's.
- **The averages don't settle it.** Utah's level misses by a little less past day 9 and on single mornings, a little more on nearer storms and a tenth more on the whole run.
- §41 still stands beside this: in warm storms the gauge's level averaged 1.44 times what fell, and our own call would do no better starting from it.

**Jackson**
- **The chart runs low at both levels.** At its own, only 60% of whole runs landed inside the possible range, and the average was 0.78 of what fell; at Utah's 69% and 0.84. Utah's level is a small step the right way, not a fix. That needs new factors (`IMPROVE.md`).
- **Its chance of a big storm runs low too:** 12"+ in three mornings first due 3 to 7 came 48% of the time in these windows, where 31% of members had it at the gauge's level and 35% at Utah's.

**Each model alone** holds less than the two together: at the gauge's level 72 and 74% at Alta and 59 and 63% at Jackson, on three mornings first due 3 to 7. The app shows those ranges too.
**One ratio for the whole run** in place of one a morning changes nothing: 27 and 20% over the top.

**What could still be wrong.** §41's limits. The rebuilt Utah level stands on this fall's charts. The European AI, a third of the chart, has no Utah line and one past winter, so nothing here covers it. The windows share the same storms. Three mornings count only where the two levels averaged 5"+.

Tables and the cut-down forecasts: `research-data`, `our-start/chart-level.md` and `our-start/far/`. Scripts: `research/chart_level.py`, `pipeline/test_chart_level.py`.

## Do Alta's early-winter storms ski worse, and does waiting for later ones pay? (PLAN §43; Dec 26 2026)

**For Aybars: this gives no reason to save an Alta chase for later in the winter, or to hurry one. On 44 winters from 1957-58 to 2003-04, not scored before, 50% of the 20"+ storms before Jan 10 skied well against 53% of later ones: too close to call (later storms from 9 points worse to 14 better). Taking no chase before Feb 15 didn't pay: 2.7 good ski days of a possible 6, against 3.0 for the first two 20"+ storms (33 winters).** So the lead from the winters since 2004-05 (part 4 of "Does holding out for a bigger storm get better skiing?") did not carry over to older ones. This can't tell those winters' luck from a change since then. No rule card, and nothing here for or against any one storm.
**What did repeat is the wind:** days of early-winter storms were too windy about twice as often as later ones, in both sets of winters. Later storms had heavy snow more often in the older winters, which evened it out.

Rules and code were fixed before any older storm was scored (d0c00df, revised after review in 6f0cf89). A storm here is §40's trip: three set mornings at Alta that brought 20" or more. Skied well means two or more of them were good days: fresh, light, calm and cold.

| First morning | Storms | Skied well | Good days of 3 | Days not fresh | Heavy snow | Too windy | Too warm |
|---|---|---|---|---|---|---|---|
| **Dec 15 to Jan 9** | 42 | 50% | 1.50 | 12% | 29% | 27% | 3% |
| **Jan 10 to Apr 10** | 179 | 53% | 1.53 | 15% | 37% | 14% | 7% |
| Jan 10 to Feb 2 | 44 | 48% | 1.57 | 13% | 32% | 22% | 4% |
| Feb 3 to Mar 6 | 73 | 53% | 1.53 | 16% | 34% | 16% | 10% |
| Mar 7 to Apr 10 | 62 | 55% | 1.50 | 13% | 43% | 7% | 6% |

- **1. Do early storms ski worse? "Not decided."** Later storms skied well 3 points more often (90% range -9 to +14). A gap of 10 points or a little more can't be ruled out; the 25 points of the newer winters can.
- **2. Does waiting until Feb 15 pay? "Not there."** 0.30 fewer good days a winter over 33 winters with full records (-0.76 to +0.18): ahead in 8, level in 9, behind in 16. The newer winters' gain was 0.73 scored this way.
- **Would the test have seen it?** Had the pattern been as strong as in the newer winters, 1 would have said "Holds" 86% of the time and 2 48%; neither ever said "Not there" then.
- **A stricter count** (the reviewer's: only storms with every balloon reading) gives 43 against 51%, 8 points (-4 to +21), and the same two answers.
- **By the rules:** neither holds, so no card, and the lead leaves `TODO.md`.

**After the reading** (descriptions)
- *Wind and weight trade places.* Early days were too windy 27% of the time against 14% later (13 points apart, 90% range 5 to 22); in the newer winters 41 against 20%. Later days had heavy snow more often, 37 against 29% (8 points, 1 to 15), and that evened it out. In the newer winters heavy snow was level, 35 and 36%.
- *No other date is shown to help.* Taking nothing before Jan 1, Jan 10, Jan 14 or Feb 1 gave 3.27, 3.12, 3.12 and 2.91 against 3.00, none clear of 0; nothing before Mar 1 gave 2.36, clearly worse.
- *The two clocks agree.* Early and later storms skied well 50 and 50% of the time while the observer read in the morning (to 1985-86), 50 and 56% since.
- *All 66 winters together,* the ones the idea came from included: 42% of 73 early storms and 54% of 281 later ones. With them the gap is 12 points (90% range 1 to 22), without them 3.
- *What it does to the cold-and-calm plan of §40's part 4:* part of its gain may be the calendar's, and that part didn't show up here. The flag itself wasn't tested on these winters (no past forecasts). A judgment, not a test: expect less than the 0.90 in other winters.

**What could still be wrong.** Those winters were colder and snowier than today's, so a change since then would look like this too. **Light** is judged from the temperature aloft, not measured. From 1986-87 the observer's day ends in the afternoon, so that night's snow misses Fresh. 12 storms with a missing number are out, and so are 1970-71 to 1972-73, whose balloons have little or no wind. Closures, thin early cover, crowds and light are unseen. Alta only: Jackson has no record that old.

Script: `research/early_winter.py`, `pipeline/test_early_winter.py`. Tables and the old balloons: `research-data`, `chase-bar/`.

## Our own ranges at Alta and Jackson (PLAN §44; Dec 26 2026)

**For Aybars: the wider ranges in use since December 22 mostly cover what broke the 15-day chart's, so no change is proposed. 4 to 8 mornings out, 11% of storms beat the top at Jackson, where 10% is right, and 14% at Alta: maybe a little low there, not settled. At our old widths it would have been 22% and 24%.**
Two things beside that, seen after the result, which decide nothing yet: our odds of a big storm run short (12"+ came 54% of the time at Alta where a brief would have said 44%, and 43% against 36% at Jackson), and cold storms at Alta beat the top 20% of the time (14 to 27).

Six winters of past forecasts, totals of 2 or 3 mornings first due 4 to 8 mornings out, 6"+ most likely, inches at the Collins stake and Rendezvous Bowl. The most likely is where our calls start (the middle of Utah's two lines, a tenth more at Alta from January 1), with the rule's range around it. Rules and code were reviewed twice and fixed before the run (3eda737). In brackets: 95%.

| | Over the top (10% is right) | Reading | Under the bottom | Over the most likely (half is right) | Calls / ten-day blocks |
|---|---|---|---|---|---|
| **Alta** | 14% (10 to 19) | **Not settled** | 11% (8 to 14) | 56% (49 to 62), not shown low | 3,274 / 80 |
| **Jackson** | 11% (8 to 14) | **About right** | 7% (5 to 9) | 52% (46 to 57), not shown low | 3,071 / 80 |
| Alta at our habit before the rule (0.50 to 1.70 times) | 24% (20 to 30) | – | 20% (16 to 24) | the same | |
| Jackson, the same | 22% (17 to 27) | – | 18% (14 to 22) | the same | |

- **"Not settled" at Alta misses "Too low" by a point:** 15% was the line, and the other two marks were met. One winter decides much of it: 25% in 2022-23, 7% to 15% in the other five. The test finds a top that is a fifth too low only about one time in three, so this doesn't clear it.
- **A higher top would be right more often and no better on balance.** A raise of 15% brings Alta to 10% over, but the extra width costs what it saves (score 2.96 against 2.97, lower is better), and the odds barely move: one point for 12"+, two for 18"+, three for 24"+. A most likely a tenth higher does as much for the top and about as well by the score (2.93); §44 proposes neither.
- **Why these hold where the chart's range at the same level broke** (24% over the top): the rule's range is wider than the ensembles' own.

**The odds run short** (`our_range.py after`, written after the result, so a lead and not a finding). They are made from the same range and most likely.

| | Most likely over what fell | 12"+, said / came | 18"+, said / came |
|---|---|---|---|
| **Alta, all** | 0.80 | 44% / 54%, +10 points (5 to 15) | 26% / 36%, +9 (4 to 15) |
| Alta, colder than -11 C 400 m above the stake | 0.74 | 44% / 57%, +13 (7 to 19) | 27% / 39%, +12 (5 to 19) |
| Alta, -7 C and warmer | 1.12 | 39% / 33%, -6 (-17 to 8) | 21% / 16%, -5 (-13 to 5) |
| **Jackson, all** | 0.83 | 36% / 43%, +7 (2 to 12) | 17% / 20%, +3 (-1 to 8) |
| Jackson, colder than -11 C | 0.73 | 36% / 51%, +15 (9 to 21) | 17% / 27%, +10 (4 to 15) |
| Jackson, -7 C and warmer | 1.09 | 38% / 29%, -9 (-19 to -3) | 19% / 8%, -11 (-15 to -5) |

- **At Alta everything colder than -7 C runs short** (from -11 to -7 C: 46% said, 58% came for 12"+); **at Jackson only storms colder than -11 C do.** Our start holds about three quarters of what falls in the coldest, and a tenth too much in warm ones. The top is beaten by 20% and 15% of cold storms, and by 5% and none of the warm.
- **The snow ratio is the likeliest cause (the reviewer's check).** Snow on the board per inch in the gauge fell from 17.4 in cold storms to 6.5 in warm ones at Alta, where Utah's ratio only goes from 15.9 to 9.9; the models' water kept about the same share of the gauge's in all three groups. Jackson has the same shape, on a gauge at Teton Pass. The January tenth and the 6" cut don't explain it.
- A start that follows the storm's temperature better might mend the odds and the ends together. It needs its own test (`IMPROVE.md`).

**What could still be wrong.** The start is rebuilt from this fall's charts, and a real call moves off it for NBM, the experts and the flow; those steps aren't graded here. All six winters were read before, and three helped set the shares. First due 9 isn't in the data, and calls 1 to 3 mornings out are ranged by judgment and weren't read. 00z runs only.

It bears on the card "Ranges widen with distance", whose evidence so far is water at gauges. Tables: `research-data`, `our-start/our-range.md` and `our-range-after.md`. Scripts: `research/our_range.py`, `pipeline/test_our_range.py`.

## The 15-day chart at Jackson, raised to Rendezvous Bowl (PLAN §45; Dec 26 2026)

**For Aybars: yes, a better factor mends most of it. The chart's Jackson snow should be 1.23 times what it shows now. On six past winters it then held 0.95 of what fell instead of 0.78, and 15% of reports beat the top of its "possible" range instead of 30%, where 10% is right.** That is clearly better than today's numbers, and by a narrow margin better than Utah's, the other set on his card.
Our Jackson call could start from the same numbers with nothing lost, except in warm storms, where the raised chart reads too high. So Jackson can go from two sets of numbers to one, near enough. Nothing is live: it changes forecast numbers, so it waits for his yes.

**Why it read low.** The chart's water is set to a gauge on Teton Pass, 8.5 km from Rendezvous Bowl and 1,400 ft lower. Over 31 winters the Bowl's stake got 15.9" of snow for each inch of water in that gauge; the chart makes 12.9". The step between them, 1.23, belongs to the place, so it goes on every model alike. Each winter below was scored with a step and factors made without it. Rules and code were reviewed and fixed before the run (4bc1152). In brackets: 95%.

**The chart shows the Bowl's stake,** the one our calls are scored on. The resort's own headline is judged apart, below.

| | Aim | The chart now | Utah's level | Raised to the Bowl |
|---|---|---|---|---|
| **Reports over the top of "possible", whole run (mornings 2 to 14)** | 10% | 30% (22 to 39) | 20% (14 to 27) | **15% (9 to 22)** |
| Three mornings, first due 3 to 7 | 10% | 27% (22 to 33) | 21% (16 to 26) | 16% (12 to 20) |
| Three mornings, first due 10 to 12 | 10% | 20% (15 to 25) | 16% (12 to 21) | 13% (10 to 17) |
| Reports over the top of "likely", whole run | 25% | 46% (37 to 55) | 38% (30 to 47) | 30% (22 to 37) |
| Whole-run average over what fell | 1.00 | 0.78 | 0.84 | 0.95 |
| Whole-run average miss | | 13.5" | 12.7" | 12.6" |
| 12"+ in three mornings, first due 3 to 7: share of members (it came 47% of the time) | 47% | 30% | 34% | 42% |

742 whole runs in 43 blocks; 2,214 and 1,767 three-morning windows in 82 and 84.

**Reading 1, the chart: "Use the Bowl's factor."** Against today's it reads Better in all three windows. Against Utah's it reads Better on the whole run (-7 to -3 points); on three mornings it is ahead by 3 to 5 points, short of the 5 that count.
- **Over Utah's level it is a narrow win.** The top is 5.3 points nearer, where 5 count, and both ends together are 10.2 points off against 10.7: Utah's has the right 10% of reports under the range, the raised chart 15%. Without 2022-23, without 2024-25, or on the 5 am clock the words would be "not shown better than Utah's level" (the reviewer's check, after the result). What it has over Utah's is the level: averages and big-storm odds closer to what came. Over today's level it wins without any one winter but last, which ran high.
- **The ranges are still a little narrow.** 70% of whole runs land inside "possible", where 80% should, and as many now fall under it as over it (15% each). A factor moves a range; it can't mend its width.
- **One winter still swings a lot:** 0.79 of what fell in 2022-23, 0.80 in 2020-21, 1.29 last winter, when nothing beat the top.
- **Single mornings and storms past day 9 miss by 1 to 4% more** than now (single mornings 1 to 3% more than at Utah's level too). The gain is in the ranges, the totals and the odds, not in calling a given morning.

**Reading 2, our call: "Switch: as close; not for warm storms."** The same question as §41, at Jackson only (4,242 storm totals, 82 blocks).

| Storm totals | Reports above our start today / the raised chart | Average miss | Start over what fell | Reading |
|---|---|---|---|---|
| **All** | 54% / 47% | 5.37" / 5.37" | 0.82 / 0.93 | Switch: as close (-0.1%, -3.2 to 2.6) |
| Averaged with NBM, to 6 mornings out (1,778, 78 blocks) | 69% / 64% | 5.25" / 5.05" | 0.69 / 0.74 | Switch: closer (3.8%, 2.3 to 5.0) |
| Warm storms, -7 C or warmer 400 m above the stake (277, 26 blocks) | 44% / 32% | 3.07" / 3.42" | 1.10 / 1.23 | Reads high: left out |
| All but the warm ones (3,965, 81 blocks) | 55% / 48% | 5.53" / 5.51" | 0.81 / 0.91 | Switch: as close (0.4%, -2.8 to 2.9) |

It holds with Utah's level 5% either way and on the 5 am clock. "As close" is not "better": the case for it is one set of numbers.

**A tilt with temperature was tried once and not kept.** Fitted on the other five winters it came out steady, 5.2 to 6.3% less snow a degree C warmer, but storm totals missed by no less (0.1%, -3.4 to 3.4). Written after the result, no reading:

| Forecast temperature, 400 m above the stake | Totals / blocks | Over what fell: our start today / the chart now / raised / raised and tilted | Average miss, same order |
|---|---|---|---|
| Under -13 C | 1,011 / 52 | 0.71 / 0.66 / 0.80 / 1.01 | 6.3 / 6.6 / 6.1 / 6.6" |
| -13 to -11 C | 1,051 / 72 | 0.72 / 0.66 / 0.81 / 0.84 | 6.2 / 6.5 / 5.9 / 5.9" |
| -11 to -9 C | 1,198 / 72 | 0.87 / 0.81 / 0.99 / 0.93 | 5.2 / 5.2 / 5.3 / 5.2" |
| -9 to -7 C | 695 / 53 | 1.04 / 0.96 / 1.17 / 0.98 | 4.0 / 3.9 / 4.3 / 4.0" |
| -7 C and warmer | 249 / 26 | 1.09 / 1.00 / 1.23 / 0.89 | 3.1 / 3.0 / 3.5 / 3.3" |

So even raised, the chart runs a fifth low in cold storms and about a fifth high from -9 C up. The tilt evens that out on average and costs as much in single cold storms as it saves elsewhere. The same lean shows in our own calls' start.

**Its odds now read true** (also after the result): when the members' share with 3"+ on a single morning, 10 to 14 mornings out (4,118 of them), averaged 18, 32, 48 and 67%, it came 19, 35, 50 and 64% of the time (now: 18, 32, 47 and 65% said, 22, 41, 54 and 66% came). For 12"+ in three mornings first due 10 to 12 (2,433): said 17, 32, 48 and 65%, came 21, 36, 44 and 71%.

**The resort's own headline, judged apart.** It adds up to 1.08 times the Bowl's stake on the 831 mornings both reported. So a chart that is right at the Bowl sits under it, as it should: 8 to 15% here. Raised, the chart still comes closest of the three (reported mornings only, 5 am clock; the private file was read where it is):

| Against the headline | Reports over the top of "possible", the chart now / Utah's / raised (10% is right) | Average over the headline |
|---|---|---|
| One morning, 2 to 9 | 22% / 19% / 15% | 0.71 / 0.77 / 0.86 |
| One morning, 10 to 14 | 15% / 14% / 11% | 0.75 / 0.82 / 0.92 |
| Three mornings, first due 3 to 7 | 32% / 26% / 20% | 0.69 / 0.75 / 0.85 |
| Three mornings, first due 10 to 12 | 23% / 19% / 16% | 0.73 / 0.80 / 0.89 |


**What could still be wrong.** All six winters were read twice before for near relatives of this question. The Bowl and the gauge drift: 15.0" an inch in the first ten winters, 17.5 in the last six, and this December's 12 mornings sit at 11.6. The European AI takes the step on trust: it has one past winter. The single run holds 0.91 of what fell with the step over 300 days of first hours in two winters (0.74 now), on a copy that runs 1 to 12% wet. Utah's past lines are rebuilt from this fall's charts. 00z runs only.

Tables: `research-data`, `our-start/jackson-bowl.md`, `jackson-by-temperature.md`. Scripts: `research/jackson_bowl.py`, `pipeline/test_jackson_bowl.py`.

## Do our odds of a big storm run short? (PLAN §46; Dec 26 2026)

**For Aybars: at Alta, yes, a little. On 15 winters nobody had read for this, 12"+ came about 5 points more often than a brief would have said, against 10 points on the six recent ones that raised the question. At Jackson the older winters don't show it.**
**Starting our Alta call at the middle of the 15-day chart's two lines, except in warm storms, would give one set of numbers there, and that is its case. It is about as good as today's start, not sharper: on the six recent winters it says 53% for 12"+ where 56% came (today 46%), on the older ones about 3 points too much, with a somewhat larger miss. It's offered as a trial; nothing changes without your yes.**

Calls of 6"+ first due 4 to 8 mornings out, 2 or 3 mornings, with the rule's own range and odds. Rules and code were reviewed twice and fixed before the run (b16d95ac). In brackets: 95%.

**1. Is it more than luck?** Older winters, 2000-01 to 2018-19 less 2003-04, from five members of the American ensemble (Alta from 2004-05).

| | Calls / winters | 12"+, said / came | Shortfall as read | With what five members hide put back | Reading |
|---|---|---|---|---|---|
| **Alta** | 2,459 / 15 | 46% / 48% | +2 points (-2 to 6) | +5 (1 to 9) | **More than luck** |
| **Jackson** | 2,908 / 18 | 38% / 34% | -4 (-9 to 1) | +1 (-4 to 6) | **Not settled** |

- **The points put back decide Alta's reading;** without them it's "Not settled". Five members say a little too much, by 3 points at Alta and 5 at Jackson on the recent winters. That was set before the run, and forecasts alone gave about the same.
- **It comes and goes by winter.** Alta ran short by 16 to 18 points in 2022-23, 2023-24 and 2024-25 and by 2 or less in the other three recent winters; 7 of the 15 older ones ran short.

**2. What mends it?** The six recent winters, each start made without the winter it is tried on.

| | Odds score against today's | Better in | 12"+, said / came | 18"+, said / came | Average miss | Over the top / under the bottom | Passes? |
|---|---|---|---|---|---|---|---|
| **Alta** today | | | 46% / 56% | 26% / 36% | 7.32" | 14% / 11% | |
| A raise (1.32 on Utah's middle) | 3.1% lower (-1.7 to 7.2) | 3 of 6 | 54% / 56% | 34% / 36% | 7.33" | 9% / 15% | No, the odds score |
| A lean (3% a degree, times 1.38) | 4.7% (-1.1 to 9.8) | 3 of 6 | 55% / 56% | 35% / 36% | 7.29" | 8% / 15% | No, the odds score |
| **The 15-day chart's start** | 3.5% (-1.0 to 7.4) | 3 of 6 | 53% / 56% | 33% / 36% | 7.29" | 10% / 14% | **Yes** |
| **Jackson** today | | | 36% / 43% | 17% / 20% | 5.58" | 11% / 7% | |
| A raise (1.14) | 0.4% (-2.7 to 2.8) | 4 of 6 | 42% / 43% | 22% / 20% | 5.62" | 7% / 9% | No, the odds score |
| **A lean (3% a degree, times 1.10)** | 2.5% (-0.3 to 4.8) | 5 of 6 | 41% / 43% | 21% / 20% | 5.50" | 7% / 9% | **Yes** |
| The 15-day chart's start, raised as in §45 | 1.0% (-2.2 to 3.5) | 4 of 6 | 41% / 43% | 21% / 20% | 5.58" | 8% / 9% | No: its far end is -2.2%, the limit -2% |

- **The chart's mark was "does no worse", not "is sharper":** its case is one set of numbers. The raise and the lean had to be sharper on the older and recent winters together, and only Jackson's lean was (2.5%, 0.5 to 4.3).
- **The lean with temperature is real at Jackson on the older winters** (1.8%, 0.1 to 3.7), not shown at Alta (0.9%, -1.2 to 2.7). It came out at 3% less snow a degree C warmer whichever winter was left out, but for one (4% without 2005-06).
- **By the rules, two starts are put forward: the chart's at Alta, the lean at Jackson.**

**3. A gap in the rules, seen after the result.** The lean's size was tried on the older winters with a level made for them, never with the level that would go live. So both starts were tried as they would go live on every winter, all read from five members (`after`; no reading; winters weigh alike). Five members say about 3 points more at Alta and 5 at Jackson than the start we use.

| | Odds score against today's | Better in | 12"+: today said / it would say / came | Average miss, today's / it |
|---|---|---|---|---|
| Alta, the chart (a stand-in: today's start times 1.17 cold, 1.21 in between, 1 warm), 15 older winters | 2.3% higher (5.7 higher to 0.8 lower) | 4 of 15 | 45% / 53% / 47% | 7.18" / 7.62" |
| The same, all 21 | 1.0% higher (4.1 higher to 1.8 lower) | 7 of 21 | 46% / 53% / 49% | 7.43" / 7.77" |
| Jackson, the lean times 1.10, 18 older winters | 3.4% higher (0.5 to 6.9) | 5 of 18 | 38% / 42% / 33% | 5.53" / 5.73" |
| The same, all 24 | 2.4% higher (0.2 to 4.9) | 8 of 24 | 38% / 43% / 35% | 5.64" / 5.79" |

- **Five members flatter a lower start.** On the recent winters they cost the two starts 3.2 and 2.7 points of score against the whole start. Put back, with section 1's points: over all winters **Alta's chart start says 53% where about 52% would come, and scores about 2% better than today's (not clear of 0); Jackson's lean says 43% where about 40% would, today's 38%, and scores level.** That correction is itself made after the result, from six winters, with no range.
- **So on winters nobody had read, Alta's chart start is about as good as today's, not better:** it overshoots by about 3 points at 12"+ and 18"+, more reports fall under its bottom (20% against 16%), and it misses by 6% more, about half of that from the five members. Jackson's looks like a wash.
- **Why the groups differ:** mostly not the forecasts: per inch of water in the nearest gauge they hold nearly the same snow at Alta in both, and 5% less in the recent winters at Jackson. The stakes caught 7% and 8% more snow per inch of gauge water in the recent winters. That can be the stakes, or the winters.

**What is offered.** *Alta: yes, as a trial, for the sake of one set of numbers.* Our number and the chart become one outside warm storms (13% of calls), where the chart reads too high and today's start stays. On the recent winters, the only ones with the chart itself, its odds are closer and its miss no larger; the older ones say it costs a little. It would start with the first storm after New Year's. *Jackson: not yet.* The lean passed its marks, but the wider check takes most of its gain away, and it would add a third way of making a number there. It is graded with Alta's on this winter's saved runs after April 30.

**On the newest runs** (12z 12/25, forecasts only; the logged New Year's calls stay):

| | Today: most likely, range, odds of 12 / 18 / 24"+ | Changed |
|---|---|---|
| Alta, reports Dec 31 and Jan 1 (warm, -5 C) | 9", 3 to 20", 30 / 15 / 5% | The same |
| Alta, Jan 2 and 3 (-9 C) | 14", 4 to 31", 55 / 35 / 20% | 19", 6 to 38", 70 / 50 / 35% |
| Jackson, Dec 31 and Jan 1 (-7 C), the lean | 13", 5 to 25", 55 / 25 / 10% | 12", 4 to 24", 50 / 25 / 10% |
| Jackson, Jan 2 and 3 (-10 C), the lean | 7", 1 to 18", 25 / 10 / 5% | The same |

Over the six recent winters the usual step at Alta was 2" up, 0 to 4" in most calls. Jan 2 and 3 is one of the larger ones, because the chart's European is far wetter than Utah's.

**How it would run live** (`big_odds.py live`, after the result). The chart's saved runs hold no temperature, so it is read back from their snow ratio (here by morning; `fam_total.py` does it by 6 hours). That way half as many storms count as warm (7% of calls against 13%) and the marks hold: odds score 3.3% lower (-1.4 to 7.3), average miss 7.33" against 7.32", 10% over the top, 14% under the bottom. **A storm near -7 C can change sides from one run to the next:** 3% of runs a day apart do, and then our number moves 4" at the median (one in ten by 9" or more) where today's moves 2". On all runs it moves 2" either way.

**What could still be wrong.** The recent winters have been read several times. The older ones stand on one model's five members and one level set on other winters, and the check in part 3 uses a stand-in for the chart at Alta, as no older chart exists. The storm's temperature comes from the model in the test; live it has to be read from the chart's runs. A real call moves off its start for NBM and the experts, and that isn't graded here.

It bears on the card "Alta's start, January to April", which the chart's start would replace except in warm storms. Tables: `research-data`, `our-start/big-odds.md` and `big-odds-after.md`; the older winters' temperatures are in `our-start/older/`. Scripts: `research/big_odds.py`, `pipeline/test_big_odds.py`.

## Does "cold and calm" pick the better-riding days at Jackson too? (PLAN §47; Dec 26 2026)

**For Aybars: not shown. Changes nothing today.** At Jackson, a powder day called cold and calm 4 or 5 days out rode better than one not called so 43% of the time, the same 29% and worse 28%. That leans the way Alta's did (57, 27, 17%), but the first two winters show nothing, and it did no clearer job than the forecast's inches. The flag stays an Alta line. The test compares Jackson's powder days with each other, so it says nothing about Jackson against Alta.

**How.** Rules, cutoffs and code were reviewed and committed before any fresh day's words were read (be0b4bc, c0cc7bc), and the result was read once. The record is the Bridger-Teton Avalanche Center's dated field reports from people who were out in the Tetons that day, with its bulletins: public only since November 2022, so four winters. Of 153 fresh days at Rendezvous Bowl, 142 had words and 106 said how the snow rode, in 34 spells. The cutoffs are Alta's, unchanged. The two blind readers were within a point on all 31 days both rated (rank 0.91).

| Two fresh days, 4 or 5 days out: which rode better? | Right, a tie counting half | 90% range | Bar |
|---|---|---|---|
| **The cold and calm one** (54 days against 52) | **58%** | 48 to 67% | 60%, range over 50%: **missed** |
| The one with more snow in the forecast | 52% | 44 to 60% | beside |
| Cold and calm less more snow | +6 points | -8 to +20 | range over 0: **missed** |
| 2022-23 and 2023-24 / 2024-25 and 2025-26 | 49 / 70% | | both over 50%: **missed** |

By the rule that is **undecided**, not dropped: the range reaches past 60%. This winter's days join it in spring (`TODO.md`).
- **By winter** (description): 57, 37, 73 and 86%, on 39, 21, 24 and 22 rated days; the last winter had only two flagged days. Within one winter 58%, within one calendar month 57%, on the 100 days with a field report 59% (50 to 69).
- **Rated good or better** (description): 31 of the 54 days called cold and calm, 21 of the 52 others.
- **Other lines** (descriptions, not to be picked from): 16 kt 62% (51 to 73), 25 kt 56%, cold alone 63%, calm alone 62%. At 2 or 3 days 59%, at 6 or 7 days 68% (61 to 75). A forecast that reads better a week out than two days out is a sign of how much these numbers move by chance, not a reason to use the longer one.

**Jackson's day measure holds (finding).** §34 scored Jackson's storms with the four checks but never set them against words. On the same 106 days:

| Two fresh days, which rode better? | Right | 90% range |
|---|---|---|
| **The four checks** (69 good days against 37) | **67%** | 57 to 76% |
| More inches in two mornings than the middle day | 63% | 54 to 73% |
| Light alone / Calm alone | 75 / 66% | 67 to 82 / 52 to 77% |

It clears Alta's bar (65%, range over 50%, 60+ rated days), so the list of Jackson's 121 storms has some support of its own. It is thinner than Alta's (74%): at Jackson inches do nearly as well, which they didn't at Alta (55%). Stays cold failed on only 4 rated days, so it is untested. By winter the four checks read 64, 50, 82 and 76%, and Light alone did better than all four together (8 points, 90% 2 to 14; the reviewer's count, after the look): a lead for a simpler measure at Jackson, not a change to it.

**What it can't say.** Four winters and 34 spells: a true edge as large as Alta's would have passed about three times in four (the rules' reviewer's rough simulation), so the miss is weak evidence against the flag. The reports come from Teton Pass and the park more than the resort, often lower than Rendezvous Bowl. One older American model. Data: `research-data`, `storm-ski/` (`jackson_*`); code: `research/storm_ski.py` (`jwords`, `jackson`).

## Past winters played chase by chase on the forecasts of the time (PLAN §48; Dec 26 2026)

**For Aybars: holding out for storms that look cold and calm came out a little ahead of going at the first good ones, but not by enough to rule out luck. It meets the line set beforehand for offering it to you as a trial, unproven. Nothing changes today.** At Alta, two chases a winter over 21 winters: 2.7 good ski days against 2.3, of a possible 6. That is about one more good day every two or three winters.

Rules and code were fixed and reviewed before any result was read (8e2522d). Every pick saw only that day's forecast, 3 to 5 days ahead; everything learned came from the other winters. A good day is §34's: fresh, light, calm and cold. Tables: `research-data` `chase-bar/winter-replay.md`.

**1. The reading: "Not shown" (finding).** Holding out for cold and calm less the first good storms, Alta, two chases: +0.38 good days a winter (99% -0.24 to +1.00), ahead in 8 of 21 winters, level in 10, behind in 3.

| Two chases a winter, 21 winters | Alta, good days | Both places, good days | Alta, chases under 12" |
|---|---|---|---|
| First storms expected to bring 20"+ | 2.29 | 2.62 | 3 of 42 |
| **Holding out for cold and calm** | **2.67** | **3.10** | 4 of 41 |
| Holding out for size | 2.14 | 2.81 | 3 of 41 |
| Nothing before Jan 14 | 2.33 | 2.81 | 3 of 39 |
| Cold and calm ones only | 2.00 | 2.81 | 3 of 28 |
| Best of what was forecast, looking back | 3.90 | 4.71 | 2 of 40 |

(Don't read Alta against both places: with both on offer they are scored a more lenient way.)

**2. It meets the offer line (finding).** At Alta it leads the first good storms by 0.38 (0.25 was asked), waiting until Jan 14 by 0.33 and holding out for size by 0.52; with both places on offer it leads by 0.48. Made-up looks that say nothing meet that line about 2 times in 100, looks as good as §34's about 20 in 100.

**3. What speaks for it (description).**
- With the looks dealt out again among trips of the same month at Alta, a lead this big came up in 1% of 1,000 deals, so it isn't just the calendar. No fixed date to wait for, from Dec 15 on, did better than 2.43 even picked looking back (the reviewer's count). With both places on offer it came up in 13% of 300.
- Trips at Alta expected to bring 20"+ that looked cold and calm (35) had 1.5 good days of three; the rest (104) had 1.1.

**4. What speaks against it (description).**
- **It leans on a few winters.** Without its best winter the lead at Alta is +0.25; without its best two, +0.16. It is about the same on the 15 older winters (+0.40) and the six newest (+0.33).
- The cutoffs for cold and calm were chosen on Alta's storms of these same winters, which can only flatter it.
- **Taking nothing but cold and calm storms does worse than going at the first good ones** at Alta (2.00 against 2.29): about one and a half a winter are on offer, and chases go unused (1.3 of 2 spent). The gain needs the falling bar, which takes any good storm once the winter runs short.
- With three chases and both places on offer there is no lead (-0.05). At Jackson alone, with two chases, the look changed one winter of 21; with one chase it did worse (-0.33). Its own test there, on how the snow rode, is undecided (PLAN §47).

**5. Busts are rare either way (description).** Of storms expected to bring 20"+ 3 to 5 days out, 10% brought under 12" at Alta (139 trips) and 14% at Jackson (50). What fails is the skiing: the first good storms gave no good day at all in 3 winters of 21 at Alta, with two chases.

### Where our storm total starts, against the plain ensemble average

**Our start is closer at both places (finding, on winters already read).** Three-morning totals, first due three days after the run, six winters, the start in use from January 4.

| Place | Average miss, plain | Average miss, ours | Ours smaller by (95%) | Winters ours was closer | Said over what fell, plain / ours | Totals / ten-day blocks |
|---|---|---|---|---|---|---|
| Alta | 7.8" | 6.1" | 22% (15 to 29%) | 6 of 6 | 0.98 / 0.96 | 450 / 75 |
| Jackson | 5.8" | 5.2" | 11% (3 to 19%) | 5 of 6 | 1.00 / 0.82 | 436 / 78 |

At Jackson ours misses by less but runs low: 0.82 of what fell. Two mends for it are on file: starting from the raised 15-day chart (§45, "Switch: as close") and a lean with temperature (§46), which stayed out. This tests only where a call starts; what NBM, the experts and judgment add isn't on file for past winters.

### Does Claude recognize past storms from numbers alone?

**Not well enough to trip the stop, but not blind either.** Ten storms, a fresh session each, numbers only, no year. None was more than 20% sure of its winter and none recalled how a storm skied or what it brought. **Two of ten named the right winter, and both also named the right week** (January 20 2018 and February 15 2025), where luck gives about one in 20. The rule set beforehand stops at more than two. Answers: `research-data` `chase-bar/recognize.md`.
Rating 200 storms this way would take about 200 times 43,500 tokens, a few seconds each. With one storm in five placed in its week, some of any skill it showed could be memory.

**Limits.** The picks are fixed rules, not our briefs. Older calls come from five members of one model, newer ones from two whole ensembles. Every third run can miss the day a storm first stood out. No winter here is unread.

## Is a rarity number skewed by winters when the record was measured differently? (PLAN §49; Dec 26 2026)

**For Aybars: nothing found is a reason to change a rare, notable or very rare mark, though not every record could be cleared.** None of the long records behind the climate table has a fault like the one in Alta's NOAA observer, which caught a third less water for about 20 winters. That observer is not used for any rarity number. The marks he sees most come from the resorts' own six winters. Those are too few to tell a fault from weather, so they are not cleared either; at Jackson and Alta, where a second stake could be checked, the reports hold up.

The rules were fixed and reviewed on another model before anything was read. The check found the known fault first, as it had to: 1986-87 to 2005-06, 36% low, all eight neighbors agreeing.

| Record (winters) | Against the gauges around it |
|---|---|
| Water at the nine gauges (19 to 48) | none off. Seven steady; Targhee's 19 winters can't tell |
| Berthoud Summit, water and cold water (48, 38) | the older winters read 9% and 13% low: a small step, under the 15% line |
| Cold water and cold new snow (16 to 40) | none off. Three steady, 14 too short or too uneven to show a 15% step; in 5 of those 14, one big enough to matter would have shown |
| Alta's Collins stake, 22 winters | water steady; snow and light snow not off, but see below |

So the honest gap is cold new snow, the climate table's ski measure outside Alta: 7 of its 9 records (all but Berthoud's and Grizzly's) can't rule out a fault that matters, though none shows one. The same goes for Targhee's water and cold water, Independence Pass's cold water and, just short of the 80% line, the Alta stake's light snow.

**Berthoud (Winter Park).** Levelled to today, the rare mark for a week's cold water goes from 2.6" to 2.9" (very rare 3.5" to 4.0"), and storms at today's mark come 1.3 times a winter, not 1.0: enough to matter, had the step been large enough to count. Under the rules a small step decides nothing. That mark only says what kind of storm it is, after the resort's own snow has said how rare.

**Alta's stake since 2019-20.** That is when Alta's file began listing every day. Beside the eight gauges the stake has read 16% more snow and 10% more water since; the fixed scan put p at 0.023, short of its 0.01. *After the look:* against the only other hand-measured snow in the same town, the NOAA observer, nothing moved (1.24 before, 1.24 since); against Brighton's observer it rose 12%. **Not settled, so nothing is changed.** If it were real, the old winters would be low and the climate table's marks low with them: rare is 60" for 56" in a week of light snow, 73" for 68" of all snow, 42" for 37" in three days of all snow; very rare in a week of all snow 97" for 87". Storms at today's three-day mark would come 2.5 times a winter, not 2.0. The resort table (rare week 75") starts in 2020 and would not move.

**Thermometers.** Two read off beside NASA's rebuilt weather (MERRA-2). Counting cold days again with the odd winters brought down to the newest ones' level (1.7 F and 2.7 F lower; at Independence Pass that level is the 2025-26 winter alone) moved no rare mark by more than an inch and Grizzly's very rare week by 1.6", but the median winter's biggest week went from 20" to 22" at Grizzly Peak and 19" to 21" at Independence Pass, which meets the rule's "matters".
*After the look, neither is a reason to change a mark:* Grizzly stands within 1 F of its neighbors, and the "off" comes from a drop beside MERRA-2 in the last few winters that all eight gauges with a 2025-26 winter share, and NOAA's observers at Climax, Brighton and Alta partly do. Independence Pass really read 2 F cold, but in 1985-86 to 1989-90, before its cold-snow record starts; mended, its cold-water marks stay put.
**If the gauges are what dropped** (about 2 F since 2023-24), a few more days count as cold now than used to. No rare cold-snow mark would move by more than about an inch, and cold water's by 0.3" at most; Snowbird's three-day cold water would come nearest to mattering (2.2" to 2.4", its median best up 10%). Watch it.

**The resorts' own reports, 2020-21 to 2025-26** (*description; six winters can't tell a fault from weather*). Nine of the 60 resort winters stand 25% or more from that resort's others: Alta 2021-22 (0.79), Jackson and Targhee 2020-21 (both 1.34), Winter Park 2020-21 (0.75) and 2022-23 (1.29), A-Basin 2021-22 (0.79), Steamboat 2025-26 (0.79), and Aspen Highlands 2020-21 (0.64) and 2025-26 (0.78).
Where a second stake stands at the same resort it follows the report: Jackson's 2020-21 report was 1.13 times Rendezvous Bowl's and 1.07 times Raymer's, in line with its other winters (1.00 to 1.17 and 0.97 to 1.13); Alta's 2021-22 was 0.91 of Collins (others 0.86 to 1.02). So those two look like the weather, or the gauges around, not the report. The other resorts have no second stake, so theirs stay open.

Rare marks if those winters were levelled anyway, where the rules' "matters" was met:

| Resort | 3 days | 5 days | 7 days |
|---|---|---|---|
| Jackson | 35" to 34" | 50" to 49" | 69" to 62" |
| Targhee | 31" to 28" | 43" to 43" | 56" to 52" |
| Winter Park | 20" to 19" | 28" to 26" | 36" to 33" |
| A-Basin | 18" to 18" | 23" to 23" | 26" to 28" |

"A quarter more or less often" is one storm in four here, so the flag is easily tripped. **Recommendation: change none.** Read the three- and five-day marks as good to about 3", the week's to as much as 7".

**What could still be wrong.** All neighbors are of one network, so a change they all made together is invisible. A fault only in big storms, or of one to four winters, would be missed. A drift too slow for the scan could move a rare mark by up to about a fifth (the "slow wiggle" lines), and can't be told from weather.
**Deviations.** The rules send an "off" that "matters" to Aybars as a proposal to change the marks; the checks after the look took the reason away, so it goes to him as "leave them". The reading ran before one test on invented resorts passed (the test's own setup was at fault); rerun after, it is identical.

Rebuild: `research/record_steady.py fetch`, then `read`. The full reading and the after-the-look script and output: project files, `record-steady/`.

## Is HRRR's wind on top right on past powder mornings, for the GO-day page? (PLAN §50; Dec 26 2026)

**What it changes for Aybars: nothing until he says yes.** On 105 past powder mornings the 4 am page's wind was right for Winter Park, about a sixth too strong for Copper and 40% too strong for A-Basin. A factor for ski hours mends the wind at both, though A-Basin's lift words still fail. The cold words held at Winter Park and A-Basin. At Copper they failed the test, and a look afterwards says its thermometer read about 8 F warm. **It grades wind and cold at one station a mountain. Nobody records which lifts stopped, so the lift words are graded only on the gusts behind them.**

Rules fixed and reviewed first (3af16fc, then 4ccf5a1 with the reviewer's ten points), code before any reading (836ea76), read once (6683f8c only regrouped the "all mornings" descriptions afterwards). Powder mornings are 6"+ reported at Winter Park, Copper or A-Basin, December to March, 2020-21 to 2025-26. Forecast: HRRR's 2 am run, as the page reads it; hours 9 am to 3 pm.

| | Winter Park (0CO, above Berthoud Pass) | Copper (CCU, a mile from Storm King) | A-Basin (its own summit) |
|---|---|---|---|
| Mornings / storm spells | 82 / 65 | 90 / 62 | 103 / 77 |
| Page over measured (90%) | 1.02 (0.96 to 1.06) **About right** | 1.17 (1.12 to 1.22) **Runs high** | 1.40 (1.34 to 1.45) **Runs high** |
| Average miss an hour, against the station's usual for the month | 5.5 mph, 37% less | 4.7 mph, 20% less | 8.4 mph, 26% **more** |
| Said "none": 45+ mph gusts came on | 1 of 17 | 0 of 43 | 0 of 20 |
| Said "likely": 45+ came on (bar 60%) | 42 of 51 | 12 of 20 (just on the bar) | 26 of 65 |
| Hold words | **Hold up** | **Hold up** | **Don't hold up:** "likely" too often |
| "Mostly" feels-like, average miss | 2.9 F **Holds up** | 8.4 F **Doesn't hold up** (the thermometer, below) | 3.6 F **Holds up** |
| A factor learned on the other winters | 0.95 for 0.92: no help | 0.72 for 0.81: **helps**, miss 4.1 | 0.97 for 1.16: **helps**, miss 5.4 |
| The station's 3 am wind | no help | no help | helps, but the factor beats it by a quarter |

Dropping every calm hour as iced changes no verdict.

**By the rules, for Aybars's yes**
- **Winter Park:** the page stays as it is, and the wait for ten GO mornings ends.
- **Copper, wind:** the page's factor goes to 0.72. "Likely" would have come on 11 mornings, 7 with 45+ gusts (64%, bar 60%); "none" on 54, none with 45+.
- **Copper, cold:** "Doesn't hold up", and the new factor doesn't mend it. The rule then asks which half is at fault: with the air measured and only the wind forecast the miss is 1.9 F, the other way round 7.2 F, so it is the temperature. No change is proposed, because the thermometer is the likelier culprit (below).
- **A-Basin:** the factor goes to 0.97. As it stands the page misses there by more than the station's usual would; with 0.97, by 18% less. "Likely" is still wrong too often (26 of 47 with 45+), so the rules ask for the word to go, or for "windy on top" with no lifts named.
- **The backlog's own idea, starting from the station's present wind:** no gain at Winter Park or Copper. At A-Basin it helps (8.4 to 7.0 mph), but less than the factor alone (5.4), so it isn't put forward.

**Looked at afterwards, so descriptions (`research/top_wind_after.py`)**
- **Copper's thermometer was most likely wrong, not the page.** Until last winter it read 7.7 to 8.5 F warmer than each of four neighbors brought to its height; since then, 1.0 to 1.8 F (about 175 hours). On the neighbors' air the page's feels-like at Copper misses by 2.8 F, inside the bar (3.3 F with the new factor).
- **Why A-Basin's factor was so far off:** it was learned on all hours of November. Measured over raw HRRR on that summit is 1.20 from 3 to 8 am and 0.96 from 9 to 3, over six winters. Copper leans the same way, 0.86 and 0.72; Winter Park hardly (0.95 both).
- **At A-Basin "possible" would have been true where "likely" wasn't:** with 0.97, 42 of the 47 "likely" mornings had gusts of 35+.
- **A Dec 22 is rare.** The page said 20 mph or more with every measured hour under 10 on one of Winter Park's 82 mornings (Mar 17 2022), and on none at the other two.
- **One station says little about another.** Two stations' daily errors go together weakly (0.19 to 0.58 on powder mornings), even for Berthoud Pass's two, about a mile and 600 ft apart (0.50). So Winter Park's result stands for its lifts only as far as the page already assumed.
- The strongest gust was 1.52 to 1.62 times the strongest hour where the page uses 1.72. On HRRR's own wind the lines still sort the mornings, so it was left alone.

**Limits.** Berthoud Pass lost 23 of its 105 mornings, and the page had more wind on those (30 mph against 25), so its stormiest are missing. Copper has almost nothing from last winter. The hold lines are one Oregon resort's. One factor can't mend everything: where the page said under 10 mph, more was measured at all three (page over measured 0.67 to 0.85), and where it said 30 or more, less was at Copper and A-Basin (1.28, 1.49; Winter Park 1.03). The storm maps and the app's other pages use the same factors at all hours; they were not tested here.

## What is left of a falling storm (PLAN §52; Dec 26 2026)
**Once a storm is falling, the newest run says what is left better than our call less what is reported.** 930 mornings in 119 storms, six winters, Alta, Jackson, Steamboat, A-Basin and Copper. The rules and the code (commit `7b5bba6`) were reviewed on another model before the one run.

**1. The reading: Fresh is closer.** By the table set beforehand, the mornings left start from the newest NBM.

| Way | Usual miss | Said less fell |
|---|---|---|
| Call less reports (what the app did) | 5.5" | -0.9" |
| **Fresh: the newest run** | **3.5"** | -0.9" |
| Half and half | 4.2" | -0.9" |
| Leaned by how the storm has run | 3.4" | -1.0" |
| The call's own mornings | 4.0" | -1.6" |

- **Fresh against call less reports: Closer,** by 2.0" (95% range 1.6 to 2.5). It won 96 storms and lost 23, and all six winters went its way.
- **Half and half: Farther** than fresh, by 0.7". **Leaned: Not settled** (0.1" ahead; -0.1 to 0.3, with 0.83% beyond each end as for all three of these): a storm running over or under its call isn't shown to go on that way.
- **The newest run does know more,** and doesn't only gain from no longer subtracting: the call's own mornings missed by 0.5" more (0.1 to 0.9), and lost in 77 storms of 119. That is about a quarter of the gain; the rest is from not subtracting. All five mountains together: at A-Basin and Copper the newest run was no closer than the call's own mornings (the reviewer's count).

**2. A storm that has reached its call is not over (description).** In 198 cases (70 storms) an inch or less of the call was left. Another 6.1" fell on average. The newest run said 4.2" (3.3" of it was in the call's own mornings all along); the app would have said 0.1".
A storm running a third or more under its call (237 cases, 81 storms) doesn't owe the rest either: call less reports said 13.7", 9.7" fell, the newest run said 10.0".

**3. By mornings left and by mountain (description).** Inches off, call less reports then fresh: one morning left 4.2 and 2.2, two or more 8.8 and 6.0; Alta 7.9 and 5.4, Jackson 7.9 and 4.9, Steamboat 5.3 and 3.3, A-Basin 2.9 and 1.8, Copper 3.4 and 2.2. Fresh ran low at Alta (10.3" said, 11.8" fell) and Jackson (7.7", 11.2"; its headline stake) and high at Steamboat (8.2", 6.8") and A-Basin (4.5", 3.8").

**4. The range works.** From the most likely in whole inches: down 1.2 and up 2.5 times the root of (most likely + 1). Made without each winter and tried on it, 9% fell under and 11% over.

| Most likely | 0 | 1 | 2 | 3 | 4 | 6 | 8 | 10 | 14 |
|---|---|---|---|---|---|---|---|---|---|
| Range | 0–3 | 0–5 | 0–6 | 1–8 | 1–10 | 3–13 | 4–16 | 6–18 | 9–24 |

It isn't even (description): over the top 18% of the time at Jackson and 17% at Alta, 3% at Steamboat, 1% at Copper and none at A-Basin; under the bottom 21% at Steamboat, and 20% where the most likely was 6" or more.

**This winter's own calls, listed and not read.** Ten finished cases, all from one storm (Dec 19 to 23): call less reports missed by 2.3", the newest NBM by 1.9", closer in 6 of 10. One storm says nothing yet.

**Limits.** The call here is NBM's, not ours. Version 4, its 06z run; today's is version 5, and our updates have a newer run or, for tomorrow's report, an average of three models. Six winters read before, for other questions. Winter Park, Snowmass and Targhee untested. Storms that grew past the call's mornings were graded on those mornings alone.
**Use:** the card "The rest of a falling storm" in `playbook/model-trust.md` (a trial), printed by `pipeline/rest_of_storm.py`.

## Is HRRR's wind on top right for the storm maps? (PLAN §53; Dec 26 2026)

**What it changes for Aybars: where the maps send him first** (his yes, Dec 26). On six winters of past storms the maps' wind strength was right at Winter Park, Copper, Steamboat and Snowmass, a third too strong at A-Basin and 30% too strong at Highlands. Its direction was right at five of the six, but for one wind: when HRRR says southwest, Copper's and Steamboat's stations mostly have south. **It grades the wind at one station on top. Where that wind puts the snow is the terrain rule's claim, and is not tested here.**

Rules reviewed first (d110e9aa, then the reviewer's five errors fixed), read once. Storms are days with 1"+ in HRRR's own snow, December to March, 2020-21 to 2025-26, at the hours it had 0.02" or more. Forecast: HRRR's evening run, hours to 4 pm the next day.

| | Winter Park | Copper | A-Basin | Steamboat | Snowmass | Highlands |
|---|---|---|---|---|---|---|
| Storm days / spells | 195 / 82 | 176 / 80 | 220 / 98 | 221 / 84 | 197 / 73 | 153 / 61 |
| Page over measured (90%) | 1.07 (1.04 to 1.10) | 1.11 (1.07 to 1.14) | **1.33** (1.29 to 1.38) | 1.02 (0.99 to 1.03) | 0.91 (0.88 to 0.94) | **1.30** (1.21 to 1.39) |
| Miss an hour, against the station's usual | 5.9 mph, 32% less | 5.4, 12% less | 8.3, 20% **more** | 3.8, 26% less | 4.9, 29% less | 7.5, 1% **more** |
| The storm's word right (light, windy, strong) | 139 | 131 | 130 | 185 | 152 | 84 |
| A factor from the other winters' storms | no help | no help | **helps:** 0.87 for 1.16, miss 5.4, words 154 | no help | no help | **helps:** 0.60 for 0.78, miss 5.9, words 102 |
| Side right within 45 degrees (90%) | 91% (90 to 92) | 85% (82 to 88) | 86% (83 to 88) | 88% (86 to 90) | 97% (96 to 98) | 73% (63 to 83) **Not settled** |
| Storms with the side 90 or more off | 1 | 2 | 1 | 4 | 1 | 11 of 153 |

Dropping every calm hour as iced changes no verdict. Factors for day and night apart helped at A-Basin and Highlands, but less than one factor. Reading Steamboat, Snowmass and Highlands on the high ground nearby stands: at Snowmass the station's own cell had less miss (4.6 against 4.9), but its side was right in 1 point fewer of the hours, which the rule doesn't allow.

**Southwest wind.** At Steamboat, turning HRRR's 203 to 247 degrees 60 toward south passed (right in 50% of 292 hours, then 77%). A look afterwards found 45 better there, and Copper's station standing about 45 south of HRRR too, right in only about 4 hours of 10. Both were then tried once on Novembers and Aprils not read before, by a rule pushed first (PLAN §53, the added part):

| Hours right, November and April | hours | as it is | turned 45 | turned 60 | 45 beats no turn in |
|---|---|---|---|---|---|
| Steamboat | 55 | 29 | 39 | 36 | 91% of redraws |
| Copper | 60 | 14 | 52 | 51 | 100% |

So 45 is put forward at both, **in hours with snow only**. The reviewer looked at dry hours too: on Copper's, outside 10 am to 4 pm, the side was right in 1,138 of 1,667 as it is and 995 turned. With the turn, HRRR's side in storm hours is right about 93% of the time at Copper and 92% at Steamboat (the winters the lead came from).

**By the rules, live since Aybars's yes, Dec 26** (`pipeline/app_wind.py`): A-Basin's factor to 0.87 and Highlands' to 0.60; the 45-degree turn at Copper and Steamboat. Trust words: strength "good" at A-Basin and Highlands (both rough) and Copper (fair); direction "good" at A-Basin and Steamboat (both fair). Highlands' direction stays rough. The maps then give a wind in mph at A-Basin and Highlands, where they gave none. The same file feeds the lean of the snow bands on the maps page (`pipeline/app_bands.py`) and Copper's "Wind on top" arrows. On the 4 am page only one thing changes: it stops calling A-Basin's wind poorly known.

**The cost, at Highlands.** 16 of its storm days were measured strong. The page says so on 12 today and would on 3 with the new factor (6 with 0.60 learned on all winters, those days among them). Days that were windy or strong and get "light" go from 3 to 10. In return the days it calls strong and that were not go from 33 to 8. Its station also ran stronger beside Snowmass's last winter, and November 2026 gave 0.78, so 0.60 may turn out low.

**Two past storms on the maps page, old wind and new** (real HRRR wind and snow; sun and temperature made up):
- *Copper, Feb 23 2022, 8":* HRRR said southwest, the station had 169 degrees. "Start at Spaulding Bowl" becomes "Start at Tucker Mountain", and the easier runs change from Union Bowl to Upper Enchanted Forest.
- *A-Basin, Jan 14 2024, 16":* strong wind (28 mph) becomes windy (21; the station had 21). The warning that wind can pack open snow stiff goes, and West Wall stays the first pick.
They were the storm with the most snow at Copper in mostly southwest wind, and the second at A-Basin where the word changes.

**Looked at afterwards, so descriptions (`storm_map_wind.py after`)**
- **Highlands' vane was off, not HRRR.** In five of the 18 months both report it stood 55 to 132 degrees from Snowmass's (Dec 2022, Dec 2023 to Feb 2024, Feb 2025), and within 22 in the rest. Without those months HRRR's side was right in 1,020 of 1,189 hours (86%), and the factor 0.57. The months were picked after the reading, so the maps keep calling this side rough.
- **The strong hours are undersold at Snowmass:** the page has 12 of the 290 hours measured at 25+ mph, so it almost never says strong there, and one factor can't mend that. Elsewhere it has 65 to 91% of them at the page's factors; A-Basin and Highlands fall to 71% and 28% with the new ones, the price of far fewer false ones (1,475 and 736 hours said 25+, then 778 and 244).
- **From mid-morning to 4 pm the maps still blow too hard at Copper** (1.18 on all days, 1.26 in storms). A separate daytime factor cut the storm miss by 8%, under the bar.

**Limits.** HRRR chose the storm hours, so storms it missed aren't here. Berthoud Pass lost 39 storm days, windier ones by the page (32 mph against 25), Highlands 62 and Snowmass 37. A-Basin's and Highlands' stations are the ones the new factors are for, so a good score says the wind is right at the station. The turn has hard edges: a wind that swings from 247 to 248 degrees jumps 46 on the page. Alta, Snowbird and Jackson: the next section. After the change, hours an earlier run already gave keep the old wind until the evening.

## The same at Alta, Snowbird and Jackson (PLAN §55; Dec 26 2026)

**What it changes for Aybars.** The maps' wind held up at all three on six winters of past storms, so nothing about where they send him changes. How hard it blows on top was called a rough guess at Jackson, and at Alta on days without the University of Utah's forecast. That caution can go, and the maps can then give mph there, with a note at Jackson that strong wind by day usually comes in about a fifth lighter. **It grades the wind at one station on top, not where the snow lands.**

Rules and code reviewed twice before anything was read (c5cb03c3 to 1cb1aa95), read once. Measured: Mt Baldy, Hidden Peak and the top of the tram, every second hour, from NOAA's archive (2,949 hours asked for, 27 of them not in the archive). Storms, forecast and bars as in the section above.

| | Alta (HRRR, the stand-in) | Snowbird | Jackson |
|---|---|---|---|
| Storm days / spells | 213 / 80 | 218 / 80 | 251 / 80 |
| Page over measured (90%) | 1.05 (1.02 to 1.08) | 0.94 (0.91 to 0.97) | 1.10 (1.07 to 1.12) |
| Miss an hour, against the station's usual | 6.8 mph, 13% less | 8.1, 27% less | 5.7, 11% less |
| The storm's word right (light, windy, strong) | 123 | 158 | 178 |
| A factor from the other winters' storms | no help (2% less miss) | no help (1%) | no help (8%, the bar is 10%) |
| Side right within 45 degrees (90%) | 97% (96 to 98) | 90% (88 to 92) | 96% (95 to 97) |
| Storms with the side 90 or more off | 1 | 3 | 1 |

**"Good" is the fixed rule's word, and a modest one here.** It says the size is within the bars and the hourly miss beats the station's usual. The storm's word is hardly better than always saying "windy", which is right on 119 storms at Alta and 170 at Jackson (Snowbird's best single word: 119, against 158).

Dropping every calm hour as iced changes no verdict. Snowbird read at Hidden Peak's own cell is worse (9.7 mph against 8.1), so the high cell stands. No side of the wind is wrong often enough to be turned: the lowest is Snowbird's southwest, right in 77% of 315 hours.

**Utah's own forecast at Mt Baldy,** which the maps use for Alta's strength when it is there: 367 hours on 89 days of January to March 2026, size 0.98 (0.94 to 1.04), miss 5.1 mph. HRRR with a factor from the other winters misses by 6.8, the station's usual by 7.2. It stays. It was trained on this station, perhaps on these months too, so part of that lead may be memory.

**By the rules, live since Aybars's yes, Dec 26** (`pipeline/app_wind.py`): strength "good" at Jackson and for Alta's stand-in (both rough), and with Utah's forecast (fair). Snowbird keeps good, and direction stays good at all three.

**Weak spots, printed and deciding nothing**
- **Strong hours are still undersold in Utah.** Of the hours measured at 25+ mph the page has 539 of 730 at Snowbird, 373 of 486 at Jackson and, by HRRR, 257 of 415 at Alta. On the 88 such hours of January to March 2026 Utah's own forecast has 38 and HRRR 24. When the maps say "windy" for a storm at Alta or Snowbird it was strong in 27 of 124 and 20 of 92.
- **Jackson runs strong while the lifts run:** 17% over (13 to 21) on storm days, which by itself would fail the size bar; the bar is asked of all storm hours, where it is 10%. On the 103 storm days its lift hours average 25 mph or more, it says 31 and the station had 25, less in all six winters. So the maps say so there (`storm-maps`, `make/RULE-7.md`). It called 107 storms strong and 57 of those were; HRRR at Alta 76 and 38. A factor of 0.83 would have been right on 191 storms' words against 178. It fell short of the 10% bar, so 0.91 stays; it gets one try on new days (`TODO.md`, Jan 25).

**A past storm on the page, before and after** (real HRRR wind and snow; sun and temperature made up): Jackson, Feb 17 2025, 11", in the middle of the cold cycle after Aybars's trip. The picks are the same (Headwall first, Crags Run for easier). "How hard it blows up top is a rough guess here" goes, and the text gives 25 mph for the storm and 30 while lifts run, with the note. The station had 15 to 25 in the lift hours read.

**Limits.** HRRR chose the storm hours. 13, 8 and 12 storm days were lost for want of readings. Every second hour only, and lift hours of storm days only (at Alta also every day of January to March 2026). Mt Baldy reports once an hour and the tram four times, so their misses are not to be ranked. Alta and Snowbird share their storms.

## Does HRRR turn the wind early or late at the Colorado mountains? (PLAN §57; Dec 26 2026)

**What it means for Aybars's ski days: when the forecast has a wind change it is on time, but many of the changes measured on top are weak or missing in it.** At the six Colorado mountains HRRR was early as often as late, so there is no hour to correct. It had 41% of the swings a station on top measured within three hours, and a little over half (41 of 74) of those two or more mountains had, the ones most like a front. So a steady wind on the storm maps can hide a front, and the snow after it may lie on another side of the mountain than the map says. No forecast, call or snow number changes. **It grades the wind at one station on top, not where the snow lands.**

Rules and code reviewed before any reading (657ed95c, 942815b7; the reviewer's points fixed in 34622eee), read once. A turn is a change of 60 degrees or more between one three hours and the next, at 8 mph or more, on storm days (1"+ in HRRR's own snow), December to March, 2020-21 to 2025-26. Forecast: HRRR's evening run, 4 to 20 hours ahead. Turns came on 186 of the 1,202 storm days with readings, mountains counted apart.

| On storm days | 90% range | By luck | Verdict |
|---|---|---|---|
| HRRR's turns come 0.1 hours late on average (91 turns, 47 spells; weighted as in §57) | 0.3 early to 0.5 late | 0.1 early | **No lean seen** |
| Of those, 86% are within 3 hours | 79 to 92% | | **The page's "about three hours" holds** |
| Of the real turns, HRRR had 41% within 3 hours (140 turns) | 34 to 49% | 6% | **Fewer than two in three** |
| Of the turns HRRR shows, 71% came within 3 hours (45 turns) | 59.5 to 83% | 12% | **Not settled** |

Dropping every calm hour as iced changes no verdict. 37 of the 91 were early, 36 late, 18 on the hour. The second way, with no turns paired, agrees: on those days the page's side is right most often read on the hour (79.5%), 79.0% an hour later, 77.9% an hour sooner. "No lean seen" by itself rules out only a lean of about two hours or more, since HRRR has so few of the turns (PLAN §57).

**Printed beside, deciding nothing.** Real turns had within 3 hours:

| Winter Park | Copper | A-Basin | Steamboat | Snowmass | Highlands |
|---|---|---|---|---|---|
| 16 of 33 | 8 of 18 | 15 of 36 | 12 of 42 | 3 of 6 | 4 of 5 |

Clockwise turns, the way a cold front's wind usually goes: 49 of 101; the others 9 of 39. All days, storm or not: 32% of 313, 0.2 hours late, 86% within 3 hours. Leaving any one mountain out keeps the average between 0.1 early and 0.3 late. Winters run from 2.4 early (6 turns) to 1.2 late (14). In the latest one HRRR had 1 of 12 real turns within 3 hours; in the others 7 to 20, of 18 to 37.

**Looked at afterwards, so descriptions (`turn_timing.py after`)**
- **Turns that more than one mountain had are the ones HRRR knows better:** 41 of 74, against 17 of 66 that only one station had. Some of the second kind may be a ridge's own doing.
- **The bar matters (the reviewer's look).** Counting a swing of 30 degrees in HRRR as having the turn, not 40, gives 54%; 20 degrees at any speed gives 74%, with 22% by luck; the full 60 gives 11%. So the forecast often leans the right way and swings too little.
- **Nearby stations miss them too (the reviewer's look).** The Berthoud Pass station about 2 km from Winter Park's had 16 of 31 of its turns, HRRR 15; Loveland Pass had 16 of 36 of A-Basin's, HRRR 15. Copper's neighbors had 12 of 13 and 13 of 16, HRRR about half.
- **It is not only light wind:** 24 of 61 at 8 to 12 mph, 27 of 62 at 12 to 18, 7 of 17 above.
- **When it leaves one out it mostly has a smaller swing or none:** under 20 degrees in 36 of 82, 20 to 40 in 38.
- **What it does to the map:** in the three hours after a turn the page's side was right in 112 of 143 hours when HRRR had the turn, 118 of 191 when it didn't. Over the whole storm day it is right in 80% of hours with a turn and 91% without.

**By the rules, live since Aybars's yes, Dec 26** (the maps' "About" text, `storm-maps`): "A change of wind can come about three hours earlier or later than shown" gets one more sentence: "And it can be missing: when the wind at a weather station on top of a Colorado mountain swung 60 degrees or more in a storm, the forecast from the evening before showed a clear swing within three hours less than half the time."

**Limits.** One run a day; the page also has fresher ones, which may have more of the turns. The 41% rests on a chosen bar (40 degrees, 5 mph), and a turn at one station can be its own ridge's doing, which counts as a miss here. HRRR picks the storm days. Alta, Snowbird and Jackson were read every second hour only and are not in here.

## After a storm, does the wind speed measured on top find loaded slopes HRRR misses? (PLAN §59; Dec 26 2026)

**What it means for Aybars: the maps stay as they are.** In Colorado the measured speed passed the test by a little, though not on the bigger November and April nights; at Alta and Snowbird it was no use. We then read the maps page itself on 40 past storm mornings, and on that sample the gain hardly reaches the ski plan's words, so Claude's advice is not to build it. The rules (§59) say a pass is put to Aybars, so it was, with that advice. **It is graded by wind at a second station, not by where the snow landed.**

§58 found the lead by looking, so it got one try on nights nobody had graded: Colorado's Novembers and Aprils, and Alta and Snowbird, December to March, both 2021 to 2026. Rules and code were reviewed by a different model first (519ebb3), then read once. Arms: HRRR's speed; the measured speed, HRRR's where it is missing; and HRRR's speed simply raised until it names as many slopes, which needs no station.

| | Colorado, 220 storm nights in 44 spells | Alta and Snowbird, 282 in 73 |
|---|---|---|
| Nights the second station's wind loads a slope: first pick a loaded one | HRRR 98, **measured 106**, raised 106 of 131 | HRRR 243, measured 241, raised 243 of 260 |
| Nights it loads none: a slope named all the same | HRRR 28, measured 28, raised 36 of 89 | HRRR 16, measured 10, raised 16 of 22 |
| All nights right | HRRR 159, **measured 167**, raised 159 | HRRR 249, measured 253, raised 249 |
| Measured less HRRR on loaded nights (90%) | +6.1 points (+1.6 to +11.1) | -0.8 (-3.4 to +2.1) |
| **Verdict** | **Finds them** | **No use** |

Dropping every calm hour as iced, or bringing the second stations to HRRR's level, gives the same words.

**How solid Colorado's yes is**
- **It is small.** Eight more nights in 220. Against HRRR simply raised it finds no more slopes; its edge is fewer false ones, and that range touches none (+3.6 points over all nights, -1.0 to +8.3).
- **It comes from A-Basin (39 of 39 loaded nights, HRRR 33) and Copper (23 of 25, HRRR 20).** Winter Park lost three (23 of 35, HRRR 26), Snowmass gained two of 16, Highlands none. Over all nights Winter Park shows no gain in either set: none turned right and 4 wrong here, 2 and 3 on §58's nights. Its station is at Berthoud Pass, 4 to 6 miles from the lifts.
- **On this set's bigger nights it did worse.** Looked at afterwards (`measured_speed.py after`), so a description:

| Nights by HRRR's snow in the graded hours | Wrong nights turned right | Right nights turned wrong | All nights, points (90%) |
|---|---|---|---|
| November and April, under 3" (135) | 20 | 7 | +9.6 (+3.7 to +15.6) |
| November and April, 3" or more (85) | 3 | 8 | **-5.9 (-12.3 to -1.2)** |
| of them 6" or more (20) | 0 | 2 | -10.0 (-20.8 to 0.0) |
| December to March, under 3" (360, §58's nights) | 35 | 10 | +6.9 (+3.8 to +10.1) |
| December to March, 3" or more (296, §58's nights) | 21 | 6 | +5.1 (+1.8 to +8.8) |

  The midwinter rows are the nights the lead was found on, so they flatter the speed and don't cancel the November and April ones. How bad those are depends on the cut: at 2" or more it is -1.5 (-5.8 to +2.7, the reviewer's look). At 3" or more, HRRR simply raised was right on 64 of the 85, the measured speed on 60, HRRR 65.

**What it does to the page.** Looked at after the reading. The app's own code rebuilt its 7 am feed on 40 past storm mornings, drawn at random from the 304 in both sets, and today's page read it with and without the measured speed: 116 mountain mornings with 1"+ and a station reading.
- **The plan's words changed on 24 of 116, and the place to start on 13.** About one in five, on flat-light mornings (17 of 77) as on others (7 of 39).
- **Those changes are not where the gain is.** The second station can grade 102 of the mornings. The first pick was right only with the measured speed on 8, and only with HRRR on 4. The words changed on **1 of the 8 and 2 of the 4**. The plan goes by light, trees, sun and open terrain too, and a pick that turns right mostly stays out of its words. The other changes came with both speeds right or both wrong, and one can't be graded. The page's ranked list of places shifted on 5 of the 8 and 2 of the 4; whether those shifts are better, and the map's colors, were not graded.
- **An example, Copper, Feb 28 2023** (chosen because it is easy to see, from the winters the lead came from; both speeds name Spaulding Bowl, and so does the second station). HRRR had 18 to 26 mph overnight, the station mostly 10 to 17. Today's page: once you can see, the Timberline blues, because wind this strong can pack open snow stiff. With the measured speed the wind warning goes, and it sends you to Spaulding Bowl, a double black.

**Why the advice is to leave it.** Three mornings in 102 are too few to say the words get worse, but they show no gain, and the change would add a live feed from five stations, with ice and gaps to handle, to a page that reads one model today. What would change this: a page whose words lean more on wind, or this winter's storm mornings showing HRRR's speed misleading the plan. Steamboat and Jackson, which §59 would have offered as untested, are not offered for the same reason.

**Limits.** The rest of §58's: second stations have their own terrain, snow is HRRR's in every column, and where wind puts it is the terrain rule's claim. The speed was in hand in 79% of Colorado's snowy hours and 83% of Utah's. Utah's nights lack about 1 snowy hour in 20, and its page takes Alta's speed from the University of Utah where that is in, which was not tested. The 40 mornings used today's page and run list.

## Should the storm maps use measured wind for hours already past? (PLAN §58; Dec 26 2026)

**What it means for Aybars: nothing on the maps changes.** On the morning after a storm the maps still read HRRR's wind for the snow already down. We tested swapping in the wind the station on top measured. It didn't tell the side of the mountain any better: right in 85% of hours, HRRR 87%. **It grades wind at a second station, not where the snow lands.**

A station is always right about itself, so both were graded at another station nearby, on 656 storm nights at five mountains (Steamboat has no second station). Storm nights have 1"+ of HRRR's own snow from 6 pm to 7 am, December to March, 2020-21 to 2025-26; hours have 0.02" or more. Rules and code were reviewed before any reading (d591af49, the reviewer's two errors fixed in 84c79ef), read once.

| All five together, against the forecast (90%) | Forecast | Measured on top, forecast in the gaps | HRRR's own look at each hour once it came |
|---|---|---|---|
| Side right within 45 degrees, 4,302 hours | 86.7% | 85.1% (-3.7 to +0.6 points) **No use** | 87.4% (+0.1 to +1.5) **No use** |
| Miss an hour | 5.19 mph | 4.77 (8% less, the bar is 10%) **Not settled** | 5.01 (3% less) **No use** |
| First pick is a slope that wind loads, 477 nights | 83% | 92% (+7 to +12 points) | 85% (0 to +4) |

By the rules the side has to be better, or the speed 10% closer, so **nothing is put forward**. Dropping every calm hour as iced changes nothing.

**The mountains disagree, which is why** (printed beside, deciding nothing)

| Second station | Winter Park: Berthoud Pass, 1 mile | Copper: Breckenridge's Peak 6, 2.5 | A-Basin: Loveland Pass, 3.6 | Snowmass: Big Burn, 1 | Highlands: Loge, 1 |
|---|---|---|---|---|---|
| Side right, forecast | 84% of 968 hours | 78% of 1,146 | 96% of 1,100 | 96% of 504 | 82% of 584 |
| Side right, measured | **91%** | 77% | **91%, worse** | **100%** | **67%, worse** |
| Station usable, hours with snow | 73% | 82% | 89% | 76% | 67% |
| Nights with no usable hour | 19 of 149 | 12 of 124 | 4 of 148 | 27 of 161 | 38 of 148 |

- **Winter Park's gain is Berthoud Pass's.** Both its stations stand at the pass, 4 to 6 miles from the lifts, so it shows the station knows the pass.
- **Highlands' vane explains only part of its loss.** Without the five months §53 found it off, the station is still behind there, 324 of 411 hours against the forecast's 357, and the five mountains together come out level: 87.0% measured, 87.3% forecast.
- **A-Basin's loss isn't only Loveland Pass's terrain.** At Pallavicini, on A-Basin itself but sheltered, the station is behind too, 93% against 97%, on 208 hours.

**A station that is iced, missing or badly placed**
- *Iced or missing:* falling back to the forecast hour by hour works, but it is needed in 11 to 33% of the hours with snow (the last hour before 7 am, never in yet, is about 7 of those points), and at Winter Park the lost ones are windier (30 mph on the page against 24).
- *Badly placed:* the check we built (30 days more than 45 degrees off HRRR: keep the speed, drop the side) is too slow. At Highlands it stayed silent in Dec 2022 and Dec 2023, when the vane was already off, spoke once in Jan 2024 and 8 times in February, and was still speaking in March, after §53 has it right again. It gained 1 point there.

**Looked at afterwards, so descriptions (`measured_wind.py after`)**
- **When the station and HRRR point more than 45 degrees apart, neither is the one to trust everywhere.** The second station sided with the summit's in 33 of 41 such hours at Winter Park and 6 of 6 at Snowmass, but with HRRR in 42 of 59 at Copper, 94 of 108 at A-Basin and 90 of 106 at Highlands.
- **After a front it helps a little.** In the three hours after a 60-degree turn at the second station the side was right in 49 of 78 hours measured, 38 forecast, 45 by HRRR's own look. Too few to lean on.
- **The better first pick comes from the measured speed, not the side.** On 61 of the 477 nights the forecast's wind is too light to name any slope though the second station's wind loads one; with the measured speed it is 23. It doesn't name more slopes on nights there were none (73 of 179, forecast 75). The gain with the speed alone was there at four of the five mountains (none at Winter Park, 99 of 117 nights against 100) and doesn't depend on whose level the speeds are brought to. Simply raising HRRR's wind by 30 to 40% finds as many of those slopes, but names one on 114 to 120 of the 179 nights there were none (the reviewer's look). That is a lead, on winters now read (`IMPROVE.md`).

**What Aybars would have noticed, had it passed:** the slope loaded most would differ from today's on 255 of 883 storm nights at the six mountains (106 of them because one of the two names none). On none was today's pick a slope the measured wind thins.

**Limits.** Three second stations are lower than the summit's, and two stand on another mountain, which counts against the station; three are about a mile away and may share its local wind, which counts for it. Snow is HRRR's in every column. The night's first hour has one HRRR reading, not the mean of two. Alta, Snowbird and Jackson were read every second hour and are not in here.

## Past storms on each version of our method (PLAN §51; Dec 26 2026)

**For Aybars: nothing changes in a forecast today.** You asked to be able to go back and regrade past storms when the method changes. This is that table, for our computed storm total at Alta and Jackson. The next time a change to that number is put to you, the ask can say how past storms came out on it.
**At Alta, the tenth we added from January reads "Closer on past storms". Starting from the 15-day chart reads "No clear difference".** Jackson's number has been the same in every version.

Six winters, 2020-21 to 2025-26: totals of 2 or 3 mornings, first due 3 to 8 days out, inches at the Collins stake and Rendezvous Bowl. A total counts when its two raw forecasts average 6"+, so every version is graded on the same ones. "Storms" are the most that can be picked at least five days apart; many totals share one. Rules and code were reviewed and fixed before the one run (a697e8f). In brackets: 95%, for these winters only.
- **plain:** the middle of Utah's two lines, standing in for everything up to `m12`.
- **`m13`:** at Alta a tenth more from January 1 to April 10.
- **`m14`,** the newest: at Alta the middle of the 15-day chart's two averages, but in warm storms.

**The three readings, Alta** (3,962 totals, 131 storms)

| | Reading | Average miss, newer less older | Winters closer | Another number on |
|---|---|---|---|---|
| **`m13` against plain** | **Closer on past storms** | -0.26" (-0.40 to -0.12) | 5 of 6 | 2,924 totals, 92 storms |
| **`m14` against `m13`** | **No clear difference** | -0.04" (-0.36 to +0.30) | 3 of 6 | 3,634, 126 |
| **`m14` against plain** | **No clear difference** | -0.30" (-0.73 to +0.14) | 4 of 6 | 3,791, 128 |

- **"Closer" is not proof: the rule was chosen on these winters.** It is a quarter of an inch on a 7" miss. On invented reports a word came up about 1 time in 6 with nothing behind it, and a real change the size of the tenth got its word about 1 time in 7. So it is a lean, not a finding, and lifts no rule card.
- **"No clear difference" doesn't clear the chart's start:** on invented reports a change as big as the tenth gets this 4 times in 5, and one as big as the chart's start about half the time or more.

**All storms, by version** (everything from here on is a description)

| | Totals / storms | Average miss | Forecast over what fell | Inside the range | Over the top | 12"+, said / came | Totals with a range |
|---|---|---|---|---|---|---|---|
| **Alta**, plain | 3,962 / 131 | 7.37" | 0.75 | 73% | 17% | 43% / 57% | 3,245 |
| **Alta**, `m13` | 3,962 / 131 | 7.11" | 0.81 | 74% | 15% | 46% / 57% | 3,245 |
| **Alta**, `m14` | 3,962 / 131 | 7.07" | 0.96 | 76% | 10% | 54% / 57% | 3,245 |
| **Jackson**, all versions | 3,262 / 125 | 5.65" | 0.82 | 84% | 10% | 38% / 46% | 2,669 |

- **At Alta the two changes mostly moved the level, not the miss.** Together they took the forecast from 0.75 to 0.96 of what fell, and the odds of 12"+ from 43% to 54%, where 57% came. The average miss barely moved, 7.37" to 7.07". So the number is nearer to right on average, and about as far off as before on a typical storm. The range follows it up: fewer reports over the top (17% to 10%), more under the bottom (10% to 14%), and 73% to 76% inside.
- **With no floor on size it looks the same** (9,092 totals, 175 storms): 0.75, 0.80 and 0.93 of what fell; miss 4.40", 4.29" and 4.28". `m13` against plain is -0.11" (-0.18 to -0.05), `m14` against `m13` -0.01" (-0.15 to +0.15).
- **Storms called at 12"+** (1,947, 98): 0.76, 0.82 and 0.97 of what fell; miss 8.46", 8.02" and 7.94". `m14` against `m13` is -0.08" (-0.63 to +0.52).
- **In warm storms at Alta neither change made the miss smaller** (-7 C or warmer 400 m above the stake by the model's own temperature; 555, 41). Plain ran 1.04 times what fell, `m13` 1.10, `m14` 1.22, and the miss went 5.46", 5.49", 5.77". `m14` is meant to go back to `m13` in them, but it reads the temperature back from the chart, and that calls only 307 of the 555 warm. `m14` against `m13` is +0.28" (-0.12 to +0.68), not clear of 0.
  - *January 1 to April 10* (346, 26): 0.94, 1.03 and 1.16 times what fell; `m14` against `m13` +0.15" (-0.35 to +0.57). The tenth didn't shrink the miss here (+0.05", -0.35 to +0.39).
  - *November and December* (209, 16): already 1.24 on plain and `m13`, 1.34 on `m14`; +0.48" (-0.03 to +1.26), closer in 1 of the 4 winters it changed, on 11 storms. Few storms.
- **The rest at Alta** (3,407, 122): 0.72, 0.78 and 0.93 of what fell; miss 7.69", 7.38" and 7.29".
- **Jackson is unchanged and holds 0.82 of what fell:** 0.81 outside warm storms (3,057, 123), 1.06 in them (205, 23), 0.85 at 12"+ called (767, 63).

**No change is proposed.** What looks off is already on a list:
- *Warm storms at Alta:* the chart's start is graded on this winter's own runs from Apr 30 2027 (`TODO.md`; PLAN §46), and the chart's warm-storm inches after that (`IMPROVE.md`, "The 15-day chart's inches at Alta run high in warm storms"). Neither looks at November and December apart, and no check does. In a call, the chart's start can't touch those months before next November: it begins with storms due January 4.
- *Jackson's low level:* the same Apr 30 line grades a start there that is a tenth higher and leans with temperature. §46 tried it on older winters, and most of its gain went away.

**What this can't say**
- **The newest version is flattered.** The tenth, the chart's start and the warm-storm line were all chosen on these six winters, and the range widths and Alta's bend were fitted on some of them.
- **The computed number only, not our calls.** What Claude's judgment adds can't be rerun, and no logged call is regraded.
- **Which totals count leans on the chart at Alta,** which runs higher than Utah there. That tilts against `m14`, and a storm neither forecast saw is left out.
- Utah's past lines are rebuilt, not the real ones. Colorado and the next morning's number aren't covered. This winter's storms are locked until the Apr 30 reads are done.

Table: `research-data`, `our-start/regrade.md`. Scripts: `research/regrade.py`, `pipeline/test_regrade.py`.

## Does reading a storm's temperature right mend the warm storms at Alta? (PLAN §75; Dec 28 2026)

**For Aybars: it takes out part of the extra, not all of it. Live since December 27, on your yes.** On past storms the computed starting number for warm Alta storms came to 1.22 times what fell. With the storm's temperature read right it is 1.11. Half of the reports should be above a good number: 32% were, now 39%. From January to April 10, the months it matters for now, it goes from 1.16 to 1.04, and from 35% above to 45%. The average miss in warm storms goes from 5.8" to 5.5", a lean that could be luck. Nearly all colder storms stay as they are.
**What was wrong.** The rule says a warm storm keeps the older, lower start, because the 15-day chart reads high in them. But the temperature was worked back from the chart's own snow ratio, which depends on the wind too. Near the line, in anything but strong wind, that came out about 1 C colder than the model had it. So nearly half of the warm totals passed for cold ones and got the chart's number. The mend saves the model's own temperature with each run and uses it. This is the rule as it was meant, not a new one.

Six winters, 2020-21 to 2025-26, §51's totals of 2 or 3 mornings where the two raw forecasts average 6"+. Rules and code were reviewed twice and fixed before the one run (ceab50f). `m14` is the rule as it stood, `own` the mend, now `m21`.

**1. Put to Aybars.** By §51's words "No clear difference" over all storms: average miss -0.04" (-0.10 to +0.02), closer in 3 of 6 winters. It could hardly say more, since only 258 of 3,962 totals change.

| The 258 totals it changes, 36 storms | Average miss | Forecast over what fell | Reports above it (half is right) |
|---|---|---|---|
| `m14` | 5.31" | 1.21 | 30% |
| `own` | 4.75" | 1.01 | 44% |

| Warm storms at Alta (-7 C or warmer 400 m above the stake) | Totals / storms | Average miss, `m14` to `own` | Forecast over what fell | Reports above it |
|---|---|---|---|---|
| All | 555 / 41 | 5.77" to 5.47" | 1.22 to 1.11 | 32% to 39% |
| January 1 to April 10 | 346 / 26 | 4.92" to 4.74" | 1.16 to 1.04 | 35% to 45% |
| November and December | 209 / 16 | 7.17" to 6.69" | 1.34 to 1.25 | 27% to 29% |

- **How sure.** On warm storms the miss is 0.29" smaller, -0.70 to +0.11, closer in 3 of 6 winters: a lean, not proof, on 33 storms. Most of the gain is in 2022-23 and 2024-25; in 2020-21, 2021-22 and 2025-26 the mend was further off, and from January on there is none without 2022-23 (0.05" worse). On the 258 totals it is -0.56" (-1.39 to +0.33), closer on 156 and further on 102 (the reviewer's counts). The case for it is that the rule was carried out wrong, and that the totals it moves came out better on the whole, not worse.
- **What it does.** It mostly lowers the number: 243 of the 258 totals go down, and all of them together from 14.3" to 11.9" on average.
- **What it costs.** A storm changes sides of the line between runs a day apart more often, 5.0% of the time against 3.0%. When it does, our number moves less: 3.2" at the median, not 4.1".
- **Other storms** are nearly untouched (0.93 of what fell, 49% of reports above). The mend does change 20 totals of 9 storms that the tables count as colder, on average upward, and those it misses by more (3.5" to 4.4"). Odds of 12"+ in warm storms: said 44% before, 39% now, came 34%.

**2. A gradual line in place of a sharp one: no,** on forecasts alone (it steadied our number by 4% where 20% was asked).

**3. "Older warm storms came in nearer today's start."** The 15 older winters have no chart, so both starts are stand-ins made from five members of one model (281 calls, 69 storms). The one for the older start missed warm storms by 6.85", the one for the chart by 7.71"; closer in 10 of 15 winters. So the level warm storms came in at was nearer the lower start before these six winters too. It doesn't show that the line at -7 C is right, or that the chart reads high only in warm storms. January to April 10 alone: 6.79" against 7.99", 11 of 15. In November and December the chart's stand-in was nearer (6.41" against 7.15"), on 13 storms.

**What stays wrong**
- **November and December.** Warm storms there got 1.25 times what fell even with the mend, and it can't do more: the older start was as high. The two sets of winters disagree (0.73 of what fell on the older ones), so nothing is proposed on 16 and 13 storms. The chart's start begins with storms due January 4, so nothing here bears on it before next November.
- **The line and the lower start were found on these six winters,** which flatters both versions. The first unread ones are this winter's, read Apr 30 (`TODO.md`), both ways: as it ran, and read back.
- The past temperature is a stand-in, off by 0.6 to 0.9 C itself. On the newest full run the read-back went from 0.4 C too mild to 1.2 too cold on totals of 5"+, mostly 0.5 to 1 too cold.
- Jackson's number has no temperature in it and doesn't change.

**On the newest full run** (00z Dec 27 2026, a test copy): of 25 totals of two and three mornings two would come out on the other side, both around New Year's Day: the reports of January 1 and 2 (8" by the chart) are a warm storm at -6.9 C, where the read-back said -7.4, and those of December 31 to January 2 (13") at -6.9, where it said -7.1. Neither is touched live, since this start only begins with totals first due January 4, and from there on all of that run's storms are cold enough to stay on the chart both ways.

Pages: `research-data`, `our-start/warm-line.md` and `our-start/regrade.md`. Scripts: `research/warm_line.py`, `research/regrade.py`.

## The app's word for a ski day, once new snow counts (read Dec 26 2026; rules in `PLAN.md` §54)

**Verdict: a matter of taste.** The new words order past days better than the old ones, but among days with an account the gain is 6 points with a range that just touches zero, so by the rules the record can't tell the two apart there. Everything else asked for held. It went to Aybars as his choice, not as a proven gain, and he took it (Dec 26).

| How often the better day of two had the better word (same word counts half; 90%) | Days with an account (95, 40 storms) | Fresh days at Alta and Jackson, avalanche centers' words (231) |
|---|---|---|
| New words | **60%** (53 to 67; the bar was 60) | **64%** (60 to 68) |
| Old words, weather alone | 54% (49 to 60) | 53% (48 to 58) |
| Inches alone | 62% (54 to 70) | 50% (46 to 54) |
| New less old | +6 points (0 to +12; the low end is -0.05) | +11 (+7 to +14) |
| New less inches | -2 (-11 to +9) | +14 (+8 to +20) |
| "Great" but rated 2 or less (bar 1 in 5) | 1 of 18 | 6 of 63 |
| Average rating under great, good, OK, rough | 4.1, 3.1, 3.1, 3.1 | 4.0, 3.7, 3.1, 2.9 |

**What it says**
- **"Great" earns its name.** The other three words don't separate the days with an account: each averages 3.1. On how the snow itself rode, all four fall in order.
- **On those accounts inches alone do as well.** Counting the snow is most of the gain; the troubles add order only in how the snow rode, and the line for heavy snow was tested on those same words.

**Looked at afterwards, so descriptions**
- **Flat light took something off dry powder days, but didn't spoil them,** which leans Aybars's way. Dry powder days averaged 3.2 in flat light (26 days) and 4.0 in good light (16). Heavy powder days: 3.1 (25) and 3.5, on only 4 days. Most of these ratings are Claude's reading of what others wrote, and no test was run.
- **Still too harsh on the stormiest days.** Of six powder days called "rough" (strong wind, plus cold, heavy snow or flat light), three were rated 4 or 5: Alta on Feb 22 and 23 2023 and Mar 6 2025.
- **On his own 11 days the old words did a little better** (62% against 52%): two of his 5s, Winter Park Feb 21 2025 and Copper Mar 23 2025, are called heavy and stay "OK", Jackson's Feb 2 2025, his 2, goes up to "good", and Feb 8 there, his 3, to "great". Eleven days can't settle it, but they are his.
- **"Heavy" may misfire in Colorado:** the six powder days it caught were rated 1, 2, 3, 3, 5, 5. The 700 mb air there is close to the ground. A report with its water, where there is one, is used first in the app; the past days had none.

Nothing was changed after the reading. **Limits:** `PLAN.md` §54, "Weak spots". Rebuild: `research/day_words.py pull`, then `score`, on a `research-data` checkout.

## Our own snow from the model's files, beside Utah's charts (PLAN §56; Dec 26 2026)
**For Aybars: once multiplied by one steady number, our own arithmetic lands within an inch of Utah's chart on a typical storm, about half as far off as Utah's chart from 12 hours earlier.** So an update near 1:20 pm could one day have a stand-in for the charts that come after 4 pm. The number isn't ready for that yet (below). This compares two calculations of the same model runs. It does not say which is closer to the snow that falls.

**The reading, each of the four: "Can stand in for Utah's chart".** Fall runs of 00z, Nov 17 to Dec 25, mornings 2 to 7; 22 to 28 runs a line, but only 7 to 10 separate storms, and one month's weather.

| Totals (runs, storms) | Utah's average | Raw less Utah | Raised less Utah | Raw times one number, typical miss | On the totals an older chart has too: ours / the older chart |
|---|---|---|---|---|---|
| Alta, European, 72 h (24, 9) | 7.7" | -3.3" (-43%) | +3.6" (+46%) | 0.3" | 0.3" / 0.9" |
| Alta, European, storm (27, 7) | 7.5" | -3.2" (-43%) | +3.3" (+44%) | 0.5" | 0.8" / 1.1" |
| Alta, American, 72 h (25, 10) | 11.5" | -4.8" (-42%) | +1.8" (+15%) | 0.4" | 0.8" / 1.7" |
| Alta, American, storm (28, 8) | 11.8" | -4.8" (-40%) | +2.0" (+17%) | 0.7" | 1.0" / 2.0" |
| Jackson, European, 72 h (22, 8) | 7.6" | -1.8" (-24%) | +2.4" (+32%) | 0.3" | 0.3" / 0.7" |
| Jackson, European, storm (26, 8) | 8.6" | -2.0" (-23%) | +2.8" (+32%) | 0.2" | 0.2" / 0.5" |
| Jackson, American, 72 h (25, 8) | 9.9" | -3.3" (-33%) | -0.1" (-1%) | 0.3" | 0.3" / 1.0" |
| Jackson, American, storm (25, 8) | 11.5" | -3.8" (-33%) | -0.1" (-1%) | 0.2" | 0.4" / 1.0" |

- **Neither amount matches Utah as it stands.** Raw is a quarter to nearly half under; raised, the 15-day chart's, is over at Alta and on Jackson's European, by design (a gauge's level).
- **Single mornings** typically miss by 0.1 to 0.4" with the number, against 0.4 to 0.9" for the older chart. Ours does about as well early as late; on mornings 2 and 3 of Jackson's European the older chart does as well (0.2" each).
- **Storms split by morning are weaker at Alta** (corrected after the review; the fall starts at morning 2). There the older chart was closer twice: European storms over by morning 3, ours 1.2" against 0.9" (5 totals), and American storms from morning 4 on, 1.6" against 1.5" (14).
- **The steady number doesn't carry to a one-cell read** (after the review). The fall sample spreads its water from the four cells around the point. The live sample, and `direct_ens.py` as first written, take the nearest one. Of 72 h totals:

| | The fall's number | The live runs' own | The fall's on the live runs: average miss | Typical miss |
|---|---|---|---|---|
| Alta, European | 1.76 | 2.05 | -1.0" on 7.4" | 0.93" |
| Alta, American | 1.72 | 1.77 | -0.2" on 7.3" | 0.66" |
| Jackson, European | 1.32 | 1.19 | +1.0" on 8.6" | 0.97" |
| Jackson, American | 1.49 | 1.59 | -0.5" on 8.3" | 0.15" |

  Thin: 2 storms. `direct_ens.py` now reads the same four cells for the European. On one wet morning (00z Dec 25, morning 6) that gave 5.3" at Jackson and 3.2" at Alta, where this rebuild has 5.2" and 3.2"; one cell gave 6.4" and 2.7". Times the fall's number, 7.1" and 5.6"; Utah's chart, 6.7" and 5.4". One morning settles nothing: before any use, check the number on that reader's own totals, or fit it there. The American's file is coarser, one cell still, and needs its own number.
- **Written after the reading:** the numbers are 1.76 and 1.7 at Alta and 1.3 and 1.5 at Jackson. Made only on storms already over, ours still beat the older chart on every line (0.3 to 0.9" against 0.6 to 2.0"), narrowly on the two European storm lines (Jackson's 0.50" against 0.59" misses the quarter the rules ask for). One total in ten was off by more than 0.8 to 1.2", and Alta's American by more than 2.5 to 2.8" (worst 4.3").
- **The live sample is too small to read:** 3 European and 4 American runs, 2 storms. The same direction; with the number its American did no better than the older chart on 72 h and storm totals (3 to 10 of them).
- **Mornings with no reading** (after the review). The script ended a storm at one, as if it were dry, and 44 of the 131 storm totals begin or end beside one, so some are cut short. With a blank between two wet mornings joining them, Alta has 8 storms and Jackson 7, not 10 and 8. No single run had such a blank, so the totals are the same, the typical misses don't move, and all four readings stand.
- **How firm** (the review's own runs): drawing the storms again at random, Alta's storm lines pass the bar only 53% (European) and 72% (American) of the time; Jackson's 72 h lines always do.
- **Limits.** Totals with one line hidden behind the other were dropped (52 to 68 of the 72 h ones a line, by the review's count, against 50 to 83 used), so storms the two families agree on are under-counted. The fall sample is an archive's copy, its snow ratio fitted, not read. No January or later. Rules: `PLAN.md` §56. Rebuild: `research/direct_snow.py`, seconds.

## Do past storms that looked like this one say how it will go? (PLAN §60; Dec 27 2026)
**For Aybars: they say something real about how a storm will ski, and too little about how many inches to use yet.** We matched every past storm that showed up in the forecast four days out against every other past storm in 21 winters (2004-05 on, less 2019-20 and this one): the same size, then the most alike in timing, temperature, wind and the weather map. Looking back over Alta's runs after the reading: when the ten matches had skied poorly (one run in five), the storm brought two good ski days or more of four 21% of the time. When they had skied well (one in seven), 72%. Storms picked by size alone sat near 42% both times. The other two thirds, in between, taken together came in much like size alone (44% against 42%); split at 1.5 good days they were 33% and 52%. On inches they lean the right way, but taken as they are they were no closer than size alone.

**The reading (a finding): "The look helps", on both** (rules and code reviewed before the one run, commits 0405f96 and 5d3e4f4). Alta, runs that showed 8" or more of model snow, 14 to 17 of 21 winters ahead:

| | Runs | Ten matches | All storms that size | Difference | 97.5% range |
|---|---|---|---|---|---|
| Snow, distance in inches | 341 | 6.70 | 7.37 | -0.68 (-9%) | -1.11 to -0.23 |
| Good ski days of 4, squared miss | 329 | 0.94 | 1.26 | -0.32 (-25%) | -0.53 to -0.10 |

Both are corrected for ten being a small set, as the rules say. Beside it, no reading: Jackson gave the same picture (snow -9%, 503 runs; good days -28%, 502 runs). Five matches or twenty, or any one part of the look left out, still helped the skiing at Alta (-18 to -30%). The snow at Alta was "Not shown" without timing or without the map (-5% each).

**What it is worth in practice** (written after the reading; descriptions, `after.py` in the data folder)
- **Inches: a small lead, not a better number.** Without the correction, the ten as they stand are level with size (7.44 against 7.43 at Alta, 5.28 against 5.30 at Jackson), and the middle of the ten misses by as much as the middle of all storms that size (10.6" and 10.6"; Jackson 7.3" and 7.6"). About half of the matches' lean away from size came true over all runs (0.51" for each inch at Alta, 0.56" at Jackson; at Alta, 6" or more above size, 70 runs: size said 23", the matches 31", 28" fell). The reviewer's own try: a quarter of the matches mixed into size beats size by 2% at Alta and 2.4% at Jackson, chosen after the fact. Our own start already knows more than size does, and this wasn't set against it. So the matches move no number.
- **Skiing: a real difference.** Without the correction, 17% closer at Alta and 19% at Jackson. How often two or more good days came:

| The ten matches averaged | Alta: runs (separate storms, winters) | Two or more came | Storms that size | Jackson: runs (separate storms, winters) | Two or more came | Storms that size |
|---|---|---|---|---|---|---|
| under 1 good day | 71 (56, 17) | 21% | 41% | 194 (149, 20) | 16% | 31% |
| 1 to under 2 | 208 (156, 21) | 44% | 42% | 257 (191, 21) | 42% | 32% |
| 2 or more | 50 (44, 19) | 72% | 43% | 51 (47, 19) | 61% | 34% |

- **Most of the skiing gain is cold and calm,** as the rules expected (§34). Against storms of the same size with as many cold and calm halves, Alta's gain falls from 25% to 9% (-0.20 to +0.02, not clear); with a close temperature and wind, 5%. Jackson keeps 15% and 8%. So the matches are mostly a better way to see something we already knew, with the real mornings attached.
- **It isn't the time of year or one era.** Against storms within 30 days of the same date: snow -9%, good days -24%. Up to 2018-19: -8% and -23%. Since 2020-21: -12% and -34% (99 runs; good days' range reaches +0.07).
- **A lead on busts, found after seeing the New Year's list, so not evidence yet.** When three or more of Alta's ten matches ended under 8", the storm did too in 11 of 32 runs (34%, 17 winters), against 19 of 309 otherwise (6%). Size alone put those 32 at 15%, so the matches doubled it. At Jackson (three or more under 5") it did not repeat: 1 of 17, against 6%.

**The first use, 00z 12/27, mornings Dec 31 to Jan 3 at Alta.** The live run has thirty members, and which five are taken changes the list (8.0 to 13.6 model inches), so the page takes six sets of five and shows the ten storms that came up most. Six brought 20.5 to 56.5" and four under 8", with nothing between. Five of the ten had two or more good days (a sixth has one morning unrated), against 40% of the 209 fully rated storms that size. The matches of the six sets averaged 1.2 to 2.4 good days: the table's middle line, with two sets in its top one. Putting six sets together was not part of the test.

**What it changes.** No number, call or page of ours. As the rules set out, the skiing word goes on Aybars's private page, and the snow is a lead whose next step is a test against our own start and range (§§41, 44). Proposed to Aybars (`IMPROVE.md`): Alta's updates get this list by code and use it for how a storm may ski. Jackson stays "not tested".

**Limits.** All 21 winters had been read before for other questions, and cold and calm came from them. Five members of an older American ensemble, a run every other day, four to seven days out only. Runs of one storm count more than once; the ranges redraw whole winters. Good ski days are §34's measure (new snow, dry enough, wind under 25 knots at 700 mb, no thaw), not a rating by anyone who was there. Colorado not tried. Rules: `PLAN.md` §60. Rebuild: `research/past_storms.py` with `past-storms/` on `research-data`, minutes.

## When a storm fizzles at Alta, had its center gone by too far south? (PLAN §61; Dec 27 2026)
**For Aybars: southern Arizona isn't too far; Mexico is, by about 5".** Two of the four fizzles closest to the New Year's storm had a low that went well south, so "how far south" looked like the thing to watch. The line we drew before looking, 34N, a little north of Phoenix, didn't separate anything. The bands looked at afterward say why: storms centered from southern Arizona to southern Utah did best, the few over Mexico brought less but fizzled no more often, and the ones centered north of that, or only brushing by, came up short most often.

**The reading (a finding): "Not shown".** Rules and code before the read (commits ccf1111 and 31ca563, not reviewed before it). 341 runs that showed 8" or more of model snow. What fell less the middle of all storms that size, center south of 34N (110 runs) less the rest: **+0.4", 95% -2.3 to +3.3**.

Beside it, descriptions; the bands were fixed before, the pattern in them wasn't predicted:

| Center really passed | Runs (separate storms, winters) | Fell, average | Storms that size, middle | Under 8" | Storms that size | Good ski days of 4 | Storms that size |
|---|---|---|---|---|---|---|---|
| south of 31N (Mexico) | 37 (31, 20) | 21.0" | 22.9" | 5% | 12% | 1.35 | 1.23 |
| 31 to 34N (southern Arizona) | 73 (54, 19) | 28.8" | 23.5" | 7% | 11% | 1.46 | 1.26 |
| 34 to 39N (northern Arizona, southern Utah) | 144 (104, 21) | 30.0" | 24.0" | 5% | 11% | 1.46 | 1.26 |
| 39N and north | 87 (64, 17) | 20.1" | 23.4" | 18% | 11% | 0.84 | 1.25 |

- An average runs above a middle, so the "fell" column sits high everywhere; compare the rows, not the two columns.
- Four days out, the forecast's own average map told the same story more weakly: north of 39N, 95 runs, 15% under 8" against 10%, and 0.98 good days against 1.28.
- **The New Year's storm, 00z 12/27:** the average map puts the center at 33N. Of the thirty members 5 are south of 31N, 13 at 31 to 34N, 12 at 34 to 39N, none farther north.

- **Past the read: too far south is Mexico.** South of 31N less the rest: 5.1" less snow (95% -9.2 to -1.6, 37 runs), with no more totals under 8" and no fewer good ski days. The 34N line hid it by putting these beside the strongest band (the reviewer's point).
- **Past the read: the weakest case is the north, a lead found by looking at this table.** Center at 39N or farther north less the rest: 7.9" less snow (95% -11.8 to -4.0), under 8" more often by 13 points (+3 to +26), 0.6 fewer good ski days (-0.9 to -0.3). The gap grows the farther north the line is drawn (-3.0" at 36N, -5.7" at 37.5N, -9.7" at 41N, -11.1" at 43N). Placed by the forecast's average map, four days out: 6.7" less (-10.8 to -2.4), 0.5 fewer good days (-0.8 to -0.1). **How sure:** in 65 of these 87 runs the strongest spin sat on the edge of the box searched, so many are a brush from a storm centered elsewhere, not a center placed at 39N; with wider boxes the reviewer got 5.4" and 3.6" less. The direction held, the size didn't. Of the 30 runs that ended under 8", 16 were north ones, 7 at 34 to 39N and 7 south of 34N.

**What it changes.** Nothing in a number or a call. Aybars's page shows the four bands and where the thirty members have the center. The leads go to `IMPROVE.md`: whether our own start is already lower on those storms isn't known.

**Limits.** "Center" is where the flow at 18,000 feet turns hardest, averaged over about 500 miles, on one map a day; the strongest in four days may belong to a second storm. It says where, not whether the trough split. Rebuild: `research/how_far_south.py`; the maps, outputs and the later look (`north.py`) are in `past-storms/south/` on `research-data`.

## Do lookalikes, or where a storm's center goes, bring our own start at Alta closer? (PLAN §73; Dec 27 2026)
**For Aybars: no, so our number stays as it is.** Two leads looked like a way to call an Alta storm's size better four days out: past storms that looked alike, and storms centered far to the north coming up short. Set beside our own start, the lookalikes still know something it doesn't, but using it would bring our average miss from 9.1" to 9.0" on four mornings of snow. Storms to the north aren't shown to come up short of our number: most likely it already comes down for them.

**The readings (findings)** (rules and code reviewed twice before the one run, commit b41cc7a). Alta, the four mornings first due 4 days out, our start at 12" or more: 572 runs, 343 storms, 21 winters. Our start averaged 23.5" and 22.4" fell.

| | Fell over our start, one group over the other | 97.5% range | Average miss there, start alone | With it | Winters ahead | |
|---|---|---|---|---|---|---|
| Lookalikes: the third they said most for, over the third they said least for | 1.18 | 1.05 to 1.34 | 9.13" | 9.04" (1.0% smaller) | 11 of 21 | Tells more, too little to use |
| Center south of 39N, over 39N or farther north (151 runs) | 1.10 | 0.96 to 1.26 | 8.84" | 8.88" (0.4% bigger) | 10 of 21 | Not shown |

"Tells more" needed a miss 3% smaller. On the six recent winters, where the start is really ours, neither helps either: the miss moves by less than half a percent.

**Beside it** (descriptions)
- **Against the model's raw size, on these same storms, the northern lead is there:** 1.24 (1.07 to 1.44). By the rules' own line that means our start most likely knows it already; on recent forecasts it comes down about a tenth on such storms. The lookalikes read 1.18 against raw size too (1.04 to 1.36), so our start doesn't seem to hold what they know.
- **The matches leaned the right way, but by more than what came.** Where they said 0.85 times our start or less, 0.74 on average, 0.82 fell (72 runs, 63 storms); at 1.15 or more, 1.27 on average, 1.10 (135 runs, 113 storms); in between 0.99. Here and in the next line each group of winters is first brought to its own level.
- By the forecast's center: over Mexico, south of 31N, 0.88 of our start (52 runs, 40 storms); southern Arizona 1.12; northern Arizona and southern Utah 1.02; farther north 0.93. Mexico's shortfall was the other half of §61's lead. It had no reading here, so it stays open (`IMPROVE.md`).

**What it changes.** Nothing in a number or a call. The two leads tested here, the look and the northern center, close (`IMPROVE.md`). How a storm will *ski* is where the lookalikes help (§60), and that use stays.

**Limits.** All these winters had been read for both leads. For 15 of the 21 the start is a stand-in from five members of the American model, 24% apart from ours storm by storm on recent winters. On made-up storms the test saw a northern shortfall of a quarter 96 times in 100, but one of 15% only two times in three, so a small one could still be there. Four mornings together, Alta alone. Rebuild: `research/look_on_our_start.py score` on a `research-data` checkout, under a minute; the output is in `past-storms/on-our-start.md` there.

## Do lookalikes work at Jackson's smaller storms, and in Colorado? (PLAN §62; Dec 27 2026)
**For Aybars: not that we could show at Jackson, and only a little in Colorado.** Alta's test covered storms of 8" or more in the model. New Year's shows Jackson 7.6", so I tested its storms of 4 to 8", and then Winter Park, Copper and Steamboat from 4" up. At Jackson, the ten past storms that looked most alike came a hair closer than all storms that size, too little to tell from luck, and taken as they are they were further off on the snow. In Colorado they were a little closer on both snow and skiing, in 17 of 21 winters, but the gain is too small to change what anyone would do.

**The readings (findings)** (rules and code reviewed before the one run, commits 4f10fa8 and 27207dd):

| | Runs | Ten matches | All storms that size | Difference | 97.5% range | Winters ahead | |
|---|---|---|---|---|---|---|---|
| Jackson, 4 to under 8": snow, distance in inches | 394 | 4.00 | 4.14 | -0.13 (-3%) | -0.30 to +0.03 | 13 of 21 | Not shown |
| Jackson, 4 to under 8": good ski days of 4, squared miss | 393 | 0.68 | 0.73 | -0.06 (-8%) | -0.13 to +0.01 | 14 of 21 | Not shown |
| Colorado, 4" or more: snow | 1,268 | 3.97 | 4.36 | -0.38 (-9%) | -0.57 to -0.19 | 17 of 21 | The look helps |
| Colorado, 4" or more: good ski days | 1,262 | 0.64 | 0.72 | -0.09 (-12%) | -0.13 to -0.05 | 17 of 21 | The look helps |

**Beside it, no reading.** All six Colorado lines lean the same way: snow -13% at Winter Park, -11% at Copper, -4% at Steamboat (range past 0); good days -13%, -10% (range just reaches 0) and -12%.

**What it is worth in practice** (descriptions)
- **Without the correction for ten being a small set, little of the gain in Colorado is left:** none on snow (4.39 against 4.39), 3% on good days (0.71 against 0.73). At Jackson's smaller storms the ten were worse on snow (4.41 against 4.15) and level on good days (0.75 against 0.74). At Alta the ten as they stand were 17% closer on the skiing (§60's findings).
- **The word that works at Alta has next to nothing to say here.** How often two or more good days came:

| The ten matches averaged | Colorado: runs | Two or more came | Storms that size | Jackson, 4 to under 8": runs | Two or more came | Storms that size |
|---|---|---|---|---|---|---|
| under 1 good day | 1,014 | 14% | 15% | 297 | 14% | 18% |
| 1 to under 2 | 246 | 28% | 20% | 96 | 26% | 21% |
| 2 or more | 2 | none | 26% | 0 | | |

  In four runs of five the ten say "few good days", which is what the size says too. The one use is a lean up, 28% against 20%, when the ten averaged a good day or more.
- **Likely reasons it is less than at Alta, not tested:** these storms are small (Colorado's brought 11.9" in four mornings on average, Jackson's 10.1"), so few have two good days to find. In Colorado the good days themselves are blurred: a gauge's "6 inches" is right about six times in ten.

**What it changes.** No number, call or page of the app. As the rules set out, Jackson's New Year's list stays on Aybars's page as stories, with this reading in a sentence; a Colorado list goes on it marked tested, with how little that is worth. The rules say Aybars is then asked whether Colorado's updates get the paragraph Alta's have: **the advice is no** (`IMPROVE.md`). Colorado's snow joined §60's lead, which gained too little at Alta (Dec 27, above); Colorado itself was never set against our own start. A list for a Jackson storm of 8" or more still has no reading of its own: it did well beside Alta's (§60's findings), seen before anyone set a rule for it.

**Limits.** Those of §60. Colorado's inches are estimated from three gauges, fitted on six winters of the resorts' reports, and its good ski day has since been set against how days skied and found too weak to use, blind to wind at Winter Park and Copper (§64, below). There and at Jackson, three of the good day's four checks come from the same model as the look, so part of the skiing gain may be the model agreeing with itself. The three mountains share most storms: the 1,268 runs are far fewer separate ones. Rules: `PLAN.md` §62. Rebuild: `past_storms.py more past-storms . --reviewed` in a checkout of `research-data`, about 4 minutes; the table is `past-storms/colorado/more.md` there.

## Alta or stay in Colorado: do the numbers pick the better side? (PLAN §63; Dec 27 2026)
**For Aybars: the dot chart isn't worth building, and comparing Alta's number with Colorado's didn't pick better than going every time Alta showed 12"+.** That is on inches, for three mornings starting four days out, with 6" taken off Alta for the drives. It came up 399 times in 21 winters (a run a day in the last six). Alta got at least 6" more than the Colorado mountain that looked best in 63% of them, and Colorado got more in 21%.

**When a good storm at home did count** (a look after the reading, small groups):

| Alta got 6"+ more / Colorado got more (cases) | Colorado's best under 9" | 9 to 12" | 12"+ |
|---|---|---|---|
| Alta's number 12 to 18" | 65% / 11% (97) | 57% / 25% (60) | **41% / 43% (51)** |
| Alta's number 18"+ | 71% / 12% (24) | 71% / 18% (38) | 70% / 19% (129) |

So your lean toward staying when it storms here too fits an ordinary Alta storm, though in the older winters alone the range takes in no difference. For a big one the 21 winters together show no drop, but the two groups of winters disagree and few cases had under 9" at home.

**The readings (findings), as the rules set out** (rules and code reviewed before the one run, commits 43f6509 and 243f96e):

| | What came out | Word |
|---|---|---|
| 1. The middle 80% of the dots held what fell, Colorado | 71% (68 to 73), 1,980 windows; pulled apart 76% (73 to 78) | "Too narrow"; pulled apart "About right" |
| 1. The same, the gap between Alta and home | 72% (63 to 80), 238 cases; pulled apart 75% (67 to 83) | "Too narrow"; pulled apart "Not settled" |
| 2. Odds from the dots pulled apart against odds from the two numbers | miss 2% smaller (-5 to 9) | "Nothing shown beyond the two numbers" |
| 3. Going only when Alta's number is 6"+ above home's, against always going | -0.0" a case (-1.1 to +0.9); +0.6 in the six winters, -0.3 in the fifteen | "Not shown to pick better than always going" |

- **1: Colorado's spread needed about 15% more, Alta's about 5%.** A-Basin was the worst (63% held, more often under than over). In gauges and water it was 63% in Colorado (§16); against the resorts' own reports, in snow, it is less bad.
- **2 would mostly miss a small gain:** on invented storms even honest dots beat the two numbers in one try of five. So the gain is small or absent, not shown to be nothing.
- **The mockup's odds ran a little low.** The dots said Alta by 6"+ 59% of the time and it came 65%. Where they gave Alta less than one chance in three (30 cases) it still won 37%.
- **3: staying home on the close ones skipped three to four drives in ten.** Those drives would have brought 6.0" extra on average (counted as the rules do), the same as the 6" charged, so net of the charge it came out even. If the drives are worth more, the comparison starts to pay: at 9" it did 0.9" a case better than always going, and at 12", where always going loses to staying home, it still came out 1.0" ahead of home (the six winters, no reading). So the 6", Claude's guess, matters more than the chart.
- **Nearer is better, in the six winters:** picking by the numbers beat always going by 0.9" three days out, 0.6" at four, 0.1" at five, then -0.1" and -0.6" at six and seven. No range was read on these.

**More from the look after the reading** (descriptions, `after.py` in the data folder)
- **By how far apart the two numbers were:** Alta by 6"+ in 70% with its number 6"+ above (257 cases; Colorado more in 15%), 55% at 0 to 6" (121; 28%), 29% when behind (21; 52%). Six or more above, against the rest: +19 points (+8 to +30). Most of that is the six recent winters (+26, +10 to +43); the fifteen older ones alone gave +10 (-2 to +22).
- **The corner in bold,** Colorado at 12"+ against under 9", Alta at 12 to 18": -24 points (-41 to -3); -32 in the six winters, -16 (-36 to +9) in the older. The two numbers rise together (r 0.64), so sorting by Colorado's alone hides this (62% at 9"+, 66% below); the first draft made that mistake and the reviewer caught it.
- **Colorado's three mornings a day later** (storms get there later): 62% in place of 65% in the six winters, 55% in place of 61% in the older ones. With Alta 0 to 6" above, Alta was 6"+ ahead about 4 times in 10 and Colorado got more about 1 time in 3.
- **The winner's luck didn't show.** Home is the best-looking of five mountains, so its number should lean high; it said 12.1" and 12.4" came (older winters 11.4" and 11.2").
- **He can choose Colorado's mountain in the morning.** Against whichever of the five did best, known only afterward, Alta was 6"+ ahead in 57% of 153 cases, not 66%.

**This New Year's, on the numbers of 12/27 overnight: about 7 in 10, near the edge of the bold corner.** Over three mornings, January 1 to 3, Alta comes to about 20" (our 16" for the 2nd and 3rd, and about 4" of our 7" for December 31 and January 1, going by NBM's split), against 12" at Winter Park on January 2 to 4. That is 8" apart, and 18"+ at Alta. If Alta slipped to 16" with Winter Park still at 12", it would be in the corner: about 4 in 10, with Colorado getting more about as often. The match is loose: Colorado's window sits a day later, the storm is five days out and not four, and these are our calls, not the stand-in. The mockup's dots counted January 2 and 3 alone at Alta, a night earlier against Steamboat's 12", and come to 44%, with 34% for Colorado (`three-ideas/site/home.json`, project files).

**What it changes.** Nothing yet. By the rules the mockup isn't used, and a trip's update may carry one sentence with the count and no lean. Proposed to Aybars (`IMPROVE.md`).

**Limits.** Inches only: nothing on how it skied, wind or open terrain, which is what has spoiled his trips. "Our number" is a stand-in made from the ensembles, since our real calls aren't on file for past winters. The cases of one storm repeat (238 runs in 62 ten-day blocks); the ranges redraw whole winters. The older winters are five members of an older American model with gauges for Colorado, two thirds of reading 3. Winters differed: Alta won 43 to 48% in 2020-21, 2021-22 and 2025-26, and 74 to 81% in the three between. Rules: `PLAN.md` §63. Rebuild: `research/alta_or_home.py` with `alta-or-home/` on `research-data`, seconds; it needs the private reports.

## Does our Colorado "good ski day" match how days there skied? (PLAN §64; Dec 27 2026)
**For Aybars: not well enough, so we can't yet say whether Alta or Colorado gives you more good ski days.** We set 16 winters of fresh days at Winter Park, Copper and Steamboat beside what people out near them wrote about the snow. Days our measure calls good did ride better, but not by enough to lean on: 62% of the time against another fresh day, where a coin gives 50% and we ask 65%. Two things stand out, neither of them tested as the cause. **At Winter Park and Copper it saw one windy day out of 696,** and wind is one of the things that has spoiled your trips. And at Winter Park its temperature checks told good days from bad no better than a coin. Alta's measure passed the same check, at 70%.

**The reading (a finding): "Leans the right way, too weak to use"** (rules and code reviewed before the readers began, commits 4368a16 and d21d164; read once). 312 fresh days had words, 181 of them said something about the snow. On the 33 days both blind readers rated they were never more than a point apart (rank 0.96); on 9 more of the 60 they both read, one gave a rating and the other found nothing said.

| A good day rated above another fresh day at the same mountain | Share of pairs, 90% range | Good, other days |
|---|---|---|
| Colorado, the three together | **62%** (55 to 70; the bar was 65) | 78, 103 |
| Winter Park | 53% (42 to 65) | 28, 38 |
| Copper | 68% (58 to 76) | 26, 38 |
| Steamboat | 70% (62 to 79) | 24, 27 |
| Alta, its days checked the same way | 70% (67 to 72) | 192, 120 |

As the rules set out, the comparison with Alta was not run, and the second reading (does the word mean the same at both ends) was not read. Its numbers were printed: Colorado's good days averaged 3.2 of 5 and Alta's 4.1. That is no measure of whose snow is better, because Utah's words are a professional's bulletin and Colorado's mostly the public's own.

**Where it falls short** (looked at afterward, so descriptions; `after_colorado.txt` in the data folder)
- **The wind check is blind at two of the three.** It reads the American model's wind at 700 mb, about 10,000 feet. At Winter Park and Copper that is near the model's ground, down among the valleys: the middle fresh day had 9 and 6 knots, and it said "windy" on 1 of 392 fresh days and on none of 304. At Steamboat, where it does see wind, it was the best check of all (72%, 62 to 82). That alone doesn't explain the miss: Copper is just as blind and came out at 68%.
- **Most of the shortfall is Winter Park, where the temperature checks said nothing either:** light snow 51%, staying cold 45%. At Copper they did best (70% and 72%). So a better wind check may not be enough at Winter Park.
- **More inches didn't mean better riding:** 49%.
- **For the app's word "heavy" in Colorado** (`IMPROVE.md`, "Heavy snow" may misfire): the 700 mb line held at Copper (70%, 58 to 80), leaned right at Steamboat (59%, 47 to 71) and was a coin flip at Winter Park (51%, 38 to 66). Of the 83 days it called heavy, 17 were rated 4 or 5.

**What it changes.** No number, call or page. §62's reading that lookalike storms help a little with Colorado's good ski days stands on this weak measure, one more reason to leave it unused. A wind check that can see the ridges was tried next, below, and told nothing.

**Measured wind on top told nothing either (rule fixed first, commit fe48ad8; one look, the same day): "Nothing to go on", so the idea is dropped.** Four stations on or near the two ridges have the wind for 106 of the 130 rated days at Winter Park and Copper. The 88 calm ones were rated above the 18 in their station's windiest fifth in 47% of pairs (36 to 58; the line was 60%), 48% at Winter Park and 45% at Copper; the calmer half against the windier, 51%. The reviewer's tries with gusts and with the ski hours alone found no more (43 to 49%). With 18 windy days a small use of wind would be missed more often than not. The answer fits people who go where the snow is sheltered. It doesn't say wind leaves a resort's open bowls alone, only that these reports can't show it. The 157 fresh days whose only reports come from 25 to 40 km out stay unread. A retry needs accounts from inside the resorts.

**Limits.** The reports come from passes and side country up to 25 km off, by people who look for sheltered snow. "Fresh" is a gauge's word, right about six times in ten. With 181 days, a measure as good as Jackson's (67%) would miss the bar about three times in ten. The three mountains' own shares rest on 51 to 66 days each. Rules: `PLAN.md` §64. Rebuild: `research/colorado_days.py check` with `storm-ski/` on `research-data`; `pull_colorado_words.py` there gets the reports again in 90 seconds.

## Where does new snow land by height on each mountain? (Dec 27 2026)
**For Aybars: at Jackson the middle of the mountain gets more than the live map says. Nothing found is solid enough to change the Colorado mountains.** On the storm maps' Forecast snow view, a 10" morning at
Rendezvous Bowl showed about 7" at mid-mountain; the stakes there say a bit over 8". The base was right (3.5"). The rule was written before the numbers were read; what was added on the way is marked as such in it.

**Jackson, measured on the hill (a finding).** The avalanche center's plots, every morning Nov 15 to Mar 31, winters 2000-01 on (3,582 mornings with all three). Share of Rendezvous Bowl's snow:

| Plot | Measured (95%, whole winters redrawn) | Live map |
|---|---|---|
| Raymer, 9,360 ft | 1.05 | 0.95 |
| Mid-mountain, 8,180 ft | 0.835 (0.81 to 0.87) | 0.70 |
| Base, 6,510 ft | 0.346 (0.33 to 0.37) | 0.35 |

- Fitted on odd winters and checked on even ones, then the other way, on mornings with 2" or more: mid-mountain's total came within 0 to 3% (live 17 to 18% low), and the typical miss at mid fell from 1.5" to 1.4". At the base nothing changed.
- One morning still differs a lot: 1.4" is the average miss even with the right share. Raymer, a little above the Bowl's snow, is drawn level with it.
- By size of morning (2 to 4", 4 to 8", 8" and more, the mean of Bowl and Mid): mid 0.79, 0.85, 0.88; base 0.27, 0.35, 0.41, so on small mornings the curve runs high at the base, as the live rate does. March runs lowest at both.

**Left as they are.**
- *High terrain in Colorado, a change made and taken back the same day.* Five spring NASA flights over three basins, read as one line from 11,700 ft to the summits, said snow stops growing at the treeline, and the rule passed. The second model's check found the line was the wrong measure: depth goes on growing to about 12,000 to 12,600 ft in three of the five. On 11,700 to 12,500 ft, where the lifts' high terrain is, it changes by +22, -10, +20, -12 and -13% per 1,000 ft. One flight also held Highlands, which had been read before. So: not shown. The lead: live adds 29% per 1,000 ft at A-Basin, more than any of the five.
- *Winter Park, lower mountain:* the town observer gets 0.69 of the resort's report (six winters), the live map says 0.71. A lead for the upper half: Berthoud Pass (11,313 ft) got only about 1.03 times the resort's snow by way of the town, where the map says 1.23. It failed its own check (the town's share of the Pass's water has grown 15 to 18% since the Pass's record ended in 1985), so nothing changes on it.
- *Highlands:* Aspen's observer against the resort's report 0.57 (0.50 to 0.65), live 0.62. Close enough.
- *Copper:* NASA says far steeper than the live 5% per 1,000 ft (44% on shaded slopes in April), but April melt makes low ground look thin, and the snow station couldn't be compared fairly with the report (the method's own error ran from 0.45 to 0.77). A lead, not a result.
- *A-Basin below 11,700 ft:* stations off the hill say flatter than live, NASA says steeper.
- *Alta/Snowbird and Steamboat:* right within 0.10 when checked Dec 26.

**What it changes.** `pipeline/app_bands.json` carries Jackson's curve, and the storm maps' page draws it once Aybars says yes. On the Dec 26 storm (06z 12/25 runs, average 4.7" at the Bowl's stake) Jackson's Casper blues go from 2.9 to 3.3", Apres Vous from
2.6 to 3.0", the Hobacks from 2.9 to 3.3" and Rendezvous Bowl from 5.1 to 4.7". No other mountain moves. No forecast, call or grade reads this.

**Limits.** Jackson above Rendezvous Bowl isn't measured, so it is held flat. A second model (Sonnet 5.6) redid Jackson, the town comparisons, the five flights and the page's formula. Rule, scripts and readings: project files `new-snow-height/`; the resorts' daily reports it uses are private.

**Alta and Steamboat, added Dec 27: nothing changes. No two independent lines agree that either map is wrong.** Rules: §65, the last addition. Winters with 40 or more shared days, every shared day counted.

| Lower place over higher place | Days, winters | Measured share | Map's share | Rate per 1,000 ft: measured, map |
|---|---|---|---|---|
| Alta observer (8,710 ft) over Collins (9,662 ft), new snow | 2,041, 22 | 0.797 (0.77 to 0.82) | 0.863 | 0.22, 0.15 |
| Same, water | 2,039, 22 | 0.866 (0.81 to 0.91) | 0.863 | 0.14, 0.15 |
| Steamboat town co-op (6,866 ft) over the resort's mid-mountain (about 9,080 ft), new snow | 737, 6 | 0.544 (0.46 to 0.62) | 0.448 | 0.23, 0.28 |
| Observer east of town (7,165 ft) over mid-mountain | 549, 6 | 0.541 (0.51 to 0.57) | 0.522 | 0.27, 0.28 |
| Observer nearer the hill (7,475 ft) over mid-mountain | 48, 1 | 0.646 | 0.600 | 0.24, 0.28 |
| Observer nearer the hill (7,200 ft) over mid-mountain | 150, 2 | 0.739 | 0.531 | 0.15, 0.28 |
| Town co-op water over the Tower snow station's (10,620 ft, Buffalo Pass) | 2,136, 17 | 0.266 (0.25 to 0.29) | 0.323 | 0.32, 0.28 |

- **Alta:** the snow line says the map is a little flat; the water line says it is right. Snow lower down would settle more before it is measured, which would pull the snow line that way.
- **Steamboat:** the four new-snow lines share one resort report, so they count as one line, and water is the other. They lean opposite ways, and the two observers with six winters are 0.05 and 0.01 per 1,000 ft from the map's rate. **Not shown, but a lead:** all four observers got more than the map draws, so the lower hill may be drawn somewhat low. The water line also compares two places about 10 km apart, not only two heights.
- An unpublished first reading took the resort's mid-mountain report for the summit's and made that lead look much bigger; it is withdrawn.
- A second model (Sonnet 5.6) redid every number, and caught that a first draft called this "the maps hold up", which is more than it shows.

**Still open:** Winter Park, A-Basin and Copper. Every laser flight listed for the Fraser and Blue River valleys (Airborne Snow Observatories, 2021 to 2026, the report table at coloradosnow.org/aso-reports) was flown from mid-March on; the earliest over Winter Park are Mar 18 2026 and Mar 21 2024. They show a season's snow as wind and sun left it, so they could hint but not settle it. Their terms also allow personal use only, with no derived work or product without written permission.

## Colorado on the 15-day chart: do inches past the end of NBM say anything? (PLAN §66; Dec 27 2026)
**For Aybars: Steamboat, Copper, A-Basin and Snowmass (for Highlands) may show inches on the mornings after NBM ends; Winter Park may not.** Ten to fourteen mornings out they beat expecting the usual snow for the date by a little, most at Snowmass. Read them as a rough lean, not a reason to plan a day. Nothing is live: new inches wait for his yes.

**The readings (findings), as the rules set out** (rules and code reviewed before the one run, commits 80fd8d8 and ef9d6c0; the run was at 38ffc4b, which only made it load on Python 3.10). 829 runs of the European and American ensembles over six winters, 84 or 85 ten-day blocks a mountain. Brackets: 95%.

| Three-morning totals, first due 10 to 12 mornings out | Squared miss smaller than the usual's (windows) | One factor for all days | Reports over the top of the range (10% is right) | Word |
|---|---|---|---|---|
| The five together | **9% (4 to 15)** | | | "Better than the usual" |
| Snowmass | 20% (13 to 28), 2,378 | 0.98 (0.90 to 1.05), "Not settled" | 10%, "Holds" | **Show it** |
| Steamboat | 10% (2 to 18), 2,406 | 0.97 (0.89 to 1.05), "Not settled" | 10%, "Holds" | **Show it** |
| A-Basin | 7% (-1 to 15; low end of the 80% range 2%), 1,983 | 0.95 (0.85 to 1.05), "Not settled" | 8%, "Holds" | **Show it** |
| Copper | 5% (-2 to 12; 1%), 2,179 | 0.94 (0.86 to 1.03), "Not settled" | 9%, "Holds" | **Show it** |
| Winter Park | 5% (-3 to 11; -1%), 2,466 | 0.96 (0.88 to 1.04), "Not settled" | 11%, "Holds" | **Leave it out** |

- **The form: a number for each morning.** Single mornings 10 to 14, the five together, beat the usual by 5% (2 to 8).
- **Copper and Winter Park are the same result on either side of the line.** On invented reports a good mountain was missed about one time in five, and one only level with the usual was shown about one time in six. The word follows the rule; the difference between the two is not a finding.
- **Whether days 10 to 14 need a smaller factor isn't settled.** All five came out 2 to 6% under 1, and each range takes in 1.

**Beside it (descriptions, no reading)**
- **In inches, over three mornings:** Snowmass was missed by 4.1" on average against the usual's 4.8", Steamboat by 4.8" against 5.4", Copper 3.4" against 3.6", A-Basin 3.0" against 3.1", Winter Park 4.3" against 4.5".
- **Closer in there is far more to know:** first due 3 to 7 mornings out the five together did 41% better than the usual (35 to 47), Snowmass 58%.
- **The level swings from winter to winter.** With factors learned from other winters, mornings 10 to 14 came to 1.36 to 1.53 times what was reported in 2025-26, at all five, and 0.75 to 0.86 in 2023-24. Over all six it was 1.00 to 1.05.
- **The gauges, read first in water, had less of it:** 5% together (-1 to 11), Snowmass 12%, Steamboat 11%, and 0 to 2% at the other three. Their range held as well (10 or 11% over the top).
- **The four points around a mountain did no better than the chart's one cell** (within 2 points at all five).

**The factors a live number would use** (reported over forecast; European on its last three winters, American on six): Steamboat 1.32 and 2.02, Copper 1.53 and 1.55, A-Basin 1.20 and 1.36, Snowmass 1.45 and 1.23. Steamboat's European one fell each winter, 1.57, 1.33, 0.99.

**Tried on a real run, 00z 12/27.** NBM ends at January 6; January 7 to 10 come to about 1" a morning at all four (0.5" to 1.2"), 3" to 4" in all. That is about half of what they report on an average morning (1.2" to 2.0"), so it leans dry, which a row of 1"s doesn't say. The boxes read alike while the app's share of runs with snow (its five ensembles averaged, as it stood at 7:18 am MT) goes from 22 to 45%, so the test copy keeps that share behind the inches.

**What it changes.** Nothing yet. On his yes the four get those mornings in the app and Winter Park keeps the share of model runs, with a line on why.

**Limits.** 00z runs; day 15 not tested. The European ensemble changed in May 2026 and no winter here is on the new one. The European's factor is read on two winters and used on three. "The usual" comes from five winters, which flatters the chart a little. At Winter Park the app's American runs about 7% above the archive's; elsewhere within 4%. The windows of one storm repeat: ten-day blocks are redrawn whole. Rebuild: `research/colorado_chart.py` with `colorado-chart/` on `research-data` (`score.md` there has every number), under a minute; it needs the private reports.

## Colorado past the end of NBM in words, not inches (PLAN §67; Dec 27 2026)
**For Aybars: one of three words, "snowier than usual", "about usual" or "quieter than usual", may stand on the mornings after NBM ends, at all five Colorado mountains.** It is a lean, about as good one way as the other. It replaces the inches of the section above, which he questioned for good reason. Nothing is live: how the app reads waits for his yes.

**The readings (findings), as the rules set out** (rules and code reviewed on another model, revised at 24c6bfa, then read once at that commit). 711 runs of the European and American ensembles, Nov 24 to Mar 23 over six winters. What the resort reported on mornings 10 to 14, as a share of the usual for those dates; runs in brackets.

| | After "snowier" | After "about usual" | After "quieter" | Snowier over quieter, each winter's level taken out (95%) | Word |
|---|---|---|---|---|---|
| **The five together** | 152% (862) | 101% (1,481) | 52% (848) | **2.68 (2.10 to 3.41)** | "The words mean something", "Holds from winter to winter" |
| Steamboat | 141% (206) | 109% (321) | 47% (183) | 2.93 (2.19 to 3.89) | **Say it** |
| Copper | 165% (159) | 100% (288) | 53% (155) | 2.92 (2.16 to 3.94) | **Say it** |
| Snowmass (for Highlands) | 156% (207) | 103% (262) | 51% (208) | 2.88 (2.09 to 4.05) | **Say it** |
| A-Basin | 152% (113) | 89% (251) | 50% (132) | 2.74 (1.99 to 3.77) | **Say it** |
| Winter Park | 150% (177) | 99% (359) | 59% (170) | 2.12 (1.60 to 2.82) | **Say it** (a second try: see limits) |

- **How often it came true:** after "snowier" more than the usual fell 66% of the time, against 42% always. After "quieter" less than the usual fell 83% of the time, against 58% always. By mountain 60 to 72% and 79 to 88%. Over "always" that is 24 and 25 points: "quieter" comes true more often mostly because most stretches bring less than the average.
- **Winter by winter,** the five together: 1.71, 3.71, **1.12**, 2.95, 2.90, 3.19. In 2022-23, the snowiest of the six at Steamboat and Snowmass, the words hardly told snowy from quiet, and at Steamboat, Winter Park and Snowmass "snowier" stretches brought a little less than "quieter" ones.
- **2025-26, the winter that spoiled the inches, is one of the best for the words.**

**Why a whole winter's inches run high or low** (description, no reading). Aybars: "That overshoot seems significant and a thing we should look into figuring out."
- **Ten to fourteen mornings out the models lean toward an ordinary winter.** 2025-26 brought 64 to 77% of the six winters' average and the corrected inches came to 1.27 to 1.54 times what fell; 2023-24 brought 108 to 128% and they came to 0.70 to 0.81. Over all 30 mountain winters the level goes with how snowy the winter was (r -0.93 on logs). Much of that is built in, since what fell is in both; two and three mornings out it is -0.65. The reviewer's cleaner number: where one winter brought 10% more than another, the corrected forecasts ten to fourteen mornings out showed about 1% more, and two and three mornings out about 6% (slopes on logs, 0.12 and 0.58).
- **Close in, the same correction was near the mark last winter:** 0.94 to 1.12 two and three mornings out at four mountains. Steamboat was 1.28; in water at its gauge it was 1.07, and one gauge can't say why the two differ (at Snowmass it goes the other way, 1.12 and 1.32).
- **So a better factor would not mend it,** and nothing here says which kind of winter this one is.

**What the correction is worth** (description). "What use is a correction if it just creates (significant?) error in a new direction."
- As they come, the ensembles were low in 29 of 30 mountain winters, by a third in the middle one. Corrected, the winter's level was closer in 25 of 30. The five others are four of the five mountains in 2025-26, and A-Basin in 2021-22.
- On three mornings at a time, over the six winters, it made next to no difference to the average miss: 4.7" and 4.8" at Steamboat, 4.2" and 4.2" at Winter Park, 3.2" and 3.3" at Copper, 2.8" and 2.9" at A-Basin, 4.1" and 4.2" at Snowmass (as they come, then corrected; the six winters' plain average). In 2025-26 it made it worse at all five, by 0.3" to 0.9".

**Tried on a real run, 00z 12/27.** On January 7 to 10, the mornings past NBM, that run has 0.52 to 0.70 of the models' usual: "quieter than usual" at all five. The inches for the same mornings were a row of 1"s, which reads as steady snow. Over mornings 10 to 14, the span that was tested, Copper is just inside "about usual" (0.76). The European's level, checked on forecasts only: this fall (runs Nov 1 to Dec 23) its snow over the American's is 5% above the last three falls', the five together, so its usual stays as it is. Steamboat alone is 12% above on all mornings and 6% on mornings 10 to 14. *Said openly:* the rule's words "the five mountains together" were added after this check had been run and seen, and before any report was read; Steamboat alone would have crossed the line of 10%.

**What it changes.** Nothing yet. On his yes the redesign shows one box for the mornings past NBM at each Colorado mountain, the word over the share of model runs.

**Limits.** The same reports were read this morning for §66, so this is a second look, not a fresh proof, most of all at Winter Park, which missed there. It covers the stretch as a whole and says nothing on which morning or how many inches. A run a day apart holds the same storms: ten-day blocks are redrawn whole. 2020-21 has few reports at Copper. No past winter is on the European's May 2026 version. Rebuild: `far_words.py` with `colorado-chart/` on `research-data` (`words.md`, `words-gauges.md`), seconds; it needs the private reports.

## Which lifts open late on a storm day, and could we have said so? (PLAN §68; Dec 27 2026)

**For Aybars: at Snowbird, yes for the two that matter most.** With 6" or more on the morning report and wind over the GO-day page's line, Mineral Basin was still shut at 11 am on 39 of 47 mornings and Baldy on 20 of 24. Peruvian was late on 14 of 34 and the Tram on 7 of 35, so both were more often on time. Gadzoom, Gad 2 and Little Cloud nearly always ran (late on 5 of 36, 3 of 33 and 5 of 35). With neither, only 3% of Mineral Basin's days were late. **Once Mineral Basin was late, two times in three it wasn't open by 1 pm either (44 of 67).**
Two or three days ahead a storm can be called "may open late", no more. For Jackson, Copper, Winter Park and A-Basin a web search found no past record, so nothing here speaks for them.

Rules were fixed before any opening was set beside snow, wind or a forecast (30f23f8), those for the other lifts in the next commit, when two winters of their states had been seen. One correction after the first run: 57 dry days Collins' record doesn't list count as 0" (§68). Two mends came after the other lifts were first read: a flag whose unflagged days were never late had read "No use" and now counts as endless odds, which turned four words into "a maybe" (the Tram on wind and on either, Baldy and Little Cloud on either); and "still shut at 1 pm" now counts late days only. No count of late days moved. The "both" flag was added after the first run had shown Mineral Basin by snow and wind, so for that lift it isn't a fresh test; snow alone reads "likely" for it and for Baldy without it.

**Mineral Basin, read by hand (Jan 15 2018 to Mar 14 2020: 240 days, 67 late).** Late: not open by 11 am.

| Known at 4 am | Days | Late (90% range) | Other days late | Late days caught | Word |
|---|---|---|---|---|---|
| 6" or more on the report | 63 | 71% (61 to 81) | 12% | 67% | **Worth saying as likely** |
| Wind over the page's line | 153 | 39% (30 to 47) | 9% | 88% | **Worth saying as a maybe** |
| Either | 169 | 38% (31 to 46) | 3% | 97% | **Worth saying as a maybe** |

| Two or three days ahead (155 days, no 2019-20) | Days | Late | Others late | Caught | Word |
|---|---|---|---|---|---|
| Fifth with the most forecast snow | 32 | 53% (37 to 69) | 23% | 38% | **Worth saying as a maybe** |
| Fifth with the most forecast wind | 33 | 64% (50 to 76) | 20% | 47% | **Worth saying as a maybe** |
| Either | 57 | 56% (44 to 67) | 13% | 71% | **Worth saying as a maybe** |

*Beside it:* 6" or more and windy, 39 of 47 late; 6" or more in light wind, 6 of 16; under 6" and windy, 20 of 106; neither, 2 of 71. A late day had more snow than an open one 80% of the time and more wind 76%. Snow's gap shows in each winter, and with the days right after a late one left out. Not open by 1 pm: 43% after 6" or more, 10% otherwise.

**The other lifts (Nov 25 2018 to Mar 14 2020, days the posts said how each stood).**

| Lift | Late, all days | 6" or more and windy | All other days | Word, both together |
|---|---|---|---|---|
| Mineral Basin | 44 of 177 | **88%** of 32 (78 to 96) | 11% | **Worth saying as likely** |
| Baldy | 34 of 166 | **83%** of 24 (71 to 94) | 10% | **Worth saying as likely** |
| Peruvian | 22 of 190 | 41% of 34 (26 to 58) | 5% | **Worth saying as a maybe** |
| Tram | 15 of 209 | 20% of 35 (10 to 31) | 5% | **Worth saying as a maybe** |
| Little Cloud | 11 of 199 | 14% of 35 (6 to 23) | 4% | **Worth saying as a maybe** |
| Mid-Gad | 14 of 204 | 14% of 35 (6 to 25) | 5% | **No use** |
| Gadzoom, Gad 2 | 6 of 210, 4 of 195 | 5 of 36, 3 of 33 | 1 of 174, 1 of 162 | too few late days for a word |

- **The Tram was never late on a day under the wind line** (15 of 15), though only 12% of windy days were late: 7 of 35 with 6" or more, 8 of 88 with less. 6" alone was "No use".
- **Baldy's 24 leaves out eight such mornings when nothing was said of it at 11.** Counted as open, all of them, it is 20 of 32, still "likely".
- **The script that read these posts** agreed with the hand-read record on Mineral Basin at 11 am on 182 of 185 days.

**Alta: a floor only.** @AltaAlerts (since October 2019) posts mostly when something is late, so a quiet morning may have been on time, or the road may have been shut. From Nov 28 2024 to Apr 20 2025 and Dec 20 2025 to Apr 26 2026, on 47 mornings with 6" or more at Collins, it posted a weather delay on 11. Supreme was the last to open on 8 of them, and still shut at 11 am on at least 5 (Dec 28 and 29 2024, Mar 18 2025, Jan 5 and Feb 18 2026). The other lifts were mostly up by about 10:30, not on Jan 5 2026 (after noon).

**What it can't tell.** Wind from avalanche work: the posts often don't say. The later winters: from fall 2020 Snowbird posts mostly delays. Two winters and a half, from an older HRRR. The wind line is loose at Snowbird: 153 of 240 days were over it, so wind alone says little. Lifts at one resort share their storms. The forecast an evening ahead was not tested.

**What it changes.** One sentence in the updates for an open Alta/Snowbird trip (Aybars, Dec 27: "Yes, Snowbird only"; `pipeline/SCAN.md`, "Late lifts at Snowbird"). Within a day of it, 6" or more and wind over the line: Mineral Basin and Baldy likely not before 11, Peruvian and the Tram more likely on time than not, Gadzoom and Gad 2 nearly always. Two or three days out, or 6" in lighter wind (6 of 16 late): Mineral Basin may open late. Saying "may" for 6" in lighter wind a day ahead is Claude's reading, not on his card. The updates go by our own number, 6" on that one morning's report; the test two or three days ahead didn't. It took the snowiest fifth of a raw forecast's total over two mornings (from 7.1"), which ran low, so how often our own 6" at that range comes true isn't tested. Tried on Dec 21 to 23 2026 (12" at Alta on Wednesday's report): the 12z run the day before had Wednesday over the line, the 06z run that morning under it, so the likely sentence would have softened to "may" overnight. How the lifts did that morning isn't known: @SnowbirdAlerts' last post we found is from May 2025, and our own log starts that afternoon. Nothing new for Colorado or Jackson until our own hourly lift log (since Dec 23 2026) has enough storm mornings (`TODO.md`).

Data, how the posts were read, and both runs' output: `research-data`, `lift-holds/`. Script: `research/lift_holds.py`.

## Alta and Jackson ten to fourteen mornings out: the inches and the words (PLAN §69; Dec 27 2026)
**For Aybars: yes, the inches run off by whole winters at Alta, more than Colorado's did, and at Jackson last winter. But a word read as an amount is off in the same winters, and the inches come closer to what fell on average: clearly at Alta, only narrowly at Jackson. So I'd keep the inches and put the word over them.** Aybars took that the same day, for the new app (`DECISIONS.md`).

**The readings (findings), as the rules set out** (rules and code reviewed on another model, revised at b67cb67, then read once at that commit). 706 and 692 runs of the European and American ensembles, Nov 24 to Mar 23 over six winters, 73 ten-day blocks. The redesign's inches on report mornings 10 to 14, added up, with factors made without the winter read; what fell at the Collins stake and at Rendezvous Bowl's. Brackets: 95%.

| | 1. The inches, winters off by more than a quarter | 2. The words | 3. Which came closer to what fell, the inches or the word read as inches (squared miss) | What the rules lead to |
|---|---|---|---|---|
| **Alta** | "Run off by whole winters": 3 of 6 | "Hold" | "The inches hold up better": 15% smaller (10 to 21) | The inches stay, with the word over them |
| **Jackson** | "One winter off": 1 of 6 | "Hold" | "The inches hold up better": 7% smaller (1 to 12) | The same |

**1. Winter by winter,** over what fell on those mornings:

| | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|---|---|---|
| What fell, of the usual, Alta / Jackson | 82 / 116% | 70 / 73% | 202 / 142% | 123 / 103% | 110 / 118% | 58 / 71% |
| **Alta: the inches** | 1.09 | **1.26** | **0.67** | 0.89 | 0.84 | **1.68** |
| Alta: the word read as inches | 1.12 | **1.48** | **0.59** | 0.90 | 0.84 | **1.86** |
| Alta: the inches 2 and 3 mornings out | 1.01 | 1.23 | 0.95 | 1.04 | 0.91 | **1.31** |
| **Jackson: the inches** | 0.79 | 1.22 | 0.82 | 0.92 | 0.84 | **1.41** |
| Jackson: the word read as inches | 0.83 | **1.44** | 0.88 | 0.90 | 0.82 | **1.46** |
| Jackson: the inches 2 and 3 mornings out | **0.71** | 1.06 | 0.84 | 1.05 | 0.97 | 1.05 |

- **High in dry winters, low in snowy ones, right on average** (0.97 and 0.96 over all six): Colorado's pattern, and its cause. That far out the models lean toward an ordinary winter. Where one winter brought 10% more than another, the inches showed about 3% more at Alta and 2% at Jackson.
- **A word is off in the same winters, and at Jackson in one more.** "About usual" in a winter that brings 58% of the usual is wrong too: at Alta last winter "snowier than usual" stretches brought just the usual (102%) and "about usual" ones 57% of it.
- **Alta's last winter was partly high close in** (1.31 two and three mornings out), so there distance isn't the whole reason. Jackson's was only far out (1.05).
- *After the result:* with the factors the app uses today, which have learned from last winter, last winter comes to 1.48 at Alta and 1.27 at Jackson, and 2022-23 to 0.71 at Alta.

**2. The words hold, about as well as in Colorado or better.** What fell on the five mornings, as a share of the usual for those dates; runs in brackets.

| | After "snowier" | After "about usual" | After "quieter" | Snowier over quieter, each winter's level taken out | More than the usual fell after each / always |
|---|---|---|---|---|---|
| Alta | 171% (231) | 103% (244) | 45% (231) | 3.17 (2.29 to 4.52) | 68 / 43 / 17% / 43% |
| Jackson | 159% (213) | 104% (284) | 44% (195) | 3.64 (2.48 to 5.66) | 71 / 44 / 12% / 43% |

- **2022-23 is the weak winter again:** 1.40 at Alta and 0.91 at Jackson, where the seven runs of "quieter" were followed by a snowy stretch. The other winters run from 1.88 to 8.77.

**3. What the inches add.** Average miss on the five mornings' total, which averaged 17" at Alta and 14" at Jackson: expecting the usual 13.8" and 10.3", the word read as inches 12.1" and 8.9", the inches 10.9" and 8.6".
- **At Alta it is firm:** the squared miss was smaller than the word's in all six winters, if only just in 2023-24, and stays so with any winter left out. **At Jackson it is narrow:** smaller in four of six, and without 2021-22 or 2025-26 not shown. Run by run the inches were the closer of the two 60% of the time at Alta and 52% at Jackson.
- **Better is not good:** the five mornings came within a quarter of the inches 21% of the time at both places.

**Tried on a real run, 00z 12/27.** NBM ends at January 6. For January 7 to 10 the redesign has 1.7", 1.7", 2.0" and 2.4" at Alta and 1.2" to 1.6" a morning at Jackson. That looks like steady snow. Against the models' own usual those four mornings are at 0.68 and 0.52: "quieter than usual" at both. This is what the word adds.
- **Which mornings the word covers matters.** Over mornings 10 to 14, the span that was tested, Alta is at 0.83, "about usual", because January 6 has 4" and still has NBM; Jackson is at 0.55, "quieter". On past runs the two spans gave the same word 88% of the time at each place.
- *After the result:* the word for mornings 11 to 14 alone holds as well. What fell after it, "snowier" / "about usual" / "quieter": 170 / 103 / 45% of the usual at Alta, 153 / 104 / 48% at Jackson; snowier over quieter 3.21 (2.26 to 4.71) and 3.42 (2.33 to 5.24); above 1 in all six winters at both; the inches still came closer (12% and 7%).
- At Alta the two ensembles don't agree about those four mornings (0.92 European, 0.44 American), and the 00z runs of December 25 and 26 said "about usual" there. Jackson's went from "about usual" on the 25th to "quieter" on the 26th.

**What it changes.** Nothing yet. On his yes the redesign sets the word over Alta's and Jackson's inches past NBM, made from just the mornings it stands over. Colorado's card is a separate one: there are no inches there to keep.

**Limits.** These winters were read at both places at least five times before, so this is no fresh proof. Six winters are six counts, and invented forecasts as good as they say also put two or more winters off by a quarter 11 times in 60 at Alta. Alta and Jackson share storms. The American's Alta snow was lifted 1 to 6% past hour 240 for a fault in the saved files. The European changed in May 2026 and no winter here is on the new one; this fall its water against the American's is within 10% of the last three falls'. The European AI isn't in it. 00z runs. Not read: which single morning, or the odds of a big storm, which the 15-day chart gives. Whether Colorado's inches would beat its word on this measure isn't known. Rebuild: `far_utah_wyoming.py` on `research-data` (`our-start/far-inches-and-words.md` is the page), seconds, nothing private.

## More than one word in Colorado's box past the end of NBM (PLAN §70; Dec 27 2026)
**For Aybars: four details may stand beside the word, at all five mountains.** "Much quieter"; the odds of a 6" morning; a range of inches, from what the five mountains reported after the same word in past winters, scaled to this mountain's own usual; and whether the stretch leans early or late. He asked: "I like the box, and if we can get slightly more detailed, I'd be curious to see if that's possible". Nothing is live: how the app reads waits for his yes.

**The readings (findings), as the rules set out** (rules and code reviewed on another model, revised at df565cc, then read once at that commit). 3,191 stretches at five mountains, 73 ten-day blocks, Nov 24 to Mar 23 over six winters, mornings 10 to 14. Brackets: 95%.

| | What came | Word |
|---|---|---|
| **1. "Much quieter"** | 28% of the usual after it (286 stretches), 64% after a plain "quieter"; with each winter's level taken out the plain one brought 2.25 times as much (1.74 to 3.00) | "Worth a stronger word" |
| **2. The odds of a 6" morning** | After "snowier" 58%, after "about usual" 40%, after "quieter" 20%; any time 39%. Inside each winter 2.80 times as often after "snowier" as after "quieter" (2.05 to 3.84). Made from the other winters, the odds said missed by 8% less, squared, than always saying the any-time odds (4 to 12) | "Say the odds" |
| **3. The range** | It holds 57%: 53, 54 and 68% after the three words, "quieter" last; 23% over it, 19% under. It costs 11% less than the any-time range (6 to 15) | "Say the range" |
| **4. Early or late** | Early snow over late, each of its usual: 1.44 after "leans early" (643), 0.40 after "leans late" (658), 3.58 times (2.53 to 5.32) | "Say early or late" |

None is left out at any mountain, and on mornings 11 to 14, which the box covers when NBM ends on the 10th, all four point the same way with nearly the same numbers (2.31, 3.00, 9%, 3.21; the range holds 61%, and 77% after "quieter").

**Winter by winter, the five together**

| | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|---|---|---|
| Plain "quieter" over "much quieter" | 2.90 | 1.62 | no case | 1.26 | 1.47 | 4.29 |
| A 6" morning after "snowier" / "quieter" | 51 / 35% | 57 / 12% | 57 / 43% | 67 / 25% | 62 / 24% | 49 / 10% |
| Over the range / inside / under | 30 / 58 / 12% | 17 / 65 / 17% | 27 / 57 / 16% | 32 / 61 / 7% | 28 / 53 / 19% | 9 / 52 / 39% |
| Early or late | 2.39 | 8.91 | 1.99 | 4.77 | 2.47 | 5.38 |

- **A whole winter still leans, less than the inches did.** His worry was a correction that adds error in a new direction. In dry 2025-26 39% of stretches came in under the range and 9% over; in 2023-24 7 and 32%. The line was half on one side, and no winter crossed it.
- **2022-23 is the weak winter again:** "quieter" stretches had a 6" morning 43% of the time, against 57% after "snowier".
- **Early or late is the clearest of the four.** The early mornings did better than the late ones, each against its usual, 61% of the time after "leans early", 19% after "leans late", 42% always. It is said on four runs in ten.
- **Winter Park is the weakest on the 6" morning:** 1.65 times as often after "snowier", where the other four are 2.80 to 6.33. After "quieter" one came 31% of the time and the odds said 23%; at A-Basin it was 6 against 12%, at Steamboat 19 against 26%. On mornings 11 to 14: 25 against 19%, 7 against 9%, 13 against 21%.
- **After "quieter" the range starts at nothing.** At least a quarter of those stretches brought next to no snow, so its low end is 0" and it holds more than half.
- **"Much snowier"** (no reading, as six winters could not have shown it): 176% of the usual, against 135% after a plain "snowier", 1.22 times (1.07 to 1.38); at Copper 1.00. It stays out.
- The gauges, in water, had said the same: 1.77, 3.38, 9% and 2.91.

**Tried on a real run, 00z 12/27.** January 7 to 10 are "quieter than usual" at all five, none "much" (0.52 to 0.70), and none leans (0.07 to 0.33 toward the 7th and 8th; 0.4 is the line). The box then reads 0 to 7" at Steamboat, 0 to 6" at Winter Park, 0 to 4" at Copper and A-Basin, 0 to 5" for Highlands (Snowmass's reports), with a 6" morning 2, 2, 1, 1 and 2 times in 10, against 4, 4, 3, 2 and 4 any time. On the test copy a phone's box has the word and the inches; the odds and the lean are a tap away.

**What it changes.** Nothing yet. On his yes `pipeline/app_far.py` adds the four to its file from the numbers in `detail.md`, and the redesign draws them. One change from section 70's sentences: the odds are written "4 in 10" and not "1 in N", since 1 in 2 or 1 in 3 is well off for 43 and 38%, and the range's share is out of ten as well.

**Limits.** The third look at the same six winters of reports, so no fresh proof; it can't be had before this winter's are in. The five mountains share storms. The odds count one 6" morning and three alike. Snowmass stands in for Highlands. The range and the odds are the five mountains' together, scaled to each one's usual snow and usual odds, so they are not one mountain's own record. After "much quieter" the box shows the range and the odds of all "quieter" runs; both are likely high for it, and neither was measured. The European is new since May 2026. Rebuild: `far_detail.py` with `colorado-chart/` on `research-data` (`detail.md`, `detail-gauges.md`), seconds; it needs the private reports.

## Alta and Jackson ten to fourteen mornings out: early or late, and a word only one ensemble says (PLAN §71; Dec 27 2026)
**For Aybars: beside the word over a far stretch, the new app may say which end of it looks better, at Alta firmly and at Jackson narrowly.** It would say so on under half of the runs, and the end it names did better about 6 times in 10. These are winters we had read before, so this winter is the real proof. It is the part that bears on which days to ask off, the February SLC trip first. And a "snowier" or "quieter" that only one of the two ensembles says is still worth saying, so nothing changes there. Nothing is live: how the app reads waits for his yes.

**The readings (findings), as the rules set out** (rules and code reviewed on another model, revised at fa2d5c1, then read once at that commit). 706 and 692 runs, Nov 24 to Mar 23 over six winters, 73 ten-day blocks at each place, report mornings 10 to 14. Brackets: 95%.

| | Alta | Jackson |
|---|---|---|
| **1. Early or late:** early snow over late, each of its usual, after "leans early" over after "leans late" | **"Say early or late"**: 2.71 times (1.86 to 4.16) | **"Say early or late"**: 1.78 times (1.07 to 3.20) |
| After "leans early" / "leans late" (runs) | 1.34 (163) / 0.50 (154) | 1.27 (112) / 0.71 (109) |
| The early mornings did better, each against its usual: after "leans early" / "leans late" / always | 58 / 22 / 39% | 65 / 29 / 44% |
| Above 1 in | 6 of 6 winters | 5 of 6 (2022-23: 0.76) |
| **2. A word only one ensemble says:** snow after "snowier" over snow after "quieter", each winter's level taken out | **"Holds with one"**: 2.28 (1.48 to 3.76) | **"Holds with one"**: 2.95 (1.94 to 4.64) |
| What fell after them, of the usual (runs) | 143% (67) / 56% (50) | 157% (54) / 51% (40) |
| Beside: when both say it | 3.55 (2.46 to 5.25); 182 / 42% | 3.88 (2.46 to 6.68); 160 / 42% |

- **What a lean came to, in inches a morning, early then late:** Alta 5.9 and 4.4 after "leans early", 1.7 and 3.5 after "leans late"; Jackson 4.3 and 3.4, 1.7 and 2.3.
- **A lean is not a promise.** After "leans early" the early mornings did better 58% of the time at Alta and 65% at Jackson. It is said on about 45% of runs at Alta and 32% at Jackson.
- **Jackson's is thin** *(looked at after the result)*: with 2021-22, 2024-25 or 2025-26 left out its range reaches 1. Alta's stays above 1.6 with any winter left out.
- **On mornings 11 to 14,** what is left when NBM ends on the 10th, both point the same way: 2.56 (1.80 to 3.96) at Alta, 1.99 (1.25 to 3.60) at Jackson. One ensemble's word: 2.11 and 2.41.
- **The word came to more when both ensembles said it,** as it would even with forecasts as good as they say. Whether that gap is real was not tested; the question was only whether one is enough. At Alta one ensemble's word can pass without skill about 1 time in 12.

**Tried on a real run, 00z 12/27.** For January 7 to 10 neither place leans: 0.10 toward the late end at Alta and 0.12 toward the early end at Jackson, where 0.4 is the line. So the page would say nothing more. Alta's "quieter" there comes from the American alone (0.44, the European 0.92), and by reading 2 it stands; on those four mornings a "quieter" from one ensemble was a milder one (70% of the usual fell, 38% when both said it).

**What it changes.** Nothing yet. On his yes `pipeline/app_far.py` works out the lean for Alta and Jackson as it does for Colorado (`far_usual.json` gains their mornings 12 and 13), and the new app says it beside the word.

**Limits.** At least the seventh look at these winters' reports, so no fresh proof; that comes with this winter's (`TODO.md`, Apr 30). Four readings at once: a lean that means nothing gets through 0 to 4 times in 60. Alta and Jackson share storms. The European is new since May 2026. 00z runs. It says which end does better against its own usual, not which morning. Rebuild: `far_lean.py` on `research-data` (`our-start/far-lean.md` is the page), seconds, nothing private.

## Which 24 hours do Winter Park's, Snowmass's and Highlands' morning numbers cover?
(Dec 27 2026, rules `research/PLAN.md` §74, code `research/report_hours.py`; Aybars: "look back in time and make some educated guesses". Gauges and reports only, no forecast read.)

**Winter Park counted the whole 24 hours, daytime snow included, over six winters (2020-21 to 2025-26). Snowmass and Highlands probably did too, on weaker evidence.** The other reading was only what fell since the stake is cleared at 4 pm.

| | share of daytime snow counted (1 = 24 h, 0 = since 4 pm) | same with the gauges' snow pillows | mornings after snow by day only: average report, 3"+ |
|---|---|---|---|
| Winter Park | 0.86 [0.66, 1.26] | 0.84 [0.52, 1.12] | 3.8", 6 of 9 |
| Snowmass | 0.81 [0.51, 1.40] | 1.30 [0.72, 2.10] | 6.3", 21 of 23 |
| Highlands | 0.81 [0.56, 1.37] | 1.29 [0.69, 2.13] | 4.8", 13 of 20 |

- **The method was tried first on five resorts whose hours are stated** (Copper, A-Basin, Steamboat, Alta, Jackson): right at all five, and it told a made-up "since 4 pm" report from the real one at all five. That made-up report is cut with the same gauges, so it is an easy test; the reviewer's harder one, cut with a gauge left out of the fit, still told them apart (night only 0.04 to 0.27, 24 hours 0.67 to 1.27).
- **When the day ends.** Winter Park near 5 am [4, 6]. Snowmass and Highlands can't be placed from gauges 20 to 31 km away [midnight, 7]. Two snow boards on the resort's own station page (`obs`, `aspen/`) were
  wiped between 6 and 7 am after each snowfall of Dec 16 to 26 2026, not at 4 pm, and the page prints a 24 h total at 6 am. Nothing shows that the morning report comes from those boards, so 6 am is a guess. In 2003 the resort told the Aspen Times its number ran from about 8 am the day before.
- **Winter Park beside a dated reading of the same stake.** OpenSnow's forecaster posts it for 24 and 12 hours to 5 am. Where the two differ the report followed the 24: Nov 29 2026 (7" and 4", reported 6"), Dec 7 (2" and 0"; the report, in the private file, was not 0).
- **Why Snowmass and Highlands are weaker.** Their result leans on one cleaning step, "highest so far": without it the share is 0.43 and 0.33, but then the method also fails at four of the five known resorts, so that version says nothing either
  way. For it: the snow pillows, which need no such step to show it (the report follows their 24 h better than their night, 0.62 against 0.49 and 0.63 against 0.53; reviewer's count), and the resort's boards on the three snowy mornings of Dec 22 to 24 2026,
  where the report at Snowmass (7", 1", 1") was nearer the boards' 24 hours (6.1 to 7.9", 0.9 to 1.3", 0.8 to 1.0") than their snow since 4 pm (5.6 to 6.5", 0.5", 0.1 to 0.3").
- **What this can't say.** Winter Park has cleared its stake at 4 pm only since Dec 15 2026. Since then two mornings tell the two readings apart and they split: Dec 23 fits 24 hours (2" and 1", reported 3"), Dec 25 fits since 4 pm (1" and 0", reported 0"),
  each within an inch. Before that it was cleared about noon (from Nov 13 2026, a search copy of the resort's page; OpenSnow's label), and on Nov 29 and Dec 7 a 24 h number came out all the same, so 24 hours stays the better guess; when it was cleared in past winters isn't recorded. A snowy day that stops by 4 pm would settle it.
- *How sure:* the pillow column (the script with `WTEQ` for `PREC`), the last column and the drop-one-winter runs (0.66 to 0.99 everywhere, not in the script) were added after the main result. Snowmass's interval only just clears the 0.5 line in the main run. Single winters swing from -0.1 to 1.6: too few snowy days to read one alone.

**Proposal (needs Aybars's yes, since on Dec 17 2026 he kept resorts with no stated time to a description):** use 5 am at Winter Park, and more loosely 6 am at Snowmass, as inferred hours, so HRRR, RRFS and Utah's charts can be set beside their reports in `latest/side-by-side.md`,
marked as inferred and kept out of every test already fixed (`research/PLAN.md` §11 among them). *Answered Dec 27 2026: "Only Winter Park"* (`pipeline/side_by_side.py`, "INFERRED HOURS").

## Which other kinds of storm does our number miss the same way at Alta and Jackson? (PLAN §78; Dec 28 2026)

**For Aybars: no new pattern is worth a fix, at either place.** Six other kinds of storm were looked at over 21 winters: wind direction, wind speed, time of winter, size, how bunched the snow is, and how far apart the ensemble's members are. Two came out as a miss of their own, too small or too unsteady to use: mending either gained nothing.
**The one that matters is the one we knew, temperature, and it is strong at both.** For each inch we say, mild storms bring about three quarters of what cold ones do at Alta and about seven tenths at Jackson, on the older winters and on the recent six alike.
**Jackson's number isn't clearly too low.** It adds up to 0.82 of what fell, but a number that half the reports beat would add up to 0.89 there, because a few huge storms carry the sum. The gap between the two could just be luck.
**What changes: nothing in a forecast.**

Totals of 2 mornings, first due 4 to 6 days out (4 and 5 at Jackson), where our number is 6"+. *Recent:* 2020-21 to 2025-26, our real computed number. *Older:* 2004-05 to 2018-19, five members of the American ensemble brought to our number's level, a stand-in. Alta 1,237 older totals (291 storms) and 477 recent (105); Jackson 682 (240) and 241 (83). Rules and code were reviewed three times and fixed before the one run (67981d9).

**Snow for each inch we said, the last kind over the first** (1.00: no pattern). In brackets 95%, whole winters redrawn. Temperature is taken out of the other six first.

| | Alta: older winters | Recent six | Reading | Jackson: older | Recent | Reading |
|---|---|---|---|---|---|---|
| *Known:* **mild against cold** | **0.75 (0.65 to 0.88)** | **0.78** | A miss of its own | **0.72 (0.63 to 0.80)** | **0.65** | A miss of its own |
| Northerly wind against southerly | 0.91 (0.78 to 1.06) | 1.08 | Not shown | 0.99 (0.88 to 1.10) | 1.06 | Not shown |
| Strong wind against light | 1.09 (0.96 to 1.24) | 0.84 | Not shown | 1.04 (0.89 to 1.24) | 1.08 | Not shown |
| From March 1 against before January | 1.15 (1.02 to 1.29) | 1.22 | **A miss of its own** | 1.07 (0.82 to 1.34) | 1.02 | Not shown |
| Big against small | 0.81 (0.73 to 0.90) | 1.02 | Not shown | 0.88 (0.79 to 0.99) | 0.92 | **A miss of its own** |
| In one burst against spread out | 0.99 (0.93 to 1.06) | 0.81 | Not shown | 1.03 (0.90 to 1.18) | 0.91 | Not shown |
| Members far apart against agreeing | 0.87 (0.76 to 1.00) | 0.98 | Not shown | 0.99 (0.86 to 1.12) | 1.06 | Not shown |

- **Both finds: "Real, too little to use".** *Late winter at Alta* wants 1.15 times our number, but on its own that makes the miss 9% larger on the older winters and half a percent larger on the recent six. *Big storms at Jackson* want 0.95, which gains 0.1%; on our number as it is, 2.6% on the older winters and minus 2.8% on the recent six. With nothing there at all, at least one find among the twelve looks came up in about 1 try in 4, so either could be luck. *Late winter at Alta* shows only once temperature is taken out (1.03 on the older winters before that).
- **Temperature shows most in the reports above our number** (half is right). Jackson: 57% of cold storms on the older winters and 66% on the recent six, 30% and 42% of mild ones. Alta: 45% and 54%, 31% and 35%. So a cold Jackson storm more often beats our number than not, and a mild one at either place more often falls short.
- **Big storms at Alta** came in short on the older winters (0.81), not on the recent six (1.02), where the number is really ours. That is the stand-in or those winters. Which of the two can't be told, and it isn't shown for our number now.
- **What it could see:** a kind of storm that brings a quarter less than we say was found 8 to 9 times in 10 for size, bunching and members apart, 5 to 8 in 10 for wind and time of winter. A miss of 15% was found 3 or 4 times in 10, one of 20% 5 or 6. So a miss of 15 to 20% could well still be there, in any of them. "Not shown" isn't "no pattern".

**How our number sits.** "Not settled" at Alta: 40% of reports above it on the older winters (34 to 45), 48% on the recent six. "Centered" at Jackson: 46% (41 to 53) and 54% (47 to 60). On §51's own totals:

| Recent six | Forecast over what fell | With half of the reports above | Apart |
|---|---|---|---|
| Alta | 0.96 | 0.90 | -0.05 (-0.22 to +0.05) |
| Jackson | 0.82 | 0.89 | +0.07 (-0.00 to +0.16) |

- **At Jackson that is close to the edge.** 55% of reports beat our number (50 to 61), and the range of the gap just touches 0. The number that would center it is about a tenth higher, and it would shrink the average miss by half a percent. The April 30 grade already tries just that, a tenth more with a lean on temperature (`TODO.md`), on storms nobody has read.

**Limits.** The older winters rest on the stand-in, 30% apart from our number at Alta and 18% at Jackson. All of these winters had been read before for near relatives. Whole-winter ranges on six winters are too narrow. Only the end groups are tested, one feature at a time. The computed number only: what NBM, the experts and judgment add isn't graded here. *Beside it, no reading:* with §75's mend in, Alta's table reads the same, with mild over cold at 0.77 and 0.81.

Page: `research-data`, `our-start/miss-patterns.md`. Scripts: `research/miss_patterns.py`, `pipeline/test_miss_patterns.py`.

## Does a forecaster's read of the weather setup say when our number will be beaten?
(Dec 28 2026, rules `research/PLAN.md` §77, code `research/setup_lean.py`, page `past-storms/setup-lean.md` on `research-data`. Aybars, Dec 27: "review the broader synoptics and factor that in as like a heuristic and informational expert layer".)

**Not shown, at Alta or at Jackson.** Three textbook reasons to expect more than the models say (many hours of deep, moist wind into the mountain, air that rises freely, the jet well to the south) were added up over 21 winters of storms 4 to 6 mornings out (4 and 5 at Jackson) where our number was 6" or more. A storm "leans up" when at least two more of them speak for it than against, "leans down" the other way round; seven in ten do neither. It couldn't be shown that storms leaning up brought more for each inch we said than storms leaning down.

| Snow for each inch we said, storms leaning up over storms leaning down (95% range) | 15 older winters (the stand-in's number) | the recent six (ours) |
|---|---|---|
| Alta | 1.02 (0.82 to 1.25) | 1.10 |
| Jackson | 1.00 (0.79 to 1.31) | 0.99 |

1.00 is "tells nothing". Temperature's own lean is taken out; with it in, 1.07 and 1.15 at Alta, 1.09 and 1.06 at Jackson. Storms with a lean, older winters: 103 down and 103 up at Alta, 83 and 74 at Jackson.

- **What it rules out and what it can't.** Storms leaning up don't bring half again as much as those leaning down: the test finds a lean that big 8 times in 10, and the ranges end at 1.25 and 1.31. A lean of up to a quarter or so either way could hide in here.
- **None of the three showed anything alone** (older winters, every range includes 1; no reading): hours of moist wind 1.00 at Alta and 0.96 at Jackson, freely rising air 1.05 and 1.04, side of the jet 0.97 and 1.06. The recent six at Jackson went 1.30 for the hours and 0.75 for the jet, the opposite of each other, on 83 storms in all.
- **The likely reason** (a guess): the models have the jet, the moisture and the stability in them, and the inches already carry it. Our number gives storms leaning up 1.08 times (Alta) and 1.14 times (Jackson) as much, against those leaning down, as the American model's water alone does.
- **What the setup is still good for** isn't asked here: how the storm skis (cold and calm, §34), which mountain the wind favors, what the forecast hangs on, how sure to be.
- **Beside the Teton card** "Orographic forcing vs warm-front waves" (`playbook/model-trust.md`; lean high on wind into the range with the jet over or south): it was written from ten cycles against the forecasts of the day, not our number. This is the first look at our number, and it shows no reason in the setup to go further above it. (At Jackson the recent six brought 1.10, 1.25 and 1.17 in the three groups; that is about what a number with half the reports above it shows, since a few huge storms carry the sum, §78.) The jet check is narrower than the card (a jet right overhead votes down) and warm-front waves weren't picked out, so the card isn't refuted. Its wording is a question for Aybars (`IMPROVE.md`).

**What follows (§77's words for "Not shown"):** an update may explain the setup and how it will ski, but takes neither the over nor the under because of these three. The number doesn't move. §77 also has this winter's leans logged and graded after Apr 30: nothing logs them yet, and how is put to Aybars.

*How sure:* one run, after two reviews on another model. The first found a step that could have shown a lean that wasn't there at Alta; it was fixed before any report was opened. The first try at the run stopped before printing or writing anything (its output path was taken); the second, on the same code, is this one. The fields are the average of five members of one American ensemble, read days ahead; a person looking at every model the night before might see more, and that isn't tested here.

## Does our snow number miss in a steady way at the Colorado resorts? (PLAN §76; Dec 28 2026)

**For Aybars: yes. The clearest is wind from the east side, and it has a simple fix.** The others are worth knowing, and worth less in inches: mending everything found makes the typical miss only about 3 to 5% smaller, because most of a miss is still the storm itself.
1. **Wind from the east side: at Winter Park, two to eight mornings out, a number brings less than half of what the same number brings on other days (0.39 and 0.48).** Counting half of the ensembles' number, three to eight mornings out, where the American ensemble's average wind is east, would have cut the miss on those mornings by more than half, in every winter tried, and kept 5 of 6 right 6"+ calls. Three to eight mornings out Copper and Highlands show it too (0.53, 0.60) and A-Basin likely does (0.55); two to four out those three are too few to read or not shown. NBM, the American and the European all do it, and so did 15 older winters, by less (0.66 and 0.78 at Winter Park). It is about one snowy forecast in 13.
2. **Steamboat by temperature, the same miss as at Alta and Jackson.** For each inch we say, its mild storms bring about six tenths of what its cold ones do: every winter, every model, one to eight mornings out. In January and February alone it is weaker, 0.83, 0.74 and 0.75 (A, B, C), so part of it may be the time of winter.
3. **The windiest storms at Winter Park and A-Basin bring a quarter to two fifths more** than the same number brings on calmer days. At Winter Park, from two mornings out, it holds in the older winters; at A-Basin it is a Lead: likely, not sure.
4. **How the number sits.** A-Basin's is too high from one morning out to eight. NBM ran far too low at Snowmass and Highlands: two to four mornings out it said 6"+ on 33 forecasts at Snowmass, and 6"+ came on 173. That was the old NBM.

**What isn't there:** no rule for southwest or northwest storms in general. **What changes now: nothing.** What could is at the end.

Three stretches: **A** the next morning (NBM's 12z, averaged with HRRR's at Steamboat, Copper and A-Basin; winters 2022-23 to 2025-26), **B** two to four mornings out (NBM's 06z, the same winters), **C** three to eight (the middle of the European and American averages at Utah's snow ratio and level; winters 2020-21 to 2025-26). Reports are the resorts' own.

**The kinds of storm.** What fell for each inch said, over the same resort's other mornings of that size and winter (1.00: no difference; 95%, ten-day blocks redrawn). **Bold:** a Steady miss; with nothing there a page holds one 1 time in 12 (A) to 25 (B). *Slanted:* a Lead; a page of nothing holds about two.

| | A: next morning | B: 2 to 4 out | C: 3 to 8 out | 15 older winters, water (B's days; C's) |
|---|---|---|---|---|
| East side, all together | 0.73 (0.45 to 0.99) | **0.57 (0.40 to 0.71)** | **0.61 (0.50 to 0.75)** | 0.56; 0.68 |
| at Winter Park | too few | **0.39 (0.21 to 0.57)** | **0.48 (0.36 to 0.62)** | 0.66; 0.78 |
| at Copper | too few | too few | **0.53 (0.40 to 0.69)** | 0.62; 0.71 |
| at A-Basin | too few | 0.69 (0.38 to 1.00) | *0.55 (0.38 to 0.78)* | no gauge |
| at Highlands; Snowmass | too few | too few | **0.60**; *0.75* | no gauge |
| Mild beside cold, Steamboat | **0.66 (0.55 to 0.78)** | *0.58 (0.45 to 0.75)*† | **0.62 (0.51 to 0.76)** | 0.73; 0.76 |
| Mild beside cold, all together | **0.82 (0.72 to 0.92)** | 0.84 (0.71 to 1.00) | **0.86 (0.75 to 1.00)** | 0.77; 0.73 |
| Coldest third, Steamboat | **1.39 (1.24 to 1.59)** | *1.37 (1.17 to 1.65)* | *1.32 (1.15 to 1.50)* | 1.23; 1.23 |
| Mildest third, Steamboat | *0.78 (0.65 to 0.91)* | **0.67 (0.52 to 0.83)** | **0.69 (0.58 to 0.82)** | 0.82; 0.76 |
| Windiest third, A-Basin | *1.23 (1.02 to 1.44)* | *1.32 (1.05 to 1.63)* | *1.41 (1.18 to 1.67)* | no gauge |
| Windiest third, Winter Park | 1.13 (0.89 to 1.34) | *1.34 (1.11 to 1.59)* | *1.31 (1.14 to 1.49)* | 1.58; 1.33 |
| Northwest side, Steamboat | **1.30 (1.10 to 1.54)** | *1.43 (1.19 to 1.72)* | 1.14 (1.02 to 1.29) | 0.99; 0.91 |

† A Lead by rule, since all together don't show it there. By the rules a Lead that holds in the older winters counts as a Steady miss: the coldest and mildest thirds at Steamboat, the windiest at Winter Park, and, the next morning only, the mildest third at Winter Park (0.76) and at all together (0.84).

- **East side:** the wind at about 10,000 feet over Steamboat comes from anywhere on the eastern half, from north round to south (350 to 180 degrees), on the average of the report's 24 hours, in the forecast. The models put too much *water* on the ski side then (gauges 0.60); the snow ratio is right (0.98). The European less than the American (0.69 and 0.59). It is the "upslope" of `playbook/sites/colorado-local.md`: the plains side gets the storm, the ski side what spills over.
- **Steamboat's temperature** is two things: mild storms bring less water than said (gauges 0.79), cold ones fluffier snow than Utah's ratio gives (1.32). Cold and northwest wind go together there. With northwest held fixed, cold still brings 1.3 times as much three to eight mornings out, and northwest with cold held fixed nothing sure (1.05); closer in both show (a helper's own figures).
- **The other resorts, mild beside cold (A, B, C):** Snowmass leans the same way (0.76, 0.81, 0.83), Winter Park less (0.79, 0.88, 0.90), Copper and Highlands hardly, A-Basin if anything the other way (1.02, 1.33, 1.16).
- **Told, not used:** Steamboat's windiest storms bring less than said (0.81, 0.79), but the older winters' gauges say the reverse (1.44). In C spring runs high (0.81; Steamboat 0.67) and November and December low at Winter Park (1.40): Leads that nothing older can check.

**How the number sits.** Share of reports above it, half is right; from 2" said in A and B, 3" in C.

| | A | B | C | The same in models that haven't changed since? |
|---|---|---|---|---|
| Steamboat | **32%, runs high** | 39%, not settled | 46%, about right | HRRR yes, less so (42%) |
| Winter Park | 64%, not settled | 48%, about right | 44%, not settled | – |
| Copper | 52%, about right | 51%, about right | 43%, not settled | – |
| A-Basin | **37%, runs high** | **38%, runs high** | **34%, runs high** | Yes |
| Snowmass | **67%, runs low** | **69%, runs low** | 45%, not settled | A: HRRR yes (67%). B: no |
| Highlands | **72%, runs low** | **73%, runs low** | **40%, runs high** | A: HRRR a little (57%). B: no |

- **Steamboat's report is measured at mid-mountain and we forecast the summit,** so its "runs high" says nothing about the summit.
- **When we say 6"+ for a single morning it is too much,** all resorts together (36% of reports above in A, 37% in B), and we say it too seldom (A: said 249, came 373, both 176). A number that is right half the time does both.
- **NBM changed in May 2026, and its level here seems to have moved.** Beside the American ensemble, which hasn't changed, this fall's NBM two to four mornings out says more at Snowmass than in 98% of past 16-day stretches (0.75 of the American; middle 0.47) and less at the other four than in about 90% (Steamboat 0.77; middle 1.10). 13 runs, no report read: it could be this December's weather. Two to four mornings out only; the next morning's NBM and Highlands' own point weren't looked at. Past stretches are from whole winters, this one is November and December. It is reason enough not to put a *level* made on the old version on the new one.

**What mending would have done** on the same past mornings, each winter's factors made from the others (`colorado_regrade.py`; designed after the read, with setups picked on these winters, so it flatters).

| | Average miss | 6"+ mornings, share right | Worth knowing |
|---|---|---|---|
| A | 2.18 to 2.06", -5% (-9 to -1), Better | 39 to 45% | Nearly all of it is one factor a resort, not the setups. Steamboat -16%, A-Basin -6%; Copper 5% *worse* |
| B | 2.45 to 2.39", -3% (-5 to 0), no clear difference | 25 to 34% | Snowmass's and Highlands' 6"+ mornings, 12 to 35 and 38% right: the old NBM |
| C, totals | 3.57 to 3.48", -3% (-4 to -1), Better | 50 to 51% | A-Basin -11%, but its 12"+ calls get worse (12 to 6% right) |

**What could change, for Aybars to say.** The first moves a number; the rest are words.
- **East side at Winter Park, three to eight mornings out: count half of the ensembles' number where the ensemble's average wind is east.** (`one-run-or-average.md`.)

| Winter Park, C | Average miss, full and half | Winters nearer | 6"+ said / came / both, full; half | Share right at 6"+ | Forecasts |
|---|---|---|---|---|---|
| **The average wind east: the cut** | 3.49, 1.59", -55% (-60 to -51) | 6 of 6 | 31 / 6 / 6; 6 / 6 / 5 | 19 to 71% | 86 |
| East in the control run, not in the average: no cut, lean low | 2.67, 1.83", -31% (-47 to -10) | 5 of 6; 2023-24 +26% | 24 / 15 / 8; 3 / 15 / 3 | 26 to 20% | 125 |
| East in the control run, as first tested | 3.03, 1.78", -41% (-51 to -28) | 6 of 6 | 50 / 21 / 14; 9 / 21 / 8 | 25 to 36% | 198 |

  **How it came to this wind:** the slices sort days by one of the 31 runs, the control. Its wind changes sides from run to run, so the average wind of all 31 was read for the same past mornings, with a rule written first (`research/PLAN.md` section 76, part 5): half has to miss by less there, whole range and most winters. Every kind passed. But where the control run is east and the average isn't, half keeps 3 of 8 right 6"+ calls and the share right falls, which is what turned down Steamboat's cut, and the rule had left that out. So the third review's word stands: the cut follows the average, and the control run by itself is a named reason to lean low (0.56 of the number fell, against 0.37).
  **Its price, said plainly:** 24 of 25 false 6"+ calls go, and 1 of 6 right ones. More than the full number fell on 2% of these mornings, more than half of it on 28%. A choice among four kinds, made after seeing them, flatters a little; the average alone being east rests on 13 forecasts.
  **Why half and not six tenths:** the older winters say less snow, not half, so the last review asked for 0.6 beside it, with the rule written first: 0.6, unless 0.5 misses by less with the whole range on that side in both stretches. It does: 11% less in B (2 to 22) and 8% in C (2 to 14). That was to be expected: the factors fitted on these mornings, 0.50 and 0.48, were already printed. It was scored on the control run's 55 and 198 forecasts, not on the cut's own 86. The older winters are sorted by the control run too: they back the miss itself, not the average wind as the way to pick mornings.
  **Two to four mornings out the half doesn't go on NBM.** It was measured on NBM at Berthoud Pass, and since December 22 the updates read NBM at the resort. The reviewer set the two points side by side (next-morning runs, the only ones saved at both): on east-side mornings the resort's says 0.73 of the pass's (0.57 to 0.84; 26 mornings in 17 spells), against 0.87 on others. Half of the old number is then about two thirds of today's (0.60 to 0.88), and this fall's new NBM may have moved again. So: a named reason to lean low, and no factor before April 30.
  **The storms behind it:** 37 mornings in 24 spells, six winters. Under half of the number fell in 17 spells, half to all of it in 7, more in none. The biggest numbers: March 13 to 15 2021, March 14 to 18 2024 and April 4 to 7 2025.
  **On this fall's forecasts** (`colorado_wind.py now`; 00z runs, no report read): of 105 numbers of 1"+ at Winter Park the average wind was east on 8, all for the storm of December 3 to 7, and the control run's but not the average on 9 more. For January 3 and 4 the control run is east in six of the seven runs from 12z December 26 to 00z December 28 (NOAA's files, looked up by hand), the average in none: no cut, a reason to lean low. An earlier working-out here said no number this winter had an east side; it had read only runs since December 11, and only the average.
  **The point:** the average is read at the nearest grid point, 40.5 N 106.5 W, which is also the live one; the control run is weighed from the four around the summit. Done that way too, the kinds count 69, 129 and 9 instead of 73, 125 and 13 (the reviewer's working).
- **East side at Copper, A-Basin and Highlands, three to eight mornings out: a named reason to lean low, no factor.** The first proposal cut them too. The same mornings, cut:

| | Section 76's word | Average miss | Right 6"+ calls | A winter made worse |
|---|---|---|---|---|
| Copper at half, B; C | too few to read; Steady miss | -32% (-65 to +15); -34% (-43 to -20) | 2 to 0; 4 to 1 | none; 2021-22, +32% |
| A-Basin at half, B; C | Not shown; Lead | -20% (-65 to +28); -43% (-54 to -26) | 5 to 1; 7 to 3 | 2023-24, +24%; none |
| Highlands at six tenths, C | Steady miss, no old gauge | -23% (-34 to -7) | 12 to 2 | 2025-26, +39% |

  The average miss gets smaller everywhere, but they lose most of the few big mornings that were called right, and that is what turned down Steamboat's cut (next line).
- **Steamboat's temperature: say it, don't multiply.** The rules allow a cut for mild storms in C. A quarter off makes the miss 9% smaller (every winter nearer), but the right 6"+ calls there fall from 50 to 14 of 156. The number would look better and warn less, which is the wrong trade for a chase. Told in words instead, sorted the way an update can read it, by the temperature at the storm's wettest hours (`regrade.md`, from 2" said; B, C): at -5 °C or milder the report was above the number 32 and 34% of the time and under half of it 43 and 49%, at -9 °C or colder above it 45 and 53% and half again as much or more 29 and 31%; fell over said 0.70 and 0.77 beside 1.05 and 1.16, the mild below the cold in every winter. In A the mild are below the cold too (0.74 beside 0.98), but no worse than the ones between (0.70), so nothing is said for the next morning. So a named reason, with the number, the range and the call as they are: mild storm, past ones fell short; cold storm, a better chance of a big one, not a higher most likely (the factor that misses least on cold storms is 0.88, 0.86 and 1.08).
- **The windiest storms at Winter Park: a better chance of a big one,** not a higher most likely: the inches add up to more than we said, but the factor that misses least is 1.14 in B and 0.88 in C, and it made the miss no smaller. Never a multiplier.
- **Allowed by the rules, and I advise against for now:** the level at A-Basin (0.74, 0.74 and 0.62; it halves the few right 12"+ calls), at Steamboat, Snowmass and Highlands and Winter Park's 3 to 5" the next morning (made with the old NBM; HRRR shows Snowmass's as well, the other two less), Steamboat's 6"+ and its coldest third in B (the same), Winter Park's 12"+ and Highlands' 3 to 5" in C (one size each, and small gains but for the first, 17% and not clear of 0), and Alta's pattern as one factor for all of Colorado (it is mostly Steamboat's). April's check on the new NBM's own rows settles the NBM ones.

**How sure.** The rules, code and a trial on invented reports were reviewed three times before the read. Then two helpers worked out the two halves again with their own code, without seeing these numbers: every level and the direction of every slice stands. They found five slips (A-Basin's temperature read by Copper, the day's hours averaged unevenly, and three smaller), which were mended and the pages made again; both readings are on `research-data`. That moved some words by a step, after the read: northwest wind at Steamboat, its coldest third in B and C and strong wind on the Divide went down one; the east side in B went up two at all of them together (its 2025-26 went from 1.04 to 0.70) while Copper's own there fell under the count needed; and Copper's southwest storms fell out. The east side and Steamboat's temperature held in both. **A last review** on another model (Dec 27, late evening MT) matched the tables, worked the older winters and the gauge water out again and found no error in the code. It cut the proposal from four resorts to Winter Park (`check-acd6aa2.md`); a second round took NBM out of it, and a third left it to the average wind.
**Limits.** Six winters at most, and a miss under about 15% can't be seen: "not shown" isn't "not there". One at a single resort is missed as often as found. Weather is sorted by one coarse model with Steamboat's wind for all. Highlands is read against Snowmass's number in B and C, so those two aren't two proofs. "All together" in A rests on how a thin winter's level is held toward 1 (0.82 as coded; a helper got 0.90 and 0.82 two other ways); Steamboat's doesn't. The computed number only, not what experts and judgment add; Utah's RRFS, part of today's next-morning start, has too few past storms here.
**A slip in the paperwork.** The commit just before the read (737c34d) cut most of `research/PLAN.md` by accident. It was put back from the commit before. Four passages of §76 went in only then, after the read: "Alta's pattern" checked as itself, a line of the weak spots, the "What it can see" table (its numbers were made before the read) and part 5. The code that holds the first was committed before the read; part 5 never claimed to be.

Pages: `research-data`, `colorado-misses/`. Scripts: `research/colorado_near.py`, `colorado_far.py`, `colorado_regrade.py`, `colorado_wind.py`, `colorado_v5.py`, shared tests `colorado_misses.py`.

## Would a 4 am alarm have caught the big Colorado mornings nobody had called? (PLAN §81; Dec 28 2026)
**Answer: not well enough to wake him on what we can test.** Four winters (2022-23 to 2025-26, Nov 20 to Apr 15) had 496 mornings with nothing at its bar forecast the evening before (6"+, Snowmass 10"+), and 39 of them were surprises, about ten a winter. The best rule caught 13, a third, exactly on the bar set for it. Graded fairly, each winter by the rule picked on the other three, it caught 10 of 39, a quarter, under the bar. By the rules fixed beforehand no alarm is proposed on runs, gauges and radar alone.

| Rule | Wake-ups | Right | For the right mountain | For nothing | Of 39 surprises | The bar |
|---|---|---|---|---|---|---|
| 1 runs at the bar | 8 | 5 | 3 | 3 | 13% | no |
| 2 and gauges agree | 6 | 4 | 2 | 2 | 10% | no |
| 3 and radar agrees | 3 | 3 | 2 | 0 | 8% | no |
| **4 runs at two thirds, gauges strong** | **19** | **13** | **10** | **6** | **33%** | **yes** |
| 5 the same, gauges or radar strong | 19 | 13 | 10 | 6 | 33% | yes |
| 6 gauges alone | 19 | 11 | 6 | 8 | 28% | no |
| **Each winter by the rule picked without it** | **17** | **10** | | **7** | **26%** | **no: too few caught** |

- **What it would feel like:** rule 4 rings about five times a winter, three of them right. By winter, for nothing: 1, 3, 1, 1.
- **What fails is reach, not false alarms.** Of the held-out wake-ups 10 of 17 were right and under two a winter were for nothing.
- **A looser hint sees far more, but can't wake anyone by itself (counted after the reading, so an idea and not a result).** Runs at two thirds of the bar pointed to 22 of the 39 surprises, gauges at 0.35" to 22, and one or the other to 27; asking for both leaves 13. One or the other rings on 68 nights in four winters, about 17 a winter, and 40% are right.
- **Radar added nothing.** Letting it stand in for the gauges changed no count (rule 5 against 4), and asking it to agree lost 2 of 5 catches (rule 3 against 1).
- **Where the surprises were:** Winter Park 20, Steamboat 15, Copper 9, A-Basin 7, Snowmass at 10"+ none (a morning can count at more than one).

**The stake is the untested part.** It measures the thing itself, so it could take out wake-ups for nothing; it can't add a surprise that nothing pointed at, unless it is read every night. That suggests a design to try: the looser hint decides which nights the stake is read, about 17 a winter, and only the stake wakes him. Untested.
**Limits:** the evening's number stands in for our own call, which also uses the forecasters, so real surprises may be fewer. A morning with no report counts as no surprise, so a few wake-ups for nothing may have been right. Rule 4 sits exactly on its bar: one storm fewer and it fails too. All six of its wake-ups for nothing were at Steamboat. The gauges were cleaned with later hours a live check wouldn't have: on raw gauges rule 4 catches 11, and with past hours only the held-out figure is 12 of 39 (the reviewer's working).
**Order:** the rules were committed first (cecf293); the held-out bar, which decides the answer, came from the review and was committed just before the reading.
Code: `research/surprise_alarm.py`; what it fetched: `research-data` `surprise-alarm/`.

**Added Dec 29 2026: snow still to come counts too** (Aybars's wish; a count made after the reading, not a test). The live alarm now rings on 4" at the stake when HRRR and NBM still bring 2" or more by noon, on 4.5" with 1.5" (Snowmass keeps the same shape under 10"). With each morning's report standing in for the 4 am stake, the old line rings on 31 of the 68 hinted nights of these four winters and the new one on 35.
- All four extra ones are at Steamboat, whose reports are mid-mountain. The next morning's report there, which holds that day's snow and the next night's, was 6"+ on three of the four and nothing on the other.
- A real stake at 4 am reads a little under the report, so both counts run high. Script: `research-data` `surprise-alarm/still_to_come.py`; it needs the private reports.

## Is the hour-by-hour shape of a ski morning real enough to show? (PLAN §82; Dec 28 2026)
**Answer: as a lean, not as an hourly strip.** The evening's HRRR knows something about whether the wind on top will rise or drop between 9 am and 1 pm, but short of the bar set beforehand. For flat light it knows next to nothing about which hours. So a day may say "leans windier later"; it may not draw five hours as if each were known. No day's word, amount or call changes.

| Called by the forecast, 9 to 10 am against noon to 1 pm | Days | Right | The other way | No real change | By habit alone | Reading |
|---|---|---|---|---|---|---|
| Wind on top changes by 5 mph or more | 791 | **55%** (bar 60) | 15% | 29% | 41% | **Leans**, +14 points (+12 to +16; bar 15) |
| Light: which hours are flat, which sunny | 214 | **21%** (bar 60) | 10% | 69% | 19% | **Leans**, +3 (0 to +5), barely |

- **Big called changes do better (printed beside, deciding nothing):** at 10 mph or more, right on 74% of 141 days against 50% by habit, the other way on 8%. None of those were Snowmass's and one was Highlands'.
- **By mountain, at 5 mph or more:** all six beat their own habit; Snowmass had only 14 calls. The days are mountain-days: 108 weeks for the wind, 69 for the light.
- **It misses changes too:** on 27% of the 2,879 days with no call the wind still changed by 5 mph or more.
- **Light passes "Leans" by a hair** (over its habit in 95.3% of redraws, bar 95) and is no use to a skier at that size: on seven pairs of hours in ten the two were alike when the forecast had one flat and one sunny.
- **Today's word looks at too much of the day.** Of 1,827 days when a summit gusted to 35 mph or more between 5 am and 5 pm, 463 (25%; 15% at Winter Park, 33% at Steamboat) stayed under it from 9 to 1, by the stations' own readings.

**What follows by the rules:** both parts may be said in words marked as a lean, never by the hour. Claude's advice: say the wind's, leave the light's out. **Limits:** six Colorado summits, not Alta, Snowbird or Jackson, and not lifts; two sunshine stations for the light, neither on a ski hill; the 5 pm run only, where the app has newer ones by morning; nothing here says at what hour a change comes.
**Order:** the rules and code were committed and checked by a different model before the reading; it found that the first "usual" let a forecast with no idea of the order pass, and that was mended first.
Code: `research/ski_hours.py`. Data: project files `storm-map-wind/`, `go-day-wind/`; the sunshine is pulled again in two minutes.

## Should a ski day's word take its gusts from 9 am to 1 pm? (PLAN §83; Dec 28 2026)
**Answer: by the rules it goes to Aybars as better; Claude's advice is to change nothing.** NBM's hourly gusts do know his hours a little better than the whole day's strongest one. But the days whose word would have gone up didn't ski better: 8 of 95 with an account, rated 2.8 on average, half of them a 2, and the fresh days' words ordered slightly worse.

| | Whole day, 5 am to 5 pm | His hours, 9 am to 1 pm | Difference (90%) |
|---|---|---|---|
| Of two days, the one with stronger gusts from 9 to 1 is called stronger (six Colorado summits, 167 to 242 days each) | 87.0% | **88.9%** | +1.9 points (+1.2 to +2.5); every mountain up |
| Of two days with an account, the better has the better word (95) | 61.9% | 60.8% | -1.1 (-2.9 to +0.6); up to 2 allowed |
| Fresh days at Alta and Jackson, words on the snow alone (231; printed beside) | 65.1% | 63.8% | -1.3 (-2.6 to -0.2) |

- **Words that change:** 8 up, none down. Aybars's own two are Jackson on Feb 1 2025 and Snowmass on Feb 18 2026, both his 3s, both from rough to OK. On his 11 days the order is 52% right against 55%.
- **They sat below their new word's company:** the five that went from rough to OK averaged 2.8 against 3.0 for the days already OK, the three from OK to good 2.7 against 3.2. Why isn't known: on four of the eight the strongest gust came before 8 am, not after 1.
- **The lines themselves aren't trustworthy by the hour (the reviewer's count).** Where NBM had 35 mph or more for the whole day and under 35 from 9 to 1, the summit still gusted 35 or more from 9 to 1 on 25 of 35 mountain-days. At the 35 mph line the two arms agree with the station equally often (70% for his hours, 72% for the whole day). So "under 35 from 9 to 1" would often be false on top.
- **The bar was moved before the reading, not after:** from 1 point to 2 on the days with an account, on a wrong estimate that one day's word is worth about a point (it is 0.4 on average, 0.8 at most). Under the first bar the loss of 1.07 would have been "Dropped", which is one more reason for the advice. The fresh days, which can hardly judge wind, stopped deciding in the same change.

**What Claude proposes:** leave the word on the whole day and add no line about his hours. **Limits:** `PLAN.md` §83, "Weak spots". Code: `research/his_wind.py`; the gusts are pulled again in about three minutes.

## When is I-70 crowded, and does that say how slow it is? (PLAN §84; Dec 29 2026)
**Answer: car counts say which hours are busy on ordinary days, not how long the drive takes, and they guess badly around the holidays.** By the rules it is "Crowds only": anything shown may say "busy", never "slow" or minutes. Claude's advice: don't put it in the app as it is. A record of measured drive times answers Aybars's question better, and one exists.

**The data:** hourly counts by direction at Colorado's permanent stations, 2017 to 2023 and 2025, public domain, no speeds (2024 couldn't be fetched). Main station: Idaho Springs, mid-December to March; times below are for passing it, about 35 minutes from downtown Denver on a dry road.

| Test | Result | Needed |
|---|---|---|
| 1. Hours that are slow in the measured table are crowded in the counts | 14 of 16 (88%) | 70% |
| 1. Crowded hours that are slow | 14 of 25 (56%): **fails** | 70% |
| 2. Start of the crowd within an hour, holidays and long weekends (84 day-directions set aside) | by kind of day **52%**, by weekday alone 42%, "6 and 1" 49% | +5 points on the weekday |
| 2. The same, all days (412) | 74%, 72%, 33% | +5 points on "6 and 1" |
| 2. Ordinary days (328) | 79%, 80%, 29% | lose 2 at most |

- **Ordinary weekends are regular.** Going up, Saturday fills from 6 am (9 in 10) and stays busy until about noon; Sunday from 6 or 7 and is mostly done by 8. Coming home, Saturday fills from 2 pm to 6; Sunday from 10 or 11 am until about 6 or 7 pm. Monday to Thursday is rarely busy.
- **"Leave before 6" holds up on Saturday and Sunday,** if it means past Idaho Springs, so out of Denver by about 5:25. **"Home before 1" beats the crowd on Saturday, not on Sunday,** when it has been busy for two hours by then.
- **Holidays are close to a coin toss.** At Christmas and New Year's the kind of day is right 52% of the time, against 35% by weekday and 47% by one fixed clock. On long weekends it adds nothing: 55%, 59%, 55%.
- **Snow can't be read from this.** Only 4 snowy Saturdays and 2 snowy Sundays with 0.4" of water. Saturday's crowd kept its hours; Sunday's was shorter, 11 am to 5 pm coming home against 10 to 7. Two Sundays prove nothing.
- **Same kind of day, opposite drives.** On the last Sunday of the holidays the measured drive from Silverthorne to C-470 peaked at 3 h 32 min on Jan 5 2025 (0.2" of water had fallen the day before, up to 0.1" that day; the cause isn't known), and at 1 h on Jan 4 2026. That second day had the more snow, 0.3" of water and 5" at both stations, so snow alone doesn't sort them either. Both had a gap in the morning, a closure or no data. On that 2025 day Idaho Springs counted *fewer* cars coming home than on a usual Sunday: a jam lets fewer through. (Two days read on that site after the tests, not part of the rules.)

**For Sunday, Jan 3 2027, to and from Steamboat** (description, four past last Sundays, 2019, 2020, 2022, 2025): going up, Idaho Springs was busy from 6 or 7 am, past 3,200 cars an hour at the top in three of four; coming home, from 10 or 11 am until some time between 4 and 7 pm. CO 9 and US 40 carry about a tenth of I-70's cars; CO 9 peaks on the way home around 11 am to noon. Leaving Steamboat at 1 pm reaches Silverthorne near 2:45 and Idaho Springs near 3:30, busy in all four years.

**Limits:** one station for 60 miles; about four holidays of each kind to learn from; the yardstick covers other winters (the last three) than the training counts; it is one site's reading of a commercial feed, seen as a visitor, not copied. The mark for "crowded" was a choice, **and the verdict turns on it.** Test 2 fails at 65% (ordinary days lose 9 points) and at 85% (the holiday gain shrinks to 1), which would have meant "Dropped". Test 1's averages leave out the holiday weeks, which §84 didn't say; it matters little at 75%, but at 85% test 1 passes without them and fails with them (62%, the reviewer's count). "6 and 1" can never say "not crowded", which flatters us: on days with a crowded hour it is 67% against 61%.
**What would answer it:** measured drive times day by day since February 2022 (denverdavis.com/i70), with the owner's permission, tested against the snow forecast. Code: `research/i70_crowds.py`.

## Is snow heavy when a storm's last 12 hours were mild, rather than its whole 24? (PLAN §85; Dec 29 2026)
**For Aybars: nothing changes.** The idea was that a storm that starts mild and ends cold shouldn't be called "heavy snow". On 953 past mornings when observers near Winter Park, Copper and Steamboat measured both the snow and its water, the whole storm's temperature said more about how dense the snow was than its last 12 hours did. So the app keeps its rule.

**The reading (a finding): "The whole storm does better", so the idea is dropped** (rules and code reviewed first, commit 761a219; read once). 953 mornings, 21 winters, 4"+ of new snow:

| Rank match, colder air with lighter snow | Whole storm | Last 12 hours | Gain of the last 12 hours, 90% range |
|---|---|---|---|
| **The three together (953)** | **0.32** | **0.26** | **-0.06 (-0.09 to -0.04)** |
| Winter Park (296) | 0.25 | 0.12 | -0.13 (-0.17 to -0.08) |
| Climax, by Copper (379) | 0.12 | 0.07 | -0.05 (-0.09 to -0.02) |
| Steamboat Springs (278) | 0.59 | 0.58 | -0.01 (-0.04 to +0.03) |

It lost in the older winters (-0.06) and the newer (-0.07), and with ratios ranked inside each winter (-0.06). The 125 mornings the change would have stopped calling heavy were about as dense as those both rules call heavy: middle 15.6 inches of snow per inch of water, against 15.4 (361 mornings) and 18.0 where neither does (462).

**The guard tripped too** (skiers' words, read before, so no test): in Colorado the last 12 hours ordered the days 2.8 points worse, 2 allowed (179 days; -8.5 to +2.7). The 24 Colorado days that started mild and ended cold averaged 2.5 of 5, no better than the 71 mild throughout (2.8); the 84 others 3.1.

**Where the finish was much colder, neither rule wins** (the reviewer's cut, chosen after the reading, so a description): on the 303 mornings whose last 12 hours were 2 C or more colder than the whole storm, the two tie, 0.20 against 0.19 (gain -0.01, -0.05 to +0.03).

**Limits.** The measured ratio covers all 24 hours, so it leans toward the whole storm by its make. The skiers' words, which speak of the snow on top, didn't favor the last hours either, but on 24 days that is thin. The rest: `PLAN.md` §85, "Weak spots".

**Looked at afterward, so a description: in Colorado "heavy" is mostly the wrong word.** The app has two ways to call snow heavy: under 11 inches per inch of water when the report gives the water, and the -7.5 C line when it doesn't. On the 486 mornings the line called heavy, the observers measured under 11 on 12%: 17% at Winter Park (166), 3% at Climax (232), 27% at Steamboat Springs (88). It picks out the station's densest third 65% of the time at Steamboat Springs, 40% at Winter Park and 34% at Climax, where chance is 33%. Skiers rated its days a little lower over the three mountains (2.7 of 5 on 95 days, 3.1 on 84), but not at Winter Park (2.9 both). So where only that line speaks, the app now says "milder storm" in Colorado; the step off the day's rating stays.

**This winter's days** (on file: European runs from Dec 23). On the 12z Dec 29 run the last-12-hours rule changes no Colorado day: Sunday Jan 3 is over the line at all five mountains either way (Steamboat -6.7 C over the storm, -7.3 over its last 12 hours). On some runs of Dec 27 and 28 it would have flipped that Sunday at Steamboat, Snowmass and Copper, so it sits near the line. On Dec 29 it would flip it at Alta and Jackson, which this test wasn't about.

Rebuild: `research/heavy_last.py pull`, then `read`, on a `research-data` checkout; under a minute.

## Would our numbers have picked the right Colorado day trips? (PLAN §86; Dec 29 2026)
**For Aybars: on whether to go, mostly yes. On which mountain, not really.** Played one evening at a time over four winters (506 evenings), the number our calls start from said go about 22 times a winter, and two of three of those days were good (6"+ where it sent you). That beats going to Winter Park on its own best-looking days by about four good days a winter. But most of its GOs were Steamboat, and that is where its edge comes from. On storm evenings its pick found 76 good mornings and always driving to Winter Park 56. Ask Steamboat for 9" before the longer drive counts as worth it, and it is even, 55 to 56. In inches, with 3" charged for that drive (my guess, not yours), its choice of mountain did no better than always Winter Park. With the 6 to 8" you asked for afterward, it did worse, and only half the GO days were good (29 of 58), no better than Winter Park's own number (31).

**Read the Steamboat numbers low.** Its past reports are mid-mountain and its forecast is for the summit, whose past reports we don't have. On the 16 mornings of December 2026 with both, the summit had 35.5" and mid-mountain 28". With the old reports raised by 1.3, a guess looked at after the read (`after.txt` part K), the pick is no longer behind always Winter Park at 3" (+0.31", -0.12 to +0.77), and still behind at 7" (-0.42", -0.75 to -0.09). So which mountain isn't settled at 3".

**The readings (findings), as the rules set out** (rules and code reviewed and committed first, b7f2a41b; read once). In brackets, the 95% range.

| | What came out | Word |
|---|---|---|
| 1. Which mountain, 201 storm evenings: ours less always Winter Park | -0.41" an evening (-0.80 to -0.03), behind in 4 of 4 winters | **Worse, too small to act on** |
| 1. Ours less the highest NBM number | +1.29" (+0.93 to +1.64), 4 of 4 | **Better**, mostly for charging the drive: with no charge +0.04" (-0.09 to +0.17), no difference shown; with both charged +0.29" (+0.02 to +0.55), too small to act on |
| 1. Ours less ours with each mountain's lean taken out | -0.50" (-0.71 to -0.30), behind in 4 of 4 | **Worse:** taking the lean out helped, by just the 0.5" asked. At 0" no difference shown (-0.21", -0.45 to +0.02) |
| 2. Our GOs that were good | 68% of 90 (58 to 77) | **Mostly right** |
| 2. Good days a winter, ours less Winter Park on as many days | +4.5 (+1.0 to +8.3), 4 of 4 | **Better** |
| 2. The same, less the highest NBM number | 0.0 (-1.8 to +1.8) | No difference shown: four winters can't tell them apart |
| 3. Mistakes a winter, GO at 6" less at the line the other winters pick | -1.5 (-3.5 to +0.3) | No difference shown: 6" stays |

**What it is worth to choose a mountain rests on the 3".** With nothing extra asked of Steamboat ours beats always Winter Park by 0.94" (0.42 to 1.47); at 5" it loses by 0.56" (0.23 to 0.90). Go or stay hardly moves (66 to 68% good at all three). The "Worse" itself is thin: without 2023-24 or 2024-25 its range takes in no difference, and Winter Park's reports a tenth lower would erase it. "No better" stands either way.

**Where it would have cost him, in four winters**

| Our 90 GOs | Days | Good | Another mountain was good | Nothing anywhere |
|---|---|---|---|---|
| Steamboat | 61 | 45 | 6 | 10 |
| Winter Park, Copper, A-Basin | 26 | 15 | 6 | 5 |
| Snowmass | 3 | 1 | 0 | 2 |
| All | 90 | 61 | 12 | 17 |

- **Out for nothing: 17 days,** about four a winter, 10 of them still with 4 or 5" (Snowmass 7 to 9") where it sent him. Of all 29 days that weren't good, 17 did.
- **Good mornings missed at home: 34,** eight or nine a winter, of 107 with a good one somewhere. 22 were at Winter Park, Copper or A-Basin. On 23 of the 34 our highest number was already 4 or 5". Why they were missed is another job.
- **A 5" line is a fair trade, not a better one.** Five more days out a winter, two of them good. Mistakes stay level (64 and 63).

| Go at | Days a winter | Good, four winters | Not good | Missed |
|---|---|---|---|---|
| 4" | 35 | 74 | 67 | 11 |
| 5" | 28 | 69 | 42 | 22 |
| **6"** | 22.5 | 61 | 29 | 34 |
| 7" | 20 | 57 | 22 | 40 |

**When two mountains look alike, the number can't choose.** Under 1" apart, the drive's extra counted, our first pick brought more on 47 evenings and the second on 49 (28 the same): 49%, 41 to 58. It is 49 and 54% with 0" and 5" asked of Steamboat. That meets the rule for a proposal that updates say "either".
With the 3" charged a wider gap was no better a guide: the first won 47% (30 to 64) at 1 to 3" apart and 48% (26 to 68) at 3"+. With nothing charged it was, 70% and 83%. So the number does say where the most snow falls, which is often Steamboat; it doesn't say when that pays for the drive.

**A look after the reading** (descriptions, `after.txt`; ideas, not results)
- **Steamboat was good, but often not needed.** On the 61 days it sent him there, Steamboat averaged 7.5" and Winter Park 5.8". Steamboat beat Winter Park by 3"+ on 22 of them, and Winter Park had 6"+ of its own on 29.
- **Among the three near mountains Winter Park was the one to beat.** On 115 evenings with 3"+ said at one of them, our pick averaged 5.3", always Winter Park 5.7" (ours less that -0.37", -0.86 to +0.09), the best one known afterward 6.7". Winter Park got more even when Copper or A-Basin was said up to 1" higher (17 evenings to 4). From 1 to 3" higher it was even (17 to 20, 8 the same). At 3"+ the other won 8 to 3.
- **Beside it:** on mornings said as 2"+, Winter Park brought 1.37 times its number, Copper 1.11, A-Basin 0.91 and Steamboat 0.82 (§76's leans again). Winter Park's shrank over the four winters: 1.79, 1.29, 1.39, 1.06.

**With his own bar for Steamboat** (given after the read, Dec 29 2026, so descriptions; `after.txt` parts I and J). He wants about 10"+ there and 6 to 8" more than anything near (`playbook/chase-rules.md`). At 7":
- **Which mountain: worse than always Winter Park,** -0.65" a storm evening (-1.00 to -0.30), behind in 4 of 4 winters; -0.62" at 6" and at 8".
- **Go or stay: 58 GOs, about 14 a winter, 29 good (50%, 38 to 63).** Winter Park's number on as many days found 31. Of the 45 good Steamboat days in the first answer, 28 were 6 to 9".
- **Steamboat reported 10"+ on 25 of the 506 mornings,** 9 of them with 7"+ more than every near mountain; raised by 1.3, 44 and 17. Said at 10"+ with the margin (19 evenings), 10 came in at 10"+.
- **Nearly tied, under 1" apart:** the first pick got more 58 times, the second 44 (34 the same): 57%, 49 to 66. Of the 56 ties between Winter Park and Copper or A-Basin, Winter Park got more 25 times and the other 17 (14 the same): 60%, 45 to 74. A lean, not shown.
- It can't see a soft base or the end of a cycle, his two exceptions.

**What it changes.** His bar for Steamboat is in `playbook/chase-rules.md`. On a near tie Aybars chose no lean: the updates call it a tie and pick by terrain, wind and the road (`DECISIONS.md`, Dec 29 2026). Still a card: the 4 am alarm rings for Steamboat at 10", not 6". The rules also put the pick by number up for change when it is Worse than a habit. It was, by 0.41", under the 0.5" set as worth acting on, so always picking Winter Park isn't proposed. Not proposed now either: the lean, since NBM changed in May 2026 and a factor from the old version doesn't carry over (§76). It waits for the April check (`TODO.md`).

**Limits.** This grades the number a call starts from, not our calls: no Utah RRFS, forecasters or judgment. Inches only, so nothing on wind, crowds, roads or how it skied. The 3" for Steamboat was Claude's guess, fixed before he gave his own. The 24 hours Winter Park's report covers are inferred from gauges (§74), not stated by the resort. Steamboat's number is its summit and its report mid-mountain, so its days were probably better up top than counted (above). The 83 evenings left out lacked a report, mostly A-Basin's. The lean taken out is made from the other winters, later ones too. Tables: `research-data`, `day-trips/`. Code: `research/day_trips.py`; it needs the private reports.

## What did the evening miss before Winter Park's and Steamboat's big surprises? (PLAN §87; Dec 30 2026)
**Answer: at Steamboat, cold air. At Winter Park, nothing these forecasts show.** With 2 to 6" said for the next morning at Steamboat and none of the five mountains at its bar, the coldest third of evenings (about -10 °C or colder at 10,000 feet) got 6"+ on 12 of 36, the others on 3 of 70. Neither the wind's side nor any of the other traits set the surprises apart, and at Winter Park temperature didn't either (49%, a coin flip).

**1. How near was the number?** Uncalled evenings with a report, winters 2022-23 to 2025-26.

| Number the evening before | Winter Park: evenings, 6"+ | Steamboat: evenings, 6"+ |
|---|---|---|
| under 1" | 406, 4 | 317, 0 |
| 1 to 2" | 53, 3 | 59, 0 |
| 2 to 3" | 17, 4 | 33, 1 |
| 3 to 6" | **18, 9** | 73, 14 (28, 4 at 3 to 4"; 45, 10 at 4 to 6") |

- **Steamboat's surprises were nearly called** (4.3" said on average, 8.8" came). None came on a number under 2".
- **Winter Park's came from anywhere** (2.6" said, 7.8" came): 7 of 20 on a number under 2". A 3 to 5" number there is worth more than at Steamboat: half such evenings got 6"+. That is §76's "Winter Park's 3 to 5" the next morning" runs low, seen from the other side, on the old NBM. No test.

**2. What else sets them apart?** How often a surprise had the higher value than an ordinary evening of the same mountain and size of number (50%: nothing). 20 and 15 surprises, no two in a row at one mountain, on 31 dates.

| Trait | Winter Park | Steamboat | Both |
|---|---|---|---|
| Temperature at 700 mb (higher: milder) | 49% | **16%, Stands out** (chance alone under 1 in 1,000, anywhere on the list 1 in 1,000) | 35%, only two winters lean that way: Not shown |
| How far north the wind comes from | 63% | 64% | *64%, Lead* (alone 0.03, anywhere 0.45) |
| Wind speed | 63% | 37% | 52% |
| HRRR and NBM apart | 52% | 49% | 51% |
| HRRR over NBM | 39% | 55% | 46% |
| Snow due just after the report | 47% | 50% | 48% |
| The number's rise since morning | 51% | 59% | 55% |
| Highest number at the other four | 40% | 46% | 42% |

All others: Not shown. A page of nothing holds about one Lead. On the two winters before (HRRR alone): Steamboat's cold can't tell (39%, alone 0.29; the two disagree, 22% and 67%); its north wind holds (77%).

**3. Could it be used?** Steamboat's cold: 12 of 36 against 3 of 70, 1.4 due by size. By the rules, **worth proposing**. The north wind isn't: 15 of 48, 7.1 due, under the twice asked.

**Looked at after the reading, so ideas and not results** (`later --reviewed`). Sorted as the live Steamboat card sorts: cold is -9 °C or colder at the wettest 6 hours, milder is everything else, from the American control run; every evening with 2 to 6" said, whatever the other mountains said.

| | Cold: 6"+ came; fell over said | Milder: 6"+ came; fell over said |
|---|---|---|
| **All four winters** | **13 of 48; 1.28** | **4 of 63; 0.72** |
| 2022-23 | 8 of 22; 1.25 | 2 of 19; 0.79 |
| 2023-24 | 4 of 7; 1.84 | 1 of 16; 0.88 |
| 2024-25 | 1 of 13; 1.11 | 1 of 16; 0.65 |
| 2025-26 | 0 of 6; 0.93 | 0 of 12; 0.55 |
| January and February; other months | 8 of 29; 5 of 19 | 2 of 18; 2 of 45 |
| 2 to 3"; 3 to 4"; 4 to 6" | 2 of 18; 3 of 14; 8 of 16 | 0 of 16; 1 of 16; 3 of 31 |
| HRRR alone (unchanged since), 12z | 13 of 37; 1.35 | 7 of 39; 0.93 |
| NBM alone (the old version), 12z | 12 of 51; 1.05 | 5 of 66; 0.66 |
| 6"+ already said | 26 of 33; 0.84 | 41 of 53; 0.73 |

- **The big mornings are nearly all from two winters:** 12 of the 13. In the last two it is 1 of 19 cold, 1 of 28 milder, so the odds told nothing there. Snow-poor winters or luck: this can't say.
- **In inches the cold did better in all four,** which is the steadier half of it. HRRR by itself shows it by less.

**4. After the storm.** Each surprise beside its ordinary evening of the nearest number, by the gauges:

| | Winter Park: surprises, ordinary | Steamboat: surprises, ordinary |
|---|---|---|
| Gauge water after the 18z runs; HRRR's for the same hours | 0.20 on 0.10"; 0.12 on 0.14" | 0.28 on 0.17"; 0.14 on 0.15" |
| Gauge water before those runs | 0.07"; 0.04" | 0.07"; 0.10" |
| Inches of snow to one of gauge water | 28; 14 | 25; 11 |
| East-side wind | 0 of 20; 3 of 20 | 0 of 15; 1 of 15 |

So a surprise is both more water than HRRR had and fluffier snow, and most of the water came after the evening's runs. Picking mornings by a high report makes both look bigger than they are. None followed a morning without a report, so none is two days in one.

**What it says and doesn't.** The cold at Steamboat is §76's finding (cold storms bring 1.39 for each inch the others bring, the same winters) shown in the mornings that matter; it is **no second proof**. "Not shown" is weak: a tie that multiplies the odds by four is found only about half the time, so Winter Park may hide one. The evening's number is a stand-in for ours, half of it the old NBM. The report is mid-mountain; we forecast the summit.

**Proposal, Aybars decides (words only, a trial; no number, range or call moves).** The live card on Steamboat's temperature leaves the next morning out. Add it: the evening before, with 2 to 6" said for the morning and -9 °C or colder in both models, one sentence that past cold ones this size reached 6"+ at mid-mountain about one time in four, milder ones one in sixteen.
**It flatters.** The trait was picked and graded on the same evenings, and the sentence's odds are the version looked at after the reading, not the ruled 12 of 36 and 3 of 70. They were sorted by one American run; an update reads the two European ones and asks both to be cold, which was not tested and may show it less often.
**On this December's forecasts** (no report read; NBM's evening number alone, the European ensemble's temperature from the runs saved on `runs-2026-27`): with 2 to 6" said the sentence would have shown for four mornings, December 14, 16, 22 and 26. Every wet Steamboat night so far was that cold, so this month it would not have told any two apart. For January 2 to 4 it would stay quiet as it stands (-6 to -10 °C).
**Order:** rules and code committed and reviewed first (5b1ae30, mended in 0f43614); the review's finer sizes under 1" and stricter bar went in before the one reading. `later` was written after the reading, and after the review of this page asked for one cut throughout. Code: `research/surprise_traits.py`.

## How long will I-70 take, by kind of day and forecast snow? (PLAN §88; Dec 29 2026)
**Answer: the weekday and the hour tell most of it, and going up they can be trusted; coming home they just miss the bar. Holidays and forecast snow each add a little, less than the rules asked.** Measured minutes between C-470 and Silverthorne, five winters, from denverdavis.com/i70, used with the owner's yes. An open road is about 50; "slow" is 75 or more.

| Question | Result | Needed | |
|---|---|---|---|
| A. Kind of day against the weekday alone | 3.5% smaller miss; in 97% of redraws; 4 of 5 winters (last winter 6% worse) | 5% | fails |
| B. Forecast snow added to the kind of day | 3.5%; 100%; 4 of 5 | 5% | fails |
| B. The same against the weekday | 6.9%; 100%; 5 of 5 | 5% | passes, but B needs both |
| C. The weekday's words, going up | "likely slow" slow 64% (68 dates), "clear" slow 6% | 60%, 10% | **passes** |
| C. The weekday's words, coming home | 62% (138 dates), 11% | 60%, 10% | fails on "clear" |

**So by the rules:** a mockup for going up, by weekday, no snow in it. Kind of day and snow *together* beat the weekday in every winter, but that pair wasn't a question of its own, so it waits for a winter that hasn't been read (`TODO.md`).

| Typical minutes / 1 day in 10 is slower than | 5:30 | 6:00 | 7:00 | 8:00 | 9:00 |
|---|---|---|---|---|---|
| Up, Friday | 54 / 64 | 53 / 64 | 54 / 80 | 63 / 112 | 66 / 102 |
| Up, Saturday | **54 / 79** | 68 / 102 | **106 / 162** | 92 / 146 | 72 / 118 |
| Up, Sunday | 52 / 65 | 53 / 70 | 61 / 102 | 58 / 100 | 51 / 72 |

| | 1:30 | 2:30 | 4:00 | 6:00 | 7:00 |
|---|---|---|---|---|---|
| Home, Saturday | **51 / 68** | 57 / 79 | 78 / 135 | 65 / 114 | 54 / 87 |
| Home, Sunday | **84 / 137** | 92 / 156 | 102 / 159 | 68 / 128 | 53 / 94 |

(Hours are at C-470 going up, about 15 minutes from downtown, and at Silverthorne coming home, about 30 from leaving Copper's lot, a guess.)

- **"Leave before 6, home before 1" checked:** right for Fridays and Sundays going up. On Saturday half an hour matters: C-470 at 5:30 averages 13 minutes less than at 6. Leaving the hill at 1 is nearly free on Saturday; on Sunday it costs about half an hour, and waiting for a clear road takes until about 7, so it's still the shorter day.
- **Snow is real, just not big in the total.** On Fridays to Sundays and holidays with 2" or more forecast (11 dates), 72% of the half hours were slow, against 23% with little (222 dates), and 13% had no reading at all, against 1%, many of them likely closures, which are left out here.
- **Christmas Sundays have been easier than usual ones coming home:** 56 minutes at 4 pm against 106, on 8 days, the slowest of them 165.

**What the app says (Dec 29, his yes):** the weekday's typical minutes, Friday to Sunday, going up (`goCrowd` in `v2/charts.js`). It adds that with snow forecast even those times have run 10 to 15 minutes longer, and later ones a lot more. That is a plain count made after the reading, not a test: with 0.5" or more forecast, Friday to Sunday, the typical drive was 64 minutes against 53 at 5:30, 67 against 54 at 6 and 70 against 55 at 6:30 (34 or 35 mornings against about 171). A later start gets worse: 83 against 59 at 7, 94 against 61 at 8. Even at the page's own times snowy Saturdays were 75 minutes or more on 5 of 14 and snowy Sundays on 4 of 10. The minutes are to Silverthorne; US 40 to Winter Park was never measured.

**Sunday, Jan 3 2027.** Going up, C-470 by 5:30 has been slow on 3% of Sundays and by 6 on 9%. With 0.5" or more forecast it was slow on 2 of 9 at 5:30 and 4 of 10 at 6, so a snowy Sunday gives no promise at any hour (the reviewer's count). Coming home, past Silverthorne at 2:30 pm: slow on 67% of all Sundays; the last Sundays of the holidays took 104 to 183 minutes from 2 to 5 pm in 2025 and 49 to 59 in 2026. With the kind of day and snow in it, the chance is 31% with little snow and 45% with 2" or more, a description, since those didn't pass. After 7 pm it is 20% or less either way.

**Limits:** `PLAN.md` §88, "Weak spots". Eight or nine of each holiday Saturday and Sunday and each long-weekend day, 33 holiday weekdays. "Clear" coming home missed by 12 half hours of 1,508, and "likely slow" going up could be anywhere from 56 to 73%, so neither verdict is a wide one. Two days in February 2023 are missing from the record. The minutes are the road at one moment, not one car's trip. **Order:** rules and code committed and reviewed by a different model before the reading (0b771b8 and the next commit). Code: `research/i70_delay.py`; the times and forecasts are in project files, `i70-crowds/`.

## Does RRFS place the rain/snow line better than HRRR? (PLAN §92; Dec 29 2026)
**What it changes for Aybars: nothing today. The evening before a storm we can't tell RRFS from HRRR on rain or snow at western airports: each was right in 94% of hours, this fall and in early 2024. Seth Linden's "RRFS on the rain/snow line" didn't show up there.** Which one comes out ahead turns on how far under the freezing level snow is taken to start (below). RRFS did put the freezing level itself a little nearer the balloons: about 50 ft the night before, about 150 ft two days out this fall.
Rules and scorer were fixed and reviewed before anything was read (commit 24ac8fd of its pull request; one more weak spot written down after it). Full tables: `research-data` `rain-line/result.md`.

**The verdict (finding, under §92's reading rules): *Can't tell.*** 88 evening runs this fall (Oct 1 to Dec 27), RRFS's share of the hours when the two disagreed, 50% being even:

| The night before | Hours with rain or snow | HRRR right | RRFS right | Hours they disagree (3-day blocks) | RRFS's share | 95% range |
|---|---|---|---|---|---|---|
| **This fall (the one that counts)** | 21,041 | 94% | 94% | 531 (24) | **49%** | 39 to 60% |
| This fall, away from the Pacific states | 9,718 | 91% | 91% | 376 (23) | 45% | 36 to 57% |
| This fall, Utah, Wyoming and Colorado | 5,020 | 92% | 92% | 170 (22) | 42% | 33 to 53% |
| Early 2024, an older RRFS (30 runs) | 13,365 | 94% | 94% | 444 (11) | 50% | 42 to 59% |

**How big a gap could still be hiding (description).** Small. They disagree in 1 hour of 40. Even at the top of its range, 60%, RRFS would be right in about half an hour more out of every 100.

**It leans on where snow is said to start (description).** The rules put the snow level 650 ft under the freezing level. With none, RRFS's share is 30% (21 to 43); with 1,300 ft, 56% (49 to 63). That is what a model that runs a little lower does, and HRRR does: 145 ft under the balloons this fall, RRFS 37 ft under. So neither line is a verdict on skill.

**Freezing level against balloons, when something was falling nearby (description; no verdict of its own).**

| | Balloons | HRRR's average miss | RRFS's | RRFS closer by | 95% range |
|---|---|---|---|---|---|
| This fall, hours 12 and 24 | 659 | 494 ft | 447 ft | 48 ft | 17 to 80 |
| This fall, Utah, Wyoming and Colorado | 103 | 431 | 408 | 23 | -31 to 83 |
| Early 2024, hours 12 and 24 | 368 | 448 | 389 | 59 | 6 to 114 |
| **This fall, hours 36 and 48** | 662 | 689 | 538 | **151** | 94 to 213 |
| Early 2024, hours 36 and 48 | 368 | 594 | 508 | 86 | 12 to 158 |

So there may be something in what Seth says, on the height and mostly two days out, where HRRR ran 280 to 290 ft low. It didn't turn into more hours called right: two days out RRFS's share was 46% this fall (37 to 55) and 59% in early 2024 (46 to 72).

**The model's own rain or snow flag (description):** also even. RRFS's share 54% this fall (46 to 62; 197 disagreements in the 8,630 hours, of 21,041, when both flagged one or the other), 47% in early 2024 (36 to 57; 129 in 8,612).

**Both miss the same way (description).** Of 4,385 snow hours this fall, HRRR's line said rain in 1,033 and RRFS's in 1,104; of 16,656 rain hours they said snow in 165 and 109. So snow often reached airports lower than 650 ft under either model's freezing level. A line 1,300 ft under was right a little more often for both (95%).

**Limits.** §92, "Weak spots". Airports, not mountains: nothing here is Alta's base or mid-mountain. No Denver balloon in either stretch and none from Tucson this fall, so 17 of the 19 sites this fall. RRFS's first 2024 run (Jan 9) couldn't be read. Its ensemble, which the updates read, wasn't tested.

**What Claude proposes.** No reason here to favor either for tomorrow's rain/snow line. Two days out RRFS's freezing level was nearer the balloons in both stretches, which is worth knowing when the two differ; it is a description, not a rule. At Salt Lake the night before, HRRR was the nearer (21 ft, 52 balloons this fall), well inside chance. No retest is planned: a gap this small wouldn't change a call. Code: `research/rain_line.py`.

## Does HRRR bring the next day's mountain water closer than NBM, at every western gauge? (PLAN §91; Dec 29 2026)
**What it changes for Aybars: nothing. The evening before, HRRR is not better than NBM: on its own it was 5% further off on the average miss and 13% on the squared miss, where big misses count most. Half of each beat an NBM corrected for each gauge by only 1.4 and 3.2%, a "Dud".
Adding GraphCast and ECMWF with GEFS, a day older, made the big misses smaller (squared miss 10.4%) but the usual miss hardly (1.1%): a "Dud" too.** Water at 824 gauges, not inches of snow. Ranges are 99%. Tables: `research-data` `mountain-model/short00z-result.md` (evening run), `short-result.md` (morning run).

**The verdicts (finding, under §91's reading rules).** Winters 2023-24 to 2025-26, against the best of NBM as it is, corrected for each gauge, and corrected and trimmed. All rows are the same gauge days, 1 am to 1 am.

| Run | Method | Reading | Average miss smaller by | Squared miss smaller by | Winters ahead | Big days caught, method against the bar |
|---|---|---|---|---|---|---|
| **00z, in hand by about 7 pm the evening before (the one that counts)** | **NBM and HRRR, half each** | **Dud** | 1.4% (0.6 to 2.3) | 3.2% (0.9 to 5.0) | 3 of 3 | 58% against 59% (-1 to +1 points) |
| 00z | The four: NBM 40%, HRRR 20%, GraphCast 30%, ECMWF with GEFS 10% | Dud | 1.1% (0.0 to 2.1) | 10.4% (8.7 to 11.8) | 3 of 3 | 60% against 59% (0 to +3) |
| 12z, in hand by about 10 am the morning before | NBM and HRRR | Dud | 1.1% (-0.1 to 2.5) | 0.2% (-2.9 to 3.1) | 1 of 3 | 55% against 56% (-2 to 0) |
| 12z | The four: 30, 20, 30, 20% | Small but real | 3.0% (1.5 to 4.5) | 12.4% (10.3 to 14.4) | 3 of 3 | 57% against 56% (0 to +4) |

**Scored twice, and why.** The first scoring lost 42% of the gauge days, nearly all of them dry: with so many dry days the "trimmed" correction had empty sizes and no number there, and a day any method can't answer is dropped for all. The reviewer found it by scoring with their own code. Mended and scored again with nothing else touched; the picks did not move.
On the wrong set of days the evening's four had read "Small but real" (2.9 and 10.3%) and the morning's "Tie". This page holds only the mended numbers. §89 and §90 use the same code and were scored again too: no number moved.

**The two runs.** The 12z was scored first. The 00z, the same days from a run 12 hours fresher, was added after seeing it, under the same rules and before any 00z run was set beside a gauge, because that is the run an evening decision has.

**What the four shows (description).** At all gauges it trims the bad misses and does nothing for the ordinary day. Against the pair in the evening: squared 7.4% smaller (5.6 to 9.0), average miss 0.3% larger. From the morning run, half a day older, it beats the pair on both (1.9 and 12.2%). So the older, different models help more the further out it is, as in §90, and little by the evening before.

**What it says about the average we already use (description).** At five resorts the next morning's number starts from a plain, uncorrected average of NBM, HRRR and Utah's RRFS chart. Uncorrected, NBM and HRRR averaged were closer than NBM alone from the evening's 00z run (1.7%, 0.8 to 2.6; squared 5.2%, 3.2 to 7.6) and behind it from the 12z run of that morning (-2.2%; squared -4.0%).
Neither is snow, RRFS or the live hours, so its own reading (`TODO.md`) still decides. The best share of HRRR in the pair was about 0.3 on these winters, but a half scored nearly the same.

**Our mountains (description; 49 gauges, evening run).** The pair showed nothing (0.5%; squared -0.3%, -10.1 to 6.3). The four: 1.9% (0.1 to 3.6), squared 9.3% (5.0 to 12.3), big days 58% against 57%. At Berthoud Summit NBM as it is beat both.

**This fall (description; NBM version 5, factors from version 4).** NBM's six-hour water read 0.59 of the gauges', 0.58 at our mountains, where it was 1.10 and 1.04 in the three winters before. The four's lead this fall (9.0%; squared 24.3%) is mostly NBM being dry. It still picked out the big days about as well as anyone. No water amount should be read from NBM's six-hour record.

**Limits.** §91, "Weak spots". Water, not snow; the gauge day ends at 1 am, a morning report at about 5. A fourth look at these winters. RRFS has no past winters to test.

**What Claude proposes.** Don't lean on HRRR over NBM the night before, away from the five resorts whose live average is on trial. No further mixing of these models for the next day: what is left there isn't in which model to weigh. Three to five days out is where another model helps (§90's spring check). Code: `research/mountain_short.py`.

## Does the Canadian model bring mountain water closer, 3 to 5 days out? (PLAN §105; Dec 30 2026)
**For Aybars: no, so nothing changes. Added to ECMWF and GEFS, the Canadian global model made water 3 to 5 days out 0.3% closer on the average miss and 1.0% on the squared miss, where 2% was the least that would count. No gain shows in Colorado, at Alta or at Jackson taken alone.** Rules and code were reviewed and mended first; scored once (78f113d). Water at gauges, not inches of snow.
It rests on **two winters** (2024-25 and 2025-26), with the weight and first corrections learned on Jan 21 to Apr 30 2024. In May 2026 the Canadian was rebuilt around an AI forecast, so this is a verdict on the older one.

**The verdict (finding).** Days 3 to 5 added up, 99% ranges, against the best of §89's four simple corrections of ECMWF and GEFS. The weight picked was 10%.

| Where | Gauges | Storms | Reading | Average miss smaller by | Squared miss smaller by | Big windows caught, with it / without |
|---|---|---|---|---|---|---|
| **All** | 169 | | **Dud** | 0.3% (-0.5 to 0.8) | 1.0% (-0.3 to 1.9) | 48 / 47% |
| Our mountains | 47 | | Dud | 0.3% (-0.5 to 1.0) | 0.3% (-1.5 to 1.8) | 35 / 34% |
| Colorado | 32 | 28 | | -0.0% (-1.2 to 0.8) | -0.6% (-3.0 to 1.1) | 32 / 31% |
| Alta | 13 | 38 | | -0.9% (-2.9 to 1.1) | 2.8% (-3.9 to 6.2) | 39 / 37% |
| Jackson | 14 | 33 | | -0.6% (-2.4 to 1.0) | -0.5% (-5.6 to 3.8) | 61 / 62% |

A storm is a spell of days averaging 0.25" of water or more over the region's gauges. Alta is gauges within 40 km, Jackson within 80 km.

**GraphCast, on the same gauges and winters: 4.0 and 7.1% closer.** So the test could see a gain of that size. The Canadian added on top of the GraphCast mix brought 0.2 and 0.9%, both ranges including 0.

**Why it doesn't help (description).** It does miss in its own way, more than GraphCast does (its misses and ours line up at 0.66, GraphCast's at 0.81). But alone it is much further off: squared miss 1.62 against our 0.89 and GraphCast's 0.94, and it names 34% of the big windows against 47%. The likely reason, not tested: one run of an ordinary model puts the storm in one exact place and time, and 3 to 5 days out that is often the wrong one, while the ensembles' averages are smoother, and so is GraphCast, trained to keep its average miss small.

**It wasn't the weight or the piecing (description).** No other weight did better on both misses: 20% gave 0.585 and 0.889 against 0.583 and 0.881 at 10%, and more was worse. Half its hours came from a run 12 hours older than ours; with that half 12 hours *newer* instead, a head start no live forecast has, it read 0.8 and 1.8%, still under 2%.

**This fall, on today's Canadian (description; Nov 1 to Dec 28, 7 ten-day blocks, 16 big windows at our mountains).** All gauges 0.2 and 1.1% closer; our mountains 0.9 and 1.3% further off. By §105 that closes today's version too, until it has two winters. Its correction was learned on the old version, so this is a weak look.

**Limits.** §105, "Weak spots". NBM, which takes Canadian models in itself, wasn't in the test. Nothing here is about the Canadian's storm track, about days 1 and 2, or about its ensemble, which wasn't looked at (its past runs need a sign-up for the TIGGE archive).
**Closed.** The spring check of AI forecasts (§90) goes on without it. Code: `research/mountain_gem.py`; tables on `research-data`, `mountain-model/gem-result.md`; the pulled runs in the project's files, `mountain-model/`.

## Do AI forecasts bring mountain water closer, 3 to 5 days out? (PLAN §90; Dec 29 2026)
**What it changes for Aybars: nothing live yet, but better forecasts going in helped more than §89's terrain model did. Adding one AI forecast (Google's GraphCast) to ECMWF and GEFS made water 3 to 5 days out 3.9% closer on the average miss and 7.2% on the squared miss, where big misses count most. The reading is "Small but real": the bar for a proposal was 5% on both.
It is no big-storm finder: big windows caught went from 44% to 46%, which could be chance.** Water at gauges, not inches of snow; NBM was not in it. Rules reviewed and mended before any result; the weight picked on Jan to Apr 2022 and 2022-23; scored once (1d7e12d9). A second look at these winters, so ranges are 99%. Tables: `research-data` `mountain-model/ai-result.md`.

**The verdicts (finding, under §90's reading rules).** 818 gauges, winters 2023-24 to 2025-26, against the best of §89's four simple corrections of ECMWF and GEFS.

| Method | Days ahead | Reading | Average miss smaller by | Squared miss smaller by | Winters ahead | Big windows caught, method against the bar |
|---|---|---|---|---|---|---|
| **The mix: 60% ours, 40% GraphCast** | **3 to 5 (main)** | **Small but real** | 3.9% (2.4 to 5.4) | 7.2% (3.4 to 11.0) | 3 of 3 | 46% against 44% (-2 to +6 points) |
| The learned mix (trees) | 3 to 5 | Small but real | 5.0% (2.0 to 8.1) | 7.3% (1.6 to 12.5) | 3 of 3 | 46% against 44% (-4 to +7) |
| The mix | 1 and 2 | Dud | 1.0% (0.3 to 1.6) | 3.5% (2.1 to 4.7) | 3 of 3 | 53% against 52% (0 to +2) |
| The learned mix | 1 and 2 | Dud | 0.2% (-2.6 to 2.9) | 6.2% (3.4 to 8.6) | 2 of 3 | 53% against 52% (-3 to +4) |

**The one to use is the plain mix.** The trees did not beat it at days 3 to 5 (1.1%, -1.1 to 3.8; squared 0.1%, -3.3 to 3.1). So learning which model to trust in which setup, wind, season and spread added nothing we can show over always giving GraphCast 40%. They did beat their own twin without GraphCast, so the gain is GraphCast's.

**What §90 says follows:** GraphCast becomes an input of any later model; no proposal to run it beside our number.

**Why it helps (description).** It isn't the better forecast. Alone, corrected the same way, its squared miss is worse than ours (1.06 against 0.98) and its average miss about the same. It helps because it misses in its own way: its misses and ours line up at 0.79 at days 3 to 5, and at 0.88 at days 1 and 2, where it helps less.
The weight wasn't lucky: anything from 0.3 to 0.5 scored within 1% of the pick in the scored winters too.

**Our mountains (description; 48 gauges).** The mix: 4.9% closer (2.2 to 7.5), squared 7.0% (0.9 to 13.5), big windows 41% against 38% (-5 to +12). About the same as the West, so nothing special to them. All six of our gauges lean the right way, Snowbird least (2.4 and 1.5%).
The trees again look best there (8.5 and 9.0%), most at Berthoud Summit and Grizzly Peak, but the squared miss's range includes 0 (-2.2 to 19.2) and they call low at A-Basin and Copper (0.87 and 0.83 of the water; the mix 0.90 and 0.89). It is §89's lead again, on the same winters, not a second sighting.

**This fall (description; Nov 1 to Dec 28, ECMWF's newest version).** The mix was 2.8% closer, squared 6.3%, big windows 61% against 56%; at our mountains 3.9 and 7.7%.

**ECMWF's own AI model looks better still (description, one winter).** 2025-26, every factor learned from 2024-25 alone, so the bar is one plain factor. All gauges, days 3 to 5:

| 40% of the mix is | Average miss smaller by | Squared miss smaller by | Big windows caught (the bar: 52%) | Our mountains, average and squared |
|---|---|---|---|---|
| GraphCast | 2.6% | 6.4% | 55% | 4.5 and 10.3% |
| **AIFS Single** | **4.4%** | **9.1%** | 55% | 6.3 and 13.5% |
| Half of each | 4.1% | 9.1% | 56% | 5.9 and 13.0% |

One winter, and the weight was picked for GraphCast. But it points at ECMWF's AI model, whose ensemble we already read every day (the single run tested here is as free to read). Splitting the AI share between the two did no better than AIFS alone; giving them a bigger share together wasn't tried.

**Limits.** §90, "Weak spots". Three winters looked at twice. Our number at 3 to 5 days also leans on NBM and a forecaster's read, and neither is in the bar: this shows an AI model improves ECMWF plus GEFS, not that it improves our call.
The archive's GraphCast comes from five builds: the first made every run to April 2024 and gave 1.02 of ECMWF's water, the later four 0.94 to 0.97. A factor learned on one build is a little off on the next; which way that moved the mix isn't known.

**What Claude proposes.** Don't wait for a bigger model. Score the plain mix once more on Jan 1 to Apr 30 2027, which nobody has seen, with AIFS in GraphCast's place as the main one; the rules are in §90, "The spring check", fixed now. Its bar is lower than this test's (2% closer, not 5), on purpose and set after this result: §90 says why. If it holds, Aybars gets a proposal to run it quietly beside our number, which is also where it meets NBM. Code: `research/mountain_ai.py`; the pulled runs are in the project's files, `mountain-model/`.

## Can a model trained on every mountain gauge in the West bring forecast water closer? (PLAN §89; Dec 29 2026)
**What it changes for Aybars: nothing live, and no reason yet to build a bigger one. A model that learned from 818 gauges, with the ground around each, beat one correction number a gauge only a little at days 3 to 5: 2 to 3% closer, where 5% was the bar set before, and no clear gain in big storms caught. At days 1 to 2 it was no closer on the average miss.
At places it never saw it did 3% better than guessing from the neighbors, and worse than correcting with a long-term precipitation map (PRISM) that had already read most of those gauges. Knowing the terrain added almost nothing.** Water at gauges, not inches of snow. Rules reviewed twice and the settings picked on the first three winters before the scored ones were read; scored once (32da7184). Tables: `research-data` `mountain-model/`.

**The verdicts (finding, under §89's reading rules).** Winters 2023-24 to 2025-26, each forecast by what was learned from the winters before it. The bar is the best of four simple corrections. Ranges are 95%.

| Test | Days ahead | Reading | Average miss smaller by | Squared miss smaller by | Big windows caught, model against the bar | Against its twin without terrain |
|---|---|---|---|---|---|---|
| **A: known gauges, new winter** | **3 to 5 (main)** | **Tie** | 2.4% (0.6 to 4.4) | 3.4% (0.5 to 6.2) | 45% against 44% (-2 to +4 points) | 0.2% (0.0 to 0.5) |
| A | 1 to 2 | Dud | -0.7% (-2.7 to 1.3) | 4.6% (3.2 to 6.2) | 52% against 52% (-2 to +3) | 0.4% (0.2 to 0.5) |
| **B: new places, new winter** | **3 to 5 (main)** | **Dud** | -2.0% (-4.3 to 0.5) | -8.7% (-13.7 to -3.8) | 45% against 44% (-2 to +4) | 0.4% (0.2 to 0.7) |
| B | 1 to 2 | Dud | -3.6% (-5.8 to -1.3) | -0.6% (-3.8 to 2.7) | 52% against 52% (-2 to +3) | 0.7% (0.5 to 0.8) |

**What §89 says follows:** no proposal to run it beside our number (that needed a Win in A at days 3 to 5), and no graphics card (that needed a win "from terrain" in B).

**Big days (the catches are the finding; the rest describes).** Over all gauges neither the corrections nor the model picked out big windows clearly better than the raw forecast. One multiplier a gauge hardly can, since it leaves the order of that gauge's forecasts nearly as it was; the model could have, and didn't. At days 3 to 5 the raw forecast, every correction and the model each name 43 to 45% of them, at days 1 to 2 51 to 52%. On the days a big one fell, the model and the factors both had about 0.6 of it, the raw forecast 0.5.
Part of that is how such days are picked: when a number itself said big at days 3 to 5, a big one came 57% of the time, and the forecast was 9% over the gauges. So these corrections mend how much the forecast says on average, not which storm is the big one. Claude's guess is that the second has to come from better forecasts going in.

**What the simple factor already does (description).** At days 3 to 5 it takes 13% off the raw forecast's squared miss, but only 2% off its average miss, and brings total water from 0.85 of the gauges' to 1.06.

**Our mountains (description; 48 gauges within 40 km of the six).** The model was 5.8% closer in A at days 3 to 5 (2.8 to 8.7), 4.8% on the squared miss (-2.5 to 11.8), big windows 43% against 38% (-2 to +11 points): a Tie by the same rules, because the squared miss is under 5% and its range includes 0. The catches' range includes 0 too.
It is spread across the gauges: without Berthoud Summit, the best of our six (10 and 16%), it is still 5.7 and 4.6%. Phillips Bench shows nothing. The twin without terrain did as well or a little better there, so whatever helped is in the weather inputs (spread, the days around, temperature, wind, season), not the ground.
This fall, on ECMWF's newest version, the same gauges showed no gain in average miss (-0.4%, 20 big windows; days 3 to 5).

**Why it fell short, as far as this can tell (description).**
- *Whether more winters would help isn't known.* Its edge over all gauges at days 3 to 5 was 4.7, 1.5 and 1.0% in the three scored winters, while it had three, four and five to learn from. That doesn't point to more being better, but each winter differs and the first follows ECMWF's upgrade; at our mountains the squared miss went -1.8, +11.5 and +7.2%.
- *At a new place* PRISM, made from thousands of gauges, most of these among them, probably knows better how short the forecast runs than a guess from gauges 50 km or more away. That makes it an unfairly hard bar. **Against the fair one alone** (the guess from neighbors, looked at after the result) the model is 3.0% closer (1.0 to 5.2), 4.6% on the squared miss: still a Tie.
- *Scored again with the snowpack's gain counted where larger* (nothing refitted) the readings don't improve: A at days 3 to 5 falls to Dud (2.1 and 1.4%), B stays one.

**Settings.** Nine tries on 2020-21 to 2022-23 lay within 2.5% of each other; the pick was 31 leaves, 150 trees, speed 0.05, power 1.5. Those winters already hinted at this: 1.2% on the squared miss in A at days 3 to 5. The reviewer's dozen quick tries on the same winters found nothing much better: 1.6 and 3.0% at best among models that aim at the average.

**Limits.** §89, "Weak spots". One kind of model on one set of inputs: two coarse ensembles, no moisture, wind worked out from pressure heights. The trimmed bars inflate near-zero forecasts at days 1 to 2 and so score badly on average miss there; the best of the four is always used, so this can only have made the bar easier. It says nothing about PEAKS, whose own scores are
against NBM, NWS and single models, not against a factor like ours at each gauge. NBM was not compared (§89).

**What Claude proposes.** Stop here on terrain corrections made from these two ensembles, and don't run this one beside our number. The small lead at our mountains stays a lead: it was looked at beside the main result, one more winter at 48 gauges is too noisy to settle it, so no re-read is planned for its own sake. Try once more when something better can go in:
ECMWF's AI ensemble has two winters in the archive in May 2027 (§25). That test needs its own rules; the gauges, the ground, the scorer and these runs are ready for it, and the lead gets its second look there. Code: `research/mountain_model.py` (pull), `research/mountain_fit.py`; the pulled runs are kept in the project's files, `mountain-model/`.

## Utah's Little Cottonwood text files, and their open snow ratio model in Colorado (PLAN §93; Dec 30 2026)
**For Aybars: changes nothing today. Our own snow ratio at Alta stays; one map choice in Colorado needs a look (3, below).** The HRRR file's ratio is nearly the same as ours; the GFS file's is too fluffy. Rules and code were reviewed on another model and mended, then read once at 83157c3.

**1. The ratio alone, on the stake's own water** (finding for the GFS file, one winter; Collins, Jan 1 to Apr 30 2026, 10 storms, 28 days, 24.5" of water, 235.5" of snow)

| | Average miss a storm | All its snow over the stake's | Against ours (90%) | Reading |
|---|---|---|---|---|
| Ours (Utah's published formula with Alta's bend) | 3.1" | 1.05 | | |
| Utah's HRRR file | 3.9" | 1.10 | 25% larger (78% larger to 7% smaller), closer in 5 of 10 | CAN'T TELL; closed, since it says nearly what ours does (middle gap 6%) |
| Utah's GFS file | 7.2" | 1.29 | 130% larger (66 to 256% larger), closer in 3 of 10 | **FURTHER**; closed |

One storm, Feb 16 to 20 (53" at the stake, 68, 71 and 82" from the three), makes 47% of our whole miss, 46% of the HRRR file's and 40% of the GFS file's. The order of the three is the same with any one storm left out (added after the read).
Our ratio's level had been checked once on this winter before; theirs had not.

**2. The forecast, the 06z run for the next stake day** (14 storms, 31 mornings on which one of the four said 3"+; the stake got 234")

| Swap | Average miss a morning | Gain (90%) | Reading |
|---|---|---|---|
| Utah's HRRR file for HRRR's own snow, each averaged with NBM (**the one that decides**) | 2.8" to 3.0" | 6% worse (18% worse to 2% better) | CAN'T TELL: one more read on Apr 30 2027 |
| The same without NBM (description) | 3.0" to 3.3" | 8% worse (36% worse to 8% better) | CAN'T TELL |
| Utah's GFS file for NBM (description) | 3.8" to 2.5" | 33% better (14 to 49%) | CLOSER |

In all: NBM 284", HRRR 158", Utah's HRRR file 176", its GFS file 196". The last line is no reason to use the GFS file's ratio: on those mornings GFS had 16.4" of water against the stake's 24.6", so its fluffy ratio covers for missing water (water added up after the read). It is one winter, in which NBM ran high at the stake; it was named a description before the read.

**3. Their model for the whole country, in Colorado's mountains** (finding for the formula; 499 measured mornings, 15 volunteer observers at 7,900 to 9,600 ft, Nov 2022 to Apr 2024, HRRR's air; middle ratio about 13, average 14.1)

| | Average miss of the ratio | Average it says | Against one ratio for all (95%) | Reading |
|---|---|---|---|---|
| One ratio for all, about 13 to 1 | 3.45 | 13.2 | | |
| Their open model | 3.37 | 14.6 | 2% smaller (6% larger to 10% smaller) | Not shown to carry over; 18% closer than the formula (10 to 24%) |
| Their published formula, as the app has it | 4.09 | 11.5 | 19% larger (15 to 23%) | Does not earn its place |
| The formula with Alta's bend | 4.88 | 10.4 | 42% larger (34 to 50%) | Not shown to carry over |

- **What the formula's failure touches.** Past NBM the app gives each Colorado mountain as a share of its own usual, so a ratio that is too low everywhere cancels out. **The storm maps' ECMWF choice does show Colorado inches made with it** (`pipeline/app_bands.py`), so those may read low; by how much was not measured, since this test used HRRR's air at observers below the resorts. NBM, HRRR, RRFS and our own number there don't use it. With its level set by the other observers (added after the read) the formula is still 12% worse than one ratio and the model 6% better (3 to 9%).
- **Heavy or light:** of a heavy morning (under 11 to 1) and a lighter one, the model ranks the heavy one lower 66% of the time, the formula 63%, temperature alone 63% (a description; the app's word was not tested).
- **Jackson's valley** (one observer, 66 mornings; no reading): model 3.1, formula 3.7, that observer's own middle ratio 3.1.

**Limits.** Ten storms of one poor winter at Alta. The observers live in valleys and towns, lower than the runs; the formula was made for mountain sites and for GFS, and here it runs on HRRR's air (Utah's version fitted to HRRR, added after the read, is 8% worse than one ratio). Nothing here measures the ratio on a Colorado ski hill.
The set has no dates, so mornings of one storm count as separate at each observer.
Code: `research/utah_text_ratio.py`. The files as downloaded: the project's `utah-snow/` folder.

## Which findings never reached the forecast? (PLAN §94; Dec 30 2026)

**For Aybars: one should move a number.** In Colorado, three to eight mornings out, our snow number should start from 70% of the European ensemble and 30% of the American, not half of each. On six past winters that missed by less in every one, at all five resorts, and called more of the 6"+ and 12"+ storms right, the five taken together. It is small: 2% over all storms against the start as it runs today, 6% when the two disagree widely. Two more findings are worth saying in words. The rest were left out for a good reason or are already in use. **Nothing changes without his yes.**

He asked (Dec 29) whether "significant" findings had ended with no change that should have been one. Every reading on this page was set beside the rule cards, `pipeline/SCAN.md` and the code, and beside the rows the updates logged on December 29. Three findings had never had the test that would settle them. Rules and code were reviewed on another model and fixed before the one read (5fcc096c). In brackets: 95%.

**1. The European's weight in Colorado: "Give the European more" (finding).** Totals of 2 and 3 mornings at Steamboat, Winter Park, Copper, A-Basin and Snowmass, 21,715 totals in 94 ten-day blocks, winters 2020-21 to 2025-26, against the resorts' own reports.

| | The plain middle's miss | 70% European | The European alone |
|---|---|---|---|
| All five | 3.69" | **-3.0% (-3.9 to -2.1)** | -4.7% (-6.7 to -2.6) |
| Steamboat | 3.95" | -1.1% (-2.2 to 0.0) | -0.1% (-2.9 to 2.9) |
| Winter Park | 4.05" | -4.5% (-6.0 to -3.0) | -8.1% (-11.6 to -4.6) |
| Copper | 3.22" | -4.0% (-5.4 to -2.7) | -7.0% (-10.0 to -4.0) |
| A-Basin | 3.52" | -4.9% (-6.5 to -3.3) | -9.7% (-13.3 to -6.0) |
| Snowmass | 3.53" | -1.5% (-2.7 to -0.4) | -1.1% (-3.8 to 1.6) |
| The two far apart (2,936 totals, 85 blocks) | 4.74" | -10.4% (-13.0 to -7.2) | -17.1% (-23.6 to -9.2) |

- By winter: -4.8, -4.8, -2.6, -3.2, -2.4 and -0.4%. With each start's level evened, -2.5%, so it isn't won by being lower. 6"+ calls right: 7,744 to 7,851 of 10,903; 12"+: 1,076 to 1,143 of 3,558. Snowmass alone calls a few less right (2,022 to 2,009 and 363 to 353).
- **Against the start as it runs live** (Winter Park's east-wind cut and the split's rounding toward the European in; after the result, a description): -2.2% (-2.8 to -1.6) over all, 3.64" to 3.56"; far apart -6.0% (-7.9 to -3.8), 4.44" to 4.17". At Winter Park it holds outside the mornings the cut touches (-2.9%). **Last winter it gained almost nothing,** 0.4%, and nothing on splits.
- **Why it was missed:** §14 found the European's miss of the gauges' water 18% smaller than the American's in Colorado, but its proposal was about splits everywhere, where no single choice won. The Colorado part was written down as a description and got only the rounding.
- **More than 70% did better still** (80%: -3.1% against today's, all European: -3.7%), seen after the result. 70% was the figure fixed beforehand, so it is the one put forward; the European alone gets one read on April 30 (§94).

**When the American is the one with far more (a description, found after the result).** 1,601 totals in 67 blocks: today's start said 8.2" on average and 5.2" came. One report in six beat it, and 43% came in under half of it (a third or more in every winter, 34 to 66%). Against the 70% start it is one in four and 43%; least so at Snowmass (41% and 28%). Starting at the European's own number would have missed by 27% less (21 to 31). **Not put forward as a number:** it loses a third of the 6"+ storms called right there (555 to 372), the trade that turned down Steamboat's cut (§76). In words it is worth saying. §14 had seen the same at the gauges on Dec 22 (the American the nearest on 9 of 40 such storms at 3 to 5 days and 7 of 51 at 6 to 8, all six gauges) and it went nowhere.

**2. One European run far over our number: "Not by itself a reason to go up".** 304 totals in 27 blocks, two winters, where its number at Kuchera's ratio was 1.5 times ours and 4"+ over. Going halfway up to it missed by 15% more (-16 to +66).

| | We said | The run said | Came | Beat our number | Totals / blocks |
|---|---|---|---|---|---|
| All four resorts | 6.9" | 14.3" | 8.6" | 58% | 304 / 27 |
| Steamboat | 8.5" | 16.1" | 8.6" | 44% | 87 / 20 |
| Steamboat, the ensembles far apart too, as this week | 10.4" | 18.9" | 11.0" | 60% | 43 / 16 |
| Winter Park, Copper and A-Basin | 6.3" | 13.6" | 8.6" | 63% | 217 / 25 |

- *Winter Park, Copper and A-Basin:* a run like that leaned the right way more often than not, but it said far too much: halfway up missed by no less there either (4.54" against 4.31").
- **This is the answer to "why wouldn't 17 inches change our call" for January 2 to 4 (12z 12/29 run; ours 10").** The model isn't too snowy on average: over all storms its total at that ratio is about what Steamboat reports (§33). But when it stands far over the ensembles, it is that run which is usually off: at Steamboat as much as it said came 6% of the time. The European family already counts in our number, and part 1 gives it more: on the 00z 12/29 charts Steamboat would start at 12 to 13", not 11".
- *Beside, no reading:* a quarter of the run mixed into **every** start missed by 3.7% less (0.5 to 7.0), 3.2% (0.2 to 6.3) on top of part 1's weight, nearly all of it where the run was *lower* than our number (7.5%). Two winters, barely clear of 0: a lead, one read on April 30 (`TODO.md`).

**3. Jackson's lean with temperature: "Does not pass", narrowly.** Without the raise it was tied to, the odds score is a little under 1.0% better on 24 winters (-0.1 to 2.0); it had to be 1% or more with the range above 0, and fell just short of both, 0.5% on the older ones and 1.4% on the recent six. The number stays; April 30's grade of §46 stands. **The words are worth it:** §78 called this a miss of its own and `IMPROVE.md` said a brief may say so, but no card ever did, so no update has. Steamboat has had one since December 28. Calls of 6"+, first due 4 to 8 mornings out, 400 m above the stake:

| | Beat our number, older / recent winters | Half again as much or more | Under half | 12"+: we said / came, older | recent |
|---|---|---|---|---|---|
| Cold, -11 C or colder | 49% / 63% | 26% / 39% | 22% / 16% | 37% / 39% | 36% / 51% |
| Mild, -7 C or milder | 28% / 46% | 13% / 8% | 45% / 20% | 34% / 20% | 38% / 29% |

1,429 and 1,466 cold calls, 212 and 183 mild; older: 18 winters by a five-member stand-in, recent: six by our own start.

**4. Winter Park's windiest storms: "The words are offered" (a description).** From 16 knots at 10,000 feet over Steamboat, half again our number came 34% of the time against 22% on calmer days, 6"+ 30% against 21% (633 mornings, 74 blocks). I advise against a card: it moves no number, it is a third of all mornings, and three days ahead there is nothing to do with it.

**What else ended with "no change", and why that is right.**

| Finding | What became of it |
|---|---|
| Three models for the next morning; the middle on a split; Alta's start from the 15-day chart, warm storms apart; ranges that widen; the rest of a falling storm from NBM; Winter Park's east-wind half; Steamboat's mild and cold storms; Alta's ratio bend | **In use:** on a card, in the code, and in the December 29 rows where the storm called for it. Alta's chart start begins with the January 4 report |
| AI forecasts 4% closer at days 3 to 5 (§90) | Real and small, no clear gain on big days. Its spring check has a lower bar (2%), May 3 2027 |
| Alta big-day watch, a day or two out (§17) | Logged quietly by his choice, scored at 20 warnings or April 30 |
| Kuchera's ratio at Alta and Jackson | Would count a fix twice: the 15-day chart already raises the European's water there |
| Late winter at Alta (1.15), big storms at Jackson (0.95) (§78) | Gained nothing in inches; with nothing there, one find or more among the twelve looks comes up one time in four |
| A-Basin's number too high, 3 to 8 out (§76) | True, but a cut loses half of its few right 12"+ calls. A smaller part of it goes with part 1 |
| A mild-storm cut at Steamboat; east-wind cuts at Copper, A-Basin and Highlands (§76) | The miss shrinks and most right 6"+ calls go: words, not numbers |
| Levels for Snowmass, Highlands, Steamboat a day or two out (§76); Winter Park's 3 to 6" evenings (§87) | Measured on the NBM that was replaced in May 2026, though HRRR runs low at Snowmass too; Winter Park's rests on 18 evenings. April 30 |
| Jackson's 1.55 on an NBM of 6 to 12" | It passed its test, on that same old NBM and the resort's headline number, not Rendezvous Bowl's; it failed at Targhee. Closed unread December 26 on his yes: too few cases by April |
| Steamboat's northwest wind | Shows for the next morning (1.30), but goes with the cold: with cold held fixed nothing sure, and not in the older winters. The cold sentence covers it |
| Terrain model (§89); HRRR for the night before (§91); lookalikes for inches; storm centers | Tested, no gain or not shown. Closed |

**What could still be wrong.** All of these winters had been read before for near relatives. Six winters are few, and last winter showed little gain. The rebuilt charts take this fall's level for every winter. The computed start only: a call then moves for NBM, NWS and the forecasters, and that isn't graded here.

Tables: `research-data`, `left-out/` (`results.md`, `after.md`). Scripts: `research/left_out.py`, `pipeline/test_left_out.py`.

## HRRR's first hours at our mountains (PLAN §95; Dec 30 2026)
**For Aybars: a brand new HRRR run has too little water in its next few hours, at every mountain we ski, every winter. When it is already snowing, lean above what it says for them.** It is an average: any one storm can still come in under. No number, call or page changes. Rules and code were reviewed on another model and mended, then read once at commit 47637ea.

**1. The start is dry** (finding; 32 gauges within 40 km of Winter Park, Copper, A-Basin or Steamboat, six winters)

| Gauges near | How many | Hours 1 to 6 over the run before, same hours (95%) | Hours 1 to 6 over the gauges | Hours 7 to 12 | Hours 13 to 18 | Hours 19 to 24 |
|---|---|---|---|---|---|---|
| **Colorado, the four** | 32 | **0.75 (0.73 to 0.77): Dry start** | 0.74 | 0.99 | 1.01 | 1.01 |
| Winter Park | 17 | 0.76 (0.74 to 0.79) | 0.80 | 1.05 | 1.07 | 1.07 |
| Copper | 14 | 0.77 (0.74 to 0.80) | 0.84 | 1.10 | 1.11 | 1.10 |
| A-Basin | 12 | 0.77 (0.73 to 0.80) | 0.82 | 1.07 | 1.08 | 1.07 |
| Steamboat | 7 | 0.70 (0.68 to 0.73) | 0.57 | 0.81 | 0.85 | 0.86 |
| Alta | 14 | 0.80 (0.77 to 0.83) | 0.66 | 0.83 | 0.89 | 0.93 |
| Jackson | 3 | 0.82 (0.78 to 0.85) | 0.67 | 0.82 | 0.93 | 0.96 |
| All read | 413 | 0.74 (0.73 to 0.75) | 0.71 | 0.96 | 1.04 | 1.07 |

By winter, Colorado: 0.77, 0.80, 0.77, 0.74, 0.69, 0.73. Winter Park, Copper and A-Basin share gauges. Gauges catch too little in wind, so a run that matches them is still a little dry.
**Hour by hour, Colorado,** against the same clock hours six hours further out: 0.51, 0.63, 0.76, 0.82, 0.86, 0.89 (the dry hours, 1 to 6), then 0.93, 0.96, 0.97 and 0.98 to 1.01 from hour 10 on. Alta's first hour is nearly whole (0.92), its second 0.70.
The published study found 55 to 65% missing in the first hours and 25 to 30% later on; here it is about 26% and nothing. Its own gauges, winters and way of stringing the hours differ (it strung hour 1 of every run; our hour 1 is half dry).

**2. An older run knows no more** (Colorado: "The same"). With each brought to the right level, and the dry hours filled, the run six hours older missed by 3.0% more (0.1 to 6.0), 3.2% on the squared miss (12.0 more to 5.0 less), and was behind on both in four winters of five; it caught 56% of 923 big gauge days against 57%. Twelve and eighteen hours older were worse still.
So waiting for an older run isn't the mend. Read on its own, Winter Park is "The newest knows more" (the older run 4.9 and 10.3% further off); every other place is "The same". At Steamboat the older run leaned closer (11% on the squared miss, 0.9 more to 20.7 less): seven gauges, not a finding.

**3. Filling the dry hours: does not hold, by one point.** Each dry hour divided by its share in the winters before came within 10% of the older run's total in four winters (1.02, 0.95, 0.92, 0.96) and not in 2024-25 (0.89). Unfilled, those five were 0.80, 0.77, 0.74, 0.69, 0.73. So a fixed fill takes most of the shortfall away and tends to leave a little.

**What follows, by the rules:** the third line of §95: a caution, no number changed. The alarm's replay was tied to the fill holding; Claude proposes it all the same, as a test only, and Aybars decides, because the filled hours were 11% short in their worst winter and the unfilled ones 20 to 31% short in all five.
**What it touches (worked out from the table, not tested).** Of the 12 night hours the 4 am alarm takes from HRRR, eight are hours 1 to 8 of the 00z run and four are hours 1 to 4 of the 1 am run. With Colorado's shares that half would hold about 76% of its water. It is averaged with NBM's, so the night's sum would be about an eighth low if NBM's is right. **Replayed the same day (§96, below): filling them in changed nothing that matters.**

**Limits.** Water at sheltered gauges, not snow on a stake; HRRR's own snow was not read. Only the four long runs a day; the 1 am run is a short one and is taken to start the same way. NBM's own first hours were not looked at. The nearest cell in place of the 3 by 3 mean gives the same readings throughout.
Code: `research/hrrr_first_hours.py`. The runs read: the project's files, `mountain-model/first-hours/`.

## Would the 4 am alarm have pointed at more surprises with HRRR's dry hours filled in? (PLAN §96; Dec 30 2026)
**For Aybars: no. Leave the alarm as it is.** HRRR's snow does run about a quarter short overnight at your five Colorado mountains, but filling it in found none of the 12 surprises the alarm still passes over. This closes it.
A lead at most, whichever way it had come out: it ran past §95's own stop (the fill was 11% short in one winter, 10% allowed), on the coordinator's word and not Aybars's. Rules and code were reviewed on another model, then read once at commit aa9a2c7.

| Four winters, 496 mornings nobody had called | Nights | Surprises pointed at, of 39 |
|---|---|---|
| The live hint as it is | 68 | 27 |
| **HRRR's dry hours filled** | **70** | **27** |
| Nothing filled, the runs' line lowered from 0.67 to 0.65 of the bar | 70 | 27 |

**Reading: No help.** The two nights added were both Steamboat (Mar 29 2024, 3.9 to 4.3"; Nov 26 2024, 4.0 to 4.6") and no mountain reached its bar on either.
- **Why so little (looked at after the reading):** the hours in question are a small part of the alarm's number. Where its runs said 2" or more for a mountain they said 3.5" on average; HRRR's own night was 1.0", and half of that counts (worked out beside the script, checked by the reviewer). The fill added 0.1" in the middle case and 1.0" at most.
- **The runs alone at the full bar (§81's rule 1):** 10 rings and 6 right, from 8 and 5. Its rule 4 and its fair figure (10 of 39) did not move.
- **HRRR's own snow is short like its water** (forecast against forecast, six winters, §96's table): the 00z run to 1 am holds 0.70 to 0.89 of the run before's snow for the same hours, the 1 am run's four hours 0.51 to 0.78. Steamboat is the driest at 0.69 and 0.53.

**What stands:** §95's caution. It matters where a new HRRR run's next few hours are read by themselves, as on the page of hours. What is left of a falling storm starts from NBM (`pipeline/rest_of_storm.py`), except tomorrow's report at five resorts, which starts from the average of NBM, HRRR and Utah's RRFS (`pipeline/three_way.py`). There the dry hours are at most a quarter of the day in one model of three, so likely about 2% of the number; not tested.
**Limits.** Only 12 surprises were left to find. The report stands for the stake. One pair of shares for all five mountains; Steamboat's own would add more there, and wasn't tried.
Code: `research/alarm_filled.py`. What it fetched: `research-data` `surprise-alarm/filled.jsonl.gz`.

## Do the Weather Service's written peak forecasts bring our snow number closer? (PLAN §97; Dec 30 2026)
**For Aybars: at Alta yes, every winter, tomorrow and two mornings out. At Jackson and in Colorado it makes no difference.**
Rules and code were reviewed on another model, then Alta and Jackson were read once at commit ea806339 and Colorado, whose reports are private, once at 789ee95 the same morning, with the code unchanged. Both of Alta's answers pass, so neither is one alone of six.

| Mornings we or they said 2"+ | | Mornings | Fell | We said | They said | Our miss | With them in | Change (95%) | Winters better | 6"+ right, ours and with them | |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Alta** | next morning | 246 | 8.0" | 7.0 | 8.2 | 3.67" | 3.44" | -6.3% (-9.7 to -2.5) | 4 of 4 | 66%, 70% | **TAKE THEM IN** |
| | two mornings out | 264 | 8.0" | 7.1 | 7.3 | 4.16" | 3.75" | -10.0% (-14.6 to -5.1) | 5 of 5 | 58%, 62% | **TAKE THEM IN** |
| **Jackson** | next morning | 254 | 5.5" | 4.7 | 6.7 | 2.52" | 2.50" | -0.5% (-6.1 to +5.3) | 2 of 4 | 56%, 57% | NO CHANGE |
| | two mornings out | 273 | 5.8" | 4.4 | 6.1 | 2.99" | 2.93" | -1.9% (-6.8 to +3.0) | 3 of 5 | 43%, 47% | NO CHANGE |
| **Colorado, all five** | next morning | 933 | 4.3" | 3.9 | 4.6 | 2.09" | 2.07" | -0.5% (-2.7 to +1.7) | 3 of 4 | 41%, 42% | NO CHANGE |
| | two mornings out | 1,109 | 4.1" | 3.8 | 4.1 | 2.35" | 2.31" | -1.6% (-3.3 to +0.3) | 4 of 5 | 33%, 33% | NO CHANGE |

- **It isn't only the level:** with both numbers' levels evened, Alta's gain is 7.6 and 12.0%.
- **By itself** the Salt Lake office missed by 17% less than NBM's newer 12z run the next morning and 12% less than its 06z run two mornings out, closer in every winter. Riverton at Rendezvous missed by 18 and 9% *more* than NBM, in every winter: it says 6"+ far more often (121 mornings against NBM's 74, 81 of them right against 59).
- **We say 3 to 5" and they say 6"+.** Alta, next morning: 6"+ came on 16 of 21, against 37% of mornings at the same inches from us: passes, but alone of the six, so it is A LEAD and no card. Alta, two out: 15 of 18, TOO FEW. Jackson, 12 of 33 and 21 of 40, and Colorado, 31 of 88 and 35 of 77 (against 34 and 33%): NOT A REASON BY ITSELF.
- **In Colorado the Denver office by itself** missed by about 3% more than NBM at both leads (ranges across zero). At A-Basin, with Loveland Pass, by 11 and 9% more.
- **Winter Park, with Berthoud Pass, is a lead:** with them in the miss was 4.6% smaller at both leads (2.38 to 2.27", 2.65 to 2.53"), in 4 of 4 and 4 of 5 winters, and the next morning they say 6"+ more often (45 mornings against NBM's 26; 28 and 20 of them right; it came on 60). One place of five, looked at beside the reading, and a tenth of an inch: nothing to act on. On Apr 30 it is read alone. The next morning in Colorado, taking them in helped most at Winter Park and Copper and hurt at Steamboat (5.8% more, in all four winters), whose report is mid-mountain and whose start already runs high.
- **Denver's low to high end,** both halves added: at Snowmass the report came in *over* the high end on 45% of mornings the next day and 49% two out, at Winter Park on 31 and 35%; at Steamboat and A-Basin on 13 to 26%.
- **Riverton's low to high end,** both halves added (3 to 9" on average): the report landed inside 69% of the time the next morning and 64% two out; over the high end 16 and 23%.

**Looked at after the reading, so no rule (Alta):** where they stood 5" or more *above* us, the snow came in much nearer ours: we said 10.7", they 19.9, 12.9 fell (19 mornings; two out 11.9, 19.6, 14.4 on 16), theirs the closer on 13 of 35. Where they stood 5"+ *below* us, they were closer on 15 of 19. On the biggest calls, 18"+ with them in, both run high: about 21" said, 17.5 fell the next morning (19) and 14.7 two out (18). So they are a voice in the average, never a reason to go all the way up to theirs.

**This December, forecasts only (no report read):** with them in as a fourth voice beside NBM, HRRR and Utah's RRFS, Alta's next-morning start would have moved by 0 to 0.9" on its storm mornings, always down or level: Dec 16 2.1 to 1.7, Dec 22 7.8 the same, Dec 23 7.3 to 7.0, Dec 26 4.5 to 3.7, Dec 31 6.4 to 5.5.

**Proposed to Aybars:** Alta's start takes the Weather Service in, for tomorrow and for two mornings out, as a trial to Apr 30 2027. Jackson stays as it is. Aybars said yes the same day (PR 464). Colorado, read after that, stays as it is too.
**Limits.** The old NBM (version 4); today's is version 5. Utah's RRFS wasn't in the past start, so live they'd be the fourth voice of four. Alta's point moved from 8,900 to 9,800 ft in 2024-25. Four and five winters.
Code: `research/nws_peak_grade.py`.

## Are Colorado's odds of 6" and 12" honest, and do odds learned from past storms beat them? (PLAN §99; Dec 30 2026)
**For Aybars: no, and yes. The odds that need mending most are for the next morning.** When the number for tomorrow is 3 to 5", our formula gives 6" a 5 to 30% chance; it came 23 to 45% of the time. Odds learned from past storms say 20 to 40%, and score better in all four winters. For storm totals 3 to 8 mornings out the gain is small but there in all six winters: 12"+ was said too often, and the ranges can be about 3" narrower at the top. **Nothing changes without Aybars's yes.**

Rules and code were reviewed on another model, mended and committed before the one read (d79bafa). In brackets: 95%.

**The readings (findings), as the rules set out**

| | Storm totals, 3 to 8 mornings out | The next morning, said the afternoon before |
|---|---|---|
| Calls / ten-day blocks / winters | 23,880 / 94 / 6 | 857 / 71 / 4 |
| Today's odds of 6"+ | said 45%, came 47%: **Not settled** | said 27%, came 35%: **Too low** |
| Of 12"+ (next morning: 10"+) | said 19%, came 15%: **Too high** | said 13%, came 10%: **Too high** |
| **The learned odds** | **Use the learned odds** | **Use the learned odds** |
| Odds score, better by | 1.2% (0.3 to 2.3), 6 of 6 winters | 6.7% (3.4 to 9.7), 4 of 4 |
| They said | 47% and 16% | 34% and 11% |
| The range, most likely 6"+ | **Use the learned range**, score 5.9% better (2.1 to 9.8) | **Use the learned range**, 10.0% (5.4 to 14.4) |
| Over the top / under the bottom, today's | 4% / 9%, *Too high* | 5% / 21%, *Too high* |
| The same, learned (10% each is right) | 8% / 11%, *About right* | 7% / 12%, *Not settled* |
| Average range, today's and learned | 2.6 to 19.3"; 3.0 to 15.9" | 5.5 to 13.8"; 4.4 to 12.7" |

- **The members' disagreement adds nothing** (-0.1%, and 1.0%, -0.8 to 2.7, for NBM beside HRRR). A wide ensemble didn't mean wider odds here once the size of the number and the days ahead were known.
- **The plain share of members past a line, as most apps show it, is no better than our formula** (0.4%, -1.0 to 1.9).

**What it would look like.** The chance of 6"+ for the next morning, today's formula and learned (`after.md`):

| Most likely | 2" | 3" | 4" | 5" | 6" | 8" | 10" |
|---|---|---|---|---|---|---|---|
| Today's | 5% | 5% | 10% | 30% | 50% | 80% | 90% |
| Learned, all winters | 10% | 20% | 30% | 40% | 50% | 70% | 80% |
| Came (calls) | 13% (246) | 23% (163) | 26% (125) | 45% (99) | – | – | – |

**Trying to break it** (after the result, descriptions).
- *Is it the NBM that was replaced in May?* No: started from HRRR alone, unchanged in these winters, the next morning's gain is 8.4% (4.6 to 11.7), 4 of 4.
- *Is it our narrow habit for the next morning (0.6 to 1.5 times, from 5 rows of one day)?* Partly. Against wider habits the gain is 3.0 to 4.7%, still clear of 0 and 4 of 4 at each width tried.
- *Is it one mountain?* Winter Park and Snowmass carry much of the next morning: 6"+ came there on 43% of these calls where today's odds said 21%, and even the learned ones say only 30%. At Steamboat, Copper and A-Basin together the gain is 2.6% (-2.6 to 6.9), 2 of 4: a lean. **At A-Basin the learned odds run 10 points too high** (30% said, 20% came), as they leave the mountain out on purpose.
- *Storm totals:* without A-Basin the gain is 0.5% (-0.1 to 1.2), so much of it is A-Basin's high level (§76). In the last two winters 0.9% (-1.1 to 3.1).
- *Is it only that "6 inches" on a report may be 5.5?* No: asking the formula for half an inch less leaves the gain about where it was (6.9% and, for totals, 1.6%, -0.1 to 3.3).

**What it says and doesn't.** The clearest fault is the next morning's: too sure that a 3" call won't make 6". It grades the number a call starts from and a rebuilt range, not our calls. These winters were read many times before, though never for this. Mountains share storms. Steamboat's report is mid-mountain and we forecast its summit, so its odds up top should be better than these. 18" came less often than said (5% against 9%) and 24" as well; those lines weren't graded.

**A lighter way does as well: change only the range** (`lighter.md`, tried after the result). Put in the learned range, its low held to 1", and let the formula in use make the odds from it. Against today's that passes the same five marks on both kinds of call: 1.3% (0.8 to 1.8), 6 of 6 winters, and 5.3% (3.3 to 7.0), 4 of 4. The learned odds themselves are no better than that (-0.1%, -0.7 to 0.6; 1.5%, -0.4 to 3.3). That points at the ranges more than the formula. The app, the updates and the grading then need no second kind of odds. For the next morning it says 6"+ 32% where 35% came (today's 27%); on calls of 3", 16% where 23% came (today's 5%). Without A-Basin the storm totals keep their gain (1.1%, 0.6 to 1.6). For A-Basin's next morning it scores no better (-1.8%, -7.6 to 2.4), so that one is left as it is. Storm totals under 6" gain on the odds and not on the range's own score (-0.6%, -2.2 to 0.9). **Its cost:** over all storm totals the range's own score gains 1.8% (0.2 to 3.4), under the 3% the rules asked of a new range, which were set for 6"+ calls first due 4 to 8 out (there the learned range passed at 5.9%). And first due 7 or 8 out, 18% of reports come in under its bottom (today's 9%; 10% is right), because a low of 0 is held to 1" so the call keeps its odds. Leaving A-Basin's next morning out was also chosen after the result.

**Proposal, Aybars decides.** In Colorado the range starts from past storms: totals of 2 or 3 mornings first due 3 to 8 out, and the next morning (not at A-Basin). The odds follow from it as they do now. No most likely number and no call moves by itself. Read again on April 30 2027 on this winter's own calls.
Tables: `research-data`, `colorado-odds/`. Code: `research/colorado_odds.py`; it needs the private reports.

## Does Colorado's range mend tomorrow's odds at Alta and Jackson too? (PLAN §100; Dec 30 2026)
**For Aybars: not shown by the rules, so nothing changes. What it did find: tomorrow's small numbers there, 2 to 5", ran low in these four winters, so 6"+ came more often than we'd have said, and a better range mends only part of that.** 6"+ came 53% of the time where a range like ours says 38%. The gap was smaller in the last two winters (41% against 36% in 2025-26), and the NBM was replaced in May, so this winter's own reports have to say whether any of it holds.

392 calls of 2 to 15" in 60 ten-day blocks (Alta from the average of NBM and HRRR, holding 23 of the board's 24 hours; Jackson from NBM alone), winters 2022-23 to 2025-26, rules and code reviewed on another model and mended before the one read (261651d). In brackets: 95%.

| | 6"+ said, narrow habit / wide / Colorado's range | Came | Colorado's range, odds score better than the narrow habit's | than the wide one's |
|---|---|---|---|---|
| Both (392) | 38% / 37% / 41% | 53% | 5.9% (3.9 to 7.8), 4 of 4 winters | 2.9% (0.9 to 4.6) |
| Alta (191) | 41% / 39% / 43% | 58% | 4.6% (1.6 to 7.3) | 2.2% (-0.4 to 4.8) |
| Jackson (201) | 35% / 35% / 39% | 49% | 7.5% (4.1 to 10.3) | 3.7% (0.4 to 6.6) |

- **Colorado's range: Not shown.** It passed every mark but one: on calls of 6"+ it did worse than the narrow habit (at 9 to 15", 6.0% worse, 1.4 to 10.8), because it reads lower there and more fell. Against the narrow habit the gain is all in calls of 2 to 5".
- **Taught here instead: Not shown**, on the same mark, though it beat Colorado's by 3.5% (1.0 to 5.5). A lead at most.
- **6"+ was said too seldom with every range tried.** 12"+: not settled.

**After the result, descriptions** (`after.txt`). On these calls Alta's reports added up to 1.31 times the number and 61% beat it (Jackson 1.13 and 53%), most on calls of 2 to 5" (1.63 and 1.36) and little or none on 6"+ (1.19 and 1.00), and less in the last two winters (Alta 1.18 and 1.11, Jackson 1.01 and 0.93) than in the first two. Alta's missing hour adds a little to its figure. At Alta HRRR is the low one (reports 1.60 times its snow, NBM 1.12). **Even so the average is a good start at Alta** (none was tested at Jackson): over 226 Alta mornings of any size where either said 2"+, it missed by 3.55" against NBM's 4.21", 16% less (8 to 23), and in all four winters; HRRR alone 3.81". A fifth added to it brought the total near right (8.8" for 8.4") and the typical miss up (3.70"), so don't raise it.

**What it says and doesn't.** A small number for tomorrow left more room above it than our ranges gave. The live average has Utah's RRFS in it as well, and a new NBM; neither was tested. Mornings over 15" were left out. The winters were read before, and "Not shown" was likely even for a right range (§100).

**Next:** April 30 2027, the same two questions on this winter's own next-morning numbers at both places (`TODO.md`).

## NBM's first hours at our mountains (PLAN §101; Dec 30 2026)
**For Aybars: NBM doesn't have HRRR's fault. Its first six hours hold 94% of the snow its earlier run had for the same hours, where HRRR's hold about 75% of the water.** Tomorrow's number on our NBM page did sink a little through the day this fall, by about 9% from morning to evening, but on so few storms that the truth could be 21% less or 6% more. Nothing changes.
Rules and code were reviewed on another model and mended, then read once on the rules of commit 7dec925. In brackets: 95%.

**How our page is put together (checked, not known here before).** Every hour of the day already past is the first hour of the NBM run that began as it did. By 7 pm that is 12 of tomorrow's 24 hours, by 11:30 pm 18.

**1. The start: Neither dry nor wet** (hours 1 to 6 over the run before's hours 7 to 12, the same hours of weather)

| | This fall, version 5, the one we use | Four winters, version 4 |
|---|---|---|
| **Colorado, the five** | **0.94 (0.87 to 1.00): Neither** | 1.01 (1.00 to 1.03) |
| Steamboat | 0.92 (0.83 to 0.99) | 1.01 (0.99 to 1.02) |
| Winter Park (Berthoud Pass) | 0.96 (0.90 to 1.02) | 1.01 (0.98 to 1.04) |
| A-Basin (the tunnel) | 0.90 (0.80 to 1.02) | 1.02 (1.00 to 1.05) |
| Copper (Vail Pass) | 0.94 (0.84 to 1.00) | 1.01 (0.99 to 1.04) |
| Snowmass | 1.00 (0.92 to 1.08) | 1.02 (1.00 to 1.05) |
| Alta | 0.98 (0.94 to 1.03) | 0.98 (0.96 to 1.00) |
| Jackson | 0.89 (0.81 to 0.97) | 0.93 (0.92 to 0.95) |

The old NBM was level in Colorado in all four winters (1.01 to 1.02). The new one's very first hour reads 0.89 (0.77 to 0.99), hours 2 to 6 0.92 to 0.97. Without the snowiest ten days: 0.94 (0.85 to 1.02), still Neither. Jackson starts a little short in both versions.

**2. Tomorrow's number through the day: Unclear** (this fall, 89 days, over the morning run's hours 7 to 30)

| | 12z run | With the 18z run | **Evening page, about 7 pm** | Late page, 11:30 pm | Evening page, no first hours in it |
|---|---|---|---|---|---|
| **Colorado, the five** | 0.95 (0.89 to 1.00) | 0.92 (0.82 to 1.02) | **0.91 (0.79 to 1.06): Unclear** | 0.86 (0.73 to 1.00) | 0.97 (0.87 to 1.08) |
| Alta | 0.95 (0.86 to 1.01) | 0.96 (0.86 to 1.06) | 0.94 (0.85 to 1.08): Unclear | 0.90 (0.82 to 1.04) | 0.92 (0.87 to 1.01) |
| Jackson | 0.95 (0.91 to 0.99) | 0.95 (0.91 to 1.00) | 0.90 (0.82 to 0.98): Pulled down | 0.85 (0.74 to 0.99) | 0.98 (0.91 to 1.04) |

- **Is it the first hours?** By the marks they carry it: the evening page over the same page with no first hours in it is 0.94 (0.88 to 0.99) in Colorado, about two thirds of the sag, and the late page 0.89 (0.81 to 0.95, the reviewer's sum). A lead only: without the snowiest ten days the evening page still reads 0.91 (0.75 to 1.10), but the tie to the first hours no longer shows (0.95, 0.86 to 1.01).
- Jackson's "Pulled down" is one of seven places printed beside the one that decides, so it is not a finding.
- **It is a handful of storms.** Eighteen of the 89 days had an inch a mountain or more. The evening was lower on 14 of those 18 and in six of the eight ten-day spans with snow. The most went in Oct 31 to Nov 19 (16.2" a mountain in the morning runs, 11.5" by evening), then Dec 20 to 29 (9.6" to 7.6"); from Nov 30 to Dec 19 the evening said more.

**3. Beside the reports (a description; NBM read at the resorts here, not the passes).** Dec 12 to 29, 46 resort mornings in Colorado with an inch or more: the evening page missed by 1.61" on average, the same page with no first hours by 1.70", the morning run by 1.71". So a mend would not have helped here.
**A lead, found on the way: NBM the morning before said well under what fell.** 0.57 of the five Colorado reports together (80" of 140" over every morning held). One morning weighs a lot: 0.66 without Dec 15, 0.65 without Steamboat's summit (0.43 on its own; Snowmass 0.83). Low at Alta (31" of 58") and at Jackson (40" of the 50" at Rendezvous Bowl, of 59" on the resort's headline) too. It is 18 mornings and a few storms. The number was as low in the morning as in the evening, so it is not a first-hours fault. The Dec 22 check had 0.73 since November 1. Not a factor to use; read again on a date (`TODO.md`).

**What follows, by the rules:** the fourth line of §101: recorded, closed. No mend is tested. "Unclear" leaves room for a sag of a fifth, so the same script is run once more on the whole winter (`TODO.md`, Apr 30; added after the read, not one of §101's lines).
**Limits.** Nine ten-day blocks of one fall, so the ranges are rough. The passes stand in for Copper, A-Basin and Winter Park. What Open-Meteo puts in past hours was checked at Alta alone, on nine wet hours of three days.
Code: `research/nbm_first_hours.py`. The runs read: the project's files, `mountain-model/nbm-first-hours/`.

## Does Vernier's 100 m wind and temperature beat ours? (PLAN §102; Dec 30 2026)
**For Aybars: not for wind on top, so the summit wind, the wind loading and the calls stay as they are.** It does know the temperature on top better, by about half a degree, and the wind lower down better at Alta's and Jackson's stations, which it may have learned from. By the rules both are put to Aybars; Claude advises against building either now.
Vernier is Ai2's open model that sharpens HRRR to 100 m. HRRR's 00z run, January to April and November to December 2026, months it never learned from. Rules and code were reviewed on another model and mended, then read once at 94eac5a (the group forecast at 41b5e06).

| Question | Average miss, Vernier | Ours | Vernier's gain (90%) | Closer at | Reading |
|---|---|---|---|---|---|
| 1. Wind on top in storms, as it comes | 5.9 mph | 5.4 | -9% (-18 to -1) | 3 of 9 | No real difference |
| 2. The same, each with its own factor a mountain: single forecast | 5.1 | 5.4 | 6% (2 to 10) | 7 of 9 | No real difference, so the group was run |
| **2. By a group of 8 of the makers' 64 members: decides** (every third hour) | **5.5** | **5.4** | **-2% (-8 to 2)** | 5 of 9 | **No real difference** |
| 3. Hours of 25+ mph: both, over either | 0.35 | 0.39 | | 2 of 9 | Not settled ("Worse" with every zero dropped) |
| 4. Direction within 45 degrees | 91% | 91% | 0 (-1 to 1) | 3 of 9 | No real difference |
| 5. Wind down the mountain in storms | 3.2 mph | 4.8 | 33% (25 to 40) | 6 of 7 | **Better** |
| 6. Temperature on top, lift hours, one shift a mountain | 1.8 F | 2.2 | 19% (13 to 24) | 9 of 9 | **Better** |
| Feels-like on top, each day's middle value (no say) | 3.3 F | 4.0 | 18% (12 to 23) | 9 of 9 | |

24 to 49 storm days and 153 to 512 storm hours a top; Collins left out (11 days). Dropping every zero changes no reading but the third's. As it comes, with no shift, temperature is 2.1 against 2.4 F: Better, but not without Copper's old warm thermometer.
- **By mountain, question 2 (single forecast):** closer at Copper (3.8 against 4.9 mph), Snowbird (6.9, 7.9), Steamboat (3.0, 3.8) and Jackson (4.1, 4.7); further at Winter Park (6.6, 5.6) and Alta (6.2 against 6.0, where ours is the University of Utah's own forecast). At the three tops it never learned from, 4% (-4 to 9).
- **It reads strong wind low, as its makers say.** As it comes, 17 mph low where 35+ was measured (ours 8.5 low); with the factors, 13 and 10. Snowbird and Jackson need its wind raised by 49 and 42% to match.
- **The group was a small one:** 8 members, as §102 fixed, where its makers run 64. With the factors it did worse than the single forecast (4% on the same hours, group -2%); as each comes it was about 3% closer than it (-1 to 6). The reviewer ran all 64 on 54 station-hours: with the factors, 7% closer than the 8 (4 to 10), which on the whole record would put the group about level with the single forecast, an estimate, and still short of the bar. No slip was found in the run against the makers' own code, and its hours line up.

**Looks taken afterwards (`research/vernier_after.py`), no say:**
- **Down the mountain, most of the win is at stations it may have learned from.** Alta and Jackson: 49% (42 to 58). Snowmass and Highlands, which it never did: 8% (-12 to 22), not shown. The slopes between stations, which are what a map is for, are the second case. Give ours one factor a spot and Vernier's gain is 8% (4 to 12): it knows each spot's usual level more than which hours blow.
- **Temperature: a mend of our own doesn't get there.** A line fitted a station, with the hour of day, takes ours from 2.2 to 2.1 F; Vernier stays 15% closer (11 to 20). Hours off by 5 F or more: 4% against 8%, of 4,569. **It holds where it never learned:** at A-Basin, Snowmass and Highlands 1.8 against 2.3 F with the shift, 21% (12 to 29), all three. Without the shift it is no closer there (2.6 against 2.3; A-Basin 3.6 against 2.5), so a trial needs one learned at each mountain.
- **One fall-off for every mountain is wrong both ways.** Our rule has Jackson's three lower stations at about 10 mph where 4 to 8 was measured, and Elk Camp at 5 where 10 was. A factor from the mountain's other stations helped at all three Jackson spots (5.7 to 3.1, 4.3 to 3.5, 5.3 to 3.2) and hurt at Snowmass's two (4.0 to 11.5, 5.2 to 5.7).

**What follows, by the rules:** 2 is not better: wind on top is closed. 5 and 6 are: a trial of each is put to Aybars with a past storm drawn both ways (Snowmass, Feb 17 to 18 2026: project files, `vernier/snowmass-both-ways.png`). Claude's advice is to leave both. The temperature gain is real and cheap to run (a minute or so an update, reviewer's estimate), but it is half a degree on average, and Claude's judgment, not a measurement, is that this rarely changes a ski day and isn't worth another model to keep running. The fall-off win isn't shown where the map needs it. Look again only if its makers release a new one.
**Limits.** One 100 m square for a summit; iced hours, likely the windiest, are lost; one winter's end and the next one's start; one run a day. Bridger and Teton Top have November and December only. Stations, not snow: nothing here says how a slope loaded.
Code: `research/vernier_wind.py`; the model is run by `research/vernier_run.py`. Numbers at each station and hour: the project's files, `vernier/`.

## Where the forecasters moved our numbers, Dec 14 to 30 (PLAN §103, part A; Dec 30 2026)
**A description of 17 days, no test.** Rules: section 103, written after the updates' lines were read and before any change here was set beside a report. No miss is worked out: our record opens Feb 10.

**How many.** 87 times a storm number of ours changed between two updates (same resort, same report mornings, all ahead; seven resorts). "Moved the call" names a forecaster in 12. Three more aren't such rows: a first number (Dec 14, Alta), a storm already falling (Dec 20, Jackson) and a change of call (Dec 22). The older count, "8 of 28", was Alta's and Jackson's alone, to about Dec 26; the same eight come out here (marked 8).

| Day | What moved | Who, and what the post said | Also up or down that day | Brought |
|---|---|---|---|---|
| Dec 14 (8) | Alta, Dec 22 + 23: 10 to 15" the day before, to 6" | Evan: "one-off", fights high pressure, dry 15 days | NBM about 10"; Utah's charts stale. **Past the models** | setup |
| Dec 17 (8) | Jackson, Dec 19 to 23: 15 to 11" | Alan: 4 to 8" down to 2 to 6" for the first part | both ensembles down 2", Riverton farther north | amount |
| Dec 18 (8) | Jackson, the same: 11 to 12" | Alan: back up, 3 to 8" | NBM 14 to 18" | amount |
| Dec 19 (8) | Alta, Dec 22 + 23: 18 to 16" | Evan: each run a bit drier | European 14 to 12", Salt Lake's grid down | model |
| Dec 20 (8) | Jackson, Christmas: 9 to 12", and WATCH | Alan: a good signal, moist air into cold; no number | Riverton's grid doubled, NBM up 1" | setup |
| Dec 20 (8) | Jackson, Dec 21 to 23: 11" (four mornings, one gone with 1") to 5" | Alan: Monday 2 to 6" down to 2 to 4" | NBM, both ensembles and Riverton 6.5 to 13". **Past the models** (with the bowl's low reports) | amount |
| Dec 21 | Snowmass, Dec 22 + 23: 10 to 11" | Sam: up to 6 to 12", 10 to 14" in play | ensembles 11 to 12"; NBM down to 11" | amount |
| Dec 22 (8) | Jackson, Christmas: WATCH to SKIP, number held | Alan: a warm-up after it, so no last good day | third look under the bar, Riverton's grid down | setup |
| Dec 23 (8) | Jackson, Christmas: 12 to 10" | Alan: 4 to 12" down to 4 to 10" | NBM, both ensembles, Riverton's grid down | amount |
| Dec 27 | Alta, Dec 31 + Jan 1: 7 to 8" | Evan: 6 to 18" up high, from three models | NBM 7 to 14" | amount |
| Dec 28 | A-Basin 7 to 8", Copper 6 to 7", Jan 2 to 4 | Seth: the low farther north; Joel: double digits | NBM up 1.5" at both | setup |
| Dec 29 | Jackson, Jan 2 + 3: 5 to 4" | Alan: weaker, farther south | American family down 2" | setup |
| Dec 30 | Steamboat 9 to 10", Snowmass 6 to 7", Jan 2 to 4 | Joel: a west wind suits both; Sam: 5 to 10", room above | NBM up 1.5" and 0.7" | setup |

**What it shows**
- **In all 12 number changes the models had moved the same way or held the new number already,** so what the post added can't be told from the record. Two of the three listed apart took us past everything else we had: Alta Dec 14, which was back to 15" a day later when Utah's charts returned, and Jackson's falling storm Dec 20.
- **At Jackson it is one person:** Alan is in six of the first eight and in Dec 29's. Alta's are all Evan's.
- **Half of the 12 brought an amount alone or a run we read ourselves,** half a reason (with the three apart, 7 and 8). Each reason is of a kind our own setup pages have read since Dec 28: track, wind direction, moist air into cold, a warm-up behind the storm.
- **The record doesn't say who did what.** On Dec 28 "Moved the call" named Seth and Joel beside NBM for A-Basin and Copper, while Colorado's Why gave the raise to NBM alone. On Dec 27, 28 and 30 a newer NBM and the posts were read in one go. Section 103's lock settles the runs first.
- **Two storms have a write-up.** Christmas at Jackson brought 18" (`live/jackson-2026-12-25.md`): the raise to 12" was the right way, the trim to 10" the wrong way, with Alan and every model down together, and the SKIP "cost a good trip on the snow alone". On Dec 24 Alan wrote that he was above the models because snow does well there in cold air and light wind (4 to 8" for Christmas, 4 to 10" for the second wave); we held 10", because part of that snow fell on Monday's report and our calls at the bowl had been running high. That was a reason about the place, the useful kind, and it moved nothing. In Colorado on Dec 22 Sam's bump took Snowmass the wrong way: 8" fell on 11" (`live/colorado-2026-12-22.md`).

**What it can't show:** whether the forecasters help. Fifteen changes are nine storms at most, two of them written up; three of the fifteen are one Christmas storm. "Moved the call" is the writer's own word for what mattered, and the 4:35 am number already holds the posts of the day before.

**How to redo the count:** `system` rows of `live/forecasts.csv` in file order, each against the last row for the same site that shares a report morning with it, counted when the two cover the same mornings (`snow_from`..`snow_to`; rows with neither: the days after `start`..`end`), all ahead, and `snow_ml` differs. Matching on the mornings alone gives 88: it pairs Jackson's Dec 14 row with Dec 19's, across four rows for the longer storm; then the "Moved the call:" lines in `live/briefs/` to Dec 24 and `live/updates/` since.

## Is there anything for us in San Diego's West-WRF, at Alta or on its 3 km map? (PLAN §104; Dec 30 2026)
**For Aybars: no, not this winter so far. Nothing changes.** Its Alta snow chart missed by more than what we already read for the next day and three days out, and by about the same at five. Its 3 km map was no closer than its own 9 km map at Alta or Jackson. This is six weeks and a handful of storms: a screen, not proof.
West-WRF is UC San Diego's regional model (CW3E): 200 members at 9 km for the Alta chart, single runs at 9 and 3 km for the maps. Rules fixed at 6439fa8, before any of its numbers was set beside a report; scored once. All of this is a *description*.

**1. The Alta chart: NOTHING SHOWN** (00z runs of Nov 17 to Dec 29; inches a morning, dry mornings in)

| | Day 1 (35 mornings, 7 of 6"+) | Day 3 (36, 8 of 6"+) | Day 5 (35, 6 of 6"+) |
|---|---|---|---|
| Fell / West-WRF said, all mornings | 89 / 57 | 105 / 75 | 81 / 52 |
| **Average miss as it comes:** West-WRF | 1.61 | 1.95 | 2.01 |
| Utah's middle · NBM · the two averaged | 1.19 · 1.39 · 1.09 | 1.38 · 1.53 · 1.34 | 2.02 · 1.88 · 1.94 |
| **After one factor each, from the other weeks:** West-WRF | 1.90 | 1.95 | 2.15 |
| Utah's middle · NBM · the two averaged | 1.26 · 1.84 · 1.09 | 1.42 · 1.74 · 1.37 | 2.03 · 2.01 · 1.99 |
| (a) West-WRF's gain over the best of those (needs 10%) | -75% (-121 to -31) | -42% (-102 to -2) | -8% (-20 to 6) |
| (b) Half of it mixed into our start (needs 5%, and more than the other mix) | 12% (-34 to 32) | -11% (-45 to 12) | -2% (-11 to 8) |
| The same mix with the other one we hold | 36% (-3 to 54) | 0% (-23 to 26) | 2% (-5 to 9) |
| 6"+ mornings it caught, as it comes · after the factor | 2 of 7 · 3 | 3 of 8 · 5 | 0 of 6 · 2 |
| Utah's middle, the same | 6 · 5 | 7 · 7 | 3 · 2 |

Only days 3 and 5 decide; our start is NBM on day 1 and Utah's middle after. False 6"+ calls: none by West-WRF as it comes; 2, 1 and 0 after the factor. Ranges are 90%, whole weeks redrawn.
- **It reads low at Alta, on the big mornings:** 34" of the 69" that fell on day 1's seven mornings of 6"+, 40" of 81" on day 3's eight, while saying a bit more than fell on the rest (24" for 21", 35" for 25"). One factor can't mend both.
- **Beside our own calls, too few to grade:** for Dec 22 and 23 it said 9 to 12" on five days running, we said 16 to 18", 19" fell. For the small storm of Dec 26 to 28 it said 7 to 8", we said 6", 6" fell.

**2. The 3 km map against the 9 km one, both from the American model: NOT SHOWN.** 3 km missed by 4% more (90% range 9% more to level), 37 days each, Alta and Jackson, days 1 and 3 together, after factors.

| Water, inches a day | Fell | 3 km said | 9 km said | Miss after factor, 3 km · 9 km | 3 km's gain |
|---|---|---|---|---|---|
| Alta, day 1 | 9.6 | 7.4 | 7.5 | 0.192 · 0.182 | -5% (-26 to 4) |
| Alta, day 3 | 8.0 | 7.3 | 5.4 | 0.184 · 0.195 | 6% (-16 to 28) |
| Jackson, day 1 | 7.4 | 5.7 | 5.8 | 0.133 · 0.118 | -12% (-27 to 4) |
| Jackson, day 3 | 7.6 | 4.9 | 4.7 | 0.171 · 0.160 | -7% (-28 to 10) |

Said and fell are sums over the 37 days. Read over 7 by 7 pixels the answer is the same (-4%, -9 to 1).
- **The maps are melted water, not snow depth,** though they are titled "Accumulated Snowfall": at Alta the chart's inches are 9.7 and 13.6 times the 9 km map's at hours 36 and 84. A "1.6 in" there is a foot or more of snow.

**Looks taken afterwards (`after`), no say**
- **Its snow seems to come about 6 hours early.** With its window moved 6 hours earlier it follows the reports better (r 0.66 to 0.84 on day 1, 0.72 to 0.82 on day 3, 0.56 to 0.64 on day 5) and misses by 1.14, 1.49 and 1.97. That isn't our reading of its clock: against the hours printed on the maps the chart fits best unmoved. Even so moved it would pass neither bar on days 3 and 5 (+1% at best over the best we hold, +4% at best mixed in). Chosen after seeing the scores, so a lead at most. NBM leans the same way on day 1.
- **With the mornings Utah has no reading for put back** (43, 41 and 39 mornings), West-WRF misses by 7% and 9% more than NBM on days 1 and 3 and the same on day 5, every range across zero.

**How well the pictures read.** 193 were asked for, once each, and all came: 43 charts and 150 maps, of which 148 are scored (two are for Jan 1). The chart's blue line is the members' average, not their median: it is within 6% of the average its own lower panel gives (126 looks), and 10% over the median. A 24 hour amount is good to about 0.2", up to 0.5" on the one chart that ran to 120". The maps are good to a color step, and above 40 mm one color covers 40 to 70; a spot is good to about 1.5 km, half a 3 km square.
**Limits.** One early season. Utah's day 1 total is known only within 2" or more on 22 of its 35 mornings, where its two lines lie together (its middle is used); 8, 5 and 4 mornings had none, Nov 18's 19" among them on day 1. Factors use weeks after as well as before. Rain is in the gauges, not in the maps. The European-fed maps weren't read. Colorado isn't on the 3 km map.
**What follows, by the rules:** closed; no spring grade is owed.
Code: `research/westwrf.py`. The numbers read off: the project's files, `westwrf/read/`.

## Does wind make Alta's snow stake read low? (PLAN §106; Dec 31 2026)

**For Aybars: no sign of it at Alta. No loss of water was found on the stake in windy storms; the snow is denser.** For the same water and temperature, the windiest third of storms leaves about a fifth fewer inches than the calmest third. It does the same at the village, where another person measures by hand, so it looks like the snow and not the stake. The ratio on our 15-day chart already holds most of it.
**What looks unreliable is the automatic gauges we would check the stake against.** Snow sticks in them and drops through later. For a storm just past, use the snow pillow at the same site, not the gauge.
**What changes: nothing in a forecast, a report or a grade.** The check after a storm gets one line (`live/lookbacks.csv`, "MOVE ROWS"): at Alta fewer inches from the same water is denser snow, a real miss; the stake is to blame only when its inches are short of other stakes' over the same hours, or its water is short of a snow pillow's or a second observer's.

**The wind at the stake itself.** On 57 snowy days last winter (every 2nd hour, 664 readings) it was 1 mph in the middle and never reached 10, even in the 72 hours when Mt Baldy blew 30+. Dry snow starts to blow around that speed at the very least. So snow isn't being swept off that board. Before last winter the sensor has no wind on file.

**The first read failed, and why.** By rules and code fixed and reviewed first (PR 478), the stake "Reads high in wind": 36% (15 to 61) and 50% (31 to 74) more inches than the gauges' water makes, windy against calm. That is the gauges, not the stake: over the same 12 hours Snowbird's gauge moves with the stake at only 0.40, its own snow pillow at 0.79 (§106, "What broke"). It should have been checked before the read.

**The second look: same words, on references that work** (Collins's 12-hour boards, 2004-05 to 2023-24; wind at ridge height from the balloon, calm under 21 mph, windy 29+; compared inside the same wind direction and temperature; 95%, whole storms redrawn). The references were picked after the first read had shown them, so this describes; it isn't a fresh test. Word: **Not shown.**

| Windy over calm | Against Snowbird's snow pillow | Against the village observer |
|---|---|---|
| Inches, for the inches that water makes | -4% (-12 to +6) | -19% (-26 to -12) |
| **Water** | +18% (+9 to +30); -9 to +18 by which boards count | **-3% (-10 to +4)** |
| Water, windiest tenth (37+ mph) | +22% (+7 to +38) | -4% (-13 to +6) |

| Windy over calm | |
|---|---|
| **The stake's inches for its own water** | **-18% (-21 to -14)** |
| The village's inches for its own water | -17% (-23 to -11) |
| The stake's, with the ridge wind let into the ratio as our chart does | -4% (-8 to 0) |

- **The village is the better witness** (24-hour water at 0.91 with the stake). By it a loss of over a tenth of the water is unlikely in the windiest third, and over about an eighth in the windiest tenth. The reviewer's other cuts (wind lines, amounts, whole storms, no grouping) all came within -7 and +6%. The pillow can't say: its answer runs from -9% (-15 to -3) to +18% by which boards count, and -1% over 24 hours.
- **"Denser" is shown, not why.** The fifth holds however the amount of water is counted (-13 to -30% in the reviewer's tries) and nearly goes with Utah's two wind terms in the ratio (-1%). Wind breaking and packing the crystals is the usual reason; it wasn't tested.
- **The gauges, once mended, agree.** On their midnight values, corrected by their keepers, the reviewer's own read gives "Not shown" and no loss of water (24 hours, 0.88 with the stake). It too came after the result.
- **Now and then it does come up short.** On days when the pillow and the village both had 0.30"+ of water, the stake had under half the snow that makes on 17 of 204 windy days and 5 of 204 calm ones. Its own water was under half of theirs on 9 and 2. Six points apart (2 to 10) is under the ten the rules asked. Whether the snow blew past or fell elsewhere can't be told.
- **The hour of the report** isn't a windy-day problem: Alta's reports (2020-21 to 2023-24) add up to 0.98 of the boards to 4 am on windy mornings and 0.87 on calm ones. On 9 of those 182 mornings the report said 0 or 1" with 3"+ on the boards, 7 of them calm. So a report can miss snow the boards had, for some other reason.

**Elsewhere (descriptions; nothing there tells the measurement from the storm).** Windy over calm:
- *Jackson* (storm days, 2020-21 to 2025-26, wind on top of the tram): Rendezvous Bowl over the sheltered mid-mountain plot -10% (-19 to -1); Raymer, nearly as high, 0% (-10 to +11). With the plots' day ending at 5 am instead of 11, which isn't settled, the Bowl's is -4% (-15 to +8), so nothing is shown against mid-mountain. Against Raymer the Bowl is lower either way (-11%, -19 to -2): the wind may move a little snow between those two.
- *Colorado:* reports over the nearest gauge's water: Winter Park -32% (-47 to -14), Copper -10% (-29 to +17), A-Basin -11% (-29 to +13). Those are the same kind of raw gauges, up to 10 km off, and denser snow alone would give about what Alta shows, so nothing is concluded.
- *Steamboat's summit stake* has no past record to test.

**The morning that raised it (Dec 31 2026).** Alta's 9 am report said 0"; the Collins station showed 2" on 0.26" of water in the 12 hours to about 9:20, and Mt Baldy gusted to 56 while the sensor at the stake averaged 3 to 6 mph (read by another thread that morning, not checked here). The two cover different hours, since a report's day closes early in the morning, so they needn't disagree. Wind at the stake is an unlikely reason either way.

**Limits.** One stake. A stake that gets more snow in windy storms can hide a loss: a 20% loss with 20% more snow isn't seen. The village plot could lose snow to wind too, and Utah checked the stake's older record against it. The balloon is 35 km away. Boards end in spring 2024.
**Closed for Alta** unless a storm brings its own evidence. Code: `research/wind_stake.py`; data and the report-hour script: project files, `wind-stake/`.

## Would snow pillows catch more surprise mornings than the gauges the 4 am alarm reads? (PLAN §107; Dec 31 2026)

**For Aybars: hardly. By the rules the pillow counts as "Better", but in four winters it comes to one more big morning caught and one false alarm fewer, which is within luck. For the 4 am page the gauge is the better of the two.** Alta's problem, a gauge that lags its pillow, is not what happens at the I-70 mountains.
Rules and code were reviewed on another model, then read once at commit 1f8858e. Every value is the one first sent, none later than 2 am.

**Reading 1, which nights a stake gets looked at** (496 mornings nobody had called, 39 of them surprises, winters 2022-23 to 2025-26):

| The alarm reads | Nights pointed at | Surprises among them | At the right mountain | For nothing | Word |
|---|---|---|---|---|---|
| **Gauge (as it is)** | 68 | 27 | 24 | 41 | |
| **Pillow** | 68 | 30 | 25 | 38 | **Better** |
| Average of the two | 69 | 29 | 25 | 40 | No real difference |
| Higher of the two | 81 | 31 | 27 | 50 | No real difference (a lower line on the gauge finds 29.6 on as many nights) |

**If he had been woken as the alarm rings today,** with the morning's report standing for the stake:

| | Wake-ups | On a surprise | For nothing | Surprises slept through, of 39 |
|---|---|---|---|---|
| **Gauge** | 35 | 26 | 9 | 13 |
| **Pillow** | 35 | 27 | 8 | 12 |
| Average | 35 | 27 | 8 | 12 |
| Higher | 40 | 29 | 11 | 10 |

- **"Better" sits exactly on its line and is thin.** The pillow gains four surprises and loses one. One of the four (Dec 8 2023) pointed at Steamboat while the snow was at Winter Park, so the stake read would have been the wrong one; without it the word is "No real difference". Several gains are 0.37" against 0.33", one step of the sensor. Three ways were tried on winters already read twice.
- **On real mornings the pillow would have rung for** Steamboat on Jan 19 2023 and Mar 27 2024 and Winter Park on Feb 9 2025, where the gauge stayed quiet. **It would have missed** Copper on Mar 12 2023 and Winter Park on Mar 29 2025, which the gauge caught. It drops one wake-up for nothing.
- **The pillow isn't faster.** At the 51 surprise and mountain pairs, 27 had neither gauge nor pillow at the line by 2 am. Of the rest the gauge got there first at 8 and alone at 7, the pillow first at 1 and alone at 5; three tied.
- **Waking him with no stake read** (§81's two rules) is no better with any of them: 7 to 19 wake-ups for nothing in four winters.

**Reading 2, the water itself:** how often a 6"+ morning has more water than another wet one (half is a coin toss), Winter Park, Copper and A-Basin, six winters.

| | The alarm's gauges, 5 am to 2 am | The 4 am page's own gauges, 4 pm to 2 am |
|---|---|---|
| **Gauge** | 0.896 | 0.809 |
| **Pillow** | 0.892, -0.003 (-0.019 to +0.012): **The same** | 0.642, -0.168 (-0.224 to -0.114): **Further off** |
| Average | 0.904, +0.008 (+0.001 to +0.016): **The same** | 0.750, -0.059 (-0.095 to -0.024): **Further off** |
| Higher | 0.896, 0.000 (-0.011 to +0.011): **The same** | 0.659, -0.150 (-0.199 to -0.101): **Further off** |

- **So the 4 am page keeps the gauge.** Looked at after the reading (the reviewer's working): from 4 pm the pillow doesn't miss more of the big mornings, it moves more often on the others, up 0.1"+ on 34, 24 and 14% of them (Winter Park, Copper, A-Basin) against the gauge's 19, 8 and 6%. The size hangs on which mornings count: over all of them it is -0.042 (-0.074 to -0.011). From 5 am to 2 pm the pillow is level or ahead, so it is these hours, not a short window by itself. Why isn't known; no lag shows between the two.
- **Every daily report, 0" included** (correlation over the alarm's hours): Winter Park gauge 0.77, pillow 0.72; Copper 0.73 and 0.80; A-Basin 0.81 both. Over the page's hours the gauge leads: 0.48 and 0.31, 0.61 and 0.22, 0.71 and 0.54. (Copper without Apr 9 2022, when both sensors jumped by 30" or more; with that one day both are 0.00.)
- **Steamboat's gauges look worse than its pillows only because of broken readings** (looked at after the reading): 0.38 against 0.79 as read, 0.77 against 0.80 with station jumps over 2.5" left out. One gauge jumped 32.6" on a dry night (Dec 7 2024), which made the mountain's average 10.87". Snowmass keeps a gap, 0.58 against 0.71. A lead, not tested.
- **Wind:** no steady loss by the pillows shows (§107). They dip on 7% of dry mornings in Winter Park's windiest third, and a dip counts as nothing.

**This winter so far** (Nov 20 to Dec 31 2026, no report read): gauge and pillow cross the line on the same mountains and mornings but one, Steamboat on Dec 13 (0.37" and 0.33").

**What follows.** The rules say a "Better" is offered to Aybars, so it is, with Claude's advice to leave the alarm as it is: three mornings gained and two lost is no difference he would notice. The 4 am page stays on the gauge. **Limits:** §107's; twelve surprises were left to find, and "No real difference" is not "the same".
Code: `research/alarm_pillow.py`; what was looked at afterward: project files, `pillow-alarm/`.
