---
id: REGION-YYYY-MM-DD
region:
sites: []
storm_window: YYYY-MM-DD to YYYY-MM-DD
logged: YYYY-MM-DD HH:MM MT     # when the call was made, before the storm
verified: no                    # set to yes after the check
patterns: []
---

# Title

## Expert calls (as of logging)
| Source | Posted | Call | Confidence / caveats |
|---|---|---|---|

## Model spread (as of logging)
| Model | Site | Amount | Notes |
|---|---|---|---|

## System call
The system's own call, written before the storm so it can be scored.

- **Most likely:**
- **Range:**
- **Upside / downside triggers:**
- **Quality:** (density stack, wind effect)
- **Chase call:** GO / WATCH / SKIP — and the best day if going.

## Verification (fill in after)
| Measure | Called | Observed | Source |
|---|---|---|---|

Terrain openings (resort Instagram / lift status, EXECUTE and the day after): which zones opened
when, versus the site notes in `playbook/sites/`.

## Score and lessons
- Total: hit / high / low (observed inside the stated range?)
- Confidence stated: low / medium / high, and was it earned?
- Chase call: right / wrong, and why
- Blind second forecast (Tier 1–2 COMMIT): its call vs ours vs what happened
- Inputs that moved the call, and whether they were right
- Lookalikes cited (`cases/INDEX.md`): did they point the right way, wrong way, or not help?
- Lessons → which playbook rules to update

## Index
Fill at verification, one row per phase (format and vocabulary in `cases/_template.md`; every cell
from this file or the verification sources, – when unknown). Then run `python3 cases/build_index.py`
and commit `cases/INDEX.md` with the verification (the lint job fails if it's stale). Then dispatch the
`archive700` workflow so this call gets the archived 700 mb column (steps in `TODO.md`, Case index).
Filed for: live

| Date | Phase | Type | Flow 700 | 700 T | Hours | Track | Families | Snow level | Base | D-1 call → fell | Ratio | Closest | Skied |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
