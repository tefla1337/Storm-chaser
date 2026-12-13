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

## Index
One row per phase (`cases/build_index.py` builds `cases/INDEX.md`; vocabulary is checked). Left of
"D-1 call → fell": what a forecaster could see before the storm. **Every cell must trace to the
case's own text; when the case doesn't say, write –. Don't infer.** 700 T comes from 700 mb or
mountaintop temperatures only, never valley ones. Name the lead when it isn't D-1 ("(D-0)").
- **Filed for:** why this case was harvested (bust, chase = Aybars's own trip, gap = a BACKLOG gap,
  live = a verified `live/` call, other). Keeps the library's sampling bias visible.
- **Date** MM-DD of the phase start. **Type:** prefrontal, warm-sector, AR, warm-advection, front,
  post-frontal, orographic, clipper, shortwave (a weak wave the case doesn't call a clipper or front),
  jet-streak, closed-low, upslope, lake-effect, clearing (a dry ski day after a storm), – (the case
  doesn't say what kind of storm it was).
- **Flow 700:** direction, e.g. NW or W→NW. **700 T:** warm (>0 °C), mild (0 to −5), cool (−5 to −10),
  cold (−10 to −15), very cold (< −15). **Hours:** phase length. **Track:** north, split, central,
  south, AR. **Families:** agree, ENS wetter, GEFS wetter, track split (ensembles disagree on track).
  **Snow level:** below base, mid-mountain, near summit. **Base:** thin, average, deep (for the date).
- **D-1 call → fell:** whose call, the number, the site; water if known. **Ratio:** fell ÷ middle of
  the call (×1.5, ×0.6). **Closest:** the tool or forecaster nearest the outcome. **Skied:** 1–5, then a
  few words (5 = among the season's best).

Filed for: gap

| Date | Phase | Type | Flow 700 | 700 T | Hours | Track | Families | Snow level | Base | D-1 call → fell | Ratio | Closest | Skied |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | | |
