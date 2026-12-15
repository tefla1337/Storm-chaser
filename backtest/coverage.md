# Backtest coverage (counts only)

## Site-days with a forecast and an observation (strict / approximate)

All observed series pooled (SNOTEL stations and the Alta-Collins stake), Nov 15 to Apr 15. Models refused by the reconstruction gate are counted here and marked; they enter no table.

| model | lead | 2023-24 | 2024-25 | 2025-26 (stress test) |
|---|---|---|---|---|
| IFS 0.25 (gate: refused) | 1 | 781 / 0 | 1824 / 0 | 456 / 0 |
| IFS 0.25 (gate: refused) | 2 | 770 / 0 | 1824 / 0 | 456 / 0 |
| IFS 0.25 (gate: refused) | 3 | 759 / 0 | 1824 / 0 | 456 / 0 |
| IFS 0.25 (gate: refused) | 4 | 748 / 0 | 1824 / 0 | 456 / 0 |
| IFS 0.25 (gate: refused) | 5 | 737 / 0 | 1824 / 0 | 456 / 0 |
| IFS 0.25 (gate: refused) | 6 | 726 / 0 | 1824 / 0 | 456 / 0 |

## Hours used, failed the cutoff check, and read from previous_day(N+2)

| model | lead | clock | hours used | failed | replaced |
|---|---|---|---|---|---|
| IFS 0.25 | 1 | calendar day | 64464 | 8058 | 8058 |
| IFS 0.25 | 1 | stake, 04 MT | 8997 | 2133 | 2133 |
| IFS 0.25 | 2 | calendar day | 64224 | 8028 | 8028 |
| IFS 0.25 | 2 | stake, 04 MT | 8973 | 2127 | 2127 |
| IFS 0.25 | 3 | calendar day | 63984 | 7998 | 7998 |
| IFS 0.25 | 3 | stake, 04 MT | 8949 | 2121 | 2121 |
| IFS 0.25 | 4 | calendar day | 63744 | 7968 | 7968 |
| IFS 0.25 | 4 | stake, 04 MT | 8925 | 2115 | 2115 |
| IFS 0.25 | 5 | calendar day | 63504 | 2646 | 2646 |
| IFS 0.25 | 5 | stake, 04 MT | 8901 | 371 | 371 |
| IFS 0.25 | 6 | calendar day | 63264 | 0 | 0 |
| IFS 0.25 | 6 | stake, 04 MT | 8877 | 0 | 0 |
