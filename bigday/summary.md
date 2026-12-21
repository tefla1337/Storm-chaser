# Big-day under-call: the diagnosis (bigday-v1)

research/PLAN.md §9 step 1. Aggregates only: no row, date, residual or observed amount; a cell under 20 rows prints counts only. Q = report / forecast; the primary statistic is a cell's median Q with its 90% interval (10,000 resamples of the cell's units, seed 20261221, nearest rank); the rest are descriptions. Units: pool A §8's blocks (a site cell resamples its region's blocks), pool B site report windows, pool C §7 batch 2's storm clusters. Pools are never pooled with each other; leads are never pooled.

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

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 59 | 42 | 0 | 0.92 [0.70, 1.10] | 1.17 | 0.44 | -0.33 | 0.00 / 0.39 / 1.65 / 2.65 | 0.36 | description |  |  |
| CLN | lead 1 | B6 | 66 | 48 | 0 | 0.94 [0.80, 1.09] | 1.00 | 0.42 | -0.63 | 0.42 / 0.64 / 1.28 / 1.61 | 0.70 | not separable | fails (4 counting, 4 under 1.00) |  |
| CLN | lead 1 | B12 | 55 | 37 | 0 | 0.80 [0.72, 0.89] | 0.82 | 0.29 | -3.54 | 0.43 / 0.54 / 1.05 / 1.24 | 0.67 | description |  |  |
| CLN | lead 2 | M | 78 | 38 | 78 | 1.20 [0.95, 1.64] | 1.50 | 0.58 | 0.85 | 0.15 / 0.60 / 2.13 / 3.19 | 0.47 | description |  |  |
| CLN | lead 2 | B6 | 92 | 41 | 92 | 1.26 [1.05, 1.38] | 1.30 | 0.62 | 1.90 | 0.41 / 0.66 / 1.71 / 2.46 | 0.74 | not separable | fails (4 counting, 2 under 1.00) |  |
| CLN | lead 2 | B12 | 104 | 36 | 104 | 0.92 [0.84, 1.02] | 1.05 | 0.45 | -1.83 | 0.53 / 0.72 / 1.36 / 1.64 | 0.82 | description |  |  |
| JHRV | lead 1 | M | 63 | 39 | 0 | 1.42 [1.28, 1.62] | 1.54 | 0.75 | 1.98 | 0.58 / 0.97 / 1.90 / 2.60 | 0.63 | description |  |  |
| JHRV | lead 1 | B6 | 54 | 37 | 0 | 1.08 [0.89, 1.29] | 1.14 | 0.56 | 0.65 | 0.61 / 0.81 / 1.44 / 1.61 | 0.87 | not separable | fails (3 counting, 1 under 1.00) |  |
| JHRV | lead 1 | B12 | 16 | 10 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 2 | M | 88 | 37 | 27 | 1.70 [1.42, 1.99] | 1.83 | 0.80 | 2.89 | 0.69 / 1.11 / 2.44 / 3.17 | 0.67 | description |  |  |
| JHRV | lead 2 | B6 | 83 | 32 | 19 | 1.52 [1.32, 1.76] | 1.60 | 0.80 | 4.80 | 0.70 / 1.14 / 2.07 / 2.33 | 0.90 | low | passes (4 counting, 0 under 1.00) |  |
| JHRV | lead 2 | B12 | 38 | 16 | 2 | 1.16 [1.04, 1.39] | 1.25 | 0.71 | 2.39 | 0.70 / 0.91 / 1.54 / 1.85 | 0.92 | description |  |  |
| GTFM | lead 1 | M | 71 | 49 | 0 | 1.07 [0.94, 1.17] | 1.17 | 0.54 | 0.29 | 0.42 / 0.60 / 1.63 / 2.02 | 0.38 | description |  |  |
| GTFM | lead 1 | B6 | 52 | 35 | 0 | 0.83 [0.72, 1.02] | 0.91 | 0.37 | -1.59 | 0.43 / 0.61 / 1.15 / 1.32 | 0.65 | not separable | fails (2 counting, 2 under 1.00) |  |
| GTFM | lead 1 | B12 | 11 | 9 | 0 | counts only | | | | | |  |  |  |
| GTFM | lead 2 | M | 78 | 38 | 78 | 1.12 [0.87, 1.34] | 1.29 | 0.54 | 0.49 | 0.36 / 0.67 / 1.74 / 2.43 | 0.44 | description |  |  |
| GTFM | lead 2 | B6 | 77 | 30 | 77 | 1.32 [1.21, 1.42] | 1.33 | 0.68 | 2.19 | 0.47 / 0.87 / 1.63 / 2.08 | 0.84 | low | passes (4 counting, 0 under 1.00) |  |
| GTFM | lead 2 | B12 | 24 | 10 | 24 | 0.86 [0.78, 1.15] | 1.00 | 0.42 | -1.91 | 0.45 / 0.67 / 1.40 / 1.69 | 0.62 | description |  |  |
| STORM | lead 1 | M | 79 | 51 | 0 | 0.74 [0.65, 0.96] | 0.93 | 0.34 | -1.06 | 0.19 / 0.50 / 1.17 / 1.84 | 0.20 | description |  |  |
| STORM | lead 1 | B6 | 71 | 48 | 0 | 0.77 [0.64, 0.83] | 0.76 | 0.23 | -2.31 | 0.30 / 0.44 / 0.98 / 1.28 | 0.58 | high | fails (4 counting, 4 under 1.00) |  |
| STORM | lead 1 | B12 | 28 | 21 | 0 | 0.54 [0.50, 0.64] | 0.57 | 0.04 | -6.92 | 0.38 / 0.46 / 0.65 / 0.78 | 0.25 | description |  |  |
| STORM | lead 2 | M | 113 | 47 | 22 | 0.94 [0.85, 1.05] | 1.14 | 0.42 | -0.25 | 0.04 / 0.55 / 1.56 / 2.12 | 0.38 | description |  |  |
| STORM | lead 2 | B6 | 107 | 40 | 28 | 0.85 [0.72, 1.04] | 0.93 | 0.44 | -1.13 | 0.18 / 0.52 / 1.21 / 1.72 | 0.65 | not separable | fails (4 counting, 2 under 1.00) |  |
| STORM | lead 2 | B12 | 51 | 23 | 5 | 0.74 [0.59, 0.80] | 0.74 | 0.18 | -4.30 | 0.42 / 0.53 / 0.88 / 1.10 | 0.55 | description |  |  |
| CABTP | lead 1 | M | 50 | 37 | 0 | 1.23 [1.01, 1.28] | 1.20 | 0.62 | 0.86 | 0.38 / 0.66 / 1.50 / 2.00 | 0.36 | description |  |  |
| CABTP | lead 1 | B6 | 25 | 19 | 0 | 1.15 [0.82, 1.25] | 1.09 | 0.64 | 0.90 | 0.35 / 0.62 / 1.37 / 1.73 | 0.72 | description |  |  |
| CABTP | lead 1 | B12 | 4 | 4 | 0 | counts only | | | | | |  |  |  |
| CABTP | lead 2 | M | 110 | 45 | 31 | 1.09 [0.80, 1.34] | 1.27 | 0.51 | 0.43 | 0.28 / 0.50 / 1.81 / 2.43 | 0.45 | description |  |  |
| CABTP | lead 2 | B6 | 56 | 28 | 17 | 0.98 [0.85, 1.20] | 1.15 | 0.48 | -0.19 | 0.34 / 0.70 / 1.48 / 2.16 | 0.73 | description |  |  |
| CABTP | lead 2 | B12 | 9 | 8 | 3 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | M | 57 | 36 | 0 | 0.69 [0.56, 0.83] | 0.81 | 0.30 | -1.39 | 0.25 / 0.40 / 1.08 / 1.60 | 0.19 | description |  |  |
| SCEC2 | lead 1 | B6 | 19 | 18 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | B12 | 5 | 5 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 2 | M | 86 | 41 | 24 | 0.75 [0.70, 1.00] | 1.01 | 0.38 | -1.04 | 0.28 / 0.58 / 1.40 / 1.92 | 0.26 | description |  |  |
| SCEC2 | lead 2 | B6 | 40 | 18 | 15 | 0.81 [0.63, 1.00] | 0.87 | 0.33 | -1.71 | 0.32 / 0.47 / 1.03 / 1.64 | 0.60 | none | fails (2 counting, 2 under 1.00) |  |
| SCEC2 | lead 2 | B12 | 4 | 4 | 1 | counts only | | | | | |  |  |  |
| CO070 | lead 1 | M | 58 | 39 | 0 | 0.95 [0.81, 1.29] | 1.06 | 0.43 | -0.19 | 0.35 / 0.62 / 1.54 / 1.77 | 0.36 | description |  |  |
| CO070 | lead 1 | B6 | 26 | 23 | 0 | 0.82 [0.73, 1.10] | 0.90 | 0.42 | -1.24 | 0.35 / 0.59 / 1.15 / 1.48 | 0.58 | description |  |  |
| CO070 | lead 1 | B12 | 3 | 3 | 0 | counts only | | | | | |  |  |  |
| CO070 | lead 2 | M | 97 | 38 | 23 | 1.00 [0.86, 1.16] | 1.15 | 0.49 | -0.00 | 0.38 / 0.63 / 1.63 / 2.12 | 0.39 | description |  |  |
| CO070 | lead 2 | B6 | 48 | 22 | 14 | 1.06 [0.86, 1.19] | 1.08 | 0.56 | 0.54 | 0.51 / 0.76 / 1.38 / 1.55 | 0.79 | description |  |  |
| CO070 | lead 2 | B12 | 7 | 6 | 0 | counts only | | | | | |  |  |  |
| SMASS | lead 1 | M | 56 | 39 | 0 | 1.22 [1.18, 1.43] | 1.29 | 0.73 | 1.11 | 0.58 / 0.98 / 1.57 / 2.01 | 0.41 | description |  |  |
| SMASS | lead 1 | B6 | 22 | 19 | 0 | 1.08 [0.92, 1.34] | 1.10 | 0.59 | 0.66 | 0.65 / 0.81 / 1.41 / 1.54 | 0.77 | description |  |  |
| SMASS | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  |  |
| SMASS | lead 2 | M | 86 | 37 | 19 | 1.57 [1.47, 1.84] | 1.76 | 0.84 | 2.61 | 0.79 / 1.16 / 2.39 / 2.87 | 0.70 | description |  |  |
| SMASS | lead 2 | B6 | 40 | 26 | 14 | 1.26 [1.03, 1.62] | 1.31 | 0.65 | 1.75 | 0.56 / 0.77 / 1.84 / 2.09 | 0.72 | description |  |  |
| SMASS | lead 2 | B12 | 5 | 4 | 1 | counts only | | | | | |  |  |  |
| Utah | lead 1 | M | 59 | 42 | 0 | 0.92 [0.70, 1.10] | 1.17 | 0.44 | -0.33 | 0.00 / 0.39 / 1.65 / 2.65 | 0.36 | description |  |  |
| Utah | lead 1 | B6 | 66 | 48 | 0 | 0.94 [0.80, 1.09] | 1.00 | 0.42 | -0.63 | 0.42 / 0.64 / 1.28 / 1.61 | 0.70 | description |  |  |
| Utah | lead 1 | B12 | 55 | 37 | 0 | 0.80 [0.72, 0.89] | 0.82 | 0.29 | -3.54 | 0.43 / 0.54 / 1.05 / 1.24 | 0.67 | description |  |  |
| Utah | lead 2 | M | 78 | 38 | 78 | 1.20 [0.95, 1.64] | 1.50 | 0.58 | 0.85 | 0.15 / 0.60 / 2.13 / 3.19 | 0.47 | description |  |  |
| Utah | lead 2 | B6 | 92 | 41 | 92 | 1.26 [1.05, 1.38] | 1.30 | 0.62 | 1.90 | 0.41 / 0.66 / 1.71 / 2.46 | 0.74 | description |  |  |
| Utah | lead 2 | B12 | 104 | 36 | 104 | 0.92 [0.84, 1.02] | 1.05 | 0.45 | -1.83 | 0.53 / 0.72 / 1.36 / 1.64 | 0.82 | description |  |  |
| Jackson | lead 1 | M | 134 | 61 | 0 | 1.22 [1.08, 1.40] | 1.34 | 0.63 | 1.06 | 0.45 / 0.79 / 1.71 / 2.39 | 0.50 | description |  |  |
| Jackson | lead 1 | B6 | 106 | 47 | 0 | 0.92 [0.83, 1.10] | 1.03 | 0.46 | -0.68 | 0.47 / 0.69 / 1.30 / 1.56 | 0.76 | description |  |  |
| Jackson | lead 1 | B12 | 27 | 13 | 0 | 0.83 [0.72, 0.94] | 0.92 | 0.30 | -2.31 | 0.51 / 0.69 / 1.10 / 1.51 | 0.59 | description |  |  |
| Jackson | lead 2 | M | 166 | 47 | 105 | 1.39 [1.22, 1.58] | 1.57 | 0.67 | 1.74 | 0.49 / 0.89 / 2.11 / 3.03 | 0.56 | description |  |  |
| Jackson | lead 2 | B6 | 160 | 34 | 96 | 1.42 [1.31, 1.52] | 1.47 | 0.74 | 3.29 | 0.56 / 1.00 / 1.93 / 2.26 | 0.88 | description |  |  |
| Jackson | lead 2 | B12 | 62 | 16 | 26 | 1.12 [0.89, 1.33] | 1.15 | 0.60 | 1.84 | 0.59 / 0.79 / 1.50 / 1.81 | 0.81 | description |  |  |
| Colorado | lead 1 | M | 300 | 73 | 0 | 0.97 [0.87, 1.09] | 1.05 | 0.47 | -0.11 | 0.28 / 0.57 / 1.41 / 1.88 | 0.30 | description |  |  |
| Colorado | lead 1 | B6 | 163 | 60 | 0 | 0.83 [0.76, 0.96] | 0.88 | 0.37 | -1.37 | 0.32 / 0.53 / 1.17 / 1.46 | 0.61 | description |  |  |
| Colorado | lead 1 | B12 | 42 | 25 | 0 | 0.59 [0.52, 0.68] | 0.67 | 0.19 | -5.98 | 0.38 / 0.47 / 0.76 / 1.09 | 0.36 | description |  |  |
| Colorado | lead 2 | M | 492 | 54 | 119 | 1.08 [0.96, 1.18] | 1.26 | 0.52 | 0.34 | 0.30 / 0.63 / 1.76 / 2.43 | 0.43 | description |  |  |
| Colorado | lead 2 | B6 | 291 | 47 | 88 | 0.97 [0.85, 1.05] | 1.04 | 0.48 | -0.28 | 0.31 / 0.61 / 1.36 / 1.89 | 0.69 | description |  |  |
| Colorado | lead 2 | B12 | 76 | 25 | 10 | 0.80 [0.74, 0.90] | 0.85 | 0.32 | -2.98 | 0.41 / 0.56 / 1.11 / 1.34 | 0.61 | description |  |  |
| all | lead 1 | M | 493 | 176 | 0 | 1.02 [0.95, 1.12] | 1.14 | 0.51 | 0.12 | 0.29 / 0.60 / 1.52 / 2.07 | 0.36 | description |  |  |
| all | lead 1 | B6 | 335 | 155 | 0 | 0.87 [0.83, 0.96] | 0.95 | 0.41 | -1.02 | 0.39 / 0.62 / 1.25 / 1.54 | 0.67 | description |  |  |
| all | lead 1 | B12 | 124 | 75 | 0 | 0.73 [0.67, 0.82] | 0.79 | 0.26 | -4.31 | 0.39 / 0.52 / 1.02 / 1.21 | 0.55 | description |  |  |
| all | lead 2 | M | 736 | 139 | 302 | 1.17 [1.08, 1.25] | 1.36 | 0.56 | 0.67 | 0.30 / 0.66 / 1.90 / 2.67 | 0.46 | description |  |  |
| all | lead 2 | B6 | 543 | 122 | 276 | 1.12 [1.04, 1.23] | 1.21 | 0.58 | 0.99 | 0.36 / 0.69 / 1.58 / 2.15 | 0.76 | description |  |  |
| all | lead 2 | B12 | 242 | 77 | 140 | 0.91 [0.86, 1.01] | 1.01 | 0.45 | -1.75 | 0.46 / 0.68 / 1.29 / 1.64 | 0.75 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2023-24

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | B6 | 22 | 12 | 0 | 1.00 [0.94, 1.43] | 1.16 | 0.50 | -0.00 | 0.70 / 0.87 / 1.46 / 1.63 | 0.86 | description |  |  |
| CLN | lead 2 | B6 | 28 | 11 | 28 | 1.46 [1.14, 1.81] | 1.51 | 0.79 | 4.09 | 0.64 / 1.09 / 1.86 / 2.56 | 0.86 | description |  |  |
| CLN | lead 2 | B12 | 25 | 8 | 25 | 0.90 [0.83, 1.36] | 1.03 | 0.40 | -2.00 | 0.61 / 0.75 / 1.36 / 1.48 | 0.92 | description |  |  |
| JHRV | lead 2 | M | 23 | 10 | 6 | 1.46 [1.15, 2.50] | 1.91 | 0.78 | 1.57 | 0.61 / 1.08 / 2.91 / 3.50 | 0.57 | description |  |  |
| STORM | lead 1 | B6 | 23 | 15 | 0 | 0.96 [0.85, 1.03] | 0.92 | 0.35 | -0.31 | 0.33 / 0.64 / 1.16 / 1.44 | 0.70 | description |  |  |
| STORM | lead 2 | M | 24 | 12 | 5 | 1.03 [0.87, 1.35] | 1.61 | 0.50 | 0.17 | 0.46 / 0.61 / 1.94 / 3.40 | 0.46 | description |  |  |
| STORM | lead 2 | B6 | 25 | 11 | 8 | 1.06 [0.87, 1.21] | 1.13 | 0.52 | 0.59 | 0.37 / 0.69 / 1.36 / 1.77 | 0.76 | description |  |  |
| CABTP | lead 2 | M | 24 | 12 | 5 | 1.09 [0.72, 1.87] | 1.38 | 0.50 | 0.38 | 0.32 / 0.64 / 1.93 / 2.77 | 0.46 | description |  |  |
| CO070 | lead 2 | M | 20 | 8 | 4 | 0.88 [0.75, 0.99] | 1.07 | 0.35 | -0.66 | 0.57 / 0.69 / 1.51 / 1.76 | 0.30 | description |  |  |
| SMASS | lead 2 | M | 20 | 11 | 6 | 1.75 [1.25, 2.43] | 1.95 | 0.95 | 3.26 | 1.08 / 1.24 / 2.50 / 2.97 | 0.75 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2022-23

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | B12 | 21 | 15 | 0 | 0.87 [0.71, 1.09] | 0.94 | 0.43 | -1.68 | 0.47 / 0.65 / 1.12 / 1.35 | 0.76 | description |  |  |
| CLN | lead 2 | M | 25 | 8 | 25 | 1.68 [1.03, 2.08] | 1.82 | 0.68 | 3.24 | 0.32 / 0.70 / 2.37 / 3.84 | 0.56 | description |  |  |
| CLN | lead 2 | B6 | 20 | 10 | 20 | 1.55 [1.25, 2.16] | 1.68 | 0.80 | 3.81 | 0.68 / 1.16 / 2.17 / 2.90 | 0.90 | description |  |  |
| CLN | lead 2 | B12 | 31 | 10 | 31 | 1.25 [0.94, 1.60] | 1.30 | 0.61 | 3.72 | 0.72 / 0.80 / 1.63 / 2.11 | 0.87 | description |  |  |
| JHRV | lead 2 | M | 32 | 9 | 12 | 1.75 [1.39, 2.04] | 1.83 | 0.81 | 3.00 | 0.94 / 1.23 / 2.28 / 3.09 | 0.72 | description |  |  |
| JHRV | lead 2 | B6 | 22 | 7 | 5 | 1.63 [1.31, 2.30] | 1.76 | 0.77 | 6.11 | 0.80 / 1.13 / 2.26 / 2.81 | 0.95 | description |  |  |
| GTFM | lead 1 | M | 20 | 14 | 0 | 1.00 [0.63, 1.38] | 1.16 | 0.50 | -0.05 | 0.56 / 0.60 / 1.68 / 1.89 | 0.40 | description |  |  |
| STORM | lead 1 | M | 28 | 17 | 0 | 0.95 [0.59, 1.15] | 0.96 | 0.43 | -0.25 | 0.25 / 0.53 / 1.17 / 1.72 | 0.29 | description |  |  |
| STORM | lead 1 | B6 | 23 | 11 | 0 | 0.78 [0.65, 0.84] | 0.80 | 0.26 | -2.28 | 0.39 / 0.63 / 0.98 / 1.26 | 0.70 | description |  |  |
| STORM | lead 2 | M | 35 | 13 | 6 | 1.11 [0.90, 1.56] | 1.26 | 0.54 | 0.51 | 0.46 / 0.64 / 1.87 / 2.12 | 0.46 | description |  |  |
| STORM | lead 2 | B6 | 33 | 11 | 11 | 1.05 [0.90, 1.24] | 1.01 | 0.61 | 0.52 | 0.27 / 0.59 / 1.25 / 1.70 | 0.76 | description |  |  |
| CABTP | lead 2 | M | 33 | 12 | 15 | 1.33 [0.77, 1.70] | 1.38 | 0.61 | 1.63 | 0.31 / 0.65 / 1.88 / 2.20 | 0.55 | description |  |  |
| SCEC2 | lead 2 | M | 27 | 12 | 10 | 0.88 [0.69, 1.10] | 0.95 | 0.44 | -0.53 | 0.36 / 0.63 / 1.16 / 1.70 | 0.22 | description |  |  |
| CO070 | lead 2 | M | 28 | 10 | 10 | 1.16 [0.94, 1.31] | 1.22 | 0.61 | 0.69 | 0.51 / 0.64 / 1.80 / 2.14 | 0.43 | description |  |  |
| SMASS | lead 1 | M | 21 | 15 | 0 | 1.20 [1.02, 1.43] | 1.22 | 0.67 | 0.83 | 0.33 / 0.77 / 1.53 / 1.72 | 0.29 | description |  |  |
| SMASS | lead 2 | M | 35 | 12 | 8 | 1.43 [1.24, 1.68] | 1.59 | 0.77 | 1.81 | 0.74 / 1.05 / 2.16 / 2.74 | 0.60 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2024-25

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 2 | B6 | 25 | 10 | 25 | 0.90 [0.53, 1.28] | 1.02 | 0.44 | -1.10 | 0.16 / 0.43 / 1.36 / 1.76 | 0.60 | description |  |  |
| CLN | lead 2 | B12 | 28 | 9 | 28 | 0.84 [0.67, 1.00] | 0.92 | 0.39 | -4.04 | 0.46 / 0.63 / 1.19 / 1.44 | 0.79 | description |  |  |
| JHRV | lead 2 | M | 21 | 10 | 7 | 1.73 [1.13, 2.05] | 1.75 | 0.76 | 3.09 | 0.52 / 1.13 / 2.22 / 2.82 | 0.67 | description |  |  |
| JHRV | lead 2 | B6 | 22 | 9 | 6 | 1.55 [1.31, 1.95] | 1.57 | 0.82 | 4.89 | 0.65 / 1.26 / 2.08 / 2.24 | 0.91 | description |  |  |
| GTFM | lead 2 | M | 28 | 13 | 28 | 1.25 [0.71, 1.56] | 1.24 | 0.54 | 1.28 | 0.36 / 0.65 / 1.58 / 2.31 | 0.50 | description |  |  |
| GTFM | lead 2 | B6 | 26 | 10 | 26 | 1.34 [1.24, 1.43] | 1.30 | 0.69 | 2.87 | 0.71 / 0.93 / 1.53 / 1.92 | 0.88 | description |  |  |
| STORM | lead 1 | M | 24 | 13 | 0 | 0.67 [0.45, 0.98] | 0.76 | 0.29 | -1.23 | 0.18 / 0.34 / 1.08 / 1.28 | 0.04 | description |  |  |
| STORM | lead 2 | M | 25 | 10 | 6 | 0.84 [0.68, 1.11] | 1.08 | 0.36 | -0.72 | 0.30 / 0.62 / 1.38 / 1.90 | 0.36 | description |  |  |
| STORM | lead 2 | B6 | 28 | 10 | 7 | 0.66 [0.51, 0.77] | 0.69 | 0.21 | -3.06 | 0.10 / 0.35 / 0.84 / 1.19 | 0.43 | description |  |  |
| CABTP | lead 2 | M | 27 | 11 | 7 | 0.99 [0.71, 1.34] | 1.37 | 0.48 | -0.04 | 0.19 / 0.51 / 2.13 / 2.69 | 0.44 | description |  |  |
| CABTP | lead 2 | B6 | 20 | 6 | 8 | 1.00 [0.85, 1.16] | 1.15 | 0.50 | -0.00 | 0.31 / 0.84 / 1.28 / 2.23 | 0.80 | description |  |  |
| SCEC2 | lead 2 | M | 22 | 10 | 6 | 0.74 [0.56, 1.51] | 1.21 | 0.41 | -1.04 | 0.27 / 0.47 / 1.86 / 2.55 | 0.41 | description |  |  |
| SCEC2 | lead 2 | B6 | 20 | 6 | 9 | 0.95 [0.71, 1.12] | 0.96 | 0.35 | -0.37 | 0.46 / 0.68 / 1.02 / 1.71 | 0.70 | description |  |  |
| CO070 | lead 2 | M | 23 | 8 | 4 | 1.09 [0.45, 1.75] | 1.33 | 0.57 | 0.34 | 0.28 / 0.56 / 1.95 / 2.60 | 0.48 | description |  |  |

