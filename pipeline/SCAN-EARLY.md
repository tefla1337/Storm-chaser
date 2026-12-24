# The early check

One scheduled run a day, in the cloud, starting about 3:40 am MT, so its message is on his phone by 3:55. It is silent, with no commit, unless a GO covers today, in any region. The call was made the evening before: this confirms it and, in Colorado, helps him choose between Winter Park, Copper and A-Basin. The two written updates: `pipeline/SCAN.md`. Its prompt, and why the times and sources are these: `pipeline/SCAN-NOTES.md`, "Early check" (not part of the run's read).

## Gate, before anything else
On a fresh clone of `main`, from its root: `python3 pipeline/early_check.py`. Its first line decides:
- **`STOP: …`** (no GO today, already done, or past 5:30 am, when he has left): end the run there. No other read but the chat's row below, no commit, **no message of any kind**.
- **`CHECK: …`**: go on. It has already printed when to leave, the overnight gauges, Aspen's own sensors when Snowmass is named, whether Copper has reported, and the NWS alerts. For Colorado that covers Winter Park, Copper and A-Basin, named or not: they share the drive.
- **Neither, or an error:** not a STOP. Go by hand ([If something is missing](#if-something-is-missing)).

**A chat's call that couldn't be pushed** may sit in the [project memory](SCAN.md#always). On `CHECK`, and on `STOP: no GO covers today`, open it if this run can. A `Decision log row:` line there whose days hold today, stamped later than the region's latest row for today in `live/decisions.csv` (latest by `issued` and `time`, not the lowest line): append it to that file as [SCAN.md](SCAN.md#write-step-3-open-calls-and-the-decision-log) says (nothing personal in its note), run the command again, and go by the new first line. Can't open it, or nothing newer: go by the line you have.

## Steps
**The message leaves by 3:55, with whatever is in hand;** the log and the app come after it. Started after 4:10: skip the wait in step 1 and send within 5 minutes.
1. Right after `CHECK`, dispatch `flow` once: `gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/flow.yml/dispatches -f ref=main`. It publishes in 1 to 5 minutes. Not there by 3:50: use the page that is, with its age. Meanwhile read the region's `### Next ski day` in `live/states.md` and [the stake](#the-stake).
2. **Snow still to come:** `flow` `latest/hours.md`, current ski day: 5 to 9 am, 9 to noon, after noon, HRRR and NBM, for the pick and, in Colorado, Winter Park, Copper and A-Basin. Usually the 2 am runs; name an older one.
3. **Avalanche:** `python3 pipeline/avalanche.py <codes>`. Colorado's line is last evening's, for today. Utah's and Bridger-Teton's come out around 7 am: say "not out yet" if today isn't in it.
4. **Roads.** No program can read Colorado's road status: say so, give what the NWS alert says of the I-70 mountains and the passes, and the link to open before he leaves. For the pass itself read the resort beside it in `hours.md` (Winter Park for Berthoud Pass, A-Basin for the Eisenhower Tunnel, Copper for Vail Pass). Jackson and Utah can be read with `curl`: `https://www.wyoroad.info/pls/Browse/WRR.RoutesResults?SelectedRoute=WY22` (Teton Pass, "Last update at") and `https://cottonwoodcanyons.udot.utah.gov` (dated posts, newest first). Quote their time; never "open" because nothing was found.
5. **The pick** stands unless a **named new fact** outweighs it: a closure or a new warning on the way, a call changed in a chat, or a storm that did not come (gauges near zero and the models adding little: SKIP). A model run alone is not enough, nor are gauges alone: they sit miles from the stakes and can be off by an inch or two; nor is [a stake](#the-stake) by itself. Exception: another resort's stake 2"+ above the pick's over the same hours, with its gauge or both hourly models also ahead by 1"+, is a named new fact, and overrides "just as good" below. `NOT TODAY` on the `CHECK` line: the call's best day is another one, and line 1 of the message says so.
   **With an I-70 pick, is another I-70 resort just as good?** Yes when it is no more than 1" behind the pick at the gauges (A-Basin has two: the higher) **and** no more than 1" behind by noon in HRRR and in NBM, each on its own. A reading missing: not known, so say nothing. The pick stays, and the message adds whose report decides:
   - Copper against Winter Park: `Copper is just as good: its 5:00 report decides, before you turn off I-70 at Empire.` He leaves at 5:15, and US-40 to Winter Park leaves I-70 there. Copper the pick: `Winter Park is just as good: Copper's 5:00 report decides, …`. With a number of ours for **Winter Park** on this morning's report (a `system-day` row, else a one-morning window), give the one to beat, read on Copper's **Overnight** tile (its 24 Hour also holds yesterday's daytime snow): `… decides: Copper if its Overnight shows more than our 5" for Winter Park, …`; Copper the pick: `… stay with Copper if its Overnight shows at least our 5" for Winter Park, …`. No Winter Park number: leave it out.
   - With A-Basin: `A-Basin is just as good: check its report before Empire; not up, stay with <pick>.` All three close: Copper's line alone decides, and A-Basin gets only `just as good too`. A-Basin's has no fixed hour and is often not up by 5:15. A-Basin the pick: name the other resort instead.
   - The evening's call named a second I-70 resort and it is now behind: `Copper was close last night, now behind.`
6. **Send the message** ([below](#the-message)).
7. **Log it, every time the check runs:** one [`call` row](SCAN.md#write-step-3-open-calls-and-the-decision-log) for each region checked, `writer` ending `/5am` (the check's name in the log, whatever its clock; `time` is when the row is written, never before 3:00), "kept" included. First word of the note: `kept`, `switched` or `cancelled` (a cancelled day is a SKIP). A resort called just as good is named after it. `alt_sites` keeps what the evening's row had; nothing is added. **`ski_from` = `ski_to` = today**, even when the call covers more days: a longer row would stand in the app as the call for the days after. `best_day` is today if it was already, else blank. No snow number: never a forecast, timing or expert row. Don't write to `live/reported.csv`: the 10 am update does. Each stake looked at, read or not, is one row in `live/stakes.csv` (columns: its header).
8. **Write it in two places.** Change no section's date, or the app drops it.
   - `live/states.md`: `### Early check (Wed 12/23, 3:50 am)`, first under the state: the message's points, with the avalanche line as printed, the runs' ages and each source's time.
   - `live/overview.md`: one sentence first under `## Overall (…)`, starting `**Wednesday 3:50 am:**`. It may name the call.
9. `python3 pipeline/save_update.py`, then the [pre-push check](SCAN.md#write-step-7-check-save-then-commit) (its item 4; fix each line it names and run both again; one you can't fix: push all the same). One commit with the row, any stake row, both word files and the `live/updates/` file it named (`Early check YYYY-MM-DD`), push; [refused](SCAN.md#late-missed-twice-or-refused). Still refused: one more message, "Not saved to GitHub: the app shows last evening's page."

## The stake
While step 1's page builds: `timeout 60 python3 pipeline/stake_cams.py <codes>`, for the pick and, in Colorado, `CABTP CO070 SCEC2`. It saves the pictures of Copper, Snowbird and Jackson (Raymer's stake, not Rendezvous Bowl) and says how old each is and what the wipe means. Look at them for 2 minutes at most, then delete the folder. **Not read by 3:50: leave it out; the message never waits for it.**
- Read where the flat top of the snow meets the numbers, not a drift against the post: whole inches, a range at least 1" wide. An earlier picture shows how much is new since it was taken.
- Dark, iced over, drifted, `NO PICTURE`, wiped since the earlier one, or old snow at the numbers with no clearly wiped part beside it: "stake not readable". Copper's picture taken 4:00 or later may be wiped: not readable either, unless it still shows at least what the earlier one did. No guess, no second try.
- It is an eyeball estimate, experimental: never a report, never in `live/reported.csv`, never the snow number in line 1. **It never moves the pick by itself:** it can back a switch only when it puts that resort at least 2" ahead of the pick over the same hours, and its gauge or both hourly models are ahead too (step 5).
- **Every other resort: never fetch its cam or its page.** The script prints a line for the message that points to his own tool, `tools/stakes/`, which only he starts.

**He pastes a sheet into this thread:** answer it first, log after. For each stake: whole inches as a range, "eyeball", with the picture's time and since when (the script prints each stake's wipe; `pipeline/obs.json`). One you can't read: say so. Stakes wiped at different hours hold different snow: say which has the longer count, and don't rank them on the number alone. The pick moves only by the rule above; if it does, a new `call` row. Then one `live/stakes.csv` row each, pushed. The pictures are never saved, committed or posted.

## The message
Read in 20 seconds, half asleep: about 100 words, at most about 130. Bold starts, one line each, in this order. Nothing [personal](SCAN.md#nothing-personal).
1. **The call, whether it changed, when to leave:** `**GO Winter Park, no change. Leave by 5:15.**` Changed: the new place first, then the fact that did it. Cancelled: `**Stay home: …**`, with the fact. The time is the `Leave Denver` line's; `now` there, or a time that will have passed when he reads it: `Leave now.`
   - Best day is another one: `**GO Copper, but Sunday is the day it names. Going today: leave by 5:15.**`
   - Another I-70 resort just as good: that sentence (step 5) right after it.
2. **Overnight:** at the gauges, 4 pm to the hour read, in Colorado the I-70 three side by side in one line (and the pick, if it is another): how much deeper the ground is, or water where depth says nothing. Say "at the gauge". Never turn water or depth into inches of new snow, and never call a gauge or sensor a report.
   Then the stake, one sentence: `Copper's stake at 3:38, eyeball, experimental: 5 to 6" since about 4:30 yesterday morning, 3" of it since 10 pm.` And the script's `For the message:` line, if it printed one.
3. **To come:** the same resorts side by side in one line: by 9, and by noon; after noon only if it changes the day. Both models, as a range, to the half inch at finest.
4. **Roads:** the alert in a few words, then `[COtrip](https://www.cotrip.org)` to open before leaving. No alert: "no alerts at" the places the check names, never "none on the drive"; a place it calls not read is said to be not read. For Snowmass and the Highlands it also asks Glenwood Canyon and CO-82.
5. **Avalanche:** the level at the pick, "backcountry".
6. **Not in yet:** `No resort has reported at 3:50.` Then the one to look at before leaving, with its link: Copper's is stamped 5:00 every day ([page](https://www.coppercolorado.com/the-mountain/conditions-weather/snow-report)); the others mostly came between 5:05 and after 9. Never yesterday's number, never an estimate (the stake stays in line 2).

Last, the app: `https://tefla1337.github.io/Storm-chaser/`. A reading that failed is named in its own line ("gauges not read").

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
| `early_check.py` itself (an error, no gate line) | Reads `live/decisions.csv` by hand: each region's newest `call` row that holds today. A GO: goes on, with the leave times above. None, or past 5:30: ends silently | "Gauges and alerts not read" |
| GitHub (no push) | All of it, as the message | "Not saved to GitHub" |
