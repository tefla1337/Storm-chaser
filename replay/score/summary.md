# Replay scores (summary; aggregates only)

Slices and statuses: mirror of PR 51 (scorecard/slices bbbe98b). No significance test is run on this batch (research/PLAN.md §7): every number below is a description. Primary sample: all replays. The tables without recognized and in_sample replays are a sensitivity table, which decides nothing. NBM water days are 06Z to 06Z against SNOTEL's 08Z to 08Z (2 h early; +4 h on day 3, ending 12Z, where the run has no 06Z end).

- NBM snow pairing: 36 baseline site-mornings dropped (CO070: report clock not confirmed at the resort (obs.json confidence)); those rows are scored against the report but have no NBM beside them.
- No --stakes file: the public rows carry no observed amount.

## Main set

Counted snow rows 184; unscorable 8. Counted water rows 178. Leak check: replays whose year was named 34; replays whose snow guess was within 20% (description only) 0; replays with no leak check joined 0.

### Primary: all replays

### all rows
Rows 184, independent storms/replays 57, status: reading size (still a description in this batch).
- Range hit 160/184 = 87% (stated ~80%); bias -0.6"; mean abs err 1.6".
- 6"+ membership: both 21, forecast only 9, reported only 19.
- 12"+ membership: both 3, forecast only 2, reported only 10.
- 3"+ membership: both 53, forecast only 11, reported only 13.
- Closer than the NBM (paired rows 80; ties say nothing): storms where most rows were closer 18, not 13, split 4; rows closer 29, not 23. Our mean abs err 1.6" vs NBM 1.7". A description: no test is run on this batch.

### 6"+ slice
Rows 49, independent storms/replays 22, status: description.
- Range hit 32/49 = 65% (stated ~80%); bias -2.4"; mean abs err 4.3".
- 6"+ membership: both 21, forecast only 9, reported only 19.
- 12"+ membership: both 3, forecast only 2, reported only 10.
- 3"+ membership: both 42, forecast only 3, reported only 4.
- Closer than the NBM (paired rows 26; ties say nothing): storms where most rows were closer 6, not 7, split 4; rows closer 13, not 13. Our mean abs err 3.8" vs NBM 3.8". A description: no test is run on this batch.

### 12"+ slice
Rows 15, independent storms/replays 10, status: description only (never graded). Membership: both 3, forecast only 2, reported only 10.

### 3"+ slice
Rows 77, independent storms/replays 29, status: description.
- Range hit 55/77 = 71% (stated ~80%); bias -1.6"; mean abs err 3.4".
- 6"+ membership: both 21, forecast only 9, reported only 19.
- 12"+ membership: both 3, forecast only 2, reported only 10.
- 3"+ membership: both 53, forecast only 11, reported only 13.
- Closer than the NBM (paired rows 36; ties say nothing): storms where most rows were closer 10, not 9, split 3; rows closer 20, not 16. Our mean abs err 3.3" vs NBM 3.4". A description: no test is run on this batch.

### 3"+ lead 1
Rows 35, independent storms/replays 18, status: description.
- Range hit 22/35 = 63% (stated ~80%); bias -1.6"; mean abs err 3.4".
- 6"+ membership: both 11, forecast only 5, reported only 5.
- 12"+ membership: both 2, forecast only 0, reported only 6.
- 3"+ membership: both 25, forecast only 4, reported only 6.
- Closer than the NBM (paired rows 24; ties say nothing): storms where most rows were closer 7, not 7, split 3; rows closer 13, not 11. Our mean abs err 3.6" vs NBM 3.6". A description: no test is run on this batch.

