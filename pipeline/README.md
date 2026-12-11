# Pipeline (phase 2)

Planned: a Python job on GitHub Actions, every 6 hours, that pulls point forecasts for each
site (Open-Meteo ensembles: ECMWF IFS ENS, AIFS ENS, GFS ensemble, AI GFS ensemble,
WeatherNext 2), the Utah Snow Ensemble text product, NWS forecast discussions, avalanche
forecasts and SNOTEL, then computes per-phase metrics (SWE, snow level vs elevation, SLR
estimate, ridge-top wind during heaviest snow) and writes them to `pipeline/data/`.

Scheduled Claude runs read that output plus `playbook/` and write briefs and `live/` logs.

Not built yet: the playbook and case library come first.

## Built so far

**Plume archive** (Dec 11 2026): `.github/workflows/plumes.yml` runs `fetch_plumes.py` every
2 hours and keeps a rolling 7-day archive of University of Utah plume images on the `plumes`
branch (`ens/<run>/<CODE>.png`, `manifest.json`). Sites live in `plumes.json`; RRFS plumes
only for codes added to `rrfs_sites` while something is in short range. Uses no Claude usage.
Read it with `git fetch origin plumes` or the raw files on that branch.
