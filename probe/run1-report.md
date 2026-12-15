# Open-Meteo archive coverage probe

Generated 2026-12-15 16:33Z by `pipeline/probe_archive.py` (branch `research/probe`). Coverage only: no forecast is compared with any observation. Raw details in `raw.json`.

Requests made: **248** (cap 380); HTTP 429 responses: **0**. Stopped early: no.

## A1. Previous Runs API: models and leads (8 sites, Feb 1-14 2026, 336 h)

Cell = sites with all 336 hours non-null / 8 (min non-null hours across sites).

| model | status | precip L0 | L1 | L2 | L3 | L4 | L5 | L6 | L7 | snowfall L0 | L1 | L7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ecmwf_ifs025 | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 0/8 (0) |
| ecmwf_ifs | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| ecmwf_aifs025_single | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 0/8 (0) |
| gfs_seamless | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| gfs_global | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| gfs_graphcast025 | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (221) | 0/8 (221) | 8/8 (336) | 8/8 (336) | 0/8 (221) |
| ncep_aigfs025 | 200 | 8/8 (336) | 0/8 (0) | 8/8 (336) | 0/8 (115) | 8/8 (336) | 0/8 (221) | 0/8 (221) | 0/8 (221) | 8/8 (336) | 0/8 (0) | 0/8 (221) |
| ncep_nbm_conus | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| ncep_hgefs025_ensemble_mean | 200 | 8/8 (336) | 0/8 (115) | 0/8 (221) | 0/8 (221) | 0/8 (115) | 0/8 (0) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (115) | 8/8 (336) |
| gfs_hrrr | 200 | 8/8 (336) | 8/8 (336) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (0) |
| gem_global | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| gem_seamless | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| gem_regional | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (0) |
| icon_global | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (0) |
| icon_seamless | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (0) |
| jma_gsm | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |
| ukmo_global_deterministic_10km | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (0) |
| cma_grapes_global | 200 | 0/8 (326) | 0/8 (284) | 0/8 (248) | 0/8 (170) | 0/8 (146) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (326) | 0/8 (284) | 0/8 (0) |
| meteofrance_arpege_world | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 0/8 (0) | 8/8 (336) | 8/8 (336) | 0/8 (0) |
| best_match | 200 | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) | 8/8 (336) |

## A2. Earliest date with non-null precipitation at lead 1 and lead 7 (CLN)

Season-window cells = non-null hours / hours in the window.

| model | lead 1 first | lead 7 first | Jan 2024 L1 | Nov 2024 L1 | Feb 2025 L1 | Nov 2025 L1 | Feb 2026 L1 | Jan 2024 L7 | Nov 2024 L7 | Feb 2025 L7 | Nov 2025 L7 | Feb 2026 L7 | null days after first (L1/L7) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ecmwf_ifs025 | 2024-02-03 | 2024-02-09 | 0/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 720/720 | 672/672 | 720/720 | 672/672 | 1/7 |
| ecmwf_ifs | 2025-10-01 | 2025-10-07 | 0/744 | 0/720 | 0/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 720/720 | 672/672 | 0/0 |
| ecmwf_aifs025_single | 2025-02-17 | 2025-02-23 | 0/744 | 0/720 | 269/672 | 720/720 | 672/672 | 0/744 | 0/720 | 125/672 | 720/720 | 672/672 | 1/1 |
| gfs_global | 2024-01-19 | 2024-01-25 | 300/744 | 720/720 | 672/672 | 720/720 | 672/672 | 156/744 | 720/720 | 672/672 | 720/720 | 672/672 | 1/1 |
| gfs_seamless | 2024-01-19 | 2024-01-25 | 300/744 | 720/720 | 672/672 | 720/720 | 672/672 | 156/744 | 720/720 | 672/672 | 720/720 | 672/672 | 1/1 |
| gfs_graphcast025 | 2024-06-15 | 2024-06-15 | 0/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 360/720 | 235/672 | 163/720 | 557/672 | 238/490 |
| ncep_aigfs025 | 2026-01-06 | 2026-02-05 | 0/744 | 0/720 | 0/672 | 0/720 | 197/672 | 0/744 | 0/720 | 0/672 | 0/720 | 557/672 | 79/49 |
| ncep_nbm_conus | 2024-10-09 | 2024-10-15 | 0/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/0 |
| gem_global | 2024-01-19 | 2024-01-25 | 302/744 | 720/720 | 672/672 | 720/720 | 672/672 | 158/744 | 720/720 | 672/672 | 720/720 | 672/672 | 1/1 |
| icon_global | 2024-01-19 | None | 300/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 0/720 | 0/672 | 5/0 |
| ncep_hgefs025_ensemble_mean | 2026-01-21 | 2026-01-27 | 0/744 | 0/720 | 0/672 | 0/720 | 115/672 | 0/744 | 0/720 | 0/672 | 0/720 | 672/672 | 79/48 |
| gfs_hrrr | 2024-01-19 | None | 294/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 0/720 | 0/672 | 3/0 |
| gem_seamless | 2024-01-19 | 2024-01-25 | 302/744 | 720/720 | 672/672 | 720/720 | 672/672 | 158/744 | 720/720 | 672/672 | 720/720 | 672/672 | 1/1 |
| gem_regional | 2024-01-19 | None | 300/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 0/720 | 0/672 | 12/0 |
| icon_seamless | 2024-01-19 | None | 300/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 0/720 | 0/672 | 5/0 |
| jma_gsm | 2022-01-01 | 2022-01-01 | 744/744 | 720/720 | 672/672 | 720/720 | 672/672 | 744/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/14 |
| ukmo_global_deterministic_10km | 2024-08-08 | None | 0/744 | 527/720 | 479/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 0/720 | 0/672 | 144/0 |
| cma_grapes_global | 2024-01-19 | 2024-01-25 | 302/744 | 720/720 | 672/672 | 720/720 | 620/672 | 158/744 | 720/720 | 531/672 | 0/720 | 0/672 | 77/513 |
| meteofrance_arpege_world | 2024-01-19 | None | 300/744 | 720/720 | 672/672 | 720/720 | 672/672 | 0/744 | 0/720 | 0/672 | 0/720 | 0/672 | 5/0 |