## Pool A: archive raw NBM, one season (description), 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 2 | B12 | 20 | 9 | 20 | 0.83 [0.54, 1.09] | 0.86 | 0.35 | -2.93 | 0.24 / 0.54 / 1.20 / 1.50 | 0.65 | description |  |  |
| JHRV | lead 2 | B6 | 23 | 8 | 5 | 1.47 [1.08, 1.78] | 1.43 | 0.78 | 3.58 | 0.66 / 1.08 / 1.96 / 2.10 | 0.87 | description |  |  |
| GTFM | lead 2 | B6 | 25 | 7 | 25 | 1.19 [0.56, 1.39] | 1.18 | 0.60 | 1.79 | 0.42 / 0.76 / 1.58 / 2.01 | 0.72 | description |  |  |
| STORM | lead 2 | M | 29 | 12 | 5 | 0.68 [0.14, 0.91] | 0.67 | 0.28 | -1.91 | 0.00 / 0.00 / 1.05 / 1.49 | 0.24 | description |  |  |
| STORM | lead 2 | B6 | 21 | 8 | 2 | 0.71 [0.56, 1.03] | 0.87 | 0.38 | -2.94 | 0.15 / 0.52 / 1.19 / 1.58 | 0.67 | description |  |  |
| CABTP | lead 2 | M | 26 | 10 | 4 | 0.80 [0.59, 1.34] | 0.94 | 0.42 | -0.80 | 0.27 / 0.34 / 1.39 / 1.72 | 0.31 | description |  |  |
| SCEC2 | lead 2 | M | 20 | 12 | 4 | 0.67 [0.39, 0.74] | 0.75 | 0.15 | -1.50 | 0.20 / 0.38 / 0.77 / 1.51 | 0.15 | description |  |  |
| CO070 | lead 2 | M | 26 | 12 | 5 | 0.95 [0.67, 1.21] | 0.97 | 0.42 | -0.23 | 0.31 / 0.59 / 1.29 / 1.54 | 0.35 | description |  |  |

