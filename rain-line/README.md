# HRRR against RRFS on the rain/snow line
Rules `research/PLAN.md` section 92 on main, reading in `research/backtest.md`, code `research/rain_line.py`. Pulled and scored Dec 29 2026.
- `result.md`: the scorer's whole page.
- `rain-line-data.tar.gz`: what it read, for a rerun without the 5 GB pull. Unpack to a folder and run `rain_line.py score <folder> --reviewed`.
  Airport reports and balloons from Iowa State's archive (rain, snow or neither by the hour; no amounts), and each model's highest freezing level and rain and snow flags at those places. No water or snow amounts.
