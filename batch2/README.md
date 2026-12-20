# Blind replay, batch 2 inputs (research/PLAN.md §7 "Batch 2")

Written by `pipeline/replay.py` before any batch 2 forecast was made; the formula was frozen first (`formula/`, 90379ed).

- `eligible.csv`, `eligible_counts.csv`: committed on their own (29d0638) before the draw.
- `picks.csv`, `strata_shares.csv`: the draw (64da468), seed 20261220, B01..B60; a rerun was byte-identical.
- `packets/<id>.md`, `.json`: the forecaster's packet (replay-v2); `packets/<id>.block.json`: §8's machine-readable
  block for `formula-rows`, never given to the forecaster. `manifest.json`: sha256 of all three per packet and what
  each lacks. Built at main ff8cb02 (PR 82's year-range scrub), on Windows with UTF-8 and LF forced for text files
  (no pipeline code changed), so the bytes match a Linux build; a rebuild from the same cache was byte-identical.
  No packet holds a year (`replay.leaks`).
Forecasters get only their packet, the playbook copy and `replay.py cases` output; never this branch.
