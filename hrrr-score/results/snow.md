# Short range, snow: HRRR's snowfall (ASNOW) against the Collins stake and the resorts' own reports

Forecasts at a gauge or a resort cell, worded as the forecast there (`DECISIONS.md`, Dec 16): what fell, given what HRRR said. Windows and clocks: `pipeline/hrrr_archive_fetch.py` header; rules: `research/PLAN.md` section 6, "Scorer design". Each window is its own table; the three are never pooled. **None is the night-before forecast** a day trip is decided on: that is eve (the 18z run), in `paired.md` only, against the same hours of these runs.

Columns: before 2025-26 pooled, 2025-26 held out (nothing is fitted here), single seasons as a description. Under 20 site-days is **thin** (ROADMAP §3). Each cell: `blend_score.binned_cell` (n, mean forecast, observed mean, median [25th, 75th], 10th-90th at 30+). A bias reading needs the cell's mean forecast outside the observed 25th-75th before 2025-26, and 2025-26 not thin with its median on the same side of its own mean forecast.

Gauge step: where a series reads in 0.1" steps (every SNOTEL) a daily value d stands for d - 0.10" (not below zero) to d + 0.10": medians are as reported and marked; a mean gap under 0.05" is "within the step". A raw SNOTEL fall under -0.10" is a gauge correction: in no table or pair of this scorer (question 1 keeps it as zero).

HRRR is version 4 throughout (from Dec 2 2020); no NCEP release note changes its physics or the fields scored; not confirmed for 13 version numbers with no note (`pipeline/hrrr_score.py` header).

Resorts: the private set's report mornings (a value and `estimated` = no only; findings carry counts). Snowbird, Targhee, Winter Park, Snowmass and Highlands are scored on the assumed 5 am clock: **a description until the clock is confirmed there**. Targhee's resort states 7 am, which no stored window ends on: its 5 am tables stop two hours early and stay a description. A clock-change morning is left out. Jackson is the resort's headline, which leans to the snowier of two plots. Every resort table is printed at the rule's cell and at the nearest cell; a statement counts only if it holds at both, else it "depends on the cell". Alta's resort series is a check on the private set (same plot, Collins clock; Feb 13-18 2021 left out), never pooled. Pools: by region, resorts whose report time `pipeline/obs.json` states as 5 am; a pooled cell also needs 20 distinct dates.

Steps:

| series | step (in) | gauge corrections left out |
|---|---|---|
| Alta-Collins (stake) snow | 0.1 | – |
| Alta | 1.0 | – |
| Snowbird | 1.0 | – |
| Jackson Hole | 1.0 | – |
| Grand Targhee | 1.0 | – |
| Steamboat | 1.0 | – |
| Aspen Snowmass | 1.0 | – |
| Winter Park | 1.0 | – |
| Arapahoe Basin | 1.0 | – |
| Copper Mountain | 1.0 | – |
| Aspen Highlands | 1.0 | – |

## Mean forecast snow at each resort (forecast only: every population morning with a forecast, rule's cell)

| resort | first24 | short | long |
|---|---|---|---|
| Snowbird | 2.57" (n=889) | 2.85" (n=888) | 3.02" (n=888) |
| Jackson Hole | 2.38" (n=889) | 2.82" (n=888) | 2.83" (n=888) |
| Grand Targhee | 1.93" (n=889) | 2.25" (n=888) | 2.35" (n=888) |
| Steamboat | 2.11" (n=889) | 2.38" (n=888) | 2.52" (n=888) |
| Aspen Snowmass | 1.73" (n=889) | 1.89" (n=888) | 1.92" (n=888) |
| Winter Park | 1.27" (n=889) | 1.43" (n=888) | 1.45" (n=888) |
| Arapahoe Basin | 1.53" (n=889) | 1.62" (n=888) | 1.62" (n=888) |
| Copper Mountain | 1.42" (n=889) | 1.52" (n=888) | 1.56" (n=888) |
| Aspen Highlands | 1.52" (n=889) | 1.68" (n=888) | 1.71" (n=888) |

## Alta-Collins (stake) snow

