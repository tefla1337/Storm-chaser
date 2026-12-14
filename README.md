# Storm Chaser

**Where will the snow ski best, and is it worth the drive from Denver?** Storm Chaser compares
Utah’s Alta and Snowbird, Wyoming’s Jackson Hole and Colorado’s ski areas for the same dates.
The daily brief recommends **GO**, **WATCH** or **SKIP**, names the best ski window and explains
what would change the call.

[Daily briefs](live/briefs/) · [Season outlook](live/season-2026-27.md) · [Decision rules](playbook/decide.md) · [Forecast scorecard](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/scorecard.md)

## The three trip tiers

The season has room for one long trip and one or two shorter trips out of state. **WATCH** keeps
a promising window open. **GO** recommends making the trip. **SKIP** saves those days for a
better opportunity. The skier makes the final decision.

![Trip planning timeline. Start a long trip plan 5–7 days out or flag a solo trip 4–5 days out. Decide either 2–3 days out. Check Colorado 1–2 days ahead and decide the day before.](docs/img/lifecycle.svg)

- **Tier 1 · Long trip.** Reserve up to five or six nights for a storm cycle that could be the season’s best.
- **Tier 2 · Solo trip.** About three nights in Utah or Wyoming. The skiing has to clearly beat Colorado
  and rank among the best opportunities of the season.
- **Tier 3 · Colorado day.** Pick the best morning at Winter Park, Copper, A-Basin, Steamboat or Aspen.
  A few inches overnight can justify the drive if the right terrain opens.

### Why Jackson went from WATCH to SKIP

On [December 11, 2026](live/briefs/2026-12-11.md), Jackson went on **WATCH**. The forecast put 18–28 inches
on the upper mountain from Friday through Tuesday, followed by a cold, calm Wednesday morning.

By [December 12](live/briefs/2026-12-12.md), the call was **SKIP**. Wednesday still looked like the
best morning, with 3–6 inches of fresh snow. But only 44% of the mountain was open, the revised
estimate of 21 inches over five days looked ordinary for Jackson, and northern Colorado had snow
coming the same morning. The expected improvement didn’t justify eight hours of driving each way.

The [Jackson storm log](live/jackson-2026-12-16.md) preserves both forecasts and the reasoning
behind the change. It records what to check once the storm ends.

## How the forecast works

![Weather data, local forecasts and trip context feed the daily scan. Storm logs evaluate the travel decision. The scorecard checks forecast water against SNOTEL and compares eligible rows with the National Blend.](docs/img/architecture.svg)

**Follow the storm in phases.** A week out, the [forecast method](playbook/method.md) looks for a
pattern and a likely track. At four to six days, agreement across models and changes between runs
matter most. Inside three days, the forecast narrows to when the snow falls, how dense it will be
and where the snow level will sit.

**Find the best turns.** Light snow over a denser base can ski beautifully. Reverse the order and
the same total can leave a heavy layer on top. Wind during peak snowfall can pack the surface or
idle lifts. The [playbook](playbook/patterns.md) weighs those effects alongside base depth, open
terrain and access. The first calm morning after a storm can beat the deepest day.

**Challenge the call.** At the Tier 1 or 2 decision point, a second forecaster works from the same
inputs without seeing the first call.
The [scan](pipeline/SCAN.md) flags disagreement on the verdict or a difference of more than a third
in totals. It checks official road reports at commitment and again on departure morning. For a
Colorado day, it checks the evening before and the morning of the trip.

## How to judge a forecast

**Did the trip recommendation hold up?** Within two days of the storm, the [verification checklist](live/_template.md)
calls for a review of what fell, how it skied, which terrain opened and whether the best window was
worth the drive. Reviewing skipped trips helps catch opportunities the system missed.

**How accurate were the numbers?** The [scorecard](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/scorecard.md)
checks **inches of water** against nearby SNOTEL station readings. A forecast can get the water
total right and still miss the best day if the upper lifts stay closed.

- The [forecast log](live/forecasts.csv) includes a site when its most likely water total reaches
  0.15 inches or it’s on WATCH. A separate list flags unlogged storms with at least 0.5 inches of water.
