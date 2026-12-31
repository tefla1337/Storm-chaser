# "How it works": where each number comes from

The section is ten pages: `#how` and nine chapters. `v2/how.js` draws the charts, `v2/howflow.js` holds the eight flow charts, `v2/howmap.js` the Diving Board story (`v2/how3d.js` draws it, `howscan/` made it),
`v2/howtext.js` the words and numbers, `v2/how.css` the look. Each page is for anyone; "The workings" under it is for somebody who wants to check, and one switch opens them all.
Friends of Aybars read it, so: averages only from the resorts' private daily history, nothing from behind another provider's sign-in,
nothing personal, no scores that are set for a later date.

**What updates itself:** finished storms, the tally, "Said, and what fell", the report card and the December 22 storm (all from `season.json`).
**What doesn't:** everything below. Each has its date beside it on the page. Refresh by hand, or leave it dated.

| On the page | Source |
|---|---|
| A tests card `tNN` (all 49), and every chart on Forecast, Models and Ski days with a "Read December ..." date | `research/PLAN.md` §NN and the `research/backtest.md` section that names PLAN §NN; `t34b` is §34 too; `t8` is batch 2 of the blind replay, `t11` is the airflow test (`storm-maps` branch, `make/`) |
| Ranges by distance | §16 |
| Snow ratio curve, 798 readings | §24 |
| East wind at Winter Park | §76, and `m22` in `pipeline/SCAN-NOTES.md` |
| European against American; newest run; big-day warning; two weeks out; the plain map | §14; §32; §17; §21; §33 and §39 |
| Alta's 146 big storms; cold and calm | §34 |
| Lookalikes; the bar through the winter; Snowbird's lifts; the 4 am alarm | §60; §35 and §40; §68; §81 |
| Miss by mountain, 77 rows, 96% in range, 18 times away from NBM | `obs` branch, `latest/scorecard.md`, Dec 28 2026 |
| Blind replay, 48 and 60 days | §7 and §8 |
| Method versions and their days | `pipeline/SCAN-NOTES.md`, the version list |
| Seven updates a day | `pipeline/SCAN.md` |
| Trees on each map | size of `maps/*-trees.bin` on `storm-maps`, 6 bytes a tree |
| Rock against laser points, Jackson's May snow, wind tries, snow by shape | `storm-maps` branch, `make/` notes; `research/backtest.md` for the NASA flights |
| Merged changes a day, Actions runs, jobs, tests | GitHub, counted Dec 28 2026: merged pull requests by Mountain day; workflow runs; `.github/workflows/`; `pytest --collect-only` |
| 319 forecasts | rows of `live/forecasts.csv` |
| Other providers | their public pages, linked on `#how-others`, read Dec 28 and 29 2026 |

**Pictures** (`assets/how-*.webp`): crops of our own maps, before and after, from the map work of Dec 26 to 28 2026. The four screens of the app
(`how-app-*`, on a computer since Dec 30: Aybars finds the phone look not ready to show) come from `howshots.js` in this folder, and the nine chapter pictures
(`how-ch-*`, each one on its chapter's own subject) from `howchapters.js`; take them again when the look changes. Home is shot from its story down, because the calls above it are one person's plans.

## The fourth round (Dec 30 2026)

| On the page | Source |
|---|---|
| European 70%, American 30% in Colorado; 3% and 10% | `playbook/model-trust.md`, "Colorado's start"; `research/PLAN.md` §94 (`m25`) |
| Colorado's ranges from past storms: 5 to 19", 2 to 7" | `python3 pipeline/band_score.py --range 12 4 --at STORM 2` and `--range 3 1 --at CABTP 1` (`m26`) |
| The Weather Service in Alta's start, 3.67" to 3.44" | `model-trust.md`, "Alta: the Weather Service in the start"; §97 (`m27`) |
| The seven chutes in Snowbird's Cirque, 20 feet | `local.json` on `storm-maps`; the video it names |

## Before it went live (Dec 30 2026, evening)

| On the page | Source |
|---|---|
| Our number locked before the posts (`m28`) | `pipeline/SCAN.md`, "Before the posts"; `research/PLAN.md` §103 (counts Feb 10, reading Apr 30) |
| The mountain screen, one number over its range | the live app, Dec 30, 10:49 pm Mountain, by `howshots.js` |

## The workings and the second round (Dec 29 2026)

| On the page | Source |
|---|---|
| "One number, taken apart" (Alta, Dec 21) | `live/forecasts.csv`, the rows issued that day; the Weather Service sum from the stored grid; graded in the `obs` scorecard |
| Odds, likely band | `pipeline/band_score.py` and its tests |
| Range tables by lead and size | §16 and its follow-ups in `research/backtest.md` |
| Snow ratio formula and the bend | §24, `pipeline/app_maps.py` |
| Water multipliers | `research/PLAN.md` §45 and the 15-day chart's factors |
| European against American by lead, by split; newest run and jumps; big-day table; three-day skill; map by winter | §14, §32, §17, §21, §33 in `research/backtest.md` |
| Interval score, all tables on Grading | `obs` branch, `latest/scorecard.md`, Dec 28 2026 |
| Good day definition, storm sizes, 215 days | §34 and its follow-up test |
| Lookalikes: the match, the table | §60 |
| Trip bar, 99% ranges | §35 |
| Lifts, 240 days | §68. Alarm, 496 mornings: §81. Alta against Colorado, 399 cases: §63 |
| Rocks and trees found in thinned scans | `storm-maps` branch, `make/` (thinning Alta's scan) and the ground notes in project files. Thinned before anyone saw that Alta's 2018 file lists every hit twice; the page says so |
| Laser rock method and its table | `storm-maps`, `make/look/cliffs/README.md` |
| The snow rule, its checks at Snowbird, Cameron Pass and Idaho | `storm-maps`, `make/look/depths/RULE.md`; the first rule: `make/look/RULE-gullies.md` |
| The Diving Board story | `howscan/facts.py` (counts, drops, lift, trees), `howscan/hold.py` (the rock's held-back test); the video match: project files `sharper-terrain/looks/README.md`, "Diving Board" |
| Supreme before and after 2025; how high the lifts hang | Alta's own story (alta.com/stories/supreme-realignment), the Salt Lake Tribune of April 3, 2025 (212 trees); `storm-maps`, `make/lifts/README.md`. The 313 trees within 30 feet are the live tree list against the line 4802,1492 to 6154,2156 |
| Dated pictures of our map in it | the live page itself at storm-maps eed6e40d, a4031150, a7545ab9, 9709160f, c97af835, 6b944386, shot by `howscan/maps/` |
| Flow charts | `pipeline/README.md`, `pipeline/SCAN.md`, `pipeline/REVIEW.md`, and the code each box names |

**Not on these pages:** anyone's name but the public forecasters', trip plans, any video's picture (link only), and Copper's bush jump: Aybars took it out on Dec 30, because our map of it looks nothing like the real one in winter.
