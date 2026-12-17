# Blind replay inputs (research/PLAN.md section 7)

Written by `pipeline/replay.py` (branch `research/replay-code`, 468316c; final §7 text of research/replay-design
fd64e0d) before any replay forecast was made. Forecast data and public stakes only: no resort record, no observation
valid after an issue time.

- `eligible.csv`, `eligible_counts.csv`: every eligible region-day and the count per region and season. Committed on
  its own (a99b634) before the draw was re-run from it. The first draw (5e63372) predates that commit; the re-run
  from the committed list gave byte-identical `picks.csv` and `strata_shares.csv`.
- `picks.csv`: the 36 main and 12 surprise replays (seed 20261217; rules in the script's header). Replay ids are a
  seeded shuffle over both sets, so an id says nothing about set. The surprise set was picked on the outcome
  (`stakes/resort_days_6in.csv`) and is never pooled with the main set.
- `strata_shares.csv`: each stratum's share of all eligible issue days, for the reweighted description.
- `packets/<id>.md` and `.json`: what each forecaster gets (no year, no set or stratum; nothing published after
  09:30 MT on day 0); `manifest.json`: their sha256.
- `baseline.csv`: the raw NBM from the 06z run of D: ASNOW per report morning where the run's periods start and end
  on the stake's report hour (`snow_morning`), qmd p10/p50/p90 per SNOTEL day (`snotel_day`).
  `baseline_left_out.csv`: the report mornings with no NBM snow row, and why.
Forecasters get only their packet, the playbook copy and `replay.py cases` output; never this branch.
