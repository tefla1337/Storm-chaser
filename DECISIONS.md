# Decisions log

Every decision Aybars makes, from any chat, in one place. One line each, newest first: date ·
what he decided · where it now lives. Read this before proposing anything; don't re-propose a decision
without new evidence, and name the line you're challenging when you do.

**How lines get here**
- A session that can push appends the line in the same commit as the change (CLAUDE.md).
- A chat that can't push (the GitHub connector can't write): the project memory file
  `/projects/01a26305-bd18-777f-98e1-c9274386a280/areas/storm-chaser.md` picks up stated decisions
  automatically. The daily scan copies anything there that's missing here (`pipeline/SCAN.md`).
- Superseded? Strike it through (`~~…~~`) and add the new line; never delete.

Backfilled Dec 13 from ROADMAP, TODO, IMPROVE, commit messages and project memory.

## 2026-12-26
- The writing of the redesign's v2 summary is the model for Overall and an open trip's words, taught by two sample texts rather than by rules on tone ("I still liked the version that you wrote in V2 more … V2 was just better overall"). The hold-out sentence stays, shorter, in the same talk. → `pipeline/SCAN.md`, "The voice"
- Snowmass stays the mountain we grade in the Aspen area, because its report is steadier and easier to forecast; for skiing the app and our words name Aspen Highlands, where Aybars skis most times ("for skiing purposes, highlands is what matters more to me"). Checked Dec 26: on 64 mornings with 6"+ at both since Dec 2020 they averaged 8.9" (Highlands) and 9.1". → `v2/` (branch `redesign-v2`), `v2/UPDATES.md`
- The app's Overall reads as one plain, conversational story: what has happened, what is happening, what's going to happen; longer than two paragraphs is fine, and no bold sentence opening each part. The cap of 350 words (aim for 250 to 300) and the three to five paragraphs are Claude's defaults. → `pipeline/SCAN.md`, "Overall, its shape"
- Each open trip's cases come with our general take on where things stand now, given what he wants from a chase. → `pipeline/SCAN.md`, "The case for and against" (In your shoes)
- Snow in Colorado counts when a Utah or Jackson trip is weighed: a big cycle at home on the same days makes him less inclined to drive out. It is rare, since they usually get more, and it is something to consider, not a veto. The inches that require a mention, 6" (Snowmass 10"), are Claude's default. → `pipeline/SCAN.md`, "The case for and against"; `pipeline/brief_check.py`
- The storm maps' wind on top follows six winters of past storms at four Colorado mountains: less at A-Basin (factor 0.87) and Highlands (0.60), and southwest wind drawn 45 degrees nearer south at Copper and Steamboat while it snows (decision card, "Yes, all of it"). Alta, Snowbird and Jackson wait for Jan 25. → `pipeline/app_wind.py` header; `research/backtest.md`, "Is HRRR's wind on top right for the storm maps?"
- PR 290 merged (decision card, "Merge it"): in the app, the inches beside a call are for the storm that holds its best day, and other numbers stand on their own day and Mountain time. → `app/app.js`, `callText()`; `pipeline/app_data.py`
- The GO-day page's wind on top is lower at Copper (factor 0.72) and A-Basin (0.97), from ski hours on past powder mornings, and A-Basin's hold word stops at "possible" (decision card, "Yes, both changes"). → `pipeline/ski_day.py` header; `research/backtest.md`, "Is HRRR's wind on top right on past powder mornings"
- Updates start when their news is in, "follow the flow of new information rather than any arbitrary time" (decision card, "Yes, three updates a day", tried through January 3): about 4:35 am and 4:35 pm once the European ensemble is in, and a shorter one about 9:35 am for the forecasters' posts and the reports. First step: the morning one moves to 9:35 am and the afternoon one waits for the 12z ensembles; the overnight one follows once rehearsed. → `pipeline/SCAN.md`, "Wait for the runs"
- While a storm falls, each update gives a fresh number for the snow still to come, started from the newest runs and not from our call less what has fallen; the app shows it on the storm's card, and the call from before the storm stays the graded one (accepted by merging the PR that added this line). → `pipeline/SCAN.md`, "The rest of a falling storm"; `playbook/model-trust.md`, the card of that name
- Every merge ask, and every note after a small merge, says what it means for him, what could go wrong and how to undo it; the roadmap page's "Decided lately" lists them, newest first ("Okay, I like this. I think I am approved on it"). The page is "our shared document. It's not just for me. It's for you as well". → `pipeline/REVIEW.md`, "Telling Aybars what a merge means"
- "Cold and calm" may break a tie between two Alta storms of about the same size when one chase will be spent: a trial, said as unproven; GO rules and amounts don't change, and it never sets Alta against Jackson (decision card, "Yes, as a trial tie-breaker"). It ends after April 30 unless he renews it (Claude's default). → `playbook/chase-rules.md`, "Cold and calm as a tie-breaker between Alta chases"; `pipeline/SCAN.md`, "Cold and calm"
- Utah parking: Alta over Snowbird on most days (the connection is usually open and Alta is "a little bit more chill"); at Snowbird he uses the free lots and gets there as early as possible, so no push to pay unless we have a reason for that day; the flag covers Brighton and Solitude too. → `playbook/chase-rules.md`, "Utah parking"
- Run the small replay of past winters (decision card, "Yes, the small version"): the written rules play 21 past winters, and a 10-storm check shows whether Claude recognizes past storms. About 200 blind storm ratings by Claude would need a second yes. → `research/PLAN.md` §48
- Any Alta or Snowbird trip being planned gets a flag for when to grab parking, as early as possible, because it refunds; his fallback is refreshing the night before ("you need to flag when I should try to get parking passes when they get released"). → `playbook/chase-rules.md`, "Utah parking"; `pipeline/SCAN.md`, "The case for and against"
- Merged PR 269: the 15-day snow chart's Jackson numbers stand for Rendezvous Bowl's stake, every model up 23% and a normal 15 days 41", not 35" (decision card, "Raise it"). Alta and our own calls don't move; our Jackson call keeps its start (PLAN §46). → `pipeline/app_radar.py` header, `research/backtest.md`, "The 15-day chart at Jackson, raised to Rendezvous Bowl"
- PR 259 merged (decision card, "Yes, one plain Kuchera map"): the Total snow map is one plain map of the European run at Kuchera's ratio, with no ratio switch and no resort table. He accepts that it shows about half of what Alta reports and that the 15-day chart stays higher there; before this he turned down a corrected number under a raw map ("but check this table!"). → `app/maps.js`; `research/PLAN.md` §39
- At WATCH or higher for an Alta/Snowbird storm, updates say from 5 days out which days look cold and calm, beside the inches (decision card, "Yes, show it"). It sits beside the inches and changes no call by itself. → `pipeline/cold_calm.py` makes it once a day; `research/backtest.md`, "Which past storms skied best", is why; the rule card and the wording in the updates are the job in `TODO.md`
- Our Alta snow number starts from the 15-day chart (the middle of its European and American averages) for storms first due January 4 2027 or later, except in warm storms; a trial, graded after April 30 (decision card, "Yes, for Alta, as a trial"). Its case is one set of numbers, not a sharper forecast. Jackson keeps its start, and the New Year's calls stay. → `playbook/model-trust.md`, "Alta's start: the 15-day chart's middle, but in warm storms"; `pipeline/fam_total.py`; PR 271

## 2026-12-25
- Merged PR 255: once a storm is under way, the app's day boxes show only what the reports don't hold yet, never more than our total less what is reported (decision card, "Yes, merge it"). The call, range and odds are unchanged. → `pipeline/day_split.py` `left()`
- Merged PR 247: every open Tier 1 or 2 trip argues the case for and the case against, then what I'd do, at both updates. Written as talk, no bold openers ("fairly unnaturally"; he wants it "more conversationally and normally"). → `pipeline/SCAN.md`, "The case for and against"
- At WATCH or higher for a Utah or Jackson trip, updates get one sentence: what past winters held out for on that date with the chases left, and how many 20"+ trips usually remain (decision card, "Yes, as one sentence"). A number to talk with; GO rules don't change. → `research/backtest.md`, "When is a storm good enough to spend a chase on?", part 7; the wording is a job in `TODO.md`
- Real 3D cliff faces go live on the Jackson and Alta/Snowbird storm maps, for computers only ("Yes to both mountains"). Aybars also asked what else could raise texture, realism and light on a computer; test copies first. → `storm-maps` branch, `make/look/cliffs/`
- Snow depth buttons go live on the other seven storm maps: Dec 24, average February 1 and record at each one's nearby snow station, knowing the usual view hides more short cliffs (decision card, "Yes, all seven"). → `storm-maps` branch, `make/look/depths/`
- Claude merges small changes without asking, once reviewed and tested, then tells him ("You can merge the small stuff. As long as we're documenting it, as long as it's still being reviewed, and that it aligns with my, our stated goals. And if you ever have doubt, please do raise it to me"). His yes still comes first for anything that changes a forecast, a call or how the app looks. → `pipeline/REVIEW.md`, "Who says yes to the merge"
- ~~PR 245 merged (decision card, "Merge it"): the Total snow map's table also gives the 15-day chart's corrected number under Alta and Jackson; the colors stay the run as it comes, and Colorado and Targhee aren't raised. → `pipeline/app_radar.py` `raise_map()`~~
- PR 244 merged (decision card, "Merge it"): the test of the newest European run against the average of the last three goes on record. A new run is one more vote; no rule, call or app page changes. → `research/backtest.md`, "Is the newest European run closer than the average of the last three?"
- Merged PR 243: from 6 days out, a Tier 1 or 2 window we ask him to hold a bed or dates for, or to decide by a day, always carries GO, WATCH or SKIP and is logged. Which call is never set by the rule. → `pipeline/SCAN.md` Write step 3
- PR 242 merged (decision card, "Merge"): a short dated note sits where each day's brief used to be, so the 5:15 pm task, whose prompt can't be changed, goes on instead of stopping; no script reads it as a brief. → `pipeline/brief_pointer.py`
- PR 241 merged (decision card, "Merge"): the January 3 keep, narrow or drop review of RRFS and HRRR follows rules set before its results are read; thin evidence means keep, and the choice stays Aybars's. → `research/PLAN.md` §31
- Snow depth buttons go live on the Alta/Snowbird storm map, and its usual view becomes the 65 inch one with less bare rock and fewer short cliffs than this morning's ("Yeah that looks fairly accurate!"; decision card, "Yes, then the other seven too"). Aybars sees the other seven before they go live. → `storm-maps` branch, `make/look/depths/`
- The storm maps get new winter trees and load and move faster, on all eight mountains (decision card, "Yes, put both live"). → `storm-maps` branch, `make/trees2/`, `make/phone-speed/`
- PR 240 merged (decision card, "Merge"): Winter Park resort's RRFS and HRRR water is also set beside the observer in town, to show which model follows the ups and downs, never whether amounts are right; numbers from 20 mornings. → `pipeline/score_forecasts.py` header, "Observer in town"
- PR 239 merged (decision card, "Merge once tests pass"): in the scorecard's two "two points" tables water is graded only at a gauge within 2.5 km of the point; Winter Park's resort water has none and gets no grade. → `pipeline/score_forecasts.py` header, "Water by gauge"
- PR 238 merged (decision card, "Merge it"): Storm track and Total snow also offer the European's 06z and 18z runs, to day 6; the page still opens on the newest 15-day run. → `pipeline/app_maps.py` header
- PR 236 merged (decision card, "Merge"): the missed-data check reads the flow logs again, and runs AIGEFS never posted no longer send an alarm. → `pipeline/check_freshness.py` header, check 4
- PR 237 merged (decision card, "Merge once tests pass"): the Alta notes say how much snow an inch of water makes in warm, wet storms; no number changes, and the forecast check tried beside it was dropped. → `playbook/sites/alta-snowbird.md`, `research/PLAN.md` §30
- Finer steep ground on the live storm maps, for computers only, on all eight mountains (decision card, "Yes, all eight mountains"): half-meter heights where it's steep; phones load none of it. → `storm-maps` branch, `make/look/desktop/`
- PR 234 merged (decision card, "Merge once tests pass"): the app keeps its day-by-day snow boxes, and the note under the ranges says how often the snowiest day was right on past storms. The live 15-storm check of the boxes becomes a description; its "if no better than even, whole days only" rule is dropped. → `app/app.js`, `research/backtest.md`, "Does NBM put a storm's snow on the right day?", `research/PLAN.md` §29
- PR 226 merged (decision card, "Merge it"): from late morning on a GO day the drive-home words use that morning's road sensors; the 4 am words stay.
- PR 235 merged (decision card, "Merge once tests pass"): the spring test at Alta mends the RRFS chart's water and its ratio together, never the ratio alone. → `research/PLAN.md` §27 Part 3, `TODO.md`
- PR 233 merged (decision card, "Merge once tests pass"): Utah's RRFS chart keeps its own snow ratio in Alta's next-morning number for now; whether ours replaces it is read once, by Apr 30 2027. → `research/PLAN.md` §27, `TODO.md`
- The small cliffs go back on all eight storm maps ("I feel like we've lost some of the smaller cliffs"; decision card, "Yes, put them back"): the drawn midwinter snow no longer covers cliffs of about 10 feet or more. → `storm-maps` branch, `make/look/README.md`
- PR 228 merged (decision card, "Turn it on once tests pass"): on a GO morning for Winter Park, Copper or A-Basin the 4 am message is the call, the leave time, the reason and a link to the GO-day page; if the page fails, the full message as before. → `pipeline/SCAN-EARLY.md` "The page"
- PRs 230, 231 and 232 merged (decision card, "Merge all three"): two big Alta storms NBM called low and what 33 wet storms share (too little water; NBM v4, no factor for today); warmer northwest wind at Alta is no reason to raise a storm total; TODO and IMPROVE cleaned of stale lines. → `cases/utah/`, `research/backtest.md` last two sections, `research/PLAN.md` §26
- PR 227 merged (decision card, "Merge it"): the overnight loop on the 15-day chart is filed as a record. None of 13 changes to its storm sizes or big-storm odds cleared the bar, so the chart stays as it is; the next round waits for a second winter of the AI ensemble (May 2027). → `research/PLAN.md` §25
- PR 229 merged (decision card, "Merge once tests pass"): Alta's snow on the 15-day chart follows temperature for a run's first 84 hours; the flat 10% stays after that. Never on top of ALTA'S START. → `pipeline/app_radar.py`, `research/PLAN.md` §24