### 3"+ lead 2-3
Rows 42, independent storms/replays 22, status: description.
- Range hit 33/42 = 79% (stated ~80%); bias -1.5"; mean abs err 3.4".
- 6"+ membership: both 10, forecast only 4, reported only 14.
- 12"+ membership: both 1, forecast only 2, reported only 4.
- 3"+ membership: both 28, forecast only 7, reported only 7.
- Closer than the NBM (paired rows 12; ties say nothing): storms where most rows were closer 4, not 3, split 2; rows closer 7, not 5. Our mean abs err 2.6" vs NBM 3.1". A description: no test is run on this batch.

### 3"+ lead 4-7
Rows 0, independent storms/replays 0, status: thin: counts only.

### stratum storm
Rows 78, independent storms/replays 23, status: description.
- Range hit 64/78 = 82% (stated ~80%); bias -0.9"; mean abs err 2.5".
- 6"+ membership: both 17, forecast only 8, reported only 14.
- 12"+ membership: both 3, forecast only 2, reported only 8.
- 3"+ membership: both 42, forecast only 7, reported only 5.
- Closer than the NBM (paired rows 36; ties say nothing): storms where most rows were closer 7, not 7, split 4; rows closer 16, not 15. Our mean abs err 2.1" vs NBM 2.2". A description: no test is run on this batch.

### stratum light
Rows 61, independent storms/replays 23, status: description.
- Range hit 52/61 = 85% (stated ~80%); bias -0.7"; mean abs err 1.4".
- 6"+ membership: both 4, forecast only 1, reported only 5.
- 12"+ membership: both 0, forecast only 0, reported only 2.
- 3"+ membership: both 11, forecast only 4, reported only 6.
- Closer than the NBM (paired rows 24; ties say nothing): storms where most rows were closer 8, not 5, split 0; rows closer 10, not 6. Our mean abs err 2.0" vs NBM 2.3". A description: no test is run on this batch.

### stratum dry
Rows 45, independent storms/replays 11, status: description.
- Range hit 44/45 = 98% (stated ~80%); bias -0.0"; mean abs err 0.3".
- 6"+ membership: both 0, forecast only 0, reported only 0.
- 12"+ membership: both 0, forecast only 0, reported only 0.
- 3"+ membership: both 0, forecast only 0, reported only 2.
- Closer than the NBM (paired rows 20; ties say nothing): storms where most rows were closer 3, not 1, split 0; rows closer 3, not 2. Our mean abs err 0.3" vs NBM 0.3". A description: no test is run on this batch.

### season 2023-24
Rows 60, independent storms/replays 19, status: description.
- Range hit 48/60 = 80% (stated ~80%); bias -1.4"; mean abs err 2.0".
- 6"+ membership: both 6, forecast only 2, reported only 8.
- 12"+ membership: both 1, forecast only 1, reported only 6.
- 3"+ membership: both 19, forecast only 4, reported only 8.
- Closer than the NBM (paired rows 24; ties say nothing): storms where most rows were closer 8, not 3, split 1; rows closer 12, not 6. Our mean abs err 1.7" vs NBM 1.9". A description: no test is run on this batch.

### season 2024-25
Rows 58, independent storms/replays 18, status: description.
- Range hit 50/58 = 86% (stated ~80%); bias -0.2"; mean abs err 1.6".
- 6"+ membership: both 9, forecast only 4, reported only 8.
- 12"+ membership: both 1, forecast only 1, reported only 0.
- 3"+ membership: both 20, forecast only 4, reported only 4.
- Closer than the NBM (paired rows 27; ties say nothing): storms where most rows were closer 2, not 4, split 2; rows closer 6, not 9. Our mean abs err 1.4" vs NBM 1.3". A description: no test is run on this batch.

### season 2025-26
Rows 66, independent storms/replays 20, status: description.
- Range hit 62/66 = 94% (stated ~80%); bias -0.3"; mean abs err 1.2".
- 6"+ membership: both 6, forecast only 3, reported only 3.
- 12"+ membership: both 1, forecast only 0, reported only 4.
- 3"+ membership: both 14, forecast only 3, reported only 1.
- Closer than the NBM (paired rows 29; ties say nothing): storms where most rows were closer 8, not 6, split 1; rows closer 11, not 8. Our mean abs err 1.8" vs NBM 2.0". A description: no test is run on this batch.

