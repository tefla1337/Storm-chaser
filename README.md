# Storm Chaser

A forecasting and decision system for mountain snowstorms in the Wasatch (Alta and Snowbird),
the Tetons (Jackson Hole) and Colorado. It combines ensemble guidance, forecaster discussions
and observations into a **GO / WATCH / SKIP** call, with a best ski window, a most likely amount,
a range, confidence and the conditions that would change the call.

[The app](https://tefla1337.github.io/Storm-chaser/) · [Newest words](live/overview.md) · [Daily briefs, to Dec 24 2026](live/briefs/) · [Season note](live/season-2026-27.md) · [Decision rules](playbook/decide.md) · [Case index](cases/INDEX.md) · [Live scorecard](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/scorecard.md)

## The short version

A storm can drop two feet over five days and leave only a few fresh inches by the time the upper
mountain opens. A smaller storm that finishes cold and calm just before the lifts start can produce
better skiing. Storm Chaser works out which part of a storm is worth skiing, whether it beats the
Colorado options on the same dates and how long the decision can wait. It records the forecast
before the storm so a skipped trip can be reviewed as closely as one that went ahead.

## System architecture

[![System architecture. Four GitHub Actions publish data to plumes, flow, obs and climo. The scheduled scan combines the branches with direct reads and playbook evidence. Trip review and water scoring use separate records.](docs/img/architecture.svg)](docs/img/architecture.svg)

**Ingest.** Four [GitHub Actions workflows](.github/workflows/) reduce model and station data to
site tables, images and rolling archives on generated branches. No language model runs in this step.
The scan reads the tables first and opens the relevant plots when the tabular summary loses
information, such as two clusters of ensemble members that disagree on snowfall.

**Short-range products.** NOAA runs HRRR and RRFS. The [University of Utah Weather Center](https://weather.utah.edu/)
publishes HRRR-Snow maps, deterministic RRFS guidance and RRFS Snow Ensemble plumes. The
[plume fetcher](pipeline/fetch_plumes.py) archives Utah Snow Ensemble plots routinely. Its separate
RRFS archive covers the sites in [`rrfs_sites`](pipeline/plumes.json): seven sites, kept four days,
during the short-range trial through the January 3, 2027 review.
HRRR and deterministic RRFS charts are direct reads. A successful `plumes` job does not imply
that any short-range product was checked.

**Forecast.** A scheduled Claude run follows [`pipeline/SCAN.md`](pipeline/SCAN.md) around 10:00 MT,
after the morning expert posts, and writes the web app's words, numbers and calls. It reads the latest runs alongside the [playbook](playbook/method.md),
open storm logs, season note and recent decisions. The update states where the forecast departs from
the National Weather Service (NWS), OpenSnow or the model guidance, and why. Subscriber sources
use a signed-in desktop browser. The data workflows run independently of that machine.

**Issue.** The scan commits the [overview](live/overview.md), [state detail](live/states.md), qualifying
[forecast rows](live/forecasts.csv) and [input record](pipeline/issue_record.py) together on `main`.
The input record identifies the archived ensemble cycles, National Blend of Models (NBM) snapshot
and SNOTEL stations. Direct chart reads need a separate note with the cycle and valid hours.
A storm that could change a trip also gets a [storm log](live/_template.md)
with the competing forecasts, assumptions and revisions.

**Verification.** The observations workflow scores water forecasts. A separate review checks
snowfall, ski quality, access and the trip recommendation. Verified phases enter the case index
and can change the evidence for a playbook rule. A good water forecast can still produce a poor
trip call if the lifts stay closed through the best snow.

## One storm, by lead time

[![Radar at 7–14 days, WATCH at 4–6, COMMIT at 2–3, EXECUTE at 0–1 and VERIFY after the storm. RRFS and HRRR can inform both COMMIT and EXECUTE when their valid hours overlap the storm. The lower chart shows the decision windows for all three trip tiers.](docs/img/lifecycle.svg)](docs/img/lifecycle.svg)

[Model trust](playbook/model-trust.md) changes with lead time. At 7–14 days, global ensembles
support a pattern and a storm signal. Site totals wait. At 4–6 days, the scan compares the last
24 and 48 hours of runs and checks whether the model families agree on the track. At 2–3 days,
the downscaled Utah Snow Ensemble, NWS discussions and local forecasts help resolve the phases.

**Match each model run to the storm phase.** A trip can be three days away
while the front that determines its value is only 36 hours out. In that case short-range
guidance can change the COMMIT decision. For the 00, 06, 12 and 18 UTC cycles, the
[deterministic RRFS reaches 84 hours and its ensemble members reach 60](https://www.weather.gov/media/notification/pdf_2026/scn26-48_RRFS_and_REFS_Implementation.pdf).
[HRRR reaches 48 hours on those cycles and 18 on other hourly runs](https://www.emc.ncep.noaa.gov/emc/pages/numerical_forecast_systems/hrrr.php).

For example, Monday’s 12 UTC HRRR ends Wednesday at 05:00 MST. It can cover Tuesday night’s
snowfall but cannot resolve wind at a 09:00 Wednesday opening. Compare only the hours each run
covers, then reassess the open questions against newer runs and observations.

The [Utah storm log](live/utah-2026-12-12.md) includes HRRR and the RRFS ensemble. The
[short-range trial](pipeline/scan/short-range.md#short-range-guidance-trial), through the January 3, 2027 review,
specifies when to repeat those checks, and [model trust](playbook/model-trust.md) says how to weigh
them: RRFS and HRRR lead on timing, while the Utah Snow Ensemble keeps the range for amounts. For Colorado, it compares the leading sites the day before skiing at the morning
scan and again in the afternoon update, when destination and timing can still change.

The [trip tiers](playbook/chase-rules.md) set separate notice windows and thresholds. WATCH keeps
a plan open. GO recommends committing the days. SKIP preserves them for a better window.

| Tier | First notice | Decision | What qualifies |
|---|---|---|---|
| 1 · Long trip | Soft plan 5–7 days out | 2–3 days out | Plausibly the best cycle of the season. One trip, up to 5–6 nights. |
| 2 · Short trip | Heads-up 4–5 days out | 2–3 days out | Clearly beats Colorado and ranks among the season’s best cycles. Typically three nights, once or twice a season. |
| 3 · Colorado day | 1–2 days out | Day before | Best local window at Winter Park, Copper, A-Basin, Aspen or Steamboat. |

For Tiers 1 and 2, the choice is Alta/Snowbird or Jackson Hole Mountain Resort. Grand Targhee
enters the comparison once a Jackson trip is planned. At COMMIT, a second forecaster gets the
inputs without seeing the first call. Both forecasts go on record. If the verdicts differ or totals diverge by more than a third,
the update explains why.

Official route checks cover the planned drive at COMMIT and again on departure morning.
Tier 3 uses the evening before and the morning of the trip. Avalanche forecasts and resort
operations inform the estimate of delayed openings and closures.

## Forecast method and design choices

### Split the storm before estimating the total

The [forecast method](playbook/method.md) separates the warm sector, frontal passage and post-frontal
showers when present. Each gets a local time window, water range, snow-to-liquid
ratio, snow level relative to the mountain, flow direction and wind during peak snowfall.

The order matters. A warm start followed by cold snow can build a supportive layer under light
snow (P3). Reverse the order and a denser surface can bury the lighter layer (P2). Wind during
deposition can pack the snow or delay upper lifts (P6). On a deep base, the first calm morning
after the last front can be the target (P7). The [pattern cards](playbook/patterns.md) cover
these setups and exceptions, including cycles large enough to close the approach roads (P5).

### Interpret the ensemble guidance

- **Terrain.** [`fetch_flow.py`](pipeline/fetch_flow.py) compares the ensemble median height of
  the 700 hPa surface with the model terrain and the target elevation. Below model ground it
  suppresses wind and temperature. Above model ground but below the target, the wind describes
  regional flow. That distinction matters at Jackson, where 700 hPa can lie below the tram summit.
- **Agreement.** The six-hour wet fraction counts members with at least 1 mm of precipitation
  among members with complete data. Below [90% coverage](pipeline/flow.json) the field stays blank.
  A median wind of at least 40 kt with at least half the members wet highlights a period for
  inspection. The flag alone cannot establish a lift hold.
- **Spread.** The [Alta text product](pipeline/fetch_utah_text.py) flags `SKEW` when the water
  interquartile range reaches 0.20 inches and the larger quartile gap is at least 2.5 times
  the smaller one. Pooled percentiles alone cannot identify two model families. The scan checks the
  plume image and reports distinct clusters separately on the days they diverge.

### Match historical phases

As of December 14, 2026, the [index](cases/INDEX.md) covers 167 phases from 41 historical cycles
across eight seasons. The archive overrepresents chases and forecast misses. Unknowns stay
blank or `–`. The archived 700 hPa column comes from short-lead GFS model output.

The scan matches on information available before the event, starting with phase type, flow and
temperature. It then checks track, model families, season stage and base where available. At WATCH
it opens the closest one to three cases. Similar phases inform the range, choice of guidance and
failure modes. Moving the most likely value on that evidence requires at least three close matches
across different seasons pointing the same way. The log records the override.

For example, the Little Cottonwood rule favors the upper half of the range in persistent cold
northwest flow. Seven cases support it and [one contradicts it](cases/utah/utah-2022-11-28.md).
In the exception the flow lasted half a day. In [February 2021](cases/utah/utah-2021-02-11.md)
roughly 48 hours of northwest flow produced 65 inches at Alta. Whether duration explains the split is still open.
The [December review](IMPROVE.md) found duration missing in 24 of 30 Utah northwest-flow rows.

### Separate ski quality from water rarity

At WATCH, the [climatology](pipeline/RARITY.md) compares three- and seven-day totals with
historical thresholds. Notable, rare and very rare correspond to the top 25%, 10% and 3% of
storms in the record. Alta-Collins has a daily record back to 2004–05, so the ski measure is
snow at 10% density or less. Elsewhere the proxy is positive SNOTEL depth change on days averaging
28°F or colder. Settling and station elevation limit that proxy. A cycle can be rare for water
and common for cold snow. The system makes no probability estimate that a cycle will be the
season’s best.

## Example output

The [December 11, 2026 brief](live/briefs/2026-12-11.md) showed the split between model families
ahead of a Friday night front in Colorado.

> **Steamboat:** 5–9" Sat AM (OpenSnow 4–8 · Euro ens ~9 · GFS ens ~4 · Joel flags upside, since its
> lower elevation is warm enough to grow flakes well). Mon–Tue adds 6–10", so Tue is the second
> good morning. Only 4% open on a 15" base.

Steamboat reported 10 inches Saturday morning. The [Colorado log](live/colorado-2026-12-12.md)
also shows Snowmass above its range and Winter Park below. The question for the next storm is
whether the European ensemble’s advantage west of the Divide repeats. This event predates
automatic scoring.

Two other entries illustrate why the original call and observation window matter.

- **Jackson, December 16.** The [December 11 WATCH](live/briefs/2026-12-11.md) targeted a calm
  Wednesday after 18–28 inches over five days. The [December 12 revision](live/briefs/2026-12-12.md)
  put the most likely total at 21 inches, with 3–6 fresh on Wednesday. Only 44% of the mountain
  was open, the cycle ranked as common and northern Colorado also had snow forecast for Wednesday.
  The [call changed to SKIP](live/jackson-2026-12-16.md) even though the best day stayed the same.
- **Alta, December 12.** The [December 13 brief](live/briefs/2026-12-13.md) compared 17 inches
  across two resort reports with a 9–14 inch forecast for Alta-Collins through Saturday evening.
  The [storm log’s preliminary check](live/utah-2026-12-12.md) puts the comparable amount near
  14 inches, at the upper edge of the forecast. The resort comparison overstated the miss.
  Formal verification was still pending at that review.

## Forecast verification

The [scorecard](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/scorecard.md) measures **water in inches at SNOTEL stations**.
The [storm log](live/_template.md) checks upper-mountain snowfall, terrain openings, confidence
and whether the travel decision held up. Station depth includes settling. The scan takes base depth and percent open
from resort reports.

### From an issued row to a score

1. **Log the forecast.** [`live/forecasts.csv`](live/forecasts.csv) is append-only. Every site amount
   an update gives is logged, whatever the amount or the call (from Dec 17 2026; before that, most likely
   water 0.15 inches or WATCH, plus the three home mountains from Dec 16). The key is `issued | site | start | end | source`. Later issues retain
   their own lead times. Blind forecasts have a separate source.
2. **Match the observations.** [`score_forecasts.py`](pipeline/score_forecasts.py) sums daily
   precipitation for each station over the inclusive Mountain Time dates and averages the station
   totals. The recorded station set takes precedence over the current mapping. A first score
   requires every station-day.
   The [score archive](https://github.com/tefla1337/Storm-chaser/tree/obs/scores) retains the daily inputs and appends a
   revision when the observed total or station set changes.
3. **Match the baseline.** The [NBM ski table](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/nbm.md) uses 24 hours ending
   at 06:00 MT. Scoring uses midnight to midnight. A valid pair requires the exact snapshot
   named at issue and complete hourly water for the same local days, including 23- and 25-hour
   days. The scorer excludes shifted, legacy and unverified baselines from the comparison.
   A row without a valid baseline can still score against SNOTEL.

The first [Alta-Collins row](live/forecasts.csv) illustrates the distinction. Issued December 13
for December 14–16, it called for **0.30 inches of water** (0.12–0.55) and **4 inches of snow**
aloft. The [backfilled input record](live/briefs/2026-12-13.inputs.json) lists Atwater and
Snowbird. The [frozen NBM value](https://github.com/tefla1337/Storm-chaser/blob/9e0fec5a2497b0ad6192f62227382bef5254a3d5/scores/nbm_frozen.json) was 0.22 inches,
but its window began six hours late. Those six hours can move a frontal passage into or out of the
comparison.

### Reading the scorecard

The low and high estimates target the 10th and 90th percentiles, or about 80% coverage.
The scorecard reports hit rate and mean width together. The interval score adds ten times
the distance outside the range to its width. Lower is better. Bias is forecast minus observed,
so positive values mean a wet bias. Mean absolute error against the NBM uses matched pairs only.

Results are conditional on the logging rule. A separate 30-day check flags runs of wet days
(at least 0.10 inches each, 0.50 inches total) without an overlapping forecast issued before
the event. Multiple issues can describe the same storm. The scan waits for roughly five storms
in a site or lead-time group before adjusting for a recurring error.

## Data feeds and operating schedule

| Source | Scheduled check (UTC) | Generated data |
|---|---|---|
| University of Utah Weather Center, 9 ensemble sites | Hourly at :41 | [Plumes](https://github.com/tefla1337/Storm-chaser/tree/plumes), [Alta-Collins totals](https://github.com/tefla1337/Storm-chaser/blob/plumes/latest/alta.md) and lake-effect guidance. RRFS ensemble plumes for seven sites during the short-range trial. |
| Open-Meteo, 8 sites | Hourly at :47 | [IFS and AIFS flow](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/summary.md), [five-ensemble trend](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/trend.md) including GEFS, AI GEFS and WeatherNext 2, plus [NBM](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/nbm.md) |
| NRCS SNOTEL, 11 stations | 13:05, 15:05, 22:05 | [Station observations](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/obs.md), 30 days of snapshots, score ledger and scorecard |
| [Resort and station archives](pipeline/build_climo.py) | Monday 09:37 | [Three- and seven-day rarity thresholds](https://github.com/tefla1337/Storm-chaser/blob/climo/latest/climo.md) |

**Freshness.** GitHub schedules have missed runs. The scan dispatches `flow`, `plumes` and `obs`
at startup. An external scheduler also triggers `flow` and `plumes`. The flow job captures the
newest available 00/06/12/18 UTC cycle, retries missing sites and records where shorter 06 and 18 UTC IFS runs
start using older guidance. A successful workflow alone does not establish the age of the data.

**Direct reads.** The scan uses NWS discussions from Salt Lake City, Riverton, Boulder and Grand
Junction, WPC and CPC outlooks, OpenSnow and Jim Steenburgh’s posts. [Additional reads](pipeline/SCAN.md#effort-ladder)
depend on the storm, including WeatherBell multi-run charts and Seth Linden’s Colorado reports.
The update’s **Moved the call** line identifies inputs that changed an amount, date or decision.

**Afternoon update.** A second run, daily, starts writing once the 12 UTC ensembles are in (about 4:35 to 4:45 pm MT). It writes the next ski day first, then whatever the
12 UTC runs changed. It lists which 12 UTC products arrived. The December 13 update still had the 00 UTC Utah plume.
The [weekly season note](live/season-2026-27.md) tracks base, open terrain, availability and
the remaining trips against which the next storm is judged.

## Evidence and review

Each [rule card](ROADMAP.md) records the setup, action, supporting and contrary cases and review
date. When a storm looks exceptional despite a default SKIP, the scan raises a WATCH and logs
which rule it overrode and why.

| Status | Evidence required |
|---|---|
| `prior` / `expert` / `yours` | General meteorology, an attributed forecast claim or direct chase experience |
| `observed` | One case or verified storm log |
| `working` | At least two supporting cases or verified logs, none against |
| `trusted` | At least four supporting cases across two or more seasons, with fewer than one contrary case per four supporting cases |

Cards cite `[case:N …]` and `[contradicted: N …]` by ID. When contrary cases equal or exceed
supporting cases, the rule needs revision or demotion. The monthly review also prunes the playbook.

Claude handles daily forecasting and maintenance. A [weekly review](pipeline/REVIEW.md)
triages open findings. ChatGPT independently checks technical changes and forecast performance.
Both can research and implement changes, with one implementer per change. The [review pilot](IMPROVE.md)
uses explicit pull requests for second opinions. Ordinary pushes do not request a review.
The owner decides priorities, architecture and travel.

## Status and next checks

Current state lives in the [scorecard](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/scorecard.md),
the open [storm logs](live/), [`TODO.md`](TODO.md) and [`IMPROVE.md`](IMPROVE.md). This section only
points to them so it can't go stale. Live calibration and any edge over the NBM stay unproven until
those show scored rows.

## Repository map

| Path | Contents |
|---|---|
| [`ROADMAP.md`](ROADMAP.md) · [`DECISIONS.md`](DECISIONS.md) | Trip criteria, rule format, operating agreements and decision history |
| [`TODO.md`](TODO.md) · [`IMPROVE.md`](IMPROVE.md) | Priorities, unresolved findings and proposed tests |
| [`playbook/`](playbook/) | Decision procedure, patterns, model trust, [sources](playbook/sources.md), site notes and forecaster scorecards |
| [`cases/`](cases/) | Historical cycles, [phase index builder](cases/build_index.py), [lint checks](cases/lint_cases.py) and archived 700 hPa guidance |
| [`live/`](live/) | The app's words, saved updates, storm logs, season notes, forecast history; the briefs and radar log to Dec 24 2026 |
| [`pipeline/`](pipeline/) · [`.github/workflows/`](.github/workflows/) | Scheduled procedures, data collection, [rarity](pipeline/RARITY.md), scoring and workflow configuration |
| [`CLAUDE.md`](CLAUDE.md) · [`PROJECT_INSTRUCTIONS.md`](PROJECT_INSTRUCTIONS.md) | Session instructions and responsibilities |
| [`docs/img/`](docs/img/) | SVG diagrams and their Python generators |

Run from the repository root to regenerate the diagrams with Python 3, standard library only.

```sh
python3 docs/img/make_architecture.py
python3 docs/img/make_lifecycle.py
```

## Glossary

| Term | Meaning |
|---|---|
| Ensemble · plume | Many forecasts with different initial conditions or model configurations. A plume plots their evolution at one site. |
| 700 hPa · 700 mb | Equivalent pressure units. The height of this pressure surface varies with the atmosphere. |
| Orographic snow | Snow produced or enhanced as moist air rises over terrain. |
| AFD | NWS Area Forecast Discussion, which explains the reasoning behind the local forecast. |
| WPC · CPC | Weather Prediction Center and Climate Prediction Center. The scan uses their medium- and extended-range outlooks. |
| HRRR · RRFS | High-Resolution Rapid Refresh and Rapid Refresh Forecast System, used for short-range guidance. |
| SLR | Snow-to-liquid ratio. At 15:1, an inch of water corresponds to 15 inches of new snow. |
| Wind board | A firm layer formed when wind packs newly deposited snow. |
| Interlodge | An order to remain indoors during avalanche hazard or mitigation work in Little Cottonwood Canyon. |