### first24: 12z run of the day before the end, f00 to the end; 23 h of the 24 (11Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=484: fc mean 0.08; obs mean 0.63, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=117: fc mean 0.06; obs mean 0.12, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=93: fc mean 0.11; obs mean 0.63, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.00] | n=109: fc mean 0.05; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=84: fc mean 0.11; obs mean 1.02, median 0.00 [0.00, 0.62], 10th–90th [0.00, 2.50] | n=95: fc mean 0.09; obs mean 0.58, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.60] | n=103: fc mean 0.07; obs mean 0.73, median 0.00 [0.00, 0.25], 10th–90th [0.00, 2.50] | forecast high |
| 1–3 | n=85: fc mean 1.92; obs mean 4.61, median 3.50 [1.50, 7.00], 10th–90th [1.00, 9.80] | n=13 **thin**: fc mean 1.65; obs mean 2.54, median 2.50 [1.50, 3.50], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 1.80; obs mean 3.88, median 3.00 [2.00, 4.50], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 2.04; obs mean 2.31, median 1.50 [1.00, 2.50], 10th–90th n/a (under 30) | n=18 **thin**: fc mean 2.01; obs mean 5.06, median 3.25 [1.12, 8.88], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 2.12; obs mean 5.47, median 5.00 [2.50, 8.00], 10th–90th n/a (under 30) | n=20: fc mean 1.69; obs mean 5.58, median 4.00 [2.00, 7.62], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=66: fc mean 4.45; obs mean 7.11, median 6.50 [4.00, 9.00], 10th–90th [2.50, 12.50] | n=11 **thin**: fc mean 4.83; obs mean 8.18, median 6.50 [4.25, 12.75], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 4.46; obs mean 7.14, median 7.00 [4.38, 9.00], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 4.61; obs mean 5.55, median 5.50 [3.50, 7.75], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 4.50; obs mean 9.80, median 7.50 [6.00, 11.00], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 4.48; obs mean 7.17, median 6.00 [5.00, 9.50], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 4.15; obs mean 4.91, median 3.00 [2.25, 7.75], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=61: fc mean 8.62; obs mean 10.80, median 10.00 [7.00, 14.50], 10th–90th [5.00, 18.00] | n=8 **thin**: fc mean 8.84; obs mean 11.75, median 12.00 [9.50, 13.38], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 6.81; obs mean 12.90, median 16.00 [11.50, 16.00], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 8.63; obs mean 9.25, median 9.25 [4.62, 12.50], 10th–90th n/a (under 30) | n=19 **thin**: fc mean 8.59; obs mean 10.39, median 9.50 [5.75, 13.00], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 8.75; obs mean 11.12, median 10.25 [9.38, 13.50], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 9.47; obs mean 12.00, median 9.00 [7.00, 18.00], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=47: fc mean 15.80; obs mean 15.79, median 14.50 [12.00, 19.25], 10th–90th [9.30, 22.60] | n=3 **thin**: fc mean 16.03; obs mean 15.83, median 15.00 [9.00, 22.25], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 13.43; obs mean 19.25, median 18.00 [16.62, 20.12], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 14.89; obs mean 14.17, median 12.50 [10.25, 17.38], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 17.09; obs mean 16.09, median 15.00 [12.88, 18.75], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 15.70; obs mean 15.50, median 15.25 [12.88, 18.50], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 15.79; obs mean 14.33, median 12.50 [9.00, 21.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=108: hit 90% (97), bust 1% (1); reported 6"+ n=175: missed 23% (40) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 91% (10), bust 0% (0); reported 6"+ n=17 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=11 thin: hit 91% (10), bust 0% (0); reported 6"+ n=24: missed 21% (5) |
| 2021-22 | said 6"+ n=18 thin: hit 78% (14), bust 6% (1); reported 6"+ n=22: missed 14% (3) |
| 2022-23 | said 6"+ n=35: hit 86% (30), bust 0% (0); reported 6"+ n=53: missed 21% (11) |
| 2023-24 | said 6"+ n=26: hit 96% (25), bust 0% (0); reported 6"+ n=43: missed 23% (10) |
| 2024-25 | said 6"+ n=18 thin: hit 100% (18), bust 0% (0); reported 6"+ n=33: missed 33% (11) |

### first24: 12z run of the day before the end, f00 to the end; 23 h of the 24 (11Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=487: fc mean 0.08; obs mean 0.65, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=121: fc mean 0.07; obs mean 0.20, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.50] | n=93: fc mean 0.09; obs mean 0.62, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.00] | n=109: fc mean 0.04; obs mean 0.30, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=86: fc mean 0.13; obs mean 1.05, median 0.00 [0.00, 1.00], 10th–90th [0.00, 2.75] | n=95: fc mean 0.07; obs mean 0.62, median 0.00 [0.00, 0.00], 10th–90th [0.00, 3.30] | n=104: fc mean 0.08; obs mean 0.75, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.50] | forecast high |
| 1–3 | n=86: fc mean 1.90; obs mean 4.60, median 3.50 [1.50, 7.00], 10th–90th [1.00, 9.75] | n=9 **thin**: fc mean 1.58; obs mean 2.56, median 2.50 [2.50, 3.50], 10th–90th n/a (under 30) | n=19 **thin**: fc mean 1.81; obs mean 4.08, median 3.50 [2.25, 4.50], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 1.90; obs mean 2.29, median 1.50 [1.00, 2.38], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 2.11; obs mean 5.32, median 4.00 [1.50, 9.50], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 1.95; obs mean 5.19, median 5.00 [1.88, 8.00], 10th–90th n/a (under 30) | n=20: fc mean 1.76; obs mean 5.65, median 4.00 [2.00, 7.88], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=67: fc mean 4.29; obs mean 7.56, median 7.00 [4.50, 9.00], 10th–90th [2.50, 13.20] | n=11 **thin**: fc mean 4.63; obs mean 8.86, median 6.50 [4.25, 13.75], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 4.50; obs mean 8.36, median 8.75 [5.62, 10.88], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 4.19; obs mean 5.79, median 6.25 [3.50, 8.12], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 4.42; obs mean 9.90, median 7.50 [6.00, 11.00], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 4.13; obs mean 7.26, median 6.00 [5.00, 9.50], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 4.21; obs mean 5.33, median 4.50 [2.50, 8.00], 10th–90th n/a (under 30) | no reading: forecast low before 2025-26, 2025-26 thin |
| 6–12 | n=56: fc mean 8.22; obs mean 10.18, median 9.50 [6.88, 13.50], 10th–90th [4.75, 17.00] | n=10 **thin**: fc mean 8.75; obs mean 10.45, median 10.50 [8.75, 12.88], 10th–90th n/a (under 30) | n=3 **thin**: fc mean 6.79; obs mean 12.33, median 16.00 [9.50, 17.00], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 8.70; obs mean 9.15, median 10.00 [5.75, 11.75], 10th–90th n/a (under 30) | n=18 **thin**: fc mean 8.13; obs mean 9.97, median 8.50 [6.12, 11.88], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 7.87; obs mean 10.82, median 10.00 [9.50, 13.00], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 8.76; obs mean 10.05, median 9.00 [7.00, 12.00], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=47: fc mean 15.12; obs mean 16.59, median 16.50 [13.25, 19.25], 10th–90th [9.80, 22.60] | n=1 **thin**: fc mean 21.07; obs mean 29.50, median 29.50 [29.50, 29.50], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 13.73; obs mean 19.25, median 18.00 [16.62, 20.12], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 13.86; obs mean 15.67, median 16.25 [11.75, 18.88], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 16.00; obs mean 16.88, median 16.00 [13.75, 19.12], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 14.66; obs mean 15.59, median 16.00 [13.25, 18.00], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 15.96; obs mean 16.06, median 15.75 [11.62, 21.62], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=103: hit 90% (93), bust 1% (1); reported 6"+ n=175: missed 23% (40) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 91% (10), bust 0% (0); reported 6"+ n=17 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=9 thin: hit 89% (8), bust 0% (0); reported 6"+ n=24: missed 25% (6) |
| 2021-22 | said 6"+ n=16 thin: hit 81% (13), bust 0% (0); reported 6"+ n=22: missed 14% (3) |
| 2022-23 | said 6"+ n=34: hit 88% (30), bust 0% (0); reported 6"+ n=53: missed 21% (11) |
| 2023-24 | said 6"+ n=25: hit 96% (24), bust 0% (0); reported 6"+ n=43: missed 21% (9) |
| 2024-25 | said 6"+ n=19 thin: hit 95% (18), bust 5% (1); reported 6"+ n=33: missed 33% (11) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: forecast low before 2025-26, 2025-26 thin | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=465: fc mean 0.09; obs mean 0.51, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.50] | n=116: fc mean 0.06; obs mean 0.19, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.25] | n=87: fc mean 0.09; obs mean 0.60, median 0.00 [0.00, 0.25], 10th–90th [0.00, 2.00] | n=106: fc mean 0.07; obs mean 0.18, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=78: fc mean 0.12; obs mean 0.78, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.15] | n=97: fc mean 0.08; obs mean 0.58, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.40] | n=97: fc mean 0.10; obs mean 0.49, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | forecast high |
| 1–3 | n=76: fc mean 1.98; obs mean 4.14, median 3.00 [1.50, 6.00], 10th–90th [0.50, 9.50] | n=11 **thin**: fc mean 1.88; obs mean 2.68, median 2.00 [0.25, 3.00], 10th–90th n/a (under 30) | n=20: fc mean 2.04; obs mean 3.42, median 2.50 [2.00, 4.00], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 2.03; obs mean 3.15, median 2.00 [1.50, 3.50], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 1.90; obs mean 4.21, median 3.00 [1.12, 6.88], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 1.92; obs mean 5.42, median 5.00 [2.50, 6.88], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 2.00; obs mean 4.79, median 4.00 [1.00, 6.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=70: fc mean 4.44; obs mean 6.11, median 5.00 [3.00, 8.50], 10th–90th [2.00, 11.10] | n=10 **thin**: fc mean 4.64; obs mean 6.50, median 4.75 [4.00, 9.50], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 3.91; obs mean 6.56, median 4.50 [4.00, 8.50], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 4.65; obs mean 4.94, median 3.75 [2.38, 7.75], 10th–90th n/a (under 30) | n=18 **thin**: fc mean 4.61; obs mean 7.08, median 5.00 [3.12, 11.25], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 4.37; obs mean 7.46, median 7.00 [5.00, 9.50], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 4.38; obs mean 4.68, median 3.50 [2.12, 7.75], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=77: fc mean 8.49; obs mean 9.91, median 9.00 [6.00, 13.50], 10th–90th [4.80, 17.20] | n=13 **thin**: fc mean 8.87; obs mean 9.27, median 8.50 [4.50, 14.50], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 7.32; obs mean 10.18, median 9.00 [6.00, 15.00], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 9.07; obs mean 9.62, median 9.25 [7.25, 12.00], 10th–90th n/a (under 30) | n=20: fc mean 9.31; obs mean 9.07, median 7.00 [5.50, 10.00], 10th–90th n/a (under 30) | n=23: fc mean 8.13; obs mean 10.89, median 10.00 [7.50, 13.50], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 8.50; obs mean 9.47, median 7.50 [6.50, 13.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=54: fc mean 16.40; obs mean 15.31, median 14.25 [10.25, 19.50], 10th–90th [9.00, 22.00] | n=2 **thin**: fc mean 20.78; obs mean 20.50, median 20.50 [16.00, 25.00], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 14.50; obs mean 16.07, median 17.00 [12.50, 19.75], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 16.78; obs mean 12.94, median 13.00 [9.88, 15.25], 10th–90th n/a (under 30) | n=22: fc mean 16.27; obs mean 15.89, median 15.00 [12.62, 19.38], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 16.96; obs mean 15.00, median 14.25 [12.25, 17.75], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 17.36; obs mean 15.67, median 18.00 [9.00, 21.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=131: hit 87% (114), bust 3% (4); reported 6"+ n=175: missed 17% (30) |
| 2025-26 (held out) | said 6"+ n=15 thin: hit 73% (11), bust 7% (1); reported 6"+ n=17 thin: missed 12% (2) |
| 2020-21 | said 6"+ n=18 thin: hit 83% (15), bust 6% (1); reported 6"+ n=24: missed 21% (5) |
| 2021-22 | said 6"+ n=16 thin: hit 81% (13), bust 6% (1); reported 6"+ n=22: missed 14% (3) |
| 2022-23 | said 6"+ n=42: hit 86% (36), bust 0% (0); reported 6"+ n=53: missed 15% (8) |
| 2023-24 | said 6"+ n=31: hit 94% (29), bust 0% (0); reported 6"+ n=43: missed 16% (7) |
| 2024-25 | said 6"+ n=24: hit 88% (21), bust 8% (2); reported 6"+ n=33: missed 21% (7) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=467: fc mean 0.08; obs mean 0.53, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=117: fc mean 0.06; obs mean 0.19, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.20] | n=88: fc mean 0.08; obs mean 0.62, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.00] | n=105: fc mean 0.05; obs mean 0.18, median 0.00 [0.00, 0.00], 10th–90th [0.00, 1.00] | n=78: fc mean 0.10; obs mean 0.78, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.15] | n=97: fc mean 0.06; obs mean 0.58, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.40] | n=99: fc mean 0.11; obs mean 0.58, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | forecast high |
| 1–3 | n=80: fc mean 1.90; obs mean 4.21, median 3.25 [1.50, 6.00], 10th–90th [0.50, 9.50] | n=11 **thin**: fc mean 1.81; obs mean 2.82, median 2.00 [0.75, 3.00], 10th–90th n/a (under 30) | n=19 **thin**: fc mean 1.92; obs mean 3.24, median 2.50 [2.00, 4.00], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 1.96; obs mean 3.32, median 2.00 [1.50, 4.00], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 1.71; obs mean 4.36, median 3.00 [1.12, 6.88], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 1.82; obs mean 5.46, median 5.00 [2.75, 7.50], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 2.05; obs mean 5.09, median 4.50 [1.38, 6.75], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=70: fc mean 4.34; obs mean 6.16, median 5.00 [3.00, 8.50], 10th–90th [2.00, 11.30] | n=10 **thin**: fc mean 4.35; obs mean 6.65, median 4.75 [4.00, 9.50], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 4.13; obs mean 7.00, median 6.00 [4.50, 8.88], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 4.05; obs mean 4.88, median 3.50 [2.00, 7.50], 10th–90th n/a (under 30) | n=18 **thin**: fc mean 4.42; obs mean 6.56, median 4.00 [3.12, 8.62], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 4.86; obs mean 7.61, median 7.00 [5.00, 9.38], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 4.15; obs mean 4.90, median 3.00 [2.25, 7.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=74: fc mean 8.52; obs mean 10.47, median 9.75 [7.00, 13.50], 10th–90th [5.15, 17.85] | n=12 **thin**: fc mean 8.17; obs mean 9.79, median 10.25 [6.00, 14.62], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 7.71; obs mean 10.60, median 10.25 [6.50, 15.25], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 8.90; obs mean 9.89, median 10.50 [8.00, 12.00], 10th–90th n/a (under 30) | n=22: fc mean 9.08; obs mean 10.23, median 7.50 [6.12, 12.00], 10th–90th n/a (under 30) | n=20: fc mean 8.00; obs mean 11.47, median 10.75 [9.12, 14.12], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 8.73; obs mean 9.62, median 7.50 [7.00, 13.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=51: fc mean 15.82; obs mean 15.26, median 14.50 [9.75, 19.50], 10th–90th [9.00, 22.00] | n=2 **thin**: fc mean 20.43; obs mean 20.50, median 20.50 [16.00, 25.00], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 14.47; obs mean 16.07, median 17.00 [12.50, 19.75], 10th–90th n/a (under 30) | n=7 **thin**: fc mean 15.93; obs mean 13.07, median 14.00 [9.75, 16.50], 10th–90th n/a (under 30) | n=20: fc mean 15.69; obs mean 15.68, median 15.00 [10.75, 19.12], 10th–90th n/a (under 30) | n=8 **thin**: fc mean 16.19; obs mean 15.00, median 14.25 [12.25, 17.75], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 16.76; obs mean 15.67, median 18.00 [9.00, 21.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=125: hit 89% (111), bust 2% (3); reported 6"+ n=175: missed 19% (33) |
| 2025-26 (held out) | said 6"+ n=14 thin: hit 79% (11), bust 7% (1); reported 6"+ n=17 thin: missed 12% (2) |
| 2020-21 | said 6"+ n=17 thin: hit 82% (14), bust 6% (1); reported 6"+ n=24: missed 17% (4) |
| 2021-22 | said 6"+ n=16 thin: hit 81% (13), bust 6% (1); reported 6"+ n=22: missed 18% (4) |
| 2022-23 | said 6"+ n=42: hit 88% (37), bust 0% (0); reported 6"+ n=53: missed 17% (9) |
| 2023-24 | said 6"+ n=28: hit 96% (27), bust 0% (0); reported 6"+ n=43: missed 19% (8) |
| 2024-25 | said 6"+ n=22: hit 91% (20), bust 5% (1); reported 6"+ n=33: missed 24% (8) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=457: fc mean 0.07; obs mean 0.59, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=111: fc mean 0.05; obs mean 0.11, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=88: fc mean 0.11; obs mean 0.80, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.00] | n=102: fc mean 0.03; obs mean 0.15, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.50] | n=74: fc mean 0.09; obs mean 0.80, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.50] | n=94: fc mean 0.05; obs mean 0.71, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.70] | n=99: fc mean 0.10; obs mean 0.60, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | forecast high |
| 1–3 | n=80: fc mean 1.94; obs mean 3.38, median 2.00 [1.00, 4.12], 10th–90th [0.00, 9.05] | n=15 **thin**: fc mean 1.84; obs mean 3.57, median 1.50 [0.00, 4.00], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 2.10; obs mean 3.97, median 2.50 [1.50, 4.00], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 1.86; obs mean 2.81, median 1.75 [1.38, 3.50], 10th–90th n/a (under 30) | n=22: fc mean 1.79; obs mean 3.41, median 1.25 [0.12, 5.50], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 2.04; obs mean 4.13, median 3.00 [1.75, 6.75], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 1.95; obs mean 2.23, median 1.00 [0.25, 3.25], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=67: fc mean 4.54; obs mean 7.16, median 6.50 [4.00, 8.75], 10th–90th [2.50, 15.20] | n=9 **thin**: fc mean 4.68; obs mean 3.56, median 3.00 [2.00, 4.50], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 4.16; obs mean 6.33, median 5.25 [4.38, 8.25], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 4.72; obs mean 4.58, median 3.50 [2.00, 7.00], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 4.54; obs mean 10.27, median 9.00 [4.00, 13.75], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 4.66; obs mean 7.50, median 6.75 [5.12, 8.00], 10th–90th n/a (under 30) | n=17 **thin**: fc mean 4.58; obs mean 7.41, median 7.00 [4.00, 8.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=80: fc mean 8.40; obs mean 8.65, median 7.50 [4.88, 11.62], 10th–90th [2.95, 16.05] | n=10 **thin**: fc mean 8.26; obs mean 7.45, median 7.00 [3.25, 11.75], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 7.82; obs mean 8.07, median 6.00 [3.62, 10.88], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 8.63; obs mean 8.18, median 8.50 [3.62, 10.88], 10th–90th n/a (under 30) | n=20: fc mean 8.71; obs mean 8.30, median 7.00 [5.50, 10.38], 10th–90th n/a (under 30) | n=19 **thin**: fc mean 8.56; obs mean 11.16, median 10.50 [8.25, 15.00], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 8.04; obs mean 6.65, median 7.00 [3.00, 7.50], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=58: fc mean 16.52; obs mean 14.77, median 14.00 [9.50, 19.38], 10th–90th [7.35, 22.30] | n=7 **thin**: fc mean 15.13; obs mean 15.21, median 14.50 [11.75, 15.25], 10th–90th n/a (under 30) | n=4 **thin**: fc mean 18.87; obs mean 20.38, median 18.75 [16.75, 22.38], 10th–90th n/a (under 30) | n=6 **thin**: fc mean 16.65; obs mean 14.25, median 12.50 [10.25, 17.75], 10th–90th n/a (under 30) | n=25: fc mean 17.04; obs mean 14.60, median 14.00 [9.50, 19.00], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 14.28; obs mean 13.00, median 12.50 [9.75, 16.25], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 16.64; obs mean 15.12, median 15.25 [9.00, 20.38], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=138: hit 79% (109), bust 6% (8); reported 6"+ n=175: missed 17% (29) |
| 2025-26 (held out) | said 6"+ n=17 thin: hit 76% (13), bust 6% (1); reported 6"+ n=17 thin: missed 18% (3) |
| 2020-21 | said 6"+ n=18 thin: hit 67% (12), bust 11% (2); reported 6"+ n=24: missed 25% (6) |
| 2021-22 | said 6"+ n=20: hit 75% (15), bust 15% (3); reported 6"+ n=22: missed 14% (3) |
| 2022-23 | said 6"+ n=45: hit 82% (37), bust 0% (0); reported 6"+ n=53: missed 17% (9) |
| 2023-24 | said 6"+ n=30: hit 87% (26), bust 0% (0); reported 6"+ n=43: missed 19% (8) |
| 2024-25 | said 6"+ n=25: hit 76% (19), bust 12% (3); reported 6"+ n=33: missed 9% (3) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=464: fc mean 0.08; obs mean 0.62, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | n=114: fc mean 0.06; obs mean 0.11, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.00] | n=88: fc mean 0.09; obs mean 0.80, median 0.00 [0.00, 0.50], 10th–90th [0.00, 2.00] | n=103: fc mean 0.04; obs mean 0.22, median 0.00 [0.00, 0.00], 10th–90th [0.00, 0.90] | n=77: fc mean 0.12; obs mean 0.90, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.70] | n=94: fc mean 0.04; obs mean 0.59, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.35] | n=102: fc mean 0.11; obs mean 0.66, median 0.00 [0.00, 0.00], 10th–90th [0.00, 2.00] | forecast high |
| 1–3 | n=78: fc mean 1.93; obs mean 3.61, median 2.00 [1.00, 4.88], 10th–90th [0.00, 9.15] | n=11 **thin**: fc mean 1.64; obs mean 4.73, median 3.50 [1.00, 5.00], 10th–90th n/a (under 30) | n=18 **thin**: fc mean 2.00; obs mean 4.11, median 2.50 [1.50, 4.38], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 1.74; obs mean 2.57, median 1.50 [1.25, 3.25], 10th–90th n/a (under 30) | n=19 **thin**: fc mean 1.80; obs mean 3.45, median 1.50 [0.50, 5.00], 10th–90th n/a (under 30) | n=15 **thin**: fc mean 1.93; obs mean 5.13, median 4.00 [2.00, 7.75], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 2.29; obs mean 2.41, median 2.00 [1.00, 4.25], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=67: fc mean 4.53; obs mean 7.13, median 6.50 [3.75, 8.50], 10th–90th [2.50, 15.00] | n=13 **thin**: fc mean 4.51; obs mean 3.69, median 3.00 [2.00, 4.50], 10th–90th n/a (under 30) | n=10 **thin**: fc mean 4.44; obs mean 6.55, median 5.25 [4.12, 7.75], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 4.66; obs mean 5.19, median 4.50 [2.38, 7.25], 10th–90th n/a (under 30) | n=13 **thin**: fc mean 4.47; obs mean 10.38, median 9.00 [4.00, 15.00], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 4.14; obs mean 6.08, median 6.00 [5.00, 8.00], 10th–90th n/a (under 30) | n=16 **thin**: fc mean 4.82; obs mean 7.56, median 7.00 [3.00, 8.62], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=80: fc mean 8.37; obs mean 9.47, median 9.00 [5.38, 13.12], 10th–90th [2.95, 18.00] | n=10 **thin**: fc mean 9.02; obs mean 10.50, median 12.75 [6.75, 14.25], 10th–90th n/a (under 30) | n=14 **thin**: fc mean 7.72; obs mean 8.07, median 6.00 [3.62, 10.88], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 8.52; obs mean 8.67, median 9.25 [2.75, 11.25], 10th–90th n/a (under 30) | n=20: fc mean 8.86; obs mean 9.00, median 7.00 [5.50, 10.38], 10th–90th n/a (under 30) | n=23: fc mean 8.45; obs mean 12.07, median 11.50 [9.50, 16.25], 10th–90th n/a (under 30) | n=11 **thin**: fc mean 7.98; obs mean 7.59, median 7.50 [3.25, 11.25], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=53: fc mean 16.02; obs mean 14.46, median 14.00 [9.50, 19.00], 10th–90th [7.10, 21.90] | n=4 **thin**: fc mean 16.81; obs mean 15.38, median 11.75 [10.75, 16.38], 10th–90th n/a (under 30) | n=4 **thin**: fc mean 19.52; obs mean 20.38, median 18.75 [16.75, 22.38], 10th–90th n/a (under 30) | n=5 **thin**: fc mean 16.27; obs mean 14.20, median 14.00 [10.00, 18.50], 10th–90th n/a (under 30) | n=23: fc mean 16.51; obs mean 14.30, median 14.00 [9.50, 17.75], 10th–90th n/a (under 30) | n=9 **thin**: fc mean 13.66; obs mean 11.72, median 11.50 [10.00, 13.50], 10th–90th n/a (under 30) | n=12 **thin**: fc mean 15.56; obs mean 14.96, median 15.25 [9.00, 20.38], 10th–90th n/a (under 30) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=133: hit 80% (107), bust 6% (8); reported 6"+ n=175: missed 18% (31) |
| 2025-26 (held out) | said 6"+ n=14 thin: hit 86% (12), bust 0% (0); reported 6"+ n=17 thin: missed 18% (3) |
| 2020-21 | said 6"+ n=18 thin: hit 67% (12), bust 11% (2); reported 6"+ n=24: missed 29% (7) |
| 2021-22 | said 6"+ n=17 thin: hit 76% (13), bust 18% (3); reported 6"+ n=22: missed 14% (3) |
| 2022-23 | said 6"+ n=43: hit 81% (35), bust 0% (0); reported 6"+ n=53: missed 17% (9) |
| 2023-24 | said 6"+ n=32: hit 88% (28), bust 0% (0); reported 6"+ n=43: missed 21% (9) |
| 2024-25 | said 6"+ n=23: hit 83% (19), bust 13% (3); reported 6"+ n=33: missed 9% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |

