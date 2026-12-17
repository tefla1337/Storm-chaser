# Pipeline: status

Daily run and the effort ladder: `SCAN.md`. Last reviewed Dec 14 2026.

## Working
| What | How | Notes |
|---|---|---|
| **Daily scan + brief** | Scheduled Claude run ~10 am MT following `SCAN.md`, plus a ~5:17 pm second look after the 12z runs (daily through Jan 3 for practice, then conditional; moved from 3:15 pm Dec 13). Writes `live/briefs/YYYY-MM-DD.md` and a line in `live/radar.md`; daily phone notification. | Built Dec 11; first brief Dec 11 (feeds hadn't run yet at scan time; kicked by hand ~11 am). Format reworked Dec 11. |
| **Lane A: Utah Snow Ensemble plumes**, 9 sites | `.github/workflows/plumes.yml` runs `fetch_plumes.py` hourly at :41 (GitHub drops scheduled runs; was every 2 h until Dec 12); rolling 7 days on the `plumes` branch (`ens/<run>/<CODE>.png`, `manifest.json`). Sites in `plumes.json`. | First run Dec 11 archived 35 images (4 runs). Only 00z runs reliably exist (posted ~11 UTC); 12z sometimes. Images ~0.8 MB / ~3k tokens each. No Claude usage. First scheduled verification Sat Dec 12. |
| **Lane B: Open-Meteo 700 hPa flow table**, IFS ENS + AIFS ENS, 8 sites | `.github/workflows/flow.yml` runs `fetch_flow.py` hourly at :47 (GitHub drops most scheduled runs, so the scan's dispatch and cron-job.org are the reliable triggers); it stores whichever cycle is newest, 00/06/12/18z (checked via Open-Meteo `meta.json`). 00z and 12z have been caught every day since Dec 12; 18z is usually missed. Output on the `flow` branch: `latest/summary.md` (one line per site per day, ~3k tokens), `latest/<CODE>.md` (6-hourly to day 15, ~2.5k tokens), `runs/` (7 days of reduced JSON). Sites and thresholds in `flow.json`. 700 hPa only (Aybars, Dec 11: the JHMR tram top is ~700 hPa; 600 hPa is above the Tetons). | Built Dec 11; first run by hand Dec 11. 6-hourly 700 hPa direction + agreement, wind p10/p50/p90 kt, temp °C, share of members wet. Not totals. No Claude usage. |
| **Utah text products**: Alta-Collins ensemble numbers + Great Salt Lake-effect guidance | Same plume Action runs `fetch_utah_text.py`: `latest/alta.md` (totals by day, wet 6 h steps with SLR and wet-bulb height, day-by-day run-to-run trend), `latest/lake-effect.md`; `text/` keeps 7 days. | Built Dec 11. Alta only (no other site has the text page). Can't separate ECMWF from GEFS (the plume image does), but flags a two-cluster SPLIT from the percentile gaps (gap ratio ≥ 2.5, Dec 12). Totals are cumulative, so a split carries into later days. |
| **Lane B extras**: GEFS, AI GEFS, WeatherNext 2 | Same flow Action; stored in `runs/` on the `flow` branch, not in the tables | Built Dec 11. For trend, agreement and model-trust checks. `latest/trend.md`: per site and day, signal (share of members with measurable water), raw-grid water, change vs the runs 24 h / 48 h earlier, first-guess confidence. Needs a day or two of runs before the Δ columns fill. |
| **Season archive of model runs** | `.github/workflows/keep_runs.yml` runs `keep_runs.py` after each flow run (and every 6 h); copies `flow`'s `runs/` to `runs-<season>` (now `runs-2026-27`) and never prunes | Built Dec 15 (Aybars: keep them, nothing else archives ensemble forecasts for our points). ~0.5 MB a day. Reads the `flow` branch only. Tests: `test_keep_runs.py`. For checking stated ranges against outcomes at season's end. |
| **Research backtest (one-off, not a lane)** | `backtest_fetch.py`, `backtest_score.py`, `blend_archive_fetch.py`, `blend_score.py`, `leadtime_score.py` (question 4, run by hand; no workflow); workflows `research-backtest.yml` and `research-blend.yml` run on push to their own branches and publish to `research-data` | Dec 15. Plan and definitions: `research/PLAN.md`; findings: `research/backtest.md`. `score` commands need `--reviewed`. Not part of the daily scan; nothing here feeds a brief. |
| **Research short-range pull (one-off, not a lane)**: HRRR, RRFS deterministic | `hrrr_archive_fetch.py` (tests `test_hrrr_archive.py`); workflow `research-hrrr.yml` runs on push to `research/hrrr-fetch` when `research/hrrr_run.json` lists jobs, and publishes `hrrr/` and `rrfs_det/` to `research-data`. Points: `research/hrrr_points.json` | Dec 16. `research/PLAN.md` section 6. Fetch only: no observations, no scoring. Leads, the short/long/first24 windows, the 3×3 cell block, gaps and unfinished runs, and the row format: the script's header. |
| **Lane F: observations (SNOTEL)**, 11 stations near the 8 targets | `.github/workflows/obs.yml` runs `fetch_obs.py` at 6:05, 8:05 am and 3:05 pm MT on paper; GitHub fired one of those three a day on Dec 13–14, 6–7 h late, so in practice the morning scan and the afternoon look dispatch it (no external trigger; SNOTEL backfills 10 days, so a late run loses nothing). The scorer runs in the same job; `obs` branch: `latest/obs.md` (depth, new water 24h/72h/7d, temps, daily new water for 10 days), `daily/` 30 days. Stations in `obs.json`. | Built Dec 11. Station depth, not resort base. Aspen uses two proxies. |
| **Lane G: rarity climatology** (Alta-Collins daily since 2004–05 + SNOTEL for every target) | `.github/workflows/climo.yml` runs `build_climo.py` weekly (Mon ~2:37 am MT); `climo` branch: `latest/climo.md` (tiers: notable / rare / very rare for light snow, powder days, cold new snow, cold water, water; 3- and 7-day; season so far), `latest/climo.json`, `data/alta_collins_daily.csv` (cache: past seasons never re-fetched) | Built Dec 11 (seeded from a cloud run). Alta data from alta.com's own season chart (one request per season, 15 s apart). Ski quality first, per Aybars. Read by the scan only at WATCH+. |
| **Pattern discussions**: WPC Extended Forecast Discussion (`PMDEPD`, days 3–7, ~twice daily) and CPC 6–10/8–14 day discussion (`PMDMRD`, ~1 pm MT) | Read directly from the IEM archive (cloud-reachable); IEM keeps the history | Confirmed Dec 11. |
| **Lane D: resort base and % open** | Every scan reads the OpenSnow `snow-report` page (built-in browser) for all ten resorts, plus the two named stakes (Rendezvous Bowl, Steamboat summit), and appends them to `live/reported.csv`; Thursdays the same reads refresh the season note | Every scan since Dec 13 (`SCAN.md`). |
| **NBM by site** (National Blend), 8 sites | Flow Action runs `fetch_nbm.py` on every check (continue-on-error); `flow` branch `latest/nbm.md`: ski mornings (24 h to 6 am MT, lift hours), water, snow, temps, gusts; `runs/nbm/` 7 days | Built Dec 11; tested offline, first live run Dec 11. Open-Meteo forecast API (not reachable from cloud sessions). Snow carries the NBM's own variable ratio (checked on the first live run). Check against the NWS point forecast on the first storms. |
| **NWS point forecast by site**, 8 sites | Flow Action runs `fetch_nws.py` after the NBM on every check (continue-on-error); api.weather.gov `/points` → `/gridpoints/{wfo}/{x},{y}` and its `/forecast`. `flow` branch `latest/nws.md`: per site the office's grid cell and its height, grid issue time (`updateTime`) and our fetch time, STALE flag (`stale_hours` in `flow.json`), 72 h in 6 h steps in MT (sky per 3 h, temp, wind/gust, PoP, QPF, snow, snow level, weather), then the text periods for ~7 days (~17k characters for 8 sites); `runs/nws/` keeps each new grid issue (7 days; archived by `keep_runs.py`); `manifest.json` `nws`. | Built Dec 16 (Aybars, build-hold exception) so chats can answer live questions from the repo (`playbook/method.md`, "Live questions"). An older grid than the stored one (API cache) is not used. Tests: `test_fetch_nws.py`. Not scored. |
| **Lane E: WeatherBell** multi-run and member charts | Daily scan, built-in browser (signed in Dec 11), only when Alta/Jackson has a signal 3–10 days out | Product, model and station codes in `SCAN.md`. ~1.5k tokens per chart. |
| RRFS plumes (short-range trial) | Same Action; `rrfs_sites` = 7 sites (CLN, JHRV, STORM, CABTP, SCEC2, CO070, SMASS), kept 4 days, fetched with no end date (Aybars, Dec 15). Per-site newest run in `manifest.json` `latest_by_site`. | On since Dec 14 (Aybars). ~36 requests for 28 images a day in simulation (hourly checks, ~5 h posting delay). |
| **RRFS save** (NOAA members + Utah plume read), 7 RRFS sites | `.github/workflows/rrfs_save.yml` runs `rrfs_save.py` after every `plumes` run (`workflow_run`), on a cron GitHub fires about once a day here, and on dispatch (date range for backfill; `reopen_gaps` retries old gaps; `reread_unverified` reads again charts stored unverified while their pictures exist); each automatic check takes the runs that started 4 h to 10 days ago and are not done. Writes only `rrfs/` on `runs-<season>`, never pruned. Part A: NOAA's control and members (`rrfs_members` in `plumes.json`), APCP and ASNOW run totals at the leads whose valid hour is 06/07/08/11/12/13Z, read by `.idx` byte range. Part B: the plume's hourly mean and visible member ends, read by pixel (axes by OCR), checked against part A's water; keeps a shrunk 18z picture per site. Row format, window rule, tolerance, final ages: the script's header. | Built Dec 15 (Aybars, build-hold exception); ~420 MB of NOAA downloads a day (measured Dec 14-15). The first automatic run also catches up the previous 10 days (~4 GB, once). Tests: `test_rrfs_save.py` (needs tesseract). Scored by `score_forecasts.py` as RRFS rows (Dec 16; the obs job reads `rrfs/*.csv` from `runs-<season>`; tests `test_rrfs_score.py`). Part H (Dec 16): HRRR's APCP and ASNOW run totals at the same points, read from NOAA by `.idx` byte range (`hrrr_archive_fetch.py`'s reader), only the 06/12/18z leads the scorer's rows use, ~10-20 MB a day; backfill by the same dated dispatch. Tests: `test_hrrr_rows.py`. |
| **Aspen station pages** (Snowmass, Highlands hourly tables) | `.github/workflows/aspen_stations.yml` runs `aspen_stations.py` after every `plumes` run (`workflow_run`), throttled to skip while both pages were saved under 5 h ago (so about four fetches a day at most); crons at 03:23 and 15:23 UTC as a fallback; dispatch (`force` skips the throttle). Writes only `aspen/` on `obs`: monthly CSV per page, one row per printed hour x station group x column, value as printed ("-" = missing), clock as printed (`tz` = `unstated`), `revised.csv`, `log.csv` (ok/failed per fetch, gap lines), raw pages 7 days. A changed layout fails that page alone. Format and rules: the script's header. | Built Dec 16 (Aybars, build-hold exception). The pages hold 25 hours, so one surviving save a day loses nothing. `obs.yml` force-pushes `obs` from its own checkout, so the two workflows share one concurrency group (`obs`) and never overlap; a waiting run of either can be replaced by a newer one of the other (GitHub keeps one pending per group). Raw, unverified, not scored (`IMPROVE.md`, Aspen item). Tests: `test_aspen_stations.py`. |
| **Pipeline tests** | `.github/workflows/tests.yml` runs every `pipeline/test_*.py` from the repo root on each PR and push to main touching `pipeline/**` (or the workflow), and on dispatch; installs pygrib, numpy, Pillow, tesseract; runs all files and names the ones that failed. | Built Dec 17 (`TODO.md` A). No network or secrets. |
| Reading expert inputs | NWS discussions (IEM) and Jim's blog: cloud sessions directly. OpenSnow: built-in browser, signed in. Seth's Weather Report: Claude in Chrome when Colorado has a storm (signed in). Chris Horner: not automated | Run after ~9:30 am MT so posts are out. |

## Works, with caveats
| What | Caveat |
|---|---|
| weather.utah.edu pages | Built-in browser fails to load it; Claude in Chrome works. Cloud sessions: use `pipeline/utah_get.sh <url> [out]`. The site chains to the emSign root, which current trust stores dropped; the script trusts that root for this host only (`pipeline/certs/`). GitHub runners still trust it; if lane A starts failing with certificate errors after a runner update, apply the same fix in `fetch_plumes.py`. |
| WeatherBell | Built-in browser signed in Dec 11 (Chrome also works). Needs the desktop app open. Stations are the nearest WeatherBell has, often valley airports; WeatherBell snow is 10:1: trend and agreement only, not totals. |
| Built-in browser / Chrome generally | Both depend on Aybars's computer and the desktop app or extension being connected; the bridge dropped once on Dec 11. |
| Unattended page fetches (web-fetch agent) | Can stall on a permission prompt nobody answers; prefer the browser or an Action. |
| api.open-meteo.com from cloud sessions | Blocked (403) as of Dec 11; ensemble-api.open-meteo.com works. Anything on the forecast API (e.g. NBM) runs in an Action, not a cloud session. |

## Tested, not built
| What | Finding |
|---|---|
| Lane C: CAIC WRF point text (STEAMBOAT, FWAB, COPPERMTN, WINTERPARK, AHIGHLANDS) | Clean hourly text, 2 km. Cheap Action. Low priority (Tier 3); biases unknown. The resort points cover it; no pass points (Aybars, Dec 11). |
| WeatherBell ECMWF ENS 500 hPa anomaly, 3–4 frames (D+3/5/7/10) at WATCH | Proposed Dec 11 for ridge/trough timing; never built or read. |

## Dropped
- Synoptic / MesoWest API for Alta-Collins (checked Dec 11): the free Open Access tier now needs a
  .edu address; otherwise it's a 14-day trial, then paid. Instead the scan reads Alta-Collins from
  OpenSnow's `weather-stations` page (last 12 h and 12–24 h) each storm morning (`SCAN.md`).

## Not started
- BTAC Rendezvous Bowl record (1974–) for Jackson inches: the Snowpack Tracker is a Bokeh server app (data over a websocket, no plain endpoint); the archive's historical-data form is multi-step (Data Details → date → station area) and can give, per calendar date or date range, every year's new snow at every Teton station. Pullable with the built-in browser one season-window at a time, or ask BTAC for a CSV. Not done (Dec 11).
  Other resorts' histories (checked Dec 11): no daily record worth pulling. JHMR's own daily numbers *are*
  BTAC's Raymer and Rendezvous Bowl plots; OnTheSnow has only monthly and season totals for JHMR, Snowbird
  and Winter Park, with gaps; Snowstash's daily reports start in 2025. Alta stays the only resort daily
  record; SNOTEL covers the rest.

**Snow score (Dec 14):** `score_forecasts.py` scores snow against each resort's own report
(`live/reported.csv`, appended by the scan; what each number measures: `obs.json` "reports") and keeps water at
SNOTEL as the diagnostic. Where the scored stake reports its own water (Jackson's Rendezvous Bowl, from the
avalanche center's 5AM–5AM sheet) it also scores water at that stake for the same mornings and shows the
called and observed snow-to-water ratios (descriptive; it names no cause). Tests: `python3 pipeline/test_snow_scoring.py`.
Each row's method version and writer (Dec 17; `SCAN.md` "Method version") ride onto both ledgers, and the snow
section counts rows by each. Tests: `python3 pipeline/test_forecast_labels.py`.

**External trigger (Dec 12; widened Dec 17):** GitHub fires few scheduled runs on this repo (Dec 14-17: `flow` 6
of ~72 hourly crons, `obs` 5 of 9), so cron-job.org (Aybars's account) dispatches the jobs that matter, on top of
GitHub's own schedules and the scan's dispatch: `flow` hourly at :17 UTC, `plumes` hourly at :11 UTC, `obs` at
13:05, 15:05 and 22:05 UTC (its own clock), and `freshness` at 04:40 and 16:40 UTC. `keep_runs`, `rrfs_save` and
`aspen_stations` follow by `workflow_run`; `climo` is weekly and its cron has fired. Each cron-job.org job emails
Aybars if its dispatch fails (twice running for the hourly ones). Fine-grained token (Storm-chaser only, Actions
read/write) expires Dec 12 2027; it lives only in cron-job.org.
**How to tell a job has stopped:** the `Data freshness check` workflow (`check_freshness.py`) fails, with
GitHub's failed-run email, when `flow` or `plumes` got fewer than 6 dispatches in 12 h (the timer has stopped;
the scan alone gives 2-3 a day), or when a job's own last publish is older than 14 h (`flow`, `plumes`) or 26 h
(`obs`). Each cron-job.org job's History page shows every dispatch and GitHub's answer (204 = accepted).

**Data-branch guard (Dec 14):** `flow`, `obs`, `plumes` and `climo` are each one force-pushed commit, rebuilt from
a checkout of the branch. `checkout_branch.sh` does that checkout: it starts an empty branch only when the remote
says the branch doesn't exist, and fails the job on any other error so a failed read can't be published over
the data. Tests: `python3 pipeline/test_audit_fixes.py` (guard section).

**Storm archive (Dec 14):** `archive_storms.py`, run at the end of the `plumes` workflow, copies the plumes and
model run files for storms with a `live/` log to a `storms-<season>` branch that is never pruned (which runs,
and why: the script's header; settings: `plumes.json` "storm_archive"). Tests: `python3 pipeline/test_archive_storms.py`.

**Forecast scorecard (Dec 12; reworked Dec 13 after the audit):** the brief logs each site amount with a real
signal to `live/forecasts.csv` and, at issue, runs `issue_record.py`, which writes `live/briefs/<date>.inputs.json`
(issue instant, model cycles, the NBM snapshot it read, SNOTEL stations, `main` SHA). `score_forecasts.py` runs
in the obs workflow (no Claude usage) and scores each ended window against SNOTEL water at those stations and
against that NBM snapshot summed over the same calendar days, into the obs branch's `latest/scorecard.md`
(range hit, width, interval score, bias, us vs NBM on matched windows, by confidence, lead and site;
unscorable rows with reasons; storms with no forecast logged). Every score goes into the append-only
`scores/ledger.csv`, so it outlives the 30-day snapshots. Written verifications stay for WATCH+ storms. RRFS rows (Dec 16) are built by the scorer from the RRFS save and sit in their own table and subsection (single days, not storm windows), ledgered in `scores/rrfs_ledger.csv`; rule in the script's header. HRRR rows (Dec 16) are built the same way on the same runs and windows, with the Blend's water and the system's single-day call paired with RRFS on the same site-days (`scores/hrrr_ledger.csv`, `scores/blend_day_ledger.csv`; same header).
