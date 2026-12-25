# The climb: 15-day chart, storm sizes and big-storm odds

Rules: `research/PLAN.md` section 25. Script: `research/climb15.py`. Tuning winters only, each scored with settings from the other three.

Start: size 44.2 (the usual scores 63.7), odds 11.49 (the usual 16.41).

End: size 44.2 (the usual scores 63.7), odds 11.49 (the usual 16.41).

Kept: nothing.

| Score | The change | | Better by (95% range) | By winter, 2020-21, 2021-22, 2023-24, 2024-25 | The other score | Settings found, a list a winter left out, a number a distance |
|---|---|---|---|---|---|---|
| size | Yesterday's run counted in beside today's | dropped | -0.1% (-0.2 to +0.1; 5th percentile -0.2) | +0.1, -0.0, -0.2, -0.1 | -0.2% | [0. 0.2 0. ]; [0. 0.2 0. ]; [0. 0.2 0.1]; [0. 0. 0.1] |
| size | The water factor by each member's 500 mb wind direction | dropped | -0.5% (-1.5 to +0.4; 5th percentile -1.4) | -1.0, -0.3, -0.6, -0.2 | -1.4% |  |
| size | Members pushed out from their average, or pulled in | dropped | +0.1% (-0.1 to +0.4; 5th percentile -0.1) | +0.2, +0.3, +0.3, -0.1 | +0.3% | [1.1 1.1 1. ]; [1.1 1.1 1. ]; [1.1 1.1 1.1]; [1.2 1.1 1.1] |
| size | A share of what is usual for the date mixed in | dropped | -0.2% (-0.4 to +0.1; 5th percentile -0.4) | +0.0, -0.9, +0.0, +0.0 | -0.3% | [0. 0. 0.]; [0. 0.1 0.1]; [0. 0. 0.]; [0. 0. 0.] |
| size | A water factor for each distance | dropped | +0.0% (-0.2 to +0.2; 5th percentile -0.1) | +0.7, -0.1, -0.3, +0.0 | +0.2% |  |
| size | Big amounts raised more, or less, than small ones | dropped | -0.0% (-0.5 to +0.4; 5th percentile -0.4) | +0.2, +0.3, +0.2, -0.7 | +0.1% | [1. 1. 1.1]; [1.1 1. 1. ]; [1.1 1.1 1.1]; [1.2 1.1 1.1] |
| size | A water factor for November and December, another for January on | dropped | -0.2% (-0.7 to +0.2; 5th percentile -0.6) | -0.2, -0.7, -0.0, -0.0 | -0.3% |  |
| size | European and American not weighed alike | dropped | +0.7% (+0.1 to +1.4; 5th percentile +0.2) | +1.7, +0.9, +0.4, +0.2 | +1.7% | [0.7 0.7 0.7]; [0.7 0.7 0.7]; [0.7 0.7 0.7]; [0.7 0.8 0.7] (one or more on the end of its grid) |
| size | Four grid points around the gauge in place of one cell | dropped | +0.3% (-0.3 to +0.9; 5th percentile -0.2) | -0.4, +0.4, +0.8, +0.3 | +0.0% |  |
| size | Each member also a day early and a day late | dropped | +0.3% (-0.0 to +0.6; 5th percentile +0.0) | +0.7, +0.3, +0.3, -0.0 | +0.5% | [0.1 0.2 0.5]; [0.1 0.3 0.5]; [0.1 0.2 0.5]; [0.1 0.2 0.5] (one or more on the end of its grid) |
| odds | The odds pulled toward the usual ones | dropped | -0.3% (-0.7 to +0.0; 5th percentile -0.6) | +0.0, -1.7, +0.0, +0.0 | +0.0% | [0. 0. 0.]; [0. 0.1 0.1]; [0. 0. 0.]; [0. 0. 0.] |
| odds | The odds stretched or squeezed, and shifted | dropped | -1.6% (-3.4 to -0.1; 5th percentile -3.0) | -8.4, -4.6, +0.8, +2.1 | +0.0% | [[0.2 1. ] [0.2 1. ] [0.4 1.2]]; [[0.2 1. ] [0. 0.8] [0. 0.8]]; [[0.2 1. ] [0. 1. ] [0. 1. ]]; [[0.2 1. ] [0. 1. ] [0.2 1. ]] |
| odds | The mark for a big storm moved, on the chart's side only | dropped | -0.2% (-1.8 to +1.1; 5th percentile -1.5) | -6.8, -1.1, +2.3, +2.0 | +0.0% | [1. 0.9 0.9]; [0.9 1. 1. ]; [0.9 1. 0.9]; [0.9 1. 1. ] |

**The winters set aside (2022-23, 2025-26) were not read:** nothing was kept, so there was nothing to check.

Data behind it: `ensembles/daily/` (members' water by gauge day; `coverage.md` there) and `ensembles/flow500/` (members' 500 mb wind over the two gauges by gauge day, u and v, worked out from the heights in the same open archive). Rebuild the winds with `python3 research/climb15.py flow OUT` (about 5 GB read, 5 MB kept), then `climb DATA LOG.md --reviewed`.
