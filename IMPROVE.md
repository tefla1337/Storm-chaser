# Improve: critic backlog

The system's own list of what could be more accurate, lighter, or better built, with evidence.
Anyone working in the repo adds to it (CLAUDE.md, "Partner and critic"); the reviewer
(`pipeline/REVIEW.md`) triages it. No fixed cap (Aybars, Dec 19): drop items that are done, stale or superseded, and merge duplicates.
Done items move to the bottom as one line each and get pruned monthly.

Format: `- [area] **Short claim.** Evidence. Proposal. (who, date)`. Areas: accuracy, weight, build,
process, advocate.

## Open

- [accuracy] **An update weighs Colorado's snow against an Alta trip with no count beside it (Claude, Dec 27 2026).** *Evidence:* `research/backtest.md`, "Alta or stay in Colorado", 399 past cases with 12"+ at Alta four days out. With Alta's number at 12 to 18", Alta got 6"+ more than Colorado's best in 65% when Colorado showed under 9", and in 41% when it showed 12"+ (43% then went Colorado's way). With Alta at 18"+ it was about 70% whatever Colorado showed. A look after the reading, on small groups. The reading itself: the comparison isn't shown to pick better than always going.
  *Proposal:* where an update weighs Colorado against a 12"+ Alta storm three to five days out, one sentence with the count for numbers like today's, and no lean. The dot chart is dropped. Waits for Aybars's yes. (Claude, Dec 27)
- [accuracy] **Alta against Colorado has been tried on inches only, and inches aren't what spoiled his trips (Claude, Dec 27 2026).** *Evidence:* the same section; warm snow, wind and closed terrain did (`playbook/chase-rules.md`).
  *Proposal:* the same question in good ski days, rules first, with one measure at both ends: the way §60 rates Jackson (`by_temp`), and `research/colorado_days.py` for Colorado, whose good day nobody has checked against a skied one. (Claude, Dec 27)
- [process] **We pulled six winters of new forecasts before asking what the files we had could say (critic note, Claude, Dec 27 2026).** *Evidence:* the fifteen older winters, already on `research-data`, gave a similar overall share (61% against 65%), though flatter steps by how far apart the numbers were. Only the check of the dots' spread needed it, and the dots were then dropped.
  *Proposal:* when a question has a cheap half, its rules say what that half would have to show before the big pull runs. (Claude, Dec 27)
- [build] **Until a resort's list for the day is out, the live storm maps plan runs that are closed (critic note, Claude, Dec 27 2026).** *Evidence:* `plan()` in the maps' page counts a list only when it is dated today (`live=R.st&&R.st.d==today()`), so the night before, and on a 4 am GO morning, yesterday's closures are ignored. Read just after midnight on Dec 27 it started Jackson's Sunday at Headwall, closed on Saturday's list. Closed terrain is one of the things that has spoiled past chases.
  *Proposal:* count the newest list, up to two days old, and say under the plan what it left out and from which day's list. The new app's copy (branch `v2-map-build`, `v2/make/stage.js`) does this; the live page needs the same few lines and a review. (Claude, Dec 27)
- [accuracy] **Alta storms centered from southern Arizona to southern Utah may beat their size, and those centered outside that fall short of it (critic note, Claude, Dec 27 2026).** *Evidence:* `research/backtest.md`, "When a storm fizzles at Alta", 341 past runs against storms of the same model size: center north of 39N, 7.9" less than the others (95% -11.8 to -4.0; 5.4" and 3.6" with wider search boxes, since most of these only brush by); south of 31N, 5.1" less (-9.2 to -1.6). Both found after the one reading, which was "Not shown", so leads. Measured against model size, not our start.
  *Proposal:* set it against our own start (§§41, 44) with the snow lead of §60, rules first. If our start already reads those storms low, delete this. (Claude, Dec 27)
- [accuracy] **Our lookalikes are picked by hand from about 60 filed cases, when code can match a storm against 21 winters (critic note, Claude, Dec 27 2026).** *Evidence:* `research/backtest.md`, "Do past storms that looked like this one": both readings at Alta were "helps". How the matches skied told how the storm would ski (two good days or more 21%, 44% or 72% of the time), mostly through cold and calm. On inches: a small gain with the small-set correction, none without it. The filed cases over-count busts and chases.
  *Done, on Aybars's yes (Dec 27):* on days 4 to 7 of an Alta storm the update gets the list (`pipeline/similar_storms.py`) and says how those storms skied. *Next test:* the snow lead against our own start (`PLAN.md` §60 names it); until then `SCAN.md`'s sentence on three close lookalikes stays as it is. *After Apr 30:* this winter's storms, for both, and for the bust lead (three or more of ten under 8": 34% busts, size alone 15%; found after the fact, not seen at Jackson). (Claude, Dec 27)
- [process] **Storm-map tests grade a score, and a gain there may not reach the page (critic note, Claude, Dec 26 2026).** *Evidence:* the measured speed passed its test in Colorado (`research/PLAN.md` §59), but on 102 past mornings read on the page itself the better first pick changed the plan's words on 1 of 8, and a worse one on 2 of 4. We found that only after the reading.
  *Proposal:* the next test of a storm-map change names the page's words as a second bar in its rules, read on past mornings rebuilt with the app's own feed code. That took about three minutes of downloads; scripts and a note are in the project files, `storm-map-wind/past-hours/page/`. (Claude, Dec 26)
- [build] **Nothing tells us when a video on the storm maps is taken down (critic note, Claude, Dec 26 2026).** *Evidence:* 19 named spots now rest on other people's YouTube uploads (`storm-maps`, `maps/local.json`, field `v`), and most have one video and no spare; a removed one leaves a card with a dead player.
  *Proposal:* the monthly review asks YouTube's oEmbed address for each `v` link (one quick call each, no key); a link that fails is swapped or its `v` removed. (Claude, Dec 26)
- [weight] **Every written update reads all of `SCAN.md`, most of it for the other two (critic note, Claude, Dec 26 2026).** *Evidence:* the file is about 100 KB. Two rehearsals on Dec 26, one overnight and one morning, read far more than its targets: roughly 150,000 to 200,000 tokens overnight against 45,000 to 65,000. Tried Dec 26: splitting the file saves only 3 to 20% and risks a missed rule, so it was dropped; PR 306 shortened the bigger reads instead (`read_parts.py`, about a quarter by estimate). *Proposal:* measure it from the logged usage of the first updates; in the practice runs one skipped `method.md`, `ROADMAP.md` and the `sites/` files that `SCAN.md` asks for, so check whether real runs read them, and either cut them from the list or make the step firmer. Look at the January 3 review. (Claude, Dec 26)
  (addition) The app's list of what changed compares with the update just before, so in the morning it reads "since 4:35 am", an update Aybars got no message about; it could go back to the last one that sent one (`app_data.py`, `updates()`). (PR 293's review, Dec 26)
  (addition) A morning number with a changed window counts beside the overnight one, as an afternoon's always has (`score_forecasts.py` header, "Limit"): two votes for one storm. Until the new grading starts, count how often it happens. (PR 293's review, Dec 26)
- [build] **"Draw every map" timed out twice on Dec 26 and couldn't say where (Claude, Dec 26 2026).** *Evidence:* no report in 130 s, twice in a row, on `main` at 23:17Z and on PR 303; good runs have taken up to 128 s. The storm maps' new look adds only about 2 s (measured in PR 305), so it is not the likely cause; which map it was on isn't known.
  *Proposal:* PR 305: the check goes on while maps keep coming and names the one it stopped at. Delete this item when it merges, and look again if a run still stops. (Claude, Dec 26)
- [accuracy] **"Heavy snow" may misfire on Colorado powder days, and a deep day with wind and cold is still called rough (critic note, Claude, Dec 26 2026).** *Evidence:* `research/backtest.md`, "The app's word for a ski day": the six Colorado powder days called heavy were rated 1, 2, 3, 3, 5, 5, two of them Aybars's own 5s; three of six powder days called "rough" were rated 4 or 5. The words were left as fixed, since a change made after the look would be fitted to a handful of days.
  *Proposal:* once 10 more powder days are in the ski log, set each beside its word; if his ratings again run above "OK" on days called heavy in Colorado, drop the 700 mb line there and use the report's water alone. (Claude, Dec 26)
- [process] **We changed the method faster than we could grade it (critic note, Claude, Dec 26 2026).** *Evidence:* fifteen new versions in the nine days since `m1` on Dec 17, `m2` to `m16` (`pipeline/SCAN-NOTES.md`, "Method version"). Our 77 storm rows to Dec 26, 11 am, sit under six labels, 40 of them `m1` and at most 12 under any later one, and rows of one storm aren't independent. No version has a record long enough to say if it helped.
  *Proposal:* the two rules now in `pipeline/REVIEW.md`: method changes land together once a month, and a changed start, range or odds is first run on the same saved past storms as the one before it. That table is quick but limited: it grades the computed numbers and not our judgment, on winters the rules were chosen on, so it can stop a bad change and can't prove a good one. The need showed the same day: I got Aybars's yes to take Alta's extra tenth off warm storms on a figure that mixed in months that never had it, and only the review caught it (PR 284, closed; the card "Alta's start").
  *What would show it isn't working:* more than one new version in a month that wasn't fixing a mistake; "mistake" used for better ideas; or, at the Mar 10 look, no version with 20 graded rows of its own. (Claude, Dec 26)
- [accuracy] **Our calls are weighed against sources before a storm and hardly at all during one (critic note, Claude, Dec 26 2026).** *Evidence:* on 119 past storms the newest run beat the old call less the reports by 2" a storm (`research/backtest.md`, "What is left of a falling storm"), and nobody had asked before a 14" storm sat beside a 10" call. That test used NBM alone; whether the gauges' last hours, HRRR or the American and European runs say more once snow is falling is not known, and the usual miss is still 3.5".
  *Proposal:* the rows for what is left are now logged and scored. At the April review compare them with NBM alone; if ours don't win, give NBM's number plainly. (Claude, Dec 26)
- [build] **By evening "Still to come" shows hours that are over (a rehearsal of the 6:20 pm short update, Claude, Dec 26 2026).** *Evidence:* at 6:19 pm Saturday `save_update.py` and the app's card listed "Sat day 0.5"" for Steamboat under "Still to come, Dec 27 to 28". The sum is right: the number is for the reports left, and Sunday's counts from 5 am Saturday. The words aren't: that half inch had fallen or it hadn't. Older than the short updates (PR 294), and a card of any storm shows it between 5 pm and the report.
  *Proposal:* call it "In the reports still to come", and gray a box whose hours are past, in `app.js` (`row()`, `whenItFalls()`) and `day_split.lines()`; no number changes. (Claude, Dec 26)
- [process] **Our words are checked against our numbers, but rarely against the calendar or the clock behind a number (critic note, Claude, Dec 26 2026).** *Evidence:* a bug hunt over ten areas found the scores, joins and totals right, and the live mistakes nearly all of one kind: a right number on the wrong day. An Alta gust of 30 mph on New Year's Day was written as 40s (the row belonged to the day before); the European chart's labels ran 12 hours late on every 00z run; the inches beside a best day were another storm's.
  *Done Dec 26:* `nbm.md` prints each gust and temperature on its own day and `compare.json` carries a Mountain day. *Proposal:* at the Jan 3 review, check every gust in the updates since against the stored NBM rows; one on the wrong day means a check in `brief_check.py` that reads them. (Claude, Dec 26)
- [accuracy] **Our afternoon updates log NWS from a morning forecast, or not at all (critic note, Claude, Dec 26 2026).** *Evidence:* a logged `nws` row needs one grid holding the whole window, and from 11 am MST a new one has lost tomorrow's first 6 hours. At 4:35 pm on Dec 17-25, 18 of 72 tomorrows had no such grid, and on 9 of the 21 with 1"+ that did, the total as shown was 0.3" or more from the one the app now shows (`nws_rows.pieced`: each 6 h from the last forecast made before it began). At 9:35 am none of 80 differed by that much.
  *Proposal:* let the logged row use the same rule, so the scorecard grades NWS as it stood when we wrote. It changes what is scored, so with the May 1 2027 grading changes (`pipeline/REVIEW.md`), not before. (Claude, Dec 26)
