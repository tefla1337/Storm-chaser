# Replay batch 2: formula, forecaster and raw NBM (summary; aggregates only)

Packet replay-v2. Statistic (research/PLAN.md §7 Batch 2): d = A's absolute error minus B's, inches (below 0: A closer); rows averaged within a replay, replays weighted by eligible region-days of their region and stratum over the replays drawn there (batch 2's own eligible list, strata_shares.csv, not §7's 894: T is weighted to batch 2's eligible days); 90% interval from 10000 resamples (seed 20261220) of storm clusters (issue days within 2 days, any region, chained). Slices are unions: a row is in a comparison's slice if the report or either of its two most likely numbers reached the bar. Verdict sites: Alta, Jackson Hole, Grand Targhee, Steamboat, Arapahoe Basin (Jackson Hole and Steamboat: the resort headline). NBM pairs: exact tiling only. Archive NBM v4.1 to v4.3 and a thin packet.

## Primary

- **T1** (formula against raw NBM, 3"+ union slice, NBM-pair rows; primary): T +0.06" 90% [-0.21, +0.34]; rows 81, replays 42, clusters 29.
- **T2** (formula against forecaster, 3"+ union slice): T +0.65" 90% [+0.21, +1.21]; rows 118, replays 49, clusters 32.
- 6"+: T1 T +0.17" 90% [-0.22, +0.56]; rows 52, replays 32, clusters 23; T2 T +1.02" 90% [+0.46, +1.74]; rows 78, replays 40, clusters 27.
- Season check on T1 (ROADMAP §3; a season counts at 10+ rows from 3+ clusters; all three must count and none be above 0; pooled 20+ rows): does not pass; 2023-24 T +0.16" 90% [-0.90, +1.41]; rows 15, replays 8, clusters 5; 2024-25 T +0.00" 90% [-0.00, +0.00]; rows 35, replays 18, clusters 11; 2025-26 T +0.09" 90% [-0.42, +0.52]; rows 31, replays 16, clusters 13.
- 2023-24 counts for the season check: yes (15 rows from 5 clusters; its eligible days hold few NBM pairs, so a season that does not count is a thin season, not the formula failing).
- Sensitivity, T2 without recognized and in_sample replays: not separable (5 clusters, under 20).

**Result 2: no better than NBM.**


## Cut (a): ranges (secondary; cannot make result 1)

- forecaster coverage on rows its own most likely put at 3"+: 84% 90% [78%, 90%]; rows 105, replays 48, clusters 31. In the three-way 3"+ union slice (lowered by its membership): 85% 90% [77%, 92%]; rows 84, replays 43, clusters 29.
- formula coverage on rows its own most likely put at 3"+: 71% 90% [63%, 80%]; rows 91, replays 43, clusters 28; too narrow. In the three-way 3"+ union slice (lowered by its membership): 75% 90% [66%, 83%]; rows 84, replays 43, clusters 29.
  - interval score, formula against forecaster (paired, 3"+ union): T +3.85" 90% [+1.60, +6.73]; rows 118, replays 49, clusters 32.
- F0 coverage on rows its own most likely put at 3"+: 77% 90% [69%, 84%]; rows 88, replays 43, clusters 28. In the three-way 3"+ union slice (lowered by its membership): 81% 90% [73%, 89%]; rows 84, replays 43, clusters 29.
  - interval score, F0 against forecaster (paired, 3"+ union): T +3.56" 90% [+1.48, +6.27]; rows 118, replays 49, clusters 32.

## Cut (b): membership, three-way union (a description)

- 6"+: forecaster both 32, forecast only 5, reported only 14 (rows 53); formula both 31, forecast only 5, reported only 15 (rows 53); NBM both 32, forecast only 6, reported only 14 (rows 53).
- 12"+: forecaster both 8, forecast only 3, reported only 9 (rows 22); formula both 9, forecast only 2, reported only 8 (rows 22); NBM both 10, forecast only 2, reported only 7 (rows 22).
- T1 and T2 at 6"+: above. Three-way 6"+ union rows: 53.
- The three-way union needs an NBM pair, so every Alta and Grand Targhee lead-2 row, and every lead-2 row in daylight time, is in none of these counts (the forecaster's and the formula's included).

## Cut (c): the forecaster's move off NBM, 6"+ paired rows

- 0.5"+ under NBM: T -0.22" 90% [-1.56, +1.00]; rows 24, replays 17, clusters 12.
- 0.5"+ over NBM: T -0.97" 90% [-1.56, -0.33]; rows 17, replays 14, clusters 13.

## Cut (d): seasons, regions, leads, sites (descriptions)

- season 2023-24: T1 T +0.16" 90% [-0.90, +1.41]; rows 15, replays 8, clusters 5; T2 T +0.83" 90% [+0.24, +1.53]; rows 22, replays 9, clusters 6.
- season 2024-25: T1 T +0.00" 90% [-0.00, +0.00]; rows 35, replays 18, clusters 11; T2 T +0.79" 90% [+0.00, +2.03]; rows 51, replays 21, clusters 13.
- season 2025-26: T1 T +0.09" 90% [-0.42, +0.52]; rows 31, replays 16, clusters 13; T2 T +0.40" 90% [-0.17, +1.00]; rows 45, replays 19, clusters 13.
- region Utah: T1 T +0.16" 90% [-0.35, +0.61]; rows 10, replays 10, clusters 10; T2 T +1.77" 90% [+0.16, +3.71]; rows 22, replays 14, clusters 14.
- region Jackson: T1 T -0.27" 90% [-0.71, +0.08]; rows 34, replays 16, clusters 16; T2 T +0.00" 90% [-0.50, +0.43]; rows 51, replays 18, clusters 18.
- region Colorado: T1 T +0.36" 90% [-0.02, +0.78]; rows 37, replays 16, clusters 16; T2 T +0.58" 90% [+0.10, +1.02]; rows 45, replays 17, clusters 17.
- lead 1: T1 T +0.19" 90% [-0.15, +0.55]; rows 43, replays 30, clusters 22; T2 T +0.66" 90% [+0.12, +1.31]; rows 44, replays 30, clusters 22.
- lead 2: T1 T -0.07" 90% [-0.35, +0.18]; rows 38, replays 28, clusters 20; T2 T +0.91" 90% [+0.31, +1.68]; rows 74, replays 46, clusters 31.
- site CLN (Alta): T1 T +0.16" 90% [-0.35, +0.61]; rows 10, replays 10, clusters 10; T2 T +1.77" 90% [+0.16, +3.71]; rows 22, replays 14, clusters 14.
- site JHRV (Jackson Hole): T1 T -0.17" 90% [-0.66, +0.26]; rows 25, replays 16, clusters 16; T2 T +0.30" 90% [-0.22, +0.80]; rows 27, replays 17, clusters 17.
- site GTFM (Grand Targhee): T1 T -0.39" 90% [-1.24, +0.20]; rows 9, replays 9, clusters 9; T2 T -0.35" 90% [-1.07, +0.24]; rows 24, replays 16, clusters 16.
- site STORM (Steamboat): T1 T +0.45" 90% [+0.03, +0.86]; rows 21, replays 15, clusters 15; T2 T +0.98" 90% [+0.22, +1.66]; rows 25, replays 17, clusters 17.
- site SCEC2 (Arapahoe Basin): T1 T +0.37" 90% [-0.15, +1.16]; rows 16, replays 13, clusters 13; T2 T +0.09" 90% [-0.23, +0.42]; rows 20, replays 15, clusters 15.
- Storms and replay units apart: T1 3"+ holds 42 replays in 29 clusters; T2 49 replays in 32 clusters.

### Beside: Winter Park, Snowmass, Copper (no confirmed report clock; in no verdict)

- CABTP (Winter Park): T1 no rows; T2 T +0.13" 90% [-0.28, +0.53]; rows 20, replays 14, clusters 14.
- SMASS (Aspen Snowmass): T1 no rows; T2 T -0.28" 90% [-1.03, +0.55]; rows 16, replays 12, clusters 12.
- CO070 (Copper Mountain): T1 no rows; T2 T +0.44" 90% [+0.08, +0.79]; rows 18, replays 14, clusters 14.

## Sensitivity (decides nothing; can remove a reading, never make one): forecaster cuts without recognized and in_sample replays

- T2 3"+: not separable (5 clusters, under 20).
- T2 6"+: not separable (5 clusters, under 20).
- forecaster coverage, own 3"+: 100% 90% [100%, 100%]; rows 10, replays 6, clusters 5.
- cut (a) interval score, formula against forecaster (paired, 3"+ union): T +2.23" 90% [+0.50, +3.50]; rows 16, replays 6, clusters 5.
- cut (a) interval score, F0 against forecaster (paired, 3"+ union): T +3.19" 90% [+0.79, +4.97]; rows 16, replays 6, clusters 5.
- cut (c) 0.5"+ under NBM: T -2.39" 90% [-3.08, -1.75]; rows 2, replays 2, clusters 2.
- cut (c) 0.5"+ over NBM: T -2.18" 90% [-3.21, -1.06]; rows 2, replays 2, clusters 2.

## Leak check (forecaster cuts only; NBM and the formula need none)

- Leak forms not joined: 0.
- recognized (an amount or the character of days 1 to 3 from memory): 40 of 60 joined.
- season_named (logged; decides nothing): 58.
- D+1..D+3 snow at the stratifier's site within 20% of the report (a description): leak session 20 of 58; forecaster 16 of 58.
