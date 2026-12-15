# Hours fill for Utah NW-flow index rows, Dec 15 2026 (workstream 4)

Tried: fill the blank Hours cell of the 28 Utah index rows with NW in Flow 700 from the duration stated
in the day-before NWS Salt Lake City discussion (IMPROVE.md, NW-flow duration item). Sonnet 5.5, strict
rule: a start and an end (or an explicit length) must both be stated.

Result: 2 of 28 filled (both 24 h, both resting on an inferred start; **not applied to the cases**).
13 rows: start or end given only as "later Monday", "early Tuesday" and the like. 4 rows: more than one
defensible length. 9 rows: no NW-flow duration stated, or the row is not a NW phase. `evidence.md` has the
quote or the reason for every row; `hours.patch` is the unapplied change.

Conclusion: the item's premise ("SLC discussions usually state the expected NW-flow duration at D-1") does
not hold in a form that converts to hours. A measured duration from model 700 hPa wind is the likely
replacement, at lead 0 only for past storms (the archive probe found no 700 hPa at past leads).
