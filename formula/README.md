# Combining formula, frozen (research/PLAN.md section 8, label formula-v1)

Frozen before batch 2's eligible list, draw or packets existed. Written by `pipeline/formula_fit.py fit --reviewed` at
main 5792e25 (script sha256 in `script.sha256`, the LF blob on main), research-data 5840c45, run where `private/` is
staged. Aggregates only: coefficients, pooling counts, error aggregates, percentile and odds-rate tables. No row, date,
residual or observed amount.

- `sets/<set>.json`: the four coefficient sets (`all` = the live set; `minus-<season>` predicts that batch 2
  season's rows). Rungs: all F2, minus-2023-24 F2, minus-2024-25 **F0**, minus-2025-26 F2 (F2 did not clear the
  5% bar without 2024-25, so 2024-25 replays get raw NBM's number from the formula; §8 allows rungs to differ).
- `errors.csv`, `summary.md`: every candidate's left-out error by season; 2020-21 and 2021-22 as description.
- `pooling.csv`, `decisions.json`, `coverage.txt`: counts, rung decisions, the `coverage` printout.
- `manifest.json`: sha256 of every file above but README and coverage.txt; its own sha256 is
  `38d7a141b69176657b934bff5408c4b2afe1cd809db096e051e260effdc43dbb` (quoted by §7's reading).

A later fix is a new label and both are scored.
