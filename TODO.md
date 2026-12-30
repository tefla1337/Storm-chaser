# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first)
- [ ] **First snowy morning with the early check's COtrip reading** (`SCAN-EARLY.md` step 4): could the cameras be read in time, and did Aybars's word on the drive agree? (Two test nights could read eight of the spots in the dark: `pipeline/road_now.py`'s header.)
      Real rows of COtrip's Closures list have not been seen yet for I-70.
- [ ] **Apr 30 2027, or at 20 warned rows: score the Alta big day watch** (`bigday_flag.py score` on a `runs-2026-27` checkout).
- [ ] **Correct the big-day under-call** (Aybars, Dec 21: a priority, "let's not bury that one too far"; placed first
      here by Claude on that basis; `IMPROVE.md`, "[accuracy] The three biggest days so far were all called at about half
      of what fell"). Design written: `research/PLAN.md` §9 (condition on the forecast, not on what fell; a counts-only
      shape check, then a diagnosis with outcomes named in advance; a correction only if a site-specific under-call
      shows). Run, read and merged (`IMPROVE.md` has the outcome). What remains: the Alta and Steamboat summit days are still
      unexplained (`IMPROVE.md`). Steamboat's causes, reading sheet and two tests: `research/PLAN.md` §19. The Dec 22 and 23 columns
      are filled and read (Dec 24: the models were low at mid-mountain too, water or ratio can't be told; it closes nothing). Test 1 ran Dec 24:
      northwest flow is not shown to make NBM miss low at mid-mountain (`research/backtest.md`, "Does northwest flow make NBM miss low at Steamboat?"). Test 2, the summit itself, was dropped Dec 26, so no job is open here for Steamboat.
- [ ] **Read the Utah RRFS test** (`research/PLAN.md` §11, page `latest/utah-rrfs.md` on `obs`): the first 10th of a month with
      30+ storms (likely Mar 10 or Apr 10), and Apr 30. Counts only before then.
      **After look 2 is settled (from Apr 30, by May 14 2027):** switch `.github/workflows/shortrange_save.yml` off. The
      scripts stop by themselves after Jun 30, but its job then fails at the clone until next season's branch exists.
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.

## From the look at other apps (Aybars's yes, Dec 28 2026)
- [ ] **Overnight surprise alarm:** Aybars picked "Let it wake me now" (Dec 28), over the silent trial Claude recommended. Built in `pipeline/surprise_check.py`; on from the check of Dec 29 (off switch: `pipeline/SCAN-NOTES.md`, "Early check"). **Look back** after 10 rows in `live/surprises.csv` or on Mar 10 2027, whichever is first: rings against the reports, stakes that couldn't be read, and surprises it never looked at. Two rings for nothing before that: tell him then, and offer the silent version. **Next source to try:** OpenSnow's Live Snow (hourly, from stations and stake cams; [their note](https://opensnow.com/news/post/new-live-snow-experimental)), where a stake can't be read. Their own alerts (seen signed in, Dec 28) fire on a resort's report or a forecast, never on snow falling now.
- [ ] **How a day skis, 9 am to 1 pm:** tested Dec 28 (`research/backtest.md`, "hour-by-hour shape"): the wind's change through the morning may be said as a lean, the light's passes by a hair and Claude would leave it out, nothing by the hour. Gusts from 9 to 1 in the day's word: tested too, passes its rules but the words order past days no better, so Claude advises leaving it (same file, last section). Left to do: one line on whether the wind on top leans up or down through the morning, as a mockup for Aybars.

## Dated
- [ ] **First two mornings after a day with snow at Winter Park before 4 pm: does its morning number still count daytime snow?** The stake is cleared at 4 pm since Dec 15 2026. Set the report (`live/reported.csv`) beside the 24 and 12 h stake readings to 5 am in OpenSnow's Winter Park daily post, on a morning where the two differ by 2" or more; put it in `research/backtest.md`, "Which 24 hours", and tell Aybars. If the report follows the 12, take Winter Park out of `INFERRED` in `pipeline/side_by_side.py`, before its misses print on Feb 10. No such morning by then: tell Aybars it is still open; the rows stay marked as guessed.
- [ ] **Wed Feb 10, Wed Mar 10 and Sat May 1 2027: tell Aybars what `latest/side-by-side.md` on `obs` shows** (our call and the models on the same mornings), with rows and storms beside each miss and no winner named. The held lines (HRRR, RRFS, the three-model average) open May 1. Nothing changes because of it. Definitions: `pipeline/side_by_side.py`'s header.
- [ ] **Mar 10 2027, with the calls' second look: snow by height at Snowmass** (a stand-in for Highlands, whose record is one height). Count the storms with new snow at both Timberline and mid-mountain in the saved hourly readings (`pipeline/aspen_stations.py`, since mid-December) before reading any amount; under about ten, leave it to spring. Rules: `research/PLAN.md` §65.
- [ ] **First day our own early European read runs (after this merges): look at it once.** On the `early` branch: were day 10 and day 15 saved by about 1:20 and 1:30 (am and pm), and how long did the job take? When did `trend.md` have it (worked out as 1:18 to 1:32 pm; the afternoon update stops waiting at 1:35)? Did it and the 15-day chart show it with its label, and Open-Meteo's copy replace it by about 4:30? Does the season branch's `snow15/` hold only Open-Meteo's run?
- [ ] **Sun Jan 3 2027, with the updates' review:** the cutoffs of `wait_runs.py --for` against when each run really landed (its header has Dec 17 to 26, most of it from before the watcher), and our early read against Open-Meteo's copy of the same runs at Alta and Jackson. Early read not used, or wrong: switch it off (`pipeline/README.md`, its row).
- [ ] **In spring, grade "cold and calm"** by the test's own rule (one flag a ski day: the run 4 days before, else 5; fresh days only) and by how the avalanche forecasters say the snow rode: the live check a *working* card needs. Jackson too: add this winter's fresh days to §47's 106 and read it once more by its rules (needs this winter's GEFS control runs added to the packed `gefs.csv.gz`, the Bowl's snow past Dec 14 2026, and the code's last winter, 2025, moved on). Before Dec 1 2027, check NOAA hasn't changed the GEFS version: the built-in usual error is this version's.
- [ ] **After Apr 30 2027, grade our numbers for the rest of a falling storm** (`playbook/model-trust.md`, that card): each `system` row logged mid-storm beside the newest NBM and beside the call less the reports, one vote a storm, and how often the range's top was passed at Alta and Jackson (17 to 18% in the test, 10% is right). Under 20 storms: say so and carry on.
- [ ] **After Apr 30 2027, grade the cold-and-calm tie-breaker** (`playbook/chase-rules.md`): add this winter to the replay (`research/PLAN.md` §48, same rules, same words), and list each time an update used the word "tie-breaker" (`live/updates/`) with how both storms then skied. One winter can hardly move the replay and it never tested a tie, so the numbers can't decide alone: the trial ends there unless Aybars renews it, with both results in front of him. Recommend ending it if the lead is under 0.25 good days a winter, or if the storm it leaned to skied worse more often than better.
- [ ] **Mon Mar 1 2027: did the one long-range lean hold?** Water at Berthoud Summit, Copper and Tower from Dec 15 to Feb 28 as a share of usual (El Niño leans dry: `research/backtest.md`, "What very long range signals say about our storms"). One winter can't prove it; say in "Long range" which way it went, and whether March is turning.
- [ ] **After any 6"+ windy storm Aybars skis at Jackson, Alta, Snowbird or Steamboat:** ask which of the two areas named in `make/RULE-13.md` (`storm-maps` branch) had more snow, and log the answer there.
- [ ] **When the 3D map in the new app (v2) is next worked on: "Where the sun is first" as an item on it.** Tabled by Aybars Dec 27. On days with little new snow, at A-Basin, Copper and Winter Park: runs yellow in the sun and blue in shade by the half hour, groomed or not groomed, never both at once; the six that get sun first numbered in their rating sign and listed; main lifts named. The draft showing every run at once was "absolutely incomprehensible on a phone". Quiet with 6"+ new or when HRRR has the morning all flat. It uses the light pictures below, so not before they are redone if that is after Jan 25. Draft, scripts and the tree check: project files, `sun-first/README.md`.
- [ ] **By Mon Jan 25: the light on the storm maps' snow.** It is Dec 24's sun all season. Redo the light pictures and the sun table for late January, and change the page's "sun of December 24" (`storm-maps` branch, `make/look/README.md`). The finer squares need it too: `lit2.py`, `farr.py`, then the light script at every snow depth (`make/look/depths/`, `light11.py` for Alta/Snowbird, `light12.py` for the rest). Decide then whether the "Dec 24" button gets a new date.
- [ ] **Mon Jan 25: what is left of the storm maps' wind.** Factors, cells and directions held or were mended on six past winters at all nine mountains (Dec 26, `research/PLAN.md` §53 and §55). One try at Jackson on storm hours since Nov 1: does 0.83 miss less than 0.91, and get as many storms' words right? If so, put it to Aybars; it was 8% better on past winters, under the 10% bar. On hours from Dec 24 to Jan 22 (`summit-wind` branch): does the University of Utah's Mt Baldy forecast help at Snowbird too (`research/utah_wind_product.py`), and does HRRR averaged with NBM still beat HRRR alone (`research/summit_test.py`, test 3; the script needs the new dates and the November factors kept: change and push that first)? How early or late HRRR turns the wind is answered for Colorado (`research/PLAN.md` §57); Utah and Jackson only if hourly readings are in hand.
- [ ] **Sat Jan 2 2027 (afternoon), before the Jan 3 review:** the winter check of the fall "ran wet" labels, RRFS and HRRR both (`research/PLAN.md` §18; `research/backtest.md`, "RRFS and HRRR water this fall").
      No winter value is set beside a gauge before then. Dec 12 to Jan 1, one run, from the repo root:
      ```
      git clone --depth 1 --branch runs-2026-27 https://github.com/tefla1337/Storm-chaser ../winter-save
      python3 research/fall_reading.py fetch  research/winter-gauges-2027.csv --first 2026-12-12 --last 2027-01-01
      python3 research/fall_reading.py counts ../winter-save research/winter-gauges-2027.csv --first 2026-12-12 --last 2027-01-01
      python3 research/fall_reading.py read   ../winter-save research/winter-gauges-2027.csv --first 2026-12-12 --last 2027-01-01 --reviewed
      ```
      Before `read`, `counts` should leave no day out: `fetch` never overwrites, so if Jan 1 is not posted yet, delete the gauge file and fetch again later.
      `read` refuses while a day is left out (late forecasts: `git -C ../winter-save pull`; `--left-out N` only for days lost for good). Tried Dec 27 on the real files, counts only: no day lost through Dec 26, and 3 runs of gauge-wet days, where §31 needs 5.
      Commit the gauge file, add the result to that section, and note the runs of gauge-wet days. Take each model's fall line to the Jan 3 review. What the winter label can change: `research/PLAN.md` §31.
- [ ] **Research month (to ~Jan 15), run from Claude Code** (`CLAUDE.md` "Where the work happens"): workstreams
      and gates in `research/PLAN.md`; the next jobs, in the order Aybars approved (each code or findings
      change is a PR, review level per `pipeline/REVIEW.md` "Which review a PR gets").
      **Gate check (`research/PLAN.md` "Research gate"), Dec 17:** items 1–8 pass (2 decides the Jan 3 short-range keep/narrow/drop; 3's
      `model-trust.md` wording, report times and the 18z pull set how HRRR is weighed the night before a day
      trip; 4 and 5 (range test, lead time) were re-read under the season-by-season check Dec 17 (item C: nothing changes a card); 6 feeds the Jan 10
      playbook review; 7 is Jackson truth data ("Waiting on Aybars", the avalanche-center email); 8 gates IFS at leads 4–6 and GEM at Jackson (`research/backtest.md`, "What looked wrong")). Parked: the
      short-range scorer's three rule fixes, until a rerun has a decision attached.
      **Added by the Dec 17 accuracy audit (`IMPROVE.md`, first item), before any new research item:**
      A. ~~`tests` workflow~~ done Dec 17: `.github/workflows/tests.yml` runs `pipeline/test_*.py` on PRs.
      B. Scorecard slices and the first reading: definitions in `pipeline/score_forecasts.py`'s header ("Slices",
         "First reading"). **Sun Jan 10 2027 (monthly playbook review):** read the slice counts only (rows,
         independent storms), no rate or error. **First reading:** at the first monthly review after the 6"+
         slice is marked "reading size" on the scorecard; if it is not by Apr 30 2027, on that date, as a
         description. Its questions and minimum count: the header; every answer is a description, no finding (PR 51 review).
         **No hit rate is read before Feb 10. Wed Feb 10 and Wed Mar 10 2027 are looks:** our miss, over or under, and how often the range held, told to
         Aybars with rows and storms beside each, and nothing changes because of them (the header, "Early looks").
         The backtest beside it (six seasons of the Blend, the model, not our calls) is in research-data
         `blend/score/results/beside.md` and read in `research/backtest.md`, "Backtest beside the live card": at the
         first reading, set its Q1–Q2 lines beside the live ones, populations kept apart (that section's proposal 2).
         Same reading: run `pipeline/band_score.py` on the live rows and set the band and odds lines beside the
         replay ones (`research/backtest.md`, "Likely band and odds, graded", proposal 2); decide any odds change there.
      C. Season-by-season re-read of the range test and lead time: done Dec 17 (`research/backtest.md`, "Season-by-season re-read"; branch `research/reread-season-check`, full
         review). Aybars set how §3 counts a season in a cell of events on Dec 18 (`DECISIONS.md`); recounted in Table S4
         of that section (branch `research/event-count-rule`, full review). The pooled test for share cells is parked (Aybars, Dec 19);
         the scorer prints per-season counts (`IMPROVE.md`).
      D. Next after B (moved up Dec 17, `ROADMAP.md` §6): a GO/WATCH/SKIP log with what Aybars did and a 1–5
         "worth it", scored against the same 6" bar, and a 1-in-10 spot-check of
         `live/reported.csv` against the resorts' pages.
         **Status (Dec 21):** design merged (PR 97), rows start with the next brief; grading code built (branch
         `build/decision-log-grading`, full review): the scorecard's "Decision log" section (definitions in
         `pipeline/score_forecasts.py`'s header, "Decision log", and `pipeline/SCAN.md` Write step 3).
      F. **Blind replay of the forecaster** (`research/PLAN.md` §7, Aybars Dec 17): batches 1 and 2 run, scored
         and read (`research/backtest.md`, "Replay" and "Replay (blind, batch 2)"); no shadow row (Aybars, Dec 20, `DECISIONS.md`).
         **Trigger, before any future replay batch:** run the leak form on 10 packets first and stop if more than a
         quarter are recognized or in-sample. Numbers-only packets, Dec 26: two of ten placed in the right winter,
         none with confidence (`research/backtest.md`, "Past winters played chase by chase"). **Open:** the coordinator's line on the leak sessions' start time (batch 2's
         proposal 7).
      2. ~~HRRR rows and the same-day baseline~~ merged Dec 16 (PR 32); backfill from Nov 25 ran Dec 16 (Actions
         run 49916854232, success).
      3. **Short-range scorer:** run and read (`research/backtest.md`, "Short range" and "Night-before").
         Report times: only Targhee states one (07:00, merged PR 39); the other four stay
         description only. Also open: the scorer rule fixes and the Collins Oct 11–14 2026 rows
         (`IMPROVE.md`, short-range first run). Retest the Colorado snowfall description when 2026–27 is in the
         archive (April 2027).
      6. Harvest, 4 cases a day, one at a time, after the day's morning update is on main (Dec 16: four filed;
         Nov 2020 Utah filed Dec 24; filed Dec 25 in the overnight loops (`DECISIONS.md`, Dec 24): utah-2024-03-23 and
         utah-2025-03-03 (the fill). Other past storms stay on hold until Aybars settles the roadmap order (Dec 24); first after that: Dec 27–29 2024 Utah (warm, wet); candidate list is on
         `research-data` `harvest/candidates.md`, rebuilt from `climo` if lost); 1 in 5 spot-checked.
         Extraction spec v2 on 30 fresh discussions (Sonnet and Haiku against a Fable reference).
- [ ] **After the next weekly `climo` build (on Dec 24 the branch ended at Dec 20):** fill in what fell at Collins for the Dec 22 and Dec 23 report mornings in `research/backtest.md`, "Four flow
      claims", "This season so far" (`climo` branch, rows dated Dec 21 and 22). An illustration: no result changes.
- [ ] **First GO day with the page (`#go`):** was it up when the message came, how long did `early_page.py` take, did the stake cuts show the marks, and which part went unused? `pipeline/SCAN-EARLY.md`, "The page". Then take the Dec 22 worked example out of `app/` (`go-dec22*`, `drive-dec22.json` and the code only it uses).
- [ ] **First GO day the early check runs** (Claude; on since Dec 23 2026, 3:40 am MT daily): was the message there by 3:55, and did it say anything he used? Steps: `pipeline/SCAN-NOTES.md`, "Early check".
- [ ] **When a stake has 10 readable mornings in `live/stakes.csv` read at the check (`writer` ending `/5am`), at least 3 of them with 3"+ reported (each stake on its own):** set `(low+high)/2` beside that morning's report in `live/reported.csv` (same marks as `research/stake_test.py`: 80% within 1", or 20% from 5" up, on all and on the snowy ones, 3"+ reported). Passes: drop "experimental" for that stake only. Fails: take its reading out.
- [ ] **The first overnight, morning and afternoon updates after the reading kit is merged** (`pipeline/read_kit.py`): from each transcript, was every file it named opened whole and in one message, was the short range left until the provisional call, and how many messages did it take? Then set the three aims in `pipeline/SCAN.md`, "Few messages", by those counts.
- [ ] **Mon Jan 4:** verify `live/utah-2026-12-31` (Dec 31 – Jan 3 mornings; fallback Tue Jan 5).
- [ ] **Mon Jan 4:** verify `live/jackson-2026-12-31` (Dec 31 – Jan 3 mornings; fallback Tue Jan 5).
- [ ] **Mon Jan 4 morning, with the Alta trip look back** (`live/lookbacks.csv`): grade the test call on New Year's at Alta (Wed Dec 30, about 7 am) beside our SKIP and the second opinion, by the rule set before the storm in `live/utah-2026-12-31.md`, "Played through as a test".
- [ ] **Mon Jan 4, with those two:** grade the "Storms like New Year's" page: Alta and Jackson over the Dec 31 to Jan 3 reports, Winter Park, Copper and Steamboat over Jan 1 to 4, each beside its ten past storms and all storms that size: where the total landed and, at Alta and Jackson only, how many good ski days. Alta: which side (six at 20.5" or more, four under 8"), and was New Year's Eve no good ski day, as in eight of the ten (one not rated)? The good days need this winter's control runs (`storm_ski.py pull`; `storm-ski/gefs.csv.gz` ends in April 2026). Colorado is graded in inches, from the resorts' own reports, Steamboat at mid-mountain (its past storms are measured there; our call is for the summit). Colorado's lists are outside what was tested: the model showed 3.1" to 3.5", under the test's 4". One storm; it proves nothing alone (`research/backtest.md`, "Do past storms that looked like this one").
- [ ] **Fri Apr 30 2027:** every list on `runs-2026-27` `runs/similar/` that counted, one a storm: its word (worse, ordinary, better) beside the good ski days that came (`research/past_storms.py`, `came`). Were "better" storms better than "worse" ones? It is told in the updates (`pipeline/SCAN.md`, "Past storms like it"), so if they weren't, tell Aybars and propose taking it out.
- [ ] **Fri Apr 30 2027, with it:** the setup guesses in `live/setup_reads.csv` by `research/PLAN.md` §80 (fewer than 20 leans: the list only); in `live/lookbacks.csv`, how often a storm went the way we leaned, beside the chance we gave it in its first row and in its last; and which of the two models had the cold right when they were 4 C or more apart.
- [ ] **Fri Apr 30 2027, with it:** the second opinions, the `trip` rows of `live/lookbacks.csv`: each answer and chance beside the good ski days that came, and the same miss twice or more. A handful at most, so a list and not a score; ask Aybars whether it changed a decision, and propose keeping it, changing it or dropping it (`pipeline/SECOND-OPINION.md`).
- [ ] **First monthly review (~the 10th) with 20 storms that have a winner on the scorecard's "three-model average against NBM alone", or Fri Apr 30 2027 if that comes first:** read it once (bar fixed Dec 24 2026, `pipeline/score_forecasts.py` header, "Three-model start"). The average closer in more storms than NBM: it stays the start.
      Otherwise, a tie included: back to NBM, the card and `SCAN.md`'s step come out, and the method version is bumped. Before then nobody acts on the tally. If `research/PLAN.md` §11 gives its own outcome first, that proposal goes to Aybars beside it.
- [ ] **Mon Mar 15 2027 (first weekday of daylight time):** check the Aspen pages' clock in `obs` `aspen/log.csv`: "Last
      refreshed" was `last_modified` (UTC) minus 7 h in every fetch through Dec 21; minus 6 h means the page moved to MDT. Record it in
      `pipeline/aspen_stations.py`'s header ("Station facts") before any row after Mar 14 is scored (`IMPROVE.md`, Aspen item).
- [ ] **Sun Jan 3 2027:** Short-range trial ends: review it by `research/PLAN.md` §31 (what is read, what each answer needs, the questions for Aybars; `pipeline/REVIEW.md` for the counts), look again at `model-trust.md` "Inside 60 hours", and ask him to renew, narrow or drop.
      Too thin: count again at each monthly review, Apr 30 at the latest (§31).
      Then cut the trial section of `SCAN.md` down to what survives. Two offers from the past winters are still open for him: a scored shadow line on storm nights, and one for the HRRR and NBM average at Alta and Steamboat only (`research/backtest.md`, "…, storm nights" and "…, same time", proposals).
- [ ] **Sun Jan 3 2027: are threads logging their own merges?** Of the merges since Dec 26, count the entries on the roadmap page marked `filled` (added by the refresh, not the thread). More than a quarter: build the check in `IMPROVE.md`, "A record that one morning run fills in".
- [ ] **Sun Jan 3 2027: ask Aybars to start the new grading** (each storm by the number standing at 7:00 pm MT; the brief already stopped, Dec 24). On his yes set `STANDING_START` to Jan 4 (`pipeline/score_forecasts.py`), after the Jan 3 afternoon update; the run steps then log `/am@HH:MM`, `/mid@HH:MM` and `/pm@HH:MM`. First check: `pipeline/SCAN-NOTES.md` "The grading start" matches the "Standing forecast" definition (`pipeline/score_forecasts.py` header), reviewed before any result is read.
- [ ] **Sun Jan 3 2027: look back at the seven updates a day** (`DECISIONS.md`, Dec 26), one line for each: how often it changed a number, a call or words (short ones: `"quiet"` false in `live/updates/`), how long it waited and what it went without, and its usage. Keep or drop each, with Aybars. Decide before January 4 whether forecasters are paired with our 4:35 or our 9:35 am number; the day's NBM is saved overnight, so a 9:35 number faces an NBM up to 5 hours older.
- [ ] **Sun Mar 14 2027 (clocks change):** move the overnight task to 5:05 am and the afternoon one to 2:05 pm MT (`pipeline/SCAN.md`, "Wait for the runs"), the short ones an hour later with the hours in `pipeline/SCAN-SHORT.md`, and drop the 11:30 pm one (`pipeline/SCAN-NOTES.md`, "The short updates").
- [ ] **Sun Jan 10 2027 (monthly review):** read the scorecard's "Moved away from NBM" counts (rule:
      `pipeline/score_forecasts.py` header, same name).
