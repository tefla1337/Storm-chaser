# Storm Chaser

A forecasting and decision system for chasing mountain snowstorms in the Wasatch (Alta, Snowbird),
the Tetons (Jackson Hole) and Colorado. It turns ensemble output, NWS discussions and forecaster
write-ups into a **GO / WATCH / SKIP** call with a best day, a range, a most-likely value and a stated
confidence. Every call with a real snow signal (most-likely water ≥ 0.15" or a WATCH) is logged before the
storm and scored against what fell.

## The short version

Snow apps report totals. Totals don't decide whether a storm is worth a multi-day trip. What decides
it is the order the snow falls in (light on dense skis well, dense on light doesn't), wind during the
heaviest snow, the snow level, the base underneath, and whether the road stays open. Storm Chaser
reads the same inputs a mountain forecaster reads and weighs them against a playbook built from 41
past storm cycles. Each morning it issues one call per region. It writes each forecast down before
the storm and checks it afterward, so its rules gain or lose trust on evidence rather than on
opinion.

## How it works

![System architecture: sources → GitHub Actions ingest → scheduled Claude scan → live/ outputs, with knowledge and feedback loops](docs/img/architecture.svg)

**Ingest.** Four GitHub Actions pull model and station data and reduce it to small markdown tables on
generated branches (`plumes`, `flow`, `obs`, `climo`). No LLM runs in this layer. The daily scan
reads a few thousand tokens of numbers instead of hundreds of charts. GitHub's cron drops runs, so an
external scheduler dispatches the main workflows as a backup.

**Scan.** A scheduled Claude run ([`pipeline/SCAN.md`](pipeline/SCAN.md)) at 10:00 MT, with a second
look at 17:17 MT after the 12z runs. It follows [`playbook/method.md`](playbook/method.md): big picture
→ split the storm into phases → pick the tool to trust for each phase → a range with a most-likely
value and confidence → ski quality → the call against the trip tier's bar. Expert inputs are weighed,
not repeated: the brief says where it agrees with the NWS or OpenSnow, where it doesn't, and why.
Signed-in sources (OpenSnow, WeatherBell) are read through a desktop browser on an always-on machine,
so no credentials live in GitHub.

**Knowledge.** The playbook is a set of rule cards: storm patterns, tool trust by setup and lead
time, site access, and per-forecaster scorecards. The case library holds past storm cycles, split
into phases in [`cases/INDEX.md`](cases/INDEX.md).

**Outputs.** A daily brief (pushed to a phone), an append-only forecast log
([`live/forecasts.csv`](live/forecasts.csv)), and a storm log in `live/` for any storm that could
change a trip.

**Feedback.** Storm logs are verified one to two days after the storm. An automatic scorecard compares
every logged forecast with SNOTEL and with the National Blend of Models (NBM) as it stood at issue
time. Verified calls count as evidence for the rules, the same as cases.

## One storm, by lead time

![A storm's lifecycle: radar, watch, commit, execute, verify; tools trusted at each lead, trip-tier decision windows, and what gets written](docs/img/lifecycle.svg)

Forecast skill in the mountains drops off fast with lead time, so the system changes what it trusts as
a storm gets closer ([`playbook/model-trust.md`](playbook/model-trust.md)). At 7–14 days, ensembles
give a pattern and a storm-signal probability, never totals. At 4–6 days, the run-to-run trend and the
agreement between ensembles matter more than any one number. At 2–3 days, the downscaled Utah Snow
Ensemble, NWS discussions and expert write-ups give phases, snow levels and density. Inside two days,
convection-allowing models, observations and avalanche forecasts give timing, rates, wind and
closures.

Trips come in three tiers, and each has its own bar and notice window
([`ROADMAP.md`](ROADMAP.md) §1):
- **Tier 1** is the longest trip of the season. It gets a soft plan at 5–7 days and a commit at 2–3.
  Its bar is plausibly the season's best cycle.
- **Tier 2** is an out-of-state trip of 2–4 days. It has to clearly beat the local option.
- **Tier 3** is a Colorado day trip, decided the day before.

## Design choices

1. **Ski quality is the target, totals are an input.** Every call checks:
   - the density stack ([P2 upside down, P3 right side up](playbook/patterns.md));
   - 700 mb wind during the peak snowfall rates (P6; at the JHMR tram, 60–80 kt has meant 70–90 mph
     gusts and wind-affected snow);
   - snow level against base and mid-mountain;
   - base depth;
   - access: SR-210, Teton Pass, I-80 and I-70.

2. **Tool trust is conditional.** It depends on the pattern, the phase and the lead time, and the
   playbook records known biases. Two examples:
   - Cold northwest flow in Little Cottonwood has run above the blend in 7 cases, with one against.
     That miss was a half-day event, so duration is probably the condition.
   - NWS Riverton runs high on range-wide totals in warm storms.

3. **Cases are evidence, not anecdotes.** The library holds 41 cycles from 8 seasons (2016–17 to
   2025–26; 2019–20 and 2021–22 are missing). Each was rebuilt from what the forecasters published at
   the time, NWS discussions, avalanche-center write-ups and resort reports. Every case is split into
   phases in the index, and nothing is inferred: if a source didn't say, the cell stays `–`. Lookalike
   phases widen the range and show how a storm may ski. Rule cards set the most-likely number. The
   library leans toward 2024–26 (25 of the 41 cases), and the index records why each case was filed,
   so that sampling bias stays visible.

4. **Every logged number is scored.** The brief appends each site amount with a real signal (most-likely
   water ≥ 0.15" or a WATCH) to `forecasts.csv` before its window opens; the scores are conditional on
   that rule, and storms that fell with no row are listed as misses. `score_forecasts.py` scores each one against SNOTEL water and against the NBM: range hit
   rate and bias, broken down by confidence, lead time and site. That shows whether the system adds
   anything over the baseline it adjusts from.

5. **Rules are cards on an evidence ladder.** The ladder runs prior → expert → observed → working →
   trusted. "Trusted" needs 4 or more cases across at least two seasons, with fewer than a quarter
   against, and one season can't make a rule trusted. Rules are defaults, not vetoes. A storm that
   looks exceptional on its own evidence becomes a WATCH that names the rule it overrides, and the
   override is scored like any other call.

6. **The system is built to be argued with.** It has three checks:
   - An independent critic run reviews it twice a week ([`pipeline/REVIEW.md`](pipeline/REVIEW.md)).
     It triages [`IMPROVE.md`](IMPROVE.md), which is capped at about 15 open items.
   - Every working session ends with one critic note.
   - At COMMIT for Tier 1–2 trips, a second forecaster that hasn't seen the first call makes its own,
     and both are scored.

7. **Cost scales with the storm.** A dry week gets the daily tables and the expert posts. A storm on
   the radar adds plume images and WeatherBell run-to-run charts. A possible Tier 1 gets the full
   workup ([`pipeline/PROPOSAL.md`](pipeline/PROPOSAL.md), effort ladder).

## Example output

The headline of the Dec 13, 2026 brief:

> **Nothing worth a trip this week. The best local morning is Wednesday, and it favors Steamboat and
> Aspen over the I-70 hills. The one to think about is Dec 22–23: the cold end of the first real
> storm cycle of the month, probably in Utah.**

Site lines show what went into each number (Dec 11 brief):

> **Steamboat:** 5–9" Sat AM (OpenSnow 4–8 · Euro ens ~9 · GFS ens ~4 · Joel flags upside, since its
> lower elevation is warm enough to grow flakes well)

The next brief reports how the last call did. On Dec 13, Alta came in at 17" against a 9–14" call,
above the top of the range. That's the cold northwest-flow bias the playbook already flags; the call
didn't lean high enough. Full briefs: [`live/briefs/`](live/briefs/).

## Status (Dec 13, 2026)

- The system has run daily since Dec 11. Three storm logs are open: Utah and Colorado Dec 12
  (Utah verified Tue Dec 15) and Jackson Dec 16 (verified Fri Dec 18).
- No call has been formally verified yet. Until 3–5 are, the playbook rests on harvested cases and
  expert claims.
- Early pattern: the ranges have been the model envelope, and outcomes have landed on its edges
  (IMPROVE.md).
- New builds are on hold and case harvesting is paused until 3–5 storms are verified.

## Data feeds

| Feed | Source | Cadence | Output |
|---|---|---|---|
| Snow plumes (9 sites), Alta-Collins ensemble text, lake-effect guidance | University of Utah Snow Ensemble (+ RRFS inside ~60 h) | Hourly | `plumes` branch |
| 700 mb wind, temperature, member agreement, run-to-run trend (8 sites) | Open-Meteo: ECMWF IFS ENS, AIFS ENS, GEFS, AI GEFS, WeatherNext 2 | After 00z / 12z | `flow` branch |
| NBM by site | Open-Meteo | With the flow job | `flow/latest/nbm.md` |
| Snow depth and water (11 stations) | NRCS SNOTEL | 3× daily | `obs` branch |
| Forecast scorecard | `live/forecasts.csv` vs SNOTEL and NBM | Daily | `obs/latest/scorecard.md` |
| Rarity tiers | Alta-Collins daily since 2004–05, SNOTEL | Weekly | `climo` branch |
| Pattern outlooks | WPC (days 3–7), CPC (days 6–14), IEM archive | Daily | read by the scan |
| Expert reads | NWS AFDs (SLC, RIW, BOU, GJT), OpenSnow, Jim Steenburgh; Seth Linden for Colorado | Daily, after ~9:30 MT | read by the scan |

**Rhythm:**
- A daily brief.
- A storm log for each storm that could change a trip. It moves through WATCH (4–6 days out),
  COMMIT (2–3) and EXECUTE (0–1), and gets verified within two days after.
- A weekly season note: base, snowpack and the season's bar.
- The critic run, twice a week.
- A monthly playbook review: promote, demote, prune.

## Roadmap

**Next**
- Score the first live calls and read the first scorecard. Test the case index on a real storm.
- Find out which inputs actually moved a call and drop the ones that never do.
- Check whether "high confidence" earns its name and whether stated ranges catch about 80% of
  outcomes.
- Fill in NW-flow duration for the Utah cases (the open condition on the Little Cottonwood rule).

**Later**
- 2 km CAIC WRF points for Colorado day-trip timing.
- A weekly look at weeks 2–4, framed as tendencies with their low skill stated.
- Restart harvesting: the missing seasons and the gaps in [`cases/BACKLOG.md`](cases/BACKLOG.md).

## Repo map

```
ROADMAP.md           Purpose, trip tiers, rhythm, rule format and ladder, pipeline plan. Read first.
TODO.md              Working list and priorities.
DECISIONS.md         Every decision Aybars has made, newest first, with where it lives.
IMPROVE.md           Critic backlog (capped) and open questions.
CLAUDE.md            Instructions for Claude sessions in this repo.
PROJECT_INSTRUCTIONS.md  Text for the claude.ai Project's instructions.
playbook/
  decide.md          One-page GO / WATCH / SKIP front door.
  method.md          The reasoning procedure, step by step.
  patterns.md        Storm patterns P1–P8 and what each does to ski quality.
  model-trust.md     Tool trust by pattern, phase and lead time.
  chase-rules.md     Trip tiers, bars, past chases.
  sources.md         Data and expert sources; URLs, site codes, tool notes.
  sites/             alta-snowbird, jackson, colorado-local: access, terrain openings.
  forecasters/       Jim Steenburgh, Evan Thayer, Alan Smith, Joel Gratz, Sam Collentine,
                     Seth Linden, Chris Horner, NWS: tendencies and scorecards.
cases/               Storm cycles by region; _template.md, HOW-TO-HARVEST.md, BACKLOG.md,
                     INDEX.md (built by build_index.py), lint_cases.py, archive700.json.
live/                Storm logs, briefs/, forecasts.csv, radar.md, season notes.
pipeline/            README (status), PROPOSAL (lanes, effort ladder), SCAN (daily run),
                     REVIEW (critic run), RARITY, fetchers, score_forecasts.py.
docs/img/            README diagrams and the scripts that draw them.
.github/workflows/   plumes, flow, obs, climo, lint, archive700.
```

Generated branches (don't edit by hand): `plumes`, `flow` (start at `latest/summary.md`), `obs`
(`latest/obs.md`, `latest/scorecard.md`), `climo` (`latest/climo.md`).

## Evidence tags

| Tag | Meaning |
|---|---|
| `[case:N ...]` | Backed by N filed cases or verified `live/` logs, listed by id. |
| `[expert: name, date]` | Stated by a named forecaster; not yet checked against cases. |
| `[prior]` | General meteorology; plausible, unverified here. |
| `[yours]` | From the owner's own chases. |
| `[contradicted: N ...]` | Cases that went against the rule. |

Rule-card format and the promotion ladder: [`ROADMAP.md`](ROADMAP.md) §3. Every change to a rule cites
the case or verified call that caused it.

## Glossary

| Term | Meaning |
|---|---|
| Ensemble | One model run many times with perturbed starting conditions; the spread is the uncertainty. |
| 700 mb | The pressure level near Wasatch and Teton ridge tops (~10,000 ft). Its wind and temperature drive orographic snow and ski quality. |
| AFD | NWS Area Forecast Discussion: the forecasters' reasoning behind the official forecast. |
| NBM | National Blend of Models: the bias-corrected baseline NWS forecasts start from. |
| SLR | Snow-to-liquid ratio. 10:1 is dense; 15–20:1 is light. |
| Density stack | The order of dense and light layers in new snow. Right side up (light on dense) skis well. |
| Wind board | Snow packed by wind during deposition: looks fresh, skis like crust. |
| Interlodge | Alta's order to stay indoors during avalanche control; SR-210 is usually closed too. |
| Cycle finale (P7) | The last storm of a cycle on a deep base, followed by a cold, calm high. |