## Pool A: archive raw NBM, Rendezvous Bowl target, 2022-23 to 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| JHRV | lead 1 | M | 61 | 39 | 0 | 1.40 [1.18, 1.52] | 1.40 | 0.67 | 1.67 | 0.44 / 0.82 / 1.90 / 2.26 | 0.51 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B6 | 54 | 37 | 0 | 0.96 [0.82, 1.12] | 1.03 | 0.46 | -0.37 | 0.36 / 0.68 / 1.29 / 1.61 | 0.74 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B12 | 16 | 10 | 0 | counts only | | | | | |  |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | M | 85 | 36 | 27 | 1.61 [1.46, 1.72] | 1.71 | 0.74 | 2.38 | 0.63 / 0.99 / 2.23 / 3.02 | 0.62 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B6 | 81 | 32 | 19 | 1.38 [1.22, 1.62] | 1.49 | 0.73 | 3.50 | 0.46 / 0.99 / 1.99 / 2.43 | 0.88 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B12 | 37 | 16 | 2 | 1.03 [0.86, 1.32] | 1.13 | 0.51 | 0.36 | 0.62 / 0.79 / 1.39 / 1.77 | 0.81 | description |  | target gap (outcome 6): Bowl and headline on the same rows |

## Pool A: archive raw NBM, headline on the Bowl's rows, 2022-23 to 2025-26

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| JHRV | lead 1 | M | 61 | 39 | 0 | 1.43 [1.29, 1.63] | 1.55 | 0.75 | 1.98 | 0.58 / 1.02 / 1.92 / 2.60 | 0.64 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B6 | 54 | 37 | 0 | 1.08 [0.89, 1.29] | 1.14 | 0.56 | 0.65 | 0.61 / 0.81 / 1.44 / 1.61 | 0.87 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 1 | B12 | 16 | 10 | 0 | counts only | | | | | |  |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | M | 85 | 36 | 27 | 1.66 [1.39, 1.93] | 1.79 | 0.79 | 2.65 | 0.68 / 1.10 / 2.38 / 3.13 | 0.66 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B6 | 81 | 32 | 19 | 1.56 [1.33, 1.77] | 1.61 | 0.80 | 4.82 | 0.77 / 1.21 / 2.08 / 2.33 | 0.90 | description |  | target gap (outcome 6): Bowl and headline on the same rows |
| JHRV | lead 2 | B12 | 37 | 16 | 2 | 1.17 [1.04, 1.39] | 1.26 | 0.73 | 2.63 | 0.70 / 0.94 / 1.54 / 1.85 | 0.92 | description |  | target gap (outcome 6): Bowl and headline on the same rows |

