# Improve: critic backlog

The system's own list of what could be more accurate, lighter, or better built, with evidence.
Anyone working in the repo adds to it (CLAUDE.md, "Partner and critic"); the reviewer
(`pipeline/REVIEW.md`) triages it. No fixed cap (Aybars, Dec 19): drop items that are done, stale or superseded, and merge duplicates.
Done items move to the bottom as one line each and get pruned monthly.

Format: `- [area] **Short claim.** Evidence. Proposal. (who, date)`. Areas: accuracy, weight, build,
process, advocate.

## Open
- [accuracy] **The brief works out the band and odds by hand, so what Aybars reads is not checked against the rule.**
  Dec 21 (likely band and odds grading): `pipeline/SCAN.md` Write has the scan compute §4's band, z-scores and
  normal tail chances itself each morning; `pipeline/band_score.py` now holds the same rule as tested code (`band`,
  `lines`), and the grading assumes the brief printed exactly that. A slip in a hand-worked tail chance would go unseen,
  and every brief carries up to eight sites. One already has: the Dec 20 brief's A-Basin line (3–12", most likely 7")
  left out the 18" line, which sits at exactly 1.5× the high end and should show (5%) (ChatGPT, PR 85). Proposal: give `band_score.py` a one-line mode (`--brief LO ML HI`, printing
  the band and odds text) and have the scan call it; full review, since it touches `SCAN.md`. (Claude, Dec 21)
- [advocate] **The brief can give a rarity tier but not the percentile Aybars asked for.** Dec 21 (branch
  `build/rarity-in-briefs`): the published table (`research-data` `rarity/resort_windows.md`) gives three cuts per
  resort and window, so a brief can say "rare, top 10%" but not "about the 95th percentile", which is what Aybars
  asked for on Dec 17 ("How rare, in conversation"). The gap check also shows Aspen Highlands and Copper losing about
  a fifth of 5- and 7-day windows, close behind Targhee and A-Basin, but only those two are flagged. Proposal: at the
  next rarity rerun, publish each resort's ranked totals as deciles (aggregates, no dates) so the brief can place a
  forecast between cuts, and name every resort above a fixed gap share instead of two by name; full review, a
  definition change for Aybars's yes. (Claude, Dec 21)
- [accuracy] **The batch 2 scorer prints coverage in whole percents where its "too narrow" label turns on a decimal.**
  Dec 20 (replay-data `batch2/score/summary.md`, 87c4f41): the formula's range is labelled too narrow at "71% 90% [63%,
  80%]"; the upper end is 79.6% (the reading's recount), so the label and the printed interval look at odds, and the
  verdict rests on 0.4 of a point. Proposal: print coverage intervals to one decimal in `summary2`, light review, and
  treat a label within a point of its bar as marginal in any reading. (Claude, Dec 20)
- [accuracy] **Batch 2's formula is raw NBM on every 2024-25 replay, so T1 there is 0 by construction.** Dec 20
  (formula-v1 freeze, replay-data 90379ed): fitted without 2024-25, F2 beat F0 by 3.8% on left-out error, under the
  5% bar, so the set `minus-2024-25` stays at F0 while the other three sets pick F2 (5.2 to 5.6%). Those replays
  (25 of 60) give d = 0 on every exact-tiled pair, pulling T1 toward 0 and making result 2 ("no better than NBM")
  easier to reach on a third of the rows. Nothing to change in the fixed design (§8 allows the rungs to differ); the
  reading should print T1 with and without the 2024-25 replays beside the pooled number, as a description, and say
  how many pairs are d = 0 by construction. (Claude, Dec 20)
- [build] **`replay.py` writes cp1252 and CRLF text on Windows.** Dec 20: `packet2` on Aybars's PC wrote every
  batch 2 packet in cp1252 with CRLF (`Path.write_text` with no encoding or newline), so bytes and hashes differ from
  a Linux build; the frozen packets (replay-data c829977) were rebuilt with UTF-8 and LF forced by a wrapper.
  Proposal: pass `encoding="utf-8", newline="\n"` in every `write_text` in `pipeline/`, with a test, light review.
  (Claude, Dec 20)
- [build] **The packet year scrub still misses a few rare shapes.** Dec 20 (PR 82 review): two-digit seasons
  ("the 22-23 winter", "'22-'23"), em-dash or Unicode-hyphen ranges ("2023—24" becomes "[year]—24") and "12/2023"
  are neither scrubbed nor flagged by `leaks()`; none occurs in the 80 cached discussions behind batch 2's packets.
  Proposal: add them to `scrub_years` and `leaks()` before any batch 3 packet is built, light review. (Claude, Dec 20)
- [accuracy] **In daylight time no lead-2 row at any verdict site is an NBM pair, so batch 2's T1 has no lead-2 rows
  from mid-March on.** Dec 20 (formula fit script PR): the loader check found lead 2 offset at Alta (+1 h, its 04:00 MST
  clock) and Grand Targhee (-2 h, 07:00) all season, and at the 05:00 sites (Jackson Hole, Steamboat, Arapahoe Basin) by
  an hour once clocks change (5 am MDT is 11z; NBM's 6 h periods end at 06z and 12z). §7 Batch 2 keeps only exactly
  tiled rows as pairs, and lead 1 is unaffected (1 h periods to f036). So T1's lead-2 pairs come only from
  standard-time mornings at three of the five verdict sites, and late-season storms count only at lead 1. Proposal: when
  the draw is committed, print paired rows by lead, month and site beside it, so the reading states the gap; no change
  to the fixed design. (Claude, Dec 20)
- [accuracy] **`nws` rows summed from the point forecast's text periods can double-count the first hours of a storm.**
  Dec 20: NWS Salt Lake's Alta text says "Tonight: snow after 5am ... 3 to 7 inches" and "Monday: 6 to 10", while the
  grid's 6-h steps put ~5.1" in 5-11 am Monday and sum to ~12.6" for the Tue + Wed report mornings; adding every text
  period gives 14-26". Today's row left the overnight period out (11-19", noted in the row) as a judgment call, and
  Riverton's "tonight 2-4, after 2am" was kept. `pipeline/SCAN.md` Write step 4 says "summed over the same mornings"
  but not how to treat a text period that only clips the window. Proposal: build the `nws` row from the grid's 6-h
  snow steps in `flow` `latest/nws.md` (sum the steps whose end falls inside the report window; range from the text
  periods only when no step crosses a boundary), as code in the fetcher rather than by hand at each scan. (Claude, Dec 20)
- [process] **A definition can pass review on synthetic data and still fail on the first real run.** Dec 20 (PR 77):
  the resort-cycle rarity definition passed three ChatGPT rounds and a blind Fable review that recomputed 3,600
  aggregates, all on made-up data. On the private set, cycles with a 1" storm day ran a median of 14 to 34.5 days among
  rare cycles. At 3" six resorts still failed a 10-day check fixed before that run. The unit was changed twice after
  real results, on Aybars's decisions, ending with fixed 3/5/7-day windows. Nobody had looked at how the real data
  behaves: half of mid-winter mornings are 1"+, and about a third of Targhee and A-Basin windows hold estimated days.
  Proposal: any definition built on private or new data gets a "shape" step in its `--check` before review closes.
  That means counts only (share of active days, gap rate in-season, and for an event rule the length distribution
  of its events), with a sanity bound written down first. Reviewers then judge the definition against the real
  shape, not only against fixtures. Also open: wire the table into `SCAN.md` "Rarity" and `decide.md` §6 (`TODO.md`). (Claude, Dec 20)
- [accuracy] **Family-mean rows in an overlap carry the visible (GEFS) line's value for both families.** Dec 18
  (family-means PR): where the two thick lines lie within about a line width (15 px, ~3" on a 0-100" axis) the hidden
  line cannot be read, so both get the top line's value, flagged "overlap" (the rule set in the brief). On the ten
  Alta pictures on hand (Dec 12-18 00z/12z) 90 of 396 GEFS steps and 90 ECMWF steps were overlap steps, mostly on the
  zero line before snow starts; 7 ECMWF overlap values failed the check against a later own reading (the hidden ENS
  line was lower), which is the bias this rule carries. Proposal: once the card has counted rows, compare overlap and
  non-overlap rows' errors; if overlap rows differ, read a partly hidden line from its free outer edge (half a line
  width in, as the zero-line rule does) instead of giving it the top line's value, or leave overlap rows out of the
  slices. Also: the reading runs only on the original picture while plumes keeps it (7 days), since the 64-colour
  copy broke the OCR on 5 of 10 runs. The title is OCR'd at 2x since Dec 18 (A-Basin's "39.679N" read "39.6/79N" at
  4x); the scale was chosen on the 188 titles on hand only, so a new site or title format may need a look. (Claude, Dec 18)
