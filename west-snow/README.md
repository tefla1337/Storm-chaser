# west-snow: the one try at correcting the Total snow map (main: research/PLAN.md section 39, research/backtest.md, research/west_correction.py)

Scored once, Dec 26 2026: 17 of 18 marks met, so no. `results.md` is the whole reading, `checks.md` the clocks and snow ratios.

| File | What it holds |
|---|---|
| `resort_water.csv.gz` | the European 9 km run's own snow water at the ten resorts, by half day, five winters (first 12 hours of each run) |
| `ec_ratio.csv.gz`, `gfs_ratio.csv.gz` | resort, time, Utah's and Kuchera's ratio at the stake, then both 1,640 ft lower; every 6 h |
| `sntl.npz`, `sntl.json` | 840 mountain gauges, water since October 1 at the start of each day, Oct 31 2021 to Dec 22 2026 |
| `model_winters.npz` | the run's water (TP) and snow water (SF), mm, Nov 1 to Apr 30 (2026: to Dec 22), rows 567 to 839 and columns 3336 to 3670 of NCAR's grid (`grid.npz`) |
| `W_built_2021_2023.npz` | PRISM's water over the run's, 0.025 degree, winters 2021-22 to 2023-24 |
| `model_z.npy` | the run's own ground, m |
| `stn_*.csv.gz` | the stations PRISM used each November |
| `pull_*.py` | the downloads, run in one folder; the raw files (700 MB of daily water, 250 MB of PRISM) come back in about 15 minutes and are not kept |

To run the score again: the six pulls, PRISM's months included, then `west_correction.py score` with research-data `single-run-snow/` and the two private report files.

Sources: ECMWF operational analysis and forecasts, NCAR GDEX d113001 (CC BY 4.0). PRISM Group, Oregon State University, https://prism.oregonstate.edu, accessed Dec 26 2026. USDA NRCS snow telemetry (AWDB). Upper air by way of Open-Meteo (ECMWF, NOAA GFS).
No resort report is in here.
