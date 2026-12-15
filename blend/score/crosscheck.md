# The Blend from NOAA's archive against the Blend from Open-Meteo (forecast against forecast)

Ratio = NOAA daily water / Open-Meteo daily water, on site-days where either is at least 0.10"; median and [25th, 75th percentile]. NOAA: the 07z run of day S-N, four 6 h totals (SNOTEL clock 06Z to 06Z; stake 12Z to 12Z). Open-Meteo: stitched hourly values at lead N under the issue cutoff (backtest_score.py), on the observation clock's own hours (SNOTEL 08Z to 08Z; stake 11Z to 11Z); strict days only. Different cycles and windows, so exact agreement is not expected; a stable ratio near 1 is. A ratio is infinite where Open-Meteo has 0 and NOAA does not. No observation is used.

## calendar day (CABTP, CLN, CO070, GTFM, JHRV, SCEC2, SMASS, STORM)

| lead | 2024-25 | 2025-26 | both seasons |
|---|---|---|---|
| 1 | n=474 (of 1216 days): median 0.93 [0.71, 1.17]; Open-Meteo 0: 0, NOAA 0: 0 | n=391 (of 1216 days): median 0.90 [0.71, 1.17]; Open-Meteo 0: 0, NOAA 0: 1 | n=865 (of 2432 days): median 0.91 [0.71, 1.17]; Open-Meteo 0: 0, NOAA 0: 1 |
| 2 | n=463 (of 1216 days): median 0.95 [0.70, 1.14]; Open-Meteo 0: 0, NOAA 0: 0 | n=374 (of 1216 days): median 0.92 [0.69, 1.19]; Open-Meteo 0: 1, NOAA 0: 3 | n=837 (of 2432 days): median 0.94 [0.70, 1.16]; Open-Meteo 0: 1, NOAA 0: 3 |
| 3 | n=493 (of 1216 days): median 0.86 [0.63, 1.08]; Open-Meteo 0: 0, NOAA 0: 3 | n=406 (of 1216 days): median 0.89 [0.64, 1.12]; Open-Meteo 0: 0, NOAA 0: 3 | n=899 (of 2432 days): median 0.88 [0.64, 1.11]; Open-Meteo 0: 0, NOAA 0: 6 |
| 4 | n=502 (of 1216 days): median 0.90 [0.66, 1.18]; Open-Meteo 0: 2, NOAA 0: 1 | n=414 (of 1216 days): median 0.91 [0.59, 1.21]; Open-Meteo 0: 0, NOAA 0: 5 | n=916 (of 2432 days): median 0.90 [0.62, 1.19]; Open-Meteo 0: 2, NOAA 0: 6 |
| 5 | n=496 (of 1216 days): median 0.88 [0.67, 1.20]; Open-Meteo 0: 0, NOAA 0: 2 | n=452 (of 1216 days): median 0.86 [0.54, 1.17]; Open-Meteo 0: 1, NOAA 0: 7 | n=948 (of 2432 days): median 0.87 [0.62, 1.19]; Open-Meteo 0: 1, NOAA 0: 9 |
| 6 | n=506 (of 1216 days): median 0.85 [0.56, 1.22]; Open-Meteo 0: 3, NOAA 0: 6 | n=476 (of 1216 days): median 0.82 [0.56, 1.27]; Open-Meteo 0: 3, NOAA 0: 11 | n=982 (of 2432 days): median 0.84 [0.56, 1.27]; Open-Meteo 0: 6, NOAA 0: 17 |

By site, both seasons pooled (calendar day):

