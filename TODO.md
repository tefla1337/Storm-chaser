# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first, once Tue Dec 15's verification is in)
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.

## Dated
- [ ] **Before any IFS statement at leads 4 to 6, or any GEM statement at Jackson, is used:** check the two
      suspected archive faults against the models' own output (IFS 0.25° in early 2024 holds about twice the
      water at long leads; GEM runs wet at Grand Targhee in every season). `research/backtest.md`, "What
      looked wrong".
- [ ] **Research month (to ~Jan 15), run from Claude Code** (`CLAUDE.md` "Where the work happens"): workstreams
      and gates in `research/PLAN.md`; the next jobs, in the order Aybars approved (each code or findings
      change is a PR, tier per `pipeline/REVIEW.md` "Which review a PR gets").
      **Gate (Aybars, Dec 17):** an item runs only if it names the live decision it could change (a
      GO/WATCH/SKIP, a heads-up's timing, a range's width, a model's weight in a brief, a rule card) and
      when that decision next comes up. Items that can't name one wait under "Parked" below. Truth-data
      fixes (what the scorecard is scored against) pass by default.
      **Gate check, Dec 17:** 2 passes (decides the Jan 3 short-range keep/narrow/drop); 3 passes for the
      `model-trust.md` wording and the report times (truth data), waits for the full 18z pull and the
      scorer rule fixes (below); 4 waits; 5 passes (the only item at Tier 1–2 lead times: heads-up timing
      and range width at 4–7 days); 6 passes (feeds the Jan 10 playbook review); 7 passes (truth data at
      Jackson); 8 passes only for a brief that uses IFS at leads 4–6 or GEM at Jackson.
      **Added by the Dec 17 accuracy audit (`IMPROVE.md`, first item), before any new research item:**
      A. A `tests` workflow that runs `pipeline/test_*.py` on every PR touching `pipeline/` (Tier 2's merge
         rule needs it; today no workflow runs them). Tier 2.
      B. A decision log: one row per brief per region with the GO/WATCH/SKIP, the target days and the lead,
         scored against an outcome Aybars defines per tier *before* any row is read (question in `IMPROVE.md`),
         plus a "missed days" list from `live/reported.csv`. Tier 1 (a definition).
      C. Fix the scorecard's first reading now, before more rows exist: date, questions and the count that
         makes it a reading (`IMPROVE.md`). Tier 1.
      1. ~~RRFS save's backfill to Oct 1~~ done Dec 16: every range from Oct 1 saved with no gaps.
      2. ~~HRRR rows and the same-day baseline~~ merged Dec 16 (PR 32); backfill from Nov 25 ran Dec 16 (Actions
         run 49916854232, success). **Check the first live part H save and scorecard** (Dec 17) before relying on
         the comparison; the backfill must be scored before ~Jan 10 for Nov 26 (`IMPROVE.md`, RRFS rows item (8)).
      3. **Short-range scorer:** first run published Dec 16 (`research-data` `hrrr-score/`, a52dbdc) and read
         (`research/backtest.md`, "Short range"); merged Dec 17 (PR 35). Still open: Aybars's answers to the section's proposals (the `model-trust.md` wording; whether to pull
         the 18z runs for a night-before window); the scorer rule fixes and the Collins Oct 11–14 2026 rows
         (`IMPROVE.md`, short-range first run). Retest the Colorado snowfall description when 2026–27 is in the
         archive (April 2027).
      4. ~~Gauge-step column~~ merged Dec 16 (PR 36), re-run and read Dec 17 (PR 37): the Colorado and Teton gauge
         low-end verdicts now depend on the gauge step. Open for Aybars: whether to settle it another way (the PR's proposals).
      5. Question 4 (lead time) scorer: merged Dec 17 (PR 38), not yet run. Next: extend SNOTEL history on `research-data`
         (`backtest_fetch.py extend-snotel`), re-run coverage, then `score --reviewed` and the first reading.
      6. Harvest, 4 cases a day, one at a time, after the day's brief is on main (Dec 16: four filed;
         next: Thanksgiving 2019 at Jackson, Feb 2020 Utah (wet), Nov 2020 Utah; candidate list is on
         `research-data` `harvest/candidates.md`, rebuilt from `climo` if lost); 1 in 5 spot-checked.
         Extraction spec v2 on 30 fresh discussions (Sonnet and Haiku against a Fable reference).
      7. Dec 22: raise the avalanche-center email again (draft exists).
      8. Approved Dec 16 (Aybars: "the build work is approved"), after 4 and 5, one PR each: check the two suspected
         archive faults (IFS at leads 4–6, GEM at Targhee; the "Dated" item below).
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
- [ ] **~Jan 10 2027 (scheduled):** monthly playbook review: promote / demote / prune per the ladder, size
      limits, `decide.md` one page. Candidates: "Split or northern-track troughs" (3 seasons) → trusted?;
      "Ridge-topping jet" needs a second case. Recheck `model-trust.md` size. Review-value check (`IMPROVE.md`).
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

## Parked by the research gate (Dec 17; reopen when a live decision is named)
- Full 18z HRRR pull over the six seasons (PR 42's one-week test may finish). The live scorecard already
  scores HRRR's night-before run from Nov 26 on, and the 12z morning-before run (6 h older) is already read;
  reopen if that reading leaves a Tier 3 question the live rows can't answer by Jan 3.
- Settling the gauge step another way (item 4's proposals): the live score is on resort snow, not gauges.
- The short-range scorer's three rule fixes: only before a rerun that has a decision attached.

## Waiting on Aybars
- Email to the avalanche center asking for Rendezvous Bowl water, the 24-hour clock and whether the archive
  and the 5AM sheet are one series (drafted Dec 15; he said to raise it again later: ask at the Dec 22 check).
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
