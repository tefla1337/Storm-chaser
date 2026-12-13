# Improve: critic backlog

The system's own list of what could be more accurate, lighter, or better built, with evidence.
Anyone working in the repo adds to it (CLAUDE.md, "Partner and critic"); the reviewer
(`pipeline/REVIEW.md`) triages it. **Cap: ~15 open items.** Merge or drop before adding past the cap.
Done items move to the bottom as one line each and get pruned monthly.

Format: `- [area] **Short claim.** Evidence. Proposal. (who, date)`. Areas: accuracy, weight, build,
process, advocate.

## Open
- [accuracy] **The new SPLIT flag can't say which days the families disagree on.** It reads cumulative
  percentiles, so a split in today's storm shows on every later day (Dec 18–20 in the 00z Dec 12 run).
  The `flow` lane already stores raw GEFS and IFS ENS members (`runs/`, GEFS `table: false`). Proposal:
  a per-day GEFS/ENS median water ratio at CLN in `latest/alta.md`, no new fetch; the downscaling
  scales both families alike, so the raw ratio should carry over. Check it against the plume first. (Claude, Dec 12)
  More evidence Dec 13 (00z run): SPLIT flagged from Sun 12/20, but by eye from the plume the families add
  about the same amount Dec 21–22 at CLN (ENS ~+11", GEFS ~+13"). The gap was earlier GEFS-wet days
  carried forward, so a reader who follows the flag would wrongly split the Dec 21–22 storm. (Claude, Dec 13)
- [accuracy] **Nothing is verified yet.** 0 of 2 open calls scored; the playbook rests on harvested
  cases and expert claims, never on our own scored calls. Proposal: no new lanes or sources until 3–5
  storms are verified; verification beats features. (Claude, Dec 12)
- [weight] **No input has to earn its place.** Five ensembles, NBM, Utah plumes, WeatherBell, OpenSnow,
  Seth and climo all cost time and usage; none is scored on whether it changed a call. Proposal: the
  brief's "Moved the call" line (added Dec 12) for a month, then drop what never moved one. (Claude, Dec 12)
- [accuracy] **Confidence labels are uncalibrated.** Now measurable: the scorecard reports range hit rate
  by confidence. Proposal: once a slice has ~5 storms, the reviewer says whether "high" earns it and
  whether ranges hit ~80%. (Claude, Dec 12)
- [accuracy] **Scorer caveats to watch.** SNOTEL sits lower than the resorts (water is fair, inches rough);
  the NBM window is 6 h shifted; a brief that skips rows makes misses look like gaps. Proposal: after
  two weeks, check that rows are being written every storm day and that the misses list is real.
  (Claude, Dec 12)
- [weight] **The start-of-chat read is the whole playbook (~600 lines + sites).** Aybars chose to keep it
  for now (Dec 2026). Proposal: the reviewer estimates the cost once a month; revisit a tiered load
  (decide.md + region files first) only if usage becomes a problem. (Claude, Dec 12)
- [build] **The GitHub connector can't write here** (403 on push_files, Dec 12). Sessions push with git
  after attaching the repo. Proposal: leave as is; note it so sessions don't waste calls. (Claude, Dec 12)
- [advocate] **The claude.ai Project instructions drift from the repo.** They still say
  "Jackson Hole/Targhee" and lack the critic role; only Aybars can edit them. Proposal: keep
  `PROJECT_INSTRUCTIONS.md` as the source and tell him when it changes. (Claude, Dec 12)

## Questions for Aybars
Ask 2–3 per session at most, the most decision-relevant first. Remove when answered (answers go
where they belong: memory, a site file, ROADMAP).
- After a week of the Dec 13 format: is the length right (the first one ran ~1,400 words), and is the
  "What fell" table worth its space every day?
- Would you ever fly to SLC or JAC for a short-notice Tier 2 if driving loses a day? (changes lead times)
- Is there a hard budget per Tier 2 trip that should cap lodging or days?

## Done
- Dec 13: brief format reworked with Aybars (prose like an OpenSnow post, resort-reported snow, every
  number with source and window); `pipeline/SCAN.md` §3.1. Replaces the Dec 12 "good as is" item.
- Dec 12: harvest cadence settled at 1–2 a week until 3–5 calls verified; new builds on hold until then (Aybars).
- Dec 12: no verification was scheduled for `live/jackson-2026-12-16`; scheduled for Fri Dec 18.