## Alta (check line)

### first24: 12z run of the day before the end, f00 to the end; 23 h of the 24 (11Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=479: withheld (private reports) | n=116: withheld (private reports) | n=92: withheld (private reports) | n=110: withheld (private reports) | n=83: withheld (private reports) | n=92: withheld (private reports) | n=102: withheld (private reports) | forecast high |
| 1–3 | n=84: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=62: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=58: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=44: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=102: hit 86% (88), bust 2% (2); reported 6"+ n=155: missed 25% (38) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 91% (10), bust 0% (0); reported 6"+ n=18 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=7 thin: hit 71% (5), bust 29% (2); reported 6"+ n=15 thin: missed 40% (6) |
| 2021-22 | said 6"+ n=18 thin: hit 72% (13), bust 0% (0); reported 6"+ n=19 thin: missed 11% (2) |
| 2022-23 | said 6"+ n=35: hit 86% (30), bust 0% (0); reported 6"+ n=47: missed 21% (10) |
| 2023-24 | said 6"+ n=24: hit 96% (23), bust 0% (0); reported 6"+ n=43: missed 23% (10) |
| 2024-25 | said 6"+ n=18 thin: hit 94% (17), bust 0% (0); reported 6"+ n=31: missed 32% (10) |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=460: withheld (private reports) | n=115: withheld (private reports) | n=86: withheld (private reports) | n=107: withheld (private reports) | n=77: withheld (private reports) | n=94: withheld (private reports) | n=96: withheld (private reports) | forecast high |
| 1–3 | n=73: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=69: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=74: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=21: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=50: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=124: hit 82% (102), bust 4% (5); reported 6"+ n=155: missed 18% (28) |
| 2025-26 (held out) | said 6"+ n=15 thin: hit 80% (12), bust 7% (1); reported 6"+ n=18 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=14 thin: hit 57% (8), bust 29% (4); reported 6"+ n=15 thin: missed 33% (5) |
| 2021-22 | said 6"+ n=16 thin: hit 81% (13), bust 0% (0); reported 6"+ n=19 thin: missed 11% (2) |
| 2022-23 | said 6"+ n=41: hit 80% (33), bust 2% (1); reported 6"+ n=47: missed 15% (7) |
| 2023-24 | said 6"+ n=29: hit 97% (28), bust 0% (0); reported 6"+ n=43: missed 16% (7) |
| 2024-25 | said 6"+ n=24: hit 83% (20), bust 0% (0); reported 6"+ n=31: missed 23% (7) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=454: withheld (private reports) | n=111: withheld (private reports) | n=88: withheld (private reports) | n=104: withheld (private reports) | n=73: withheld (private reports) | n=91: withheld (private reports) | n=98: withheld (private reports) | forecast high |
| 1–3 | n=75: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=65: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=77: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=55: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=132: hit 72% (95), bust 8% (10); reported 6"+ n=155: missed 16% (25) |
| 2025-26 (held out) | said 6"+ n=17 thin: hit 76% (13), bust 6% (1); reported 6"+ n=18 thin: missed 11% (2) |
| 2020-21 | said 6"+ n=14 thin: hit 36% (5), bust 36% (5); reported 6"+ n=15 thin: missed 33% (5) |
| 2021-22 | said 6"+ n=20: hit 70% (14), bust 15% (3); reported 6"+ n=19 thin: missed 11% (2) |
| 2022-23 | said 6"+ n=44: hit 75% (33), bust 2% (1); reported 6"+ n=47: missed 15% (7) |
| 2023-24 | said 6"+ n=29: hit 86% (25), bust 0% (0); reported 6"+ n=43: missed 16% (7) |
| 2024-25 | said 6"+ n=25: hit 72% (18), bust 4% (1); reported 6"+ n=31: missed 13% (4) |

## Snowbird

No 5 am report time in `pipeline/obs.json` (not stated, or stated at another hour): the 5 am clock is assumed, a description only.

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=450: withheld (private reports) | n=98: withheld (private reports) | n=88: withheld (private reports) | n=100: withheld (private reports) | n=80: withheld (private reports) | n=89: withheld (private reports) | n=93: withheld (private reports) | forecast high |
| 1–3 | n=74: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=68: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=60: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=61: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=121: hit 87% (105), bust 2% (3); reported 6"+ n=155: missed 17% (27) |
| 2025-26 (held out) | said 6"+ n=12 thin: hit 92% (11), bust 0% (0); reported 6"+ n=16 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=13 thin: hit 85% (11), bust 8% (1); reported 6"+ n=21: missed 24% (5) |
| 2021-22 | said 6"+ n=20: hit 80% (16), bust 0% (0); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=39: hit 82% (32), bust 5% (2); reported 6"+ n=45: missed 20% (9) |
| 2023-24 | said 6"+ n=28: hit 93% (26), bust 0% (0); reported 6"+ n=39: missed 18% (7) |
| 2024-25 | said 6"+ n=21: hit 95% (20), bust 0% (0); reported 6"+ n=30: missed 17% (5) |

The rule's cell is the nearest cell here.

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=440: withheld (private reports) | n=101: withheld (private reports) | n=87: withheld (private reports) | n=98: withheld (private reports) | n=75: withheld (private reports) | n=93: withheld (private reports) | n=87: withheld (private reports) | forecast high |
| 1–3 | n=68: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=69: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=73: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=62: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=135: hit 82% (111), bust 5% (7); reported 6"+ n=155: missed 12% (19) |
| 2025-26 (held out) | said 6"+ n=18 thin: hit 67% (12), bust 11% (2); reported 6"+ n=16 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=17 thin: hit 76% (13), bust 12% (2); reported 6"+ n=21: missed 19% (4) |
| 2021-22 | said 6"+ n=19 thin: hit 79% (15), bust 11% (2); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=43: hit 77% (33), bust 5% (2); reported 6"+ n=45: missed 16% (7) |
| 2023-24 | said 6"+ n=31: hit 94% (29), bust 0% (0); reported 6"+ n=39: missed 10% (4) |
| 2024-25 | said 6"+ n=25: hit 84% (21), bust 4% (1); reported 6"+ n=30: missed 13% (4) |

The rule's cell is the nearest cell here.

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=433: withheld (private reports) | n=95: withheld (private reports) | n=83: withheld (private reports) | n=97: withheld (private reports) | n=72: withheld (private reports) | n=90: withheld (private reports) | n=91: withheld (private reports) | forecast high |
| 1–3 | n=70: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=58: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=83: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=68: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=151: hit 72% (108), bust 12% (18); reported 6"+ n=155: missed 14% (22) |
| 2025-26 (held out) | said 6"+ n=19 thin: hit 68% (13), bust 11% (2); reported 6"+ n=16 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=21: hit 52% (11), bust 29% (6); reported 6"+ n=21: missed 29% (6) |
| 2021-22 | said 6"+ n=23: hit 61% (14), bust 26% (6); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=44: hit 73% (32), bust 7% (3); reported 6"+ n=45: missed 16% (7) |
| 2023-24 | said 6"+ n=34: hit 85% (29), bust 0% (0); reported 6"+ n=39: missed 15% (6) |
| 2024-25 | said 6"+ n=29: hit 76% (22), bust 10% (3); reported 6"+ n=30: missed 7% (2) |

The rule's cell is the nearest cell here.

## Jackson Hole

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=400: withheld (private reports) | n=89: withheld (private reports) | n=78: withheld (private reports) | n=91: withheld (private reports) | n=66: withheld (private reports) | n=84: withheld (private reports) | n=81: withheld (private reports) | forecast high |
| 1–3 | n=95: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=24: withheld (private reports) | n=20: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=85: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=71: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=31: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=102: hit 85% (87), bust 6% (6); reported 6"+ n=153: missed 17% (26) |
| 2025-26 (held out) | said 6"+ n=21: hit 76% (16), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=14 thin: hit 86% (12), bust 0% (0); reported 6"+ n=33: missed 24% (8) |
| 2021-22 | said 6"+ n=17 thin: hit 100% (17), bust 0% (0); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=24: hit 79% (19), bust 8% (2); reported 6"+ n=42: missed 21% (9) |
| 2023-24 | said 6"+ n=19 thin: hit 84% (16), bust 0% (0); reported 6"+ n=25: missed 20% (5) |
| 2024-25 | said 6"+ n=28: hit 82% (23), bust 14% (4); reported 6"+ n=33: missed 12% (4) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=414: withheld (private reports) | n=92: withheld (private reports) | n=81: withheld (private reports) | n=94: withheld (private reports) | n=69: withheld (private reports) | n=86: withheld (private reports) | n=84: withheld (private reports) | forecast high |
| 1–3 | n=93: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=24: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=77: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=77: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=21: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=98: hit 91% (89), bust 4% (4); reported 6"+ n=153: missed 18% (28) |
| 2025-26 (held out) | said 6"+ n=17 thin: hit 82% (14), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=15 thin: hit 93% (14), bust 0% (0); reported 6"+ n=33: missed 24% (8) |
| 2021-22 | said 6"+ n=16 thin: hit 100% (16), bust 0% (0); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=24: hit 83% (20), bust 8% (2); reported 6"+ n=42: missed 21% (9) |
| 2023-24 | said 6"+ n=18 thin: hit 94% (17), bust 0% (0); reported 6"+ n=25: missed 20% (5) |
| 2024-25 | said 6"+ n=25: hit 88% (22), bust 8% (2); reported 6"+ n=33: missed 15% (5) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: forecast low before 2025-26, 2025-26 thin | no reading: forecast low before 2025-26, 2025-26 thin | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=375: withheld (private reports) | n=85: withheld (private reports) | n=73: withheld (private reports) | n=84: withheld (private reports) | n=58: withheld (private reports) | n=82: withheld (private reports) | n=78: withheld (private reports) | forecast high |
| 1–3 | n=89: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=20: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=87: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=89: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=41: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=130: hit 78% (102), bust 6% (8); reported 6"+ n=153: missed 12% (18) |
| 2025-26 (held out) | said 6"+ n=26: hit 77% (20), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 84% (16), bust 5% (1); reported 6"+ n=33: missed 15% (5) |
| 2021-22 | said 6"+ n=17 thin: hit 82% (14), bust 6% (1); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=40: hit 80% (32), bust 0% (0); reported 6"+ n=42: missed 17% (7) |
| 2023-24 | said 6"+ n=23: hit 70% (16), bust 9% (2); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=31: hit 77% (24), bust 13% (4); reported 6"+ n=33: missed 6% (2) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=384: withheld (private reports) | n=87: withheld (private reports) | n=73: withheld (private reports) | n=87: withheld (private reports) | n=59: withheld (private reports) | n=85: withheld (private reports) | n=80: withheld (private reports) | forecast high |
| 1–3 | n=96: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=24: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=81: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=90: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=26: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=22: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=30: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=120: hit 82% (98), bust 3% (4); reported 6"+ n=153: missed 13% (20) |
| 2025-26 (held out) | said 6"+ n=23: hit 83% (19), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 84% (16), bust 0% (0); reported 6"+ n=33: missed 18% (6) |
| 2021-22 | said 6"+ n=18 thin: hit 83% (15), bust 6% (1); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=33: hit 82% (27), bust 0% (0); reported 6"+ n=42: missed 17% (7) |
| 2023-24 | said 6"+ n=21: hit 76% (16), bust 5% (1); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=29: hit 83% (24), bust 7% (2); reported 6"+ n=33: missed 9% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=368: withheld (private reports) | n=82: withheld (private reports) | n=70: withheld (private reports) | n=86: withheld (private reports) | n=57: withheld (private reports) | n=79: withheld (private reports) | n=76: withheld (private reports) | forecast high |
| 1–3 | n=86: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=84: withheld (private reports) | n=21: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=103: withheld (private reports) | n=20: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=30: withheld (private reports) | n=24: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=40: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=143: hit 72% (103), bust 8% (12); reported 6"+ n=153: missed 12% (19) |
| 2025-26 (held out) | said 6"+ n=24: hit 71% (17), bust 8% (2); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 84% (16), bust 5% (1); reported 6"+ n=33: missed 18% (6) |
| 2021-22 | said 6"+ n=22: hit 68% (15), bust 9% (2); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=40: hit 75% (30), bust 8% (3); reported 6"+ n=42: missed 14% (6) |
| 2023-24 | said 6"+ n=31: hit 65% (20), bust 3% (1); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=31: hit 71% (22), bust 16% (5); reported 6"+ n=33: missed 9% (3) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=380: withheld (private reports) | n=82: withheld (private reports) | n=74: withheld (private reports) | n=86: withheld (private reports) | n=58: withheld (private reports) | n=85: withheld (private reports) | n=77: withheld (private reports) | forecast high |
| 1–3 | n=88: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=81: withheld (private reports) | n=23: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=97: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=35: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=132: hit 77% (102), bust 8% (10); reported 6"+ n=153: missed 13% (20) |
| 2025-26 (held out) | said 6"+ n=20: hit 75% (15), bust 10% (2); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=20: hit 85% (17), bust 5% (1); reported 6"+ n=33: missed 21% (7) |
| 2021-22 | said 6"+ n=21: hit 71% (15), bust 10% (2); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=38: hit 79% (30), bust 5% (2); reported 6"+ n=42: missed 14% (6) |
| 2023-24 | said 6"+ n=25: hit 76% (19), bust 4% (1); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=28: hit 75% (21), bust 14% (4); reported 6"+ n=33: missed 9% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Grand Targhee