- [ ] **~Jan 10 2027 (scheduled):** monthly playbook review, run as the first monthly rules run (`pipeline/REVIEW.md`,
      "Monthly rules run"; the 8th's `rules` output, then its PR on the 10th): promote / demote / prune per the ladder, size
      limits, `decide.md` one page. Candidates: "Split or northern-track troughs" (3 seasons) → trusted?;
      "Ridge-topping jet" needs a second case. Recheck `model-trust.md` size. Review-value check (`IMPROVE.md`).
      Update forecaster cards (`playbook/forecasters/` "Calibration so far") from expert scores (scorecard,
      "Experts and outside models").
- [ ] **By Tue Feb 9 2027:** write the scorer for the avalanche center's 2 km model on invented data and have it reviewed (`research/PLAN.md` §72). Votes and P only on Apr 30.
- [ ] **Wed Feb 10 and Wed Mar 10 2027, with our calls' looks:** a first look at that model beside NBM and HRRR, storm by storm, with what our updates noted about it (`grep -rh "CAIC WRF:" live/updates`), told to Aybars as a first impression; nothing changes because of it unless he says so (`research/PLAN.md` §72, "Two early looks").
- [ ] **Fri Apr 30 2027:** does the new NBM (v5) still run low at Snowmass and Highlands and high at A-Basin and Steamboat? This winter's saved NBM, the next morning and two to four mornings out, in `research/PLAN.md` §76's words for the level (its reading: `research/backtest.md`, "Does our snow number miss in a steady way at the Colorado resorts?"). No factor made on the old version goes on NBM before then, for its level or for an east wind.
      With it, the order of the near mountains: is Winter Park still the one that brings more when Copper or A-Basin is said within 3" of it (`research/backtest.md`, "Would our numbers have picked the right Colorado day trips?")? If the leans hold on the new NBM, put taking them out to Aybars for choosing a mountain: it was worth 0.5" a storm evening on the old one.
- [ ] **Fri Apr 30 2027:** the one read of the avalanche center's 2 km model beside NBM and HRRR (`research/PLAN.md` §72). Then its outcome's proposal to Aybars: keep saving it (the save stops itself after Apr 30: `LAST` in `pipeline/caic_save.py`) or drop it. Write the page so Aybars can send it to the center, where someone asked what this work is about.
- [ ] **Dec 12 2027:** renew the cron-job.org token (`pipeline/README.md`).

- [ ] **When Aybars picks up the flow claims again:** the Jackson and Winter Park ones left on the list, W1 when more
      winters are in, and "Four flow claims", proposal 4 (`research/backtest.md`). A1 to A4 are tested.
- [ ] **Before the first read of the Utah chart grades:** decide whether the Nov 17 to Dec 11 pictures (`runs-2026-27` `utah/`, posting times in `utah/older-posted.csv`) are graded. They need their posting times
      in `pipeline/utah_post_bounds.csv` (a definition change, full review), and most need resort reports from before Dec 12, which `live/reported.csv` does not have.
- [ ] **Sat Jan 23 2027:** does Utah's Alta level hold in January? Forecasts only, on that month's saved charts: `utah_level.py recipe` and `days`, `balloon_ratio.py`. Its snow over raw water times the formula ratio within 9% of the fall's (European 1.85, American 1.91): nothing changes. Further off: run `steps` on recipe and days files cut to January's runs and bring Aybars the card "Alta's start" (`playbook/model-trust.md`), for its tenth.
- [ ] **Fri Apr 30 2027:** grade §46's two starts against today's on this winter's saved runs, calls of 6"+ first due 4 to 8 mornings out: at Alta the middle of the 15-day chart's two lines, today's start at -7 C and warmer and under 5", as `fam_total.py` did it on each run (the model's own temperature where the run holds it, read back from the snow ratio before that) and, beside it, read back on every run, so the mend of `research/PLAN.md` §75 is graded too, at Jackson Utah's middle times 1.10, 3% less a degree C warmer than -11 C (more when colder), flat past -20 and -4. Odds at 12"+ and 18"+, average miss, both ends (`research/PLAN.md` §46's marks). No other number is tried.
- [ ] **Fri Apr 30 2027:** read the tenth in "Alta's start" (`playbook/model-trust.md`), used since January 4 only where the 15-day chart isn't (warm storms, mostly), against this winter's Alta reports: the two family rows' middle, and the middle plus a tenth, on all storms and on the warm ones, storms with a day of 1"+ of water apart from the rest (Utah's formula runs high on those, PLAN §23). Keep or drop it. The chart's start is graded by the line above, whose "today's" at Alta is Utah's middle with this tenth.
- [ ] **Fri Apr 30 2027, or the 10th of an earlier month if this winter has 18 Alta storms by then:** the one read of Alta's next-morning number with the chart's water, raised by K, at our corrected ratio (`research/PLAN.md` §27 Parts 2 and 3). The code is written and reviewed (`research/alta_chart_swap.py`, its header says how; run `fetch`, then `counts` on Mar 10 and Apr 10, since the count could reach 18 by then). It needs the two private resort files, Utah's two board files and `alta_ratio_fit.py pull`, plus the Snowbird gauge since Oct 31 as `snotel/2026.csv`. Counts only before the read.
- [ ] **Sat May 15 2027:** the standing notes that keep the afternoon task from stopping end May 31. If the updates run on into June, set a later `LAST` in `pipeline/brief_pointer.py`,
      run it and commit; if not, leave them.
