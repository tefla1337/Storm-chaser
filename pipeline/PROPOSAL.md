# Pipeline proposal (draft, Dec 11 2026)

For discussion with Aybars. Nothing here is built except where marked **live**. Status: `README.md`. Principle (agreed):
data depth scales with how close and how compelling a storm is, and with its tier.

## Lanes

| Lane | Source | How it's pulled | What it's for | Status |
|---|---|---|---|---|
| A | Utah Snow Ensemble plumes, 9 sites | GitHub Action, every 2 h, rolling 7 days (`plumes` branch) | Downscaled site totals, SLR, wet-bulb, spread and clusters | **live** |
| A | RRFS ensemble plumes | Same Action; codes added to `plumes.json` only while a storm is within ~60 h | Short-range totals and timing | **live** (off by default) |
| B | Open-Meteo IFS ENS + AIFS ENS | GitHub Action after 00z/12z; reduce to a small per-site table (`flow` branch) | 6-hourly 700 hPa wind, direction, temperature by percentile: flow, wind during the heaviest snow (P6), phases, agreement. Not totals. | **live** (Dec 11) |
| A | Utah text: Alta-Collins ensemble numbers, lake-effect guidance | Same Action as the plumes | Numbers for Alta (trend, live logs), lake-effect probability (P4) | **live** (Dec 11) |
| F | SNOTEL observations, 11 stations | GitHub Action 3x daily (`obs` branch) | Recent snow and water (P7 base building), verification, season note | **live** (Dec 11) |
| — | WPC extended (`PMDEPD`) and CPC 6–10/8–14 day (`PMDMRD`) discussions | Read directly from the IEM archive | Big-picture pattern for the 5–14 day window | **live** (Dec 11) |
| C | CAIC WRF point text (Colorado sites) | GitHub Action, keep the latest file per site | 2 km hourly timing, wet-bulb, surface wind at Colorado resorts | proposed; biases unknown |
| D | Resort reports (base depth, open terrain) | Claude read of OpenSnow snow-report pages, or the resort site | Base depth at the resort, not SNOTEL | proposed |
| E | WeatherBell: AIFS ENS and ECMWF ENS "Multi-run Total Snow" and "Member View" | Claude in Chrome, only when a target has a storm 3–10 days out | Run-to-run trend in one image; member clusters. Not totals (10:1, ~25 km). | proposed |
| E | WeatherBell: ECMWF ENS 500 hPa anomaly, 3–4 frames (D+3/5/7/10) | Claude in Chrome, WATCH only | Ridge/trough timing; "dry from day X" (P7), cold change (P8) | proposed |
| — | OpenSnow posts, NWS discussions, Jim's blog | Claude reads, after ~9:30 am MT | Expert inputs (unchanged) | running by hand |

Lanes A–C run in GitHub Actions: no Claude usage and no dependence on Aybars's computer. Lanes D–E
need his computer awake with Chrome (or the desktop app) signed in.

## Effort ladder (per target, per run)
| Radar state | Read |
|---|---|
| Every day (scan, Dec 11) | Lane B trend + summary, obs, Alta numbers, NWS AFDs (SLC, RIW, BOU, GJT), WPC/CPC discussions, OpenSnow posts, Jim if new, Alta + Jackson plumes. See `SCAN.md`. |
| Dry for the period | Nothing more. |
| Storm signal 5–10 days out | + Colorado plumes for sites with a signal within 5 days, + lane E multi-run trend (AIFS + ECMWF ENS) |
| WATCH (4–6 days) or Tier 1 possibility | + lane E member view and 500 hPa frames, + lake effect (Utah) |
| COMMIT (2–3 days) | + RRFS plumes on, + lane C (Colorado), + resort base, + all expert posts |
| EXECUTE (0–1 day) | + avalanche center (one line per zone; also at COMMIT), lift ops and terrain-opening notes; roads (UDOT / CDOT / WYDOT) only once a chase is confirmed and we're driving |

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
4. Brief format (separate to-do).
