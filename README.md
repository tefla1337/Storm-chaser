# Storm Chaser

**My own mountain meteorologist. Every morning it tells me whether any storm in the Rockies is worth
the drive, which day to ski, how sure it is, and how the snow will actually ski.**

![How Storm Chaser decides: gather, weigh, decide, keep score, learn](docs/img/how-it-works.svg)

## In plain English

I live in Denver and chase big snowstorms to Utah (Alta and Snowbird) and Wyoming (Jackson Hole).
That's an 8-hour drive and a few days off work, so the storm has to be worth it. A weather app tells
you how many inches are coming. It can't tell you whether those inches will be the best day of the
season or a waste of the trip: heavy wet snow, wind that shuts the lifts, a road closed for
avalanches.

Storm Chaser is an AI weather analyst built to answer that question. Each morning it reads the same
material a professional mountain forecaster would: several computer forecast models, the National
Weather Service, and the human forecasters I follow. It checks them against a playbook built from
41 past storms, then sends one short message to my phone: **GO, WATCH or SKIP**, and the best day.

Think of a good financial advisor. They read every analyst report, know which analysts run too
hot, and keep a record of their own calls so they can't fool themselves. Same idea, for snow.

## Why the inches lie

![Two storms: 30 inches that skis badly vs 12 inches that skis beautifully](docs/img/inches-lie.svg)

How a storm skis depends on more than how much falls:
- **The order the snow comes in.** Light snow on top of heavier snow ("right side up") skis
  beautifully. Heavy snow on top of light snow ("upside down") skis like cement.
- **Wind during the heaviest snow.** It packs the snow into crust and closes the lifts.
- **Whether it rains low on the mountain**, how deep the base already is, and whether the road
  will be open.

The system forecasts all of these, not just the total.

## A real example: 103 inches you couldn't ski

In February 2021, Alta got 103 inches of snow in one week, one of the biggest weeks on record.
The obvious move is to go. But the last storm buried the only road under avalanche debris. The
canyon was closed for two and a half days, everyone up at Alta was ordered indoors for 60 hours,
and both resorts stayed shut for two days. The official forecast had called for far less snow than
fell.

The days to be there were the weekend *before* the lockdown (Sunday was the local forecaster's
best powder day of the season) or the weekend *after* it. That's the kind of call this system
exists to make: not "how much?" but "when, and will I be able to get there?"
([the full case](cases/utah/utah-2021-02-11.md))

## What makes it different

1. **It forecasts the skiing, not just the snow.** Eight storm patterns
   ([`playbook/patterns.md`](playbook/patterns.md)) say what each kind of storm does to ski
   quality. My favorite target is the *cycle finale*: the last storm of a stormy stretch lands on a
   deep base, then it turns cold, calm and sunny.

2. **It weighs sources instead of repeating one.** Anyone can read one forecast in two minutes.
   Comparing five model ensembles, the University of Utah's snow forecasts, the National Blend of
   Models, the NWS discussions and each forecaster's track record takes much longer. The system
   does it every day and says where it disagrees and why.

3. **It knows which forecast to trust, and when.** Trust depends on the type of storm, its phase and
   how far out it is. Two examples from the playbook: cold northwest flow in Little Cottonwood
   Canyon beats the blended forecasts, and at 5–7 days out only the big-picture trend means
   anything, so the system says so.

4. **It remembers past storms.** 41 storm cycles from 2016 to 2026, rebuilt from what the
   forecasters said at the time, what fell and how it skied, are split into 167 storm phases in
   [`cases/INDEX.md`](cases/INDEX.md). When a new storm looks like an old one, the old one shows
   how wide the range should be and how it may ski. Nothing in a case is guessed: if the sources
   didn't say, the cell stays blank.

5. **It keeps score.** Every number it forecasts is logged before the storm
   ([`live/forecasts.csv`](live/forecasts.csv)) and scored automatically against what fell, and
   against the National Weather Service's baseline, so I can see whether it adds anything. Every
   rule carries its evidence and a status (prior → expert → observed → working → trusted), and
   rules move down as well as up.

6. **It criticizes itself.** An independent review run checks the system twice a week. Every
   working session ends with one written critique ([`IMPROVE.md`](IMPROVE.md)). Before a big trip, a
   second forecaster that can't see the first one's work makes its own call, and both get scored.

7. **It's built around real trips, and rules are defaults, not vetoes.** Three trip tiers set the
   bar and the notice needed: Tier 1, the one long trip with Sarah and the dog (soft plan 5–7 days
   out); Tier 2, solo trips that must clearly beat Colorado; Tier 3, Colorado day trips. Missing a
   great storm is worse than cancelling a soft plan, so a storm that looks exceptional becomes a
   WATCH even when a rule says skip.

8. **It's cheap to run.** GitHub Actions collect and shrink the data for free, so the daily AI run
   reads small tables instead of hundreds of charts. Effort scales with the storm: a dry week gets a
   quick look, a possible big trip gets the full workup.

## What a morning brief looks like

It arrives around 10 am MT and opens with the headline. From Sunday, Dec 13, 2026:

> **Nothing worth a trip this week. The best local morning is Wednesday, and it favors Steamboat and
> Aspen over the I-70 hills. The one to think about is Dec 22–23: the cold end of the first real
> storm cycle of the month, probably in Utah.**

Then comes the big picture in plain words, what fell and how the last forecast did, and a section
per place. It owns its misses: on Dec 13 it reported that Alta got 17" against its 9–14".
Full brief: [`live/briefs/2026-12-13.md`](live/briefs/2026-12-13.md).

## Where it stands (Dec 13, 2026)

Built and running daily since Dec 11. What it doesn't have yet is a track record: the first real
calls (Utah and Colorado Dec 12, Jackson Dec 16) get formally verified this week. Until 3–5 storms
are scored, new features are on hold, and harvesting old storms is paused, so the system gets
judged on real storms first.

## Under the hood

| Feed | Source | How often |
|---|---|---|
| Snow plumes, 9 sites; Alta numbers; lake effect | University of Utah Snow Ensemble (+ RRFS when a storm is close) | Hourly |
| 700 mb wind, temperature, agreement and run-to-run trend, 8 sites | Open-Meteo: ECMWF IFS ENS, AIFS ENS, GEFS, AI GEFS, WeatherNext 2 | After the 00z and 12z runs |
| National Blend of Models, 8 sites | Open-Meteo | With the flow feed |
| Snow observations, 11 stations | SNOTEL | 3× daily |
| Forecast scorecard | Our logged forecasts vs SNOTEL and the National Blend | Daily |
| Rarity (how unusual is this storm?) | Alta-Collins daily since 2004–05, plus SNOTEL | Weekly |
| Pattern outlooks | WPC (days 3–7), CPC (days 6–14) | Daily |
| Expert reads | NWS (Salt Lake, Riverton, Boulder, Grand Junction), OpenSnow, Jim Steenburgh; Seth Linden for Colorado storms | Daily, after ~9:30 am MT |

**Rhythm:** the daily brief (~10 am MT) and an afternoon second look after the 12z runs (~5:17 pm
MT, daily through Jan 3 for practice). Each storm worth a trip gets a log that moves through
WATCH (4–6 days out), COMMIT (2–3) and EXECUTE (0–1), then gets verified. Weekly season note,
twice-weekly critic review, monthly playbook review. Details: [`ROADMAP.md`](ROADMAP.md),
[`pipeline/`](pipeline/).

**Plumbing:** GitHub Actions write small tables to generated branches (`plumes`, `flow`, `obs`,
`climo`); an external scheduler backs up GitHub's unreliable cron. Signed-in sources (OpenSnow,
WeatherBell) are read through the Claude desktop app's browser on an always-on computer, so no
passwords live in GitHub. A lint job checks the case library and playbook on every push.

## Roadmap

**Shipped (Dec 2026)**
- Playbook: 8 storm patterns, model-trust cards, site and forecaster files.
- Case library: 41 storms across 8 seasons, with a 167-row phase index for finding lookalikes.
- Data feeds: Utah plumes and Alta numbers, five-ensemble flow and trend tables, National Blend,
  SNOTEL, rarity climatology, WPC/CPC.