- [ ] **Fri Apr 30 2027:** the east-wind cut at Winter Park (`playbook/model-trust.md`, that card; `research/PLAN.md` §76): this winter's mornings of 1"+, 3 to 8 out, with the average wind east, and those with it in the control run but not in the average (`research/colorado_wind.py now` lists both; `mean` and `control` in `runs/ncep_gefs05/` from Dec 28): the ensembles' number as it was, at half and at six tenths against the report, the two kinds apart; NBM at the resort, 2 to 4 out, on such mornings against its others; the same at Copper, A-Basin and Highlands. Under 10 such mornings in 5 spells: a list, no verdict. No read before then.
- [ ] **Fri Apr 30 2027:** Colorado's words past NBM (Aybars said yes, Dec 27; "active" and "quiet" are the tests' "snowier" and "quieter"): read how often they came true on this winter's runs and reports, mornings 10 to 14, against past winters' 66% and 83% (`research/PLAN.md` §67, its script), what fell after each of the five words (28, 63, 101, 130 and 173% of the usual; "very active" was never read as a test of its own) and which half did better when a run leaned (61 and 81%; §70, its script), and whether a word only one ensemble says holds (it does at Alta and Jackson, §71; not read for Colorado). The European is new since May, so first its snow over the American's, forecasts only. Rules first.
- [ ] **Fri Apr 30 2027:** the same read for the word over Alta's and Jackson's inches past NBM (Aybars said yes, Dec 27), on this winter's saved runs: how often "snowier" and "quieter than usual" came true, against past winters' 68% and 83% at Alta, 71% and 88% at Jackson, and the inches over what fell on mornings 10 to 14 (`research/PLAN.md` §69, its script), and early or late (§71, its script): early snow over late after "leans early" was 2.71 times what it was after "leans late" at Alta, 1.78 at Jackson. The European's level against the American's first. Rules first.
- [ ] **Fri Apr 30 2027:** grade the 15-day chart's raised Jackson numbers at Rendezvous Bowl on this winter's saved runs (`snow15/` on `runs-2026-27`, read back at one factor): share of what fell and reports over "possible", cold and mild storms apart, the Bowl's own water beside. Rules first (`IMPROVE.md`, "Raised to Rendezvous Bowl"). No read before then.
- [ ] **First monthly review after the Apr 30 2027 reads are done (about May 10):** let this winter's storms into the regrade of past storms and rerun it (`research/PLAN.md` §51). A deliberate edit: move `LOCK` in `research/regrade.py`, with its own line in `DECISIONS.md`. First: pull the rest of the winter's forecasts (`our_start.py pull`; the saved rows end Dec 26) and bring both report files past mid-December, or later totals drop out without a word. Then add 2026-27 to the seasons with `LOCK` after Jun 30 2027, make its chart water factor (the run stops without one), and fix how many of seven winters must agree for a word (it is five of six now). Not before every Apr 30 read is done.


