# colorado-misses: does our snow number miss in a steady way at the Colorado resorts?

Rules `research/PLAN.md` section 76; the reading `research/backtest.md`, "Does our snow number miss in a steady way at the Colorado resorts?". Made Dec 28 2026.

| File | What |
|---|---|
| `near.md`, `near.csv` | the next morning, and two to four mornings out: the level, the kinds of storm, checks, fixes; every slice's row in the csv |
| `far.md`, `far.csv` | three to eight mornings out, with the 15 older winters and the gauges |
| `regrade.md` | what mending would have done to the same past mornings, and the exact proposal winter by winter |
| `one-run-or-average.md` | Winter Park's east-side mornings by the control run's wind and the ensemble average's, and the cut as proposed |
| `gefs-average.csv.gz` | that average wind, 700 mb over Steamboat, for the 405 past runs and hours used (NOAA; `colorado_wind.py pull`) |
| `check-acd6aa2.md` | the last review, by the Alta and Jackson thread's reviewer: what holds, why the proposal shrank to Winter Park, words to mend |
| `nbm-version.md` | this fall's NBM (v5) beside the American ensemble; forecasts only |
| `tries.md` | what the tests can see, on invented reports |
| `first-working/` | the three pages as first worked out, before five slips were mended |
| `fall-2026/` | the raw ensembles at five Colorado points for the 38 runs of 00z Nov 17 to Dec 27 2026 that Utah's level was measured on; forecasts only (dynamical.org) |

Totals, shares and ratios only: no date, no single report. Made from the resorts' own reports, a private file (`private/resort_daily_snow.csv`), this branch's `blend/`, `hrrr/`, `alta-or-home/`, `storm-ski/` and `backtest/obs/`.

To make them again, from a clone of main with this branch checked out at DATA and `runs-2026-27` at RUNS (about a minute each):

    python3 research/colorado_near.py    read DATA private/resort_daily_snow.csv near.md --reviewed
    python3 research/colorado_far.py     read DATA private/resort_daily_snow.csv far.md --reviewed
    python3 research/colorado_regrade.py read DATA private/resort_daily_snow.csv regrade.md --reviewed
    python3 research/colorado_v5.py      DATA RUNS DATA/colorado-misses/fall-2026
    python3 research/colorado_wind.py    read DATA private/resort_daily_snow.csv DATA/colorado-misses/gefs-average.csv.gz one-run-or-average.md --reviewed
    python3 research/colorado_wind.py    now  DATA DATA/colorado-misses/fall-2026
