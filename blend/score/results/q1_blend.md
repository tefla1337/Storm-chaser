# Question 1: the Blend from NOAA's archive (07z run, 6 h totals), six seasons

Daily forecast water = the four 6 h totals ending at the synoptic hour nearest the observation day's end and the three before it (SNOTEL day: 06Z to 06Z, offset -2 h; Alta-Collins stake: 12Z to 12Z, offset +1 h). Lead N = the run of day S-N. "Blend" below is this NOAA series, not Open-Meteo's. Cells under 20 site-days are marked **thin**.

Core seasons present: 2020-21, 2021-22, 2022-23, 2023-24, 2024-25, 2025-26; **missing (not pulled, not empty): none**.

Alta-Collins stake: 04:00 MST to 04:00 MST is assumed all season; not confirmed whether Alta keeps 04:00 on standard time after the March clock change (research-data clocks/CLOCKS.md).

### Observed water given the forecast (binned by forecast daily water, inches)

Days are picked by what the model said, not by what fell. Bin edges fixed before any result; an edge value belongs to the higher bin. A site with two gauges counts once a day (the gauges' mean).

#### Blend, lead 1

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2600: mean 0.05, median 0.00 [0.00, 0.10] | n=560: mean 0.04, median 0.00 [0.00, 0.05] |
| Colorado | calendar day | 0.10–0.25 | n=597: mean 0.15, median 0.10 [0.00, 0.20] | n=113: mean 0.15, median 0.10 [0.00, 0.25] |
| Colorado | calendar day | 0.25–0.50 | n=392: mean 0.29, median 0.25 [0.10, 0.40] | n=57: mean 0.30, median 0.20 [0.10, 0.45] |
| Colorado | calendar day | 0.50–1.00 | n=186: mean 0.59, median 0.50 [0.30, 0.78] | n=26: mean 0.69, median 0.70 [0.41, 0.97] |
| Colorado | calendar day | >= 1.00 | n=25: mean 1.21, median 1.05 [0.80, 1.70] | n=4 **thin**: mean 1.23, median 1.10 [0.85, 1.48] |
| Jackson | calendar day | < 0.10 | n=939: mean 0.05, median 0.00 [0.00, 0.10] | n=161: mean 0.04, median 0.00 [0.00, 0.00] |
| Jackson | calendar day | 0.10–0.25 | n=229: mean 0.16, median 0.10 [0.00, 0.20] | n=25: mean 0.16, median 0.10 [0.10, 0.20] |
| Jackson | calendar day | 0.25–0.50 | n=194: mean 0.28, median 0.20 [0.10, 0.40] | n=25: mean 0.21, median 0.20 [0.10, 0.30] |
| Jackson | calendar day | 0.50–1.00 | n=139: mean 0.53, median 0.50 [0.30, 0.70] | n=28: mean 0.50, median 0.45 [0.30, 0.70] |
| Jackson | calendar day | >= 1.00 | n=19 **thin**: mean 0.98, median 1.00 [0.80, 1.10] | n=7 **thin**: mean 1.14, median 1.00 [0.85, 1.40] |
| Utah | calendar day | < 0.10 | n=477: mean 0.05, median 0.00 [0.00, 0.05] | n=108: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=72: mean 0.18, median 0.10 [0.00, 0.30] | n=10 **thin**: mean 0.18, median 0.18 [0.10, 0.24] |
| Utah | calendar day | 0.25–0.50 | n=86: mean 0.38, median 0.35 [0.20, 0.50] | n=8 **thin**: mean 0.32, median 0.28 [0.08, 0.50] |
| Utah | calendar day | 0.50–1.00 | n=75: mean 0.66, median 0.60 [0.45, 0.85] | n=15 **thin**: mean 0.56, median 0.65 [0.33, 0.90] |
| Utah | calendar day | >= 1.00 | n=50: mean 1.14, median 1.10 [0.90, 1.35] | n=11 **thin**: mean 1.31, median 1.15 [0.93, 1.50] |
| Utah | stake, 04 MST | < 0.10 | n=479: mean 0.03, median 0.00 [0.00, 0.01] | n=107: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=83: mean 0.26, median 0.21 [0.11, 0.35] | n=12 **thin**: mean 0.17, median 0.14 [0.05, 0.21] |
| Utah | stake, 04 MST | 0.25–0.50 | n=84: mean 0.47, median 0.43 [0.28, 0.65] | n=6 **thin**: mean 0.30, median 0.22 [0.10, 0.40] |
| Utah | stake, 04 MST | 0.50–1.00 | n=68: mean 0.90, median 0.88 [0.56, 1.19] | n=17 **thin**: mean 0.67, median 0.70 [0.40, 0.93] |
| Utah | stake, 04 MST | >= 1.00 | n=45: mean 1.49, median 1.42 [1.05, 1.84] | n=10 **thin**: mean 1.57, median 1.58 [1.08, 2.08] |

#### Blend, lead 2

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2675: mean 0.06, median 0.00 [0.00, 0.10] | n=577: mean 0.04, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.10–0.25 | n=542: mean 0.18, median 0.10 [0.00, 0.30] | n=102: mean 0.16, median 0.10 [0.00, 0.20] |
| Colorado | calendar day | 0.25–0.50 | n=385: mean 0.28, median 0.20 [0.10, 0.40] | n=56: mean 0.31, median 0.20 [0.10, 0.45] |
| Colorado | calendar day | 0.50–1.00 | n=180: mean 0.51, median 0.40 [0.20, 0.70] | n=23: mean 0.74, median 0.70 [0.50, 1.00] |
| Colorado | calendar day | >= 1.00 | n=18 **thin**: mean 1.40, median 1.20 [0.90, 1.70] | n=2 **thin**: mean 1.35, median 1.35 [1.02, 1.68] |
| Jackson | calendar day | < 0.10 | n=1008: mean 0.05, median 0.00 [0.00, 0.10] | n=163: mean 0.04, median 0.00 [0.00, 0.00] |
| Jackson | calendar day | 0.10–0.25 | n=204: mean 0.22, median 0.20 [0.10, 0.30] | n=27: mean 0.19, median 0.20 [0.10, 0.30] |
| Jackson | calendar day | 0.25–0.50 | n=182: mean 0.31, median 0.30 [0.10, 0.50] | n=28: mean 0.27, median 0.20 [0.10, 0.43] |
| Jackson | calendar day | 0.50–1.00 | n=113: mean 0.53, median 0.50 [0.30, 0.70] | n=27: mean 0.66, median 0.60 [0.35, 0.90] |
| Jackson | calendar day | >= 1.00 | n=13 **thin**: mean 0.91, median 1.10 [0.80, 1.10] | n=1 **thin**: mean 0.80, median 0.80 [0.80, 0.80] |
| Utah | calendar day | < 0.10 | n=508: mean 0.06, median 0.00 [0.00, 0.10] | n=105: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=64: mean 0.23, median 0.20 [0.09, 0.40] | n=13 **thin**: mean 0.13, median 0.05 [0.00, 0.20] |
| Utah | calendar day | 0.25–0.50 | n=71: mean 0.46, median 0.45 [0.20, 0.60] | n=11 **thin**: mean 0.37, median 0.25 [0.12, 0.60] |
| Utah | calendar day | 0.50–1.00 | n=79: mean 0.70, median 0.55 [0.35, 1.00] | n=16 **thin**: mean 0.76, median 0.78 [0.36, 0.90] |
| Utah | calendar day | >= 1.00 | n=38: mean 1.10, median 1.10 [0.86, 1.35] | n=7 **thin**: mean 1.32, median 1.15 [0.98, 1.35] |
| Utah | stake, 04 MST | < 0.10 | n=497: mean 0.05, median 0.00 [0.00, 0.03] | n=104: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=81: mean 0.35, median 0.30 [0.10, 0.50] | n=12 **thin**: mean 0.16, median 0.08 [0.04, 0.16] |
| Utah | stake, 04 MST | 0.25–0.50 | n=73: mean 0.45, median 0.37 [0.20, 0.61] | n=13 **thin**: mean 0.26, median 0.21 [0.06, 0.25] |
| Utah | stake, 04 MST | 0.50–1.00 | n=71: mean 1.03, median 0.90 [0.66, 1.34] | n=15 **thin**: mean 0.87, median 0.83 [0.58, 1.07] |
| Utah | stake, 04 MST | >= 1.00 | n=37: mean 1.33, median 1.29 [1.01, 1.60] | n=8 **thin**: mean 1.59, median 1.44 [1.12, 2.25] |

#### Blend, lead 3

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2718: mean 0.07, median 0.00 [0.00, 0.10] | n=571: mean 0.05, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.10–0.25 | n=507: mean 0.18, median 0.10 [0.00, 0.30] | n=102: mean 0.15, median 0.10 [0.00, 0.20] |
| Colorado | calendar day | 0.25–0.50 | n=376: mean 0.29, median 0.20 [0.09, 0.40] | n=67: mean 0.34, median 0.20 [0.10, 0.50] |
| Colorado | calendar day | 0.50–1.00 | n=181: mean 0.47, median 0.30 [0.10, 0.60] | n=20: mean 0.65, median 0.65 [0.20, 0.85] |
| Colorado | calendar day | >= 1.00 | n=18 **thin**: mean 0.87, median 0.65 [0.50, 1.15] | none |
| Jackson | calendar day | < 0.10 | n=1034: mean 0.06, median 0.00 [0.00, 0.10] | n=164: mean 0.05, median 0.00 [0.00, 0.10] |
| Jackson | calendar day | 0.10–0.25 | n=194: mean 0.20, median 0.20 [0.10, 0.30] | n=39: mean 0.14, median 0.10 [0.00, 0.20] |
| Jackson | calendar day | 0.25–0.50 | n=180: mean 0.37, median 0.30 [0.10, 0.50] | n=20: mean 0.32, median 0.30 [0.18, 0.43] |
| Jackson | calendar day | 0.50–1.00 | n=103: mean 0.49, median 0.40 [0.30, 0.70] | n=23: mean 0.76, median 0.70 [0.50, 0.90] |
| Jackson | calendar day | >= 1.00 | n=9 **thin**: mean 0.78, median 0.90 [0.40, 1.10] | none |
| Utah | calendar day | < 0.10 | n=507: mean 0.07, median 0.00 [0.00, 0.10] | n=99: mean 0.02, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=83: mean 0.26, median 0.20 [0.05, 0.40] | n=11 **thin**: mean 0.24, median 0.05 [0.00, 0.28] |
| Utah | calendar day | 0.25–0.50 | n=65: mean 0.52, median 0.45 [0.20, 0.70] | n=23: mean 0.34, median 0.10 [0.00, 0.38] |
| Utah | calendar day | 0.50–1.00 | n=75: mean 0.68, median 0.55 [0.33, 0.93] | n=13 **thin**: mean 0.72, median 0.80 [0.65, 0.90] |
| Utah | calendar day | >= 1.00 | n=30: mean 1.13, median 1.15 [0.90, 1.35] | n=6 **thin**: mean 1.21, median 1.10 [0.90, 1.19] |
| Utah | stake, 04 MST | < 0.10 | n=498: mean 0.06, median 0.00 [0.00, 0.04] | n=102: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=84: mean 0.34, median 0.24 [0.10, 0.47] | n=6 **thin**: mean 0.10, median 0.07 [0.04, 0.18] |
| Utah | stake, 04 MST | 0.25–0.50 | n=77: mean 0.58, median 0.47 [0.23, 0.81] | n=23: mean 0.34, median 0.13 [0.05, 0.70] |
| Utah | stake, 04 MST | 0.50–1.00 | n=67: mean 0.92, median 0.83 [0.51, 1.23] | n=16 **thin**: mean 1.01, median 0.94 [0.44, 1.36] |
| Utah | stake, 04 MST | >= 1.00 | n=33: mean 1.33, median 1.28 [1.01, 1.54] | n=5 **thin**: mean 1.24, median 1.18 [0.51, 1.60] |

#### Blend, lead 4

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2720: mean 0.07, median 0.00 [0.00, 0.10] | n=569: mean 0.05, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.10–0.25 | n=512: mean 0.19, median 0.10 [0.00, 0.30] | n=102: mean 0.13, median 0.10 [0.00, 0.20] |
| Colorado | calendar day | 0.25–0.50 | n=380: mean 0.26, median 0.15 [0.05, 0.40] | n=73: mean 0.36, median 0.20 [0.10, 0.50] |
| Colorado | calendar day | 0.50–1.00 | n=173: mean 0.49, median 0.30 [0.20, 0.60] | n=14 **thin**: mean 0.44, median 0.40 [0.12, 0.67] |
| Colorado | calendar day | >= 1.00 | n=15 **thin**: mean 0.57, median 0.50 [0.10, 0.75] | n=2 **thin**: mean 1.50, median 1.50 [1.25, 1.75] |
| Jackson | calendar day | < 0.10 | n=1018: mean 0.06, median 0.00 [0.00, 0.10] | n=163: mean 0.05, median 0.00 [0.00, 0.10] |
| Jackson | calendar day | 0.10–0.25 | n=214: mean 0.22, median 0.20 [0.10, 0.30] | n=26: mean 0.11, median 0.10 [0.00, 0.20] |
| Jackson | calendar day | 0.25–0.50 | n=176: mean 0.34, median 0.30 [0.10, 0.50] | n=40: mean 0.36, median 0.25 [0.10, 0.53] |
| Jackson | calendar day | 0.50–1.00 | n=101: mean 0.43, median 0.40 [0.10, 0.60] | n=17 **thin**: mean 0.68, median 0.70 [0.50, 0.90] |
| Jackson | calendar day | >= 1.00 | n=11 **thin**: mean 0.82, median 0.90 [0.50, 1.10] | none |
| Utah | calendar day | < 0.10 | n=501: mean 0.08, median 0.00 [0.00, 0.10] | n=98: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=79: mean 0.22, median 0.10 [0.05, 0.35] | n=15 **thin**: mean 0.37, median 0.10 [0.05, 0.60] |
| Utah | calendar day | 0.25–0.50 | n=73: mean 0.48, median 0.40 [0.15, 0.75] | n=21: mean 0.43, median 0.20 [0.05, 0.75] |
| Utah | calendar day | 0.50–1.00 | n=76: mean 0.66, median 0.60 [0.35, 0.91] | n=15 **thin**: mean 0.59, median 0.45 [0.25, 0.88] |
| Utah | calendar day | >= 1.00 | n=31: mean 1.07, median 1.10 [0.53, 1.43] | n=3 **thin**: mean 1.35, median 1.05 [0.73, 1.83] |
| Utah | stake, 04 MST | < 0.10 | n=500: mean 0.08, median 0.00 [0.00, 0.05] | n=100: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=86: mean 0.36, median 0.27 [0.07, 0.47] | n=14 **thin**: mean 0.28, median 0.05 [0.03, 0.23] |
| Utah | stake, 04 MST | 0.25–0.50 | n=72: mean 0.52, median 0.40 [0.17, 0.74] | n=19 **thin**: mean 0.64, median 0.25 [0.08, 0.93] |
| Utah | stake, 04 MST | 0.50–1.00 | n=70: mean 0.87, median 0.84 [0.44, 1.17] | n=16 **thin**: mean 0.62, median 0.54 [0.25, 0.95] |
| Utah | stake, 04 MST | >= 1.00 | n=31: mean 1.28, median 1.30 [0.96, 1.61] | n=3 **thin**: mean 1.44, median 1.30 [0.91, 1.90] |

#### Blend, lead 5

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2710: mean 0.08, median 0.00 [0.00, 0.10] | n=570: mean 0.06, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.10–0.25 | n=553: mean 0.18, median 0.10 [0.00, 0.20] | n=107: mean 0.16, median 0.10 [0.00, 0.20] |
| Colorado | calendar day | 0.25–0.50 | n=373: mean 0.29, median 0.20 [0.05, 0.40] | n=63: mean 0.27, median 0.15 [0.00, 0.35] |
| Colorado | calendar day | 0.50–1.00 | n=155: mean 0.40, median 0.30 [0.10, 0.60] | n=20: mean 0.51, median 0.32 [0.18, 0.72] |
| Colorado | calendar day | >= 1.00 | n=9 **thin**: mean 0.52, median 0.50 [0.10, 0.60] | none |
| Jackson | calendar day | < 0.10 | n=1013: mean 0.07, median 0.00 [0.00, 0.10] | n=154: mean 0.06, median 0.00 [0.00, 0.10] |
| Jackson | calendar day | 0.10–0.25 | n=225: mean 0.24, median 0.20 [0.10, 0.30] | n=31: mean 0.16, median 0.10 [0.00, 0.20] |
| Jackson | calendar day | 0.25–0.50 | n=179: mean 0.30, median 0.20 [0.10, 0.50] | n=42: mean 0.25, median 0.20 [0.03, 0.38] |
| Jackson | calendar day | 0.50–1.00 | n=94: mean 0.45, median 0.40 [0.12, 0.60] | n=18 **thin**: mean 0.67, median 0.55 [0.40, 0.80] |
| Jackson | calendar day | >= 1.00 | n=9 **thin**: mean 0.64, median 0.70 [0.40, 0.80] | n=1 **thin**: mean 1.20, median 1.20 [1.20, 1.20] |
| Utah | calendar day | < 0.10 | n=497: mean 0.08, median 0.00 [0.00, 0.10] | n=94: mean 0.02, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=83: mean 0.26, median 0.10 [0.03, 0.40] | n=19 **thin**: mean 0.14, median 0.05 [0.00, 0.12] |
| Utah | calendar day | 0.25–0.50 | n=72: mean 0.53, median 0.40 [0.20, 0.80] | n=19 **thin**: mean 0.63, median 0.65 [0.08, 0.90] |
| Utah | calendar day | 0.50–1.00 | n=73: mean 0.57, median 0.45 [0.20, 0.80] | n=15 **thin**: mean 0.57, median 0.40 [0.20, 0.73] |
| Utah | calendar day | >= 1.00 | n=35: mean 0.94, median 0.90 [0.45, 1.35] | n=5 **thin**: mean 0.67, median 0.90 [0.25, 1.05] |
| Utah | stake, 04 MST | < 0.10 | n=493: mean 0.09, median 0.00 [0.00, 0.07] | n=90: mean 0.01, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=86: mean 0.30, median 0.15 [0.02, 0.35] | n=22: mean 0.40, median 0.07 [0.00, 0.62] |
| Utah | stake, 04 MST | 0.25–0.50 | n=81: mean 0.52, median 0.43 [0.20, 0.69] | n=19 **thin**: mean 0.44, median 0.18 [0.03, 0.89] |
| Utah | stake, 04 MST | 0.50–1.00 | n=68: mean 0.84, median 0.81 [0.30, 1.25] | n=16 **thin**: mean 0.64, median 0.43 [0.20, 0.77] |
| Utah | stake, 04 MST | >= 1.00 | n=31: mean 1.17, median 1.18 [0.79, 1.48] | n=5 **thin**: mean 0.82, median 0.93 [0.51, 1.28] |

#### Blend, lead 6

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2749: mean 0.08, median 0.00 [0.00, 0.10] | n=554: mean 0.07, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.10–0.25 | n=546: mean 0.19, median 0.10 [0.00, 0.30] | n=119: mean 0.12, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.25–0.50 | n=351: mean 0.27, median 0.15 [0.05, 0.30] | n=73: mean 0.28, median 0.20 [0.05, 0.40] |
| Colorado | calendar day | 0.50–1.00 | n=146: mean 0.37, median 0.28 [0.10, 0.50] | n=13 **thin**: mean 0.45, median 0.50 [0.20, 0.70] |
| Colorado | calendar day | >= 1.00 | n=8 **thin**: mean 0.39, median 0.30 [0.10, 0.57] | n=1 **thin**: mean 1.30, median 1.30 [1.30, 1.30] |
| Jackson | calendar day | < 0.10 | n=1009: mean 0.08, median 0.00 [0.00, 0.10] | n=151: mean 0.06, median 0.00 [0.00, 0.10] |
| Jackson | calendar day | 0.10–0.25 | n=211: mean 0.23, median 0.20 [0.00, 0.30] | n=40: mean 0.19, median 0.10 [0.00, 0.23] |
| Jackson | calendar day | 0.25–0.50 | n=190: mean 0.23, median 0.20 [0.00, 0.40] | n=42: mean 0.31, median 0.15 [0.00, 0.47] |
| Jackson | calendar day | 0.50–1.00 | n=108: mean 0.45, median 0.35 [0.10, 0.70] | n=13 **thin**: mean 0.59, median 0.50 [0.30, 0.80] |
| Jackson | calendar day | >= 1.00 | n=2 **thin**: mean 0.85, median 0.85 [0.77, 0.93] | none |
| Utah | calendar day | < 0.10 | n=502: mean 0.09, median 0.00 [0.00, 0.10] | n=96: mean 0.05, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=71: mean 0.32, median 0.20 [0.00, 0.47] | n=13 **thin**: mean 0.15, median 0.10 [0.00, 0.10] |
| Utah | calendar day | 0.25–0.50 | n=84: mean 0.41, median 0.30 [0.10, 0.66] | n=19 **thin**: mean 0.46, median 0.15 [0.05, 0.80] |
| Utah | calendar day | 0.50–1.00 | n=80: mean 0.65, median 0.50 [0.25, 0.90] | n=19 **thin**: mean 0.48, median 0.25 [0.00, 0.65] |
| Utah | calendar day | >= 1.00 | n=23: mean 0.87, median 0.90 [0.38, 1.18] | n=5 **thin**: mean 0.77, median 0.85 [0.80, 0.90] |
| Utah | stake, 04 MST | < 0.10 | n=491: mean 0.10, median 0.00 [0.00, 0.06] | n=95: mean 0.07, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=87: mean 0.36, median 0.22 [0.07, 0.47] | n=18 **thin**: mean 0.24, median 0.04 [0.00, 0.23] |
| Utah | stake, 04 MST | 0.25–0.50 | n=80: mean 0.52, median 0.33 [0.10, 0.76] | n=15 **thin**: mean 0.31, median 0.06 [0.00, 0.22] |
| Utah | stake, 04 MST | 0.50–1.00 | n=79: mean 0.79, median 0.77 [0.27, 1.23] | n=19 **thin**: mean 0.66, median 0.51 [0.07, 0.88] |
| Utah | stake, 04 MST | >= 1.00 | n=22: mean 1.10, median 1.01 [0.62, 1.68] | n=5 **thin**: mean 0.66, median 0.76 [0.25, 0.95] |

#### Blend, lead 7

| region | clock | forecast bin | before 2025-26 | 2025-26 (stress test) |
|---|---|---|---|---|
| Colorado | calendar day | < 0.10 | n=2735: mean 0.08, median 0.00 [0.00, 0.10] | n=555: mean 0.07, median 0.00 [0.00, 0.10] |
| Colorado | calendar day | 0.10–0.25 | n=587: mean 0.19, median 0.10 [0.00, 0.28] | n=124: mean 0.15, median 0.10 [0.00, 0.20] |
| Colorado | calendar day | 0.25–0.50 | n=349: mean 0.26, median 0.15 [0.00, 0.30] | n=69: mean 0.27, median 0.10 [0.00, 0.40] |
| Colorado | calendar day | 0.50–1.00 | n=123: mean 0.36, median 0.20 [0.10, 0.50] | n=12 **thin**: mean 0.27, median 0.20 [0.00, 0.60] |
| Colorado | calendar day | >= 1.00 | n=6 **thin**: mean 0.70, median 0.80 [0.23, 1.00] | none |
| Jackson | calendar day | < 0.10 | n=1011: mean 0.09, median 0.00 [0.00, 0.10] | n=147: mean 0.08, median 0.00 [0.00, 0.10] |
| Jackson | calendar day | 0.10–0.25 | n=214: mean 0.19, median 0.10 [0.00, 0.30] | n=52: mean 0.16, median 0.10 [0.00, 0.20] |
| Jackson | calendar day | 0.25–0.50 | n=177: mean 0.26, median 0.20 [0.00, 0.40] | n=37: mean 0.30, median 0.10 [0.00, 0.40] |
| Jackson | calendar day | 0.50–1.00 | n=110: mean 0.38, median 0.30 [0.10, 0.50] | n=10 **thin**: mean 0.66, median 0.60 [0.43, 0.78] |
| Jackson | calendar day | >= 1.00 | n=8 **thin**: mean 0.49, median 0.40 [0.10, 0.77] | none |
| Utah | calendar day | < 0.10 | n=502: mean 0.09, median 0.00 [0.00, 0.10] | n=90: mean 0.06, median 0.00 [0.00, 0.00] |
| Utah | calendar day | 0.10–0.25 | n=74: mean 0.33, median 0.20 [0.05, 0.40] | n=15 **thin**: mean 0.43, median 0.10 [0.00, 0.62] |
| Utah | calendar day | 0.25–0.50 | n=79: mean 0.44, median 0.30 [0.10, 0.68] | n=20: mean 0.23, median 0.08 [0.00, 0.33] |
| Utah | calendar day | 0.50–1.00 | n=72: mean 0.65, median 0.47 [0.25, 0.86] | n=25: mean 0.45, median 0.20 [0.00, 0.80] |
| Utah | calendar day | >= 1.00 | n=33: mean 0.61, median 0.45 [0.25, 0.90] | n=2 **thin**: mean 0.57, median 0.57 [0.41, 0.74] |
| Utah | stake, 04 MST | < 0.10 | n=487: mean 0.11, median 0.00 [0.00, 0.08] | n=89: mean 0.07, median 0.00 [0.00, 0.00] |
| Utah | stake, 04 MST | 0.10–0.25 | n=102: mean 0.35, median 0.20 [0.04, 0.40] | n=20: mean 0.24, median 0.03 [0.00, 0.10] |
| Utah | stake, 04 MST | 0.25–0.50 | n=63: mean 0.55, median 0.35 [0.14, 0.86] | n=20: mean 0.40, median 0.07 [0.00, 0.79] |
| Utah | stake, 04 MST | 0.50–1.00 | n=72: mean 0.73, median 0.64 [0.21, 1.18] | n=20: mean 0.57, median 0.43 [0.02, 0.85] |
| Utah | stake, 04 MST | >= 1.00 | n=35: mean 0.83, median 0.77 [0.29, 1.21] | n=3 **thin**: mean 0.51, median 0.15 [0.12, 0.73] |


### By site, lead and season (all days, and the two storm-day flags)

| model | series | lead | season | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| Blend | Alta-Collins (stake) | 1 | 2020-21 | n=151: obs 0.19, fc 0.13, err mean -0.056, median +0.000 [-0.060, +0.000] | n=34: obs 0.70, fc 0.44, err mean -0.258, median -0.260 [-0.435, -0.035] | n=40: obs 0.61, fc 0.39, err mean -0.223, median -0.190 [-0.390, -0.012] |
| Blend | Alta-Collins (stake) | 1 | 2021-22 | n=151: obs 0.19, fc 0.14, err mean -0.054, median +0.000 [-0.040, +0.000] | n=34: obs 0.77, fc 0.51, err mean -0.254, median -0.235 [-0.392, -0.068] | n=32: obs 0.78, fc 0.54, err mean -0.238, median -0.225 [-0.410, -0.025] |
| Blend | Alta-Collins (stake) | 1 | 2022-23 | n=152: obs 0.37, fc 0.30, err mean -0.061, median +0.000 [-0.143, +0.000] | n=61: obs 0.84, fc 0.69, err mean -0.146, median -0.160 [-0.360, +0.070] | n=70: obs 0.75, fc 0.63, err mean -0.126, median -0.120 [-0.293, +0.065] |
| Blend | Alta-Collins (stake) | 1 | 2023-24 | n=153: obs 0.34, fc 0.27, err mean -0.072, median +0.000 [-0.110, +0.000] | n=59: obs 0.84, fc 0.67, err mean -0.176, median -0.160 [-0.395, +0.040] | n=62: obs 0.80, fc 0.63, err mean -0.170, median -0.145 [-0.348, +0.037] |
| Blend | Alta-Collins (stake) | 1 | 2024-25 | n=152: obs 0.27, fc 0.23, err mean -0.043, median +0.000 [-0.045, +0.022] | n=45: obs 0.85, fc 0.65, err mean -0.198, median -0.230 [-0.410, +0.050] | n=47: obs 0.81, fc 0.62, err mean -0.190, median -0.170 [-0.405, +0.055] |
| Blend | Alta-Collins (stake) | 1 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.20, err mean -0.013, median +0.000 [+0.000, +0.000] | n=30: obs 0.99, fc 0.83, err mean -0.158, median -0.185 [-0.373, +0.047] | n=28: obs 1.00, fc 0.84, err mean -0.166, median -0.185 [-0.390, +0.077] |
| Blend | Alta-Collins (stake) | 2 | 2020-21 | n=151: obs 0.19, fc 0.10, err mean -0.083, median +0.000 [-0.095, +0.000] | n=34: obs 0.70, fc 0.35, err mean -0.344, median -0.310 [-0.510, -0.102] | n=41: obs 0.60, fc 0.32, err mean -0.284, median -0.200 [-0.470, -0.090] |
| Blend | Alta-Collins (stake) | 2 | 2021-22 | n=151: obs 0.19, fc 0.10, err mean -0.092, median +0.000 [-0.090, +0.000] | n=34: obs 0.77, fc 0.37, err mean -0.399, median -0.315 [-0.425, -0.230] | n=32: obs 0.78, fc 0.41, err mean -0.376, median -0.315 [-0.455, -0.168] |
| Blend | Alta-Collins (stake) | 2 | 2022-23 | n=152: obs 0.37, fc 0.27, err mean -0.098, median +0.000 [-0.190, +0.000] | n=61: obs 0.84, fc 0.60, err mean -0.239, median -0.210 [-0.400, +0.010] | n=70: obs 0.75, fc 0.54, err mean -0.210, median -0.190 [-0.378, +0.005] |
| Blend | Alta-Collins (stake) | 2 | 2023-24 | n=153: obs 0.34, fc 0.24, err mean -0.100, median +0.000 [-0.150, +0.000] | n=59: obs 0.84, fc 0.59, err mean -0.250, median -0.190 [-0.470, -0.030] | n=62: obs 0.80, fc 0.56, err mean -0.240, median -0.175 [-0.443, -0.040] |
| Blend | Alta-Collins (stake) | 2 | 2024-25 | n=152: obs 0.27, fc 0.21, err mean -0.062, median +0.000 [-0.095, +0.000] | n=45: obs 0.85, fc 0.54, err mean -0.304, median -0.270 [-0.460, -0.140] | n=47: obs 0.81, fc 0.54, err mean -0.273, median -0.270 [-0.425, -0.060] |
| Blend | Alta-Collins (stake) | 2 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.18, err mean -0.028, median +0.000 [+0.000, +0.010] | n=30: obs 0.99, fc 0.73, err mean -0.257, median -0.195 [-0.410, +0.018] | n=28: obs 1.00, fc 0.73, err mean -0.271, median -0.195 [-0.448, +0.025] |
| Blend | Alta-Collins (stake) | 3 | 2020-21 | n=151: obs 0.19, fc 0.10, err mean -0.090, median +0.000 [-0.100, +0.000] | n=34: obs 0.70, fc 0.28, err mean -0.414, median -0.360 [-0.608, -0.220] | n=41: obs 0.60, fc 0.27, err mean -0.338, median -0.290 [-0.500, -0.050] |
| Blend | Alta-Collins (stake) | 3 | 2021-22 | n=151: obs 0.19, fc 0.09, err mean -0.101, median +0.000 [-0.090, +0.000] | n=34: obs 0.77, fc 0.32, err mean -0.443, median -0.295 [-0.575, -0.210] | n=32: obs 0.78, fc 0.35, err mean -0.436, median -0.315 [-0.625, -0.152] |
| Blend | Alta-Collins (stake) | 3 | 2022-23 | n=152: obs 0.37, fc 0.25, err mean -0.115, median +0.000 [-0.212, +0.000] | n=61: obs 0.84, fc 0.56, err mean -0.279, median -0.260 [-0.400, +0.040] | n=70: obs 0.75, fc 0.50, err mean -0.250, median -0.220 [-0.390, -0.032] |
| Blend | Alta-Collins (stake) | 3 | 2023-24 | n=153: obs 0.34, fc 0.24, err mean -0.100, median +0.000 [-0.150, +0.000] | n=59: obs 0.84, fc 0.60, err mean -0.248, median -0.210 [-0.360, +0.015] | n=62: obs 0.80, fc 0.57, err mean -0.230, median -0.175 [-0.350, +0.005] |
| Blend | Alta-Collins (stake) | 3 | 2024-25 | n=152: obs 0.27, fc 0.22, err mean -0.052, median +0.000 [-0.100, +0.012] | n=45: obs 0.85, fc 0.55, err mean -0.298, median -0.290 [-0.460, -0.100] | n=47: obs 0.81, fc 0.53, err mean -0.281, median -0.280 [-0.445, +0.000] |
| Blend | Alta-Collins (stake) | 3 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.18, err mean -0.034, median +0.000 [+0.000, +0.020] | n=30: obs 0.99, fc 0.65, err mean -0.338, median -0.295 [-0.608, -0.000] | n=28: obs 1.00, fc 0.62, err mean -0.388, median -0.315 [-0.625, +0.005] |
| Blend | Alta-Collins (stake) | 4 | 2020-21 | n=151: obs 0.19, fc 0.10, err mean -0.090, median +0.000 [-0.120, +0.000] | n=34: obs 0.70, fc 0.29, err mean -0.406, median -0.365 [-0.565, -0.188] | n=41: obs 0.60, fc 0.27, err mean -0.332, median -0.270 [-0.510, -0.120] |
| Blend | Alta-Collins (stake) | 4 | 2021-22 | n=151: obs 0.19, fc 0.08, err mean -0.112, median +0.000 [-0.115, +0.000] | n=34: obs 0.77, fc 0.27, err mean -0.495, median -0.330 [-0.660, -0.190] | n=32: obs 0.78, fc 0.29, err mean -0.493, median -0.355 [-0.675, -0.138] |
| Blend | Alta-Collins (stake) | 4 | 2022-23 | n=152: obs 0.37, fc 0.27, err mean -0.098, median +0.000 [-0.203, +0.000] | n=61: obs 0.84, fc 0.56, err mean -0.285, median -0.280 [-0.480, +0.060] | n=70: obs 0.75, fc 0.50, err mean -0.253, median -0.210 [-0.445, -0.010] |
| Blend | Alta-Collins (stake) | 4 | 2023-24 | n=153: obs 0.34, fc 0.23, err mean -0.106, median +0.000 [-0.120, +0.000] | n=59: obs 0.84, fc 0.56, err mean -0.285, median -0.230 [-0.555, -0.030] | n=62: obs 0.80, fc 0.53, err mean -0.269, median -0.170 [-0.503, -0.033] |
| Blend | Alta-Collins (stake) | 4 | 2024-25 | n=152: obs 0.27, fc 0.23, err mean -0.042, median +0.000 [-0.105, +0.023] | n=45: obs 0.85, fc 0.56, err mean -0.290, median -0.270 [-0.440, -0.100] | n=47: obs 0.81, fc 0.55, err mean -0.263, median -0.260 [-0.415, -0.065] |
| Blend | Alta-Collins (stake) | 4 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.17, err mean -0.039, median +0.000 [+0.000, +0.040] | n=30: obs 0.99, fc 0.59, err mean -0.401, median -0.380 [-0.647, +0.147] | n=28: obs 1.00, fc 0.56, err mean -0.448, median -0.435 [-0.690, -0.010] |
| Blend | Alta-Collins (stake) | 5 | 2020-21 | n=151: obs 0.18, fc 0.09, err mean -0.097, median +0.000 [-0.135, +0.000] | n=33: obs 0.71, fc 0.25, err mean -0.456, median -0.360 [-0.730, -0.230] | n=40: obs 0.61, fc 0.24, err mean -0.370, median -0.295 [-0.590, -0.150] |
| Blend | Alta-Collins (stake) | 5 | 2021-22 | n=151: obs 0.19, fc 0.06, err mean -0.133, median +0.000 [-0.125, +0.000] | n=34: obs 0.77, fc 0.21, err mean -0.552, median -0.370 [-0.743, -0.260] | n=32: obs 0.78, fc 0.23, err mean -0.555, median -0.410 [-0.777, -0.197] |
| Blend | Alta-Collins (stake) | 5 | 2022-23 | n=152: obs 0.37, fc 0.26, err mean -0.108, median +0.000 [-0.225, +0.002] | n=61: obs 0.84, fc 0.52, err mean -0.323, median -0.280 [-0.580, -0.070] | n=70: obs 0.75, fc 0.46, err mean -0.291, median -0.245 [-0.550, -0.070] |
| Blend | Alta-Collins (stake) | 5 | 2023-24 | n=153: obs 0.34, fc 0.25, err mean -0.094, median +0.000 [-0.130, +0.030] | n=59: obs 0.84, fc 0.56, err mean -0.286, median -0.170 [-0.570, -0.045] | n=62: obs 0.80, fc 0.53, err mean -0.275, median -0.170 [-0.557, -0.043] |
| Blend | Alta-Collins (stake) | 5 | 2024-25 | n=152: obs 0.27, fc 0.23, err mean -0.046, median +0.000 [-0.090, +0.020] | n=45: obs 0.85, fc 0.50, err mean -0.344, median -0.270 [-0.480, -0.090] | n=47: obs 0.81, fc 0.51, err mean -0.304, median -0.250 [-0.475, -0.045] |
| Blend | Alta-Collins (stake) | 5 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.19, err mean -0.022, median +0.000 [+0.000, +0.070] | n=30: obs 0.99, fc 0.58, err mean -0.403, median -0.300 [-0.745, +0.198] | n=28: obs 1.00, fc 0.54, err mean -0.465, median -0.425 [-0.760, +0.080] |
| Blend | Alta-Collins (stake) | 6 | 2020-21 | n=151: obs 0.18, fc 0.07, err mean -0.116, median +0.000 [-0.145, +0.000] | n=33: obs 0.71, fc 0.17, err mean -0.544, median -0.390 [-0.830, -0.250] | n=41: obs 0.60, fc 0.16, err mean -0.449, median -0.340 [-0.720, -0.170] |
| Blend | Alta-Collins (stake) | 6 | 2021-22 | n=151: obs 0.19, fc 0.05, err mean -0.140, median +0.000 [-0.115, +0.000] | n=34: obs 0.77, fc 0.17, err mean -0.597, median -0.445 [-0.765, -0.280] | n=32: obs 0.78, fc 0.19, err mean -0.596, median -0.450 [-0.777, -0.265] |
| Blend | Alta-Collins (stake) | 6 | 2022-23 | n=152: obs 0.37, fc 0.26, err mean -0.105, median +0.000 [-0.252, +0.032] | n=61: obs 0.84, fc 0.49, err mean -0.351, median -0.340 [-0.630, -0.060] | n=70: obs 0.75, fc 0.45, err mean -0.300, median -0.290 [-0.570, +0.028] |
| Blend | Alta-Collins (stake) | 6 | 2023-24 | n=153: obs 0.34, fc 0.26, err mean -0.079, median +0.000 [-0.130, +0.030] | n=59: obs 0.84, fc 0.54, err mean -0.307, median -0.180 [-0.595, +0.020] | n=62: obs 0.80, fc 0.51, err mean -0.296, median -0.175 [-0.575, +0.020] |
| Blend | Alta-Collins (stake) | 6 | 2024-25 | n=152: obs 0.27, fc 0.23, err mean -0.046, median +0.000 [-0.098, +0.023] | n=45: obs 0.85, fc 0.48, err mean -0.368, median -0.270 [-0.570, -0.090] | n=47: obs 0.81, fc 0.47, err mean -0.336, median -0.250 [-0.550, -0.060] |
| Blend | Alta-Collins (stake) | 6 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.19, err mean -0.022, median +0.000 [+0.000, +0.100] | n=30: obs 0.99, fc 0.55, err mean -0.440, median -0.255 [-0.820, +0.125] | n=28: obs 1.00, fc 0.49, err mean -0.510, median -0.370 [-0.893, +0.102] |
| Blend | Alta-Collins (stake) | 7 | 2020-21 | n=151: obs 0.18, fc 0.07, err mean -0.107, median +0.000 [-0.150, +0.000] | n=33: obs 0.68, fc 0.14, err mean -0.539, median -0.380 [-0.860, -0.260] | n=40: obs 0.59, fc 0.13, err mean -0.457, median -0.315 [-0.735, -0.180] |
| Blend | Alta-Collins (stake) | 7 | 2021-22 | n=151: obs 0.19, fc 0.05, err mean -0.141, median +0.000 [-0.115, +0.000] | n=34: obs 0.77, fc 0.18, err mean -0.591, median -0.440 [-0.770, -0.263] | n=32: obs 0.78, fc 0.18, err mean -0.603, median -0.445 [-0.785, -0.247] |
| Blend | Alta-Collins (stake) | 7 | 2022-23 | n=152: obs 0.37, fc 0.27, err mean -0.093, median +0.000 [-0.260, +0.050] | n=61: obs 0.84, fc 0.47, err mean -0.368, median -0.370 [-0.770, -0.040] | n=70: obs 0.75, fc 0.45, err mean -0.300, median -0.295 [-0.615, +0.085] |
| Blend | Alta-Collins (stake) | 7 | 2023-24 | n=153: obs 0.34, fc 0.26, err mean -0.084, median +0.000 [-0.100, +0.059] | n=59: obs 0.84, fc 0.53, err mean -0.314, median -0.250 [-0.620, +0.015] | n=62: obs 0.80, fc 0.50, err mean -0.304, median -0.225 [-0.603, +0.018] |
| Blend | Alta-Collins (stake) | 7 | 2024-25 | n=152: obs 0.27, fc 0.25, err mean -0.029, median +0.000 [-0.080, +0.020] | n=45: obs 0.85, fc 0.48, err mean -0.366, median -0.330 [-0.590, -0.080] | n=47: obs 0.81, fc 0.46, err mean -0.351, median -0.270 [-0.570, -0.040] |
| Blend | Alta-Collins (stake) | 7 | 2025-26 (stress test) | n=152: obs 0.21, fc 0.19, err mean -0.017, median +0.000 [+0.000, +0.090] | n=30: obs 0.99, fc 0.42, err mean -0.565, median -0.455 [-0.723, -0.123] | n=28: obs 1.00, fc 0.39, err mean -0.617, median -0.545 [-0.778, -0.132] |
| Blend | Atwater (Alta) (SNOTEL) | 1 | 2022-23 | n=152: obs 0.34, fc 0.33, err mean -0.014, median +0.000 [-0.100, +0.030] | n=58: obs 0.81, fc 0.76, err mean -0.050, median -0.085 [-0.285, +0.127] | n=70: obs 0.68, fc 0.67, err mean -0.007, median -0.050 [-0.188, +0.215] |
| Blend | Atwater (Alta) (SNOTEL) | 1 | 2023-24 | n=153: obs 0.30, fc 0.28, err mean -0.018, median +0.000 [-0.100, +0.010] | n=50: obs 0.82, fc 0.72, err mean -0.105, median -0.120 [-0.322, +0.130] | n=62: obs 0.67, fc 0.64, err mean -0.032, median -0.045 [-0.240, +0.138] |
| Blend | Atwater (Alta) (SNOTEL) | 1 | 2024-25 | n=152: obs 0.25, fc 0.24, err mean -0.004, median +0.000 [-0.023, +0.030] | n=42: obs 0.81, fc 0.74, err mean -0.063, median -0.155 [-0.297, +0.075] | n=47: obs 0.71, fc 0.64, err mean -0.071, median -0.130 [-0.250, +0.085] |
| Blend | Atwater (Alta) (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.21, err mean +0.017, median +0.000 [+0.000, +0.010] | n=29: obs 0.92, fc 0.90, err mean -0.020, median -0.080 [-0.340, +0.180] | n=28: obs 0.86, fc 0.83, err mean -0.028, median -0.020 [-0.340, +0.188] |
| Blend | Atwater (Alta) (SNOTEL) | 2 | 2022-23 | n=152: obs 0.34, fc 0.28, err mean -0.064, median +0.000 [-0.132, +0.010] | n=58: obs 0.81, fc 0.64, err mean -0.171, median -0.180 [-0.410, +0.070] | n=70: obs 0.68, fc 0.56, err mean -0.118, median -0.100 [-0.300, +0.077] |
| Blend | Atwater (Alta) (SNOTEL) | 2 | 2023-24 | n=153: obs 0.30, fc 0.24, err mean -0.055, median +0.000 [-0.100, +0.010] | n=50: obs 0.82, fc 0.62, err mean -0.205, median -0.235 [-0.405, +0.017] | n=62: obs 0.67, fc 0.55, err mean -0.117, median -0.030 [-0.348, +0.120] |
| Blend | Atwater (Alta) (SNOTEL) | 2 | 2024-25 | n=152: obs 0.25, fc 0.21, err mean -0.034, median +0.000 [-0.055, +0.010] | n=42: obs 0.81, fc 0.61, err mean -0.199, median -0.255 [-0.400, +0.055] | n=47: obs 0.71, fc 0.55, err mean -0.166, median -0.160 [-0.370, +0.060] |
| Blend | Atwater (Alta) (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.18, err mean -0.007, median +0.000 [+0.000, +0.010] | n=29: obs 0.92, fc 0.75, err mean -0.165, median -0.090 [-0.290, +0.030] | n=28: obs 0.86, fc 0.69, err mean -0.166, median -0.070 [-0.282, +0.063] |
| Blend | Atwater (Alta) (SNOTEL) | 3 | 2022-23 | n=152: obs 0.34, fc 0.25, err mean -0.088, median +0.000 [-0.190, +0.000] | n=58: obs 0.81, fc 0.59, err mean -0.223, median -0.215 [-0.437, +0.068] | n=70: obs 0.68, fc 0.51, err mean -0.167, median -0.120 [-0.342, +0.068] |
| Blend | Atwater (Alta) (SNOTEL) | 3 | 2023-24 | n=153: obs 0.30, fc 0.24, err mean -0.052, median +0.000 [-0.100, +0.020] | n=50: obs 0.82, fc 0.61, err mean -0.207, median -0.245 [-0.425, +0.107] | n=62: obs 0.67, fc 0.57, err mean -0.097, median +0.000 [-0.298, +0.168] |
| Blend | Atwater (Alta) (SNOTEL) | 3 | 2024-25 | n=152: obs 0.25, fc 0.22, err mean -0.030, median +0.000 [-0.100, +0.012] | n=42: obs 0.81, fc 0.58, err mean -0.228, median -0.250 [-0.457, -0.055] | n=47: obs 0.71, fc 0.52, err mean -0.190, median -0.200 [-0.420, +0.045] |
| Blend | Atwater (Alta) (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.18, err mean -0.012, median +0.000 [+0.000, +0.020] | n=29: obs 0.92, fc 0.66, err mean -0.257, median -0.120 [-0.420, +0.010] | n=28: obs 0.86, fc 0.61, err mean -0.246, median -0.100 [-0.420, +0.022] |
| Blend | Atwater (Alta) (SNOTEL) | 4 | 2022-23 | n=152: obs 0.34, fc 0.26, err mean -0.082, median +0.000 [-0.193, +0.000] | n=58: obs 0.81, fc 0.57, err mean -0.240, median -0.240 [-0.562, -0.030] | n=70: obs 0.68, fc 0.49, err mean -0.181, median -0.160 [-0.382, +0.045] |
| Blend | Atwater (Alta) (SNOTEL) | 4 | 2023-24 | n=153: obs 0.30, fc 0.23, err mean -0.064, median +0.000 [-0.100, +0.030] | n=50: obs 0.82, fc 0.57, err mean -0.246, median -0.220 [-0.520, +0.068] | n=62: obs 0.67, fc 0.53, err mean -0.139, median -0.020 [-0.390, +0.165] |
| Blend | Atwater (Alta) (SNOTEL) | 4 | 2024-25 | n=152: obs 0.25, fc 0.23, err mean -0.014, median +0.000 [-0.070, +0.033] | n=42: obs 0.81, fc 0.62, err mean -0.189, median -0.270 [-0.425, +0.028] | n=47: obs 0.71, fc 0.56, err mean -0.152, median -0.170 [-0.380, +0.040] |
| Blend | Atwater (Alta) (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.17, err mean -0.024, median +0.000 [+0.000, +0.023] | n=29: obs 0.92, fc 0.54, err mean -0.374, median -0.360 [-0.530, -0.050] | n=28: obs 0.86, fc 0.52, err mean -0.339, median -0.350 [-0.530, +0.012] |
| Blend | Atwater (Alta) (SNOTEL) | 5 | 2022-23 | n=152: obs 0.34, fc 0.27, err mean -0.071, median +0.000 [-0.200, +0.020] | n=58: obs 0.81, fc 0.58, err mean -0.232, median -0.310 [-0.615, -0.003] | n=70: obs 0.68, fc 0.50, err mean -0.175, median -0.190 [-0.478, +0.035] |
| Blend | Atwater (Alta) (SNOTEL) | 5 | 2023-24 | n=153: obs 0.30, fc 0.24, err mean -0.054, median +0.000 [-0.100, +0.090] | n=50: obs 0.82, fc 0.56, err mean -0.258, median -0.275 [-0.457, +0.070] | n=62: obs 0.67, fc 0.53, err mean -0.144, median -0.155 [-0.360, +0.150] |
| Blend | Atwater (Alta) (SNOTEL) | 5 | 2024-25 | n=152: obs 0.25, fc 0.23, err mean -0.016, median +0.000 [-0.060, +0.030] | n=42: obs 0.81, fc 0.57, err mean -0.238, median -0.245 [-0.562, +0.018] | n=47: obs 0.71, fc 0.53, err mean -0.185, median -0.170 [-0.500, +0.075] |
| Blend | Atwater (Alta) (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.18, err mean -0.013, median +0.000 [+0.000, +0.070] | n=29: obs 0.92, fc 0.56, err mean -0.355, median -0.300 [-0.700, +0.120] | n=28: obs 0.86, fc 0.51, err mean -0.350, median -0.215 [-0.723, +0.130] |
| Blend | Atwater (Alta) (SNOTEL) | 6 | 2022-23 | n=152: obs 0.34, fc 0.24, err mean -0.097, median +0.000 [-0.232, +0.032] | n=58: obs 0.81, fc 0.49, err mean -0.319, median -0.330 [-0.645, +0.077] | n=70: obs 0.68, fc 0.44, err mean -0.236, median -0.215 [-0.593, +0.115] |
| Blend | Atwater (Alta) (SNOTEL) | 6 | 2023-24 | n=153: obs 0.30, fc 0.26, err mean -0.036, median +0.000 [-0.100, +0.060] | n=50: obs 0.82, fc 0.53, err mean -0.291, median -0.215 [-0.630, +0.010] | n=62: obs 0.67, fc 0.50, err mean -0.165, median -0.100 [-0.498, +0.122] |
| Blend | Atwater (Alta) (SNOTEL) | 6 | 2024-25 | n=152: obs 0.25, fc 0.22, err mean -0.025, median +0.000 [-0.085, +0.043] | n=42: obs 0.81, fc 0.51, err mean -0.301, median -0.275 [-0.582, -0.005] | n=47: obs 0.71, fc 0.47, err mean -0.243, median -0.180 [-0.470, +0.020] |
| Blend | Atwater (Alta) (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.19, err mean +0.001, median +0.000 [+0.000, +0.090] | n=29: obs 0.92, fc 0.55, err mean -0.366, median -0.300 [-0.740, +0.090] | n=28: obs 0.86, fc 0.50, err mean -0.362, median -0.155 [-0.748, +0.110] |
| Blend | Atwater (Alta) (SNOTEL) | 7 | 2022-23 | n=152: obs 0.34, fc 0.27, err mean -0.073, median +0.000 [-0.183, +0.057] | n=58: obs 0.81, fc 0.49, err mean -0.320, median -0.290 [-0.630, +0.090] | n=70: obs 0.68, fc 0.46, err mean -0.217, median -0.170 [-0.545, +0.195] |
| Blend | Atwater (Alta) (SNOTEL) | 7 | 2023-24 | n=153: obs 0.30, fc 0.26, err mean -0.037, median +0.000 [-0.100, +0.100] | n=50: obs 0.82, fc 0.54, err mean -0.280, median -0.270 [-0.640, +0.100] | n=62: obs 0.67, fc 0.50, err mean -0.170, median -0.090 [-0.477, +0.202] |
| Blend | Atwater (Alta) (SNOTEL) | 7 | 2024-25 | n=152: obs 0.25, fc 0.25, err mean -0.002, median +0.000 [-0.083, +0.060] | n=42: obs 0.81, fc 0.53, err mean -0.280, median -0.225 [-0.593, +0.068] | n=47: obs 0.71, fc 0.48, err mean -0.233, median -0.200 [-0.525, +0.040] |
| Blend | Atwater (Alta) (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.19, err mean -0.000, median +0.000 [+0.000, +0.093] | n=29: obs 0.92, fc 0.46, err mean -0.460, median -0.310 [-0.590, -0.100] | n=28: obs 0.86, fc 0.40, err mean -0.461, median -0.295 [-0.658, +0.000] |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2020-21 | n=151: obs 0.12, fc 0.09, err mean -0.029, median +0.000 [-0.085, +0.000] | n=29: obs 0.44, fc 0.26, err mean -0.189, median -0.180 [-0.260, -0.130] | none |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2021-22 | n=152: obs 0.12, fc 0.08, err mean -0.042, median +0.000 [-0.100, +0.000] | n=18 **thin**: obs 0.49, fc 0.19, err mean -0.299, median -0.275 [-0.300, -0.180] | none |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.049, median -0.050 [-0.100, +0.010] | n=25: obs 0.40, fc 0.22, err mean -0.176, median -0.210 [-0.300, -0.120] | none |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2023-24 | n=153: obs 0.16, fc 0.11, err mean -0.045, median +0.000 [-0.100, +0.010] | n=33: obs 0.54, fc 0.36, err mean -0.180, median -0.170 [-0.300, -0.070] | none |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2024-25 | n=152: obs 0.15, fc 0.10, err mean -0.045, median +0.000 [-0.100, +0.000] | n=30: obs 0.50, fc 0.31, err mean -0.185, median -0.130 [-0.330, -0.085] | none |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.08, err mean -0.023, median +0.000 [-0.090, +0.010] | n=18 **thin**: obs 0.44, fc 0.34, err mean -0.109, median -0.150 [-0.195, -0.007] | none |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2020-21 | n=151: obs 0.12, fc 0.10, err mean -0.021, median +0.000 [-0.080, +0.010] | n=29: obs 0.44, fc 0.27, err mean -0.170, median -0.200 [-0.300, -0.070] | none |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2021-22 | n=152: obs 0.12, fc 0.07, err mean -0.048, median +0.000 [-0.100, +0.000] | n=18 **thin**: obs 0.49, fc 0.14, err mean -0.347, median -0.300 [-0.300, -0.282] | none |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.046, median -0.040 [-0.100, +0.000] | n=25: obs 0.40, fc 0.20, err mean -0.203, median -0.250 [-0.370, -0.090] | none |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2023-24 | n=153: obs 0.16, fc 0.13, err mean -0.033, median +0.000 [-0.100, +0.020] | n=33: obs 0.54, fc 0.36, err mean -0.179, median -0.191 [-0.350, +0.020] | none |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2024-25 | n=152: obs 0.15, fc 0.11, err mean -0.038, median +0.000 [-0.100, +0.015] | n=30: obs 0.50, fc 0.27, err mean -0.230, median -0.200 [-0.378, -0.088] | none |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.08, err mean -0.017, median +0.000 [-0.090, +0.012] | n=18 **thin**: obs 0.44, fc 0.32, err mean -0.125, median -0.140 [-0.217, -0.045] | none |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2020-21 | n=151: obs 0.12, fc 0.10, err mean -0.022, median +0.000 [-0.095, +0.000] | n=29: obs 0.44, fc 0.26, err mean -0.187, median -0.240 [-0.300, -0.050] | none |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2021-22 | n=152: obs 0.12, fc 0.07, err mean -0.047, median +0.000 [-0.100, +0.000] | n=18 **thin**: obs 0.49, fc 0.12, err mean -0.366, median -0.300 [-0.353, -0.263] | none |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.049, median -0.040 [-0.110, +0.000] | n=25: obs 0.40, fc 0.18, err mean -0.215, median -0.240 [-0.350, -0.140] | none |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2023-24 | n=153: obs 0.16, fc 0.13, err mean -0.031, median +0.000 [-0.100, +0.050] | n=33: obs 0.54, fc 0.35, err mean -0.188, median -0.210 [-0.360, +0.090] | none |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2024-25 | n=152: obs 0.15, fc 0.11, err mean -0.031, median +0.000 [-0.100, +0.023] | n=30: obs 0.50, fc 0.25, err mean -0.245, median -0.235 [-0.403, -0.122] | none |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.09, err mean -0.012, median +0.000 [-0.083, +0.030] | n=18 **thin**: obs 0.44, fc 0.26, err mean -0.185, median -0.220 [-0.295, -0.062] | none |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2020-21 | n=151: obs 0.12, fc 0.10, err mean -0.024, median +0.000 [-0.100, +0.000] | n=29: obs 0.44, fc 0.19, err mean -0.256, median -0.270 [-0.310, -0.190] | none |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2021-22 | n=152: obs 0.12, fc 0.07, err mean -0.048, median -0.005 [-0.100, +0.000] | n=18 **thin**: obs 0.49, fc 0.14, err mean -0.353, median -0.300 [-0.315, -0.247] | none |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.048, median -0.050 [-0.120, +0.010] | n=25: obs 0.40, fc 0.18, err mean -0.220, median -0.270 [-0.360, -0.170] | none |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2023-24 | n=153: obs 0.16, fc 0.13, err mean -0.034, median +0.000 [-0.100, +0.039] | n=33: obs 0.54, fc 0.33, err mean -0.206, median -0.250 [-0.390, -0.000] | none |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2024-25 | n=152: obs 0.15, fc 0.12, err mean -0.030, median +0.000 [-0.100, +0.032] | n=30: obs 0.50, fc 0.25, err mean -0.251, median -0.240 [-0.445, -0.108] | none |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.09, err mean -0.008, median +0.000 [-0.090, +0.032] | n=18 **thin**: obs 0.44, fc 0.27, err mean -0.171, median -0.195 [-0.293, -0.060] | none |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2020-21 | n=151: obs 0.12, fc 0.09, err mean -0.034, median +0.000 [-0.100, +0.000] | n=29: obs 0.44, fc 0.16, err mean -0.281, median -0.270 [-0.310, -0.200] | none |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2021-22 | n=152: obs 0.12, fc 0.07, err mean -0.054, median -0.035 [-0.100, +0.000] | n=18 **thin**: obs 0.49, fc 0.08, err mean -0.411, median -0.300 [-0.375, -0.300] | none |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.049, median -0.045 [-0.160, +0.010] | n=25: obs 0.40, fc 0.15, err mean -0.252, median -0.300 [-0.340, -0.210] | none |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2023-24 | n=153: obs 0.16, fc 0.12, err mean -0.038, median +0.000 [-0.100, +0.030] | n=33: obs 0.54, fc 0.31, err mean -0.231, median -0.290 [-0.400, -0.010] | none |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2024-25 | n=152: obs 0.15, fc 0.11, err mean -0.030, median +0.000 [-0.100, +0.040] | n=30: obs 0.50, fc 0.23, err mean -0.272, median -0.235 [-0.400, -0.135] | none |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.09, err mean -0.014, median +0.000 [-0.090, +0.040] | n=18 **thin**: obs 0.44, fc 0.20, err mean -0.248, median -0.300 [-0.307, -0.075] | none |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2020-21 | n=151: obs 0.12, fc 0.07, err mean -0.048, median +0.000 [-0.100, +0.000] | n=29: obs 0.44, fc 0.16, err mean -0.287, median -0.250 [-0.300, -0.160] | none |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2021-22 | n=152: obs 0.12, fc 0.06, err mean -0.061, median -0.030 [-0.100, +0.000] | n=18 **thin**: obs 0.49, fc 0.05, err mean -0.434, median -0.300 [-0.375, -0.285] | none |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.048, median -0.050 [-0.173, +0.023] | n=25: obs 0.40, fc 0.13, err mean -0.271, median -0.300 [-0.390, -0.200] | none |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2023-24 | n=153: obs 0.16, fc 0.12, err mean -0.037, median +0.000 [-0.100, +0.060] | n=33: obs 0.54, fc 0.25, err mean -0.282, median -0.290 [-0.400, -0.050] | none |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2024-25 | n=152: obs 0.15, fc 0.12, err mean -0.025, median +0.000 [-0.100, +0.030] | n=30: obs 0.50, fc 0.25, err mean -0.251, median -0.245 [-0.485, -0.050] | none |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.10, err mean -0.003, median +0.000 [-0.100, +0.060] | n=18 **thin**: obs 0.44, fc 0.21, err mean -0.231, median -0.250 [-0.295, -0.042] | none |
| Blend | Berthoud Summit (SNOTEL) | 7 | 2020-21 | n=151: obs 0.12, fc 0.06, err mean -0.066, median +0.000 [-0.115, +0.000] | n=29: obs 0.44, fc 0.09, err mean -0.352, median -0.300 [-0.400, -0.220] | none |
| Blend | Berthoud Summit (SNOTEL) | 7 | 2021-22 | n=152: obs 0.12, fc 0.05, err mean -0.072, median -0.025 [-0.107, +0.000] | n=18 **thin**: obs 0.49, fc 0.06, err mean -0.427, median -0.300 [-0.368, -0.290] | none |
| Blend | Berthoud Summit (SNOTEL) | 7 | 2022-23 | n=152: obs 0.14, fc 0.09, err mean -0.048, median -0.050 [-0.173, +0.040] | n=25: obs 0.40, fc 0.15, err mean -0.248, median -0.260 [-0.400, -0.190] | none |
| Blend | Berthoud Summit (SNOTEL) | 7 | 2023-24 | n=153: obs 0.16, fc 0.14, err mean -0.022, median +0.000 [-0.100, +0.080] | n=33: obs 0.54, fc 0.24, err mean -0.301, median -0.300 [-0.400, -0.100] | none |
| Blend | Berthoud Summit (SNOTEL) | 7 | 2024-25 | n=152: obs 0.15, fc 0.12, err mean -0.028, median +0.000 [-0.100, +0.040] | n=30: obs 0.50, fc 0.21, err mean -0.294, median -0.300 [-0.522, -0.130] | none |
| Blend | Berthoud Summit (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.10, fc 0.10, err mean -0.004, median +0.000 [-0.100, +0.053] | n=18 **thin**: obs 0.44, fc 0.17, err mean -0.270, median -0.240 [-0.290, -0.137] | none |
| Blend | Castle Peak (SNOTEL) | 1 | 2024-25 | n=152: obs 0.13, fc 0.07, err mean -0.064, median +0.000 [-0.100, +0.000] | n=29: obs 0.52, fc 0.25, err mean -0.275, median -0.250 [-0.380, -0.150] | none |
| Blend | Castle Peak (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.07, err mean -0.056, median +0.000 [-0.090, +0.000] | n=22: obs 0.65, fc 0.32, err mean -0.331, median -0.315 [-0.400, -0.203] | none |
| Blend | Castle Peak (SNOTEL) | 2 | 2024-25 | n=152: obs 0.13, fc 0.06, err mean -0.073, median +0.000 [-0.100, +0.000] | n=29: obs 0.52, fc 0.22, err mean -0.308, median -0.261 [-0.400, -0.130] | none |
| Blend | Castle Peak (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.05, err mean -0.073, median +0.000 [-0.100, +0.000] | n=22: obs 0.65, fc 0.24, err mean -0.411, median -0.405 [-0.515, -0.285] | none |
| Blend | Castle Peak (SNOTEL) | 3 | 2024-25 | n=152: obs 0.13, fc 0.06, err mean -0.074, median +0.000 [-0.102, +0.000] | n=29: obs 0.52, fc 0.20, err mean -0.321, median -0.280 [-0.400, -0.190] | none |
| Blend | Castle Peak (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.05, err mean -0.078, median +0.000 [-0.100, +0.000] | n=22: obs 0.65, fc 0.21, err mean -0.449, median -0.435 [-0.560, -0.262] | none |
| Blend | Castle Peak (SNOTEL) | 4 | 2024-25 | n=152: obs 0.13, fc 0.06, err mean -0.077, median +0.000 [-0.103, +0.000] | n=29: obs 0.52, fc 0.19, err mean -0.338, median -0.300 [-0.400, -0.190] | none |
| Blend | Castle Peak (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.04, err mean -0.082, median +0.000 [-0.100, +0.000] | n=22: obs 0.65, fc 0.20, err mean -0.453, median -0.425 [-0.587, -0.245] | none |
| Blend | Castle Peak (SNOTEL) | 5 | 2024-25 | n=152: obs 0.13, fc 0.06, err mean -0.076, median +0.000 [-0.100, +0.000] | n=29: obs 0.52, fc 0.18, err mean -0.348, median -0.300 [-0.400, -0.200] | none |
| Blend | Castle Peak (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.04, err mean -0.083, median +0.000 [-0.100, +0.000] | n=22: obs 0.65, fc 0.18, err mean -0.476, median -0.455 [-0.635, -0.300] | none |
| Blend | Castle Peak (SNOTEL) | 6 | 2024-25 | n=152: obs 0.13, fc 0.06, err mean -0.073, median +0.000 [-0.100, +0.000] | n=29: obs 0.52, fc 0.17, err mean -0.356, median -0.300 [-0.441, -0.220] | none |
| Blend | Castle Peak (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.04, err mean -0.081, median +0.000 [-0.100, +0.000] | n=22: obs 0.65, fc 0.15, err mean -0.503, median -0.415 [-0.600, -0.308] | none |
| Blend | Castle Peak (SNOTEL) | 7 | 2024-25 | n=152: obs 0.13, fc 0.06, err mean -0.077, median +0.000 [-0.100, +0.000] | n=29: obs 0.52, fc 0.14, err mean -0.386, median -0.300 [-0.490, -0.210] | none |
| Blend | Castle Peak (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.12, fc 0.04, err mean -0.085, median +0.000 [-0.100, +0.000] | n=22: obs 0.65, fc 0.13, err mean -0.525, median -0.455 [-0.655, -0.293] | none |
| Blend | Copper Mountain (SNOTEL) | 1 | 2020-21 | n=151: obs 0.08, fc 0.09, err mean +0.010, median +0.000 [+0.000, +0.045] | n=11 **thin**: obs 0.59, fc 0.45, err mean -0.142, median -0.060 [-0.165, +0.085] | none |
| Blend | Copper Mountain (SNOTEL) | 1 | 2021-22 | n=152: obs 0.07, fc 0.09, err mean +0.014, median +0.000 [-0.035, +0.032] | n=11 **thin**: obs 0.42, fc 0.39, err mean -0.025, median -0.020 [-0.090, +0.025] | none |
| Blend | Copper Mountain (SNOTEL) | 1 | 2022-23 | n=152: obs 0.07, fc 0.09, err mean +0.018, median +0.000 [-0.040, +0.062] | n=12 **thin**: obs 0.38, fc 0.24, err mean -0.132, median -0.100 [-0.300, +0.053] | none |
| Blend | Copper Mountain (SNOTEL) | 1 | 2023-24 | n=153: obs 0.09, fc 0.10, err mean +0.009, median +0.000 [-0.010, +0.039] | n=16 **thin**: obs 0.42, fc 0.38, err mean -0.049, median +0.000 [-0.223, +0.070] | none |
| Blend | Copper Mountain (SNOTEL) | 1 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean +0.006, median +0.000 [+0.000, +0.040] | n=19 **thin**: obs 0.45, fc 0.38, err mean -0.070, median -0.080 [-0.165, +0.060] | none |
| Blend | Copper Mountain (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.07, err mean +0.007, median +0.000 [-0.002, +0.020] | n=9 **thin**: obs 0.41, fc 0.34, err mean -0.073, median -0.130 [-0.210, +0.020] | none |
| Blend | Copper Mountain (SNOTEL) | 2 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.029, median +0.000 [+0.000, +0.055] | n=11 **thin**: obs 0.59, fc 0.51, err mean -0.084, median -0.050 [-0.195, +0.045] | none |
| Blend | Copper Mountain (SNOTEL) | 2 | 2021-22 | n=152: obs 0.07, fc 0.09, err mean +0.012, median +0.000 [-0.072, +0.002] | n=11 **thin**: obs 0.42, fc 0.42, err mean +0.001, median -0.020 [-0.085, +0.120] | none |
| Blend | Copper Mountain (SNOTEL) | 2 | 2022-23 | n=152: obs 0.07, fc 0.08, err mean +0.001, median +0.000 [-0.073, +0.050] | n=12 **thin**: obs 0.38, fc 0.18, err mean -0.199, median -0.180 [-0.300, -0.078] | none |
| Blend | Copper Mountain (SNOTEL) | 2 | 2023-24 | n=153: obs 0.09, fc 0.08, err mean -0.004, median +0.000 [-0.090, +0.030] | n=16 **thin**: obs 0.42, fc 0.28, err mean -0.149, median -0.180 [-0.265, -0.040] | none |
| Blend | Copper Mountain (SNOTEL) | 2 | 2024-25 | n=152: obs 0.09, fc 0.08, err mean -0.004, median +0.000 [-0.042, +0.040] | n=19 **thin**: obs 0.45, fc 0.29, err mean -0.161, median -0.160 [-0.255, -0.020] | none |
| Blend | Copper Mountain (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.009, median +0.000 [-0.050, +0.000] | n=9 **thin**: obs 0.41, fc 0.23, err mean -0.178, median -0.220 [-0.270, -0.090] | none |
| Blend | Copper Mountain (SNOTEL) | 3 | 2020-21 | n=151: obs 0.08, fc 0.12, err mean +0.039, median +0.000 [+0.000, +0.040] | n=11 **thin**: obs 0.59, fc 0.49, err mean -0.103, median +0.010 [-0.280, +0.165] | none |
| Blend | Copper Mountain (SNOTEL) | 3 | 2021-22 | n=152: obs 0.07, fc 0.09, err mean +0.020, median +0.000 [-0.073, +0.002] | n=11 **thin**: obs 0.42, fc 0.44, err mean +0.019, median +0.060 [-0.180, +0.145] | none |
| Blend | Copper Mountain (SNOTEL) | 3 | 2022-23 | n=152: obs 0.07, fc 0.07, err mean -0.005, median +0.000 [-0.080, +0.032] | n=12 **thin**: obs 0.38, fc 0.16, err mean -0.213, median -0.225 [-0.300, -0.095] | none |
| Blend | Copper Mountain (SNOTEL) | 3 | 2023-24 | n=153: obs 0.09, fc 0.08, err mean -0.003, median +0.000 [-0.070, +0.050] | n=16 **thin**: obs 0.42, fc 0.29, err mean -0.136, median -0.130 [-0.278, -0.028] | none |
| Blend | Copper Mountain (SNOTEL) | 3 | 2024-25 | n=152: obs 0.09, fc 0.08, err mean -0.005, median +0.000 [-0.045, +0.032] | n=19 **thin**: obs 0.45, fc 0.25, err mean -0.201, median -0.220 [-0.285, -0.120] | none |
| Blend | Copper Mountain (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.011, median +0.000 [-0.080, +0.002] | n=9 **thin**: obs 0.41, fc 0.16, err mean -0.248, median -0.210 [-0.270, -0.180] | none |
| Blend | Copper Mountain (SNOTEL) | 4 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.033, median +0.000 [+0.000, +0.050] | n=11 **thin**: obs 0.59, fc 0.41, err mean -0.185, median -0.170 [-0.385, +0.145] | none |
| Blend | Copper Mountain (SNOTEL) | 4 | 2021-22 | n=152: obs 0.07, fc 0.09, err mean +0.019, median +0.000 [-0.078, +0.002] | n=11 **thin**: obs 0.42, fc 0.41, err mean -0.011, median -0.050 [-0.135, +0.080] | none |
| Blend | Copper Mountain (SNOTEL) | 4 | 2022-23 | n=152: obs 0.07, fc 0.07, err mean -0.004, median +0.000 [-0.080, +0.040] | n=12 **thin**: obs 0.38, fc 0.15, err mean -0.223, median -0.255 [-0.305, -0.110] | none |
| Blend | Copper Mountain (SNOTEL) | 4 | 2023-24 | n=153: obs 0.09, fc 0.08, err mean -0.006, median +0.000 [-0.090, +0.030] | n=16 **thin**: obs 0.42, fc 0.25, err mean -0.171, median -0.235 [-0.295, -0.077] | none |
| Blend | Copper Mountain (SNOTEL) | 4 | 2024-25 | n=152: obs 0.09, fc 0.08, err mean -0.007, median +0.000 [-0.090, +0.030] | n=19 **thin**: obs 0.45, fc 0.24, err mean -0.207, median -0.241 [-0.295, -0.125] | none |
| Blend | Copper Mountain (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.011, median +0.000 [-0.063, +0.012] | n=9 **thin**: obs 0.41, fc 0.19, err mean -0.221, median -0.200 [-0.300, -0.120] | none |
| Blend | Copper Mountain (SNOTEL) | 5 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.030, median +0.000 [+0.000, +0.040] | n=11 **thin**: obs 0.59, fc 0.37, err mean -0.223, median -0.300 [-0.380, +0.250] | none |
| Blend | Copper Mountain (SNOTEL) | 5 | 2021-22 | n=152: obs 0.07, fc 0.08, err mean +0.009, median +0.000 [-0.100, +0.000] | n=11 **thin**: obs 0.42, fc 0.30, err mean -0.115, median -0.100 [-0.270, +0.015] | none |
| Blend | Copper Mountain (SNOTEL) | 5 | 2022-23 | n=152: obs 0.07, fc 0.07, err mean -0.006, median +0.000 [-0.080, +0.042] | n=12 **thin**: obs 0.38, fc 0.13, err mean -0.248, median -0.280 [-0.347, -0.183] | none |
| Blend | Copper Mountain (SNOTEL) | 5 | 2023-24 | n=153: obs 0.09, fc 0.07, err mean -0.013, median +0.000 [-0.080, +0.020] | n=16 **thin**: obs 0.42, fc 0.23, err mean -0.191, median -0.250 [-0.320, -0.057] | none |
| Blend | Copper Mountain (SNOTEL) | 5 | 2024-25 | n=152: obs 0.09, fc 0.08, err mean -0.006, median +0.000 [-0.080, +0.050] | n=19 **thin**: obs 0.45, fc 0.19, err mean -0.262, median -0.240 [-0.345, -0.175] | none |
| Blend | Copper Mountain (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.016, median +0.000 [-0.093, +0.030] | n=9 **thin**: obs 0.41, fc 0.11, err mean -0.297, median -0.290 [-0.300, -0.220] | none |
| Blend | Copper Mountain (SNOTEL) | 6 | 2020-21 | n=151: obs 0.08, fc 0.10, err mean +0.018, median +0.000 [+0.000, +0.050] | n=11 **thin**: obs 0.59, fc 0.31, err mean -0.281, median -0.180 [-0.365, +0.185] | none |
| Blend | Copper Mountain (SNOTEL) | 6 | 2021-22 | n=152: obs 0.07, fc 0.07, err mean -0.001, median +0.000 [-0.093, +0.000] | n=11 **thin**: obs 0.42, fc 0.23, err mean -0.185, median -0.160 [-0.310, -0.085] | none |
| Blend | Copper Mountain (SNOTEL) | 6 | 2022-23 | n=152: obs 0.07, fc 0.07, err mean -0.007, median +0.000 [-0.093, +0.040] | n=12 **thin**: obs 0.38, fc 0.13, err mean -0.247, median -0.275 [-0.300, -0.218] | none |
| Blend | Copper Mountain (SNOTEL) | 6 | 2023-24 | n=153: obs 0.09, fc 0.07, err mean -0.014, median +0.000 [-0.090, +0.020] | n=16 **thin**: obs 0.42, fc 0.21, err mean -0.213, median -0.190 [-0.325, -0.105] | none |
| Blend | Copper Mountain (SNOTEL) | 6 | 2024-25 | n=152: obs 0.09, fc 0.08, err mean -0.006, median +0.000 [-0.063, +0.050] | n=19 **thin**: obs 0.45, fc 0.19, err mean -0.259, median -0.290 [-0.365, -0.120] | none |
| Blend | Copper Mountain (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.014, median +0.000 [-0.082, +0.030] | n=9 **thin**: obs 0.41, fc 0.11, err mean -0.305, median -0.300 [-0.300, -0.250] | none |
| Blend | Copper Mountain (SNOTEL) | 7 | 2020-21 | n=151: obs 0.08, fc 0.08, err mean +0.000, median +0.000 [-0.030, +0.015] | n=11 **thin**: obs 0.59, fc 0.25, err mean -0.345, median -0.170 [-0.380, -0.060] | none |
| Blend | Copper Mountain (SNOTEL) | 7 | 2021-22 | n=152: obs 0.07, fc 0.07, err mean -0.007, median +0.000 [-0.100, +0.012] | n=11 **thin**: obs 0.42, fc 0.21, err mean -0.211, median -0.200 [-0.300, -0.135] | none |
| Blend | Copper Mountain (SNOTEL) | 7 | 2022-23 | n=152: obs 0.07, fc 0.07, err mean -0.008, median +0.000 [-0.100, +0.043] | n=12 **thin**: obs 0.38, fc 0.12, err mean -0.257, median -0.300 [-0.313, -0.188] | none |
| Blend | Copper Mountain (SNOTEL) | 7 | 2023-24 | n=153: obs 0.09, fc 0.08, err mean -0.008, median +0.000 [-0.080, +0.039] | n=16 **thin**: obs 0.42, fc 0.18, err mean -0.241, median -0.205 [-0.385, -0.110] | none |
| Blend | Copper Mountain (SNOTEL) | 7 | 2024-25 | n=152: obs 0.09, fc 0.08, err mean -0.009, median +0.000 [-0.073, +0.030] | n=19 **thin**: obs 0.45, fc 0.15, err mean -0.298, median -0.300 [-0.400, -0.195] | none |
| Blend | Copper Mountain (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.04, err mean -0.017, median +0.000 [-0.082, +0.020] | n=9 **thin**: obs 0.41, fc 0.10, err mean -0.308, median -0.290 [-0.300, -0.250] | none |
| Blend | Grand Targhee (SNOTEL) | 1 | 2020-21 | n=151: obs 0.16, fc 0.16, err mean +0.001, median +0.000 [-0.090, +0.035] | n=34: obs 0.51, fc 0.48, err mean -0.028, median -0.035 [-0.118, +0.147] | none |
| Blend | Grand Targhee (SNOTEL) | 1 | 2021-22 | n=152: obs 0.12, fc 0.12, err mean +0.000, median +0.000 [-0.065, +0.052] | n=22: obs 0.51, fc 0.37, err mean -0.143, median -0.175 [-0.293, -0.008] | none |
| Blend | Grand Targhee (SNOTEL) | 1 | 2022-23 | n=152: obs 0.15, fc 0.18, err mean +0.025, median +0.000 [-0.100, +0.100] | n=30: obs 0.50, fc 0.37, err mean -0.130, median -0.120 [-0.355, -0.012] | none |
| Blend | Grand Targhee (SNOTEL) | 1 | 2023-24 | n=153: obs 0.15, fc 0.15, err mean +0.002, median +0.000 [-0.100, +0.070] | n=33: obs 0.50, fc 0.45, err mean -0.049, median -0.060 [-0.160, +0.110] | none |
| Blend | Grand Targhee (SNOTEL) | 1 | 2024-25 | n=152: obs 0.18, fc 0.18, err mean +0.003, median +0.000 [-0.065, +0.080] | n=36: obs 0.57, fc 0.44, err mean -0.122, median -0.075 [-0.310, +0.070] | none |
| Blend | Grand Targhee (SNOTEL) | 1 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.15, err mean -0.007, median +0.000 [+0.000, +0.030] | n=13 **thin**: obs 0.82, fc 0.53, err mean -0.297, median -0.160 [-0.280, -0.070] | none |
| Blend | Grand Targhee (SNOTEL) | 2 | 2020-21 | n=151: obs 0.16, fc 0.14, err mean -0.017, median +0.000 [-0.100, +0.000] | n=34: obs 0.51, fc 0.44, err mean -0.064, median -0.060 [-0.212, +0.138] | none |
| Blend | Grand Targhee (SNOTEL) | 2 | 2021-22 | n=152: obs 0.12, fc 0.11, err mean -0.012, median +0.000 [-0.100, +0.015] | n=22: obs 0.51, fc 0.32, err mean -0.198, median -0.265 [-0.375, -0.020] | none |
| Blend | Grand Targhee (SNOTEL) | 2 | 2022-23 | n=152: obs 0.15, fc 0.14, err mean -0.010, median +0.000 [-0.100, +0.037] | n=30: obs 0.50, fc 0.28, err mean -0.219, median -0.205 [-0.430, -0.075] | none |
| Blend | Grand Targhee (SNOTEL) | 2 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.020, median +0.000 [-0.100, +0.000] | n=33: obs 0.50, fc 0.40, err mean -0.100, median -0.090 [-0.230, +0.000] | none |
| Blend | Grand Targhee (SNOTEL) | 2 | 2024-25 | n=152: obs 0.18, fc 0.15, err mean -0.028, median +0.000 [-0.092, +0.032] | n=36: obs 0.57, fc 0.34, err mean -0.231, median -0.210 [-0.402, -0.055] | none |
| Blend | Grand Targhee (SNOTEL) | 2 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.13, err mean -0.017, median +0.000 [-0.035, +0.020] | n=13 **thin**: obs 0.82, fc 0.47, err mean -0.353, median -0.220 [-0.370, -0.140] | none |
| Blend | Grand Targhee (SNOTEL) | 3 | 2020-21 | n=151: obs 0.16, fc 0.12, err mean -0.036, median +0.000 [-0.100, +0.000] | n=34: obs 0.51, fc 0.39, err mean -0.119, median -0.160 [-0.267, +0.040] | none |
| Blend | Grand Targhee (SNOTEL) | 3 | 2021-22 | n=152: obs 0.12, fc 0.09, err mean -0.027, median +0.000 [-0.100, +0.000] | n=22: obs 0.51, fc 0.26, err mean -0.253, median -0.275 [-0.380, -0.170] | none |
| Blend | Grand Targhee (SNOTEL) | 3 | 2022-23 | n=152: obs 0.15, fc 0.13, err mean -0.020, median +0.000 [-0.100, +0.023] | n=30: obs 0.50, fc 0.25, err mean -0.246, median -0.235 [-0.430, -0.157] | none |
| Blend | Grand Targhee (SNOTEL) | 3 | 2023-24 | n=153: obs 0.15, fc 0.12, err mean -0.028, median +0.000 [-0.100, +0.010] | n=33: obs 0.50, fc 0.38, err mean -0.122, median -0.150 [-0.240, +0.000] | none |
| Blend | Grand Targhee (SNOTEL) | 3 | 2024-25 | n=152: obs 0.18, fc 0.14, err mean -0.037, median +0.000 [-0.100, +0.010] | n=36: obs 0.57, fc 0.29, err mean -0.276, median -0.250 [-0.415, -0.107] | none |
| Blend | Grand Targhee (SNOTEL) | 3 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.12, err mean -0.029, median +0.000 [-0.067, +0.050] | n=13 **thin**: obs 0.82, fc 0.42, err mean -0.399, median -0.390 [-0.480, -0.050] | none |
| Blend | Grand Targhee (SNOTEL) | 4 | 2020-21 | n=151: obs 0.16, fc 0.13, err mean -0.033, median +0.000 [-0.105, +0.000] | n=34: obs 0.51, fc 0.38, err mean -0.130, median -0.155 [-0.293, +0.062] | none |
| Blend | Grand Targhee (SNOTEL) | 4 | 2021-22 | n=152: obs 0.12, fc 0.09, err mean -0.029, median +0.000 [-0.100, +0.000] | n=22: obs 0.51, fc 0.21, err mean -0.300, median -0.300 [-0.400, -0.213] | none |
| Blend | Grand Targhee (SNOTEL) | 4 | 2022-23 | n=152: obs 0.15, fc 0.13, err mean -0.020, median +0.000 [-0.100, +0.025] | n=30: obs 0.50, fc 0.26, err mean -0.237, median -0.245 [-0.397, -0.155] | none |
| Blend | Grand Targhee (SNOTEL) | 4 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.023, median +0.000 [-0.100, +0.010] | n=33: obs 0.50, fc 0.37, err mean -0.127, median -0.180 [-0.300, -0.010] | none |
| Blend | Grand Targhee (SNOTEL) | 4 | 2024-25 | n=152: obs 0.18, fc 0.14, err mean -0.035, median +0.000 [-0.100, +0.032] | n=36: obs 0.57, fc 0.27, err mean -0.301, median -0.255 [-0.440, -0.155] | none |
| Blend | Grand Targhee (SNOTEL) | 4 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.13, err mean -0.023, median +0.000 [-0.020, +0.048] | n=13 **thin**: obs 0.82, fc 0.39, err mean -0.432, median -0.380 [-0.500, -0.020] | none |
| Blend | Grand Targhee (SNOTEL) | 5 | 2020-21 | n=151: obs 0.16, fc 0.13, err mean -0.024, median +0.000 [-0.100, +0.000] | n=34: obs 0.51, fc 0.41, err mean -0.100, median -0.100 [-0.315, +0.132] | none |
| Blend | Grand Targhee (SNOTEL) | 5 | 2021-22 | n=152: obs 0.12, fc 0.09, err mean -0.027, median +0.000 [-0.100, +0.000] | n=22: obs 0.51, fc 0.22, err mean -0.291, median -0.300 [-0.398, -0.173] | none |
| Blend | Grand Targhee (SNOTEL) | 5 | 2022-23 | n=152: obs 0.15, fc 0.13, err mean -0.021, median +0.000 [-0.100, +0.030] | n=30: obs 0.50, fc 0.27, err mean -0.228, median -0.215 [-0.355, -0.140] | none |
| Blend | Grand Targhee (SNOTEL) | 5 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.019, median +0.000 [-0.100, +0.020] | n=33: obs 0.50, fc 0.35, err mean -0.149, median -0.240 [-0.400, +0.050] | none |
| Blend | Grand Targhee (SNOTEL) | 5 | 2024-25 | n=152: obs 0.18, fc 0.13, err mean -0.041, median +0.000 [-0.100, +0.040] | n=36: obs 0.57, fc 0.23, err mean -0.333, median -0.295 [-0.515, -0.128] | none |
| Blend | Grand Targhee (SNOTEL) | 5 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.14, err mean -0.014, median +0.000 [-0.008, +0.057] | n=13 **thin**: obs 0.82, fc 0.38, err mean -0.444, median -0.420 [-0.500, -0.050] | none |
| Blend | Grand Targhee (SNOTEL) | 6 | 2020-21 | n=151: obs 0.16, fc 0.13, err mean -0.023, median +0.000 [-0.100, +0.030] | n=33: obs 0.51, fc 0.34, err mean -0.170, median -0.300 [-0.400, +0.060] | none |
| Blend | Grand Targhee (SNOTEL) | 6 | 2021-22 | n=152: obs 0.12, fc 0.09, err mean -0.028, median +0.000 [-0.100, +0.000] | n=22: obs 0.51, fc 0.21, err mean -0.308, median -0.300 [-0.400, -0.170] | none |
| Blend | Grand Targhee (SNOTEL) | 6 | 2022-23 | n=152: obs 0.15, fc 0.14, err mean -0.016, median +0.000 [-0.100, +0.030] | n=30: obs 0.50, fc 0.27, err mean -0.227, median -0.180 [-0.390, -0.037] | none |
| Blend | Grand Targhee (SNOTEL) | 6 | 2023-24 | n=153: obs 0.15, fc 0.14, err mean -0.016, median +0.000 [-0.100, +0.040] | n=33: obs 0.50, fc 0.31, err mean -0.191, median -0.170 [-0.410, +0.010] | none |
| Blend | Grand Targhee (SNOTEL) | 6 | 2024-25 | n=152: obs 0.18, fc 0.13, err mean -0.046, median +0.000 [-0.105, +0.050] | n=36: obs 0.57, fc 0.20, err mean -0.369, median -0.305 [-0.575, -0.233] | none |
| Blend | Grand Targhee (SNOTEL) | 6 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.13, err mean -0.022, median +0.000 [-0.015, +0.068] | n=13 **thin**: obs 0.82, fc 0.34, err mean -0.485, median -0.420 [-0.660, -0.040] | none |
| Blend | Grand Targhee (SNOTEL) | 7 | 2020-21 | n=151: obs 0.16, fc 0.15, err mean -0.002, median +0.000 [-0.100, +0.070] | n=34: obs 0.51, fc 0.35, err mean -0.155, median -0.260 [-0.400, +0.108] | none |
| Blend | Grand Targhee (SNOTEL) | 7 | 2021-22 | n=152: obs 0.12, fc 0.10, err mean -0.020, median +0.000 [-0.100, +0.020] | n=22: obs 0.51, fc 0.20, err mean -0.311, median -0.300 [-0.400, -0.193] | none |
| Blend | Grand Targhee (SNOTEL) | 7 | 2022-23 | n=152: obs 0.15, fc 0.14, err mean -0.013, median +0.000 [-0.100, +0.090] | n=30: obs 0.50, fc 0.26, err mean -0.236, median -0.220 [-0.407, +0.055] | none |
| Blend | Grand Targhee (SNOTEL) | 7 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.024, median +0.000 [-0.100, +0.070] | n=33: obs 0.50, fc 0.27, err mean -0.232, median -0.300 [-0.470, -0.020] | none |
| Blend | Grand Targhee (SNOTEL) | 7 | 2024-25 | n=152: obs 0.18, fc 0.13, err mean -0.043, median +0.000 [-0.100, +0.040] | n=36: obs 0.57, fc 0.20, err mean -0.367, median -0.315 [-0.495, -0.223] | none |
| Blend | Grand Targhee (SNOTEL) | 7 | 2025-26 (stress test) | n=94: obs 0.15, fc 0.13, err mean -0.024, median +0.000 [-0.027, +0.097] | n=13 **thin**: obs 0.82, fc 0.27, err mean -0.548, median -0.510 [-0.640, -0.160] | none |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2020-21 | n=151: obs 0.07, fc 0.10, err mean +0.031, median +0.000 [-0.005, +0.055] | n=8 **thin**: obs 0.41, fc 0.30, err mean -0.115, median -0.175 [-0.285, +0.005] | none |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2021-22 | n=152: obs 0.08, fc 0.09, err mean +0.005, median +0.000 [-0.083, +0.040] | n=12 **thin**: obs 0.56, fc 0.45, err mean -0.110, median -0.135 [-0.220, -0.073] | none |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2022-23 | n=152: obs 0.08, fc 0.09, err mean +0.012, median +0.000 [-0.052, +0.080] | n=15 **thin**: obs 0.40, fc 0.22, err mean -0.183, median -0.200 [-0.320, -0.030] | none |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2023-24 | n=153: obs 0.10, fc 0.10, err mean +0.006, median +0.000 [-0.030, +0.040] | n=20: obs 0.50, fc 0.39, err mean -0.114, median -0.130 [-0.290, +0.055] | none |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.015, median +0.000 [-0.043, +0.030] | n=19 **thin**: obs 0.54, fc 0.37, err mean -0.172, median -0.220 [-0.345, +0.040] | none |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.08, err mean +0.012, median +0.000 [+0.000, +0.060] | n=9 **thin**: obs 0.48, fc 0.33, err mean -0.149, median -0.180 [-0.260, -0.070] | none |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2020-21 | n=151: obs 0.07, fc 0.10, err mean +0.033, median +0.000 [-0.070, +0.075] | n=8 **thin**: obs 0.41, fc 0.30, err mean -0.112, median -0.250 [-0.270, -0.085] | none |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2021-22 | n=152: obs 0.08, fc 0.08, err mean -0.005, median +0.000 [-0.093, +0.010] | n=12 **thin**: obs 0.56, fc 0.36, err mean -0.198, median -0.300 [-0.330, -0.060] | none |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean +0.003, median +0.000 [-0.083, +0.060] | n=15 **thin**: obs 0.40, fc 0.17, err mean -0.235, median -0.250 [-0.330, -0.135] | none |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2023-24 | n=153: obs 0.10, fc 0.10, err mean +0.003, median +0.000 [-0.050, +0.039] | n=20: obs 0.50, fc 0.32, err mean -0.178, median -0.265 [-0.320, -0.055] | none |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.019, median +0.000 [-0.062, +0.040] | n=19 **thin**: obs 0.54, fc 0.29, err mean -0.249, median -0.260 [-0.430, -0.050] | none |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.07, err mean +0.005, median +0.000 [-0.035, +0.040] | n=9 **thin**: obs 0.48, fc 0.30, err mean -0.181, median -0.200 [-0.310, -0.080] | none |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2020-21 | n=151: obs 0.07, fc 0.10, err mean +0.034, median +0.000 [-0.100, +0.045] | n=8 **thin**: obs 0.41, fc 0.30, err mean -0.109, median -0.245 [-0.300, -0.138] | none |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2021-22 | n=152: obs 0.08, fc 0.08, err mean -0.003, median +0.000 [-0.093, +0.010] | n=12 **thin**: obs 0.56, fc 0.31, err mean -0.246, median -0.290 [-0.435, +0.020] | none |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.002, median +0.000 [-0.093, +0.059] | n=15 **thin**: obs 0.40, fc 0.16, err mean -0.245, median -0.220 [-0.350, -0.120] | none |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2023-24 | n=153: obs 0.10, fc 0.10, err mean +0.004, median +0.000 [-0.040, +0.050] | n=20: obs 0.50, fc 0.32, err mean -0.177, median -0.210 [-0.370, +0.003] | none |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.017, median +0.000 [-0.070, +0.040] | n=19 **thin**: obs 0.54, fc 0.28, err mean -0.266, median -0.280 [-0.470, -0.105] | none |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.08, err mean +0.007, median +0.000 [-0.050, +0.032] | n=9 **thin**: obs 0.48, fc 0.19, err mean -0.283, median -0.260 [-0.360, -0.180] | none |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2020-21 | n=151: obs 0.07, fc 0.10, err mean +0.030, median +0.000 [-0.100, +0.035] | n=8 **thin**: obs 0.41, fc 0.24, err mean -0.170, median -0.265 [-0.360, -0.137] | none |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2021-22 | n=152: obs 0.08, fc 0.08, err mean -0.004, median +0.000 [-0.100, +0.000] | n=12 **thin**: obs 0.56, fc 0.30, err mean -0.253, median -0.300 [-0.358, -0.060] | none |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.002, median +0.000 [-0.093, +0.032] | n=15 **thin**: obs 0.40, fc 0.15, err mean -0.255, median -0.230 [-0.345, -0.120] | none |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2023-24 | n=153: obs 0.10, fc 0.10, err mean +0.000, median +0.000 [-0.070, +0.040] | n=20: obs 0.50, fc 0.28, err mean -0.222, median -0.240 [-0.393, -0.120] | none |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.019, median +0.000 [-0.083, +0.040] | n=19 **thin**: obs 0.54, fc 0.28, err mean -0.267, median -0.280 [-0.455, -0.075] | none |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.08, err mean +0.009, median +0.000 [-0.060, +0.060] | n=9 **thin**: obs 0.48, fc 0.24, err mean -0.233, median -0.250 [-0.400, -0.190] | none |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2020-21 | n=151: obs 0.07, fc 0.09, err mean +0.022, median +0.000 [-0.080, +0.030] | n=8 **thin**: obs 0.41, fc 0.19, err mean -0.219, median -0.290 [-0.347, -0.183] | none |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2021-22 | n=152: obs 0.08, fc 0.07, err mean -0.012, median +0.000 [-0.100, +0.000] | n=12 **thin**: obs 0.56, fc 0.20, err mean -0.357, median -0.300 [-0.425, -0.190] | none |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.004, median +0.000 [-0.100, +0.070] | n=15 **thin**: obs 0.40, fc 0.10, err mean -0.300, median -0.270 [-0.400, -0.155] | none |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2023-24 | n=153: obs 0.10, fc 0.09, err mean -0.005, median +0.000 [-0.070, +0.050] | n=20: obs 0.50, fc 0.26, err mean -0.238, median -0.245 [-0.375, -0.160] | none |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.017, median +0.000 [-0.073, +0.050] | n=19 **thin**: obs 0.54, fc 0.21, err mean -0.335, median -0.300 [-0.530, -0.115] | none |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.07, err mean +0.004, median +0.000 [-0.052, +0.063] | n=9 **thin**: obs 0.48, fc 0.14, err mean -0.333, median -0.340 [-0.400, -0.280] | none |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2020-21 | n=151: obs 0.07, fc 0.08, err mean +0.009, median +0.000 [-0.100, +0.025] | n=8 **thin**: obs 0.41, fc 0.12, err mean -0.295, median -0.290 [-0.350, -0.223] | none |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2021-22 | n=152: obs 0.08, fc 0.06, err mean -0.020, median +0.000 [-0.100, +0.000] | n=12 **thin**: obs 0.56, fc 0.15, err mean -0.406, median -0.300 [-0.463, -0.242] | none |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.005, median +0.000 [-0.100, +0.060] | n=15 **thin**: obs 0.40, fc 0.09, err mean -0.313, median -0.300 [-0.420, -0.185] | none |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2023-24 | n=153: obs 0.10, fc 0.09, err mean -0.007, median +0.000 [-0.080, +0.070] | n=20: obs 0.50, fc 0.23, err mean -0.275, median -0.275 [-0.407, -0.160] | none |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.014, median +0.000 [-0.060, +0.050] | n=19 **thin**: obs 0.54, fc 0.21, err mean -0.335, median -0.340 [-0.535, -0.055] | none |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.08, err mean +0.012, median +0.000 [-0.040, +0.080] | n=9 **thin**: obs 0.48, fc 0.21, err mean -0.267, median -0.310 [-0.400, -0.130] | none |
| Blend | Grizzly Peak (SNOTEL) | 7 | 2020-21 | n=151: obs 0.07, fc 0.06, err mean -0.009, median +0.000 [-0.100, +0.020] | n=8 **thin**: obs 0.41, fc 0.07, err mean -0.345, median -0.345 [-0.420, -0.270] | none |
| Blend | Grizzly Peak (SNOTEL) | 7 | 2021-22 | n=152: obs 0.08, fc 0.05, err mean -0.030, median +0.000 [-0.100, +0.000] | n=12 **thin**: obs 0.56, fc 0.12, err mean -0.440, median -0.325 [-0.442, -0.298] | none |
| Blend | Grizzly Peak (SNOTEL) | 7 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.005, median +0.000 [-0.100, +0.060] | n=15 **thin**: obs 0.40, fc 0.06, err mean -0.339, median -0.300 [-0.420, -0.210] | none |
| Blend | Grizzly Peak (SNOTEL) | 7 | 2023-24 | n=153: obs 0.10, fc 0.10, err mean +0.005, median +0.000 [-0.041, +0.050] | n=20: obs 0.50, fc 0.20, err mean -0.298, median -0.295 [-0.400, -0.125] | none |
| Blend | Grizzly Peak (SNOTEL) | 7 | 2024-25 | n=152: obs 0.11, fc 0.09, err mean -0.018, median +0.000 [-0.053, +0.050] | n=19 **thin**: obs 0.54, fc 0.17, err mean -0.375, median -0.300 [-0.550, -0.180] | none |
| Blend | Grizzly Peak (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.07, fc 0.08, err mean +0.010, median +0.000 [-0.050, +0.072] | n=9 **thin**: obs 0.48, fc 0.17, err mean -0.312, median -0.300 [-0.400, -0.070] | none |
| Blend | Independence Pass (SNOTEL) | 1 | 2020-21 | n=151: obs 0.08, fc 0.09, err mean +0.012, median +0.000 [-0.005, +0.030] | n=12 **thin**: obs 0.43, fc 0.38, err mean -0.048, median -0.035 [-0.173, +0.060] | none |
| Blend | Independence Pass (SNOTEL) | 1 | 2021-22 | n=152: obs 0.08, fc 0.11, err mean +0.027, median +0.000 [-0.005, +0.050] | n=14 **thin**: obs 0.39, fc 0.53, err mean +0.139, median +0.150 [-0.082, +0.252] | none |
| Blend | Independence Pass (SNOTEL) | 1 | 2022-23 | n=152: obs 0.10, fc 0.12, err mean +0.028, median +0.000 [-0.100, +0.073] | n=18 **thin**: obs 0.36, fc 0.36, err mean +0.001, median -0.025 [-0.222, +0.120] | none |
| Blend | Independence Pass (SNOTEL) | 1 | 2023-24 | n=153: obs 0.10, fc 0.09, err mean -0.016, median +0.000 [-0.070, +0.000] | n=22: obs 0.42, fc 0.26, err mean -0.163, median -0.245 [-0.290, -0.020] | none |
| Blend | Independence Pass (SNOTEL) | 1 | 2024-25 | n=152: obs 0.08, fc 0.07, err mean -0.015, median +0.000 [-0.012, +0.010] | n=20: obs 0.47, fc 0.30, err mean -0.170, median -0.235 [-0.370, -0.055] | none |
| Blend | Independence Pass (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.07, err mean +0.007, median +0.000 [+0.000, +0.010] | n=11 **thin**: obs 0.39, fc 0.34, err mean -0.054, median -0.080 [-0.255, +0.010] | none |
| Blend | Independence Pass (SNOTEL) | 2 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.033, median +0.000 [+0.000, +0.045] | n=12 **thin**: obs 0.43, fc 0.47, err mean +0.034, median +0.035 [-0.022, +0.110] | none |
| Blend | Independence Pass (SNOTEL) | 2 | 2021-22 | n=152: obs 0.08, fc 0.10, err mean +0.018, median +0.000 [-0.055, +0.030] | n=14 **thin**: obs 0.39, fc 0.52, err mean +0.123, median +0.155 [+0.025, +0.275] | none |
| Blend | Independence Pass (SNOTEL) | 2 | 2022-23 | n=152: obs 0.10, fc 0.09, err mean -0.002, median +0.000 [-0.100, +0.040] | n=18 **thin**: obs 0.36, fc 0.27, err mean -0.085, median -0.090 [-0.300, +0.052] | none |
| Blend | Independence Pass (SNOTEL) | 2 | 2023-24 | n=153: obs 0.10, fc 0.07, err mean -0.027, median +0.000 [-0.100, +0.000] | n=22: obs 0.42, fc 0.23, err mean -0.190, median -0.220 [-0.298, -0.112] | none |
| Blend | Independence Pass (SNOTEL) | 2 | 2024-25 | n=152: obs 0.08, fc 0.06, err mean -0.025, median +0.000 [-0.003, +0.010] | n=20: obs 0.47, fc 0.26, err mean -0.214, median -0.230 [-0.397, -0.082] | none |
| Blend | Independence Pass (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.010, median +0.000 [-0.010, +0.010] | n=11 **thin**: obs 0.39, fc 0.27, err mean -0.125, median -0.141 [-0.285, -0.015] | none |
| Blend | Independence Pass (SNOTEL) | 3 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.036, median +0.000 [+0.000, +0.055] | n=12 **thin**: obs 0.43, fc 0.39, err mean -0.041, median -0.025 [-0.142, +0.055] | none |
| Blend | Independence Pass (SNOTEL) | 3 | 2021-22 | n=152: obs 0.08, fc 0.10, err mean +0.018, median +0.000 [-0.032, +0.012] | n=14 **thin**: obs 0.39, fc 0.48, err mean +0.087, median +0.120 [-0.150, +0.240] | none |
| Blend | Independence Pass (SNOTEL) | 3 | 2022-23 | n=152: obs 0.10, fc 0.09, err mean -0.009, median +0.000 [-0.100, +0.020] | n=18 **thin**: obs 0.36, fc 0.23, err mean -0.123, median -0.150 [-0.283, +0.033] | none |
| Blend | Independence Pass (SNOTEL) | 3 | 2023-24 | n=153: obs 0.10, fc 0.07, err mean -0.030, median +0.000 [-0.100, +0.000] | n=22: obs 0.42, fc 0.21, err mean -0.209, median -0.230 [-0.290, -0.133] | none |
| Blend | Independence Pass (SNOTEL) | 3 | 2024-25 | n=152: obs 0.08, fc 0.06, err mean -0.026, median +0.000 [-0.015, +0.010] | n=20: obs 0.47, fc 0.23, err mean -0.248, median -0.255 [-0.395, -0.093] | none |
| Blend | Independence Pass (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.05, err mean -0.015, median +0.000 [-0.052, +0.000] | n=11 **thin**: obs 0.39, fc 0.20, err mean -0.192, median -0.220 [-0.280, -0.095] | none |
| Blend | Independence Pass (SNOTEL) | 4 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.032, median +0.000 [-0.030, +0.030] | n=12 **thin**: obs 0.43, fc 0.30, err mean -0.131, median -0.135 [-0.280, +0.025] | none |
| Blend | Independence Pass (SNOTEL) | 4 | 2021-22 | n=152: obs 0.08, fc 0.09, err mean +0.014, median +0.000 [-0.035, +0.010] | n=14 **thin**: obs 0.39, fc 0.45, err mean +0.054, median +0.070 [-0.065, +0.240] | none |
| Blend | Independence Pass (SNOTEL) | 4 | 2022-23 | n=152: obs 0.10, fc 0.09, err mean -0.009, median +0.000 [-0.100, +0.023] | n=18 **thin**: obs 0.36, fc 0.21, err mean -0.149, median -0.200 [-0.300, -0.023] | none |
| Blend | Independence Pass (SNOTEL) | 4 | 2023-24 | n=153: obs 0.10, fc 0.06, err mean -0.038, median +0.000 [-0.100, +0.000] | n=22: obs 0.42, fc 0.19, err mean -0.236, median -0.265 [-0.315, -0.175] | none |
| Blend | Independence Pass (SNOTEL) | 4 | 2024-25 | n=152: obs 0.08, fc 0.06, err mean -0.028, median +0.000 [-0.030, +0.010] | n=20: obs 0.47, fc 0.22, err mean -0.254, median -0.260 [-0.402, -0.065] | none |
| Blend | Independence Pass (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.04, err mean -0.019, median +0.000 [-0.070, +0.002] | n=11 **thin**: obs 0.39, fc 0.19, err mean -0.203, median -0.230 [-0.270, -0.130] | none |
| Blend | Independence Pass (SNOTEL) | 5 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.036, median +0.000 [-0.015, +0.060] | n=12 **thin**: obs 0.43, fc 0.26, err mean -0.173, median -0.280 [-0.335, -0.007] | none |
| Blend | Independence Pass (SNOTEL) | 5 | 2021-22 | n=152: obs 0.08, fc 0.08, err mean +0.005, median +0.000 [-0.078, +0.000] | n=14 **thin**: obs 0.39, fc 0.36, err mean -0.031, median +0.025 [-0.127, +0.100] | none |
| Blend | Independence Pass (SNOTEL) | 5 | 2022-23 | n=152: obs 0.10, fc 0.09, err mean -0.007, median +0.000 [-0.100, +0.020] | n=18 **thin**: obs 0.36, fc 0.18, err mean -0.174, median -0.185 [-0.300, -0.090] | none |
| Blend | Independence Pass (SNOTEL) | 5 | 2023-24 | n=153: obs 0.10, fc 0.06, err mean -0.045, median +0.000 [-0.100, +0.000] | n=22: obs 0.42, fc 0.17, err mean -0.253, median -0.260 [-0.307, -0.220] | none |
| Blend | Independence Pass (SNOTEL) | 5 | 2024-25 | n=152: obs 0.08, fc 0.06, err mean -0.028, median +0.000 [+0.000, +0.010] | n=20: obs 0.47, fc 0.19, err mean -0.283, median -0.285 [-0.418, -0.078] | none |
| Blend | Independence Pass (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.04, err mean -0.020, median +0.000 [-0.080, +0.010] | n=11 **thin**: obs 0.39, fc 0.16, err mean -0.229, median -0.220 [-0.295, -0.120] | none |
| Blend | Independence Pass (SNOTEL) | 6 | 2020-21 | n=151: obs 0.08, fc 0.11, err mean +0.033, median +0.000 [-0.040, +0.065] | n=12 **thin**: obs 0.43, fc 0.30, err mean -0.130, median -0.155 [-0.340, -0.033] | none |
| Blend | Independence Pass (SNOTEL) | 6 | 2021-22 | n=152: obs 0.08, fc 0.08, err mean +0.002, median +0.000 [-0.073, +0.000] | n=14 **thin**: obs 0.39, fc 0.31, err mean -0.078, median -0.070 [-0.200, +0.053] | none |
| Blend | Independence Pass (SNOTEL) | 6 | 2022-23 | n=152: obs 0.10, fc 0.08, err mean -0.012, median +0.000 [-0.100, +0.023] | n=18 **thin**: obs 0.36, fc 0.16, err mean -0.197, median -0.245 [-0.300, -0.082] | none |
| Blend | Independence Pass (SNOTEL) | 6 | 2023-24 | n=153: obs 0.10, fc 0.06, err mean -0.045, median +0.000 [-0.100, +0.000] | n=22: obs 0.42, fc 0.15, err mean -0.271, median -0.300 [-0.358, -0.220] | none |
| Blend | Independence Pass (SNOTEL) | 6 | 2024-25 | n=152: obs 0.08, fc 0.06, err mean -0.024, median +0.000 [-0.047, +0.005] | n=20: obs 0.47, fc 0.18, err mean -0.299, median -0.295 [-0.385, -0.200] | none |
| Blend | Independence Pass (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.04, err mean -0.018, median +0.000 [-0.055, +0.000] | n=11 **thin**: obs 0.39, fc 0.16, err mean -0.227, median -0.170 [-0.290, -0.105] | none |
| Blend | Independence Pass (SNOTEL) | 7 | 2020-21 | n=151: obs 0.08, fc 0.10, err mean +0.026, median +0.000 [-0.040, +0.020] | n=12 **thin**: obs 0.43, fc 0.25, err mean -0.188, median -0.170 [-0.318, -0.120] | none |
| Blend | Independence Pass (SNOTEL) | 7 | 2021-22 | n=152: obs 0.08, fc 0.08, err mean +0.005, median +0.000 [-0.002, +0.030] | n=14 **thin**: obs 0.39, fc 0.27, err mean -0.121, median -0.110 [-0.322, +0.093] | none |
| Blend | Independence Pass (SNOTEL) | 7 | 2022-23 | n=152: obs 0.10, fc 0.08, err mean -0.012, median +0.000 [-0.100, +0.040] | n=18 **thin**: obs 0.36, fc 0.15, err mean -0.208, median -0.300 [-0.300, -0.060] | none |
| Blend | Independence Pass (SNOTEL) | 7 | 2023-24 | n=153: obs 0.10, fc 0.06, err mean -0.044, median +0.000 [-0.100, +0.000] | n=22: obs 0.42, fc 0.14, err mean -0.285, median -0.300 [-0.378, -0.183] | none |
| Blend | Independence Pass (SNOTEL) | 7 | 2024-25 | n=152: obs 0.08, fc 0.06, err mean -0.028, median +0.000 [-0.023, +0.002] | n=20: obs 0.47, fc 0.16, err mean -0.315, median -0.300 [-0.362, -0.237] | none |
| Blend | Independence Pass (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.04, err mean -0.022, median +0.000 [-0.065, +0.000] | n=11 **thin**: obs 0.39, fc 0.11, err mean -0.278, median -0.270 [-0.290, -0.210] | none |
| Blend | Loveland Basin (SNOTEL) | 1 | 2020-21 | n=151: obs 0.08, fc 0.10, err mean +0.022, median +0.000 [-0.015, +0.050] | n=9 **thin**: obs 0.44, fc 0.45, err mean +0.010, median +0.020 [-0.070, +0.130] | none |
| Blend | Loveland Basin (SNOTEL) | 1 | 2021-22 | n=152: obs 0.07, fc 0.09, err mean +0.013, median +0.000 [-0.070, +0.060] | n=8 **thin**: obs 0.51, fc 0.57, err mean +0.060, median +0.040 [-0.040, +0.173] | none |
| Blend | Loveland Basin (SNOTEL) | 1 | 2022-23 | n=152: obs 0.08, fc 0.09, err mean +0.012, median +0.000 [-0.063, +0.060] | n=11 **thin**: obs 0.37, fc 0.37, err mean -0.005, median -0.020 [-0.100, +0.070] | none |
| Blend | Loveland Basin (SNOTEL) | 1 | 2023-24 | n=153: obs 0.09, fc 0.10, err mean +0.012, median +0.000 [+0.000, +0.030] | n=19 **thin**: obs 0.42, fc 0.41, err mean -0.007, median -0.010 [-0.095, +0.075] | none |
| Blend | Loveland Basin (SNOTEL) | 1 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean -0.001, median +0.000 [-0.002, +0.030] | n=18 **thin**: obs 0.46, fc 0.38, err mean -0.076, median -0.120 [-0.250, +0.125] | none |
| Blend | Loveland Basin (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.08, err mean +0.017, median +0.000 [+0.000, +0.022] | n=9 **thin**: obs 0.40, fc 0.35, err mean -0.047, median -0.160 [-0.180, +0.110] | none |
| Blend | Loveland Basin (SNOTEL) | 2 | 2020-21 | n=151: obs 0.08, fc 0.10, err mean +0.024, median +0.000 [-0.060, +0.025] | n=9 **thin**: obs 0.44, fc 0.43, err mean -0.019, median -0.040 [-0.120, +0.000] | none |
| Blend | Loveland Basin (SNOTEL) | 2 | 2021-22 | n=152: obs 0.07, fc 0.08, err mean +0.003, median +0.000 [-0.093, +0.012] | n=8 **thin**: obs 0.51, fc 0.51, err mean -0.005, median +0.005 [-0.125, +0.155] | none |
| Blend | Loveland Basin (SNOTEL) | 2 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean +0.003, median +0.000 [-0.100, +0.043] | n=11 **thin**: obs 0.37, fc 0.28, err mean -0.096, median -0.090 [-0.195, -0.045] | none |
| Blend | Loveland Basin (SNOTEL) | 2 | 2023-24 | n=153: obs 0.09, fc 0.10, err mean +0.009, median +0.000 [-0.040, +0.039] | n=19 **thin**: obs 0.42, fc 0.35, err mean -0.069, median -0.060 [-0.190, +0.070] | none |
| Blend | Loveland Basin (SNOTEL) | 2 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean -0.005, median +0.000 [-0.060, +0.030] | n=18 **thin**: obs 0.46, fc 0.31, err mean -0.143, median -0.185 [-0.265, +0.050] | none |
| Blend | Loveland Basin (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.07, err mean +0.011, median +0.000 [+0.000, +0.030] | n=9 **thin**: obs 0.40, fc 0.32, err mean -0.083, median -0.100 [-0.210, +0.050] | none |
| Blend | Loveland Basin (SNOTEL) | 3 | 2020-21 | n=151: obs 0.08, fc 0.10, err mean +0.025, median +0.000 [-0.065, +0.025] | n=9 **thin**: obs 0.44, fc 0.40, err mean -0.041, median -0.090 [-0.220, +0.070] | none |
| Blend | Loveland Basin (SNOTEL) | 3 | 2021-22 | n=152: obs 0.07, fc 0.08, err mean +0.005, median +0.000 [-0.100, +0.010] | n=8 **thin**: obs 0.51, fc 0.43, err mean -0.080, median -0.100 [-0.268, +0.080] | none |
| Blend | Loveland Basin (SNOTEL) | 3 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.002, median +0.000 [-0.100, +0.030] | n=11 **thin**: obs 0.37, fc 0.26, err mean -0.111, median -0.110 [-0.210, -0.040] | none |
| Blend | Loveland Basin (SNOTEL) | 3 | 2023-24 | n=153: obs 0.09, fc 0.10, err mean +0.010, median +0.000 [-0.040, +0.040] | n=19 **thin**: obs 0.42, fc 0.34, err mean -0.077, median -0.110 [-0.250, +0.050] | none |
| Blend | Loveland Basin (SNOTEL) | 3 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean -0.003, median +0.000 [-0.063, +0.040] | n=18 **thin**: obs 0.46, fc 0.29, err mean -0.169, median -0.185 [-0.340, +0.007] | none |
| Blend | Loveland Basin (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.08, err mean +0.012, median +0.000 [-0.007, +0.030] | n=9 **thin**: obs 0.40, fc 0.22, err mean -0.182, median -0.220 [-0.260, -0.130] | none |
| Blend | Loveland Basin (SNOTEL) | 4 | 2020-21 | n=151: obs 0.08, fc 0.10, err mean +0.021, median +0.000 [-0.075, +0.015] | n=9 **thin**: obs 0.44, fc 0.34, err mean -0.109, median -0.230 [-0.260, +0.310] | none |
| Blend | Loveland Basin (SNOTEL) | 4 | 2021-22 | n=152: obs 0.07, fc 0.08, err mean +0.004, median +0.000 [-0.100, +0.000] | n=8 **thin**: obs 0.51, fc 0.43, err mean -0.084, median -0.120 [-0.272, +0.015] | none |
| Blend | Loveland Basin (SNOTEL) | 4 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.002, median +0.000 [-0.090, +0.012] | n=11 **thin**: obs 0.37, fc 0.22, err mean -0.149, median -0.130 [-0.285, -0.045] | none |
| Blend | Loveland Basin (SNOTEL) | 4 | 2023-24 | n=153: obs 0.09, fc 0.10, err mean +0.007, median +0.000 [-0.070, +0.020] | n=19 **thin**: obs 0.42, fc 0.29, err mean -0.128, median -0.140 [-0.260, -0.045] | none |
| Blend | Loveland Basin (SNOTEL) | 4 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean -0.005, median +0.000 [-0.063, +0.030] | n=18 **thin**: obs 0.46, fc 0.28, err mean -0.179, median -0.240 [-0.313, -0.037] | none |
| Blend | Loveland Basin (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.08, err mean +0.014, median +0.000 [-0.005, +0.050] | n=9 **thin**: obs 0.40, fc 0.27, err mean -0.135, median -0.210 [-0.260, -0.050] | none |
| Blend | Loveland Basin (SNOTEL) | 5 | 2020-21 | n=151: obs 0.08, fc 0.09, err mean +0.013, median +0.000 [-0.060, +0.015] | n=9 **thin**: obs 0.44, fc 0.24, err mean -0.207, median -0.230 [-0.300, -0.150] | none |
| Blend | Loveland Basin (SNOTEL) | 5 | 2021-22 | n=152: obs 0.07, fc 0.07, err mean -0.004, median +0.000 [-0.100, +0.000] | n=8 **thin**: obs 0.51, fc 0.27, err mean -0.242, median -0.345 [-0.377, -0.085] | none |
| Blend | Loveland Basin (SNOTEL) | 5 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.004, median +0.000 [-0.100, +0.022] | n=11 **thin**: obs 0.37, fc 0.14, err mean -0.229, median -0.220 [-0.355, -0.140] | none |
| Blend | Loveland Basin (SNOTEL) | 5 | 2023-24 | n=153: obs 0.09, fc 0.09, err mean +0.002, median +0.000 [-0.080, +0.050] | n=19 **thin**: obs 0.42, fc 0.28, err mean -0.142, median -0.140 [-0.270, -0.070] | none |
| Blend | Loveland Basin (SNOTEL) | 5 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean -0.004, median +0.000 [-0.060, +0.050] | n=18 **thin**: obs 0.46, fc 0.21, err mean -0.248, median -0.250 [-0.375, -0.040] | none |
| Blend | Loveland Basin (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.07, err mean +0.010, median +0.000 [-0.013, +0.042] | n=9 **thin**: obs 0.40, fc 0.17, err mean -0.233, median -0.300 [-0.300, -0.210] | none |
| Blend | Loveland Basin (SNOTEL) | 6 | 2020-21 | n=151: obs 0.08, fc 0.08, err mean -0.001, median +0.000 [-0.095, +0.010] | n=9 **thin**: obs 0.44, fc 0.17, err mean -0.270, median -0.230 [-0.310, -0.130] | none |
| Blend | Loveland Basin (SNOTEL) | 6 | 2021-22 | n=152: obs 0.07, fc 0.06, err mean -0.012, median +0.000 [-0.100, +0.000] | n=8 **thin**: obs 0.51, fc 0.19, err mean -0.325, median -0.410 [-0.465, -0.215] | none |
| Blend | Loveland Basin (SNOTEL) | 6 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.005, median +0.000 [-0.100, +0.040] | n=11 **thin**: obs 0.37, fc 0.14, err mean -0.230, median -0.260 [-0.350, -0.140] | none |
| Blend | Loveland Basin (SNOTEL) | 6 | 2023-24 | n=153: obs 0.09, fc 0.09, err mean -0.000, median +0.000 [-0.090, +0.050] | n=19 **thin**: obs 0.42, fc 0.25, err mean -0.176, median -0.180 [-0.285, -0.120] | none |
| Blend | Loveland Basin (SNOTEL) | 6 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean +0.000, median +0.000 [-0.050, +0.050] | n=18 **thin**: obs 0.46, fc 0.22, err mean -0.233, median -0.270 [-0.398, -0.007] | none |
| Blend | Loveland Basin (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.08, err mean +0.017, median +0.000 [-0.005, +0.063] | n=9 **thin**: obs 0.40, fc 0.23, err mean -0.168, median -0.260 [-0.300, -0.080] | none |
| Blend | Loveland Basin (SNOTEL) | 7 | 2020-21 | n=151: obs 0.08, fc 0.06, err mean -0.018, median +0.000 [-0.100, +0.000] | n=9 **thin**: obs 0.44, fc 0.08, err mean -0.367, median -0.300 [-0.380, -0.190] | none |
| Blend | Loveland Basin (SNOTEL) | 7 | 2021-22 | n=152: obs 0.07, fc 0.05, err mean -0.023, median +0.000 [-0.100, +0.000] | n=8 **thin**: obs 0.51, fc 0.15, err mean -0.365, median -0.400 [-0.453, -0.347] | none |
| Blend | Loveland Basin (SNOTEL) | 7 | 2022-23 | n=152: obs 0.08, fc 0.08, err mean -0.005, median +0.000 [-0.100, +0.040] | n=11 **thin**: obs 0.37, fc 0.10, err mean -0.270, median -0.280 [-0.370, -0.200] | none |
| Blend | Loveland Basin (SNOTEL) | 7 | 2023-24 | n=153: obs 0.09, fc 0.10, err mean +0.011, median +0.000 [-0.080, +0.070] | n=19 **thin**: obs 0.42, fc 0.22, err mean -0.199, median -0.220 [-0.330, -0.075] | none |
| Blend | Loveland Basin (SNOTEL) | 7 | 2024-25 | n=152: obs 0.09, fc 0.09, err mean -0.004, median +0.000 [-0.090, +0.073] | n=18 **thin**: obs 0.46, fc 0.17, err mean -0.282, median -0.265 [-0.400, -0.152] | none |
| Blend | Loveland Basin (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.06, fc 0.08, err mean +0.015, median +0.000 [-0.033, +0.040] | n=9 **thin**: obs 0.40, fc 0.19, err mean -0.212, median -0.270 [-0.300, -0.070] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2020-21 | n=151: obs 0.12, fc 0.15, err mean +0.029, median +0.000 [+0.000, +0.060] | n=26: obs 0.47, fc 0.54, err mean +0.072, median +0.085 [-0.095, +0.180] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2021-22 | n=152: obs 0.13, fc 0.12, err mean -0.006, median +0.000 [-0.080, +0.010] | n=29: obs 0.54, fc 0.47, err mean -0.073, median -0.130 [-0.200, +0.060] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2022-23 | n=152: obs 0.17, fc 0.17, err mean +0.002, median +0.000 [-0.090, +0.050] | n=41: obs 0.48, fc 0.47, err mean -0.016, median -0.070 [-0.180, +0.090] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2023-24 | n=153: obs 0.15, fc 0.15, err mean -0.005, median +0.000 [-0.030, +0.030] | n=29: obs 0.61, fc 0.55, err mean -0.058, median -0.010 [-0.250, +0.090] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2024-25 | n=152: obs 0.17, fc 0.18, err mean +0.017, median +0.000 [-0.040, +0.050] | n=38: obs 0.55, fc 0.58, err mean +0.034, median +0.065 [-0.130, +0.167] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.19, err mean +0.033, median +0.000 [-0.027, +0.032] | n=32: obs 0.56, fc 0.65, err mean +0.090, median +0.010 [-0.130, +0.277] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2020-21 | n=151: obs 0.12, fc 0.12, err mean +0.002, median +0.000 [-0.030, +0.010] | n=26: obs 0.47, fc 0.46, err mean -0.006, median -0.020 [-0.163, +0.100] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2021-22 | n=152: obs 0.13, fc 0.10, err mean -0.023, median +0.000 [-0.100, +0.000] | n=29: obs 0.54, fc 0.39, err mean -0.152, median -0.170 [-0.280, -0.030] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2022-23 | n=152: obs 0.17, fc 0.14, err mean -0.032, median +0.000 [-0.100, +0.010] | n=41: obs 0.48, fc 0.37, err mean -0.111, median -0.150 [-0.250, +0.010] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.019, median +0.000 [-0.060, +0.010] | n=29: obs 0.61, fc 0.51, err mean -0.099, median -0.140 [-0.261, +0.070] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2024-25 | n=152: obs 0.17, fc 0.15, err mean -0.019, median +0.000 [-0.065, +0.022] | n=38: obs 0.55, fc 0.44, err mean -0.107, median -0.110 [-0.265, +0.005] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.14, err mean -0.010, median +0.000 [-0.090, +0.010] | n=32: obs 0.56, fc 0.50, err mean -0.063, median -0.100 [-0.213, +0.090] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2020-21 | n=151: obs 0.12, fc 0.12, err mean +0.000, median +0.000 [-0.040, +0.010] | n=26: obs 0.47, fc 0.44, err mean -0.027, median -0.060 [-0.182, +0.038] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2021-22 | n=152: obs 0.13, fc 0.10, err mean -0.031, median +0.000 [-0.100, +0.000] | n=29: obs 0.54, fc 0.34, err mean -0.199, median -0.220 [-0.300, -0.090] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2022-23 | n=152: obs 0.17, fc 0.14, err mean -0.035, median +0.000 [-0.100, +0.000] | n=41: obs 0.48, fc 0.35, err mean -0.136, median -0.170 [-0.280, -0.030] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2023-24 | n=153: obs 0.15, fc 0.12, err mean -0.029, median +0.000 [-0.070, +0.010] | n=29: obs 0.61, fc 0.46, err mean -0.151, median -0.140 [-0.300, -0.010] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2024-25 | n=152: obs 0.17, fc 0.14, err mean -0.025, median +0.000 [-0.070, +0.030] | n=38: obs 0.55, fc 0.40, err mean -0.152, median -0.125 [-0.300, -0.003] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.13, err mean -0.022, median +0.000 [-0.100, +0.010] | n=32: obs 0.56, fc 0.45, err mean -0.117, median -0.150 [-0.272, +0.052] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2020-21 | n=151: obs 0.12, fc 0.12, err mean +0.001, median +0.000 [-0.045, +0.000] | n=26: obs 0.47, fc 0.42, err mean -0.053, median -0.120 [-0.227, +0.108] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2021-22 | n=152: obs 0.13, fc 0.09, err mean -0.035, median +0.000 [-0.100, +0.000] | n=29: obs 0.54, fc 0.31, err mean -0.235, median -0.300 [-0.400, -0.010] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2022-23 | n=152: obs 0.17, fc 0.13, err mean -0.038, median +0.000 [-0.100, +0.000] | n=41: obs 0.48, fc 0.33, err mean -0.157, median -0.240 [-0.310, -0.040] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.025, median +0.000 [-0.090, +0.020] | n=29: obs 0.61, fc 0.42, err mean -0.183, median -0.210 [-0.330, -0.040] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2024-25 | n=152: obs 0.17, fc 0.14, err mean -0.023, median +0.000 [-0.060, +0.020] | n=38: obs 0.55, fc 0.38, err mean -0.171, median -0.165 [-0.307, -0.040] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.13, err mean -0.024, median +0.000 [-0.082, +0.020] | n=32: obs 0.56, fc 0.41, err mean -0.155, median -0.165 [-0.323, +0.035] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2020-21 | n=151: obs 0.11, fc 0.12, err mean +0.008, median +0.000 [-0.090, +0.020] | n=25: obs 0.47, fc 0.42, err mean -0.055, median -0.170 [-0.300, +0.090] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2021-22 | n=152: obs 0.13, fc 0.09, err mean -0.039, median +0.000 [-0.100, +0.000] | n=29: obs 0.54, fc 0.29, err mean -0.247, median -0.291 [-0.440, -0.160] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2022-23 | n=152: obs 0.17, fc 0.13, err mean -0.042, median +0.000 [-0.100, +0.010] | n=41: obs 0.48, fc 0.27, err mean -0.209, median -0.240 [-0.330, -0.100] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.024, median +0.000 [-0.080, +0.040] | n=29: obs 0.61, fc 0.34, err mean -0.262, median -0.300 [-0.440, -0.050] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2024-25 | n=152: obs 0.17, fc 0.14, err mean -0.029, median +0.000 [-0.100, +0.020] | n=38: obs 0.55, fc 0.33, err mean -0.218, median -0.200 [-0.325, -0.087] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.14, err mean -0.014, median +0.000 [-0.090, +0.042] | n=32: obs 0.56, fc 0.41, err mean -0.153, median -0.115 [-0.307, -0.035] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2020-21 | n=151: obs 0.11, fc 0.12, err mean +0.005, median +0.000 [-0.085, +0.040] | n=25: obs 0.45, fc 0.33, err mean -0.125, median -0.210 [-0.360, +0.170] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2021-22 | n=152: obs 0.13, fc 0.09, err mean -0.041, median +0.000 [-0.100, +0.000] | n=29: obs 0.54, fc 0.27, err mean -0.270, median -0.270 [-0.440, -0.070] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2022-23 | n=152: obs 0.17, fc 0.13, err mean -0.041, median +0.000 [-0.100, +0.010] | n=41: obs 0.48, fc 0.23, err mean -0.251, median -0.270 [-0.350, -0.130] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2023-24 | n=153: obs 0.15, fc 0.13, err mean -0.021, median +0.000 [-0.100, +0.060] | n=29: obs 0.61, fc 0.31, err mean -0.300, median -0.290 [-0.500, -0.100] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2024-25 | n=152: obs 0.17, fc 0.13, err mean -0.035, median +0.000 [-0.100, +0.020] | n=38: obs 0.55, fc 0.29, err mean -0.259, median -0.220 [-0.408, -0.122] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.13, err mean -0.025, median +0.000 [-0.080, +0.043] | n=32: obs 0.56, fc 0.32, err mean -0.241, median -0.225 [-0.385, -0.030] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2020-21 | n=151: obs 0.11, fc 0.14, err mean +0.026, median +0.000 [-0.095, +0.115] | n=25: obs 0.46, fc 0.39, err mean -0.073, median -0.260 [-0.400, +0.320] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2021-22 | n=152: obs 0.13, fc 0.09, err mean -0.037, median +0.000 [-0.100, +0.010] | n=29: obs 0.54, fc 0.26, err mean -0.286, median -0.290 [-0.480, -0.020] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2022-23 | n=152: obs 0.17, fc 0.13, err mean -0.038, median +0.000 [-0.100, +0.030] | n=41: obs 0.48, fc 0.25, err mean -0.237, median -0.250 [-0.380, -0.100] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2023-24 | n=153: obs 0.15, fc 0.12, err mean -0.033, median +0.000 [-0.070, +0.050] | n=29: obs 0.61, fc 0.25, err mean -0.362, median -0.390 [-0.560, -0.070] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2024-25 | n=152: obs 0.17, fc 0.13, err mean -0.033, median +0.000 [-0.100, +0.030] | n=38: obs 0.55, fc 0.31, err mean -0.243, median -0.230 [-0.410, -0.115] | none |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.15, fc 0.13, err mean -0.027, median +0.000 [-0.093, +0.090] | n=32: obs 0.56, fc 0.29, err mean -0.276, median -0.275 [-0.413, -0.082] | none |
| Blend | Snowbird (SNOTEL) | 1 | 2020-21 | n=151: obs 0.16, fc 0.14, err mean -0.018, median +0.000 [-0.080, +0.025] | n=31: obs 0.64, fc 0.51, err mean -0.122, median -0.180 [-0.370, +0.140] | n=40: obs 0.45, fc 0.42, err mean -0.033, median -0.020 [-0.210, +0.140] |
| Blend | Snowbird (SNOTEL) | 1 | 2021-22 | n=152: obs 0.15, fc 0.16, err mean +0.002, median +0.000 [+0.000, +0.000] | n=27: obs 0.72, fc 0.68, err mean -0.036, median -0.020 [-0.235, +0.230] | n=32: obs 0.60, fc 0.62, err mean +0.017, median -0.005 [-0.103, +0.255] |
| Blend | Snowbird (SNOTEL) | 1 | 2022-23 | n=152: obs 0.31, fc 0.33, err mean +0.020, median +0.000 [-0.100, +0.073] | n=60: obs 0.70, fc 0.72, err mean +0.026, median -0.060 [-0.263, +0.245] | n=70: obs 0.56, fc 0.67, err mean +0.106, median +0.025 [-0.148, +0.290] |
| Blend | Snowbird (SNOTEL) | 1 | 2023-24 | n=153: obs 0.25, fc 0.28, err mean +0.026, median +0.000 [-0.020, +0.060] | n=51: obs 0.68, fc 0.65, err mean -0.031, median -0.020 [-0.200, +0.210] | n=62: obs 0.53, fc 0.64, err mean +0.110, median +0.095 [-0.093, +0.305] |
| Blend | Snowbird (SNOTEL) | 1 | 2024-25 | n=152: obs 0.21, fc 0.24, err mean +0.032, median +0.000 [-0.010, +0.062] | n=38: obs 0.73, fc 0.74, err mean +0.009, median -0.055 [-0.260, +0.197] | n=47: obs 0.59, fc 0.64, err mean +0.048, median +0.040 [-0.155, +0.190] |
| Blend | Snowbird (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.21, err mean +0.023, median +0.000 [+0.000, +0.020] | n=29: obs 0.88, fc 0.89, err mean +0.012, median +0.040 [-0.200, +0.270] | n=28: obs 0.81, fc 0.83, err mean +0.019, median +0.085 [-0.100, +0.263] |
| Blend | Snowbird (SNOTEL) | 2 | 2020-21 | n=151: obs 0.16, fc 0.11, err mean -0.054, median +0.000 [-0.100, +0.000] | n=32: obs 0.62, fc 0.42, err mean -0.203, median -0.255 [-0.478, -0.005] | n=41: obs 0.45, fc 0.34, err mean -0.107, median -0.100 [-0.270, +0.050] |
| Blend | Snowbird (SNOTEL) | 2 | 2021-22 | n=152: obs 0.15, fc 0.11, err mean -0.044, median +0.000 [-0.060, +0.000] | n=27: obs 0.72, fc 0.50, err mean -0.219, median -0.210 [-0.420, +0.130] | n=32: obs 0.60, fc 0.46, err mean -0.143, median -0.065 [-0.387, +0.150] |
| Blend | Snowbird (SNOTEL) | 2 | 2022-23 | n=152: obs 0.31, fc 0.28, err mean -0.029, median +0.000 [-0.123, +0.020] | n=60: obs 0.70, fc 0.61, err mean -0.088, median -0.150 [-0.320, +0.183] | n=70: obs 0.56, fc 0.56, err mean -0.005, median -0.035 [-0.250, +0.217] |
| Blend | Snowbird (SNOTEL) | 2 | 2023-24 | n=153: obs 0.25, fc 0.24, err mean -0.012, median +0.000 [-0.090, +0.060] | n=51: obs 0.68, fc 0.55, err mean -0.128, median -0.110 [-0.270, +0.110] | n=62: obs 0.53, fc 0.55, err mean +0.025, median +0.065 [-0.150, +0.200] |
| Blend | Snowbird (SNOTEL) | 2 | 2024-25 | n=152: obs 0.21, fc 0.21, err mean +0.002, median +0.000 [-0.043, +0.030] | n=38: obs 0.73, fc 0.59, err mean -0.141, median -0.185 [-0.355, +0.135] | n=47: obs 0.59, fc 0.55, err mean -0.047, median -0.040 [-0.290, +0.160] |
| Blend | Snowbird (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.18, err mean -0.002, median +0.000 [+0.000, +0.020] | n=29: obs 0.88, fc 0.75, err mean -0.121, median -0.020 [-0.320, +0.130] | n=28: obs 0.81, fc 0.69, err mean -0.120, median -0.015 [-0.257, +0.135] |
| Blend | Snowbird (SNOTEL) | 3 | 2020-21 | n=151: obs 0.16, fc 0.09, err mean -0.071, median +0.000 [-0.100, +0.000] | n=32: obs 0.62, fc 0.33, err mean -0.296, median -0.370 [-0.535, -0.012] | n=41: obs 0.45, fc 0.28, err mean -0.176, median -0.190 [-0.380, +0.060] |
| Blend | Snowbird (SNOTEL) | 3 | 2021-22 | n=152: obs 0.15, fc 0.09, err mean -0.060, median +0.000 [-0.052, +0.000] | n=27: obs 0.72, fc 0.39, err mean -0.333, median -0.300 [-0.535, +0.075] | n=32: obs 0.60, fc 0.37, err mean -0.231, median -0.090 [-0.485, +0.093] |
| Blend | Snowbird (SNOTEL) | 3 | 2022-23 | n=152: obs 0.31, fc 0.25, err mean -0.054, median +0.000 [-0.133, +0.000] | n=60: obs 0.70, fc 0.56, err mean -0.139, median -0.175 [-0.360, +0.070] | n=70: obs 0.56, fc 0.51, err mean -0.054, median -0.085 [-0.265, +0.110] |
| Blend | Snowbird (SNOTEL) | 3 | 2023-24 | n=153: obs 0.25, fc 0.24, err mean -0.009, median +0.000 [-0.070, +0.050] | n=51: obs 0.68, fc 0.56, err mean -0.118, median -0.090 [-0.300, +0.165] | n=62: obs 0.53, fc 0.57, err mean +0.045, median +0.050 [-0.137, +0.238] |
| Blend | Snowbird (SNOTEL) | 3 | 2024-25 | n=152: obs 0.21, fc 0.22, err mean +0.006, median +0.000 [-0.050, +0.033] | n=38: obs 0.73, fc 0.55, err mean -0.179, median -0.245 [-0.405, +0.080] | n=47: obs 0.59, fc 0.52, err mean -0.071, median -0.050 [-0.320, +0.200] |
| Blend | Snowbird (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.18, err mean -0.006, median +0.000 [+0.000, +0.020] | n=29: obs 0.88, fc 0.67, err mean -0.208, median -0.090 [-0.320, +0.060] | n=28: obs 0.81, fc 0.61, err mean -0.200, median -0.085 [-0.320, +0.067] |
| Blend | Snowbird (SNOTEL) | 4 | 2020-21 | n=151: obs 0.16, fc 0.10, err mean -0.065, median +0.000 [-0.100, +0.000] | n=32: obs 0.62, fc 0.36, err mean -0.269, median -0.395 [-0.505, -0.088] | n=41: obs 0.45, fc 0.29, err mean -0.162, median -0.200 [-0.430, +0.020] |
| Blend | Snowbird (SNOTEL) | 4 | 2021-22 | n=152: obs 0.15, fc 0.08, err mean -0.070, median +0.000 [-0.080, +0.000] | n=27: obs 0.72, fc 0.34, err mean -0.378, median -0.300 [-0.575, -0.010] | n=32: obs 0.60, fc 0.32, err mean -0.282, median -0.095 [-0.470, +0.025] |
| Blend | Snowbird (SNOTEL) | 4 | 2022-23 | n=152: obs 0.31, fc 0.26, err mean -0.048, median +0.000 [-0.160, +0.000] | n=60: obs 0.70, fc 0.56, err mean -0.143, median -0.235 [-0.368, +0.118] | n=70: obs 0.56, fc 0.49, err mean -0.069, median -0.105 [-0.288, +0.098] |
| Blend | Snowbird (SNOTEL) | 4 | 2023-24 | n=153: obs 0.25, fc 0.23, err mean -0.021, median +0.000 [-0.080, +0.050] | n=51: obs 0.68, fc 0.52, err mean -0.166, median -0.120 [-0.360, +0.115] | n=62: obs 0.53, fc 0.53, err mean +0.003, median +0.005 [-0.217, +0.302] |
| Blend | Snowbird (SNOTEL) | 4 | 2024-25 | n=152: obs 0.21, fc 0.23, err mean +0.022, median +0.000 [-0.060, +0.078] | n=38: obs 0.73, fc 0.59, err mean -0.140, median -0.160 [-0.388, +0.107] | n=47: obs 0.59, fc 0.56, err mean -0.033, median -0.090 [-0.305, +0.240] |
| Blend | Snowbird (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.17, err mean -0.018, median +0.000 [+0.000, +0.030] | n=29: obs 0.88, fc 0.57, err mean -0.310, median -0.240 [-0.560, -0.030] | n=28: obs 0.81, fc 0.52, err mean -0.293, median -0.220 [-0.462, +0.007] |
| Blend | Snowbird (SNOTEL) | 5 | 2020-21 | n=151: obs 0.16, fc 0.09, err mean -0.069, median +0.000 [-0.100, +0.000] | n=32: obs 0.62, fc 0.31, err mean -0.320, median -0.405 [-0.580, -0.095] | n=40: obs 0.46, fc 0.27, err mean -0.188, median -0.200 [-0.470, +0.005] |
| Blend | Snowbird (SNOTEL) | 5 | 2021-22 | n=152: obs 0.15, fc 0.07, err mean -0.088, median +0.000 [-0.100, +0.000] | n=27: obs 0.72, fc 0.26, err mean -0.463, median -0.350 [-0.625, -0.135] | n=32: obs 0.60, fc 0.25, err mean -0.349, median -0.220 [-0.512, +0.008] |
| Blend | Snowbird (SNOTEL) | 5 | 2022-23 | n=152: obs 0.31, fc 0.27, err mean -0.037, median +0.000 [-0.200, +0.020] | n=60: obs 0.70, fc 0.57, err mean -0.132, median -0.250 [-0.393, +0.107] | n=70: obs 0.56, fc 0.50, err mean -0.062, median -0.170 [-0.300, +0.098] |
| Blend | Snowbird (SNOTEL) | 5 | 2023-24 | n=153: obs 0.25, fc 0.24, err mean -0.010, median +0.000 [-0.040, +0.100] | n=51: obs 0.68, fc 0.48, err mean -0.198, median -0.090 [-0.395, +0.075] | n=62: obs 0.53, fc 0.53, err mean -0.002, median +0.050 [-0.258, +0.257] |
| Blend | Snowbird (SNOTEL) | 5 | 2024-25 | n=152: obs 0.21, fc 0.23, err mean +0.020, median +0.000 [-0.065, +0.070] | n=38: obs 0.73, fc 0.56, err mean -0.166, median -0.210 [-0.400, +0.012] | n=47: obs 0.59, fc 0.53, err mean -0.065, median -0.080 [-0.305, +0.195] |
| Blend | Snowbird (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.18, err mean -0.007, median +0.000 [+0.000, +0.052] | n=29: obs 0.88, fc 0.54, err mean -0.331, median -0.170 [-0.520, +0.120] | n=28: obs 0.81, fc 0.51, err mean -0.304, median -0.160 [-0.505, +0.163] |
| Blend | Snowbird (SNOTEL) | 6 | 2020-21 | n=151: obs 0.16, fc 0.07, err mean -0.086, median +0.000 [-0.100, +0.000] | n=31: obs 0.63, fc 0.20, err mean -0.429, median -0.400 [-0.600, -0.220] | n=41: obs 0.45, fc 0.17, err mean -0.277, median -0.200 [-0.500, -0.040] |
| Blend | Snowbird (SNOTEL) | 6 | 2021-22 | n=152: obs 0.15, fc 0.05, err mean -0.100, median +0.000 [-0.100, +0.000] | n=27: obs 0.72, fc 0.19, err mean -0.530, median -0.400 [-0.675, -0.290] | n=32: obs 0.60, fc 0.19, err mean -0.414, median -0.295 [-0.598, -0.078] |
| Blend | Snowbird (SNOTEL) | 6 | 2022-23 | n=152: obs 0.31, fc 0.24, err mean -0.063, median +0.000 [-0.193, +0.050] | n=60: obs 0.70, fc 0.49, err mean -0.207, median -0.285 [-0.400, +0.123] | n=70: obs 0.56, fc 0.44, err mean -0.123, median -0.130 [-0.307, +0.137] |
| Blend | Snowbird (SNOTEL) | 6 | 2023-24 | n=153: obs 0.25, fc 0.26, err mean +0.007, median +0.000 [-0.100, +0.110] | n=51: obs 0.68, fc 0.49, err mean -0.196, median -0.180 [-0.410, +0.090] | n=62: obs 0.53, fc 0.50, err mean -0.023, median -0.015 [-0.298, +0.282] |
| Blend | Snowbird (SNOTEL) | 6 | 2024-25 | n=152: obs 0.21, fc 0.22, err mean +0.011, median +0.000 [-0.050, +0.080] | n=38: obs 0.73, fc 0.52, err mean -0.206, median -0.240 [-0.448, +0.107] | n=47: obs 0.59, fc 0.47, err mean -0.123, median -0.080 [-0.360, +0.135] |
| Blend | Snowbird (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.19, err mean +0.007, median +0.000 [+0.000, +0.073] | n=29: obs 0.88, fc 0.56, err mean -0.319, median -0.280 [-0.670, +0.200] | n=28: obs 0.81, fc 0.50, err mean -0.315, median -0.245 [-0.598, +0.185] |
| Blend | Snowbird (SNOTEL) | 7 | 2020-21 | n=151: obs 0.16, fc 0.08, err mean -0.080, median +0.000 [-0.100, +0.000] | n=31: obs 0.61, fc 0.20, err mean -0.409, median -0.480 [-0.600, -0.130] | n=40: obs 0.43, fc 0.15, err mean -0.282, median -0.200 [-0.500, -0.043] |
| Blend | Snowbird (SNOTEL) | 7 | 2021-22 | n=152: obs 0.15, fc 0.05, err mean -0.100, median +0.000 [-0.100, +0.000] | n=27: obs 0.72, fc 0.20, err mean -0.522, median -0.400 [-0.695, -0.240] | n=32: obs 0.60, fc 0.18, err mean -0.416, median -0.300 [-0.667, -0.092] |
| Blend | Snowbird (SNOTEL) | 7 | 2022-23 | n=152: obs 0.31, fc 0.27, err mean -0.038, median +0.000 [-0.190, +0.040] | n=60: obs 0.70, fc 0.51, err mean -0.191, median -0.275 [-0.417, +0.160] | n=70: obs 0.56, fc 0.46, err mean -0.104, median -0.160 [-0.348, +0.205] |
| Blend | Snowbird (SNOTEL) | 7 | 2023-24 | n=153: obs 0.25, fc 0.26, err mean +0.006, median +0.000 [-0.060, +0.150] | n=51: obs 0.68, fc 0.49, err mean -0.193, median -0.200 [-0.505, +0.155] | n=62: obs 0.53, fc 0.50, err mean -0.028, median -0.030 [-0.285, +0.245] |
| Blend | Snowbird (SNOTEL) | 7 | 2024-25 | n=152: obs 0.21, fc 0.25, err mean +0.034, median +0.000 [-0.022, +0.107] | n=38: obs 0.73, fc 0.54, err mean -0.193, median -0.235 [-0.578, +0.145] | n=47: obs 0.59, fc 0.48, err mean -0.114, median -0.070 [-0.405, +0.165] |
| Blend | Snowbird (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.19, fc 0.19, err mean +0.006, median +0.000 [+0.000, +0.125] | n=29: obs 0.88, fc 0.45, err mean -0.430, median -0.260 [-0.750, +0.090] | n=28: obs 0.81, fc 0.40, err mean -0.415, median -0.145 [-0.760, +0.075] |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2020-21 | n=151: obs 0.18, fc 0.15, err mean -0.034, median +0.000 [-0.100, +0.020] | n=44: obs 0.54, fc 0.35, err mean -0.189, median -0.220 [-0.302, -0.078] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2021-22 | n=152: obs 0.19, fc 0.15, err mean -0.038, median +0.000 [-0.100, +0.010] | n=34: obs 0.71, fc 0.50, err mean -0.213, median -0.175 [-0.298, +0.025] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2022-23 | n=152: obs 0.30, fc 0.23, err mean -0.074, median +0.000 [-0.200, +0.045] | n=61: obs 0.68, fc 0.43, err mean -0.247, median -0.230 [-0.390, -0.020] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2023-24 | n=153: obs 0.25, fc 0.20, err mean -0.050, median +0.000 [-0.130, +0.050] | n=46: obs 0.69, fc 0.48, err mean -0.204, median -0.150 [-0.395, +0.008] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2024-25 | n=152: obs 0.25, fc 0.20, err mean -0.046, median +0.000 [-0.100, +0.043] | n=47: obs 0.69, fc 0.51, err mean -0.179, median -0.170 [-0.315, +0.070] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.15, err mean -0.046, median +0.000 [-0.100, +0.010] | n=31: obs 0.76, fc 0.51, err mean -0.249, median -0.260 [-0.470, -0.115] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2020-21 | n=151: obs 0.19, fc 0.11, err mean -0.073, median +0.000 [-0.160, +0.000] | n=45: obs 0.53, fc 0.27, err mean -0.261, median -0.280 [-0.420, -0.110] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2021-22 | n=152: obs 0.19, fc 0.11, err mean -0.082, median +0.000 [-0.100, +0.000] | n=34: obs 0.71, fc 0.37, err mean -0.339, median -0.285 [-0.397, -0.070] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2022-23 | n=152: obs 0.30, fc 0.19, err mean -0.117, median -0.050 [-0.202, +0.010] | n=61: obs 0.68, fc 0.35, err mean -0.335, median -0.280 [-0.550, -0.120] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2023-24 | n=153: obs 0.25, fc 0.19, err mean -0.058, median +0.000 [-0.170, +0.020] | n=46: obs 0.69, fc 0.44, err mean -0.245, median -0.235 [-0.465, -0.070] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2024-25 | n=152: obs 0.25, fc 0.17, err mean -0.075, median +0.000 [-0.113, +0.020] | n=47: obs 0.69, fc 0.42, err mean -0.270, median -0.180 [-0.370, -0.035] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.13, err mean -0.064, median +0.000 [-0.100, +0.000] | n=31: obs 0.76, fc 0.44, err mean -0.319, median -0.320 [-0.550, -0.145] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2020-21 | n=151: obs 0.19, fc 0.10, err mean -0.089, median +0.000 [-0.200, +0.000] | n=45: obs 0.53, fc 0.22, err mean -0.312, median -0.300 [-0.480, -0.220] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2021-22 | n=152: obs 0.19, fc 0.10, err mean -0.095, median +0.000 [-0.100, +0.000] | n=34: obs 0.71, fc 0.31, err mean -0.400, median -0.300 [-0.477, -0.135] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2022-23 | n=152: obs 0.30, fc 0.17, err mean -0.138, median -0.095 [-0.255, +0.000] | n=61: obs 0.68, fc 0.29, err mean -0.394, median -0.300 [-0.640, -0.160] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2023-24 | n=153: obs 0.25, fc 0.18, err mean -0.064, median +0.000 [-0.150, +0.030] | n=46: obs 0.69, fc 0.42, err mean -0.266, median -0.220 [-0.548, -0.045] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2024-25 | n=152: obs 0.25, fc 0.17, err mean -0.080, median +0.000 [-0.143, +0.032] | n=47: obs 0.69, fc 0.39, err mean -0.296, median -0.240 [-0.400, -0.065] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.13, err mean -0.065, median +0.000 [-0.100, +0.022] | n=31: obs 0.76, fc 0.40, err mean -0.354, median -0.290 [-0.615, -0.130] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2020-21 | n=151: obs 0.18, fc 0.10, err mean -0.089, median +0.000 [-0.200, +0.000] | n=45: obs 0.53, fc 0.18, err mean -0.350, median -0.300 [-0.500, -0.260] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2021-22 | n=152: obs 0.19, fc 0.09, err mean -0.105, median +0.000 [-0.100, +0.000] | n=34: obs 0.71, fc 0.27, err mean -0.439, median -0.300 [-0.510, -0.175] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2022-23 | n=152: obs 0.30, fc 0.16, err mean -0.144, median -0.095 [-0.280, +0.012] | n=61: obs 0.68, fc 0.27, err mean -0.414, median -0.300 [-0.670, -0.150] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2023-24 | n=153: obs 0.25, fc 0.17, err mean -0.075, median +0.000 [-0.170, +0.020] | n=46: obs 0.69, fc 0.40, err mean -0.284, median -0.275 [-0.540, +0.015] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2024-25 | n=152: obs 0.25, fc 0.17, err mean -0.076, median +0.000 [-0.105, +0.050] | n=47: obs 0.69, fc 0.39, err mean -0.294, median -0.230 [-0.405, -0.050] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.13, err mean -0.067, median +0.000 [-0.100, +0.023] | n=31: obs 0.76, fc 0.36, err mean -0.401, median -0.370 [-0.800, -0.030] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2020-21 | n=151: obs 0.18, fc 0.10, err mean -0.090, median +0.000 [-0.225, +0.000] | n=45: obs 0.53, fc 0.14, err mean -0.392, median -0.340 [-0.490, -0.280] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2021-22 | n=152: obs 0.19, fc 0.07, err mean -0.118, median +0.000 [-0.100, +0.000] | n=34: obs 0.71, fc 0.21, err mean -0.496, median -0.300 [-0.598, -0.202] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2022-23 | n=152: obs 0.30, fc 0.17, err mean -0.134, median -0.055 [-0.258, +0.012] | n=61: obs 0.68, fc 0.26, err mean -0.423, median -0.300 [-0.640, -0.160] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2023-24 | n=153: obs 0.25, fc 0.17, err mean -0.079, median +0.000 [-0.190, +0.030] | n=46: obs 0.69, fc 0.39, err mean -0.295, median -0.265 [-0.518, -0.032] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2024-25 | n=152: obs 0.25, fc 0.18, err mean -0.071, median +0.000 [-0.160, +0.063] | n=47: obs 0.69, fc 0.37, err mean -0.321, median -0.230 [-0.450, -0.135] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.13, err mean -0.070, median +0.000 [-0.100, +0.030] | n=31: obs 0.76, fc 0.30, err mean -0.456, median -0.370 [-0.815, -0.155] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2020-21 | n=151: obs 0.19, fc 0.07, err mean -0.115, median +0.000 [-0.210, +0.000] | n=45: obs 0.53, fc 0.11, err mean -0.421, median -0.380 [-0.600, -0.260] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2021-22 | n=152: obs 0.19, fc 0.06, err mean -0.132, median +0.000 [-0.100, +0.000] | n=34: obs 0.71, fc 0.17, err mean -0.534, median -0.315 [-0.677, -0.252] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2022-23 | n=152: obs 0.30, fc 0.16, err mean -0.147, median -0.085 [-0.300, +0.040] | n=61: obs 0.68, fc 0.24, err mean -0.441, median -0.360 [-0.680, -0.200] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2023-24 | n=153: obs 0.25, fc 0.18, err mean -0.067, median +0.000 [-0.150, +0.050] | n=46: obs 0.69, fc 0.38, err mean -0.310, median -0.260 [-0.600, +0.020] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2024-25 | n=152: obs 0.25, fc 0.18, err mean -0.069, median +0.000 [-0.190, +0.055] | n=47: obs 0.69, fc 0.34, err mean -0.350, median -0.300 [-0.535, -0.030] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.13, err mean -0.062, median +0.000 [-0.100, +0.043] | n=31: obs 0.76, fc 0.32, err mean -0.438, median -0.310 [-0.730, -0.050] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 7 | 2020-21 | n=151: obs 0.19, fc 0.06, err mean -0.125, median +0.000 [-0.230, +0.000] | n=45: obs 0.53, fc 0.08, err mean -0.453, median -0.390 [-0.600, -0.290] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 7 | 2021-22 | n=152: obs 0.19, fc 0.05, err mean -0.144, median +0.000 [-0.107, +0.000] | n=34: obs 0.71, fc 0.14, err mean -0.572, median -0.345 [-0.585, -0.262] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 7 | 2022-23 | n=152: obs 0.30, fc 0.16, err mean -0.140, median -0.080 [-0.242, +0.040] | n=61: obs 0.68, fc 0.25, err mean -0.432, median -0.300 [-0.600, -0.170] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 7 | 2023-24 | n=153: obs 0.25, fc 0.19, err mean -0.060, median +0.000 [-0.160, +0.070] | n=46: obs 0.69, fc 0.37, err mean -0.317, median -0.295 [-0.582, -0.000] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 7 | 2024-25 | n=152: obs 0.25, fc 0.17, err mean -0.075, median +0.000 [-0.170, +0.070] | n=47: obs 0.69, fc 0.29, err mean -0.396, median -0.300 [-0.510, -0.110] | none |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 7 | 2025-26 (stress test) | n=152: obs 0.20, fc 0.13, err mean -0.066, median +0.000 [-0.100, +0.050] | n=31: obs 0.76, fc 0.23, err mean -0.526, median -0.480 [-0.825, -0.210] | none |
