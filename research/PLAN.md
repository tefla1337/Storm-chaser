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
  timing were corrected after the review at 1828d65. The probe is back (Dec 15, below) and
  question 4 is rewritten for it here; it is frozen when ChatGPT has re-reviewed this revision. The probe
  also changes what questions 1 and 2 can use (lead mapping, no archived ensembles): those two edits are
  marked **changed after the probe** and are part of the same re-review.
- **Research gate (Aybars, Dec 17).** An item runs only if it names the live decision it could change (a
  GO/WATCH/SKIP, a heads-up's timing, a range's width, a model's weight in a brief, a rule card) and when
  that decision next comes up; otherwise it waits. Truth-data fixes (what the scorecard is scored against)
  pass by default. `TODO.md` records which items passed.
- **Nothing invented.** Extracted numbers come with their source line; unknown stays unknown.
- **Data lives on the `research-data` branch** (git can't hold a branch named `research` beside
  `research/...` branches), not on `main`. `main` gets scripts, this plan, one findings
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
| 8 | Combining formula: design, reading batch 2 | Fable (`sc-analyst`) | Full review of §8 and §7 "Batch 2" before any fit |
| 8 | Combining formula: snowfall pull, fit script, tests | Opus 5.5 (`sc-builder`); the fit itself where `private/` is staged | Tests pass; full review; frozen before batch 2's packets |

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
    lead. **False alert:** a signal of a tier with no paired cycle of at least that tier. **A signal is
    scored, as a hit or as a false alert, only if observations cover every day of its window;** a signal
    over an observation gap is left out of both and the number left out is reported. (Changed Dec 15 after
    ChatGPT's review of PR 11. The earlier text let a partly observed window that already reached the tier
    pair as a hit. The event rule cannot build a cycle from a window with a missing day
    (`window_sums` in `pipeline/build_climo.py`), and a gap can hide the bigger window that would have
    been kept first, so a partial total reaching a tier does not establish which cycle the signal met.) A
    false alert is not a wasted trip: trips actually taken and regretted are counted only from `live/` and the season
    file, in their own line, however few.
  - **Independent events.** The n is events, not site-days. Sites in one region whose windows overlap are
    one event in the headline count (per-site numbers beside it). Repeats are grouped within each lead (7, 5, 3)
    first, across sites in a region and overlapping windows, and each lead's rate is computed on its own
    grouped events, numerator and denominator grouped the same way. One storm signalled at two leads is one
    event in each lead, not one in total. Leads are reported separately and never added together.
  - **Complete lead windows only.** An observed cycle counts at lead N only if the run at the S-N cutoff
    covers every day of it (days N to N+W-1 ahead) and the observations are complete; otherwise it is
    left out of that lead, not counted as missed. **Settled by the probe:** question 4 does
    not use the Previous Runs archive at all (its values are stitched from several runs; "Which source
    answers which question"). It uses whole runs of ECMWF HRES, which are 15 days long from September
    2024 (10 days from March to June 2024), so a 3-day window is complete at leads 3, 5 and 7 and a 7-day
    window at lead 7 in the 15-day runs, and at lead 3 only in the 10-day runs.
  - **Scoring rules for question 4 (written Dec 16 before any result, with `pipeline/leadtime_score.py`; for
    review before `score` runs; they fill what the bullets above leave open).** *Daily water:* the climo lane's
    own daily rules on both history and cycles (`snotel_daily`, `alta_daily`), floor 0.2" (its water floor).
    *Cuts:* the seasons through 2024–25 its 90%-coverage rule admits; under 8 such seasons a station has no tier
    and is left out (its own rule; Atwater and Castle Peak). SNOTEL history before 2020–21 is added to
    `research-data` with `backtest_fetch.py extend-snotel` before `score` runs. *Tiers are cumulative:* at each
    threshold a cycle counts if it reached at least that tier and is shown if its paired signal did; a signal
    is false if its paired cycle did not. *Pairing* takes every event above the floor on both sides (common ones
    too) and every signal of the run. A notable-or-bigger signal over an observation gap is scored on neither side
    (the rule above): it is out of the false-alert count, and a cycle paired with it is left out of that lead,
    counted by reason, not shown and not missed, at each threshold the signal reaches. Above the signal's tier the
    cycle stays a miss: the signal could not have shown it whatever the missing day held (PR 38 review).
    *Leads:* missed windows at 3, 5 and 7 (3-day) and 3 (7-day); false alerts at signal leads 3, 5, 6 and 7
    (3-day) and 3 (7-day), each on its own. *A grouped event* is shown (or false) at every member, at none, or
    split: three counts, never folded into one. *Columns* by run date: runs 2020–21 to 2024–25 pooled (the
    headline), split beside it at the July 2022 QPF06 patch (it changed the 6 h totals at 54 to 168 h, these
    leads), and 2025–26 held out; the version columns are context, too few to read alone. *Edge:* flagged on
    cycles and on signals; "without" drops edge cycles from missed windows and edge signals from false alerts.
    Question 1's bias is not recomputed here: `q1_blend.md` is printed beside it.
- **Issue cutoff (changed after the probe, and again after ChatGPT's review of PR 11).** The rule stays:
  a lead-N forecast is what a scan could have read by 6 am Mountain time on the day N days before the
  first day S of the window. That is 13:00Z in standard time and 12:00Z in daylight time (from the second
  Sunday of March), and the code uses the one that applied on the date. How each archive meets it:
  - *Whole runs (question 4):* the 00z run of that day, the latest **full-length** run readable by the
    cutoff (HRES is published about 6 h after run time; its 06z and 18z runs are only 6 days long and are
    never used).
  - *Stitched leads (questions 1 and 2):* Open-Meteo's `previous_dayN` gives, for each valid hour, the
    newest run started at least 24·N hours before that hour, so one day mixes four runs and the later ones
    were not readable at the cutoff. Lead N is therefore read from `previous_day(N+1)` as the starting
    point, **and every contributing hour is then checked on its own**; N+1 alone does not guarantee it.
    The last one or two hours of a Mountain day rest on the 06z run of day S-N, and on the one day
    measured that run was published at 13:05Z for IFS 0.25° (after the winter cutoff), 11:59Z for HRES
    and 11:32Z for GFS (after or within half an hour of the 12:00Z daylight-time cutoff).
    - *The check.* For each valid hour the source run is worked out from the stitching rule. A run counts
      as readable if, for a model that runs every 6 or 12 hours, it started no later than 00z on day S-N
      (the same run question 4 uses; published 5 to 7 hours later, so 5 hours or more before the cutoff),
      and for the hourly Blend if it started at least 3 hours before the cutoff (measured delay 1 hour).
      Past delays are not known, which is why the margins are wide.
    - *An hour that fails* is read one more day back, from `previous_day(N+2)`: a run a day older, so the
      forecast is slightly staler than a scan would have had, never fresher. Where that column does not
      exist (lead 6, which would need `previous_day8`), nothing is replaced: the failing hours keep their
      `previous_day7` values and the site-day goes in a separate table headed "approximate", which
      supports no rule-card proposal.
    - *Replaced hours are counted and their effect measured (ChatGPT, PR 11).* Every stitched table
      reports, by model and lead, two counts out of the hours used: hours that **failed** the check, and
      hours actually **read from `previous_day(N+2)`**. They are equal at leads 1 to 5. At lead 6 the
      second is zero and the first is the number of hours newer than a scan could have read.
      For HRES, on the dates where whole runs also exist, the stitched lead-N daily water (replacements
      included) is set beside the same days from the whole 00z run of day S-N, the freshest run a scan
      could have read. Two numbers by lead, on the same site-days: the difference between the two
      forecasts, which is only how far they disagree; and each one's absolute error against the observed
      water with the paired difference of those errors, which is what the older inputs cost in skill.
      Site-days without an observation are left out of the second. Both are reported beside the strict
      tables and correct nothing in them. It is HRES only, and from October 2025 only: stitched HRES
      starts 2025-10-01 (probe, A2), so the comparison covers 2025–26 (the warm outlier) and autumn 2026
      and says nothing measured about 2024–25.
    - *Not yet verified, and a gate on the fetch code:* the stitching rule was inferred from temperature
      on one day at one site for HRES and GFS only. Before any result is read, the code rebuilds a sample
      of stitched **precipitation** hours from whole runs for each model used (possible on 2026 dates,
      where whole runs exist for all of them), including the hours around 06z. A model whose
      precipitation does not rebuild is dropped from the strict tables, not assumed.
    Consequence: strict stitched leads run 1 to 5 for IFS 0.25°, HRES and GFS (lead 6 is "approximate")
    and 1 to 6 for GEM and the Blend, whose hours all pass; never 7. Every table built on them says
    "stitched".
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

**What the archive holds (probe, Dec 15; reports and raw answers on `research-data` under `probe/`).**
About 327 requests from a one-off Action on branch `research/probe`; no forecast was compared with any
observation. Verified from returned data unless marked.
- **Previous Runs API** (stitched, see "Issue cutoff"): precipitation at leads 1 to 7 for IFS 0.25°, GFS
  and GEM from January–February 2024, the Blend from October 2024, AIFS from February 2025, HRES from
  October 2025; ICON to lead 6 only. Leads past 7 are accepted and empty. Snowfall is empty for IFS 0.25°
  and AIFS. **No 700 hPa at past leads** (lead 0 only).
- **Single Runs API** (whole runs by start time): HRES from 2024-03-14, 10 days per run to June 2024 and
  15 days from September 2024; every other model from April 2026 at the earliest. No 700 hPa in HRES runs.
- **No archived ensembles anywhere on Open-Meteo:** the ensemble host starts 2026-09-13 and returned
  empty members for October; the other hosts return empty member series. The only ensemble product kept is
  one ensemble mean from 2026.
  *(Dec 22 2026: dynamical.org has both ensembles from October 2020; §14.)*
- **Historical Forecast API** (lead about 0): precipitation and 700 hPa back to at least November 2020 for
  HRES and GFS. Useful for flow and temperature bins, not for forecast skill.
- **Grid cells sit below the sites, most of all at Jackson:** JHRV (3,123 m) is at 2,067 to 2,484 m in
  every model checked; Alta-Collins (2,891 m) is at 2,905 m in the Blend and 2,249 to 2,775 m elsewhere.
- **Publication delay** is known for today's runs only (06z runs of Dec 15: HRES at 11:59Z, GFS at
  11:32Z, IFS 0.25° at 13:05Z; the Blend about 1 h after run time); past delays are not known. *Inferred,
  one day at one site, temperature only, HRES and GFS only:* how each stitched hour is sourced (some GFS
  hours matched more than one run).
- **The Blend's own archive on AWS** (from about May 2020) is reachable from cloud sessions. Its station
  bulletins lack the resort stakes, so resort points need the grid files, read by byte range. Not sized yet.
- **NWS discussions** (IEM) are reachable from cloud sessions (workstream 3).

**Which source answers which question (changed after the probe).**
1. **Bias:** stitched leads (1 to 5 or 1 to 6 by model, "Issue cutoff") for IFS 0.25°, GFS, GEM (two
   full seasons, 2024–25 and 2025–26, plus part of early 2024) and the Blend (2024–25 on). Flow and temperature bins come from lead-0 700 hPa at
   the valid time (the same archive `cases/INDEX.md` uses), so a bin describes the storm that happened,
   not the one forecast.
   **Added Dec 15 (Aybars): the same forecast-binned table on six seasons of the Blend** from NOAA's own
   archive (`research-data`, `blend/core/`), because two seasons leave every Alta cell of 0.50" or more
   too thin to read. Same fixed bin edges, one row per site-day, leads 1 to 7 from the 07z run, 2025–26 in
   its own columns. Where both exist (2024–25 on), the Blend from NOAA is also set beside the Blend from
   Open-Meteo, forecast against forecast, to test the provider's copy.
   **Matching the Blend's windows to observation days (fixed before scoring).** The main files' 6 h totals
   end at 00, 06, 12 and 18z. A SNOTEL day (midnight to midnight PST, 08z to 08z) is matched to the four
   totals from 06z to 06z, two hours early at both ends; an Alta stake day (11z to 11z) to the four from
   12z to 12z, one hour late. The percentile files' 24 h periods are matched the same way where a period
   with that end exists, otherwise to the nearest one, and the offset in hours is printed beside every
   table. No hourly totals were pulled, so the offsets are stated, not corrected.
2. **Range:** the question was written for the spread of the ensembles the briefs use. **No ensemble
   history exists to test that.** What can be measured is the spread across the deterministic models above
   and how far past it a range must go to hold 80% of outcomes. That is kept **as a deterministic
   benchmark only**: the findings page must say that this is not the ensemble envelope and may not
   transfer to it, and it supports no change to how the briefs set a range from the ensembles. The real thing is being built from now on: since
   Dec 15 the `runs-<season>` branch keeps every reduced ensemble run the `flow` lane fetches
   (`pipeline/README.md`), for a range check against outcomes at season's end. NOAA's archive of past GEFS
   members was sized and is not pulled (1.9 million requests for six seasons; `research-data`, `noaa-sizing/`).
   **Added Dec 15 (Aybars): a daily range test from the Blend.** NOAA's archive holds the Blend's 24 h
   water percentiles since May 2020, in the 00/06/12/18z runs only; the 06z run is used (out about an hour
   later, before the cutoff), with 24 h periods ending every 6 h to 90 h ahead and every 12 h after that. For six seasons, leads 1 to 7, count how often the
   observed 24 h water at each site falls between the 10th and 90th percentile (nominally 80%; on dry days
   both percentiles are 0, so "inside" can exceed 80% and each 10% tail is a ceiling, not a target: PR 17), by site, lead and season. Single days only (daily percentiles cannot be added into a 3-day
   range), water only, and the percentile product is not the same as the Blend's main 6 h totals, so the
   result speaks for the percentile product alone. The 24 h window the files carry is matched to the
   observation day and any offset is stated.
3. **Ratio:** observed snow and water at Alta-Collins (the `climo` cache) against lead-0 700 hPa
   temperature and wind. Rendezvous Bowl's archive has new snow only (`research-data`,
   `rendezvous-bowl/`), so Jackson's ratio rests on the live plot-water rows alone until the avalanche
   center supplies water.
4. **Lead time (moved to the Blend, Dec 15, Aybars; scope change after the sizing).** Whole runs of the
   Blend from NOAA's own archive, six seasons (2020–21 to 2025–26), one run a day: the 07z cycle, which is
   published about an hour later (well before the cutoff in both standard and daylight time), runs 264 h.
   Its 6 h totals end at 00, 06, 12 and 18z (the pull found this; the plan first said 07z), so a day of
   four totals ends at 06z: midnight Mountain daylight time, one hour before midnight standard time. The
   offset is stated in the findings and the matching to observation days is fixed before scoring. Main-file 6 h totals only, never mixed with the percentile files (the two disagree
   for the same day). A 264 h run holds a 3-day window at leads 3, 5 and 7 and a 7-day window at lead 3;
   7-day windows at leads 5 and 7 are out of reach. Two days are missing in January 2021. Six seasons
   still leaves the rare tier as a list of storms; counts are reported with their n, and a notice rule
   changes only through a rule card and Aybars. The whole HRES runs (two seasons) stay as a cross-check on
   the seasons both cover. The Blend's grid has no terrain field, so grid-cell height at each site is
   unknown from the archive itself; Jackson is the site to distrust first.

**Known limits:** two seasons of forecasts for questions 1 and 2's benchmark, one of them the warm outlier;
one model (the Blend) for question 4, six seasons; the cost of the day-older stitched hours is measured for HRES in 2025–26 on only; no ensemble history; a grid cell is not a stake; Alta is the only stake with water; past
publication delays are unknown; rare events are too few for rates.
**The Blend changed under the backtest, and the live Blend is newer than any of it** (NWS service change
notices, found Dec 15): a patch on 2022-07-19 fixed a low bias in its 6 h totals at 54 to 168 h (SCN22-47);
v4.1 on 2023-01-17; v4.2 on 2024-05-15; v4.3 on 2025-05-27 (moved from May 20); v5.0 in spring 2026 (NOAA MDL gives May 5),
with a v5.1 reported for November 2026 (not confirmed from here). The six-season table is therefore split
at the 2022 patch, 2025–26 (v4.3) is the closest season to today's, and **no column includes v5.x**: the
table describes how the Blend has behaved, it is not a calibration of the Blend in the briefs. Only this
season's live scoring tests v5.x.
The daily range test (question 2) is grouped the same way but on the percentile product's own history, by run
date: v4.0 is split at the May 2021 QMD fix (SCN21-27A) and the July 2022 QPF06 patch because neither notice
says whether the percentiles changed (not at SCN21-24, Mar 29 2021, equally silent: too few days to stand alone), then v4.1 (PQPF recalibrated), v4.2 (smoothed precipitation quantile
mapping) and 2025–26 (v4.3) held out; reasons and links in `pipeline/blend_score.py` (`QMD_VERSIONS`).
**How the range test is read, fixed Dec 15 before any result (Aybars approved):** v4.1 and v4.2 answer, each
on its own, and a reading counts only if both show it; 2025–26 is the check; the three v4.0 columns are
history. **The wet-day tables (p50 at least 0.10") decide anything about how wide a range should be**: a dry
forecast's range holds a dry day trivially, so the all-days tables are context only. Leads 1 to 5 (no
percentile period ends within 6 h of the observation day at 6 and 7).
**Per-gauge tables exist** (`per_gauge.md` from `pipeline/blend_score.py score`, leads 1 and 2): each gauge scored alone; "co-located" = within 2.5 km of the Blend grid point its forecast was read at (`CO_LOCATED_KM`), beyond that "mismatched" and not for findings. The pooled regional figures mix both kinds. The cut is geometric but was written down after per-gauge figures existed (the by-series bias table in `q1_blend.md`; the Dec 15 exploratory lead-1 wet-day range misses, two of them on `research/backtest.md`), so it was not set blind for those cells (and the stake's own tables were already published whole); a co-located finding counts only if stated with whether it holds for the same-cell gauges alone and with the gauges within 5 km added (both marked on every row), and a cut with no gauge for the place is "not testable", not "holds".
**Gauge-step column (definition for review, Dec 16; written after the range results and `research/backtest.md`
Table 8 were seen, so it is reviewed before it is run).** *What it shows:* in every range-test cell, pooled
(`q2_range.md`) and per gauge (`per_gauge.md`), whose site-days come from gauges read in 0.1" steps, the share
below p10 and the share above p90 as a pair "surely–possibly": the share outside whatever the true water was
within the step, and the share that could be outside. The reported inside/below/above are unchanged beside it.
A cell printed as thin (under 20 site-days per gauge) stays n and "thin" only. *How it is computed* (as §6's
"Gauge step", `pipeline/hrrr_score.py`): a series is stepped where it is SNOTEL and every daily value is a whole
0.1" (`series_step`); the stake, read directly and not a difference of readings, has no step column. A SNOTEL
day's value d is the difference of two readings in 0.1" steps, so the water that fell lies in
[max(d − 0.10", 0), d + 0.10"] whether the gauge rounds (each reading within 0.05") or truncates (each reading up
to 0.1" low): the interval is the same either way, so which one a gauge does need not be known. A day whose raw
difference is under −0.10" is a gauge correction: what fell is unknown, so it stands for 0 to no upper limit
(never surely outside; possibly above; possibly below where p10 is above 0). It stays in the cell, unlike §6,
because the reported columns beside it score it as 0 and the column must share their n; the corrections are
counted per gauge and printed with the tables, with each series' step. Two gauges of one site (the pooled table's mean): the mean of their lower
ends to the mean of their upper ends. Surely below: the upper end under p10; possibly below: the lower end under
p10; surely above: the lower end over p90; possibly above: the upper end over p90; a value equal to a bound is
inside, as now (in mm, rounded as `inside`). So surely ≤ reported ≤ possibly on every tail. Each tail's site-day
counts are printed beside its rounded shares, and the 10% rule and any P are read from the counts (10 of 96 is
over 10% and prints as 10%). *What it may change
in a reading:* it can only take one away. A tail reading over 10% (by the rule above, and any P written beside
it as `research/backtest.md` Table 5's) counts only if the surely share shows it by the same test; a tail read
as within 10% counts only if the possibly share is too; otherwise the tail "depends on the gauge step", neither
a finding nor a clean bill. Every rule above still applies (v4.1 and v4.2 each, 2025–26 the check, wet-day
tables decide, co-located gauges with the two neighbouring cuts). *What it may not change:* the reported
columns, n, subsets, version groups, the thin rule or the pairing cut; it never makes a reading the reported
share does not show; the step, the interval and the treatment of corrections are not changed after its results
are seen. Question 1's tables are untouched (corrections stay 0 there; `IMPROVE.md`'s proposal to drop them is
separate). It replaces neither of Table 8's recounts (unresolvable days counted as inside; resolvable days only,
p10 at least 0.10"): it bounds the rate on the cell's own site-days instead of picking a subset by the forecast.

**Tests the scoring code must pass before any result is read (question 4):** disjoint windows inside the
spacing don't both count (Dec 1–3 and Dec 4–6); the Dec 7 signal above earns lead 3 and no lead-5 credit;
a false alert is dated from its own issue date; a window built from two runs is rejected; an incomplete
lead window is left out, not scored as a miss; a signal over an observation gap is excluded, not false; a
partly observed window that already reaches the tier is excluded too, not a hit; one storm signalled at
two leads is one event in each lead; a 6-day run is never used for a lead-N window.

**Tests for the stitched fetch (questions 1 and 2):** a request for stitched lead 7 is refused; a valid
hour whose source run is the 06z run of day S-N is read from `previous_day(N+2)` for IFS 0.25°, HRES and
GFS, in January and in April (standard and daylight time); the same hour for the Blend is kept; at lead 6
that site-day lands in the "approximate" table and not in the strict one; the cutoff is 13:00Z on a
January date and 12:00Z on an April date; a model whose sample of stitched precipitation hours does not
rebuild from whole runs is refused; the failed-hour and replaced-hour counts in each table are equal at
leads 1 to 5, by model, and both zero for the Blend; at lead 6 for IFS 0.25°, HRES and GFS the replaced
count is zero and the failed count is not; the stitched-against-whole HRES comparison
uses only dates and leads both sources cover, drops a day either one lacks, and has no row before
2025-10-01; its error table uses only site-days with an observation, the same ones for both forecasts.

**Done when:** `research/backtest.md` answers the four questions with counts, says what it could not
answer, and lists the rule-card changes it supports.

## 2. Rendezvous Bowl record (done Dec 15)
Daily new snow for Rendezvous Bowl (1975 on) and Raymer (1997 on), Nov 1 to Apr 30, pulled through the
avalanche center's public form in the browser and checked file by file: `research-data`,
`rendezvous-bowl/` (README there has the method and limits). Still open: the archive has no water and
does not say which 24 hours a day covers, and on the three plot-days that could be compared it matched the
5AM–5AM sheet the scorer reads only once. An email asking the center for water, the clock and whether the
two are one series is drafted for Aybars to send. A Jackson section in the `climo` lane is a pipeline
change and comes as a PR.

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

## 6. Short range: an HRRR backtest and an RRFS side-by-side (added Dec 15, Aybars)
**Dropped Dec 26 2026 (Aybars):** the April retest of HRRR day 1 against day 2. One more winter is unlikely to change how we use it.

**Why:** the Blend backtest stops a day before the snow and tests no short-range model, and Colorado day
trips are decided the night before from HRRR, the RRFS ensemble and the Blend.

**What the archives hold (probe, Dec 15; raw listings on `research-data` under `shortrange-probe/`).**
- **HRRR** (`noaa-hrrr-bdp-pds`): from July 2014. 48 h forecasts on the 00/06/12/18z runs only since
  version 4 (scheduled Dec 2 2020, SCN20-46: absent on 2020-11-01, present 2021-01-15). Each hourly file
  carries run-total water (APCP) and the model's own snowfall (ASNOW) as records of 0.5 to 1.5 MB with an
  `.idx`. The first estimate here (one run a day, about 4 GB) was low: the fetch as built reads two runs a
  day at 14 leads and measured about 23.5 GB of download for six seasons (PR 26; read on GitHub's runners,
  not kept; what is stored is point values, about 145 MB). **To confirm before scoring:** that HRRR has
  stayed at version 4 since (PR 26's review read NCEP's release notes: no change to model physics or to
  precipitation or snowfall output; nine version numbers have no note in the package).
- **RRFS** (`noaa-rrfs-ops-pds`): the deterministic run and the ensemble products from Aug 12 2026 (the
  pre-launch parallel), ensemble members from Sep 9 2026; operational Nov 3 2026 (SCN26-48, updated).
  The earlier prototype feed is gone. `noaa-rrfs-pds` keeps the version 1 retrospective for **Jan 8 to
  Feb 8 2024** (32 days, four runs a day to 84 h, deterministic, APCP and ASNOW). NOAA's retention of the
  operational archive is not known.

**Questions, fixed now.** (a) HRRR, six seasons from Dec 2 2020: observed water given the forecast, as
question 1's forecast-binned table, at the same sites, bins, observation clocks and held-out season; one
evening run (00z) and one morning run (12z), day 1 and day 2. (b) The same days scored for the Blend at
lead 1, so the two can be compared on paired days. (c) HRRR's snowfall against the Collins stake's snow:
the first test of a snow forecast. (d) RRFS: the retrospective month and Oct 1 2026 to date, beside HRRR
and the Blend on the same days. **A description only:** about a hundred days cannot fill a binned table,
and it is never evidence for a rule card.

**Read each forecast where it is checked (added Dec 15, from the quick look on `research-data`,
`quicklook/`):** the Blend pull read one point per site and some gauges sit 4 to 31 km from it. This pull
reads HRRR and RRFS at every gauge's own coordinates and at the resort point, and scores each observation
against the forecast at its own point.

**Two claims to test, from Seth Linden (relayed by Aybars, Dec 15; `playbook/model-trust.md`):** (e) both models
are much less reliable beyond 24 h: score day 1 against day 2 for each, same sites and days; (f) HRRR is better on
total water and RRFS on the rain/snow line: compare their water on paired days (the RRFS side is the description
in (d), too few days to settle it), and say plainly that the rain/snow line is not tested by a water total.
**Which windows test which claim (Dec 16, PR 26 review; definitions in `pipeline/hrrr_archive_fetch.py`'s
header):** (e) is tested at the resorts by *first24* (the 12z run of the day before the report morning, f00 to
f24, wholly inside the first 24 h; f00 to f23 in daylight time) against *long* (the 12z run two days before,
f24 to f48, wholly beyond): the same cycle, day 1 against day 2. In daylight time first24 is 23 h, so
compare it with the same 23 valid hours of long (f24 to f47, stored), not long's 24 h window, and say that
both are 23 h against a 24 h report (324 of 1,087 resort mornings; final review of PR 26). *Short* (00z, ending 32 to 36 h out) against *long*
is a 12-hour difference with short straddling hour 24: a weaker test, and the only one at the gauges, where
first24 covers 20 h (SNOTEL) or 23 h (Collins) of the 24. For (b), *long* (12z of S-1) is the window nearest
the Blend's lead 1 (its 07z run of S-1), 5 h newer; short is 17 h newer.
**Colorado's yardstick is the resorts' own daily snow** (six seasons, read Dec 15; the full set is private, see
`research-data` `stakes/README.md`): HRRR's snowfall is scored against it at the resort point, busts included.

**Limits known now:** the same gauges as question 1 (not resort stakes; Colorado likely pooled); no
ensemble spread for HRRR; the RRFS ensemble the briefs read has no winter history at all.

### Scorer design (fixed Dec 16 2026, before any result)
Written from the fetch's metadata (cells, terrain heights, column names), `pipeline/obs.json` and the private
set's header, resort list, dates and counts of blank and estimated rows; no stored forecast value was read or
set beside an observation. Frozen once reviewed (`pipeline/REVIEW.md`, Mode C). Window names and leads: the
fetch script's header. Population: question 1's, from 2020-12-02. Inches (APCP and ASNOW mm ÷ 25.4).

**Observations and clocks.** One row per site-day and window; the three windows are never pooled.
| Yardstick | Its 24 h ends | Answers |
|---|---|---|
| SNOTEL daily water, day S (question 1's gauges and data) | 08Z S+1 | (a), (b), (e) water at the gauge |
| Collins row S, water and snow (the `climo` cache) | 11Z S+1 all year | (a), (b), (c), (e) |
| A resort's reported snow, report morning M (private set, nine resorts) | 5 am Mountain on M: 12Z in standard time, 11Z in daylight time | snow at the resort, (e) |

Alta's snow is scored once, on the Collins row; its resort-reported series (the same plot, 11Z all year) is
printed beside it as a check on the private set, not pooled. A clock-change morning (a 23 h or 25 h report)
is left out at the resorts. Where the end is 11Z (daylight-time resort mornings, Collins all year) *first24*
is 23 h (f00 to f23): for (e) it is paired with long's f24 to f47 on its own line, labelled 23 h against a
24 h report, and long's own table keeps f23 to f47. At SNOTEL first24 (20 h) is a description only. First24
is issued 24 h before the report (5 am the morning before), short 36 h, long 48 h. **None is the night-before
forecast** a day trip is decided on: that is *eve*, below.

**Cell (`points-<label>.csv`, HRRR terrain).** A SNOTEL gauge is scored at its nearest cell (0,0). A resort or
the Collins stake is scored at the block cell whose terrain is nearest H; cells within 50 m of that best match
count as equal and the one nearest the point wins. H is the stated height of the resort's stake in
`pipeline/obs.json` 'reports' (the primary one where it lists several); where none is stated, the point's
ground height in `research/hrrr_points.json`. Snowmass uses the plume point's block
(`DECISIONS.md`, Dec 16); the rule returns the plume's own cell. RRFS is read at the same cells (same grid;
its own terrain there differs by up to 233 m and is printed).
| Point | H, m (source) | Cell (dj, di) | km | Terrain, m | Nearest cell, m |
|---|---|---|---|---|---|
| CLN-STAKE, R-ALTA | 2,945 (9,662 ft plot) | 0, 1 | 2.0 | 2,929 | 2,825 |
| R-SNOWBIRD | 2,999 (about 9,840 ft, unconfirmed) | 0, 0 | 0.9 | 3,044 | same |
| R-JACKSON | 2,920 (Rendezvous Bowl, 9,580 ft) | 0, -1 | 3.3 | 2,891 | 2,719 |
| R-TARGHEE | 2,682 (Chief Joseph, 8,800 ft) | -1, 1 | 2.7 | 2,653 | 2,513 |
| R-STEAMBOAT | 3,165 (summit stake, 10,384 ft; 3,225 until Dec 29 2026, same cell) | 0, 1 | 3.9 | 3,043 | 2,974 |
| R-SNOWMASS-PLUME | 3,234 (stake, 10,610 ft) | 0, 0 | 0.04 | 3,290 | same |
| R-WINTERPARK | 3,149 (point) | -1, 0 | 2.0 | 3,196 | 2,934 |
| R-ABASIN | 3,696 (point) | 0, 1 | 2.0 | 3,718 | 3,431 |
| R-COPPER | 3,434 (point) | 0, -1 | 1.8 | 3,418 | 3,332 |
| R-HIGHLANDS | 3,222 (point) | -1, 0 | 3.0 | 3,335 | 2,937 |

Every resort table is printed at the rule's cell and at the nearest cell; a statement counts only if it holds at
both, otherwise it "depends on the cell". One forecast-only line gives the mean forecast at each of the nine.

**Tables.** Water: question 1's forecast-binned cell and bins (`FC_BINS`), per gauge, never pooled, worded as
the forecast at the gauge (`DECISIONS.md`, Dec 16). Snow: the same cell with forecast bins of under 1", 1 to
3", 3 to 6", 6 to 12" and 12"+, plus per window: of days HRRR **said 6"+**, the share reported 6"+ (hit) and
under 3" (bust); of days **reported 6"+**, the share HRRR said under 3" (missed; picked by what fell, so
secondary). Columns: before 2025–26 pooled, 2025–26 held out ("Fitting"; nothing is fitted here), single
seasons as a description. Under 20 site-days is thin (ROADMAP §3). Resorts pool by region only where
`obs.json` states the report time as 5 am, the clock scored here (Jackson; Steamboat, Arapahoe Basin, Copper),
and a pooled cell also needs 20 distinct dates. Targhee's resort states 7:00 am ("24 hour totals are updated
every morning at 7:00am", grandtarghee.com/the-mountain/cams-conditions/mountain-report, read Dec 17 2026):
`obs.json` carries 07:00 for the live scorer, but no stored window ends at 7 am, so here Targhee stays on the
5 am clock in its own table, unpooled, a description (its window stops two hours early). Snowbird, Winter Park,
Snowmass and Highlands stay on the assumed 5 am clock in their own tables, a description until a time is stated
(Dec 17 search found none; Snowmass and Highlands stake pages say the 24 h total runs "from 4 PM",
aspensnowmass.com, which is not a report time). No clock is chosen by its fit to the
forecasts. **A bias reading** needs the cell's mean forecast outside the observed 25th to 75th percentile
before 2025–26, and 2025–26 not thin with its median on the same side of its own mean forecast.
**Gauge step.** The scorer prints each series' step. Where it is 0.1" (every SNOTEL: `research/backtest.md`,
Table 8) the daily value d is the difference of two stepped readings (`backtest_score.snotel_water`) and stands
for d − 0.10" (not below zero) to d + 0.10", whether the gauge rounds or truncates: medians are printed as
reported and marked; a mean forecast-minus-observed gap under 0.05" is "within the step"; in a paired table a
forecast is "closer" only if closer at both ends of that interval, else a tie. A raw difference under −0.10" is
a gauge correction, not jitter: what fell that day is unknown, so in this section the site-day is left out of
every table and of both sides of every pair, counted per gauge and printed. Question 1 keeps it as zero, unchanged.

**Paired comparisons** (same site-days, every member present: shares of days closer, exact two-sided binomial
on the non-ties, each side's mean error and median absolute error). Site-days of one storm are not independent
(as question 4's "Independent events"), so the binomial counts storm blocks, drawn without regard to who
was closer. Blocks are drawn once per comparison, on its all-days table, and its subsets keep them: a date is
wet if at any of the table's sites the observation or either member's forecast is 0.10"+ of water (1"+ in a
snow table); each run of consecutive wet dates is one block, and so is each run of consecutive dry dates; a
date with no paired site-day ends a run. A block casts one vote, the majority of its non-tied site-days; a
block with none, or an even split, is tied and dropped. A
reading needs 20 non-tied blocks before 2025–26 with P under 0.05, and 10 non-tied blocks in 2025–26 on the
same side of half; anything less is a description, site-day shares beside it. **(b)** HRRR long against the Blend's lead 1 (matched as
question 1's "Matching the Blend's windows"), water, on all days and on days either says 0.10"+ or 0.50"+;
findings only at co-located gauges (`CO_LOCATED_KM`) and Collins. **(e)** Resort and Collins snow: first24
against long, the 24 h and 23 h pairs separately and together, on all days and days either says 3"+, with each
one's said-6"+ hits and busts; at the gauges short against long on water, labelled the weaker test. **(d),
(f)** RRFS at the same cells and windows, days listed with n: no bins, no rates, no rule. It sits beside HRRR
and the Blend only for Jan 8 to Feb 8 2024, the only RRFS days those two pulls (both end Apr 30 2026) cover;
its 2026–27 rows stand alone, marked unpaired, until matching runs are pulled.

**Missing.** A window needs both run totals (the fetch's rule) and a valid observation, else the site-day is
left out of that window and counted by reason; nothing is filled with zero. A private row counts only with a
value and `estimated` = no. Alta's Feb 13 to 18 2021 (`stakes/README.md`) is left out of its check line.

**Limits known now.** Stake positions are unpublished at five resorts, whose H is a
polygon centroid's height. The scored cell is up to 3.9 km from the point, and 182 m under H at Steamboat; the
50 m tolerance is a choice (at zero, Snowbird, Steamboat, Arapahoe Basin and Highlands move a cell). Jackson's
history is the resort's headline, which leans to the snowier of two plots (`obs.json`). The report clock is
checked at Alta only. About a quarter of the private rows are estimated and left out. The private rows cannot
be published: findings carry counts, and `stakes/resort_days_6in.csv` is the public check. In (b) HRRR is 5 h
newer and at the gauge's own cell, the Blend at its grid point with a 1 to 2 h offset, and no column is v5.x.
A run's issue time is its nominal start. Still to confirm: HRRR stayed at version 4.
**Tests before any result is read:** the cell table is rebuilt from the points files; a January resort morning
uses f24 to f48 and an April one f23 to f47; Collins ends at 11Z in both; a clock-change morning and a missing
run total are left out, not scored; an estimated row is never an observation; a 0.0" reading against forecasts
of 0.02" and 0.08" is a tie, and so is a 0.1" SNOTEL day against 0.00" and 0.08"; six non-tied site-days on two
consecutive wet dates are one block and give no reading; a three-day storm of win, tie, win casts one vote; a
dry date between two storms separates them; a day the gauge fell 0.2" is in no table or pair of this section; a
2026–27 RRFS day has no HRRR or Blend beside it; a pair missing one member is dropped from both sides.

**Open questions for Aybars (the default applies unless he says otherwise before the first result):**
1. Steamboat's height: the summit stake he asked to have scored (default), or the mid-mountain stake the
   history reports (about 9,080 ft; the rule then picks cell 0, -1 at 2,669 m, 2.4 km away).
2. The five resorts with no stated report time: description only until confirmed (default), or accept 5 am
   as he did for Copper, which lets Winter Park, Snowmass and Highlands into the Colorado pool.
3. Jackson: score the resort's headline as it is, labelled (default), or wait for Rendezvous Bowl's own
   record, whose clock the avalanche center has not confirmed (section 2).

### Night-before window (fixed Dec 17 2026, before any 18z value or eve lead was read)
Aybars chose it ("Def A", `DECISIONS.md`): the evening run's forecast for the coming night. Written from the fetch's
header and leads only; the seven 18z test runs on `research-data` (PR 42) were not opened.
- **Eve** = the 18z run of M-1 (11 am MST, noon MDT), from its start to the report's end: f00 to f(6+hE), 18 h in
  standard time, 17 h in daylight time and at Collins (11Z). Defined at the resorts and Collins only; not at SNOTEL
  (08Z: 14 h of 24).
- **Like for like:** each partner is the same valid hours (18Z M-1 to the end) of an earlier stored run: first24's
  (12z M-1) f06 to f(12+hE), 6 h older; short's (00z M-1) f18 to f(24+hE), 18 h older; long's (12z M-2) f30 to
  f(36+hE), 30 h older. The extra stored leads (12z f06 and f30, 00z f18) are the fetch's `--leads eve`.
- **The mismatch.** The report covers 24 h; its first 6 h (7 in daylight time and at Collins), from its start to 18Z on
  M-1, are in no member of an eve pair. No sub-daily observation is in the data: the resort reports are 24 h, the Collins
  cache is daily (the plot's 16:00 MST read is 23Z, not 18Z), and SNOTEL hourly is not pulled. So:
  1. **Scored on quiet mornings only.** Short's run (all the uncovered hours: f(hE) to f18) and first24's run (f00 to
     f06) both forecast under 0.5" of model snow there (a choice, not tuned; first24's run has six of the seven hours at
     an 11Z end). Decided once per resort and morning at the rule's cell; the nearest cell and the pools use the same
     mornings, and a morning with either total missing is not quiet. Chosen from forecasts,
     never from what fell. On these mornings the report stands for the eve hours, and (e)'s pair rules apply
     unchanged: closer, blocks (drawn on the quiet pairs), the reading bar, the stated clock, both cells, 20 pooled
     dates. Snow that fell in a quiet morning anyway still favours the larger forecast: a stated limit.
     Meeting that bar is a description, not evidence for a rule, until `ROADMAP.md` §3's season-by-season check is
     run on these pairs (the bar here still reads before 2025–26 and 2025–26, two spans).
  2. **All mornings: a description only,** the same pairs, labelled "the report's first 6 or 7 h are in neither
     forecast": where snow fell in them, the larger forecast looks closer.
  3. **Agreement, forecast only:** eve minus each partner on every morning with both: n, mean, median absolute.
  No binned table: an 18 h forecast against a 24 h report would read as a low bias. Rejected: filling the 6 h from
  another run (eve's score would carry that run's error). Snow at the resorts, pools and Collins only, as (e); no
  water pairs. Built in `pipeline/hrrr_score.py`.

**Done when:** `research/backtest.md` has a short-range section with counts, or says why not.

## 7. Blind replay of the forecaster (design fixed Dec 17 2026, before any replay was run or scored)
**Why (Aybars, Dec 17):** the system is a forecaster on top of the models (read the models and the NWS, apply the
playbook, give a range and GO/WATCH/SKIP). Its live record is a few rows; six seasons of model archive and resort
reports exist. Replaying the method on past dates, blind, gives its record now. **Gate:** it can change how far a
brief's own range is trusted against the raw Blend (a range's width, the Blend's weight in a brief) and the rule
cards at the ~Jan 10 playbook review; it comes up in every brief.

**Unit.** A *replay* = one region (Utah: CLN; Jackson: JHRV, GTFM; Colorado: STORM, CABTP, SCEC2, CO070, SMASS)
and one issue day D, issued as at 9:30 am MT on D like the morning brief. Per site, two rows in
`live/forecasts.csv`'s columns: report morning D+1 (lead 1) and mornings D+2 to D+3 summed (lead 2), each with
snow ml/lo/hi at the scored stake (`pipeline/obs.json` "reports", primary) and water ml/lo/hi at the site's SNOTEL
station(s); plus the region's GO/WATCH/SKIP with best day, logged and not scored in this batch (`TODO.md` D).

**Picking cases without the outcome.** A script (seed 20261217, committed before it runs) draws from the
**eligible** issue days, Dec 1 to Mar 31 of 2023-24 to 2025-26: days whose 06z Blend run and IFS, GEM and GFS leads
are all stored. Those three start in January-February 2024, so 2023-24 is its last weeks only. The eligible list,
with its count per season, is committed before the draw; a missing HRRR run or NWS discussion does not exclude a day
(the packet says so). Days are at least 5 days apart per region, stratified by the **Blend's own forecast at issue**
(06z qmd p50 water, summed over D+1 to D+3, largest site in the region): *dry* under 0.10", *light* 0.10-0.50",
*storm* 0.50"+. The script reads no observation. First batch: 36 replays, 12 per region, 3 dry / 4 light / 5 storm
per region (every stratum, and every season as far as its eligible days allow); rates are reported per stratum and
also reweighted to each stratum's share of all eligible days, as a description, so the storm-heavy draw does not
pass for an average day. Busts come in by this route (Blend storms that missed, light days that boomed). Separately
a **surprise set**: 4 replays per region drawn from issue days whose Blend p50 was under 0.50" but a report morning
in D+1 to D+3 was 6"+ in the public `research-data` `stakes/` file. It is picked on the outcome, so it is shown in
its own table and never pooled. No packet carries its stratum or set, and surprise replays are mixed in with the
rest, so a forecaster cannot tell which kind it has.

**What the forecaster gets** (one packet per replay, built by script from stored data only, frozen and hashed on
`research-data` `replay/` before any forecast is made): the Blend (qmd p10/p50/p90 24 h water and core 6 h totals,
D+1 to D+7, last run before issue); IFS 0.25, GEM and GFS daily water by lead from the backtest's stored runs, read
under §1's "Issue cutoff" check counted from D (GFS leads 1-2 only, as the backtest refuses the rest); HRRR 00z and
12z of D where stored; 700 hPa temperature and wind at the sites up to 12z on D only (backtest `l0_700` is lead
zero, the weather that happened: no later hour goes in); SNOTEL water and depth through the morning of D; the NWS
area forecast discussion for the region's office issued last before 9:30 am MT on D, from IEM; the playbook at the
method version below; `cases/INDEX.md` and `cases/` minus every case of that region whose dates fall within 14 days
of D. **Nothing published after 9:30 am MT on D goes in;** an input whose publication time is unknown and not
covered by that check is left out. **Missing, and named in every packet:** OpenSnow and other expert posts,
ensembles and plumes, WeatherBell, RRFS, upper-air maps and satellite, avalanche and road reports, the NWS point
forecast. So a replay tests a thinner input set than a live brief: models plus the NWS, read through the playbook.
**The year is hidden:** dates show as month and day with D = "day 0"; the season's stage stays.

**Keeping the outcome hidden.** Three workers, never the same session: a builder (`sc-builder`) writes the
picker, packet builder and scorer; the forecasters (the daily brief's model, **one fresh session per replay**) read
only a folder holding that one packet and the playbook copy, with no network, git or other path, and write only
their rows; the scorer runs after every row is committed. One replay per session because packets leak into each
other: a case removed from one packet's library can sit in another's, and a later packet's SNOTEL history can show
an earlier replay's outcome. While forecasts are made, no truth file is on that machine: the resort record
(`private/`) is not copied in and `research-data` is not checked out. Each forecaster lists every file it read; any
file outside its folder voids that replay.

**Leak check (storms the model may remember).** After all rows are frozen, a separate session gets each packet and
is asked to name the year and the storm, if it can, and what fell. A replay whose year it names is marked
`recognized`; whether its guess of the D+1 to D+3 snow at the region's largest site (the stratifier's) is within 20%
is logged too, as a description only, because a good reading of the packet gets close without remembering anything.
Separately, a replay is `in_sample` when a case filed before Dec 17 2026 in that region lies within 14 days of D
(the playbook's rule cards may cite it). The primary sample is all replays, declared here; every result is shown
again without recognized and in_sample replays as a sensitivity table, which decides nothing.

**What is scored, against what.** The live scorer's rules unchanged: snow against the resort's report (`private/`
full daily record, reported mornings only; a morning marked estimated or missing makes the row unscorable), water
against SNOTEL; the slices, lead split, independent storms and reading statistics of `pipeline/score_forecasts.py`'s
"Slices" and "First reading" (PR 51; whatever that PR merges is used): range hit against ~80%, bias, 6"+ membership
(both / forecast only / reported only), 1"+. **Baseline, the raw Blend:** snow = the Blend's own snowfall (ASNOW)
over the same report mornings; water = qmd p50 (the two days' p50s added for the lead-2 row: a point value, not a
two-day median). Both come from the 06z run of D, **one fixed run for every site**, fetched for the picked runs
only. It is chosen because the D+1 window opens before issue (04:00 MST on D at Alta) and qmd exists only in the
00/06/12/18z runs; it is not the latest covering run everywhere (Targhee's window opens at 07:00 MT, inside the 12z
run). The qmd day is §1's matched 24 h period (06z to 06z for a SNOTEL day of 08z to 08z: two hours early, stated
beside every table). A snow pair is kept only where the run's snowfall periods start and end on the stake's report
hour; any other pair, and any site with no confirmed report clock (`obs.json`), has no snow baseline row, and the
rows left out are counted by reason. The Blend's water range is qmd p10-p90 on single days only (lead 1, and D+2 and D+3 each
beside that day's SNOTEL water): daily p10s and p90s do not add up to a two-day range, so the lead-2 row has no
Blend range beside it. "Closer than the Blend" = absolute error of our ml against the Blend's, paired rows, counted
per storm. **No test is run on this batch:** the storm vote is unweighted while the draw is stratified, and PR 51's
majority-hit vote is not row coverage (three independent 80% rows give a majority hit 89.6% of the time). Every
replay number is a description until a test that matches the draw and the statistic is fixed here, before a second
batch.

**Labels, kept apart from live rows.** Replay rows go to `research-data` `replay/forecasts.csv` (live columns
plus `replay_id`, `stratum`, `recognized`, `in_sample`), never to `live/forecasts.csv`. `source` = replay;
`method` = `pb-<main short SHA the playbook was copied from>+<model ID>`, e.g. `pb-e5adcfb+claude-fable-5-2`, and
`inputs` = `replay-v1` (the packet spec above). A scorecard table beside the live one is a later PR. The
private record stays private: committed per-row results carry hit/miss, slice membership and closer-or-not;
an observed amount appears only for a single report morning already public in `stakes/` (6"+), never for a D+2 to
D+3 sum (a sum beside a public day gives away the private one); errors are published only as aggregates.

**Cost and trust.** 36 + 12 replays, about 4 to 5 hours of worker time. 36 replays reach the slices' 30 rows easily
but not 30 independent storms in the 6"+ slice, so the first batch is a **description**; it is read once, written up
in `research/backtest.md` ("Replay"), and the next batch size is set from what it shows. Known limits: the thinner
inputs (above); the playbook was partly written from these seasons; one model; resort reports are resort numbers.

### Batch 2: formula, forecaster and raw NBM on the same rows (design fixed Dec 20 2026, before the draw, any fit or any batch 2 row)
Batch 1's text above stands as history; what this block does not change in §7 applies as written. It fixes the test
and the leak check batch 1's reading asked for (`research/backtest.md`, "Replay", proposals 2 to 4) and adds §8's
formula as a third forecast. **Not blind to batch 1:** size, mix, slices and the leak redesign were chosen knowing its
published counts. **Gate:** §8's.
- **Draw.** 60 replays, 20 per region, 11 storm / 6 light / 3 dry by §7's stratifier, seed 20261220, committed before
  it runs; at least 4 of each region's 20 from 2023-24 (19% of the 894 eligible days), then as §7. *Amended Dec 20
  2026, before the draw, on PR 81's review:* at least 4 from 2023-24, or as many as fit 5 days apart (Utah: 3); the
  floor step never takes a day that leaves its region's floor out of reach. Arithmetic (mine,
  batch 1's rates): a storm replay gave one 6"+ storm (15 of 15), a light one 0.58 (7 of 12), a dry one none, so 33 +
  18 + 9 replays give about 43 storms at 6"+, about 33 with an NBM pair (17 of 22 had one), and about 48 in the 3"+
  slice (29 from 36), about 37 paired if pairs run alike. The dry days stay: a false alarm shows only there. Eligible
  days are §7's plus, read from forecasts and the calendar only: the 06z run's NBM snowfall is stored (§8); the
  packet's dates (D-2 to D+7) hold no Feb 29; D is 5+ days from every batch 1 pick of its region and every other batch
  2 pick. No surprise set (picked on the outcome; 12 sessions for no test). No batch 1 row is pooled in.
- **Packet `replay-v2`** = §7's plus NBM's own snowfall from the 06z run for mornings D+1 to D+3 (a live brief reads
  it; batch 1's packets lacked it) and a machine-readable block of §8's inputs. The forecaster never sees the formula,
  its range table or §8. `scrub_afd` also removes "weekend", "next week" and other week-position phrases, weekday
  abbreviations in headers, and equinox and solstice times.
- **Four row sets.** *Forecaster:* as §7. *Raw NBM:* §7's baseline, unchanged. *Formula:* written by script from the
  frozen packet's block alone, with the coefficient set that never saw the row's season (§8 "Cross-fitting"), `source`
  = replay-formula, after §8's freeze and before anything is scored. *F0:* raw NBM carrying §8's range table, for the
  range cut only.
- **Slices are unions of each comparison's own forecasts:** a row is in a comparison's 3"+ (6"+, 12"+) slice if the
  report or either of its two most-likely numbers reached it, so neither contestant picks the rows and no third forecast
  does (T1's slice never reads the forecaster). Cut (b) counts the three-way union, a description. Verdicts use the five sites with a confirmed report clock (Alta,
  Jackson Hole, Grand Targhee, Steamboat, Arapahoe Basin); Winter Park, Snowmass and Copper are printed beside, a
  description. Jackson Hole and Steamboat are the resort headline, as in batch 1.
- **One statistic, matching the draw and counting storms.** For forecasts A and B on paired rows, d = A's absolute
  error minus B's, in inches (a tie is 0). Rows are averaged within a replay; replays are weighted by the eligible
  region-days of their region and stratum over the replays drawn there (as §7's reweighted range hit); T is the
  weighted mean over replays holding a slice row. Its 90% interval comes from 10,000 resamples (seed 20261220) of
  **storm clusters**: replays of any region with issue days within 2 days of each other, chained, are drawn together.
  Coverage and the scorer's interval score are read the same way. No per-storm majority vote anywhere.
- **Primary, named now: T1 = formula against raw NBM, 3"+ union slice, rows with an NBM pair** (exact tiling only; a
row whose N is offset is never a pair). The 3"+ slice because
  it holds about a third more storms than 6"+ and the number is given on every snow day; 6"+ is the first check on it.
  **T2** = formula against forecaster, same slice, every scorable row of the five sites.
- **What a result may be called** (all on archive NBM v4.1 to v4.3 and a thin packet):
  1. *"The formula is the better starting point":* T1's interval wholly below 0; T2's not wholly above 0; in the 6"+
     slice T1's estimate below 0 and T2's interval not wholly above 0; and `ROADMAP.md` §3's season check on T1 (all
     three seasons count, at 10+ slice rows from 3+ clusters, and none is above 0). It supports one proposal to
     Aybars: briefs start from the formula's number and the forecaster adjusts from there; its range joins only if cut
     (a) clears it by (a)'s own coverage and interval-score criteria. `[backtest]`
     evidence, `working` at most, rechecked on the live card.
  2. *"No better than NBM":* T1's interval holds 0 or lies above it, and lies wholly above -0.5" (half an inch is a
     whole-inch report's rounding; chosen before any result). The formula's number is dropped; F0's range is still
     read (cut a).
  3. *"Not decided":* anything else: a description, given with estimates, intervals and cluster counts. **A practical
     reading, labelled as one,** may say which side of 0 T1 and T2 fell and in how many seasons; the only step it
     supports is logging the formula as a scored model row beside the brief, changing no number in it, on Aybars's
     yes.
- **Secondary cuts, each with its interval; none can make result 1.** (a) *Ranges:* coverage of each row set's range
  on the rows **its own most likely put at 3"+** (picked by the forecast, so a true 80% range holds 80% there; the
  union slice is printed too, labelled as lowered by its membership), and the paired interval score of formula and of
  F0 against the forecaster. "Too narrow" = coverage interval wholly below 80%. A table range that is not too narrow
  and whose interval-score T lies wholly below 0 supports a proposal to take the brief's range from the table,
  whatever the point number's result. (b) 6"+ and 12"+ membership counts for all three; T1 and T2 at 6"+. (c) *The
  forecaster's move off NBM,* 6"+ paired rows: T (forecaster against NBM) where its number is 0.5"+ under NBM's, and
  where 0.5"+ over; "the playbook pulls big days down" only if the under group's interval is wholly above 0. (d)
  Seasons, regions and leads, and batch 1's proposal 7 recounts, as descriptions.
- **Power, said before the draw: T1's power is unknown.** Intuition only, not T1's test: a sign count on about 37
  paired clusters would need about two storms won in three (exact binomial, one-sided: 26 of 40 is P 0.04; 20 of 30,
  0.05), and an edge of 55 to 60 in a hundred would not show, more so at 6"+. The size (60) and the 90% interval rest
  on cost and Aybars's usable-this-season bar (Dec 17), not on this count. The interval's width in inches is unknown
  until the batch's own spread exists, so none is promised;
  result 2 needs its lower end within half an inch of 0 and may be out of reach. Batch 1's two forecasts
  were level, so if the formula is level too, "not decided" is the likely result and cut (a) is where this batch is
  most likely to say something. No further batch is needed before a result is stated.
- **Leak check, redefined.** NBM and the formula cannot remember a storm: T1 needs no check; every cut holding the
  forecaster does. After the rows are frozen, one separate session per packet fills a form: season guess, confidence,
  clue; what it recalls of days 1 to 3 (an amount / their character / nothing); its packet-only guess of D+1 to D+3
  snow at the stratifier's site. `recognized` = an amount or the character of the scored days from memory (batch 1: 0
  and 7 of 48). `season_named` is logged and decides nothing. The guess column is filled; the scorer prints the leak
  session's and the forecaster's share within 20% side by side, or "not computed". **Sensitivity table:** forecaster
  cuts again without `recognized` and `in_sample` replays. Result 1 also needs T2's estimate there not above 0 when it
  holds 20+ clusters; under 20 it prints "not separable" and result 1 says so. It can remove a reading, never make
  one.
- **Left out:** the cold arm (no playbook): 60 sessions, about 5 to 6 hours, for a question that changes nothing until
  T1 and T2 are known; it is the follow-up if cut (c) fires. Also an arm handed the formula's number: measured on the
  live card instead (§8).
- **Scorer tests before any row is scored:** a ten-row and a two-row replay of one cell weigh the same; replays two
  days apart in two regions are resampled together; a row enters a union slice on any one number; a formula row made
  with its own season's set is refused; one seed, one interval; an unfilled leak form prints "not joined".

## 8. Combining formula (design fixed Dec 20 2026, before any fit was run)
**Why (Aybars, Dec 17):** batch 1 put the forecaster level with raw NBM on snow, both low on big days, ranges
short of 80% where it snowed. He approved this shape: start from NBM, correct it, blend other inputs with stated
weights, build the range from past misses. It is fitted on the stored archive against the resort record, never on
replay rows, frozen, then tested in batch 2 (§7). **Gate:** it can change the snow number and range in every brief and
the Colorado 6"+ day call; next reviewed ~Jan 10. **Written from** file listings, headers, coverage counts and NOAA
index files; no error, bias, hit rate or fitted value was computed and no observation opened. **Not blind to**
published numbers: batch 1's Tables R1 and R2; the short-range descriptions (HRRR's snowfall high at the Colorado
resorts, low at Alta, resorts far apart); "Backtest beside the live card" (NBM's middle number reached 6" at 12:1 on
29% of seven resorts' 6"+ mornings a day out). They shaped the knots at 6" and 12", the per-site scale and the weight
put on the range.
- **Target.** §7's row: resort-reported snow at one site for morning D+1 (lead 1) or D+2 and D+3 summed (lead 2),
  issued as at 9:30 am MT on D, against the private record's reported mornings (so Jackson Hole's and Steamboat's
  numbers are for the headline, not Rendezvous Bowl or the summit stake). **Snow only:** graded first (`DECISIONS.md`,
  Dec 17); NBM's water already has a percentile range. **Leads to D+7: a later amendment:** no replay row tests them
  and GFS is refused past lead 2; the pull below runs to 168 h so none is repeated.
- **Inputs: what the archive stores at issue, one stated run each.**
  | Input (summed over the row's mornings) | Run "last before 9:30 am MT on D" | Stored | Rung |
  |---|---|---|---|
  | N: NBM snowfall (ASNOW, deterministic) | 06z of D, §7's baseline run; never the 00z fallback | **no**: a forecast-only pull first (six seasons, eight sites, 6 h periods to f168, 1 h to f036). Records seen in the 06z core index on one day in each of five seasons (Dec 20); 2024-25 by `replay.py` | all |
  | W: NBM water, core 6 h totals | 07z of D | six seasons | F3 |
  | IFS 0.25, GEM, GFS water | 00z of D or older, §1's check counted from D | from Feb 3 2024 (IFS); late Jan 2024 (GEM, GFS) | F3 |
  | HRRR water, §6's cell at the resort | 00z of D (the 12z run's posting time is known only file by file) | six seasons; lead 1 only | F3 |
  N uses the periods that tile the report morning exactly where they can (then it is §7's baseline), else the nearest 6 h
  periods, four per report morning (eight at lead 2), offset printed (Alta's lead 2 one hour late, Grand Targhee's two hours early). Winter Park,
  Snowmass and Copper use the assumed 5 am morning: fitted, labelled, in no verdict. **Not used:** NBM's water
  percentiles; 700 hPa temperature and wind (stored at lead zero only, and the weather that happened is never a
  predictor); month. Faults carried: IFS's doubled water at leads 4 to 6 through Feb 26 2024 is outside these leads
  and bars those runs from a longer-lead version; GFS enters lead-1 rows only; GEM's wet Targhee is met by F3's
  rescaling.
- **The ladder: four candidates, declared now; no other is tried.**
  - **F0** = N. **F1** = k × N, one k per site and lead (16 numbers): where the stake sits against the grid point.
  - **F2** = k × g(N): g(N) = N to 3", then a line through 6 × r6 at 6" and 12 × r12 at 12", N × r12 above; r6, r12
    per region (6 numbers), with r12 ≥ r6 / 2 so g never falls (the fit's grid skips other pairs). This is where an
    under-call of big days is corrected, if the archive shows one.
  - **F3** = F2 with N first moved toward the other models. C = plain mean of the members' water (IFS, GEM; at lead 1
    also GFS and HRRR), each first rescaled so its total equals W's at that site and lead over the same rows (the
    training seasons' rows where W and that member are both complete; forecast against forecast). N' = N × ((1 - w)W
    + wC) / W where W is 0.05"+; where W is under 0.05" (zero included), N' = the larger of 0 and N + 12 × w × (C - W).
    One w per region (3 numbers) between 0 and 0.5, since NBM already contains these models; k and r stay F2's. Equal
    members: two seasons and a third cannot separate three correlated models. A row without two members
    covering all its mornings takes F2's number, flagged.
  At most 25 fitted numbers. **Pooling, from counts alone before any fit:** a number needs 40 fit rows from 20 storm
  blocks (§6's, wet = N of 1"+ at a site of the region) where it acts (N of 1"+ for k, 3"+ for r6, 9"+ for r12), else
  it is pooled one level up (site, region, all). k and r are held between 0.5 and 2; one on a bound is reported.
- **Loss: mean absolute error over every fit row, dry days included.** Not squared: reports are whole inches with a
  long upper tail, squared error would hand the fit to a few 20" days, and the absolute loss aims at the median, which
  is what "most likely" means. **Under-calls and false alarms weigh the same in the number, on purpose:** the
  asymmetry Aybars acts on (a missed great storm is the worse error, `ROADMAP.md` §3) is carried by the odds of 6"+ below,
  not by shading the number up. Fitted on a fixed grid (steps of 0.05, fixed order, until none moves): a rerun gives
  the same numbers.
- **Picking the rung on out-of-season error only.** Fit seasons 2022-23 to 2025-26 (after the July 2022 patch), §1's
  ski days; F3's w on rows from Feb 3 2024. Each season in turn is left out, the candidate fitted on the rest and its
  error taken on the left-out season. A rung replaces the one below only if its pooled left-out error is 5%+ lower (a
  choice, not tuned) and not higher in any season that counts (§3: 10+ rows of N 1"+ from 3+ blocks); else the lower
  rung stands, and F0 can win. Every candidate's error by season is published. The chosen formula is also run on
  2020-21 and 2021-22, a description of older NBM, not a test.
- **Range, from the formula's own out-of-season misses.** Each fit row has a left-out prediction P and a report R. By
  band of P (under 1", 1 to 3", 3 to 6", 6 to 12", 12"+) and lead, regions pooled: the 10th, 25th, 50th, 75th and 90th
  percentiles of R / P. Range = P × the 10th and 90th. Odds of 6"+, 12"+, 18"+ are frozen as rates, not derived from
  the percentiles: for each lead and each P on a grid of 1" to 30" in 0.5" steps, the share of its band's ratios with
  P × ratio at or over the bar, within 5 to 95%; `apply` rounds P to the nearest grid step (halves up, over 30" to 30"). The under-1" band stores R itself, in inches: its range is
  R's 10th and 90th and its odds the share of R at or over the bar, same limits. The 25th and 75th give a likely band
  from the same table, so the likely band and odds proposed for the briefs (a separate change, not decided here) would
  need no second fit. A band needs 100 rows from 40 blocks (ten a tail); a short ratio band merges with the ratio band below (1 to 3" with
  3 to 6", the one above), then across leads; the under-1" band merges only across leads, never with a ratio band. F0 gets the same table.
- **Cross-fitting: no batch 2 row's season touches the formula that predicts it.** Batch 2 draws from 2023-24 to
  2025-26, which the fit uses. So the whole recipe (pooling, fit, rung, range table) runs four times: on all four
  seasons (the set a brief would use) and with each of those three removed; a batch 2 row is predicted by the set
  lacking its season. Rungs may differ between sets, which is reported; "the formula" in §7 is this recipe. Cost: each
  tested set rests on three seasons (F3 on two at most), less than the live one.
- **Freeze.** One commit on `replay-data` `formula/` before batch 2's packets are built: the script's `main` SHA,
  pooling counts, four coefficient sets and range tables, the error table, a sha256 manifest; §7's reading quotes its
  hash. A later fix is a new label, and both are scored.
- **Private data.** The fit runs only where `private/` is staged (`CLAUDE.md`) and refuses without `--reviewed`.
  Published: coefficients, percentile and odds-rate tables, counts, error aggregates. No row or residual; observed amounts only as
  §7 allows.
- **Inputs the archive lacks** (the Utah Snow Ensemble's GEFS and ECMWF family means, OpenSnow's model, RRFS): none
  enters by feel. One enters only as its own capped-w term, by a dated amendment here, once its own scorecard table
  holds 30 rows in 30 storms at 3"+ with an NBM pair, w fitted leaving each storm out in turn. Each Utah family is its
  own term, never one blended middle (Aybars, Dec 18); a reading labelled unverified stays out. Experts' numbers never
  enter: they are judgments, scored beside ours, and weighing them is the forecaster's job.
- **The forecaster** keeps the call; the formula gives a starting number, range and odds. To keep the adjustment
  measurable the formula is logged as its own model row (`source` = formula, `method` = the frozen label) on the
  system row's site and mornings, the scorer prints system minus formula and which was closer by storm, and the method
  version is bumped the day a brief starts from it (`pipeline/SCAN.md`, "Method version"). None of it is built here:
  no playbook, `SCAN.md` or pipeline file changes with this design.
- **Limits known now.** Archive NBM is v4.0 to v4.3; briefs read v5.x, so a fitted k or r may not carry over and only
  live rows can show it. Seasons and NBM versions split almost alike. The other models have two seasons and a third,
  one the warm outlier. Two sites are fitted to a headline; a quarter of the record is estimated and left out.
  Neighbouring lead-2 rows share a morning (hence blocks). The range steps at band edges.
- **Rejected, for a reviewer to attack.** Fitting on replay rows. Squared error, or a loss that leans high (a cost
  choice hidden in the number). Per-model fitted weights or a regression on all inputs (more numbers than two seasons
  carry). One formula with batch 2's days and a buffer cut from the fit (the same winter stays on both sides, and it
  takes about half a region's December to March days: 20 windows of about a week in 298, mine). NBM water times a
  fitted snow ratio (not the number batch 2 calls raw NBM). A temperature or flow term (no stored forecast). A 12"+
  model (too few days; the odds carry it). A range from the forecaster's misses (about 100 storms a slice: four to
  five batches).
- **Tests before any fit is read:** `coverage` prints counts only; an estimated or missing morning is in no fit row; a
  left-out prediction never uses its season; same inputs, byte-identical output; a number under its count is pooled; g
  never falls (r6 = 2 with r12 under 1 refused); W = 0 with C at 0, below, equal to and above W gives N' ≥ 0; a
  member's rescaling uses only rows it shares with W in its training seasons; the under-1" band's range is in inches;
  w stays in 0 to 0.5; a one-member row falls back to F2; a 00z fallback run gives no row; `apply` reads the packet
  block only; a short band merges, the under-1" band never into a ratio band; odds stay within 5 to 95% and come from the frozen
  rate table, P = 7.24" reading the 7" row; T1's slice ignores the forecaster's number; a lead-2 offset row uses eight
  periods and is no NBM pair.
- **Order of work after this merges** (code steps are PRs; full review for the fit script, the scorer changes and the
  reading):
  1. `sc-builder` (Opus): the NBM snowfall pull, a new product of `blend_archive_fetch.py`; one week first to size it,
     then six seasons on Actions (about 2 worker hours; runner time not sized).
  2. `sc-builder`: `pipeline/formula_fit.py` (`coverage`, `fit`, `apply`) and its tests (about 4 hours, 2 more for
     review rounds).
  3. `sc-builder`: batch 2 in `replay.py`: draw, packet v2, scrubs, leak form, cluster statistic, three-way tables
     (about 4 hours).
  4. Coordinator, where `private/` is staged: `coverage`, `fit --reviewed`, the freeze (under an hour).
  5. Picker, then packets, frozen and hashed (script time).
  6. Forecasts: 60 fresh sessions of the daily brief's model (5 to 6 hours at batch 1's rate), then 60 leak sessions
     (about 2).
  7. Formula rows by `apply`; scoring where `private/` is staged (under an hour).
  8. `sc-analyst` (Fable): the reading in `research/backtest.md` (about 2 hours). About 20 to 24 worker hours in all.

## 9. Big-day under-call (design fixed Dec 21 2026, before any result was computed)
**Why (Aybars, Dec 21: a priority, "let's not bury that one too far"; `DECISIONS.md`).** The three biggest live days
were called at about half of what fell (`IMPROVE.md`), and both replay batches had more "reported only" than "forecast
only" rows at 6"+. Those rows are picked by what fell, which makes almost any forecast look low. This section asks from
the other side: when a forecast called big, where did the report land? **Gate:** it can change the most likely number a
brief gives when NBM calls 6"+ at a site (and through it a Colorado 6"+ day's call), and it supplies evidence to the
odds decision at the first scorecard reading (`DECISIONS.md`, Dec 21). Next use: any 6"+ call at Steamboat summit or Alta
(Tue–Wed Dec 22–23 at Steamboat is the fourth case, `TODO.md`), the Jan 10 playbook review, the Feb 12–21 SLC window.
**Written from** §7, §8, the batch 1, batch 2, "beside the live card" and "Likely band and odds" sections of
`research/backtest.md`, `IMPROVE.md`, `pipeline/obs.json`'s sites, file listings and the private files' column names (no
value opened); no error, bias, rate or residual was computed. **Not blind to** these published aggregates: `replay-data`
`formula/summary.md`, `README.md`, `coverage.txt` (first 40 lines), `pooling.csv` (header, first rows, r6 and r12 lines),
`errors.csv` (first rows); `research-data` `blend/score/results/beside.md`, `blend/asnow/` headers and a stats file's
grid points. They set the prior and the shape check's bounds below.
- **Already published, conditioned on the forecast (the prior).** formula-v1's F0 table (`formula/summary.md`, set
  `all`, 2022-23 to 2025-26, eight sites pooled) is raw NBM's R/N by band of N. N 6 to 12": median R/N 0.87 at lead 1
  (335 rows, 155 blocks), 1.12 at lead 2 (543, 122). N 12"+: 0.73 (124, 75) and 0.91 (242, 77). At lead 1 the 75th and
  90th percentiles were 1.25 and 1.54 (6 to 12") and 1.02 and 1.21 (12"+). F2's fitted curve read at two points (mine,
  set `all`'s lead-1 k with its region's r6 and r12; a fitted median, not a measured bias): Alta, NBM 6" to about 7.4",
  12" to about 9.1"; Steamboat's headline, 6" to about 3.8", 12" to about 7.2". At the bar, given the forecast's own
  6"+ (batch 2 cut (b), paired rows; mine): the report reached 6" on 32 of 37 (forecaster), 31 of 36 (formula), 32 of
  38 (NBM); batch 1's forecaster 21 of 30 (its "What this means"). Collins (`beside.md` table (c), lead 1): when the Blend's
  water p50 reached 0.50", the stake reached 6" on 112 of 140. The three live days were calls of 5", 8" and 4"
  (`IMPROVE.md`): only one was a call of 6"+; two were moderate calls that turned big.
- **What is left, and the question.** F2 asked whether one curve per region, with a per-site scale at every amount,
  lowers mean absolute error over all rows, dry days included, by 5%, and batch 2 asked whether it beat NBM on 3"+
  rows. Neither printed where the report falls given a big call at each site, season by season; Jackson and
  Steamboat were fitted to the headline, not the stakes the live card scores (Rendezvous Bowl, Steamboat summit:
  `obs.json`); our own calls were not conditioned on. **The question:** when a forecast (raw NBM; our logged most likely)
  puts a row at 6"+, where does the report fall against it, at each site, by season, on the stake the live card
  scores; and is any shortfall at the middle (a number a scale can fix) or only in the upper tail (spread, which belongs
  to the range and odds)?
- **Step 0, shape (`diagnose --check`, counts only),** run and reviewed on the PR before any rate is computed. Per pool,
  site, lead, season and cell: rows, blocks, rows per block (median, max), rows in each cell over all rows, gaps by
  reason over rows due (numerator and denominator printed, never a ratio), and a yes or no per bound below. Bounds, chosen now: (1) pool A reproduces formula-v1's F0 table (lead 1: M 493 rows / 176 blocks, B6 335/155,
  B12 124/75; lead 2: 736/139, 543/122, 242/77) and its "Rows left out" table, and says yes or no to "pooled lead-1 B6
  median R/N rounds to 0.87"; a mismatch stops the run until explained. (2) B6 and B12 are 10.1% of lead-1 rows pooled
  (mine: 459 of 4,552); each counting season 4% to 20%, each verdict site 1% to 30%. (3) Gap rate under 40% per site,
  season and lead, Grand Targhee excepted (`coverage.txt`: 51 of 151 lead-2 rows reported in 2022-23); a cell is
  set by N alone, so its gap rate is countable: a site whose B6 gap rate is 15+ points above its all-row rate carries
  "estimated mornings may be the big ones". (4) No B6 block over 15 rows. (5) Pool C: batch 1 main set rows with most
  likely 6"+ = 30 (batch 1: 21 + 9); batch 2 at least 37 (cut (b): 32 + 5, a subset). (6) Jackson's Bowl record on
  80%+ of its pool A rows, else its target line is counts only. Outside a bound: named and reviewed before rates.
- **Step 1, the diagnosis (`diagnose --reviewed`).** *Pools, never pooled with each other.* **A, archive raw NBM:** §8's
  rows exactly (site × issue day × lead 1 or 2; N the 06z snowfall, exact tiling or §8's offset, labelled; R the
  private record, no estimated or missing morning), 2022-23 to 2025-26; 2020-21 and 2021-22 a description. **B, live:**
  `live/forecasts.csv`, source `system`, most likely as logged, truth as `band_score.py`'s live pool, which skips rows
  with no snow range (the Dec 13 Steamboat 8 and Alta 4 rows): those are listed per row, public, never in a cell.
  *(Since Dec 22 2026 that pool also leaves out same-day revisions, in no cell and not listed: `pipeline/score_forecasts.py`
  header, "Same-day revisions". No graded row changed.)*
  Leads 1, 2 to 3, 4 to 5, counted from issue day to the window's first morning; a multi-day window is labelled so. **C, replay:** batch 1 main set and batch 2 forecaster rows and batch 2's raw NBM rows, truth as `band_score.py`
  reads it; no surprise set; the leak caveat on every forecaster line, its sensitivity rows printed again.
- *"Called big"* is read off the forecast alone, unrounded: **B6** = 6" to under 12", **B12** = 12"+, companion
  **M** = 3" to under 6" (two of the three live days). Edges are formula-v1's bands. Pool A's forecast is N; B's and
  C's each row set's own most likely. No cell depends on R. Leads never pooled (lead 2 is two mornings).
- *Statistic.* Q = R ÷ forecast. **Primary: a cell's median Q.** Beside, as descriptions: mean Q; share with R at or
  over the forecast; median R minus forecast in inches; Q's 10th, 25th, 75th, 90th; share reaching the cell's bar (6",
  12", 6" for M). Median because a brief's most likely is one (§8 "Loss"); NBM's number may aim nearer the mean, and with
  a long upper tail a mean-right forecast has median Q under 1, so both print and the label reads the median.
- *Units and intervals.* A: §8's blocks (region and lead; runs of days with N 1"+ at a site of the region, read off the
  forecast); a site cell resamples its region's blocks. C: §7 batch 2's storm clusters. B: site report windows (PR 85).
  90%, 10,000 resamples, seed 20261221, nearest rank.
- *Labels, pool A B6 only, five verdict sites × two leads (ten cells).* Regions, all sites, B12, M, the beside sites and
  pools B and C are descriptions. A label needs 40 rows from 20 blocks (§8's bar); 20 to 39 rows or under 20 blocks
  print with none; under 20 rows, counts only. **Low:** the median Q's interval wholly above 1.10 (more than whole-inch
  rounding: half an inch at 6" is 8%). **High:** wholly below 0.90. **Level:** wholly inside 0.90 to 1.10. Else **not
  separable.** A low counts only with `ROADMAP.md` §3's season check on the median Q (10+ rows from 3+ blocks; three
  seasons count; none under 1.00 when three or four count). Ten cells at 90%: about a 40% chance (mine, 1 − 0.95^10,
  cells taken as independent) of one false low; the season check is the guard.
- *Site against target.* **Alta:** the archive's target is the live one (Alta's report is the Collins plot, `obs.json`).
  **Jackson:** pool A runs twice on the same rows, against the headline and against the Rendezvous Bowl record (§2); its
  clock matched once in three, so the Bowl line is a description. **Steamboat:** the archive holds the mid-mountain
  headline only; the summit exists live only. Pool B prints, on each live Steamboat and Jackson row, the compare stake on
  the same mornings (Steamboat mid; Raymer), per row (public). Whether the live code keeps compare stakes as scored truth
  is not checked; if not, the builder says so and the line is dropped.
- **Outcomes, named now.** Pool A decides 1 to 4; B and C add 5 and 6, which never build anything.
  1. *"No material under-call where tested":* no verdict cell is a low that passes the season check, and at least
     one cell rules a shortfall out (level or high: interval's top at or under 1.10). The conclusion names only those
     cells; every other cell reads "not decided". No number correction is built there; step 2 does not run. Raw NBM
     cannot settle why the live days missed: selection on the outcome and the upper tail stay hypotheses, and
     `IMPROVE.md`'s item gains the ruled-out cells only (its interim brief line keeps its own six-day condition). The
     upper-tail prints go to the odds decision (below). The published prior leans here at lead 1.
  2. *"A site-specific under-call":* one to four verdict cells low, season check passed. Step 2 runs on those only.
  3. *"Contradiction":* five or more lows, or a reproduction mismatch: the code is checked before anything else is read.
  4. *"Not decided":* anything else, including no cell labelled or none ruling a shortfall out. A description with
     counts and intervals; nothing concluded or built; the live card is next.
  5. *Our calls against NBM's:* separate calibration only (each pool's cells, no "ours lower"), since B, C and A are
     different forecast-picked samples. A comparison needs paired calls (same site, target window and issue morning);
     that test is the live card's system against NBM on 6"+ rows (batch 2's cut (c) did not fire). Leak caveat on C.
  6. *"A target gap":* Jackson's Bowl and headline lines, or Steamboat's live summit and mid, printed side by side, no
     label. To the site files at Jan 10; a correction against a stake waits for its history (Bowl: the clock; summit:
     none known).
- **Step 2, only under outcome 2. One candidate, S1.** For a flagged site and lead: N' = N × (1 + (s − 1) × min(1,
  (N − 3) ÷ 3)) for N of 3" to under 12", N unchanged outside; one s per flagged cell (one to four numbers), held in 1.0 to 2.0, fitted
  on that cell's M and B6 rows by absolute error on §8's grid. **Held-out check against raw NBM:** leave each counting
  season out in turn, redoing the flag and the fit inside the fold (step 1's label and season check on the training
  seasons only); a fold that does not flag the cell keeps raw NBM (N' = N) for its held-out season (mixed folds stay mixed), and the run prints how many folds flagged; T = mean over blocks of |R − N'| minus |R − N| on its B6 rows, 90% block-resampled interval.
  *No fold flagged:* C below, never B (T is then 0 by construction; nothing was tested). *Pass (A):* T's interval wholly below 0; no counting season's estimate above 0 (three or four count); on M rows T's
  interval not wholly above 0. *Fail (B):* T's interval holds 0 or lies above it: closed for that site and lead, and the
  evidence goes to the odds decision. *Not decided (C):* anything else, a description. Against the forecaster: batch 2's
  B6 rows at that site, printed with the leak caveat; no result needs it. **A pass** supports one proposal: a rule card
  in `playbook/model-trust.md`'s site section ("when NBM calls 6 to under 12" at <site>, lead <n>, start the most likely
  at s × NBM"; silent at 12"+, where §9 builds no correction),
  `[backtest: n, research/backtest.md]`, `working` at most, rechecked live (`ROADMAP.md` §3), method version bumped;
  never a silent change. A headline pass does not carry to the Bowl or the summit; the card names the stake.
- **Why S1 is not F2 again, and where it would be.** F2 put one curve per region on every row and was judged on all
  rows, where big calls are about one in ten (bound 2), so a site gap could be diluted twice. S1 runs only where step 1
  found a site gap that survives the season check, and is judged on that site's big calls alone. Without outcome 2 it
  has no cell, and fitting it anyway would be F2 with finer pooling: not run. At Alta it would sit near F2's Utah curve
  (6" to about 7.4", above); what is new there is a held-out test on Alta's big calls, which batch 2's pooled T1 never
  ran. Under outcomes 1, 3 and 4 the job ends at step 1, and a new correction needs a new idea.
- **Hand-off to the odds decision** (`DECISIONS.md` Dec 21; `research/backtest.md` "Likely band and odds, graded",
  proposal 2). That decision waits for the first scorecard reading and, if the live 6" line runs 10+ points short on
  30+ rows, asks whether the number, the spread or rounding is the cause. This section answers the number part for raw
  NBM (outcome 1: not the number, in the B6 cells it names only; outcome 2: the named sites) and hands over the upper-tail prints. It retunes no odds.
- **Private data and replay.** `diagnose` runs only where `private/` is staged and refuses without `--reviewed`
  (`--check` prints counts only). Published: counts, cell quantiles and shares, intervals; no row, date, residual or
  observed amount; under 20 rows, counts. Pool B is public already. No new replay and no session: pool C reads frozen
  rows, so the 10-packet leak pre-check (`DECISIONS.md`, Dec 20) is not triggered.
- **Limits known now.** Archive NBM is v4.x (v4.1 to v4.3 in the counting seasons); briefs read v5.x, and only live rows
  show whether a level or low carries over. Two of the three live days lie outside "called big". Jackson and Steamboat
  are headlines; the Bowl's clock is unconfirmed; no summit history is known (not checked beyond §8 and `obs.json`). A
  quarter of the record is estimated and left out (§8; bound 3). Alta and Targhee lead-2 rows are all offset
  (`coverage.txt`). Q is unsteady near 3"; reports are whole inches. Seasons and NBM versions split alike. **Power is
  unknown:** a verdict site's B6 cell holds about 40 lead-1 rows on average (mine: 335 over eight sites), at the label
  bar, so several are likely to print no label.
- **Rejected, for a reviewer to attack.** Any rate on rows picked by the report. F2 refitted with a loss that leans high
  (§8: the cost belongs in the odds). Fitting on replay forecaster rows (memory) or live rows (the unseen test; too
  few). A new replay batch (NBM is already in the archive on every day; the forecaster meets the same wall, batch 2
  proposal 3). A 12"+ correction (124 lead-1 rows in 75 blocks, eight sites pooled). A multiplier from the three live
  days. Mean Q as primary. A summit series made by scaling the headline. Leads 3+ (no row builder; a later amendment if
  outcome 2 fires). Labelling M (a moderate-call scale is the everyday number F1 and F2 already tested; M goes to the
  odds).
- **Tests before any result is read:** `--check` prints no quantile, mean, share or interval, only counts and the yes or
  no; the run refuses without `--reviewed`, both without `private/`; edges 2.99 none, 3.00 and 5.99 M, 6.00 and 11.99
  B6, 12.00 B12; changing R never moves a row's cell; cell counts on a fixture equal `range_table`'s band counts; a site
  cell resamples its region's blocks; one seed, byte-identical output; a season of 9 rows or 2 blocks does not count,
  and three counting seasons with one under 1.00 fail; 19 rows print counts only, 39 rows or 19 blocks no label; a live
  and a replay row on one site and morning stay in separate tables; ten unlabelled cells name outcome 4, not 1; no surprise-set row enters; no date pattern or
  private per-row value in the output; S1 (if built) is continuous at 3" and 6", keeps s in 1.0 to 2.0, never uses a
  left-out season (flag or fit), and gives an unflagged cell no s; four seasons of 10 B6 rows in 5 blocks each, all
  N 8" and R 10", flag the full cell but no fold, and read C, not B.
- **Order of work after this merges** (one builder and one reviewer at a time; full review for code, check output and
  reading):
  1. `sc-builder` (Opus): `diagnose` (`--check` and the run) as a subcommand of `pipeline/formula_fit.py`, reusing its
     rows and blocks and `band_score.py`'s live and replay readers; tests in `pipeline/test_formula_fit.py`; no new file
     (about 4 hours, 2 for review).
  2. Coordinator on Aybars's PC: `diagnose --check`, posted on the PR; ChatGPT reads it against the bounds (under an hour
     plus a review turn).
  3. Coordinator: `diagnose --reviewed`, aggregates to `replay-data` (folder named in step 1's PR) with a sha256
     manifest; `sc-analyst` (Fable): the reading in `research/backtest.md`, naming the outcome (about 2 hours).
  4. Only under outcome 2: `sc-builder` adds S1's fit and check to the same subcommand (about 3 hours, 1 for review);
     run on the PC; reading (about 1 hour). About 8 to 10 worker hours without step 2, 13 to 15 with.

## 10. Short range against NBM: HRRR, NBM and a fixed mix on the same hours (design fixed Dec 22 2026, before any pair was computed)
**Why (Aybars, Dec 22: "inside of 12 hours, our call could be better than the NBM, because we're leaning on the Utah RRFS,
or weighing that in some combination with the HRRR").** Most of his ski days are Colorado day trips decided the night
before. §6 scored HRRR against older HRRR runs and found no gain inside the last day; it never set HRRR's snowfall beside
NBM's on the same resort mornings. Both replay batches set our own call beside NBM at leads 1 and 2 ("no better than NBM").
**The question:** on the same report mornings and the same hours, is HRRR's snowfall number, or a plain average of HRRR's
and NBM's, closer to the resort's report than NBM's alone? **Gate:** it decides whether a Colorado number in a brief
issued the morning before leans on NBM, on HRRR or on their average, and it feeds the Jan 3 short-range review (`TODO.md`).
**It cannot answer the inside-12-hours question itself:** the runs we hold put NBM 6 to 18 h behind HRRR, so no
outcome below makes a night-before claim; it can only say whether a same-time pull is worth asking for.
**Written from** §6, §8, §9, the fetch headers, file listings and the "Short range" and "Night-before" sections of
`research/backtest.md`. **Not blind to** these published aggregates: HRRR's snowfall ran high on its bigger days at the
Colorado resorts and low at the Collins stake (§6 first run); NBM's lead-1 report ÷ forecast median was 0.87 at 6 to 12"
(formula-v1 F0); eve said less than every older HRRR run. They give no prior on which of the two is closer. No HRRR
snow value has been set beside an NBM snow value at a resort, and no stored value was opened for this section.

**No new pull.** Everything is on `research-data`: `hrrr/` (00z, 12z, 18z and eve leads, six seasons) and `blend/asnow/`
(NBM's deterministic snowfall, **06z run only**, 1 h periods to f036, eight sites). Truth is §6's: the private resort set
(staged, never committed; counts and aggregates only) and the Collins rows.

**Members (snow, inches; each model's own snowfall field).** A row exists only where both H and N exist.
- **H** = HRRR ASNOW at §6's rule cell [nearest cell], by §6's run-total differences.
- **N** = NBM ASNOW from the 06z run, the 1 h periods that tile the window's valid hours exactly, summed, at the site's
  one grid point. A missing hour gives no row (counted by reason); 6 h periods are never used.
- **X** = (H + N) ÷ 2. The weight is fixed now and never fitted; no other mix is tried. X is the midpoint, so on any row
  where H is closer than N, X is closer than N too: the two pairs against N are not independent chances.
- **Where each is read (PR 113 review).** H is read at the resort (`research/hrrr_points.json`), N at the site's point
  in `pipeline/flow.json`; `grid_km` is the distance to that point, not to the resort. The two requested points are the
  same at Steamboat, Jackson, Targhee and Collins, and apart at Snowmass (1.9 km), **Arapahoe Basin (6.4 km: N is at the
  Eisenhower Tunnel's east portal), Copper (7.3 km: Vail Pass)** and Winter Park (8.4 km: Berthoud Pass) (the reviewer's
  distances; the scorer prints its own). At those N is handicapped by place as well as age: see "Labels".

**Windows (d = the UTC date of the morning before report morning M; E = the report's end, 12Z on M in standard time, 11Z
in daylight time and at Collins all year).** Windows are never pooled.
| Window | Valid hours | H | N (06z run of d) | In hand | Mornings scored |
|---|---|---|---|---|---|
| **W1, morning before** | 12Z d to E: the whole report (24 h; 23 h where E is 11Z, labelled) | first24: 12z of d, f00 on | the 1 h periods ending f07 to f30 (f29) | about 22 to 24 h before the report; N is 6 h older | all |
| **W2, eve** | 18Z d to E (18 h; 17 h) | eve: 18z of d, f00 on | periods ending f13 to f30 (f29) | H at about 1 pm MT the day before; **N is 12 h older** | §6's quiet mornings, unchanged; all mornings as a description |
| **W3, overnight** | 00Z d+1 to E (12 h; 11 h) | 00z of d+1, f00 to f12 or f11 (stored) | periods ending f19 to f30 (f29) | H at about 7 pm MT the night before; **N is 18 h older** | quiet days only; a description, never a reading |

A *quiet day* (W3) is a §6 quiet morning on which the 00z run of d also forecasts under 0.5" of snow from 18Z d to 00Z d+1
(its f18 to f24, both stored): chosen from forecasts, never from what fell. Posting times are nominal (run start plus
about 1 h 45 min for HRRR, 1 h 10 min for NBM; not logged in the archive).
**What the held runs can and cannot say, stated before any result.** The night-before decision is made at about 6 to 9
pm MT. Both models run hourly; the newest HRRR *we store* then is the 00z run (W3), and NOAA's archive has same-time NBM
runs (00z, 12z, 18z, each with 1 h snowfall) that **our pull does not hold**: N is the 06z run, older than H in every
window (6, 12 and 18 h). So the test is one-sided. If the older N is as close as H or closer, HRRR is not shown to add
to NBM the morning before. If H or X is closer, in any window, the model cannot be separated from 6 to 18 h of newer
information (PR 48 found no winner between HRRR runs 6 h apart, on quiet mornings only and not as a test of equality),
and the answer is a same-time NBM pull (below). W1 has the smallest gap and covers the whole report, so it holds
the primary cells; it is a morning-before forecast, not a night-before one. H is read from a run's first hours (f00 on)
in every window and N from f06 or later: if HRRR builds snowfall slowly at the start, H alone is lowered (PR 48's
first-hours limit, unchecked). NBM takes HRRR as an input: its winter weights give HRRR and the experimental HRRR about
a fifth of the blend at leads 1 to 16 h in v4.1 and v4.2 (NWS, Manikin, Feb 15 2024 seminar; v4.3 not checked), so N
already holds HRRR, X adds more of it, and "HRRR adds nothing" would not mean HRRR is poor.

**Series.** Readings: the Collins stake, Jackson Hole (headline), Steamboat (the archive's mid-mountain headline),
Arapahoe Basin, Copper and the Colorado pool of the last three (stated 5 am clock; §6). Descriptions: Grand Targhee,
Snowmass, Winter Park (assumed clock or a 7 am one). Snowbird and Highlands have no NBM point and are out.
**Seasons.** Readings use 2022-23 to 2025-26 (after NBM's July 2022 patch, as §8 and §9; v4.1 from Jan 17 2023); 2020-21 and 2021-22 print beside as a
description. **Cuts,** by forecast only: all days; either of H or N says 3"+; either says 6"+ (a Colorado day worth the
drive, `DECISIONS.md` Dec 17). All days is a description (most rows there are fractions of an inch against a reported zero or one).

**Statistics.** §6's paired comparison unchanged ("closer", storm blocks drawn once per window on its all-days table from
H and N, one vote a block, exact two-sided binomial on non-tied blocks), for three pairs: **H against N, X against N**,
and X against H (a description). Beside every cell: site-days closer, each member's mean forecast, mean error and median
absolute error, and the mean report.
- **Primary, named now:** W1, either says 3"+, Colorado pool: H against N and X against N (two cells on the same rows;
  if H passes, X is expected to).
- **Other reading cells:** W1 and W2-quiet × six series × 3"+ and 6"+ × the two pairs: 48 cells with the primary. Step 0
  lists the cells that cannot reach 20 non-tied blocks on their total blocks; the page prints cells tried with and
  without them, beside cells passed. At 5% about two of 48 would pass by chance (mine; cells share storms and the two
  pairs move together, so not independent); the season check is the guard.
- **Pass rule (`ROADMAP.md` §3).** The four seasons together meet the block test (20+ site-days, 20+ non-tied blocks, P
  under 0.05; a pool also 20 distinct dates), at the rule cell and the nearest cell; at least three seasons count (10+
  site-days from 3+ blocks) and none of them votes the other way. Anything less is a description.
- **Power, stated before the run (the reviewer's simulation, independent blocks).** The nearest published cell (Colorado
  pool, 3"+, day 1 against day 2) had 92 non-tied blocks in six seasons, so about 60 in four; a pass then needs 39 to
  21. If one side truly wins 60% of blocks the full rule passes about one time in five; at 65%, about half; at 70%,
  three in four. "Not shown" is the likely result even for a real, modest edge, and is never read as "equal".
- **Labels on a pass (each printed with the cell; fixed now).** *Bias:* the winner has the smaller mean forecast and the
  mean report is below both members' means ("says less"), or the winner has the larger mean and the mean report is
  above both ("says more"; likely where snow fell in a window's uncovered hours). *Place:* the pass is for H or X in a
  cell holding Arapahoe Basin, Copper or their pool, and Steamboat alone (shared point) does not have more non-tied
  blocks on the same side in that window and cut at both cells. *Age:* every pass for H or X (N is the older run). A labelled pass
  supports "this number sat nearer on these days", not "this model knows more". Beside every cell, bias-free and a
  description: each member's Spearman rank correlation with the report on the cell's rows.
- **Given the forecast (W1 only; a description under 20 rows or where 2025-26 is thin):** for each of H, N and X on the
  same rows, §6's binned cell (under 1", 1 to 3", 3 to 6", 6 to 12", 12"+) and, of rows it said 6"+, the share reported
  6"+ and under 3"; of rows reported 6"+, the share it said under 3" (picked by what fell: secondary).
- **Limits carried from PR 48.** W2 and W3 leave out storms forecast to be under way before their start (about two-thirds
  of 6"+ mornings in W2, more in W3); eve says less than older HRRR runs; H is one model cell up to 3.9 km from the point,
  N another grid point; at Steamboat both are read near the summit while the archive's report is the mid-mountain
  headline (about 9,080 ft); the resort set is private and a quarter of it estimated and left out; Jackson and Steamboat are
  headline numbers, not the stakes the live card scores. Our own call is not tested here (the replays did that).

**Step 0, shape (counts only, reviewed before any closeness is computed).** Per window, series, season and cut: rows and
blocks (no closeness and no tie count); gaps by reason (no H, no N hour, no report, estimated, clock change). Bounds: a W1
cell holds no more rows than §6's first24 table for that series and season; W2-quiet no more than §6's quiet pairs
(six seasons: Collins 693, Jackson 595, Colorado pool 1,993); N's gap rate under 15% of H's rows per season (the reviewer found
one day without 1 h periods, 2021-01-22, outside the reading seasons). It also prints the distance between H's and N's
requested points per series and the cells that cannot reach 20 non-tied blocks. Outside a bound: explained on the PR before step 1.

**Outcomes, named now: an ordered list on the two primary cells, first match wins.** Outcomes 1 to 4 and 6 are about a
forecast made the morning before; none edits a brief or card; each is a proposal for Aybars. Labels never change which
outcome fires: they print beside it and go into any wording it proposes. The page also prints what a first match hides:
under 2, whether N passed against H; under 1 or 4, whether H or X passed in W2-quiet. "Favours" below means more non-tied
block votes at both cells (a sign, not a test).
1. *"NBM closer":* N passes against H **and** against X. Proposal: a morning-before amount leans on NBM, and the
   brief's short-range wording says the older NBM run was closer than HRRR and the mix; HRRR and RRFS stay for timing
   (`pipeline/SCAN.md`). N is read at its `flow.json` point, up to 7 km from two of the resorts: the
   wording quotes NBM at that point, and a different place may be part of why it sat nearer. No pull.
2. *"The mix closer than NBM":* X passes against N, and outcome 3's condition does not hold (3 is checked first). Proposal: a scored shadow line for the mix on the live card (as Jackson's, `DECISIONS.md` Dec 21), not
   a rule, and the same-time pull below put to Aybars.
3. *"HRRR closer than NBM":* H passes against N, and either X does not pass or X against H favours H. Proposal: a shadow line for HRRR's
   number and the same-time pull. A `model-trust.md` line is proposed only after a same-time, same-place comparison:
   every pass for H or X carries the age label, and at this pool the place label unless Steamboat agrees.
4. *"NBM closer than one of them":* N passes against H or against X, and 1 to 3 do not hold. Proposal: no change to
   current practice; the page says which.
5. *"Shown only in the eve window":* no primary cell passes, and H or X passes against N in W2-quiet, either cut,
   **Colorado pool** (an 18z run, in hand about 1 pm MT; other mornings than W1's, so not "W1 showed no gain"). Not
   separable from 12 h of newer information, and the place label applies. Proposal: the same-time pull.
6. *"Not shown":* none of the above. No change to current practice; the page gives the power line above and the
   site-day shares, and does not say the three are equal.

**The same-time pull (outcomes 2, 3 and 5 only; never dispatched without Aybars's yes).** Forecast only: NBM's 1 h
snowfall from the 12z, 18z and 00z runs, the hours of W1, W2 and W3, read **at the resort points HRRR uses**, the same
seasons; sized first with the fetch's index-only count. One pull removes both the age and the place handicap. W3 never
decides an outcome; it is printed so that pull can be weighed.
Built in PR 122 and dispatched Dec 22 2026: `pipeline/blend_archive_fetch.py --product asnow1h`, points `research/nbm_points.json`; its `size` command sizes a pull (definition: the script's header).

**The same-time rerun (design fixed Dec 22 2026, after the first reading and before any same-time value was set beside
a report).** For this rerun only, this block replaces §10's statements that W3 is never a reading and never decides an
outcome, and that the pull is not held; the first reading keeps them. Outcomes 2 and 3 are numbered the other way round
from the first list, so cite them by name. Aybars chose the pull on Dec 22 (four seasons, 2022-23 to 2025-26; `DECISIONS.md`); it is being written to
`research-data` `blend/asnow1h/{00z,12z,18z}/`. Nothing is scored until every run-day Nov 1 to Apr 30 of the four seasons is
stored in all three cycles or named with its reason. A failed run is not in `-missing.csv`, so step 0 counts stored
run-days against the calendar (2023-01-10 18z failed and needs a rerun). **Not blind to** the first reading (`research/backtest.md`, "Short range against NBM":
outcome 5; X passed against the older N in eight cells, H in none; all three ran high on the bigger Colorado days; W3's description leaned
toward X at the cell now named (Colorado pool 3"+, X/N 28/12 [30/10]), and at Collins 3"+ (29/5); X was nearer than N at Collins,
Jackson and Steamboat and in the eve pool; HRRR was the less biased at Steamboat and Jackson; X's rank correlation was
above N's in every W1 and W2-quiet table). So this is a second look on the same storms with the two handicaps removed,
not a fresh test. Every pass carries one of two evidence labels (beside the bias label where it applies), printed with the cell and used in any wording the outcome
proposes: **"survives a same-time, same-place NBM"** if that cell and pair passed in the first reading; otherwise
**"shown on a second look at the same storms"**. Neither is an independent confirmation; the live card is the unseen
test. Of the pull, only its request counts, byte counts and missing lists (empty, which does not show a season is
complete) were seen when this was written.
- **What changes.** N becomes **N′**: NBM's 1 h snowfall from the run that starts when H's does, read at the resort
  point H uses (`research/nbm_points.json`), the periods that tile the window exactly. W1: the 12z run of d, periods
  ending f01 to f24 (f23 where E is 11Z). W2: the 18z run of d, f01 to f18 (f17). W3: the 00z run of d+1, f01 to f12
  (f11). **X′** = (H + N′) ÷ 2. H, truth, series, seasons, cuts, quiet rules, statistics and the pass rule are §10's,
  unchanged. A row needs H and N′; a missing hour gives no row.
- **What "same time" means.** Same run hour. NBM posts about half an hour before HRRR (nominal, above), and an NBM run
  is normally built from model runs older than its own hour (source not checked), so the HRRR inside N′ is older than H. That is how the two reach a
  forecaster at the same clock time, so it is the fair comparison for a decision, and it is not a test of the models'
  physics. The age label is dropped; the place label is dropped (same requested point; each still reads its own grid:
  step 0 prints the distance between H's cell and N′'s grid point per series; H's rule cell is chosen to match the stake's
  height and N′'s point is not, so the nearest cell is the like-for-like one). The bias label stays.
- **Windows.** W1 and W2-quiet are reading windows as before. **W3 becomes a reading window** (quiet days, §10's rule):
  with N′ it is the only night-before comparison we can make, which is the question asked. It was a description in the
  first reading because N was 18 h older; its first-reading tables were seen, and they leaned toward X (above): a W3 pass is
  "shown on a second look", not an independent confirmation. It still leaves out storms under way before 00Z.
- **Cells.** Three windows × six series × 3"+ and 6"+ × H against N′ and X′ against N′: 72 reading cells (about four
  would pass by chance at 5%, not independent). On the first reading's rows only about two of the 24 W3 cells can pass
  (the pool at 3"+; the others lack rows, blocks or three counting seasons): the page prints passes against cells that
  could pass. **Primary, unchanged:** W1, either says 3"+, Colorado pool, both pairs.
  **Night-before cell, named now:** W3, either says 3"+, Colorado pool, both pairs. "Either says" now uses H and N′, so
  a cut's rows are not the first reading's rows; the page prints both row counts.
- **Descriptions beside.** (a) N′ against N (the 06z run at its old point) on rows holding both, each window: what a
  fresher, better-placed NBM is worth by itself; medians, mean errors and vote counts only, no P and no "pass". (b) For each of the eight cells that passed in the first reading, the
  same cell now, with both row counts (the rows differ, so a cell can change because its days did). (c) The given-the-forecast table for H, N′ and X′, all three windows. (d) Winter Park, Snowmass and
  Targhee as before; Snowbird and Aspen Highlands where §6 holds truth for them (they have an N′ point now).
- **Step 0, shape (counts only, checked before any closeness).** Rows and blocks per cell; gaps by reason; N′'s gap rate
  under 5% of H's rows per season and window; no all-days table holds more rows than H alone gives; stored run-days against the calendar, per
  season and cycle; cells that cannot reach 20 non-tied blocks or three counting seasons. Outside a bound: explained on the PR before step 1.
- **Outcomes, ordered on the primary cells, first match wins; each a proposal for Aybars, none edits a brief or card.**
  1. *"NBM closer":* N′ passes against H and against X′. A morning-before Colorado amount leans on NBM; no shadow line
     for the average for the morning before; HRRR stays for timing.
  2. *"HRRR closer":* H passes against N′, and X′ does not pass or X′ against H favours H. Proposal: a scored shadow
     line for HRRR's number on the live card.
  3. *"The average closer":* X′ passes against N′ and 2 does not hold. Proposal: a scored shadow line for the average
     on the live card (as Jackson's, `DECISIONS.md` Dec 21), not a rule.
  4. *"NBM closer than one of them":* N′ passes against H or X′ only. No change; the page says which.
  5. *"Shown the night before or at eve only":* no primary cell passes, and H or X′ passes against N′ in the W3 or the
     W2-quiet Colorado pool, either cut. Proposal: a scored shadow line for the member that passed (both pairs: X′, unless X′
     against H favours H), scored only on forecasts issued from the run hour of the window that passed (18z for W2, 00z
     for W3), with the storms-under-way limit stated. If both windows pass, each window's member is chosen and scored
     separately on its own run hour.
  6. *"Not shown":* none of the above. For the **Colorado pool**, no gain over an NBM of the same hour and place is
     shown, and no Colorado shadow line is proposed. The site cells that passed or stopped passing are listed beside it
     (description b) and are not covered by this outcome. The power line above is printed and the three are not called
     equal.
  Under every outcome the page says whether the night-before cell passed, for whom, and with which label, and what a
  first match hides: under "NBM closer" or "NBM closer than one of them", whether H or X′ passed in W2-quiet or W3; under
  "the average closer", whether N′ passed against H.
- **Built in** `pipeline/hrrr_score.py` (`score --nbm-same`, its own section of `paired.md`; the first reading's section
  is not rewritten), tests first: a January W1 row sums N′'s 24 periods ending f01 to f24 of the 12z run and an April
  one 23, and a January Collins row 23; Snowmass's N′ is read at `R-SNOWMASS-PLUME` (H's point), not `R-SNOWMASS`; a row
  whose cycle or valid end does not match the window is refused; a run-day absent from both the data and the missing
  list is reported; W2 reads the 18z run and W3 the 00z run of d+1; N′ is read at the resort point, never the `flow.json` one; a
  missing hour drops the row; no age or place label can print; seasons before 2022-23 are in no table; W3 cells count
  among the 72; the outcome list returns one outcome for every combination of passes.
  **Done when:** `research/backtest.md` has "Short range against NBM, same time" with counts and one of the six outcomes.

**Storm nights: the night before with snow already falling (design fixed Dec 22 2026, before any value of this kind was
set beside a report).** Aybars, Dec 22, on the rerun's quiet-days-only night-before cell: "Wouldn't we also want to test
with snow falling at 5pm? Why wouldn't we?" The rerun left those nights out because the truth is one 24 h report while a
00z run (it starts at 5 pm MST and is in hand at about 7 pm) covers its last 12 h: the snow that fell by day is in the report and in neither forecast. This block
adds that daytime snow to both members alike, so only the overnight number differs. No new pull: every value is held.
**Not blind to** the first reading and the rerun (`research/backtest.md`): the same mornings, scored from the 12z runs,
leaned to the average in the Colorado pool (38/24 [44/19], no pass) through Steamboat, not at Arapahoe Basin or Copper;
W2 on all mornings was printed as a description; the same two overnight runs on the other mornings (the rerun's W3,
quiet days, Colorado pool 3"+) read HRRR / NBM 15/23 [17/22] and average / NBM 18/20 [22/16]. So a pass here is "shown on a second look at the same storms".
- **Night.** O_H and O_N = the rerun's W3 members, unchanged: HRRR's and N′'s snowfall 00Z d+1 to E, both from the 00z run
  of d+1.
- **Day.** D = one estimate of the snow from 12Z d to 00Z d+1, the mean of two built only from runs in hand by 5 pm MST:
  D_H = HRRR's 12z run of d, f00 to f06, plus its 00z run of d, f18 to f24 (the scorer's "first24 morning" and "short
  evening" spans; HRRR's 18z run is not stored at f06), at the cell being scored; D_N = NBM's 12z run of d, f01 to f06,
  plus its 18z run of d, f01 to f06, read at N′'s resort point (`research/nbm_points.json`). A missing piece gives no row. Where E is 11Z the report's first hour (11Z to 12Z d)
  is in no member, as in W1; labelled.
- **Members.** H* = D + O_H; N* = D + O_N; X* = D + (O_H + O_N) ÷ 2. All three hold the same D, so a pair is decided by
  which overnight number is nearer to (report − D).
- **What an error in D does, stated before any result.** Random error in D pushes votes toward a coin flip: a true
  edge is harder to show. Rows won narrowly move most, so the count can tip toward the member with the wide wins; a pass
  decided by a few votes is read with that in mind. A **bias** in D does tilt the test: if D is too low, the member with more
  overnight snow is favoured; if too high, the one with less. **Expected
  direction, stated now:** the published W1 tables show both models high on the bigger Colorado days, and storm nights are
  chosen on HRRR's own daytime totals, so D is more likely high than low. NBM is the wetter overnight member in the pool
  (forecast only, the reviewer's count: HRRR is the higher on about a third of the primary cut's rows), so a high D favours
  H* and X*. A pass for either with the "says less" label is read as possibly D's bias; a pass for N* is against that lean.
  D itself holds HRRR and NBM in equal parts so that it leans
  to neither model's habit; it is not an observation. Guard: every pair is also run with D_H alone and with D_N alone,
  and a pass must keep the same winner (more non-tied block votes at both cells) under both. A single-family D handicaps its own model (the reviewer's
  simulation), so the guard asks the winner to win with the D that hurts it; it does not cover a bias the two estimates
  share. For that the same pairs print with 0.75 × D and 1.25 × D (a description, never a pass). From step 1 the page also
  prints the share of rows with report − D below zero (each a vote for the drier member) and how many rows and blocks
  change their vote between D_H and D_N. The page prints the mean of
  (report − D) beside each member's mean overnight snow, and the bias label is read on those means: the winner has the
  smaller overnight mean and the mean of (report − D) is below both ("says less"), or the larger and above both ("says
  more").
- **Which mornings.** *Storm nights* = mornings where the rerun's quiet-day flag is known and false (any one of HRRR's
  three totals the flag tests is 0.5" or more: the 00z run of d from the report's start to 18Z, the 12z run of d f00 to f06,
  the 00z run of d f18 to f24; each tested alone, HRRR only, never summed): the mornings its W3 left out for forecast snow.
  Mornings whose flag is unknown stay out of both. Decided from forecasts, at the rule's cell, used at
  both cells. Beside, as descriptions: *afternoon snow* (of all nights with a D, those
  whose 18Z to 00Z part of D, 11 am to 5 pm MST, is 0.5" or more: a six-hour total, not snow at 5 pm itself), and *all nights*
  (storm nights and quiet days together, each with its D).
- **Cuts,** on the overnight number, the one being decided on: either O_H or O_N says 3"+; either says 6"+; all storm
  nights as a description. A night with under 3" overnight but 3"+ in all is outside the cut: the
  overnight number is what is decided. Blocks are drawn once on the all-storm-nights table from the report and the totals
  H* and N*, as before; a quiet day ends a run.
- **Series, seasons, statistics, pass rule:** §10's and the rerun's, unchanged, plus the D guard above. **Reading cells:**
  six series × two cuts × two pairs (H* and X* against N*) = 24 (about one would pass by chance at 5%, not independent).
  **Primary:** Colorado pool, either says 3"+ overnight, both pairs. X* against H* is a sign, not a test.
- **Step 0, shape (counts and forecasts only; checked before any closeness).** Rows and blocks per cell; storm nights plus
  quiet days plus unknown mornings add up to the rerun's W3 candidates; gaps by reason, under 5% of O_H's rows per
  season; cells that cannot pass; and, forecast against forecast only, how far D_H and D_N sit apart (mean and median
  absolute difference, per series) next to how far O_H and O_N sit apart. If the mean or the median of |D_H − D_N| is
  larger than the same statistic of |O_H − O_N| in a cell, at either grid cell, the page says beside that cell's result that
  the daytime uncertainty is larger than the difference tested (a fair check that flatters: the two D's share errors). No
  number built from a report prints. Outside a bound: explained on the PR before step 1.
- **Outcomes, on the primary cells, first match wins; each a proposal for Aybars, none edits a brief or card.**
  1. *"NBM closer":* N* passes against H* and against X*. A Colorado number decided the night
     before from the 00z runs (in hand at about 7 pm MST, 8 pm MDT; §10's nominal times) on a storm night leans on NBM.
  2. *"HRRR closer":* H* passes against N*, and X* does not pass against N* or X* against H* favours H*. Proposal: a scored shadow
     line for daytime snow so far plus HRRR's overnight number, storm nights only.
  3. *"The average closer":* X* passes against N* and 2 does not hold. Proposal: the same line for the average.
  4. *"NBM closer than one of them":* N* passes against one of H* and X* only. No change; the page says which.
  5. *"Not shown":* none of the above. For the Colorado pool on storm nights, no gain over the same hour's NBM is shown;
     this does not say the three are equal. Site passes are listed beside it and not covered.
     §10's power line prints beside it: the primary cell holds at most 135 site-mornings on 91 dates before a report is
     asked for (the reviewer's count, nearest cell), so a modest edge is unlikely to show.
  The page also prints what a first match hides: under "the average closer", whether N* passed against H*; a pass refused
  by the D guard counts as no pass and is listed.
- **A check on D at Alta, a description (added Dec 22 2026, before any storm-night result was read; suggested by the thread
  that read the source).** The Collins board is also measured at 4 pm and 4 am MST (rows of 12 h, "12 hr Snow (in.)", Oct 1999
  to Apr 2024; University of Utah, hive.utah.edu/records/280qy-4ee96 and 6hdjr-stw17, CC BY-NC, cite it). A row's time is
  the **start** of its 12 h (the source's readme; in the two seasons used, 2022-23 and 2023-24, on every day compared the daily row S is the 04 row of S plus the 16 row of S), so
  the 16 row of S is the overnight snow itself, no D needed (corrected Dec 22, before any forecast was set beside it). It meets our 00z pair in 2022-23 and 2023-24 only: under the
  three-season rule, so never a reading. On those storm nights at Collins, 3"+ and 6"+ overnight cuts: O_H, O_N and their
  average against the 4 am board (each plus NBM's 18z f06 hour, 23Z to 00Z, which the board holds and no 00z run does),
  beside the same rows scored with D against the 24 h report. The page says whether D changes which member holds more block
  votes. Built after the main run; its result changes no outcome.
- **What it cannot say.** On the real evening he would have the resort's own report of the day so far, which is
  better than D; none is in the archive. So this tests the overnight number, not the total a skier would work out that
  evening. Limits of the rerun carry over (same storms, NBM v4.x, private headline reports, low power).
- **Built in** `pipeline/hrrr_score.py` (`nbm-storm-shape`; `score --nbm-storm`, its own section of `paired.md`; earlier
  sections unchanged byte for byte), tests first: D's four pieces read the right run, hours and point, in standard and
  daylight time and at Collins; the same D enters all three members; a missing piece drops the row; a morning is in
  exactly one of storm nights, quiet days and unknown; the cut reads the overnight number, not the total; a pass that flips
  under D_H or D_N is refused and says so; the bias label reads report − D; shape prints nothing built from a report;
  cells under five rows print a count only; one outcome for every combination of passes.
  **Done when:** `research/backtest.md` has "Short range against NBM, storm nights" with counts and one of the five outcomes.

**Measured nights at Alta: every night, not only storm nights (rules fixed Dec 22 2026, before the added nights were set beside the board;
corrected the same day after review, PR 133).** Aybars, Dec 22: "let's start with 2 winters. I'm okay making an exception to the rule ...
because the quality of the data is so much better at alta." The Collins board measures 4 pm to 4 am MST snow directly, so no daytime
estimate is needed. **The question:** for the night ahead at Alta, is HRRR, or its plain average with NBM, closer to the measured snow
than NBM; and does either run low or high?
- **Already seen.** "A check on D at Alta" above scored 116 storm nights of these two winters against this board: at 3"+, HRRR / NBM 14/13
  storms [nearest cell 13/12], average / NBM 14/11 [13/12], mean error HRRR -2.2" [-2.6"], NBM -0.4" [-0.3"]. So HRRR's low lean is already
  seen. The other nights have not been set beside the 4 am board, but they are not unseen: `paired.md`, "All nights", scored both winters'
  storm and quiet nights (Nov 15 to Apr 15), with D, against the daily report that holds this board's night (HRRR / NBM at 3"+: 6/7 and
  7/7 block votes). This is a second look. The storm nights and the other nights also get a line each, as a sign.
- **Rows, members, cells:** that check's way 1 (its members, cuts and cells, not its list of nights; `pipeline/storm_alta_check.py`): the
  board's 16 row of S; O_H, O_N and their average, each plus NBM's 18z f06 hour; the rule's cell and the nearest cell. Every night from
  Nov 1 to Apr 30 of 2022-23 and 2023-24 that holds the board's 16 row, O_H, O_N and NBM's 18z f06 hour; D, the 24 h report and the
  quiet-day flag are not needed. The storm-night line is the existing page's nights (Nov 15 to Apr 15), unchanged.
- **Cuts and blocks.** Either says 3"+ overnight (**primary**), either says 6"+, every night (both descriptions). Cuts read O_H and O_N without the
  23Z hour, as the existing check does; "that member itself says 3"+" reads its own overnight number without the hour (X: the average of
  the two). Blocks: §6's rule, drawn once per cell on all nights; a night is wet if the board's 16 row, H or N (each with the hour) is 1"+.
- **Closer.** §10's pass rule with one exception, for this board and these two winters only: **both** winters count (10+ nights from 3+
  blocks) and neither votes the other way, in place of three. Still 20+ nights, 20+ non-tied blocks, P under 0.05, at both cells. Pairs:
  H / N and X / N; X / H is a sign.
- **Low or high.** For each of H, N and X at the 3"+ cut: the mean of (forecast - board) with a 95% percentile interval of the pooled mean
  error, resampling the blocks that hold a cut night (10,000 draws, fixed seed), drawn separately at each cell. A lean needs the interval to
  leave out 0 at both cells and both winters to have that sign at both cells. The nights are picked by the forecasts, which moves these means, so also: "runs
  low" needs the mean error on nights **that member itself** says 3"+ to be below 0 at both cells; "runs high" needs the mean error on
  nights the **other** member says 3"+ to be above 0 at both cells, and X is called high only if H and N both are.
- **What two winters can show, said now.** 67 nights at 3"+ (66 at the nearest cell) in about 39 blocks before ties, counted from forecasts
  alone; the board's wet nights will move the block count a little. With about 36 non-tied blocks, a member that truly wins 60% of storms
  passes about 1 time in 6; 65%, 1 in 3; 70%, 3 in 5; the both-cells and both-winters conditions lower these. So "no pass" means too few
  storms to tell, never "equal". A pass or a lean here is "seen in two winters at Alta", never a rule, and says nothing about another
  resort. Two pairs give two chances at outcomes 1 and 2, and three members three chances at a lean; nothing is corrected for it. The two
  cells are nearly the same data, not a second test.
- **Outcomes, first match wins; each a proposal for Aybars, none edits a brief or card.**
  1. *"Nearer than NBM":* H passes against N, or X does. If both do, X, unless H holds more X / H votes at both cells. That member joins
     the proposed Alta shadow line.
  2. *"NBM nearer":* N passes against H, or against X. Alta's night number leans on NBM; the page says which it beat.
  3. *"No winner, but a lean":* no pass and at least one member runs low or high. The proposed Alta shadow line prints that lean beside the
     member's number.
  4. *"Neither".* No change.
  Leans are printed under every outcome, so is what more winters would add, and the page prints what a first match hides.
- **If two winters are too few** (no pass): add 2024-25, then 2025-26, once the board's numbers are in hand (the university or Alta may have
  them), read under §10's three-season rule at both cells, with the two-winter result kept beside. Not blind: both winters are already
  scored with D against the 24 h report and lean to HRRR over NBM (every night 22/6 and 19/10 block votes), so a pass that appears only
  after adding them is printed as a second look. 2020-21 and 2021-22 would need a new NBM pull, of an NBM from before its July 2022
  patch, which §10 leaves out of readings.
- **Built in** `pipeline/storm_alta_check.py` (`--all-nights`, its own page `hrrr-score/alta-nights.md`; the existing page unchanged byte for
  byte), tests first on made-up boards: the 16 row and not the 04 row is read; storm-night rows equal the existing page's; a night missing
  any piece drops from every member; the two-winter rule applies nowhere else; the interval resamples blocks; a planted low lean is found and
  a planted zero is not called; one outcome for every combination.
  **Done when:** `research/backtest.md` has "Measured nights at Alta" with counts and one of the four outcomes.

**RRFS.** No winter of RRFS exists to backtest: the Jan 8 to Feb 8 2024 retrospective is read (§6: 32 days, no winner
established), NOAA's operational archive starts Aug 12 2026 and our save Oct 1 2026. The test is live, and today it is
thin: the scorecard scores `rrfs-model` and `hrrr-model` on 7 to 8 report mornings a site, but its same-day snow pair
set pools co-located sites only, which on Dec 22 is **Alta alone (7 rows)**; Copper, Arapahoe Basin, Steamboat and
Jackson print "not co-located", and it holds no NBM snow (the lane keeps NBM's snow as 24 h to 6 am MT, not the report
clock: `pipeline/score_forecasts.py`, "Same-day pairing"). The live test, its mixes and its reading
rule are §11, on its own page; the scorecard's pair set stays as it is.

**Built in** `pipeline/hrrr_score.py` (a `nbm` section of `paired.md` and `coverage.md`), tests first: a January resort
morning sums N's 24 periods ending f07 to f30 and an April one the 23 ending f07 to f29, never the period ending f06; a missing NBM hour drops the row from all three members; X is
the mean at each cell; a 6 h period is never read; W3 uses the 00z run of d+1 and is in no reading; seasons before
2022-23 are in no reading; a pass with the says-less or says-more pattern carries the bias label; a Copper pass for H carries the place label
when Steamboat does not agree; the outcome list returns one outcome for every combination of passes on the two primary
cells and the W2-quiet Colorado pool.
**Done when:** `research/backtest.md` has "Short range against NBM" with counts and one of the six outcomes, or says why not.

## 11. Does the Utah RRFS help? Live, beside NBM and HRRR (rules fixed Dec 22 2026, before any comparison was computed)
**Why (Aybars, Dec 22: "scoring the RRFS ensemble from Utah is a high priority to see if it helps our forecast").** §10 found
no RRFS winter to backtest, so the test is live. **The question:** on the same report mornings, is the Utah chart's snow
number, alone or averaged with NBM, closer to the resort's report than NBM alone? **Gate:** it decides whether a brief's
number for the next morning leans on the Utah chart. It will hold counts only at the Jan 3 short-range review.
**Not blind to:** the scorecard's row list (single RRFS and HRRR rows of Dec 19 to 21, one with a large miss at Jackson),
§10's result for HRRR and NBM, and how often RRFS said 3"+ since Oct 1 (used below for timing). No Utah chart value has
been set beside an NBM snow value or a report for this section.

**Members (inches of snow over the report's own 24 h; the same model run hour for all).**
- **U** = the Utah chart's mean line (`rrfs_save.py` part B, `mean`, `snow_utah`), `verified` charts only, at the chart's
  point. Utah applies its own snow ratio to the six RRFS members.
- **N** = NBM's 1 h ASNOW summed over exactly the window's hours. **H** = HRRR ASNOW, by run-total difference.
- **R** = the mean of NOAA's own RRFS snowfall for the same six members (part A), a description: U against R shows what
  Utah's ratio adds.
- **Mixes, plain averages, never fitted:** UN = (U + N) / 2, HN = (H + N) / 2, UHN = (U + H + N) / 3. No other mix is tried.

**Windows and runs.** The report's clock (`obs.json` `report_mt`) on the morning before (S) to the same clock on the report
morning (E); a clock-change morning is 23 or 25 h and is scored on its own hours. Run, for every member: the newest of
00/06/12/18z at or before S. That is 12z for a 05:00 MST report (06z in daylight time) and 06z at Alta all year, the run
the existing RRFS rows use. The Utah chart posts about 5 h after the run, about 10 am MST the morning before (4 am at Alta).
**So this is a morning-before forecast, not a night-before one:** no single later run covers a 24 h report. At the
05:00 sites in standard time it is also later than the morning brief usually has: the 12z chart lands as the scan runs, 5 h
into the 24 h, so there a pass speaks for the afternoon look. The same table from the 06z run (f07 to f30), the one the morning
brief does have, is printed as a description, on the
main table's site-mornings where the 06z U, N and H also exist. A missing run or hour gives no row, never an older run.

**Sites.** Alta (Collins), Jackson (Rendezvous Bowl), Steamboat (summit), Arapahoe Basin, Copper: the primary stake in `obs.json`,
on a counted report. Winter Park and Snowmass have no confirmed report clock and join, from that day on, when one is entered.
Targhee has no RRFS chart.
**Where each member is read.** Utah draws its charts for fixed points and we cannot move them: about 7.6 km from Copper (Vail Pass)
and 6.7 km from Arapahoe Basin (the tunnel's east portal), 1 to 2 km at the other three. N and H are stored at **both** the resort point
(`research/hrrr_points.json`, `R-` rows; the stake at Alta) and the chart's point.
- **The reading uses N and H at the resort point**, U where it is drawn, because that is how a forecaster would use them.
- The same table at the chart's point for all three is printed beside it as a description. If U loses at the resort point but
  not there, the page says the place may be why.

**Which mornings.** One population for every pair: site-mornings where U, N, H and the report all exist, and U, N or H (resort
point) says 3"+. Chosen by forecast, never by what fell. 6"+ the same way is a description. All mornings is a count only.
Printed with the counts: which member selected each row, and N's mean forecast on rows lost to an unverified chart beside the kept
ones (a wet chart may be likelier to fail).

**Votes.** A storm is a run of consecutive mornings in one region (Utah, Jackson, Colorado) on each of which any member that
exists (U, N or H at the resort point) says 3"+ at one of its sites. Unlike the scorecard's storms, reports play no part. **Runs are
drawn before incomplete rows are dropped**, so a lost chart splits a storm only when it alone would have said 3"+ that morning; a storm with no selected row (complete, and
3"+ itself) casts no vote.
Each storm casts one vote per pair, the majority of its selected rows that are not tied; "closer" is the smaller absolute error,
unrounded; an even split is no vote.
**Joined count.** One weather system can vote in two regions (Nov 1 to Dec 22: 27 region storms, 13 runs of dates), so the P below is
nominal. The same vote with all regions as one is printed with its own P, and **a pass needs the joined votes to favour the same side**; a joined
tie or the other side means the pair does not pass.

**Three pairs are read, no others.**
1. **UN against N (primary): does adding the Utah chart to NBM help?**
2. U against N: is the chart closer by itself?
3. UHN against HN: does it add anything once HRRR is in the mix?
HN against N and U against R are printed as descriptions. Beside each pair: rows, storms, votes, each member's mean error and
median absolute error, mean forecast and mean report, by region.

**Limits to carry.** U and H are read from a run's first hour in standard time at the 05:00 sites and from hour 6 elsewhere, so they may
differ by site and season (§10); NBM already takes in HRRR, so H and N are not independent.

**When it is read, and what counts.** Until a look is due, the page prints counts (rows, storms, rows lost by reason) and the forecast
means named above, no more. No error, vote or tie count. Two looks, no more:
- **Look 1:** the first 10th of a month (reports through the 9th) with 30+ storms that have a selected row; a storm still going
  counts with its rows so far.
- **Look 2:** Apr 30 2027 (reports through that morning), whatever the count. If look 1 is not reached before then, this is the only look.
- **A pass of pair 1 at look 1, either way, is final** and fixes the outcome, pair 3's result at that look included; look 2 is then a
  description. Otherwise look 2 decides every pair.
- **A pair passes** at a look with 20+ non-tied votes and exact two-sided P under 0.025 (half of 0.05, for two looks) and the
  joined count on the same side: 16 of 20, 22 of 30, 28
  of 40, 34 of 50. The three pairs share their rows and their N, so pairs 2 and 3 are read as support for pair 1, never
  instead of it. Under 20 votes: "too few storms", a description.
- **By region:** no test. A pass whose votes in a region with 5+ votes lean the other way is worded for the other regions only.

**How long this takes, said now.** RRFS said 3"+ at one of the five sites in 27 region-storms in Nov 1 to Dec 22 (Colorado 10, Alta
7, Jackson 10), about 15 a month; charts start on Dec 14, and some mornings lose a chart, a report or a tie. At 10 to 12
usable storms a month, 30 come in about mid-March, so **the first look is likely the Mar 10 or Apr 10 review**, and look 2
has about 45. Power: if the mix truly wins 60% of storms, a pass is unlikely this season (about 1 in 7 at 45 votes); at 70%, about 3 in 5; at
80%, nearly certain; the joined count can only lower these. "Not shown" is therefore a likely answer even to a real, modest gain, and is never read as "no use".

**Outcomes, first match wins; each is a proposal to Aybars, none edits a brief.** Until pair 1 passes or look 2 is done there is none.
1. *Pair 1 passes for UN.* Proposal: next-morning amounts at these sites start from UN, or from UHN if
   pair 3 passes for UHN, as an `observed` card that names the run it was tested on. One season never makes it more.
2. *Pair 1 passes for N.* Proposal: stop leaning on the Utah chart for next-morning amounts; its use for timing stands.
   The proposal names the Alta long-NW-flow trial card (`DECISIONS.md`, Dec 16), whose floor is the RRFS mean, and what to do with it.
3. *Neither.* No change. The page gives the counts and the power line. The test carries on next season, on new storms only,
   if Aybars wants it.
Until then a brief may show the chart but gives it no fixed weight from this test (`playbook/model-trust.md` stands).
**Dec 24 2026, overridden for the briefs only (Aybars, Dec 23: `DECISIONS.md`):** at these five sites the next morning's number now starts from the plain average of U, N and H, on the evidence of a different set of storms (§20's follow-up), before any look here. This test is not affected: it scores the
models' own saved numbers against the reports, never our call; its members, runs, pairs, looks, bars and page stay as written, and none of it was computed for that decision. The scorecard's own table of that average against N (`score_forecasts.py` header, "Three-model start") is open from its first storm. It is none of the three
pairs above and settles nothing here, but it shares their mornings, so from here on no rule of this section changes because of what that table shows.

**The night before ("inside of 12 hours").** Only a report that starts when the lifts close can test the 18z run (00z starts after the lifts close, so
no report matches it). Two scored stakes print one (`snow_since_close`): **Steamboat's summit**, on some mornings, and **Copper**, every morning.
Jackson's is for its headline, not the scored plot. Their mornings from Dec 15 are a
description: hours 23Z to 12Z in standard time and 22Z to 11Z in daylight time, 18z run, U, N and H. Steamboat's lift close is 3 to 4 pm, so up to 1 h is missed;
Copper does not say which close it counts from (its lifts close from 2:30 to 4 pm), so up to 1.5 h. A morning counts whenever the report prints the
number, dry ones (a printed 0) included; Copper prints its zeros, so its line holds more dry nights than Steamboat's. One line per site, then all. No reading, whatever the count.
*Copper was added Dec 22 2026, before any look and before any of its nights was set beside a forecast.* Charts of every run are kept, so another resort
can be scored back to the day its overnight hours are known, but it joins only when it is named here.

**What is saved, and nothing is lost meanwhile.** Charts and NOAA's RRFS are saved since Dec 14. N and H are new files on
`runs-<season>` (`shortrange/<YYYYMMDD>.csv`: run, model, site, point, lead start and end, inches), append-only, about 40 MB of
downloads a day, refilled from NOAA's archive back to Dec 14; the storm of Dec 22 to 23 is covered whenever the code merges.
**Built in** a new `pipeline/utah_rrfs_score.py` with its own page on `obs` (`latest/utah-rrfs.md`); it changes no existing row, table
or ledger. **Tests first:** a January Copper morning sums N's hours f01 to f24 of the 12z run, a daylight-time one the 06z run's f06 to f29, Alta f06
to f29; a missing hour, an unverified chart or an uncounted report drops the row from every member; membership does not change
when the report does; a storm of win, tie, win is one vote; a storm with its middle chart lost, N still 3"+, is one vote; a joined tie blocks a pass; before a look the page holds no error or vote; on each look's date the outcome
list returns one outcome for every combination of passes, and a look 1 pass is not undone at look 2.
**Done when:** the outcome (pair 1's pass at look 1, or look 2) is written up in `research/backtest.md`, or Aybars drops it.

## 12. Four flow claims: does NBM miss more in some wind directions? (design fixed Dec 22 2026, before any forecast was set beside a report)
**Changed Dec 22 after the independent review (PR 135) and before any result.** The rules marked "(set after review)" were
fixed then, from the review, from counts, and from reports set against gauges. No NBM forecast had been set beside a report.

**Why (Aybars, Dec 22, decision card "Test the four").** Forecasters say certain spots beat the models in certain flows. We
carry some of that in the playbook, on their word. This is a pilot: four claims, checked against past storms. **The
question:** in the claimed flow, does NBM miss the snow *by more than it does at the same place in other flows*?
**Gate:** the playbook says a number above NBM needs a named reason (`playbook/model-trust.md`, "NBM calling 6" to under 12" the day
before"). A claim that passes can be put forward as one. Next use: any such call at Alta, Jackson or Winter Park this winter.
**Why "than in other flows".** Models can run low everywhere (Pletcher et al. 2024: GFS 33% and HRRR 29% low on water at
Alta-Collins; cited from the job's brief, not re-read here). Then NBM would look low in any flow, and "low in northwest flow" would teach us nothing.

**The claims** (directions, temperature and side fixed before any result; a range holds its first number, not its last).
| Claim | Site and report | 700 mb flow over the report's 24 h | NBM is |
|---|---|---|---|
| A1, "cold northwest days" | Alta, Collins stake | from 280 to 340 deg, mean temperature -10 C or colder | too low |
| A3 | Alta, Collins stake | from 235 to 260 deg | too high |
| J1 | Jackson, Rendezvous Bowl | from 250 to 280 deg | too low |
| W1 | Winter Park, resort report | from 300 to 350 deg | too low |

**A1 is a package: cold *and* northwest (set after review).** Its comparison days are any temperature, and most are warmer, so A1 cannot tell a
flow effect from a cold effect. **A pass may say only:** "on cold northwest days at Collins, NBM runs low by more than on its other-flow days;
whether the cold or the direction does it is not separated." It may never be worded as a northwest-flow effect. **Printed beside it:** A1's index divided by
the index of the *cold* other-flow days (-10 C or colder), both against the same other-flow rates. Above 1.00, cold northwest days beat cold days in
other flows. **When it can block:** when the cold other-flow days come from 20+ storms in the test winters (the same 20 any comparison
here needs). **What blocks:** 1.00 or less; the result is then "not shown". Above 1.00 it lifts nothing: the wording stays the package's.

**Not blind to:** the storm counts (three winters when the design was fixed, all five when the rules set after review were); the published, not-by-flow NBM results quoted in §8 to §10; the playbook cards
behind the claims. No by-flow result was opened. No forecast was set beside a report.

**What is compared.** One row is one site and one report morning, Nov 15 to Apr 15.
- **NBM's call (N):** its own snowfall in inches, summed over the report's hours. 1 h periods fill
  the ends where the 6 h ones do not fit the report's clock. Alta and Jackson: the 06z run of the day before, and a day it cannot match hour for hour is out.
  Winter Park matches hour for hour in standard time; in daylight time its run starts an hour after the report's day does, so N holds 23 of the 24 hours and the day is kept.
  **Winter Park: the 12z run of the day before, read at the resort.** The 06z archive holds Berthoud Pass only, 6 to 8 km away, and a miss there could be
  just the place. The 12z archive starts in 2022-23. The runs differ between sites, but every comparison stays inside one site.
- **What fell (R):** the resort-style 24 h snow report. Alta: Collins row of the day before, 4 am to 4 am MST. Bowl: the
  avalanche center's number, 11 am to 11 am MST ("The Bowl's hours", below). Winter Park: the private record, reported mornings only (never an estimated one).
- **Flow:** the average wind (as a vector) and average temperature of the 24 hourly archived 700 mb values over the report's hours; under
  20 hours, no flow and the day is out.
- **Other-flow days** at that site are the comparison. Both Alta claims leave out *each other's* directions (235 to 260 and
  280 to 340), so one claim cannot make the other look true; northwest days warmer than -10 C are in neither. They share
  the same comparison days, so their results are not independent.
- **Size cutoff: NBM says 1"+.** Chosen on NBM's call, never on what fell, and on counts alone: at 3"+ the Alta claims have 16 and 13
  storms in three winters, too few. In inches, not the 0.10" of water the first counts used, because the brief's number is snow. The same
  figure at 3"+ is printed beside it and can block a pass (rule 3f).

**The Bowl's hours (set after review).** Its source does not state them. Checked with reports and hourly gauge water only (gauge clock
turned to MST, Nov 15 to Apr 15, 2021-22 to 2025-26): slide a 24 h window along the gauge and see where it matches the report best.
| Same days for both reports | Bowl: match at 5 am / 11 am, best end | Resort headline: 5 am / 11 am, best end |
|---|---|---|
| Phillips Bench gauge, 492 days | 0.69 / 0.75, 11 am | 0.69 / 0.68, 4 am |
| Base Camp gauge, 674 days | 0.64 / 0.71, 10 am | 0.66 / 0.64, 7 am |

The headline is the control: same mountain, same gauges, a morning report. The Bowl gains by moving from 5 to 11 am and the headline does not, at both gauges, in
over 99% of redraws of whole weeks. (The gauges are 9 and 51 km off; Grand Targhee's matched neither report, under 0.40, so it says nothing.) By winter the Bowl prefers 11 am in four of five at each gauge (2024-25 even at Phillips Bench, 2021-22 the
other way at Base Camp). A third check needs no gauge: the Bowl's number looks more like the *next* morning's headline (0.51) than the *last* one's (0.32), in all six winters. The
best end is loose: 8 am to 1 or 2 pm. So:
- **Main window: 24 h ending 11:00 MST on its date.** It is the middle of that range, and the latest end the 06z run covers hour by hour (its hours 12 to 36). The run
  starts at 11 pm MST, 12 hours before the window opens.
- **Alternative window: 24 h ending 5:00 am local,** what the avalanche center's daily sheet says. Same run, hours 6 or 7 to 30.
- **J1 is judged in the main window by every rule below. A pass also needs the alternative window's index past 1.00 on the claimed side,** from 20+ claim storms and 20+
  other-flow storms of its own; with fewer it cannot confirm, and that blocks the pass too. The alternative can block, never lift.

**The number.** Other-flow days are sorted by NBM's call: 1 to 3", 3 to 6", 6 to 12", 12"+. In each band: how many inches fell
per inch NBM called. That says what *should* have fallen on the claim's days if the flow made no difference. **The index is what did fall
divided by that.** 1.00 means this flow is no different; 1.20 means a fifth more snow than NBM's usual miss explains. A band
with under 10 other-flow days or 5 storms joins the band below.

**Storms, not days, are the evidence.** A storm is a run of consecutive mornings with NBM at 1"+ at that site, drawn before any
report or wind is looked at. The range on the index comes from redrawing whole storms, 10,000 times, seed 20261222; a storm
brings all its days, claim and other-flow alike.

**How the winters are used.**
- **The test: 2022-23 to 2025-26 together,** all after NBM's July 2022 update (as §8 to §10).
- **The check: 2021-22 and 2022-23,** the winters the playbook cards drew on least. Each is compared with its own other-flow days, then the two
  are added. They must point the claimed way. 2021-22 is an older NBM, so it counts here only, never in the test. Winter Park has 2022-23 only.
  2022-23 is in both, so this is a check, not a second test.
- **2023-24 to 2025-26** helped write some of the cards, so a result that lives only there may be the cards repeating themselves.
  Most of the test's storms come from them. That is why the check above can block a pass.

**Results, named now. First match wins.**
1. **Too thin to say:** in the test winters under 20 storms with a claim day, or under 20 other-flow storms, or under three winters that count;
   or under 5 claim storms in the less-used winters. A winter counts with 5+ claim storms and 10+ other-flow days from 5+ storms.
   Counts are printed, no index. Decided by the counts run, before any score.
2. **Fail:** the far end of the range (one-sided 95%) leaves no room for a 10% miss of the claimed kind: under 1.10 for "too low",
   over 0.90 for "too high". The claim is dropped as a reason.
3. **Pass:** all of these hold. (a) The near end of the range is past 1.00, at one-sided 98.75%. (b) More than half the storm votes
   are on the claimed side. Each claim storm has one vote, shared among its claim days; a day is held to the *median* other-flow day in the same band of
   NBM's call, inches fell per inch called (set after review: snow reports are skewed, most days fall below an average even with no effect, so against
   the average this check waved "too high" claims through and held "too low" ones back). (c) No winter that counts points the other way. (d) The less-used winters point the claimed way.
   (e) NBM's own miss in that flow is at least 10%: 1.10 inches or more fell per inch called for "too low", 0.90 or less for "too high".
   (f) At NBM 3"+, the index is not on the wrong side of 1.00, when it rests on 10+ claim storms and 10+ other-flow storms (set after review;
   the call this is for is 6" to under 12", and most storms here are small). Under 10 of either it is not worked out and blocks nothing.
   (g) A1 only: the cold comparison above. (h) J1 only: the alternative window above.
4. **Different, but no use:** all hold but (e). NBM may run high at a site and merely less high in this flow; that is no reason to go above it.
5. **Not shown:** anything else. No change. Never worded as "no effect".

**Four claims together.** One in twenty is the usual allowance for a lucky pass. It is split four ways (5% ÷ 4 = 1.25% each) and stays split four
ways however many turn out too thin. The page says claims tried, too thin and passed. A pass on one says nothing about the others.

**What a pass allows: a proposal to Aybars, no more.** The proposal is that this flow (for A1, a cold northwest day) may be named as a reason to go above NBM (below it, for A3)
at that site, under the card quoted above. No multiplier. The card would stay `expert`, with the result beside it; it
could reach `working` only if it also meets `ROADMAP.md` §3's stricter winter bar (three winters of 10+ claim days from 3+ storms, none of *those* winters
pointing the other way), which the page prints as yes or no. **Nothing in `playbook/` changes in this PR.**

**The counts (Dec 22, all winters' wind in, before any score).** Mornings / storms at NBM 1"+; the test is 2022-23 on.
| | 2021-22 (check only) | 2022-23 | 2023-24 | 2024-25 | 2025-26 | Test |
|---|---|---|---|---|---|---|
| A1 claim | 9 / 8 | 7 / 5 | 11 / 8 | 10 / 9 | 3 / 3 | 31 / 25 |
| A3 claim | 10 / 8 | 17 / 15 | 8 / 6 | 9 / 7 | 7 / 5 | 41 / 33 |
| A1 and A3, other flow | 21 / 12 | 47 / 20 | 37 / 18 | 33 / 19 | 22 / 12 | 139 / 69 |
| A1, cold other flow | 7 / 5 | 20 / 13 | 8 / 6 | 3 / 3 | 1 / 1 | 32 / 23 |
| J1 claim | 19 / 13 | 27 / 17 | 27 / 14 | 23 / 14 | 24 / 12 | 101 / 57 |
| J1 other flow | 37 / 20 | 50 / 19 | 32 / 17 | 34 / 15 | 29 / 16 | 145 / 67 |
| J1 claim, 5 am window | 26 / 16 | 23 / 14 | 20 / 9 | 24 / 11 | 21 / 9 | 88 / 43 |
| J1 other flow, 5 am window | 25 / 16 | 49 / 23 | 39 / 18 | 32 / 17 | 31 / 17 | 151 / 75 |
| W1 claim | none | 4 / 4 | 7 / 7 | 4 / 2 | 0 / 0 | 15 / 13 |
| W1 other flow | none | 47 / 31 | 37 / 20 | 41 / 21 | 30 / 22 | 155 / 94 |

- **Too thin: W1 only** (13 storms of 20, one winter that counts of three, 4 less-used storms of 5). It stays in the count of four and waits for more winters. A1, A3 and J1 are scored.
- **What can block:** A1's cold comparison can (23 storms of 20), but 13 of the 23 are from 2022-23, so it is mostly one winter's word. At 3"+ all three can:
  claim storms A1 18, A3 22, J1 39; other-flow 59, 59, 42. J1's 5 am window has enough to confirm or block.
- **The ladder's winter bar** (10+ claim days in three winters) is out of reach for A1 (two winters) and A3 (one). Only J1 can meet it.

**How big a miss could be seen.** Tried on NBM's real calls and the real winds of these winters with *invented* reports, all rules above in force, 400 tries a case, at two guesses of
how scattered reports are (less / more).
| Passes, in 100 | No effect | A quarter (index 1.25; A3 0.80) | Half (1.50; A3 0.67) |
|---|---|---|---|
| A1 | 0.5 / 0.5 | 21 / 7 | 70 / 24 |
| A3 | 0.5 / 2.2 | 32 / 15 | 73 / 39 |
| J1 | 0 / 0 | 39 / 16 | 88 / 46 |

- So "not shown" is likely for a real but modest effect. A3's 2.2 is over its 1.25 share, so a bare A3 pass deserves some doubt.
- **A1 on cold alone:** if NBM ran low on every cold day in any direction and flow did nothing, A1 still passes 15 / 6 times in 100 at a 25% miss and 28 / 9 at 40%. That is why its wording is the package's.
- **Storm check (b) with no effect** says yes in 47 to 49 of 100 for "too low" and 47 for "too high" on A1's days; 40 to 41 and 52 to 54 on A3's; 46 to 60 and 40 to 54 on J1's. About a coin toss either way: it stops a result
  carried by a few storms, and the range (a) does most of the work.

**Known weak spots.**
- **Rendezvous Bowl:** snow only, no water, and its 24 hours are inferred (above), good to a few hours. The archive is also "not yet shown to be the same series as the 5AM-5AM
  sheet" the live scorer reads (`rendezvous-bowl/README.md` on `research-data`): only three plot-days could be compared, and two differed by an inch. So a J1 result is about the archive's Bowl number.
- **Winter Park:** its 5 am clock is assumed. In daylight time the 12z run misses the report's first hour, in all flows.
- **700 mb is near or below the model's ground** at Jackson and the Divide, so the direction there is partly the model's guess. The wind is from GFS.
- **It is the wind that happened, not the wind forecast.** Where a storm tracked differently than NBM thought, the wind and NBM's miss share a cause. In
  use we would only have a forecast direction, so a pass is an upper bound on its worth the day before.
- **A 24 h average hides a wind shift.** A front that turns southwest to northwest can average to west and land in neither claim, or in J1.
- **NBM changed across winters** (v4.0 to v4.3 here, v5 in the briefs). The check by winter covers this partly; only live rows can settle it.
- **Ratio or water?** Snow alone cannot say whether NBM missed the water or the fluff. Not asked here.
- Small storms are most of the storms and few of the inches: the index leans on big ones, the storm count (b) guards against one storm carrying it, and (f) against the reverse.

**Rejected.** Scoring a claim on NBM's miss alone (above). Picking days by what fell. Water at SNOTEL gauges (at
Jackson and Winter Park they stand away from the stake). Trying nearby directions or temperatures after a look: any such change is a new claim needing new storms.

**Private data.** Winter Park's record is read where `private/` is staged; the page holds counts and cell averages, no date and no day's amount.
**Built in** `pipeline/flow_claims.py`: `counts` (no snow amount, ratio or error; it is never handed one) and `score`, which refuses without `--reviewed`
and while a wind file is missing or short (under 95% of the season's hours, the fetch's own test; a short file is not kept, so a rerun asks again). The wind pull is a choice in `research-backtest.yml` ("flow-winds", 6 requests, resumable). Tests:
`pipeline/test_flow_claims.py`, invented data only.
**Order of work:** (1) this design and the code reviewed; (2) the wind pull, done Dec 22; (3) `counts` again, all winters, naming what is too thin, done
Dec 22 (above); (4) `score --reviewed`, done Dec 22 at 4b522dd: A1 pass, A3 and J1 not shown, W1 too thin; (5) the reading, done Dec 22: `research/backtest.md`, "Four flow claims".

### Forecast-wind log (rules fixed Dec 22 2026, before the log was built or run)
**The April reading was dropped Dec 26 2026 (Aybars):** its code was never built, and one winter of flagged storms would likely give counts only. The log can still be rebuilt; the named reason in `model-trust.md` stays.

**Why (Aybars, Dec 22, decision card "Merge, use it, and log it").** A1 was sorted by the wind that *happened*, on NBM v4. In use we have a wind *forecast* and NBM v5.
This log puts the two beside each other as they stood before the snow fell. **No new save:** `runs-2026-27` already keeps every NBM pull and every ECMWF ensemble (IFS ENS) run the
flow job caught, with the time each was fetched. `flow_claims.py log` only reads them, so the table can be rebuilt any day. It comes out the same unless
a run used in it was patched later (`fetch_flow.py` filling in a missing site re-dates the whole run): the row then falls back to the run before. None had been by Dec 22.
**What was known when these rules were written:** the table "This season so far" in `research/backtest.md`, which includes a forecast for Dec 23, and the files' names, run times and fetch times.

- **Rows:** each Alta (Collins) report morning from Dec 12 2026 to Apr 15 2027, once the archive holds a file fetched after that morning's cutoff. Rows through Dec 22 are marked
  "before the log" and never count: we had seen those results. Dec 23 on count; that morning's 24 h had begun, and its forecast had been seen, when this was written.
- **Cutoff: 4:00 am MST the day before the report,** when the stake's 24 h starts. Only files fetched by then count (a run whose missing sites were filled in later is dated by the later fetch; one with no run time is not used).
  Of those, the newest NBM run and the newest IFS ENS run, each its latest fetch; an older one never fills in for a gap in it. No file, or a run over 24 h old at the cutoff: blank, with the reason.
- **NBM's call:** the snow the file gives for that morning, to 0.1". It covers the 24 h to 6 am Mountain time, not the stake's 4 am to 4 am MST: two hours late in standard time, one hour in daylight time.
- **Forecast flow:** the five 6-hourly steps from 12Z the day before to 12Z that morning (5 am to 5 am MST, an hour later than the stake's day), the first and last at half weight. Direction: vector mean of
  each step's median speed and mean ensemble direction. Temperature: mean of the step medians. One step missing: blank.
- **Flag:** NBM 1"+ and A1's own cell: from 280 up to but not including 340 deg, -10.0 C or colder. **"Near the line":** a shift of up to 5 deg, up to 1 C, or both together would change the flag. NBM's 1" has no such margin.
- **The log never reads or prints what fell.**

**April review: how it is read (a description; no pass or fail; it changes no card by itself).** Rows that count, NBM v5 only, never pooled with the v4 test above:
1. inches that fell per inch NBM called on flagged and on unflagged mornings with NBM at 1"+, then the same over whole storms with and without a flagged morning (storms as above: consecutive mornings with NBM at 1"+);
2. how many flagged mornings turned out cold and northwest in the archived wind, and how many cold northwest ones had not been flagged. Blank rows are counted and named.

**Set after the review of PR 137, before any counting morning's snow was in:**
- **What fell** is the Collins row the test above used. A morning without it is left out and named.
- **"Near the line" rows stay as flagged or not flagged.** They are never dropped or moved; the reading also says how many there were.
- **A "can't say" morning** is in neither group. A storm with one and no flagged morning is counted apart, on neither side.
- **A storm uses only its mornings from Dec 23.** The one running at the start counts from Dec 23, without Dec 22's snow, call or flag.
- **Question 2 covers mornings with NBM at 1"+ only.** The archived wind is GFS-based and the forecast is ECMWF's, so some of the disagreement is between models and not forecast error. The reading says so.

Under 10 flagged storms: counts only. That reading is not built yet.

## 13. When do Alta and Snowbird get different snow? (rules fixed Dec 22 2026, before the two records were set beside each other)
**Why (Aybars, Dec 22).** "There are enough occasions where they differ that we should include both (and thats also likely an area to
research--what situations alta and snowbird will get different results)." A small first look. **Gate:** which of the two to ski on a Utah
trip, and whether the web app may lean one above the other; next use is any Utah trip this winter. **Seen before the rules were fixed:** how many
mornings each kind of weather holds, and the playbook's case notes (one says shallow northerly flow favors Snowbird). No difference had been worked out.

**What is compared.** Both resorts' own 24 h reports for the same morning (private record, reported mornings only, never an estimated one), Nov 15 to Apr 15.
Alta's is the Collins stake, 4 am to 4 am MST; Snowbird's is a mid-mountain stake, about 5:30 am, place unconfirmed.
- **Different hours:** a day's gap can be the clock. So "how often" is answered on whole storms: consecutive mornings with the two averaging 1"+.
- **Different stakes and habits:** one may read higher all winter. So "which weather" asks whether Snowbird's share *moves* with the weather, against the same winter's other days.
- **Slipped dates:** a month (5+ mornings averaging 1"+) where Snowbird matches Alta's day before or after better than the same day is dropped, and named.
  Alta's Feb 13 to 18 2021 is dropped (`stakes/README.md`: it disagrees with the stake).
- **Missed reports:** a morning with 0 at one and 5"+ at the other stays in; every result is also worked out without those.

**1. How often and how much** (winters 2020-21 to 2025-26). A **real difference** is a storm averaging 4"+ whose totals are 4"+ apart *and* apart by a quarter or more of their average.
For single mornings: 3"+ apart (whole-inch rounding alone can make 1"). Counts, not a test.

**2. Which weather** (2021-22 to 2025-26, where the archived 700 mb wind exists; the mean over the report's 24 h, as §12). Mornings averaging 1"+. Ten kinds, no others:
direction S-SW (160 to 240 deg), WSW-W (240 to 280), NW (280 to 320), N (320 to 40); temperature under -10 C, -10 to -5, over -5; wind 20 kt+;
a front (first 6 h from 180 to 260, last 6 h from 280 to 360); 6"+ mornings.
**Index:** Snowbird's snow on those mornings, divided by Alta's times that winter's Snowbird-to-Alta ratio on its *other* mornings. Over 1.00 leans Snowbird, under leans Alta.
Range from redrawing whole storms, 10,000 times, seed 20261222.
- **Shown:** 20+ storms of that kind and 20+ without; the range at 99.5% (5% split over ten) clears 1.00; 10%+ off; at most one winter with 5+ such storms points the other way;
  still 5%+ off without missed reports; and **water agrees:** the same index on gauge water (Snowbird SNOTEL against the Collins stake's water) falls on the same side.
- **A lead, not a finding:** 10%+ off and clear of 1.00 at plain 95%, but short of the rest. One in ten kinds would do half of this by luck.
- **Not shown:** anything else. Never worded as "no difference".
A "shown" result allows one proposal to Aybars. Nothing in `playbook/` changes here.

**Weak spots.** Kinds overlap (northwest days are cold), so a result names a package. Snowbird's gauge sits lower than its stake, and its day ends about 1 am MST, not 4. The wind is
what happened, not a forecast. One 700 mb point serves both resorts: lake bands and shallow flow below it are invisible.
**Built in** `pipeline/alta_snowbird.py`; tests `pipeline/test_alta_snowbird.py`, invented data.

## 14. ECMWF or GEFS: which ensemble has been closer? (rules fixed Dec 22 2026, before any forecast was set beside a gauge)
**Why (Aybars, Dec 22).** "We've kinda figured out ECMWF seems to be much better than GEFS (unless that's something we dont actually know)." We
don't: no test here has compared them. **Gate:** how a brief weighs the two families when they split, as on the Dec 22 charts for Jackson's Christmas
storm (18" GEFS, 9 to 10" ECMWF). Next use is any split 3 to 8 days out.

**What §1 got wrong.** It says no ensemble history exists, and that past GEFS members need 1.9 million requests. dynamical.org now keeps both as point-readable
archives: every 00z run since October 2020, every member (51 ECMWF, 31 GEFS), 0.25 degrees, free (CC BY 4.0). Checked Dec 22: no run date missing on either side,
Nov 5 to Apr 15, six winters; ten sampled runs of each complete to 240 h. **The pull: about 11 GB read, about 10 minutes, a few MB kept**
(measured on those ten: 8.4 MB an ECMWF run, 2.7 MB a GEFS run). This reopens the Dec 15 decision not to pull GEFS members; it runs only on Aybars's yes.

**Seen before the rules were fixed.** `research/backtest.md`: single-run GFS wetter than IFS 0.25 at Collins, both too dry. `playbook/model-trust.md`: case notes both
ways. The Dec 22 Jackson totals. From the archives: array shapes, missing counts, read times; no amount. The live chart grades were not opened.

**What is compared.** Water, not snow: the gauges measure water, and turning it into inches would add a second guess.
- **Forecast:** each family's mean (the thick lines on the Utah charts) at the gauge, bilinear from the four surrounding points. Both from the same 00z run, both out before 6 am MT.
- **Windows,** counted from the morning the run is read (day 0): **days 1 to 2, 3 to 5, 6 to 8.** Never pooled. Issue days are those whose window lies in Nov 15 to Apr 15.
- **Truth, one gauge a place:** Alta, the Collins stake (day = 11z to 11z); the rest SNOTEL (day = 08z to 08z): Jackson, Phillips Bench on Teton Pass; Steamboat, Tower;
  Winter Park, Berthoud Summit; A-Basin, Grizzly Peak; Copper, Copper Mountain. A 3 h or 6 h step that straddles a day's edge is split by hours; past 144 h both families are first
  summed to 6 h, because ECMWF has nothing finer. Snowbird's gauge is a second read for Utah and Independence Pass one for Aspen; neither is in the verdict. No Targhee.
  The alta.com row dated D covers 11z on D to 11z on D+1.
- **A gap** (a missing gauge day, a gauge total that falls, or any member blank in either family) drops the window for both families, and is counted.

**Two readings, never mixed.**
1. **Which sees storms better (the verdict).** Each family is first multiplied by its own factor per place and window: gauge total over forecast total in the *other* winters of the same
   era. This takes out "always too dry here", which mostly reflects the coarse grid.
2. **Which runs wetter (a description).** Forecast over gauge, raw, by place and window, and ECMWF over GEFS. This part bears most directly on the charts: they put both families through the same
   terrain step, with no correction for either model's habits (Steenburgh, NOAA abstract, Nov 2024).

**Eras.** ECMWF's ensemble went from 18 to 9 km on Jun 27 2023; GEFS stayed version 12 throughout. **The verdict uses the three winters since (2023-24 to 2025-26).** The three before are a
separate check, never pooled in.

**Score.** Average miss (absolute error) over every issue day, dry ones included, so nothing is picked by what fell. Each place's miss is divided by its average gauge water per window;
Utah, Jackson and Colorado (its four places averaged) then count a third each. **Gain** = 1 minus ECMWF's miss over GEFS's: positive means ECMWF is closer. Where GEFS is ahead, its gain is
1 minus GEFS's miss over ECMWF's, so both sides meet the same bar (applied redraw by redraw). Range: 95%, whole 10-day blocks
of issue days redrawn within each winter, all places together, factors refitted each time, 10,000 times, seed 20261222.

**Reading, days 3 to 5 is the main question.** The other two windows get the same words, marked "supporting". The first label that fits, top down, is the one.
- **ECMWF closer:** the range clears 0; gain 5%+; positive in at least two of the three winters; the older winters do not clear 0 the other way; and the whole-spread score agrees (the
  pooled gain on CRPS is also above 0). **Much closer:** all that, and gain 15%+.
  CRPS here: the "fair" form, which does not reward ECMWF for having more members; every member multiplied by its family's factor; places and regions weighted as above, the division by gauge water included.
- **GEFS closer / much closer:** the mirror image.
- **About the same:** none of the above, and the whole range inside 10% either way.
- **Leans ECMWF / leans GEFS:** none of the above, but the 80% range clears 0, all three winters point that way and CRPS agrees. Always said as "leans, not shown"; it changes no brief.
- **Not decided:** anything else. Never worded as "no difference".

**Expect only a big gap to be settled.** The reviewer's rough trial on invented data put the 95% range at about 10 points either side: a true gain of 20% was called every time, 8% about one
time in five. So "leans" or "not decided" is a likely answer unless one family is about 15% closer.

**When they split (the decision itself; own words; days 3 to 5 and 6 to 8 read separately; the three newer winters).** A split: after the factors, one family is 1.5+ times the other and they
are 0.30"+ apart at a place. A region's issue day scores the average miss, in inches of water, over its split places, for ECMWF, GEFS and a plain half-and-half average. **One vote a storm:** in each
region, take the issue day with the widest split (the gap in inches between the two factored means, averaged over its split places; ties to the earlier day), drop every other within 5 days
either side, and repeat. The three regions' storms are then pooled into one reading a window. Forecasts alone pick the storms, and one storm cannot chain into the next.
Each range below is 95%, on the storm-by-storm difference between two misses, redrawn 10,000 times in whole 10-day blocks within each winter, all regions together, so one weather system hitting two regions is not two independent votes.
- **Follow ECMWF on a split:** 20+ storms; ECMWF's miss smaller than GEFS's *and* smaller than the average's, both ranges clear of 0; **and ECMWF's miss without any factor no larger than GEFS's**
  on the same storms, because the charts carry no such factor. Mirror for GEFS.
- **Use the middle:** the average's miss smaller than both, both ranges clear of 0, and no larger than either without factors. **Otherwise: not decided.** Under 20 storms: counts only.
- Printed beside: how many storms each of the three was nearest on, with and without factors.

**Printed beside, no verdict:** each region alone; windows where the two families average 0.50"+ (picked by forecasts, not by what fell); odds of 0.50"+ against how often it happened; each winter.

**What a result can do.** One proposal to Aybars on how briefs weigh the families. Nothing in `playbook/` changes here. **How far it carries to the charts:**
- **The verdict is on factored numbers, and the charts have no such factor.** They use a fixed terrain step that leaves each model's own wet or dry habit in. So the family that sees storms better
  here can still be further off on a chart. Every statement of the verdict carries reading 2's wetness beside it, and nothing here is a grade of the charts.
- Water only: a family can win on water and lose on inches through its snow ratio.
- ECMWF changed again on May 12 2026 (cycle 50r1, same grid). No past winter has it. The live chart grades are the check on today's version, read on their own schedule.
- 00z runs only; the afternoon briefs' 12z runs are untested.

**Weak spots.** Three winters is few, and two of them set each factor. Gauges read to 0.1" and miss some windblown snow, the same for both families. Phillips Bench is about 6 miles from the Bowl.
Averages of members favour whichever family is smoother; the CRPS condition is the guard. The archive is a third party's copy.

**Order of work.** (1) `ens_archive.py`: the pull, plus a check of one run a family against the original files (NOAA's, ECMWF's), and a coverage page with counts only. (2) The scorer, tested on invented data: a planted
better family is found, a planted tie is not called, swapping the families flips every sign, a factor never uses its own winter, 51 against 31 draws from one distribution score level on fair CRPS. (3) One run, one reading
in `research/backtest.md`. Steps 1 to 3 are one PR, one builder and one reviewer on different models.
## 15. Two more Alta flow claims: how long the northwest flow lasts, and south-southwest flow (design fixed Dec 22 2026, before any score)
**Changed Dec 22 after the independent review (PR 147) and before any score.** A2's short days must now have a northwest 24 h mean too: without that, 65 of the 95 short days were in other flows, and
invented reports holding nothing but §12's A1 result passed A2 in 34 of 100 tries. Now 2. The winter rule for A2 was loosened with it (marked below).

**Why (Aybars, Dec 22).** The two Alta claims left from §12's list; "approved to start work". **Gate:** a pass on A2 could be put forward as a named reason to go above NBM at Alta
(`playbook/model-trust.md`, "NBM calling 6" to under 12" the day before"), beside A1's. Next use: any northwest storm at Alta this winter. **A4 can change less:** its claim is
that NBM is about right, so a yes only says there is no reason to leave it.

**Not blind to.** §12's results on these same winters. What that gives away: cold northwest days (A1) ran at 2.07 times other flows and warmer northwest days at 1.03, so *any* northwest group beats other flows, and testing A2
that way would only find A1 again. A4's days sit inside §12's other-flow days, which got 0.85" per inch called, so NBM may run a little high there too. **Not opened:** any figure by duration, or for 190 to 225 deg alone.

| Claim | Days | Held to | The claim |
|---|---|---|---|
| **A2** | 24 h mean wind from 280 to 340 deg, and long: 18 or more of the 24 hours in that range, not necessarily in a row | short: the same mean wind but 6 to 17 such hours, same temperature class (24 h mean -10 C or colder, or warmer), similar call where there are enough short days | NBM falls short by more on long days |
| **A4** | 24 h mean wind from 190 to 225 deg | NBM's own number | NBM is about right, unlike A3 |

**The question for A2 is duration, not direction or cold.** Both groups are northwest on the 24 h mean and are matched on temperature, so A1's effect is on both sides.
Rows, clocks, NBM's call, the 1"+ cutoff, storms, size bands (thin ones joined), the redraw of whole storms (10,000, seed 20261222) and the winters (test 2022-23 to 2025-26; less-used 2021-22 and 2022-23) are §12's.

**A2's number.** On short days, inches that fell per inch NBM called, in each temperature class and size band. **The index is what fell on long days, divided by what those rates say should have.**
Results, first match wins:
1. **Too thin:** under 20 long or 20 short storms, under three winters that count (5+ long and 5+ short storms; §12 asked 10+ comparison days, which no winter has here, so (c) is a
   coarse check: it can block a pass, never make one), or under 5 long storms in the less-used winters.
2. **Fail:** the far end of the range (one-sided 95%) is under 1.10.
3. **Pass:** (a) the near end, at one-sided 98.75% as in §12, is over 1.00; (b) more than half the storm votes are above the median short day of the same class and band; (c) no winter that counts, and (d) not the two
   less-used winters together, point the other way; (e) 1.10" or more fell per inch called on long days; (f) at NBM 3"+ the index is over 1.00, when it rests on 10+ storms on each side.
   For (c) and (d) a winter's long-day index is divided by its own short-day index, so a winter when NBM ran low on everything proves nothing.
   The two less-used winters are pooled for this, unlike §12, because neither has enough short days alone.
4. **Different, but no use:** all but (e). 5. **Not shown:** anything else; never worded as "no effect".

**A4's number:** inches that fell per inch NBM called, with a range that leaves 5% off each end. First match wins:
1. **Too thin:** under 20 storms, or under three winters with 5+. 2. **NBM is off:** the whole range is at or under 0.90, or at or over 1.10. The claim is then wrong. That is a lead, not a reason to leave NBM: it was not the claim.
3. **About right, to within about a quarter:** the whole range is inside 0.80 to 1.25; so is the figure at NBM 3"+ (10+ storms); and no winter that counts is outside 0.67 to 1.50.
4. **Not settled:** anything else.
**Why a quarter and not §12's 10%:** with 40 storms the range is about 15% wide on each side, so "right to within 10%" could never be shown. **"Unlike A3" is its own line:** shown only if the 95% range on A4's figure over A3's clears 1.00.
A3 itself was not shown to differ from other flows, so this half of the claim starts without its premise.

**How many tries.** Six of the twelve claims have now been tried. A2 keeps §12's 1.25% bar, which was 5% shared by four; six claims at that bar add up to 7.5%, and the page says so. A pass here is worth a little less than one there.

**The counts (Dec 22, before any score; mornings / storms).** Both have enough.
| | 2021-22 (check only) | 2022-23 | 2023-24 | 2024-25 | 2025-26 | Test | Test, NBM 3"+ |
|---|---|---|---|---|---|---|---|
| A2 long | 10 / 10 | 10 / 8 | 12 / 8 | 14 / 11 | 5 / 3 | 41 / 30 | 25 / 22 |
| of them -10 C or colder | 7 / 7 | 6 / 4 | 5 / 5 | 7 / 6 | 2 / 2 | 20 / 17 | 13 / 12 |
| A2 short | 9 / 9 | 5 / 5 | 9 / 7 | 7 / 6 | 9 / 9 | 30 / 27 | 23 / 20 |
| of them -10 C or colder | 2 / 2 | 1 / 1 | 6 / 4 | 3 / 3 | 1 / 1 | 11 / 9 | 8 / 6 |
| A4 | 5 / 4 | 23 / 14 | 14 / 10 | 12 / 9 | 14 / 7 | 63 / 40 | 54 / 36 |

**How big an effect could be seen.** NBM's real calls and the real winds with *invented* reports, 400 tries a case, all rules in force. Less scatter is set so that A1's and A3's ranges come out as wide as §12's
published ones; more scatter is a third wider.
| In 100 tries, less / more scatter | No effect | Only A1's doubling, duration nothing | Long days 25% more | 50% more | Double |
|---|---|---|---|---|---|
| A2 passes | 0.5 / 0.5 | 2 / 2 | 9 / 7 | 52 / 24 | 90 / 74 |

| In 100 tries, less / more scatter | NBM exactly right | True figure 1.10 | 0.90 | 0.85 | 0.75 | 0.65 | 1.35 |
|---|---|---|---|---|---|---|---|
| A4 "about right" | 59 / 19 | 47 / 17 | 30 / 9 | 10 / 3 | 0 / 0 | 0 / 0 | 3 / 3 |
| A4 "NBM is off" | 1 / 3 | 3 / 2 | 9 / 11 | 26 / 23 | 75 / 57 | 97 / 87 | 69 / 45 |

So "not shown" is the likely answer for A2 unless long days run at least half again as low, and "about right" for A4 does not rule out a 10% miss. (The script behind these tables was run by hand and is not in the repo.)

**Known weak spots.** §12's all apply (the wind that happened, not the forecast; NBM v4, not v5; one stake; 2023-24 on helped write the cards). Also:
- **A2 shares days with A1:** 20 of A1's 31 days are long and the other 11 are short. A pass would sharpen A1, not add a second independent reason. One storm must not be raised twice for it.
- **Few short days, and more than half of them are nearly long:** 16 of the 30 have 14 to 17 hours. That blurs any difference.
- **A short day's other hours** are a front or another flow. "Lasts longer" and "northwest all day" cannot be told apart here.
- **Temperature is matched in two classes only.** Cold long and short days are alike (means -12.3 and -12.2 C); warmer long days are colder than warmer short ones (-7.7 against -6.8 C), which leans slightly toward the claim.
- **Snow only.** Whether any miss is water or fluff is not asked.

**What a pass allows:** a proposal to Aybars, as in §12. No multiplier; nothing in `playbook/` changes here.
**Built in** `pipeline/flow_claims_alta2.py`: `counts` (never handed an amount) and `score`, which refuses without `--reviewed`. Tests: `pipeline/test_flow_claims_alta2.py`, invented data.
**Order of work:** (1) this design and the code reviewed; (2) `score --reviewed`; (3) the reading, `research/backtest.md`, "Two more Alta flow claims".
**Done Dec 22:** scored at 4238d17; A2 not shown; A4 NBM too high on the day. All of A2's size bands were joined (too few short days), so size of call was not matched.

## 16. How wide should a range be? (rules fixed Dec 22 2026, before any range was set beside a gauge)
**Why (Aybars, Dec 22).** Every snow number in a brief comes with a range meant to hold 8 times in 10 (`playbook/method.md` §4). Its width has been judgement. The saved past ensembles (§14) can show how wide it had to be. He asked for the
Utah Snow Ensemble too ("Should we also include the Utah Snow Ensemble in that?"), and agreed to two parts: past winters on raw ECMWF and GEFS, this winter on Utah's own ranges. **Gate:** the low and high in every brief, 1 to 8 days out.

**Seen before the rules were fixed.** §14's results on these same winters, among them that both families' odds of 0.50"+ ran too sure at days 3 to 5. The replay's shares (reports 0.4 to 2.4 times our most likely; ranges held 65 to 71% on snow days).
Our logged ranges' widths (most likely 3"+; the same storm is often logged on several days, so 14, 9 and 7 separate site windows; matched a morning too early, see `research/backtest.md`), never beside a report: median 0.52 to 1.71 times the most likely at days 1 to 2 (22 ranges), 0.50 to 1.73 at 3 to 5 (25), 0.54 to 1.71 at 6 to 8 (10). **So a brief is no wider at day 7 than at day 2.** How many windows there are. No coverage, no miss.

### Part 1: past winters
- **Pool:** all 82 members (51 ECMWF, 31 GEFS), as on the Utah charts, times **one shared factor** a place and window: gauge total over pool total in the other winters. That stands in for the charts' one terrain step. Members, gauges, clocks,
  windows (days 1 to 2, 3 to 5, 6 to 8, never pooled), gaps, places, a third each for Utah, Jackson and Colorado, and eras are §14's. The three newer winters are read; the three older are printed as a check.
- **Middle:** the pool's median, the nearest thing to a most likely. **Counted:** windows whose middle is 0.50"+ (about 6" of snow). Picked by the forecast, never by what fell; dry windows would hold by default.
- **Held:** the gauge is inside or on an end, with no allowance (the first draft gave 0.05" either way, which made every range look 6 to 8 points better: found by the reviewer, dropped before any result).
- **Three ranges,** the last two fitted on the other winters only (factor, choice of windows and fit), then tried on the one left out:
  1. **As is:** the pool's 10th to 90th percentile, by rank/(n+1), so an honest ensemble holds exactly 80% whatever its size.
  2. **Stretched:** the same, with the distance below and above the middle each multiplied by what leaves a tenth out on that side.
  3. **Fixed share:** a set share of the middle to a set multiple of it, the same every day in a window. This is how a brief could use it by hand.
- **Score:** the interval score (width, plus ten times any miss beyond an end) over the middle; lower is better. It punishes both a range that misses and one too wide to use.
- **Uncertainty:** 95%, whole 10-day blocks redrawn within each winter, all places together, everything refitted, 2,000 times, seed 20261223.

**Readings; days 3 to 5 is the main one, the others "supporting".**
| Question | Words, first that fits |
|---|---|
| Is the ensemble's own range honest? | **Too narrow:** holds 75% or less and the 95% range is under 80. **Too wide:** 85%+ and over 80. **About right:** the 95% range lies in 72 to 88. **Not settled:** the rest |
| Does a refitted range work on a winter it has not seen? (each of the two) | **Works:** holds 72 to 88%, no winter under 55%, and its score beats as-is, range clear of 0. **Holds, not shown better:** all but the last. **Does not hold** |
| Does a wide day mean a less certain day? | Stretched against fixed share on score, range clear of 0: **Follow the day's spread** / **Use a fixed share**. Else **Not decided** |
| Are our briefs' widths in line? | Each end of our median range against the 95% range of the fixed share's same end, fitted on all three winters: **narrower**, **wider** or **in line** on that side. Ours: most likely 3"+ |

**Beside, no reading:** each region; each family alone; the shares in the tightest, middle and widest third of days; how often the gauge fell outside all 82 members (2.4% if honest); split days as §14 defines a split.

**What a result can do:** one proposal to Aybars on how wide a brief's range should be by days ahead. Nothing in `playbook/` or `pipeline/SCAN.md` changes here.
**Limits.** (1) Water, not inches: the snow ratio adds doubt of its own, so these widths are nearer a floor than a target for snow, and our snow ranges reading "wider" would not show they are too wide. (2) They are widths around the *ensemble's* middle. A brief whose most likely is better than that could be narrower; nothing here shows
it is. (3) The gauge's own error is inside the widths. (4) Not a grade of the Utah charts, whose terrain step is fixed, not fitted. (5) Three winters; ECMWF changed again in May 2026. (6) 00z runs only.

**What it can see** (invented winters, 100 tries a line, 410 to 630 wet windows each; `test_range_width.py tries`).
| Members' scatter against the true one | 1.25 | 1 (honest) | 0.8 | 0.6 | 0.4 |
|---|---|---|---|---|---|
| Too narrow / about right / too wide / not settled | 0 / 0 / 10 / 90 | 6 / 4 / 0 / 90 | 85 / 0 / 0 / 15 | 100 / 0 / 0 / 0 | 100 / 0 / 0 / 0 |
| Stretched: works / holds, not shown better / does not hold | 0 / 88 / 12 | 0 / 92 / 8 | 0 / 100 / 0 | 32 / 65 / 3 | 96 / 1 / 3 |
So "too narrow" is found when it is real, "about right" will almost never be shown even if true, and "not settled" most likely means the ensemble is near honest. Refitted ranges hold about 78 to 79% here, not 80, because two winters set each fit.
Before the factor the real count is 374 windows at days 3 to 5, 239 and 275 in the others (corrected after the run: with it, 823, 565 and 735). **"Works" was loosened twice on tries like these, before any real result** (it began at 75 to 85% and every winter 65 to 92%, which failed an honest refit more often than not).
**"Follow the day's spread" can also be won by differences between places,** not only between days.

### Part 2: this winter's Utah ranges (read once, on or after Apr 30 2027)
**Dropped Dec 26 2026 (Aybars), unread:** one winter could show only a gross fault. The runs are still saved.

- **What there is:** Alta's text page only, 10th/50th/90th of all 82 members, water and snow, saved from the Dec 11 12z run on (18 runs by Dec 22; not every run is posted). The other sites are pictures without those percentiles. **The university keeps about five weeks of old pictures**
  (back to Nov 17 when checked on Dec 22) and no old text pages, so past winters cannot be had from it.
- **Which totals:** percentiles of a running total are true ranges only from the run's own start; differences between two times are not (`pipeline/score_forecasts.py` header, "Most likely, and no range"). So: totals **through mornings 2, 5 and 8** after the start. A 12z run starts at 5 am MST, an hour after
  Alta's 4 am day; not corrected. A 00z run starts in the evening, so it counts only if its wettest member had under 0.05" of water by 5 am. Two runs starting the same morning: the later one.
- **Against:** Alta's own daily record (snow, and water). Counted: water median 0.50"+. **One vote** for windows that share a morning, the earliest kept, so nothing is picked by its size. Give or take half an inch of snow (reports are whole inches) or 0.005" of water.
- **Reading, each length and measure apart:** under 10 votes, **too few**. **Too narrow / too wide:** as few (or as many) held as an honest 80% range would give less than 1 time in 20. Else **not settled**. With 20 votes that takes 12 or fewer, or all 20, so only a gross fault will show, and "too wide" needs 14. Votes are separate windows, not always separate storms, and there are six readings, so one false alarm among them is likelier than 1 in 20.
- **Against the raw ensembles:** the same runs' members from §14's archive, where it has them (00z only, so a minority of the votes), summed over the same hours at Collins, times the shared factor for days 1 to 2, 1 to 5 and 1 to 8 from the last three winters, held to the same water. Counts side by side, no verdict. That pull (one winter, under 2 GB) and its code, reviewed first, come with the April read.
- **Until then: counts only,** and the live grades stay unopened.

**Built in** `pipeline/range_width.py`: `counts` and `briefs` read no result; `past` refuses without `--reviewed`; `utah` prints counts, and refuses to read before Apr 30. Tests: `pipeline/test_range_width.py`, invented data.
**Order of work:** (1) these rules and the code reviewed; (2) one run; (3) the reading, `research/backtest.md`, "How wide should a range be". One PR, one builder and one reviewer on different models.
**Done Dec 22 (Part 1):** scored at 4cd9f25; the ensembles' own range too narrow in all three windows; the fixed share holds, not shown better; our briefs narrower than it on both sides from day 3, though not for 1.00"+ middles at days 3 to 5 (a cut made after the result).

## 17. Do the ensembles warn of big days NBM misses? (rules fixed Dec 22 2026, before any forecast was set beside a gauge for this question)
**Why (Aybars, Dec 22, card "Run it").** The three biggest live days fell at about twice our call, and NBM was low on all three (`IMPROVE.md`). §9 found no general NBM shortfall on its own big calls a day out, and left
moderate calls that turn big unexplained. **Gate:** whether a brief raises its most likely number, or its odds of a big day, when ECMWF and GEFS together run well above NBM. Next use: any such day 1 to 5 days out.

**Seen before the rules were fixed.** Everything §14 and §16 published, §9's reading, and a forecast-only count of storms with a power trial on invented reports. In that count gauge totals were used only to set each model's
seasonal factor. No NBM miss was set beside an ensemble.

**Changed after review, before any result (Dec 23).** The code review (PR 155) found two faults in these rules: how NBM's water was fitted to the gauge day, and leaving a winter out of its own factor. Both are changed below, and the test without
the two gauges far from their NBM point is added to what is printed. No threshold changed. `score` had not been run on real data, and no real lift, big-miss share or miss by group of rows had been computed.

**Rows.** §14's gauges, regions, windows, issue days, gauge days and gap rules, all six winters. Windows **days 1 to 2 (main)** and **days 3 to 5 (supporting)**, never pooled.
- **NBM:** the archived 07z run's 6 h water (`research-data` `blend/core/`) at the forecast point nearest each gauge: Alta CLN; Phillips Bench JHRV; Tower STORM; Berthoud Summit CABTP; Grizzly Peak SCEC2; Copper Mountain
  CO070. Split by hours onto the gauge day, as the ensembles are: 11z to 11z for Alta, 08z to 08z for the rest. A 6 h period across an edge counts by its share of hours, so of a 06z to 12z period 1/6 falls after Alta's edge and 4/6
  after a SNOTEL gauge's. A run-day stored from the 01z run stays in. A missing 6 h period, a part one included, drops the place's window and is counted.
- **Ensembles:** the plain average of the two family means, 00z run, as stored for §14.
- **Factors:** NBM and the ensembles each get one factor per place, window and era (§14's eras): gauge total over forecast total in all the era's winters, refitted in each redraw. So a winter's own gauge total enters its factor. The
  factor is one number for every row of that place and era, and never sees which rows are warned. **Why:** the first version left the row's own winter out. With no effect planted, that put the typical lift at 0.93 to 0.99 in our
  invented reports and 0.91 to 0.98 in the reviewer's, because a factor fitted without a dry winter runs high in it and brings more small, mostly warned calls into the test. With every winter in, both give 0.99 to 1.00.
- **One row is one region and issue day.** N, E and Y are the averages over the region's gauges of factored NBM, factored ensembles and gauge water. If any gauge of the region is out, the row is out. All issue days are used;
  no peak day is picked, because picking NBM's own wettest day would make NBM look too wet.

**Set by the forecasts alone.** A row is in the test if N is 0.25" to under 1.00" (about 3 to 12" of snow over the window). **Warned:** E is 1.25 times N or more. **Not warned:** the rest.

**Two numbers, warned against not warned.** Six cells: region by N under or over 0.50". The not-warned rows are averaged cell by cell and weighted to the warned rows' mix of cells, so a difference in place or size of call is not
read as a warning. A cell with warned rows and under 5 not-warned rows is dropped from both sides and counted.
- **Lift:** (total Y over total N, warned) divided by (the same, not warned, weighted). 1.30 means warned storms beat NBM by 30% more than unwarned ones did.
- **Big misses:** the share of rows with Y at least 1.5 times N and at least 0.30" above it, warned minus not warned.
- **Ranges:** 95%, whole 10-day blocks of issue days redrawn within each winter, all regions together, factors refitted and rows re-sorted each time, 10,000 times, seed 20261224.

**Reading (first that fits; the supporting window gets the same words marked "supporting").**
1. **Too thin:** warned rows (dropped cells out) in under 20 blocks. Counts only.
2. **They warn:** lift's range wholly above 1; lift 1.10 or more; lift above 1 in at least four of the winters that count (a winter counts with 5+ warned rows from 3+ blocks; at least four must count; its lift uses its own rows and cells alone) and in the three newest winters
   pooled; and more big misses among warned rows (point value above 0).
3. **No useful warning:** lift's range tops out under 1.15.
4. **Not decided:** anything else. Never worded as "they don't warn".

**Which window can lead to a proposal (fixed before the run):** a change to a brief needs days 1 to 2 to read "They warn". If only days 3 to 5 does, that is reported and watched live, and nothing is proposed from it.

**Only if they warn, what to do with it.** On warned rows, compare the average miss of N with the average miss of the halfway number, (N + E) / 2, same redraws. Range of the difference wholly below 0: **"start at the middle"** may be
proposed. Otherwise a proposal may touch only the odds or the high end. If they do not warn, this is printed as a description.

**Printed beside, no verdict:** each region; each era; ECMWF alone and GEFS alone as E; the test without Phillips Bench and Tower (Jackson drops out and Colorado is its other three gauges); the test's lift with NBM in
whole 6 h periods from the edge nearest the gauge day (12z Alta, 06z the rest), and with that window one 6 h step later and earlier; warned at 1.5 times; the mirror case (E at 0.8 of N or less, against the rest); how often big misses came with and without a warning, in counts (what share of
big misses were warned is picked by what fell, so it is a description); and the count, only the count, of warned rows with N 1.00"+.

**What a result can do.** One proposal to Aybars. Nothing in `playbook/` changes here.

**Known weak spots.**
- Water, not inches, and raw ensembles, not the Utah charts. A brief compares inches with inches, with none of these factors, so any proposal must say how its trigger would be read from a brief and be scored live.
- NBM v4 here, v5 in the briefs. ECMWF before Jun 2023 was coarser. NBM blends other models' output, so the two are not independent and the honest effect may be small.
- The 07z NBM run is 7 hours newer than the ensembles. That favours NBM.
- Splitting a 6 h period by hours treats its water as even, and it isn't. In the reviewer's invented storms, with N and E the same forecast, nearest edges alone made a lift of 1.41; the split leaves 1.19. With independent errors 1.07
  becomes 1.00. So a small part of a warning could still be timing. The two shifted windows can't rule that out: both sit further from the gauge day than the nearest edges do.
- NBM is read 8.9 km from Phillips Bench and 10.2 km from Tower (the others: 4.6 km or less), while the ensembles are read at the gauge. A local difference in terrain could look like a warning there, which is why the test is also printed without them.
- Steamboat is the Tower gauge, not the summit stake. Calls already at 1.00"+ have too few warned storms to test. Three-morning windows, such as Dec 15 to 17, are nearest to days 1 to 2 but not the same.
- **Regression to the mean:** N is low by chance on some warned days. That is part of what a warning is, and is why the lift is measured against unwarned days, not against 1.

**Power.** `power` redoes the step-one trial under these rules on invented reports before the run, and its table goes on the page. It never reads a miss.

**Counted (Dec 23, under the changed rules; forecasts and seasonal factors only).** Rows in the test / warned rows / 10-day blocks holding a warned row / warned storms (one per 5 days either side, widest E minus N first).
| | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 | All |
|---|---|---|---|---|---|---|---|
| **Days 1 to 2:** Utah | 33 / 9 / 7 / 7 | 27 / 13 / 8 / 8 | 43 / 11 / 9 / 8 | 45 / 19 / 9 / 9 | 38 / 10 / 7 / 6 | 30 / 6 / 5 / 5 | 216 / 68 / 45 / 43 |
| Jackson | 46 / 6 / 4 / 4 | 40 / 11 / 7 / 7 | 46 / 7 / 6 / 6 | 42 / 6 / 4 / 4 | 50 / 9 / 7 / 7 | 41 / 5 / 5 / 5 | 265 / 44 / 33 / 33 |
| Colorado | 53 / 8 / 4 / 4 | 32 / 6 / 5 / 4 | 66 / 1 / 1 / 1 | 49 / 6 / 4 / 2 | 56 / 0 / 0 / 0 | 47 / 7 / 7 / 7 | 303 / 28 / 21 / 18 |
| All | 132 / 23 / 10 / 15 | 99 / 30 / 11 / 19 | 155 / 19 / 11 / 15 | 136 / 31 / 12 / 15 | 144 / 19 / 9 / 13 | 118 / 18 / 10 / 17 | 784 / 140 / 63 / 94 |
| **Days 3 to 5:** Utah | 32 / 21 / 11 / 11 | 27 / 24 / 10 / 10 | 35 / 17 / 10 / 10 | 33 / 21 / 11 / 11 | 32 / 7 / 5 / 5 | 31 / 16 / 5 / 6 | 190 / 106 / 52 / 53 |
| Jackson | 45 / 3 / 3 / 3 | 37 / 12 / 8 / 9 | 55 / 15 / 11 / 11 | 57 / 15 / 8 / 8 | 60 / 17 / 11 / 9 | 44 / 10 / 4 / 5 | 298 / 72 / 45 / 45 |
| Colorado | 43 / 9 / 7 / 7 | 46 / 15 / 6 / 7 | 70 / 5 / 2 / 2 | 61 / 15 / 8 / 8 | 64 / 5 / 4 / 3 | 64 / 17 / 6 / 6 | 348 / 66 / 33 / 33 |
| All | 120 / 33 / 12 / 21 | 110 / 51 / 12 / 26 | 160 / 37 / 13 / 23 | 151 / 51 / 14 / 27 | 156 / 29 / 11 / 17 | 139 / 43 / 7 / 17 | 836 / 244 / 69 / 131 |

No cell is dropped, and all six winters count in both windows. Six place windows a window were lost to NBM. N 1.00"+: 277 rows, 5 warned (days 1 to 2); 498, 26 warned (days 3 to 5). Without Phillips Bench and Tower: 468 rows, 88 warned in
50 blocks (days 1 to 2); 530, 152 warned in 59 blocks (days 3 to 5).

**What it can see (invented reports on the real forecasts, changed rules; 400 tries a line, 400 redraws a try).** True effect: what fell is N times (E/N) to that power, so 0 is no warning and 0.5 is halfway to the ensembles. "Too thin" never came up.
| Days | Scatter (log sd) | True effect | They warn | No useful warning | Not decided | Lift, typical (middle 80%) |
|---|---|---|---|---|---|---|
| 1 to 2 | 0.50 / 0.65 | 0 | 2 / 1% | 62 / 44% | 36 / 55% | 1.00 (0.91 to 1.09) / 0.99 (0.89 to 1.12) |
| | | 0.25 | 38 / 24% | 6 / 6% | 56 / 71% | 1.12 (1.03 to 1.22) / 1.12 (0.99 to 1.26) |
| | | 0.5 | 91 / 74% | 0 / 0% | 9 / 25% | 1.25 (1.15 to 1.37) / 1.25 (1.12 to 1.41) |
| 3 to 5 | 0.65 / 0.85 | 0 | 1 / 1% | 43 / 28% | 56 / 71% | 0.99 (0.90 to 1.09) / 0.99 (0.85 to 1.13) |
| | | 0.25 | 23 / 10% | 5 / 4% | 72 / 86% | 1.12 (1.01 to 1.23) / 1.10 (0.96 to 1.28) |
| | | 0.5 | 76 / 43% | 0 / 0% | 24 / 57% | 1.25 (1.13 to 1.38) / 1.24 (1.08 to 1.42) |

So a warning worth about half the gap is likely to be found at days 1 to 2, and at days 3 to 5 only if the scatter is at its narrower width. One worth a quarter of the gap would most likely read "not decided". With no effect, "they warn" came up in
1 to 2% of tries. The trial invents no winter-to-winter NBM bias and no timing error, so it can't show what those would do.
**One slip:** the first draft of `power` built its invented reports on the real one-winter-out factors, so its no-effect lines carried a faint trace of real results by winter. It now uses one factor a place and era. No rule was changed because of it.

**Built in** `pipeline/bigday_ens.py`: `counts`, `power` and `score`, which refuses without `--reviewed`. Tests: `pipeline/test_bigday_ens.py`, invented data.
**Order of work:** (1) these rules and the code reviewed; (2) one run; (3) the reading, `research/backtest.md`, "Do the ensembles warn of big days?". One PR, one builder and one reviewer on different models.
**Done Dec 22:** scored at 9cbcd8a. They warn, both windows; halfway number not shown closer at days 1 to 2, so only the odds or the high end may be touched.

### Carry-over to NBM snow at Alta (rules fixed Dec 23 2026, before any number below was computed)
**Why.** The test above used NBM's 6 h water. In NBM v5 (live now) that water runs about a third dry at Alta (0.65 of the gauge, against about level in v4), so its flag can't be computed live. NBM's snowfall is its own field, not worked out from that water, and it is what
the brief shows. **Gate:** whether Alta's brief gets the warning line Aybars approved on Dec 23. **What this is:** the same storms as the test above, whose water result was known when these rules were written. So it checks that the live form
still works. It is not new evidence that the ensembles warn.

**Rows.** Alta only, six winters. **Days 1 to 2:** the two Collins rows dated D+1 and D+2 for the 00z run of D, 11z D+1 to 11z D+3, which the resort reports on the mornings of D+2 and D+3. Days 3 to 5 (rows D+3 to D+5) is a description for the log only.
- **N:** NBM's own snowfall (`research-data` `blend/asnow/`, 06z run of D, site CLN), inches, **uncorrected**: 1 h periods to f036 and 6 h periods after, split by hours onto 11z to 11z. A missing period drops the row and is counted.
- **Y:** Collins `new_snow`, inches, both mornings. A missing one drops the row.
- **E:** the plain mean of the two family means' water, times one factor per era: total Collins snow over total raw ensemble water, all that era's rows, whatever their size.

**In the test:** N 3" to under 12". **Warned:** E at least 1.25 N. **Not warned:** the rest, compared within the same half (N under or over 6") and weighted to the warned rows' mix as above; a half with under 5 unwarned rows is dropped and counted.
- **Lift:** as above. **Big misses:** the share with Y at least 1.5 N and at least 4" above it, warned minus not warned.
- **Ranges:** 95%, whole 10-day blocks of issue days (counted from the winter's first row) redrawn within each winter, 10,000 times, seed 20261225, E's factor refitted and rows re-sorted each time.

**Reading.** **HOLDS:** lift 1.10 or more with its range wholly above 1, the big-miss gap above 0 as a point value, and warned rows in 20 or more blocks. Anything else: **DOES NOT CARRY OVER**, and the brief shows nothing.

**Printed beside, no verdict:** N also corrected by its own era factor; the three newest winters; how often it is warned; days 3 to 5.

**If it holds.** The line's two shares are the test's big-miss shares, warned and not warned (weighted), each to the nearest 1 in 10. The live factor is the newest era's.
**Changed after the result (Dec 23, after review):** it held, but the two shares are not quoted, and the line stays out of the brief until Aybars decides. They rest on winters when NBM's snow ran far too low; the last two winters alone do not show the gap (item 7).

**Built in** `pipeline/bigday_ens.py carry`; tests in `pipeline/test_bigday_ens.py`. One run.
**Done Dec 23:** run at 3c127df. HOLDS (`research/backtest.md`, same section, item 7). **Live** (`pipeline/bigday_flag.py`): both sides are read 6 am to 6 am MT, two hours later than here, because NBM's stored days run that way.

## 18. RRFS and HRRR at the resorts this fall, against the snow gauges (rules fixed Dec 23 2026, before any fall value at the resorts was set beside a gauge)
**Why.** Aybars asked for the fall's runs at Copper, A-Basin and Winter Park themselves (`DECISIONS.md`, Dec 22), and nobody was to grade them before
these rules. **Gate:** the Jan 3 review of whether to keep, narrow or drop short-range models (`TODO.md`). What this can add there is one thing: whether
either model's amounts ran clearly wet or dry at his hills, so that a number read off it is not taken at face value.

**It cannot name the closer model, whatever it shows.** One fall is one season, and `ROADMAP.md` §3 asks for three before a model comparison counts; §6 asks for 20
non-tied storm blocks. On the 71 dates Oct 2 to Dec 11 some gauge had 0.1"+ on 39, in 17 runs of wet days. NBM is not here (our stored NBM starts Dec 13), so
nothing below says short range beats or trails it; §10 has HRRR against NBM. A pull of fall NBM is not proposed: it would meet the same few storms.

**Seen before these rules.** Gauge totals and wet-day counts for the fall; that every run is saved. The scorecard has printed RRFS and HRRR water errors at the
*plume* sites since Nov 26, so the plume-site pairs below (Loveland Basin, Berthoud Summit) are not blind for those days. No fall error at a resort point was computed or read.

**Pairs: one gauge, one saved point, within 2.5 km (`CO_LOCATED_KM`).** A forecast is set beside its own gauge only, never beside the mean of two gauges.
| Gauge | Read at | Apart |
|---|---|---|
| Copper Mountain | Copper, resort point | 2.1 km |
| Grizzly Peak | A-Basin, resort point | 2.2 km |
| Loveland Basin | A-Basin, plume site | 1.5 km |
| Berthoud Summit | Winter Park, plume site | 0.9 km |

**Winter Park's resort point is not graded:** its only gauge is 9.0 km away, at Berthoud Pass. Its fall runs are saved and stay unread here.

- **Forecast:** water. RRFS = the mean of the control and every listed member; HRRR = its one run. **Main read: the night-before run** (the 18z of D-1); the
  morning-of run (06z of D) is printed beside it and decides nothing. Run choice, windows and no-row rules are the scorecard's (`score_forecasts.py` header, "RRFS rows"),
  for runs of Oct 1 to Dec 10: night-before days Oct 2 to Dec 11, morning-of Oct 2 to Dec 10 (Oct 1 is left out: the gauges reset to zero for the new water year).
- **Truth:** SNOTEL daily water (NRCS `PREC`), D's value = `PREC[D] − PREC[D−1]`: NRCS labels a daily reading by the day it ends, so this is
  `backtest_score.snotel_water`'s day, midnight to midnight PST, the 08Z the save holds. Fetched once and stored with its date beside the results. A day with either reading
  missing, or a raw drop of more than 0.10" (§6), is left out for both models at that pair and counted; a smaller drop is 0.
  The drop is checked on the raw readings (`snotel_water` hides it), and every water value is rounded to 0.01" before it meets a threshold.
- **A day counts for both models or neither** at a pair. No fill, no weighting.

**The reading: did a model run wet or dry?** Night-before run only. Per model, **the ratio** = its water ÷ gauge water, each summed over all counted days (dry ones included) and all four pairs.
- **Ran wet:** the ratio is 1.33 or more, and still is with one storm taken out: the one with the largest forecast minus gauge, summed over the four pairs, for that model.
- **Ran dry:** the ratio is 0.75 or less, and still is without the storm with the largest gauge minus forecast. In a tie the earlier storm goes.
- **Neither shown:** anything else. Never worded as "about right" or "unbiased".
- *Storm* here: a run of consecutive dates on which any of the four gauges, or either model's night-before run at any pair's point, had 0.1"+. The same storms for both models. A pair's
  day that was left out of the sums doesn't mark its date.
- Why a third: the gauges read in 0.1" steps and miss some windblown snow, which alone makes a model look wet. A smaller lean could be the gauge, so it gets no label.
- **How sharp it is** (invented falls the size of this one, 4,000 per case, at low, middle and high day-to-day noise: 0.5, 0.9 and 1.3 in the log of a day's amount, assumed, about two thirds of it shared by the gauges): a model with no lean is called wet
  0, 1 and 2% of the time and dry 0, 4 and 14%. One that runs 1.5 times wet is called wet 70, 41 and 26%, one at twice the gauge 100, 93 and 68%. So "neither shown" does not clear a
  model, and a dry label is weaker than a wet one.

**What a label can do.** One line at the Jan 3 review: "this fall <model>'s water ran about X times the gauges, over the four pairs". A change to how a brief reads that model's amounts
is proposed only if the winter days, Dec 12 to Jan 1, earn the same label by the same rule (same pairs, same night-before run; checked Jan 2, only if
there is a label; the gauges fetched one by one as here, since the ledger averages A-Basin's two); Aybars decides. No rule
card, no model weight, no correction factor, and nothing about snow inches: this is water. Neither shown changes nothing.

**Printed beside, no label, no verdict.**
1. Per model, pair and run (night-before, morning-of): days, wet days (gauge 0.1"+), both totals. The night-before totals also split at RRFS going operational: days to Nov 3, and from
   Nov 4 (the first whose night-before run, 18z Nov 3, is operational).
2. Every day a gauge had 0.3"+, one line each: gauge, RRFS, HRRR. Picked by what fell, so it shows misses and not false alarms; the page says so. Beside it, the days
   either model said 0.3"+ and the gauge had under 0.1".

**The live scorecard stays as it is.** Its resort rows keep starting with runs of Dec 11 (`RESORT_FIRST_RUN`); the fall is read once, on its own page, and never added to those rows.

**Order of work.** (1) A short script that reads the save and the gauges, tested on invented data: a planted wet model is labelled, one wet through a single storm is not,
swapping the models swaps the labels, a missing day drops for both. (2) It first prints counts only (days, storms, days left out). (3) One run, one reading in `research/backtest.md`, before Jan 3.
One PR, one builder and one reviewer on different models.

## 19. Why does Steamboat's summit get more than we call? (causes, reading sheet and tests fixed Dec 24 2026, before the Dec 22 and 23 reports were read here; revised the same day after review)
**Why (Aybars: a definite priority).** At the summit stake (site STORM, 10,384 ft) we called 5" and 9" fell (Dec 16), and 8" and 19" fell (Dec 15 to 17 together). On Dec 12, logged as history, 13" fell on a
call of 5 to 9". **Gate:** whether a Steamboat summit number should sit further above NBM, and for what reason. Next use: the next Steamboat call.

**This is 3 or 4 storms, all but the last picked because they beat the call. The sheet describes them. It can't find a cause.**

**What was known when this was written.** Everything on the sheet for Dec 12 to 17, and §9's Steamboat results. **The fourth case is not fully blind:** the coordinating session knew that all of Monday Dec 21's calls landed inside their ranges (Steamboat's: 6", range 3
to 11"), so more than 11" is ruled out. **And the Dec 22 and 23 summit amounts were already on `main`,** in `live/colorado-2026-12-22.md`, used here for its Dec 21 forecasts. The writer, and the reviser after review, report not opening them. The reviewer saw
them in a search, and didn't use or repeat them (PR 193, comment 8020326059). So the reading rules below may change only for a stated reason, never to fit. The Dec 21 brief also gave no new snow that morning and 0.0" at Tower by 5 pm, 12
hours into the Dec 22 report. Copper's 5" on Dec 22 was seen too.

### Where each number is for
| Source | Height it stands for | Against the stake |
|---|---|---|
| NBM | 10,447 ft, a 2.5 km cell at Storm Peak Lab | 130 ft low |
| HRRR / RRFS | about 9,757 ft (nearest 3 km cell, HRRR's terrain) / 9,566 ft (Utah chart) | 820 / 1,010 ft low |
| NWS grid | 9,728 ft (Grand Junction) | 850 ft low |
| Raw ECMWF / AIFS ensembles (flow lane) | 8,650 / 8,215 ft, a 25 km cell | about 2,000 ft low |
| Utah ensemble chart | drawn for Storm Peak Lab; the height it is scaled to is not stated | not known |
| Mid-mountain stake, the resort's headline | about 9,080 ft | 1,500 ft low |
| Tower gauge (water) | 10,610 ft, on Buffalo Pass, 10 km from the forecast point | same height, another place |

The NWS and short-range numbers are for lower ground, but NBM, which anchors our call, is already near stake height. If it behaves like mid-mountain, height isn't why.

### Causes to test
| | Cause | We'd see | Against it | Seen so far (description) | Past winters |
|---|---|---|---|---|---|
| a | **Stake gap.** The summit gets more than mid-mountain, and we forecast something nearer mid | Mid lands on the forecast, summit well over | Mid beats the forecast too, or the gap comes and goes | Summit over mid 1.44, 1.6, 1.45, 1.8 times, then under it (2" against 3"). But mid also beat NBM by 1.25 to 5 times on the three big mornings. Dec 22: 4" at both. Dec 23: 3" against 2". Together 1.17 times, and mid 1.3 times NBM | **Not with what we have.** Test 2 if the summit record is shared |
| b | **Too little water** in the models | Gauge water well over forecast water, at usual ratios | Water matches | Tower 0.6, 0.4, 0.6" against NBM's 0.32, 0.10, 0.23". In past winters Tower ran about 1.2 times NBM's water when it said 0.10 to 0.50" (142 days). Dec 22 and 23: Tower read 0.0" both mornings against NBM's 0.19"; the pillow rose 0.1" | Tower only, already printed (`research-data` `blend/score/results/per_gauge.md`); its place mismatch can't be removed |
| c | **Too little snow per inch of water** | Water matches, inches don't | Forecast ratio is at or over what fell | NBM's own ratio was 16, 11, 17. Summit inches over Tower water: 22, 20, 15. Dec 12 and 15 lean this way, Dec 16 the other. Dec 22 and 23: NBM's ratio was 24 at the call (4.6" on 0.19"); 7" fell with no water Tower could read | No: no water is measured at either stake |
| d | **Wind piles snow on the summit stake** | Biggest summit to mid gap on the windiest mornings; summit "new snow" with none at mid | A big gap on a calm morning | Dec 15 was the calmest big morning (15 mph average, gusts to 29) and still 1.45 times. Joel calls the stake "always wind-affected". Dec 22: no gap, at 12 to 19 mph while it snowed (24 / 61 for the day, before the front). Dec 23: 1.5 times, 1", on the calmest morning of the seven (11 / 22) | Test 2, as a description |
| e | **Hours don't line up** | A burst near 5 am, or snow split across two reports | Burst well inside one report | Dec 16: 8.5 of 9" fell after close, burst forecast 8 pm to 1 am. An hour's shift (NBM is read 6 to 6) changes little there. Dec 22: all 4" after close, about 9 to 11 pm. Dec 23: 2 of 3" in lift hours. No burst near 5 am | §9 matched hours exactly; no Steamboat low showed next morning |
| f | **Northwest flow** does better here than models think | NBM low in that flow, by more than in others | Same miss in every flow | By the whole-day 700 mb wind only Dec 15 was northwest (288 degrees). Dec 12, 14, 16, 17 were 262, 280 (just under), 278, 275: west. Our notes call them all northwest. Dec 22: 240, a day that turned from 213 to 338. Dec 23: 310 and light (8 kt): northwest, 3" and 2" on NBM's 0.2" | **Yes, at mid-mountain: Test 1** |
| g | **Our own weighing** trims toward the low source | Our number under the average of the sources | Our number over them, and still low | Dec 16: 6" trimmed to 5" for the RRFS and NBM, so 1" of the 4" miss. We were over NBM every time. Dec 21: 8" trimmed to 6" as NBM fell; 7" fell | No: our calls start this winter |
| h | **Chance and picking** | No lean once days are picked by the forecast | A lean that lasts on forecast-picked days | §9: when NBM said 6 to 12", mid-mountain got 0.77 of it, typically; at 3 to 6", 0.74, and one morning in ten beat 1.84 times | Tests 1 and 2 are built this way |
| i | **A wave the newest runs dropped** | Older runs had it | No run had it | Dec 15: the 06z Dec 14 RRFS had 4.0" (0.22" water) for that report, the 12z run 2.3", NBM 1.1". Dec 23: the Utah chart's ECMWF mean had 3.2" at the call, 1.0" a day later; NBM 2.3 to 3.3" a week out, 0.2" the morning before; 3" fell | Not proposed: needs run-to-run archives |
| j | **How snow is measured.** Boards read twice a day settle less than one 24 h read, and a model's sum differs again | Gap grows with the number of reads | Same gap on one-read mornings | 6" of the 8" on Dec 15 was since close, so it was read twice; Dec 16 nearly all in one read and the gap was larger. Dec 22: one read, no gap. Dec 23: two reads, 3" against 2" | No: the split isn't in any archive we have |
| k | **NBM changed.** v4 was tested, v5 is live. v5's water runs about a third dry at Alta (§17) | v5 low on forecast-picked days here | v5 level | Not looked at | No past winter has v5. Test 2's live read |

**The base-depth jump is not evidence of drifting.** Summit base went 36, 50, 32" on Dec 18 to 20 with no new snow, but mid-mountain's went 21, 35, 19" the same days,
while OpenSnow showed 20" for mid on Dec 19. Both rose 14 or 15" and fell back together: a page error by the look of it, not wind on one stake.

**Can't be told apart with this data.** a, d and j: each lifts the summit over mid, and nobody measures water there. b, c and k: gauge water is 10 km away, reads in 0.1" steps and wobbles by 0.1 to 0.3" in a day. f and h: four storms, picked. Only i, e and g can be judged storm by storm.

### Reading sheet
Forecasts are the ones the scan had, or could have had, the morning before, for the 24 h to that morning's report (HRRR was not read then). Dec 15 had no call of its own; the window call from Dec 13 (8" for Dec 15 to 17) had NBM at 5.2".
| Report morning | Dec 12 | Dec 14 | Dec 15 | Dec 16 | Dec 17 | Dec 22 | Dec 23 |
|---|---|---|---|---|---|---|---|
| Our call, summit (most likely) | 5–9 (none) | 2–5 (none) | none | 3–8 (5) | none | 3–11 (6), both mornings | same call |
| NBM, snow / water | 5.2 / 0.32 * | 2.4 / 0.19 | 1.1 / 0.10 | 4.0 / 0.23 | 0.0 / 0.00 | 3.9 / 0.19 | 0.2 / 0.04 |
| RRFS 12z, Utah chart, snow / water | not saved | 3.3 / 0.19 † | 2.0 / 0.12 | 3.6 / 0.23 | 0.8 / 0.06 | 3.1 / 0.17 | 0.7 / 0.05 |
| HRRR 12z, snow / water | 4.7 / 0.28 | 3.1 / 0.19 | 1.8 / 0.11 | 4.4 / 0.28 | 0.3 / 0.02 | 6.6 / 0.42 | 0.4 / 0.02 |
| Utah ensemble chart, ECMWF / GEFS mean ‡ | 7.6 / 3.0 | 3.8 / 2.0 | 2.9 / 1.3 | 5.8 / 3.4 | 0.8 / 0.3 | 4.9 / 3.9 | 1.0 / 0.8 |
| NWS | 4–6 (text, all mountains) | under 3 (text, Park Range) | none noted | 2–4 (text) | none noted | 4.5 grid; text 6–11 for both mornings | 0.3 grid |
| OpenSnow page | 4–8 | not kept | not kept | 5–9 (read Dec 14) | not kept | not kept by morning | not kept by morning |
| 700 mb wind forecast § | not saved | 270° | 281° | 274° | 265° | 232° | 314°, light |
| **Summit** | **13** | **4** | **8** (6 since close) | **9** (8.5) | **2** | **4** (4) | **3** (1) |
| **Mid-mountain** | **9** | **2.5** | **5.5** (3.5) | **5** (5) | **3** | **4** (4) | **2** (1) |
| Tower water, 5 am to 5 am | 0.6 | 0.3 | 0.4 | 0.6 | 0.1 | 0.0 ¶ | 0.0 |
| 700 mb wind that happened | 262° | 280° | 288° | 278° | 275° | 240°, turning ‖ | 310°, light |
| Storm Peak wind, average / top gust, mph | 21 / 49 | 19 / 35 | 15 / 29 | 20 / 52 | 15 / 25 | 24 / 61 ‖ | 11 / 22 |
| **A:** mid ÷ NBM | 1.7 | 1.0 | 5.0 | 1.25 | – | 1.0 | 10 (NBM said 0.2") |
| **B:** summit ÷ mid | 1.44 | 1.6 | 1.45 | 1.8 | 0.7 | 1.0 | 1.5 |
| **C:** Tower water ÷ NBM water | 1.9 | 1.6 | 4 | 2.6 | – | 0 | 0 |
| Summit inches ÷ Tower water | 22 | 13 | 20 | 15 | – | – (no water read) | – (no water read) |
| **Reading rules below, dry run** | water | no repeat | water | stake gap | no repeat | read with Dec 23, below: models low at mid too, water or ratio can't be told | same reading |

\* NBM's 1 pm run, 30 minutes after the call was logged; the brief quoted no NBM number. † NOAA files, mean of six members; no Utah chart was saved. ‡ Pixel readings, unverified,
of the newest chart out that morning (00z Dec 11, 00z Dec 13 twice, 12z Dec 14, 00z Dec 16, 00z Dec 21, 00z Dec 22); the briefs read some by eye and differ by an inch or two. § ECMWF ensemble, §12's log method, from the newest run in hand at 5 am MST the day before. Sources: `live/forecasts.csv`, `live/reported.csv`, `live/colorado-2026-12-12.md` and `-22.md`, `runs-2026-27` (`runs/nbm`, `runs/nws`, `runs/ecmwf_ifs025_ensemble`,
`rrfs/`, `utah/storm-fam/`), NRCS hourly for Tower (fetched Dec 24), `summit-wind` (`wind/2026-12.csv`), Open-Meteo for the wind that happened (as §12). Ratios are mine, from rounded numbers.
¶ Tower's running total read 0.1" lower at 5 am Dec 22 than at 5 am Dec 21, and the same on Dec 23. It can't fall, so both are entered as 0.0". The snow pillow beside it rose 0.1", then nothing, and the depth went 35, 37, 37". The gauge swung up 0.2 to 0.3" each afternoon and back each night. The live file's morning note also had 0.0" for Dec 22. Fetched again Dec 24, to 9 pm Dec 23; NRCS's hourly clock is Pacific time, so 5 am here is its 4:00, which gives all five filled cells.
‖ Dec 22's day holds the front. The 700 mb wind went from 213° to 338°; Storm Peak blew 30 to 35 mph from 5 am to 3 pm Monday, then 12 to 19 mph, gusts under 30, from 5 pm on, when all 4" fell. Storm Peak wind from 2 pm Dec 21 on was read Dec 24 from the NOAA hourly files `summit-wind` saves, every third hour as it does, before the branch had them: ten of the thirteen from NOAA's two-day folder, not its archive.
**Dec 23 as it looked at the Dec 21 call:** NBM 0.7" / 0.00 (16z run), Utah chart 3.2 / 1.6, NWS grid 0.5".

**What the filled columns say.** A and B were both over 1 on Dec 12, 15 and 16. The stake gap alone turns NBM's 4.0" on Dec 16 into about 7", not 9". On Dec 15 most of the miss was NBM missing the wave, at mid-mountain as well.

**How Dec 22 and 23 get read, fixed now.** Fill the blanks, then add the two mornings together. **NBM is what it said at the call: 3.9 + 0.7 = 4.6", water 0.19" (16z run, Dec 21).** The call was one number for both mornings, logged that day with NBM's 4.6" beside it
(`live/forecasts.csv`), so 4.6" is what we did or didn't go far enough above. It also makes "it repeated" harder to say. If the morning-before sum (3.9 + 0.2 = 4.1", water 0.23") lands on another answer, a second line says so; the first stands. First match wins, ratios unrounded.
1. Summit report missing on either morning: **can't say.**
2. Summit 2" or less over NBM: **no repeat.** Say so first.
3. Mid missing on a morning, or under 2" in all: it repeated, **can't say why.**
4. A over 1.25: models low at mid too. C at 1.5 or more fits **water** (b, k or i); under 1.5, **ratio** (c). Tower missing on a day, or under 0.2" in all: can't say which.
5. A from 0.75 to 1.25, both ends in, and B at 1.25 or more: fits a **stake gap** (a, d or j).
6. Anything else: fits none of them.

After review only these changed: which NBM, the "can't say" answers, and who owns a value on a line (Dec 16's A is exactly 1.25). Whatever it says, it is one more storm on a list of four. It passes or closes nothing.

**Dec 22 and 23, read Dec 24. One more storm on a list of four; it closes nothing.** Together: summit 4 + 3 = 7", mid-mountain 4 + 2 = 6", Tower 0.0", against NBM's 4.6" on 0.19" of water at the call. Our call was 6" (3 to 11").
- **Step 1:** both summit reports are in. **Step 2:** summit over NBM, 7 − 4.6 = 2.4", more than 2", so not "no repeat". **Step 3:** mid-mountain reported both mornings, 6" in all. **Step 4:** A = 6 ÷ 4.6 = 1.30, over 1.25: **the models were low at mid-mountain too.** C = 0.0 ÷ 0.19 = 0, but Tower read under 0.2" in all, so **water or ratio: can't say which.** Steps 5 and 6 aren't reached; B = 7 ÷ 6 = 1.17, for the record.
- **Second line, the morning-before NBM (4.1" on 0.23"):** 2.9" over, A = 1.46, Tower the same. The same answer.
- **How firm: not very.** Each stake reports whole inches. One inch less at the summit (6") is 1.4" over NBM: "no repeat". One inch less at mid-mountain (5") makes A 1.09 and B 1.4: "stake gap". The summit was 1.5 times NBM, against 2.3 to 7.3 times on Dec 12, 15 and 16. It was 1" over our own number and inside our range. Dec 22 alone was no repeat (summit 4", mid 4", NBM 3.9"). The miss was Dec 23: 3" and 2" where NBM said 0.7" at the call and 0.2" the morning before, with no water the gauge could read, at about +4 to −7 °F at Tower.
- **Cause e, hours: not this time.** Dec 22's 4" all fell after the lifts closed (Tower's depth rose from 9 to 11 pm). On Dec 23, 2 of the summit's 3" fell in lift hours. Nothing sat near 5 am. **Cause g, our weighing: no net cost.** We went from 8" to 6" on Dec 21 as NBM fell from 6.4 to 4.6", and 7" fell: 1" too high became 1" too low. We were over NBM again, and nearer than it. **Cause i, a dropped wave: in part, Dec 23 only.** The ECMWF mean on the Utah chart had 3.2" for that morning at the call and 1.0" a day later. NBM had 2.3 to 3.3" for it on Dec 14 and 15, a week out, then less each day: 1.6" at most on Dec 18, 0.8" on Dec 21, 0.4" on Dec 22 (every saved run, `runs/nbm`). One morning, 3" at stake, a week-old number: it fits i and shows nothing.

### Is there a summit record?
- **One winter, locked.** "Steamboat Ski Resort Snow Data" (A. G. Hallar, NSF NCAR Earth Observing Laboratory, doi 10.26023/R7A0-6Y6B-QQ13): daily snowfall and base depth at **mid-mountain and summit**, Oct 1 2024 to May 1 2025. The catalog page says it needs a
  password; the archive's note (read only as a search result) calls it proprietary, not to be shared beyond the S2noCliME science team. **Not downloaded, and not to be used without a yes** from its author or the resort.
- **Nothing longer found in public** (six searches, Dec 24). The resort's page and OpenSnow's history are mid-mountain. News and Joel's posts give summit numbers on big days only: picked by what fell, so not used.
- **The gap in past winters: one number.** By Mar 23 2023 the resort had 507" at the summit and 401.5" at mid-mountain, 1.26 times (Denver Gazette). One season-to-date total doesn't show a usual gap, or the gap on big days. Tower usually beats the ski area and town in La Niña winters, as a
  percent of normal, and in 2007-08 that was reversed ([Colton et al., abstract](https://ams.confex.com/ams/13MontMet17AP/webprogram/Paper141298.html)). That is Tower, not the summit stake.
- **So past winters say nothing yet, either way, about the summit against NBM.** §9's 0.75 (typical day, mid over NBM) can't be multiplied by 1.26 (a season's total) to get there: different days, different winters.

### Test 1: does northwest flow make NBM miss low at Steamboat? (past winters, mid-mountain)
**Run Dec 24: not shown.** Reading: `research/backtest.md`, "Does northwest flow make NBM miss low at Steamboat?". The rules below are as fixed before the run.

**Why this one.** "The summit stake runs high in northwest flow" is written beside several December calls as a reason to stay above NBM. Nobody has checked it here.
- **Rows:** report mornings Nov 15 to Apr 15, 2022-23 to 2025-26, **picked because NBM's 06z run the day before said 1"+** for the report's 24 h, 5 am to 5 am. Report = the private mid-mountain record, reported mornings only. NBM and wind are read at STORM.
- **Claim days:** 24 h mean 700 mb wind from 280 to 340 degrees (§12's northwest, not fitted to December). **Other days:** the rest. Winds are what happened, not a forecast (§12's limit).
- **Number:** §12's index: inches that fell on claim days, over what would have fallen had NBM missed as it does on other-flow days with a similar call (its bands and joining rule). 90% range: §9's method, 10,000 redraws, here of whole storms (§12's), seed 20261224.
- **Outcomes, first match wins.** *Too thin:* under 40 claim days or 20 claim storms, or under 20 other-flow storms. *No:* range tops out under 1.10. *Yes:* range wholly above 1.00; §9's season check (10+ claim days from 3+ storms count; three must; none under 1.00); more than half of §12's
  storm votes; at NBM 3"+ not under 1.00; and 1.10"+ fell per inch called on claim days. *Different, no use:* all but the last: NBM is merely less high in that flow. *Not shown:* anything else.
- **§12's less-used-winters check is left out:** 2021-22 is an older NBM, and 2022-23 has enough claim days (18 in 12 storms) to block a yes in the season check.
- **What each changes.** *Yes:* a shadow number at **mid-mountain** (NBM times what fell per inch called), scored beside the live rows, on mornings *forecast* northwest: 280 to 340 degrees by the sheet's wind row (§). Never a rule, and nothing for the summit. *No* or
  *Different, no use:* a brief that gives northwest flow as a reason adds "tested at mid-mountain and not found; unknown at the summit". It may still give it for the summit. *Not shown* or *Too thin:* the brief says it is untested.
- **Counts (days / storms; no amount read):**

| | 2022-23 | 2023-24 | 2024-25 | 2025-26 | All |
|---|---|---|---|---|---|
| NBM 1"+, northwest | 18 / 12 | 18 / 14 | 25 / 14 | 11 / 10 | **72 / 50** |
| NBM 1"+, other | 63 / 24 | 43 / 18 | 41 / 17 | 34 / 19 | **181 / 78** |
| NBM 3"+, northwest | 15 / 11 | 11 / 10 | 18 / 11 | 8 / 8 | 52 / 40 |
| NBM 3"+, other | 43 / 21 | 29 / 15 | 30 / 16 | 24 / 16 | 126 / 68 |

Enough to run. A storm with both flows counts in both rows. **Even a yes would not explain Dec 12 or 16:** those winds averaged west. **Likely result,** given §9's 0.75: "different, no use" or "no".

### Test 2: where does the summit land when NBM calls 3"+? (needs a summit record)
**Dropped Dec 26 2026 (Aybars), unread:** this winter is likely too thin for a verdict ("Counts" below), and one winter can't make a rule card.

The question we really have. **It can't be run today.** Two ways, never pooled: (i) the 2024-25 record, if its author or the resort says yes; (ii) this winter's log, from Dec 24 to Apr 15, read once on Apr 30 2027. Dec 12 to 23 is left out: it raised the question.
- **Rows:** NBM 3"+ for the next report. (i): the 06z run the day before. (ii): the newest run saved before the morning brief. **Number:** the median of summit ÷ NBM, 90% range as in Test 1, with mid ÷ NBM and total summit ÷ total mid on the same days beside it.
- **Outcomes.** *Too thin:* under 40 days or 20 storms; counts and the days listed, no verdict. *Low at the summit:* range wholly above 1.10. *Not low:* range tops out at 1.10 or under. *Not decided:* the rest.
- **What each changes.** *Low:* a shadow summit number, NBM times that median, scored on the next storms. One winter can't meet the three-season check, so no rule card. *Not low:* no multiplier, and December stands as storms, not a habit. *Not decided* or *Too thin:* nothing.
- **Beside it, no verdict:** summit ÷ mid by flow (Test 1's split) and by Storm Peak wind (under or over 20 mph average), for causes d and f.
- **Counts:** 2024-25 had 49 mornings in 20 storms with NBM at 3"+ (68 in 23 at 1"+; 24 in 14 at 6"+). **(i) is probably too thin already:** mid-mountain reported 48 of the 49, in 19 storms, under the bar of 20. This winter is likely to fall short too.

### What could change, and for whom
Steamboat day trips only, and nothing from this page: today's call stays the summit number with mid-mountain beside it, no multiplier. The most a result can do is add a shadow number, scored and not shown as our call, or change what a brief says about northwest flow.

**Rejected.** Tower as a stand-in for the summit stake: water, not inches, 10 km off, and in 2007-08 its usual relation to the ski area reversed. A factor from the December storms. A summit series made from mid-mountain.
**Counts from** `research/steamboat_counts.py` (counts only; Steamboat's 2022-23 wind is fetched, as `research-data` has none).
**Order of work.** (1) This page reviewed. (2) The Dec 22 and 23 blanks filled and read. (3) Test 1 as a claim in `pipeline/flow_claims.py`, with tests, one run, one reading. (4) Test 2: dropped Dec 26 2026.

## 20. Past RRFS snow with Utah's ratio, beside HRRR and NBM (rules fixed Dec 24 2026, before any of these forecasts was set beside a snow report)
**Why.** Aybars asked (Dec 24): "get the historical RRFS data for our corresponding locations and then apply the Utah SLR to it retroactively to do some type of back test of
inside-24-48 hours comparision". §11 asks the same question live and can't answer before March. **Gate:** two choices at or after the Jan 3 short-range review: whether a brief may quote the
Utah chart's inches as a next-day number before §11's look (day 1 reads the 12z run, which lands about 5 h into the 24 h, so it speaks for the afternoon look, not the morning brief: §11), and which snow number our own RRFS rows and the web app show, NOAA's or water times Utah's ratio.

**A description, whatever it shows.** One month of a 2024 test version and six weeks of this fall are not three seasons (`ROADMAP.md` §3): no rule card, no weight, no correction factor. **It changes nothing in §11**
(its members, looks and lines stand) or in §18's winter check, and reads no report after Dec 11, so neither is touched.

**What exists (checked Dec 24).**
- **RRFS.** Jan 8 to Feb 8 2024: NOAA's retrospective, one run, no members (`research-data` `rrfs_det/`). This fall: the control and five members (`runs-2026-27` `rrfs/`; parallel to Nov 3, operational after).
  Nothing in between.
- **Utah's ratio.** The model behind the charts is not public that we found. Their published formula (Veals et al. 2025, `pipeline/app_maps.py`) needs wind and temperature aloft, and matched the charts poorly:
  over 22 site-runs of Dec 15 to 21, 60 h snow was 0.62 to 1.31 times the chart's, lowest at Jackson, and its 6 h ratios hardly followed the chart's (correlation 0.2). The charts' own ratio barely moves: across 178 24 h
  stretches with 0.10"+ of water (verified charts at all seven chart sites, runs of Dec 14 to 23, hours 0 to 24 and 24 to 48), half were above 14.9 and 8 in 10 between 13.5 and 16.8.
- **So Utah's ratio here is one number per hill,** the median of those stretches: **Alta 16.3, Jackson 14.0, Steamboat 16.2, Arapahoe Basin 15.0, Copper 14.3.** Set from charts alone, no snow report. It can't
  follow a very cold storm, so this tests "RRFS water at about 15 to 1", close to the chart and not the chart.
- **Warm storms.** Those December days were cold; this fall was not. Of 41 fall day-1 site-days where water at these ratios said 3"+, 15 had RRFS's own snow at under 11 to 1, against none of 34 in 2024 (review of PR 196, Alta's 2024 days not counted).
  Counting wet snow or rain at 15 to 1 would blame the chart for something it may never show. So **where RRFS's own snow over the window is under 11 times its water, U takes RRFS's own snow** (both as the means defined below, never run by run). 11 is about the lowest the charts went
  (1 stretch in 10 at Jackson was under 11.3). Those rows then say nothing about Utah's ratio, and tie in pair 3; the page prints how many there are, and pairs 1 and 2 again without them, with no reading.

**Seen before these rules.** RRFS's 3"+ mornings and the big-day dates (6"+ reports) of both periods, for counting; 2024 RRFS and HRRR water against the Collins stake (`research/backtest.md`, §6's reading); fall RRFS and HRRR water, about 1.5 to 1.7 times
the Colorado gauges (§18). So U and H reading high in Colorado this fall would be no surprise. No RRFS snow number of either period was set beside a report.

**Members (inches over the report's own 24 h; same run hour for all; read at the resort).**
- **U** = RRFS water × the hill's ratio above, or R in a warm window (above). Water = the mean of the control and five members this fall, the one run in 2024. **R** = the mean of the same runs' own snowfall (ASNOW).
- **N** = NBM's ASNOW over exactly the window's hours, from its 1 h records. Day 2 at a 12Z report uses 1 h records to hour 36 and the two 6 h totals to hour 48, in both periods, because 2024 has no 1 h snow past hour 36;
  Alta's 2024 day 2 can't be built that way and has no N. **H** = HRRR's ASNOW, by run-total difference. **UN** = (U + N) / 2.
- NBM was version 4 in 2024 and is version 5 now, another reason the two periods are always printed apart.

**Windows.** E = the report hour, S = 24 h before it: 11Z at Alta (4 am MST), 12Z elsewhere (5 am MST).

| | 12Z report | 11Z report (Alta) |
|---|---|---|
| **Day 1** (0 to 24 h out) | 12z run at S, hours 0 to 24 | 06z run 5 h before S, hours 5 to 29 |
| **Day 2** (24 to 48 h out) | 12z run a day before S, hours 24 to 48 | the 12z run, hours 23 to 47 |

A missing run or hour drops the row for every member of that pair; never an older run. NOAA's 2024 set starts with the 12z run of Jan 8, so Jan 9 has no day 2, and no day 1 at Alta.

**Reports.** The resort's own morning number, private files, `estimated` = no only, exactly as §10 reads them: Alta; Jackson and Steamboat by their headline (not the Bowl or the summit §11 uses; Steamboat's is mid-mountain and the read point is near the summit, the same for every member); Arapahoe Basin; Copper.
Mornings: Jan 9 to Feb 9 2024 and Nov 2 to Dec 11 2026 (all on standard time). Winter Park, Snowmass and Targhee have no confirmed 5 am clock and are out.

**Which mornings, and votes: §11's rules.** **Pairs 1 and 2:** rows where U, N, H and the report exist and U, N or H says 3"+. **Pair 3:** rows where U, R and the report exist and U or R says 3"+, so that neither side picks the mornings; its storms are drawn from U and R alone. A storm = consecutive mornings in one region (Utah, Jackson, Colorado) on which any of those members
says 3"+ at any of its sites, drawn before incomplete rows are dropped and never across the two periods. One vote per storm and pair, the majority of its non-tied rows; closer = smaller absolute error, unrounded; an even split is no vote. The joined count makes all regions one.

**Pairs, each for day 1 and day 2.**
1. **UN against N: does adding Utah-style RRFS snow to NBM help?** The main one.
2. **U against N:** by itself?
3. **U against R:** does Utah's ratio beat NOAA's own RRFS snowfall?
Printed beside, no reading: H against N, U against H, 6"+ mornings, by region, the fall's control alone against its six-run mean.

**Reading, per pair and day.**
- **"Leaned to A":** 20+ votes, exact two-sided P under 0.025 (two days read), the joined count on the same side, and neither period's votes on the other side. That is 16 of 20, 19 of 25 or 22 of 30.
- **"Too few storms":** under 20 votes. **"Not shown":** anything else, never read as "no use" or "as good".
- Beside every line, for each period and both: rows, storms, votes, mean error, median absolute error, mean forecast and mean report.
- **What to expect.** RRFS's own snow said 3"+ at these sites in 32 region storms on day 1 (15 in 2024, 17 this fall; control run, Alta counted to 12Z) and 35 on day 2, 29 of them with an N; N and H add some, missing or estimated reports and ties remove some. If one side
  truly wins 6 storms in 10, 30 votes show it 1 time in 11; at 7 in 10, under half the time; at 8 in 10, 7 times in 8. So "not shown" is the likely answer unless the gap is large.

**What a reading can do; each is a proposal, Aybars decides.**
- Pair 1 or 2 leaned to N on day 1: a brief does not quote the Utah chart's inches as its next-day number before §11's look; its use for timing stands.
- Pair 1 leaned to UN on day 1: said at the review as a hint, and still no weight; §11 decides.
- Pair 3 leaned either way on day 1: the RRFS snow we show, in our rows and the app, uses that version (Utah's ratio with the same fall-back to RRFS's own snow in a warm window). Too few or not shown: it stays as it is.
- Day 2 is said beside each and changes nothing alone.

**New downloads: about 2 GB, stored as point values.** RRFS and HRRR 06z of 2024 for Alta; HRRR day 2 this fall; NBM hourly snow this fall (days 1 and 2) and day 2 of 2024 (not Alta). Everything else is stored.

**Order of work.** (1) These rules, reviewed. (2) The fetch and one script with tests on invented data: windows at both clocks; a missing hour or an estimated report drops the row for every member of the pair; a warm window makes U equal R and a tie in pair 3; a storm of win, tie, win is one
vote; no storm spans the two periods; the counts step prints no error. Pair, vote and storm code comes from `pipeline/utah_rrfs_score.py`. (3) Counts only: rows, storms, reports missing. (4) One run where the private files are, one reading in `research/backtest.md`.
**Done Dec 24:** script reviewed at 0ecf7665, then read once. Day 1: pair 1 leaned to UN, a hint and no weight; pairs 2 and 3 not shown. Day 2: none shown (`research/backtest.md`, "Past RRFS snow at Utah's ratio").

## 21. How far can the 15-day snow chart be trusted past day 8? (rules fixed Dec 24 2026, before any forecast past day 8 was set beside a gauge; revised the same evening after review, still before any)
**Why.** The app's "Snow for the next 15 days" (Alta/Snowbird and Jackson, `pipeline/app_radar.py`) was checked at days 6 to 8 only (`IMPROVE.md`, Dec 24), and its written read already leans on the back half: on Dec 24 it called January 2, day 9, "solid".
**Gate:** what that read, and the chart, may say about an amount, a day or a storm more than 8 days out. Next use: every update, first the Dec 30 to Jan 4 storms.

**Data.** §14's archives keep every member to 360 h, and ECMWF's AI ensemble since Jul 2025. Aybars approved the pull on Dec 24 (card, "Download six winters"): 00z runs of Nov 14 to Apr 2, six winters, European and American; the AI ensemble for 2025-26; all three for this fall.
Every run was there, no member blank (`research-data` `ensembles/daily/coverage.md`); its days 6 to 8 match §14's stored totals to 0.0001".

**Seen before the rules were fixed.** All that §14, §16 and §17 published, and the chart's own check at days 6 to 8 (its file's header): the same winters, so days 6 to 8 are a yardstick here, not a test. From the new pull, forecasts only: counts, and how widely the chart's average swings (below).

**Terms**
- **Day k** is the gauge's own day k after the run's date: Alta, the Collins stake, 11z to 11z; Jackson, Phillips Bench, 08z to 08z. So day 9 of a 00z run is the report ten mornings later. **Day 13 is the last whole one**; the chart's final 13 to 16 hours can't be tested.
- **Forecast:** each member's water at the grid cell the chart reads (the nearest one: 0.25 degrees for both European ensembles, 0.5 for the American), times a factor by the chart's own recipe: gauge total over forecast total, days 6 to 8, one per ensemble, place and era
  (§14's eras). No later day sets it. The chart weighs its ensembles alike, so the European and American count half each; the AI one has a single winter and is left out.
- **Usual:** the same dates, 30 days either side, in the other winters of the gauge's record, never the row's own (Alta: the 7 winters since 2019-20, because the file lists only snowy days before that; Jackson: 45).
- **Windows:** days 9 to 11 (**main**) and 11 to 13, with 6 to 8 beside them. Never pooled. A missing gauge day drops the window. All issue days count, dry ones too.
- **Ranges:** 95%, whole 10-day blocks of issue days (20-day for the totals) redrawn within each winter, both places together, 10,000 times, seed 20261225. Factors and usuals are held as they are.

**Five questions. The first is the verdict; the rest are supporting.**

| Question | Measured by | Words, first that fits |
|---|---|---|
| **1. How much of a departure from usual comes true?** If the chart says 2" more water than usual and this is 50%, count on 1" more | Slope of (gauge minus usual) on (chart's average minus usual), three-day totals, both places, each in units of its usual, each place and era's own average taken out of both, so a steady offset is not counted as knowledge | Range reaches 0 or less, or doesn't clear the average of the same slope against other winters' gauges: **No useful signal** if it tops out under 50%, else **No signal shown**. Clear of both: **Signal, overstated** if it tops out under 100%, else **Signal, not shown overstated** |
| **2. When the chart shows a big storm, does it come?** Big: 18" in three days at Alta, 12" at Jackson, water at 13.5 to 1. Shown: 25%+ of members, the two ensembles' shares averaged | How often it came, over usual, and over the share of members that had it | Under 20 blocks: **Counts only**. Range over usual above 1: **Means something**, else **Not shown to beat the calendar**. Then **less often** or **more often than said** if the range over the members' share is clear of 1 |
| **3. Can it name the day?** The day of 9 to 13 with the highest average, where that is 1.5+ times the average of the five; days 4 to 8 beside it | What fell that day over the average of its five days | Range not above 1: **No day shown**. Above 1 and the day got 1.5+ times an average one: **The day means something**. Else **A weak hint** |
| **4. Do its ranges hold?** "Possible" (10 to 90%) and "likely" (25 to 75%), days 1 to 13 and 9 to 13, read as `app/app.js` reads them | Share of gauge totals inside, ends included | **Too narrow / too wide:** 5+ points off the aim and the range clear of it. **About right:** the range within 10 points of the aim. Else **Not settled** |
| **5. Are its factors right?** (a) Past day 8. (b) At the cell it reads: its factors came from the four points around the gauge, but it reads one cell. (c) For the AI ensemble, which borrows the European's | (a) The factor days 9 to 13 need, over days 6 to 8's. (b) Water at the chart's cell over water at the gauge point, days 6 to 8, three newer winters. (c) AI water over regular European water, 2025-26. (b) and (c) use no gauge | Range within 0.90 to 1.10: **Holds**. 10%+ off and the range clear of 1: **Needs its own**. Else **Not settled** |

**Printed beside, no reading:** each place, each era, each ensemble alone and the chart's own factors (2023-26) for questions 1, 2 and 4; the same slope with every winter's forecasts set against another winter's gauge, which should be near 0; the average miss of the chart, of "usual", and of usual plus the part that came true
(fitted on the other five winters); said against came by share of members; how often the wettest day was the named one, against chance (only where some day of the five got 0.10"+); this fall's AI against European water, because both changed on May 12 2026 (AIFS ENS v2 and IFS cycle 50r1). If this fall is less than half as far from 1 as (c), or on the other side, it disagrees and no AI factor is proposed.

**What a result can do.** One proposal to Aybars: a line under the chart and in `pipeline/SCAN.md` "Next 15 days", and the factors. Fixed now:
- **Each window governs its own days.** 9 to 11's answers cover days 9 to 11 and 11 to 13's cover days 12 and 13. Days 14 and 15 are untested and get no more than 11 to 13 allows. Where 11 to 13 shows less than 9 to 11, the weaker answer never travels back nor the stronger one forward.
- **Which numbers are quoted.** The words come from the six winters. The numbers beside the chart are those with its own factors, which is what a reader sees, as long as question 5 leaves those factors alone; if it changes one, the six winters' numbers.
- **Signal:** the read gives the share that came true, to the nearest tenth, and an amount only as "about usual" plus that share. **No signal, either kind:** the read names no amount for those days and the chart says so there.
- **The day:** the read may name a day past day 8 only on "The day means something", and then says how often the named day was the wettest or next to it; otherwise a stretch ("around New Year's").
- **Big storms:** the line gives how often one came against usual, only on "Means something".
- **Ranges and factors:** "Too narrow" is said beside the range with the share that held. "Needs its own" changes that factor; nothing else does. The new one is the chart's factor over (b), times (a) from day 9 on, each only if it reads "Needs its own"; the AI's is the European's new one over (c).

**What it can see** (invented winters, 60 a line; `test_plume15.py tries`). Bold: how far the chart's average leaves usual, as a share of the full swing; on the real forecasts it is 0.49 at days 9 to 11 and 0.38 at 11 to 13.

| Bold / share of that which is real | Slope aimed at | Average slope found | No useful / no signal shown | Overstated | Not shown overstated |
|---|---|---|---|---|---|
| 0.35 / 0 | 0% | 0% | 95 / 3% | 2% | 0% |
| 0.35 / 0.10 | 29% | 26% | 38 / 32% | 18% | 12% |
| 0.35 / 0.20 | 57% | 54% | 3 / 17% | 37% | 43% |
| 0.35 / 0.35 (honest) | 100% | 88% | 0 / 2% | 13% | 85% |
| 0.50 / 0.35 | 70% | 66% | 0 / 2% | 37% | 62% |

So a half-real signal is found about 8 times in 10, a weak one (30%) 3 in 10, and one that knows nothing is called a signal 2 times in 100. A perfect ensemble of 82 scores about 88%, not 100%, because the average of 82 members wobbles by itself; the reader of the chart sees that wobble too, so it is left in. Over 160 tries the 95% range held the right answer 91% of the time, so read it as a little narrow; it ran about 48 points either side.
On the real gauges, noise around a flat average (no calendar, no knowledge) passed as a signal 8 to 10% of the time in the reviewer's tries, because "usual" sits on both sides of the slope; that is why a signal must also clear the other-winters slope. (The table was made without that second bar.)

**Weak spots.** Water, not inches: the chart's snow ratio adds doubt of its own. **The AI ensemble is a third of the chart and nothing here says how good it is late,** only how much water it puts out. The page's separate bar for each ensemble gets a held share and no reading.
Question 4's ranges are too narrow themselves: in the reviewer's invented winters they held the long-run share 76 to 91% of the time. The average misses reward a low number (a flat 0.8 of usual beats usual by 4 to 6%), so a small lead there means nothing.
American steps past 144 h are joined to 6 h before the days are cut, as §14 does. The factors are fitted on the same winters they are tried on, which is why each era's average is taken out of question 1; in question 2 it flatters "said" a little. Alta's usual rests on six other winters. 00z runs only, the chart also shows 12z.
The archive holds the American at 0.25 degrees; at the chart's half-degree points the two should agree closely, not checked past 240 h, where the archive's own source is half-degree. The European was coarser before Jun 2023 and changed again in May 2026. Phillips Bench is about 6 miles from the Bowl.

**Built in** `research/plume15.py`: `pull`; `counts` (sets no forecast beside its own days' gauge); `score`, which refuses without `--reviewed`. Tests: `pipeline/test_plume15.py`, invented data.
**Order of work:** (1) these rules and the code reviewed; (2) one run; (3) the reading, `research/backtest.md`, "The 15-day snow chart past day 8", reviewed. One PR, one builder and one reviewer on different models.
**Done Dec 24:** scored once at 66854c7. Past day 8 the chart's average amounts and big-storm odds held to day 13, on average over six winters; a named day is a lean; ranges about right; no factor changes (`research/backtest.md`, "The 15-day snow chart past day 8").
**Changed after the result, Dec 24, against question 5's own rule:** the European's factor is now the chart's over (b), the formula fixed above, at both places (Alta 3.05, Jackson 1.25), though (b) read "Not settled" and "Holds". The 10% line asked whether an error is big enough to act on;
here the error is a known mismatch of points (0.91 and 1.09, both ranges clear of 1) and costs nothing to remove. The American's (1.02, 1.00) stands: under 5% is left alone, a line drawn now.

## 22. Should an Alta storm total start from the middle of Utah's two lines as drawn, or raised to what Alta measures? (rules fixed Dec 24 2026, before any total in inches was set beside the stake)
**Why (Aybars, Dec 24: "Yeah that's a gap we need to figure out").** For January 2 our 15-day chart's European read 47" at Alta and Utah's own 24". A third of that was a wetter run on our side; the rest is water. **Gate:** the number an Alta storm total starts from, 3 to 9 mornings out.
Today that is the middle of Utah's American and European lines when they split (`playbook/model-trust.md`, "ECMWF and GEFS far apart"). Next use: the Dec 30 to Jan 4 storms.

**How Utah gets its lines.** Each model's raw water, spread over the terrain by a seasonal pattern of how rain and snow grow with height, the same for both models and with no correction described for either's habits ([Steenburgh, Sept 2024](https://wasatchweatherweenies.blogspot.com/2024/09/the-utah-snow-ensemble.html)), times its own snow ratio.
At Alta from Nov 17 to Dec 24: 1.66 times the raw water for the European and 1.67 for the American (33 runs of 00z, each 1.6 to 1.8), then a snow ratio of 13.6 and 14.9 (58 runs; 12.5 and 13.4 in November, 15.1 and 16.1 after Dec 10). `utah_level.py recipe`, forecasts only; `research-data` `utah-level/alta-fall2026.csv`.

**Seen before the rules were fixed.** From §14 and §21's data: 1.65 times the raw water is 0.58 of what the Collins stake caught for the European and 0.73 for the American, days 1 to 10, six winters (0.51 to 0.68 and 0.65 to 0.92 by winter); and the stake's snow over its water, 12.0 to 1 from December to March (8.7 to 15.1 by winter).
So on average Utah's middle holds about 0.78 of the snow. **Not seen:** any total in inches beside the stake, storm totals alone, or the middle outcome. Snow totals have a few very big ones, so a start can be low on average and still sit in the middle.

**What is compared.** Inches at the Collins stake (its 24 h board, the report we score at Alta), in the card's own windows: 3 mornings first due 3 to 7 mornings after the run's date, or 2 first due 3 to 8, the last 9 at most. 00z runs of Nov 14 to Apr 2, six winters (`ensembles/daily/`, the four points around the stake).
- **Utah's own start:** each family's average raw water times Utah's two numbers above, held fixed; then the middle of the two. A rebuild, not Utah's real past charts, which nobody kept.
- **Storm totals:** those where Utah's own start is 5" or more. Only these are used, to make the raise and to read it.
- **Raised:** that start times one number, the one with the smallest average miss on the storm totals of the **other five winters**. That puts the start at the middle outcome, which is what our "most likely" means (`playbook/method.md` §4).
- **Ranges:** 95%, whole 10-day blocks of issue days redrawn within each winter, 10,000 times, seed 20261226; the raise is held as it is. A missing stake day drops the total and is counted.

**One reading, first that fits**

| Words | When |
|---|---|
| **Leave it: Utah's own start is not shown low** | the range of (share of reports above it) reaches 50% |
| **Leave it: raising does not bring it to the middle** | the share above the raised start is not at least 5 points nearer 50%, or is nearer in fewer than 4 of the 6 winters |
| **Leave it: raised, it misses by as much** | its average miss is not smaller |
| **Raise it** | none of these |

**Which sizes the raise is for.** Utah's start at 5 to 10", 10 to 15" and 15"+ are looked at one by one: the raise covers only those where the share above the raised start is nearer 50% than the share above Utah's own. Without this, a lean that shrinks with size would push up the biggest storms, which need it least.
Where a size is left out, the start never falls below what the size under it gives, so it never drops as Utah's rises.

**Tried on invented outcomes** (`trial`: the real forecasts' dates and sizes, reports scattered by 0.5, 0.7 and 0.9 on the log scale, 60 tries each). Utah's start already in the middle: "Raise it" in 0 of 60 every time. Reports 10% higher: 8 to 38. 20%: 43 to 59. 35%: 58 to 60. So a "Leave it" can still hide a lean of 10 to 20%.
Reports 35 to 50% higher at 5 to 10", 20% at 10 to 15" and none or lower at 15"+: 25 to 54, with the biggest size covered in 0 to 6 of those.

**Printed beside, no reading:** the range of the raised share and of the gain; each winter with its raise; 3 and 2 mornings; split and not; the start over what fell, on average.

**What it changes, fixed now.** *Raise it:* one proposal to Aybars, for Alta only, and only for the windows and sizes above. `fam_total.py` prints Utah's middle times the six winters' raise (nearest 0.05) as the start; the two lines and the split check stay as Utah draws them.
It does so split or not: when they don't split, today's start is a judgment between two lines that are close, and their middle stands for it here.
The card says so, and that a raised start takes no further lean from the northwest-flow, orographic or "Utah Snow Ensemble at 5–7 days" cards; where "Long cold NW flow at Alta" applies, it still goes first. The method gets a new version. *Leave it, any kind:* no change to a number; the section in `research/backtest.md` explains the gap.
Either way the live grades of Utah's lines stay on the lines as drawn, and nothing changes at Jackson or in Colorado, which this doesn't test.

**Weak spots.** Utah's two numbers come from this fall alone. If its snow ratio runs lower from January to April, its real lines sit lower than the rebuild and the raise is too small; higher, and it is too big. The rebuild gives every storm the same ratio, where Utah's moves with the weather, so the real lines may miss by less than these do.
ECMWF's ensemble was coarser before June 2023 and changed in May 2026. Totals overlap; the blocks allow for that. The stake's winters differ (238" to 688"), and last winter's snow was unusually dense.

**Built in** `research/utah_level.py`: `recipe`, `counts` and `trial` (neither sets a forecast beside the stake), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_utah_level.py`, invented data. Counts: 9,251 totals, 27 with a stake gap; 4,141 storm totals (2,192 of three mornings), 80 blocks; 1,603 split.
**Order of work:** rules and code reviewed on a different model (first round: Sonnet 5.6 on e7e5b0a, four errors, all taken: the average instead of the middle outcome, two misread charts, a change wider than the test, one wrong sentence; second round on d3b472f, two errors, both taken: more misread charts, big storms raised on the small ones' lean); one run; the reading in `research/backtest.md`, reviewed; one PR.

### Settling it: each past storm with Utah's ratio for its own weather (rules fixed Dec 24 2026, 10 pm MT, before this run)
**Why.** The first run said "Raise it", but would have said "Leave it" on Utah's snow ratios since December 10. Aybars, Dec 24: "Either prove it and then we make an update or disprove it and let's settle it." So the one weak input is replaced, and this reading ends the question: **changed or closed**, no later look.

**What is new.** One average ratio a family becomes a ratio for each day:
- **The formula.** Utah's published one (`app_maps.UTAH`), on Salt Lake City's balloon soundings, for the stake days of the six winters where they allow (14 days lack them, which drops 340 of the 9,251 totals; `research/balloon_ratio.py`; `research-data` `utah-level/formula-ratio.csv`).
- **Utah's charts beside it.** They run a little above the formula on the weather that came: 1.12 times for the European and 1.14 for the American, days 3 to 9 of this fall's charts (`utah_level.py days` and `over_formula`; `utah-level/alta-days2026.csv`). Each day's raw water times 1.66 or 1.67, times that day's formula ratio, times this, is the rebuilt line.
- **How well the level is known: about 9%, not better.** The European's 1.66 was 1.64 to 1.71 by part of the fall, and Utah's terrain step changes with the season: in the climatology that kind of step is built on (PRISM normals, 800 m, Alta over a 0.25 degree average) no month from November to April is over 4% from the mean.
  But the factor over the formula was 1.22 and 1.25 (European, American) in late November and 1.02 and 1.07 from December 11, so water times factor runs from 9% under to 8% over the fall's. The rule's 5% is a chosen margin that does not cover all of that; widening it would leave the test unable to see a 20% lean.
  So the reading is taken at 0.95, 1 and 1.05 times the rebuilt lines; 0.91 and 1.09 are printed beside and decide nothing.

Everything else is as above: the windows, the stake, Utah's middle at 5"+, the raise made on the other five winters, the blocks, the four-line table.

| Words | When |
|---|---|
| **Changed: raise it** | the table says "Raise it" at all three levels |
| **Closed: Utah's middle stays the start** | anything else |

*Changed* builds what is written above, with the raise at the measured level. *Closed* changes no number, and the TODO line about a later look goes. Printed beside: the raise's own 95% range, so "closed" also says how big a lean could still be there, and each winter.

**Seen already:** the first run and its re-runs; the formula against the stake's own ratio on the stake's water, by winter (0.89 to 1.25, all together 1.06). **Not seen:** any total rebuilt this way.
**Tried on invented outcomes** (`trial`, last column; 60 tries, scatter 0.5, 0.7 and 0.9): with no lean, "changed" 0 times; reports 10% higher, 3 to 8; 20%, 21 to 54; 35%, 55 to 60. A lean of 10% will mostly read "closed" (under 2" on a 17" start), and a 20% lean (3.4") reads "closed" in 6 to 39 tries of 60. "Closed" means not shown, not disproved; the raise's range says what is left.
**Done Dec 24:** run once at 31a0fc1: *Closed*. **Proposed after the result, against this rule:** a tenth from January to April 10, where the same rule reads "Raise it" (`research/backtest.md`, same section). Aybars took it on a decision card, Dec 24.
**Weak spots.** The weather is what came, not what each run forecast, so the rebuilt lines know a little more than Utah's did. The soundings are 25 miles from Alta. This fall's two factors stand for six winters.

## 23. Does the 15-day chart make too much snow of its water at Alta? (rules fixed Dec 24 2026, before the test was run; revised the same evening after review, still before)

**Why.** Aybars asked (Dec 24): "Either prove it and then we make an update or disprove it and let's settle it". The chart turns each member's water into inches with Utah's published formula (Veals et al. 2025, `app_maps.UTAH`). That formula was fitted so the
average reading comes out right, each reading counting the same. A storm's inches add up readings by their water, and wet readings pack denser, so the sum can run high while the formula is right. **Gate:** the inches on the chart's Alta side, which the "Next 15 days" read and a trip's first look start from.

**Seen before these rules** (quick, unreviewed). (1) 132 and 131 Collins readings of 2018 to 2024 that Utah's authors held out of two fits, in their own public files: average ratio 14.0 formula, 14.0 stake; the formula's snow in all 1.12 and 1.06 times the stake's; with 1"+ of water in 12 h, 11.8 against 9.2.
(2) 12 days of Nov 17 to Dec 14 2026 on what was taken for GFS weather and was mostly HRRR: 1.10 times. So a trim near 0.9 is expected, and winters 2021-22 to 2023-24 overlap (1). **Winters 2024-25 and 2025-26 have not been set beside the formula here**, by anyone in this thread; the thread on section 22 has seen a balloon version winter by winter and kept it to itself.
The stake alone was seen for every winter (snow over water, 8.9 to 1 in 2025-26, the lowest since 2004). After the first draft, a dry run on invented snow printed the formula's totals by winter on HRRR weather, with the stake's real water. With the line above, each winter's trim was a division away. Nobody made it, but these winters are not strictly blind. The reviewer then found that GFS's own weather makes the formula run about 4% higher than HRRR's, so the author also knew which way that fix moves the trim (down). It was made because the chart runs global models.

**Data.**
- **Stake.** Collins, Alta's daily record: day D is two boards, 4 am to 4 pm and 4 pm to 4 am MST, added. Its snow and water, both as recorded.
- **Weather.** The global GFS over the stake (Open-Meteo `gfs_global`, hourly, the first hours of each run; never `gfs_seamless`, which is HRRR here), put through the chart's own code: temperature and wind 400 and 2,400 m above the stake, read every 3 h, the average of a step's two ends for its hours.
  A day's ratio is its hours' ratios weighed by GFS's own water, as the chart weighs them; a plain average if GFS was dry or its water is missing (Nov 29 to Dec 14 2022).
- **Balloon, a second opinion.** The same formula on Salt Lake City's soundings (section 22's file).
- **Winters.** Nov 1 to Apr 30, 2021-22 to 2025-26. Open-Meteo has no GFS levels before 2021. This fall is printed, not counted: already seen.
- **Storms.** Days in a row with 0.10"+ of water at the stake, 0.30"+ in all: 106. No formula picks them. Rain counts, since the chart turns that water into inches too.

**The number.** F = a storm's stake water times the formula, day by day. S = its stake snow. **The trim = all S over all F.** Only the ratio is tested: the water is the stake's own, so the chart's water factors are neither used nor judged.

**The outcome, one of two.** **CHANGED** if all of these hold, with the five winters' trim, rounded to 0.01, going into the chart at Alta:
1. The trim is 5% or more away from 1 (section 21's line for leaving a factor alone).
2. Its 95% range, storms redrawn, leaves out 1.
3. Winters 2021-22 to 2023-24 and winters 2024-25 to 2025-26 lean the same way by themselves. The second pair is after everything the formula was fitted on.
4. Each winter trimmed by the other four's number: the average miss a storm is smaller than untrimmed, over all storms and in at least 4 of the 5 winters.
5. The trim falls on the same side of 1 with balloon weather, and with the water that the record's density column gives (it no longer equals the water column since 2024-25, and nothing says which is right).

**CLOSED** if any fails: the chart stays as it is, `IMPROVE.md` says why, and the question is not reopened before a new full winter or a new formula. The page gives the range either way, so "closed" says how large an error is still possible.

**Beside it, never the outcome.** One fixed ratio for all storms, held out the same way: does the formula earn its place? If the fixed number misses less, the page says so and that is a new question. The middle storm.
The formula by a day's water: wet days are expected to run highest. No trim by amount is offered: it would need the forecast's own water to be right on the day, and Utah's authors found that a fit on measured water does poorly on forecast water.

**What it can see** (`alta_trim.py tries`: the real storms' water and formula snow, invented stake snow, 200 tries a line; storms scatter 25% and winters 3%, or 35% and 6%). A true trim of 1.00 is called CHANGED 5 or 7 times in 100; 0.95, 32 or 26; 0.92, 58 or 42; 0.90, 75 or 54; 0.85, 92 or 82. So a wrong change is unlikely, but a real 8 to 10% error is missed about as often as it is found: read "closed" by its range, not as proof that the formula is right.

**Where it goes.** `app_radar.py`: `TRIM = {"CLN": the number, "JHRV": 1}`, on every member and on the European single run, inches only; `radar.json` records it, so held runs are restated and it can't look like a trend. **Jackson stays:** no record there pairs measured snow with its water. The storm maps' total snow keeps the formula as published: it shows one run as it comes.

**Weak spots.** The trim comes from GFS's first hours; the chart runs it on other models up to 15 days out, whose cold or warm bias would add to it. One factor lowers light, dry storms as much as wet ones, and those already read a little low. Storms next to each other share a pattern, so the range is somewhat narrow.

**Built in** `research/alta_trim.py`: `pull`, `counts`, `tries`, and `score`, which refuses without `--reviewed`. Tests: `pipeline/test_alta_trim.py`. **Order:** rules and script reviewed on another model; one run; the result, and the change if there is one, in the same PR.
**Done Dec 24:** scored once at 64f4744. **CHANGED, 0.90** (95% 0.86 to 0.94): `TRIM` in `app_radar.py` (`research/backtest.md`, "The 15-day chart's snow ratio at Alta").

## 24. What is missing from Utah's snow ratio formula at Alta? (rules fixed Dec 24 2026, 10:37 pm MT, reviewed and revised by 10:41, before the loop past its first try and before any set-aside winter was read)

**Why.** Aybars (Dec 24): "we gotta go deeper here to get closer to both the cause and the fix to add what's missing to the simple formula. I do think it's reasonable to not include snow compaction in snowfall numbers", then for the night: "Run some hill climb loops on the relevant goals and metrics". Section 23 took 10% off everywhere; this looks for the reason. **Gate:** the inches on the 15-day chart's Alta side.

**Data.** Alta's Collins stake in 12-hour boards (4 am and 4 pm MST, University of Utah Hive, to Apr 2024), Nov to Apr, boards with 0.05"+ of water. Weather: Salt Lake City's balloons (Iowa State), the average of the two nearest a board's ends, read at heights above the stake. Snowbird's hourly gauge (SNOTEL 766) for when the water fell.
**The water is the stake's own**, so only the ratio is judged.

**The score.** The average miss a storm, in inches of snow against the stake: boards no more than 24 h apart are one storm, 0.30"+ of water in all. Each winter is scored by a fit that never saw it. **Start: 3.58" for Utah's formula as published, 3.48" with one trim for all storms** (what the chart does now, fitted on these winters: 0.957 on balloon weather).

**Winters.** Tuning: the 13 that start in 2004, 2006, 2008, 2010, 2012, 2014, 2016 and 2018 to 2023 (312 storms). **Set aside: 2005, 2007, 2009, 2011, 2013, 2015, 2017.** Picked before any balloon was set beside a stake; nobody here has read the formula against the stake in them. What was seen: Alta's snow over water by winter, no weather beside it. Utah's own fit used some of these boards (its files start in 2004), which could only help the formula as published.

**Seen on the tuning winters before these rules** (tables by weather and about 15 quick fits; not a blind start). On boards of 0.75"+ of water the stake has 13% less snow than the formula makes. Two things go with it: **a bend with temperature** (400 m above the stake: the stake has as much as the formula near -16 C and below, 16% more at -16 to -13, 17% less at -8 to -6), where the formula is a straight line; and **water**, 7 to 10% less snow per inch of water for each doubling at the same temperature (15% on boards of 0.5"+ alone). Winters differ by no more than storms drawn by chance would (0.058 against 0.049, 18 in 100). The reviewer also ran the first bend with a settling law: 2.92" against 2.97".

**The loop.** One change at a time, each set against the best kept form, all in `TRIES` of `research/alta_ratio_fit.py` in the order made, failures too. **Kept** if the miss falls by 1%+ and the gain's 5th percentile, storms redrawn, is above 0. The ten named below are all made; after them the loop stops once five in a row were not kept, or at 20. **The main form is the last kept try that uses no water.** With up to 20 tries one or two may be kept by luck, which is what the set-aside winters are for. The ten, named now: the bend at 400 m; the bend read at the stake, 800 m and 1,500 m; a bend at 2,400 m; new weights for the formula's two winds; humidity over the crest; wind direction; how unstable the air is; day board against night board; time of year; snow already falling on the board before (a member's own earlier snow would stand in for it on the chart).

**The loop stopped** (Dec 24, 10:44 pm MT) after the ten named changes: only the first bend was kept. None of the eleven tries after it (the bend's three other heights counted singly) passed; wind direction came closest (3.6% better, 5th percentile -0.5%). The second bend, at 2,400 m, is a near miss that depends on where its knots sit: at the average difference between the two heights, the rule used for the other heights, it is 1.6% better (5th percentile -0.5%) and out; with them 1 or 2 C warmer it would have been kept (2.4 and 3.0%). It stays out. **Frozen main form: Utah's ratio times 0.85 at -20 C and below, 1.19 at -14.5 C, 0.85 at -7 C and above, 400 m over the stake, the log of the factor straight between.** On the water line the amount of water was kept (8% better); the settling law earned about 2 of those 8 points by itself. Frozen water line: 0.81, 1.27 and 0.92 at the same temperatures, times 0.88 to the power ln(water / 0.3"), water held between 0.1" and 2". The knot placements above are checks made after the stop, not in the script.

**Snow compaction.** A board is cleared every 12 h, so its snow has already settled for up to 12 h, and no record here undoes that. Aybars is fine leaving it out. So **the main line never uses the amount of water or a settling law.** They are tried on a second line, from the best main form, and the page says what leaving them out costs. The stake's average settling stays inside every form, Utah's included; only its growth with the amount is left out. The loop can't tell settling from other reasons for heavy boards to be dense; a standard settling law with its published constants (`settle()`), and whether snow that fell early in a board is denser than snow that fell late, say how much settling could explain.

**The one read, on the seven set-aside winters.** Every form is fitted on the 13 and frozen in a commit first.
- **HOLDS** if the main form's average miss is 5%+ smaller than Utah's with one trim (fitted on the 13), the 95% range of that gain leaves out 0, and at least 5 of 7 winters are closer. Otherwise **DOES NOT HOLD**: the 10% stays and the page says so.
- **Later terms** (if the main form is more than the first bend): confirmed only if the main form beats the first bend, the 95% range leaves out 0, 5 of 7 winters. If not, what is proposed is the first bend alone, provided it HOLDS by the first rule.
- **The water line** the same way as the main form, set against the main form. It is reported, not proposed.
- By how the tuning winters behave, the first try alone would HOLD in about 90 of 100 sets of seven winters like them, an optimistic figure: its bend was drawn on these winters.

**Then the chart's own weather.** The formula runs a few percent higher on GFS than on balloons, so a form that HOLDS gets one level for GFS, fitted on 2021-22 to 2023-24 with section 23's data and days, and is read once on 2024-25 and 2025-26 beside the 0.90 that is live. It must not miss by more there. Those two winters were read for section 23's trim, never for a bend; 37 storms can catch a bad miss, not prove a gain.

**What comes of it.** Nothing goes live. If both reads pass, the change to `app_radar.py` is proposed to Aybars, who decides. It never goes on top of ALTA'S START (section 22): that starts from Utah's own lines. **Weak spots:** a balloon some 35 km away in the valley, twice a day; one stake; the chart's models days ahead have temperature errors that a bend can magnify.
**Order:** these rules and the script reviewed on another model; the loop; the forms frozen; the read; a second check of the numbers; the page (`research/backtest.md`).
**Done Dec 24:** read once, the set-aside winters at the commit after fd05f32: main form **HOLDS** (18% smaller miss, 7 of 7), water line HOLDS; GFS weather **PASSES** (2.51" against 3.17"). `research/backtest.md`, "What Utah's snow ratio misses at Alta"; merged as PR 229 for the first 84 hours, after the forecast test below.

**Forecast temperatures** (rules fixed Dec 24 2026, 11:04 pm MT, before any forecast temperature was set beside the stake). The chart runs the bend on temperatures up to 15 days old, and a bend in the wrong place could do more harm than a flat trim. Does it still beat the flat 10% at about 3, 6 and 9 days?
- **Forecasts.** ECMWF's single high-resolution run, 2016 to 2022, from WeatherBench 2 (Google, open), on its 1.5 degree grid: temperature and height at 700, 600, 500 and 400 mb over Alta. For a stake day, 4 am to 4 am, the runs that began 60 to 84 h, 144 to 168 h and 204 to 228 h before its hours, and the run of that morning ("day 0"). Winters 2016-17 to 2021-22, 699 boards of section 24.
- **What is compared.** Both forms get the same thing: the stake's own water, the balloons' wind, the forecast's temperatures 400 and 2,400 m above the stake. *Flat*: Utah's formula. *Bent*: with the shipped bend (`app_radar.bend`). Each has one level, fitted on day 0 of the other five winters and used at every lead, as the chart's 0.90 and 0.94 come from first hours.
- **Score.** Section 24's: average miss a storm, storms redrawn. At each lead: **BETTER** if the gain's 5th percentile is above 0, **WORSE** if its 95th is below 0, else **NO DIFFERENCE SHOWN**.
- **The outcome.** **STANDS** (the recommendation to merge stays) if day 3 is BETTER, and at days 6 and 9 the bent form's average miss is no larger than the flat one's. **FADE** if day 3 is BETTER but day 6 or 9 fails that: the bend is then proposed out to the last tested lead before the first that fails (day 3 or day 6), the flat 0.90 after it. **WITHDRAWN** if day 3 is not BETTER: the card is changed and the flat 10% stays.
- **Harder than the chart's own case in its temperatures, easier in its winters** (five of the six are the bend's own tuning winters, which matters most for day 3): a single run is held to the date, so a 9-day forecast that puts the storm two days off brings the wrong day's temperature. On the chart each member's snow takes its own storm's temperature, and 133 members average out. So a loss here at day 9 wouldn't prove the chart worse, and the fade would still follow, as the cautious choice.
- **Not covered:** past day 9.5, the American and AI ensembles, wind errors, and whether a model runs warm or cold on its own storms.
- **Built in** `research/alta_ratio_ahead.py`, which prints the outcome itself and refuses a part download. Reviewed on another model (two fixes: this refusal, and which lead a fade ends at), then one read.
- **Read once, Dec 24: FADE.** Day 3 BETTER (2.81" against 3.37"), days 6 and 9 no better (4.55 against 4.46", 4.35 against 4.15"). The bend is proposed for a run's first 84 hours, the flat 0.90 after (`research/backtest.md`, same section).

## 25. Can the 15-day chart's storm sizes and big-storm odds be made better, one change at a time? (rules fixed Dec 24 2026, 11 pm MT; revised the same night after review, still before any change was scored)
**Why.** Aybars, Dec 24: "Run some hill climb loops on the relevant goals and metrics in our current threads and roadmap goals, anything we've talked about wanting to improve." At 3 to 9 days the water is the larger part of the chart's miss on a storm (§22). **Gate:** the amount and the odds of a big storm the chart shows at Alta and Jackson, 3 to 11 days out, which a trip's first look starts from.

**The forecast.** The chart's own recipe (§21): each member's water at the cell the chart reads, times gauge over forecast at days 6 to 8, European and American weighed alike. The factors are refit without the winter being scored; today's chart uses all of 2023-26. The AI ensemble, a third of the chart, has one winter and is not in this.
Three-day totals of gauge days 3 to 5, 6 to 8 and 9 to 11, all issue days with a run the day before, both places, every distance counting the same. Water, not inches: the snow ratio is §23's.

**Two scores, lower is better.**
- **Size:** the average miss of the whole set of members (CRPS): how far they sit from what fell, less half of how far they sit from each other, over the place's average three days, times 100. For one number it is the plain average miss. Low numbers or a needlessly wide spread don't win it.
- **Odds:** the squared miss of the odds of a big storm (Brier, times 100). Big is §21's: 18" in three days at Alta, 12" at Jackson, water at 13.5 to 1.

**Starting values** (tuning winters, 3,333 cases, 57 ten-day blocks, `start`):

| | Size | Always quoting the usual | Odds | The usual odds |
|---|---|---|---|---|
| All | **44.2** | 63.7 | **11.49** | 16.41 |
| Alta / Jackson | 42.1 / 46.2 | 65.3 / 62.1 | 11.58 / 11.39 | 18.26 / 14.57 |
| Days 3 to 5 / 6 to 8 / 9 to 11 | 34.7 / 45.0 / 52.8 | 63.6 / 63.4 / 64.0 | 8.80 / 11.72 / 13.94 | 16.40 / 16.26 / 16.56 |

**The winters.** Tuning: 2020-21, 2021-22, 2023-24, 2024-25. **Set aside: 2022-23 and 2025-26,** the last winter of each of §21's two eras, a pick no result had a say in. Until `aside` runs, the script reads no gauge day of either, not even for what is usual. A tuning winter being scored is left out of what is usual too. At Alta the usual rests on 5 winters (2019-20, 2020-21, 2021-22, 2023-24, 2024-25), 4 when one of them is being scored.
**This winter is not used at all:** its ensembles beside Alta were kept for §16 Part 2 (dropped Dec 26).
**How weak the set-aside check is.** All six winters have been read here for other questions (§14, §16, §17, §21, §22), so it guards against picking by chance, not against ideas that came from those winters. Several did: a factor for each half of the season (§22, by winter, the two set aside included), four points for one cell and a factor for each distance (§21, pooled); and, less directly, the wind factor (§12, §15), European against American (§14), the spread and the odds changes (§16, §17, §21).
The two winters are also odd ones: 2022-23 was Alta's snowiest since 2004 (903"), 2025-26 its least snowy (321") and densest. A real gain can fail there.

**The changes, in this order, each on top of what was kept.** The list is closed: every one is tried once, and what isn't here is a new round with new rules. (The usual advice is to stop after about five in a row without a gain; the whole list takes seconds, and the check on invented gauges below covers all of it.)
- **Size:** yesterday's run counted in beside today's; the water factor by each member's 500 mb wind direction (under 230 degrees, 230 to 260, 260 to 290, past 290); members pushed out from their average or pulled in; a share of what is usual mixed in; a factor for each distance; big amounts raised more or less than small ones; a factor for November and December and one for January on;
  European and American not weighed alike; four grid points around the gauge for the one cell; each member also a day early and a day late.
- **Odds:** pulled toward the usual ones; stretched or squeezed, and shifted; the mark for "big" moved on the chart's side.

Settings are found on a grid, one a distance, always without the winter being scored. The two factors cut by wind or half season are measured against the place's level on all days, so they can't stand in for a wrong level, and are pulled toward 1 as if by 30 average cases.
**Not tried:** a formula that blends the models (built and dropped, `DECISIONS.md`, "Replay batch 2"); anything on the snow ratio (§23, §24); a scatter put on each member's amounts (the reviewer's idea, for a next round).

**Kept if all four hold:** its own score is 1% or more better; the 5th percentile of that gain is above 0 (whole 10-day blocks redrawn within each winter, both places together, 4,000 times); it is better in at least 3 of the 4 winters; the other score is at most 0.5% worse. (It was the 1st percentile until 48 sets of invented gauges, each change tried alone, gave the 5th nearly as few false keeps, 3 climbs of 24 against 2, and found the 30% fault below 4 times in 8 against 1.) Every try is logged, kept or not (`research-data` `ensembles/climb15.md`).

**Tried on invented gauges** (`noise`: what "fell" is drawn from the chart's own odds, so no change is right). Their luck runs as the real gauges' does against the starting chart on the tuning winters: a case's rank among its members goes with the next day's at 0.6, three days on at 0.1, with the other place's at 0.2 to 0.5, with the same days seen from another distance at 0.8; plus a winter's own luck of 0.2. Measuring that showed two things about the starting chart before any change was scored: its spread is somewhat narrow (ranks spread 1.16 where 1 is right), and it ran a little high in 2020-22.

| Invented gauges | Whole climbs | Kept something | What the right change was worth |
|---|---|---|---|
| Nothing wrong with the chart | 36 | **3**, each time the mark for "big" | |
| 15% higher from January on | 12 | 2, both the right one | 0.1 to 0.3% of the size score, on average, in two sets of 8 and 12 |
| 30% higher from January on | 12 | 3, all the right one | 0.8 to 1.3% |
| The members' spread a quarter too narrow | 12 | 6: the right one once, a usual share 3 times, one odds change each time in the other 2 | 0.4 to 0.5% |

**So this can find a big fault, not a small one, and small ones cost little:** even a 30% error in half the season moves the score by about 1%, because chance in the weather is most of the miss. A kept change is probably real, not surely; a dropped one is not disproved. The first version of these rules kept a change by luck far more often when luck ran for ten days or more (the reviewer's test, 8 climbs of 24); two of its faults did that, and are fixed. The real gauges' luck doesn't run that long.
More members alone lower the size score, by up to about 1.3%, so for yesterday's run, the shifted days and the share of what is usual the reading says how much of a gain that could be.

**Then the winters set aside, once,** with settings from the four tuning winters:

| Words, for each score | When |
|---|---|
| **Holds** | the 95% range of the gain is above 0, and both winters are better |
| **Same way, not shown** | better, but not that |
| **Gone** | no better |
| Nothing was kept | no change on either list was kept; the odds get a verdict too when only sizes were changed, because that moves them |

**What it can change.** Nothing by itself. *Holds:* one proposal to Aybars with a test copy of the chart, built and reviewed on its own; the AI ensemble would take the same change untested, and the proposal says so. *Anything else:* the log and a line in `research/backtest.md`; the chart stays.

**Weak spots.** Four winters set the size of every change. Water at gauges, 00z runs only, where the chart also shows 12z. The 500 mb wind is worked out from the heights across about 2.5 degrees, a day's average. European ensemble changed in June 2023, inside the tuning winters, and in May 2026, after all of them.

**Built in** `research/climb15.py`, tests `pipeline/test_climb15.py`. Data: `ensembles/daily/` (§21) and the members' winds, `ensembles/flow500/` (Aybars, Dec 24: "Yes download whatever you need to"; about 5 GB read, 5 MB kept; rebuild with `flow`).
**Order of work:** (1) these rules and the script reviewed on another model; (2) `climb`, once; (3) `aside`, once; (4) the reading, reviewed. One PR; no merge without Aybars.
**Done Dec 24:** scored once at 7b57cda. **Nothing was kept,** so the two winters set aside were not read (`research/backtest.md`, "Can the 15-day chart's storm sizes and odds be made better?").

## 26. Does the water run short at Alta in northwest wind, warm or cold? Fifteen older winters (rules fixed Dec 25 2026, before any of these forecasts was set beside the stake)
**Why (Aybars, Dec 24: "run some hill climb loops on the relevant goals").** §12 found NBM low at Alta on cold northwest days. Looking harder, it left an idea: on northwest days *warmer* than -10 C the missed **water** goes with the wind, and the extra
**fluff** with the cold (water 1.37 times other flows, snow only 1.03). That came from winters 2021-22 to 2025-26, which `research/backtest.md` says to stop using for Alta wind claims. This asks it of 2004-05 to 2018-19.
**Gate:** the card "Cold NW flow, Little Cottonwood" (`playbook/model-trust.md`) ends "Northwest wind warmer than -10 C gets no support for snow above NBM." A result can add to that sentence or harden it. Next use: any northwest storm at Alta this winter.

**Seen before these rules.** No forecast of any kind for these winters has been set beside the stake here, a few storms in `cases/` aside. The stake itself is not unseen: §24 (PR 229) read its *snow for its water* against temperature in all 15 winters, and wind direction there too.
So the water question is new and **the fluff is not: here it is only described, never a claim.** That northwest storms are Alta's big ones is long known; the question is what a model makes of them.

**The forecast.** NOAA's GEFSv12 reforecast (public), one model version throughout, control member, 00z run, read a day ahead.
- **Water:** its four 6 h totals from hour 12 to 36, on 0.25 degrees, from the four grid points around the Collins stake weighted by distance, as `ens_archive.py` reads GEFS (§14). The nearest single point is printed beside it.
- **Wind and temperature: the run's own forecast** at 700 mb, hours 12, 18, 24, 30 and 36, 0.5 degrees, same four-point way; the first and last at half weight. Direction is the average wind's, as a vector. This is the forecast-wind log's own recipe (§12), and it removes §12's biggest weakness: a day is sorted by what could be known the day before.
- Hours 12 to 36 are 5 am to 5 am MST. **The stake's day is 4 am to 4 am MST, so the two are an hour off,** in every flow alike.

**The stake.** Collins daily water and snow (branch `climo`), the row dated the run's day. Nov 15 to Apr 15.
- **A day not in the file is a day with no snow, not a missing one.** These winters list 43 to 92 fewer days than the season has; later ones list every day. Checked against Snowbird's gauge alone (SNOTEL 766): of the 1,024 absent days it caught nothing on 881 and 0.3"+ on 20 (2%). On days the complete winters since list as dry it did so as often (9 of 517, 2%; the gauge's day starts 3 hours earlier). Counted as zero. The index is also printed with those 20 left out.
- **Same clock in all winters:** each winter's rows match the gauge's same date best (0.80 to 0.93), never the day before or after.

**The days.** Forecast water of 0.10" or more. **Northwest** is from 280 up to but not including 340 deg; **cold** is -10.0 C or colder. A storm is a run of consecutive mornings with 0.10"+ forecast, drawn before the stake is opened; it brings all its days when storms are redrawn.
**Other flow** is every other direction, warm and cold.

| Claim | Days | The claim |
|---|---|---|
| **N1** (the question) | northwest, warmer than -10 C | more water falls per inch forecast than on other-flow days with a similar forecast |
| **N2** (beside it) | northwest, -10 C or colder | the same |

**The index** is §12's: what fell on the claim's days, over what should have fallen had they got other-flow days' inches per inch forecast, band by band (0.10 to 0.25", to 0.5", to 1", 1"+; a band under 10 days or 5 storms joins the one below). 1.00 is no difference. A raw global model is far too dry at Alta in
any flow; that is already in the other-flow rate and is no result here.

**Two claims share the 5%: 2.5% each, one-sided, whatever is too thin.** 10,000 redraws of whole storms, seed 20261225. **First match wins:**
1. **Too thin:** under 40 days or 20 storms on the claim's side, under 20 other-flow storms, or under 8 winters that count (3+ claim storms, and 10+ other-flow days from 5+ storms).
2. **Opposite:** the top of the range (1% beyond it) is under 1.00. Northwest days get *less* than their share. (1%, not the 2.5% first written: changed after `power`, before any score, because on invented falls with no effect 2.5% came up 4 to 6 times in 100.)
3. **No:** the top (5% beyond it) is under 1.10. No miss worth a reason.
4. **Shown:** all of (a) the bottom (2.5% beyond it) is over 1.00; (b) the index is 1.10 or more; (c) redrawing whole *winters* instead, the bottom (5% beyond it) is over 1.00; (d) more than half the winters that count are over 1.00, each against its own other-flow days; (e) more than half the storm votes
   are over the median other-flow day in the same band (ties are dropped); (f) **on the biggest forecast days** (the top quarter of all days at 0.10"+, any flow, set from forecasts alone) the index is over 1.00, if 10+ storms stand on each side; (g) **against other-flow days of its own temperature class only**, the index is over 1.00, if that class has 20+ storms.
5. **Not shown:** anything else. Never worded as "no effect". Which of (a) to (g) failed is said.

**"At any temperature" may be written only if N1 and N2 are both shown.** N1 alone: "on warmer northwest days". (g) is a point check and cannot separate cold from wind (with cold alone doing it and no wind effect, N2 still read "shown" in about 42 of 100 invented tries); whatever it says, N2 is worded only as cold-and-northwest, the two not separated.
**Any result holds only "on days the model had 0.10 in or more".** The nearest point's index, the snow index and the index without the doubtful dry days are printed beside it and never change the outcome.

**Day or storm? This decides the use.** §12's miss shrank from 2.07 on the day to 1.35 over the storm: some of a day's miss is snow the model put on the day before or after. So each storm's total forecast (its mornings) is set against what fell on them plus one morning either side, and storms with a claim day are compared with storms holding no northwest day (bands
0.10 to 0.5", to 1", to 2", 2"+). **For storm totals a claim counts only if that index's bottom (5% beyond it) is over 1.00 too.** It never lifts a claim; it limits where one may be used.
This line has little power, so missing it is not evidence that there is no storm effect.

**Water or fluff (described, not tested).** For warm and cold northwest and warm and cold other days: water per inch of water forecast, snow per inch of water, and snow per inch of water forecast. The snow index is the water index times the fluff, so the page can say which part "low" is.

**What each outcome changes for Aybars.** A coarse global model is not NBM. NBM is already corrected toward what falls, so **nothing here can say NBM is low, or put a snow number above it.** The closest use is Utah's ensemble lines: they start from global-model water and a terrain step. We have never seen that step depend on the wind, but haven't tested it.
- **N1 shown, storms too:** a proposal of one sentence on that card: warmer northwest storms may be named as a reason to start *Utah's water* above the middle of its lines. Not NBM, no multiplier. Shown on the day only: the sentence says one-day water, not storm totals.
- **N1 no, or opposite:** the card's last sentence gets harder: tested on 15 older winters, no reason to go above on warmer northwest wind (opposite: or a reason for caution). The index against other *warm* days is printed beside a no; it decides nothing.
- **N2 shown:** the card's evidence gains a line: it held on *forecast* wind and older winters, in a global model's water. Shown on the day only: that line says one-day water too. N2 no or opposite: a line under Against. Neither moves the card's status or adds to its lean.
- **Any wording added after a no or an opposite, N1 or N2,** says it was tested on a global model's day-ahead water, 2004-2019, and that NBM itself was not tested. A no here says nothing about NBM.
- **Not shown or too thin:** nothing changes; the idea comes off the list for these winters.

**Counted once.** §22's tenth from January and this would both raise the same start, and §22's low middle may *be* these storms. The card there already says take the higher, never both; that stays, whatever N1 says. §24 (PR 229) changes the *snow ratio* on the chart by temperature, this the water: no overlap in water, and any fluff found here is already in §24, so none is proposed.

**The counts (Dec 25, forecasts alone; the stake not opened).** 2,282 of 2,283 runs read, 10.5 GB in 6 minutes; Feb 6 2006 has no wind file at NOAA and is out. Days / storms with 0.10"+ forecast:

| | N1: northwest, warm | N2: northwest, cold | Other, warm | Other, cold |
|---|---|---|---|---|
| 15 winters | 125 / 106 | 99 / 81 | 396 / 250 | 80 / 61 |
| Biggest forecasts (top quarter, 0.49" and up) | 28 / 27 | 12 / 12 | 124 / 100 | 11 / 9 |
| 0.50 to 1.00" | 22 / 22 | 11 / 11 | 100 / 84 | 10 / 8 |
| 1.00"+ | 4 / 4 | 0 / 0 | 21 / 19 | 1 / 1 |
| Winters that count | 15 | 14 (not 2004-05) | | |

Neither claim is too thin (§12's A1 had 25 storms). (f) can block both, N2 on only 12 storms. (g) can block both. Whole storms: 106 with a warm northwest day, 81 with a cold one, 188 with none. **Above an inch of forecast water there is nothing to say about northwest days.**

**How big a miss could be seen** (`power`: the rules on the real forecasts with *invented* falls, 400 tries a cell, two guesses at how scattered falls are, less / more). In 100 tries:

| True index | N1 shown | N1 "no" | N1 opposite | N2 shown | N2 "no" | N2 opposite |
|---|---|---|---|---|---|---|
| 1.00 | 1.5 / 1.2 | 25 / 20 | 1.2 / 2.0 | 1.5 / 1.0 | 21 / 17 | 1.8 / 2.8 |
| 1.10 | 14 / 8 | 7 / 8 | 0.5 / 0.8 | 10 / 6 | 5 / 6 | 0 / 1.2 |
| 1.25 | 50 / 26 | 0.5 / 1 | 0 / 0.2 | 50 / 22 | 0.2 / 1 | 0 / 0 |
| 1.50 | 94 / 70 | 0 / 0.2 | 0 / 0 | 92 / 67 | 0 / 0 | 0 / 0 |

- A miss of half again would very likely be seen, a quarter about one time in two or four, a tenth hardly ever. The idea's own figure was 1.37.
- **With no effect at all the answer is "not shown" about three times in four,** and "no" most of the rest. So "not shown" will not mean the idea is wrong.
- The reviewer's own try: with no effect "opposite" came up 2 to 4 times in 100, and with heavier-tailed falls a true 1.25 was shown only about 8 times in 100.
- The scatter is a guess, not measured on these winters. Whole storms (the storm-total line) were not tried this way.

**Known weak spots.** One stake; one member of an old model; an hour's offset. Collins's water comes from a board in the open, and wind can take some: that would hide a northwest miss, not make one. A day's average hides a wind shift. 700 mb is well above the model's smooth ground at Alta, so the wind is the free air's.
**Rejected.** Sorting by wind that happened. Other angles, temperatures or cutoffs after a look. The ensemble mean (only 5 members, and no closer to NBM). More leads: another question.

**Order:** (1) these rules, pushed; (2) `pipeline/alta_low_flow_fetch.py`, about 10 GB streamed and thrown away, one small file kept on `research-data` (`alta-low-flow/`); (3) `pipeline/alta_low_flow.py counts` and `power`, which never open the stake (1 to 3 done Dec 25); (4) review of rules and code on another model (done Dec 25, before any score: wording changed, no rule that decides an outcome); (5) `score --reviewed`, once (done Dec 25 at d0753a3, rerun identical); (6) the page (done Dec 25).
**Outcome (Dec 25):** N1 shown, on the day only (1.16); N2 not shown, on (f) (1.16; 0.89 on the biggest forecast days, only 12 storms). Looked at after the result, N1's lean is not seen at half an inch of forecast water and up; days above an inch are too few to say. One sentence proposed, not applied, with advice to leave it out (`research/backtest.md`, "Does the water run short at Alta in northwest wind?").

## 27. Would Alta's corrected ratio serve better than the one inside Utah's RRFS chart? (rules fixed Dec 25 2026, 7:35 am MT, revised after review before either read; one rough preview, below)

**Why.** Our next-morning number at Alta is the plain average of NBM, HRRR and Utah's RRFS chart (`pipeline/three_way.py`), and the chart is the only one of the three that uses a ratio of Utah's. §24's bend is live on the 15-day chart. The coordinator asked for the same test here; Aybars, Dec 24: "Either prove it and then we make an update or disprove it and let's settle it".
**Gate:** whether Alta's next-morning number takes the chart's snow as drawn, or the chart's water times our corrected ratio.

**What the chart does (no snow report read).** It does not use the formula the bend was fitted to. Its ratio comes from a random forest trained on reports from 900+ volunteer (CoCoRaHS) sites across the country, cut toward rain by melting energy ([Steenburgh, Nov 5 2024](https://wasatchweatherweenies.blogspot.com/2024/11/the-rrfs-snow-ensemble.html)).
At Alta it moves the other way from ours: over 35 twelve-hour stretches on 41 charts (runs of 06z 12/14 to 06z 12/25, balloon temperatures), 14.5 colder than -15.5 C, 16.8 from there to -13, and 17 to 20 from -13 to -5; ours gives 17 to 18, 18, and 11 down to 6 (correlation -0.57). **Those stretches cover five days, a handful of storms**, and the SLC balloon stands in for the chart's own air.
So the bend can't be laid on top of the chart. What can be tried is a swap: **chart water × (Utah's formula × the live bend)**.
**Seen before the reading.** The odds for Part 2 (below) were worked out with a throwaway script that put the stake's water, with invented errors of 40 to 50%, times 16.3 and times ours beside the stake's real snow, days of all 20 winters, the seven included. Its median misses (about 3.0" against 1.9") are a rough preview of Part 1. No pass line was moved for it, but Part 1 is a measurement of size, not a blind test.

**Part 1, the ratio alone, read now.** Both ratios get the stake's own water. Boards, balloons and storms are §24's; ours is the live bend with nothing refitted. The chart is one number, **16.3**, §20's for Alta, set from charts alone on Dec 24; its slope with temperature rests on too few storms to use. If real, that slope would hurt the chart in warm storms and could help it in very cold ones.
Read on §24's seven set-aside winters, which the bend never saw. They have been read once for the bend, so this is a new rival on old winters, not a fresh check of ours. **HOLDS** if our average miss a storm is 5%+ smaller, the 95% range (storms redrawn) leaves out 0, and at least 5 of 7 winters are closer, **and all three are true again without the boards at -5 C or warmer**, where the chart turns toward rain and 16.3 would be unfair to it (the charts read reach only -5.4 C).
**DOES NOT HOLD:** Part 2 then needs BETTER to propose the swap.
Beside it, no reading: the best single ratio (all snow over all water, 13 tuning winters), which shows whether the gain is the level or the shape; the 13 winters; the stake's ratio in four bands of temperature.
**Expected to hold:** the stake's usual ratio is known to be well under 16. Its size is the news. **It can't change anything alone:** a better ratio on right water can still hurt an average of three if the chart's extra snow was making up for water it, or HRRR, misses (§20, Alta 2024: HRRR 3.8" low).

**Part 2, the forecast, can't be read yet.** Past RRFS runs exist for Jan 8 to Feb 8 2024 and since Aug 2026 only (§20), and hold **12 Alta storms** (§20's reading, day 1). How often a real gain of the expected size would be seen (real stake days, invented forecast errors of about today's size, four settings, a one-sided 5% test on the mean): 12 storms, 38 to 71%; 20, 54 to 89%; 32, 75 to 99%.
Alta averages 20 storms with a 3"+ day from Dec 15 to Apr 30, 13 of them by Mar 10 (20 winters of the stake). So it is **read once, on Fri Apr 30 2027, with about 32 storms**, or on the 10th of an earlier month if the live storms number 18 by then. Counts only before.
- **Two groups of storms.** *This winter:* Alta reports from Dec 15 2026 (`live/reported.csv`, as `score_forecasts.verified_report` counts them) with NBM, HRRR and a verified chart whole, by `three_way.py`'s own runs and hours. *§20's months:* its Alta day-1 mornings and members, private reports not marked estimated; there were no charts to read, so **§20's U stands in for the chart as drawn** (RRFS's mean water × 16.3, or RRFS's own snow in a warm window), and RRFS's mean water for the chart's. Those reports were already read against RRFS water × 16.3, never against the swap.
- A morning is in if NBM, HRRR, the chart or the swapped chart says 3"+. Storm: such mornings in a row by the calendar, drawn before mornings with a missing member or report are dropped, never across the groups; the same storms for both averages. An early read takes every morning through the 9th of that month; a report that has not come by the 12th is missing.
- **The swap:** each hour's water on the chart's mean line × Utah's formula × the bend × 0.94 (the level for GFS weather). Weather: NOAA's archived 0.25-degree GFS run of the same hour, the grid cell nearest `app_maps.SITES["CLN"]`, 700 to 400 hPa read as the 15-day chart does (`app_radar.snow`), at the run's 3-hourly steps. At each step: the formula, clipped at 2 and 35; times the bend, clipped there again; times 0.94, as the app does. That product is what straight lines join between steps, and an hour's water takes its value at the middle of the hour (the app averages the two ends of its step; here the rule is this one). A run with any step missing over the window drops the morning.
  §20's runs kept RRFS's water only at the window's ends, so there it is the window's water × the plain average of the hourly ratios.
- **Warm windows:** where the chart's own snow over the window (§20: RRFS's) is under 11 times its water, nothing is swapped, in both groups: rain is the chart's to judge. Such a morning is a tie.
- **Compared:** the average of three as it is against the average with the swap. A storm's score is its mornings' mean miss; its gain is the miss as it is minus the miss with the swap, in inches. Over both groups together, 10,000 redraws of storms, seed 27: **BETTER** if the 5th percentile of the mean gain is above 0, **WORSE** if the 95th is below 0.
  Printed beside, no reading: each group, warm storms (their mornings' mean at or above -10 C, 400 m above the stake) and cold, the chart alone both ways, storms won.
- **It ends there.** BETTER, and this winter's mean gain is also above 0: the swap is proposed to Aybars. In between, with Part 1 HOLDS and a mean gain above 0 in this winter's storms and in §20's, each alone: proposed too, and said to be the weaker case: with no real difference, chance alone gives a gain in both groups about 1 time in 4, so it rests on Part 1. Everything else: closed, the chart stays as drawn.
- **Nothing is touched meanwhile:** the live number, its own read (the average against NBM, `TODO.md`) and §11's blind stay as they are. The numbers needed are saved already, or stay in NOAA's archive.

**Part 3, water and ratio together (added Dec 25 2026, about 9:15 am MT, revised after review before its own read and before any Part 2 number was made).** Aybars, on the card: "Should we look at this more deeply? I'm curious why they set theirs up this way".
- **Why.** Utah's own study at Alta-Collins, four winters ([Pletcher et al. 2024](https://repository.library.noaa.gov/view/noaa/67862)): HRRR 29% and GFS 33% short on water, and snowfall made with the usual, too fluffy ratios scored better than with an accurate one, because the two errors cancel. RRFS was short too from Jan 10 to Feb 8 2024: 9.7" of water against the stake's 15.6", 30 days.
  So Part 2's swap of the ratio alone may mend one of two errors that lean on each other. **This fall may differ:** RRFS ran wet at four Colorado gauges (§18), and §20's stand-in for the chart ran 2.9" high at Alta. Hence a measured K, not an assumed one.
- **What changes in Part 2.** Its one candidate, and the Gate's, becomes **the swap with K**: the chart's water × K × our ratio. Mornings, storms, warm windows, BETTER and WORSE stand. **The weaker route is dropped,** because Part 1 vouches for the ratio only: the swap is proposed on BETTER with a mean gain above 0 this winter, and otherwise closed. The ratio alone (K = 1) is printed beside it, no reading.
- **K, how much water RRFS leaves out at the stake.** *This winter:* (Snowbird gauge ÷ RRFS) × (stake ÷ Snowbird gauge). The first is all water over all water on days 08Z to 08Z (midnight PST, the gauge's own clock) from Nov 1 2026 to the read: RRFS's six-run mean at the chart's point from that day's 06z run, hours 2 to 26, against the Snowbird SNOTEL (766). Only charts saved as `verified` count, which means their water matched those runs (`rrfs_save.py`), so one K serves both.
  The second is the stake's water from Nov 1 to Apr 30 over the gauge's rise in the same months, 20 winters added up. *§20's 2024 month:* the stake's water ÷ RRFS's over its own mornings, 4 am to 4 am; its November and December 2026 mornings take this winter's.
  **The days of the storm being scored, and one day either side, are left out of its own K;** later days count, on purpose, since K stands for the model and not for what was known that day. No snow report enters K. If the swap passes, the K proposed for use is this winter's, all days, as printed at the read.
- **Read now, a description:** this winter's K to date and 2024's, each with a 95% range (wet spells redrawn: days in a row with 0.1"+ in either; dry days kept). It decides nothing; it tells whether the water runs short this season. The weekly scorecard already prints RRFS's water error at Alta against this gauge and Atwater's, so the sign is not new. The gauge is 500 ft below the stake and about a mile away, and can miss snow in wind.

**How the code reads Parts 2 and 3** (`research/alta_chart_swap.py`, written Dec 27 2026 on invented storms, no report opened). What the rules left open:
- **Which mornings are in is settled with every day in K.** K leaves out a storm's own days, but the storm depends on which mornings are in, and those on the swap, which needs K: a circle. The score itself leaves the storm's days out. K = 1 beside it uses the same mornings and storms.
- **A storm's own days** are every day of K that holds an hour of its 24-hour mornings, the first of which begins the day before its report. For the gauge's days that includes the last report's own day.
- **"Only charts saved as `verified` count"** is about the charts being scored. K's days since Nov 1 come from RRFS's six runs, chart or not, as in Part 3's description: no chart was saved before Dec 14.
- **An hour of water** is the rise of the chart's line over that hour, a pixel's dip kept, so the hours add up to the window. The 24 hours need GFS steps 3 to 30.
- **Weather is fetched for every morning that could be in:** a member says 3"+, or the chart has 0.03"+ of water, below which the swap can't reach 3" (the formula's ceiling, and a K up to 3; the code stops if K is higher).
  A missing step drops a morning even in a warm window, as written.
- **The three days a late report gets apply to Apr 30 too.** The code refuses any other day, an early read under 18 scored storms, a read with a report still due, with weather never asked for, or with K's days ending over three days before; it prints the counts first and stops there, before an amount is loaded.
- K uses days that ended by the last morning read.
- **Tried on the real archive Dec 27, with no report amount opened** (K set to the two values above): 39 runs of weather whole; to date 4 mornings in 3 storms this winter, and in §20's months the 12 storms counted on. The members' and the swap's own inches for Dec 15 to 27 were printed in that try, so the swap is known to run above the chart as drawn on Dec 22, 23 and 26; no rule was changed after it.

**Built in** `research/rrfs_chart_ratio.py` (`chart`, `water`, which refuses without `--reviewed`), Parts 2 and 3 in `research/alta_chart_swap.py` (`fetch`, `counts`, `read`). Tests: `pipeline/test_rrfs_chart_ratio.py`, `pipeline/test_alta_chart_swap.py`. Part 2's code is written by Mar 1 on invented data and reviewed before it reads a report. **Order:** rules and code reviewed on another model; Part 1 read once; the page (`research/backtest.md`); the date in `TODO.md`.
**Tightened after Part 1's read, on review of PR 233, before any Part 2 number was made:** the stand-in named, how storms are drawn, the order of clipping and joining, missing hours, the early read's cutoff.
**Done Dec 25:** Part 3's description at cfdeac2: K 1.38 (1.12 to 1.77) this winter, 1.61 in early 2024; 1.62 once the stake's smallest boards were counted, on review of PR 235. Part 1 read once at 935039b: **HOLDS** (average miss a storm 7.33" at 16.3, 2.31" at ours, 7 of 7 winters; without the rainy boards 5.61" and 2.22", 7 of 7). Part 2 waits for spring (`research/backtest.md`, "The snow ratio inside Utah's RRFS chart, at Alta").

## 28. Can the 4 am check say more about the drive home? (rules fixed Dec 24 2026, before any change was tried)

**Why.** Aybars asked (Dec 24) for hill-climb loops overnight on what we want to improve. Snow on the road from noon to 3 pm is the weak half of the road forecast: "likely" and "possible" together caught 55% of the snowy hours in the winter it was tested on, against 98% going up (`IMPROVE.md`, `research/drive_check.py`).
**Gate:** the drive-home words on the GO-day page, read at 4 am: leave the hill early, take the slower car, or stay.

**Truth and forecast** as `research/drive_check.py` has them: the state's pavement sensors, an hour snowy when half its readings say snow, ice or frost; the 2 am runs of HRRR and NBM; hours ending 1, 2 and 3 pm; sensors with a reading of about 3 am.
Only what the 4 am check has may go into a rule. Nothing is used that the page doesn't already fetch.

**The one score.** Points an hour, over the number of snowy hours, so 1.00 is every snowy hour called "likely" and nothing else called:

| | snowy pavement | wet or dry |
|---|---|---|
| "likely" | +1 | -7/6 |
| "possible" | +1/2 | -1/6 |
| wet, clear or not known | 0 | 0 |

So "likely" pays only where it is right more than two times in three, and "possible" where it is right more than one in four. Aybars set neither number; they follow what they have said (three false in ten is "a little higher than I'd like") and what the levels now mean.

**Days.** *Tuning:* A, Dec 1 2025 to Mar 7 2026; B, Nov 10 to Dec 23 2026; C, Dec 5 2024 to Feb 28 2025. The rule in use was set on A and B and read on C, so C is no longer unseen. *Set aside:* D, Dec 1 2023 to Feb 29 2024, never pulled or read before tonight. Nine of the eleven sensors reported then (not Denver, not Fraser), and NBM was an older version.
**Starting value** (tuning days): 0.240: "likely" right in 72% of 179 hours, "possible" snowy in 33% of 399. The review found that the draft (0.262, and `drive_check.py` before it) hadn't rounded the forecast to whole degrees and hundredths as the page does.

**The climb.** One change at a time to `app_drive.road(up=False)`, each with its reason written beside it before it is run. A change is kept if all hold, against the best rule so far:
1. The score rises by 0.02 or more.
2. It rises in 95% or more of 4,000 redraws of the days in blocks. A block is a run of days in a row with a snowy road at home time; every other day is its own.
3. It rises in at least two of A, B and C, and falls by more than 0.02 in none.
4. "Likely" stays right in at least 70% of its hours.
5. The drive up is untouched: the code for it doesn't change, so `drive_check.py`'s counts for it stay the same; the numbers the two rules share are not edited.

Every try is logged, failures too. The script keeps, drops and stops by itself: after five in a row without a gain, or at 15 in all. A number inside a rule is tried on a coarse grid of at most three values, counted as one try; the best counts.

**The outcome.** D is read once, start against the rule kept at the end. **PROPOSED** if the score rises there, in 90% or more of the redraws, and "likely" is right in at least 65% of its hours. Otherwise **NOT SHOWN**, and the rule stays as it is. Nothing merges without Aybars's yes.

**Weak spots.** Hours in a row and sensors side by side go together, so this is dozens of storms. Up to 15 tries on the same tuning days will find something by luck now and then; D is there for that. Spots without a sensor (the passes, Floyd Hill, Winter Park, A-Basin) are scored nowhere here.
A rule that uses the morning's pavement is tested with a 3 am reading; the page is also rebuilt later in the morning with newer ones. The 2 am runs only: later ones are not tested.

**Built in** `research/drive_home_climb.py`. **Order:** rules and script reviewed on another model; the climb; D once; the log and result below this line and at the script's end.

**Result, 4 am (Dec 24 2026): nothing kept.** Five tries, five failures (the log is `climb()`'s output at the script's end). The best two gained 0.013 and 0.014 against the 0.02 needed. So the 4 am rule stays, and D was not read.

### Part 2: does a mid-morning pavement reading help? (rules fixed Dec 24 2026, after part 1 and before any mid-morning reading was set beside an afternoon)
**Why.** The page is rebuilt every hour, and Aybars can look again before leaving the hill, but the drive-home words ignore the sensors at any hour: `road(up=False)` never sees one. Nothing tried on the 4 am inputs passed in part 1.
**What changes.** The rule may also use the sensor's reading as a build at 11:30 am would have it: the state most often read in the hour up to its newest reading between 9:30 and 10:30 am, and the pavement's temperature then (readings reach the archive an hour or so late). The forecast stays the 2 am runs', though the page has a newer HRRR by then. Hours with no such reading are left out, so the start's value is counted again on the hours left.
**Everything else as above:** the score, tuning days, keep rule, five failures or 15 tries, D read once at the end if anything is kept, and the verdict. Tries are counted from one again. The first try is the drive up's own rule as it stands, with this reading and the snow the page uses in the afternoon (HRRR's three hours).
**Reach.** It speaks only for spots with their own sensor, and for builds from late morning on. The 4 am words don't change. A build between 4 am and 11:30 is not tested.

**Result, part 2 (Dec 25 2026): PROPOSED.** Ten tries, two kept, stopped by five failures in a row. Score on the tuning days 0.235 to 0.377. On the set-aside winter, read once with the rule frozen (0ad475a): 0.198 to 0.430, above zero in all 4,000 redraws, "likely" right 81%.
There "likely" was snowy in 54 of 67 hours (54 of 79 before), "possible" in 46 of 89 (27 of 106), and the snowy hours called neither fell from 46 to 27 of 127. 70 of its 91 days had the readings; 16 had a snowy road at home time.
Kept: (a) one step down where the road isn't snowy at 10 am and the models average under 1" in three hours; (b) "possible" where it is snowy on pavement at 25 F or colder and they average 0.05" or more. Tried and dropped: the drive up's rule as it stands (calls every snowy morning a snowy afternoon, right 35%), and more ways to say "likely".
In the page's code as `app_drive.again()`, which gives the same answer as the tested rule in all 6,601 tuning hours at spots the page has a sensor for.

## 29. Does NBM put a storm's snow on the right day? (rules fixed Dec 25 2026, before any of these splits was set beside a snow report)
**Done Dec 25: shown at all three distances** (scored once at c82ad80; `research/backtest.md`, "Does NBM put a storm's snow on the right day?"). The rules below are as they stood before the score.

**Why.** The app shares our storm total over its days by NBM's and the NWS grid's 6 h snow (`pipeline/day_split.py`), and nobody has checked that timing (`IMPROVE.md`). **The question:** does NBM put a storm's snow on the right report morning better than an even split does, and how many days ahead does that last?
**Gate:** whether the app shows a day-by-day split at a given distance, and what it says about it. Next use: the storms on the page now.

**The forecast.** NBM's 06z snowfall (ASNOW), 6 h steps, six winters (2020-21 to 2025-26), already on `research-data` (`blend/asnow/`). No download. Shares are worked out by `day_split.py`'s own function, before its rounding.
**The mountains.** The five with a stated report clock (§10): Alta (the Collins stake, branch `climo`), Jackson, Steamboat, Arapahoe Basin and Copper (the private files, estimated reports out). Copper's clock is stated, not confirmed by the resort, so the gain is also printed without it.
**The clock.** A day is 5 am to 5 am MST, as in the app. Alta's stake is read at 4 am, and the resorts' 5 am is an hour earlier in daylight time: both an hour off, left as is.

**The storms, picked by the forecast alone.** We have no record of the windows the app would have had, so NBM's own stands in: 2 or more report mornings in a row with 1"+ each and 3"+ together, among the six whole mornings the run covers.
- **Days ahead** = the storm's first report morning less the run's date: **1 to 2, 3 to 4, and 5.** The app names a box by the day the snow falls, which starts at 5 am the day before the report. So in the app's words these are storms that start **today or tomorrow, 2 to 3 days out, and 4 days out.** Six reports ahead leaves one morning, so it can't be asked. A storm that runs past the sixth morning is cut there; one already under way starts at morning 1.
- **One vote a storm.** At each distance, cases whose mornings overlap are one storm, all mountains together, and it votes with their plain average. A busy stretch can chain into one long storm (27 days at most). That costs votes, it doesn't invent any.
- **What NBM's own window hides.** Snow that fell just outside it isn't graded, so both splits look better than they are. Every morning in it had an inch forecast, so it leaves out our windows with a nearly dry day in the middle, where NBM and even differ most. The lean could go either way.

**What is graded.** Only mornings that all have a report, and only if 2"+ fell on them: a bust has no timing (counted and printed).
- **Main: the part of the storm put on the wrong day.** Half the sum of the gaps between a split's share and the real share, 0 to 100%. Of a 10" storm, 20% is 2" on the wrong day. **The gain** is even's less NBM's, in points. Amount plays no part.
- **Plainer: the biggest day.** How often NBM's biggest morning was the actual biggest (a tie counts for either, in what fell and in NBM), against chance: how often as many mornings as NBM has tied for biggest, drawn at random, would include an actual biggest. So an NBM tie helps chance as much as it helps NBM. An even split has no biggest day, so it gets chance.
- **A third split, the usual shape:** the average real shares by place in a storm of that length, from the other winters. If that does as well as NBM, the boxes aren't telling us about *this* storm.

**Reading each distance.** Whole storms redrawn 10,000 times, seed 20261225. **First match wins:**
1. **Too thin:** under 20 storms, or under 3 winters that count (10+ cases from 3+ storms).
2. **Worse:** the top of the range (2.5% beyond it) is under 0.
3. **No gain worth showing:** the top (5% beyond it) is under 2 points, a fifth of an inch in a 10" storm. The bar is low because NBM's split is itself close to even: 20, 17 and 14 points apart at the three distances, which is the most it could gain if it were always right.
4. **Shown:** (a) the bottom (2.5% beyond it) is over 0; (b) at most one counting winter points the other way, none if only three or four count (`ROADMAP.md` §3); (c) the winters since NBM's July 2022 patch alone gain; (d) NBM beats the usual shape; (e) its biggest morning is right more often than chance. (c) to (e) are signs, not tests.
5. **Not shown:** anything else. Never worded as "no use".

**Three distances, one 5%.** They are read near to far, and a distance can be shown only if every nearer one was. So nothing needs splitting three ways.

**What each outcome changes for Aybars.** Every change is a proposal they decide.
The app's words: "starts today or tomorrow" is 1 to 2 in the tables here, "2 to 3 days out" is 3 to 4, "4 days out" is 5.

| Outcome at a distance | The app, for storms that start that far out |
|---|---|
| **Shown** | The day boxes stay, with one line: "for storms starting [today or tomorrow], the biggest day was right X of 10, Y by guessing". It is about whole days; the day and night halves stay untested |
| **Worse, or no gain worth showing** | The whole storm's total only, no day boxes |
| **Not shown** | The boxes stay, and say timing this far out is not shown to beat an even split |
| **Too thin** | The boxes stay, and say it is untested |

- Storms starting 5 or more days out (first report 6 or more ahead) can't be tested here. They take the 4-days-out outcome if that is worse or no gain; otherwise they say untested.
- The day and night halves of a box, shown on short storms that start within 4 days, are untested at every distance: a morning report can't see them.
- The app quotes the three distances' own figures. Single days are printed beside them and are not quoted: each has its own luck.
- **Proposed: the live 15-storm check in `IMPROVE.md` stays, but as a description** (that page is not edited here). It alone sees NBM v5, the NWS grid and our own windows. Fifteen storms can't settle a gain this small, so its "if no better than even, whole days only" would go, and this table decides instead. **Dropped Dec 26 2026 (Aybars):** too few storms to settle anything.

**The counts (Dec 25, forecasts and which mornings were reported; no amount read).** 90 of 5,425 site-runs lack a step and are out.
| Days ahead | Cases / storms | With every report | Storms a winter, fewest to most | Mornings: 2 / 3 / 4 / 5+ | Middle storm by NBM |
|---|---|---|---|---|---|
| 1 to 2 | 1,581 / 111 | 1,388 / 104 | 14 to 20 | 613 / 289 / 146 / 340 | 12.2" |
| 3 to 4 | 1,033 / 126 | 885 / 122 | 16 to 25 | 281 / 422 / 182 / 0 | 8.5" |
| 5 | 517 / 176 | 448 / 159 | 19 to 31 | 448 / 0 / 0 / 0 | 5.6" |

All six winters count at every distance, unless the 2" rule takes too many. At day 5 a storm is always two mornings, so its question is only "which of the two".

**How small a gain could be seen** (`power`: invented snow on the real forecasts, 400 tries a cell). In 100 tries, when luck is shared by a whole storm / by nothing:
| True gain, points | 1 to 2: shown | no gain or worse | 3 to 4: shown | no gain or worse | 5: shown | no gain or worse |
|---|---|---|---|---|---|---|
| -3 | 0 / 0 | 100 / 100 | 0 / 0 | 100 / 100 | 0 / 0 | 100 / 100 |
| 0 | 3 / 2 | 55 / 82 | 3 / 4 | 70 / 84 | 2 / 2 | 76 / 76 |
| 2 | 33 / 58 | 5 / 5 | 62 / 70 | 4 / 5 | 44 / 62 | 7 / 4 |
| 3 | 68 / 90 | 1 / 0 | 90 / 97 | 0 / 0 | 85 / 92 | 0 / 0 |
| 5 | 97 / 100 | 0 / 0 | 100 / 100 | 0 / 0 | 100 / 100 | 0 / 0 |

So a gain of 3 points (0.3" of a 10" storm) would probably be seen and one of 5 almost surely. The scatter of invented snow is a guess, and each distance was tried alone: the near-to-far order makes the farther two a little harder to show.

**Weak spots.** NBM here is version 4; version 5 has been live since May 2026. The NWS grid isn't in the archive, so the app's average of the two is not what is graded. Daily reports say nothing about the day and night halves of a box. The 06z run is older than the one the app reads at 10 am. A report is one stake or plot, and wind moves some of its snow.
**Rejected.** Our own past windows (too few). Other cutoffs, distances or groupings after a look. Grading inches: that mixes in the amount, which NBM's shares are not used for.

**Order:** (1) these rules and `research/day_timing.py` with `counts` and `power`, which read no amount (done Dec 25); (2) review on another model; (3) `score --reviewed`, once; (4) the page (`research/backtest.md`), reviewed. Tests: `pipeline/test_day_timing.py`.

## 30. How much snow does a warm, wet storm make at Alta? (definitions fixed Dec 25 2026, before the storms were drawn up)

**A description of the measured record. No forecast is graded and nothing is "held out".** **Why.** One storm (`utah-2020-02-05`: 33" from 5.52" of water, 6 to 1, forecasts implied 12 to 14) left `IMPROVE.md` asking for a card. **Gate:** turning a storm's forecast water into inches at Alta, next on any mild, wet storm there.

**Already seen, so this is not blind.** §24 read snow for water against temperature on half-day boards in 13 winters (2004 and on, tuning) and 7 set aside: 11.7 to 1 near -9 C at 400 m over the stake, 9.0 near -7, 7.9 near -5. §23 read storms' snow and water with GFS temperature in 2021-22 to 2025-26, §26 the fluff of northwest and other days in 2004-05 to 2018-19 (10.6 and 10.4 to 1 when warm), and "Ratio at Alta-Collins by temperature" gives 11.3 for days at -5 to -10 C and 8.1 above. So about 8 to 10 to 1 is expected. New here: whole wet storms, the spread between them, wetness, flow, layering.

**Data.** Collins daily record (branch `climo`; report day 4 am to 4 am), winters 2004-05 to 2025-26. Nothing new is pulled. Temperature and wind at 700 mb: to spring 2024, Salt Lake City's balloons on §24's half-day boards, read on the line between the stake (2,945 m) and 400 m over it at 3,000 m, the middle height of 700 mb on such days; then GFS's first hours (`research-data` `backtest/l0_700`). The two were set beside each other with no snow in view: 0.6 C apart on a typical board, balloons 0.3 C colder.

**Fixed:**
- **Storm:** report days in a row with 0.10"+ of water each (§23's), the first from Nov 15 to Apr 15. **Wet:** 2"+ of water in all; **very wet:** 3"+, a part of it. 1 to 2" is printed beside it.
- **Temperature:** the average over the storm, weighed by the stake's water. A storm whose boards with a balloon hold under 80% of its water is left out and counted.
- **Bands:** warmer than -5 C; -5 to -7.5; -7.5 to -10; -10 and colder. **"Warm" is warmer than -7.5 C.** Reasons, not results: -5 and -10 are the lines our cards and tables use; at -7.5 the crest is near -10 C, too warm for the big-flake zone (-12 to -18 C) unless cloud is deep, and rime and wind do the work; Feb 2020 (about -6) is what prompted it, so it falls inside by design.
- **Flow:** direction of the water-weighted average wind, as a vector. Northwest 280 up to 340 deg; southwest and west 200 up to 280; the rest is other.
- **Ratio:** a storm's snow over its water. For each group: storms, winters, median, middle half, the range of 8 in 10, and all snow over all water. **A group under 10 storms is printed and not read.**
- **Layers:** (a) the storm's half-day boards put in order of temperature and cut into thirds of the *water*: the share of snow in the warmest and the coldest third (winters with boards); (b) **colder finish:** the last report day at least 1 C colder than the rest and its ratio at least 10% higher; upside-down is both the other way. One-day storms are left out.
- **By day, for the part of a storm:** every report day of 0.25"+ in a wet storm, by the same bands.

**Beside them, never deciding:** the storm's wettest three days in a row, for our 2 and 3 morning totals and so that a long run of light days can't pass for a wet storm; warm storms cut in half by wind speed and by water a day; what Utah's published formula and the chart's bend (§24) make of the same storms' water, board by board; NBM's snow over NBM's water on the 33 storms of `research/pick_alta_low.py`, by band.

**What would lead to what.** (1) **A ratio line** for warm wet storms: 10+ storms in 3+ winters; the median at least 20% under the colder wet storms' with a 90% range (storms redrawn) that leaves out 0; three in four of the warm storms under 12 to 1; and `ROADMAP.md`'s season check, on the season's warm median against all colder wet storms' median. (2) **Its own northwest card** only if warm northwest storms number 10+ and their median is 15%+ away from the warm southwest and west storms', the 90% range leaving out 0. If not, one line for any wind. (3) **A lower number for 3"+** only with 10+ storms on each side, 10%+ and the range leaving out 0. (4) Layers: a line only if a colder finish came in under a third or over two thirds of 10+ warm wet storms. Anything else: no line, and the page says so. At most *working* by the ladder.

**Weak spots, known now.** One stake; boards settle up to 12 h. Picked by what fell, not by a forecast, and an error in a storm's measured water moves both its wetness and its ratio. The temperature is what happened; a forecast's holds to about 3 days (§24). **Built in** `research/warm_wet_alta.py`.
**Done Dec 25:** (1) yes, 9.3 to 1 against 14.0; (2) no, close; (3) no; (4) no line. The ratios are in `playbook/sites/alta-snowbird.md`, never as a multiplier: forecast water often runs short at Alta. A trial card checking a forecast's snow against its own water was tried in a dry run and dropped: it moved no number and would not have started on February 2020 (`research/backtest.md`, "How much snow a warm, wet storm makes at Alta", with what would reopen it). Added after the look, and marked so there: a fit with wind, the finish's size, and the average miss by tool.

## 31. The January 3 short-range review: what it reads, and what would change (rules fixed Dec 25 2026, revised Dec 26 after review, before any result was read)

**Why.** On Sun Jan 3 2027 Aybars renews, narrows or drops the short-range trial (`pipeline/SCAN.md`, "Short-range guidance trial"). **These rules give a recommendation; the choice is his.** Thin evidence means keep: "Why drop the short range trial? That may matter for my tier 3 day trips" (Aybars, Dec 21).

**Three weeks can't say which model is closer.** That takes three seasons and 20+ storms that aren't ties (`ROADMAP.md` §3; §6). **No resort's winner is named from fewer than 20 snowy mornings (1"+ reported), so none is on Jan 3** (20 mornings at most, dry ones included); from 20 it is a description.

**Not blind to.** From `research/backtest.md`: both models ran wet this fall; HRRR sat farther than NBM at A-Basin and Copper in four past winters and ran about 2" low on Alta's bigger nights; §20's hint. Of this winter: eight trial entries, all Colorado (Dec 14, 15, 21, 25); three marks in the storm logs, seen by accident while counting them (one look "helped", one "helped a little / unchanged", one table line saying something ran "2" low, then 0.9" low"); the northwest-flow card's line that the RRFS mean ran about 30% low at Alta on Dec 12; 5 snowy mornings of 11 at Copper and 6 of 11 at A-Basin; 2 runs of gauge-wet days, Dec 12 to 24. The minimums were picked knowing these.

### Timing by hour, Colorado: did the looks help?
- **Window:** one resort and one ski day, from Dec 14. **Eligible** if an update's `Short-range check:` line lists it (a listed site means the next ski day unless the line names another) or it has an entry. Each is *looked at* (one look is enough), *deferred* (only `deferred` entries) or *missed* (no entry, or no run covered it). **Storm:** ski days in a row with an eligible window.
- **Each look is judged by its own entry,** the provisional call against the final one written there, so a later change from other sources is never credited to it. Only a change of **decision** counts: verdict, resort, day, or hours to ski or leave. A new number alone is "nothing changed".
- **Helped,** by what was reported: a verdict moved toward GO and 6"+ fell, or toward SKIP and less did; the new resort or day got 1"+ more than the old; or, for hours, the snow fell on the side of opening the final call said (hourly gauge, stake camera or his word). **Hurt** is the reverse; anything else is no difference.
- **A switch of resort or day is one change,** counted once, in the window of the pick it left.
- **Net per window:** helped, hurt, no difference (also when it was both) or nothing changed. **Unknown,** counted but not judged: every look lacks a provisional call, or its change has nothing to check it against.
- Someone who didn't write the entries judges, from the logged numbers and not the log's own "helped".
- **Cost** is said and decides nothing: plumes on the `runs:` lines, plus HRRR frames an entry names. Unnamed frames go uncounted.

| First match wins | When |
|---|---|
| **Too thin: keep as now** | under 10 judged windows or 3 storms. Any harm is still said |
| **Drop** | hurt in at least two more windows than it helped |
| **Keep** | helped in at least one, and in at least as many as it hurt |
| **Narrow** | anything else, "nothing changed" throughout included: one look, at 5:15 pm, for the next day's pick |

**Counts are cumulative from Dec 14.** The first review that reaches 10 windows in 3 storms, Jan 3 or a monthly one after it, decides. Still thin on Apr 30 2027: it is put to Aybars as it is, with the counts. If over a quarter of eligible windows were missed, fixing that comes first: a missed look is no evidence against a model.

### Amounts at Copper, A-Basin and Winter Park: §18's winter label, per model
Read once, on Jan 2, for Dec 12 to Jan 1 (`TODO.md`); never rerun.
- **Under 5 runs of gauge-wet days** in its `counts` step: the label is said as a description and changes nothing. Five is our own judgment; a snowy winter without dry breaks can fall short too.
- **"Ran wet" again: timing only** is proposed. This is the "change to how a brief reads that model's amounts" §18 allows: that model's amount is not quoted alone and is no support for going higher. It speaks for water at the four gauges together (none at Winter Park's resort point), never that NBM is closer.
- **Not "ran wet" again:** as now, a model's amount moves ours only with a reason and other support.
- **The next morning's average keeps both its RRFS chart and its HRRR third either way;** its own 20-storm line in `TODO.md` decides it.

### Also on Jan 3
- **Said, whatever the outcome:** §18's fall line for each model, and §20's hint for averaging RRFS snow at Utah's ratio with NBM, which carries no weight (§11 decides). Both are worded in `research/backtest.md`.
- **Kept as now, not judged:** Alta and Jackson trip checks (no trip was in play), Steamboat amounts, and the line that says HRRR and NBM are far apart (no saved field counts it).
- **Asked: HRRR's 2" low lean at Alta.** Both measured winters show it. Where HRRR's overnight snow at Alta is quoted alone, and it or NBM says 3"+, add "HRRR has run about 2" low here on such nights (two winters)"? Never a correction. It comes out on Apr 30 if, over 20+ such mornings, HRRR's average miss is not low.
- **Asked: keep the evening number's start on the 12z NBM,** about 12 hours old by design at 5:15 pm and the only one tested? Run and reading time are on file at A-Basin and Copper (the `nbm-alone` row's note, `live/forecasts.csv`); elsewhere only the newest NBM on the page is (`runs.nbm.run`, `live/updates/`).

**The review may not conclude** that a model is closer; that agreement is skill; that "too thin" or "neither shown" means fine, or useless; or anything about Jackson or Alta trips, or about inches of snow from water. "Inside 60 hours" (`playbook/model-trust.md`) keeps its status.

**If he drops it,** the looks and their images stop. The RRFS charts are still fetched and saved (`rrfs_sites` stays): §11, §27 and the average are built on them.

## 32. Is the newest European run closer than the average of the last few? (rules fixed Dec 26 2026, revised the same day after review, before any of these runs was set beside a gauge)

**Why.** The app now shows four European (ECMWF) single runs a day, with the two before each. When the newest one jumps, nothing here says whether to believe it. `playbook/model-trust.md` tells a brief at 4 to 6 days that
"agreement and trend matter more than any number"; that has never been tested. **Gate:** how a brief, or Aybars at the Storm track and Total snow maps, reads a run that disagrees with the ones before it.

**Seen before the rules were fixed.** The source's coverage, by counts. The Dec 25 checks of one 06z run against ECMWF's own files. §14's result (ECMWF's ensemble mean closer than GEFS's) and §21's. Nothing on run against run.
From the literature (abstract only): Hamill (2003, *Weather and Forecasting* 18, 933-937) found that extending a trend across runs had little value, in 23 years of an older American model's temperatures. Averaging runs of different start times
is an old, cheap way to lower the average miss, partly just by smoothing. So an average that wins here is no surprise; the guard below asks if it wins by more than smoothing.

**Data.** Open-Meteo's Single Runs API: every 00, 06, 12 and 18z run of the 9 km ECMWF single run, hourly water at the nearest grid point, free (CC BY 4.0). About 1,200 runs, a few MB, instead of 9 GB of ECMWF's own files. The source's 3-hour steps past hour 90
and 6-hour steps past hour 144 are spread over the hours, which only matters at a day's edge.
- **First, five runs are set against ECMWF's own files** (`run_archive.py check`): 00z Jan 15 2025, 18z Mar 5 2025, 12z Jan 6 2026 and 06z Feb 10 2026 on the 0.25° files, 06z Dec 14 2026 on the 0.1° ones; one with under an inch of water over the six gauges
  gives way to the next day's, as does one with a file missing. Each passes if its steps match best with no shift in time (tried: 1 and 3 hours either way), the correlation is 0.90+, and, on the 0.1° run, the total is within 10%. **Any run that fails stops the test** until the reason is found.
  *Run Dec 26, before any gauge was read:* every run's best match is with no shift, and the 0.1° run matches at 0.98 with 3.16" against 3.11". Two of the four 0.25° runs fell under 0.90 (0.898 and 0.800). The likely reason is the coarser file: one point of it stands for a
  quarter degree of mountains. Set against the average of nine of the service's points over that area, the two match at 0.96 and 0.94. The 0.90 line was not moved; the nine-point step was added after the failure, and passes only at 0.90+, with no shift, and ahead of the
  run six hours older read the same way, since averaging alone lifts a match. The page is on `research-data`, `newest-run/source-check.md`.
- **Two winters, 2024-25 and 2025-26,** one model version throughout: cycle 49r1 began Nov 12 2024, 50r1 on May 12 2026. This winter runs on 50r1 and is not read.
- **Gauges, days, regions, gaps:** §14's, its two second reads left out. Water, not snow. Utah, Jackson and Colorado count a third each.

**What is compared.** An issue time is the start of a run, T, on UTC date D, from D = Nov 14. A window covers the gauge's own days D+a to D+b and ends by Apr 15. Every forecast compared at T is of the same days and was out by the time T's run was.
| Window | Runs | Newest | The average it meets |
|---|---|---|---|
| **Days 3 to 4 (the main question)** | all four a day | the run started at T | T's and the two before it, 6 and 12 h older: the three the app shows |
| Days 1 to 2 (supporting) | all four | same | same |
| Days 6 to 8 (supporting) | 00z and 12z | same | T's and the two whole runs before it, 12 and 24 h older |

Day 5 is left out because the 06z and 18z runs stop at hour 144. If any of the three runs is missing or blank in the window, the row is dropped and counted.

**One factor for all:** each place and window's gauge total over the three-run average's total in the *other* winter, given to the newest run and the averages alike. It takes out the grid's own dryness and can favor neither side.

**Score.** §14's: average miss over every row, dry ones included, divided by the place's average gauge water, regions a third each. **Gain** above 0 means the newest is closer; below 0, the average, each against the other's miss, so both meet the same bar.
Range: whole 10-day blocks of issue dates redrawn within each winter, all places together, factors refitted, 10,000 times, seed 20261226.
**The smoothing guard:** each side is refitted by a straight line on the other winter (least squares, per place and window, nothing below 0), so both are as smooth as serves them best, and scored again. A winner must also be ahead there.

**Reading, first label that fits.**
- **The newest / the average is closer:** the 95% range clears 0, both winters point that way, the guard agrees, gain 5%+.
- **... slightly closer:** the same with a gain under 5%. Said as "true but too small to change a reading".
- **About the same:** the whole 95% range inside 5% either way.
- **Not decided:** anything else. Never worded as "no difference".

**After a big jump (the decision itself; each window read separately).** A jump: after the factor, the newest is 1.5+ times the average of the two earlier runs, or they are 1.5+ times it, and they are 0.30"+ apart at a place.
A region's issue time scores the average miss, in inches of water, over its jumping places, for the newest, the three-run average and the two earlier runs' average. **One vote a storm:** in each region the first jump to come in counts,
and every other within the next 5 days is dropped; then the next first. Not the widest, which would need later runs to know. The regions' storms are pooled. Ranges as in §14: 95%, whole 10-day blocks, all regions together.
Days 3 to 4 is the main reading here too; the others are marked supporting.
- **Under 20 storms: counts only,** no miss and no range.
- **Follow the newest:** its miss is smaller than the average's, the range of the difference clear of 0, both winters the same way, and it is no larger without the factor, since the app's maps carry none. **Use the average:** the mirror.
- **Keep to the two earlier runs:** takes the place of "use the average" where the average's miss is also larger than theirs, that range clear of 0 too, and no smaller without the factor.
- **Otherwise: not decided.** All three misses are printed.
- There is no smoothing guard here, on purpose: after a jump the choice is which number to go by, and an average that wins by hedging is still the better number. A reading of "use the average" says so, and never that the jump was wrong.
- Jumps up and jumps down are printed apart, with counts and no label.

**Printed beside, no verdict:** the average of two runs, and of four (days 1 to 2, and 3 to 4 without the 00z issue times, where the fourth run back stops short), each with the newest on the same rows; the newest against the one run before it, by start
hour, which says what an 06z or 18z run adds; each region; windows where the newest and the average of three come to 0.50"+ on average; and, on 00z runs for days 1 to 2 and 6 to 8, §14's saved ensemble mean beside the newest and the average, each with its own factor.

**What a result can do.** One proposal to Aybars: a line on how a brief and the app's two maps read a jump, and what to do with the trend card at 4 to 6 days. Nothing in `playbook/` changes here.
**It can't say** anything about days 9 to 15, snow ratio, where a storm track goes, the ensembles' own trend, other models, or this winter's model version.

**Weak spots.** Two winters is few, and each factor rests on one. The rows overlap heavily; the 10-day blocks are the guard, about 30 of them. The reviewer's trial on invented data put the 95% range at 2 to 4 points either side: a true gain of 10% was called every time, 5% two times in three or better, and a tie was called for a side under one time in ten. The jump
reading is weaker: "not decided" is likely unless the gap is large. Nearest grid point on a 9 km grid. The archive is a third party's copy.
The guard's line is fitted by squares and scored by plain miss, the usual shortcut.
"First jump" depends on 1.5 times and 0.30", taken from §14 and not tried at other values. A half-inch storm that every run missed the same way counts for neither side.

**Order of work.** (1) `run_archive.py`: the pull and a coverage page, counts only, with the check against ECMWF's files. (2) `run_score.py`, tested on invented data: a planted better newest run is found, a planted better average is found, runs that are
all alike read "about the same", swapping sides flips the sign, a factor never uses its own winter, a storm's vote never looks ahead. (3) These rules and both scripts reviewed; then one run and one reading in `research/backtest.md`. One PR.

## 33. Does the Total snow map read low at Copper, A-Basin, Winter Park and Steamboat? (rules fixed Dec 26 2026, revised the same day after review, before any of these snow amounts was set beside a resort's report)
**Done Dec 26: reads low at all four, and the factor helps at all four** (scored once at 90598cc; `research/backtest.md`, "Does the Total snow map read low at the Colorado resorts?"). The rules below are as they stood before the score.

**Why.** The app's Total snow map draws the European (ECMWF) single run as it comes. Its table gives Alta and Jackson a corrected number too; its words say Colorado runs low by a fifth to a half "at the four gauges we checked" and that nothing is raised there.
That was water at gauges, two of them well off the resort, and never inches of snow. **Gate:** whether a Colorado row of that table gets a corrected number, and what the words under it say. It is read for Colorado day trips.

**Seen before the rules were fixed.** §32's result (the run held 45 to 84% of the water at four Colorado gauges, two winters); NBM's and HRRR's snow against these resorts' reports in older sections; how many mornings lack a report. Nothing on this run's inches against a report.

**The map's number, rebuilt for past runs.** Every 00z run, for report mornings Nov 14 to Apr 15 of 2024-25 and 2025-26 (one model version, 49r1).
- *Snow water* from Open-Meteo's Single Runs API, from the model's own 9 km points that the map blends into each resort's number, by the map's own weights (points under 4% left out).
- *Snow ratio*: the map's own code (`app_maps.ratios`, Utah's 2025 formula) at the stake height the map uses. Past runs' own upper air would be some 60 GB, so it comes from Open-Meteo's joined-up record of each run's first hours. So temperatures here are nearly right, where the map's are a forecast.
- **First, against the map itself, no report read** (`check`): the five wettest 00z runs of this fall by the run's own water, 5+ days apart, rebuilt with `app_maps.total`. Each resort's five runs together must be within 10% of the map's inches for hours 12 to 132. If not, stop until the reason is found.
  *Run Dec 26:* 1.03, 1.01, 1.00 and 1.00 of the map's inches at Copper, A-Basin, Winter Park and Steamboat. For hours 132 to 252 it is 0.95, 0.93, 0.91 and 0.88, nearly all of it from the ratio: those runs forecast colder air than came. So past five days the map's own inches run a little higher than ours here.

**The reports.** The resort's own morning number (private file, estimated mornings out, both sides then blank), counted from 5 am to 5 am MST.
- Copper's 5 am clock is stated but unconfirmed, Winter Park's isn't stated, and that a date means the morning of the report was checked only at Alta. **So dates come first:** in both winters the run's next-morning snow must match the report best on its own date, not a day either side. A resort that fails is not read.
  This catches a date that is off by a day, not a clock that is off by hours: in the reviewer's trial a report clock 6 h off passed 9 times in 10, one 12 h off about 1 in 4 to 1 in 2. Over a winter's total a few hours matter little.
- **Steamboat's number is its mid-mountain headline** (about 9,080 ft); the map's row is for the summit stake (10,384 ft), which usually gets more. So "reads low" there is a floor, and anything else, "reads high" included, is "not settled" for that row.
- **Which mornings are missing matters.** If big ones go missing more often, R comes out too low; small ones, too high (the reviewer's trial: 0.84 to 0.88 and 1.02 to 1.07 where it should be 1). `counts` prints the share without a report by the map's own snow that morning. Where the 3"+ share differs from the under-1" share by 15 points or more in the same direction in both winters, the reading says which way R leans. It changes no label.

**What is compared.** Morning k is the 24 h ending 5 am MST, k days after the run's date. **R = reported inches over the map's inches,** both only on mornings with a report. Over 1, the map reads low.
- **Storm R (the main number):** all runs whose own first five mornings come to 3"+, counted before any morning is blanked for want of a report. That is when anyone reads the table, and the run picks them, never the report. Mornings 1 to 5 together. A run in the season's last five days is picked on the mornings up to the last report; a storm run with no report at all is out.
- **Whole-season R:** every run, dry ones too. It says if the run is short of snow at all; Storm R can be lower, because a forecast of a storm is sometimes wrong.
- Both winters count half each (the geometric mean). Range: 95%, whole 10-day blocks of runs redrawn within each winter, 10,000 times, seed 20261227.

**Label, first that fits, each resort alone.**
1. **Dates do not match,** or **Too thin:** under 60 reported mornings, or storm runs in under six 10-day blocks, in either winter.
2. **Reads low:** whole-season R is 1.10+ in both winters; Storm R is over 1 in both and 1.10+ together; both ranges are clear of 1.
3. **Reads high:** the mirror (1.10 becomes 0.91).
4. **Not decided:** anything else. Never worded as "fine".

**Only "Reads low" can lead to a raise,** and only if it helps: on storm runs' five-morning totals, with the factor from the *other* winter, the squared miss must be smaller than with none, both winters added up. (Asking for it in each winter was tried on invented reports: a true 1.8 then passed only half the time.) Squared, because the factor aims at being right on average.
The plain average miss favors low numbers, since big days are rare: on invented reports it turned down most raises that were right. It is printed beside.
- **The factor** is Storm R of both winters together, to the nearest 0.05, times Utah's total. It is one number for snow, so it takes in the short water, the ratio and where the stake sits, and says nothing about which is to blame.
- **Beyond five days:** the raised number shows past hour 132 only if it also lands nearer, in inches, to the reported total over mornings 6 to 10 in both winters, with our inches there first brought up to the map's by `check`'s ratios. Past hour 252 nothing was tested, and the table would say so.

**What each outcome changes.** Every change is a proposal Aybars decides.
| Label | The table under the map |
|---|---|
| Reads low, and the factor helps | "About X\"" under that resort, as Alta and Jackson have. At Steamboat it says "mid-mountain; the top usually gets more" |
| Reads low, factor doesn't help | No number; the words say it reads low and that a single factor didn't fix it |
| Reads high (not Steamboat) | No number is lowered here; the words say so, about storms |
| Not decided, too thin, dates, or Steamboat reading high | No number; the words say it isn't settled there. "Colorado runs low too" stays only where this supports it |

**Printed beside, no verdict:** R for each of mornings 1 to 5; next-morning totals; Kuchera's ratio; the average Utah ratio; December to March alone; runs of 6"+; and this fall's reports (Nov 14 to Dec 15 2026), the only ones on the model version now live (50r1).
**That last one can neither give nor take away a raise:** it is a month. If a raise is live, it is read again on this winter's 50r1 runs by these rules after Apr 15 2027, and comes off any resort that no longer reads low over the season.

**It can't say** anything about other resorts, single storms, days past 10, the map's colors away from these four points, or which part of a miss is the stake.

**Weak spots.** Two winters, and last season's model version. Runs a day apart hold the same storms; the 10-day blocks are the guard, about 16 a winter. About a third of mornings have no report, maybe not at random. A report is one stake, read by hand, and settles or drifts.
Nearly-right temperatures make the ratio here a little better than the map's own.

**What the labels do on invented reports** (`power`, 100 tries each: the real next-morning snow, with a storm's luck, a day's luck, a tenth of the snow unforecast and three mornings in ten missing. The invented snow follows the run about as closely as the gauges' water did in §32's data: 0.61 to 0.75 against 0.56 to 0.82 for five-day totals).
| True whole-season R | Reads low, and the factor helps | Reads high | The factor given, middle |
|---|---|---|---|
| 0.8 | 0 | 50 to 79 | |
| 1.0 | 0 | 6 to 14 | |
| 1.1 | 0 to 1 | 0 to 5 | |
| 1.25 | 5 to 15 | 0 | 1.30 to 1.45 |
| 1.5 | 34 to 60 | 0 | 1.45 to 1.52 |
| 1.8 | 71 to 88 | 0 | 1.60 to 1.75 |
| 1.6 one winter, 1.0 the other | 1 to 6 | 0 | 1.40 to 1.60 |

So a wrong raise is rare, and a true shortfall of a third or less will mostly read "not decided". A modest shortfall that does pass has been helped by luck, and its factor is then too big. "Reads high" can come out at a true R of 1, because a forecast of a storm tends to be too high; so it is worded about storms only.
A first set of lines (plain average miss, a wider bar, an "about right" label) was changed after this trial and before any report was read.

**Order of work.** (1) `research/single_run_snow.py`: the pull, `check`, `counts` and `power`, none of which reads an amount of reported snow; tests on invented data in `pipeline/test_single_run_snow.py`. (2) These rules and the script reviewed on another model. (3) `score --reviewed`, once, where the private file is; one reading in `research/backtest.md`, reviewed. One PR.

## 34. Which past storms skied best, and could we have known? (rules fixed Dec 25 2026, revised the same evening after review, before any storm was scored)

**Why.** Aybars, Dec 25: no chase of theirs has been a snowfall bust. What went wrong was warm or dense snow, wind, terrain that stayed closed (Mineral Basin opening after they left), and the season's best days falling in a storm they passed over for a bigger one. Our tests so far grade inches. **Gate:** a Tier 1 or 2 trip's dates and place, next at the first Utah or Jackson WATCH; "Decide which storms deserve a chase" uses the day measure below.

**Already seen, so not blind.** The `Skied` column of `cases/INDEX.md` with the 700 mb wind and temperature beside it (the 25 kt line below was picked with it in view, so the cases can't test it); §30's ratios by temperature; how many fresh days each winter has. No storm list, day score or forecast has been looked at.

### The day measure
A **ski day** D is the day the lifts run. N1 is the snow in the 24 hours to that morning's report, N2 the 24 hours before those. Four checks, each yes or no:
1. **Fresh:** N1 is 6" or more (Aybars's own bar for a drive), or N1 and N2 together 10" or more, so that a clearing day after a storm counts.
2. **Light:** the top layer (N1 if 3" or more, else N2) holds at least 11" of snow per inch of water, and is not over a quarter denser than the layer under it when both are 3" or more. 11 sits between §30's warm storms (10 and under) and cold ones (14); Aybars's "not some 9:1 slop".
3. **Calm enough:** the 700 mb wind averages under 25 kt over 5 pm the day before, 5 am and 5 pm that day (a window from 4 am the day before is printed beside it). On a ridge that is about 26 mph, where avalanche observers' "strong" starts.
4. **Stays cold:** -3 C or colder at 700 mb at 5 pm that day. Warmer than that, Alta's base and Jackson's mid-mountain are above freezing.

**Good day:** all four. **Closures** (the canyon or the resort shut past 10:30 am) come only from `cases/`, which know mostly the big storms and Aybars's trips; so questions 1 and 2 are printed with and without them, the count without them is the reading, and 4 to 6 never use them. The measure undercounts storm days whose snow falls while the lifts run, and says nothing about trees, crowds, base depth or flat light.

### Data
- **Alta/Snowbird:** the Collins stake (`climo`; row D-1 is the 24 hours to 4 am on D), winters 2004-05 to 2025-26, Nov 15 to Apr 15; a date with no row is dry if Snowbird's gauge (SNOTEL 766) gained under 0.1" that day, else unknown, and no day or storm that needs it is scored; Salt Lake City's balloons at 5 am and 5 pm MST for wind and temperature.
- **Jackson:** Rendezvous Bowl's daily snow (`research-data` `rendezvous-bowl/`); which 24 hours a row covers is settled first, by lag against Phillips Bench's water. There is no daily water in the Bowl, so **Light** is the 700 mb temperature over the top layer's 24 hours, colder than -7.5 C (§30's line), with no test against the layer under it. Wind and temperature, each hour from the latest run before it: the first 48 hours of NOAA's GEFS control runs (one model version, reforecast then live; none for 2019-20, left out). At Alta both versions of the checks are run and their agreement is printed before Jackson is read. **Jackson is the weaker record: it can support a reading made at Alta, not make one.**
- **Colorado:** no public daily snow and water at the resorts, and those trips are decided the night before. The case ratings are listed, nothing more.
- **Forecasts:** the same GEFS control runs, 00z, every other day, 700 mb wind and temperature and 6 h water to day 10. So a storm's leads are 2 or 3, 4 or 5, and 6 or 7 days before its first ski day. An older American model: today's European should do at least as well, and that is not shown here.
- **Openings:** no archive of terrain openings was found (Alta, Snowbird, Jackson, UDOT, the web archive is out of reach). Snowbird Alerts and Alta Alerts on X post them to the minute, since November 2017; they need a signed-in reader. If read: for each storm from 2017-18, whether Mineral Basin was posted open by 11 am, later, or not at all on each of its days; a day with no post is unknown. Description only.

### First, does the measure match how it skied? (read before anything else)
The Utah Avalanche Center's morning forecasts say how the snow rode. For 150 fresh days drawn at random (seed 34) from 2012-13 to 2025-26, a script first keeps only the sentences of that morning's and the next morning's text that speak of riding or the snow surface (a fixed word list in the code) and removes every number; a reader who does not know the checks rates what is left 1 to 5, else "no statement". A second model rates 40 of them again. **It holds** if a good day outranks another fresh day at least 65% of the time (ties half) with the 90% range over 50%, on 60+ rated days, and the two readers are within a point on 80% and agree in rank at 0.5 or better. How well the inches alone (N1 plus N2) rank the same days is printed beside it: if the checks do no better, the page says so. This tests Light, Calm and Stays cold, not Fresh or closures. If it fails, the storms are listed as a description, no forecast question is read, and the page says the measure failed. Each check is also printed alone, so a useless one shows.

### Storms and questions
**A storm** is the three ski days in a row with the most snow on their morning reports, 20" or more (the low end of Aybars's target), taken from the largest down, first days at least five apart; ties go to the later window. It is **judged** on those three days and the next one, since the clearing day is often the best. **Skied well:** two or more good days (their "2-3 good days"); **mixed:** one; **disappointed:** none. Its **reasons** are every check failed on two or more judged days, else "mixed causes".
1. **Is the biggest the best?** For each winter: did the snowiest storm have the most good days (a tie counts), and how many storms had strictly more?
2. **Why do big ones disappoint?** Share that skied well, mixed, disappointed, and the reasons.
3. **Which days?** Good days for a three-day trip that starts 2 days before to 4 days after the storm's first ski day.
4. **Seen ahead?** For each lead, two flags on the forecast for the storm's own days: *warm* (its water falls warmer than -7.5 C on average) and *windy* (25 kt or more on average), both from 4 am before the first judged day to 5 pm on the last. A storm had the **warm problem** if Light or Stays cold failed on two or more judged days, the **wind problem** if Calm did. Model offsets from the measured values are taken out by lead, from the other winters. **Seen in time** if, at 4 or 5 days, at Alta, the flag was up in 60% or more of the storms with its problem and 30% or fewer of the rest, in both halves of the winters (2004-05 to 2014-15, and since), with 10+ storms on each side in each half; under that it is a description. The other leads are descriptions.
5. **Would it have moved the trip?** Trips start 2 days before to 2 days after the storm's first ski day, picked at 2 or 3 and at 4 or 5 days' notice by (a) the most forecast snow on its three mornings; (b1) one day after (a), (b2) two days after; (c) the most forecast good days. Forecast snow is water times 8 (700 mb warmer than -5 C), 10 (-5 to -7.5) or 14 (colder), scaled to the stake on the other winters; ties go to more snow, then to the earlier start; no trip starts sooner than the day after the run. Scored in measured good days a trip, beside the best possible. **Worth using** if (c) at 2 or 3 days adds 0.3 or more good days a trip over (a), the 90% range (winters redrawn) leaves out 0, and three in four winters with 3+ storms do not point the other way. Everything else in 5 is a description.
6. **Which place?** On the same dates, the good days at Alta against Jackson, and whether the forecast's pick beat always choosing Alta. Description.

**What would lead to what.** 4 or 5 passing: a rule card for picking a trip's dates, at most *working* (`ROADMAP.md` §3), and its words sent to the owner of `pipeline/SCAN.md`. The storm list goes to "Decide which storms deserve a chase" either way. Anything else changes nothing, and the page says so.

**Weak spots, known now.** Storms are picked by what fell, so a forecast that missed the storm altogether still counts its flags; the free-air wind is not the wind on a run; one stake; the reader's words are about the backcountry; 4 and 5 try several cells, all printed. **Built in** `research/storm_ski.py`.

### The lead's one test: does "cold and calm" 4 or 5 days out pick the better-riding days? (rules fixed Dec 26 2026, revised the same night after review, before any of these days' words were read)
**Why.** The one useful thing in the reading came after the look: storms forecast cold and calm skied well about twice as often. It may go in a brief only if it also picks days nobody has scored or read. **Gate:** whether Aybars is asked for a rule card, before the next Utah WATCH.
- **Days:** the Alta fresh days of 2012-13 to 2025-26 left after the words test's 150 (409; 378 with a run 4 or 5 days before). Their words are cut by the same script, numbers out, and rated by the same instructions (`research-data`, `storm-ski/RATE.md`): Sonnet 5.6 every day with words, Opus 5.6 sixty of those (seed 340, picked by `rest`), each in a folder that holds nothing else. 113 of the 378 sit next to a day already read and share a bulletin with it, so the other 265 are also read alone.
- **Forecast:** the run 4 days before the ski day, else 5. **Cold:** the water of the 48 hours to that morning falls at -7.5 C or colder on average. **Calm:** 700 mb wind under 20 kt on average over 5 pm the day before, 5 am and 5 pm. Offsets out by lead from the other winters. Cold and calm = both.
- **Why 20 and not 25:** tried on the 104 days already read, 20 kt named the better-riding day 68% of the time and 25 kt 59%; a forecast that far out seldom reaches the full wind. 25 kt is printed beside, as is each half alone and the 2 or 3 and 6 or 7 day leads: descriptions.
- **It passes** if a cold-and-calm day outranks another in the ratings 60% of the time or more (ties half), the 90% range (whole winters redrawn) is over 50%, on 150+ rated days; both halves (to 2018-19, since) are over 50%; the 265 alone are over 50%; and it beats forecast snow (two mornings of model water times §34's 8, 10 or 14, over or under the middle rated day) by a margin whose range is wholly above 0. **No test,** and the lead stays a lead, if under 150 days are rated or the two readers miss the first test's bars (within a point on 80%, rank 0.5).
- **Pass:** Aybars is asked for a card, at most *working*, worded "if it snows, a cold and calm forecast rode better", since only days that turned out fresh are tested and nobody knows that 4 or 5 days out; the storm split is printed again with these lines. **Fail,** any other miss: the lead is dropped from `TODO.md` and `IMPROVE.md`, and the page says so. It is read once. A pass supports the lead for Alta only: same winters, one older model, and it says nothing of Jackson.

## 35. When is a storm good enough to spend a chase on, and when is it better to wait? (rules fixed Dec 25 2026, evening MT; revised the same evening after review, still before any trip was ranked or any bar computed)

**Why.** Aybars, Dec 25: 2 to 3 chases a season, some dates gone for other reasons; what is worth chasing in a record Alta year differs from a lean one like 2025-26, "and obviously we can't know that until we get to the end of the season"; and the best conditions
sometimes came in another cycle "that looked good, but I just had prioritized the bigger, flashier one". **Gate:** what an update or a chat says about spending or saving a chase on any Tier 1 or Tier 2 candidate; the next is always the next WATCH. It makes no call on a storm now in the forecast.
**Two standing lines this touches** (`DECISIONS.md`): no "chance it's the season's best" (Dec 11), so none is computed; and no fixed trip bar, "contextually, in a conversational way" (Dec 17), so whatever comes out is a number to talk with, never a pass mark.

**Seen before the rules were fixed.** The climatology page and the resort rarity table (`RARITY.md` §5), whose Alta 3-day cuts are 30, 41 and 52"; the case files, Aybars's own chases among them; §14's and §21's results on the same forecasts (past day 8 the averages held up); and a first count from another thread, unchecked: Alta
got 24" in four days about 8 times a winter in the last seven, each with two or more lighter storms after Jan 3. From the records themselves, only days on file and how many trips a winter there are (8 to 14).

**Data: 22 winters at both places, not six.** The rarity table's six winters come from the resorts' private record. Two public records are far longer: Alta's Collins stake by day since 2004-05 (`climo`), and Rendezvous Bowl since 1975 (`research-data`). So the winters are **2004-05 to 2025-26**, `private/` is not used, and inches are
the stake's and the Bowl's, not the resorts' headlines. Alta's row is the day the snow fell, so its report is the next morning's (`clocks/CLOCKS.md`); before 2019-20 it lists snowy days only and an unlisted day counts as 0, as the climatology lane does. Past forecasts: §21's daily ensembles, six winters.

**Terms**
- **Trip:** three report mornings in a row at one place, the 3-day window of `RARITY.md` §5; its **size** is their snow. Each morning from Dec 15 to Apr 10 offers the better of Alta and Jackson. The winter's trips are the mornings with nothing bigger within four days either side, taken in date order, an equal one that close behind counting as the same trip; so two trips start five or more days apart.
  (The rarity table ranks the whole winter at once; this looks only four days each way, because a chase is called before the winter is over.) **So every way is told that nothing bigger starts in the next four days.** Questions 1 and 2 are about choosing between storm cycles, not within one.
- **Worth:** inches above 12. A foot in three days is about what he can find on day trips in Colorado, and an unspent chase is worth nothing. Counted other ways beside it: every inch, only inches above 20, nothing more past 40 (his range is 20 to 40"), each place alone, this winter's open dates, one trip of five mornings.
- **Bar:** the size at which taking this trip and saving the chase came out even, on average, in the *other* winters: the best average from the next morning on with the chase kept, less the best average with one fewer. It depends on the date and the chases left, and never on what comes later that winter. No winter ever sets its own bar, by its snow or its forecasts.

**1. Which way of choosing gets the most? (the verdict; 2 chases is the main reading, 1 and 3 beside it)**
Sizes are taken as known when a trip comes up, which flatters every way alike. Question 4 takes away knowing the size, but not the place or the morning; only its six-winter rehearsal takes away all three.

| Way | Rule |
|---|---|
| Falling bar | The bar above |
| One fixed bar | The one size, in whole inches, that earned most in the other winters |
| First good one | The first trips of 20"+. Counted other ways: the same pace over five mornings (33"), and never less than 8" above the floor in use (28" where only inches above 20 count) |
| Beat the winter so far | Bigger than anything since Nov 15 at either place; from Mar 16, any good one |
| Falling bar, moved by the winter so far | From Jan 1, times half of (1 + snow since Nov 1 over usual), kept within 0.75 and 1.25 |
| Falling bar, told the winter's total | The same, but told on Dec 15 how the winter ends: what a perfect outlook of the winter's size would add, used this way |
| Beside | The best in hindsight, and dates picked blind |

Words, by the falling bar's lead in worth a winter (**99%** ranges, whole winters redrawn, 10,000 times): clear of 0 over both the first good one and one fixed bar, **"The falling bar is better than both simple ways"**; over the first good one only, **"Waiting is better than taking the first good one; a bar that falls is not shown better than one fixed bar"**; else **"Not shown"**.
Why 99%: the bars of different winters share winters, which redrawing can't see. In the reviewer's 300 invented sets the 95% range held the true lead over one fixed bar only 80 to 81 times in 100 (91 to 93 over the first good one), the 99% one 88 to 91. Every range of one way against another here is a 99% one.

**2. Does the winter so far say what is still ahead?** Rank correlation of snow since Nov 1 (over usual) with the worth of the two best trips still ahead, on Feb 1 (main), Jan 1 and Mar 1. Range above 0: **"Tells something"**; below: **"Points the other way"**; else **"Not shown"**, said with the top of the range. Beside it, Rendezvous Bowl alone over
every winter with 95% of its days since 1975, snow since Dec 1. **It is worth using only if** the moved bar also beats the plain one at 2 chases, its 99% range clear of 0. A table of the leanest, middle and snowiest winters says how much a winter's size mattered in hindsight.

**3. A decent storm close by, a bigger one behind it.** Six winters of 00z runs, both ensembles weighed alike, in inches: the water times stake inches over forecast water, by place, ensemble and stretch of days (days 2 to 6 for the near one, 7 to 13 for the later), from the era's other two winters. An episode: the best trip starting 3 to 5 days off, Dec 15 or later, is 12"+, and the best starting 8 to 12 days off and at least five days after it is a quarter bigger or
more. The first such day counts, and the next can come ten days later. What fell: the best three mornings at the named place starting within a day of the named one, both read alike. Which brought more (ties half; 95%, episodes redrawn): range above half, **"The later, bigger one usually won"**; below, **"The nearer one usually won"**; else **"Not decided"**.
Under 20 episodes, counts only. Beside it, the later one if he may still change place and move two days, since he would have the time.

**4. When the size is only a forecast** (description). How calls 3 days before the first morning turned out, by size. Then the 22 winters again with each trip's size known only through a call, drawn from the 40 past days that turned out most like it (20 copies a winter), read as the snow such a call brought on average, and paid in what fell. **Those bars are the ones to
use**, because a forecast is all he has. (They value the average snow, not the average worth: about an inch or less on invented forecasts, more in April.) And the six winters day by day as they would have gone, two chases, beside what each winter's best trips were.

**5. The smaller storms** (description). How often the winter's best light-snow trip at Alta was outside its three biggest, and how small a trip has to be before it can be left out of sight. "Light" is the climatology lane's measure, a stand-in: **§34 owns the measure of how a storm skied**, and this question is run again on its list when it exists.

**6. His three out-of-state chases on file** (description): each trip's best three mornings, how many of that winter's trips were as big, and the bar that day, sizes forecast, with the sizes-known one in brackets. Aspen, Feb 2026, has no public record.

**7. This winter's table:** the bar by date and chases left, from all 22 winters on his open dates (`live/season-2026-27.md`; the February SLC trip is not a chase and its dates are out), and how many trips of each size were still to come. No storm now in the forecast is set beside it here.

**What a result can do.** One proposal to Aybars: a line in the words at WATCH or higher on a Tier 1 or 2 trip, saying what a trip has had to beat from that date. The 2-chase reading of question 1 decides, for any number of chases left:
- **Either "better" reading:** the line may give question 4's falling bar for the chases left. If the falling bar's average lead over one fixed bar is not above 0, it gives the one fixed bar from all 22 winters instead.
- **"Not shown":** no bar. The still-to-come counts may be offered as context, whatever the reading.
- **Questions 2 and 3** add a sentence each only on a reading other than "Not shown", "Not decided" or "Counts only".  `pipeline/SCAN.md` and `app/` belong to other threads, which get the finding, not an edit.

**What it can see** (`tries`: 60 sets of 22 invented winters a line, storms about every six days; after the revision).

| Spread of a winter-long factor on storm size | "Tells something" on Feb 1 | Moving the bar by the winter so far: gain, range clear of 0 | Told the total: gain | Falling bar called better than the first good one / than both |
|---|---|---|---|---|
| None | 3% | -0.6, 2% | +0.7 | 100% / 32% |
| 15% | 33% | +0.3, 2% | +1.8 | 95% / 48% |
| 30% | 93% | +1.9, 12% | +3.3 | 75% / 38% |
| 50% | 100% | +2.8, 25% | +4.7 | 42% / 22% |

So 22 winters can usually show that waiting pays, and that a strong winter-long factor exists. They miss a mild one two times in three, and mostly can't tell a falling bar from one fixed bar, or show that moving it by the winter so far helps, even when it does. "Not shown" there means just that.

**Weak spots.**
- Snow only. Wind, warmth, closed terrain and roads, his actual complaints, are not here; the bar is for a storm that has already passed those checks.
- An inch at Alta counts as an inch at Jackson, and December's thin base and April's sun are ignored. The Bowl's day ends about 11 am and Alta's at 4 am (§12), so the two are not the same 24 hours.
- Trips run one after another here. In life two storms can stand in the forecast at once (question 3), and a chase can be stretched.
- The forecasts are ensemble averages three days out, not our own number. In question 4 the misses of neighboring trips are drawn apart from each other.
- Question 2 counts trips after a date and snow before it, so one storm across the date touches both; the three days between a call and its first morning keep most of that out.
- The bars rest on 22 winters that all count alike, 2004-05 as much as last year.
- The bar's "wait" counts mornings one to four days after a trip, when no other can start; bars that leave them out were about an inch higher in midwinter and earned the same (the reviewer's check).

**Built in** `research/chase_bar.py`: `counts` (never an amount), `tries`, `score`, `bars` and `older`, which refuse without `--reviewed`. Tests: `pipeline/test_chase_bar.py`, invented data: a known best rule is found, later snow never changes an earlier choice, a winter never sets its own bar, forecasts land on the right mornings.
**Order of work:** (1) these rules and the code reviewed by a second model; (2) one run; (3) the reading, `research/backtest.md`, "When is a storm good enough to spend a chase on?", checked by the reviewer. One PR.

### The same bars on 21 older winters (rules fixed Dec 25 2026, evening MT, after the first run and before any older trip was ranked)
**Why.** The first run's main reading was **"Not shown"** by a hair: at 2 chases the falling bar led the first good one by 8.1 inches of worth a winter, 99% range -0.1 to +15.8 (95%: +1.9 to +14.2), ahead in 18 of 22 winters. At 3 chases it read "better than both simple ways". The line isn't moved.
Winters nobody has read for this question can settle it, and that also tests exactly what would be handed to Aybars: a table made from these 22 winters, used on others.

- **Winters:** those before 2004-05 with 90% of days from Dec 1 to Apr 12 at both places: 21, from 1976-77 to 2002-03. **Snow:** Rendezvous Bowl as before; Alta from NOAA's observer (USC00420072, 8,710 ft, days flagged or blank left out), times one factor, the stake's total over the observer's
  on the newer winters' shared days. The long-range thread found that observer's *water* reading low from 1986-87 to 2006-07; only its snow is used here, which shows no such break.
- **Bars:** the falling bar and the one fixed bar come from the 22 newer winters alone. The older winters only spend. So no two of them share anything, and the plain **95%** range is fair.
- **Reading:** question 1's words on the 2-chase lead; 1 and 3 beside it. **This reading takes the first one's place in "What a result can do"**, whichever way it falls, and the question is then closed until §34's list gives storms a better measure than inches. The two are never pooled into a verdict.
- **Beside it, no verdict:** all three ways with sizes known only through a call three days ahead, question 4's way.
- **What it can see:** if the true lead is the 8.1 of the first run, a sample this size shows it about 3 times in 4; if it is half that, about 1 time in 4.
- **Weak spots:** the observer sits about 950 feet below the stake and reads at another hour; one factor can't mend a storm that split by height. Older winters may differ from today's.
- **Corrected after the reading (Dec 26):** the observer read at 6 or 6:30 am until August 1986 and at 4 or 6 pm since, and an evening's snow belongs to the next morning's report. The first run kept every reading on its own date, a day early for 13 of the 21 winters. The reviewer found it; the rerun gives the same reading.

## 36. Do El Niño, the PDO, the NAO, a stratospheric warming and the like say anything about storms past two weeks? (rules fixed Dec 26 2026, revised the same night after review, before any signal was set beside snow, water or temperature)

**Why (Aybars, Dec 25).** "I think the one thing we haven't talked about is sort of the really long range aspect of this, the teleconnections, the various other broader scale weather patterns that are at play, the PDO, the NAO, El Nino, La Nina, sudden stratospheric warming events, all of that stuff. And granted, all of that stuff is also not super predictable, or at least I don't think so, but I don't know."
**Gate:** whether a trip talk or the updates' "Long range" may lean on one of these when the question is "take this storm or wait for a better one", past the 15 days the models cover. Next use: New Year's (decided about Dec 27), then February. A signal with no help here gets said once and then left out.

**Seen before the rules were fixed.** Gauge coverage and the autumn El Niño numbers by year. The state of each signal now, and NOAA's outlooks of Dec 10 to 25. What others published (below). Season totals quoted in the press for a few El Niño winters (Alta 2015-16: 438", 86% of usual; 2023-24: about 600"; Steamboat 2015-16: 110%; Jackson 2023-24: 447"). No signal was set beside a gauge here. The script was tried only on winters dealt at random and on invented weather.

**The closed list: ten signals and how warm it snows, each at four places. 44 tests, all counted.**

| Signal | What is known, and when | What it is asked about | Published expectation here |
|---|---|---|---|
| El Niño to La Niña, first half | Sep to Nov sea temperature (RONI, NOAA's official index), out about Dec 10 | water, Dec 15 to end of Feb | El Niño: drier at Jackson, the I-70 divide and Steamboat; none at Alta |
| The same, second half | same | water, Mar 1 to Apr 15 | El Niño: wetter on the I-70 divide |
| PDO, what it adds to El Niño | Sep to Nov mean, out about Dec 5 | water, Dec 15 to Apr 15 | positive PDO: drier at Jackson |
| The winter so far | the place's own water, Nov 1 to Dec 14 | same | none |
| MJO (tropical thunderstorm pulse, 30 to 60 days) | its two daily numbers (RMM) | water, days 15 to 28 | none agreed |
| NAO | last 7 days' mean | same | none |
| PNA | last 7 days' mean | same | positive (western ridge): drier everywhere |
| Polar vortex strength | last 7 days' mean wind, 10 hPa at 60°N | same | none |
| The last 14 days' water at the place | that day | same | none |
| Sudden stratospheric warming | the date it happens (NOAA's list) | water, days 15 to 42 | none |
| El Niño and how warm it snows | as the first row | temperature of days with 0.1"+ of water, each counted by its water, Dec 15 to Apr 15 | El Niño: warmer at Jackson |

Sources for the last column: the West's split, La Niña wet in the north and dry in the south and El Niño the reverse, with its hinge at 40 to 42°N, right at Alta (Wise 2010, *Geophys. Res. Lett.* 37; Brown and Comrie 2004); El Niño's dry midwinters and wet springs in Colorado's mountains (NOAA/NIDIS, "El Niño Impacts for Colorado", 2015-16);
the PDO as strengthening or weakening that split (McCabe and Dettinger 1999) and, in neutral years, a warm PDO looking like El Niño (a 1925-98 study in USGS's catalog); low April snowpacks across the West with a positive PNA (Cayan, in McCabe 2002), and higher freezing levels with it (Abatzoglou 2011). Read as abstracts or summaries, not in full. For the central Wasatch, Steenburgh says there is "very little correlation between El Niño and snowfall" (Utah Avalanche Center).
Not tested, so nothing is said of them: the QBO, the AO on its own (the NAO and the vortex stand in), solar cycle, Siberian snow, combinations of signals.

**What fell.** Water, not inches: it is what long records hold. Winters 1979-80 to 2025-26 (47; Jackson 46) at mountain gauges: Alta's observer (8,700 ft; gaps from Brighton, 5 km off, scaled), Phillips Bench for Jackson, Berthoud Summit and Copper averaged for the I-70 divide, Tower for Steamboat. Temperature is the mean of the day's high and low at observers with a thermometer all along: Alta, Moran (for Jackson), Climax, Steamboat Springs.
**Set aside: winters 1950-51 to 1978-79,** at older observers (Alta; Moran; Climax and Winter Park averaged; Steamboat Springs), read once, only for a test that passed or leaned. In the shared winters their two-week water follows the mountain gauges' at 0.75 to 0.87.
**A big storm:** the 3-day water a place gets in five separate storms a winter: 1.85" at Alta (roughly 20"), 1.3" at Phillips Bench, 0.8" on the divide, 1.7" at Tower. One falls in 40 to 42% of two-week windows.

**The measure.** For signals that change within the winter: every start day from Dec 1 to Mar 18, water over days 15 to 28 after it, as a share of what those dates usually bring (its square root, so one huge storm doesn't decide). For autumn signals: one number a winter. The test is the correlation; the size, in his terms, is **the gap: the odds of a big storm in a two-week window when the signal is in its high third, less its low third** (a warming: after it, less usual on those dates). Warmings count from Dec 1 to Mar 11, 28 of the 32 since 1980, so that the weeks after them fall inside the season.
- **Chance:** whole winters of signals are dealt to other winters' water 20,000 times, all 44 tests with the same deal. That gives each test its own p, and a p that counts all 44 (how often the best of 44 by luck does as well). Overlapping days need no other care, since a winter stays whole.
- **Range:** 95%, whole winters redrawn 4,000 times. The MJO's two numbers are made one by a fit on the other winters, refitted in every redraw.
- **Useful:** a gap of 15 points or more, such as 32% against 47%. For temperature, 3°F, about what one winter usually differs from the next; a winter needs 12 such days.

**Labels, first that fits.**
- **Helps:** p with all tests counted under 0.05, gap 15+ points and going the same way as the water, the same direction in both halves of the record, and still p under 0.05 alone with a straight line through the years taken out.
- **Real but small or uneven:** p with all tests counted under 0.05, but not the rest.
- **A lean:** p alone under 0.05, both halves and the gap the same way, and the direction the table above expected. Ten tests have an expected direction, so luck alone gives a lean in about one reading of five.
- **No useful help:** the whole 95% range of the gap inside 15 points.
- **Not decided:** anything else. Never worded as "no effect".

The first three are read once more on the older winters where the signal exists then: **held** if the direction is the same and p alone is under 0.20, else **not confirmed**, and a lean not confirmed is dropped.
**The autumn signals get a last look on all 76 winters,** each beside its own gauge's usual, because 47 are too few for them: "no useful help" if the whole range is inside the bar, else "a useful gap is not ruled out". It never overrules the label or the older winters' check.

**Printed beside, no label:** each signal's gap averaged over the four places. The PNA and NAO *over the window itself*, as if known in advance, and how well last week's value matches it: why forecasters talk about them, and why that doesn't help at this range. The usual odds of a big storm in two weeks, by month.
**Strong El Niños one by one,** since this one is among the strongest on record (autumn RONI 2.15; 1965, 1972, 1982, 1997 and 2015 are the only others at 1.5+): five winters, a description, with the eight at 1.0 to 1.5 beside them.

**Tried on scrambled winters** (`trial`; two runs of 40 with nothing planted, 40 with each fault; the reviewer's 600 more with nothing planted, on the first version, agree). With nothing there, something passed the all-tests line in 4 to 10% of readings; a place read "no useful help" 38% of the time, "not decided" 61%, a lean 0.5%.
With a true gap of 17 points from the PNA, some place passed in 82% of tries, a single place in 58%; with 19 points from El Niño, 72% and 43%; from 32 points up, always. The reviewer found the same power for warmings (17 points: 35%, 22 points: 76%).
**So "not decided" is what to expect for El Niño, the PDO and the winter so far even if they do nothing:** their ranges run about 17 to 20 points either side, wider than the bar, and a true 20-point gap would still read "not decided" about half the time. For the daily signals it can hide 10 points or so, and the MJO, whose range runs about 15 either side, will mostly read "not decided" too. The write-up says this beside the table.

**What a result can do.** *Helps* and *held*, or a lean that held: one proposal to Aybars on how the updates and the trip talk use it, sent to the threads that own `pipeline/SCAN.md` and the "take it or wait" rules. Anything else: one line in "Long range" at most, and a write-up of this winter that says which signals carry no weight. Nothing in `playbook/` or the app changes here.
**It can't say** anything about days 1 to 14, snow quality beyond how warm it was, or wind (no long record). It tests the signals alone, not NOAA's outlooks or the models' weeks 3 and 4.

**Weak spots.** 47 winters, and only three of the strong El Niños among them. One or two gauges a place. The indices are today's revised versions, slightly better than what was known then. Observers changed the hour they read the thermometer, which moves a day's mean by a degree or two. The older gauges sit in valleys, Climax aside.
**Amended Dec 26, after the first reading: Alta's gauge was not steady.** The first reading (at commit 4bba9e5) had one pass: a wet fortnight at Alta, big-storm odds 15 to 28 days on up 19 points. It showed at no other place, so it was looked at again beside two gauges nearby (winters 1990 to 2026: +16 at Snowbird, +9 at Brighton) and at other distances (the same 14 to 20 points from the first two weeks to the tenth).
A two-week memory would fade with distance; this did not. The cause found: **Alta's observer caught about a third less water in the 21 winters from 1986-87 to 2006-07.** Beside five mountain gauges that run since 1978, its winter water reads 1.22, then 0.74, then 1.11; the snow it reported stands at 16.8 times its water in those winters and 10 to 11 times before and after. Brighton's observer, 5 km off, stays level (1.00 to 1.08). A gauge that reads low for 21 winters makes any one of them look like its own past.
- **The fix, set before it is read:** those winters' water at Alta times 1.53, which brings the gauge level with the five; Brighton's fill is worked out again after it. The big-storm mark at Alta becomes 2.1". Nothing else changes: same 44 tests, labels, bars and seeds, read once more.
- **Which gauges it applies to:** any that stand 15% or more off their neighbors for ten winters. Checked for every gauge here; only Alta's did. Next worst: Phillips Bench, 11% high to 1986, and Winter Park's observer, 19% low in 2008 to 2016, which is used only before 1980. Before 1979 there are no mountain gauges to check against.
- **What is reported:** the second reading, with the first beside it wherever the two differ in label. The El Niño winters at Alta change too, since four of the eight moderate ones and 1997-98 fall in the low stretch.

**Built in** `research/longrange.py`, tests `pipeline/test_longrange.py`. Data and rebuild note: `research-data`, `longrange/`. **Order:** (1) rules and script reviewed on another model (done; it found the odds' direction missing from the labels, ties at the storm mark, the MJO's range too narrow, and Alta's snow ratio too noisy to test, replaced by temperature); (2) `read`, once; (3) the write-up, reviewed. One PR.

## 37. The good storm passed over for a bigger one behind it, and does holding out survive real forecasts? (rules fixed Dec 26 2026, revised the same night after review and a count of cases, before any of these past forecasts was set beside snow)

**Why.** Aybars, Dec 25: some of the best conditions came in another cycle "that looked good, but I just had prioritized the bigger, flashier one". §35 asked it (question 3) and stopped at 17 cases, under the 20 its rules wanted. §35 also left its main result open: holding out early pays when a storm's size is known,
and six winters couldn't say whether it still does when the size is only a forecast. NOAA reran one frozen model, the American ensemble as it has been since Sep 2020, for every day of 2000 to 2019. That gives **18 more winters of real forecasts**.
**Gate:** what an update or a chat says when a decent storm is close and a bigger one shows behind it; and whether §35's "hold out for" number, if Aybars takes it, keeps its caveat, loses it, or goes. The next is the next such pair. No storm now in the forecast is looked at here.

**Seen before the rules were fixed.** Everything in §35's reading, on these same winters' snow: sizes known, holding out beat going at the first 20"; with simulated forecasts little or none of that was left; in six winters of real ones it was ahead, from three of them. Of the past forecasts used here: one run (Jan 15 2015) and part of another (Jan 10 2005), read to
check the files, not set beside snow. §35's 17 cases were counted and never read. Of the cases below, only their number, places and sizes called.

**Data**
- **Forecasts:** NOAA's GEFS version 12 reforecast, 00z, five members, water every 6 hours to day 15 at the cells the 15-day chart reads. **Every third run** from Dec 11 to Apr 7: first mornings 3, 4 and 5 days off then cover every date once, and the read is about 40 GB instead of 125. A run counts only with all five members.
- **Winters:** 2000-01 to 2002-03 and 2004-05 to 2018-19, the ones with snow at both places. Snow as in §35, with NOAA's Alta observer times its factor for the first three.
- **From water to inches:** snow that fell over water forecast, by place and by stretch of days (2 to 6, 7 and 8, 9 to 13; the model's grid gets coarser in day 9), from the *other* 17 winters.
- **Trimmed to the full ensembles.** Aybars looks at 82 members, not five, and an average of five swings more, most of all far out, so it would show too many big storms behind. So each call becomes the best guess of what the two full ensembles' average would say when five American members say that much: one straight line for each number of days ahead,
  fitted on §21's six winters, **forecasts against forecasts**; snow enters only as the factor that turns water to inches. A best guess swings less than the real thing (at Alta 0.88 of it 8 days off, 0.77 at 12, the reviewer's check), so these 18 winters show fewer big storms far out than Aybars would have seen.
- **Question 1 also reads §21's six winters,** 2020-21 to 2025-26, from the two full ensembles themselves, every day's run, with §35's calls. Nothing is trimmed there.

**Terms** are §35's: a trip is three report mornings, a call is the inches forecast for them, worth is the inches above 12, first mornings run Dec 15 to Apr 10.

**1. The near one or the bigger one behind it?** A case: the best trip called for 3 to 5 days off is 12"+, and the best called for 8 to 12 days off, at least five days behind it, is **bigger**. The first such run counts; the next can come ten days later. What fell: the best three mornings at the named place starting within a day of the named one, both read alike.
Which brought more (ties half), all 24 winters together, 95% range, whole winters redrawn: above half, **"The later, bigger one usually won"**; below, **"The nearer one usually won"**; else **"Not decided"**. Under 20 cases, counts only.
**Changed after counting, before reading:** §35 wanted the later one a quarter bigger, which here gave 14 cases in 18 winters. "Bigger" gives 34, and the six winters 26 more: **60 cases**, 24 of them a quarter bigger or more (a slice of these cases, not §35's 17: the first run with any bigger storm now takes the ten days). The later storm was at Alta in 56 of the 60, so this is about Alta's storms behind a nearer one at either place.
Beside it, no verdict: the two sets of winters apart, and a quarter bigger or more against less; inches called and fell for both, and what the same dates bring in other winters; how often both, one or neither brought 20"; and what the later one was called for once it was 3 to 5 days off itself.
**And how they skied,** which is Aybars's point: for cases of Alta behind Alta since 2004-05, how often both, one or neither was a storm of 20"+ that skied well on §34's list (merged while these rules were in review; its verdicts were not looked up for any case). Alta only, because that list judges Jackson more kindly.

**2. Does holding out survive real forecasts?** Each winter is played run by run. At each run the best trip 3 to 5 days off is looked at, unless a bigger one is called within four days behind it. Expected inches: the call through one straight line, what fell on what was called, from the other test winters. Nothing about the winter ahead is known.
- **Falling bar:** §35's, but built only from the 25 winters *outside* this test, their sizes seen through calls that miss the way the other test winters' calls did. **First 20":** go at the first trip expected to bring 20"+. Beside them one fixed bar, picked the same way, and every flat number from 12 to 30.
- **Reading:** the falling bar's lead over the first 20" in worth a winter, **2 chases**; 1 and 3 beside it. 95% range, whole winters redrawn: above 0, **"On real forecasts, holding out beats going at the first 20 inches"**; below 0, **"On real forecasts, holding out does worse than going at the first 20 inches"**; else **"Not shown"**, said with the range.
  95% and not §35's 99%, because these bars come from winters outside the test. On invented winters that range held the true lead about nine times in ten, so where the 99% range doesn't clear 0 as well, the reading ends **", but thinly"**.

**3. Did the winter's best stand out while it was still ahead?** (description) For each winter's three biggest trips, at the run that had it 3 to 5 days off and the first that had it 8 to 12: what was called for it, and whether anything else in view, more than two days away, looked bigger. And, for every size of call, near and far, what it brought.

**What a result can do**
- **Question 1:** a reading other than "Not decided" or "Counts only" may be offered to Aybars as one sentence for such a pair at WATCH or higher, with its count, and only for places that were the later storm in ten cases or more: "at that place, within a day of that date". If the 18 winters and the six point opposite ways, the sentence says so. Else the counts go on the page only.
- **Question 2,** on §35's "hold out for" number, which Aybars took on Dec 25 as one sentence at WATCH or higher: *beats* takes away "its edge on forecasts isn't settled" and puts the result there; *beats, but thinly* and *not shown* keep the caveat, with this result in it; *does worse*, thinly or not, withdraws the number, leaves the still-to-come counts, and Aybars is told.
- **Question 3:** no change by itself; it goes to the threads that own the update's words and the app as background. No storm gets a "chance it's the season's best" (Dec 11), and no number becomes a pass mark (Dec 17).

**What it can see** (`tries`: 60 sets of 18 invented winters a line, calls trimmed like the real ones).

| Invented forecasts | Cases a set | Later one brought more | Reads: later / nearer / not decided / counts only | Holding out over the first 20": average lead, its spread by winter | Reads: beats / beats, thinly / worse, either way / not shown | 95% range holds the average lead |
|---|---|---|---|---|---|---|
| Good near and far | 43 | 82% | 98% / 0% / 2% / 0% | +12.1, 17 | 75% / 13% / 0% / 12% | 87% |
| As today, about | 44 | 39% | 0% / 35% / 65% / 0% | +11.5, 18 | 67% / 12% / 0% / 22% | 93% |
| Far part worthless | 56 | 19% | 0% / 100% / 0% / 0% | +11.1, 18 | 58% / 22% / 0% / 20% | 92% |
| No skill at all | 55 | 50% | 3% / 0% / 97% / 0% | +0.0, 0 | 0% / 0% / 0% / 100% | 100% |

So with 45 to 60 cases question 1 is sure to see a lopsided answer (80 or 20 in 100), and sees one of 39 in 100 about one time in three. The real 60 cases should do a little better than these lines, which leave the six winters out. Question 2 shows a true lead of about 11 inches of worth a winter two times in three, or four in five counting "thinly"; one half that size it would mostly miss. With forecasts that know nothing no way ever differs, so that line can't show how often a lead of nothing would read as one; from the ranges' record, about one time in twenty, and rarely past "thinly".

**Weak spots**
- **Inches only,** again: a passed-over storm may have been better for its wind, warmth or open terrain, which is Aybars's own point. §34's list says so for storms of 20"+ only.
- **The nearer call is the sharper one by nature,** so a later storm that only looks a little bigger starts behind. That is part of the answer, not a flaw: it is what Aybars faces too.
- One ensemble of five members, one frozen model. Two ensembles of 82 know a little more than these five, far out most of all. Which way that and the trim lean question 1, if at all, isn't known; the six winters read apart are the check.
- Runs come every third day, so a call here is 3 to 5 days ahead where §35's was 3, and Aybars would look every day.
- Snow of 15 of these winters helped make §35's printed table. The bars here are built without them, so this tests the way of choosing, not that table's every number.
- The trim is learned on 2020 to 2026, when the European ensemble changed once (§14).

**Built in** `research/passed_over.py` (`pull`, `counts`, `tries`, `score`, which refuses without `--reviewed`), on §35's functions. Tests: `pipeline/test_passed_over.py`, invented data: true calls make the later, bigger one win; five scattered members are trimmed; no winter sets its own factor or bar; a later run never changes an earlier look.
**Order of work:** (1) these rules and the code reviewed by a second model; (2) one run; (3) the reading, `research/backtest.md`, "The good storm passed over for a bigger one", checked by the reviewer. One PR. The cut-down forecasts go to `research-data`, `chase-bar/reforecast/`.

## 40. Does holding out for a bigger storm get better skiing? (rules fixed Dec 26 2026, revised the same night after review, before any chase plan was scored in good days)

**Why.** §35 and §37 count inches. Aybars's trips have not failed on inches but on dense snow, wind and closed terrain, and on the better-skiing storm being the one passed over. §35's question 5 promised this rerun on §34's measure. **Gate:** the "hold out for" sentence at the next Utah or Jackson WATCH (`pipeline/hold_out.py`): whether its caveat should also speak of skiing.

**Already seen, so not blind.** All of §34's results: 59% of Alta's 20"+ storms skied well, size helps a little (53% at 20 to 30", 74% at 40"+), the snowiest storm had the most good days in 7 of 20 winters. All of §35's and §37's. Not seen: any chase plan, one after another through a winter, scored in good days. (Numbers 38 and 39 are kept for other work.)

**Terms.** *Trip:* §35's, at one place at a time, never the better of two (§34 scores Jackson more leniently). *Good days:* §34's four checks on the trip's three ski days, 0 to 3; the first ski day is the first of the three mornings. A trip with a day that can't be scored is left out for every plan alike, and counted. An unused chase is worth 0. A plan sees each trip's size, and where said its good days, when the trip comes up, and never what comes after. Winters 2004-05 to 2025-26, first mornings Dec 15 to Apr 10; Jackson without 2019-20. **Alta is the reading; Jackson can support it, not make it. Two chases is the reading;** one and three, and this winter's open dates, are beside it.

| Plan | Takes |
|---|---|
| First good ones | The first trips of 20"+ |
| Holding out for size | §35's falling bar in inches, from the other winters |
| Holding out for skiing | Among 20"+ trips, a falling bar in good days, from the other winters: knows how each will ski |
| First that will ski well | The first 20"+ trips with two or more good days |
| Best in hindsight | The 20"+ trips with the most good days (the size plan may also take 12 to 19" ones) |

**1. Does holding out for size get better skiing? (the only verdict)** Good days a winter, holding out for size less the first good ones; 99% range, whole winters redrawn (§35's reason). Clear above 0: **"Holding out for size gets better skiing too"**. Clear below: **"Holding out for size costs good days"**. Else **"Not shown"**, said with the average and the range. Alta, two chases, every date gets the words; everything else is printed without them.
**2. What is knowing how it will ski worth?** (description) The third and fourth plans, each less the first good ones: what a perfect forecast of ski quality would add, used these two ways.
**3. What is usually still to come?** (description) From each of §35's eight dates, the 20"+ trips that skied well, a winter: the average, and winters with one or more and two or more, beside all 20"+ trips.
**Not asked here:** whether a forecast that looks cold and calm 4 or 5 days out would have helped. That lead is being tested in the work that follows §34; if it passes, its rules are written then, on the flag as tested (it did: question 4, below).

**What it can see** (`tries`: 100 deals of made-up scores to Alta's real trips, two chases, a day good 45% of the time at 20")

| Made-up truth | Average lead of holding out | Said |
|---|---|---|
| Size says nothing of skiing | -0.45 good days a winter | "Costs" 11%, "Not shown" 89% |
| A day's chance up 5 points for every 10" past 20" (about what §34 saw) | -0.38 | 8%, 92% |
| Up 10 points | -0.24 | 1%, 99% |
| Up 20 points | -0.07 | "Not shown" 100% |

So 1 can hardly settle anything: "gets better skiing too" never came up, even where size mattered a great deal, because holding out leaves chases unused, and "costs" came up one time in ten at best. Expect "Not shown". The run is still worth making for its averages, for what knowing the skiing would add, and for 3's counts, all said as descriptions.

**What would lead to what.** 1 reading "costs": a card asking Aybars whether the "hold out for" sentence should say so or go. "Gets better skiing too": its caveat may say that, on a card. "Not shown": the sentence stays as it is, and the page says that its number is about snow only. 3 may be offered to him as one clause in that sentence; 2 says how much a forecast of ski quality could be worth and changes nothing alone. No forecast, call or bar moves here.

**Weak spots, known now.** The day measure is stricter than Aybars (it fails Apr 3 2026, their favorite day); it knows nothing of terrain openings, crowds or light. Trips are three set mornings, though the day after a storm is often good. One place at a time, while the sentence names the better of two. Sizes are known, not forecast (§37: with real forecasts holding out loses most of its edge in inches). **Built in** `research/chase_quality.py`, on §34's and §35's own code.

### 4. Would choosing by "cold and calm" have made better chases? (rules fixed Dec 26 2026, after §34's test of that flag passed at Alta, revised after review, before any chase plan was scored on it)

**Already seen.** In these same winters, 75% of Alta's storms with two or more of four days called cold and calm skied well, 46% of the rest; and questions 1 to 3 above. So this can't test the flag. It says what the flag would have been worth in a season's chases, and how unsure 21 winters leave that. **Gate:** what is proposed to Aybars for the "hold out for" sentence.

**The flag.** §34's tested lines, per ski day: the 48 hours' water to that morning falls at -7.5 C or colder on average at 700 mb, and the wind there averages under 20 kt over 5 pm the day before, 5 am and 5 pm. The test took each day's own run, 4 or 5 days before it. Here, as in §34's storm split, one run covers the trip, 4 days before its first morning or else 5, so its second and third days are a day or two further out. A trip **looks cold and calm** with two or more of its three days so called. Trips without a run are out for every plan, and so is 2019-20.

| Plan | Takes, among trips of 20"+ |
|---|---|
| First cold and calm ones | The first trips that look cold and calm, no others |
| Holding out by the flag | Each trip is worth the good days that trips looking the same brought in the other winters; a falling bar on that |

Each less the first good ones, in good days a winter, 99% range; beside them, on the same trips, holding out for size and the first that will ski well. Alta, two chases, every date is the reading, everything else beside it. **All of it is description.**

**What would lead to what.** The flag is offered to Aybars as a way to choose between storms if holding out by the flag leads the first good ones by 0.25 good days a winter or more on average at Alta and by 0 or more at Jackson (two chases, every date, unrounded), and then with its range. Otherwise the proposal stays with question 3's counts. Either way he gets one proposal, and nothing changes without his yes. Sizes are taken as known, and Jackson's flag was never tested against anyone's words.

| Made-up truth (`tries`: 100 deals, 47% of trips look cold and calm) | Holding out by the flag, Alta | Clear of 0 | First cold and calm ones | Offered |
|---|---|---|---|---|
| The flag is worthless (47% of days good either way) | +0.03 | 2% | -0.39 | 3% |
| 56% of days good against 40% (about §34's 75 and 46% of storms, turned into days) | +0.25 | 11% | +0.02 | 30% |
| 65% against 33% | +0.62 | 32% | +0.45 | 85% |

So "not offered" is the likelier answer even if the flag is as good as §34 saw, and it won't mean the flag is worthless.

## 39. Can the Total snow map itself be corrected across the West? (rules fixed Dec 26 2026, revised the same night after review, before any corrected number was set beside a report or a test winter's gauge)
**Done Dec 26: no** (scored once at 5bc346d; 17 of 18 marks met, `research/backtest.md`, "Can the Total snow map itself be corrected across the West?"). The rules below are as they stood before the score.

**Why (Aybars, Dec 25 and 26).** On a corrected number in a table under a raw map: "this is getting fairly confusing with us displaying a map thats half to four fifths right and then being like 'but check this table!' but also we havent tested snowmass and targhee so that table's not correct either". On whether to bother: "Should we just use the kuchera ratio or is this worth the effort?" And: "i want to avoid having so many sources of information displayed that are all conflicting, and conflicting within themselves".
So one try at correcting the map, so that colors, every resort and the 15-day chart say one thing. **Plain Kuchera is the bar to beat.** **Gate:** which Total snow map the app draws. It is read for how much a storm brings and where.

**The idea.** The European run's ground is too smooth, so it puts too little water on high ground. How much too little hardly changes from winter to winter, so a map of it can be made once and laid over every run.
- **W, the water:** PRISM (Oregon State, 800 m, monthly; it blends some 13,000 gauges with the shape of the ground) over the run's own water, November to April added up. The run's water is its first 12 hours, twice a day (NCAR d113001, 9 km). One number a 1.7 mile pixel, kept between 0.4 and 4.
- **k, the inches:** one number for the whole map, what the resorts report over W times the run's inches at Utah's ratio. It takes in what gauges miss, what the ratio gets wrong and how stakes settle.
- **H, the height,** for colors only: the ratio is worked out at the run's ground, so it is moved to the real ground by the average change of Utah's ratio with height (`HEIGHT`, 20% a km; 14 to 28% by resort). A resort's number uses each run's own ratio at the stake's height.
- **A, each resort's own.** A resort's number is W times its own k times that run's inches at its stake (at Alta and Jackson see part 4). In every frame the colors are then pulled to that number at the stake, and the pull fades out over about 15 miles. So a color and its number can't differ, whatever H leaves over that day.
- *Built on winters 2021-22 to 2023-24, tested on 2024-25 and 2025-26.* If it passes, the map that ships is built the same way on all five.

**Seen before the rules were fixed.** Section 33, so the four Colorado resorts' shortfall on both test winters (map times 1.75, 1.60, 1.35, 1.30). The chart's factors at Alta and Jackson by winter. The three building winters' gauges beside the run. That the run lacks water on high ground nearly everywhere is no surprise, then. New are the size of it from W alone, six more resorts, some 800 gauges, and Kuchera beside it on all of them.

**The data's own limits.** ECMWF's upper air isn't held for the building winters, so their snow ratios come from GFS, brought to ECMWF's level by what the two gave on the test winters' snow. That uses no report and no gauge. NCAR's copy of the run holds 1 to 12% more water at four Colorado points than the copy the map reads, so the plain map is really a little lower than it looks here. NCAR's files from Feb 25 to Apr 30 2024 hold a few dozen to 376 lone cells a day of exactly 2 m of water, of 183,000; each took the middle of the cells around it. That is in the building winters.

**1. Gauges** (snow-water stations, November to April, the two test winters added up). A gauge has no inches, so all three maps are set beside its water: the plain one, the corrected one (W), and Kuchera's inches turned back to water at Utah's ratio. That leans to Utah's side; the inches are judged in 2.
- *Time held out:* in Utah, Colorado and Wyoming the middle gauge over the corrected map is between 0.87 and 1.15, and the typical gap is smaller than both plain maps'. The other four regions need only the second; one that fails is left undrawn, not patched.
- *Place held out, without PRISM:* a tenth of the gauges hidden at a time, each one's shortfall guessed from the others' building winters (the neighbors' average within some 50 miles, moved to its height above the run's ground), then set beside its own test winters. In Utah, Colorado and Wyoming the typical gap is smaller than both plain maps'. It says whether the shortfall can be known where nothing measures it; PRISM, with far more gauges, should do at least as well.
- *Place held out, with PRISM:* the corrected map at the gauges PRISM never used. Only six ran through both test winters, too few to decide anything, so it is printed with no verdict.

**2. The resorts' own reports** (ten resorts, inches, private files, estimated mornings out on both sides). Plain Utah and plain Kuchera are taken at the stake's height, as the table has them, which is kinder to both than the map's colors. Miss = squared, five mornings at a time, over the resort's own squared reports, so each resort counts the same. Its range redraws whole five-day windows for all resorts together.
| Mark | Left out: W x k, with the resort and any within 25 km kept out of k | Own: W x its own k |
|---|---|---|
| Miss, all resorts together | below plain Utah's and plain Kuchera's | the same, with the range clear of 1 |
| Resort by resort, no worse: miss at most 1.25 times the better plain map's | 7 of 10 | 9 of 10, Alta and Jackson among them |
| Reported over shown, the two winters added up | 0.75 to 1.33 at 8 of 10 | 0.80 to 1.25 at 9 of 10 |

"Left out" says whether the colors can be trusted where nobody reports; "own" is the number shown at a resort. Printed beside: each resort's numbers, and plain Kuchera against plain Utah.

**3. Whole runs.** The above is on each run's first hours. Section 33's 306 whole runs, mornings 1 to 5, four Colorado resorts: miss below both plain maps for "left out" and "own", all four together (Steamboat's water there is read 1.6 miles from the mid-mountain stake, at the summit's point), and "own" right on average (0.80 to 1.25) at three of four.

**4. One number a place, on every page** (Aybars's point above). For the same run and hours, the map's number at Alta and Jackson and the 15-day chart's European line are the same number.
- The chart's line there isn't one factor: at Alta it bends with temperature for a run's first 84 hours and takes a flat tenth off after. So it is judged as it is worked out, both ways, on the same test winters.
- **The chart stays, and the map takes its number at both places,** if both ways miss less than both plain maps and no more than 1.25 times what the map's own factor misses. Each place is judged alone. The chart was fitted partly on the test winters, which helps it; it is also what is live, so it gets the benefit.
- **Otherwise the chart takes the map's factor,** and that change to a forecast number is part of what Aybars is asked.
- Checked on every run the app holds, at each frame: number, chart line and the color at the pin agree to the rounding. A resort's number is never shown beside a plain one.
- This covers one model, the European single run. Ensembles and NBM will still say other things, as other models do.

**5. A hold.** The live run is a newer version (May 12 2026) than any tested. This winter's gauges to December 22 are printed; if the middle corrected gauge in Utah, Colorado or Wyoming is outside 0.75 to 1.33, the script says HOLD and nothing ships until it is understood.

**What each outcome changes.** Every change is a proposal Aybars decides, with the new map beside today's.
| Outcome | The app |
|---|---|
| 1 to 3 pass, 4 can be met | One corrected map of the western United States, colors and numbers from the same place, no second table and no line about a correction in its way. Canada and the plains, which PRISM or the gauges don't cover, are left undrawn |
| Any of 1 to 3 fails | **No second try.** The plain map, labeled as the European model as it comes, with no resort numbers under it. Its ratio is whichever missed less at the resorts in 2; if the two can't be told apart, Kuchera, the one Aybars can hold beside other sites |

**What the marks do on invented reports** (`tries`, 400 tries each: k worked out from invented building winters, judged on invented test winters, both on the run's real snow; a storm's luck, a day's luck, a winter's luck, a sixth of mornings missing).
| What is true | "Left out" passes, % | "Own" passes, % | Both, % |
|---|---|---|---|
| short by a third at Utah's ratio, resorts 10% apart | 90 | 68 | 63 |
| the same, 20% apart | 37 | 72 | 29 |
| the same, 40% apart | 1 | 80 | 1 |
| short by two fifths, 20% apart | 55 | 87 | 50 |
| the plain Utah map right, 10% apart | 27 | 33 | 11 |
| the plain Kuchera map right, 10% apart | 2 | 1 | 0 |

So it almost never passes where Kuchera was right all along. Where the plain Utah map was right it passes 1 time in 9, with factors near 1, which harms nobody. A true correction fails more often than it passes once resorts differ by a fifth among themselves: Kuchera then lands about as near as one shared number does. So a fail means "no better than Kuchera for the whole map", not "the map is right as it comes".
The marks in part 2 were eased twice after trials like this one (first: no resort worse than either plain map, and a range clear of 1 for "left out" too, which failed a right correction three times in four), before any report was read.

**It can't say** anything about single storms, rain turning to snow on ground the run has too low (a fixed map can't fix that; it matters most near the Pacific), wind, or days past 5 beyond section 33's look at Colorado.

**Weak spots.** W leans on PRISM, which used nearly all of these gauges: "time held out" is a fair test of steadiness, not of ground without a gauge. Ten resorts, all snowy and high, stand for all high ground. k is an average: a resort's stake can sit in a pocket or a scoured spot. Two test winters.

**Order of work.** (1) `research/west_correction.py`: `checks` and `tries`, no report read; tests on invented data in `pipeline/test_west_correction.py`. (2) Rules and script reviewed on another model. (3) `score --reviewed`, once, where the private files are. (4) Reading in `research/backtest.md`; the map or its fallback as a proposal.

## 41. Should our snow number at Alta and Jackson start from the 15-day chart's corrected numbers instead of Utah's lines? (rules fixed Dec 26 2026, revised the same night after review, before any of these forecasts was set beside a snow report)
**Why (Aybars, Dec 26, on corrected and uncorrected numbers side by side: it "gets to the point of everything becoming a little silly").** For January 2 and 3 at Alta, from the 12z 12/25 runs, the app's 15-day chart says 24.3" (European) and 12.8" (American), and the Utah Snow Ensemble 15.1" and 11.3". Our own call of 14" starts from the second pair.
Both pairs come from the same two models. The chart multiplies their water up to what the gauges measure; Utah's charts don't. If our call can start from the chart's pair without losing anything, the app and the brief can carry one set of numbers for those two models. **Gate:** the number a storm total at Alta or Jackson starts from, 3 to 9 mornings out.
Next use: New Year's, if the answer is reviewed in time. Nothing changes without Aybars's yes.

**Seen before the rules were fixed.** These six winters are not fresh.
- §22 read the same winters at the Collins stake: the chart's *water* at one ratio, 12 to 1, had 44% of reports above its middle and missed by 7.7"; Utah's rebuilt middle, 57% and 7.6". Of raises on Utah's middle, the smallest miss was at 1.22 with each day's ratio (1.28 from January, 1.03 before); the tenth now used from January missed by 7.14" against 7.48".
- §§21, 23 and 24 made the chart's corrections, partly on these winters: water factors on 2023-24 to 2025-26, the 10% off at Alta on five of the six.
- From forecasts alone (`counts`): the chart's start is 1.21 times today's at Alta (middle half of totals 1.14 to 1.29) and 0.92 times at Jackson. Our own logged calls in the card's windows since December 14 (`live/forecasts.csv`, `system` rows, each beside that morning's or midday's Utah run): nine at Alta sat 0.74 to 1.17 times Utah's middle, about 1.0 on average, and eight at Jackson 0.90 to 1.36. So the later steps have not been lifting Alta on their own.
- **At Jackson, a warning from §39** (PR 258, told to this work after the rules' first draft and before any reading): the chart's European *single run* read low against the resort's own headline, 13.8" reported for each 10", on two winters of first hours. Its factor there, like the two ensembles', comes from a gauge on Teton Pass.
  That headline may be the higher of two stakes; our Jackson call is graded at one, Rendezvous Bowl, and so is this test. The corrected start being the *lower* of the two at Jackson, the rules below got two lines for it: "no more than 5 points further" and the check that it isn't low.
- **Not seen:** any of the chart's inches beside a report days ahead; either start beside the Bowl's reports; warm storms apart. §22's numbers make "as close" the likeliest answer at Alta, and "closer" a surprise.

**The two starts.**
- **Today's:** the middle of Utah's European and American lines (`fam_total.py`), a tenth higher at Alta when it is 5"+ and the first report is due January 1 to April 10 (the card "Alta's start, January to April").
- **The corrected:** the middle of the chart's European and American averages, which are the numbers the app prints. The chart's third ensemble, ECMWF's AI, is left out: it has one winter of past runs.

**Data.** Every member of the 00z European and American ensembles, Nov 14 to Apr 2, six winters (dynamical.org), read through the code the live chart runs on. 841 runs; 12 American ones in 2020-21 have gaps and are dropped.
- **The chart's snow** is each member's water at the chart's cell times Utah's published ratio for its own forecast temperature and wind, with the live corrections: the bend with temperature at Alta for a run's first 84 hours, 10% off after. The archives hold no temperature or wind at the two heights the ratio wants, so both come from the thickness of the air below 500 mb and the winds that go with it.
  That stand-in was fitted on 574 wet fields of 720 with the real levels: off by 0.75 to 0.9 of a ratio (its own spread is 3.2), level within 2% on the half not used, about 8% high in windy storms.
- **Its water factors** leave out the winter being read: 2023-24 on use factors made on the other two winters of the three, the first three the live factors, which never saw them. The 10% is remade without the winter being read (§23's own numbers). The bend and its level are not: §24 made them on other winters, and they touch only the first morning here.
- **Utah's lines are rebuilt,** since nobody kept them: raw water around the point, times the same member's ratio, times one level a family and place measured on this fall's 36 real charts (1.80 and 1.74 at Alta, 1.29 and 1.49 at Jackson; day by day the two match at 0.96 to 0.997).
  At Alta that level slid from 1.87 to 1.70 (European) and 1.81 to 1.68 (American) between November and late December. §22 found that kind of terrain step within 4% of its mean in every month from November to April.
- **Checked on the live chart** (00z 12/25, report mornings 4 to 9): Alta 43.9" live and 44.2" rebuilt (European), 24.2" and 25.8" (American); Jackson 23.3" and 23.9", 14.9" and 16.0". The archive's American is the finer grid: 4 to 5% more water and 7% more snow here.

**What is compared.** Totals of 2 or 3 report mornings in the card's own windows (first due 3 to 8 mornings after the run's date, the last 9 at most), where the two starts *average* 5"+, so neither picks the storms.
What fell: the Collins stake's board (4 am to 4 am, scored as the next morning's report) and Rendezvous Bowl's archive (11 am to 11 am, §12). A total with a missing morning is dropped.
Alta has 4,403 such totals in 83 ten-day blocks, Jackson 4,019 in 81, less the reports' gaps. Ranges: 95%, whole 10-day blocks of issue dates redrawn within each winter, 10,000 times, seed 20261227.
- **Miss:** the average distance from the report, in inches. **Gain:** how much smaller the corrected start's is, as a share of today's.
- **Share above:** how many reports beat a start. Half is right, since our "most likely" is the middle outcome (`playbook/method.md` §4).

**The main reading, one for each place, first that fits**

| Words | When |
|---|---|
| **Keep today's start: the other is worse** | the gain's whole range is below 0; or the share above the corrected start is over 10 points from half, and further from it than today's |
| **Switch: closer** | the gain's whole range is above 0, and it misses by less in 4 or more of the 6 winters |
| **Switch: as close** | the gain's range stays above -5%, and the share above the corrected start is no more than 5 points further from half than today's |
| **Keep today's start: not settled** | anything else |

"As close" is enough to switch, on purpose: the case for it is one set of numbers for the same two models, not a sharper call. 5% of the miss is about a third of an inch on a typical storm. It would be put to Aybars as exactly that, never as an improvement. Alta and Jackson are judged apart, and one can switch without the other.

**What a switch must also pass** (else "Keep today's start", with the first that failed named)
- **Utah's level.** The same reading says "Switch" with the rebuilt lines 5% lower and 5% higher.
- **Weighed with NBM,** a simple stand-in for the steps after the start. Each start averaged half and half with NBM's own snow (its 06z run, totals ending by morning 6; at Alta its day runs an hour late): still "Switch". A start that only looks good alone would fail here.
- **At Jackson, not low.** If the whole range of the share above the corrected start is over half, Jackson keeps today's start, however the rest reads: a switch would write in a number already known to run short. Its water factor then gets its own test before this is asked again.
- **At Jackson, on the 5 am clock too.** The Bowl's 11 am day is inferred (§12), so the same reading on the avalanche center's 5 am day must also say "Switch".
- **No storm kind it reads high on.** Warm storms (-7 C or warmer 400 m above the stake, weighed by water), 15" and up, and first due 6 to 8 mornings out are each read apart. One is **left out of the switch**, and keeps today's start, if under 40% of its reports beat the corrected start and it misses by more there than today's. The rest is then read again and must still say "Switch". A slice left out would leave Aybars two sets of numbers for those storms, and the proposal would say so.

**Never both corrections.** The corrected start replaces the January tenth, whose card says so already, and takes over that card's line on "Cold NW flow", "Westerly orographic storms" and "Utah Snow Ensemble at 5–7 days": nothing is added to it for them; where one applies, start from whichever is higher; "Long cold NW flow at Alta" still goes first. Not tested on those flows, now or before. Later steps (NBM, NWS, the experts) stay as they are.

**Printed beside, deciding nothing:** the middle member in place of the average (not what the app prints, so it can't be the answer here); the live chart's own factors; January on, and November and December; under -12 C; 2 and 3 mornings; each family alone; each winter.

**What each answer does.**
- **Switch, for a place:** one proposal to Aybars, for that place and these windows only: the start is printed from the chart's saved run, the January card goes at Alta, the method gets a new version, and a dry run on the newest calls says what would have moved. The scan's step belongs to `pipeline/SCAN.md`'s owner thread.
- **Keep:** no number changes. The answer goes to the thread that owns the app's design, which then knows the two sets of numbers can't be merged this way.
- Either way this winter's grades of Utah's lines go on as drawn, and the current New Year's call is not touched by this work.

**What it can see** (`trial`: invented reports on the real totals, 60 tries a cell; scatter storm by storm of 0.5 / 0.7 / 0.9 on the log scale, and last 0.7 with whole winters swinging by 0.2 besides; NBM and the 5 am clock not in it). Times it said "Switch", either kind:

| Where the middle report really sits | Alta | Jackson |
|---|---|---|
| A tenth under today's start | 0 / 0 / 0 / 2 | 57 / 57 / 58 / 51 |
| At today's start | 0 / 2 / 7 / 8 | 13 / 26 / 36 / 30 |
| Halfway | 27 / 37 / 42 / 38 | 40 / 47 / 53 / 41 |
| At the corrected start | 59 / 58 / 57 / 52 | 59 / 60 / 59 / 53 |
| A tenth over the corrected | 60 / 60 / 60 / 58 | 15 / 23 / 31 / 28 |

So at Alta the test can tell the two apart, with about one wrong "Switch" in eight if winters swing. At Jackson they are only 8% apart, and "as close" is a common answer whichever is right: there it mostly guards against harm. With the corrected start true, warm storms were still left out by chance in 2 to 4 tries of 60 at Alta, the other two kinds in none.

**Weak spots.** All six winters were read before for near relatives of this question, and both sides are rebuilt. The January tenth was chosen on these winters' own reports, while the chart's factors are made without the winter read, which leans a little toward "Keep". The ranges redraw blocks inside winters, not winters. No real Utah chart from January to April has been seen. The two snow ratios are the same stand-in, so an error in it moves both starts together and mostly cancels. NBM's past runs are version 4, not today's 5. The chart's AI ensemble, a third of what the chart draws, is not tested. ECMWF's ensemble changed in June 2023 and May 2026. The Bowl's clock is inferred. 00z runs only.

**Built in** `research/our_start.py`: `pull`, `recipe`, `counts`, `trial` (none sets a forecast beside a report), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_our_start.py`, invented data.
**Order of work:** (1) these rules and the code reviewed on a different model; (2) one run; (3) the reading in `research/backtest.md`, "Where our snow number starts", checked by the reviewer; (4) a dry run on the newest calls. One PR. The cut-down forecasts go to `research-data`, `our-start/`.

## 42. Do the 15-day chart's ranges hold at Utah's level? (rules fixed Dec 26 2026, revised the same night after review, before any of these ranges was set beside a report)
**Why.** Aybars wants one number a model. §41 kept our call on Utah's lines, so the redesign thread proposes to show the chart's European and American at Utah's level too, at Alta and Jackson, and put that to Aybars on a card. §21 read the chart's ranges and its days past 8 at the gauge's level only.
**Gate:** that card, and what the redesign may say about a range or a day past Utah's last morning.

**The move, as the redesign would do it.** Each morning, every member's snow times Utah's average for that model over the chart's average for that model. Past the last morning Utah's chart reaches (9 here), and on a morning where the chart averages under 0.05", the ratio of the two totals over mornings 2 to 9. Members keep their spread around the average, so a lower level also means a narrower range.
Printed beside: one ratio for the whole run.

**Seen before.** All of §41's results: on storm totals 3 to 9 mornings out Utah's lines held about 0.8 of what fell at both places and the chart's 0.97 and 0.76. §21: on water, at the gauge's level, the possible range held about what it says. So at Alta Utah's level should lose reports over the top of the range, and at Jackson, where Utah's level is the higher of the two, it should gain a few, if anything changes. How many is the question.

**Data and terms.** §41's: 00z European and American, six winters, its rebuilt Utah lines, factors made without the winter being read, the Collins stake and Rendezvous Bowl, its blocks and seed. New: the same pull for mornings 10 to 14 (`chart_level.py pull`). Morning 14 is the last whole one in a 15-day run.
- **Possible:** from the 10% to the 90% member, meant to have 1 report in 10 over its top. **Likely:** 25% to 75%, 1 in 4 over its top. Read as `app/app.js` reads them for all its ensembles together: each weighs alike, an end is a member's, rounded to whole inches as shown, and counts as inside.
- **Windows:** the whole run, mornings 2 to 14 together (every run); three mornings first due 10 to 12, and first due 3 to 7 (where the two levels average 5"+); one morning, 10 to 14 and 2 to 9 (1"+).

**One reading a place, on reports over the top of the possible range, for the whole run and for three mornings first due 10 to 12**

| Words | When |
|---|---|
| **Worse** | at Utah's level the share over the top is 5+ points further from 10% than at the gauge's, and the 95% range of that difference is above 0 |
| **Better** | the same the other way |
| **No difference shown** | anything else |

Only the top is read. On three mornings the bottom often sits at 0", where a dry report counts as inside, and whole-inch ends that count as inside widen every range a little, so the share held runs over 80% even for a perfect chart (about 84% on the whole run, 89% on three mornings) and a level that loses big reports could pass for closer to it. The first draft read the share held; invented reports showed this, and it was changed before any real one was opened. A level too high can be at most 10 points off by this measure, one too low far more, so the two shares themselves are read too.
Read the same way but marked supporting: the top of the likely range (aim 25%), and the other windows. Printed beside: reports under and inside each range, its width, the average over what fell, the average's miss, members with 12"+ in three mornings beside how often 12" came, and what each model's own range holds, which the app also shows and which gets no reading.
The whole run's 13 mornings reach past a 10-day block, so it is redrawn in 20-day ones, as §21 did for its totals.

**What it does.** Nothing by itself. The shares go to the redesign thread and to Aybars, whatever the card says. *Worse* means a page at Utah's level says so beside the range, or takes its ranges from the gauge's level; that is theirs to pick.

**What it can see.** From forecasts alone (`counts`), Utah's level is 0.76 times the gauge's at Alta and 1.09 times at Jackson. About 830 whole runs a place in 43 twenty-day blocks, before the reports' gaps; 1,848 and 1,743 windows of three mornings first due 10 to 12, in 84 ten-day ones.
On invented reports that behave like one more member of one level (`trial`, 60 tries, spells of five days hanging together), worse / better / no difference:

| | Reports like the gauge's level | Reports like Utah's level |
|---|---|---|
| Alta, whole run | 59 / 0 / 1 | 0 / 51 / 9 |
| Alta, three mornings first due 10 to 12 | 46 / 0 / 14 | 0 / 27 / 33 |
| Jackson, whole run | 2 / 0 / 58 | 0 / 35 / 25 |
| Jackson, three mornings first due 10 to 12 | 0 / 0 / 60 | 0 / 3 / 57 |

So if reports are like the gauge's level, Alta's answer should show; if they are like Utah's, on the whole run mostly and on three mornings under half the time. Jackson's two levels mostly can't be told apart. "No difference shown" means neither level's top sits clearly further from its aim, not that both are right: the shares themselves say that.

**Weak spots.** §41's. The American's snow ratio at Alta steps down by about 5% after hour 240 (11.9 to 11.2), most likely because the archive's ground is coarser there than the one its temperature is worked from; it lowers both levels alike, by 1% on the whole run and 3% on mornings 10 to 12. Three mornings, the whole run and single mornings share the same storms, so they are not five separate answers. The chart's European AI has no Utah line and no past winters, so its borrowed factor is not tested. Runs of 12z reach a different last morning.
**Built in** `research/chart_level.py`: `pull`, `counts`, `trial` (no forecast beside a report), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_chart_level.py`, invented data. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked; one PR.

## 43. Do Alta's early-winter storms ski worse, and does waiting for later ones pay? (rules fixed Dec 26 2026, revised the same night after review, before any older storm was scored)

**Why.** §40's part 4 found, after its reading, that at Alta simply taking no chase before mid February gave 3.3 good ski days a winter against 2.2 for the first two 20"+ storms, and that 20"+ trips before Jan 10 skied well 32% of the time against 48 to 67% later. Picked looking back, so it proves nothing yet. If real, it says when in the winter a chase to Alta is best spent. **Gate:** whether Aybars is asked for a rule card on it, before next winter's first chase; a storm this winter is not judged by it unless they say yes to the card.

**Already seen, so not blind.** Every winter from 2004-05 on. For the older winters: the observer's snow totals by trip (§35's part 8, inches only) and how much of the water it caught by era (§36). Jan 10 and Feb 15 were both picked on the newer winters. `check` has shown how many older trips fall early and later (42 and 179), and the reviewer how complete the old balloons are and whole winters' average wind and warmth. Not seen: any older storm's wind, warmth or good days.

**Data.** Winters 1957-58 to 2003-04, Alta only (no daily snow for Rendezvous Bowl that old with water or a balloon near it). *Snow:* NOAA's Alta observer, times §35's one factor, 1.22; read at 6 am to 1985-86, in the late afternoon since, an evening's reading going to the next morning. *Air:* Salt Lake City's balloon at 5 am and 5 pm MST, 700 mb. *Trips:* §35's three mornings, 20"+, first mornings Dec 15 to Apr 10. *Good days:* §34's four checks, except that **Light** is the 700 mb temperature over the top layer's 24 hours, -7.5 C or colder (Jackson's way), in every winter: the observer caught about a third too little water from 1986-87 on. A trip with any of the four checks missing on any day is left out and counted (12), even when another check failed: else bad trips would stay where good ones drop. Winters with temperature and wind in under 85% of their soundings are out of both readings: 1970-71 to 1972-73, whose balloons have little or no wind. That leaves 44, and 33 of them have 90% of their days.

**Can this scoring see the pattern at all?** Checked first on the newer winters (`check`): later trips skied well 25 points more often than early ones with the stake's snow, 23 with the observer's. So yes. There the difference is mostly wind: 41% of early days were too windy against 20% later (26 and 16% with the observer's snow); too little snow or dense snow differ little.

**1. Do early storms ski worse? (the reading)** Trips of 20"+ that skied well (two or more good days of three): the share for first mornings from Jan 10 on less the share for Dec 15 to Jan 9, all older winters together, 90% range with whole winters redrawn. **"Holds"** if it is 10 points or more and the range is above 0. **"Not there"** if the whole range is under 10 points. Else **"Not decided"**.
**2. Does waiting pay? (the second reading)** Two chases: good days a winter from the first two 20"+ trips on or after Feb 15, less those from the first two of the winter; older winters with 90% of their days; 90% range. **"Holds"** at 0.25 or more with the range above 0, **"Not there"** if the whole range is under 0.25, else **"Not decided"**.
Beside them, as descriptions: the four stretches of §40's table, which check fails, and the two clocks apart (to 1985-86, and since).

**What it can see** (`tries`: 400 deals of the newer winters' scores to the older winters' real trips)

| Made-up truth | 1: Holds / Not decided / Not there | 2: Holds / Not decided / Not there |
|---|---|---|
| As strong as in the newer winters | 86% / 14% / 0% | 48% / 52% / 0% |
| No pattern | 5% / 58% / 37% | 2% / 60% / 39% |

The deals draw from the observer's 23-point gap, each trip from newer trips within 20 days of its date, which blurs the step at Jan 10 a little; and they treat trips as independent.

**What would lead to what.** Both hold: Aybars is asked for one rule card, Alta only, at most *working*: early-winter storms there have skied worse, and two sets of winters gained by waiting. The card names a cause only if that check has the largest gap between early and later days in the older winters too; what to do about it (wait for a calm forecast, say) is untested, and the card says so. Only 1 holds: the same card without a word on waiting. Only 2 holds: no card, since nothing would say why waiting pays; a description, and the lead stays in `TODO.md`. Neither: no card, the lead leaves `TODO.md`, and the page says so. Nothing here speaks of Jackson, where waiting did worse in the newer winters, and nothing changes without their yes.

**Weak spots, known now.** Colder, snowier winters than today's. From 1986-87 the observer's day ends in the afternoon: that night's snow misses Fresh, and Light's balloon hours sit about 12 hours after the snow they judge. The factor comes from newer winters. The balloon is 25 miles away and above the ridge, not on a run. The measure knows nothing of closures, base depth, crowds or light, and early in the winter thin cover counts against a trip too, unseen here. **Built in** `research/early_winter.py`.

## 44. Do our own ranges at Alta and Jackson leave the top too low? (rules fixed Dec 26 2026, revised the same night after review, before any of these ranges was set beside a report)
**Why.** §42 found that the 15-day chart's "possible" range, moved to the level our call starts from, is beaten by 24% of Alta's storms where 10% should beat it. Our own ranges start from that level too. Since Dec 22 a total of 6"+ first due 4 to 9 mornings out starts at set shares of its most likely
(`band_score.py --range`, card "Ranges widen with distance"), wider than those members. Those shares were set on *water at gauges around a corrected middle* (§16), so they say nothing yet about inches, or about a middle that runs low. The odds of 12", 18" and 24" in every brief are made from the same range.
**Gate:** the top of the range, and the odds of a big storm, in a call at Alta or Jackson 4 to 9 mornings out. **Next use:** January 2 and 3. Nothing changes without Aybars's yes, and the logged New Year's calls stay.

**Seen before the rules were fixed.** The six winters are read (§§41, 42), and their results lean on this answer:
- Today's start held 0.80 of what fell at Alta and 0.82 at Jackson; 56% and 54% of reports beat it. By temperature at Alta: 0.69 of what fell under -13 C, 1.04 to 1.40 from -7 C up.
- The members at the same level: 24% of reports over their 90% line at Alta, 21% at Jackson.
- 12"+ in three mornings first due 3 to 7 came 59% of the time in §42's windows at Alta, where 42% of members at Utah's level had it; 48% against 35% at Jackson.
- §16's shares held 79 to 82% of these winters' water, both places and Colorado together, around a middle corrected for each place.
- **Not seen:** any report beside one of our ranges, or beside a rebuilt one. So "Too low" would be no surprise at Alta; how much, and whether a raise holds on another winter, is open.

**The ranges.** §41's rebuilt start for each total (the middle of Utah's two lines, a tenth more at Alta from January 1 to April 10), rounded to whole inches as the most likely. Kept where that is 6"+ and the first report is due 4 to 8 mornings out (the rule goes to 9, the data to 8). Low and high are `band_score.start_shares`, rounded the way the brief does it.
Totals of 2 or 3 mornings (three-morning ones first due 7 at the latest, so the calls first due 8 are all of two), reports and clocks as in §41. 3,278 calls at Alta and 3,142 at Jackson, 80 ten-day blocks each, less the reports' gaps. All nine rows logged at these places on Dec 23 to 25 that the rule covers carry the rule's own ends, so this is the range Aybars is shown.
95% ranges: whole 10-day blocks of issue dates redrawn within each winter, 10,000 times, seed 20261227.

**The reading, one for each place: reports over the top of the range, where 10% is right. First that fits.**

| Words | When |
|---|---|
| **Too low** | 15% or more are over it, the 95% range is all above 10%, and at least 4 of the 6 winters are above 10% |
| **Too high** | 5% or less, the range all below 10%, and at least 4 winters below |
| **About right** | the whole 95% range lies in 5 to 15% |
| **Not settled** | anything else |

The bottom is printed without a reading: many low ends are 1 to 3", reports are whole inches and an end counts as inside, so even an honest bottom shows only 6 or 7% under it (the reviewer's tries).

**Is it the top, or the most likely?** Either can put reports over the top. The most likely **reads low** if the whole 95% range of reports above it is over half. On invented reports an honest one shows 47%, one 1.35 times too low 62%.

**If the top is too low at a place: one raise, for that place.** The top's share times the smallest number, in steps of 0.05 up to 2.5, that leaves 10% or less over it. Made on five winters and tried on the sixth, each in turn. **It works** if the six tries together leave 5 to 15% over the top and the interval score (§16: the width, plus ten times any miss past an end, over the rule's most likely, the same for every range compared) is no worse than the rule's.
Passing is no separate proof: a top that reads too low nearly always has a raise that works.

**What Aybars is told**
- **The top too low, its raise works, the most likely not shown low:** one proposal, the raise made on all six winters: what it does to the range and the odds, and a dry run on the newest calls.
- **The top too low, its raise works, and the most likely reads low:** the same proposal, and it says first, in plain words, that the most likely runs low too and the raise stands in for part of that. It shows 6", 12" and 18"+ said against came *after* the raise, since raising the top alone barely moves the odds near the most likely.
  Beside it, what moving the most likely instead would do (the smallest move that leaves half above it, made and tried the same way, with the rule's range around it). That move is **never proposed from here.** §41 compared today's start at Alta with one about a fifth higher and got "not settled": 56% of reports beat today's, and the higher one missed by 1.8% more. If this makes a case for a smaller move, it gets its own test, and a raise of the top would come off again with it.
- **Any group below with 10% or less over the top already** is named, since the raise widens it for nothing.
- **The top not too low, or a raise that doesn't work:** no change. A most likely that reads low is still told, with no proposal. "No change" doesn't clear the top: one that is 1.2 times too low gets a proposal only about one time in three (the reviewer's tries, winters swinging by 0.2). An honest top gets one about 1 time in 100, 2 to 4 with winters swinging by 0.4.

**Beside, deciding nothing:** first due 4 to 6 and 7 or 8; most likely 6 to 11" and 12"+; two and three mornings; before and from January 1; three bands of temperature; each winter; the same calls at our habit before the rule (0.50 to 1.70 times); how often 6", 12", 18" and 24" came against the odds a brief would have stated, the rule and the raise on the same calls; the likely band. A raise only for some storms would need its own test.

**What it can see** (`trial`: invented reports on the real calls, 100 tries a cell, spells of five days hanging together; then the same with whole winters swinging too, by 0.4). Times it said Too low / About right / Not settled / Too high:

| Really over the top | Alta | Alta, winters swing | Jackson | Jackson, winters swing |
|---|---|---|---|---|
| 3% | 0 / 0 / 0 / 100 | 0 / 0 / 11 / 89 | 0 / 0 / 0 / 100 | 0 / 0 / 11 / 89 |
| 10% | 0 / 77 / 23 / 0 | 8 / 43 / 42 / 7 | 0 / 73 / 27 / 0 | 8 / 50 / 36 / 6 |
| 15% | 47 / 10 / 43 / 0 | 37 / 21 / 40 / 2 | 50 / 9 / 41 / 0 | 40 / 17 / 42 / 1 |
| 20% | 99 / 0 / 1 / 0 | 81 / 8 / 11 / 0 | 97 / 0 / 3 / 0 | 77 / 6 / 17 / 0 |
| 25% | 100 / 0 / 0 / 0 | 90 / 2 / 8 / 0 | 100 / 0 / 0 / 0 | 89 / 1 / 10 / 0 |

So a top that is beaten twice as often as it should be is found about four times in five, and an honest one is called too low about one time in twelve if winters swing that much.

**Weak spots.** The start is rebuilt, not Utah's own past charts, and a real call's most likely moves off it for NBM, the experts and the flow; this grades the start and its range, not those steps. The six winters are not fresh, and three of them helped set the shares. First due 9 is not in the data, and calls 1 to 3 mornings out are ranged by judgment and not read here. 00z runs only.

**Built in** `research/our_range.py`: `counts`, `trial` (no report opened), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_our_range.py`, invented data. **Order of work:** as §41: rules and code reviewed on a different model, one run, the reading in `research/backtest.md` checked by the reviewer, a dry run if anything is proposed.

## 45. Would the 15-day chart read right at Jackson if its water were raised to Rendezvous Bowl? (rules fixed Dec 26 2026, revised the same night after review, before any forecast at the new level was set beside a report)
**Why.** §§41 and 42 found the chart low at Jackson: over whole runs it holds 0.78 of what falls, and 30% of reports beat the top of its "possible" range, where 10% should. Its water is set to a gauge on Teton Pass (Phillips Bench, 8,170 ft, 8.5 km off), not to the Bowl (9,580 ft).
Aybars wants fewer numbers that disagree, so this is about replacing Jackson's numbers, never adding a set. **Gate:** which level the chart's European and American show at Jackson (his open card says Utah's), and whether our call there can start from the same numbers.

**Which snow the chart is meant to show: Rendezvous Bowl's stake,** which our Jackson calls forecast and are scored on (`DECISIONS.md`, Dec 14; `pipeline/obs.json`). The resort's headline has been the higher of the Bowl and Raymer on the days checked, so a chart right at the Bowl should sit under it. The headline is printed beside and decides nothing.

**The new factor: one step up for every model.** The Bowl's inches for each inch of water at the gauge, over the inches the chart makes of an inch there. Today's factors stay underneath, since they turn each model's water into the gauge's (over these six winters the gauge caught 0.96 of it).
- **From reports and the gauge alone:** 31 winters, 1995-96 to 2025-26, November 15 to April 15, 15.85" an inch; one winter's spread is 2.4 (12.2 to 23.1).
- **From forecasts alone:** the chart makes 12.9 to 1 there, both models, six winters.
- **The step is 1.23.** A winter being scored is left out of it (1.21 to 1.23), as it already is of the factor under it (§41). From the 25 winters before the six it is 1.20.
- With it the European and its AI go from 1.25 to 1.53, the American from 1.18 to 1.45. "A normal 15 days in winter", now the gauge's 35", would become the Bowl's own average, 41".
- **The single run** (1.24 to 1.52) moves with them or not at all, because it is drawn on the same chart and must be on the same yardstick. If its two winters of first hours come to over 1.15 times what fell at the new factor, the proposal says so beside it. That line is read on NCAR's copy, 1 to 12% wetter than the map's (§39), so it leans high.
- It is one number because it belongs to the place, not to a model, and so it can go on the AI, which has one past winter, too few to test. It goes on the water, so the page's snow ratio and its "dense" and "light" don't move. Whether water or ratio is short can't be told: the Bowl's own water has been read only since this December (12 mornings: 1.10 times the gauge's, at 10.6 to 1, so 11.6" of snow for an inch at the gauge, less than the chart makes; 29" of snow in all).

**One change to its shape is tried, once: a tilt with temperature.** More snow in the cold and less in the mild, e to the b for each degree from -11 C (400 m above the stake), flat past -20 and -4, the total left as it was. b is fitted on the other five winters' reports, mornings 2 to 14. Seen before: today's chart held 0.65 of what fell under -12 C and 1.00 at -7 C or warmer.
It is **kept** only if storm totals (§41's: 2 or 3 mornings, first due 3 to 8, both averaging 5"+) miss by less with the whole 95% range above 0, in 4 or more of 6 winters, and no window below reads "Worse" with it than without. If kept it is the "Bowl's level" in both readings and in `headline`, and the app would carry it as Alta's bend is carried: on the snow ratio, never the water, at the b fitted on all six winters, for the whole 15 days. Nothing else is tried: no factor for each model, half season or wind (§25 found none that helped).

**Seen before the rules were fixed.** Everything in §§41 and 42, on these same reports: whole runs 0.78 of what fell and 30% over the top at today's level, 0.84 and 20% at Utah's; each model alone 0.73 (European) and 0.79 (American) on storm totals. So a step near 1.28 was known to make the average right, and 1.23 was not picked for that: it comes from the longer record. How the ranges, the miss and the call do at it was not looked at. The gauge's factors by winter run 1.04 to 1.46 (European) and 0.89 to 1.33 (American), rising from the first three winters to the last three.

**Reading 1, the chart.** §42's data, terms and measure (reports over the top of "possible", aim 10%; Better or Worse from 5 points with the 95% range on one side of 0). Windows: the whole run, mornings 2 to 14; three mornings first due 3 to 7 and 10 to 12, where the three levels average 5"+.
The Bowl's level **beats** another if it reads Better on the whole run and Worse on neither three-morning window; the shares over the top and under the bottom, on the whole run, are together closer to 10% each; and its average miss is no more than 5% larger on any of the three.

| Words | When |
|---|---|
| **Use the Bowl's factor** | it beats today's level and Utah's |
| **Better than today's, not shown better than Utah's level** | it beats today's only |
| **Not shown to be better than today's** | anything else |

**Reading 2, our call's start.** §41's question again, at Jackson only, with the chart's numbers at the Bowl's level: §41 said it wouldn't be asked again before this factor had its test. Its table, its windows and every check stand as written: Utah's level 5% either way, NBM weighed in, not low, the 5 am clock, the storm kinds it reads high on.

**What the two do.** One proposal to Aybars, on a card, with a dry run on the newest saved runs.

| The chart | Our call | Asked of Aybars |
|---|---|---|
| Use the Bowl's factor | Switch | **One set at Jackson:** the chart at the Bowl's level, and our call starts from it in place of Utah's lines. If a storm kind is left out of the switch, the proposal says those storms would keep two sets of numbers |
| Use the Bowl's factor | Keep | A choice, said plainly: the chart at the Bowl's level, truer but about a tenth above where our call starts, with one line on why, as at Alta; or Utah's level, which matches the call. Never both |
| Either other answer | any | Nothing new: Utah's level at Jackson, as on his card |

The redesign thread gets the answer whichever it is. A change to the call's start is a new method version and belongs to `pipeline/SCAN.md`'s owner thread.

**Printed beside, deciding nothing:** whether Utah's level beats today's by the same rule; the likely range (aim 25%); single mornings; each winter; each model alone; Raymer, and the higher of the two stakes; the members with 12"+ in three mornings beside how often it came, for the page's note, which was read at the gauge's inches; the single run's first hours over two winters; and the resort's headline (`headline`, run where the private file is, shares and counts only).

**What it can see.** 830 whole runs in 43 blocks, 2,272 and 1,799 three-morning windows in 82 and 84, before the reports' gaps; 4,342 storm totals. The new start is 1.13 times today's. On invented reports (`trial`, 30 tries; one more member of a level, spells of five days hanging together, winters swinging by 0.15), use it / better than today's only / not shown:

| Reports like | The chart | Our call, main reading alone: switch / not settled / worse |
|---|---|---|
| today's level | 0 / 0 / 30 | 0 / 0 / 30 |
| Utah's level | 0 / 5 / 25 | 0 / 1 / 29 |
| the Bowl's | 8 / 12 / 10 | 6 / 8 / 16 |
| the Bowl's, no swing between winters | 13 / 9 / 8 | 2 / 15 / 13 |
| 1.12 times the Bowl's | 16 / 12 / 2 | 20 / 9 / 1 |

So it said "use it" in none of 60 tries when it shouldn't have, and often missed it when it should. A tilt was never kept by chance (0 of 150); how often a real one would be kept was not tried. The first draft capped reports under the bottom at 20%; invented reports went over that even when the level was right, so it became the rule on both ends, before any real one was read.

**Weak spots.** §§41 and 42's. The six winters have now been read three times. A winter's own step runs from about 0.95 to 1.8, so one winter can sit far off a right factor. The step mends the level, not the spread. The Bowl and the gauge drift apart over the years: 15.0" an inch in the first ten winters, 17.5 in the last six, and this December's few mornings point below the chart's own level. The AI's factor stays borrowed.
**Built in** `research/jackson_bowl.py`: `step`, `counts`, `trial` (no forecast beside a report), `score` and `headline`, which refuse without `--reviewed`. Tests: `pipeline/test_jackson_bowl.py`, invented data. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked; one PR.

## 46. Do our odds of a big storm at Alta and Jackson really run short, and what mends them? (rules fixed Dec 26 2026, before any older winter's odds were set beside a report)
**Why.** §44 found, after its result, that where a brief would have said 44% for 12"+ at Alta it came 54% of the time (Jackson: 36% and 43%), in all but warm storms at Alta and in the coldest at Jackson. Aybars, Dec 20: the under-call on big days is a priority. That lead was found by looking, on six winters read many times, so it could be luck.
**Gate:** the chance of 12", 18" and 24"+ in a call at Alta or Jackson 4 to 8 mornings out, and the most likely it is made from. **Next use:** any storm after New Year's. Nothing changes without Aybars's yes, and the logged New Year's calls stay.

**Seen before the rules were fixed**
- Everything in §§41, 42 and 44 on the six recent winters, 2020-21 to 2025-26. From §44: a tenth on the most likely puts half of Alta's reports over it; cold storms held 0.74 and 0.73 of what fell, warm ones 1.12 and 1.09.
- §45 (another thread, on Jackson's chart): one step of 1.23 on the chart's water makes "Switch: as close" for our start there, outside warm storms. **A lean with temperature on that chart was tried on these winters and not kept:** 5.7% less snow a degree warmer, steady from winter to winter, but no smaller miss on storm totals (0.1%, -3.4 to 3.4). Its 12"+ odds at days 10 to 12 have been read and were honest.
- §24: at Alta, Utah's snow ratio is too flat with temperature on 20 winters of the stake's own water, and mending it helped 3 days out, not at 6 or 9, on a single run.
- **Not seen:** any forecast total for the older winters beside what fell, but for 20"+ storms in §37.

**Two groups of winters**
- **Older, for luck and for the lean:** 2000-01 to 2018-19 less 2003-04 (Alta from 2004-05, when the Collins file starts). NOAA's reforecast of the same American model we use now, five members, every third run from December 11 to April 7: §37's saved water, and heights read for this (`pull`) for each member's own temperature and wind.
  Utah's ratio is made from them by §41's recipe for that layer. One level a place, 1.53 at Alta and 1.27 at Jackson, brings that to where our calls start, set on the recent winters' forecasts alone.
  A day Alta's older file doesn't list counts as no snow (§26 checked that against Snowbird's gauge: wrong on about 2%).
- **Recent, to try a change on:** §41's six winters, with the start our calls really use.
- **Five members read the odds as a little better than they are.** On the recent winters, made from the American's first five members, the gap at 12"+ is 7 points at Alta where the whole start has 10, and 2 at Jackson where it has 7. So the older winters lean against finding a shortfall, and **question 1 puts that back: 3 points at Alta, 5 at Jackson.**

**The calls, the range and the odds** are §44's: 6"+ most likely, first due 4 to 8 mornings out, 2 or 3 mornings, the rule's range, and `band_score.chance` for 12", 18" and 24"+, all three for every call. Every start is graded on the same calls, the ones a brief makes today.
**The odds score:** the squared gap between the chance and what came (1 or 0), averaged over the three lines. Lower is better. 95% ranges, 10,000 redraws, seed 20261227: *whole winters* wherever the older ones are in it (15 at Alta, 18 at Jackson), since with blocks inside winters honest odds read "More than luck" 18 times in 100 when winters swing; ten-day blocks of issue dates within winters on the six recent ones alone, too few to redraw whole.

**Question 1: is it more than luck?** 12"+, came less said, on the older winters, with the points five members hide put back, a reading for each place. The gap without those points is given beside it, and the write-up says so if they decide the reading. First that fits.

| Words | When |
|---|---|
| **More than luck** | 3 points or more, and the 95% range all above 0 |
| **No shortfall worth acting on** | the range all under 5 points |
| **Not settled** | anything else |

Without "More than luck" at a place, no raise goes on there, and at Alta not the chart's start either (§41 left it "not settled"). A lean can, since it has to be real on the older winters by itself. So can the chart's start at Jackson, where §45 already read "Switch: as close" on the miss.

**Question 2: what mends it?** Three starts in place of today's. No other is tried.
- **A raise:** Utah's middle times one number for the place, in place of the January tenth. Made on five recent winters, tried on the sixth. What would go live is the one number that fits all six best.
- **A lean:** the same, times e^(b × degrees from -11 C), 400 m above the stake, flat past -20 and -4 (§45's shape). **b is made on the older winters alone,** one for both places; the number beside it as for the raise. Both are the values with the lowest odds score; live, b from all the older winters and the number from all six recent ones.
- **The chart's start:** the middle of the 15-day chart's European and American, as §41 has it, with §45's step at Jackson; in a warm storm (-7 C or warmer) today's start stays, as §§41 and 45 found it reads high there. Nothing is fitted here. It's in because it would give Aybars one set of numbers outside warm storms, which is what he asked for.

**A start passes at a place** if, on the six recent winters, all of these hold:
1. *a raise or a lean:* its odds score is lower than today's, with the 95% range clear of 0 on the older and recent winters together (each winter scored by a fit made without it), and lower in 4 or more of the 6 recent ones. *The chart's start:* no more than 2% higher at the far end of the range, on the recent winters alone, as there is no older chart: its case is one set of numbers, not sharper odds;
2. said and came are within 5 points at 12"+ and at 18"+;
3. its most likely misses by no more than 2% more than today's;
4. no more than 15% of reports over the top of its range, or under the bottom.

**A lean must also be real:** on the older winters, each left out of its own fit, its odds score beats a raise's with the 95% range clear of 0.
**Which one is put forward.** A lean stands only if it passes and beats a raise with the range clear of 0, or the raise fails or is barred by question 1. The chart's start, if it passes, unless a lean stands and beats it the same way. Else a lean that stands. Else a raise. Else nothing.

**What each answer does,** at each place, first that fits
- **A start is put forward:** one card for Aybars with why, what it does to the odds, the most likely and the range, and a dry run on the newest calls. It is a **trial**: these winters are read, so it is graded on this winter's saved runs after April 30 and stays only if it holds. If it's the chart's start, the proposal says which storms would keep two sets of numbers (the warm ones), and passes on §45's caution that the chart runs about a fifth high in dense storms at Jackson and a fifth low in light ones.
- **More than luck, but nothing passes:** no change to a number. Aybars is asked whether a brief should say it in words ("our odds of 12"+ here have run about N points short", N from the recent winters, whose start is the one we use).
- **"Not settled":** no change, and the lead stays open in IMPROVE.md until this winter's saved runs can be read.
- **"No shortfall worth acting on":** the lead is closed, with both groups' numbers beside each other.
- The card "Alta's start, January to April" goes if a start here replaces it. Nothing here goes on top of it.

**What it can see** (`trial`: invented reports on the real calls of both groups, 60 tries a row, storm scatter 0.6 on the log scale, mostly shared within five days, winters swinging by 0 or 0.2; older calls get the scatter between five members and the whole start on top, 0.33 at Alta and 0.26 at Jackson; the ranges on 300 redraws). Question 1's three answers in the order of its table; then what is put forward.

| What is true | Winters swing by | Alta: points short | luck / not settled / none | put forward: raise / lean / chart / nothing | Jackson: points short | the first | the second |
|---|---|---|---|---|---|---|---|
| Today's start is right | 0 | -1 | 1 / 6 / 53 | 0 / 0 / 0 / 60 | 0 | 1 / 11 / 48 | 0 / 0 / 0 / 60 |
| Today's start is right | 0.2 | -1 | 2 / 28 / 30 | 0 / 0 / 0 / 60 | +1 | 4 / 35 / 21 | 0 / 0 / 9 / 51 |
| It should be a fifth higher | 0 | +8 | 59 / 1 / 0 | 10 / 0 / 39 / 11 | +10 | 59 / 1 / 0 | 10 / 0 / 40 / 10 |
| It should be a fifth higher | 0.2 | +8 | 45 / 15 / 0 | 4 / 0 / 15 / 41 | +10 | 57 / 3 / 0 | 3 / 0 / 18 / 39 |
| 3% less a degree warmer | 0 | -1 | 0 / 7 / 53 | 0 / 3 / 0 / 57 | 0 | 2 / 10 / 48 | 0 / 1 / 2 / 57 |
| 3% less a degree warmer | 0.2 | -1 | 1 / 28 / 31 | 0 / 2 / 0 / 58 | +1 | 3 / 35 / 22 | 0 / 1 / 9 / 50 |
| 6% less a degree warmer | 0 | -1 | 0 / 7 / 53 | 0 / 27 / 0 / 33 | 0 | 0 / 11 / 49 | 0 / 23 / 2 / 35 |
| 6% less a degree warmer | 0.2 | -1 | 0 / 30 / 30 | 0 / 13 / 0 / 47 | +1 | 4 / 35 / 21 | 0 / 11 / 8 / 41 |

- **With today's start right,** no raise and no lean goes on in 240 tries, and nothing at all at Alta; at Jackson the chart's start does in 9 of 120, all with swinging winters.
- **A start a fifth too low** reads "More than luck" in 220 of 240, but something is put forward in only 139 of the 240, and in 40 of 120 when winters swing. So "more than luck, but nothing passes" is a likely answer even when a raise is due.
- **A lean of 6% a degree** is put forward in 74 of 240, one of 3% hardly ever. The size fitted is right within about 2%. So "no lean" would not mean there is none.
- The points put back for five members leave honest calls within a point of 0 at both places, by a route that uses forecasts alone.

**Weak spots.** The older winters stand on five members of one model, every third run, and one level set on other winters; the European isn't in them. The points put back come from the six recent winters and count as exact. Both groups' snow ratio is §41's stand-in. The lean's shape is §45's, seen on the recent winters. The calls are picked by today's start, which leans a little against any other. A real call moves off its start for NBM and the experts. Collins and the Bowl changed how they measure over 20 years in ways nobody has checked here.
**Built in** `research/big_odds.py`: `pull`, `counts`, `trial` (no older report opened), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_big_odds.py`, invented data. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked; a dry run and a card if a start is put forward. One PR.

## 47. Does "cold and calm" pick the better-riding days at Jackson too? (rules fixed Dec 26 2026, revised the same day after review, before any fresh day's words were read)
**Why.** §34's flag, seen 4 or 5 days out, picked Alta's better-riding powder days. Aybars is weighing Alta against Jackson for New Year's and it has never been tested at Jackson. **Gate:** whether they are asked to have it shown for Jackson storms at WATCH or higher.

**The record.** The Bridger-Teton Avalanche Center's page of field reports: dated, written by skiers, guides and its own forecasters about the day they were out, public back to November 2022 and no further. In the four winters 2022-23 to 2025-26, 122 of Rendezvous Bowl's 153 fresh days (§34's Fresh) have a report from the Tetons with words on the riding or the surface. Its morning bulletins go back to 2003, but before 2022-23 they say almost nothing about how the snow rode (129 of 708 fresh days with any match for §34's word list, most of it heavy snowfall and avalanche advice). So this is four winters, against thirteen at Alta.

**Already seen, so not blind.** The flag against Jackson's own day measure (`research/backtest.md`: storms with two or more flagged days skied well 78% of the time, the rest 49%), where both sides come from the same model. How often the flag is up on these days (77 of 153). The words of days that can't be in the test: not fresh, and not next to a fresh day, or from winter 2019-20, which has no past run.

- **Words:** for each fresh day, §34's script (same word list, numbers out) cuts the Tetons reports dated that day, that morning's bulletin and the next morning's. Sonnet 5.6 rates every day with any words 1 to 5 or "no statement", by §34's instructions with the place and the columns changed (`research-data`, `storm-ski/RATE-JACKSON.md`); Opus 5.6 rates 40 of them (seed 470). Each reader sees one file and isn't told what is tested.
- **Flag and its cutoffs:** Alta's, unchanged, as `storm-ski/cold_calm.csv` already holds it for Jackson: the run 4 days before, else 5; the 48 hours' water at -7.5 C or colder at 700 mb; wind under 20 kt. The two stakes stand at the same height (Rendezvous Bowl 9,580 ft, Collins 9,660), so the cold line means the same snow. The wind line doesn't mean quite the same wind: at Alta the model's usual 4 kt shortfall against the balloon is added back, and Jackson has no balloon near, so 20 kt there may be nearer 24. No cutoff is fitted to Jackson's words: four winters are too few to pick one and test it. Beside it, as descriptions only: 16 kt (Alta's line on the model's own scale), 25 kt, cold alone, calm alone, and the runs 2 or 3 and 6 or 7 days before.
- **It passes** if, on 60+ rated days, a cold-and-calm day outranks another 60% of the time or more (ties half); the 90% range is over 50%; both pairs of winters are over 50%; and it beats forecast snow (§34's, over or under the middle rated day) by a margin whose range is wholly above 0. Ranges redraw spells of rated days (a new one after five days without), since four winters are too few to redraw. Printed beside, as descriptions: pairs within one winter and within one calendar month (the flag was up on 32 of 50 days with words in 2022-23 and 3 of 27 in 2025-26, so a pooled figure could be one winter against another), and the days with a field report alone.
- **No test** if under 60 days are rated, or the readers miss §34's bars (within a point on 80%, rank 0.5). **Dropped** if it misses and the range's top is under 60%. **Undecided** for any other miss: it stays a lead, and this winter's days join it in spring.
- **Second question, does Jackson's day measure hold?** §34's four checks at Jackson were never set against words. Same bar as Alta's: a good day outranks another fresh day 65% of the time, range over 50%, 60+ rated days. Inches (two mornings, over or under the middle) and each check alone are printed beside it. If it misses, the page says Jackson's storm list is unchecked.

**What would lead to what.** A pass: Aybars is asked whether Jackson's days get the same line, "if it snows", with the four winters named. Anything else: the card keeps saying "not Jackson", now with the reason. **It can't say which place to go to:** it compares powder days at Jackson with each other, never with Alta's. **Weak spots, known now:** the reports come from Teton Pass and the park more than the resort, often lower than the Bowl; people report more on some days than others; one older model. Read once. **Built in** `research/storm_ski.py` (`jwords`, `jackson`).

## 48. Past winters played chase by chase on the forecasts of the time (rules fixed Dec 26 2026, before any result was read; §47 in commits up to 8eaaf02)
**Why.** §§35, 37, 40 and 43 each tested one piece: size with the forecasts of the time, or the look with sizes already known. None picked chases on both as forecasts and counted good ski days. Aybars, Dec 26, on a decision card: "Yes, the small version": the written rules play the winters, and a 10-storm check shows whether Claude recognizes past storms. The larger job, about 200 storms rated blind by Claude, waits for a second yes.
**Gate:** which storm to spend one of about two chases on, 3 to 5 days out. **Next use:** any two storms close together this winter. Nothing changes without Aybars's yes.

**Seen before the rules were fixed**
- Everything in §§34, 35, 37, 40 and 43, on these same winters. There is no unread winter. §40, sizes known: holding out by the look +0.90 good days a winter at Alta, +0.10 at Jackson, and at Alta waiting alone did as well.
- **A leak that stays:** the cold-and-calm cutoffs (-7.5 C, 20 kt) were chosen on Alta's storms of these winters. So a lead here can be too good, and a lead that isn't there counts for more.
- `counts` and `tries` below: forecasts, how many looks had a day that couldn't be scored, and invented ski scores. **Not seen:** what any of these picks brought.

**Part 1, the replay**
- **Winters:** 21. 2004-05 to 2018-19 on the older American rerun and 2020-21 to 2025-26 on both ensembles, every third run from December 11 in all of them. No forecasts exist for 2019-20.
- **What a plan sees on a run's day:** at each place, the biggest three mornings starting 3 to 5 days off (§37's call), unless a bigger one there is called within four days behind it. First mornings December 15 to April 10.
- **Inches expected:** the call times the snow ratio its own forecast gives (§34's 8, 10 or 14, by water), through a straight line, what fell on what was called, made for the place from the other winters. The ratio leans every plan a little toward cold storms: with it 139 Alta trips are expected to bring 20"+, 35 of them cold and calm; without it 130 and 22.
- **The look:** cold and calm on two of the three days or more, §34's flag, from the control run of the same day, or of the day before where that day has none. Never a later run; §40 could use one.
- **A trip with a day that can't be scored, or with no run for its look, goes for every plan** and is counted. A plan that saw only the forecast couldn't know. Seven or so at Alta were called big enough to count. Two chases start at least five days apart.
- **The score:** §34's good ski days, of three, on the mornings the plan went for. No moving a trip once picked.

| Plan | Rule |
|---|---|
| **First good storms** | the first ones expected to bring 20"+ |
| **Holding out for cold and calm** | of those expected to bring 20"+, a trip is worth the good days that trips with its look brought there in the other winters; go when that beats what the chases left are worth on that date, §35's falling bar, made on the other winters. Size above 20" counts only between two trips on one day |
| Holding out for size | the same bar on inches expected, 12" the least |
| Nothing before Jan 14 | the first ones expected to bring 20"+ from then on |
| Cold and calm ones only | the first ones expected to bring 20"+ that have the look |
| Best of what was forecast | the best trips expected to bring 20"+, chosen knowing how they skied: a ceiling for the plans that ask for 20", not a plan |

**The reading: Alta alone, two chases, every date,** holding out for cold and calm less the first good storms, good days a winter, 99% range as §35. Alta because the look was tested only there. Above 0 throughout: **"Holding out for cold and calm got better skiing than going at the first good storms"**; below 0 throughout: **"worse"**; anything else: **"Not shown"**.

**This plan is not a rule in use.** It is §40's "holding out by the flag", with both the size and the look as forecasts. The card "Cold and calm days at Alta" moves no call.

**What each answer does.** The look is offered to Aybars as a way to choose chases, a trial marked unproven, if holding out for it leads the first good storms by 0.25 good days a winter or more at Alta, is not behind "Nothing before Jan 14" or "Holding out for size" there, and is not behind the first good storms with both places on offer. The words above go with the offer either way. Otherwise the idea of choosing chases by the look is dropped, and it stays what it is now, a note beside the inches.
The plan Aybars approved said to drop it if the rules "don't beat going at the first good storm on average". 0.25 is §40's line, and asks for a little more: under it is about one good day in four winters.

**Beside it, as description:** one and three chases; Jackson alone; both places on one yardstick (Alta scored Jackson's way: temperature in place of measured density, and the model's air, not the balloon's. That air is from the same model as the look, so this leans toward the look, and its condition above is the easy one); this winter's open dates; inches a chase, trips under 12", chases used, winters with no good day; one line a winter with the best storm it passed up. And the same plan with the looks dealt out again 1,000 times within place and month: how often luck and the calendar do as well.

**What it can see** (`tries`: made-up ski scores on the real forecasts, 200 tries a row; Alta, two chases)

| Made-up truth | Lead | Its spread | Clear of 0 | Offered |
|---|---|---|---|---|
| the look is worthless | -0.02 | 0.17 | 0% | 2% |
| only the date counts, 33% of days good before Jan 14, 53% after | +0.14 | 0.21 | 6% | 1% |
| about what §34 saw, 56 against 40% | +0.11 | 0.25 | 2% | 20% |
| stronger, 65 against 33% | +0.30 | 0.29 | 6% | 49% |

- **It rarely offers a look that is worthless, and mostly misses one that works.** "Not shown" is the likely answer whatever is true, so it would not mean the look is empty.
- The forecasts alone say why. At Alta 139 looks in 21 winters are expected to bring 20"+, 35 of them cold and calm, from about 30 storms: between one and two a winter to hold out for.

**Part 2, where our storm total starts, against the plain ensemble average.** Three mornings, the first due three days after the run, six recent winters, Alta and Jackson, a place each.
- **Ours:** the start in use from January 4 (`pipeline/fam_total.py`): at Alta the middle of the 15-day chart's two averages, or Utah's middle in a warm storm or under 5"; at Jackson Utah's middle. §41's rebuild of both.
- **Plain:** the two ensembles' average water, each times one number, what fell for an inch of it in the other two winters of its era (§35).
- **Which totals:** the two average 5"+. **Words,** on the average miss, §41's ten-day blocks, 95%: **"Ours is closer"** (smaller, range clear of 0), **"The plain average is closer"** (the reverse), **"Not settled"**.
- It is a check on record. If the plain average is closer at a place, that goes to `IMPROVE.md` as a lead with a proposal; no number moves on it. It tests only the start: what a brief adds after it (NBM, the experts, judgment) isn't on file for past winters and is graded this winter.
- §41 read our start on these winters and §46 tried it, so this isn't a fresh test of it; the plain average has not been set beside it.

**Part 3, does Claude recognize past storms?** Ten of part 1's trips expected to bring 20"+, drawn by a fixed seed at least five days apart, as numbers only (`packets`): the place, early, mid or late in the month, and by half day the control run's water, temperature and wind. No year, no date, no forecaster's words. One fresh session each, with no access to the repo or the web, says which winter it was, how sure it is, and anything it recalls of that storm, before it rates the skiing from 1 to 5.
- **Recognized:** it names the right winter while calling itself more than 50% sure, or recalls something true of that storm that the numbers don't show. **More than two of ten, and the 200 blind ratings are off.** Two or fewer, and Aybars is asked, with the usage these ten took.
- Chance alone names the right winter about once in 20, so right guesses called unsure are counted and shown but don't count as recognized. The ratings are kept and not read as evidence: ten are too few.

**Weak spots.** The picks are rules, not our briefs, which also weigh the experts, wind forecasts and closed terrain. Older calls come from five members of one model, newer ones from two whole ensembles. Every third run can miss the day a storm first stood out. One line a place corrects the calls of both groups. A good day is §34's, stricter than Aybars's own. Jackson's temperature, wind and density come from the model.
**Built in** `research/winter_replay.py`: `counts`, `tries`, `score`, `start`, `packets`; the two that read a result refuse without `--reviewed`. Tests: `pipeline/test_winter_replay.py`, invented data. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked. One PR.

## 49. Is a rarity number skewed by winters when the record was measured differently? (rules fixed Dec 26 2026, before any record was set beside its neighbors here)

**Why.** Alta's NOAA observer caught about a third less water for 21 winters, and nobody noticed until it made a test pass (§36). Aybars then asked for the spare Claude time to go to open jobs; this is the one `IMPROVE.md` names first: "the records behind the rarity tables".
**The question for Aybars:** when an update says a storm is notable, rare or very rare, or how many like it a winter brings, is that number wrong because part of the record was measured differently?

**Seen before the rules were fixed.** Which gauges have which winters (`coverage`), the published tables, and §36's result for four of these gauges' water on other neighbors (none 15% off for ten winters; Phillips Bench 11% high to 1986). Nothing else was compared.

**The records (30), all that `latest/climo.md` prints:** nine mountain gauges, each for water, cold water (days at 28 F or below) and cold new snow (settled-depth gain on those days); Alta's Collins stake for water, all new snow and light snow. Then nine thermometers, since two of the three gauge measures turn on 28 F. Then the ten resorts' own reports behind `rarity/resort_windows.md`. Alta's NOAA observer runs through the same check as a known fault: it is read first, and if it isn't found (off, low, about 1986-87 to 2006-07, give or take two winters) the check doesn't work and nothing more is read. It is a large fault, so finding it says nothing about one of 15%. Not looked at: the table's Alta "powder days", which are the same snow and water counted another way.

**The measure.** A winter's total, Nov 15 to Apr 15, for winters the climate table counts (90% of days). Beside it, the same total at the nearest eight gauges within 80 km and 2,500 ft of height that have at least 80% of its winters; four at least. Each neighbor's own usual ratio to the record is taken out; the winter's number is the middle one. The Collins stake's snow stands beside all settled-depth gain, its light snow beside cold new snow.
**The stretch.** Every run of five winters or more, with five or more left outside it, is tried; the one furthest from the rest counts. Its p is how often shuffled winters give one as far. A second is looked for once the first is levelled.

**What counts as off:** the stretch stands **15% or more** from the rest, **p under 0.01**, and **three quarters of the neighbors each show at least half of it**. Under 15%, or not agreed: "small step". No stretch: "steady" if a 15% step over a third of the record would be found 80% of the time. Else it is "can't tell", with the step that *would* matter to a rarity number (below) worked out for that record: if one that big would be found 80% of the time, "no fault that matters". With 39 looks, luck alone gives p under 0.01 about 0.4 times.
**Thermometers** are set beside MERRA-2, NASA's rebuilt weather from 1981, not beside each other: the whole network changed sensors around the same years, so neighbors would hide it. Off = 1.5 F.
**Resort reports** hold six winters, too few for a stretch: each winter's reported snow over the neighbors' settled gain on the same report mornings, against the middle of the other five. Off = 25% and three quarters of the neighbors. No p; a description. An off winter is levelled to the middle of the others (all to the newest two, if fewer than four agree) and the same two lines decide whether it matters. Water beside it, no label, since a warm winter has fewer inches to the inch.

**What counts as mattering to a rarity number.** The climate table is built again with the off winters brought to today's level, because a forecast is set beside today's gauge. It matters if storms at or above today's printed rare mark come **a quarter more or less often**, or the median winter's best moves **10%** (a tenth on the inches is worth about a quarter on how often). Only winters that are off decide; small steps get the same rebuild beside it. A winter with too few neighbors that year takes the nearest winter's correction. Beside it, no label: every slow wiggle taken out (nine-winter running middle), the most a drift could do.

**What a result can do.** Off and mattering: a proposal to Aybars to level or leave out those winters, with the old and new marks; nothing he sees changes before his yes. Off, not mattering: a line in `pipeline/RARITY.md` §1 so nobody uses those winters for something else. Steady: the `IMPROVE.md` item is closed for these records.

**Tried on shuffled winters** (`trial`, which shows nothing of where a record stands): a 15% step is found 82% to 100% of the time in the water records of 34 winters or more, 87% in the stake's water, and only 12% to 80% in cold new snow, whose records are 16 to 24 winters. That is why the second line above was added, still before reading.

**It can't see** a change every gauge made together (all neighbors are of one network), a fault only in big storms, a fault of one to four winters, slow weather drift (it can pass for a small step, since the shuffle takes winters as independent), or anything in the resorts' six winters that began before them.
**Built in** `research/record_steady.py`, tests `pipeline/test_record_steady.py`. Rules and script were reviewed on another model before `read` ran; it planted faults at both ends of invented records and they were found and levelled the right way, and its six errors (the resorts' levelling and missing "matters" line, the known fault not enforced, winters left uncorrected, a day's slip, small steps mixed with off ones) were fixed first. Private daily snow is read in place; only winter ratios and marks are printed.

## 50. Is HRRR's wind on top right on past powder mornings, for the GO-day page's cold and lift-hold words? (rules fixed Dec 26 2026, revised the same day after review, before any of these forecasts was set beside a reading)
**Why.** The page's feels-like and its "could be on hold" both take HRRR's wind (`pipeline/ski_day.py`). On Dec 22 2026 that was 20 mph on top of Winter Park at 9 am when Berthoud Pass read 3 to 8. The plan was to wait for ten GO mornings (`IMPROVE.md`); six past winters hold about a hundred. **Gate:** what the 4 am page says on the next GO morning about cold and lifts, which bears on where Aybars drives.

**Already seen, so not blind.** `research/top_wind_check.py` and `summit_test.py`: the page's factors (Copper 0.81, Winter Park 0.92, A-Basin 1.16) come from November 2026 at the same three stations, and passed on Dec 1 to 15 2026 at the first two, failed at the third. Dec 22 2026. None of those days is used here. From past winters only the stations' own coverage was counted, with how many powder mornings had a strongest gust of 35 to 45 mph, and of 45 or more, at the first two stations (21 and 39 of 76 at Berthoud Pass, 22 and 15 of 88 at Copper), no forecast beside them. HRRR has been the same version (v4) throughout.

**The record**
- **Forecast:** HRRR's run that began at 2 am Mountain (09z, 08z in summer time), the newest that reaches 3 pm when the page is built at 3:40 am. Every morning Dec 3 2020 to Mar 31 2026 in December to March, 725 runs, read and turned into the page's numbers exactly as it does: 80 m wind at the page's own cell, times its factor, whole mph; temperature brought up at 3.6 F a thousand feet and 1.72 times the wind for a gust.
- **Measured:** Winter Park by 0CO (the airport-type station at 12,480 ft above Berthoud Pass, 4.7 miles from the top of the lifts), Copper by CCU (12,030 ft, a mile from Storm King), both from Iowa State; A-Basin by CAABT, the resort's own summit (12,462 ft), from the avalanche center's station feed. An hour's wind at the first two is the mean of the readings within 30 minutes of it (speed first, then the day's), as in the earlier tests; at A-Basin it is the hourly row with that stamp. A-Basin's temperature is compared at the station's height, 12,462 ft, not the page's 13,199.
- **As on the page:** wind and temperature are each rounded to whole numbers before the wind chill (the NWS formula at 50 F or under and over 3 mph, else the air's own); the gust is the strongest rounded hour times 1.72; "mostly" is the median of the hours in hand, rounded. A-Basin's temperature is the page's own cell and ground (12,198 ft) brought to 12,462. Measured values go through the same rounding and formula. The strongest measured gust is the largest of any reading in the hours used, and a reading with no gust counts as its speed.
- **Zeros and stuck vanes:** three or more hours in a row of 0, or six or more in a row with the same mean speed and the same direction, are dropped as iced. An hour is 0 when its mean is; the rule runs on the whole hourly record, before mornings are picked. A shorter 0 is kept as calm: dropping every 0, as the earlier tests did, would hide the very mornings this asks about. The verdict is by this rule; a second run drops every hour of 0, and a verdict that changes is "Not settled".
- **Powder mornings:** report mornings with 6"+ at Winter Park, Copper or A-Basin (`research-data`, `stakes/`), December to March: 105. The page covers all three resorts, so each station is graded on all of them. A morning counts with 5 or more of the seven hours (9 am to 3 pm) in hand, and only the hours both sides have are used. How many are lost, and what HRRR said on those, is printed: ice takes stations out in storms.
- **Ranges:** 1,000 redraws of whole storm spells (powder mornings two days apart or less stay together), seed 50. 90% ranges. Each mountain gets its own verdict; nothing is pooled. Under 40 powder mornings or 25 spells at a station: "Too few".

**Questions, on powder mornings**
1. **Size.** All of the page's wind over all measured. "Runs high" if the range is wholly above 1.10, "runs low" if wholly under 0.90, "about right" if wholly inside 0.80 to 1.25, else "Not settled" (a range that meets two takes the first).
2. **Skill.** The hourly average miss against the station's usual: its mean for that month over the other winters, all mornings. "Beats the usual" at 10% less or better, and less in 90% of redraws. It decides nothing alone; a page that doesn't beat the usual is said so beside every proposal.
3. **Holds.** The page's word (none, possible, likely) beside the word the measured gusts earn by the same lines: the strongest gust 9 am to 3 pm under 35, 35 to 45, 45 and up. The bars: 45+ on 60% or more of the "likely" mornings, and on 20% or fewer of the "none" mornings. "Don't hold up" if a side with 10 mornings or more fails, naming it; "hold up" if both sides have 10 and pass; else "Too few". Printed beside: the share on "possible" and on all powder mornings (about half at Berthoud Pass and a sixth at Copper, so "none" is the hard side at one and "likely" at the other). **This grades the wind behind the word, not whether a lift stopped:** nobody keeps that record, and the lines are one Oregon resort's.
4. **Cold.** The page's "mostly" (the middle of the hours' wind chills) and its coldest hour, against the same from the measured wind and temperature. "Holds up" if "mostly" misses by 5 F or less on average, either way, and by more than 10 F on 10% of mornings or fewer. Printed, deciding nothing: the coldest hour's miss; the share of mornings the page's "mostly" was 7 F or more too cold (Dec 22's kind of miss: at 15 F, 20 mph for 5 is about 9 F); the miss with the temperature measured and the wind forecast, and the other way round, to say which of the two is at fault.
5. **Two remedies**, each learned on the other winters (all mornings) and tried on the winter left out:
   - *Factor:* all measured over all raw HRRR wind, 9 am to 3 pm, one number a station.
   - *Station now* (the backlog's idea): the page's wind plus a share of d, never under 0; d is the mean of the station's readings from 2:15 to 3:15 am (at A-Basin the row stamped 3:00) less the page's wind for 3 am from the same run. One share for 9 to 11 am and one for noon to 3, each from 0 to 1 by tenths, the one with the least average miss. A morning with no such reading keeps the page's wind. Both are rounded to whole mph.
   A remedy "helps" if it cuts the hourly average miss by 10% or more, is better in 90% of redraws and in at least four of the winters with 5+ powder mornings (three if there are only four; under four, no remedy helps), and leaves the share of "none" mornings with 45+ no higher, the share of "likely" ones no lower (a word left with under 10 mornings isn't checked) and the average miss of "mostly" no larger. If both help, *station now* is put forward only if it beats *factor* by the same 10%.

**Printed beside, as descriptions:** the same on all mornings; how often the page's strongest hour was 20 mph or more with every measured hour under 10 (Dec 22 again); the measured ratio of the strongest gust to the strongest hour (the page's 1.72); each winter alone; the resort's own powder mornings alone; and what one station can say about another place: how alike two stations' daily errors are, for 0CO, CCU, CAABT, Loveland Pass (CALVP) and the Berthoud Pass station 600 ft below 0CO (CABTP).

**What would lead to what,** mountain by mountain, holds and cold apart. Every change to the page's words or numbers waits for Aybars's yes.
- *Size about right, holds hold up and cold holds up:* the wait for ten GO mornings ends for that mountain, and the page stays as it is.
- *A remedy helps:* it is put to Aybars for that mountain's page; *station now* only where the reading can be had by 3:40 am, checked live first. The storm maps use the same factors and keep them until checked on their own hours.
- *Holds don't hold up, and no helping remedy makes them:* put to Aybars: drop the word there, or say "windy on top" without naming lifts.
- *Cold doesn't hold up, and no helping remedy makes it:* put to Aybars: the air temperature alone, with the station's present feels-like where it reports. If the temperature is what's at fault, say that instead.
- *Anything else:* reported, nothing changes, and the ten GO mornings stay in `IMPROVE.md` for that mountain only.

**What it can't say.** 0CO is on a bare knob across the valley from Winter Park's lifts and stands for them only as far as the page already assumes; CCU and CAABT are the resorts' own ground. One spot is not the whole ridge. The factors were learned at these same stations, so a good score says the page is right at the station, not at the top of Panoramic. No lift record, no trees, no wind at the bottom. Read once. **Built in** `research/top_wind_winters.py`.

## 51. The same past storms on every version of our method (rules fixed Dec 26 2026, revised the same day after review, before any version was set beside a report here; §49 in commits up to c16fd9f)
**Changed after review, before any result (Dec 26).** The review ran the trial on a case the author hadn't: neither version closer. With winters swinging, "Worse" or "Closer" then came up 1 time in 3. No version had been set beside a report, and none has been since.
- **The words:** the interval clear of 0 was enough; now five of the six winters must go the same way too.
- **The warm-storm change is out.** It stood here as `m15` and was closed unmerged (PR 284): its evidence had pooled November and December, which never had the tenth, with the months that do. `m15` has since gone live as something else, the hour an update is made (PR 282). It changes no computed total, nor does `m16`, so `m14` is the newest version here.
- **Two rows more** for warm storms at Alta, so those months are never read as one again; and every total, with no floor, gets a row of its own for each version.
- **Said more plainly:** what "No clear difference" means, what the 6"+ floor leans on, which rules were fitted on winters read here, and what the test of the live command covers.
**Why (Aybars, Dec 26):** "I want to make sure that when we make changes to our forecast method, we can go back and regrade what past storms look like on the current method." The live grades mix fourteen versions in ten days (`pipeline/SCAN-NOTES.md`, "Method version"), a few storms each.
Here one set of past storms goes through each version's *computed* number, as if that version had been in force on every date.
**Gate:** what the ask says when a change to a computed number is put to Aybars. **Next use:** the next one put forward. It changes no number by itself.

**What this can't say, whatever it shows**
- **The computed part only, never our call.** A real call moves off this number for NBM, the NWS, the experts and the flow, by Claude's judgment. That can't be rerun: in batch 2 of the blind replays (§7; `research/backtest.md`) Claude recalled the character of the scored days in 40 of 60 replays, though no daily amounts, and some replays share a storm.
- **The newest version is flattered.** The January tenth, the chart's start and the warm-storm line were all chosen on these same six winters. Closer here is not proof; worse here, on the winters a rule was picked on, is a warning.
- **Two parts were fitted on some of them and stay as live:** the range's widths (`m9`) on 2023-24 to 2025-26, which flatters the inside-the-range and odds columns, for every version alike; and Alta's bend on 2020-21 to 2023-24 among others (§24), which reaches only totals first due 3 mornings out. The words rest on the average miss, which the widths don't touch.
- **Rebuilt charts, not the pictures.** Utah's lines are §41's rebuild, and nobody kept the real ones.
- **No logged call is replaced or regraded.** `live/` and the scorecard stand as made.

**The versions.** Each is one small function of the same inputs, with its own numbers written in it, so a later change to the live rule can't move an old version. The date a rule went live is ignored (`CHART_FROM`); its months are not.

| Version | Alta | Jackson |
|---|---|---|
| **plain** | the middle of Utah's two rebuilt lines. **A stand-in for everything up to `m12`:** before `m7` no rule gave a number, and `m7` to `m12` gave this middle only when the two lines split | the same middle |
| **`m13`** | that; first morning January 1 to April 10, a tenth more where it is 5"+ | as plain |
| **`m14`** | first morning November 18 to April 10, the middle of the 15-day chart's European and American averages. In a warm storm (-7 C or warmer 400 m above the stake), with the chart under 5", or with no chart: as `m13` | as plain |

- Versions between these changed no computed storm total (`m8`, `m10`, `m11`: what is read or logged), nor did `m15` (when it is read) or `m16` (rows for what is left of a storm already falling).
- **What the test ties to the live command:** `fam_total.py` is played against the newest version here, up to the label `pipeline/SCAN.md` names, on 378 cases at the rules' edges with the chart's answer given, and on one invented forecast saved both ways, as the live 15-day chart saves it and as the past ones are kept, where the inches, the temperature and the start must agree. So a change to how the live rule adds up the chart, or to its lines, turns the test red until a version here follows. At Jackson it is played where Utah's two lines split, the only time the command gives a middle there.
- **What it can't tie:** the past forecasts themselves. They come from another archive, with the temperature worked out from what that holds (§41), and mornings start an hour earlier than the command's at Alta and six hours later at Jackson.
- **Jackson has one number in all of them.** It is printed once, with no comparison.
- **The storm's temperature,** where `m14` needs it, is read back from the chart's own snow ratio by the live command's own function (`warmth`), a morning at a time where the live one has 6-hour steps. The model's own temperature is not used for the rule: live, half as many storms counted as warm in §46's reading (which undid the flat 10% in the first hours too), and this regrades what runs.
- **The chart's water factors and its 10% leave out the winter being read,** as §41 has them. The live factors were made on three of these winters, so using them would flatter `m14` more. Alta's bend and level are as live.
- **The range** is one rule for all (`m9`'s, `band_score.py --range`) around each version's own number, and the odds are the brief's from that range. Before `m9` there was no computed range, so plain's stands for `m9` to `m12`. Under 6" the rule gives none; §46's way is used, the shares for 6", so every version has a range on every row. The rule starts at 4 mornings out: rows first due 3 out have no range and no odds here, and the table gives both counts.

**The storms.** Data and code of §41 (`research-data` `our-start/`): every member of the 00z European and American ensembles, six winters, 2020-21 to 2025-26, runs from November 14 to April 2.
- **Totals** of 2 or 3 report mornings, first due 3 to 8 mornings after the run (three-morning ones to 7: the data end at morning 9), the live rule's own windows. A total with a missing report goes, for every version.
- **Which totals: the average of the two raw forecasts, Utah's middle and the chart's middle, is 6"+.** That is the size a brief puts a range on, and it's one fixed set for every version, now and later.
  - *Not "any version or the report at 6"+".* The report's side would bring in the storms every version missed and leave out the small ones all got right, so all would look too low. "Any version" picks a storm just when one version is at its highest, which counts against the wetter one, and adding a version would change the rows of the old ones.
  - *What this leaves out:* a storm neither forecast saw.
  - *At Alta it leans on the chart.* Over all 9,119 totals the chart's middle averages 1.30 times Utah's and spreads wider, and 4,264 have the chart at 6"+ against 3,593 for Utah. So the average picks more on the chart's highs, and a forecast picked for being high tends to be too high: that tilts against `m14`.
  - So each version's miss, and the difference, are printed over **every total, with no floor,** beside these, deciding nothing. If the two disagree about `m14`, both are said.
- **Independent storms,** beside the number of totals: the most that can be picked with first mornings at least five days apart. And the ten-day blocks of issue dates the intervals redraw (§41).
- What fell: the Collins stake and Rendezvous Bowl on their own clocks, §41.

**What is printed,** a place and a version at a time: average miss; forecast over what fell; reports inside the range and over its top; 12"+ odds said and came. Then the same for:
- **warm storms and the rest,** by the *model's* own temperature, -7 C, so the groups are the same for every version, and storms the live reading fails to call warm are seen;
- **warm storms at Alta in two halves:** first morning January 1 to April 10, and November and December. The tenth applies only in the first;
- **big ones called:** the same average of the two at 12"+.

**Each version against the one before,** and the newest against plain, since small steps can add up. The newer one's average miss less the older one's, in inches, on all the totals; 95% interval from ten-day blocks of issue dates redrawn within each winter, 10,000 times, seed 20261227. Above 0 is worse. A total where the two give the same number counts as 0, so a rule that touches few storms is judged by those, and their number is printed.

| Words | When | What follows |
|---|---|---|
| **Worse on past storms** | the whole interval is above 0, **and** the newer one was further off in at least five of the six winters | it doesn't go live without Aybars being told so in the ask; if it is live already, he is told |
| **Closer on past storms** | the whole interval is below 0, **and** the newer one was closer in at least five of the six winters | said in the ask, with "not proof: the rule was chosen on these winters" |
| **No clear difference** | anything else, the usual answer | said in the ask, with "that doesn't clear it": a change as big as the tenth gets this 4 times in 5 |

A winter the newer version never changed counts for neither side, so a rule that touches fewer than five winters can't get a word.
**Why the winters are counted too:** the interval redraws blocks inside winters, so it asks what these winters would say again, not what another would. One or two odd winters can put it clear of 0; they can't make five.

The words go with all the totals only. The groups get their difference and interval and no words. Beside each: in how many of the winters it changed the newer one was closer, six at most, and how many storms it changed. No version is taken out, put in or tuned on this table.

**How many, and what it can see** (forecasts only; no report opened)

| At 6"+ | Totals / storms / blocks | Warm | Of those, Jan 1 to Apr 10 | Nov and Dec | The rest | 12"+ called |
|---|---|---|---|---|---|---|
| Alta | 3,965 / 131 / 79 | 555 / 41 | 346 / 26 | 209 / 16 | 3,410 / 122 | 1,947 / 98 |
| Jackson | 3,339 / 128 / 79 | 230 / 23 | not split | not split | 3,109 / 125 | 791 / 64 |

Less the reports' gaps. Totals with a range: 3,248 and 2,730. The live reading calls 307 of Alta's 555 warm totals warm, and 17 of the rest.

`trial`: invented reports at Alta, storm scatter 0.6 on the log scale, 2,000 tries a cell, whole winters swinging by 0 or by 0.2 besides. **Neither closer** is a true tie: reports around a number between the two, placed so that neither has the smaller miss on average. How often it said Worse / Closer; the rest is "No clear difference":

| | Totals / storms given another number | Winters swing | Older one right | Newer one right | **Neither closer** | Neither closer, by the first rule (interval alone) |
|---|---|---|---|---|---|---|
| `m13` against plain (the tenth) | 2,927 / 92 | 0 | 14% / 1% | 1% / 14% | **3% / 4%** | 5% / 5% |
| | | 0.2 | 16% / 3% | 4% / 16% | **7% / 9%** | 15% / 17% |
| `m14` against `m13` | 3,637 / 126 | 0 | 55% / 0% | 0% / 50% | **4% / 5%** | 5% / 7% |
| | | 0.2 | 34% / 1% | 1% / 33% | **7% / 9%** | 15% / 19% |
| `m14` against plain | 3,794 / 128 | 0 | 73% / 0% | 0% / 66% | **3% / 5%** | 5% / 6% |
| | | 0.2 | 45% / 0% | 0% / 42% | **7% / 10%** | 15% / 19% |

- **A word with nothing behind it:** about 1 time in 12 if winters don't swing, 1 in 6 if they swing by 0.2, 1 in 5 at 0.3 (a side run). How much real winters swing isn't known, so take 1 in 6.
- **A real change the size of the tenth is caught about 1 time in 7.** With winters swinging, a word on so small a step comes up nearly as often when there is nothing to find (16%) as when there is (19%): it is a lean, not a finding.
- **A step as big as the chart's start is caught 1 time in 3 to 1 in 2.**
- **So "No clear difference" is the usual answer for a small change, whichever is right, and a common one for a big change. It clears no rule.**
- **Other guards tried on the same invented reports,** before any result. Redrawing whole winters: as many empty words when winters swing, twice as many when they don't. A t interval on the six winters' averages: 1 empty word in 20 whatever the swing, but it catches less than half as much with winters swinging, and widened to the same rate of empty words it catches no more. All six winters: 2 to 4% empty words, and the tenth caught 2 to 5% of the time. Five of six is kept because none did better for the same rate and the count is in the table to be checked by eye.

**This winter's storms are locked.** `regrade.py` refuses any forecast, morning or report from November 1 2026 on, until the dated reads are done on Apr 30 2027 (§§27 and 46, and the Jackson chart). Unlocking is a deliberate later edit with its own line in `DECISIONS.md`. Utah's levels, measured on this fall's charts (§41, forecasts only), are written in as numbers, so nothing of this winter is opened at all.

**Not covered yet**
- **Colorado.** The saved members hold Alta and Jackson only. It would take another pull at the five Colorado points and Utah's levels there; the resort reports are private, so the run would be local.
- **The next morning's number (`m12`, NBM, HRRR and the Utah RRFS chart averaged),** looked at without scoring:
  - *NBM and HRRR are there:* hourly NBM snow from its 12z run for four winters, 2022-23 on, and HRRR snow for six, both at `m12`'s five resorts (`research-data` `blend/asnow1h/`, `hrrr/`).
  - *The third isn't:* past RRFS exists only for Jan 8 to Feb 8 2024 and this fall (`rrfs_det/`, `rrfs_snow/`), as water times one fixed ratio a hill, not Utah's chart, and §20 has read it. The rule never averages two, so four winters of NBM and HRRR can't stand in for it.
  - *What it would take:* a run over §20's 2024 month as a description (too few storms to say more), or, better, this winter's own `three-way` and `nbm-alone` rows, graded after the lock.

**Built in** `research/regrade.py`: `counts` and `trial` (no report opened), `run`, which refuses without `--reviewed`. A later version is one function and one line in `VERSIONS`. Tests: `pipeline/test_regrade.py`, invented data.
**Order of work:** (1) these rules, committed alone; (2) code and tests; (3) both reviewed on a different model, then revised (above) and looked at again; (4) one run, `our-start/regrade.md` on `research-data`; (5) the reading in `research/backtest.md`. All five done Dec 26 2026 (outcome: "Order", line 45). After that a new version is added and the table rerun with its proposal.
**Added Dec 28 2026 (section 75):** a draft version for warm storms at Alta, `own` (a draft has a word for a name until it goes live), and the column "Reports above it (half is right)". `trial` now runs 1,000 tries a cell on four cores, about 15 seconds.

## 52. How much of a falling storm is still to come? (rules fixed Dec 26 2026, revised the same day after review, before any of these numbers was set beside a report)
**Done Dec 26: the newest run is closer; the range works** (scored once; `research/backtest.md`, "What is left of a falling storm"). The rules below are as they stood before the score.
**Why.** Our storm total is fixed once the storm begins, and the app shows as "left" that total less what is reported. On Dec 26 Jackson had reported 14" against our 10", so nothing was left, while the newest runs had 1 to 3" more for the last morning. **The question:** once a storm is falling, is what is left better read off the newest run, or off our call less the reports?
**Gate:** the number each update starts from for the mornings left, and its range (`pipeline/rest_of_storm.py`, built beside this test), shown on the storm's card in the app. The call made before the storm stays the graded one either way.

**Seen before the rules were fixed.** That Jackson storm, less its last report. §29 read these same winters, forecasts and reports for how NBM shares a storm over its days, never for amounts or for a storm under way. No number here had been set beside a report.

**The storms.** Data, five mountains, reports and clock as in §29: NBM's 06z snowfall, six winters, version 4.
- **The call** is NBM's own total the day before the first report: 2 or more mornings of 1"+ in a row starting with the next one, 3"+ together. The run before must have had that day under an inch, so the storm was not already falling. We have no record of what we would have called in those winters.
- **A case** is each report morning of that storm with mornings left after it. Known then: what is reported so far, and that morning's 06z run, which starts before the mornings left do.
- Only the call's own mornings are graded, all of them reported. A storm that grew past them is not credited to anyone.
- **One vote a storm,** as in §29: overlapping storms at any of the mountains are one, voting with the plain average of its cases.

**Five ways to say what is left,** none of them fitted:
1. **Call less reports:** the call less what is reported, never under nothing. What the app does now.
2. **Fresh:** the newest run's own amount for the mornings left.
3. **Half and half:** the plain average of the two.
4. **Leaned:** fresh, times the root of (reported + 2") over (called so far + 2"), held between two thirds and one and a half. It asks whether a storm running over its call goes on doing so.
5. **The call's own mornings:** what the call itself had on the mornings left, whatever fell before. It tells a newer run apart from merely not subtracting: a call less the reports carries every inch missed so far onto the rest, so fresh could beat it knowing nothing new.

**The reading: the average miss in inches, a vote a storm.** Storms redrawn 10,000 times, seed 20261226. **Closer** if the whole 95% range is on that side and at most one winter that counts (10+ cases, 3+ storms) goes the other way; **Farther** the same the other way round; **Too thin** under 20 storms or 4 such winters; else **Not settled.**
- **Fresh against call less reports** is the one main question.

| Fresh is | The rest starts from |
|---|---|
| **Closer** | Fresh. Then half and half, leaned, and the call's own mornings are each tried against it, with 0.83% beyond each end since there are three; one that reads Closer takes its place (more than one: the largest gain) |
| **Farther** | Call less reports. The app's number stands, and only its wording is up for change |
| **Not settled**, or **Too thin** | Half and half, said to be a middle and not a finding |

**The range.** Low and high are the start, in whole inches, less and plus a width times the root of (start + 1). Each width is the smallest, in steps of 0.1, that leaves a tenth or less of what fell outside on its side. **It works** if widths made without each winter and tried on it leave 5 to 15% over the top and 15% or less under the bottom (whole inches and a floor at zero make a bottom easy to hold). If not, or if a width would pass 4, the range is set by judgment, as now.

**What Aybars is told.** The start by the table, as a change for his yes, with Jackson's Dec 25 to 27 before and after. "Closer" says the number of storms and inches, not that a storm's end can be known. **Whether the newest run knows more** is said only from fresh against the call's own mornings (the third try, turned round: how far fresh is ahead); otherwise the gain may be only from no longer subtracting.
A change would apply to every resort we call; Winter Park, Snowmass and Targhee are untested, and the page says so. "Fresh" there means the newest NBM, and for tomorrow's report at the five resorts of "Tomorrow morning's number", its three-model average.
**Beside, deciding nothing:** each way's lean; storms whose call is reached (1" or less of it left) and the rest; storms running half again over their call or a third under (an inch added to both); one morning left and more; each mountain; from 2022-23 on; the range in three sizes, by mornings left and by mountain. This winter's own calls, where NBM version 5, our real numbers and the stakes we score can be seen, are listed by hand after the run (a handful of storms, no part of `score`).

**The counts (Dec 26, forecasts and which mornings were reported; no amount read).** 1,053 cases in 133 storms; 930 in 119 with every report, 18 to 22 storms a winter. One morning is left in 441 cases (119 storms), two or more in 489. The middle amount left is 6.9" by the newest run and 5.9" by the call's own days; the two are 3" or more apart in 35%.

**What it can see** (`trial`: invented reports on the real forecasts, 200 tries a row, luck shared through a storm). Times in 100 each way was put forward:
| What the rest of the storm really follows | Fresh | Half and half | Leaned | Call's own mornings | Call less reports |
|---|---|---|---|---|---|
| the newest run | 100 | 0 | 0 | 0 | 0 |
| the newest run, and early luck lasts | 4 | 0 | 96 | 0 | 0 |
| the average of fresh and call less reports | 0 | 96 | 0 | 0 | 4 |
| the call: what fell early comes off the rest | 0 | 0 | 0 | 0 | 100 |
| the call's own mornings, whatever fell early | 0 | 79 | 0 | 21 | 0 |

In the last row the newest run knows less than the old one, and the rules still mostly stop at the middle.

**Weak spots.** The call is NBM's, not ours, so an edge for fresh is a newer NBM against an older one; ours also weighs the NWS, ensembles and experts, before and during. NBM is version 5 now. At 10 am our updates have a newer run than the 06z graded here, and for the next morning at five resorts an average of three models. Jackson and Steamboat are graded on the headline stake, not the Bowl or the summit. Long stormy spells chain into one vote. Storms are picked by the call's own amounts, so on them the call runs a little high against a run that didn't pick them, which helps fresh a little.
**Rejected.** Fitting a lean or a mix to these winters; grading the whole storm's total (reported plus left has the same miss); other storm sizes or cut-offs after a look.

**Built in** `research/storm_left.py`: `counts`, `trial` (no amount opened), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_storm_left.py`. **Order of work:** rules and code reviewed on a different model, one run, the reading in `research/backtest.md` checked by the reviewer.

## 53. Is HRRR's wind on top right for the storm maps, on past storms? (rules fixed Dec 26 2026, revised the same day after review, before any of these forecasts was set beside a reading)
**Why.** The storm maps color each slope by the wind that comes with the snow, and say how windy the storm is and how the wind on top will be while lifts run (`storm-maps`, `make/RULE-6.md` and `RULE-7.md`; numbers from `pipeline/app_wind.py`). Their speed factors and trust words rest on November and half of December 2026. The plan was to wait for Jan 25 (`TODO.md`); six past winters hold the six Colorado mountains now. **Gate:** which side of a mountain the maps send Aybars to first after a storm, and how sure they sound.

**Already seen, so not blind.** §50 read 9 am to 3 pm speeds at Berthoud Pass, Copper and A-Basin in these same six winters: about right, 0.72 and 0.97 as daytime factors. No direction, no night hour and no other mountain was read there. `summit_test.py` and `high_cell.py` read Nov 1 to Dec 15 2026 at all of them; no day of that is used here. For these rules only the forecasts and the stations' own coverage were counted.

**The record**
- **Forecast:** HRRR's 00z run (5 pm standard time), Dec 4 2020 to Mar 31 2026, December to March, hours 1 to 23, one of the four runs a day the maps use: 80 m wind, its direction and HRRR's own hourly snow, at the cells the page uses, times the page's factor, whole mph (`research/hrrr_storm_pull.py`). It has no hour at 5 pm, the first after the lifts close. Utah's copy lacks the snow total at hour 1, so hours 1 and 2 each get half of hour 2's.
- **Measured:** Winter Park 0CO, Copper CCU (Iowa State); A-Basin CAABT, its own summit; Steamboat STORM (Storm Peak Laboratory); Snowmass CAALP; Highlands CAHPK (the avalanche center's feed). Hours, ice and zeros by §50's code: within 30 minutes of the hour, three or more 0s or six or more alike dropped as iced; a second run drops every 0, and a verdict that changes is "Not settled". Direction is the speed-weighted mean.
- **Storm hours:** a day counts when HRRR's own snow at that mountain from the run's start to 4 pm is 1" or more, the page's own line for a storm. Its storm hours are those with 0.02" or more, as on the page. A day needs 5 storm hours with a reading, and half of its storm hours. **Lift hours:** 10 am to 4 pm stamps (the hours that start 9 to 3) on every day, snow or not, 5 or more in hand.
- **Ranges:** §50's: 1,000 redraws of whole spells (storm days two days apart or less together; weeks for lift hours), seed 50, 90%. Each mountain alone. Under 40 storm days or 25 spells: "Too few".

**Questions, on storm hours, each mountain apart**
1. **Size.** §50's bands: all of the page's wind over all measured.
2. **Skill.** §50's: hourly miss 10% under the station's usual (its mean for that month over the other winters, over all days' storm hours), and less in 90% of redraws.
3. **The day's word.** The page's: the wind averaged with HRRR's snow as weights, under 12 light, 12 to 25 windy, 25 and up strong, and windy at least when half the snow or more comes at 12 mph or more; the measured wind with the same weights earns the true word the same way. Printed: the table, the share right, and the share two steps off. Beside it, the share of the storm's snow the page puts on the right side of 12 mph, which decides whether that hour colors a slope at all.
4. **Direction.** Of storm hours measured at 10 mph or more with a direction, the share where HRRR is within 45 degrees. "Holds" at 80% or more with the low end of its range at 75% or more; "fails" if the high end is under 80%; else "Not settled". Under 100 such hours: "Too few". Beside it, for each day, the page's storm direction (hours it has at 12 mph or more, all hours if there are none, weighted by snow times wind) against the measured one, and the share within 45 and the share 90 or more off, which would color the wrong side.
5. **Remedies for speed,** learned on the other winters and tried on the winter left out; the factor is all measured over all raw:
   - *storm:* one factor a mountain, learned on storm hours.
   - *two:* one learned on lift hours (every day) and used from 10 am to 4 pm, one learned on storm hours outside them and used there.
   A remedy "helps" if on storm hours it cuts the hourly miss by 10% or more, is better in 90% of redraws and in at least four of the winters with 5+ storm days (three if there are only four, none under four), gets the day's word right on no fewer days, and on lift hours misses no more than the page does. If both help, *two* is put forward only if it misses 5% less than *storm*.
6. **Where it is read.** Steamboat, Snowmass and Highlands are read on the highest model ground within 6 miles, a choice made on 45 days. The station's own cell, with a *storm* factor learned on the other winters, against the high cell as question 5 leaves it. "The own cell is better" if it misses by 5% less, and less in 90% of redraws, with the side right in no fewer of the hours; or if its side is right in 5 points more of the hours, and more in 90% of redraws, with a miss no higher. Either way it must get no fewer days' words right and miss no more on lift hours. Else the choice "stands".
7. **Steamboat's southwest wind.** The Jan 25 question, its rule as written there: when HRRR has 203 to 247 degrees at the high cell, turning it 60 degrees toward south against leaving it, on storm hours measured at 10 mph or more. "Turn it" if at least 40 such hours, the turned one is within 45 degrees in 10 points more of them, and more in 90% of redraws. Else leave it.

**Printed beside, deciding nothing:** size, miss and direction for lift hours and the rest apart; size and the word of the mean on every day's lift hours; hours measured at 25 mph and up that the page has there; each winter; how the hours lost to ice differ in HRRR's wind.

**What would lead to what,** mountain by mountain. Every change waits for Aybars's yes, with a before and after of a past storm.
- *A remedy helps:* its factor is put forward for the maps, learned on all six winters. The GO-day page keeps its own.
- *The own cell is better:* put forward for that mountain with its own factor, in place of any remedy at the high cell.
- *Turn it:* put forward at Steamboat.
- *Trust words,* on the wind as it would then stand, in this order. Side: too few hours, left alone; under 65%, "rough"; "holds", "good"; "fails", "fair"; "Not settled", left alone. Speed: doesn't beat the usual, "rough"; size not settled, left alone; about right, "good"; else "fair". A word that differs from today's is put forward.
- *A verdict that changes with every 0 dropped* puts nothing forward.
- *Jan 25:* a mountain leaves that day's check of factors, reading cell and direction only where its size and direction are both settled, the same with every 0 dropped. HRRR averaged with NBM, how early or late turns come, and Utah's strong hours are not asked here and stay.
Alta, Snowbird and Jackson keep Jan 25: their stations' past winters are only in NOAA's archive, one 33 MB file an hour for the whole country. (Asked after all, the same day: §55.)

**Added after the first reading, before the days it uses were looked at: southwest wind on fresh months.** The reading passed the 60-degree turn at Steamboat, but a look afterwards found 30 or 45 degrees right more often there, and Copper's station standing about 45 degrees south of HRRR's southwest wind too. Both came from looking, so they are tried once on days not read: November 2021 to 2025 and April 2021 to 2026, storm hours as above, HRRR at 203 to 247 degrees, 10 mph or more measured.
- *Steamboat:* turned 45 degrees against turned 60. 45 is put forward in place of 60 if it is right in at least as many hours; if fewer than 30 such hours, 60 stays. If neither is right more often than no turn, nothing is turned.
- *Copper:* turned 45 against left alone, by question 7's bars (40 hours, 10 points, 90% of redraws). Else it is left, and the lead goes to `IMPROVE.md`.

**What it can't say.** One spot on top, not the slopes below: where the snow goes is the terrain rule's claim, untested here. HRRR picks the storm hours, so a storm it missed is not in here, and hours lost to ice are likely the windiest and wettest. Six mountains with seven questions make some passes by luck; the redraw bars are the guard, and none of it is a proof for one storm. Read once. **Built in** `research/storm_map_wind.py`.

## 54. Do the app's words for a ski day match how past days skied, once new snow counts? (rules fixed Dec 26 2026, revised the same day after review, before any word was set beside a rating)

**Why.** Aybars, Dec 26, on Jackson's 12" that morning reading "OK, patchy light": "Calling that only okay because of patchy light is crazy ... I think storm skiing is still really fun ... if you have a shit ton of new snow, like, okay, well, stick to more sheltered areas ... I think when you have a lot of POW, the way you weight wind, cloud cover, you know, the flat light, even temperatures, etc., makes a difference." With 2 or 3 inches he is "less willing to tolerate flat light and whatnot". The word was built on weather alone (`pipeline/app_days.py`, Dec 22). **Gate:** the word on each day in the app and the "Days" lines of the updates. It is no chase call, and moves no snow amount, GO or WATCH.

**The rule** is `pipeline/app_days.py`'s header. In short: under 6" of new snow the old rule stands word for word ("nice" becomes "good"). From 6", or 10" in two mornings, the day starts at "great" and each of four troubles takes a step off: flat light, gusts of 35+, feels 0 F or colder, heavy snow. Gusts of 45+ or -18 F take two and leave "ok" at best. 10"+ that isn't heavy gives one step back and is never under "ok", but "great" needs a day with no trouble. Rain is "rough". No powder day gets a worse word than its weather alone would.

**Where each line comes from.** 6": his bar for a drive (`playbook/chase-rules.md`). 10" in two mornings, 11:1 and -7.5 C for heavy snow: §34's day measure, tested against avalanche forecasters' words. -3 C: §34 again, but at 11 am, not 5 pm, because he skis about 9 to 1. 45 mph: Winter Park says it usually shuts lifts at gusts of 40 to 45 (CBS Colorado). 35 mph, 0 F, -18 F: the old rule's. 10" for deep, one step each, and one step back: judgment, from his words above; nothing was fitted.

**Where we already differ from him, on days he skied.** Deep is not enough: Feb 2 2025 at Jackson was deep, heavy and windy, a 2. And no new snow can beat some: Winter Park in the sun on Dec 25 2026 was his 4, Copper with 7" and bitter cold on Dec 22 his 3. So heavy snow counts against a day, and "good" is one word for a sunny groomer day and a storm day in the trees; the reasons beside it say which.

**Seen before the rule was fixed, so not blind.** The ratings in `cases/INDEX.md`, his own days, and §34's and §47's results. Not seen: any day's word under this rule, or its forecast wind, cold, cloud or light.

**The two readings** (`research/day_words.py`; each day built from NBM's and HRRR's runs of the night before, since the NWS grid is not archived):
1. **Days with an account:** every rated phase in `cases/` since Nov 2020 plus his own days, each given its ski day by a reader (Sonnet 5.6) who had not seen the rule: `research/day_words_days.csv`. Days shut by the resort or the road are left out.
2. **Fresh days at Alta and Jackson since Nov 2020,** by the blind ratings of the avalanche centers' words (§34, §47). These speak of the snow only, not light, lifts or cold fingers.

**Measure:** of two days with different ratings, how often the better one has the better word, the same word counting half. 90% ranges redraw whole storms (1) or place-months (2). Beside it: the old rule, inches alone, the average rating under each word, and every day with an account, one a line.

| Outcome | What it needs | What follows |
|---|---|---|
| **Goes to Aybars as better than the old rule** | In 1: at least 60%, its range over 50%, and more than the old rule by a margin whose range is over 0. In 2: over 50%. And of the days called "great", at most 1 in 5 rated 2 or less, 1 and 2 together | A card, with a before and after |
| **Goes to him as a matter of taste** | All of the above but one: the margin over the old rule in 1 is 0 or more with a range that holds 0 | The same card, saying the record can't tell the two apart |
| **Goes back** | Anything else | One revision, called "after the look", and he is told what failed |

If inches alone beat the new rule in 1 by a margin whose range is clear of 0, it goes back too: then the troubles hurt more than they help. **Cliffs he is told of:** 5" and 6" can be two words apart, and 9" and 10" one.

**Weak spots, known now.** Most of 1's ratings were written by Claude from what others said, and they fold in base depth, crowds and closures, which the rule can't see. Accounts are of storms, so quiet days are few. 1 is small. Reading 2 is not independent: §34 and §47 tested the lines for heavy snow on the same words. Beating the old rule is a low bar in snowstorms, since it never saw snow. NBM's gust stands in for the NWS grid's. The rule can't see a layer that is upside down, snow the wind has moved, or thin cover: "great" on a thin base is too kind. In Colorado the 700 mb temperature lies near the model's ground. The words for what to ski are not tested at all: Aybars's own (S.T.H., Wildcat, the Alta Chutes), the rest from guides and trip reports: [Copper](https://www.exploringtherockies.com/copper-mountain-guide/top-5-tree-runs/), [Steamboat](https://ski.com/blog/how-to-ski-or-ride-steamboats-glades), [Highlands](https://snowbrains.com/aspen-highlands-co-weekend-report-highland-bowl-and-temerity), [Jackson in wind](https://www.firsttracksonline.com/boards/threads/jackson-hole-wy-01-28-08.6317), [Gad 2](https://firsttracksonline.com/boards/threads/snowbird-ut-3-12-06.1888). The lift line: [CBS Colorado](https://www.cbsnews.com/colorado/news/winter-park-strong-winds-knock-down-trees-chainsaws/).

## 55. Is HRRR's wind on top right for the storm maps at Alta, Snowbird and Jackson, on past storms? (rules fixed Dec 26 2026, revised the same day after review, before any of these forecasts was set beside a reading)
**Why.** §53 mended the maps' wind in Colorado and left these three for Jan 25, for want of past readings. Aybars asked whether they must wait (Dec 26). They needn't: NOAA's archive holds Mt Baldy (AMB), Hidden Peak (HDP) and the top of the tram (JHS) through all six winters. **Gate:** which side of these mountains the maps send Aybars to first after a storm. They are where his trips go.

**Already seen, so not blind.** Nov 1 to Dec 22 2026 at all three (`summit_test.py`, `high_cell.py`, `utah_wind_product.py`, `top_wind_check.py`); no day of that is used here. From past winters only which stations the archive's files hold was looked at. §53's results are known, so its shape (southwest wind turned, one factor a mountain) could be hoped for here.

**The record, where it differs from §53**
- **Every second hour.** The archive is one 30 MB file an hour for the whole country, so only even UTC hours are read: those with 0.02" or more of HRRR's snow on a storm day at any of the three, and the lift hours of those days. An hour's wind is the mean of its readings from the hour to 30 minutes after; Mt Baldy posts one. A reading NOAA failed (flag X on speed) is dropped.
- **Ice:** two or more 0s running in the hours read, or three or more alike in whole mph and degrees, are dropped, one missing even hour between them or not; a second run drops every 0.
- **A storm day** needs 3 storm hours with a reading and half of the even ones. Lift hours, dry ones too, are those of storm days only, 2 or more in hand; so *two* learns its daytime factor there, and nothing here speaks for lift hours on dry days. 40 storm days and 25 spells, else "Too few".
- **Page as it stands:** Alta is HRRR at Mt Baldy's cell times 0.92, the stand-in for days without Utah's file; Snowbird the high cell times 1.06; Jackson the tram's own cell times 0.91. Direction is HRRR's at all three.

**Questions**
1. to 5. §53's, word for word: size, skill, the day's word, direction, the two remedies.
6. **Where it is read:** §53's question 6, at Snowbird only (Hidden Peak's own cell against the high one).
7. **Utah's own forecast at Alta.** The page takes Alta's speed from the University of Utah when it can. Its 00z files are kept from January 2026, and Alta had only 16 storm days by HRRR to March 31, too few alone. So: the even lift hours of every day from Jan 1 to Mar 31 2026, snow or not, with those storm days' storm hours; days with 3 such hours. Utah's wind as posted, against HRRR times the *storm* factor learned on the five other winters. At 40 days and 10 calendar weeks or more, redrawn by whole weeks: "Utah stands" unless HRRR misses by 10% less, and less in 90% of redraws; then dropping Utah's file is put forward, with the factor question 5 leaves standing. Its size and skill by §53's bands, the usual being the station's mean over the other weeks of the same record. The storm hours apart and the hours at 25 mph or more are printed. It was trained by its makers on this station's readings, perhaps these months too; a good score is worth that much less.
8. **A side that is wrong.** For each of HRRR's eight sides (45 degrees wide) with 60 storm hours or more measured at 10 mph or more, at the cell question 6 leaves standing: if HRRR is right in under 60% of them, how far the station stands from it (median, station minus HRRR, to the nearest 15 degrees, clockwise plus) is a lead. Each lead is tried alone and once, on November 2021 to 2025 and April 2021 to 2026, days not read here: storm days and hours as above, HRRR on that side, the lead added to its direction against leaving it, by §53's bars for a turn (40 hours, right in 10 points more of them, more in 90% of redraws of spells). Only hours with 0.02" or more of snow are tried and only those would be turned, as at Copper and Steamboat. No lead, or one that fails: no turn, and no second try at another angle.

**What would lead to what:** as §53, every change for Aybars's yes. At Alta a factor changes only the stand-in, which is "rough" today; with Utah's file it is "fair", and question 7 decides that word by §53's order. *Two* would be put forward for the maps only, which read lift hours on dry days too: if it passes, that is said on the card. A mountain whose size and direction are settled, the same with every 0 dropped, leaves Jan 25. What stays that day: Utah's forecast at Mt Baldy unless question 7 settles its size, Utah's forecast at Snowbird, HRRR averaged with NBM, and how early or late turns come.

**What it can't say.** What §53 can't. Also: every second hour can miss a short burst, and in winter time the even hours are 11, 1 and 3 o'clock while lifts run. Mt Baldy posts once an hour, on the hour, Hidden Peak did until about 2022, and the tram four times, so Jackson's readings are smoother and its misses look smaller than Alta's: mountains are not to be ranked by miss; Alta and Snowbird stand 3 miles apart and share their storms, so they are not two proofs. Read once. **Built in** `research/storm_map_west.py`.

## 56. How close is our own snow, read from the model's own files, to Utah's charts? (rules fixed Dec 26 2026, before any of these totals was set beside a chart)
**Why (Aybars, Dec 26: the written updates should start when the new run is in).** ECMWF's whole 12z ensemble is on its open-data mirror by about 1:15 pm Mountain; Utah's charts of it, which our Alta and Jackson numbers start from, come about 4:16 pm and on some afternoons never. **Gate:** whether an update near 1:15 pm could print an amount of its own (`pipeline/direct_ens.py`) where `fam_total.py` prints Utah's.

**What it is not.** A comparison of two calculations on the same runs. It says nothing on which is closer to the ground, opens no report, stake, gauge or score, and changes no number.

**Seen before the rules were fixed.** §41's level: Utah's lines are 1.80 and 1.74 (Alta) and 1.29 and 1.49 (Jackson) times raw water times the ratio, European and American, on the fall's 00z charts, so *raw* will read well under Utah by about those numbers, and the average gap says little that is new. From the same section, the chart's raised snow against Utah's: about 1.2 at Alta, and at Jackson 0.92 before the Bowl's step of 1.226. A few steps of the 12z 12/25 chart. **Not seen:** any storm total, by size, day or storm; what is left once the level is taken out; how that compares with an older chart.

**Our two amounts,** the average of a family's members. *Raw:* its water times Utah's published ratio. *Raised:* what the 15-day chart shows (`app_radar.py`: water set to a gauge, at Jackson to Rendezvous Bowl; Alta's bend and trim). Raised is different from Utah's on purpose.

**Two samples, never pooled.** Both hold copies of the same model runs, not files read by `direct_ens.py`; that its members match Open-Meteo's is Part 1's check.
- **Live:** runs with both `snow15/` (Open-Meteo's members) and `utah/<name>-fam/` on `runs-2026-27`. *Raw* is worked back from the average member's snow and water (`fam_total.warmth`), so it is good to about a tenth. Mornings 1 to 7.
- **Fall:** §41's rebuild on `research-data` (`our-start/2026-*`, 00z from Nov 17, dynamical.org), its columns `utah` (raw, at the four cells around the point) and `chart` times today's water factors (raised). It starts at morning 2: mornings 2 to 7. At Alta its day runs 4 am to 4 am MST, an hour before the chart's.

**Totals.** Morning *m* is the 24 h to 12Z, *m* days after the run's date (a 12z run's morning 1 is its first 24 h). *24 h:* each morning. *72 h:* three mornings in a row. *Storm:* mornings in a row where the middle of Utah's two families is 1" or more; one still going at morning 7 is cut there. Used when Utah's own total is at least 1", 3" and 3".
Utah's amounts come through `fam_total.read_run`, checks and covered lines included; a total it gives only as a range wider than 1" is dropped and counted, a narrower one is its middle.

**Printed,** by sample, place, family and length: totals, runs, **separate storms** (calendar mornings in a row where the middle of Utah's families, averaged over the runs that hold them, is 1" or more); our average less Utah's in inches and as a share; the typical difference (the middle one, either sign). For *raw* also the typical difference once it is multiplied by one number a place and family, made on the other storms. Then the same for days 1 to 3 and 4 to 7.

**The yardstick.** At 1:15 pm the other choice is Utah's chart from the 00z run. So: Utah's chart 12 h older against Utah's chart, the same mornings and totals (the fall's 00z runs with the 12z before them saved).

**One reading** for each place and family, from the fall's 72 h and storm totals, first that fits:

| Words | When |
|---|---|
| **Too few** | under 10 runs or 5 separate storms |
| **Can stand in for Utah's chart** | raw times its one number differs from Utah's by at least a quarter less than the older chart does, at both lengths |
| **No better than the older chart** | anything else |

*Can stand in* only means a trial could be put to Aybars. The live sample gets no reading: it is a handful of runs. Totals overlap and storms are few, so there are no ranges to trust; the counts are the caveat. November and December only. **Built in** `research/direct_snow.py`.
**Done Dec 26:** read once, "Can stand in for Utah's chart" for both families at both places (`research/backtest.md`, "Our own snow from the model's files, beside Utah's charts"). Changes nothing by itself.
**Added after the reading, from the review of PR 302 (rules and reading unchanged):**
- **The one number doesn't carry to a one-cell read.** It was made on the fall's four cells; `direct_ens.py` then read one, as the live sample does, and there it missed by about 1" at both places' European. So `direct_ens.py` now reads the same four cells for the European. Before any use, the number must be checked on that reader's own totals, or fitted on them. The American is still one cell of a coarser file and needs its own number.
- **A morning with no reading ended a storm, as if dry.** The rules didn't say so. Printed beside, not in place: the same table with a blank between two wet mornings joining them.

## 57. How many hours early or late does HRRR turn the wind at the Colorado mountains? (rules fixed Dec 26 2026, revised the same day after review, before any HRRR turn was set beside a measured one from these winters)
**Why.** When a front swings the wind mid-storm, the snow before it and after it lands on different sides of the mountain. The storm maps score each snowy hour by HRRR's wind for that hour, and their trust section says a change of wind can come about three hours earlier or later than shown. That sentence rests on 20 turns read every third hour (`IMPROVE.md`, "Wind-loading maps"). The question was set for Jan 25 (`TODO.md`); §53's saved forecasts can answer it for Colorado. **Gate:** which side the maps send Aybars to on the morning after a front, and what they tell him about how sure that is.

**Already seen, so not blind.** The small look: Nov and Dec 2026, eight stations, 13 of 20 turns had, 12 within 3 hours. §53: HRRR's side is right in 85 to 97% of storm hours at five of the six mountains in these same winters, by hour, never by turn. For these rules the turns were counted on each side alone (`turn_timing.py count`): 208 measured on storm days, 79 in HRRR. No pair was looked at. The code was run on made-up forecasts only (`try`).

**The record.** §53's: HRRR's 00z run (5 pm standard time), December to March, Dec 4 2020 to Mar 31 2026, hours 1 to 23, 80 m wind at the cells the page uses times the page's factor, not turned at Copper or Steamboat; the six stations, hourly, ice dropped. Runs with all 23 hours, and 18 or more of them measured. A storm day has 1"+ of HRRR's own snow in the 23 hours. A-Basin, Snowmass and Highlands report the mean of the hour that ends at the stamp, so their turns are moved half an hour earlier (checked without HRRR: the avalanche center's Berthoud Pass station fits the airport-type one above it best about 20 to 30 minutes before its stamp).

**A turn.** The mean wind (as arrows) of three hours and of the next three differ by 60 degrees or more, the page's own line for "turns from A to B", and both means are 8 mph or more. It stands between the two; of turns 3 hours or less apart the biggest stays. A run can show one from hour 3.5 to 20.5. The other side *had* the turn if it has one the same way round of 40 degrees and 5 mph or more within 6 hours; the nearest counts.

**Ranges.** 1,000 redraws of whole storm spells, seed 50, 90%; all six mountains' turns of a spell stay together, since one front crosses them all. The mountains are pooled, for most have too few alone. Under 40 turns or 25 spells: "Too few".

**Questions, on storm days**
1. **Early or late.** The mean of HRRR's hours late over the measured turns it had. A turn n hours off falls off the end of a run in n of 18 places, so it counts 18/(18-n). "HRRR is late" if the mean is an hour or more and the whole range is above half an hour; "early" the same way; "No lean seen" if the whole range is inside an hour either way; else "Not settled". Beside it, the mean of partners by luck alone.
2. **The page's three hours.** Of those turns, the share within 3 hours. The sentence "holds" at 80% or more with the low end at 70% or more; "does not hold" if the high end is under 80%; else "Not settled". Questions 1 and 2 speak only if question 3's low end is above its luck share; else both are "Not settled: not told apart from luck", since a forecast with no skill averages out near 0 too.
3. **Real turns HRRR had,** and 4. **turns HRRR said that came:** the share with a partner within 3 hours, among turns with 3 hours of run on both sides. "Two in three" at 67% or more with the low end at 60% or more; "fewer than two in three" if the high end is under 67%; else "Not settled". Beside each, the share luck gives: the same turns against the same mountain's storm days of other winters.

**Printed beside, deciding nothing:** each mountain, and the timing with it left out; each winter; clockwise turns and the others; the stations read every 20 minutes or less; all days, storm or not. And a second way with no pairing: on storm days with a measured turn, how often the page's side (Copper's and Steamboat's southwest wind turned, as it draws it) is right with its wind read 4 hours sooner to 4 later (Highlands without its five bad vane months; hourly means set against the middle of their hour). If it is right most often read sooner when question 1 says "late", or later when it says "early", question 1 becomes "Not settled".

**What would lead to what.** Every change to the page waits for Aybars's yes.
- *Late or early:* no hour is moved on this reading. Moving HRRR's wind is a new test with its own rules first.
- *No lean:* the page's "earlier or later" stands as it is, unless question 2 says otherwise.
- *The sentence does not hold:* its three hours are changed to the hours that hold 80% of the turns HRRR has, in those words.
- *Fewer than two in three, 3 or 4:* put forward one plain sentence for the trust section: at least how many real turns the forecast leaves out (a partner may be weaker, or luck), or how many of the turns it shows don't come.
- *Not settled or Too few:* said so; nothing changes. Dropping every 0 must give the same verdict, else it is "Not settled".
- *Jan 25:* the question leaves that day's list for Colorado, whatever the answer. Alta, Snowbird and Jackson were read every second hour only and stay.

**What it can't say.** On made-up forecasts moved 2 hours, with 4 days in 10 swapped for another winter's, the mean came out 1.1 to 1.3: lucky partners and the 6-hour limit pull it toward 0. With 75% swapped it came out 0.8 (the reviewer). So "No lean seen" rules out about an hour and a half if HRRR has two in three real turns, and only two or more if it has far fewer. One run a day, 4 to 20 hours ahead, where the page also has fresher ones. One spot on top; a turn at a station can be its own ridge's doing, which counts as a miss here. HRRR picks the storm days. Highlands and Snowmass share one HRRR cell. Read once. **Built in** `research/turn_timing.py`.

## 58. On the morning after a storm, should the storm maps use the wind measured on top for the hours already past? (rules fixed Dec 26 2026, revised the same day after review, before any of these readings was set beside another)
**Why.** The maps score each hour with snow by HRRR's wind for it, also hours that are over by the time Aybars looks. §57 found HRRR has 41% of the wind turns a station on top measures, so a steady wind on the map can hide a front (`IMPROVE.md`). For snow already down, the station's wind is a measurement. **Gate:** which side of the mountain the maps send him to first on the morning after a storm.

**The trap, and the way round it.** Graded at its own station, a measured wind is right by definition. The maps use one wind for the whole mountain, so the question is whether the station's reading fits *another* spot better than HRRR does. Each is graded at a second station that neither has seen.

**Already seen, so not blind.** §53: HRRR against the summit stations, by hour. §57 and its review: nearby stations had about as many of the summit station's turns as HRRR at Winter Park and A-Basin, and more at Copper. Highlands' vane stood off for five months, which the vane check below was written for. For these rules only the hours in hand were counted (`count`) and the code run on made-up stations (`try`). No second station here has been set beside HRRR or the summit station by hour, but for the turns above.

**The record.** December to March, Dec 4 2020 to Mar 31 2026, the six Colorado mountains.
- **The morning:** 7 am. Hours that end 6 pm (standard time) to 7 am. The feed as it would stand: HRRR's 00z run to 11 pm, its 06z run after, wind and snow both, with the page's factors and southwest turn. The 5 pm hour isn't in a 00z run. A storm night has 1"+ of the feed's snow in those hours; an hour counts with 0.02"+.
- **Summit station:** 0CO, CCU, CAABT, CAALP, CAHPK, STORM, as in §53. **Second stations,** the first of each gives the verdict: Winter Park CABTP (Berthoud Pass, about 1 mile from 0CO); Copper CABP6 (Breckenridge's Peak 6, the next ridge, 2.5 miles), then CAHSB; A-Basin CALVP (Loveland Pass, 3.6), then CAABP (Pallavicini, 0.6, but so sheltered that it has 10 mph in one storm hour of six); Snowmass CABRN (Big Burn, 1), then CAELK; Highlands CALOG (Loge, 1). Steamboat has none.
- An hour's reading is the mean of those in the hour that ended then, as the avalanche center reports. So that HRRR isn't marked down for being a moment, its hour is the mean of its two ends.

**The arms**
- *hrrr:* the feed, that way. (*page:* as drawn today, at the hour's end. Printed only.)
- *rule:* the station's wind and side where usable, else *hrrr*, hour by hour. The hour that ends at 7 isn't on the page yet, so it stays *hrrr*. **Iced:** three or more 0s in a row or six or more hours alike, with nothing later seen. **Missing:** *hrrr*. **No direction,** a calm hour, or a vane stuck at one same direction for 12 hours or more in a row: its speed, *hrrr*'s side. **Vane off:** if over the 30 days before, the station stood more than 45 degrees (median) from the feed in the night hours with 10+ mph at both, 40 at least, its speed is used and its side isn't.
- *look:* HRRR's own analysis of each hour (hour 0 of that hour's run), same factor and turn; the last hour stays *hrrr* here too. It has taken in some readings, perhaps a second station's, never ices, and exists for all nine mountains, so it is the simpler remedy if it does as well.

**Questions,** the five mountains with a second station together, all their hours; one with under 100 hours at 10+ mph is left out. Ranges: 1,000 redraws of whole spells, seed 50, 90%, all mountains' nights of a spell together. *Rule* and *look* each against *hrrr*:
1. **Side.** Hours the second station has at 10+ mph where the arm is within 45 degrees. "Better": 5 points more, and more in 90% of redraws. "No use": the high end is under 5 points. Else "Not settled".
2. **Speed.** The hourly miss, each arm first brought to the second station's level by a factor from the other winters. "Better": 10% less, and less in 90%. "Worse": more, and more in 90%.
3. **The first pick.** By the maps' own scores (`storm-maps`, `data.json`) and blend, how often the area an arm loads most is a loaded one (0.15+) by the second station's wind, its speed brought to the summit's level. No fewer nights than *hrrr*.

**What would lead to what.** Nothing on the maps changes without Aybars's yes.
- *Rule* is put forward if its side is Better and its speed not Worse; if the speed is Worse, the measured side with *hrrr*'s speed; if only the speed is Better, the measured speed with *hrrr*'s side. Whichever it is must have picks no fewer. If *look* passes the same bars (side Better among them; its speed alone is never put forward), *rule* must have its side right in 3 points more hours than *look*, and more in 90%; else *look* is put forward.
- A mountain where the side is worse with its whole range (for the speed alone: its miss more in 90% of redraws) is left out. Steamboat can't be graded; if the rest pass it is offered with them, said to be untested.
- Dropping every 0 must put forward the same thing at the same mountains, else "Not settled". If nothing is put forward, nothing changes, and the `IMPROVE.md` item closes with the reason.

**Printed beside, deciding nothing:** each mountain and second station, with the first one's picks; each winter; the arms with their steady offset at the second station taken out; *rule* without the vane check, and with *look* filling its gaps; the three hours after a turn at the second station; how often a station was usable, and HRRR's wind when it wasn't; hours it had under a third of the page's 15+ mph (ice that slows it before it stops); how often the vane check spoke; on how many nights the area loaded most would differ, at all six.

**What it can't say.** Three second stations stand about a mile from the summit's and may share a local wind that farther slopes don't, which helps the station. The second stations have their own terrain, and three of the five stand lower. Copper's and A-Basin's stand on another mountain, which counts against the station, not for it. Both stations of a pair can ice together. Snow is HRRR's in every arm, so a storm it missed isn't here. Where the wind puts the snow is the terrain rule's claim. Alta, Snowbird and Jackson were read every second hour and aren't here. To run it live, the page would have to keep 30 days of its own past wind for the vane check. Read once. **Built in** `research/measured_wind.py` and `research/storm_night_pull.py`.

## 59. After a storm, does the wind speed measured on top find loaded slopes that HRRR's speed misses? (rules fixed Dec 26 2026, revised the same day after review, before any of these nights was graded)
**Why.** §58 found no use for the station's side. A look after that reading found its *speed*, with HRRR's side kept, naming a loaded slope on 38 more of 477 storm nights, and no more false ones. That lead came from looking, so it gets one try on nights §58 never touched. **Gate:** whether the storm maps name a side to ski first or say "no side stands out" on the morning after a storm.

**The nights**
- **Colorado:** the Novembers and Aprils of 2021 to 2026 (to April 2026) at §58's five mountains and second stations: 220 storm nights in 44 spells, 131 of them, in 40, loaded by the second station's wind (counted with §58's levels, no arm graded).
- **Utah:** Alta and Snowbird, December to March, six winters. Mt Baldy's speed is graded at Hidden Peak and the other way round: 282 nights, two a storm, in 73 spells, about 9 in 10 loaded. Read every second hour, so ice is two 0s or three alike in a row (§55's rule, which here sees later hours too). These readings are of the half hour after the hour, so HRRR's wind there is the one at the hour, not the mean of two ends. The page's Alta speed is the University of Utah's where that is in; here it is HRRR's.
Steamboat has no second station, and Jackson's second one has a vane 120 degrees off.

**Already seen, so not blind.** §53 read HRRR's southwest side at Copper in these Novembers and Aprils, §55 HRRR against both Utah stations by hour. No first pick was made, and no second station read, on any of these nights.

**The record.** §58's: the feed as it stands at 7 am, nights with 1"+ of its snow, hours with 0.02"+, two of them or more at the second station; hours that ended; the maps' scores and blend; a loaded area is 0.15+. All arms use HRRR's side:
- *hrrr:* its speed.
- *speed:* the station's where in hand, else *hrrr*'s. Iced and missing as in §58, the last hour never in. No vane is read, so no vane check is needed.
- *strong:* HRRR's speed times one factor a mountain, the least (from 1, steps of 0.05) that names a slope on as many nights as *speed* does. It needs no station, so if it does as well there is no reason to use one.
In Colorado the factors and the second stations' levels come from §58's winters, in Utah from the other winters.

**A night is right** if the arm's most loaded area is a loaded one by the second station's wind, or if it names none when that wind loads none.

**The verdict, Colorado and Utah apart.** Ranges: 1,000 redraws of whole spells, seed 50, 90%. On nights the second station's wind loads an area:
- *No use:* the high end of *speed* less *hrrr* is under 5 points.
- *Finds them:* 5 points more or better, more in 90% of redraws, **and** on nights it loads none *speed* names a slope no more than 5 points oftener than *hrrr*, **and** over all nights it is right on no fewer than *strong*.
- *Louder, not better:* the first but not both of the others. *Not settled:* anything else.
Under 100 loaded nights or 25 spells: "Too few". Dropping every 0, in what is learned too, must give the same, else "Not settled". By redraws of §58's nights, Colorado's nights pass the first bar about 9 times in 10 if the gain is as large as it looked, 2 or 3 in 10 if half, and under 1 in 10 if there is none. Utah has little room: HRRR may already name a slope on nearly every loaded night, and then the answer is "No use" for finding more, whatever else the speed does.

**What would lead to what.** Every change waits for Aybars's yes.
- *Finds them:* the measured speed, for hours already past, is put forward for that state's maps, with a before and after of a real storm. Steamboat and Jackson would be offered as untested.
- *Anything else:* nothing changes and the lead is dropped from `IMPROVE.md`. *Not settled* gets no third try on past nights.

**Printed beside, deciding nothing:** each mountain, month and season; how often the station's speed was in hand; the same with the second station brought to HRRR's level.

**What it can't say.** November and April storms are warmer and windier than midwinter's, though the lead was a midwinter one. Utah lacks a reading for about 1 in 20 of the snowy hours, since its hours were fetched by one run's snow. The rest is §58's: second stations have their own terrain, snow is HRRR's, and where the wind puts it is the terrain rule's claim. Read once. **Built in** `research/measured_speed.py`; the fresh months by `research/storm_night_pull.py`.

## 60. Do past storms that looked like this one say how it will go? (rules fixed Dec 27 2026, revised the same night after review, before any past storm's result was set beside its matches)
**Why.** The updates match a coming storm by hand against about 60 filed cases (`pipeline/SCAN.md`, "Lookalikes"), picked partly because they were busts or chases. Nobody has matched it against every storm of past winters, or checked that a storm that looks alike goes alike. Aybars asks "Is this actually good?", and real storms with real mornings may answer that better than a range. **Gate:** what stands beside an Alta or Jackson call 4 to 7 days out; **next use:** the New Year's storms. No number, call or page of ours changes here.

**Seen before the rules were fixed**
- Everything in §§34 to 52 on these same winters. There is no unread winter. §34 found that cold and calm storms ski better, and both are part of the look below, so **a "yes" on the skiing would be half expected**; a "yes" on the snow would not.
- `counts` and `tries` below: forecasts and made-up reports. **Not seen:** what fell beside any of these forecasts or matches.

**Forecasts.** NOAA's American ensemble, five members, 00z every other day, first mornings Nov 24 to Apr 12: its rerun of 2004-05 to 2018-19 and the live runs of the same version, 2020-21 to 2025-26. None exist for 2019-20. This winter's are left out as storms to match (they are graded after Apr 30). A run dated r covers the four report mornings r+4 to r+7, the shape of a trip decided four days ahead.

**The look,** from the five members together, at the place:

| | |
|---|---|
| Size | snow over the four mornings: each 6 hours' water times §34's 8, 10 or 14, by its own 700 mb temperature |
| Timing | the share that falls on the last two mornings |
| Temperature | at 700 mb while it snows, first two mornings and last two |
| Wind | speed and direction at 700 mb while it snows, the same halves |
| Map | the shape of the 500 mb map over the West and the eastern Pacific at the five report times, its overall height taken out |

**The matches.** First, storms of the same size: forecast snow within a factor of 1.4, or the 20 nearest where fewer are. Then each is placed in line on each of the other four, nearest first, and **the ten with the best average place are the matches**; the page shows the first five. Size has no second say, or a "yes" could be size twice (the reviewer's point). No match from the storm's own winter, and no two that share a morning. One definition, tried once.

**What came:** the Collins stake and Rendezvous Bowl, and §34's good ski days, as `storm_ski.py` reads them. A run with an unknown morning is left out.

**The plain answer it has to beat:** every past storm of that same size, no look asked. Since size already carries the temperature's effect on the inches, the look has to add something else.

**Two readings, Alta alone,** on every past run that showed 8" or more of model snow (about 12" at the stake):
1. **Snow:** how far the four-morning total lay from the ten matches, against from all the storms that size (the CRPS, an average distance in inches, corrected so that a set of ten isn't marked down for being small).
2. **Skiing:** the same for the number of good ski days of four (squared miss of the average, with the same correction).

Range: whole winters redrawn 10,000 times, 97.5%, since two things are read. **"The look helps":** the matches closer, range clear of 0. **"The look hurts":** the reverse. **"Not shown":** anything else.

**What each answer does**
- **Whatever comes,** the matches go on a private page for Aybars as real examples, with the word for each reading on it, how wide the ten spread, and all storms of that size beside them. They move no number.
- **Snow, "helps":** a lead. Next would be a test against our own start and range (§§41, 44), which already know more than this size does. Nothing moves on this one alone.
- **Skiing, "helps":** the page says the matches told a little more about the skiing than size did, with the gain; it goes beside "cold and calm", not in place of it.
- **"Not shown":** the page says we couldn't show that past storms that looked alike went more like this one than any storms its size, so they are stories, not a forecast. `SCAN.md`'s sentence that three close lookalikes agreeing may move the number is then put to Aybars as a line to drop.
- **"Hurts":** no page, and the same proposal.
- **Not tested,** and marked so: Jackson, and any run that shows under 8" of model snow.

**Beside it, no reading:** Jackson, the same two lines; five and twenty matches; each part of the look left out; how often the total lay inside the ten; the miss of the middle.

**What there is and what it can see** (`counts`, `tries`)
- 1,469 runs in 21 winters (5 more aren't whole in NOAA's archive). At Alta 374 show a storm, about 245 separate ones; half of them have 210 or more past storms of their size, those of 18" or more of model snow about 50, the largest three only 20. Jackson 509 runs, about 319 storms.
- The look does pick differently from size: of the ten matches, one or none is also among the ten nearest in size.
- With made-up reports (a scatter of 0.6 on the log scale, shared by runs of one storm, 40 tries a row):

| Share of the scatter that goes with the look | helps | not shown | hurts |
|---|---|---|---|
| none | 2 | 38 | 0 |
| a tenth | 16 | 24 | 0 |
| a fifth | 35 | 5 | 0 |
| two fifths | 40 | 0 | 0 |

So on the snow "Not shown" would mean the look probably carries less than about a fifth of what size leaves open. That is the friendliest case, since the made-up part was built from two of the look's own; what the skiing test can see wasn't tried.

**Weak spots.** Five members of an older American model, no European. The rerun's grid is finer than the live runs' and is read at the same half-degree points. A run every other day. Alta's four mornings are one stake; the Bowl has no water. Winters share storms' luck within them, so 21 winters is the real count. The look's four parts count alike because nothing says otherwise. The rerun shows more Jackson snow a run than the live runs (7.1 against 6.0 model inches), grid or climate.
**Changed for the page after the result, on the coming storm's forecasts alone:** the live model has thirty members besides the last, and which five are taken matters (New Year's: 8.0 to 13.6 model inches; the ten matches averaged 1.2 to 2.4 good days). So `like` matches six sets of five, each the way the test did, and the page's ten are the storms that came up in the most sets. Putting six sets together was not tested. A line planned beside the readings, how close the five nearest are for the coming storm, was dropped then too: with six sets there is no one list to measure.
**Built in** `research/past_storms.py` (`pull`, `counts`, `tries`; `score` refuses without `--reviewed`; `like` makes the page's list). Tests: `pipeline/test_past_storms.py`, made-up storms. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked. One PR.

## 61. When a storm fizzles at Alta, had its center gone by too far south? (rules fixed Dec 27 2026, before any of it was read beyond three storms)
**Why.** Of the ten past storms closest to the New Year's one (§60), four brought under 8". On two of those the 500 mb low really passed over Arizona or the Mexican border; on the best of the ten (Jan 2023) it crossed southern Utah, where the forecast has it now. The Weather Service's stated doubt is the same: whether the trough comes inland whole or breaks off south. Three storms are a story. **Gate:** what Aybars should watch in the next two days' runs, and whether we can put a number on it. No number or call of ours changes.

**The storms:** §60's Alta runs, 8" or more of model snow four days out, known mornings. **The maps:** 500 mb heights at 12z on the five report times (r+3 to r+7), NCEP's reanalysis on its own 2.5-degree grid, the same points as §60's maps.
**The center:** on each map, the spin of the wind that the heights imply (their Laplacian, divided by the Coriolis factor), averaged over the nine grid points round each one (about 500 miles across), from 27.5 to 50N and 120 to 105W. The point with the most spin over the five maps is where the storm's center passed; its latitude is fitted between grid points. *Changed before the read:* single points first; on the coming storm and the three storms behind the hunch they picked noise at the map's south edge, so the average came in, and the line went from 37.5N to 34N with it. No other storm was looked at.

**One reading:** what fell less the middle of all storms that size (§60's), where the center passed **south of 34N** (Phoenix is at 33.4; the three storms sat at 35 for the good one, 30 and 32.5 for the two that fizzled, so the line comes from them) against everywhere else. "South costs Alta": the difference's range, whole winters redrawn, 95%, under 0. "Not shown" otherwise.
**Beside it, no reading:** four bands (south of 31, to 34, to 39, north of it): runs, what fell against size, how often under 8", good ski days; the same by the forecast's own average map, which says how much a forecast at that range already knew.
**What it does.** "South costs Alta": Aybars's page says how far south to watch for, with the counts, and how many of the thirty members of the newest run go south. "Not shown": the page says the idea came from three storms and didn't hold on the rest.
**Weak spots.** One map a day, so a fast low is caught wherever it was at 5 am. The strongest spin in four days may be a second storm's. The hunch came from three of these same storms.
**Built in** `research/how_far_south.py`.

## 62. Do past storms that looked like this one say how it will go at Jackson's smaller storms, and in Colorado? (rules fixed Dec 27 2026, revised the same morning after review, before any of these storms' results was set beside its matches)
**Why.** §60 passed at Alta on storms of 8" or more in the model. The New Year's trip is Alta or Jackson, and Jackson's half shows 7.6", under that line; Colorado gets the same storm and was never tried. Aybars, Dec 27: "I want all of those done too and graded if it makes sense." **Gate:** whether the lists for Jackson and Colorado stand on the page as tested or as stories, and what Aybars is asked about the updates.

**Seen before the rules were fixed**
- All of §60: Alta's two yeses, and beside them Jackson at 8" or more (snow -9%, good days -28%), which was no reading then and gets none now, since it has been seen. A yes at Jackson's smaller storms is therefore half expected.
- Jackson's ten for New Year's and what they brought (on the page). Colorado: how often gauge and report agree (below), and how many storms the forecasts show. **Not seen:** what fell beside any other of these runs or their matches.

**The same test:** §60's runs, look, matches, baseline, scores and ranges, unchanged, at new storms.

| | Storms read | Runs (with no morning shared) |
|---|---|---|
| Jackson | 4" to under 8" in the model | 400 (303); the outcome known for 394 on snow, 393 on good days |
| Colorado | 4" or more in the model, at each of three mountains: Winter Park, Copper, Steamboat | 381, 441 and 627 (260, 290 and 390); known for 364, 398 and 506 on snow, 361, 395 and 506 on good days (Tower's record has gaps in 2004 to 2008) |

Four model inches is the lowest line used: about 6" on the ground over four mornings at Alta's ratio of stake to model, less than which is no storm to plan for. Colorado's line isn't 8" as at Alta because only about 60 of 1,469 runs reach it at Winter Park or Copper.

**What came**
- **Jackson:** as §60, Rendezvous Bowl and §34's good ski day, its Jackson way (light snow by temperature).
- **Colorado has no stake record that goes back far enough,** so its inches are an estimate from the nearest snow gauge with daily water and depth: Berthoud Summit, Copper Mountain, Tower. Inches at the resort = a x new water + b x new depth, fitted once for each mountain on the resorts' own reports of 2020-21 to 2025-26 (days marked estimated left out), scaled so the sums agree. Each winter by the fit of the other five:

| | Mornings | One morning, r | 6"+ reported, estimated, both | Four mornings together, r | Fresh mornings of four, r |
|---|---|---|---|---|---|
| Winter Park | 898 | 0.76 | 97, 93, 55 | 0.84 | 0.61 |
| Copper | 855 | 0.76 | 58, 56, 36 | 0.87 | 0.77 |
| Steamboat | 850 | 0.77 | 117, 113, 73 | 0.84 | 0.66 |

  Good enough for a four-morning total; **a single morning's "6 inches" is right about six times in ten,** so a count of good days is blurred, which usually makes a yes harder to reach. A gauge also catches less in wind and reads some storm directions better than others, and the look holds the wind, so part of a yes could be the gauge's habits.
- **A good ski day in Colorado** is §34's, Jackson's way: 6" or more new (or 10" over two mornings), the snow falling at -7.5 C or colder at 700 mb, wind there under 25 knots, -3 C or colder at 5 pm. "6 inches" is the point on the gauge's scale that came as often as a report of 6". Temperature and wind come from the American model's first 48 hours. **Nobody had set this measure against how a Colorado day skied** (§64 did, the same day: too weak to use), and 700 mb is under the ground at Winter Park and Copper on many days, so its wind is the region's, not the summit's.

**Four readings,** two at each place, each as in §60: the ten matches against all storms that size, on the four-morning snow and on the number of good ski days. Colorado's three mountains are read as one, every run of each counted, since they share most storms; whole winters are redrawn, all three together. 97.5% ranges, for two readings at a place; Jackson and Colorado settle different things. The words are §60's: "The look helps", "hurts", "Not shown".

**What each answer does**
- **Skiing "helps" at a place:** its list on the page is marked tested, says which way the ten lean, and is graded beside Alta's on Jan 4. Aybars is asked whether that place's updates get the paragraph Alta's have; nothing is added without it.
- **Skiing "Not shown" or "hurts":** the list stays on the page as real mornings, marked as stories, with the reading in a sentence. No proposal.
- **Snow, whatever comes:** no number moves. "Helps" joins §60's lead, to be set against our own start.
- **A yes in Colorado holds for the three together,** never for one of them; if one leans the other way, the page says so.

**Beside it, no reading:** each Colorado mountain alone; the plain averages without the small-set correction; how often two or more good days came where the ten averaged under 1, 1 to under 2, and 2 or more.

**Weak spots.** Everything in §60. **At Jackson and in Colorado three of the four good-day checks come from the American model itself** (its first 48 hours, control run), the same model whose forecast wind and temperature are in the look; at Alta they come from the stake's water and the balloon. So part of a "helps" on the skiing can be the model agreeing with itself, and it is worth less than Alta's. Winters already read many times. Colorado's inches are estimates, and the fit saw six of the 21 winters' reports. The gauge day runs from 1 am to 1 am, the report to about 5 am. Tower and Berthoud Summit don't stand at the resorts' stakes. **What it can see:** Jackson has about as many runs as Alta had (§60's table: a link that explains a fifth of what size leaves open is found, a tenth often missed); Colorado wasn't tried.
**Built in** `research/past_storms.py` (`more`; without `--reviewed` it only counts; it reads the packed `runs.npz`) and `research/colorado_days.py` (`pull`, `fit`). Tests: `pipeline/test_past_storms.py`. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked. One PR.

## 63. Alta or Colorado: do the odds hold, and would they have pointed to the better side? (rules fixed Dec 27 2026, revised the same morning after review, before any report was set beside one of these odds)
**Why.** Aybars, Dec 26: a big storm in Colorado on the same days makes him less inclined to drive to Alta. The updates now weigh it in words (`pipeline/SCAN.md`, "Colorado on the same mornings"), with nothing behind them on how often home does as well. A mockup drew it as one dot per ensemble member, snow at Alta against snow at one Colorado mountain, and read off the odds that Alta wins by enough. Its own note says the Colorado spread was never checked. **Gate:** what an open Utah trip says about staying home. **Next use:** January 1 to 3.
No number, call, update or page changes here.

**Seen before the rules were fixed.** §16: at gauges, in water, days 3 to 5, the middle 80% of the same members held 63% in Colorado and 79% at Alta, so **"Too narrow" in Colorado is half expected**. §§41 to 46 on Alta's forecasts these winters. `counts` and `tries` below, the resorts' inches for an inch of gauge water, and that a report goes with the gauge's day before (r 0.63 to 0.72). **Not seen:** any report beside these Colorado forecasts, or how often Alta won.

**The question, as it comes up.** A 00z run; a trip of three report mornings, the first four days after the run's date; the same three mornings in Colorado. It is asked when our number for Alta is 12" or more. **Home** is the one of five mountains our number likes best that day: Steamboat, Winter Park, Copper, A-Basin or Snowmass (it stands in for Highlands). **Alta wins** when it gets 6" or more extra, the mockup's setting for what the drives are worth; that 6" is Claude's guess, not Aybars's.

| | Six recent winters, 2020-21 on | Fifteen older, 2004-05 to 2018-19 |
|---|---|---|
| Forecast | both ensembles, 82 members, every day | NOAA's five-member rerun, every third day (`chase-bar/reforecast/`) |
| Snow | each member's water times Utah's ratio at that mountain; each ensemble brought to the reports' level by the other two winters of its era | the five members' average water, through a straight line of what fell on it, from the other older winters |
| Our number | the middle dot, each ensemble half | that line |
| What fell | the Collins stake; the resorts' own morning reports (private file, estimated mornings out; a trip with a morning missing is out) | the stake; the gauge near the mountain, times the inches its resort reports for an inch of it. No A-Basin |

Our real calls aren't on file for past winters, so "our number" is this stand-in.

**1. Is the spread of the dots right?** How often what fell lay inside the middle 80% of them: Colorado (all five mountains, windows whose number is 3"+), Alta (the same) and the gap between Alta and home (the cases of the question). §16's words: "Too narrow", "Too wide", "About right", "Not settled". Ranges redraw ten-day blocks.
Then the same with **the dots pulled apart**: each moved away from the middle one, on the square root of the inches, by one factor for Alta and one for Colorado, the ones that came nearest what fell in the other five winters (CRPS).

**2. Do the dots know more than our two numbers?** The odds that Alta wins, from the dots pulled apart, against odds from the two numbers alone: how often Alta won at that gap in the other winters (a logistic line). Squared miss (Brier), ten-day blocks, 95%. **"The dots add something"**, **"The two numbers alone do better"**, or **"Nothing shown beyond the two numbers"**.

**3. Would it have picked the better side?** Going only when Alta's number is 6" or more above home's, against always going when Alta shows 12"+. Scored in inches a case: Alta's snow less Colorado's less 6" when it goes, nothing when it stays. Both groups of winters together (a recent run counts a third, since they come daily), whole winters redrawn, 95%. **"The comparison picks better than always going"**: the range above 0 and both groups ahead. **"It picks worse"**: the range under 0. **"Not shown"**: the rest.

**What each answer does,** in this order. Everything is a proposal for Aybars.
- **Reading 1 decides whether any dots may be shown.** Colorado's "Too narrow" as drawn: the mockup isn't used as it is. Dots may be shown only pulled apart, and only if neither Colorado nor the gap still reads "Too narrow" then. Alta's word, "Too wide" and "Not settled" are reported and change nothing.
- **Reading 2 decides between a chart and a sentence.** "The dots add something", where reading 1 allows dots: the dot chart is offered for a trip's page. Anything else: one sentence, how often Alta won in past winters when its number was this far above home's.
- **Reading 3 decides what the chart or the sentence may say.** "Picks better": it may lean, naming the side past winters favored. "Not shown": it gives the count and no lean, so Colorado's snow is kept in proportion. "Picks worse": neither is offered, and the words in `SCAN.md` that weigh Colorado's snow are put to him again, with the winner's luck below named as a possible cause.

**Beside it, no reading:** each mountain's own spread; how often said odds came true, in three groups; the table of what came by how far apart the numbers were; 3, 5, 6 and 7 days ahead; 3", 9" and 12" in place of 6"; the choice by the dots; whichever Colorado mountain did best, picked afterward (he can choose each morning, so home is worth more than one mountain named four days ahead); the older winters without Snowmass; winter by winter.

**What there is and what it can see** (`counts`, `tries`)
- Four days ahead the question came up in 238 recent runs (62 ten-day blocks) and 161 older ones. Alta's number was 6" or more above home's in 165 of the recent ones and 92 of the older. Home was Steamboat about 6 times in 10, Snowmass 3, Winter Park 1; in the older winters Snowmass 91 times of 161.
- Sixty tries a row on invented reports, the same luck for every run of a five-day spell:

| What falls is spread | Colorado "Too narrow": as drawn, pulled apart | Gap "Too narrow": as drawn, pulled apart | Dots add something | Picks better |
|---|---|---|---|---|
| as wide as the dots | 3, 0 | 9, 7 | 12 | 55 |
| 1.3 times | 60, 1 | 55, 7 | 7 | 54 |
| 1.6 times | 60, 2 | 60, 7 | 12 | 50 |
| 2 times | 60, 3 | 60, 8 | 10 | 40 |
| forecasts worth nothing | 60, 20 | 60, 3 | 0 | 0, worse 28 |

- **1 sees a wrong spread in Colorado well.** On the gap it is coarser: dots that are right still fail one time in eight, and often read "Not settled".
- **2 mostly can't tell:** even honest dots beat the two numbers in one try of five, so "Nothing shown" would mean the gain is small, not that there is none.
- **3 is not fooled by worthless forecasts, and sees a good one,** as long as the numbers are right on average for the mountain picked. The invented reports are, so they hold none of the winner's luck below.

**Weak spots.** Inches only: nothing on how it skis, wind, or what is open. Six inches of Utah snow count the same as six at Steamboat. Steamboat reports from mid-mountain; its top usually gets more. Colorado often gets a storm's snow a day after Alta, and the same three mornings cut some of it off. The forecast mountain is the best of five, so its number leans high (the winner's luck), which favors staying and could make reading 3 look worse than it is. The older winters count two to one in reading 3, run from December 11 to April 7, and their Snowmass is a gauge on another mountain that moves in steps of 2" of snow. Their number is an expected amount, the recent one a middle dot, about 5% lower. The stretches and the logistic line see the scored winter a little, through the levels of the winters they learn from. Past forecasts hold no temperature or wind at the stake, so the snow ratio is fitted (off by about 1 in 14). The older winters are one older model with gauges for Colorado, so their misses are bigger.
**Built in** `research/alta_or_home.py` (`pull`, `counts`, `tries`; `score` refuses without `--reviewed`). Tests: `pipeline/test_alta_or_home.py`, made-up storms. Forecasts: `research-data`, `alta-or-home/`. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked. One PR.

## 64. Does our Colorado "good ski day" match how days there skied? (rules fixed Dec 27 2026, revised the same morning after review, before anyone rated a report's words)
**Why.** §63 asked in inches whether to drive to Alta or stay home. Warm snow, wind and closed terrain are what spoiled his trips, so the same question belongs in good ski days. §62 counts those at Winter Park, Copper and Steamboat, but **nobody has set its measure beside a day anyone skied there.** This does that first. **Gate:** whether Alta and Colorado may be compared in good days at all. No number, call or page moves on it.

**The measure, unchanged from §62:** 6" or more by the gauge near the mountain (or 10" over two mornings), the snow falling at -7.5 C or colder at 700 mb, wind there under 25 knots, -3 C or colder at 5 pm.

**The words.** The Colorado Avalanche Information Center's field reports: dated, with a position, by skiers, guides and its own forecasters, public back to November 2010 (36,515 in 16 winters). For each fresh day at a mountain, §34's script cuts the sentences on the riding or the surface from the reports made within 25 km that day, numbers out. One blind reader (Sonnet 5.6) rates every row 1 to 5 or "no statement" by the instructions used for Jackson, place and columns changed (`research-data`, `storm-ski/RATE-COLORADO.md`); another (Opus 5.6) rates 60. Each sees one file, mountains mixed, and isn't told what is tested.

**Reading 1: does a good day ride better than another fresh day at the same mountain?** Pairs of one good and one other day at one mountain, the three added up; a tie counts half; whole winters redrawn, 90%.
- **"It holds":** 65% or more with the range over 50%, each mountain alone over 50%, and Alta's own rated days (§34's, both rounds) do the same with the checks made the same way (on the American model, not the balloon and the stake's water). 65% is the bar Alta's and Jackson's measures had to meet (they got 74% and 67%).
- **"Leans the right way, too weak to use":** the range over 50% and any of the rest missed. **"Doesn't hold":** the rest. **"No test":** a mountain with under 40 rated days, or readers under §34's bars (within a point on 80%, rank 0.5).

**Reading 2: does the word mean the same at both ends?** Alta's good days have to be rated above Colorado's other fresh days, and Colorado's good days above Alta's others, each by an average whose 90% range is over 0, and the two places' good days have to average within half a point of each other. **"The word means the same at both"**, or **"Not the same word at both"**. Read only if reading 1 holds.

**What each answer does**
- **"It holds" and "the same at both":** a new section sets the comparison's rules, before any count at Alta is set beside one in Colorado.
- **Anything else: stop here, and say so.** It is read once: a miss or a "No test" is not rated or cut again. No comparison in good days is made or shown. §62's good-day reading in Colorado gets a line with the result.

**Seen before the rules were fixed.** §62's reading of these good days against past storms that looked alike. Six powder days in Colorado's ski log that the same kind of temperature line called heavy, rated 1, 2, 3, 3, 5, 5 (§54): so the snow check is the one in doubt. How many rows have words, never a word itself. Alta's ratings are the ones §34 and "cold and calm" were tested on, 74% with the balloon and the stake.

**What there is and what it can see** (`words`, `tries`): 1,120 fresh days with all four checks since 2010-11, 312 with words (Winter Park 102, Copper 120, Steamboat 90). On invented ratings with 70% of those saying something, 200 tries: a good day that wins 67% of pairs passes 3 times in 4, one that wins 74% nearly always, one that wins 60% 1 in 12, and a worthless measure never. That is if Alta's own days pass, which isn't known: their words were set beside the balloon and the stake, not the model. "Each mountain over 50%" is a weak guard: with nothing at one mountain and a full point at the other two it still passed half the time (the reviewer's try). If only half the rows say something, 1 try in 8 ends in "No test".

**Weak spots.** The reports come from passes and side country up to 25 km off, not the resort, and wind or sun can differ. Backcountry skiers pick sheltered, soft places, so spoiled days sound better than the resort's open bowls. Days with reports lean to weekends and to worrying snowpacks. Utah's words are a professional's morning bulletin, Colorado's mostly the public's own, so reading 2 compares two kinds of writer; and Utah's rows hold the next morning's bulletin too, Colorado's the same day only. 700 mb is under the ground at Winter Park and Copper on many days. "Fresh" is a gauge's word, right about six times in ten.
**Beside it, no reading:** each check alone, more inches than the middle day, the two halves of the winters, the ratings one by one.
**Built in** `research/colorado_days.py` (`words`, `tries`; `check` refuses without `--reviewed`), tests in `pipeline/test_past_storms.py`, `storm-ski/pull_colorado_words.py` on `research-data` (the texts aren't kept). **Order of work:** rules and code reviewed on a different model; the readers; one run; the reading in `research/backtest.md`.

**One look at measured wind (added after the reading; rule fixed Dec 27 2026, before a wind was set beside a rating).** The wind check above said "windy" once in 696 fresh days at Winter Park and Copper. **Gate:** is measured wind worth the one fair test left, the 157 fresh days there whose only words come from 25 to 40 km out, still unread?
- **The wind:** mean of the hourly means from 5 pm the day before to 5 pm, the hours the old check looks at, 15 of 24 or more. Winter Park: the airport station above Berthoud Pass (0CO); Copper: the one on its top (CCU); where that is silent, since 2019-20, the avalanche center's CABTP and CABP8. **Windy** is a station's own windiest fifth of fresh days, as often as the check says it at Steamboat, where it worked: 30, 21, 16 and 27 knots.
- **The look:** the 106 rated days at the two that have a wind, 18 of them windy, by reading 1's pairs. **"Wind tells something":** calm days rated above windy ones in 60% or more, the 90% range over 50%. **Anything else, "Nothing to go on": the idea is dropped and recorded.** On invented ratings a worthless wind passes 1 time in 17, one as good as Steamboat's (72%) about 9 in 10, one that wins 60% of pairs 4 in 10, so a small use can be missed.
- **Only if it tells something:** the good ski day with this wind in place of the old, on the same days. The unread reports are worth spending only if it reaches 65%, and that is asked first.
- **Beside it, no reading:** each mountain, the calmer half against the windier, the ratings by fifths of wind. These ratings have been read once already, so a pass here is a lead, never proof. Built in `storm-ski/summit_cover.py` (`days`, `tries`, `look`) on `research-data`.

## 65. Where does new snow land by height on each mountain? (rules fixed Dec 27 2026 before any new number was read; additions marked)
Only the spread over the mountain on the storm maps' Forecast snow view is in question; the inches at each resort's stake, our calls and grades aren't. The live view raises snow at one steady rate per mountain (PRISM winter water).
- **A share** is the sum of new snow at the lower place over the sum at the higher place on the same days, Nov 15 to Mar 31, every day counted: picking days by one place's snow pulls the other's share down.
- **Jackson:** straight lines through the shares of the base (6,510 ft) and mid plots (8,180) and 1 at Rendezvous Bowl (9,580), flat above. Fitted on odd winters, checked on even, then the other way, on mornings when Bowl and Mid average 2"+.
  Passes if Mid's total is within 5% where live's isn't, Base's within 10%, and the typical miss is smaller at Mid in both halves and at most 3% larger at Base.
- **Other mountains** change only if two separate lines of evidence sit more than 0.05 per 1,000 ft on the same side of live and none that far on the other; the new rate is the line nearest to live. NASA's spring depths (gentle shaded ground off the runs)
  lean steep because low ground melts, so they can show live too steep, never too flat, and count only if Alta/Snowbird's come out at 0.75 to 0.95, where stakes say 0.85. They came out at 0.82.
- **Added after the first readings, before the data they use was read:** (1) snow is held flat above the treeline (11,700 ft in Colorado, 10,500 ft in the Sierra) if the rate above it is 0.05 or less in three quarters of five Colorado flights and the Sierra's
  storm gaps, and none reaches 0.10; (2) Winter Park may bend only if the town's share of Berthoud Pass's water is within 10% of what it was before 1985; (3) Copper's snow station counts only if its method factor agrees within 0.15 at three places.
- **(1) passed as written and was withdrawn after review:** one line up to the summits hid that depth goes on growing to about 12,000 to 12,600 ft in three of the five flights. Nothing in Colorado changes.
- One of the five Sierra gaps was first run on the wrong pair of dates; the right pair is a storm §65 leaves out anyway (net melt). Result: `backtest.md`, "Where does new snow land by height on each mountain?"
- **Added Dec 27, after Jackson: Alta and Steamboat** (fixed before the lower places were read, except the last two Steamboat observers, added once the first two had too few days)**.** Alta: new snow (A1) and water (A2) at the co-op observer (420072, 8,710 ft) over the Collins stake (9,662 ft). Steamboat: new snow at observers on the town side
  (US1CORT0040 and 0043; after those two had too few days, the town co-op 057936 and US1CORT0016) over the resort's own report, reported days only, and water over the Tower snow station's. The observer's day is moved by a day either way if that matches the stake's days better.
  Winters with 40+ shared days count. A mountain changes only if two separate lines (new snow; water) sit more than 0.05 per 1,000 ft on the same side of live and none that far on the other; observers set over the same report are one line; two heights can move a rate, never show a bend. Steamboat's report was first set beside live at the summit stake; it is the **mid-mountain** number (about 9,080 ft, §§10, 19), and the readings use that.

## 66. Can the 15-day chart show Colorado, and inches there past the end of NBM? (rules fixed Dec 27 2026, before any of these forecasts was set beside a gauge or a report)
**Why.** Aybars, Dec 26: why does Colorado show no inches past the 5th? Because past NBM only the ensembles are left, and the app raises their snow to a resort's own level only at Alta and Jackson. **Gate:** whether each Colorado mountain gets inches past NBM's last morning, and in what form. They would sit beside our numbers for a Utah trip, so a made-up amount does harm.
Nothing goes live from this: new inches are a forecast, so they wait for his yes.

**Seen before the rules were fixed.** §63, this morning, on the same reports: the spread of the members (71% inside the middle 80%, A-Basin 63%) and reported over forecast for mornings 2 to 9, which hardly moves with the day (`alta-or-home/after.txt`). §33: Copper's level swung from 1.39 to 1.89 between two winters. §21: at Alta and Jackson the averages held to day 13 and beat the usual by 12 to 20% there. **Not seen:** any report or gauge beside a Colorado forecast for mornings 10 to 14, or at the chart's own cell.

**What is tested: the chart's own number.** 00z runs, six winters (2020-21 on), Nov 14 to Apr 2, both ensembles that were tested at Alta. Each member's water in the one cell the app would read, times Utah's ratio at the resort's stake, times one factor for that mountain and ensemble. Then what the redesign shows on a morning past NBM at Alta and Jackson: the average of these two ensembles (`v2/pages.js`, `line()`). The live app's 15-day chart weighs the European AI alike as a third; it has one past winter, so it isn't tested here and stays out of a Colorado number.
- **The factor** is reported over forecast on all of mornings 2 to 14. A winter is read with a factor made without it: the American's from the other five, the European's from the other two of its era. That was picked on forecasts alone: at Steamboat the European went from 1.18 to 1.54 times the American when its grid changed in 2023, at Copper from 1.32 to 1.13.
- **The reports:** the resorts' own morning numbers (private file, estimated mornings out), 5 am to 5 am MST. Steamboat's is mid-mountain. Snowmass stands in for Highlands.

**Three readings at each mountain, on mornings 10 to 14**

| | What | Words |
|---|---|---|
| **1. Is it worth showing?** | Three-morning totals, first due 10 to 12: the squared miss of the chart's average against that of *the usual*, what those dates brought in the other five winters (30 days either side) | "Better than the usual": the five mountains together gain with the whole 95% range above 0 (each weighs alike), and this one's own gain has its 80% range above 0. Else "Not shown better", or "Worse" when the five's range is under 0 |
| **2. Does one factor do for all the days?** | Reported over the chart on mornings 10 to 14, over the same on 2 to 9, on report mornings both can reach | "Holds": the range is within 10% of 1. "Needs its own": off by 10% or more and shown to be. Else "Not settled" |
| **3. Does the range hold?** | How often a report beat the top of the possible range (the members' 10 to 90%), three mornings first due 10 to 12. 10% is right | "Holds": 15% or less. "Runs short": more, and the range above 10%. Else "Not settled" |

**The word on a mountain**
- **Leave it out:** 1 isn't "Better than the usual", or 2 says "Needs its own".
- **Show it, and say the range is narrow:** 3 says "Runs short".
- **Show it:** the rest. "Not settled" on 2 or 3 is said beside it and stops nothing.

**The form,** one for all of Colorado. A number for each morning only if single mornings 10 to 14, the five mountains together, also beat the usual (95% range above 0). If not, one total for the days past NBM, with its range, and no number on a morning. Either way it ends at morning 14, and if the range runs short (reading 3's line) on the window it is shown for, that is said too.

**What it leads to.** A test copy with the mountains that pass, their factors made on every winter that ensemble may use (the European's last three, the American's six), and a card for Aybars. A mountain left out keeps the share of model runs it has now, and the app says why.

**The gauges first.** The private file is on Aybars's computer. The same readings are run before it in water, at the snow gauge near each mountain (Berthoud Summit, Copper, Tower, Grizzly Peak, Independence Pass; a report's morning goes with the gauge's day before, §63). **They give no word.** They say what to expect, and whether the water or the snow is to blame if the reports disagree. Nothing in these rules changes after them.

**Beside, no reading:** single mornings, mornings 10 to 14 together, the whole run and three mornings first due 3 to 7; each winter; each morning's own factor; the four points around a mountain in place of the one cell; how often reports fell under the range.

**Is the archive what the app would read?** Forecasts only, checked first.
- *Water:* on the 00z run of Dec 27 the app's source and the archive agree within 2% at all five.
- *Snow ratio:* the archive holds no temperature at the heights the ratio needs, so it is fitted (§63). Against ECMWF's own files, 120 members and hours of 2025-26, the app's ratio came to 1.00 of the fitted one at Steamboat and Snowmass, 0.98 at Winter Park and 0.95 at Copper and A-Basin, weighed by water. On the Dec 27 run it was 5 to 7% above it. So a factor carries over to about 5%.
- *A fault found and fixed:* past hour 240 the archive holds the American's half-degree fields, whose ground is up to 200 m off the finer one. With the wrong ground its snow past day 10 came out 1.7 times too deep at Winter Park, 1.1 to 1.4 at the others. With NOAA's own half-degree ground the ratio misses the app's by about 0.7 on average, 2.6 at worst (the control member, 20 fields of six runs, hours 252 to 348). Its level is within 4% at four of the five and 7% low at Winter Park, so there the app's American would run about 7% above what is tested here, and the average of the two about 3%. The same step was left in at Alta in §42 (about 5%).

**What it can see** (`counts`, `tries`). 841 runs, 829 with both ensembles whole, in 85 ten-day blocks before the reports' gaps. The snow ratio is the same near and far, and a morning at 10 to 14 holds 0.98 to 1.06 of the snow of one at 2 to 9. Sixty tries a row on invented reports, the same luck at all five mountains:

| If the forecasts | Mountain shown, of 60 | A number each morning |
|---|---|---|
| are as good as they say, ten to fourteen days out | 44 to 51 | 45 |
| know only the time of year | 0 at each | 0 |
| know only the time of year at one mountain, and are good at the rest | 0 at that one | 16 |

So forecasts that know nothing are not shown, and a good mountain is still missed about one time in five. The empty ones do clearly worse than the usual, which makes them easy to turn down: a mountain whose forecasts come out just level with the usual would be shown about 1 time in 6 (the reviewer's trial, 60 tries). Reading 2 can call a fault only when it is large: with nothing wrong it said "Holds" 11 to 27 times of 60, "Not settled" the rest, and never "Needs its own". A first draft asked each mountain for a 95% range of its own; it missed a good one up to 25 times of 60, so the five now carry the proof together. That was changed on invented reports, before any real one was opened.

**Weak spots.** The six winters have been read for Colorado this morning, at shorter range. Runs a day apart hold the same storms: ten-day blocks are the guard. "The usual" comes from five winters, so it is a little worse than a long record would be, which flatters the chart. The European's factor learns from two winters when it is read and from three when it is used, and one winter can sit 15 to 20% off (§33). Its model changed again in May 2026, and nothing here is on the new one. 00z runs only; day 15 isn't whole, so it isn't tested. Five mountains are five chances for luck; they share storms, so they are not five confirmations either. Reports drift, settle and are read by hand.
**Read Dec 27 2026, once:** Steamboat, Copper, A-Basin and Snowmass "Show it", Winter Park "Leave it out", a number each morning (`research/backtest.md`, "Colorado on the 15-day chart").
**Built in** `research/colorado_chart.py`: `pull`, `counts`, `tries` (no report, no gauge), `gauges` and `score`, which refuse without `--reviewed`. Tests: `pipeline/test_colorado_chart.py`, invented data. Forecasts: `research-data`, `colorado-chart/`. **Order of work:** rules and code reviewed on a different model; the gauges; the reports, once; the reading in `research/backtest.md`, checked; one PR.

## 67. Past the end of NBM, do "snowier", "about usual" and "quieter than usual" hold up in Colorado? (rules fixed Dec 27 2026, revised the same morning after review, before any word was set beside a gauge or a report)
**Why.** §66 allowed inches at four mountains. Aybars, Dec 27, on their level coming out 1.36 to 1.53 times too high in 2025-26: "That overshoot seems significant and a thing we should look into figuring out", then "What use is a correction if it just creates (significant?) error in a new direction. Idk just want to be careful while pragmatic thag this isn't precise". The card asking for inches was withdrawn the same morning. **Gate:** what the app says on a Colorado mountain's mornings past NBM: one of three words, or only the share of model runs it has now.
A word needs no correction: a run is set against what the same model usually shows that far ahead at that time of year, so a model that always runs low cancels out (one whose level changes does not: see the weak spots). Nothing goes live from this; how the app reads waits for his yes.

**Seen before the rules were fixed.** All of §66's results on these same runs, winters and reports, so **this is a second look at used data, not a fresh proof.** It asks for less than inches did, and §66's correlations (0.27 to 0.50 for these five mornings) already say some of it must come out. Also seen, this morning, in water at the gauges with one factor from all six winters: 2025-26 ran about 15 to 45% high at 10 to 14 mornings out, and within about 20% at two and three (rough, from a scratch script; `gauges` prints its own). **Not seen:** any word beside a gauge or a report.

**The word.** One for all of mornings 10 to 14 together, on the 00z run. For each ensemble: its members' average snow on those five mornings (water in the chart's cell times Utah's ratio, no factor), over its own usual: the average of its runs within 30 days of that date in each other winter §66 lets it learn from, then of those winters, each alike. The two shares are averaged. The runs start Nov 14 and end Apr 2; nearer an end than 30 days the span shrinks on both sides, or an April run would be set against snowier March ones. **Words run from Nov 24 to Mar 23 and none is said outside.** **1.25 or more: "snowier than usual". 0.75 or less: "quieter than usual". Between: "about usual".** Both lines were picked on forecasts alone: each outer word comes up on 24 to 31% of runs.

**What it is set against.** What the resort reported on the five mornings, over the usual for those dates (the other five winters, 30 days either side, §66's). A run counts when all five have a report.

**The readings**

| | What | Words |
|---|---|---|
| **1. Do the words mean something?** The five together, each weighing alike | Snow after "snowier" over snow after "quieter", each as a share of the usual for its dates. **Each winter's own level at each mountain is taken out first** (what fell over the usual, all its runs), so a wet winter with many "snowier" runs can't pass for skill | "The words mean something": 1.5 times or more, the whole 95% range above 1, and as it fell, no level taken out, more than the usual after "snowier", less after "quieter", and "about usual" between the two. "Too weak to say": the range reaches 1, or stays under 1.5. Else "Not settled" |
| **2. Do they hold from winter to winter?** The five together | The same ratio in each winter: this is his worry, and the reason for words | "Holds from winter to winter": above 1 in at least five of the six. Else "Not steady" |
| **3. At this mountain?** | The same ratio there | "Say it": 1 and 2 pass, here it is 1.5 or more with the 80% range above 1, and "about usual" lies between the other two. Else "Leave it out" |

1.5 is a judgment: with less, the two outer words are too close to be worth reading. Winter Park is read again though §66 left it out. That is a second try on the same reports, so if it passes, its word is offered with that said, and inches there stay out.

**What it leads to.** A test copy with the words at the mountains that pass, the share of model runs kept beside them, and beside the word how often it came true: for "snowier", the share of runs after which more than the usual fell; for "quieter", less than the usual; for "about usual", nothing, since most stretches fall outside a narrow middle. Then a card for Aybars. If the words fail, the app stays as it is and the note says we tried.

**Beside, no reading.** How often more than the usual fell after each word, and always. Each mountain's winters. And **why a whole winter can run high:** each winter's level on mornings 10 to 14 as the ensembles come and corrected, corrected two and three mornings out, and the average miss of three-morning totals with and without the correction (report mornings Nov 24 to Apr 4, which both ranges reach). It checks what Aybars was told this morning from §66's page: uncorrected low in 29 of 30 mountain winters, corrected closer in about 25, the miss on one storm about the same either way.

**The gauges first,** as in §66: the same page in water, which gives no word and changes nothing here.

**What it can see** (`counts`, `tries`). 711 runs get a word. All five mountains get the same one on 58% of them. From one day's run to the next the word changes 30% of the time, and goes from one end to the other 0.4%. Sixty tries a row on invented reports; each row came out the same, within one try at a mountain and two for the five, when each mountain's winters were also set 40% high to 40% low at random:

| If the forecasts | The five together | Mountain gets "Say it", of 60 |
|---|---|---|
| are as good as they say | means something 60, holds 60 | 59 or 60 |
| know only the time of year | means something 0, holds 6 | 0 |
| know only the time of year at one mountain | means something 58, holds 60 | 0 at that one |

So a swing in what falls from winter to winter, which is what spoiled the inches, does not touch these readings. A first draft pooled the winters as they fell: the reviewer's mountain with no skill inside a winter then passed 14 times of 100 when winters swung. That, the two checks on order and on "more than usual", and the season's ends were changed after review, before any result.

**Weak spots.** Used data, as said. "Usual" is an average, and most stretches bring less than the average, so "more than usual" is always under half the time; the page prints that beside. In a dry winter "about usual" will bring less than usual: the words rank stretches, they don't fix a winter's level. The European's usual comes from two winters when it is read and three when it is used. **A change in the model's level does move the words** (2025-26's forecasts times 1.4 would take "snowier" from about a quarter of runs to half, the reviewer's figure), and the European changed in May 2026: before a word goes live, its snow over the American's on this winter's runs so far is set against the last three winters' on the same dates, the five mountains together (those last words were added after the check was first run, on forecasts, and before any report was read), and its usual is moved by the difference if that is 10% or more. Forecasts only, so nothing is graded early. The app's American runs about 7% above the archive's at Winter Park, which tips a few runs toward "snowier". One word covers mornings 10 to 14; live it would cover what is left after NBM, from morning 10 or 11.
**Read Dec 27 2026, once** (24c6bfa): "The words mean something", "Holds from winter to winter", and "Say it" at all five (`research/backtest.md`, "Colorado past the end of NBM in words").
**Built in** `research/far_words.py` (`counts`, `tries`; `gauges` and `score` refuse without `--reviewed`). Tests: `pipeline/test_far_words.py`, invented data. Forecasts: `colorado-chart/` on `research-data`. **Order of work:** rules and code reviewed on a different model; the gauges; the reports, once; the reading in `research/backtest.md`, checked; one PR.

## 68. On a storm day, could we have said which lifts would open late? (rules fixed Dec 27 2026, before any opening was set beside a wind or a forecast)
**Why.** Aybars, Dec 27 2026: "It would be helpful to know expected or possible wind or avy mitigation holds for relevant lifts if the storm is big." The GO-day page already names lifts that "could be on hold", from wind, and says upper lifts may open late from 6" of new snow (`pipeline/ski_day.py`); neither line was ever set beside a lift. **Gate:** those two lines, and whether the updates may say the same for Snowbird or any other mountain. Nothing on a page changes without his yes.

**The record.** Mineral Basin at Snowbird, from the resort's own posts (`research-data`, `storm-ski/mineral.csv`). Only Jan 15 2018 to Mar 14 2020, when it posted nearly every day the lifts ran: 251 days open, held or shut. Later the account posts mostly when something is late, so a quiet day can't be told from a normal one. **Late:** not open by 11 am, held or shut all day. Three open days with no hour posted are left out. The posts often don't say why, so wind and avalanche work are one outcome here.

**What we would have known**
- **At 4 am:** Collins' new snow on that morning's report (the page's own is a stake at 4 am), and the strongest hour from 9 am to 1 pm of HRRR's 2 am run at the cell and factor the storm maps use for Snowbird (`app_wind.py`: 1.06).
- **Two or three days ahead:** the American control run's snow over 48 hours and its wind at 700 mb, already on file by date (`storm-ski/cold_calm.csv`; no winter 2019-20).

**Reading 1, the page's two lines as they stand** (6" or more on the report; average wind times 1.72 at 35 mph or more), each alone and either one: flagged days late, other days late, share of the late days caught.
- **"Worth saying as likely":** flagged days late 60% or more with the 90% range over 45%, and half of the late days caught.
- **"Worth saying as a maybe":** flagged days late at least twice as often as the others, the 90% range of that ratio over 1.3.
- **"No use":** anything else.

**Reading 2, two or three days ahead:** the same words, for the fifth of days with the most forecast snow, the fifth with the most wind, and either. A fifth, so no line is picked after seeing it.

**Beside them, no reading:** how often a late day had more snow, or more wind, than an open one (50% is chance); a table of snow by wind; the same for not open by 1 pm; each winter; the days after a late day left out, since a long closure counts many times.
Ranges: weeks redrawn whole, 4,000 times. One run.

**Seen before the rules were fixed.** §34's count by day of the storm: open by 11 am on 1 of 16 first big mornings, 7 of 16, 7 of 15, 10 of 14 on the next three, and 76% of all posted days. So big snow is known to go with late openings, and reading 1's snow line is expected to pass; its size, the wind and the forecasts aren't known. **Weak spots:** one lift at one resort, two winters and a half; Mineral Basin is a back side reached by a tunnel or the ridge and is held far more than front-side lifts, so its odds are not another lift's; an older HRRR than today's; posts read by hand.
**If Aybars allows the rest of the posts to be read,** other lifts at Snowbird and Alta are read once by the same rules, each lift on the days its account posted daily. Built in `research/lift_holds.py` (`pull`, `read`).

**Corrected after the first reading (Dec 27 2026).** Collins' record lists few dry days, and the first run left out the 57 it lacks where the gauge beside it says dry. They now count as 0", as §34 reads that record. No word changed: before, snow 71% late against 13%, wind 45 against 11, either 44 against 2; after, in `research/backtest.md`.

**The other lifts (Aybars allowed it Dec 27 2026; fixed before any of them was set beside snow, wind or a forecast, but after two winters of their states had been read off the posts).** A script in the page turns each post into a state per lift at 11 am and 1 pm: open, held, closed, or nothing said; no post is kept. Checked first against Mineral Basin's hand-read record.
- **A lift's day counts** when its state at 11 am was said and it had been open on one of the 7 days before. The second leaves out lifts whose season hasn't begun or that are shut for repairs. **Late:** held or closed at 11 am.
- **Reading 3, lift by lift:** §68's words, on reading 1's flags, plus **both** (6" or more and the wind; added after the first run had shown Mineral Basin by snow and wind, so not a fresh test for that lift). A lift late on fewer than 10 days gets no word, only its count. Lifts of one resort share their storms, so they are not separate proofs.
- **Beside it, no reading:** which lifts were late on the days with both; Alta's lifts with the wind factor the maps use for Alta (0.92).

## 69. Past day 10 at Alta and Jackson, do the inches run off by whole winters, and do the words hold up better? (rules fixed Dec 27 2026, revised the same morning after review, before any word was set beside a report there)
**Why.** Aybars, Dec 27, on Colorado's inches ten to fourteen mornings out coming to 1.36 to 1.53 times what fell in 2025-26: "That overshoot seems significant and a thing we should look into figuring out", then "What use is a correction if it just creates (significant?) error in a new direction. Idk just want to be careful while pragmatic thag this isn't precise". §67 then found that three words hold there. The redesign still gives Alta and Jackson inches on each of those mornings, from the same two ensembles. Taking the question there was Claude's idea, not his. **Gate:** what the redesign says on those mornings at Alta and Jackson: inches, as now, or §67's word for the stretch. The live app's 15-day chart isn't in question. How the app reads waits for his yes.

**Seen before the rules were fixed.** These six winters have been read at both places for §§21, 41, 42, 45 and 46, so **this is not a fresh proof.** Known: over all six winters the inches past day 9 came to 0.96 (Alta) and 0.97 (Jackson) of what fell; over the *whole run* one winter ran from 0.76 (2022-23) to 1.57 (2025-26) at Alta and 0.79 to 1.29 at Jackson; three-day water 9 to 13 days out missed by 14 to 23% less than the usual at Alta, 11 to 18% at Jackson. So the inches are likely to swing here too; by how much on these mornings, and whether the words escape it, is the question. **Not seen:** a winter's level on mornings 10 to 14, or any word, beside a report.
Seen in review, from the reports alone: the five mornings brought 0.91, 0.70, 2.02, 1.23, 1.10 and 0.58 of the usual at Alta in the six winters (2020-21 first), 1.18, 0.73, 1.42, 1.03, 1.18 and 0.71 at Jackson. Just expecting the usual is off by a quarter or more in three winters of six at each. **So reading 1 is a measurement whose answer is half known, and no change hangs on it alone.**

**The word** is §67's, unchanged: the 00z run's average snow on mornings 10 to 14, each ensemble over its own usual that far ahead at that time of year (other winters' runs, 30 days either side), the two shares averaged; 1.25 or more "snowier than usual", 0.75 or less "quieter than usual", between them "about usual"; runs of Nov 24 to Mar 23.
**The inches** are the redesign's (`v2/pages.js`, `line()`): the plain average of the two ensembles' averages, with the app's own factors made without the winter being read (§41's water factors, Alta's 10% off, §45's step up at Jackson), added up over the same five mornings of the same runs.
**What fell:** Alta's Collins stake, 4 am to 4 am MST; Rendezvous Bowl's, 11 am to 11 am. A run counts when all five mornings have a report. The usual is §67's: what those dates brought in the other five winters, 30 days either side.

**A fault taken out first** (forecasts only). `our-start/far/` gave the American ensemble the wrong ground past hour 240 (§66). At Alta its snow ratio on mornings 5 to 9 is 1.4% above that on morning 10 and 4.6 to 5.6% above that on 11 to 14, so those mornings are lifted by just that much. At Jackson it moves by under 0.5%, as the European does at both, so the same lift does next to nothing there. The app doesn't have the fault.

**The readings, each place on its own**

| | What | Words |
|---|---|---|
| **1. Do the inches run off by whole winters?** | Each winter's inches over what fell. A winter is off under 0.75 or over 1.25: §67's own lines, far enough to turn an ordinary stretch into another word. Printed beside, on the same bar: the word read as inches, and the usual | "Hold": no winter off. "One winter off". "Run off by whole winters": two or more |
| **2. Do the words hold?** | §67's readings: snow after "snowier" over snow after "quieter", each as a share of the usual, each winter's own level taken out first. Colorado's five carried the proof together; here each place needs its own 95% range | "Hold": 1.5 times or more, the whole 95% range above 1, as it fell more than the usual after "snowier" and less after "quieter" with "about usual" between, and above 1 in at least five of the six winters. "Mean something, but not steady": all but the last. Else "Not shown to mean anything" |
| **3. Which holds up better?** | One measure for both: the squared miss on the five mornings' total, no level taken out, so a whole winter off counts against either. The word is read as inches: the usual for the dates times what fell after that word in the other five winters | "The inches hold up better": their squared miss is smaller with the whole 95% range on that side. "The word holds up better": the same the other way. Else "No difference shown" |

Reading 3 asks whether the inches earn being inches. A word is only three steps, so if the inches say nothing more than it does, their detail is made up.

**What it leads to,** each place by its own row; if the two differ, one card says so

| The words | | Then |
|---|---|---|
| "Hold" | The word holds up better | A card for Aybars: the word in place of the inches |
| "Hold" | Any other answer on 3, and a winter or more off on 1 | A card: the inches stay, with the word over them, so that a row of 2"s in a quiet stretch says it is quiet |
| "Hold" | Any other answer on 3, and 1 says "Hold" | Nothing asked |
| Else | The inches beat expecting the usual (95% range of the squared miss) | The inches stay, no word. The note under them says how far off a whole winter has been |
| Else | They don't | A card: neither past NBM |

**Beside, no reading.** The inches over what fell two and three mornings out, winter by winter: are they off close in too, or only far out? (At Alta the first 84 hours carry a finer snow ratio, so a small difference says nothing.) How much more snow the inches showed for a winter 10% snowier than another. What the inches and the word each gain on expecting the usual.

**What it can see** (`counts`, `tries`). 711 runs at Alta and 712 at Jackson get a word: "snowier" 32 and 31%, "quieter" 33 and 28%. From one day's run to the next it changes about a quarter of the time. Sixty tries on invented reports (one member of the run ten days before, at the app's level):

| If the forecasts | The words "Hold" | The inches, winters off: two or more / one / none | Which holds up better: inches / word / no difference |
|---|---|---|---|
| are as good as they say | 60 and 60 | Alta 11 / 22 / 27, Jackson 4 / 20 / 36 | Alta 33 / 0 / 27, Jackson 35 / 0 / 25 |
| the same, each winter set 40% high to 40% low at random | 60 and 60 | Alta 50 / 9 / 1, Jackson 41 / 13 / 6 | Alta 44 / 0 / 16, Jackson 42 / 0 / 18 |
| know only the time of year | 0 and 0 | Alta 32 / 24 / 4, Jackson 15 / 26 / 19 | Alta 0 / 38 / 22, Jackson 0 / 39 / 21 |
| the same, winters 40% high to 40% low | 0 and 0 | Alta 47 / 12 / 1, Jackson 48 / 10 / 2 | Alta 0 / 28 / 32, Jackson 1 / 21 / 38 |

- The words are not said when they mean nothing. The reviewer's words drawn at random held 1 to 3 times of 100, and words that know a winter's level and nothing inside it never did.
- Good inches beat the word a little over half the time, and lose to it never. So "No difference shown" doesn't prove the detail empty.
- **The inches run off by whole winters even when the forecasts are as good as they say:** two or more winters off 11 times of 60 at Alta, one or more in over half. The real winters swing more than the 40% tried here.

**Changed after review, before any forecast was set beside a report.** A first draft let two winters off on reading 1 recommend the word by itself, which the reports alone nearly settle, and counted reading 3 as winters each was "right" on two different bars, an easy one for the words. The reviewer showed both.

**Weak spots.** Used data, as said. Six winters are six counts. Two places that share storms are not two confirmations. The factors were chosen on these winters, though each is read without its own. Alta's snow after 2020 caught 7% more an inch of water than before, Jackson's 8% (§46). The European's usual comes from two winters when it is read and three when it is used, and its model changed in May 2026: this fall its water over the American's, days 9 to 13, is 9% above the last three falls' at Alta and 3% below at Jackson, both inside §67's line of 10%, so its usual stays. The European AI isn't tested. 00z runs; one word for five mornings, where the redesign's stretch past NBM starts on morning 10 or 11.
**Read Dec 27 2026, once** (b67cb67): the words "Hold" and "The inches hold up better" at both; the inches "Run off by whole winters" at Alta, "One winter off" at Jackson. So a card for each place: the inches stay, with the word over them (`research/backtest.md`, "Alta and Jackson ten to fourteen mornings out").
**Built in** `research/far_utah_wyoming.py`: `counts`, `tries` (no report opened beside a forecast), `score`, which refuses without `--reviewed`. Tests: `pipeline/test_far_utah_wyoming.py`, invented data. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked; one PR.

## 70. Past the end of NBM in Colorado, can the box say more than one word? (rules fixed Dec 27 2026, before any of these details was set beside a gauge or a report)
**Why.** Aybars, Dec 27, on §67's words in the test copy: "I like the box, and if we can get slightly more detailed, I'd be curious to see if that's possible". **Gate:** what the box, or a tap on it, says beside the word. Nothing goes live from this; how the app reads waits for his yes.
**Not inches from the models.** §66 and §67 showed why: a whole winter runs off, and he doesn't want a correction that adds error in a new direction. The inches here are a range of what the mountain itself reported after the same word in past winters.

**Seen before the rules were fixed.** This is **the third look at the same six winters of reports.** From §67: 152, 101 and 52% of the usual fell after the three words, more than the usual 66, 42 and 17% of the time. So some of the odds and the range must come out, and the question there is how much and whether a whole winter breaks them. How many mornings of 6" each resort reported each winter is on `research-data` (`stakes/`). **Not seen:** a morning of 6" beside a word, a range, a stronger word, or early and late.

**The cases** are §67's: 00z runs of Nov 24 to Mar 23, mornings 10 to 14, its word, its usual, and a run counts when all five mornings have a report. **Early** is mornings 10 and 11, **late** 12 to 14, each set against the models' own usual as the whole is. **"Leans early":** early's share of its usual is at least 0.4 above late's; **"leans late"** the reverse. It says which part does better against its own usual, not where most of the snow is: early is two mornings of five, and in a third of the runs that lean early the models still have more snow late. **"Much quieter":** half the models' usual or less. These lines were picked on forecasts alone: each lean comes up on 20% of runs, "much quieter" on 9%.

**The readings,** the five together. In 2 to 4 the numbers said for a winter are made from the other five

| | What | Words |
|---|---|---|
| **1. "Much quieter"** | Snow after a plain "quieter" over snow after "much quieter", each as a share of the usual, each winter's own level at each mountain taken out | "Worth a stronger word": 1.25 times or more, the whole 95% range above 1, and as it fell, no level taken out, less after "much quieter" too. Else "Not shown" |
| **2. The odds of a 6" morning** (his bar for a Colorado day) | How many times as often a stretch had one after "snowier" as after "quieter", set side by side inside each mountain's winter and then added up. And the odds that would be said, the mountain's any-time odds times what the word did to them at all five, against always saying the any-time odds (squared miss) | "Say the odds": 1.5 times or more, the whole 95% range above 1, more often after "snowier" in at least five of the six winters, and the squared miss smaller. Else "Not shown" |
| **3. A range of inches** | The middle half of what fell after that word, as a share of the usual, times this mountain's usual for the dates. Against the same range for any stretch: a range costs its width and four times what fell outside it, in whole inches as it would be shown | "Say the range": it costs less with the whole 95% range on that side; it holds at least 40% of stretches, and at least a third after each word (50 is right; whole inches add some in dry stretches, and a range that holds more is only wider than it need be, which its cost already counts); and in at least five of the six winters no more than half of the stretches come out over it, and no more than half under it. All but the last: "Runs off by whole winters". Else "Not shown" |
| **4. Early or late** | Early snow over late, each of its usual, after "leans early" over after "leans late". A winter's level is in both, so it drops out | "Say early or late": 1.5 times or more, the whole 95% range above 1, more than the usual share early after the one and less after the other, and above 1 in at least five of the six winters. Else "Not shown" |

**At a mountain** a detail that passes is left out where its ratio there (1, 2 inside each winter, 4) isn't above 1, "none" included, and where the range holds under 40% there or more than 40% fall over it, or under it.
**On mornings 11 to 14** (early 11 and 12), which is what the box covers when NBM ends on the 10th, all of it is printed again with no words. A detail that passed is shown on those four mornings too, with the numbers made for them, unless there the five together point the wrong way: a ratio not above 1, or a range that holds under 40%.
**"Much snowier" is not read.** On forecasts as good as they say it would have passed 4 times of 60, so a no would mean nothing. Its numbers are printed.

**The sentences,** fixed now. Much quieter: "Much quieter than usual" in the box. Odds: "A 6" morning: about 1 in N. Any time, 1 in M." Range: "X of 10 past stretches after this word brought A to B inches", X being the share it held, rounded; never "half" for any other share. Early or late: "Leans toward" the early or the late dates, never "mostly".
**What it leads to.** A test copy with the details that pass, in a tap on the box first and in the box only where they fit without crowding it, then a card for Aybars. What fails isn't shown, and the reply says which and why. If all fail, the box keeps its one word.

**Beside, no reading.** Each mountain, each winter, and at each mountain the odds said beside what came. The numbers the app would need, made from all six winters: any-time odds, the word's steps, the range's shares, and each mountain's usual morning by date (averages over 61 days and six winters, so no single report can be read from them).
**The gauges first,** in water, with half an inch of water for the 6": no word, and they change nothing here.

**What it can see** (`counts`, `tries`; sixty tries a row on §67's invented reports)

| If the forecasts | "Much quieter" | The odds | The range | Early or late |
|---|---|---|---|---|
| are as good as they say | 37 | 56 | 58 | 59 |
| the same, each winter set 40% high to 40% low at random | 38 | 59 | 58 | 59 |
| know how much and not when (early and late turned about by a coin, ten days of runs at a time) | 37 | 56 | 58 | 0 |
| know only the time of year | 3 | 1 | 0 | 1 |
| the same, winters 40% high to 40% low | 3 | 2 | 0 | 2 |

So "much quieter" can miss when it is true, a third of the time, and the other three are seen if they are there.

**Changed on forecasts and invented reports, before review.** The odds first had to beat the any-time odds with the whole 95% range of the squared miss; true odds then passed only 41 and 29 times of 60, so the ratio took over and the squared miss only has to be smaller. What a range holds first had a most as well as a least; on an invented record whole inches alone took it past that after "quieter".
**Changed after review, before any result:** "leans early" in place of "mostly early"; the range's own rule at a mountain, and what it holds there printed (the reviewer's invented mountain at 30% passed unseen among four at two thirds); the as-it-fell check on "much quieter"; what mornings 11 to 14 need; the odds' rule at a mountain, inside each winter; the sentences.

**Weak spots.** Used data, as said, and four readings at once: by the table's last rows a detail that means nothing gets through 1 to 3 times in 60 each. The usual a training winter is set against has the winter being read in it, one part in five. The five mountains share storms; whole ten-day blocks are redrawn for all five together. The odds count a stretch with one 6" morning and one with three alike. Snowmass stands in for Highlands, where he skis: on 64 of the 92 mornings Highlands reported 6" or more, Snowmass did too (`stakes/`). §67's own: 00z runs, a model's level that changes moves the words, the European is new since May 2026.
**Read Dec 27 2026, once** (df565cc): "Worth a stronger word", "Say the odds", "Say the range" and "Say early or late", none left out at any mountain (`research/backtest.md`, "More than one word in Colorado's box past the end of NBM").
**Built in** `research/far_detail.py` (`counts`, `tries`; `gauges` and `score` refuse without `--reviewed`), on §67's code. Tests: `pipeline/test_far_detail.py`, invented data. **Order of work:** rules and code reviewed on a different model; the gauges; the reports, once, on Aybars's computer; the reading in `research/backtest.md`, checked; one PR.

## 71. Past day 10 at Alta and Jackson, does a stretch lean early or late, and does a word hold when only one ensemble says it? (rules fixed Dec 27 2026, before either was set beside a report there)
**Why.** Which days to ask off is a question for the chases, and there the new app shows a row of inches with one word over it. In Colorado early or late was the clearest of §70's four details. And on the 00z run of Dec 27 Alta's January 7 to 10 is "quieter than usual" on the average of a European at 0.92 of its own usual and an American at 0.44: nobody has read whether a word like that is worth as much. Both were Claude's critic notes of Dec 27, not Aybars's ask. **Gate:** what the new app and the updates say beside the word at Alta and Jackson, next for any trip 10 to 14 mornings out (his windows: `live/season-2026-27.md`). How the app reads waits for his yes; no inches, call or range changes.

**Seen before the rules were fixed.** Used data again: these winters' reports have been read at both places at least six times, last for §69, so **this is no fresh proof.** Known from there: 171, 103 and 45% of the usual fell after the three words at Alta, 159, 104 and 44% at Jackson; the inches came closer to what fell than the word did. **Not seen:** early or late at either place, or the words split by who says them.

**The cases** are §69's: its forecasts and factors, 00z runs of Nov 24 to Mar 23, mornings 10 to 14, its word, its usual; a run counts when all five mornings have a report. **Early or late** is §70's, unchanged: early is mornings 10 and 11, late 12 to 14, each as a share of the models' own usual; "leans early" when early's share is at least 0.4 above late's, "leans late" the reverse. **Both or one:** the word comes from the average of the two ensembles' shares; "both say it" when each is past the word's line (1.25 or 0.75) on its own, "only one" when one is.

**The readings, each place on its own**

| | What | Words |
|---|---|---|
| **1. Early or late** | §70's: early snow over late, each of its usual, after "leans early" over after "leans late". A winter's level is in both, so it drops out | "Say early or late": 1.5 times or more, the whole 95% range above 1, more than the usual share early after the one and less after the other, and above 1 in at least five of the six winters. Else "Not shown" |
| **2. A word only one ensemble says** | Snow after "snowier" over snow after "quieter" on those runs alone, each winter's own level (all its runs) taken out first | "Holds with one": 1.5 times or more, the whole 95% range above 1, and as it fell more than the usual after "snowier" and less after "quieter". Else "Not shown with one" |

**What it leads to,** each place by its own row

| | Then |
|---|---|
| "Say early or late" | A card for Aybars: beside the word, "leans toward" the early or the late dates, as in Colorado's box |
| "Not shown" | No lean is offered there. The reply says that which of those days gets the snow isn't known, though the page has inches for each |
| "Holds with one" | Nothing changes: the word stands whoever says it |
| "Not shown with one" | On that card, or on one of its own: when only one ensemble says "snowier" or "quieter", the note under the word says the two disagree. "About usual" gets no such note; it isn't read here |

**Beside, no reading.** The same two on mornings 11 to 14, what is left when NBM ends on the 10th; if a passed lean points the wrong way there (a ratio not above 1), it is not offered for those four. The ratio when both say the word; how often more than the usual fell; each winter.

**What it can see** (`counts`, `tries`). Alta leans early on 23% of runs and late on 22%, Jackson 16 and 16%. Of the outer words one ensemble alone says 117 of 465 at Alta and 99 of 419 at Jackson, so reading 2 rests on few storms, and its no is weaker than its yes. Sixty tries on §69's invented reports:

| If the forecasts | "Say early or late", Alta / Jackson | "Holds with one", Alta / Jackson |
|---|---|---|
| are as good as they say | 58 / 57 | 46 / 49 |
| the same, winters 40% high to 40% low | 58 / 58 | 46 / 49 |
| know how much and not when (early and late turned about by a coin, ten days of runs at a time) | 4 / 3 | 46 / 49 |
| know only the time of year | 2 / 0 | 5 / 0 |
| the same, winters 40% high to 40% low | 1 / 0 | 5 / 0 |

So a real lean is seen, and a made-up one gets through up to 4 times in 60. One ensemble's word gets through without skill about 1 time in 12 at Alta, and when it is worth something it is missed about 1 time in 5. Forecasts as good as they say bring about 1.7 to 1.8 times as much after a one-ensemble "snowier" as after such a "quieter", and 2.6 to 2.9 times when both say it: one ensemble's word is worth less even then.

**Weak spots.** Used data, as said, and four readings at once. Two places that share storms are not two confirmations. "Leans early" says which part does better against its own usual, not where most of the snow is. The European is new since May 2026, and its usual comes from two winters when read. Alta's report ends at 4 am, Jackson's at 11 am. 00z runs only.
**Read Dec 27 2026, once** (fa2d5c1): "Say early or late" and "Holds with one" at both (`research/backtest.md`, "Alta and Jackson ten to fourteen mornings out: early or late, and a word only one ensemble says").
**Built in** `research/far_lean.py` (`counts`, `tries`; `score` refuses without `--reviewed`), on the code of §§67, 69 and 70; nothing private. Tests: `pipeline/test_far_lean.py`, invented data. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked; one PR.

## 72. Does the avalanche center's 2 km model help in Colorado? (rules fixed Dec 27 2026, before any of its forecasts was set beside a report or a gauge)
**Why.** The Colorado Avalanche Information Center runs its own WRF over Colorado: 2 km, 84 hours, four times a day. Aybars has long thought it could help on Colorado days (Tier 3), which are most ski days here. HRRR stops at 48 h and the RRFS charts at 60, so for the third day out our number is
NBM's with nothing finer beside it. **Gate:** whether that number, or the next morning's, leans on this model next winter, and whether we go on saving it. This winter it moves no number or call. But it is read as it comes in (Aybars, Dec 27: "so we're not just ignoring it wholesale until end of season"): the updates comment on
it, `pipeline/center_read.py` keeps a running count of its misses beside NBM's and HRRR's, and the app sets it beside HRRR and Utah's RRFS for the next morning. Seeing misses on the way costs the Apr 30 answer nothing as long as the members, mornings, averages,
pairs and date here stay as they were fixed before the first one was seen.

**Not blind to.** The 12z run of Dec 27 (dry, 0.2 to 1.1" in 84 h), read for its layout only. The center's own papers (`playbook/sources.md`): low on mornings picked because 4"+ fell, which makes any model look low; 11 mornings of 2016; an older version. `cases/colorado/colorado-2026-03-06.md`: it
drew a snow hole over Summit and Grand counties that didn't happen. §§6, 10 and 11 on HRRR and NBM.

**Members, inches over the report's own 24 h.** **C** = the center's snow column (its water at 15:1 at most, 10:1 near freezing, by the 2016 paper) summed over the hours, times the run's printed total over the sum of its 84 hours, which gives back what hourly rounding dropped; 0 if the hours sum to 0.
**N** = NBM's snow, **H** = HRRR's, both at the resort's point (`research/hrrr_points.json`, `R-`). C is read where the center draws it: 0.5 miles from our point at Steamboat, 0.4 at A-Basin, 0.7 at Copper. **Averages, plain, never fitted:** CN = (C + N) / 2, HN = (H + N) / 2, CHN = the three.

**Mornings.** Reports from Dec 29 2026 (the next morning) and Dec 31 (the third) to Apr 30 2027 at the three Colorado stakes scored on a 5 am clock (`obs.json` `report_mt`): Steamboat's summit, A-Basin, Copper (its hour is Aybars's word, not the resort's). Winter Park is a description until it has one; Aspen Highlands too, set beside Snowmass's report.
Rows where every member of the table and a counted report exist, and at least one member says 3"+. Chosen by forecast, never by what fell.

| Table | Run, the same for every member | Hours | Members |
|---|---|---|---|
| **The third day out** | 12z, two mornings before the 24 h begin | 48 to 72 | C, N |
| **The next morning** | 12z, as the 24 h begin | 0 to 24 | C, N, H |

In daylight time the 24 h run 6 am to 6 am MDT for every member, an hour after the report's: NBM's third day comes in 6-hour blocks. NBM and HRRR stay in NOAA's archive and are fetched then. **C's run is up about 1:30 pm (2:30 in daylight time), NBM's by late morning:** so "the next morning" speaks for the afternoon update only.

**Votes.** §11's, its rule on lost rows included (runs are drawn before incomplete rows are dropped): a storm is a run of mornings in a row on which a member of the table says 3"+ at one of the three; it casts one vote per pair, the majority of its rows that aren't tied, the smaller miss being closer. A pair **passes** with 20+ votes and exact two-sided P under 0.05: 15 of 20, 18 of 24, 21 of 30.
1. **The main question: the third day out, CN against N.** Does adding it to NBM bring the number closer?
2. **The next morning, CN against HN.** Is it a better partner for NBM than HRRR is?

Nothing else gets a reading. Beside them, as descriptions: C against N alone; CHN against HN; each member's mean and median miss; the same on 6"+; by resort; each other start hour (00, 06, 18z) on the third day.

**What it does well and badly, a description for us and the center:**
- **Water, apart from snow.** C's, N's and H's water over the gauge's, all days of 0.1"+ at the gauge or in a member, hours 0 to 24 and 48 to 72: Copper Mountain (0.9 miles from its point) and Grizzly Peak (1 mile from A-Basin's). None is near enough at Steamboat or Winter Park.
- **Its snow for each inch of its water,** beside the stake's own where the stake reports water.
- **Wind, by day (9 am to 4 pm), hours from its 12z run the day before:** the hourly mean at A-Basin's summit (CAABT, 530 ft above its point), with the rank match and the ratio, HRRR's 80 m wind beside. Copper's top and Storm Peak stand 1,300 and 940 ft over its points, so there only the rank match.

**Two early looks, Wed Feb 10 and Wed Mar 10 2027 (Aybars, Dec 27: "What about a mid season check in?"; added before any result was read).** The same days as our own calls' looks, with the updates' own notes on it since December. For each table: every row so far with what fell, each member's inches and miss, and the mean and median miss, rows and storms beside each. No vote, no P, no pass.
They are a first impression, told to Aybars as one, and he may decide something on them ("What we expect", last paragraph). The rules, members, averages and pairs above don't change because of them, and no number of ours does. The saves go on whatever they show, unless Aybars says stop; then there is no Apr 30 read, and the record says why.

**One verdict, Apr 30 2027,** on every storm since the start, the ones already looked at included. Until then the scorer prints counts of rows, storms and lost runs and, for the looks, the misses; no vote and no P. **How likely is an answer?** §11 counted 10 Colorado storms in Nov 1 to Dec 22, at five sites with RRFS in the count, so 20 to 25 by then is hopeful, before ties and lost runs; 24 votes pass 10% of the time if it truly wins 60% of storms, 39% at 70%, 81% at 80%. So "not shown" is the likeliest answer even
to a real, modest gain.

**Outcomes, each a proposal to Aybars.** *What our numbers do:*
- **Pair 1 passes for CN:** the third day's number in Colorado starts from CN, `observed`, one winter. **Pair 2 passes for CN:** it stands beside HRRR in the afternoon's next-morning number. Any other result changes no number.

*Whether we go on saving it; first match wins:*
1. **Either pair passes for CN:** save it again next winter.
2. **Pair 1 passes for N:** stop.
3. **Pair 1 had under 20 votes, or CN took more than half of them:** Aybars picks one more winter, on new storms, or stopping.
4. **The rest** (20+ votes, no pass, CN with half or fewer)**:** stop. Pair 2 passing for HN adds only that HRRR is the better partner the next morning.

Either way the page is written so Aybars can send it to the center.

**What we expect, written Dec 27 2026 from the papers and our own past tests, before any of its storms** (Aybars: "by reading the papers and available documentation we can go into this with some idea understanding and prediction for how this will perform next to our other short range models"). A guess on record, set beside the results at each look; it changes no rule above.

*What it rests on.* **The center's own check** (ISSW 2016 O15.01, Tables 2 and 3; 2 km, 11 snowy days of 2016, 13 places; a test version, before 2 km went live): average miss 2.4" a day ahead, 2.2" at 48 h, 2.8" at 72 h; on places that got 4"+, 1.0" low a day ahead, 1.8" at 48 h, 4.4" at 72 h.
Going from 4 to 2 km changed the average miss by 0.1" at most over all the places (0.3" where 4"+ fell), but caught a canyon's snow the 4 km run missed, and a 101 mph gust near Breckenridge against 84 (measured 97). It turns water into snow at 15:1 when cold, whatever the storm. It runs inside its own 6 km grid; the papers don't name the model that feeds it or say it takes in radar.
**HRRR in Colorado:** NOAA scientists found its winter water 25 to 30% under the snow gauges at 6 to 24 h (Bytheway et al. 2024, two winters); but at our four I-70 gauges this fall it ran 1.7 times the gauges and RRFS 1.55 (§18). **Grid size:** past about 6 km, finer grids add little to Colorado's water (Ikeda et al. 2010, Rasmussen et al. 2011, as cited by later papers).
**Ours:** the morning before, HRRR's typical miss was 2.2" and NBM's 1.9" on days either said 3"+, and adding HRRR to NBM was "Not shown" to help in Colorado, best at Steamboat (§10).

| | We expect | How sure |
|---|---|---|
| **Next morning, inches** | About level with HRRR and a little behind NBM. Averaged with NBM, no better a partner than HRRR, which takes in radar and is NOAA's own work of many people (in the app HRRR's run is also the newer one; in this table both are the 12z) | Fairly: 2 in 3 that its average miss is above NBM's; 1 in 10 that pair 2 passes for CN |
| **Third day out, inches** | Its best chance to help, because nothing else this fine reaches there. It will still be wrong when the storm's track is wrong, which a fine grid can't mend, so averaging with NBM helps a little | 3 in 5 that CN's average miss is under N's; 1 in 6 that pair 1 passes for CN |
| **Cold, light-snow days** | Low, since its snow never gets lighter than 15:1: right on water, short on inches | Likely |
| **Warm, dense days** | High, for the same reason turned around: 15:1 until near freezing | Likely |
| **Steamboat's summit** | Low against the stake, whose top is about 1,000 ft above its point | Likely |
| **Water at Copper and A-Basin** | More than the gauges catch, as HRRR's and RRFS's | More likely than not |
| **Which mountain gets it, in weak flow against the terrain** | Better than NBM at telling neighbors apart. Our own guess: its author expected 2 km to beat his 4 km most there, never tested it, and said nothing of NBM | A guess |
| **Wind on the ridges** | Its strongest suit in the paper; direction as good as HRRR's, and too strong at A-Basin's summit as HRRR is | A guess |

**What is worth putting to Aybars at the Mar 10 look:** with 8 or more storms, an average miss on the third day clearly under NBM's (use it sooner, as a trial?) or twice NBM's (stop?). Nothing follows from a look by itself; he decides, and the Apr 30 verdict grades the models' own numbers either way.

**Weak spots.** One winter, three stakes that share storms. C's hourly snow is rounded to 0.1" and its run total mends the sum, not the hour. Its points sit below the stakes at Steamboat (990 ft) and Copper (530 ft) and above A-Basin's (430 ft), so a miss may be the height, not the model. The hour a row covers isn't stated
on the page; the hour ending then is assumed. The center may change the model without notice: the page has no version. If it does and says so, storms before and after are shown apart.
**Built in** `pipeline/caic_save.py` (the save; reads no report). The scorer is written on invented data and reviewed by Feb 9 (`TODO.md`).

## 73. Do past storms that looked alike, or where a storm's center goes by, bring our own start at Alta closer? (rules fixed Dec 27 2026, before any of our starts here was set beside a report)
**Why.** Two leads say an Alta storm's snow can be told better four days out. §60: the ten past storms that looked most alike beat all storms that size on inches. §61, found after its reading: storms centered at 39N or farther north brought 5 to 8" less than storms that size. Both were measured against the raw size of the storm in one model. Our own start knows more: the temperature, the wind, the corrections. Nobody has asked whether either lead still tells us something our own number doesn't. Size four days out is what decides a chase.
**Gate:** the most likely number at Alta for a storm 4 to 7 mornings out. **Next use:** any storm after New Year's; the logged New Year's calls stay. Nothing changes without Aybars's yes.

**Seen before the rules were fixed.** All of these winters, for §§34 to 71. Both leads come from the same runs and reports used here, against size, so a "yes" is **no fresh proof**; what is new is our start beside them. **Not seen:** any of these starts beside a report on the four mornings, either lead against our start, or either on the runs §60 left out (under 8" of model snow).

**The cases.** §60's runs (five members of the American ensemble, 00z every other day, 21 winters), the four report mornings r+4 to r+7 at the Collins stake, wherever **our start is 12" or more**: a storm someone would think of chasing. All four reports known. This winter stays out until its reads on Apr 30.

**Our start**
- **2020-21 to 2025-26:** the newest version in §51's list (the middle of the 15-day chart's European and American, Utah's lines in warm storms), on those four mornings, its factors made without the winter read.
- **2004-05 to 2018-19:** there is no European and no full American, so a stand-in: the five members' water times Utah's ratio, from the 700 mb temperature and wind §60 saved, fitted to the ratio §46 rebuilt for the same winters (286 runs: off by 0.79, its own spread 2.79). Two levels, 1.95 where the center goes by at 39N or north and 2.19 elsewhere, made on the recent winters' forecasts alone, bring it to our start there: correlation 0.93, 24% apart on storms of 12" or more, and level within 2% on northern, other, warm and colder storms alike.
  *Changed after review, before any report was opened:* one level for all left the older starts about a tenth high on northern storms, where ours already comes down. The center would then have read "Tells more" on something our start knows.

**The two corrections, each tried alone and once**
1. **The look.** §60's ten matches and its storms of the same size, by the same definition, among runs that have a start of ours. What the ten brought for each inch our start gave them, over the same for all storms that size (an inch added to both sides of each, so dry storms can't make a zero). Our start is multiplied by that, to a power from 0 (nothing taken) to 1 (all of it), in steps of 0.05.
2. **The center.** §61's center on the forecast's own average map, which is all we would have on the day. At 39N or farther north our start is multiplied by one number, 0.50 to 1.30 in steps of 0.05; every other storm keeps its start.

The power, or the number, is the one with the smallest average miss **on the other 20 winters.** So that a gain can't be only a start that runs high or low, both sides also get one factor for all storms, fitted the same way, apart for the older and the recent winters: the start with that factor alone is what a correction has to beat.

**Two readings.** Each asks two things of the same storms:
- **Does it tell something our start doesn't?** What fell over our start, all storms of a group added up: where the matches said the most (the top third) over where they said the least (the bottom third); and storms centered south of 39N over those at 39N or north. Each group of winters is first brought to its own level. 1.00 means nothing told. Range: whole winters redrawn 10,000 times, 97.5%, since two things are read.
- **Would using it help?** The average miss on the storms the correction can move: every storm for the look, the northern ones for the center.

| Words | When |
|---|---|
| **Tells more** | the whole range above 1.00; the miss at least 3% smaller, and smaller in more than half of the winters; **and the six recent winters agree,** where the start is really ours: above 1.00 there too, and our start as it is, times each winter's chosen number alone, misses by less than our start |
| **Tells more, too little to use** | the range above 1.00 and the rest not met |
| **Not shown** | anything else |

3% of the miss is about a third of an inch a storm. Less than that isn't worth a step in the method.
*Changed on made-up storms, before any report was opened:* the first draft asked for the whole range of the miss to be clear of 0 over all storms. It found a northern lead of the size §61 saw in 20 tries of 200.

**What each answer does**
- **Tells more:** one proposal to Aybars, a trial at Alta 4 to 7 mornings out, with the number that fits all 21 winters (the power or the multiplier alone, never the factor for all storms) and a dry run on the newest calls; it goes through §51's regrade first and is graded on this winter's saved runs after Apr 30. Both: they are proposed one at a time, the bigger gain first, since the two together weren't tested.
- **Else, the look:** its lead on inches closes in `IMPROVE.md`; with "too little to use" the entry says it does tell something, and how much. How a storm will ski, the use the look has now, is not touched.
- **Else, the center:** the lead closes too, "too little to use" said the same way. With "Not shown", the same line against the model's raw size, on these storms, with the same range, says which kind: whole range above 1.00 there, our start most likely knows it already; not, the lead didn't show on these storms at all.

**Beside it, no reading:** the two groups of winters apart; the reading's first line against raw size; what fell over our start in §61's four bands and where the matches said clearly less, about the same or clearly more.

**What there is and what it can see** (`counts`, `trial`; forecasts only): 651 runs with our start at 12" or more, about 386 storms in 21 winters, less the reports' gaps; 166 of them centered at 39N or north, about 127 storms. Made-up reports on the real starts, 200 tries a row: each storm its own luck (0.6 on the log scale), winters swinging by 0.15.

| What was put in | The look: tells more / too little to use / not shown | The center: the same three |
|---|---|---|
| nothing | 0 / 8 / 192 | 0 / 6 / 194 |
| snow goes with the look, 10% a step of its spread | 0 / 21 / 179 | 0 / 7 / 193 |
| 20% | 12 / 147 / 41 | 0 / 5 / 195 |
| 30% | 123 / 76 / 1 | 0 / 3 / 197 |
| northern storms bring 0.85 of our start | 0 / 12 / 188 | 40 / 92 / 68 |
| 0.75 | 0 / 12 / 188 | 139 / 54 / 7 |
| 0.65 | 0 / 14 / 186 | 195 / 4 / 1 |
| only the stand-in is wrong: 0.85 in the older winters, ours right | 0 / 10 / 190 | 10 / 54 / 136 |

So a false "Tells more" came up in none of 200 tries, and against §61's lead, about a quarter less snow, the test finds something 96 times in 100. If the stand-in alone were off by that much on northern storms, 1 try in 20 would still say "Tells more". The look has to carry a good deal before it is worth using.

**Weak spots.** Fifteen of the 21 winters stand on five members of one model and a level made elsewhere. The matches of a storm come from every other winter, so the winter left out of the fit can still be among another storm's matches; one number is fitted, so that can hardly matter. Runs of one storm share luck; only winters are redrawn. The made-up look is two of the look's own parts, the friendliest case. Four mornings together: a call for two or three isn't tested. Our real call moves off its start for NBM and the experts.
**Built in** `research/look_on_our_start.py`: `counts` and `trial` open no snow report (gauge water is read for the chart's own factors, §41); `score` refuses without `--reviewed`. Tests: `pipeline/test_look_on_our_start.py`, invented storms. **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked. One PR.

## Order
1. Done Dec 15: the archive probe; the Rendezvous Bowl record; the first extraction sample (result and next
   step on `research-data`, `extraction-sample/RESULT.md`); the Hours fill, which mostly failed
   (`hours-fill/RESULT.md`); the harvest candidate list (`harvest/candidates.md`).
2. Next: the backtest's fetch and scoring code (Opus, as a PR) for
   questions 1 to 3, and question 4 once frozen; extraction spec v2 on 30 fresh texts; harvest at 2 a day.
3. Added Dec 15: section 6's HRRR fetch (Opus, as a PR, reusing the Blend fetch's byte-range approach), then
   its scorer; the RRFS pull rides on the same code. After the range test and question 4's scorer.
4. Last week: findings pages, rule-card proposals, prune. Reported at the Jan 10 review.
5. Added Dec 21: §9's big-day diagnosis (design in full review), then its run where `private/` is staged.
6. Added Dec 22: §10's HRRR, NBM and mix comparison (design reviewed first, then the run where `private/` is staged).
7. Added Dec 22: §11's live test of the Utah RRFS beside NBM and HRRR (rules reviewed first, then the build).
8. Done Dec 22: §12's four flow claims (`research/backtest.md`, "Four flow claims"); its proposals wait for Aybars.
9. Done Dec 22: §14's ECMWF against GEFS test (`research/backtest.md`, "ECMWF against GEFS"); its proposal waits for Aybars.
10. Done Dec 22: §15's two more Alta flow claims (`research/backtest.md`, "Two more Alta flow claims").
11. Done Dec 22: §17's test of whether the ensembles warn of big days (`research/backtest.md`, "Do the ensembles warn of big days?"); its proposal waits for Aybars.
12. Done Dec 23: §18's fall reading of RRFS and HRRR water (`research/backtest.md`, "RRFS and HRRR water this fall"); its winter check is due Jan 2 (`TODO.md`).
13. Added Dec 24: §19's list of why Steamboat's summit beats our calls (design reviewed first, then the Dec 22 and 23 reading, then Test 1). Test 1 done Dec 24: not shown (`research/backtest.md`, "Does northwest flow make NBM miss low at Steamboat?"); Test 2 dropped Dec 26 (Aybars).
14. Done Dec 24: §20's backtest of past RRFS snow with Utah's ratio beside HRRR and NBM (`research/backtest.md`, "Past RRFS snow at Utah's ratio"); its one hint goes to the Jan 3 review.
15. Done Dec 24: §21's test of the 15-day snow chart past day 8 (`research/backtest.md`, "The 15-day snow chart past day 8"); merged (PR 220).
16. Done Dec 24: §22's two runs on where an Alta storm total starts (`research/backtest.md`, "Why our European reads twice Utah's at Alta"): the whole season read "closed"; January to April alone reads low, and Aybars took a tenth there (PR 223).
17. Done Dec 24: §23's test of the chart's snow ratio at Alta (`research/backtest.md`, "The 15-day chart's snow ratio at Alta"); 10% off (PR 225).
18. Done Dec 24: §25's climb on the 15-day chart's storm sizes and big-storm odds, 13 changes, none kept (`research/backtest.md`, "Can the 15-day chart's storm sizes and odds be made better?"); 2022-23 and 2025-26 are still unread for that question.
19. Done Dec 25: §26's test of Alta's water in northwest wind on fifteen older winters (`research/backtest.md`, "Does the water run short at Alta in northwest wind?"); its one proposal waits for Aybars.
20. Done Dec 24: §24's search for what Utah's ratio misses at Alta (`research/backtest.md`, "What Utah's snow ratio misses at Alta"); the bend for a run's first 84 hours (PR 229).
21. Done Dec 25: §27 Part 1, the RRFS chart's ratio against ours at Alta (`research/backtest.md`, "The snow ratio inside Utah's RRFS chart, at Alta"); Part 2 is read Apr 30 2027 at the latest.
22. Done Dec 25: §29's test of which day NBM puts a storm's snow on (`research/backtest.md`, "Does NBM put a storm's snow on the right day?"); the boxes stay, with their record in the app's note (PR 234).
23. Done Dec 25: §30's measure of how much snow a warm, wet storm makes at Alta (`research/backtest.md`, "How much snow a warm, wet storm makes at Alta"); a note for the Alta site file, a trial card tried in a dry run and dropped (PR 237).
24. Added Dec 25: §31's rules for the Jan 3 short-range review; read that day (`TODO.md`).
25. Done Dec 26: §32's test of the newest European run against the average of the last three (`research/backtest.md`, "Is the newest European run closer than the average of the last three?"); no rule came of it.
26. Done Dec 25: §35's test of when a storm is good enough to spend a chase on (`research/backtest.md`, "When is a storm good enough to spend a chase on?"); its one proposal waits for Aybars, and question 5 is run again on §34's list.
27. Done Dec 26: §36's test of El Niño, the PDO, the NAO, the PNA, the MJO, the polar vortex and the winter so far against storms past two weeks (`research/backtest.md`, "What very long range signals say about our storms"): El Niño leans dry before March on the I-70 divide and at Steamboat, nothing else passed or leaned; Alta's gauge read a third low from 1986-87 to 2006-07.
28. Done Dec 26: §33's test of the Total snow map's inches at four Colorado resorts (`research/backtest.md`, "Does the Total snow map read low at the Colorado resorts?"); its proposal waits for Aybars.
29. Done Dec 26: §34's measure of a good ski day and which past storms skied best (`research/backtest.md`, "Which past storms skied best, and could we have known?"): the measure holds and the two forecast uses fell short of their bars. The one lead, cold and calm at 4 or 5 days, then passed its test on unread Alta days; a rule card waits for Aybars (`TODO.md`).
30. Done Dec 26: §37's two questions on NOAA's 2000 to 2019 forecasts (`research/backtest.md`, "The good storm passed over for a bigger one"): the near storm or the bigger one behind it "Not decided", holding out on real forecasts "Not shown"; only the caveat on §35's number changes.
31. Done Dec 26: §40's run of §35's chase plans in good ski days (`research/backtest.md`, "Does holding out for a bigger storm get better skiing?"): "Not shown"; knowing how a storm will ski would be worth far more than holding out for size (clearly at Alta, not at Jackson). Whether a forecast can say so waits for the test of §34's lead.
32. Done Dec 26: §39's one try at correcting the Total snow map itself across the West (`research/backtest.md`, "Can the Total snow map itself be corrected across the West?"): missed one mark of 18, so no; plain Kuchera beats plain Utah on this model at all ten resorts. The app went to one plain Kuchera map (PR 259).
33. Done Dec 26: §41's test of where our snow number starts at Alta and Jackson (`research/backtest.md`, "Where our snow number starts"): "Keep today's start" at both; the chart's corrected inches run high in warm storms at Alta (`IMPROVE.md`).
34. Done Dec 26: §40's question 4, the chase plans on the cold-and-calm flag (`research/backtest.md`, "Does holding out for a bigger storm get better skiing?", part 4): ahead at Alta, level at Jackson, on the winters the flag came from. It met the line, so it is offered (part 4, "The offer"); the advice is to leave the sentence as it is, on a check made after the reading: waiting alone, flag ignored, did as well at Alta. That lead was tested next (line 36).
35. Done Dec 26: §42's check of the 15-day chart's ranges at Utah's level (`research/backtest.md`, "The 15-day chart's ranges at Utah's level"): worse at Alta, where they hold as they are; a little better at Jackson, where they run low either way.
36. Done Dec 26: §43's test of whether Alta's early-winter storms ski worse and waiting pays, on 44 winters before 2004-05 (`research/backtest.md`, "Do Alta's early-winter storms ski worse"): "Not decided" (3 points) and "Not there" (waiting until Feb 15 brought 0.3 fewer good days, not clear of 0). No card; the lead is closed.
37. Done Dec 26: §44's check of our own ranges (`research/backtest.md`, "Our own ranges at Alta and Jackson"): about right at Jackson, "Not settled" at Alta (14% over the top), no change; beside it, the odds of a big storm run short except in warm storms (`IMPROVE.md`).
38. Done Dec 26: §45's test of the 15-day chart at Jackson raised to Rendezvous Bowl (`research/backtest.md`, "The 15-day chart at Jackson, raised to Rendezvous Bowl"): use it; our call could start from it too, but for warm storms. The change to the chart waits for Aybars; the call's start is with the thread that owns §§41 and 44.
39. Done Dec 26: §46's check of our odds of a big storm (`research/backtest.md`, "Do our odds of a big storm run short?"): more than luck at Alta, though only with the points five members hide put back; "Not settled" at Jackson. Put forward by the rules, for Aybars's yes: the 15-day chart's start at Alta, a lean with temperature at Jackson.
40. Done Dec 26: §48's replay of 21 winters chase by chase (`research/backtest.md`, "Past winters played chase by chase"): holding out for cold and calm "Not shown" to ski better (+0.38 good days a winter at Alta), but over the line for offering it as a trial; our totals start closer than the plain ensemble average at both places; Claude placed two of ten unnamed storms, none with confidence.
41. Done Dec 26: §49's check of the records behind the rarity tables (`research/backtest.md`, "Is a rarity number skewed by winters when the record was measured differently?"): no reason found to change a mark; short records not cleared.
42. Done Dec 26: §50's test of the GO-day page's wind on six winters of powder mornings (`research/backtest.md`, "Is HRRR's wind on top right on past powder mornings"): right at Winter Park, too strong at Copper and A-Basin, where a daytime factor mends it; on the page since Dec 26 (PR 292).
43. Done Dec 26: §52's test of what is left of a falling storm (`research/backtest.md`, "What is left of a falling storm"): the newest run, not our call less the reports (PR 294).
44. Done Dec 26: §53's test of the storm maps' wind on six winters of storms at the six Colorado mountains (`research/backtest.md`, "Is HRRR's wind on top right for the storm maps"): too strong at A-Basin and Highlands, southwest wind turned wrong at Copper and Steamboat; mended on the maps since Dec 26 (PR 298). Alta, Snowbird and Jackson stay on Jan 25.
45. Done Dec 26: §51's regrade of past storms on each version of our method (`research/backtest.md`, "Past storms on each version of our method"): at Alta the tenth from January "Closer on past storms", the 15-day chart's start "No clear difference"; one number for Jackson in all of them. No change; this winter's storms join after the Apr 30 reads (`TODO.md`).
46. Done Dec 26: §54's test of the app's word for a ski day with new snow counted (`research/backtest.md`, "The app's word for a ski day, once new snow counts"): "a matter of taste", with "great" the one word past accounts bear out; Aybars took it.
47. Done Dec 26: §55's test of the storm maps' wind at Alta, Snowbird and Jackson on six winters of storms (`research/backtest.md`, "The same at Alta, Snowbird and Jackson"): it stands at all three, and strength goes to "good" at Alta and Jackson.
48. Done Dec 26: §56's comparison of our own snow, from the model's files, with Utah's charts (`research/backtest.md`, "Our own snow from the model's files, beside Utah's charts"): "Can stand in for Utah's chart" at Alta and Jackson, on 7 to 10 storms of one fall. Before a trial at an update near 1:20 pm goes to Aybars, its number has to be checked or fitted on `direct_ens.py`'s own totals.
49. Done Dec 26: §57's test of how early or late HRRR turns the wind at the six Colorado mountains (`research/backtest.md`, "Does HRRR turn the wind early or late at the Colorado mountains?"): "No lean seen", the page's three hours hold, and HRRR had 41% of the measured turns within 3 hours. The maps' text says so since Dec 26.
50. Done Dec 26: §58's test of measured summit wind for the hours of a storm already past (`research/backtest.md`, "Should the storm maps use measured wind for hours already past?"): "No use" for the side, 85% of hours right against HRRR's 87%, so the maps stay; one lead, the measured speed alone, is in `IMPROVE.md`.
51. Done Dec 26: §59's test of the measured speed alone on nights §58 never read (`research/backtest.md`, "After a storm, does the wind speed measured on top find loaded slopes HRRR misses?"): "Finds them" in Colorado, by a little, and "No use" at Alta and Snowbird. On the page itself the gain hardly reached the plan's words, so it was put to Aybars with the advice to leave the maps as they are.
52. Done Dec 27: §60's test of past storms that looked like a coming one (`research/backtest.md`, "Do past storms that looked like this one say how it will go?"): "The look helps" on both readings at Alta, of use for how a storm will ski; the snow is a small lead, next to be set against our own start. Its proposal waits for Aybars.
53. Done Dec 27: §61's test of whether storms that fizzle at Alta passed too far south (`research/backtest.md`, "When a storm fizzles at Alta"): "Not shown" at the line set before; two leads found afterward are in `IMPROVE.md`.
54. Done Dec 27: §62's test of the same at Jackson's smaller storms and in Colorado (`research/backtest.md`, "Do lookalikes work at Jackson's smaller storms, and in Colorado?"): "Not shown" at Jackson, "The look helps" in Colorado on both readings, too little to use; the advice is to keep it out of Colorado's updates.
55. Done Dec 27: §63's test of Alta against staying in Colorado (`research/backtest.md`, "Alta or stay in Colorado"): the dots "Too narrow" in Colorado and, pulled apart, "Nothing shown beyond the two numbers"; the comparison "Not shown to pick better than always going". The chart is dropped; one sentence with the past count is proposed to Aybars.
56. Done Dec 27: §64's check of Colorado's good ski day against skiers' words (`research/backtest.md`, "Does our Colorado "good ski day" match how days there skied?"): "Leans the right way, too weak to use", 62% against a bar of 65, with a wind check that said no once in 696 fresh days at Winter Park and Copper. Measured wind on top, looked at once after it: "Nothing to go on", 47% of pairs, dropped. So Alta and Colorado are not compared in good days.
57. Done Dec 27: §66's test of inches past the end of NBM in Colorado (`research/backtest.md`, "Colorado on the 15-day chart"): "Show it" at four, "Leave it out" at Winter Park. Set aside the same morning, because a whole winter's level swings.
58. Done Dec 27: §67's test of words in their place (`research/backtest.md`, "Colorado past the end of NBM in words"): they hold at all five, so they are put to Aybars; Alta and Jackson past day 10 are next (`IMPROVE.md`).
59. Done Dec 27: §68's look back at late lift openings at Snowbird (`research/backtest.md`, "Which lifts open late on a storm day"): Mineral Basin and Baldy "Worth saying as likely" with 6" or more and wind, others a maybe or less; two or three days out a maybe. No record found for Colorado or Jackson. Its one sentence waits for Aybars.
60. Done Dec 27: §70's test of more detail in Colorado's box past the end of NBM (`research/backtest.md`, "More than one word in Colorado's box past the end of NBM"): "much quieter", the odds of a 6" morning, a range from the five mountains' past reports, early or late, all four hold at all five, so they are put to Aybars.
61. Done Dec 27: §71's test of early or late, and of a word only one ensemble says, past day 10 at Alta and Jackson (`research/backtest.md`, "…: early or late, and a word only one ensemble says"): both hold at both, Jackson's lean narrowly. The lean goes in the new app at both (Aybars, Dec 27, card); the word stays as it is.
62. Done Dec 27: §73's test of lookalikes and a storm's center against our own start at Alta (`research/backtest.md`, "Do lookalikes, or where a storm's center goes, bring our own start at Alta closer?"): "Tells more, too little to use" and "Not shown". No change.
63. Done Dec 28: §77's test of a read of the weather setup, jet, deep moist wind and stability, against our number (`research/backtest.md`, "Does a forecaster's read of the weather setup say when our number will be beaten?"): "Not shown" at Alta and Jackson. No change; an update explains the setup and takes neither the over nor the under because of these three.
64. Done Dec 29: §89's test of a model trained on every western gauge (`research/backtest.md`, "Can a model trained on every mountain gauge in the West bring forecast water closer?"): "Tie" at known gauges days 3 to 5, "Dud" at days 1 to 2 and at new places. Nothing runs beside our number; next look when ECMWF's AI ensemble has two winters (May 2027), with its own rules.
65. Done Dec 29: §90's test of AI forecasts beside ECMWF and GEFS (`research/backtest.md`, "Do AI forecasts bring mountain water closer, 3 to 5 days out?"): 40% GraphCast is "Small but real" at days 3 to 5 (3.9% closer, squared 7.2%, three of three winters), "Dud" at days 1 and 2; learning when to trust which: nothing shown. Nothing live; §90's spring check comes in May 2027, with AIFS as the main one.
66. Done Dec 29: §91's test of HRRR beside NBM at every western gauge (`research/backtest.md`, "Does HRRR bring the next day's mountain water closer than NBM, at every western gauge?"): the evening before, half of each is "Dud", and so is adding GraphCast and ECMWF with GEFS (big misses 10% smaller, the usual miss 1%). Nothing live, no follow-up for the next day.

## 74. Which 24 hours do Winter Park's, Snowmass's and Highlands' morning numbers cover? (rules fixed Dec 27 2026, before any past report there was set beside an hourly gauge)
Aybars, Dec 27 2026: "Can you do some research here and check yourself? We might be able to look back in time and make some educated guesses".
Two readings are open: the 24 hours to about 5 am, or only what fell since the stake was cleared at 4 pm. Section 6 says no clock is chosen by its fit to the
forecasts, and that stands: **no forecast of ours or of any model is read here.** Only reports and rain-and-snow gauges.
Seen before these rules: this December's reports beside the resort's own hourly boards at Snowmass and Highlands (12 mornings), and what the resorts, OpenSnow and
the Aspen Times say. Not seen: any past winter.

**Data.** Reported mornings, Nov 20 to Apr 15, winters 2020-21 to 2025-26, days OpenSnow marks as estimated left out (`private/`, never printed by day).
Hourly PREC of the nearest SNOTEL gauges (AWDB; their clock is PST all year, turned into Mountain wall time), a day dropped where fewer than two gauges are whole:
Winter Park 335, 1186, 970; Snowmass and Highlands 669, 737, 1101, 542; and five resorts whose 24 hours are stated: Copper 415, 485, 531; Arapahoe Basin
505, 602, 935; Steamboat 825, 709, 457; Alta 766, 366, 628; Jackson 689, 1082. A gauge's running total is made never to fall (the highest so far), then the gauges are averaged.
**Test 1, is daytime snow counted?** Report = a + b1 x NIGHT (4 pm to 5 am) + b2 x DAY (5 am to 4 pm the day before) + b3 x OLD (the 24 h before that). OLD is counted by no
one, so b3/b1 shows how much late catch and noise alone give. Share of daytime snow counted: q = (b2 - b3)/b1 at the resort, over the median of the same at the five known resorts.
About 1 = 24 hours; about 0 = since 4 pm. 95% interval by redrawing whole weeks, 1,000 times, the known resorts redrawn too.
*Reading:* "24 hours" if the interval lies above 0.5, "since 4 pm" if below, else "not settled".
*Check of the method, first:* at each known resort q against the other four must cover 1; and with the report there cut to its night share (report x NIGHT/(NIGHT + DAY)) it must fall below 0.5. If three
or more of the five fail either, nothing is read.
**Test 2, when does the day end?** The correlation of the report with the gauges' 24 h ending at each hour from midnight to noon. The best hour, less the known resorts' best hour less their stated
one (their median), with the same redraws. A description, to the nearest couple of hours at most.
**Also shown:** each winter's q by itself, since a habit can change; and this winter's reports beside the 5 am readings of the stake that OpenSnow's forecaster posts for Winter Park.
**What may follow.** Nothing by itself. A clock entered from this is an inferred one, marked so, and needs Aybars's yes: on Dec 17 2026 he chose that a resort with no stated time stays a description.
Snowmass's and Highlands' gauges are 20 to 31 km away, so a "not settled" there says little.
**Changed after the first run (Dec 27 2026).** The first run passed the method check (5 of 5) and read Winter Park as 24 hours, 0.95 [0.73, 1.29], the day ending near 5 am [4, 6]. Snowmass and
Highlands came out as nonsense (10 and 11), because "the highest so far" locks in a false reading: gauge 737 jumped 37" in one hour on Dec 22 2022 and fell back, and many midnight
values are out of line with the hours on both sides. So, at every gauge alike and before the second run: an hour is left out if it reads more than 0.15" over the median of the next 7 days, or more than 0.3" under the
median of the last 7. Nothing else changed.

## 75. Does reading a storm's temperature right mend the warm storms at Alta? (rules fixed Dec 28 2026, before the new version was set beside a report)
**Why.** Aybars, Dec 28 2026, on what to do next: "I would say number one, fixing that known to miss pattern on the snow totals for both Alta and Jackson". At Alta the pattern is warm storms: our start called about a fifth more than fell.
**Gate:** the number our Alta storm call starts from. **Next use:** totals first due from January 4 2027 on, when the 15-day chart's start goes live there.

**Seen before these rules** (so none of it can count as new)
- §51's table, six winters: in warm storms `m14` added up to 1.22 times what fell and `m13` to 1.10; 1.16 and 1.03 from January 1 to April 10, 1.34 and 1.24 in November and December. `m14` missed them by 0.28" more than `m13` (-0.12 to +0.68).
- §41 by temperature: the chart's start came to 1.04 of what fell from -9 to -7 C, 1.32 from -7 to -5 and 1.98 above; today's to 0.85, 1.04 and 1.40.
- §46, "How it would run live": with the temperature read back 7% of calls counted as warm, 13% by the model's own, and the average miss was 7.33" against 7.29". **So the first reading below has been seen in part,** on most of the same calls.
- §46, after its result: on 15 older winters Utah's middle came to 0.96 of what fell in warm storms, 0.80 over all, made from five members (see "Five members" below: that 0.96 reads high).

**The cause, from forecasts alone.** The rule is right on paper: the card says a storm at -7 C or warmer, 400 m above the stake, keeps the old start. But the chart's saved runs held no temperature, so `fam_total.py` read it back from the chart's snow ratio with one straight line (`app_radar.FIT`), and near -7 C that comes out too cold.
- *The line leaves out the wind.* Utah's ratio falls with wind as well as warmth. Worked out at a true -7 C (`warm_line.py`, `arithmetic`): right in a wind of 14 m/s 400 m above the stake, 0.6 C too cold at 12, 1.1 at 10, 1.7 at 8.
- *It leans to the middle,* as a fitted line does: a degree of ratio is worth 1.58 C in Utah's own formula and 1.27 in the line.
- *On the 3,965 past totals of 6"+ at Alta:*

| The model's own temperature | Totals | Read back less that | Read as warm |
|---|---|---|---|
| under -13 C | 735 | +0.5 C | 0% |
| -13 to -11 | 714 | -0.2 | 0% |
| -11 to -9 | 1,076 | -0.5 | 0% |
| -9 to -7 | 885 | -0.8 | 2% |
| **-7 to -5** | 387 | **-1.0** | **37%** |
| -5 and up | 168 | -1.0 | 98% |

- So 248 of the 555 warm totals passed for colder ones, 245 of them got the chart's number (the other 3 fall outside the chart's months), and 17 others were read as warm.
- *Those are past forecasts,* where the model's own temperature is itself a stand-in. Live, the two newest runs read back 0.5 C too cold from -9 to -7 C. From -7 to -5 it was right on the 18z of December 27, a windy storm, and 0.8 too cold on three 6-hour steps of the American 00z. So the size of the gap live is not settled; that it leans cold in all but strong wind follows from the arithmetic.
- **It is a mistake in how a rule is carried out, not a new rule.** From January 4 a new idea waits for the monthly date, a mistake is mended the same day (`pipeline/REVIEW.md`).

**The mend, `own`** (live since Dec 27 2026 as `m21`, its name in `VERSIONS` now)**:** `m14` with the model's own temperature in place of the one read back. The line stays at -7 C, the card's own. No other line is tried: this data has been read by temperature too often to pick one on it.
- *In the regrade* (`research/regrade.py`, a new line in `VERSIONS`) the temperature is the past forecasts' stand-in (§41: made from the heights of pressure levels, off by 0.6 to 0.9 C itself), weighed as the live command weighs it: each family's average member, by the chart's water. The kinds of storm in the tables stay cut as §51 cuts them, by all members alike (0.06 C apart on average, another side of the line on 19 of 3,965 totals).
- *Live,* `app_radar.py` saves the temperature it makes the snow at (`crest`: tenths of a degree for each 6 hours, all members weighed by their water), `keep_runs.py` keeps it with the run, and `fam_total.py` uses it. A run saved without it is still read back, and the line printed says which it was.

**A gentler line, `fade`:** the same temperature, and the chart's part of the number goes in a straight line from all of it at -8 C to none at -6 C, the rest being `m13`'s, so that a storm near the line can't jump. A chart under 5" or missing: `m13`, as now.

**Readings, fixed in advance**
1. **`own` against `m14`,** by §51's words on all totals of 6"+. Since it mends a mistake, it is **put to Aybars** unless it reads "Worse on past storms" or its average miss on the totals it changes is larger than `m14`'s there. (The second covers the first.) "No clear difference" is the likely word: it changes 258 totals of 36 storms, 243 of them down, 14.3" to 11.9" on average.
2. **`fade` in place of `own`** only if all three hold: between runs a day apart, for the same mornings, on storms where either run is from -9 to -5 C, the 90th percentile of how far our number moves is at least 20% smaller; its average miss is at most 0.5% larger on all totals; and at most 1% larger from -9 to -5 C.
3. **At which level did warm storms come in, on winters the line wasn't chosen on?** Warm storms (-7 C or warmer) on §46's 15 older winters at Alta, calls of 6"+ first due 4 to 8 mornings out: does today's start miss by less than the chart's middle would? **"Older warm storms came in nearer today's start"** if it does on average and in more than half of the winters; otherwise "Older warm storms came in no nearer today's start", and then the proposal says so first, and that the mend carries out a rule whose reason is in doubt. It doesn't change reading 1.
   - *It says nothing for the line itself.* A chart that read high at every temperature would pass too, and §46 found that on these winters its stand-in missed by more over all storms (7.62" against 7.18").
   - Nov-Dec and January 1 to April 10 are printed apart, with no word. This is where the mend can't help: before January `m13` is only Utah's middle, and it ran 1.24 of what fell in warm storms already.
   - *Five members.* The older winters have five members of the American, not two whole ensembles, and no chart. In the recent winters' warm storms today's start is 0.91 of what the same five members give (0.75 in November and December), and the chart's middle 1.15 (1.06). So both numbers get a stand-in: the five members' start times those shares, from forecasts alone. Taking the five members' start for today's, as first planned, would have set today's start a tenth to a third too high and tilted the answer.
   - What it can show is the level warm storms came in at, not whether the chart tells a big warm storm from a small one better.

**Reading 2 is already answered, on forecasts alone** (Dec 28, `warm_line.py counts`): near the line the 90th percentile goes from 6.0" to 5.8", 4% smaller where 20% was asked. Most of a day's change is the forecast itself changing. **`fade` is out,** its miss isn't read, and it is no version in the regrade.

| Runs a day apart, same mornings (3,208 pairs) | `m14` | `own` | `fade` |
|---|---|---|---|
| Change sides of the line | 3.0% | 5.0% | no line |
| Then our number moves, median / nine in ten under | 4.1 / 9.9" | 3.2 / 8.2" | |
| All pairs, median / nine in ten under | 2.3 / 6.0" | 2.3 / 5.9" | 2.3 / 5.8" |
| Near the line (1,181 pairs) | 2.4 / 6.1" | 2.3 / 6.0" | 2.3 / 5.8" |

So the mend makes a storm change sides more often, since more storms sit near the line than the read-back showed, and moves the number less when it does.

**What the readings can see** (`trial`: invented reports, storm scatter 0.6 on the log scale, 1,000 tries a cell, whole winters swinging by 0 or 0.2)

| | Winters swing | The older rule right | The mend right | Neither closer |
|---|---|---|---|---|
| Reading 1: put to Aybars | 0 | 15% | 86% | 44% |
| | 0.2 | 21% | 81% | 46% |
| §51's word on `own` against `m14`, Worse / Closer | 0 | 19% / 0% | 0% / 18% | 3% / 3% |
| | 0.2 | 17% / 1% | 1% / 17% | 5% / 4% |

| | Winters swing | Today's start right | The chart right | Neither closer |
|---|---|---|---|---|
| Reading 3: "nearer" (281 calls, 69 storms, 15 winters) | 0 | 86% | 4% | 31% |
| | 0.2 | 77% | 7% | 34% |

**The regrade's table gets a column, for every version:** "Reports above it (half is right)", the share of reports over the number. "Forecast over what fell" adds up inches, and a few very big storms, which no single number can call, carry that sum: with scatter like ours a number half the reports beat adds up to about 0.84 of what fell. So under 1 isn't a miss by itself, and `m14`'s 0.96 over all storms needn't mean it runs a little low.

**What it can't say**
- The warm storms, the line and the chart's start were all found on these six winters. Closer on them flatters.
- It mends the part of the warm lean that the chart's number brings. What `m13` itself has too much of in warm storms, mostly before January, stays.
- Nothing on Jackson: its number has no temperature in it (§§45 and 46). Its temperature is saved beside Alta's from now on, for the April 30 grade.
- The next morning's number and everything under 3 mornings out don't use this start.

**What may follow.** *Put to Aybars:* one card with the number before and after on the newest runs, the regrade's lines, what it costs (a storm changes sides between runs more often) and what stays wrong. *Not put forward:* `fam_total.py` keeps reading the temperature back, and only the saving of it goes in, which changes no number and gives April 30 both ways to grade. With his yes the version takes the next free `m` number in `pipeline/SCAN.md`, in `VERSIONS` and in `pipeline/SCAN-NOTES.md`, all in the commit that brings it live. The April 30 grade of the chart's start (`TODO.md`) then reads the rule both ways: as it ran, and with the temperature read back throughout.

**Changed after the first review, before any result** (Dec 28; a reviewer on another model): `own` weighed all members alike, and now weighs as the live command does (258 totals changed, not 273); reading 3's words claimed the line holds, more than it tests; "1 C too cold" is said of past forecasts only; what happens on "Not put forward" is written down.

**Built in** `research/regrade.py` (`own`, the column), `research/warm_line.py` (`counts` and `trial` open no report; `run` refuses without `--reviewed`), and the live side in `pipeline/app_radar.py`, `keep_runs.py`, `fam_total.py`. Tests: `test_warm_line.py`, `test_regrade.py`, `test_app_radar.py`, `test_keep_runs.py`, `test_fam_total.py`, invented data. `test_regrade.py` ties the live command to `own` on runs that hold their temperature and to `m14` on those that don't.
**Read Dec 28 2026, once** (ceab50f): "Put to Aybars" (4.75" against 5.31" on the totals it changes), `fade` out, "Older warm storms came in nearer today's start" (`research/backtest.md`, "Does reading a storm's temperature right mend the warm storms at Alta?").
**Order of work:** (1) these rules, the code and its tests; (2) review by another model, before any result; (3) one run each of `regrade.py run` and `warm_line.py run` (`our-start/regrade.md` and `warm-line.md` on `research-data`); (4) the reading in `research/backtest.md`; (5) the card.

## 76. Does our snow number miss in a steady way at the Colorado resorts? (rules fixed Dec 27 2026 and mended Dec 28 after three reviews, before any of these forecasts was set beside a report)
**Why (Aybars, Dec 27):** "fixing that known to miss pattern on the snow totals for both Alta and Jackson, but analyzing if there's any patterns like that we've missed for Colorado resorts as well. That is a super high priority." Alta's and Jackson's showed up only when past storms were regraded (§51), and that never covered Colorado.
**Gate:** the most likely number at Steamboat, Winter Park, Copper, A-Basin and Snowmass, and the named reasons to move off it. **Next use:** the storm of January 2 to 4. Nothing goes live from this: a changed number needs Aybars's yes, and a rebuilt start its regrade (`pipeline/REVIEW.md`).

**What is tested: the number a call starts from, in three stretches**

| | Number | Winters | Stands in for |
|---|---|---|---|
| **A. The next morning** | NBM, 12z run of the day before, hourly, at the resort's own point (Steamboat, Winter Park, Copper, A-Basin, Snowmass, Highlands). At Steamboat, A-Basin and Copper the plain average of it and HRRR's 12z run | 4, 2022-23 on | the start of `three_way.py` (no past Utah RRFS chart), NBM alone at the others |
| **B. Two to four mornings out** | NBM, 06z run, a morning at a time, at the points it was saved at (Winter Park, Copper and A-Basin 6 to 8 km off the resort) | 4, 2022-23 on; the 2 before a description | NBM on later days |
| **C. Three to eight mornings out** | the middle of the European and the American average, 00z, each member's water times Utah's ratio, at the level of Utah's own charts (measured on this fall's charts, forecasts only, as §41) | 6, 2020-21 on | the ensembles' one number of `fam_total.py` |

Highlands' report is also read against Snowmass's number in B and C, since the updates name Highlands for skiing off that number.
- **Reports:** the resorts' own morning numbers (private file), estimated mornings out, 5 am to 5 am. Steamboat's is mid-mountain, so nothing here speaks for its summit, which is what we forecast. Copper's hour is from Aybars, Highlands' is unconfirmed, Winter Park's and Snowmass's are inferred (§74; Snowmass's best guess is about 6 am).
- **A morning counts from 1" forecast.** It is picked by the forecast, never by what fell.
- **Read before on these winters:** NBM's level by size at the five (§9), NBM in northwest wind at Steamboat (§19, "Not shown") and Winter Park (§12, too thin), the ensembles' level at all five (§§63, 66). **Not read:** any of it by temperature, wind strength or part of the winter, or by wind elsewhere.

**1. The level: is the number itself right?** At each resort and stretch, and all together, on the size live calls use: single mornings said as 2" or more in A and B, totals of 2 and 3 mornings said as 3" or more in C. The share of reports above the number in whole inches, a tie counting half. The number is meant as the middle outcome, so half is right. Inches fallen over inches said are printed beside it and decide nothing: snow is skewed, so a well-placed middle adds up to less than what fell (about 0.84 at a scatter of 0.6).
- **"Runs low":** 60% or more above, the whole 95% range over 50%, and every winter but one on that side (every one of four). **"Runs high":** the same the other way. **"About right":** the range inside 40 to 60%. Else **"Not settled"**.
- **By size and by days ahead,** the same words: 2", 3 to 5", 6"+ in A and B; 3 to 5", 6 to 11", 12"+ in C; 2, 3, 4 mornings out in B; first due 3 to 4, 5 to 6, 7 to 8 mornings out in C. Said and came at 6" (and 12" in C) beside.

**2. The slices: does it miss more in some setup?** Nine, all known when the forecast is made:
- **Six by weather:** the coldest and the mildest third of the resort's forecast mornings; the windiest third; wind from the west side (180 to 350 degrees, about nine snowy mornings in ten) split in thirds, the **southwest side** (about 248 and under) and the **northwest side** (about 267 and over); and the east side. All from one forecast, the American control run's 700 mb over the report's 24 hours (`storm-ski/gefs.csv.gz`, every other day, so the newest run of that date or the day before). Temperature from the nearest of three points; **wind from the Steamboat point for every resort**, since at Winter Park and Copper 700 mb is in the model's ground and hardly moves. A *forecast* on purpose: sorting by the weather that came would sort by whether the storm came.
- **Three by date:** November and December, January and February, March and April.
- **The index:** what fell in the slice over what would have fallen had the number missed there as on the resort's *other* mornings of that size, that winter. 1.00: the setup makes no difference. Taking the winter's own level out matters, since it swings by half from one winter to the next in Colorado (§66).
- Read at each resort and at all together. **One list a stretch.**

| Word | When |
|---|---|
| **Steady miss** | the index is 1.15 or more, or 0.87 or less; every winter but one goes that way (every one of four; a winter with fewer than 3 such mornings has no vote); and one this far off *anywhere on the stretch's list* comes up by chance under 1 time in 40 |
| **Lead** | the same, but only the slice alone is under 1 in 20. The page says how many leads a page of nothing holds, so a list no longer than that is a list of nothing |
| **Not shown** | the rest |

- **Chance:** each winter's weather and dates are turned round against its snow by a random number of mornings, 2,000 times, all slices, resorts and leads together, so storms and spells keep their length and only the tie between them is broken.
- **Why 1 in 40:** the turned weather is a little too kind. On invented reports with nothing in them, 1 in 20 gave a steady miss on 11% of pages, 1 in 40 on 6% (A, 400 tries), 5% (B, 160) and none (C, 60).
- **Alta's pattern, asked by itself:** the other thread found, before our read, that Alta's and Jackson's mild storms bring about 0.7 of what their cold ones do for each inch we say (§75), and that wind and the rest showed nothing. So here the mildest third beside the coldest, the same way: **"Alta's pattern"** if it is 0.87 or less at all of them together, the winters agree, and one this low comes up by chance under 1 time in 20. It then goes on as a steady miss does, checked as itself (mild beside cold), its fix tried on the mild mornings. A resort that shows it when all together don't is a Lead: with nothing there, all together show it on 2% of pages, some resort on 14%. A drift through the winter can pass for it, so January and February alone stand beside.

**3. Checking a level that is off, a Steady miss, a Lead or Alta's pattern.** All are printed; none is skipped because another failed.
1. **Another forecast,** on its own mornings of that size: HRRR and the American ensemble in A, the American in B and C; NBM, the European and NBM's two older winters beside them. HRRR and the American ensemble haven't changed since those winters. NBM went to v5 in May 2026 and the European changed the same month, so a miss neither of the unchanged ones shows (1.10 or more, 0.91 or less; for a level 55% above or more, 45% or less) **"may be the old version's"**. HRRR is half of A's number at three resorts and the American half of C's, so this tells which version has the miss; it is no second proof.
2. **Winters never read for this:** 15 older ones, 2004-05 to 2018-19, the same control run's water at Steamboat, Winter Park and Copper against the gauge by each (Tower, Berthoud Summit, Copper Mountain), 2 to 4 mornings out beside A and B, 3 to 8 beside C, sorted the same way (weather slices only). **"Holds in older winters"** if it goes the same way with chance under 1 in 20 one-sided; **"Goes the other way"**; else **"Can't tell"**. Water, one model: it can back a miss in water, not one in how fluffy the snow is. **A Lead that holds there counts as a Steady miss:** those winters share nothing with these.
3. **Water or snow?** (C) The same index for gauge water over forecast water, and for the report over gauge water times Utah's ratio, where a gauge is close (Steamboat, Winter Park, Copper, A-Basin by Grizzly Peak). It says where the miss sits and decides nothing.

**4. Would a fix help?** One factor, the one that brings the average miss lowest, made without the winter it is tried on. **"Helps":** the average miss gets smaller, in more than half the winters, and by more than the resort's own one factor makes it (for a slice, a size or days ahead). It asks no second proof, since the miss had to pass its own test first: with storms this scattered, mending even a true 1.4 takes only about 1 to 5% off the average miss, so a stricter bar would throw every fix away. The page gives the size and its range.

**5. What the fixes would have done** (written Dec 28 *after* the read, before any of this was worked out: the code that holds these rules was committed first, this text just after; `research/colorado_regrade.py`). Same past mornings, three versions side by side at each resort: **the number as it is**; **one factor a resort**; **by setup**, the setups that came out the same way in at least two of the three stretches: Steamboat in thirds of temperature; Winter Park and A-Basin on windy mornings and the others; an east-side wind by itself at every resort in B and C. A factor is inches fallen over inches said in that setup in the *other* winters, held toward 1 by 20" (a sum, not a median, so that big days keep their size).
- Read: the average miss and its change (95%, blocks redrawn); the share of reports above the number; inches fallen over said; 6"+ said, came, both, and **the share right** (both, over mornings where either was), 12"+ too on C's totals of 2 and 3 mornings.
- **"Better":** the average miss is smaller with the whole range on that side, and the share right at 6"+ is no lower. **"Worse"** the other way round. Else **"No clear difference"**. By setup has to beat one factor a resort as well to be worth its trouble.
- It is kind to itself: the setups were picked on these winters. Its size is a ceiling.
- **The proposal by itself** (added after the first working-out, before it was scored): the round figures an update would use, and nothing else mended. An east-side wind counts half at Winter Park, Copper and A-Basin (B and C) and 0.6 at Highlands (C); Steamboat's mildest third counts 0.75 (C). Read on the mornings it touches, winter by winter.
- A forecast without weather goes by the resort's one factor. In C's totals a ninth morning out keeps the plain number.
- **After the last review** (Dec 27 2026, late evening MT; written before 0.6 was scored anywhere): the proposal shrinks to **Winter Park, two to eight mornings out**. It is the one place where the east side is a Steady miss in B and in C, holds in older winters, makes no winter worse, and leaves the share right at 6"+ no lower on the mornings touched, which is the reason that turned down Steamboat's cut. Copper, A-Basin and Highlands become a named reason to lean low, with no factor. The older winters say less snow but not half (0.66, 0.78), so 0.6 is scored once beside 0.5, on the same mornings. **0.6 is taken, unless 0.5 misses by less with the whole 95% range on that side in both stretches.**
- **One run, or the average?** (Dec 27 2026, 11 pm MT; written before any average wind was set beside a report.) The east side was tested on the American *control* run, one of 31. On the newest runs that one has a north to north-northeast wind for January 3 and 4 while the 31 on average have west to northwest, and it changed sides several times in three days. So the ensemble's own average wind (NOAA's `geavg`, same runs, same hours, same average over the report's day) is read for the same past Winter Park mornings, B and C (`research/colorado_wind.py`), and they are split in four: both east, only the control, only the average, neither. For each: fell over said, the average miss at the full number and at half, winter by winter. **The cut goes on a morning kind only if half misses by less there in C with the whole 95% range on that side, and in more than half its winters;** B is printed beside and decides nothing (too few). If only "both east" passes, the cut needs both. If "only the control" passes, the control is enough, as approved. Beside, described only: the control's east side in three parts, north (350 to 45 degrees), east (45 to 135), south (135 to 180), since January's is north.
- **After the second round** (written after the reads above): the half goes on the ensembles' number only, three to eight mornings out, since B's was measured at Berthoud Pass and today's NBM is read at the resort. All three kinds of east morning passed the rule above. It had left out the share right at 6"+, which part 5 holds every other cut to: where only the control is east that falls from 26 to 20%. So the cut goes where the average is east (both, or only the average), and the control alone is a named reason to lean low.

**What it leads to**

| | What follows |
|---|---|
| Steady miss, Alta's pattern, a Lead that holds in older winters, or a level off, that **helps**, and that an unchanged forecast shows too | put to Aybars with its size, the storms behind it and a test copy on this winter's newest forecasts |
| The same, "may be the old version's" | a check on this winter's rows in the Apr 30 2027 reads; no change now |
| Any of them that goes the other way in older winters | told, not proposed |
| Steady miss that a fix doesn't help | a named reason in the setup read (the thread that writes it), never a multiplier |
| Lead | told as a lead, and only with the number chance gives beside it |
| Nothing | said plainly: Colorado has no pattern like Alta's that these winters can show, and how big a one could still hide |

**What it can see** (`tries`, invented reports on the real forecasts and mornings, 40 tries a cell and 120 where nothing is there; worked out before any read, written in here after it, see the findings). "Found" is a Steady miss or a Lead.

| | A | B | C |
|---|---|---|---|
| Nothing there: pages with a steady miss; leads a page | 8%; 2.0 | 4%; 2.0 | 5%; 2.0 |
| A weather slice brings 1.4 times as much, at every resort: steady miss, found, read at all together | 30 to 35%, 65 to 80% | 15 to 40%, 67 to 72% | 45 to 48%, 85% |
| The same at one resort only, read there | 12%, 34 to 47% | 2 to 15%, 22 to 43% | 12%, 57 to 60% |
| 1.6 times at every resort, read at all together | 88%, 96 to 98% | 65 to 85%, 87 to 95% | 88 to 92%, 100% |
| Cold storms bring 1.25, 1.4 times: "Alta's pattern" at all together | 42%, 72% | 25%, 68% | 55%, 75% |
| The number 20% under the middle: "Runs low" at a resort, at all together | 41%, 75% | 37%, 55% | 66%, 82% |
| 30% under | 70%, 98% | 67%, 100% | 97%, 100% |
| Exactly right: "Runs low" or "Runs high" at a resort | 6% | 5% | 3% |

The older winters say "Holds" for 1.4 times the water 92% of the time at a place and nearly always at all three; with nothing there, 5 to 8%. So: a miss as large as Alta's shared by all the resorts would most likely show as something; one at a single resort is missed as often as found; 15% either way can't be seen at all.
**Weak spots.** Forecast weather is one coarse model's 700 mb, with Steamboat's wind for all; it sorts days, no more. Cold and the time of winter go together, so a slice by one may be the other's. In March and April the next morning's run is missing the first of the report's 24 hours, and B's and C's 24 hours end an hour late; the older gauges' day is 1 am to 1 am, four hours off the forecast's. B's points sit off three resorts. Reports are read by hand, settle, and blow about, so a windy slice may be the stake's miss and not the number's; a stake in wind and a forecast that is wrong look the same here. Winter Park and Steamboat share few storms with the Elks, the I-70 three share most: five resorts are not five confirmations. NBM's summer of 2026 change can't be tested on any past winter.
**Held toward 1:** a winter's level by 5 inches, a size's by 1 inch; a size with under ten other mornings takes every size together. In the code since before the read, written here after it.
**This winter is locked** (`LOCK`): no forecast or report from it, except, forecasts only, Utah's charts against raw forecasts for C's level, and NBM against the American ensemble (`colorado_v5.py`, added after the read: has the new NBM's level moved?).
**Work and checks (Aybars asked for several helpers who review each other):** shared tests `research/colorado_misses.py`; A and B `research/colorado_near.py` by one helper, C, the older winters and the gauges `research/colorado_far.py` by another. Rules and code reviewed on another model; each stretch read once; then each helper works out the other's main numbers again with code of its own, and the reviewer both. Tests: `pipeline/test_colorado_misses.py`, invented data. Tables without a day or a report: `research-data`, `colorado-misses/`. Reading: `research/backtest.md`.

## 77. Does a forecaster's read of the weather setup say when our number will be beaten? (rules fixed Dec 27 2026, before any of these reads was set beside a report)
**Why (Aybars, Dec 27):** "we need to be able to review the broader synoptics and factor that in as like a heuristic and informational expert layer on top of that". Our number at Alta and Jackson is an average of models. A forecaster also looks at the setup: which side of the jet the mountain sits on, how long deep, moist wind blows into it, whether the air rises freely. Textbooks and our own storm files say those things tell when a model average falls short. Nobody has checked that against our number.
**Gate:** whether an update may say a storm leans above or below our number because of its setup, and whether that lean may ever move it. **Next use:** the next Alta or Jackson storm 4 to 6 mornings out. Nothing changes without Aybars's yes.

**Seen before the rules were fixed**
- All these winters, for §§34 to 78, by temperature, flow, lookalikes and where a storm's center goes (§§12, 15, 26, 46, 60, 61, 73).
- **The Teton rule** in `playbook/model-trust.md` (jet over or south, wind into the range: lean high) was written from ten cycles, at least four of them in the recent winters here. So a "yes" at Jackson would be partly expected there. That is why the older winters read first.
- Two of these storms in full, February 1 to 5 and 14 to 19, 2025 at Jackson, for the sample page made the same evening. On the full European run neither the depth of the cloud nor how freely the air rose told them apart. The three checks below stayed in, since the textbook asks for them.
- **Not seen:** any of the three checks beside a report on any other storm.

**The storms, our number, the older winters' stand-in and taking temperature out** are §78's, word for word: totals of 2 report mornings first due 4, 5 or 6 days out (4 and 5 at Jackson) where our number is 6"+, 21 winters. §78 asks one feature at a time of what was already saved; this asks one question of three things nobody had pulled, added up.

**Three checks,** each from the same five members, a vote up, down or none

| Check | What is read | Up | Why the textbook says so |
|---|---|---|---|
| **Hours of deep, moist wind into the mountain** | hours in which 10 kt or more of the 700 mb wind points at the mountain (its part from 290 degrees at Alta, 265 at Jackson), humidity 85%+ at 700 mb and 70%+ at 500 mb; **beyond what a total that size has,** on a line through these forecasts | many | steady mountain snow the models spread too thin and shut off too early |
| **How freely the air rises** | the temperature at 500 mb against that of cloud raised to it from 700 mb, while it snows | closer to it | the less the air is held down, the more of it goes over a mountain and not around, and the easier showers build that the models can't draw |
| **Side of the jet** | 250 mb wind over the 8 degrees of latitude to the south less the 8 to the north, while it snows | well to the south | the cold side: colder, showery, wind from the west and northwest. Narrower than the Teton rule: a jet right overhead votes down here, and that rule likes it |

The lines are near the thirds of these forecasts, rounded, with no report opened: hours, down under 3 fewer than its size has and up over 1.5 more at Alta (3 and 3 at Jackson); air aloft over 3 C warmer than the raised cloud, down, under 2, up (4 and 3); the jet's south-less-north wind under 7.5 m/s, down, over 18, up (3 and 14). Winter storms mostly have the jet to their south, so "down" means only a little or not at all. **The read leans up at two votes or more to that side, down at two or more to the other.** One vote is no lean. "A total that size" goes by the stand-in's inches in every winter, ours never (see "Changed after review"). Cold or warm is left out on purpose: §§46, 75 and 78 own it.

**Reading 1.** Snow that fell for each inch we said, storms leaned up over storms leaned down. Range: whole winters redrawn 10,000 times, 95%, **the recent ones too,** since the stand-in's level for each lean rests on them.

| Words | When |
|---|---|
| **Tells more** | the older winters' whole range is above 1.00, and the recent six, where the number is really ours, go the same way by at least half as much |
| **Points the wrong way** | the same, below 1.00 |
| **Not shown** | anything else |

**Reading 2, only for "Tells more": would moving the number help?** §78's Reading 2, with one multiplier for both leans: our number times it when the read leans up, divided by it when it leans down, 0.80 to 1.60 in steps of 0.05. Temperature's lean is out while it is chosen, each winter's is made on the other winters, and both sides get one factor for all storms. **"Worth moving the number":** the average miss on the storms with a lean at least 3% smaller and smaller in more than half of the winters, and the multiplier by itself, on our number as it is, is above 1 and makes it smaller on the recent six and on the older winters. Else **"Tells more, too little to use".**

**What each answer does.** Each place goes by its own word; nothing is read from the two together. A lean is said only for storms like these: our number 6"+, 4 to 6 mornings out (4 and 5 at Jackson).
- **Worth moving the number:** §51's regrade first, then one proposal to Aybars for a trial. Until then the update says the lean in words, with its past record.
- **Tells more, too little to use:** the update may say the lean, with how much more such storms brought than those leaning the other way, by whichever of the two figures, older winters or recent six, is nearer 1. A lean one way is said only if, in the older winters, its storms sat on that side of those with no lean. The number stays.
- **Not shown:** the update still explains the setup, and may say how it will ski, but **takes neither the over nor the under because of these three.** The leans written this winter are logged and graded after Apr 30.
- **Points the wrong way:** as "Not shown", and the update never gives these three as a reason to go above or below our number there. Which of them is at fault isn't read here: that would be a new question.
- A live lean is counted the way it was here, by the script: the size line goes by the stand-in's inches, not ours.

**Beside it, no reading:** each check alone; the three groups; how often a report beat our number in each.

**What there is** (`counts`: forecasts only; totals / storms, less the reports' gaps)

| | Alta, 15 older winters: leans down, no lean, up | Alta, recent six | Jackson, older | Jackson, recent |
|---|---|---|---|---|
| **The read** | 176 / 103, 874 / 263, 184 / 103 | 52 / 31, 338 / 94, 87 / 40 | 122 / 84, 440 / 194, 120 / 75 | 39 / 26, 162 / 68, 45 / 29 |
| **The stand-in's level** against its overall one | 0.97, 0.99, 1.05 | – | 0.95, 0.99, 1.08 | – |

- The read leans on three storms in ten at Alta, a third at Jackson. Its votes hardly go with temperature (-0.06, -0.09) or our number (+0.04, -0.08).
- **Our number already leans with it a little:** against the stand-in (the American model's water at one level), ours gives 1.08 times as much for storms leaned up as for those leaned down at Alta (0.99 to 1.20), 1.14 at Jackson (1.04 to 1.21). The test asks what is left after that.
- The checks go with each other: freer air with the jet to the south (+0.43, +0.47), many hours of moist wind with less of it (-0.32, -0.20). So they often vote against each other.
- One run of 1,018 isn't whole in NOAA's archive and is left out.

**What it can see** (`trial`: made-up reports on the real forecasts, 1,000 tries a row, §78's luck: 0.6 on the log scale, winters swinging by 0.15, the older reports straying from the stand-in as far as our number does)

| What was put in | Alta: tells more / not shown / wrong way | Jackson |
|---|---|---|
| nothing | 0.2% / 99% / 0.6% | 0.9% / 98% / 0.9% |
| nothing, winters swing by 0.2 | 0.7% / 99% / 0.8% | 1.0% / 98% / 0.9% |
| only a lean with temperature, 6% a degree | 0.4% / 99% / 0.5% | 1.1% / 98% / 0.8% |
| nothing, and the older reports follow the stand-in at one level | 0.1% / 97% / 3% | 0.1% / 95% / 5% |
| only the stand-in off, by 1.35 | 14% / 86% / 0 | 13% / 87% / 0 |
| storms leaned up bring 0.67 times those leaned down | 0 / 21% / 79% | 0 / 21% / 79% |
| 0.80 | 0 / 68% / 33% | 0 / 69% / 31% |
| 1.15 | 10% / 90% / 0 | 15% / 86% / 0 |
| 1.25 | 28% / 72% / 0 | 35% / 65% / 0 |
| 1.35 | 54% / 46% / 0 | 56% / 44% / 0 |
| 1.50 | 80% / 20% / 0 | 79% / 22% / 0 |
| 1.75 | 94% / 6% / 0 | 93% / 7% / 0 |

- **It finds a big lean, not a small one:** 8 times in 10 when storms leaned up bring half again as much as those leaned down, such as 1.2 and 0.8 of our number. A lean of a quarter is found one time in three. "Not shown" is said with that beside it.
- **"Worth moving the number"** came up in none of the few finds with nothing there, in 6 of 27 at Jackson when only the stand-in was off, in about 1 find of 10 at 1.25, 3 to 5 of 10 at 1.50, 7 to 8 of 10 at 1.75. As in §78, the made-up reports sit a little under our number at their middle, which makes raising it harder.

**Changed after review, before any report was opened** (Dec 28; a reviewer on another model)
- *One size for every winter.* The first draft read "hours for its size" against our number in the recent winters and the stand-in in the older ones. Many hours for *our* size picks storms where the American model is wetter than we are, which put the stand-in's level for storms leaned up at 0.77 of that for storms leaned down at Alta (now 1.08). With nothing to find, reports that followed the stand-in evenly would then have read "Tells more" 14 times in 100.
- *The range takes in the luck of those levels,* and a row was added in which the older reports ignore them.
- The words for each place, the multiplier above 1 and what "Points the wrong way" leads to were spelled out. The live check uses the one multiplier fitted on all the winters, as §78 now does. The tests now catch a swapped bearing, a wrong place, a wrong level's temperature and a line that is off.

**Weak spots**
- A half-degree model doesn't see Little Cottonwood or the Tetons. What it calls deep, moist wind is what is over the whole range.
- Three equal votes are a crude stand-in for a forecaster, who would also weigh the run-to-run trend, the finer models and the experts. "Not shown" here is about these three checks, not about every read.
- The two places share storms, winters and the model, so they aren't two separate proofs.
- §78's own weak spots: five members of one model, a stand-in in the older winters, four to six days of model error in the setup itself.
**Built in** `research/setup_lean.py`, on §78's `miss_patterns.py`: `counts` and `trial` open no snow report (gauge water is read for the chart's own factors, §41); `score` refuses without `--reviewed`. Tests: `pipeline/test_setup_lean.py`, invented storms. The new fields are on `research-data`, `past-storms/sky.npz` (`pull` and `pack` make it again in about 15 minutes). **Order of work:** rules and code reviewed on a different model; one run; the reading in `research/backtest.md`, checked.

## 78. Which other kinds of storm does our number miss the same way at Alta and Jackson? (rules fixed Dec 27 2026, before any of these storms was sorted this way beside a report)
**Why (Aybars, Dec 27):** "number one, fixing that known to miss pattern on the snow totals for both Alta and Jackson, but analyzing if there's any patterns like that we've missed for Colorado resorts as well". Colorado has its own section; the same question is asked here of Alta and Jackson. The known pattern is temperature: too little snow called in cold storms, too much in warm ones. §75 works on its warm end at Alta. This section looks for the others, and asks whether Jackson's number, at 0.82 of what falls, is too low.
**Gate:** the most likely number at Alta and Jackson, 4 to 6 mornings out. **Next use:** a trial beside our number for the rest of this winter, graded after Apr 30. Nothing changes without Aybars's yes.

**Seen before the rules were fixed**
- **All six recent winters, and the 15 older ones, by temperature,** at both places (§§41, 45, 46, 51). Forecast over what fell runs from 0.69 in the coldest storms to 1.40 in the warmest at Alta and 0.71 to 1.09 at Jackson.
- **Warm storms at Alta before and after January 1** (§51): our number held 1.24 times what fell in November and December and 1.03 from January, before the 15-day chart came in (16 and 26 storms).
- **The level.** Alta 0.96 of what fell with today's number, 46% of reports above the 15-day chart's start (§§41, 51). Jackson 0.82, 54% above (49 to 60).
- **By size, in part:** 12"+ called beside all storms (§51): about the same at both.
- **By where a storm's center goes at Alta** (§§61, 73): north against south, "Not shown" against our own start. Close kin of wind direction.
- **Not seen:** our number beside a report by wind direction, wind speed, how bunched the snow is, how far apart the members are, or time of winter over all storms.

**The storms.** §60's runs: five members of the American ensemble, 00z every other day, 21 winters, 2004-05 on. Totals of 2 report mornings, first due 4, 5 or 6 days after the run, **where our number is 6"+.** All reports known; at Alta a day missing from the older file is 0 (§26). This winter stays out until its reads on Apr 30.
- *Jackson has only first due 4 and 5.* Rendezvous Bowl's day starts at 11 am (§12), and the saved runs end before a total first due 6 is over.

**Our number**
- **2020-21 to 2025-26: the real one,** §51's newest version on the same date (`m14` at Alta, plain at Jackson).
- **2004-05 to 2018-19: a stand-in,** as in §73: the five members' water times Utah's ratio from the 700 mb temperature and wind, brought to our number's level. On the recent winters, for storms of 6"+ by the two together, it is 30% apart from ours at Alta and 18% at Jackson (correlation 0.90 and 0.94).
- **Each group of a feature gets its own level for the stand-in,** made on the recent winters' forecasts alone. If our number already comes down in strong wind, so does the stand-in, and what we already know isn't taken for a miss. Not by size: storms sorted by our own number would have a stand-in that is off by the sorting alone. These levels rest on six winters of forecasts, so each is printed beside its reading.

**Seven features, three groups each.** Weighed by water over the five members. The test is the last group against the first; the middle one is printed. Direction and time of winter are cut by what they mean, the rest near the thirds of these forecasts, rounded, with no report opened.

| Feature | Alta | Jackson |
|---|---|---|
| **Temperature** at 700 mb: cold, middle, mild | under -9 C, over -6.5 | under -10, over -7 |
| **Wind direction** at 700 mb: southerly, middle, northerly (a wind from just east of north counts as northerly) | under 245 degrees, over 275 | under 235, over 255 |
| **Wind speed** at 700 mb: light, middle, strong | under 7 m/s, over 9.5 | under 9, over 12 |
| **Time of winter:** the first report's date | to Dec 31, Jan and Feb, from Mar 1 | the same |
| **Size:** our own number | under 9", over 14 | under 8", over 11 |
| **Bunched:** share of the water in the wettest 12 hours | under 45%, over 60 | under 40%, over 50 |
| **Members apart:** their spread over their average | under 35%, over 60 | under 30%, over 50 |

**Temperature is the known one.** It is printed to show the test can see a pattern. It gets no correction here: §75 and the Apr 30 reads own that.
**For the other six, temperature is taken out first.** Early storms are colder and southerly ones warmer, so any of them could be temperature in disguise. Our number is leaned by the percent a degree that levels the cold and mild storms, fitted for each group of winters. The reading without that step is printed beside it.

**Reading 1, a feature at a time.** Snow that fell for each inch we said, in the last group over the first. 1.00 means no pattern. Range: whole winters redrawn 10,000 times, 95%.

| Words | When |
|---|---|
| **A miss of its own** | the older winters' whole range is clear of 1.00, **and** the recent six, where the number is really ours, go the same way by at least half as much |
| **Not shown** | anything else |

**Reading 2, only for "A miss of its own": would mending it help?** One multiplier, 0.50 to 1.60 in steps of 0.05, for the end group that stands further from the rest.
- *Choosing it:* temperature's lean is out here too. Each winter's multiplier is made on the other winters, and both sides also get one factor for all storms, as in §73, so a gain can't be only a number that runs high or low.
- *The one that would go live* is fitted on all winters together. That same number is then tried by itself on our number as it is: on the recent six, where the number is ours, and on the older ones, where it is the stand-in.

| Words | When |
|---|---|
| **Worth a correction** | §73's bar: average miss in that group at least 3% smaller and smaller in more than half of the winters; **and** the live multiplier by itself makes it smaller on the recent six and on the older winters, and points the same way as the miss |
| **Real, too little to use** | anything else |

The gain is printed with its 95% range.

**Reading 3, how our number sits.** A most likely number should have half of the reports above it.

| Words | When |
|---|---|
| **Runs low** | 55% or more above on the older winters and on the recent six, and the older ones' whole range is over 50% |
| **Runs high** | the mirror: 45% or less in both, the whole range under 50% |
| **Centered** | both between 45 and 55% |
| **Not settled** | anything else |

Beside it: the factor that puts half of the reports above, the one that misses by the least, each made without the winter it is tried on, and **what "forecast over what fell" reads when half are above.** Snow is skewed, and a few huge storms pull the sum up, so a centered number adds up to less than what fell. How much less is read from the reports, not taken from here. §51's own totals get the same line, no word.

**What each answer does**
- **Worth a correction:** through §51's regrade first, then one proposal to Aybars for a trial, graded on this winter's saved runs after Apr 30. If more than one thing is found, a level factor among them, they go one at a time, a level factor first, then the multipliers by their gain on winters left out; the next is read again with the first already in our number, since they weren't tested together. If §75 has changed Alta's number by then, the regrade is on the new one.
- **Real, too little to use:** a line in `IMPROVE.md` with its size, and a caution a brief can carry in words. No number moves.
- **Not shown for all six:** we stop looking for a hidden pattern of this kind until there are new winters. Said with what the test could see for that feature at that place (the table below): roughly a quarter to a third less, or two-fifths more. Never "there is no pattern".
- **Runs low or high:** one factor, made on the recent six to the nearest 0.05. If its average miss is no larger than now on both groups of winters, it goes through §51's regrade and to Aybars.
- **Centered:** the level stays. **Not settled:** no change; asked again with this winter in it.
- **Jackson's 0.82** is answered by one line, on §51's own totals: how much more it would read with half of the reports above our number, with a 95% range from whole winters redrawn, the middle found anew each time. Whole range above 0: "part of the gap to 1 is a number that sits low". Below: "our number sits above the middle". Else: 0.82 can't be told from what a centered number shows. On made-up reports a centered number gets that last answer in about 5 tries of 6, and one that sits a quarter high or a fifth low is told in about 8 of 10. So with six winters the 95% range holds more like 85% of the time.

**Beside it, no reading:** snow for each inch we said in mild storms by time of winter; and Alta again with the warm line read by the model's own temperature instead of the chart's snow ratio (§51: the ratio calls only half of them warm; §75 tests that swap). It moves 29 of 471 recent totals here.

**What there is** (`counts`: forecasts only; totals / storms, storms at least five days apart)

| | Alta, 15 older winters: first, middle, last group | Alta, recent six | Jackson, older | Jackson, recent |
|---|---|---|---|---|
| **All** | 1,237 / 291 | 477 / 105 | 684 / 240 | 246 / 83 |
| Temperature | 469 / 159, 394 / 172, 374 / 135 | 162 / 61, 168 / 68, 147 / 53 | 244 / 120, 246 / 138, 194 / 100 | 82 / 38, 109 / 55, 55 / 28 |
| Wind direction | 378 / 136, 428 / 187, 431 / 173 | 151 / 52, 167 / 65, 159 / 71 | 147 / 85, 393 / 175, 144 / 87 | 56 / 31, 140 / 62, 50 / 32 |
| Wind speed | 372 / 164, 425 / 183, 440 / 155 | 156 / 62, 168 / 65, 153 / 51 | 207 / 121, 253 / 133, 224 / 107 | 99 / 47, 82 / 44, 65 / 28 |
| Time of winter | 324 / 80, 507 / 118, 406 / 99 | 117 / 27, 209 / 46, 151 / 35 | 197 / 69, 285 / 92, 202 / 84 | 67 / 22, 106 / 37, 73 / 25 |
| Size | 370 / 194, 413 / 207, 454 / 166 | 145 / 79, 168 / 71, 164 / 55 | 234 / 156, 227 / 131, 223 / 113 | 86 / 58, 93 / 53, 67 / 34 |
| Bunched | 411 / 172, 472 / 209, 354 / 181 | 148 / 65, 171 / 72, 158 / 78 | 204 / 116, 256 / 156, 224 / 138 | 82 / 40, 95 / 55, 69 / 43 |
| Members apart | 360 / 169, 508 / 212, 369 / 176 | 158 / 69, 167 / 71, 152 / 67 | 205 / 120, 308 / 167, 171 / 119 | 79 / 42, 99 / 56, 68 / 50 |

Less the reports' gaps. The stand-in's levels by group stay within about 10% of its overall one. Only wind direction at Alta (-0.34) and time of winter at both (+0.23) go with temperature by much.

**What it can see** (`trial`: made-up reports on the real forecasts, 1,000 tries a row). Each total has its own luck, 0.6 on the log scale, most of it shared within a storm; winters swing by 0.15. The older winters' reports also stray from the stand-in by as much as our number does. "A miss of its own", the average over the six features:

| What was put in | Alta | Jackson |
|---|---|---|
| nothing | 2.1% a feature; one or more of the six in 11% of tries | 2.4%; 14% |
| nothing, winters swing by 0.2 | 2.0%; 11% | 2.4%; 14% |
| only a lean with temperature, 3% a degree | 2.0% (temperature itself: 45%) | 2.4% (42%) |
| the same, 6% | 1.9% (88%) | 2.4% (87%) |
| the last group brings 0.85 of our number | 38% | 29% |
| 0.80 | 60% | 51% |
| 0.75 | 77% | 71% |
| 0.75, with the 6% lean besides | 76% | 71% |
| 0.70 | 88% | 84% |
| 1.25 | 61% | 53% |
| 1.40 | 85% | 81% |
| only the stand-in is off: 0.80 in the older winters, ours right | 11% | 12% |

By feature, how often it finds a last group that brings that much of our number:

| | Alta: 0.75 | 0.70 | 1.40 | Jackson: 0.75 | 0.70 | 1.40 |
|---|---|---|---|---|---|---|
| Size | 90% | 96% | 93% | 81% | 90% | 89% |
| Members apart | 90% | 96% | 96% | 78% | 91% | 89% |
| Bunched | 87% | 94% | 93% | 81% | 91% | 86% |
| Wind speed | 76% | 89% | 86% | 69% | 83% | 80% |
| Wind direction | 65% | 80% | 76% | 58% | 76% | 72% |
| Time of winter | 54% | 74% | 67% | 58% | 74% | 70% |

- **False alarms:** with nothing there, about 1 chance in 4 that one of the 12 looks says "A miss of its own". "Worth a correction" then came up 0 to 6 times in 1,000 tries a place. With only the stand-in off, it was 9 of 100 finds at Alta and 24 at Jackson: the second guard there is this winter's reads.
- **A group 15% off is mostly missed:** found 1 time in 5 to 2 in 5, but for size, bunching and members apart at Alta, about half.
- **Then "Worth a correction",** of the finds: at 0.75, six in ten at Alta and seven in ten at Jackson; at 0.85, one in ten and one in four.
- **A group that brings more hardly ever earns it here** (1.40: 3 to 8 in 100 finds). That is the made-up level, not the size of the pattern: on average these reports equal our number, so it sits above their middle and raising it by itself misses by more. With half of the other reports above our number it is 5 and 6 finds in 10 (1.25: 1 and 2 in 10). So the word leans on how our number sits: where Reading 3 leans high, a group that brings more may already be the one that is right, and is told so.
- **The known pattern should show.** If temperature reads "Not shown", the test is weaker than this says, and "Not shown" for the rest means little.

**How our number sits,** made-up reports, when half of them beat this many times our number:

| | Alta: the word | Jackson: the word | Forecast over what fell, the recent six (nine tries in ten) |
|---|---|---|---|
| 0.80 | Runs high 93% | Runs high 92% | 1.04 (0.89 to 1.20) |
| **1.00, a centered number** | Centered 52%, Not settled 47% | Centered 51%, Not settled 48% | **0.83 (0.72 to 0.96)** |
| 1.10 | Runs low 27%, Not settled 58% | Runs low 24%, Not settled 61% | 0.75 (0.65 to 0.88) |
| 1.25 | Runs low 94% | Runs low 92% | 0.67 (0.57 to 0.77) |

So 0.82 is about what a centered number would show **if** storms vary by the 0.6 assumed here, and 0.96 would be on the high side. That is a guess about the scatter, not an answer for either place: the reports decide it.

**Changed on made-up storms, before any report was opened**
- *Taking temperature out.* The first draft used §46's fixed 3% a degree. With a true lean of 6%, wind direction at Alta then read "A miss of its own" 14 times in 100 with nothing there. Fitted for each group of winters: 2 in 100.
- *The stand-in's level* is made on storms of 6"+ only. On all storms it ran about 5% high at that size.

**Changed after the first review, before any report was opened** (Dec 28; a reviewer on another model)
- Reading 2 now takes temperature's lean out, as Reading 1 did, and picks its end group against the rest, not against all storms with that group in them.
- What would go live is now one fixed number, fitted on all winters, tried by itself on both groups of them, in Readings 2 and 3 alike. (The second check found Reading 2 still trying each winter's own; mended.) A multiplier that points the other way from the miss no longer passes.
- The answer on Jackson's 0.82 was written in before the reports. It now follows from them, with a range, on one set of totals named beforehand.
- A wind from just east of north counts as northerly (1 or 2 totals a group moved).
- The made-up older reports now stray from the stand-in, which cut the finds by up to a tenth; what the test can see is given by feature and place.

**Weak spots**
- The older winters rest on five members of one model and a stand-in, 30% apart from ours at Alta. If it is off by a fifth in one kind of storm, a feature reads "A miss of its own" 1 time in 9. That is why the recent six have to agree.
- The stand-in's levels by group carry their own noise, from six winters of forecasts, and the ranges don't include it. They are printed beside the readings.
- The older half of Reading 3 rests on the stand-in. On recent storms picked the way the older ones are, our number is 0.96 to 0.97 of it at Alta, so it leans a little toward "Runs high" there.
- Every one of these winters has been read before for near relatives. A find is a lead, not proof; this winter's reads are the first fresh ones.
- Three groups and two ends: a miss only in the middle group is printed, not tested. Nor are two features together, such as strong *and* northerly.
- One morning can sit in three totals. Whole winters are redrawn, so the ranges allow for it, but 15 winters are few.
- Direction and wind come from the model four to six days out, as they would live, so a real tie with the wind that blew can be hidden by a poor wind forecast.
- Our real call moves off this number for NBM, the experts and judgment. That isn't graded here.

**Other places.** The runs hold Copper, Steamboat and Winter Park too, and the script takes another place by adding its lines, clock, past numbers and reports. Reports kept in `private/` are read where they are and only the sums are written.
**Read Dec 28 2026, once** (67981d9): no "Worth a correction". "Real, too little to use" for late winter at Alta and big storms at Jackson, the other ten looks "Not shown"; the level "Not settled" at Alta, "Centered" at Jackson, whose 0.82 can't be told from what a centered number shows (`research/backtest.md`, "Which other kinds of storm does our number miss the same way at Alta and Jackson?").
**Built in** `research/miss_patterns.py`: `counts` and `trial` open no snow report (gauge water is read for the chart's own factors, §41); `score` refuses without `--reviewed`. Tests: `pipeline/test_miss_patterns.py`, invented storms. **Order of work:** rules and code reviewed by someone who didn't write them, on a different model; one run; the reading in `research/backtest.md`, checked.

## 80. Are the guesses made from the weather setup this winter any good? (rules fixed Dec 28 2026, before the first guess was written)
**Why:** §77 asked it of three textbook checks on past winters and the answer was "Not shown". A writer who looks at the whole setup, the ensembles and the forecasters may do better. `pipeline/SCAN.md`, "The setup", has the updates write one guess a storm out of sight (`live/setup_reads.csv`): over our number, under it, or right.
**Gate:** whether an update may ever say "I'd take the over" because of the setup. **Next use:** next winter's first storm at Alta or Jackson.

**What counts:** rows whose first report morning was 4 to 6 days after `issued` (4 or 5 at Jackson), the first row of a storm and place (rows whose mornings overlap or touch are one storm), both mornings reported (`obs`, as `score_forecasts.py` reads them). Alta and Jackson together. The number is the row's own.
**Colorado (added Dec 27 2026, 10:30 pm MT, on Aybars's ask, before the first guess was written):** one row a storm, at the scored resort with the most of ours, by the same table on its own count, never pooled with Alta and Jackson: our numbers there may miss in their own way, which would pass for skill or hide it.
**The figure:** §77's: snow that fell for each inch we said, storms guessed over against storms guessed under. Range: storms redrawn 10,000 times, 95%, an Alta and a Jackson row that share a morning drawn together. Temperature's lean stays in: there are too few storms to take it out, so the count is also given for cold and mild storms apart.

| Guesses with a lean | What is said |
|---|---|
| fewer than 20, or fewer than 5 one way | **Too few.** The list, and how many went the way guessed. No word on skill, whatever the count looks like |
| 20 or more, at least 5 each way, the whole range above 1.00 | **Tells more.** One proposal to Aybars: the update may say the lean, with its record |
| 20 or more, at least 5 each way, anything else | **Not shown.** Out of sight stays; Aybars is told, and asked if the guess is worth its line |

**When:** Fri Apr 30 2027 with the winter's other reads, then every April until there are enough.
**What to expect:** about 17 such storms a winter at Alta and 14 at Jackson, many of them the same storm. If a third get a lean, that is about ten guesses a winter, so this winter most likely says "Too few". With 20 the test sees only a big gift: over-storms bringing twice what under-storms bring. That is what one row a storm can do; it costs nearly nothing, and past winters can't stand in for it, since a writer may know how those storms ended.

**Beside it, no reading:** by `sure`; and from the stored runs (`runs-<season>`, `setup_ecmwf` and `setup_gfs`), for storms 4 to 6 days out where the two were 4 C or more apart while it snowed, which of them was nearer the temperature that came (the average of both models' newest 12-hour forecasts for that time). That decides how a storm skis, and every storm has an answer.

## 81. Would a 4 am alarm have caught the big Colorado mornings nobody had called? (rules fixed Dec 28 2026, before any of these forecasts or readings was set beside a report)
**Why (Aybars, Dec 28 2026):** the 3:40 am check says nothing unless a GO covers the day (`pipeline/SCAN-EARLY.md`). "The alarm is a good point. We also likely need a system for what determines this. Short range runs, radar, actual snowstake, etc."
**Gate:** whether an alarm is built, and on what. Building or switching it on needs Aybars's yes. **Next use:** the first uncalled Colorado morning after that.
**Not blind to:** this winter's Steamboat morning of Dec 16 (5" said, 9" fell), which gave the idea and is not in the test, and §6's and §10's published results on the same winters: HRRR's snowfall runs high on Colorado's bigger days, and the average of the two was nearer than NBM on storm nights.

**Mornings:** Nov 20 to Apr 15, winters 2022-23 to 2025-26 (the ones with NBM's own hourly snowfall). **Mountains:** Winter Park, Copper, A-Basin and Steamboat at 6"+ reported, Snowmass at 10"+ (Aybars's bars). The report is taken as the 24 hours to 5 am everywhere.
**What was reported:** `research-data` `stakes/resort_days_6in.csv`, every report of 6"+. A morning that isn't in it counts as under 6", also when the report was missing or estimated, so some wake-ups counted as for nothing may have been right. It can't say how many were near misses.

- **The evening's number,** standing in for our own call, which didn't exist then: NBM's 12z run for 5 to 11 am, then the average of HRRR's and NBM's 18z runs to 5 am. An **uncalled morning** has it under the bar at all five. Our real calls also use the forecasters, so this may find more surprises than we would have had.
- **Surprise:** an uncalled morning on which any of the five reported its bar.
- **Wake-up for nothing:** the alarm rings on an uncalled morning and none of the five reported its bar. Ringing for one mountain when another got it counts as right, since he can change where he goes; how often it was the same mountain is printed beside it.

**What the alarm could know at 3:40 am** (each `None` where missing, and a missing reading never confirms):
- **Runs:** NBM for the day (12z, then 18z, to 5 pm), then for the night the average of NBM's 00z run and HRRR (its 00z run to 1 am, then the run that began at 1 am for the four hours left). In daylight time the hours move with the clock.
- **Gauges:** water since 5 am the day before, to 2 am: the average of the SNOTEL gauges §74 names for the mountain.
- **Radar:** NOAA's radar-only water for the 12 hours to 2 am, the highest pixel within about 3 km. Mountains block the beam in much of Colorado, so its worth is a question here.
- **The stake can't be tested:** no old pictures are kept. If a rule passes, the stake is a last look before the message goes out, and its worth is learned live.

| Rule | Rings when, at any one mountain (Snowmass: waters times 10/6) |
|---|---|
| 1 | runs at the bar |
| 2 | runs at the bar, gauges 0.25"+ of water |
| 3 | runs at the bar, radar 0.10"+ |
| 4 | runs at two thirds of the bar, gauges 0.35"+ |
| 5 | runs at two thirds of the bar, gauges or radar 0.35"+ |
| 6 | gauges alone, 0.45"+ (6" at 13 to 1) |

The six are all that is tried; no threshold is moved afterward.
**Worth proposing:** at least half its wake-ups right, at least a third of the surprises caught, and no more than four a winter for nothing. If several are, the one that catches most, then the one that rings least. Since that picks the winner on the same mornings, the honest figure is **each winter graded by the rule picked on the other three**, and that is what Aybars is told. That figure has to meet the same bar too, or no rule is proposed. Four a winter is an average; the worst winter is told beside it. Exact ties go to the lower number. Under 12 surprises in all: said as a count, no rule proposed.
**If none is worth it:** no alarm; the page says which part failed.
**Limits said now:** one model cell and one stand-in evening number a mountain; HRRR at its nearest cell; the gauges are miles from the stakes, and their false readings are taken out with later hours that a live check wouldn't have, and a mountain with one gauge in hand uses that one; in daylight time 5 to 6 am the day before is in neither number; before a mountain opens it may report nothing, so a ring then counts as for nothing; four winters.
**Review (Dec 28, a different model, before any report was read):** two code faults mended (the under-12 line, rounding at a threshold), the held-out bar and these limits added; it worked out the evening's and the runs' numbers again on its own and they matched.
Code: `research/surprise_alarm.py` (`counts` opens no report; `score` refuses without `--reviewed`).

## 82. Is the hour-by-hour shape of a ski morning real enough to show? (rules fixed Dec 28 2026, before any of these forecasts' changes inside a morning was set beside a reading)
**Why.** Aybars said yes (Dec 28) to showing how a day skis hour by hour, 9 am to 1 pm, when he usually skis. Today one word covers 5 am to 5 pm. An hourly strip says something new only if the forecast knows which end of the morning is better; if it doesn't, it is one number drawn five times. **Gate:** whether the app may say "calmer later" or "flat light early". It moves no snow amount, GO or WATCH, and no day's word: changing the word to read 9 am to 1 pm needs its own yes.

**Already seen, so not blind.** §50 and §53 read HRRR's wind at these stations in these winters (size, hourly miss, side), and §57 how early or late it turns. The light check (`research/light_check.py`) read HRRR's direct sun by the hour from Nov 15 to Dec 21 2026; no day of that is used. Nobody has asked whether the change *inside* a morning is right.

**The morning:** the stamps 9, 10, 11 am, noon and 1 pm Mountain. *Early* is the mean of 9 and 10, *late* the mean of noon and 1. December to March. Forecast: HRRR's 00z run (5 pm the evening before, 6 in summer time).

**Wind.** Six mountains, Dec 2020 to Mar 2026: §53's files, stations, cleaning and cells, times the page's factor today. A day needs all four stamps on both sides.
- *A call* is a day the forecast has late and early 5 mph or more apart. *Right* is the measured wind moving the same way by 2.5 mph or more; *wrong* is anything else.
- *The usual:* what habit alone would have scored on that day: 0 if the wind didn't move by 2.5 mph; if it did, the share of the other winters' moving days at that mountain that went the way called.

**Light.** NOAA's two sunshine stations of the light check (Boulder 14 W on Niwot Ridge, Moose beside Jackson Hole), Dec 2022 to Mar 2026. Four hours, ending 10 am to 1 pm. An hour is flat when its direct beam is under 120 W/m2; the forecast's is the mean of its two ends, the measured one worked out as in `light_check.py`. An hour of day (UTC) in which a station never saw the sun all winter is shade, and is left out.
- *A call* is a day the forecast has both flat and sunny hours among them, all four in hand. It is scored by its pairs of one flat and one sunny hour: *right* if the sunny one was measured sunny and the flat one flat, *wrong* the other way about, and *no change* when the two were alike. The day's score is right pairs over all pairs.
- *The usual:* the same for each pair: 0 if the two hours were alike that day; if they differed, how often they stood the way called on the other winters' days when they differed.

**The bars, wind and light each alone, stations pooled**

| Reading | Needs | What follows |
|---|---|---|
| **Holds** | 60 calls or more in 25 weeks or more; right 60% or more; at least 15 points over the usual, more than 0 in 95% of redraws of whole weeks (1,000, seed 82); and over the usual at no fewer than two thirds of the stations with 15 calls or more | A mockup of the strip with that part drawn by the hour, to Aybars |
| **Leans** | 60 calls in 25 weeks, over the usual in 95% of redraws and right more often than the other way about, but short of another line | The strip may say it in words marked as a lean, never as an hour |
| **Not shown** | Anything else | That part stays one value for the whole morning |
| **Too few** | Under 60 calls or 25 weeks | Same as not shown |

A redraw takes every mountain's days of a week together. **Printed beside, deciding nothing:** each station; calls for a rise and a fall apart; calls of 10 mph or more; the change missed when none was called; for light, how the calls that go flat to sunny and sunny to flat did; and, by the stations' own gusts, how often 5 am to 5 pm reached 35 mph while 9 to 1 did not, which is how often today's word warns of wind outside his hours.

**Weak spots, known now.** Summit wind is not lift wind, and nothing says when a lift holds. Two sunshine stations stand in for eight resorts, neither on a ski hill, and light by the hour has a daily habit (low sun early), which is why the usual is taken off. The 5 pm run is one of several: the app's is newer in the morning. Temperature is left out because its climb through a morning is ordinary, and new snow by the hour has no gauge fine enough here; the app already prints both models' snow by part of the day, ungraded.

**What a "Holds" does not say.** Only that later is calmer, windier, sunnier or flatter; never a clock time ("by noon", "until 11"), which this doesn't measure. Forecast changes under 5 mph aren't graded, so the strip draws them flat. The wind speaks for the six Colorado summits, not Alta, Snowbird or Jackson, and a mountain under its own usual gets no wind strip. The light's 60% is hard to reach, since "no change" counts against it; it stays. The speed factors were learned partly on these winters, and the avalanche center's rows may stand half an hour before the forecast's stamp at three mountains.

**Review (Dec 28, a different model, before any forecast's change was set beside a reading):** the usual first counted days when nothing changed, so a forecast that only knew which mornings are restless beat it; made-up ones with no idea of the order read "Leans" (+27 points). Mended as above; they now read "Not shown". The limits in the paragraph before this were added.

**After this** the strip's look goes to Aybars as a mockup, whatever holds.
Code: `research/ski_hours.py`.

## 83. Should a ski day's word take its gusts from 9 am to 1 pm? (rules fixed Dec 28 2026, before any gust of those hours was set beside a reading or a rating)
**Why.** Aybars usually skis about 9 to 1 (Dec 25). The app's word for a day takes the strongest gust from 5 am to 5 pm (`pipeline/app_days.py`), and §82 found that on a quarter of the days a Colorado summit gusted to 35 mph, it stayed under that from 9 to 1. **Gate:** which hours the gust in the day's word comes from. The lines (30, 35 and 45 mph), the cold, the light and the snow stay as they are; no snow amount, GO or WATCH moves. Any change needs Aybars's yes. The lines on lifts that may be held and on what to ski would keep the whole day's gust, and a windier afternoon would be said beside the word.

**Already seen, so not blind.** Every rating used here was read with the whole-day word in §54, its days named one by one. The stations' gusts were counted in §82. Not seen: any forecast gust for 9 to 1, or a word made from one.

**Two arms, both NBM's hourly gust at the app's own forecast points, from the 06z run of the day** (11 pm the evening before): *whole*, the most of the hours 5 am to 5 pm; *his*, the most of 9, 10, 11 am, noon and 1 pm. The live page takes the NWS grid's, which is not archived but is given by the hour.

1. **Does it know his hours better?** The six Colorado summits of §53, December to March, winters 2020-21 to 2025-26, every third day counted from Dec 1 of each winter. Truth: the station's strongest gust from 9 to 1, by §82's cleaning, all five hours in hand. Of two days at the same mountain whose measured gusts differ by 5 mph or more, how often the arm puts the windier one higher (a tie counts half); the mean of the mountains with 60 days or more, Snowmass and Highlands first averaged as one, since they share a forecast point. Whole weeks are redrawn, all mountains together (300 draws, seed 83).
2. **Do the words get worse?** §54's two readings, days, ratings, code and measure, with each arm's gust in the word, everything else the same: how often the better day has the better word. Redrawn as there.

| Outcome | What it needs | What follows |
|---|---|---|
| **Goes to Aybars as better** | In 1 *his* beats a coin (50%) and beats *whole*, each in 95% of redraws. In 2 it loses no more than 2 points on the days with an account | A card with a before and after |
| **Goes to him as a matter of taste** | In 1 *his* beats a coin in 95% and is no lower than *whole*, but not in 95%; 2 as above | The same card, saying the record can't tell them apart |
| **Dropped** | Anything else | The hours stay |

**Printed beside, deciding nothing:** each mountain; how many past days change their word, up and down, each with an account by name; Aybars's own days; days whose word gets better though NBM has 45 or more from 2 to 5 pm; the fresh days' reading, which speaks of the snow alone and so can hardly judge wind; the days lost to a missing hour.

**Weak spots, known now.** *His* is sure to give the kinder word or the same one, never a harsher, so a day that turns wild at 2 pm reads better: if it goes live, the reasons still have to say so. Wind before 9 can keep lifts shut at opening, which this can't see. Summit gusts and a forecast at the app's point are different heights, so only the order of days is asked, not whether 35 is 35. Most ratings are of whole days, by others or by Claude's reading of them. A gain in 1 is nearly built in, since *his* is asked about its own hours; what is not is that an hourly forecast is good enough to show it.
Two points in 2 is about two days' worth of words, so 2 guards against harm and proves nothing. (Wrong, found after the reading: one day's word is worth 0.4 points on average; see the result.) Where a station gives no gust its mean wind stands in (over half of Copper's readings, about a fifth at Winter Park and Highlands).
**Review (Dec 28, a different model, before the reading):** the 45 mph count took in the morning; noise could earn the second card, hence the coin; 1 point was one day's worth on the days with an account, hence 2, and the fresh days no longer decide.
Code: `research/his_wind.py`.

## 84. Can past traffic counts say when to leave Denver and when to head home on I-70? (rules fixed Dec 29 2026, before any count was read by hour)
**Why.** The app forecasts the road's surface on the drive, not the crowd. **Gate:** whether a leave-by and a head-home time by kind of day is worth a line in the app. Nothing goes in without Aybars's yes.

**What the data is.** Hourly counts at Colorado's permanent stations, by direction, 2017 to 2023 and 2025, from the U.S. Department of Transportation (public domain; 2024 could not be fetched). They hold **no speeds**: a road at capacity and a road in a jam can pass the same number of cars, or the jam fewer. So counts say when people drive, and delay needs a check of its own (step 1).
**Main station:** 000120, I-70 at Idaho Springs, both ways. Beside it: 000106 (just west of the tunnel; 2019 and 2020 left out, hours given twice with different counts). For Steamboat: 000201 (CO 9 north of Silverthorne), 000231 (US 40 at Steamboat).
**Seen already, so not blind.** How many days each station has, never a count by hour. And a personal site's table of measured drive times, C-470 to Silverthorne, typical and bad day for every hour of the week, last three ski seasons (denverdavis.com/i70, read once as a visitor). It is the yardstick in step 1 and isn't copied here: the owner gives no terms, so its full record isn't pulled.

**Definitions.** Season: Dec 15 to Mar 31. *Crowded hour:* the count is at least 75% of that station and direction's 99th-percentile hour, taken on the training winters. *Start* and *end:* the first and last crowded hour, west from 4 am to noon, east from 10 am to 10 pm. A day with any hour from 5 am to 10 pm under 10% of the usual for that hour and weekday is a closure or a fault: counted, left out.
**Kinds of day:** Monday to Thursday, Friday, Saturday, Sunday; *holiday* weekday, Saturday, Sunday (Dec 23 to Jan 2, and on to the first Sunday if that is Jan 6 or sooner); *long weekend* Saturday, Sunday, Monday (Martin Luther King and Presidents' Day).
**Training:** Jan 2017 to Mar 10 2020 and Dec 2021 to Mar 2022. **Set aside, read once:** Dec 2022 to Mar 2023, Dec 2023, Jan to Mar 2025, Dec 2025. The winter of 2020-21 is left out (reservations, the pandemic).

1. **Do counts mark delay?** Training winters' average count for each hour of the week, both ways, against the table. *Slow:* typical time 10 minutes or more over the 50 of an open road. Passes if crowded hours catch 70% of the slow ones and 70% of crowded hours are slow. The same hours' bad-day times are printed beside.
2. **Does the kind of day tell the start and end?** From training, each kind's median start and end, or "not crowded" where under half its days have one. Set aside: how often the guessed start is within an hour (or rightly "not crowded"; the end is printed in the table only), against (a) the weekday alone, no holidays, and (b) "leave before 6, home before 1" every day. Passes if it beats (a) on holiday and long-weekend days and (b) on all days, each by 5 points, and loses no more than 2 to (a) on ordinary days.
3. **Storms** (description only). Snowy: 0.4" of water or more that day at Loveland Basin and Berthoud Summit's snow stations, averaged. Same kind of day, snowy against dry: the day's cars, the start, the end.
4. **The last Sunday of the holidays**, for Jan 3 2027 (description only, printed whatever 1 and 2 say): the first Sunday from Jan 2 to 6, so 2019, 2020, 2022 and 2025 (2021 printed apart), hour by hour, at the four stations, against ordinary Sundays.

| Outcome | What it needs | What follows |
|---|---|---|
| **Goes to Aybars as a leave-by time** | 1 and 2 pass | A mockup by kind of day |
| **Crowds only** | 2 passes, 1 fails | The mockup says "busy", never "slow" or minutes |
| **Dropped from the app** | 2 fails | What was learned is told, nothing is drawn as a forecast |

**Weak spots, known now.** Few holidays: about four of each kind to learn from. One station stands for 60 miles. 75% is a choice; 65 and 85 are printed beside and decide nothing. Crashes and closures aren't foreseen. A snowy day here is one that was, not one forecast.
Code: `research/i70_crowds.py`.
**Result (Dec 29):** "Crowds only" (`research/backtest.md`, "When is I-70 crowded"). Not reviewed by another model before the reading; the rules and code were committed first (634dd43).

## 85. Is new snow heavy when a storm's last 12 hours were mild, rather than its whole 24? (rules fixed Dec 29 2026, revised the same day after review, before any measured snow ratio was set beside either temperature this way)
**Why.** The app calls a powder day's snow heavy when the 700 mb air averaged warmer than -7.5 C over the 24 hours to the report, each 6 h weighted by its wetness (`pipeline/app_days.py`, `heavy()`). On Dec 27 that said "heavy snow" at every Colorado mountain for Sunday Jan 3 on a forecast morning of 7 to 19 F: a storm that starts mild and ends cold counts as heavy though the snow on top fell cold (`IMPROVE.md`). **Gate:** which hours the app's word "heavy snow" looks at in Colorado; it takes one step off a powder day's word. No snow amount, GO or WATCH moves, and any change needs Aybars's yes.

**The two rules.** *Whole:* the live one. *Last:* the same, on the last two 6 h steps before the report; when those are nearly dry (their two weights add up to under 0.5), the whole storm's. The line, -7.5 C, and everything else stay.

**Already seen, so not blind.** The skiers' ratings used in 2 were all read with the *whole* temperature in §34, §47, §54 and §64. Counted before the rules were fixed, no snow ratio beside a temperature: 953 mornings; *whole* calls 56, 61 and 32% of them heavy (Winter Park, Climax, Steamboat Springs), *last* 42, 45 and 26%; 125 are heavy only by *whole*, 5 only by *last*.

**1. The measured ratio decides.** Three NWS observers measure new snow and its water each morning: Winter Park (9,120 ft, 2 km from the resort's point), Climax (11,340 ft, about 13 km from Copper) and Steamboat Springs (6,870 ft, in the valley). Mornings about Nov 11 to Apr 19 (the days the runs cover; 152 mornings that qualify have none), winters 2004-05 to 2025-26 without 2019-20, with 4"+ of new snow and 0.15"+ of water. The air: NOAA's American ensemble control run, on file every other day (`storm-ski/gefs.csv.gz`), at Winter Park, Copper and Steamboat, each 6 h from the newest 00z run within 48 hours, 1 mm counting as fully wet. Each morning's ratio is ranked among its own station's, so no station's level matters.
- *How much closer:* the rank match (colder with lighter) between ratio and each rule's temperature, the mean of the three stations; the gain of *last* over *whole*. Whole winters redrawn, 2,000 draws, 90%.
- *The mornings that would change:* where those only *whole* calls heavy lie, by average rank, between the mornings both call heavy (0) and those neither does (1).

| Reading | What it needs |
|---|---|
| **The last hours do better** | A gain of 0.02 or more with its range over 0, over 0 also in the winters to 2014-15 and in those since each by itself, and the mornings that would change at 0.5 or more |
| **The whole storm does better** | The gain's range under 0 |
| **Can't tell** | Anything else |

**2. A guard: how it rode.** The fresh days with a blind rating at Winter Park, Copper, Steamboat, Alta and Jackson (594): of two days at one mountain rated differently, how often the better one is the one not called heavy (same word counts half). *Last* may not be more than 2 points under *whole*, in Colorado or over all. A weak guard: on invented ratings that follow nothing it trips 17% of the time, on ones that truly follow the whole storm (match 0.3) only 20 to 30% (corrected after the reading: 20% in the author's 150 tries, 29% in the reviewer's).

| Outcome | What follows |
|---|---|
| The last hours do better, and the guard holds | A card for Aybars, with this winter's days that would change |
| The last hours do better, the guard fails | No change; written down |
| The whole storm does better | Dropped; the live rule stays |
| Can't tell | The live rule stays. If *last* is ahead in Colorado's ratings in 95% of redraws, that is a lead for the 183 fresh days whose words are still unread (§64), not a change |

**What it can see** (`tries`, invented ratios on the real days): if the ratio truly follows the last hours, *last* wins 46, 76 and 99% of the time for a true match of 0.3, 0.45 and 0.6; if it follows the whole storm, *whole* wins 63, 93 and 99%, and *last* 1% at most. If both matter alike *last* wins 2 to 6%, if neither does 3%.

**Weak spots, known now.** The ratio is of all 24 hours' snow, so it leans toward *whole* by its make: a win for *last* is strong, a loss doesn't say the snow on top skied heavy. That is why 2 is there, but its days are few and were read before. The observer reads at about 7 or 8 am and the air's window ends at 5; snow settles before it is measured; the town at Steamboat is 3,000 ft or more under the snow the skier rides. The live page uses the European ensemble's middle member and its share of wet members, not one American run. One control run's temperature is a forecast up to two days old, not a measurement, and the last 12 hours sometimes come from a newer run than the first 12, never an older one. The observers' ratios drift from winter to winter (middle 11 to 15.5 at Winter Park, 11.5 to 22 at Steamboat); `record_steady.py` doesn't take these stations, so the ranks inside each winter are printed beside.
**Beside it, no reading:** each station; the gain by how old the run was, and with ratios ranked inside each station's own winter; the word right of two mornings, at -8.5, -7.5 and -6.5 C and with heavy as under 11 to 1; middle ratio in each of the four groups; the ratings in each group.
Code: `research/heavy_last.py`.
**Review (Dec 29, a different model, before the reading):** no smallest gain, no look at groups of winters and no word on how weak the guard is; "dry" meant exactly none. All mended above. Seen by the reviewer: each winter's middle ratio, never beside a temperature.

## 86. Would our numbers have picked the right Colorado day trips? (rules fixed Dec 29 2026, before any of these evenings was set beside a report)
**Why (Aybars, Dec 29 2026):** spare usage before Jan 3, for "bigger ideas/experiments". Most of Aybars's ski days are Colorado day trips decided the evening before, and every test so far asked how close a number was, never whether the pick was right.
**Gate:** the Tier 3 GO, where it sends him, and the words when two mountains look alike. **Next use:** the next Colorado day trip. Nothing goes live from this: a changed call or wording needs his yes.
**Not blind to:** §76's level of the same numbers at each mountain (Steamboat and A-Basin run high, Winter Park leans low), its counts of 6"+ mornings said and come, and §81's 39 uncalled ones. No pick between mountains has been scored. Why the 6"+ mornings at Winter Park and Steamboat went uncalled is another thread's question; here they are only counted.

**Evenings:** the mornings of Nov 20 to Apr 15, winters 2022-23 to 2025-26. This winter stays locked. A reading uses those with a report at all four of Winter Park, Copper, A-Basin and Steamboat (506 of 589; A-Basin has none on 60 of the other 83, mostly January to April of the first two winters, and 24 of 225 storm evenings go with them), and at Snowmass when anyone picks it. **Reports:** as §76, the resorts' own, estimated ones out; Steamboat's is mid-mountain, while its number is the summit's.
**Our number:** §76's stretch A, the start of a live next-morning call: the 12z runs of the day before, in by the afternoon update; NBM and HRRR averaged at Steamboat, Copper and A-Basin, NBM alone at Winter Park and Snowmass. It lacks the Utah RRFS (no past charts), the forecasters and judgment, so this grades the start and not our calls.

**What a day is worth.** Good: 6"+ on the report where he went (Aybars), Snowmass 10"+. **A longer drive must bring more:** Steamboat 3" more than a near mountain, by the same rate as his own two bars (Snowmass is about two hours farther and needs 4" more, Steamboat about an hour and a half). That 3" is Claude's guess. Everything is worked out at 0" and 5" too, as a description. It decides between mountains only: with Steamboat alone at 6" he goes, since his bar there is 6".
**Our pick:** the mountain with the highest number less that extra. **Our GO:** any mountain said at 6" (whole inches), Snowmass at 10"; then the best of those.

| Beside it | |
|---|---|
| Always Winter Park | |
| The highest NBM number | the drive left out, as someone reading one app would |
| The same, Steamboat held to the same extra | reading 1 only: shows what the average with HRRR adds |
| Ours with each mountain's lean taken out | inches fallen over inches said on 2"+ mornings of the *other three* winters, held toward 1 by 20". The one change tried |

**Reading 1, which mountain.** On storm evenings, 3"+ said by us or by NBM alone at any of the four, everyone goes somewhere. Inches reported there, less the longer drive's extra: ours less each of the others.
**Reading 2, go or stay.** The share of our GOs that were good. Then good days a winter against each habit given *as many days as ours*, its own highest numbers of the four winters.
**Reading 3, the line.** GO at 3, 4, 5, 6, 7 or 8" said. A wasted trip and a good morning missed at home count one mistake each. Each winter gets the line the other three pick; mistakes at 6" less mistakes at that line.

| Word | When |
|---|---|
| **Better / Worse** | the whole 95% range on one side, and three of the four winters that way. Told as worth acting on only from 0.5" a storm evening, or one good day (or mistake) a winter |
| **No difference shown** | the rest |
| Our GOs: **Mostly right** | 60%+ good and the range above 50%. **Mostly wrong:** 40% or less and the range below 50%. Else **About even** |

Ranges: ten-day blocks redrawn whole inside each winter, 2,000 times. **The answer he gets:** for the mountain, reading 1 against always Winter Park and against the highest NBM number; for the day, the word on our GOs. The other comparisons explain those. A word in reading 1 that is another one at 0" extra is told as resting on the 3" guess.
**Printed beside, deciding nothing:** good mornings by mountain; trips to the wrong mountain, trips for nothing and near misses (4 to 5"); by mountain sent to and by winter; and how often our first pick beat our second when their numbers were under 1", 1 to 3" and 3"+ apart.

| What comes out | What follows |
|---|---|
| Ours Worse than a habit | Aybars is told, and the pick by number is put up for change |
| The line, or the lean taken out, Better | put to him as a proposal; for a lean, only after April's check that NBM's new version still has it (§76), since a factor from the old one doesn't carry over |
| No difference shown | the page says these four winters can't tell them apart, with the range. "Does as well" only if the range stays under 0.5" or one day |
| Under 1" apart, our first pick (less the longer drive's extra) brings more in under 60% of the evenings they differ, and the range takes in 50% | a proposal that updates say "either" and choose by drive, terrain and wind |

**What it can see** (`tries`, invented reports, 200 a world). If snow fell round our numbers, ours reads Better than always Winter Park every time in both readings, and than the highest NBM number in 90% of tries in reading 1. Reading 2 can hardly tell ours from the highest NBM number or from the lean taken out (1%). If the mountain were pure luck, the longer drives alone make ours read Worse than Winter Park in reading 1 (98%), and Better than the highest NBM number (100%) with no skill at all, because NBM's highest is Steamboat on 174 of 201 storm evenings and ours on 67. So that second word says whether the extra is charged, and only the 0" page and the same-extra line speak of skill.
**Weak spots, known now.** Inches only: no wind, crowd, closed road or surface. Steamboat is 61 of our 90 GOs before any report is read, so its extra and its summit number carry much of the answer. Reading 3 counts every missed morning, though he wouldn't go out on all of them. NBM changed in May 2026: habits and lines read on it are about the old version. A habit's highest days are picked knowing the whole four winters' forecasts. In daylight time the number lacks one of the 24 hours. Four winters.
**Review (Dec 29, a different model, before any report was read):** three wordings mended (what "no difference" may be told as, which comparison is the answer, which evenings are lost), a range beside the close picks and a mark on gains too small to act on added; it matched the evenings, the numbers and the GOs with code of its own.
Code: `research/day_trips.py` (`counts` and `tries` open no amount; `read` refuses without `--reviewed`). Tests: `pipeline/test_day_trips.py`.

## 87. What did the evening miss before Winter Park's and Steamboat's big surprises? (rules fixed Dec 30 2026, revised the same evening after review, before any trait of these evenings was sorted by what fell)
**Why.** §81 found 39 mornings in four winters when a Colorado mountain reported its bar and the evening's number had it at none of the five; 20 were at Winter Park and 15 at Steamboat. Nobody asked what those evenings had in common (`IMPROVE.md`, Dec 28 2026). **Gate:** whether an update can say, the evening before, "the number is under 6", but evenings like this one beat it more often". **Next use:** the first Colorado storm said as 2 to 6". Anything the updates would say needs Aybars's yes, with a rerun on this winter's newest forecasts.

**Already seen, so not blind.** The counts above. §76 sorted the next morning's number by 700 mb temperature and wind on the same four winters, every size together: at Steamboat cold storms brought 1.39 and northwest ones 1.30 of what the number brings on other days, mild ones 0.78; at Winter Park the mildest third 0.76 and the windiest 1.13 (not shown), but from two mornings out the windiest there 1.34 and 1.31, which holds in older winters. So temperature and wind here are the same reports asked a narrower question, and a yes for them at either mountain is **no second proof**. §19 (northwest at Steamboat, NBM alone) read "Not shown". Never sorted by: the other five traits.

**Evenings:** §81's uncalled ones and its number, unchanged, at Winter Park and Steamboat, each mountain by itself, where that morning has a report that isn't an estimate (private file, read where it is). **Surprise:** that mountain reported 6"+. **Ordinary:** it reported less.
**Eight traits, all known by about 2 pm Mountain the day before,** the hour the 18z runs are in:

| Trait | From |
|---|---|
| Temperature; how far north the wind comes from (the cosine of its direction); wind speed | the American control run at 700 mb over the report's 24 hours, as in §76 (wind from Steamboat's point for both) |
| How far apart HRRR and NBM are; HRRR over NBM | their 18z runs, to 5 am |
| Snow due in the 6 hours after the report (a storm that may come early) | NBM 18z |
| The number's rise since the morning run | NBM 18z less 12z, the same hours |
| The highest number at the other four mountains | §81's number |

**1. How near was the number?** At each size of the number (cuts at 0.05, 0.3, 1, 2 and 3", at Steamboat also at 4"): how many evenings, how many got 6"+. A count, no test.

**2. What else sets them apart?** A surprise is more likely when the number is 5" than when it is 0, and so is every sign of a storm, so each surprise is set only beside **ordinary evenings of the same mountain and the same size of number**. All of them, not one each as the backlog item asked: one each throws most of the evenings away. One each, the nearest number, is used in part 4.
- **The measure:** of a surprise and an ordinary evening of that size, how often the surprise has the higher value; 50% is nothing. Surprises on mornings in a row at a mountain are one storm, and only its first morning counts.
- **Chance:** the surprises dealt again 4,000 times among the evenings of the same mountain and size. The list is eight traits at Winter Park, at Steamboat and at both together: 24.

| Word | When |
|---|---|
| **Stands out** | one this far off *anywhere on the list* comes up by chance under 1 time in 40, and at least three of the four winters lean that way (each beside its own winter's evenings; a winter with under two surprises has no vote). At both together, each mountain by itself must lean the same way too |
| **Lead** | the same, but only by itself under 1 in 20. A page of nothing holds about 0.8 |
| **Not shown** | the rest |

- **The two winters before** (2020-21, 2021-22; NBM's hours aren't saved): the same with HRRR's 12z run as the number, for temperature, wind and the neighbors. Same side and by itself under 1 in 20 one-sided: "holds"; the other side: "goes the other way"; else "can't tell". §76 has read these winters' temperature and wind too.

**3. Could it be used?** For whatever stands out or leads: of the evenings with a number of 2"+, the third of that mountain's evenings on the surprises' side, and the rest. **Worth proposing:** it stands out, it doesn't go the other way in the older winters, at least 5 of those evenings and at least 1 in 4 of them got 6"+, and that is at least twice what the other evenings of the same sizes would give. Every surprise counts here. It picks the trait and grades it on the same evenings, so it flatters, and the card has to say so.

**4. After the storm (described, decides nothing).** Each surprise beside its one ordinary evening of the nearest number: the traits' averages; how many had a wind from the east side; gauge water before the 18z runs (11 am, noon in daylight time) and after, beside HRRR's water after; inches of snow to one of gauge water. It says whether the miss was water or fluff, and before or after the evening's runs. Also how often the morning before had no report, since one report may then hold two days.

**What follows**

| | |
|---|---|
| Worth proposing | a words-only line, on a card for Aybars, with a test copy on this winter's newest forecasts. No number or call moves |
| Stands out but no use; a Lead | told; the eight traits are read once more on this winter's evenings with the Apr 30 2027 reads, whichever they are, only at the mountain and side named here |
| Nothing | said plainly, with how big a tie could still hide |

**What it can see** (`tries`: 100 invented sets of 20 and 15 surprises, likelier the higher the number, on the real evenings; no report's amount read). "Times" is how much the odds rise from the evening with the lowest value of a trait to the one with the highest:

| Times | Stands out, both together | Stands out or Lead, both together | The same, Steamboat alone | A page with anything that stands out |
|---|---|---|---|---|
| 1 (nothing there) | 0% | 4% | 3% | 2% |
| 4 | 16% | 57% | 22% | 22% |
| 8 | 50% | 94% | 60% | 53% |
| 16 | 73% | 96% | 74% | 74% |

It was made with the number's rise, which hardly follows the number's size, and with the two mountains' surprises on their own dates, so it is a little kind. So only a strong tie can stand out; "Not shown" is weak evidence that nothing is there.
**Weak spots.** Four winters and 35 mornings, some of them one storm at both mountains, which the dealing takes as two: with 10 of 15 shared, a page of nothing holds something that stands out 5 to 7% of the time and not 2 (the page prints how many are). The number still varies a little inside a size, which the traits that follow it (HRRR and NBM apart, the neighbors) can borrow from. The evening's number stands in for our call, and the old NBM made half of it. In daylight time the report's first hour is in no run. Weather is one coarse run, up to a day old. Steamboat's report is mid-mountain and we forecast the summit. Reports are read by hand and settle.
Code: `research/surprise_traits.py` (`counts` and `tries` see only whether a report exists; `read` refuses without `--reviewed`). Tests: `pipeline/test_surprise_traits.py`. (Section 84 in commits up to 0f43614.)
**Review (Dec 30, a different model, before any amount was read):** it worked out the number and all eight traits again for 13 evenings with its own code and they matched. Mended on its word: the size under 1" was so wide that surprises drawn from the number alone made something stand out on up to 12% of pages, hence the finer cuts; a winter's surprises were set beside every winter's evenings; the code offered a Lead as worth proposing; "worth proposing" compared big numbers with smaller ones; §76's windy storms at Winter Park were left out.

## 88. How long will I-70 take, by kind of day and forecast snow? (rules fixed Dec 29 2026, before any drive time was set beside a day kind or a forecast)
**Why.** §84's car counts couldn't say how slow a busy hour is. The owner of denverdavis.com/i70 let Aybars use the record (Dec 29: fine, "don't crash the website"): measured minutes between C-470 and Silverthorne, both ways, since February 2022. **Gate:** whether the app may say when I-70 will be slow, the evening before. Nothing goes in without Aybars's yes.

**Data.** Half-hour averages as the page serves them, one small request every few seconds, kept in project files and never in this repo. An open road is about 50 minutes. **Slow** = 75 minutes or more. A half hour with no reading (closed, or no data) isn't scored; it is counted. Snow: NBM's hourly snowfall from the 00z run of the evening before (5 pm), the mean of Idaho Springs and the Eisenhower Tunnel, 1 to 9 am for going up, 8 am to 5 pm for coming home: under 0.5", 0.5 to 2", 2" or more.
**Days.** Dec 15 to Mar 31, winters 2021-22 (from February) to 2025-26. Half hours: 5 to 11 am going up at C-470, 11 am to 8 pm coming home at Silverthorne. **Seen already:** the page's table by weekday and hour (all three last ski seasons pooled) and two whole days, Jan 5 2025 and Jan 4 2026.

**Three forecasts of the chance of slow, for each half hour.** No number in them is tuned.
- *Weekday:* the share of slow days on that weekday, Monday to Thursday as one.
- *Kind:* the same for §84's kinds of day, drawn toward the weekday as if it held 5 more days.
- *Kind and snow:* the kind's chance, its odds moved by how much snow of that class moved them on all Fridays to Sundays and holidays (or on plain Mondays to Thursdays) at that half hour and the ones beside it, the move shrunk by days / (days + 10).

**Each winter is forecast from the other four, once.** Scored on Fridays, weekends, long weekends and holiday days by the mean squared miss of the chance (Brier). Redrawn by whole weeks, 2,000 times.

| Question | Passes if |
|---|---|
| A. Does the kind of day beat the weekday? | 5% smaller miss, smaller in 90% of redraws and in 3 of the 5 winters |
| B. Does forecast snow add to it? | The same, against *kind*, and against *weekday* too |
| C. Can the words be trusted? (the best that passed, else *weekday*) | "Likely slow" (50% or more) is slow at least 60% of the time, "clear" (under 10%) at most 10%, going up and coming home each by itself, each on 30 dates or more |

**D, printed beside.** A plan against a fixed clock, minutes and slow drives. Up: the latest half hour from 5:30 to 8 at C-470 under a 20% chance (else 5:30), against 6:00. Home: the first from 1:30 pm at Silverthorne under 20% (else 7:30), against 1:30, which is about leaving Copper at 1.
**What follows.** C passes: Aybars gets a mockup, with snow in it only if B passes. One direction passing gives a mockup of that one. Plain Mondays to Thursdays aren't scored, so they show typical minutes only. C checks that the words are honest, not that they are clever; A and B do that. C fails: he gets what was learned and nothing is offered for the app. Jan 3 2027 is described either way, from the chosen forecast fitted on all five winters and the past last Sundays; the rows by snow are only a description if B fails.
**Weak spots, known now.** Four or five of each holiday. Crashes and closures aren't foreseen, and closures are left out, so the worst days are understated. Minutes are the sum of the road at one moment, not one car's trip, and start at C-470, not Denver. A commercial feed (HERE) sits behind the page. NBM is a forecast and the road's surface isn't in here. The window for snow ignores the change to daylight time in March.
Review (Dec 29, a different model, before the reading): no leak or wrong hour found; the bars by direction, snow against *weekday*, Mondays to Thursdays and Jan 3's forecast were spelled out.
**Result (Dec 29):** A and B each gain 3.5%, short of 5%, so the forecast is the weekday's; its words pass going up and miss by a point coming home (`research/backtest.md`, "How long will I-70 take?").
Code: `research/i70_delay.py`.

## 89. Can a model trained on every mountain gauge in the West bring forecast water closer? (rules fixed Dec 29 2026, revised the same evening after review, before any of these forecasts was set beside a gauge here)
**Why (Aybars, Dec 29).** "I think my end goal, albeit crazy, is to have something like the AIFS, or opensnow PEAKS". This is the first step toward a small PEAKS: keep the global models as inputs, and learn from many gauges how
mountains change what they say. **Gate:** whether such a model is worth running quietly beside our number. Nothing here touches a forecast, a call or the app, and even a clear win only leads to a proposal.

**Why it could work where 13 tweaks to the chart did not (§25).** Those had two places. This has some 800 gauges with the ground around each, so it can learn what no single place can teach: how a wind direction, a cold or warm storm or
a steep slope upwind changes the water. **Why it may not.** §39 found that how much a mountain is under-forecast hardly changes from winter to winter, so one number a place already takes most of the gain. What is left is the part
that changes from storm to storm, and much of that is the forecast itself being wrong, which no terrain can mend. Published work: a neural network beat older statistics at every lead for daily water in the West (Hu and others 2023, Monthly
Weather Review), but on a 34-year archive of its own regional model. At places without a gauge, methods that borrow from many stations carry over better than ones built for a single station (arXiv 2609.07512, on temperature and wind speed). Tree
methods can't go past the biggest storm they were shown, and neural ones have done better on heavy rain (Pic and others 2025). OpenSnow says PEAKS 2.0 does the same job in the same order (coarse forecast, finer copy, station correction); its scores are its own.

**Seen before the rules were fixed.** §14 and §21 (these ensembles at six gauges, five of them in this test, on these same winters), §39 (the shortfall by gauge, winters 2021-22 on). From these files: shapes, blanks and gauge counts only.

**What is compared.** Water at the gauge, inches; not snow. The ratio is a later step with its own test.
- **Truth:** every SNOTEL gauge in the eleven western states, the day's rise in accumulated precipitation (AWDB `PREC`), 08z to 08z, Nov 1 to Apr 30: day D is the reading dated D less the one dated D-1, and runs from 08z on D to 08z the next day; a run's day k is its date plus k. A fall of 0.1" or less is a zero; a bigger fall, a day over 10" or a missing end blanks the day.
  A gauge winter counts if 80% of its days are whole and its snowpack did not gain over 1.5 times what the gauge caught (a plugged gauge). A gauge is scored if it has a counted winter to train on and one to test on.
- **Forecasts:** ECMWF and GEFS ensembles, 00z, every member, 0.25 degrees (dynamical.org, CC BY 4.0), read as in §14. A run missing either is left out for everyone.
- **Two windows, never pooled: each of days 1 and 2 alone (24 hours), and days 3 to 5 added up (72 hours). Days 3 to 5 is the main one**, as in §14: it is when a trip is decided.
- **Terrain:** AWS Terrain Tiles (public), about 235 m a pixel at 40 N. The archive holds no model ground, so the ground averaged over 30 km stands in for it. **PRISM** 1991-2020 normals, 4 km (free to use with credit).

**Winters.** Forward only: no method sees a winter at or after the one it is scored on. Every choice is made on 2020-21 to 2022-23, each left out in turn. **Scored once: 2023-24, 2024-25 and 2025-26**, each with all winters before it to learn from.
- *Model versions.* GEFS stayed at version 12. ECMWF's ensemble went from 18 to 9 km in June 2023, so 2023-24 is learned from the old version only: the hard case a live model meets at every upgrade. The older and newer winters are told apart by an input.
  The simple factor gets the same chance (below). ECMWF changed again in May 2026: this fall (Nov 1 to Dec 28) is printed as a description.

**Two tests.**
- **A, known gauges, a winter never seen.** What we would run: our mountains have gauges near.
- **B, places never seen either.** Six groups, each left out in turn: every gauge within 40 km of Alta, Jackson, Winter Park, Copper, A-Basin or Steamboat (**"our mountains"**), and the rest in 2 by 2 degree squares dealt at random (seed 84) into five. Gauges within 50 km of any left-out gauge
  are kept out of training too, so no neighbor leaks. Nothing measured at a left-out gauge reaches a method; its record is used only to score.

**The methods.** Each gives one number, its expected water. All of them aim at the average, none at the middle.
- **Raw:** half ECMWF's average, half GEFS's.
- **The bar in A, a gauge's own factor:** each ensemble times its factor for that gauge and window (gauge total over forecast total), then half and half: §14's recipe. Made four ways: from all earlier winters, or only those since June 2023 where that gauge has any; and each of those as it is or
  **trimmed**, times a multiplier by forecast size (ten sizes, in shares of the gauge's usual; gauge total over forecast total in each, all training gauges together; worked out once, on all earlier winters). **The model must beat whichever of the four scores best, window by window and score by score.** The trimmed ones are there because forecasts this far out overshoot
  when they are big; mending only that isn't knowing mountains.
- **The bar in B, a terrain guess:** (i) the factors of the ten nearest training gauges at least 50 km away, by distance, moved to the place's height above the model's ground (reach and height slope fitted each time on the training gauges and winters, by hiding each gauge in turn); (ii) PRISM's Nov to Apr water over the forecast's own average there, times one number for the West. Each as it is and trimmed; again the best of
  the four, score by score. PRISM read most of these gauges when it was made, held-out ones too, so (ii) has an unfair edge. It is kept as a hard bar only: **nothing the model or its twin sees comes from PRISM.**
- **The model:** boosted trees (LightGBM, ordinary processors) that start from a number and learn a multiplier (Tweedie loss, which aims at the average, so it isn't paid for calling low). The start is fixed now: in A the gauge's factor from all earlier winters, untrimmed; in B guess (i), untrimmed. For a training row the start is made the way it will be at the test:
  from winters other than the row's own, and in B from gauges at least 50 km from the row's.
  Inputs: the start; both ensembles' averages, spread and share of members over 0.1" and 0.5"; the lead and the date; the days on either side; the forecast at the grid points around; wind direction and speed from ECMWF's 500 and 850 mb heights; the layer's temperature (their thickness) and curvature. **Terrain inputs:** the gauge's height, and its height above the ground averaged over
  10, 30 and 60 km; the slope into the wind at 5, 20 and 60 km; the highest ground upwind within 50 and 150 km. No latitude, longitude, name or state, so it can't just memorize a place. Left out: moisture (the forecast's own water carries most of it; it would add a third to the pull). The 850 mb wind is worked out below ground over much of the Rockies, so it is a hint at best.
- **Its twin without terrain (the second bar):** the same trees, settings and start, the terrain inputs taken out. It says whether knowing the ground added anything.
- Choices allowed on the choosing winters, by the squared miss of score 1, A and B together, one setting for all: tree size, number of trees, learning speed, Tweedie power. The pick is the smallest average, over both tests and both windows, of a try's squared miss over the first try's. Every try is logged with its number.

**Scores.**
1. **Average miss,** every day, dry ones too; each gauge's divided by its own average water a window (all six winters, the same for every method), then all gauges alike. **Gain** = 1 minus the model's miss over the bar's. **The squared miss,** divided by that average squared, is read the same way and must agree: an average miss alone can be made smaller with no skill, by shading light days down.
2. **Big days, on their own.** A gauge's big day (or 72 hours) is the top 2.5% of its Nov to Apr windows over the six winters, and at least 0.5".
   - **Catches:** each method names as many big windows at a gauge as there really were (its own highest forecasts in the scored winters). The share it gets right. Every method names the same number, so calling everything high or low can't help.
   - **Size:** on the days a big one fell, forecast over gauge. Every method falls short here, because the days are picked by what fell; it is a guard, not a prize: the model may not be more than 0.03 below the bar (or below 1, where the bar itself is over 1).
   - **Said big:** where a method's number itself reaches the gauge's big mark, how often one came and the forecast over gauge there. Printed.
Ranges: 95%, whole 10-day blocks redrawn within each winter, all gauges together, 2,000 times, seed 84. The bar is the best of its four inside each redraw.

**What it is called.** Read for each test and window; days 3 to 5 decide. "Closer" means, against the first bar: average miss and squared miss both 5% smaller or more, both ranges clear of 0, both ahead in at least two of three winters, and total water within 5% of the gauges'. The first that fits:
- **Dud:** the gain over the first bar is under 2% on either miss.
- **Tie:** not closer.
- **Closer by calling low, not a win:** closer, but big catches behind the first bar with the range clear of 0, or the size guard failed.
- **Win on ordinary days only:** closer, and the catches' range includes 0.
- **Win:** closer, and big catches ahead with the range clear of 0.

Either win is marked **"from terrain"** if the average miss also beats the twin's with the range clear of 0, else **"not from terrain"**: still a better number, but no reason to build something bigger.
For the size guard and the catches, the first bar is the one of the four with the smallest squared miss.

**A proposal to run it quietly beside our number needs** Win in A at days 3 to 5, and at "our mountains", also in A, both misses smaller than the bar's and catches no worse (too few gauges there for a verdict of their own). A win in B alone says the model knows terrain and is worth more work, not that it helps where we ski.
A dud in A at both windows closes trees on these inputs. A bigger model is worth a graphics card only if B's win is "from terrain".

**Printed, no verdict:** each winter; Raw; the six groups; our six gauges one by one; the biggest inputs; results with the day's water taken as the larger of the gauge's and the snowpack's gain (gauges miss windblown snow). **Not compared: NBM.** Our archive of it is at the resorts' forecast points, not at these gauges, and from a run seven hours newer, so it isn't like for like.

**Weak spots.** Three scored winters, some 54 blocks. SNOTEL reads to 0.1" and sits in sheltered clearings, below the tops we ski; no gauge here is a resort stake. Two ensembles' averages smooth a storm whose timing is unsure. Tests of §14 and §21 used these winters, so they are fresh for this model but not for us.

**The pull:** about 95 GB read from a free public archive, about 70 minutes, under 1 GB kept. Aybars said yes on Dec 29 (card, "Read all of it"). Code: `research/mountain_model.py`.
**Order of work.** (1) These rules, reviewed. (2) Pull, counts only. (3) Scorer tried on invented data: a planted terrain effect is found, none is found where none was planted, a held-out gauge's record can't reach its forecast. (4) Choices on the first three winters. (5) One scoring run, one reading in `research/backtest.md`, reviewed.

## 90. Do AI forecasts bring mountain water closer, 3 to 5 days out? (rules fixed Dec 29 2026, revised the same night after review, before any AI forecast was set beside a gauge)
**Why (Aybars, Dec 29).** "Is there anything else worth trying here? Seems like the initial results were promising but underwhelming." §89 only corrected two forecasts we already had, and gained 2 to 3%. What is left is mostly the forecast itself being wrong, and no terrain mends that. So: put better forecasts in.
AI models learn the weather from past weather instead of solving it, and miss in other ways than ECMWF and GEFS do, so an average with them can beat each. **Gate:** whether an AI forecast belongs in the number we start from at 3 to 5 days. Nothing here touches a forecast, a call or the app.

**A second look.** The three scored winters were read once, for §89's model, and §14 and §21 used them for the ensembles. No AI forecast has been set beside a gauge in any of them. To pay for two candidates and the second look, **every range here is 99%, not 95%**, and even a win must hold on days nobody has seen (below).

**Known before the rules were fixed.** §89's result and its choosing winters. GraphCast's own papers say it beats ECMWF's single run on most scores but says the heaviest rain less often. From these files: shapes, blanks, water averaged over all gauges for four runs, and how those four lined up with ECMWF's; never beside a gauge.

**Forecasts.** 00z, days as in §89 (day k is 08z to 08z), water only, bilinear, a day below zero counts as zero.
- **GraphCast**, the operational version, started from ECMWF's analysis, one run, 0.25 degrees, 6-hour water (NOAA's public archive, made by CIRA), runs from Jan 1 2022. It learned from weather up to 2021, so every run here is weather it never saw. This is the AI model that is judged. The archive is mostly remade later from that night's analysis, by several builds of the same model; which run came from which is saved, and each build's water over ECMWF's is printed.
- **AIFS Single**, ECMWF's own, one run (dynamical.org, CC BY 4.0), from Apr 1 2024. One whole winter to learn from and one to score: **described, never judged.**
- **ECMWF and GEFS** ensembles: the files of §89. Gauges, truth, counted winters, windows (days 3 to 5 added up, the main one; each of days 1 and 2) and scores are §89's too. Known gauges only (its test A). A run with no GraphCast isn't scored for anyone; the simple corrections still learn from it.

**Winters.** Chosen on Jan to Apr 2022 and 2022-23, scored on 2023-24, 2024-25 and 2025-26, once. Forward only: every factor and every tree learns from earlier winters alone.

**The bar.** §89's four simple corrections of ECMWF and GEFS (all earlier winters or those since June 2023; as it is or trimmed), the best of the four score by score and inside each redraw. They learn from all winters since 2020-21, more than GraphCast has: our present best against the newcomer.

**Two candidates.**
1. **The mix (the main one).** (1 - w) times §89's plain factor number, plus w times GraphCast times its own factor at that gauge (gauge total over forecast total, earlier winters). One w for the whole West in each window, from 0 to 1 by tenths, and trimmed or not: the pair with the smallest squared miss over the two choosing winters, each forecast with factors from the other winters before 2023-24, and trimmed by a curve from the other of the two (whose own GraphCast factor then has to come from itself, or the winter being forecast would leak in). In the scored winters the curve is learned on all earlier winters that have GraphCast, each with factors from the other winters before the scored one.
2. **The learned mix.** §89's trees and setting, untouched, starting from the mix (untrimmed), with GraphCast's water added to its weather inputs: the window's, the day before it, the day after it (days 1 and 2 only: the pull stops at day 5); and how far GraphCast sits from ECMWF's average, in units of that ensemble's spread. This is where "trust this model in this setup" can be learned. No terrain inputs: §89 found they add nothing.
   **Its twin:** the same trees on the same rows with no GraphCast anywhere, starting from §89's factor number.

**Readings,** each candidate and window on its own; days 3 to 5 decide. §89's scores and labels, with 99% ranges:
- **Dud:** under 2% closer than the bar on either miss.
- **Closer:** both misses 5% smaller or more, both ranges clear of 0, ahead in at least two of three winters, total water within 5%. Then **Win** (big catches ahead, range clear of 0), **Win on ordinary days only** (range includes 0) or **Closer by calling low** (behind, or the size guard failed), as in §89.
- **Small but real:** not closer by those bars, both misses 2% smaller or more with both ranges clear of 0, ahead in at least two of three winters, total water within 5%, the size guard held, and the catches' range not wholly below 0.
- **Tie:** the rest.

**The learned mix earns a label above Tie only if it also beats its twin** (both misses, both ranges clear of 0). If not, it reads **"Not from GraphCast"**: §89's trees could have done it alone.
**The one to use** is the learned mix if it has a label above Tie and also beats the mix (both misses, both ranges clear of 0); else the mix. Only the one to use leads anywhere below.

**What follows.** *Win or Win on ordinary days only, for days 3 to 5:* the same method, frozen, is scored once more on **Jan 1 to Apr 30 2027**, which nobody has seen: same w, trimming and tree setting, every factor, curve and tree learned from the winters through 2025-26. If both misses are again smaller than the best of the four corrections' and big catches no fewer than those of the correction with the smallest squared miss, Aybars gets a proposal to run it quietly beside our number. *Small but real:* GraphCast becomes an input of any later model; no proposal. *Closer by calling low, Not from GraphCast, Tie or Dud:* single-run AI forecasts of this kind are closed for water at these gauges; AI ensembles (§89, May 2027) stay open.
For any proposal the 48 gauges at our mountains must also show both misses smaller and catches no worse.

**Printed, no verdict.** Each model alone with its own factor; the miss at every w in the scored winters, so it shows if the choice was unlucky; each winter; our mountains and our six gauges; how alike the models' misses are; this fall (Nov 1 to Dec 28; ECMWF's newest version).
**AIFS, 2025-26 only:** alone, in GraphCast's place in the mix, and sharing its w with GraphCast half and half; every method's factors from 2024-25 alone, so that all have learned from the same one winter.

**The spring check (fixed Dec 29 2026, after the reading above and before any of its days fell).** Jan 1 to Apr 30 2027, days 3 to 5, the same gauges and scores. Three frozen mixes, 0.4 of the AI side each, untrimmed: **AIFS Single (the main one)**, GraphCast, and half of each. Factors: ECMWF and GEFS from all winters through 2025-26 (and the bar's four as before), GraphCast from its winters, AIFS from 2024-25 and 2025-26.
AIFS Single is the main one because it did best in 2025-26; we already read its ensemble every day, and the single run is as free. GraphCast's factor keeps to its own winters through 2025-26, and a gauge's usual and its big mark stay those of the six winters above.
**This bar is lower than the one above, and was set knowing the 3.9%:** 2% and 95% ranges, not 5% and 99%. One four-month season can't show 5% with a clear range, these days are new, only one mix is judged, and what follows is a quiet run and not a change to a number. Aybars is told so with any proposal.
**It holds if** the average and squared miss are both at least 2% smaller than the best of the four, both 95% ranges clear of 0, total water within 5%, and big catches no fewer than those of the correction with the smallest squared miss, and at the 48 gauges both misses smaller and catches no fewer. Then Aybars gets a proposal to run it quietly beside our number at our mountains, where it also meets NBM. If AIFS fails and either other mix holds, that is a lead, not a proposal.
AIFS changed to version 2 in May 2026, so its factor comes from the older ones: the hard case a live model meets.

**Weak spots.** One run has no spread, and a model trained to miss little smooths its big storms: the catches are there to show that. AIFS changed version in Feb and Aug 2025 and May 2026. Most GraphCast runs were made months later from that night's analysis: that leaks nothing, but nothing here shows when a run would have been in hand. A factor learned on one build is used on the next. SNOTEL's limits: §89.

**The pull:** about 45 GB of GraphCast (Aybars's yes, Dec 29, card "Read it") and 5 GB of AIFS; under 100 MB kept. Code: `research/mountain_ai.py`.
**The pick (Dec 29, choosing winters only, before the scored run): w = 0.4, untrimmed, in both windows.** Days 3 to 5, squared miss: 0.939 at w = 0, 0.896 at 0.2, 0.885 at 0.3, **0.881 at 0.4**, 0.884 at 0.5, 0.894 at 0.6, 1.002 at 1 (GraphCast alone); trimmed 0.885 at best. Days 1 and 2: 1.963 at 0, **1.878 at 0.4**, 2.028 at 1; trimmed 1.922 at best.
**Order of work.** (1) The pull, counts only. (2) These rules and the scorer reviewed, the scorer tried on invented data: a forecast with misses of its own is found to help, a noise forecast is not, a scored winter's gauges can't reach its numbers. (3) The choice of w. (4) One scoring run, one reading in `research/backtest.md`, reviewed.

## 91. Does HRRR bring the next day's mountain water closer than NBM, at every western gauge? (rules fixed Dec 29 2026, revised the same night after review, before any of these runs was set beside a gauge here)
**Why (Aybars, Dec 29: "Start").** Colorado day trips are decided the evening before. At five resorts our number for the next morning starts from the plain average of NBM, HRRR and Utah's RRFS chart, on evidence from 36 storms at a few places (§20). There are some 820 gauges and six winters to ask the wider question of. **Gate:** whether HRRR earns its place beside NBM the evening before, away from those five too. Nothing here touches a forecast, a call or the app.

**Not the first look.** §10 and §20 set HRRR's snow beside NBM's at up to six resorts (Colorado "not shown", storm nights leaned to the average), §6 HRRR beside its own older runs, and the three scored winters were read for §89 and §90. So **99% ranges**, as in §90. NBM takes HRRR in as one of its members, so part of what HRRR knows is already there.
**Known from these files before the rules were fixed:** shapes, blanks, and for four runs the West's mean water and how the models line up with each other; never beside a gauge.

**Forecasts, all water in inches.** One window: the gauge's day 1, 08z to 08z (1 am to 1 am MST), the day after the run's date.
- **HRRR** and **NBM**, both their 12z run, in hand by about 10 am the day before. The same hour for both is the point. Hours 20 to 44, both put together from 6-hour blocks and the two end blocks shared out by the hour, HRRR's too though it has hourly water, so neither gets sharper edges. HRRR version 4 all along (from Dec 2 2020; dynamical.org, CC BY 4.0). NBM: its own 6-hour water record (NOAA, public), versions 4.0 to 4.3 in every winter here.
  Each at the gauge is the mean of 1, 3 by 3 or 9 by 9 of its own cells (3 km in HRRR, 2.5 in NBM): for each model the box where that model alone, corrected, has the smallest squared miss on the choosing winters.
- **ECMWF with GEFS** (half and half, §89) and **GraphCast** (§90), 00z of the same date: twelve hours older, so nothing here says which model is better; they are in to see if older but different forecasts still add.
Truth, counted winters, factors, trimming and scores are §89's. Known gauges only. A day missing any of the four isn't scored for anyone.

**Winters.** Chosen on 2020-21 to 2022-23 (HRRR and NBM) and Jan 2022 to Apr 2023 (the four together); scored once on 2023-24, 2024-25 and 2025-26. Forward only; each model's factor at a gauge is gauge total over forecast total, all earlier winters it has, on days when both HRRR and NBM have a run (so those two's factors come from the same days; the older two learn from every day they have).

**The bar: NBM, the best of three,** score by score and inside each redraw: as it is, times its factor, and that trimmed (§89's curve on earlier winters).

**Candidates.**
1. **The pair (the main one):** half NBM times its factor, half HRRR times its factor. No weight is fitted: it is the plain average we already use, corrected.
2. **The four:** weights in tenths that add to 1 on NBM, HRRR, ECMWF with GEFS, and GraphCast, each times its factor. The set with the smallest squared miss over the two choosing winters that have GraphCast, each forecast with factors from the other winters before 2023-24.
No trees: §90 found they did not beat a fixed mix.

**Readings:** §90's labels, bars and guards (Dud, Tie, Small but real, Closer by calling low, Win on ordinary days only, Win), without the twin. The four is the one to use only if its label is above Tie and it beats the pair on both misses, both ranges clear of 0.

**What follows.** This is water at gauges, not snow on a stake, and NBM's water changed in version 5 (May 2026, six-hour records about 40% drier against HRRR in Colorado), so no factor or weight from here goes live.
- *Win or Win on ordinary days only (pair):* a proposal to test the NBM and HRRR average on **snow** at the resorts that still start from NBM alone, under its own rules.
- *Small but real:* the average at the five resorts has wider support; no proposal, the live trial's own reading (`TODO.md`) decides.
- *Tie or Dud:* gauges give HRRR no more than it has. If the pair is also behind NBM on either miss with the range clear of 0, the live trial's card gets a line saying so.
- *Closer by calling low:* as Tie.
- *If the four is the one to use:* the same steps by its label, and the write-up names which older forecast it was that added.
- The live average is not corrected. If the pair as it is does not also beat NBM as it is on both misses, whatever is proposed says the gain needs the correction.

**Printed, no verdict.** Each model alone, as it is and corrected; the pair uncorrected; every weight of HRRR against NBM; each winter; the four's weights; our mountains and our six gauges; states; this fall (Nov 1 to Dec 28, NBM version 5, factors from version 4: expected to misfit).

**Weak spots.** §89's on gauges. A day here ends at 1 am, a resort's morning report about 5 am. By evening an 18z run of both is in hand, fresher than this 12z. NBM has had four versions in these winters, HRRR one, which favors HRRR's factor.

**The pull:** about 16 GB of HRRR and 9 GB of NBM, both free. Code: `research/mountain_short.py`.
**The picks (Dec 29, choosing winters only, before the scored run).** Boxes: HRRR 9 by 9 cells (squared miss 2.205; 2.217 at 3, 2.252 at its nearest cell), NBM 3 by 3 (2.042; 2.057 at its nearest, 2.070 at 9). The four: **NBM 0.3, HRRR 0.2, ECMWF with GEFS 0.2, GraphCast 0.3** (1.677; the next dozen sets within 0.6%). On the same days NBM alone 1.973, the pair 1.885, HRRR alone 2.223, ECMWF with GEFS alone 1.847.
**Second half: the evening's run (added Dec 29 2026, after the 12z run was scored and before any 00z run was set beside a gauge).** Both halves score the same gauge days. The 00z run is the one in hand on the evening itself, 12 hours fresher than the 12z, and closer in lead to the live average (hours 0 to 24). That it is the run an evening decision has was missed when the rules were written.
So once more, the same rules word for word, with HRRR's and NBM's **00z run**, in hand by about 7 pm MST, for the gauge day that begins at 1 am that night: hours 8 to 32, the same five 6-hour blocks. ECMWF with GEFS and GraphCast stay the 00z runs of the day before, now 24 hours older; they are what is in hand anyway. Boxes and weights are picked afresh on the choosing winters.
**The picks for this half (choosing winters only, before its scored run).** Boxes the same (HRRR 9 by 9, 1.954; NBM 3 by 3, 1.775). The four: **NBM 0.4, HRRR 0.2, ECMWF with GEFS 0.1, GraphCast 0.3** (1.568; the next dozen within 0.6%). On the same days NBM alone 1.739, the pair 1.682, HRRR alone 1.952.
**This half answers the question in the title, and "What follows" goes by it.** The 12z half is printed as the older run. It is one look more at the same winters; the 99% ranges stay. Seen before this was written: the whole 12z result (pair "Dud"; the four closer by 5.0 and 11.7% but "Tie", its water 6% over; both on days that wrongly left out most dry ones).
**Mended after both halves were scored (Dec 29):** §89's trimmed correction had no number on days when many forecasts were near zero, and that dropped 42% of the gauge days here for every method. An empty size now has no knot in the curve (`trim_fit`). Same picks, scored again; `research/backtest.md` says what changed.

**Order of work.** As §90's: pull, counts only; rules and scorer reviewed on invented data; the choices; one scoring run, one reading, reviewed.

## 92. Does RRFS place the rain/snow line better than HRRR? (rules fixed Dec 29 2026, revised the same night after review, before either model was set beside any report of rain or snow, or any balloon)
**Why (Aybars, Dec 29: "Why wouldn't we do it now?").** Seth Linden says HRRR is better on total water and RRFS on the rain/snow line (§6, claim f; `playbook/model-trust.md`, "Inside 60 hours"). The second half has never been tested. It matters for warm Alta storms and for lower mountains.

**Seen before these rules were written:** which fields each model saved, one map of each (Jan 15 2024; RRFS also Nov 15 2026) for units and blanks, one day of Salt Lake City's airport reports and one balloon. No forecast beside either.

**What falls is the truth.** Hourly reports of rain or snow at every airport in the 11 western states that sends them (Iowa State's archive), nearest the hour, from 20 minutes before to 10 after. Rain or drizzle alone is rain; snow or snow grains alone is snow. Mixed, freezing, pellets and unknown are left out and counted. So is snow at 5 C or warmer, and rain at -2 C or colder: a sensor's slip.

**Forecasts.** Each model's 00z run (in hand by about 7 pm MST), every third hour.
- *The night before (main):* hours 12 to 33, 5 am to 2 am MST: each clock hour once.
- *Two days out (printed):* hours 36 to 48, where HRRR ends.

Both share one 3 km grid, so the cell is the same one, the nearest. A file missing from either drops that hour for both.

**Two stretches.** *This fall:* runs of Oct 1 to Dec 27 2026, the RRFS we use now (NOAA's pre-launch run until Nov 3, then the live one). *Early 2024:* runs of Jan 9 to Feb 8, an earlier version, for a check. HRRR is version 4 in both.

**Reading 1, rain or snow (the main one).** The model says snow where the airport stands above the model's snow level, else rain. Snow level = its highest freezing level less 200 m (650 ft): snow falls a bit below freezing level before it melts, about that far in published radar work. The same for both models, not fitted; 0 and 400 m are printed.
Only hours when the two disagree count, since then exactly one is right. **RRFS's share** = the part of those it got right. Its 95% range: 10,000 redraws of whole 3-day blocks (by run date), since a storm lasts days and covers many airports.

**Reading 2, the freezing level in feet.** Weather balloons at 00z and 12z at 19 western sites. Both models' highest freezing level against the balloon's highest crossing of 0 C, at hours 12 and 24 (main), 36 and 48 (printed). Only when some airport within 100 km reported anything falling within the hour before or after. Only when the balloon found its freezing level above the ground. A model's freezing level under the ground, which both work out the same way, counts as it stands. (Changed in review: the first draft also left out hours when a model's was under the ground, which hid a cold model's worst misses; cutting it off at the ground does the same.) The number: HRRR's average miss less RRFS's, and the same redraws.

**Reading 3, the model's own rain or snow flag.** At hours when both flag rain alone or snow alone. Printed only: the flag knows about evaporation, but at the height of the model's ground, not the airport's.

**Labels.** Under 200 disagreements or 20 blocks with one this fall: *Too few*. Range of RRFS's share this fall includes 50%: ***Can't tell***. Otherwise the model it favors is named:
- ***Better,*** if all of these are on its side too: the share at 0 and at 400 m; reading 2 this fall; the share in the interior (all but Washington, Oregon and California) this fall; early 2024's share.
- ***Leans,*** if any of them is not, and the write-up names which.

**What follows.** Nothing live changes. *Better* or *leans:* a proposal to Aybars for the wording of the "Inside 60 hours" line, for or against Seth. *Can't tell* or *too few:* the line keeps `[prior]` and says it was tried. In every case the write-up says how big the gap is: hours right out of all, and feet.

**Printed, no verdict.** Shares by state, for Utah, Wyoming and Colorado together, and two days out; which way each model misses (rain called snow, or the reverse); each one's share right of all hours; average miss and lean of the freezing level by site.

**This winter's held tests are untouched.** No water or snow amount is downloaded, and the scorer never says how often a model had rain or snow where none fell (§11, §18). Reading 3 prints how many hours it dropped, mostly because one model or both had nothing falling; it doesn't say which model.

**Weak spots.** If snow really falls farther below the freezing level than 200 m, as in dry air, reading 1 favors a model that runs cold; if less, one that runs warm. The 0 and 400 m lines are there to show it, and the write-up says which way each model leans against the balloons. Under the ground a model's freezing level is a guess at a standard 6.5 C a kilometer, which tilts reading 2 a little near the ground. Airports sit in valleys, mostly under 7,000 ft; a mountain's own snow level can sit lower than over the valley. Automatic sensors call some wet snow rain, which would favor a model that runs warm; reading 2 doesn't have that fault, and the balloons do go into both models' starting point, equally. One fall and one month, one run a day. RRFS's six-member ensemble, which the updates read, isn't tested, only its single run.

**The pull:** about 5 GB, free, not kept; the values at the airports and balloon sites are. Code: `research/rain_line.py`. **Order of work.** Pull with counts only; rules and scorer reviewed on invented data; one scoring run, one reading, reviewed.

## 93. Is the snow ratio in Utah's Little Cottonwood text files closer to Alta's stake than ours, and does their open model carry over to Colorado? (rules fixed Dec 30 2026, before any of these ratios was set beside a measured one here; §92 in commits up to ad0f66f)
**Why.** Aybars sent both files (Dec 29: "Is this tabular Utah hrrr output helpful at all"), then: "I'd love to know if there's anything we can use from this to apply anywhere else as well". **Gate:** at Alta, which ratio turns water into inches on the 15-day chart's first 84 hours, and which snow stands for HRRR in the next-morning average;
in Colorado, which ratio the boxes past NBM use. Nothing goes live from this section, and the text files hold one point and two models: a win for one in part 1 would still need its method for the chart's own ensembles.

**What the files are.** The University of Utah's `hrrrlccforecast_` and `gfslccforecast_` text, 00, 06, 12 and 18z, on their server since Jan 1 2026 (1,392 and 1,312 runs to Dec 30, some missing). Water at Collins straight from the model; ratio by machine learning ("UU RF SLR algorithm" on the GFS one). The HRRR file's header never changed, and its ratio by stake temperature looks alike from month to month, so no change of method was found.
**Seen before these rules, no snow report beside any of it.** On the test's own storm days, from the same stake water, the GFS file makes 23% more snow than ours and the HRRR file 4% more (middle gap by storm 22 and 6%). For one run at one point, Utah's point tool made 27.3" of the water the HRRR file made 19.8" of. Their paper scored the open model on 14 western mountain sites as a group (average miss 3.23, a little high).
Our ratio's GFS level was read once on this same winter (§24), so ours is not fresh there; theirs is.
§23 had seen that this winter's snow at the stake was the densest since 2004 (8.9 to 1 in all), so a fluffier ratio such as the GFS file's could be guessed to lose. Part 2's forecasts add up to 284" NBM, 158" HRRR, 176" Utah's HRRR file and 196" its GFS file, also seen.

**Part 1, the ratio alone, on the stake's own water.** Collins, days of 4 am to 4 am MST, Jan 1 to Apr 30 2026. Storms are §23's (days in a row with 0.10"+ of water, 0.30"+ in all): 10 storms, 28 of 29 days with every file. This fall and winter stay closed until Apr 30 2027. All three from the 06z run of the day, hours 5 to 29, the run Alta's next-morning number uses:
- *Ours:* Utah's published formula with Alta's bend and 0.94, on that same GFS run from NOAA's archive (`alta_chart_swap.by_hour`), weighed by the GFS file's hourly water. *Utah's GFS file:* its hourly ratio, same weights, so only the ratio differs. *Utah's HRRR file:* its ratio by its own water. A dry day takes the plain average of its hours; an hour printed 0:1 is rain and counts as no snow.
- A storm's miss is its inches by each ratio against the stake's, whole storm.
- *Ours* here takes each hour on the line between the run's 3-hourly steps; the app averages a step's two ends (0.1% apart over these storms).

**Part 2, the forecast.** The same 06z run's inches over those hours: NBM's snow, HRRR's own, Utah's HRRR file, Utah's GFS file. A morning is in if one of the four says 3"+; storms are such mornings in a row (14 storms, 31 mornings); a storm's miss is its mornings' average. Three pairs: Utah's HRRR file for HRRR's own snow; the same, each averaged with NBM (the live average also has the RRFS chart, which has no archive for that winter); Utah's GFS file for NBM. **The second pair decides,** since the average is what we use; the other two are descriptions. A day with a file missing ends a storm (10 of 120 are).

**Reading, each pair in both parts:** CLOSER if the average miss is 10%+ smaller and the 5th percentile of the gain, storms redrawn 10,000 times, is above 0; FURTHER if 10%+ larger and the 95th is below 0; else CAN'T TELL.
**What it can see** (`tries`, invented snow, storms off by 25%): if the GFS file's ratio were the true one it would be named CLOSER 28% of the time, the HRRR file's 16%; a wrong CLOSER 1 to 5%. **So CAN'T TELL is the likely answer.** That is part 1; part 2's odds were not worked out. What follows, for part 1's two pairs and part 2's second:
- CLOSER: read again on Apr 30 2027 on the storms of Nov 1 2026 to Apr 30 2027 alone, by these rules. CLOSER there too: proposed to Aybars. Anything else: closed.
- FURTHER: closed.
- CAN'T TELL: in part 1, closed if the middle gap by storm is under 10%, since the two then say nearly the same (already so for the HRRR file); otherwise, and in part 2, one read on Apr 30 2027 with both winters' storms together. CLOSER: proposed. Anything else: closed.

**Part 3, elsewhere.** Utah's ratio already reaches Colorado and Jackson by two roads: their published formula turns water into snow in the Colorado boxes past NBM and on Jackson's chart (`app_maps.UTAH`), and their RRFS charts carry their own. What is new is the group's model for the whole country (random forest, Pletcher et al. 2026, `github.com/mdpletcher/utahrfslr`), with its test set: measured ratios of volunteer observers, Nov 2022 to Apr 2024, each beside HRRR's column of air. The model never saw those winters.
- **Where:** Colorado west of 104.9 W at 2,400 m and up: 499 mornings, 15 observers. Jackson's valley (one observer, 66 mornings, 1,808 m) is printed, no reading.
- **What:** their model; the published formula as the app uses it (fitted to GFS, here on HRRR's air); that formula with Alta's bend, without the 0.94 that belongs to GFS at Alta; one ratio, the middle one (median) of all the other observers' mornings, the best a single number can do on an average miss. The set has no dates or water, so the score is the average miss of the ratio, and whole observers are redrawn (10,000 times, 95%).
- **Their model CARRIES OVER** if its miss is 5%+ smaller than the formula's **and** than the one ratio's, both ranges above 0. **ALTA'S BEND CARRIES OVER** if the same holds for the bent formula. **THE FORMULA EARNS ITS PLACE** if it beats the one ratio by 5%+ with its range above 0. Otherwise each: not shown.
- Printed beside, no reading: each one's average against the measured; rank match; of a heavy (under 11 to 1) and a lighter morning, how often it ranks the heavy one lower, beside temperature alone 400 m up (it sorts, it doesn't give the word). At Jackson the one ratio is that observer's own.
- **What follows:** CARRIES OVER makes a candidate, set beside this winter's Colorado reports by its own rules before it is proposed. If the formula doesn't earn its place, that goes to `IMPROVE.md` with its size, since the app uses it there.

**Weak spots.** Ten storms of one poor winter. Our own ratio's level was set on GFS's first hours, here it runs 5 to 29 hours ahead, as theirs does. The files print whole ratios and hundredths of water. Volunteers live in valleys and towns, 1,000 ft and more under the runs, and their snow has settled up to a day. Without dates, mornings of one storm count as separate at each observer, so the ranges are somewhat narrow.
**Built in** `research/utah_text_ratio.py`; tests `pipeline/test_utah_text_ratio.py`, invented data. **Order of work:** rules, code and tests committed; reviewed on another model; one read; `research/backtest.md`.
**Review (Dec 30, a different model, before the read):** outcomes without a rule, which pair decides, what was seen before, a baseline too easy to beat (an average where the middle value is stronger), and an unpickler that could be got around. All mended above. It found the hours, the parsing (5,575 hours) and the counts right.
**Done Dec 30:** read once at 83157c3. Part 1: the GFS file FURTHER, the HRRR file CAN'T TELL with a 6% gap, so both closed. Part 2, the pair that decides: CAN'T TELL, one read on Apr 30 2027. Part 3: their model and Alta's bend not shown to carry over; the formula does not earn its place in Colorado (`research/backtest.md`, "Utah's Little Cottonwood text files").

## 94. Three findings that never reached the forecast: the European's weight in Colorado, its single run beside our start, and Jackson's lean without a raise (rules fixed Dec 30 2026, before any of the three was scored)
**Why.** Aybars (Dec 29): "I feel like some of them end with 'significant finding' but no change to call or forecast. Please double check that we haven't missed something meaningful here that SHOULD be in our calls or forecast". Every reading was set beside the cards and the code. Most findings are in use or were left out for a stated reason. Three were real, bear on a number and never had the test that would settle it. **Gate:** the start of the most likely, 3 to 8 mornings out, in Colorado and at Jackson. Nothing goes live from here without his yes.

**Seen before these rules.** All these winters have been read for near relatives.
- *Part 1:* in Colorado the European's miss of the gauges' water was 18% smaller than the American's at days 3 to 5 (11 to 25) and 13% at days 6 to 8 (§14). On split storms there: 0.40" against 0.48" for the middle (39 storms) and 0.49 against 0.55 (42). Never tried on snow or against the middle outside splits. At Alta and Jackson, 70% European gained 0.7% (§25). In stretch C of §76, 34 to 46% of reports beat the middle.
- *Part 2:* at Kuchera's ratio the single run's storm total was 1.00 and 0.93 of what Steamboat reported in the two winters, and 0.81 to 1.45 at the other three (§33). Never set beside our start. This week's 12z 12/29 run gave 17" for January 2 to 4 where our call is 10", and Aybars asked why that changes nothing.
- *Part 3:* a mild Jackson storm brings 0.72 of what a cold one does for each inch we say on older winters and 0.65 on the recent six (§78). Today's start holds 0.72 of what fell under -11 C and 1.21 from -7 C up on the recent six, 0.81 and 1.28 on 18 older winters (`big-odds-after.md`; both read from five members). §46's lean, 3% a degree, passed its marks on the recent six **with a raise of 1.10**; on the older winters that pair scored 3.4% worse, and the lean was shelved with it. But those winters asked for a level of 0.88 by themselves, so what failed there may be the raise: with the level fitted to the other winters, the lean gained 1.8% over a level alone on the older ones (0.1 to 3.7) and 2.5% over today's start on all of them (0.5 to 4.3). The lean at today's own level, the one that could go live, was never scored.

**Part 1, Colorado.** Totals of 2 and 3 mornings in `fam_total.py`'s windows at Steamboat, Winter Park, Copper, A-Basin and Snowmass, six winters, each family at Utah's own level (§76). *Middle* is today's start; *70%* is 0.7 European and 0.3 American, one round figure fixed here from §14's sizes. A total counts when the two average 3"+. Marks:
1. the average miss is smaller, all five together, whole 95% range (ten-day blocks redrawn); 2. smaller in four or more of six winters; 3. smaller too with each start's level evened, resort by resort, on the other winters, so it can't win by being the lower of two; 4. of 6"+ and of 12"+ totals it keeps 90% of the right calls, and the share right falls by 2 points at most.
- **The smallest gain worth showing:** the miss 1% smaller here, the odds score 1% better in part 3, the miss 5% smaller in part 2, whose storms are one total in twelve. Under that, no, whatever the range says.
- All four and that size: GIVE THE EUROPEAN MORE, offered as the start at the five. Only the range fails: A LEAN, put to Aybars as his choice, said as a lean. Anything else: THE MIDDLE STAYS, and it isn't asked again on these winters.
- Beside, no reading: each resort, split totals by which family is higher, near and far, the European alone.

**Part 2, the single run.** 00z runs of 2024-25 and 2025-26 at Steamboat, Winter Park, Copper and A-Basin, its water at Kuchera's ratio at the stake, totals first due 3 to 6 mornings out, the two averaging 3"+. *Far over* our start: 1.5 times and 4" or more, the split's own rule. Mark: on those, the number **halfway up to it** misses by less than our start, whole range, and in both winters. A REASON TO GO UP: offered as a card, halfway. Else NOT BY ITSELF A REASON TO GO UP: the card "one more vote" stays, and what those storms did is told in words. The run belongs to the European family, already half of our start, so this asks what it adds beyond that. Beside, no reading: Steamboat alone, with and without a split, a quarter of the run mixed into every start.

**Part 3, Jackson.** Calls of 6"+ (§46's own, first due 4 to 8 out), today's start times 3% more for each degree colder than -11 C 400 m above the stake and 3% less for each milder (`big_odds.lean`), **no raise**: over all calls it moves the total by half a percent. Older: 18 winters, five American members at our level. Recent: six, our start itself. Marks: 1. the odds score is better on all winters together, whole winters redrawn, whole range; 2. no worse on the older ones; 3. better in four or more of the recent six; 4. the average miss no more than 1% larger in either group; 5. at most 15% of reports past either end on the recent six. All five: offered as Jackson's start. Anything else: words only, below, and April 30's grade of §46 stands as written.

**Words, whatever the marks say** (no number moves): a Jackson card like Steamboat's, mild and cold, since §78 already read temperature as a miss of its own; part 3's page gives the shares it would quote. And Winter Park's windiest third, 3 to 8 out, which §76 found (1.31 times; older winters 1.33) and never put anywhere: offered if reports of half again our number or more come at least 10 points more often there than on its other west-side mornings, all mornings of 2"+ said taken together. That is a description of winters §76 has read, not a second proof.

**What it can see** (`tries`, invented reports with misses shared by a storm): part 1, a truth at 50% European is never passed; at 70% it reads GIVE 28% and A LEAN 16% of the time; at 85%, 92%. Part 2: passed never when our start is right, half the time when the truth is halfway, 96% when the run itself is. Part 3: never with no lean in the truth, 26% with just this lean, 91% with twice it. So a no in parts 1 and 3 isn't proof of nothing.
**Weak spots.** Part 2 has two winters and about 27 spells, on last season's model, with first-hours air for its ratio. It has no level control: a start 1.25 times too low would pass it 1.5% of the time, 1.5 times 18% (the reviewer's trial; §76 puts the level at 0.82 to 1.04). Part 1's levels come from this fall's charts. Part 3 re-scores winters whose temperature table was already known; what is new is the size without a raise. The computed start only, not a call.
**Built in** `research/left_out.py`; tests `pipeline/test_left_out.py`, invented data. **Order of work:** rules, code and tests committed; reviewed on another model; one read; `research/backtest.md`.
**Review (Dec 30, a different model, before the read):** the words mark for Winter Park named no deciding row and gave no verdict; no smallest gain was set. Both mended above, with five smaller points. It rebuilt the counts, one total of each kind, the single run's snow and Jackson's half percent and got the same.
**Done Dec 30:** read once at 5fcc096c. Part 1: GIVE THE EUROPEAN MORE. Part 2: NOT BY ITSELF A REASON TO GO UP. Part 3: does not pass (1.0%, -0.1 to 2.0). Winter Park's words: offered, advised against (`research/backtest.md`, "Which findings never reached the forecast?").
**April 30 2027, fixed Dec 30 before any of this winter was opened here.** This winter's 00z runs (`alta_or_home.py pull`) and reports, November 13 to April 15, in `after`'s layout: the same five resorts and windows, totals where the plain middle and the 70% average 3"+, Winter Park's east-wind cut in every start, no rounding. Smaller or larger is by the average miss.
(a) *70% against the plain middle:* it stays unless it misses by 2% more or worse. One winter's range will be wide, so none is asked for. (b) *The European alone against 70%, everywhere:* proposed if it misses by 1% less on this winter, and on the seven winters together with the whole range on that side, and keeps 90% of the right 6"+ calls on the seven. (c) *The European alone against 70%, only on splits where the American is the higher:* proposed if it misses by 10% less there on this winter, and its share right at 6"+ there on the seven winters (both over either) is no more than 2 points lower. If (b) passes, (c) isn't asked.
(d) *A quarter of the European single run at Kuchera's ratio mixed into the start in use,* first due 3 to 6 out, at part 2's four resorts: proposed if it misses by 2% less on this winter, and on the three winters together by 2% less with the whole range on that side. Anything else: closed.

## 95. Is HRRR too dry in its first hours at our mountains, and is a run six hours older closer? (rules fixed Dec 30 2026, before any of these runs was added up or set beside a gauge; §94 is another open pull request's)
**Why (Aybars, Dec 30: "a deeper dive on academic research").** Bytheway and others (2024, Journal of Hydrometeorology, doi 10.1175/jhm-d-23-0158.1) set HRRR beside Colorado's SNOTEL gauges over two winters. Its first hours, strung together run after run, held 55 to 65% too little water; its hours 5 to 12 and the plain 24-hour forecast 25 to 30% too little. They suspect the radar data each run starts from (radar sees little in these mountains) and the time a run needs to build up its own clouds.
Nothing here had looked at that, and we lean on those hours just when it is snowing: the 4 am alarm's night is hours 1 to 8 of HRRR's 00z run (to 7 in daylight time) and 1 to 4 of its 1 am run (`pipeline/surprise_check.py`; it also reads the 18z run to hour 18 for the evening, and the 1 am run to hour 11 for the rest of the morning), and the page of hours, the rest of a falling storm and the short-range view take the newest run too. **Gate:** whether those hours should be filled in, or come from an older run. Nothing here changes a forecast, a call or the app.

**Not a repeat.** §6 set whole days 1 and 2 beside each other, §91 hours 8 to 44. No test here has read hours 1 to 6 on their own.
**Seen before the rules were fixed:** the paper's numbers above, and shapes and blanks of the files. No total.

**What is compared, water in inches.** HRRR version 4, all four long runs a day (00, 06, 12, 18z; dynamical.org, CC BY 4.0), the mean of 3 by 3 cells at each gauge, by the hour. A gauge day (08z to 08z, §89's truth, counted winters and blanks) is put together from 24 hours four ways, **every way holding the same 24 hours of weather**: from hours 1 to 6 of the newest run by then (**newest**), 7 to 12 of the run before (**6 h older**), 13 to 18 (**12 h older**), 19 to 24 (**18 h older**). A day missing any of the four is out for all.
**Where.** Main: SNOTEL gauges within 40 km of Winter Park, Copper, A-Basin or Steamboat ("Colorado"), where the alarm and the hours page are used. Printed: near Alta, near Jackson, and every gauge read (413, Utah and Wyoming to Colorado).
The 3 by 3 mean decides; the nearest cell is run too and printed, with no say.
**Winters.** 2020-21 (from Dec 3) to 2025-26. Test 1 reads all six. Test 2 scores 2021-22 to 2025-26, each with only the winters before it to learn from.

**Test 1. Is the start dry?** Total water of *newest* over *6 h older*, Colorado. This is model against model on the same hours, so a gauge's own faults can't touch it.
- **Dry start:** 0.85 or less, and its range wholly under 0.95. **No dry start:** the range wholly over 0.95. **Unclear:** the rest.
- **Which hours:** for each hour h from 1 to 18, the total at hour h over the total for the same clock hours at hour h + 6. A **dry hour** is one under 0.90 with its range under 1.
- It means drier than the same run's later hours, not drier than the truth; a wet spell in hours 7 to 12 would read the same, so hours 13 to 24 are printed beside it.
- Printed: each way's total over the gauges'. Gauges catch too little in wind, so a forecast that matches them is still a little dry.

**Test 2. Which knows more, once each is brought to the right level?** Each way times its own factor at each gauge (gauge total over forecast total, earlier winters). §89's average and squared miss, each gauge's over its own usual, then all gauges alike.
Levels are taken out first because a dry forecast wins on the average miss with no skill at all. If Test 1 says "Dry start", *newest* here is the filled run below: on invented runs of equal skill, hours that count unevenly made the newest look worse than it was. As it is, it is printed too. Under "Unclear" it stays unfilled, so a win for the older run there may be only that.
- **The older run knows more:** *6 h older* has both misses at least 2% smaller than *newest*, both ranges clear of 0, and is ahead in at least three of the five winters. **The newest knows more:** the same the other way. **The same:** the rest.
- **Guard, big days:** §89's catches (the top 2.5% of a gauge's days and at least 0.5"; each way names as many as there were). If the one that "knows more" catches fewer with the range clear of 0, it reads "the same".

**The filled run (only if Test 1 says "Dry start").** *Newest*, with each dry hour among its six divided by its share in Test 1's table, the table made on earlier winters alone, one set, Colorado's, used for the printed places too. Its total over the gauges', and over *6 h older*'s, is printed by winter. It **holds** if in each of the five winters its total is within 10% of *6 h older*'s.

**What follows,** the first line that fits:
1. *Dry start, and the older run knows more* (whether or not the fill holds): the alarm's four past winters (§81) are run again with the older run's hours in place of the dry ones, under rules of their own, on HRRR's snow and not its water. Then a proposal to Aybars if it helps.
2. *Dry start, and the fill holds:* the same rerun with the dry hours filled.
3. *Dry start, the fill doesn't hold:* a caution for whoever reads a new run mid-storm; no number changed.
4. *No dry start or Unclear, but the older run knows more:* recorded as a lead for the hours page, no rerun of the alarm, whose trouble would then not be a dry start.
5. *The rest:* recorded, closed. The paper's finding does not carry to how we read HRRR.

**Ranges:** 95%, 10-day blocks redrawn within each winter, all gauges together, 2,000 times, seed 95.
**Weak spots.** Water, not snow, at sheltered gauges below the tops. Only the four long runs a day; the alarm's 1 am run is a short one, taken to start the same way. NBM takes in HRRR and may share the fault in its own first hours: not tested. SNOTEL's tenth of an inch is why the reading is by day and not by the hour.
**The pull:** about 12 GB read from a free public archive, 4 minutes, under 200 MB kept. Code: `research/hrrr_first_hours.py`.
**Order of work.** (1) The pull, counts only. (2) These rules and the scorer reviewed, the scorer tried on invented runs with a known dry start. (3) One reading in `research/backtest.md`, reviewed.

## 96. Would the 4 am alarm have pointed at more surprises with HRRR's dry first hours filled in? (rules fixed Dec 30 2026, before any filled number was set beside a report)
**Why.** §95 found HRRR's hours 1 to 6 about a quarter short of water at our Colorado mountains, and the alarm's night leans on them. **This runs past §95's own stop:** its fixed fill had to come within 10% in all five winters and was 11% short in one, so by its rules the alarm was not to be replayed. Claude put it to Aybars as a test only; the coordinator, a Claude session and not Aybars, said go ahead (Dec 30) because nothing live changes. **So whatever this says is a lead,** and the live alarm moves only on Aybars's yes.
**Gate:** whether to offer Aybars the fill for the live alarm's hint. **Next use:** the first night after a yes.

**Not blind to:** all of §81 on these same four winters. The live hint (runs at two thirds of the bar, or gauges at 0.35") pointed to 27 of 39 surprises on 68 nights, so 12 are left to find; the runs' part alone found 22. Raising the runs can only add nights, never lose a surprise, so more found is no news by itself: what matters is how good the added nights are.
**Seen before the rules:** the shares below (forecast against forecast). No report was opened.

**HRRR's own snow** at the resorts' nearest cells is short like its water. Added up over five mountains, Dec 3 2020 to Apr 15 2026: the 00z run to 1 am (hours 1 to 8, 7 in daylight time) over the 18z run's snow for the same hours, and the 1 am run's four hours over the 00z run's for the same.

| Winter | 00z run to 1 am | 1 am run's four hours | Used on it, from the winters before |
|---|---|---|---|
| 2020-21 | 0.76 | 0.78 | |
| 2021-22 | 0.77 | 0.74 | |
| 2022-23 | 0.78 | 0.73 | 0.77, 0.75 |
| 2023-24 | 0.71 | 0.68 | 0.77, 0.74 |
| 2024-25 | 0.70 | 0.59 | 0.75, 0.72 |
| 2025-26 | 0.89 | 0.51 | 0.74, 0.70 |

**The fill.** Each of the two pieces divided by its share, one pair for all five mountains, learned from every winter before and none after. HRRR is half of the night's number, so half of what it adds goes in. NBM, the gauges, the day before and the **evening's number are left alone**: the evening stands for what had been said, and nothing said is filled. (It holds the 18z run's own dry hours, so a few "surprises" may owe something to that.)
**Mornings, mountains, bars, reports, surprises:** §81's, unchanged.

**The reading: the live hint as it is, and filled.** Among the nights the fill adds:
- **Points at more:** 3 or more of the 12 surprises left, and at least 1 added night in 3 is one.
- **A little:** 1 or 2 more, and at least 1 added night in 3.
- **No help:** the rest.

One in three because the hint as it is is right 4 nights in 10, and a hint costs a stake reading at 3:40 am, not a wake-up. Of the nights it passes over now, 12 of 428 are surprises, so by luck alone one in 36 would be.
**Control:** the runs' line lowered, with nothing filled, until it points to at least as many nights. If it finds as many surprises, the reading carries "but no better than a lower line", and the fill is not offered; a lower line is then the simpler thing, and it would need a test of its own.
**Printed, with no say:** every added night with its numbers and the mountains at the bar; by winter; §81's rules 1 and 4 and its fair figure (each winter by the rule picked on the other three, bar: a third caught) with the fill; how many inches the fill adds.

**What follows.** *Points at more*, and better than a lower line: offered to Aybars as a lead, with the control beside it. Anything else: recorded, closed; the alarm stays, and the caution of §95 stands.
**Weak spots.** Twelve surprises are all there is to find. The report stands for the stake, which was never tested. The shares differ by mountain (Steamboat's are the lowest, 0.69 and 0.53) and by winter; one pair is used because §95 allowed one. The older run's own hours 7 to 9 are a little dry too, so the fill leaves some out. Four winters already read once. "The live hint" is §81's rebuild of it, whose gauges were cleaned with later hours. An added night counts as right whichever of the five mountains got the snow.
**Review (Dec 30, a different model, before any report was read):** no error; it worked out the shares and two filled nights again on its own; its three smaller points (the control has a say, two limits, the fair figure's bar) are in.
Code: `research/alarm_filled.py` (`counts` opens no report; `score` refuses without `--reviewed`).

## 97. Do the Weather Service's written peak forecasts bring our snow number closer? (rules fixed Dec 30 2026, before any of these forecasts was set beside a report)
**Why.** Aybars (Dec 30): "And if possible to get historic data too we should look into that", then "Do the comparisons". The Denver, Riverton and Salt Lake offices print their own grids at named peaks, and Iowa State keeps every issue (`research/nws_peak_text.py`). Our calls weigh the Weather Service by judgment; it was never graded on past winters here, because no archive was known.
**Gate:** where tomorrow's number and the one for two mornings out start, and whether "they say 6 inches and we don't" is a reason to go up. **Next use:** any storm from here on. Nothing goes live from this without his yes.
**Seen before these rules:** none of it beside a report. The forecasts alone: on storm mornings the Weather Service says more than we do for the next morning (Jackson 6.7" against 4.7", Steamboat 6.4 against 5.3, Alta 8.2 against 7.0, the others 0.3 to 1.0" more); two mornings out the same, but for Snowmass and Copper, where it says a little less. §§10, 76 and 86 have read NBM and HRRR on these same winters: Steamboat and A-Basin run high the next morning, Winter Park leans low.

**The numbers,** inches over the 24 hours to a report, Nov 20 to Apr 15. **This winter stays locked.**

| | The next morning, winters 2022-23 to 2025-26 | Two mornings out, 2021-22 to 2025-26 |
|---|---|---|
| **Weather Service** | the newest issue between 8 pm and 5 am before those 24 hours begin, its day and night halves added | the same, a day earlier |
| **We start from** | NBM's and HRRR's 12z runs averaged at Alta, Jackson, Steamboat, A-Basin and Copper, NBM alone at Winter Park and Snowmass (the past stand-in for `three_way.py`, which has Utah's RRFS too) | NBM's 06z run, at the points it was saved at |
| **With them** | one more equal voice in that average | the average of the two |
| Which is newer | ours, by about 2 hours as a rule (up to 9) | theirs, by about 4 |

- **An issue after 5 am isn't used,** though a midmorning update would often have one: its first half has already begun. So the next morning is a little harder on them than life.
- **Six hour rows:** where a half has no 12 hour snow, its two 6 hour numbers are added (Denver since the fall of 2025, and at times before: 209 of Steamboat's 582 next mornings).
- **Peaks:** Mt. Werner for Steamboat, Berthoud Pass for Winter Park (5 miles off), Loveland Pass for A-Basin, the average of Vail and Fremont Passes for Copper, which lies between, Snowmass, Alta, Rendezvous Mountain for Jackson.
- **Reports:** Alta's Collins plot and Rendezvous Bowl (public); the resorts' own morning numbers in Colorado, estimated ones out (private file; Steamboat's is mid-mountain). A hole on any side takes the morning out; nothing is filled in.
- **A morning counts when we or they say 2" or more** in whole inches. Picked by forecast, never by what fell.

**Readings 1 and 2, one for each lead: is our start closer with them in?** Three answers each: Colorado's five together, Alta, Jackson. Marks: (1) the average miss at least 3% smaller; (2) smaller in every winter but one; (3) smaller too with both levels evened, place by place, on the other winters, so it can't win only by being the higher or lower number; (4) of the mornings where 6"+ was said or came, the share right falls by 2 points at most; (5) the whole 95% range on that side (ten-day blocks redrawn, all places together, 2,000 times).

| Word | When | What follows |
|---|---|---|
| **TAKE THEM IN** | all five | put to Aybars as the start there, with a test copy on this winter's newest forecasts |
| **A LEAN** | only the range fails | told as a lean, his choice |
| **LEAVE THEM OUT** | a larger miss, whole range | said in the notes: no equal voice. They stay something to read |
| **NO CHANGE** | the rest | weighed by judgment, as now |

**Reading 3, a flag.** We say 3 to 5" and they say 6"+: does 6"+ come more often than on other mornings when we said the *same* inches? **A REASON TO GO UP:** 15 points more, whole range over zero, 20 such mornings or more. Under 20, **TOO FEW**. Else **NOT A REASON BY ITSELF**. The first is offered as a rule card's words, never a factor. Alta two mornings out has only 18 such mornings, so it is TOO FEW before the read.

**One alone isn't enough.** Readings 1 and 2 give six answers and the flag six. If only one of the six passes, it is told as **A LEAN** (a lead, for the flag), since with two starts that miss exactly alike one or more of six passes 16% of the time (the reviewer's 200 worlds), and one flag of six comes up falsely now and then.

**Alta and Jackson first** (added Dec 30 before any read): their reports are public, Colorado's are on Aybars's PC, which has to be connected. So those two are read now and Colorado when the file can be reached. No rule or code changes between the two, and the line above is applied once all six answers are in. (Colorado read the same morning, code unchanged.)

**Beside, no reading:** each place alone; theirs against NBM's, each by itself; by winter; and **their low to high end**, both halves added: how often the report lands under, inside and over. No product says what share the ends stand for, and adding two halves' ends makes too wide a range, so this only says how wide a printed range was in practice. Only issues whose ends belong to their forecast (Denver from Dec 15 2022 to Oct 9 2025, Riverton from Dec 1 2022, neither from Oct 1 to Dec 10 2023); none exist for Alta, and none is given for Copper, which averages two peaks.

**What it can see** (`tries`, invented reports, 200 a world; Colorado taken as reporting every morning). If the truth sits round our own start: never TAKE THEM IN; LEAVE THEM OUT in Colorado about 9 times in 10; one flag comes up falsely 0 to 4% of the time. If it sits round the average with them: TAKE THEM IN in Colorado about 7 times in 10 the next morning and 17 in 20 two out, at Jackson half the time, at Alta one time in four. If it sits round theirs: always. So a "no change" at Alta or Jackson isn't proof of nothing.
**Weak spots.** The offices build their grids from NBM among others, so the two aren't independent. NBM went to a new version in May 2026: a gain over the old one may shrink. Alta's point moved from 8,900 to 9,800 ft in 2024-25. The halves end an hour after the report's 5 in daylight time every winter's end (6 and 6), and were printed that way in standard time too before mid-December 2022, so those may be an hour off. The page doesn't say which 24 hours a Bowl value covers. Today's start at five of the seven also holds Utah's RRFS, so live they would be a fourth voice, not the third tested here. Winters already read for near relatives.
**April 30 2027:** this winter's issues and the odds saved since Dec 29 (`nws-odds/` on `runs-2026-27`), by the same rules, beside today's NBM.
**Built in** `research/nws_peak_grade.py` (`counts` and `tries` open no amount; `read` refuses without `--reviewed`); tests `pipeline/test_nws_peak_grade.py`, invented data. **Order of work:** rules, code and tests committed; reviewed on another model; one read; `research/backtest.md`.
**Review (Dec 30, a different model, before any report was read):** no error in any number; its own code gave the same forecasts, storm mornings and flags from the raw issues. The rule on one pass alone and six wordings above are from it.

## 99. Are the odds of 6" and 12" we show for Colorado honest, and do odds learned from past storms beat them? (rules fixed Dec 30 2026, before any of these odds was set beside a report)
**Why.** Every mountain in the app has boxes with the chance of 6", 12" and 18". They follow from the most likely and its range by one formula (`playbook/method.md` §4: "estimates from the shape, not calibrated odds"). At Alta and Jackson they were graded and ran short (§44, §46). In Colorado, where Aybars's bar for a drive *is* 6" on the report, nobody has. The range they come from was tested there on water at gauges, never on snow.
French and Austrian teams turn an ensemble into honest odds of new snow by fitting past forecasts to what fell (Evin and others 2021, doi 10.5194/npg-28-467-2021; Stauffer and others 2018, doi 10.5194/ascmo-4-65-2018; both read as summaries). This tries a close and simpler relative. **Gate:** the odds, and the range behind them, on every Colorado card. Nothing goes live from here without Aybars's yes.

**Seen before these rules.** Every winter here has been read for near relatives: §76 (the numbers' level by mountain: Steamboat and A-Basin high, Winter Park low), §86 (said at 6"+ for the next morning, 68% of 90 days were good), §87, §94 (6"+ and 12"+ calls right, for the same starts). The blind replay's odds ran 10 to 14 points short at 6" on 25 and 47 replays, resorts of three states together. No odds were ever set beside a Colorado report.

**The calls.**
- **A, storm totals.** 2 or 3 mornings, first due 3 to 8 out, winters 2020-21 to 2025-26, at Steamboat, Winter Park, Copper, A-Basin and Snowmass, most likely 3"+. The number is today's start (`m25`): 70% European, 30% American, Winter Park's east-wind mornings halved, in whole inches.
- **B, the next morning.** §86's number the afternoon before (NBM and HRRR), most likely 2"+, winters 2022-23 to 2025-26. Three of these start half from the NBM that was replaced in May 2026 and two from it alone, so B says less about this winter.
- **Today's odds:** §4's formula on the most likely and its range, rounded to 5% and held to 5 to 95% as shown. The range: the card "Ranges widen with distance" from 6"+ and 4 mornings out; under 6" its 6" shares; nearer, our own habit in the log of Dec 15 to 30 (0.43 to 1.83 times at 3 mornings, the 9 rows of 6"+; 0.6 to 1.5 for the next morning, 5 rows, all of Dec 15, so thin). A low end of 0, where the app shows no odds, is read as half an inch.
- **Learned odds:** extended logistic regression (Wilks 2009, Meteorological Applications): one curve for the chance of passing any line, from the root of the most likely, the root of the line, days ahead and the mountain. In B the mountain is left out, since its level there would be the old NBM's. Each winter's odds come from the other winters only, and are rounded and held the same way.
- *The disagreement* of the members (A) or of NBM and HRRR (B) is a second version: the Austrian point is that a wide ensemble should mean wider odds.

**1. Are today's odds honest?** At each line (A: 6" and 12"; B: 6" and 10", Aybars's Steamboat bar): how often it came less the chance said. **Too low / Too high:** 5 points or more, the 95% range clear of 0, and 4 of 6 winters (B: 3 of 4) that way. **Honest:** the whole range within 5 points. Else **Not settled**. Read twice, on every call and on those said above 5%, since many calls sit at that floor and would hide a fault: a fault in either counts, and "Honest" takes both.

**2. Are the learned odds better?** By the odds score (the squared gap between said and came, both lines averaged):

| Mark | |
|---|---|
| The odds score | better, the whole range (ten-day blocks redrawn inside each winter, 2,000 times) |
| Size | 1% or more, §94's figure |
| Winters | better in 4 of 6 (B: 3 of 4) |
| Said and came | at neither line more than 2 points further off than today's |
| Calls of 6"+ | no worse on those alone |

All five: **Use the learned odds**, put to Aybars on a card with a copy of the page. Only the first fails: **A lean**, told as one, Aybars's choice. Anything else: **Today's odds stay**. The disagreement *adds* by the same marks against the plain learned odds; if it does, that version is judged against today's by all five marks, and is offered in place of the plain one only with the word it earns there.

**What would go live** is one curve for every line, 18" and 24" too, so a higher line can never be likelier; those two are printed beside, ungraded, since 18" is rare here. Only for the kinds of call graded: storm totals of 2 or 3 mornings first due 3 to 8 out if A passes, the next morning if B does. Any other call, and Highlands, keeps today's odds. If the odds change and the range doesn't, the boxes come from the curve and the bar from the card, and the page Aybars is shown has both.

**3. The range** on calls of 6"+ (A: first due 4 to 8 out). §44's words for its top (10% over is right). The learned range (the version question 2 offers, else the plain one) replaces it only if its score (§44's) is 3% better, whole range, in as many winters as above, with at most 15% of reports past either end. If today's top reads "Too high", the range is wider than it needs to be: said to Aybars as a lead, since he wants narrower ones, with its own rules before any change.

**Beside, no reading:** by size, days ahead and mountain; how often each stated chance came; the plain share of members past each line, which is what most apps show.

**What it can see** (`tries`, 60 sets of invented reports drawn from today's own range, luck shared by ten-day blocks):

| The truth | A: Use / A lean | A: odds of 6", of 12" read | B: Use / A lean | B: odds of 6", of 10" read |
|---|---|---|---|---|
| Today's odds are right | 0 / 0% | a fault 5%, 7% | 0 / 0% | a fault 3%, 15% |
| Snow a tenth over our number | 0 / 3% | Too low 20%, 13% | 0 / 15% | Too low 65%, 40% |
| A fifth over | 0 / 33% | Too low 77%, 75% | 18 / 22% | Too low 100%, 90% |
| A fifth under | 27 / 53% | Too high 97%, 98% | 50 / 37% | Too high 100%, 100% |

So question 1 sees a fault of a fifth and mostly misses a tenth. "Honest" hardly ever comes up (5% at most), so "Not settled" is what honest odds will read. Question 2 rarely gets past a lean. The range mark passed in 10% of sets at most, so "stays" there says little.
The formula asks for 6.0" where a report of 6" may be 5.5" rounded up. In these sets reports are cut down to whole inches, so that isn't counted as a fault; if the real ones are rounded, it is one (the first draft's sets rounded, and "Too low" then came up in 8 to 62% of honest worlds, mostly the next morning).
**Weak spots.** The computed start and a rebuilt range, not our calls, which move for NBM, NWS and judgment. Six winters read many times. This fall's chart levels for all of them. The five mountains share storms, and one storm is counted for each run and window that reached it; the blocks allow for that. Reports are the resorts' own, Steamboat's at mid-mountain where we forecast the summit, so its odds may read too high here and be right on top.
Code: `research/colorado_odds.py` (`counts` and `tries` see only whether a report exists; `read` refuses without `--reviewed`). Tests: `pipeline/test_colorado_odds.py`.
**Review (Dec 30, a different model, before any amount was read):** no leak; it worked out the starts of 400 totals, two calls' ranges and odds, and a winter's learned odds with its own code and they matched. Mended on its word: calls at the 5% floor hid faults above it, so each line is read twice; the disagreement version now has to pass against today's odds too; what would go live, and which range is judged, is spelled out; the range mark had been said never to pass. Not mended: an east-wind morning at Winter Park under 1" isn't halved (2 of 5,164 totals).
**Done Dec 30:** read once at d79bafa. Both kinds of call: USE THE LEARNED ODDS, and the learned range; the disagreement does not add (`research/backtest.md`, "Are Colorado's odds of 6" and 12" honest"). **After it, outside these rules:** the learned range alone, with §4's formula making the odds from it, does as well as the learned odds, so that is what is put to Aybars (same page).

## 100. Does the range learned on Colorado's next mornings also mend tomorrow's odds at Alta and Jackson? (rules fixed Dec 30 2026, before any of these odds was set beside a report)
**Why.** §99 found the odds for tomorrow's report were Colorado's biggest fault: 6"+ said 27%, came 35%, because the range around the number was a habit nobody had tested. At Alta and Jackson the same number has the same kind of range, by judgment; only storm totals were graded there (§44, §46). **Gate:** the range, and so the odds, on tomorrow's report at Alta and Jackson. Nothing goes live without Aybars's yes.

**The main question is a clean one:** §99's curve, taught in Colorado only and frozen (2.344, 2.009, -2.947), used as it stands, with method.md §4 making the odds from its range as the live change would. Nothing is fitted here for it.

**Seen before these rules.** These winters' reports have been read many times at both places, for the level of NBM and HRRR the next morning among others (§31, §41, §45's one morning's odds of the 15-day chart). Never the odds from our own range on this number.

**The calls.** Report mornings Nov 15 to Apr 15, winters 2022-23 to 2025-26, most likely 2 to 15" (the sizes the live curve covers).
- *Alta:* the Collins board, 4 am to 4 am MST. The number: the average of NBM's and HRRR's 12z runs of the day before. They hold 23 of the board's 24 hours (from 5 am). `three_way.py` starts Alta from the 06z runs and Utah's RRFS too; neither has a past saved here.
- *Jackson:* Rendezvous Bowl's archive, 11 am to 11 am MST (§12, inferred). The number: NBM's 18z run of the day before, alone, since HRRR's 18z isn't saved at the hours that day needs.
- **Today's range is a habit, so two stand for it:** *narrow*, 0.6 to 1.5 times the most likely (§99's, five Colorado rows), and *wide*, 0.33 to 2 times (our two rows for Jackson of Dec 26).

**Marks.** §99's five for the odds score, at 6" and 12", against the narrow habit: the whole 95% range better; 1% or more; 3 of 4 winters; at neither line more than 2 points further off; no worse on calls of 6"+. And three more: the odds score no worse than the wide habit's; the range's score no worse than either's; at most 15% of reports past either end, or no more than the narrow habit's.
- All of them: **Use it.** Only the first fails: **A lean.** Else **Not shown.**
- Both mountains are read together if neither loses by itself (its odds score no better than the narrow habit's, whatever the range); if one does, it is left out, and the other has to pass every mark alone.
- *Taught here instead* (each winter's curve from the other three) takes Colorado's place only if it reads "Use it" for the same mountains and beats Colorado's there by 1% or more, range clear of 0. If Colorado's own isn't shown, the one taught here is a lead at most.

**What it can see** (`tries`, 60 sets of invented reports): when either habit is right, "Use it" never came up. When Colorado's range is right it comes up 35% of the time and a lean 12%: 392 calls in 60 ten-day blocks is thin, so **"Not shown" will not mean the habit is right.** When the snow also runs a fifth over the number, 5%: a wrong level is no job for a range.
**Weak spots.** A computed start, not our calls. The frozen curve was taught in Colorado on these same four winters, whose storms often crossed both, so it is new to the mountains and not to the weather. NBM is the one replaced in May 2026. Mornings above 15" are left out, so it says nothing of the biggest days. The two mountains share storms.
Code: `research/west_odds.py` (`counts` and `tries` see only whether a report exists; `read` refuses without `--reviewed`). Tests: `pipeline/test_west_odds.py`.
**Review (Dec 30, a different model, before any amount was read):** no leak; ten numbers worked out again from the raw files matched, as did the ranges of the live curve. Mended on its word: Alta's runs and hours, what "loses" means, the comparison with the curve taught here now on the mountains that count, and when that one can be offered.
**Done Dec 30:** read once at 261651d. NOT SHOWN, Colorado's and the one taught here: both failed on calls of 6"+. Small numbers ran low (`research/backtest.md`, "Does Colorado's range mend tomorrow's odds").

## 101. Do NBM's first hours hold too little snow, and does that pull the evening's number for tomorrow down? (rules fixed Dec 30 2026, before any of these runs was added up; §100 is two other open pull requests')
**Why (Aybars, Dec 30: "anywhere else that could yield improvements").** HRRR's hours 1 to 6 are a quarter short of water at our mountains (§95). NBM takes HRRR in, and its own first hours were never looked at. We lean on them harder than on HRRR's: **on our NBM page, every hour of the day already past is the first hour of the run that began as it did.** Checked Dec 30 on saved pages of Dec 24 to 28 against NOAA's files: at Alta all 9 wet past hours looked at fit that run's hour 1, and no later hour of an older run fits more than 5 of them (matches only, no amounts printed; Jackson and Steamboat are read at a neighboring cell and could not be checked). So by evening half of tomorrow's 24 hours is a string of first hours, and by 11:30 pm three quarters. That page is where every resort's number starts, but for the next morning at the five of `pipeline/three_way.py`, whose 12z start holds hours 1 to 24 of one run.
**Gate:** whether the past hours of tomorrow's number should come from an older run. Nothing here changes a forecast, a call or the app; that takes Aybars's yes.

**Not blind to:** §95 and §96; NBM's snow this fall at about 0.73 of Colorado's reports (Dec 22 check); its six-hour water record running dry since May (not read here). No total of NBM's by hour of the run was ever printed.

**What is read.** NBM's own hourly snow (inches) at the five Colorado points held in every season (Steamboat's summit, Berthoud Pass for Winter Park, the Eisenhower tunnel for A-Basin, Vail Pass for Copper, Snowmass); Alta and Jackson printed. **This fall**, Oct 1 to Dec 29 2026 (version 5.0, from Nov 3 5.1): the version we use, so **it alone has a say.** Four winters of version 4 (Nov to April, 2022-23 to 2025-26) are printed beside it: is it an old habit or a new one?

**Test 1. Is the start dry?** §95's: each day's 24 hours from hours 1 to 6 of the four long runs, over the same hours from hours 7 to 12 of the runs before. Model against model.
- **Dry start:** 0.85 or less, range wholly under 0.95. **Wet start:** 1.15 or more, wholly over 1.05. **Neither:** the whole range between 0.85 and 1.15. **Unclear:** the rest.
- Printed: hour by hour to 18 against six hours further out, and hours 13 to 18 over 7 to 12.

**Test 2. Does it move tomorrow's number?** The 24 hours from 5 am to 5 am MST (12z to 12z), this fall, as each of these would have had them, over the **whole morning run** (06z, hours 7 to 30, no first hours in it):
the 12z run (hours 1 to 24); the 12z run's first six hours and the 18z run; **the evening page** (12 first hours strung together, then the 00z run's hours 1 to 12: about 7 pm); the late page (18 first hours, then the 06z run's 1 to 6); all 24 first hours; and the evening page **mended**, every hour from hours 7 to 12 of a run.
- The evening page decides. **Pulled down:** 0.90 or less, range wholly under 1. **Pushed up:** 1.10 or more, wholly over 1. **Neither:** the range between 0.90 and 1.10. **Unclear:** the rest.
- **Is it the first hours?** The evening page over the mended one: they **carry it** at 0.95 or less with the range wholly under 1 (or 1.05 or more, wholly over). Otherwise the number moves with the hour for some other reason, and a mend of the first hours wouldn't help.
- A forecast also moves because it learns. Over a whole fall that should even out; a steady fall or rise with the hour is a fault of the numbers, on one side or the other. Test 1 says which hours it sits in.

**Beside the reports, a description, no reading.** Each way's total over what the five resorts reported, and its average miss, on mornings with an inch or more in a run or on the report. Our own log of reports starts Dec 12, so about 18 mornings: enough to say which way it leans, not to choose. Read whatever tests 1 and 2 say, after them.

**What follows,** the first line that fits:
1. *Pulled down or pushed up, and the first hours carry it:* a test of the mend against past winters' reports, under rules of its own, before anything is offered. Until then a caution for whoever reads the evening page.
2. *Pulled down or pushed up, not shown to come from the first hours:* recorded as a lead of its own (what NBM says a day out against the last hours), no mend tested.
3. *A dry or wet start, evening Neither or Unclear:* recorded with its size; a caution where a new run's next hours are read alone (the page of hours). No number changes.
4. *The rest:* recorded, closed.

**Ranges:** 95%, 10-day blocks redrawn within each season, all places in a group together, 2,000 times, seed 101. **This fall is only nine blocks and a handful of storms,** so its ranges are rough and likely too narrow; Colorado's two readings are printed again without the snowiest ten days (by the older run's snow), and one that fails there is told as a lead. In an even world (the reviewer's invented falls) "Dry start" came up falsely in 2 to 6% and "Pulled down" in 5 to 8%. Nothing is read with under 85 of the fall's 90 days whole.
**Weak spots.** Our evening updates may hold a newer or older run than the 00z. Snow at one cell. Copper's, A-Basin's and Winter Park's points are the passes nearby. October to December only. Drier than the run before isn't drier than the truth.
**The pull:** about 6 GB read from NOAA's free archive by the fetcher already in the repo, a few MB kept.
Code: `research/nbm_first_hours.py` (`score` and `reports` refuse without `--reviewed`); invented runs: `research/test_nbm_first_hours.py`.
**Review (Dec 30, a different model, before any amount was read):** one error, mended: "Pulled down" could come true with first hours that weren't short, if NBM simply says more a day out, so the evening page is now set against the mended one too. The way each number is put together matched its own list of runs and hours.
**Done Dec 30:** read once, on the rules of 7dec925. Test 1 **Neither**, test 2 **Unclear**: line 4, recorded and closed (`research/backtest.md`, "NBM's first hours at our mountains"). Two changes to the code on the way, neither to a rule: redraws of October's few blocks that held no snow at all are left out, and the table beside the reports has no ranges, since its mornings span only three blocks.

## 102. Does Vernier, an open AI model that sharpens HRRR to 100 m, know our mountains' wind and temperature better than what we use? (rules fixed Dec 30 2026, before any Vernier number was set beside a reading, as §100 on its own branch)
**Done Dec 30:** read once at 94eac5a, the group forecast at 41b5e06. Wind on top: NO REAL DIFFERENCE, closed. Down the mountain and temperature on top: BETTER, put to Aybars, advised against (`research/backtest.md`, "Does Vernier's 100 m wind and temperature beat ours?").
**Why (Aybars, Dec 30: "Start n2 in the research findings").** Vernier (Ai2, December 2026: arXiv 2611.39922, huggingface.co/allenai/vernier) learned from US weather stations, 2017 to 2025, to turn HRRR's 3 km wind and temperature into a 100 m map. Its makers cut HRRR's wind miss by more than half at stations, and say it reads strong wind low: 2.5 to 3.3 m/s (6 to 7 mph) under wherever 8 m/s (18 mph) or more was measured. Most of its stations stand low and sheltered; ours stand on ridges. **Gate:** whether to build a trial for the storm maps (summit wind, and how it falls off down the mountain) or for how a ski day feels. Nothing live changes on this alone.

**The record**
- **Vernier:** the released single forecast (`vernier-det-ops`, their operational set), as shipped, run on HRRR's 00z run on 14.4 km squares over our mountains; the 100 m square each station stands in. Fair only from January 2026.
- **Ours:** for wind, what the storm maps show: HRRR's 80 m wind at the page's cells, times the page's factor, with its turn (`pipeline/app_wind.py`); at Alta the University of Utah's own speed for the same run where its file is there, as on the page. For temperature, HRRR's 2 m one brought up to the station at 3.6 F a thousand feet, as the page does. Same runs, same hours.
- **Days:** January 1 to April 30 and November 1 to December 28 2026 (Utah and Jackson: no April). Each run's hours 1 to 23. **Storm hours:** 0.02" or more in HRRR's own snow on a day with 1" or more by 4 pm (§53). **Lift hours:** 17z to 23z on those days, 18z, 20z and 21z on the others.
- **Measured:** the stations of §53 and §55 at the nine tops, readings within 30 minutes of the hour, NOAA's failed ones dropped. Iced hours dropped: zeros three or more running (two when the readings are 2 or 3 hours apart), or six or more alike (three). A second run drops every zero; a verdict that changes is "Not settled" and puts nothing forward. Utah's and Jackson's January to March readings are at even UTC hours only.
- **Eight spots below the tops** (Big Burn, Elk Camp, Loge, top of Collins, Collins, Raymer, Bridger, Teton Top). By the counts Collins has 11 storm days and will be left out; Bridger and Teton Top have November and December only.

**Not blind to:** how HRRR did at all these stations, January to March in §53 and §55, November and December in `summit_test.py`. Our factors were learned on winters that include January to March 2026, and the 0.48 below on some of these spots: a head start for ours, which "level taken out" removes. No Vernier number has been looked at but two wind fields, to see that the code reads them as its makers do. **It may have learned from the Utah and Jackson stations, Steamboat's and the two airport ones up to 2025;** the avalanche center's network (A-Basin, Snowmass, Highlands) is in none of its samples, by its makers' own list. Printed apart: if question 2 passes but those three together don't gain, the trial is offered only for the other mountains, and says why.

**Questions**
1. **Strength on top, storm hours, as it comes.** Miss an hour, Vernier against ours. This is what we would get by swapping one for the other.
2. **Strength on top, level taken out: this decides.** Each times one factor a mountain, all measured over all forecast, learned on the other months' storm hours. A mountain's level is one number and we have it already; what is worth having is which hours blow.
3. **Strong hours.** After question 2's factors, at 25 mph (the maps' "strong"): hours both forecast and measured, over hours either. More is better.
4. **Direction.** Storm hours measured at 10 mph or more: the share within 45 degrees.
5. **Down the mountain, storm hours.** At the eight spots, Vernier's own wind against the map's rule: ours on top, times a share that falls evenly from 1 at the top's station to 0.48 at 150 m below it and under (the map starts from the mean of its highest 5% of ground; close, not the same). Speed only.
6. **Temperature, lift hours.** Miss an hour in F, as each comes, and with one shift a mountain learned on the other months. Copper's thermometer read warm for years (§50's look), so the first is printed without Copper too. Beside it the feels-like (`ski_day.chill`) from each one's own temperature and question 2's wind, against the measured pair: the miss on each day's middle value.

**Bars.** All mountains alike (the mean of their misses), 90% range from 1,000 redraws of whole calendar weeks, every mountain together, seed 100. "**Better**": the miss is 10% less or more, less in 90% of redraws, and less at six places or more, tops or spots. "**Worse**": the same the other way. Else "**No real difference**". Question 3: better if ahead in 90% of redraws and at five of the nine; question 4: five points more, in 90% of redraws and at five of the nine. A mountain needs 15 storm days with 3 storm hours or more in hand, else it is out and named; under seven tops, "Too few".

**The makers' best is a group forecast,** about 9% closer than the single one on wind at stations they had learned from, about 2% at new ones, and eight times the work here. It is run (4 and 4 members of its two models, `vernier-prob-hrrr-ops` and `vernier-prob-global-ops`, seed 1234, one draw a run; the hour's speed is the mean of the eight speeds; storm hours) only if question 2 comes out 5% to 10% better, or 10% without the rest; it is then read once by the same bars and decides question 2.
**Added after the first read, before any group number was set beside a reading:** question 2 came out 6% better, so the group runs. It takes 3 hours for all 2,999 storm hours, so only every third hour of a run is run (3, 6 ... 21); hours next to each other say nearly the same. Group, single and ours are all read on those hours, with factors learned on them.

**What follows**
- *2 is better:* a trial for the maps' and the 4 am page's wind on top, with factors from 2026, put to Aybars with a past storm drawn both ways.
- *5 is better:* a trial in place of the map's fall-off rule, the same way.
- *6 is better,* with the shift: the same for the temperature on top.
- *3 or 4 alone:* recorded as a lead.
- *None, or 1 alone:* closed; the line in `playbook/sources.md` says tested. Look again only if its makers release a new one. 1 alone would mean its level is nearer than ours, and ours is one factor away.

**What it can't say.** One 100 m square stands for a summit; the ridge is narrower, and printed beside it is the strongest wind within 300 m, with no say. HRRR picks the storm hours. Six months of 2026, one winter's end and the next one's start. One run a day. The iced hours lost are likely the windiest.
**The counts, before any score:** 24 to 49 storm days and 153 to 512 storm hours at each top. **The scorer on invented readings** (`tries`, with a made-up forecast in Vernier's place): *Better* on every question when that forecast is the truth, *Worse* on every one when ours is.
**Printed, no say:** each mountain; the never-learned-from tops apart; lift hours' wind; Vernier's physics-only first step; bias by measured strength; at Alta, Utah's own forecast and HRRR's apart.
**Review (Dec 30, a different model, before any score):** five errors, all mended above: Alta's page wind is Utah's; what a changed verdict means; question 4's five mountains; Steamboat's station unnamed; two wordings. It rebuilt the counts at three stations, the page's wind and temperature on 180 rows and a verdict by hand, and got the same.
**Review of the result (Dec 30, a different model):** questions 1, 2, 5 and 6 rebuilt with its own code, the same readings; no slip in the group run; two wordings mended (the group's size, temperature where it never learned).
**Order of work.** (1) The runs and the counts. (2) Rules and code reviewed on another model, the scorer tried on invented readings. (3) One read into `research/backtest.md`. Code: `research/vernier_wind.py`; how to run the model again: its header.

## 103. What do the forecasters' posts add to our numbers? (rules fixed Dec 30 2026, before any change was set beside a report here, and before the first number was locked)
**Why:** Aybars, Dec 30: lock our number and reasons before the posts are opened, note what the posts changed, grade both; in the long run our own reasons, with nobody named, learning from the forecasters "in the same way that we kind of blind ourselves when we're doing testing".
**Gate:** whether the morning update goes on moving numbers on posts, and what of theirs we should learn to work out ourselves. Not whether the app names them: that is Aybars's choice at any result. **Next use:** the May 1 2027 method changes.

**Forecasters** here are the people whose posts the morning update opens: OpenSnow's (Evan Thayer, Alan Smith, Joel Gratz, Sam Collentine), Jim Steenburgh, Seth Linden, Chris Horner. The Weather Service isn't: its grids and discussions are read before the lock, like a model. OpenSnow's own model numbers aren't either.

**A. The look back, Dec 14 to 30 2026.** A description, no test.
- *All changes:* a `system` row in `live/forecasts.csv` whose most likely differs from the row before it for the same resort and the same report mornings, all still ahead.
- *A forecaster had a hand in it:* the update's "Moved the call" line names one of them as a cause. Three that aren't such a row are listed apart and named as such: a first number, a storm already falling, a change of call.
- *Past the models:* the new number lies outside everything we had in hand for those mornings from NBM, the two ensemble families and the Weather Service's grid, as that day's row or update quotes them. Otherwise *with the models*.
- *What the post brought:* one of the words under B.
- *What fell* is said only where the storm's own write-up in `live/` already says it. No miss is worked out here and none is added up: our calls' record opens Feb 10 (`TODO.md`, item B). The write-ups on Christmas at Jackson and Dec 22 in Colorado had been read before this was written.

**B. From the first morning after this merges.** `pipeline/before_posts.py`, `live/before_posts.csv` (its header has the columns), `pipeline/SCAN.md`, "Before the posts".
- *Locked:* before a post is opened, each storm number of ours whose report mornings are all still ahead, as the reports and the newest runs leave it, with one reason a state that names no forecaster. The clock on the row is the computer's.
- *Moved:* the same storm's number after the posts, when its most likely differs; whose post, what it brought, and why. A change the posts didn't cause is marked so and left out.
- *Moved to other mornings:* a post can shift which mornings a number covers. The number before and the one after then aren't about the same snow, so it is counted apart and never graded (added Dec 30 after review, before any number was locked).
- *What a post brings,* one word: `amount` (only their number), `setup` (how the storm is built: track, wind, moisture, cold), `place` (how that mountain does in such a storm), `model` (a run or model we hadn't read), `ground` (something seen: snow, depth, density), `other`.

**How it is read.** Of each moved number: the miss before less the miss after, against the resort's own report over the same mornings (as `score_forecasts.py` reads them; every morning reported, else out). Above 0, the posts brought us closer. One vote a storm: moves in one region whose mornings touch or overlap are averaged first. Range: storms redrawn 10,000 times, 95%, seed 103.
- **Until Mar 10 2027 only counts:** mornings, numbers locked, moved, by whom, by what they brought.
- **Mar 10:** the figure, as a first impression, if ten storms have a moved number. Nothing changes because of it.
- **Apr 30:** read by the table, once.

| Apr 30, moved numbers in at least 10 storms | What is said |
|---|---|
| The whole range above 0 | "The posts help", by how much, and which of the words the help sits under |
| The whole range below 0 | "The posts hurt": propose reading them for reasons only, never for a number |
| The whole range inside 0.5" either way | "No difference that matters": propose the same, as simpler |
| None of these, or fewer storms | "Can't tell", and whether another winter would settle it |

A range that is both on one side of 0 and inside 0.5" gets both sentences.

**What it can't say**
- *It counts what a morning's posts add on top.* The number locked today already holds what yesterday's posts did. Leaving them out altogether takes a second forecast every day that never sees a post, about the cost of another main update; worth asking about only if this reads "help".
- *One cause a change.* Where a run and a post both moved a number after the lock, it goes to the one the writer names. Moves made on a post read at a later update aren't measured.
- *Little, probably.* From Dec 27 to 30 the posts moved numbers by an inch at a time. An inch before or after can bring a number at most an inch closer, so ten or fifteen storms may well end in "can't tell".
- *Numbers only:* not calls, ranges, timing or how it skis, where a forecaster may well add more.
- *Locking may itself change us:* a writer who has just written a number down may hold on to it. The counts show it if the moves dry up.

## 104. Is there anything for us in San Diego's West-WRF, at Alta or on its 3 km map? (rules fixed Dec 30 2026, before any of its numbers was set beside a report or a gauge)
**Why.** Aybars (Dec 30) asked for "a small test using the Alta snow model to begin with", and whether "anything on the sharper 3-kilometer map" is useful to try. West-WRF is the regional model of UC San Diego's Center for Western Weather and Water Extremes (CW3E). It runs a 200-member ensemble at 9 km and single runs at 9 and 3 km. **Gate:** whether it earns a place among the things read for an Alta total, 3 to 5 days out. **Next use:** the next Alta storm. **One early season is a screen, not proof: no forecast, call or app number changes whatever it says.**

**Seen before the rules.** This fall's Alta reports; then, for the reading check, the Alta line of 32 runs at hours 36, 84, 132 and 165 as running totals, and two maps for Jan 1, which is not scored. So the storms' rough sizes on the chart were seen by someone who knew the reports. No 24 hour amount, error, factor or comparison was worked out, and the bars below are the ones asked for before any picture was read, but for the check against NBM, which only makes (b) harder.

**The pictures.** Published as pictures only, so they are read by pixel. Each asked for once, 8.5 seconds apart, 200 at most; kept out of this repo. Research use only, by its terms.
- *Alta chart* (`WWRF_9km_ENS`, 40.59 N 111.64 W, inches of snow, 3-hour steps to hour 168; its snow ratio isn't stated): the blue line, 00z runs of Nov 17 to Dec 29. **It is the average, not the median:** on all 43 charts the share of members over each amount, from the chart's own lower panel, gives an average within 6% of the line wherever it is 3" or more (126 looks, the middle one 1.6% off), while the line stands 10% over the median those shares give. The axis is set from each picture's own ticks and labels, and refused if its labels don't fit one straight scale. A pixel is 0.05 to 0.24", and a 24 hour amount is the difference of two reads, so good to about 0.2". A few pictures are a little wider or narrower; each is lined up on its own frame.
- *Maps* (`WWRF_3km_GFS` and `WWRF_9km_GFS`, snow of the last 24 hours in color steps): 00z runs of Nov 17 to Dec 23, hours 36 and 84. The map is plain latitude and longitude, 61.6 pixels a degree, so a spot is good to about a pixel (1.5 km) and is read as the average of 3 by 3 pixels, each at the middle of its color step; 7 by 7 is printed beside. The step of a color comes from the same picture's own bar, where 20 to 30, 40 to 70, 70 to 100 and 100 to 150 mm share one color each. The inside of a step is drawn a tenth see-through, its edge isn't; both are read as that step (found and mended before any scoring).
- *Is the map water or depth?* The 9 km map at Alta is set beside the chart's average over the same 24 hours (forecast against forecast). A chart 6 to 25 times the map: water. About equal: depth. Else unclear, and the maps aren't scored. (Read Dec 30, before scoring: 9.7 and 13.6 times at hours 36 and 84, 37 runs each. **Water.**)

**The days.** Hours 12 to 36, 60 to 84 and 108 to 132 of a 00z run: **day 1, day 3, day 5**, 5 am to 5 am MST, for the report that morning. Alta's 24 hours end at 4 am, so every forecast is an hour late, all alike.
**What fell.** *Alta's snow:* the Collins stake's daily record (`climo` branch; a day's snow is the next morning's report), then `live/reported.csv` for the mornings it doesn't have yet. *Water, for the maps:* the SNOTEL gauges the scorecard uses (Atwater and Snowbird averaged for Alta, Phillips Bench for Jackson), hourly, over the same 12z to 12z, with the map read at each gauge. Rain is in the gauge and not in the map.

**Beside it, what we hold for the same hours.** *Utah's middle:* the average of the European and American lines of the same 00z run (`fam_total.read_run`; a total known only as a range is its middle). It is our start from day 3 on. *NBM:* its 06z run's own snow (`blend_archive_fetch.py`), 6 hours newer; our start on day 1. *Both:* those two averaged. **Our own calls** are totals for whole storms, too few finished at Alta to grade: printed, no say. All days that have every source count, dry ones too; they move no comparison.

**Numbers, each lead.** Average miss and lean, as it comes and after **one factor for each source** (what fell over what was said, on the *other* weeks, Monday to Sunday). 6"+ mornings: caught, missed, false. Ranges: 90%, whole weeks redrawn 2,000 times, seed 104.

**Reading 1, the Alta chart.** After the factor, on 30 days or more, at day 3 or day 5, either:
(a) it misses by 10% less than the best of the three we hold; or (b) half of it and half of our start misses by 5% less than our start alone, **and** by less than half NBM and half our start, since any second opinion helps an average and that one we have already.

| Word | When |
|---|---|
| **WORTH FOLLOWING** | (a) or (b), with that gain's whole range over zero |
| **A LEAD** | (a) or (b), but the range reaches zero |
| **NOTHING SHOWN** | neither |

**Reading 2, the maps.** Alta and Jackson, days 1 and 3, all together, each place with its own factor for each model and day. **SHARPER HELPS:** the 3 km map misses by 10% less than the 9 km, whole range over zero. **A LEAD:** 10% less, the range reaches zero. Else **NOT SHOWN**. Each place and day is printed, no say.

**What follows.** WORTH FOLLOWING or SHARPER HELPS: put to Aybars as something to read by hand for a storm this winter, and graded again by these rules in spring. A LEAD: graded again in spring on the runs after today, if he wants it. Else closed. Nothing is fetched on a schedule from here.
**Weak spots.** Six weeks and a handful of storms; four chances to pass reading 1, so a lone lead is weak. The ensemble chart is mostly posted between 8:20 and 9:30 am MT (its files' own times), after the overnight update. Factors come from days both before and after, which no live forecast has. Color steps blur the maps, the big days most.
**Code:** `research/westwrf.py` (`pull`, `read`, `check` set nothing beside a report; `score` does). Tests: `pipeline/test_westwrf.py`, invented pictures and numbers.
**Done Dec 30:** rules at 6439fa8, reading mended at eb636ae, scored once. **Reading 1: NOTHING SHOWN. Reading 2: NOT SHOWN.** Closed (`research/backtest.md`, "Is there anything for us in San Diego's West-WRF?").

## 105. Does the Canadian model bring mountain water closer, 3 to 5 days out? (rules fixed Dec 30 2026, revised the same night after review, before any Canadian forecast here was set beside a gauge)
**Why.** Aybars asked what we think of Seth Linden's post on how well the models verify (Dec 30). It grades them on the northern hemisphere's pattern, where the Canadian sits close behind the leaders; nobody grades it at our mountains. §90 found that one more forecast, GraphCast, brought ECMWF and GEFS 3.9% closer because it misses in its own way. The Canadian is built apart from both, is free, and we don't use it.
**Gate:** whether the Canadian belongs in the number we start from 3 to 5 days out. Nothing here touches a forecast, a call or the app. Claude's idea, not Aybars's ask.

**What there is, and how thin it is.** Open-Meteo has Canadian forecasts from Jan 19 2024; whole runs only since April 2026 (checked Dec 30: `gem_global`, run Dec 1 2025, "not available"). TIGGE holds its ensemble since 2006 but needs a sign-up in Aybars's name. So: **Jan 21 to Apr 30 2024 to learn from, two winters to score (2024-25, 2025-26), some 36 ten-day blocks.**
**The model changed on May 26 2026:** ECCC's new version is steered toward an AI forecast and says it gains half a day by day 7 (its notices to data users). Every scored day comes from the older one. This fall (Nov 1 to Dec 28) is the only look at today's, about six blocks: a description.

**Known before the rules were fixed.** §89's and §90's results on these winters. An older test at our resorts couldn't rank the Canadian against GFS on water (`research/backtest.md`, "What cannot be concluded"). From this data: blanks, units and one gauge's hourly values, never beside a gauge. The pull began before these rules were written down; nothing in it depends on them.
Rehearsed on GraphCast, already read: on early 2024 alone the way of picking a weight below gives 0.4, §90's own pick; and at the 169 gauges its mix over these two winters reads 4.0 and 7.1% closer, against 3.1 and 6.5% at all 818. So fewer gauges cost little, and a gain of GraphCast's size would show. One of 2% probably would not.

**Forecasts.** 00z, days as in §89 (day k is 08z to 08z), water only, days 3 to 5 added up; days 1 and 2 are not read (§90 and §91: duds).
- **The Canadian** (GDPS, one run, 15 km), Open-Meteo's nearest grid cell, not bilinear. It comes as hourly columns "at least K days old", not as whole runs, so a window is pieced together hour by hour from the newest run **no newer than our 00z run**: half the hours are that run's, half the run's 12 hours before it. That is a small handicap, on purpose. (Through last spring each 3-hour step came whole from one run, so 10z and 11z go with 12z; this fall the run changes by the hour. Seen in the files, and what the review caught.)
  **The fresher version** takes the other half from the run 12 hours after it instead. A whole 00z run should land between the two. Printed, never judged.
- **ECMWF and GEFS:** the files, gauges, truth, counted winters, scores and big marks of §89, known gauges only (its test A). A window the Canadian lacks isn't scored for anyone.
- **Gauges:** every one with a counted winter in all three within 40 km of Alta, Winter Park, Copper, A-Basin or Steamboat and 80 km of Jackson (only 3 lie within 40), plus 110 drawn at random from the rest of the West (seed 105): 169 in all. More would pass the free daily limit.

**The bar:** §89's four simple corrections, the best of the four score by score, learned from all winters since 2020-21.
**The mix:** (1 - w) times §89's plain factor number plus w times the Canadian times its own factor at that gauge (gauge total over forecast total, earlier winters since January 2024). Untrimmed. No trees: §90's didn't beat its plain mix.
**w** is one number for the West, from 0 to 1 by tenths: the smallest squared miss on Jan 21 to Apr 30 2024, where the Canadian's factor comes from the other ten-day blocks of those months (the ones on either side left out too) and ECMWF's and GEFS's from the winters before. Ten blocks is little to pick on, so every weight is printed for the scored winters. **If the pick is 0, that is the answer: Dud.**

**Reading.** §90's labels, bars and 99% ranges, days 3 to 5, on **All** 169 gauges; "at least two of three winters" becomes both winters. "Our mountains" (§89's 40 km) gets a label too, but decides nothing alone.
- **Dud:** under 2% closer than the bar on either miss. **Small but real:** both misses 2% smaller or more, both ranges clear of 0, ahead in both winters, total water within 5%, the size guard held, the catches' range not wholly below 0. **Win**, **Win on ordinary days only**, **Closer by calling low**, **Tie:** as there.
- **Colorado, Alta and Jackson apart:** the same numbers with ranges and the count of storms, no label: 13 to 32 gauges a region see the same few dozen storms. "Closer there" may be said only where both ranges clear 0.

**What follows.**
- *Win, Win on ordinary days only or Small but real:* the mix, frozen, joins §90's spring check (Jan 1 to Apr 30 2027) under that check's bars, as a lead: the same 169 gauges (and those of them at our mountains) for it and its bar, w as picked here, the Canadian's factor from January 2024 through the winter of 2025-26, pieced together as here. Even if it holds, one season of the new model is a first sight of it, so what follows is a second season, not a proposal.
- *Tie, Dud or Closer by calling low:* the older Canadian is closed for water at these gauges. Today's is a different model: it joins the spring check as a printed row only if, this fall, the mix's two misses were both smaller than the bar's at All and at Our mountains. Else it is closed too, until it has two winters.

**Printed, no verdict:** the Canadian alone; every weight; the fresher version; each winter; this fall; how alike the misses are; and what matters most if it helps: **whether it still adds anything to §90's GraphCast mix** (that mix times 1 - w, plus w times the Canadian).

**Weak spots.** Two winters, and the third and fourth looks at them. The Canadian's factor for 2024-25 comes from three and a half months, and with the weight from the version before June 11 2024 (GDPS 9.0.0), while both scored winters ran on the later one. Its water is stored to 0.1 mm each three hours (this fall each hour), so the lightest is lost. Half its hours are 12 hours stale. NBM, which takes in Canadian models itself, is not in the bar: a win here would say it improves ECMWF plus GEFS, not our call. SNOTEL's limits: §89.
**The pull:** some 6,400 calls as Open-Meteo counts them, kept under its free 10,000 a day and 5,000 an hour by the script's own count. **Code:** `research/mountain_gem.py`; tests on invented data: `research/test_mountain_gem.py` (a forecast with misses of its own is found, noise is not, a scored winter's gauges can't reach its numbers or the pick, no hour comes from a newer run).
**The pick (Dec 30, early 2024 only, before the scored run): w = 0.1.** Squared miss: 0.995 at w = 0, **0.984 at 0.1**, 0.993 at 0.2, 1.023 at 0.3, 1.073 at 0.4, 1.795 at 1 (the Canadian alone).
**Order of work.** (1) These rules and the code, reviewed. (2) The pull, counts only. (3) The pick of w, written here. (4) One scoring run, one reading in `research/backtest.md`, reviewed.
**Done Dec 30: Dud** at All and at Our mountains; the older Canadian is closed for water 3 to 5 days out at these gauges, and by this fall's row today's is too, until it has two winters (`research/backtest.md`, "Does the Canadian model bring mountain water closer").

## 106. Does wind make Alta's snow stake read low for the water that fell? (rules fixed Dec 31 2026, before any stake amount was sorted by wind this way)
**Why (Aybars, Dec 31):** "wind can/might be a factor in measurements, especially on the snow stake, but maybe not elsewhere … something you'll likely want to at least consider or think about for windy systems". So that a forecast isn't graded a bust when the measurement was off, and so that wind isn't used as an excuse when it wasn't.
**Gate:** whether the check after a storm may name wind as a cause of a low report, and how strongly. Nothing here changes a forecast, a logged report or a grade.

**Known before the rules were fixed.** Section 24: new weights for the two winds in Utah's ratio did not help at Alta (the ratio only; whether the stake loses snow *and* water together was never asked). Section 78: strong-wind storms brought 1.09 and 0.84 of what light-wind ones did for each inch we said, not shown. The stake collects more water than Snowbird's gauge every winter. Gauges miss some snow in wind: said here often, never measured. The morning that raised it (Dec 31 2026) is one case and is in none of this.
Opened while these rules were written: how many boards have a gauge, and wind alone. Last winter (57 snowy days, every 2nd hour), the wind sensor at the stake read a middle of 1 mph and never reached 10 (highest 9), with Mt Baldy at a middle of 17.

**What is compared.** Collins's 12-hour boards (cleared 4 am and 4 pm MST; snow, and water from a core of the same board; University of Utah, as section 24), Nov 1 to Apr 15, 2004-05 to 2023-24. Dry ones count too when a gauge says it snowed.
- **Two references, always read apart:** Snowbird's SNOTEL gauge (766, 2 km southwest), and Mill-D North (628) with Brighton (366), averaged, one canyon north. Hourly, their clock turned from PST to MST. All three sit in sheltered clearings, but may lose snow to wind too, which would hide a loss at the stake; the gauges' own snow pillows are printed beside them.
- **Wind:** Salt Lake City's balloon 400 m above the stake (the height of Mt Baldy), average of the two near the board's ends. It is wind on the ridge. The stake has its own wind only since last winter, so this asks what a windy *storm* does to the stake.
- **A board counts** against a reference when the stake's water and the reference's add up to 0.2" or more (both, so neither side picks the boards), and it is 0 C or colder at the stake.
- **Calm and windy:** the lowest and highest third of the ridge wind among the boards that count (about under 20 and 27+ mph).
- **Like with like:** windy is set against calm inside six kinds of board (wind from the south 135 to 225 degrees, west to 290, north to 45; each colder or milder than -10 C at ridge height), then averaged by how much water each has. East wind is left out.

**The number.** Inches at the stake over the inches the reference's water makes at that temperature: Utah's formula with the bend of section 24, its two winds held at their averages so that wind can't hide in the ratio, and 8% less an inch for each doubling of water. How much it changes from calm to windy; 95% range, whole storms redrawn 2,000 times.

**Reading 1.**
- **Reads low in wind:** 10% lower or more against *both* references, both ranges below 0, and lower in the even and the odd winters against both. **Reads high in wind:** the mirror.
- **Small at most:** both ranges within 20% either way (with no loss planted that comes up 54 times in 60, with a 10% loss 23; within 10% it hardly ever could).
- **Not shown:** anything else. The largest loss still possible is the lower of the two ranges' low ends, and is said.
- Under neither is wind ruled out: a stake that gets more snow in windy storms can hide a loss (a 20% loss with 20% more snow isn't seen at all).

**Reading 2, mornings that came up short.** Of mornings when both references had 0.30"+ in 24 hours: how often the stake had under half of what their water makes (scaled to be right over all such mornings). **Commoner** or **rarer** on windy mornings: 10 points or more, range clear of 0. Not split by kind of storm, so it changes nothing below; it is told beside Reading 1.

**Taken apart (no word; it says what kind of loss).** The stake's water over the gauges', and its snow over its own water. Less snow for the same water is real: wind breaks crystals and packs them, and it skis that way. Less of both is either snow blown off the board or snow that never fell there, and **this can't tell those two apart.** Asked only after "Reads low":
- **Water is missing:** the stake's water over the gauges' is 10% lower or more against both, ranges below 0. **The snow is packed:** its snow for its own water is 10% lower or more, range below 0. **Both**, or **cause not told** when neither.
- Snowbird's gauge over the north pair, two sheltered gauges, says how far places drift apart with wind anyway. If it falls by over half as much as the stake's water does, the cause is **not told**: it may be terrain.
**Beside it (no word):** by wind direction and temperature; the windiest tenth; the gauges against their pillows; boards with little and with more water at the *other* gauge (a gauge short by a fixed amount would lean this test); the village weather observer (8,710 ft, snow measured by hand, 24 hours to 6 pm; Utah checked the stake's record against it, so it isn't fully independent).
**Wind at the stake itself:** last winter's hours only. Dry snow starts to blow at 7 to 8 m/s on average (about 17 mph, 10 m up), at 4 m/s (9 mph) at the least (Li and Pomeroy 1997 as search results quote it; the paper itself not read). If the plot stays under 10 in storms, snow is not blown off the board there, whatever the ridge does; what is left is snow that swirls past the plot before it lands.

**Elsewhere (descriptions, no word).** Hours with an iced sensor are taken out (section 55's rule). *Jackson:* Rendezvous Bowl and Raymer over the sheltered mid-mountain plot (their day ends at 11 am), by the wind on top of the tram, 2020-21 to 2025-26, storm days held from section 55. No water is measured there, so a change could be the storm as easily as the plot. *Colorado:* Winter Park, Copper and A-Basin reports over the nearest gauge's water, by the wind on top, December to March of the same winters. The gauges are up to 10 km off and may lose snow in wind themselves. Four kinds of day only (wind from the northern or southern half, colder or milder than the middle). Totals only; the reports are private. Steamboat's summit stake has no past record.

**Rehearsed on invented stakes** (real wind and temperature, invented amounts, 60 tries each; places stray a little less there than the real gauges do, so this is on the kind side): with nothing planted, "Reads low" 0 of 60. A 10% loss is called 20 times, 20% 56, 30% 60, each found at its size to within a point or two. Reading 2 is blunt: it catches a 30% loss 26 times in 60.

**What follows.**
- *Reads low, water is missing (or both):* put to Aybars: the check after a storm says "windy: the stake tends to read about X% low" with the gauge beside it, X the average of the two references to the nearest 5. Report and grade stay as they are.
- *Reads low, the snow is packed:* the check may say the snow was wind-packed; that is a real miss of ours, not the stake's.
- *Reads low, cause not told:* the check may say windy storms come in about X% short there, not that the measurement is off.
- *Small at most or Not shown:* the check puts no size on wind at Alta, and doesn't name it just because it was windy. It may for a morning with its own evidence: the gauges had the water and the stake didn't.
- *Reads high:* put to Aybars as it is.

**Weak spots.** One stake. A balloon 35 km off, twice a day. More wind also means more lift, so windy storms favor some spots over others for real; three wind directions take out only part of it. Gauges read to 0.1". A gauge that also loses in wind hides a loss at the stake.
**Code:** `research/wind_stake.py`; tests on invented boards: `pipeline/test_wind_stake.py`.
**Order of work.** (1) These rules and the code, reviewed (done Dec 31: PR 478; four fixes, made before the read). (2) One read at Alta, then the descriptions. (3) One reading in `research/backtest.md`, reviewed.
**Read once, Dec 31: "Reads high in wind", and it isn't believed.**
**What broke.** Both references were bad ones, which should have been checked before the read. A SNOTEL gauge is a tube that snow can stick in and fall down later, and the hourly archive is raw (only midnight is mended; boards start and end at other hours, so the jumps there didn't touch this read). Over the same 12 hours the gauges move with the stake at 0.40 and 0.50, and with their own snow pillows at 0.40 to 0.44; Snowbird's pillow moves with the stake at 0.79 and the village observer, over 24 hours, at 0.91. Snow that comes down the tube after a windy storm is counted on calm boards, which makes the stake look high in wind.
**The mended read** (`mended`): the same words, bars and code on Snowbird's snow pillow (12 hours) and the village observer (24). Chosen after the first read had shown both beside it, so it is a second look, not a fresh test. **"Not shown"**, and what is lower is snow for its own water. The reviewer, with their own code: Snowbird's gauge over its pillow, windy against calm, is 31% low over 12 hours and 2% over 72, so the snow arrives late; and on the gauges' mended midnight values the words give "Not shown" too (inches -14%, -21 to -5, by Snowbird; -6%, -14 to +3, by the north pair; no loss of water). Reading: `research/backtest.md`, "Does wind make Alta's snow stake read low?"

## 107. Would snow pillows point at more surprise mornings than the gauges the 4 am alarm reads? (rules fixed Dec 31 2026, before any pillow was set beside a Colorado report)
**Why.** §106 found that over 12 hours Snowbird's gauge follows the snow stake at 0.40 and the snow pillow beside it at 0.79: snow sticks in the gauge's tube and drops later. The surprise alarm (`pipeline/surprise_check.py`) and the 4 am page (`pipeline/early_check.py`) read such gauges in Colorado, so they could be late or silent on a real surprise. A pillow has its own faults: it is a scale under the snow, which can lose snow to wind or melt and jitters a little.
**Gate:** whether to offer Aybars a change to what the alarm reads (reading 1), and to what the 4 am page shows (reading 2). Nothing live changes without his yes. **Next use:** the first night after it.

**The four ways,** a station at a time, read as the live alarm reads its gauges (the middle of three hours at each end, a fall counts as nothing), then averaged over the mountain's stations: the **gauge** (live), the **pillow**, their **average**, the **higher** of the two. No other is tried and no line is moved. Where only one of the two was read, the average and the higher take that one; reading 2 leaves such a mountain's morning out if a whole way is missing.
**What was in hand at 3:40 am:** nothing after the 2 am reading. AWDB keeps each hour's value as first sent beside the corrected one; only the first is used. (Looked at Dec 31, 3:03 pm MT: 15 of 16 stations had the 2 pm reading, the other 3 pm, so 2 am is there by 3:40.)

**Not blind to:** all of §81 on these four winters, and §96: the live hint points at 27 of 39 surprises on 68 nights, so 12 are left to find; gauges alone at 0.35" found 22.
**Seen before the rules, no report opened** (`counts`; 883 mornings a station, six winters):
- **Over the alarm's 21 hours the two agree far better than over a night.** Read as the alarm reads them, gauge and pillow go together at 0.76 to 0.87 at the nine I-70 stations (0.61 to 0.81 with falls left in); over the 12 hours to 2 am, 0.36 to 0.83. The pillow holds 0.78 to 1.20 times the gauge's water. So the fault §106 found over 12 hours may matter less to the alarm, which looks back 21, and more to the 4 am page, which starts at 4 pm.
- They disagree about as often one way as the other: the pillow up 0.35"+ with the gauge flat 57 times in 14,035 station mornings, the reverse 55. Which was wrong isn't told by this.
- Wind: pillow over gauge at Winter Park goes from 1.10 on the calmest third to 1.00 on the windiest, at Copper from 0.89 to 1.01, at A-Basin from 1.06 to 1.02. No steady loss by the pillow, though a loss both share wouldn't show. On dry mornings a pillow falls 0.2"+ 7% of the time in Winter Park's windiest third, 3% in the calmest; 2% or less at Copper and A-Basin.
- Nights pointed at: gauge 68, pillow 68, average 69, higher 81. As first sent or cleaned with later hours (§81), the gauge gives 68. So "Quieter" below can't come up any more.

**Reading 1, the hint.** §81's 496 uncalled mornings, five mountains, bars and reports. A night is pointed at when the runs reach two thirds of the bar or the water reaches 0.35" (Snowmass 0.59", its waters being read to the hundredth). Each new way against the live one:

| Word | When |
|---|---|
| **Better** | 3 or more surprises more in all, at least 1 added night in 3 is one, fewer surprises in no more than one winter, and more than the gauge finds when its own line is lowered until it points at as many nights (its count jumps, so between the two nearest lines, in proportion) |
| **Worse** | 3 or more fewer, or 7 nights more (a tenth) with none gained |
| **Quieter** | none lost in all, and 7 nights fewer |
| **No real difference** | the rest |

A pointed-at night costs a look at a stake, not a wake-up. So wake-ups are counted beside it, with no word: by §81's two rules that ring with no stake (runs at two thirds with 0.35"; water alone at 0.45"), and as the live alarm rings (its line falls when more snow is still to come), with the morning's report standing for the stake (private file; counts only).
**What it can see:** little. The pillow swaps 9 nights for 9 others, the average adds 4 and drops 3, the higher adds 13. If 3 in 10 added nights were surprises and 1 in 10 dropped ones, "Better" would come up about a third of the time for the pillow and the higher and hardly ever for the average (the reviewer's working). So "No real difference" is the likely word even for a way that is somewhat better, and never means "the same".
**Reading 2, the water itself.** Winter Park, Copper and A-Basin, Nov 20 to Apr 15, six winters, mornings when gauge and pillow add up to 0.1"+ (both, so neither picks the mornings): how often a morning reported at 6"+ has more water than one that isn't; half is a coin toss. Averaged over the three, 95% by whole weeks redrawn 2,000 times. Twice, each way against the gauge: the alarm's gauges over its hours (5 am to 2 am), and the 4 am page's own gauges (Berthoud Summit; Copper Mountain; Grizzly Peak and Loveland Basin) from 4 pm, as it reads them, to 2 am:
- **Closer:** 0.02 or more better, range above 0, better at two of the three. **Further off:** the mirror. **The same:** the whole range within 0.02. **Not shown:** the rest.

**Beside them, no word:** which reaches the line first on surprise mornings; how closely each way follows every daily report, small ones and 0" included (private file; averages only are printed).

**What follows.**
- *Reading 1 Better:* offered to Aybars, with the mornings it would have added and what it would have pointed at for nothing. Several Better: the one with most surprises, then fewest nights, and he is told four ways were tried on the same winters. Quieter: told, not urgent.
- *Reading 2 Closer on the page's gauges:* offered for the 4 am page; if several are, the one furthest ahead.
- *Anything else:* recorded, closed; the alarm and the page stay. The Colorado part of the note in `IMPROVE.md` is settled either way; its other points (Alta, and the clock in `research/alta_ratio_fit.py`) stay open.
**Weak spots.** Twelve surprises are all there is to find, on winters read twice before. The report stands for the stake. A morning with no report counts as under the bar, the same for all four ways. Gauges and pillows stand side by side, miles from the stakes: what neither saw stays unseen. The page's hours are part of the report's day, so afternoon snow is missing from both. The live page goes by its newest depth reading, so its last hour may be 3 am.
**Review (Dec 31, a different model, before any pillow was set beside a report):** it worked out the 496 mornings, the nights pointed at and the gauge as the live alarm reads it again with its own code, and they matched. Six points mended: a fair count of nights for the lowered line, the page's own gauges in reading 2, what reading 1 can see, the agreement figures, the live ring, what goes from `IMPROVE.md`.
Code: `research/alarm_pillow.py` (`counts` and `rest` open no report; `score` refuses without `--reviewed`); tests `pipeline/test_alarm_pillow.py`.
**Read once, Dec 31, at 1f8858e:** pillow "Better", exactly on its line; average and higher "No real difference"; reading 2 "The same" for the alarm's hours and "Further off" for the page's, all three ways. `research/backtest.md`, "Would snow pillows catch more surprise mornings".