- [accuracy] **Small faults found Dec 26 and not fixed.** The European ensemble's running totals fall by up to 0.8" on some members (raw water a little under zero, cause not seen; setting it to zero would only add snow). Three archived runs on `runs-2026-27` hold another run's numbers (GEFS 2026122200 is the 18z; AIGEFS 2026121606 and 2026122112 have the run before's water): leave them out of any test. Tower's SNOTEL stamps run an hour late (`fetch_obs.py` header). Jackson's "Tram Summit" lift sensor has read 0 mph every time and Winter Park's stuck for 44 looks: never use them as wind. Steamboat's Dec 19 bases (50" and 35") look 15" too high at the resort. Jim's Dec 22 and 23 posts were never logged. (Claude, Dec 26)
- [process] **A record that one morning run fills in is wrong by lunchtime (critic note, Claude, Dec 26 2026).** *Evidence:* the first day of the roadmap page's "Decided lately": the 6:47 am refresh had every overnight merge, but four of the six pull requests merged after it (272, 275, 277, 279) were missing just after 11 am, and the page still asked for app feedback Aybars had already given. The one thread that knew of the list added its own two.
  *Proposal:* the merging thread adds the entry (now in `pipeline/REVIEW.md`). At the Jan 3 review, count the merges since Dec 26 that the refresh had to add (it marks them; `TODO.md`); if it is more than a quarter, have a script list merged pull requests with no entry. (Claude, Dec 26)

- [process] **A split of the winters made after a result can read as a trend (critic note, Claude, Dec 26 2026).** *Evidence:* the first write-up of the winter replay said the cold-and-calm lead "fades" after 2014-15 (0.64 good days a winter, then 0.10). The reviewer cut the record elsewhere and it was gone: 0.40 on the 15 older winters, 0.33 on the six newest, and a gap that size comes up 35% of the time with winters dealt at random (`research/backtest.md`, "Past winters played chase by chase"; PR 276).
  *Proposal:* the wording checklist in `pipeline/REVIEW.md` gets one line: a before-and-after claim uses the two groups named in the rules (older rerun, newest six), or says how often chance makes one as big. (Claude, Dec 26)

- [process] **A trip's booking deadlines reach him late, because the updates track the storm and not the bookings (critic note, Claude, Dec 26 2026).** *Evidence:* New Year's in Utah was on the radar from the Dec 22 brief, and no update mentioned parking. By Dec 26 Snowbird's Lower Gad lot was sold out Dec 28–31 and Jan 2–3 until the next release, while every day from Jan 4 through February was still on sale (its booking page, Dec 26). He had to remember it himself.
  *Proposal:* parking is now in the steps (`playbook/chase-rules.md`, "Utah parking"). When he takes lodging up again, give it the same shape: what to book, from when, until when it refunds, said from the first update that lists the trip. (Claude, Dec 26)

- [accuracy] **We grade how snow rode from forecasters' bulletins and leave out the people who skied it (critic note, Claude, Dec 26 2026).** *Evidence:* the Bridger-Teton center's bulletins said how the snow rode on few fresh days before 2022-23; its public field reports had words on the riding or the surface on 122 of 153 since, and with the bulletins 106 days could be rated (`research/backtest.md`, "Does 'cold and calm' pick the better-riding days at Jackson too?"). They showed Jackson's day measure holds and left its "cold and calm" flag undecided. *Proposal:* in spring, grade this winter's flag at Alta and Jackson on field reports as well as bulletins (first check that Utah's are as open and as dated).

- [accuracy] **We size a storm in inches, and inches say little about how it will ski (critic note, Claude, Dec 26 2026).** *Evidence:* 146 Alta storms of 20"+ since 2004-05, scored on a day measure that matched the avalanche forecasters' words (74% against 55% for inches; `research/backtest.md`, "Which past storms skied best, and could we have known?"). The winter's snowiest storm had the most good days in 7 of 20 winters, what luck gives. After the look: with neither warmth nor wind in the forecast 4 or 5 days out 75% skied well, with either 38%; Jackson 80 and 43%.
  *Tested Dec 26:* on 215 Alta days nobody had read, the one called cold and calm 4 or 5 days out was rated higher in 57% of pairs and lower in 17%, the rest level (70% with a tie as half, 90% 65 to 75; more forecast snow 47%). *Proposal:* a card, *working* at most, that gives each Alta/Snowbird storm at WATCH or higher a "cold and calm?" line beside its inches from 5 days out, worded "if it snows". It needs Aybars's yes. `pipeline/cold_calm.py` makes the flag from today's runs the way it was tested. (Claude, Dec 26)
- [accuracy] **For choosing chases, the bigger lever is a storm's size and warmth three days out, more than a cleverer rule for when to wait (critic note, Claude, Dec 25 2026).** *Evidence:* PLAN §35: with sizes known, being picky early beat going at the first 20" by about 14 inches of worth a winter (21 older winters); with sizes only forecast three days ahead, most of that went in a simulation, and six winters of real calls can't settle it.
  In those six, two of the three flops had the water and lost it to warmth. *Proposal:* on the scorecard, set our own three-morning totals at Alta and Rendezvous Bowl, called three days ahead, beside the same two ensembles' plain average, rules first, counts only until 20 storms. If ours is no closer, the brief's chase talk leans on more than it knows. (Claude, Dec 25)
  *Tested Dec 26 on six past winters, where our total starts only:* closer than the plain average at both, by 22% at Alta and 11% at Jackson (`research/backtest.md`, "Past winters played chase by chase"). The whole call still needs this winter's 20 storms.

- [accuracy] **A long snow or water record can change how it measures, and nothing here checks for it (critic note, Claude, Dec 26 2026).** *Evidence:* Alta's NOAA observer caught about a third less water from 1986-87 to 2006-07 and made a long-range signal pass a reviewed test (`research/backtest.md`, "What very long range signals say about our storms"). *Done Dec 26:* the records behind the rarity tables; nothing found is a reason to change a mark, short records not cleared (same file, "Is a rarity number skewed by winters when the record was measured differently?").
  *Proposal, still open:* before any other record of ten winters or more is read for a claim, run it through `research/record_steady.py` first. (Claude, Dec 26)
- [accuracy] **Do the mountain thermometers read about 2 F colder since 2023-24? (critic note, Claude, Dec 26 2026.)** *Evidence:* beside NASA's MERRA-2 all eight of our gauges with a 2025-26 winter fell; NOAA's observers at Climax, Brighton and Alta fell in part, Moran and Steamboat did not. If it is the gauges, more days count as "cold" in the climate table than used to (no rare mark moves by more than about an inch). *Proposal:* set them beside a second rebuilt record (ERA5) when next in this data; nothing before that. (Claude, Dec 26)

- [process] **`brief_check.py` asks for avalanche and road lines on a trip GO 6 days out, and for a place we just dropped (critic note, Claude, Dec 25 2026).** *Evidence:* the review rehearsal of PR 243: a Tier 1 GO six days ahead, and a GO bullet that still names the other state after its SKIP row, both drew the ask; SCAN.md wants those lines at 2 to 3 days. "Hold off on booking" also reads as a hold.
  *Proposal:* tie the ask to the live-trip rule (3 days or less) and to states whose call stands, in the next `brief_check.py` pull request. (Claude, Dec 25)

- [process] **We ended the brief without trying the scheduled task's own words (critic note, Claude, Dec 25 2026).** *Evidence:* PR 222 was rehearsed with redated files, not with the 5:15 pm prompt, which says to stop when there is no brief; the first run after it stopped in 20 seconds and its phone message blamed the morning run. A fresh worker given the prompt word for word showed the fix works in under a minute (PR 242). *Proposal:* any change to what a scheduled run reads or writes gets that rehearsal, the prompt alone and no hints, before its merge card; one line in `pipeline/REVIEW.md`. (Claude, Dec 25)

- [build] **The written update is cut by state, so no page can tell one storm's whole story (critic note, Claude, Dec 25 2026).** *Evidence:* on Dec 25 the New Year's storm was told in about six places in the app (headline, overall, on the radar, long range, next 15 days, Utah), and the seven tabs ran to about 70 phone screens. The v2 test copy (branch `redesign-v2`) tells it once, but its words (`v2/story.json`) were cut by hand from the 10 am update.
  *Proposal:* if Aybars likes v2, have each update write its storms, the next morning's call and the next decision as short fields of their own, checked by `brief_check` like the rest, before v2 takes live data. (Claude, Dec 25)
- [process] **A one-shot test can fail on its data source, not its idea (critic note, Claude, Dec 26 2026).** *Evidence:* §39's map correction was built on NCAR's copy of the European runs and judged on Open-Meteo's, which is 1 to 12% drier; the mark it missed was missed by about that much. The gap was measured before the score and written down, but no rule said what to do with it.
  *Proposal:* when a test builds on one copy of a model and judges on another, its rules say beforehand how a measured gap between them is allowed for, or the test waits until both sides use one copy. One line in `research/PLAN.md`'s ground rules at the next plan section. (Claude, Dec 26)
- [accuracy] **Raised to Rendezvous Bowl, the 15-day chart still leans with temperature at Jackson (Claude, Dec 26 2026).** *Evidence:* a step of 1.23 on its water mends the average and most of the range (`research/backtest.md`, "The 15-day chart at Jackson, raised to Rendezvous Bowl"), but storms colder than -11 C 400 m above the stake then hold about 0.80 of what fell (2,062 storm totals) and those from -9 C up 1.17 to 1.23 (944). A tilt fitted a winter out was steady (5 to 6% a degree) and did not cut storm totals' average miss, so it was not kept. Water or snow ratio: not known.
  *Proposal:* don't fit these six winters again. Read it on this winter's saved runs after Apr 30 2027, with the Bowl's own water beside (logged each morning since Dec 12), which can say whether water or ratio is short. (Claude, Dec 26)
- [process] **The app's numbers go live before they are graded at the stake they stand for (critic note, Claude, Dec 26 2026).** *Evidence:* the 15-day chart's Jackson factor was made at a gauge 1,400 ft below Rendezvous Bowl, the stake our calls are scored on, and the page said "tested on six past winters" on the strength of that same gauge. Against the Bowl it held 0.78 of what fell. The Total snow map and Alta's start had the same kind of surprise.
  *Proposal:* a new snow number names its stake, and its pull request shows it beside past reports from that stake, or says on the page that it hasn't been. (Claude, Dec 26)
- [accuracy] **The wind factors were learned on all hours, but people ski from 9 to 3 (critic note, Claude, Dec 26 2026).** *Evidence:* over six winters HRRR undersells A-Basin's summit from 3 to 8 am (measured 1.20 times HRRR) and not from 9 to 3 (0.96); the page's one factor, 1.16, made its ski-day wind 40% too strong on powder mornings. Copper leans the same way (0.86, 0.72), Winter Park hardly (`research/backtest.md`, "Is HRRR's wind on top right on past powder mornings").
  *Done:* daytime factors on the GO-day page for both (Aybars, Dec 26). *Since:* the storm maps at the six Colorado mountains, day and night apart (`research/backtest.md`, "Is HRRR's wind on top right for the storm maps"); no second factor for day passed the bar, though Copper still runs a fifth high by day. Alta, Snowbird and Jackson: Jan 25 (`TODO.md`). *Proposal:* after ten GO mornings, look once at the new factors at those two; Winter Park's wait is over.
- [accuracy] **A weather station's vane can be off for months, and then a right forecast looks wrong (critic note, Claude, Dec 26 2026).** *Evidence:* Highlands Peak's stood 55 to 132 degrees from Snowmass's in five of 18 months, and HRRR's direction there was called rough partly on that station. Raymer at Jackson sits 120 degrees off (`research/summit_test.py`).
  *Proposal:* before a station grades a direction, set its months beside a neighbor's and leave out those over 45 degrees apart, as part of the rule. Then ask Highlands once more on this winter's storms after Apr 30 2027, or sooner with Loge Peak's station as the judge; look at its new factor (0.60) the same day, since it may run low. (Claude, Dec 26)
- [build] **The avalanche center's own feed is far lighter than NOAA's, and A-Basin's summit station is back (Claude, Dec 26 2026).** *Evidence:* `app_wind.py` and `summit_wind.py` say that station stopped about Dec 12; both feeds have it again. The center's (`research/top_wind_winters.py`, `CAIC`) runs to today, equal to NOAA's to the decimal in the 397 hours of November and December both hold. A half month of one station is under half a megabyte; NOAA's is 33 MB an hour and two days late. It is the feed behind the center's public page, needs no key, and has no terms that we found.
  *Proposal:* `summit_wind.py` reads the center's Colorado stations there, and the rest from NOAA as now. (Claude, Dec 26)
- [accuracy] **13 tries at tuning the 15-day chart didn't make storms land closer by the 1% the rules asked; new forecasts might (critic note, Claude, Dec 24 2026).** *Evidence:* PLAN §25: 13 changes to how it turns the European and American ensembles into amounts and odds, none kept. Its size score, 44.2, sits where a chart with exactly honest odds would (41.6, give or take 4).
  *Proposal:* leave its recipe alone this winter. One next round, rules first, when the AI ensemble has two winters (May 2027): check the European's near miss (0.7 to 0.3, +0.7%, better in four winters of four) on 2022-23 and 2025-26, not read for this question, then how much the AI should count, on its own two winters. (Claude, Dec 24)
- [accuracy] **The storm maps' wind score orders ground by storm snow at three places of four, but which side the wind loads is still unproven (critic note, Claude, Dec 24 and 25 2026).** *Evidence:* 0.42 at Izas, Spain, 0.07 at Davos, Switzerland, 0.39 in Idaho, and 0.32 on three storms in California's High Sierra with NASA scans 6 to 9 days apart (rule first; project files `wind-loading/single-storms/RULE-19.md`). There the true wind beat all 7 made-up directions, but with sun, facing and hollows taken out it led the opposite wind by 0.063, and the bar was 0.07. These storms came from the southwest, so the loaded side is also the shady side. The ski advice and the snow bands both lean on this score.
  *Proposal:* leave the score and the bands' small lean (15% at most) as they are, still marked experimental; in those storms the most loaded third gained about 5 to 17% of the storm more than the least, once sun and shape were out. Don't test more southwest storms in spring: they can't settle it. The next one needs a cold storm with north or east wind and scans within about a week, so check each new Mores Creek pair this winter for that. (Claude, Dec 25)
- [accuracy] **Past winters can't tell us how to correct today's NBM at Alta (critic note, Claude, Dec 25 2026).** *Evidence:* the idea was to start an Alta number one to three days out from NBM's water, raised by one factor, times a temperature-based snow ratio. Not run: the archive is NBM v4, and v5 (May 2026) carries about 0.65 of gauge water in the six-hour field that ran level in v4; none is shown past 36 h, so days 2 and 3 have no live input. Collins got 1.76 down to 0.84 times NBM's snow by winter, so a factor from other winters is badly placed anyway.
  *Proposal:* don't backtest it again. For the next morning only, log v5's hourly water times the ratio beside the three-model average, rules first, from the runs already saved on `runs-2026-27`; one winter is a description, not a verdict. (Claude, Dec 25)
- [accuracy] **Snowfall in inches by area isn't supported yet: the first check failed (critic note, Claude, Dec 24 2026).** *Evidence:* the storm maps' wind score plus height, turned into inches, was run once on five 2 to 6 week stretches of laser-scanned snow at Izas, Spain (rule first). It leaned the right way in all five (rank correlation 0.28 on average), but the true wind beat at least 6 of 7 wrongly turned winds in 1 stretch, 3 needed. A typical miss was 0.92 of the storm total. The wind gauge there sits in the basin. Whole-winter tests never asked whether the wind's side matters in a single storm.
  *Proposal:* keep inches out of the live maps and briefs. Get true before and after storm scans (Hintereisferner, Feb 6 to 9 2021, on request; A-Basin's from Jeff Deems; NASA's Mores Creek flights every 12 days or so in winter 2025-26, free login), write the rule before opening them, and score "which areas are deeper" apart from "how many inches". Files: project files `wind-loading/inches/`. (Claude, Dec 24)
- [accuracy] **What makes heavy half days at Alta so dense is still open (critic note, Claude, Dec 24 2026).** *Evidence:* PLAN §24: Utah's straight line with temperature is most of the fault, and its correction is live for a run's first 84 hours (PR 229). At the same temperature snow per inch of water still falls about 8% with each doubling of water, and a standard settling law explains about 1%. So boards of 1"+ of water read about 15% above the stake with the correction.
  *Proposal:* keep it out of the chart (Aybars is fine leaving settling out, and the forecast's water can't be trusted for one day). Two checks could name the cause: Alta's or Snowbird's hourly snow-depth sensor through a storm, where settling shows as depth lost between showers; and whether hard snowfall per hour, not the board's total, goes with the density. Where our own number for a big Alta storm starts from water one or two days out, try 10 to 1 for a day with an inch or more, on past calls; rule first.
- [accuracy] **The RRFS chart's own snow ratio looks too fluffy for Alta, and it is a third of our next-morning number (Claude, Dec 24 2026; tested Dec 25).** *Evidence:* PLAN §27: on the stake's own water its usual 16.3 misses by 7.33" a storm, ours by 2.31"; its ratio is a different method, so §24's bend can't go on top. Whether the three-model average gains is not known (12 past storms).
  *Proposal:* the one read by Apr 30 2027 (`TODO.md`); until then nothing changes. *Apart from that:* when this winter's saved 15-day chart runs are graded at the stake (item below), grade the first 84 hours with the bend and with a flat 0.90 side by side (a saved run turns from one to the other by its own ratio, `app_radar.factor_added_up`).
- [accuracy] **Hollows may beat the wind simulation in the storm maps' slope score, but only Jackson, Alta and Steamboat ski days can show it (Claude, Dec 24 2026).** *Evidence:* the locked test on five fresh NASA flights (Maroon, East and Taylor creeks, 2018 and 2019; read once, `storm-maps` branch `make/RULE-10.md`, `make/result-2026-12-24.txt`): today's mix of terrain rule and WindNinja matches late-winter snow depth better than the terrain rule alone at all three (+0.047), so the mix stays; the terrain rule with an index of hollows beats the mix at all three (+0.040, 90% range +0.028 to +0.052). That is whole-winter depth, not one storm: built as a trial, the hollows version cares less about the wind's side and fits the local claims slightly worse (6 against 7 to 8 of 9). Aybars kept today's.
  *Proposal:* `make/RULE-13.md`, written before any such storm: the two order areas oppositely only at Jackson (SW, W, NW winds), Alta and Snowbird (SW, W) and Steamboat (W). After a 6"+ windy storm there, ask Aybars which of the named pair had more snow; no change before five answers. The Colorado day-trip mountains can't settle it. Replaces two Dec 24 items. (Claude, Dec 24)
- [accuracy] **The 15-day chart's inches at Alta run high in warm storms, days ahead (critic note, Claude, Dec 26 2026).** *Evidence:* six winters, storm totals first due 3 to 8 mornings out, the middle of its European and American averages rebuilt (no AI ensemble): right on average (0.97 of what fell), but at -7 C or warmer 400 m above the stake 1.44 times what fell, with 26% of reports above it; too much water and too high a snow ratio (`research/backtest.md`, "Where our snow number starts"). Past a run's first 84 hours the chart takes a flat 10% off, not the bend with temperature. The app prints these inches with no word about warm storms.
  *Proposal:* (1) until it's fixed, the app says so when a storm at Alta is that warm; words and place are the app thread's, on Aybars's yes. (2) After Apr 30 2027, rules first, grade this winter's saved runs at the stake with the bend carried past 84 hours beside the flat 10%: the six older winters are read for this, and §24 found no gain at 6 and 9 days on another model. Until then the most likely in an update doesn't start from the chart. After April, add winter 2026-27 for the AI ensemble's own factor and its first grade past day 8. (Claude, Dec 24 and 26)
- [accuracy] **Our odds of a big storm run a little short at Alta; the mend is on trial from January 4 (Claude, Dec 26 2026).** *Evidence:* `research/backtest.md`, "Do our odds of a big storm run short?": 12"+ came about 5 points more often than said on 15 winters nobody had read for this, 10 on the six recent ones. Starting Alta's call at the middle of the 15-day chart's two lines, today's start staying in storms of -7 C or warmer, gives one set of numbers there and is about as good, not sharper: 53% said and 56% came on the recent winters, about 3 points too much on the older ones, with a somewhat larger miss. At Jackson the shortfall isn't settled; a lean of 3% a degree passed its marks, but a wider check after the result takes most of its gain away.
  *Decided:* Alta's as a trial (Aybars, Dec 26); Jackson's stays out. Both are graded on this winter's saved runs from Apr 30 2027 (`TODO.md`).
- [process] **Rules that fit a number should also try the number that would go live, on every winter in the test (critic note, Claude, Dec 26 2026).** *Evidence:* §46 scored Jackson's lean on older winters at a level made for them (0.88) and on recent ones at theirs (1.10), and passed it on the two together. At the 1.10 that would go live, the older winters came out 3.4% worse. Two blind reviews of the rules missed it. *Proposal:* one line in `pipeline/REVIEW.md`'s checks for a new test: "is the exact number that would go live scored on every group of winters?" With the next edit to that file. (Claude, Dec 26)
- [accuracy] **The storm maps' picture is now ahead of their advice (critic note, Claude, Dec 24 2026).** *Evidence:* the maps draw measured trees, but the Sun view and the flat-light plans still use the old tree maps, though trees take 17 to 25% of direct sun on Copper's open runs. The light is Dec 24's sun all season. A fuller 3D wind simulation was checked at three Jackson stations and not used: it missed the wind's side by 85 degrees, the live wind by 92, a straight wind by 83 (`storm-maps` branch, `make/RULE-11.md`), so below the top we don't know which way the wind goes, and half of each slope's score still rests on that wind.
  *Tried Dec 24, rule first* (`make/RULE-12.md`): tree shade is now in the Sun colors. Not in the ski plans, whose first picks move with the guessed light through the crowns (steady at 7 of 9 maps, 8 needed), and not in the flat-light advice, where Parsenn Bowl read 63% tree-lined against a 60% limit.
  *Proposal:* (1) before a new try at flat light, get a few places judged by someone who has skied them; (2) redo the light by late January; (3) after the next windy storm, name two open areas before Aybars skis and ask which had more snow, which is the only check on lower slopes we can get this winter. (Claude, Dec 24)
- [build] **The score guard lets a ledger's last column be renamed by adding letters (second review of PR 207, Claude, Dec 24 2026).** *Evidence:* `keep_scores.py`'s fast path compares only how the header starts, so `v` to `v2` passes. No code renames one today. *Proposal:* compare the whole header, or the header plus a comma, with the next edit to that file.
- [accuracy] **The drive home is the weak half of the road forecast, and the passes are estimates (critic note, Claude, Dec 24 2026).** *Evidence:* `research/drive_check.py`, Dec 2024 to Feb 2025: at 4 am the levels "likely" and "possible" caught only 54% of the snowy hours from noon to 3 pm, against 98% going up. Berthoud and Loveland Pass have no pavement sensor; estimates of hidden high sensors were right on snow 72% of the time, but only 40% at Vail Pass. *Proposal:* read COtrip's road reports and cameras again about 11:30 on days Aybars skis; after about ten ski days, set their own word on the drive beside it. Dec 22 was the first such check, and it was wrong in Denver. *Dec 25:* the sensors at about 10 am help a lot (`research/PLAN.md` section 28): in a winter not seen before, "likely" and "possible" caught 79% of the snowy afternoon hours instead of 64%, and "possible" was snowy 52% of the time instead of 25%. Nothing tried at 4 am helped. The passes and other spots without a sensor still go by the forecast alone going home.
- [accuracy] **The live Utah RRFS test could credit the Utah chart with what any average would do (critic note, Claude, Dec 24 2026).** *Evidence:* in the backtest of past RRFS snow, averaging it with NBM was closer than NBM one day out (23 storms to 8), but by 0.1" of median miss, while Utah's ratio was not shown closer than RRFS's own snow (11 to 16). No other average was in the plan, so the reading can't say whether RRFS mattered; looked at afterwards, HRRR and NBM went 23 to 11 and all three 24 to 5 (`research/backtest.md`, "Past RRFS snow at Utah's ratio"). `research/PLAN.md` §11 has part of the same gap where it counts. Its pair 3 sets UHN against HN, so the chart is tested on top of an average, and outcome 1 takes UHN if that passes. If it doesn't, UN can still be the outcome for beating N, and UN is never set against HN.
  *Proposal:* before §11's first look (likely Mar 10 or Apr 10), add UN against HN on the same mornings as a printed description, with no vote on the outcome, and have outcome 1's proposal say which average did better. Both averages are already defined there, so no new mix or download. A §11 change, so a reviewed PR and Aybars's yes, while the page still holds counts only.
- [accuracy] **Steamboat's summit stake may be described wrongly in `pipeline/obs.json`; Winter Park's 4 pm wipe there looks right.** *Evidence:* the resort's cams page says its stake is wiped at 4 pm from Dec 15 (scouting, Dec 23), as `obs.json` has it; the noon in OpenSnow's label and in a search copy ("around 12pm starting November 13, 2026") looks like the early-season time. Steamboat's page puts the top cam at 10,384 ft, cleared 4 pm (same scouting); `obs.json` has about 10,580 ft and 5 am to 5 am. Both pages are closed to bots, so neither was reread. *Proposal:* Aybars or a browser he runs opens the two pages once; then fix `obs.json` in a reviewed PR, since the clear time sets which hours a report covers. Replaces the Dec 21 noon item. (Claude, Dec 23)
- [accuracy] **The app draws RRFS fainter past 24 hours; a second day still needs evidence (critic note, Claude, Dec 23 2026; trimmed Dec 24).** *Evidence:* "Hour by hour, short range" keeps its 60 hours, with those more than a day after the run began drawn fainter. The ground is thin: an expert's word (`playbook/model-trust.md`, "Inside 60 hours") and a backtest that showed no help from RRFS on day 2, which is not the same as showing it is worse there (`research/backtest.md`, "Past RRFS snow at Utah's ratio").
  *Proposal:* draw day 2 in full again only if a test shows skill there. None is running: the live test (`research/PLAN.md` §11) grades the first morning only. For the process: before a model gets a place in the app, name the evidence for that lead time in the PR.
- [process] **Nothing checks the app's words for density (critic note, Claude, Dec 23 2026).** *Evidence:* the first 5:15 pm update passed `brief_check.py` with 64 to 75 numbers in each state's Why. *Proposal:* `preflight.py` names a Why bullet with more than about five numbers. Look at a week of updates first, so the limit fits. (Claude, Dec 23)
- [accuracy] **The storm maps' "Dec 24" snow button goes stale with the next storm (critic note, Claude, Dec 25 2026).** *Evidence:* it is fixed pictures from one day's station depths; every new date is a redraw of all eight mountains, which adds well over 100 MB to the branch's history. *Proposal:* have the page show each station's depth now beside the buttons and point to the closest one, which needs no redraw.
- [process] **We checked the drawn snow for gullies and never for cliffs (critic note, Claude, Dec 25 2026).** *Evidence:* the midwinter snow buried about 9 in 10 cliffs of 10 to 30 feet at Alta/Snowbird and Jackson; three reviews compared new with old and none compared either with the bare scan. Aybars found it. *Proposal:* before any redraw goes live, count short cliffs against the bare ground (project files, sharper-terrain/cliffs/cl.py).
- [accuracy] **The storm maps' gullies are measured on one April (critic note, Claude, Dec 24 2026).** *Evidence:* the old by-eye rule failed against NASA's 3 m snow depth and was replaced on six mountains (storm-maps `make/look/RULE-gullies.md`), but the flights are from April 2019, a big year, and the page draws an average February 1; A-Basin has now been read several times. *Proposal:* check the rule on a midwinter flight at a mountain it hasn't seen before using it for this season's snowpack.
- [process] **I built a guard on a rule Aybars never set (critic note, Claude, Dec 24 2026).** *Evidence:* the ban on lodging and booking notes was ours (PR 187); PR 215 then took three revisions and four reviews to enforce it, and Aybars turned it down in one line. *Proposal:* before building a check, find the `DECISIONS.md` line behind the rule it enforces; if there is none, ask first.
- [process] **We built a grading rule before the plan it grades was settled (critic note, Claude, Dec 23 2026).** *Evidence:* PR 164 (evening edition) took three reviews, merged at 9:48 am, and PR 176 replaced it by evening, because the app went from one evening write-up to two updates a day at 10:43 am; a late-forecast path was built and shelved in between. *Proposal:* when a rule depends on how often or when we write, put the schedule to Aybars as a card first, then build the rule. (Claude, Dec 23)
- [accuracy] **Snowbird's OpenSnow number and its own page disagreed by 4" on a storm morning (spot-check mismatch, Dec 23).** *Evidence:* OpenSnow's snow-report showed Snowbird 14" in 24 h, "Reported at 5:38am"; snowbird.com showed 24 Hour 10" and Overnight (4 pm - 9 am) 4" at its 06:00 update, base 62" vs 59" (`live/reported_check.csv`). OpenSnow's 5-day total (21") equals 7" + 14", so its 14" is not a 48 h figure. Alta, next door, reported 12". *Proposal:* keep the logged 14" (the scored source is OpenSnow's page); at the Christmas storm check both again, and if Snowbird's own page keeps differing on snow mornings, note in `pipeline/obs.json` which number Snowbird's "report" means. Snowbird is not a scored stake, so no score moves. (Claude, Dec 23)
- [accuracy] **Wind-loading maps look more certain than their evidence.** *Evidence:* a 3D page now colors eight mountains by which slopes a storm's wind likely loads or strips. Against a NASA snow-depth flight (Apr 19 2019) the method barely passed at Copper and failed at Breckenridge and A-Basin (averaged with a WindNinja wind simulation it now matches better, correlation 0.18 to 0.24 over the three, mostly from Breckenridge; A-Basin still weak), and that whole-winter depth can't separate wind from sun or say anything about one storm.
  Local claims written down first mostly fit (Spaulding, Highland Bowl), but they are few and vague. A different model reviewed it Dec 23: the 2019 check and the sun hours reproduced, eight of its eleven points were wrong wording, ratings or names, now fixed on `storm-maps`; turning the wind 20 degrees flips 3 of 1,184 area readings from deeper to thinner (Spaulding, North Pole, Lenawee), but one full 45-degree step flips 48 of 592. *Proposal:* it goes into the app now, labelled experimental (Aybars, Dec 23); keep it out of briefs, and keep the label, until some ski days are behind it. Before a day after a windy storm, name two open areas, one likely deeper and one thinner, ask Aybars which was, and log it. Read it after ten such days; if it is right no more than about half the time, drop it. Two gaps: speed on top is only corrected at Copper and Berthoud Pass, so elsewhere the maps should follow wind direction only; and which blues are usually groomed is unknown, since the page has one morning's list. The resorts' lists (`make/resort.py` on branch `storm-maps`) should be saved once a day, and after about 20 mornings the page can say "groomed most nights". A third gap: the wind simulation gives a flow and its exact reverse the same speed everywhere (it has no eddies behind ridges), so all of its windward and lee difference comes from the drift step and the terrain rule; the summit-wind stations can test it. The page now scores each snowy hour by its own wind (`make/RULE-7.md`), so a front that turns the wind is no longer averaged away. That is reasoned, not tested on snow, and HRRR's direction was right in 76% of November and December hours when the wind turned against 92% when it held (PR 186; six stations, not Highlands). On six winters in Colorado HRRR's turns are neither early nor late, but it has under half of those a station measures, often a weaker swing (`research/backtest.md`, "Does HRRR turn the wind early or late at the Colorado mountains?"). The page says a turn can come about 3 hours early or late, and warns at Steamboat in southwest wind, where the station on top read near south (HRRR's side right in 11 of 44 hours); a fixed correction is for the Jan 25 check too, so days after a front are the ones to doubt first: when logging a ski day, note whether the wind turned, and compare those days apart. (Claude, Dec 23)
- [accuracy] **`fam_total.py` can print NO FIGURE where a range is right.** *Evidence:* when a wide hidden-line reading contradicts the clear readings beside it, the total is dropped (PR 165 review, made-up files only; none in 2,072 real totals).
  *Proposal:* no work until a brief hits it; then fall back to the range the clear readings allow, and add the case as a test. (Claude, Dec 23)
- [accuracy] **On the scorecard, resort-point water is graded against the wrong gauge for two hills.** *Evidence:* Winter Park's resort point is 9.0 km from its only gauge, at Berthoud Pass; A-Basin's
  two gauges are averaged, though Grizzly Peak is 2.2 km from the resort point and Loveland Basin 1.5 km from the plume site (`research/PLAN.md` §18). A miss there can be distance, not the model.
  *Done Dec 25:* in the scorecard's two two-point tables each line's water is graded only at gauges within 2.5 km of its own point (`pipeline/score_forecasts.py` header, "Water by gauge"): A-Basin's resort at Grizzly Peak, its plume site at Loveland Basin;
  Winter Park's resort and Copper's plume site, with no gauge that near, print distance and count and no statistic. *Left:* the pooled RRFS and HRRR tables and our own calls' water still use the mean of a site's gauges, and A-Basin stays out of the pooled numbers; letting it in at Loveland Basin changes a declared population, so that is for after Jan 3.
  With both lines at different gauges, A-Basin's two water lines no longer compare the two points. At the Jan 3 review, the main RRFS and HRRR lines still set A-Basin against the mean of both gauges: no verdict on that hill from them.
  *Also Dec 25:* Winter Park's resort water has a table beside the observer in town, 1.4 km from the models' point but about 1,200 ft below the stake (`pipeline/score_forecasts.py` header, "Observer in town"). It shows which model follows the ups and downs, not whether amounts are right; from 20 mornings, about Dec 31. (Claude, Dec 23)
- **[accuracy] Flat light: tree and aspect tips, and a check on his own days (Aybars asked, Claude, Dec 23 2026).** *Evidence:* the app now reads flat light from HRRR's direct sun (`pipeline/app_light.py`), which passed its check (`research/light_check.py`). An hour it calls flat was flat 5 times in 6; an hour it gives sun was still flat about 1 time in 3, so "good light" is the weaker word.
  Aspect should matter most under clear sky or thin cloud (near the solstice the noon sun is about 27 degrees up at 40 N, so a north face steeper than that gets no direct sun) and little under thick cloud, where trees do (`playbook/chase-rules.md`, "Storm days need trees"). That is reasoning, not data; shaded groomed snow did show about 9 times less contrast energy than sunlit in one study ([Harrison 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6463239)).
  *In the storm maps since Dec 23, experimental* (`storm-maps` branch, `make/RULE-8.md`): on hours called flat the plan goes by trees beside the runs, not aspect; no source found says aspect helps in flat light. Aybars wanted the tips now, so they came before the ten-day check.
  The weak part is the tree reading: a 100 m average that only loosely matches aerial photos (correlation 0.30), can miss a thin strip and can count open ground beside forest. The finer reading put trees in known open bowls, so the coarser one was kept, a choice made after seeing the picks.
  *Proposal:* ask how the light was with each ski-day answer, and on a flat day whether the area the map named was easier to see in; after about ten days, compare, and drop the tips if they don't hold. (Claude, Dec 23)
  *First day, Dec 25, Winter Park (Mary Jane), a sunny one:* the evening-before update said sunny with good light all day, light wind and highs in the mid-20s. He had strong sun until clouds and flurries up high near 1 pm, and low 20s. Right for his hours, too sunny for the afternoon. *Also proposed:* the app's day picks and light words read 9 am to 3 pm; he usually skis 9 to 1 (`playbook/chase-rules.md`), so weigh those hours first and name a change after 1 pm on its own. (Claude, Dec 25)
- [accuracy] **The storm maps can know the wind's side at most mountains, and its strength at fewer.** *Evidence:* `research/summit_test.py`, end of file (Dec 23; one fall and half a December). HRRR's direction passed at Alta, Snowbird, Jackson, Snowmass and Loveland Pass (for A-Basin), fell just short at Steamboat (76%) and failed at Highlands. HRRR's speed passed at Loveland Pass, and thinly at Steamboat and Snowmass; at A-Basin's own summit station, printed only, neither held. Averaging HRRR with NBM, each corrected at the station, cut the average miss 12%. WindNinja's ratios, on HRRR alone at Jackson and Alta/Snowbird, cut it 18% at spots treated as having no station, about 8% without the two sheltered ones. Hours of 25+ mph are under-called at most places, worst in Utah.
  *Proposal:* on the maps, take direction from HRRR and strength from HRRR and NBM averaged, spread by WindNinja, shown as light (under 10 mph), moderate or strong (25+) and never as mph by spot; mark Highlands a rough guess and Steamboat's side less sure; say the top may blow harder than shown, above all in Utah. At Alta and Jackson the three words do no better than the November mean's (right in 65 hours against 68, and 91 against 89). Check again on readings from Dec 24 on (`TODO.md`). Raymer is a poor check of Jackson's wind: its direction sits about 120 degrees off HRRR's, while the tram top agrees. (Claude, Dec 23)
- [accuracy] **HRRR's mountain wind is better read on the highest ground nearby, and the University of Utah's corrected wind beats ours on top of Alta.** *Evidence:* `research/high_cell.py` (Dec 23): at the highest HRRR cell within 6 miles, December's average miss at six stations was 8% lower than at each station's own cell, and direction held; worse at Loveland Pass. Highlands, looked at first and so not a test: miss 4.9 mph against 8.7, direction 48 of 62 against 38. `research/utah_wind_product.py`: Jim Steenburgh's group's forecast for Mt Baldy missed by 6.4 mph on 123 December hours, against 9.1 for HRRR with our factor, and caught 22 of 40 hours at 25+ mph against 10. The rule covered his speed only; his direction was right in 99 of 108 hours, HRRR's in 102. The Weather Service's drawn wind direction does not help: right in 432 of 578 hours against HRRR's 507, and no use as a warning (`research/nws_wind_direction.py`).
  *Proposal:* on the maps, Alta's top wind speed from his table (hourly, 48 h), with HRRR when it is missing; elsewhere read HRRR at the high cell with its own factor, except A-Basin and Jackson, where the own cell did better (choosing by mountain is after the result; most of the gain is Snowbird's, and without it the pass fails at -2.7%); keep Highlands marked untested. Check all of it on new days Jan 25 (`TODO.md`); the Colorado mountains were done on past winters Dec 26. (Aybars asked, Claude, Dec 23)
- [accuracy] **HRRRCast, NOAA's experimental AI HRRR, is saved but untested.** *Evidence:* its bucket keeps a run about two days, so `pipeline/summit_wind.py` saves its 80 m wind and water at our stations to `cast/` on `summit-wind`. *Proposal:* once 30 whole runs are saved, test it beside HRRR by the test 3 rules in `research/summit_test.py` (PR 184), and use it nowhere before that. (Claude, Dec 23)
- **[build] The app can't see a closed road, and its nice / OK / rough cut-offs are untested (Claude, Dec 22 2026).** *Evidence:* road closures, not snow, spoiled the Jan 2024 Utah trip (`playbook/chase-rules.md`), and COtrip and UDOT give road status to programs only with a free key, so the page shows NWS alerts and links out.
  The cut-offs (`pipeline/app_days.py`) are common-sense numbers set before any day was tagged; the one check so far is that they agree with the Dec 22 brief's words. *Proposal:* ask Aybars at the Jan 10 review if a COtrip key is worth ten minutes of his time; compare each `did` note that mentions wind, cold or light with that day's tag, and move a cut-off only after about ten.
- **[advocate] The web app should earn its place or shrink (Claude, Dec 22 2026).** *Evidence:* it was built so Aybars stops opening WeatherModels and OpenSnow
  for details, and nothing measures that. It also puts five models side by side with our call, which can pull a decision toward the wettest one: on its first
  day the American members had 19" for Alta's Dec 23 report, and the NBM 5". *Proposal:* at the Jan 10 review, ask which sections he used and what he still opened
  elsewhere; cut what went unused, and add only what sent him away. Once the scorecard has a first reading, show each model's record at that resort beside its number. *Dec 22:* first answer: he still opened WeatherBELL's European run for the storm track; now in the app. *Dec 22, second look:* the paragraphs he asked for (`live/overview.md`) add a daily writing step to a scan that already skips some; if they are missing or just repeat the brief by Jan 10, drop them.
- [accuracy] **The ensembles warn of big days NBM misses, and the brief never says when they do.** *Evidence:* six winters (`research/backtest.md`, "Do the ensembles warn of big days?"): with ECMWF and GEFS a quarter or more above NBM (both corrected), big misses at Alta came 31% of the time against 13%, 1 to 2 days out; Jackson and Colorado 8% against 7%.
  A quarter above NBM on a Utah chart is not the same thing: it was met on 6 of 13 windows this December, against 18% in the test. *Since:* rechecked on NBM's snow at Alta, where the last two winters alone don't show it; logged daily and not shown (Aybars, PR 157). *Proposal:* score it by Apr 30 2027 or at 20 warned rows (`TODO.md`), and only then ask whether it belongs in a brief. (Claude, Dec 22)
- [accuracy] **The new week-out ranges are tested on water, not on our own snow calls.** *Evidence:* `playbook/model-trust.md`, "Ranges widen with distance": past gauges, 3-morning totals only; snow adds the ratio's doubt, and our most likely may be better or worse than the
  ensemble's middle. *Proposal:* at the scorecard's first reading, set the range hits of its 4 to 7 day slice beside 80%, before and after method m9; until then nobody tunes the shares. (Claude, Dec 22)
- [accuracy] **The past winters hold too few storms for most wind claims.** *Evidence:* of six claims tried at three mountains on 2021-26, one passed (A1), one was too thin. A real 25% miss
  would have passed 7 to 9 times in 100 for A2 (`research/PLAN.md` §15) and 7 to 21 for A1 (§12); a 50% miss 24 to 52 and 24 to 70. Each round costs a design, a scorer and two reviews. *Proposal:*
  before the next claim is designed, work out its counts and its chance of passing on invented reports, and put that to Aybars first, so a round likely to end in "not shown" is his choice. (Claude, Dec 22)

- [accuracy] **The Dec 20 review summary combines NBM pairs the scorecard now declares incomparable.** *Evidence:* the review line reports “1.6 vs NBM 1.5” across five scored snow calls. The current scorecard correctly separates two resort-point pairs (our mean absolute error 2.0" vs NBM 2.5") from three old plume-point pairs 6–8 km away (ours 1.3" vs NBM 0.7"). Combining them can reverse the baseline comparison and violates the matched-pair rule. *Proposal:* replace that review sentence with both labelled figures and keep future review summaries split until the old rows are validly backfilled. (ChatGPT, 2026-12-22)

- [process] **What is left of the scan's ten open points.** The ten have one wording each since Dec 23 (`pipeline/SCAN.md`; why: `SCAN-NOTES.md`). *Evidence:* not
  settled by wording: (a) whether a scheduled run can open the project-memory file, which nothing in the repo shows; (b) no page is set for Utah's I-80, and COtrip failed
  from the cloud run on Dec 21; (c) (6) is settled, but `brief_check.py` doesn't look for the avalanche line of a live trip whose call is SKIP (Jackson,
  Dec 22), or for its blind row; (d) a trip's inches are one rough figure he gave for Tier 1, used for Tier 2 as well. *Proposal:* (a) shows in Data gaps within a few
  runs; Claude proposes one wording for each of the others in one PR, with a method bump if a read changes. (Claude, Dec 22)
