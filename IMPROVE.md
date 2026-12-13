# Improve: critic backlog

The system's own list of what could be more accurate, lighter, or better built, with evidence.
Anyone working in the repo adds to it (CLAUDE.md, "Partner and critic"); the reviewer
(`pipeline/REVIEW.md`) triages it. **Cap: ~15 open items.** Merge or drop before adding past the cap.
Done items move to the bottom as one line each and get pruned monthly.

Format: `- [area] **Short claim.** Evidence. Proposal. (who, date)`. Areas: accuracy, weight, build,
process, advocate.

## Open
- [accuracy] **Per-day family column: is the direction right?** Built Dec 13: `trend.md` now has an
  IFS · GEFS column per site and day (raw grid, from stored runs; no new fetch), and the Alta SPLIT flag
  points to it. First check disagrees on direction: Mon 12/21 at CLN the raw grid says IFS ~2× wetter
  (06z), while the plume by eye had GEFS slightly wetter Dec 21–22. Likely cause: GEFS sits on a 0.5° grid
  and reads drier in mountain flow. Proposal: for a week, compare the column with the plume on any
  split day; if the direction keeps disagreeing, show only "families differ" and drop the direction.
  (Claude, Dec 13)
- [accuracy] **Our ranges are the model envelope, and outcomes land on its edges.** Dec 11–13, two
  regions: Colorado's D-1 ranges ran GEFS-to-ECMWF and every site finished at or just past an edge
  (Steamboat, Snowmass over; Winter Park under). Alta finished at the top of 9–14" with the RRFS
  mean, not the ENS anchor, closest on water (process audits in both `live/` files). Ensembles are
  underdispersive in the mountains, so an envelope isn't an 80% range. Proposal: when stating a range,
  go ~a quarter past each family's end; let the scorecard's range hit rate say after ~2 weeks whether
  that's enough. (Claude, Dec 13, session critic note)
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

- [accuracy] **The index can match old cases on type and flow, but rarely on temperature, track or
  model family.** Backfill Dec 13 (155 rows, no inference): type 80% filled, flow 86%, 700 mb temp 28%,
  track 18%, ENS-vs-GEFS 2%, phase length 7%. Those are the columns that separate a cold-smoke NW storm
  from a dense one. Proposal (needs Aybars's OK, it's a new data pull): fill 700 mb temperature and
  wind for each phase date from archived model data: measured, not guessed. **Checked Dec 13:**
  Open-Meteo's ERA5 archive has no pressure levels, but its Historical Forecast API does (700 mb
  temperature and wind; GFS from Mar 2021, so 35 of 39 cases; ECMWF HRES from 2017 might cover the
  four older ones, untested). One test call worked. About 40–80 calls once, run as a one-off GitHub
  Action (the cloud shell's shared IP hits Open-Meteo's daily cap), so no Claude usage. Lands as a
  separate measured column in the index; case-text cells stay untouched. Family and track stay blank for old cases; live calls fill
  them. Also: the Skied 1–5 grades are Claude's reading of each case's ski verdict; treat them as
  approximate. (Claude, Dec 13, session critic note)

## Questions for Aybars
Ask 2–3 per session at most, the most decision-relevant first. Remove when answered (answers go
where they belong: memory, a site file, ROADMAP).
- After a week of the Dec 13 format: is the length right (the first one ran ~1,400 words), and is the
  "What fell" table worth its space every day?
- Would you ever fly to SLC or JAC for a short-notice Tier 2 if driving loses a day? (changes lead times)
- Is there a hard budget per Tier 2 trip that should cap lodging or days?

## Done
- Dec 13: case index built and backfilled (`cases/INDEX.md`, 155 phase rows); wired into the scan, method,
  verification and monthly review. Number provenance check: 584 numbers, 1 from a paired case (labeled);
  6 ratio slips fixed.
- Dec 13: afternoon look moved 3:15 → 5:17 pm MT so the 12z IFS ENS and Utah plumes are in (Aybars OK'd);
  brief's "how we did" must compare like for like; Tier 1–2 items get Claude's own call before a question.
- Dec 13: Dec 22–23 not a Tier 2 (Aybars; Claude agrees); early-season bar rule now `[yours]`.
- Dec 13: brief format reworked with Aybars (prose like an OpenSnow post, resort-reported snow, every
  number with source and window); `pipeline/SCAN.md` §3.1. Replaces the Dec 12 "good as is" item.
- Dec 12: harvest cadence settled at 1–2 a week until 3–5 calls verified; new builds on hold until then (Aybars).
- Dec 12: no verification was scheduled for `live/jackson-2026-12-16`; scheduled for Fri Dec 18.
