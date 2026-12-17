# Short range, paired comparisons

Same site-days, every member present (a pair missing one member is dropped from both sides). Shares of site-days closer (at a 0.1" gauge a forecast is closer only if closer at both ends of the reading's step, else a tie), each side's mean error and median absolute error (inches). **The binomial counts storm blocks**, not site-days: blocks are drawn once per comparison on its all-days pairs, without regard to who was closer (a date is wet if any of the table's sites has an observation or either forecast of 0.10"+ of water, 1"+ in a snow table; each run of consecutive wet dates is a block, and so is each run of dry dates; a date with no pair ends a run); a block votes the majority of its non-tied site-days, and a block with none or an even split is tied and dropped. A reading needs 20 non-tied blocks before 2025-26 with P under 0.05, and 10 non-tied blocks in 2025-26 on the same side of half; anything less is a description.

## (b) HRRR long against the Blend's lead 1, water

HRRR: the 12z run of the day before the observation day, at the gauge's own cell (the stake: the rule's cell), 5 h newer than the Blend's 07z run, which is read at its site's grid point over the four 6 h totals nearest the day (1 to 2 h offset; `blend_score.core_daily`). No column is the Blend v5.x. **Findings only at co-located gauges (`CO_LOCATED_KM`) and Collins**; the others are printed for completeness.

### Atwater (Alta) (SNOTEL): co-located (1.64 km to the Blend's grid point)

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 457 | 14% | 22% | 64% | -0.04 (within the step) | -0.01 (within the step) | +0.07 | +0.06 | 140 (19 / 33) | 0.0704 |
| all days | 2025-26 | 152 | 11% | 12% | 78% | -0.03 (within the step) | +0.02 (within the step) | +0.00 | +0.00 | 38 (8 / 8) | 1 |
| either says 0.10"+ | before 2025-26 | 206 | 31% | 44% | 26% | -0.05 (within the step) | +0.01 (within the step) | +0.22 | +0.19 | 57 (18 / 30) | 0.111 |
| either says 0.10"+ | 2025-26 | 46 | 33% | 37% | 30% | -0.08 | +0.07 | +0.23 | +0.24 | 16 (8 / 7) | 1 |
| either says 0.50"+ | before 2025-26 | 112 | 34% | 47% | 19% | +0.04 (within the step) | +0.09 | +0.30 | +0.24 | 45 (15 / 21) | 0.405 |
| either says 0.50"+ | 2025-26 | 27 | 41% | 44% | 15% | -0.12 | +0.11 | +0.32 | +0.39 | 14 (5 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Snowbird (SNOTEL): co-located (1.90 km to the Blend's grid point)

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 13% | 19% | 68% | +0.03 (within the step) | +0.01 (within the step) | +0.03 | +0.04 | 244 (27 / 46) | 0.0344 |
| all days | 2025-26 | 152 | 11% | 12% | 77% | -0.00 (within the step) | +0.02 (within the step) | +0.00 | +0.00 | 35 (7 / 6) | 1 |
| either says 0.10"+ | before 2025-26 | 307 | 28% | 42% | 30% | +0.12 | +0.08 | +0.19 | +0.18 | 98 (25 / 44) | 0.0295 |
| either says 0.10"+ | 2025-26 | 46 | 35% | 35% | 30% | +0.02 (within the step) | +0.10 | +0.22 | +0.21 | 15 (7 / 5) | 0.774 |
| either says 0.50"+ | before 2025-26 | 166 | 33% | 50% | 17% | +0.23 | +0.16 | +0.39 | +0.28 | 69 (18 / 34) | 0.0365 |
| either says 0.50"+ | 2025-26 | 27 | 41% | 37% | 22% | +0.05 | +0.17 | +0.43 | +0.27 | 13 (6 / 5) | 1 |

- all days: description (2025-26 not on the same side of half)
- either says 0.10"+: description (2025-26 not on the same side of half)
- either says 0.50"+: description (2025-26 not on the same side of half)

### Phillips Bench (Teton Pass) (SNOTEL): mismatched (8.90 km to the Blend's grid point): printed for completeness, not for a finding

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 10% | 14% | 76% | +0.01 (within the step) | +0.01 (within the step) | +0.05 | +0.04 | 255 (24 / 38) | 0.098 |
| all days | 2025-26 | 152 | 13% | 13% | 74% | +0.01 (within the step) | +0.03 (within the step) | +0.02 | +0.03 | 46 (6 / 7) | 1 |
| either says 0.10"+ | before 2025-26 | 316 | 22% | 31% | 47% | +0.04 (within the step) | +0.04 (within the step) | +0.13 | +0.12 | 99 (22 / 35) | 0.111 |
| either says 0.10"+ | 2025-26 | 60 | 33% | 30% | 37% | +0.05 (within the step) | +0.11 | +0.13 | +0.15 | 19 (6 / 6) | 1 |
| either says 0.50"+ | before 2025-26 | 98 | 26% | 41% | 34% | +0.07 | +0.11 | +0.21 | +0.17 | 51 (11 / 24) | 0.041 |
| either says 0.50"+ | 2025-26 | 27 | 41% | 33% | 26% | +0.05 (within the step) | +0.20 | +0.21 | +0.17 | 11 (4 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (2025-26: under 10 non-tied blocks)

### Grand Targhee (SNOTEL): co-located (2.44 km to the Blend's grid point)

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 15% | 19% | 66% | +0.02 (within the step) | +0.01 (within the step) | +0.08 | +0.08 | 251 (27 / 43) | 0.0722 |
| all days | 2025-26 | 94 | 9% | 16% | 76% | +0.00 (within the step) | -0.01 (within the step) | +0.03 | +0.02 | 35 (3 / 6) | 0.508 |
| either says 0.10"+ | before 2025-26 | 336 | 28% | 39% | 33% | +0.10 | +0.07 | +0.16 | +0.14 | 92 (23 / 46) | 0.00762 |
| either says 0.10"+ | 2025-26 | 38 | 21% | 32% | 47% | +0.03 (within the step) | +0.01 (within the step) | +0.14 | +0.13 | 15 (4 / 6) | 0.754 |
| either says 0.50"+ | before 2025-26 | 108 | 26% | 55% | 19% | +0.24 | +0.16 | +0.25 | +0.23 | 55 (10 / 34) | 0.000388 |
| either says 0.50"+ | 2025-26 | 13 thin | 31% | 46% | 23% | +0.05 | +0.04 (within the step) | +0.31 | +0.28 | 7 (3 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: reading: Blend closer
- either says 0.50"+: description (2025-26: under 10 non-tied blocks)

### Tower (Buffalo Pass) (SNOTEL): mismatched (10.21 km to the Blend's grid point): printed for completeness, not for a finding

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 741 | 21% | 17% | 62% | -0.02 (within the step) | -0.05 | +0.10 | +0.10 | 239 (44 / 27) | 0.0568 |
| all days | 2025-26 | 152 | 13% | 12% | 75% | -0.02 (within the step) | -0.05 (within the step) | +0.07 | +0.07 | 51 (9 / 5) | 0.424 |
| either says 0.10"+ | before 2025-26 | 353 | 39% | 33% | 29% | +0.01 (within the step) | -0.05 | +0.18 | +0.18 | 93 (41 / 27) | 0.114 |
| either says 0.10"+ | 2025-26 | 57 | 32% | 28% | 40% | +0.02 (within the step) | -0.06 | +0.18 | +0.17 | 20 (8 / 5) | 0.581 |
| either says 0.50"+ | before 2025-26 | 136 | 43% | 40% | 18% | +0.14 | -0.08 | +0.28 | +0.29 | 60 (24 / 25) | 1 |
| either says 0.50"+ | 2025-26 | 23 | 26% | 48% | 26% | +0.05 | -0.18 | +0.32 | +0.32 | 12 (2 / 5) | 0.453 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Berthoud Summit (SNOTEL): co-located (1.36 km to the Blend's grid point)

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 14% | 15% | 71% | -0.02 (within the step) | -0.04 (within the step) | +0.07 | +0.08 | 249 (38 / 37) | 1 |
| all days | 2025-26 | 152 | 9% | 11% | 80% | -0.01 (within the step) | -0.02 (within the step) | +0.02 | +0.04 | 65 (7 / 12) | 0.359 |
| either says 0.10"+ | before 2025-26 | 279 | 24% | 36% | 40% | +0.04 (within the step) | -0.02 (within the step) | +0.14 | +0.12 | 95 (25 / 40) | 0.0817 |
| either says 0.10"+ | 2025-26 | 47 | 21% | 28% | 51% | +0.02 (within the step) | -0.01 (within the step) | +0.08 | +0.11 | 23 (6 / 10) | 0.454 |
| either says 0.50"+ | before 2025-26 | 45 | 22% | 58% | 20% | +0.16 | +0.03 (within the step) | +0.29 | +0.16 | 30 (5 / 18) | 0.0106 |
| either says 0.50"+ | 2025-26 | 6 thin | 0% | 83% | 17% | +0.13 | +0.06 | +0.43 | +0.23 | 6 (0 / 5) | 0.0625 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (2025-26: under 10 non-tied blocks)

### Grizzly Peak (SNOTEL): mismatched; within 5 km (4.20 km to the Blend's grid point): printed for completeness, not for a finding

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 13% | 12% | 74% | +0.02 (within the step) | +0.01 (within the step) | +0.05 | +0.05 | 315 (37 / 35) | 0.906 |
| all days | 2025-26 | 152 | 9% | 8% | 84% | +0.00 (within the step) | +0.01 (within the step) | +0.03 | +0.03 | 70 (9 / 7) | 0.804 |
| either says 0.10"+ | before 2025-26 | 271 | 31% | 30% | 39% | +0.10 | +0.07 | +0.13 | +0.13 | 111 (30 / 34) | 0.708 |
| either says 0.10"+ | 2025-26 | 41 | 29% | 20% | 51% | +0.08 | +0.10 | +0.10 | +0.12 | 24 (8 / 4) | 0.388 |
| either says 0.50"+ | before 2025-26 | 43 | 40% | 44% | 16% | +0.26 | +0.13 | +0.24 | +0.31 | 30 (10 / 13) | 0.678 |
| either says 0.50"+ | 2025-26 | 4 thin | 25% | 25% | 50% | +0.25 | +0.16 | +0.27 | +0.13 | 4 (1 / 1) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Loveland Basin (SNOTEL): co-located; same cell (0.13 km to the Blend's grid point)

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 8% | 15% | 77% | +0.03 (within the step) | +0.01 (within the step) | +0.05 | +0.04 | 285 (23 / 48) | 0.00407 |
| all days | 2025-26 | 152 | 9% | 11% | 80% | +0.01 (within the step) | +0.02 (within the step) | +0.01 | +0.01 | 61 (8 / 10) | 0.815 |
| either says 0.10"+ | before 2025-26 | 276 | 18% | 37% | 46% | +0.12 | +0.07 | +0.13 | +0.10 | 103 (20 / 48) | 0.000914 |
| either says 0.10"+ | 2025-26 | 45 | 27% | 33% | 40% | +0.09 | +0.09 | +0.13 | +0.12 | 24 (8 / 9) | 1 |
| either says 0.50"+ | before 2025-26 | 44 | 16% | 68% | 16% | +0.35 | +0.20 | +0.34 | +0.20 | 29 (4 / 23) | 0.000311 |
| either says 0.50"+ | 2025-26 | 6 thin | 17% | 67% | 17% | +0.36 | +0.23 | +0.34 | +0.20 | 5 (1 / 3) | 0.625 |

- all days: reading: Blend closer
- either says 0.10"+: reading: Blend closer
- either says 0.50"+: description (2025-26: under 10 non-tied blocks)

### Copper Mountain (SNOTEL): mismatched; within 5 km (4.56 km to the Blend's grid point): printed for completeness, not for a finding

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 9% | 13% | 78% | +0.02 (within the step) | +0.01 (within the step) | +0.04 | +0.04 | 285 (28 / 47) | 0.037 |
| all days | 2025-26 | 152 | 8% | 11% | 82% | +0.01 (within the step) | +0.01 (within the step) | +0.01 | +0.02 | 73 (6 / 8) | 0.791 |
| either says 0.10"+ | before 2025-26 | 262 | 21% | 34% | 45% | +0.11 | +0.08 | +0.14 | +0.11 | 105 (23 / 46) | 0.00762 |
| either says 0.10"+ | 2025-26 | 43 | 26% | 30% | 44% | +0.11 | +0.08 | +0.08 | +0.13 | 22 (6 / 7) | 1 |
| either says 0.50"+ | before 2025-26 | 37 | 22% | 57% | 22% | +0.26 | +0.15 | +0.30 | +0.28 | 26 (5 / 12) | 0.143 |
| either says 0.50"+ | 2025-26 | 7 thin | 14% | 71% | 14% | +0.28 | +0.20 | +0.40 | +0.11 | 6 (1 / 4) | 0.375 |

- all days: description (not a co-located gauge or the stake: no finding here)
- either says 0.10"+: description (not a co-located gauge or the stake: no finding here)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Castle Peak (SNOTEL): mismatched (22.26 km to the Blend's grid point): printed for completeness, not for a finding

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 152 | 15% | 10% | 75% | -0.02 (within the step) | -0.06 | +0.02 | +0.02 | 51 (7 / 6) | 1 |
| all days | 2025-26 | 152 | 10% | 5% | 85% | -0.01 (within the step) | -0.06 | +0.00 | +0.00 | 53 (9 / 5) | 0.424 |
| either says 0.10"+ | before 2025-26 | 46 | 35% | 30% | 35% | +0.02 (within the step) | -0.13 | +0.14 | +0.15 | 17 (6 / 7) | 1 |
| either says 0.10"+ | 2025-26 | 42 | 33% | 19% | 48% | +0.01 (within the step) | -0.17 | +0.13 | +0.15 | 22 (8 / 5) | 0.581 |
| either says 0.50"+ | before 2025-26 | 9 thin | 44% | 44% | 11% | +0.11 | -0.26 | +0.30 | +0.23 | 8 (3 / 4) | 1 |
| either says 0.50"+ | 2025-26 | 14 thin | 36% | 36% | 29% | +0.20 | -0.23 | +0.29 | +0.31 | 10 (4 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Independence Pass (SNOTEL): mismatched (30.89 km to the Blend's grid point): printed for completeness, not for a finding

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 12% | 14% | 74% | +0.04 (within the step) | +0.01 (within the step) | +0.05 | +0.04 | 283 (34 / 42) | 0.422 |
| all days | 2025-26 | 152 | 8% | 7% | 86% | +0.03 (within the step) | +0.01 (within the step) | +0.01 | +0.01 | 69 (8 / 5) | 0.581 |
| either says 0.10"+ | before 2025-26 | 274 | 27% | 34% | 39% | +0.15 | +0.07 | +0.16 | +0.13 | 106 (29 / 41) | 0.188 |
| either says 0.10"+ | 2025-26 | 39 | 26% | 26% | 49% | +0.16 | +0.10 | +0.14 | +0.10 | 22 (7 / 6) | 1 |
| either says 0.50"+ | before 2025-26 | 63 | 29% | 60% | 11% | +0.35 | +0.17 | +0.34 | +0.23 | 38 (6 / 23) | 0.00232 |
| either says 0.50"+ | 2025-26 | 8 thin | 38% | 62% | 0% | +0.49 | +0.30 | +0.52 | +0.45 | 7 (3 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (2025-26: under 10 non-tied blocks)

### Alta-Collins (stake) water: co-located; same cell (0.06 km to the Blend's grid point); the stake: findings allowed

| subset | span | site-days | HRRR closer | Blend closer | tie | mean error HRRR | mean error Blend | median abs error HRRR | median abs error Blend | blocks (non-tied votes HRRR / Blend) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 741 | 26% | 32% | 42% | -0.06 | -0.06 | +0.02 | +0.03 | 231 (69 / 90) | 0.112 |
| all days | 2025-26 | 152 | 24% | 26% | 50% | -0.03 | -0.01 | +0.00 | +0.00 | 40 (15 / 16) | 1 |
| either says 0.10"+ | before 2025-26 | 310 | 44% | 55% | 0% | -0.12 | -0.11 | +0.21 | +0.19 | 104 (36 / 50) | 0.161 |
| either says 0.10"+ | 2025-26 | 47 | 55% | 45% | 0% | -0.09 | -0.04 | +0.17 | +0.21 | 19 (10 / 7) | 0.629 |
| either says 0.50"+ | before 2025-26 | 135 | 39% | 61% | 0% | -0.13 | -0.14 | +0.38 | +0.31 | 61 (20 / 31) | 0.161 |
| either says 0.50"+ | 2025-26 | 28 | 57% | 43% | 0% | -0.15 | -0.07 | +0.31 | +0.32 | 14 (8 / 3) | 0.227 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

## (e) Day 1 against day 2

