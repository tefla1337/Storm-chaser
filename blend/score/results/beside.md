# Backtest beside the live card: the scorecard's slices on the Blend's six seasons

**Source: backtest: the Blend (model only, not our call), seasons 2020-21 to 2025-26.** NOAA's archive, the 06z run's 24 h water p10 / p50 / p90 (`blend/qmd/`); Blend v4.0 to v4.3. **No row is v5.x**, the Blend the briefs read now, and **no row is our brief.** The live partner is **live: our forecasts**, the obs branch's `latest/scorecard.md`, "Slices". Definitions: `pipeline/score_forecasts.py` header, "Backtest beside the live card". Written by `pipeline/blend_score.py beside`. Nothing here is a finding (ROADMAP §3). Status: under 20 rows counts only; reading size at 30+ rows and 30+ independent storms, as on the live card; the 12"+ slice is never graded: from 20 rows its statistics print, labelled "description only (never graded)", never reading size. Leads are the live card's (report morning minus run date); slices use water at 12:1, statistics stay in water inches. **Leads 1-7 are requested, not guaranteed**: a pooled row ("available rows of leads 1-7") holds every row that exists, each counted once, so leads do not weigh equally and a lead with no Blend period ending within 6 h of the window has no row at all. Under each table, "Rows by lead" gives the count at every requested lead (zeros included) and the matched period's offset from the window's end at each lead; a lead slice's name is the leads asked for, not the leads present.

Percentile (qmd) seasons present: 2020-21, 2021-22, 2022-23, 2023-24, 2024-25, 2025-26; **missing (not pulled, not empty): none**.

## (a) Alta-Collins stake, water

| Slice (backtest: the Blend (model only, not our call), seasons 2020-21 to 2025-26; Collins water) | Rows | Independent storms | Status | Range hit (p10–p90) | Mean width (in) | Interval score | Mean abs err of p50 (in) | Bias, p50 minus observed (in) | Range hit by season |
|---|---|---|---|---|---|---|---|---|---|
| 6"+ at 12:1 (0.50"+ water), available rows of leads 1-7 | 1134 | 96 | reading size | 64% | 1.12 | 2.56 | 0.54 | -0.39 | 2020-21: 31% (n=105) · 2021-22: 57% (n=123) · 2022-23: 65% (n=267) · 2023-24: 70% (n=272) · 2024-25: 67% (n=199) · 2025-26: 73% (n=168) |
| 12"+ at 12:1 (1.00"+ water), available rows of leads 1-7 | 520 | 60 | description only (never graded) | 54% | 1.30 | 3.74 | 0.76 | -0.60 | 2020-21: 30% (n=53) · 2021-22: 45% (n=38) · 2022-23: 59% (n=130) · 2023-24: 52% (n=132) · 2024-25: 60% (n=96) · 2025-26: 65% (n=71) |
| 3"+ at 12:1 (0.25"+ water), available rows of leads 1-7 | 1771 | 120 | reading size | 68% | 0.95 | 2.01 | 0.42 | -0.28 | 2020-21: 52% (n=226) · 2021-22: 62% (n=229) · 2022-23: 64% (n=382) · 2023-24: 77% (n=361) · 2024-25: 69% (n=337) · 2025-26: 79% (n=236) |
| 3"+ at 12:1: lead 1 | 291 | 116 | reading size | 66% | 0.80 | 1.63 | 0.34 | -0.19 | 2020-21: 54% (n=37) · 2021-22: 68% (n=38) · 2022-23: 63% (n=63) · 2023-24: 72% (n=61) · 2024-25: 59% (n=54) · 2025-26: 82% (n=38) |
| 3"+ at 12:1: lead 2-3 | 589 | 116 | reading size | 69% | 0.92 | 1.80 | 0.38 | -0.23 | 2020-21: 53% (n=74) · 2021-22: 70% (n=77) · 2022-23: 64% (n=125) · 2023-24: 78% (n=121) · 2024-25: 64% (n=113) · 2025-26: 84% (n=79) |
| 3"+ at 12:1: lead 4-7 | 891 | 118 | reading size | 68% | 1.03 | 2.27 | 0.48 | -0.34 | 2020-21: 51% (n=115) · 2021-22: 54% (n=114) · 2022-23: 64% (n=194) · 2023-24: 78% (n=179) · 2024-25: 75% (n=170) · 2025-26: 76% (n=119) |