## A2b. Leads beyond 7 (CLN, Feb 1-7 2026)

| model | day8 | day10 | day14 |
|---|---|---|---|
| ecmwf_ifs025 | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| ecmwf_ifs | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| ecmwf_aifs025_single | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| gfs_global | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| gfs_seamless | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| gfs_graphcast025 | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| ncep_aigfs025 | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| ncep_nbm_conus | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| gem_global | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |
| icon_global | 200, 0/168 non-null | 200, 0/168 non-null | 200, 0/168 non-null |

## A3. 700 hPa at previous-day leads (CLN, Feb 1-7 2026; non-null hours / 168)

| model | status | T700 L0 | T700 L1 | T700 L3 | T700 L5 | T700 L7 | wind L7 | dir L7 |
|---|---|---|---|---|---|---|---|---|
| ecmwf_ifs025 | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| ecmwf_ifs | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| ecmwf_aifs025_single | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| gfs_global | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| gfs_seamless | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| gfs_graphcast025 | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| ncep_aigfs025 | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| ncep_nbm_conus | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| gem_global | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |
| icon_global | 400 Invalid value: Cannot initialize SurfacePressureAndHeightVar | lead-0-only request: 200  | | | | | | |

## A4. How previous_day1 is built (CLN, valid Nov 21 2026, temperature_2m)

Each hour's previous_day1 value matched (within 0.05) against single runs from the Single Runs API.

**ecmwf_ifs** (previous runs status 200; run errors: {})

