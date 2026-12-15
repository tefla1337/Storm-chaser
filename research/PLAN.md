# Research month: Dec 15 2026 to about Jan 15 2027

Aybars has Claude Max for a month (DECISIONS.md, Dec 15). This file is the plan for spending it and the
brief a delegated session reads before it starts. It is deleted or cut to a pointer when the month ends.

## Ground rules
- **One-time work only.** Everything here leaves data, a findings page or rule-card proposals behind.
  Nothing here may raise what the daily scan costs after the month (the plan goes back to Pro).
- **The build hold stays for the live pipeline.** This is offline research. A result changes the live
  system only through a rule card on the normal ladder (ROADMAP §3) or a change Aybars approves.
- **Design before results.** For the backtest, the questions, definitions and the held-out season below
  are fixed in this file and reviewed by ChatGPT before anyone looks at a result.
- **Nothing invented.** Extracted numbers come with their source line; unknown stays unknown.
- **Data lives on a `research` data branch**, not on `main`. `main` gets scripts, this plan, one findings
  page per workstream and the rule-card changes.
- **One implementer per workstream.** The coordinator checks a sample of every batch before it counts.

## Who runs what
The coordinator is a Fable chat in the Project: design, sample checks, interpretation, anything that
becomes a rule. Delegated work runs as subagents the coordinator starts with the model named here, or as a
separate chat started with "Run workstream N from research/PLAN.md". The model choices are judgments
from the kind of task, not measurements; each bulk job starts with a small batch checked by the
coordinator, and the model is changed if that batch fails its gate.

| # | Workstream | Runs on | Gate before the bulk run |
|---|---|---|---|
| 1 | Backtest: design, reading results, rule proposals | Fable (coordinator) | ChatGPT reviews this file |
| 1 | Backtest: fetch scripts, Action, scoring code, tests | Opus 5.5 | Tests pass; ChatGPT reviews the PR |
| 2 | Rendezvous Bowl record, browser pull | Sonnet 5.5 | First season matches the avalanche center's page by eye on 10 dates |
| 3 | Forecaster scoring: pull numbers out of archived discussions and posts | Sonnet 5.5 (try Haiku 5.5 on the same sample) | 30 texts also extracted by the coordinator; at least 28 agree on every number |
| 3 | Forecaster scoring: scoring and reading the result | Fable (coordinator) | – |
| 4 | Harvest: new cases | Opus 5.5 | Coordinator spot-checks 1 case in 5 against its sources |
| 4 | Harvest: fill blank index columns from sources already read | Sonnet 5.5 | 10 rows checked |
| 5 | Blind second forecasts | Same model as the daily scan | – |

## 1. Backtest (the main one)
**Goal:** replace anecdotes with counts. Compare what the models said 1 to 7 days ahead with what fell, for
every storm day at every site, so each number in a brief has a measured bias and a measured range.

**Questions, fixed now:**
1. **Bias.** Forecast minus observed water, by site, lead day and model; split by 700 mb flow direction
   and temperature (the bins `cases/INDEX.md` uses).
2. **Range.** How far past the spread of the models a range must go for 80% of outcomes to land inside.
3. **Ratio.** Observed snow per inch of water by 700 mb temperature and wind, where a stake reports both.
4. **Lead time.** Of the cycles that reached a rarity tier (`pipeline/RARITY.md`), how many showed at 7, 5
   and 3 days; and of the signals that size at 5 to 7 days, how many verified. This is the Tier 1 and
   Tier 2 notice question.

**Definitions, fixed now:** a storm day is a 24 h report morning with at least 0.25" of water at the
site's SNOTEL station(s) or 3" on the scored stake. Sites and stations are those in `pipeline/obs.json`.
2025–26 (record warm) is held out: fit on everything earlier, then report how the fit does on it.

**Data:**
- Past forecasts: Open-Meteo's Previous Runs API (lead 1 to 7 days, from January 2024) and Historical
  Forecast API (already used by `pipeline/fetch_case_700.py`).
- The Blend: NOAA's archive on AWS (`noaa-nbm-grib2-pds`, from about May 2020).
- What fell: Alta-Collins daily snow (the `climo` cache), SNOTEL water, Rendezvous Bowl once workstream 2
  has it. Colorado has water only.

**Feasibility, Dec 15:**
- Open-Meteo's past-forecast hosts answer cloud sessions with HTTP 429 (shared address over the daily
  limit). The pulls must run in a GitHub Action, like `flow`. **Not yet checked:** which models and
  variables the archive holds at our points. A one-off probe Action answers that first.
- The Blend's archive is reachable from cloud sessions. Its station text bulletins exist for Feb 2021
  (9,141 stations): the valley airports for every region are there, the resort stakes are not, and two
  IDs that may be Little Cottonwood stations (`AMBU1`, `SBDU1`) need confirming. Resort points therefore
  need the grid files, read by byte range: heavier, and to be sized before committing to all six seasons.
- NWS discussions: the IEM archive is reachable from cloud sessions (workstream 3).

**Known limits:** the Previous Runs data may be single runs rather than ensembles; a grid cell is not a
stake; Alta is the only resort with a long daily snow record until workstream 2 lands; about three seasons
of Open-Meteo history, one of them the warm outlier.

**Done when:** `research/backtest.md` answers the four questions with counts, says what it could not
answer, and lists the rule-card changes it supports.

## 2. Rendezvous Bowl record (1974 on)
Jackson has no snow history for the backtest or for rarity. Pull daily new snow (and water where given)
for Rendezvous Bowl and Raymer from the avalanche center's historical-data form with the built-in browser,
one season window at a time, at the pace `pipeline/SCAN.md` sets for other sites. Asking the center for a
CSV is the lighter route and is Aybars's call. Output: a CSV on the `research` branch and a Jackson section
in the `climo` lane (a pipeline change, so a PR).

## 3. Forecaster scoring in bulk
Each forecaster file has one to three scored rows. For every storm day from workstream 1, take the
D-1 and D-3 NWS discussion (SLC, RIW, GJT, BOU) from IEM, extract the stated amounts with the zone or
elevation they apply to, and score them against what fell. Then the same for OpenSnow posts through
Aybars's account at the agreed pace, numbers and short notes only. Output: `research/forecasters.md` and
scorecard rows in `playbook/forecasters/`.

## 4. Harvest
Candidates come from the snow record, not from memory: rank 3-day totals at Alta-Collins (and Rendezvous
Bowl once it exists) for 2018–19 to 2021–22, take the top cycles, and take busts from the backtest's
largest misses. Follow `cases/HOW-TO-HARVEST.md`; every case fills its Index rows. Separately, fill the
blank Hours, Track and Families cells of existing rows from sources already in each case's
`sources_read` (IMPROVE.md, NW-flow duration item).

## 5. Blind second forecasts
For the month, run the blind second forecast (`pipeline/SCAN.md`) once per storm per region at two days
out, not only at a Tier 1–2 COMMIT. **Proposed change for review:** the blind agent today reads the playbook
and the index, so it tests a second reading of the same rules. A second arm that gets the data and the
expert links but no playbook would test whether the playbook adds anything. Both are logged with
`source` = blind (the cold arm as `blind-cold`) and scored. This raises the scan's cost on storm days for
the month only; it ends Jan 15 unless Aybars renews it.

## Order
1. Now: probe Action for workstream 1; start workstream 2 (slowest, blocks Jackson); 30-text sample for 3.
2. Once the design is reviewed: build and run the backtest; bulk extraction for 3; harvest from the list.
3. Last week: findings pages, rule-card proposals, prune. Reported at the Jan 10 review.
