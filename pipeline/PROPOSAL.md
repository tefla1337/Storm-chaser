# Pipeline proposal (draft, Dec 11 2026)

For discussion with Aybars. Nothing here is built except where marked **live**. Status: `README.md`. Principle (agreed):
data depth scales with how close and how compelling a storm is, and with its tier.

## Lanes

| Lane | Source | How it's pulled | What it's for | Status |
|---|---|---|---|---|
| A | Utah Snow Ensemble plumes, 9 sites | GitHub Action, hourly checks, rolling 7 days (`plumes` branch) | Downscaled site totals, SLR, wet-bulb, spread and clusters | **live** |
| A | RRFS ensemble plumes | Same Action; `rrfs_sites` on for 7 sites during the [short-range trial](SCAN.md#short-range-guidance-trial) (Aybars, Dec 14), kept 4 days | Short-range timing, spread and totals (60 h) | **live** (trial, to Jan 3) |
| B | Open-Meteo IFS ENS + AIFS ENS | GitHub Action checks hourly for 00/06/12/18z cycles and reduces to a small per-site table (`flow` branch) | 6-hourly 700 hPa wind, direction, temperature by percentile: flow, wind during the heaviest snow (P6), phases, agreement. Not totals. | **live** (Dec 11) |
| A | Utah text: Alta-Collins ensemble numbers, lake-effect guidance | Same Action as the plumes | Numbers for Alta (trend, live logs), lake-effect probability (P4) | **live** (Dec 11) |
| F | SNOTEL observations, 11 stations | GitHub Action 3x daily (`obs` branch) | Recent snow and water (P7 base building), verification, season note | **live** (Dec 11) |
| F | Alta-Collins (and Jackson mountain stations) | Scan reads OpenSnow's `weather-stations` page each storm morning; Synoptic API dropped (paid or .edu only, Dec 11) | The plots Alta and Jackson forecasts verify on | **live** (Dec 11) |
| B | NBM by site (Open-Meteo `ncep_nbm_conus`) | Flow Action, every check (`fetch_nbm.py`, `latest/nbm.md`) | The baseline the NWS and forecasters adjust from; ski-morning water | **live** (Dec 11; first real run pending) |
| — | WPC extended (`PMDEPD`) and CPC 6–10/8–14 day (`PMDMRD`) discussions | Read directly from the IEM archive | Big-picture pattern for the 5–14 day window | **live** (Dec 11) |
| C | CAIC WRF point text (Colorado sites) | GitHub Action, keep the latest file per site | 2 km hourly timing, wet-bulb, surface wind at Colorado resorts | proposed; biases unknown |
| D | Resort reports (base depth, open terrain) | Claude read of OpenSnow snow-report pages, or the resort site | Base depth at the resort, not SNOTEL | **live** (in `SCAN.md`) |
| — | Seth's Weather Report (Facebook) | Claude in Chrome, Aybars's account; newest 1–2 posts when Colorado has a storm | Colorado local read; scored through `live/` calls | **live** (Dec 11) |
| E | WeatherBell: AIFS ENS and ECMWF ENS "Multi-run Total QPF" and "Member View" | Built-in browser (signed in Dec 11), only when Alta or Jackson has a storm 3–10 days out; member view at WATCH | Run-to-run trend in one image; member clusters. QPF, not WeatherBell snow (10:1). Codes in `SCAN.md`. | **live** (Dec 11) |
| E | WeatherBell: ECMWF ENS 500 hPa anomaly, 3–4 frames (D+3/5/7/10) | Built-in browser, WATCH only | Ridge/trough timing; "dry from day X" (P7), cold change (P8) | proposed |
| — | OpenSnow posts, NWS discussions, Jim's blog | Claude reads, after ~9:30 am MT | Expert inputs (unchanged) | running by hand |

Lanes A–C and F run in GitHub Actions: no Claude usage and no dependence on Aybars's computer. Lanes
D–E need his computer awake with the desktop app open (built-in browser, signed in).

## Effort ladder (per target, per run)
| Radar state | Read |
|---|---|
| Every day (scan, Dec 11) | Lane B trend + summary, NBM, obs, Alta numbers, NWS AFDs (SLC, RIW, BOU, GJT), WPC/CPC discussions, OpenSnow posts, Jim if new, Alta + Jackson plumes. See `SCAN.md`. |
| Dry for the period | Nothing more. |
| Storm signal 3–10 days out | + Colorado plumes for sites with a signal within 5 days, + lane E multi-run QPF (AIFS + ECMWF ENS) at Alta/Jackson, + Seth's posts for Colorado |
| WATCH (4–6 days) or Tier 1 possibility | + lane E member view and 500 hPa frames, + lake effect (Utah) |
| COMMIT (2–3 days) | + resort base, all expert posts, avalanche centers (one line per zone). Short-range trial (RRFS ensemble, HRRR) for covered phases per `SCAN.md`. Lane C remains proposed. |
| EXECUTE (0–1 day) | + avalanche center (one line per zone; also at COMMIT), lift ops and terrain-opening notes; Colorado day-before trial at both scheduled looks; recheck timing with observations; roads only once a chase is confirmed (`SCAN.md`: COMMIT and departure morning) |

## Rough Claude usage per daily run (estimates)
- Fixed: reading the playbook and the latest live logs.
- Utah plume images: ~3k tokens each at full size (1984×1962); cropping to the panels we read would
  roughly halve that. Quiet day: 2–3 sites; busy day: all 9.
- WeatherBell meteogram: ~1k tokens each (984×808 image). Lane B/C tables: a few hundred tokens per site once reduced.
- Browser steps (navigation, screenshots) cost more than the data. Batch everything into one run.

## Open questions for Aybars
1. ~~Repo private?~~ **Decided Dec 11: stays public.** Rolling ~7-day archives of some products are
   fine for personal use; keep longer only what a comparison or case needs. WeatherBell images, if
   archived, go on their own branch with a source/personal-use note. If a provider ever asks, comply.
2. ~~Lane B levels~~ **Decided Dec 11:** 700 hPa only (the JHMR tram top is ~700 hPa; 600 hPa is above the Tetons; point 500 hPa is weak for pattern).
3. ~~Lane C passes~~ **Decided Dec 11:** no; the resort points (WINTERPARK, COPPERMTN, FWAB, AHIGHLANDS, STEAMBOAT) cover it. Lane C is low priority.
4. ~~Brief format~~ **Done Dec 11** (`SCAN.md` §3).
5. ~~Build order~~ **Decided Dec 11:** NBM per site and WeatherBell trend reads now (ahead of the Dec
   18–23 window); Alta-Collins from OpenSnow's station page (Synoptic is paid or .edu only); Seth's posts via the signed-in
   browser; lane C and the rarity score later.