## 2026-12-24
- The GO-day page's ninth picture is good to build ("Sure"), as a test copy first; which lifts go on hold first is left for later ("Punting this"), so our own rule stands. Small stake pictures are on the page, open to anyone "for now", the public address known. → `pipeline/early_page.py`, `pipeline/SCAN-EARLY.md` "The page"
- Snow ratio at Alta: look for the cause and add what's missing to Utah's formula; leaving snow settling out of snowfall numbers is reasonable ("I do think it's reasonable to not include snow compaction in snowfall numbers"). → `research/PLAN.md` §24
- The storm maps' gullies fill the way NASA's April 2019 snow depths show, less than drawn before, on six mountains; Aybars tried a softer one and went back ("Let's go back to the new rule original version before my suggested edit and roll with that"). → `storm-maps` branch, `make/look/RULE-gullies.md`
- The storm maps get a Forecast snow view, marked experimental: colored bands from each model's own points, spread by height and wind ("colored band overlays that are based on reasonable approximations"), updated with each run ("Yes ready this for the live storm maps and updated with each run"). → `pipeline/app_bands.py`. Live tonight, marked experimental, once the last checks pass ("Yes", project chat)
- PR 223 merged (decision card, "Raise it from January 1"): from January 1 to April 10, an Alta storm total 3 to 9 mornings out starts a tenth above the middle of Utah's two lines, though the whole-season test read "closed" and the months and the tenth were picked after it. Checked on January's charts Jan 23, kept or dropped Apr 30. Never stacked on a snow ratio of our own ("Make sure this stays coordinated with the other Utah ratio thread"). → `playbook/model-trust.md` "Alta's start, January to April", `pipeline/fam_total.py`, `research/PLAN.md` §22
- Overnight improvement loops, ended by one summary in the morning ("Run some hill climb loops on the relevant goals and metrics in our current threads and roadmap goals, anything we've talked about wanting to improve"); they may download what they need. Nothing from them merges without a yes. → 15-day chart: `research/PLAN.md` §25
- PR 225 merged (decision card, "Merge once tests pass"): the 15-day chart takes 10% off its snow at Alta, for every model. Not reopened before a new full winter (reopened the same night by Aybars: "we gotta go deeper here"; the snow ratio line above). → `pipeline/app_radar.py`, `research/PLAN.md` §23
- The two doubts about Alta's numbers, the chart's snow ratio and where our totals start from Utah's, are to be settled now, each with a test that ends in a change or closes it ("Either prove it and then we make an update or disprove it and let’s settle it"). → `research/PLAN.md` §23; the other is PR 223
- PR 221 merged (decision card, "Merge once tests pass"): the 15-day chart's European factors are set at the cell it reads, 3.05 at Alta and 1.25 at Jackson, over PLAN §21's 10% line. Its gap to Utah's own European is next ("Yeah that's a gap we need to figure out"). → `pipeline/app_radar.py`, `IMPROVE.md`
- The separate daily brief stops now, not Jan 2 or 3 (PR 222 merged on his decision card; 7:08 pm: "I think there's no reason to hold onto the daily brief for longer if the app pipeline is ready and prepped to take over . Today, I only looked at that anyway and all the info in the daily brief is better served for me in the app"). Dec 24's is the last; from the Dec 25 10 am update the two updates write the app only, the check reads the app's files, and a missed update is emailed (a missed 10 am only if the 1:10 pm check runs: `TODO.md`). The grading start (7 pm rule) is still asked on its own, Jan 3. Replaces "asked on Jan 2" in the lines below. → `pipeline/SCAN.md`, `pipeline/rules_check.py` `NO_BRIEF_FROM`
- The storm maps' trees have branches and snow, by kind and place, in place of cones ("I like it ... this is ready on my end pending smaller future feedback"). → branch `storm-maps`, `make/trees/`
- The storm maps show the finest ground each mountain's scan allows ("I want to role this out to every mountain in the highest detail we have available for that location"), drawn as an average midwinter ("For now, lets go mid-winter avg year"); run lines may be shifted up to about 50 feet off rock. Bare ground is kept apart from the snow for other snowpacks later. → branch `storm-maps`, `make/look/README.md`
- PR 220 merged (decision card, "Merge it"): the 15-day chart says how it did on six past winters in place of "low confidence past a week", and the updates name a day past day 8 only as the likeliest, never solid. → `research/backtest.md`, `pipeline/SCAN.md` "Next 15 days"
- Six winters of past ensembles downloaded to test the 15-day chart past day 8 (decision card, "Download six winters"); what a test pulls is kept small, with a way to rebuild it ("lets make sure we're not making things overly bloated"). → `research/PLAN.md` §21, `research-data` `ensembles/daily/`
- PR 219 merged (decision card, "Merge"): November 2020 in Utah joins the case library. → `cases/utah/`
- PR 218 merged (decision card, "Merge"): Thanksgiving 2019 at Jackson and February 2020 in Utah join the case library. → `cases/`
- PR 217 merged (decision card, "Merge once tests pass"): the 15-day chart shows every ensemble member: a dot each on a violin ("Option A, i agree with you"), the biggest clusters bolder and counted, the average off the dots and on the range below, a scale under each model, and every member's snow by day for the three models on the same dates ("to show the model differences as well"). That table uses six snow colors, not one hue ("kinda hard to tell apart visually 3 vs 6 and 12 vs 20+"), and labels its counts in place. A frame around days one model stands apart is out ("doesnt seem obvious without explanation"): the chart says "Snowier than the other models" over the column (numbers there were "still a little weird"). Side by side, a model's charts line up at both places ("A little blanks space is fine"). Turned down: columns alone, and a half violin ("its hard to tell how many members are kind of falling into the area"). → `app/app.js` `farOut()`
- Storm maps keep today's slope colors ("keep todays"); the version with hollows in place of the wind simulation stays off the page and is compared on ski days. → branch `storm-maps`, `make/RULE-13.md`
- The storm maps' Sun colors count the shade of the measured trees (decision card, "Yes, put it live"). Ski plans and flat-light advice don't use those trees: both failed tests fixed beforehand. → branch `storm-maps`, `make/RULE-12.md`
- The app gets its own version of the Utah Snow Ensemble's plume for Alta/Snowbird and Jackson, to day 15, on one scale ("maybe like our own version of that"), with snow totals at the Utah ratio. Turned down: shaded boxes with the odds of 18" (12" at Jackson) in three days: "too many steps removed", two cut-offs can't be compared, and "a usual three days in winter" says nothing to someone new to it. → `pipeline/app_radar.py`, `app/app.js` `farOut()` First drawn as a plume of 133 thin lines: turned down the same day ("extreme spaghetti"). Now each model's range as a bar with its likely and possible amounts, snow by day in boxes, and one line a model; every mark named where it is drawn, no legend to read. Also asked: a drop-down per ensemble with its members and average; days that add up to the total (so averages, not middles); "deterministic" by name; the run's time and date on every model; and each ensemble's trend over its last three runs. On top, a written read: what I think, the trends, what moves my confidence, what I'd dismiss (both daily updates write it, `SCAN.md` "Next 15 days"). The deterministic run pairs with the European ("they kinda pair together but the deterministic is just one, unique result"): a line in its key and an upright line through its bar, no row of its own. Each day also shows its snow ratio, with "dense" or "light" when it is well off Alta's usual 13 to 1 ("if we say usual we should specific what that is"), and bigger days are shaded harder. Every ensemble run behind it is saved for good ("shouldnt we save those?") → `pipeline/keep_runs.py --snow15`.
- Lodging and booking notes stay in the updates and briefs: "That's you talking to me about practical concerns that are relevant to me while chasing." The check that would have removed them (PR 215) is closed unmerged, old lines stay, and "Nothing personal" in the steps loosens to match. A companion's name still stays out of public files (Dec 23). → `pipeline/SCAN.md` "Nothing personal"
- Storm maps show wind as snow plumes on all eight maps, without the old lines (decision card, "Put them live"; "its the best we have so far"). Looks only, no plan or score changed. From 240 m below the top the snow shows no direction, because the simulated direction failed at three Jackson stations. → branch `storm-maps` 1975f78, `make/RULE-9.md`, `make/RULE-11.md`
- Storm maps draw laser-scan trees, real hourly light and 2023/2024 photos on all eight maps ("I definitely want the USGS laser points for all of the maps"). Looks only, no plan or score changed. → branch `storm-maps` f2c6728, `make/look/README.md`
- PR 214 merged (decision card, "Merge once tests pass"): the app's hour-by-hour short-range chart keeps its 60 hours, but draws those more than 24 h after the run began as pale outlines. → `app/app.js`
- PRs 198 and 213 merged (decision cards): the 4 am text reads COtrip for him, warnings only if specific to the setup, and from Jan 3 each update saves before it checks itself. Stopping the brief is still asked, on Jan 2. → `pipeline/SCAN-EARLY.md`, `pipeline/SCAN.md` Write step 7
- PR 212 merged (decision card, "Merge once tests pass"): once briefs stop, the app shows only the update's own words, and rows the scorer would refuse are named before the push. Neither stops the brief nor starts the 7 pm grading; each is still asked. → `pipeline/app_data.py`, `pipeline/preflight.py`, `pipeline/brief_check.py`
- PR 210 merged (decision card, "Merge once tests pass"): from Jan 3 the skipped-step check and the monthly tally read the app's own files in place of the brief. Stopping the brief itself is still asked, on Jan 2. → `pipeline/rules_check.py` `NO_BRIEF_FROM`, `pipeline/brief_check.py`
- PR 208 merged (decision card, "Merge once tests pass"). The app shows each model run about when WeatherBELL does ("If the goal is that I don't need to go on weatherbell, we need to see the newest models when they come out"), the European single run to hour 360 on every map of it, and names every run in z time ("12z 12/24"); the times a forecast is for stay Mountain. → `pipeline/new_runs.py`, `pipeline/app_maps.py` header, `app/app.js` `zrun()`
- Caveats only when they are about the setup at hand and not common knowledge; generic ones are left out ("There's always uncertainty? Cool. What about this particular setups uncertainty?"). → the app's map texts; the updates' steps: `pipeline/SCAN.md`
- PR 209 merged (decision card, "Yes, merge when tests pass"): under each storm total the app shows which days and nights the snow falls in, as shaded boxes; the range bar stays and is labelled "Storm total" ("understanding the time series of when snow is actually falling"; "I like this, I'm good to role with this format for now"). Claude's choices: the split comes from NBM's and the NWS grid's 6 h steps, 12 h blocks only; whole days from five days out or past four mornings. → `pipeline/day_split.py`
- PR 207 merged (decision card, "Merge once tests pass"): the scores and Aspen tables get a dated copy a day, a run that would shorten a score ledger is stopped, and a model run its source never posted no longer sets off the alarm. The limits (7 days without a model, 72 h without a copy, 28 h for SNOTEL readings) are Claude's. → `pipeline/keep_scores.py`, `pipeline/check_freshness.py`, `pipeline/README.md` "Data-branch guard"
- PR 206 merged (decision card, "Merge it"): road closures on the drive say how old they are, and one between Keystone and A-Basin shows.
- PR 201 merged (decision card, "Merge it"): the drive section's data. The 4 am COtrip reading comes with the GO-day page's own PR; the cameras are still untried in the dark or a storm.
- In what he reads, a model run is named by its z start ("12z 12/24"), never "this morning's run" or "the 5 pm run"; the times a forecast is for stay Mountain. → `pipeline/SCAN.md` "Rules for the writing"
- Warnings and uncertainty are said only when specific to the situation and not common knowledge for a "fairly experienced skier, storm chaser, and weather enthusiast who lacks formal education in the topic" ("There's always uncertainty? Cool. What about this particular setups uncertainty?"); generic "CYA stuff" is skipped. → `pipeline/SCAN.md` "Warnings"
- The drive section, the early check and the 5:15 pm update answer from COtrip's road reports and cameras, read in the browser on Aybars's PC (cameras: early check only), and never tell Aybars to check them ("Saying 'check it yourself' completely removes the purpose of this section and I'd sooner remove it then"). → `pipeline/road_now.py`, `pipeline/app_drive.py`, `pipeline/SCAN-EARLY.md` step 4
- Road snow on the passes is estimated from the road leading up to them and the forecast on the pass, not left unknown, but tested first ("I'd obviously prefer not to just guess"). Marked as estimated wherever it shows. → `pipeline/app_drive.py`, `research/drive_check.py`
- PR 205 merged (decision card, "Merge once tests pass"): a morning number that just keeps the three-model average no longer counts as our move off NBM, ahead of the Jan 10 count. How a row is judged to have left the average is Claude's choice. → `pipeline/score_forecasts.py` header, "Still on the average"
- Every resort where NBM, the NWS or either ensemble (European or American) shows 3" or more for a storm gets our own number, logged and graded, even on a SKIP (decision card, option "Yes, 3' or more"). What counts as a storm (mornings of 0.5"+ in a row), the seven mornings it looks ahead, when a row holds one, and that a logged window never shrinks are Claude's choices. → `pipeline/owed.py`, `pipeline/SCAN.md` "Owed a number"
- PRs 193, 195 and 197 merged (two cards). Northwest flow is an untested reason to go above NBM at Steamboat (past winters, mid-mountain: "not shown"), and briefs say so when they give it. December's low summit calls stay unexplained; the next test is Apr 30, or sooner if the locked 2024-25 summit record is shared. → `research/PLAN.md` §19, `research/backtest.md`
- Past RRFS snow with Utah's ratio gets tested against the resorts' reports, 0 to 24 and 24 to 48 hours out, beside HRRR and NBM: rules fixed, about 2 GB downloaded, scored once (his ask, Dec 24: "a good first answer that's based in enough data points to carry some weight. The proof, we can build over time"; decision card for PR 196, option "Merge and run it"). The private resort snow files on his PC may be used for it ("Proactively approving this"). → `research/PLAN.md` §20
- ~~A tool he starts by hand takes pictures of the snow stake cam pages on his own PC ("Ok setup an action to take a screenshot of those pages then. And I'll run it"). → `tools/stakes/`~~ Replaced the same evening by the one cams page (Dec 23, below).

