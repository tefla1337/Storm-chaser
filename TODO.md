# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first, once Tue Dec 15's verification is in)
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
      C. Season-by-season re-read of items 4 and 5: done Dec 17 (`research/backtest.md`, last section; branch `research/reread-season-check`, full
         review). Aybars set how §3 counts a season in a cell of events on Dec 18 (`DECISIONS.md`); recounted in Table S4
         of that section (branch `research/event-count-rule`, full review). **Next, after that PR merges:** Aybars says whether
         to fix a pooled test for share cells before any `[backtest]` tag (proposal 2 of the re-read); the scorer prints
         per-season counts (`IMPROVE.md`).
      D. Next after B (moved up Dec 17, `ROADMAP.md` §6): a GO/WATCH/SKIP log with what Aybars did and a 1–5
         "worth it", scored against the same 6" bar, and a 1-in-10 spot-check of
         `live/reported.csv` against the resorts' pages.
      F. **Blind replay of the forecaster** (`research/PLAN.md` §7, Aybars Dec 17): batch 1 (36 + 12) run, scored
         and read (`research/backtest.md`, "Replay"; PR 63): a description, no test. Rescored (d423dcb) and read. Next, before any batch 2: fix
         the test and the leak check in §7 (full review), then draw about 50 to 65 replays (the section's proposals 2–4).
      1. ~~RRFS save's backfill to Oct 1~~ done Dec 16: every range from Oct 1 saved with no gaps.
      2. ~~HRRR rows and the same-day baseline~~ merged Dec 16 (PR 32); backfill from Nov 25 ran Dec 16 (Actions
         run 49916854232, success). **Check the first live part H save and scorecard** (Dec 17) before relying on
         the comparison; the backfill must be scored before ~Jan 10 for Nov 26 (`IMPROVE.md`, RRFS rows item (8)).
      3. **Short-range scorer:** first run published Dec 16 (`research-data` `hrrr-score/`, a52dbdc) and read
         (`research/backtest.md`, "Short range"); merged Dec 17 (PR 35). Aybars decided Dec 17 (`DECISIONS.md`): 18z fetch merged (PR 42), full six-season 18z pull dispatched Dec 17 (Actions
         run 49964615648); night-before window merged (PR 46); its matching-hours pull dispatched Dec 17 (Actions run
         49974587669); first night-before reading merged Dec 17 (PR 48): 11 am run not shown better than the 5 am run;
         closer than the day-before runs at the Colorado resorts and Jackson (small edge). Report times: only Targhee states one (07:00, merged PR 39); the other four stay
         description only. Also open: the scorer rule fixes and the Collins Oct 11–14 2026 rows
         (`IMPROVE.md`, short-range first run). Retest the Colorado snowfall description when 2026–27 is in the
         archive (April 2027).
      4. ~~Gauge-step column~~ merged Dec 16 (PR 36), re-run and read Dec 17 (PR 37): the Colorado and Teton gauge
         low-end verdicts now depend on the gauge step. Open for Aybars: whether to settle it another way (the PR's proposals).
      5. ~~Question 4 (lead time) scorer~~ merged Dec 17 (PR 38), first run and reading merged Dec 17 (PR 41;
         `research-data` `leadtime-score/`): description only; re-read season by season under item C above (one comparison
         passes: recall fell from three days to seven; the share cells wait on §3's wording).
      6. Harvest, 4 cases a day, one at a time, after the day's brief is on main (Dec 16: four filed;
         next: Thanksgiving 2019 at Jackson, Feb 2020 Utah (wet), Nov 2020 Utah; candidate list is on
         `research-data` `harvest/candidates.md`, rebuilt from `climo` if lost); 1 in 5 spot-checked.
         Extraction spec v2 on 30 fresh discussions (Sonnet and Haiku against a Fable reference).
      7. Dec 22: raise the avalanche-center email again (draft exists).
      8. ~~Two suspected archive faults~~ merged Dec 17 (PR 44): IFS doubled at leads 4–6 through Feb 26 2024 (dropped in
         the scorer; tables not yet re-run, no statement uses them); GEM wet at Targhee is the model's own terrain.
- [ ] **Fri Dec 18:** Aspen station save (`obs` `aspen/`): confirm a save every day with no gap lines in
      `aspen/log.csv`; then source the positions and heights of Timberline, Mid Alt, Cloud 9 and N.Woods and
      confirm the page's clock before anything is scored (`IMPROVE.md`).
- [ ] **Tue Dec 15 (ChatGPT's review):** PRs 6 and 7 were merged before its re-review of heads `3b41dda` and
      `b245592`; take any finding as a fix on main and reply on the PR.
- [ ] **Fri Dec 18 (ChatGPT's review):** the scorer's "no forecast logged" fix (`1e0a719`) went to main
      without a PR; take any finding as a fix on main and reply on PR 10.
- [ ] **~Wed Dec 16:** check the scorecard scored its first rows; the "no forecast logged" list should read
      as it did before `1e0a719` (no blind rows are logged yet).
- [ ] **Thu Dec 17:** second weekly season note: first one written by the scan (`pipeline/SCAN.md` §3 step 5); check it happened.
- [ ] **Fri Dec 18, 9:40 am MT (scheduled):** verify `live/jackson-2026-12-16`. First real rarity test: check the
      light-snow and cold-water tiers against it and the Dec 18–23 signal.
- [ ] **Sun Jan 3 2027:** afternoon-look practice mode ends: ask Aybars whether to keep it daily (he's leaning
      yes). Short-range trial ends: review it (`pipeline/REVIEW.md`), reweigh `model-trust.md` "Inside 60
      hours", ask Aybars to renew, narrow or drop; empty `rrfs_sites` if dropped; cut the trial section of
      `SCAN.md` down to what survives.
- [ ] **~Jan 10 2027 (scheduled):** monthly playbook review, run as the first monthly rules run (`pipeline/REVIEW.md`,
      "Monthly rules run"; the 8th's `rules` output, then its PR on the 10th): promote / demote / prune per the ladder, size
      limits, `decide.md` one page. Candidates: "Split or northern-track troughs" (3 seasons) → trusted?;
      "Ridge-topping jet" needs a second case. Recheck `model-trust.md` size. Review-value check (`IMPROVE.md`).
- [ ] **Proposed Dec 17, on Aybars's yes (Claude Code; full review, it changes what is scored):** expert rows in
      the scorer (`pipeline/SCAN.md` Write step 4, "Expert rows"): accept rows with blank water; `source`
      `opensnow` / `nws` / `steenburgh` each get their own scorecard block, paired with the system's row for
      the same site, mornings and issue day; kept out of every system tally and the missed-storm list, like
      blind rows; tests; then widen the `source` line in the `live/forecasts.csv` header. Add "update
      forecaster cards from expert scores" to the monthly review once rows exist.
- [ ] **Proposed Dec 17, on Aybars's yes (Claude Code; full review, a definition):** resort-snow cycle rarity
      (`pipeline/RARITY.md` §5): a local script that reads `private/` and publishes only the percentile table;
      then point `SCAN.md` "Rarity" and `decide.md` §6 at it.
- [ ] **After the Dec 17 proposal merges:** Aybars pastes `PROJECT_INSTRUCTIONS.md` into the Project (tiered
      start-of-chat read) and fills the windows (`live/season-2026-27.md`).
- [ ] **January, after the build hold:** lane C (CAIC 2 km points).
- [ ] **Dec 12 2027:** renew the cron-job.org token (`pipeline/README.md`).

## After each verification
- [ ] Dispatch `archive700` so the verified call gets the 700 mb column
      (`gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/archive700.yml/dispatches -f ref=main`),
      then copy `archive700.json` from that branch to `cases/` and rebuild the index.
- [ ] **Pending from Dec 15:** `archive700` was dispatched 16:49Z for the two Dec 12 calls and was still running
      after ~13 min; copy `archive700.json` to `cases/` and rebuild the index when it's done (next scan or session).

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
- Email to the avalanche center asking for Rendezvous Bowl water, the 24-hour clock and whether the archive
  and the 5AM sheet are one series (drafted Dec 15; he said to raise it again later: ask at the Dec 22 check).
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