| valid UTC | prev_day1 | matching runs | lead0 | matching runs |
|---|---|---|---|---|
| 00:00 | -8.9 | 11-20T00:00 | -10.7 | 11-21T00:00 |
| 01:00 | -9.1 | 11-20T00:00 | -11.9 | 11-21T00:00 |
| 02:00 | -9.4 | 11-20T00:00 | -13.2 | 11-21T00:00 |
| 03:00 | -9.5 | 11-20T00:00 | -13.6 | 11-21T00:00 |
| 04:00 | -9.6 | 11-20T00:00 | -14.7 | 11-21T00:00 |
| 05:00 | -10.2 | 11-20T00:00 | -14.4 | 11-21T00:00 |
| 06:00 | -10.5 | 11-20T06:00 | -12.3 | none |
| 07:00 | -10.3 | 11-20T06:00 | -12.2 | none |
| 08:00 | -10.1 | 11-20T06:00 | -11.5 | 11-21T00:00 |
| 09:00 | -10.6 | 11-20T06:00 | -11.2 | none |
| 10:00 | -11.2 | 11-20T06:00 | -12.6 | 11-20T18:00 |
| 11:00 | -11.8 | 11-20T06:00 | -12.4 | none |
| 12:00 | -12.4 | 11-20T12:00 | -11.0 | none |
| 13:00 | -12.1 | 11-20T12:00 | -10.9 | none |
| 14:00 | -12.5 | 11-20T12:00 | -11.1 | none |
| 15:00 | -12.3 | 11-20T12:00 | -10.8 | 11-21T00:00 |
| 16:00 | -10.1 | 11-20T12:00 | -9.7 | 11-20T06:00, 11-21T00:00 |
| 17:00 | -8.7 | 11-20T12:00 | -8.7 | 11-20T12:00 |
| 18:00 | -7.7 | 11-20T18:00 | -7.4 | none |
| 19:00 | -7.1 | 11-20T18:00 | -6.9 | none |
| 20:00 | -6.4 | 11-20T18:00 | -6.6 | none |
| 21:00 | -6.2 | 11-20T06:00, 11-20T18:00 | -6.3 | 11-20T00:00, 11-21T00:00 |
| 22:00 | -6.5 | 11-20T00:00, 11-20T12:00, 11-20T18:00 | -6.4 | 11-19T18:00, 11-20T06:00 |
| 23:00 | -7.5 | 11-20T18:00 | -6.9 | none |

**gfs_global** (previous runs status 200; run errors: {})

| valid UTC | prev_day1 | matching runs | lead0 | matching runs |
|---|---|---|---|---|
| 00:00 | -11.3 | 11-20T00:00 | -9.4 | 11-21T00:00 |
| 01:00 | -13.3 | 11-20T00:00 | -9.7 | 11-21T00:00 |
| 02:00 | -12.7 | 11-20T00:00 | -9.4 | 11-21T00:00 |
| 03:00 | -14.1 | 11-20T00:00 | -10.2 | 11-21T00:00 |
| 04:00 | -14.3 | 11-20T00:00 | -11.8 | 11-21T00:00 |
| 05:00 | -14.8 | 11-20T00:00 | -12.4 | 11-19T18:00, 11-21T00:00 |
| 06:00 | -14.4 | 11-20T06:00 | -12.7 | none |
| 07:00 | -14.1 | 11-20T06:00 | -12.5 | none |
| 08:00 | -13.6 | 11-20T06:00 | -9.9 | 11-20T12:00 |
| 09:00 | -13.5 | 11-20T06:00 | -9.5 | 11-21T00:00 |
| 10:00 | -13.5 | 11-20T06:00 | -10.0 | none |
| 11:00 | -10.8 | 11-19T18:00, 11-20T06:00 | -9.9 | none |
| 12:00 | -11.0 | 11-20T12:00 | -10.1 | none |
| 13:00 | -11.0 | 11-20T12:00 | -10.3 | none |
| 14:00 | -11.2 | 11-20T12:00 | -11.2 | 11-20T12:00 |
| 15:00 | -13.4 | 11-20T12:00 | -11.0 | none |
| 16:00 | -10.1 | 11-20T06:00, 11-20T12:00 | -9.5 | none |
| 17:00 | -8.7 | 11-20T12:00, 11-20T18:00, 11-21T00:00 | -8.7 | 11-20T12:00, 11-20T18:00, 11-21T00:00 |
| 18:00 | -7.8 | 11-19T18:00, 11-20T18:00, 11-21T00:00 | -8.1 | 11-20T00:00 |
| 19:00 | -7.4 | 11-20T12:00, 11-20T18:00, 11-21T00:00 | -7.9 | none |
| 20:00 | -7.2 | 11-20T12:00, 11-20T18:00, 11-21T00:00 | -7.8 | none |
| 21:00 | -6.9 | 11-20T18:00 | -7.6 | none |
| 22:00 | -6.9 | 11-20T18:00 | -7.5 | none |
| 23:00 | -7.7 | 11-20T12:00, 11-20T18:00 | -8.3 | none |

## B. Single Runs API (00z inits; CLN; precipitation)

Cell = status, days covered from init to last non-null precipitation hour (series count if >1).

