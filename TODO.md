# To-do

Open actions only, each with a date or a trigger. Decisions live in `DECISIONS.md`, problems and
proposals in `IMPROVE.md`, what's built in `pipeline/README.md`, history in the git log. Delete an
item when it's done (CLAUDE.md, "One home per fact").

## Next working session (raise first)
- [ ] **First snowy morning with the early check's COtrip reading** (`SCAN-EARLY.md` step 4): could the cameras be read in the dark and in time, and did Aybars's word on the drive agree?
      Real rows of COtrip's Closures list have not been seen yet for I-70.
- [ ] **Apr 30 2027, or at 20 warned rows: score the Alta big day watch** (`bigday_flag.py score` on a `runs-2026-27` checkout).
- [ ] **Correct the big-day under-call** (Aybars, Dec 21: a priority, "let's not bury that one too far"; placed first
      here by Claude on that basis; `IMPROVE.md`, "[accuracy] The three biggest days so far were all called at about half
      of what fell"). Design written: `research/PLAN.md` §9 (condition on the forecast, not on what fell; a counts-only
      shape check, then a diagnosis with outcomes named in advance; a correction only if a site-specific under-call
      shows). **Design and code merged (PRs 90, 91); the run is done (`replay-data` `bigday/`, 0c3cf00) and named
      §9's outcome 2 ("A site-specific under-call": two cells low, Jackson Hole lead 2 and Grand Targhee lead 2; lead 2
      is not shown clean elsewhere, see the page's weakness 9); that reading is merged (PR 92).** §9 step 2 (S1, PR 93) has
      run (`bigday/`, cbe0906): **Jackson Hole lead 2 passed (A) on the resort headline; Grand Targhee lead 2 failed
      (B) and is closed, its evidence going to the odds decision.** The reading (`research/backtest.md`, "Step 2: the
      correction test (S1)") is merged (PR 94). Aybars chose the shadow number first (Dec 21, `DECISIONS.md`): the
      shadow row (`SCAN.md` Write step 1, `pipeline/jackson_shadow.py`, the scorer's "Jackson Hole headline shadow")
      is merged (PR 95, Dec 21). No card, no method-version bump. What remains: the Alta and Steamboat summit days are still
      unexplained (`IMPROVE.md`). Steamboat's causes, reading sheet and two tests: `research/PLAN.md` §19. The Dec 22 and 23 columns
      are filled and read (Dec 24: the models were low at mid-mountain too, water or ratio can't be told; it closes nothing). Test 1 ran Dec 24:
      northwest flow is not shown to make NBM miss low at mid-mountain (`research/backtest.md`, "Does northwest flow make NBM miss low at Steamboat?"). Left: Test 2, the summit itself, on Apr 30 (below), or sooner if the locked 2024-25 record is shared.
- [ ] **Read the Utah RRFS test** (`research/PLAN.md` §11, page `latest/utah-rrfs.md` on `obs`): the first 10th of a month with
      30+ storms (likely Mar 10 or Apr 10), and Apr 30. Counts only before then.
      **After look 2 is settled (from Apr 30, by May 14 2027):** switch `.github/workflows/shortrange_save.yml` off. The
      scripts stop by themselves after Jun 30, but its job then fails at the clone until next season's branch exists.
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.

## Dated
- [ ] **After any 6"+ windy storm Aybars skis at Jackson, Alta, Snowbird or Steamboat:** ask which of the two areas named in `make/RULE-13.md` (`storm-maps` branch) had more snow, and log the answer there.
- [ ] **Fri Dec 25, morning:** did the silent stakes test (3:28 am MT, standing thread "Check GO days at 4 am") still reach the PC's browser? If not: a scheduled task tied to his PC; `stake_cams.py` stands in meanwhile.
- [ ] **By Mon Jan 25: the light on the storm maps' snow.** It is Dec 24's sun all season. Redo the light pictures and the sun table for late January, and change the page's "sun of December 24" (`storm-maps` branch, `make/look/README.md`). The finer squares need it too: `lit2.py`, `farr.py`, then `light7.py` (`light8.py` for Copper and Winter Park, `light5.py` for Alta/Snowbird and Jackson).
- [ ] **Storm maps: other snowpacks (Aybars's idea, Dec 24; a larger project).** Draw this season's snow so far, an early or lean season, and a record year that shrinks cliffs. The bare ground is saved, so only the snow step and the light are redone. How full gullies are at each depth is measured (storm-maps `make/look/RULE-gullies.md`); check it on a midwinter flight first.
- [ ] **Mon Jan 25: the storm maps' wind on new days.** Run `research/summit_test.py`'s three tests with the same factors on hours from Dec 24 to Jan 22 (`summit-wind` branch), rules unchanged (the script needs those dates and the November factors kept: change and push that first). Asks: does HRRR with NBM still beat HRRR alone, and are Utah's strong hours still under-called? Same day, rules first: `research/high_cell.py` with its November factors, Highlands (0.78) now scored too (the script leaves it out and stops at Dec 15: change and push that first), and `research/utah_wind_product.py` at Mt Baldy and, new, at Snowbird. Two more: at Steamboat, turning HRRR's southwest wind (203 to 247 degrees at the high cell) 60 degrees toward south, against leaving it; and how many hours early or late HRRR turns the wind, now on hourly readings (`IMPROVE.md`, "Wind-loading maps").
- [ ] **Sat Jan 2 2027 (afternoon), before the Jan 3 review:** the winter check of the fall "ran wet" labels, RRFS and HRRR both (`research/PLAN.md` §18; `research/backtest.md`, "RRFS and HRRR water this fall").
      No winter value is set beside a gauge before then. Dec 12 to Jan 1, one run, from the repo root:
      ```
      git clone --depth 1 --branch runs-2026-27 https://github.com/tefla1337/Storm-chaser ../winter-save
      python3 research/fall_reading.py fetch  research/winter-gauges-2027.csv --first 2026-12-12 --last 2027-01-01
      python3 research/fall_reading.py counts ../winter-save research/winter-gauges-2027.csv --first 2026-12-12 --last 2027-01-01
      python3 research/fall_reading.py read   ../winter-save research/winter-gauges-2027.csv --first 2026-12-12 --last 2027-01-01 --reviewed
      ```
      Commit the new gauge file and add the result to that section. Take each model's fall line to the Jan 3 review. Only a model that is "ran wet" again gets a proposal on how a brief reads its amounts (Aybars decides); otherwise nothing changes.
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
         Same reading: run `pipeline/band_score.py` on the live rows and set the band and odds lines beside the
         replay ones (`research/backtest.md`, "Likely band and odds, graded", proposal 2); decide any odds change there.
         The replay rerun for the withdrawn all-lines Brier scores ran Dec 21 (no label moved; numbers in PR 85's last
         Claude comment): copy them onto the page with the next edit to that section.
      C. Season-by-season re-read of items 4 and 5: done Dec 17 (`research/backtest.md`, last section; branch `research/reread-season-check`, full
         review). Aybars set how §3 counts a season in a cell of events on Dec 18 (`DECISIONS.md`); recounted in Table S4
         of that section (branch `research/event-count-rule`, full review). The pooled test for share cells is parked (Aybars, Dec 19);
         the scorer prints per-season counts (`IMPROVE.md`).
      D. Next after B (moved up Dec 17, `ROADMAP.md` §6): a GO/WATCH/SKIP log with what Aybars did and a 1–5
         "worth it", scored against the same 6" bar, and a 1-in-10 spot-check of
         `live/reported.csv` against the resorts' pages.
         **Status (Dec 21):** design merged (PR 97), rows start with the next brief; grading code built (branch
         `build/decision-log-grading`, full review): the scorecard's "Decision log" section (definitions in
         `pipeline/score_forecasts.py`'s header, "Decision log", and `pipeline/SCAN.md` Write step 3).
      F. **Blind replay of the forecaster** (`research/PLAN.md` §7, Aybars Dec 17): batch 1 (36 + 12) run, scored
         and read (`research/backtest.md`, "Replay"; PR 63): a description, no test. Rescored (d423dcb) and read. Batch 2's test,
         its leak check and the combining formula are designed in `research/PLAN.md` §7 "Batch 2" and §8 (branch
         `research/formula-design`, full review, no fit run). **Done Dec 20:** §8 steps 1 to 5 (formula-v1 frozen at replay-data 90379ed;
         draw 64da468; packets c829977), steps 6 and 7 (forecasts 0dc4344, leak forms 403298b, score 87c4f41) and step 8, the
         reading (`research/backtest.md`, "Replay (blind, batch 2)"; full review): result 2, "no better than NBM", so the
         formula's number is dropped and no table range is taken. Aybars, Dec 20 (`DECISIONS.md`): no shadow row.
         **Trigger, before any future replay batch:** run the leak form on 10 packets first and stop if more than a
         quarter are recognized or in-sample. **Open:** the coordinator's line on the leak sessions' start time (its
         proposal 7).
      2. ~~HRRR rows and the same-day baseline~~ merged Dec 16 (PR 32); backfill from Nov 25 ran Dec 16 (Actions
         run 49916854232, success).
      3. **Short-range scorer:** first run published Dec 16 (`research-data` `hrrr-score/`, a52dbdc) and read
         (`research/backtest.md`, "Short range"); merged Dec 17 (PR 35). Aybars decided Dec 17 (`DECISIONS.md`): 18z fetch merged (PR 42), full six-season 18z pull dispatched Dec 17 (Actions
         run 49964615648); night-before window merged (PR 46); its matching-hours pull dispatched Dec 17 (Actions run
         49974587669); first night-before reading merged Dec 17 (PR 48): 11 am run not shown better than the 5 am run;
         closer than the day-before runs at the Colorado resorts and Jackson (small edge). Report times: only Targhee states one (07:00, merged PR 39); the other four stay
         description only. Also open: the scorer rule fixes and the Collins Oct 11–14 2026 rows
         (`IMPROVE.md`, short-range first run). Retest the Colorado snowfall description when 2026–27 is in the
         archive (April 2027).
      5. ~~Question 4 (lead time) scorer~~ merged Dec 17 (PR 38), first run and reading merged Dec 17 (PR 41;
         `research-data` `leadtime-score/`): description only; re-read season by season under item C above (one comparison
         passes: recall fell from three days to seven; the share cells wait on §3's wording).
      6. Harvest, 4 cases a day, one at a time, after the day's 10 am update is on main (Dec 16: four filed;
         Nov 2020 Utah filed Dec 24; on hold until Aybars settles the roadmap order (Dec 24); first after that: Dec 27–29 2024 Utah (warm, wet; may be the second storm `IMPROVE.md` asks for); candidate list is on
         `research-data` `harvest/candidates.md`, rebuilt from `climo` if lost); 1 in 5 spot-checked.
         Extraction spec v2 on 30 fresh discussions (Sonnet and Haiku against a Fable reference).
      7. ~~Avalanche-center email~~ sent Dec 20 (Aybars); reply awaited ("Waiting on Aybars").
      8. ~~Two suspected archive faults~~ merged Dec 17 (PR 44): IFS doubled at leads 4–6 through Feb 26 2024 (dropped in
         the scorer; tables not yet re-run, no statement uses them); GEM wet at Targhee is the model's own terrain.
- [ ] **After the next weekly `climo` build (on Dec 24 the branch ended at Dec 20):** fill in what fell at Collins for the Dec 22 and Dec 23 report mornings in `research/backtest.md`, "Four flow
      claims", "This season so far" (`climo` branch, rows dated Dec 21 and 22). An illustration: no result changes.
- [ ] **First GO day with the page (`#go`):** was it up when the message came, how long did `early_page.py` take, did the stake cuts show the marks, and which part went unused? `pipeline/SCAN-EARLY.md`, "The page". Then take the Dec 22 worked example out of `app/` (`go-dec22*`, `drive-dec22.json` and the code only it uses).
- [ ] **First GO day the early check runs** (Claude; on since Dec 23 2026, 3:40 am MT daily): was the message there by 3:55, and did it say anything he used? Steps: `pipeline/SCAN-NOTES.md`, "Early check".
- [ ] **When a stake has 10 readable mornings in `live/stakes.csv` read at the check (`writer` ending `/5am`), at least 3 of them with 3"+ reported (each stake on its own):** set `(low+high)/2` beside that morning's report in `live/reported.csv` (same marks as `research/stake_test.py`: 80% within 1", or 20% from 5" up, on all and on the snowy ones, 3"+ reported). Passes: drop "experimental" for that stake only. Fails: take its reading out.
- [ ] **Mon Dec 28:** verify `live/jackson-2026-12-25` (Fri–Sun mornings; fallback Tue Dec 29).
- [ ] **First monthly review (~the 10th) with 20 storms that have a winner on the scorecard's "three-model average against NBM alone", or Fri Apr 30 2027 if that comes first:** read it once (bar fixed Dec 24 2026, `pipeline/score_forecasts.py` header, "Three-model start"). The average closer in more storms than NBM: it stays the start.
      Otherwise, a tie included: back to NBM, the card and `SCAN.md`'s step come out, and the method version is bumped. Before then nobody acts on the tally. If `research/PLAN.md` §11 gives its own outcome first, that proposal goes to Aybars beside it.
- [ ] **Mon Mar 15 2027 (first weekday of daylight time):** check the Aspen pages' clock in `obs` `aspen/log.csv`: "Last
      refreshed" was `last_modified` (UTC) minus 7 h in every fetch through Dec 21; minus 6 h means the page moved to MDT. Record it in
      `pipeline/aspen_stations.py`'s header ("Station facts") before any row after Mar 14 is scored (`IMPROVE.md`, Aspen item).
- [ ] **Sun Jan 3 2027:** Short-range trial ends: review it (`pipeline/REVIEW.md`), reweigh `model-trust.md` "Inside 60
      hours" (at Copper and A-Basin, snow from the resort rows of the scorecard's "RRFS and HRRR at two points"; the runs since Dec 11 are filled in, but counted reports start Dec 15, so a cell reaches its 20 rows on Jan 3 only if no morning is missed), ask Aybars to renew, narrow or drop; empty `rrfs_sites` if dropped; cut the trial section of
      `SCAN.md` down to what survives.
- [ ] **Sun Jan 3 2027: ask Aybars to start the new grading** (each storm by the number standing at 7:00 pm MT; the brief already stopped, Dec 24). On his yes set `STANDING_START` to Jan 4 (`pipeline/score_forecasts.py`), after the Jan 3 5:15 pm update; the run steps then log `/am@HH:MM` and `/pm@HH:MM`. First check: `pipeline/SCAN-NOTES.md` "The grading start" matches the "Standing forecast" definition (`pipeline/score_forecasts.py` header), reviewed before any result is read.
- [ ] **Sun Jan 10 2027 (monthly review):** read the scorecard's "Moved away from NBM" counts (rule:
      `pipeline/score_forecasts.py` header, same name).
- [ ] **Sun Jan 3 2027, with the short-range review:** read `research/backtest.md`, "Short range against NBM, same time" (outcome
      "Not shown": against the same hour's NBM at the resort point, neither HRRR nor the HRRR + NBM average is shown closer in
      Colorado, morning before or night before; the average still sits nearer at the Collins stake and Steamboat the morning before; at Steamboat it simply says less).
      Then "…, storm nights": outcome 3, the average closer than NBM on Colorado nights with snow already falling, by 0.1" to 0.4", mostly Steamboat's and possibly the
      daytime estimate's bias; none at Copper. Open for Aybars: a scored storm-night shadow line.
      Then "Past RRFS snow at Utah's ratio", as a hint and no weight: one day out, averaging it with NBM was closer than NBM in 23 storms to 8, the median miss only 0.1" smaller; `research/PLAN.md` §11 decides. Its table 5, looked at afterwards: all three averaged, 24 to 5 and 0.5" smaller. That average is now the next morning's start on trial (the 20-storm line in this file).
      Open for Aybars: which NBM run the 5:15 pm update's number comes from and how old it is; a shadow line for the average at Alta and Steamboat only.
- [ ] **Sun Jan 10 2027 (monthly review):** Jackson headline shadow (scorecard, "Jackson Hole headline shadow"): read
      counts only (rows, units). Each later monthly review, until it has 20 counted rows: counts only; the first with
      20+ reads T once by the rule in `pipeline/score_forecasts.py`'s header; Apr 30 2027 at the latest, as a description.
- [ ] **~Jan 10 2027 (scheduled):** monthly playbook review, run as the first monthly rules run (`pipeline/REVIEW.md`,
      "Monthly rules run"; the 8th's `rules` output, then its PR on the 10th): promote / demote / prune per the ladder, size
      limits, `decide.md` one page. Candidates: "Split or northern-track troughs" (3 seasons) → trusted?;
      "Ridge-topping jet" needs a second case. Recheck `model-trust.md` size. Review-value check (`IMPROVE.md`).
      Update forecaster cards (`playbook/forecasters/` "Calibration so far") from expert scores (scorecard,
      "Experts and outside models").
- [ ] **Open from PR 50's review (rarity):** the resort-window labels reuse the climo tiers' percentiles on a different
      population (6"+ resort windows vs SNOTEL/Collins events), so check that "rare" means the same in both. Until then
      the scan takes "how rare" from the resort table and only "what kind" from climo (`pipeline/SCAN.md` Think, "Rarity").
- [ ] **Next PR that edits `pipeline/REVIEW.md` (full review):** its weekly step 2 still says keep IMPROVE at "≤ ~15"
      open; change it to "drop what's stale (no fixed cap, Aybars Dec 19)".
- [ ] **January, after the build hold:** lane C (CAIC 2 km points).
- [ ] **Dec 12 2027:** renew the cron-job.org token (`pipeline/README.md`).

- [ ] **When Aybars picks up the flow claims again:** the Jackson and Winter Park ones left on the list, W1 when more
      winters are in, and "Four flow claims", proposal 4 (`research/backtest.md`). A1 to A4 are tested.
- [ ] **Before the first read of the Utah chart grades:** decide whether the Nov 17 to Dec 11 pictures (`runs-2026-27` `utah/`, posting times in `utah/older-posted.csv`) are graded. They need their posting times
      in `pipeline/utah_post_bounds.csv` (a definition change, full review), and most need resort reports from before Dec 12, which `live/reported.csv` does not have.
- [ ] **Sat Jan 23 2027:** does Utah's Alta level hold in January? Forecasts only, on that month's saved charts: `utah_level.py recipe` and `days`, `balloon_ratio.py`. Its snow over raw water times the formula ratio within 9% of the fall's (European 1.85, American 1.91): nothing changes. Further off: run `steps` on recipe and days files cut to January's runs and bring Aybars the card "Alta's start, January to April".
- [ ] **Fri Apr 30 2027:** read "Alta's start, January to April" (`playbook/model-trust.md`) against this winter's Alta reports: the two family rows' middle, and the middle plus a tenth, storms with a day of 1"+ of water apart from the rest (Utah's formula runs high on those, PLAN §23). Keep or drop.
- [ ] **Fri Apr 30 2027:** where Steamboat's summit landed when NBM called 3"+ (`research/PLAN.md` §19 Test 2, this winter's log from Dec 24).
- [ ] **Fri Apr 30 2027:** the one read of this winter's Utah ranges at Alta (`range_width.py utah`, `research/PLAN.md` §16 Part 2), with the raw-ensemble counts beside it. Counts only before then.
- [ ] **Fri Apr 16 2027:** read Alta's forecast-wind log for the season (`flow_claims.py log` on `runs-2026-27`) by the rule in
      `research/PLAN.md` §12, "Forecast-wind log"; a description only. The reading's code and this winter's archived 700 mb wind come first.

## After each verification
- [ ] Dispatch `archive700` so the verified call gets the 700 mb column
      (`gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/archive700.yml/dispatches -f ref=main`),
      then copy `archive700.json` from that branch to `cases/` and rebuild the index.

## When it comes up
- [ ] Terrain notes: verify the `sites/` notes on real storm days (resort Instagram at EXECUTE). Open: how often
      Highland Bowl stays shut after big storms; whether Alta's new Wyssen towers speed Castle openings.
- [ ] NBM: check its snow against the NWS point forecast on the first storms; model-trust research pass
      (NBM, PEAKS, AI vs physics ensembles).
- [ ] WeatherBell lane E: first real use on the Dec 18–23 signal.
- [ ] Rarity: Jackson inches from BTAC (built-in browser one window at a time, or ask for a CSV); optional:
      ask Jim about pre-2004 Alta-Collins data.
- [ ] Back burner (Aybars, Dec 22): ask Jim Steenburgh's group for Alta-Collins 4 am board snow, 2024-25 and 2025-26. Our forecasts for
      both winters are already stored. Worth sending if the Alta shadow line goes ahead, or with the pre-2004 question above.
- [ ] Hours backfill for Utah NW-flow index rows (`IMPROVE.md`), from sources already read.

## Waiting on Aybars
- Email to the avalanche center asking for Rendezvous Bowl water, the 24-hour clock and whether the archive
  and the 5AM sheet are one series: sent by Aybars the evening of Dec 20 MT; waiting on the center's reply. When
  it comes, file the answers where they belong (`playbook/sites/`, `research/PLAN.md` §2) and delete this line.
- Long range (weeks 2–4): low priority, after the build hold; lightest version first, a "Beyond 10 days"
  section in the weekly season note.
