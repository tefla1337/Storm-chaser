# RRFS deterministic archive pull at points (forecast numbers only)

Written by `pipeline/hrrr_archive_fetch.py` (branch `research/hrrr-fetch`) for `research/PLAN.md`
section 6. Forecasts only: no observations, nothing compared with what fell. Row format, stored
leads, the short/long/first24 window definitions, header checks, the gap and unfinished rules
and the 3x3 cell block: the script's header. Points and their sources: `research/hrrr_points.json`;
cells (nearest = 0,0), distances and model terrain: `points-<label>.csv` here; nine cells per point:
`<label>-block.csv`. An unfinished run is not stored and not a gap: rerun the job to fetch it.

| file | runs stored | partial | gap | unfinished | requests | GB |
|---|---|---|---|---|---|---|
| ops-2026-27 | 150 | 0 | 0 | 0 | 3151 | 0.83 |
| retro-2024 | 62 | 0 | 2 | 0 | 1313 | 0.50 |