## Pool A: archive raw NBM (older NBM, description), 2020-21 and 2021-22

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 29 | 22 | 0 | 0.73 [0.58, 0.87] | 0.88 | 0.24 | -1.15 | 0.16 / 0.33 / 0.94 / 2.02 | 0.21 | description |  |  |
| CLN | lead 1 | B6 | 26 | 19 | 0 | 0.82 [0.50, 1.12] | 0.90 | 0.38 | -1.28 | 0.26 / 0.31 / 1.34 / 1.78 | 0.54 | description |  |  |
| CLN | lead 1 | B12 | 15 | 10 | 0 | counts only | | | | | |  |  |  |
| CLN | lead 2 | M | 48 | 26 | 48 | 1.36 [0.88, 1.74] | 1.43 | 0.52 | 1.44 | 0.00 / 0.65 / 2.19 / 2.85 | 0.46 | description |  |  |
| CLN | lead 2 | B6 | 28 | 18 | 28 | 1.31 [1.24, 1.78] | 1.59 | 0.82 | 2.52 | 0.63 / 1.04 / 2.02 / 2.36 | 0.86 | description |  |  |
| CLN | lead 2 | B12 | 22 | 9 | 22 | 1.33 [0.97, 1.57] | 1.24 | 0.64 | 4.43 | 0.43 / 0.73 / 1.64 / 2.03 | 0.77 | description |  |  |
| JHRV | lead 1 | M | 28 | 19 | 0 | 1.10 [0.92, 1.60] | 1.45 | 0.61 | 0.53 | 0.64 / 0.89 / 1.95 / 2.72 | 0.50 | description |  |  |
| JHRV | lead 1 | B6 | 26 | 15 | 0 | 1.19 [1.00, 1.61] | 1.44 | 0.65 | 1.64 | 0.87 / 0.96 / 1.85 / 2.21 | 1.00 | description |  |  |
| JHRV | lead 1 | B12 | 4 | 4 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 2 | M | 39 | 19 | 14 | 1.47 [1.25, 1.76] | 1.60 | 0.72 | 2.12 | 0.70 / 0.92 / 1.98 / 3.06 | 0.62 | description |  |  |
| JHRV | lead 2 | B6 | 44 | 13 | 2 | 1.66 [1.11, 1.86] | 1.73 | 0.77 | 4.22 | 0.79 / 1.03 / 2.21 / 3.10 | 0.91 | description |  |  |
| JHRV | lead 2 | B12 | 9 | 4 | 0 | counts only | | | | | |  |  |  |
| GTFM | lead 1 | M | 34 | 28 | 0 | 0.99 [0.79, 1.29] | 1.19 | 0.50 | -0.03 | 0.35 / 0.73 / 1.48 / 1.72 | 0.35 | description |  |  |
| GTFM | lead 1 | B6 | 35 | 18 | 0 | 0.98 [0.78, 1.01] | 0.97 | 0.43 | -0.20 | 0.50 / 0.62 / 1.20 / 1.49 | 0.74 | description |  |  |
| GTFM | lead 1 | B12 | 5 | 3 | 0 | counts only | | | | | |  |  |  |
| GTFM | lead 2 | M | 57 | 24 | 57 | 1.32 [1.02, 1.54] | 1.38 | 0.65 | 1.65 | 0.25 / 0.77 / 1.97 / 2.49 | 0.51 | description |  |  |
| GTFM | lead 2 | B6 | 46 | 14 | 46 | 1.39 [1.00, 1.63] | 1.46 | 0.65 | 3.38 | 0.67 / 0.90 / 2.07 / 2.39 | 0.91 | description |  |  |
| GTFM | lead 2 | B12 | 11 | 3 | 11 | counts only | | | | | |  |  |  |
| STORM | lead 1 | M | 46 | 25 | 0 | 0.68 [0.49, 0.85] | 0.70 | 0.30 | -1.30 | 0.00 / 0.31 / 1.05 / 1.42 | 0.13 | description |  |  |
| STORM | lead 1 | B6 | 32 | 17 | 0 | 0.71 [0.64, 0.85] | 0.72 | 0.22 | -2.67 | 0.24 / 0.54 / 0.88 / 1.14 | 0.66 | description |  |  |
| STORM | lead 1 | B12 | 7 | 5 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 2 | M | 49 | 27 | 14 | 1.05 [0.84, 1.29] | 1.11 | 0.51 | 0.28 | 0.00 / 0.57 / 1.59 / 2.14 | 0.43 | description |  |  |
| STORM | lead 2 | B6 | 36 | 17 | 2 | 0.95 [0.78, 1.05] | 0.98 | 0.39 | -0.50 | 0.54 / 0.71 / 1.14 / 1.44 | 0.81 | description |  |  |
| STORM | lead 2 | B12 | 15 | 6 | 1 | counts only | | | | | |  |  |  |
| CABTP | lead 1 | M | 26 | 16 | 0 | 1.14 [0.59, 1.24] | 1.08 | 0.54 | 0.50 | 0.11 / 0.54 / 1.25 / 2.21 | 0.23 | description |  |  |
| CABTP | lead 1 | B6 | 8 | 6 | 0 | counts only | | | | | |  |  |  |
| CABTP | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| CABTP | lead 2 | M | 50 | 22 | 17 | 1.45 [0.94, 1.75] | 1.43 | 0.60 | 1.98 | 0.00 / 0.64 / 2.15 / 2.66 | 0.50 | description |  |  |
| CABTP | lead 2 | B6 | 14 | 9 | 4 | counts only | | | | | |  |  |  |
| CABTP | lead 2 | B12 | 3 | 2 | 2 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | M | 36 | 26 | 0 | 0.72 [0.51, 0.81] | 0.77 | 0.28 | -1.20 | 0.26 / 0.43 / 1.03 / 1.49 | 0.17 | description |  |  |
| SCEC2 | lead 1 | B6 | 11 | 7 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 2 | M | 51 | 26 | 13 | 0.79 [0.62, 1.09] | 0.95 | 0.39 | -1.08 | 0.26 / 0.43 / 1.52 / 1.98 | 0.29 | description |  |  |
| SCEC2 | lead 2 | B6 | 18 | 11 | 5 | counts only | | | | | |  |  |  |
| SCEC2 | lead 2 | B12 | 3 | 2 | 2 | counts only | | | | | |  |  |  |
| CO070 | lead 1 | M | 24 | 17 | 0 | 0.93 [0.75, 1.04] | 0.98 | 0.38 | -0.23 | 0.55 / 0.73 / 1.14 / 1.63 | 0.17 | description |  |  |
| CO070 | lead 1 | B6 | 5 | 4 | 0 | counts only | | | | | |  |  |  |
| CO070 | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| CO070 | lead 2 | M | 47 | 18 | 13 | 1.07 [0.83, 1.28] | 1.08 | 0.53 | 0.41 | 0.30 / 0.60 / 1.40 / 1.85 | 0.21 | description |  |  |
| CO070 | lead 2 | B6 | 15 | 9 | 4 | counts only | | | | | |  |  |  |
| CO070 | lead 2 | B12 | 1 | 1 | 1 | counts only | | | | | |  |  |  |
| SMASS | lead 1 | M | 22 | 17 | 0 | 1.41 [1.19, 1.63] | 1.36 | 0.73 | 1.96 | 0.71 / 1.00 / 1.79 / 1.96 | 0.64 | description |  |  |
| SMASS | lead 1 | B6 | 14 | 8 | 0 | counts only | | | | | |  |  |  |
| SMASS | lead 1 | B12 | 2 | 1 | 0 | counts only | | | | | |  |  |  |
| SMASS | lead 2 | M | 54 | 23 | 15 | 1.39 [1.21, 1.57] | 1.47 | 0.70 | 2.09 | 0.40 / 0.91 / 2.04 / 2.37 | 0.61 | description |  |  |
| SMASS | lead 2 | B6 | 20 | 11 | 5 | 1.86 [1.50, 2.01] | 1.76 | 0.85 | 7.62 | 0.97 / 1.41 / 2.10 / 2.51 | 0.95 | description |  |  |
| SMASS | lead 2 | B12 | 6 | 3 | 1 | counts only | | | | | |  |  |  |
| Utah | lead 1 | M | 29 | 22 | 0 | 0.73 [0.58, 0.87] | 0.88 | 0.24 | -1.15 | 0.16 / 0.33 / 0.94 / 2.02 | 0.21 | description |  |  |
| Utah | lead 1 | B6 | 26 | 19 | 0 | 0.82 [0.50, 1.12] | 0.90 | 0.38 | -1.28 | 0.26 / 0.31 / 1.34 / 1.78 | 0.54 | description |  |  |
| Utah | lead 1 | B12 | 15 | 10 | 0 | counts only | | | | | |  |  |  |
| Utah | lead 2 | M | 48 | 26 | 48 | 1.36 [0.88, 1.74] | 1.43 | 0.52 | 1.44 | 0.00 / 0.65 / 2.19 / 2.85 | 0.46 | description |  |  |
| Utah | lead 2 | B6 | 28 | 18 | 28 | 1.31 [1.24, 1.78] | 1.59 | 0.82 | 2.52 | 0.63 / 1.04 / 2.02 / 2.36 | 0.86 | description |  |  |
| Utah | lead 2 | B12 | 22 | 9 | 22 | 1.33 [0.97, 1.57] | 1.24 | 0.64 | 4.43 | 0.43 / 0.73 / 1.64 / 2.03 | 0.77 | description |  |  |
| Jackson | lead 1 | M | 62 | 34 | 0 | 1.06 [0.92, 1.28] | 1.31 | 0.55 | 0.27 | 0.43 / 0.79 / 1.60 / 2.66 | 0.42 | description |  |  |
| Jackson | lead 1 | B6 | 61 | 21 | 0 | 1.02 [0.98, 1.12] | 1.17 | 0.52 | 0.14 | 0.57 / 0.80 / 1.40 / 1.91 | 0.85 | description |  |  |
| Jackson | lead 1 | B12 | 9 | 6 | 0 | counts only | | | | | |  |  |  |
| Jackson | lead 2 | M | 96 | 26 | 71 | 1.42 [1.25, 1.59] | 1.47 | 0.68 | 1.82 | 0.57 / 0.83 / 1.98 / 2.55 | 0.55 | description |  |  |
| Jackson | lead 2 | B6 | 90 | 15 | 48 | 1.43 [1.07, 1.84] | 1.59 | 0.71 | 3.86 | 0.75 / 0.97 / 2.19 / 2.51 | 0.91 | description |  |  |
| Jackson | lead 2 | B12 | 20 | 4 | 11 | 1.48 [1.30, 1.63] | 1.43 | 0.80 | 6.91 | 0.65 / 1.07 / 1.70 / 2.17 | 0.90 | description |  |  |
| Colorado | lead 1 | M | 154 | 38 | 0 | 0.86 [0.71, 0.99] | 0.92 | 0.41 | -0.59 | 0.19 / 0.49 / 1.25 / 1.69 | 0.23 | description |  |  |
| Colorado | lead 1 | B6 | 70 | 22 | 0 | 0.76 [0.73, 0.86] | 0.85 | 0.27 | -1.85 | 0.27 / 0.61 / 1.02 / 1.41 | 0.69 | description |  |  |
| Colorado | lead 1 | B12 | 12 | 6 | 0 | counts only | | | | | |  |  |  |
| Colorado | lead 2 | M | 251 | 35 | 72 | 1.17 [0.93, 1.31] | 1.21 | 0.55 | 0.71 | 0.22 / 0.61 / 1.72 / 2.26 | 0.41 | description |  |  |
| Colorado | lead 2 | B6 | 103 | 21 | 20 | 1.06 [0.97, 1.15] | 1.21 | 0.52 | 0.48 | 0.54 / 0.80 / 1.61 / 2.05 | 0.82 | description |  |  |
| Colorado | lead 2 | B12 | 28 | 7 | 7 | 0.94 [0.85, 1.14] | 0.99 | 0.46 | -0.95 | 0.57 / 0.71 / 1.21 / 1.39 | 0.61 | description |  |  |
| all | lead 1 | M | 245 | 94 | 0 | 0.90 [0.83, 0.98] | 1.01 | 0.42 | -0.41 | 0.21 / 0.54 / 1.30 / 1.83 | 0.28 | description |  |  |
| all | lead 1 | B6 | 157 | 62 | 0 | 0.89 [0.81, 0.99] | 0.98 | 0.39 | -0.95 | 0.31 / 0.62 / 1.24 / 1.65 | 0.73 | description |  |  |
| all | lead 1 | B12 | 36 | 22 | 0 | 0.81 [0.69, 0.97] | 0.82 | 0.31 | -2.67 | 0.38 / 0.54 / 1.08 / 1.33 | 0.58 | description |  |  |
| all | lead 2 | M | 395 | 87 | 191 | 1.25 [1.07, 1.35] | 1.30 | 0.58 | 0.93 | 0.21 / 0.68 / 1.85 / 2.47 | 0.45 | description |  |  |
| all | lead 2 | B6 | 221 | 54 | 96 | 1.25 [1.10, 1.37] | 1.41 | 0.64 | 1.70 | 0.59 / 0.86 / 1.86 / 2.36 | 0.86 | description |  |  |
| all | lead 2 | B12 | 70 | 20 | 40 | 1.18 [1.07, 1.33] | 1.19 | 0.61 | 2.57 | 0.56 / 0.81 / 1.55 / 1.98 | 0.74 | description |  |  |

