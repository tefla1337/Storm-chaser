# The early check

One scheduled run a day, in the cloud, starting about 3:40 am MT, so its message is on his phone by 3:55. It is silent, with no commit, unless a GO covers today, in any region. The call was made the evening before: this confirms it and, in Colorado, helps him choose between Winter Park, Copper and A-Basin. The two written updates: `pipeline/SCAN.md`. Its prompt, and why the times and sources are these: `pipeline/SCAN-NOTES.md`, "Early check" (not part of the run's read).

## Gate, before anything else
On a fresh copy of `main`, from its root: `python3 pipeline/early_check.py`. Its first line decides:
- **`STOP: …`** (no GO today, already done, or past 5:30 am, when he has left): end the run there. No other read but the chat's row below, no commit, **no message of any kind**, and never mark the thread resolved: it holds the connection to his PC.
- **`CHECK: …`**: go on. It has already printed when to leave, the overnight gauges, Aspen's own sensors when Snowmass is named, whether Copper has reported, and the NWS alerts. For Colorado that covers Winter Park, Copper and A-Basin, named or not: they share the drive.
- **Neither, or an error:** not a STOP. Go by hand ([If something is missing](#if-something-is-missing)).

**A chat's call that couldn't be pushed** may sit in the [project memory](SCAN.md#always). On `CHECK`, and on `STOP: no GO covers today`, open it if this run can. A `Decision log row:` line there whose days hold today, stamped later than the region's latest row for today in `live/decisions.csv` (latest by `issued` and `time`, not the lowest line): append it to that file as [SCAN.md](SCAN.md#write-step-3-open-calls-and-the-decision-log) says (nothing personal in its note), run the command again, and go by the new first line. Can't open it, or nothing newer: go by the line you have.

## Steps
**The message leaves by 3:55, with whatever is in hand;** the log and the app's words come after it. Started after 4:10: skip the wait in step 1 and send within 5 minutes.
**A pick at Winter Park, Copper or A-Basin gets [its own page](#the-page)** in the app, pushed just before the message, which then only points to it. The page never delays the message: not pushed by 3:54, the message goes out whole, as below.
1. Right after `CHECK`, start `pip install -q numpy pygrib pillow && python3 pipeline/early_page.py start <scratch folder>` in the background ([the page](#the-page); also for step 4) and dispatch `flow` once: `gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/flow.yml/dispatches -f ref=main`. It publishes in 1 to 5 minutes. Not there by 3:50: use the page that is, with its age. Meanwhile read the region's `### Next ski day` in `live/states.md` and [the stake](#the-stake).
2. **Snow still to come:** `flow` `latest/hours.md`, "Still to come today": a line per resort, ready to paste (snowing now, more by 9, by noon, by 4 if it matters, taper), each model's numbers under it. For the pick and, in Colorado, the I-70 three. Usually the 09z runs; name an older one by its z start and date ("06z 12/24"). An older page overlaps the gauges: count from the hour its heading starts ("from 2 am"), and never add the two. No such section: add up its hour table, or leave it out.
3. **Avalanche:** `python3 pipeline/avalanche.py <codes>`. Colorado's line is last evening's, for today. Utah's and Bridger-Teton's come out around 7 am: say "not out yet" if today isn't in it.
4. **Roads: read them for him; never tell him to look.** Right after the stakes page, 4 minutes at most, over by 3:50.
   - **COtrip,** in the same browser on his PC, only if this thread has [its tools](#the-stake): "READING COTRIP" in the header of `pipeline/road_now.py`. First the list and its closures, the text saved to a scratch file; then the cameras: Denver, Golden, Floyd Hill and Idaho Springs, the pick's pass or tunnel, then the others. Late, or started after 4:10: those others are dropped first, then the rest of the cameras. A dark, iced or unclear camera is left out: never guess a level. Then `python3 pipeline/road_now.py <file> --camera …` writes `live/road-now.json`.
   - **The drive in sentences,** by 3:51, COtrip read or not: `python3 pipeline/app_drive.py --out <scratch folder>`, the "up 5:15" line of the pick's trip: the road by stretch, what is falling, closures, from what was just read, the pavement sensors, the airports and the forecast. It fails: the app's copy, `git fetch --depth 1 origin site`, `git show FETCH_HEAD:data/drive.json`, `trips.<code>.up.says`, with its time (`made`), only if its `day` is today; an older one is another day's drive: leave it out. A traction law is only in the list. Loveland Pass closed: A-Basin's second line, through the tunnel.
   - **Snowmass, Aspen Highlands, Steamboat:** those lines stop at Copper. The rest is the list's own rows, one more search each: I-70 past Vail Pass and CO 82, or US 40 over Rabbit Ears.
   - **Jackson and Utah,** with `curl`: `https://www.wyoroad.info/pls/Browse/WRR.RoutesResults?SelectedRoute=WY22` (Teton Pass, "Last update at") and `https://cottonwoodcanyons.udot.utah.gov` (dated posts, newest first). Quote their time.
   - Never "open" because nothing was found.
5. **The pick** stands unless a **named new fact** outweighs it: a closure or a new warning on the way, a call changed in a chat, or a storm that did not come (gauges near zero and the models adding little: SKIP). A model run alone is not enough, nor are gauges alone: they sit miles from the stakes and can be off by an inch or two; nor is [a stake](#the-stake) by itself. Exception: another resort's stake 2"+ above the pick's over the same hours, with its gauge or both hourly models also ahead by 1"+, is a named new fact, and overrides "just as good" below. `NOT TODAY` on the `CHECK` line: the call's best day is another one, and line 1 of the message says so.
   **With an I-70 pick, is another I-70 resort just as good?** Yes when it is no more than 1" behind the pick at the gauges (A-Basin: the higher) **and** no more than 1" behind by noon in HRRR and in NBM, each on its own (the numbers under step 2's lines). A reading missing: not known, so say nothing. The pick stays, and the message adds whose report decides:
   - Copper against Winter Park: `Copper is just as good: its 5:00 report decides, before you turn off I-70 at Empire.` He leaves at 5:15, and US-40 to Winter Park leaves I-70 there. Copper the pick: `Winter Park is just as good: Copper's 5:00 report decides, …`. With a number of ours for **Winter Park** on this morning's report (a `system-day` row, else a one-morning window), give the one to beat, read on Copper's **Overnight** tile (its 24 Hour also holds yesterday's daytime snow): `… decides: Copper if its Overnight shows more than our 5" for Winter Park, …`; Copper the pick: `… stay with Copper if its Overnight shows at least our 5" for Winter Park, …`. No Winter Park number: leave it out.
   - With A-Basin: `A-Basin is just as good: check its report before Empire; not up, stay with <pick>.` All three close: Copper's line alone decides, and A-Basin gets only `just as good too`. A-Basin's has no fixed hour and is often not up by 5:15. A-Basin the pick: name the other resort instead.
   - The evening's call named a second I-70 resort and it is now behind: `Copper was close last night, now behind.`
6. **Finish [the page](#the-page), push it, send the message** ([below](#the-message)).
7. **Log it, every time the check runs:** one [`call` row](SCAN.md#write-step-3-open-calls-and-the-decision-log) for each region checked, `writer` ending `/5am` (the check's name in the log, whatever its clock; `time` is when the row is written, never before 3:00), "kept" included. First word of the note: `kept`, `switched` or `cancelled` (a cancelled day is a SKIP). A resort called just as good is named after it. `alt_sites` keeps what the evening's row had; nothing is added. **`ski_from` = `ski_to` = today**, even when the call covers more days: a longer row would stand in the app as the call for the days after. `best_day` is today if it was already, else blank. No snow number: never a forecast, timing or expert row. Don't write to `live/reported.csv`: the 10 am update does. Each stake that bears on the call and the I-70 three, read or not, is one row in `live/stakes.csv` (columns: its header).
8. **Write it in two places.** Change no section's date, or the app drops it.
   - `live/states.md`: `### Early check (Wed 12/23, 3:50 am)`, first under the state: the message's points, with the avalanche line as printed, the runs' ages and each source's time.
   - `live/overview.md`: one sentence first under `## Overall (…)`, starting `**Wednesday 3:50 am:**`. It may name the call.
9. `python3 pipeline/save_update.py`, then the [pre-push check](SCAN.md#write-step-7-check-save-then-commit) (its item 4; fix each line it names and run both again; one you can't fix: push all the same). One commit with the row, any stake row, `live/road-now.json` if step 4 wrote it (the app reads it from `main`), both word files and the `live/updates/` file it named (`Early check YYYY-MM-DD`), push; [refused](SCAN.md#late-missed-twice-or-refused). Still refused: one more message, "Not saved to GitHub: the app shows last evening's page."

## The stake
While step 1's page builds, 2 minutes at most. **Not read by 3:50: leave it out; the message never waits.**
1. **One page has them all:** `https://opensnow.com/user/favorites/cams`, in the Claude app's browser on his PC, only if this thread already has that browser's tools (`mcp__Claude_Browser__*` in a run on his PC, `mcp__remote-devices__Claude_Browser__*` in a cloud run connected to it); never ask to connect. `preview_start` (attestation `user_has_access_rights`); `resize_window` 780 x 800; scroll to the bottom once and wait 5 s; `read_page` (name, "cleared" label, picture time); 3 or 4 screenshots; `resize_window` preset `desktop`; `tabs_close`. One page load a run, no click on a cam.
2. **No such tools, or the page fails:** `timeout 60 python3 pipeline/stake_cams.py <codes>`, for the pick and, in Colorado, `CO070`. Copper, Snowbird and Jackson (Raymer) only. **Any other resort: never fetch its cam or its own page.**

Read the pick and, in Colorado, the I-70 three:
- The flat top of the snow, not a drift against the post: whole inches, a range at least 1" wide. Only the 24-hour side: the left at Aspen Highlands and Steamboat.
- **A-Basin** is too small in two columns: `resize_window` to about 500 wide (one column), scroll to its card, one more screenshot. Still no: "stake not readable", its two gauges stand.
- **Each with its own since-when**, from its label: Copper's and A-Basin's hold about 24 hours, Winter Park's since noon or 4 pm (unsettled). No label: "on the board", never "new". **Never rank stakes cleared at different times on the number alone.**
- **The same hours for all:** only by taking off what the same stake showed last evening, in `live/stakes.csv` (`writer` ending `/afternoon`, `morning` today; the 5:15 pm update reads them before a GO): this low less that high, to this high less that low, the low never under 0, "at least … since 5:20 pm": snow settles. Good for all three: Winter Park's is cleared before that reading, Copper's (about 4 am) and A-Basin's (5 am) after this one. Lower than last evening, or a picture from after its clearing: don't subtract.
- Dark, iced over, drifted, dead, over 30 minutes old, wiped since the earlier one, or no clearly wiped part beside old snow: "stake not readable". Copper's from 4:00 on: the same, unless it still shows at least what the earlier one did. No guess, no second try.
- An eyeball estimate, experimental: never a report, never the snow number in line 1. **It never moves the pick by itself:** it can back a switch only when at least 2" ahead, as step 5 says.
- A picture he pastes: same rules, and it is never saved, committed or posted. Of the cams, only the page's three small pictures are kept ([below](#the-page)); nothing else of them is.

## The page
`https://tefla1337.github.io/Storm-chaser/#go`, for a pick at one of the I-70 three only. `pipeline/early_page.py` reads and works out every number; its header says how. Its two commands take about 20 s and 10 s.
1. **`start`** (step 1) prints what it read: gauges, snow still to come, wind, cold, light, lifts, the drive, alerts, avalanche, and whether another resort is just as good. Use its numbers in the message too, so the two agree; steps 2 and 3 stay as the fallback for whatever it names `NOT READ`. `NO PAGE`: go on without one.
2. **The stakes:** write this morning's rows in `live/stakes.csv` as soon as they are read (step 7 has the columns); the page takes last evening's off by itself.
3. **The words,** by 3:51, in `<scratch folder>/words.json`: `site` (the pick; `call` SKIP and `why` when it is called off), `read` (two paragraphs, 80 to 110 words in all) and `ski` (two or three sentences). Voice, facts and warnings: the comment "the morning of a GO day" in `app/app.js`. On Dec 22 HRRR's 20 mph on top of Winter Park was 5 to 8 at Berthoud Pass's station: name that kind of doubt only when the cold or a hold hangs on it.
4. **`python3 pipeline/early_page.py finish <scratch folder>`**, after step 4's COtrip reading (it runs the drive again with it), with `--pic SITE=FILE@LEFT,TOP,WIDTH,HEIGHT` for each stake that was legible: a cut from this run's own screenshot, whose file the browser tool names (`[Image source: …]`), the stake and its marks only, about 3 wide to 2 high. It writes `live/early.json`. Fix a line it names if there is time.
5. **Push at once,** alone: `live/early.json`, `live/stakes.csv`, and `live/road-now.json` if step 4 wrote it. The page reads GitHub's copy, so it is up as soon as the push is through. Refused twice: the whole message, no link.

The three pictures are overwritten by the next GO day's; the address is open to anyone, which Aybars knows (Dec 24, `DECISIONS.md`).

## The message
**With the page pushed,** line 1 below, the "just as good" sentence if there is one, and the link, about 40 words: `**GO Winter Park, no change. Leave by 5:15.** Nothing overnight beats last night's pick. Copper is just as good: its 5:00 report decides, before you turn off I-70 at Empire. [Stakes, roads and how it'll ski](https://tefla1337.github.io/Storm-chaser/#go)`. A closure on his way or a new warning is the one thing more. **Without it,** all of this:

Read in ten seconds, half asleep: aim at 90 words, cap 130. Over it, cut in this order: the app's address, "Models disagree", the taper, a stake that isn't the pick's; never line 1 or the roads line. Bold starts, in this order. Nothing [personal](SCAN.md#nothing-personal), no generic [warning](SCAN.md#warnings).
1. **The call, whether it changed, when to leave, and the one reason:** `**GO Winter Park, no change. Leave by 5:15.** Nothing overnight beats last night's pick.` A stronger reason only if it is a fact: the most at the gauges by more than 1", or the most still to come by at least 0.5" in both models. Changed: the new place first, then the fact that did it. Cancelled: `**Stay home: …**`, with the fact. The time is the `Leave Denver` line's; `now` there, or a time that will have passed when he reads it: `Leave now.`
   - Best day is another one: `**GO Copper, but Sunday is the day it names. Going today: leave by 5:15.**`
   - Another I-70 resort just as good: that sentence (step 5) right after it.
2. **One line per resort,** in Colorado always the I-70 three and the pick, the pick first: `**Copper:** 5" deeper at the gauge since 4 pm, still snowing. 0.5–1.5" more by 9, about 2" by noon. Tapers about 4 pm.`
   - **So far** is always the gauge, 4 pm to the hour read, so all three cover the same hours (two gauges: both if they differ). Water where depth says nothing. "Deeper at the gauge", never "new"; never call a gauge or sensor a report.
   - The stake only where it adds something, with its own since-when: `Stake, by eye: at least 3 to 5" since 5:20 pm (snow settles)`, or `3 to 4" since it was last cleared (noon or 4 pm)`.
   - The rest is pasted from step 2: never a number of your own, never one model as fact. "Models disagree on snow now" may be left out; flakes in the picture settle it: `still snowing at 3:38`.
3. **Roads and avalanche, one line,** about 35 words: the answer, from step 4's sentences, shortened. The surface now by stretch, what is falling, closures or a traction law, the time read; an estimate is called one. Then the level at the pick, "backcountry". Never a line or link that sends him to check a road.
   - `**Roads, 3:48:** snow-covered from Floyd Hill over Berthoud Pass, wet in Denver. Light snow all the way, hardest at the pass. Traction law on I-70, no closures. Avalanche: considerable, backcountry.`
   - COtrip not read: what is known, and from where. `**Roads, by sensors and forecast:** snow likely from Floyd Hill up, possible in Denver, where it is snowing now. Berthoud Pass is an estimate. Closures not known.`
   - An NWS alert only for what it adds. No alert: "no alerts at" the places the check names, never "none on the drive"; a place it calls not read is said to be not read. For Snowmass and the Highlands it also asks Glenwood Canyon and CO-82.
4. **The report to look at before leaving,** with its link (line 1 already names it: link it there, no line here): Copper's is stamped 5:00 every day ([page](https://www.coppercolorado.com/the-mountain/conditions-weather/snow-report)); the others mostly came between 5:05 and after 9. Never yesterday's number, never an estimate.
5. The app: `https://tefla1337.github.io/Storm-chaser/`. What wasn't read is named once, before it ("Gauges not read.").

### When to leave
From his door in Denver. The check prints the time, or `now`. The 5:15 is his (Dec 23); the rest is **our estimate**, from the dry drive times in `playbook/chase-rules.md` and lifts at about 9.

| To | Leave by | There on dry roads |
|---|---|---|
| Winter Park, Copper, A-Basin | 5:15 | 6:45 to 7:15 |
| Steamboat | 4:15 | 7:15 to 7:45 |
| Snowmass, Aspen Highlands | 4:15, or before this message if the evening's roads look bad | 7:45 to 8:15 |

The Aspen drive has the least to spare, so [the 5:15 pm update](SCAN.md#the-515-pm-update-1717-mt) settles that day and its leave time the evening before; this check can only confirm it or call it off. A trip where he is already there (Utah, Jackson): no leave time, only the road to the lifts.

## If something is missing

| Without | The check still does | And says |
|---|---|---|
| `flow` page, a gauge, a sensor, the stake, the alerts | The rest | Which one wasn't read. Never a 0 in its place |
| COtrip (no PC, or the page fails) | Step 4's drive sentences: sensors, airports, forecast | What the road is by those, and "closures not known" |
| `early_check.py` itself (an error, no gate line) | Reads `live/decisions.csv` by hand: each region's newest `call` row that holds today. A GO: goes on, with the leave times above. None, or past 5:30: ends silently | "Gauges and alerts not read" |
| GitHub (no push) | All of it, as the message | "Not saved to GitHub" |