| model | 2024-01-15 | 2024-03-20 | 2024-12-15 | 2025-02-15 | 2025-12-15 | 2026-02-15 | 2026-04-10 | 2026-11-20 |
|---|---|---|---|---|---|---|---|---|
| ecmwf_ifs025 | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 15.0 d | 200, 15.0 d |
| ecmwf_ifs | 400 The requested model run is not available | 200, 10.0 d | 200, 15.0 d | 200, 15.0 d | 200, 15.0 d | 200, 15.0 d | 200, 15.0 d | 200, 15.0 d |
| ecmwf_aifs025_single | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 15.0 d | 200, 15.0 d |
| gfs_seamless | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 15.96 d | 200, 15.96 d |
| gfs_global | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 15.96 d | 200, 15.96 d |
| gfs_graphcast025 |  |  |  |  |  |  |  | 400 The requested model run is not available |
| ncep_aigfs025 | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 15.96 d | 200, 15.96 d |
| ncep_nbm_conus | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 11.0 d | 200, 11.0 d |
| ncep_hgefs025_ensemble_mean | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 10.0 d | 200, 10.0 d |
| gfs_hrrr |  |  |  |  |  |  |  | 200, 2.0 d |
| gem_global | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 10.0 d |
| gem_seamless |  |  |  |  |  |  |  | 200, 10.0 d |
| gem_regional |  |  |  |  |  |  |  | 200, 3.5 d |
| icon_global | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 400 The requested model run is not available | 200, 7.5 d | 200, 7.5 d |
| icon_seamless |  |  |  |  |  |  |  | 200, 7.5 d |
| jma_gsm |  |  |  |  |  |  |  | 200, 11.0 d |
| ukmo_global_deterministic_10km |  |  |  |  |  |  |  | 200, 7.0 d |
| cma_grapes_global |  |  |  |  |  |  |  | 200, 5.0 d |
| meteofrance_arpege_world |  |  |  |  |  |  |  | 200, 4.25 d |
| ecmwf_ifs025_ensemble |  |  |  |  |  |  |  | 400 The requested model run is not available |
| ecmwf_aifs025_ensemble |  |  |  |  |  |  |  | 400 The requested model run is not available |
| ncep_gefs025 |  |  |  |  |  |  |  | 400 The requested model run is not available |
| ncep_gefs05 |  |  |  |  |  |  |  | 400 The requested model run is not available |
| icon_global_eps |  |  |  |  |  |  |  | 400 The requested model run is not available |

## C. Historical Forecast API: earliest non-null precipitation (2020-11-01 .. 2024-01-31)

| model | status | CLN first | JHRV first | Nov 2020 CLN | Nov 2021 CLN | Nov 2022 CLN | Nov 2023 CLN |
|---|---|---|---|---|---|---|---|
| ecmwf_ifs025 | 200 | None | None | 0/720 | 0/720 | 0/720 | 0/720 |
| ecmwf_ifs | 200 | 2020-11-01 | 2020-11-01 | 720/720 | 720/720 | 720/720 | 720/720 |
| ecmwf_aifs025_single | 200 | None | None | 0/720 | 0/720 | 0/720 | 0/720 |
| gfs_global | 200 | 2021-03-23 | 2021-03-23 | 0/720 | 720/720 | 692/720 | 720/720 |
| gfs_seamless | 200 | 2020-11-01 | 2020-11-01 | 720/720 | 720/720 | 720/720 | 720/720 |
| gfs_graphcast025 | 200 | None | None | 0/720 | 0/720 | 0/720 | 0/720 |
| ncep_aigfs025 | 200 | None | None | 0/720 | 0/720 | 0/720 | 0/720 |
| ncep_nbm_conus | 200 | None | None | 0/720 | 0/720 | 0/720 | 0/720 |
| gem_global | 200 | 2022-11-23 | 2022-11-23 | 0/720 | 0/720 | 191/720 | 720/720 |
| icon_global | 200 | 2022-11-16 | 2022-11-16 | 0/720 | 0/720 | 352/720 | 720/720 |
| ecmwf_ifs04 | 200 | 2022-11-08 | 2022-11-08 | 0/720 | 0/720 | 530/720 | 720/720 |

## D. Past ensembles

| request | status | series | first series non-null | reason |
|---|---|---|---|---|
| ensemble-api, 2025-02-01 | 400 | - | -/- (None) | Parameter 'start_date' is out of allowed range from 2026-09-13 to 2027-01-19 |
| ensemble-api, 2026-10-15 | 200 | 51 | 0/48 (None) |  |
| ensemble-api, past_days=92 | 200 | 51 | 98/2232 (2026-12-11T22:00) |  |
| previous-runs, ecmwf_ifs025_ensemble | 200 | 51 | 0/48 (None) |  |
| historical-forecast, ecmwf_ifs025_ensemble | 200 | 51 | 0/48 (None) |  |

## E. Publication timing (meta.json, latest run only)

