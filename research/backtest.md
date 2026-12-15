# Backtest findings: bias (question 1) and snow-to-water ratio (question 3)

Draft for the coordinator, Dec 15 2026: the first run of `pipeline/backtest_score.py score … --reviewed` on real data
(scorer as merged in PR 14; output identical at main 40b47ab). Full tables: `research-data`, `backtest/results/`
(commit 6f25aed). Nothing in the playbook has changed. Questions 2 and 4 are not in this page.
**Reading a number.** Forecast minus observed water in inches, a **mean** over site-days (the scorer prints no median
or spread), rounded to 0.01". "All days" = every day Nov 15 to Apr 15, mostly dry. "Wet days" = days the station got
0.25" of water or more. L1…L5 = stitched lead, each hour forecast about 24·(N+1) h ahead: **L1 is about two days
out; D-1 is not tested.** "·" = fewer than 20 site-days: not a finding.

## What this means for Aybars
Nothing here is ready to change a number in a brief. It does say how much weight three kinds of number deserve.
- **Alta/Snowbird, the Blend's water (the baseline the briefs adjust from).** Over a season it adds up about right
  at both SNOTEL stations (all days within 0.04", n=152 a season). On days that turned out wet it was short: about
  0.1" at two days out (L1: -0.06 to -0.14, n=29–42) and 0.13" to 0.39" at L3–L5, most in the held-out season; on
  light and dry days it was a little high. Several days out the Blend is a blurred number more than a low one:
  adding a fixed amount would help the storm days and make the false alarms worse.
- **Raw-grid global models (IFS 0.25, GFS, GEM) at Alta/Snowbird and Steamboat are low and stay low.** IFS 0.25 is
  worst: 0.3" to 0.7" short on wet days at Atwater and Snowbird in all three seasons at every lead (n=20–42 a
  cell), and short over all days too. Read them for timing and trend, not amounts. GFS and GEM cannot be ranked.
- **Jackson: nothing here measures the resort.** The only station is Phillips Bench on Teton Pass (8,170 ft; the
  Bowl plot is 9,580 ft), where the Blend ran slightly *high* at L1 and about even at L2–L4. That is not evidence
  that it is right for Rendezvous Bowl, nor that it runs low there.
- **Colorado.** Steamboat's station (Tower, on Buffalo Pass, not the resort) is where every model, the Blend
  included, is low on all days and wet days alike. Copper and both A-Basin stations: no bias over all days, and
  too few wet days (7–19 a season) to say anything about storms.
- **Not said by any of it:** what falls when the Blend *says* a given amount (days are picked by what fell, so part
  of every wet-day shortfall is built in); anything about snow amounts, ensembles or a brief's ranges; anything at
  D-1, past L5, at a resort stake, or in percent (the scorer prints no observed mean). The Alta ratio table behaves
  as the playbook assumes (colder is fluffier) but is still marked provisional.

## The Blend (strict, stitched; n is the same at every lead in a row)
| Station | Season | n all / wet | All days L1 | L3 | L5 | Wet days L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|---|---|---|---|---|
| Atwater SNOTEL (Alta), 8,750 ft | 2024-25 | 152 / 42 | -0.01 | -0.01 | -0.03 | -0.14 | -0.22 | -0.18 | -0.22 | -0.29 |
| Atwater | 2025-26 held out | 152 / 29 | +0.01 | -0.02 | 0.00 | -0.10 | -0.23 | -0.33 | -0.37 | -0.39 |
| Snowbird SNOTEL, 9,170 ft | 2024-25 | 152 / 38 | +0.02 | +0.03 | +0.01 | -0.07 | -0.16 | -0.13 | -0.16 | -0.21 |
| Snowbird | 2025-26 held out | 152 / 29 | +0.01 | -0.01 | 0.00 | -0.06 | -0.17 | -0.26 | -0.32 | -0.34 |
| Phillips Bench SNOTEL (Teton Pass) | 2024-25 | 152 / 38 | +0.07 | +0.04 | +0.03 | +0.12 | 0.00 | -0.03 | -0.07 | -0.12 |
| Phillips Bench | 2025-26 held out | 152 / 32 | +0.08 | +0.04 | +0.05 | +0.19 | +0.03 | 0.00 | +0.01 | -0.05 |
| Tower SNOTEL (Steamboat), 10,610 ft | 2024-25 | 152 / 47 | -0.06 | -0.07 | -0.07 | -0.23 | -0.29 | -0.29 | -0.30 | -0.34 |
| Tower | 2025-26 held out | 152 / 31 | -0.06 | -0.06 | -0.06 | -0.30 | -0.33 | -0.37 | -0.44 | -0.44 |

Other stations, wet days L1 to L5: Castle Peak (Aspen proxy) -0.29 to -0.36 (2024–25, n=29), -0.36 to -0.50 (2025–26,
n=22); Berthoud Summit (Winter Park) -0.21 to -0.26 (n=30), then · (18); Grand Targhee -0.12 to -0.31 (n=36), then
· (13). Copper, Grizzly Peak and Loveland Basin: all days within ±0.02 (n=152), wet days · (9–19). *Alta-Collins
stake, provisional:* -0.22 to -0.36 (n=45), then -0.19 to -0.44 (n=30); all days -0.01 to -0.05 (n=152).
**Blurred, not low (my arithmetic from two printed cells):** (all-days bias × n − wet-day bias × n wet) ÷ the other
days is the bias on days under 0.25". Blend at Atwater: +0.03 at L1 rising to +0.08 (2024–25, n=110) and +0.09
(2025–26, n=123) at L5. The same sum for IFS 0.25 is within about ±0.02: its shortfall is all on wet days.

## The four models (strict, stitched)
Atwater; each cell is all days L1 / wet days L1 / wet days L2. The Blend starts in 2024–25; 2023–24 is January to April.
| Season | n all / wet | IFS 0.25 | GFS | GEM | Blend |
|---|---|---|---|---|---|
| 2023-24 | 71–86 / 25–31 | -0.18 / -0.47 / -0.50 | -0.08 / -0.24 / -0.28 | -0.10 / -0.27 / -0.30 | – |
| 2024-25 | 152 / 42 | -0.17 / -0.58 / -0.57 | -0.10 / -0.37 / -0.41 | -0.06 / -0.28 / -0.38 | -0.01 / -0.14 / -0.22 |
| 2025-26 held out | 152 / 29 | -0.11 / -0.62 / -0.61 | -0.06 / -0.31 / -0.33 | -0.05 / -0.34 / -0.39 | +0.01 / -0.10 / -0.23 |

- **Models.** Snowbird (n=71–152 / 22–38) keeps Atwater's order and signs, 0.01" to 0.12" closer to zero. The
  Blend-to-IFS gap on wet days at the two is 0.28" to 0.52" (L1–L5, both seasons), several times the season-to-season
  change below. GFS against GEM is not: GFS is lower at Atwater L1 in 2024–25, GEM in 2025–26. No "better global".
- **Phillips Bench is the exception.** Wet days at L1 and L2, 2024–25 then 2025–26 (n=38, 32): GFS +0.01, -0.03 then
  +0.04, +0.01; Blend +0.12, 0.00 then +0.19, +0.03; GEM -0.15, -0.18 then -0.07, -0.07; IFS 0.25 -0.23 to -0.29.
- **Lead.** IFS 0.25's wet-day shortfall barely moves from L1 to L5 (median change -0.07" over 8 stations in 2024–25,
  -0.08" over 5 in 2025–26): a fixed terrain bias. The Blend's grows (-0.12" and -0.25"): blur. **GFS at L3–L5 is
  left out of every statement in this page** (suspected data error, below).

## The held-out season (2025–26, record warm)
A stress test, not a clean hold-out (`research/PLAN.md`, "Fitting"); nothing was fitted, so the question is only
whether 2024–25's biases repeat. Wet-day cells with n ≥ 20 in both seasons, SNOTEL only, GFS L3–L5 left out: 100
cells (Atwater, Snowbird, Phillips Bench, Tower, Castle Peak). **Sign: 97 of 100 the same** (the three flips are
Phillips Bench cells within 0.08" of zero). **Size: median change 0.07", largest 0.19".** Not carried over: the
Blend at L3–L6 was 0.10" to 0.14" *lower* in 2025–26 (median of the five stations at each lead); L1–L2 moved 0.02"
or less. So 2024–25 gave the direction everywhere and the size at L1–L2, and understated the Blend's L3–L5
storm-day shortfall at Atwater and Snowbird by a quarter to a half (Atwater L3: -0.18, then -0.33).

## Flow direction and temperature (all seasons pooled, 2025–26 included: description only)
Blend. Bins are the 24 h mean of lead-0 GFS 700 hPa: the storm that happened, not the one forecast. Utah wet-day
cells for NW and SW are · (16, 18), so Utah uses the scorer's other flag, Alta-Collins ≥ 3" that date. L1 / L3 / L5:
- Atwater: NW -0.25 / -0.17 / -0.25 (n=20); W -0.09 / -0.35 / -0.38 (n=27); SW +0.03 / -0.11 / -0.25 (n=21).
- Snowbird: NW -0.04 / +0.04 / -0.04 (n=20); W +0.07 / -0.18 / -0.21 (n=27).
- W-flow wet days: Phillips Bench +0.21 / +0.03 / -0.07 (n=46); Grand Targhee -0.14 / -0.25 / -0.31 (n=33); Tower
  -0.28 / -0.36 / -0.41 (n=68).
- Temperature, Atwater, all days L1–L5: cold -0.08 to -0.15 (n=36), cool -0.02 to -0.07 (n=76), mild +0.01 to +0.04
  (n=100), warm +0.03 to +0.05 (n=87). That is mostly how often each bin is wet (15 of 36 cold days, 4 of 87 warm):
  on wet days cool (-0.08 to -0.34, n=30) and mild (-0.03 to -0.36, n=21) look alike; cold and warm are · (15, 4).

## Ratio at Alta-Collins (question 3; provisional in the scorer)
Snow ÷ water as "sum / median of days (n)". The two storm-day columns pool the seasons before 2025–26.
| 700 hPa, 24 h mean | 2023-24 | 2024-25 | 2025-26 held out | water ≥ 0.25" | stake ≥ 3" |
|---|---|---|---|---|---|
| cold, -10 to -15 °C | 16.4 / 16.1 (21) | · (19) | · (8) | 16.5 / 16.1 (27) | 16.8 / 16.7 (33) |
| cool, -5 to -10 °C | 11.1 / 11.6 (32) | 10.2 / 11.3 (33) | · (12) | 10.5 / 11.3 (51) | 10.7 / 11.7 (51) |
| mild, 0 to -5 °C | · (19) | · (18) | · (19) | 7.9 / 8.1 (23) | 8.2 / 8.3 (22) |

Temperature separates the ratio by more than the seasons differ (cool: 11.1, then 10.2). Wind speed does not: under
20 kt the sum ratio is 11.7 (n=45) then 14.0 (n=49); at 20–40 kt, 11.0 (n=30) then 9.2 (n=24). NW flow 12.1 (n=20)
then 15.2 (n=22); W flow 10.8 (n=21) then 9.3 (n=27). Very cold, warm and 40 kt-plus bins hold 0–6 days. **Held
out:** every temperature and storm-day cell in 2025–26 is · (at most 19), so the warm season cannot say whether
these ratios carry over; its one cell with n ≥ 20 (under 20 kt: 12.5, n=27) sits between the earlier two.

## What cannot be concluded
- **Two seasons** (2023–24 is 66–87 days, no Blend), one the warm outlier. Nothing here moves a status on the ladder.
- **Picked by outcome, means only.** A forecast that is right on average still reads low on days chosen because they
  were wet. No table picks days by what was forecast, and none gives a median, a spread or the observed mean, so a
  few big storms may carry any wet-day mean here and this page cannot tell.
- **Alta-Collins stake rows and all of question 3 are provisional in the scorer:** no fit, no proposal. Main (40b47ab;
  `research-data`, `clocks/CLOCKS.md`) now records the row's hours as confirmed and says the mark can be lifted by
  a small PR; until then this page follows the scorer.
- **Flow and temperature tables** pool every season, bin by the observed storm and never cross direction with
  temperature, so "cold NW flow" is not a cell. n for NW storm days is 20, the floor.
- **Grid cells sit below the sites** (Jackson's by about 640 to 1,060 m; Alta-Collins by 115 to 640 m outside the
  Blend; PLAN.md). **SNOTEL sits below the resorts**, on a midnight-to-midnight PST day. **Stitched leads** are not
  one run: 22% of IFS 0.25 hours (L1–L4) and 13% of GFS hours (L1–L5) are a day staler still.

## Suspected errors, for the coordinator
1. **GFS past about 120 h.** At every station and season GFS steps down between L3 and L4 (Atwater 2024–25 wet days:
   -0.47, then -0.64, n=42; Phillips Bench: -0.10, then -0.39, n=38); no other model does. Outside the scorer, I
   summed each stitched column over the same hours in all 24 GFS site-season files: against `previous_day2`,
   `previous_day5` holds 0.36 to 0.74 of the water, `previous_day6` 0.29 to 0.57, `previous_day7` 0.24 to 0.67; the
   other models hold 0.70 to 1.66. L3 is touched: its replaced hours (14,589 of 108,336) come from `previous_day5`.
   Treat GFS L3–L6 as not a result. (The `research-data` commit message gives a narrower range, from four sites.)
2. **GEM at Grand Targhee** is wet on all days in all three seasons (+0.06 to +0.32, n=81–152) where the other
   models are -0.08 to +0.05: one grid cell unlike its station, cause unknown, not used. **Grand Targhee SNOTEL,
   2025–26:** n=94 of 152; the raw file has no daily water for 58 days (Dec 22 to Jan 28, three shorter gaps).
3. Checked: no impossible values, four models present, hour counts equal `backtest/coverage.md`. The tables cannot
   show a one-day clock slip directly; a positive wet-day bias (Phillips Bench) argues against one.

## Proposals (for Aybars and the coordinator; nothing edited)
1. **`model-trust.md`, "Global models at any mountain site" (`prior`): supported, with a limit.** IFS 0.25, all days
   at Atwater and Snowbird, -0.06 to -0.18 in three seasons (n=66–152 a cell) and 0.28" to 0.52" below the Blend on
   wet days (n=29–42). Limit: Copper and the A-Basin stations within ±0.04 for every model (n=66–152; GFS at L1–L2),
   GFS at Phillips Bench +0.01 to +0.03 at L1–L2 (n=85–152). How a backtest counts on a ladder of cases: Aybars.
2. **"NBM in LCC" (To track): give it a verdict line,** "right over a season, short on the days that turn wet, more
   so with lead": Atwater and Snowbird all days -0.03 to +0.04 at L1–L6 (n=152 × 2 seasons); wet days L1 -0.06 to
   -0.14, L3–L5 -0.13 to -0.39 (n=29–42). **No bias or range adjustment is justified yet**; that needs proposal 6.
3. **"Cold NW flow, Little Cottonwood" (`trusted`): this data cannot test it; leave it untouched and do not cite
   this page for it.** What the pooled numbers show is mixed: on NW days with 3"+ the Blend was 0.17" to 0.25" short
   at Atwater (n=20) and even at Snowbird's station (-0.04 to +0.04, n=20), and at L3–L5 W flow was shorter than NW
   at both (n=27). "Blends run low" fits Alta; "NW is where they run lowest" is not shown.
4. **"Westerly orographic storms" (`working`) and the Teton orographic card (`trusted`): untouched.** W-flow wet
   days: the Blend was short at Tower (n=68), Grand Targhee (n=33) and, from L2, Atwater (-0.28 to -0.42, n=31); high
   to even at Phillips Bench (n=46). Pooled seasons, so no status change either way.
5. **Not tested:** warm SW/AR (4 warm wet days at Atwater), the Utah Snow Ensemble at 5–7 days and the range item in
   `IMPROVE.md` (no ensemble in the archive; question 2 not run). **Ratio: no proposal** while provisional.
6. **Before any number moves** (scorer changes, so a reviewed PR): explain or drop GFS past 120 h; print observed and
   forecast means, a median and a spread per cell; add a table that picks days by forecast amount; cross direction
   with temperature; lift the stake's provisional mark and rerun.