- Range hit reweighted to the eligible issue days (a description): 88% over 9 of 9 region x stratum cells (cell: mean of its replays' own hit rates x eligible region-days: Colorado dry 100% of 3 replays x 87, Colorado light 89% of 4 replays x 65, Colorado storm 78% of 5 replays x 146, Jackson dry 100% of 3 replays x 114, Jackson light 73% of 4 replays x 71, Jackson storm 88% of 5 replays x 113, Utah dry 83% of 3 replays x 113, Utah light 88% of 4 replays x 45, Utah storm 90% of 5 replays x 140).

### Water (SNOTEL)
- Our range hit 157/178; bias -0.07". NBM p50 bias -0.03" on 89 paired rows. Left out of the NBM pairing: 89 multi-day rows whose NBM periods are not contiguous (the 06z run's D+2 period ends 06Z and its D+3 period starts 12Z: a 6 h hole, so the two p50s are not added).
- NBM qmd p10-p90 on day 1 alone, beside that day's SNOTEL: hit 64/89.
- NBM qmd p10-p90 on day 2 alone, beside that day's SNOTEL: hit 60/89.
- NBM qmd p10-p90 on day 3 alone, beside that day's SNOTEL: hit 68/89.

### Sensitivity (decides nothing): without recognized and in_sample replays

### all rows
Rows 2, independent storms/replays 2, status: thin: counts only.

### 6"+ slice
Rows 1, independent storms/replays 1, status: thin: counts only.

### 12"+ slice
Rows 1, independent storms/replays 1, status: description only (never graded). Membership: both 0, forecast only 0, reported only 1.

### 3"+ slice
Rows 1, independent storms/replays 1, status: thin: counts only.

### 3"+ lead 1
Rows 1, independent storms/replays 1, status: thin: counts only.

### 3"+ lead 2-3
Rows 0, independent storms/replays 0, status: thin: counts only.

### 3"+ lead 4-7
Rows 0, independent storms/replays 0, status: thin: counts only.

### stratum storm
Rows 0, independent storms/replays 0, status: thin: counts only.

### stratum light
Rows 2, independent storms/replays 2, status: thin: counts only.

### stratum dry
Rows 0, independent storms/replays 0, status: thin: counts only.

### season 2023-24
Rows 0, independent storms/replays 0, status: thin: counts only.

### season 2024-25
Rows 0, independent storms/replays 0, status: thin: counts only.

### season 2025-26
Rows 2, independent storms/replays 2, status: thin: counts only.

- Range hit reweighted to the eligible issue days (a description): 50% over 1 of 9 region x stratum cells (cell: mean of its replays' own hit rates x eligible region-days: Utah light 50% of 1 replays x 45; no counted replay in: Colorado dry, Colorado light, Colorado storm, Jackson dry, Jackson light, Jackson storm, Utah dry, Utah storm).

### Water (SNOTEL)
- Our range hit 2/2; bias -0.03". NBM p50 bias -0.05" on 1 paired rows. Left out of the NBM pairing: 1 multi-day rows whose NBM periods are not contiguous (the 06z run's D+2 period ends 06Z and its D+3 period starts 12Z: a 6 h hole, so the two p50s are not added).
- NBM qmd p10-p90 on day 1 alone, beside that day's SNOTEL: hit 0/1.
- NBM qmd p10-p90 on day 2 alone, beside that day's SNOTEL: hit 1/1.
- NBM qmd p10-p90 on day 3 alone, beside that day's SNOTEL: hit 1/1.

## Surprise set (picked on the outcome; never pooled)

Counted snow rows 64; unscorable 0. Counted water rows 58. Leak check: replays whose year was named 11; replays whose snow guess was within 20% (description only) 0; replays with no leak check joined 0.

### Primary: all replays

### all rows
Rows 64, independent storms/replays 22, status: description.
- Range hit 51/64 = 80% (stated ~80%); bias -1.3"; mean abs err 1.8".
- 6"+ membership: both 4, forecast only 0, reported only 13.
- 12"+ membership: both 0, forecast only 0, reported only 1.
- 3"+ membership: both 17, forecast only 3, reported only 13.
- Closer than the NBM (paired rows 28; ties say nothing): storms where most rows were closer 9, not 5, split 2; rows closer 17, not 8. Our mean abs err 2.2" vs NBM 2.5". A description: no test is run on this batch.

### 6"+ slice
Rows 17, independent storms/replays 12, status: thin: counts only.

### 12"+ slice
Rows 1, independent storms/replays 1, status: description only (never graded). Membership: both 0, forecast only 0, reported only 1.

### 3"+ slice
Rows 33, independent storms/replays 12, status: description.
- Range hit 21/33 = 64% (stated ~80%); bias -2.5"; mean abs err 3.2".
- 6"+ membership: both 4, forecast only 0, reported only 13.
- 12"+ membership: both 0, forecast only 0, reported only 1.
- 3"+ membership: both 17, forecast only 3, reported only 13.
- Closer than the NBM (paired rows 19; ties say nothing): storms where most rows were closer 6, not 5, split 1; rows closer 12, not 7. Our mean abs err 3.2" vs NBM 3.5". A description: no test is run on this batch.

### 3"+ lead 1
Rows 16, independent storms/replays 9, status: thin: counts only.

### 3"+ lead 2-3
Rows 17, independent storms/replays 8, status: thin: counts only.

### 3"+ lead 4-7
Rows 0, independent storms/replays 0, status: thin: counts only.

### season 2023-24
Rows 18, independent storms/replays 7, status: thin: counts only.

### season 2024-25
Rows 26, independent storms/replays 8, status: description.
- Range hit 20/26 = 77% (stated ~80%); bias -1.2"; mean abs err 1.5".
- 6"+ membership: both 1, forecast only 0, reported only 6.
- 12"+ membership: both 0, forecast only 0, reported only 0.
- 3"+ membership: both 4, forecast only 1, reported only 4.
- Closer than the NBM (paired rows 12; ties say nothing): storms where most rows were closer 4, not 1, split 1; rows closer 7, not 2. Our mean abs err 1.8" vs NBM 2.0". A description: no test is run on this batch.

### season 2025-26
Rows 20, independent storms/replays 7, status: description.
- Range hit 16/20 = 80% (stated ~80%); bias -1.4"; mean abs err 1.6".
- 6"+ membership: both 3, forecast only 0, reported only 2.
- 12"+ membership: both 0, forecast only 0, reported only 0.
- 3"+ membership: both 6, forecast only 0, reported only 6.
- Closer than the NBM (paired rows 9; ties say nothing): storms where most rows were closer 2, not 1, split 1; rows closer 7, not 2. Our mean abs err 2.2" vs NBM 2.9". A description: no test is run on this batch.

### Water (SNOTEL)
- Our range hit 50/58; bias -0.06". NBM p50 bias -0.02" on 29 paired rows. Left out of the NBM pairing: 29 multi-day rows whose NBM periods are not contiguous (the 06z run's D+2 period ends 06Z and its D+3 period starts 12Z: a 6 h hole, so the two p50s are not added).
- NBM qmd p10-p90 on day 1 alone, beside that day's SNOTEL: hit 21/29.
- NBM qmd p10-p90 on day 2 alone, beside that day's SNOTEL: hit 20/29.
- NBM qmd p10-p90 on day 3 alone, beside that day's SNOTEL: hit 18/29.

### Sensitivity (decides nothing): without recognized and in_sample replays

No counted snow rows.

### Water (SNOTEL)
No counted water rows.

