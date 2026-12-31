# A short update: procedure

Four a day, between the three main updates of `pipeline/SCAN.md`. Each reads one new release, for our seven resorts, and usually changes nothing: that is a good result, not a missed one. Read this file and `CLAUDE.md` (it loads by itself), and nothing else of the repo unless a line below sends you there: `CLAUDE.md`'s reading list, its open `IMPROVE.md` item and its critic note are not for a short update. About 25 tool calls in all. Why it is built this way: `pipeline/SCAN-NOTES.md`, "The short updates".

**One new run is one more vote, not a new answer.** Over two winters of runs the newest European run was no closer than the average of the last three (`research/backtest.md`, "Is the newest European run closer than the average of the last three?"). Ensembles count over single runs. Compare a run with the run before it of the SAME model, never with another model's.

## 1. Which one is this?
`git pull`, then `python3 pipeline/short_read.py --due`. Every clock time is Mountain time.

| Started | NAME | It waits for | Until | On his phone |
|---|---|---|---|---|
| 11:45 am to 12:45 pm | `noon` | 12z European single run, 12z American ensemble | 12:25 | One line |
| 4:00 to 5:15 pm | `utah` | Utah's 12z charts, which some days never post | 16:40 | One line |
| 5:45 to 8 pm | `evening` | 18z European single run and American ensemble | 18:25 | One line |
| 11 to 11:45 pm | `night` | 00z European single run | 23:50 | Nothing (step 6) |

- **`DUE: NAME`:** go on. **`NOT DUE` or `ALREADY DONE`:** change nothing, end with `Short update not due.`
- **`AFTERNOON MISSED`** (`utah` only): do the afternoon update instead, whole (`SCAN.md`, "The afternoon update"), with its own labels, and not this file.
- **`noon` must be pushed by 1 pm,** when the afternoon update starts. Not done by then: change nothing and end; that one reads the same runs.
- **`night` must be pushed before midnight.** Not done by then: change nothing and end.

## 2. Wait, before you read anything more
`python3 pipeline/wait_runs.py --for NAME --until HH:MM`, **with the command's time limit set to 10 minutes.** Exit 3 isn't the end of the wait: the same command again, at once, as often as it says 3. 0: go on. Any other exit: go on with what is there, and the sentence of step 5 names the run that wasn't in; but `night` then changes nothing and ends.