- Daily brief to my phone, afternoon second look, live calls with before/after verification,
  automatic forecast scorecard.
- Self-critique: critic notes, twice-weekly review run, blind second forecaster for big trips.

**Now**
- Verify the first live calls (Utah Tue Dec 15, Jackson Fri Dec 18) and read the first scorecard.
- First real test of the case index on a live storm.
- Builds and case harvesting on hold until 3–5 storms are verified.

**Next**
- Find out which inputs actually change a call, and drop the ones that don't.
- Check whether "high confidence" earns its name and whether ranges catch ~80% of outcomes.
- Fill storm-duration hours for the Utah northwest-flow cases (the open question on the Little
  Cottonwood rule).

**Later**
- 2 km Colorado model points for day-trip timing (January).
- A short weekly look at weeks 2–4, framed as tendencies.
- Restart harvesting for the missing seasons (2019–20, 2021–22) and the gaps in
  [`cases/BACKLOG.md`](cases/BACKLOG.md).

## Glossary

| Term | Meaning |
|---|---|
| GO / WATCH / SKIP | Book it / keep an eye on it / not worth the trip. |
| Right side up / upside down | Light snow on top of heavier snow (good) / heavy on top of light (bad). |
| Wind board | Snow packed hard by wind; looks like fresh snow, skis like a crust. |
| Interlodge | Alta's order to stay indoors during avalanche control; the road is usually closed too. |
| Ensemble | One forecast model run dozens of times with small changes; the spread shows the uncertainty. |
| 700 mb | The air around ridge-top height (~10,000 ft); its wind and temperature drive mountain snow. |
| Cycle finale | The last storm of a stormy stretch, followed by cold, calm, clear weather. |

## Repo map

```
README.md            This page. Graphics in docs/img/ (regenerate with the make_*.py scripts there).
ROADMAP.md           Purpose, trip tiers, rhythm, rule format, pipeline plan. Read first.
TODO.md              Working list and priorities.
IMPROVE.md           Critic backlog and questions for me.
CLAUDE.md            Instructions for Claude sessions in this repo.
PROJECT_INSTRUCTIONS.md  Text for the claude.ai Project's instructions.
playbook/
  decide.md          One-page GO / WATCH / SKIP front door.
  method.md          How to reason about a storm, step by step.
  patterns.md        Storm patterns (P1–P8) and what each does to ski quality.
  model-trust.md     Which tools to trust, by pattern, phase and lead time.
  chase-rules.md     Personal rules, tiers, past chases.
  sources.md         Data and expert sources; tool notes, URLs, site codes.
  sites/             alta-snowbird, jackson, colorado-local.
  forecasters/       Jim Steenburgh, Evan Thayer, Alan Smith, Joel Gratz, Sam Collentine,
                     Seth Linden, Chris Horner, NWS: how each forecasts, and their scorecards.
cases/               Past storm cycles (utah/, jackson/, colorado/), template, HOW-TO-HARVEST,
                     BACKLOG, INDEX.md (phase index, built by build_index.py), lint_cases.py.
live/                Calls before a storm, then verified; briefs/, forecasts.csv, radar.md,
                     season notes.
pipeline/            README (status), PROPOSAL, SCAN (daily run), REVIEW (critic run),
                     RARITY, fetchers and the scorer.
.github/workflows/   plumes, flow, obs, climo, lint, archive700.
```

Generated branches (don't edit by hand): `plumes`, `flow` (start at `latest/summary.md`), `obs`
(`latest/obs.md`, `latest/scorecard.md`), `climo` (`latest/climo.md`).

## Evidence tags

| Tag | Meaning |
|---|---|
| `[case:N]` | Backed by N filed cases or verified `live/` logs. |
| `[expert: name, date]` | Stated by a named forecaster; not yet checked against cases. |
| `[prior]` | General meteorology; plausible, unverified here. |
| `[yours]` | From my own chases. |
| `[contradicted: N]` | Cases that went against the rule. |

The promotion ladder and rule-card format are in [`ROADMAP.md`](ROADMAP.md). Every change to a
rule cites the case that caused it.