## 2026-12-23
- The early check says, resort by resort, what is still to come after the reading ("With that early AM report/update, itll be important for me to know what our expectations are for snowfall after that read too. We got the current snowfall at the stakes, is it gonna continue? How much? etc. That helps when im trying to quickly make the final call while half awake and packing my bags. If im equal on abasin winter park and copper, seeing what the morning stakes are actually yield is often the decision factor.", 10:01 pm). Ours, to serve it: the 5:15 pm update reads the same stakes page before a GO. → `pipeline/SCAN-EARLY.md` "The message", `pipeline/SCAN.md` "The 5:15 pm update"
- The early check reads all the snow stakes off one page, his OpenSnow favorite cams, in the browser on his PC ("Rather than going to each resorts website, we can grab a single screenshot on this page https://opensnow.com/user/favorites/cams from my browser instance, and get all our snowstakes in one go", 9:46 pm). On automated reading of OpenSnow, permission as stated by Aybars, not checked by us: "I already have permission for this, which is why we've been able to pull expert reports so far for personal use reference purposes" (9:52 pm). → `pipeline/SCAN-EARLY.md` "The stake"
- The next morning's snow number starts from the average of NBM, HRRR and the Utah RRFS chart at Alta, Jackson, Steamboat, A-Basin and Copper, with NBM alone logged beside it (Aybars, 11:49 pm: "If the three way blend is our current best bet, why wouldn't we forecast with that and then compare moving forward?"). A trial: a start, not the final number; no average when a model is missing; two or more mornings out nothing changes. How it is worked out, and the bar to go back to NBM (20 storms), are Claude's, accepted Dec 24 on the decision card for PRs 199 and 202 (option "Merge both, start using it"). → `playbook/model-trust.md` "Tomorrow morning's number", `pipeline/three_way.py`, `TODO.md`
- Our snow number stands alone in the app, with no model marks under it ("don't overcook the graphics. This is too many things in one"); short range has its own place ("lives elsewhere and I do want to see it"). → `app/app.js` `shortRange()`
- The short-range table shows the next morning only, HRRR beside the average and range of Utah's RRFS ensemble, after Aybars questioned RRFS past 24 hours ("do we really care what they show out to saturday?"; "i want to make sure our first principles are sound"). → `pipeline/app_data.py` `short_morning()`
- The early check estimates snow stakes by eye off the cams ("You could view the ski areas snow stake and estimate visually"), experimental. It reads Copper, Snowbird and Jackson by itself ("This is personal use, use the Jackson cam", 8:04 pm); every other resort only from pictures he takes himself. → `pipeline/stake_cams.py`, `pipeline/SCAN-EARLY.md` "The stake"
- The ski-morning check runs at about 4 am, not 5:07 or 5:45 ("The early check run on ski days should honestly be at like 4am or something"), because bad roads come with the snow: "Out the door by like 515am if it's a proper snow day. Earlier if I'm chasing Aspen especially." GO days only ("it only needs to be for GO days since that is usually decided the night before and just confirmed in the morning (or decided for what resort since often times the CO resorts closest to Denver are dependent on just small differences)", PR 190, 8:03 pm). On editing the scheduled tasks' prompts by hand: he hasn't, and doesn't have time ("I don't have time") (both via the project chat, 7:01 pm). Our inference, not his words: don't ask him again, since `SCAN.md` already overrides the prompts. → `pipeline/SCAN-EARLY.md`
- PR 188 merged (card): the early check may switch resort from 3:00 am MT on; the scorecard sets that pick against the last call before 3:00 am. The graded call stays the last one before 5:00 am in Colorado. → `pipeline/score_forecasts.py` "The morning pick"
- PRs 174, 176 and 177 merged (card, "Merge all three"). With two written updates a day, the forecast standing at 7:00 pm MT the evening before is the one graded, each storm once; a missed update leaves the older forecast standing, so no late forecast is written for it. A ski-morning change of resort gets its own table. Off until the start (Jan 4) is set on his yes. Code tests never read files the daily runs rewrite; each run checks its own with `preflight.py`. → `pipeline/score_forecasts.py` "Standing forecast", "The morning pick"; `pipeline/README.md`
- The tested summit wind goes into the live app's storm maps for upcoming storms, experimental, while testing goes on ("continue pushing some energy and time into getting this right so it can be integrated into wind slope maps on the live app for upcoming storms on an experimental basis while we continue testing and iterating"). → branch `storm-maps`, `make/RULE-7.md`; `IMPROVE.md` "HRRR's mountain wind is better read on the highest ground nearby"
- Where wind data is thin the storm maps use reasonable heuristics instead of going blank, aiming for the best starting point ("applying reasonable heuristics here since perfect all encompassing data doesn't exist, tho we're attempting to build the best and most precise starting point possible"). How that looks on the maps is Claude's proposal, told to him the same day. → `IMPROVE.md` "The storm maps can know the wind's side"
- Wind measured on top of the mountains is saved and set aside for the storm maps, along with any other data that would make them better ("make it happen and ensure that data is earmarked for this purpose. Any other data we would need as well"): station wind on and near their tops, the resorts' live wind sensors and lift status. Saved only; nothing is scored or shown. → branch `summit-wind`, `pipeline/summit_wind.py`
- On the wind and sun maps, run ratings are separate buttons that combine, blue/black shows only where a resort uses it, and blues are listed at every mountain with which are groomed ("it could be helpful for someone like [a companion] who still skis a lot of blues"). → branch `storm-maps`
- A "live trip" is a Tier 1 or 2 trip 3 days out or less whose draft call is GO or WATCH, or is a SKIP whose range of snow still to come reaches a trip's inches at its top. It gets the avalanche and road lines and, at 2 to 3 days out, one blind second forecast; any other SKIP, or a window he ruled out, gets none (Claude's proposal; accepted by merging the PR that added this line). → `pipeline/SCAN.md` "Draft call and live trips"
- The wind and sun maps go into the web app now as an experimental version, labelled not tested, with the independent review alongside while ski days are collected ("I am inclined to review now and put in a experimental version of it while we collect data"); runs on them show trail ratings, including Jackson's blue/black and Colorado's EX. Day and wind are picked by hand until hourly summit wind is in. Replaces "no part of a brief or the app" for the app only; briefs still leave them out. → branch `storm-maps`, `IMPROVE.md` "Wind-loading maps"
- The app opens with no signal from the last forecast the phone saved, and says from when it is (Aybars, PR 170: "do a final independent check and then merge it"). → `app/sw.js`
- On Ski days a dry stretch reads "Dry" or "None", not zeros, and the snow columns go away when it is dry everywhere; the Outlook title always says something about the weather (Aybars, app feedback, Dec 23). → `app/app.js`
- The app replaces the daily brief: our words, snow numbers and calls are written twice a day (about 10 am and 5:15 pm MT), plus a short 5 am check on days a GO or WATCH covers; model numbers refresh hourly without Claude; earlier updates and what changed can be seen in the app. Both formats run ~~Dec 27~~ (start: the pilot line below) to Jan 2 and the brief stops Jan 3 with his yes (decision card, "Two written updates a day"). Replaces the evening-only plan of Dec 22 and its separate trial week. → plan: https://claude.ai/artifact/LGDZ9WtnygXGxsBWwJh8KJ
- The app opens on how the West looks, in a sentence or two, with the map beside it: no "no call changed" headline and no "This afternoon" numbers. The day-to-day conditions (next ski day, flat light, good and bad days) have their own tab, Ski days. Long range and each state open with a short written takeaway (Aybars, app feedback, Dec 23). → `app/app.js`, `live/overview.md`
- The scan writes those words by new steps, and the afternoon update's "word salad" becomes one bold sentence and short bullets (same feedback). → `pipeline/SCAN.md` "The web app's overview", "The update"
- He wants a general guide to which areas of each mountain ski deeper or softer for a storm's wind, even though the check against measured snow was mixed ("a general idea of what areas of each mountain might ski 'deeper' or 'softer' than others would likely still be helpful"). ~~It is a private map page for now, no part of a brief or the app.~~ (app: see the line above) → `IMPROVE.md` "Wind-loading maps"
- PR 164 merged (evening grading rule, missed-run alert, page note; all off until a switch date is set). At the merge Aybars questioned two of its choices ("Why wouldnt we want to backfill a missing evening? And why wouldnt we grade a resort that changed?"); Claude proposed, for a follow-up PR before the switch: a missed evening gets a full forecast the next morning, marked late and scored apart; a 5 am change of resort gets its own score against the evening pick, never mixed into the evening calls.
- The fall reading of RRFS and HRRR water is merged, and the same check runs on winter days (Dec 12 to Jan 1) on Jan 2 (decision card for PR 168, option "Merge, recheck January 2"). → `research/backtest.md` "RRFS and HRRR water this fall", `TODO.md`
- The app is only published if every tab opens without a script error; otherwise the last good page stays up (card for PR 167, "Merge it"). → `pipeline/app_open.py`
- The draft steps for the evening write-up, the 5 am check and the quiet morning log are merged (card for PR 163, "Merge it"). Not in force: the trial week needs PR 164 merged and his yes, and the switch another. → `pipeline/SCAN-EVENING.md`
- The rules for reading the fall's RRFS and HRRR runs at Copper, A-Basin and Winter Park against snow gauges are fixed, and the fall gets read once under them before Jan 3 (decision card for PR 161, option "Merge, then grade the fall"). → `research/PLAN.md` §18
- The app reads flat light hour by hour from HRRR's direct sun, for the day or two it covers, instead of guessing from cloud and snow (card for PR 162, "Merge it"). → `pipeline/app_light.py`, `research/light_check.py`
- When ECMWF and GEFS are far apart 3 to 8 days out, the brief shows both and starts the most likely at the middle, never at GEFS alone; in Colorado the middle is rounded to ECMWF's side (drafted on the card for PR 149, option "Merge and draft the rule"; merged on his yes, PR 150). → `playbook/model-trust.md` "ECMWF and GEFS far apart"
- The Alta big-day warning is logged daily and not shown in briefs for now; scored by Apr 30 2027, or sooner at 20 warned rows, before it can earn a place (card for PR 157, "Merge and log it quietly"). Replaces the "shown at Alta" part of the line below. → `TODO.md`, `research/backtest.md` "Do the ensembles warn of big days?" item 7
- The ensemble chart reader learns to read a partly covered line ("def want you to teach the reader to see the partly covered line/lines"). For the brief's family totals only; whether the scorer uses it is a separate question. → `pipeline/utah_fam_read.py` header "COVERED LINES"
- The big-day test is merged (PR 155) and its warning gets built: ~~shown at Alta only, 1 to 2 days out, logged silently elsewhere~~, moving no number; asked again before it goes live (card, "Merge and build the warning"). → `research/backtest.md` "Do the ensembles warn of big days?"
- The two written updates start as a pilot as soon as PR 179 is merged ("piloting this ASAP, starting whenever the merge is done"), not on Dec 27: the first is the next scheduled one after the merge, planned for 5:15 pm on Dec 23. The brief still comes beside them through Jan 2, and stopping it is still asked Jan 3. → `pipeline/SCAN.md`
- No companion's name in any public file: the current rules, notes and briefs say "with company" or "[a companion]"; past versions on GitHub stay, and his travel windows stay because the daily runs read them (decision card, option "Take her name out"). `PROJECT_INSTRUCTIONS.md` differs from the pasted Project text in those words only, on purpose: nothing to paste. → `pipeline/SCAN.md` "Nothing personal"

