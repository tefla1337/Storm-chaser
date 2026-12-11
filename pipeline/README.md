# Pipeline: status

Plan and open questions: `PROPOSAL.md` (lanes A–E, effort ladder). Last reviewed Dec 11 2026.

## Working
| What | How | Notes |
|---|---|---|
| **Lane A: Utah Snow Ensemble plumes**, 9 sites | `.github/workflows/plumes.yml` runs `fetch_plumes.py` every 2 h; rolling 7 days on the `plumes` branch (`ens/<run>/<CODE>.png`, `manifest.json`). Sites in `plumes.json`. | First run Dec 11 archived 35 images (4 runs). Only 00z runs reliably exist (posted ~11 UTC); 12z sometimes. Images ~0.8 MB / ~3k tokens each. No Claude usage. First scheduled verification Sat Dec 12. |
| **Lane B: Open-Meteo 700 hPa flow table**, IFS ENS + AIFS ENS, 8 sites | `.github/workflows/flow.yml` runs `fetch_flow.py` at 09:47/21:47 UTC (+2 h retry); only new 00z/12z runs (checked via Open-Meteo `meta.json`). Output on the `flow` branch: `latest/summary.md` (one line per site per day, ~3k tokens), `latest/<CODE>.md` (6-hourly to day 15, ~2.5k tokens), `runs/` (7 days of reduced JSON). Sites and thresholds in `flow.json`. | Built Dec 11; first run by hand Dec 11. 6-hourly 700 hPa direction + agreement, wind p10/p50/p90 kt, temp °C, share of members wet. Not totals. No Claude usage. |
| RRFS plumes | Same Action; add codes to `rrfs_sites` while a storm is within ~60 h | Off by default. |
| Reading expert inputs | OpenSnow (built-in browser, signed in), NWS SLC via IEM archive, Jim's blog (built-in browser or Chrome) | Run after ~9:30 am MT so posts are out. |

## Works, with caveats
| What | Caveat |
|---|---|
| weather.utah.edu pages | Built-in browser fails to load it; Claude in Chrome works. Allowed for cloud sessions since Dec 11, but its certificate chains to the emSign (eMudhra) root, which the cloud workspace doesn't trust (not in Ubuntu's Nov 2026 ca-certificates either), so fetches fail TLS. Plumes come via the Action; GitHub runners still trust it (check if lane A starts failing with certificate errors after a runner image update). |
| WeatherBell (Chrome, signed in) | Meteograms readable (~1k tokens each). Needs Aybars's computer awake with Chrome open. 10:1 snow ratio and ~25 km grid: trend and agreement only, not totals. |
| Built-in browser / Chrome generally | Both depend on Aybars's computer and the desktop app or extension being connected; the bridge dropped once on Dec 11. |
| Unattended page fetches (web-fetch agent) | Can stall on a permission prompt nobody answers; prefer the browser or an Action. |

## Tested, not built
| What | Finding |
|---|---|
| Lane C: CAIC WRF point text (STEAMBOAT, FWAB, COPPERMTN, WINTERPARK, AHIGHLANDS) | Clean hourly text, 2 km. Cheap Action. Low priority (Tier 3); biases unknown. |
| Lane D: resort base depth | OpenSnow snow-report page has base, % open, snowpack %. |

## Not started
- Daily scan (ROADMAP §4 step 3), **next to build**: the scheduled run that reads lanes A–B + OpenSnow and pings only
  when a tier threshold is crossed. **Until it exists, nothing watches the 5–10 day window.**
- Snapshot spec (§4 step 1), season note automation, rarity percentile (§4 step 5).