| site | lead 1 | lead 2 | lead 3 | lead 4 | lead 5 | lead 6 |
|---|---|---|---|---|---|---|
| CABTP | n=97 (of 304 days): median 0.84 [0.71, 1.14] | n=100 (of 304 days): median 0.95 [0.76, 1.16] | n=108 (of 304 days): median 0.93 [0.68, 1.12] | n=115 (of 304 days): median 0.94 [0.70, 1.23] | n=116 (of 304 days): median 0.96 [0.70, 1.27] | n=125 (of 304 days): median 0.89 [0.64, 1.33] |
| CLN | n=113 (of 304 days): median 0.98 [0.72, 1.27] | n=116 (of 304 days): median 0.96 [0.68, 1.14] | n=126 (of 304 days): median 0.89 [0.72, 1.14] | n=129 (of 304 days): median 0.98 [0.67, 1.30] | n=136 (of 304 days): median 0.99 [0.68, 1.38] | n=142 (of 304 days): median 0.91 [0.56, 1.38] |
| CO070 | n=88 (of 304 days): median 0.99 [0.86, 1.27] | n=80 (of 304 days): median 1.01 [0.78, 1.27] | n=90 (of 304 days): median 0.91 [0.64, 1.15] | n=93 (of 304 days): median 1.00 [0.73, 1.27] | n=89 (of 304 days): median 0.93 [0.65, 1.27] | n=87 (of 304 days): median 0.93 [0.64, 1.36] |
| GTFM | n=131 (of 304 days): median 0.84 [0.67, 1.15] | n=125 (of 304 days): median 0.91 [0.72, 1.13] | n=135 (of 304 days): median 0.86 [0.63, 1.02] | n=133 (of 304 days): median 0.84 [0.62, 1.10] | n=141 (of 304 days): median 0.85 [0.57, 1.08] | n=149 (of 304 days): median 0.82 [0.55, 1.12] |
| JHRV | n=133 (of 304 days): median 0.75 [0.52, 0.93] | n=130 (of 304 days): median 0.73 [0.55, 0.92] | n=142 (of 304 days): median 0.68 [0.46, 0.83] | n=143 (of 304 days): median 0.62 [0.42, 0.86] | n=151 (of 304 days): median 0.70 [0.37, 0.86] | n=156 (of 304 days): median 0.59 [0.37, 0.87] |
| SCEC2 | n=97 (of 304 days): median 0.92 [0.78, 1.17] | n=90 (of 304 days): median 1.01 [0.79, 1.22] | n=101 (of 304 days): median 0.91 [0.67, 1.16] | n=102 (of 304 days): median 0.99 [0.72, 1.22] | n=108 (of 304 days): median 0.92 [0.68, 1.21] | n=107 (of 304 days): median 0.94 [0.66, 1.39] |
| SMASS | n=74 (of 304 days): median 0.95 [0.75, 1.26] | n=69 (of 304 days): median 1.08 [0.81, 1.30] | n=69 (of 304 days): median 0.98 [0.69, 1.27] | n=69 (of 304 days): median 0.91 [0.66, 1.27] | n=68 (of 304 days): median 0.87 [0.67, 1.27] | n=73 (of 304 days): median 0.98 [0.66, 1.42] |
| STORM | n=132 (of 304 days): median 1.05 [0.77, 1.36] | n=127 (of 304 days): median 1.00 [0.79, 1.22] | n=128 (of 304 days): median 0.94 [0.70, 1.17] | n=132 (of 304 days): median 0.95 [0.73, 1.27] | n=139 (of 304 days): median 0.92 [0.70, 1.27] | n=143 (of 304 days): median 0.94 [0.64, 1.27] |

## stake, 04 MST (CLN)

| lead | 2024-25 | 2025-26 | both seasons |
|---|---|---|---|
| 1 | n=63 (of 152 days): median 1.04 [0.78, 1.22]; Open-Meteo 0: 0, NOAA 0: 0 | n=49 (of 152 days): median 1.00 [0.78, 1.16]; Open-Meteo 0: 0, NOAA 0: 0 | n=112 (of 304 days): median 1.03 [0.77, 1.16]; Open-Meteo 0: 0, NOAA 0: 0 |
| 2 | n=68 (of 152 days): median 0.97 [0.79, 1.15]; Open-Meteo 0: 0, NOAA 0: 0 | n=51 (of 152 days): median 0.97 [0.72, 1.13]; Open-Meteo 0: 0, NOAA 0: 0 | n=119 (of 304 days): median 0.97 [0.75, 1.14]; Open-Meteo 0: 0, NOAA 0: 0 |
| 3 | n=71 (of 152 days): median 0.94 [0.74, 1.08]; Open-Meteo 0: 0, NOAA 0: 0 | n=54 (of 152 days): median 1.01 [0.78, 1.25]; Open-Meteo 0: 0, NOAA 0: 0 | n=125 (of 304 days): median 0.96 [0.75, 1.16]; Open-Meteo 0: 0, NOAA 0: 0 |
| 4 | n=69 (of 152 days): median 1.03 [0.86, 1.27]; Open-Meteo 0: 0, NOAA 0: 0 | n=59 (of 152 days): median 0.97 [0.77, 1.20]; Open-Meteo 0: 0, NOAA 0: 0 | n=128 (of 304 days): median 1.01 [0.78, 1.25]; Open-Meteo 0: 0, NOAA 0: 0 |
| 5 | n=76 (of 152 days): median 1.04 [0.74, 1.24]; Open-Meteo 0: 0, NOAA 0: 0 | n=68 (of 152 days): median 1.01 [0.74, 1.28]; Open-Meteo 0: 0, NOAA 0: 0 | n=144 (of 304 days): median 1.02 [0.74, 1.27]; Open-Meteo 0: 0, NOAA 0: 0 |