Resorts and Collins, snow: first24 (12z run of the day before the report) against long (12z run two days before): the 24 h pair (resort mornings in standard time, f00-f24 against f24-f48), the 23 h pair (daylight-time resort mornings and Collins all year, f00-f23 against long's f24-f47: **23 h against a 24 h report**) and both together; blocks are drawn on "together". At the gauges, water: short against long, **the weaker test** (a 12-hour difference with short straddling hour 24). A snow reading is printed only where obs.json states the report clock (the stake, Jackson, Steamboat, Arapahoe Basin, Copper and the pools) and only if it is the same at the rule's cell and the nearest cell; a pooled reading also needs 20 distinct dates in each span.

### Alta-Collins (stake) snow (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |
| all days | 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |
| either says 3"+ | before 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |
| either says 3"+ | 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=0; long n=0.

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 31% | 29% | 40% | -1.1 | -0.7 | +0.2 | +0.3 | 225 (83 / 69) | 0.292 |
| all days | 2025-26 | 152 | 24% | 22% | 54% | -0.5 | -0.2 | +0.0 | +0.0 | 44 (17 / 15) | 0.86 |
| either says 3"+ | before 2025-26 | 223 | 52% | 48% | 0% | -2.4 | -1.4 | +3.6 | +3.8 | 81 (38 / 32) | 0.55 |
| either says 3"+ | 2025-26 | 28 | 54% | 46% | 0% | -2.3 | -0.6 | +1.9 | +3.6 | 14 (7 / 4) | 0.549 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=119, hit 90% (107), bust 1% (1); long n=146, hit 80% (117), bust 5% (8).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 31% | 29% | 40% | -1.1 | -0.7 | +0.2 | +0.3 | 225 (83 / 69) | 0.292 |
| all days | 2025-26 | 152 | 24% | 22% | 54% | -0.5 | -0.2 | +0.0 | +0.0 | 44 (17 / 15) | 0.86 |
| either says 3"+ | before 2025-26 | 223 | 52% | 48% | 0% | -2.4 | -1.4 | +3.6 | +3.8 | 81 (38 / 32) | 0.55 |
| either says 3"+ | 2025-26 | 28 | 54% | 46% | 0% | -2.3 | -0.6 | +1.9 | +3.6 | 14 (7 / 4) | 0.549 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=119, hit 90% (107), bust 1% (1); long n=146, hit 80% (117), bust 5% (8).

### Alta-Collins (stake) snow (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |
| all days | 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |
| either says 3"+ | before 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |
| either says 3"+ | 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=0; long n=0.

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 31% | 27% | 42% | -1.2 | -0.9 | +0.2 | +0.3 | 231 (84 / 66) | 0.165 |
| all days | 2025-26 | 152 | 22% | 22% | 56% | -0.6 | -0.3 | +0.0 | +0.0 | 44 (17 / 16) | 1 |
| either says 3"+ | before 2025-26 | 223 | 52% | 48% | 0% | -2.8 | -1.8 | +3.2 | +3.7 | 82 (36 / 35) | 1 |
| either says 3"+ | 2025-26 | 29 | 55% | 45% | 0% | -2.7 | -1.1 | +2.4 | +3.6 | 15 (7 / 4) | 0.549 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=114, hit 90% (103), bust 1% (1); long n=137, hit 83% (114), bust 5% (7).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 31% | 27% | 42% | -1.2 | -0.9 | +0.2 | +0.3 | 231 (84 / 66) | 0.165 |
| all days | 2025-26 | 152 | 22% | 22% | 56% | -0.6 | -0.3 | +0.0 | +0.0 | 44 (17 / 16) | 1 |
| either says 3"+ | before 2025-26 | 223 | 52% | 48% | 0% | -2.8 | -1.8 | +3.2 | +3.7 | 82 (36 / 35) | 1 |
| either says 3"+ | 2025-26 | 29 | 55% | 45% | 0% | -2.7 | -1.1 | +2.4 | +3.6 | 15 (7 / 4) | 0.549 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=114, hit 90% (103), bust 1% (1); long n=137, hit 83% (114), bust 5% (7).

### Snowbird (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 542 | 34% | 28% | 38% | -0.3 | +0.1 | +0.1 | +0.3 | 157 (63 / 47) | 0.152 |
| all days | 2025-26 | 95 | 32% | 20% | 48% | -0.4 | +0.1 | +0.0 | +0.0 | 27 (11 / 10) | 1 |
| either says 3"+ | before 2025-26 | 175 | 55% | 45% | 0% | -0.2 | +0.9 | +2.8 | +3.7 | 58 (27 / 18) | 0.233 |
| either says 3"+ | 2025-26 | 24 | 71% | 29% | 0% | -1.7 | +0.2 | +2.2 | +3.8 | 11 (8 / 3) | 0.227 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=100, hit 87% (87), bust 2% (2); long n=130, hit 71% (92), bust 11% (14).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 170 | 36% | 21% | 43% | -0.5 | -0.1 | +0.0 | +0.0 | 50 (24 / 15) | 0.2 |
| all days | 2025-26 | 38 | 16% | 13% | 71% | -0.3 | -0.0 | +0.0 | +0.0 | 5 (1 / 1) | 1 |
| either says 3"+ | before 2025-26 | 58 | 66% | 34% | 0% | -1.2 | +0.0 | +2.9 | +4.2 | 24 (15 / 8) | 0.21 |
| either says 3"+ | 2025-26 | 5 thin | 60% | 40% | 0% | -1.9 | +0.1 | +2.2 | +3.0 | 2 (1 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=33, hit 88% (29), bust 3% (1); long n=38, hit 71% (27), bust 16% (6).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 712 | 34% | 27% | 39% | -0.4 | +0.0 | +0.1 | +0.2 | 207 (87 / 62) | 0.0489 |
| all days | 2025-26 | 133 | 27% | 18% | 55% | -0.4 | +0.1 | +0.0 | +0.0 | 32 (12 / 11) | 1 |
| either says 3"+ | before 2025-26 | 233 | 58% | 42% | 0% | -0.5 | +0.7 | +2.8 | +3.7 | 82 (42 / 26) | 0.0681 |
| either says 3"+ | 2025-26 | 29 | 69% | 31% | 0% | -1.7 | +0.2 | +2.2 | +3.8 | 13 (9 / 3) | 0.146 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=133, hit 87% (116), bust 2% (3); long n=168, hit 71% (119), bust 12% (20).

### Jackson Hole (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 527 | 41% | 34% | 25% | -0.6 | -0.1 | +0.5 | +0.7 | 162 (72 / 57) | 0.218 |
| all days | 2025-26 | 105 | 37% | 30% | 33% | +0.1 | +0.5 | +0.2 | +0.5 | 30 (14 / 8) | 0.286 |
| either says 3"+ | before 2025-26 | 194 | 56% | 44% | 0% | -0.8 | +0.4 | +2.5 | +2.9 | 63 (29 / 25) | 0.683 |
| either says 3"+ | 2025-26 | 40 | 50% | 50% | 0% | +0.7 | +1.3 | +1.8 | +2.1 | 14 (7 / 5) | 0.774 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=106, hit 86% (91), bust 4% (4); long n=138, hit 75% (103), bust 7% (9).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 154 | 36% | 30% | 34% | -0.3 | +0.2 | +0.1 | +0.3 | 55 (23 / 11) | 0.0576 |
| all days | 2025-26 | 35 | 20% | 17% | 63% | -0.1 | -0.4 | +0.0 | +0.0 | 9 (2 / 2) | 1 |
| either says 3"+ | before 2025-26 | 45 | 53% | 47% | 0% | -0.3 | +1.2 | +2.0 | +2.7 | 21 (10 / 7) | 0.629 |
| either says 3"+ | 2025-26 | 6 thin | 17% | 83% | 0% | +0.5 | -0.6 | +2.9 | +2.0 | 3 (1 / 2) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=17 thin, hit 71% (12), bust 12% (2); long n=28, hit 61% (17), bust 18% (5).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 40% | 33% | 27% | -0.5 | +0.0 | +0.4 | +0.6 | 217 (95 / 68) | 0.0414 |
| all days | 2025-26 | 140 | 33% | 26% | 41% | +0.1 | +0.3 | +0.1 | +0.2 | 39 (16 / 10) | 0.327 |
| either says 3"+ | before 2025-26 | 239 | 55% | 45% | 0% | -0.7 | +0.6 | +2.3 | +2.8 | 84 (39 / 32) | 0.477 |
| either says 3"+ | 2025-26 | 46 | 46% | 54% | 0% | +0.6 | +1.0 | +1.9 | +2.1 | 17 (8 / 7) | 1 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=123, hit 84% (103), bust 5% (6); long n=166, hit 72% (120), bust 8% (14).

### Jackson Hole (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 527 | 39% | 35% | 26% | -0.8 | -0.3 | +0.5 | +0.7 | 166 (72 / 55) | 0.155 |
| all days | 2025-26 | 105 | 39% | 29% | 32% | -0.2 | +0.2 | +0.2 | +0.2 | 31 (13 / 9) | 0.523 |
| either says 3"+ | before 2025-26 | 181 | 55% | 45% | 0% | -1.3 | -0.1 | +2.2 | +3.0 | 63 (31 / 22) | 0.272 |
| either says 3"+ | 2025-26 | 39 | 64% | 36% | 0% | -0.1 | +0.6 | +1.1 | +1.9 | 13 (10 / 3) | 0.0923 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=100, hit 91% (91), bust 2% (2); long n=129, hit 78% (101), bust 7% (9).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 154 | 34% | 31% | 35% | -0.5 | -0.0 | +0.1 | +0.3 | 55 (24 / 13) | 0.0989 |
| all days | 2025-26 | 35 | 26% | 14% | 60% | -0.2 | -0.4 | +0.0 | +0.0 | 9 (4 / 1) | 0.375 |
| either says 3"+ | before 2025-26 | 43 | 56% | 44% | 0% | -1.0 | +0.4 | +1.6 | +2.4 | 20 (11 / 5) | 0.21 |
| either says 3"+ | 2025-26 | 5 thin | 40% | 60% | 0% | +0.4 | -0.8 | +3.0 | +2.2 | 3 (1 / 2) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=15 thin, hit 80% (12), bust 13% (2); long n=22, hit 73% (16), bust 14% (3).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 38% | 34% | 28% | -0.7 | -0.2 | +0.4 | +0.6 | 221 (96 / 68) | 0.0347 |
| all days | 2025-26 | 140 | 36% | 25% | 39% | -0.2 | +0.0 | +0.1 | +0.1 | 40 (17 / 10) | 0.248 |
| either says 3"+ | before 2025-26 | 224 | 55% | 45% | 0% | -1.2 | +0.0 | +2.1 | +2.8 | 83 (42 / 27) | 0.0912 |
| either says 3"+ | 2025-26 | 44 | 61% | 39% | 0% | -0.0 | +0.5 | +1.4 | +2.0 | 16 (11 / 5) | 0.21 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=115, hit 90% (103), bust 3% (4); long n=151, hit 77% (117), bust 8% (12).

### Grand Targhee (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 469 | 42% | 34% | 25% | -0.6 | -0.1 | +0.6 | +0.7 | 169 (76 / 53) | 0.0523 |
| all days | 2025-26 | 107 | 35% | 34% | 32% | +0.1 | +0.2 | +0.2 | +0.1 | 36 (14 / 14) | 1 |
| either says 3"+ | before 2025-26 | 165 | 56% | 44% | 0% | -0.9 | +0.1 | +2.0 | +2.8 | 66 (36 / 25) | 0.2 |
| either says 3"+ | 2025-26 | 32 | 44% | 56% | 0% | +0.6 | +0.7 | +2.1 | +1.8 | 13 (4 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=81, hit 79% (64), bust 5% (4); long n=89, hit 63% (56), bust 9% (8).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 133 | 35% | 29% | 36% | -0.5 | -0.1 | +0.3 | +0.2 | 53 (22 / 13) | 0.175 |
| all days | 2025-26 | 38 | 24% | 18% | 58% | -0.3 | -0.4 | +0.0 | +0.0 | 10 (5 / 4) | 1 |
| either says 3"+ | before 2025-26 | 39 | 46% | 54% | 0% | -0.4 | +0.8 | +2.5 | +2.6 | 20 (10 / 9) | 1 |
| either says 3"+ | 2025-26 | 5 thin | 40% | 60% | 0% | -1.7 | -1.9 | +1.6 | +3.0 | 2 (0 / 1) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=15 thin, hit 53% (8), bust 13% (2); long n=18 thin, hit 56% (10), bust 17% (3).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 602 | 40% | 33% | 27% | -0.6 | -0.1 | +0.5 | +0.6 | 222 (98 / 66) | 0.0152 |
| all days | 2025-26 | 145 | 32% | 30% | 39% | -0.0 | +0.1 | +0.1 | +0.0 | 46 (19 / 18) | 1 |
| either says 3"+ | before 2025-26 | 204 | 54% | 46% | 0% | -0.8 | +0.2 | +2.1 | +2.8 | 86 (46 / 34) | 0.219 |
| either says 3"+ | 2025-26 | 37 | 43% | 57% | 0% | +0.3 | +0.3 | +2.0 | +1.9 | 15 (4 / 5) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=96, hit 75% (72), bust 6% (6); long n=107, hit 62% (66), bust 10% (11).

### Grand Targhee (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 469 | 39% | 35% | 26% | -0.9 | -0.6 | +0.5 | +0.6 | 171 (66 / 58) | 0.53 |
| all days | 2025-26 | 107 | 38% | 27% | 35% | -0.3 | -0.2 | +0.1 | +0.2 | 38 (18 / 13) | 0.473 |
| either says 3"+ | before 2025-26 | 144 | 59% | 41% | 0% | -1.6 | -0.8 | +2.4 | +2.6 | 61 (36 / 22) | 0.0869 |
| either says 3"+ | 2025-26 | 29 | 55% | 45% | 0% | -0.2 | -0.4 | +1.5 | +1.6 | 13 (8 / 5) | 0.581 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=61, hit 82% (50), bust 3% (2); long n=71, hit 66% (47), bust 6% (4).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 133 | 31% | 32% | 37% | -0.7 | -0.4 | +0.2 | +0.4 | 51 (20 / 15) | 0.5 |
| all days | 2025-26 | 38 | 16% | 21% | 63% | -0.5 | -0.6 | +0.0 | +0.0 | 9 (1 / 5) | 0.219 |
| either says 3"+ | before 2025-26 | 34 | 41% | 59% | 0% | -0.6 | +0.4 | +2.9 | +2.4 | 18 (7 / 7) | 1 |
| either says 3"+ | 2025-26 | 3 thin | 67% | 33% | 0% | -0.2 | -1.8 | +0.8 | +2.2 | 1 (1 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=13 thin, hit 54% (7), bust 15% (2); long n=14 thin, hit 57% (8), bust 14% (2).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 602 | 37% | 34% | 29% | -0.9 | -0.5 | +0.4 | +0.5 | 222 (86 / 73) | 0.341 |
| all days | 2025-26 | 145 | 32% | 26% | 42% | -0.3 | -0.3 | +0.0 | +0.0 | 47 (19 / 18) | 1 |
| either says 3"+ | before 2025-26 | 178 | 56% | 44% | 0% | -1.4 | -0.5 | +2.4 | +2.5 | 79 (43 / 29) | 0.125 |
| either says 3"+ | 2025-26 | 32 | 56% | 44% | 0% | -0.2 | -0.5 | +1.4 | +1.7 | 14 (9 / 5) | 0.424 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=74, hit 77% (57), bust 5% (4); long n=85, hit 65% (55), bust 7% (6).

### Steamboat (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 538 | 38% | 31% | 31% | +0.1 | +0.6 | +0.3 | +0.4 | 161 (59 / 43) | 0.137 |
| all days | 2025-26 | 109 | 35% | 25% | 40% | +0.2 | +0.5 | +0.0 | +0.1 | 36 (14 / 10) | 0.541 |
| either says 3"+ | before 2025-26 | 190 | 56% | 44% | 0% | +0.9 | +1.9 | +2.3 | +2.9 | 64 (30 / 20) | 0.203 |
| either says 3"+ | 2025-26 | 23 | 70% | 26% | 4% | +1.6 | +2.5 | +1.1 | +4.6 | 13 (8 / 3) | 0.227 |

- all days: depends on the cell (rule's cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05); nearest cell: reading: first24 closer)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=98, hit 74% (73), bust 7% (7); long n=109, hit 65% (71), bust 10% (11).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 162 | 35% | 28% | 36% | +0.3 | +0.5 | +0.0 | +0.0 | 52 (24 / 16) | 0.268 |
| all days | 2025-26 | 28 | 21% | 11% | 68% | +0.2 | +0.3 | +0.0 | +0.0 | 7 (3 / 2) | 1 |
| either says 3"+ | before 2025-26 | 41 | 63% | 37% | 0% | +1.6 | +2.2 | +1.3 | +2.8 | 22 (11 / 6) | 0.332 |
| either says 3"+ | 2025-26 | 3 thin | 67% | 33% | 0% | +2.0 | +3.0 | +1.2 | +3.1 | 1 (1 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=19 thin, hit 68% (13), bust 5% (1); long n=22, hit 64% (14), bust 23% (5).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 700 | 37% | 31% | 32% | +0.2 | +0.6 | +0.2 | +0.3 | 213 (83 / 59) | 0.0532 |
| all days | 2025-26 | 137 | 32% | 22% | 46% | +0.2 | +0.4 | +0.0 | +0.0 | 43 (17 / 12) | 0.458 |
| either says 3"+ | before 2025-26 | 231 | 57% | 43% | 0% | +1.0 | +1.9 | +2.1 | +2.9 | 86 (41 / 26) | 0.0864 |
| either says 3"+ | 2025-26 | 26 | 69% | 27% | 4% | +1.6 | +2.6 | +1.2 | +4.0 | 14 (9 / 3) | 0.146 |

- all days: depends on the cell (rule's cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05); nearest cell: reading: first24 closer)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=117, hit 74% (86), bust 7% (8); long n=131, hit 65% (85), bust 12% (16).

### Steamboat (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 538 | 37% | 31% | 32% | -0.1 | +0.2 | +0.3 | +0.5 | 165 (68 / 44) | 0.0293 |
| all days | 2025-26 | 109 | 37% | 24% | 39% | -0.1 | +0.2 | +0.0 | +0.0 | 38 (17 / 9) | 0.169 |
| either says 3"+ | before 2025-26 | 180 | 54% | 46% | 0% | +0.2 | +1.1 | +2.3 | +2.5 | 65 (31 / 23) | 0.341 |
| either says 3"+ | 2025-26 | 23 | 78% | 22% | 0% | +0.5 | +1.6 | +1.0 | +3.3 | 13 (10 / 2) | 0.0386 |

- all days: depends on the cell (rule's cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05); nearest cell: reading: first24 closer)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=85, hit 76% (65), bust 7% (6); long n=92, hit 67% (62), bust 11% (10).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 162 | 35% | 26% | 40% | +0.1 | +0.3 | +0.0 | +0.0 | 52 (21 / 14) | 0.311 |
| all days | 2025-26 | 28 | 21% | 11% | 68% | +0.1 | +0.2 | +0.0 | +0.0 | 7 (3 / 2) | 1 |
| either says 3"+ | before 2025-26 | 39 | 69% | 31% | 0% | +0.9 | +1.5 | +1.5 | +3.0 | 22 (13 / 5) | 0.0963 |
| either says 3"+ | 2025-26 | 3 thin | 67% | 33% | 0% | +1.2 | +2.1 | +1.1 | +1.9 | 1 (1 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=17 thin, hit 71% (12), bust 0% (0); long n=15 thin, hit 67% (10), bust 27% (4).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 700 | 36% | 30% | 34% | -0.1 | +0.2 | +0.2 | +0.3 | 217 (89 / 58) | 0.0131 |
| all days | 2025-26 | 137 | 34% | 21% | 45% | -0.1 | +0.2 | +0.0 | +0.0 | 45 (20 / 11) | 0.15 |
| either says 3"+ | before 2025-26 | 219 | 57% | 43% | 0% | +0.4 | +1.1 | +2.1 | +2.7 | 87 (44 / 28) | 0.0764 |
| either says 3"+ | 2025-26 | 26 | 77% | 23% | 0% | +0.5 | +1.7 | +1.0 | +2.8 | 14 (11 / 2) | 0.0225 |

- all days: depends on the cell (rule's cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05); nearest cell: reading: first24 closer)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=102, hit 75% (77), bust 6% (6); long n=107, hit 67% (72), bust 13% (14).

### Aspen Snowmass (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 534 | 40% | 25% | 35% | +0.0 | +0.3 | +0.2 | +0.2 | 182 (82 / 42) | 0.000416 |
| all days | 2025-26 | 111 | 30% | 29% | 41% | +0.1 | +0.2 | +0.0 | +0.0 | 37 (14 / 13) | 1 |
| either says 3"+ | before 2025-26 | 139 | 63% | 37% | 0% | +1.2 | +2.0 | +2.1 | +2.5 | 58 (31 / 18) | 0.0854 |
| either says 3"+ | 2025-26 | 19 thin | 47% | 53% | 0% | +1.2 | +1.6 | +3.0 | +3.2 | 13 (5 / 5) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=67, hit 67% (45), bust 4% (3); long n=76, hit 61% (46), bust 14% (11).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 168 | 34% | 30% | 36% | +0.0 | -0.1 | +0.1 | +0.2 | 54 (19 / 17) | 0.868 |
| all days | 2025-26 | 29 | 21% | 7% | 72% | -0.1 | +0.4 | +0.0 | +0.0 | 6 (4 / 1) | 0.375 |
| either says 3"+ | before 2025-26 | 47 | 53% | 47% | 0% | +0.3 | +0.2 | +2.5 | +2.0 | 22 (11 / 8) | 0.648 |
| either says 3"+ | 2025-26 | 4 thin | 75% | 25% | 0% | -0.3 | +2.9 | +2.3 | +3.4 | 2 (2 / 0) | 0.5 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=21, hit 52% (11), bust 5% (1); long n=23, hit 61% (14), bust 0% (0).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 702 | 38% | 26% | 36% | +0.0 | +0.2 | +0.1 | +0.2 | 236 (101 / 59) | 0.00112 |
| all days | 2025-26 | 140 | 28% | 24% | 48% | +0.1 | +0.3 | +0.0 | +0.0 | 43 (18 / 14) | 0.597 |
| either says 3"+ | before 2025-26 | 186 | 60% | 40% | 0% | +1.0 | +1.5 | +2.2 | +2.4 | 80 (42 / 26) | 0.0681 |
| either says 3"+ | 2025-26 | 23 | 52% | 48% | 0% | +0.9 | +1.8 | +3.0 | +3.2 | 15 (7 / 5) | 0.774 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=88, hit 64% (56), bust 5% (4); long n=99, hit 61% (60), bust 11% (11).

### Winter Park (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 37% | 31% | 31% | -0.5 | -0.4 | +0.2 | +0.3 | 194 (82 / 56) | 0.0329 |
| all days | 2025-26 | 113 | 36% | 24% | 40% | -0.4 | -0.2 | +0.1 | +0.3 | 42 (19 / 10) | 0.136 |
| either says 3"+ | before 2025-26 | 120 | 59% | 40% | 1% | -0.2 | +0.0 | +1.5 | +2.5 | 60 (34 / 18) | 0.0365 |
| either says 3"+ | 2025-26 | 20 | 75% | 25% | 0% | -0.4 | +0.6 | +1.1 | +2.1 | 12 (8 / 2) | 0.109 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)

Said 6"+ on these paired days, all seasons: first24 n=37, hit 70% (26), bust 11% (4); long n=38, hit 55% (21), bust 16% (6).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 172 | 35% | 30% | 35% | -0.5 | -0.1 | +0.1 | +0.1 | 62 (23 / 18) | 0.533 |
| all days | 2025-26 | 38 | 29% | 16% | 55% | -0.2 | -0.4 | +0.0 | +0.0 | 12 (8 / 2) | 0.109 |
| either says 3"+ | before 2025-26 | 36 | 53% | 47% | 0% | -1.2 | +0.5 | +2.9 | +3.2 | 22 (10 / 8) | 0.815 |
| either says 3"+ | 2025-26 | 3 thin | 100% | 0% | 0% | +0.2 | -3.4 | +1.4 | +3.0 | 3 (3 / 0) | 0.25 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=12 thin, hit 67% (8), bust 8% (1); long n=15 thin, hit 73% (11), bust 7% (1).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 734 | 37% | 31% | 32% | -0.5 | -0.3 | +0.2 | +0.3 | 256 (105 / 74) | 0.0247 |
| all days | 2025-26 | 151 | 34% | 22% | 44% | -0.4 | -0.3 | +0.0 | +0.1 | 54 (27 / 12) | 0.0237 |
| either says 3"+ | before 2025-26 | 156 | 58% | 42% | 1% | -0.4 | +0.1 | +2.1 | +2.6 | 82 (44 / 26) | 0.0414 |
| either says 3"+ | 2025-26 | 23 | 78% | 22% | 0% | -0.3 | +0.1 | +1.1 | +2.4 | 15 (11 / 2) | 0.0225 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)

Said 6"+ on these paired days, all seasons: first24 n=49, hit 69% (34), bust 10% (5); long n=53, hit 60% (32), bust 13% (7).

### Winter Park (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 37% | 28% | 35% | -0.8 | -0.7 | +0.2 | +0.3 | 198 (82 / 49) | 0.00498 |
| all days | 2025-26 | 113 | 35% | 25% | 40% | -0.7 | -0.5 | +0.1 | +0.2 | 42 (16 / 11) | 0.442 |
| either says 3"+ | before 2025-26 | 91 | 60% | 40% | 0% | -1.0 | -0.8 | +1.9 | +2.5 | 51 (29 / 16) | 0.0725 |
| either says 3"+ | 2025-26 | 15 thin | 60% | 40% | 0% | -1.7 | -0.6 | +1.8 | +2.0 | 10 (4 / 5) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)

Said 6"+ on these paired days, all seasons: first24 n=25, hit 72% (18), bust 16% (4); long n=22, hit 55% (12), bust 14% (3).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 172 | 33% | 26% | 41% | -0.9 | -0.5 | +0.0 | +0.1 | 62 (27 / 18) | 0.233 |
| all days | 2025-26 | 38 | 29% | 8% | 63% | -0.4 | -0.5 | +0.0 | +0.0 | 10 (7 / 1) | 0.0703 |
| either says 3"+ | before 2025-26 | 30 | 53% | 47% | 0% | -2.5 | -0.7 | +3.3 | +2.8 | 19 (8 / 7) | 1 |
| either says 3"+ | 2025-26 | 2 thin | 100% | 0% | 0% | -3.0 | -6.8 | +3.0 | +6.8 | 2 (2 / 0) | 0.5 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=7 thin, hit 71% (5), bust 0% (0); long n=9 thin, hit 67% (6), bust 11% (1).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 734 | 36% | 28% | 36% | -0.8 | -0.7 | +0.1 | +0.2 | 260 (109 / 67) | 0.00191 |
| all days | 2025-26 | 151 | 34% | 21% | 46% | -0.6 | -0.5 | +0.0 | +0.0 | 52 (23 / 12) | 0.0895 |
| either says 3"+ | before 2025-26 | 121 | 59% | 41% | 0% | -1.4 | -0.8 | +2.3 | +2.6 | 70 (37 / 23) | 0.0925 |
| either says 3"+ | 2025-26 | 17 thin | 65% | 35% | 0% | -1.9 | -1.4 | +2.1 | +2.3 | 12 (6 / 5) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)

Said 6"+ on these paired days, all seasons: first24 n=32, hit 72% (23), bust 12% (4); long n=31, hit 58% (18), bust 13% (4).

### Arapahoe Basin (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 516 | 41% | 28% | 31% | +0.3 | +0.4 | +0.2 | +0.3 | 211 (90 / 54) | 0.00339 |
| all days | 2025-26 | 112 | 42% | 25% | 33% | +0.2 | +0.1 | +0.2 | +0.4 | 44 (21 / 7) | 0.0125 |
| either says 3"+ | before 2025-26 | 130 | 58% | 42% | 0% | +1.6 | +1.7 | +2.2 | +2.4 | 68 (33 / 24) | 0.289 |
| either says 3"+ | 2025-26 | 21 | 62% | 38% | 0% | +1.8 | +1.4 | +2.8 | +2.9 | 13 (6 / 3) | 0.508 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=42, hit 43% (18), bust 14% (6); long n=41, hit 37% (15), bust 20% (8).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 150 | 37% | 32% | 31% | +0.6 | +0.7 | +0.1 | +0.2 | 64 (25 / 20) | 0.551 |
| all days | 2025-26 | 38 | 26% | 29% | 45% | +0.2 | +0.3 | +0.0 | +0.0 | 10 (6 / 3) | 0.508 |
| either says 3"+ | before 2025-26 | 41 | 61% | 39% | 0% | +2.4 | +3.0 | +2.6 | +2.7 | 22 (12 / 5) | 0.143 |
| either says 3"+ | 2025-26 | 5 thin | 60% | 40% | 0% | +2.0 | +1.5 | +1.1 | +4.1 | 3 (1 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=13 thin, hit 38% (5), bust 23% (3); long n=15 thin, hit 33% (5), bust 33% (5).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 666 | 40% | 29% | 31% | +0.4 | +0.5 | +0.2 | +0.3 | 275 (115 / 74) | 0.00351 |
| all days | 2025-26 | 150 | 38% | 26% | 36% | +0.2 | +0.2 | +0.1 | +0.2 | 54 (27 / 10) | 0.00763 |
| either says 3"+ | before 2025-26 | 171 | 59% | 41% | 0% | +1.8 | +2.0 | +2.2 | +2.5 | 90 (45 / 29) | 0.0805 |
| either says 3"+ | 2025-26 | 26 | 62% | 38% | 0% | +1.9 | +1.4 | +2.3 | +3.7 | 16 (7 / 3) | 0.344 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=55, hit 42% (23), bust 16% (9); long n=56, hit 36% (20), bust 23% (13).

### Arapahoe Basin (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 516 | 40% | 27% | 33% | +0.1 | +0.2 | +0.3 | +0.3 | 213 (92 / 54) | 0.00209 |
| all days | 2025-26 | 112 | 39% | 26% | 35% | -0.1 | -0.1 | +0.2 | +0.2 | 44 (21 / 11) | 0.11 |
| either says 3"+ | before 2025-26 | 108 | 57% | 43% | 0% | +1.0 | +1.2 | +2.0 | +2.2 | 58 (27 / 22) | 0.568 |
| either says 3"+ | 2025-26 | 20 | 60% | 40% | 0% | +0.9 | +0.5 | +2.7 | +3.2 | 12 (4 / 3) | 1 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=27, hit 56% (15), bust 7% (2); long n=31, hit 39% (12), bust 16% (5).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 150 | 35% | 31% | 34% | +0.2 | +0.3 | +0.1 | +0.2 | 67 (26 / 23) | 0.775 |
| all days | 2025-26 | 38 | 26% | 26% | 47% | -0.0 | +0.1 | +0.0 | +0.0 | 10 (6 / 2) | 0.289 |
| either says 3"+ | before 2025-26 | 35 | 54% | 46% | 0% | +1.4 | +2.1 | +2.2 | +2.3 | 22 (11 / 6) | 0.332 |
| either says 3"+ | 2025-26 | 4 thin | 75% | 25% | 0% | +1.1 | +0.0 | +1.2 | +3.1 | 3 (2 / 0) | 0.5 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=10 thin, hit 40% (4), bust 20% (2); long n=8 thin, hit 50% (4), bust 12% (1).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 666 | 39% | 28% | 33% | +0.1 | +0.2 | +0.2 | +0.3 | 280 (118 / 77) | 0.00406 |
| all days | 2025-26 | 150 | 36% | 26% | 38% | -0.1 | -0.1 | +0.1 | +0.1 | 54 (27 / 13) | 0.0385 |
| either says 3"+ | before 2025-26 | 143 | 57% | 43% | 0% | +1.1 | +1.4 | +2.0 | +2.2 | 80 (38 / 28) | 0.268 |
| either says 3"+ | 2025-26 | 24 | 62% | 38% | 0% | +0.9 | +0.4 | +2.5 | +3.2 | 15 (6 / 3) | 0.508 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=37, hit 51% (19), bust 11% (4); long n=39, hit 41% (16), bust 15% (6).

### Copper Mountain (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 523 | 38% | 30% | 33% | +0.1 | +0.2 | +0.2 | +0.3 | 208 (81 / 57) | 0.0498 |
| all days | 2025-26 | 113 | 37% | 27% | 36% | -0.2 | +0.1 | +0.1 | +0.1 | 48 (20 / 11) | 0.15 |
| either says 3"+ | before 2025-26 | 126 | 51% | 49% | 0% | +1.1 | +1.4 | +2.1 | +2.3 | 57 (26 / 22) | 0.665 |
| either says 3"+ | 2025-26 | 17 thin | 65% | 35% | 0% | +0.4 | +1.8 | +2.3 | +2.5 | 11 (8 / 2) | 0.109 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=47, hit 43% (20), bust 9% (4); long n=50, hit 44% (22), bust 12% (6).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 169 | 37% | 30% | 34% | +0.1 | +0.2 | +0.1 | +0.2 | 58 (24 / 15) | 0.2 |
| all days | 2025-26 | 38 | 32% | 16% | 53% | -0.2 | -0.1 | +0.0 | +0.0 | 12 (5 / 2) | 0.453 |
| either says 3"+ | before 2025-26 | 40 | 58% | 42% | 0% | +1.0 | +1.3 | +1.4 | +1.7 | 22 (12 / 6) | 0.238 |
| either says 3"+ | 2025-26 | 4 thin | 75% | 25% | 0% | -0.1 | -0.2 | +1.1 | +2.7 | 2 (2 / 0) | 0.5 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=12 thin, hit 42% (5), bust 25% (3); long n=12 thin, hit 25% (3), bust 42% (5).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 692 | 38% | 30% | 33% | +0.1 | +0.2 | +0.2 | +0.3 | 266 (105 / 72) | 0.0159 |
| all days | 2025-26 | 151 | 36% | 24% | 40% | -0.2 | +0.1 | +0.0 | +0.0 | 60 (25 / 13) | 0.073 |
| either says 3"+ | before 2025-26 | 166 | 52% | 48% | 0% | +1.1 | +1.4 | +2.0 | +2.1 | 79 (38 / 28) | 0.268 |
| either says 3"+ | 2025-26 | 21 | 67% | 33% | 0% | +0.3 | +1.4 | +1.6 | +2.5 | 13 (10 / 2) | 0.0386 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=59, hit 42% (25), bust 12% (7); long n=62, hit 40% (25), bust 18% (11).

### Copper Mountain (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 523 | 38% | 30% | 33% | -0.1 | -0.0 | +0.2 | +0.3 | 208 (82 / 57) | 0.0414 |
| all days | 2025-26 | 113 | 36% | 24% | 40% | -0.3 | -0.0 | +0.0 | +0.1 | 48 (20 / 11) | 0.15 |
| either says 3"+ | before 2025-26 | 117 | 52% | 48% | 0% | +0.4 | +0.8 | +2.0 | +2.0 | 55 (25 / 22) | 0.771 |
| either says 3"+ | 2025-26 | 17 thin | 76% | 24% | 0% | -0.2 | +1.1 | +1.8 | +2.7 | 11 (8 / 1) | 0.0391 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=37, hit 51% (19), bust 5% (2); long n=42, hit 48% (20), bust 12% (5).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 169 | 34% | 30% | 36% | -0.0 | +0.0 | +0.1 | +0.2 | 58 (22 / 18) | 0.636 |
| all days | 2025-26 | 38 | 26% | 18% | 55% | -0.3 | -0.2 | +0.0 | +0.0 | 12 (6 / 3) | 0.508 |
| either says 3"+ | before 2025-26 | 40 | 55% | 45% | 0% | +0.4 | +0.6 | +1.3 | +1.7 | 22 (8 / 5) | 0.581 |
| either says 3"+ | 2025-26 | 4 thin | 50% | 50% | 0% | -0.9 | -1.0 | +1.2 | +1.7 | 2 (1 / 1) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=6 thin, hit 33% (2), bust 33% (2); long n=10 thin, hit 30% (3), bust 30% (3).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 692 | 37% | 30% | 33% | -0.1 | +0.0 | +0.2 | +0.2 | 266 (104 / 75) | 0.0361 |
| all days | 2025-26 | 151 | 34% | 23% | 44% | -0.3 | -0.1 | +0.0 | +0.0 | 60 (26 / 14) | 0.0807 |
| either says 3"+ | before 2025-26 | 157 | 53% | 47% | 0% | +0.4 | +0.7 | +1.9 | +2.0 | 77 (33 / 27) | 0.519 |
| either says 3"+ | 2025-26 | 21 | 71% | 29% | 0% | -0.3 | +0.7 | +1.7 | +2.7 | 13 (9 / 2) | 0.0654 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=43, hit 49% (21), bust 9% (4); long n=52, hit 44% (23), bust 15% (8).

### Aspen Highlands (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 491 | 41% | 26% | 32% | -0.1 | +0.1 | +0.2 | +0.3 | 181 (74 / 49) | 0.03 |
| all days | 2025-26 | 105 | 28% | 30% | 43% | +0.2 | +0.4 | +0.0 | +0.0 | 36 (15 / 14) | 1 |
| either says 3"+ | before 2025-26 | 128 | 61% | 39% | 0% | +0.6 | +1.2 | +1.7 | +2.1 | 56 (30 / 18) | 0.111 |
| either says 3"+ | 2025-26 | 19 thin | 42% | 58% | 0% | +1.3 | +2.6 | +2.4 | +2.1 | 13 (5 / 7) | 0.774 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=51, hit 76% (39), bust 6% (3); long n=63, hit 65% (41), bust 14% (9).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 142 | 40% | 25% | 35% | -0.0 | +0.0 | +0.2 | +0.5 | 47 (23 / 11) | 0.0576 |
| all days | 2025-26 | 22 | 18% | 0% | 82% | -0.0 | +0.1 | +0.0 | +0.0 | 4 (3 / 0) | 0.25 |
| either says 3"+ | before 2025-26 | 40 | 60% | 40% | 0% | +0.5 | +0.6 | +2.1 | +2.3 | 20 (11 / 6) | 0.332 |
| either says 3"+ | 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=17 thin, hit 59% (10), bust 18% (3); long n=18 thin, hit 61% (11), bust 22% (4).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 41% | 26% | 33% | -0.1 | +0.1 | +0.2 | +0.3 | 228 (97 / 60) | 0.00392 |
| all days | 2025-26 | 127 | 26% | 24% | 50% | +0.1 | +0.4 | +0.0 | +0.0 | 40 (18 / 14) | 0.597 |
| either says 3"+ | before 2025-26 | 168 | 61% | 39% | 0% | +0.6 | +1.0 | +1.9 | +2.2 | 76 (41 / 24) | 0.0464 |
| either says 3"+ | 2025-26 | 19 thin | 42% | 58% | 0% | +1.3 | +2.6 | +2.4 | +2.1 | 13 (5 / 7) | 0.774 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (2025-26 not on the same side of half)

Said 6"+ on these paired days, all seasons: first24 n=68, hit 72% (49), bust 9% (6); long n=81, hit 64% (52), bust 16% (13).

### Aspen Highlands (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 491 | 38% | 28% | 34% | -0.4 | -0.2 | +0.1 | +0.2 | 179 (72 / 46) | 0.021 |
| all days | 2025-26 | 105 | 25% | 27% | 49% | -0.0 | +0.1 | +0.0 | +0.0 | 32 (11 / 15) | 0.557 |
| either says 3"+ | before 2025-26 | 107 | 58% | 42% | 0% | -0.3 | +0.5 | +2.1 | +2.3 | 52 (24 / 18) | 0.441 |
| either says 3"+ | 2025-26 | 17 thin | 47% | 53% | 0% | +0.7 | +1.1 | +2.9 | +1.8 | 12 (5 / 6) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=39, hit 79% (31), bust 8% (3); long n=44, hit 70% (31), bust 14% (6).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 142 | 36% | 26% | 38% | -0.5 | -0.5 | +0.2 | +0.4 | 49 (21 / 12) | 0.163 |
| all days | 2025-26 | 22 | 14% | 0% | 86% | -0.0 | +0.1 | +0.0 | +0.0 | 4 (3 / 0) | 0.25 |
| either says 3"+ | before 2025-26 | 31 | 55% | 45% | 0% | -0.5 | -0.8 | +2.1 | +2.7 | 18 (8 / 6) | 0.791 |
| either says 3"+ | 2025-26 | 0 thin | – | – | – | – | – | – | – | 0 (0 / 0) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=11 thin, hit 45% (5), bust 18% (2); long n=9 thin, hit 67% (6), bust 11% (1).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 38% | 27% | 35% | -0.4 | -0.2 | +0.1 | +0.2 | 228 (93 / 58) | 0.00548 |
| all days | 2025-26 | 127 | 23% | 22% | 55% | -0.0 | +0.1 | +0.0 | +0.0 | 36 (14 / 15) | 1 |
| either says 3"+ | before 2025-26 | 138 | 57% | 43% | 0% | -0.4 | +0.2 | +2.1 | +2.4 | 70 (32 / 24) | 0.35 |
| either says 3"+ | 2025-26 | 17 thin | 47% | 53% | 0% | +0.7 | +1.1 | +2.9 | +1.8 | 12 (5 / 6) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=50, hit 72% (36), bust 10% (5); long n=53, hit 70% (37), bust 13% (7).

### Pool: Jackson (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 527 | 41% | 34% | 25% | -0.6 | -0.1 | +0.5 | +0.7 | 162 (72 / 57) | 0.218 |
| all days | 2025-26 | 105 | 37% | 30% | 33% | +0.1 | +0.5 | +0.2 | +0.5 | 30 (14 / 8) | 0.286 |
| either says 3"+ | before 2025-26 | 194 | 56% | 44% | 0% | -0.8 | +0.4 | +2.5 | +2.9 | 63 (29 / 25) | 0.683 |
| either says 3"+ | 2025-26 | 40 | 50% | 50% | 0% | +0.7 | +1.3 | +1.8 | +2.1 | 14 (7 / 5) | 0.774 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=106, hit 86% (91), bust 4% (4); long n=138, hit 75% (103), bust 7% (9).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 154 | 36% | 30% | 34% | -0.3 | +0.2 | +0.1 | +0.3 | 55 (23 / 11) | 0.0576 |
| all days | 2025-26 | 35 | 20% | 17% | 63% | -0.1 | -0.4 | +0.0 | +0.0 | 9 (2 / 2) | 1 |
| either says 3"+ | before 2025-26 | 45 | 53% | 47% | 0% | -0.3 | +1.2 | +2.0 | +2.7 | 21 (10 / 7) | 0.629 |
| either says 3"+ | 2025-26 | 6 thin | 17% | 83% | 0% | +0.5 | -0.6 | +2.9 | +2.0 | 3 (1 / 2) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=17 thin, hit 71% (12), bust 12% (2); long n=28, hit 61% (17), bust 18% (5).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 40% | 33% | 27% | -0.5 | +0.0 | +0.4 | +0.6 | 217 (95 / 68) | 0.0414 |
| all days | 2025-26 | 140 | 33% | 26% | 41% | +0.1 | +0.3 | +0.1 | +0.2 | 39 (16 / 10) | 0.327 |
| either says 3"+ | before 2025-26 | 239 | 55% | 45% | 0% | -0.7 | +0.6 | +2.3 | +2.8 | 84 (39 / 32) | 0.477 |
| either says 3"+ | 2025-26 | 46 | 46% | 54% | 0% | +0.6 | +1.0 | +1.9 | +2.1 | 17 (8 / 7) | 1 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=123, hit 84% (103), bust 5% (6); long n=166, hit 72% (120), bust 8% (14).

### Pool: Jackson (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 527 | 39% | 35% | 26% | -0.8 | -0.3 | +0.5 | +0.7 | 166 (72 / 55) | 0.155 |
| all days | 2025-26 | 105 | 39% | 29% | 32% | -0.2 | +0.2 | +0.2 | +0.2 | 31 (13 / 9) | 0.523 |
| either says 3"+ | before 2025-26 | 181 | 55% | 45% | 0% | -1.3 | -0.1 | +2.2 | +3.0 | 63 (31 / 22) | 0.272 |
| either says 3"+ | 2025-26 | 39 | 64% | 36% | 0% | -0.1 | +0.6 | +1.1 | +1.9 | 13 (10 / 3) | 0.0923 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=100, hit 91% (91), bust 2% (2); long n=129, hit 78% (101), bust 7% (9).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 154 | 34% | 31% | 35% | -0.5 | -0.0 | +0.1 | +0.3 | 55 (24 / 13) | 0.0989 |
| all days | 2025-26 | 35 | 26% | 14% | 60% | -0.2 | -0.4 | +0.0 | +0.0 | 9 (4 / 1) | 0.375 |
| either says 3"+ | before 2025-26 | 43 | 56% | 44% | 0% | -1.0 | +0.4 | +1.6 | +2.4 | 20 (11 / 5) | 0.21 |
| either says 3"+ | 2025-26 | 5 thin | 40% | 60% | 0% | +0.4 | -0.8 | +3.0 | +2.2 | 3 (1 / 2) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=15 thin, hit 80% (12), bust 13% (2); long n=22, hit 73% (16), bust 14% (3).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 38% | 34% | 28% | -0.7 | -0.2 | +0.4 | +0.6 | 221 (96 / 68) | 0.0347 |
| all days | 2025-26 | 140 | 36% | 25% | 39% | -0.2 | +0.0 | +0.1 | +0.1 | 40 (17 / 10) | 0.248 |
| either says 3"+ | before 2025-26 | 224 | 55% | 45% | 0% | -1.2 | +0.0 | +2.1 | +2.8 | 83 (42 / 27) | 0.0912 |
| either says 3"+ | 2025-26 | 44 | 61% | 39% | 0% | -0.0 | +0.5 | +1.4 | +2.0 | 16 (11 / 5) | 0.21 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=115, hit 90% (103), bust 3% (4); long n=151, hit 77% (117), bust 8% (12).

### Pool: Colorado (rule's cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1577 | 39% | 30% | 32% | +0.2 | +0.4 | +0.2 | +0.4 | 174 (85 / 54) | 0.0107 |
| all days | 2025-26 | 334 | 38% | 25% | 37% | +0.1 | +0.2 | +0.1 | +0.2 | 38 (19 / 7) | 0.029 |
| either says 3"+ | before 2025-26 | 446 | 55% | 45% | 0% | +1.1 | +1.7 | +2.2 | +2.6 | 68 (38 / 22) | 0.0519 |
| either says 3"+ | 2025-26 | 61 | 66% | 33% | 2% | +1.3 | +2.0 | +1.7 | +3.8 | 13 (10 / 1) | 0.0117 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=187, hit 59% (111), bust 9% (17); long n=200, hit 54% (108), bust 12% (25).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 481 | 36% | 30% | 34% | +0.3 | +0.5 | +0.1 | +0.1 | 53 (28 / 16) | 0.0961 |
| all days | 2025-26 | 104 | 27% | 19% | 54% | +0.0 | +0.1 | +0.0 | +0.0 | 12 (7 / 1) | 0.0703 |
| either says 3"+ | before 2025-26 | 122 | 61% | 39% | 0% | +1.7 | +2.2 | +1.7 | +2.5 | 22 (16 / 3) | 0.00443 |
| either says 3"+ | 2025-26 | 12 thin | 67% | 33% | 0% | +1.3 | +1.3 | +1.1 | +3.4 | 3 (2 / 0) | 0.5 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=44, hit 52% (23), bust 16% (7); long n=49, hit 45% (22), bust 31% (15).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2058 | 38% | 30% | 32% | +0.2 | +0.4 | +0.2 | +0.3 | 227 (113 / 70) | 0.00183 |
| all days | 2025-26 | 438 | 35% | 24% | 41% | +0.0 | +0.2 | +0.0 | +0.0 | 50 (26 / 8) | 0.00294 |
| either says 3"+ | before 2025-26 | 568 | 56% | 44% | 0% | +1.3 | +1.8 | +2.1 | +2.5 | 90 (54 / 25) | 0.00147 |
| either says 3"+ | 2025-26 | 73 | 66% | 33% | 1% | +1.3 | +1.8 | +1.6 | +3.6 | 16 (12 / 1) | 0.00342 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: depends on the cell (rule's cell: reading: first24 closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05))

Said 6"+ on these paired days, all seasons: first24 n=231, hit 58% (134), bust 10% (24); long n=249, hit 52% (130), bust 16% (40).

### Pool: Colorado (nearest cell)

#### 24 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1577 | 38% | 29% | 33% | -0.1 | +0.1 | +0.2 | +0.3 | 180 (84 / 53) | 0.0101 |
| all days | 2025-26 | 334 | 37% | 25% | 38% | -0.2 | +0.0 | +0.1 | +0.1 | 38 (19 / 9) | 0.0872 |
| either says 3"+ | before 2025-26 | 405 | 54% | 46% | 0% | +0.5 | +1.0 | +2.1 | +2.3 | 65 (35 / 25) | 0.245 |
| either says 3"+ | 2025-26 | 60 | 72% | 28% | 0% | +0.4 | +1.1 | +1.8 | +2.8 | 12 (9 / 0) | 0.00391 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=149, hit 66% (99), bust 7% (10); long n=165, hit 57% (94), bust 12% (20).

#### 23 h pair

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 481 | 35% | 29% | 36% | +0.1 | +0.2 | +0.0 | +0.1 | 56 (27 / 18) | 0.233 |
| all days | 2025-26 | 104 | 25% | 19% | 56% | -0.1 | -0.0 | +0.0 | +0.0 | 12 (8 / 1) | 0.0391 |
| either says 3"+ | before 2025-26 | 114 | 60% | 40% | 0% | +0.9 | +1.4 | +1.6 | +2.3 | 22 (11 / 5) | 0.21 |
| either says 3"+ | 2025-26 | 11 thin | 64% | 36% | 0% | +0.4 | +0.2 | +1.1 | +2.4 | 3 (2 / 0) | 0.5 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

Said 6"+ on these paired days, all seasons: first24 n=33, hit 55% (18), bust 12% (4); long n=33, hit 52% (17), bust 24% (8).

#### together

| subset | span | site-days | first24 closer | long closer | tie | mean error first24 | mean error long | median abs error first24 | median abs error long | blocks (non-tied votes first24 / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2058 | 37% | 29% | 33% | -0.0 | +0.2 | +0.2 | +0.3 | 236 (111 / 71) | 0.00372 |
| all days | 2025-26 | 438 | 34% | 23% | 42% | -0.1 | +0.0 | +0.0 | +0.0 | 50 (27 / 10) | 0.00763 |
| either says 3"+ | before 2025-26 | 519 | 55% | 45% | 0% | +0.6 | +1.1 | +2.0 | +2.3 | 87 (46 / 30) | 0.0846 |
| either says 3"+ | 2025-26 | 71 | 70% | 30% | 0% | +0.4 | +1.0 | +1.7 | +2.7 | 15 (11 / 0) | 0.000977 |

- all days: reading: first24 closer (holds at both cells)
- either says 3"+: depends on the cell (rule's cell: reading: first24 closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05))

Said 6"+ on these paired days, all seasons: first24 n=182, hit 64% (117), bust 8% (14); long n=198, hit 56% (111), bust 14% (28).

### Atwater (Alta) (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 457 | 17% | 17% | 66% | -0.05 | -0.04 (within the step) | +0.06 | +0.07 | 150 (19 / 17) | 0.868 |
| all days | 2025-26 | 152 | 11% | 10% | 79% | -0.04 (within the step) | -0.03 (within the step) | +0.00 | +0.00 | 36 (7 / 3) | 0.344 |
| either says 0.10"+ | before 2025-26 | 193 | 35% | 37% | 27% | -0.08 | -0.04 (within the step) | +0.24 | +0.24 | 58 (16 / 17) | 1 |
| either says 0.10"+ | 2025-26 | 45 | 36% | 33% | 31% | -0.10 | -0.08 | +0.16 | +0.25 | 15 (6 / 3) | 0.508 |
| either says 0.50"+ | before 2025-26 | 100 | 41% | 40% | 19% | -0.01 (within the step) | +0.06 | +0.33 | +0.33 | 45 (15 / 13) | 0.851 |
| either says 0.50"+ | 2025-26 | 23 | 48% | 48% | 4% | -0.09 | -0.05 (within the step) | +0.37 | +0.31 | 11 (5 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Snowbird (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 18% | 13% | 69% | +0.01 (within the step) | +0.03 (within the step) | +0.04 | +0.03 | 247 (45 / 25) | 0.0225 |
| all days | 2025-26 | 152 | 11% | 13% | 76% | -0.01 (within the step) | -0.00 (within the step) | +0.00 | +0.00 | 33 (4 / 5) | 1 |
| either says 0.10"+ | before 2025-26 | 296 | 40% | 28% | 32% | +0.09 | +0.13 | +0.18 | +0.21 | 96 (39 / 25) | 0.103 |
| either says 0.10"+ | 2025-26 | 43 | 33% | 42% | 26% | +0.00 (within the step) | +0.02 (within the step) | +0.19 | +0.24 | 13 (4 / 5) | 1 |
| either says 0.50"+ | before 2025-26 | 158 | 47% | 33% | 20% | +0.21 | +0.27 | +0.29 | +0.38 | 67 (28 / 21) | 0.392 |
| either says 0.50"+ | 2025-26 | 25 | 36% | 48% | 16% | +0.05 (within the step) | +0.07 | +0.41 | +0.43 | 11 (4 / 5) | 1 |

- all days: description (2025-26: under 10 non-tied blocks)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Phillips Bench (Teton Pass) (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 15% | 12% | 73% | -0.00 (within the step) | +0.01 (within the step) | +0.05 | +0.05 | 256 (41 / 33) | 0.416 |
| all days | 2025-26 | 152 | 15% | 8% | 77% | +0.01 (within the step) | +0.01 (within the step) | +0.02 | +0.02 | 50 (13 / 6) | 0.167 |
| either says 0.10"+ | before 2025-26 | 299 | 33% | 26% | 40% | +0.03 (within the step) | +0.05 (within the step) | +0.12 | +0.13 | 100 (37 / 30) | 0.464 |
| either says 0.10"+ | 2025-26 | 57 | 40% | 18% | 42% | +0.06 | +0.05 (within the step) | +0.13 | +0.15 | 22 (13 / 5) | 0.0963 |
| either says 0.50"+ | before 2025-26 | 91 | 40% | 34% | 26% | +0.08 | +0.09 | +0.20 | +0.20 | 47 (19 / 16) | 0.736 |
| either says 0.50"+ | 2025-26 | 22 | 55% | 18% | 27% | +0.18 | +0.10 | +0.18 | +0.23 | 11 (6 / 2) | 0.289 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Grand Targhee (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 17% | 16% | 67% | +0.01 (within the step) | +0.02 (within the step) | +0.08 | +0.08 | 255 (42 / 32) | 0.295 |
| all days | 2025-26 | 94 | 12% | 14% | 74% | +0.01 (within the step) | +0.00 (within the step) | +0.02 | +0.03 | 35 (4 / 6) | 0.754 |
| either says 0.10"+ | before 2025-26 | 318 | 36% | 31% | 33% | +0.08 | +0.11 | +0.14 | +0.17 | 91 (41 / 30) | 0.235 |
| either says 0.10"+ | 2025-26 | 35 | 29% | 37% | 34% | +0.06 | +0.04 (within the step) | +0.17 | +0.15 | 15 (4 / 7) | 0.549 |
| either says 0.50"+ | before 2025-26 | 116 | 38% | 39% | 23% | +0.19 | +0.23 | +0.26 | +0.25 | 58 (22 / 23) | 1 |
| either says 0.50"+ | 2025-26 | 15 thin | 33% | 33% | 33% | +0.17 | +0.07 | +0.27 | +0.24 | 7 (3 / 3) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Tower (Buffalo Pass) (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 18% | 16% | 66% | -0.04 (within the step) | -0.02 (within the step) | +0.08 | +0.10 | 231 (40 / 32) | 0.41 |
| all days | 2025-26 | 152 | 14% | 13% | 72% | -0.02 (within the step) | -0.02 (within the step) | +0.05 | +0.07 | 57 (9 / 10) | 1 |
| either says 0.10"+ | before 2025-26 | 322 | 35% | 32% | 34% | -0.01 (within the step) | +0.02 (within the step) | +0.16 | +0.19 | 87 (35 / 29) | 0.532 |
| either says 0.10"+ | 2025-26 | 53 | 38% | 34% | 28% | +0.01 (within the step) | +0.03 (within the step) | +0.17 | +0.18 | 22 (8 / 10) | 0.815 |
| either says 0.50"+ | before 2025-26 | 137 | 42% | 38% | 20% | +0.07 | +0.12 | +0.24 | +0.29 | 59 (23 / 24) | 1 |
| either says 0.50"+ | 2025-26 | 23 | 43% | 39% | 17% | +0.12 | +0.10 | +0.34 | +0.30 | 13 (5 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Berthoud Summit (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 18% | 11% | 71% | -0.03 (within the step) | -0.02 (within the step) | +0.07 | +0.07 | 249 (49 / 25) | 0.00708 |
| all days | 2025-26 | 152 | 12% | 4% | 84% | -0.02 (within the step) | -0.01 (within the step) | +0.03 | +0.02 | 67 (12 / 3) | 0.0352 |
| either says 0.10"+ | before 2025-26 | 277 | 38% | 23% | 39% | +0.02 (within the step) | +0.04 (within the step) | +0.11 | +0.14 | 93 (43 / 19) | 0.00316 |
| either says 0.10"+ | 2025-26 | 44 | 34% | 7% | 59% | +0.02 (within the step) | +0.02 (within the step) | +0.08 | +0.09 | 23 (11 / 1) | 0.00635 |
| either says 0.50"+ | before 2025-26 | 48 | 56% | 25% | 19% | +0.07 | +0.13 | +0.17 | +0.25 | 29 (18 / 6) | 0.0227 |
| either says 0.50"+ | 2025-26 | 8 thin | 88% | 12% | 0% | +0.04 (within the step) | +0.07 | +0.22 | +0.43 | 8 (7 / 1) | 0.0703 |

- all days: reading: short closer
- either says 0.10"+: reading: short closer
- either says 0.50"+: description (2025-26: under 10 non-tied blocks)

### Grizzly Peak (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 12% | 13% | 75% | +0.01 (within the step) | +0.02 (within the step) | +0.05 | +0.05 | 318 (40 / 39) | 1 |
| all days | 2025-26 | 152 | 9% | 9% | 82% | +0.01 (within the step) | +0.00 (within the step) | +0.02 | +0.03 | 74 (8 / 7) | 1 |
| either says 0.10"+ | before 2025-26 | 261 | 30% | 31% | 39% | +0.09 | +0.10 | +0.13 | +0.13 | 109 (37 / 38) | 1 |
| either says 0.10"+ | 2025-26 | 39 | 36% | 28% | 36% | +0.10 | +0.07 | +0.14 | +0.12 | 24 (8 / 5) | 0.581 |
| either says 0.50"+ | before 2025-26 | 47 | 34% | 43% | 23% | +0.18 | +0.23 | +0.28 | +0.22 | 34 (11 / 15) | 0.557 |
| either says 0.50"+ | 2025-26 | 7 thin | 43% | 57% | 0% | +0.27 | +0.18 | +0.34 | +0.22 | 7 (3 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Loveland Basin (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 13% | 11% | 76% | +0.02 (within the step) | +0.03 (within the step) | +0.05 | +0.05 | 291 (42 / 34) | 0.422 |
| all days | 2025-26 | 152 | 12% | 9% | 78% | +0.02 (within the step) | +0.01 (within the step) | +0.02 | +0.01 | 61 (11 / 8) | 0.648 |
| either says 0.10"+ | before 2025-26 | 272 | 33% | 26% | 41% | +0.11 | +0.13 | +0.13 | +0.14 | 105 (40 / 31) | 0.342 |
| either says 0.10"+ | 2025-26 | 44 | 41% | 27% | 32% | +0.10 | +0.09 | +0.13 | +0.14 | 24 (12 / 8) | 0.503 |
| either says 0.50"+ | before 2025-26 | 48 | 46% | 35% | 19% | +0.24 | +0.33 | +0.27 | +0.31 | 33 (14 / 11) | 0.69 |
| either says 0.50"+ | 2025-26 | 7 thin | 57% | 29% | 14% | +0.32 | +0.32 | +0.26 | +0.33 | 6 (3 / 1) | 0.625 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Copper Mountain (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 13% | 11% | 76% | +0.02 (within the step) | +0.02 (within the step) | +0.04 | +0.04 | 290 (47 / 32) | 0.115 |
| all days | 2025-26 | 152 | 11% | 4% | 85% | +0.02 (within the step) | +0.01 (within the step) | +0.01 | +0.01 | 77 (11 / 3) | 0.0574 |
| either says 0.10"+ | before 2025-26 | 259 | 35% | 29% | 37% | +0.09 | +0.11 | +0.12 | +0.14 | 109 (44 / 30) | 0.13 |
| either says 0.10"+ | 2025-26 | 37 | 46% | 16% | 38% | +0.10 | +0.10 | +0.14 | +0.12 | 23 (11 / 3) | 0.0574 |
| either says 0.50"+ | before 2025-26 | 37 | 49% | 41% | 11% | +0.22 | +0.26 | +0.26 | +0.30 | 25 (11 / 11) | 1 |
| either says 0.50"+ | 2025-26 | 9 thin | 44% | 44% | 11% | +0.28 | +0.22 | +0.39 | +0.23 | 8 (3 / 3) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Castle Peak (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 152 | 13% | 12% | 75% | -0.02 (within the step) | -0.02 (within the step) | +0.02 | +0.02 | 57 (6 / 7) | 1 |
| all days | 2025-26 | 152 | 11% | 6% | 84% | -0.01 (within the step) | -0.01 (within the step) | +0.00 | +0.00 | 53 (11 / 7) | 0.481 |
| either says 0.10"+ | before 2025-26 | 51 | 31% | 33% | 35% | -0.01 (within the step) | +0.01 (within the step) | +0.13 | +0.15 | 22 (5 / 9) | 0.424 |
| either says 0.10"+ | 2025-26 | 39 | 41% | 21% | 38% | -0.01 (within the step) | +0.02 (within the step) | +0.10 | +0.13 | 21 (12 / 7) | 0.359 |
| either says 0.50"+ | before 2025-26 | 9 thin | 22% | 44% | 33% | +0.14 | +0.14 | +0.17 | +0.34 | 8 (2 / 4) | 0.688 |
| either says 0.50"+ | 2025-26 | 17 thin | 65% | 12% | 24% | +0.02 (within the step) | +0.09 | +0.11 | +0.29 | 13 (9 / 1) | 0.0215 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Independence Pass (SNOTEL) (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 17% | 11% | 72% | +0.03 (within the step) | +0.04 (within the step) | +0.04 | +0.05 | 290 (56 / 33) | 0.0192 |
| all days | 2025-26 | 152 | 9% | 6% | 85% | +0.02 (within the step) | +0.03 (within the step) | +0.01 | +0.01 | 73 (7 / 5) | 0.774 |
| either says 0.10"+ | before 2025-26 | 267 | 43% | 25% | 31% | +0.13 | +0.15 | +0.14 | +0.17 | 106 (53 / 25) | 0.00203 |
| either says 0.10"+ | 2025-26 | 34 | 35% | 26% | 38% | +0.17 | +0.18 | +0.13 | +0.16 | 20 (6 / 5) | 1 |
| either says 0.50"+ | before 2025-26 | 66 | 58% | 33% | 9% | +0.26 | +0.32 | +0.29 | +0.34 | 41 (24 / 12) | 0.0652 |
| either says 0.50"+ | 2025-26 | 7 thin | 57% | 29% | 14% | +0.45 | +0.52 | +0.51 | +0.54 | 6 (3 / 1) | 0.625 |

- all days: reading: short closer
- either says 0.10"+: reading: short closer
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

### Alta-Collins (stake) water (water, the weaker test)

| subset | span | site-days | short closer | long closer | tie | mean error short | mean error long | median abs error short | median abs error long | blocks (non-tied votes short / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 33% | 27% | 40% | -0.07 | -0.06 | +0.02 | +0.02 | 229 (93 / 59) | 0.00723 |
| all days | 2025-26 | 152 | 24% | 21% | 55% | -0.05 | -0.03 | +0.00 | +0.00 | 38 (19 / 11) | 0.2 |
| either says 0.10"+ | before 2025-26 | 294 | 52% | 48% | 0% | -0.13 | -0.11 | +0.19 | +0.22 | 100 (46 / 37) | 0.38 |
| either says 0.10"+ | 2025-26 | 44 | 55% | 45% | 0% | -0.13 | -0.08 | +0.14 | +0.18 | 18 (11 / 6) | 0.332 |
| either says 0.50"+ | before 2025-26 | 137 | 58% | 42% | 0% | -0.13 | -0.11 | +0.31 | +0.36 | 64 (30 / 22) | 0.332 |
| either says 0.50"+ | 2025-26 | 21 | 48% | 52% | 0% | -0.24 | -0.15 | +0.31 | +0.41 | 11 (5 / 5) | 1 |

- all days: reading: short closer
- either says 0.10"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 0.50"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

## Night-before (eve) against the same hours of earlier runs, snow

Eve: the 18z run of the day before the report morning, from its start (18Z) to the report (f00-f18 in standard time, f00-f17 in daylight time and at Collins). Each partner is the same valid hours of an earlier run: first24's (12z, 6 h older), short's (00z, 18 h older), long's (12z two days before, 30 h older). The report covers 24 h; its first 6 h (7 in daylight time and at Collins) are in neither forecast. **Scored only on quiet mornings**: short's run over all of those hours, and first24's run over the six from its 12Z start (it has no seventh hour at an 11Z end), both forecast under 0.5" of snow (chosen from forecasts at the rule's cell, never from what fell; the nearest cell and the pools use the same mornings); snow in them anyway still favours the larger forecast. On all mornings the same pairs are a description. The block test is (e)'s: the report clock stated, the same at both cells, a pooled comparison 20 distinct dates in each span. Meeting it is still a description here: `ROADMAP.md` §3's season-by-season check has not been run on these pairs. No binned table: an 18 h forecast against a 24 h report would read as a low bias. `research/PLAN.md` section 6, "Night-before window".

### Alta-Collins (stake) snow (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 22% | 19% | 59% | -0.6 | -0.6 | +0.0 | +0.0 | 247 (91 / 85) | 0.706 |
| all days | 2025-26 | 131 | 19% | 12% | 69% | -0.1 | -0.0 | +0.0 | +0.0 | 40 (17 / 13) | 0.585 |
| either says 3"+ | before 2025-26 | 70 | 59% | 41% | 0% | -1.4 | -1.3 | +2.8 | +4.0 | 66 (38 / 28) | 0.268 |
| either says 3"+ | 2025-26 | 10 thin | 50% | 50% | 0% | -0.2 | +0.7 | +1.2 | +1.3 | 10 (5 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 27% | 27% | 46% | -1.7 | -1.5 | +0.2 | +0.3 | 225 (69 / 70) | 1 |
| all days | 2025-26 | 152 | 18% | 22% | 60% | -1.1 | -0.8 | +0.0 | +0.0 | 41 (14 / 19) | 0.487 |
| either says 3"+ | before 2025-26 | 162 | 48% | 52% | 0% | -3.7 | -3.2 | +4.3 | +4.2 | 70 (28 / 28) | 1 |
| either says 3"+ | 2025-26 | 20 | 25% | 75% | 0% | -4.3 | -2.7 | +3.2 | +1.7 | 13 (2 / 10) | 0.0386 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=896, mean -0.2", median absolute 0.0".

### Alta-Collins (stake) snow (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 23% | 21% | 56% | -0.6 | -0.4 | +0.0 | +0.0 | 246 (91 / 84) | 0.65 |
| all days | 2025-26 | 131 | 24% | 10% | 66% | -0.1 | +0.1 | +0.0 | +0.0 | 37 (18 / 8) | 0.0755 |
| either says 3"+ | before 2025-26 | 78 | 56% | 44% | 0% | -1.7 | -0.7 | +2.8 | +3.0 | 73 (39 / 30) | 0.336 |
| either says 3"+ | 2025-26 | 11 thin | 55% | 45% | 0% | -0.6 | +0.9 | +1.6 | +1.9 | 11 (6 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 27% | 30% | 44% | -1.7 | -1.4 | +0.3 | +0.2 | 223 (66 / 74) | 0.554 |
| all days | 2025-26 | 152 | 26% | 16% | 59% | -1.1 | -0.6 | +0.0 | +0.0 | 37 (18 / 10) | 0.185 |
| either says 3"+ | before 2025-26 | 178 | 52% | 48% | 0% | -3.8 | -2.7 | +4.2 | +4.0 | 76 (31 / 24) | 0.419 |
| either says 3"+ | 2025-26 | 21 | 48% | 52% | 0% | -3.7 | -1.1 | +2.8 | +4.0 | 13 (6 / 6) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=895, mean -0.3", median absolute 0.0".

### Alta-Collins (stake) snow (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 23% | 20% | 56% | -0.6 | -0.4 | +0.0 | +0.0 | 242 (96 / 81) | 0.293 |
| all days | 2025-26 | 131 | 23% | 11% | 66% | -0.1 | +0.1 | +0.0 | +0.0 | 41 (20 / 9) | 0.0614 |
| either says 3"+ | before 2025-26 | 83 | 54% | 46% | 0% | -1.8 | -0.9 | +2.9 | +3.4 | 78 (42 / 36) | 0.572 |
| either says 3"+ | 2025-26 | 13 thin | 69% | 31% | 0% | -0.6 | +1.5 | +1.1 | +2.8 | 12 (8 / 3) | 0.227 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 28% | 28% | 43% | -1.7 | -1.4 | +0.3 | +0.3 | 215 (74 / 68) | 0.675 |
| all days | 2025-26 | 152 | 24% | 17% | 59% | -1.1 | -0.6 | +0.0 | +0.0 | 42 (18 / 12) | 0.362 |
| either says 3"+ | before 2025-26 | 186 | 51% | 49% | 0% | -3.8 | -2.8 | +4.2 | +4.1 | 76 (33 / 30) | 0.801 |
| either says 3"+ | 2025-26 | 25 | 52% | 48% | 0% | -4.0 | -1.3 | +2.8 | +2.9 | 14 (5 / 5) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=895, mean -0.3", median absolute 0.0".

### Alta-Collins (stake) snow (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 20% | 19% | 61% | -0.7 | -0.7 | +0.0 | +0.0 | 250 (85 / 85) | 1 |
| all days | 2025-26 | 131 | 16% | 12% | 72% | -0.2 | -0.1 | +0.0 | +0.0 | 40 (15 / 13) | 0.851 |
| either says 3"+ | before 2025-26 | 66 | 55% | 45% | 0% | -2.0 | -2.0 | +2.9 | +3.4 | 63 (34 / 28) | 0.526 |
| either says 3"+ | 2025-26 | 9 thin | 56% | 44% | 0% | -0.9 | +0.2 | +2.9 | +1.2 | 9 (5 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 743 | 26% | 27% | 48% | -1.8 | -1.7 | +0.2 | +0.2 | 229 (65 / 67) | 0.931 |
| all days | 2025-26 | 152 | 14% | 22% | 64% | -1.1 | -0.9 | +0.0 | +0.0 | 41 (11 / 19) | 0.2 |
| either says 3"+ | before 2025-26 | 152 | 47% | 53% | 0% | -4.2 | -3.7 | +4.2 | +3.7 | 70 (29 / 28) | 1 |
| either says 3"+ | 2025-26 | 19 thin | 26% | 68% | 5% | -4.9 | -3.3 | +4.0 | +1.9 | 12 (2 / 8) | 0.109 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=896, mean -0.2", median absolute 0.0".

### Alta-Collins (stake) snow (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 22% | 20% | 57% | -0.7 | -0.5 | +0.0 | +0.0 | 251 (95 / 86) | 0.552 |
| all days | 2025-26 | 131 | 25% | 9% | 66% | -0.2 | -0.0 | +0.0 | +0.0 | 37 (19 / 8) | 0.0522 |
| either says 3"+ | before 2025-26 | 75 | 57% | 43% | 0% | -2.1 | -1.1 | +2.8 | +3.0 | 71 (39 / 30) | 0.336 |
| either says 3"+ | 2025-26 | 10 thin | 50% | 50% | 0% | -1.3 | -0.1 | +3.1 | +1.8 | 10 (5 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 26% | 30% | 44% | -1.8 | -1.5 | +0.2 | +0.3 | 229 (64 / 72) | 0.549 |
| all days | 2025-26 | 152 | 25% | 16% | 59% | -1.1 | -0.7 | +0.0 | +0.0 | 37 (18 / 9) | 0.122 |
| either says 3"+ | before 2025-26 | 172 | 50% | 50% | 0% | -4.3 | -3.1 | +4.3 | +3.8 | 77 (30 / 29) | 1 |
| either says 3"+ | 2025-26 | 20 | 40% | 60% | 0% | -4.2 | -1.8 | +3.5 | +4.3 | 12 (4 / 6) | 0.754 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=895, mean -0.3", median absolute 0.0".

### Alta-Collins (stake) snow (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 562 | 23% | 19% | 57% | -0.7 | -0.5 | +0.0 | +0.0 | 247 (97 / 76) | 0.128 |
| all days | 2025-26 | 131 | 21% | 13% | 66% | -0.2 | +0.0 | +0.0 | +0.0 | 39 (16 / 10) | 0.327 |
| either says 3"+ | before 2025-26 | 77 | 53% | 47% | 0% | -2.3 | -1.3 | +3.0 | +3.1 | 72 (37 / 32) | 0.63 |
| either says 3"+ | 2025-26 | 13 thin | 69% | 31% | 0% | -1.0 | +0.7 | +1.4 | +1.9 | 12 (8 / 3) | 0.227 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 742 | 29% | 27% | 44% | -1.8 | -1.5 | +0.2 | +0.3 | 223 (75 / 62) | 0.305 |
| all days | 2025-26 | 152 | 22% | 20% | 59% | -1.1 | -0.7 | +0.0 | +0.0 | 40 (16 / 13) | 0.711 |
| either says 3"+ | before 2025-26 | 172 | 53% | 47% | 0% | -4.2 | -3.3 | +4.3 | +4.1 | 78 (37 / 28) | 0.321 |
| either says 3"+ | 2025-26 | 25 | 48% | 52% | 0% | -4.3 | -2.0 | +3.4 | +2.2 | 14 (5 / 6) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=895, mean -0.3", median absolute 0.0".

### Snowbird (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 546 | 24% | 18% | 58% | -0.2 | -0.2 | +0.0 | +0.0 | 233 (87 / 73) | 0.304 |
| all days | 2025-26 | 113 | 19% | 10% | 71% | -0.1 | +0.1 | +0.0 | +0.0 | 33 (16 / 7) | 0.0931 |
| either says 3"+ | before 2025-26 | 83 | 55% | 45% | 0% | +0.1 | +0.1 | +3.1 | +3.1 | 77 (42 / 32) | 0.295 |
| either says 3"+ | 2025-26 | 10 thin | 50% | 50% | 0% | +0.1 | +1.0 | +1.4 | +1.3 | 10 (5 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 713 | 30% | 25% | 45% | -1.1 | -0.9 | +0.0 | +0.0 | 209 (72 / 58) | 0.254 |
| all days | 2025-26 | 133 | 20% | 19% | 62% | -1.0 | -0.7 | +0.0 | +0.0 | 34 (13 / 12) | 1 |
| either says 3"+ | before 2025-26 | 176 | 49% | 50% | 1% | -2.1 | -1.5 | +3.9 | +3.7 | 77 (34 / 29) | 0.615 |
| either says 3"+ | 2025-26 | 19 thin | 32% | 68% | 0% | -3.8 | -2.0 | +1.9 | +2.8 | 12 (4 / 7) | 0.549 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.0".

### Snowbird (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 546 | 24% | 21% | 55% | -0.2 | -0.1 | +0.0 | +0.0 | 232 (87 / 75) | 0.388 |
| all days | 2025-26 | 113 | 21% | 10% | 69% | -0.1 | +0.2 | +0.0 | +0.0 | 31 (16 / 6) | 0.0525 |
| either says 3"+ | before 2025-26 | 94 | 48% | 52% | 0% | -0.2 | +0.6 | +3.0 | +3.0 | 84 (38 / 40) | 0.91 |
| either says 3"+ | 2025-26 | 12 thin | 58% | 42% | 0% | -0.3 | +1.3 | +1.4 | +3.3 | 12 (7 / 5) | 0.774 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 712 | 29% | 28% | 43% | -1.1 | -0.8 | +0.0 | +0.1 | 211 (75 / 56) | 0.115 |
| all days | 2025-26 | 133 | 23% | 15% | 62% | -1.0 | -0.5 | +0.0 | +0.0 | 32 (14 / 7) | 0.189 |
| either says 3"+ | before 2025-26 | 189 | 48% | 52% | 0% | -2.2 | -1.2 | +3.9 | +3.6 | 81 (31 / 31) | 1 |
| either says 3"+ | 2025-26 | 23 | 52% | 48% | 0% | -3.6 | -0.9 | +1.9 | +4.2 | 14 (7 / 4) | 0.549 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.0".

### Snowbird (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 546 | 26% | 20% | 54% | -0.2 | -0.1 | +0.0 | +0.0 | 232 (99 / 69) | 0.025 |
| all days | 2025-26 | 113 | 19% | 12% | 69% | -0.1 | +0.3 | +0.0 | +0.0 | 33 (14 / 8) | 0.286 |
| either says 3"+ | before 2025-26 | 91 | 55% | 45% | 0% | -0.1 | +0.5 | +3.1 | +3.3 | 82 (44 / 34) | 0.308 |
| either says 3"+ | 2025-26 | 13 thin | 62% | 38% | 0% | -0.2 | +2.1 | +1.1 | +3.2 | 12 (7 / 4) | 0.549 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 712 | 32% | 26% | 42% | -1.1 | -0.7 | +0.0 | +0.1 | 205 (81 / 51) | 0.0113 |
| all days | 2025-26 | 133 | 21% | 19% | 60% | -1.0 | -0.4 | +0.0 | +0.0 | 32 (9 / 9) | 1 |
| either says 3"+ | before 2025-26 | 192 | 56% | 44% | 0% | -2.1 | -1.1 | +3.9 | +4.0 | 78 (37 / 26) | 0.207 |
| either says 3"+ | 2025-26 | 24 | 46% | 54% | 0% | -3.5 | -0.3 | +1.8 | +3.9 | 14 (4 / 6) | 0.754 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.0".

### Jackson Hole (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 27% | 27% | 45% | -0.4 | -0.2 | +0.0 | +0.0 | 241 (90 / 85) | 0.762 |
| all days | 2025-26 | 109 | 19% | 25% | 56% | -0.2 | -0.2 | +0.0 | +0.0 | 49 (16 / 22) | 0.418 |
| either says 3"+ | before 2025-26 | 62 | 58% | 42% | 0% | -0.1 | +0.8 | +1.4 | +1.8 | 57 (31 / 22) | 0.272 |
| either says 3"+ | 2025-26 | 13 thin | 46% | 54% | 0% | +0.3 | +0.5 | +1.4 | +1.3 | 13 (6 / 7) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 682 | 31% | 37% | 33% | -1.3 | -1.0 | +0.4 | +0.4 | 222 (71 / 87) | 0.233 |
| all days | 2025-26 | 140 | 22% | 33% | 45% | -0.6 | -0.4 | +0.0 | +0.0 | 39 (9 / 19) | 0.0872 |
| either says 3"+ | before 2025-26 | 171 | 45% | 55% | 0% | -2.2 | -1.3 | +2.8 | +2.5 | 74 (30 / 35) | 0.62 |
| either says 3"+ | 2025-26 | 31 | 45% | 55% | 0% | -0.5 | +0.2 | +2.1 | +2.1 | 13 (3 / 7) | 0.344 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.1".

### Jackson Hole (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 30% | 27% | 43% | -0.4 | -0.1 | +0.0 | +0.0 | 242 (100 / 83) | 0.237 |
| all days | 2025-26 | 109 | 24% | 19% | 57% | -0.2 | -0.1 | +0.0 | +0.0 | 50 (21 / 17) | 0.627 |
| either says 3"+ | before 2025-26 | 67 | 57% | 43% | 0% | -0.6 | +0.8 | +1.7 | +2.1 | 62 (35 / 26) | 0.306 |
| either says 3"+ | 2025-26 | 16 thin | 69% | 31% | 0% | -0.2 | +0.7 | +1.7 | +2.2 | 15 (10 / 4) | 0.18 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 33% | 37% | 31% | -1.3 | -0.8 | +0.4 | +0.5 | 222 (84 / 82) | 0.938 |
| all days | 2025-26 | 140 | 27% | 28% | 45% | -0.6 | -0.2 | +0.0 | +0.1 | 40 (12 / 15) | 0.701 |
| either says 3"+ | before 2025-26 | 185 | 45% | 55% | 0% | -2.4 | -1.0 | +2.8 | +2.8 | 69 (28 / 32) | 0.699 |
| either says 3"+ | 2025-26 | 38 | 58% | 42% | 0% | -0.9 | +0.3 | +2.1 | +2.1 | 16 (9 / 6) | 0.607 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.1".

### Jackson Hole (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 35% | 23% | 41% | -0.4 | -0.1 | +0.0 | +0.0 | 239 (107 / 70) | 0.00665 |
| all days | 2025-26 | 109 | 28% | 18% | 53% | -0.2 | -0.0 | +0.0 | +0.0 | 50 (24 / 16) | 0.268 |
| either says 3"+ | before 2025-26 | 74 | 66% | 34% | 0% | -0.6 | +1.0 | +1.4 | +2.5 | 65 (42 / 20) | 0.00715 |
| either says 3"+ | 2025-26 | 19 thin | 58% | 42% | 0% | -0.3 | +0.9 | +1.4 | +1.9 | 18 (11 / 7) | 0.481 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 37% | 33% | 30% | -1.3 | -0.8 | +0.4 | +0.5 | 218 (91 / 71) | 0.135 |
| all days | 2025-26 | 140 | 30% | 27% | 43% | -0.6 | -0.3 | +0.0 | +0.2 | 40 (16 / 10) | 0.327 |
| either says 3"+ | before 2025-26 | 188 | 53% | 47% | 0% | -2.3 | -0.9 | +2.7 | +3.2 | 71 (38 / 26) | 0.169 |
| either says 3"+ | 2025-26 | 41 | 54% | 44% | 2% | -0.9 | -0.0 | +2.1 | +2.0 | 16 (10 / 2) | 0.0386 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.2".

### Jackson Hole (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 27% | 26% | 47% | -0.5 | -0.3 | +0.0 | +0.0 | 241 (92 / 86) | 0.708 |
| all days | 2025-26 | 109 | 18% | 25% | 57% | -0.3 | -0.3 | +0.0 | +0.0 | 49 (14 / 22) | 0.243 |
| either says 3"+ | before 2025-26 | 55 | 49% | 51% | 0% | -0.7 | +0.2 | +1.4 | +1.9 | 53 (26 / 26) | 1 |
| either says 3"+ | 2025-26 | 13 thin | 31% | 69% | 0% | -0.3 | -0.1 | +1.3 | +1.1 | 12 (3 / 8) | 0.227 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 682 | 30% | 36% | 34% | -1.4 | -1.2 | +0.4 | +0.4 | 224 (76 / 84) | 0.58 |
| all days | 2025-26 | 140 | 21% | 33% | 46% | -0.8 | -0.6 | +0.0 | +0.0 | 40 (9 / 19) | 0.0872 |
| either says 3"+ | before 2025-26 | 160 | 41% | 59% | 0% | -2.9 | -2.0 | +2.8 | +2.5 | 71 (26 / 38) | 0.169 |
| either says 3"+ | 2025-26 | 29 | 38% | 62% | 0% | -1.2 | -0.6 | +1.9 | +1.5 | 13 (3 / 8) | 0.227 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.1".

### Jackson Hole (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 31% | 25% | 43% | -0.5 | -0.2 | +0.0 | +0.0 | 242 (100 / 76) | 0.0827 |
| all days | 2025-26 | 109 | 25% | 18% | 57% | -0.3 | -0.1 | +0.0 | +0.0 | 49 (22 / 16) | 0.418 |
| either says 3"+ | before 2025-26 | 59 | 58% | 42% | 0% | -0.9 | +0.4 | +1.6 | +2.0 | 57 (32 / 23) | 0.281 |
| either says 3"+ | 2025-26 | 16 thin | 62% | 38% | 0% | -0.6 | +0.3 | +1.4 | +1.7 | 15 (9 / 5) | 0.424 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 33% | 36% | 31% | -1.4 | -1.0 | +0.4 | +0.6 | 224 (81 / 79) | 0.937 |
| all days | 2025-26 | 140 | 27% | 28% | 45% | -0.8 | -0.4 | +0.0 | +0.0 | 40 (14 / 14) | 1 |
| either says 3"+ | before 2025-26 | 169 | 43% | 57% | 0% | -3.0 | -1.5 | +3.0 | +2.8 | 68 (22 / 34) | 0.141 |
| either says 3"+ | 2025-26 | 36 | 53% | 47% | 0% | -1.5 | -0.3 | +1.9 | +1.6 | 14 (7 / 6) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.1".

### Jackson Hole (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 34% | 24% | 43% | -0.5 | -0.1 | +0.0 | +0.0 | 240 (106 / 72) | 0.0132 |
| all days | 2025-26 | 109 | 28% | 19% | 53% | -0.3 | -0.1 | +0.0 | +0.0 | 50 (22 / 17) | 0.522 |
| either says 3"+ | before 2025-26 | 70 | 69% | 31% | 0% | -0.9 | +0.8 | +1.4 | +2.8 | 61 (40 / 17) | 0.0032 |
| either says 3"+ | 2025-26 | 19 thin | 53% | 47% | 0% | -0.7 | +0.6 | +1.3 | +2.0 | 18 (10 / 8) | 0.815 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 36% | 33% | 31% | -1.4 | -0.9 | +0.4 | +0.6 | 220 (93 / 70) | 0.0845 |
| all days | 2025-26 | 140 | 29% | 29% | 42% | -0.8 | -0.5 | +0.0 | +0.1 | 40 (13 / 11) | 0.839 |
| either says 3"+ | before 2025-26 | 176 | 53% | 47% | 0% | -2.9 | -1.5 | +2.6 | +3.1 | 71 (37 / 27) | 0.26 |
| either says 3"+ | 2025-26 | 37 | 51% | 49% | 0% | -1.4 | -0.5 | +1.9 | +2.0 | 15 (7 / 3) | 0.344 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.2".

### Grand Targhee (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 430 | 24% | 27% | 48% | -0.5 | -0.4 | +0.0 | +0.0 | 233 (75 / 87) | 0.388 |
| all days | 2025-26 | 112 | 23% | 18% | 59% | -0.1 | -0.1 | +0.0 | +0.0 | 48 (19 / 17) | 0.868 |
| either says 3"+ | before 2025-26 | 50 | 54% | 46% | 0% | -0.6 | -0.2 | +2.3 | +2.3 | 48 (25 / 21) | 0.659 |
| either says 3"+ | 2025-26 | 8 thin | 62% | 38% | 0% | +0.9 | +1.6 | +1.3 | +1.9 | 8 (5 / 3) | 0.727 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 603 | 30% | 35% | 35% | -1.2 | -1.0 | +0.4 | +0.6 | 231 (70 / 85) | 0.261 |
| all days | 2025-26 | 145 | 27% | 26% | 47% | -0.5 | -0.4 | +0.0 | +0.0 | 43 (15 / 14) | 1 |
| either says 3"+ | before 2025-26 | 136 | 47% | 53% | 0% | -1.9 | -1.3 | +2.6 | +2.5 | 72 (31 / 37) | 0.545 |
| either says 3"+ | 2025-26 | 28 | 50% | 50% | 0% | -1.0 | -0.6 | +1.5 | +2.0 | 13 (6 / 6) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.0".

### Grand Targhee (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 430 | 29% | 28% | 43% | -0.5 | -0.3 | +0.0 | +0.0 | 233 (87 / 86) | 1 |
| all days | 2025-26 | 112 | 26% | 16% | 58% | -0.1 | -0.0 | +0.0 | +0.0 | 46 (22 / 14) | 0.243 |
| either says 3"+ | before 2025-26 | 57 | 54% | 46% | 0% | -0.7 | +0.0 | +2.3 | +2.8 | 54 (28 / 24) | 0.678 |
| either says 3"+ | 2025-26 | 9 thin | 56% | 44% | 0% | +0.5 | +0.9 | +1.3 | +2.1 | 9 (5 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 602 | 34% | 35% | 31% | -1.2 | -0.9 | +0.4 | +0.5 | 223 (83 / 78) | 0.753 |
| all days | 2025-26 | 145 | 31% | 23% | 46% | -0.5 | -0.2 | +0.0 | +0.0 | 43 (19 / 12) | 0.281 |
| either says 3"+ | before 2025-26 | 146 | 49% | 51% | 0% | -2.0 | -1.2 | +2.6 | +3.1 | 73 (31 / 31) | 1 |
| either says 3"+ | 2025-26 | 31 | 52% | 48% | 0% | -1.1 | -0.3 | +1.7 | +1.4 | 15 (7 / 5) | 0.774 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.3", median absolute 0.1".

### Grand Targhee (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 430 | 31% | 27% | 42% | -0.5 | -0.2 | +0.0 | +0.0 | 233 (95 / 83) | 0.41 |
| all days | 2025-26 | 112 | 30% | 18% | 52% | -0.1 | +0.1 | +0.0 | +0.0 | 52 (27 / 17) | 0.174 |
| either says 3"+ | before 2025-26 | 58 | 67% | 33% | 0% | -0.4 | +0.7 | +2.0 | +3.0 | 55 (37 / 17) | 0.00907 |
| either says 3"+ | 2025-26 | 12 thin | 58% | 42% | 0% | -0.1 | +0.9 | +1.9 | +2.1 | 11 (6 / 4) | 0.754 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 602 | 37% | 33% | 30% | -1.2 | -0.8 | +0.4 | +0.6 | 220 (88 / 74) | 0.307 |
| all days | 2025-26 | 145 | 34% | 26% | 41% | -0.5 | -0.4 | +0.0 | +0.0 | 46 (21 / 15) | 0.405 |
| either says 3"+ | before 2025-26 | 150 | 62% | 38% | 0% | -2.0 | -0.9 | +2.5 | +3.2 | 72 (42 / 25) | 0.0498 |
| either says 3"+ | 2025-26 | 32 | 50% | 50% | 0% | -1.2 | -1.1 | +1.8 | +2.3 | 16 (7 / 5) | 0.774 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.2".

### Grand Targhee (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 430 | 23% | 27% | 50% | -0.6 | -0.5 | +0.0 | +0.0 | 233 (70 / 83) | 0.332 |
| all days | 2025-26 | 112 | 21% | 17% | 62% | -0.2 | -0.2 | +0.0 | +0.0 | 45 (17 / 16) | 1 |
| either says 3"+ | before 2025-26 | 43 | 49% | 51% | 0% | -0.8 | -0.6 | +2.1 | +1.9 | 42 (20 / 21) | 1 |
| either says 3"+ | 2025-26 | 7 thin | 43% | 57% | 0% | +0.4 | +0.9 | +1.7 | +0.8 | 7 (3 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 603 | 28% | 35% | 36% | -1.4 | -1.3 | +0.5 | +0.5 | 229 (62 / 84) | 0.0819 |
| all days | 2025-26 | 145 | 26% | 25% | 49% | -0.7 | -0.6 | +0.0 | +0.0 | 43 (15 / 13) | 0.851 |
| either says 3"+ | before 2025-26 | 119 | 43% | 57% | 0% | -2.5 | -2.1 | +2.9 | +3.0 | 67 (23 / 40) | 0.043 |
| either says 3"+ | 2025-26 | 22 | 45% | 55% | 0% | -1.9 | -1.4 | +2.0 | +1.9 | 10 (4 / 5) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Grand Targhee (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 430 | 27% | 27% | 46% | -0.6 | -0.4 | +0.0 | +0.0 | 230 (83 / 80) | 0.876 |
| all days | 2025-26 | 112 | 25% | 12% | 63% | -0.2 | -0.2 | +0.0 | +0.0 | 46 (21 / 9) | 0.0428 |
| either says 3"+ | before 2025-26 | 51 | 55% | 45% | 0% | -1.3 | -0.8 | +2.1 | +2.2 | 48 (25 / 21) | 0.659 |
| either says 3"+ | 2025-26 | 8 thin | 75% | 25% | 0% | -0.0 | +0.5 | +1.7 | +2.4 | 8 (6 / 2) | 0.289 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 602 | 32% | 34% | 33% | -1.4 | -1.2 | +0.5 | +0.5 | 220 (77 / 76) | 1 |
| all days | 2025-26 | 145 | 29% | 21% | 50% | -0.7 | -0.5 | +0.0 | +0.0 | 43 (17 / 9) | 0.169 |
| either says 3"+ | before 2025-26 | 128 | 50% | 50% | 0% | -2.5 | -2.0 | +2.8 | +2.9 | 68 (31 / 31) | 1 |
| either says 3"+ | 2025-26 | 27 | 52% | 48% | 0% | -2.0 | -1.3 | +2.3 | +2.2 | 13 (5 / 5) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Grand Targhee (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 430 | 30% | 27% | 44% | -0.6 | -0.4 | +0.0 | +0.0 | 234 (90 / 80) | 0.49 |
| all days | 2025-26 | 112 | 29% | 15% | 56% | -0.2 | -0.1 | +0.0 | +0.0 | 52 (26 / 14) | 0.0807 |
| either says 3"+ | before 2025-26 | 53 | 66% | 34% | 0% | -1.1 | -0.1 | +2.1 | +2.5 | 50 (33 / 16) | 0.0213 |
| either says 3"+ | 2025-26 | 9 thin | 67% | 33% | 0% | +0.2 | +1.3 | +1.8 | +2.6 | 9 (6 / 3) | 0.508 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 602 | 35% | 33% | 32% | -1.4 | -1.1 | +0.5 | +0.5 | 220 (82 / 71) | 0.419 |
| all days | 2025-26 | 145 | 34% | 22% | 44% | -0.7 | -0.6 | +0.0 | +0.0 | 47 (22 / 12) | 0.121 |
| either says 3"+ | before 2025-26 | 136 | 62% | 38% | 0% | -2.5 | -1.7 | +2.7 | +3.4 | 68 (42 / 20) | 0.00715 |
| either says 3"+ | 2025-26 | 25 | 56% | 44% | 0% | -1.6 | -1.7 | +1.8 | +2.8 | 13 (8 / 5) | 0.581 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.3", median absolute 0.1".

### Steamboat (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 533 | 25% | 26% | 49% | -0.0 | +0.0 | +0.0 | +0.0 | 246 (87 / 92) | 0.765 |
| all days | 2025-26 | 112 | 17% | 20% | 63% | -0.0 | -0.1 | +0.0 | +0.0 | 49 (14 / 15) | 1 |
| either says 3"+ | before 2025-26 | 89 | 52% | 48% | 0% | +1.1 | +1.5 | +1.4 | +2.0 | 75 (36 / 34) | 0.905 |
| either says 3"+ | 2025-26 | 7 thin | 29% | 71% | 0% | +2.0 | +1.2 | +2.8 | +1.2 | 7 (2 / 5) | 0.453 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 701 | 30% | 32% | 38% | -0.5 | -0.3 | +0.2 | +0.2 | 225 (65 / 80) | 0.245 |
| all days | 2025-26 | 137 | 25% | 23% | 52% | -0.3 | -0.1 | +0.0 | +0.0 | 46 (13 / 11) | 0.839 |
| either says 3"+ | before 2025-26 | 175 | 51% | 49% | 0% | -0.1 | +0.7 | +1.7 | +2.4 | 81 (33 / 35) | 0.904 |
| either says 3"+ | 2025-26 | 20 | 45% | 55% | 0% | -0.3 | +0.8 | +2.7 | +1.5 | 12 (4 / 7) | 0.549 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.0".

### Steamboat (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 533 | 27% | 25% | 48% | -0.0 | +0.2 | +0.0 | +0.0 | 247 (95 / 81) | 0.327 |
| all days | 2025-26 | 112 | 20% | 16% | 64% | -0.0 | -0.0 | +0.0 | +0.0 | 51 (18 / 13) | 0.473 |
| either says 3"+ | before 2025-26 | 95 | 56% | 44% | 0% | +0.8 | +1.8 | +1.4 | +2.3 | 79 (44 / 31) | 0.165 |
| either says 3"+ | 2025-26 | 8 thin | 50% | 50% | 0% | +2.0 | +1.3 | +2.5 | +0.5 | 8 (4 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 700 | 32% | 32% | 37% | -0.5 | -0.1 | +0.2 | +0.3 | 221 (68 / 71) | 0.865 |
| all days | 2025-26 | 137 | 27% | 20% | 53% | -0.3 | -0.2 | +0.0 | +0.0 | 50 (18 / 12) | 0.362 |
| either says 3"+ | before 2025-26 | 187 | 53% | 47% | 0% | -0.1 | +0.9 | +1.7 | +2.3 | 86 (41 / 39) | 0.911 |
| either says 3"+ | 2025-26 | 20 | 60% | 40% | 0% | +0.0 | +0.5 | +2.4 | +1.9 | 12 (7 / 5) | 0.774 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.3", median absolute 0.1".

### Steamboat (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 533 | 31% | 23% | 46% | -0.0 | +0.3 | +0.0 | +0.0 | 251 (113 / 71) | 0.00241 |
| all days | 2025-26 | 112 | 25% | 13% | 62% | -0.0 | +0.2 | +0.0 | +0.0 | 50 (23 / 9) | 0.0201 |
| either says 3"+ | before 2025-26 | 99 | 67% | 33% | 0% | +0.7 | +2.0 | +1.2 | +2.6 | 83 (54 / 24) | 0.000901 |
| either says 3"+ | 2025-26 | 11 thin | 64% | 36% | 0% | +1.1 | +3.3 | +1.5 | +3.2 | 11 (7 / 4) | 0.549 |

- all days: depends on the cell (rule's cell: block test met, eve closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: depends on the cell (rule's cell: block test met, eve closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 700 | 35% | 29% | 35% | -0.5 | -0.1 | +0.2 | +0.3 | 217 (83 / 58) | 0.0429 |
| all days | 2025-26 | 137 | 33% | 17% | 50% | -0.3 | +0.1 | +0.0 | +0.0 | 46 (21 / 8) | 0.0241 |
| either says 3"+ | before 2025-26 | 189 | 63% | 37% | 0% | -0.3 | +0.9 | +1.6 | +3.0 | 83 (51 / 21) | 0.000535 |
| either says 3"+ | 2025-26 | 24 | 62% | 38% | 0% | -0.3 | +1.7 | +2.3 | +4.2 | 14 (9 / 5) | 0.424 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.1".

### Steamboat (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 533 | 25% | 24% | 51% | -0.1 | -0.1 | +0.0 | +0.0 | 241 (89 / 84) | 0.761 |
| all days | 2025-26 | 112 | 15% | 20% | 65% | -0.1 | -0.2 | +0.0 | +0.0 | 47 (14 / 18) | 0.597 |
| either says 3"+ | before 2025-26 | 80 | 54% | 46% | 0% | +0.5 | +1.0 | +1.7 | +2.0 | 69 (36 / 30) | 0.539 |
| either says 3"+ | 2025-26 | 6 thin | 0% | 100% | 0% | +1.9 | +0.4 | +2.5 | +0.3 | 6 (0 / 6) | 0.0312 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 701 | 29% | 32% | 39% | -0.7 | -0.5 | +0.1 | +0.1 | 221 (67 / 79) | 0.363 |
| all days | 2025-26 | 137 | 23% | 23% | 53% | -0.4 | -0.3 | +0.0 | +0.0 | 44 (13 / 14) | 1 |
| either says 3"+ | before 2025-26 | 159 | 49% | 51% | 0% | -0.8 | +0.1 | +2.2 | +2.4 | 78 (33 / 33) | 1 |
| either says 3"+ | 2025-26 | 18 thin | 33% | 67% | 0% | -0.9 | -0.2 | +2.7 | +1.8 | 11 (2 / 7) | 0.18 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.0".

### Steamboat (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 533 | 26% | 24% | 50% | -0.1 | +0.0 | +0.0 | +0.0 | 245 (95 / 82) | 0.367 |
| all days | 2025-26 | 112 | 17% | 16% | 67% | -0.1 | -0.1 | +0.0 | +0.0 | 51 (15 / 14) | 1 |
| either says 3"+ | before 2025-26 | 84 | 57% | 43% | 0% | +0.3 | +1.3 | +1.8 | +2.1 | 71 (40 / 26) | 0.109 |
| either says 3"+ | 2025-26 | 6 thin | 33% | 67% | 0% | +1.9 | +0.4 | +2.5 | +0.7 | 6 (2 / 4) | 0.688 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 700 | 30% | 32% | 38% | -0.7 | -0.4 | +0.2 | +0.2 | 223 (67 / 76) | 0.504 |
| all days | 2025-26 | 137 | 26% | 19% | 55% | -0.4 | -0.3 | +0.0 | +0.0 | 48 (15 / 10) | 0.424 |
| either says 3"+ | before 2025-26 | 166 | 52% | 48% | 0% | -0.8 | +0.3 | +2.1 | +2.4 | 76 (34 / 32) | 0.902 |
| either says 3"+ | 2025-26 | 18 thin | 61% | 39% | 0% | -0.9 | -0.6 | +2.7 | +2.7 | 11 (6 / 3) | 0.508 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.3", median absolute 0.0".

### Steamboat (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 533 | 27% | 25% | 48% | -0.1 | +0.1 | +0.0 | +0.0 | 249 (103 / 82) | 0.141 |
| all days | 2025-26 | 112 | 25% | 12% | 62% | -0.1 | +0.1 | +0.0 | +0.0 | 50 (23 / 9) | 0.0201 |
| either says 3"+ | before 2025-26 | 87 | 61% | 39% | 0% | +0.3 | +1.6 | +1.7 | +2.8 | 76 (46 / 29) | 0.0639 |
| either says 3"+ | 2025-26 | 10 thin | 70% | 30% | 0% | +1.1 | +3.1 | +1.5 | +2.5 | 10 (7 / 3) | 0.344 |

- all days: depends on the cell (rule's cell: block test met, eve closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: depends on the cell (rule's cell: block test met, eve closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 700 | 32% | 31% | 37% | -0.7 | -0.3 | +0.2 | +0.2 | 219 (80 / 68) | 0.366 |
| all days | 2025-26 | 137 | 31% | 17% | 52% | -0.4 | -0.1 | +0.0 | +0.0 | 46 (21 / 8) | 0.0241 |
| either says 3"+ | before 2025-26 | 168 | 59% | 41% | 0% | -0.7 | +0.4 | +1.9 | +2.8 | 82 (43 / 28) | 0.0959 |
| either says 3"+ | 2025-26 | 23 | 61% | 39% | 0% | -0.9 | +0.9 | +2.2 | +3.1 | 14 (8 / 6) | 0.791 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.3", median absolute 0.1".

### Aspen Snowmass (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 551 | 27% | 22% | 51% | -0.2 | -0.1 | +0.0 | +0.0 | 256 (97 / 85) | 0.415 |
| all days | 2025-26 | 122 | 16% | 20% | 65% | -0.1 | -0.1 | +0.0 | +0.0 | 43 (14 / 17) | 0.72 |
| either says 3"+ | before 2025-26 | 57 | 56% | 44% | 0% | +0.6 | +1.2 | +1.7 | +2.4 | 51 (27 / 22) | 0.568 |
| either says 3"+ | 2025-26 | 7 thin | 43% | 57% | 0% | -1.3 | -0.6 | +1.6 | +3.0 | 7 (3 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 703 | 31% | 27% | 41% | -0.4 | -0.3 | +0.1 | +0.1 | 239 (82 / 74) | 0.575 |
| all days | 2025-26 | 140 | 19% | 24% | 58% | -0.4 | -0.2 | +0.0 | +0.0 | 42 (13 / 14) | 1 |
| either says 3"+ | before 2025-26 | 138 | 54% | 46% | 0% | +0.1 | +0.4 | +2.2 | +2.7 | 72 (35 / 30) | 0.62 |
| either says 3"+ | 2025-26 | 17 thin | 47% | 53% | 0% | -2.0 | -0.3 | +2.6 | +3.2 | 12 (6 / 5) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Aspen Snowmass (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 551 | 30% | 21% | 49% | -0.2 | -0.1 | +0.0 | +0.0 | 259 (115 / 77) | 0.00742 |
| all days | 2025-26 | 122 | 20% | 17% | 62% | -0.1 | +0.0 | +0.0 | +0.0 | 47 (20 / 16) | 0.618 |
| either says 3"+ | before 2025-26 | 70 | 59% | 41% | 0% | +0.2 | +1.0 | +1.9 | +2.3 | 61 (34 / 21) | 0.105 |
| either says 3"+ | 2025-26 | 11 thin | 55% | 45% | 0% | -1.2 | +0.1 | +1.5 | +2.1 | 11 (6 / 5) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 702 | 34% | 27% | 39% | -0.4 | -0.3 | +0.1 | +0.2 | 241 (103 / 67) | 0.00709 |
| all days | 2025-26 | 140 | 25% | 20% | 55% | -0.4 | -0.1 | +0.0 | +0.0 | 45 (17 / 15) | 0.86 |
| either says 3"+ | before 2025-26 | 150 | 55% | 45% | 0% | -0.0 | +0.6 | +2.2 | +2.4 | 74 (38 / 29) | 0.328 |
| either says 3"+ | 2025-26 | 22 | 55% | 45% | 0% | -1.8 | -0.1 | +2.4 | +2.1 | 13 (7 / 6) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Aspen Snowmass (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 551 | 30% | 22% | 48% | -0.2 | -0.0 | +0.0 | +0.0 | 258 (105 / 80) | 0.0774 |
| all days | 2025-26 | 122 | 25% | 16% | 59% | -0.1 | +0.1 | +0.0 | +0.0 | 46 (21 / 12) | 0.163 |
| either says 3"+ | before 2025-26 | 71 | 56% | 44% | 0% | +0.1 | +1.0 | +1.8 | +2.4 | 62 (33 / 28) | 0.609 |
| either says 3"+ | 2025-26 | 9 thin | 56% | 44% | 0% | -0.7 | +2.0 | +1.4 | +1.9 | 9 (5 / 4) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 702 | 34% | 27% | 38% | -0.4 | -0.2 | +0.1 | +0.2 | 235 (94 / 65) | 0.0261 |
| all days | 2025-26 | 140 | 30% | 18% | 52% | -0.4 | -0.1 | +0.0 | +0.0 | 45 (19 / 10) | 0.136 |
| either says 3"+ | before 2025-26 | 154 | 52% | 48% | 0% | -0.1 | +0.6 | +2.1 | +2.5 | 73 (38 / 30) | 0.396 |
| either says 3"+ | 2025-26 | 20 | 65% | 35% | 0% | -1.7 | +0.2 | +2.4 | +3.2 | 14 (9 / 5) | 0.424 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Winter Park (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 617 | 25% | 28% | 47% | -0.5 | -0.4 | +0.0 | +0.0 | 274 (82 / 104) | 0.123 |
| all days | 2025-26 | 133 | 21% | 21% | 58% | -0.5 | -0.4 | +0.0 | +0.0 | 52 (16 / 17) | 1 |
| either says 3"+ | before 2025-26 | 76 | 50% | 50% | 0% | -0.7 | -0.0 | +2.0 | +2.1 | 64 (28 / 34) | 0.526 |
| either says 3"+ | 2025-26 | 8 thin | 38% | 62% | 0% | -1.9 | -0.8 | +2.1 | +1.5 | 8 (3 / 5) | 0.727 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 735 | 26% | 33% | 40% | -0.8 | -0.7 | +0.1 | +0.2 | 261 (67 / 102) | 0.00872 |
| all days | 2025-26 | 151 | 21% | 26% | 52% | -0.6 | -0.6 | +0.0 | +0.0 | 52 (12 / 18) | 0.362 |
| either says 3"+ | before 2025-26 | 120 | 52% | 48% | 0% | -1.5 | -0.8 | +2.2 | +2.4 | 75 (31 / 33) | 0.901 |
| either says 3"+ | 2025-26 | 15 thin | 47% | 53% | 0% | -2.1 | -1.7 | +2.2 | +1.7 | 12 (6 / 5) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Winter Park (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 617 | 28% | 26% | 45% | -0.5 | -0.4 | +0.0 | +0.0 | 271 (101 / 88) | 0.383 |
| all days | 2025-26 | 133 | 26% | 17% | 58% | -0.5 | -0.2 | +0.0 | +0.0 | 53 (20 / 12) | 0.215 |
| either says 3"+ | before 2025-26 | 81 | 52% | 48% | 0% | -0.7 | +0.2 | +2.0 | +2.1 | 70 (33 / 31) | 0.901 |
| either says 3"+ | 2025-26 | 11 thin | 45% | 55% | 0% | -1.7 | +1.2 | +2.0 | +1.9 | 10 (4 / 6) | 0.754 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 734 | 30% | 32% | 38% | -0.8 | -0.6 | +0.1 | +0.2 | 251 (83 / 78) | 0.753 |
| all days | 2025-26 | 151 | 26% | 22% | 52% | -0.6 | -0.4 | +0.0 | +0.0 | 54 (16 / 15) | 1 |
| either says 3"+ | before 2025-26 | 130 | 48% | 52% | 0% | -1.4 | -0.6 | +2.1 | +2.1 | 75 (28 / 34) | 0.526 |
| either says 3"+ | 2025-26 | 18 thin | 44% | 56% | 0% | -2.0 | -0.4 | +2.2 | +2.1 | 13 (5 / 7) | 0.774 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Winter Park (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 617 | 31% | 25% | 44% | -0.5 | -0.3 | +0.0 | +0.0 | 276 (110 / 84) | 0.0724 |
| all days | 2025-26 | 133 | 29% | 17% | 55% | -0.5 | -0.3 | +0.0 | +0.0 | 52 (23 / 10) | 0.0351 |
| either says 3"+ | before 2025-26 | 79 | 59% | 41% | 0% | -0.8 | +0.2 | +2.0 | +2.6 | 64 (35 / 24) | 0.193 |
| either says 3"+ | 2025-26 | 11 thin | 73% | 27% | 0% | -1.5 | +0.0 | +0.7 | +1.8 | 9 (6 / 2) | 0.289 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 734 | 33% | 30% | 37% | -0.8 | -0.6 | +0.1 | +0.2 | 257 (99 / 81) | 0.205 |
| all days | 2025-26 | 151 | 30% | 20% | 50% | -0.6 | -0.5 | +0.0 | +0.0 | 52 (22 / 11) | 0.0801 |
| either says 3"+ | before 2025-26 | 125 | 59% | 41% | 0% | -1.6 | -0.7 | +2.1 | +2.9 | 73 (40 / 24) | 0.0599 |
| either says 3"+ | 2025-26 | 19 thin | 74% | 26% | 0% | -1.7 | -0.9 | +2.0 | +2.2 | 13 (9 / 2) | 0.0654 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Winter Park (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 617 | 23% | 27% | 50% | -0.7 | -0.6 | +0.0 | +0.0 | 276 (84 / 104) | 0.166 |
| all days | 2025-26 | 133 | 18% | 20% | 62% | -0.6 | -0.6 | +0.0 | +0.0 | 52 (14 / 16) | 0.856 |
| either says 3"+ | before 2025-26 | 48 | 54% | 46% | 0% | -1.0 | -0.5 | +1.3 | +1.6 | 46 (24 / 22) | 0.883 |
| either says 3"+ | 2025-26 | 5 thin | 40% | 60% | 0% | -3.3 | -3.2 | +3.2 | +2.9 | 5 (2 / 3) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 735 | 24% | 33% | 43% | -1.1 | -1.0 | +0.1 | +0.1 | 264 (65 / 103) | 0.00417 |
| all days | 2025-26 | 151 | 20% | 25% | 55% | -0.8 | -0.8 | +0.0 | +0.0 | 52 (13 / 16) | 0.711 |
| either says 3"+ | before 2025-26 | 81 | 51% | 49% | 0% | -2.2 | -1.6 | +2.1 | +2.1 | 57 (26 / 25) | 1 |
| either says 3"+ | 2025-26 | 10 thin | 50% | 50% | 0% | -3.3 | -3.5 | +3.1 | +2.9 | 8 (4 / 3) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Winter Park (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 617 | 27% | 24% | 49% | -0.7 | -0.6 | +0.0 | +0.0 | 272 (98 / 85) | 0.375 |
| all days | 2025-26 | 133 | 20% | 17% | 62% | -0.6 | -0.4 | +0.0 | +0.0 | 53 (17 / 14) | 0.72 |
| either says 3"+ | before 2025-26 | 53 | 58% | 42% | 0% | -1.2 | -0.4 | +1.5 | +2.2 | 50 (30 / 20) | 0.203 |
| either says 3"+ | 2025-26 | 9 thin | 44% | 56% | 0% | -2.3 | +0.4 | +2.5 | +2.8 | 8 (3 / 5) | 0.727 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 734 | 28% | 30% | 42% | -1.1 | -0.9 | +0.1 | +0.2 | 254 (79 / 78) | 1 |
| all days | 2025-26 | 151 | 22% | 22% | 56% | -0.8 | -0.6 | +0.0 | +0.0 | 54 (15 / 17) | 0.86 |
| either says 3"+ | before 2025-26 | 87 | 51% | 49% | 0% | -2.2 | -1.4 | +2.2 | +2.4 | 60 (28 / 27) | 1 |
| either says 3"+ | 2025-26 | 14 thin | 43% | 57% | 0% | -2.7 | -1.3 | +2.9 | +2.9 | 10 (4 / 6) | 0.754 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Winter Park (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 617 | 30% | 22% | 48% | -0.7 | -0.5 | +0.0 | +0.0 | 275 (114 / 73) | 0.00333 |
| all days | 2025-26 | 133 | 23% | 16% | 62% | -0.6 | -0.5 | +0.0 | +0.0 | 52 (21 / 12) | 0.163 |
| either says 3"+ | before 2025-26 | 61 | 62% | 38% | 0% | -1.4 | -0.1 | +1.4 | +2.4 | 53 (32 / 19) | 0.0919 |
| either says 3"+ | 2025-26 | 8 thin | 50% | 50% | 0% | -2.1 | -0.8 | +1.7 | +2.1 | 7 (3 / 3) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 734 | 32% | 28% | 40% | -1.1 | -0.9 | +0.1 | +0.2 | 260 (97 / 69) | 0.0358 |
| all days | 2025-26 | 151 | 25% | 20% | 56% | -0.8 | -0.7 | +0.0 | +0.0 | 52 (18 / 14) | 0.597 |
| either says 3"+ | before 2025-26 | 93 | 60% | 40% | 0% | -2.2 | -1.2 | +1.9 | +2.8 | 65 (39 / 22) | 0.0396 |
| either says 3"+ | 2025-26 | 11 thin | 45% | 55% | 0% | -2.5 | -1.7 | +2.9 | +1.9 | 8 (3 / 5) | 0.727 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Arapahoe Basin (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 537 | 27% | 26% | 47% | -0.0 | +0.1 | +0.0 | +0.0 | 289 (104 / 99) | 0.779 |
| all days | 2025-26 | 127 | 24% | 25% | 50% | -0.1 | -0.0 | +0.0 | +0.0 | 57 (20 / 21) | 1 |
| either says 3"+ | before 2025-26 | 66 | 55% | 45% | 0% | +1.2 | +1.7 | +1.8 | +2.1 | 60 (30 / 28) | 0.896 |
| either says 3"+ | 2025-26 | 12 thin | 58% | 42% | 0% | +0.4 | +1.9 | +1.4 | +1.7 | 11 (6 / 5) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 667 | 33% | 29% | 38% | -0.1 | +0.1 | +0.1 | +0.2 | 282 (98 / 88) | 0.509 |
| all days | 2025-26 | 150 | 23% | 31% | 45% | -0.3 | -0.1 | +0.1 | +0.0 | 56 (14 / 22) | 0.243 |
| either says 3"+ | before 2025-26 | 121 | 60% | 40% | 0% | +0.9 | +1.5 | +1.7 | +2.1 | 73 (39 / 24) | 0.0769 |
| either says 3"+ | 2025-26 | 21 | 43% | 57% | 0% | -0.0 | +1.3 | +2.3 | +1.8 | 14 (5 / 7) | 0.774 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.0".

### Arapahoe Basin (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 537 | 31% | 24% | 45% | -0.0 | +0.1 | +0.0 | +0.0 | 291 (123 / 85) | 0.0101 |
| all days | 2025-26 | 127 | 26% | 22% | 52% | -0.1 | +0.2 | +0.0 | +0.0 | 62 (25 / 19) | 0.451 |
| either says 3"+ | before 2025-26 | 72 | 56% | 44% | 0% | +1.2 | +1.4 | +1.7 | +1.8 | 63 (33 / 27) | 0.519 |
| either says 3"+ | 2025-26 | 14 thin | 71% | 29% | 0% | +0.5 | +3.0 | +1.3 | +3.8 | 13 (9 / 4) | 0.267 |

- all days: depends on the cell (rule's cell: block test met, eve closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 666 | 36% | 27% | 36% | -0.1 | +0.1 | +0.2 | +0.2 | 280 (111 / 74) | 0.00795 |
| all days | 2025-26 | 150 | 28% | 25% | 47% | -0.3 | +0.1 | +0.1 | +0.0 | 60 (20 / 16) | 0.618 |
| either says 3"+ | before 2025-26 | 126 | 60% | 40% | 0% | +0.9 | +1.4 | +1.6 | +2.1 | 78 (42 / 28) | 0.12 |
| either says 3"+ | 2025-26 | 23 | 65% | 35% | 0% | +0.1 | +1.8 | +2.3 | +4.0 | 15 (9 / 4) | 0.267 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Arapahoe Basin (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 537 | 32% | 25% | 43% | -0.0 | +0.1 | +0.0 | +0.0 | 296 (120 / 88) | 0.0313 |
| all days | 2025-26 | 127 | 26% | 24% | 50% | -0.1 | +0.0 | +0.0 | +0.0 | 60 (25 / 18) | 0.36 |
| either says 3"+ | before 2025-26 | 72 | 58% | 42% | 0% | +1.2 | +1.5 | +1.5 | +2.2 | 62 (33 / 25) | 0.358 |
| either says 3"+ | 2025-26 | 13 thin | 54% | 46% | 0% | +0.8 | +1.6 | +1.2 | +1.5 | 13 (7 / 6) | 1 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 666 | 36% | 29% | 35% | -0.1 | +0.1 | +0.2 | +0.2 | 280 (111 / 76) | 0.0127 |
| all days | 2025-26 | 150 | 31% | 25% | 44% | -0.3 | -0.1 | +0.1 | +0.0 | 56 (22 / 14) | 0.243 |
| either says 3"+ | before 2025-26 | 135 | 59% | 41% | 0% | +0.7 | +1.3 | +1.5 | +2.3 | 80 (44 / 30) | 0.13 |
| either says 3"+ | 2025-26 | 24 | 62% | 38% | 0% | +0.2 | +0.8 | +2.0 | +3.5 | 15 (8 / 5) | 0.581 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Arapahoe Basin (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 537 | 26% | 25% | 49% | -0.1 | -0.1 | +0.0 | +0.0 | 286 (102 / 99) | 0.888 |
| all days | 2025-26 | 127 | 25% | 21% | 54% | -0.3 | -0.1 | +0.0 | +0.0 | 55 (20 / 15) | 0.5 |
| either says 3"+ | before 2025-26 | 53 | 57% | 43% | 0% | +0.7 | +1.1 | +1.7 | +2.0 | 48 (26 / 20) | 0.461 |
| either says 3"+ | 2025-26 | 10 thin | 70% | 30% | 0% | -0.2 | +1.3 | +1.4 | +2.8 | 10 (7 / 3) | 0.344 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 667 | 30% | 30% | 40% | -0.3 | -0.1 | +0.1 | +0.2 | 283 (95 / 91) | 0.826 |
| all days | 2025-26 | 150 | 24% | 28% | 48% | -0.4 | -0.3 | +0.0 | +0.0 | 54 (14 / 16) | 0.856 |
| either says 3"+ | before 2025-26 | 99 | 57% | 43% | 0% | +0.3 | +0.8 | +1.8 | +2.0 | 65 (35 / 24) | 0.193 |
| either says 3"+ | 2025-26 | 19 thin | 47% | 53% | 0% | -0.7 | +0.4 | +2.6 | +2.3 | 14 (6 / 7) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Arapahoe Basin (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 537 | 30% | 24% | 46% | -0.1 | -0.1 | +0.0 | +0.0 | 290 (116 / 88) | 0.0584 |
| all days | 2025-26 | 127 | 24% | 22% | 54% | -0.3 | +0.0 | +0.0 | +0.0 | 60 (23 / 19) | 0.644 |
| either says 3"+ | before 2025-26 | 57 | 60% | 39% | 2% | +0.7 | +0.8 | +1.6 | +1.3 | 52 (31 / 20) | 0.161 |
| either says 3"+ | 2025-26 | 12 thin | 83% | 17% | 0% | -0.2 | +2.2 | +1.5 | +3.2 | 11 (9 / 2) | 0.0654 |

- all days: depends on the cell (rule's cell: block test met, eve closer; nearest cell: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 666 | 33% | 29% | 38% | -0.3 | -0.1 | +0.1 | +0.2 | 283 (108 / 82) | 0.0694 |
| all days | 2025-26 | 150 | 26% | 25% | 49% | -0.4 | -0.1 | +0.0 | +0.0 | 58 (20 / 16) | 0.618 |
| either says 3"+ | before 2025-26 | 105 | 58% | 41% | 1% | +0.2 | +0.7 | +1.7 | +2.1 | 68 (34 / 25) | 0.298 |
| either says 3"+ | 2025-26 | 21 | 71% | 29% | 0% | -0.6 | +0.8 | +2.3 | +3.2 | 14 (10 / 2) | 0.0386 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Arapahoe Basin (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 537 | 31% | 23% | 46% | -0.1 | -0.1 | +0.0 | +0.0 | 294 (118 / 80) | 0.00839 |
| all days | 2025-26 | 127 | 24% | 21% | 54% | -0.3 | -0.1 | +0.0 | +0.0 | 58 (24 / 16) | 0.268 |
| either says 3"+ | before 2025-26 | 60 | 62% | 38% | 0% | +0.5 | +0.9 | +1.7 | +1.7 | 53 (31 / 20) | 0.161 |
| either says 3"+ | 2025-26 | 10 thin | 50% | 50% | 0% | -0.0 | +0.9 | +0.8 | +2.6 | 10 (5 / 5) | 1 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 666 | 34% | 28% | 38% | -0.3 | -0.1 | +0.1 | +0.2 | 284 (109 / 71) | 0.00567 |
| all days | 2025-26 | 150 | 28% | 23% | 49% | -0.4 | -0.3 | +0.0 | +0.1 | 56 (19 / 13) | 0.377 |
| either says 3"+ | before 2025-26 | 112 | 56% | 44% | 0% | +0.1 | +0.6 | +1.7 | +1.8 | 74 (39 / 29) | 0.275 |
| either says 3"+ | 2025-26 | 18 thin | 61% | 39% | 0% | -0.3 | +0.1 | +2.5 | +3.2 | 13 (7 / 4) | 0.549 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Copper Mountain (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 556 | 27% | 24% | 50% | -0.2 | -0.1 | +0.0 | +0.0 | 271 (94 / 84) | 0.5 |
| all days | 2025-26 | 128 | 22% | 23% | 55% | -0.2 | -0.1 | +0.0 | +0.0 | 58 (17 / 21) | 0.627 |
| either says 3"+ | before 2025-26 | 59 | 51% | 49% | 0% | +0.4 | +1.0 | +1.8 | +2.1 | 50 (24 / 23) | 1 |
| either says 3"+ | 2025-26 | 5 thin | 60% | 40% | 0% | +0.4 | +2.1 | +1.0 | +2.3 | 5 (3 / 2) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 693 | 30% | 30% | 40% | -0.3 | -0.2 | +0.1 | +0.2 | 263 (81 / 84) | 0.876 |
| all days | 2025-26 | 151 | 25% | 26% | 50% | -0.4 | -0.4 | +0.0 | +0.0 | 56 (17 / 18) | 1 |
| either says 3"+ | before 2025-26 | 119 | 51% | 49% | 0% | -0.0 | +0.6 | +1.8 | +2.1 | 66 (28 / 29) | 1 |
| either says 3"+ | 2025-26 | 15 thin | 53% | 47% | 0% | -0.9 | -0.5 | +1.7 | +2.4 | 11 (5 / 4) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Copper Mountain (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 556 | 32% | 22% | 46% | -0.2 | -0.1 | +0.0 | +0.0 | 272 (113 / 67) | 0.000751 |
| all days | 2025-26 | 128 | 23% | 19% | 58% | -0.2 | +0.0 | +0.0 | +0.0 | 63 (24 / 19) | 0.542 |
| either says 3"+ | before 2025-26 | 59 | 46% | 54% | 0% | +0.3 | +0.7 | +2.1 | +2.3 | 52 (23 / 26) | 0.775 |
| either says 3"+ | 2025-26 | 7 thin | 71% | 29% | 0% | +0.4 | +2.7 | +1.7 | +2.0 | 7 (5 / 2) | 0.453 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 692 | 35% | 27% | 37% | -0.3 | -0.2 | +0.1 | +0.2 | 261 (100 / 67) | 0.013 |
| all days | 2025-26 | 151 | 28% | 21% | 52% | -0.4 | -0.2 | +0.0 | +0.0 | 60 (24 / 14) | 0.143 |
| either says 3"+ | before 2025-26 | 130 | 52% | 48% | 0% | -0.2 | +0.5 | +1.8 | +2.2 | 67 (30 / 27) | 0.791 |
| either says 3"+ | 2025-26 | 16 thin | 69% | 31% | 0% | -0.5 | +0.6 | +1.7 | +3.0 | 10 (7 / 2) | 0.18 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Copper Mountain (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 556 | 33% | 22% | 45% | -0.2 | -0.0 | +0.0 | +0.0 | 279 (118 / 67) | 0.000218 |
| all days | 2025-26 | 128 | 30% | 16% | 55% | -0.2 | +0.0 | +0.0 | +0.0 | 64 (29 / 15) | 0.0488 |
| either says 3"+ | before 2025-26 | 66 | 53% | 47% | 0% | +0.4 | +1.3 | +1.7 | +2.1 | 55 (27 / 23) | 0.672 |
| either says 3"+ | 2025-26 | 8 thin | 75% | 25% | 0% | +0.4 | +2.4 | +1.3 | +3.4 | 8 (6 / 2) | 0.289 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 692 | 36% | 28% | 36% | -0.3 | -0.1 | +0.1 | +0.2 | 267 (100 / 63) | 0.00466 |
| all days | 2025-26 | 151 | 33% | 19% | 48% | -0.4 | -0.2 | +0.0 | +0.0 | 60 (26 / 11) | 0.0201 |
| either says 3"+ | before 2025-26 | 134 | 52% | 48% | 0% | -0.1 | +0.6 | +1.7 | +2.0 | 73 (30 / 31) | 1 |
| either says 3"+ | 2025-26 | 18 thin | 61% | 39% | 0% | -0.4 | +0.8 | +1.6 | +2.4 | 11 (6 / 3) | 0.508 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Copper Mountain (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 556 | 25% | 25% | 50% | -0.3 | -0.2 | +0.0 | +0.0 | 270 (86 / 91) | 0.764 |
| all days | 2025-26 | 128 | 19% | 23% | 58% | -0.3 | -0.2 | +0.0 | +0.0 | 56 (15 / 21) | 0.405 |
| either says 3"+ | before 2025-26 | 52 | 54% | 46% | 0% | +0.1 | +0.6 | +2.1 | +2.1 | 45 (24 / 19) | 0.542 |
| either says 3"+ | 2025-26 | 4 thin | 50% | 50% | 0% | -0.1 | +1.4 | +1.0 | +1.3 | 4 (2 / 2) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 693 | 28% | 32% | 41% | -0.5 | -0.4 | +0.1 | +0.1 | 261 (69 / 91) | 0.0966 |
| all days | 2025-26 | 151 | 21% | 27% | 52% | -0.5 | -0.5 | +0.0 | +0.0 | 54 (14 / 19) | 0.487 |
| either says 3"+ | before 2025-26 | 109 | 50% | 50% | 0% | -0.4 | +0.0 | +1.7 | +1.9 | 64 (27 / 29) | 0.894 |
| either says 3"+ | 2025-26 | 14 thin | 50% | 50% | 0% | -1.4 | -1.4 | +1.8 | +2.1 | 11 (5 / 5) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Copper Mountain (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 556 | 31% | 22% | 47% | -0.3 | -0.2 | +0.0 | +0.0 | 272 (109 / 71) | 0.00567 |
| all days | 2025-26 | 128 | 26% | 16% | 58% | -0.3 | -0.0 | +0.0 | +0.0 | 62 (26 / 16) | 0.164 |
| either says 3"+ | before 2025-26 | 57 | 49% | 51% | 0% | -0.1 | +0.3 | +2.1 | +2.2 | 49 (23 / 22) | 1 |
| either says 3"+ | 2025-26 | 7 thin | 71% | 29% | 0% | -0.1 | +1.9 | +1.5 | +1.2 | 7 (5 / 2) | 0.453 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 692 | 34% | 28% | 38% | -0.5 | -0.3 | +0.1 | +0.2 | 263 (96 / 69) | 0.0426 |
| all days | 2025-26 | 151 | 30% | 19% | 52% | -0.5 | -0.3 | +0.0 | +0.0 | 60 (26 / 11) | 0.0201 |
| either says 3"+ | before 2025-26 | 119 | 50% | 50% | 0% | -0.5 | -0.0 | +1.7 | +1.8 | 65 (29 / 29) | 1 |
| either says 3"+ | 2025-26 | 15 thin | 67% | 33% | 0% | -0.6 | +0.2 | +1.6 | +3.2 | 10 (6 / 2) | 0.289 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.1", median absolute 0.0".

### Copper Mountain (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 556 | 32% | 22% | 46% | -0.3 | -0.1 | +0.0 | +0.0 | 275 (114 / 68) | 0.000804 |
| all days | 2025-26 | 128 | 27% | 16% | 57% | -0.3 | -0.1 | +0.0 | +0.0 | 63 (28 / 15) | 0.066 |
| either says 3"+ | before 2025-26 | 61 | 51% | 49% | 0% | +0.1 | +0.7 | +1.8 | +2.1 | 51 (23 / 24) | 1 |
| either says 3"+ | 2025-26 | 8 thin | 75% | 25% | 0% | -0.0 | +1.8 | +1.0 | +2.6 | 8 (6 / 2) | 0.289 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 692 | 35% | 28% | 37% | -0.5 | -0.3 | +0.1 | +0.2 | 265 (96 / 65) | 0.0178 |
| all days | 2025-26 | 151 | 30% | 20% | 50% | -0.5 | -0.3 | +0.0 | +0.0 | 60 (26 / 12) | 0.0336 |
| either says 3"+ | before 2025-26 | 121 | 55% | 45% | 0% | -0.4 | +0.1 | +1.7 | +1.9 | 69 (34 / 28) | 0.526 |
| either says 3"+ | 2025-26 | 18 thin | 61% | 39% | 0% | -0.7 | +0.2 | +1.6 | +2.5 | 11 (6 / 3) | 0.508 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.1".

### Aspen Highlands (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 497 | 28% | 25% | 48% | -0.2 | -0.2 | +0.0 | +0.0 | 242 (89 / 79) | 0.488 |
| all days | 2025-26 | 112 | 15% | 17% | 68% | -0.1 | -0.0 | +0.0 | +0.0 | 35 (11 / 13) | 0.839 |
| either says 3"+ | before 2025-26 | 52 | 48% | 52% | 0% | +0.0 | +0.5 | +1.9 | +1.9 | 46 (21 / 23) | 0.88 |
| either says 3"+ | 2025-26 | 5 thin | 60% | 40% | 0% | +0.5 | +1.2 | +0.6 | +2.6 | 4 (2 / 1) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 32% | 30% | 38% | -0.5 | -0.4 | +0.1 | +0.1 | 231 (80 / 68) | 0.366 |
| all days | 2025-26 | 127 | 20% | 20% | 61% | -0.3 | -0.1 | +0.0 | +0.0 | 35 (11 / 10) | 1 |
| either says 3"+ | before 2025-26 | 121 | 52% | 48% | 0% | -0.6 | -0.1 | +1.9 | +2.4 | 68 (35 / 27) | 0.374 |
| either says 3"+ | 2025-26 | 13 thin | 77% | 23% | 0% | -0.8 | +0.4 | +0.7 | +2.6 | 10 (8 / 1) | 0.0391 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Aspen Highlands (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 497 | 31% | 23% | 46% | -0.2 | -0.1 | +0.0 | +0.0 | 242 (101 / 65) | 0.00642 |
| all days | 2025-26 | 112 | 21% | 16% | 62% | -0.1 | +0.1 | +0.0 | +0.0 | 39 (18 / 12) | 0.362 |
| either says 3"+ | before 2025-26 | 62 | 60% | 40% | 0% | +0.1 | +0.6 | +1.8 | +2.3 | 54 (30 / 20) | 0.203 |
| either says 3"+ | 2025-26 | 7 thin | 57% | 43% | 0% | +0.3 | +1.9 | +0.5 | +0.8 | 6 (4 / 2) | 0.688 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 36% | 27% | 37% | -0.5 | -0.3 | +0.1 | +0.2 | 229 (94 / 58) | 0.00437 |
| all days | 2025-26 | 127 | 27% | 17% | 56% | -0.3 | +0.0 | +0.0 | +0.0 | 38 (17 / 8) | 0.108 |
| either says 3"+ | before 2025-26 | 130 | 58% | 42% | 0% | -0.4 | +0.4 | +1.8 | +2.7 | 66 (36 / 23) | 0.117 |
| either says 3"+ | 2025-26 | 17 thin | 71% | 29% | 0% | -0.7 | +1.0 | +0.6 | +2.6 | 11 (7 / 1) | 0.0703 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Aspen Highlands (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 497 | 33% | 22% | 45% | -0.2 | -0.1 | +0.0 | +0.0 | 247 (105 / 67) | 0.00464 |
| all days | 2025-26 | 112 | 21% | 17% | 62% | -0.1 | +0.1 | +0.0 | +0.0 | 38 (16 / 11) | 0.442 |
| either says 3"+ | before 2025-26 | 66 | 58% | 42% | 0% | -0.3 | +0.5 | +1.7 | +2.1 | 59 (32 / 25) | 0.427 |
| either says 3"+ | 2025-26 | 6 thin | 83% | 17% | 0% | +0.2 | +3.0 | +0.5 | +2.3 | 5 (4 / 0) | 0.125 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 38% | 26% | 36% | -0.5 | -0.3 | +0.1 | +0.3 | 230 (95 / 53) | 0.000698 |
| all days | 2025-26 | 127 | 24% | 20% | 56% | -0.3 | +0.1 | +0.0 | +0.0 | 40 (14 / 10) | 0.541 |
| either says 3"+ | before 2025-26 | 134 | 57% | 43% | 0% | -0.6 | +0.2 | +1.8 | +2.3 | 68 (37 / 23) | 0.0925 |
| either says 3"+ | 2025-26 | 15 thin | 67% | 33% | 0% | -0.8 | +1.1 | +0.6 | +2.9 | 11 (7 / 2) | 0.18 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Aspen Highlands (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 497 | 25% | 22% | 53% | -0.4 | -0.3 | +0.0 | +0.0 | 241 (85 / 75) | 0.477 |
| all days | 2025-26 | 112 | 12% | 15% | 72% | -0.2 | -0.1 | +0.0 | +0.0 | 34 (11 / 13) | 0.839 |
| either says 3"+ | before 2025-26 | 41 | 51% | 49% | 0% | -0.8 | -0.1 | +2.0 | +2.1 | 37 (17 / 16) | 1 |
| either says 3"+ | 2025-26 | 4 thin | 75% | 25% | 0% | +1.0 | +1.8 | +0.8 | +1.7 | 4 (3 / 1) | 0.625 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 30% | 28% | 43% | -0.7 | -0.6 | +0.1 | +0.1 | 235 (78 / 67) | 0.406 |
| all days | 2025-26 | 127 | 17% | 18% | 65% | -0.4 | -0.2 | +0.0 | +0.0 | 35 (10 / 11) | 1 |
| either says 3"+ | before 2025-26 | 97 | 52% | 48% | 0% | -1.3 | -0.8 | +2.5 | +2.4 | 61 (30 / 25) | 0.59 |
| either says 3"+ | 2025-26 | 12 thin | 75% | 25% | 0% | -1.1 | +0.2 | +1.4 | +2.7 | 10 (8 / 2) | 0.109 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.1", median absolute 0.0".

### Aspen Highlands (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 497 | 28% | 23% | 50% | -0.4 | -0.3 | +0.0 | +0.0 | 244 (97 / 76) | 0.128 |
| all days | 2025-26 | 112 | 18% | 14% | 68% | -0.2 | -0.1 | +0.0 | +0.0 | 36 (15 / 13) | 0.851 |
| either says 3"+ | before 2025-26 | 47 | 53% | 47% | 0% | -0.8 | -0.2 | +2.0 | +1.9 | 42 (21 / 19) | 0.875 |
| either says 3"+ | 2025-26 | 4 thin | 75% | 25% | 0% | +1.0 | +1.2 | +0.8 | +1.8 | 4 (3 / 1) | 0.625 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 32% | 28% | 40% | -0.7 | -0.6 | +0.1 | +0.1 | 236 (89 / 66) | 0.0769 |
| all days | 2025-26 | 127 | 23% | 17% | 61% | -0.4 | -0.2 | +0.0 | +0.0 | 34 (13 / 9) | 0.523 |
| either says 3"+ | before 2025-26 | 106 | 55% | 45% | 0% | -1.3 | -0.7 | +2.1 | +2.7 | 62 (33 / 23) | 0.229 |
| either says 3"+ | 2025-26 | 12 thin | 75% | 25% | 0% | -1.1 | -0.3 | +1.4 | +2.1 | 10 (8 / 2) | 0.109 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Aspen Highlands (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 497 | 30% | 22% | 48% | -0.4 | -0.3 | +0.0 | +0.0 | 245 (95 / 76) | 0.168 |
| all days | 2025-26 | 112 | 15% | 16% | 69% | -0.2 | +0.0 | +0.0 | +0.0 | 35 (11 / 13) | 0.839 |
| either says 3"+ | before 2025-26 | 50 | 52% | 48% | 0% | -1.0 | -0.1 | +2.0 | +1.8 | 46 (23 / 21) | 0.88 |
| either says 3"+ | 2025-26 | 5 thin | 60% | 40% | 0% | -0.4 | +1.6 | +1.1 | +1.2 | 4 (2 / 1) | 1 |

- all days: description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 633 | 35% | 27% | 39% | -0.7 | -0.5 | +0.1 | +0.1 | 234 (91 / 59) | 0.0111 |
| all days | 2025-26 | 127 | 20% | 19% | 61% | -0.4 | -0.2 | +0.0 | +0.0 | 36 (11 / 13) | 0.839 |
| either says 3"+ | before 2025-26 | 110 | 52% | 48% | 0% | -1.4 | -0.6 | +2.4 | +2.6 | 63 (31 / 23) | 0.341 |
| either says 3"+ | 2025-26 | 13 thin | 62% | 38% | 0% | -1.5 | -0.6 | +1.2 | +2.0 | 9 (5 / 3) | 0.727 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.2", median absolute 0.0".

### Pool: Jackson (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 27% | 27% | 45% | -0.4 | -0.2 | +0.0 | +0.0 | 241 (90 / 85) | 0.762 |
| all days | 2025-26 | 109 | 19% | 25% | 56% | -0.2 | -0.2 | +0.0 | +0.0 | 49 (16 / 22) | 0.418 |
| either says 3"+ | before 2025-26 | 62 | 58% | 42% | 0% | -0.1 | +0.8 | +1.4 | +1.8 | 57 (31 / 22) | 0.272 |
| either says 3"+ | 2025-26 | 13 thin | 46% | 54% | 0% | +0.3 | +0.5 | +1.4 | +1.3 | 13 (6 / 7) | 1 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 682 | 31% | 37% | 33% | -1.3 | -1.0 | +0.4 | +0.4 | 222 (71 / 87) | 0.233 |
| all days | 2025-26 | 140 | 22% | 33% | 45% | -0.6 | -0.4 | +0.0 | +0.0 | 39 (9 / 19) | 0.0872 |
| either says 3"+ | before 2025-26 | 171 | 45% | 55% | 0% | -2.2 | -1.3 | +2.8 | +2.5 | 74 (30 / 35) | 0.62 |
| either says 3"+ | 2025-26 | 31 | 45% | 55% | 0% | -0.5 | +0.2 | +2.1 | +2.1 | 13 (3 / 7) | 0.344 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.1".

### Pool: Jackson (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 30% | 27% | 43% | -0.4 | -0.1 | +0.0 | +0.0 | 242 (100 / 83) | 0.237 |
| all days | 2025-26 | 109 | 24% | 19% | 57% | -0.2 | -0.1 | +0.0 | +0.0 | 50 (21 / 17) | 0.627 |
| either says 3"+ | before 2025-26 | 67 | 57% | 43% | 0% | -0.6 | +0.8 | +1.7 | +2.1 | 62 (35 / 26) | 0.306 |
| either says 3"+ | 2025-26 | 16 thin | 69% | 31% | 0% | -0.2 | +0.7 | +1.7 | +2.2 | 15 (10 / 4) | 0.18 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 33% | 37% | 31% | -1.3 | -0.8 | +0.4 | +0.5 | 222 (84 / 82) | 0.938 |
| all days | 2025-26 | 140 | 27% | 28% | 45% | -0.6 | -0.2 | +0.0 | +0.1 | 40 (12 / 15) | 0.701 |
| either says 3"+ | before 2025-26 | 185 | 45% | 55% | 0% | -2.4 | -1.0 | +2.8 | +2.8 | 69 (28 / 32) | 0.699 |
| either says 3"+ | 2025-26 | 38 | 58% | 42% | 0% | -0.9 | +0.3 | +2.1 | +2.1 | 16 (9 / 6) | 0.607 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.1".

### Pool: Jackson (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 35% | 23% | 41% | -0.4 | -0.1 | +0.0 | +0.0 | 239 (107 / 70) | 0.00665 |
| all days | 2025-26 | 109 | 28% | 18% | 53% | -0.2 | -0.0 | +0.0 | +0.0 | 50 (24 / 16) | 0.268 |
| either says 3"+ | before 2025-26 | 74 | 66% | 34% | 0% | -0.6 | +1.0 | +1.4 | +2.5 | 65 (42 / 20) | 0.00715 |
| either says 3"+ | 2025-26 | 19 thin | 58% | 42% | 0% | -0.3 | +0.9 | +1.4 | +1.9 | 18 (11 / 7) | 0.481 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (pooled: under 20 distinct dates before 2025-26 or in 2025-26)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 37% | 33% | 30% | -1.3 | -0.8 | +0.4 | +0.5 | 218 (91 / 71) | 0.135 |
| all days | 2025-26 | 140 | 30% | 27% | 43% | -0.6 | -0.3 | +0.0 | +0.2 | 40 (16 / 10) | 0.327 |
| either says 3"+ | before 2025-26 | 188 | 53% | 47% | 0% | -2.3 | -0.9 | +2.7 | +3.2 | 71 (38 / 26) | 0.169 |
| either says 3"+ | 2025-26 | 41 | 54% | 44% | 2% | -0.9 | -0.0 | +2.1 | +2.0 | 16 (10 / 2) | 0.0386 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.2".

### Pool: Jackson (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 27% | 26% | 47% | -0.5 | -0.3 | +0.0 | +0.0 | 241 (92 / 86) | 0.708 |
| all days | 2025-26 | 109 | 18% | 25% | 57% | -0.3 | -0.3 | +0.0 | +0.0 | 49 (14 / 22) | 0.243 |
| either says 3"+ | before 2025-26 | 55 | 49% | 51% | 0% | -0.7 | +0.2 | +1.4 | +1.9 | 53 (26 / 26) | 1 |
| either says 3"+ | 2025-26 | 13 thin | 31% | 69% | 0% | -0.3 | -0.1 | +1.3 | +1.1 | 12 (3 / 8) | 0.227 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 682 | 30% | 36% | 34% | -1.4 | -1.2 | +0.4 | +0.4 | 224 (76 / 84) | 0.58 |
| all days | 2025-26 | 140 | 21% | 33% | 46% | -0.8 | -0.6 | +0.0 | +0.0 | 40 (9 / 19) | 0.0872 |
| either says 3"+ | before 2025-26 | 160 | 41% | 59% | 0% | -2.9 | -2.0 | +2.8 | +2.5 | 71 (26 / 38) | 0.169 |
| either says 3"+ | 2025-26 | 29 | 38% | 62% | 0% | -1.2 | -0.6 | +1.9 | +1.5 | 13 (3 / 8) | 0.227 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=889, mean -0.2", median absolute 0.1".

### Pool: Jackson (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 31% | 25% | 43% | -0.5 | -0.2 | +0.0 | +0.0 | 242 (100 / 76) | 0.0827 |
| all days | 2025-26 | 109 | 25% | 18% | 57% | -0.3 | -0.1 | +0.0 | +0.0 | 49 (22 / 16) | 0.418 |
| either says 3"+ | before 2025-26 | 59 | 58% | 42% | 0% | -0.9 | +0.4 | +1.6 | +2.0 | 57 (32 / 23) | 0.281 |
| either says 3"+ | 2025-26 | 16 thin | 62% | 38% | 0% | -0.6 | +0.3 | +1.4 | +1.7 | 15 (9 / 5) | 0.424 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 33% | 36% | 31% | -1.4 | -1.0 | +0.4 | +0.6 | 224 (81 / 79) | 0.937 |
| all days | 2025-26 | 140 | 27% | 28% | 45% | -0.8 | -0.4 | +0.0 | +0.0 | 40 (14 / 14) | 1 |
| either says 3"+ | before 2025-26 | 169 | 43% | 57% | 0% | -3.0 | -1.5 | +3.0 | +2.8 | 68 (22 / 34) | 0.141 |
| either says 3"+ | 2025-26 | 36 | 53% | 47% | 0% | -1.5 | -0.3 | +1.9 | +1.6 | 14 (7 / 6) | 1 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.1".

### Pool: Jackson (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 486 | 34% | 24% | 43% | -0.5 | -0.1 | +0.0 | +0.0 | 240 (106 / 72) | 0.0132 |
| all days | 2025-26 | 109 | 28% | 19% | 53% | -0.3 | -0.1 | +0.0 | +0.0 | 50 (22 / 17) | 0.522 |
| either says 3"+ | before 2025-26 | 70 | 69% | 31% | 0% | -0.9 | +0.8 | +1.4 | +2.8 | 61 (40 / 17) | 0.0032 |
| either says 3"+ | 2025-26 | 19 thin | 53% | 47% | 0% | -0.7 | +0.6 | +1.3 | +2.0 | 18 (10 / 8) | 0.815 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (pooled: under 20 distinct dates before 2025-26 or in 2025-26)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 681 | 36% | 33% | 31% | -1.4 | -0.9 | +0.4 | +0.6 | 220 (93 / 70) | 0.0845 |
| all days | 2025-26 | 140 | 29% | 29% | 42% | -0.8 | -0.5 | +0.0 | +0.1 | 40 (13 / 11) | 0.839 |
| either says 3"+ | before 2025-26 | 176 | 53% | 47% | 0% | -2.9 | -1.5 | +2.6 | +3.1 | 71 (37 / 27) | 0.26 |
| either says 3"+ | 2025-26 | 37 | 51% | 49% | 0% | -1.4 | -0.5 | +1.9 | +2.0 | 15 (7 / 3) | 0.344 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=888, mean -0.4", median absolute 0.2".

### Pool: Colorado (rule's cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1626 | 26% | 25% | 49% | -0.1 | +0.0 | +0.0 | +0.0 | 286 (94 / 101) | 0.668 |
| all days | 2025-26 | 367 | 21% | 23% | 56% | -0.1 | -0.1 | +0.0 | +0.0 | 61 (22 / 23) | 1 |
| either says 3"+ | before 2025-26 | 214 | 52% | 48% | 0% | +0.9 | +1.4 | +1.7 | +2.0 | 93 (43 / 37) | 0.576 |
| either says 3"+ | 2025-26 | 24 thin: 16 distinct dates | 50% | 50% | 0% | +0.9 | +1.8 | +1.4 | +1.5 | 12 (5 / 7) | 0.774 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2061 | 31% | 30% | 39% | -0.3 | -0.1 | +0.1 | +0.2 | 241 (74 / 88) | 0.307 |
| all days | 2025-26 | 438 | 24% | 27% | 49% | -0.3 | -0.2 | +0.0 | +0.0 | 52 (17 / 20) | 0.743 |
| either says 3"+ | before 2025-26 | 415 | 54% | 46% | 0% | +0.2 | +0.9 | +1.7 | +2.1 | 84 (41 / 34) | 0.489 |
| either says 3"+ | 2025-26 | 56 | 46% | 54% | 0% | -0.4 | +0.6 | +2.1 | +2.0 | 15 (5 / 9) | 0.424 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=2667, mean -0.2", median absolute 0.0".

### Pool: Colorado (rule's cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1626 | 30% | 24% | 46% | -0.1 | +0.0 | +0.0 | +0.0 | 281 (117 / 83) | 0.0194 |
| all days | 2025-26 | 367 | 23% | 19% | 58% | -0.1 | +0.1 | +0.0 | +0.0 | 61 (24 / 19) | 0.542 |
| either says 3"+ | before 2025-26 | 226 | 53% | 47% | 0% | +0.8 | +1.4 | +1.7 | +2.2 | 97 (53 / 35) | 0.0693 |
| either says 3"+ | 2025-26 | 29 thin: 18 distinct dates | 66% | 34% | 0% | +0.9 | +2.4 | +1.5 | +2.6 | 14 (8 / 5) | 0.581 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2058 | 34% | 29% | 37% | -0.3 | -0.1 | +0.1 | +0.2 | 237 (97 / 66) | 0.0185 |
| all days | 2025-26 | 438 | 28% | 22% | 50% | -0.3 | -0.1 | +0.0 | +0.0 | 52 (22 / 12) | 0.121 |
| either says 3"+ | before 2025-26 | 443 | 55% | 45% | 0% | +0.1 | +0.9 | +1.7 | +2.2 | 87 (41 / 37) | 0.734 |
| either says 3"+ | 2025-26 | 59 | 64% | 36% | 0% | -0.1 | +1.1 | +2.1 | +3.1 | 16 (9 / 5) | 0.424 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=2664, mean -0.2", median absolute 0.1".

### Pool: Colorado (rule's cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1626 | 32% | 23% | 45% | -0.1 | +0.1 | +0.0 | +0.0 | 283 (130 / 76) | 0.000206 |
| all days | 2025-26 | 367 | 27% | 18% | 55% | -0.1 | +0.1 | +0.0 | +0.0 | 64 (30 / 15) | 0.0357 |
| either says 3"+ | before 2025-26 | 237 | 60% | 40% | 0% | +0.8 | +1.7 | +1.5 | +2.4 | 99 (62 / 26) | 0.000157 |
| either says 3"+ | 2025-26 | 32 thin: 19 distinct dates | 62% | 38% | 0% | +0.8 | +2.4 | +1.2 | +3.1 | 16 (10 / 6) | 0.454 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (pooled: under 20 distinct dates before 2025-26 or in 2025-26)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2058 | 36% | 29% | 36% | -0.3 | -0.0 | +0.1 | +0.2 | 234 (101 / 62) | 0.0028 |
| all days | 2025-26 | 438 | 32% | 20% | 47% | -0.3 | -0.1 | +0.0 | +0.0 | 52 (26 / 7) | 0.00132 |
| either says 3"+ | before 2025-26 | 458 | 59% | 41% | 0% | +0.1 | +0.9 | +1.6 | +2.4 | 85 (47 / 22) | 0.00354 |
| either says 3"+ | 2025-26 | 66 | 62% | 38% | 0% | -0.2 | +1.1 | +1.7 | +3.1 | 17 (10 / 6) | 0.454 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=2664, mean -0.2", median absolute 0.1".

### Pool: Colorado (nearest cell): eve against first24's same hours

#### quiet mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1626 | 25% | 25% | 50% | -0.2 | -0.1 | +0.0 | +0.0 | 279 (91 / 101) | 0.516 |
| all days | 2025-26 | 367 | 20% | 22% | 59% | -0.2 | -0.2 | +0.0 | +0.0 | 57 (21 / 19) | 0.875 |
| either says 3"+ | before 2025-26 | 185 | 55% | 45% | 0% | +0.4 | +0.9 | +1.8 | +2.0 | 86 (40 / 33) | 0.483 |
| either says 3"+ | 2025-26 | 20 thin: 15 distinct dates | 45% | 55% | 0% | +0.5 | +1.0 | +1.5 | +1.5 | 12 (5 / 7) | 0.774 |

- all days: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)
- either says 3"+: description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)

#### all mornings

| subset | span | site-days | eve closer | first24 closer | tie | mean error eve | mean error first24 | median abs error eve | median abs error first24 | blocks (non-tied votes eve / first24) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2061 | 29% | 31% | 40% | -0.5 | -0.3 | +0.1 | +0.1 | 238 (69 / 92) | 0.0826 |
| all days | 2025-26 | 438 | 23% | 26% | 51% | -0.4 | -0.3 | +0.0 | +0.0 | 48 (15 / 16) | 1 |
| either says 3"+ | before 2025-26 | 367 | 51% | 49% | 0% | -0.4 | +0.3 | +1.9 | +2.1 | 80 (32 / 36) | 0.716 |
| either says 3"+ | 2025-26 | 51 | 43% | 57% | 0% | -0.9 | -0.3 | +2.2 | +2.0 | 15 (4 / 7) | 0.549 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=2667, mean -0.1", median absolute 0.0".

### Pool: Colorado (nearest cell): eve against short's same hours

#### quiet mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1626 | 29% | 23% | 48% | -0.2 | -0.1 | +0.0 | +0.0 | 280 (115 / 86) | 0.048 |
| all days | 2025-26 | 367 | 22% | 18% | 59% | -0.2 | -0.0 | +0.0 | +0.0 | 61 (25 / 15) | 0.154 |
| either says 3"+ | before 2025-26 | 198 | 56% | 44% | 1% | +0.3 | +0.9 | +1.8 | +2.0 | 88 (51 / 27) | 0.00877 |
| either says 3"+ | 2025-26 | 25 thin: 16 distinct dates | 68% | 32% | 0% | +0.3 | +1.7 | +1.6 | +2.9 | 14 (9 / 4) | 0.267 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (pooled: under 20 distinct dates before 2025-26 or in 2025-26)

#### all mornings

| subset | span | site-days | eve closer | short closer | tie | mean error eve | mean error short | median abs error eve | median abs error short | blocks (non-tied votes eve / short) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2058 | 32% | 30% | 38% | -0.5 | -0.3 | +0.1 | +0.2 | 234 (91 / 70) | 0.115 |
| all days | 2025-26 | 438 | 27% | 21% | 52% | -0.4 | -0.3 | +0.0 | +0.0 | 52 (24 / 7) | 0.00333 |
| either says 3"+ | before 2025-26 | 390 | 53% | 47% | 0% | -0.4 | +0.3 | +1.8 | +2.2 | 79 (40 / 29) | 0.228 |
| either says 3"+ | 2025-26 | 54 | 67% | 33% | 0% | -0.7 | +0.2 | +2.0 | +3.1 | 16 (11 / 3) | 0.0574 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=2664, mean -0.2", median absolute 0.0".

### Pool: Colorado (nearest cell): eve against long's same hours

#### quiet mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 1626 | 30% | 23% | 47% | -0.2 | -0.0 | +0.0 | +0.0 | 284 (119 / 83) | 0.0136 |
| all days | 2025-26 | 367 | 26% | 17% | 58% | -0.2 | -0.0 | +0.0 | +0.0 | 61 (28 / 15) | 0.066 |
| either says 3"+ | before 2025-26 | 208 | 58% | 42% | 0% | +0.3 | +1.1 | +1.7 | +2.1 | 91 (48 / 27) | 0.0203 |
| either says 3"+ | 2025-26 | 28 thin: 16 distinct dates | 64% | 36% | 0% | +0.4 | +2.0 | +1.2 | +2.6 | 15 (9 / 6) | 0.607 |

- all days: block test met, eve closer (holds at both cells): a description, not evidence for a rule, until the season-by-season check is run (ROADMAP §3: at least three seasons that count)
- either says 3"+: description (pooled: under 20 distinct dates before 2025-26 or in 2025-26)

#### all mornings

| subset | span | site-days | eve closer | long closer | tie | mean error eve | mean error long | median abs error eve | median abs error long | blocks (non-tied votes eve / long) | P (blocks) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all days | before 2025-26 | 2058 | 34% | 29% | 37% | -0.5 | -0.2 | +0.1 | +0.2 | 240 (92 / 69) | 0.0826 |
| all days | 2025-26 | 438 | 30% | 20% | 50% | -0.4 | -0.2 | +0.0 | +0.0 | 50 (23 / 6) | 0.00232 |
| either says 3"+ | before 2025-26 | 401 | 57% | 43% | 0% | -0.4 | +0.4 | +1.8 | +2.2 | 85 (46 / 27) | 0.0344 |
| either says 3"+ | 2025-26 | 59 | 61% | 39% | 0% | -0.7 | +0.4 | +1.8 | +2.8 | 16 (9 / 7) | 0.804 |

- all days: description (all mornings: the report's first 6 or 7 h are in neither forecast)
- either says 3"+: description (all mornings: the report's first 6 or 7 h are in neither forecast)

Eve minus the partner on the same hours (forecast only, every morning with both): n=2664, mean -0.2", median absolute 0.1".

