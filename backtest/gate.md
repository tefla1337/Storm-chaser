# Reconstruction gate (forecast rebuilt from forecast; no observation used)

Each stitched `precipitation_previous_dayK` hour (K = 2..7, 8 sites) whose source run, by the rule in `backtest_score.source_run`, is one of the whole runs fetched is compared with that run's value. Two samples: runs of December 2026 and runs inside the backtest's last season (April 2026). Each cell: hours rebuilt / checked, wet hours rebuilt / checked, per sample.

| model | column | verdict | December 2026 | April 2026 (in season) | trusted by the scorer |
|---|---|---|---|---|---|
| IFS 0.25 | previous_day2 | pass | 272/272, wet 3/3 | 272/272, wet 51/51 | yes |
| IFS 0.25 | previous_day3 | pass | 288/288, wet 24/24 | 288/288, wet 126/126 | yes |
| IFS 0.25 | previous_day4 | pass | 288/288, wet 6/6 | 288/288, wet 42/42 | yes |
| IFS 0.25 | previous_day5 | pass | 288/288, wet 66/66 | 288/288, wet 60/60 | yes |
| IFS 0.25 | previous_day6 | pass | 288/288, wet 45/45 | 288/288, wet 183/183 | yes |
| IFS 0.25 | previous_day7 | pass | 288/288, wet 78/78 | 288/288, wet 198/198 | yes |
| GFS | previous_day2 | pass | 288/288, wet 25/25 | 288/288, wet 79/79 | yes |
| GFS | previous_day3 | pass | 288/288, wet 85/85 | 288/288, wet 129/129 | yes |
| GFS | previous_day4 | pass | 288/288, wet 45/45 | 288/288, wet 74/74 | yes |
| GFS | previous_day5 | pass | 288/288, wet 108/108 | 288/288, wet 73/73 | no |
| GFS | previous_day6 | pass | 288/288, wet 127/127 | 288/288, wet 76/76 | no |
| GFS | previous_day7 | pass | 288/288, wet 92/92 | 288/288, wet 138/138 | no |
| GEM | previous_day2 | pass | 384/384, wet 34/34 | – | yes |
| GEM | previous_day3 | pass | 384/384, wet 83/83 | – | yes |
| GEM | previous_day4 | pass | 384/384, wet 56/56 | – | yes |
| GEM | previous_day5 | pass | 384/384, wet 111/111 | – | yes |
| GEM | previous_day6 | pass | 384/384, wet 192/192 | – | yes |
| GEM | previous_day7 | pass | 384/384, wet 54/54 | – | yes |
| GEM | runs missing | April 2026 (in season): 2026-04-19T12, 2026-04-20T00, 2026-04-20T12, 2026-04-21T00 | | | |
| Blend | previous_day2 | pass | 64/64, wet 6/6 | 64/64, wet 37/37 | yes |
| Blend | previous_day3 | pass | 64/64, wet 2/2 | 64/64, wet 36/36 | yes |
| Blend | previous_day4 | pass | 64/64, wet 10/10 | 64/64, wet 32/32 | yes |
| Blend | previous_day5 | pass | 64/64, wet 53/53 | 64/64, wet 57/57 | yes |
| Blend | previous_day6 | pass | 64/64, wet 9/9 | 64/64, wet 60/60 | yes |
| Blend | previous_day7 | pass | 64/64, wet 31/31 | 64/64, wet 39/39 | yes |

Rule: model: >= 30 wet hours (>= 0.1 mm) in the December sample, >= 95% of them rebuild within 0.051 mm, and (6-hourly and hourly models) >= 95% of its hours from 06z runs. Column previous_dayK: >= 10 wet hours over both samples, and in each sample >= 95% of its hours, wet hours and 06z-run hours rebuild
A lead is scored only if both columns it reads (previous_day(N+1), and (N+2) where it exists) are trusted: passed here and not marked untrusted in `backtest_score.ARCHIVE_UNTRUSTED` (GFS past 120 h, checked against NOAA's own GFS output; this gate compares Open-Meteo with Open-Meteo and cannot see an error both share). Mismatched hours list the other fetched runs that would have matched (`other_runs_matching` in the JSON).
