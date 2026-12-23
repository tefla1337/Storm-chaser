# Evening write-up, 5 am check and quiet morning log

**DRAFT, not in force: no scheduled run follows this file.** `pipeline/SCAN.md` is what runs. This file says only what
differs from it: where a step here links there, do that section as written, plus the differences beside the link.
Reasons, dates and checks: `pipeline/SCAN-NOTES.md`, "Evening edition" (not part of a run's read). Sections 1 to 5 describe
the system after the switch; during the trial week, [section 6](#6-trial-week) changes where things are written.

| Run | Clock (MT) | Message to his phone |
|---|---|---|
| [Evening write-up](#1-evening-write-up-1717-mt) | 17:17, daily | the brief |
| [5 am check](#3-5-am-check-507-mt) | 5:07, does nothing unless a GO or WATCH covers today | a few lines on those days only |
| [Quiet morning log](#4-quiet-morning-log-1007-mt) | 10:07, daily | only if something is broken |

## 1. Evening write-up (17:17 MT)
Daily, whatever the weather: a quiet evening gets the same sections at the same depth.

### Run order
1. Note the start time (`TZ=America/Denver date '+%F %H:%M'`). [Dispatch](SCAN.md#dispatch-first) `flow`, `plumes` and `obs`.
2. Check that `live/reported.csv` has today's rows. None: do [the morning log](#4-quiet-morning-log-1007-mt)'s steps 2 to 4 now, and say so in Data gaps.
3. Read [what the evening reads](#what-the-evening-reads), text first.
4. Fetch the branches about 8 minutes after step 1. Then the family totals ([section 2](#2-late-utah-charts)).
5. What the [effort ladder](SCAN.md#effort-ladder) adds: [signal](SCAN.md#when-a-target-has-a-signal), [WATCH or higher](SCAN.md#at-watch-or-higher).
6. [Short-range trial](SCAN.md#short-range-guidance-trial), while it runs: provisional call first, then one look, this one. The candidates are the resorts in play tomorrow and the day after.
7. [Blind second forecast](SCAN.md#blind-second-forecast-tier-12-at-commit-only) if due, before our own call.
8. [Think](SCAN.md#2-think): **tomorrow first**, then the week, then the long range.
9. Rows ([section 5](#5-what-each-run-logs)): [forecast](SCAN.md#write-step-4-forecast-log), [single morning](SCAN.md#single-morning-number), [expert log](SCAN.md#expert-log), [expert rows](SCAN.md#expert-rows), [timing](SCAN.md#when-it-falls).
10. Lines made by code, in this order: `nws_rows.py --write`, [Jackson shadow](SCAN.md#jackson-headline-shadow), [band and odds](SCAN.md#band-and-odds-by-code), [picture](SCAN.md#picture-by-code), each in its morning form (no `--afternoon`).
11. [Open calls, `TODO.md` verify line, decision row, "Did you ski" line](SCAN.md#write-step-3-open-calls-and-the-decision-log). The "Did you ski" line may be asked the same evening.
12. [What to write](#what-to-write); [radar line](SCAN.md#write-step-2-radar-line); [web app's overview](SCAN.md#the-web-apps-overview); on Thursdays the season note's words ([step 5](SCAN.md#write-step-5-thursdays-the-weekly-season-note): "The bar right now", chases, storm list, log line).
13. [System problem](SCAN.md#write-step-6-system-problems), if any. [Inputs as issued](SCAN.md#inputs-as-issued), then [`brief_check.py`](SCAN.md#write-step-7-check-for-skipped-steps-then-commit) (no `--afternoon`), commit (`Evening brief YYYY-MM-DD`), push.
14. [Final message](SCAN.md#write-step-8-final-message): title line, link, bold opening, then the whole Tomorrow section, then the picture line.

### What the evening reads
The [Always](SCAN.md#always) list, with these differences. **Every source is quoted with its day and time**; a morning post's "today" is over and its "tonight" has begun, so give the day's name.

| Source | At 5:17 pm | Do |
|---|---|---|
| Resort reports, stakes, since-close | Read by the morning log | Take them from `live/reported.csv`. Don't open the pages again, except for a resort logged `estimated` |
| Project-memory sync | Done by the morning log | Read `DECISIONS.md` and the season note's availability lines |
| OpenSnow posts (Evan, Alan, Joel, Sam) | From the morning, usually 8 to 13 h old | Read them all, as every day. Label each "Tue morning"; if one was updated since, use that |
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
- **`## What fell`:** today's reports from `live/reported.csv` in the usual table, then one line per call that covered this morning: called, reported, over or under. If a window is still open, say so and don't grade it.
- **Region sections:** from the day after tomorrow on, unless a region has nothing in play tomorrow. **Days lines** start tomorrow: three days from the NWS page, then days 4 to 7 in words.
- **Data gaps** also names: which 12z runs were in, the family run used, the age of the oldest expert post used.
- The footer keeps every label. "Afternoon look:" reads `none, this is the evening write-up`; "Inputs as issued" is the evening's.

## 2. Late Utah charts
The 12z charts are late or missing about half the time, so an evening without them is normal. **Never wait for them.**
1. Run [`fam_total.py`](SCAN.md#always) after step 4's fetch, not before: its readings land about 8 minutes after a dispatch. It takes the newest run it can read.
2. Name the run beside every family amount ("Monday night's run"). "A NEWER RUN MAY BE UP": check `plumes` once. If the picture is there, its shape may be described; its amounts can't be quoted.
3. If the 12z isn't in, say it in one line where it matters most, and name the one call it bears on: "Today's midday Utah charts weren't in; if they put the European family above N" at Jackson, the WATCH becomes a GO." Nothing at stake: only Data gaps.
4. A window that runs past the end of the chart: `fam_total.py` refuses, and there is no figure.

**Later that night, rerun nothing.** The app's tables, maps and family numbers refresh by themselves every hour. No second write-up, no edited amount, no call changed because a chart came in. If a chat with him changes a call, the chat logs its own row; otherwise the 5 am check or the next evening does.

## 3. 5 am check (5:07 MT)
**Gate, before anything else:** in `live/decisions.csv`, for each region, the newest `call` row (by `issued`, then `time`) whose `ski_from`..`ski_to` holds today. None of them GO or WATCH: stop. No reads, no commit; the final message is `No check today.` and nothing more.

Otherwise, done by about 5:20, for the resorts that row names (`site`, `alt_sites`). **For Colorado also Copper, Winter Park and A-Basin, named or not:** they share the drive, and the better one may be one the evening didn't name.
1. Dispatch `flow` once. Read last evening's Tomorrow section.
2. **New snow so far**, from each resort's own page ([snow reports](SCAN.md#resort-snow-reports), [since close](SCAN.md#snow-since-the-lifts-closed), [stakes](SCAN.md#the-named-stakes)):

   | Out by about 5:10 | Resorts |
   |---|---|
   | Yes | Copper |
   | About half the time | Steamboat, Snowbird |
   | Often not until 5:30 to 5:45, some days later | Winter Park, A-Basin |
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
7. **Changed** (call, pick, or a named alternative added or dropped on purpose): append the [`call` row](SCAN.md#write-step-3-open-calls-and-the-decision-log) now, before the message. Not changed: no row. Never a forecast, timing or expert row.
8. **Write it, in this one place each:**
   - Brief: append `## 5 am check (Wed 12/23)` at the end of the newest evening file, 4 to 8 lines: the pick and whether it changed and why; new snow; hours to come; avalanche; roads. Change nothing above it.
   - Overview: put one sentence first under `## Overall (…)`, starting `**Wednesday 5:15 am:**`. Leave the heading and its date alone, or the app drops the section.
9. Commit (`5 am check YYYY-MM-DD`), push. The message is those same lines, pick first, with the file's link.

## 4. Quiet morning log (10:07 MT)
Data work only: no forecast, no brief, no overview, no radar line.
1. If last evening left no `live/briefs/<yesterday>.md`, that is broken: say so in the message, and run the evening write-up now as a catch-up ([section 5](#5-what-each-run-logs)).
2. The [project-memory sync](SCAN.md#always), with any `Decision log row:` lines found there.
3. [Resort reports](SCAN.md#resort-snow-reports), [snow since close](SCAN.md#snow-since-the-lifts-closed) and [the named stakes](SCAN.md#the-named-stakes) to `live/reported.csv`.
4. [Spot-check](SCAN.md#spot-check).
5. The `opensnow-model` rows ([expert rows](SCAN.md#expert-rows)) whenever Colorado has snow in the next 5 days. They stay here so the rows keep one reading hour.
6. [While a storm is falling](SCAN.md#while-a-storm-is-falling), and the morning after: the station line in the open call.
7. Any [verification](SCAN.md#at-verification) `TODO.md` lists for today: fill the `live/` file and tick the line. The evening tells him how it went.
8. His "did you ski" answers found in the memory file: `did` rows. The app files its own.
9. Thursdays: the season note's [Standing table](SCAN.md#write-step-5-thursdays-the-weekly-season-note) only.
10. Commit (`Morning log YYYY-MM-DD`), push.

**Message:** nothing broken: `Morning log done.` and nothing more. Broken means last evening's write-up is missing, no resort page could be read, or the push failed: one line on what, and what he should do.

**Moved to the evening:** the brief and picture, every forecast, timing, `nws` and Jackson shadow row, expert posts and their log, avalanche and road lines, the short-range trial, the overview, the radar line, the "Did you ski" question and the issue record.

## 5. What each run logs
**Labels agreed with the grading thread (Dec 23), not merged.** Its reviewed rule replaces this table before any evening row is graded.

| Run | `writer` ends | Writes |
|---|---|---|
| Evening | `/evening` | Everything `SCAN.md` Write step 3 and 4 ask for. `issued` = that evening's date; first report morning = tomorrow or later |
| 5 am check | `/5am` | A `call` row, only when the call or pick changed. No forecast row |
| Morning log | none | `reported.csv`, `reported_check.csv`, `opensnow-model` and `did` rows, copied chat rows |
| Catch-up | `/evening-late` | As the evening, `issued` and `time` = when it runs, never backdated; first report morning = tomorrow or later from then |

- **Done marker:** the last commit heads the overview `## Overall (YYYY-MM-DD, evening)`; the missed-run alert looks for it. A catch-up uses the same heading.
- During the trial every row's `writer` ends `/evening-trial`.
- An evening run that starts late but before midnight is still `/evening`. After midnight it is a catch-up, and its file is named for the day it runs. That evening's normal write-up then replaces the file; the catch-up's rows stay.
- The expert log's `scan` column has only `morning` and `afternoon`: the evening writes `afternoon`.
- Tomorrow's report counts snow since 5 am today, so an evening row for it is partly a report of what fell. The [NWS row](SCAN.md#expert-rows) for that window comes from a grid issued before 11 am, or is refused. Paste what the script prints.

## 6. Trial week
Sun Dec 27 to Sat Jan 2 (default). The morning scan and the afternoon look run exactly as now. **The morning brief is the one he acts on and the one that counts.** The quiet morning log is not trialled: the full scan does its work.

**Evening write-up, 17:47** (after the 17:17 look has finished). Section 1, except:
- **Work in a scratch copy:** `cp -r` the clone to `/tmp/eve`. There, put into `live/forecasts.csv`, `live/decisions.csv` and `live/timing.csv` the real file's rows issued before the trial began, then all rows of the same file in `live/evening/`. In decisions add the real log's later rows that no scan or afternoon look wrote (`did`, `/chat`, `/5am`). Write the brief there as `live/briefs/<date>.md` and run every script from that copy. They then work unchanged.
- **Don't open today's morning brief, its update or today's rows until the write-up is done.** "Yesterday's call" is last evening's write-up (the first evening: yesterday's brief).
- **Copy back only:** the brief to `live/evening/<date>.md`, its two `.svg` files and `.inputs.json` beside it, its overview to `live/evening/overview.md`, and today's new rows appended to `live/evening/forecasts.csv`, `decisions.csv` and `timing.csv` (the first evening creates them with the real files' header lines). Change the link in the brief and message to the `live/evening/` address.
- **Not touched:** `live/forecasts.csv`, `live/decisions.csv`, `live/timing.csv`, `live/briefs/`, `live/overview.md`, `live/radar.md`, `TODO.md`, the `live/` calls. Put what they would have said in Data gaps. An expert post the day's other runs did not log goes to the real `live/experts.csv`.
- **Skip:** the blind second forecast and the Jackson shadow row (`--write` off).
- **Message:** first line `TRIAL, evening write-up. The morning brief still counts.` If its call for any day differs from the logged one, the second line says how. Then as in step 14.
- **Last line of the file:** `Trial run: started HH:MM, written HH:MM MT · brief_check: N misses (names) · steps not done: …`. Not misses: a missing `live/` call, `TODO.md` or `radar.md` line, and avalanche or road lines for a GO whose day is over. The picture is captioned "morning brief" until the switch.

**5 am check, 5:07.** Section 3, on the real `live/decisions.csv`. It appends to `live/evening/<yesterday>.md` (no such file: message only) and leaves the overview alone. A changed pick is something he may act on, so its row goes to the real log. After 5:00 the scorer shows it and doesn't grade it.

**How he compares:** each evening's message against the next morning's brief. Nothing to fill in. On Jan 3 he is asked: did the evening one answer what you needed for the next day; did you still need the morning one; did the 5 am lines come in time?

**What decides it (fixed before the week starts):**

| Measure | Read from | Ready to switch |
|---|---|---|
| Runs that came | `live/evening/` files | at least 6 of 7, none late past 18:30 |
| Skipped steps | each file's last line, against `brief_check.py` run on that day's morning brief | no evening without a Tomorrow section; no more misses in the week than the mornings had |
| Cost | the scheduled task's run times and his usage page | shown beside the morning run's; no pass mark, he judges |
| 5 am check | commits, on days with a GO or WATCH | on his phone by 5:25. No such day in the week: the check stays "on trial" after the switch |
| His verdict | his answer on Jan 3 | yes. Without it nothing switches |

Accuracy is not a measure: seven evenings can't show it.

## 7. Turning it on
### Trial start
1. The grading rule for evening rows is merged (section 5), and this file's first line says "ON TRIAL, Dec 27 to Jan 2".
2. Aybars, scheduled tasks on claude.ai. Both new ones copy "Storm Chaser afternoon look": same project, model, computer, permission mode, push on. Change only:
   - **Storm Chaser evening trial:** daily 17:47 Mountain. Prompt: "Attach tefla1337/Storm-chaser with push access and clone it. Read CLAUDE.md. Follow pipeline/SCAN-EVENING.md section 6 (trial) and section 1 exactly. Finish with the message it asks for."
   - **Storm Chaser 5 am check:** daily 5:07 Mountain. Prompt: "Attach tefla1337/Storm-chaser with push access and clone it. Follow pipeline/SCAN-EVENING.md section 3 exactly, its gate first; until Jan 3 also section 6's 5 am paragraph. If the gate says stop, finish with the one line it gives."
3. His computer must be on with the Claude app open at both times: the resort and OpenSnow pages need its browser.
4. No code change, and no edit to `SCAN.md`, `CLAUDE.md` or `PROJECT_INSTRUCTIONS.md`.

### Switch, in one PR, after his yes
1. **`pipeline/SCAN.md`:** Run order "Morning" and "Afternoon" point here; "Afternoon second look" goes, and Write step 1's format gains the Tomorrow section; bump **Method version** (what a forecast reads changes) with its line in `SCAN-NOTES.md`; add `evening`, `evening-late` and `5am` to the `writer` list. This file loses its draft line and section 6.
2. **`pipeline/score_forecasts.py`:** `WRITER_RUNS` (and its test) gets the same three, or their labels print "(malformed)". Plus whatever the grading rule needs.
3. **`pipeline/brief_check.py`:** `SECTIONS` gets "Tomorrow"; days ahead start tomorrow, so a GO already skied asks for nothing (`IMPROVE.md`); the "yesterday's afternoon update" check and the "Afternoon look:" footer label go.
4. **`pipeline/app_data.py`, `app/app.js`:** show the Tomorrow and 5 am check sections, which `brief()` now drops; `oldWords` turns at about 7 pm, not 1 pm.
5. **`pipeline/brief_visual.py`:** "morning brief" and the am/pm trend note become the evening's.
6. **`pipeline/check_freshness.py`:** fail when no `live/briefs/<today MT>.md` is on main. Its 04:40 UTC run is 9:40 pm here: that is the missed-evening alert.
7. **Words elsewhere:** `CLAUDE.md` (tiered read, scheduled tasks), `PROJECT_INSTRUCTIONS.md` (the newest brief is last evening's, with a 5 am check on ski days; the next *run* copies rows), `ROADMAP.md` §4 and its daily-scan lines, `playbook/decide.md`, `playbook/method.md` "Answer format", `pipeline/README.md`, `pipeline/REVIEW.md`, `live/briefs/README.md`, root `README.md`. One `DECISIONS.md` line.
8. **Aybars, the same day, after the merge:** "Storm Chaser afternoon look": prompt becomes "Follow pipeline/SCAN-EVENING.md section 1 exactly", 17:17 stays, push on. "Storm Chaser daily brief": rename to "morning log", 10:07 stays, prompt "Follow pipeline/SCAN-EVENING.md section 4 exactly", push as settled in section 8. Pause "evening trial". The last morning brief is that day's; the evening write-up follows it.
9. **Going back:** put the two old prompts back and revert the PR. The logs need no repair.

## 8. Open points
1. **Do silent runs buzz his phone?** Every scheduled task ends with a message, and push is on or off for the whole task. *Default:* morning log push off, with failures shown by the freshness email; 5 am push on, accepting one short line on other days. *Settles it:* does "No PR replies needed." buzz him now?
2. **Trial words in the app?** The app keeps the morning's words, so the week tests the write-up, not the app as his one page. *Default:* leave it. Showing the evening's needs a small app change first.
3. **How evening rows are graded** (grading thread): tomorrow's number is half known by 5 pm; the matching NWS row is 12 h old or missing; NBM is read at the evening's hour. *Default:* section 5, nothing graded until the rule is merged.
4. **5:07 or later?** At 5:07 Winter Park and A-Basin are often not out yet. *Default:* 5:07, as he asked for 5 am. 5:45 would have most of them, and may be after he has left.
5. **What replaces the short-range trial after Jan 3?** Tomorrow's timing rests on it. *Default:* `hours.md` stays every evening either way; the plumes follow the Jan 3 review.
