# Where our snow number starts (PLAN section 41)

Rules `research/PLAN.md` section 41, code `research/our_start.py`, reading `research/backtest.md` "Where our snow number starts", all on main.

- `<season>-ecmwf.csv.gz`, `<season>-gefs.csv.gz`: every member of the 00z European and American ensembles (dynamical.org), Nov 14 to Apr 2 of six winters and Nov 17 to Dec 26 2026.
  One row a run, place, report morning (2 to 9 after the run's date) and quantity. `water`: raw inches at the chart's cell. `chart`: the 15-day chart's snow before its water factor. `utah`: raw water around the point times Utah's ratio, before its level. `warm`: water times the temperature 400 m above the stake, C.
  `CLN` Alta 4 am to 4 am MST; `JHRV` Rendezvous Bowl 11 am to 11 am; `JHRV5` the same place 5 am to 5 am. Forecasts only.
- `score.md`: the one run, Dec 26 2026. `after.md`: Alta by temperature, written after it.
- `levels.py`, `fit.py`, `look.py`: how the snow ratio was fitted on the fields the archives hold (run in that order in an empty folder).

Rebuild: `python3 research/our_start.py pull OUT` (about 10 minutes, reads some 20 GB, stores 12 MB).

## far/ and chart-level.md (PLAN section 42)
- `far/<season>-<family>.csv.gz`: the same rows for report mornings 10 to 14. The American's snow ratio at Alta steps down about 5% after hour 240 (its ground is coarser there).
- `chart-level.md`: the 15-day chart's ranges at the gauge's level and at Utah's, run once Dec 26 2026.

Rebuild: `python3 research/chart_level.py pull OUT/far` (about 10 minutes).
- `our-range.md`, `our-range-after.md`: PLAN section 44, our own ranges and odds on the same past forecasts (`research/our_range.py score` and `after`).

## jackson-*.md (PLAN section 45)
The 15-day chart's Jackson water raised from the Teton Pass gauge to Rendezvous Bowl, on the rows above. `jackson-bowl.md`: the one run, Dec 26 2026. `jackson-by-temperature.md`: written after it. `jackson-headline.md`: beside the resort's own number, shares only. Code: `research/jackson_bowl.py` on main.

## big-odds.md, big-odds-after.md and older/ (PLAN section 46)
Do our odds of a big storm run short? `big-odds.md`: the one run, Dec 26 2026. `big-odds-after.md`: written after it.
- `older/<winter>.csv.gz`: forecast temperature (850 to 500 mb layer, K) and 500 mb wind (m/s) at both places, hours 72 to 240 by 12, for five members of NOAA's 2000 to 2019 reforecast, every third run Dec 11 to Apr 7 with 1/4" or more of raw water coming.
  They go with the water in `chase-bar/reforecast/`. 2000-01 to 2018-19 less 2003-04; one run missing (Feb 27 2002). Forecasts only.

Rebuild: `python3 research/big_odds.py pull chase-bar/reforecast OUT` (reads some 55 GB, stores 0.5 MB).

## regrade.md (PLAN section 51)
The same past storms on every version of our computed storm total. `regrade.md`: the one run, Dec 26 2026, at main-repo commit a697e8f. Reading: `research/backtest.md` "Past storms on each version of our method". This winter's rows here aren't used.

Rebuild: `python3 research/regrade.py run DATA OUT.md --reviewed` (DATA: a checkout of this branch).

## far-inches-and-words.md (PLAN section 69)
Alta's and Jackson's inches ten to fourteen mornings out beside "snowier", "about usual" and "quieter than usual", on the rows above. The one run, Dec 27 2026, at main-repo commit b67cb67. `far/`'s American rows carry the wrong ground past hour 240 at Alta (its snow ratio 1 to 5% low); the script lifts them, the files are as pulled.

Rebuild: `python3 research/far_utah_wyoming.py score DATA OUT.md --reviewed` (seconds; needs `ensembles/daily/`, `backtest/obs/`, `rendezvous-bowl/` too).

## far-lean.md (PLAN section 71)
Alta and Jackson ten to fourteen mornings out: whether a stretch leans early or late, and whether "snowier" or "quieter" holds when only one ensemble says it, on the same rows. The one run, Dec 27 2026, at main-repo commit fa2d5c1. Totals and shares only.

Rebuild: `python3 research/far_lean.py score DATA OUT.md --reviewed` (seconds; the same folders as section 69).
