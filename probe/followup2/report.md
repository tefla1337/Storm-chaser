# Open-Meteo archive coverage probe

Generated 2026-12-15 17:08Z by `pipeline/probe_archive.py` (branch `research/probe`). Coverage only: no forecast is compared with any observation. Raw details in `raw.json`.

Requests made: **20** (cap 30); HTTP 429 responses: **0**. Stopped early: no. Phases run: F, X.

This is a follow-up run: sections for phases not run are empty here. The first run's full report (every phase; its raw.json was never published) is `run1-report.md`, recovered from that run's log.

## A1. Previous Runs API: models and leads (8 sites, Feb 1-14 2026, 336 h)

Cell = sites with all 336 hours non-null / 8 (min non-null hours across sites).

| model | status | precip L0 | L1 | L2 | L3 | L4 | L5 | L6 | L7 | snowfall L0 | L1 | L7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## A2. Earliest date with non-null precipitation at lead 1 and lead 7 (CLN)

Season-window cells = non-null hours / hours in the window.

| model | lead 1 first | lead 7 first | Jan 2024 L1 | Nov 2024 L1 | Feb 2025 L1 | Nov 2025 L1 | Feb 2026 L1 | Jan 2024 L7 | Nov 2024 L7 | Feb 2025 L7 | Nov 2025 L7 | Feb 2026 L7 | null days after first (L1/L7) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## A2b. Leads beyond 7 (CLN, Feb 1-7 2026)

| model | day8 | day10 | day14 |
|---|---|---|---|

## A3. 700 hPa at previous-day leads (CLN, Feb 1-7 2026; non-null hours / 168)

| model | status | T700 L0 | T700 L1 | T700 L3 | T700 L5 | T700 L7 | wind L7 | dir L7 |
|---|---|---|---|---|---|---|---|---|

## A4. How previous_day1 is built (CLN, valid Nov 21 2026, temperature_2m)

Each hour's previous_day1 value matched (within 0.05) against single runs from the Single Runs API.

## B. Single Runs API (00z inits; CLN; precipitation)

Cell = status, days covered from init to last non-null precipitation hour (series count if >1).

| model | 2024-01-15 | 2024-03-20 | 2024-12-15 | 2025-02-15 | 2025-12-15 | 2026-02-15 | 2026-04-10 | 2026-11-20 |
|---|---|---|---|---|---|---|---|---|

## C. Historical Forecast API: earliest non-null precipitation (2020-11-01 .. 2024-01-31)

| model | status | CLN first | JHRV first | Nov 2020 CLN | Nov 2021 CLN | Nov 2022 CLN | Nov 2023 CLN |
|---|---|---|---|---|---|---|---|

## D. Past ensembles

| request | status | series | first series non-null | reason |
|---|---|---|---|---|

## E. Publication timing (meta.json, latest run only)

| model | meta id | last init | available | lag h | update interval h |
|---|---|---|---|---|---|

## F. Grid-cell elevation (m) by model (elevation=nan) vs the site

| site | target_m (flow.json) | Open-Meteo default (90 m DEM) | ecmwf_ifs025 | ecmwf_ifs | gfs_global | gfs_graphcast025 | ncep_nbm_conus | ncep_hgefs025_ensemble_mean | icon_global | jma_gsm | SNOTEL stations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CLN | 2891 | None | 2249.0 | 2775.0 | 2508.0 | 2033.0 | 2905.0 | 2033.0 | 2562.0 | 2278.0 | Atwater (Alta) 2667 m, Snowbird 2795 m |
| JHRV | 3123 | None | 2067.0 | 2465.0 | 2484.0 | 2178.0 | 2466.0 | 2178.0 | 2197.0 | 2295.0 | Phillips Bench (Teton Pass) 2490 m |
| GTFM | 2984 | None | 2335.0 | 2620.0 | 2384.0 | 2326.0 | 2660.0 | 2326.0 | 2699.0 | 2163.0 | Grand Targhee 2822 m |
| STORM | 3184 | None | 2731.0 | 2674.0 | 2588.0 | 2628.0 | 3031.0 | 2628.0 | 2480.0 | 2730.0 | Tower (Buffalo Pass) 3234 m |
| CABTP | 3449 | None | 3408.0 | 3396.0 | 3413.0 | 3352.0 | 3586.0 | 3352.0 | 3311.0 | 2721.0 | Berthoud Summit 3444 m |
| SCEC2 | 3594 | None | 3257.0 | 3527.0 | 3368.0 | 3261.0 | 3545.0 | 3261.0 | 3400.0 | 3374.0 | Grizzly Peak 3386 m, Loveland Basin 3478 m |
| CO070 | 3233 | None | 3253.0 | 3220.0 | 3268.0 | 3298.0 | 3231.0 | 3298.0 | 3342.0 | 3374.0 | Copper Mountain 3200 m |
| SMASS | 2960 | None | 2723.0 | 3025.0 | 3046.0 | 2822.0 | 3002.0 | 2822.0 | 2789.0 | 3329.0 | Castle Peak 3508 m, Independence Pass 3222 m |

No grid elevation: ecmwf_aifs025_single (None), ncep_aigfs025 (None), gem_global (None), ukmo_global_deterministic_10km (None)

## X. Retries and gaps (run 4)

| request | status | detail |
|---|---|---|
| previous-runs gfs_global 700 hPa lead 0 | 200 | temperature_700hPa: 168/168 non-null, sample [-0.8, -0.5, -0.3]; wind_speed_700hPa: 168/168 non-null, sample [14.5, 12.8, 12.8]; wind_direction_700hPa: 168/168 non-null, sample [317, 321, 321] |
| single-runs ecmwf_ifs025 run 2026-11-20T00 700 hPa | 200 | days covered: {'temperature_700hPa': 15.08, 'wind_speed_700hPa': 15.08, 'wind_direction_700hPa': 15.08} temperature_700hPa: 363/384 non-null, sample [-4.7, -4.7, -4.7]; wind_speed_700hPa: 363/384 non-null, sample [49.6, 50.5, 52.1]; wind_direction_700hPa: 363/384 non-null, sample [189, 191, 192] |
| single-runs ecmwf_ifs 2024-03-13T00:00 | None | <urlopen error _ssl.c:1063: The handshake operation timed out> |
| single-runs ecmwf_ifs 2024-09-15T00:00 | 200 | days covered: {'precipitation': 15.0} precipitation: 360/384 non-null, sample [0.0, 0.0, 0.0] |
| single-runs ecmwf_ifs 2024-10-15T00:00 | 200 | days covered: {'precipitation': 15.0} precipitation: 360/384 non-null, sample [0.0, 0.0, 0.0] |
| single-runs ecmwf_ifs 2025-02-15T12:00 | 200 | days covered: {'precipitation': 15.0} precipitation: 360/384 non-null, sample [1.1, 1.9, 0.8] |
| single-runs ecmwf_ifs025 2026-04-02T00:00 | 200 | days covered: {'precipitation': 15.0} precipitation: 360/384 non-null, sample [0.03, 0.03, 0.03] |
| single-runs ecmwf_ifs025 2026-04-03T00:00 | 200 | days covered: {'precipitation': 15.0} precipitation: 360/384 non-null, sample [0.07, 0.07, 0.07] |

## G. Requests

20 requests, 0 HTTP 429. Status counts: 200: 15, error: 5