- [process] **The Dec 22 morning scan skipped steps; `brief_check.py` now catches one of the four.** *Evidence:* its brief against the dry run's, from the
  same saved data. Caught since Dec 23: no line for A-Basin, Copper or Snowmass. Not caught: (a) no Alta plume image though `alta.md` said SKEW (the dry run saw two
  clusters): the step says to open the image, never to write that it was opened, and `alta.md` isn't among the files the check reads; (b) no avalanche line for
  Jackson at 3 days: a SKIP, so it waits on (6) above (a Tier 1-2 WATCH that close is checked); (c) no Colorado plume montage: same as (a). *Proposal:* have the footer say
  "Alta plume: two clusters / one / not opened, why" and `issue_record.py` keep the SKEW flag, then check it; settle (6); and watch the first week
  under the Run order. (Claude, Dec 22; updated Dec 23)
- [process] **Seth's Facebook went unread on Dec 22: Claude in Chrome did not answer.** *Evidence:* the Dec 22 brief's data gaps; his site's
  newest post is Dec 18. *Proposal:* retry at the next scan; if it fails again, ask Aybars to check the extension. (Claude, Dec 22)
  Dec 23: failed again (the extension's tab lookup did not answer in 8 s); asked Aybars in the brief to check that Chrome is open with the extension. (Claude, Dec 23)
- [accuracy] **Our NBM water changes meaning at 36 hours, so a storm can seem to grow just by getting closer.** *Evidence:* NBM stores water
  by the hour and in six-hour totals. In v4.3 the two agreed on the days checked; since v5.0 (May 5 2026) the six-hour totals run lower. Wet days Nov 1 to
  Dec 20 2026 (HRRR and GFS average 0.10"+ at the gauges), same 12z runs, share of gauge water, six-hour / hourly: Colorado 0.79 / 1.04
  (12 days, about 115 gauges; on the 9 days under 0.3" 0.59 / 0.93), Alta 0.65 / 0.98 (15 days, 10 gauges), Jackson 0.69 / 1.10 (4 gauges; the 11
  of its 18 days that were wet at Alta too). The feed (Open-Meteo, `pipeline/fetch_nbm.py`) matches the hourly amounts inside 36 h (five
  Colorado sites 6.44", hourly 6.15", six-hour 3.66") and the six-hour ones at 37 to 72 h (1.69", six-hour 1.75"). **The feed part rests on
  one storm, Dec 21 to 22.** Snowfall splits far less: six-hour 0.89 to 0.92 of hourly at the resorts, 0.93 to 0.97 last season. Two to
  three days out in Colorado, six-hour NBM gave 0.65 of gauge water (0.80 last season); a fall beyond GFS's own is not shown. No NOAA
  explanation found. *Done Dec 22:* `latest/nbm.md` leaves out NBM water past
  36 h of the run and gives no several-day water totals (`DECISIONS.md`). NOAA's hourly files end at 48 h, and NBM's 24 h mean was no
  stand-in 2 to 3 days out (share of gauge water: Colorado 1.11, Alta 1.43, Jackson 1.60). The feed's snow past 36 h is NBM's own
  six-hour snowfall, not worked out from the water (32 site-days of one run, all within 0.6"). The jump on
  this week's two storm mornings (Dec 22, 23; five Colorado sites, runs at 37 to 59 h against 36 h or less): water 1.30" to 1.49" and 0.90"
  to 0.88" while NBM's snow fell 25.0" to 23.5" and 13.0" to 10.4", so water per inch of snow rose about 22% both times. *Proposal, still open:* (1) recheck the feed on
  ten more storms (`runs-2026-27` keeps the runs), first look at the Jan 10 review; if the two waters agree again, put the later
  water back; (2) any new NBM fetch names the record it reads; the scorecard still compares us with NBM water past 36 h, now with
  a line saying it runs low: decide at Jan 10 whether to drop those pairs. (Claude, Dec 22)
- [accuracy] **More Alta winters may well not settle who is nearer; HRRR's low lean is the usable find.** Two measured winters gave 30 or 31
  storms that weren't ties (`research/backtest.md`, "Measured nights at Alta"). At one cell, a model that truly wins 65% of storms would reach
  P under 0.05 at most about 36% of the time on two winters, 48% on three and 56% on four (at 70%: 59%, 75%, 84%). HRRR ran about 2" low
  at 3"+ in both. Proposal: a one-line note beside HRRR's Alta number, asked at the Jan 3 review (`research/PLAN.md` §31); don't pull 2020-21 and 2021-22 NBM (PLAN §10 leaves
  seasons before the July 2022 patch out of readings); add 2024-25 and 2025-26 if the board numbers turn up cheaply. (Claude, Dec 22 2026)
- [accuracy] **At Arapahoe Basin and Copper, HRRR's snowfall sat farther from the report than the same hour's NBM.**
  `research/backtest.md`, "Short range against NBM, same time": the morning before on 3"+ days, HRRR against NBM block votes 17/42
  [19/39] at Arapahoe Basin and 22/34 [23/33] at Copper (a description; not a pass for NBM), and the Colorado pool's lean to the
  HRRR + NBM average is Steamboat's alone. A newer NBM run at the resort also sat nearer than a 6 to 18 h older one by itself.
  What would make HRRR "timing only" there, and where the evening NBM's run and age are already on file: `research/PLAN.md` §31.
  Close at the Jan 3 review. (Claude, Dec 22)
- [accuracy] **By Jan 3 the resort snow grades will rest on dry mornings.** *Evidence:* Copper and A-Basin have 8 counted reports so far (Dec 15 to 22;
  Dec 12 to 14 are `history` rows and don't count), and 3 of the 8 had any snow (`live/reported.csv`). The scorecard's "RRFS and HRRR at two points"
  prints an average error at 20 rows, dry mornings included, so it can look good on days nothing fell. *Done Dec 23:* each line shows how many
  of its days it fell ("With snow or rain": mornings with 1"+ reported, or observed water of 0.1"+). The forecast is left out so a site's
  two snow lines share one count (each water line counts at its own gauges since Dec 25). No winner from fewer than 20 snowy mornings: `research/PLAN.md` §31. (Claude, Dec 22)
- [accuracy] **Three Colorado resorts are still read 6 to 8 km off outside the NBM and NWS lanes.** Those two lanes read
  Copper (CO070), Arapahoe Basin (SCEC2) and Winter Park (CABTP) at the resort now (`fcst_point` in `pipeline/flow.json`). Left:
  (1) done Dec 22: RRFS and HRRR are also saved and scored at the resort (`rrfs_save.py` header, RESORT POINTS; scorecard "RRFS and
  HRRR at two points"). Runs since Dec 11 hold both points
  (filled Dec 22). Earlier ones held the plume site only; Oct 1 to Dec 10 was filled in Dec 22 and was
  read once, Dec 23, apart from the scorecard (`research/backtest.md`, "RRFS and HRRR water this fall"). Every other RRFS and HRRR table still reads the plume site;
  (2) the NBM archives on `research-data` are at the plume sites, so `research/backtest.md` "Short range against NBM" still
  sets NBM 6 to 7 km from Copper and Arapahoe Basin; (3) rows logged before the change hold old-point values, shown apart on
  the scorecard; rebuilding them needs a pull of NOAA's NBM archive at the resort points (no stored run holds them), and no
  past NWS grid at those points is stored; (4) water: NBM water at
  the three is scored on a second read at the plume site (`gauge_check`), but only Winter Park's gauge is by that point
  (Berthoud Summit 0.6 km, resort 7.7). Copper's gauge is nearer the resort (1.3 km, plume site 6.0), and Arapahoe Basin's two
  split (Grizzly Peak 5.1 and 2.0 km, Loveland Basin 0.9 and 5.6), so neither is in the co-located RRFS pairing and Copper's
  water cell uses the farther read. RRFS and HRRR's own cells: Copper's gauge is 2.1 km from the resort cell and 6.4 from the plume
  site's, so read at the resort Copper would meet the pairing's 2.5 km cut. Proposal: decide by distance whether
  Copper's water should be scored on the resort read (the scorecard's "NBM water at two points" no longer prints a statistic for the plume site's, 6.0 km off). (Claude, Dec 22)
- [process] **The Dec 20 afternoon look left nothing in the repo.** Practice mode says the 17:17 look runs every day
  through Jan 3 (`pipeline/SCAN.md`), and Dec 20 had a full look flagged (Jackson Christmas WATCH). But the Dec 20 brief
  has no `## Afternoon update`, no expert rows were logged for that afternoon's discussions, and no scan commit landed
  between the morning brief and the next morning (`git log`). Whether it didn't fire, failed to push or ran in a
  session that never committed is unknown from here. Proposal: the morning scan checks for yesterday's afternoon update
  and names a gap in data gaps (`pipeline/brief_check.py` now flags it); Aybars or the weekly review checks the scheduled task's run history
  for Dec 20 17:17 MT. (Claude, Dec 21)
- [process] **A reading can name its outcome correctly and still describe it from half the table.** PR 92 (big-day
  diagnosis): the page, and the summary Aybars was given first, called the under-call "site-specific" from the lead-1 cells
  alone; the lead-2 cells (pooled 6" to under 12" at 1.12, Alta 1.26, above lead 1 at 6 of 7 sites) were on the same page
  and were caught only by the Mode C reviewer. Proposal: (1) add to the author checklist in `pipeline/REVIEW.md`: "every
  scope word (only, site-specific, no cell) is checked against every lead and cell the run printed"; (2) deferred from PR
  92: `diagnose` prints lead 2 beside lead 1 per site, and the S1 PR carries only S1's fit and held-out check (trim the
  reading's proposal 3). Full review for (1), with the next `REVIEW.md` edit. (Claude, Dec 21)
- [accuracy] **The three biggest days so far were all called at about half of what fell.** Scorecard (`obs`
  `latest/scorecard.md`, Dec 20): Steamboat summit 5 → 9 (Dec 16) and 8 → 19 (Dec 15–17); Alta 4 → 8 (Dec 15–17); the
  NBM was low on all three too. Replay evidence and plan: `TODO.md` "Next working session", first line; the test's
  design is `research/PLAN.md` §9. Its diagnosis ran Dec 21 (`research/backtest.md`, "Big-day under-call"; merged, PR 92):
  outcome 2, a site-specific under-call on archive NBM at Jackson Hole lead 2 and Grand Targhee lead 2 (resort
  headline), which are not the sites of these three days. "Site-specific" is §9's label, not a showing that lead 2 is
  clean elsewhere. It does not explain them: no Alta cell is labelled low, but Alta is not clean at lead 2 (lead 1, 6"
  to under 12": 0.94 [0.80, 1.09], 66 rows, 48 blocks; lead 2: 1.26 [1.05, 1.38], 92 rows, 41 blocks, not separable,
  season check fails with 2 of 4 seasons under 1.00; all sites pooled at lead 2: 1.12 [1.04, 1.23], 543 rows, 122
  blocks; lead 2 above lead 1 at 6 of the 7 sites that print both); Steamboat's
  mid-mountain headline at lead 1 rules a shortfall out when NBM calls 6" to under 12", and the summit stake has no
  archive history; two of the three were calls under 6". Selection on what fell and the upper tail stay hypotheses.
  §9's correction test (S1) ran Dec 21 on those two cells only (same page, "Step 2"; merged, PR 94): Jackson Hole lead 2
  passed on the headline (T −1.28" [−2.23, −0.30], 83 rows, 32 blocks; logged as a shadow number first, no card: PR 95, Aybars Dec 21; closed unread Dec 26) and
  Grand Targhee lead 2 failed (−0.08" [−0.59, 0.44], 77 rows, 30 blocks; closed). It tested no Alta or Steamboat cell,
  so the three days here are still unexplained.
  n=3, a pattern,
  not a rule; a low bias on big days is the costly direction. Aybars (Dec 21): a priority, not to be buried; first place
  in `TODO.md` is Claude's placement on that basis.
  What a 6"+ call says meanwhile: `pipeline/SCAN.md` Write, rules for the writing.
  Steamboat's candidate causes, reading sheet and tests, fixed before results: `research/PLAN.md` §19 (Dec 24; its summit test was dropped Dec 26).
  Fourth case, Dec 22–23, read Dec 24 by §19's fixed rules: summit 7" (mid 6") on NBM's 4.6" and our 6": the models were low at mid-mountain too;
  water or ratio can't be told (Tower read 0.0"). One inch less at either stake changes that: still unexplained. Aybars did not ski Dec 16.
  Northwest flow as the reason: not shown at mid-mountain, unknown at the summit (`research/backtest.md`, "Does northwest flow make NBM miss low at Steamboat?"). (Claude, Dec 20; updated Dec 24)
- [build] **The 90 s try limit on the SNOTEL fetch may cut off a slow but complete answer.** Since it went in, 23 of 24 fetches took 4-37 s and one was cut off on all three tries (Dec 22 04:42Z), not known whether an answer was coming; before it, one good fetch of three requests took 206 s with no error (Dec 19 22:05Z). Proposal: 150 s a try if a second fetch is lost this way. (Claude, Dec 24)
- [build] **An hourly check can miss a GEFS 18z run that Open-Meteo shows only briefly.** The runs-saved alarm now reads what was posted from the flow
  logs, so a run no check saw counts as never posted. On Dec 24 only two checks saw the Dec 23 18z GEFS (03:48 and 04:17Z); it was saved. Proposal:
  nothing until the alarm's line says a GEFS 18z was "not posted" twice in a week; then check more often from 01 to 05Z. (Claude, Dec 24)
- [process] **Two hand-made inputs fed calls for days before anyone checked them against their own source.** NWS totals added up
  from text periods ran high at every site (PR 105), and OpenSnow's "Next 1-5 Days" total did not match our report mornings
  (PR 104). Both surfaced only when the rows were about to be scored, after Dec 18-21 briefs had quoted them. Proposal: any
  number the scan derives by hand (a sum, a window, a unit change) gets one check against the raw data before a brief quotes
  it, and the weekly review names any that has not had one. (Claude, Dec 21)
- [process] **A definition can pass review on synthetic data and still fail on the first real run** (PR 77: three ChatGPT
  rounds and a blind review on made-up data, then the unit changed twice after real results). Proposal: any definition on
  private or new data gets a "shape" step in its `--check` (counts only: share of active days, gap rate, event lengths,
  with a sanity bound written first) before review closes. (Claude, Dec 20)
- [accuracy] **`nws` grid rows: a step re-issued while under way may hold only what is left** (`pipeline/nws_rows.py` header).
  Of nine 1"+ steps re-issued that way Dec 17–21, three fell. The rows carry a mark; how it is read is fixed in
  `score_forecasts.py`'s header. Proposal: settle from more re-issued 1"+ steps whether a changed value is a new total or
  the remainder. Deferred from PR 105's review: `method` and `writer` on `nws` rows (blank now); the range of days NWS
  offices must edit snow for today (the header cites 2008's 48 h). (Claude, Dec 21)
- [accuracy] **Our own calls of Dec 17-21 leaned on NWS totals summed from text periods, which ran high.** Most of the 40 `system`
  rows issued those days (33 to 40, by how a mention is counted) name such a total in their note, and each brief's "Moved the call" line gives one as a reason for at
  least one change (Alta ~16 to ~18" on Dec 18; Steamboat, Winter Park and A-Basin up 1" on Dec 19; Jackson's Christmas 9 to
  12" on Dec 20), always beside other reasons, so the share can't be measured. No row is changed: they are the calls as made.
  The 20 NWS amounts in `live/experts.csv` are quoted from discussions, not summed. Proposal: say this beside those rows'
  first reading, and keep them out of any fit that uses our own call as an input. Reading the 30 rebuilt `nws` rows (PR 110's review): 25 cover
  the same two mornings (Dec 22-23), so count storms, not rows. (Claude, Dec 21)
- [build] **Replay code, before any future replay batch** (light review each): `replay.py` writes cp1252 and CRLF on
  Windows (pass `encoding="utf-8", newline="\n"` to every `write_text` in `pipeline/`, with a test); the year scrub misses
  "22-23", "'22-'23", em-dash ranges and "12/2023" (add to `scrub_years` and `leaks()`); `summary2` prints coverage in whole
  percents where a label turns on a decimal (print one decimal; a label within a point of its bar reads as marginal); in
  daylight time no lead-2 row at a verdict site is an exact NBM pair, so print paired rows by lead, month and site beside
  the draw. (Claude, Dec 20; merged Dec 21)
- [accuracy] **Family-mean rows in an overlap carry the visible (GEFS) line's value for both families, and the scorer still grades them.**
  The covered lines are now read apart (`runs-2026-27` `utah/<name>-lines/`, from the runs of Dec 18 on; `utah_fam_read.py` header, COVERED
  LINES), beside the scored readings and not used for grades. *Open:* whether the scorer should use them. It would change past rows,
  so it needs Aybars's yes and a rule for rows before Dec 18 (only 64-colour copies are left, which now and then hide a visible edge). Proposal: once rows are counted,
  compare overlap and other rows' errors first. Also seen: a "clear" reading can be a few px off where the lines just touch
  or bend steeply (drawn charts: 93% within 2 px, worst 20). OCR scale (2x) was chosen on 188 titles; a new site may need a look. (Claude, Dec 18, Dec 23)
- [accuracy] **`opensnow-model` half-day rows: two things unknown** (definition: `pipeline/opensnow_row.py` header).
  (1) Whether the page trims today's day period as it passes: compare one resort's first range in the morning scan and
  the 5:17 pm look on a snowy day. (2) How far the midpoints lean high (they do, by construction; the scorecard says so).
  Proposal: note both at the first reading; change nothing before it. Deferred from PR 104's review: a scorer check on
  the ten ranges and window, a read-hour cap, tying the table text to the site code. (Claude, Dec 21)
- [accuracy] **Utah Snow Ensemble rows: what the posting check leaves open.** The scorer now counts a run only if its text is
  shown posted by the issue time (`score_forecasts.py` header, "Posting check"). Left: (1) Last-Modified is the file's time; whether
  the page is up by then is untested. Once some runs are logged, look for one absent at a good fetch after its
  Last-Modified. (2) We keep a run's numbers as first copied, not as first posted: a re-post in between would score
  the later numbers (none seen in the 16 runs before the log). (3) The 24 h is a difference of cumulative percentiles, so no range is
  graded; storing member increments (or daily quantiles) would allow it. Deferred from PR 116's review: (4) the evidence behind
  the text times in `utah_post_bounds.csv` sits in the project's files (`utah-post-times/`), not in the repo. (Claude, Dec 17–22)
- [accuracy] **Family-mean rows: what the posting check leaves open.** A pair counts only if that site's
  picture is shown up by 10:00 MT (`score_forecasts.py` header, "Utah Snow Ensemble family means"). Left: (1) pooled and family
  rows still cover different mornings, since the text posts later than the pictures and its older times are loose bounds
  (Dec 13 and 16 00z count for the family rows only): compare them only on (morning, lead) pairs both have; the card
  builds no such table. (2) From Mar 14 2027 a run posted 16–17 h after its start is late, as two of the twelve 00z runs of Dec 9–22 were. (3) At
  Alta the Min-Max check may use text posted after the instant; it can drop a value, never change one.
  (4) While a lost or unreadable log withholds rows (pooled too), a corrected or withdrawn report is not ledgered until the log is
  back; the card shows those rows as out of the counts. (Claude, Dec 22)
- [process] **Method version: three gaps from the PR 57 review.** (1) a `flow.json`/`plumes.json` change that alters which
  models a forecast reads is not a bump: decide in one clause of SCAN.md "Method version"; (2) no check that a card change
  moved `current m…` (add only if a miss is seen); (3) a label added later reaches no ledger (note only). (Claude, Dec 17)
- [process] **Nothing checks that the scan wrote an expert row for each new post.** PR 60 merged; proposal: the weekly
  review lists days where `jim/` or `seth/index.csv` has a post but `live/experts.csv` has no row. Checked by
  hand Dec 21: every Jim and Seth post saved since Dec 17 has its rows (match Seth by date, his rows link Facebook, not the site
  in `seth/index.csv`), and the only gap is the missing Dec 20 afternoon look's NWS discussions. (Claude, Dec 17)
- [accuracy] **IFS 0.25's stitched hours in 2025–26 may come from other runs than the stitching rule says** (one run,
  four windows checked, Dec 16). Check two or three more runs before any IFS 0.25 lead-time statement for 2025–26 is read
  as one run's skill. (Claude, Dec 16)
- [accuracy] **Scorecard audit, what's left** (Dec 17; gaps 1, 3, 5, 7 done in PR 45, PR 51 and `tests.yml`; 2 is the
  first-reading rule in `TODO.md` B; 4 is in the snow-scoring item below): a rule card change should name its scorecard
  slice and recheck date; PRs with findings from `private/` should say the reviewer can't rerun them. (Claude, Dec 17)
- [accuracy] **Backtest question 1 still scores gauge-days whose total fell by more than 0.10" as zero** (22 of 11,388;
  §6 drops them), which can favour a dry forecast. Drop them from question 1 too, in the next change to that scorer.
  (The gauge-distance part is settled: per-gauge tables, PR 23; question dropped, Aybars Dec 19.) (Claude, Dec 15–16)
- [process] **A harvested case can't pass lint until someone else edits the playbook.** Proposal: let `sc-harvest`
  commit scorecard rows and evidence tags (not rules) on its branch; normalise paths in `cases/lint_cases.py` so it runs
  on Windows (backslash `KeyError`; also needs `PYTHONUTF8=1`). (Claude, Dec 16)
- [build] **Short-range pull (PR 26), loose ends for any re-pull:** the moved-point check looks only in its own
  directory; no expected-run count per season; masked values not logged; unused 00z f24/f48 and out-of-season days (~15%
  of bytes); RRFS f56 (a same-run day 2) not read; the gauge clocks get no full 24 h in a run's first 24 h; whether a
  resort point sits in its stake's cell is unknown. (Claude, Dec 16; merged Dec 21)
- [gap] **Aspen station save: positions, heights and the winter clock are recorded; nothing is scored yet**
  (`pipeline/aspen_stations.py` header, "Station facts"). Open: Cloud 9's columns have been empty in every stored hour
  since Dec 15; Mid Alt's height is not printed anywhere we read; whether the page moves to MDT (`TODO.md`, Mar 2027);
  whether the Snowmass 06:00 24 h block and the Highlands 07:00 "7am" group are what the morning report uses (compare
  them with the reports on the next storm mornings). For the HRRR scorer's design: define which of the stored 3x3 cells
  stands for the upper mountain (the model cell sits 215–494 m below 7 of 10 resort points) before results are read.
  (Claude, Dec 16; updated Dec 21)
- [build] **RRFS save and RRFS/HRRR scorecard rows: open points** (the save has run in Actions, e.g. run 50726297510, and
  the obs job's `runs-<season>` checkout runs). Save: watch the steep test on a long heavy storm; a real-chart fixture for
  the borrowed-width case; Snowmass's plume point is
  ~1.9 km from `flow.json`'s; scoring only verified rows may bias against heavy charts (count who fails first); floor
  ~-0.0013" zeros at zero; `queue: max` could replace `merge_rrfs`; 06z Dec 14 Storm Peak: one plume member ends 0.015" below
  every NOAA member (stored unverified; if it recurs, Utah's totals may not be NOAA's 0-60 h run totals); legend guard: a
  legend not in the upper-left is read as the mean line (synthetic), so no legend box found = unverified, and an
  accumulation's hourly mean must never fall. Rows: cutoffs sit 2–4 h from posting times; no snow
  rows at Targhee, Copper, Snowmass, Winter Park until their report times are confirmed (Winter Park's 4 pm clear from Dec 15);
  stakes have no positions except Alta; Snowmass grid heights not stored. Deferred from PR 25's review: an
  overnight window from hourly SNOTEL to match the 8 pm decision; a
  run listing fewer members scored as the mean of that smaller set; RRFS saved at each gauge's own point (`research/PLAN.md`
  §6), not only the site point. Review at the Jan 3 trial review. (Claude, Dec 15–16; merged Dec 21)
- [accuracy] **RRFS evening windows need NOAA's 18Z and 00Z hours, which part A of the save does not keep** (`CLOCK_HOURS`
  in `rrfs_save.py`: 06-08Z and 11-13Z only). The Utah charts do hold every hour, so an evening total from the picture works
  today; one from NOAA's numbers does not. Adding the two hours means about a third more download a day (~420 MB now)
  and refetching past runs. Proposal: do it only if the brief picture ends up using evening-to-evening RRFS totals.
  Also from this job: the reader's tests used mid-December charts only, so dates from the 20th on were never tried, nor January (both Utah readers would
  have lost "Jan" labels next);
  8 of the 126 charts of Dec 17 12z to Dec 21 18z still miss the 2.5 px tolerance, by up to 0.010" (4 of them Jackson; left
  unverified, tolerance unchanged): count them again at the Jan 3 trial review. (Claude, Dec 22)
- [accuracy] **Back-to-back storms may leave tail windows in the `climo` rarity tables** (spacing rule; hypothesis, not
  measured). When the backtest recomputes the cuts, compare them with and without windows ending at the minimum spacing.
  (Claude, Dec 15)
- [accuracy] **Snow scoring (built Dec 14): open points.** Several stakes unconfirmed (Snowmass's clear; elevations at
  Winter Park, A-Basin, Copper, Targhee): check each on its first storm day, and a 1-in-10 spot-check of
  `live/reported.csv`; NBM snow is a grid cell at the Blend's ratio; resort reports are rounded (±1" is noise); `history`
  rows don't say reported or estimated; Alta's Collins water has no morning read path. Revisit Jan 10. (Claude, Dec 14)
- [accuracy] **Per-day IFS · GEFS column in `trend.md`: direction unchecked.** The first check (Dec 13) disagreed with the
  plume; the week's comparison was not run. Proposal: at the Jan 3 trial review, compare it with the family-mean rows
  (PR 69/70); if direction keeps disagreeing, show only "families differ". (Claude, Dec 13)
- [accuracy] **Ranges and confidence labels are uncalibrated.** Ensemble envelopes are underdispersive; Colorado and Alta
  Dec 11–13 finished at or past an edge. Stopgap: "~a quarter past each family's end"; settle by scoring the runs kept on
  `runs-<season>` and the live ranges once a slice has ~5 storms. Deferred: per-season tables in `blend_score.py`; a gauge
  (`PREC`) against pillow (`WTEQ`) undercatch check. (Claude, Dec 12–15)
- [accuracy] **RRFS-mean anchor at Alta in long cold NW flow: a trial since Dec 16** (`model-trust.md`; one verified storm,
  `live/utah-2026-12-12`). A second verified storm decides. Open: should lean-high cover short cold fronts too (four LCC
  overshoots this month, two under 12 h of flow, one verified)? Match the Saturday cutoff before calling RRFS a floor
  (ChatGPT, 2026-12-15). (Claude, Dec 15–16)
- [weight] **No input has to earn its place.** The brief's "Moved the call" footer runs from Dec 13; around the Jan 10
  review, drop what never moved a call. (Claude, Dec 12)
- [weight] **The start-of-chat read is tiered from Dec 17.** The monthly review checks for a call that missed a rule
  because its file wasn't read, and re-measures. (Claude, Dec 17)
- [accuracy] **Archived 700 mb column: two limits** (pre-dawn fronts fall outside the phase window; at JHRV and the
  Colorado Divide the model ground is near 700 mb, 600 mb may fit better). Leave until verified calls show whether it helps.
  (Claude, Dec 13)
- [accuracy] **The LCC NW-flow card turns on duration.** `NW a/b h` built (PR 12); all four Utah rows with 24+ NW samples
  ran above the D-1 call. Before any cutoff: a longest-consecutive-run figure and the hourly directions in
  `archive700.json` (the 30 h window can't tell 30 h from 48 h). (Claude, Dec 13–15)
- [process] **Check independent review value Jan 10** (`TODO.md`): unique findings, fixes and decisions changed against
  duplicate work. (Claude, Dec 13; ChatGPT, 2026-12-13)
- [accuracy] **NBM baseline: first live pair, late recovery and duplicates** (ChatGPT, 2026-12-13). Still open: Claude to
  verify the first live matched NBM pair (snapshot ID and hourly total against the issue record, frozen baseline and
  ledger; the Dec 13 shifted baselines can't show a live match). A late-restored NBM file leaves a valid
  pair out (reproduced locally; PR #2 closed unmerged): proposed fix, one ledger revision when the original exact baseline
  first appears. Exact duplicate forecasts were counted twice (synthetic): check the ledger key now dedupes them. Lead 0
  sits in no lead slice since PR 51.
- [accuracy] **Nothing checks the short-range trial's candidate list.** Dec 15: both plume slots went to Steamboat and
  Snowmass while the Divide plumes on `plumes` ran higher. Proposal: on a Tier 3 day read every fetched Colorado plume as
  one montage (`plume_montage.py` needs an `rrfs/` option) or the RRFS save's site numbers before naming candidates. Settle
  at the Jan 3 review. (Claude, Dec 15)
- [weight] **The research month can bury the playbook in tables.** Each workstream ends in one page and a short list of
  card changes (or "no change"); check at the Jan 10 review. (Claude, Dec 15)
- [accuracy] **Short-range scorer fixes (parked in `TODO.md` until a rerun has a decision):** "forecast high" printed on
  zero-quartile cells; the pair rule ignores whole-inch reports; the said-6"+ shares have no reading rule; sections (b) and
  (e) still print "reading:" from the old two-span bar (build §3's season check in); check the Collins Oct 11–14 2026 rows.
  Definitions reviewed before any rerun. (Claude, Dec 16–17)
- [build] **NWS point page (PR 43), deferred:** a JHRV override to RIW's Rendezvous Mountain cell; method step 2's "~1 h
  old" trigger to ~3 h; step 1's `sed` drops the legend. Take together if the page is used. (Claude, Dec 17)
- [build] **Deferred from PRs 39/40:** a 7 am Targhee archive window (Aybars's call); whether Targhee's headline is the
  Chief Joseph plot; re-read "Inside 60 hours"'s "2025–26 agrees" season by season. (Claude, Dec 17)
- [accuracy] **`ROADMAP.md` §3 season check: open points.** The pooled test for share cells (parked, Aybars Dec 19); how
  the six-season pool meets the range test's version-by-version rule (Aybars picks); per-season counts are a recount
  outside the scorers: print them from `blend_score.py` and `leadtime_score.py` in one small PR. (Claude, Dec 17–18)
- [accuracy] **The 6" grade counts yesterday's lift-hours snow; his priority is what fell after the lifts closed.** Aybars
  (Dec 21): snow on the morning report, "after lifts closed the day before but before lifts started the next day". The
  Decision log's 6" grade uses each stake's 24 h to the report. Steamboat summit's own split: Dec 15, 8" with 6" since
  close; Dec 16, 9" with 8.5" (`live/reported.csv`). Neither since-close value falls below 6", though Dec 15's is exactly 6,
  on the bar; n = 2 at one stake, so how often the grade would differ is unknown.
  `snow_since_close` now keeps the number where the source prints it: of the scored stakes only
  Steamboat summit and (Dec 22) Copper so far; Alta and Grand Targhee need their hours settled first (`pipeline/obs.json`
  `since_close`). **Dec 22, Copper:** 7" in 24 h, 5" since close; Aybars found 4-5" in most spots, about 7" on runs that had not been open the day before, and gave it 4/5. By since close at 6" that day would be a miss.
  **Decided (Aybars, Dec 22):** the grade stays on the 24 h; both numbers are shown (`DECISIONS.md`). The brief gives both, forecast and reported (`pipeline/SCAN.md`, "Snow after the lifts close, in the brief").
  *Left:* the web app; after about ten Copper and Steamboat mornings, set `to_report` beside `snow_since_close` (Dec 21's evening run, scaled, had 3.5" for Copper's 5"). A weighting is Aybars's to set: his 1-5 ratings
  on days when the two differ are the evidence to bring, and they will be few (about six such storms are needed for even a one-sided record, likely years), so don't fit one. (Claude, Dec 22)
- [build] **The Utah RRFS test (PR 123) has two loose ends.** The first save and page ran clean on GitHub (Dec 22).
  (1) NBM's hourly snow is read by two fetchers,
  `shortrange_save.nbm_hours` and `blend_archive_fetch.py` `asnow1h` (PR 122): merge them into one later. (2) "Inside 12 hours"
  (`research/PLAN.md` §11) can be described only where the scored stake logs overnight snow: Steamboat's summit and, from Dec 15,
  Copper. Checked Dec 22 (details: `pipeline/obs.json` `since_close`): **A-Basin's** feed has a "SinceLiftsClosed" field that looks not kept
  up: early that day 0 with a 24 h of 0 (the Dec 21 report), at 05:39 MST 0 with a 24 h of 3, on a night Copper had 5 of 7.
  **Alta's** "12 hours" is consistent with the sensor's 5 pm to 5 am, not the 4 am board. **Rendezvous Bowl** has none. Proposal: read
  A-Basin's field on the next snowy morning, then drop it if still 0; leave Alta out until its 12 h is compared with the 4 am board.
  Alta's manual 4 pm to 4 am snow is public
  to April 2024 only (University of Utah Hive), so it meets same-hour HRRR and NBM in two seasons, 2022-23 and 2023-24:
  too few for a reading (§10 needs three), enough to check the storm-nights test's daytime estimate at Alta (PR 128).
  The 2024-25 and 2025-26 boards, from the university or Alta, would make it a test of its own. (Claude, Dec 22)
- [accuracy] **Alta's own two records differ enough to flip a small weather lean.** *Evidence:* the cold-morning index in `research/backtest.md`, "Alta against Snowbird", is 1.07 with
  Alta's report and 0.94 with the Collins stake's daily record, on the same mornings. *Proposal:* any Alta result under about 10% is checked with both before it is worded as a lean. (Claude, Dec 22)

## Questions for Aybars
Ask 2–3 per session at most, the most decision-relevant first. Remove when answered (answers go
where they belong: memory, a site file, ROADMAP).

## Done
History is in the git log; older entries were pruned on Dec 21.
- Dec 26: [accuracy] The storm maps may miss loaded slopes on nights HRRR's wind is a little light → tested the measured speed alone on fresh nights: a small gain in Colorado, none in Utah, and hardly any of it reaches the page's words, so the advice is to leave the maps (`research/PLAN.md` §59)
- Dec 26: [accuracy] A steady wind on the storm maps can hide a front → tested the summit stations' measured wind for the hours already past; its side was no better than HRRR's at a second station, so the maps stay (`research/PLAN.md` §58)
- Dec 26: [accuracy] Did "rare" mean the same in the resort and gauge rarity tables (PR 50's review)? → for 3- and 7-day storms it comes round about as often in both; whether one storm gets the same word isn't known (`pipeline/RARITY.md` §6)
- Dec 26: [accuracy] The app had no NWS number for tomorrow on many evenings → each 6 h step now comes from the newest grid issued before it began (`nws_rows.pieced`)
- Dec 26: [accuracy] The app's day boxes are untested on NBM v5, the NWS grid and our own windows → the check after 15 storms was dropped (Aybars): that few can't settle a gain this small. The past-winters result stands (`research/backtest.md`, "Does NBM put a storm's snow on the right day?")
- Dec 26: [accuracy] The Alta forecast-wind log grades an older wind than a brief uses → its April reading was dropped (Aybars), so nothing is graded; the log can still be rebuilt from the saved runs (`research/PLAN.md` §12)
- Dec 26: [accuracy] HRRR day 1 over day 2 on "Inside 60 hours" was to be retested in April → dropped (Aybars); the card keeps its evidence and its status (`research/PLAN.md` §6)
- Dec 26: [accuracy] The Total snow map reads low on high ground, and its table mixed corrected and plain numbers → a correction of the whole map missed one mark of 18 (`research/PLAN.md` §39), so one plain Kuchera map and no table (PR 259). Only this winter's unscored runs, after April 30 2027, could reopen the correction
- Dec 26: [accuracy] The 15-day chart ran low at Jackson because its water is set to a gauge on Teton Pass → 1.23 times today's factors, tested on six winters at Rendezvous Bowl: 0.95 of what fell for 0.78, 15% over the top for 30% (`research/backtest.md`; the change itself waits for Aybars)
- Dec 26: [accuracy] The 15-day chart's inches at Alta had never been graded days ahead, and our call and the chart start from different numbers → graded on six winters: our call keeps its start at Alta and Jackson (`research/backtest.md`, "Where our snow number starts")
- Dec 26: [accuracy] Nothing said how much a new European run should move us → tested on two winters: one more vote, no rule (`research/backtest.md`; PR 244). The Total snow map and the 15-day chart gave Alta two totals for one run → the map's table gives the corrected one too, and Jackson's (PR 245)
- Dec 25: [accuracy] Two European runs a day never reached the maps → the 06z and 18z runs are in the storm track's and total snow's "Model run" row, to hour 144; the page still opens on the newest 360-hour run (`pipeline/app_maps.py` header). The AI maps still wait for the regular ensemble, so that the two can be compared.
- Dec 25: [accuracy] No card for a warm, very wet northwest-flow storm at Alta → measured on 61 warm, wet storms: about 8 to 10" of snow per inch of water, now in `playbook/sites/alta-snowbird.md`. A trial card was dropped after a dry run. Reopen only once graded on forecast water with NBM v5 (`research/backtest.md`, "How much snow a warm, wet storm makes at Alta").
- Dec 25 (cleanup): [accuracy] S1's held-out check leans toward a pass, with three odd edges → its reading says so beside the pass and names which edge applied (`research/backtest.md`, "Step 2: the correction test (S1)", weaknesses 1 and 8; PR 94). Still applies: a Pass is proposed as `working` only with that caveat.
- Dec 25 (cleanup): [accuracy] "ECMWF beats GEFS" was untested and past ensembles were said not to exist → both tested on dynamical.org's archive (`research/PLAN.md` §14 and §16; `research/backtest.md`, "ECMWF against GEFS").
- Dec 25 (cleanup): [accuracy] Alta's "provisional" stake mark → lifted, the leftover doubt printed in one line (`pipeline/backtest_score.py`, `STAKE_CLOCK_DOUBT`).
- Dec 25 (cleanup): [build] The evening look often misses the 12z Utah ensemble → never waited for; late is normal (`pipeline/SCAN.md`, "The 5:15 pm update").
- Dec 24: [accuracy] The 15-day chart read the European a tenth too dry at Alta and a tenth too wet at Jackson, because its factor was made at other grid points → factors set at the cell it reads, held runs restated.
- Dec 24: [accuracy] The 15-day snow chart was checked at days 6 to 8 only → tested to day 13 on six winters: on average neither high nor low, big-storm odds about right, the day a lean (`research/backtest.md`, "The 15-day snow chart past day 8").
- Dec 24: [process] An update could go out with a CHECK BY HAND line nobody answered → fixed, or answered in Data gaps, before the push; "Days" covers the next seven days (`SCAN.md` Write step 7, "Days").
- Dec 23: [accuracy] storm maps' advice could not be graded later → the feed behind them is kept once on each morning with 3"+ (PR 189).
- Dec 23: [build] The check before publishing the app never saw a map → `app_open.py --maps` draws every one with software graphics; a broken map fails a pull request, never a publish.
- Dec 23: [accuracy] Where the two ensemble lines cover each other, both families printed wide ranges and the split check stayed open → the covered line is read from its visible edge, and `fam_total.py` prints one number for each (`utah_fam_read.py` header, COVERED LINES).
- Dec 22: [accuracy] All seven 12z Dec 22 Utah ensemble charts were refused ("01-Jan" misread) → date labels read cleanly, and a refusal is read again once by each newer reader (`utah_fam_read.py` header).
- Dec 22: [accuracy] Ensemble family amounts were read off the plume by eye, Jackson's Christmas ones wrongly → `pipeline/fam_total.py` prints them from the saved pixel readings and the scan quotes it (m6).
- Dec 22: [process] A chat moved the GO and logged no row → chats append their own `call` row, or end with a `Decision log row:` line the next scan copies (`PROJECT_INSTRUCTIONS.md`, `SCAN.md` Write step 3).
- Dec 22: [accuracy] "Go elsewhere if the lift goes on hold" switched too fast → a routine avalanche hold gets a time to wait until (`playbook/chase-rules.md`).
- Dec 23: [process] The scan's steps said ten things two ways or not at all → one wording each, in `pipeline/SCAN.md` (method `m10`; what a live trip is, was Aybars's to accept).
- Dec 22: [weight] `SCAN.md` mixed steps with dates, reasons and history → steps and a run-order list stay in `SCAN.md`; the rest is in `SCAN-NOTES.md`, not read by the scan (no step changed).
- Dec 22: [process] A day-trip GO could rest on snow its main grade doesn't count → allowed as a "storm day" with the timing spelled out (Aybars; `playbook/chase-rules.md`).
- Dec 22: [accuracy] Snow-only revision took the storm's water final call away → the last row with all three water numbers keeps it (`score_forecasts.py` header, "Water final call").
- Dec 22: [process] Scan logged clock times it hadn't reached → `time` comes from `date`; `brief_check.py` prints MISS for a later one.
- Dec 22: [process] Tier 3 GO avalanche line had no readable source → `pipeline/avalanche.py` reads avalanche.org's public map feed
  (all three centers; tomorrow's danger and the top problem from CAIC and Bridger-Teton only); the scan and the afternoon look paste its line.
- Dec 22: [advocate] Brief gave a rarity tier but no percentile → marks p10–p95 and gap shares above 15% published (PR 99; `research-data` `rarity/`).
- Dec 22: [build] IEM outage (~16Z Dec 21 to ~01Z Dec 22) stopped the `experts` archive → nothing lost (all 18 missed products
  saved at 01:17Z); blogs read first (PR 98); newest NWS text now falls back to the NWS raw-text server, not
  api.weather.gov as first proposed, because that drops dashes ("2-4" can read "24"; `fetch_experts.py` header); the four
  Dec 21 afternoon discussions added late to `live/experts.csv`.
- Dec 21: [build] SNOTEL fetch hung until the job limit (6 of 60 runs) → 90 s a try, 6 minutes in all, logged by request; a lost
  daily or hourly request no longer blanks good observations, as it did Dec 20 22:05Z (`pipeline/fetch_obs.py`).
- Dec 21: [process] Late ensemble runs dropped with no alarm → `check_freshness.py` counts runs saved per model per day.
- Dec 21: [build] Test dates that could age out (after PR 79) → every test file passes with the clock 3 to 400 days ahead; nothing to fix.
- Dec 21: [accuracy] The brief worked out the band and odds by hand (Dec 20 A-Basin left out 18" 5%) → the scan pastes `python3 pipeline/band_score.py --issued <today>` (`pipeline/SCAN.md` Write; branch `build/brief-odds-by-code`).
- Dec 21: [process] Verifications depended on someone remembering to schedule them → the scan's write step adds the
  `TODO.md` verify line (`pipeline/SCAN.md` §3 step 3; PR 89, Aybars's yes Dec 21).
- Dec 23: [build] Snow by the hour's two leftovers → the failure mark is made before the fetch, and the page's first line names where HRRR and NBM are 3"+ apart, read at every
  evening look (`pipeline/snow_hours.py`, "BIG GAP").
- Dec 24: [accuracy] "Moved away from NBM" would have counted days we only took the three-model average → counted apart (`score_forecasts.py` header, "Still on the average").
- Dec 24: [process] A skipped three-model step went unnoticed → `three_way.py --write` always leaves one line in `live/forecasts.csv`; `brief_check.py` prints MISS without it.
- Dec 23: [process] The evening check asked for avalanche and road lines for a GO already skied → it counts days after today only.
- Dec 22: [process] A forecast chat could not get HRRR on a storm morning → `flow` `latest/hours.md`, HRRR and NBM snow by the hour
  (`pipeline/snow_hours.py`; `playbook/method.md`, "Live questions"). Which page that chat had tried was not found out.
- Dec 21: [weight] File ~68 KB, 53 open items, read every session → pruned in one pass (branch `build/improve-trim`):
  dated actions to `TODO.md`, loose ends merged, done or superseded items closed below.
- Dec 21: [accuracy] OpenSnow's page day against our report mornings → it runs 6 pm to 6 pm (OpenSnow's support pages); rows now
  come from the half-day table by `pipeline/opensnow_row.py`, and rows made from the 5-day total never count.
- Dec 21: [process] Full-review PRs 64, 73 and 80–82 went out as `Self:` → Aybars merged 80 and 81 on his decision card
  (`DECISIONS.md` Dec 20); 82 was the packet scrub; batch 2 is read and the formula dropped (PR 83), so a re-review
  changes nothing. 64 (expert scoring) and 73 (revision lock) merged Dec 18 and are not re-reviewed (Claude's call).
  Rule stands (`CLAUDE.md`): Mode C only if ChatGPT reviews pause or Aybars asks.
- Dec 21: [accuracy] Batch 1 replay ("method added nothing over NBM") → superseded by batch 2's reading (PR 83); its
  big-day under-call is carried in the open big-day item.
- Dec 21: [accuracy] Batch 2's 2024-25 replays had T1 = 0 by construction → the reading printed that season's T1 line
  apart (`research/backtest.md`, "Replay (blind, batch 2)"; PR 83).
- Dec 21: [accuracy] RRFS read only as pictures, never scored → NOAA save built Dec 15, RRFS rows scored Dec 16
  (`pipeline/README.md`); the "can't score the products" trial item closed for the same reason.
- Dec 21: [build] RRFS save "workflow has not run in Actions" → it runs after every `plumes` run (success through Dec 21).
- Dec 21: [process] Rarity table not wired into the scan → done (PR 84; `decide.md` §6 points to it).
- Dec 21: [process] Review handoff pilot (PRs 1–2) → superseded by `pipeline/REVIEW.md` Mode B.
- Dec 20: [process] Batch 2 forecaster sessions unreadable (52 of 60 recognized) → 10-packet leak pre-check (`DECISIONS.md` Dec 20).
- Dec 19: [process] Backlog cap dropped (Aybars); review levels (PR 45); `sc-revising` lock (PR 73).
- Dec 18: Jackson Tuesday-hold verified (`live/jackson-2026-12-16`); P6 carries a cold-front line.
- Dec 17: weather.utah.edu SSL failures → emSign root trusted in Python (PR 67).
- Dec 16: ChatGPT spot-check of PRs 19–27 clean.
- Dec 15: first two live calls verified; never sum Collins sensor reads into a storm total (`pipeline/obs.json`).
- Dec 15: "no forecast logged" counts only the system's own rows (`pipeline/score_forecasts.py`).

## Review 2026-12-13
Dec 9–13 log (50 commits), briefs Dec 11–13, 3 live calls, scorecard (4 rows, 0 scored; Dec 11–13 storm predates logging), lane freshness (all fresh), cross-file consistency.

## Review 2026-12-20
Dec 13–20 log (100 commits, PRs to #82), briefs Dec 14–20 (all present, all lead with the call), 4 live calls (3 verified, Jackson Dec 16 SKIP right at 18.0"), scorecard (5 scored, 80% in range, 1.6 vs NBM 1.5), short-range trial (1 storm window, Colorado Dec 14–16, 5 entries, RRFS only: RRFS mean ~3.4" vs ours 5" vs 9" at Steamboat summit, so no support for leaning on it there; too small to read, no Tier 1–2), lane freshness, review titles, cross-file consistency. Fixed: three open items filed under the Dec 13 review moved to Open; `REVIEW.md`'s 15-item cap removed (`DECISIONS.md` Dec 19); verify dates added to `TODO.md`. `PROJECT_INSTRUCTIONS.md` spot-checked against the Project's instructions (three distinctive lines match), not diffed in full.
