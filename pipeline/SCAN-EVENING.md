# Evening write-up, 5 am check and quiet morning log

**DRAFT, not in force: no scheduled run follows this file.** `pipeline/SCAN.md` is what runs. This file says only what
differs from it: where a step here links there, do that section as written, plus the differences beside the link.
Reasons, how the trial is judged, and the start and switch checklists: `pipeline/SCAN-NOTES.md`, "Evening edition" (not part
of a run's read). Sections 1 to 5 describe the system after the switch; in the trial week [section 6](#6-trial-week) comes first.

| Run | Clock (MT) | Message to his phone |
|---|---|---|
| [Evening write-up](#1-evening-write-up-1717-mt) | 17:17, daily | the brief |
| [5 am check](#3-5-am-check-507-mt) | 5:07, does nothing unless a GO or WATCH covers today | a few lines on those days only |
| [Quiet morning log](#4-quiet-morning-log-1007-mt) | 10:07, daily | only if something is broken |

## 1. Evening write-up (17:17 MT)
Daily, whatever the weather: a quiet evening gets the same sections at the same depth.

### May it write?
Run `python3 pipeline/check_freshness.py --evening` before anything else, and do what its line says (hours and reasons: `pipeline/score_forecasts.py` header, "Evening edition"):
- **STOP:** end here. The final message is that line. ("can't reach GitHub": ask twice more, 2 minutes apart, first.)
- **WRITE:** all of it. Every row's `writer` ends as the line says (`/evening`, or `/evening-late` for a start from 6 to 9 pm).
- **WORDS ONLY** (a start after 9 pm): the write-up, the overview, and a `call` row (`/evening-late`) if a call changes. No `live/forecasts.csv` or `live/timing.csv` row, no `issue_record.py` (footer: "Inputs as issued: none, words only"), no picture, so no range or odds of ours: name last evening's numbers as last evening's, and NBM's as NBM's.
- **WRITE LATE** (midnight to 4 pm, last evening never came): a full [late forecast](#late-forecast-the-evening-was-missed).

### Late forecast (the evening was missed)
Section 1 as written, on this morning's sources (read them as [`SCAN.md`](SCAN.md#always) does), with these differences:
- **Dated today, the day it is really written, never last evening.** File `live/briefs/YYYY-MM-DD.md`. Title `# Late forecast, Wed Dec 30`. First line under it, plain, not bold: `LATE: written Wed 7:31 am, because Tuesday evening's write-up didn't run.` The final message starts with that line too.
- **Before `## Tomorrow`, a `## Today (Wed 12/30)`:** what the resorts reported, the hours still to come, the call that stands, and what the 5 am check did if it ran. After noon, one line.
- **Rows:** `writer` ends `/evening-missed`, `issued` today, **first report morning tomorrow or later**, whatever the hour. No expert or `nws` row: tonight's run logs those. A `call` row for today goes in at its real time; after the region's cutoff (5 am in Colorado) it is shown, not graded.
- **Step 13:** `issue_record.py --missed` (its own file; tonight's stays free). **Step 12:** the overview heading is `## Overall (YYYY-MM-DD, missed)`, today's date. **Step 14:** the commit is `Late forecast YYYY-MM-DD`.
- Not pushed by 5 pm: drop it (`git reset --hard origin/main`), send it as the message. Tonight's run takes over.

### Run order
1. Note the start time (`TZ=America/Denver date '+%F %H:%M'`). [Dispatch](SCAN.md#dispatch-first) `flow`, `plumes` and `obs`.
2. Check that `live/reported.csv` has today's rows. None: do [the morning log](#4-quiet-morning-log-1007-mt)'s steps 2 to 4 now, and say so in Data gaps.
3. Read [what the evening reads](#what-the-evening-reads), text first.
4. Fetch the branches about 8 minutes after step 1; one that is [stale or missing](SCAN.md#stale-or-missing-branches) gets its one dispatch and second look. Then the family totals ([section 2](#2-late-utah-charts)).
5. What the [effort ladder](SCAN.md#effort-ladder) adds: [signal](SCAN.md#when-a-target-has-a-signal), [WATCH or higher](SCAN.md#at-watch-or-higher).
6. [Short-range trial](SCAN.md#short-range-guidance-trial), while it runs: provisional call first, then one look, this one. The candidates are the resorts in play tomorrow and the day after.
7. [Blind second forecast](SCAN.md#blind-second-forecast-tier-12-at-commit-only) if due, before our own call.
8. [Think](SCAN.md#2-think): **tomorrow first**, then the week, then the long range.
9. Rows ([section 5](#5-what-each-run-logs)): [forecast](SCAN.md#write-step-4-forecast-log), [single morning](SCAN.md#single-morning-number), [expert log](SCAN.md#expert-log), [expert rows](SCAN.md#expert-rows), [timing](SCAN.md#when-it-falls).
10. Lines made by code, in this order: `nws` rows ([section 5](#5-what-each-run-logs)), [Jackson shadow](SCAN.md#jackson-headline-shadow), [band and odds](SCAN.md#band-and-odds-by-code), [picture](SCAN.md#picture-by-code), each in its morning form (no `--afternoon`).
11. [Open calls, `TODO.md` verify line, decision row, "Did you ski" line](SCAN.md#write-step-3-open-calls-and-the-decision-log). The "Did you ski" line may be asked the same evening.
12. [What to write](#what-to-write); [radar line](SCAN.md#write-step-2-radar-line); [web app's overview](SCAN.md#the-web-apps-overview), headed `## Overall (YYYY-MM-DD, evening)`; on Thursdays the season note's words ([step 5](SCAN.md#write-step-5-thursdays-the-weekly-season-note): "The bar right now", chases, storm list, log line).
13. [System problem](SCAN.md#write-step-6-system-problems), if any. [Inputs as issued](SCAN.md#inputs-as-issued) **every evening except on WORDS ONLY, even with no row to log**: without that record no row of the evening counts. If it says today's record is already committed (a morning brief ran by mistake): run it again with `--replace`, and write that day's brief file anew. Then [`brief_check.py`](SCAN.md#write-step-7-check-for-skipped-steps-then-commit) (no `--afternoon`).
14. **One commit** (`Evening brief YYYY-MM-DD`) with the rows, the issue record and the overview heading. Then `python3 pipeline/check_freshness.py --evening --push`:
    - STOP, already written, too early or not switched on: drop the commit (`git reset --hard origin/main`), push nothing; the message is that line.
    - Any other STOP ("can't reach GitHub", "can't be used"), or a push that fails for the network: **keep the commit, never reset.** Ask again every 5 minutes, up to 6 times. Still no: send the write-up as the message, first line `Not saved to GitHub: <the STOP line>`.
    - PUSH, all of it: push to `main`.
    - PUSH THE WORDS ONLY: take out the forecast and timing rows, the issue record, the picture and our ranges, amend, push.
    - Push refused because `main` moved: fetch, ask again, only then rebase and push. Never force.
15. [Final message](SCAN.md#write-step-8-final-message): title line, link, bold opening, then the whole Tomorrow section, then the picture line.

### What the evening reads
The [Always](SCAN.md#always) list, with these differences. **Every source is quoted with its day and time**; a morning post's "today" is over and its "tonight" has begun, so give the day's name.

| Source | At 5:17 pm | Do |
|---|---|---|
| Resort reports, stakes, since-close | Read by the morning log | Take them from `live/reported.csv`. Don't open the pages again, except for a resort logged `estimated` |
| Project-memory sync | Done by the morning log | Read `DECISIONS.md` and the season note's availability lines |
| OpenSnow posts (Evan, Alan, Joel, Sam) | From the morning, usually 8 to 13 h old | Read them all. Label each "Tue morning"; if one was updated since, use that |
| [Colorado by resort](SCAN.md#colorado-by-resort) pages | OpenSnow's model, current | Read for the numbers. Their `opensnow-model` rows are the morning log's: make none here |
| Seth, Jim, WeatherBell | As in `SCAN.md` | Same triggers. Seth often posts at night: take the last 24 h |
| NWS discussions | Afternoon ones: Riverton, Boulder and Grand Junction about 2:30 to 5 pm, Salt Lake about noon to 1 pm (next about 9 pm) | These replace the morning ones; don't read both. Take the newest full issuance and any later update. **One product can carry parts written hours or a day earlier: quote each part by its own "Issued at" line** |
| WPC `PMDEPD`, CPC `PMDMRD` | Early afternoon issue | Read as always |
| NWS point forecast | Offices re-issue at different hours, 11 am to 5 pm | Give each grid's issue time |
| `flow` | 12z IFS, AIFS, GEFS; NBM 22z or 23z | Name any 12z run that isn't in; don't wait |
| `flow` `latest/hours.md` | HRRR and NBM 18z, from 4 pm today to about 11 am the day after tomorrow | **Read every evening.** It is where "when does it fall" comes from. Where HRRR and NBM differ by 2"+ for tomorrow at a resort in play, say so in one line |
| RRFS plume | 18z | Under the trial's cap |
| Utah Snow Ensemble | 12z on some evenings | [Section 2](#2-late-utah-charts) |
| Avalanche | CAIC's new forecast (4:30 pm) already covers tomorrow. Bridger-Teton's line gives tomorrow. Utah's covers until morning only | Paste `avalanche.py`'s line. Alta, or a line with no rating for tomorrow: "tomorrow's rating isn't out yet", with the link |
| Roads | Tonight's status, not tomorrow's | One line with the time checked, for a Tier 3 GO or a Tier 1 or 2 trip at COMMIT |

### What to write
**`live/briefs/YYYY-MM-DD.md`, dated the evening it is written**, in the format and [writing rules](SCAN.md#rules-for-the-writing) of [Write step 1](SCAN.md#write-step-1-the-brief), with these differences:
- **A late forecast already has today's name** (its first line says LATE): move it aside first, then write this evening's as always.
  `D=$(TZ=America/Denver date +%F); cd live/briefs && for x in md light.svg dark.svg; do [ ! -e $D.$x ] || git mv $D.$x $D-missed.$x; done; sed -i "s#/live/briefs/$D\.#/live/briefs/$D-missed.#g" $D-missed.md; cd ../..`
- **Days by name everywhere** ("Wednesday", not "tomorrow"), the overview included: the app still shows these words the next morning.
- **Bold opening:** is tomorrow worth it, where, and when the snow falls. Then the week's or season's headline, if there is one. A new trip GO or WATCH may go first.
- **`## Tomorrow (Wed 12/23)`** is a new section, first after the picture. In this order:
  1. The call: GO, WATCH or SKIP with the pick and the alternative. No call: "nothing to chase", and whether it is a nice, OK or rough day to be out, and why: the app's own tag (`git show origin/site:data/app.json` after fetching `site`: `sites.<CODE>.days`).
  2. For each resort in play (none in play: only the best one or two), one bullet: the **24 h number** for that morning's report; **how much of it is already down**; [after the lifts close](SCAN.md#snow-after-the-lifts-close-in-the-brief); 5 am to first chair; to noon; after noon; the heaviest hours. Name the source, run and age.
     - The number is ours if we logged one, else NBM's, called NBM's. No new amount of ours without a row.
     - "Already down" is in words only (most, about half, little): NBM's 24 h in `latest/nbm.md` against NBM's 4 pm to 5 am in `latest/hours.md`. They cover slightly different hours, so never print the difference.
     - Snow that falls after 5 am is on the next day's report.
  3. If the call rests on lift-hours snow: the ["Storm days"](../playbook/chase-rules.md#storm-days-tier-3-yours) rule, by name.
  4. Wind, temperature and light during lift hours, from the NWS steps that cover 5 am to 5 pm.
  5. At a GO: the avalanche line and the road line.
  6. One line: what would change this by 5 am, and whether a 5 am check will run.
- **One home per number:** the code-made lines (range, band, odds, "after the lifts close" bullet) and the reasoning stay in the region's section, where `brief_check.py` looks. Tomorrow gives the most likely, the timing and one sentence of why, and links the region.
- **`## What fell`:** today's reports from `live/reported.csv` in the usual table, the [reported since-close line](SCAN.md#snow-after-the-lifts-close-in-the-brief), then one line per call that covered this morning: called, reported, over or under. If a window is still open, say so and don't grade it.
- **Region sections:** every region gets one. Nothing in play there tomorrow: write it as the morning brief does. Something in play: keep the code-made lines and the reasoning, link Tomorrow for the day itself, and give the prose to the day after tomorrow on.
- **Days lines** start tomorrow: three days from the NWS page, then days 4 to 7 in words.
- **Data gaps** also names: which 12z runs were in, the family run used, the age of the oldest expert post used.
- The footer drops "Afternoon look:" and keeps the rest.

## 2. Late Utah charts
The 12z charts are late or missing about half the time, so an evening without them is normal. **Never wait for them.**
1. Run [`fam_total.py`](SCAN.md#always) after step 4's fetch, not before: its readings land about 8 minutes after a dispatch. It takes the newest run it can read.
2. Name the run beside every family amount ("Monday night's run"). "A NEWER RUN MAY BE UP": check `plumes` once. If the picture is there, its shape may be described; its amounts can't be quoted.
3. If the 12z isn't in, say it in one line where it matters most, and name the one call it bears on: "Today's midday Utah charts weren't in; if they put the European family above N" at Jackson, the WATCH becomes a GO." Nothing at stake: only Data gaps.

**Later that night, rerun nothing.** The app's tables, maps and family numbers refresh by themselves every hour. No second write-up, no edited amount, no call changed because a chart came in. If a chat with him changes a call, the chat logs its own row; otherwise the 5 am check or the next evening does.

## 3. 5 am check (5:07 MT)
**Gate, before anything else.** Started after 6:30 am (a late catch-up by the app): stop, `5 am check started too late.` Otherwise, for each region, find the newest `call` row in `live/decisions.csv` (by `issued`, then `time`) whose `ski_from`..`ski_to` holds today; a newer `Decision log row:` line in the [project memory](SCAN.md#always) counts as one (the morning log copies it). After the switch, with last evening missed (the overview has no `## Overall (<yesterday>, evening)`): the call that stands is checked all the same, and the first line says which day it is from. Never write the late forecast here: the catch-up or the morning log does, and reads this check's row. None of them GO or WATCH: stop. No other reads, no commit; the final message is `No check today.` and nothing more.

Otherwise, done by about 5:20, for the resorts that row names (`site`, `alt_sites`). **For Colorado also Copper, Winter Park and A-Basin, named or not:** they share the drive, and the better one may be one the evening didn't name.
1. Dispatch `flow` once. Read last evening's Tomorrow section (none: the newest brief).
2. **New snow so far**, from each resort's own page ([snow reports](SCAN.md#resort-snow-reports), [since close](SCAN.md#snow-since-the-lifts-closed), [stakes](SCAN.md#the-named-stakes)):

   | Out by about 5:10 (8 mornings, Dec 15 to 22) | Resorts |
   |---|---|
   | Every day | Copper |
   | 3 in 8 | Snowbird, Steamboat, Winter Park |
   | 1 in 8; most by 5:40 | A-Basin |
   | Not known yet: look | Jackson's stakes (the avalanche center's sheet) |
   | No | Alta, Targhee, Snowmass, Aspen Highlands |

   - Check the page's date and time. **Not out: say "not out at 5:12"** with the link, and give the overnight hours from step 3 as the models' forecast, not as snow that fell. Never an older morning's number, never an estimate.
   - Look once more at the end if a missing report could change the pick. Don't wait past 5:20.
   - Copper and Steamboat may print the snow since the close. For the others: "since the close: not published".
   - Don't write to `live/reported.csv`: the morning log does.
3. **Hours still to come:** `flow` `latest/hours.md`, current ski day: to first chair, to noon, after noon, each model's run and age. The dispatch usually publishes in 2 to 5 minutes; not there yet: use the page that is, with its age.
4. **Avalanche:** `avalanche.py <codes>`. Utah's and Bridger-Teton's new forecasts come out around 7 am: if the line is last night's or "unavailable", say so.
5. **Roads:** the official source ([roads](SCAN.md#at-watch-or-higher)), time checked. Unreadable: "route status unavailable", with the link.
6. **Pick:** it stands unless something new outweighs it: a report, a road or lift closure, clearly more open terrain (from the resorts' own pages), or snow timing. Name the thing and its number. A model update alone is not enough. A lift on hold for avalanche work is not a reason ([card](../playbook/chase-rules.md#avalanche-holds-on-a-storm-morning-tier-3)).
7. **Log it, every time the check runs, before the message:** one [`call` row](SCAN.md#write-step-3-open-calls-and-the-decision-log) for each region checked, `writer` ending `/5am`, "kept" included (first word of the note: `kept`, `switched` or `cancelled`; a cancelled day is a SKIP). **`ski_from` = `ski_to` = today**, even when the call covers more days: a longer row would stand in the app and the next brief as the call for the days after. `best_day` is today if it was already, else blank. The evening's call is the one graded. Never a forecast, timing or expert row.
8. **Write it, in this one place each:**
   - Brief: append `## 5 am check (Wed 12/23)` at the end of the newest evening file, 4 to 8 lines: the pick and whether it changed and why; new snow; hours to come; avalanche; roads. Change nothing above it.
   - Overview: put one sentence first under `## Overall (…)`, starting `**Wednesday 5:15 am:**`. Leave the heading and its date alone, or the app drops the section.
9. Commit (`5 am check YYYY-MM-DD`), push. The message is those same lines, pick first, with the file's link.

## 4. Quiet morning log (10:07 MT)
Data work only: no forecast, no brief, no overview, no radar line.
1. `python3 pipeline/check_freshness.py --evening`. WRITE LATE: last evening was missed and nobody has made it up. Do steps 2 to 10, then the [late forecast](#late-forecast-the-evening-was-missed), and say so in the message. Any other line: go on.
2. The [project-memory sync](SCAN.md#always), with any `Decision log row:` lines found there.
3. [Resort reports](SCAN.md#resort-snow-reports), [snow since close](SCAN.md#snow-since-the-lifts-closed) and [the named stakes](SCAN.md#the-named-stakes) to `live/reported.csv`.
4. [Spot-check](SCAN.md#spot-check).
5. The `opensnow-model` rows ([expert rows](SCAN.md#expert-rows)) whenever Colorado has snow in the next 5 days. They stay here so the rows keep one reading hour.
6. [While a storm is falling](SCAN.md#while-a-storm-is-falling), and the morning after: the station line in the open call.
7. Any [verification](SCAN.md#at-verification) `TODO.md` lists for today: fill the `live/` file and tick the line. The evening tells him how it went.
8. His "did you ski" answers found in the memory file: `did` rows. The app files its own.
9. Thursdays: the season note's [Standing table](SCAN.md#write-step-5-thursdays-the-weekly-season-note) only.
10. Commit (`Morning log YYYY-MM-DD`), push. Never touch `live/overview.md` (its evening heading is what the missed-run alert reads) or run `issue_record.py`, except in a late forecast.

**Message:** nothing broken: `Morning log done.` and nothing more. Broken means last evening was missed (step 1), no resort page could be read, or the push failed: one line on what, and what he should do.

## 5. What each run logs
How each row is graded: `pipeline/score_forecasts.py` header, "Evening edition" (its home).

| Run | `writer` ends | Writes |
|---|---|---|
| Evening, started before 6 pm | `/evening` | Everything `SCAN.md` Write steps 3 and 4 ask for, except the `nws` rule below. `issued` = that evening's date; first report morning = tomorrow or later |
| Evening, started 6 to 9 pm | `/evening-late` | The same |
| Late forecast, midnight to 4 pm | `/evening-missed` | `forecasts.csv`, `timing.csv` and `call` rows, `issued` = that day; first report morning = the next day or later |
| 5 am check | `/5am` | One `call` row a region, today only, every time it runs |
| Morning log | none | `reported.csv`, `reported_check.csv`, `opensnow-model` and `did` rows, copied chat rows |

- **`nws` rows:** none for a window whose first report is tomorrow morning. Its first hours are over, so the script falls back to a grid from this morning. Run this instead of `nws_rows.py --write`:
  `python3 pipeline/nws_rows.py | grep -v ",$(TZ=America/Denver date -d tomorrow +%F)," >> live/forecasts.csv`
  Name each window left out in Data gaps: `no nws row, <SITE> <first>..<last>: only this morning's grid holds it`.
- The expert log's `scan` column has only `morning` and `afternoon`: the evening writes `afternoon`.

## 6. Trial week
Sun Dec 27 to Sat Jan 2 (default). The morning scan and the afternoon look run exactly as now. **The morning brief is the one he acts on and the one that counts.** The quiet morning log is not trialled: the full scan does its work.

**Evening write-up, 17:47** (after the 17:17 look has finished). All of section 1 is done in a scratch copy, `/tmp/eve`, where `live/` and `TODO.md` are set back to last midnight: the scripts work there unchanged and this morning's call isn't in it. Only `live/evening/` goes back to the repo.
**Start**, in the clone's folder. **No `--evening` gate:** it answers STOP until the switch. This is the gate instead: no `READY` (started before 17:00 or from 21:00 on, today's already there, or an error) means stop, `No trial evening today: <why>.`
```bash
D=$(TZ=America/Denver date +%F); H=$(TZ=America/Denver date +%H); R=$PWD; echo "$D from $R"
[ $H -ge 17 ] && [ $H -lt 21 ] && git pull -q && [ ! -e live/evening/$D.md ] && git fetch -q --deepen=400 origin main && rm -rf /tmp/eve && cp -r . /tmp/eve && cd /tmp/eve &&
git remote set-url --push origin none && git restore --source=$(TZ=America/Denver git rev-list -1 --first-parent --before="$D 00:00" HEAD) live TODO.md &&
git restore live/reported.csv live/reported_check.csv live/experts.csv 'live/season-*' && git show HEAD:live/decisions.csv | grep -v "^call,$D,.*/\(scan\|afternoon\)," > live/decisions.csv &&
for f in forecasts timing decisions; do [ ! -e live/evening/$f.csv ] || cat live/evening/$f.csv >> live/$f.csv; done && echo READY
```
**Then section 1 from step 1, every command run in `/tmp/eve`**, with these differences:
- **Until the finish, don't open:** anything under the real clone's `live/`; today's commits (`git log`, `git diff`) or the repo's GitHub pages; the app, or `app.json` beyond `sites.<CODE>.days`; the season note beyond availability; the scorecard beyond its top lines. "Yesterday's call" is `live/evening/<yesterday>.md` (the first evening: yesterday's brief).
- **Every `writer` ends `/evening-trial`**, decision rows too. **Step 2:** no rows for today: say so in Data gaps and go on; don't do the morning log's steps. **Step 7:** no blind forecast. **Step 10:** no `jackson_shadow.py`. **Step 11:** no "Did you ski" line. **Step 13:** `issue_record.py --replace`; a system problem goes in the message, not in `IMPROVE.md`.
- **First line under the title:** `TRIAL evening write-up. The morning brief still counts; a scan or chat looking for the newest brief skips this file.` **Last line of the file:** `Trial run: started HH:MM, written HH:MM MT · brief_check: <misses, or none> · steps not done: <names, or none>`.
- **`brief_check.py`:** expected, not misses: no "Afternoon look:"; the avalanche or road line of a GO whose day is over. It can't see these, so look: Tomorrow has all its parts, each Days line starts tomorrow, every number names its source and window, no "tomorrow" without the day's name.

**Finish, instead of step 14.** Don't commit in `/tmp/eve`, and don't ask `--evening --push`: it answers STOP, and nothing here is dropped for that. `D` and `R` are what Start printed:
```bash
D=<date>; R=<clone>; cd $R && git pull -q; mkdir -p live/evening && sed -i "s#/live/briefs/$D#/live/evening/$D#g" /tmp/eve/live/briefs/$D.md && cp /tmp/eve/live/briefs/$D.* /tmp/eve/live/overview.md live/evening/
for f in forecasts timing decisions; do grep -E "^(call,)?$D,.*/evening-trial\b" /tmp/eve/live/$f.csv >> live/evening/$f.csv; done
git add live/evening && git commit -qm "Evening trial $D" && git push origin HEAD:main
```
Push refused, or GitHub out of reach: `git pull --rebase`, push again, every 5 minutes, up to 6 times. Never reset. **Message:** as in step 15, the TRIAL line first. If its call for any day differs from the logged one (now open `live/decisions.csv`), the next line says how.

**5 am check, 5:07.** Section 3 on the real `live/decisions.csv`: it checks the logged call and its row goes there, since he may act on it. It reads last evening's Tomorrow section in `live/evening/<yesterday>.md` and adds its lines at the end of that file (no such file: message only). It leaves the overview and `live/briefs/` alone.