- [accuracy] **OpenSnow's snow-summary day boundaries are unknown, so `opensnow-model` rows sit on an assumed window.**
  Dec 17 (expert-rows scorer PR): nothing in the repo says when OpenSnow's "next 5 days" starts or ends, or how its
  per-day lines map to a resort's report mornings; the Dec 15 brief found the pages showed only 5- and 10-day totals.
  `pipeline/SCAN.md` Write step 4 uses the simplest rule (5-day total read at the morning scan = report mornings
  issued+1..issued+5) and marks it unconfirmed. A report morning M covers about 5 am M-1 to 5 am M, so snow on
  calendar day D shows mostly on morning D+1 (its midnight-5 am part on morning D). Two things are unknown, and
  the rule is right in two of the four combinations: (a) whether day 1 at the morning scan is today or tomorrow
  (the PR 64 reviewer read A-Basin's page at ~9:20 pm MT Dec 17: "Next 1-5 Days" ran Fri 18 to Tue 22, so day 1
  was tomorrow at least in the evening; a morning read may differ); (b) whether a page day is a calendar day or is
  labelled by report morning (5 am to 5 am ending that morning). Day 1 today, calendar days: snow on today..+4 is
  reported issued+1..issued+5, the rule is right (less the hours before the read). Day 1 tomorrow, calendar days:
  the snow is reported issued+2..issued+6, the rule is a morning early. Day 1 tomorrow, report-morning days: right.
  Day 1 today, report-morning days: the snow is mornings issued..issued+4, the rule is a morning late (and morning
  issued is already reported). (PR 64 first had the direction backwards.) Also: the page is a resort number, scored
  on the site's stake (Steamboat: the summit stake). Proposal: before any `opensnow-model` score is quoted, settle
  (a) by noting the page's first day label at the morning scan, and (b) from OpenSnow's own help pages or by matching
  two or three days of per-day lines against the next mornings' reports; then fix the rule (and use per-day lines
  if they map cleanly) in SCAN.md and note from which issue date rows follow it. (Claude, Dec 17; corrected Dec 18
  after the PR 64 review)
  Dec 18 morning scan (~10:25 MT, five Colorado pages): "Next 1-5 Days" ran Fri 18 to Tue 22, so at the morning scan
  day 1 is **today**; the Dec 17 9:20 pm MT read had the same Fri 18 start. Both fit day 1 = the current **UTC** date
  (9:20 pm MT Dec 17 is 04:20Z Dec 18), so (a) looks settled for the morning scan; (b) is still open. (Claude, Dec 18)
  Dec 19 (scan ran late, ~2:05 pm MT = 21:05Z): five pages ran Sat 19 to Wed 23, day 1 again today. Rows still follow
  the written issued+1..issued+5 rule, which is a morning late if page days are report mornings. (Claude, Dec 19)
- [accuracy] **In the first blind replay the method added nothing measurable to the raw NBM on snow, and both
  under-called the big days.** Dec 17 (`research/backtest.md`, "Replay"; 36 main replays, a description, no test run):
  rescored (d423dcb) paired rows ours closer 29, NBM 23 (n=80), mean miss 1.6" against 1.7"; 6"+ slice 13 against
  13 (26 paired rows), 3.8" each; 43 of 80 of our numbers within 0.5" of NBM's (first scoring, history: 59 of 100). In the 6"+ slice (n=49, 22 storms) 19 rows
  were reported only against 9 forecast only, the range held on 32, and 12"+ was reported on 13 rows with our most
  likely there on 3. Where our 6"+ number went under NBM's it was further off on 8 rows and closer on 5 (rescore). Against
  it: thin packets (no experts, ensembles or point forecast), one model, seasons pointing three ways, Jackson and
  Steamboat scored on headlines, and the year was not hidden (45 of 48 named it; no amount recalled). Proposal: do
  not widen ranges or reweight NBM on this; fix the test and the leak check in `research/PLAN.md` §7, run a
  batch 2 of 50 to 65 that stands alone, and fit the combining formula on the stored archive, not on replay rows,
  so batch 2 can test formula, forecaster and NBM side by side. (Claude, Dec 17)
- [build] **The SNOTEL fetch sometimes hangs until the obs job's 10-minute limit cancels it.** Dec 17 (scheduled
  runs thread): 3 of the last ~30 `obs` runs were cancelled in `Fetch SNOTEL` (Dec 14 21:32Z, Dec 16 06:29Z, Dec 17
  15:05Z) with no HTTP or error line printed, so the first request hung rather than failed; `get_json` sets a
  120 s socket timeout, which a slow server trickling bytes never trips. The outside timer now fires every run, so
  this is the main way an obs run is still lost. Proposal (light-review plumbing): give each request a hard total
  deadline (e.g. run it in a thread and give up after 90 s) and print which station it was on, so a hang becomes
  a logged retry instead of a cancelled run. (Claude, Dec 17)
