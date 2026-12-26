# Rules check: candidates

Action needed: yes (4 passing candidate(s); 3 case lesson(s) in the queue; 16 open live lesson(s)).
First reading: not due (Snow: forecast or reported 6"+: 34 rows, 3 storms, description; its own PR, "[SC review] ChatGPT: First reading: scorecard slices", never in the rules PR).

Generated 2026-12-26T11:44Z (today 2026-12-26) by `pipeline/rules_check.py`; rules and definitions: `pipeline/REVIEW.md, Monthly rules run: findings to rules`. Nothing here changes a card; the monthly PR does, on Aybars's yes.

Read at:
- main: 8e062fb4ee2461e57271c4d5b3e6f3948a5b766f
- scorecard: obs @ c5367cbe3ab1e0f748b85c376dd52b50d5688123
- cells: research-data @ 7ee6415a6e126509a58f116ce95140953adf5306
- replay: research-data @ 7ee6415a6e126509a58f116ce95140953adf5306
- pull requests: GitHub, latest 100 (any state)

## First: old lessons and due later checks
Nothing open over 60 days; no later check due.

## Candidates that pass
- **promote** "Wind (Tetons)" (`playbook/model-trust.md`): stated working, earned trusted → trusted. For 4 (jackson-2025-12-17, jackson-2026-03-10, jackson-2026-12-16, utah-2017-02-06); against 0 (none); seasons 3 (2016-17, 2025-26, 2026-27). Key `promote:model-trust#tetons/wind` @ `for4-against0-seasons3`
- **promote** "Split or northern-track troughs (Both regions)" (`playbook/model-trust.md`): stated working, earned trusted → trusted. For 7 (jackson-2025-12-24, utah-2025-12-24, utah-2024-12-13, jackson-2024-01-09, utah-2024-01-12, utah-2025-12-05, jackson-2017-02-06); against 0 (none); seasons 4 (2016-17, 2023-24, 2024-25, 2025-26). Key `promote:model-trust#both-regions/split-or-northern-track-troughs` @ `for7-against0-seasons4`
- **promote** "Warm vs cold solutions at D-3 (Both regions)" (`playbook/model-trust.md`): stated observed, earned working → working. For 2 (jackson-2025-02-01, utah-2021-02-11); against 0 (none); seasons 2 (2020-21, 2024-25). Key `promote:model-trust#both-regions/warm-vs-cold-solutions-at-d-3` @ `for2-against0-seasons2`
- **promote** "Trends (Both regions)" (`playbook/model-trust.md`): stated observed, earned working → working. For 2 (jackson-2025-12-17, jackson-2017-12-27); against 0 (none); seasons 2 (2017-18, 2025-26). Key `promote:model-trust#both-regions/trends` @ `for2-against0-seasons2`

## Tag errors (fixed in the PR; not rule changes)
None.

## By-eye cards (status not tested)
- "Frontal passage (Wasatch)" (`playbook/model-trust.md`): status "expert" (case tags only outside **Evidence:** (not counted until they move there))
- "Global models at any mountain site (Both regions)" (`playbook/model-trust.md`): status "working at Alta, prior elsewhere" (two statuses)
- "P4 — Weak front with post-frontal northwest flow (Wasatch)" (`playbook/patterns.md`): status "observed" (case tags only outside **Evidence:** (not counted until they move there))

## Size limits (ROADMAP §3)
- playbook/model-trust.md "Inside 60 hours": 12 lines (limit 4)
- playbook/model-trust.md "Cold NW flow, Little Cottonwood (orographic) (Wasatch)": 9 lines (limit 4)
- playbook/model-trust.md "Lake-effect bands (Wasatch)": 7 lines (limit 4)
- playbook/model-trust.md "Frontal passage (Wasatch)": 5 lines (limit 4)
- playbook/model-trust.md "Warm SW flow / AR (Wasatch)": 5 lines (limit 4)
- playbook/model-trust.md "Orographic forcing vs warm-front waves (Tetons)": 6 lines (limit 4)

## Lesson queue

Case lessons a card does not cite (uncounted evidence; add the id to the card's tag):
- `utah-2018-02-18` CONFIRMS `patterns#P4` → "P4 — Weak front with post-frontal northwest flow (Wasatch)"
- `utah-2020-01-08` CONFIRMS `patterns#P6` → "P6 — Wind board"
- `utah-2022-11-28` CONFIRMS `patterns#P4` → "P4 — Weak front with post-frontal northwest flow (Wasatch)"

Unresolved anchors (fix by hand):
- `jackson-2017-12-27` CONTRADICTS `model-trust#Tetons orographic`: no card has this heading
- `jackson-2024-01-09` CONFIRMS `model-trust#Tetons orographic`: no card has this heading
- `jackson-2025-01-10` CONFIRMS `model-trust#Tetons orographic`: no card has this heading
- `jackson-2025-12-24` CONFIRMS `model-trust#Cold orographic setups vs warm-front waves`: no card has this heading
- `utah-2018-02-18` CONFIRMS `model-trust#Cold NW flow, Little Cottonwood`: no card has this heading
- `utah-2022-11-28` CONTRADICTS `model-trust#Cold NW flow, Little Cottonwood`: no card has this heading
- `utah-2023-02-26` CONFIRMS `model-trust#Westerly orographic storms`: no card has this heading
- `utah-2023-04-03` CONFIRMS `model-trust#Cold NW flow, Little Cottonwood`: no card has this heading
- `utah-2024-12-13` CONFIRMS `model-trust#Cold NW flow, LCC`: no card has this heading
- `utah-2025-03-17` CONFIRMS `model-trust#Cold NW flow, LCC`: no card has this heading

Lessons that name a file, not a card (forecaster or site notes; not counted): 29 (colorado-2024-04-27 → forecasters/nws-offices; colorado-2025-02-21 → forecasters/joel-gratz; colorado-2025-02-21 → sites/colorado-local; colorado-2025-03-23 → forecasters/joel-gratz; colorado-2026-02-18 → forecasters/nws-offices; jackson-2023-01-26 → sites/jackson; jackson-2024-12-26 → sites/jackson; jackson-2024-12-26 → forecasters/alan-smith; jackson-2025-01-01 → forecasters/alan-smith; jackson-2025-01-01 → forecasters/alan-smith; jackson-2025-01-10 → sites/jackson; jackson-2025-02-01 → forecasters/alan-smith; jackson-2025-02-01 → forecasters/nws-offices; jackson-2025-03-13 → forecasters/alan-smith; jackson-2025-03-13 → forecasters/nws-offices; jackson-2025-12-27 → forecasters/alan-smith; jackson-2026-01-03 → sites/jackson; jackson-2026-01-03 → forecasters/nws-offices; jackson-2026-01-03 → forecasters/alan-smith; utah-2018-02-18 → forecasters/nws-offices; utah-2020-01-08 → forecasters/nws-offices; utah-2021-12-14 → forecasters/nws-offices; utah-2023-02-21 → forecasters/nws-offices; utah-2023-02-21 → forecasters/evan-thayer; utah-2023-02-26 → forecasters/nws-offices; utah-2024-12-13 → forecasters/evan-thayer; utah-2024-12-13 → forecasters/nws-offices; utah-2025-12-24 → sites/alta-snowbird; utah-2026-01-02 → sites/alta-snowbird)

Live lessons open (no `[filed: …]` or `[no change: …]`):
- `colorado-2026-12-12` (storm ended 2026-12-12, 14 days): start the Colorado section of `model-trust.md` with one observed card (family split by side of the Divide on a fast NW-flow front)
- `colorado-2026-12-12` (storm ended 2026-12-12, 14 days): add this storm to the NW-flow over-delivery note in `colorado-local.md`
- `colorado-2026-12-12` (storm ended 2026-12-12, 14 days): forecaster rows for Joel, Sam, Seth and NWS BOU/GJT.
- `colorado-2026-12-22` (storm ended 2026-12-23, 3 days): when two day-trip resorts' most likely numbers are 2" apart or less, call them "about even" and pick on open terrain, the drive and the morning reports. The 2" is a starting guess from one storm, where our average miss was 1.8". Here it would have called A-Basin (7") even with both Copper (6") and Winter Park (9"), and still put Winter Park ahead of Copper, which tied.
- `jackson-2026-12-16` (storm ended 2026-12-16, 10 days): P6 + an observed cold-front threshold line and +1 case
- `jackson-2026-12-16` (storm ended 2026-12-16, 10 days): Teton orographic card [contradicted] +1 at the bowl (WNW: lean high at Targhee and Raymer, not the bowl)
- `jackson-2026-12-16` (storm ended 2026-12-16, 10 days): `sites/jackson.md` WNW → Targhee +1 case and a terrain open question
- `jackson-2026-12-16` (storm ended 2026-12-16, 10 days): Teton wind card +1 (Alan's gusts untrimmed)
- `jackson-2026-12-16` (storm ended 2026-12-16, 10 days): Alan and NWS scorecard rows
- `jackson-2026-12-16` (storm ended 2026-12-16, 10 days): IMPROVE Tuesday-hold item closed. Not changed: P2 (Mon's 10% layer under Tue's 8.8% is too thin to call upside down), P7 (Wed not skied, no verdict).
- `utah-2026-12-12` (storm ended 2026-12-14, 12 days): cold NW-flow LCC card +1 case (`model-trust.md`)
- `utah-2026-12-12` (storm ended 2026-12-14, 12 days): lake-effect card +1 (band formed where placed, added little in LCC)
- `utah-2026-12-12` (storm ended 2026-12-14, 12 days): P4 evidence (band half a lottery, orographic half the real snow; SKIP right)
- `utah-2026-12-12` (storm ended 2026-12-14, 12 days): Evan's "runs low in cold NW-flow orographics" now two cases
- `utah-2026-12-12` (storm ended 2026-12-14, 12 days): NWS SLC headline under-signaled again (Dec 11)
- `utah-2026-12-12` (storm ended 2026-12-14, 12 days): "To track" GEFS vs ENS: a draw. Process: mid-storm Alta reads must come from the manual plot (`IMPROVE.md`).

Live lessons closed: 0.

Later checks (`TODO.md` `Rules check:` lines):
- None.

## Backtest cells
No cells.csv yet (`research-data` `findings/cells.csv`): no cell can be tested.

Cells cited by cards that cannot be read (no cells.csv, no `#cell` id in the tag, or not in the file):
- "Cold and calm days at Alta": [backtest: 215 fresh days in 13 winters, research/backtest.md "Which past storms skied best"; live: none]
- "Inside 60 hours": [backtest: 163–189 non-tied blocks a series, 2025–26 agrees, research/backtest.md short range]
- "Cold NW flow, Little Cottonwood (orographic) (Wasatch)": [backtest: 25 storms, research/backtest.md "Four flow claims"]
- "Tomorrow morning's number: start from three models (trial) (Both regions)": [backtest: 94 resort mornings in 36 storms, research/backtest.md "Past RRFS snow at Utah's ratio", table 5]
- "NBM calling 6" to under 12" the day before (Both regions)": [backtest: median report ÷ NBM 0.87 (90% interval 0.83–0.96), n=335 rows in 155 storm blocks, eight sites pooled, research/backtest.md "Big-day under-call"]
- "ECMWF and GEFS far apart, 3 to 8 days out (Both regions)": [backtest: 88 and 102 split storms, three winters, research/backtest.md "ECMWF against GEFS"]
- "Alta's start: the 15-day chart's middle, but in warm storms (Both regions)": [backtest: calls of 6"+ in six recent winters, research/backtest.md "Do our odds of a big storm run short?"]
- "Alta's start: the 15-day chart's middle, but in warm storms (Both regions)": [backtest: 2,838 rebuilt totals in 57 ten-day blocks, six winters, research/backtest.md "Why our European reads twice Utah's at Alta"]
- "Ranges widen with distance (Both regions)": [backtest: 1,558 windows, 3 winters, research/backtest.md "How wide should a range be"]
- "Global models at any mountain site (Both regions)": [backtest: n=71–152 a season, 3 seasons, research/backtest.md]
- "P1 — Warm southwest flow / atmospheric river under a central Rockies ridge": [backtest: 25 storms, research/backtest.md "How much snow a warm, wet storm makes at Alta"]

## Slices (obs `latest/scorecard.md`)
- Snow: forecast or reported 6"+: 34 rows, 3 independent storms, description
- Snow: forecast or reported 12"+: 6 rows, 2 independent storms, description only (never graded)
- Snow: forecast or reported 3"+: 35 rows, 3 independent storms, description
- Snow 3"+: lead 1: 10 rows, 3 independent storms, thin: counts only
- Snow 3"+: lead 2-3: 13 rows, 3 independent storms, thin: counts only
- Snow 3"+: lead 4-7: 12 rows, 2 independent storms, thin: counts only
Slices are descriptions; no slice changes a card.

## Replay (`research-data` `replay/`, description only)
Not there yet.

## Inputs that moved the call (`live/briefs/`, description only, never a candidate)
- 2026-12 (14 brief(s), 1 day(s) of saved updates): NBM 12, Utah ensemble 7, RRFS 3, NWS 10, ECMWF 3, GEFS/GFS 2, Evan 2, Joel 2, Sam 1, Alan 5, OpenSnow 1, WeatherBell 1. Nothing moved: 0 day(s); no "Moved the call" line: 3.
Counts are briefs naming the input on their "Moved the call" line (fixed list in the script; other names are not counted).
From 2026-12-25 a day is read from `live/updates/`: one count a day, its 10 am and 5:15 pm lines together. The briefs' counts hold the 10 am line only, so don't compare the two month by month.

## Tried, not passing
- promote "Avalanche holds on a storm morning (Tier 3)" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- demote "Cold and calm days at Alta" → prior (stated working; for 0, against 0, seasons 0): cited cell(s) unknown ([backtest: 215 fresh days in 13 winters, research/backtest.md "Which past storms skied best"; live: none]): no demote until a cell is read and fails
- promote "Inside 60 hours" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- promote "Long cold NW flow at Alta: lean on the RRFS mean (trial) (Wasatch)" → working (stated observed; for 1, against 0, seasons 1): needs 1 more case(s)
- promote "Westerly orographic storms (weak dynamics) (Wasatch)" → trusted (stated working; for 2, against 0, seasons 2): needs 2 more case(s)
- promote "Lake-effect bands (Wasatch)" → trusted (stated working; for 3, against 0, seasons 3): needs 1 more case(s)
- promote "Warm SW flow / AR (Wasatch)" → trusted (stated working; for 4, against 1, seasons 2): against 1 is not under a quarter of for 4
- promote "Dense layers inside multi-day cycles (Wasatch)" → working (stated observed; for 1, against 0, seasons 1): needs 1 more case(s)
- promote "Utah Snow Ensemble at 5–7 days (Wasatch)" → working (stated observed; for 1, against 0, seasons 1): needs 1 more case(s)
- promote "Ridge-topping jet (mild NW–WSW flow) (Tetons)" → working (stated observed; for 1, against 0, seasons 1): needs 1 more case(s)
- promote "Warm SW flow / AR (Tetons)" → trusted (stated working; for 3, against 0, seasons 3): needs 1 more case(s)
- promote "Jet-streak bands (marginal moisture) (Tetons)" → trusted (stated working; for 2, against 0, seasons 1): needs 2 more case(s); needs 1 more season(s)
- promote "Fast NW-flow front: families split by side of the Divide (Colorado)" → working (stated observed; for 1, against 0, seasons 1): needs 1 more case(s)
- promote "Tomorrow morning's number: start from three models (trial) (Both regions)" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- promote "NBM calling 6" to under 12" the day before (Both regions)" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- promote "ECMWF and GEFS far apart, 3 to 8 days out (Both regions)" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- promote "Alta's start: the 15-day chart's middle, but in warm storms (Both regions)" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- promote "Ranges widen with distance (Both regions)" → observed (stated prior; for 0, against 0, seasons 0): needs 1 counted case or verified live log
- promote "P8 — Warm cycle, then a cold pattern change" → trusted (stated working; for 3, against 0, seasons 2): needs 1 more case(s)

## Declined, skipped (`DECISIONS.md` `rules-declined:`; back when the fingerprint changes)
None.