- 6"+ at 12:1 (0.50"+ water), available rows of leads 1-7: both 556, Blend only 115, observed only 463.
- 12"+ at 12:1 (1.00"+ water), available rows of leads 1-7: both 135, Blend only 53, observed only 332.
- 3"+ at 12:1 (0.25"+ water), available rows of leads 1-7: both 1007, Blend only 195, observed only 569.
- Rows by lead, 6"+ at 12:1 (0.50"+ water), available rows of leads 1-7: lead 1: 191, lead 2: 189, lead 3: 191, lead 4: 190, lead 5: 190, lead 6: 183, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Rows by lead, 12"+ at 12:1 (1.00"+ water), available rows of leads 1-7: lead 1: 87, lead 2: 89, lead 3: 90, lead 4: 86, lead 5: 84, lead 6: 84, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Rows by lead, 3"+ at 12:1 (0.25"+ water), available rows of leads 1-7: lead 1: 291, lead 2: 292, lead 3: 297, lead 4: 297, lead 5: 297, lead 6: 297, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Matched period end minus the window's end, by lead (every row of this table, before the amount slices): lead 1: +1 h: 911; lead 2: +1 h: 911; lead 3: +1 h: 911; lead 4: +1 h: 911; lead 5: +1 h: 911; lead 6: +1 h: 911; lead 7: none. Where the offset differs between leads, a comparison of leads also compares different hours.

## (b) SNOTEL gauges co-located with their Blend grid point, water

| Slice (backtest: the Blend (model only, not our call), seasons 2020-21 to 2025-26; co-located gauges) | Rows | Independent storms | Status | Range hit (p10–p90) | Mean width (in) | Interval score | Mean abs err of p50 (in) | Bias, p50 minus observed (in) | Range hit by season |
|---|---|---|---|---|---|---|---|---|---|
| 6"+ at 12:1 (0.50"+ water), available rows of leads 1-7 | 2320 | 225 | reading size | 62% | 0.94 | 2.05 | 0.44 | -0.20 | 2020-21: 41% (n=299) · 2021-22: 51% (n=232) · 2022-23: 62% (n=427) · 2023-24: 75% (n=527) · 2024-25: 62% (n=518) · 2025-26: 66% (n=317) |
| 12"+ at 12:1 (1.00"+ water), available rows of leads 1-7 | 600 | 82 | description only (never graded) | 55% | 1.25 | 3.36 | 0.69 | -0.39 | 2020-21: 8% (n=49) · 2021-22: 33% (n=57) · 2022-23: 63% (n=128) · 2023-24: 68% (n=149) · 2024-25: 63% (n=130) · 2025-26: 48% (n=87) |
| 3"+ at 12:1 (0.25"+ water), available rows of leads 1-7 | 5046 | 381 | reading size | 64% | 0.75 | 1.48 | 0.32 | -0.11 | 2020-21: 50% (n=701) · 2021-22: 49% (n=649) · 2022-23: 65% (n=994) · 2023-24: 77% (n=1040) · 2024-25: 64% (n=1037) · 2025-26: 70% (n=625) |
| 3"+ at 12:1: lead 1 | 848 | 356 | reading size | 62% | 0.65 | 1.33 | 0.28 | -0.02 | 2020-21: 53% (n=119) · 2021-22: 51% (n=109) · 2022-23: 58% (n=170) · 2023-24: 71% (n=175) · 2024-25: 66% (n=172) · 2025-26: 71% (n=103) |
| 3"+ at 12:1: lead 2-3 | 1706 | 360 | reading size | 63% | 0.73 | 1.39 | 0.29 | -0.06 | 2020-21: 52% (n=238) · 2021-22: 45% (n=223) · 2022-23: 65% (n=340) · 2023-24: 76% (n=351) · 2024-25: 64% (n=343) · 2025-26: 68% (n=211) |
| 3"+ at 12:1: lead 4-7 | 2492 | 358 | reading size | 65% | 0.80 | 1.60 | 0.35 | -0.17 | 2020-21: 49% (n=344) · 2021-22: 51% (n=317) · 2022-23: 68% (n=484) · 2023-24: 80% (n=514) · 2024-25: 64% (n=522) · 2025-26: 71% (n=311) |

- 6"+ at 12:1 (0.50"+ water), available rows of leads 1-7: both 708, Blend only 461, observed only 1151.
- 12"+ at 12:1 (1.00"+ water), available rows of leads 1-7: both 137, Blend only 108, observed only 355.
- 3"+ at 12:1 (0.25"+ water), available rows of leads 1-7: both 1969, Blend only 1179, observed only 1898.
- Rows by lead, 6"+ at 12:1 (0.50"+ water), available rows of leads 1-7: lead 1: 403, lead 2: 412, lead 3: 400, lead 4: 385, lead 5: 371, lead 6: 349, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Rows by lead, 12"+ at 12:1 (1.00"+ water), available rows of leads 1-7: lead 1: 111, lead 2: 103, lead 3: 105, lead 4: 98, lead 5: 93, lead 6: 90, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Rows by lead, 3"+ at 12:1 (0.25"+ water), available rows of leads 1-7: lead 1: 848, lead 2: 852, lead 3: 854, lead 4: 852, lead 5: 834, lead 6: 806, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Matched period end minus the window's end, by lead (every row of this table, before the amount slices): lead 1: -2 h: 3590; lead 2: -2 h: 3590; lead 3: -2 h: 3590; lead 4: +4 h: 3590; lead 5: +4 h: 3590; lead 6: +4 h: 3590; lead 7: none. Where the offset differs between leads, a comparison of leads also compares different hours.

