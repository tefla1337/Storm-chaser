# Big-day under-call: the diagnosis (bigday-v1)

research/PLAN.md §9 step 1. Aggregates only: no row, date, residual or observed amount; a cell under 20 rows prints counts only. Q = report / forecast; the primary statistic is a cell's median Q with its 90% interval (10,000 resamples of the cell's units, seed 20261221, nearest rank); the rest are descriptions. Q prints to one decimal; labels were read before rounding. Units: pool A §8's blocks (a site cell resamples its region's blocks), pool B site report windows, pool C §7 batch 2's storm clusters. Pools are never pooled with each other; leads are never pooled.

## Outcome (pool A): 2

A site-specific under-call in the cells named (season check passed). Step 2 (S1) runs on those only, as a later PR.
Cells: JHRV lead 2, GTFM lead 2.

Outcomes 5 and 6 build nothing: pool B and C cells below are calibration only, each pool on its own (no "ours lower"; a comparison needs paired calls, the live card's system against NBM on 6"+ rows); Jackson's Bowl and headline lines print side by side with no label. Steamboat summit against mid and Jackson's Rendezvous Bowl against Raymer on live rows: dropped. The live scorer shows a compare stake beside the scored one and never scores it (score_forecasts.py, "Snow score"), so it is not kept as scored truth (PLAN §9, "Site against target").

## Verdict cells (pool A, B6, five sites, two leads)

| cell | label | season check |
|---|---|---|
| CLN lead 1 | not separable | fails |
| CLN lead 2 | not separable | fails |
| JHRV lead 1 | not separable | fails |
| JHRV lead 2 | low | passes |
| GTFM lead 1 | not separable | fails |
| GTFM lead 2 | low | passes |
| STORM lead 1 | high | fails |
| STORM lead 2 | not separable | fails |
| SCEC2 lead 1 | counts only | unavailable |
| SCEC2 lead 2 | none | fails |

## Pool A: archive raw NBM, 2022-23 to 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 59 | 42 | 0 | 0.9 [0.7, 1.1] | 1.2 | 0.44 | 0.0 / 0.4 / 1.6 / 2.7 | 0.36 | description |  |  |
| CLN | lead 1 | B6 | 66 | 48 | 0 | 0.9 [0.8, 1.1] | 1.0 | 0.42 | 0.4 / 0.6 / 1.3 / 1.6 | 0.70 | not separable | fails (4 counting, 4 under 1.00) |  |
| CLN | lead 1 | B12 | 55 | 37 | 0 | 0.8 [0.7, 0.9] | 0.8 | 0.29 | 0.4 / 0.5 / 1.1 / 1.2 | 0.67 | description |  |  |
| CLN | lead 2 | M | 78 | 38 | 78 | 1.2 [0.9, 1.6] | 1.5 | 0.58 | 0.1 / 0.6 / 2.1 / 3.2 | 0.47 | description |  |  |
| CLN | lead 2 | B6 | 92 | 41 | 92 | 1.3 [1.1, 1.4] | 1.3 | 0.62 | 0.4 / 0.7 / 1.7 / 2.5 | 0.74 | not separable | fails (4 counting, 2 under 1.00) |  |
| CLN | lead 2 | B12 | 104 | 36 | 104 | 0.9 [0.8, 1.0] | 1.0 | 0.45 | 0.5 / 0.7 / 1.4 / 1.6 | 0.82 | description |  |  |
| JHRV | lead 1 | M | 63 | 39 | 0 | 1.4 [1.3, 1.6] | 1.5 | 0.75 | 0.6 / 1.0 / 1.9 / 2.6 | 0.63 | description |  |  |
| JHRV | lead 1 | B6 | 54 | 37 | 0 | 1.1 [0.9, 1.3] | 1.1 | 0.56 | 0.6 / 0.8 / 1.4 / 1.6 | 0.87 | not separable | fails (3 counting, 1 under 1.00) |  |
| JHRV | lead 1 | B12 | 16 | 10 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 2 | M | 88 | 37 | 27 | 1.7 [1.4, 2.0] | 1.8 | 0.80 | 0.7 / 1.1 / 2.4 / 3.2 | 0.67 | description |  |  |
| JHRV | lead 2 | B6 | 83 | 32 | 19 | 1.5 [1.3, 1.8] | 1.6 | 0.80 | 0.7 / 1.1 / 2.1 / 2.3 | 0.90 | low | passes (4 counting, 0 under 1.00) |  |
| JHRV | lead 2 | B12 | 38 | 16 | 2 | 1.2 [1.0, 1.4] | 1.3 | 0.71 | 0.7 / 0.9 / 1.5 / 1.8 | 0.92 | description |  |  |
| GTFM | lead 1 | M | 71 | 49 | 0 | 1.1 [0.9, 1.2] | 1.2 | 0.54 | 0.4 / 0.6 / 1.6 / 2.0 | 0.38 | description |  |  |
| GTFM | lead 1 | B6 | 52 | 35 | 0 | 0.8 [0.7, 1.0] | 0.9 | 0.37 | 0.4 / 0.6 / 1.2 / 1.3 | 0.65 | not separable | fails (2 counting, 2 under 1.00) |  |
| GTFM | lead 1 | B12 | 11 | 9 | 0 | counts only | | | | |  |  |  |
| GTFM | lead 2 | M | 78 | 38 | 78 | 1.1 [0.9, 1.3] | 1.3 | 0.54 | 0.4 / 0.7 / 1.7 / 2.4 | 0.44 | description |  |  |
| GTFM | lead 2 | B6 | 77 | 30 | 77 | 1.3 [1.2, 1.4] | 1.3 | 0.68 | 0.5 / 0.9 / 1.6 / 2.1 | 0.84 | low | passes (4 counting, 0 under 1.00) |  |
| GTFM | lead 2 | B12 | 24 | 10 | 24 | 0.9 [0.8, 1.1] | 1.0 | 0.42 | 0.4 / 0.7 / 1.4 / 1.7 | 0.62 | description |  |  |
| STORM | lead 1 | M | 79 | 51 | 0 | 0.7 [0.6, 1.0] | 0.9 | 0.34 | 0.2 / 0.5 / 1.2 / 1.8 | 0.20 | description |  |  |
| STORM | lead 1 | B6 | 71 | 48 | 0 | 0.8 [0.6, 0.8] | 0.8 | 0.23 | 0.3 / 0.4 / 1.0 / 1.3 | 0.58 | high | fails (4 counting, 4 under 1.00) |  |
| STORM | lead 1 | B12 | 28 | 21 | 0 | 0.5 [0.5, 0.6] | 0.6 | 0.04 | 0.4 / 0.5 / 0.7 / 0.8 | 0.25 | description |  |  |
| STORM | lead 2 | M | 113 | 47 | 22 | 0.9 [0.9, 1.1] | 1.1 | 0.42 | 0.0 / 0.6 / 1.6 / 2.1 | 0.38 | description |  |  |
| STORM | lead 2 | B6 | 107 | 40 | 28 | 0.9 [0.7, 1.0] | 0.9 | 0.44 | 0.2 / 0.5 / 1.2 / 1.7 | 0.65 | not separable | fails (4 counting, 2 under 1.00) |  |
| STORM | lead 2 | B12 | 51 | 23 | 5 | 0.7 [0.6, 0.8] | 0.7 | 0.18 | 0.4 / 0.5 / 0.9 / 1.1 | 0.55 | description |  |  |
| CABTP | lead 1 | M | 50 | 37 | 0 | 1.2 [1.0, 1.3] | 1.2 | 0.62 | 0.4 / 0.7 / 1.5 / 2.0 | 0.36 | description |  |  |
| CABTP | lead 1 | B6 | 25 | 19 | 0 | 1.1 [0.8, 1.3] | 1.1 | 0.64 | 0.3 / 0.6 / 1.4 / 1.7 | 0.72 | description |  |  |
| CABTP | lead 1 | B12 | 4 | 4 | 0 | counts only | | | | |  |  |  |
| CABTP | lead 2 | M | 110 | 45 | 31 | 1.1 [0.8, 1.3] | 1.3 | 0.51 | 0.3 / 0.5 / 1.8 / 2.4 | 0.45 | description |  |  |
| CABTP | lead 2 | B6 | 56 | 28 | 17 | 1.0 [0.9, 1.2] | 1.1 | 0.48 | 0.3 / 0.7 / 1.5 / 2.2 | 0.73 | description |  |  |
| CABTP | lead 2 | B12 | 9 | 8 | 3 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | M | 57 | 36 | 0 | 0.7 [0.6, 0.8] | 0.8 | 0.30 | 0.3 / 0.4 / 1.1 / 1.6 | 0.19 | description |  |  |
| SCEC2 | lead 1 | B6 | 19 | 18 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | B12 | 5 | 5 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 2 | M | 86 | 41 | 24 | 0.7 [0.7, 1.0] | 1.0 | 0.38 | 0.3 / 0.6 / 1.4 / 1.9 | 0.26 | description |  |  |
| SCEC2 | lead 2 | B6 | 40 | 18 | 15 | 0.8 [0.6, 1.0] | 0.9 | 0.33 | 0.3 / 0.5 / 1.0 / 1.6 | 0.60 | none | fails (2 counting, 2 under 1.00) |  |
| SCEC2 | lead 2 | B12 | 4 | 4 | 1 | counts only | | | | |  |  |  |
| CO070 | lead 1 | M | 58 | 39 | 0 | 0.9 [0.8, 1.3] | 1.1 | 0.43 | 0.3 / 0.6 / 1.5 / 1.8 | 0.36 | description |  |  |
| CO070 | lead 1 | B6 | 26 | 23 | 0 | 0.8 [0.7, 1.1] | 0.9 | 0.42 | 0.4 / 0.6 / 1.2 / 1.5 | 0.58 | description |  |  |
| CO070 | lead 1 | B12 | 3 | 3 | 0 | counts only | | | | |  |  |  |
| CO070 | lead 2 | M | 97 | 38 | 23 | 1.0 [0.9, 1.2] | 1.1 | 0.49 | 0.4 / 0.6 / 1.6 / 2.1 | 0.39 | description |  |  |
| CO070 | lead 2 | B6 | 48 | 22 | 14 | 1.1 [0.9, 1.2] | 1.1 | 0.56 | 0.5 / 0.8 / 1.4 / 1.5 | 0.79 | description |  |  |
| CO070 | lead 2 | B12 | 7 | 6 | 0 | counts only | | | | |  |  |  |
| SMASS | lead 1 | M | 56 | 39 | 0 | 1.2 [1.2, 1.4] | 1.3 | 0.73 | 0.6 / 1.0 / 1.6 / 2.0 | 0.41 | description |  |  |
| SMASS | lead 1 | B6 | 22 | 19 | 0 | 1.1 [0.9, 1.3] | 1.1 | 0.59 | 0.6 / 0.8 / 1.4 / 1.5 | 0.77 | description |  |  |
| SMASS | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  |  |
| SMASS | lead 2 | M | 86 | 37 | 19 | 1.6 [1.5, 1.8] | 1.8 | 0.84 | 0.8 / 1.2 / 2.4 / 2.9 | 0.70 | description |  |  |
| SMASS | lead 2 | B6 | 40 | 26 | 14 | 1.3 [1.0, 1.6] | 1.3 | 0.65 | 0.6 / 0.8 / 1.8 / 2.1 | 0.72 | description |  |  |
| SMASS | lead 2 | B12 | 5 | 4 | 1 | counts only | | | | |  |  |  |
| Utah | lead 1 | M | 59 | 42 | 0 | 0.9 [0.7, 1.1] | 1.2 | 0.44 | 0.0 / 0.4 / 1.6 / 2.7 | 0.36 | description |  |  |
| Utah | lead 1 | B6 | 66 | 48 | 0 | 0.9 [0.8, 1.1] | 1.0 | 0.42 | 0.4 / 0.6 / 1.3 / 1.6 | 0.70 | description |  |  |
| Utah | lead 1 | B12 | 55 | 37 | 0 | 0.8 [0.7, 0.9] | 0.8 | 0.29 | 0.4 / 0.5 / 1.1 / 1.2 | 0.67 | description |  |  |
| Utah | lead 2 | M | 78 | 38 | 78 | 1.2 [0.9, 1.6] | 1.5 | 0.58 | 0.1 / 0.6 / 2.1 / 3.2 | 0.47 | description |  |  |
| Utah | lead 2 | B6 | 92 | 41 | 92 | 1.3 [1.1, 1.4] | 1.3 | 0.62 | 0.4 / 0.7 / 1.7 / 2.5 | 0.74 | description |  |  |
| Utah | lead 2 | B12 | 104 | 36 | 104 | 0.9 [0.8, 1.0] | 1.0 | 0.45 | 0.5 / 0.7 / 1.4 / 1.6 | 0.82 | description |  |  |
| Jackson | lead 1 | M | 134 | 61 | 0 | 1.2 [1.1, 1.4] | 1.3 | 0.63 | 0.5 / 0.8 / 1.7 / 2.4 | 0.50 | description |  |  |
| Jackson | lead 1 | B6 | 106 | 47 | 0 | 0.9 [0.8, 1.1] | 1.0 | 0.46 | 0.5 / 0.7 / 1.3 / 1.6 | 0.76 | description |  |  |
| Jackson | lead 1 | B12 | 27 | 13 | 0 | 0.8 [0.7, 0.9] | 0.9 | 0.30 | 0.5 / 0.7 / 1.1 / 1.5 | 0.59 | description |  |  |
| Jackson | lead 2 | M | 166 | 47 | 105 | 1.4 [1.2, 1.6] | 1.6 | 0.67 | 0.5 / 0.9 / 2.1 / 3.0 | 0.56 | description |  |  |
| Jackson | lead 2 | B6 | 160 | 34 | 96 | 1.4 [1.3, 1.5] | 1.5 | 0.74 | 0.6 / 1.0 / 1.9 / 2.3 | 0.88 | description |  |  |
| Jackson | lead 2 | B12 | 62 | 16 | 26 | 1.1 [0.9, 1.3] | 1.2 | 0.60 | 0.6 / 0.8 / 1.5 / 1.8 | 0.81 | description |  |  |
| Colorado | lead 1 | M | 300 | 73 | 0 | 1.0 [0.9, 1.1] | 1.0 | 0.47 | 0.3 / 0.6 / 1.4 / 1.9 | 0.30 | description |  |  |
| Colorado | lead 1 | B6 | 163 | 60 | 0 | 0.8 [0.8, 1.0] | 0.9 | 0.37 | 0.3 / 0.5 / 1.2 / 1.5 | 0.61 | description |  |  |
| Colorado | lead 1 | B12 | 42 | 25 | 0 | 0.6 [0.5, 0.7] | 0.7 | 0.19 | 0.4 / 0.5 / 0.8 / 1.1 | 0.36 | description |  |  |
| Colorado | lead 2 | M | 492 | 54 | 119 | 1.1 [1.0, 1.2] | 1.3 | 0.52 | 0.3 / 0.6 / 1.8 / 2.4 | 0.43 | description |  |  |
| Colorado | lead 2 | B6 | 291 | 47 | 88 | 1.0 [0.9, 1.1] | 1.0 | 0.48 | 0.3 / 0.6 / 1.4 / 1.9 | 0.69 | description |  |  |
| Colorado | lead 2 | B12 | 76 | 25 | 10 | 0.8 [0.7, 0.9] | 0.9 | 0.32 | 0.4 / 0.6 / 1.1 / 1.3 | 0.61 | description |  |  |
| all | lead 1 | M | 493 | 176 | 0 | 1.0 [1.0, 1.1] | 1.1 | 0.51 | 0.3 / 0.6 / 1.5 / 2.1 | 0.36 | description |  |  |
| all | lead 1 | B6 | 335 | 155 | 0 | 0.9 [0.8, 1.0] | 1.0 | 0.41 | 0.4 / 0.6 / 1.3 / 1.5 | 0.67 | description |  |  |
| all | lead 1 | B12 | 124 | 75 | 0 | 0.7 [0.7, 0.8] | 0.8 | 0.26 | 0.4 / 0.5 / 1.0 / 1.2 | 0.55 | description |  |  |
| all | lead 2 | M | 736 | 139 | 302 | 1.2 [1.1, 1.2] | 1.4 | 0.56 | 0.3 / 0.7 / 1.9 / 2.7 | 0.46 | description |  |  |
| all | lead 2 | B6 | 543 | 122 | 276 | 1.1 [1.0, 1.2] | 1.2 | 0.58 | 0.4 / 0.7 / 1.6 / 2.1 | 0.76 | description |  |  |
| all | lead 2 | B12 | 242 | 77 | 140 | 0.9 [0.9, 1.0] | 1.0 | 0.45 | 0.5 / 0.7 / 1.3 / 1.6 | 0.75 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2023-24

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | B6 | 22 | 12 | 0 | 1.0 [0.9, 1.4] | 1.2 | 0.50 | 0.7 / 0.9 / 1.5 / 1.6 | 0.86 | description |  |  |
| CLN | lead 2 | B6 | 28 | 11 | 28 | 1.5 [1.1, 1.8] | 1.5 | 0.79 | 0.6 / 1.1 / 1.9 / 2.6 | 0.86 | description |  |  |
| CLN | lead 2 | B12 | 25 | 8 | 25 | 0.9 [0.8, 1.4] | 1.0 | 0.40 | 0.6 / 0.8 / 1.4 / 1.5 | 0.92 | description |  |  |
| JHRV | lead 2 | M | 23 | 10 | 6 | 1.5 [1.1, 2.5] | 1.9 | 0.78 | 0.6 / 1.1 / 2.9 / 3.5 | 0.57 | description |  |  |
| STORM | lead 1 | B6 | 23 | 15 | 0 | 1.0 [0.9, 1.0] | 0.9 | 0.35 | 0.3 / 0.6 / 1.2 / 1.4 | 0.70 | description |  |  |
| STORM | lead 2 | M | 24 | 12 | 5 | 1.0 [0.9, 1.3] | 1.6 | 0.50 | 0.5 / 0.6 / 1.9 / 3.4 | 0.46 | description |  |  |
| STORM | lead 2 | B6 | 25 | 11 | 8 | 1.1 [0.9, 1.2] | 1.1 | 0.52 | 0.4 / 0.7 / 1.4 / 1.8 | 0.76 | description |  |  |
| CABTP | lead 2 | M | 24 | 12 | 5 | 1.1 [0.7, 1.9] | 1.4 | 0.50 | 0.3 / 0.6 / 1.9 / 2.8 | 0.46 | description |  |  |
| CO070 | lead 2 | M | 20 | 8 | 4 | 0.9 [0.7, 1.0] | 1.1 | 0.35 | 0.6 / 0.7 / 1.5 / 1.8 | 0.30 | description |  |  |
| SMASS | lead 2 | M | 20 | 11 | 6 | 1.8 [1.3, 2.4] | 2.0 | 0.95 | 1.1 / 1.2 / 2.5 / 3.0 | 0.75 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2022-23

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | B12 | 21 | 15 | 0 | 0.9 [0.7, 1.1] | 0.9 | 0.43 | 0.5 / 0.7 / 1.1 / 1.3 | 0.76 | description |  |  |
| CLN | lead 2 | M | 25 | 8 | 25 | 1.7 [1.0, 2.1] | 1.8 | 0.68 | 0.3 / 0.7 / 2.4 / 3.8 | 0.56 | description |  |  |
| CLN | lead 2 | B6 | 20 | 10 | 20 | 1.6 [1.3, 2.2] | 1.7 | 0.80 | 0.7 / 1.2 / 2.2 / 2.9 | 0.90 | description |  |  |
| CLN | lead 2 | B12 | 31 | 10 | 31 | 1.3 [0.9, 1.6] | 1.3 | 0.61 | 0.7 / 0.8 / 1.6 / 2.1 | 0.87 | description |  |  |
| JHRV | lead 2 | M | 32 | 9 | 12 | 1.8 [1.4, 2.0] | 1.8 | 0.81 | 0.9 / 1.2 / 2.3 / 3.1 | 0.72 | description |  |  |
| JHRV | lead 2 | B6 | 22 | 7 | 5 | 1.6 [1.3, 2.3] | 1.8 | 0.77 | 0.8 / 1.1 / 2.3 / 2.8 | 0.95 | description |  |  |
| GTFM | lead 1 | M | 20 | 14 | 0 | 1.0 [0.6, 1.4] | 1.2 | 0.50 | 0.6 / 0.6 / 1.7 / 1.9 | 0.40 | description |  |  |
| STORM | lead 1 | M | 28 | 17 | 0 | 0.9 [0.6, 1.2] | 1.0 | 0.43 | 0.3 / 0.5 / 1.2 / 1.7 | 0.29 | description |  |  |
| STORM | lead 1 | B6 | 23 | 11 | 0 | 0.8 [0.7, 0.8] | 0.8 | 0.26 | 0.4 / 0.6 / 1.0 / 1.3 | 0.70 | description |  |  |
| STORM | lead 2 | M | 35 | 13 | 6 | 1.1 [0.9, 1.6] | 1.3 | 0.54 | 0.5 / 0.6 / 1.9 / 2.1 | 0.46 | description |  |  |
| STORM | lead 2 | B6 | 33 | 11 | 11 | 1.1 [0.9, 1.2] | 1.0 | 0.61 | 0.3 / 0.6 / 1.2 / 1.7 | 0.76 | description |  |  |
| CABTP | lead 2 | M | 33 | 12 | 15 | 1.3 [0.8, 1.7] | 1.4 | 0.61 | 0.3 / 0.7 / 1.9 / 2.2 | 0.55 | description |  |  |
| SCEC2 | lead 2 | M | 27 | 12 | 10 | 0.9 [0.7, 1.1] | 0.9 | 0.44 | 0.4 / 0.6 / 1.2 / 1.7 | 0.22 | description |  |  |
| CO070 | lead 2 | M | 28 | 10 | 10 | 1.2 [0.9, 1.3] | 1.2 | 0.61 | 0.5 / 0.6 / 1.8 / 2.1 | 0.43 | description |  |  |
| SMASS | lead 1 | M | 21 | 15 | 0 | 1.2 [1.0, 1.4] | 1.2 | 0.67 | 0.3 / 0.8 / 1.5 / 1.7 | 0.29 | description |  |  |
| SMASS | lead 2 | M | 35 | 12 | 8 | 1.4 [1.2, 1.7] | 1.6 | 0.77 | 0.7 / 1.1 / 2.2 / 2.7 | 0.60 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2024-25

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 2 | B6 | 25 | 10 | 25 | 0.9 [0.5, 1.3] | 1.0 | 0.44 | 0.2 / 0.4 / 1.4 / 1.8 | 0.60 | description |  |  |
| CLN | lead 2 | B12 | 28 | 9 | 28 | 0.8 [0.7, 1.0] | 0.9 | 0.39 | 0.5 / 0.6 / 1.2 / 1.4 | 0.79 | description |  |  |
| JHRV | lead 2 | M | 21 | 10 | 7 | 1.7 [1.1, 2.0] | 1.8 | 0.76 | 0.5 / 1.1 / 2.2 / 2.8 | 0.67 | description |  |  |
| JHRV | lead 2 | B6 | 22 | 9 | 6 | 1.5 [1.3, 2.0] | 1.6 | 0.82 | 0.7 / 1.3 / 2.1 / 2.2 | 0.91 | description |  |  |
| GTFM | lead 2 | M | 28 | 13 | 28 | 1.2 [0.7, 1.6] | 1.2 | 0.54 | 0.4 / 0.6 / 1.6 / 2.3 | 0.50 | description |  |  |
| GTFM | lead 2 | B6 | 26 | 10 | 26 | 1.3 [1.2, 1.4] | 1.3 | 0.69 | 0.7 / 0.9 / 1.5 / 1.9 | 0.88 | description |  |  |
| STORM | lead 1 | M | 24 | 13 | 0 | 0.7 [0.4, 1.0] | 0.8 | 0.29 | 0.2 / 0.3 / 1.1 / 1.3 | 0.04 | description |  |  |
| STORM | lead 2 | M | 25 | 10 | 6 | 0.8 [0.7, 1.1] | 1.1 | 0.36 | 0.3 / 0.6 / 1.4 / 1.9 | 0.36 | description |  |  |
| STORM | lead 2 | B6 | 28 | 10 | 7 | 0.7 [0.5, 0.8] | 0.7 | 0.21 | 0.1 / 0.3 / 0.8 / 1.2 | 0.43 | description |  |  |
| CABTP | lead 2 | M | 27 | 11 | 7 | 1.0 [0.7, 1.3] | 1.4 | 0.48 | 0.2 / 0.5 / 2.1 / 2.7 | 0.44 | description |  |  |
| CABTP | lead 2 | B6 | 20 | 6 | 8 | 1.0 [0.8, 1.2] | 1.2 | 0.50 | 0.3 / 0.8 / 1.3 / 2.2 | 0.80 | description |  |  |
| SCEC2 | lead 2 | M | 22 | 10 | 6 | 0.7 [0.6, 1.5] | 1.2 | 0.41 | 0.3 / 0.5 / 1.9 / 2.5 | 0.41 | description |  |  |
| SCEC2 | lead 2 | B6 | 20 | 6 | 9 | 0.9 [0.7, 1.1] | 1.0 | 0.35 | 0.5 / 0.7 / 1.0 / 1.7 | 0.70 | description |  |  |
| CO070 | lead 2 | M | 23 | 8 | 4 | 1.1 [0.5, 1.8] | 1.3 | 0.57 | 0.3 / 0.6 / 2.0 / 2.6 | 0.48 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 2 | B12 | 20 | 9 | 20 | 0.8 [0.5, 1.1] | 0.9 | 0.35 | 0.2 / 0.5 / 1.2 / 1.5 | 0.65 | description |  |  |
| JHRV | lead 2 | B6 | 23 | 8 | 5 | 1.5 [1.1, 1.8] | 1.4 | 0.78 | 0.7 / 1.1 / 2.0 / 2.1 | 0.87 | description |  |  |
| GTFM | lead 2 | B6 | 25 | 7 | 25 | 1.2 [0.6, 1.4] | 1.2 | 0.60 | 0.4 / 0.8 / 1.6 / 2.0 | 0.72 | description |  |  |
| STORM | lead 2 | M | 29 | 12 | 5 | 0.7 [0.1, 0.9] | 0.7 | 0.28 | 0.0 / 0.0 / 1.1 / 1.5 | 0.24 | description |  |  |
| STORM | lead 2 | B6 | 21 | 8 | 2 | 0.7 [0.6, 1.0] | 0.9 | 0.38 | 0.2 / 0.5 / 1.2 / 1.6 | 0.67 | description |  |  |
| CABTP | lead 2 | M | 26 | 10 | 4 | 0.8 [0.6, 1.3] | 0.9 | 0.42 | 0.3 / 0.3 / 1.4 / 1.7 | 0.31 | description |  |  |
| SCEC2 | lead 2 | M | 20 | 12 | 4 | 0.7 [0.4, 0.7] | 0.8 | 0.15 | 0.2 / 0.4 / 0.8 / 1.5 | 0.15 | description |  |  |
| CO070 | lead 2 | M | 26 | 12 | 5 | 0.9 [0.7, 1.2] | 1.0 | 0.42 | 0.3 / 0.6 / 1.3 / 1.5 | 0.35 | description |  |  |

## Pool A: archive raw NBM, Rendezvous Bowl target, 2022-23 to 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| JHRV | lead 1 | M | 61 | 39 | 0 | 1.4 [1.2, 1.5] | 1.4 | 0.67 | 0.4 / 0.8 / 1.9 / 2.3 | 0.51 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B6 | 54 | 37 | 0 | 1.0 [0.8, 1.1] | 1.0 | 0.46 | 0.4 / 0.7 / 1.3 / 1.6 | 0.74 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B12 | 16 | 10 | 0 | counts only | | | | |  |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | M | 85 | 36 | 27 | 1.6 [1.5, 1.7] | 1.7 | 0.74 | 0.6 / 1.0 / 2.2 / 3.0 | 0.62 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B6 | 81 | 32 | 19 | 1.4 [1.2, 1.6] | 1.5 | 0.73 | 0.5 / 1.0 / 2.0 / 2.4 | 0.88 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B12 | 37 | 16 | 2 | 1.0 [0.9, 1.3] | 1.1 | 0.51 | 0.6 / 0.8 / 1.4 / 1.8 | 0.81 | description |  | target gap (outcome 6): Bowl and headline on the same rows |

## Pool A: archive raw NBM, headline on the Bowl's rows, 2022-23 to 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| JHRV | lead 1 | M | 61 | 39 | 0 | 1.4 [1.3, 1.6] | 1.6 | 0.75 | 0.6 / 1.0 / 1.9 / 2.6 | 0.64 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B6 | 54 | 37 | 0 | 1.1 [0.9, 1.3] | 1.1 | 0.56 | 0.6 / 0.8 / 1.4 / 1.6 | 0.87 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B12 | 16 | 10 | 0 | counts only | | | | |  |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | M | 85 | 36 | 27 | 1.7 [1.4, 1.9] | 1.8 | 0.79 | 0.7 / 1.1 / 2.4 / 3.1 | 0.66 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B6 | 81 | 32 | 19 | 1.6 [1.3, 1.8] | 1.6 | 0.80 | 0.8 / 1.2 / 2.1 / 2.3 | 0.90 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B12 | 37 | 16 | 2 | 1.2 [1.0, 1.4] | 1.3 | 0.73 | 0.7 / 0.9 / 1.5 / 1.9 | 0.92 | description |  | target gap (outcome 6): Bowl and headline on the same rows |

## Pool A: archive raw NBM (older NBM, description), 2020-21 and 2021-22

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 29 | 22 | 0 | 0.7 [0.6, 0.9] | 0.9 | 0.24 | 0.2 / 0.3 / 0.9 / 2.0 | 0.21 | description |  |  |
| CLN | lead 1 | B6 | 26 | 19 | 0 | 0.8 [0.5, 1.1] | 0.9 | 0.38 | 0.3 / 0.3 / 1.3 / 1.8 | 0.54 | description |  |  |
| CLN | lead 1 | B12 | 15 | 10 | 0 | counts only | | | | |  |  |  |
| CLN | lead 2 | M | 48 | 26 | 48 | 1.4 [0.9, 1.7] | 1.4 | 0.52 | 0.0 / 0.6 / 2.2 / 2.9 | 0.46 | description |  |  |
| CLN | lead 2 | B6 | 28 | 18 | 28 | 1.3 [1.2, 1.8] | 1.6 | 0.82 | 0.6 / 1.0 / 2.0 / 2.4 | 0.86 | description |  |  |
| CLN | lead 2 | B12 | 22 | 9 | 22 | 1.3 [1.0, 1.6] | 1.2 | 0.64 | 0.4 / 0.7 / 1.6 / 2.0 | 0.77 | description |  |  |
| JHRV | lead 1 | M | 28 | 19 | 0 | 1.1 [0.9, 1.6] | 1.4 | 0.61 | 0.6 / 0.9 / 2.0 / 2.7 | 0.50 | description |  |  |
| JHRV | lead 1 | B6 | 26 | 15 | 0 | 1.2 [1.0, 1.6] | 1.4 | 0.65 | 0.9 / 1.0 / 1.8 / 2.2 | 1.00 | description |  |  |
| JHRV | lead 1 | B12 | 4 | 4 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 2 | M | 39 | 19 | 14 | 1.5 [1.3, 1.8] | 1.6 | 0.72 | 0.7 / 0.9 / 2.0 / 3.1 | 0.62 | description |  |  |
| JHRV | lead 2 | B6 | 44 | 13 | 2 | 1.7 [1.1, 1.9] | 1.7 | 0.77 | 0.8 / 1.0 / 2.2 / 3.1 | 0.91 | description |  |  |
| JHRV | lead 2 | B12 | 9 | 4 | 0 | counts only | | | | |  |  |  |
| GTFM | lead 1 | M | 34 | 28 | 0 | 1.0 [0.8, 1.3] | 1.2 | 0.50 | 0.3 / 0.7 / 1.5 / 1.7 | 0.35 | description |  |  |
| GTFM | lead 1 | B6 | 35 | 18 | 0 | 1.0 [0.8, 1.0] | 1.0 | 0.43 | 0.5 / 0.6 / 1.2 / 1.5 | 0.74 | description |  |  |
| GTFM | lead 1 | B12 | 5 | 3 | 0 | counts only | | | | |  |  |  |
| GTFM | lead 2 | M | 57 | 24 | 57 | 1.3 [1.0, 1.5] | 1.4 | 0.65 | 0.3 / 0.8 / 2.0 / 2.5 | 0.51 | description |  |  |
| GTFM | lead 2 | B6 | 46 | 14 | 46 | 1.4 [1.0, 1.6] | 1.5 | 0.65 | 0.7 / 0.9 / 2.1 / 2.4 | 0.91 | description |  |  |
| GTFM | lead 2 | B12 | 11 | 3 | 11 | counts only | | | | |  |  |  |
| STORM | lead 1 | M | 46 | 25 | 0 | 0.7 [0.5, 0.8] | 0.7 | 0.30 | 0.0 / 0.3 / 1.0 / 1.4 | 0.13 | description |  |  |
| STORM | lead 1 | B6 | 32 | 17 | 0 | 0.7 [0.6, 0.8] | 0.7 | 0.22 | 0.2 / 0.5 / 0.9 / 1.1 | 0.66 | description |  |  |
| STORM | lead 1 | B12 | 7 | 5 | 0 | counts only | | | | |  |  |  |
| STORM | lead 2 | M | 49 | 27 | 14 | 1.1 [0.8, 1.3] | 1.1 | 0.51 | 0.0 / 0.6 / 1.6 / 2.1 | 0.43 | description |  |  |
| STORM | lead 2 | B6 | 36 | 17 | 2 | 0.9 [0.8, 1.1] | 1.0 | 0.39 | 0.5 / 0.7 / 1.1 / 1.4 | 0.81 | description |  |  |
| STORM | lead 2 | B12 | 15 | 6 | 1 | counts only | | | | |  |  |  |
| CABTP | lead 1 | M | 26 | 16 | 0 | 1.1 [0.6, 1.2] | 1.1 | 0.54 | 0.1 / 0.5 / 1.3 / 2.2 | 0.23 | description |  |  |
| CABTP | lead 1 | B6 | 8 | 6 | 0 | counts only | | | | |  |  |  |
| CABTP | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| CABTP | lead 2 | M | 50 | 22 | 17 | 1.5 [0.9, 1.8] | 1.4 | 0.60 | 0.0 / 0.6 / 2.1 / 2.7 | 0.50 | description |  |  |
| CABTP | lead 2 | B6 | 14 | 9 | 4 | counts only | | | | |  |  |  |
| CABTP | lead 2 | B12 | 3 | 2 | 2 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | M | 36 | 26 | 0 | 0.7 [0.5, 0.8] | 0.8 | 0.28 | 0.3 / 0.4 / 1.0 / 1.5 | 0.17 | description |  |  |
| SCEC2 | lead 1 | B6 | 11 | 7 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 2 | M | 51 | 26 | 13 | 0.8 [0.6, 1.1] | 1.0 | 0.39 | 0.3 / 0.4 / 1.5 / 2.0 | 0.29 | description |  |  |
| SCEC2 | lead 2 | B6 | 18 | 11 | 5 | counts only | | | | |  |  |  |
| SCEC2 | lead 2 | B12 | 3 | 2 | 2 | counts only | | | | |  |  |  |
| CO070 | lead 1 | M | 24 | 17 | 0 | 0.9 [0.8, 1.0] | 1.0 | 0.38 | 0.5 / 0.7 / 1.1 / 1.6 | 0.17 | description |  |  |
| CO070 | lead 1 | B6 | 5 | 4 | 0 | counts only | | | | |  |  |  |
| CO070 | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| CO070 | lead 2 | M | 47 | 18 | 13 | 1.1 [0.8, 1.3] | 1.1 | 0.53 | 0.3 / 0.6 / 1.4 / 1.8 | 0.21 | description |  |  |
| CO070 | lead 2 | B6 | 15 | 9 | 4 | counts only | | | | |  |  |  |
| CO070 | lead 2 | B12 | 1 | 1 | 1 | counts only | | | | |  |  |  |
| SMASS | lead 1 | M | 22 | 17 | 0 | 1.4 [1.2, 1.6] | 1.4 | 0.73 | 0.7 / 1.0 / 1.8 / 2.0 | 0.64 | description |  |  |
| SMASS | lead 1 | B6 | 14 | 8 | 0 | counts only | | | | |  |  |  |
| SMASS | lead 1 | B12 | 2 | 1 | 0 | counts only | | | | |  |  |  |
| SMASS | lead 2 | M | 54 | 23 | 15 | 1.4 [1.2, 1.6] | 1.5 | 0.70 | 0.4 / 0.9 / 2.0 / 2.4 | 0.61 | description |  |  |
| SMASS | lead 2 | B6 | 20 | 11 | 5 | 1.9 [1.5, 2.0] | 1.8 | 0.85 | 1.0 / 1.4 / 2.1 / 2.5 | 0.95 | description |  |  |
| SMASS | lead 2 | B12 | 6 | 3 | 1 | counts only | | | | |  |  |  |
| Utah | lead 1 | M | 29 | 22 | 0 | 0.7 [0.6, 0.9] | 0.9 | 0.24 | 0.2 / 0.3 / 0.9 / 2.0 | 0.21 | description |  |  |
| Utah | lead 1 | B6 | 26 | 19 | 0 | 0.8 [0.5, 1.1] | 0.9 | 0.38 | 0.3 / 0.3 / 1.3 / 1.8 | 0.54 | description |  |  |
| Utah | lead 1 | B12 | 15 | 10 | 0 | counts only | | | | |  |  |  |
| Utah | lead 2 | M | 48 | 26 | 48 | 1.4 [0.9, 1.7] | 1.4 | 0.52 | 0.0 / 0.6 / 2.2 / 2.9 | 0.46 | description |  |  |
| Utah | lead 2 | B6 | 28 | 18 | 28 | 1.3 [1.2, 1.8] | 1.6 | 0.82 | 0.6 / 1.0 / 2.0 / 2.4 | 0.86 | description |  |  |
| Utah | lead 2 | B12 | 22 | 9 | 22 | 1.3 [1.0, 1.6] | 1.2 | 0.64 | 0.4 / 0.7 / 1.6 / 2.0 | 0.77 | description |  |  |
| Jackson | lead 1 | M | 62 | 34 | 0 | 1.1 [0.9, 1.3] | 1.3 | 0.55 | 0.4 / 0.8 / 1.6 / 2.7 | 0.42 | description |  |  |
| Jackson | lead 1 | B6 | 61 | 21 | 0 | 1.0 [1.0, 1.1] | 1.2 | 0.52 | 0.6 / 0.8 / 1.4 / 1.9 | 0.85 | description |  |  |
| Jackson | lead 1 | B12 | 9 | 6 | 0 | counts only | | | | |  |  |  |
| Jackson | lead 2 | M | 96 | 26 | 71 | 1.4 [1.2, 1.6] | 1.5 | 0.68 | 0.6 / 0.8 / 2.0 / 2.6 | 0.55 | description |  |  |
| Jackson | lead 2 | B6 | 90 | 15 | 48 | 1.4 [1.1, 1.8] | 1.6 | 0.71 | 0.7 / 1.0 / 2.2 / 2.5 | 0.91 | description |  |  |
| Jackson | lead 2 | B12 | 20 | 4 | 11 | 1.5 [1.3, 1.6] | 1.4 | 0.80 | 0.6 / 1.1 / 1.7 / 2.2 | 0.90 | description |  |  |
| Colorado | lead 1 | M | 154 | 38 | 0 | 0.9 [0.7, 1.0] | 0.9 | 0.41 | 0.2 / 0.5 / 1.2 / 1.7 | 0.23 | description |  |  |
| Colorado | lead 1 | B6 | 70 | 22 | 0 | 0.8 [0.7, 0.9] | 0.9 | 0.27 | 0.3 / 0.6 / 1.0 / 1.4 | 0.69 | description |  |  |
| Colorado | lead 1 | B12 | 12 | 6 | 0 | counts only | | | | |  |  |  |
| Colorado | lead 2 | M | 251 | 35 | 72 | 1.2 [0.9, 1.3] | 1.2 | 0.55 | 0.2 / 0.6 / 1.7 / 2.3 | 0.41 | description |  |  |
| Colorado | lead 2 | B6 | 103 | 21 | 20 | 1.1 [1.0, 1.2] | 1.2 | 0.52 | 0.5 / 0.8 / 1.6 / 2.1 | 0.82 | description |  |  |
| Colorado | lead 2 | B12 | 28 | 7 | 7 | 0.9 [0.8, 1.1] | 1.0 | 0.46 | 0.6 / 0.7 / 1.2 / 1.4 | 0.61 | description |  |  |
| all | lead 1 | M | 245 | 94 | 0 | 0.9 [0.8, 1.0] | 1.0 | 0.42 | 0.2 / 0.5 / 1.3 / 1.8 | 0.28 | description |  |  |
| all | lead 1 | B6 | 157 | 62 | 0 | 0.9 [0.8, 1.0] | 1.0 | 0.39 | 0.3 / 0.6 / 1.2 / 1.6 | 0.73 | description |  |  |
| all | lead 1 | B12 | 36 | 22 | 0 | 0.8 [0.7, 1.0] | 0.8 | 0.31 | 0.4 / 0.5 / 1.1 / 1.3 | 0.58 | description |  |  |
| all | lead 2 | M | 395 | 87 | 191 | 1.2 [1.1, 1.4] | 1.3 | 0.58 | 0.2 / 0.7 / 1.9 / 2.5 | 0.45 | description |  |  |
| all | lead 2 | B6 | 221 | 54 | 96 | 1.2 [1.1, 1.4] | 1.4 | 0.64 | 0.6 / 0.9 / 1.9 / 2.4 | 0.86 | description |  |  |
| all | lead 2 | B12 | 70 | 20 | 40 | 1.2 [1.1, 1.3] | 1.2 | 0.61 | 0.6 / 0.8 / 1.6 / 2.0 | 0.74 | description |  |  |

## Pool B: live (source system)

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STORM | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  |  |
| CABTP | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  |  |
| CO070 | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  |  |
| all | lead 1 | M | 4 | 4 | 0 | counts only | | | | |  |  |  |

## Pool C: batch 1 forecaster (main set)

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 1 | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 1 | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | M | 13 | 9 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | B6 | 14 | 6 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 21 | 10 | 0 | 1.2 [0.8, 1.8] | 1.3 | 0.52 | 0.5 / 0.8 / 2.0 / 2.4 | 0.48 | description |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 11 | 8 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 3 | 2 | 0 | counts only | | | | |  |  | leak caveat |

## Pool C: batch 1 forecaster (main set), sensitivity rows

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 1 | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | M | 9 | 7 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | B6 | 6 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 12 | 7 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 9 | 7 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 3 | 2 | 0 | counts only | | | | |  |  | leak caveat |

## Pool C: batch 2 forecaster

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 6 | 6 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B6 | 5 | 5 | 0 | counts only | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B12 | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 6 | 6 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | M | 8 | 8 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B6 | 6 | 6 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 1 | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 7 | 7 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 5 | 5 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 1 | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 12 | 12 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 1 | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 10 | 10 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 1 | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 1 | M | 4 | 4 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | M | 27 | 14 | 0 | 1.0 [1.0, 1.2] | 1.2 | 0.70 | 0.6 / 0.8 / 1.4 / 1.8 | 0.26 | description |  | leak caveat |
| all | lead 1 | B6 | 20 | 12 | 0 | 1.1 [1.0, 1.2] | 1.2 | 0.75 | 0.7 / 1.0 / 1.5 / 2.0 | 0.90 | description |  | leak caveat |
| all | lead 1 | B12 | 6 | 5 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 54 | 22 | 0 | 1.0 [0.8, 1.2] | 1.3 | 0.63 | 0.4 / 0.8 / 1.8 / 2.2 | 0.44 | description |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 30 | 18 | 0 | 1.3 [1.0, 1.5] | 1.2 | 0.67 | 0.4 / 0.7 / 1.6 / 2.1 | 0.70 | description |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 12 | 9 | 0 | counts only | | | | |  |  | leak caveat |

## Pool C: batch 2 forecaster, sensitivity rows

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 1 | B6 | 4 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 8 | 3 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 4 | 2 | 0 | counts only | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | |  |  | leak caveat |

## Pool C: batch 2 raw NBM

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 1 | 1 | 0 | counts only | | | | |  |  |  |
| CLN | lead 1 | B6 | 5 | 5 | 0 | counts only | | | | |  |  |  |
| CLN | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 1 | M | 2 | 2 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 1 | B12 | 3 | 3 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | |  |  |  |
| JHRV | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | |  |  |  |
| GTFM | lead 1 | M | 3 | 3 | 0 | counts only | | | | |  |  |  |
| GTFM | lead 1 | B6 | 5 | 5 | 0 | counts only | | | | |  |  |  |
| GTFM | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| STORM | lead 1 | M | 4 | 4 | 0 | counts only | | | | |  |  |  |
| STORM | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| STORM | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| STORM | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | |  |  |  |
| STORM | lead 2 (2 mornings) | B6 | 5 | 5 | 0 | counts only | | | | |  |  |  |
| STORM | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | M | 3 | 3 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | |  |  |  |
| SCEC2 | lead 2 (2 mornings) | B6 | 2 | 2 | 0 | counts only | | | | |  |  |  |
| all | lead 1 | M | 13 | 10 | 0 | counts only | | | | |  |  |  |
| all | lead 1 | B6 | 15 | 12 | 0 | counts only | | | | |  |  |  |
| all | lead 1 | B12 | 8 | 6 | 0 | counts only | | | | |  |  |  |
| all | lead 2 (2 mornings) | M | 12 | 11 | 0 | counts only | | | | |  |  |  |
| all | lead 2 (2 mornings) | B6 | 11 | 9 | 0 | counts only | | | | |  |  |  |
| all | lead 2 (2 mornings) | B12 | 4 | 3 | 0 | counts only | | | | |  |  |  |

## Live rows with no snow range (band_score's live pool skips them; public, never in a cell)

Rows outside leads 1 to 5: 10.

- live/forecasts.csv data row 1: CLN, lead 2, 3 mornings, most likely 4"
- live/forecasts.csv data row 2: JHRV, lead 2, 2 mornings, most likely 9"
- live/forecasts.csv data row 3: STORM, lead 2, 3 mornings, most likely 8"
- live/forecasts.csv data row 4: JHRV, lead 7, 4 mornings, most likely 15"
- live/forecasts.csv data row 5: CLN, lead 2, 2 mornings, most likely 2"
- live/forecasts.csv data row 6: JHRV, lead 2, 2 mornings, most likely 5"
- live/forecasts.csv data row 7: STORM, lead 2, 2 mornings, most likely 5"
- live/forecasts.csv data row 8: JHRV, lead 6, 4 mornings, most likely 20"
- live/forecasts.csv data row 9: CLN, lead 8, 2 mornings, most likely 6"
- live/forecasts.csv data row 10: STORM, lead 8, 2 mornings, most likely 7"
- live/forecasts.csv data row 11: SMASS, lead 8, 2 mornings, most likely 8"