No 5 am report time in `pipeline/obs.json` (not stated, or stated at another hour): the 5 am clock is assumed, a description only.

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=374: withheld (private reports) | n=99: withheld (private reports) | n=80: withheld (private reports) | n=96: withheld (private reports) | n=51: withheld (private reports) | n=56: withheld (private reports) | n=91: withheld (private reports) | forecast high |
| 1–3 | n=77: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=70: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=70: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=21: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=12 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | none | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=82: hit 76% (62), bust 7% (6); reported 6"+ n=114: missed 16% (18) |
| 2025-26 (held out) | said 6"+ n=14 thin: hit 71% (10), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 | said 6"+ n=14 thin: hit 93% (13), bust 0% (0); reported 6"+ n=27: missed 11% (3) |
| 2021-22 | said 6"+ n=19 thin: hit 68% (13), bust 11% (2); reported 6"+ n=18 thin: missed 6% (1) |
| 2022-23 | said 6"+ n=12 thin: hit 67% (8), bust 8% (1); reported 6"+ n=22: missed 23% (5) |
| 2023-24 | said 6"+ n=13 thin: hit 77% (10), bust 0% (0); reported 6"+ n=18 thin: missed 17% (3) |
| 2024-25 | said 6"+ n=24: hit 75% (18), bust 12% (3); reported 6"+ n=29: missed 21% (6) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=384: withheld (private reports) | n=105: withheld (private reports) | n=84: withheld (private reports) | n=97: withheld (private reports) | n=50: withheld (private reports) | n=57: withheld (private reports) | n=96: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 1–3 | n=86: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=69: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=55: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=9 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=64: hit 77% (49), bust 6% (4); reported 6"+ n=114: missed 25% (28) |
| 2025-26 (held out) | said 6"+ n=10 thin: hit 80% (8), bust 0% (0); reported 6"+ n=15 thin: missed 20% (3) |
| 2020-21 | said 6"+ n=10 thin: hit 90% (9), bust 0% (0); reported 6"+ n=27: missed 19% (5) |
| 2021-22 | said 6"+ n=12 thin: hit 67% (8), bust 8% (1); reported 6"+ n=18 thin: missed 11% (2) |
| 2022-23 | said 6"+ n=9 thin: hit 67% (6), bust 11% (1); reported 6"+ n=22: missed 41% (9) |
| 2023-24 | said 6"+ n=12 thin: hit 83% (10), bust 0% (0); reported 6"+ n=18 thin: missed 22% (4) |
| 2024-25 | said 6"+ n=21: hit 76% (16), bust 10% (2); reported 6"+ n=29: missed 28% (8) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | no reading: mean forecast inside the observed 25th-75th | depends on the cell |
| 1–3 | no reading: forecast low before 2025-26, 2025-26 thin | no reading: forecast low before 2025-26, 2025-26 thin | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=337: withheld (private reports) | n=93: withheld (private reports) | n=72: withheld (private reports) | n=88: withheld (private reports) | n=46: withheld (private reports) | n=47: withheld (private reports) | n=84: withheld (private reports) | forecast high |
| 1–3 | n=96: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=22: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=83: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=68: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=18 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=86: hit 71% (61), bust 5% (4); reported 6"+ n=114: missed 18% (21) |
| 2025-26 (held out) | said 6"+ n=19 thin: hit 63% (12), bust 0% (0); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 | said 6"+ n=18 thin: hit 78% (14), bust 0% (0); reported 6"+ n=27: missed 22% (6) |
| 2021-22 | said 6"+ n=12 thin: hit 75% (9), bust 8% (1); reported 6"+ n=18 thin: missed 11% (2) |
| 2022-23 | said 6"+ n=18 thin: hit 56% (10), bust 11% (2); reported 6"+ n=22: missed 27% (6) |
| 2023-24 | said 6"+ n=16 thin: hit 75% (12), bust 6% (1); reported 6"+ n=18 thin: missed 22% (4) |
| 2024-25 | said 6"+ n=22: hit 73% (16), bust 0% (0); reported 6"+ n=29: missed 10% (3) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=352: withheld (private reports) | n=95: withheld (private reports) | n=72: withheld (private reports) | n=94: withheld (private reports) | n=47: withheld (private reports) | n=51: withheld (private reports) | n=88: withheld (private reports) | forecast high |
| 1–3 | n=103: withheld (private reports) | n=21: withheld (private reports) | n=22: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=25: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=76: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=59: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=12 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=71: hit 68% (48), bust 6% (4); reported 6"+ n=114: missed 25% (29) |
| 2025-26 (held out) | said 6"+ n=16 thin: hit 62% (10), bust 0% (0); reported 6"+ n=15 thin: missed 13% (2) |
| 2020-21 | said 6"+ n=13 thin: hit 77% (10), bust 0% (0); reported 6"+ n=27: missed 26% (7) |
| 2021-22 | said 6"+ n=10 thin: hit 80% (8), bust 10% (1); reported 6"+ n=18 thin: missed 17% (3) |
| 2022-23 | said 6"+ n=16 thin: hit 50% (8), bust 12% (2); reported 6"+ n=22: missed 36% (8) |
| 2023-24 | said 6"+ n=12 thin: hit 67% (8), bust 8% (1); reported 6"+ n=18 thin: missed 28% (5) |
| 2024-25 | said 6"+ n=20: hit 70% (14), bust 0% (0); reported 6"+ n=29: missed 21% (6) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=325: withheld (private reports) | n=90: withheld (private reports) | n=71: withheld (private reports) | n=89: withheld (private reports) | n=43: withheld (private reports) | n=45: withheld (private reports) | n=77: withheld (private reports) | forecast high |
| 1–3 | n=92: withheld (private reports) | n=21: withheld (private reports) | n=20: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=26: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=93: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=22: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=75: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=23: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=17 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=92: hit 62% (57), bust 10% (9); reported 6"+ n=114: missed 18% (20) |
| 2025-26 (held out) | said 6"+ n=15 thin: hit 60% (9), bust 13% (2); reported 6"+ n=15 thin: missed 7% (1) |
| 2020-21 | said 6"+ n=15 thin: hit 73% (11), bust 0% (0); reported 6"+ n=27: missed 11% (3) |
| 2021-22 | said 6"+ n=13 thin: hit 54% (7), bust 8% (1); reported 6"+ n=18 thin: missed 17% (3) |
| 2022-23 | said 6"+ n=19 thin: hit 53% (10), bust 11% (2); reported 6"+ n=22: missed 32% (7) |
| 2023-24 | said 6"+ n=18 thin: hit 72% (13), bust 6% (1); reported 6"+ n=18 thin: missed 6% (1) |
| 2024-25 | said 6"+ n=27: hit 59% (16), bust 19% (5); reported 6"+ n=29: missed 21% (6) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=332: withheld (private reports) | n=94: withheld (private reports) | n=71: withheld (private reports) | n=92: withheld (private reports) | n=44: withheld (private reports) | n=47: withheld (private reports) | n=78: withheld (private reports) | forecast high |
| 1–3 | n=110: withheld (private reports) | n=24: withheld (private reports) | n=28: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=29: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=86: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=22: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=58: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=16 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=74: hit 65% (48), bust 7% (5); reported 6"+ n=114: missed 27% (31) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 64% (7), bust 9% (1); reported 6"+ n=15 thin: missed 20% (3) |
| 2020-21 | said 6"+ n=13 thin: hit 69% (9), bust 0% (0); reported 6"+ n=27: missed 37% (10) |
| 2021-22 | said 6"+ n=9 thin: hit 67% (6), bust 11% (1); reported 6"+ n=18 thin: missed 28% (5) |
| 2022-23 | said 6"+ n=15 thin: hit 53% (8), bust 7% (1); reported 6"+ n=22: missed 36% (8) |
| 2023-24 | said 6"+ n=18 thin: hit 72% (13), bust 6% (1); reported 6"+ n=18 thin: missed 11% (2) |
| 2024-25 | said 6"+ n=19 thin: hit 63% (12), bust 11% (2); reported 6"+ n=29: missed 21% (6) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |

## Steamboat

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=439: withheld (private reports) | n=106: withheld (private reports) | n=80: withheld (private reports) | n=96: withheld (private reports) | n=75: withheld (private reports) | n=96: withheld (private reports) | n=92: withheld (private reports) | forecast high |
| 1–3 | n=86: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=70: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=80: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=26: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=106: hit 73% (77), bust 8% (8); reported 6"+ n=105: missed 8% (8) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 82% (9), bust 0% (0); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=16 thin: hit 56% (9), bust 6% (1); reported 6"+ n=14 thin: missed 29% (4) |
| 2021-22 | said 6"+ n=13 thin: hit 77% (10), bust 15% (2); reported 6"+ n=17 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=31: hit 74% (23), bust 10% (3); reported 6"+ n=32: missed 6% (2) |
| 2023-24 | said 6"+ n=24: hit 88% (21), bust 4% (1); reported 6"+ n=25: missed 4% (1) |
| 2024-25 | said 6"+ n=22: hit 64% (14), bust 5% (1); reported 6"+ n=17 thin: missed 6% (1) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=455: withheld (private reports) | n=108: withheld (private reports) | n=82: withheld (private reports) | n=99: withheld (private reports) | n=78: withheld (private reports) | n=99: withheld (private reports) | n=97: withheld (private reports) | forecast high |
| 1–3 | n=79: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=74: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=72: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=21: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=93: hit 75% (70), bust 6% (6); reported 6"+ n=105: missed 9% (9) |
| 2025-26 (held out) | said 6"+ n=9 thin: hit 78% (7), bust 0% (0); reported 6"+ n=10 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=11 thin: hit 64% (7), bust 9% (1); reported 6"+ n=14 thin: missed 29% (4) |
| 2021-22 | said 6"+ n=11 thin: hit 82% (9), bust 9% (1); reported 6"+ n=17 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=29: hit 72% (21), bust 10% (3); reported 6"+ n=32: missed 6% (2) |
| 2023-24 | said 6"+ n=21: hit 90% (19), bust 0% (0); reported 6"+ n=25: missed 4% (1) |
| 2024-25 | said 6"+ n=21: hit 67% (14), bust 5% (1); reported 6"+ n=17 thin: missed 12% (2) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: forecast low before 2025-26, 2025-26 thin | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=414: withheld (private reports) | n=95: withheld (private reports) | n=77: withheld (private reports) | n=92: withheld (private reports) | n=67: withheld (private reports) | n=90: withheld (private reports) | n=88: withheld (private reports) | forecast high |
| 1–3 | n=85: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=86: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=27: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=80: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=35: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=115: hit 70% (80), bust 9% (10); reported 6"+ n=105: missed 6% (6) |
| 2025-26 (held out) | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 | said 6"+ n=14 thin: hit 57% (8), bust 7% (1); reported 6"+ n=14 thin: missed 7% (1) |
| 2021-22 | said 6"+ n=24: hit 62% (15), bust 12% (3); reported 6"+ n=17 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=30: hit 77% (23), bust 7% (2); reported 6"+ n=32: missed 6% (2) |
| 2023-24 | said 6"+ n=25: hit 80% (20), bust 4% (1); reported 6"+ n=25: missed 4% (1) |
| 2024-25 | said 6"+ n=22: hit 64% (14), bust 14% (3); reported 6"+ n=17 thin: missed 12% (2) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=432: withheld (private reports) | n=98: withheld (private reports) | n=83: withheld (private reports) | n=94: withheld (private reports) | n=72: withheld (private reports) | n=91: withheld (private reports) | n=92: withheld (private reports) | forecast high |
| 1–3 | n=83: withheld (private reports) | n=21: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=85: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=76: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=24: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=100: hit 70% (70), bust 9% (9); reported 6"+ n=105: missed 6% (6) |
| 2025-26 (held out) | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 | said 6"+ n=11 thin: hit 55% (6), bust 9% (1); reported 6"+ n=14 thin: missed 14% (2) |
| 2021-22 | said 6"+ n=19 thin: hit 58% (11), bust 11% (2); reported 6"+ n=17 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=27: hit 74% (20), bust 7% (2); reported 6"+ n=32: missed 6% (2) |
| 2023-24 | said 6"+ n=22: hit 91% (20), bust 5% (1); reported 6"+ n=25: missed 0% (0) |
| 2024-25 | said 6"+ n=21: hit 62% (13), bust 14% (3); reported 6"+ n=17 thin: missed 12% (2) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=390: withheld (private reports) | n=95: withheld (private reports) | n=73: withheld (private reports) | n=87: withheld (private reports) | n=58: withheld (private reports) | n=90: withheld (private reports) | n=82: withheld (private reports) | forecast high |
| 1–3 | n=109: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=28: withheld (private reports) | n=21: withheld (private reports) | n=23: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=84: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=27: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=73: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=44: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=117: hit 67% (78), bust 12% (14); reported 6"+ n=105: missed 8% (8) |
| 2025-26 (held out) | said 6"+ n=15 thin: hit 47% (7), bust 13% (2); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 | said 6"+ n=18 thin: hit 44% (8), bust 22% (4); reported 6"+ n=14 thin: missed 14% (2) |
| 2021-22 | said 6"+ n=24: hit 62% (15), bust 17% (4); reported 6"+ n=17 thin: missed 12% (2) |
| 2022-23 | said 6"+ n=31: hit 71% (22), bust 6% (2); reported 6"+ n=32: missed 6% (2) |
| 2023-24 | said 6"+ n=22: hit 86% (19), bust 5% (1); reported 6"+ n=25: missed 4% (1) |
| 2024-25 | said 6"+ n=22: hit 64% (14), bust 14% (3); reported 6"+ n=17 thin: missed 6% (1) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=408: withheld (private reports) | n=101: withheld (private reports) | n=74: withheld (private reports) | n=87: withheld (private reports) | n=66: withheld (private reports) | n=91: withheld (private reports) | n=90: withheld (private reports) | forecast high |
| 1–3 | n=109: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=30: withheld (private reports) | n=21: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=83: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=72: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=28: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=100: hit 69% (69), bust 13% (13); reported 6"+ n=105: missed 11% (12) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 45% (5), bust 18% (2); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 | said 6"+ n=16 thin: hit 44% (7), bust 19% (3); reported 6"+ n=14 thin: missed 21% (3) |
| 2021-22 | said 6"+ n=19 thin: hit 68% (13), bust 21% (4); reported 6"+ n=17 thin: missed 12% (2) |
| 2022-23 | said 6"+ n=23: hit 74% (17), bust 9% (2); reported 6"+ n=32: missed 16% (5) |
| 2023-24 | said 6"+ n=22: hit 86% (19), bust 5% (1); reported 6"+ n=25: missed 4% (1) |
| 2024-25 | said 6"+ n=20: hit 65% (13), bust 15% (3); reported 6"+ n=17 thin: missed 6% (1) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Aspen Snowmass