| model | meta id | last init | available | lag h | update interval h |
|---|---|---|---|---|---|
| ecmwf_ifs025 | ecmwf_ifs025 | 2026-12-15 06:00Z | 2026-12-15 13:05Z | 7.08 | 6.0 |
| ecmwf_ifs | ecmwf_ifs | 2026-12-15 06:00Z | 2026-12-15 11:59Z | 5.98 | 6.0 |
| ecmwf_aifs025_single | ecmwf_aifs025_single | 2026-12-15 06:00Z | 2026-12-15 11:39Z | 5.66 | 6.0 |
| gfs_global | ncep_gfs025 | 2026-12-15 06:00Z | 2026-12-15 11:32Z | 5.54 | 6.0 |
| gfs_graphcast025 | ncep_gfs_graphcast025 | 2026-05-05 00:00Z | 2026-05-05 09:25Z | 9.42 | 6.0 |
| ncep_aigfs025 | ncep_aigfs025 | 2026-12-15 12:00Z | 2026-12-15 16:16Z | 4.28 | 6.0 |
| ncep_nbm_conus | ncep_nbm_conus | 2026-12-15 15:00Z | 2026-12-15 16:01Z | 1.03 | 1.0 |
| ncep_hgefs025_ensemble_mean | ncep_hgefs025_ensemble_mean | 2026-12-15 06:00Z | 2026-12-15 15:38Z | 9.64 | 6.0 |
| gfs_hrrr | ncep_hrrr_conus | 2026-12-15 15:00Z | 2026-12-15 16:29Z | 1.5 | 1.0 |
| gem_global | cmc_gem_gdps | 2026-05-26 00:00Z | 2026-05-26 05:03Z | 5.07 | 12.0 |
| gem_regional | cmc_gem_rdps | 2026-05-26 06:00Z | 2026-05-26 10:02Z | 4.04 | 6.0 |
| icon_global | dwd_icon | 2026-12-15 12:00Z | 2026-12-15 15:49Z | 3.82 | 6.0 |
| jma_gsm | jma_gsm | 2026-12-15 06:00Z | 2026-12-15 15:31Z | 9.53 | 6.0 |
| ukmo_global_deterministic_10km | ukmo_global_deterministic_10km | 2026-12-15 06:00Z | 2026-12-15 13:03Z | 7.06 | 6.0 |
| cma_grapes_global | cma_grapes_global | 2026-12-15 06:00Z | 2026-12-15 12:41Z | 6.69 | 6.0 |
| meteofrance_arpege_world | meteofrance_arpege_world025 | 2026-12-15 06:00Z | 2026-12-15 11:12Z | 5.21 | 6.0 |

## F. Grid-cell elevation (m) by model (elevation=nan) vs the site

| site | target_m (flow.json) | Open-Meteo default (90 m DEM) |  | SNOTEL stations |
|---|---|---|---|
| CLN | 2891 | 2891.0 |  | Atwater (Alta) 2667 m, Snowbird 2795 m |
| JHRV | 3123 | 3123.0 |  | Phillips Bench (Teton Pass) 2490 m |
| GTFM | 2984 | 2984.0 |  | Grand Targhee 2822 m |
| STORM | 3184 | 3184.0 |  | Tower (Buffalo Pass) 3234 m |
| CABTP | 3449 | 3449.0 |  | Berthoud Summit 3444 m |
| SCEC2 | 3594 | 3594.0 |  | Grizzly Peak 3386 m, Loveland Basin 3478 m |
| CO070 | 3233 | 3233.0 |  | Copper Mountain 3200 m |
| SMASS | 2960 | 2960.0 |  | Castle Peak 3508 m, Independence Pass 3222 m |

No grid elevation: ecmwf_ifs025 (400), ecmwf_ifs (400), ecmwf_aifs025_single (400), gfs_seamless (400), gfs_global (400), gfs_graphcast025 (400), ncep_aigfs025 (400), ncep_nbm_conus (400), ncep_hgefs025_ensemble_mean (400), gfs_hrrr (400), gem_global (400), gem_seamless (400), gem_regional (400), icon_global (400), icon_seamless (400), jma_gsm (400), ukmo_global_deterministic_10km (400), cma_grapes_global (400), meteofrance_arpege_world (400)

## G. Requests

248 requests, 0 HTTP 429. Status counts: 200: 156, 400: 92

_Recovered from the log of run 49590701350 (all phases, 248 requests); that run's raw.json was never published._
