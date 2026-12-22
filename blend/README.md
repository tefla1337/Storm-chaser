# National Blend archive pull (forecast numbers only)

Written by `pipeline/blend_archive_fetch.py` (branch `research/blend-archive`) for the backtest in
`research/PLAN.md` section 1. Forecasts only: no observations, nothing compared with what fell.

**Source:** NOAA's public NBM archive, `https://noaa-nbm-grib2-pds.s3.amazonaws.com`, CONUS grid
(2.54 km Lambert conformal). Each field is read from its GRIB2 file by byte range, using the `.idx`
beside it; GRIB files are not stored. Sites and coordinates: `pipeline/flow.json` on `main`; each
site's value is the nearest grid point (the `grid_km` column; points in the table below).
**Units:** core and qmd: millimetres of water (the files' kg m-2); asnow: metres of snow. Times are UTC; `run_date` is the day of the run
and `cycle_utc` its hour; `lead_h` is the end of the period in hours after the run.

- **`core/<season>.csv`** (lead-time question): the deterministic 6 h total from the core files of
  the 07z run. In the 01z and 07z runs the 6 h totals end on synoptic hours: f011, f017, ..., f263
  (valid 18Z, 00Z, 06Z, 12Z; 43 periods per run). If any 07z file is missing the whole run-day comes
  from the 01z run (same leads); if both are missing the day is a gap. The percentile files are not used.
- **`qmd/<season>.csv`** (daily range test): 24 h totals from the percentile (qmd) files, p10/p50/p90
  and `bare_mm`, the record the `.idx` leaves unlabelled (its GRIB header is a plain forecast,
  template 4.8, not a percentile or a mean; the sizing found it differs from the sum of the core 6 h
  totals). qmd files exist only at 00/06/12/18z, so the run is 06z (00z if 06z is missing). In the 06z
  files a 24 h period ends every 6 h from f024 to f090, then every 12 h (f102 ... f162): 18 periods
  with leads 24 to 168 h, each with its exact start and end.
- **`asnow/<season>.csv`** (input N of `research/PLAN.md` section 8): NBM's own deterministic snowfall
  (ASNOW) from the core files of the 06z run, never another run, as issued: one row per site and period
  with its start and end lead, length, value and `units` (m, metres of snow, as in the files): the 1 h
  periods to f036 and the 6 h periods to f168 (64 a run). Not re-tiled or summed. Every period not
  stored is a line of **`asnow/<season>-missing.csv`** with its reason (no_run, no_file, no_grib,
  no_record, duplicate, masked); the counts are in the stats file and the table below.
- **`<product>/<season>-log.csv`**: run-days that used the fallback run, are gaps, or are `partial`
  (stored, but the run lacks the 24 h period at leads where it is expected; named), with the reason.
  An `ok` line records a rule applied to the run-day: `rule=identical` when the `.idx` lists a 24 h
  record more than once and the copies are byte-identical (06z/00z qmd files of 2023-01-17 to
  2023-02-02), `rule=header` when they differ and only one passes the header checks. Copies that
  differ with nothing to tell them apart make the day a gap. Days absent from both the CSV and the
  log were not fetched (yet).
- **`<product>/<season>-stats.json`**: requests, bytes and seconds spent, run-days stored.

Seasons run Nov 1 to Apr 30. A rerun skips run-days already stored (or logged as gaps).

| product | season | run-days stored | fallback days | partial days | gap days | requests | GB |
|---|---|---|---|---|---|---|---|
| asnow | 2020-21 | 179 | 0 | 0 | 1 | 22022 | 7.0 |
| asnow | 2021-22 | 181 | 0 | 0 | 0 | 22083 | 7.2 |
| asnow | 2022-23 | 181 | 0 | 18 | 0 | 21740 | 6.9 |
| asnow | 2023-24 | 182 | 0 | 0 | 0 | 22204 | 6.8 |
| asnow | 2024-25 | 181 | 0 | 0 | 0 | 22082 | 6.9 |
| asnow | 2025-26 | 181 | 0 | 0 | 0 | 22082 | 6.9 |
| core | 2020-21 | 180 | 0 | 0 | 1 | 15482 | 7.2 |
| core | 2021-22 | 181 | 0 | 0 | 0 | 15567 | 7.2 |
| core | 2022-23 | 181 | 0 | 0 | 0 | 15567 | 9.5 |
| core | 2023-24 | 182 | 0 | 0 | 0 | 15652 | 9.9 |
| core | 2024-25 | 181 | 0 | 0 | 0 | 15566 | 9.5 |
| core | 2025-26 | 181 | 0 | 0 | 0 | 15567 | 9.6 |
| qmd | 2020-21 | 180 | 1 | 0 | 1 | 17493 | 19.1 |
| qmd | 2021-22 | 181 | 0 | 0 | 0 | 17557 | 20.2 |
| qmd | 2022-23 | 181 | 0 | 0 | 0 | 19212 | 25.1 |
| qmd | 2023-24 | 182 | 0 | 0 | 0 | 17654 | 23.2 |
| qmd | 2024-25 | 181 | 0 | 0 | 0 | 17558 | 23.2 |
| qmd | 2025-26 | 181 | 0 | 0 | 0 | 17557 | 22.9 |

asnow periods not stored, by reason (one line each in `asnow/<season>-missing.csv`):

| season | rows | no_run | no_file | no_grib | no_record | duplicate | masked |
|---|---|---|---|---|---|---|---|
| 2020-21 | 91648 | 1 | 0 | 0 | 0 | 0 | 0 |
| 2021-22 | 92672 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2022-23 | 89936 | 0 | 0 | 0 | 342 | 0 | 0 |
| 2023-24 | 93184 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2024-25 | 92672 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-26 | 92672 | 0 | 0 | 0 | 0 | 0 | 0 |

Nearest grid points:

| site | km from site | lat | lon |
|---|---|---|---|
| CLN | 0.06 | 40.5765 | -111.6382 |
| JHRV | 1.58 | 43.5854 | -110.8555 |
| GTFM | 1.51 | 43.7946 | -110.9497 |
| STORM | 0.59 | 40.4595 | -106.7404 |
| CABTP | 0.76 | 39.7922 | -105.7723 |
| SCEC2 | 0.9 | 39.6735 | -105.9037 |
| CO070 | 1.47 | 39.5218 | -106.2038 |
| SMASS | 0.99 | 39.1847 | -106.9408 |

## `asnow1h/<CC>z/<season>.csv`

NBM's deterministic snowfall as in asnow, 1 h periods only, from the cycles and at the points asked for
(`research/nbm_points.json` on `main`; `research/PLAN.md` section 10). Metres of snow. Each cycle has its own
folder and none stands in for another. `-missing.csv` counts what is not stored; reruns try it again.

| cycle | season | run-days stored | partial | gaps | rows | requests | GB | no_run | no_file | no_grib | no_record | duplicate | masked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 00z | 2022-23 | 181 | 0 | 0 | 86880 | 8696 | 2.5 | 0 | 0 | 0 | 0 | 0 | 0 |
| 00z | 2023-24 | 182 | 0 | 0 | 87360 | 8736 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 00z | 2024-25 | 181 | 0 | 0 | 86880 | 8688 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 00z | 2025-26 | 181 | 0 | 0 | 86880 | 8688 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 12z | 2022-23 | 181 | 0 | 0 | 86880 | 8688 | 2.5 | 0 | 0 | 0 | 0 | 0 | 0 |
| 12z | 2023-24 | 182 | 0 | 0 | 87360 | 8736 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 12z | 2024-25 | 181 | 0 | 0 | 86880 | 8689 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 12z | 2025-26 | 181 | 0 | 0 | 86880 | 8688 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 18z | 2022-23 | 180 | 0 | 0 | 86400 | 8678 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 18z | 2023-24 | 182 | 0 | 0 | 87360 | 8736 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 18z | 2024-25 | 181 | 0 | 0 | 86880 | 8690 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 18z | 2025-26 | 181 | 0 | 0 | 86880 | 8688 | 2.4 | 0 | 0 | 0 | 0 | 0 | 0 |

| point | km to grid point | lat | lon |
|---|---|---|---|
| CABTP | 0.76 | 39.7922 | -105.7723 |
| CLN | 0.06 | 40.5765 | -111.6382 |
| CLN-STAKE | 0.06 | 40.5765 | -111.6382 |
| CO070 | 1.47 | 39.5218 | -106.2038 |
| GTFM | 1.51 | 43.7946 | -110.9497 |
| JHRV | 1.58 | 43.5854 | -110.8555 |
| R-ABASIN | 0.53 | 39.6313 | -105.8706 |
| R-ALTA | 0.06 | 40.5765 | -111.6382 |
| R-COPPER | 0.48 | 39.4796 | -106.1705 |
| R-HIGHLANDS | 1.34 | 39.1445 | -106.879 |
| R-JACKSON | 1.58 | 43.5854 | -110.8555 |
| R-SNOWBIRD | 1.46 | 40.5738 | -111.6669 |
| R-SNOWMASS | 0.99 | 39.1847 | -106.9408 |
| R-SNOWMASS-PLUME | 1.67 | 39.1847 | -106.9408 |
| R-STEAMBOAT | 0.59 | 40.4595 | -106.7404 |
| R-TARGHEE | 1.51 | 43.7946 | -110.9497 |
| R-WINTERPARK | 0.89 | 39.8801 | -105.7814 |
| SCEC2 | 0.9 | 39.6735 | -105.9037 |
| SMASS | 0.99 | 39.1847 | -106.9408 |
| STORM | 0.59 | 40.4595 | -106.7404 |
