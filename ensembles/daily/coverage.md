# Ensembles day by day: coverage

Counts only; no amount is shown. Rules: `research/PLAN.md` section 21. Script: `research/plume15.py`.

| Winter | Ensemble | Runs due | Read | Rows (run x place x day x read) | Rows with a blank member |
|---|---|---|---|---|---|
| 2020-21 | European | 140 | 140 | 7280 | 0 |
| 2021-22 | European | 140 | 140 | 7280 | 0 |
| 2022-23 | European | 140 | 140 | 7280 | 0 |
| 2023-24 | European | 141 | 141 | 7332 | 0 |
| 2024-25 | European | 140 | 140 | 7280 | 0 |
| 2025-26 | European | 140 | 140 | 7280 | 0 |
| 2026-27 (to Dec 23) | European | 53 | 53 | 2756 | 0 |
| 2020-21 | American | 140 | 140 | 7280 | 0 |
| 2021-22 | American | 140 | 140 | 7280 | 0 |
| 2022-23 | American | 140 | 140 | 7280 | 0 |
| 2023-24 | American | 141 | 141 | 7332 | 0 |
| 2024-25 | American | 140 | 140 | 7280 | 0 |
| 2025-26 | American | 140 | 140 | 7280 | 0 |
| 2026-27 (to Dec 23) | American | 53 | 53 | 2756 | 0 |
| 2025-26 | European AI | 140 | 140 | 7280 | 0 |
| 2026-27 (to Dec 23) | European AI | 53 | 53 | 2756 | 0 |

**Kept:** Alta and Jackson only, water by gauge day 1 to 13, every member, at the chart's cell and at the gauge. **To rebuild** or add a place: `research/plume15.py pull OUT` on `main` (needs numpy, xarray, zarr, icechunk; no key; reads about 7 GB from dynamical.org in about 3 minutes, nothing big is stored). Places, cells and days are the constants at its top.
