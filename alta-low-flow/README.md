# Alta's water in northwest wind (research/PLAN.md section 26)
- `reforecast.csv`: one row a day, Nov 15 to Apr 15, 2004-05 to 2018-19: NOAA GEFSv12 reforecast (public), control, 00z run. p12 to p30: mm in the 6 h from that hour, four points around the Collins stake; n12 to n30: the nearest point; u, v (m/s) and t (C) at 700 mb. 2,282 of 2,283 days: NOAA has no v wind file for Feb 6 2006. Written by `pipeline/alta_low_flow_fetch.py`.
- `snowbird_daily.csv`: SNOTEL 766 (USDA NRCS), accumulated precipitation in inches, stamped at the day's end.
- `counts.md`: days and storms per cell, and the rules tried on invented falls. Nothing here compares a forecast with the stake.
- `score.md`: the one scoring (Storm-chaser d0753a3), rerun identical. Reading: `research/backtest.md`, "Does the water run short at Alta in northwest wind?".
- `stress.py`, `stress.txt`, `recount.py`: written after the result, to try to break it; descriptions only.