## Pool B: live (source system)

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STORM | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| CABTP | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| CO070 | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| all | lead 1 | M | 4 | 4 | 0 | counts only | | | | | |  |  |  |

## Pool C: batch 1 forecaster (main set)

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 1 | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 1 | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | M | 13 | 9 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | B6 | 14 | 6 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 21 | 10 | 0 | 1.20 [0.75, 1.80] | 1.32 | 0.52 | 1.00 | 0.50 / 0.75 / 2.00 / 2.36 | 0.48 | description |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 11 | 8 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 3 | 2 | 0 | counts only | | | | | |  |  | leak caveat |

## Pool C: batch 1 forecaster (main set), sensitivity rows

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 1 | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | M | 9 | 7 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | B6 | 6 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 12 | 7 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 9 | 7 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 3 | 2 | 0 | counts only | | | | | |  |  | leak caveat |

## Pool C: batch 2 forecaster

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 6 | 6 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B6 | 5 | 5 | 0 | counts only | | | | | |  |  | leak caveat |
| CLN | lead 2 (2 mornings) | B12 | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 6 | 6 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | M | 8 | 8 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B6 | 6 | 6 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 1 | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 7 | 7 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 5 | 5 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 1 | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 12 | 12 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 1 | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 10 | 10 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 1 | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 1 | M | 4 | 4 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | B6 | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | M | 27 | 14 | 0 | 1.00 [1.00, 1.25] | 1.18 | 0.70 | 0.00 | 0.59 / 0.78 / 1.38 / 1.80 | 0.26 | description |  | leak caveat |
| all | lead 1 | B6 | 20 | 12 | 0 | 1.11 [1.00, 1.20] | 1.24 | 0.75 | 1.00 | 0.67 / 0.97 / 1.51 / 2.03 | 0.90 | description |  | leak caveat |
| all | lead 1 | B12 | 6 | 5 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 54 | 22 | 0 | 1.00 [0.83, 1.20] | 1.27 | 0.63 | 0.00 | 0.40 / 0.75 / 1.80 / 2.18 | 0.44 | description |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 30 | 18 | 0 | 1.27 [1.00, 1.50] | 1.21 | 0.67 | 2.00 | 0.44 / 0.74 / 1.64 / 2.13 | 0.70 | description |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 12 | 9 | 0 | counts only | | | | | |  |  | leak caveat |