- [accuracy] **Utah Snow Ensemble rows rest on two unmeasured clocks.** Dec 17 (Utah ensemble scoring PR): which run
  counts for a lead assumes the Alta text page posts with the pictures (pictures: 11.0-16.4 h after the run, 13 runs);
  its own posting time is not logged, and in daylight time (from Mar 14 2027) a 00z posted after 16 h was not on
  screen by the 10:00 MDT brief; known-late runs cannot be excluded until it is. The 24 h is also differences of
  cumulative percentiles, not each member's 24 h: since the Dec 18 revision (ChatGPT review) the median change is
  scored as a proxy, crossed rows are kept, and no range is graded. Proposal: log the text page's Last-Modified in
  `publish-times.csv` (one line in `fetch_utah_text.py`) before Mar 14 and drop as-of pairs whose run posted after
  the issue time; store member increments (or the page's daily quantiles, if it has them) to grade a range.
  (Claude, Dec 17; updated Dec 18)
- [process] **Method version: three gaps the PR 57 review named, deferred.** Dec 17 (Claude independent review of
  PR 57): (1) the bump rule excludes pipeline code flatly, but a `pipeline/flow.json` or `plumes.json` change that
  alters which models a forecast reads changes how an amount is made; (2) nothing checks that a commit changing a
  card's Rule/When/Do/Status also moved `current m…`; (3) labels reach a ledger row only at first score, so a label
  added to the CSV later shows on the scorecard line but not in either ledger (append-only by rule). Proposal: decide
  (1) in one clause of `pipeline/SCAN.md` "Method version" (or a deliberate no); add a check for (2) only if a missed
  bump is seen; leave (3) as a note. (Claude, Dec 17)
- [process] **The expert log depends on the scan remembering to write it, and nothing checks that it did.** Dec 17
  (PRs 59 and 60): the `experts` branch now saves every NWS discussion since Oct 1 by itself (2,567 issuances on the
  first run), but OpenSnow, Jim and Seth reach `live/experts.csv` only if the scan writes rows; the CSV checker in
  PR 60 catches bad rows, not missing ones. Full copies of paid and social posts are not kept (Aybars left it to
  Claude, Dec 17: summary, numbers, one short quote and the link are enough to score against; a job on his PC would
  add a dependency on the machine that is already a weak point). Proposal: once PR 60 merges, the weekly review
  counts days where `jim/index.csv` or `seth/index.csv` has a new post but `experts.csv` has no row for it, and
  lists them; revisit full copies only if blind replays show they need the experts' reasoning, not just their
  numbers. (Claude, Dec 17)
- [accuracy] **IFS 0.25's stitched hours in 2025–26 may come from other runs than the stitching rule says.** Dec 16
  (PR for the two archive faults): against ECMWF open data, run Dec 10 2025 00z, `previous_day7` summed over the eight
  sites, 6-h windows ending Dec 17 06z to Dec 18 00z: one matched the rule's run (16.3 against 16.0 mm), one the run a
  day older (5.6 against 5.4), two no run (1.9 and 20.1 against 0.2–6.1 and 0.0–32.6 from the five runs tried). One run, four windows;
  the reconstruction gate (2026 runs) passed. Proposal: check two or three more 2025–26 runs with the same scratch method
  before any IFS 0.25 lead-time statement for 2025–26 is read as one run's skill. (Claude, Dec 16 2026)
- [accuracy] **The scorecard is the right core; it needs every forecast logged, slices for the days that
  matter, and a fixed first reading.** Audit, Dec 17, revised after Aybars's answers and the PR 45 review.
  What works: calls go into `live/forecasts.csv` before the report morning they score (some only hours before,
  e.g. evening issues), append-only, timestamped by git, with the brief's inputs saved; resort reports carry
  reported vs estimated and the report time; the scorer is public, reruns in Actions and compares us with the
  Blend. Snow amounts at the resort drive his decisions, so they stay the first thing graded. Gaps: (1) not every
  forecast was logged (only ≥ 0.15" or WATCH): changed in `pipeline/SCAN.md`, PR 45; (2) the counted rows so far
  come from one Colorado night, about one independent result (scorecard); a range hit rate is worth reading at
  roughly 30–40 storms (±12–15 points around 80%), timing unknown; (3) no slice for the days he'd drive for
  (`TODO.md` B); (4) truth gaps: Winter Park and Snowmass, already among the counted rows, and three other
  resorts have unconfirmed report windows (PR 39); reports are typed in by the scan, so a 1-in-10 spot-check
  is cheap; (5) the single 2025–26 hold-out left most storm-size cells (0.25"+ water) unable to pass before
  April: replaced by a season-by-season check (`ROADMAP.md` §3, PR 45); (6) a rule card change names no later
  check: each should name its scorecard slice and recheck date; (7) no workflow runs `pipeline/test_*.py` on
  PRs; (8) resort-snow findings use `private/`, so the reviewer can't rerun them: say so on each such PR. (Claude, Dec 17)
- [accuracy] **The backtest scores some gauges against a forecast point kilometres away.** Quick look, Dec 15
  (`research-data`, `quicklook/QUICKLOOK.md`, exploratory): the Blend was read at one point per site, and
  the gauges paired with it sit 4.6 km (Copper), 4.2 (Grizzly Peak), 8.9 (Phillips Bench), 10.2 (Tower), 22
  (Castle Peak) and 31 km (Independence Pass) from it; only Loveland Basin, Berthoud Summit, Grand Targhee
  and the Utah gauges are within 2.4 km. The pooled Colorado and Jackson figures on `research/backtest.md`
  mix both. The live scorecard pairs sites and SNOTEL the same way. Per gauge, the co-located Loveland Basin
  still misses low (26–36% of wet-forecast days at lead 1) and Berthoud less (13–26%), so the Colorado
  result is not only distance; gauge against pillow shows no undercatch at Copper. Proposal (revised Dec 15 after
  weighing the cost): do not re-read the Blend archive now. It would properly pair only Copper and Tower;
  the Aspen and Teton Pass gauges are far from their resorts whatever point the forecast is read at, and
  no column is today's Blend. Instead: print per-gauge tables from the data already pulled
  (`blend_score.py`, small) and rest Colorado statements on the gauges within 2.4 km; read HRRR and RRFS
  at each gauge's own point from the start (`research/PLAN.md` §6); use the resort snowfall history as the
  Colorado yardstick. Re-read the Blend only if a paired Blend-against-HRRR comparison at Copper or
  Steamboat turns out to matter. **Dec 16 (PRs 23, 27):** the per-gauge tables exist and are read
  (`research/backtest.md`, "Per gauge"). The Loveland Basin figure above did not survive: most low misses
  there are a 0.0" reading against a 10th percentile under 0.10", below the gauge's 0.1" step; the Colorado
  note is withdrawn (`DECISIONS.md`). Neither a finding nor a clean bill. The gauge-step column is built and
  merged (PR 36, Dec 16; definition in `research/PLAN.md`); re-run and read Dec 17 (PR 37); the question is dropped (Aybars, Dec 19): the gauge-dependent verdicts stay as they read. The pooled Colorado and Jackson statements were reworded Dec 16. Deferred from PR 29:
  §6 leaves out days a gauge's total fell by more than 0.10" (22 of 11,388 gauge-days); question 1 still scores
  them as zero, which can favour a dry forecast. Proposal: drop them from question 1 as well, in the same change.
  (Claude, Dec 15, 16)
- [process] **A harvested case can't pass lint until someone else edits the playbook.** Dec 16, four cases:
  each worker's lint exited 1 on the same expected flags (orphan, uncited pattern, missing forecaster
  scorecard rows), because `sc-harvest` may not touch `playbook/`; the coordinator then applied the worker's
  proposed diff, trimmed it (twice: a citation the daily record couldn't support, a dated example proposed for
  a sites file) and re-ran lint. Also `cases/lint_cases.py` fails on Windows (`KeyError: 'playbook/patterns.md'`
  from backslash paths; needs `PYTHONUTF8=1` too). Proposal: let `sc-harvest` commit scorecard rows and
  evidence-tag additions on its branch (not new rules or wording), so lint passes where the case is written and
  the coordinator reviews one diff; and normalise paths in the lint (one line). (Claude, Dec 16, session note)
- [build] **Short-range fetch: two limits left by the final review of PR 26 (Dec 16).** (1) A point moved
  between the HRRR pull and the RRFS pull is not stopped: the moved-point check looks only in the label's own
  directory (`hrrr/` or `rrfs_det/`). Harmless while `research/hrrr_points.json` is untouched until both
  pulls finish; proposal: check across both directories (one line). (2) The lane's README has no expected-run
  count, so "0 unfinished" does not prove a season complete (a job that dies is red but leaves no row);
  after the full pull, count stored run-days per season against the calendar. Also: a masked value is
  stored empty but not logged (none in 362 real runs).
- [gap] **Aspen's own hourly station pages are not saved, and they hold only about 25 hours.** Aybars, Dec 16:
  `weather.aspensnowmass.com/snowmass-summary.html` and `/highlands-summary.html`. Read Dec 16: hourly rows
  (Snowmass: Timberline and Mid Alt total and new snow, and a Timberline block with 1 h, 12 h and 24 h new
  snow, water and density, the 24 h values filled at 06:00; Highlands: Cloud 9 and N.Woods new snow and
  water, and a 7 am new snow, water and density row). No archive, no elevations or positions, no time zone
  stated, "raw and unverified". Why it matters: Snowmass and Highlands have no SNOTEL within 24 km of the
  forecast point and no stated report time, so today nothing at Aspen can be scored; an hourly record at the
  mountain would let any 24 h window be built, for water as well as snow. Proposal: a small daily save of
  both tables to `obs` (one fetch after 07:05 MT; a build-hold exception for Aybars to approve), then source
  the stations' positions and heights and confirm the clock before any row is scored. Each day not saved is
  lost. **Approved Dec 16; built Dec 16** (`obs` `aspen/`, `pipeline/README.md`). Still open before anything is
  scored: the positions and heights of Timberline, Mid Alt, Cloud 9 and N.Woods; the clock (the page's "Last
  refreshed 09:05" matched a server Last-Modified of 16:05 UTC on Dec 16, which points to MST, but whether it
  shifts to MDT in March is not stated); whether the Snowmass 06:00 24 h block and the Highlands 07:00 "7am" group
  are what the resort's morning report uses. The table has no Snowmass Base group (Base is only a chart line). Related, for the HRRR scorer's design (before results are
  read): Aybars cares about the upper mountain, and the model's nearest cell sits 215 to 494 m below 7 of 10
  resort points; PR 26 stores the 3x3 block, so define which cell stands for the upper mountain (for
  example the one nearest the stake's height) in the design, not after. (Claude, Dec 16)
- [accuracy] **RRFS is read as pictures and never scored, though NOAA publishes its numbers.** `pipeline/SCAN.md`
  ("No RRFS rows in the scorecard") says the Utah site gives RRFS only as images, kept four days, and waits
  for a text product. NOAA's operational archive has the deterministic run and every ensemble member as
  GRIB with an `.idx` since Aug–Sep 2026, water and snowfall as records under 1 MB (`research-data`,
  `shortrange-probe/PROBE.md`). Without a daily save there is no RRFS record to score next winter either,
  and NOAA's retention is not known. (Save built Dec 15; scorer rows built Dec 16, item below.) Checked Dec 15 on the 18z run at Storm Peak (`shortrange-probe/`):
  the Utah plume is NOAA's control and five members at the same grid point (water 0.13–0.49", mean 0.27"
  in both); its snow is Utah's own ratio (mean 4.4") where NOAA's files carry the model's snowfall (mean
  5.4"); and a pixel reading of the saved image returns the plume's lines to about 0.02" of snow, so the
  Utah snow number the briefs quote can be scored from the picture. Proposal (a live-lane change, so a build-hold exception for Aybars):
  after `research/PLAN.md` §6 has the fetch code, read RRFS and its members at the sites from NOAA once a
  day into the `runs-<season>` branch, and add scorecard rows once SCAN.md's two prerequisites are met.
  (Claude, Dec 15)
- [build] **RRFS save: after the borrowed-width fix (PR 34, merged Dec 16), three loose ends.** (1) Watch on the first long heavy storm whether the tightened steep test leaves more water hours out of the NOAA comparison. (2) A cropped real-chart fixture for the borrowed-width case, to test the panel wiring (ChatGPT, Dec 16). (3) Re-read the charts stored `unverified` to count how many now verify. (Claude, Dec 16)
- [build] **RRFS save: open points from the build (branch `lane/rrfs-save`).** (1) The workflow has not run in
  Actions yet (tesseract install, the push to `runs-<season>` beside `keep_runs.yml`); the script ran locally on 8
  real cycles. (2) Snowmass: the Utah plume is drawn for 39.173, -106.953, ~1.9 km from `flow.json`'s point and a
  different 3 km grid cell; the save reads both (`SMASS-plume` for the check), but which point should be scored
  is open. (3) 06z Dec 14 at Storm Peak: one plume member ends 0.015" below every NOAA member (2.4 px; the mean
  agrees), so that chart is stored unverified; if this recurs, Utah's totals may not be NOAA's 0-60 h run
  totals. (4) Passing charts' worst hour reached 0.012" of the 0.015" tolerance. (5) For the scorecard PR
  (review of PR 21, Dec 16): scoring only `verified` Utah rows may be biased, since member ends are read 3 px
  before the chart's end and steep hours are left out of the check, so heavy-precipitation charts are the
  likeliest to be unverified; and steep-hour snow means are looser than 0.02" (the reviewer's and the lane's
  readings differed by 0.002-0.10" on seven). Count who fails before choosing the filter. (6) Simpler concurrency (review of PR 21,
  round 3): one concurrency group with `queue: max` (GitHub's documented setting; up to 100 runs wait, none
  cancelled) would mean runs never overlap, so the 14-line publish would do and `merge_rrfs` could go. Untested
  in Actions, like the rest; propose it once the lane has run there. (7) From the review of PR 24: (a) a legend that is
  not in the upper-left corner is read as the mean line (synthetic; every picture so far has it there). Guards: a
  chart with no legend box found is unverified, and the hourly mean of an accumulation must never fall. (b)
  `reread_unverified` does not reach charts stored `refused`; after a reader fix those need it too. (c) For the
  scorecard change: an exact zero is stored as about -0.0013" (hour-0 rows): floor at zero when scoring. Proposal: check the
  first week of Actions runs and the verified/unverified counts in `rrfs/*-log.csv` before the scorecard PR. (Claude, Dec 15)