No 5 am report time in `pipeline/obs.json` (not stated, or stated at another hour): the 5 am clock is assumed, a description only.

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=462: withheld (private reports) | n=111: withheld (private reports) | n=87: withheld (private reports) | n=95: withheld (private reports) | n=80: withheld (private reports) | n=91: withheld (private reports) | n=109: withheld (private reports) | forecast high |
| 1–3 | n=95: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=20: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=69: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=55: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=22: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=77: hit 61% (47), bust 5% (4); reported 6"+ n=81: missed 20% (16) |
| 2025-26 (held out) | said 6"+ n=11 thin: hit 82% (9), bust 0% (0); reported 6"+ n=16 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=7 thin: hit 100% (7), bust 0% (0); reported 6"+ n=13 thin: missed 15% (2) |
| 2021-22 | said 6"+ n=21: hit 86% (18), bust 0% (0); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=21: hit 48% (10), bust 5% (1); reported 6"+ n=16 thin: missed 6% (1) |
| 2023-24 | said 6"+ n=16 thin: hit 38% (6), bust 12% (2); reported 6"+ n=18 thin: missed 44% (8) |
| 2024-25 | said 6"+ n=12 thin: hit 50% (6), bust 8% (1); reported 6"+ n=14 thin: missed 29% (4) |

The rule's cell is the nearest cell here.

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=455: withheld (private reports) | n=107: withheld (private reports) | n=85: withheld (private reports) | n=95: withheld (private reports) | n=81: withheld (private reports) | n=90: withheld (private reports) | n=104: withheld (private reports) | forecast high |
| 1–3 | n=82: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=84: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=57: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=24: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=81: hit 56% (45), bust 11% (9); reported 6"+ n=81: missed 15% (12) |
| 2025-26 (held out) | said 6"+ n=13 thin: hit 85% (11), bust 0% (0); reported 6"+ n=16 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=9 thin: hit 78% (7), bust 11% (1); reported 6"+ n=13 thin: missed 15% (2) |
| 2021-22 | said 6"+ n=18 thin: hit 83% (15), bust 6% (1); reported 6"+ n=20: missed 10% (2) |
| 2022-23 | said 6"+ n=30: hit 37% (11), bust 13% (4); reported 6"+ n=16 thin: missed 6% (1) |
| 2023-24 | said 6"+ n=16 thin: hit 44% (7), bust 12% (2); reported 6"+ n=18 thin: missed 28% (5) |
| 2024-25 | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=14 thin: missed 14% (2) |

The rule's cell is the nearest cell here.

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=451: withheld (private reports) | n=106: withheld (private reports) | n=82: withheld (private reports) | n=96: withheld (private reports) | n=80: withheld (private reports) | n=87: withheld (private reports) | n=106: withheld (private reports) | forecast high |
| 1–3 | n=85: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=82: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=58: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=26: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=84: hit 57% (48), bust 11% (9); reported 6"+ n=81: missed 20% (16) |
| 2025-26 (held out) | said 6"+ n=15 thin: hit 80% (12), bust 13% (2); reported 6"+ n=16 thin: missed 6% (1) |
| 2020-21 | said 6"+ n=9 thin: hit 56% (5), bust 22% (2); reported 6"+ n=13 thin: missed 31% (4) |
| 2021-22 | said 6"+ n=20: hit 80% (16), bust 0% (0); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=28: hit 43% (12), bust 14% (4); reported 6"+ n=16 thin: missed 6% (1) |
| 2023-24 | said 6"+ n=16 thin: hit 44% (7), bust 12% (2); reported 6"+ n=18 thin: missed 39% (7) |
| 2024-25 | said 6"+ n=11 thin: hit 73% (8), bust 9% (1); reported 6"+ n=14 thin: missed 21% (3) |

The rule's cell is the nearest cell here.

## Winter Park

