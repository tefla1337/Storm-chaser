# Model runs kept for the season (generated)
Written by `.github/workflows/keep_runs.yml` on main. Every `runs/<model>/<stamp>.json` that has
appeared on the `flow` branch since Dec 8 2026, copied here and never pruned: per site and day,
the 10th/50th/90th percentile water and the 700 hPa flow summary for IFS ENS, AIFS ENS, GEFS,
AI GEFS and WeatherNext 2, and the National Blend by site (`runs/nbm/`). File format:
`pipeline/fetch_flow.py` and `pipeline/fetch_nbm.py`. Source: Open-Meteo (CC BY 4.0) and NOAA.
Kept so stated ranges can be checked against what fell; nothing else archives these.
