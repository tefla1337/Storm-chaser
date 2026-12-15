# Reconstruction gate (forecast rebuilt from forecast; no observation used)

Each stitched `precipitation_previous_dayK` hour (K = 2..7, 8 sites) whose source run, by the rule in `backtest_score.source_run`, is one of the whole runs fetched is compared with that run's value.

| model | result | wet hours rebuilt | hours from 06z runs rebuilt | all hours rebuilt | runs | runs missing |
|---|---|---|---|---|---|---|
| IFS 0.25 | FAIL | 288/406 | 177/200 | 1553/1728 | 2026-12-07T12, 2026-12-07T18, 2026-12-08T00, 2026-12-08T06, 2026-12-08T12, 2026-12-08T18 | – |
| GFS | PASS | 413/413 | 288/288 | 1152/1152 | 2026-12-07T12, 2026-12-07T18, 2026-12-08T00, 2026-12-08T06, 2026-12-08T12, 2026-12-08T18 | 2026-12-08T18 |
| GEM | PASS | 900/900 | 0/0 | 2304/2304 | 2026-12-07T12, 2026-12-08T00, 2026-12-08T12, 2026-12-09T00 | – |
| Blend | PASS | 67/67 | 48/48 | 192/192 | 2026-12-08T00, 2026-12-08T01, 2026-12-08T02, 2026-12-08T03, 2026-12-08T04, 2026-12-08T05, 2026-12-08T06, 2026-12-08T07, 2026-12-08T08, 2026-12-08T09, 2026-12-08T10, 2026-12-08T11 | 2026-12-08T01, 2026-12-08T02, 2026-12-08T04, 2026-12-08T05, 2026-12-08T07, 2026-12-08T08, 2026-12-08T10, 2026-12-08T11 |

Rule: pass if >= 30 wet hours (>= 0.1 mm), >= 95% of them rebuild within 0.051 mm, and (6-hourly and hourly models) >= 95% of hours from 06z runs
A failing model is refused by the scorer (`backtest_score.gate_passed`). Mismatched hours list the other fetched runs that would have matched (`other_runs_matching` in the JSON).
