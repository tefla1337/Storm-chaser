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


## Short range against NBM: HRRR (H), NBM (N) and their average (X) on the same hours (PLAN section 10)

H = HRRR's snowfall; N = NBM's deterministic snowfall, the 06z run of the day before the report, its exact 1 h periods summed at the site's one grid point; X = (H + N) / 2, never fitted. A row exists only where the report, H and N all exist. A window is 1 h shorter where the report ends at 11Z (daylight time, Collins all year). **N is the older run in every window (6, 12 and 18 h), so nothing here is a night-before claim** and a pass for H or X cannot be told from newer information. NBM takes HRRR as an input, so N already holds some of it. Where H is closer than N, X is too: the two pairs against N are not independent chances. Both models are read near Steamboat's summit; its report is the mid-mountain headline.

Distance between the point H is asked for (`research/hrrr_points.json`) and the one N is (`pipeline/flow.json`):

| series | H's point | N's site | km |
|---|---|---|---|
| Alta-Collins (stake) snow | CLN-STAKE | CLN | 0.0 |
| Jackson Hole | R-JACKSON | JHRV | 0.0 |
| Steamboat | R-STEAMBOAT | STORM | 0.0 |
| Arapahoe Basin | R-ABASIN | SCEC2 | 6.4 |
| Copper Mountain | R-COPPER | CO070 | 7.3 |
| Grand Targhee | R-TARGHEE | GTFM | 0.0 |
| Aspen Snowmass | R-SNOWMASS-PLUME | SMASS | 1.9 |
| Winter Park | R-WINTERPARK | CABTP | 8.4 |

Pass rule: 2022-23 to 2025-26 together 20+ site-days, 20+ non-tied blocks, exact two-sided P under 0.05 (a pool also 20 distinct dates), at the rule's cell and the nearest; at least three seasons count (10+ site-days from 3+ blocks) and none of them votes the other way. Anything less is a description, as are all days, X against H, W2 on all mornings, W3, Targhee, Snowmass and Winter Park.

**Power, stated before the run (independent blocks, simulated).** The nearest published cell (Colorado pool, 3"+, day 1 against day 2) had 92 non-tied blocks in six seasons, so about 60 in four; a pass then needs 39 to 21. If one side truly wins 60% of blocks the full rule passes about one time in five; at 65%, about half; at 70%, three in four. "Not shown" is the likely result even for a real, modest edge, and is never read as "equal".

### Outcome

**Outcome 5: "Shown only in the eve window".** Not separable from 12 h of newer information; other mornings than W1's. Proposal: the same-time NBM pull (1 h snowfall from the 12z, 18z and 00z runs at the resort points HRRR uses, forecast only, sized first; never dispatched without Aybars's yes).

Primary cells (W1, Colorado pool, either says 3"+), the forecast made the morning before. Labels print beside an outcome and never change which fires; a labelled pass supports "this number sat nearer on these days", not "this model knows more".

- H against N: no pass
- X against N: no pass
- X against H (a sign, not a test): favours X
- W2-quiet, Pool: Colorado, either says 3"+, X against N: **X closer** [bias: says less (rule's cell); bias: says less (nearest cell); age: N is the older run]

### Cells tried and passed

Passed 8 of 48 reading cells tried; leaving out those that cannot reach 20 non-tied blocks, 8 of 42. At 5% about two of 48 would pass by chance (cells share storms and the two pairs move together, so they are not independent).

- W1, Alta-Collins (stake) snow, either says 3"+, X against N: **X closer** [age: N is the older run]
- W1, Alta-Collins (stake) snow, either says 6"+, X against N: **X closer** [age: N is the older run]
- W1, Jackson Hole, either says 3"+, X against N: **X closer** [bias: says more (rule's cell); bias: says more (nearest cell); age: N is the older run]
- W1, Steamboat, either says 3"+, X against N: **X closer** [bias: says less (rule's cell); bias: says less (nearest cell); age: N is the older run]
- W2-quiet, Alta-Collins (stake) snow, either says 3"+, X against N: **X closer** [bias: says less (rule's cell); age: N is the older run]
- W2-quiet, Steamboat, either says 3"+, X against N: **X closer** [bias: says less (rule's cell); bias: says less (nearest cell); age: N is the older run]
- W2-quiet, Steamboat, either says 6"+, X against N: **X closer** [bias: says less (rule's cell); bias: says less (nearest cell); age: N is the older run]
- W2-quiet, Pool: Colorado, either says 3"+, X against N: **X closer** [bias: says less (rule's cell); bias: says less (nearest cell); age: N is the older run]

### W1, morning before (12Z of the day before to the report; N 6 h older than H): all mornings

#### W1: Alta-Collins (stake) snow

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 609 (609) | H 30%, N 30%, tie 40% of 609 | 179 (70 / 59) | 0.379 | 2022-23 18/16 (152; 51); 2023-24 10/21 (153; 43); 2024-25 18/14 (152; 44); 2025-26 24/8 (152; 41) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 285 (285) | H 27%, N 27%, tie 46% of 285 | 89 (31 / 27) | 0.694 | 2020-21 19/13 (134; 46); 2021-22 12/14 (151; 43) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 609 (609) | H 29%, N 30%, tie 41% of 609 | 181 (69 / 56) | 0.283 | 2022-23 18/16 (152; 51); 2023-24 10/20 (153; 45); 2024-25 17/13 (152; 44); 2025-26 24/7 (152; 41) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 285 (285) | H 27%, N 27%, tie 46% of 285 | 89 (32 / 24) | 0.35 | 2020-21 20/12 (134; 46); 2021-22 12/12 (151; 43) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 609 (609) | X 34%, N 26%, tie 40% of 609 | 179 (81 / 44) | 0.00119 | 2022-23 19/15 (152; 51); 2023-24 14/13 (153; 43); 2024-25 21/11 (152; 44); 2025-26 27/5 (152; 41) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 285 (285) | X 30%, N 24%, tie 46% of 285 | 89 (35 / 23) | 0.148 | 2020-21 21/9 (134; 46); 2021-22 14/14 (151; 43) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 609 (609) | X 32%, N 26%, tie 41% of 609 | 181 (75 / 47) | 0.0142 | 2022-23 18/16 (152; 51); 2023-24 10/17 (153; 45); 2024-25 20/10 (152; 44); 2025-26 27/4 (152; 41) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 285 (285) | X 30%, N 24%, tie 46% of 285 | 89 (35 / 22) | 0.111 | 2020-21 22/10 (134; 46); 2021-22 13/12 (151; 43) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 609 (609) | X 33%, H 27%, tie 40% of 609 | 179 (65 / 60) | 0.721 | 2022-23 17/16 (152; 51); 2023-24 21/9 (153; 43); 2024-25 16/15 (152; 44); 2025-26 11/20 (152; 41) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 285 (285) | X 29%, H 25%, tie 46% of 285 | 89 (30 / 28) | 0.896 | 2020-21 15/17 (134; 46); 2021-22 15/11 (151; 43) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 609 (609) | X 33%, H 25%, tie 41% of 609 | 181 (66 / 58) | 0.53 | 2022-23 17/16 (152; 51); 2023-24 23/9 (153; 45); 2024-25 16/15 (152; 44); 2025-26 10/18 (152; 41) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 285 (285) | X 29%, H 24%, tie 46% of 285 | 89 (28 / 27) | 1 | 2020-21 14/18 (134; 46); 2021-22 14/9 (151; 43) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 190 (190) | H 53%, N 47%, tie 0% of 190 | 72 (34 / 26) | 0.366 | 2022-23 10/5 (54; 17); 2023-24 4/12 (51; 19); 2024-25 9/6 (47; 19); 2025-26 11/3 (38; 17) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 69 (69) | H 51%, N 49%, tie 0% of 69 | 29 (13 / 12) | 1 | 2020-21 6/7 (35; 16); 2021-22 7/5 (34; 13) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 192 (192) | H 53%, N 47%, tie 0% of 192 | 73 (37 / 27) | 0.26 | 2022-23 11/5 (53; 17); 2023-24 6/12 (53; 20); 2024-25 9/6 (48; 19); 2025-26 11/4 (38; 17) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 69 (69) | H 46%, N 54%, tie 0% of 69 | 29 (12 / 13) | 1 | 2020-21 6/8 (35; 16); 2021-22 6/5 (34; 13) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 190 (190) | X 65%, N 35%, tie 0% of 190 | 72 (46 / 12) | 8.22e-06 | 2022-23 11/4 (54; 17); 2023-24 10/5 (51; 19); 2024-25 11/3 (47; 19); 2025-26 14/0 (38; 17) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 69 (69) | X 59%, N 41%, tie 0% of 69 | 29 (14 / 8) | 0.286 | 2020-21 7/4 (35; 16); 2021-22 7/4 (34; 13) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 192 (192) | X 62%, N 38%, tie 0% of 192 | 73 (46 / 15) | 8.84e-05 | 2022-23 12/5 (53; 17); 2023-24 9/7 (53; 20); 2024-25 11/3 (48; 19); 2025-26 14/0 (38; 17) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 69 (69) | X 55%, N 45%, tie 0% of 69 | 29 (12 / 10) | 0.832 | 2020-21 6/5 (35; 16); 2021-22 6/5 (34; 13) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 190 (190) | X 54%, H 46%, tie 0% of 190 | 72 (31 / 24) | 0.419 | 2022-23 7/8 (54; 17); 2023-24 12/3 (51; 19); 2024-25 7/6 (47; 19); 2025-26 5/7 (38; 17) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 69 (69) | X 55%, H 45%, tie 0% of 69 | 29 (13 / 11) | 0.839 | 2020-21 8/5 (35; 16); 2021-22 5/6 (34; 13) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 192 (192) | X 56%, H 44%, tie 0% of 192 | 73 (37 / 23) | 0.0925 | 2022-23 8/8 (53; 17); 2023-24 14/3 (53; 20); 2024-25 7/6 (48; 19); 2025-26 8/6 (38; 17) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 69 (69) | X 59%, H 41%, tie 0% of 69 | 29 (14 / 10) | 0.541 | 2020-21 8/6 (35; 16); 2021-22 6/4 (34; 13) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 132 (132) | H 54%, N 46%, tie 0% of 132 | 62 (31 / 26) | 0.597 | 2022-23 8/6 (43; 16); 2023-24 6/11 (35; 17); 2024-25 9/7 (30; 16); 2025-26 8/2 (24; 13) | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 45 (45) | H 47%, N 53%, tie 0% of 45 | 20 (7 / 11) | 0.481 | 2020-21 3/6 (20; 11); 2021-22 4/5 (25; 9) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 133 (133) | H 53%, N 47%, tie 0% of 133 | 63 (31 / 26) | 0.597 | 2022-23 8/6 (43; 16); 2023-24 7/11 (36; 18); 2024-25 8/7 (31; 16); 2025-26 8/2 (23; 13) | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 45 (45) | H 44%, N 56%, tie 0% of 45 | 20 (7 / 12) | 0.359 | 2020-21 3/7 (20; 11); 2021-22 4/5 (25; 9) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 132 (132) | X 65%, N 35%, tie 0% of 132 | 62 (40 / 16) | 0.00184 | 2022-23 10/5 (43; 16); 2023-24 10/6 (35; 17); 2024-25 10/4 (30; 16); 2025-26 10/1 (24; 13) | met, X closer |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 45 (45) | X 56%, N 44%, tie 0% of 45 | 20 (9 / 9) | 1 | 2020-21 5/5 (20; 11); 2021-22 4/4 (25; 9) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 133 (133) | X 62%, N 38%, tie 0% of 133 | 63 (38 / 18) | 0.0105 | 2022-23 9/5 (43; 16); 2023-24 10/8 (36; 18); 2024-25 9/4 (31; 16); 2025-26 10/1 (23; 13) | met, X closer |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 45 (45) | X 51%, N 49%, tie 0% of 45 | 20 (8 / 10) | 0.815 | 2020-21 4/5 (20; 11); 2021-22 4/5 (25; 9) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 132 (132) | X 55%, H 45%, tie 0% of 132 | 62 (30 / 23) | 0.41 | 2022-23 7/6 (43; 16); 2023-24 11/5 (35; 17); 2024-25 7/8 (30; 16); 2025-26 5/4 (24; 13) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 45 (45) | X 56%, H 44%, tie 0% of 45 | 20 (11 / 7) | 0.481 | 2020-21 6/3 (20; 11); 2021-22 5/4 (25; 9) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 133 (133) | X 58%, H 42%, tie 0% of 133 | 63 (35 / 21) | 0.0814 | 2022-23 8/5 (43; 16); 2023-24 13/5 (36; 18); 2024-25 7/7 (31; 16); 2025-26 7/4 (23; 13) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 45 (45) | X 58%, H 42%, tie 0% of 45 | 20 (12 / 7) | 0.359 | 2020-21 7/3 (20; 11); 2021-22 5/4 (25; 9) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 609 | 3.5 | H 2.4, -1.1, 0.1, +0.89; N 3.4, -0.1, 0.2, +0.87; X 2.9, -0.6, 0.2, +0.88 |
| all days | rule's cell | 2020-21 and 2021-22 | 285 | 2.5 | H 1.7, -0.8, 0.0, +0.90; N 2.4, -0.1, 0.2, +0.85; X 2.0, -0.4, 0.2, +0.88 |
| all days | nearest cell | 2022-23 to 2025-26 | 609 | 3.5 | H 2.3, -1.2, 0.1, +0.90; N 3.4, -0.1, 0.2, +0.87; X 2.8, -0.6, 0.3, +0.89 |
| all days | nearest cell | 2020-21 and 2021-22 | 285 | 2.5 | H 1.6, -0.9, 0.0, +0.90; N 2.4, -0.1, 0.2, +0.85; X 2.0, -0.5, 0.2, +0.88 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 190 | 9.3 | H 7.3, -2.0, 3.2, +0.69; N 10.1, +0.7, 3.3, +0.60; X 8.7, -0.7, 2.7, +0.70 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 69 | 8.3 | H 6.4, -1.9, 3.2, +0.71; N 8.6, +0.3, 2.7, +0.59; X 7.5, -0.8, 2.6, +0.68 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 192 | 9.3 | H 6.8, -2.5, 2.8, +0.70; N 10.0, +0.7, 3.4, +0.60; X 8.4, -0.9, 2.5, +0.71 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 69 | 8.3 | H 6.0, -2.3, 3.1, +0.72; N 8.6, +0.3, 2.7, +0.59; X 7.3, -1.0, 2.6, +0.69 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 132 | 11.3 | H 9.4, -1.9, 3.8, +0.55; N 12.7, +1.4, 3.6, +0.42; X 11.0, -0.3, 3.2, +0.55 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 45 | 10.3 | H 8.2, -2.1, 3.7, +0.66; N 11.2, +0.9, 3.5, +0.57; X 9.7, -0.6, 3.1, +0.65 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 133 | 11.2 | H 8.7, -2.5, 3.2, +0.59; N 12.6, +1.4, 3.6, +0.44; X 10.7, -0.5, 3.0, +0.59 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 45 | 10.3 | H 7.7, -2.5, 3.6, +0.68; N 11.2, +0.9, 3.5, +0.57; X 9.5, -0.8, 3.3, +0.68 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=399: fc mean 0.08; obs mean 0.58, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=117: fc mean 0.06; obs mean 0.12, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=202: fc mean 0.07; obs mean 0.45, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.50] | 20+ rows, 2025-26 not thin |
| 1–3 | n=68: fc mean 1.87; obs mean 4.83, median 3.50 [2.00, 7.12], 10th–90th [0.85, 10.30] | n=13 **thin**: fc mean 1.65; obs mean 2.54, median 2.50 [1.50, 3.50], 10th–90th n/a (under 30) | n=30: fc mean 1.90; obs mean 3.20, median 2.50 [1.50, 4.00], 10th–90th [1.00, 6.20] | description (2025-26 thin) |
| 3–6 | n=52: fc mean 4.49; obs mean 7.66, median 6.75 [4.00, 9.50], 10th–90th [3.00, 13.95] | n=11 **thin**: fc mean 4.83; obs mean 8.18, median 6.50 [4.25, 12.75], 10th–90th n/a (under 30) | n=25: fc mean 4.52; obs mean 6.44, median 6.00 [3.50, 8.50], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=52: fc mean 8.83; obs mean 11.11, median 10.00 [7.38, 14.12], 10th–90th [5.55, 18.00] | n=8 **thin**: fc mean 8.84; obs mean 11.75, median 12.00 [9.50, 13.38], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 8.21; obs mean 9.97, median 10.50 [4.62, 14.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=38: fc mean 16.33; obs mean 15.50, median 14.25 [11.75, 19.38], 10th–90th [8.55, 23.80] | n=3 | n=12 **thin**: fc mean 14.16; obs mean 16.71, median 16.75 [13.25, 19.38], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=90: hit 92% (83), bust 0% (0); reported 6"+ n=146: missed 23% (33) |
| 2025-26 | said 6"+ n=11 thin: hit 91% (10), bust 0% (0); reported 6"+ n=17 thin: missed 6% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=28: hit 82% (23), bust 4% (1); reported 6"+ n=45: missed 18% (8) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=359: fc mean 0.11; obs mean 0.40, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=109: fc mean 0.08; obs mean 0.09, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=177: fc mean 0.10; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=68: fc mean 2.07; obs mean 3.61, median 2.50 [1.00, 4.62], 10th–90th [0.00, 8.45] | n=6 **thin**: fc mean 2.25; obs mean 1.25, median 1.00 [0.62, 1.75], 10th–90th n/a (under 30) | n=42: fc mean 1.73; obs mean 2.26, median 1.50 [0.50, 2.88], 10th–90th [0.00, 6.90] | description (2025-26 thin) |
| 3–6 | n=55: fc mean 4.42; obs mean 5.32, median 4.00 [2.00, 7.00], 10th–90th [0.20, 10.60] | n=14 **thin**: fc mean 4.39; obs mean 3.54, median 1.75 [0.12, 3.25], 10th–90th n/a (under 30) | n=24: fc mean 4.28; obs mean 5.02, median 4.00 [2.50, 6.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=71: fc mean 8.55; obs mean 8.85, median 9.00 [5.25, 11.50], 10th–90th [3.00, 15.00] | n=14 **thin**: fc mean 8.08; obs mean 7.21, median 6.00 [4.00, 9.50], 10th–90th n/a (under 30) | n=26: fc mean 8.26; obs mean 7.58, median 8.00 [3.25, 10.75], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=56: fc mean 18.63; obs mean 14.52, median 14.00 [9.00, 19.00], 10th–90th [7.00, 22.50] | n=9 **thin**: fc mean 20.06; obs mean 12.33, median 12.50 [7.50, 14.50], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 17.10; obs mean 15.03, median 14.25 [10.88, 19.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=127: hit 83% (105), bust 2% (2); reported 6"+ n=146: missed 14% (21) |
| 2025-26 | said 6"+ n=23: hit 61% (14), bust 4% (1); reported 6"+ n=17 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=42: hit 71% (30), bust 14% (6); reported 6"+ n=45: missed 16% (7) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=367: fc mean 0.10; obs mean 0.43, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=110: fc mean 0.07; obs mean 0.09, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=193: fc mean 0.14; obs mean 0.35, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.40] | 20+ rows, 2025-26 not thin |
| 1–3 | n=77: fc mean 1.95; obs mean 3.22, median 2.00 [0.50, 4.00], 10th–90th [0.00, 8.00] | n=14 **thin**: fc mean 2.29; obs mean 1.43, median 1.00 [0.12, 2.00], 10th–90th n/a (under 30) | n=33: fc mean 1.97; obs mean 3.12, median 2.50 [1.50, 4.00], 10th–90th [1.00, 6.80] | description (2025-26 thin) |
| 3–6 | n=56: fc mean 4.44; obs mean 7.03, median 5.50 [3.88, 9.00], 10th–90th [2.50, 13.75] | n=13 **thin**: fc mean 4.70; obs mean 6.58, median 4.00 [3.00, 12.00], 10th–90th n/a (under 30) | n=21: fc mean 4.24; obs mean 5.10, median 4.00 [2.50, 7.50], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=64: fc mean 8.73; obs mean 9.98, median 9.50 [6.38, 13.00], 10th–90th [4.65, 16.85] | n=9 **thin**: fc mean 8.70; obs mean 9.17, median 9.50 [6.50, 12.50], 10th–90th n/a (under 30) | n=24: fc mean 7.70; obs mean 8.85, median 8.75 [5.38, 11.62], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=45: fc mean 17.29; obs mean 15.22, median 14.50 [11.50, 19.00], 10th–90th [7.50, 22.90] | n=6 **thin**: fc mean 18.32; obs mean 13.50, median 13.00 [8.50, 14.88], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 15.62; obs mean 15.57, median 15.50 [11.75, 19.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=109: hit 88% (96), bust 1% (1); reported 6"+ n=146: missed 16% (23) |
| 2025-26 | said 6"+ n=15 thin: hit 80% (12), bust 0% (0); reported 6"+ n=17 thin: missed 6% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=38: hit 76% (29), bust 5% (2); reported 6"+ n=45: missed 18% (8) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=406: fc mean 0.09; obs mean 0.62, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=121: fc mean 0.07; obs mean 0.20, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.50] | n=202: fc mean 0.07; obs mean 0.45, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.50] | 20+ rows, 2025-26 not thin |
| 1–3 | n=62: fc mean 1.88; obs mean 4.99, median 3.75 [2.00, 7.38], 10th–90th [0.55, 10.90] | n=9 **thin**: fc mean 1.58; obs mean 2.56, median 2.50 [2.50, 3.50], 10th–90th n/a (under 30) | n=33: fc mean 1.85; obs mean 3.32, median 2.50 [1.50, 4.00], 10th–90th [1.00, 7.60] | description (2025-26 thin) |
| 3–6 | n=52: fc mean 4.33; obs mean 8.03, median 7.00 [4.50, 9.88], 10th–90th [3.00, 15.35] | n=11 **thin**: fc mean 4.63; obs mean 8.86, median 6.50 [4.25, 13.75], 10th–90th n/a (under 30) | n=25: fc mean 4.32; obs mean 6.82, median 7.00 [4.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=53: fc mean 8.31; obs mean 10.30, median 9.50 [7.00, 13.00], 10th–90th [5.50, 15.80] | n=10 **thin**: fc mean 8.75; obs mean 10.45, median 10.50 [8.75, 12.88], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 8.26; obs mean 9.88, median 10.00 [5.00, 14.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=36: fc mean 15.72; obs mean 16.65, median 16.00 [12.88, 19.62], 10th–90th [9.75, 24.00] | n=1 | n=12 **thin**: fc mean 13.80; obs mean 17.46, median 17.75 [14.38, 19.38], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=89: hit 92% (82), bust 1% (1); reported 6"+ n=146: missed 22% (32) |
| 2025-26 | said 6"+ n=11 thin: hit 91% (10), bust 0% (0); reported 6"+ n=17 thin: missed 6% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=25: hit 84% (21), bust 0% (0); reported 6"+ n=45: missed 20% (9) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=359: fc mean 0.11; obs mean 0.40, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=109: fc mean 0.08; obs mean 0.09, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=177: fc mean 0.10; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=68: fc mean 2.07; obs mean 3.61, median 2.50 [1.00, 4.62], 10th–90th [0.00, 8.45] | n=6 **thin**: fc mean 2.25; obs mean 1.25, median 1.00 [0.62, 1.75], 10th–90th n/a (under 30) | n=42: fc mean 1.73; obs mean 2.26, median 1.50 [0.50, 2.88], 10th–90th [0.00, 6.90] | description (2025-26 thin) |
| 3–6 | n=55: fc mean 4.42; obs mean 5.32, median 4.00 [2.00, 7.00], 10th–90th [0.20, 10.60] | n=14 **thin**: fc mean 4.39; obs mean 3.54, median 1.75 [0.12, 3.25], 10th–90th n/a (under 30) | n=24: fc mean 4.28; obs mean 5.02, median 4.00 [2.50, 6.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=71: fc mean 8.55; obs mean 8.85, median 9.00 [5.25, 11.50], 10th–90th [3.00, 15.00] | n=14 **thin**: fc mean 8.08; obs mean 7.21, median 6.00 [4.00, 9.50], 10th–90th n/a (under 30) | n=26: fc mean 8.26; obs mean 7.58, median 8.00 [3.25, 10.75], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=56: fc mean 18.63; obs mean 14.52, median 14.00 [9.00, 19.00], 10th–90th [7.00, 22.50] | n=9 **thin**: fc mean 20.06; obs mean 12.33, median 12.50 [7.50, 14.50], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 17.10; obs mean 15.03, median 14.25 [10.88, 19.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=127: hit 83% (105), bust 2% (2); reported 6"+ n=146: missed 14% (21) |
| 2025-26 | said 6"+ n=23: hit 61% (14), bust 4% (1); reported 6"+ n=17 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=42: hit 71% (30), bust 14% (6); reported 6"+ n=45: missed 16% (7) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=367: fc mean 0.10; obs mean 0.43, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=110: fc mean 0.06; obs mean 0.09, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=192: fc mean 0.13; obs mean 0.35, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.45] | 20+ rows, 2025-26 not thin |
| 1–3 | n=80: fc mean 1.98; obs mean 3.17, median 2.25 [0.88, 4.00], 10th–90th [0.00, 7.55] | n=15 **thin**: fc mean 2.28; obs mean 1.43, median 1.00 [0.25, 2.00], 10th–90th n/a (under 30) | n=35: fc mean 1.91; obs mean 3.04, median 2.50 [1.50, 4.00], 10th–90th [1.00, 6.60] | description (2025-26 thin) |
| 3–6 | n=54: fc mean 4.45; obs mean 7.21, median 5.75 [4.00, 9.00], 10th–90th [2.65, 13.85] | n=12 **thin**: fc mean 4.69; obs mean 7.00, median 4.00 [3.00, 12.38], 10th–90th n/a (under 30) | n=20: fc mean 4.10; obs mean 5.22, median 4.25 [2.38, 7.62], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=63: fc mean 8.50; obs mean 9.95, median 9.50 [7.00, 12.50], 10th–90th [4.60, 16.00] | n=8 **thin**: fc mean 8.08; obs mean 8.75, median 9.00 [6.00, 10.38], 10th–90th n/a (under 30) | n=24: fc mean 7.39; obs mean 8.85, median 8.75 [5.38, 11.62], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=45: fc mean 16.84; obs mean 15.43, median 14.50 [12.50, 19.00], 10th–90th [7.50, 22.90] | n=7 **thin**: fc mean 16.85; obs mean 13.36, median 12.50 [9.50, 14.75], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 15.49; obs mean 15.57, median 15.50 [11.75, 19.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=108: hit 90% (97), bust 1% (1); reported 6"+ n=146: missed 15% (22) |
| 2025-26 | said 6"+ n=15 thin: hit 80% (12), bust 0% (0); reported 6"+ n=17 thin: missed 6% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=38: hit 76% (29), bust 5% (2); reported 6"+ n=45: missed 18% (8) |

#### W1: Jackson Hole

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 560 (133) | H 32%, N 38%, tie 29% of 560 | 171 (55 / 75) | 0.0953 | 2022-23 16/16 (136; 44); 2023-24 13/22 (143; 46); 2024-25 12/22 (141; 42); 2025-26 14/15 (140; 39) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 261 (56) | H 32%, N 32%, tie 36% of 261 | 86 (31 / 31) | 1 | 2020-21 19/15 (126; 45); 2021-22 12/16 (135; 41) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 560 (133) | H 35%, N 35%, tie 31% of 560 | 172 (64 / 67) | 0.861 | 2022-23 16/14 (136; 44); 2023-24 14/22 (143; 46); 2024-25 15/18 (141; 42); 2025-26 19/13 (140; 40) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 261 (56) | H 29%, N 35%, tie 36% of 261 | 88 (28 / 39) | 0.222 | 2020-21 17/20 (126; 47); 2021-22 11/19 (135; 41) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 560 (133) | X 36%, N 34%, tie 29% of 560 | 171 (64 / 65) | 1 | 2022-23 16/16 (136; 44); 2023-24 14/20 (143; 46); 2024-25 16/18 (141; 42); 2025-26 18/11 (140; 39) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 261 (56) | X 36%, N 28%, tie 36% of 261 | 86 (36 / 27) | 0.314 | 2020-21 22/12 (126; 45); 2021-22 14/15 (135; 41) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 560 (133) | X 38%, N 31%, tie 31% of 560 | 172 (69 / 60) | 0.481 | 2022-23 16/14 (136; 44); 2023-24 15/20 (143; 46); 2024-25 17/15 (141; 42); 2025-26 21/11 (140; 40) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 261 (56) | X 34%, N 30%, tie 36% of 261 | 88 (35 / 31) | 0.712 | 2020-21 21/15 (126; 47); 2021-22 14/16 (135; 41) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 560 (133) | X 42%, H 29%, tie 29% of 560 | 171 (86 / 47) | 0.000913 | 2022-23 19/14 (136; 44); 2023-24 23/12 (143; 46); 2024-25 25/11 (141; 42); 2025-26 19/10 (140; 39) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 261 (56) | X 34%, H 30%, tie 36% of 261 | 86 (36 / 26) | 0.253 | 2020-21 18/16 (126; 45); 2021-22 18/10 (135; 41) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 560 (133) | X 38%, H 31%, tie 31% of 560 | 172 (77 / 53) | 0.0433 | 2022-23 16/14 (136; 44); 2023-24 23/13 (143; 46); 2024-25 21/13 (141; 42); 2025-26 17/13 (140; 40) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 261 (56) | X 37%, H 27%, tie 36% of 261 | 88 (43 / 24) | 0.0271 | 2020-21 24/13 (126; 47); 2021-22 19/11 (135; 41) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 177 (37) | H 48%, N 52%, tie 0% of 177 | 63 (24 / 29) | 0.583 | 2022-23 9/8 (54; 18); 2023-24 5/7 (39; 16); 2024-25 5/9 (44; 16); 2025-26 5/5 (40; 13) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 73 (11) | H 37%, N 63%, tie 0% of 73 | 31 (10 / 20) | 0.0987 | 2020-21 6/11 (40; 18); 2021-22 4/9 (33; 13) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 171 (34) | H 54%, N 46%, tie 0% of 171 | 62 (31 / 25) | 0.504 | 2022-23 11/6 (54; 18); 2023-24 7/8 (37; 16); 2024-25 6/7 (42; 15); 2025-26 7/4 (38; 13) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 68 (9) | H 38%, N 62%, tie 0% of 68 | 29 (10 / 17) | 0.248 | 2020-21 6/11 (39; 18); 2021-22 4/6 (29; 11) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 177 (37) | X 58%, N 42%, tie 0% of 177 | 63 (35 / 18) | 0.027 | 2022-23 11/6 (54; 18); 2023-24 7/5 (39; 16); 2024-25 10/4 (44; 16); 2025-26 7/3 (40; 13) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 73 (11) | X 49%, N 51%, tie 0% of 73 | 31 (15 / 15) | 1 | 2020-21 8/9 (40; 18); 2021-22 7/6 (33; 13) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 171 (34) | X 63%, N 37%, tie 0% of 171 | 62 (35 / 17) | 0.0175 | 2022-23 12/5 (54; 18); 2023-24 8/6 (37; 16); 2024-25 7/4 (42; 15); 2025-26 8/2 (38; 13) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 68 (9) | X 53%, N 47%, tie 0% of 68 | 29 (15 / 11) | 0.557 | 2020-21 9/6 (39; 18); 2021-22 6/5 (29; 11) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 177 (37) | X 59%, H 41%, tie 0% of 177 | 63 (36 / 18) | 0.0198 | 2022-23 10/7 (54; 18); 2023-24 9/4 (39; 16); 2024-25 10/5 (44; 16); 2025-26 7/2 (40; 13) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 73 (11) | X 70%, H 30%, tie 0% of 73 | 31 (24 / 7) | 0.00333 | 2020-21 15/3 (40; 18); 2021-22 9/4 (33; 13) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 171 (34) | X 54%, H 46%, tie 0% of 171 | 62 (28 / 25) | 0.784 | 2022-23 7/10 (54; 18); 2023-24 8/6 (37; 16); 2024-25 8/5 (42; 15); 2025-26 5/4 (38; 13) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 68 (9) | X 69%, H 31%, tie 0% of 68 | 29 (21 / 6) | 0.00592 | 2020-21 15/3 (39; 18); 2021-22 6/3 (29; 11) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 103 (17) | H 49%, N 51%, tie 0% of 103 | 47 (18 / 22) | 0.636 | 2022-23 6/6 (28; 14); 2023-24 4/4 (19; 10); 2024-25 3/7 (31; 12); 2025-26 5/5 (25; 11) | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 40 (3) | H 40%, N 60%, tie 0% of 40 | 18 (7 / 8) | 1 | 2020-21 3/7 (23; 11); 2021-22 4/1 (17; 7) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 98 (17) | H 59%, N 41%, tie 0% of 98 | 45 (24 / 16) | 0.268 | 2022-23 9/4 (29; 14); 2023-24 5/2 (18; 9); 2024-25 4/7 (29; 11); 2025-26 6/3 (22; 11) | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 38 (2) | H 42%, N 58%, tie 0% of 38 | 17 (7 / 9) | 0.804 | 2020-21 3/8 (22; 11); 2021-22 4/1 (16; 6) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 103 (17) | X 60%, N 40%, tie 0% of 103 | 47 (25 / 15) | 0.154 | 2022-23 8/5 (28; 14); 2023-24 5/2 (19; 10); 2024-25 6/5 (31; 12); 2025-26 6/3 (25; 11) | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 40 (3) | X 50%, N 50%, tie 0% of 40 | 18 (10 / 7) | 0.629 | 2020-21 4/6 (23; 11); 2021-22 6/1 (17; 7) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 98 (17) | X 69%, N 31%, tie 0% of 98 | 45 (26 / 10) | 0.0113 | 2022-23 10/3 (29; 14); 2023-24 5/1 (18; 9); 2024-25 5/4 (29; 11); 2025-26 6/2 (22; 11) | met, X closer |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 38 (2) | X 53%, N 47%, tie 0% of 38 | 17 (10 / 6) | 0.454 | 2020-21 5/5 (22; 11); 2021-22 5/1 (16; 6) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 103 (17) | X 58%, H 42%, tie 0% of 103 | 47 (26 / 15) | 0.117 | 2022-23 7/5 (28; 14); 2023-24 5/3 (19; 10); 2024-25 8/3 (31; 12); 2025-26 6/4 (25; 11) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 40 (3) | X 65%, H 35%, tie 0% of 40 | 18 (9 / 5) | 0.424 | 2020-21 8/1 (23; 11); 2021-22 1/4 (17; 7) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 98 (17) | X 49%, H 51%, tie 0% of 98 | 45 (19 / 20) | 1 | 2022-23 4/7 (29; 14); 2023-24 3/5 (18; 9); 2024-25 7/4 (29; 11); 2025-26 5/4 (22; 11) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 38 (2) | X 66%, H 34%, tie 0% of 38 | 17 (11 / 4) | 0.118 | 2020-21 10/1 (22; 11); 2021-22 1/3 (16; 6) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 560 | 3.0 | H 2.7, -0.3, 0.5, +0.85; N 2.2, -0.7, 0.5, +0.86; X 2.5, -0.5, 0.5, +0.87 |
| all days | rule's cell | 2020-21 and 2021-22 | 261 | 2.7 | H 2.0, -0.7, 0.1, +0.84; N 1.9, -0.8, 0.3, +0.84; X 1.9, -0.8, 0.2, +0.85 |
| all days | nearest cell | 2022-23 to 2025-26 | 560 | 3.0 | H 2.4, -0.5, 0.5, +0.86; N 2.2, -0.7, 0.5, +0.86; X 2.3, -0.6, 0.5, +0.87 |
| all days | nearest cell | 2020-21 and 2021-22 | 261 | 2.7 | H 1.9, -0.8, 0.1, +0.84; N 1.9, -0.8, 0.3, +0.84; X 1.9, -0.8, 0.2, +0.84 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 177 | 7.5 | H 7.6, +0.1, 2.6, +0.51; N 6.2, -1.3, 2.2, +0.58; X 6.9, -0.6, 2.0, +0.59 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 73 | 8.1 | H 6.4, -1.7, 2.2, +0.65; N 6.0, -2.1, 1.8, +0.75; X 6.2, -1.9, 1.7, +0.78 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 171 | 7.6 | H 7.1, -0.5, 1.9, +0.55; N 6.4, -1.2, 2.3, +0.56; X 6.7, -0.9, 2.0, +0.60 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 68 | 8.5 | H 6.4, -2.2, 2.2, +0.66; N 6.3, -2.2, 1.8, +0.73; X 6.3, -2.2, 1.5, +0.77 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 103 | 9.1 | H 10.3, +1.2, 2.7, +0.44; N 8.3, -0.8, 2.6, +0.45; X 9.3, +0.2, 2.3, +0.50 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 40 | 11.2 | H 8.7, -2.5, 3.4, +0.28; N 8.1, -3.1, 2.5, +0.44; X 8.4, -2.8, 2.2, +0.43 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 98 | 9.5 | H 9.7, +0.2, 2.0, +0.46; N 8.6, -0.9, 2.7, +0.35; X 9.1, -0.4, 2.2, +0.46 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 38 | 11.5 | H 8.5, -3.0, 2.9, +0.31; N 8.3, -3.2, 2.8, +0.37; X 8.4, -3.1, 2.4, +0.41 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=320: fc mean 0.11; obs mean 0.51, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=89: fc mean 0.05; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=169: fc mean 0.07; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=80: fc mean 1.87; obs mean 3.39, median 3.00 [1.75, 4.00], 10th–90th [0.00, 7.00] | n=15 **thin**: fc mean 1.83; obs mean 2.27, median 2.00 [1.50, 3.00], 10th–90th n/a (under 30) | n=29: fc mean 1.77; obs mean 3.52, median 3.00 [2.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 3–6 | n=68: fc mean 4.43; obs mean 5.37, median 5.00 [3.00, 7.00], 10th–90th [2.00, 9.00] | n=15 **thin**: fc mean 4.45; obs mean 5.73, median 5.00 [3.00, 6.50], 10th–90th n/a (under 30) | n=32: fc mean 4.57; obs mean 6.84, median 5.50 [3.75, 7.50], 10th–90th [2.10, 14.00] | description (2025-26 thin) |
| 6–12 | n=59: fc mean 8.47; obs mean 7.75, median 7.00 [6.00, 10.00], 10th–90th [3.80, 12.00] | n=15 **thin**: fc mean 8.14; obs mean 6.33, median 6.00 [5.00, 7.00], 10th–90th n/a (under 30) | n=27: fc mean 9.29; obs mean 10.59, median 10.00 [7.00, 13.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=33: fc mean 15.61; obs mean 12.09, median 11.00 [9.00, 15.00], 10th–90th [5.20, 20.20] | n=6 **thin**: fc mean 16.69; obs mean 11.17, median 11.50 [8.50, 13.75], 10th–90th n/a (under 30) | n=4 | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=92: hit 80% (74), bust 7% (6); reported 6"+ n=124: missed 15% (19) |
| 2025-26 | said 6"+ n=21: hit 76% (16), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=31: hit 94% (29), bust 0% (0); reported 6"+ n=53: missed 15% (8) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=325: fc mean 0.14; obs mean 0.52, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=86: fc mean 0.11; obs mean 0.27, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=167: fc mean 0.14; obs mean 0.26, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=93: fc mean 1.93; obs mean 3.37, median 3.00 [2.00, 4.00], 10th–90th [1.00, 7.00] | n=21: fc mean 1.83; obs mean 2.67, median 2.00 [2.00, 3.00], 10th–90th n/a (under 30) | n=31: fc mean 1.84; obs mean 3.35, median 3.00 [1.00, 5.00], 10th–90th [0.00, 7.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=67: fc mean 4.31; obs mean 6.04, median 6.00 [3.50, 8.00], 10th–90th [2.00, 10.00] | n=15 **thin**: fc mean 4.59; obs mean 5.73, median 6.00 [4.00, 6.50], 10th–90th n/a (under 30) | n=32: fc mean 4.21; obs mean 5.75, median 5.00 [3.00, 7.00], 10th–90th [3.00, 11.90] | description (2025-26 thin) |
| 6–12 | n=58: fc mean 8.47; obs mean 9.33, median 9.00 [6.25, 11.00], 10th–90th [5.00, 14.30] | n=14 **thin**: fc mean 8.68; obs mean 7.64, median 7.00 [6.00, 8.75], 10th–90th n/a (under 30) | n=27: fc mean 8.42; obs mean 11.63, median 11.00 [7.50, 14.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=17 **thin**: fc mean 14.60; obs mean 13.47, median 12.00 [10.00, 15.00], 10th–90th n/a (under 30) | n=4 | n=4 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=75: hit 89% (67), bust 1% (1); reported 6"+ n=124: missed 16% (20) |
| 2025-26 | said 6"+ n=18 thin: hit 83% (15), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=31: hit 100% (31), bust 0% (0); reported 6"+ n=53: missed 15% (8) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=315: fc mean 0.14; obs mean 0.49, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=87: fc mean 0.12; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=167: fc mean 0.13; obs mean 0.25, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=90: fc mean 1.83; obs mean 2.89, median 3.00 [1.00, 4.00], 10th–90th [0.00, 6.00] | n=19 **thin**: fc mean 1.86; obs mean 2.47, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=33: fc mean 1.91; obs mean 3.21, median 3.00 [2.00, 4.00], 10th–90th [0.00, 6.80] | description (2025-26 thin) |
| 3–6 | n=72: fc mean 4.41; obs mean 6.00, median 6.00 [3.00, 8.00], 10th–90th [2.00, 10.00] | n=14 **thin**: fc mean 4.66; obs mean 5.57, median 5.50 [3.25, 6.00], 10th–90th n/a (under 30) | n=28: fc mean 4.46; obs mean 5.96, median 5.50 [4.00, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=63: fc mean 8.58; obs mean 8.73, median 9.00 [6.00, 10.00], 10th–90th [5.00, 13.00] | n=16 **thin**: fc mean 8.44; obs mean 7.12, median 7.00 [5.75, 8.25], 10th–90th n/a (under 30) | n=28: fc mean 8.30; obs mean 11.29, median 10.50 [7.75, 13.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=20: fc mean 15.45; obs mean 13.05, median 12.00 [10.00, 15.25], 10th–90th n/a (under 30) | n=4 | n=5 **thin**: fc mean 13.26; obs mean 15.20, median 15.00 [12.00, 16.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=83: hit 86% (71), bust 4% (3); reported 6"+ n=124: missed 12% (15) |
| 2025-26 | said 6"+ n=20: hit 80% (16), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=33: hit 97% (32), bust 0% (0); reported 6"+ n=53: missed 13% (7) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=331: fc mean 0.11; obs mean 0.58, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.00] | n=92: fc mean 0.07; obs mean 0.37, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.90] | n=175: fc mean 0.09; obs mean 0.35, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=77: fc mean 1.84; obs mean 3.49, median 3.00 [2.00, 4.00], 10th–90th [0.60, 7.40] | n=14 **thin**: fc mean 1.88; obs mean 2.71, median 2.50 [2.00, 3.75], 10th–90th n/a (under 30) | n=29: fc mean 1.84; obs mean 3.66, median 3.00 [2.00, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 3–6 | n=68: fc mean 4.35; obs mean 5.38, median 5.00 [3.00, 7.00], 10th–90th [2.00, 9.00] | n=17 **thin**: fc mean 4.60; obs mean 5.82, median 6.00 [3.00, 7.00], 10th–90th n/a (under 30) | n=26: fc mean 4.68; obs mean 6.85, median 6.00 [4.00, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=62: fc mean 8.55; obs mean 8.79, median 9.00 [6.25, 10.00], 10th–90th [5.00, 13.00] | n=12 **thin**: fc mean 7.84; obs mean 7.00, median 7.00 [5.75, 8.25], 10th–90th n/a (under 30) | n=27: fc mean 8.86; obs mean 11.37, median 10.00 [7.50, 13.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=22: fc mean 15.96; obs mean 12.86, median 12.00 [9.25, 14.75], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 15.56; obs mean 11.40, median 13.00 [8.00, 14.00], 10th–90th n/a (under 30) | n=4 | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=84: hit 87% (73), bust 5% (4); reported 6"+ n=124: missed 16% (20) |
| 2025-26 | said 6"+ n=17 thin: hit 82% (14), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=31: hit 97% (30), bust 0% (0); reported 6"+ n=53: missed 17% (9) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=325: fc mean 0.14; obs mean 0.52, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=86: fc mean 0.11; obs mean 0.27, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=167: fc mean 0.14; obs mean 0.26, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=93: fc mean 1.93; obs mean 3.37, median 3.00 [2.00, 4.00], 10th–90th [1.00, 7.00] | n=21: fc mean 1.83; obs mean 2.67, median 2.00 [2.00, 3.00], 10th–90th n/a (under 30) | n=31: fc mean 1.84; obs mean 3.35, median 3.00 [1.00, 5.00], 10th–90th [0.00, 7.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=67: fc mean 4.31; obs mean 6.04, median 6.00 [3.50, 8.00], 10th–90th [2.00, 10.00] | n=15 **thin**: fc mean 4.59; obs mean 5.73, median 6.00 [4.00, 6.50], 10th–90th n/a (under 30) | n=32: fc mean 4.21; obs mean 5.75, median 5.00 [3.00, 7.00], 10th–90th [3.00, 11.90] | description (2025-26 thin) |
| 6–12 | n=58: fc mean 8.47; obs mean 9.33, median 9.00 [6.25, 11.00], 10th–90th [5.00, 14.30] | n=14 **thin**: fc mean 8.68; obs mean 7.64, median 7.00 [6.00, 8.75], 10th–90th n/a (under 30) | n=27: fc mean 8.42; obs mean 11.63, median 11.00 [7.50, 14.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=17 **thin**: fc mean 14.60; obs mean 13.47, median 12.00 [10.00, 15.00], 10th–90th n/a (under 30) | n=4 | n=4 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=75: hit 89% (67), bust 1% (1); reported 6"+ n=124: missed 16% (20) |
| 2025-26 | said 6"+ n=18 thin: hit 83% (15), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=31: hit 100% (31), bust 0% (0); reported 6"+ n=53: missed 15% (8) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=323: fc mean 0.15; obs mean 0.50, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=89: fc mean 0.13; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=170: fc mean 0.13; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=90: fc mean 1.88; obs mean 3.27, median 3.00 [2.00, 4.00], 10th–90th [1.00, 7.00] | n=19 **thin**: fc mean 1.91; obs mean 2.42, median 2.00 [2.00, 3.00], 10th–90th n/a (under 30) | n=32: fc mean 1.89; obs mean 3.38, median 3.00 [2.00, 5.00], 10th–90th [0.00, 6.90] | description (2025-26 thin) |
| 3–6 | n=68: fc mean 4.38; obs mean 6.09, median 6.00 [4.00, 8.25], 10th–90th [2.00, 10.00] | n=12 **thin**: fc mean 4.58; obs mean 6.42, median 6.00 [5.00, 6.25], 10th–90th n/a (under 30) | n=27: fc mean 4.46; obs mean 6.07, median 6.00 [4.00, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=61: fc mean 8.48; obs mean 8.95, median 9.00 [7.00, 10.00], 10th–90th [5.00, 13.00] | n=17 **thin**: fc mean 8.28; obs mean 7.35, median 7.00 [6.00, 9.00], 10th–90th n/a (under 30) | n=27: fc mean 8.26; obs mean 11.52, median 11.00 [8.00, 13.50], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=18 **thin**: fc mean 15.17; obs mean 13.39, median 12.00 [10.25, 15.75], 10th–90th n/a (under 30) | n=3 | n=5 **thin**: fc mean 13.06; obs mean 15.20, median 15.00 [12.00, 16.00], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=79: hit 89% (70), bust 3% (2); reported 6"+ n=124: missed 14% (17) |
| 2025-26 | said 6"+ n=20: hit 85% (17), bust 0% (0); reported 6"+ n=24: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=32: hit 100% (32), bust 0% (0); reported 6"+ n=53: missed 13% (7) |

#### W1: Steamboat

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 572 (135) | H 40%, N 29%, tie 31% of 572 | 185 (81 / 49) | 0.00633 | 2022-23 18/20 (144; 52); 2023-24 14/12 (146; 43); 2024-25 19/11 (145; 42); 2025-26 30/6 (137; 48) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 265 (55) | H 41%, N 25%, tie 34% of 265 | 87 (46 / 19) | 0.00109 | 2020-21 22/10 (128; 42); 2021-22 24/9 (137; 45) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 572 (135) | H 41%, N 27%, tie 32% of 572 | 183 (88 / 45) | 0.000242 | 2022-23 22/18 (144; 52); 2023-24 16/12 (146; 43); 2024-25 20/8 (145; 40); 2025-26 30/7 (137; 48) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 265 (55) | H 38%, N 28%, tie 34% of 265 | 85 (44 / 19) | 0.00223 | 2020-21 21/9 (128; 42); 2021-22 23/10 (137; 43) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 572 (135) | X 42%, N 27%, tie 31% of 572 | 185 (86 / 42) | 0.000125 | 2022-23 19/19 (144; 52); 2023-24 14/10 (146; 43); 2024-25 22/8 (145; 42); 2025-26 31/5 (137; 48) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 265 (55) | X 43%, N 23%, tie 34% of 265 | 87 (47 / 17) | 0.000227 | 2020-21 22/9 (128; 42); 2021-22 25/8 (137; 45) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 572 (135) | X 44%, N 24%, tie 32% of 572 | 183 (97 / 34) | 3.32e-08 | 2022-23 22/16 (144; 52); 2023-24 20/7 (146; 43); 2024-25 23/5 (145; 40); 2025-26 32/6 (137; 48) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 265 (55) | X 43%, N 23%, tie 34% of 265 | 85 (48 / 18) | 0.000287 | 2020-21 23/9 (128; 42); 2021-22 25/9 (137; 43) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 572 (135) | X 32%, H 37%, tie 31% of 572 | 185 (55 / 78) | 0.056 | 2022-23 23/16 (144; 52); 2023-24 14/13 (146; 43); 2024-25 12/19 (145; 42); 2025-26 6/30 (137; 48) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 265 (55) | X 30%, H 37%, tie 34% of 265 | 87 (22 / 40) | 0.03 | 2020-21 11/18 (128; 42); 2021-22 11/22 (137; 45) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 572 (135) | X 31%, H 37%, tie 32% of 572 | 183 (49 / 82) | 0.00498 | 2022-23 19/20 (144; 52); 2023-24 13/14 (146; 43); 2024-25 10/18 (145; 40); 2025-26 7/30 (137; 48) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 265 (55) | X 31%, H 35%, tie 34% of 265 | 85 (23 / 39) | 0.0559 | 2020-21 10/18 (128; 42); 2021-22 13/21 (137; 43) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 199 (38) | H 57%, N 43%, tie 0% of 199 | 77 (39 / 27) | 0.175 | 2022-23 12/11 (64; 25); 2023-24 6/8 (48; 18); 2024-25 9/6 (53; 18); 2025-26 12/2 (34; 16) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 87 (12) | H 63%, N 37%, tie 0% of 87 | 33 (20 / 8) | 0.0357 | 2020-21 10/5 (47; 17); 2021-22 10/3 (40; 16) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 196 (36) | H 62%, N 38%, tie 0% of 196 | 77 (44 / 24) | 0.0205 | 2022-23 14/8 (63; 25); 2023-24 7/7 (47; 18); 2024-25 10/7 (52; 18); 2025-26 13/2 (34; 16) | met, H closer |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 86 (12) | H 56%, N 44%, tie 0% of 86 | 33 (16 / 12) | 0.572 | 2020-21 7/6 (47; 17); 2021-22 9/6 (39; 16) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 199 (38) | X 64%, N 36%, tie 0% of 199 | 77 (45 / 20) | 0.00263 | 2022-23 12/10 (64; 25); 2023-24 6/6 (48; 18); 2024-25 14/4 (53; 18); 2025-26 13/0 (34; 16) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 87 (12) | X 69%, N 31%, tie 0% of 87 | 33 (21 / 6) | 0.00592 | 2020-21 10/4 (47; 17); 2021-22 11/2 (40; 16) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 196 (36) | X 70%, N 30%, tie 0% of 196 | 77 (52 / 16) | 1.41e-05 | 2022-23 14/7 (63; 25); 2023-24 9/5 (47; 18); 2024-25 14/4 (52; 18); 2025-26 15/0 (34; 16) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 86 (12) | X 66%, N 34%, tie 0% of 86 | 33 (21 / 8) | 0.0241 | 2020-21 10/4 (47; 17); 2021-22 11/4 (39; 16) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 199 (38) | X 48%, H 52%, tie 0% of 199 | 77 (31 / 34) | 0.804 | 2022-23 13/10 (64; 25); 2023-24 9/3 (48; 18); 2024-25 7/9 (53; 18); 2025-26 2/12 (34; 16) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 87 (12) | X 48%, H 52%, tie 0% of 87 | 33 (13 / 14) | 1 | 2020-21 7/6 (47; 17); 2021-22 6/8 (40; 16) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 196 (36) | X 46%, H 54%, tie 0% of 196 | 77 (31 / 38) | 0.47 | 2022-23 11/13 (63; 25); 2023-24 9/5 (47; 18); 2024-25 9/7 (52; 18); 2025-26 2/13 (34; 16) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 86 (12) | X 56%, H 44%, tie 0% of 86 | 33 (16 / 10) | 0.327 | 2020-21 7/5 (47; 17); 2021-22 9/5 (39; 16) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 115 (20) | H 55%, N 45%, tie 0% of 115 | 61 (28 / 26) | 0.892 | 2022-23 7/11 (38; 20); 2023-24 5/6 (30; 14); 2024-25 7/6 (26; 13); 2025-26 9/3 (21; 14) | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 49 (5) | H 63%, N 37%, tie 0% of 49 | 21 (12 / 6) | 0.238 | 2020-21 6/4 (25; 11); 2021-22 6/2 (24; 10) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 113 (20) | H 62%, N 38%, tie 0% of 113 | 60 (33 / 24) | 0.289 | 2022-23 8/10 (37; 19); 2023-24 7/6 (29; 14); 2024-25 7/6 (26; 13); 2025-26 11/2 (21; 14) | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 46 (4) | H 61%, N 39%, tie 0% of 46 | 20 (10 / 7) | 0.629 | 2020-21 6/4 (23; 11); 2021-22 4/3 (23; 9) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 115 (20) | X 59%, N 41%, tie 0% of 115 | 61 (32 / 22) | 0.22 | 2022-23 9/10 (38; 20); 2023-24 6/4 (30; 14); 2024-25 8/5 (26; 13); 2025-26 9/3 (21; 14) | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 49 (5) | X 65%, N 35%, tie 0% of 49 | 21 (12 / 6) | 0.238 | 2020-21 6/4 (25; 11); 2021-22 6/2 (24; 10) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 113 (20) | X 68%, N 32%, tie 0% of 113 | 60 (39 / 18) | 0.00751 | 2022-23 9/9 (37; 19); 2023-24 10/3 (29; 14); 2024-25 8/5 (26; 13); 2025-26 12/1 (21; 14) | met, X closer |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 46 (4) | X 67%, N 33%, tie 0% of 46 | 20 (12 / 6) | 0.238 | 2020-21 7/4 (23; 11); 2021-22 5/2 (23; 9) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 115 (20) | X 48%, H 52%, tie 0% of 115 | 61 (28 / 25) | 0.784 | 2022-23 11/6 (38; 20); 2023-24 7/4 (30; 14); 2024-25 6/7 (26; 13); 2025-26 4/8 (21; 14) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 49 (5) | X 47%, H 53%, tie 0% of 49 | 21 (10 / 8) | 0.815 | 2020-21 4/5 (25; 11); 2021-22 6/3 (24; 10) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 113 (20) | X 45%, H 55%, tie 0% of 113 | 60 (30 / 27) | 0.791 | 2022-23 12/7 (37; 19); 2023-24 8/4 (29; 14); 2024-25 7/6 (26; 13); 2025-26 3/10 (21; 14) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 46 (4) | X 52%, H 48%, tie 0% of 46 | 20 (11 / 7) | 0.481 | 2020-21 4/6 (23; 11); 2021-22 7/1 (23; 9) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 572 | 2.1 | H 2.3, +0.2, 0.2, +0.85; N 2.9, +0.8, 0.6, +0.82; X 2.6, +0.5, 0.4, +0.85 |
| all days | rule's cell | 2020-21 and 2021-22 | 265 | 1.8 | H 1.8, +0.1, 0.0, +0.86; N 2.7, +0.9, 0.4, +0.81; X 2.3, +0.5, 0.3, +0.84 |
| all days | nearest cell | 2022-23 to 2025-26 | 572 | 2.1 | H 2.1, -0.0, 0.2, +0.85; N 2.9, +0.8, 0.6, +0.82; X 2.5, +0.4, 0.4, +0.85 |
| all days | nearest cell | 2020-21 and 2021-22 | 265 | 1.8 | H 1.6, -0.2, 0.0, +0.87; N 2.7, +0.9, 0.4, +0.81; X 2.2, +0.4, 0.2, +0.84 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 199 | 5.3 | H 6.3, +1.1, 1.9, +0.69; N 7.5, +2.2, 2.7, +0.58; X 6.9, +1.7, 2.1, +0.71 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 87 | 4.8 | H 5.2, +0.5, 2.0, +0.60; N 7.3, +2.6, 2.5, +0.59; X 6.3, +1.5, 2.2, +0.67 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 196 | 5.3 | H 5.7, +0.4, 1.7, +0.70; N 7.6, +2.3, 2.7, +0.58; X 6.6, +1.3, 2.0, +0.72 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 86 | 4.8 | H 4.5, -0.3, 2.0, +0.62; N 7.4, +2.6, 2.6, +0.59; X 6.0, +1.2, 2.0, +0.68 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 115 | 6.8 | H 9.1, +2.3, 2.6, +0.56; N 9.9, +3.1, 3.5, +0.46; X 9.5, +2.7, 3.0, +0.59 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 49 | 6.3 | H 7.7, +1.4, 2.4, +0.43; N 9.9, +3.6, 3.5, +0.52; X 8.8, +2.5, 3.1, +0.56 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 113 | 6.8 | H 8.2, +1.3, 1.9, +0.56; N 10.1, +3.2, 3.6, +0.45; X 9.1, +2.3, 2.6, +0.60 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 46 | 6.4 | H 6.7, +0.3, 2.6, +0.48; N 10.2, +3.8, 3.6, +0.53; X 8.4, +2.1, 2.8, +0.57 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=369: fc mean 0.12; obs mean 0.42, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=106: fc mean 0.11; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=176: fc mean 0.09; obs mean 0.24, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=62: fc mean 1.90; obs mean 2.47, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=11 **thin**: fc mean 1.96; obs mean 1.55, median 2.00 [0.00, 2.50], 10th–90th n/a (under 30) | n=35: fc mean 1.85; obs mean 3.31, median 3.00 [1.50, 4.00], 10th–90th [1.00, 5.60] | description (2025-26 thin) |
| 3–6 | n=53: fc mean 4.46; obs mean 4.58, median 4.00 [3.00, 5.00], 10th–90th [1.00, 9.60] | n=9 **thin**: fc mean 4.67; obs mean 4.78, median 4.00 [4.00, 5.00], 10th–90th n/a (under 30) | n=25: fc mean 4.38; obs mean 3.92, median 4.00 [2.00, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=62: fc mean 8.63; obs mean 6.82, median 7.00 [5.00, 8.00], 10th–90th [3.00, 11.00] | n=7 **thin**: fc mean 8.88; obs mean 6.14, median 6.00 [5.00, 7.50], 10th–90th n/a (under 30) | n=25: fc mean 8.76; obs mean 6.60, median 6.00 [4.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=26: fc mean 15.73; obs mean 9.12, median 9.50 [7.25, 11.00], 10th–90th n/a (under 30) | n=4 | n=4 | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=88: hit 76% (67), bust 6% (5); reported 6"+ n=84: missed 5% (4) |
| 2025-26 | said 6"+ n=11 thin: hit 82% (9), bust 0% (0); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=29: hit 66% (19), bust 10% (3); reported 6"+ n=31: missed 13% (4) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=313: fc mean 0.14; obs mean 0.21, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=86: fc mean 0.13; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=143: fc mean 0.12; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=72: fc mean 1.92; obs mean 1.65, median 1.00 [0.00, 3.00], 10th–90th [0.00, 4.00] | n=17 **thin**: fc mean 1.80; obs mean 0.88, median 0.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=38: fc mean 1.80; obs mean 1.08, median 0.50 [0.00, 2.00], 10th–90th [0.00, 3.00] | description (2025-26 thin) |
| 3–6 | n=86: fc mean 4.47; obs mean 3.76, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=16 **thin**: fc mean 4.72; obs mean 3.00, median 2.50 [0.75, 4.00], 10th–90th n/a (under 30) | n=41: fc mean 4.32; obs mean 3.00, median 3.00 [1.00, 4.00], 10th–90th [1.00, 6.00] | description (2025-26 thin) |
| 6–12 | n=74: fc mean 8.54; obs mean 6.19, median 6.00 [3.25, 8.00], 10th–90th [2.00, 11.00] | n=14 **thin**: fc mean 8.34; obs mean 4.79, median 4.00 [3.00, 5.75], 10th–90th n/a (under 30) | n=34: fc mean 8.59; obs mean 5.41, median 6.00 [3.25, 7.00], 10th–90th [1.00, 9.70] | description (2025-26 thin) |
| >= 12 | n=27: fc mean 16.74; obs mean 9.00, median 9.00 [6.00, 11.50], 10th–90th n/a (under 30) | n=4 | n=9 **thin**: fc mean 18.14; obs mean 11.00, median 10.00 [8.00, 14.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=101: hit 65% (66), bust 11% (11); reported 6"+ n=84: missed 2% (2) |
| 2025-26 | said 6"+ n=18 thin: hit 39% (7), bust 17% (3); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=43: hit 60% (26), bust 19% (8); reported 6"+ n=31: missed 0% (0) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=328: fc mean 0.14; obs mean 0.26, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=93: fc mean 0.14; obs mean 0.25, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.80] | n=154: fc mean 0.14; obs mean 0.14, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=80: fc mean 1.96; obs mean 1.84, median 2.00 [0.00, 3.00], 10th–90th [0.00, 4.00] | n=15 **thin**: fc mean 1.84; obs mean 0.80, median 0.00 [0.00, 1.50], 10th–90th n/a (under 30) | n=45: fc mean 1.95; obs mean 1.82, median 2.00 [0.00, 3.00], 10th–90th [0.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=70: fc mean 4.33; obs mean 4.03, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.10] | n=13 **thin**: fc mean 4.27; obs mean 2.38, median 2.00 [2.00, 4.00], 10th–90th n/a (under 30) | n=26: fc mean 4.29; obs mean 3.73, median 4.00 [1.25, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=70: fc mean 8.64; obs mean 6.66, median 6.00 [5.00, 8.00], 10th–90th [3.00, 11.00] | n=12 **thin**: fc mean 7.60; obs mean 6.08, median 5.50 [4.00, 6.75], 10th–90th n/a (under 30) | n=32: fc mean 7.63; obs mean 5.62, median 6.00 [3.75, 7.00], 10th–90th [2.00, 9.00] | description (2025-26 thin) |
| >= 12 | n=24: fc mean 15.94; obs mean 9.62, median 10.00 [8.00, 11.25], 10th–90th n/a (under 30) | n=4 | n=8 **thin**: fc mean 17.32; obs mean 11.50, median 10.00 [8.75, 15.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=94: hit 73% (69), bust 4% (4); reported 6"+ n=84: missed 1% (1) |
| 2025-26 | said 6"+ n=16 thin: hit 62% (10), bust 0% (0); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=40: hit 65% (26), bust 12% (5); reported 6"+ n=31: missed 3% (1) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=382: fc mean 0.12; obs mean 0.48, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=108: fc mean 0.09; obs mean 0.36, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=181: fc mean 0.09; obs mean 0.32, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=55: fc mean 1.88; obs mean 2.64, median 2.00 [1.00, 3.50], 10th–90th [0.00, 5.00] | n=10 **thin**: fc mean 1.95; obs mean 1.80, median 2.00 [0.25, 2.75], 10th–90th n/a (under 30) | n=34: fc mean 1.80; obs mean 3.18, median 3.00 [2.00, 4.00], 10th–90th [1.00, 5.00] | description (2025-26 thin) |
| 3–6 | n=55: fc mean 4.28; obs mean 4.85, median 4.00 [3.00, 6.00], 10th–90th [1.00, 9.20] | n=10 **thin**: fc mean 4.37; obs mean 5.10, median 4.50 [4.00, 5.75], 10th–90th n/a (under 30) | n=28: fc mean 4.24; obs mean 4.64, median 5.00 [2.75, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=61: fc mean 8.33; obs mean 7.15, median 7.00 [5.00, 9.00], 10th–90th [3.00, 11.00] | n=7 **thin**: fc mean 9.02; obs mean 6.86, median 6.00 [5.00, 9.00], 10th–90th n/a (under 30) | n=18 **thin**: fc mean 8.53; obs mean 7.00, median 6.50 [4.25, 8.75], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=19 **thin**: fc mean 15.66; obs mean 9.42, median 10.00 [8.50, 11.50], 10th–90th n/a (under 30) | n=2 | n=4 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=80: hit 76% (61), bust 5% (4); reported 6"+ n=84: missed 6% (5) |
| 2025-26 | said 6"+ n=9 thin: hit 78% (7), bust 0% (0); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=22: hit 73% (16), bust 9% (2); reported 6"+ n=31: missed 13% (4) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=313: fc mean 0.14; obs mean 0.21, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=86: fc mean 0.13; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=143: fc mean 0.12; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=72: fc mean 1.92; obs mean 1.65, median 1.00 [0.00, 3.00], 10th–90th [0.00, 4.00] | n=17 **thin**: fc mean 1.80; obs mean 0.88, median 0.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=38: fc mean 1.80; obs mean 1.08, median 0.50 [0.00, 2.00], 10th–90th [0.00, 3.00] | description (2025-26 thin) |
| 3–6 | n=86: fc mean 4.47; obs mean 3.76, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=16 **thin**: fc mean 4.72; obs mean 3.00, median 2.50 [0.75, 4.00], 10th–90th n/a (under 30) | n=41: fc mean 4.32; obs mean 3.00, median 3.00 [1.00, 4.00], 10th–90th [1.00, 6.00] | description (2025-26 thin) |
| 6–12 | n=74: fc mean 8.54; obs mean 6.19, median 6.00 [3.25, 8.00], 10th–90th [2.00, 11.00] | n=14 **thin**: fc mean 8.34; obs mean 4.79, median 4.00 [3.00, 5.75], 10th–90th n/a (under 30) | n=34: fc mean 8.59; obs mean 5.41, median 6.00 [3.25, 7.00], 10th–90th [1.00, 9.70] | description (2025-26 thin) |
| >= 12 | n=27: fc mean 16.74; obs mean 9.00, median 9.00 [6.00, 11.50], 10th–90th n/a (under 30) | n=4 | n=9 **thin**: fc mean 18.14; obs mean 11.00, median 10.00 [8.00, 14.00], 10th–90th n/a (under 30) | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=101: hit 65% (66), bust 11% (11); reported 6"+ n=84: missed 2% (2) |
| 2025-26 | said 6"+ n=18 thin: hit 39% (7), bust 17% (3); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=43: hit 60% (26), bust 19% (8); reported 6"+ n=31: missed 0% (0) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=330: fc mean 0.14; obs mean 0.27, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=93: fc mean 0.13; obs mean 0.25, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.80] | n=156: fc mean 0.15; obs mean 0.14, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=87: fc mean 1.98; obs mean 2.03, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=17 **thin**: fc mean 1.87; obs mean 0.94, median 0.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=46: fc mean 1.99; obs mean 1.91, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=67: fc mean 4.42; obs mean 4.04, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=13 **thin**: fc mean 4.57; obs mean 2.69, median 3.00 [2.00, 4.00], 10th–90th n/a (under 30) | n=30: fc mean 4.48; obs mean 3.93, median 3.50 [2.00, 5.00], 10th–90th [1.00, 9.00] | description (2025-26 thin) |
| 6–12 | n=70: fc mean 8.68; obs mean 7.13, median 7.00 [5.00, 8.75], 10th–90th [3.00, 11.00] | n=12 **thin**: fc mean 7.90; obs mean 6.83, median 6.00 [5.00, 9.00], 10th–90th n/a (under 30) | n=28: fc mean 8.04; obs mean 6.21, median 6.00 [5.00, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=18 **thin**: fc mean 16.42; obs mean 9.72, median 10.00 [9.00, 12.00], 10th–90th n/a (under 30) | n=2 | n=5 **thin**: fc mean 19.27; obs mean 14.00, median 14.00 [10.00, 18.00], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=88: hit 75% (66), bust 3% (3); reported 6"+ n=84: missed 4% (3) |
| 2025-26 | said 6"+ n=14 thin: hit 71% (10), bust 0% (0); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=33: hit 73% (24), bust 6% (2); reported 6"+ n=31: missed 3% (1) |

#### W1: Arapahoe Basin

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 544 (128) | H 33%, N 34%, tie 33% of 544 | 225 (74 / 83) | 0.523 | 2022-23 20/28 (130; 63); 2023-24 15/25 (116; 55); 2024-25 18/19 (148; 55); 2025-26 21/11 (150; 52) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (60) | H 35%, N 29%, tie 35% of 272 | 104 (42 / 35) | 0.494 | 2020-21 23/13 (125; 49); 2021-22 19/22 (147; 55) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 544 (128) | H 34%, N 33%, tie 34% of 544 | 225 (74 / 76) | 0.935 | 2022-23 22/26 (130; 63); 2023-24 12/24 (116; 55); 2024-25 19/15 (148; 55); 2025-26 21/11 (150; 52) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 272 (60) | H 37%, N 26%, tie 36% of 272 | 107 (47 / 33) | 0.146 | 2020-21 26/10 (125; 50); 2021-22 21/23 (147; 57) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 544 (128) | X 35%, N 32%, tie 33% of 544 | 225 (80 / 77) | 0.873 | 2022-23 21/27 (130; 63); 2023-24 16/24 (116; 55); 2024-25 20/17 (148; 55); 2025-26 23/9 (150; 52) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (60) | X 36%, N 29%, tie 35% of 272 | 104 (43 / 34) | 0.362 | 2020-21 24/12 (125; 49); 2021-22 19/22 (147; 55) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 544 (128) | X 36%, N 31%, tie 34% of 544 | 225 (80 / 71) | 0.515 | 2022-23 23/25 (130; 63); 2023-24 13/23 (116; 55); 2024-25 20/14 (148; 55); 2025-26 24/9 (150; 52) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 272 (60) | X 39%, N 24%, tie 36% of 272 | 107 (51 / 28) | 0.0128 | 2020-21 28/9 (125; 50); 2021-22 23/19 (147; 57) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 544 (128) | X 38%, H 30%, tie 33% of 544 | 225 (90 / 68) | 0.0945 | 2022-23 29/19 (130; 63); 2023-24 26/13 (116; 55); 2024-25 21/17 (148; 55); 2025-26 14/19 (150; 52) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 272 (60) | X 33%, H 32%, tie 35% of 272 | 104 (42 / 36) | 0.572 | 2020-21 15/21 (125; 49); 2021-22 27/15 (147; 55) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 544 (128) | X 35%, H 31%, tie 34% of 544 | 225 (83 / 65) | 0.162 | 2022-23 26/21 (130; 63); 2023-24 24/11 (116; 55); 2024-25 18/15 (148; 55); 2025-26 15/18 (150; 52) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 272 (60) | X 28%, H 35%, tie 36% of 272 | 107 (36 / 44) | 0.434 | 2020-21 12/24 (125; 50); 2021-22 24/20 (147; 57) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 121 (27) | H 41%, N 59%, tie 0% of 121 | 70 (21 / 38) | 0.0363 | 2022-23 5/12 (36; 20); 2023-24 3/14 (28; 19); 2024-25 5/7 (30; 14); 2025-26 8/5 (27; 17) | not met: a season that counts votes the other way |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 58 (18) | H 45%, N 55%, tie 0% of 58 | 35 (15 / 16) | 1 | 2020-21 8/9 (27; 18); 2021-22 7/7 (31; 17) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 113 (24) | H 47%, N 53%, tie 0% of 113 | 67 (23 / 34) | 0.185 | 2022-23 6/11 (30; 19); 2023-24 0/12 (26; 17); 2024-25 9/4 (30; 14); 2025-26 8/7 (27; 17) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 49 (17) | H 55%, N 45%, tie 0% of 49 | 31 (17 / 12) | 0.458 | 2020-21 7/8 (21; 15); 2021-22 10/4 (28; 16) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 121 (27) | X 46%, N 54%, tie 0% of 121 | 70 (25 / 34) | 0.298 | 2022-23 7/11 (36; 20); 2023-24 4/13 (28; 19); 2024-25 6/6 (30; 14); 2025-26 8/4 (27; 17) | not met: P not under 0.05 |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 58 (18) | X 45%, N 55%, tie 0% of 58 | 35 (15 / 16) | 1 | 2020-21 8/9 (27; 18); 2021-22 7/7 (31; 17) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 113 (24) | X 52%, N 48%, tie 0% of 113 | 67 (27 / 30) | 0.791 | 2022-23 7/10 (30; 19); 2023-24 1/11 (26; 17); 2024-25 9/4 (30; 14); 2025-26 10/5 (27; 17) | not met: P not under 0.05 |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 49 (17) | X 63%, N 37%, tie 0% of 49 | 31 (19 / 9) | 0.0872 | 2020-21 8/7 (21; 15); 2021-22 11/2 (28; 16) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 121 (27) | X 64%, H 36%, tie 0% of 121 | 70 (42 / 18) | 0.00267 | 2022-23 13/4 (36; 20); 2023-24 15/3 (28; 19); 2024-25 8/5 (30; 14); 2025-26 6/6 (27; 17) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 58 (18) | X 62%, H 38%, tie 0% of 58 | 35 (20 / 12) | 0.215 | 2020-21 9/8 (27; 18); 2021-22 11/4 (31; 17) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 113 (24) | X 59%, H 41%, tie 0% of 113 | 67 (39 / 18) | 0.00751 | 2022-23 12/5 (30; 19); 2023-24 12/0 (26; 17); 2024-25 7/6 (30; 14); 2025-26 8/7 (27; 17) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 49 (17) | X 47%, H 53%, tie 0% of 49 | 31 (13 / 16) | 0.711 | 2020-21 8/7 (21; 15); 2021-22 5/9 (28; 16) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 47 (11) | H 32%, N 68%, tie 0% of 47 | 37 (10 / 23) | 0.0351 | 2022-23 1/8 (9; 9) x; 2023-24 2/8 (12; 10); 2024-25 5/3 (15; 10); 2025-26 2/4 (11; 8) | not met: a season that counts votes the other way |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 21 (6) | H 24%, N 76%, tie 0% of 21 | 15 (2 / 11) | 0.0225 | 2020-21 1/6 (11; 8); 2021-22 1/5 (10; 7) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 41 (11) | H 39%, N 61%, tie 0% of 41 | 35 (13 / 20) | 0.296 | 2022-23 2/5 (7; 7) x; 2023-24 1/8 (11; 10); 2024-25 7/3 (13; 10); 2025-26 3/4 (10; 8) | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 16 thin (6) | H 44%, N 56%, tie 0% of 16 | 12 (3 / 7) | 0.344 | 2020-21 1/4 (7; 6); 2021-22 2/3 (9; 6) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 47 (11) | X 40%, N 60%, tie 0% of 47 | 37 (13 / 19) | 0.377 | 2022-23 3/6 (9; 9) x; 2023-24 3/7 (12; 10); 2024-25 5/3 (15; 10); 2025-26 2/3 (11; 8) | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 21 (6) | X 24%, N 76%, tie 0% of 21 | 15 (2 / 11) | 0.0225 | 2020-21 1/6 (11; 8); 2021-22 1/5 (10; 7) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 41 (11) | X 46%, N 54%, tie 0% of 41 | 35 (16 / 17) | 1 | 2022-23 3/4 (7; 7) x; 2023-24 2/7 (11; 10); 2024-25 7/3 (13; 10); 2025-26 4/3 (10; 8) | not met: P not under 0.05 |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 16 thin (6) | X 50%, N 50%, tie 0% of 16 | 12 (4 / 7) | 0.549 | 2020-21 1/4 (7; 6); 2021-22 3/3 (9; 6) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 47 (11) | X 74%, H 26%, tie 0% of 47 | 37 (25 / 9) | 0.00904 | 2022-23 8/1 (9; 9) x; 2023-24 9/1 (12; 10); 2024-25 4/5 (15; 10); 2025-26 4/2 (11; 8) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 21 (6) | X 76%, H 24%, tie 0% of 21 | 15 (11 / 2) | 0.0225 | 2020-21 6/1 (11; 8); 2021-22 5/1 (10; 7) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 41 (11) | X 66%, H 34%, tie 0% of 41 | 35 (22 / 11) | 0.0801 | 2022-23 6/1 (7; 7) x; 2023-24 8/1 (11; 10); 2024-25 4/6 (13; 10); 2025-26 4/3 (10; 8) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 16 thin (6) | X 56%, H 44%, tie 0% of 16 | 12 (7 / 3) | 0.344 | 2020-21 4/1 (7; 6); 2021-22 3/2 (9; 6) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 544 | 1.3 | H 1.6, +0.3, 0.2, +0.82; N 1.4, +0.1, 0.3, +0.77; X 1.5, +0.2, 0.3, +0.81 |
| all days | rule's cell | 2020-21 and 2021-22 | 272 | 1.0 | H 1.5, +0.4, 0.1, +0.79; N 1.4, +0.3, 0.2, +0.74; X 1.4, +0.4, 0.2, +0.79 |
| all days | nearest cell | 2022-23 to 2025-26 | 544 | 1.3 | H 1.3, +0.0, 0.2, +0.81; N 1.4, +0.1, 0.3, +0.77; X 1.3, +0.1, 0.3, +0.80 |
| all days | nearest cell | 2020-21 and 2021-22 | 272 | 1.0 | H 1.2, +0.1, 0.1, +0.80; N 1.4, +0.3, 0.2, +0.74; X 1.3, +0.2, 0.2, +0.79 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 121 | 4.0 | H 5.7, +1.8, 2.4, +0.52; N 4.7, +0.7, 1.9, +0.44; X 5.2, +1.3, 2.0, +0.57 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 58 | 3.1 | H 5.4, +2.2, 2.3, +0.43; N 4.8, +1.7, 1.8, +0.50; X 5.1, +2.0, 2.1, +0.52 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 113 | 4.1 | H 5.0, +0.9, 2.3, +0.50; N 4.9, +0.8, 1.9, +0.45; X 4.9, +0.9, 1.8, +0.58 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 49 | 3.4 | H 4.7, +1.3, 2.0, +0.43; N 5.3, +2.0, 2.1, +0.48; X 5.0, +1.6, 2.1, +0.53 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 47 | 5.8 | H 8.6, +2.9, 3.4, +0.38; N 6.9, +1.2, 2.3, +0.36; X 7.8, +2.0, 2.4, +0.45 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 21 | 4.3 | H 8.6, +4.3, 4.1, +0.41; N 7.0, +2.7, 2.7, +0.52; X 7.8, +3.5, 3.6, +0.57 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 41 | 6.1 | H 7.5, +1.4, 2.8, +0.36; N 7.4, +1.3, 2.6, +0.32; X 7.4, +1.4, 2.8, +0.44 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 16 | 4.4 | H 7.6, +3.1, 3.5, +0.60; N 7.6, +3.2, 2.8, +0.63; X 7.6, +3.2, 3.0, +0.66 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=359: fc mean 0.13; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=115: fc mean 0.12; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=179: fc mean 0.12; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=79: fc mean 1.91; obs mean 1.82, median 2.00 [1.00, 2.00], 10th–90th [0.00, 3.00] | n=15 **thin**: fc mean 1.86; obs mean 1.73, median 2.00 [1.00, 2.50], 10th–90th n/a (under 30) | n=47: fc mean 1.82; obs mean 1.66, median 1.00 [1.00, 2.00], 10th–90th [0.00, 3.00] | description (2025-26 thin) |
| 3–6 | n=68: fc mean 4.46; obs mean 3.19, median 2.00 [1.75, 4.25], 10th–90th [1.00, 6.30] | n=11 **thin**: fc mean 4.50; obs mean 2.73, median 2.00 [1.00, 3.50], 10th–90th n/a (under 30) | n=29: fc mean 4.14; obs mean 2.66, median 2.00 [1.00, 4.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=31: fc mean 8.10; obs mean 5.39, median 5.00 [3.00, 6.50], 10th–90th [2.00, 10.00] | n=8 **thin**: fc mean 8.13; obs mean 5.75, median 5.50 [2.00, 8.25], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 7.55; obs mean 3.64, median 3.00 [2.00, 4.50], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=7 **thin**: fc mean 15.61; obs mean 8.57, median 7.00 [6.50, 11.00], 10th–90th n/a (under 30) | n=1 | n=6 **thin**: fc mean 14.57; obs mean 6.50, median 6.00 [6.00, 6.75], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=38: hit 42% (16), bust 11% (4); reported 6"+ n=30: missed 10% (3) |
| 2025-26 | said 6"+ n=9 thin: hit 56% (5), bust 33% (3); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=17 thin: hit 41% (7), bust 29% (5); reported 6"+ n=12 thin: missed 17% (2) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=349: fc mean 0.14; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=101: fc mean 0.13; obs mean 0.26, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=169: fc mean 0.10; obs mean 0.25, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=108: fc mean 1.81; obs mean 1.84, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | n=25: fc mean 1.87; obs mean 1.20, median 1.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=58: fc mean 1.85; obs mean 1.41, median 1.00 [0.25, 2.00], 10th–90th [0.00, 3.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=56: fc mean 4.28; obs mean 3.29, median 3.00 [2.00, 4.25], 10th–90th [1.00, 7.00] | n=14 **thin**: fc mean 4.34; obs mean 2.14, median 1.50 [1.00, 2.75], 10th–90th n/a (under 30) | n=33: fc mean 4.30; obs mean 2.94, median 2.00 [2.00, 4.00], 10th–90th [1.00, 5.00] | description (2025-26 thin) |
| 6–12 | n=25: fc mean 7.15; obs mean 5.76, median 5.00 [3.00, 8.00], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 7.26; obs mean 5.78, median 6.00 [2.00, 8.00], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 7.90; obs mean 4.80, median 6.00 [3.50, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=6 **thin**: fc mean 13.97; obs mean 9.67, median 10.00 [6.25, 13.75], 10th–90th n/a (under 30) | n=1 | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=31: hit 52% (16), bust 10% (3); reported 6"+ n=30: missed 17% (5) |
| 2025-26 | said 6"+ n=10 thin: hit 60% (6), bust 30% (3); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=12 thin: hit 58% (7), bust 25% (3); reported 6"+ n=12 thin: missed 17% (2) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=349: fc mean 0.16; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=106: fc mean 0.14; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=172: fc mean 0.13; obs mean 0.24, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=97: fc mean 1.84; obs mean 1.80, median 1.00 [1.00, 2.00], 10th–90th [0.00, 3.00] | n=23: fc mean 1.89; obs mean 1.26, median 1.00 [0.50, 2.00], 10th–90th n/a (under 30) | n=55: fc mean 1.88; obs mean 1.60, median 1.00 [0.50, 2.00], 10th–90th [0.00, 3.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=63: fc mean 4.24; obs mean 3.29, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | n=12 **thin**: fc mean 4.29; obs mean 2.75, median 2.00 [1.00, 3.25], 10th–90th n/a (under 30) | n=36: fc mean 4.41; obs mean 2.81, median 2.00 [2.00, 3.25], 10th–90th [1.00, 5.50] | description (2025-26 thin) |
| 6–12 | n=30: fc mean 7.67; obs mean 5.80, median 5.00 [3.25, 7.75], 10th–90th [2.00, 10.10] | n=8 **thin**: fc mean 7.67; obs mean 5.75, median 5.50 [2.00, 8.25], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 9.23; obs mean 5.60, median 6.00 [5.00, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=5 **thin**: fc mean 14.71; obs mean 9.40, median 9.00 [7.00, 13.00], 10th–90th n/a (under 30) | n=1 | n=4 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=35: hit 49% (17), bust 11% (4); reported 6"+ n=30: missed 13% (4) |
| 2025-26 | said 6"+ n=9 thin: hit 56% (5), bust 33% (3); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=9 thin: hit 67% (6), bust 11% (1); reported 6"+ n=12 thin: missed 17% (2) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=372: fc mean 0.12; obs mean 0.37, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=118: fc mean 0.10; obs mean 0.35, median 0.00 [0.00, 0.75], 10th–90th [0.00, 1.00] | n=189: fc mean 0.14; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=78: fc mean 1.78; obs mean 1.92, median 2.00 [1.00, 3.00], 10th–90th [0.00, 3.30] | n=13 **thin**: fc mean 1.63; obs mean 1.77, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=51: fc mean 1.88; obs mean 1.88, median 1.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=69: fc mean 4.30; obs mean 3.61, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.20] | n=15 **thin**: fc mean 4.33; obs mean 3.33, median 2.00 [1.00, 5.00], 10th–90th n/a (under 30) | n=20: fc mean 4.29; obs mean 3.25, median 2.50 [2.00, 4.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=20: fc mean 8.10; obs mean 5.90, median 5.00 [4.00, 8.00], 10th–90th n/a (under 30) | n=3 | n=11 **thin**: fc mean 8.83; obs mean 4.18, median 5.00 [2.00, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=5 **thin**: fc mean 13.79; obs mean 9.00, median 7.00 [7.00, 13.00], 10th–90th n/a (under 30) | n=1 | n=1 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=25: hit 52% (13), bust 4% (1); reported 6"+ n=30: missed 13% (4) |
| 2025-26 | said 6"+ n=4 thin: hit 75% (3), bust 0% (0); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=12 thin: hit 50% (6), bust 25% (3); reported 6"+ n=12 thin: missed 25% (3) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=349: fc mean 0.14; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=101: fc mean 0.13; obs mean 0.26, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=169: fc mean 0.10; obs mean 0.25, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=108: fc mean 1.81; obs mean 1.84, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | n=25: fc mean 1.87; obs mean 1.20, median 1.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=58: fc mean 1.85; obs mean 1.41, median 1.00 [0.25, 2.00], 10th–90th [0.00, 3.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=56: fc mean 4.28; obs mean 3.29, median 3.00 [2.00, 4.25], 10th–90th [1.00, 7.00] | n=14 **thin**: fc mean 4.34; obs mean 2.14, median 1.50 [1.00, 2.75], 10th–90th n/a (under 30) | n=33: fc mean 4.30; obs mean 2.94, median 2.00 [2.00, 4.00], 10th–90th [1.00, 5.00] | description (2025-26 thin) |
| 6–12 | n=25: fc mean 7.15; obs mean 5.76, median 5.00 [3.00, 8.00], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 7.26; obs mean 5.78, median 6.00 [2.00, 8.00], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 7.90; obs mean 4.80, median 6.00 [3.50, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=6 **thin**: fc mean 13.97; obs mean 9.67, median 10.00 [6.25, 13.75], 10th–90th n/a (under 30) | n=1 | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=31: hit 52% (16), bust 10% (3); reported 6"+ n=30: missed 17% (5) |
| 2025-26 | said 6"+ n=10 thin: hit 60% (6), bust 30% (3); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=12 thin: hit 58% (7), bust 25% (3); reported 6"+ n=12 thin: missed 17% (2) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=356: fc mean 0.15; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=106: fc mean 0.13; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=174: fc mean 0.13; obs mean 0.25, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=98: fc mean 1.79; obs mean 1.90, median 2.00 [1.00, 2.75], 10th–90th [0.00, 3.30] | n=23: fc mean 1.71; obs mean 1.26, median 1.00 [0.50, 2.00], 10th–90th n/a (under 30) | n=58: fc mean 1.81; obs mean 1.66, median 1.00 [1.00, 2.75], 10th–90th [0.00, 3.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=64: fc mean 4.30; obs mean 3.52, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | n=14 **thin**: fc mean 4.17; obs mean 2.64, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=31: fc mean 4.17; obs mean 2.94, median 2.00 [2.00, 4.00], 10th–90th [1.00, 6.00] | description (2025-26 thin) |
| 6–12 | n=22: fc mean 7.58; obs mean 6.50, median 6.00 [4.00, 8.75], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 7.22; obs mean 7.00, median 7.50 [4.75, 8.75], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 9.25; obs mean 5.12, median 6.00 [4.75, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=4 | n=1 | n=1 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=26: hit 58% (15), bust 8% (2); reported 6"+ n=30: missed 17% (5) |
| 2025-26 | said 6"+ n=7 thin: hit 71% (5), bust 14% (1); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=9 thin: hit 67% (6), bust 11% (1); reported 6"+ n=12 thin: missed 17% (2) |

#### W1: Copper Mountain

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 597 (144) | H 27%, N 37%, tie 35% of 597 | 217 (52 / 87) | 0.00377 | 2022-23 16/27 (144; 61); 2023-24 11/14 (151; 47); 2024-25 13/24 (151; 53); 2025-26 12/22 (151; 56) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 246 (63) | H 32%, N 30%, tie 37% of 246 | 105 (37 / 33) | 0.72 | 2020-21 17/17 (111; 50); 2021-22 20/16 (135; 55) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 597 (144) | H 28%, N 36%, tie 36% of 597 | 217 (52 / 87) | 0.00377 | 2022-23 17/28 (144; 61); 2023-24 6/17 (151; 47); 2024-25 18/21 (151; 53); 2025-26 11/21 (151; 56) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 246 (63) | H 35%, N 28%, tie 37% of 246 | 105 (38 / 29) | 0.328 | 2020-21 17/13 (111; 50); 2021-22 21/16 (135; 55) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 597 (144) | X 33%, N 32%, tie 35% of 597 | 217 (67 / 75) | 0.557 | 2022-23 21/25 (144; 61); 2023-24 16/12 (151; 47); 2024-25 14/21 (151; 53); 2025-26 16/17 (151; 56) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 246 (63) | X 37%, N 26%, tie 37% of 246 | 105 (43 / 25) | 0.0385 | 2020-21 19/12 (111; 50); 2021-22 24/13 (135; 55) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 597 (144) | X 31%, N 33%, tie 36% of 597 | 217 (63 / 79) | 0.208 | 2022-23 18/27 (144; 61); 2023-24 10/16 (151; 47); 2024-25 19/19 (151; 53); 2025-26 16/17 (151; 56) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 246 (63) | X 39%, N 24%, tie 37% of 246 | 105 (43 / 23) | 0.0187 | 2020-21 19/10 (111; 50); 2021-22 24/13 (135; 55) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 597 (144) | X 40%, H 24%, tie 35% of 597 | 217 (94 / 49) | 0.000209 | 2022-23 29/15 (144; 61); 2023-24 17/11 (151; 47); 2024-25 26/11 (151; 53); 2025-26 22/12 (151; 56) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 246 (63) | X 35%, H 28%, tie 37% of 246 | 105 (38 / 32) | 0.55 | 2020-21 18/15 (111; 50); 2021-22 20/17 (135; 55) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 597 (144) | X 41%, H 24%, tie 36% of 597 | 217 (99 / 45) | 7.95e-06 | 2022-23 30/15 (144; 61); 2023-24 19/5 (151; 47); 2024-25 26/14 (151; 53); 2025-26 24/11 (151; 56) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 246 (63) | X 33%, H 30%, tie 37% of 246 | 105 (36 / 33) | 0.81 | 2020-21 17/14 (111; 50); 2021-22 19/19 (135; 55) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 122 (27) | H 36%, N 64%, tie 0% of 122 | 66 (21 / 36) | 0.0627 | 2022-23 8/11 (37; 21); 2023-24 4/11 (36; 16); 2024-25 3/9 (28; 15); 2025-26 6/5 (21; 14) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 46 (12) | H 43%, N 57%, tie 0% of 46 | 24 (9 / 12) | 0.664 | 2020-21 3/5 (18; 10); 2021-22 6/7 (28; 14) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 115 (27) | H 43%, N 57%, tie 0% of 115 | 64 (24 / 32) | 0.35 | 2022-23 10/10 (34; 21); 2023-24 4/9 (34; 15); 2024-25 5/7 (26; 14); 2025-26 5/6 (21; 14) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 45 (13) | H 42%, N 58%, tie 0% of 45 | 24 (8 / 11) | 0.648 | 2020-21 2/4 (18; 10); 2021-22 6/7 (27; 14) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 122 (27) | X 49%, N 51%, tie 0% of 122 | 66 (28 / 27) | 1 | 2022-23 11/7 (37; 21); 2023-24 6/7 (36; 16); 2024-25 5/8 (28; 15); 2025-26 6/5 (21; 14) | not met: P not under 0.05 |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 46 (12) | X 54%, N 46%, tie 0% of 46 | 24 (13 / 8) | 0.383 | 2020-21 5/3 (18; 10); 2021-22 8/5 (28; 14) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 115 (27) | X 50%, N 50%, tie 0% of 115 | 64 (29 / 25) | 0.683 | 2022-23 12/8 (34; 21); 2023-24 6/6 (34; 15); 2024-25 6/6 (26; 14); 2025-26 5/5 (21; 14) | not met: P not under 0.05 |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 45 (13) | X 56%, N 44%, tie 0% of 45 | 24 (14 / 8) | 0.286 | 2020-21 6/3 (18; 10); 2021-22 8/5 (27; 14) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 122 (27) | X 71%, H 29%, tie 0% of 122 | 66 (42 / 16) | 0.000862 | 2022-23 13/6 (37; 21); 2023-24 12/3 (36; 16); 2024-25 10/1 (28; 15); 2025-26 7/6 (21; 14) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 46 (12) | X 65%, H 35%, tie 0% of 46 | 24 (15 / 7) | 0.134 | 2020-21 6/3 (18; 10); 2021-22 9/4 (28; 14) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 115 (27) | X 67%, H 33%, tie 0% of 115 | 64 (39 / 17) | 0.00456 | 2022-23 12/8 (34; 21); 2023-24 11/2 (34; 15); 2024-25 8/2 (26; 14); 2025-26 8/5 (21; 14) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 45 (13) | X 67%, H 33%, tie 0% of 45 | 24 (15 / 6) | 0.0784 | 2020-21 7/1 (18; 10); 2021-22 8/5 (27; 14) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 60 (14) | H 33%, N 67%, tie 0% of 60 | 39 (11 / 24) | 0.041 | 2022-23 3/6 (11; 9); 2023-24 3/5 (20; 10); 2024-25 2/9 (19; 12); 2025-26 3/4 (10; 8) | met, N closer |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 15 thin (3) | H 27%, N 73%, tie 0% of 15 | 9 (2 / 7) | 0.18 | 2020-21 1/2 (3; 3); 2021-22 1/5 (12; 6) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 52 (10) | H 42%, N 58%, tie 0% of 52 | 37 (15 / 19) | 0.608 | 2022-23 3/5 (8; 8) x; 2023-24 4/4 (17; 10); 2024-25 5/7 (19; 12); 2025-26 3/3 (8; 7) x | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 12 thin (3) | H 33%, N 67%, tie 0% of 12 | 8 (2 / 6) | 0.289 | 2020-21 1/2 (3; 3); 2021-22 1/4 (9; 5) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 60 (14) | X 45%, N 55%, tie 0% of 60 | 39 (16 / 19) | 0.736 | 2022-23 6/3 (11; 9); 2023-24 3/4 (20; 10); 2024-25 4/8 (19; 12); 2025-26 3/4 (10; 8) | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 15 thin (3) | X 33%, N 67%, tie 0% of 15 | 9 (3 / 6) | 0.508 | 2020-21 2/1 (3; 3); 2021-22 1/5 (12; 6) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 52 (10) | X 52%, N 48%, tie 0% of 52 | 37 (20 / 14) | 0.392 | 2022-23 5/3 (8; 8) x; 2023-24 5/3 (17; 10); 2024-25 6/6 (19; 12); 2025-26 4/2 (8; 7) x | not met: P not under 0.05 |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 12 thin (3) | X 42%, N 58%, tie 0% of 12 | 8 (3 / 5) | 0.727 | 2020-21 2/1 (3; 3); 2021-22 1/4 (9; 5) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 60 (14) | X 68%, H 32%, tie 0% of 60 | 39 (25 / 10) | 0.0167 | 2022-23 6/3 (11; 9); 2023-24 6/2 (20; 10); 2024-25 9/2 (19; 12); 2025-26 4/3 (10; 8) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 15 thin (3) | X 73%, H 27%, tie 0% of 15 | 9 (7 / 2) | 0.18 | 2020-21 2/1 (3; 3); 2021-22 5/1 (12; 6) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 52 (10) | X 63%, H 37%, tie 0% of 52 | 37 (20 / 13) | 0.296 | 2022-23 5/3 (8; 8) x; 2023-24 5/3 (17; 10); 2024-25 7/4 (19; 12); 2025-26 3/3 (8; 7) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 12 thin (3) | X 67%, H 33%, tie 0% of 12 | 8 (6 / 2) | 0.289 | 2020-21 2/1 (3; 3); 2021-22 4/1 (9; 5) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 597 | 1.5 | H 1.4, -0.0, 0.1, +0.83; N 1.3, -0.2, 0.1, +0.81; X 1.4, -0.1, 0.2, +0.84 |
| all days | rule's cell | 2020-21 and 2021-22 | 246 | 1.2 | H 1.4, +0.2, 0.1, +0.86; N 1.0, -0.2, 0.1, +0.80; X 1.2, +0.0, 0.1, +0.86 |
| all days | nearest cell | 2022-23 to 2025-26 | 597 | 1.5 | H 1.2, -0.2, 0.1, +0.84; N 1.3, -0.2, 0.1, +0.81; X 1.3, -0.2, 0.1, +0.84 |
| all days | nearest cell | 2020-21 and 2021-22 | 246 | 1.2 | H 1.2, +0.0, 0.1, +0.86; N 1.0, -0.2, 0.1, +0.80; X 1.1, -0.1, 0.1, +0.86 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 122 | 4.7 | H 5.5, +0.8, 2.2, +0.42; N 4.9, +0.1, 1.8, +0.54; X 5.2, +0.5, 1.7, +0.57 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 46 | 3.8 | H 5.5, +1.7, 1.8, +0.37; N 3.9, +0.1, 1.6, +0.55; X 4.7, +0.9, 1.4, +0.51 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 115 | 4.9 | H 5.0, +0.1, 2.1, +0.38; N 5.1, +0.2, 1.8, +0.50; X 5.1, +0.2, 1.6, +0.51 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 45 | 3.8 | H 4.8, +1.0, 1.6, +0.37; N 4.0, +0.2, 1.5, +0.52; X 4.4, +0.6, 1.3, +0.50 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 60 | 6.0 | H 7.5, +1.5, 3.0, +0.36; N 6.7, +0.7, 2.2, +0.42; X 7.1, +1.1, 2.8, +0.46 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 15 | 5.1 | H 9.2, +4.1, 3.8, +0.21; N 5.5, +0.4, 1.7, +0.79; X 7.4, +2.2, 2.2, +0.53 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 52 | 6.2 | H 6.9, +0.7, 2.6, +0.38; N 7.1, +0.9, 2.2, +0.43; X 7.0, +0.8, 2.5, +0.46 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 12 | 5.6 | H 8.6, +3.0, 2.8, -0.11; N 6.0, +0.4, 1.8, +0.76; X 7.3, +1.7, 2.4, +0.42 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=405: fc mean 0.11; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=118: fc mean 0.08; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=166: fc mean 0.13; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=87: fc mean 1.81; obs mean 2.53, median 2.00 [1.00, 3.50], 10th–90th [1.00, 5.00] | n=18 **thin**: fc mean 1.79; obs mean 2.17, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=44: fc mean 1.97; obs mean 2.11, median 2.00 [1.00, 3.00], 10th–90th [1.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=61: fc mean 4.31; obs mean 4.03, median 3.00 [2.00, 6.00], 10th–90th [1.00, 8.00] | n=8 **thin**: fc mean 4.62; obs mean 4.88, median 4.00 [2.75, 6.75], 10th–90th n/a (under 30) | n=21: fc mean 4.35; obs mean 3.19, median 3.00 [2.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=40: fc mean 7.85; obs mean 5.50, median 5.00 [4.00, 8.00], 10th–90th [2.00, 9.00] | n=7 **thin**: fc mean 7.94; obs mean 6.00, median 6.00 [4.50, 7.00], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 8.34; obs mean 4.69, median 4.00 [3.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=4 | none | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=44: hit 50% (22), bust 14% (6); reported 6"+ n=47: missed 17% (8) |
| 2025-26 | said 6"+ n=7 thin: hit 57% (4), bust 0% (0); reported 6"+ n=8 thin: missed 12% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=15 thin: hit 20% (3), bust 7% (1); reported 6"+ n=9 thin: missed 44% (4) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=396: fc mean 0.10; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=107: fc mean 0.12; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=175: fc mean 0.13; obs mean 0.41, median 0.00 [0.00, 1.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=110: fc mean 1.72; obs mean 2.29, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=23: fc mean 1.67; obs mean 1.30, median 1.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=39: fc mean 2.03; obs mean 2.08, median 2.00 [1.00, 3.00], 10th–90th [1.00, 4.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=52: fc mean 4.31; obs mean 4.25, median 4.00 [3.00, 6.00], 10th–90th [1.10, 7.00] | n=13 **thin**: fc mean 4.38; obs mean 3.77, median 3.00 [3.00, 5.00], 10th–90th n/a (under 30) | n=27: fc mean 4.04; obs mean 3.81, median 3.00 [3.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=36: fc mean 7.36; obs mean 6.39, median 6.00 [4.00, 9.00], 10th–90th [2.50, 10.50] | n=7 **thin**: fc mean 7.49; obs mean 5.86, median 6.00 [4.50, 7.50], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 8.57; obs mean 7.40, median 5.00 [5.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=3 | n=1 | none | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=39: hit 59% (23), bust 10% (4); reported 6"+ n=47: missed 15% (7) |
| 2025-26 | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=8 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=5 thin: hit 40% (2), bust 0% (0); reported 6"+ n=9 thin: missed 22% (2) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=403: fc mean 0.14; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=114: fc mean 0.14; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=167: fc mean 0.14; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=95: fc mean 1.79; obs mean 2.22, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=18 **thin**: fc mean 1.61; obs mean 1.56, median 1.00 [1.00, 2.00], 10th–90th n/a (under 30) | n=44: fc mean 1.95; obs mean 2.09, median 2.00 [1.00, 3.00], 10th–90th [1.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=65: fc mean 4.45; obs mean 4.32, median 4.00 [3.00, 6.00], 10th–90th [1.00, 8.00] | n=12 **thin**: fc mean 4.40; obs mean 4.08, median 3.50 [3.00, 5.25], 10th–90th n/a (under 30) | n=24: fc mean 4.02; obs mean 3.42, median 3.00 [2.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=30: fc mean 7.60; obs mean 6.40, median 6.00 [4.25, 8.00], 10th–90th [3.00, 10.10] | n=6 **thin**: fc mean 7.31; obs mean 6.67, median 6.00 [5.25, 8.25], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 8.18; obs mean 5.73, median 5.00 [3.50, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=4 | n=1 | none | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=34: hit 65% (22), bust 3% (1); reported 6"+ n=47: missed 11% (5) |
| 2025-26 | said 6"+ n=7 thin: hit 71% (5), bust 0% (0); reported 6"+ n=8 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=11 thin: hit 27% (3), bust 9% (1); reported 6"+ n=9 thin: missed 33% (3) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=419: fc mean 0.13; obs mean 0.38, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=120: fc mean 0.08; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=168: fc mean 0.11; obs mean 0.35, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=84: fc mean 1.84; obs mean 2.74, median 2.00 [1.00, 4.00], 10th–90th [1.00, 6.00] | n=17 **thin**: fc mean 1.74; obs mean 2.29, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=45: fc mean 1.86; obs mean 2.16, median 2.00 [1.00, 3.00], 10th–90th [1.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=62: fc mean 4.36; obs mean 4.29, median 4.00 [3.00, 6.00], 10th–90th [2.00, 8.00] | n=11 **thin**: fc mean 4.82; obs mean 5.55, median 5.00 [3.50, 7.00], 10th–90th n/a (under 30) | n=22: fc mean 4.30; obs mean 3.45, median 3.00 [2.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=29: fc mean 7.66; obs mean 6.17, median 6.00 [4.00, 8.00], 10th–90th n/a (under 30) | n=3 | n=9 **thin**: fc mean 8.02; obs mean 5.11, median 5.00 [4.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=3 | none | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=32: hit 56% (18), bust 9% (3); reported 6"+ n=47: missed 23% (11) |
| 2025-26 | said 6"+ n=3 thin: hit 67% (2), bust 0% (0); reported 6"+ n=8 thin: missed 12% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=11 thin: hit 27% (3), bust 9% (1); reported 6"+ n=9 thin: missed 44% (4) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=396: fc mean 0.10; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=107: fc mean 0.12; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=175: fc mean 0.13; obs mean 0.41, median 0.00 [0.00, 1.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=110: fc mean 1.72; obs mean 2.29, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=23: fc mean 1.67; obs mean 1.30, median 1.00 [0.00, 2.00], 10th–90th n/a (under 30) | n=39: fc mean 2.03; obs mean 2.08, median 2.00 [1.00, 3.00], 10th–90th [1.00, 4.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=52: fc mean 4.31; obs mean 4.25, median 4.00 [3.00, 6.00], 10th–90th [1.10, 7.00] | n=13 **thin**: fc mean 4.38; obs mean 3.77, median 3.00 [3.00, 5.00], 10th–90th n/a (under 30) | n=27: fc mean 4.04; obs mean 3.81, median 3.00 [3.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=36: fc mean 7.36; obs mean 6.39, median 6.00 [4.00, 9.00], 10th–90th [2.50, 10.50] | n=7 **thin**: fc mean 7.49; obs mean 5.86, median 6.00 [4.50, 7.50], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 8.57; obs mean 7.40, median 5.00 [5.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=3 | n=1 | none | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=39: hit 59% (23), bust 10% (4); reported 6"+ n=47: missed 15% (7) |
| 2025-26 | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=8 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=5 thin: hit 40% (2), bust 0% (0); reported 6"+ n=9 thin: missed 22% (2) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=410: fc mean 0.15; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=116: fc mean 0.15; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=170: fc mean 0.14; obs mean 0.38, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=91: fc mean 1.76; obs mean 2.41, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=16 **thin**: fc mean 1.59; obs mean 1.62, median 1.50 [1.00, 2.25], 10th–90th n/a (under 30) | n=44: fc mean 1.96; obs mean 2.14, median 2.00 [1.00, 3.00], 10th–90th [1.00, 4.00] | description (2025-26 thin) |
| 3–6 | n=65: fc mean 4.33; obs mean 4.40, median 4.00 [3.00, 6.00], 10th–90th [1.00, 8.00] | n=13 **thin**: fc mean 4.28; obs mean 4.23, median 4.00 [3.00, 6.00], 10th–90th n/a (under 30) | n=24: fc mean 4.11; obs mean 3.71, median 3.00 [2.75, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=28: fc mean 7.43; obs mean 6.68, median 6.00 [4.00, 9.00], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 7.08; obs mean 6.80, median 6.00 [5.00, 9.00], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 8.24; obs mean 5.75, median 5.00 [3.75, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=3 | n=1 | none | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=31: hit 61% (19), bust 3% (1); reported 6"+ n=47: missed 13% (6) |
| 2025-26 | said 6"+ n=6 thin: hit 67% (4), bust 0% (0); reported 6"+ n=8 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=8 thin: hit 25% (2), bust 12% (1); reported 6"+ n=9 thin: missed 44% (4) |

#### W1: Pool: Colorado

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 1713 (407) | H 33%, N 34%, tie 33% of 1713 | 192 (75 / 74) | 1 | 2022-23 18/24 (418; 52); 2023-24 12/21 (413; 45); 2024-25 22/16 (444; 47); 2025-26 23/13 (438; 48) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 783 (178) | H 36%, N 28%, tie 35% of 783 | 80 (37 / 22) | 0.0674 | 2020-21 14/10 (364; 35); 2021-22 23/12 (419; 45) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 1713 (407) | H 34%, N 32%, tie 34% of 1713 | 192 (80 / 68) | 0.366 | 2022-23 22/23 (418; 52); 2023-24 12/19 (413; 45); 2024-25 21/17 (444; 47); 2025-26 25/9 (438; 48) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 783 (178) | H 37%, N 27%, tie 36% of 783 | 81 (41 / 18) | 0.00379 | 2020-21 18/9 (364; 36); 2021-22 23/9 (419; 45) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 1713 (407) | X 37%, N 30%, tie 33% of 1713 | 192 (85 / 63) | 0.084 | 2022-23 21/21 (418; 52); 2023-24 14/18 (413; 45); 2024-25 23/13 (444; 47); 2025-26 27/11 (438; 48) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 783 (178) | X 39%, N 26%, tie 35% of 783 | 80 (40 / 17) | 0.0032 | 2020-21 15/8 (364; 35); 2021-22 25/9 (419; 45) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 1713 (407) | X 37%, N 29%, tie 34% of 1713 | 192 (89 / 59) | 0.0168 | 2022-23 23/21 (418; 52); 2023-24 14/16 (413; 45); 2024-25 23/13 (444; 47); 2025-26 29/9 (438; 48) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 783 (178) | X 40%, N 24%, tie 36% of 783 | 81 (43 / 15) | 0.000307 | 2020-21 18/7 (364; 36); 2021-22 25/8 (419; 45) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 1713 (407) | X 37%, H 30%, tie 33% of 1713 | 192 (83 / 67) | 0.221 | 2022-23 26/16 (418; 52); 2023-24 24/10 (413; 45); 2024-25 18/20 (444; 47); 2025-26 15/21 (438; 48) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 783 (178) | X 32%, H 32%, tie 35% of 783 | 80 (24 / 33) | 0.289 | 2020-21 11/12 (364; 35); 2021-22 13/21 (419; 45) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 1713 (407) | X 36%, H 31%, tie 34% of 1713 | 192 (78 / 69) | 0.51 | 2022-23 24/19 (418; 52); 2023-24 20/12 (413; 45); 2024-25 21/18 (444; 47); 2025-26 13/20 (438; 48) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 783 (178) | X 31%, H 33%, tie 36% of 783 | 81 (20 / 38) | 0.0247 | 2020-21 9/17 (364; 36); 2021-22 11/21 (419; 45) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 442 (92) | H 47%, N 53%, tie 0% of 442 | 75 (26 / 37) | 0.207 | 2022-23 6/14 (137; 23); 2023-24 4/12 (112; 18); 2024-25 8/8 (111; 19); 2025-26 8/3 (82; 15) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 191 (42) | H 53%, N 47%, tie 0% of 191 | 34 (16 / 12) | 0.572 | 2020-21 7/7 (92; 16); 2021-22 9/5 (99; 18) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 424 (87) | H 53%, N 47%, tie 0% of 424 | 74 (33 / 32) | 1 | 2022-23 10/11 (127; 23); 2023-24 6/11 (107; 18); 2024-25 8/8 (108; 18); 2025-26 9/2 (82; 15) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 180 (42) | H 52%, N 48%, tie 0% of 180 | 34 (18 / 13) | 0.473 | 2020-21 8/7 (86; 16); 2021-22 10/6 (94; 18) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 442 (92) | X 55%, N 45%, tie 0% of 442 | 75 (36 / 27) | 0.314 | 2022-23 9/10 (137; 23); 2023-24 5/10 (112; 18); 2024-25 13/5 (111; 19); 2025-26 9/2 (82; 15) | not met: P not under 0.05 |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 191 (42) | X 58%, N 42%, tie 0% of 191 | 34 (20 / 8) | 0.0357 | 2020-21 9/5 (92; 16); 2021-22 11/3 (99; 18) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 424 (87) | X 60%, N 40%, tie 0% of 424 | 74 (43 / 18) | 0.00187 | 2022-23 11/7 (127; 23); 2023-24 9/7 (107; 18); 2024-25 11/4 (108; 18); 2025-26 12/0 (82; 15) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 180 (42) | X 63%, N 37%, tie 0% of 180 | 34 (23 / 6) | 0.00232 | 2020-21 10/4 (86; 16); 2021-22 13/2 (94; 18) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 442 (92) | X 59%, H 41%, tie 0% of 442 | 75 (41 / 22) | 0.0226 | 2022-23 15/4 (137; 23); 2023-24 13/3 (112; 18); 2024-25 9/8 (111; 19); 2025-26 4/7 (82; 15) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 191 (42) | X 57%, H 43%, tie 0% of 191 | 34 (15 / 11) | 0.557 | 2020-21 8/4 (92; 16); 2021-22 7/7 (99; 18) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 424 (87) | X 55%, H 45%, tie 0% of 424 | 74 (40 / 28) | 0.182 | 2022-23 12/9 (127; 23); 2023-24 13/4 (107; 18); 2024-25 11/6 (108; 18); 2025-26 4/9 (82; 15) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 180 (42) | X 56%, H 44%, tie 0% of 180 | 34 (16 / 12) | 0.572 | 2020-21 7/4 (86; 16); 2021-22 9/8 (94; 18) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 222 (45) | H 44%, N 56%, tie 0% of 222 | 61 (22 / 33) | 0.177 | 2022-23 5/13 (58; 20); 2023-24 3/10 (62; 14); 2024-25 6/6 (60; 13); 2025-26 8/4 (42; 14) | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 85 (14) | H 47%, N 53%, tie 0% of 85 | 23 (9 / 10) | 1 | 2020-21 4/5 (39; 11); 2021-22 5/5 (46; 12) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 206 (41) | H 52%, N 48%, tie 0% of 206 | 60 (29 / 25) | 0.683 | 2022-23 8/11 (52; 19); 2023-24 5/7 (57; 14); 2024-25 6/5 (58; 13); 2025-26 10/2 (39; 14) | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 74 (13) | H 53%, N 47%, tie 0% of 74 | 22 (11 / 9) | 0.824 | 2020-21 5/5 (33; 11); 2021-22 6/4 (41; 11) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 222 (45) | X 51%, N 49%, tie 0% of 222 | 61 (29 / 25) | 0.683 | 2022-23 9/8 (58; 20); 2023-24 4/8 (62; 14); 2024-25 8/5 (60; 13); 2025-26 8/4 (42; 14) | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 85 (14) | X 49%, N 51%, tie 0% of 85 | 23 (9 / 10) | 1 | 2020-21 4/5 (39; 11); 2021-22 5/5 (46; 12) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 206 (41) | X 60%, N 40%, tie 0% of 206 | 60 (37 / 16) | 0.00549 | 2022-23 10/7 (52; 19); 2023-24 8/4 (57; 14); 2024-25 8/4 (58; 13); 2025-26 11/1 (39; 14) | met, X closer |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 74 (13) | X 59%, N 41%, tie 0% of 74 | 22 (11 / 7) | 0.481 | 2020-21 5/4 (33; 11); 2021-22 6/3 (41; 11) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 222 (45) | X 59%, H 41%, tie 0% of 222 | 61 (38 / 17) | 0.00646 | 2022-23 14/5 (58; 20); 2023-24 11/1 (62; 14); 2024-25 8/4 (60; 13); 2025-26 5/7 (42; 14) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 85 (14) | X 59%, H 41%, tie 0% of 85 | 23 (11 / 9) | 0.824 | 2020-21 5/4 (39; 11); 2021-22 6/5 (46; 12) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 206 (41) | X 54%, H 46%, tie 0% of 206 | 60 (30 / 25) | 0.59 | 2022-23 12/7 (52; 19); 2023-24 10/4 (57; 14); 2024-25 5/5 (58; 13); 2025-26 3/9 (39; 14) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 74 (13) | X 55%, H 45%, tie 0% of 74 | 22 (11 / 8) | 0.648 | 2020-21 5/5 (33; 11); 2021-22 6/3 (41; 11) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 1713 | 1.6 | H 1.8, +0.2, 0.2, +0.83; N 1.8, +0.2, 0.3, +0.80; X 1.8, +0.2, 0.3, +0.83 |
| all days | rule's cell | 2020-21 and 2021-22 | 783 | 1.3 | H 1.6, +0.2, 0.1, +0.84; N 1.7, +0.4, 0.2, +0.77; X 1.6, +0.3, 0.2, +0.82 |
| all days | nearest cell | 2022-23 to 2025-26 | 1713 | 1.6 | H 1.5, -0.1, 0.2, +0.83; N 1.8, +0.2, 0.3, +0.80; X 1.7, +0.1, 0.3, +0.83 |
| all days | nearest cell | 2020-21 and 2021-22 | 783 | 1.3 | H 1.3, -0.0, 0.0, +0.84; N 1.7, +0.4, 0.2, +0.77; X 1.5, +0.2, 0.2, +0.82 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 442 | 4.8 | H 6.0, +1.2, 2.2, +0.58; N 6.0, +1.2, 2.1, +0.54; X 6.0, +1.2, 2.0, +0.65 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 191 | 4.0 | H 5.3, +1.3, 2.1, +0.49; N 5.7, +1.7, 1.9, +0.54; X 5.5, +1.5, 2.0, +0.59 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 424 | 4.9 | H 5.3, +0.5, 1.9, +0.58; N 6.2, +1.3, 2.2, +0.53; X 5.7, +0.9, 1.9, +0.64 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 180 | 4.2 | H 4.6, +0.5, 1.9, +0.50; N 6.0, +1.8, 2.1, +0.52; X 5.3, +1.2, 1.9, +0.60 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 222 | 6.4 | H 8.6, +2.2, 2.8, +0.50; N 8.4, +2.1, 3.0, +0.46; X 8.5, +2.1, 2.8, +0.56 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 85 | 5.6 | H 8.2, +2.6, 3.3, +0.36; N 8.4, +2.8, 2.7, +0.57; X 8.3, +2.7, 3.1, +0.58 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 206 | 6.5 | H 7.7, +1.2, 2.5, +0.49; N 8.8, +2.3, 3.1, +0.44; X 8.2, +1.7, 2.6, +0.57 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 74 | 5.8 | H 7.2, +1.3, 2.8, +0.39; N 9.0, +3.1, 2.8, +0.57; X 8.1, +2.2, 2.8, +0.59 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=1133: fc mean 0.12; obs mean 0.35, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=339: fc mean 0.10; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=521: fc mean 0.11; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=228: fc mean 1.87; obs mean 2.27, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=44: fc mean 1.86; obs mean 1.86, median 2.00 [1.00, 3.00], 10th–90th [0.00, 3.00] | n=126: fc mean 1.88; obs mean 2.28, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=182: fc mean 4.41; obs mean 3.88, median 3.00 [2.00, 5.00], 10th–90th [1.00, 8.00] | n=28: fc mean 4.59; obs mean 4.00, median 3.50 [2.00, 5.00], 10th–90th n/a (under 30) | n=75: fc mean 4.28; obs mean 3.23, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | 20+ rows, 2025-26 not thin |
| 6–12 | n=133: fc mean 8.27; obs mean 6.09, median 6.00 [4.00, 8.00], 10th–90th [2.20, 10.00] | n=22: fc mean 8.31; obs mean 5.95, median 6.00 [4.00, 8.00], 10th–90th n/a (under 30) **thin: 14 distinct dates** | n=49: fc mean 8.38; obs mean 5.43, median 5.00 [3.00, 7.00], 10th–90th [2.00, 9.00] | description (2025-26 thin) |
| >= 12 | n=37: fc mean 15.74; obs mean 9.43, median 9.00 [7.00, 12.00], 10th–90th [6.00, 13.80] | n=5 **thin**: fc mean 15.18; obs mean 9.20, median 10.00 [7.00, 11.00], 10th–90th n/a (under 30) **thin: 5 distinct dates** | n=12 **thin**: fc mean 16.47; obs mean 8.75, median 7.50 [6.00, 13.00], 10th–90th n/a (under 30) **thin: 9 distinct dates** | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=170: hit 62% (105), bust 9% (15); reported 6"+ n=161: missed 9% (15) |
| 2025-26 | said 6"+ n=27 thin: hit 67% (18), bust 11% (3); reported 6"+ n=25 thin: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=61: hit 48% (29), bust 15% (9); reported 6"+ n=52: missed 19% (10) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=1058: fc mean 0.13; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=294: fc mean 0.13; obs mean 0.24, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=487: fc mean 0.12; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=290: fc mean 1.80; obs mean 1.97, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.10] | n=65: fc mean 1.78; obs mean 1.15, median 1.00 [0.00, 2.00], 10th–90th [0.00, 3.00] | n=135: fc mean 1.89; obs mean 1.51, median 1.00 [0.00, 2.00], 10th–90th [0.00, 3.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=194: fc mean 4.37; obs mean 3.75, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=43: fc mean 4.49; obs mean 2.95, median 3.00 [1.00, 4.00], 10th–90th [0.00, 6.80] | n=101: fc mean 4.24; obs mean 3.20, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | 20+ rows, 2025-26 not thin |
| 6–12 | n=135: fc mean 7.97; obs mean 6.16, median 6.00 [4.00, 8.00], 10th–90th [2.00, 11.00] | n=30: fc mean 7.82; obs mean 5.33, median 4.50 [3.00, 6.75], 10th–90th [2.00, 10.10] | n=49: fc mean 8.45; obs mean 5.49, median 6.00 [4.00, 7.00], 10th–90th [1.00, 9.20] | 20+ rows, 2025-26 not thin |
| >= 12 | n=36: fc mean 16.24; obs mean 9.44, median 9.00 [6.00, 12.00], 10th–90th [5.00, 14.50] | n=6 **thin**: fc mean 16.42; obs mean 8.17, median 8.00 [6.25, 9.75], 10th–90th n/a (under 30) **thin: 4 distinct dates** | n=11 **thin**: fc mean 17.76; obs mean 10.27, median 10.00 [7.50, 13.50], 10th–90th n/a (under 30) **thin: 9 distinct dates** | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=171: hit 61% (105), bust 11% (18); reported 6"+ n=161: missed 9% (14) |
| 2025-26 | said 6"+ n=36: hit 50% (18), bust 19% (7); reported 6"+ n=25 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=60: hit 58% (35), bust 18% (11); reported 6"+ n=52: missed 8% (4) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=1080: fc mean 0.15; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=313: fc mean 0.14; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=493: fc mean 0.14; obs mean 0.24, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=272: fc mean 1.86; obs mean 1.96, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | n=56: fc mean 1.79; obs mean 1.23, median 1.00 [0.00, 2.00], 10th–90th [0.00, 3.00] | n=144: fc mean 1.92; obs mean 1.82, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=198: fc mean 4.34; obs mean 3.89, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.30] | n=37: fc mean 4.32; obs mean 3.05, median 3.00 [2.00, 4.00], 10th–90th [1.00, 6.00] | n=86: fc mean 4.26; obs mean 3.26, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | 20+ rows, 2025-26 not thin |
| 6–12 | n=130: fc mean 8.18; obs mean 6.40, median 6.00 [4.00, 8.00], 10th–90th [3.00, 11.00] | n=26: fc mean 7.55; obs mean 6.12, median 6.00 [4.00, 8.75], 10th–90th n/a (under 30) **thin: 17 distinct dates** | n=48: fc mean 7.92; obs mean 5.65, median 6.00 [4.00, 7.00], 10th–90th [2.00, 9.00] | description (2025-26 thin) |
| >= 12 | n=33: fc mean 15.66; obs mean 10.06, median 10.00 [8.00, 12.00], 10th–90th [6.20, 14.60] | n=6 **thin**: fc mean 15.24; obs mean 9.17, median 9.50 [7.50, 10.75], 10th–90th n/a (under 30) **thin: 5 distinct dates** | n=12 **thin**: fc mean 16.27; obs mean 9.83, median 9.50 [6.00, 13.25], 10th–90th n/a (under 30) **thin: 10 distinct dates** | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=163: hit 66% (108), bust 6% (9); reported 6"+ n=161: missed 6% (10) |
| 2025-26 | said 6"+ n=32 thin: hit 62% (20), bust 9% (3); reported 6"+ n=25 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=60: hit 58% (35), bust 12% (7); reported 6"+ n=52: missed 12% (6) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=1173: fc mean 0.12; obs mean 0.41, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=346: fc mean 0.09; obs mean 0.35, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=538: fc mean 0.11; obs mean 0.33, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=217: fc mean 1.83; obs mean 2.42, median 2.00 [1.00, 3.00], 10th–90th [1.00, 5.00] | n=40: fc mean 1.76; obs mean 2.00, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | n=130: fc mean 1.85; obs mean 2.32, median 2.00 [1.00, 3.00], 10th–90th [1.00, 5.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=186: fc mean 4.31; obs mean 4.20, median 3.50 [2.00, 6.00], 10th–90th [1.00, 8.00] | n=36: fc mean 4.49; obs mean 4.50, median 4.00 [2.00, 6.00], 10th–90th [1.00, 9.00] | n=70: fc mean 4.27; obs mean 3.87, median 4.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | 20+ rows, 2025-26 not thin |
| 6–12 | n=110: fc mean 8.12; obs mean 6.66, median 6.00 [4.00, 8.75], 10th–90th [3.00, 11.00] | n=13 **thin**: fc mean 8.77; obs mean 7.00, median 6.00 [4.00, 9.00], 10th–90th n/a (under 30) **thin: 9 distinct dates** | n=38: fc mean 8.50; obs mean 5.74, median 5.50 [3.25, 7.00], 10th–90th [2.00, 9.30] | description (2025-26 thin) |
| >= 12 | n=27: fc mean 15.29; obs mean 9.67, median 10.00 [7.50, 12.00], 10th–90th n/a (under 30) | n=3 | n=7 **thin**: fc mean 16.38; obs mean 11.29, median 13.00 [9.00, 13.50], 10th–90th n/a (under 30) **thin: 5 distinct dates** | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=137: hit 67% (92), bust 6% (8); reported 6"+ n=161: missed 12% (20) |
| 2025-26 | said 6"+ n=16 thin: hit 75% (12), bust 0% (0); reported 6"+ n=25 thin: missed 4% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=45: hit 56% (25), bust 13% (6); reported 6"+ n=52: missed 21% (11) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=1058: fc mean 0.13; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=294: fc mean 0.13; obs mean 0.24, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=487: fc mean 0.12; obs mean 0.29, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=290: fc mean 1.80; obs mean 1.97, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.10] | n=65: fc mean 1.78; obs mean 1.15, median 1.00 [0.00, 2.00], 10th–90th [0.00, 3.00] | n=135: fc mean 1.89; obs mean 1.51, median 1.00 [0.00, 2.00], 10th–90th [0.00, 3.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=194: fc mean 4.37; obs mean 3.75, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=43: fc mean 4.49; obs mean 2.95, median 3.00 [1.00, 4.00], 10th–90th [0.00, 6.80] | n=101: fc mean 4.24; obs mean 3.20, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | 20+ rows, 2025-26 not thin |
| 6–12 | n=135: fc mean 7.97; obs mean 6.16, median 6.00 [4.00, 8.00], 10th–90th [2.00, 11.00] | n=30: fc mean 7.82; obs mean 5.33, median 4.50 [3.00, 6.75], 10th–90th [2.00, 10.10] | n=49: fc mean 8.45; obs mean 5.49, median 6.00 [4.00, 7.00], 10th–90th [1.00, 9.20] | 20+ rows, 2025-26 not thin |
| >= 12 | n=36: fc mean 16.24; obs mean 9.44, median 9.00 [6.00, 12.00], 10th–90th [5.00, 14.50] | n=6 **thin**: fc mean 16.42; obs mean 8.17, median 8.00 [6.25, 9.75], 10th–90th n/a (under 30) **thin: 4 distinct dates** | n=11 **thin**: fc mean 17.76; obs mean 10.27, median 10.00 [7.50, 13.50], 10th–90th n/a (under 30) **thin: 9 distinct dates** | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=171: hit 61% (105), bust 11% (18); reported 6"+ n=161: missed 9% (14) |
| 2025-26 | said 6"+ n=36: hit 50% (18), bust 19% (7); reported 6"+ n=25 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=60: hit 58% (35), bust 18% (11); reported 6"+ n=52: missed 8% (4) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=1096: fc mean 0.15; obs mean 0.31, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=315: fc mean 0.14; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=500: fc mean 0.14; obs mean 0.26, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=276: fc mean 1.84; obs mean 2.11, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | n=56: fc mean 1.73; obs mean 1.27, median 1.00 [0.00, 2.00], 10th–90th [0.00, 3.00] | n=148: fc mean 1.91; obs mean 1.88, median 2.00 [1.00, 3.00], 10th–90th [0.00, 4.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=196: fc mean 4.35; obs mean 3.99, median 3.50 [2.00, 5.00], 10th–90th [1.00, 7.50] | n=40: fc mean 4.34; obs mean 3.17, median 3.00 [2.00, 4.00], 10th–90th [1.00, 6.00] | n=85: fc mean 4.26; obs mean 3.51, median 3.00 [2.00, 5.00], 10th–90th [1.00, 6.00] | 20+ rows, 2025-26 not thin |
| 6–12 | n=120: fc mean 8.19; obs mean 6.91, median 7.00 [5.00, 9.00], 10th–90th [3.00, 11.00] | n=23: fc mean 7.54; obs mean 6.87, median 6.00 [5.00, 9.00], 10th–90th n/a (under 30) **thin: 16 distinct dates** | n=44: fc mean 8.30; obs mean 5.93, median 6.00 [4.75, 7.00], 10th–90th [3.00, 9.00] | description (2025-26 thin) |
| >= 12 | n=25: fc mean 15.95; obs mean 10.08, median 10.00 [9.00, 12.00], 10th–90th n/a (under 30) | n=4 | n=6 **thin**: fc mean 19.06; obs mean 13.83, median 13.50 [10.75, 17.00], 10th–90th n/a (under 30) **thin: 5 distinct dates** | description (2025-26 thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=145: hit 69% (100), bust 4% (6); reported 6"+ n=161: missed 9% (14) |
| 2025-26 | said 6"+ n=27 thin: hit 70% (19), bust 4% (1); reported 6"+ n=25 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=50: hit 64% (32), bust 8% (4); reported 6"+ n=52: missed 13% (7) |

#### W1: Grand Targhee

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 484 (116) | H 32%, N 37%, tie 31% of 484 | 181 (49 / 73) | 0.0369 | 2022-23 14/24 (94; 52); 2023-24 11/11 (97; 42); 2024-25 11/24 (148; 44); 2025-26 13/14 (145; 43) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 263 (55) | H 31%, N 35%, tie 35% of 263 | 95 (36 / 33) | 0.81 | 2020-21 15/16 (127; 45); 2021-22 21/17 (136; 50) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 484 (116) | H 30%, N 38%, tie 31% of 484 | 183 (51 / 76) | 0.0328 | 2022-23 14/22 (94; 52); 2023-24 8/17 (97; 42); 2024-25 12/23 (148; 44); 2025-26 17/14 (145; 45) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 263 (55) | H 30%, N 35%, tie 35% of 263 | 95 (35 / 35) | 1 | 2020-21 16/16 (127; 45); 2021-22 19/19 (136; 50) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 484 (116) | X 36%, N 33%, tie 31% of 484 | 181 (58 / 64) | 0.651 | 2022-23 15/22 (94; 52); 2023-24 15/8 (97; 42); 2024-25 12/21 (148; 44); 2025-26 16/13 (145; 43) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 263 (55) | X 35%, N 30%, tie 35% of 263 | 95 (39 / 30) | 0.336 | 2020-21 17/13 (127; 45); 2021-22 22/17 (136; 50) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 484 (116) | X 35%, N 34%, tie 31% of 484 | 183 (58 / 68) | 0.423 | 2022-23 15/21 (94; 52); 2023-24 12/12 (97; 42); 2024-25 13/22 (148; 44); 2025-26 18/13 (145; 45) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 263 (55) | X 32%, N 33%, tie 35% of 263 | 95 (37 / 33) | 0.72 | 2020-21 17/14 (127; 45); 2021-22 20/19 (136; 50) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 484 (116) | X 40%, H 28%, tie 31% of 484 | 181 (80 / 42) | 0.000741 | 2022-23 25/12 (94; 52); 2023-24 14/9 (97; 42); 2024-25 25/11 (148; 44); 2025-26 16/10 (145; 43) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 263 (55) | X 37%, H 29%, tie 35% of 263 | 95 (36 / 34) | 0.905 | 2020-21 18/15 (127; 45); 2021-22 18/19 (136; 50) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 484 (116) | X 41%, H 27%, tie 31% of 484 | 183 (83 / 47) | 0.00202 | 2022-23 24/13 (94; 52); 2023-24 18/7 (97; 42); 2024-25 24/11 (148; 44); 2025-26 17/16 (145; 45) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 263 (55) | X 38%, H 27%, tie 35% of 263 | 95 (38 / 31) | 0.47 | 2020-21 17/15 (127; 45); 2021-22 21/16 (136; 50) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 149 (32) | H 42%, N 58%, tie 0% of 149 | 67 (23 / 39) | 0.0559 | 2022-23 7/15 (35; 22); 2023-24 9/5 (31; 15); 2024-25 3/12 (48; 16); 2025-26 4/7 (35; 14) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 77 (11) | H 39%, N 61%, tie 0% of 77 | 32 (10 / 17) | 0.248 | 2020-21 4/10 (44; 17); 2021-22 6/7 (33; 15) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 142 (28) | H 45%, N 55%, tie 0% of 142 | 65 (27 / 35) | 0.374 | 2022-23 9/12 (33; 22); 2023-24 7/7 (28; 15); 2024-25 4/11 (46; 15); 2025-26 7/5 (35; 13) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 73 (10) | H 34%, N 66%, tie 0% of 73 | 31 (9 / 21) | 0.0428 | 2020-21 4/11 (42; 16); 2021-22 5/10 (31; 15) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 149 (32) | X 54%, N 46%, tie 0% of 149 | 67 (33 / 31) | 0.901 | 2022-23 9/13 (35; 22); 2023-24 11/4 (31; 15); 2024-25 6/9 (48; 16); 2025-26 7/5 (35; 14) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 77 (11) | X 52%, N 48%, tie 0% of 77 | 32 (14 / 14) | 1 | 2020-21 7/7 (44; 17); 2021-22 7/7 (33; 15) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 142 (28) | X 56%, N 44%, tie 0% of 142 | 65 (34 / 29) | 0.615 | 2022-23 9/12 (33; 22); 2023-24 10/5 (28; 15); 2024-25 6/9 (46; 15); 2025-26 9/3 (35; 13) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 73 (10) | X 41%, N 59%, tie 0% of 73 | 31 (11 / 18) | 0.265 | 2020-21 5/9 (42; 16); 2021-22 6/9 (31; 15) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 149 (32) | X 66%, H 34%, tie 0% of 149 | 67 (46 / 17) | 0.000337 | 2022-23 17/5 (35; 22); 2023-24 7/6 (31; 15); 2024-25 13/3 (48; 16); 2025-26 9/3 (35; 14) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 77 (11) | X 65%, H 35%, tie 0% of 77 | 32 (18 / 10) | 0.185 | 2020-21 11/4 (44; 17); 2021-22 7/6 (33; 15) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 142 (28) | X 64%, H 36%, tie 0% of 142 | 65 (42 / 19) | 0.00444 | 2022-23 14/7 (33; 22); 2023-24 8/5 (28; 15); 2024-25 12/3 (46; 15); 2025-26 8/4 (35; 13) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 73 (10) | X 71%, H 29%, tie 0% of 73 | 31 (23 / 7) | 0.00522 | 2020-21 12/3 (42; 16); 2021-22 11/4 (31; 15) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 83 (12) | H 43%, N 57%, tie 0% of 83 | 45 (13 / 27) | 0.0385 | 2022-23 4/10 (17; 14); 2023-24 3/4 (15; 10); 2024-25 2/9 (31; 12); 2025-26 4/4 (20; 9) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 46 (5) | H 39%, N 61%, tie 0% of 46 | 23 (10 / 11) | 1 | 2020-21 6/5 (25; 12); 2021-22 4/6 (21; 11) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 78 (11) | H 50%, N 50%, tie 0% of 78 | 42 (16 / 23) | 0.337 | 2022-23 5/8 (15; 13); 2023-24 3/4 (14; 9); 2024-25 3/8 (30; 11); 2025-26 5/3 (19; 9) | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 42 (5) | H 36%, N 64%, tie 0% of 42 | 22 (7 / 12) | 0.359 | 2020-21 4/6 (24; 12); 2021-22 3/6 (18; 10) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 83 (12) | X 58%, N 42%, tie 0% of 83 | 45 (21 / 19) | 0.875 | 2022-23 5/9 (17; 14); 2023-24 5/2 (15; 10); 2024-25 5/6 (31; 12); 2025-26 6/2 (20; 9) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 46 (5) | X 54%, N 46%, tie 0% of 46 | 23 (12 / 8) | 0.503 | 2020-21 8/2 (25; 12); 2021-22 4/6 (21; 11) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 78 (11) | X 62%, N 38%, tie 0% of 78 | 42 (20 / 17) | 0.743 | 2022-23 5/7 (15; 13); 2023-24 4/2 (14; 9); 2024-25 4/7 (30; 11); 2025-26 7/1 (19; 9) | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 42 (5) | X 45%, N 55%, tie 0% of 42 | 22 (7 / 10) | 0.629 | 2020-21 4/4 (24; 12); 2021-22 3/6 (18; 10) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 83 (12) | X 63%, H 37%, tie 0% of 83 | 45 (32 / 11) | 0.00191 | 2022-23 11/3 (17; 14); 2023-24 5/3 (15; 10); 2024-25 10/2 (31; 12); 2025-26 6/3 (20; 9) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 46 (5) | X 67%, H 33%, tie 0% of 46 | 23 (12 / 9) | 0.664 | 2020-21 6/5 (25; 12); 2021-22 6/4 (21; 11) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 78 (11) | X 60%, H 40%, tie 0% of 78 | 42 (25 / 11) | 0.0288 | 2022-23 9/4 (15; 13); 2023-24 4/3 (14; 9); 2024-25 8/1 (30; 11); 2025-26 4/3 (19; 9) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 42 (5) | X 71%, H 29%, tie 0% of 42 | 22 (14 / 6) | 0.115 | 2020-21 8/3 (24; 12); 2021-22 6/3 (18; 10) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 484 | 2.6 | H 2.2, -0.4, 0.5, +0.84; N 2.4, -0.2, 0.5, +0.84; X 2.3, -0.3, 0.5, +0.85 |
| all days | rule's cell | 2020-21 and 2021-22 | 263 | 2.4 | H 1.7, -0.6, 0.1, +0.83; N 2.3, -0.1, 0.2, +0.86; X 2.0, -0.4, 0.2, +0.85 |
| all days | nearest cell | 2022-23 to 2025-26 | 484 | 2.6 | H 1.9, -0.7, 0.5, +0.84; N 2.4, -0.2, 0.5, +0.84; X 2.1, -0.5, 0.5, +0.85 |
| all days | nearest cell | 2020-21 and 2021-22 | 263 | 2.4 | H 1.5, -0.9, 0.1, +0.84; N 2.3, -0.1, 0.2, +0.86; X 1.9, -0.5, 0.2, +0.86 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 149 | 6.4 | H 6.3, -0.1, 2.2, +0.55; N 6.6, +0.2, 2.2, +0.54; X 6.5, +0.0, 1.9, +0.59 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 77 | 6.9 | H 5.5, -1.5, 2.4, +0.50; N 6.8, -0.2, 2.0, +0.58; X 6.1, -0.8, 1.8, +0.61 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 142 | 6.6 | H 5.6, -1.0, 2.3, +0.52; N 6.8, +0.2, 2.2, +0.54; X 6.2, -0.4, 1.8, +0.59 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 73 | 7.0 | H 4.8, -2.3, 2.9, +0.46; N 7.0, -0.0, 1.9, +0.60; X 5.9, -1.1, 2.0, +0.61 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 83 | 8.0 | H 8.8, +0.8, 2.3, +0.60; N 8.7, +0.7, 2.4, +0.53; X 8.7, +0.7, 2.1, +0.64 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 46 | 8.1 | H 7.0, -1.0, 2.8, +0.38; N 8.7, +0.6, 2.5, +0.62; X 7.9, -0.2, 2.2, +0.63 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 78 | 8.1 | H 7.8, -0.4, 2.5, +0.58; N 9.0, +0.9, 2.4, +0.54; X 8.4, +0.2, 2.0, +0.66 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 42 | 8.3 | H 6.1, -2.2, 4.0, +0.30; N 9.0, +0.7, 2.5, +0.62; X 7.6, -0.8, 2.3, +0.59 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=297: fc mean 0.15; obs mean 0.58, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=99: fc mean 0.10; obs mean 0.24, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=175: fc mean 0.09; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=65: fc mean 1.86; obs mean 3.12, median 3.00 [2.00, 4.00], 10th–90th [0.00, 6.60] | n=16 **thin**: fc mean 1.88; obs mean 2.69, median 2.00 [0.75, 4.00], 10th–90th n/a (under 30) | n=28: fc mean 2.08; obs mean 3.68, median 4.00 [3.00, 4.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 3–6 | n=59: fc mean 4.37; obs mean 5.15, median 4.00 [3.00, 7.50], 10th–90th [2.00, 9.00] | n=16 **thin**: fc mean 4.45; obs mean 4.25, median 4.50 [3.75, 5.25], 10th–90th n/a (under 30) | n=27: fc mean 4.08; obs mean 6.70, median 6.00 [3.00, 8.50], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=51: fc mean 8.49; obs mean 8.10, median 7.00 [4.50, 10.50], 10th–90th [3.00, 15.00] | n=11 **thin**: fc mean 8.36; obs mean 6.45, median 6.00 [5.00, 7.50], 10th–90th n/a (under 30) | n=30: fc mean 7.79; obs mean 8.17, median 8.00 [6.00, 11.00], 10th–90th [4.00, 13.00] | description (2025-26 thin) |
| >= 12 | n=12 **thin**: fc mean 16.65; obs mean 12.42, median 11.50 [9.75, 15.50], 10th–90th n/a (under 30) | n=3 | n=3 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=63: hit 73% (46), bust 6% (4); reported 6"+ n=84: missed 18% (15) |
| 2025-26 | said 6"+ n=14 thin: hit 71% (10), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=33: hit 79% (26), bust 6% (2); reported 6"+ n=45: missed 9% (4) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=269: fc mean 0.14; obs mean 0.42, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=89: fc mean 0.10; obs mean 0.16, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=151: fc mean 0.11; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=80: fc mean 1.87; obs mean 2.70, median 2.00 [1.00, 4.00], 10th–90th [0.00, 5.10] | n=23: fc mean 1.89; obs mean 1.83, median 1.00 [0.00, 3.00], 10th–90th n/a (under 30) | n=42: fc mean 1.87; obs mean 2.26, median 2.00 [0.25, 3.75], 10th–90th [0.00, 4.90] | 20+ rows, 2025-26 not thin |
| 3–6 | n=68: fc mean 4.45; obs mean 4.99, median 4.00 [2.00, 7.00], 10th–90th [2.00, 9.00] | n=15 **thin**: fc mean 4.31; obs mean 3.93, median 4.00 [2.50, 5.00], 10th–90th n/a (under 30) | n=33: fc mean 4.67; obs mean 5.52, median 4.00 [3.00, 7.00], 10th–90th [2.20, 10.00] | description (2025-26 thin) |
| 6–12 | n=56: fc mean 8.52; obs mean 7.70, median 7.00 [4.75, 9.00], 10th–90th [4.00, 12.50] | n=16 **thin**: fc mean 8.84; obs mean 6.62, median 6.00 [5.00, 7.25], 10th–90th n/a (under 30) | n=32: fc mean 8.72; obs mean 8.25, median 7.50 [5.75, 11.00], 10th–90th [4.00, 12.90] | description (2025-26 thin) |
| >= 12 | n=11 **thin**: fc mean 16.06; obs mean 13.09, median 12.00 [10.50, 16.50], 10th–90th n/a (under 30) | n=2 | n=5 **thin**: fc mean 14.68; obs mean 11.80, median 13.00 [10.00, 15.00], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=67: hit 70% (47), bust 4% (3); reported 6"+ n=84: missed 13% (11) |
| 2025-26 | said 6"+ n=18 thin: hit 61% (11), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=37: hit 78% (29), bust 0% (0); reported 6"+ n=45: missed 4% (2) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=277: fc mean 0.16; obs mean 0.41, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=94: fc mean 0.13; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=165: fc mean 0.14; obs mean 0.27, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=72: fc mean 1.75; obs mean 2.88, median 2.50 [1.75, 4.00], 10th–90th [0.10, 6.00] | n=19 **thin**: fc mean 1.82; obs mean 2.32, median 2.00 [0.50, 3.50], 10th–90th n/a (under 30) | n=30: fc mean 1.95; obs mean 2.50, median 2.50 [1.00, 4.00], 10th–90th [0.00, 5.00] | description (2025-26 thin) |
| 3–6 | n=70: fc mean 4.28; obs mean 5.04, median 4.00 [3.00, 7.00], 10th–90th [2.00, 9.00] | n=16 **thin**: fc mean 4.39; obs mean 4.19, median 4.50 [3.50, 5.25], 10th–90th n/a (under 30) | n=35: fc mean 4.48; obs mean 5.80, median 5.00 [3.00, 7.50], 10th–90th [3.00, 9.60] | description (2025-26 thin) |
| 6–12 | n=51: fc mean 8.20; obs mean 7.57, median 7.00 [4.50, 9.00], 10th–90th [4.00, 11.00] | n=13 **thin**: fc mean 8.31; obs mean 6.08, median 6.00 [5.00, 7.00], 10th–90th n/a (under 30) | n=29: fc mean 8.17; obs mean 8.69, median 10.00 [6.00, 11.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=14 **thin**: fc mean 15.11; obs mean 13.00, median 12.50 [10.25, 15.75], 10th–90th n/a (under 30) | n=3 | n=4 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=65: hit 72% (47), bust 5% (3); reported 6"+ n=84: missed 14% (12) |
| 2025-26 | said 6"+ n=16 thin: hit 62% (10), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=33: hit 82% (27), bust 3% (1); reported 6"+ n=45: missed 2% (1) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=308: fc mean 0.14; obs mean 0.62, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=105: fc mean 0.11; obs mean 0.34, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=180: fc mean 0.09; obs mean 0.41, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=72: fc mean 1.85; obs mean 3.92, median 3.50 [2.00, 6.00], 10th–90th [1.00, 8.00] | n=15 **thin**: fc mean 1.94; obs mean 3.87, median 4.00 [2.50, 5.00], 10th–90th n/a (under 30) | n=29: fc mean 2.04; obs mean 4.10, median 4.00 [3.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 3–6 | n=52: fc mean 4.41; obs mean 5.40, median 5.00 [4.00, 7.00], 10th–90th [2.00, 9.00] | n=15 **thin**: fc mean 4.54; obs mean 4.40, median 5.00 [3.50, 5.50], 10th–90th n/a (under 30) | n=32: fc mean 4.21; obs mean 7.22, median 6.00 [4.00, 10.00], 10th–90th [3.00, 11.90] | description (2025-26 thin) |
| 6–12 | n=42: fc mean 8.12; obs mean 8.45, median 7.50 [4.25, 11.00], 10th–90th [3.10, 14.90] | n=7 **thin**: fc mean 7.93; obs mean 6.57, median 6.00 [5.50, 7.50], 10th–90th n/a (under 30) | n=20: fc mean 7.74; obs mean 8.95, median 10.00 [5.75, 12.25], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=10 **thin**: fc mean 15.39; obs mean 13.20, median 11.50 [10.00, 16.50], 10th–90th n/a (under 30) | n=3 | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=52: hit 77% (40), bust 6% (3); reported 6"+ n=84: missed 29% (24) |
| 2025-26 | said 6"+ n=10 thin: hit 80% (8), bust 0% (0); reported 6"+ n=15 thin: missed 20% (3) |
| 2020-21 and 2021-22 (description) | said 6"+ n=22: hit 77% (17), bust 5% (1); reported 6"+ n=45: missed 16% (7) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=269: fc mean 0.14; obs mean 0.42, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=89: fc mean 0.10; obs mean 0.16, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=151: fc mean 0.11; obs mean 0.17, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=80: fc mean 1.87; obs mean 2.70, median 2.00 [1.00, 4.00], 10th–90th [0.00, 5.10] | n=23: fc mean 1.89; obs mean 1.83, median 1.00 [0.00, 3.00], 10th–90th n/a (under 30) | n=42: fc mean 1.87; obs mean 2.26, median 2.00 [0.25, 3.75], 10th–90th [0.00, 4.90] | 20+ rows, 2025-26 not thin |
| 3–6 | n=68: fc mean 4.45; obs mean 4.99, median 4.00 [2.00, 7.00], 10th–90th [2.00, 9.00] | n=15 **thin**: fc mean 4.31; obs mean 3.93, median 4.00 [2.50, 5.00], 10th–90th n/a (under 30) | n=33: fc mean 4.67; obs mean 5.52, median 4.00 [3.00, 7.00], 10th–90th [2.20, 10.00] | description (2025-26 thin) |
| 6–12 | n=56: fc mean 8.52; obs mean 7.70, median 7.00 [4.75, 9.00], 10th–90th [4.00, 12.50] | n=16 **thin**: fc mean 8.84; obs mean 6.62, median 6.00 [5.00, 7.25], 10th–90th n/a (under 30) | n=32: fc mean 8.72; obs mean 8.25, median 7.50 [5.75, 11.00], 10th–90th [4.00, 12.90] | description (2025-26 thin) |
| >= 12 | n=11 **thin**: fc mean 16.06; obs mean 13.09, median 12.00 [10.50, 16.50], 10th–90th n/a (under 30) | n=2 | n=5 **thin**: fc mean 14.68; obs mean 11.80, median 13.00 [10.00, 15.00], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=67: hit 70% (47), bust 4% (3); reported 6"+ n=84: missed 13% (11) |
| 2025-26 | said 6"+ n=18 thin: hit 61% (11), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=37: hit 78% (29), bust 0% (0); reported 6"+ n=45: missed 4% (2) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=287: fc mean 0.17; obs mean 0.49, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=97: fc mean 0.14; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.40] | n=166: fc mean 0.14; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=73: fc mean 1.88; obs mean 3.01, median 3.00 [2.00, 4.00], 10th–90th [1.00, 6.00] | n=20: fc mean 1.97; obs mean 2.10, median 2.00 [0.75, 3.25], 10th–90th n/a (under 30) | n=33: fc mean 1.93; obs mean 2.73, median 3.00 [1.00, 4.00], 10th–90th [0.00, 5.00] | 20+ rows, 2025-26 not thin |
| 3–6 | n=65: fc mean 4.31; obs mean 5.14, median 4.00 [3.00, 7.00], 10th–90th [2.00, 9.00] | n=14 **thin**: fc mean 4.57; obs mean 4.43, median 4.50 [3.25, 5.75], 10th–90th n/a (under 30) | n=34: fc mean 4.54; obs mean 6.15, median 6.00 [3.25, 8.00], 10th–90th [3.00, 10.00] | description (2025-26 thin) |
| 6–12 | n=48: fc mean 8.18; obs mean 8.15, median 7.00 [5.00, 10.00], 10th–90th [4.00, 13.00] | n=11 **thin**: fc mean 8.05; obs mean 6.64, median 6.00 [5.00, 7.50], 10th–90th n/a (under 30) | n=28: fc mean 8.11; obs mean 8.82, median 9.00 [6.00, 12.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=11 **thin**: fc mean 14.79; obs mean 14.09, median 15.00 [11.00, 16.50], 10th–90th n/a (under 30) | n=3 | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=59: hit 78% (46), bust 2% (1); reported 6"+ n=84: missed 17% (14) |
| 2025-26 | said 6"+ n=14 thin: hit 71% (10), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=30: hit 80% (24), bust 3% (1); reported 6"+ n=45: missed 4% (2) |

#### W1: Aspen Snowmass

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 570 (132) | H 27%, N 34%, tie 39% of 570 | 180 (52 / 75) | 0.0505 | 2022-23 14/22 (146; 51); 2023-24 10/16 (140; 40); 2024-25 14/21 (144; 48); 2025-26 14/16 (140; 41) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (65) | H 28%, N 30%, tie 43% of 272 | 100 (33 / 35) | 0.904 | 2020-21 21/18 (128; 53); 2021-22 12/17 (144; 47) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 570 (132) | X 30%, N 31%, tie 39% of 570 | 180 (60 / 67) | 0.595 | 2022-23 18/17 (146; 51); 2023-24 10/16 (140; 40); 2024-25 15/20 (144; 48); 2025-26 17/14 (140; 41) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (65) | X 29%, N 28%, tie 43% of 272 | 100 (36 / 34) | 0.905 | 2020-21 21/18 (128; 53); 2021-22 15/16 (144; 47) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 570 (132) | X 36%, H 25%, tie 39% of 570 | 180 (80 / 49) | 0.00801 | 2022-23 23/13 (146; 51); 2023-24 18/9 (140; 40); 2024-25 23/14 (144; 48); 2025-26 16/13 (140; 41) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 272 (65) | X 31%, H 26%, tie 43% of 272 | 100 (38 / 29) | 0.328 | 2020-21 20/18 (128; 53); 2021-22 18/11 (144; 47) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 117 (29) | H 41%, N 59%, tie 0% of 117 | 58 (24 / 29) | 0.583 | 2022-23 6/10 (45; 17); 2023-24 6/7 (29; 15); 2024-25 7/6 (23; 13); 2025-26 5/6 (20; 13) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 56 (13) | H 52%, N 48%, tie 0% of 56 | 34 (19 / 12) | 0.281 | 2020-21 11/5 (23; 18); 2021-22 8/7 (33; 16) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 117 (29) | X 50%, N 50%, tie 0% of 117 | 58 (27 / 20) | 0.382 | 2022-23 8/5 (45; 17); 2023-24 6/6 (29; 15); 2024-25 7/5 (23; 13); 2025-26 6/4 (20; 13) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 56 (13) | X 59%, N 41%, tie 0% of 56 | 34 (22 / 10) | 0.0501 | 2020-21 11/5 (23; 18); 2021-22 11/5 (33; 16) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 117 (29) | X 66%, H 34%, tie 0% of 117 | 58 (31 / 22) | 0.272 | 2022-23 10/6 (45; 17); 2023-24 8/5 (29; 15); 2024-25 7/6 (23; 13); 2025-26 6/5 (20; 13) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 56 (13) | X 55%, H 45%, tie 0% of 56 | 34 (16 / 15) | 1 | 2020-21 8/8 (23; 18); 2021-22 8/7 (33; 16) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 63 (16) | H 24%, N 76%, tie 0% of 63 | 39 (7 / 29) | 0.000313 | 2022-23 2/9 (21; 13); 2023-24 1/6 (16; 8); 2024-25 2/6 (12; 8); 2025-26 2/8 (14; 10) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 29 (7) | H 45%, N 55%, tie 0% of 29 | 17 (9 / 6) | 0.607 | 2020-21 5/0 (7; 6); 2021-22 4/6 (22; 11) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 63 (16) | X 37%, N 63%, tie 0% of 63 | 39 (11 / 21) | 0.11 | 2022-23 5/4 (21; 13); 2023-24 1/6 (16; 8); 2024-25 2/5 (12; 8); 2025-26 3/6 (14; 10) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 29 (7) | X 59%, N 41%, tie 0% of 29 | 17 (13 / 3) | 0.0213 | 2020-21 5/0 (7; 6); 2021-22 8/3 (22; 11) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 63 (16) | X 83%, H 17%, tie 0% of 63 | 39 (31 / 6) | 4.13e-05 | 2022-23 10/2 (21; 13); 2023-24 7/0 (16; 8); 2024-25 6/2 (12; 8); 2025-26 8/2 (14; 10) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 29 (7) | X 59%, H 41%, tie 0% of 29 | 17 (7 / 8) | 1 | 2020-21 1/4 (7; 6); 2021-22 6/4 (22; 11) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 570 | 1.7 | H 1.8, +0.0, 0.1, +0.84; N 1.2, -0.6, 0.1, +0.84; X 1.5, -0.3, 0.1, +0.84 |
| all days | rule's cell | 2020-21 and 2021-22 | 272 | 1.8 | H 1.8, +0.0, 0.1, +0.84; N 1.3, -0.5, 0.0, +0.86; X 1.6, -0.2, 0.1, +0.85 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 117 | 5.7 | H 7.2, +1.5, 2.9, +0.40; N 4.6, -1.1, 1.9, +0.53; X 5.9, +0.2, 2.0, +0.49 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 56 | 6.5 | H 7.5, +1.0, 2.2, +0.72; N 4.9, -1.6, 1.7, +0.74; X 6.2, -0.3, 1.5, +0.75 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 63 | 7.0 | H 9.9, +2.9, 3.6, +0.32; N 6.0, -1.0, 1.9, +0.61; X 8.0, +1.0, 2.4, +0.46 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 29 | 9.1 | H 10.9, +1.8, 3.0, +0.43; N 7.0, -2.2, 2.4, +0.42; X 8.9, -0.2, 2.3, +0.51 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=391: fc mean 0.10; obs mean 0.32, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=111: fc mean 0.07; obs mean 0.14, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=182: fc mean 0.08; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=67: fc mean 1.86; obs mean 3.01, median 2.00 [1.00, 4.50], 10th–90th [1.00, 6.00] | n=11 **thin**: fc mean 1.92; obs mean 2.18, median 2.00 [2.00, 2.50], 10th–90th n/a (under 30) | n=39: fc mean 1.86; obs mean 2.15, median 2.00 [1.00, 3.00], 10th–90th [0.00, 5.00] | description (2025-26 thin) |
| 3–6 | n=52: fc mean 4.27; obs mean 4.56, median 5.00 [2.00, 6.00], 10th–90th [1.00, 8.90] | n=7 **thin**: fc mean 4.53; obs mean 7.14, median 7.00 [6.50, 8.00], 10th–90th n/a (under 30) | n=23: fc mean 4.18; obs mean 3.91, median 3.00 [3.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=45: fc mean 8.05; obs mean 5.69, median 5.00 [4.00, 7.00], 10th–90th [3.00, 9.00] | n=7 **thin**: fc mean 7.86; obs mean 7.00, median 6.00 [5.00, 9.00], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 8.46; obs mean 7.47, median 7.00 [6.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=15 **thin**: fc mean 16.84; obs mean 10.53, median 10.00 [9.00, 11.50], 10th–90th n/a (under 30) | n=4 | n=11 **thin**: fc mean 15.47; obs mean 12.09, median 11.00 [8.00, 15.50], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=60: hit 52% (31), bust 7% (4); reported 6"+ n=64: missed 22% (14) |
| 2025-26 | said 6"+ n=11 thin: hit 82% (9), bust 0% (0); reported 6"+ n=16 thin: missed 6% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=28: hit 89% (25), bust 0% (0); reported 6"+ n=33: missed 9% (3) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=408: fc mean 0.12; obs mean 0.36, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=113: fc mean 0.10; obs mean 0.15, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=189: fc mean 0.11; obs mean 0.28, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=77: fc mean 1.85; obs mean 3.82, median 3.00 [2.00, 6.00], 10th–90th [1.00, 7.00] | n=11 **thin**: fc mean 2.11; obs mean 3.55, median 2.00 [2.00, 5.50], 10th–90th n/a (under 30) | n=44: fc mean 1.88; obs mean 2.95, median 3.00 [2.00, 4.00], 10th–90th [1.00, 5.00] | description (2025-26 thin) |
| 3–6 | n=58: fc mean 4.06; obs mean 4.91, median 5.00 [3.00, 6.00], 10th–90th [1.00, 8.00] | n=8 **thin**: fc mean 4.05; obs mean 5.75, median 6.00 [4.50, 6.25], 10th–90th n/a (under 30) | n=20: fc mean 4.18; obs mean 6.10, median 6.00 [3.00, 8.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=24: fc mean 8.00; obs mean 8.83, median 9.00 [8.00, 10.25], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 7.99; obs mean 9.14, median 9.00 [8.50, 9.50], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 7.71; obs mean 9.47, median 8.00 [6.00, 11.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=3 | n=1 | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=27: hit 85% (23), bust 4% (1); reported 6"+ n=64: missed 33% (21) |
| 2025-26 | said 6"+ n=8 thin: hit 100% (8), bust 0% (0); reported 6"+ n=16 thin: missed 19% (3) |
| 2020-21 and 2021-22 (description) | said 6"+ n=19 thin: hit 89% (17), bust 0% (0); reported 6"+ n=33: missed 12% (4) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=396: fc mean 0.12; obs mean 0.27, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=111: fc mean 0.09; obs mean 0.08, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=184: fc mean 0.11; obs mean 0.21, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=72: fc mean 1.85; obs mean 3.54, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=9 **thin**: fc mean 1.68; obs mean 2.56, median 2.00 [2.00, 3.00], 10th–90th n/a (under 30) | n=43: fc mean 1.89; obs mean 2.79, median 3.00 [1.50, 4.00], 10th–90th [0.20, 5.00] | description (2025-26 thin) |
| 3–6 | n=62: fc mean 4.38; obs mean 5.05, median 5.00 [3.00, 7.00], 10th–90th [1.00, 8.90] | n=12 **thin**: fc mean 4.31; obs mean 6.17, median 6.50 [4.75, 7.00], 10th–90th n/a (under 30) | n=23: fc mean 4.29; obs mean 4.74, median 5.00 [3.00, 6.50], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=33: fc mean 8.09; obs mean 6.76, median 5.00 [5.00, 9.00], 10th–90th [3.00, 11.80] | n=6 **thin**: fc mean 8.51; obs mean 8.67, median 9.00 [6.75, 9.75], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 8.86; obs mean 9.82, median 8.00 [6.00, 11.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=7 **thin**: fc mean 16.27; obs mean 11.29, median 10.00 [8.50, 11.00], 10th–90th n/a (under 30) | n=2 | n=5 **thin**: fc mean 14.40; obs mean 10.80, median 10.00 [9.00, 14.00], 10th–90th n/a (under 30) | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=40: hit 58% (23), bust 5% (2); reported 6"+ n=64: missed 23% (15) |
| 2025-26 | said 6"+ n=8 thin: hit 100% (8), bust 0% (0); reported 6"+ n=16 thin: missed 0% (0) |
| 2020-21 and 2021-22 (description) | said 6"+ n=22: hit 95% (21), bust 0% (0); reported 6"+ n=33: missed 9% (3) |

#### W1: Winter Park

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 603 (145) | H 36%, N 29%, tie 35% of 603 | 214 (81 / 64) | 0.184 | 2022-23 27/16 (150; 60); 2023-24 12/18 (151; 51); 2024-25 17/18 (151; 49); 2025-26 25/12 (151; 54) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 282 (65) | H 37%, N 24%, tie 39% of 282 | 99 (45 / 25) | 0.0225 | 2020-21 25/9 (132; 46); 2021-22 20/16 (150; 53) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 603 (145) | H 31%, N 30%, tie 38% of 603 | 212 (73 / 70) | 0.867 | 2022-23 24/17 (150; 60); 2023-24 11/21 (151; 49); 2024-25 15/18 (151; 49); 2025-26 23/14 (151; 54) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 282 (65) | H 35%, N 26%, tie 39% of 282 | 99 (44 / 32) | 0.207 | 2020-21 26/9 (132; 46); 2021-22 18/23 (150; 53) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 603 (145) | X 38%, N 27%, tie 35% of 603 | 214 (87 / 55) | 0.00904 | 2022-23 28/14 (150; 60); 2023-24 14/16 (151; 51); 2024-25 19/15 (151; 49); 2025-26 26/10 (151; 54) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 282 (65) | X 39%, N 23%, tie 39% of 282 | 99 (46 / 24) | 0.0115 | 2020-21 26/8 (132; 46); 2021-22 20/16 (150; 53) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 603 (145) | X 33%, N 28%, tie 38% of 603 | 212 (80 / 62) | 0.153 | 2022-23 27/15 (150; 60); 2023-24 12/20 (151; 49); 2024-25 17/14 (151; 49); 2025-26 24/13 (151; 54) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 282 (65) | X 37%, N 24%, tie 39% of 282 | 99 (45 / 30) | 0.105 | 2020-21 26/9 (132; 46); 2021-22 19/21 (150; 53) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 603 (145) | X 32%, H 33%, tie 35% of 603 | 214 (72 / 73) | 1 | 2022-23 18/24 (150; 60); 2023-24 18/10 (151; 51); 2024-25 21/16 (151; 49); 2025-26 15/23 (151; 54) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 282 (65) | X 26%, H 35%, tie 39% of 282 | 99 (28 / 42) | 0.12 | 2020-21 10/24 (132; 46); 2021-22 18/18 (150; 53) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 603 (145) | X 32%, H 29%, tie 38% of 603 | 212 (77 / 67) | 0.453 | 2022-23 19/22 (150; 60); 2023-24 21/9 (151; 49); 2024-25 20/15 (151; 49); 2025-26 17/21 (151; 54) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 282 (65) | X 27%, H 34%, tie 39% of 282 | 99 (35 / 41) | 0.567 | 2020-21 10/25 (132; 46); 2021-22 25/16 (150; 53) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 113 (23) | H 57%, N 43%, tie 0% of 113 | 65 (33 / 21) | 0.134 | 2022-23 11/5 (31; 19); 2023-24 9/5 (29; 17); 2024-25 3/7 (29; 13); 2025-26 10/4 (24; 16) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 51 (16) | H 61%, N 39%, tie 0% of 51 | 32 (19 / 9) | 0.0872 | 2020-21 10/4 (24; 16); 2021-22 9/5 (27; 16) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 99 (20) | H 48%, N 52%, tie 0% of 99 | 59 (24 / 27) | 0.78 | 2022-23 7/6 (23; 16); 2023-24 8/5 (26; 15); 2024-25 3/9 (28; 13); 2025-26 6/7 (22; 15) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 42 (15) | H 52%, N 48%, tie 0% of 42 | 27 (13 / 10) | 0.678 | 2020-21 6/4 (18; 12); 2021-22 7/6 (24; 15) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 113 (23) | X 63%, N 37%, tie 0% of 113 | 65 (38 / 15) | 0.00219 | 2022-23 13/3 (31; 19); 2023-24 10/4 (29; 17); 2024-25 4/6 (29; 13); 2025-26 11/2 (24; 16) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 51 (16) | X 67%, N 33%, tie 0% of 51 | 32 (22 / 7) | 0.00813 | 2020-21 12/3 (24; 16); 2021-22 10/4 (27; 16) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 99 (20) | X 55%, N 45%, tie 0% of 99 | 59 (28 / 22) | 0.48 | 2022-23 8/5 (23; 16); 2023-24 9/4 (26; 15); 2024-25 4/7 (28; 13); 2025-26 7/6 (22; 15) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 42 (15) | X 55%, N 45%, tie 0% of 42 | 27 (14 / 9) | 0.405 | 2020-21 6/4 (18; 12); 2021-22 8/5 (24; 15) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 113 (23) | X 52%, H 48%, tie 0% of 113 | 65 (28 / 26) | 0.892 | 2022-23 6/10 (31; 19); 2023-24 5/7 (29; 17); 2024-25 10/1 (29; 13); 2025-26 7/8 (24; 16) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 51 (16) | X 47%, H 53%, tie 0% of 51 | 32 (13 / 15) | 0.851 | 2020-21 5/9 (24; 16); 2021-22 8/6 (27; 16) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 99 (20) | X 60%, H 40%, tie 0% of 99 | 59 (31 / 20) | 0.161 | 2022-23 7/6 (23; 16); 2023-24 6/6 (26; 15); 2024-25 10/2 (28; 13); 2025-26 8/6 (22; 15) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 42 (15) | X 57%, H 43%, tie 0% of 42 | 27 (14 / 9) | 0.405 | 2020-21 5/5 (18; 12); 2021-22 9/4 (24; 15) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 46 (10) | H 50%, N 50%, tie 0% of 46 | 32 (15 / 13) | 0.851 | 2022-23 4/2 (6; 6) x; 2023-24 5/3 (16; 11); 2024-25 1/6 (15; 8); 2025-26 5/2 (9; 7) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 17 thin (6) | H 47%, N 53%, tie 0% of 17 | 12 (3 / 4) | 1 | 2020-21 1/2 (5; 4); 2021-22 2/2 (12; 8) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 39 (9) | H 38%, N 62%, tie 0% of 39 | 28 (7 / 15) | 0.134 | 2022-23 0/3 (3; 3) x; 2023-24 4/3 (15; 11); 2024-25 1/6 (14; 8); 2025-26 2/3 (7; 6) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 14 thin (6) | H 36%, N 64%, tie 0% of 14 | 11 (3 / 6) | 0.508 | 2020-21 1/3 (4; 4); 2021-22 2/3 (10; 7) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 46 (10) | X 54%, N 46%, tie 0% of 46 | 32 (17 / 11) | 0.345 | 2022-23 5/1 (6; 6) x; 2023-24 6/2 (16; 11); 2024-25 1/6 (15; 8); 2025-26 5/2 (9; 7) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 17 thin (6) | X 47%, N 53%, tie 0% of 17 | 12 (3 / 4) | 1 | 2020-21 1/2 (5; 4); 2021-22 2/2 (12; 8) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 39 (9) | X 46%, N 54%, tie 0% of 39 | 28 (10 / 13) | 0.678 | 2022-23 1/2 (3; 3) x; 2023-24 5/2 (15; 11); 2024-25 2/6 (14; 8); 2025-26 2/3 (7; 6) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 14 thin (6) | X 43%, N 57%, tie 0% of 14 | 11 (4 / 5) | 1 | 2020-21 1/3 (4; 4); 2021-22 3/2 (10; 7) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 46 (10) | X 61%, H 39%, tie 0% of 46 | 32 (18 / 10) | 0.185 | 2022-23 3/3 (6; 6) x; 2023-24 4/4 (16; 11); 2024-25 7/0 (15; 8); 2025-26 4/3 (9; 7) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 17 thin (6) | X 59%, H 41%, tie 0% of 17 | 12 (5 / 3) | 0.727 | 2020-21 2/1 (5; 4); 2021-22 3/2 (12; 8) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 39 (9) | X 69%, H 31%, tie 0% of 39 | 28 (17 / 6) | 0.0347 | 2022-23 3/0 (3; 3) x; 2023-24 3/4 (15; 11); 2024-25 7/0 (14; 8); 2025-26 4/2 (7; 6) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 14 thin (6) | X 71%, H 29%, tie 0% of 14 | 11 (7 / 3) | 0.344 | 2020-21 3/1 (4; 4); 2021-22 4/2 (10; 7) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 603 | 1.8 | H 1.3, -0.6, 0.2, +0.83; N 1.2, -0.6, 0.2, +0.76; X 1.2, -0.6, 0.2, +0.82 |
| all days | rule's cell | 2020-21 and 2021-22 | 282 | 1.6 | H 1.3, -0.3, 0.1, +0.81; N 1.0, -0.5, 0.2, +0.70; X 1.2, -0.4, 0.2, +0.79 |
| all days | nearest cell | 2022-23 to 2025-26 | 603 | 1.8 | H 1.0, -0.9, 0.1, +0.83; N 1.2, -0.6, 0.2, +0.76; X 1.1, -0.7, 0.2, +0.82 |
| all days | nearest cell | 2020-21 and 2021-22 | 282 | 1.6 | H 1.0, -0.6, 0.0, +0.81; N 1.0, -0.5, 0.2, +0.70; X 1.0, -0.5, 0.2, +0.78 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 113 | 5.8 | H 5.0, -0.8, 2.1, +0.55; N 4.9, -0.9, 2.2, +0.37; X 4.9, -0.9, 1.9, +0.54 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 51 | 4.9 | H 5.5, +0.6, 1.8, +0.39; N 4.1, -0.7, 2.1, +0.13; X 4.8, -0.1, 2.0, +0.31 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 99 | 6.1 | H 4.1, -2.0, 2.2, +0.53; N 5.3, -0.8, 2.2, +0.40; X 4.7, -1.4, 2.0, +0.53 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 42 | 4.9 | H 4.7, -0.2, 1.9, +0.43; N 4.5, -0.4, 2.1, +0.18; X 4.6, -0.3, 1.7, +0.40 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 46 | 8.2 | H 7.4, -0.8, 3.2, +0.31; N 7.3, -0.9, 2.7, +0.18; X 7.3, -0.8, 2.7, +0.30 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 17 | 6.5 | H 9.1, +2.6, 3.5, +0.15; N 6.2, -0.2, 2.7, +0.28; X 7.6, +1.2, 3.1, +0.20 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 39 | 8.1 | H 6.0, -2.1, 3.4, +0.34; N 7.9, -0.2, 2.5, +0.27; X 6.9, -1.2, 2.7, +0.40 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 14 | 6.5 | H 7.9, +1.4, 4.0, +0.11; N 6.7, +0.2, 3.0, +0.36; X 7.3, +0.8, 3.7, +0.33 |

H on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=422: fc mean 0.13; obs mean 0.57, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=124: fc mean 0.11; obs mean 0.49, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=197: fc mean 0.11; obs mean 0.41, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=93: fc mean 1.94; obs mean 3.02, median 3.00 [1.00, 4.00], 10th–90th [0.00, 6.80] | n=11 **thin**: fc mean 1.93; obs mean 2.18, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=40: fc mean 1.90; obs mean 3.35, median 3.00 [1.00, 5.00], 10th–90th [1.00, 7.10] | description (2025-26 thin) |
| 3–6 | n=55: fc mean 4.24; obs mean 5.24, median 5.00 [3.00, 6.50], 10th–90th [2.00, 9.00] | n=9 **thin**: fc mean 3.85; obs mean 4.44, median 5.00 [4.00, 6.00], 10th–90th n/a (under 30) | n=29: fc mean 4.13; obs mean 4.07, median 4.00 [2.00, 6.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=29: fc mean 8.29; obs mean 8.52, median 7.00 [5.00, 12.00], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 7.77; obs mean 8.14, median 7.00 [6.50, 11.00], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 8.68; obs mean 6.50, median 7.00 [5.00, 8.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=4 | none | n=2 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=33: hit 70% (23), bust 6% (2); reported 6"+ n=67: missed 27% (18) |
| 2025-26 | said 6"+ n=7 thin: hit 86% (6), bust 14% (1); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=16 thin: hit 69% (11), bust 19% (3); reported 6"+ n=29: missed 34% (10) |

N on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=427: fc mean 0.14; obs mean 0.64, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=113: fc mean 0.13; obs mean 0.41, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=197: fc mean 0.12; obs mean 0.60, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=91: fc mean 1.84; obs mean 3.35, median 3.00 [1.00, 5.00], 10th–90th [0.00, 6.00] | n=16 **thin**: fc mean 1.89; obs mean 2.38, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=52: fc mean 1.92; obs mean 3.13, median 2.00 [1.00, 5.25], 10th–90th [0.00, 7.00] | description (2025-26 thin) |
| 3–6 | n=53: fc mean 4.29; obs mean 4.62, median 5.00 [2.00, 6.00], 10th–90th [1.00, 9.00] | n=16 **thin**: fc mean 4.37; obs mean 3.44, median 2.00 [1.00, 5.25], 10th–90th n/a (under 30) | n=25: fc mean 3.91; obs mean 3.92, median 4.00 [2.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=28: fc mean 7.81; obs mean 7.68, median 7.00 [4.00, 9.25], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 8.92; obs mean 7.17, median 7.00 [4.75, 9.25], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 8.00; obs mean 7.00, median 7.00 [6.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=4 | none | n=1 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=32: hit 69% (22), bust 9% (3); reported 6"+ n=67: missed 40% (27) |
| 2025-26 | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=10 thin: missed 20% (2) |
| 2020-21 and 2021-22 (description) | said 6"+ n=8 thin: hit 88% (7), bust 12% (1); reported 6"+ n=29: missed 55% (16) |

X on W1's rows (rule's cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=415: fc mean 0.14; obs mean 0.54, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=117: fc mean 0.13; obs mean 0.48, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=202: fc mean 0.16; obs mean 0.58, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=102: fc mean 1.89; obs mean 2.92, median 3.00 [1.00, 4.00], 10th–90th [0.10, 6.00] | n=17 **thin**: fc mean 1.98; obs mean 1.59, median 1.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=38: fc mean 2.00; obs mean 2.79, median 2.00 [1.00, 4.00], 10th–90th [0.00, 6.00] | description (2025-26 thin) |
| 3–6 | n=55: fc mean 4.17; obs mean 5.67, median 5.00 [3.00, 7.00], 10th–90th [2.00, 9.00] | n=11 **thin**: fc mean 4.49; obs mean 5.09, median 5.00 [3.00, 6.00], 10th–90th n/a (under 30) | n=32: fc mean 4.04; obs mean 4.69, median 4.00 [2.75, 7.00], 10th–90th [2.00, 8.00] | description (2025-26 thin) |
| 6–12 | n=30: fc mean 8.25; obs mean 8.20, median 7.00 [5.00, 11.50], 10th–90th [2.90, 15.00] | n=6 **thin**: fc mean 8.02; obs mean 7.17, median 7.00 [4.75, 9.25], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 8.61; obs mean 6.22, median 6.00 [5.00, 8.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=1 | none | n=1 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=31: hit 65% (20), bust 10% (3); reported 6"+ n=67: missed 30% (20) |
| 2025-26 | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 and 2021-22 (description) | said 6"+ n=10 thin: hit 70% (7), bust 20% (2); reported 6"+ n=29: missed 38% (11) |

H on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=451: fc mean 0.12; obs mean 0.70, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=127: fc mean 0.08; obs mean 0.54, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=204: fc mean 0.09; obs mean 0.52, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=91: fc mean 1.98; obs mean 3.68, median 3.00 [2.00, 5.00], 10th–90th [1.00, 7.00] | n=14 **thin**: fc mean 2.00; obs mean 3.00, median 2.50 [1.25, 4.75], 10th–90th n/a (under 30) | n=50: fc mean 1.82; obs mean 3.52, median 3.50 [1.00, 5.75], 10th–90th [1.00, 7.10] | description (2025-26 thin) |
| 3–6 | n=40: fc mean 4.19; obs mean 6.10, median 6.00 [3.75, 8.00], 10th–90th [2.90, 10.10] | n=6 **thin**: fc mean 3.96; obs mean 6.67, median 6.00 [5.25, 6.75], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 4.37; obs mean 5.35, median 5.00 [4.00, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=21: fc mean 8.26; obs mean 9.76, median 9.00 [6.00, 14.00], 10th–90th n/a (under 30) | n=4 | n=11 **thin**: fc mean 8.81; obs mean 6.27, median 6.00 [3.50, 8.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | none | none | none | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=21: hit 76% (16), bust 5% (1); reported 6"+ n=67: missed 45% (30) |
| 2025-26 | said 6"+ n=4 thin: hit 75% (3), bust 25% (1); reported 6"+ n=10 thin: missed 30% (3) |
| 2020-21 and 2021-22 (description) | said 6"+ n=11 thin: hit 64% (7), bust 27% (3); reported 6"+ n=29: missed 52% (15) |

N on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=427: fc mean 0.14; obs mean 0.64, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=113: fc mean 0.13; obs mean 0.41, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=197: fc mean 0.12; obs mean 0.60, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=91: fc mean 1.84; obs mean 3.35, median 3.00 [1.00, 5.00], 10th–90th [0.00, 6.00] | n=16 **thin**: fc mean 1.89; obs mean 2.38, median 2.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=52: fc mean 1.92; obs mean 3.13, median 2.00 [1.00, 5.25], 10th–90th [0.00, 7.00] | description (2025-26 thin) |
| 3–6 | n=53: fc mean 4.29; obs mean 4.62, median 5.00 [2.00, 6.00], 10th–90th [1.00, 9.00] | n=16 **thin**: fc mean 4.37; obs mean 3.44, median 2.00 [1.00, 5.25], 10th–90th n/a (under 30) | n=25: fc mean 3.91; obs mean 3.92, median 4.00 [2.00, 5.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=28: fc mean 7.81; obs mean 7.68, median 7.00 [4.00, 9.25], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 8.92; obs mean 7.17, median 7.00 [4.75, 9.25], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 8.00; obs mean 7.00, median 7.00 [6.00, 9.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=4 | none | n=1 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=32: hit 69% (22), bust 9% (3); reported 6"+ n=67: missed 40% (27) |
| 2025-26 | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=10 thin: missed 20% (2) |
| 2020-21 and 2021-22 (description) | said 6"+ n=8 thin: hit 88% (7), bust 12% (1); reported 6"+ n=29: missed 55% (16) |

X on W1's rows (nearest cell):

| forecast bin | 2022-23 to 2025-26 | 2025-26 | 2020-21 and 2021-22 (description) | status |
|---|---|---|---|---|
| < 1 | n=428: fc mean 0.14; obs mean 0.59, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.00] | n=119: fc mean 0.13; obs mean 0.49, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=203: fc mean 0.14; obs mean 0.60, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | 20+ rows, 2025-26 not thin |
| 1–3 | n=104: fc mean 1.87; obs mean 3.21, median 3.00 [1.00, 4.25], 10th–90th [1.00, 6.00] | n=17 **thin**: fc mean 1.97; obs mean 1.88, median 1.00 [1.00, 3.00], 10th–90th n/a (under 30) | n=44: fc mean 1.89; obs mean 3.14, median 2.50 [1.00, 4.50], 10th–90th [0.30, 6.70] | description (2025-26 thin) |
| 3–6 | n=45: fc mean 4.17; obs mean 6.04, median 6.00 [4.00, 8.00], 10th–90th [3.00, 9.00] | n=10 **thin**: fc mean 4.30; obs mean 5.60, median 5.50 [4.25, 6.75], 10th–90th n/a (under 30) | n=25: fc mean 3.75; obs mean 4.52, median 4.00 [2.00, 7.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| 6–12 | n=25: fc mean 7.75; obs mean 8.84, median 7.00 [5.00, 13.00], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 7.43; obs mean 7.20, median 7.00 [4.00, 10.00], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 7.69; obs mean 6.22, median 6.00 [5.00, 8.00], 10th–90th n/a (under 30) | description (2025-26 thin) |
| >= 12 | n=1 | none | n=1 | description (thin) |

| span | big days |
|---|---|
| 2022-23 to 2025-26 | said 6"+ n=26: hit 69% (18), bust 8% (2); reported 6"+ n=67: missed 37% (25) |
| 2025-26 | said 6"+ n=5 thin: hit 60% (3), bust 20% (1); reported 6"+ n=10 thin: missed 20% (2) |
| 2020-21 and 2021-22 (description) | said 6"+ n=10 thin: hit 70% (7), bust 20% (2); reported 6"+ n=29: missed 48% (14) |

### W2, eve (18Z to the report; N 12 h older than H): quiet mornings

#### W2-quiet: Alta-Collins (stake) snow

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 463 (463) | H 24%, N 19%, tie 57% of 463 | 190 (76 / 57) | 0.118 | 2022-23 20/16 (101; 52); 2023-24 15/19 (113; 48); 2024-25 22/12 (118; 51); 2025-26 19/10 (131; 39) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 229 (229) | H 20%, N 20%, tie 60% of 229 | 95 (33 / 32) | 1 | 2020-21 20/16 (107; 51); 2021-22 13/16 (122; 44) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 463 (463) | H 24%, N 19%, tie 58% of 463 | 190 (74 / 59) | 0.225 | 2022-23 19/18 (101; 52); 2023-24 14/22 (113; 48); 2024-25 22/10 (118; 51); 2025-26 19/9 (131; 39) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 229 (229) | H 21%, N 19%, tie 60% of 229 | 95 (33 / 30) | 0.801 | 2020-21 19/18 (107; 51); 2021-22 14/12 (122; 44) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 463 (463) | X 27%, N 16%, tie 57% of 463 | 190 (90 / 45) | 0.000134 | 2022-23 21/15 (101; 52); 2023-24 19/16 (113; 48); 2024-25 27/8 (118; 51); 2025-26 23/6 (131; 39) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 229 (229) | X 22%, N 18%, tie 60% of 229 | 95 (37 / 28) | 0.321 | 2020-21 23/13 (107; 51); 2021-22 14/15 (122; 44) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 463 (463) | X 28%, N 14%, tie 58% of 463 | 190 (93 / 45) | 5.37e-05 | 2022-23 20/17 (101; 52); 2023-24 20/17 (113; 48); 2024-25 29/6 (118; 51); 2025-26 24/5 (131; 39) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 229 (229) | X 23%, N 17%, tie 60% of 229 | 95 (37 / 26) | 0.207 | 2020-21 22/14 (107; 51); 2021-22 15/12 (122; 44) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 463 (463) | X 21%, H 22%, tie 57% of 463 | 190 (62 / 69) | 0.6 | 2022-23 17/18 (101; 52); 2023-24 20/14 (113; 48); 2024-25 14/21 (118; 51); 2025-26 11/16 (131; 39) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 229 (229) | X 22%, H 18%, tie 60% of 229 | 95 (36 / 31) | 0.625 | 2020-21 20/18 (107; 51); 2021-22 16/13 (122; 44) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 463 (463) | X 20%, H 22%, tie 58% of 463 | 190 (62 / 67) | 0.725 | 2022-23 19/18 (101; 52); 2023-24 22/13 (113; 48); 2024-25 11/21 (118; 51); 2025-26 10/15 (131; 39) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 229 (229) | X 21%, H 19%, tie 60% of 229 | 95 (33 / 31) | 0.901 | 2020-21 21/17 (107; 51); 2021-22 12/14 (122; 44) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 73 (73) | H 56%, N 44%, tie 0% of 73 | 66 (36 / 27) | 0.314 | 2022-23 8/8 (18; 17); 2023-24 4/9 (16; 14); 2024-25 14/5 (22; 20); 2025-26 10/5 (17; 15) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 29 (29) | H 55%, N 45%, tie 0% of 29 | 27 (14 / 13) | 1 | 2020-21 6/7 (13; 13); 2021-22 8/6 (16; 14) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 72 (72) | H 53%, N 47%, tie 0% of 72 | 65 (33 / 28) | 0.609 | 2022-23 7/9 (18; 17); 2023-24 2/10 (15; 13); 2024-25 15/4 (22; 20); 2025-26 9/5 (17; 15) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 29 (29) | H 55%, N 45%, tie 0% of 29 | 27 (14 / 13) | 1 | 2020-21 5/8 (13; 13); 2021-22 9/5 (16; 14) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 73 (73) | X 71%, N 29%, tie 0% of 73 | 66 (47 / 16) | 0.000117 | 2022-23 9/7 (18; 17); 2023-24 7/6 (16; 14); 2024-25 17/2 (22; 20); 2025-26 14/1 (17; 15) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 29 (29) | X 66%, N 34%, tie 0% of 29 | 27 (17 / 10) | 0.248 | 2020-21 9/4 (13; 13); 2021-22 8/6 (16; 14) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 72 (72) | X 71%, N 29%, tie 0% of 72 | 65 (46 / 16) | 0.000176 | 2022-23 8/8 (18; 17); 2023-24 6/6 (15; 13); 2024-25 18/1 (22; 20); 2025-26 14/1 (17; 15) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 29 (29) | X 62%, N 38%, tie 0% of 29 | 27 (16 / 11) | 0.442 | 2020-21 7/6 (13; 13); 2021-22 9/5 (16; 14) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 73 (73) | X 51%, H 49%, tie 0% of 73 | 66 (32 / 31) | 1 | 2022-23 9/7 (18; 17); 2023-24 10/3 (16; 14); 2024-25 6/13 (22; 20); 2025-26 7/8 (17; 15) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 29 (29) | X 45%, H 55%, tie 0% of 29 | 27 (13 / 14) | 1 | 2020-21 7/6 (13; 13); 2021-22 6/8 (16; 14) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 72 (72) | X 56%, H 44%, tie 0% of 72 | 65 (34 / 27) | 0.443 | 2022-23 10/6 (18; 17); 2023-24 11/1 (15; 13); 2024-25 5/14 (22; 20); 2025-26 8/6 (17; 15) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 29 (29) | X 48%, H 52%, tie 0% of 29 | 27 (14 / 13) | 1 | 2020-21 9/4 (13; 13); 2021-22 5/9 (16; 14) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 46 (46) | H 52%, N 48%, tie 0% of 46 | 44 (23 / 20) | 0.761 | 2022-23 7/8 (15; 15); 2023-24 2/5 (9; 8) x; 2024-25 8/4 (13; 12); 2025-26 6/3 (9; 9) x | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 20 (20) | H 60%, N 40%, tie 0% of 20 | 19 (11 / 8) | 0.648 | 2020-21 4/3 (7; 7); 2021-22 7/5 (13; 12) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 46 (46) | H 46%, N 54%, tie 0% of 46 | 44 (20 / 23) | 0.761 | 2022-23 6/9 (15; 15); 2023-24 1/6 (9; 8) x; 2024-25 8/4 (13; 12); 2025-26 5/4 (9; 9) x | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 20 (20) | H 55%, N 45%, tie 0% of 20 | 19 (10 / 9) | 1 | 2020-21 3/4 (7; 7); 2021-22 7/5 (13; 12) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 46 (46) | X 67%, N 33%, tie 0% of 46 | 44 (30 / 13) | 0.0137 | 2022-23 8/7 (15; 15); 2023-24 4/3 (9; 8) x; 2024-25 10/2 (13; 12); 2025-26 8/1 (9; 9) x | not met: under three seasons count |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 20 (20) | X 65%, N 35%, tie 0% of 20 | 19 (12 / 7) | 0.359 | 2020-21 5/2 (7; 7); 2021-22 7/5 (13; 12) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 46 (46) | X 65%, N 35%, tie 0% of 46 | 44 (29 / 14) | 0.0315 | 2022-23 7/8 (15; 15); 2023-24 4/3 (9; 8) x; 2024-25 10/2 (13; 12); 2025-26 8/1 (9; 9) x | not met: under three seasons count |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 20 (20) | X 60%, N 40%, tie 0% of 20 | 19 (11 / 8) | 0.648 | 2020-21 4/3 (7; 7); 2021-22 7/5 (13; 12) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 46 (46) | X 57%, H 43%, tie 0% of 46 | 44 (24 / 19) | 0.542 | 2022-23 9/6 (15; 15); 2023-24 6/1 (9; 8) x; 2024-25 5/7 (13; 12); 2025-26 4/5 (9; 9) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 20 (20) | X 40%, H 60%, tie 0% of 20 | 19 (8 / 11) | 0.648 | 2020-21 3/4 (7; 7); 2021-22 5/7 (13; 12) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 46 (46) | X 63%, H 37%, tie 0% of 46 | 44 (27 / 16) | 0.126 | 2022-23 10/5 (15; 15); 2023-24 7/0 (9; 8) x; 2024-25 5/7 (13; 12); 2025-26 5/4 (9; 9) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 20 (20) | X 45%, H 55%, tie 0% of 20 | 19 (9 / 10) | 1 | 2020-21 4/3 (7; 7); 2021-22 5/7 (13; 12) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 463 | 1.5 | H 1.0, -0.5, 0.0, +0.80; N 1.6, +0.1, 0.0, +0.75; X 1.3, -0.2, 0.0, +0.77 |
| all days | rule's cell | 2020-21 and 2021-22 | 229 | 1.4 | H 1.0, -0.4, 0.0, +0.77; N 1.3, -0.1, 0.0, +0.75; X 1.1, -0.2, 0.0, +0.76 |
| all days | nearest cell | 2022-23 to 2025-26 | 463 | 1.5 | H 0.9, -0.6, 0.0, +0.79; N 1.6, +0.1, 0.0, +0.75; X 1.2, -0.3, 0.0, +0.77 |
| all days | nearest cell | 2020-21 and 2021-22 | 229 | 1.4 | H 0.9, -0.5, 0.0, +0.78; N 1.3, -0.1, 0.0, +0.75; X 1.1, -0.3, 0.0, +0.77 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 73 | 7.0 | H 5.5, -1.5, 2.0, +0.63; N 8.9, +1.8, 3.3, +0.57; X 7.2, +0.2, 2.6, +0.65 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 29 | 7.4 | H 6.5, -0.9, 2.6, +0.70; N 8.2, +0.8, 2.9, +0.50; X 7.3, -0.0, 2.5, +0.67 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 72 | 7.0 | H 5.0, -2.1, 2.0, +0.62; N 8.9, +1.9, 3.2, +0.58; X 7.0, -0.1, 2.3, +0.66 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 29 | 7.4 | H 6.1, -1.3, 3.0, +0.68; N 8.2, +0.8, 2.9, +0.50; X 7.1, -0.3, 2.6, +0.66 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 46 | 8.7 | H 7.3, -1.4, 3.3, +0.43; N 11.5, +2.7, 3.1, +0.37; X 9.4, +0.7, 2.8, +0.44 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 20 | 9.4 | H 8.3, -1.1, 4.0, +0.67; N 10.1, +0.7, 3.8, +0.38; X 9.2, -0.2, 3.3, +0.59 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 46 | 8.7 | H 6.5, -2.3, 3.1, +0.41; N 11.5, +2.7, 3.1, +0.37; X 9.0, +0.2, 2.7, +0.45 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 20 | 9.4 | H 7.7, -1.7, 3.7, +0.66; N 10.1, +0.7, 3.8, +0.38; X 8.9, -0.5, 3.6, +0.61 |

#### W2-quiet: Jackson Hole

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 393 (100) | H 25%, N 29%, tie 46% of 393 | 198 (65 / 81) | 0.214 | 2022-23 17/20 (82; 48); 2023-24 19/18 (108; 53); 2024-25 14/18 (94; 48); 2025-26 15/25 (109; 49) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 202 (47) | H 26%, N 27%, tie 47% of 202 | 92 (34 / 35) | 1 | 2020-21 19/18 (92; 47); 2021-22 15/17 (110; 45) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 393 (100) | H 25%, N 27%, tie 47% of 393 | 198 (70 / 74) | 0.803 | 2022-23 16/20 (82; 48); 2023-24 22/16 (108; 53); 2024-25 14/17 (94; 48); 2025-26 18/21 (109; 49) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 202 (47) | H 27%, N 26%, tie 47% of 202 | 92 (35 / 31) | 0.712 | 2020-21 19/16 (92; 47); 2021-22 16/15 (110; 45) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 393 (100) | X 26%, N 28%, tie 46% of 393 | 198 (70 / 76) | 0.679 | 2022-23 17/20 (82; 48); 2023-24 19/18 (108; 53); 2024-25 15/17 (94; 48); 2025-26 19/21 (109; 49) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 202 (47) | X 28%, N 25%, tie 47% of 202 | 92 (36 / 31) | 0.625 | 2020-21 19/17 (92; 47); 2021-22 17/14 (110; 45) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 393 (100) | X 26%, N 27%, tie 47% of 393 | 198 (73 / 71) | 0.934 | 2022-23 16/20 (82; 48); 2023-24 22/16 (108; 53); 2024-25 15/16 (94; 48); 2025-26 20/19 (109; 49) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 202 (47) | X 29%, N 24%, tie 47% of 202 | 92 (38 / 29) | 0.328 | 2020-21 20/15 (92; 47); 2021-22 18/14 (110; 45) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 393 (100) | X 31%, H 23%, tie 46% of 393 | 198 (86 / 62) | 0.0583 | 2022-23 21/16 (82; 48); 2023-24 20/19 (108; 53); 2024-25 19/13 (94; 48); 2025-26 26/14 (109; 49) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 202 (47) | X 30%, H 23%, tie 47% of 202 | 92 (39 / 30) | 0.336 | 2020-21 20/16 (92; 47); 2021-22 19/14 (110; 45) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 393 (100) | X 29%, H 23%, tie 47% of 393 | 198 (79 / 64) | 0.242 | 2022-23 21/15 (82; 48); 2023-24 16/21 (108; 53); 2024-25 17/14 (94; 48); 2025-26 25/14 (109; 49) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 202 (47) | X 28%, H 25%, tie 47% of 202 | 92 (35 / 33) | 0.904 | 2020-21 17/18 (92; 47); 2021-22 18/15 (110; 45) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 44 (7) | H 55%, N 45%, tie 0% of 44 | 41 (22 / 17) | 0.522 | 2022-23 5/3 (10; 9); 2023-24 6/2 (9; 8) x; 2024-25 6/5 (11; 11); 2025-26 5/7 (14; 13) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 25 (4) | H 40%, N 60%, tie 0% of 25 | 25 (10 / 15) | 0.424 | 2020-21 5/8 (13; 13); 2021-22 5/7 (12; 12) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 40 (6) | H 60%, N 40%, tie 0% of 40 | 37 (21 / 13) | 0.229 | 2022-23 6/1 (9; 8) x; 2023-24 4/1 (7; 6) x; 2024-25 6/5 (11; 11); 2025-26 5/6 (13; 12) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 25 (4) | H 44%, N 56%, tie 0% of 25 | 25 (11 / 14) | 0.69 | 2020-21 5/8 (13; 13); 2021-22 6/6 (12; 12) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 44 (7) | X 59%, N 41%, tie 0% of 44 | 41 (24 / 15) | 0.2 | 2022-23 6/2 (10; 9); 2023-24 6/2 (9; 8) x; 2024-25 6/5 (11; 11); 2025-26 6/6 (14; 13) | not met: P not under 0.05 |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 25 (4) | X 52%, N 48%, tie 0% of 25 | 25 (13 / 12) | 1 | 2020-21 6/7 (13; 13); 2021-22 7/5 (12; 12) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 40 (6) | X 62%, N 38%, tie 0% of 40 | 37 (22 / 12) | 0.121 | 2022-23 6/1 (9; 8) x; 2023-24 4/1 (7; 6) x; 2024-25 6/5 (11; 11); 2025-26 6/5 (13; 12) | not met: P not under 0.05 |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 25 (4) | X 52%, N 48%, tie 0% of 25 | 25 (13 / 12) | 1 | 2020-21 7/6 (13; 13); 2021-22 6/6 (12; 12) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 44 (7) | X 48%, H 52%, tie 0% of 44 | 41 (18 / 21) | 0.749 | 2022-23 4/4 (10; 9); 2023-24 2/6 (9; 8) x; 2024-25 5/6 (11; 11); 2025-26 7/5 (14; 13) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 25 (4) | X 84%, H 16%, tie 0% of 25 | 25 (21 / 4) | 0.000911 | 2020-21 11/2 (13; 13); 2021-22 10/2 (12; 12) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 40 (6) | X 48%, H 52%, tie 0% of 40 | 37 (16 / 19) | 0.736 | 2022-23 2/5 (9; 8) x; 2023-24 1/4 (7; 6) x; 2024-25 5/6 (11; 11); 2025-26 8/4 (13; 12) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 25 (4) | X 72%, H 28%, tie 0% of 25 | 25 (18 / 7) | 0.0433 | 2020-21 9/4 (13; 13); 2021-22 9/3 (12; 12) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 23 (2) | H 61%, N 39%, tie 0% of 23 | 22 (13 / 8) | 0.383 | 2022-23 4/2 (6; 6) x; 2023-24 2/1 (3; 3) x; 2024-25 4/2 (6; 6) x; 2025-26 3/3 (8; 7) x | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 33%, N 67%, tie 0% of 9 | 9 (3 / 6) | 0.508 | 2020-21 1/3 (4; 4); 2021-22 2/3 (5; 5) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 19 thin (2) | H 58%, N 42%, tie 0% of 19 | 18 (10 / 7) | 0.629 | 2022-23 3/1 (4; 4) x; 2023-24 2/1 (3; 3) x; 2024-25 2/3 (5; 5) x; 2025-26 3/2 (7; 6) x | not met: under 20 site-days |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 56%, N 44%, tie 0% of 9 | 9 (5 / 4) | 1 | 2020-21 1/3 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 23 (2) | X 65%, N 35%, tie 0% of 23 | 22 (14 / 7) | 0.189 | 2022-23 5/1 (6; 6) x; 2023-24 2/1 (3; 3) x; 2024-25 4/2 (6; 6) x; 2025-26 3/3 (8; 7) x | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 67%, N 33%, tie 0% of 9 | 9 (6 / 3) | 0.508 | 2020-21 2/2 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 19 thin (2) | X 58%, N 42%, tie 0% of 19 | 18 (10 / 7) | 0.629 | 2022-23 3/1 (4; 4) x; 2023-24 2/1 (3; 3) x; 2024-25 2/3 (5; 5) x; 2025-26 3/2 (7; 6) x | not met: under 20 site-days |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 78%, N 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 3/1 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 23 (2) | X 39%, H 61%, tie 0% of 23 | 22 (8 / 13) | 0.383 | 2022-23 2/4 (6; 6) x; 2023-24 1/2 (3; 3) x; 2024-25 2/4 (6; 6) x; 2025-26 3/3 (8; 7) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 89%, H 11%, tie 0% of 9 | 9 (8 / 1) | 0.0391 | 2020-21 4/0 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 19 thin (2) | X 47%, H 53%, tie 0% of 19 | 18 (8 / 10) | 0.815 | 2022-23 1/3 (4; 4) x; 2023-24 1/2 (3; 3) x; 2024-25 3/2 (5; 5) x; 2025-26 3/3 (7; 6) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 78%, H 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 3/1 (4; 4); 2021-22 4/1 (5; 5) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 393 | 1.3 | H 1.0, -0.4, 0.0, +0.77; N 0.8, -0.5, 0.0, +0.78; X 0.9, -0.5, 0.0, +0.79 |
| all days | rule's cell | 2020-21 and 2021-22 | 202 | 1.1 | H 0.7, -0.3, 0.0, +0.72; N 0.8, -0.2, 0.0, +0.68; X 0.8, -0.3, 0.0, +0.70 |
| all days | nearest cell | 2022-23 to 2025-26 | 393 | 1.3 | H 0.9, -0.5, 0.0, +0.78; N 0.8, -0.5, 0.0, +0.78; X 0.8, -0.5, 0.0, +0.79 |
| all days | nearest cell | 2020-21 and 2021-22 | 202 | 1.1 | H 0.7, -0.4, 0.0, +0.71; N 0.8, -0.2, 0.0, +0.68; X 0.8, -0.3, 0.0, +0.70 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 44 | 6.5 | H 6.4, -0.1, 1.9, +0.48; N 5.0, -1.5, 2.2, +0.55; X 5.7, -0.8, 1.9, +0.58 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 25 | 5.2 | H 4.6, -0.6, 2.3, +0.64; N 4.8, -0.4, 1.4, +0.65; X 4.7, -0.5, 1.1, +0.75 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 40 | 6.8 | H 6.1, -0.8, 1.5, +0.53; N 5.3, -1.5, 2.4, +0.47; X 5.7, -1.1, 2.2, +0.58 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 25 | 5.2 | H 4.4, -0.8, 1.9, +0.70; N 4.8, -0.4, 1.4, +0.65; X 4.6, -0.6, 1.1, +0.77 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 23 | 8.3 | H 8.6, +0.4, 1.8, +0.39; N 6.6, -1.7, 4.0, +0.24; X 7.6, -0.7, 2.3, +0.37 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 9 | 7.8 | H 7.5, -0.3, 3.0, -0.13; N 7.1, -0.7, 2.0, +0.43; X 7.3, -0.5, 1.3, +0.33 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 19 | 8.8 | H 8.4, -0.4, 1.5, +0.40; N 7.2, -1.6, 4.9, +0.04; X 7.8, -1.0, 3.1, +0.27 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 9 | 7.8 | H 7.4, -0.4, 2.6, +0.30; N 7.1, -0.7, 2.0, +0.43; X 7.2, -0.6, 0.5, +0.38 |

#### W2-quiet: Steamboat

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 441 (111) | H 30%, N 23%, tie 46% of 441 | 211 (90 / 65) | 0.0535 | 2022-23 23/22 (96; 57); 2023-24 19/20 (116; 50); 2024-25 22/13 (117; 53); 2025-26 26/10 (112; 51) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 204 (44) | H 37%, N 16%, tie 47% of 204 | 99 (57 / 22) | 0.000103 | 2020-21 28/9 (95; 46); 2021-22 29/13 (109; 53) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 441 (111) | H 32%, N 22%, tie 47% of 441 | 209 (93 / 56) | 0.00305 | 2022-23 26/18 (96; 57); 2023-24 19/17 (116; 50); 2024-25 21/11 (117; 51); 2025-26 27/10 (112; 51) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 204 (44) | H 37%, N 16%, tie 47% of 204 | 99 (57 / 22) | 0.000103 | 2020-21 28/8 (95; 46); 2021-22 29/14 (109; 53) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 441 (111) | X 32%, N 22%, tie 46% of 441 | 211 (95 / 59) | 0.00464 | 2022-23 24/21 (96; 57); 2023-24 22/18 (116; 50); 2024-25 22/12 (117; 53); 2025-26 27/8 (112; 51) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 204 (44) | X 40%, N 14%, tie 47% of 204 | 99 (61 / 19) | 2.73e-06 | 2020-21 29/8 (95; 46); 2021-22 32/11 (109; 53) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 441 (111) | X 33%, N 20%, tie 47% of 441 | 209 (98 / 50) | 9.83e-05 | 2022-23 26/18 (96; 57); 2023-24 22/15 (116; 50); 2024-25 21/10 (117; 51); 2025-26 29/7 (112; 51) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 204 (44) | X 40%, N 13%, tie 47% of 204 | 99 (62 / 17) | 3.59e-07 | 2020-21 30/6 (95; 46); 2021-22 32/11 (109; 53) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 441 (111) | X 26%, H 27%, tie 46% of 441 | 211 (73 / 79) | 0.685 | 2022-23 24/21 (96; 57); 2023-24 21/17 (116; 50); 2024-25 15/18 (117; 53); 2025-26 13/23 (112; 51) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 204 (44) | X 20%, H 34%, tie 47% of 204 | 99 (26 / 51) | 0.00587 | 2020-21 10/26 (95; 46); 2021-22 16/25 (109; 53) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 441 (111) | X 25%, H 28%, tie 47% of 441 | 209 (68 / 81) | 0.326 | 2022-23 20/23 (96; 57); 2023-24 21/17 (116; 50); 2024-25 14/17 (117; 51); 2025-26 13/24 (112; 51) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 204 (44) | X 20%, H 33%, tie 47% of 204 | 99 (26 / 51) | 0.00587 | 2020-21 9/26 (95; 46); 2021-22 17/25 (109; 53) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 84 (17) | H 57%, N 43%, tie 0% of 84 | 69 (38 / 27) | 0.215 | 2022-23 12/8 (24; 21); 2023-24 8/6 (17; 15); 2024-25 11/8 (30; 21); 2025-26 7/5 (13; 12) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 38 (5) | H 71%, N 29%, tie 0% of 38 | 32 (22 / 9) | 0.0294 | 2020-21 12/4 (22; 17); 2021-22 10/5 (16; 15) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 81 (15) | H 65%, N 35%, tie 0% of 81 | 67 (42 / 20) | 0.00715 | 2022-23 15/4 (23; 20); 2023-24 7/6 (16; 14); 2024-25 12/6 (29; 21); 2025-26 8/4 (13; 12) | met, H closer |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 37 (5) | H 73%, N 27%, tie 0% of 37 | 32 (23 / 9) | 0.0201 | 2020-21 14/3 (21; 17); 2021-22 9/6 (16; 15) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 84 (17) | X 65%, N 35%, tie 0% of 84 | 69 (44 / 21) | 0.00592 | 2022-23 13/7 (24; 21); 2023-24 11/4 (17; 15); 2024-25 11/7 (30; 21); 2025-26 9/3 (13; 12) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 38 (5) | X 79%, N 21%, tie 0% of 38 | 32 (24 / 6) | 0.00143 | 2020-21 12/3 (22; 17); 2021-22 12/3 (16; 15) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 81 (15) | X 73%, N 27%, tie 0% of 81 | 67 (47 / 15) | 5.78e-05 | 2022-23 15/4 (23; 20); 2023-24 10/4 (16; 14); 2024-25 12/5 (29; 21); 2025-26 10/2 (13; 12) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 37 (5) | X 84%, N 16%, tie 0% of 37 | 32 (26 / 5) | 0.000192 | 2020-21 14/2 (21; 17); 2021-22 12/3 (16; 15) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 84 (17) | X 51%, H 49%, tie 0% of 84 | 69 (34 / 32) | 0.902 | 2022-23 10/11 (24; 21); 2023-24 9/5 (17; 15); 2024-25 10/9 (30; 21); 2025-26 5/7 (13; 12) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 38 (5) | X 45%, H 55%, tie 0% of 38 | 32 (13 / 17) | 0.585 | 2020-21 6/10 (22; 17); 2021-22 7/7 (16; 15) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 81 (15) | X 46%, H 54%, tie 0% of 81 | 67 (28 / 35) | 0.45 | 2022-23 5/13 (23; 20); 2023-24 9/5 (16; 14); 2024-25 9/10 (29; 21); 2025-26 5/7 (13; 12) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 37 (5) | X 43%, H 57%, tie 0% of 37 | 32 (13 / 19) | 0.377 | 2020-21 5/12 (21; 17); 2021-22 8/7 (16; 15) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 41 (7) | H 61%, N 39%, tie 0% of 41 | 39 (23 / 15) | 0.256 | 2022-23 8/5 (13; 13); 2023-24 5/5 (10; 10); 2024-25 6/3 (12; 10); 2025-26 4/2 (6; 6) x | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 19 thin (2) | H 74%, N 26%, tie 0% of 19 | 18 (13 / 5) | 0.0963 | 2020-21 7/1 (9; 8); 2021-22 6/4 (10; 10) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 39 (6) | H 69%, N 31%, tie 0% of 39 | 37 (25 / 12) | 0.047 | 2022-23 8/2 (10; 10); 2023-24 5/5 (10; 10); 2024-25 7/3 (12; 10); 2025-26 5/2 (7; 7) x | met, H closer |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 18 thin (2) | H 72%, N 28%, tie 0% of 18 | 17 (12 / 5) | 0.143 | 2020-21 7/1 (9; 8); 2021-22 5/4 (9; 9) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 41 (7) | X 68%, N 32%, tie 0% of 41 | 39 (26 / 12) | 0.0336 | 2022-23 9/4 (13; 13); 2023-24 7/3 (10; 10); 2024-25 6/3 (12; 10); 2025-26 4/2 (6; 6) x | met, X closer |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 19 thin (2) | X 79%, N 21%, tie 0% of 19 | 18 (14 / 4) | 0.0309 | 2020-21 7/1 (9; 8); 2021-22 7/3 (10; 10) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 39 (6) | X 74%, N 26%, tie 0% of 39 | 37 (27 / 10) | 0.00763 | 2022-23 8/2 (10; 10); 2023-24 7/3 (10; 10); 2024-25 7/3 (12; 10); 2025-26 5/2 (7; 7) x | met, X closer |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 18 thin (2) | X 83%, N 17%, tie 0% of 18 | 17 (14 / 3) | 0.0127 | 2020-21 7/1 (9; 8); 2021-22 7/2 (9; 9) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 41 (7) | X 46%, H 54%, tie 0% of 41 | 39 (18 / 20) | 0.871 | 2022-23 6/7 (13; 13); 2023-24 7/3 (10; 10); 2024-25 3/6 (12; 10); 2025-26 2/4 (6; 6) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 19 thin (2) | X 42%, H 58%, tie 0% of 19 | 18 (8 / 10) | 0.815 | 2020-21 2/6 (9; 8); 2021-22 6/4 (10; 10) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 39 (6) | X 38%, H 62%, tie 0% of 39 | 37 (15 / 22) | 0.324 | 2022-23 3/7 (10; 10); 2023-24 6/4 (10; 10); 2024-25 3/7 (12; 10); 2025-26 3/4 (7; 7) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 18 thin (2) | X 44%, H 56%, tie 0% of 18 | 17 (8 / 9) | 1 | 2020-21 2/6 (9; 8); 2021-22 6/3 (9; 9) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 441 | 1.2 | H 1.1, -0.0, 0.0, +0.78; N 1.4, +0.2, 0.0, +0.74; X 1.3, +0.1, 0.0, +0.77 |
| all days | rule's cell | 2020-21 and 2021-22 | 204 | 0.8 | H 0.8, +0.0, 0.0, +0.81; N 1.3, +0.6, 0.0, +0.69; X 1.1, +0.3, 0.1, +0.72 |
| all days | nearest cell | 2022-23 to 2025-26 | 441 | 1.2 | H 1.0, -0.2, 0.0, +0.78; N 1.4, +0.2, 0.0, +0.74; X 1.2, +0.0, 0.0, +0.77 |
| all days | nearest cell | 2020-21 and 2021-22 | 204 | 0.8 | H 0.7, -0.1, 0.0, +0.82; N 1.3, +0.6, 0.0, +0.69; X 1.0, +0.3, 0.0, +0.72 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 84 | 4.5 | H 5.1, +0.7, 1.4, +0.65; N 6.1, +1.7, 2.1, +0.47; X 5.6, +1.2, 1.8, +0.66 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 38 | 3.1 | H 3.7, +0.6, 1.1, +0.49; N 5.8, +2.8, 2.8, +0.44; X 4.8, +1.7, 1.7, +0.55 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 81 | 4.6 | H 4.7, +0.2, 1.4, +0.68; N 6.3, +1.7, 2.2, +0.45; X 5.5, +0.9, 1.8, +0.66 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 37 | 3.1 | H 3.1, +0.0, 1.4, +0.55; N 6.0, +2.9, 2.8, +0.45; X 4.5, +1.5, 1.7, +0.56 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 41 | 6.0 | H 7.7, +1.8, 1.7, +0.67; N 8.4, +2.5, 3.2, +0.46; X 8.1, +2.1, 2.4, +0.66 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 19 | 4.2 | H 5.7, +1.5, 2.5, +0.04; N 7.7, +3.5, 3.9, +0.27; X 6.7, +2.5, 2.6, +0.28 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 39 | 6.0 | H 7.2, +1.2, 2.1, +0.71; N 8.6, +2.6, 3.2, +0.49; X 7.9, +1.9, 2.2, +0.75 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 18 | 4.3 | H 4.7, +0.4, 1.9, +0.23; N 7.8, +3.5, 3.9, +0.23; X 6.3, +2.0, 2.1, +0.23 |

#### W2-quiet: Arapahoe Basin

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 444 (111) | H 29%, N 27%, tie 44% of 444 | 240 (87 / 81) | 0.7 | 2022-23 19/27 (104; 62); 2023-24 19/16 (95; 56); 2024-25 25/23 (118; 62); 2025-26 24/15 (127; 60) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 219 (47) | H 27%, N 24%, tie 48% of 219 | 110 (43 / 38) | 0.657 | 2020-21 21/15 (99; 51); 2021-22 22/23 (120; 59) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 444 (111) | H 28%, N 25%, tie 47% of 444 | 236 (86 / 75) | 0.431 | 2022-23 18/25 (104; 62); 2023-24 18/16 (95; 54); 2024-25 26/20 (118; 62); 2025-26 24/14 (127; 58) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 219 (47) | H 30%, N 20%, tie 50% of 219 | 110 (50 / 31) | 0.0448 | 2020-21 26/11 (99; 51); 2021-22 24/20 (120; 59) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 444 (111) | X 31%, N 24%, tie 44% of 444 | 240 (94 / 73) | 0.121 | 2022-23 21/25 (104; 62); 2023-24 20/14 (95; 56); 2024-25 27/20 (118; 62); 2025-26 26/14 (127; 60) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 219 (47) | X 30%, N 21%, tie 48% of 219 | 110 (48 / 34) | 0.151 | 2020-21 22/14 (99; 51); 2021-22 26/20 (120; 59) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 444 (111) | X 30%, N 23%, tie 47% of 444 | 236 (94 / 68) | 0.0492 | 2022-23 21/23 (104; 62); 2023-24 18/15 (95; 54); 2024-25 28/18 (118; 62); 2025-26 27/12 (127; 58) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 219 (47) | X 32%, N 18%, tie 50% of 219 | 110 (54 / 28) | 0.00544 | 2020-21 27/10 (99; 51); 2021-22 27/18 (120; 59) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 444 (111) | X 29%, H 27%, tie 44% of 444 | 240 (88 / 80) | 0.589 | 2022-23 28/17 (104; 62); 2023-24 18/17 (95; 56); 2024-25 24/24 (118; 62); 2025-26 18/22 (127; 60) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 219 (47) | X 28%, H 24%, tie 48% of 219 | 110 (44 / 36) | 0.434 | 2020-21 18/17 (99; 51); 2021-22 26/19 (120; 59) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 444 (111) | X 27%, H 26%, tie 47% of 444 | 236 (81 / 83) | 0.938 | 2022-23 26/18 (104; 62); 2023-24 17/17 (95; 54); 2024-25 20/26 (118; 62); 2025-26 18/22 (127; 58) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 219 (47) | X 23%, H 27%, tie 50% of 219 | 110 (37 / 44) | 0.505 | 2020-21 14/23 (99; 51); 2021-22 23/21 (120; 59) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 50 (14) | H 56%, N 44%, tie 0% of 50 | 45 (24 / 20) | 0.652 | 2022-23 5/6 (14; 12); 2023-24 4/6 (11; 10); 2024-25 7/4 (12; 11); 2025-26 8/4 (13; 12) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 21 (9) | H 52%, N 48%, tie 0% of 21 | 20 (10 / 10) | 1 | 2020-21 5/4 (10; 9); 2021-22 5/6 (11; 11) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 42 (11) | H 60%, N 40%, tie 0% of 42 | 38 (22 / 15) | 0.324 | 2022-23 5/4 (12; 10); 2023-24 4/4 (9; 8) x; 2024-25 6/3 (9; 9) x; 2025-26 7/4 (12; 11) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 20 (9) | H 60%, N 40%, tie 0% of 20 | 19 (11 / 8) | 0.648 | 2020-21 6/3 (10; 9); 2021-22 5/5 (10; 10) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 50 (14) | X 66%, N 34%, tie 0% of 50 | 45 (29 / 15) | 0.0488 | 2022-23 7/4 (14; 12); 2023-24 5/5 (11; 10); 2024-25 8/3 (12; 11); 2025-26 9/3 (13; 12) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 21 (9) | X 62%, N 38%, tie 0% of 21 | 20 (12 / 8) | 0.503 | 2020-21 5/4 (10; 9); 2021-22 7/4 (11; 11) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 42 (11) | X 67%, N 33%, tie 0% of 42 | 38 (25 / 12) | 0.047 | 2022-23 6/3 (12; 10); 2023-24 4/4 (9; 8) x; 2024-25 7/2 (9; 9) x; 2025-26 8/3 (12; 11) | not met: under three seasons count |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 20 (9) | X 65%, N 35%, tie 0% of 20 | 19 (12 / 7) | 0.359 | 2020-21 6/3 (10; 9); 2021-22 6/4 (10; 10) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 50 (14) | X 54%, H 46%, tie 0% of 50 | 45 (23 / 19) | 0.644 | 2022-23 7/4 (14; 12); 2023-24 6/4 (11; 10); 2024-25 5/5 (12; 11); 2025-26 5/6 (13; 12) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 21 (9) | X 67%, H 33%, tie 0% of 21 | 20 (13 / 6) | 0.167 | 2020-21 5/3 (10; 9); 2021-22 8/3 (11; 11) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 42 (11) | X 48%, H 52%, tie 0% of 42 | 38 (17 / 21) | 0.627 | 2022-23 5/5 (12; 10); 2023-24 4/4 (9; 8) x; 2024-25 3/6 (9; 9) x; 2025-26 5/6 (12; 11) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 20 (9) | X 55%, H 45%, tie 0% of 20 | 19 (11 / 8) | 0.648 | 2020-21 4/5 (10; 9); 2021-22 7/3 (10; 10) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 14 thin (3) | H 57%, N 43%, tie 0% of 14 | 14 (8 / 6) | 0.791 | 2022-23 1/1 (2; 2) x; 2023-24 2/2 (4; 4) x; 2024-25 3/1 (4; 4) x; 2025-26 2/2 (4; 4) x | not met: under 20 site-days |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 3 thin (0) | H 0%, N 100%, tie 0% of 3 | 3 (0 / 3) | 0.25 | 2020-21 0/1 (1; 1); 2021-22 0/2 (2; 2) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 13 thin (3) | H 62%, N 38%, tie 0% of 13 | 13 (8 / 5) | 0.581 | 2022-23 1/1 (2; 2) x; 2023-24 2/2 (4; 4) x; 2024-25 3/1 (4; 4) x; 2025-26 2/1 (3; 3) x | not met: under 20 site-days |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 1 thin (0) | H 100%, N 0%, tie 0% of 1 | 1 (1 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 14 thin (3) | X 64%, N 36%, tie 0% of 14 | 14 (9 / 5) | 0.424 | 2022-23 1/1 (2; 2) x; 2023-24 3/1 (4; 4) x; 2024-25 3/1 (4; 4) x; 2025-26 2/2 (4; 4) x | not met: under 20 site-days |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 3 thin (0) | X 33%, N 67%, tie 0% of 3 | 3 (1 / 2) | 1 | 2020-21 0/1 (1; 1); 2021-22 1/1 (2; 2) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 13 thin (3) | X 62%, N 38%, tie 0% of 13 | 13 (8 / 5) | 0.581 | 2022-23 1/1 (2; 2) x; 2023-24 2/2 (4; 4) x; 2024-25 3/1 (4; 4) x; 2025-26 2/1 (3; 3) x | not met: under 20 site-days |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 1 thin (0) | X 100%, N 0%, tie 0% of 1 | 1 (1 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 14 thin (3) | X 43%, H 57%, tie 0% of 14 | 14 (6 / 8) | 0.791 | 2022-23 1/1 (2; 2) x; 2023-24 2/2 (4; 4) x; 2024-25 1/3 (4; 4) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 3 thin (0) | X 100%, H 0%, tie 0% of 3 | 3 (3 / 0) | 0.25 | 2020-21 1/0 (1; 1); 2021-22 2/0 (2; 2) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 13 thin (3) | X 46%, H 54%, tie 0% of 13 | 13 (6 / 7) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 2/2 (4; 4) x; 2024-25 1/3 (4; 4) x; 2025-26 2/1 (3; 3) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 1 thin (0) | X 100%, H 0%, tie 0% of 1 | 1 (1 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/0 (1; 1) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 444 | 0.9 | H 0.8, -0.0, 0.0, +0.78; N 0.8, -0.1, 0.0, +0.73; X 0.8, -0.1, 0.1, +0.77 |
| all days | rule's cell | 2020-21 and 2021-22 | 219 | 0.6 | H 0.6, -0.0, 0.0, +0.74; N 0.7, +0.0, 0.0, +0.67; X 0.6, +0.0, 0.0, +0.73 |
| all days | nearest cell | 2022-23 to 2025-26 | 444 | 0.9 | H 0.7, -0.2, 0.0, +0.77; N 0.8, -0.1, 0.0, +0.73; X 0.8, -0.1, 0.1, +0.76 |
| all days | nearest cell | 2020-21 and 2021-22 | 219 | 0.6 | H 0.5, -0.1, 0.0, +0.75; N 0.7, +0.0, 0.0, +0.67; X 0.6, -0.0, 0.0, +0.73 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 50 | 3.6 | H 4.9, +1.3, 1.9, +0.46; N 4.4, +0.7, 1.8, +0.39; X 4.7, +1.0, 1.8, +0.54 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 21 | 2.7 | H 3.6, +0.9, 1.9, +0.23; N 3.6, +0.9, 1.5, +0.22; X 3.6, +0.9, 1.4, +0.30 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 42 | 3.9 | H 4.5, +0.6, 1.9, +0.49; N 4.9, +1.0, 2.1, +0.30; X 4.7, +0.8, 2.0, +0.50 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 20 | 2.7 | H 2.9, +0.2, 1.2, +0.28; N 3.7, +1.0, 1.5, +0.27; X 3.3, +0.6, 1.1, +0.31 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 14 | 5.4 | H 7.8, +2.4, 2.7, +0.58; N 7.6, +2.2, 4.0, +0.07; X 7.7, +2.3, 3.0, +0.41 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 3 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 13 | 5.6 | H 7.0, +1.4, 2.6, +0.44; N 7.9, +2.3, 4.5, -0.08; X 7.5, +1.8, 2.8, +0.29 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 1 | – | – |

#### W2-quiet: Copper Mountain

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 486 (122) | H 27%, N 25%, tie 48% of 486 | 231 (80 / 78) | 0.937 | 2022-23 21/22 (109; 62); 2023-24 18/15 (128; 50); 2024-25 22/21 (121; 57); 2025-26 19/20 (128; 62) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 197 (54) | H 25%, N 23%, tie 51% of 197 | 106 (32 / 31) | 1 | 2020-21 11/15 (90; 48); 2021-22 21/16 (107; 58) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 486 (122) | H 26%, N 25%, tie 49% of 486 | 229 (75 / 81) | 0.689 | 2022-23 20/23 (109; 62); 2023-24 19/13 (128; 50); 2024-25 20/24 (121; 57); 2025-26 16/21 (128; 60) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 197 (54) | H 25%, N 24%, tie 51% of 197 | 106 (33 / 32) | 1 | 2020-21 14/13 (90; 48); 2021-22 19/19 (107; 58) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 486 (122) | X 28%, N 23%, tie 48% of 486 | 231 (83 / 73) | 0.471 | 2022-23 21/22 (109; 62); 2023-24 19/13 (128; 50); 2024-25 22/20 (121; 57); 2025-26 21/18 (128; 62) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 197 (54) | X 27%, N 21%, tie 51% of 197 | 106 (36 / 28) | 0.382 | 2020-21 12/15 (90; 48); 2021-22 24/13 (107; 58) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 486 (122) | X 28%, N 23%, tie 49% of 486 | 229 (82 / 74) | 0.575 | 2022-23 20/23 (109; 62); 2023-24 20/12 (128; 50); 2024-25 23/20 (121; 57); 2025-26 19/19 (128; 60) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 197 (54) | X 27%, N 22%, tie 51% of 197 | 106 (38 / 28) | 0.268 | 2020-21 15/13 (90; 48); 2021-22 23/15 (107; 58) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 486 (122) | X 27%, H 25%, tie 48% of 486 | 231 (83 / 73) | 0.471 | 2022-23 24/18 (109; 62); 2023-24 16/17 (128; 50); 2024-25 23/20 (121; 57); 2025-26 20/18 (128; 62) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 197 (54) | X 25%, H 23%, tie 51% of 197 | 106 (35 / 28) | 0.45 | 2020-21 15/11 (90; 48); 2021-22 20/17 (107; 58) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 486 (122) | X 26%, H 24%, tie 49% of 486 | 229 (85 / 72) | 0.338 | 2022-23 23/20 (109; 62); 2023-24 15/18 (128; 50); 2024-25 26/18 (121; 57); 2025-26 21/16 (128; 60) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 197 (54) | X 26%, H 23%, tie 51% of 197 | 106 (35 / 30) | 0.62 | 2020-21 13/14 (90; 48); 2021-22 22/16 (107; 58) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 50 (12) | H 48%, N 52%, tie 0% of 50 | 43 (21 / 21) | 1 | 2022-23 8/4 (12; 12); 2023-24 5/6 (17; 12); 2024-25 4/8 (13; 12); 2025-26 4/3 (8; 7) x | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (7) | H 36%, N 64%, tie 0% of 14 | 14 (5 / 9) | 0.424 | 2020-21 1/6 (7; 7); 2021-22 4/3 (7; 7) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 49 (12) | H 45%, N 55%, tie 0% of 49 | 42 (19 / 21) | 0.875 | 2022-23 7/5 (12; 12); 2023-24 5/6 (17; 12); 2024-25 3/8 (12; 11); 2025-26 4/2 (8; 7) x | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 13 thin (7) | H 31%, N 69%, tie 0% of 13 | 13 (4 / 9) | 0.267 | 2020-21 1/6 (7; 7); 2021-22 3/3 (6; 6) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 50 (12) | X 54%, N 46%, tie 0% of 50 | 43 (22 / 19) | 0.755 | 2022-23 8/4 (12; 12); 2023-24 5/5 (17; 12); 2024-25 4/8 (13; 12); 2025-26 5/2 (8; 7) x | not met: P not under 0.05 |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (7) | X 50%, N 50%, tie 0% of 14 | 14 (7 / 7) | 1 | 2020-21 2/5 (7; 7); 2021-22 5/2 (7; 7) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 49 (12) | X 59%, N 41%, tie 0% of 49 | 42 (24 / 16) | 0.268 | 2022-23 7/5 (12; 12); 2023-24 5/5 (17; 12); 2024-25 6/5 (12; 11); 2025-26 6/1 (8; 7) x | not met: P not under 0.05 |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 13 thin (7) | X 46%, N 54%, tie 0% of 13 | 13 (6 / 7) | 1 | 2020-21 2/5 (7; 7); 2021-22 4/2 (6; 6) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 50 (12) | X 58%, H 42%, tie 0% of 50 | 43 (23 / 18) | 0.533 | 2022-23 5/7 (12; 12); 2023-24 7/4 (17; 12); 2024-25 8/4 (13; 12); 2025-26 3/3 (8; 7) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (7) | X 79%, H 21%, tie 0% of 14 | 14 (11 / 3) | 0.0574 | 2020-21 6/1 (7; 7); 2021-22 5/2 (7; 7) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 49 (12) | X 57%, H 43%, tie 0% of 49 | 42 (22 / 18) | 0.636 | 2022-23 5/7 (12; 12); 2023-24 7/4 (17; 12); 2024-25 8/3 (12; 11); 2025-26 2/4 (8; 7) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 13 thin (7) | X 77%, H 23%, tie 0% of 13 | 13 (10 / 3) | 0.0923 | 2020-21 6/1 (7; 7); 2021-22 4/2 (6; 6) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 18 thin (3) | H 44%, N 56%, tie 0% of 18 | 18 (8 / 10) | 0.815 | 2022-23 1/1 (2; 2) x; 2023-24 2/4 (6; 6) x; 2024-25 3/4 (7; 7) x; 2025-26 2/1 (3; 3) x | not met: under 20 site-days |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 2 thin (1) | H 50%, N 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/1 (1; 1); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 18 thin (3) | H 50%, N 50%, tie 0% of 18 | 18 (9 / 9) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 2/4 (6; 6) x; 2024-25 3/4 (7; 7) x; 2025-26 3/0 (3; 3) x | not met: under 20 site-days |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 1 thin (0) | H 100%, N 0%, tie 0% of 1 | 1 (1 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 18 thin (3) | X 44%, N 56%, tie 0% of 18 | 18 (8 / 10) | 0.815 | 2022-23 1/1 (2; 2) x; 2023-24 2/4 (6; 6) x; 2024-25 3/4 (7; 7) x; 2025-26 2/1 (3; 3) x | not met: under 20 site-days |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 2 thin (1) | X 50%, N 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/1 (1; 1); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 18 thin (3) | X 56%, N 44%, tie 0% of 18 | 18 (10 / 8) | 0.815 | 2022-23 1/1 (2; 2) x; 2023-24 2/4 (6; 6) x; 2024-25 4/3 (7; 7) x; 2025-26 3/0 (3; 3) x | not met: under 20 site-days |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 1 thin (0) | X 100%, N 0%, tie 0% of 1 | 1 (1 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 18 thin (3) | X 61%, H 39%, tie 0% of 18 | 18 (11 / 7) | 0.481 | 2022-23 1/1 (2; 2) x; 2023-24 5/1 (6; 6) x; 2024-25 4/3 (7; 7) x; 2025-26 1/2 (3; 3) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 2 thin (1) | X 50%, H 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 1/0 (1; 1); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 18 thin (3) | X 56%, H 44%, tie 0% of 18 | 18 (10 / 8) | 0.815 | 2022-23 1/1 (2; 2) x; 2023-24 5/1 (6; 6) x; 2024-25 4/3 (7; 7) x; 2025-26 0/3 (3; 3) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 1 thin (0) | X 0%, H 100%, tie 0% of 1 | 1 (0 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/1 (1; 1) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 486 | 0.9 | H 0.7, -0.2, 0.0, +0.78; N 0.7, -0.2, 0.0, +0.72; X 0.7, -0.2, 0.0, +0.77 |
| all days | rule's cell | 2020-21 and 2021-22 | 197 | 0.7 | H 0.5, -0.2, 0.0, +0.83; N 0.5, -0.2, 0.0, +0.68; X 0.5, -0.2, 0.0, +0.81 |
| all days | nearest cell | 2022-23 to 2025-26 | 486 | 0.9 | H 0.6, -0.3, 0.0, +0.78; N 0.7, -0.2, 0.0, +0.72; X 0.7, -0.2, 0.0, +0.76 |
| all days | nearest cell | 2020-21 and 2021-22 | 197 | 0.7 | H 0.4, -0.3, 0.0, +0.82; N 0.5, -0.2, 0.0, +0.68; X 0.5, -0.2, 0.0, +0.80 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 50 | 4.3 | H 4.4, +0.2, 2.1, +0.25; N 4.4, +0.2, 2.0, +0.30; X 4.4, +0.2, 1.9, +0.35 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 14 | 3.4 | H 3.2, -0.1, 1.7, -0.09; N 3.1, -0.2, 1.7, +0.50; X 3.2, -0.2, 1.5, +0.28 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 49 | 4.3 | H 4.1, -0.3, 2.1, +0.24; N 4.5, +0.1, 2.0, +0.27; X 4.3, -0.1, 1.7, +0.34 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 13 | 3.5 | H 2.9, -0.5, 1.8, -0.02; N 3.4, -0.1, 1.7, +0.48; X 3.1, -0.3, 1.4, +0.27 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 18 | 5.2 | H 6.5, +1.3, 2.7, +0.30; N 6.4, +1.2, 2.4, +0.20; X 6.4, +1.3, 2.5, +0.45 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 2 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 18 | 5.2 | H 5.9, +0.8, 2.5, +0.27; N 6.4, +1.2, 2.4, +0.20; X 6.2, +1.0, 2.4, +0.48 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 1 | – | – |

#### W2-quiet: Pool: Colorado

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 1371 (344) | H 29%, N 25%, tie 46% of 1371 | 242 (96 / 73) | 0.0903 | 2022-23 23/22 (309; 64); 2023-24 20/18 (339; 55); 2024-25 27/16 (356; 61); 2025-26 26/17 (367; 62) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 620 (145) | H 30%, N 21%, tie 49% of 620 | 104 (51 / 31) | 0.0352 | 2020-21 22/13 (284; 43); 2021-22 29/18 (336; 61) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 1371 (344) | H 28%, N 24%, tie 48% of 1371 | 232 (92 / 72) | 0.138 | 2022-23 22/21 (309; 64); 2023-24 20/18 (339; 53); 2024-25 25/16 (356; 57); 2025-26 25/17 (367; 58) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 620 (145) | H 31%, N 20%, tie 49% of 620 | 104 (53 / 25) | 0.00203 | 2020-21 25/9 (284; 43); 2021-22 28/16 (336; 61) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 1371 (344) | X 30%, N 23%, tie 46% of 1371 | 242 (103 / 65) | 0.00417 | 2022-23 26/19 (309; 64); 2023-24 21/15 (339; 55); 2024-25 29/15 (356; 61); 2025-26 27/16 (367; 62) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 620 (145) | X 32%, N 19%, tie 49% of 620 | 104 (54 / 23) | 0.000539 | 2020-21 23/11 (284; 43); 2021-22 31/12 (336; 61) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 1371 (344) | X 30%, N 22%, tie 48% of 1371 | 232 (101 / 64) | 0.00492 | 2022-23 24/19 (309; 64); 2023-24 21/16 (339; 53); 2024-25 29/15 (356; 57); 2025-26 27/14 (367; 58) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 620 (145) | X 33%, N 18%, tie 49% of 620 | 104 (56 / 20) | 4.37e-05 | 2020-21 26/8 (284; 43); 2021-22 30/12 (336; 61) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 1371 (344) | X 27%, H 26%, tie 46% of 1371 | 242 (85 / 83) | 0.939 | 2022-23 26/19 (309; 64); 2023-24 20/18 (339; 55); 2024-25 20/22 (356; 61); 2025-26 19/24 (367; 62) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 620 (145) | X 24%, H 27%, tie 49% of 620 | 104 (39 / 42) | 0.824 | 2020-21 17/17 (284; 43); 2021-22 22/25 (336; 61) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 1371 (344) | X 26%, H 26%, tie 48% of 1371 | 232 (86 / 78) | 0.585 | 2022-23 24/19 (309; 64); 2023-24 22/17 (339; 53); 2024-25 21/20 (356; 57); 2025-26 19/22 (367; 58) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 620 (145) | X 23%, H 28%, tie 49% of 620 | 104 (32 / 47) | 0.115 | 2020-21 12/22 (284; 43); 2021-22 20/25 (336; 61) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 184 (43) | H 54%, N 46%, tie 0% of 184 | 79 (37 / 31) | 0.545 | 2022-23 12/9 (50; 24); 2023-24 7/7 (45; 17); 2024-25 9/9 (55; 22); 2025-26 9/6 (34; 16) | not met: P not under 0.05 |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 73 (21) | H 59%, N 41%, tie 0% of 73 | 42 (24 / 15) | 0.2 | 2020-21 11/7 (39; 20); 2021-22 13/8 (34; 22) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 172 (38) | H 58%, N 42%, tie 0% of 172 | 78 (42 / 27) | 0.0912 | 2022-23 14/7 (47; 24); 2023-24 7/7 (42; 16); 2024-25 10/9 (50; 22); 2025-26 11/4 (33; 16) | not met: P not under 0.05 |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 70 (21) | H 61%, N 39%, tie 0% of 70 | 42 (26 / 15) | 0.117 | 2020-21 13/6 (38; 20); 2021-22 13/9 (32; 22) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 184 (43) | X 62%, N 38%, tie 0% of 184 | 79 (44 / 23) | 0.0139 | 2022-23 14/6 (50; 24); 2023-24 9/5 (45; 17); 2024-25 9/8 (55; 22); 2025-26 12/4 (34; 16) | met, X closer |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 73 (21) | X 68%, N 32%, tie 0% of 73 | 42 (28 / 10) | 0.0051 | 2020-21 12/7 (39; 20); 2021-22 16/3 (34; 22) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 172 (38) | X 67%, N 33%, tie 0% of 172 | 78 (50 / 21) | 0.000767 | 2022-23 15/7 (47; 24); 2023-24 9/5 (42; 16); 2024-25 13/6 (50; 22); 2025-26 13/3 (33; 16) | met, X closer |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 70 (21) | X 71%, N 29%, tie 0% of 70 | 42 (30 / 11) | 0.00432 | 2020-21 14/6 (38; 20); 2021-22 16/5 (32; 22) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 184 (43) | X 54%, H 46%, tie 0% of 184 | 79 (39 / 29) | 0.275 | 2022-23 11/9 (50; 24); 2023-24 10/5 (45; 17); 2024-25 12/7 (55; 22); 2025-26 6/8 (34; 16) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 73 (21) | X 58%, H 42%, tie 0% of 73 | 42 (21 / 17) | 0.627 | 2020-21 10/8 (39; 20); 2021-22 11/9 (34; 22) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 172 (38) | X 49%, H 51%, tie 0% of 172 | 78 (37 / 35) | 0.906 | 2022-23 9/13 (47; 24); 2023-24 11/4 (42; 16); 2024-25 12/8 (50; 22); 2025-26 5/10 (33; 16) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 70 (21) | X 53%, H 47%, tie 0% of 70 | 42 (20 / 21) | 1 | 2020-21 8/11 (38; 20); 2021-22 12/10 (32; 22) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 73 (13) | H 56%, N 44%, tie 0% of 73 | 42 (23 / 17) | 0.43 | 2022-23 8/6 (17; 14); 2023-24 5/4 (20; 10); 2024-25 6/4 (23; 11); 2025-26 4/3 (13; 7) | not met: P not under 0.05 |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 24 (3) | H 62%, N 38%, tie 0% of 24 | 20 (12 / 7) | 0.359 | 2020-21 6/2 (11; 9); 2021-22 6/5 (13; 11) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 70 (12) | H 63%, N 37%, tie 0% of 70 | 40 (25 / 13) | 0.073 | 2022-23 8/3 (14; 11); 2023-24 5/4 (20; 10); 2024-25 6/4 (23; 11); 2025-26 6/2 (13; 8) | not met: P not under 0.05 |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 20 thin: 18 distinct dates (2) | H 75%, N 25%, tie 0% of 20 | 17 (13 / 4) | 0.049 | 2020-21 7/1 (9; 8); 2021-22 6/3 (11; 9) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 73 (13) | X 62%, N 38%, tie 0% of 73 | 42 (25 / 15) | 0.154 | 2022-23 9/5 (17; 14); 2023-24 6/3 (20; 10); 2024-25 6/4 (23; 11); 2025-26 4/3 (13; 7) | not met: P not under 0.05 |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 24 (3) | X 71%, N 29%, tie 0% of 24 | 20 (14 / 5) | 0.0636 | 2020-21 6/2 (11; 9); 2021-22 8/3 (13; 11) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 70 (12) | X 67%, N 33%, tie 0% of 70 | 40 (27 / 11) | 0.0139 | 2022-23 8/3 (14; 11); 2023-24 6/3 (20; 10); 2024-25 7/3 (23; 11); 2025-26 6/2 (13; 8) | met, X closer |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 20 thin: 18 distinct dates (2) | X 85%, N 15%, tie 0% of 20 | 17 (14 / 3) | 0.0127 | 2020-21 7/1 (9; 8); 2021-22 7/2 (11; 9) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 73 (13) | X 49%, H 51%, tie 0% of 73 | 42 (21 / 20) | 1 | 2022-23 7/7 (17; 14); 2023-24 7/3 (20; 10); 2024-25 4/6 (23; 11); 2025-26 3/4 (13; 7) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 24 (3) | X 50%, H 50%, tie 0% of 24 | 20 (10 / 10) | 1 | 2020-21 3/6 (11; 9); 2021-22 7/4 (13; 11) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 70 (12) | X 44%, H 56%, tie 0% of 70 | 40 (17 / 21) | 0.627 | 2022-23 4/7 (14; 11); 2023-24 6/3 (20; 10); 2024-25 4/6 (23; 11); 2025-26 3/5 (13; 8) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 20 thin: 18 distinct dates (2) | X 45%, H 55%, tie 0% of 20 | 17 (8 / 9) | 1 | 2020-21 2/6 (9; 8); 2021-22 6/3 (11; 9) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 1371 | 1.0 | H 0.9, -0.1, 0.0, +0.78; N 1.0, -0.0, 0.0, +0.73; X 0.9, -0.1, 0.0, +0.77 |
| all days | rule's cell | 2020-21 and 2021-22 | 620 | 0.7 | H 0.6, -0.1, 0.0, +0.79; N 0.8, +0.1, 0.0, +0.66; X 0.7, +0.0, 0.0, +0.74 |
| all days | nearest cell | 2022-23 to 2025-26 | 1371 | 1.0 | H 0.8, -0.2, 0.0, +0.78; N 1.0, -0.0, 0.0, +0.73; X 0.9, -0.1, 0.0, +0.77 |
| all days | nearest cell | 2020-21 and 2021-22 | 620 | 0.7 | H 0.5, -0.2, 0.0, +0.80; N 0.8, +0.1, 0.0, +0.66; X 0.7, -0.0, 0.0, +0.74 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 184 | 4.2 | H 4.9, +0.7, 1.7, +0.50; N 5.2, +1.0, 1.9, +0.40; X 5.0, +0.9, 1.8, +0.55 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 73 | 3.0 | H 3.6, +0.5, 1.6, +0.40; N 4.7, +1.7, 2.0, +0.30; X 4.1, +1.1, 1.5, +0.45 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 172 | 4.3 | H 4.5, +0.1, 1.8, +0.52; N 5.4, +1.1, 2.2, +0.35; X 5.0, +0.6, 1.8, +0.53 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 70 | 3.0 | H 3.0, -0.0, 1.4, +0.41; N 4.8, +1.8, 2.1, +0.30; X 3.9, +0.9, 1.4, +0.45 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 73 | 5.6 | H 7.4, +1.8, 2.5, +0.55; N 7.8, +2.1, 3.0, +0.32; X 7.6, +2.0, 2.4, +0.54 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 24 | 4.2 | H 6.0, +1.8, 2.7, +0.12; N 7.0, +2.7, 3.3, +0.24; X 6.5, +2.2, 2.5, +0.37 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 70 | 5.7 | H 6.9, +1.1, 2.2, +0.56; N 7.9, +2.2, 2.9, +0.32; X 7.4, +1.7, 2.5, +0.59 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 20 | 4.7 | H 4.9, +0.2, 1.9, +0.32; N 7.6, +3.0, 3.6, +0.03; X 6.3, +1.6, 2.1, +0.15 |

#### W2-quiet: Grand Targhee

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 340 (88) | H 25%, N 29%, tie 47% of 340 | 183 (60 / 73) | 0.298 | 2022-23 9/17 (59; 41); 2023-24 13/17 (67; 44); 2024-25 17/23 (102; 48); 2025-26 21/16 (112; 50) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 201 (46) | H 27%, N 24%, tie 48% of 201 | 103 (41 / 33) | 0.416 | 2020-21 21/14 (94; 54); 2021-22 20/19 (107; 49) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 340 (88) | H 25%, N 27%, tie 48% of 340 | 182 (62 / 67) | 0.725 | 2022-23 10/15 (59; 41); 2023-24 12/18 (67; 44); 2024-25 18/21 (102; 47); 2025-26 22/13 (112; 50) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 201 (46) | H 27%, N 23%, tie 50% of 201 | 103 (42 / 30) | 0.195 | 2020-21 20/16 (94; 54); 2021-22 22/14 (107; 49) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 340 (88) | X 26%, N 27%, tie 47% of 340 | 183 (64 / 68) | 0.794 | 2022-23 9/17 (59; 41); 2023-24 15/14 (67; 44); 2024-25 17/23 (102; 48); 2025-26 23/14 (112; 50) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 201 (46) | X 29%, N 23%, tie 48% of 201 | 103 (43 / 32) | 0.248 | 2020-21 22/14 (94; 54); 2021-22 21/18 (107; 49) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 340 (88) | X 26%, N 26%, tie 48% of 340 | 182 (66 / 62) | 0.791 | 2022-23 11/14 (59; 41); 2023-24 14/15 (67; 44); 2024-25 18/21 (102; 47); 2025-26 23/12 (112; 50) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 201 (46) | X 28%, N 21%, tie 50% of 201 | 103 (44 / 29) | 0.101 | 2020-21 21/16 (94; 54); 2021-22 23/13 (107; 49) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 340 (88) | X 30%, H 23%, tie 47% of 340 | 183 (75 / 58) | 0.165 | 2022-23 17/9 (59; 41); 2023-24 18/12 (67; 44); 2024-25 23/17 (102; 48); 2025-26 17/20 (112; 50) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 201 (46) | X 25%, H 27%, tie 48% of 201 | 103 (34 / 40) | 0.561 | 2020-21 14/21 (94; 54); 2021-22 20/19 (107; 49) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 340 (88) | X 29%, H 23%, tie 48% of 340 | 182 (72 / 56) | 0.185 | 2022-23 15/10 (59; 41); 2023-24 19/10 (67; 44); 2024-25 23/16 (102; 47); 2025-26 15/20 (112; 50) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 201 (46) | X 24%, H 26%, tie 50% of 201 | 103 (32 / 40) | 0.41 | 2020-21 16/20 (94; 54); 2021-22 16/20 (107; 49) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 40 (8) | H 48%, N 52%, tie 0% of 40 | 38 (17 / 20) | 0.743 | 2022-23 2/6 (8; 8) x; 2023-24 3/4 (8; 7) x; 2024-25 6/6 (14; 13); 2025-26 6/4 (10; 10) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 28 (5) | H 50%, N 50%, tie 0% of 28 | 26 (12 / 13) | 1 | 2020-21 6/8 (17; 15); 2021-22 6/5 (11; 11) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 39 (7) | H 51%, N 49%, tie 0% of 39 | 37 (18 / 18) | 1 | 2022-23 3/5 (8; 8) x; 2023-24 3/4 (8; 7) x; 2024-25 6/6 (14; 13); 2025-26 6/3 (9; 9) x | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 28 (5) | H 50%, N 50%, tie 0% of 28 | 26 (13 / 13) | 1 | 2020-21 6/9 (17; 15); 2021-22 7/4 (11; 11) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 40 (8) | X 55%, N 45%, tie 0% of 40 | 38 (20 / 17) | 0.743 | 2022-23 2/6 (8; 8) x; 2023-24 5/2 (8; 7) x; 2024-25 6/6 (14; 13); 2025-26 7/3 (10; 10) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 28 (5) | X 57%, N 43%, tie 0% of 28 | 26 (14 / 11) | 0.69 | 2020-21 7/7 (17; 15); 2021-22 7/4 (11; 11) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 39 (7) | X 59%, N 41%, tie 0% of 39 | 37 (21 / 15) | 0.405 | 2022-23 4/4 (8; 8) x; 2023-24 5/2 (8; 7) x; 2024-25 6/6 (14; 13); 2025-26 6/3 (9; 9) x | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 28 (5) | X 57%, N 43%, tie 0% of 28 | 26 (15 / 11) | 0.557 | 2020-21 7/8 (17; 15); 2021-22 8/3 (11; 11) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 40 (8) | X 60%, H 40%, tie 0% of 40 | 38 (22 / 14) | 0.243 | 2022-23 6/2 (8; 8) x; 2023-24 5/1 (8; 7) x; 2024-25 6/6 (14; 13); 2025-26 5/5 (10; 10) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 28 (5) | X 54%, H 46%, tie 0% of 28 | 26 (14 / 11) | 0.69 | 2020-21 8/6 (17; 15); 2021-22 6/5 (11; 11) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 39 (7) | X 59%, H 41%, tie 0% of 39 | 37 (21 / 14) | 0.311 | 2022-23 5/3 (8; 8) x; 2023-24 4/2 (8; 7) x; 2024-25 7/5 (14; 13); 2025-26 5/4 (9; 9) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 28 (5) | X 54%, H 46%, tie 0% of 28 | 26 (14 / 12) | 0.845 | 2020-21 9/6 (17; 15); 2021-22 5/6 (11; 11) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 18 thin (1) | H 56%, N 44%, tie 0% of 18 | 18 (10 / 8) | 0.815 | 2022-23 1/3 (4; 4) x; 2023-24 1/0 (1; 1) x; 2024-25 5/3 (8; 8) x; 2025-26 3/2 (5; 5) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 13 thin (2) | H 54%, N 46%, tie 0% of 13 | 13 (7 / 6) | 1 | 2020-21 4/3 (7; 7); 2021-22 3/3 (6; 6) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 16 thin (0) | H 56%, N 44%, tie 0% of 16 | 16 (9 / 7) | 0.804 | 2022-23 1/3 (4; 4) x; 2023-24 1/0 (1; 1) x; 2024-25 5/3 (8; 8) x; 2025-26 2/1 (3; 3) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 11 thin (2) | H 55%, N 45%, tie 0% of 11 | 11 (6 / 5) | 1 | 2020-21 3/4 (7; 7); 2021-22 3/1 (4; 4) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 18 thin (1) | X 61%, N 39%, tie 0% of 18 | 18 (11 / 7) | 0.481 | 2022-23 1/3 (4; 4) x; 2023-24 1/0 (1; 1) x; 2024-25 5/3 (8; 8) x; 2025-26 4/1 (5; 5) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 13 thin (2) | X 54%, N 46%, tie 0% of 13 | 13 (7 / 6) | 1 | 2020-21 4/3 (7; 7); 2021-22 3/3 (6; 6) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 16 thin (0) | X 62%, N 38%, tie 0% of 16 | 16 (10 / 6) | 0.454 | 2022-23 2/2 (4; 4) x; 2023-24 1/0 (1; 1) x; 2024-25 5/3 (8; 8) x; 2025-26 2/1 (3; 3) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 11 thin (2) | X 55%, N 45%, tie 0% of 11 | 11 (6 / 5) | 1 | 2020-21 3/4 (7; 7); 2021-22 3/1 (4; 4) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 18 thin (1) | X 50%, H 50%, tie 0% of 18 | 18 (9 / 9) | 1 | 2022-23 3/1 (4; 4) x; 2023-24 0/1 (1; 1) x; 2024-25 3/5 (8; 8) x; 2025-26 3/2 (5; 5) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 13 thin (2) | X 54%, H 46%, tie 0% of 13 | 13 (7 / 6) | 1 | 2020-21 3/4 (7; 7); 2021-22 4/2 (6; 6) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 16 thin (0) | X 44%, H 56%, tie 0% of 16 | 16 (7 / 9) | 0.804 | 2022-23 3/1 (4; 4) x; 2023-24 0/1 (1; 1) x; 2024-25 3/5 (8; 8) x; 2025-26 1/2 (3; 3) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 11 thin (2) | X 55%, H 45%, tie 0% of 11 | 11 (6 / 5) | 1 | 2020-21 4/3 (7; 7); 2021-22 2/2 (4; 4) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 340 | 1.2 | H 0.8, -0.4, 0.0, +0.73; N 0.9, -0.3, 0.0, +0.72; X 0.8, -0.3, 0.0, +0.75 |
| all days | rule's cell | 2020-21 and 2021-22 | 201 | 1.1 | H 0.8, -0.4, 0.0, +0.69; N 1.1, -0.0, 0.0, +0.72; X 0.9, -0.2, 0.0, +0.70 |
| all days | nearest cell | 2022-23 to 2025-26 | 340 | 1.2 | H 0.6, -0.5, 0.0, +0.75; N 0.9, -0.3, 0.0, +0.72; X 0.8, -0.4, 0.0, +0.76 |
| all days | nearest cell | 2020-21 and 2021-22 | 201 | 1.1 | H 0.6, -0.5, 0.0, +0.71; N 1.1, -0.0, 0.0, +0.72; X 0.9, -0.3, 0.0, +0.70 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 40 | 5.2 | H 4.7, -0.5, 2.3, +0.31; N 5.1, -0.1, 2.2, +0.38; X 4.9, -0.3, 2.3, +0.41 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 28 | 5.5 | H 4.5, -1.0, 2.2, +0.35; N 5.9, +0.4, 2.2, +0.42; X 5.2, -0.3, 2.1, +0.37 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 39 | 5.2 | H 4.1, -1.2, 1.8, +0.34; N 5.3, +0.0, 2.2, +0.39; X 4.7, -0.6, 1.9, +0.51 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 28 | 5.5 | H 3.9, -1.6, 2.4, +0.33; N 5.9, +0.4, 2.2, +0.42; X 4.9, -0.6, 1.9, +0.39 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 18 | 7.0 | H 6.8, -0.2, 2.4, +0.31; N 6.9, -0.1, 3.1, +0.21; X 6.8, -0.2, 2.7, +0.36 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 13 | 6.6 | H 6.6, +0.0, 2.3, -0.06; N 7.5, +0.9, 3.5, +0.50; X 7.1, +0.4, 2.6, -0.02 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 16 | 7.3 | H 5.9, -1.4, 2.0, +0.31; N 7.4, +0.1, 3.5, +0.16; X 6.7, -0.6, 2.3, +0.42 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 11 | 6.7 | H 5.8, -0.9, 2.4, -0.14; N 8.0, +1.2, 3.6, +0.59; X 6.9, +0.2, 3.0, +0.11 |

#### W2-quiet: Aspen Snowmass

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 455 (107) | H 23%, N 25%, tie 53% of 455 | 199 (70 / 74) | 0.803 | 2022-23 24/16 (106; 57); 2023-24 8/22 (106; 47); 2024-25 22/17 (121; 51); 2025-26 16/19 (122; 44) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 217 (54) | H 17%, N 29%, tie 54% of 217 | 101 (26 / 50) | 0.00791 | 2020-21 15/26 (106; 54); 2021-22 11/24 (111; 47) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 455 (107) | X 25%, N 22%, tie 53% of 455 | 199 (79 / 64) | 0.242 | 2022-23 27/12 (106; 57); 2023-24 10/20 (106; 47); 2024-25 23/16 (121; 51); 2025-26 19/16 (122; 44) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 217 (54) | X 18%, N 27%, tie 54% of 217 | 101 (27 / 47) | 0.0265 | 2020-21 15/25 (106; 54); 2021-22 12/22 (111; 47) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 455 (107) | X 25%, H 22%, tie 53% of 455 | 199 (76 / 67) | 0.504 | 2022-23 16/23 (106; 57); 2023-24 22/8 (106; 47); 2024-25 19/20 (121; 51); 2025-26 19/16 (122; 44) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 217 (54) | X 29%, H 16%, tie 54% of 217 | 101 (52 / 24) | 0.00176 | 2020-21 27/14 (106; 54); 2021-22 25/10 (111; 47) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 45 (13) | H 47%, N 53%, tie 0% of 45 | 42 (19 / 23) | 0.644 | 2022-23 6/6 (13; 12); 2023-24 3/7 (12; 10); 2024-25 6/5 (11; 11); 2025-26 4/5 (9; 9) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (8) | H 57%, N 43%, tie 0% of 14 | 14 (8 / 6) | 0.791 | 2020-21 6/3 (9; 9); 2021-22 2/3 (5; 5) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 45 (13) | X 62%, N 38%, tie 0% of 45 | 42 (26 / 16) | 0.164 | 2022-23 10/2 (13; 12); 2023-24 4/6 (12; 10); 2024-25 6/5 (11; 11); 2025-26 6/3 (9; 9) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (8) | X 71%, N 29%, tie 0% of 14 | 14 (10 / 4) | 0.18 | 2020-21 7/2 (9; 9); 2021-22 3/2 (5; 5) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 45 (13) | X 56%, H 44%, tie 0% of 45 | 42 (24 / 18) | 0.441 | 2022-23 6/6 (13; 12); 2023-24 7/3 (12; 10); 2024-25 6/5 (11; 11); 2025-26 5/4 (9; 9) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (8) | X 43%, H 57%, tie 0% of 14 | 14 (6 / 8) | 0.791 | 2020-21 3/6 (9; 9); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 15 thin (5) | H 7%, N 93%, tie 0% of 15 | 15 (1 / 14) | 0.000977 | 2022-23 0/6 (6; 6) x; 2023-24 0/2 (2; 2) x; 2024-25 0/3 (3; 3) x; 2025-26 1/3 (4; 4) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (3) | H 29%, N 71%, tie 0% of 7 | 7 (2 / 5) | 0.453 | 2020-21 2/2 (4; 4); 2021-22 0/3 (3; 3) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 15 thin (5) | X 33%, N 67%, tie 0% of 15 | 15 (5 / 10) | 0.302 | 2022-23 4/2 (6; 6) x; 2023-24 0/2 (2; 2) x; 2024-25 0/3 (3; 3) x; 2025-26 1/3 (4; 4) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (3) | X 57%, N 43%, tie 0% of 7 | 7 (4 / 3) | 1 | 2020-21 3/1 (4; 4); 2021-22 1/2 (3; 3) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 15 thin (5) | X 93%, H 7%, tie 0% of 15 | 15 (14 / 1) | 0.000977 | 2022-23 6/0 (6; 6) x; 2023-24 2/0 (2; 2) x; 2024-25 3/0 (3; 3) x; 2025-26 3/1 (4; 4) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (3) | X 71%, H 29%, tie 0% of 7 | 7 (5 / 2) | 0.453 | 2020-21 2/2 (4; 4); 2021-22 3/0 (3; 3) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 455 | 0.9 | H 0.8, -0.2, 0.0, +0.78; N 0.5, -0.4, 0.0, +0.74; X 0.7, -0.3, 0.0, +0.77 |
| all days | rule's cell | 2020-21 and 2021-22 | 217 | 0.8 | H 0.6, -0.2, 0.0, +0.70; N 0.5, -0.3, 0.0, +0.74; X 0.6, -0.2, 0.0, +0.71 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 45 | 5.0 | H 5.3, +0.4, 2.1, +0.19; N 3.8, -1.1, 2.2, +0.26; X 4.6, -0.4, 1.9, +0.28 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 14 | 6.4 | H 5.9, -0.6, 2.5, +0.46; N 4.8, -1.7, 1.9, +0.63; X 5.3, -1.1, 2.5, +0.58 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 15 | 5.7 | H 8.6, +2.8, 4.9, +0.33; N 5.5, -0.3, 1.7, +0.65; X 7.0, +1.3, 2.8, +0.35 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 7 | 7.7 | H 8.3, +0.6, 2.6, +0.53; N 6.4, -1.3, 1.5, +0.73; X 7.4, -0.3, 1.3, +0.78 |

#### W2-quiet: Winter Park

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 513 (131) | H 30%, N 23%, tie 47% of 513 | 226 (92 / 64) | 0.0303 | 2022-23 33/14 (121; 66); 2023-24 19/17 (127; 53); 2024-25 19/21 (132; 53); 2025-26 21/12 (133; 54) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 236 (53) | H 33%, N 18%, tie 49% of 236 | 101 (47 / 25) | 0.0128 | 2020-21 24/10 (114; 47); 2021-22 23/15 (122; 54) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 513 (131) | H 28%, N 21%, tie 51% of 513 | 226 (87 / 58) | 0.0197 | 2022-23 32/11 (121; 66); 2023-24 16/18 (127; 53); 2024-25 20/18 (132; 53); 2025-26 19/11 (133; 54) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 236 (53) | H 28%, N 20%, tie 51% of 236 | 101 (43 / 30) | 0.16 | 2020-21 22/12 (114; 47); 2021-22 21/18 (122; 54) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 513 (131) | X 31%, N 22%, tie 47% of 513 | 226 (94 / 62) | 0.0128 | 2022-23 33/13 (121; 66); 2023-24 20/17 (127; 53); 2024-25 19/21 (132; 53); 2025-26 22/11 (133; 54) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 236 (53) | X 33%, N 17%, tie 49% of 236 | 101 (48 / 23) | 0.00407 | 2020-21 25/9 (114; 47); 2021-22 23/14 (122; 54) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 513 (131) | X 29%, N 20%, tie 51% of 513 | 226 (91 / 55) | 0.00362 | 2022-23 34/10 (121; 66); 2023-24 16/18 (127; 53); 2024-25 21/17 (132; 53); 2025-26 20/10 (133; 54) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 236 (53) | X 30%, N 19%, tie 51% of 236 | 101 (46 / 27) | 0.0344 | 2020-21 25/10 (114; 47); 2021-22 21/17 (122; 54) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 513 (131) | X 24%, H 29%, tie 47% of 513 | 226 (69 / 87) | 0.173 | 2022-23 16/31 (121; 66); 2023-24 19/17 (127; 53); 2024-25 22/18 (132; 53); 2025-26 12/21 (133; 54) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 236 (53) | X 21%, H 30%, tie 49% of 236 | 101 (30 / 41) | 0.235 | 2020-21 13/21 (114; 47); 2021-22 17/20 (122; 54) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 513 (131) | X 22%, H 27%, tie 51% of 513 | 226 (63 / 83) | 0.116 | 2022-23 11/32 (121; 66); 2023-24 21/14 (127; 53); 2024-25 19/20 (132; 53); 2025-26 12/17 (133; 54) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 236 (53) | X 22%, H 27%, tie 51% of 236 | 101 (33 / 40) | 0.483 | 2020-21 13/21 (114; 47); 2021-22 20/19 (122; 54) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 54 (9) | H 54%, N 46%, tie 0% of 54 | 47 (23 / 21) | 0.88 | 2022-23 8/4 (12; 12); 2023-24 5/3 (12; 10); 2024-25 3/10 (18; 14); 2025-26 7/4 (12; 11) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 25 (8) | H 60%, N 40%, tie 0% of 25 | 20 (12 / 8) | 0.503 | 2020-21 6/2 (13; 8); 2021-22 6/6 (12; 12) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 48 (9) | H 52%, N 48%, tie 0% of 48 | 43 (21 / 20) | 1 | 2022-23 6/4 (10; 10); 2023-24 4/5 (11; 10); 2024-25 4/7 (15; 12); 2025-26 7/4 (12; 11) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 20 (7) | H 45%, N 55%, tie 0% of 20 | 18 (8 / 10) | 0.815 | 2020-21 5/3 (10; 8); 2021-22 3/7 (10; 10) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 54 (9) | X 57%, N 43%, tie 0% of 54 | 47 (25 / 19) | 0.451 | 2022-23 8/4 (12; 12); 2023-24 6/2 (12; 10); 2024-25 3/10 (18; 14); 2025-26 8/3 (12; 11) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 25 (8) | X 64%, N 36%, tie 0% of 25 | 20 (13 / 7) | 0.263 | 2020-21 6/2 (13; 8); 2021-22 7/5 (12; 12) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 48 (9) | X 56%, N 44%, tie 0% of 48 | 43 (23 / 18) | 0.533 | 2022-23 6/4 (10; 10); 2023-24 4/5 (11; 10); 2024-25 5/6 (15; 12); 2025-26 8/3 (12; 11) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 20 (7) | X 55%, N 45%, tie 0% of 20 | 18 (10 / 8) | 0.815 | 2020-21 6/2 (10; 8); 2021-22 4/6 (10; 10) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 54 (9) | X 57%, H 43%, tie 0% of 54 | 47 (26 / 18) | 0.291 | 2022-23 6/6 (12; 12); 2023-24 5/3 (12; 10); 2024-25 11/2 (18; 14); 2025-26 4/7 (12; 11) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 25 (8) | X 56%, H 44%, tie 0% of 25 | 20 (12 / 8) | 0.503 | 2020-21 4/4 (13; 8); 2021-22 8/4 (12; 12) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 48 (9) | X 54%, H 46%, tie 0% of 48 | 43 (23 / 18) | 0.533 | 2022-23 4/6 (10; 10); 2023-24 7/2 (11; 10); 2024-25 8/3 (15; 12); 2025-26 4/7 (12; 11) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 20 (7) | X 60%, H 40%, tie 0% of 20 | 18 (11 / 7) | 0.481 | 2020-21 3/5 (10; 8); 2021-22 8/2 (10; 10) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 13 thin (3) | H 46%, N 54%, tie 0% of 13 | 13 (6 / 7) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 2/2 (4; 4) x; 2024-25 2/4 (6; 6) x; 2025-26 1/1 (2; 2) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 4 thin (2) | H 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2020-21 2/1 (3; 3); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 12 thin (3) | H 50%, N 50%, tie 0% of 12 | 12 (6 / 6) | 1 | 2022-23 0/0 (0; 0) x; 2023-24 2/2 (4; 4) x; 2024-25 3/3 (6; 6) x; 2025-26 1/1 (2; 2) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 3 thin (2) | H 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2020-21 2/0 (2; 2); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 13 thin (3) | X 54%, N 46%, tie 0% of 13 | 13 (7 / 6) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 3/1 (4; 4) x; 2024-25 2/4 (6; 6) x; 2025-26 1/1 (2; 2) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 4 thin (2) | X 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2020-21 2/1 (3; 3); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 12 thin (3) | X 50%, N 50%, tie 0% of 12 | 12 (6 / 6) | 1 | 2022-23 0/0 (0; 0) x; 2023-24 2/2 (4; 4) x; 2024-25 3/3 (6; 6) x; 2025-26 1/1 (2; 2) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 3 thin (2) | X 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2020-21 2/0 (2; 2); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 13 thin (3) | X 54%, H 46%, tie 0% of 13 | 13 (7 / 6) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 2/2 (4; 4) x; 2024-25 4/2 (6; 6) x; 2025-26 1/1 (2; 2) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 4 thin (2) | X 50%, H 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2020-21 1/2 (3; 3); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 12 thin (3) | X 58%, H 42%, tie 0% of 12 | 12 (7 / 5) | 0.774 | 2022-23 0/0 (0; 0) x; 2023-24 2/2 (4; 4) x; 2024-25 4/2 (6; 6) x; 2025-26 1/1 (2; 2) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 3 thin (2) | X 33%, H 67%, tie 0% of 3 | 3 (1 / 2) | 1 | 2020-21 0/2 (2; 2); 2021-22 1/0 (1; 1) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 513 | 1.3 | H 0.7, -0.5, 0.0, +0.80; N 0.8, -0.5, 0.0, +0.70; X 0.7, -0.5, 0.0, +0.78 |
| all days | rule's cell | 2020-21 and 2021-22 | 236 | 1.0 | H 0.6, -0.4, 0.0, +0.78; N 0.6, -0.4, 0.0, +0.63; X 0.6, -0.4, 0.0, +0.74 |
| all days | nearest cell | 2022-23 to 2025-26 | 513 | 1.3 | H 0.6, -0.7, 0.0, +0.79; N 0.8, -0.5, 0.0, +0.70; X 0.7, -0.6, 0.0, +0.78 |
| all days | nearest cell | 2020-21 and 2021-22 | 236 | 1.0 | H 0.4, -0.6, 0.0, +0.77; N 0.6, -0.4, 0.0, +0.63; X 0.5, -0.5, 0.0, +0.73 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 54 | 5.2 | H 4.3, -0.9, 2.0, +0.45; N 4.6, -0.6, 2.0, +0.34; X 4.4, -0.8, 1.7, +0.51 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 25 | 4.1 | H 3.7, -0.4, 2.4, +0.11; N 3.2, -0.9, 2.0, -0.10; X 3.4, -0.7, 1.4, +0.17 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 48 | 5.4 | H 3.5, -1.9, 1.6, +0.45; N 4.9, -0.4, 2.0, +0.34; X 4.2, -1.2, 1.7, +0.48 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 20 | 4.0 | H 2.9, -1.0, 1.3, +0.19; N 3.5, -0.5, 1.9, -0.01; X 3.2, -0.7, 1.2, +0.30 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 13 | 7.5 | H 6.7, -0.8, 3.6, +0.44; N 8.1, +0.6, 3.0, -0.02; X 7.4, -0.1, 2.5, +0.35 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 4 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 12 | 7.4 | H 5.3, -2.2, 2.8, +0.35; N 8.3, +0.9, 3.4, +0.04; X 6.8, -0.6, 2.8, +0.27 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 3 | – | – |

### W2, eve: all mornings (a description: the report's first 6 or 7 h are in neither forecast)

#### W2-all: Alta-Collins (stake) snow

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 609 (609) | H 27%, N 29%, tie 44% of 609 | 171 (60 / 49) | 0.338 | 2022-23 19/13 (152; 47); 2023-24 12/16 (153; 43); 2024-25 12/9 (152; 42); 2025-26 17/11 (152; 39) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 285 (285) | H 22%, N 28%, tie 49% of 285 | 91 (26 / 33) | 0.435 | 2020-21 16/17 (134; 48); 2021-22 10/16 (151; 43) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 609 (609) | H 27%, N 29%, tie 45% of 609 | 171 (61 / 51) | 0.395 | 2022-23 18/14 (152; 47); 2023-24 12/19 (153; 43); 2024-25 13/8 (152; 42); 2025-26 18/10 (152; 39) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 285 (285) | H 23%, N 27%, tie 50% of 285 | 91 (25 / 30) | 0.59 | 2020-21 15/18 (134; 48); 2021-22 10/12 (151; 43) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 609 (609) | X 31%, N 25%, tie 44% of 609 | 171 (71 / 43) | 0.0111 | 2022-23 21/12 (152; 47); 2023-24 14/15 (153; 43); 2024-25 17/7 (152; 42); 2025-26 19/9 (152; 39) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 285 (285) | X 25%, N 26%, tie 49% of 285 | 91 (28 / 30) | 0.896 | 2020-21 17/15 (134; 48); 2021-22 11/15 (151; 43) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 609 (609) | X 31%, N 24%, tie 45% of 609 | 171 (74 / 43) | 0.00532 | 2022-23 20/14 (152; 47); 2023-24 15/16 (153; 43); 2024-25 20/5 (152; 42); 2025-26 19/8 (152; 39) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 285 (285) | X 25%, N 25%, tie 50% of 285 | 91 (28 / 27) | 1 | 2020-21 17/15 (134; 48); 2021-22 11/12 (151; 43) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 609 (609) | X 31%, H 25%, tie 44% of 609 | 171 (60 / 51) | 0.448 | 2022-23 15/17 (152; 47); 2023-24 19/10 (153; 43); 2024-25 13/10 (152; 42); 2025-26 13/14 (152; 39) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 285 (285) | X 31%, H 20%, tie 49% of 285 | 91 (38 / 22) | 0.0519 | 2020-21 22/12 (134; 48); 2021-22 16/10 (151; 43) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 609 (609) | X 31%, H 24%, tie 45% of 609 | 171 (58 / 51) | 0.566 | 2022-23 16/16 (152; 47); 2023-24 20/10 (153; 43); 2024-25 10/11 (152; 42); 2025-26 12/14 (152; 39) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 285 (285) | X 29%, H 21%, tie 50% of 285 | 91 (34 / 21) | 0.105 | 2020-21 21/12 (134; 48); 2021-22 13/9 (151; 43) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 159 (159) | H 49%, N 51%, tie 0% of 159 | 68 (30 / 25) | 0.59 | 2022-23 7/6 (46; 16); 2023-24 6/9 (44; 18); 2024-25 9/5 (40; 18); 2025-26 8/5 (29; 16) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 55 (55) | H 44%, N 56%, tie 0% of 55 | 26 (10 / 15) | 0.424 | 2020-21 5/9 (24; 14); 2021-22 5/6 (31; 12) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 157 (157) | H 47%, N 53%, tie 0% of 157 | 68 (29 / 28) | 1 | 2022-23 7/7 (45; 16); 2023-24 5/10 (43; 18); 2024-25 10/5 (40; 18); 2025-26 7/6 (29; 16) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 55 (55) | H 44%, N 56%, tie 0% of 55 | 26 (10 / 15) | 0.424 | 2020-21 4/10 (24; 14); 2021-22 6/5 (31; 12) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 159 (159) | X 60%, N 40%, tie 0% of 159 | 68 (40 / 20) | 0.0135 | 2022-23 9/5 (46; 16); 2023-24 9/8 (44; 18); 2024-25 11/4 (40; 18); 2025-26 11/3 (29; 16) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 55 (55) | X 51%, N 49%, tie 0% of 55 | 26 (13 / 11) | 0.839 | 2020-21 8/5 (24; 14); 2021-22 5/6 (31; 12) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 157 (157) | X 60%, N 40%, tie 0% of 157 | 68 (41 / 20) | 0.00985 | 2022-23 9/6 (45; 16); 2023-24 9/8 (43; 18); 2024-25 12/3 (40; 18); 2025-26 11/3 (29; 16) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 55 (55) | X 49%, N 51%, tie 0% of 55 | 26 (12 / 12) | 1 | 2020-21 6/7 (24; 14); 2021-22 6/5 (31; 12) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 159 (159) | X 58%, H 42%, tie 0% of 159 | 68 (33 / 24) | 0.289 | 2022-23 6/7 (46; 16); 2023-24 12/4 (44; 18); 2024-25 8/6 (40; 18); 2025-26 7/7 (29; 16) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 55 (55) | X 58%, H 42%, tie 0% of 55 | 26 (16 / 9) | 0.23 | 2020-21 10/4 (24; 14); 2021-22 6/5 (31; 12) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 157 (157) | X 61%, H 39%, tie 0% of 157 | 68 (35 / 23) | 0.148 | 2022-23 7/7 (45; 16); 2023-24 12/3 (43; 18); 2024-25 7/7 (40; 18); 2025-26 9/6 (29; 16) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 55 (55) | X 60%, H 40%, tie 0% of 55 | 26 (17 / 8) | 0.108 | 2020-21 11/3 (24; 14); 2021-22 6/5 (31; 12) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 109 (109) | H 50%, N 50%, tie 0% of 109 | 57 (26 / 24) | 0.888 | 2022-23 7/6 (35; 15); 2023-24 6/8 (31; 15); 2024-25 7/4 (25; 14); 2025-26 6/6 (18; 13) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 36 (36) | H 50%, N 50%, tie 0% of 36 | 20 (7 / 9) | 0.804 | 2020-21 3/6 (16; 11); 2021-22 4/3 (20; 9) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 106 (106) | H 46%, N 54%, tie 0% of 106 | 57 (25 / 26) | 1 | 2022-23 7/5 (34; 15); 2023-24 5/10 (29; 15); 2024-25 7/4 (25; 14); 2025-26 6/7 (18; 13) | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 35 (35) | H 46%, N 54%, tie 0% of 35 | 20 (6 / 11) | 0.332 | 2020-21 2/8 (15; 11); 2021-22 4/3 (20; 9) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 109 (109) | X 62%, N 38%, tie 0% of 109 | 57 (35 / 17) | 0.0175 | 2022-23 10/4 (35; 15); 2023-24 8/7 (31; 15); 2024-25 9/3 (25; 14); 2025-26 8/3 (18; 13) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 36 (36) | X 53%, N 47%, tie 0% of 36 | 20 (8 / 8) | 1 | 2020-21 4/5 (16; 11); 2021-22 4/3 (20; 9) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 106 (106) | X 60%, N 40%, tie 0% of 106 | 57 (34 / 17) | 0.0241 | 2022-23 9/4 (34; 15); 2023-24 8/7 (29; 15); 2024-25 9/3 (25; 14); 2025-26 8/3 (18; 13) | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 35 (35) | X 49%, N 51%, tie 0% of 35 | 20 (7 / 10) | 0.629 | 2020-21 3/7 (15; 11); 2021-22 4/3 (20; 9) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 109 (109) | X 58%, H 42%, tie 0% of 109 | 57 (29 / 19) | 0.193 | 2022-23 7/6 (35; 15); 2023-24 9/4 (31; 15); 2024-25 6/4 (25; 14); 2025-26 7/5 (18; 13) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 36 (36) | X 53%, H 47%, tie 0% of 36 | 20 (10 / 7) | 0.629 | 2020-21 7/3 (16; 11); 2021-22 3/4 (20; 9) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 106 (106) | X 61%, H 39%, tie 0% of 106 | 57 (31 / 19) | 0.119 | 2022-23 6/6 (34; 15); 2023-24 11/4 (29; 15); 2024-25 6/4 (25; 14); 2025-26 8/5 (18; 13) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 35 (35) | X 54%, H 46%, tie 0% of 35 | 20 (11 / 6) | 0.332 | 2020-21 8/2 (15; 11); 2021-22 3/4 (20; 9) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 609 | 3.5 | H 1.7, -1.8, 0.0, +0.87; N 2.6, -0.9, 0.4, +0.82; X 2.2, -1.3, 0.2, +0.85 |
| all days | rule's cell | 2020-21 and 2021-22 | 285 | 2.5 | H 1.3, -1.2, 0.0, +0.84; N 1.9, -0.6, 0.1, +0.80; X 1.6, -0.9, 0.1, +0.82 |
| all days | nearest cell | 2022-23 to 2025-26 | 609 | 3.5 | H 1.6, -1.9, 0.1, +0.86; N 2.6, -0.9, 0.4, +0.82; X 2.1, -1.4, 0.2, +0.85 |
| all days | nearest cell | 2020-21 and 2021-22 | 285 | 2.5 | H 1.2, -1.2, 0.0, +0.83; N 1.9, -0.6, 0.1, +0.80; X 1.6, -0.9, 0.1, +0.83 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 159 | 10.0 | H 6.1, -3.9, 3.7, +0.54; N 9.1, -0.8, 3.8, +0.44; X 7.6, -2.4, 3.2, +0.55 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 55 | 8.8 | H 6.0, -2.8, 3.2, +0.63; N 8.1, -0.7, 3.0, +0.52; X 7.1, -1.8, 3.0, +0.63 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 157 | 10.0 | H 5.7, -4.3, 4.0, +0.57; N 9.2, -0.8, 3.8, +0.43; X 7.4, -2.6, 3.2, +0.57 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 55 | 8.8 | H 5.7, -3.1, 3.6, +0.64; N 8.1, -0.7, 3.0, +0.52; X 6.9, -1.9, 3.0, +0.64 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 109 | 11.8 | H 7.8, -4.0, 4.7, +0.39; N 11.4, -0.4, 3.9, +0.23; X 9.6, -2.2, 4.0, +0.37 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 36 | 10.7 | H 7.6, -3.1, 4.6, +0.61; N 10.3, -0.4, 3.6, +0.42; X 9.0, -1.8, 3.8, +0.59 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 106 | 12.0 | H 7.2, -4.7, 5.2, +0.45; N 11.6, -0.4, 4.1, +0.20; X 9.4, -2.5, 3.7, +0.40 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 35 | 10.9 | H 7.3, -3.5, 4.3, +0.66; N 10.5, -0.4, 3.6, +0.40; X 8.9, -2.0, 3.8, +0.61 |

#### W2-all: Jackson Hole

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 560 (133) | H 32%, N 35%, tie 33% of 560 | 177 (55 / 75) | 0.0953 | 2022-23 15/21 (136; 46); 2023-24 19/16 (143; 48); 2024-25 12/17 (141; 43); 2025-26 9/21 (140; 40) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 261 (56) | H 31%, N 31%, tie 37% of 261 | 86 (33 / 31) | 0.901 | 2020-21 18/15 (126; 45); 2021-22 15/16 (135; 41) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 560 (133) | H 32%, N 34%, tie 34% of 560 | 177 (60 / 68) | 0.536 | 2022-23 14/20 (136; 46); 2023-24 21/15 (143; 48); 2024-25 14/14 (141; 43); 2025-26 11/19 (140; 40) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 261 (56) | H 31%, N 31%, tie 38% of 261 | 88 (34 / 29) | 0.615 | 2020-21 18/16 (126; 47); 2021-22 16/13 (135; 41) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 560 (133) | X 34%, N 33%, tie 33% of 560 | 177 (60 / 70) | 0.43 | 2022-23 16/19 (136; 46); 2023-24 19/16 (143; 48); 2024-25 13/17 (141; 43); 2025-26 12/18 (140; 40) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 261 (56) | X 33%, N 30%, tie 37% of 261 | 86 (35 / 28) | 0.45 | 2020-21 18/15 (126; 45); 2021-22 17/13 (135; 41) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 560 (133) | X 33%, N 33%, tie 34% of 560 | 177 (61 / 66) | 0.723 | 2022-23 14/19 (136; 46); 2023-24 21/15 (143; 48); 2024-25 14/14 (141; 43); 2025-26 12/18 (140; 40) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 261 (56) | X 33%, N 30%, tie 38% of 261 | 88 (35 / 27) | 0.374 | 2020-21 18/16 (126; 47); 2021-22 17/11 (135; 41) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 560 (133) | X 38%, H 30%, tie 33% of 560 | 177 (82 / 49) | 0.00498 | 2022-23 22/14 (136; 46); 2023-24 19/17 (143; 48); 2024-25 18/11 (141; 43); 2025-26 23/7 (140; 40) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 261 (56) | X 34%, H 28%, tie 37% of 261 | 86 (35 / 28) | 0.45 | 2020-21 19/14 (126; 45); 2021-22 16/14 (135; 41) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 560 (133) | X 37%, H 30%, tie 34% of 560 | 177 (75 / 50) | 0.0314 | 2022-23 23/11 (136; 46); 2023-24 15/19 (143; 48); 2024-25 14/13 (141; 43); 2025-26 23/7 (140; 40) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 261 (56) | X 34%, H 29%, tie 38% of 261 | 88 (33 / 31) | 0.901 | 2020-21 18/16 (126; 47); 2021-22 15/15 (135; 41) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 133 (25) | H 53%, N 47%, tie 0% of 133 | 54 (25 / 22) | 0.771 | 2022-23 6/7 (37; 15); 2023-24 7/4 (28; 12); 2024-25 6/5 (34; 13); 2025-26 6/6 (34; 14) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 59 (7) | H 53%, N 47%, tie 0% of 59 | 26 (14 / 12) | 0.845 | 2020-21 8/7 (33; 15); 2021-22 6/5 (26; 11) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 120 (20) | H 52%, N 48%, tie 0% of 120 | 52 (24 / 21) | 0.766 | 2022-23 7/6 (32; 15); 2023-24 6/4 (23; 11); 2024-25 6/4 (34; 13); 2025-26 5/7 (31; 13) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 59 (7) | H 53%, N 47%, tie 0% of 59 | 27 (15 / 12) | 0.701 | 2020-21 8/8 (33; 16); 2021-22 7/4 (26; 11) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 133 (25) | X 60%, N 40%, tie 0% of 133 | 54 (31 / 17) | 0.0595 | 2022-23 8/4 (37; 15); 2023-24 7/4 (28; 12); 2024-25 8/4 (34; 13); 2025-26 8/5 (34; 14) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 59 (7) | X 58%, N 42%, tie 0% of 59 | 26 (16 / 10) | 0.327 | 2020-21 8/7 (33; 15); 2021-22 8/3 (26; 11) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 120 (20) | X 57%, N 43%, tie 0% of 120 | 52 (26 / 19) | 0.371 | 2022-23 7/5 (32; 15); 2023-24 6/4 (23; 11); 2024-25 7/4 (34; 13); 2025-26 6/6 (31; 13) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 59 (7) | X 56%, N 44%, tie 0% of 59 | 27 (15 / 11) | 0.557 | 2020-21 8/7 (33; 16); 2021-22 7/4 (26; 11) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 133 (25) | X 53%, H 47%, tie 0% of 133 | 54 (27 / 21) | 0.471 | 2022-23 8/6 (37; 15); 2023-24 6/5 (28; 12); 2024-25 6/5 (34; 13); 2025-26 7/5 (34; 14) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 59 (7) | X 61%, H 39%, tie 0% of 59 | 26 (16 / 7) | 0.0931 | 2020-21 9/4 (33; 15); 2021-22 7/3 (26; 11) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 120 (20) | X 54%, H 46%, tie 0% of 120 | 52 (26 / 21) | 0.56 | 2022-23 7/7 (32; 15); 2023-24 5/5 (23; 11); 2024-25 5/6 (34; 13); 2025-26 9/3 (31; 13) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 59 (7) | X 58%, H 42%, tie 0% of 59 | 27 (17 / 10) | 0.248 | 2020-21 10/6 (33; 16); 2021-22 7/4 (26; 11) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 78 (8) | H 54%, N 46%, tie 0% of 78 | 39 (19 / 14) | 0.487 | 2022-23 7/6 (23; 15); 2023-24 4/1 (14; 7); 2024-25 5/4 (23; 9); 2025-26 3/3 (18; 8) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 30 (3) | H 57%, N 43%, tie 0% of 30 | 17 (10 / 7) | 0.629 | 2020-21 5/4 (14; 9); 2021-22 5/3 (16; 8) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 71 (7) | H 52%, N 48%, tie 0% of 71 | 38 (17 / 15) | 0.86 | 2022-23 7/6 (19; 14); 2023-24 4/1 (14; 7); 2024-25 3/4 (20; 8); 2025-26 3/4 (18; 9) | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 27 (2) | H 59%, N 41%, tie 0% of 27 | 14 (8 / 5) | 0.581 | 2020-21 1/4 (11; 6); 2021-22 7/1 (16; 8) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 78 (8) | X 63%, N 37%, tie 0% of 78 | 39 (22 / 10) | 0.0501 | 2022-23 8/4 (23; 15); 2023-24 4/1 (14; 7); 2024-25 6/3 (23; 9); 2025-26 4/2 (18; 8) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 30 (3) | X 67%, N 33%, tie 0% of 30 | 17 (13 / 4) | 0.049 | 2020-21 6/3 (14; 9); 2021-22 7/1 (16; 8) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 71 (7) | X 58%, N 42%, tie 0% of 71 | 38 (19 / 13) | 0.377 | 2022-23 7/6 (19; 14); 2023-24 4/1 (14; 7); 2024-25 4/4 (20; 8); 2025-26 4/2 (18; 9) | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 27 (2) | X 67%, N 33%, tie 0% of 27 | 14 (10 / 4) | 0.18 | 2020-21 3/3 (11; 6); 2021-22 7/1 (16; 8) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 78 (8) | X 50%, H 50%, tie 0% of 78 | 39 (16 / 16) | 1 | 2022-23 6/7 (23; 15); 2023-24 2/2 (14; 7); 2024-25 5/4 (23; 9); 2025-26 3/3 (18; 8) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 30 (3) | X 50%, H 50%, tie 0% of 30 | 17 (7 / 8) | 1 | 2020-21 4/4 (14; 9); 2021-22 3/4 (16; 8) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 71 (7) | X 52%, H 48%, tie 0% of 71 | 38 (18 / 16) | 0.864 | 2022-23 7/7 (19; 14); 2023-24 1/4 (14; 7); 2024-25 5/3 (20; 8); 2025-26 5/2 (18; 9) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 27 (2) | X 56%, H 44%, tie 0% of 27 | 14 (8 / 4) | 0.388 | 2020-21 5/0 (11; 6); 2021-22 3/4 (16; 8) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 560 | 3.0 | H 1.9, -1.1, 0.4, +0.84; N 1.7, -1.3, 0.6, +0.85; X 1.8, -1.2, 0.5, +0.86 |
| all days | rule's cell | 2020-21 and 2021-22 | 261 | 2.7 | H 1.4, -1.3, 0.0, +0.83; N 1.5, -1.3, 0.3, +0.81; X 1.4, -1.3, 0.2, +0.83 |
| all days | nearest cell | 2022-23 to 2025-26 | 560 | 3.0 | H 1.7, -1.3, 0.5, +0.85; N 1.7, -1.3, 0.6, +0.85; X 1.7, -1.3, 0.5, +0.86 |
| all days | nearest cell | 2020-21 and 2021-22 | 261 | 2.7 | H 1.3, -1.4, 0.0, +0.83; N 1.5, -1.3, 0.3, +0.81; X 1.4, -1.3, 0.2, +0.83 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 133 | 8.3 | H 6.6, -1.6, 2.7, +0.43; N 5.6, -2.7, 2.9, +0.50; X 6.1, -2.2, 2.3, +0.51 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 59 | 9.0 | H 5.3, -3.7, 3.0, +0.39; N 5.3, -3.7, 2.4, +0.52; X 5.3, -3.7, 2.6, +0.54 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 120 | 8.7 | H 6.4, -2.3, 2.8, +0.47; N 6.0, -2.7, 3.0, +0.45; X 6.2, -2.5, 2.7, +0.52 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 59 | 9.0 | H 5.0, -4.0, 2.8, +0.40; N 5.3, -3.7, 2.4, +0.52; X 5.1, -3.9, 2.7, +0.54 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 78 | 9.8 | H 8.7, -1.1, 2.7, +0.31; N 7.1, -2.7, 3.2, +0.36; X 7.9, -1.9, 2.4, +0.41 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 30 | 11.5 | H 7.2, -4.3, 4.1, -0.11; N 6.9, -4.6, 4.1, +0.18; X 7.1, -4.4, 4.5, +0.03 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 71 | 10.2 | H 8.2, -1.9, 3.1, +0.37; N 7.5, -2.6, 3.5, +0.31; X 7.9, -2.3, 2.9, +0.42 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 27 | 11.6 | H 7.0, -4.6, 3.7, -0.11; N 7.2, -4.4, 4.0, +0.16; X 7.1, -4.5, 4.0, -0.03 |

#### W2-all: Steamboat

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 572 (135) | H 34%, N 31%, tie 36% of 572 | 189 (70 / 56) | 0.247 | 2022-23 16/23 (144; 54); 2023-24 12/17 (146; 43); 2024-25 18/9 (145; 44); 2025-26 24/7 (137; 48) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 265 (55) | H 36%, N 28%, tie 36% of 265 | 88 (41 / 22) | 0.0226 | 2020-21 19/10 (128; 43); 2021-22 22/12 (137; 45) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 572 (135) | H 34%, N 30%, tie 36% of 572 | 187 (70 / 54) | 0.178 | 2022-23 15/22 (144; 54); 2023-24 12/16 (146; 43); 2024-25 19/9 (145; 42); 2025-26 24/7 (137; 48) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 265 (55) | H 35%, N 29%, tie 37% of 265 | 88 (43 / 21) | 0.00815 | 2020-21 19/10 (128; 43); 2021-22 24/11 (137; 45) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 572 (135) | X 37%, N 27%, tie 36% of 572 | 189 (77 / 49) | 0.0158 | 2022-23 16/22 (144; 54); 2023-24 16/14 (146; 43); 2024-25 19/8 (145; 44); 2025-26 26/5 (137; 48) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 265 (55) | X 39%, N 25%, tie 36% of 265 | 88 (47 / 17) | 0.000227 | 2020-21 22/8 (128; 43); 2021-22 25/9 (137; 45) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 572 (135) | X 37%, N 27%, tie 36% of 572 | 187 (81 / 43) | 0.00082 | 2022-23 17/20 (144; 54); 2023-24 16/11 (146; 43); 2024-25 21/7 (145; 42); 2025-26 27/5 (137; 48) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 265 (55) | X 39%, N 25%, tie 37% of 265 | 88 (49 / 17) | 0.000101 | 2020-21 23/8 (128; 43); 2021-22 26/9 (137; 45) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 572 (135) | X 34%, H 30%, tie 36% of 572 | 189 (67 / 60) | 0.595 | 2022-23 27/12 (144; 54); 2023-24 18/11 (146; 43); 2024-25 13/15 (145; 44); 2025-26 9/22 (137; 48) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 265 (55) | X 33%, H 31%, tie 36% of 265 | 88 (29 / 38) | 0.328 | 2020-21 12/19 (128; 43); 2021-22 17/19 (137; 45) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 572 (135) | X 35%, H 29%, tie 36% of 572 | 187 (66 / 55) | 0.363 | 2022-23 24/12 (144; 54); 2023-24 19/9 (146; 43); 2024-25 12/14 (145; 42); 2025-26 11/20 (137; 48) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 265 (55) | X 33%, H 30%, tie 37% of 265 | 88 (28 / 38) | 0.268 | 2020-21 12/19 (128; 43); 2021-22 16/19 (137; 45) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 161 (32) | H 53%, N 47%, tie 0% of 161 | 76 (35 / 29) | 0.532 | 2022-23 8/9 (49; 23); 2023-24 7/8 (38; 18); 2024-25 10/6 (45; 18); 2025-26 10/6 (29; 17) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 70 (8) | H 51%, N 49%, tie 0% of 70 | 31 (14 / 10) | 0.541 | 2020-21 7/4 (38; 17); 2021-22 7/6 (32; 14) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 156 (28) | H 54%, N 46%, tie 0% of 156 | 76 (34 / 27) | 0.443 | 2022-23 8/8 (47; 23); 2023-24 6/9 (37; 18); 2024-25 10/6 (43; 18); 2025-26 10/4 (29; 17) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 69 (8) | H 49%, N 51%, tie 0% of 69 | 31 (15 / 9) | 0.307 | 2020-21 7/3 (36; 16); 2021-22 8/6 (33; 15) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 161 (32) | X 63%, N 37%, tie 0% of 161 | 76 (43 / 20) | 0.00515 | 2022-23 11/8 (49; 23); 2023-24 10/4 (38; 18); 2024-25 10/5 (45; 18); 2025-26 12/3 (29; 17) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 70 (8) | X 60%, N 40%, tie 0% of 70 | 31 (19 / 7) | 0.029 | 2020-21 10/3 (38; 17); 2021-22 9/4 (32; 14) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 156 (28) | X 65%, N 35%, tie 0% of 156 | 76 (44 / 16) | 0.000394 | 2022-23 11/7 (47; 23); 2023-24 9/4 (37; 18); 2024-25 11/5 (43; 18); 2025-26 13/0 (29; 17) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 69 (8) | X 58%, N 42%, tie 0% of 69 | 31 (19 / 7) | 0.029 | 2020-21 9/3 (36; 16); 2021-22 10/4 (33; 15) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 161 (32) | X 55%, H 45%, tie 0% of 161 | 76 (37 / 26) | 0.207 | 2022-23 13/5 (49; 23); 2023-24 9/6 (38; 18); 2024-25 9/6 (45; 18); 2025-26 6/9 (29; 17) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 70 (8) | X 63%, H 37%, tie 0% of 70 | 31 (15 / 10) | 0.424 | 2020-21 7/6 (38; 17); 2021-22 8/4 (32; 14) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 156 (28) | X 58%, H 42%, tie 0% of 156 | 76 (39 / 19) | 0.0119 | 2022-23 12/5 (47; 23); 2023-24 11/3 (37; 18); 2024-25 10/4 (43; 18); 2025-26 6/7 (29; 17) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 69 (8) | X 64%, H 36%, tie 0% of 69 | 31 (15 / 11) | 0.557 | 2020-21 6/6 (36; 16); 2021-22 9/5 (33; 15) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 84 (13) | H 55%, N 45%, tie 0% of 84 | 50 (24 / 21) | 0.766 | 2022-23 7/9 (29; 18); 2023-24 5/7 (23; 14); 2024-25 6/3 (19; 9); 2025-26 6/2 (13; 9) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 36 (2) | H 58%, N 42%, tie 0% of 36 | 17 (9 / 5) | 0.424 | 2020-21 5/2 (19; 9); 2021-22 4/3 (17; 8) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 82 (12) | H 57%, N 43%, tie 0% of 82 | 49 (25 / 20) | 0.551 | 2022-23 7/8 (26; 16); 2023-24 5/7 (23; 14); 2024-25 6/3 (19; 9); 2025-26 7/2 (14; 10) | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 35 (2) | H 54%, N 46%, tie 0% of 35 | 17 (9 / 6) | 0.607 | 2020-21 5/2 (19; 9); 2021-22 4/4 (16; 8) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 84 (13) | X 65%, N 35%, tie 0% of 84 | 50 (29 / 16) | 0.0725 | 2022-23 9/8 (29; 18); 2023-24 7/4 (23; 14); 2024-25 6/3 (19; 9); 2025-26 7/1 (13; 9) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 36 (2) | X 64%, N 36%, tie 0% of 36 | 17 (11 / 4) | 0.118 | 2020-21 6/2 (19; 9); 2021-22 5/2 (17; 8) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 82 (12) | X 67%, N 33%, tie 0% of 82 | 49 (30 / 14) | 0.0226 | 2022-23 8/7 (26; 16); 2023-24 8/3 (23; 14); 2024-25 6/3 (19; 9); 2025-26 8/1 (14; 10) | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 35 (2) | X 66%, N 34%, tie 0% of 35 | 17 (11 / 3) | 0.0574 | 2020-21 6/2 (19; 9); 2021-22 5/1 (16; 8) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 84 (13) | X 51%, H 49%, tie 0% of 84 | 50 (24 / 20) | 0.652 | 2022-23 11/5 (29; 18); 2023-24 8/4 (23; 14); 2024-25 3/6 (19; 9); 2025-26 2/5 (13; 9) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 36 (2) | X 61%, H 39%, tie 0% of 36 | 17 (10 / 6) | 0.454 | 2020-21 4/4 (19; 9); 2021-22 6/2 (17; 8) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 82 (12) | X 52%, H 48%, tie 0% of 82 | 49 (26 / 18) | 0.291 | 2022-23 10/5 (26; 16); 2023-24 8/4 (23; 14); 2024-25 3/5 (19; 9); 2025-26 5/4 (14; 10) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 35 (2) | X 63%, H 37%, tie 0% of 35 | 17 (11 / 5) | 0.21 | 2020-21 4/4 (19; 9); 2021-22 7/1 (16; 8) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 572 | 2.1 | H 1.7, -0.4, 0.1, +0.85; N 2.2, +0.1, 0.4, +0.82; X 2.0, -0.1, 0.3, +0.84 |
| all days | rule's cell | 2020-21 and 2021-22 | 265 | 1.8 | H 1.3, -0.5, 0.0, +0.86; N 2.1, +0.3, 0.3, +0.78; X 1.7, -0.1, 0.2, +0.82 |
| all days | nearest cell | 2022-23 to 2025-26 | 572 | 2.1 | H 1.5, -0.6, 0.1, +0.85; N 2.2, +0.1, 0.4, +0.82; X 1.9, -0.2, 0.3, +0.84 |
| all days | nearest cell | 2020-21 and 2021-22 | 265 | 1.8 | H 1.1, -0.7, 0.0, +0.86; N 2.1, +0.3, 0.3, +0.78; X 1.6, -0.2, 0.2, +0.82 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 161 | 5.7 | H 5.4, -0.2, 1.7, +0.59; N 6.8, +1.1, 2.0, +0.52; X 6.1, +0.4, 1.8, +0.63 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 70 | 5.0 | H 4.2, -0.8, 1.9, +0.49; N 6.5, +1.5, 2.3, +0.45; X 5.4, +0.3, 1.7, +0.52 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 156 | 5.8 | H 4.9, -0.9, 1.9, +0.61; N 6.9, +1.1, 2.2, +0.48; X 5.9, +0.1, 1.8, +0.61 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 69 | 5.1 | H 3.7, -1.4, 2.0, +0.51; N 6.6, +1.5, 2.5, +0.42; X 5.1, +0.0, 1.7, +0.53 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 84 | 7.3 | H 7.9, +0.6, 1.9, +0.51; N 9.4, +2.1, 3.3, +0.35; X 8.6, +1.4, 2.4, +0.51 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 36 | 6.2 | H 6.2, +0.0, 2.7, +0.40; N 8.8, +2.6, 3.2, +0.51; X 7.5, +1.3, 2.3, +0.54 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 82 | 7.3 | H 7.2, -0.2, 2.2, +0.52; N 9.5, +2.1, 3.2, +0.35; X 8.3, +1.0, 2.1, +0.54 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 35 | 6.3 | H 5.4, -1.0, 2.8, +0.45; N 8.9, +2.6, 3.1, +0.49; X 7.1, +0.8, 1.9, +0.56 |

#### W2-all: Arapahoe Basin

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 544 (128) | H 32%, N 30%, tie 38% of 544 | 233 (77 / 76) | 1 | 2022-23 23/26 (130; 63); 2023-24 17/17 (116; 57); 2024-25 18/21 (148; 55); 2025-26 19/12 (150; 58) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (60) | H 30%, N 31%, tie 39% of 272 | 107 (38 / 38) | 1 | 2020-21 20/15 (125; 50); 2021-22 18/23 (147; 57) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 544 (128) | H 30%, N 31%, tie 39% of 544 | 229 (74 / 73) | 1 | 2022-23 19/27 (130; 63); 2023-24 16/17 (116; 55); 2024-25 19/18 (148; 55); 2025-26 20/11 (150; 56) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 272 (60) | H 33%, N 26%, tie 40% of 272 | 107 (47 / 32) | 0.115 | 2020-21 25/13 (125; 50); 2021-22 22/19 (147; 57) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 544 (128) | X 35%, N 28%, tie 38% of 544 | 233 (85 / 68) | 0.196 | 2022-23 24/24 (130; 63); 2023-24 17/16 (116; 57); 2024-25 23/17 (148; 55); 2025-26 21/11 (150; 58) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (60) | X 33%, N 28%, tie 39% of 272 | 107 (44 / 34) | 0.308 | 2020-21 21/15 (125; 50); 2021-22 23/19 (147; 57) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 544 (128) | X 33%, N 28%, tie 39% of 544 | 229 (85 / 65) | 0.121 | 2022-23 22/24 (130; 63); 2023-24 17/16 (116; 55); 2024-25 23/15 (148; 55); 2025-26 23/10 (150; 56) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 272 (60) | X 35%, N 24%, tie 40% of 272 | 107 (51 / 29) | 0.0183 | 2020-21 26/13 (125; 50); 2021-22 25/16 (147; 57) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 544 (128) | X 33%, H 29%, tie 38% of 544 | 233 (84 / 69) | 0.258 | 2022-23 30/19 (130; 63); 2023-24 19/15 (116; 57); 2024-25 21/18 (148; 55); 2025-26 14/17 (150; 58) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 272 (60) | X 34%, H 27%, tie 39% of 272 | 107 (44 / 31) | 0.165 | 2020-21 18/16 (125; 50); 2021-22 26/15 (147; 57) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 544 (128) | X 33%, H 28%, tie 39% of 544 | 229 (79 / 70) | 0.512 | 2022-23 29/18 (130; 63); 2023-24 18/16 (116; 55); 2024-25 19/19 (148; 55); 2025-26 13/17 (150; 56) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 272 (60) | X 30%, H 30%, tie 40% of 272 | 107 (38 / 40) | 0.91 | 2020-21 16/22 (125; 50); 2021-22 22/18 (147; 57) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 92 (25) | H 54%, N 46%, tie 0% of 92 | 58 (30 / 24) | 0.497 | 2022-23 10/5 (24; 16); 2023-24 5/9 (21; 15); 2024-25 7/3 (23; 11); 2025-26 8/7 (24; 16) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 44 (15) | H 50%, N 50%, tie 0% of 44 | 30 (15 / 14) | 1 | 2020-21 8/6 (21; 14); 2021-22 7/8 (23; 16) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 81 (21) | H 52%, N 48%, tie 0% of 81 | 54 (24 / 21) | 0.766 | 2022-23 5/6 (21; 14); 2023-24 5/7 (18; 13); 2024-25 6/2 (20; 11); 2025-26 8/6 (22; 16) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 42 (15) | H 62%, N 38%, tie 0% of 42 | 30 (18 / 12) | 0.362 | 2020-21 9/5 (20; 14); 2021-22 9/7 (22; 16) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 92 (25) | X 60%, N 40%, tie 0% of 92 | 58 (33 / 19) | 0.0704 | 2022-23 11/3 (24; 16); 2023-24 5/8 (21; 15); 2024-25 8/2 (23; 11); 2025-26 9/6 (24; 16) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 44 (15) | X 59%, N 41%, tie 0% of 44 | 30 (19 / 10) | 0.136 | 2020-21 8/6 (21; 14); 2021-22 11/4 (23; 16) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 81 (21) | X 59%, N 41%, tie 0% of 81 | 54 (28 / 16) | 0.0961 | 2022-23 7/4 (21; 14); 2023-24 5/6 (18; 13); 2024-25 7/1 (20; 11); 2025-26 9/5 (22; 16) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 42 (15) | X 64%, N 36%, tie 0% of 42 | 30 (19 / 11) | 0.2 | 2020-21 9/5 (20; 14); 2021-22 10/6 (22; 16) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 92 (25) | X 57%, H 43%, tie 0% of 92 | 58 (30 / 24) | 0.497 | 2022-23 9/6 (24; 16); 2023-24 11/4 (21; 15); 2024-25 3/7 (23; 11); 2025-26 7/7 (24; 16) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 44 (15) | X 59%, H 41%, tie 0% of 44 | 30 (16 / 11) | 0.442 | 2020-21 7/6 (21; 14); 2021-22 9/5 (23; 16) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 81 (21) | X 57%, H 43%, tie 0% of 81 | 54 (27 / 20) | 0.382 | 2022-23 8/4 (21; 14); 2023-24 9/4 (18; 13); 2024-25 3/5 (20; 11); 2025-26 7/7 (22; 16) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 42 (15) | X 48%, H 52%, tie 0% of 42 | 30 (15 / 14) | 1 | 2020-21 6/8 (20; 14); 2021-22 9/6 (22; 16) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 27 (5) | H 56%, N 44%, tie 0% of 27 | 24 (13 / 10) | 0.678 | 2022-23 2/1 (3; 3) x; 2023-24 3/4 (8; 7) x; 2024-25 6/2 (9; 8) x; 2025-26 2/3 (7; 6) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 11 thin (2) | H 18%, N 82%, tie 0% of 11 | 8 (1 / 7) | 0.0703 | 2020-21 0/4 (5; 4); 2021-22 1/3 (6; 4) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 21 (4) | H 48%, N 52%, tie 0% of 21 | 20 (9 / 10) | 1 | 2022-23 1/2 (3; 3) x; 2023-24 3/3 (6; 6) x; 2024-25 4/3 (7; 7) x; 2025-26 1/2 (5; 4) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 56%, N 44%, tie 0% of 9 | 6 (3 / 3) | 1 | 2020-21 1/2 (4; 3); 2021-22 2/1 (5; 3) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 27 (5) | X 59%, N 41%, tie 0% of 27 | 24 (14 / 9) | 0.405 | 2022-23 2/1 (3; 3) x; 2023-24 4/3 (8; 7) x; 2024-25 6/2 (9; 8) x; 2025-26 2/3 (7; 6) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 11 thin (2) | X 36%, N 64%, tie 0% of 11 | 8 (3 / 5) | 0.727 | 2020-21 0/4 (5; 4); 2021-22 3/1 (6; 4) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 21 (4) | X 52%, N 48%, tie 0% of 21 | 20 (10 / 9) | 1 | 2022-23 1/2 (3; 3) x; 2023-24 3/3 (6; 6) x; 2024-25 5/2 (7; 7) x; 2025-26 1/2 (5; 4) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 56%, N 44%, tie 0% of 9 | 6 (3 / 3) | 1 | 2020-21 1/2 (4; 3); 2021-22 2/1 (5; 3) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 27 (5) | X 48%, H 52%, tie 0% of 27 | 24 (11 / 12) | 1 | 2022-23 2/1 (3; 3) x; 2023-24 4/3 (8; 7) x; 2024-25 2/6 (9; 8) x; 2025-26 3/2 (7; 6) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 11 thin (2) | X 82%, H 18%, tie 0% of 11 | 8 (7 / 1) | 0.0703 | 2020-21 4/0 (5; 4); 2021-22 3/1 (6; 4) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 21 (4) | X 62%, H 38%, tie 0% of 21 | 20 (12 / 7) | 0.359 | 2022-23 2/1 (3; 3) x; 2023-24 3/3 (6; 6) x; 2024-25 4/3 (7; 7) x; 2025-26 3/0 (5; 4) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 56%, H 44%, tie 0% of 9 | 6 (4 / 2) | 0.688 | 2020-21 2/1 (4; 3); 2021-22 2/1 (5; 3) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 544 | 1.3 | H 1.1, -0.2, 0.2, +0.80; N 1.1, -0.2, 0.2, +0.76; X 1.1, -0.2, 0.2, +0.79 |
| all days | rule's cell | 2020-21 and 2021-22 | 272 | 1.0 | H 1.1, +0.0, 0.1, +0.78; N 1.1, +0.1, 0.2, +0.73; X 1.1, +0.1, 0.1, +0.77 |
| all days | nearest cell | 2022-23 to 2025-26 | 544 | 1.3 | H 0.9, -0.4, 0.1, +0.79; N 1.1, -0.2, 0.2, +0.76; X 1.0, -0.3, 0.2, +0.79 |
| all days | nearest cell | 2020-21 and 2021-22 | 272 | 1.0 | H 0.9, -0.2, 0.1, +0.78; N 1.1, +0.1, 0.2, +0.73; X 1.0, -0.0, 0.1, +0.77 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 92 | 4.2 | H 4.8, +0.6, 1.9, +0.42; N 4.4, +0.1, 1.6, +0.41; X 4.6, +0.3, 1.8, +0.52 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 44 | 3.7 | H 4.6, +1.0, 1.8, +0.41; N 4.6, +1.0, 1.5, +0.33; X 4.6, +1.0, 1.6, +0.46 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 81 | 4.5 | H 4.2, -0.2, 2.0, +0.41; N 4.7, +0.2, 1.9, +0.38; X 4.5, -0.0, 1.9, +0.48 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 42 | 3.7 | H 3.9, +0.1, 1.4, +0.38; N 4.8, +1.0, 1.5, +0.33; X 4.3, +0.6, 1.4, +0.45 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 27 | 6.6 | H 7.5, +0.9, 2.4, +0.36; N 6.9, +0.3, 2.5, +0.24; X 7.2, +0.6, 2.2, +0.38 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 11 | 5.0 | H 8.5, +3.5, 3.1, +0.31; N 7.1, +2.1, 1.5, +0.58; X 7.8, +2.8, 1.9, +0.54 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 21 | 6.9 | H 6.9, +0.0, 2.6, +0.37; N 7.6, +0.7, 3.5, +0.14; X 7.2, +0.4, 2.7, +0.29 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 9 | 5.6 | H 7.1, +1.5, 2.2, +0.34; N 8.1, +2.5, 1.5, +0.55; X 7.6, +2.0, 1.4, +0.47 |

#### W2-all: Copper Mountain

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 597 (144) | H 29%, N 31%, tie 40% of 597 | 218 (63 / 77) | 0.272 | 2022-23 16/26 (144; 63); 2023-24 13/15 (151; 46); 2024-25 19/16 (151; 51); 2025-26 15/20 (151; 58) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 246 (63) | H 29%, N 29%, tie 41% of 246 | 105 (32 / 25) | 0.427 | 2020-21 14/12 (111; 50); 2021-22 18/13 (135; 55) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 597 (144) | H 28%, N 31%, tie 41% of 597 | 218 (59 / 81) | 0.0756 | 2022-23 17/27 (144; 65); 2023-24 15/14 (151; 46); 2024-25 17/19 (151; 51); 2025-26 10/21 (151; 56) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 246 (63) | H 29%, N 30%, tie 41% of 246 | 105 (32 / 25) | 0.427 | 2020-21 16/10 (111; 50); 2021-22 16/15 (135; 55) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 597 (144) | X 31%, N 28%, tie 40% of 597 | 218 (70 / 71) | 1 | 2022-23 16/26 (144; 63); 2023-24 17/13 (151; 46); 2024-25 20/15 (151; 51); 2025-26 17/17 (151; 58) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 246 (63) | X 32%, N 27%, tie 41% of 246 | 105 (34 / 22) | 0.141 | 2020-21 14/11 (111; 50); 2021-22 20/11 (135; 55) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 597 (144) | X 31%, N 28%, tie 41% of 597 | 218 (68 / 74) | 0.675 | 2022-23 17/26 (144; 65); 2023-24 18/13 (151; 46); 2024-25 20/17 (151; 51); 2025-26 13/18 (151; 56) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 246 (63) | X 32%, N 27%, tie 41% of 246 | 105 (35 / 22) | 0.111 | 2020-21 16/9 (111; 50); 2021-22 19/13 (135; 55) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 597 (144) | X 33%, H 27%, tie 40% of 597 | 218 (83 / 56) | 0.0271 | 2022-23 30/11 (144; 63); 2023-24 16/13 (151; 46); 2024-25 17/18 (151; 51); 2025-26 20/14 (151; 58) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 246 (63) | X 33%, H 26%, tie 41% of 246 | 105 (29 / 27) | 0.894 | 2020-21 12/14 (111; 50); 2021-22 17/13 (135; 55) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 597 (144) | X 33%, H 26%, tie 41% of 597 | 218 (86 / 54) | 0.00856 | 2022-23 29/15 (144; 65); 2023-24 15/14 (151; 46); 2024-25 21/16 (151; 51); 2025-26 21/9 (151; 56) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 246 (63) | X 32%, H 27%, tie 41% of 246 | 105 (28 / 28) | 1 | 2020-21 10/16 (111; 50); 2021-22 18/12 (135; 55) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 96 (25) | H 43%, N 57%, tie 0% of 96 | 55 (20 / 26) | 0.461 | 2022-23 9/6 (25; 18); 2023-24 2/9 (31; 14); 2024-25 4/7 (23; 12); 2025-26 5/4 (17; 11) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 35 (10) | H 40%, N 60%, tie 0% of 35 | 19 (6 / 12) | 0.238 | 2020-21 2/6 (12; 8); 2021-22 4/6 (23; 11) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 95 (25) | H 40%, N 60%, tie 0% of 95 | 55 (17 / 27) | 0.174 | 2022-23 8/7 (26; 18); 2023-24 2/9 (30; 14); 2024-25 3/7 (22; 12); 2025-26 4/4 (17; 11) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 34 (10) | H 38%, N 62%, tie 0% of 34 | 20 (6 / 13) | 0.167 | 2020-21 2/6 (12; 8); 2021-22 4/7 (22; 12) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 96 (25) | X 51%, N 49%, tie 0% of 96 | 55 (24 / 24) | 1 | 2022-23 10/6 (25; 18); 2023-24 4/7 (31; 14); 2024-25 4/7 (23; 12); 2025-26 6/4 (17; 11) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 35 (10) | X 51%, N 49%, tie 0% of 35 | 19 (9 / 8) | 1 | 2020-21 4/3 (12; 8); 2021-22 5/5 (23; 11) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 95 (25) | X 54%, N 46%, tie 0% of 95 | 55 (25 / 20) | 0.551 | 2022-23 9/6 (26; 18); 2023-24 5/6 (30; 14); 2024-25 5/4 (22; 12); 2025-26 6/4 (17; 11) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 34 (10) | X 50%, N 50%, tie 0% of 34 | 20 (9 / 9) | 1 | 2020-21 4/3 (12; 8); 2021-22 5/6 (22; 12) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 96 (25) | X 66%, H 34%, tie 0% of 96 | 55 (32 / 15) | 0.0186 | 2022-23 11/5 (25; 18); 2023-24 10/2 (31; 14); 2024-25 7/4 (23; 12); 2025-26 4/4 (17; 11) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 35 (10) | X 74%, H 26%, tie 0% of 35 | 19 (14 / 4) | 0.0309 | 2020-21 6/2 (12; 8); 2021-22 8/2 (23; 11) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 95 (25) | X 65%, H 35%, tie 0% of 95 | 55 (31 / 14) | 0.0161 | 2022-23 9/6 (26; 18); 2023-24 10/2 (30; 14); 2024-25 7/3 (22; 12); 2025-26 5/3 (17; 11) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 34 (10) | X 68%, H 32%, tie 0% of 34 | 20 (14 / 5) | 0.0636 | 2020-21 6/2 (12; 8); 2021-22 8/3 (22; 12) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 32 (5) | H 47%, N 53%, tie 0% of 32 | 26 (11 / 14) | 0.69 | 2022-23 2/2 (4; 4) x; 2023-24 2/5 (8; 7) x; 2024-25 4/5 (13; 9); 2025-26 3/2 (7; 6) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (1) | H 33%, N 67%, tie 0% of 9 | 6 (1 / 4) | 0.375 | 2020-21 0/3 (3; 3); 2021-22 1/1 (6; 3) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 31 (4) | H 48%, N 52%, tie 0% of 31 | 26 (12 / 13) | 1 | 2022-23 2/2 (4; 4) x; 2023-24 2/5 (8; 7) x; 2024-25 4/5 (12; 9); 2025-26 4/1 (7; 6) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (0) | H 50%, N 50%, tie 0% of 6 | 4 (2 / 2) | 1 | 2020-21 0/1 (1; 1); 2021-22 2/1 (5; 3) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 32 (5) | X 50%, N 50%, tie 0% of 32 | 26 (12 / 13) | 1 | 2022-23 2/2 (4; 4) x; 2023-24 2/5 (8; 7) x; 2024-25 4/5 (13; 9); 2025-26 4/1 (7; 6) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (1) | X 56%, N 44%, tie 0% of 9 | 6 (3 / 2) | 1 | 2020-21 2/1 (3; 3); 2021-22 1/1 (6; 3) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 31 (4) | X 55%, N 45%, tie 0% of 31 | 26 (14 / 11) | 0.69 | 2022-23 2/2 (4; 4) x; 2023-24 2/5 (8; 7) x; 2024-25 5/4 (12; 9); 2025-26 5/0 (7; 6) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (0) | X 67%, N 33%, tie 0% of 6 | 4 (3 / 1) | 0.625 | 2020-21 1/0 (1; 1); 2021-22 2/1 (5; 3) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 32 (5) | X 59%, H 41%, tie 0% of 32 | 26 (16 / 9) | 0.23 | 2022-23 3/1 (4; 4) x; 2023-24 6/1 (8; 7) x; 2024-25 5/4 (13; 9); 2025-26 2/3 (7; 6) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (1) | X 78%, H 22%, tie 0% of 9 | 6 (5 / 1) | 0.219 | 2020-21 3/0 (3; 3); 2021-22 2/1 (6; 3) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 31 (4) | X 61%, H 39%, tie 0% of 31 | 26 (16 / 9) | 0.23 | 2022-23 3/1 (4; 4) x; 2023-24 6/1 (8; 7) x; 2024-25 5/4 (12; 9); 2025-26 2/3 (7; 6) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (0) | X 50%, H 50%, tie 0% of 6 | 4 (2 / 2) | 1 | 2020-21 1/0 (1; 1); 2021-22 1/2 (5; 3) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 597 | 1.5 | H 1.0, -0.4, 0.1, +0.82; N 1.0, -0.5, 0.2, +0.78; X 1.0, -0.4, 0.2, +0.81 |
| all days | rule's cell | 2020-21 and 2021-22 | 246 | 1.2 | H 1.0, -0.2, 0.0, +0.86; N 0.8, -0.3, 0.1, +0.76; X 0.9, -0.3, 0.1, +0.85 |
| all days | nearest cell | 2022-23 to 2025-26 | 597 | 1.5 | H 0.9, -0.5, 0.1, +0.82; N 1.0, -0.5, 0.2, +0.78; X 1.0, -0.5, 0.2, +0.81 |
| all days | nearest cell | 2020-21 and 2021-22 | 246 | 1.2 | H 0.9, -0.3, 0.1, +0.85; N 0.8, -0.3, 0.1, +0.76; X 0.9, -0.3, 0.1, +0.85 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 96 | 5.2 | H 4.6, -0.5, 2.0, +0.32; N 4.5, -0.7, 2.4, +0.38; X 4.6, -0.6, 1.9, +0.43 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 35 | 4.1 | H 4.7, +0.6, 1.6, +0.35; N 3.6, -0.5, 1.5, +0.60; X 4.2, +0.0, 0.9, +0.55 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 95 | 5.2 | H 4.3, -1.0, 2.0, +0.32; N 4.5, -0.7, 2.4, +0.38; X 4.4, -0.8, 1.7, +0.44 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 34 | 4.1 | H 4.3, +0.2, 1.6, +0.37; N 3.7, -0.4, 1.5, +0.62; X 4.0, -0.1, 1.3, +0.58 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 32 | 6.9 | H 6.8, -0.1, 2.2, +0.31; N 6.7, -0.2, 2.7, +0.18; X 6.8, -0.1, 2.2, +0.37 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 9 | 5.9 | H 8.2, +2.3, 3.0, +0.21; N 5.3, -0.6, 1.5, +0.72; X 6.7, +0.9, 1.7, +0.75 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 31 | 6.8 | H 6.3, -0.5, 2.1, +0.36; N 6.7, -0.1, 2.6, +0.21; X 6.5, -0.3, 2.2, +0.45 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 6 | 7.0 | H 8.0, +1.0, 2.8, +0.09; N 6.1, -0.9, 1.9, +0.62; X 7.0, +0.0, 2.5, +0.88 |

#### W2-all: Pool: Colorado

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 1713 (407) | H 32%, N 30%, tie 38% of 1713 | 202 (66 / 67) | 1 | 2022-23 18/22 (418; 54); 2023-24 11/19 (413; 47); 2024-25 20/13 (444; 49); 2025-26 17/13 (438; 52) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 783 (178) | H 32%, N 29%, tie 39% of 783 | 81 (30 / 23) | 0.41 | 2020-21 12/10 (364; 36); 2021-22 18/13 (419; 45) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 1713 (407) | H 31%, N 31%, tie 39% of 1713 | 192 (65 / 66) | 1 | 2022-23 14/23 (418; 54); 2023-24 12/20 (413; 45); 2024-25 21/12 (444; 45); 2025-26 18/11 (438; 48) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 783 (178) | H 32%, N 28%, tie 39% of 783 | 81 (31 / 22) | 0.272 | 2020-21 14/9 (364; 36); 2021-22 17/13 (419; 45) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 1713 (407) | X 34%, N 28%, tie 38% of 1713 | 202 (81 / 54) | 0.0249 | 2022-23 22/18 (418; 54); 2023-24 17/12 (413; 47); 2024-25 23/11 (444; 49); 2025-26 19/13 (438; 52) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 783 (178) | X 35%, N 26%, tie 39% of 783 | 81 (35 / 16) | 0.011 | 2020-21 15/8 (364; 36); 2021-22 20/8 (419; 45) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 1713 (407) | X 34%, N 27%, tie 39% of 1713 | 192 (79 / 55) | 0.0465 | 2022-23 16/20 (418; 54); 2023-24 18/14 (413; 45); 2024-25 23/11 (444; 45); 2025-26 22/10 (438; 48) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 783 (178) | X 36%, N 25%, tie 39% of 783 | 81 (35 / 15) | 0.0066 | 2020-21 16/7 (364; 36); 2021-22 19/8 (419; 45) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 1713 (407) | X 34%, H 29%, tie 38% of 1713 | 202 (80 / 54) | 0.0304 | 2022-23 27/13 (418; 54); 2023-24 21/10 (413; 47); 2024-25 16/17 (444; 49); 2025-26 16/14 (438; 52) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 783 (178) | X 33%, H 28%, tie 39% of 783 | 81 (29 / 28) | 1 | 2020-21 13/11 (364; 36); 2021-22 16/17 (419; 45) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 1713 (407) | X 34%, H 28%, tie 39% of 1713 | 192 (78 / 54) | 0.0449 | 2022-23 24/13 (418; 54); 2023-24 23/10 (413; 45); 2024-25 16/17 (444; 45); 2025-26 15/14 (438; 48) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 783 (178) | X 32%, H 29%, tie 39% of 783 | 81 (30 / 27) | 0.791 | 2020-21 12/13 (364; 36); 2021-22 18/14 (419; 45) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 349 (82) | H 50%, N 50%, tie 0% of 349 | 73 (32 / 34) | 0.902 | 2022-23 11/10 (98; 23); 2023-24 5/10 (90; 16); 2024-25 9/6 (91; 18); 2025-26 7/8 (70; 16) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 149 (33) | H 48%, N 52%, tie 0% of 149 | 35 (15 / 16) | 1 | 2020-21 6/7 (71; 16); 2021-22 9/9 (78; 19) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 332 (74) | H 50%, N 50%, tie 0% of 332 | 73 (30 / 31) | 1 | 2022-23 9/9 (94; 23); 2023-24 4/9 (85; 16); 2024-25 9/9 (85; 18); 2025-26 8/4 (68; 16) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 145 (33) | H 50%, N 50%, tie 0% of 145 | 35 (15 / 12) | 0.701 | 2020-21 7/4 (68; 16); 2021-22 8/8 (77; 19) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 349 (82) | X 59%, N 41%, tie 0% of 349 | 73 (44 / 22) | 0.00921 | 2022-23 13/7 (98; 23); 2023-24 10/6 (90; 16); 2024-25 10/5 (91; 18); 2025-26 11/4 (70; 16) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 149 (33) | X 58%, N 42%, tie 0% of 149 | 35 (20 / 6) | 0.00936 | 2020-21 9/4 (71; 16); 2021-22 11/2 (78; 19) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 332 (74) | X 60%, N 40%, tie 0% of 332 | 73 (40 / 19) | 0.00864 | 2022-23 11/7 (94; 23); 2023-24 9/5 (85; 16); 2024-25 11/5 (85; 18); 2025-26 9/2 (68; 16) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 145 (33) | X 58%, N 42%, tie 0% of 145 | 35 (17 / 7) | 0.0639 | 2020-21 8/3 (68; 16); 2021-22 9/4 (77; 19) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 349 (82) | X 58%, H 42%, tie 0% of 349 | 73 (44 / 20) | 0.00369 | 2022-23 15/4 (98; 23); 2023-24 11/5 (90; 16); 2024-25 9/5 (91; 18); 2025-26 9/6 (70; 16) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 149 (33) | X 64%, H 36%, tie 0% of 149 | 35 (20 / 12) | 0.215 | 2020-21 9/6 (71; 16); 2021-22 11/6 (78; 19) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 332 (74) | X 60%, H 40%, tie 0% of 332 | 73 (44 / 20) | 0.00369 | 2022-23 13/6 (94; 23); 2023-24 12/3 (85; 16); 2024-25 12/5 (85; 18); 2025-26 7/6 (68; 16) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 145 (33) | X 60%, H 40%, tie 0% of 145 | 35 (18 / 11) | 0.265 | 2020-21 7/6 (68; 16); 2021-22 11/5 (77; 19) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 143 (23) | H 53%, N 47%, tie 0% of 143 | 53 (22 / 24) | 0.883 | 2022-23 7/9 (36; 18); 2023-24 3/8 (39; 14); 2024-25 6/3 (41; 9); 2025-26 6/4 (27; 12) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 56 (5) | H 46%, N 54%, tie 0% of 56 | 17 (8 / 9) | 1 | 2020-21 4/4 (27; 8); 2021-22 4/5 (29; 9) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 134 (20) | H 54%, N 46%, tie 0% of 134 | 50 (22 / 21) | 1 | 2022-23 6/7 (33; 16); 2023-24 4/8 (37; 14); 2024-25 5/3 (38; 9); 2025-26 7/3 (26; 11) | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 50 (4) | H 54%, N 46%, tie 0% of 50 | 16 (9 / 6) | 0.607 | 2020-21 5/3 (24; 8); 2021-22 4/3 (26; 8) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 143 (23) | X 61%, N 39%, tie 0% of 143 | 53 (28 / 19) | 0.243 | 2022-23 8/8 (36; 18); 2023-24 7/6 (39; 14); 2024-25 6/3 (41; 9); 2025-26 7/2 (27; 12) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 56 (5) | X 57%, N 43%, tie 0% of 56 | 17 (10 / 5) | 0.302 | 2020-21 4/2 (27; 8); 2021-22 6/3 (29; 9) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 134 (20) | X 62%, N 38%, tie 0% of 134 | 50 (27 / 16) | 0.126 | 2022-23 6/7 (33; 16); 2023-24 7/5 (37; 14); 2024-25 6/3 (38; 9); 2025-26 8/1 (26; 11) | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 50 (4) | X 64%, N 36%, tie 0% of 50 | 16 (10 / 5) | 0.302 | 2020-21 5/3 (24; 8); 2021-22 5/2 (26; 8) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 143 (23) | X 52%, H 48%, tie 0% of 143 | 53 (28 / 19) | 0.243 | 2022-23 12/4 (36; 18); 2023-24 9/3 (39; 14); 2024-25 3/6 (41; 9); 2025-26 4/6 (27; 12) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 56 (5) | X 68%, H 32%, tie 0% of 56 | 17 (10 / 5) | 0.302 | 2020-21 4/3 (27; 8); 2021-22 6/2 (29; 9) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 134 (20) | X 56%, H 44%, tie 0% of 134 | 50 (28 / 17) | 0.135 | 2022-23 10/4 (33; 16); 2023-24 9/4 (37; 14); 2024-25 4/5 (38; 9); 2025-26 5/4 (26; 11) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 50 (4) | X 60%, H 40%, tie 0% of 50 | 16 (10 / 4) | 0.18 | 2020-21 4/3 (24; 8); 2021-22 6/1 (26; 8) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 1713 | 1.6 | H 1.3, -0.3, 0.1, +0.82; N 1.4, -0.2, 0.3, +0.79; X 1.4, -0.3, 0.2, +0.82 |
| all days | rule's cell | 2020-21 and 2021-22 | 783 | 1.3 | H 1.1, -0.2, 0.0, +0.83; N 1.4, +0.0, 0.2, +0.75; X 1.2, -0.1, 0.2, +0.81 |
| all days | nearest cell | 2022-23 to 2025-26 | 1713 | 1.6 | H 1.1, -0.5, 0.1, +0.82; N 1.4, -0.2, 0.3, +0.79; X 1.3, -0.3, 0.2, +0.82 |
| all days | nearest cell | 2020-21 and 2021-22 | 783 | 1.3 | H 1.0, -0.4, 0.0, +0.83; N 1.4, +0.0, 0.2, +0.75; X 1.2, -0.2, 0.2, +0.81 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 349 | 5.2 | H 5.0, -0.1, 1.8, +0.48; N 5.5, +0.3, 1.9, +0.47; X 5.3, +0.1, 1.8, +0.56 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 149 | 4.4 | H 4.4, +0.0, 1.8, +0.43; N 5.3, +0.9, 1.7, +0.44; X 4.9, +0.4, 1.6, +0.52 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 332 | 5.3 | H 4.6, -0.8, 2.0, +0.48; N 5.7, +0.4, 2.1, +0.44; X 5.1, -0.2, 1.8, +0.54 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 145 | 4.5 | H 3.9, -0.6, 1.8, +0.44; N 5.4, +0.9, 1.8, +0.42; X 4.6, +0.2, 1.5, +0.52 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 143 | 7.1 | H 7.6, +0.5, 2.2, +0.44; N 8.3, +1.2, 3.0, +0.31; X 7.9, +0.9, 2.3, +0.45 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 56 | 5.9 | H 7.0, +1.1, 2.9, +0.34; N 7.9, +2.0, 2.7, +0.51; X 7.4, +1.5, 2.2, +0.57 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 134 | 7.1 | H 6.9, -0.2, 2.2, +0.46; N 8.5, +1.4, 2.9, +0.31; X 7.7, +0.6, 2.2, +0.48 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 50 | 6.3 | H 6.0, -0.3, 2.6, +0.40; N 8.4, +2.1, 2.8, +0.47; X 7.2, +0.9, 1.8, +0.57 |

#### W2-all: Grand Targhee

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 484 (116) | H 29%, N 38%, tie 33% of 484 | 179 (51 / 71) | 0.085 | 2022-23 12/22 (94; 52); 2023-24 12/17 (97; 42); 2024-25 11/20 (148; 40); 2025-26 16/12 (145; 45) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 263 (55) | H 30%, N 33%, tie 37% of 263 | 93 (35 / 33) | 0.904 | 2020-21 15/14 (127; 45); 2021-22 20/19 (136; 48) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 484 (116) | H 28%, N 38%, tie 35% of 484 | 179 (52 / 69) | 0.145 | 2022-23 12/19 (94; 52); 2023-24 10/20 (97; 42); 2024-25 13/19 (148; 40); 2025-26 17/11 (145; 45) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 263 (55) | H 29%, N 32%, tie 39% of 263 | 93 (38 / 28) | 0.268 | 2020-21 16/14 (127; 45); 2021-22 22/14 (136; 48) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 484 (116) | X 31%, N 36%, tie 33% of 484 | 179 (55 / 66) | 0.363 | 2022-23 14/21 (94; 52); 2023-24 13/16 (97; 42); 2024-25 11/19 (148; 40); 2025-26 17/10 (145; 45) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 263 (55) | X 32%, N 31%, tie 37% of 263 | 93 (35 / 32) | 0.807 | 2020-21 15/13 (127; 45); 2021-22 20/19 (136; 48) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 484 (116) | X 31%, N 35%, tie 35% of 484 | 179 (58 / 65) | 0.589 | 2022-23 16/18 (94; 52); 2023-24 11/19 (97; 42); 2024-25 13/19 (148; 40); 2025-26 18/9 (145; 45) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 263 (55) | X 31%, N 30%, tie 39% of 263 | 93 (38 / 28) | 0.268 | 2020-21 16/14 (127; 45); 2021-22 22/14 (136; 48) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 484 (116) | X 40%, H 26%, tie 33% of 484 | 179 (73 / 48) | 0.0287 | 2022-23 22/12 (94; 52); 2023-24 18/10 (97; 42); 2024-25 20/11 (148; 40); 2025-26 13/15 (145; 45) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 263 (55) | X 34%, H 29%, tie 37% of 263 | 93 (34 / 34) | 1 | 2020-21 14/15 (127; 45); 2021-22 20/19 (136; 48) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 484 (116) | X 40%, H 25%, tie 35% of 484 | 179 (74 / 47) | 0.0177 | 2022-23 21/11 (94; 52); 2023-24 22/8 (97; 42); 2024-25 19/12 (148; 40); 2025-26 12/16 (145; 45) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 263 (55) | X 33%, H 28%, tie 39% of 263 | 93 (30 / 37) | 0.464 | 2020-21 14/16 (127; 45); 2021-22 16/21 (136; 48) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 113 (22) | H 43%, N 57%, tie 0% of 113 | 56 (18 / 31) | 0.0854 | 2022-23 6/10 (24; 17); 2023-24 3/9 (23; 14); 2024-25 3/7 (36; 12); 2025-26 6/5 (30; 13) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 63 (10) | H 43%, N 57%, tie 0% of 63 | 28 (11 / 13) | 0.839 | 2020-21 3/7 (35; 14); 2021-22 8/6 (28; 14) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 110 (20) | H 43%, N 57%, tie 0% of 110 | 55 (17 / 30) | 0.0789 | 2022-23 8/7 (24; 17); 2023-24 4/9 (24; 14); 2024-25 2/8 (34; 12); 2025-26 3/6 (28; 12) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 62 (10) | H 39%, N 61%, tie 0% of 62 | 28 (11 / 14) | 0.69 | 2020-21 4/7 (35; 14); 2021-22 7/7 (27; 14) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 113 (22) | X 49%, N 51%, tie 0% of 113 | 56 (20 / 28) | 0.312 | 2022-23 6/10 (24; 17); 2023-24 5/8 (23; 14); 2024-25 3/6 (36; 12); 2025-26 6/4 (30; 13) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 63 (10) | X 48%, N 52%, tie 0% of 63 | 28 (11 / 12) | 1 | 2020-21 3/6 (35; 14); 2021-22 8/6 (28; 14) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 110 (20) | X 51%, N 49%, tie 0% of 110 | 55 (22 / 26) | 0.665 | 2022-23 9/6 (24; 17); 2023-24 6/8 (24; 14); 2024-25 3/8 (34; 12); 2025-26 4/4 (28; 12) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 62 (10) | X 45%, N 55%, tie 0% of 62 | 28 (11 / 14) | 0.69 | 2020-21 4/7 (35; 14); 2021-22 7/7 (27; 14) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 113 (22) | X 65%, H 35%, tie 0% of 113 | 56 (35 / 12) | 0.00109 | 2022-23 10/6 (24; 17); 2023-24 11/0 (23; 14); 2024-25 7/2 (36; 12); 2025-26 7/4 (30; 13) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 63 (10) | X 62%, H 38%, tie 0% of 63 | 28 (14 / 10) | 0.541 | 2020-21 7/3 (35; 14); 2021-22 7/7 (28; 14) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 110 (20) | X 65%, H 35%, tie 0% of 110 | 55 (36 / 13) | 0.0014 | 2022-23 9/6 (24; 17); 2023-24 11/2 (24; 14); 2024-25 9/2 (34; 12); 2025-26 7/3 (28; 12) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 62 (10) | X 63%, H 37%, tie 0% of 62 | 28 (15 / 10) | 0.424 | 2020-21 7/4 (35; 14); 2021-22 8/6 (27; 14) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 58 (5) | H 52%, N 48%, tie 0% of 58 | 34 (14 / 17) | 0.72 | 2022-23 5/4 (11; 9); 2023-24 3/3 (10; 7); 2024-25 3/5 (22; 9); 2025-26 3/5 (15; 9) | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 35 (5) | H 43%, N 57%, tie 0% of 35 | 21 (8 / 11) | 0.648 | 2020-21 3/7 (18; 11); 2021-22 5/4 (17; 10) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 54 (4) | H 48%, N 52%, tie 0% of 54 | 34 (15 / 15) | 1 | 2022-23 6/3 (10; 9); 2023-24 3/3 (10; 7); 2024-25 3/5 (21; 9); 2025-26 3/4 (13; 9) | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 29 (4) | H 31%, N 69%, tie 0% of 29 | 18 (4 / 11) | 0.118 | 2020-21 2/8 (17; 11); 2021-22 2/3 (12; 7) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 58 (5) | X 57%, N 43%, tie 0% of 58 | 34 (17 / 15) | 0.86 | 2022-23 5/4 (11; 9); 2023-24 3/3 (10; 7); 2024-25 4/4 (22; 9); 2025-26 5/4 (15; 9) | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 35 (5) | X 46%, N 54%, tie 0% of 35 | 21 (8 / 10) | 0.815 | 2020-21 3/6 (18; 11); 2021-22 5/4 (17; 10) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 54 (4) | X 56%, N 44%, tie 0% of 54 | 34 (16 / 13) | 0.711 | 2022-23 6/2 (10; 9); 2023-24 3/3 (10; 7); 2024-25 3/5 (21; 9); 2025-26 4/3 (13; 9) | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 29 (4) | X 38%, N 62%, tie 0% of 29 | 18 (4 / 10) | 0.18 | 2020-21 2/7 (17; 11); 2021-22 2/3 (12; 7) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 58 (5) | X 60%, H 40%, tie 0% of 58 | 34 (19 / 11) | 0.2 | 2022-23 4/5 (11; 9); 2023-24 4/2 (10; 7); 2024-25 5/3 (22; 9); 2025-26 6/1 (15; 9) | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 35 (5) | X 66%, H 34%, tie 0% of 35 | 21 (13 / 7) | 0.263 | 2020-21 8/3 (18; 11); 2021-22 5/4 (17; 10) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 54 (4) | X 57%, H 43%, tie 0% of 54 | 34 (17 / 13) | 0.585 | 2022-23 3/6 (10; 9); 2023-24 4/2 (10; 7); 2024-25 5/3 (21; 9); 2025-26 5/2 (13; 9) | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 29 (4) | X 72%, H 28%, tie 0% of 29 | 18 (12 / 3) | 0.0352 | 2020-21 8/2 (17; 11); 2021-22 4/1 (12; 7) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 484 | 2.6 | H 1.5, -1.0, 0.5, +0.83; N 1.8, -0.8, 0.5, +0.82; X 1.6, -0.9, 0.5, +0.84 |
| all days | rule's cell | 2020-21 and 2021-22 | 263 | 2.4 | H 1.3, -1.1, 0.0, +0.81; N 1.7, -0.6, 0.3, +0.81; X 1.5, -0.9, 0.2, +0.81 |
| all days | nearest cell | 2022-23 to 2025-26 | 484 | 2.6 | H 1.3, -1.3, 0.5, +0.83; N 1.8, -0.8, 0.5, +0.82; X 1.5, -1.0, 0.5, +0.84 |
| all days | nearest cell | 2020-21 and 2021-22 | 263 | 2.4 | H 1.1, -1.3, 0.0, +0.81; N 1.7, -0.6, 0.3, +0.81; X 1.4, -1.0, 0.2, +0.81 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 113 | 7.1 | H 5.4, -1.7, 2.4, +0.48; N 5.9, -1.2, 2.4, +0.50; X 5.6, -1.4, 2.3, +0.55 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 63 | 7.3 | H 4.8, -2.6, 3.0, +0.36; N 6.1, -1.2, 2.6, +0.40; X 5.4, -1.9, 2.6, +0.42 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 110 | 7.2 | H 4.7, -2.5, 2.6, +0.49; N 6.0, -1.2, 2.4, +0.48; X 5.3, -1.8, 2.0, +0.56 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 62 | 7.3 | H 4.2, -3.2, 3.4, +0.34; N 6.2, -1.2, 2.5, +0.41; X 5.2, -2.2, 3.0, +0.42 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 58 | 9.2 | H 7.7, -1.5, 2.7, +0.32; N 7.9, -1.3, 3.1, +0.34; X 7.8, -1.4, 2.5, +0.40 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 35 | 8.4 | H 6.3, -2.1, 3.6, +0.19; N 7.6, -0.8, 3.3, +0.52; X 6.9, -1.5, 3.5, +0.36 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 54 | 9.3 | H 6.8, -2.5, 2.9, +0.29; N 8.2, -1.1, 3.2, +0.35; X 7.5, -1.8, 2.8, +0.42 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 29 | 8.7 | H 5.4, -3.3, 5.5, +0.11; N 8.3, -0.5, 3.4, +0.53; X 6.8, -1.9, 3.8, +0.36 |

#### W2-all: Aspen Snowmass

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 570 (132) | H 29%, N 28%, tie 43% of 570 | 180 (57 / 57) | 1 | 2022-23 18/15 (146; 49); 2023-24 6/14 (140; 40); 2024-25 18/13 (144; 48); 2025-26 15/15 (140; 43) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (65) | H 24%, N 32%, tie 44% of 272 | 103 (32 / 45) | 0.171 | 2020-21 18/23 (128; 55); 2021-22 14/22 (144; 48) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 570 (132) | X 32%, N 25%, tie 43% of 570 | 180 (65 / 51) | 0.227 | 2022-23 21/10 (146; 49); 2023-24 8/14 (140; 40); 2024-25 19/12 (144; 48); 2025-26 17/15 (140; 43) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 272 (65) | X 26%, N 30%, tie 44% of 272 | 103 (34 / 41) | 0.489 | 2020-21 19/22 (128; 55); 2021-22 15/19 (144; 48) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 570 (132) | X 29%, H 28%, tie 43% of 570 | 180 (63 / 54) | 0.46 | 2022-23 16/17 (146; 49); 2023-24 15/6 (140; 40); 2024-25 17/16 (144; 48); 2025-26 15/15 (140; 43) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 272 (65) | X 34%, H 21%, tie 44% of 272 | 103 (48 / 30) | 0.0535 | 2020-21 24/18 (128; 55); 2021-22 24/12 (144; 48) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 104 (28) | H 51%, N 49%, tie 0% of 104 | 56 (27 / 24) | 0.78 | 2022-23 8/7 (37; 17); 2023-24 6/8 (28; 14); 2024-25 7/3 (20; 12); 2025-26 6/6 (19; 13) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 42 (12) | H 55%, N 45%, tie 0% of 42 | 27 (15 / 10) | 0.424 | 2020-21 8/4 (18; 14); 2021-22 7/6 (24; 13) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 104 (28) | X 63%, N 37%, tie 0% of 104 | 56 (36 / 15) | 0.0046 | 2022-23 13/2 (37; 17); 2023-24 7/6 (28; 14); 2024-25 7/3 (20; 12); 2025-26 9/4 (19; 13) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 42 (12) | X 64%, N 36%, tie 0% of 42 | 27 (17 / 7) | 0.0639 | 2020-21 9/3 (18; 14); 2021-22 8/4 (24; 13) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 104 (28) | X 56%, H 44%, tie 0% of 104 | 56 (27 / 23) | 0.672 | 2022-23 8/7 (37; 17); 2023-24 8/5 (28; 14); 2024-25 5/5 (20; 12); 2025-26 6/6 (19; 13) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 42 (12) | X 57%, H 43%, tie 0% of 42 | 27 (13 / 12) | 1 | 2020-21 5/7 (18; 14); 2021-22 8/5 (24; 13) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 39 (9) | H 21%, N 79%, tie 0% of 39 | 29 (4 / 23) | 0.000311 | 2022-23 2/8 (17; 12); 2023-24 0/6 (7; 6) x; 2024-25 1/3 (7; 4) x; 2025-26 1/6 (8; 7) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 19 thin (4) | H 42%, N 58%, tie 0% of 19 | 13 (5 / 7) | 0.774 | 2020-21 3/4 (7; 7); 2021-22 2/3 (12; 6) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 39 (9) | X 46%, N 54%, tie 0% of 39 | 29 (12 / 16) | 0.572 | 2022-23 8/3 (17; 12); 2023-24 1/5 (7; 6) x; 2024-25 1/3 (7; 4) x; 2025-26 2/5 (8; 7) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 19 thin (4) | X 58%, N 42%, tie 0% of 19 | 13 (8 / 4) | 0.388 | 2020-21 5/2 (7; 7); 2021-22 3/2 (12; 6) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 39 (9) | X 87%, H 13%, tie 0% of 39 | 29 (25 / 2) | 5.65e-06 | 2022-23 10/0 (17; 12); 2023-24 6/0 (7; 6) x; 2024-25 3/1 (7; 4) x; 2025-26 6/1 (8; 7) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 19 thin (4) | X 79%, H 21%, tie 0% of 19 | 13 (10 / 2) | 0.0386 | 2020-21 5/2 (7; 7); 2021-22 5/0 (12; 6) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 570 | 1.7 | H 1.3, -0.4, 0.0, +0.84; N 0.9, -0.8, 0.0, +0.82; X 1.1, -0.6, 0.1, +0.84 |
| all days | rule's cell | 2020-21 and 2021-22 | 272 | 1.8 | H 1.3, -0.5, 0.0, +0.81; N 1.0, -0.8, 0.0, +0.82; X 1.2, -0.6, 0.1, +0.82 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 104 | 6.0 | H 5.9, -0.1, 2.4, +0.32; N 4.0, -2.0, 2.4, +0.38; X 4.9, -1.0, 2.0, +0.40 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 42 | 7.3 | H 6.8, -0.5, 2.7, +0.42; N 4.9, -2.3, 2.0, +0.65; X 5.8, -1.4, 2.6, +0.54 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 39 | 7.2 | H 9.4, +2.2, 4.4, +0.46; N 5.6, -1.6, 1.7, +0.68; X 7.5, +0.3, 2.0, +0.62 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 19 | 8.9 | H 10.7, +1.7, 3.0, +0.44; N 6.9, -2.0, 1.6, +0.65; X 8.8, -0.2, 1.6, +0.63 |

#### W2-all: Winter Park

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 603 (145) | H 33%, N 27%, tie 41% of 603 | 212 (71 / 61) | 0.434 | 2022-23 24/14 (150; 60); 2023-24 15/16 (151; 49); 2024-25 15/17 (151; 49); 2025-26 17/14 (151; 54) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 282 (65) | H 36%, N 22%, tie 43% of 282 | 97 (41 / 23) | 0.0328 | 2020-21 24/8 (132; 46); 2021-22 17/15 (150; 51) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 603 (145) | H 30%, N 26%, tie 44% of 603 | 212 (67 / 58) | 0.474 | 2022-23 23/13 (150; 60); 2023-24 14/15 (151; 49); 2024-25 14/17 (151; 49); 2025-26 16/13 (151; 54) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 282 (65) | H 29%, N 26%, tie 44% of 282 | 97 (36 / 29) | 0.457 | 2020-21 20/12 (132; 46); 2021-22 16/17 (150; 51) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 603 (145) | X 34%, N 25%, tie 41% of 603 | 212 (76 / 59) | 0.168 | 2022-23 25/13 (150; 60); 2023-24 16/16 (151; 49); 2024-25 15/17 (151; 49); 2025-26 20/13 (151; 54) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 282 (65) | X 37%, N 20%, tie 43% of 282 | 97 (43 / 21) | 0.00815 | 2020-21 25/7 (132; 46); 2021-22 18/14 (150; 51) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 603 (145) | X 32%, N 25%, tie 44% of 603 | 212 (73 / 55) | 0.133 | 2022-23 25/13 (150; 60); 2023-24 14/15 (151; 49); 2024-25 15/15 (151; 49); 2025-26 19/12 (151; 54) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 282 (65) | X 32%, N 24%, tie 44% of 282 | 97 (41 / 24) | 0.0464 | 2020-21 24/8 (132; 46); 2021-22 17/16 (150; 51) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 603 (145) | X 28%, H 31%, tie 41% of 603 | 212 (64 / 68) | 0.794 | 2022-23 15/24 (150; 60); 2023-24 17/14 (151; 49); 2024-25 18/13 (151; 49); 2025-26 14/17 (151; 54) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 282 (65) | X 26%, H 32%, tie 43% of 282 | 97 (29 / 34) | 0.615 | 2020-21 12/21 (132; 46); 2021-22 17/13 (150; 51) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 603 (145) | X 27%, H 29%, tie 44% of 603 | 212 (63 / 64) | 1 | 2022-23 14/23 (150; 60); 2023-24 18/13 (151; 49); 2024-25 17/14 (151; 49); 2025-26 14/14 (151; 54) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 282 (65) | X 28%, H 28%, tie 44% of 282 | 97 (32 / 32) | 1 | 2020-21 13/18 (132; 46); 2021-22 19/14 (150; 51) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 89 (18) | H 54%, N 46%, tie 0% of 89 | 60 (26 / 20) | 0.461 | 2022-23 9/4 (19; 16); 2023-24 7/3 (25; 16); 2024-25 2/9 (25; 14); 2025-26 8/4 (20; 14) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 43 (14) | H 63%, N 37%, tie 0% of 43 | 26 (15 / 8) | 0.21 | 2020-21 7/4 (21; 11); 2021-22 8/4 (22; 15) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 78 (17) | H 50%, N 50%, tie 0% of 78 | 55 (24 / 25) | 1 | 2022-23 7/6 (16; 14); 2023-24 8/6 (23; 16); 2024-25 2/9 (22; 13); 2025-26 7/4 (17; 12) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 34 (11) | H 44%, N 56%, tie 0% of 34 | 24 (9 / 12) | 0.664 | 2020-21 4/5 (17; 11); 2021-22 5/7 (17; 13) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 89 (18) | X 58%, N 42%, tie 0% of 89 | 60 (29 / 19) | 0.193 | 2022-23 9/4 (19; 16); 2023-24 8/3 (25; 16); 2024-25 2/9 (25; 14); 2025-26 10/3 (20; 14) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 43 (14) | X 70%, N 30%, tie 0% of 43 | 26 (17 / 6) | 0.0347 | 2020-21 8/3 (21; 11); 2021-22 9/3 (22; 15) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 78 (17) | X 55%, N 45%, tie 0% of 78 | 55 (28 / 23) | 0.576 | 2022-23 7/6 (16; 14); 2023-24 8/6 (23; 16); 2024-25 4/8 (22; 13); 2025-26 9/3 (17; 12) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 34 (11) | X 56%, N 44%, tie 0% of 34 | 24 (12 / 9) | 0.664 | 2020-21 6/3 (17; 11); 2021-22 6/6 (17; 13) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 89 (18) | X 53%, H 47%, tie 0% of 89 | 60 (24 / 23) | 1 | 2022-23 6/9 (19; 16); 2023-24 4/5 (25; 16); 2024-25 10/1 (25; 14); 2025-26 4/8 (20; 14) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 43 (14) | X 56%, H 44%, tie 0% of 43 | 26 (13 / 10) | 0.678 | 2020-21 5/5 (21; 11); 2021-22 8/5 (22; 15) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 78 (17) | X 54%, H 46%, tie 0% of 78 | 55 (28 / 22) | 0.48 | 2022-23 6/7 (16; 14); 2023-24 8/6 (23; 16); 2024-25 10/2 (22; 13); 2025-26 4/7 (17; 12) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 34 (11) | X 62%, H 38%, tie 0% of 34 | 24 (14 / 7) | 0.189 | 2020-21 5/4 (17; 11); 2021-22 9/3 (17; 13) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 25 (7) | H 60%, N 40%, tie 0% of 25 | 20 (11 / 6) | 0.332 | 2022-23 2/1 (3; 3) x; 2023-24 5/0 (9; 7) x; 2024-25 2/3 (9; 6) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 12 thin (3) | H 58%, N 42%, tie 0% of 12 | 11 (6 / 4) | 0.754 | 2020-21 2/2 (6; 5); 2021-22 4/2 (6; 6) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 20 (5) | H 50%, N 50%, tie 0% of 20 | 18 (9 / 9) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 4/3 (8; 7) x; 2024-25 3/3 (7; 6) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (3) | H 44%, N 56%, tie 0% of 9 | 9 (4 / 5) | 1 | 2020-21 2/2 (4; 4); 2021-22 2/3 (5; 5) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 25 (7) | X 68%, N 32%, tie 0% of 25 | 20 (13 / 5) | 0.0963 | 2022-23 2/1 (3; 3) x; 2023-24 6/0 (9; 7) x; 2024-25 2/3 (9; 6) x; 2025-26 3/1 (4; 4) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 12 thin (3) | X 75%, N 25%, tie 0% of 12 | 11 (8 / 2) | 0.109 | 2020-21 3/1 (6; 5); 2021-22 5/1 (6; 6) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 20 (5) | X 55%, N 45%, tie 0% of 20 | 18 (10 / 8) | 0.815 | 2022-23 0/1 (1; 1) x; 2023-24 4/3 (8; 7) x; 2024-25 3/3 (7; 6) x; 2025-26 3/1 (4; 4) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (3) | X 67%, N 33%, tie 0% of 9 | 9 (6 / 3) | 0.508 | 2020-21 3/1 (4; 4); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 25 (7) | X 40%, H 60%, tie 0% of 25 | 20 (6 / 11) | 0.332 | 2022-23 1/2 (3; 3) x; 2023-24 0/5 (9; 7) x; 2024-25 3/2 (9; 6) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 12 thin (3) | X 67%, H 33%, tie 0% of 12 | 11 (7 / 3) | 0.344 | 2020-21 2/2 (6; 5); 2021-22 5/1 (6; 6) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 20 (5) | X 55%, H 45%, tie 0% of 20 | 18 (10 / 8) | 0.815 | 2022-23 1/0 (1; 1) x; 2023-24 3/4 (8; 7) x; 2024-25 4/2 (7; 6) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (3) | X 67%, H 33%, tie 0% of 9 | 9 (6 / 3) | 0.508 | 2020-21 2/2 (4; 4); 2021-22 4/1 (5; 5) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 603 | 1.8 | H 0.9, -0.9, 0.1, +0.82; N 1.0, -0.9, 0.2, +0.75; X 1.0, -0.9, 0.2, +0.82 |
| all days | rule's cell | 2020-21 and 2021-22 | 282 | 1.6 | H 0.9, -0.7, 0.0, +0.79; N 0.9, -0.7, 0.2, +0.66; X 0.9, -0.7, 0.1, +0.76 |
| all days | nearest cell | 2022-23 to 2025-26 | 603 | 1.8 | H 0.7, -1.1, 0.0, +0.81; N 1.0, -0.9, 0.2, +0.75; X 0.8, -1.0, 0.2, +0.81 |
| all days | nearest cell | 2020-21 and 2021-22 | 282 | 1.6 | H 0.7, -0.9, 0.0, +0.79; N 0.9, -0.7, 0.2, +0.66; X 0.8, -0.8, 0.1, +0.75 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 89 | 6.4 | H 4.4, -2.1, 2.2, +0.45; N 4.4, -2.0, 2.8, +0.26; X 4.4, -2.0, 2.3, +0.43 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 43 | 5.2 | H 4.3, -0.8, 2.4, +0.25; N 3.8, -1.4, 2.4, +0.00; X 4.0, -1.1, 1.4, +0.20 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 78 | 6.8 | H 3.6, -3.2, 2.7, +0.39; N 4.8, -2.0, 2.9, +0.18; X 4.2, -2.6, 2.3, +0.32 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 34 | 4.9 | H 3.5, -1.4, 1.6, +0.28; N 4.2, -0.6, 2.0, +0.18; X 3.9, -1.0, 1.6, +0.37 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 25 | 9.0 | H 6.4, -2.5, 3.4, +0.55; N 7.0, -2.0, 4.3, -0.16; X 6.7, -2.3, 3.1, +0.34 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 12 | 6.2 | H 6.7, +0.4, 1.4, +0.14; N 6.0, -0.3, 2.6, +0.22; X 6.3, +0.1, 1.0, +0.22 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 20 | 8.3 | H 5.2, -3.2, 3.3, +0.57; N 7.8, -0.6, 4.2, +0.06; X 6.5, -1.9, 2.8, +0.48 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 9 | 6.3 | H 5.3, -1.0, 2.9, -0.05; N 6.7, +0.4, 2.8, +0.33; X 6.0, -0.3, 2.4, +0.21 |

### W3, overnight (00Z to the report; N 18 h older than H): quiet days (a description, never a reading)

#### W3: Alta-Collins (stake) snow

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 417 (417) | H 20%, N 13%, tie 67% of 417 | 165 (69 / 43) | 0.0178 | 2022-23 18/12 (88; 44); 2023-24 12/14 (101; 40); 2024-25 21/8 (105; 44); 2025-26 18/9 (123; 37) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 208 (208) | H 16%, N 14%, tie 70% of 208 | 86 (29 / 26) | 0.788 | 2020-21 16/17 (96; 47); 2021-22 13/9 (112; 39) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 417 (417) | H 20%, N 13%, tie 67% of 417 | 165 (66 / 42) | 0.0264 | 2022-23 17/12 (88; 44); 2023-24 11/13 (101; 40); 2024-25 20/8 (105; 44); 2025-26 18/9 (123; 37) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 208 (208) | H 16%, N 13%, tie 71% of 208 | 85 (30 / 24) | 0.497 | 2020-21 17/16 (96; 47); 2021-22 13/8 (112; 38) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 417 (417) | X 22%, N 12%, tie 67% of 417 | 165 (74 / 38) | 0.000861 | 2022-23 18/12 (88; 44); 2023-24 13/13 (101; 40); 2024-25 23/6 (105; 44); 2025-26 20/7 (123; 37) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 208 (208) | X 18%, N 12%, tie 70% of 208 | 86 (33 / 22) | 0.177 | 2020-21 19/14 (96; 47); 2021-22 14/8 (112; 39) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 417 (417) | X 22%, N 12%, tie 67% of 417 | 165 (72 / 36) | 0.000684 | 2022-23 17/12 (88; 44); 2023-24 13/11 (101; 40); 2024-25 22/6 (105; 44); 2025-26 20/7 (123; 37) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 208 (208) | X 18%, N 11%, tie 71% of 208 | 85 (34 / 20) | 0.0759 | 2020-21 20/13 (96; 47); 2021-22 14/7 (112; 38) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 417 (417) | X 14%, H 19%, tie 67% of 417 | 165 (48 / 66) | 0.111 | 2022-23 14/17 (88; 44); 2023-24 14/12 (101; 40); 2024-25 9/20 (105; 44); 2025-26 11/17 (123; 37) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 208 (208) | X 15%, H 15%, tie 70% of 208 | 86 (28 / 27) | 1 | 2020-21 18/15 (96; 47); 2021-22 10/12 (112; 39) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 417 (417) | X 15%, H 18%, tie 67% of 417 | 165 (50 / 60) | 0.391 | 2022-23 14/16 (88; 44); 2023-24 14/10 (101; 40); 2024-25 9/19 (105; 44); 2025-26 13/15 (123; 37) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 208 (208) | X 14%, H 15%, tie 71% of 208 | 85 (26 / 28) | 0.892 | 2020-21 17/16 (96; 47); 2021-22 9/12 (112; 38) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 34 (34) | H 74%, N 26%, tie 0% of 34 | 34 (25 / 9) | 0.00904 | 2022-23 4/2 (6; 6) x; 2023-24 3/3 (6; 6) x; 2024-25 11/1 (12; 12); 2025-26 7/3 (10; 10) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (14) | H 43%, N 57%, tie 0% of 14 | 14 (6 / 8) | 0.791 | 2020-21 1/6 (7; 7); 2021-22 5/2 (7; 7) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 34 (34) | H 74%, N 26%, tie 0% of 34 | 34 (25 / 9) | 0.00904 | 2022-23 4/2 (6; 6) x; 2023-24 3/3 (6; 6) x; 2024-25 11/1 (12; 12); 2025-26 7/3 (10; 10) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 14 thin (14) | H 43%, N 57%, tie 0% of 14 | 14 (6 / 8) | 0.791 | 2020-21 1/6 (7; 7); 2021-22 5/2 (7; 7) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 34 (34) | X 85%, N 15%, tie 0% of 34 | 34 (29 / 5) | 3.86e-05 | 2022-23 4/2 (6; 6) x; 2023-24 4/2 (6; 6) x; 2024-25 12/0 (12; 12); 2025-26 9/1 (10; 10) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (14) | X 50%, N 50%, tie 0% of 14 | 14 (7 / 7) | 1 | 2020-21 2/5 (7; 7); 2021-22 5/2 (7; 7) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 34 (34) | X 85%, N 15%, tie 0% of 34 | 34 (29 / 5) | 3.86e-05 | 2022-23 4/2 (6; 6) x; 2023-24 4/2 (6; 6) x; 2024-25 12/0 (12; 12); 2025-26 9/1 (10; 10) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 14 thin (14) | X 50%, N 50%, tie 0% of 14 | 14 (7 / 7) | 1 | 2020-21 2/5 (7; 7); 2021-22 5/2 (7; 7) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 34 (34) | X 35%, H 65%, tie 0% of 34 | 34 (12 / 22) | 0.121 | 2022-23 3/3 (6; 6) x; 2023-24 3/3 (6; 6) x; 2024-25 2/10 (12; 12); 2025-26 4/6 (10; 10) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 14 thin (14) | X 57%, H 43%, tie 0% of 14 | 14 (8 / 6) | 0.791 | 2020-21 6/1 (7; 7); 2021-22 2/5 (7; 7) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 34 (34) | X 44%, H 56%, tie 0% of 34 | 34 (15 / 19) | 0.608 | 2022-23 3/3 (6; 6) x; 2023-24 4/2 (6; 6) x; 2024-25 2/10 (12; 12); 2025-26 6/4 (10; 10) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 14 thin (14) | X 57%, H 43%, tie 0% of 14 | 14 (8 / 6) | 0.791 | 2020-21 6/1 (7; 7); 2021-22 2/5 (7; 7) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 18 thin (18) | H 72%, N 28%, tie 0% of 18 | 18 (13 / 5) | 0.0963 | 2022-23 3/1 (4; 4) x; 2023-24 0/2 (2; 2) x; 2024-25 6/1 (7; 7) x; 2025-26 4/1 (5; 5) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 6 thin (6) | H 50%, N 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 0/1 (1; 1); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 18 thin (18) | H 72%, N 28%, tie 0% of 18 | 18 (13 / 5) | 0.0963 | 2022-23 3/1 (4; 4) x; 2023-24 0/2 (2; 2) x; 2024-25 6/1 (7; 7) x; 2025-26 4/1 (5; 5) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (6) | H 50%, N 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 0/1 (1; 1); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 18 thin (18) | X 89%, N 11%, tie 0% of 18 | 18 (16 / 2) | 0.00131 | 2022-23 3/1 (4; 4) x; 2023-24 1/1 (2; 2) x; 2024-25 7/0 (7; 7) x; 2025-26 5/0 (5; 5) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 6 thin (6) | X 50%, N 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 0/1 (1; 1); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 18 thin (18) | X 89%, N 11%, tie 0% of 18 | 18 (16 / 2) | 0.00131 | 2022-23 3/1 (4; 4) x; 2023-24 1/1 (2; 2) x; 2024-25 7/0 (7; 7) x; 2025-26 5/0 (5; 5) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (6) | X 50%, N 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 0/1 (1; 1); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 18 thin (18) | X 44%, H 56%, tie 0% of 18 | 18 (8 / 10) | 0.815 | 2022-23 2/2 (4; 4) x; 2023-24 2/0 (2; 2) x; 2024-25 2/5 (7; 7) x; 2025-26 2/3 (5; 5) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 6 thin (6) | X 50%, H 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 1/0 (1; 1); 2021-22 2/3 (5; 5) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 18 thin (18) | X 50%, H 50%, tie 0% of 18 | 18 (9 / 9) | 1 | 2022-23 2/2 (4; 4) x; 2023-24 2/0 (2; 2) x; 2024-25 2/5 (7; 7) x; 2025-26 3/2 (5; 5) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (6) | X 50%, H 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 1/0 (1; 1); 2021-22 2/3 (5; 5) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 417 | 0.8 | H 0.4, -0.4, 0.0, +0.74; N 0.7, -0.0, 0.0, +0.64; X 0.6, -0.2, 0.0, +0.67 |
| all days | rule's cell | 2020-21 and 2021-22 | 208 | 0.7 | H 0.3, -0.4, 0.0, +0.65; N 0.6, -0.0, 0.0, +0.59; X 0.5, -0.2, 0.0, +0.62 |
| all days | nearest cell | 2022-23 to 2025-26 | 417 | 0.8 | H 0.4, -0.4, 0.0, +0.75; N 0.7, -0.0, 0.0, +0.64; X 0.6, -0.2, 0.0, +0.68 |
| all days | nearest cell | 2020-21 and 2021-22 | 208 | 0.7 | H 0.3, -0.4, 0.0, +0.64; N 0.6, -0.0, 0.0, +0.59; X 0.5, -0.2, 0.0, +0.62 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 34 | 4.8 | H 3.8, -1.1, 1.0, +0.82; N 7.3, +2.5, 3.4, +0.40; X 5.5, +0.7, 1.8, +0.63 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 14 | 5.0 | H 3.4, -1.6, 2.2, +0.39; N 6.6, +1.7, 2.7, -0.01; X 5.0, +0.0, 3.0, +0.16 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 34 | 4.8 | H 3.5, -1.3, 1.2, +0.83; N 7.3, +2.5, 3.4, +0.40; X 5.4, +0.6, 1.8, +0.66 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 14 | 5.0 | H 3.2, -1.8, 2.1, +0.38; N 6.6, +1.7, 2.7, -0.01; X 4.9, -0.1, 2.8, +0.15 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 18 | 6.0 | H 4.6, -1.4, 1.5, +0.64; N 9.8, +3.8, 4.0, -0.09; X 7.2, +1.2, 2.3, +0.34 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 6 | 6.1 | H 4.9, -1.2, 3.7, +0.84; N 9.1, +3.1, 5.7, +0.12; X 7.0, +0.9, 4.3, +0.78 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 18 | 6.0 | H 4.3, -1.7, 1.8, +0.70; N 9.8, +3.8, 4.0, -0.09; X 7.0, +1.1, 2.1, +0.42 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 6 | 6.1 | H 4.8, -1.3, 3.2, +0.84; N 9.1, +3.1, 5.7, +0.12; X 7.0, +0.9, 4.1, +0.78 |

#### W3: Jackson Hole

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 344 (90) | H 17%, N 23%, tie 60% of 344 | 172 (49 / 66) | 0.135 | 2022-23 11/18 (68; 40); 2023-24 17/15 (95; 49); 2024-25 14/15 (86; 44); 2025-26 7/18 (95; 39) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 176 (42) | H 21%, N 15%, tie 64% of 176 | 76 (24 / 18) | 0.441 | 2020-21 12/11 (84; 42); 2021-22 12/7 (92; 34) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 344 (90) | H 17%, N 20%, tie 62% of 344 | 172 (50 / 60) | 0.391 | 2022-23 10/16 (68; 40); 2023-24 18/12 (95; 49); 2024-25 14/15 (86; 44); 2025-26 8/17 (95; 39) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 176 (42) | H 19%, N 15%, tie 65% of 176 | 76 (23 / 20) | 0.761 | 2020-21 11/13 (84; 42); 2021-22 12/7 (92; 34) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 344 (90) | X 19%, N 21%, tie 60% of 344 | 172 (56 / 59) | 0.852 | 2022-23 12/17 (68; 40); 2023-24 19/13 (95; 49); 2024-25 16/13 (86; 44); 2025-26 9/16 (95; 39) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 176 (42) | X 21%, N 15%, tie 64% of 176 | 76 (24 / 18) | 0.441 | 2020-21 12/11 (84; 42); 2021-22 12/7 (92; 34) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 344 (90) | X 19%, N 19%, tie 62% of 344 | 172 (55 / 55) | 1 | 2022-23 11/15 (68; 40); 2023-24 18/12 (95; 49); 2024-25 16/13 (86; 44); 2025-26 10/15 (95; 39) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 176 (42) | X 20%, N 15%, tie 65% of 176 | 76 (24 / 19) | 0.542 | 2020-21 12/12 (84; 42); 2021-22 12/7 (92; 34) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 344 (90) | X 24%, H 17%, tie 60% of 344 | 172 (69 / 46) | 0.0398 | 2022-23 18/11 (68; 40); 2023-24 16/16 (95; 49); 2024-25 16/13 (86; 44); 2025-26 19/6 (95; 39) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 176 (42) | X 16%, H 20%, tie 64% of 176 | 76 (20 / 22) | 0.878 | 2020-21 13/10 (84; 42); 2021-22 7/12 (92; 34) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 344 (90) | X 22%, H 16%, tie 62% of 344 | 172 (64 / 46) | 0.105 | 2022-23 16/10 (68; 40); 2023-24 14/16 (95; 49); 2024-25 16/13 (86; 44); 2025-26 18/7 (95; 39) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 176 (42) | X 15%, H 19%, tie 65% of 176 | 76 (20 / 23) | 0.761 | 2020-21 13/11 (84; 42); 2021-22 7/12 (92; 34) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 15 thin (2) | H 60%, N 40%, tie 0% of 15 | 15 (9 / 6) | 0.607 | 2022-23 1/1 (2; 2) x; 2023-24 3/1 (4; 4) x; 2024-25 5/2 (7; 7) x; 2025-26 0/2 (2; 2) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (1) | H 44%, N 56%, tie 0% of 9 | 9 (4 / 5) | 1 | 2020-21 3/2 (5; 5); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 14 thin (1) | H 64%, N 36%, tie 0% of 14 | 14 (9 / 5) | 0.424 | 2022-23 1/1 (2; 2) x; 2023-24 3/1 (4; 4) x; 2024-25 5/1 (6; 6) x; 2025-26 0/2 (2; 2) x | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (1) | H 22%, N 78%, tie 0% of 9 | 9 (2 / 7) | 0.18 | 2020-21 1/4 (5; 5); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 15 thin (2) | X 73%, N 27%, tie 0% of 15 | 15 (11 / 4) | 0.118 | 2022-23 2/0 (2; 2) x; 2023-24 3/1 (4; 4) x; 2024-25 6/1 (7; 7) x; 2025-26 0/2 (2; 2) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (1) | X 44%, N 56%, tie 0% of 9 | 9 (4 / 5) | 1 | 2020-21 3/2 (5; 5); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 14 thin (1) | X 71%, N 29%, tie 0% of 14 | 14 (10 / 4) | 0.18 | 2022-23 2/0 (2; 2) x; 2023-24 3/1 (4; 4) x; 2024-25 5/1 (6; 6) x; 2025-26 0/2 (2; 2) x | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (1) | X 33%, N 67%, tie 0% of 9 | 9 (3 / 6) | 0.508 | 2020-21 2/3 (5; 5); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 15 thin (2) | X 53%, H 47%, tie 0% of 15 | 15 (8 / 7) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 2/2 (4; 4) x; 2024-25 3/4 (7; 7) x; 2025-26 2/0 (2; 2) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (1) | X 78%, H 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 4/1 (5; 5); 2021-22 3/1 (4; 4) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 14 thin (1) | X 43%, H 57%, tie 0% of 14 | 14 (6 / 8) | 0.791 | 2022-23 1/1 (2; 2) x; 2023-24 1/3 (4; 4) x; 2024-25 2/4 (6; 6) x; 2025-26 2/0 (2; 2) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (1) | X 78%, H 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 4/1 (5; 5); 2021-22 3/1 (4; 4) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 4 thin (0) | H 75%, N 25%, tie 0% of 4 | 4 (3 / 1) | 0.625 | 2022-23 1/0 (1; 1) x; 2023-24 1/0 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 2 thin (1) | H 50%, N 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/1 (2; 2) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 3 thin (0) | H 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 2 thin (1) | H 50%, N 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/1 (2; 2) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 4 thin (0) | X 75%, N 25%, tie 0% of 4 | 4 (3 / 1) | 0.625 | 2022-23 1/0 (1; 1) x; 2023-24 1/0 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 2 thin (1) | X 50%, N 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/1 (2; 2) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 3 thin (0) | X 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 2 thin (1) | X 50%, N 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/1 (2; 2) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 4 thin (0) | X 25%, H 75%, tie 0% of 4 | 4 (1 / 3) | 0.625 | 2022-23 0/1 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 2 thin (1) | X 50%, H 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/1 (2; 2) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 3 thin (0) | X 33%, H 67%, tie 0% of 3 | 3 (1 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 2 thin (1) | X 50%, H 50%, tie 0% of 2 | 2 (1 / 1) | 1 | 2020-21 0/0 (0; 0); 2021-22 1/1 (2; 2) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 344 | 0.8 | H 0.3, -0.5, 0.0, +0.72; N 0.4, -0.4, 0.0, +0.69; X 0.4, -0.5, 0.0, +0.74 |
| all days | rule's cell | 2020-21 and 2021-22 | 176 | 0.6 | H 0.3, -0.3, 0.0, +0.65; N 0.4, -0.3, 0.0, +0.52; X 0.3, -0.3, 0.0, +0.56 |
| all days | nearest cell | 2022-23 to 2025-26 | 344 | 0.8 | H 0.3, -0.5, 0.0, +0.71; N 0.4, -0.4, 0.0, +0.69; X 0.4, -0.5, 0.0, +0.74 |
| all days | nearest cell | 2020-21 and 2021-22 | 176 | 0.6 | H 0.3, -0.4, 0.0, +0.67; N 0.4, -0.3, 0.0, +0.52; X 0.3, -0.3, 0.0, +0.56 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 15 | 6.0 | H 4.9, -1.1, 1.4, +0.68; N 4.3, -1.7, 2.1, +0.57; X 4.6, -1.4, 1.4, +0.73 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 9 | 4.7 | H 3.8, -0.9, 2.7, +0.17; N 3.5, -1.2, 1.8, +0.14; X 3.6, -1.1, 1.4, +0.17 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 14 | 6.3 | H 4.7, -1.5, 1.4, +0.71; N 4.5, -1.8, 2.1, +0.48; X 4.6, -1.7, 1.5, +0.70 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 9 | 4.7 | H 3.3, -1.4, 3.0, +0.17; N 3.5, -1.2, 1.8, +0.14; X 3.4, -1.3, 1.4, +0.35 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 4 | – | – |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 2 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 3 | – | – |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 2 | – | – |

#### W3: Steamboat

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 387 (100) | H 24%, N 17%, tie 60% of 387 | 188 (74 / 51) | 0.0487 | 2022-23 16/15 (76; 48); 2023-24 20/14 (103; 49); 2024-25 16/10 (99; 42); 2025-26 22/12 (109; 49) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 188 (42) | H 29%, N 12%, tie 59% of 188 | 94 (48 / 19) | 0.000522 | 2020-21 23/10 (85; 46); 2021-22 25/9 (103; 48) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 387 (100) | H 24%, N 15%, tie 61% of 387 | 188 (78 / 48) | 0.0095 | 2022-23 17/13 (76; 48); 2023-24 20/13 (103; 49); 2024-25 17/11 (99; 42); 2025-26 24/11 (109; 49) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 188 (42) | H 31%, N 11%, tie 59% of 188 | 94 (51 / 16) | 2.17e-05 | 2020-21 25/8 (85; 46); 2021-22 26/8 (103; 48) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 387 (100) | X 26%, N 15%, tie 60% of 387 | 188 (81 / 44) | 0.00119 | 2022-23 17/13 (76; 48); 2023-24 21/13 (103; 49); 2024-25 19/8 (99; 42); 2025-26 24/10 (109; 49) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 188 (42) | X 31%, N 10%, tie 59% of 188 | 94 (52 / 15) | 6.46e-06 | 2020-21 25/8 (85; 46); 2021-22 27/7 (103; 48) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 387 (100) | X 26%, N 13%, tie 61% of 387 | 188 (85 / 40) | 7.03e-05 | 2022-23 18/11 (76; 48); 2023-24 21/12 (103; 49); 2024-25 21/7 (99; 42); 2025-26 25/10 (109; 49) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 188 (42) | X 33%, N 9%, tie 59% of 188 | 94 (55 / 12) | 1.03e-07 | 2020-21 26/7 (85; 46); 2021-22 29/5 (103; 48) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 387 (100) | X 18%, H 22%, tie 60% of 387 | 188 (57 / 70) | 0.287 | 2022-23 18/14 (76; 48); 2023-24 14/20 (103; 49); 2024-25 11/16 (99; 42); 2025-26 14/20 (109; 49) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 188 (42) | X 13%, H 28%, tie 59% of 188 | 94 (20 / 46) | 0.00186 | 2020-21 11/21 (85; 46); 2021-22 9/25 (103; 48) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 387 (100) | X 17%, H 22%, tie 61% of 387 | 188 (53 / 73) | 0.0901 | 2022-23 15/15 (76; 48); 2023-24 13/20 (103; 49); 2024-25 11/17 (99; 42); 2025-26 14/21 (109; 49) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 188 (42) | X 13%, H 29%, tie 59% of 188 | 94 (19 / 47) | 0.000756 | 2020-21 10/22 (85; 46); 2021-22 9/25 (103; 48) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 41 (9) | H 61%, N 39%, tie 0% of 41 | 38 (23 / 14) | 0.188 | 2022-23 5/2 (8; 7) x; 2023-24 6/2 (8; 8) x; 2024-25 6/5 (14; 12); 2025-26 6/5 (11; 11) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 24 (4) | H 62%, N 38%, tie 0% of 24 | 23 (14 / 9) | 0.405 | 2020-21 7/5 (13; 12); 2021-22 7/4 (11; 11) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 41 (9) | H 59%, N 41%, tie 0% of 41 | 38 (23 / 15) | 0.256 | 2022-23 5/2 (8; 7) x; 2023-24 6/2 (8; 8) x; 2024-25 6/6 (14; 12); 2025-26 6/5 (11; 11) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 24 (4) | H 71%, N 29%, tie 0% of 24 | 23 (16 / 7) | 0.0931 | 2020-21 8/4 (13; 12); 2021-22 8/3 (11; 11) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 41 (9) | X 71%, N 29%, tie 0% of 41 | 38 (26 / 10) | 0.0113 | 2022-23 5/1 (8; 7) x; 2023-24 6/2 (8; 8) x; 2024-25 8/3 (14; 12); 2025-26 7/4 (11; 11) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 24 (4) | X 71%, N 29%, tie 0% of 24 | 23 (16 / 7) | 0.0931 | 2020-21 8/4 (13; 12); 2021-22 8/3 (11; 11) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 41 (9) | X 73%, N 27%, tie 0% of 41 | 38 (27 / 9) | 0.00393 | 2022-23 5/1 (8; 7) x; 2023-24 6/2 (8; 8) x; 2024-25 9/2 (14; 12); 2025-26 7/4 (11; 11) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 24 (4) | X 79%, N 21%, tie 0% of 24 | 23 (18 / 5) | 0.0106 | 2020-21 9/3 (13; 12); 2021-22 9/2 (11; 11) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 41 (9) | X 46%, H 54%, tie 0% of 41 | 38 (17 / 21) | 0.627 | 2022-23 3/4 (8; 7) x; 2023-24 2/6 (8; 8) x; 2024-25 6/6 (14; 12); 2025-26 6/5 (11; 11) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 24 (4) | X 46%, H 54%, tie 0% of 24 | 23 (10 / 12) | 0.832 | 2020-21 6/5 (13; 12); 2021-22 4/7 (11; 11) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 41 (9) | X 46%, H 54%, tie 0% of 41 | 38 (17 / 21) | 0.627 | 2022-23 2/5 (8; 7) x; 2023-24 2/6 (8; 8) x; 2024-25 6/6 (14; 12); 2025-26 7/4 (11; 11) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 24 (4) | X 42%, H 58%, tie 0% of 24 | 23 (9 / 13) | 0.523 | 2020-21 5/6 (13; 12); 2021-22 4/7 (11; 11) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 17 thin (3) | H 65%, N 35%, tie 0% of 17 | 16 (10 / 6) | 0.454 | 2022-23 1/1 (2; 2) x; 2023-24 3/2 (5; 5) x; 2024-25 4/1 (6; 5) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 78%, N 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 4/0 (4; 4); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 17 thin (3) | H 65%, N 35%, tie 0% of 17 | 16 (10 / 6) | 0.454 | 2022-23 1/1 (2; 2) x; 2023-24 3/2 (5; 5) x; 2024-25 3/1 (5; 4) x; 2025-26 3/2 (5; 5) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 78%, N 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 4/0 (4; 4); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 17 thin (3) | X 65%, N 35%, tie 0% of 17 | 16 (10 / 6) | 0.454 | 2022-23 1/1 (2; 2) x; 2023-24 3/2 (5; 5) x; 2024-25 4/1 (6; 5) x; 2025-26 2/2 (4; 4) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 89%, N 11%, tie 0% of 9 | 9 (8 / 1) | 0.0391 | 2020-21 4/0 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 17 thin (3) | X 65%, N 35%, tie 0% of 17 | 16 (10 / 6) | 0.454 | 2022-23 1/1 (2; 2) x; 2023-24 3/2 (5; 5) x; 2024-25 3/1 (5; 4) x; 2025-26 3/2 (5; 5) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 89%, N 11%, tie 0% of 9 | 9 (8 / 1) | 0.0391 | 2020-21 4/0 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 17 thin (3) | X 47%, H 53%, tie 0% of 17 | 16 (8 / 8) | 1 | 2022-23 2/0 (2; 2) x; 2023-24 2/3 (5; 5) x; 2024-25 1/4 (6; 5) x; 2025-26 3/1 (4; 4) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 44%, H 56%, tie 0% of 9 | 9 (4 / 5) | 1 | 2020-21 2/2 (4; 4); 2021-22 2/3 (5; 5) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 17 thin (3) | X 47%, H 53%, tie 0% of 17 | 16 (8 / 8) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 2/3 (5; 5) x; 2024-25 1/3 (5; 4) x; 2025-26 4/1 (5; 5) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 56%, H 44%, tie 0% of 9 | 9 (5 / 4) | 1 | 2020-21 2/2 (4; 4); 2021-22 3/2 (5; 5) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 387 | 0.7 | H 0.5, -0.2, 0.0, +0.69; N 0.8, +0.0, 0.0, +0.63; X 0.7, -0.1, 0.0, +0.65 |
| all days | rule's cell | 2020-21 and 2021-22 | 188 | 0.5 | H 0.4, -0.2, 0.0, +0.74; N 0.9, +0.4, 0.0, +0.61; X 0.7, +0.1, 0.0, +0.66 |
| all days | nearest cell | 2022-23 to 2025-26 | 387 | 0.7 | H 0.5, -0.3, 0.0, +0.69; N 0.8, +0.0, 0.0, +0.63; X 0.6, -0.1, 0.0, +0.66 |
| all days | nearest cell | 2020-21 and 2021-22 | 188 | 0.5 | H 0.3, -0.2, 0.0, +0.76; N 0.9, +0.4, 0.0, +0.61; X 0.6, +0.1, 0.0, +0.66 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 41 | 4.0 | H 4.3, +0.3, 1.6, +0.54; N 5.3, +1.2, 1.8, +0.28; X 4.8, +0.8, 1.4, +0.53 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 24 | 2.8 | H 2.6, -0.2, 1.4, +0.52; N 5.3, +2.4, 2.3, +0.37; X 3.9, +1.1, 1.8, +0.57 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 41 | 4.0 | H 4.0, -0.1, 1.6, +0.54; N 5.3, +1.2, 1.8, +0.28; X 4.6, +0.6, 1.6, +0.50 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 24 | 2.8 | H 2.2, -0.6, 1.5, +0.55; N 5.3, +2.4, 2.3, +0.37; X 3.7, +0.9, 1.6, +0.59 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 17 | 6.0 | H 6.8, +0.8, 1.6, +0.71; N 7.3, +1.3, 3.1, +0.46; X 7.0, +1.0, 2.0, +0.59 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 9 | 4.2 | H 3.3, -0.9, 1.0, +0.46; N 7.3, +3.0, 2.6, -0.20; X 5.3, +1.1, 1.6, +0.44 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 17 | 5.5 | H 6.5, +0.9, 1.7, +0.66; N 7.2, +1.7, 2.4, +0.64; X 6.8, +1.3, 2.2, +0.69 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 9 | 4.2 | H 2.8, -1.4, 1.0, +0.64; N 7.3, +3.0, 2.6, -0.20; X 5.0, +0.8, 1.0, +0.51 |

#### W3: Arapahoe Basin

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 384 (92) | H 25%, N 18%, tie 57% of 384 | 208 (75 / 52) | 0.0505 | 2022-23 15/13 (82; 52); 2023-24 19/14 (83; 51); 2024-25 17/13 (104; 50); 2025-26 24/12 (115; 55) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 196 (43) | H 25%, N 16%, tie 59% of 196 | 99 (39 / 22) | 0.0396 | 2020-21 18/8 (85; 48); 2021-22 21/14 (111; 51) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 384 (92) | H 24%, N 17%, tie 59% of 384 | 208 (73 / 48) | 0.0287 | 2022-23 17/10 (82; 52); 2023-24 17/12 (83; 51); 2024-25 16/15 (104; 50); 2025-26 23/11 (115; 55) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 196 (43) | H 25%, N 15%, tie 60% of 196 | 99 (39 / 21) | 0.0273 | 2020-21 18/8 (85; 48); 2021-22 21/13 (111; 51) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 384 (92) | X 26%, N 17%, tie 57% of 384 | 208 (80 / 48) | 0.00593 | 2022-23 17/12 (82; 52); 2023-24 20/13 (83; 51); 2024-25 17/13 (104; 50); 2025-26 26/10 (115; 55) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 196 (43) | X 26%, N 15%, tie 59% of 196 | 99 (40 / 21) | 0.0204 | 2020-21 19/7 (85; 48); 2021-22 21/14 (111; 51) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 384 (92) | X 24%, N 17%, tie 59% of 384 | 208 (75 / 47) | 0.0142 | 2022-23 17/10 (82; 52); 2023-24 17/12 (83; 51); 2024-25 16/15 (104; 50); 2025-26 25/10 (115; 55) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 196 (43) | X 27%, N 13%, tie 60% of 196 | 99 (41 / 19) | 0.00622 | 2020-21 20/6 (85; 48); 2021-22 21/13 (111; 51) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 384 (92) | X 20%, H 23%, tie 57% of 384 | 208 (58 / 69) | 0.375 | 2022-23 14/14 (82; 52); 2023-24 16/17 (83; 51); 2024-25 14/16 (104; 50); 2025-26 14/22 (115; 55) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 196 (43) | X 20%, H 20%, tie 59% of 196 | 99 (30 / 31) | 1 | 2020-21 11/16 (85; 48); 2021-22 19/15 (111; 51) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 384 (92) | X 20%, H 21%, tie 59% of 384 | 208 (56 / 64) | 0.523 | 2022-23 12/14 (82; 52); 2023-24 15/14 (83; 51); 2024-25 17/14 (104; 50); 2025-26 12/22 (115; 55) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 196 (43) | X 18%, H 21%, tie 60% of 196 | 99 (27 / 32) | 0.603 | 2020-21 10/16 (85; 48); 2021-22 17/16 (111; 51) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 18 thin (4) | H 61%, N 39%, tie 0% of 18 | 17 (10 / 7) | 0.629 | 2022-23 1/3 (5; 4) x; 2023-24 1/2 (3; 3) x; 2024-25 4/1 (5; 5) x; 2025-26 4/1 (5; 5) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 10 thin (6) | H 40%, N 60%, tie 0% of 10 | 10 (4 / 6) | 0.754 | 2020-21 3/2 (5; 5); 2021-22 1/4 (5; 5) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 15 thin (3) | H 67%, N 33%, tie 0% of 15 | 14 (9 / 5) | 0.424 | 2022-23 1/2 (4; 3) x; 2023-24 1/1 (2; 2) x; 2024-25 4/1 (5; 5) x; 2025-26 3/1 (4; 4) x | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (6) | H 33%, N 67%, tie 0% of 9 | 9 (3 / 6) | 0.508 | 2020-21 2/2 (4; 4); 2021-22 1/4 (5; 5) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 18 thin (4) | X 67%, N 33%, tie 0% of 18 | 17 (11 / 6) | 0.332 | 2022-23 2/2 (5; 4) x; 2023-24 1/2 (3; 3) x; 2024-25 4/1 (5; 5) x; 2025-26 4/1 (5; 5) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 10 thin (6) | X 40%, N 60%, tie 0% of 10 | 10 (4 / 6) | 0.754 | 2020-21 3/2 (5; 5); 2021-22 1/4 (5; 5) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 15 thin (3) | X 67%, N 33%, tie 0% of 15 | 14 (9 / 5) | 0.424 | 2022-23 1/2 (4; 3) x; 2023-24 1/1 (2; 2) x; 2024-25 4/1 (5; 5) x; 2025-26 3/1 (4; 4) x | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (6) | X 33%, N 67%, tie 0% of 9 | 9 (3 / 6) | 0.508 | 2020-21 2/2 (4; 4); 2021-22 1/4 (5; 5) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 18 thin (4) | X 50%, H 50%, tie 0% of 18 | 17 (9 / 8) | 1 | 2022-23 3/1 (5; 4) x; 2023-24 2/1 (3; 3) x; 2024-25 2/3 (5; 5) x; 2025-26 2/3 (5; 5) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 10 thin (6) | X 90%, H 10%, tie 0% of 10 | 10 (9 / 1) | 0.0215 | 2020-21 4/1 (5; 5); 2021-22 5/0 (5; 5) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 15 thin (3) | X 40%, H 60%, tie 0% of 15 | 14 (6 / 8) | 0.791 | 2022-23 2/1 (4; 3) x; 2023-24 1/1 (2; 2) x; 2024-25 2/3 (5; 5) x; 2025-26 1/3 (4; 4) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (6) | X 89%, H 11%, tie 0% of 9 | 9 (8 / 1) | 0.0391 | 2020-21 3/1 (4; 4); 2021-22 5/0 (5; 5) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 5 thin (0) | H 40%, N 60%, tie 0% of 5 | 5 (2 / 3) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/1 (1; 1) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | H 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/1 (1; 1) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 5 thin (0) | X 40%, N 60%, tie 0% of 5 | 5 (2 / 3) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/1 (1; 1) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | X 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/1 (1; 1) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 5 thin (0) | X 60%, H 40%, tie 0% of 5 | 5 (3 / 2) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 1/0 (1; 1) x; 2024-25 0/1 (1; 1) x; 2025-26 1/0 (1; 1) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | X 50%, H 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 1/0 (1; 1) x; 2024-25 0/1 (1; 1) x; 2025-26 1/0 (1; 1) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 384 | 0.6 | H 0.4, -0.2, 0.0, +0.74; N 0.4, -0.2, 0.0, +0.66; X 0.4, -0.2, 0.0, +0.71 |
| all days | rule's cell | 2020-21 and 2021-22 | 196 | 0.5 | H 0.3, -0.2, 0.0, +0.67; N 0.4, -0.1, 0.0, +0.55; X 0.4, -0.1, 0.0, +0.65 |
| all days | nearest cell | 2022-23 to 2025-26 | 384 | 0.6 | H 0.3, -0.3, 0.0, +0.74; N 0.4, -0.2, 0.0, +0.66; X 0.4, -0.3, 0.0, +0.71 |
| all days | nearest cell | 2020-21 and 2021-22 | 196 | 0.5 | H 0.2, -0.2, 0.0, +0.68; N 0.4, -0.1, 0.0, +0.55; X 0.3, -0.1, 0.0, +0.65 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 18 | 3.6 | H 4.3, +0.8, 1.3, +0.48; N 3.4, -0.2, 1.7, +0.23; X 3.9, +0.3, 1.8, +0.46 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 10 | 3.1 | H 3.2, +0.1, 1.8, -0.14; N 3.4, +0.3, 1.1, +0.40; X 3.3, +0.2, 1.4, +0.12 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 15 | 3.9 | H 3.9, +0.1, 1.2, +0.51; N 3.8, -0.1, 2.6, +0.10; X 3.9, +0.0, 1.8, +0.47 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 9 | 3.0 | H 2.6, -0.4, 2.0, -0.14; N 3.7, +0.7, 0.7, +0.59; X 3.1, +0.1, 1.2, +0.29 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 5 | 5.6 | H 6.7, +1.1, 3.7, +0.30; N 5.5, -0.1, 1.7, -0.10; X 6.1, +0.5, 2.2, +0.30 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 0 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 4 | – | – |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 0 | – | – |

#### W3: Copper Mountain

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 428 (108) | H 21%, N 19%, tie 60% of 428 | 205 (63 / 61) | 0.928 | 2022-23 14/14 (89; 49); 2023-24 22/14 (113; 53); 2024-25 15/15 (109; 49); 2025-26 12/18 (117; 54) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 176 (48) | H 20%, N 18%, tie 62% of 176 | 99 (28 / 27) | 1 | 2020-21 12/12 (75; 46); 2021-22 16/15 (101; 53) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 428 (108) | H 20%, N 18%, tie 61% of 428 | 204 (65 / 61) | 0.789 | 2022-23 14/13 (89; 49); 2023-24 25/13 (113; 52); 2024-25 13/18 (109; 49); 2025-26 13/17 (117; 54) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 176 (48) | H 20%, N 18%, tie 62% of 176 | 99 (28 / 28) | 1 | 2020-21 12/12 (75; 46); 2021-22 16/16 (101; 53) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 428 (108) | X 21%, N 19%, tie 60% of 428 | 205 (64 / 61) | 0.858 | 2022-23 14/14 (89; 49); 2023-24 23/14 (113; 53); 2024-25 15/15 (109; 49); 2025-26 12/18 (117; 54) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 176 (48) | X 21%, N 17%, tie 62% of 176 | 99 (29 / 26) | 0.788 | 2020-21 12/12 (75; 46); 2021-22 17/14 (101; 53) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 428 (108) | X 21%, N 18%, tie 61% of 428 | 204 (65 / 60) | 0.721 | 2022-23 14/13 (89; 49); 2023-24 25/13 (113; 52); 2024-25 13/17 (109; 49); 2025-26 13/17 (117; 54) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 176 (48) | X 20%, N 18%, tie 62% of 176 | 99 (29 / 27) | 0.894 | 2020-21 12/12 (75; 46); 2021-22 17/15 (101; 53) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 428 (108) | X 20%, H 20%, tie 60% of 428 | 205 (66 / 59) | 0.592 | 2022-23 15/13 (89; 49); 2023-24 15/21 (113; 53); 2024-25 17/14 (109; 49); 2025-26 19/11 (117; 54) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 176 (48) | X 19%, H 19%, tie 62% of 176 | 99 (29 / 26) | 0.788 | 2020-21 12/12 (75; 46); 2021-22 17/14 (101; 53) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 428 (108) | X 19%, H 19%, tie 61% of 428 | 204 (66 / 60) | 0.656 | 2022-23 14/13 (89; 49); 2023-24 14/24 (113; 52); 2024-25 20/11 (109; 49); 2025-26 18/12 (117; 54) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 176 (48) | X 19%, H 19%, tie 62% of 176 | 99 (30 / 26) | 0.689 | 2020-21 12/12 (75; 46); 2021-22 18/14 (101; 53) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 19 thin (4) | H 37%, N 63%, tie 0% of 19 | 19 (7 / 12) | 0.359 | 2022-23 2/1 (3; 3) x; 2023-24 1/5 (6; 6) x; 2024-25 2/4 (6; 6) x; 2025-26 2/2 (4; 4) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (7) | H 57%, N 43%, tie 0% of 7 | 6 (3 / 3) | 1 | 2020-21 1/1 (3; 2); 2021-22 2/2 (4; 4) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 18 thin (4) | H 56%, N 44%, tie 0% of 18 | 18 (10 / 8) | 0.815 | 2022-23 3/0 (3; 3) x; 2023-24 2/4 (6; 6) x; 2024-25 2/3 (5; 5) x; 2025-26 3/1 (4; 4) x | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 7 thin (7) | H 57%, N 43%, tie 0% of 7 | 6 (3 / 3) | 1 | 2020-21 1/1 (3; 2); 2021-22 2/2 (4; 4) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 19 thin (4) | X 37%, N 63%, tie 0% of 19 | 19 (7 / 12) | 0.359 | 2022-23 2/1 (3; 3) x; 2023-24 1/5 (6; 6) x; 2024-25 2/4 (6; 6) x; 2025-26 2/2 (4; 4) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (7) | X 57%, N 43%, tie 0% of 7 | 6 (3 / 3) | 1 | 2020-21 1/1 (3; 2); 2021-22 2/2 (4; 4) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 18 thin (4) | X 56%, N 44%, tie 0% of 18 | 18 (10 / 8) | 0.815 | 2022-23 3/0 (3; 3) x; 2023-24 2/4 (6; 6) x; 2024-25 2/3 (5; 5) x; 2025-26 3/1 (4; 4) x | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 7 thin (7) | X 57%, N 43%, tie 0% of 7 | 6 (3 / 3) | 1 | 2020-21 1/1 (3; 2); 2021-22 2/2 (4; 4) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 19 thin (4) | X 74%, H 26%, tie 0% of 19 | 19 (14 / 5) | 0.0636 | 2022-23 2/1 (3; 3) x; 2023-24 5/1 (6; 6) x; 2024-25 4/2 (6; 6) x; 2025-26 3/1 (4; 4) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (7) | X 57%, H 43%, tie 0% of 7 | 6 (4 / 2) | 0.688 | 2020-21 1/1 (3; 2); 2021-22 3/1 (4; 4) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 18 thin (4) | X 56%, H 44%, tie 0% of 18 | 18 (10 / 8) | 0.815 | 2022-23 1/2 (3; 3) x; 2023-24 4/2 (6; 6) x; 2024-25 3/2 (5; 5) x; 2025-26 2/2 (4; 4) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 7 thin (7) | X 57%, H 43%, tie 0% of 7 | 6 (4 / 2) | 0.688 | 2020-21 1/1 (3; 2); 2021-22 3/1 (4; 4) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 3 thin (1) | H 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 3 thin (1) | H 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 3 thin (1) | X 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 3 thin (1) | X 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/1 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 3 thin (1) | X 33%, H 67%, tie 0% of 3 | 3 (1 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 1/0 (1; 1) x; 2024-25 0/1 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 3 thin (1) | X 33%, H 67%, tie 0% of 3 | 3 (1 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 1/0 (1; 1) x; 2024-25 0/1 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 428 | 0.6 | H 0.3, -0.2, 0.0, +0.70; N 0.4, -0.2, 0.0, +0.62; X 0.4, -0.2, 0.0, +0.68 |
| all days | rule's cell | 2020-21 and 2021-22 | 176 | 0.5 | H 0.3, -0.2, 0.0, +0.67; N 0.3, -0.2, 0.0, +0.59; X 0.3, -0.2, 0.0, +0.67 |
| all days | nearest cell | 2022-23 to 2025-26 | 428 | 0.6 | H 0.3, -0.3, 0.0, +0.70; N 0.4, -0.2, 0.0, +0.62; X 0.3, -0.2, 0.0, +0.67 |
| all days | nearest cell | 2020-21 and 2021-22 | 176 | 0.5 | H 0.3, -0.3, 0.0, +0.66; N 0.3, -0.2, 0.0, +0.59; X 0.3, -0.2, 0.0, +0.67 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 19 | 3.8 | H 3.9, +0.1, 2.6, +0.02; N 4.2, +0.5, 2.3, +0.30; X 4.1, +0.3, 2.8, +0.16 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 7 | 4.3 | H 3.3, -1.0, 3.0, -0.33; N 3.4, -0.9, 1.7, -0.12; X 3.3, -1.0, 2.3, -0.80 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 18 | 3.9 | H 3.7, -0.3, 2.2, +0.06; N 4.4, +0.4, 2.4, +0.22; X 4.0, +0.1, 2.5, +0.14 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 7 | 4.3 | H 2.9, -1.4, 3.0, -0.38; N 3.4, -0.9, 1.7, -0.12; X 3.1, -1.1, 2.3, -0.80 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 3 | – | – |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 0 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 3 | – | – |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 0 | – | – |

#### W3: Pool: Colorado

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 1199 (300) | H 23%, N 18%, tie 59% of 1199 | 229 (91 / 65) | 0.045 | 2022-23 20/19 (247; 62); 2023-24 24/14 (299; 54); 2024-25 22/17 (312; 52); 2025-26 25/15 (341; 61) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 560 (133) | H 25%, N 15%, tie 60% of 560 | 112 (52 / 21) | 0.000371 | 2020-21 23/10 (245; 51); 2021-22 29/11 (315; 61) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 1199 (300) | H 23%, N 17%, tie 60% of 1199 | 229 (88 / 64) | 0.0617 | 2022-23 20/18 (247; 62); 2023-24 24/10 (299; 54); 2024-25 18/21 (312; 52); 2025-26 26/15 (341; 61) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 560 (133) | H 25%, N 14%, tie 60% of 560 | 112 (54 / 18) | 2.57e-05 | 2020-21 24/8 (245; 51); 2021-22 30/10 (315; 61) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 1199 (300) | X 24%, N 17%, tie 59% of 1199 | 229 (99 / 57) | 0.000966 | 2022-23 22/16 (247; 62); 2023-24 25/13 (299; 54); 2024-25 25/15 (312; 52); 2025-26 27/13 (341; 61) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 560 (133) | X 26%, N 14%, tie 60% of 560 | 112 (54 / 20) | 9.61e-05 | 2020-21 24/10 (245; 51); 2021-22 30/10 (315; 61) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 1199 (300) | X 24%, N 16%, tie 60% of 1199 | 229 (97 / 56) | 0.00115 | 2022-23 22/16 (247; 62); 2023-24 24/10 (299; 54); 2024-25 23/17 (312; 52); 2025-26 28/13 (341; 61) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 560 (133) | X 27%, N 13%, tie 60% of 560 | 112 (57 / 16) | 1.53e-06 | 2020-21 25/8 (245; 51); 2021-22 32/8 (315; 61) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 1199 (300) | X 20%, H 22%, tie 59% of 1199 | 229 (71 / 85) | 0.298 | 2022-23 21/18 (247; 62); 2023-24 14/22 (299; 54); 2024-25 20/21 (312; 52); 2025-26 16/24 (341; 61) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 560 (133) | X 18%, H 23%, tie 60% of 560 | 112 (28 / 43) | 0.0959 | 2020-21 13/20 (245; 51); 2021-22 15/23 (315; 61) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 1199 (300) | X 19%, H 21%, tie 60% of 1199 | 229 (71 / 80) | 0.515 | 2022-23 20/19 (247; 62); 2023-24 11/21 (299; 54); 2024-25 24/16 (312; 52); 2025-26 16/24 (341; 61) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 560 (133) | X 17%, H 23%, tie 60% of 560 | 112 (25 / 46) | 0.017 | 2020-21 11/21 (245; 51); 2021-22 14/25 (315; 61) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 78 (17) | H 55%, N 45%, tie 0% of 78 | 46 (23 / 17) | 0.43 | 2022-23 5/4 (16; 9); 2023-24 4/4 (17; 10); 2024-25 6/5 (25; 14); 2025-26 8/4 (20; 13) | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 41 (17) | H 56%, N 44%, tie 0% of 41 | 28 (14 / 8) | 0.286 | 2020-21 7/3 (21; 14); 2021-22 7/5 (20; 14) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 74 (16) | H 59%, N 41%, tie 0% of 74 | 45 (25 / 16) | 0.211 | 2022-23 5/2 (15; 8); 2023-24 5/3 (16; 10); 2024-25 7/6 (24; 14); 2025-26 8/5 (19; 13) | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 40 (17) | H 60%, N 40%, tie 0% of 40 | 28 (16 / 8) | 0.152 | 2020-21 8/4 (20; 14); 2021-22 8/4 (20; 14) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 78 (17) | X 62%, N 38%, tie 0% of 78 | 46 (28 / 12) | 0.0166 | 2022-23 7/2 (16; 9); 2023-24 4/4 (17; 10); 2024-25 8/3 (25; 14); 2025-26 9/3 (20; 13) | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 41 (17) | X 61%, N 39%, tie 0% of 41 | 28 (16 / 6) | 0.0525 | 2020-21 8/2 (21; 14); 2021-22 8/4 (20; 14) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 74 (16) | X 68%, N 32%, tie 0% of 74 | 45 (30 / 10) | 0.00222 | 2022-23 6/1 (15; 8); 2023-24 5/3 (16; 10); 2024-25 10/2 (24; 14); 2025-26 9/4 (19; 13) | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 40 (17) | X 65%, N 35%, tie 0% of 40 | 28 (18 / 6) | 0.0227 | 2020-21 9/3 (20; 14); 2021-22 9/3 (20; 14) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 78 (17) | X 54%, H 46%, tie 0% of 78 | 46 (21 / 20) | 1 | 2022-23 6/3 (16; 9); 2023-24 4/4 (17; 10); 2024-25 6/6 (25; 14); 2025-26 5/7 (20; 13) | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 41 (17) | X 59%, H 41%, tie 0% of 41 | 28 (12 / 10) | 0.832 | 2020-21 6/4 (21; 14); 2021-22 6/6 (20; 14) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 74 (16) | X 47%, H 53%, tie 0% of 74 | 45 (18 / 23) | 0.533 | 2022-23 3/4 (15; 8); 2023-24 3/5 (16; 10); 2024-25 6/7 (24; 14); 2025-26 6/7 (19; 13) | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 40 (17) | X 55%, H 45%, tie 0% of 40 | 28 (12 / 12) | 1 | 2020-21 6/5 (20; 14); 2021-22 6/7 (20; 14) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 25 (4) | H 60%, N 40%, tie 0% of 25 | 20 (12 / 7) | 0.359 | 2022-23 3/2 (5; 5) x; 2023-24 3/2 (7; 5) x; 2024-25 5/1 (8; 6) x; 2025-26 1/2 (5; 4) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 78%, N 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 4/0 (4; 4); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 24 (4) | H 62%, N 38%, tie 0% of 24 | 19 (12 / 6) | 0.238 | 2022-23 3/1 (4; 4) x; 2023-24 3/2 (7; 5) x; 2024-25 4/1 (7; 5) x; 2025-26 2/2 (6; 5) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | H 78%, N 22%, tie 0% of 9 | 9 (7 / 2) | 0.18 | 2020-21 4/0 (4; 4); 2021-22 3/2 (5; 5) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 25 (4) | X 60%, N 40%, tie 0% of 25 | 20 (12 / 7) | 0.359 | 2022-23 3/2 (5; 5) x; 2023-24 3/2 (7; 5) x; 2024-25 5/1 (8; 6) x; 2025-26 1/2 (5; 4) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 89%, N 11%, tie 0% of 9 | 9 (8 / 1) | 0.0391 | 2020-21 4/0 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 24 (4) | X 62%, N 38%, tie 0% of 24 | 19 (12 / 6) | 0.238 | 2022-23 3/1 (4; 4) x; 2023-24 3/2 (7; 5) x; 2024-25 4/1 (7; 5) x; 2025-26 2/2 (6; 5) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 89%, N 11%, tie 0% of 9 | 9 (8 / 1) | 0.0391 | 2020-21 4/0 (4; 4); 2021-22 4/1 (5; 5) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 25 (4) | X 48%, H 52%, tie 0% of 25 | 20 (9 / 11) | 0.824 | 2022-23 3/2 (5; 5) x; 2023-24 2/3 (7; 5) x; 2024-25 1/5 (8; 6) x; 2025-26 3/1 (5; 4) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 44%, H 56%, tie 0% of 9 | 9 (4 / 5) | 1 | 2020-21 2/2 (4; 4); 2021-22 2/3 (5; 5) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 24 (4) | X 46%, H 54%, tie 0% of 24 | 19 (8 / 11) | 0.648 | 2022-23 1/3 (4; 4) x; 2023-24 2/3 (7; 5) x; 2024-25 1/4 (7; 5) x; 2025-26 4/1 (6; 5) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 9 thin (2) | X 56%, H 44%, tie 0% of 9 | 9 (5 / 4) | 1 | 2020-21 2/2 (4; 4); 2021-22 3/2 (5; 5) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 1199 | 0.6 | H 0.4, -0.2, 0.0, +0.71; N 0.5, -0.1, 0.0, +0.63; X 0.5, -0.2, 0.0, +0.68 |
| all days | rule's cell | 2020-21 and 2021-22 | 560 | 0.5 | H 0.3, -0.2, 0.0, +0.69; N 0.6, +0.0, 0.0, +0.57; X 0.4, -0.1, 0.0, +0.65 |
| all days | nearest cell | 2022-23 to 2025-26 | 1199 | 0.6 | H 0.4, -0.3, 0.0, +0.71; N 0.5, -0.1, 0.0, +0.63; X 0.4, -0.2, 0.0, +0.68 |
| all days | nearest cell | 2020-21 and 2021-22 | 560 | 0.5 | H 0.3, -0.2, 0.0, +0.70; N 0.6, +0.0, 0.0, +0.57; X 0.4, -0.1, 0.0, +0.65 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 78 | 3.9 | H 4.2, +0.3, 1.7, +0.39; N 4.6, +0.7, 1.9, +0.26; X 4.4, +0.5, 1.8, +0.44 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 41 | 3.1 | H 2.9, -0.3, 1.5, +0.34; N 4.5, +1.4, 1.9, +0.14; X 3.7, +0.5, 1.6, +0.30 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 74 | 4.0 | H 3.9, -0.1, 1.6, +0.44; N 4.8, +0.8, 2.0, +0.21; X 4.3, +0.3, 1.8, +0.42 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 40 | 3.1 | H 2.4, -0.7, 1.6, +0.36; N 4.6, +1.5, 1.9, +0.17; X 3.5, +0.4, 1.6, +0.34 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 25 | 5.6 | H 6.8, +1.2, 1.9, +0.62; N 6.9, +1.2, 3.1, +0.38; X 6.8, +1.2, 2.4, +0.58 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 9 | 4.2 | H 3.3, -0.9, 1.0, +0.46; N 7.3, +3.0, 2.6, -0.20; X 5.3, +1.1, 1.6, +0.44 |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 24 | 5.5 | H 6.3, +0.9, 1.8, +0.63; N 7.0, +1.5, 2.8, +0.52; X 6.6, +1.2, 2.3, +0.70 |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 9 | 4.2 | H 2.8, -1.4, 1.0, +0.64; N 7.3, +3.0, 2.6, -0.20; X 5.0, +0.8, 1.0, +0.51 |

#### W3: Grand Targhee

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 303 (80) | H 19%, N 19%, tie 61% of 303 | 155 (45 / 49) | 0.757 | 2022-23 7/12 (52; 36); 2023-24 12/11 (57; 39); 2024-25 15/13 (93; 40); 2025-26 11/13 (101; 40) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 180 (43) | H 17%, N 18%, tie 65% of 180 | 88 (24 / 25) | 1 | 2020-21 14/14 (85; 48); 2021-22 10/11 (95; 40) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 303 (80) | H 20%, N 19%, tie 61% of 303 | 156 (46 / 48) | 0.918 | 2022-23 8/11 (52; 36); 2023-24 11/11 (57; 39); 2024-25 16/11 (93; 40); 2025-26 11/15 (101; 41) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 180 (43) | H 17%, N 17%, tie 66% of 180 | 88 (25 / 24) | 1 | 2020-21 14/13 (85; 48); 2021-22 11/11 (95; 40) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 303 (80) | X 20%, N 19%, tie 61% of 303 | 155 (47 / 48) | 1 | 2022-23 7/12 (52; 36); 2023-24 13/11 (57; 39); 2024-25 16/12 (93; 40); 2025-26 11/13 (101; 40) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 180 (43) | X 18%, N 17%, tie 65% of 180 | 88 (25 / 24) | 1 | 2020-21 15/13 (85; 48); 2021-22 10/11 (95; 40) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 303 (80) | X 21%, N 18%, tie 61% of 303 | 156 (49 / 46) | 0.838 | 2022-23 9/10 (52; 36); 2023-24 12/11 (57; 39); 2024-25 17/10 (93; 40); 2025-26 11/15 (101; 41) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 180 (43) | X 17%, N 17%, tie 66% of 180 | 88 (25 / 24) | 1 | 2020-21 14/13 (85; 48); 2021-22 11/11 (95; 40) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 303 (80) | X 20%, H 19%, tie 61% of 303 | 155 (50 / 44) | 0.606 | 2022-23 12/7 (52; 36); 2023-24 12/11 (57; 39); 2024-25 13/15 (93; 40); 2025-26 13/11 (101; 40) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 180 (43) | X 19%, H 16%, tie 65% of 180 | 88 (27 / 22) | 0.568 | 2020-21 14/14 (85; 48); 2021-22 13/8 (95; 40) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 303 (80) | X 19%, H 19%, tie 61% of 303 | 156 (49 / 45) | 0.757 | 2022-23 11/8 (52; 36); 2023-24 12/10 (57; 39); 2024-25 11/16 (93; 40); 2025-26 15/11 (101; 41) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 180 (43) | X 18%, H 16%, tie 66% of 180 | 88 (26 / 23) | 0.775 | 2020-21 13/14 (85; 48); 2021-22 13/9 (95; 40) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 17 thin (4) | H 41%, N 59%, tie 0% of 17 | 16 (6 / 9) | 0.607 | 2022-23 1/2 (3; 3) x; 2023-24 1/2 (3; 3) x; 2024-25 3/3 (8; 7) x; 2025-26 1/2 (3; 3) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 15 thin (2) | H 27%, N 73%, tie 0% of 15 | 15 (4 / 11) | 0.118 | 2020-21 2/7 (9; 9); 2021-22 2/4 (6; 6) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 15 thin (2) | H 33%, N 67%, tie 0% of 15 | 15 (5 / 10) | 0.302 | 2022-23 1/2 (3; 3) x; 2023-24 1/2 (3; 3) x; 2024-25 2/4 (6; 6) x; 2025-26 1/2 (3; 3) x | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 15 thin (2) | H 27%, N 73%, tie 0% of 15 | 15 (4 / 11) | 0.118 | 2020-21 2/7 (9; 9); 2021-22 2/4 (6; 6) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 17 thin (4) | X 47%, N 53%, tie 0% of 17 | 16 (7 / 8) | 1 | 2022-23 1/2 (3; 3) x; 2023-24 2/1 (3; 3) x; 2024-25 3/3 (8; 7) x; 2025-26 1/2 (3; 3) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 15 thin (2) | X 27%, N 73%, tie 0% of 15 | 15 (4 / 11) | 0.118 | 2020-21 2/7 (9; 9); 2021-22 2/4 (6; 6) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 15 thin (2) | X 53%, N 47%, tie 0% of 15 | 15 (8 / 7) | 1 | 2022-23 2/1 (3; 3) x; 2023-24 2/1 (3; 3) x; 2024-25 3/3 (6; 6) x; 2025-26 1/2 (3; 3) x | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 15 thin (2) | X 27%, N 73%, tie 0% of 15 | 15 (4 / 11) | 0.118 | 2020-21 2/7 (9; 9); 2021-22 2/4 (6; 6) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 17 thin (4) | X 59%, H 41%, tie 0% of 17 | 16 (9 / 6) | 0.607 | 2022-23 2/1 (3; 3) x; 2023-24 2/1 (3; 3) x; 2024-25 3/3 (8; 7) x; 2025-26 2/1 (3; 3) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 15 thin (2) | X 73%, H 27%, tie 0% of 15 | 15 (11 / 4) | 0.118 | 2020-21 7/2 (9; 9); 2021-22 4/2 (6; 6) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 15 thin (2) | X 67%, H 33%, tie 0% of 15 | 15 (10 / 5) | 0.302 | 2022-23 2/1 (3; 3) x; 2023-24 2/1 (3; 3) x; 2024-25 4/2 (6; 6) x; 2025-26 2/1 (3; 3) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 15 thin (2) | X 73%, H 27%, tie 0% of 15 | 15 (11 / 4) | 0.118 | 2020-21 7/2 (9; 9); 2021-22 4/2 (6; 6) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 4 thin (0) | H 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 2/1 (3; 3) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 4 thin (1) | H 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2020-21 2/1 (3; 3); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | H 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 2/1 (3; 3) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 3 thin (0) | H 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2020-21 2/1 (3; 3); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 4 thin (0) | X 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 0/1 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 2/1 (3; 3) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 4 thin (1) | X 50%, N 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2020-21 2/1 (3; 3); 2021-22 0/1 (1; 1) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | X 75%, N 25%, tie 0% of 4 | 4 (3 / 1) | 0.625 | 2022-23 1/0 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 2/1 (3; 3) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 3 thin (0) | X 67%, N 33%, tie 0% of 3 | 3 (2 / 1) | 1 | 2020-21 2/1 (3; 3); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 4 thin (0) | X 50%, H 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 1/2 (3; 3) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 4 thin (1) | X 50%, H 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2020-21 1/2 (3; 3); 2021-22 1/0 (1; 1) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | X 50%, H 50%, tie 0% of 4 | 4 (2 / 2) | 1 | 2022-23 1/0 (1; 1) x; 2023-24 0/0 (0; 0) x; 2024-25 1/2 (3; 3) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 3 thin (0) | X 33%, H 67%, tie 0% of 3 | 3 (1 / 2) | 1 | 2020-21 1/2 (3; 3); 2021-22 0/0 (0; 0) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 303 | 0.8 | H 0.3, -0.5, 0.0, +0.72; N 0.4, -0.4, 0.0, +0.62; X 0.4, -0.4, 0.0, +0.71 |
| all days | rule's cell | 2020-21 and 2021-22 | 180 | 0.7 | H 0.3, -0.4, 0.0, +0.64; N 0.6, -0.1, 0.0, +0.59; X 0.4, -0.2, 0.0, +0.62 |
| all days | nearest cell | 2022-23 to 2025-26 | 303 | 0.8 | H 0.3, -0.5, 0.0, +0.72; N 0.4, -0.4, 0.0, +0.62; X 0.4, -0.4, 0.0, +0.72 |
| all days | nearest cell | 2020-21 and 2021-22 | 180 | 0.7 | H 0.3, -0.4, 0.0, +0.64; N 0.6, -0.1, 0.0, +0.59; X 0.4, -0.3, 0.0, +0.61 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 17 | 5.3 | H 3.3, -2.0, 2.8, +0.40; N 4.1, -1.2, 2.7, +0.06; X 3.7, -1.6, 2.2, +0.39 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 15 | 4.1 | H 3.1, -1.0, 2.6, +0.01; N 4.4, +0.2, 2.0, +0.56; X 3.7, -0.4, 2.1, +0.34 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 15 | 5.5 | H 3.0, -2.6, 2.8, +0.43; N 4.3, -1.2, 2.7, -0.08; X 3.6, -1.9, 2.2, +0.36 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 15 | 4.1 | H 2.7, -1.4, 2.7, +0.03; N 4.4, +0.2, 2.0, +0.56; X 3.5, -0.6, 2.1, +0.37 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 4 | – | – |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 4 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 4 | – | – |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 3 | – | – |

#### W3: Aspen Snowmass

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 414 (96) | H 15%, N 19%, tie 66% of 414 | 182 (47 / 63) | 0.152 | 2022-23 17/14 (94; 54); 2023-24 9/14 (98; 43); 2024-25 13/18 (108; 47); 2025-26 8/17 (114; 38) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 201 (50) | H 15%, N 15%, tie 70% of 201 | 93 (27 / 26) | 1 | 2020-21 16/12 (96; 49); 2021-22 11/14 (105; 44) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 414 (96) | X 16%, N 18%, tie 66% of 414 | 182 (51 / 60) | 0.448 | 2022-23 18/14 (94; 54); 2023-24 10/13 (98; 43); 2024-25 14/17 (108; 47); 2025-26 9/16 (114; 38) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 201 (50) | X 17%, N 12%, tie 70% of 201 | 93 (32 / 22) | 0.22 | 2020-21 18/11 (96; 49); 2021-22 14/11 (105; 44) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 414 (96) | X 19%, H 15%, tie 66% of 414 | 182 (64 / 46) | 0.105 | 2022-23 14/17 (94; 54); 2023-24 14/9 (98; 43); 2024-25 19/12 (108; 47); 2025-26 17/8 (114; 38) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 201 (50) | X 16%, H 14%, tie 70% of 201 | 93 (28 / 26) | 0.892 | 2020-21 13/16 (96; 49); 2021-22 15/10 (105; 44) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 23 (5) | H 52%, N 48%, tie 0% of 23 | 22 (11 / 10) | 1 | 2022-23 4/3 (7; 7) x; 2023-24 4/3 (7; 7) x; 2024-25 2/2 (6; 5) x; 2025-26 1/2 (3; 3) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 11 thin (8) | H 36%, N 64%, tie 0% of 11 | 10 (3 / 6) | 0.508 | 2020-21 2/3 (7; 6); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 23 (5) | X 65%, N 35%, tie 0% of 23 | 22 (14 / 7) | 0.189 | 2022-23 5/2 (7; 7) x; 2023-24 4/3 (7; 7) x; 2024-25 3/1 (6; 5) x; 2025-26 2/1 (3; 3) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 11 thin (8) | X 82%, N 18%, tie 0% of 11 | 10 (8 / 2) | 0.109 | 2020-21 4/2 (7; 6); 2021-22 4/0 (4; 4) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 23 (5) | X 52%, H 48%, tie 0% of 23 | 22 (11 / 10) | 1 | 2022-23 3/4 (7; 7) x; 2023-24 3/4 (7; 7) x; 2024-25 3/1 (6; 5) x; 2025-26 2/1 (3; 3) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 11 thin (8) | X 73%, H 27%, tie 0% of 11 | 10 (7 / 3) | 0.344 | 2020-21 4/2 (7; 6); 2021-22 3/1 (4; 4) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 7 thin (2) | H 43%, N 57%, tie 0% of 7 | 7 (3 / 4) | 1 | 2022-23 1/2 (3; 3) x; 2023-24 0/1 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 1/0 (1; 1) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 5 thin (4) | H 20%, N 80%, tie 0% of 5 | 5 (1 / 4) | 0.375 | 2020-21 0/1 (1; 1); 2021-22 1/3 (4; 4) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 7 thin (2) | X 71%, N 29%, tie 0% of 7 | 7 (5 / 2) | 0.453 | 2022-23 2/1 (3; 3) x; 2023-24 0/1 (1; 1) x; 2024-25 2/0 (2; 2) x; 2025-26 1/0 (1; 1) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 5 thin (4) | X 80%, N 20%, tie 0% of 5 | 5 (4 / 1) | 0.375 | 2020-21 0/1 (1; 1); 2021-22 4/0 (4; 4) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 7 thin (2) | X 57%, H 43%, tie 0% of 7 | 7 (4 / 3) | 1 | 2022-23 2/1 (3; 3) x; 2023-24 1/0 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 0/1 (1; 1) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 5 thin (4) | X 80%, H 20%, tie 0% of 5 | 5 (4 / 1) | 0.375 | 2020-21 1/0 (1; 1); 2021-22 3/1 (4; 4) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 414 | 0.7 | H 0.4, -0.3, 0.0, +0.69; N 0.3, -0.3, 0.0, +0.69; X 0.4, -0.3, 0.0, +0.69 |
| all days | rule's cell | 2020-21 and 2021-22 | 201 | 0.6 | H 0.4, -0.2, 0.0, +0.65; N 0.3, -0.3, 0.0, +0.61; X 0.4, -0.2, 0.0, +0.63 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 23 | 5.3 | H 4.6, -0.7, 2.4, +0.09; N 3.9, -1.4, 2.1, +0.17; X 4.3, -1.1, 2.5, +0.12 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 11 | 5.5 | H 5.1, -0.5, 2.2, +0.27; N 3.8, -1.7, 1.4, +0.72; X 4.5, -1.1, 0.8, +0.61 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 7 | 6.4 | H 7.6, +1.1, 3.0, +0.77; N 6.2, -0.3, 2.1, +0.38; X 6.9, +0.4, 2.6, +0.83 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 5 | 6.6 | H 6.1, -0.5, 2.5, +0.30; N 5.3, -1.3, 1.4, +0.10; X 5.7, -0.9, 0.8, +0.70 |

#### W3: Winter Park

| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does not count) | pass rule at this cell |
|---|---|---|---|---|---|---|---|---|---|
| all days | H against N | rule's cell | 2022-23 to 2025-26 | 447 (115) | H 23%, N 18%, tie 59% of 447 | 209 (77 / 64) | 0.312 | 2022-23 26/16 (101; 59); 2023-24 19/16 (113; 48); 2024-25 19/13 (109; 51); 2025-26 13/19 (124; 51) | description |
| all days | H against N | rule's cell | 2020-21 and 2021-22 (description) | 206 (48) | H 23%, N 13%, tie 64% of 206 | 94 (40 / 20) | 0.0135 | 2020-21 25/2 (97; 46); 2021-22 15/18 (109; 48) | description |
| all days | H against N | nearest cell | 2022-23 to 2025-26 | 447 (115) | H 22%, N 15%, tie 62% of 447 | 210 (74 / 51) | 0.0487 | 2022-23 26/11 (101; 59); 2023-24 16/13 (113; 49); 2024-25 19/10 (109; 51); 2025-26 13/17 (124; 51) | description |
| all days | H against N | nearest cell | 2020-21 and 2021-22 (description) | 206 (48) | H 21%, N 13%, tie 67% of 206 | 93 (37 / 21) | 0.0479 | 2020-21 22/4 (97; 46); 2021-22 15/17 (109; 47) | description |
| all days | X against N | rule's cell | 2022-23 to 2025-26 | 447 (115) | X 23%, N 18%, tie 59% of 447 | 209 (80 / 62) | 0.153 | 2022-23 26/16 (101; 59); 2023-24 19/16 (113; 48); 2024-25 20/12 (109; 51); 2025-26 15/18 (124; 51) | description |
| all days | X against N | rule's cell | 2020-21 and 2021-22 (description) | 206 (48) | X 24%, N 12%, tie 64% of 206 | 94 (41 / 19) | 0.00622 | 2020-21 25/2 (97; 46); 2021-22 16/17 (109; 48) | description |
| all days | X against N | nearest cell | 2022-23 to 2025-26 | 447 (115) | X 23%, N 15%, tie 62% of 447 | 210 (77 / 49) | 0.0158 | 2022-23 27/10 (101; 59); 2023-24 16/13 (113; 49); 2024-25 20/9 (109; 51); 2025-26 14/17 (124; 51) | description |
| all days | X against N | nearest cell | 2020-21 and 2021-22 (description) | 206 (48) | X 22%, N 12%, tie 67% of 206 | 93 (39 / 19) | 0.0119 | 2020-21 22/4 (97; 46); 2021-22 17/15 (109; 47) | description |
| all days | X against H | rule's cell | 2022-23 to 2025-26 | 447 (115) | X 19%, H 22%, tie 59% of 447 | 209 (66 / 75) | 0.501 | 2022-23 17/25 (101; 59); 2023-24 16/19 (113; 48); 2024-25 14/18 (109; 51); 2025-26 19/13 (124; 51) | description |
| all days | X against H | rule's cell | 2020-21 and 2021-22 (description) | 206 (48) | X 14%, H 22%, tie 64% of 206 | 94 (22 / 37) | 0.0674 | 2020-21 4/22 (97; 46); 2021-22 18/15 (109; 48) | description |
| all days | X against H | nearest cell | 2022-23 to 2025-26 | 447 (115) | X 17%, H 21%, tie 62% of 447 | 210 (58 / 67) | 0.474 | 2022-23 12/25 (101; 59); 2023-24 14/15 (113; 49); 2024-25 13/16 (109; 51); 2025-26 19/11 (124; 51) | description |
| all days | X against H | nearest cell | 2020-21 and 2021-22 (description) | 206 (48) | X 14%, H 20%, tie 67% of 206 | 93 (23 / 35) | 0.148 | 2020-21 6/20 (97; 46); 2021-22 17/15 (109; 47) | description |
| either says 3"+ | H against N | rule's cell | 2022-23 to 2025-26 | 20 (3) | H 60%, N 40%, tie 0% of 20 | 20 (12 / 8) | 0.503 | 2022-23 4/1 (5; 5) x; 2023-24 2/2 (4; 4) x; 2024-25 3/2 (5; 5) x; 2025-26 3/3 (6; 6) x | description |
| either says 3"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (3) | H 43%, N 57%, tie 0% of 7 | 7 (3 / 4) | 1 | 2020-21 2/1 (3; 3); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | H against N | nearest cell | 2022-23 to 2025-26 | 20 (3) | H 70%, N 30%, tie 0% of 20 | 20 (14 / 6) | 0.115 | 2022-23 5/1 (6; 6) x; 2023-24 3/1 (4; 4) x; 2024-25 3/1 (4; 4) x; 2025-26 3/3 (6; 6) x | description |
| either says 3"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (3) | H 33%, N 67%, tie 0% of 6 | 6 (2 / 4) | 0.688 | 2020-21 1/1 (2; 2); 2021-22 1/3 (4; 4) | description |
| either says 3"+ | X against N | rule's cell | 2022-23 to 2025-26 | 20 (3) | X 70%, N 30%, tie 0% of 20 | 20 (14 / 6) | 0.115 | 2022-23 4/1 (5; 5) x; 2023-24 2/2 (4; 4) x; 2024-25 4/1 (5; 5) x; 2025-26 4/2 (6; 6) x | description |
| either says 3"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (3) | X 57%, N 43%, tie 0% of 7 | 7 (4 / 3) | 1 | 2020-21 2/1 (3; 3); 2021-22 2/2 (4; 4) | description |
| either says 3"+ | X against N | nearest cell | 2022-23 to 2025-26 | 20 (3) | X 75%, N 25%, tie 0% of 20 | 20 (15 / 5) | 0.0414 | 2022-23 5/1 (6; 6) x; 2023-24 3/1 (4; 4) x; 2024-25 4/0 (4; 4) x; 2025-26 3/3 (6; 6) x | description |
| either says 3"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (3) | X 50%, N 50%, tie 0% of 6 | 6 (3 / 3) | 1 | 2020-21 1/1 (2; 2); 2021-22 2/2 (4; 4) | description |
| either says 3"+ | X against H | rule's cell | 2022-23 to 2025-26 | 20 (3) | X 45%, H 55%, tie 0% of 20 | 20 (9 / 11) | 0.824 | 2022-23 2/3 (5; 5) x; 2023-24 2/2 (4; 4) x; 2024-25 2/3 (5; 5) x; 2025-26 3/3 (6; 6) x | description |
| either says 3"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 7 thin (3) | X 57%, H 43%, tie 0% of 7 | 7 (4 / 3) | 1 | 2020-21 1/2 (3; 3); 2021-22 3/1 (4; 4) | description |
| either says 3"+ | X against H | nearest cell | 2022-23 to 2025-26 | 20 (3) | X 55%, H 45%, tie 0% of 20 | 20 (11 / 9) | 0.824 | 2022-23 2/4 (6; 6) x; 2023-24 2/2 (4; 4) x; 2024-25 3/1 (4; 4) x; 2025-26 4/2 (6; 6) x | description |
| either says 3"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 6 thin (3) | X 67%, H 33%, tie 0% of 6 | 6 (4 / 2) | 0.688 | 2020-21 1/1 (2; 2); 2021-22 3/1 (4; 4) | description |
| either says 6"+ | H against N | rule's cell | 2022-23 to 2025-26 | 5 thin (0) | H 60%, N 40%, tie 0% of 5 | 5 (3 / 2) | 1 | 2022-23 2/0 (2; 2) x; 2023-24 0/1 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | H against N | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | H 100%, N 0%, tie 0% of 4 | 4 (4 / 0) | 0.125 | 2022-23 2/0 (2; 2) x; 2023-24 1/0 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | H against N | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | rule's cell | 2022-23 to 2025-26 | 5 thin (0) | X 80%, N 20%, tie 0% of 5 | 5 (4 / 1) | 0.375 | 2022-23 2/0 (2; 2) x; 2023-24 0/1 (1; 1) x; 2024-25 2/0 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against N | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | X 100%, N 0%, tie 0% of 4 | 4 (4 / 0) | 0.125 | 2022-23 2/0 (2; 2) x; 2023-24 1/0 (1; 1) x; 2024-25 1/0 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against N | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | rule's cell | 2022-23 to 2025-26 | 5 thin (0) | X 60%, H 40%, tie 0% of 5 | 5 (3 / 2) | 1 | 2022-23 1/1 (2; 2) x; 2023-24 1/0 (1; 1) x; 2024-25 1/1 (2; 2) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | rule's cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |
| either says 6"+ | X against H | nearest cell | 2022-23 to 2025-26 | 4 thin (0) | X 25%, H 75%, tie 0% of 4 | 4 (1 / 3) | 0.625 | 2022-23 0/2 (2; 2) x; 2023-24 1/0 (1; 1) x; 2024-25 0/1 (1; 1) x; 2025-26 0/0 (0; 0) x | description |
| either says 6"+ | X against H | nearest cell | 2020-21 and 2021-22 (description) | 0 thin (0) | no rows | 0 (0 / 0) | 1 | 2020-21 0/0 (0; 0); 2021-22 0/0 (0; 0) | description |

| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |
|---|---|---|---|---|---|
| all days | rule's cell | 2022-23 to 2025-26 | 447 | 0.9 | H 0.4, -0.5, 0.0, +0.72; N 0.4, -0.5, 0.0, +0.59; X 0.4, -0.5, 0.0, +0.69 |
| all days | rule's cell | 2020-21 and 2021-22 | 206 | 0.8 | H 0.3, -0.5, 0.0, +0.70; N 0.3, -0.4, 0.0, +0.52; X 0.3, -0.5, 0.0, +0.66 |
| all days | nearest cell | 2022-23 to 2025-26 | 447 | 0.9 | H 0.3, -0.5, 0.0, +0.73; N 0.4, -0.5, 0.0, +0.59; X 0.3, -0.5, 0.0, +0.70 |
| all days | nearest cell | 2020-21 and 2021-22 | 206 | 0.8 | H 0.2, -0.6, 0.0, +0.69; N 0.3, -0.4, 0.0, +0.52; X 0.3, -0.5, 0.0, +0.65 |
| either says 3"+ | rule's cell | 2022-23 to 2025-26 | 20 | 5.0 | H 4.4, -0.6, 1.7, +0.54; N 3.9, -1.1, 2.6, +0.02; X 4.1, -0.8, 1.5, +0.51 |
| either says 3"+ | rule's cell | 2020-21 and 2021-22 | 7 | 5.9 | H 3.1, -2.7, 1.9, +0.58; N 3.4, -2.4, 4.2, +0.18; X 3.3, -2.6, 3.1, +0.85 |
| either says 3"+ | nearest cell | 2022-23 to 2025-26 | 20 | 4.8 | H 3.6, -1.1, 1.3, +0.63; N 3.8, -1.0, 2.1, +0.14; X 3.7, -1.0, 1.2, +0.54 |
| either says 3"+ | nearest cell | 2020-21 and 2021-22 | 6 | 6.2 | H 2.4, -3.8, 3.3, +0.60; N 3.6, -2.6, 4.2, +0.14; X 3.0, -3.2, 3.7, +0.94 |
| either says 6"+ | rule's cell | 2022-23 to 2025-26 | 5 | 6.4 | H 7.6, +1.2, 2.0, -0.30; N 4.5, -1.9, 4.6, -0.50; X 6.0, -0.4, 1.5, -0.70 |
| either says 6"+ | rule's cell | 2020-21 and 2021-22 | 0 | – | – |
| either says 6"+ | nearest cell | 2022-23 to 2025-26 | 4 | – | – |
| either says 6"+ | nearest cell | 2020-21 and 2021-22 | 0 | – | – |