No 5 am report time in `pipeline/obs.json` (not stated, or stated at another hour): the 5 am clock is assumed, a description only.

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=496: withheld (private reports) | n=124: withheld (private reports) | n=95: withheld (private reports) | n=103: withheld (private reports) | n=88: withheld (private reports) | n=102: withheld (private reports) | n=108: withheld (private reports) | forecast high |
| 1–3 | n=122: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=34: withheld (private reports) | n=25: withheld (private reports) | n=23: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=75: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=36: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=6 **thin**: withheld (private reports) | none | n=1 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=42: hit 67% (28), bust 10% (4); reported 6"+ n=86: missed 31% (27) |
| 2025-26 (held out) | said 6"+ n=7 thin: hit 86% (6), bust 14% (1); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 | said 6"+ n=4 thin: hit 75% (3), bust 25% (1); reported 6"+ n=12 thin: missed 42% (5) |
| 2021-22 | said 6"+ n=12 thin: hit 67% (8), bust 17% (2); reported 6"+ n=17 thin: missed 29% (5) |
| 2022-23 | said 6"+ n=5 thin: hit 60% (3), bust 0% (0); reported 6"+ n=19 thin: missed 26% (5) |
| 2023-24 | said 6"+ n=14 thin: hit 71% (10), bust 0% (0); reported 6"+ n=21: missed 19% (4) |
| 2024-25 | said 6"+ n=7 thin: hit 57% (4), bust 14% (1); reported 6"+ n=17 thin: missed 47% (8) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=529: withheld (private reports) | n=127: withheld (private reports) | n=99: withheld (private reports) | n=106: withheld (private reports) | n=96: withheld (private reports) | n=113: withheld (private reports) | n=115: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 1–3 | n=127: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=26: withheld (private reports) | n=36: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=23: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=51: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=28: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | none | none | none | none | none | none | none | no reading: no site-days before 2025-26 |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=28: hit 71% (20), bust 11% (3); reported 6"+ n=86: missed 49% (42) |
| 2025-26 (held out) | said 6"+ n=4 thin: hit 75% (3), bust 25% (1); reported 6"+ n=10 thin: missed 30% (3) |
| 2020-21 | said 6"+ n=2 thin: hit 50% (1), bust 50% (1); reported 6"+ n=12 thin: missed 58% (7) |
| 2021-22 | said 6"+ n=9 thin: hit 67% (6), bust 22% (2); reported 6"+ n=17 thin: missed 47% (8) |
| 2022-23 | said 6"+ n=1 thin: hit 0% (0), bust 0% (0); reported 6"+ n=19 thin: missed 53% (10) |
| 2023-24 | said 6"+ n=11 thin: hit 82% (9), bust 0% (0); reported 6"+ n=21: missed 29% (6) |
| 2024-25 | said 6"+ n=5 thin: hit 80% (4), bust 0% (0); reported 6"+ n=17 thin: missed 65% (11) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | no reading: mean forecast inside the observed 25th-75th | depends on the cell |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: forecast low before 2025-26, 2025-26 thin | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: mean forecast inside the observed 25th-75th | no reading: no site-days before 2025-26 | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=475: withheld (private reports) | n=118: withheld (private reports) | n=88: withheld (private reports) | n=99: withheld (private reports) | n=84: withheld (private reports) | n=106: withheld (private reports) | n=98: withheld (private reports) | forecast high |
| 1–3 | n=125: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=20: withheld (private reports) | n=36: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=25: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=86: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=23: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=39: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=9 **thin**: withheld (private reports) | none | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=48: hit 65% (31), bust 10% (5); reported 6"+ n=86: missed 31% (27) |
| 2025-26 (held out) | said 6"+ n=7 thin: hit 71% (5), bust 29% (2); reported 6"+ n=10 thin: missed 10% (1) |
| 2020-21 | said 6"+ n=5 thin: hit 80% (4), bust 20% (1); reported 6"+ n=12 thin: missed 42% (5) |
| 2021-22 | said 6"+ n=10 thin: hit 60% (6), bust 10% (1); reported 6"+ n=17 thin: missed 29% (5) |
| 2022-23 | said 6"+ n=7 thin: hit 57% (4), bust 0% (0); reported 6"+ n=19 thin: missed 42% (8) |
| 2023-24 | said 6"+ n=18 thin: hit 72% (13), bust 11% (2); reported 6"+ n=21: missed 24% (5) |
| 2024-25 | said 6"+ n=8 thin: hit 50% (4), bust 12% (1); reported 6"+ n=17 thin: missed 24% (4) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=513: withheld (private reports) | n=126: withheld (private reports) | n=97: withheld (private reports) | n=103: withheld (private reports) | n=94: withheld (private reports) | n=111: withheld (private reports) | n=108: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 1–3 | n=129: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=23: withheld (private reports) | n=39: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=25: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=61: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=28: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=3 **thin**: withheld (private reports) | none | none | none | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=31: hit 71% (22), bust 6% (2); reported 6"+ n=86: missed 43% (37) |
| 2025-26 (held out) | said 6"+ n=4 thin: hit 75% (3), bust 25% (1); reported 6"+ n=10 thin: missed 20% (2) |
| 2020-21 | said 6"+ n=2 thin: hit 50% (1), bust 50% (1); reported 6"+ n=12 thin: missed 50% (6) |
| 2021-22 | said 6"+ n=8 thin: hit 62% (5), bust 0% (0); reported 6"+ n=17 thin: missed 41% (7) |
| 2022-23 | said 6"+ n=3 thin: hit 100% (3), bust 0% (0); reported 6"+ n=19 thin: missed 58% (11) |
| 2023-24 | said 6"+ n=12 thin: hit 83% (10), bust 0% (0); reported 6"+ n=21: missed 29% (6) |
| 2024-25 | said 6"+ n=6 thin: hit 50% (3), bust 17% (1); reported 6"+ n=17 thin: missed 41% (7) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | no reading: mean forecast inside the observed 25th-75th | depends on the cell |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=467: withheld (private reports) | n=116: withheld (private reports) | n=85: withheld (private reports) | n=96: withheld (private reports) | n=84: withheld (private reports) | n=103: withheld (private reports) | n=99: withheld (private reports) | forecast high |
| 1–3 | n=140: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=30: withheld (private reports) | n=32: withheld (private reports) | n=34: withheld (private reports) | n=21: withheld (private reports) | n=23: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=79: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=27: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=39: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=9 **thin**: withheld (private reports) | none | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | none | n=4 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=48: hit 62% (30), bust 10% (5); reported 6"+ n=86: missed 35% (30) |
| 2025-26 (held out) | said 6"+ n=5 thin: hit 40% (2), bust 40% (2); reported 6"+ n=10 thin: missed 20% (2) |
| 2020-21 | said 6"+ n=7 thin: hit 57% (4), bust 14% (1); reported 6"+ n=12 thin: missed 50% (6) |
| 2021-22 | said 6"+ n=12 thin: hit 58% (7), bust 17% (2); reported 6"+ n=17 thin: missed 35% (6) |
| 2022-23 | said 6"+ n=5 thin: hit 60% (3), bust 0% (0); reported 6"+ n=19 thin: missed 42% (8) |
| 2023-24 | said 6"+ n=12 thin: hit 58% (7), bust 8% (1); reported 6"+ n=21: missed 24% (5) |
| 2024-25 | said 6"+ n=12 thin: hit 75% (9), bust 8% (1); reported 6"+ n=17 thin: missed 29% (5) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=510: withheld (private reports) | n=124: withheld (private reports) | n=99: withheld (private reports) | n=104: withheld (private reports) | n=91: withheld (private reports) | n=107: withheld (private reports) | n=109: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 1–3 | n=125: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=27: withheld (private reports) | n=35: withheld (private reports) | n=26: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=68: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=24: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=7 **thin**: withheld (private reports) | none | n=1 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=31: hit 58% (18), bust 13% (4); reported 6"+ n=86: missed 48% (41) |
| 2025-26 (held out) | said 6"+ n=1 thin: hit 100% (1), bust 0% (0); reported 6"+ n=10 thin: missed 40% (4) |
| 2020-21 | said 6"+ n=5 thin: hit 40% (2), bust 20% (1); reported 6"+ n=12 thin: missed 58% (7) |
| 2021-22 | said 6"+ n=9 thin: hit 67% (6), bust 22% (2); reported 6"+ n=17 thin: missed 41% (7) |
| 2022-23 | said 6"+ n=1 thin: hit 0% (0), bust 0% (0); reported 6"+ n=19 thin: missed 53% (10) |
| 2023-24 | said 6"+ n=10 thin: hit 60% (6), bust 0% (0); reported 6"+ n=21: missed 52% (11) |
| 2024-25 | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=17 thin: missed 35% (6) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | no reading: mean forecast inside the observed 25th-75th | depends on the cell |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Arapahoe Basin

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=424: withheld (private reports) | n=115: withheld (private reports) | n=84: withheld (private reports) | n=96: withheld (private reports) | n=74: withheld (private reports) | n=76: withheld (private reports) | n=94: withheld (private reports) | forecast high |
| 1–3 | n=111: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=27: withheld (private reports) | n=22: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=28: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=86: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=26: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| 6–12 | n=34: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=12 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=46: hit 39% (18), bust 13% (6); reported 6"+ n=35: missed 14% (5) |
| 2025-26 (held out) | said 6"+ n=9 thin: hit 56% (5), bust 33% (3); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=9 thin: hit 44% (4), bust 22% (2); reported 6"+ n=7 thin: missed 29% (2) |
| 2021-22 | said 6"+ n=8 thin: hit 38% (3), bust 38% (3); reported 6"+ n=5 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=8 thin: hit 25% (2), bust 0% (0); reported 6"+ n=5 thin: missed 20% (1) |
| 2023-24 | said 6"+ n=12 thin: hit 42% (5), bust 0% (0); reported 6"+ n=7 thin: missed 0% (0) |
| 2024-25 | said 6"+ n=9 thin: hit 44% (4), bust 11% (1); reported 6"+ n=11 thin: missed 18% (2) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=444: withheld (private reports) | n=118: withheld (private reports) | n=88: withheld (private reports) | n=102: withheld (private reports) | n=77: withheld (private reports) | n=79: withheld (private reports) | n=98: withheld (private reports) | forecast high |
| 1–3 | n=116: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=26: withheld (private reports) | n=26: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=25: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=74: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=28: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=5 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | n=1 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=33: hit 48% (16), bust 12% (4); reported 6"+ n=35: missed 20% (7) |
| 2025-26 (held out) | said 6"+ n=4 thin: hit 75% (3), bust 0% (0); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=5 thin: hit 60% (3), bust 0% (0); reported 6"+ n=7 thin: missed 43% (3) |
| 2021-22 | said 6"+ n=7 thin: hit 43% (3), bust 43% (3); reported 6"+ n=5 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=6 thin: hit 33% (2), bust 0% (0); reported 6"+ n=5 thin: missed 20% (1) |
| 2023-24 | said 6"+ n=9 thin: hit 44% (4), bust 0% (0); reported 6"+ n=7 thin: missed 0% (0) |
| 2024-25 | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=11 thin: missed 27% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=407: withheld (private reports) | n=105: withheld (private reports) | n=78: withheld (private reports) | n=94: withheld (private reports) | n=70: withheld (private reports) | n=72: withheld (private reports) | n=93: withheld (private reports) | forecast high |
| 1–3 | n=121: withheld (private reports) | n=21: withheld (private reports) | n=27: withheld (private reports) | n=22: withheld (private reports) | n=29: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=24: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=92: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=25: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| 6–12 | n=37: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=9 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=46: hit 41% (19), bust 15% (7); reported 6"+ n=35: missed 23% (8) |
| 2025-26 (held out) | said 6"+ n=13 thin: hit 38% (5), bust 46% (6); reported 6"+ n=7 thin: missed 0% (0) |
| 2020-21 | said 6"+ n=7 thin: hit 57% (4), bust 14% (1); reported 6"+ n=7 thin: missed 29% (2) |
| 2021-22 | said 6"+ n=8 thin: hit 50% (4), bust 12% (1); reported 6"+ n=5 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=6 thin: hit 33% (2), bust 33% (2); reported 6"+ n=5 thin: missed 20% (1) |
| 2023-24 | said 6"+ n=13 thin: hit 31% (4), bust 8% (1); reported 6"+ n=7 thin: missed 14% (1) |
| 2024-25 | said 6"+ n=12 thin: hit 42% (5), bust 17% (2); reported 6"+ n=11 thin: missed 36% (4) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=425: withheld (private reports) | n=111: withheld (private reports) | n=80: withheld (private reports) | n=97: withheld (private reports) | n=75: withheld (private reports) | n=77: withheld (private reports) | n=96: withheld (private reports) | forecast high |
| 1–3 | n=128: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=32: withheld (private reports) | n=23: withheld (private reports) | n=30: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=24: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=79: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=23: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=27: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=7 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=34: hit 47% (16), bust 12% (4); reported 6"+ n=35: missed 26% (9) |
| 2025-26 (held out) | said 6"+ n=4 thin: hit 25% (1), bust 50% (2); reported 6"+ n=7 thin: missed 14% (1) |
| 2020-21 | said 6"+ n=7 thin: hit 57% (4), bust 14% (1); reported 6"+ n=7 thin: missed 43% (3) |
| 2021-22 | said 6"+ n=6 thin: hit 67% (4), bust 17% (1); reported 6"+ n=5 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=2 thin: hit 50% (1), bust 0% (0); reported 6"+ n=5 thin: missed 20% (1) |
| 2023-24 | said 6"+ n=11 thin: hit 36% (4), bust 9% (1); reported 6"+ n=7 thin: missed 14% (1) |
| 2024-25 | said 6"+ n=8 thin: hit 38% (3), bust 12% (1); reported 6"+ n=11 thin: missed 36% (4) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=398: withheld (private reports) | n=107: withheld (private reports) | n=77: withheld (private reports) | n=89: withheld (private reports) | n=72: withheld (private reports) | n=73: withheld (private reports) | n=87: withheld (private reports) | forecast high |
| 1–3 | n=134: withheld (private reports) | n=23: withheld (private reports) | n=25: withheld (private reports) | n=29: withheld (private reports) | n=28: withheld (private reports) | n=23: withheld (private reports) | n=29: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=85: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=21: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=24: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| 6–12 | n=38: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=11 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=49: hit 35% (17), bust 20% (10); reported 6"+ n=35: missed 20% (7) |
| 2025-26 (held out) | said 6"+ n=7 thin: hit 43% (3), bust 43% (3); reported 6"+ n=7 thin: missed 29% (2) |
| 2020-21 | said 6"+ n=11 thin: hit 36% (4), bust 45% (5); reported 6"+ n=7 thin: missed 43% (3) |
| 2021-22 | said 6"+ n=8 thin: hit 50% (4), bust 12% (1); reported 6"+ n=5 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=9 thin: hit 22% (2), bust 22% (2); reported 6"+ n=5 thin: missed 20% (1) |
| 2023-24 | said 6"+ n=13 thin: hit 23% (3), bust 8% (1); reported 6"+ n=7 thin: missed 0% (0) |
| 2024-25 | said 6"+ n=8 thin: hit 50% (4), bust 12% (1); reported 6"+ n=11 thin: missed 27% (3) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=421: withheld (private reports) | n=112: withheld (private reports) | n=81: withheld (private reports) | n=94: withheld (private reports) | n=77: withheld (private reports) | n=77: withheld (private reports) | n=92: withheld (private reports) | forecast high |
| 1–3 | n=128: withheld (private reports) | n=23: withheld (private reports) | n=26: withheld (private reports) | n=28: withheld (private reports) | n=26: withheld (private reports) | n=20: withheld (private reports) | n=28: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=78: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=22: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| 6–12 | n=34: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=5 **thin**: withheld (private reports) | none | n=1 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=39: hit 41% (16), bust 15% (6); reported 6"+ n=35: missed 23% (8) |
| 2025-26 (held out) | said 6"+ n=3 thin: hit 33% (1), bust 33% (1); reported 6"+ n=7 thin: missed 43% (3) |
| 2020-21 | said 6"+ n=8 thin: hit 50% (4), bust 38% (3); reported 6"+ n=7 thin: missed 43% (3) |
| 2021-22 | said 6"+ n=7 thin: hit 43% (3), bust 14% (1); reported 6"+ n=5 thin: missed 0% (0) |
| 2022-23 | said 6"+ n=6 thin: hit 33% (2), bust 17% (1); reported 6"+ n=5 thin: missed 20% (1) |
| 2023-24 | said 6"+ n=12 thin: hit 25% (3), bust 8% (1); reported 6"+ n=7 thin: missed 14% (1) |
| 2024-25 | said 6"+ n=6 thin: hit 67% (4), bust 0% (0); reported 6"+ n=11 thin: missed 27% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Copper Mountain

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=453: withheld (private reports) | n=118: withheld (private reports) | n=76: withheld (private reports) | n=90: withheld (private reports) | n=86: withheld (private reports) | n=100: withheld (private reports) | n=101: withheld (private reports) | forecast high |
| 1–3 | n=114: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=21: withheld (private reports) | n=24: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=27: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=74: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=46: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=6 **thin**: withheld (private reports) | none | none | n=2 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=52: hit 40% (21), bust 13% (7); reported 6"+ n=48: missed 23% (11) |
| 2025-26 (held out) | said 6"+ n=7 thin: hit 57% (4), bust 0% (0); reported 6"+ n=8 thin: missed 12% (1) |
| 2020-21 | said 6"+ n=3 thin: hit 33% (1), bust 33% (1); reported 6"+ n=4 thin: missed 50% (2) |
| 2021-22 | said 6"+ n=12 thin: hit 17% (2), bust 0% (0); reported 6"+ n=5 thin: missed 40% (2) |
| 2022-23 | said 6"+ n=9 thin: hit 44% (4), bust 11% (1); reported 6"+ n=9 thin: missed 11% (1) |
| 2023-24 | said 6"+ n=17 thin: hit 47% (8), bust 24% (4); reported 6"+ n=12 thin: missed 0% (0) |
| 2024-25 | said 6"+ n=11 thin: hit 55% (6), bust 9% (1); reported 6"+ n=18 thin: missed 33% (6) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=467: withheld (private reports) | n=120: withheld (private reports) | n=76: withheld (private reports) | n=92: withheld (private reports) | n=91: withheld (private reports) | n=104: withheld (private reports) | n=104: withheld (private reports) | forecast high |
| 1–3 | n=113: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=21: withheld (private reports) | n=23: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=26: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=73: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=35: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=5 **thin**: withheld (private reports) | none | none | n=2 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=40: hit 48% (19), bust 10% (4); reported 6"+ n=48: missed 29% (14) |
| 2025-26 (held out) | said 6"+ n=3 thin: hit 67% (2), bust 0% (0); reported 6"+ n=8 thin: missed 12% (1) |
| 2020-21 | said 6"+ n=3 thin: hit 33% (1), bust 33% (1); reported 6"+ n=4 thin: missed 50% (2) |
| 2021-22 | said 6"+ n=8 thin: hit 25% (2), bust 0% (0); reported 6"+ n=5 thin: missed 40% (2) |
| 2022-23 | said 6"+ n=6 thin: hit 50% (3), bust 0% (0); reported 6"+ n=9 thin: missed 22% (2) |
| 2023-24 | said 6"+ n=13 thin: hit 54% (7), bust 15% (2); reported 6"+ n=12 thin: missed 17% (2) |
| 2024-25 | said 6"+ n=10 thin: hit 60% (6), bust 10% (1); reported 6"+ n=18 thin: missed 33% (6) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=437: withheld (private reports) | n=111: withheld (private reports) | n=69: withheld (private reports) | n=88: withheld (private reports) | n=81: withheld (private reports) | n=99: withheld (private reports) | n=100: withheld (private reports) | forecast high |
| 1–3 | n=120: withheld (private reports) | n=22: withheld (private reports) | n=26: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=21: withheld (private reports) | n=26: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=81: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| 6–12 | n=49: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=5 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | n=1 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=54: hit 43% (23), bust 9% (5); reported 6"+ n=48: missed 21% (10) |
| 2025-26 (held out) | said 6"+ n=9 thin: hit 56% (5), bust 11% (1); reported 6"+ n=8 thin: missed 25% (2) |
| 2020-21 | said 6"+ n=3 thin: hit 33% (1), bust 33% (1); reported 6"+ n=4 thin: missed 0% (0) |
| 2021-22 | said 6"+ n=12 thin: hit 25% (3), bust 0% (0); reported 6"+ n=5 thin: missed 40% (2) |
| 2022-23 | said 6"+ n=13 thin: hit 38% (5), bust 23% (3); reported 6"+ n=9 thin: missed 11% (1) |
| 2023-24 | said 6"+ n=16 thin: hit 50% (8), bust 6% (1); reported 6"+ n=12 thin: missed 0% (0) |
| 2024-25 | said 6"+ n=10 thin: hit 60% (6), bust 0% (0); reported 6"+ n=18 thin: missed 39% (7) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=443: withheld (private reports) | n=112: withheld (private reports) | n=72: withheld (private reports) | n=89: withheld (private reports) | n=83: withheld (private reports) | n=100: withheld (private reports) | n=99: withheld (private reports) | forecast high |
| 1–3 | n=127: withheld (private reports) | n=22: withheld (private reports) | n=25: withheld (private reports) | n=21: withheld (private reports) | n=29: withheld (private reports) | n=23: withheld (private reports) | n=29: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=78: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=40: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=4 **thin**: withheld (private reports) | none | none | n=1 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=44: hit 50% (22), bust 7% (3); reported 6"+ n=48: missed 23% (11) |
| 2025-26 (held out) | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=8 thin: missed 25% (2) |
| 2020-21 | said 6"+ n=3 thin: hit 33% (1), bust 33% (1); reported 6"+ n=4 thin: missed 25% (1) |
| 2021-22 | said 6"+ n=10 thin: hit 30% (3), bust 0% (0); reported 6"+ n=5 thin: missed 40% (2) |
| 2022-23 | said 6"+ n=9 thin: hit 44% (4), bust 22% (2); reported 6"+ n=9 thin: missed 11% (1) |
| 2023-24 | said 6"+ n=14 thin: hit 57% (8), bust 0% (0); reported 6"+ n=12 thin: missed 0% (0) |
| 2024-25 | said 6"+ n=8 thin: hit 75% (6), bust 0% (0); reported 6"+ n=18 thin: missed 39% (7) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=428: withheld (private reports) | n=112: withheld (private reports) | n=64: withheld (private reports) | n=87: withheld (private reports) | n=84: withheld (private reports) | n=97: withheld (private reports) | n=96: withheld (private reports) | forecast high |
| 1–3 | n=124: withheld (private reports) | n=21: withheld (private reports) | n=32: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=23: withheld (private reports) | n=27: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=86: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=25: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=47: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=7 **thin**: withheld (private reports) | none | none | n=3 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=54: hit 37% (20), bust 19% (10); reported 6"+ n=48: missed 25% (12) |
| 2025-26 (held out) | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=8 thin: missed 12% (1) |
| 2020-21 | said 6"+ n=6 thin: hit 33% (2), bust 17% (1); reported 6"+ n=4 thin: missed 50% (2) |
| 2021-22 | said 6"+ n=11 thin: hit 27% (3), bust 18% (2); reported 6"+ n=5 thin: missed 40% (2) |
| 2022-23 | said 6"+ n=10 thin: hit 40% (4), bust 20% (2); reported 6"+ n=9 thin: missed 0% (0) |
| 2023-24 | said 6"+ n=17 thin: hit 29% (5), bust 29% (5); reported 6"+ n=12 thin: missed 8% (1) |
| 2024-25 | said 6"+ n=10 thin: hit 60% (6), bust 0% (0); reported 6"+ n=18 thin: missed 39% (7) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=438: withheld (private reports) | n=113: withheld (private reports) | n=68: withheld (private reports) | n=87: withheld (private reports) | n=85: withheld (private reports) | n=99: withheld (private reports) | n=99: withheld (private reports) | forecast high |
| 1–3 | n=128: withheld (private reports) | n=21: withheld (private reports) | n=28: withheld (private reports) | n=21: withheld (private reports) | n=27: withheld (private reports) | n=25: withheld (private reports) | n=27: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=82: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=38: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=6 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | none | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=44: hit 41% (18), bust 16% (7); reported 6"+ n=48: missed 27% (13) |
| 2025-26 (held out) | said 6"+ n=8 thin: hit 62% (5), bust 12% (1); reported 6"+ n=8 thin: missed 12% (1) |
| 2020-21 | said 6"+ n=5 thin: hit 40% (2), bust 20% (1); reported 6"+ n=4 thin: missed 25% (1) |
| 2021-22 | said 6"+ n=9 thin: hit 33% (3), bust 11% (1); reported 6"+ n=5 thin: missed 40% (2) |
| 2022-23 | said 6"+ n=7 thin: hit 43% (3), bust 14% (1); reported 6"+ n=9 thin: missed 0% (0) |
| 2023-24 | said 6"+ n=16 thin: hit 31% (5), bust 25% (4); reported 6"+ n=12 thin: missed 8% (1) |
| 2024-25 | said 6"+ n=7 thin: hit 71% (5), bust 0% (0); reported 6"+ n=18 thin: missed 50% (9) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Aspen Highlands

