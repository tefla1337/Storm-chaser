# A short update: procedure

Four a day, between the three main updates of `pipeline/SCAN.md`. Each reads one new release, for our seven resorts, and usually changes nothing: that is a good result, not a missed one. Read this file and `CLAUDE.md` (it loads by itself), and nothing else of the repo unless a line below sends you there. About 25 tool calls in all. Why it is built this way: `pipeline/SCAN-NOTES.md`, "The short updates".

**One new run is one more vote, not a new answer.** Over two winters of runs the newest European run was no closer than the average of the last three (`research/backtest.md`, "Is the newest European run closer than the average of the last three?"). Ensembles count over single runs. Compare a run with the run before it of the SAME model, never with another model's.

## 1. Which one is this?
`TZ=America/Denver date '+%F %H:%M'`, then `git pull`. Every clock time is Mountain time.

| Started | NAME | It waits for | Until | On his phone |
|---|---|---|---|---|
| 11:45 am to 12:45 pm | `noon` | 12z European single run, 12z American ensemble | 12:25 | One line |
| 4:00 to 5:30 pm | `utah` | Utah's 12z charts, which some days never post | 16:40 | One line |
| 5:45 to 8 pm | `evening` | 18z European single run and American ensemble | 18:25 | One line |
| 11 to 11:45 pm | `night` | 00z European single run | 23:50 | Nothing (step 6) |

- **Any other hour, or the same one is in `live/updates/` already** (a file of today within the row's hours whose `"short"` isn't empty): change nothing, end with `Short update not due.`
- **`utah` only:** no `## ` heading of `live/states.md` ends `(<today>, afternoon)`: the afternoon update was missed. Do that one instead, whole (`SCAN.md`, "The afternoon update"), with its own labels, and not this file.
- **`noon` must be pushed by 1 pm,** when the afternoon update starts. Not done by then: change nothing and end; that one reads the same runs.
- **`night` must be pushed before midnight.** Not done by then: change nothing and end.

## 2. Wait, before you read anything more
`python3 pipeline/wait_runs.py --for NAME --until HH:MM`, **with the command's time limit set to 10 minutes.** Exit 3: the same command again, at once. 0: go on. Any other exit: go on with what is there, and the sentence of step 5 names the run that wasn't in. `night` with any exit but 0: change nothing and end.

## 3. Read
`python3 pipeline/short_read.py --for NAME`. It prints the new run against the one before at every resort, each of our numbers and calls beside it, and a last line that says what to do. Its rule, fixed before the first one ran, is in its header:
- **LOOK AT:** the average of NBM, the European and the American ensemble over that storm has moved by 5" or more, or by 2" or more and at least a third, since we last changed something.
- **DANGER:** the new single run has under half its last run's water on the mornings of a standing GO or WATCH. This is the only thing one single run can raise.
- **BY EYE:** it couldn't compare; judge by the same bar from what it prints.

**`utah` also reads,** and `evening` whatever of it wasn't out at 4:35:
- **NWS discussions** (`https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=AFDGJT&limit=1&fmt=text`, then `AFDBOU`; `AFDRIW` too if a storm is due at Jackson): only the discussion part, by its "Issued" time. Did the forecaster's reasoning for tomorrow or for a storm of ours change?
- **A Colorado GO for tomorrow:** the rating line, pasted as `python3 pipeline/avalanche.py <site code>` prints it (out since 4:30); the road line (`SCAN.md`, "At WATCH or higher", Roads: tomorrow's drive is on the page since 4 pm); the stakes, once, by `pipeline/SCAN-EARLY.md`, "The stake", item 1 only: a row each in `live/stakes.csv` for the pick, Winter Park, Copper and A-Basin, `morning` = tomorrow, `writer` as in step 4. A GO in another state for tomorrow: its stake the same way.

**Colorado's call for tomorrow** was made at 1:25 pm. `utah` and `evening` look at it again: does anything read here change GO or SKIP, or the resort? The early check at 3:40 am starts from whatever stands.

## 4. Decide
First `sed -n '/^## /p' live/states.md` and the parts of `live/states.md` and `live/overview.md` that speak of what was named, no more.

| The last line says | Do |
|---|---|
| Nothing reaches the bar, and no discussion changed our reason | **No number, no call, no word changes.** Step 5 |
| LOOK or BY EYE, but an earlier look since our last change weighed the same thing (`## Latest look` or its file in `live/updates/` says so) and it has not moved on; or it rests on a run our numbers already have (`## Notes` names the runs: the 1:25 pm update reads the 12z European ensemble before the copy this page compares) | The same: nothing changes |
| LOOK at one of our numbers | **The number.** Start at ours plus or minus what the average moved, whole inches; stay nearer to ours if only one of the three models moved. Then `SCAN.md`, "Write step 4: forecast log" and, if the day is a GO's or WATCH's best day, "Single-morning number": the rows. Then the words of that state and trip that name it, and `## What changed`: one or two sentences |
| A discussion, the rating, the roads or the reason changed, not the number | The words it touches only |
| DANGER, or anything that would make, drop or move a GO, a WATCH or a Tier 1 or 2 call | **A call never changes on a single run alone.** Is an ensemble with it, or the discussions? No: the call stands, and the sentence opens with the danger ("One run cut Sunday's storm in half; the call stands until Monday's ensembles"). Yes: open `SCAN.md`, "Draft call and live trips", "At WATCH or higher" and "Write step 3: open calls and the decision log", and `playbook/chase-rules.md`, and do that part by the full rules, a blind second forecast included where they ask for one |

- **`night`:** he is asleep and the overnight update comes in four hours. Change something only when a GO or WATCH for the day after tomorrow or later appears or falls. **No number and no call for tomorrow after 9 pm:** it would never be graded.
- **Rows:** `method` and `writer` as the read's second to last line prints them, that same clock on all of them (`<model>/short@HH:MM`; the model as in `SCAN.md`, "Method version"). No `three_way.py --write`, `owed.py`, `rest_of_storm.py`, `nws_rows.py`, `issue_record.py` or expert rows: those are the main updates'.
- **Words:** edit in place. **Never change a heading's date or label,** and write nothing for a section that nothing moved. Plain short sentences, the name of the place, inches and days; a run goes by its z start ("the 12z European"); "NBM", never "Blend". A trip's paragraphs have no labels, bold or lists. The repo is public: nobody's plans or name but the skiing.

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
3. One commit: `live/overview.md`, the new `live/updates/` file and whatever else you changed, `Update <today> short, <HH:MM>`. Push to `main`. Refused: fetch, rebase keeping both runs' rows, `preflight.py`, push. Never force. A main update has been pushed meanwhile: leave yours out and end.

## 6. The message
- **`noon`, `utah`, `evening`:** the sentence, what changed first ("Alta's Saturday storm is down to 12" from 16".") or "Nothing moved" in it, then on its own line `https://tefla1337.github.io/Storm-chaser/`. Nothing else: no list, no numbers of the day, no question.
- **`night`:** no message and no notification, unless a GO or WATCH appeared or fell; then as above, with the call first. Else end with the one line `Quiet: nothing for the phone.`
