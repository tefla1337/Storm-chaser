# Open-Meteo's single runs against ECMWF's own files

Six gauges, every 3-hour step to hour 144 and 6-hour step to hour 240. No gauge was read. Rules: research/PLAN.md section 32.

| Run | ECMWF's grid | Correlation by hours shifted: -3, -1, +0, +1, +3 | Water, all places: file / service | Passes |
|---|---|---|---|---|
| 2025-01-15 00z, one point | 0.25 | 0.736, 0.879, 0.898, 0.873, 0.695 | 2.05" / 2.22" | **no** |
| 2025-01-15 00z, nine points around (the run before it: 0.875) | 0.25 | 0.782, 0.927, 0.963, 0.942, 0.776 | 2.05" / 2.07" | yes |
| 2025-03-05 18z | 0.25 | 0.746, 0.919, 0.951, 0.931, 0.761 | 3.93" / 4.48" | yes |
| 2026-01-06 12z | 0.25 | 0.669, 0.919, 0.940, 0.898, 0.667 | 3.14" / 3.28" | yes |
| 2026-02-10 06z, one point | 0.25 | 0.528, 0.789, 0.800, 0.732, 0.479 | 3.71" / 4.15" | **no** |
| 2026-02-10 06z, nine points around (the run before it: 0.758) | 0.25 | 0.606, 0.904, 0.944, 0.881, 0.619 | 3.71" / 3.88" | yes |
| 2026-12-14 06z | 0.1 | 0.587, 0.925, 0.984, 0.911, 0.557 | 3.16" / 3.11" | yes |