- The low and high estimates aim to contain about 80% of outcomes. The scorecard reports how
  often they do, how wide the ranges are and whether forecasts run wet or dry by site, lead time
  and confidence.
- The [scorer](pipeline/score_forecasts.py) compares against the National Blend of Models (NBM)
  only when the exact [recorded snapshot](pipeline/issue_record.py) has complete hourly coverage
  for the same Mountain Time calendar days. An unmatched forecast can still score against observations.

**Early results.** The [December 14, 2026 scorecard](https://github.com/tefla1337/Storm-chaser/blob/9e0fec5a2497b0ad6192f62227382bef5254a3d5/latest/scorecard.md)
showed four forecasts pending. Their [NBM windows](https://github.com/tefla1337/Storm-chaser/blob/9e0fec5a2497b0ad6192f62227382bef5254a3d5/scores/nbm_frozen.json)
started six hours late, so none qualifies for comparison. The first three storm logs still awaited
formal review. [New builds are on hold](TODO.md) until 3–5 live calls have been verified.
The first live comparison with a matching NBM snapshot still needs an independent check.

## Operating guide

The morning scan runs around 10 a.m. Mountain Time. A 5:17 p.m. update runs daily through the
January 3, 2027 review. It names the model runs available at publication. Late Utah guidance can
miss that update. The brief’s **Moved the call** line identifies which inputs changed the
recommendation, range or dates. The [issue record](live/briefs/2026-12-13.inputs.json) stores the
model runs, NBM snapshot and stations used for scoring. The first record was backfilled.

<details>
<summary><strong>Data sources and generated branches</strong></summary>

GitHub Actions collect the data below. The scheduled Claude scan adds National Weather Service
discussions, expert posts and resort reports. Subscriber sources such as OpenSnow and WeatherBell
require a signed-in desktop browser. See the [pipeline guide](pipeline/README.md) and
[source notes](playbook/sources.md) for setup and coverage.

| Generated data | What to look for |
| --- | --- |
| [Plumes](https://github.com/tefla1337/Storm-chaser/tree/plumes) | University of Utah ensemble spread, [Alta guidance](https://github.com/tefla1337/Storm-chaser/blob/plumes/latest/alta.md) and lake effect |
| [Flow](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/summary.md) | Wind and temperature, [ensemble trends](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/trend.md) and the [NBM](https://github.com/tefla1337/Storm-chaser/blob/flow/latest/nbm.md) via Open-Meteo |
| [Observations](https://github.com/tefla1337/Storm-chaser/blob/obs/latest/obs.md) | SNOTEL water and depth, [score history](https://github.com/tefla1337/Storm-chaser/tree/obs/scores) and revisions |
| [Climatology](https://github.com/tefla1337/Storm-chaser/blob/climo/latest/climo.md) | Historical thresholds for distinguishing unusually wet storms from unusually good ski storms |

The flow tables flag where 700 hPa sits below a summit. At Jackson it describes regional flow.
Where the pressure level falls below the model terrain, the scan uses a nearby valid site and
names it. See [model trust](playbook/model-trust.md).

</details>

<details>
<summary><strong>Evidence, review and maintenance</strong></summary>

As of December 14, 2026, the [case index](cases/INDEX.md) covers 167 phases across 41 storm
cycles. It overrepresents surprising outcomes and chases. Similar phases help set the forecast
range, but their frequency in the index cannot establish the odds of a repeat.
The [roadmap](ROADMAP.md) defines how supporting and contradictory cases change a rule’s standing.
An exceptional storm can override a rule if the log explains why.

Claude handles daily forecasting and maintenance. ChatGPT independently reviews performance and
implementation. Both can research and implement changes. The owner decides priorities, architecture
and travel. The review pilot uses explicit pull requests for a second opinion on consequential
changes. Routine pushes to `main` don’t trigger a review.

[Review procedure](pipeline/REVIEW.md) · [Working agreements](CLAUDE.md) ·
[Decisions](DECISIONS.md) · [Open findings](IMPROVE.md) · [Priorities](TODO.md)

Regenerate the diagrams from the repository root with Python 3. Both scripts use the standard library.

```sh
python3 docs/img/make_lifecycle.py
python3 docs/img/make_architecture.py
```

</details>
