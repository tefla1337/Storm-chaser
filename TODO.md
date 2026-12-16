# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first, once Tue Dec 15's verification is in)
- [ ] Raise with Aybars: the RRFS-mean anchor proposal for cold NW flow at Alta (`IMPROVE.md`, from the Dec 15
      verification: we didn't lean high enough, 9–14" vs 17–18").
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.
- [ ] Wed Dec 16 (Thu fallback) Colorado: score the Tue night wave in `live/colorado-2026-12-12` (the file is
      verified for Fri–Mon; this wave and both short-range trial entries are still open): did "high west of the
      Divide, low on the Divide" hold this time (Mon night went the other way), and did the trial help or hurt?

## Dated
- [ ] **Fri Dec 18:** Aspen station save: confirm `obs` `aspen/log.csv` shows ok saves for both pages each day since Dec 16
      and no `gap` lines (and that `obs.yml` runs have not dropped a save for more than a day).
- [ ] **Before any IFS statement at leads 4 to 6, or any GEM statement at Jackson, is used:** check the two
      suspected archive faults against the models' own output (IFS 0.25° in early 2024 holds about twice the
      water at long leads; GEM runs wet at Grand Targhee in every season). `research/backtest.md`, "What
      looked wrong".
- [ ] **RRFS save backfill (coordinator):** the first run on GitHub was clean (Dec 16 08:01Z, 22 min: 39 runs
      from 12z Dec 6 `done`, no gaps, 3.4 GB; 48 charts verified, 1 unverified; two values matched a direct NOAA
      read; only `rrfs/` touched). Backfill done, no gaps: Dec 1 to Dec 6 (62 runs), Nov 16 to 30 (60 runs) and Nov 1 to 15
      (60 runs); no pictures that far back, so the plume read is `absent`, as designed. Sent: Oct 16 to 31
      (Dec 16 ~16:30Z; check it finished with no gaps). Still to send after it: Oct 1–15
      (`-f 'inputs[from]=…' -f 'inputs[to]=…'`). The automatic run after a plumes run fires (`workflow_run`).
      PR 24 merged; `reread_unverified` dispatched once after it (Dec 16 16:03Z, success).
- [ ] **Research month (to ~Jan 15):** workstreams and gates in `research/PLAN.md`; the next jobs, in order
      (Dec 16 on; each code or findings change is a `[SC review] Self:` PR):
      1. RRFS save's backfill to Oct 1 (item above).
      2. HRRR rows in the live scorecard (NOAA read directly). RRFS rows are merged (PR 25); no Snowmass
         row is scored yet (no stated report time). When one is, score it at the plume point (`DECISIONS.md`,
         Dec 16); the scorer reads the site point today.
      3. HRRR and RRFS history fetch for `research/PLAN.md` §6: merged (PR 26). Trial pull sent Dec 16 from
         branch `research/hrrr-fetch` (`research/hrrr_run.json` there); if clean, the full pull (six HRRR
         seasons, then `rrfs_retro` and `rrfs_ops`) by the same file. **Do not edit `research/hrrr_points.json`
         until both pulls have finished.** Then the scorer: design first (windows as PLAN §6; which of the nine
         cells stands for the upper mountain; resorts' daily snow as the yardstick), reviewed before results.
         The full resort set is private: it is in the Dec 15–16 coordinating chat's workspace and Aybars has
         the files (`resort_daily_snow.csv`, `resort_daily_snow_wy_ut.csv`); a new chat needs them attached.
      4. Per-gauge tables and their reading are merged (PRs 23, 27); the Colorado note is withdrawn
         (`DECISIONS.md`, Dec 16); the pooled Colorado and Jackson statements are reworded (Dec 16). Left:
         the gauge-step column (`IMPROVE.md`, definition reviewed first).
      5. Question 4 (lead time) scorer on the Blend core data.
      6. Harvest, 4 cases a day (next: Nov 27–30 2019 Utah; Feb 2021 Jackson or Dec 2021); extraction spec
         v2 on 30 fresh discussions.
      7. Dec 22: raise the avalanche-center email again (draft exists).
- [ ] **Next PR event:** confirm the PR monitor fired on a comment (not only on "ready for review"), stopped
      cheaply on Claude's own comment, and could push to the PR branch; if it can't push, say so to Aybars
      (`pipeline/REVIEW.md` "PR monitor").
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

## Waiting on Aybars
- Email to the avalanche center asking for Rendezvous Bowl water, the 24-hour clock and whether the archive
  and the 5AM sheet are one series (drafted Dec 15; he said to raise it again later: ask at the Dec 22 check).
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
