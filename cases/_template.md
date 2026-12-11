---
id: REGION-YYYY-MM-DD          # region + first storm day, e.g. jackson-2025-12-17
region: utah | jackson | colorado | taos
sites: []                      # e.g. [alta, snowbird] or [jhmr, targhee]
dates: YYYY-MM-DD to YYYY-MM-DD
patterns: []                   # ids from playbook/patterns.md, e.g. [P1, P2]
sources_read: []               # post IDs / URLs read for this case
---

# Title (short description of the cycle)

## Setup
Big picture: ridge/trough position, jet, moisture source, airmass. 2-4 sentences.

## Phases
| Phase | Timing | Flow | Snow level / temps | Winds aloft | Notes |
|---|---|---|---|---|---|

## How the call evolved
Totals, snow levels and wind calls by lead time and source. Include the NWS discussion
for the site's office (see `playbook/sources.md`) at each lead time alongside the
OpenSnow forecaster and any Jim Steenburgh post. Note model-trust statements from each.

| Lead | Source | Call | Confidence stated | Models trusted / discounted |
|---|---|---|---|---|
| D-5 | | | | |
| D-3 | | | | |
| D-1 | | | | |

## What happened
| Measure | Value | Source |
|---|---|---|
| Snowfall (upper mtn) | | |
| SWE | | |
| Snow-to-liquid ratio / density | | |
| Peak gust (ridgetop) | | |
| Closures / holds / road | | |

## Ski verdict
How it actually skied, and the best day or window.

## Chaser verdict
How a Denver chaser should have played it: go / skip / which day, and when the
decision could have been made.

## Lessons
Each lesson links to a playbook rule and says whether it is NEW, CONFIRMS or CONTRADICTS.

- CONFIRMS `model-trust#...`:
- NEW `patterns#...`:
