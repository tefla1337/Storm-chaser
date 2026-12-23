# Do the ensembles warn of big days NBM misses?

Rules: `research/PLAN.md` section 17. Script: `pipeline/bigday_ens.py`. Water at gauges. Lift 1.30: warned rows beat NBM by 30% more than unwarned ones.

## Days 1-2: They warn

784 rows in the test, 140 warned; 140 in 63 blocks after the dropped-cell rule (0 out). Place windows lost to a missing NBM period: 6.

| | Lift | 95% | Big misses, points more | 95% |
|---|---|---|---|---|
| **The test** | 1.28 | 1.13 to 1.49 | +10 | +3 to +20 |
| Utah | 1.40 | 1.19 to 1.68 | +19 | +6 to +35 |
| Jackson | 1.10 | 0.82 to 1.59 | +2 | -7 to +22 |
| Colorado | 1.16 | 0.87 to 1.49 | +1 | -8 to +11 |
| 2020-21 to 2022-23 | 1.32 | 1.08 to 1.71 | +16 | +6 to +30 |
| 2023-24 to 2025-26 | 1.25 | 1.05 to 1.48 | +5 | -4 to +16 |
| Warned at 1.5 times | 1.49 | 1.21 to 1.75 | +19 | +7 to +34 |
| Mirror: E at 0.8 of N or less | 0.79 | 0.72 to 0.89 | -6 | -10 to -1 |
| ECMWF alone as E | 1.29 | 1.18 to 1.48 | +9 | +5 to +19 |
| GEFS alone as E | 1.15 | 0.98 to 1.32 | +8 | +0 to +16 |
| Without Phillips Bench and Tower (NBM read 8.9 and 10.2 km away) | 1.35 | 1.17 to 1.60 | +14 | +4 to +27 |

- By winter, lift (warned rows / blocks): 2020-21 1.21 (23 / 10), 2021-22 1.22 (20 / 11), 2022-23 1.49 (19 / 11), 2023-24 1.02 (31 / 12), 2024-25 1.36 (19 / 9), 2025-26 1.59 (18 / 10). Three newest pooled: 1.25.
- NBM in whole 6 h periods from the edge nearest the gauge day: lift 1.33; that window 6 h later / earlier: 1.84 / 1.58. Descriptions only.
- Big misses: 27 of 140 warned rows, 54 of 644 others (all cells, not weighted; a description).
- Warned rows, the halfway number's average miss minus NBM's: -0.007" (-0.029 to +0.012). Only the odds or the high end may be touched.
- Warned rows with N 1.00"+, not in the test: 5.

## Days 3-5: They warn (supporting)

836 rows in the test, 244 warned; 244 in 69 blocks after the dropped-cell rule (0 out). Place windows lost to a missing NBM period: 6.

| | Lift | 95% | Big misses, points more | 95% |
|---|---|---|---|---|
| **The test** | 1.65 | 1.46 to 1.99 | +16 | +9 to +28 |
| Utah | 1.77 | 1.43 to 2.48 | +21 | +6 to +41 |
| Jackson | 1.49 | 1.19 to 1.87 | +14 | +1 to +29 |
| Colorado | 1.59 | 1.26 to 2.16 | +12 | +1 to +31 |
| 2020-21 to 2022-23 | 1.53 | 1.18 to 2.04 | +20 | +3 to +35 |
| 2023-24 to 2025-26 | 1.68 | 1.39 to 2.11 | +14 | +4 to +29 |
| Warned at 1.5 times | 1.80 | 1.45 to 2.14 | +20 | +9 to +33 |
| Mirror: E at 0.8 of N or less | 0.55 | 0.48 to 0.66 | -19 | -24 to -12 |
| ECMWF alone as E | 1.74 | 1.51 to 1.99 | +23 | +14 to +31 |
| GEFS alone as E | 1.29 | 1.10 to 1.48 | +8 | -1 to +16 |
| Without Phillips Bench and Tower (NBM read 8.9 and 10.2 km away) | 1.75 | 1.45 to 2.34 | +22 | +9 to +37 |

- By winter, lift (warned rows / blocks): 2020-21 1.02 (17 / 10), 2021-22 1.43 (27 / 11), 2022-23 1.65 (26 / 12), 2023-24 1.41 (42 / 11), 2024-25 1.19 (29 / 11), 2025-26 2.91 (43 / 7). Three newest pooled: 1.68.
- NBM in whole 6 h periods from the edge nearest the gauge day: lift 1.72; that window 6 h later / earlier: 1.84 / 1.71. Descriptions only.
- Big misses: 79 of 244 warned rows, 85 of 592 others (all cells, not weighted; a description).
- Warned rows, the halfway number's average miss minus NBM's: -0.023" (-0.045 to -0.006). "Start at the middle" may be proposed.
- Warned rows with N 1.00"+, not in the test: 26.
