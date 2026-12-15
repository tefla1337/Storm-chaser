# Reconstruction gate (forecast rebuilt from forecast; no observation used)

Each stitched `precipitation_previous_dayK` hour (K = 2..7, 8 sites) whose source run, by the rule in `backtest_score.source_run`, is one of the whole runs fetched is compared with that run's value.

| model | result | wet hours rebuilt | hours from 06z runs rebuilt | all hours rebuilt | runs | runs missing |
|---|---|---|---|---|---|---|
| IFS 0.25 | PASS | 222/222 | 384/384 | 1712/1712 | 2026-12-06T00, 2026-12-06T06, 2026-12-06T12, 2026-12-06T18, 2026-12-07T00, 2026-12-07T06 | – |
| GFS | PASS | 482/482 | 576/576 | 1728/1728 | 2026-12-06T00, 2026-12-06T06, 2026-12-06T12, 2026-12-06T18, 2026-12-07T00, 2026-12-07T06 | – |
| GEM | PASS | 530/530 | 0/0 | 2304/2304 | 2026-12-05T12, 2026-12-06T00, 2026-12-06T12, 2026-12-07T00 | – |
| Blend | PASS | 111/111 | 48/48 | 384/384 | 2026-12-07T00, 2026-12-07T03, 2026-12-07T06, 2026-12-07T09, 2026-12-07T12, 2026-12-07T15, 2026-12-07T18, 2026-12-07T21 | – |

Rule: pass if >= 30 wet hours (>= 0.1 mm), >= 95% of them rebuild within 0.051 mm, and (6-hourly and hourly models) >= 95% of hours from 06z runs
A failing model is refused by the scorer (`backtest_score.gate_passed`). Mismatched hours list the other fetched runs that would have matched (`other_runs_matching` in the JSON).
