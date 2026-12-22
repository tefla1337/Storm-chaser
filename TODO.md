# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first)
- [ ] **Correct the big-day under-call** (Aybars, Dec 21: a priority, "let's not bury that one too far"; placed first
      here by Claude on that basis; `IMPROVE.md`, "[accuracy] The three biggest days so far were all called at about half
      of what fell"). Design written: `research/PLAN.md` §9 (condition on the forecast, not on what fell; a counts-only
      shape check, then a diagnosis with outcomes named in advance; a correction only if a site-specific under-call
      shows). **Design and code merged (PRs 90, 91); the run is done (`replay-data` `bigday/`, 0c3cf00) and named
      §9's outcome 2 ("A site-specific under-call": two cells low, Jackson Hole lead 2 and Grand Targhee lead 2; lead 2
      is not shown clean elsewhere, see the page's weakness 9); that reading is merged (PR 92).** §9 step 2 (S1, PR 93) has
      run (`bigday/`, cbe0906): **Jackson Hole lead 2 passed (A) on the resort headline; Grand Targhee lead 2 failed
      (B) and is closed, its evidence going to the odds decision.** The reading (`research/backtest.md`, "Step 2: the
      correction test (S1)") is merged (PR 94). Aybars chose the shadow number first (Dec 21, `DECISIONS.md`): the
      shadow row (`SCAN.md` Write step 1, `pipeline/jackson_shadow.py`, the scorer's "Jackson Hole headline shadow")
      is in review (full), to merge before Wed Dec 23, the first morning that could qualify. No card, no method-version
      bump. What remains: (1) merge it; (2) the Alta and Steamboat summit days are still unexplained (`IMPROVE.md`).
- [ ] **Re-read the Utah RRFS charts of Dec 17 12z to Dec 21** after the reader fix merges (Dec 22): `rrfs_save.py run
      --reread-unverified` from a folder of the originals (`plumes` keeps 4 days; copies are in the project's shared
      `rrfs-originals/`), published to `runs-2026-27`; then check that the scorecard's `rrfs-utah` rows appear. In the same
      commit, the Dec 19 00z ensemble readings (`utah/<name>-fam/2026121900.json`): stored without their last 24 h, re-read whole. Delete when done.
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.

## Dated
- [ ] **Research month (to ~Jan 15), run from Claude Code** (`CLAUDE.md` "Where the work happens"): workstreams
      and gates in `research/PLAN.md`; the next jobs, in the order Aybars approved (each code or findings
      change is a PR, review level per `pipeline/REVIEW.md` "Which review a PR gets").
      **Gate check (`research/PLAN.md` "Research gate"), Dec 17:** items 1–8 pass (2 decides the Jan 3 short-range keep/narrow/drop; 3's
      `model-trust.md` wording, report times and the 18z pull set how HRRR is weighed the night before a day
      trip; 4 and 5 were re-read under the season-by-season check Dec 17 (item C: nothing changes a card); 6 feeds the Jan 10
      playbook review; 7 is Jackson truth data; 8 gates IFS at leads 4–6 and GEM at Jackson). Parked: the
      short-range scorer's three rule fixes, until a rerun has a decision attached.
      **Added by the Dec 17 accuracy audit (`IMPROVE.md`, first item), before any new research item:**
      A. ~~`tests` workflow~~ done Dec 17: `.github/workflows/tests.yml` runs `pipeline/test_*.py` on PRs.
      B. Scorecard slices and the first reading: definitions in `pipeline/score_forecasts.py`'s header ("Slices",
         "First reading"). **Sun Jan 10 2027 (monthly playbook review):** read the slice counts only (rows,
         independent storms), no rate or error. **First reading:** at the first monthly review after the 6"+
         slice is marked "reading size" on the scorecard; if it is not by Apr 30 2027, on that date, as a
         description. Its questions and minimum count: the header; every answer is a description, no finding (PR 51 review). **No hit rate is read before then.**
         The backtest beside it (six seasons of the Blend, the model, not our calls) is in research-data
         `blend/score/results/beside.md` and read in `research/backtest.md`, "Backtest beside the live card": at the
         first reading, set its Q1–Q2 lines beside the live ones, populations kept apart (that section's proposal 2).
         Open there, light review: relabel table (d)'s p90 column (its proposal 1).
         Same reading: run `pipeline/band_score.py` on the live rows and set the band and odds lines beside the
         replay ones (`research/backtest.md`, "Likely band and odds, graded", proposal 2); decide any odds change there.
         The replay rerun for the withdrawn all-lines Brier scores ran Dec 21 (no label moved; numbers in PR 85's last
         Claude comment): copy them onto the page with the next edit to that section.
      C. Season-by-season re-read of items 4 and 5: done Dec 17 (`research/backtest.md`, last section; branch `research/reread-season-check`, full
         review). Aybars set how §3 counts a season in a cell of events on Dec 18 (`DECISIONS.md`); recounted in Table S4
         of that section (branch `research/event-count-rule`, full review). The pooled test for share cells is parked (Aybars, Dec 19);
         the scorer prints per-season counts (`IMPROVE.md`).
      D. Next after B (moved up Dec 17, `ROADMAP.md` §6): a GO/WATCH/SKIP log with what Aybars did and a 1–5
         "worth it", scored against the same 6" bar, and a 1-in-10 spot-check of
         `live/reported.csv` against the resorts' pages.
         **Status (Dec 21):** design merged (PR 97), rows start with the next brief; grading code built (branch
         `build/decision-log-grading`, full review): the scorecard's "Decision log" section (definitions in
         `pipeline/score_forecasts.py`'s header, "Decision log", and `pipeline/SCAN.md` Write step 3).
      F. **Blind replay of the forecaster** (`research/PLAN.md` §7, Aybars Dec 17): batch 1 (36 + 12) run, scored
         and read (`research/backtest.md`, "Replay"; PR 63): a description, no test. Rescored (d423dcb) and read. Batch 2's test,
         its leak check and the combining formula are designed in `research/PLAN.md` §7 "Batch 2" and §8 (branch
         `research/formula-design`, full review, no fit run). **Done Dec 20:** §8 steps 1 to 5 (formula-v1 frozen at replay-data 90379ed;
         draw 64da468; packets c829977), steps 6 and 7 (forecasts 0dc4344, leak forms 403298b, score 87c4f41) and step 8, the
         reading (`research/backtest.md`, "Replay (blind, batch 2)"; full review): result 2, "no better than NBM", so the
         formula's number is dropped and no table range is taken. Aybars, Dec 20 (`DECISIONS.md`): no shadow row.
         **Trigger, before any future replay batch:** run the leak form on 10 packets first and stop if more than a
         quarter are recognized or in-sample. **Open:** the coordinator's line on the leak sessions' start time (its
         proposal 7).
      2. ~~HRRR rows and the same-day baseline~~ merged Dec 16 (PR 32); backfill from Nov 25 ran Dec 16 (Actions
         run 49916854232, success).
      3. **Short-range scorer:** first run published Dec 16 (`research-data` `hrrr-score/`, a52dbdc) and read
         (`research/backtest.md`, "Short range"); merged Dec 17 (PR 35). Aybars decided Dec 17 (`DECISIONS.md`): 18z fetch merged (PR 42), full six-season 18z pull dispatched Dec 17 (Actions
         run 49964615648); night-before window merged (PR 46); its matching-hours pull dispatched Dec 17 (Actions run
         49974587669); first night-before reading merged Dec 17 (PR 48): 11 am run not shown better than the 5 am run;
         closer than the day-before runs at the Colorado resorts and Jackson (small edge). Report times: only Targhee states one (07:00, merged PR 39); the other four stay
         description only. Also open: the scorer rule fixes and the Collins Oct 11–14 2026 rows
         (`IMPROVE.md`, short-range first run). Retest the Colorado snowfall description when 2026–27 is in the
         archive (April 2027).
      5. ~~Question 4 (lead time) scorer~~ merged Dec 17 (PR 38), first run and reading merged Dec 17 (PR 41;
         `research-data` `leadtime-score/`): description only; re-read season by season under item C above (one comparison
         passes: recall fell from three days to seven; the share cells wait on §3's wording).
      6. Harvest, 4 cases a day, one at a time, after the day's brief is on main (Dec 16: four filed;
         next: Thanksgiving 2019 at Jackson, Feb 2020 Utah (wet), Nov 2020 Utah; candidate list is on
         `research-data` `harvest/candidates.md`, rebuilt from `climo` if lost); 1 in 5 spot-checked.
         Extraction spec v2 on 30 fresh discussions (Sonnet and Haiku against a Fable reference).
      7. ~~Avalanche-center email~~ sent Dec 20 (Aybars); reply awaited ("Waiting on Aybars").
      8. ~~Two suspected archive faults~~ merged Dec 17 (PR 44): IFS doubled at leads 4–6 through Feb 26 2024 (dropped in
         the scorer; tables not yet re-run, no statement uses them); GEM wet at Targhee is the model's own terrain.
      G. **Models beside our forecast in the brief's picture** (Aybars, Dec 21: our own forecast first; short range is
         the one he cares about most, then the Utah Snow Ensemble). A small, lighter chart, inches per report window
         only. What each needs:
         1. Short range (RRFS members, `runs-2026-27` `rrfs/<day>.csv`): `rrfs_save.py` keeps snowfall at 06, 07, 08, 11,
            12 and 13Z only, and an 18z run starts after the report window opened, so add 18Z and 00Z and a rule for
            the missing first hours (the 12z run's, or say "from 11 am"). Utah's chart reader must read again first
            (its fix is in progress); the NOAA member mean doesn't depend on it.
         2. Utah Snow Ensemble (GEFS and ECMWF family means, `runs-2026-27` `utah/<site>-fam/`): saved already. Needs a
            rule for a "missing" start value when the total is near zero, and a run-time label, because the 12z run is
            often not posted by the afternoon look.
         3. NBM (`runs-2026-27` `runs/nbm/`): already by report morning; no new data.
      H. **"When it falls" strip in the brief's picture** (Aybars, Dec 21: what matters for day trips): inches before first
         chair, while the lifts run, and after, for the Tier 3 candidates inside about 60 h. We log report-window
         totals only, so timing first needs a logged number: fix the definition (hours per resort, the columns, how
         it adds up to the total) before the drawing. The scan already reads the timing from the RRFS; the saved hours
         have the gap in G.1. Grading is thin: only Steamboat and Jackson's headline print snow since the lifts closed.
- [ ] **Thu Dec 24:** verify `live/colorado-2026-12-22.md` (Tue Dec 22 and Wed Dec 23 reports; fallback Fri Dec 25).
      Read Steamboat summit as the fourth big-day case (`IMPROVE.md`, "three biggest days").
- [ ] **Mon Dec 28:** verify `live/jackson-2026-12-25` (Fri–Sun mornings; fallback Tue Dec 29).
- [ ] **Before Mar 14 2027 (daylight time):** decide the as-of rule for Alta Utah Snow Ensemble text runs that posted
      after the issue time and drop those pairs in `score_forecasts.py`, reading the `alta-text` rows of `plumes`
      `publish-times.csv`; say what happens to runs with no row or a blank time (`IMPROVE.md`, "Utah Snow Ensemble rows").
- [ ] **Mon Mar 15 2027 (first weekday of daylight time):** check the Aspen pages' clock in `obs` `aspen/log.csv`: "Last
      refreshed" was `last_modified` (UTC) minus 7 h in every fetch through Dec 21; minus 6 h means the page moved to MDT. Record it in
      `pipeline/aspen_stations.py`'s header ("Station facts") before any row after Mar 14 is scored (`IMPROVE.md`, Aspen item).
- [ ] **Sun Jan 3 2027:** afternoon-look practice mode ends: ask Aybars whether to keep it daily (he's leaning
      yes). Short-range trial ends: review it (`pipeline/REVIEW.md`), reweigh `model-trust.md` "Inside 60
      hours", ask Aybars to renew, narrow or drop; empty `rrfs_sites` if dropped; cut the trial section of
      `SCAN.md` down to what survives.
- [ ] **Before Sun Jan 10 2027:** build the "moved away from NBM" count into the scorecard (`DECISIONS.md`, Dec 22: moved = 1"+
      and 20%+ off NBM's snow; closer, farther, tied; counts only under 20 moved rows) and read its counts at the Jan 10 review.
- [ ] **Sun Jan 3 2027, with the short-range review:** read `research/backtest.md`, "Short range against NBM" (outcome 5: on 3"+ days the
      HRRR + NBM average sat nearer than an older NBM run at Alta, Jackson and Steamboat; HRRR alone not shown; nothing on the night before).
      Open for Aybars: the same-time NBM pull (outcome 5's proposal) and, beyond the outcome, a shadow line for the average.
- [ ] **Sun Jan 10 2027 (monthly review):** Jackson headline shadow (scorecard, "Jackson Hole headline shadow"): read
      counts only (rows, units). Each later monthly review, until it has 20 counted rows: counts only; the first with
      20+ reads T once by the rule in `pipeline/score_forecasts.py`'s header; Apr 30 2027 at the latest, as a description.
- [ ] **~Jan 10 2027 (scheduled):** monthly playbook review, run as the first monthly rules run (`pipeline/REVIEW.md`,
      "Monthly rules run"; the 8th's `rules` output, then its PR on the 10th): promote / demote / prune per the ladder, size
      limits, `decide.md` one page. Candidates: "Split or northern-track troughs" (3 seasons) → trusted?;
      "Ridge-topping jet" needs a second case. Recheck `model-trust.md` size. Review-value check (`IMPROVE.md`).
      Update forecaster cards (`playbook/forecasters/` "Calibration so far") from expert scores (scorecard,
      "Experts and outside models").
- [ ] **Open from PR 50's review (rarity):** the resort-window labels reuse the climo tiers' percentiles on a different
      population (6"+ resort windows vs SNOTEL/Collins events), so check that "rare" means the same in both. Until then
      the scan takes "how rare" from the resort table and only "what kind" from climo (`pipeline/SCAN.md` Think, "Rarity").
- [ ] **Next PR that edits `pipeline/REVIEW.md` (full review):** its weekly step 2 still says keep IMPROVE at "≤ ~15"
      open; change it to "drop what's stale (no fixed cap, Aybars Dec 19)".
- [ ] **January, after the build hold:** lane C (CAIC 2 km points).
- [ ] **Dec 12 2027:** renew the cron-job.org token (`pipeline/README.md`).

## After each verification
- [ ] Dispatch `archive700` so the verified call gets the 700 mb column
      (`gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/archive700.yml/dispatches -f ref=main`),
      then copy `archive700.json` from that branch to `cases/` and rebuild the index.

## When it comes up
- [ ] Terrain notes: verify the `sites/` notes on real storm days (resort Instagram at EXECUTE). Open: how often
      Highland Bowl stays shut after big storms; whether Alta's new Wyssen towers speed Castle openings.
- [ ] NBM: check its snow against the NWS point forecast on the first storms; model-trust research pass
      (NBM, PEAKS, AI vs physics ensembles).
- [ ] WeatherBell lane E: first real use on the Dec 18–23 signal.
- [ ] Rarity: Jackson inches from BTAC (built-in browser one window at a time, or ask for a CSV); optional:
      ask Jim about pre-2004 Alta-Collins data.
- [ ] Hours backfill for Utah NW-flow index rows (`IMPROVE.md`), from sources already read.

## Waiting on Aybars
- Paste `PROJECT_INSTRUCTIONS.md` into the Project's instructions once the brief-update PR (`build/brief-update`) is on `main`.
- Email to the avalanche center asking for Rendezvous Bowl water, the 24-hour clock and whether the archive
  and the 5AM sheet are one series: sent by Aybars the evening of Dec 20 MT; waiting on the center's reply. When
  it comes, file the answers where they belong (`playbook/sites/`, `research/PLAN.md` §2) and delete this line.
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