## Pool C: batch 2 forecaster, sensitivity rows

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| JHRV | lead 1 | B6 | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| GTFM | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| STORM | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CABTP | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | M | 2 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| SCEC2 | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| CO070 | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | M | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| SMASS | lead 2 (2 mornings) | B6 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 1 | B6 | 4 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | M | 8 | 3 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B6 | 4 | 2 | 0 | counts only | | | | | |  |  | leak caveat |
| all | lead 2 (2 mornings) | B12 | 1 | 1 | 0 | counts only | | | | | |  |  | leak caveat |

## Pool C: batch 2 raw NBM

| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | lead 1 | M | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| CLN | lead 1 | B6 | 5 | 5 | 0 | counts only | | | | | |  |  |  |
| CLN | lead 1 | B12 | 2 | 2 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 1 | M | 2 | 2 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 1 | B6 | 3 | 3 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 1 | B12 | 3 | 3 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 2 (2 mornings) | M | 3 | 3 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 2 (2 mornings) | B6 | 4 | 4 | 0 | counts only | | | | | |  |  |  |
| JHRV | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | | |  |  |  |
| GTFM | lead 1 | M | 3 | 3 | 0 | counts only | | | | | |  |  |  |
| GTFM | lead 1 | B6 | 5 | 5 | 0 | counts only | | | | | |  |  |  |
| GTFM | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 1 | M | 4 | 4 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 2 (2 mornings) | M | 5 | 5 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 2 (2 mornings) | B6 | 5 | 5 | 0 | counts only | | | | | |  |  |  |
| STORM | lead 2 (2 mornings) | B12 | 2 | 2 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | M | 3 | 3 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | B6 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 1 | B12 | 1 | 1 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 2 (2 mornings) | M | 4 | 4 | 0 | counts only | | | | | |  |  |  |
| SCEC2 | lead 2 (2 mornings) | B6 | 2 | 2 | 0 | counts only | | | | | |  |  |  |
| all | lead 1 | M | 13 | 10 | 0 | counts only | | | | | |  |  |  |
| all | lead 1 | B6 | 15 | 12 | 0 | counts only | | | | | |  |  |  |
| all | lead 1 | B12 | 8 | 6 | 0 | counts only | | | | | |  |  |  |
| all | lead 2 (2 mornings) | M | 12 | 11 | 0 | counts only | | | | | |  |  |  |
| all | lead 2 (2 mornings) | B6 | 11 | 9 | 0 | counts only | | | | | |  |  |  |
| all | lead 2 (2 mornings) | B12 | 4 | 3 | 0 | counts only | | | | | |  |  |  |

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
