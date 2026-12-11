# Storm Chaser

A meteorologist-and-chaser assistant for catching Rockies storm cycles from Denver.
Top targets: **Alta/Snowbird** and **Jackson Hole/Targhee**. Local baseline: Winter Park,
Copper, A-Basin. Also in range: Aspen, Steamboat, Taos (wildcard).

This repo is the single source of truth. The Claude Project reads it, scheduled forecast
runs read it, and every call the system makes gets logged here and checked against what
actually happened.

## Layout

```
ROADMAP.md           Purpose, trip tiers, rhythm, rule format, pipeline plan. Read first.
playbook/
  decide.md          One-page GO / WATCH / SKIP front door.
  method.md          How to reason about a storm, step by step.
  patterns.md        Storm patterns and what each one does to ski quality.
  model-trust.md     Which tools to trust, by pattern, phase and lead time.
  chase-rules.md     Aybars's personal rules: costs, deal-breakers, local baseline.
  sources.md         Where the data and expert writing come from.
  sites/             One file per target: what loads it, local effects, known biases.
  forecasters/       How each expert forecaster tends to call storms.
cases/               Past storm cycles, one file each, using cases/_template.md.
  utah/  jackson/
live/                Calls made before a storm, then checked after. Uses live/_template.md.
pipeline/            Data feed code (phase 2).
```

## Evidence tags

Every rule in the playbook says where it came from, so weak rules can be spotted and
strong ones trusted:

| Tag | Meaning |
|---|---|
| `[case:N]` | Backed by N filed cases in `cases/` or verified `live/` logs. |
| `[expert: name, date]` | Stated by a named forecaster. Not yet checked against our cases. |
| `[prior]` | General meteorology or climatology. Plausible, unverified for this system. |
| `[yours]` | From Aybars's own chase experience. |
| `[contradicted: N]` | Cases that went against the rule. Review when this grows. |

Each rule also carries a **status** (prior, expert, yours, observed, working, trusted); the
promotion ladder is in `ROADMAP.md`. A rule is promoted when cases back it up across seasons and
demoted or rewritten when cases contradict it. Every change to a rule should cite the case that
caused it.
