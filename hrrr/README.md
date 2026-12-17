# HRRR archive pull at points (forecast numbers only)

Written by `pipeline/hrrr_archive_fetch.py` (branch `research/hrrr-fetch`) for `research/PLAN.md`
section 6. Forecasts only: no observations, nothing compared with what fell. Row format, stored
leads, the short/long/first24 window definitions, header checks, the gap and unfinished rules
and the 3x3 cell block: the script's header. Points and their sources: `research/hrrr_points.json`;
cells (nearest = 0,0), distances and model terrain: `points-<label>.csv` here; nine cells per point:
`<label>-block.csv`. An unfinished run is not stored and not a gap: rerun the job to fetch it.

| file | runs stored | partial | gap | unfinished | requests | GB |
|---|---|---|---|---|---|---|
| 2020-21 | 299 | 0 | 0 | 0 | 6277 | 3.11 |
| 2021-22 | 362 | 0 | 0 | 0 | 7603 | 3.72 |
| 2022-23 | 362 | 0 | 0 | 0 | 7605 | 4.06 |
| 2023-24-18z | 7 | 0 | 0 | 0 | 127 | 0.07 |
| 2023-24 | 364 | 0 | 0 | 0 | 7645 | 3.82 |
| 2024-25 | 362 | 0 | 0 | 0 | 7603 | 3.73 |
| 2025-26 | 362 | 0 | 0 | 0 | 7603 | 3.65 |
