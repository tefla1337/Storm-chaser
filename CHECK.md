# Archived 700 mb data: checks before it goes into the index

Cases with data: 38 of 49. Models used: gfs_seamless.

## 1. GFS vs ECMWF IFS (PASS: mean |ΔT| 0.6 °C, mean |Δwind| 4.1 kt; pass ≤ 2 °C and ≤ 5 kt)

Hourly, 06 MT on each case's first phase date to 12 MT the next day.

| Case | Day | Site | ECMWF model | mean abs ΔT | mean abs Δwind | mean abs Δdir | 00→23 MT |
|---|---|---|---|---|---|---|---|
| colorado-2024-04-27 | 2024-04-25 | CABTP | ecmwf_ifs025 | 0.6 °C | 6.4 kt | 31° | GFS 4.3→1.7 / IFS 4.4→3.2 |
| colorado-2025-03-13 | 2025-03-13 | CABTP | ecmwf_ifs025 | 0.6 °C | 5.4 kt | 16° | GFS -2.6→-8.8 / IFS -3.2→-7.9 |
| colorado-2026-03-06 | 2026-03-05 | CABTP | ecmwf_ifs025 | 0.7 °C | 3.0 kt | 48° | GFS -1.5→-7.0 / IFS -1.7→-6.7 |
| jackson-2024-03-01 | 2024-02-29 | JHRV | ecmwf_ifs025 | 0.6 °C | 4.2 kt | 11° | GFS -6.5→-8.2 / IFS -7.2→-7.3 |
| jackson-2025-01-10 | 2025-01-08 | JHRV | ecmwf_ifs025 | 1.0 °C | 4.3 kt | 10° | GFS -7.3→-12.3 / IFS -8.8→-12.8 |
| jackson-2025-03-13 | 2025-03-13 | JHRV | ecmwf_ifs025 | 0.6 °C | 3.2 kt | 18° | GFS -4.6→-12.3 / IFS -4.4→-11.7 |
| jackson-2025-12-24 | 2025-12-24 | JHRV | ecmwf_ifs025 | 0.5 °C | 7.3 kt | 8° | GFS -0.6→-4.1 / IFS -0.3→-4.0 |
| jackson-2026-03-10 | 2026-03-10 | JHRV | ecmwf_ifs025 | 0.6 °C | 2.1 kt | 12° | GFS -7.3→-12.8 / IFS -7.8→-12.9 |
| utah-2023-02-26 | 2023-02-26 | CLN | – | no ECMWF data |
| utah-2024-02-15 | 2024-02-14 | CLN | ecmwf_ifs025 | 0.3 °C | 3.1 kt | 8° | GFS -8.2→-7.6 / IFS -8.4→-7.3 |
| utah-2025-03-17 | 2025-03-15 | CLN | ecmwf_ifs025 | 0.5 °C | 3.2 kt | 8° | GFS -11.9→-4.9 / IFS -10.8→-4.3 |
| utah-2026-01-02 | 2026-01-01 | CLN | ecmwf_ifs025 | 0.2 °C | 3.3 kt | 6° | GFS -0.9→-4.4 / IFS -1.2→-4.0 |

## 2. Archive vs the case texts' own 700 mb numbers (PASS: 9 of 10 agree within ±2 °C of the window's range; pass ≥ 80%)

The case numbers are mostly forecasts quoted by NWS or forecasters, not observations.

| Case | Day | Case text says | Archive window min–max | Result |
|---|---|---|---|---|
| utah-2017-02-06 | 02-10 | 700 mb near +4 °C (second AR) | – | not available |
| utah-2018-02-18 | 02-19 | ~-17 °C Mon evening | – | not available |
| utah-2018-02-18 | 02-20 | -20 to -23 °C Tue morning | – | not available |
| utah-2022-11-28 | 11-28 | -14 to -16 °C post-frontal | -17.7 to -6.4 °C (gfs_seamless) | agrees |
| utah-2023-02-21 | 02-21 | about -3/-5 °C before the front | -16.3 to -3.8 °C (gfs_seamless) | agrees |
| utah-2023-02-21 | 02-22 | falling to -12 °C | -16.9 to -11.9 °C (gfs_seamless) | agrees |
| utah-2024-01-12 | 01-12 | ~-13 °C arctic boundary | -15.7 to -11.3 °C (gfs_seamless) | agrees |
| utah-2024-01-12 | 01-13 | rising to -4 to -6 °C | -15.4 to -4.7 °C (gfs_seamless) | agrees |
| utah-2024-02-15 | 02-15 | cooling from about -4 to -9 °C | -8.8 to -6.1 °C (gfs_seamless) | **disagrees** |
| utah-2025-03-17 | 03-18 | -12 to -14 °C | -14.3 to -9.0 °C (gfs_seamless) | agrees |
| utah-2025-12-24 | 12-28 | -16 °C by Sunday morning | -14.5 to -1.8 °C (gfs_seamless) | agrees |
| utah-2026-01-02 | 01-08 | -15 to -17 °C | – | not available |
| jackson-2025-02-13 | 02-12 | in the -20s °C | – | not available |
| jackson-2026-01-03 | 01-03 | NWS 700 mb -4 °C (forecast) | -5.5 to -2.4 °C (gfs_seamless) | agrees |
| jackson-2025-02-01 | 02-02 | NWS -4 to -3 °C (forecast, Star Valley) | -5.9 to -3.7 °C (gfs_seamless) | agrees |