## 3. Read
`python3 pipeline/short_read.py --for NAME`. It prints the new run against the one before at every resort, each of our numbers and calls beside it, and a last line that says what to do. Its rule, fixed before the first one ran, is in its header:
- **LOOK AT:** the average of NBM, the European and the American ensemble over that storm has moved by 5" or more, or by 2" or more and at least a third, since that number was last logged.
- **DANGER:** the new single run has under half its last run's water on the mornings of a standing GO or WATCH. This is the only thing one single run can raise.
- **BY EYE:** it couldn't settle it, mostly for tomorrow's report: a run begun today lacks today's first hours, so it prints the two ends the average lies between, and today's water in each run.
- **How far the single run reaches:** its first line names the last report it holds (the 18z run's about 5 days out). The sentence credits it with nothing later.

**`utah` also reads,** and `evening` whatever is new since. Its read prints when the last update was saved, and whether Utah's 12z charts came in after that: then they are a new run, already weighed on a line of their own.
- **NWS discussions** (`https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=AFDGJT&limit=1&fmt=text`, then `AFDBOU`; `AFDRIW` too if a storm is due at Jackson): only the discussion part, by its "Issued" time. `evening`: any issued after the last update was saved, or in the 20 minutes before. Did the forecaster's reasoning for tomorrow or for a storm of ours change?
- **A Colorado GO for tomorrow:** the rating line, pasted as `python3 pipeline/avalanche.py <site code>` prints it (out since 4:30); the road line (`SCAN.md`, "At WATCH or higher", Roads: tomorrow's drive is on the page since 4 pm); the stakes, once, by `pipeline/SCAN-EARLY.md`, "The stake", item 1 only: a row each in `live/stakes.csv` for the pick, Winter Park, Copper and A-Basin, `morning` = tomorrow, `writer` as in step 4. Two minutes, no second try. One that can't be read: its row with `low` and `high` blank and the reason in `note`; the page itself doesn't open: no rows, go on. A GO in another state for tomorrow: its stake the same way. `evening` does these three only if `utah` didn't (no row in `live/stakes.csv` for tomorrow, the words still say the rating comes at 4:30).

**A second opinion's test:** `python3 pipeline/lookbacks.py --tests`. Nearly always `No test to read.` It prints one only when it can be read now and he decides before the next main update that writes to him. Then, unless its words already say "so this stands", do what `SCAN.md`, "The second opinion", says under "The test it named", a second look included. A changed answer goes in the sentence of step 5, first, and is sent, `night` too ("The second opinion on New Year's is now yes, it's good: ..."). No other second look is a short update's.

**Colorado's call for tomorrow** was made at 1:25 pm. `utah` and `evening` look at it again: does anything read here change GO or SKIP, or the resort? The early check at 3:40 am starts from whatever stands.

## 4. Decide
First `sed -n '/^## /p' live/states.md` and the parts of `live/states.md` and `live/overview.md` that speak of what was named, no more.

| The last line says | Do |
|---|---|
| Nothing reaches the bar, and no discussion changed our reason | **No number, no call, no word changes** (but a second opinion's test, step 3). Step 5 |
| LOOK or BY EYE, but an earlier update since that number was logged weighed the same thing (its line says "by the last update too", or `## Latest look` does) and it has not moved on; or it rests on a run our numbers already have (`## Notes` names the runs: the 1:25 pm update reads the 12z European ensemble before the copy this page compares) | The same: nothing changes |
| BY EYE | Judge by the same bar. NBM holds tomorrow's report whole, and at noon so does the single run. Not clearly over it: nothing changes. Over it: as LOOK, with the inches you settle on |
| LOOK at one of our numbers | **The number its line says to start at;** with a line for Utah's charts too, theirs. Move off it only for a reason you name. At Winter Park, first `git fetch -q --depth 1 origin flow && git grep -h "east wind" FETCH_HEAD -- latest/trend.md`: if it says **EAST** for a morning of that storm without "no cut" beside it, log no number there; the next main update makes it (`SCAN.md`, "Colorado's east wind"). The row: `python3 pipeline/short_read.py --row <site code> <its first morning> <inches>` prints it whole: range, water, confidence, and a second line where a best day has a number of its own. Fill in the model and the why, and append it to `live/forecasts.csv`. Then the words of that state and trip that name it, and `## What changed`: two to four plain sentences on why, as `SCAN.md`'s row for it says: a forecaster whose view matters by name, with who that is and a link to the post; ending "No other snow numbers moved." when that is true (copy the shape, never the facts: "The 12z European and American runs both cut Saturday's storm, so I took Alta down to 12" from 14". Steamboat held, because NBM hasn't budged there. No other snow numbers moved.") |
| LOOK at a storm already falling | The same: the read and the row are about what is left of it, never the whole storm's number. If the command stops and names `rest_of_storm.py`, run that and log the row it asks for |
| A discussion, the rating, the roads or the reason changed, not the number | The words it touches only |
| DANGER, or anything that would make, drop or move a GO, a WATCH or a Tier 1 or 2 call | **A call never changes on a single run alone.** Is an ensemble with it, or the discussions? No: the call stands, and the sentence opens with the danger ("One run cut Sunday's storm in half; the call stands until Monday's ensembles"). Yes: open `SCAN.md`, "Draft call and live trips", "At WATCH or higher" and "Write step 3: open calls and the decision log", and `playbook/chase-rules.md`, and do that part by the full rules, a blind second forecast included where they ask for one |

- **`night`:** he is asleep and the overnight update comes in four hours. Change something only when a GO or WATCH for the day after tomorrow or later appears or falls, or for a second opinion's test (step 3). **No number and no call for tomorrow after 9 pm:** it would never be graded.
- **Rows:** `method` and `writer` as the read's second to last line prints them, that same clock on all of them (`<model>/short@HH:MM`; the model as in `SCAN.md`, "Method version"). No `three_way.py --write`, `owed.py`, `nws_rows.py`, `issue_record.py` or expert rows: those are the main updates'.
- **An open trip's number moved:** its paragraphs say what changed in the weather or the snow, or plainly that the cause doesn't show (`SCAN.md`, "An open trip, told in paragraphs", "Our number moved"). The sentence of step 5 gives the reason too, in a few words.
- **A number moved far enough for a `move` row** (`live/lookbacks.csv`, its header, "MOVE ROWS"; `sed -n '/^# MOVE ROWS/,/^row,/p'`): append it in the same commit. `python3 pipeline/lookbacks.py --moves`, after your rows, names each one owed.
- **Words:** edit in place. **Never change a heading's date or label,** and write nothing for a section that nothing moved. Overall's `<!-- days: … -->` lines stay right above their paragraphs; each opens a card, whose later paragraphs have none; change its days or its `show` only when what the card argues from does (`SCAN.md`, "Overall, its shape"). When a new run changes which way most of a model's runs take the low, or their morning, the "hangs on" card is among the words it touches: the page redraws its charts by itself. First run `python3 pipeline/story_charts.py` (after `git fetch -q --depth 1 origin +site:refs/remotes/origin/site`), and say what it shows. The Headline's first sentence is a title, 60 characters at most. Plain short sentences, the name of the place, inches and days; a run goes by its z start ("the 12z European"); "NBM", never "Blend". Snow still to fall at Alta or Jackson is heavy, dense, light or blower only as the `SNOW WORDS` line of `python3 pipeline/fam_total.py CLN <first morning> <last>` has it (`JHRV` for Jackson); cold isn't light. A trip's paragraphs have no labels, bold or lists; the second opinion under them stays word for word (but for its test, step 3), until he has settled the trip, or it is a SKIP and the day to decide (its row in `live/lookbacks.csv`) has passed: then it goes. The repo is public: nobody's plans or name but the skiing.

## 5. Save, check, push
1. The sentence: what the new run showed and what it did to our forecast, 200 characters at most, plain words. Moved nothing: `The 12z European and American runs keep both New Year storms in Utah and Colorado; nothing moved.` It is also the message.
2. ```
   python3 pipeline/save_update.py --short <<'END'
   <the sentence>
   END
   python3 pipeline/brief_check.py --short --issued <today>
   python3 pipeline/preflight.py
   ```
   The save puts the sentence in the app as "Looked again at …" (`## Latest look` in `live/overview.md`; don't write it by hand) and says "Nothing moved" when that is so. Did it say that though you changed something, or the other way round? Look again. Fix each MISS and each line `preflight.py` names; after a fix, all three again. CHECK BY HAND: look, and go on.
3. Not `night`: `python3 pipeline/considering.py --due`. For each `ASK` it prints: `python3 pipeline/considering.py --log asked --days <the days it prints>`, and step 6 asks him.
4. One commit: `live/overview.md`, the new `live/updates/` file and whatever else you changed, `Update <today> short, <HH:MM>`. Push to `main`. Refused: `python3 pipeline/short_read.py --landed` first. It says whether a main update was pushed since your pull (a new file in `live/updates/` without `"short"`): then push nothing and end. If not: rebase keeping both runs' rows, `preflight.py`, push. Never force.

## 6. The message
Posted once, in the run's own thread, which you then resolve if you can (an `ASK` in step 5: not yet).
- **`noon`, `utah`, `evening`:** the sentence, what changed first ("Alta's Saturday storm is down to 12" from 16".") or "Nothing moved" in it, then on its own line `https://tefla1337.github.io/Storm-chaser/`. Nothing else: no list, no numbers of the day, no question but the cards below.
- **`night`:** no message and no notification, unless a GO or WATCH appeared or fell, or a second opinion's answer changed; then as above, with that first. Else end with the one line `Quiet: nothing for the phone.`

**Is he considering this trip?** For each `ASK` of step 5, in the run's own thread, after the message; the thread then stays open:
1. One decision card (`request_decision`) with its question and its options as printed, the first one recommended. What each does, in plain words: a yes keeps the second opinion on, whatever we call the trip, until he settles it; no turns it off, and he can turn it back on. No such tool: the question is the message's last line, and goes to the coordinator too (`message_coordinator`).
2. **His answer comes to that thread,** tapped or in words. `git pull`, then `python3 pipeline/considering.py --log yes --days <the days it printed> --who solo` (or `--who company`, or `--log no`), `preflight.py`, commit, push (refused: rebase, push again), one line back to him, resolve. "Not sure yet": log nothing, tell him it counts as yes and he is asked once more near the trip, resolve. What he says he wants of the storm goes, dated, at the top of the trip's `live/` file: the skiing only, never a reason or a name. Change no call and no words: the next main update does.
