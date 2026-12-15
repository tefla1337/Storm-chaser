# Open-Meteo archive coverage probe

Generated 2026-12-15 16:56Z by `pipeline/probe_archive.py` (branch `research/probe`). Coverage only: no forecast is compared with any observation. Raw details in `raw.json`.

Requests made: **18** (cap 60); HTTP 429 responses: **0**. Stopped early: no. Phases run: F, A3b, Bx, E2.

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

| site | target_m (flow.json) | Open-Meteo default (90 m DEM) |  | SNOTEL stations |
|---|---|---|---|
| CLN | 2891 | None |  | Atwater (Alta) 2667 m, Snowbird 2795 m |
| JHRV | 3123 | None |  | Phillips Bench (Teton Pass) 2490 m |
| GTFM | 2984 | None |  | Grand Targhee 2822 m |
| STORM | 3184 | None |  | Tower (Buffalo Pass) 3234 m |
| CABTP | 3449 | None |  | Berthoud Summit 3444 m |
| SCEC2 | 3594 | None |  | Grizzly Peak 3386 m, Loveland Basin 3478 m |
| CO070 | 3233 | None |  | Copper Mountain 3200 m |
| SMASS | 2960 | None |  | Castle Peak 3508 m, Independence Pass 3222 m |

## A3b. 700 hPa follow-up (run 2)

| request | status | detail |
|---|---|---|
| previous-runs ecmwf_ifs025 temperature_700hPa_previous_day1 alone | 400 | Invalid value: Cannot initialize SurfacePressureAndHeightVariable<VariableAndPreviousDay, VariableOrSpread<ForecastPressureVariable>, ForecastHeightVariable> from invalid String value temperature_700hPa_previous_day1 |
| previous-runs ecmwf_ifs025 700 hPa lead 0 | 200 | temperature_700hPa: 168/168 non-null, sample [-0.6, -0.5, -0.5]; wind_speed_700hPa: 168/168 non-null, sample [19.3, 19.3, 19.8]; wind_direction_700hPa: 168/168 non-null, sample [327, 327, 328] |
| previous-runs gfs_global 700 hPa lead 0 | None | <urlopen error _ssl.c:1063: The handshake operation timed out> |
| single-runs ecmwf_ifs run 2025-02-15T00 700 hPa | 200 | days covered: {} temperature_700hPa: 0/384 non-null, sample []; wind_speed_700hPa: 0/384 non-null, sample []; wind_direction_700hPa: 0/384 non-null, sample [] |
| single-runs gfs_global run 2026-11-20T00 700 hPa | 200 | days covered: {'temperature_700hPa': 15.96, 'wind_speed_700hPa': 15.96, 'wind_direction_700hPa': 15.96} temperature_700hPa: 384/384 non-null, sample [-4.0, -4.4, -4.3]; wind_speed_700hPa: 384/384 non-null, sample [42.2, 42.2, 44.6]; wind_direction_700hPa: 384/384 non-null, sample [181, 183, 189] |

## Bx. Single-run archive follow-up (run 2, CLN)

| request | status | detail |
|---|---|---|
| ecmwf_ifs 2024-03-13T00:00 | None | <urlopen error _ssl.c:1063: The handshake operation timed out> |
| ecmwf_ifs 2024-03-14T00:00 | 200 | days covered: 10.0 precipitation 240/384 non-null |
| ecmwf_ifs 2024-06-15T00:00 | 200 | days covered: 10.0 precipitation 240/384 non-null |
| ecmwf_ifs 2024-09-15T00:00 | None | <urlopen error _ssl.c:1063: The handshake operation timed out> |
| ecmwf_ifs 2024-11-15T00:00 | 200 | days covered: 15.0 precipitation 360/384 non-null |
| ecmwf_ifs 2025-02-15T06:00 | 200 | days covered: 6.0 precipitation 144/384 non-null |
| ecmwf_ifs 2025-02-15T12:00 | None | <urlopen error _ssl.c:1063: The handshake operation timed out> |
| ecmwf_ifs 2025-02-15T18:00 | 200 | days covered: 6.0 precipitation 144/384 non-null |
| ecmwf_ifs025 2026-04-01T00:00 | 400 | The requested model run is not available. Model: ecmwf_ifs025, run: 2026-04-01T00:00Z |
| ecmwf_ifs025 2026-04-02T00:00 | None | <urlopen error _ssl.c:1063: The handshake operation timed out> |
| gfs_global 2026-04-01T00:00 | 400 | The requested model run is not available. Model: ncep_gfs013, run: 2026-04-01T00:00Z |
| gfs_global 2026-04-02T00:00 | 200 | days covered: 15.96 precipitation 383/384 non-null |

## E2. GEM metadata follow-up (run 2)

| request | status | detail |
|---|---|---|
| cmc_gem_gdps_15km | 200 | last init 2026-12-15 00:00Z, lag 5.83 h, interval 12.0 h |

## G. Requests

18 requests, 0 HTTP 429. Status counts: 200: 10, 400: 3, error: 5
