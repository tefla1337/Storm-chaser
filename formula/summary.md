# Combining formula fit (formula-v1)

research/PLAN.md section 8. Aggregates only: no row, date or residual. Errors are mean absolute errors in inches of reported snow over every fit row, dry days included; left-out = predicted by a fit on the set's other seasons.

## Rows left out (counts)

| season | reason | rows |
|---|---|---|
| 2020-21 | a morning estimated or missing in the resort record | 262 |
| 2020-21 | no 06z NBM snowfall run stored | 16 |
| 2021-22 | a morning estimated or missing in the resort record | 175 |
| 2022-23 | a morning estimated or missing in the resort record | 280 |
| 2022-23 | a snowfall period is missing | 136 |
| 2023-24 | a morning estimated or missing in the resort record | 320 |
| 2024-25 | a morning estimated or missing in the resort record | 71 |
| 2025-26 | a morning estimated or missing in the resort record | 98 |

## Set `all` (seasons 2022-23, 2023-24, 2024-25, 2025-26): rung **F2**

| rung | 2022-23 | 2023-24 | 2024-25 | 2025-26 | pooled |
|---|---|---|---|---|---|
| F0 | 2.126 | 1.785 | 1.769 | 1.284 | 1.726 |
| F1 | 2.043 | 1.765 | 1.670 | 1.216 | 1.658 |
| F2 | 1.993 | 1.740 | 1.640 | 1.227 | 1.636 |
| F3 | 1.993 | 1.739 | 1.634 | 1.243 | 1.638 |
| rows (N 1"+ / blocks; counts?) | 2008 (1113/118; yes) | 2120 (1009/106; yes) | 2353 (1075/111; yes) | 2326 (860/111; yes) | |

Rung decisions:
- F1 against F0: pooled gain 0.040, higher in no counting season: does not replace
- F2 against F0: pooled gain 0.052, higher in no counting season: replaces
- F3 against F2: pooled gain -0.001, higher in 2025-26: does not replace

Fitted numbers: 22 (at most 25); on a bound (0.5 or 2): none; search passes 8.

| number | value |
|---|---|
| k|CABTP|L1 | 1.45 |
| k|CABTP|L2 | 1.35 |
| k|CLN|L1 | 0.80 |
| k|CLN|L2 | 0.95 |
| k|CO070|L1 | 1.15 |
| k|CO070|L2 | 1.40 |
| k|GTFM|L1 | 1.10 |
| k|GTFM|L2 | 1.35 |
| k|JHRV|L1 | 1.35 |
| k|JHRV|L2 | 1.80 |
| k|SCEC2|L1 | 0.90 |
| k|SCEC2|L2 | 1.05 |
| k|SMASS|L1 | 1.45 |
| k|SMASS|L2 | 1.85 |
| k|STORM|L1 | 0.80 |
| k|STORM|L2 | 1.00 |
| r12|Colorado | 0.75 |
| r12|Jackson | 0.70 |
| r12|Utah | 0.95 |
| r6|Colorado | 0.80 |
| r6|Jackson | 1.00 |
| r6|Utah | 1.55 |

Description (older NBM, not a test): 2020-21: 2146 rows, F0 1.720, F2 1.618; 2021-22: 2249 rows, F0 1.278, F2 1.218

Range table (formula): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2843 | 397 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | lead 1 under 1 |
| 1 | 1-3 | 739 | 236 | no | 0.00 | 0.67 | 1.30 | 2.09 | 3.27 | lead 1 1-3 |
| 1 | 3-6 | 539 | 171 | no | 0.28 | 0.57 | 1.01 | 1.53 | 2.10 | lead 1 3-6 |
| 1 | 6-12 | 431 | 167 | no | 0.45 | 0.67 | 0.98 | 1.26 | 1.58 | lead 1 6-12, lead 1 12+ |
| 1 | 12+ | 431 | 167 | no | 0.45 | 0.67 | 0.98 | 1.26 | 1.58 | lead 1 6-12, lead 1 12+ |
| 2 | under 1 | 1711 | 234 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 795 | 177 | no | 0.00 | 0.35 | 1.09 | 2.20 | 3.62 | lead 2 1-3 |
| 2 | 3-6 | 791 | 124 | no | 0.23 | 0.60 | 1.05 | 1.69 | 2.40 | lead 2 3-6 |
| 2 | 6-12 | 708 | 132 | no | 0.37 | 0.63 | 1.01 | 1.43 | 1.91 | lead 2 6-12 |
| 2 | 12+ | 250 | 74 | no | 0.49 | 0.71 | 0.97 | 1.38 | 1.64 | lead 2 12+ |

Range table (F0): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2897 | 401 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | lead 1 under 1 |
| 1 | 1-3 | 703 | 213 | no | 0.00 | 0.67 | 1.34 | 2.21 | 3.39 | lead 1 1-3 |
| 1 | 3-6 | 493 | 176 | no | 0.29 | 0.60 | 1.02 | 1.52 | 2.07 | lead 1 3-6 |
| 1 | 6-12 | 335 | 155 | no | 0.39 | 0.62 | 0.87 | 1.25 | 1.54 | lead 1 6-12 |
| 1 | 12+ | 124 | 75 | no | 0.39 | 0.52 | 0.73 | 1.02 | 1.21 | lead 1 12+ |
| 2 | under 1 | 1853 | 246 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 881 | 151 | no | 0.00 | 0.63 | 1.49 | 2.75 | 4.32 | lead 2 1-3 |
| 2 | 3-6 | 736 | 139 | no | 0.30 | 0.66 | 1.17 | 1.90 | 2.67 | lead 2 3-6 |
| 2 | 6-12 | 543 | 122 | no | 0.36 | 0.69 | 1.12 | 1.58 | 2.15 | lead 2 6-12 |
| 2 | 12+ | 242 | 77 | no | 0.46 | 0.68 | 0.91 | 1.29 | 1.64 | lead 2 12+ |

## Set `minus-2023-24` (seasons 2022-23, 2024-25, 2025-26): rung **F2**

| rung | 2022-23 | 2024-25 | 2025-26 | pooled |
|---|---|---|---|---|
| F0 | 2.126 | 1.769 | 1.284 | 1.708 |
| F1 | 2.095 | 1.671 | 1.210 | 1.638 |
| F2 | 2.071 | 1.621 | 1.204 | 1.611 |
| F3 | 2.071 | 1.597 | 1.220 | 1.609 |
| rows (N 1"+ / blocks; counts?) | 2008 (1113/118; yes) | 2353 (1075/111; yes) | 2326 (860/111; yes) | |

Rung decisions:
- F1 against F0: pooled gain 0.041, higher in no counting season: does not replace
- F2 against F0: pooled gain 0.056, higher in no counting season: replaces
- F3 against F2: pooled gain 0.002, higher in 2025-26: does not replace

Fitted numbers: 22 (at most 25); on a bound (0.5 or 2): none; search passes 7.

| number | value |
|---|---|
| k|CABTP|L1 | 1.35 |
| k|CABTP|L2 | 1.30 |
| k|CLN|L1 | 0.75 |
| k|CLN|L2 | 0.90 |
| k|CO070|L1 | 1.10 |
| k|CO070|L2 | 1.35 |
| k|GTFM|L1 | 0.95 |
| k|GTFM|L2 | 1.20 |
| k|JHRV|L1 | 1.15 |
| k|JHRV|L2 | 1.55 |
| k|SCEC2|L1 | 0.80 |
| k|SCEC2|L2 | 0.95 |
| k|SMASS|L1 | 1.50 |
| k|SMASS|L2 | 1.80 |
| k|STORM|L1 | 0.75 |
| k|STORM|L2 | 0.95 |
| r12|Colorado | 0.75 |
| r12|Jackson | 0.75 |
| r12|Utah | 1.00 |
| r6|Colorado | 0.85 |
| r6|Jackson | 1.20 |
| r6|Utah | 1.30 |

Description (older NBM, not a test): 2020-21: 2146 rows, F0 1.720, F2 1.625; 2021-22: 2249 rows, F0 1.278, F2 1.217

Range table (formula): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2200 | 311 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | lead 1 under 1 |
| 1 | 1-3 | 554 | 182 | no | 0.00 | 0.62 | 1.25 | 2.12 | 3.32 | lead 1 1-3 |
| 1 | 3-6 | 402 | 138 | no | 0.29 | 0.58 | 1.00 | 1.51 | 2.02 | lead 1 3-6 |
| 1 | 6-12 | 301 | 128 | no | 0.44 | 0.66 | 0.96 | 1.26 | 1.56 | lead 1 6-12, lead 1 12+ |
| 1 | 12+ | 301 | 128 | no | 0.44 | 0.66 | 0.96 | 1.26 | 1.56 | lead 1 6-12, lead 1 12+ |
| 2 | under 1 | 1334 | 175 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 636 | 136 | no | 0.00 | 0.37 | 1.11 | 2.27 | 3.94 | lead 2 1-3 |
| 2 | 3-6 | 588 | 100 | no | 0.20 | 0.57 | 1.08 | 1.75 | 2.49 | lead 2 3-6 |
| 2 | 6-12 | 505 | 98 | no | 0.39 | 0.64 | 0.96 | 1.40 | 1.85 | lead 2 6-12 |
| 2 | 12+ | 167 | 52 | no | 0.51 | 0.74 | 1.01 | 1.39 | 1.77 | lead 2 12+ |

Range table (F0): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2212 | 309 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | lead 1 under 1 |
| 1 | 1-3 | 517 | 167 | no | 0.00 | 0.59 | 1.25 | 2.12 | 3.37 | lead 1 1-3 |
| 1 | 3-6 | 383 | 135 | no | 0.26 | 0.57 | 0.99 | 1.49 | 1.99 | lead 1 3-6 |
| 1 | 6-12 | 345 | 135 | no | 0.37 | 0.55 | 0.80 | 1.15 | 1.44 | lead 1 6-12, lead 1 12+ |
| 1 | 12+ | 345 | 135 | no | 0.37 | 0.55 | 0.80 | 1.15 | 1.44 | lead 1 6-12, lead 1 12+ |
| 2 | under 1 | 1427 | 186 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 653 | 117 | no | 0.00 | 0.60 | 1.45 | 2.72 | 4.18 | lead 2 1-3 |
| 2 | 3-6 | 572 | 104 | no | 0.28 | 0.62 | 1.13 | 1.84 | 2.49 | lead 2 3-6 |
| 2 | 6-12 | 406 | 90 | no | 0.35 | 0.69 | 1.07 | 1.54 | 2.11 | lead 2 6-12 |
| 2 | 12+ | 172 | 57 | no | 0.43 | 0.64 | 0.91 | 1.28 | 1.63 | lead 2 12+ |

## Set `minus-2024-25` (seasons 2022-23, 2023-24, 2025-26): rung **F0**

| rung | 2022-23 | 2023-24 | 2025-26 | pooled |
|---|---|---|---|---|
| F0 | 2.126 | 1.785 | 1.284 | 1.711 |
| F1 | 2.041 | 1.749 | 1.277 | 1.670 |
| F2 | 1.986 | 1.733 | 1.271 | 1.645 |
| F3 | 1.986 | 1.738 | 1.272 | 1.647 |
| rows (N 1"+ / blocks; counts?) | 2008 (1113/118; yes) | 2120 (1009/106; yes) | 2326 (860/111; yes) | |

Rung decisions:
- F1 against F0: pooled gain 0.024, higher in no counting season: does not replace
- F2 against F0: pooled gain 0.038, higher in no counting season: does not replace
- F3 against F0: pooled gain 0.037, higher in no counting season: does not replace

Description (older NBM, not a test): 2020-21: 2146 rows, F0 1.720, F0 1.720; 2021-22: 2249 rows, F0 1.278, F0 1.278

Range table (formula): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2128 | 297 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.30 | lead 1 under 1 |
| 1 | 1-3 | 551 | 159 | no | 0.00 | 0.67 | 1.34 | 2.21 | 3.39 | lead 1 1-3 |
| 1 | 3-6 | 362 | 133 | no | 0.30 | 0.60 | 1.06 | 1.53 | 2.17 | lead 1 3-6 |
| 1 | 6-12 | 325 | 131 | no | 0.41 | 0.62 | 0.86 | 1.21 | 1.53 | lead 1 6-12, lead 1 12+ |
| 1 | 12+ | 325 | 131 | no | 0.41 | 0.62 | 0.86 | 1.21 | 1.53 | lead 1 6-12, lead 1 12+ |
| 2 | under 1 | 1344 | 180 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 655 | 111 | no | 0.00 | 0.69 | 1.56 | 2.92 | 4.40 | lead 2 1-3 |
| 2 | 3-6 | 553 | 102 | no | 0.32 | 0.66 | 1.17 | 1.89 | 2.63 | lead 2 3-6 |
| 2 | 6-12 | 375 | 91 | no | 0.38 | 0.73 | 1.19 | 1.66 | 2.17 | lead 2 6-12 |
| 2 | 12+ | 161 | 55 | no | 0.51 | 0.74 | 0.94 | 1.38 | 1.67 | lead 2 12+ |

Range table (F0): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2128 | 297 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.30 | lead 1 under 1 |
| 1 | 1-3 | 551 | 159 | no | 0.00 | 0.67 | 1.34 | 2.21 | 3.39 | lead 1 1-3 |
| 1 | 3-6 | 362 | 133 | no | 0.30 | 0.60 | 1.06 | 1.53 | 2.17 | lead 1 3-6 |
| 1 | 6-12 | 325 | 131 | no | 0.41 | 0.62 | 0.86 | 1.21 | 1.53 | lead 1 6-12, lead 1 12+ |
| 1 | 12+ | 325 | 131 | no | 0.41 | 0.62 | 0.86 | 1.21 | 1.53 | lead 1 6-12, lead 1 12+ |
| 2 | under 1 | 1344 | 180 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 655 | 111 | no | 0.00 | 0.69 | 1.56 | 2.92 | 4.40 | lead 2 1-3 |
| 2 | 3-6 | 553 | 102 | no | 0.32 | 0.66 | 1.17 | 1.89 | 2.63 | lead 2 3-6 |
| 2 | 6-12 | 375 | 91 | no | 0.38 | 0.73 | 1.19 | 1.66 | 2.17 | lead 2 6-12 |
| 2 | 12+ | 161 | 55 | no | 0.51 | 0.74 | 0.94 | 1.38 | 1.67 | lead 2 12+ |

## Set `minus-2025-26` (seasons 2022-23, 2023-24, 2024-25): rung **F2**

| rung | 2022-23 | 2023-24 | 2024-25 | pooled |
|---|---|---|---|---|
| F0 | 2.126 | 1.785 | 1.769 | 1.885 |
| F1 | 2.031 | 1.746 | 1.736 | 1.831 |
| F2 | 1.965 | 1.724 | 1.682 | 1.783 |
| F3 | 1.965 | 1.726 | 1.670 | 1.780 |
| rows (N 1"+ / blocks; counts?) | 2008 (1113/118; yes) | 2120 (1009/106; yes) | 2353 (1075/111; yes) | |

Rung decisions:
- F1 against F0: pooled gain 0.029, higher in no counting season: does not replace
- F2 against F0: pooled gain 0.054, higher in no counting season: replaces
- F3 against F2: pooled gain 0.002, higher in 2023-24: does not replace

Fitted numbers: 22 (at most 25); on a bound (0.5 or 2): none; search passes 8.

| number | value |
|---|---|
| k|CABTP|L1 | 1.45 |
| k|CABTP|L2 | 1.35 |
| k|CLN|L1 | 0.85 |
| k|CLN|L2 | 1.05 |
| k|CO070|L1 | 1.25 |
| k|CO070|L2 | 1.40 |
| k|GTFM|L1 | 1.05 |
| k|GTFM|L2 | 1.30 |
| k|JHRV|L1 | 1.30 |
| k|JHRV|L2 | 1.65 |
| k|SCEC2|L1 | 0.90 |
| k|SCEC2|L2 | 1.15 |
| k|SMASS|L1 | 1.45 |
| k|SMASS|L2 | 1.70 |
| k|STORM|L1 | 0.80 |
| k|STORM|L2 | 0.95 |
| r12|Colorado | 0.80 |
| r12|Jackson | 0.80 |
| r12|Utah | 0.90 |
| r6|Colorado | 0.80 |
| r6|Jackson | 1.10 |
| r6|Utah | 1.60 |

Description (older NBM, not a test): 2020-21: 2146 rows, F0 1.720, F2 1.618; 2021-22: 2249 rows, F0 1.278, F2 1.219

Range table (formula): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 1993 | 301 | no | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | lead 1 under 1 |
| 1 | 1-3 | 587 | 178 | no | 0.00 | 0.68 | 1.26 | 2.08 | 3.23 | lead 1 1-3 |
| 1 | 3-6 | 430 | 127 | no | 0.32 | 0.61 | 1.00 | 1.54 | 2.08 | lead 1 3-6 |
| 1 | 6-12 | 370 | 134 | no | 0.44 | 0.65 | 0.99 | 1.26 | 1.71 | lead 1 6-12, lead 1 12+ |
| 1 | 12+ | 370 | 134 | no | 0.44 | 0.65 | 0.99 | 1.26 | 1.71 | lead 1 6-12, lead 1 12+ |
| 2 | under 1 | 1094 | 167 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 594 | 138 | no | 0.00 | 0.43 | 1.12 | 2.21 | 3.55 | lead 2 1-3 |
| 2 | 3-6 | 613 | 96 | no | 0.24 | 0.57 | 1.04 | 1.69 | 2.45 | lead 2 3-6 |
| 2 | 6-12 | 577 | 101 | no | 0.38 | 0.63 | 1.01 | 1.44 | 1.92 | lead 2 6-12 |
| 2 | 12+ | 223 | 56 | no | 0.50 | 0.74 | 0.97 | 1.36 | 1.69 | lead 2 12+ |

Range table (F0): percentiles of R/P (under 1": R in inches)

| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | under 1 | 2061 | 303 | no | 0.00 | 0.00 | 0.00 | 0.00 | 2.00 | lead 1 under 1 |
| 1 | 1-3 | 570 | 164 | no | 0.00 | 0.75 | 1.41 | 2.34 | 3.63 | lead 1 1-3 |
| 1 | 3-6 | 387 | 135 | no | 0.34 | 0.61 | 1.08 | 1.59 | 2.08 | lead 1 3-6 |
| 1 | 6-12 | 259 | 117 | no | 0.40 | 0.65 | 0.90 | 1.26 | 1.59 | lead 1 6-12 |
| 1 | 12+ | 103 | 61 | no | 0.40 | 0.52 | 0.72 | 1.08 | 1.25 | lead 1 12+ |
| 2 | under 1 | 1223 | 180 | no | 0.00 | 0.00 | 0.00 | 1.00 | 2.00 | lead 2 under 1 |
| 2 | 1-3 | 678 | 111 | no | 0.00 | 0.73 | 1.59 | 2.90 | 4.38 | lead 2 1-3 |
| 2 | 3-6 | 577 | 106 | no | 0.42 | 0.70 | 1.23 | 1.99 | 2.81 | lead 2 3-6 |
| 2 | 6-12 | 420 | 93 | no | 0.36 | 0.72 | 1.16 | 1.63 | 2.19 | lead 2 6-12 |
| 2 | 12+ | 203 | 59 | no | 0.46 | 0.70 | 0.91 | 1.36 | 1.68 | lead 2 12+ |