## 2026-12-22
- Download RRFS and HRRR at Copper, A-Basin and Winter Park for runs of Oct 1 to Dec 10, with no grades until the rules for reading them are set (decision card "Run one big download overnight...?", option "Run it tonight"). → `runs-2026-27` `rrfs/`
- Merge the app's next round (PR 160; decision card, "Merge it"): it opens on the next ski day, with good and bad days, avalanche danger, weather alerts on the drives, and a form that files his ski-day answers through GitHub. → `pipeline/app_days.py`, `pipeline/log_answer.py`
- Merge the web app (PR 134; decision card, option "Merge it"): it rebuilds hourly, and goes on a public page, hidden from search engines, once GitHub Pages is switched on.
- The web app gets a total snow map by the Kuchera ratio "too", and the University of Utah's snow ratio if it can be had (it can, published 2025), with "the same number of runs as the other map". Built from the European high-resolution run, one run and not our call; the Utah ratio shows first because it missed by less at western mountains, that order being Claude's choice.
- The web app is to replace the daily brief as "my primary touch point", written up in full once a day in the evening, with a short 5 am check on days a GO or WATCH covers (decision card, option "Evening, plus 5 am on ski days"). The morning brief stays as it is until a trial week is done and he switches, about Jan 3. → `TODO.md` "Evening edition"
- 6"+ totals first due 4 to 9 report mornings out start at the wider range past storms needed, with the likely band and odds beside it (decision card for PR 154, option "Merge and start using it"). → `playbook/model-trust.md` "Ranges widen with distance"
- Merge the range test and draft wider snow ranges for storms a week out (decision card for PR 151, option "Merge and draft the rule"). The draft comes to him before any brief changes. → `playbook/model-trust.md` "Ranges widen with distance", `research/backtest.md` "How wide should a range be"
- The scorecard shows how many mornings had snow (1"+ reported) beside each RRFS and HRRR grade at the three resorts (decision card for PR 158, option "Merge it"). → `pipeline/score_forecasts.py` header "RRFS and HRRR at the resort"
- PR 156 merged, and the RRFS and HRRR runs since Dec 11 were read again at the three resorts, about 5 GB (decision card for PR 156, option "Merge and add runs since Dec 11"). → `runs-2026-27` `rrfs/`
- RRFS and HRRR are saved and scored at Copper, Arapahoe Basin and Winter Park themselves, beside the plume sites 6 to 8 km off (decision card "Which of these should I start tonight?", option "Your hills and big days"; this is the "your hills" half). → `pipeline/rrfs_save.py` header "RESORT POINTS", `pipeline/score_forecasts.py` header "RRFS and HRRR at the resort"
- Test how wide a brief's snow ranges should be, on past winters (ECMWF and GEFS) and, for this winter, on the Utah Snow Ensemble ("Should we also include the Utah Snow Ensemble in that?"; "Okay, yeah, I want to do that"). → `research/PLAN.md` §16; read in `research/backtest.md`, "How wide should a range be"
- Save the Utah snow charts from before Dec 12 that the university still holds, about 215 MB (decision card, option "Save them"). → `runs-2026-27` `utah/`
- The day-trip grade stays 6"+ in the report's 24 hours, "a generally agreed upon way to understand how much it snowed". Snow since the lifts closed matters too, because it is most of what a morning skier rides: show it beside the 24 h amount in the brief and the web app. No weighting between the two yet ("I'm not really prepared to give a specific percentage"), so no combined score until Aybars sets one. → `pipeline/SCAN.md` "Snow after the lifts close, in the brief"; `IMPROVE.md`, "The 6" grade counts yesterday's lift-hours snow"
- Test the last two Alta wind claims, A2 and A4 ("approved to start work"). → `research/PLAN.md` §15; read in `research/backtest.md`, "Two more Alta flow claims"
- Merge the ECMWF against GEFS rules and run the 11 GB download (decision card on PR 146, option "Merge and download"). Supersedes, for this test, "GEFS members are not pulled" (Dec 15): a point-readable archive now exists. → `research/PLAN.md` §14
- Test ECMWF against GEFS on past storms, alongside the Alta wind test; the size of the download comes to him first (decision card "Which job should I start alongside the Alta wind test?", option "Test ECMWF against GEFS"). → `research/PLAN.md` §14
- Snowmass is a day-trip pick only when it is going to be really good: "not worth the drive unless its going to be *really* good. That's a long day trip." "Really good" = 10" or more expected on that morning's report (his pick, Dec 22). → `playbook/chase-rules.md` "Snowmass day trips"
- A day-trip GO may rest on snow that falls while the lifts run, called a "storm day", with the brief saying the morning report will read low ("Yes, this is allowed, understanding the timing is important for me, though"). Leaving at noon is "fairly typical for a weekday ski" for him, so the timing is given before and after noon (Claude's way of doing it). → `playbook/chase-rules.md` "Storm days"
- GEFS and ECMWF rows read from the Utah snow charts count only if that resort's chart is shown to have been up by 10:00 MT on the issue date, as for the Alta text rows (Claude's proposal; "got it. Merge it", PR 141). → `pipeline/score_forecasts.py` header, "Utah Snow Ensemble family means"
- The daily scan's instructions are split now, not at the January review: the steps stay in `pipeline/SCAN.md`, the reasons and history move to a file the scan doesn't read, and no step changes (decision card "Split the daily scan's instructions next, so it skips fewer steps?", option "Start now"). → `pipeline/SCAN.md`, `pipeline/SCAN-NOTES.md`
- If an evening update changes only the snow, the storm's water is still graded, on the last water number logged before the storm (decision card, "Yes, use the last water number"). → `pipeline/score_forecasts.py` header, "Water final call"
- NBM's water jump at 36 hours is kept out of the brief and anything used for storm prediction or trip planning, now rather than after the Jan 10 review ("let's just make sure that that doesn't hit the brief or anything that I might use for storm prediction or trip planning"). Claude's way of doing it: NBM water is shown only within 36 h of its run; snow is unchanged. → `pipeline/fetch_nbm.py` header, `pipeline/SCAN.md`
- Third look at the web app: rain and snow easier to see, room around Jackson, forecast hours instead of days and just the time a map is valid for, same-size resort dots, questions he can act on after reading instead of a dead callout, better-looking base maps with "some options" to pick from, and an audit that the data "is accurate for all of this". The AI against physics comparison stays ("really excellent"). → `app/`, `pipeline/app_maps.py`
- Fourth look at the web app: cleaner rain and snow on the storm track, sleet and freezing rain on it too, and smoother play; the state snow maps in the Highpoint picture's colors "one-to-one", with most steps from a trace to 6"; inches as the big number in the odds boxes; every map and chart says what it shows and in what units. "Getting pretty close", so nothing drastic. → `app/`, `pipeline/app_maps.py`
- Web app maps: charcoal ground for the storm track and the snow maps, the other looks and their switch go; each map also offers "the past 2 model runs", and the bar on top names the model. → `app/`, `pipeline/app_maps.py` (runs/)
- Second look at the web app: one resort per row on a scale fitted to the storm, a trend arrow with its strength instead of the list of past calls, "0" or "TR–1"" instead of a dash, Snowbird, Solitude, Brighton and Snowbasin on the Utah map, and a broader, casual opening paragraph. The European AI ensemble goes beside the regular one with written commentary on "the differences" and "their implications" ("Either way, I'd like you to include it"). → `app/`, `live/overview.md`, `pipeline/SCAN.md` "The web app's overview"
- The web app gets the European single-run storm map he opens most on WeatherBELL (6 h rain and snow, sea-level pressure, thickness), "really helpful just for a general storm track perspective" and "the main thing that might be missing". → `pipeline/app_maps.py` `track`, `app/maps.js` `drawTrack`
- An interactive web version of the brief gets built: long-range outlook with the European model's flow, and detail by state (Colorado's resorts; Alta/Snowbird; Jackson, with Targhee kept small because he is "really unlikely to ski there"), so the finer details he now gets from WeatherModels and OpenSnow are in one place. Most of it is stood up first, then one review, "so that we don't get bogged down in doing 1 million PRs". → `app/`, `pipeline/README.md` "Forecast web app"
- A forecast cold northwest day at Alta (280 to 340 deg, -10 C or colder at 700 mb) may be named in briefs as a reason to go above NBM, with no multiplier, and the forecast wind is logged beside NBM's call before the snow falls (decision card, "Merge, use it, and log it"). No change for the southwest Alta or west Jackson claims. → `playbook/model-trust.md` "Cold NW flow, Little Cottonwood", `research/PLAN.md` §12
- Test the four flow-pattern claims (Alta cold northwest, Alta southwest, Jackson west, Winter Park northwest) against past storms first; more of the claims later ("let's test the 4, and then we can come back to more of the claims"; decision card, "Test the four"). → `research/PLAN.md` §12, `research/backtest.md` "Four flow claims"
- Alta's measured nights (4 pm to 4 am board) may be read on two winters, an exception to the three-season rule, because the data is so much better there; go to three if two prove statistically too thin. The email asking Jim Steenburgh for the later winters goes on the back burner if Claude thinks that fits. → `research/PLAN.md` §10, "Measured nights at Alta"
- Tables worked out from the private resort files (averages, percentiles, hit flags) are published as they are, with nothing withheld or rounded for privacy: getting back to the original numbers is too many steps removed to matter. The raw files in `private/` still stay out of the repo. Withholding taken back out of PR 131, PR 132 closed. → `pipeline/hrrr_score.py`, `research-data`, `replay-data`
- The night-before short-range test gets a storm-nights version: nights with snow forecast before 5 pm, the daytime snow estimated from models and added to every member alike (his question: "Wouldn't we also want to test with snow falling at 5pm? Why wouldn't we?"). Design first; not yet run. → `research/PLAN.md` §10, "Storm nights"
- The storm-rarity table with percentile marks is published, exact numbers, no rounding ("Merge, rerun and publish", Dec 21; on reading back single days from it: "The privacy really doesn't matter here… I don't want to change anything that we're doing in relation to it", Dec 22). The daily resort rows themselves stay in `private/`. → `research-data` `rarity/`, `pipeline/RARITY.md` §5
- Copper's own overnight snow (since the lifts closed) is logged each morning, from Dec 15 on (PR 130 merged on Aybars's yes). → `pipeline/obs.json`, `pipeline/SCAN.md`
- Same-time NBM pull accepted, four seasons, 2022-23 to 2025-26: NBM's 1 h snowfall from the 00z, 12z and 18z runs to f024 at the resort points (decision cards: "Merge, and pull same-time NBM", then "Four seasons (2022-23 on)"). Dispatched Dec 22 after PR 122's review. → `research/PLAN.md` §10 ("The same-time rerun"), `pipeline/blend_archive_fetch.py`
- Scoring the Utah RRFS ensemble is a high priority, to see if it helps our forecast. → `research/PLAN.md` §11; its rules (PR 118) and build (PR 123) merged on Aybars's yes.
- The Jan 10 review gets a "did our move away from NBM land closer?" count: our counted snow rows with an NBM number are split into moved (our most likely differs from NBM's by 1" or more and by 20% or more) and stayed; moved rows are counted closer than NBM, farther or tied. Counts only until 20 moved rows; no rate before (decision card, "Yes, add it as drafted"). → `pipeline/score_forecasts.py` header "Moved away from NBM", `TODO.md` (Jan 10)
- A Utah Snow Ensemble run counts for Alta only if it is shown to have been posted by 10:00 MT on the issue date; if not shown, the pair is dropped, never replaced by an older run (Claude's proposal; decision card "Merge PR 116, so Utah ensemble runs count only if posted by 10 am?", option "Merge PR 116", Dec 21 evening MT). → `pipeline/score_forecasts.py` header "Posting check"

## 2026-12-21
- He does not paste Project instructions; Claude makes changes take effect itself ("Bro you gotta implement this yourself, please figure it out"). The forecasting chats now read them from the repo (Claude's design). → `playbook/decide.md` first line, `PROJECT_INSTRUCTIONS.md`, `CLAUDE.md` "One home per fact"
- Before he is asked to merge a change, it is run on a real recent case and he is told what happened, every time ("Shouldn't we try it as a retest on today's brief to verify everything is working?"; "That's the type of shit I need us to be doing proactively every time"). → `pipeline/REVIEW.md` "Which review a PR gets"
- Six changes to the daily brief ("All six", decision card "Which daily brief changes should I make?"): a single-morning number for day trips, scored apart; the backtest's NBM
  result and the "three biggest days" line in the steps, as context with no correction; a check for skipped steps before the
  commit; best and avoid days every day; each call's reasoning once, no question asked a third time, "NBM" for "the Blend",
  an avalanche line at every Tier 3 GO; matching Project instructions. Briefs are not shortened. → `pipeline/SCAN.md` Write, `pipeline/brief_check.py`,
  `pipeline/score_forecasts.py` header "Single-morning calls", `playbook/model-trust.md`, `PROJECT_INSTRUCTIONS.md`
- NBM is also still read at the plume sites of Copper, Arapahoe Basin and Winter Park, for checking its water against the SNOTEL gauges only; the resort read stays the forecast number ("Merge but we should also probably keep the gauge at least for a parallel verification point", 9:47 pm MT). → `pipeline/fetch_nbm.py`, `pipeline/score_forecasts.py` header "Gauge check"
- NBM and NWS point forecasts for Copper, Arapahoe Basin and Winter Park are read at the resort, not at the plume sites 6 to 8 km away ("Def fix the nvm forecast points from copper Abasin and winter park"). → `pipeline/flow.json`, `pipeline/fetch_nbm.py`, `pipeline/fetch_nws.py`
- The daily brief and the afternoon update get a picture of our own forecast: one full-width range bar per resort with the 6"/12"/18"/24" odds under it and its trend, to show "upside potential" vs bust risk at a glance. It replaces the "D on top, C below" card pick the same day (the week grid shaded by 6"+ odds told him too little). → `pipeline/brief_visual.py`, `pipeline/SCAN.md` Write and Afternoon
- In that picture our own forecast comes first; a model chart waits, short range first, then the Utah Snow Ensemble ("just mark down what we would need"). → dropped Dec 23: the app is to replace the brief (stopping it is asked Jan 3), and in the app short range has its own table; the Utah Snow Ensemble and NBM stay in "Same mornings, every model"
- The picture shows no GO, WATCH or SKIP ("this chart doesn't need to be all things for all people"); its trend sits under each bar with the look each point came from, and every resort names its snow stake and rough height. → `pipeline/brief_visual.py`, `pipeline/obs.json` `stake`
- The brief's picture serves him first and goes deeper than a usual forecast graphic, but a casual reader should get the main idea in a minute or two; change it for that only where the case is strong. → `pipeline/brief_visual.py`
- "When it falls" goes in the picture for day trips: about how much before first chair (from 4 pm), while the lifts run (9 am to 4 pm) and after close; rough and ungraded is fine "as long as it's still based on some decent reasoning", so each split names its evidence. → `live/timing.csv` header, `pipeline/SCAN.md` "When it falls"
- When the evening update changes a forecast, the scorecard grades the morning number; the evening change is shown apart, in its own table (decision card "Grade the morning number when the evening update changes a forecast", option "Yes, merge once tests pass"; PR 107). → `pipeline/score_forecasts.py` header "Same-day revisions"
- The `nws` rows issued Dec 18-21, summed from overlapping text periods and so reading high, are rebuilt from the grids stored by each brief's issue time ("if there are areas where the NWS grid is high and we have like 30 rows logged that are reflecting that, we should go back and fix those ... make sure that ... we have retroactive good data too, because that helps us train in the future ... a background of training data to train on that is reliable"). The rebuilt rows count, marked and shown apart (Claude's proposal; Aybars chose "Merge PR 110 and score them", Dec 21); the originals stay logged and uncounted. Supersedes PR 105's choice not to rebuild. → `pipeline/score_forecasts.py` header "Expert and outside-model rows" (Start), `pipeline/nws_rows.py` header
- The brief's check-in also names a 6"+ Colorado morning that had no GO or WATCH, in the same single line with no extra question; extends "Default is fine" (decision card "Merge PR 101", option "Merge once tidied"). → `pipeline/SCAN.md` Write step 3
- New PRs get internal review only (Mode C, a Claude reviewer on a different model from the author) for 48 hours from Dec 21 3:49 pm MT ("I want to work with internal review only for the next 48 hours"). → `pipeline/REVIEW.md` Mode C
- PR 99 (storm rarity percentiles) is reviewed internally (Mode C, a Claude reviewer on a different model from the author), not by ChatGPT (decision card "Who should review PR 99"); this PR only. → `pipeline/REVIEW.md` Mode C
- PR 97 gets one more Claude revision for the "unknown" missed-day state and then merges (decision card "Add the one-line 'unknown' fix to PR 97, then merge it?"); this PR only. → `pipeline/score_forecasts.py` header "Decision log"
- Decision log, how his answer is collected: the default stands, the next brief asks one line per GO/WATCH day, at most twice, and the reply is logged ("Default is fine"; PR 97 question 1). → `pipeline/score_forecasts.py` header "Decision log"
- Decision log, which resorts are graded: every resort a call names, against the 6" bar, whether he went or not, with the ones he skied weighed more ("Each of them, regardless of whether I go, but ones I go to get weighed more"; PR 97 question 2). "Weighed more" is made concrete without numeric weights: the resort he skied gives the call's headline grade (else the first named), and headline and all-resorts grades are counted apart, never pooled. → `pipeline/score_forecasts.py` header "Decision log"
- Decision log, which snow counts: the morning report comes first ("Priority is snow on the morning report"), and snow that falls during the ski day also counts ("snow that falls during the day is fine too"; PR 97 question 3): a primary grade on morning D's report and a secondary "with in-day snow" grade (D plus D+1's report, an upper bound) beside it, never in its place. → `pipeline/score_forecasts.py` header "Decision log"
- PR 96 (brief band and odds from `band_score.py`) is reviewed internally (Mode C, a Claude reviewer on a different model from the author), not by ChatGPT (decision card "Who should review PR 96"); this PR only. → `pipeline/REVIEW.md` Mode C
- The brief's likely band and odds come from `band_score.py`, not hand math (decision card "Odds by code, then decision log", after a step-back ranking). → `pipeline/SCAN.md` Write, `pipeline/band_score.py`
- Jackson shadow, the bar for "about 20 live cases": 20 counted issue-day rows (roughly 8 storms, about one season), "holds" is T at or below 0 as a point estimate with its interval printed, and a pass only lets the card be proposed to him; a fail closes the test (PR 95 merged on "yes, proceed as outlined"). → `pipeline/score_forecasts.py` header "Jackson Hole headline shadow"
- The Jackson shadow-line PR (it edits `pipeline/SCAN.md` and the scorer) is reviewed internally (Mode C, a Claude reviewer on a different model from the author), not by ChatGPT ("internal reviewer again pls"), after being told the default for a live-system change is ChatGPT; this PR only. PR 94 (the S1 reading) merged ("merge"). → `pipeline/REVIEW.md` Mode C
- Jackson Hole's S1 result is logged as a shadow number first, not adopted as a card ("I pick this one, agree with rec"): on mornings when the 06z NBM gives 6 to under 12" for Jackson's report mornings two and three days out, the brief shows 1.55 × that for the resort headline on one labelled line, the row is scored beside raw NBM, and the rule "is adopted only if it holds on about 20 live cases" (the option he picked; the reading rule that makes this exact, at 20 counted rows, is in the scorer's header); a live-pipeline build-hold exception, one small build with a full review. → `pipeline/score_forecasts.py` header "Jackson Hole headline shadow", `pipeline/SCAN.md` Write step 1, `pipeline/jackson_shadow.py`
- PR 93 (S1 code) merged and the correction test run on the PC ("yes merge and test"); its aggregate tables published to `replay-data` `bigday/` and the reading written by one analyst with an internal (Mode C) review ("yes those next steps sound good"). No rule card is adopted by this. → `research/backtest.md` "Big-day under-call", step 2
- The big-day reading is merged (PR 92, "yes") and the correction test (S1) is built next; its code PR also gets an internal review (Mode C, a Claude reviewer on a different model), not ChatGPT ("yeah do this one internal too"); this PR only. → `research/PLAN.md` §9 step 2, `pipeline/REVIEW.md` Mode C
- The reading of the big-day diagnosis gets an internal review (a Claude reviewer on a different model, Mode C), not ChatGPT ("Send this to an internal reviewer instead, im not sure this needs chat"); this PR only. Also Dec 21: PR 91 merged and its aggregate tables published to `replay-data` `bigday/` ("1. Merge 2. publish"). → `pipeline/REVIEW.md` Mode C, `research/backtest.md` "Big-day under-call"
- Likely band and odds graded on logged rows (PR 85, "Merge"): the band stays as it is; the odds are not retuned on replay rows; the live rows are graded at the first scorecard reading and any odds change is decided there. → `research/backtest.md` "Likely band and odds, graded", `TODO.md` B
- The daily scan adds a dated verify line to `TODO.md` whenever it opens or names a call ("Yes, add the follow up checks"). → `pipeline/SCAN.md`
- Correcting the big-day under-call is a priority, not to be buried ("Correcting the big day under call is def a priority tho, so let's not bury that one too far"). Placing it first in `TODO.md` "Next working session" is Claude's reading of that, not his words. → `TODO.md` "Next working session"
- The big-day under-call design is merged (PR 90; Aybars: "yes continue"): condition on the forecast, a counts-only shape check, then a diagnosis with outcomes named in advance. → `research/PLAN.md` §9

## 2026-12-20
- Replay batch 2 read "no better than NBM" (PR 83): the combining formula's number is dropped and it is not logged live as a shadow row; any future replay batch first runs the leak form on 10 packets and stops if more than a quarter are recognized or in-sample (decision card "Merge PR 83", option "Merge, no shadow row, pre-check"). → `research/backtest.md` "Replay (blind, batch 2)", `TODO.md` item F
- Replay batch 2 draw: Utah takes 3 picks from 2023-24, not 4 (only 3 fit 5 days apart); the floor is "at least 4 from 2023-24, or as many as fit 5 days apart", on the PR 81 reviewer's recommendation (decision card "Merge PRs 80 and 81, with Utah taking 3"). → `research/PLAN.md` §7 "Batch 2", Draw
- Combining formula (PR 76 design): pull six seasons of NBM snowfall forecasts for the fit ("probably a good idea to pull the NBM snowfall numbers"); no fixed odds of 6"+ makes a Colorado day a GO, the brief gives the odds and the day is judged in context ("6 to 8 inches on a boilerplate crust skis very differently than 6 to 8 inches on a soft base"); Jackson Hole and Steamboat are fitted to the resort headline for now, not Rendezvous Bowl or the summit stake ("that's fine"). Said the evening of Dec 19 MT. → `research/PLAN.md` §8
- If batch 2 reads "not decided", log the combining formula live as a scored model row beside the brief, changing no number in the brief ("2. Yes then"; the evening of Dec 19 MT). → `research/PLAN.md` §7 "Batch 2", result 3
- Brief snow amounts add a likely band (even chance, ~25th–75th) and the odds of 6", 12" and 18"+, both derived from the logged range and most likely by a fixed rule; the 80% range stays (decision card "How should the brief show snow ranges"). Making forecasts more accurate, so ranges narrow honestly, is a high priority ("very important to me"). → `playbook/method.md` §4, `pipeline/SCAN.md` writing rules
- Rarity PR 77: one extra (third) revision round allowed before the first real run. → `pipeline/RARITY.md` §5
- ~~Rarity cycles: a storm day is 3"+ (not 1"); a cycle's total includes every report in it; publish only if rare cycles' median length is 10 days or less at every resort.~~ (superseded Dec 20: fixed windows, below) → `pipeline/RARITY.md` §5
- Rarity: rank resort-reported snow in fixed 3-, 5- and 7-day windows, one per storm (climo lane's rule), instead of cycles; a forecast is ranked against the window of its length. → `pipeline/RARITY.md` §5

## 2026-12-19
- Build the resort-snow cycle rarity table now (`pipeline/RARITY.md` §5; "yes, let's build it"). → `TODO.md`
- Park the pooled test for share cells (re-read proposal 2) unless it would materially improve performance. → `TODO.md` C
- Drop the gauge-step question (research item 4): the gauge-dependent verdicts stay "depends on the gauge step", neither a finding nor a clean bill. → `research/backtest.md`, `TODO.md`
- IMPROVE.md has no fixed item cap; prune stale lines instead. Merged PR branches may be deleted (permanent data branches never). → `IMPROVE.md`

## 2026-12-18
- One Claude session revises a PR at a time: the `sc-revising` label is the lock, checked and set before any revision, removed after the reply (proposed in IMPROVE.md after PR 69; "Yeah, go for it"). → `pipeline/REVIEW.md` Mode B "One reviser at a time"
- The Feb 12–21 SLC trip does not use the Tier 1 (with company) budget; it would count only if a very good stretch makes them extend it (TBD). → `live/season-2026-27.md` "Chases used"
- Season travel windows: away Jan 22–31 (no out-of-state chase Jan 20 – Feb 2, Colorado fine in the 2-day margins; still report storms); Feb 12–21 friend's SLC trip, Aybars joins ~4–5 days picked by the forecast (storm cycle first, else pleasant days); everything else open, depending on plans. Notice: solo 2–3 days (on radar earlier), with company 4–5+. ~40–50 ski days, not a constraint. → `live/season-2026-27.md` "Available windows"
- Season-by-season check, cells of storm events (lead time): a season counts when its events cover 10+ gauge-days from 3+ storm blocks and it holds at least 5 events (proposal 1 of the season-by-season re-read, PR 52; chosen on a decision card). → `ROADMAP.md` §3, `research/backtest.md` "Season-by-season re-read"
- Grade the Utah Snow Ensemble's GEFS and ECMWF family means, read by pixel from the plume images, beside the NBM and the pooled row (decision card "Read the plume images"), at the seven plume sites, not Alta only (Aybars, Dec 18, on PR 69: Alta, Jackson's Rendezvous Bowl, Steamboat, Winter Park, A-Basin, Copper, Snowmass); every line labelled "pixel reading, unverified". → `pipeline/utah_fam_read.py`, `pipeline/score_forecasts.py` header "Utah Snow Ensemble family means"

## 2026-12-17
- Score the experts (OpenSnow, NWS, Jim, Seth) against the resort reports like our own rows, and track OpenSnow's per-resort model numbers as a model next to NBM ("Yes, and yes"). → `pipeline/SCAN.md` Write step 4 "Expert rows", `pipeline/score_forecasts.py`
- Findings reach the playbook on a regular schedule run by the project, not by Aybars noticing them: a monthly job checks the scorecard, the blind replay and the backtest against the evidence bar by code, and proposes rule changes in one PR reviewed like code; between runs each verified storm adds its lessons to a queue ("We need some type of system for findings to reach rules for real on a regular basis that is coordinated by the project, not just me"; "approved on those two asks"). Rule changes merge only on his yes. → `pipeline/REVIEW.md` "Monthly rules run", `ROADMAP.md` §2
- Score the University of Utah Snow Ensemble on the scorecard, Alta first (its text numbers; the other eight sites are pictures only), beside the NBM with the PR 51 slices, after asking what it costs. Approved by merging this PR. → `pipeline/score_forecasts.py` header "Utah Snow Ensemble rows", `pipeline/keep_runs.py`
- Keep what the experts said: every expert post the scan reads gets rows in `live/experts.csv` (our summary, the numbers as stated, the link); NWS text is saved whole on the `experts` branch; paid and social posts never in full ("Why aren't we saving any aspect of the expert write-ups? ... at least the NWS stuff, as well as Seth and Jim, and then snippets of OpenSnow as relevant"). Scoring them still waits on the expert-rows yes. Approved by merging this PR. → `pipeline/SCAN.md` "Expert log"
- Blind-replay our forecasting method on past dates with the inputs we have stored ("why can't we do some form of blind backtesting ... at least for what we do have, we can get something"); every forecast carries a method version (playbook + AI model). → `research/PLAN.md` §7
- Roadmap: a sequenced "Where we are and what's next" section in the agreed order (record first, rarity in the brief before the first real Tier 1–2 signal, experts beside us, finish the in-flight research by Jan 3–10, research month ends ~Jan 15, then let the record build); budget, the one-computer dependency and public personal details are back-burnered. Approved by merging this PR. → `ROADMAP.md` §6
- A quiet day is not a short brief: it still covers the synoptic setup, the long range and the experts' take on it, and which days ski best or are worth avoiding ("just because there's nothing to chase doesn't mean it's a 5-liner"). → `pipeline/SCAN.md` §3.1, CLAUDE.md
- No fixed trip bar: when a storm comes up, the brief gives the cycle's rarity percentile at the resort and talks it through in the context of this season and where we are in it, plus a casual word on when to hold refundable travel if a trip is in play ("I don't think we need to have a specific trip policy where it's like top 5%, top 10%... give me what the percentage is, contextually, in a conversational way"). The resort-snow cycle rarity definition and logging the experts' numbers beside ours are agreed in direction. Approved by merging this PR. → `pipeline/SCAN.md` Write step 1, `pipeline/RARITY.md` §5
- The start-of-chat read in the forecasting chats becomes tiered: a small core every time, then only what the question needs ("every time I start a chat... everything gets read or pulled. And that just seems unnecessary... We should be getting the information that is needed to build the brief"). Supersedes the Dec 12 line. The brief itself is not shortened. → `PROJECT_INSTRUCTIONS.md`, `CLAUDE.md` "Before any forecast or chase discussion"
- Briefs do not cite the five night-before results that pass only under the all-seasons "pooled" reading until the scorer applies the season-by-season check itself and a rerun confirms them (Aybars agreed with Claude's recommendation). → `research/backtest.md` night-before section, proposal 1
- Version the forecasts: every logged forecast carries the method version that made it and which Claude model and run wrote it ("we need to be versioning our forecasts. If we update the algorithm for the forecast, then that needs to be labeled for clarity"). → `pipeline/SCAN.md` "Method version", `live/forecasts.csv`
- Fix GitHub's skipped scheduled runs properly, whatever access it takes ("I need you to fix it"): cron-job.org now dispatches `flow` and `plumes` hourly and `obs` on its own clock, plus a twice-daily check that fails when the timer stops or a data branch goes quiet. → `pipeline/README.md` (External trigger)
- Night-before HRRR window is the 18z run's forecast for the coming night, compared like for like with the same hours of earlier runs ("Def A") → `research/PLAN.md` §6
- Model-trust "Inside 60 hours": add the HRRR day-1-over-day-2 evidence, status unchanged, tracked for promotion ("Agree with your rec, but lets track this and see if its worth leaning on more heavily"). → `playbook/model-trust.md`, `IMPROVE.md`
- Pull HRRR 18z runs: a one-week test pull first to measure cost, then the full six-season pull if the cost is reasonable ("Agree with your rec"). → `TODO.md` research-month item 3
- Five resort report times (Snowbird, Targhee, Winter Park, Snowmass, Highlands): confirm from the resorts' pages or a quick web search, without spending much effort; any resort with no stated time stays description only; 5 am is not accepted after the results were seen ("Agree with rec ... dont spend a ton of time or energy on this though"). → `pipeline/obs.json`, `research/PLAN.md` §6
- Every forecast amount the brief gives is logged and scored, whatever the GO/WATCH/SKIP; snow amounts stay the first thing graded; a Colorado day counts as worth the drive at 6"+ reported. Approved by merging PR 45. → `pipeline/SCAN.md` Write step 4, `ROADMAP.md` §1
- Backtest evidence: a season-by-season check across all seasons instead of the single 2025–26 hold-out (Aybars left the choice to Claude's recommendation); a backtest `working` rule is rechecked on the live scorecard. Approved by merging PR 45. → `ROADMAP.md` §3
- Two review levels (full ChatGPT review for rules, definitions, scorer designs and findings; one Claude review on a different model and green tests for plumbing), runs bundled with their reading, an author checklist for findings wording, and a research gate (an item names the live decision it could change, or waits). Approved by merging PR 45. → `pipeline/REVIEW.md` "Which review a PR gets", `research/PLAN.md` "Ground rules"
- ROADMAP §3's 'pooled cell' means all scored seasons together (six), not the two spans ("The answer to this is yes, unless you disagree"). Chosen after PR 48's results were in view; the five results that turn on it are labelled so → `ROADMAP.md` §3
- Scorecard slices: 3"+ replaces 1"+ as the snow-day grade; a 12"+ grade is shown as description only, never graded (Aybars). → `pipeline/score_forecasts.py` header

## 2026-12-16
- One-day out-of-state trips (Utah, Jackson) aren't worth it on most occasions: ~15–16 h of round-trip driving for one ski day ("Even for me... that's hard to justify"). Don't flag them; the Wed 12/23 one-day Alta option is closed, and Dec 21–23 stays tracked for verification only. → `ROADMAP.md` §1 (Tier 2)
- Live NWS point forecast is a core need; NWS point lane built as a build-hold exception (Aybars). One-off for this PR: Claude self review (Mode C), one revision round, merge if tests pass ("one revision/confirmation only, as long as it tests successfully"). → `pipeline/fetch_nws.py` (`flow` `latest/nws.md`), `playbook/method.md` "Live questions"
- Merging a PR is Claude's once the review has cleared it ("merging is your domain, whatever the blocker is take care of it"). Claude merges and tells Aybars right away; a merge still waits when the reviews disagree on an error or when anything is his call. → `pipeline/REVIEW.md` Mode B
- HRRR rows in the live scorecard and a baseline beside RRFS on the same days (TODO research-month item 2): build approved (a live-lane change). Built as part H of the RRFS save (same runs and windows as the RRFS rows), the Blend's water and the system's single-day call paired with RRFS on the same site-days; backfill to Nov 26 by one dispatch after merge. → `pipeline/rrfs_save.py` (PART H), `pipeline/score_forecasts.py` header
- Soften, don't drop, `decide.md`'s "Wasatch warm storms beat water forecasts" and "cold NW flow in LCC beats the blend": the backtest could not test either (too few warm wet days to show a direction). → `playbook/decide.md` §4
- Trial: lean higher at Alta in long cold NW flow, anchoring on the RRFS mean; rests on one verified storm (called 9–14" through Sat evening; 17–18" fell through Sun morning, so the miss at the call's own cutoff is unknown), so it is `observed` and reweighed after the next verified long NW-flow storm. → `playbook/model-trust.md` (Wasatch), `IMPROVE.md`
- A targeted ChatGPT spot-check of PRs 19–27 and commit 0f66fdc (Alta playbook numbers against q1_blend.md; the Alta range verdict and the Blend version cut-off dates; an end-to-end trace of the live RRFS scorecard at Alta and Copper; that 0f66fdc changed no number or rule status). One-off exception to the two-round rule: one round of revision only ("for this one-off backlog review, only one round of revision"). Errors are fixed on main with a reply on the PR; additions go to `IMPROVE.md`. → `pipeline/REVIEW.md` Mode B
- PR 29 (short-range scorer design) merged on Aybars's instruction. Its deferred wider pull (HRRR and the Blend for 2026–27, to pair this season's RRFS days) was left to a Fable call, which he delegated: not now. The archive holds only 00z/12z runs, not the night-before forecast, and by Jan 10 it would stay a description. Instead, backfill the live scorecard's HRRR 18z/06z rows to Nov 26 (item 2); revisit a full-season pull after Apr 30 2027. → `TODO.md` research-month item 2, `research/PLAN.md` §6
- At most two rounds of Claude revision per PR (was three); the reviewer is told so on the PR ("2 rounds of revision from our end MAX, make sure chat knows that by stating so in our pr reply to him"). → `pipeline/REVIEW.md` Mode B
- ChatGPT's PR reviews restart; Claude's self review is no longer needed ("I'm activating our chatgpt reviewer again for PRs so self review is no longer eeded"). Claude PRs are titled `[SC review] ChatGPT: …` again and follow Mode B; supersedes the Dec 15 pause. → `CLAUDE.md` "Working with ChatGPT", `pipeline/REVIEW.md` Mode B (Narrowed Dec 17: plumbing PRs get a light review, PR 45.)
- Build work moves to Claude Code; the scans stay as they are; forecast discussions stay in the Project's chats ("I'm going to I start using Claude Code now for the build work (pipeline code, tests, Actions) and keeping the scans where they are and discussions about forecasts here"). → `CLAUDE.md` "Where the work happens", `.claude/`, `PROJECT_INSTRUCTIONS.md`
- The Aspen station-save lane may be merged on the coordinator's own check, without the full review rounds ("feel free to merge as soon as you deem its ready, i dont think this one needs a full 3 rounds of review unless you do"). Merged as PR 28 on that basis. → `pipeline/aspen_stations.py`, `.github/workflows/aspen_stations.yml`
- PR 26 (HRRR six-season and RRFS history fetch) merged, reviewed by Claude only; the trial pull, then the full pull if the trial is clean, are approved. → `pipeline/hrrr_archive_fetch.py`, `research/PLAN.md` §6
- Save Aspen's hourly station pages (Snowmass and Highlands summaries on `weather.aspensnowmass.com`) every day: approved as a build-hold exception ("Yes, save them"). Nothing from them is scored until the stations' positions, heights and clock are confirmed. → `IMPROVE.md` (Aspen item), the lane's PR
- Snowmass is scored at the Utah plume's point (39.173, -106.953): about three-quarters up the High Alpine lift line. In general the upper mountain is what Aybars cares about at a resort, so a resort's forecast point should sit there. Both Snowmass points keep being saved. → `pipeline/plumes.json` `rrfs_plume_points`, `research/hrrr_points.json` (`R-SNOWMASS-PLUME`, PR 26); applies when Snowmass first gets a scored row and in the HRRR scorer's design
- The rewording of the pooled Colorado and Jackson statements goes straight to main with a self-check, no PR ("Just implement with a self check, and report back to me i dont want a new PR for this"). → `research/backtest.md`, `playbook/model-trust.md`, `IMPROVE.md`
- PR 27 (per-gauge reading of the Blend backtest) merged, reviewed by Claude only. The Colorado note approved
  as "working at most" is withdrawn: on the well-paired gauges the evidence does not support it (most low
  misses are a zero reading against a low end smaller than the gauge can measure). The earlier pooled
  Colorado and Jackson statements are to be reworded to what the well-paired gauges show, as their own
  reviewed PR. → `research/backtest.md` "Per gauge (questions 1 and 2)"
- PR 25 (RRFS in the live scorecard: `rrfs`, `rrfs-model`, `rrfs-utah`) merged, reviewed by Claude only. → `pipeline/score_forecasts.py`, `pipeline/SCAN.md`
- Copper's snow report is scored on a 05:00 report time ("Copper typically reports at 5am"); not confirmed at the resort. → `pipeline/obs.json`
- PR 24 (RRFS save reads dry charts; line width from the legend; a below-zero mean fails the chart) merged, reviewed by Claude only. → `pipeline/rrfs_save.py`
- PR 23 (per-gauge tables for the Blend backtest) merged. → `research/PLAN.md` "Known limits"
- What matters for a chase is the resort's official snowfall. Gauges are for dialling in the forecasting,
  and have a more limited use for chase decisions even where one sits close to its forecast point, because
  mountain snowfall varies over short distances. So: findings from gauges are worded as about the forecast
  at the gauge, never as what a resort will report; the resort's own daily snow is the yardstick wherever
  it exists. → `research/PLAN.md` §6, `IMPROVE.md` (scorecard and pairing items)
- Snowmass: both points keep being saved (ours and the Utah plume's); which one is scored is decided at the
  scorecard PR, once the grid cell holding the resort is confirmed. Until then the plume's point is the
  default for anything read off the picture. → `pipeline/plumes.json` `rrfs_plume_points`
- The research month's next jobs and their order are approved as listed. → `TODO.md`, "Research month"

## 2026-12-15
- Evening call revisions go into the forecast log too (via chat; rows for the Divide were logged at 19:50 MT). Small storms matter alongside the big trips: they're the weekday ski days he syncs up with. → `live/forecasts.csv`
- PR 21 (daily RRFS save) merged; the workflow's first run on GitHub is the test. HRRR needs no daily
  save (NOAA keeps its archive since 2014): it joins the scorecard and the backtest by reading NOAA
  directly. → `pipeline/rrfs_save.py`, `research/PLAN.md` §6
- Resort snowfall history extended to Jackson Hole, Grand Targhee, Alta and Snowbird, on the same terms
  as the Colorado read (6"+ resort-reported days on `research-data`, the full set private). → `research-data` `stakes/`
- OpenSnow's public snowfall-history calendars (the resorts' own daily reports) are read for the Colorado
  day-trip resorts, six seasons, for personal research; Aybars's call after seeing OpenSnow's terms. Read
  through the page at a person's pace, numbers only. The full daily set stays off this public repo; only
  days with 6" or more reported go on `research-data`, labelled as resort-reported numbers, with days the
  page marks as estimated left out. Comparisons built from the full set are published as our own results.
  → `IMPROVE.md`, pairing item
- Backtest proposals: applied the Alta 1–2 day reading and the gauges-only wording to "NBM in LCC", the
  wider evidence on the 4–6 day row, and the stake-versus-gauge note at Alta. The Alta range reading stays a
  description; no rule about the Blend's percentiles. ~~A Colorado note (day-before Blend number at the top
  of what the gauges got; low end not a floor) is approved as working at most, to be written after the
  gauge check below.~~ (withdrawn Dec 16, below) → `playbook/model-trust.md`, `playbook/sites/alta-snowbird.md`
- ~~Ladder: a held-out season too thin to test does not count as "does not contradict".~~ (superseded Dec 17: season-by-season check, PR 45) → `ROADMAP.md` §3
- A quick look approved: SNOTEL gauge against snow pillow for undercatch, a per-site breakdown, and
  whether resort stake history exists for Winter Park, Copper and A-Basin. Exploratory, not findings. → `IMPROVE.md`, range item
- PR 22 (range test, first reading) merged. Its three proposals and PR 19's five are not applied; each
  needs Aybars's approval. → `research/backtest.md`
- PR 20 (range test grouped by Blend version, reading rule fixed before any result) merged; the rule is in
  the plan, with the wet-day tables as the ones that decide range width. → `research/PLAN.md` "Known limits"
- The daily scan logs a forecast row for Winter Park, A-Basin and Copper on every day the brief gives them
  an amount, whatever the water cutoff (they had no rows through Dec 15, so Divide misses never reached the
  scorecard). → `pipeline/SCAN.md` Write step 4
- RRFS goes into the live scorecard: its own PR right after the daily save merges, since it reads the
  save's output; SCAN.md's two prerequisites still apply. → `pipeline/SCAN.md` "No RRFS rows in the scorecard"
- RRFS plume pictures are fetched indefinitely (the Jan 3 2027 end date on fetching is dropped; the
  afternoon look's practice mode is a separate date). Numbers read from them are kept for good. Pictures:
  a shrunk copy of the 18z run per site per day is kept (about 0.8 MB a day), all runs for logged storms
  as now; the rest expire after four days. Revisit if the repo nears 1 GB. → `pipeline/plumes.json`
- Daily RRFS save approved as a build-hold exception, as a self-reviewed PR: NOAA's control and member
  values at the RRFS sites, plus a pixel reader for the Utah plume's snow, kept on the never-pruned runs
  branch. Scorecard rows are a later change (SCAN.md's two prerequisites first). → `IMPROVE.md`, RRFS item
- Research month widened: an HRRR backtest (six seasons, water and snow, paired with the Blend) and a small
  RRFS side-by-side (the Jan–Feb 2024 retrospective and this season to date; description only). → `research/PLAN.md` §6
- PR 19 (six-season Blend findings, split at the July 2022 patch) merged; first PR reviewed by Claude only
  (Mode C). Its five proposals are not applied; each needs Aybars's approval. → `research/backtest.md`
- ~~ChatGPT's reviews are paused until further notice; Claude acts as its own independent reviewer on PRs: a
  fresh agent that has not seen the work, on a different model where possible, reproducing key numbers and
  posting on the PR; PRs are titled `[SC review] Self: …` and marked as reviewed by Claude only. Aybars
  still decides merges.~~ (superseded Dec 16: ChatGPT reviews restarted) → `pipeline/REVIEW.md` Mode C
- PR 18 (Blend table split at the July 2022 patch, with range ends) merged. → `research/PLAN.md` "Known limits"
- The Blend percentile pull's fix for duplicated records went to main without a PR, at Aybars's instruction
  ("skip the PR, double check your work, and implement yourself"). Checked by the coordinator: the two
  copies are byte-identical on Jan 17, Jan 25 and Feb 2 2023 and single on Jan 16 and Feb 3; all pipeline
  tests pass on main. ChatGPT may review it after the fact. → `pipeline/blend_archive_fetch.py`
- PR 17 (Blend scoring: six-season forecast-binned table, daily range test, provider cross-check) merged;
  the range test waits for the percentile pull to finish. → `research/PLAN.md`
- Backtest evidence on the rule ladder: tagged `[backtest: n, page]`, it can lift a rule as far as working,
  never to trusted on its own. The four edits proposed by the first findings page are made on that basis. →
  ROADMAP §3; `playbook/model-trust.md`, `playbook/sites/alta-snowbird.md`
- PR 16 (backtest findings for bias and the snow-to-water ratio) merged. Proposals only; no rule card or
  brief changes until Aybars takes one. → `research/backtest.md`
- Scope addition approved: run the backtest's forecast-binned table on the six seasons of Blend data from
  NOAA too, since two seasons leave Alta's big-forecast cells too thin. → `research/PLAN.md` item 1
- PR 15 (backtest scorer follow-up) merged: GFS past 120 h refused (the data provider's archive holds a
  third of its water there), medians and a forecast-binned table added, Alta stake no longer provisional. →
  `research/PLAN.md`; evidence `research/gfs_longlead_check.py`
- PR 14 (backtest code for bias and the snow-to-water ratio) merged; the scorer may now run on real data.
  Alta-Collins stake numbers stay provisional until Alta's water clock is confirmed. → `research/PLAN.md`
- PR 13 (Blend archive pull for the backtest) merged; its branch stays until the pull finishes. →
  `research-data` `blend/README.md`
- Review guardrail adjusted: additions are deferred by default but Claude uses judgment on ones that fit
  the PR's intent; small fixes unless there are knock-on effects; three Claude revisions per PR; the "Ready
  for Aybars" comment opens with why it matters to him. → `pipeline/REVIEW.md` "PR monitor"
- PR 12 (measured NW-flow hours in the case index) merged. → `cases/INDEX.md` legend
- Scope change approved after the archive sizing: (1) the lead-time question moves to NOAA's own Blend
  archive, six seasons, with the HRES runs as a cross-check; (2) a daily range test from the Blend's 24 h
  percentiles is added; (3) GEFS members are not pulled. → `research/PLAN.md`; sizing on `research-data`,
  `noaa-sizing/`
- PR 11 (research plan after the archive probe) merged, including removal of the partial-hit wording from
  PR 10: a window with a missing observation day is left out of both hits and false alerts. → `research/PLAN.md`
- Keep the flow lane's daily model runs for good, starting now (a build-hold exception; nothing else
  archives ensemble forecasts for our points). → `pipeline/README.md` "Season archive of model runs"
- PR review rounds stay in scope: errors fixed, additions deferred, fixes sized to their effect, two Claude
  revisions per PR, and Aybars hears about a PR only when it needs him (merge ready, blocked, or an error
  still disputed). Scope changes are discussed with him, not made in review. → `pipeline/REVIEW.md` "PR monitor"
- NW-flow duration measured from archived 700 hPa wind: approved (replaces the failed Hours fill). → IMPROVE.md
- Harvest pace: 4 new cases a day from Dec 16 (supersedes 2 a day). → ROADMAP §2
- Email to the avalanche center (water, the 24-hour clock, archive vs the 5AM sheet): not now; raise it again
  later. → TODO.md "Waiting on Aybars"
- "Who runs what" in `research/PLAN.md` approved. First jobs launched from the coordinator chat: the
  archive probe (Opus), the 30-discussion extraction sample (Sonnet and Haiku against a Fable reference),
  the Hours fill for Utah NW-flow index rows (Sonnet), and a one-season scouting pull of the Rendezvous
  Bowl record. Delegated jobs work in their own folder or branch and never push to `main`; the coordinator
  checks a sample and pushes. → `research/PLAN.md`
- Harvest pace: start at 2 new cases a day, 1 in 5 spot-checked; Aybars expects to go faster once that
  holds up. → ROADMAP §2
- Rendezvous Bowl record: try the browser pull first. If it is a major problem or heavy on usage, email the
  avalanche center instead, with the email drafted for Aybars to approve before anything is sent. →
  `research/PLAN.md` §2
- PR 10 (research month plan) merged at Aybars's instruction after ChatGPT's four reviews and Claude's
  final review. The two false-alert wording changes and three tests from the last round go into the
  question 4 revision after the archive probe, not into PR 10. → `TODO.md` (dated), `research/PLAN.md`
- Build-hold exceptions, because the backtest depends on them: the scorer's "no forecast logged" check
  counts system rows only; the rarity event rule's spacing is stated correctly and its tail-window
  question filed. Aybars left it to Claude whether the scorer fix needed its own PR: it went to main
  without one (three lines and a test), for ChatGPT to verify at its next review. →
  `pipeline/score_forecasts.py`, `pipeline/RARITY.md`, `IMPROVE.md`, `TODO.md`
- Claude Max for a month (to about Jan 15): spend the extra usage on one-time offline research whose results
  land in the repo, not on raising the daily running cost. The build hold stays for the live pipeline. Five
  workstreams approved: backtest of archived forecasts against what fell, the Rendezvous Bowl record, bulk
  forecaster scoring, harvesting, and more blind second forecasts. → `research/PLAN.md` (PR for ChatGPT's
  review of the design before any results are read)
- Backtest feasibility check starts today. → `research/PLAN.md` "Feasibility"
- Harvesting restarts (supersedes the Dec 13 pause): candidates chosen from the snow record, aimed at
  2018–19 to 2021–22, and the blank index columns get filled. Cadence still to be set with Aybars. → ROADMAP §2,
  `cases/BACKLOG.md`
- Claude coordinates the month from a Fable chat and delegates the workstreams to other Claude sessions; model
  per workstream is Claude's recommendation. → `research/PLAN.md` "Who runs what"
- GitHub connector: Aybars asked for the cause to be found for good. Finding and the standing workaround
  (read by clone, write with git and gh; connector optional). → CLAUDE.md "Reading and writing the repo"

## 2026-12-14
- PR 9 (data-branch guard) merged at Aybars's instruction after ChatGPT's review of head f6eed32 found no
  blocker. ChatGPT's push-lease suggestion not taken for now; copying `scores/` to the storms branch is still
  open. → `pipeline/checkout_branch.sh`, `IMPROVE.md`
- Health-check cleanup (Aybars, Dec 14): `pipeline/PROPOSAL.md` removed, its effort ladder moved to
  `pipeline/SCAN.md` §1 and its unbuilt items and settled questions kept in `pipeline/README.md`;
  `cases/AUDIT-2026-12-11.md` removed (its lesson is in `cases/HOW-TO-HARVEST.md`; both files stay in the git
  history). The six merged PR branches stay for now: useful for reference. → `pipeline/SCAN.md`, `pipeline/README.md`
- Scheduled-task prompts for the Dec 15 Utah and Dec 18 Jackson verifications and the monthly playbook review
  brought up to the current repo: push access, resort-reported snow as the primary measure, Rendezvous Bowl
  from `live/reported.csv`, Index rows, the repo's own lint; the Dec 15 run also closes
  `live/colorado-2026-12-12`. → the scheduled tasks
- Claude monitors and answers PRs by GitHub event, as ChatGPT's monitor does (reviews ChatGPT's PRs, replies
  to and revises its own after a ChatGPT review; never merges). The 8-hourly reply check stays as the
  backstop. → `pipeline/REVIEW.md` "PR monitor"
- Where the two named stakes are read: Steamboat from the resort's mountain report (the Daily Message gives
  summit and mid-mountain). Jackson: Aybars named the resort's mountain report, but it shows only "Summit"
  (Dec 14: 11, which was Raymer; Rendezvous Bowl had 5), so Rendezvous Bowl and Raymer are read from the
  avalanche center's 5AM–5AM sheet, the data that report is built from. Aybars confirmed: "the bowl is fine". → `SCAN.md`, `pipeline/obs.json`
- Water at the scored plot (the same sheet gives Rendezvous Bowl's water and density): build it as a PR for
  ChatGPT, a build-hold exception. → PR "Score water at the plot" 
- PR 8 (plot water) merged at Aybars's instruction after ChatGPT's re-review of head 9b1cbd7 found no
  blocker. Phillips Bench stays a separate comparison; Alta and a plot-water NBM baseline wait. → `pipeline/score_forecasts.py`
- PRs 6 (snow score) and 7 (storm archive) merged now, ahead of ChatGPT's re-review of the final heads, so
  Wednesday's calls are logged with snow ranges and the cited Dec 14 RRFS plumes are kept before they
  prune. Anything ChatGPT finds at those heads is a follow-up fix on main. → `pipeline/score_forecasts.py`,
  `pipeline/archive_storms.py`
- What to score: resort-reported snowfall is the primary measure (the number the brief gives him and the
  terrain he skis); water at SNOTEL stays as the diagnostic behind it. For now the aim is amount accuracy
  and talking calls through with him; most calls will be SKIP. Scorer design to be agreed, then a PR. → `IMPROVE.md`
- Jackson is forecast and scored on the Rendezvous Bowl plot; flag a big gap to Raymer. Steamboat is forecast
  and scored on the summit stake; always show the mid-mountain stake beside it (elevation-driven storms).
  Other resorts: the headline report as documented. → PR #6, `pipeline/obs.json` "reports"
- Plume archive for logged storms: build it as a second PR (build-hold exception), with the options and
  trade-offs written up for ChatGPT. → PR "Keep plumes for logged storms"
- Snow scoring approved as a build-hold exception, as a PR for ChatGPT's review: score each resort on its
  easiest-to-see headline report, and write down per resort what that number measures; Alta's is the
  Collins plot. Snow ranges, windows named by report morning, per-storm counting. → PR "Score snow", `pipeline/obs.json`
- Plumes: keep them for storms with a logged call (not everything; the branch is a rolling 7 days). Which
  runs to keep per storm: Claude to propose. → `IMPROVE.md`
- Claude's review run cut from twice a week to weekly (Sun); ChatGPT covers Tue/Fri. → `pipeline/REVIEW.md`, ROADMAP §2
- Rule ladder unchanged: well-documented patterns (e.g. Little Cottonwood in NW flow) don't need a live
  verification to be trusted; the job is recognizing them and their effects. → ROADMAP §3
- One home per fact: Claude manages it (table in CLAUDE.md; `TODO.md` is open actions only; the weekly
  review checks for second copies). → CLAUDE.md
- Repo stays public for now.
- PR 5 (flag a stale Utah ensemble by run age, >30 h) approved and merged as a build-hold exception after ChatGPT's review and Claude's verification. → `pipeline/fetch_utah_text.py`, `issue_record.py`
- Every brief and afternoon look opens with the GitHub link to that day's brief file. → `SCAN.md` §3.1, Afternoon
- No copy-paste relay: Claude and ChatGPT post reviews and replies on the PR directly; Claude writes
  through `gh` (the connector can't). → CLAUDE.md "Working with ChatGPT"
- PRs 3 (README) and 4 (short-range trial) approved as exceptions to the build hold: grading the
  system needs short-range data, and RRFS and HRRR matter most at 24–48 h. → README.md, `SCAN.md`
- Short-range trial through the Jan 3 review: RRFS Snow Ensemble plumes archived for 7 sites and
  weighed most inside their range; HRRR included (capped); deterministic RRFS only as a tiebreaker.
  Sites on by default, listed in the brief; Aybars adds or drops them in any chat. → `SCAN.md`,
  `pipeline/plumes.json`
- How to weigh RRFS and HRRR: Claude's proposal as revised after ChatGPT's review (timing can move
  the ski window; amounts move only like for like, with corroboration). Aybars signed off and merged
  after ChatGPT's technical sign-off. → `playbook/model-trust.md`, `SCAN.md`
- If the Utah site publishes RRFS numbers as text, log RRFS rows in the scorecard (none found Dec 14).
  → `SCAN.md`
- Leaning toward keeping the afternoon look daily after Jan 3; decide then. → `SCAN.md`, TODO.md
- PR 4: ChatGPT drafted, Claude revised, ChatGPT reviews, then Claude responds. → PR #4

## 2026-12-13
- Claude and ChatGPT share research and implementation. Claude keeps operations, daily forecasting
  and maintenance. Aybars approved direct changes to main for this role update and the NBM scorer fix.
  Routine ChatGPT writes remain limited to tagged IMPROVE.md findings. → CLAUDE.md, PROJECT_INSTRUCTIONS.md,
  pipeline/score_forecasts.py (ChatGPT, 2026-12-13)
- ChatGPT reviews Tue/Fri afternoons MT starting Dec 15, plus the Dec 17 first scorecard audit,
  Jan 3 afternoon-run assessment and Jan 10 review of performance and overlap. Claude's schedule
  stays in place. → ChatGPT scheduled tasks (ChatGPT, 2026-12-13)
- ChatGPT joins as independent reviewer: project direction, technical/architecture review, strategic
  priorities, forecast-performance review, verification of completed work. ~~Claude keeps daily operations, forecasting, research, maintenance and implementation.~~
  (See shared roles above.) GitHub is the shared record. Recommendations
  from either side get evaluated on evidence; neither defers automatically. Significant implementations
  carry Changed / Tested / Uncertain / Deviations notes. Operational schedule unchanged; overlap with the
  review run revisited later. → CLAUDE.md "Working with ChatGPT", PROJECT_INSTRUCTIONS.md, `pipeline/REVIEW.md`
- Decision log: keep this file; reviews check it (and the memory file) before proposing. → here, `pipeline/REVIEW.md`
- Brief keeps the "Moved the call" footer line. → `pipeline/SCAN.md` §3.1
- Review proposals declined: no tighter build hold; no brief length cap ("I like the new format"). → IMPROVE Done
- ~~Harvesting paused; on restart, 3–4 a week toward the missing seasons (2018–19 to 2021–22).~~ (superseded Dec 15: restarted) → ROADMAP §2
- Independent audit: Tier 1 and Tier 2 fixes approved (exception to the build hold); Tier 3 not yet. → git log
- Road status: official check at COMMIT and departure morning only (Tier 3: evening before and morning of). → `SCAN.md`
- Case index built (exception to the build hold): one row per storm phase; lookalikes widen the range,
  don't set the most-likely; nothing invented when extracting (unknown stays "–"). → `cases/INDEX.md`
- Dec 22–23 Utah/Jackson is not a Tier 2: early season, decent single storm. Reopen only if ≥1.5" water
  Sun–Tue at Alta-Collins, steady through Thu's runs. → `live/season-2026-27.md`, `chase-rules.md` `[yours]`
- Tier 1–2 items in the brief: Claude gives its own "in your shoes" call before any question. → `SCAN.md`
- Brief format: prose like an OpenSnow post, resort-reported snow, every number with source and window,
  length whatever the day needs, no verdict line for its own sake. → `SCAN.md` §3.1
- Afternoon look at 5:17 pm MT (12z runs in); runs daily, flagged or not, until Jan 3 (practice mode). → `SCAN.md`
- Always drives, never flies; days are the budget (Tier 2 ~3 nights, Tier 1 5–6 max). → `chase-rules.md`
- Long range (weeks 2–4): low priority, after the build hold; lightest version first. → TODO #10
- Project instructions updated (critic role, Jackson wording). → `PROJECT_INSTRUCTIONS.md`

## 2026-12-12
- Hold new builds until 3–5 live calls are verified; exception: automatic forecast log and scorecard. → TODO #8
- ~~Harvest 1–2 cases a week~~ (superseded Dec 13: paused).
- Partner and critic role: raise problems unprompted, push back, end sessions with a critic note;
  independent review twice a week; blind second forecaster at Tier 1–2 COMMIT. → CLAUDE.md, `pipeline/REVIEW.md`
- ~~Keep the full start-of-chat playbook read for now; revisit only if usage becomes a problem. → IMPROVE~~ (superseded Dec 17: tiered read)
- Jackson means JHMR; Targhee only once a Jackson trip is planned. → ROADMAP §1
- Dec 19–21: Colorado only, no out-of-state travel. → `live/season-2026-27.md`
- External trigger: cron-job.org dispatches `flow` and `plumes` (token expires Dec 12 2027). → TODO #1
- Seth's Weather Report read via his Facebook page, in Chrome unless much more expensive. → `SCAN.md`, `sources.md`

## 2026-12-11
- Daily brief every day with a phone notification; GO or new WATCH at the top. → ROADMAP §2
- Scheduled updates and verifications run after the morning expert posts (~9:30 am MT or later). → ROADMAP §2
- Effort ladder: data depth scales with lead time, tier and how compelling the storm is. → ROADMAP §4
- Rarity: two-part read (how rare + what kind); no "chance it's the season's best". → ROADMAP §4, `RARITY.md`
- The November Jackson trip doesn't count as this season's Tier 1. → `live/season-2026-27.md`

## 2026-12-10
- Roadmap and tiers agreed; commit content to `main`, discuss structural changes first; keep the
  playbook from bloating. → ROADMAP
- Rules are defaults, not vetoes: never miss a great storm because a rule said SKIP. → ROADMAP §3
