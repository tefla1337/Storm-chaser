# When is a storm good enough to spend a chase on? (research/PLAN.md section 35)
- `results.md`: parts 1 to 7, one run at Storm-chaser 33ca344; part 8, the older winters, rerun at 424903a after the reviewer found the observer's evening readings a day early (the first run, at 51c57c8: `older-first-run.md`; same reading). Reading: `research/backtest.md`, "When is a storm good enough to spend a chase on?".
- `after-the-look.py`, `after-the-look.txt`: written after both results; descriptions only. It also holds the six winters played day by day on real forecasts, and the check of which report the observer's day belongs to. Run: `python3 after-the-look.py REPO DATA`.
- **To rebuild,** a folder DATA with: `alta_collins_daily.csv` (`climo` branch, `data/`), `rb_daily.csv` (this branch, `rendezvous-bowl/`), `ensembles/daily/` (this branch), and `USC00420072.csv`, NOAA's Alta observer, 5 MB:
  https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USC00420072.csv (read Dec 26 2026, not kept here).
  Then `python3 research/chase_bar.py score DATA OUT.md --reviewed` and `python3 research/chase_bar.py older DATA --reviewed`. Under a minute.
