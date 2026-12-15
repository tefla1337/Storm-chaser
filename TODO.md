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
- [ ] Snow score: check the first brief logs `snow_lo/hi/from/to`, appends `live/reported.csv`, and reads
      Rendezvous Bowl and Steamboat's summit stake from the pages in `SCAN.md` without an approval prompt
      stalling the run.

## Dated
- [ ] **Research month (to ~Jan 15):** workstreams, owners and gates in `research/PLAN.md`.
      Next: the backtest probe Action (which models and variables Open-Meteo's past-forecast archive holds
      at our points). Questions 1 to 3 are reviewed and frozen; question 4 is provisional.
- [ ] **When the archive probe is back (question 4 revision of `research/PLAN.md`, before any question 4
      scoring code or result):** make the changes agreed with ChatGPT on PR 10 and approved by Aybars Dec 15.
      (a) False alert: a signal counts as false only if observations cover every day of its window;
      otherwise it is left out of the false-alert rate and the number left out is reported. A signal whose
      observed days already reach the tier still pairs as a hit. (b) Grouping: repeats are grouped within
      each lead (7, 5, 3) first, across sites in a region and overlapping windows; each lead's rate is
      computed on its own grouped events, numerator and denominator grouped the same way. (c) Add to the
      tests the scoring code must pass: a signal over an observation gap is excluded, not false; a partly
      observed window that already reaches the tier is a hit; one storm signalled at two leads is one event
      in each lead, not one in total. Then ChatGPT re-reviews question 4 before it is frozen. Delete this
      item only when all three are in the plan.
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
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
