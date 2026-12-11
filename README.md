# Storm Chaser

A meteorologist-and-chaser assistant for Aybars (Denver): catch the right Rockies storm cycles, early
enough to plan, and say GO / WATCH / SKIP with a best day.

- **Tier 1:** the one longer trip with Sarah (and the dog): Alta/Snowbird or Jackson Hole/Targhee.
- **Tier 2:** solo ski-bum trips (2–4 days), same two destinations; 1–2 a season.
- **Tier 3:** Colorado day trips: Winter Park, Copper, A-Basin; Aspen (Highlands) and Steamboat in range.
- Taos is parked. Details and working agreements: `ROADMAP.md`.

This repo is the single source of truth. The Claude Project reads it, scheduled runs read and write
it, and every call the system makes is logged in `live/` and checked against what happened.

## Start here
1. `ROADMAP.md`: purpose, tiers, rhythm (incl. timing: scheduled updates after ~9:30 am MT), rule
   format, pipeline plan, working agreements.
2. `playbook/decide.md`: the one-page front door.
3. `TODO.md`: what's next, with priorities.
4. `pipeline/README.md`: what data is flowing and what isn't.

## Layout

```
ROADMAP.md           Purpose, trip tiers, rhythm, rule format, pipeline plan. Read first.
TODO.md              Working list and priorities.
CLAUDE.md            Instructions for Claude sessions in this repo.
PROJECT_INSTRUCTIONS.md  Text to paste into the claude.ai Project's instructions.
playbook/
  decide.md          One-page GO / WATCH / SKIP front door.
  method.md          How to reason about a storm, step by step.
  patterns.md        Storm patterns (P1–P8) and what each does to ski quality.
  model-trust.md     Which tools to trust, by pattern, phase and lead time.
  chase-rules.md     Aybars's personal rules, tiers, past chases.
  sources.md         Where data and expert writing come from; tool notes, URLs and site codes.
  sites/             alta-snowbird, jackson, colorado-local.
  forecasters/       Jim Steenburgh, Evan Thayer, Alan Smith, Joel Gratz, Sam Collentine, NWS.
cases/               Past storm cycles (utah/, jackson/, colorado/), cases/_template.md,
                     HOW-TO-HARVEST.md, BACKLOG.md.
live/                Calls made before a storm, then verified. live/_template.md.
pipeline/            Data feed: README (status), PROPOSAL (lanes, effort ladder), plume archiver,
                     Utah text products, 700 hPa flow table, SNOTEL observations.
.github/workflows/   GitHub Actions (plumes.yml, flow.yml, obs.yml).
```

Branch `plumes`: generated rolling 7-day archive of University of Utah plume images (see
`pipeline/README.md`). Branch `flow`: generated 700 hPa flow tables (lane B; start at
`latest/summary.md`). Branch `obs`: SNOTEL observations (`latest/obs.md`). Don't edit these by hand.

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
