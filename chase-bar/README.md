# When is a storm good enough to spend a chase on? (research/PLAN.md section 35)
- `results.md`: parts 1 to 7, one run at Storm-chaser 33ca344; part 8, the older winters, rerun at 424903a after the reviewer found the observer's evening readings a day early (the first run, at 51c57c8: `older-first-run.md`; same reading). Reading: `research/backtest.md`, "When is a storm good enough to spend a chase on?".
- `after-the-look.py`, `after-the-look.txt`: written after both results; descriptions only. It also holds the six winters played day by day on real forecasts, and the check of which report the observer's day belongs to. Run: `python3 after-the-look.py REPO DATA`.
- **To rebuild,** a folder DATA with: `alta_collins_daily.csv` (`climo` branch, `data/`), `rb_daily.csv` (this branch, `rendezvous-bowl/`), `ensembles/daily/` (this branch), and `USC00420072.csv`, NOAA's Alta observer, 5 MB:
  https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USC00420072.csv (read Dec 26 2026, not kept here).
  Then `python3 research/chase_bar.py score DATA OUT.md --reviewed` and `python3 research/chase_bar.py older DATA --reviewed`. Under a minute.

# The good storm passed over for a bigger one (research/PLAN.md section 37)
- `passed-over.md`: one run at Storm-chaser db0a333. Reading: `research/backtest.md`, "The good storm passed over for a bigger one". `after-passed-over.py`, `.txt`: written after it; descriptions only.
- `reforecast/`: inches of water every 6 hours (54 to 360 h) at six cells (Alta, Jackson, Steamboat, Winter Park, Copper, Snowmass) from NOAA's GEFS version 12 reforecast, 00z, five members, every third run from Dec 11 to Apr 7, 18 winters (2003-04 left out: no Alta snow).
  To rebuild: `python3 research/passed_over.py pull OUT` reads about 41 GB in 25 minutes and keeps 0.9 MB. Needs numpy, requests, eccodes.
- To rerun, the DATA folder above plus `reforecast/` and `storm-ski/storms.csv` (this branch): `python3 research/passed_over.py score DATA OUT.md --reviewed`, half a minute.

# Chase plans counted in good ski days (research/PLAN.md section 40)
- `good-day-plans.txt` (questions 1 to 3, run at b0d61fd) and `cold-calm-plans.txt` (question 4, run at 5a87682; the first run, at 83e8164, had a slip that left "holding out by the flag" empty). Reading: `research/backtest.md`, "Does holding out for a bigger storm get better skiing?".
- `after-cold-calm.py`, `.txt`: written after it; descriptions only: how 20"+ trips skied by stretch of the winter, and waiting until a date with the flag ignored. Run: `python3 after-cold-calm.py REPO/research DATA`.
- `waiting-alone.py`, `.txt`: the same, for every waiting date from Dec 15 to Mar 24 and the date picked from the other winters. Same arguments.
- To rerun, the DATA folder above with this branch's `storm-ski/` and `rendezvous-bowl/` in `ski/`: `python3 research/chase_quality.py score|flag DATA --reviewed`, seconds.

# Do Alta's early-winter storms ski worse? (research/PLAN.md section 43; section 42 in commits up to c785c93)
- `early-winter.txt`: one run at Storm-chaser 6f0cf89. Reading: `research/backtest.md`, "Do Alta's early-winter storms ski worse". `after-early-winter.py`, `.txt`: written after it; descriptions only. Run: `python3 after-early-winter.py REPO/research DATA`.
- `raob-1957-2003.csv.gz`: Salt Lake City's balloon (KSLC, Iowa State), 600 to 760 mb, Dec 10 to Apr 17 of 47 winters; hardly any wind in 1970-71 to 1972-73.
- To rerun, the DATA folder above plus the balloons: unpack that file into `DATA/old-raob/` as one csv, or `python3 research/early_winter.py pull DATA` (five minutes). Then `python3 research/early_winter.py score DATA --reviewed`, seconds.

# Past winters played chase by chase (research/PLAN.md section 48; section 47 in commits up to 8eaaf02)
- `winter-replay.md` and `our-start-vs-plain.md`: one run each at Storm-chaser 8e2522d. `recognize.md`: ten unnamed storms put to ten fresh Claude sessions. Reading: `research/backtest.md`, "Past winters played chase by chase". `after-winter-replay.py`, `.txt`: written after it; descriptions only.
- To rerun, the DATA folder above with this branch's `chase-bar/reforecast` as `reforecast/`, `storm-ski/` and `rendezvous-bowl/`: `python3 research/winter_replay.py score DATA OUT.md --reviewed`, half a minute. For `start`, add `our-start/` and `backtest/obs/` (this branch) and RUNS, a checkout of `runs-2026-27`; seconds.