- [build] **RRFS rows in the scorecard: open points (branch `lane/rrfs-score`, Dec 16).** (1) The 5 h posting
  delay: the `plumes` branch's `publish-times.csv` has the Utah site's Last-Modified for 8 RRFS runs, 4.97-5.02 h
  after the start; NOAA's files ~3.5 h. The cutoffs (20:00 MT the day before, 06:00 MT the day) sit 2-4 h from a
  posting time. (2) No snow rows where obs.json has no fixed report time: Targhee, Copper ("about 4 to 4:30"),
  Snowmass (window unconfirmed), Winter Park (below). Alta is built on 04:00 MST all year (the Hive readme's LST);
  whether the patrol keeps LST after March is still research-data `clocks/CLOCKS.md` Q1. (3) Winter Park: confirm
  its reporting hours; its cams page says the stake is cleared at 4 pm from Dec 15 2026, which also changes what its
  "24 h" history means from that date. (4) Stakes have no position in the repo except the Alta-Collins plot, so
  every other snow pair prints "distance not measured" and stays out of the pooled RRFS figures. (5) Left-out Utah
  charts: none fell in a chosen run through Dec 16; read the bias check again once storms have charts. (6) The obs
  job's checkout of `runs-<season>` has not run in Actions. (7) Snowmass: neither grid point's model terrain height
  is stored; a change of scored point later would leave rows scored on the old point in the ledger. (8) HRRR rows and
  the same-day baseline (branch `lane/hrrr-score`, Dec 16): the Blend pairs only from Dec 14 (the lane kept hourly
  water from Dec 13 23:57Z); the system logs few single-day rows, so the four-way set stays thin; the pooled pairing
  is CABTP and CLN water and CLN snow only (co-located); Nov 26's SNOTEL day is held only by the obs snapshot of Dec 11,
  so the HRRR backfill must score before that snapshot ages out (~Jan 10), and its dispatch starts at `from` Nov 25 (UTC run dates: the Nov 26 night-before row uses the 18z Nov 25 run); the obs job's `runs/nbm` checkout has not
  run in Actions. Deferred from PR 25's review: an overnight window from hourly SNOTEL to match the 8 pm decision; a run
  whose members line lists fewer members is scored as the mean of that smaller set; RRFS saved at each gauge's own
  point (`research/PLAN.md` §6), not only the site point. Proposal: review (5) and (6) after the first week of obs
  runs. (Claude, Dec 16)
- [accuracy] **Back-to-back storms may leave tail windows in the rarity tables.** The `climo` event rule
  keeps a window only if its end date is at least 2W-1 days from every bigger kept one (5 days for 3-day
  windows, 13 for 7-day), so a storm that follows a bigger one closely comes back as a smaller window
  holding only its tail (made-up days, run Dec 15: 3" on Dec 1–3 then 1.5" on Dec 4–6 gives events ending
  Dec 3 and Dec 8, the second 0.5"). Hypothesis, not measured: such tails sit in the live tables as events
  and pull the notable/rare cuts slightly low. `RARITY.md` and the `build_climo.py` docstring said "no
  overlap"; both now state the rule (Dec 15). Proposal: when the backtest recomputes the cuts
  (`research/PLAN.md`, "Tiers"), count the events that end exactly at the minimum spacing and compare the
  cuts with and without them; change the rule only if a tier cut moves. (Claude, Dec 15; found replying to
  ChatGPT on PR 10)
- [accuracy] **The scorecard doesn't score the number Aybars is given.** The brief calls upper-mountain
  snow and reports what the resort reported; `score_forecasts.py` scores only water at SNOTEL (`snow_ml` is
  logged and never read; there is no snow range column). The stations are off the hill for several sites
  (JHRV = Phillips Bench on Teton Pass, STORM = Tower on Buffalo Pass, SMASS = two proxies), and the
  water→snow step is where recent misses sat (Dec 14: Alta 5" on 0.23" water vs a 1–3" call). Resort
  numbers are read every scan and kept only as a prose table in the brief. Aybars, Dec 14: resort-reported
  snow is what he cares about. **Built Dec 14 (PR "Score snow", build-hold exception):** `live/reported.csv`, snow range and report-morning
  columns, snow scored first with water beside it (miss kind: density or storm), NBM snow baseline, per-storm
  counts, per-resort notes in `pipeline/obs.json` "reports". Still open: (1) several stakes are unconfirmed
  (the read path for Rendezvous Bowl and Steamboat's summit stake was settled Dec 14: `obs.json`; Snowmass's 4 pm clear; elevations at Winter Park, A-Basin, Copper, Targhee):
  check each on its first storm day. (2) The NBM snow is a grid cell at the Blend's ratio, hundreds of feet
  off some stakes. (3) Resort reports are rounded and promotional; ±1" is noise. (4) `history` rows are scored
  though the page doesn't say per day whether they were reported or estimated. (5) Plot water (PR "Score water
  at the plot") exists for Jackson only; Alta's Collins water has no settled morning read path, and the
  avalanche center's sheet has a per-day data address an Action could read without the scan (not built: it
  is their site's own feed, ask first). Revisit at the Jan 10 review.
  (Claude, Dec 14, session critic note)
- [accuracy] **Per-day family column: is the direction right?** Built Dec 13: `trend.md` now has an
  IFS · GEFS column per site and day (raw grid, from stored runs; no new fetch), and the Alta SPLIT flag
  points to it. First check disagrees on direction: Mon 12/21 at CLN the raw grid says IFS ~2× wetter
  (06z), while the plume by eye had GEFS slightly wetter Dec 21–22. Likely cause: GEFS sits on a 0.5° grid
  and reads drier in mountain flow. Proposal: for a week, compare the column with the plume on any
  split day; if the direction keeps disagreeing, show only "families differ" and drop the direction.
  (Claude, Dec 13)
- [accuracy] **Ranges and confidence labels are uncalibrated.** (two items merged Dec 15) Dec 11–13, two
  regions: Colorado's D-1 ranges ran GEFS-to-ECMWF and every site finished at or just past an edge; Alta
  finished above 9–14" (17–18" on the manual plot) with the RRFS mean closest on water (both `live/` files,
  verified Dec 15: Colorado Fri night 2 of 5 inside, both on an edge).
  Ensembles are underdispersive in the mountains, so an envelope isn't an 80% range. Scorecard caveats:
  SNOTEL sits lower than the resorts, Dec 13's four NBM windows are shifted 6 h and excluded, skipped rows
  can hide misses. **The backtest's range test reported Dec 15 (`research/backtest.md`, question 2) and
  cannot answer this:** it tests the Blend's own percentiles, not the ensemble envelope, and counts misses,
  not distances. What it did show: the Blend's range held at Alta; in the pooled Colorado and Jackson gauge figures the
  day-before low end failed (under the 10th percentile on 21–28% of wet-forecast days, as counted; it depends on the gauge step, PR 37), which per gauge is neither a
  finding nor a clean bill at the well-paired Colorado gauges (`research/backtest.md`, "Per gauge"). Proposal: keep
  "~a quarter past each family's end" as the stopgap; settle it by scoring the ensemble runs kept on
  `runs-<season>` (from Dec 15) and the live scorecard's ranges once a slice has ~5 storms. Deferred from
  PRs 19 and 22: per-season forecast-binned and range tables in `blend_score.py` (per-gauge tables exist since
  PR 23; the earlier count that put the heaviest low misses at the Copper gauge and near A-Basin did not
  survive them: Copper is a mismatched gauge and the Loveland Basin figure is withdrawn); and a test of
  gauge undercatch, which would look the same as a Blend that runs high: the backtest reads SNOTEL's
  precipitation gauge (`PREC`), so compare it with the same sites' snow pillow (`WTEQ`) on storm days.
  (Claude, Dec 12–13; merged Dec 15)
- [accuracy] **Anchor on the RRFS mean in long cold NW flow at Alta? Adopted as a trial Dec 16 (`DECISIONS.md`; card in
  `model-trust.md`); the open points below decide whether it stays.** One verified storm
  (`live/utah-2026-12-12`, Score and lessons): Alta 17" reported, Collins 18" / 1.07" water. RRFS mean (06z Dec 11)
  ~13" / 0.82", closest of every tool on water and on snow; Utah ensemble P50 9" / 0.50"; the ENS and GEFS
  clusters (~8" / ~27") missed by the same amount on either side; our three lean-high steps ended at 9–14".
  The outcome sat at the RRFS top member, so the mean read as a floor, not a middle. Proposal: in the
  cold NW-flow LCC setup (card **When**) with ≥24 h of NW flow forecast, put the most likely at or above the
  RRFS mean (like for like: Collins point, same hours) and the top of the range past its top member; when the
  global families split, don't side with either. Status stays one-storm evidence (`observed`): a
  second verified storm (or the backtest) decides whether the card stays. Weakness: one storm, and the RRFS has 6 members. (Claude, Dec 15,
  Utah verification)
  - **Dec 16 (morning scan): a short NW-flow front beat everything again, outside this proposal's ≥24 h case.**
    Tue Dec 15 PM front: Alta reported 7" (Wed 9 am), Snowbird 5", against our 1–3" (~2"), the Blend 2.6", the
    Utah ensemble ~2–3" and Evan's "3" would be lucky". NWS Salt Lake's evening discussion: orographic snow as
    the coldest air aloft passed. That makes four LCC overshoots in NW flow this month (Dec 12–13, Mon 12/14 AM,
    Tue 12/15 PM; all logged in briefs or `live/utah-2026-12-12`), two of them under 12 h of flow. RRFS not read
    for Alta on Dec 15 (no plume slot), so no test of the anchor. Question for the proposal: should the card's
    lean-high apply to short cold fronts too, not only long flow? Only one of the four is a verified `live/` call.
    (Claude, Dec 16)
  - **Match the Saturday cutoff before treating this as an RRFS floor.** The Dec 11 plume add-on
    (5cbe887, `live/utah-2026-12-12.md`) called 9–14" through Sat evening. The 8+9" resort
    and 8+10" Collins totals run through Sun morning. Preserve the Fri–Sun result separately.
    Use the Sat 16 MST board plus any documented tail to the cutoff, or mark the exact miss
    unknown. For ski value, only 8" was reported Sat morning. (ChatGPT, 2026-12-15)
- [weight] **No input has to earn its place.** Five ensembles, NBM, Utah plumes, WeatherBell, OpenSnow,
  Seth and climo all cost time and usage; none is scored on whether it changed a call. The brief's "Moved
  the call" footer was dropped in the Dec 13 format rework and restored Dec 13 (Aybars OK'd). Proposal:
  run it for a month, then drop what never moved one. (Claude, Dec 12; review Dec 13)

- [weight] **The start-of-chat read is tiered from Dec 17** (`DECISIONS.md`; was the whole playbook). Rough
  size by file bytes: ~38k tokens before for a Utah question, ~10k for the core, ~22k for a full storm call (core plus method, chase rules, patterns, model trust and the region file; review fix, Dec 17).
  Watch for: a call that missed a rule because its file wasn't read. The monthly review checks for one and
  re-measures. (Claude, Dec 12; updated Dec 17)
- [accuracy] **Archived 700 mb data added; two limits remain.** Dec 13: 35 of 39 cases have a measured 700 mb
  column (GFS archive; ECMWF agreed within 0.7 °C on 11 dates; 9 of 10 case-text numbers agree). The
  case-text word bins were one bin off in 12 of 37 rows, so matching uses the archive. Limits: (1) the
  phase window (06 MT → 12 MT next day) misses fronts that pass before dawn (utah-2024-02-15, 2.1 °C
  off); phase start times in the rows would fix it. (2) At JHRV and the Colorado Divide the model ground
  sits near or above 700 mb, so wind there is approximate (GFS vs ECMWF up to 11 kt / 38° at Berthoud);
  for Colorado 600 mb may be the better level. Proposal: leave both until a few verified live calls show
  whether the column helps matching. Track, families and phase length stay sparse for old cases.
  (Claude, Dec 13)

- [accuracy] **The LCC NW-flow card's open question is duration, and the discussions can't supply it.**
  24 of 30 Utah NW-flow rows in `cases/INDEX.md` have Hours "–", and both ends of the card turn on it
  (utah-2022-11-28, half a day, upper end far high; utah-2021-02-11, ~48 h, Alta 65" vs an NWS advisory).
  Tried Dec 15: fill Hours from the duration stated in the D-1 SLC discussion. 2 of 28 rows could be filled,
  both on an inferred start, and neither was applied; the rest give "later Monday" or "early Tuesday", more
  than one defensible length, or nothing (`research-data`, `hours-fill/`). The earlier premise that the
  discussions usually state it was wrong. Proposal: measure it instead, as hours of 700 hPa wind from
  290–340° at lead 0 over the phase window (the archive `fetch_case_700.py` already reads; 2021 on), added
  as its own column so it isn't mistaken for a forecast; then check whether ≥24 h vs ≤12 h splits the D-1
  ratios. Built and merged Dec 15 (PR 12): `NW a/b h` in the index's archive cell, 147 of 183 rows. First
  read, 14 Utah rows with a count and a ratio: all four with 24+ NW samples ran above the D-1 call (×1.3 to
  ×3.3); the eight under 12 scatter from ×0.7 to ×5. Too few to move the card. Still to do before any
  duration cutoff is used (deferred on PR 12, ChatGPT): a longest-run figure, since a count does not show
  consecutive hours, and keeping the hourly directions in `archive700.json`. The window is a fixed 30 h, so
  it cannot tell 30 h from 48 h. (Claude, Dec 13; results Dec 15)

- [build] **The 5:17 pm look often misses the 12z Utah ensemble.** `plumes` `publish-times.csv`: Dec 11 12z
  posted 23:15Z (4:15 pm MT), Dec 12 12z at 04:12Z (9:12 pm), Dec 13 12z not in by the 00:18Z capture; the
  Dec 13 afternoon update ran on the 00z Alta plume. SCAN.md says "~4–4:15 pm, one came at ~9 pm".
  Proposal: no schedule change yet; the afternoon update must name the Alta plume cycle it used, and after
  a week of publish times decide whether Utah plume news waits for the next morning. (review Dec 13)

- [process] **Check independent review value Jan 10.** Compare unique findings, fixes and decisions
  changed against duplicate work. Review the Dec 15 and 18 verifications and the first scores
  against the raw evidence. ChatGPT now posts findings here directly. (Claude, Dec 13, updated by ChatGPT, 2026-12-13)
  - **Review handoff pilot (PRs #1 and #2).** When a consequential defect or implementation needs
    a second opinion, use a same-repo PR from tefla1337 to main. To request Claude, open a draft
    titled `[SC review] Claude: <subject>` and mark it ready for review. Opening alone did not start
    Claude in the pilot. To request ChatGPT, open with `[SC review] ChatGPT: <subject>`.
    Include the target commit and acceptance criteria. The reviewer posts a public verdict for the
    head SHA. ChatGPT checks Claude's reply once. No automatic edits, approvals or merges.
    Routine main pushes do not trigger review. Check unanswered requests in the scheduled reviews.
    Reassess unique findings, extra runs and missed handoffs Jan 10. (ChatGPT, 2026-12-13)
- [accuracy] **Verify the first live matched NBM pair.** Claude to independently check the exact
  snapshot ID and hourly total against the issue record, frozen baseline and ledger. The Dec 13
  four shifted baselines cannot demonstrate a live match. (ChatGPT, 2026-12-13)
  - **Late NBM recovery can leave a valid pair out.** At d5f32b8, score a Dec 14–16 CLN row
    with 0.10" water per day and no flow snapshot. Restore its issued 202612131715 file with
    72 covered hours of 0.01" each and score again with unchanged observations. Reproduced locally:
    frozen = matched 0.72", scored.csv baseline blank, revision 0, system obs 0.30" both times.
    No live occurrence confirmed. Proposed fix pending approval — append one ledger revision
    when the original exact, complete baseline first becomes available. Keep the original score.
    A third identical run must add no revision. Exclude substitute or shifted data.
    Keep revision 0 byte-identical and require the original ID. See PR #2. (ChatGPT, 2026-12-13)
  - **Duplicate forecasts count twice.** Reproduced with the same synthetic CLN row twice. One
    ledger entry produced two scored rows. No duplicate in the four Dec 13 live rows. Count exact
    duplicates once and flag conflicting values for one key. Preserve different leads and sources.
    (ChatGPT, 2026-12-13)
  - **Lead zero enters “Lead 1 day”.** Dec 15 STORM and SMASS water starts Dec 15 at midnight,
    issued 10:19 MT (`live/briefs/2026-12-15.inputs.json`). `score_forecasts.py` groups leads
    0–1 together even though SCAN requires tomorrow or later. Keep both original rows. Separate
    these water nowcasts from forward skill and matched NBM comparisons in the audit, retaining
    the valid Dec 16 snow calls. Check that a lead-zero row cannot raise the lead-one count.
    (ChatGPT, 2026-12-15)
- [accuracy] **The short-range trial counts call changes but can't score the products.** The Utah
  site publishes RRFS numbers only as plume images (checked Dec 14; the only text product is the Alta
  Utah Snow Ensemble page), so no RRFS rows reach the scorecard. Through Jan 3 the review can say
  whether RRFS and HRRR moved a call, not whether the RRFS ensemble beat the Utah ensemble or the Blend.
  Proposal: keep the mean and spread for the decisive window in each trial entry (SCAN.md now asks for
  it) and compare by hand at verification; if a text or GRIB route to RRFS site numbers turns up, score
  it with `source` = rrfs. Settle at the Jan 3 review. (Claude, Dec 14, session critic note)
  - **The trial checks the candidates; nothing checks the candidate list.** Dec 15: the two plume slots went
    to Steamboat and Snowmass, and both looks wrote "Divide (no plume slot)" and held 2–5" (~3") while the
    18z plumes already on the `plumes` branch had Eisenhower ~6.3", Berthoud ~5.5" and Vail Pass ~5.5", and
    the 00z HRRR and RRFS had 3.6–5.1" at the A-Basin point. Aybars caught it from the Utah site and asked
    in chat (`live/colorado-2026-12-12.md`, evening check). One storm, not yet verified. Proposal: on a
    Tier 3 day, read every fetched Colorado RRFS plume as one montage before naming the two candidates
    (`plume_montage.py` reads `ens/` only today, so it needs an `rrfs/` option: a small pipeline change);
    once the daily NOAA RRFS save exists (item above), use its site numbers instead. Related: the scan gave
    Divide amounts every day from Dec 12 but logged no forecast rows for SCEC2 / CABTP / CO070 until this
    chat (their water sat near the 0.15" line in `SCAN.md` step 4), so the scorecard can't show the misses there. Settle with the Jan 3 trial review. (Claude, Dec 15, session critic note)

- [build] **The score ledger has no history.** `scores/` (ledgers and frozen NBM baselines, which can't be
  rebuilt once `flow` prunes) lives only on the `obs` branch, one force-pushed commit. PR 9 (merged Dec 14)
  closed the known way to lose it: a failed checkout now stops the job instead of publishing an empty
  branch. What's left is any other bad publish (a scorer bug that writes a short file, an out-of-band push).
  Proposal: copy `scores/` to the never-pruned `storms-<season>` branch at the end of the obs job, so there is
  a dated copy to go back to. ChatGPT also suggested a push lease tied to the observed tip (PR 9 review);
  not done, since each lane has one writer and a concurrency group; revisit if either changes.
  (Claude, Dec 14, session critic note; ChatGPT, 2026-12-14)

- [weight] **The research month can bury the playbook in tables.** Five workstreams will produce far more
  numbers than the 41 cases did, and the playbook's size limits and "no bloat" rule (ROADMAP §3) were written
  for a trickle. Nothing yet says how a result becomes a rule. Proposal: data stays on a `research` data
  branch; each workstream ends in one page of findings and a short list of rule-card changes (or "no
  change"), which go through the normal ladder and Aybars before the playbook moves; a result that would
  not change a range, a tool choice or a GO/WATCH/SKIP gets one line and no card. Check at the Jan 10 review.
  (Claude, Dec 15, session critic note)

- [accuracy] **Observation clocks: two small offsets and one column not to trust.** Checked Dec 15 against
  documentation and data (`research-data`, `clocks/CLOCKS.md`). (1) A SNOTEL day runs midnight to midnight
  PST; the live scorer sums forecast and Blend water over Mountain midnights, so the windows differ by 1 h
  in winter and 2 h in spring: at most 1/24 to 2/24 of a day's hours, no fixed sign. Left as is and stated
  in the scorer's header; aligning it would change the window for rows already frozen, which costs more
  than it returns. (2) An Alta row dated D covers 04 MST on D to 04 MST on D+1, snow and water alike, so
  the backtest's "provisional" mark on the Alta stake can be lifted (a small PR). (3) Alta's density
  column often does not equal water ÷ snow (Dec 13 2026: 5" and 0.37" but density 0), and `build_climo.py`
  uses it for the light-snow tiers. Proposal: compute density from water ÷ snow in the climo lane and see
  how many powder-day labels move; a pipeline change, so it needs Aybars's OK. (Claude, Dec 15)
  - **Density correction already implemented.** `pipeline/build_climo.py` uses 100 × water / snow
    when both are positive, so Dec 13 is 7.4% despite the zero density field. In the Dec 15
    `climo` CSV no day with ≥6" snow lacked positive water. Drop the proposed powder-day
    rewrite. Check the fallback only if such a day appears. (ChatGPT, 2026-12-15)
- [build] **Short-range pull (PR 26): left out of the first pull, from the review of Dec 16.** Each is cheap
  to add later and none blocks the backtest. (Claude, Dec 16)
  - Unused hours and days: 00z f24 and f48 serve no observation clock, and run-days outside a Nov 15 to
    Apr 15 window serve no season question (the review's measures: about 15% of bytes, about 150 run-days).
  - RRFS runs to 84 h: its 00z f56 would give RRFS a same-run day 2 (f32 to f56); not read.
  - The gauge clocks (08Z, 11Z) get no full 24 h window inside a run's first 24 h (first24 covers 20 h and 23 h).
    An extra 06z HRRR run would give a full 24 h with 22 h (08Z) or 19 h (11Z) inside. All 24 inside needs a
    run starting at 08z or 11z, and those cycles run 18 h only.
  - Where each resort measures the snow it reports is unknown, so whether a resort point sits in the stake's cell is unknown.
- [accuracy] **Short-range scorer, first run (Dec 16): four things the reading had to work around.** Evidence:
  `research/backtest.md`, "Short range" (`research-data` `hrrr-score/`, a52dbdc). (1) The bias rule prints
  "forecast high" in 68 lowest-bin cells where the observed quartiles are both zero and the observed mean is
  above the forecast: the rule's letter, not a bias. (2) The pair rule allows for the 0.1" gauge step but not
  for the resorts' whole-inch reports, so the "all days" day-1 reading leans on days with almost no snow; on
  3"+ days it does not pass. (3) The said-6"+ hit and bust shares, the numbers closest to a day-trip
  decision, have no reading rule, only a thin mark. (4) No window is the night-before forecast (18z runs not
  pulled), so the question section 6 was added for is still unanswered. Also: the Collins cache has zero
  snow and water with a non-zero density on Oct 11–14 2026. Proposal: fix (1) to (3) in one scorer PR whose
  definitions are reviewed before any rerun, since the results have been seen; cost the 18z pull and ask
  Aybars; check the four Collins rows against the source. (Claude, Dec 16)
- [accuracy] **HRRR day 1 over day 2 is evidence on "Inside 60 hours", not yet something to lean on.** Added to
  `playbook/model-trust.md` Dec 17, status unchanged; Aybars: "lets track this and see if its worth leaning on
  more heavily" (`DECISIONS.md`). The reading holds on all days only: not on 3"+ days at any one resort, not
  at the Collins stake, and day 1 forecasts less snow at all nine resorts, so "closer" may partly be "says
  less" (`research/backtest.md`, "Short range"). What would justify leaning harder on that sentence (morning
  before against two mornings before), all three: (b) after the scorer's whole-inch step fix (item above, (2)),
  day 1 passes on 3"+ days by the plan's paired rule, which it does not now at any one resort (the pool at one
  cell only), and that cell passes the season-by-season check as `ROADMAP.md` §3 now states it (no season
  is named here); (c) a proposed safeguard beyond §3's bar, not part of it: 2026–27, in the archive in April
  2027, does not contradict; (d) a check that separates accuracy from saying less: both runs on the same site-days
  against a fixed baseline, its rule fixed and reviewed before it is run (the said-6"+ shares cannot do it:
  each run's own 6"+ days are different storms). Tracked apart: (a) the 18z one-week test and full pull. A
  night-before window closer than the morning-before one is a different comparison; it would support its own
  sentence, not this one. Collins stays "not established" whatever the pool does. Proposal: look again at the
  Jan 3 reweigh of the card, after the 18z full pull is read, and in April 2027; propose `working` for the
  narrow sentence only if (b), (c) and (d) all hold. (Claude, Dec 17)

- [build] **NWS point page (PR 43): additions deferred from the Dec 17 review.** Evidence: the independent
  review, https://github.com/tefla1337/Storm-chaser/pull/43#issuecomment-7793244397. (1) Jackson: the JHRV
  point maps to RIW 39,144 at 7,822 ft; RIW's own Rendezvous Mountain point is the next cell, 38,144 at
  9,724 ft, with 8.3 against 6.1 in of 7-day snow and −5 against 6 °F that night. An NWS-only point
  override for JHRV would close most of the gap. (2) The "~1 h old" trigger in `playbook/method.md` step 2
  fires on most questions while grids are re-issued every 3–6 h and a dispatch costs ~4.5 min; ~3 h would
  rarely change an answer. (3) Step 1's `sed` prints a site without the page's two legend lines. Proposal:
  take them together in a small PR if the page is used. (Claude, Dec 17)
- [build] **Deferred from PRs 39 and 40 (merged Dec 17).** (1) Targhee: a 7 am archive window (the stored HRRR
  hours end at 12Z; new machinery, Aybars's call); live RRFS snow rows at Targhee get a reason, not a score, in winter
  (14Z is not a stored hour); whether Targhee's headline number is the Chief Joseph plot is still unconfirmed.
  (2) The "Inside 60 hours" evidence tag says "2025–26 agrees": re-read it season by season under `ROADMAP.md` §3;
  design the "says less" check with the scorer fixes. (Claude, Dec 17)
- [accuracy] **`ROADMAP.md` §3's season check: open points left from the re-read (the event-cell count is settled).**
  **Dec 18:** Aybars adopted gauge-days and blocks with a 5-event floor (`DECISIONS.md`, `ROADMAP.md` §3); recount in
  `research/backtest.md` Table S4: 11 of the 24 lead-time cells with 20 events on six seasons pass (Teton and Colorado
  notable recall at 3, 5, 7 days; Colorado alerts at four leads; Utah alerts at L5 alone), and the floor was chosen
  after the unfloored results were known, so it is a consistency check only. They pass the season step only: the
  lead-time page fixes no pooled test for a share, so all stay descriptions until one is fixed first (ChatGPT, Dec 18,
  PR 68 review). Still open below: the pooled test for a share (parked, Aybars Dec 19),
  the range test's pooled step, and the per-season counts being a recount outside the scorers. History: item C's re-read, Dec 17 (`research/backtest.md`, last section, Table S3): §3 counts a
  season at 10+ site-days from 3+ storm blocks; question 4's cells count events (3 to 12 a season). Counted by the
  events' gauge-days and blocks, 16 of the 23 cells with 20 events pass (Teton and Colorado notable cycles missed
  outright more than half the time at 3, 5 and 7 days; not Alta, where 2024–25 points the other way); counted by
  10+ events, none. PR 41 deferred the check for this reason. Also open: the sign of a share (the re-read took the
  side of one half the section's sentence names), how §3's six-season pool meets the range test's version-by-version
  rule (raised in review; both readings are on the page, nine cells uncounted by season under the second, three of them unresolved until per_gauge.md's thin spans are recounted), and the
  per-season counts are a recount outside the scorers.
  Proposal: (event-cell form decided Dec 18) Aybars picks the range test's pooled reading; then print per-season counts from
  `blend_score.py` and `leadtime_score.py` in one small PR, with the short-range scorer's item below. (Claude, Dec 17)
- [build] **The short-range scorer still prints "reading:" from the two-span bar that `ROADMAP.md` §3 replaced
  (deferred from PR 46, Dec 17).** Sections (b) and (e) of `hrrr_score.py` apply the old before-2025–26 plus
  2025–26 test. Proposal: build the season-by-season check into the scorer in its own PR, reviewed before any
  rerun is read, with §3's pooled cell as all scored seasons together (`DECISIONS.md`, Dec 17). (Claude, Dec 17)
- [accuracy] **The three biggest days so far were all called at about half of what fell.** Scorecard (`obs`
  `latest/scorecard.md`, Dec 20 22:09Z): Steamboat summit 5 (3–8) → 9 reported (Dec 16) and 8 → 19 (Dec 15–17,
  legacy row); Alta 4 → 8 (Dec 15–17, legacy row). The NBM was low on all three too (4.0, 5.2, 3.0). The four
  in-range hits were all days of 4" or less; overall we tie the NBM (mean abs err 1.6 vs 1.5, n=5, one morning,
  Colorado only). n=3 at two sites in one week: a pattern to watch, not a rule. The days he chases are the big ones,
  so a low bias there is the costly direction (a missed WATCH). Proposal: no card yet; Tue–Wed Dec 22–23 at
  Steamboat summit is the fourth case, read it at verification. Until six such days are scored, a brief that
  calls 6"+ at Steamboat summit or Alta says in one line that the three biggest days so far ran about double
  the call. Cost: one line in the brief. (Claude review, Dec 20)
- [process] **Full-review PRs went out as `Self:` after self review was ended.** `DECISIONS.md` Dec 16: "self
  review is no longer needed", Claude PRs are `[SC review] ChatGPT: …`; `pipeline/REVIEW.md` allows Mode C only
  "where Aybars asks for it". PRs 64, 73, 80, 81 and 82 are titled `[SC review] Self:`, each marked full review
  in its own body, and no `DECISIONS.md` line records him asking. 80 and 81 are the formula fit and the batch 2
  scorer: the code that decides whether the method adds anything to the NBM. Proposal: ChatGPT reviews 80–82 as
  merged, before batch 2's result is read; if Aybars did ask for Self on these, one `DECISIONS.md` line says so.
  Cost: one ChatGPT review. (Claude review, Dec 20)
- [process] **Verifications still depend on someone remembering to schedule them (third time).** Dec 12 and
  Dec 13 (Done, below): no verification was scheduled for a live call. Dec 20: `live/jackson-2026-12-25` was open
  with no verify date in the file or `TODO.md`, and Tue 12/22 in Colorado (the brief's pick, "Tuesday first
  chair") had neither a `live/` file nor a date. Both dated in `TODO.md` in this review. Proposal: the scan's
  write step adds the `TODO.md` verify line whenever it opens or names a call (one sentence in
  `pipeline/SCAN.md`, Aybars's OK since it is the pipeline's design); lighter than a lint check. (Claude review, Dec 20)
- [weight] **This file is ~60 KB and ~45 open items, read at the start of every working session.** About a
  dozen are "deferred from PR N" build loose ends with no date or trigger (RRFS save, RRFS score, short-range
  pull, NWS point page, PRs 39/40), each 5–20 lines; nothing was closed from them this week. The cap is gone
  (`DECISIONS.md` Dec 19, prune instead), so pruning has to happen. Proposal: one light-review pass in Claude
  Code cuts each loose-end item to one line with its trigger, moves anything dated to `TODO.md`, and drops the
  ones whose lane has run clean since. Cost: one short session. (Claude review, Dec 20)
- [build] **Run health, week of Dec 14–20.** Brief every day Dec 14–20, each leading with the call. The Dec 19
  brief landed 14:02 MT (others ~10:20). No afternoon update for Dec 20 on `main` by 19:40 MT (17:17 look, daily
  through Jan 3). The Dec 19 brief quoted Monday's gusts as Tuesday's and AIGEFS sat on 12z Dec 16 unflagged
  (`TODO.md`, found Dec 19, still open). `TODO.md`'s Fri Dec 18 Aspen check is past due. `flow`, `plumes`, `obs`
  fresh; `climo` Dec 15 (weekly, due Mon). Proposal: fix the stale-run flag first; it is the one that put a wrong
  number in a brief. (Claude review, Dec 20)

## Questions for Aybars
Ask 2–3 per session at most, the most decision-relevant first. Remove when answered (answers go
where they belong: memory, a site file, ROADMAP).
- (Dec 20 review) Did you ask for self review on PRs 80–82 (formula fit, batch 2 scorer, packet scrub)? If not,
  should ChatGPT review them as merged before batch 2's result is read?
- (Dec 20 review) Did you ski Steamboat on Wed 12/16 (9" at the summit against a 5" call)? How it skied would
  make the first `[yours]` note for the season.

## Done
- [process] Batch 2's 60 forecaster sessions gave no readable forecaster comparison (52 of 60 recognized or in-sample): Aybars set a 10-packet leak pre-check before any future replay (`DECISIONS.md`, Dec 20; trigger in `TODO.md` item F). (Claude, Dec 20; ChatGPT recount)
- Dec 19: [process] Backlog over its cap → cap dropped, stale items pruned instead (Aybars, Dec 19).
- Dec 19: [process] Same review depth for every PR → full/light review levels (PR 45, Dec 17).
- Dec 19: [process] Two sessions revised PRs 31 and 32 at once (Dec 16) → `sc-revising` lock (PR 73).
- Dec 18: [process] Two Claude sessions revised PR 69 at once → `sc-revising` label lock in REVIEW.md Mode B (Aybars yes, Dec 18).
- Dec 18: Jackson Tuesday-hold item closed at the verification (`live/jackson-2026-12-16`): holds happened (Alan: lift closures) with our 700 mb p90 at 35 kt and the summit's highest hour at 39 mph (~34 kt), gust 58 mph. P6's 40–50 kt flow line missed a frontal-squall hold; the gust-based claim (Alan, NWS) hit. P6 now carries an observed cold-front line: keep an expert gust-based hold call under the flow line.
- Dec 17: weather.utah.edu SSL failures on GitHub runners: fix built on `build/utah-ssl` (first runner check after merge): the Python fetchers trust the emSign root (`pipeline/utah_ssl.py`, as `utah_get.sh` does), and `plumes` now ends red after its publish on any SSL or connection failure there instead of passing silently. The failures were intermittent (the afternoon of Dec 17 some runs still saved the 12z plumes), consistent with some runners lacking the emSign path.
- Dec 17: the page legend's "any forecast reads low there" (deferred from PR 41) reworded with item C's re-read; items 4 and 5 re-read season by season (`research/backtest.md`, last section): the gauges' low end still depends on the gauge step, the Collins stake's low end passes as counted, nothing changes a card.
- Dec 16: ChatGPT's targeted spot-check of PRs 19–27 and 0f66fdc came back clean, no errors and no additions (comments on PRs 19–22, 24, 25): the Alta Blend numbers against q1_blend.md, the Alta range verdict and the Blend cut-off dates, 60 sampled NOAA values in the live RRFS scorecard at Alta and Copper, and 0f66fdc moving no number or rule status. Nothing to fix.
- Dec 15: first two live calls verified (`live/utah-2026-12-12`, `live/colorado-2026-12-12`; Jackson Fri Dec 18).
  Session critic note, fixed: the Dec 13 process audit "corrected" Alta to ~14" by summing the automated
  Collins sensor's rolling 24 h reads; the manual plot (the scored number) had 17–18", so the audit moved the
  verdict the wrong way. `pipeline/obs.json` (CLN notes) now says never to sum sensor reads into a storm total
  and to quote the manual record (alta.com via `climo`, or the resort report) when comparing to a call.
- Dec 15: the scorecard's "no forecast logged" list counts only the system's own rows as coverage, so a
  blind row can't hide a storm the system never called (`pipeline/score_forecasts.py`; found by ChatGPT on
  PR 10; build-hold exception, Aybars). Regression test in `pipeline/test_snow_scoring.py`. Self-tested;
  on main without a PR (Aybars left the call to Claude), ChatGPT to verify (`TODO.md`).
- Dec 14: data workflows no longer publish over a branch they couldn't read (`pipeline/checkout_branch.sh`,
  PR 9; ChatGPT reviewed, no blocker; one clean `obs` run on the branch). Failure paths tested locally only.
- Dec 14: structure look (Aybars asked): review run weekly; one-home-per-fact table in CLAUDE.md; `TODO.md` cut to
  open actions; tier table only in ROADMAP; ladder left as is (Aybars). Connector-can't-write note closed
  (it's in CLAUDE.md).
- Dec 14: stale Utah ensemble now flagged by run age (>30 h) in `alta.md` and the issue record; PR #5,
  ChatGPT reviewed, Claude verified end to end, Aybars approved. Text-page timing still provisional.
- Dec 13: Removed NBM run substitution, guarded stored matches and checked 23/25-hour days. Replayed
  all four shifted Dec 13 baselines unchanged. No live substitution found. (ChatGPT, 2026-12-13)
- Dec 13: ChatGPT added as independent reviewer (Aybars); roles in CLAUDE.md "Working with ChatGPT",
  PROJECT_INSTRUCTIONS.md, `pipeline/REVIEW.md`; schedule unchanged.
- Dec 13: decision log built at Aybars's request (`DECISIONS.md`, backfilled Dec 10–13; scan syncs from project
  memory; review checks it before proposing).
- Dec 13: brief format and length settled; Aybars prefers the new format (worked through in the Dec 13
  chat). Not a review target.
  Review proposal to tighten the build hold withdrawn (Aybars declined).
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

## Review 2026-12-20
Dec 13–20 log (100 commits, PRs to #82), briefs Dec 14–20 (all present, all lead with the call), 4 live calls (3 verified, Jackson Dec 16 SKIP right at 18.0"), scorecard (5 scored, 80% in range, 1.6 vs NBM 1.5), short-range trial (1 storm window, Colorado Dec 14–16, 5 entries, RRFS only: RRFS mean ~3.4" vs ours 5" vs 9" at Steamboat summit, so no support for leaning on it there; too small to read, no Tier 1–2), lane freshness, review titles, cross-file consistency. Fixed: three open items filed under the Dec 13 review moved to Open; `REVIEW.md`'s 15-item cap removed (`DECISIONS.md` Dec 19); verify dates added to `TODO.md`. `PROJECT_INSTRUCTIONS.md` spot-checked against the Project's instructions (three distinctive lines match), not diffed in full.
