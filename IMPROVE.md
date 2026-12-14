# Improve: critic backlog

The system's own list of what could be more accurate, lighter, or better built, with evidence.
Anyone working in the repo adds to it (CLAUDE.md, "Partner and critic"); the reviewer
(`pipeline/REVIEW.md`) triages it. **Cap: ~15 open items.** Merge or drop before adding past the cap.
Done items move to the bottom as one line each and get pruned monthly.

Format: `- [area] **Short claim.** Evidence. Proposal. (who, date)`. Areas: accuracy, weight, build,
process, advocate.

## Open
- [accuracy] **The Jackson Tuesday hold call has drifted below its own rule.** The open call (`live/jackson-2026-12-16.md`, Quality) says holds likely from Dec 11's 37 kt p50 / 44 kt p90 at 700 mb. The 12z Dec 13 tables have Tue 5 pm at 30 kt p50 / 34–36 kt p90 in both ECMWF ensembles, under the P6 40–50 kt line, and 700 mb there is regional flow ~30–230 m below the summit (audit F-01, now labeled in `flow`). This morning's brief kept "likely lift holds", which now rests on Alan's and NWS's gust numbers, not our flow. Proposal: at the Dec 18 verification, score the two separately (P6 flow threshold; gust-based claim). If holds happen at ~30 kt regional flow, P6's threshold is too high for cold-front gusts; if not, the brief should drop a hold claim once our flow falls under the line. (Claude, Dec 13, session critic note)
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
- [accuracy] **Nothing is verified yet, and the build hold is leaking.** Still 0 of 3 calls scored. `live/colorado-2026-12-12`
  said "fill in Sat–Sun" and has its observations in the file, but Score and lessons are blank and it had no
  scheduled verification (added to Tue Dec 15 by the Dec 13 review). Meanwhile Dec 13, under the Dec 12 hold,
  shipped the case index (agreed exception), archive700 workflow, the per-day family column, two README
  rewrites with graphics, and ~1,100 lines of audit fixes. Audit fixes are "fixes to what exists"; the rest
  is new build. Proposal: nothing new (docs, graphics, one-off data pulls included) until Colorado, Utah
  and Jackson are scored (Dec 18). (Claude, Dec 12; review Dec 13)
- [weight] **No input has to earn its place, and its meter was removed.** Five ensembles, NBM, Utah plumes,
  WeatherBell, OpenSnow, Seth and climo all cost time and usage; none is scored on whether it changed a call.
  The brief's "Moved the call" footer (added Dec 12) was dropped in the Dec 13 format rework (541ddb3,
  SCAN.md §3.1); the Dec 13 brief has no such line, so this item and REVIEW.md's "which inputs moved calls"
  have no data. Proposal: restore the one footer line ("Moved the call: <input> → <call/range>, or nothing
  new") for a month, then drop what never moved one. (Claude, Dec 12; review Dec 13)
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

- [accuracy] **Archived 700 mb data added; two limits remain.** Dec 13: 35 of 39 cases have a measured 700 mb
  column (GFS archive; ECMWF agreed within 0.7 °C on 11 dates; 9 of 10 case-text numbers agree). The
  case-text word bins were one bin off in 12 of 37 rows, so matching uses the archive. Limits: (1) the
  phase window (06 MT → 12 MT next day) misses fronts that pass before dawn (utah-2024-02-15, 2.1 °C
  off); phase start times in the rows would fix it. (2) At JHRV and the Colorado Divide the model ground
  sits near or above 700 mb, so wind there is approximate (GFS vs ECMWF up to 11 kt / 38° at Berthoud);
  for Colorado 600 mb may be the better level. Proposal: leave both until a few verified live calls show
  whether the column helps matching. Track, families and phase length stay sparse for old cases.
  (Claude, Dec 13)

- [accuracy] **The LCC NW-flow card's open question is duration, and the index can't answer it.** 24 of 30
  Utah NW-flow rows in `cases/INDEX.md` have Hours "–". The two ends of the card both turn on it:
  utah-2022-11-28 (half a day, upper end far high) vs utah-2021-02-11 (~48 h, Alta 65" vs an NWS advisory).
  SLC discussions usually state the expected NW-flow duration at D-1 ("36+ h", "through Wednesday"), which
  is forecast-visible, so it isn't inference. Proposal: one pass over the Utah cases whose AFDs are already
  in `sources_read`, filling Hours from the D-1 discussion's stated duration (labeled as forecast); then
  check whether ≥24 h vs ≤12 h splits the D-1 ratios. If it does, add it to the card's **When**. (Claude, Dec 13)

## Questions for Aybars
Ask 2–3 per session at most, the most decision-relevant first. Remove when answered (answers go
where they belong: memory, a site file, ROADMAP).
- After a week of the Dec 13 format: is the length right, and is the "What fell" table worth its space
  every day? Evidence so far: 503 words Dec 12, 651 Dec 11, 1,852 Dec 13 with the afternoon update, on a
  week with nothing worth a trip. Reviewer's suggestion: ~800 words max, "What fell" only the morning after
  a storm, afternoon update ≤5 lines when nothing moved.
- Does the Dec 12 build hold cover docs/README graphics and one-off data pulls (archive700), or only
  pipeline lanes? Dec 13 shipped both under the hold (review Dec 13).

## Done
- Dec 13: Aybars: always drives, never flies; days are the budget (Tier 2 ~3 nights, Tier 1 5–6 max), in
  `chase-rules.md`. Harvesting paused after two missing-season cases; 3–4 a week toward missing seasons once
  Aybars restarts it (ROADMAP). Afternoon look runs daily until Jan 3 (practice mode).
- Dec 13: Project instructions updated by Aybars (critic role, Jackson wording); drift item closed.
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
- Dec 13 (review): the 5:20 pm afternoon update kept "heads-up Thu 12/17 / commit Sat 12/19" for Dec 22–23
  Utah ~4 h after Aybars ruled it not a Tier 2 (season note; reopen only at ≥1.5" water at Alta-Collins; the
  brief's Blend had ~10" snow). The afternoon look didn't read the season note; it now does (SCAN.md).
  Harvest cadence lines in TODO/IMPROVE aligned with ROADMAP (paused). Colorado verification scheduled.

## Review 2026-12-13
Dec 9–13 log (50 commits), briefs Dec 11–13, 3 live calls, scorecard (4 rows, 0 scored; Dec 11–13 storm predates logging), lane freshness (all fresh), cross-file consistency.
