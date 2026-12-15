# Research month: Dec 15 2026 to about Jan 15 2027

Aybars has Claude Max for a month (DECISIONS.md, Dec 15). This file is the plan for spending it and the
brief a delegated session reads before it starts. It is deleted or cut to a pointer when the month ends.

## Ground rules
- **One-time work only.** Everything here leaves data, a findings page or rule-card proposals behind.
  Nothing here may raise what the daily scan costs after the month (the plan goes back to Pro).
- **The build hold stays for the live pipeline.** This is offline research. A result changes the live
  system only through a rule card on the normal ladder (ROADMAP §3) or a change Aybars approves.
- **Design before results.** For the backtest, the questions, definitions and the stress-test season below
  are fixed in this file and reviewed by ChatGPT before anyone looks at a result. **Status Dec 15:
  questions 1 to 3 and their definitions are frozen** (ChatGPT's re-review of PR 10 at 599dd97). **Question
  4 is provisional:** its cycle definition was rewritten after that re-review and its spacing and lead
  timing were corrected after the review at 1828d65. It is frozen only after the archive probe (lead
  windows, below).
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
every site-day with a forecast and an observation (dry days and dry busts included), so each number in a
brief has a measured bias and a measured range.

**Questions, fixed now:**
1. **Bias.** Forecast minus observed water, by site, lead day and model; split by 700 mb flow direction
   and temperature (the bins `cases/INDEX.md` uses).
2. **Range.** How far past the spread of the models a range must go for 80% of outcomes to land inside.
3. **Ratio.** Observed snow per inch of water by 700 mb temperature and wind, where a stake reports both.
4. **Lead time.** Of the cycles that reached a rarity tier (`pipeline/RARITY.md`), how many showed at 7, 5
   and 3 days (missed windows); and of the signals that size at 5 to 7 days, how many verified (false
   alerts). This is the Tier 1 and Tier 2 notice question.

**Definitions (revised three times on Dec 15 after ChatGPT's reviews of PR 10; frozen except "Cycle"):**
- **Population.** Every site-day in the ski season (Nov 15 to Apr 15, as `pipeline/RARITY.md`) that has
  both a forecast at that lead and an observation. Nothing is selected on what fell: a forecast storm that
  came in dry is a row. Sites and stations are those in `pipeline/obs.json`.
- **Storm-day subgroup.** At least 0.25" of water or at least 3" on the scored stake. Reported beside the
  all-days numbers, never instead of them. The two tests are separate flags, since a day can pass one
  and fail the other (Alta, Dec 14 2026: 5" on 0.23" of water, `live/utah-2026-12-12.md`).
- **Two clocks, never mixed.** SNOTEL water is a calendar day and is matched to the forecast's water for
  that same calendar day. A stake is a report morning and is matched to the forecast for the 24 h ending
  at that site's report time (`pipeline/obs.json` "reports"). Question 3 (ratio) uses only stakes that
  report snow and water on the same clock.
- **Cycle (question 4; not frozen).** Fixed windows on both sides, the `climo` lane's own event rule
  (`events` in `pipeline/build_climo.py`): 3-day and 7-day sums of daily water, declustered biggest window
  first, a window needing a value on every day. The code is the definition, used unchanged on both
  sides. The scorer's `find_storms` is not used here:
  it yields wet spells of any length, and the rarity tiers are cut from fixed windows, so a five-day spell
  had no tier. The 3-day and 7-day windows are counted separately and never pooled.
  - **Spacing.** The rule is stricter than "no overlap": a window is kept only if its end date is at
    least 2W-1 days from every bigger kept window (5 days for 3-day windows, 13 for 7-day), so two clear
    days, or six, lie between kept windows. A storm that follows a bigger one more closely is not a second
    event: it is dropped, or shows up as a smaller window pushed to the edge of that gap holding only its
    tail (run Dec 15 on made-up days: 3" on Dec 1–3 then 1.5" on Dec 4–6 gives events ending Dec 3 and
    Dec 8, the second with 0.5"). Kept as is, because the scan's rarity tiers are cut this way and
    back-to-back storms are one trip. Events whose end sits exactly at the minimum spacing from a bigger
    one are flagged "edge", and question 4's counts are given with and without them.
  - **Tiers.** Water only (the archive has no density or settled depth to forecast). The notable, rare
    and very rare cuts are recomputed with that same event rule on seasons through 2024–25, per station
    and window length; the live `climo` tables include 2025–26 and are not used.
  - **Signal.** The same windowing, spacing included, applied to one model run's daily water at the site,
    tiered against the observed cuts with no bias correction, as the scan reads it. Every day of a signal
    window comes from that one run, a run available at the cutoff; days from different runs are never
    joined. Question 1's bias is reported beside it.
  - **Lead, two anchors.** Notice is measured from the observed storm, not from the signal. *Recall
    (missed windows):* for an observed cycle whose first day is S, lead N uses only the run at the cutoff
    on day S-N, and the cycle counts as shown at lead N only if a signal in that run pairs with it. A
    signal for Dec 12–14 issued Dec 7 overlaps a Dec 10–12 cycle and gives three days' notice: it counts
    at lead 3, not at lead 5. *False alerts:* each signal is taken from its own issue date, lead = its
    first day minus that date, and it is false if no observed cycle pairs with it.
  - **Match, one to one.** Same site, same window length, overlap of at least one day. Within one run, each
    signal pairs with at most one cycle and each cycle with at most one signal: pairs are taken in order of most
    overlapping days, then nearest start, and a signal or cycle once paired is out. One long signal
    cannot claim two storms.
  - **Missed window:** an observed cycle of a tier with no paired signal of at least that tier at that
    lead. **False alert:** a signal of a tier with no paired cycle of at least that tier. A false alert is
    not a wasted trip: trips actually taken and regretted are counted only from `live/` and the season
    file, in their own line, however few.
  - **Independent events.** The n is events, not site-days. Sites in one region whose windows overlap are
    one event in the headline count (per-site numbers beside it). False-alert signals from successive
    issue dates whose windows overlap are one event as well. Leads 7, 5 and 3 are reported separately and
    never added together.
  - **Complete lead windows only.** An observed cycle counts at lead N only if the run at the S-N cutoff
    covers every day of it (days N to N+W-1 ahead) and the observations are complete; otherwise it is
    left out of that lead, not counted as missed. **Not yet checked:** if
    the Previous Runs archive stops 7 days ahead, 3-day windows are complete only out to lead 5 and 7-day
    windows only at lead 1, and the 5-to-7-day notice question would rest on the Blend's longer archive
    or go unanswered. The probe Action settles this before question 4 is frozen.
- **Issue cutoff.** A lead-N forecast is the latest run a scan could have read by 6 am MT on the day N
  days before the first day of the window (for question 4's recall, the observed window; "Lead, two
  anchors") (run time plus the product's publication lag, set per model
  in the fetch script before any pull). Later runs don't count for that lead.
- **Ski quality.** The archive can't score it: it has no wind hold, crust or skied grade. Question 4 is
  therefore counted on water tiers, with the temperature bin from question 1 and the rarity label's
  "what kind of rare" as the only quality splits. Skied grades exist only for cases in `cases/INDEX.md`
  and are reported as a separate, small table.
- **Fitting.** The 80% range (question 2) and every other fitted number are fitted on seasons before
  2025–26 only. 2025–26 (record warm) is a **stress test, not a clean hold-out**: `cases/INDEX.md` and the
  rule cards already draw on it, so only numbers fitted from the archive are out-of-sample there, and
  nothing that compares against the playbook is. With Open-Meteo starting January 2024 the fit has about
  one and a half seasons; the findings page says so wherever it applies.
- **Counts.** Every number is reported with its n. A cell with fewer than 20 site-days (question 4: 20
  events) is printed as "too few" and supports no rule-card proposal. Expect that for question 4's rare
  tier: by the `climo` tables a station sees about one rare 7-day and two rare 3-day water windows a
  season, so the Open-Meteo years hold a handful per site. Those are listed storm by storm, not as rates.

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

**Tests the scoring code must pass before any result is read (question 4):** disjoint windows inside the
spacing don't both count (Dec 1–3 and Dec 4–6); the Dec 7 signal above earns lead 3 and no lead-5 credit;
a false alert is dated from its own issue date; a window built from two runs is rejected; an incomplete
lead window is left out, not scored as a miss.

**Done when:** `research/backtest.md` answers the four questions with counts, says what it could not
answer, and lists the rule-card changes it supports.

## 2. Rendezvous Bowl record (1974 on)
Jackson has no snow history for the backtest or for rarity. Pull daily new snow (and water where given)
for Rendezvous Bowl and Raymer from the avalanche center's historical-data form with the built-in browser,
one season window at a time, at the pace `pipeline/SCAN.md` sets for other sites. Browser first (Aybars, Dec 15): a
one-season scouting pull sizes the job. If it is a major problem or heavy on usage, email the center for a
CSV instead; the email is drafted for Aybars to approve before it is sent. Output: a CSV on the `research` branch and a Jackson section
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
out, not only at a Tier 1–2 COMMIT. It ends Jan 15 unless Aybars renews it.

**Cold arm: an offline pilot, not part of the scan (revised Dec 15 after ChatGPT's review of PR 10).** The
blind agent reads the playbook and the index, so it tests a second reading of the same rules. A cold arm
with no playbook tests whether the playbook adds anything. It runs as a pair at two days out: the scan
saves the exact inputs the blind agent was given, and a separate session forecasts from that same saved
set minus the playbook and index, before the storm. Cold rows go to a file on the `research` branch,
**not** to `live/forecasts.csv`, and are scored there against the same observations. No `blind-cold`
source value is added: the scorer prints only `source` = blind, so cold rows in the live log would be
read by nothing. (The "no forecast logged" check used to count a row of any source as coverage; since
Dec 15 it counts the system's own rows only, `pipeline/score_forecasts.py`.)

## Order
1. Now: probe Action for workstream 1; start workstream 2 (slowest, blocks Jackson); 30-text sample for 3.
2. Once the design is reviewed: build and run the backtest; bulk extraction for 3; harvest from the list.
3. Last week: findings pages, rule-card proposals, prune. Reported at the Jan 10 review.
