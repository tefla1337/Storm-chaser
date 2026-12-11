# Storm Chaser

**A personal mountain meteorologist. It tells me which Rockies storm to chase, which day to ski,
and how sure it is, early enough to actually plan the trip.**

I live in Denver. Every winter there are a handful of storm cycles worth an 8-hour drive to Alta or
Jackson, and many more that look great in an app but ski like wet cement or wind board. This
system's job is to tell those apart early enough to plan around, and to get better at it with every
storm.

It runs on Claude (a Claude Project plus scheduled Claude runs) and GitHub Actions. This repo is its
brain: the playbook, the data feeds, and every call it has made.

## What it produces

At about 10 am MT every morning, a brief comes to my phone. Its first line is the headline. Here's
the top of the first brief (Dec 11, 2026):

> - **Jackson:** WATCH (low) · ski Wed 12/16, the calm cold morning after a 5-day cycle
> - **Alta/Snowbird:** SKIP · Sat storm is one-and-done
> - **Colorado:** no trip · Steamboat best (4–8" Sat AM), but terrain is tiny everywhere
> - **Coming up:** Dec 18–23 looks like the first big West-wide storm stretch

After that comes a plain-English read of what the weather is doing, then a section per place and the
two-week picture. Every number is the system's own call, and the brief shows what went into it:

> **Steamboat:** 5–9" Sat AM (OpenSnow 4–8 · Euro ens ~9 · GFS ens ~4 · Joel flags upside)

Full example: [`live/briefs/2026-12-11.md`](live/briefs/2026-12-11.md).

## What makes it different

1. **It forecasts ski quality, not inches.** A 30" storm can ski worse than a 12" one. Every call
   checks the density stack (light snow on top of dense is good, "right side up"; the reverse is
   bad), ridge-top wind during the heaviest snow (wind board, lift holds), snow level against the
   base area, base depth, and whether the canyon or pass will be open. Eight storm patterns
   ([`playbook/patterns.md`](playbook/patterns.md)) say what each setup does to the skiing. One of
   them is my favorite target, the *cycle finale*: the last storm of a cycle lands on a deep base,
   then it turns cold and calm.

2. **It layers sources instead of repeating one.** Anyone can read OpenSnow in two minutes. Weighing
   it against five model ensembles, the University of Utah's downscaled snow ensemble, the NWS
   discussions and each forecaster's track record takes much longer. The system does that, then
   says where it disagrees and why.

3. **It knows which tool to trust, and when.** Trust is set by storm pattern, storm phase and lead
   time, and the playbook tracks known biases. Two examples: cold northwest flow in Little
   Cottonwood beats the blended forecasts, and NWS Riverton runs high on range-wide totals in warm
   storms. At 5–7 days out, only ensemble trends and pattern discussions mean much, and the
   system says so.

4. **It keeps score.** Any call that could change a decision is logged in [`live/`](live/) *before*
   the storm and checked *after* it. Each playbook rule carries evidence tags and a status (prior →
   expert → observed → working → trusted). Rules move up, move down or get rewritten as cases come
   in, and one season can't make a rule trusted.

5. **It studied history before making its first call.** It has 31 past storm cycles in Utah, Jackson
   and Colorado (mostly 2022–26), rebuilt from the forecasters' own posts: what they called, how the
   storm tracked, what fell and how it skied. Every pattern cites the cases behind it.

6. **It's built around real decisions.** There are three trip tiers, each with its own bar and notice
   window:
   - **Tier 1:** the one longer trip with Sarah and the dog. Soft plan 5–7 days out, commit at 2–3.
   - **Tier 2:** solo ski-bum trips, 2–4 days. They have to clearly beat Colorado.
   - **Tier 3:** Colorado day trips.

   The bar moves with the season: a great storm in a thin December isn't a great storm in a deep
   March.

7. **Rules are defaults, not vetoes.** Missing a great storm is worse than cancelling a soft plan. If
   a storm looks exceptional on its own evidence, it becomes a WATCH that names the rule it's
   overriding, and the override is scored like any other call.

8. **It's cheap to run.** GitHub Actions collect the data, at no AI cost and with no laptop needed.
   They boil raw model output down to small tables, so the daily Claude run reads a few thousand
   tokens of numbers instead of hundreds of images. Effort scales with the storm: a dry week gets a
   quick look, and a Tier 1 candidate gets the full workup.

## How it works

```mermaid
flowchart LR
  subgraph Feeds["Data feeds (GitHub Actions, no AI cost)"]
    A["Utah Snow Ensemble plumes,<br/>Alta numbers, lake effect"]
    B["5 global ensembles →<br/>700 hPa flow + run-to-run trend"]
    O["SNOTEL observations"]
  end
  X["Expert reads: NWS, WPC/CPC,<br/>OpenSnow, Jim Steenburgh"]
  P[("Playbook: patterns,<br/>model trust, sites, forecasters")]
  C[("31 historical cases")]
  Feeds --> S["Daily scan ~10 am MT<br/>(+3:15 pm second look)"]
  X --> S
  P --> S
  S --> Br["Brief → phone"]
  S --> L["live/ calls"]
  L --> V["Verify after the storm"]
  V --> P
  C --> P
```

| Feed | Source | How often |
|---|---|---|
| Snow plumes, 9 sites | University of Utah Snow Ensemble (+ RRFS when a storm is close) | Every 2 h |
| Alta-Collins ensemble numbers, lake-effect guidance | University of Utah | Every 2 h |
| 700 hPa wind, temperature, agreement, run-to-run trend, 8 sites | Open-Meteo: ECMWF IFS ENS, AIFS ENS, GEFS, AI GEFS, WeatherNext 2 | After the 00z and 12z runs |
| Snow observations, 11 stations | SNOTEL | 3× daily |
| Pattern outlooks | WPC (days 3–7), CPC (days 6–14) | Daily |
| Expert reads | NWS (Salt Lake, Riverton, Boulder, Grand Junction), OpenSnow, Jim Steenburgh's blog | Daily, after ~9:30 am MT |

**Rhythm:** a daily brief. Each storm gets a log that moves through WATCH (4–6 days out), COMMIT
(2–3) and EXECUTE (0–1), with verification within two days after. There's a weekly season note and
a monthly playbook review. Details: [`ROADMAP.md`](ROADMAP.md), [`pipeline/`](pipeline/).

## Roadmap

**Shipped (Dec 2026)**
- Playbook: 8 storm patterns, model-trust cards, site and forecaster files, 31 cases.
- Data feeds: Utah plumes and Alta numbers, five-ensemble flow and trend tables, SNOTEL, WPC/CPC.
- Daily brief with phone notification, plus an afternoon second look when a storm is close.
- Live calls with before/after verification.

**Next**
- Test the feeds and confidence ratings on the first real calls (Utah and Colorado Dec 12, Jackson
  Dec 16).
- National Blend of Models at every resort, as the baseline the forecasters adjust from.
- WeatherBell ensemble trend reads when a storm is 3–10 days out.
- Terrain-opening knowledge per resort: what opens late after storms, and why.
- Grow the case library by 3–5 storms a day, aimed at known gaps.

**Later**
- A rarity score: is this forecast cycle a top-5% event? Built from Alta-Collins and SNOTEL history.
- 2 km Colorado model points (CAIC WRF) for day-trip timing.
- More local voices (Seth's Weather Report).

## Repo map

```
ROADMAP.md           Purpose, trip tiers, rhythm, rule format, pipeline plan. Read first.
TODO.md              Working list and priorities.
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
                     Seth Linden, Chris Horner, NWS.
cases/               Past storm cycles (utah/, jackson/, colorado/), template, BACKLOG.md.
live/                Calls before a storm, then verified; briefs/, radar.md, season notes.
pipeline/            Data feeds: README (status), PROPOSAL (lanes, effort ladder), SCAN (daily
                     run), fetchers.
.github/workflows/   GitHub Actions (plumes.yml, flow.yml, obs.yml).
```

Generated branches (don't edit by hand): `plumes` (rolling 7-day Utah plume archive and Alta text),
`flow` (700 hPa flow and trend tables; start at `latest/summary.md`), `obs` (SNOTEL;
`latest/obs.md`).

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
