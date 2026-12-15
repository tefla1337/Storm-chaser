# Extraction sample, Dec 15 2026 (workstream 3 gate)

30 day-before NWS discussions for storms in the case library (12 SLC, 12 RIW, 3 GJT, 3 BOU; `texts/`),
extracted independently under `SPEC.md` by Fable (reference), Sonnet 5.5 and Haiku 5.5. Compared file by
file on the multiset of (unit, low, high) with `compare.py`.

| Pass | Records | Files matching the reference on every number |
|---|---|---|
| Haiku 5.5 | 108 | 28 of 30 |
| Sonnet 5.5 | 95 | 24 of 30 |

- No pass produced a number that is not in the text, and no pass misread a number.
- Five of Sonnet's six differing files are cases the spec did not cover (amounts attached to a
  probability, an unlabeled moisture figure, a warning criterion, a superseded amount): it skipped, the
  other two kept. One file (21) differs on a truly ambiguous phrase ("a wet slushy coating to an inch or
  two"), where Haiku and Sonnet agree with each other and not with the reference.
- Haiku's other differing file (04): "a range from no snow upwards of 20 inches" read as 20 or more; the
  reference reads it as up to 20.

**What this does not show:** whether each amount was attached to the right place and period (not
compared), which is what scoring needs. And agreement on the uncovered cases is agreement on an
interpretation, not accuracy: the reference is one reader, not ground truth.

**Next:** spec v2 (probability and percentile amounts kept with their probability; precipitable water and
spreads named as excluded; "trace to X", "upwards of", superseded amounts and pointer words defined), then
30 fresh texts with place and period checked, before a model is chosen for the bulk run.
