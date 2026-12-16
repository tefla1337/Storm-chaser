# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first, once Tue Dec 15's verification is in)
- [ ] Raise with Aybars: the RRFS-mean anchor proposal for cold NW flow at Alta (`IMPROVE.md`, from the Dec 15
      verification: we didn't lean high enough, 9–14" vs 17–18").
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.

## Dated
- [ ] **Before any IFS statement at leads 4 to 6, or any GEM statement at Jackson, is used:** check the two
      suspected archive faults against the models' own output (IFS 0.25° in early 2024 holds about twice the
      water at long leads; GEM runs wet at Grand Targhee in every season). `research/backtest.md`, "What
      looked wrong".
- [ ] **Research month (to ~Jan 15), run from Claude Code** (`CLAUDE.md` "Where the work happens"): workstreams
      and gates in `research/PLAN.md`; the next jobs, in the order Aybars approved (each code or findings
      change is a `[SC review] ChatGPT:` PR, Mode B, unless he says otherwise):
      1. ~~RRFS save's backfill to Oct 1~~ done Dec 16: every range from Oct 1 saved with no gaps.
      2. HRRR rows in the live scorecard (NOAA read directly), and a baseline beside RRFS on the same days
         (`IMPROVE.md`, RRFS item). RRFS rows are merged (PR 25). No Snowmass row is scored yet (no stated
         report time); when one is, score it at the plume point (`DECISIONS.md`, Dec 16): the scorer reads
         the site point today. Backfill the HRRR 18z and 06z rows to Nov 26 at the seven RRFS sites, so the
         Jan 3 trial review has them (`DECISIONS.md`, Dec 16).
      3. **Short-range scorer (next build).** The history pull is done (Dec 16, `research-data` `hrrr/`,
         `rrfs_det/`): six HRRR seasons, every day Nov 1 to Apr 30 with both runs (2020-21 from Dec 2, when
         HRRR v4 began), no gaps, nothing unfinished; RRFS this season 150 runs; RRFS retrospective 62 runs
         and 2 logged gaps (the 00z runs of Jan 8 and 9 2024 are not in NOAA's archive). Design first,
         reviewed before any result is read: the windows (PLAN §6: first24, short, long), which of the nine
         stored cells stands for the upper mountain (`IMPROVE.md`, Aspen item's note), the resorts' own daily
         snow as the yardstick (`private/`), Snowmass at the plume point. `research/hrrr_points.json` may be
         edited again now that both pulls have finished; a moved point needs a new code. **Design written Dec 16**
         (`research/PLAN.md` §6, "Scorer design"; branch `design/shortrange-scorer`): review it, then build.
      4. Gauge-step column in the Blend scorer's range tables (`IMPROVE.md`; definition reviewed first, since
         the results have been seen).
      5. Question 4 (lead time) scorer on the Blend core data.
      6. Harvest, 4 cases a day, one at a time, after the day's brief is on main (Dec 16: four filed;
         next: Thanksgiving 2019 at Jackson, Feb 2020 Utah (wet), Nov 2020 Utah; candidate list is on
         `research-data` `harvest/candidates.md`, rebuilt from `climo` if lost); 1 in 5 spot-checked.
         Extraction spec v2 on 30 fresh discussions (Sonnet and Haiku against a Fable reference).
      7. Dec 22: raise the avalanche-center email again (draft exists).
- [ ] **Fri Dec 18:** Aspen station save (`obs` `aspen/`): confirm a save every day with no gap lines in
      `aspen/log.csv`; then source the positions and heights of Timberline, Mid Alt, Cloud 9 and N.Woods and
      confirm the page's clock before anything is scored (`IMPROVE.md`).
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
