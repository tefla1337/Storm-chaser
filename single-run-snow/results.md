# The European single run's snow at four Colorado resorts, against what they reported

Rules: `research/PLAN.md` section 33. Script: `research/single_run_snow.py`. R is reported inches over the Total snow map's inches; over 1, the map reads low. Totals only; no daily report is here.

## Dates

Correlation of the map's next-morning snow with the report a day early / on the day / a day late.

| Resort | 2024-25 | 2025-26 | |
|---|---|---|---|
| Copper Mountain | 0.23 / 0.86 / 0.31 | 0.18 / 0.74 / 0.15 | reads |
| Arapahoe Basin | 0.24 / 0.85 / 0.18 | 0.18 / 0.76 / 0.16 | reads |
| Winter Park | 0.17 / 0.81 / 0.22 | 0.08 / 0.82 / 0.08 | reads |
| Steamboat | 0.22 / 0.85 / 0.28 | 0.19 / 0.83 / 0.27 | reads |

## The reading (Utah's ratio, mornings 1 to 5)

| Resort | Label | Storm R: 2024-25 / 2025-26 | Both, 95% range | Whole-season R: each, both (range) | Factor | With the other winter's factor, on 3"+ runs: squared miss (average miss) | Mornings 6 to 10: R each | Factor good there too |
|---|---|---|---|---|---|---|---|---|
| Copper Mountain | **Reads low** | 1.89 / 1.39 | 1.62, 1.40 to 1.83 | 1.88 / 1.67, 1.77 (1.55 to 1.98) | 1.60 | 9.3" to 7.2" (6.9" to 5.3"); 5.3" to 6.2" (3.7" to 4.8") **helps** | 1.64 / 1.50 | yes |
| Arapahoe Basin | **Reads low** | 1.43 / 1.16 | 1.28, 1.05 to 1.49 | 1.45 / 1.44, 1.45 (1.22 to 1.65) | 1.30 | 6.3" to 5.6" (4.6" to 4.1"); 4.6" to 4.9" (3.5" to 4.1") **helps** | 1.32 / 1.27 | yes |
| Winter Park | **Reads low** | 1.91 / 1.61 | 1.75, 1.51 to 1.99 | 2.00 / 1.95, 1.97 (1.72 to 2.22) | 1.75 | 10.9" to 8.2" (7.6" to 5.4"); 5.2" to 4.6" (4.1" to 3.7") **helps** | 1.73 / 1.67 | yes |
| Steamboat | **Reads low** | 1.39 / 1.30 | 1.35, 1.20 to 1.49 | 1.46 / 1.35, 1.41 (1.26 to 1.55) | 1.35 | 6.8" to 5.6" (4.7" to 3.9"); 5.1" to 4.7" (4.2" to 3.6") **helps** | 1.28 / 1.17 | no |

## Beside, no verdict

| Resort | Winter | Runs of 3"+ | Next-morning totals: map / reported | R by morning, 1 to 5 | Storm R by Kuchera's ratio | Utah's ratio, average | R, December to March | R, runs of 6"+ |
|---|---|---|---|---|---|---|---|---|
| Copper Mountain | 2024-25 | 84 | 137" / 251" | 1.84 / 1.79 / 1.89 / 2.04 / 1.84 | 1.39 | 14.2 | 1.85 | 1.90 |
| Copper Mountain | 2025-26 | 64 | 95" / 160" | 1.69 / 1.54 / 1.61 / 1.71 / 1.83 | 1.03 | 12.8 | 1.69 | 1.32 |
| Arapahoe Basin | 2024-25 | 91 | 157" / 214" | 1.37 / 1.34 / 1.50 / 1.61 / 1.49 | 1.02 | 14.1 | 1.49 | 1.44 |
| Arapahoe Basin | 2025-26 | 67 | 109" / 145" | 1.33 / 1.35 / 1.40 / 1.51 / 1.66 | 0.81 | 12.4 | 1.41 | 1.18 |
| Winter Park | 2024-25 | 86 | 156" / 301" | 1.93 / 1.91 / 2.10 / 2.13 / 1.96 | 1.45 | 13.9 | 2.09 | 1.84 |
| Winter Park | 2025-26 | 62 | 98" / 182" | 1.86 / 1.98 / 1.73 / 2.19 / 2.03 | 1.26 | 12.6 | 1.89 | 1.45 |
| Steamboat | 2024-25 | 93 | 199" / 283" | 1.42 / 1.41 / 1.46 / 1.50 / 1.54 | 1.00 | 13.6 | 1.47 | 1.40 |
| Steamboat | 2025-26 | 74 | 135" / 178" | 1.32 / 1.35 / 1.24 / 1.31 / 1.58 | 0.93 | 12.2 | 1.41 | 1.27 |

**This fall, on the model version now live** (reports of Nov 14 to Dec 15 2026; one month, no verdict)

| Resort | Mornings with a report | R, mornings 1 to 5 | Runs of 3"+ | Storm R |
|---|---|---|---|---|
| Copper Mountain | 32 | 1.48 | 19 | 1.31 |
| Arapahoe Basin | 30 | 1.61 | 17 | 1.32 |
| Winter Park | 32 | 1.96 | 16 | 1.54 |
| Steamboat | 24 | 1.78 | 19 | 1.61 |