## After each verification
- [ ] Dispatch `archive700` so the verified call gets the 700 mb column
      (`gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/archive700.yml/dispatches -f ref=main`),
      then copy `archive700.json` from that branch to `cases/` and rebuild the index.

## When it comes up
- [ ] **After the new app's launch (Dec 28 2026), with the next change to the storm maps' areas:** give Snowbird's high Baldy runs an area of their own
      with its own snowfall numbers (branch `storm-maps`, `make/areas.py` and `make/blues.py`). Today West Baldy and Fields of Glory are counted under
      "Peruvian", and Thanks for the Memories is in no area, so the maps name neither. Aybars missed the name on the Snowbird picture, Dec 28.
- [ ] **When Aybars says the old app can go (v2 is in front since Dec 28 2026):** take out `old.html`, the "Old app" and "New app" links and what only
      the old app uses in `app/`, and shorten "On the live site" in `v2/make/README.md`.
- [ ] **Once Copper, Winter Park or A-Basin has had ten mornings of 6" or more since Dec 23 2026 (look Feb 15 and Apr 1):** which lifts opened late, from our hourly log (branch `summit-wind`, `lifts/`), set beside the GO-day page's "could be on hold" and "may open late", by `research/PLAN.md` §68's words. Jackson the same.
- [ ] **Snowbird's late lifts (look Feb 15 and Apr 1):** on every morning since Dec 24 2026 with 6" or more on Alta's report, when Mineral Basin, Baldy, Peruvian, the Tram, Gadzoom and Gad 2 opened (the same log), against the updates' sentence. Mineral Basin on time on half or more of at least six windy ones: take the sentence out and tell Aybars.
- [ ] Terrain notes: verify the `sites/` notes on real storm days (resort Instagram at EXECUTE). Open: how often
      Highland Bowl stays shut after big storms; whether Alta's new Wyssen towers speed Castle openings.
- [ ] NBM: check its snow against the NWS point forecast on the first storms; model-trust research pass
      (NBM, PEAKS, AI vs physics ensembles).
- [ ] Rarity: Jackson inches from BTAC (built-in browser one window at a time, or ask for a CSV); optional:
      ask Jim about pre-2004 Alta-Collins data.
- [ ] Back burner (Aybars, Dec 22): ask Jim Steenburgh's group for Alta-Collins 4 am board snow, 2024-25 and 2025-26. Our forecasts for
      both winters are already stored. Worth sending if the Alta shadow line goes ahead, or with the pre-2004 question above.

## Waiting on Aybars
- Email to the avalanche center asking for Rendezvous Bowl water, the 24-hour clock and whether the archive
  and the 5AM sheet are one series: sent by Aybars the evening of Dec 20 MT; waiting on the center's reply. When
  it comes, file the answers where they belong (`playbook/sites/`, `research/PLAN.md` §2) and delete this line.
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