No 5 am report time in `pipeline/obs.json` (not stated, or stated at another hour): the 5 am clock is assumed, a description only.

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=413: withheld (private reports) | n=104: withheld (private reports) | n=71: withheld (private reports) | n=86: withheld (private reports) | n=79: withheld (private reports) | n=87: withheld (private reports) | n=90: withheld (private reports) | forecast high |
| 1–3 | n=87: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=72: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=48: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=13 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | n=6 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=61: hit 74% (45), bust 10% (6); reported 6"+ n=82: missed 20% (16) |
| 2025-26 (held out) | said 6"+ n=7 thin: hit 57% (4), bust 0% (0); reported 6"+ n=7 thin: missed 14% (1) |
| 2020-21 | said 6"+ n=6 thin: hit 33% (2), bust 33% (2); reported 6"+ n=6 thin: missed 17% (1) |
| 2021-22 | said 6"+ n=14 thin: hit 86% (12), bust 7% (1); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=15 thin: hit 87% (13), bust 0% (0); reported 6"+ n=20: missed 15% (3) |
| 2023-24 | said 6"+ n=16 thin: hit 69% (11), bust 6% (1); reported 6"+ n=20: missed 30% (6) |
| 2024-25 | said 6"+ n=10 thin: hit 70% (7), bust 20% (2); reported 6"+ n=16 thin: missed 31% (5) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=436: withheld (private reports) | n=105: withheld (private reports) | n=73: withheld (private reports) | n=93: withheld (private reports) | n=84: withheld (private reports) | n=90: withheld (private reports) | n=96: withheld (private reports) | forecast high |
| 1–3 | n=91: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=61: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=40: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=5 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=45: hit 71% (32), bust 11% (5); reported 6"+ n=82: missed 27% (22) |
| 2025-26 (held out) | said 6"+ n=5 thin: hit 80% (4), bust 0% (0); reported 6"+ n=7 thin: missed 14% (1) |
| 2020-21 | said 6"+ n=4 thin: hit 50% (2), bust 0% (0); reported 6"+ n=6 thin: missed 50% (3) |
| 2021-22 | said 6"+ n=12 thin: hit 75% (9), bust 17% (2); reported 6"+ n=20: missed 10% (2) |
| 2022-23 | said 6"+ n=11 thin: hit 82% (9), bust 0% (0); reported 6"+ n=20: missed 15% (3) |
| 2023-24 | said 6"+ n=10 thin: hit 70% (7), bust 10% (1); reported 6"+ n=20: missed 35% (7) |
| 2024-25 | said 6"+ n=8 thin: hit 62% (5), bust 25% (2); reported 6"+ n=16 thin: missed 44% (7) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=400: withheld (private reports) | n=99: withheld (private reports) | n=65: withheld (private reports) | n=89: withheld (private reports) | n=76: withheld (private reports) | n=84: withheld (private reports) | n=86: withheld (private reports) | forecast high |
| 1–3 | n=88: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=79: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=48: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=18 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | n=8 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=66: hit 67% (44), bust 15% (10); reported 6"+ n=82: missed 18% (15) |
| 2025-26 (held out) | said 6"+ n=9 thin: hit 56% (5), bust 11% (1); reported 6"+ n=7 thin: missed 29% (2) |
| 2020-21 | said 6"+ n=4 thin: hit 50% (2), bust 0% (0); reported 6"+ n=6 thin: missed 33% (2) |
| 2021-22 | said 6"+ n=16 thin: hit 81% (13), bust 12% (2); reported 6"+ n=20: missed 10% (2) |
| 2022-23 | said 6"+ n=20: hit 65% (13), bust 20% (4); reported 6"+ n=20: missed 10% (2) |
| 2023-24 | said 6"+ n=18 thin: hit 56% (10), bust 17% (3); reported 6"+ n=20: missed 20% (4) |
| 2024-25 | said 6"+ n=8 thin: hit 75% (6), bust 12% (1); reported 6"+ n=16 thin: missed 31% (5) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=417: withheld (private reports) | n=101: withheld (private reports) | n=71: withheld (private reports) | n=90: withheld (private reports) | n=79: withheld (private reports) | n=87: withheld (private reports) | n=90: withheld (private reports) | forecast high |
| 1–3 | n=98: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=71: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=40: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=7 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | n=5 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=47: hit 68% (32), bust 17% (8); reported 6"+ n=82: missed 26% (21) |
| 2025-26 (held out) | said 6"+ n=7 thin: hit 71% (5), bust 0% (0); reported 6"+ n=7 thin: missed 29% (2) |
| 2020-21 | said 6"+ n=3 thin: hit 67% (2), bust 0% (0); reported 6"+ n=6 thin: missed 17% (1) |
| 2021-22 | said 6"+ n=14 thin: hit 86% (12), bust 14% (2); reported 6"+ n=20: missed 20% (4) |
| 2022-23 | said 6"+ n=14 thin: hit 64% (9), bust 21% (3); reported 6"+ n=20: missed 15% (3) |
| 2023-24 | said 6"+ n=11 thin: hit 45% (5), bust 27% (3); reported 6"+ n=20: missed 30% (6) |
| 2024-25 | said 6"+ n=5 thin: hit 80% (4), bust 0% (0); reported 6"+ n=16 thin: missed 44% (7) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=395: withheld (private reports) | n=97: withheld (private reports) | n=67: withheld (private reports) | n=87: withheld (private reports) | n=71: withheld (private reports) | n=81: withheld (private reports) | n=89: withheld (private reports) | forecast high |
| 1–3 | n=98: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=68: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=60: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=12 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | none | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=72: hit 65% (47), bust 17% (12); reported 6"+ n=82: missed 26% (21) |
| 2025-26 (held out) | said 6"+ n=9 thin: hit 56% (5), bust 11% (1); reported 6"+ n=7 thin: missed 14% (1) |
| 2020-21 | said 6"+ n=6 thin: hit 50% (3), bust 17% (1); reported 6"+ n=6 thin: missed 50% (3) |
| 2021-22 | said 6"+ n=18 thin: hit 89% (16), bust 11% (2); reported 6"+ n=20: missed 15% (3) |
| 2022-23 | said 6"+ n=21: hit 57% (12), bust 24% (5); reported 6"+ n=20: missed 15% (3) |
| 2023-24 | said 6"+ n=16 thin: hit 56% (9), bust 12% (2); reported 6"+ n=20: missed 35% (7) |
| 2024-25 | said 6"+ n=11 thin: hit 64% (7), bust 18% (2); reported 6"+ n=16 thin: missed 31% (5) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=415: withheld (private reports) | n=100: withheld (private reports) | n=70: withheld (private reports) | n=90: withheld (private reports) | n=77: withheld (private reports) | n=84: withheld (private reports) | n=94: withheld (private reports) | forecast high |
| 1–3 | n=97: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=24: withheld (private reports) | n=22: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=73: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=27: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=39: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=9 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | none | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=48: hit 71% (34), bust 15% (7); reported 6"+ n=82: missed 28% (23) |
| 2025-26 (held out) | said 6"+ n=6 thin: hit 67% (4), bust 0% (0); reported 6"+ n=7 thin: missed 14% (1) |
| 2020-21 | said 6"+ n=5 thin: hit 60% (3), bust 0% (0); reported 6"+ n=6 thin: missed 50% (3) |
| 2021-22 | said 6"+ n=15 thin: hit 87% (13), bust 13% (2); reported 6"+ n=20: missed 15% (3) |
| 2022-23 | said 6"+ n=14 thin: hit 64% (9), bust 21% (3); reported 6"+ n=20: missed 15% (3) |
| 2023-24 | said 6"+ n=9 thin: hit 44% (4), bust 22% (2); reported 6"+ n=20: missed 40% (8) |
| 2024-25 | said 6"+ n=5 thin: hit 100% (5), bust 0% (0); reported 6"+ n=16 thin: missed 38% (6) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Pool: Jackson (Jackson Hole)

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=400: withheld (private reports) | n=89: withheld (private reports) | n=78: withheld (private reports) | n=91: withheld (private reports) | n=66: withheld (private reports) | n=84: withheld (private reports) | n=81: withheld (private reports) | forecast high |
| 1–3 | n=95: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=24: withheld (private reports) | n=20: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=85: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=25: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=71: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=31: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=2 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=102: hit 85% (87), bust 6% (6); reported 6"+ n=153: missed 17% (26) |
| 2025-26 (held out) | said 6"+ n=21: hit 76% (16), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=14 thin: hit 86% (12), bust 0% (0); reported 6"+ n=33: missed 24% (8) |
| 2021-22 | said 6"+ n=17 thin: hit 100% (17), bust 0% (0); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=24: hit 79% (19), bust 8% (2); reported 6"+ n=42: missed 21% (9) |
| 2023-24 | said 6"+ n=19 thin: hit 84% (16), bust 0% (0); reported 6"+ n=25: missed 20% (5) |
| 2024-25 | said 6"+ n=28: hit 82% (23), bust 14% (4); reported 6"+ n=33: missed 12% (4) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=414: withheld (private reports) | n=92: withheld (private reports) | n=81: withheld (private reports) | n=94: withheld (private reports) | n=69: withheld (private reports) | n=86: withheld (private reports) | n=84: withheld (private reports) | forecast high |
| 1–3 | n=93: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=24: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: forecast low before 2025-26, 2025-26 thin |
| 3–6 | n=77: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=77: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=21: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=98: hit 91% (89), bust 4% (4); reported 6"+ n=153: missed 18% (28) |
| 2025-26 (held out) | said 6"+ n=17 thin: hit 82% (14), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=15 thin: hit 93% (14), bust 0% (0); reported 6"+ n=33: missed 24% (8) |
| 2021-22 | said 6"+ n=16 thin: hit 100% (16), bust 0% (0); reported 6"+ n=20: missed 5% (1) |
| 2022-23 | said 6"+ n=24: hit 83% (20), bust 8% (2); reported 6"+ n=42: missed 21% (9) |
| 2023-24 | said 6"+ n=18 thin: hit 94% (17), bust 0% (0); reported 6"+ n=25: missed 20% (5) |
| 2024-25 | said 6"+ n=25: hit 88% (22), bust 8% (2); reported 6"+ n=33: missed 15% (5) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: forecast low before 2025-26, 2025-26 thin | no reading: forecast low before 2025-26, 2025-26 thin | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=375: withheld (private reports) | n=85: withheld (private reports) | n=73: withheld (private reports) | n=84: withheld (private reports) | n=58: withheld (private reports) | n=82: withheld (private reports) | n=78: withheld (private reports) | forecast high |
| 1–3 | n=89: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=20: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=87: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=89: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=20: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=41: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=130: hit 78% (102), bust 6% (8); reported 6"+ n=153: missed 12% (18) |
| 2025-26 (held out) | said 6"+ n=26: hit 77% (20), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 84% (16), bust 5% (1); reported 6"+ n=33: missed 15% (5) |
| 2021-22 | said 6"+ n=17 thin: hit 82% (14), bust 6% (1); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=40: hit 80% (32), bust 0% (0); reported 6"+ n=42: missed 17% (7) |
| 2023-24 | said 6"+ n=23: hit 70% (16), bust 9% (2); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=31: hit 77% (24), bust 13% (4); reported 6"+ n=33: missed 6% (2) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=384: withheld (private reports) | n=87: withheld (private reports) | n=73: withheld (private reports) | n=87: withheld (private reports) | n=59: withheld (private reports) | n=85: withheld (private reports) | n=80: withheld (private reports) | forecast high |
| 1–3 | n=96: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=24: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=81: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=22: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=90: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=26: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=22: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=30: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=120: hit 82% (98), bust 3% (4); reported 6"+ n=153: missed 13% (20) |
| 2025-26 (held out) | said 6"+ n=23: hit 83% (19), bust 0% (0); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 84% (16), bust 0% (0); reported 6"+ n=33: missed 18% (6) |
| 2021-22 | said 6"+ n=18 thin: hit 83% (15), bust 6% (1); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=33: hit 82% (27), bust 0% (0); reported 6"+ n=42: missed 17% (7) |
| 2023-24 | said 6"+ n=21: hit 76% (16), bust 5% (1); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=29: hit 83% (24), bust 7% (2); reported 6"+ n=33: missed 9% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: mean forecast inside the observed 25th-75th | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=368: withheld (private reports) | n=82: withheld (private reports) | n=70: withheld (private reports) | n=86: withheld (private reports) | n=57: withheld (private reports) | n=79: withheld (private reports) | n=76: withheld (private reports) | forecast high |
| 1–3 | n=86: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=84: withheld (private reports) | n=21: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=103: withheld (private reports) | n=20: withheld (private reports) | n=11 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=30: withheld (private reports) | n=24: withheld (private reports) | n=19 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=40: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=143: hit 72% (103), bust 8% (12); reported 6"+ n=153: missed 12% (19) |
| 2025-26 (held out) | said 6"+ n=24: hit 71% (17), bust 8% (2); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 84% (16), bust 5% (1); reported 6"+ n=33: missed 18% (6) |
| 2021-22 | said 6"+ n=22: hit 68% (15), bust 9% (2); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=40: hit 75% (30), bust 8% (3); reported 6"+ n=42: missed 14% (6) |
| 2023-24 | said 6"+ n=31: hit 65% (20), bust 3% (1); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=31: hit 71% (22), bust 16% (5); reported 6"+ n=33: missed 9% (3) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=380: withheld (private reports) | n=82: withheld (private reports) | n=74: withheld (private reports) | n=86: withheld (private reports) | n=58: withheld (private reports) | n=85: withheld (private reports) | n=77: withheld (private reports) | forecast high |
| 1–3 | n=88: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=21: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=81: withheld (private reports) | n=23: withheld (private reports) | n=16 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=97: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=19 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| >= 12 | n=35: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=11 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=132: hit 77% (102), bust 8% (10); reported 6"+ n=153: missed 13% (20) |
| 2025-26 (held out) | said 6"+ n=20: hit 75% (15), bust 10% (2); reported 6"+ n=24: missed 4% (1) |
| 2020-21 | said 6"+ n=20: hit 85% (17), bust 5% (1); reported 6"+ n=33: missed 21% (7) |
| 2021-22 | said 6"+ n=21: hit 71% (15), bust 10% (2); reported 6"+ n=20: missed 0% (0) |
| 2022-23 | said 6"+ n=38: hit 79% (30), bust 5% (2); reported 6"+ n=42: missed 14% (6) |
| 2023-24 | said 6"+ n=25: hit 76% (19), bust 4% (1); reported 6"+ n=25: missed 16% (4) |
| 2024-25 | said 6"+ n=28: hit 75% (21), bust 14% (4); reported 6"+ n=33: missed 9% (3) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

