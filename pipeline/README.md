# Pipeline (phase 2)

Planned: a Python job on GitHub Actions, every 6 hours, that pulls point forecasts for each
site (Open-Meteo ensembles: ECMWF IFS ENS, AIFS ENS, GFS ensemble, AI GFS ensemble,
WeatherNext 2), the Utah Snow Ensemble text product, NWS forecast discussions, avalanche
forecasts and SNOTEL, then computes per-phase metrics (SWE, snow level vs elevation, SLR
estimate, ridge-top wind during heaviest snow) and writes them to `pipeline/data/`.

Scheduled Claude runs read that output plus `playbook/` and write briefs and `live/` logs.

Not built yet: the playbook and case library come first.