- Gauges left out as mismatched (over 2.5 km from the grid point, or position unknown): Castle Peak (SNOTEL), Copper Mountain (SNOTEL), Grizzly Peak (SNOTEL), Independence Pass (SNOTEL), Phillips Bench (Teton Pass) (SNOTEL), Tower (Buffalo Pass) (SNOTEL); 29184 gauge-day-lead rows.

## (c) Alta-Collins stake, snow: 6"+ and 12"+ membership (the live "slice membership" lines)

| Slice (backtest: the Blend (model only, not our call), seasons 2020-21 to 2025-26; Collins snow) | Rows | Independent storms | Status | Both | Blend only (p50 at the slice's water bar; 0.50" water for 6"+, 1.00" for 12"+) | Stake only (the slice's snow) |
|---|---|---|---|---|---|---|
| 6"+, available rows of leads 1-7 | 1288 | 102 | reading size | 533 | 138 | 617 |
| 6"+, lead 1 | 219 | 101 | reading size | 112 | 28 | 79 |
| 6"+, lead 2-3 | 436 | 101 | reading size | 205 | 52 | 179 |
| 6"+, lead 4-7 | 633 | 99 | reading size | 216 | 58 | 359 |
| 12"+, available rows of leads 1-7 | 582 | 63 | description only (never graded) | 103 | 85 | 394 |

- Rows by lead, 6"+, available rows of leads 1-7: lead 1: 219, lead 2: 217, lead 3: 219, lead 4: 215, lead 5: 214, lead 6: 204, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Rows by lead, 12"+, available rows of leads 1-7: lead 1: 102, lead 2: 103, lead 3: 101, lead 4: 95, lead 5: 92, lead 6: 89, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Matched period end minus the window's end, by lead (every row of this table, before the amount slices): lead 1: +1 h: 911; lead 2: +1 h: 911; lead 3: +1 h: 911; lead 4: +1 h: 911; lead 5: +1 h: 911; lead 6: +1 h: 911; lead 7: none. Where the offset differs between leads, a comparison of leads also compares different hours.

## (d) Resort-reported 6"+ mornings at the scored stakes (reported side only: misses, never false alarms)

| Slice (backtest: the Blend (model only, not our call), seasons 2020-21 to 2025-26; stakes/ 6"+ days) | Reported mornings × leads | Independent storms (runs of 6"+ mornings) | Status | Blend p50 at the slice's water bar (both; 0.50" water for 6"+, 1.00" for 12"+) | Blend p90 at it (range reached it) | Neither |
|---|---|---|---|---|---|---|
| 6"+, available rows of leads 1-7 | 4373 | 242 | reading size | 810 | 2810 | 1563 |
| 6"+, lead 1 | 729 | 242 | reading size | 213 | 490 | 239 |
| 6"+, lead 2-3 | 1458 | 242 | reading size | 328 | 953 | 505 |
| 6"+, lead 4-7 | 2186 | 242 | reading size | 269 | 1367 | 819 |
| 12"+, available rows of leads 1-7 | 785 | 77 | description only (never graded) | 52 | 231 | 554 |

- Rows by lead, 6"+, available rows of leads 1-7: lead 1: 729, lead 2: 729, lead 3: 729, lead 4: 729, lead 5: 729, lead 6: 728, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Rows by lead, 12"+, available rows of leads 1-7: lead 1: 131, lead 2: 131, lead 3: 131, lead 4: 131, lead 5: 131, lead 6: 130, lead 7: 0. Represented: 6 of the 7 requested leads (no row at lead 7).
- Matched period end minus the window's end, by lead (every row of this table, before the amount slices): lead 1: +1 h: 729; lead 2: +1 h: 729; lead 3: +1 h: 729; lead 4: +1 h: 729; lead 5: +1 h: 729; lead 6: +1 h: 728; lead 7: none. Where the offset differs between leads, a comparison of leads also compares different hours.

- Mornings left out: Alta: table (c), from the Collins plot's full record: 210; Aspen Highlands: no live site's scored stake: 92; Snowbird: no live site's scored stake: 205; no Blend run at any lead (outside the archive's seasons, or a gap): 24; outside the ski season (Nov 15 to Apr 15): 50.
- The file lists only 6"+ days: a day absent from it may be under 6", unreported or an estimate, so "Blend only" cannot be counted here.