## Pool: Colorado (Steamboat, Arapahoe Basin, Copper Mountain)

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=1316: withheld (private reports) | n=339: withheld (private reports) | n=240: withheld (private reports) | n=282: withheld (private reports) | n=235: withheld (private reports) | n=272: withheld (private reports) | n=287: withheld (private reports) | forecast high |
| 1–3 | n=311: withheld (private reports) | n=44: withheld (private reports) | n=67: withheld (private reports) | n=60: withheld (private reports) | n=66: withheld (private reports) | n=46: withheld (private reports) | n=72: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=230: withheld (private reports) | n=28: withheld (private reports) | n=32: withheld (private reports) | n=44: withheld (private reports) | n=69: withheld (private reports) | n=42: withheld (private reports) | n=43: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=160: withheld (private reports) | n=22: withheld (private reports) | n=24: withheld (private reports) | n=25: withheld (private reports) | n=38: withheld (private reports) | n=40: withheld (private reports) | n=33: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=44: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=204: hit 57% (116), bust 10% (21); reported 6"+ n=188: missed 13% (24) |
| 2025-26 (held out) | said 6"+ n=27 thin: hit 67% (18), bust 11% (3); reported 6"+ n=25 thin: missed 4% (1) |
| 2020-21 | said 6"+ n=28 thin: hit 50% (14), bust 14% (4); reported 6"+ n=25: missed 32% (8) |
| 2021-22 | said 6"+ n=33: hit 45% (15), bust 15% (5); reported 6"+ n=27: missed 7% (2) |
| 2022-23 | said 6"+ n=48: hit 60% (29), bust 8% (4); reported 6"+ n=46: missed 9% (4) |
| 2023-24 | said 6"+ n=53: hit 64% (34), bust 9% (5); reported 6"+ n=44: missed 2% (1) |
| 2024-25 | said 6"+ n=42: hit 57% (24), bust 7% (3); reported 6"+ n=46: missed 20% (9) |

### first24: 12z run of the day before the end, f00 to the end; 24 h in standard time, 23 h in daylight time (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=1366: withheld (private reports) | n=346: withheld (private reports) | n=246: withheld (private reports) | n=293: withheld (private reports) | n=246: withheld (private reports) | n=282: withheld (private reports) | n=299: withheld (private reports) | forecast high |
| 1–3 | n=308: withheld (private reports) | n=40: withheld (private reports) | n=74: withheld (private reports) | n=57: withheld (private reports) | n=69: withheld (private reports) | n=44: withheld (private reports) | n=64: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=221: withheld (private reports) | n=36: withheld (private reports) | n=28: withheld (private reports) | n=43: withheld (private reports) | n=62: withheld (private reports) | n=44: withheld (private reports) | n=44: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=135: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=20: withheld (private reports) | n=36: withheld (private reports) | n=33: withheld (private reports) | n=28: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=31: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=1 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=5 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=166: hit 63% (105), bust 8% (14); reported 6"+ n=188: missed 16% (30) |
| 2025-26 (held out) | said 6"+ n=16 thin: hit 75% (12), bust 0% (0); reported 6"+ n=25 thin: missed 4% (1) |
| 2020-21 | said 6"+ n=19 thin: hit 58% (11), bust 11% (2); reported 6"+ n=25: missed 36% (9) |
| 2021-22 | said 6"+ n=26 thin: hit 54% (14), bust 15% (4); reported 6"+ n=27: missed 7% (2) |
| 2022-23 | said 6"+ n=41: hit 63% (26), bust 7% (3); reported 6"+ n=46: missed 11% (5) |
| 2023-24 | said 6"+ n=43: hit 70% (30), bust 5% (2); reported 6"+ n=44: missed 7% (3) |
| 2024-25 | said 6"+ n=37: hit 65% (24), bust 8% (3); reported 6"+ n=46: missed 24% (11) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### short: 00z run, ending 32 to 36 h out (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=1258: withheld (private reports) | n=311: withheld (private reports) | n=224: withheld (private reports) | n=274: withheld (private reports) | n=218: withheld (private reports) | n=261: withheld (private reports) | n=281: withheld (private reports) | forecast high |
| 1–3 | n=326: withheld (private reports) | n=61: withheld (private reports) | n=70: withheld (private reports) | n=51: withheld (private reports) | n=78: withheld (private reports) | n=57: withheld (private reports) | n=70: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=259: withheld (private reports) | n=36: withheld (private reports) | n=46: withheld (private reports) | n=50: withheld (private reports) | n=73: withheld (private reports) | n=41: withheld (private reports) | n=49: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=166: withheld (private reports) | n=26: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=37: withheld (private reports) | n=35: withheld (private reports) | n=41: withheld (private reports) | n=35: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=49: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=14 **thin**: withheld (private reports) | n=13 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=215: hit 57% (122), bust 10% (22); reported 6"+ n=188: missed 13% (24) |
| 2025-26 (held out) | said 6"+ n=30 thin: hit 50% (15), bust 27% (8); reported 6"+ n=25 thin: missed 12% (3) |
| 2020-21 | said 6"+ n=24 thin: hit 54% (13), bust 12% (3); reported 6"+ n=25: missed 12% (3) |
| 2021-22 | said 6"+ n=44: hit 50% (22), bust 9% (4); reported 6"+ n=27: missed 7% (2) |
| 2022-23 | said 6"+ n=49: hit 61% (30), bust 14% (7); reported 6"+ n=46: missed 9% (4) |
| 2023-24 | said 6"+ n=54: hit 59% (32), bust 6% (3); reported 6"+ n=44: missed 5% (2) |
| 2024-25 | said 6"+ n=44: hit 57% (25), bust 11% (5); reported 6"+ n=46: missed 28% (13) |

### short: 00z run, ending 32 to 36 h out (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=1300: withheld (private reports) | n=321: withheld (private reports) | n=235: withheld (private reports) | n=280: withheld (private reports) | n=230: withheld (private reports) | n=268: withheld (private reports) | n=287: withheld (private reports) | forecast high |
| 1–3 | n=338: withheld (private reports) | n=60: withheld (private reports) | n=73: withheld (private reports) | n=55: withheld (private reports) | n=79: withheld (private reports) | n=58: withheld (private reports) | n=73: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=242: withheld (private reports) | n=39: withheld (private reports) | n=35: withheld (private reports) | n=49: withheld (private reports) | n=71: withheld (private reports) | n=40: withheld (private reports) | n=47: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=143: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=29: withheld (private reports) | n=29: withheld (private reports) | n=38: withheld (private reports) | n=29: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=35: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=9 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=178: hit 61% (108), bust 9% (16); reported 6"+ n=188: missed 14% (26) |
| 2025-26 (held out) | said 6"+ n=18 thin: hit 56% (10), bust 22% (4); reported 6"+ n=25 thin: missed 16% (4) |
| 2020-21 | said 6"+ n=21 thin: hit 52% (11), bust 14% (3); reported 6"+ n=25: missed 24% (6) |
| 2021-22 | said 6"+ n=35: hit 51% (18), bust 9% (3); reported 6"+ n=27: missed 7% (2) |
| 2022-23 | said 6"+ n=38: hit 66% (25), bust 11% (4); reported 6"+ n=46: missed 9% (4) |
| 2023-24 | said 6"+ n=47: hit 68% (32), bust 4% (2); reported 6"+ n=44: missed 2% (1) |
| 2024-25 | said 6"+ n=37: hit 59% (22), bust 11% (4); reported 6"+ n=46: missed 28% (13) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (rule's cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=1216: withheld (private reports) | n=314: withheld (private reports) | n=214: withheld (private reports) | n=263: withheld (private reports) | n=214: withheld (private reports) | n=260: withheld (private reports) | n=265: withheld (private reports) | forecast high |
| 1–3 | n=367: withheld (private reports) | n=61: withheld (private reports) | n=77: withheld (private reports) | n=63: withheld (private reports) | n=81: withheld (private reports) | n=67: withheld (private reports) | n=79: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=255: withheld (private reports) | n=33: withheld (private reports) | n=38: withheld (private reports) | n=50: withheld (private reports) | n=73: withheld (private reports) | n=34: withheld (private reports) | n=60: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=158: withheld (private reports) | n=27: withheld (private reports) | n=27: withheld (private reports) | n=28: withheld (private reports) | n=40: withheld (private reports) | n=35: withheld (private reports) | n=28: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=62: withheld (private reports) | n=3 **thin**: withheld (private reports) | n=8 **thin**: withheld (private reports) | n=15 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=17 **thin**: withheld (private reports) | n=12 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=220: hit 52% (115), bust 15% (34); reported 6"+ n=188: missed 14% (27) |
| 2025-26 (held out) | said 6"+ n=30 thin: hit 50% (15), bust 20% (6); reported 6"+ n=25 thin: missed 16% (4) |
| 2020-21 | said 6"+ n=35: hit 40% (14), bust 29% (10); reported 6"+ n=25: missed 28% (7) |
| 2021-22 | said 6"+ n=43: hit 51% (22), bust 16% (7); reported 6"+ n=27: missed 15% (4) |
| 2022-23 | said 6"+ n=50: hit 56% (28), bust 12% (6); reported 6"+ n=46: missed 7% (3) |
| 2023-24 | said 6"+ n=52: hit 52% (27), bust 13% (7); reported 6"+ n=44: missed 5% (2) |
| 2024-25 | said 6"+ n=40: hit 60% (24), bust 10% (4); reported 6"+ n=46: missed 24% (11) |

### long: 12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end) (nearest cell)

| forecast bin | before 2025-26 | 2025-26 (held out) | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | bias reading |
|---|---|---|---|---|---|---|---|---|
| < 1 | n=1267: withheld (private reports) | n=326: withheld (private reports) | n=223: withheld (private reports) | n=268: withheld (private reports) | n=228: withheld (private reports) | n=267: withheld (private reports) | n=281: withheld (private reports) | forecast high |
| 1–3 | n=365: withheld (private reports) | n=55: withheld (private reports) | n=75: withheld (private reports) | n=66: withheld (private reports) | n=83: withheld (private reports) | n=66: withheld (private reports) | n=75: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 3–6 | n=243: withheld (private reports) | n=35: withheld (private reports) | n=37: withheld (private reports) | n=50: withheld (private reports) | n=71: withheld (private reports) | n=30: withheld (private reports) | n=55: withheld (private reports) | no reading: mean forecast inside the observed 25th-75th |
| 6–12 | n=144: withheld (private reports) | n=18 **thin**: withheld (private reports) | n=23: withheld (private reports) | n=25: withheld (private reports) | n=29: withheld (private reports) | n=40: withheld (private reports) | n=27: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |
| >= 12 | n=39: withheld (private reports) | n=4 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=7 **thin**: withheld (private reports) | n=10 **thin**: withheld (private reports) | n=6 **thin**: withheld (private reports) | no reading: forecast high before 2025-26, 2025-26 thin |

| span | big days |
|---|---|
| before 2025-26 | said 6"+ n=183: hit 56% (103), bust 14% (26); reported 6"+ n=188: missed 18% (33) |
| 2025-26 (held out) | said 6"+ n=22 thin: hit 50% (11), bust 18% (4); reported 6"+ n=25 thin: missed 20% (5) |
| 2020-21 | said 6"+ n=29: hit 45% (13), bust 24% (7); reported 6"+ n=25: missed 28% (7) |
| 2021-22 | said 6"+ n=35: hit 54% (19), bust 17% (6); reported 6"+ n=27: missed 15% (4) |
| 2022-23 | said 6"+ n=36: hit 61% (22), bust 11% (4); reported 6"+ n=46: missed 13% (6) |
| 2023-24 | said 6"+ n=50: hit 54% (27), bust 12% (6); reported 6"+ n=44: missed 7% (3) |
| 2024-25 | said 6"+ n=33: hit 67% (22), bust 9% (3); reported 6"+ n=46: missed 28% (13) |

Bias readings at both cells:

| forecast bin | rule's cell | nearest cell | verdict |
|---|---|---|---|
| < 1 | forecast high | forecast high | holds at both |
| 1–3 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 3–6 | no reading: mean forecast inside the observed 25th-75th | no reading: mean forecast inside the observed 25th-75th | no reading |
| 6–12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |
| >= 12 | no reading: forecast high before 2025-26, 2025-26 thin | no reading: forecast high before 2025-26, 2025-26 thin | no reading |

