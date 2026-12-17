# Blind replay inputs (research/PLAN.md section 7)

Written by `pipeline/replay.py` (branch `research/replay-code`, f5874b2) before any replay forecast was made.
Forecast data and public stakes only: no resort record, no observation valid after an issue time.

- `picks.csv`: the 36 main and 12 surprise replays (seed 20261217; rules in the script's header). The surprise set was
  picked on the outcome (`stakes/resort_days_6in.csv`) and is never pooled with the main set.
- `strata_shares.csv`: each stratum's share of all eligible issue days, for reweighting.
- `packets/<id>.md` and `.json`: what each forecaster gets (no year); `manifest.json`: their sha256.
- `baseline.csv`: the raw Blend for the rows: 24 h ASNOW and qmd water per report morning, qmd water per SNOTEL day.
Forecasters get only their packets, the playbook copy and `replay.py cases` output; never this branch.
