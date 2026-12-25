# Model runs kept for the season (generated)
Written by `.github/workflows/keep_runs.yml` on main. Every `runs/<model>/<stamp>.json` that has
appeared on the `flow` branch since Dec 8 2026, copied here and never pruned: per site and day,
the 10th/50th/90th percentile water and the 700 hPa flow summary for IFS ENS, AIFS ENS, GEFS,
AI GEFS and WeatherNext 2, and the National Blend by site (`runs/nbm/`), and the big day watch's daily values (`runs/bigday/`,
`pipeline/bigday_flag.py`). File format:
`pipeline/fetch_flow.py` and `pipeline/fetch_nbm.py`. Source: Open-Meteo (CC BY 4.0) and NOAA.
`utah/alta/<run>.json`: the University of Utah Snow Ensemble's numbers for Alta-Collins, every run that
has been on the `plumes` branch since this copy began (Dec 2026; plumes keeps 7 days), first copy kept, never
replaced (`pipeline/keep_runs.py`; format `pipeline/fetch_utah_text.py`). Source: University of Utah
Weather Center (weather.utah.edu).
`utah/<name>-png/<run>.png`: the same ensemble's plume picture for Alta-Collins (`alta`) and six Jackson
and Colorado sites (lowercase plume code), shrunk to 64 colours, first copy kept (`pipeline/keep_runs.py`).
`utah/<name>-fam/<run>.json`: its GEFS and ECMWF family means read by pixel from the original picture,
first reading kept, a refused one tried again by a newer reader, unverified (`pipeline/utah_fam_read.py`).
`utah/<name>-lines/<run>.json`: the steps where those two lines cover each other, read a second time; not scored.
`snow15/<model>/<run>.json`: every ensemble member's running snow total for 15 days at Alta and Jackson, as in the app's
chart, and the European deterministic run's, first copy kept (`pipeline/keep_runs.py`). Source: Open-Meteo (CC BY 4.0).
`obs/`: the score ledgers and Aspen station tables of the `obs` branch, copied at most once a day; older copies are in
this branch's history (`pipeline/keep_scores.py`; restoring: `pipeline/README.md`, "Data-branch guard").
Kept so stated ranges can be checked against what fell; nothing else archives these.
