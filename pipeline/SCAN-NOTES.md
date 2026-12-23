# Daily scan: notes and history

Why the steps in `SCAN.md` are what they are: who decided and when, how a problem was found, past examples, superseded
behaviour, and the method-version log. **Not part of the scan's read.** Open it when a step is questioned. The steps
themselves live only in `SCAN.md`, under the same headings. Split out Dec 22 2026 (`DECISIONS.md`); until then these passages sat inside the steps.

- The procedure was agreed with Aybars Dec 11 2026.

## 1. Read (text first, images last; read each thing once)

### Effort ladder
Agreed Dec 11.

### Dispatch first
- GitHub drops most scheduled runs here (Dec 12), so the scan is the reliable trigger. Each job only fetches what's new.
- The flow fetcher stores whatever cycle is newest (00/06/12/18z).

### Always
- **`latest/nbm.md`:** the baseline the NWS and forecasters adjust from. Its snow carries the NBM's own snow ratio. Why its water stops at 36 h: `DECISIONS.md` Dec 22, `pipeline/fetch_nbm.py` header.
- **700 hPa terrain:** audit F-01.
- **`research-data`:** rerun by hand on Aybars's PC, not on a schedule.
- **`obs` `aspen/`:** Aspen station pages, raw and unscored (`IMPROVE.md`, Aspen item).
- **Newest discussion, updates included (Dec 23):** all 2,004 issuances from the four offices, Oct 1 to Dec 23 2026, hold a discussion section, so an
  "update" is the whole product with one part new. Skipping it cost the newer key messages (Salt Lake, Dec 22, 5:19 am against 9:21 pm). The "Issued" line is the best
  date a part has, not a sure one: Riverton's Dec 22 text still carried Monday's stamp.
- **Project memory:** nothing in the repo shows how a scheduled run on Aybars's PC opens that path, or that one has. A chat that can push logs for itself, so what a
  missed read loses is only what a chat could not push.
- **api.weather.gov drops dashes:** `pipeline/fetch_experts.py` header.
- **SKEW:** the flag comes from pooled percentiles and fires on any lopsided spread (it said "GEFS wetter" in 5 of 5 runs Dec 11–13; audit F-04).
- **Family amounts by command (`fam_total.py`, Dec 22):** the scan read two points off the plume's curves and subtracted. For Jackson's reports
  Dec 25–27 it logged the American family as 10", 11.5" and 12" on Dec 20, 21 and 22; the saved pixel readings give 13.4", 14.4" and 17.6"
  (`live/jackson-2026-12-25.md`, "Correction"). They were on `runs-2026-27` five hours before the Dec 22 brief, unread. Where one line hides the
  other, how the command gets a figure and its range: its header.
- **IFS · GEFS column:** its direction is unproven (`IMPROVE.md`).

### Stale or missing branches
- SNOTEL and alta.com did answer from a cloud session on Dec 11 late evening, but keep it in the Actions.
- The Utah text script works locally only with the emSign root added (`SSL_CERT_FILE` = the normal bundle + `pipeline/certs/emsign-root-ca-g1.pem`).

### Colorado by resort
- `snow-summary` pages run ~3,200 characters each.
- Machine-written prose overselling: "solid dump" on a 5" week.
- Joel's regional range hiding splits, Dec 11: "3–6" north" while Steamboat's point forecast was 4–8".
- OpenSnow's numbers are only the starting point; Aybars sees them on his favorites page.
- Why the plumes are read too, Dec 11: ECMWF ran about twice GEFS for Fri night at every Colorado site, the reverse of the Utah split.

### Resort snow reports
- Read every scan: Aybars, Dec 13. The rows in `live/reported.csv`: Aybars, Dec 14 (resort-reported snow is the primary score).
- ~150 tokens a page. These are the numbers the brief reports.
- A `history` row is shown beside the call and never counted in a rate.

### Snow since the lifts closed
Decided Dec 21 and Dec 22 (PRs 102 and 130; `DECISIONS.md`).

### The named stakes
- Scored on a stake Aybars named, not the headline (Dec 14). Page reads checked Dec 14 2026.
- Jackson: the resort's own report shows only "Summit", which is the higher plot, so the avalanche center's sheet is read instead.
- Jackson wind cells: cells 4–5, the current wind, were misread as the average on Dec 15 and 17.
- `rolling-10am` is shown, not scored, because five hours can move snow from one ski day to the next.
- Steamboat's mid-mountain number: a poor one matters even when the summit did well.

### When a target has a signal
- **WeatherBell:** Alta and Jackson are the Tier 1–2 destinations; signed in Dec 11. Its snow is a 10:1 ratio, hence QPF.
- **Seth's trigger** is his section's (snow within 5 days, or a WATCH), not "any signal 3–10 days out", as the ladder said until Dec 23: `ROADMAP.md` §4 reads him when Colorado has a storm.
- **Seth Linden** (Aybars, Dec 12): his live posts are on Facebook, not the website. The group only reshares some of the main page's posts.

### While a storm is falling
The page text is ~2,500 characters. One line per morning puts the storm total on file by verification day.

### At WATCH or higher
- **Road pages:** the ones the web app links (`pipeline/app_days.py`). COtrip could not be read from the cloud run on Dec 21; its travel alerts were on Dec 22.
- **Avalanche line:** `avalanche.py` prints the danger with its valid period, tomorrow's danger and the top problem when the center's feed gives them (UAC's doesn't).
- **Roads** (Aybars: road status once a chase is confirmed; audit F-18, Dec 13 2026). Read only for a live trip or a Tier 3 GO: usage.

### WeatherBell: how to read it
- Codes checked Dec 11. The stations are the nearest WeatherBell has.
- Superseded: opening the chart's image URL and taking one screenshot there (1226×808). Dec 12: in the built-in browser that started a download, so the page body is replaced instead.

### Short-range guidance trial
- Approved by Aybars on Dec 14 2026 as a build-hold exception (grading the system needs short-range data), running from merge.
- It tests whether short-range guidance changes a trip decision in time to act, and it keeps what that guidance said so it can be checked afterward. The trial grades against the provisional call.
- The 17:17 look is the last scheduled look before an early drive.
- RRFS posting times, Dec 14: 00z at ~22 MT, 06z at ~04 MT. `latest_complete_run` is not used because one failing site holds it back.
- Plume fetching has no end date (Aybars, Dec 15; `DECISIONS.md`).
- More sites than plume slots, e.g. Jackson at COMMIT plus two Colorado candidates.
- Grid-point elevation, Dec 14: the Alta-Collins point is 9,287 ft vs the 9,662 ft plot.
- Last valid hour, for example: Monday 12 UTC HRRR at +48 h ends Wednesday 05:00 MST, before a 09:00 opening.

#### Weighing it
Aybars signed off Dec 14.

#### After reading
- Numbers go in the entry because the archive keeps RRFS images only 4 days. The storm archive that reads the `runs:` line: `pipeline/archive_storms.py`.
- A second row the same day: the scorer counts the first row and shows the revision beside it (`score_forecasts.py` header, "Same-day revisions").

#### When it falls
- Aybars, Dec 21 2026: fine that it is rough "as long as it's still based on some decent reasoning".
- Why 6 h steps can't make a split: they end at 5 and 11 am MST, so neither NWS nor NBM says what fell by 9 am.
- The factor: the shape is the source's, the size is ours. Below 0.5 or above 2 means the source is telling another story.

#### Snow after the lifts close, in the brief
- Aybars, Dec 22 2026 (`DECISIONS.md`): shown beside the 24 h, no weighting and no combined score.
- Why `to_report` is its own column: the blocks run to 9 am, and the snow from 5 to 9 am is on the next day's report. Taken with the row's own run and factor, it can't be more than its
  before first chair. It can pass the single-morning number, which is judged apart (Dec 21: 4.5" against 4" at Winter Park), hence "all or nearly all",
  in the picture too.
- Why 60 h: timing rows stop there. Why the stake line: with a 4 pm clearing the morning number may hold no lift-hours snow, so a part of it "after the close" can understate.
- No method bump: one more hour of a source the step already reads, and no logged amount is made differently.

#### RRFS rows in the scorecard
Dec 16. The scorer builds them from the daily RRFS save (`pipeline/rrfs_save.py`, `runs-<season>` `rrfs/`): `rrfs` (NOAA water mean
against SNOTEL water for the station day, a night-before and a morning-of run), and `rrfs-model` (NOAA snowfall mean) and `rrfs-utah`
(the plume's mean snow, verified charts only) against the resort report, one run per morning. The two prerequisites are met there: windows
matched to the observation's own clock (where they can't be, no row and a note), and a regression test that RRFS never counts as coverage in
the missed-storm list (`test_rrfs_score.py`). Windows, run rule and points: `score_forecasts.py` header. HRRR rows (Dec 16) use the same runs
and windows, and a pairing table sets RRFS beside HRRR, NBM and our own single-day call on the same site-days (same header).

#### At verification
The sample through Jan 3 was expected to be almost all Colorado day trips (Dec 19–21 is Colorado only; Dec 22–23 was passed).

## 2. Think

### Rarity
- Aybars, Dec 11, Dec 17 and Dec 20. The two-part label: Aybars, Dec 11.
- Percentile marks: `pipeline/RARITY.md` §5, "Added: percentile marks and gap naming", item 4.
- Why "below a cut" doesn't rule the tier out: a forecast is ranked by its own percentile, and between the cut and the next smaller window total
  it can already reach that tier. Illustration on the Alta 5-day shape, Dec 20 run, n = 64: if all 58 smaller totals sit below 54.9", then
  54.9" against the 55" rare cut ranks p90.6, rare.
- "Windows skipped for gaps" showed a large share at Grand Targhee and Arapahoe Basin in the Dec 20 run.
- No estimate of the chance it's the season's best: seasons vary too much for that to be checkable.
- The resort-window table and the climo tiers rank different populations, so their labels may not mean the same (open, `TODO.md`).

### Lookalikes
Agreed Dec 13. The 7–10 day line was always in the steps; the opening said ~7 days until Dec 23, and no brief from Dec 11 to 22 used one that far out. The 700 mb archive column as model output, not a measurement: audit F-10.

### Draft call and live trips
Claude's proposal, Aybars's to accept by merging its PR (Dec 23).
- **Inches:** the bars in `ROADMAP.md` §1 are relative ("a top-few cycle"), so they can't be compared with a range. The only inches written for a trip are the "Target conditions" in
  `chase-rules.md`, which he gave as a rough figure for Tier 1; the test uses them for both tiers. They say nothing of a cycle's last storm, which he may chase for about 12": that trip is
  still live when the call is GO or WATCH.
- **Why a SKIP can count:** Jackson, Dec 22, 3 days out, 5–22" with a SKIP. By days out alone every quiet storm would get a second forecast; by the call alone, a wrong SKIP never would.
- **Only snow to come:** it is what a second forecaster can call. On Dec 13 Jackson's 14–23" held 7" already down; 7–16" was to come, so not live.
- **On the draft call, after Think:** the test needs the day's own call and range. Yesterday's can differ (Jackson: WATCH on Dec 21, SKIP on Dec 22).
- **The word:** COMMIT is the 2–3 day stage (`ROADMAP.md` §2) and nothing else.

## 3. Write

### Write step 1: the brief
- Format reworked with Aybars, Dec 13 2026 (replaces the Dec 11 "at a glance" format).
- Every region always gets a section: all are reachable, and season progress matters even when quiet.
- "What fell", like for like: a call for Alta-Collins through Sat evening is scored on Alta-Collins through Sat evening, not on the resort's Sat + Sun
  mornings. The Dec 13 brief's "17" vs 9–14"" mixed the two.

#### Data gaps
Audit F-06.

#### Jackson headline shadow
Aybars, Dec 21 2026. What it computes and how it is scored: `pipeline/score_forecasts.py` header, "Jackson Hole headline shadow".

#### Band and odds by code
Aybars, Dec 21 2026. `band_score.py` prints the report mornings each line covers and marks a "single morning".

#### Picture by code
Aybars, Dec 21 2026. It draws the same rows as the band and odds: a multi-morning call is one total, never split by day.

#### Inputs as issued
Audit F-08/F-14; every brief from Dec 14 2026. The scorer uses the `.inputs.json` file's NBM snapshot and SNOTEL stations for every row issued that day, so the
baseline is the NBM you actually saw and the station set can't drift.

#### Rules for the writing
- The rules as a set: Aybars, Dec 13. "NBM", never "the Blend": Dec 21. Likely band and odds: Dec 20 2026. Quiet days: Dec 17.
  A question asked twice is not asked again: Dec 21. Own call before any question: Dec 13. How rare, in conversation: Dec 17.

#### Days line
Aybars, Dec 17 and 21.

#### The web app's overview
Rewritten Dec 23 2026 on his notes about the app; no method bump (it logs no amount).
- **What he said:** he didn't want a headline about our calls, but "just a quick sentence or two on how things are looking across the west broadly". The afternoon paragraph was "word salad". The long range should open with "your overall thoughts" and "identify the real synoptic trends", and each state should get "a simple takeaway section like that".
- **His to change, all Claude's choice:** the word limits, the standings and their tests. 6", 3" and 1" are there to stop loose use; they were not fitted to anything.
- **Long range's sources reach different distances:** `trend.md` stops at day 10; CPC's text and `compare.json` cover the second week.
- **The headings are read by code** (`pipeline/app_data.py`): it skips a heading it doesn't know and lists it as a problem on the page, so change it there first.
- **For later, `brief_check.py`:** the seven headings with their dates, words per section, GO/WATCH/SKIP outside the 5 am sentence, "today" or "tomorrow", a standing from the list (its last line takes what is left, so one always fits), the same sentence in two sections. The afternoon update: one bold sentence, one bullet per region.

### Write step 3: open calls and the decision log
- Verify line in `TODO.md`: Aybars, Dec 21. It waits for that morning's reports because §1 logs station lines "while a storm … is falling, and the morning after".
- Decision log: from Dec 21 2026; `TODO.md` item D.
- Rows from chats: on Dec 22 a chat moved the pick from Winter Park to Copper before the lifts opened and wrote no row; the fallback then covered only his answers.

### Write step 4: forecast log
- **`end` is the day before the last report (Dec 23):** the scorer sums SNOTEL water over the calendar days `start`..`end`, and 19 of a 5 am report's 24 hours
  fall on the day before. Of our 59 `system` rows that name report mornings and were issued through Dec 22, 43 have both dates by this rule. The other 16 stay as logged: 8 from Dec 21 end
  on the last report day, one more day of water, which also leaves 7 storms without a water final call (no earlier call covers that extra day); 5 from Dec 15 are for the next morning's
  report alone and hold that report's day (2 of them the issue day too); 3 for Jackson, Dec 15 to 17, start a day late.
- **`start` may be today (Dec 23), only when tomorrow's report is all that is left.** "Never today" put that row on the report's own day, next to but not touching the earlier rows'
  day before, so the scorer made two storms of one report and graded the second on the wrong day's water. With `end` always the day before the last report, every row for the same last
  report shares that day, so they stay one storm. Such a row is never a water final call (issued on the storm's first day). It still counts among the water rows, on a day partly over
  when it was called. The snow score doesn't read these dates.
- Every forecast is scored, whatever the call: Aybars, Dec 17. Before that a row was due only at ≥ 0.15" or WATCH.
- Repeating the row on later days: lead-time scoring needs it. Storms that fall with no row show up as misses.
- Snow as the primary score: Dec 14.
- The scorer is automatic (obs workflow) and keeps every score in an append-only ledger on the `obs` branch.
- Labels: Dec 17.

#### Single-morning number
Aybars, Dec 21 2026. Scored apart, never in our tallies: `score_forecasts.py` header, "Single-morning calls".

#### Expert rows
- Aybars, Dec 17 2026: score the experts against the resort reports like our own rows, Seth included, and track OpenSnow's per-resort model
  numbers. Rows count from issue date Dec 18 2026 (`EXPERT_START` in the scorer).
- The scorer's key is issued|site|start|end|source, one per row; that is why `start`..`end` copy the snow mornings.
- `nws`: read from the whole stored grid (about 7 days, not only the page's table). What the number is, what it misses and why: the script's
  header. The scorer counts no `nws` row without the script's tag.
- `opensnow-model`: scored in a block beside NBM, not with the experts. The "Next 1-5 Days" total covers other hours, and the scorer counts no row
  without the script's tag. What the number is and why: the script's header.
- How the rows are scored (one-sided bounds, pairing with our row, our slices on each source's own rows, kept out of our tallies and slices): the
  header of `pipeline/score_forecasts.py`. Each expert is scored over time like NBM.

### Write step 5: Thursdays, the weekly season note
ROADMAP §2 asks for it weekly and no run wrote it until Dec 14.

### Write step 7: check for skipped steps, then commit
Aybars, Dec 21.

### Write step 8: final message
The GitHub link: Aybars, Dec 14.

## Afternoon second look (17:17 MT)
- Moved from 3:15 pm with Aybars, Dec 13: the 12z IFS ENS reaches Open-Meteo ~4 pm MT and the 12z Utah plumes post ~4–4:15 pm MT (`plumes`
  `publish-times.csv`; one came at ~9 pm). At 3:15 the look saw neither.
- The update's one format, for both looks: Aybars, Dec 23 ("Either format it for readability or move/remove it").
- Practice mode (Aybars, Dec 13): to get reps on the data pulls, the analysis and the format. Aybars is leaning toward keeping the look daily; decide Jan 3.
- The GitHub link at the top: Aybars, Dec 14.
- Which posts: none but the discussions on a light look. The afternoon rows logged through Dec 22 are all NWS, WPC or CPC.
- One `nws` row a day: the first row of the day is the one graded (PR 107).
- The afternoon picture shows the day's newest calls and what moved since the morning.
- The HRRR against NBM line: on Dec 22 they were 3.7" and 0.2" at A-Basin for the next day, and the look had no reason to open the page. What counts as big, and why:
  `snow_hours.py` header, "BIG GAP". No method bump: information only, no logged amount is made differently.

## Evening edition
For `pipeline/SCAN-EVENING.md`, a draft written Dec 23 2026. Nothing in it is in force, so no method bump.
- **Why:** the web app, written up once each evening, is to replace the brief as "my primary touch point", with a short 5 am check on days a GO or WATCH covers
  (Aybars, Dec 22). The morning brief stays until a trial week is done and he switches, about Jan 3. Quiet days are not shorter (Dec 17).
- **12z Utah charts** (`plumes` `publish-times.csv`, `ens` rows, Dec 9 to 22): ten runs logged. Seven posted 4:02 to 4:38 pm MT, three at 9:02 to 9:12 pm. Dec 10, 13, 19 and
  21 have no 12z row at all (never posted, or missed by our job: not checked). So they were there at 5:17 on 7 of 14 evenings. On three of the last five on-time evenings our job
  fetched them at 5:11, and the family reading follows at about 5:22 to 5:24: hence `fam_total.py` after the fetch, not before.
- **When morning reports are out** (`live/reported.csv` report times, eight mornings, Dec 15 to 22, as read about 10 am, so a re-issued report shows a later time than its first). By 5:15:
  Copper 8 of 8, Snowbird 5, Steamboat 4, Winter Park 3, A-Basin 2. By 5:45: Winter Park 5, A-Basin 6. Alta always showed 9 am or later, Snowmass never before 7:05. "5:00" on
  the Jackson and Steamboat stakes is the end of their 24 h, not when the page came up.
- **Run times** (scheduled-task records, Dec 22): morning scan 10:11 to 10:23, afternoon look 17:20 to 17:27. Tasks start about 3 to 4 minutes after the set minute.
- **Trial in a scratch copy** (Dec 23): PR 164 (`23b2e42`) reads every row in `live/forecasts.csv`, so a trial row there would change the morning's picture, band lines, `brief_check.py` and the app. The trial's rows, brief, pictures and record go to
  `live/evening/`, which no script reads; its three `.csv` files hold rows only, no header, so they can be added to the scratch logs the next evening. Setting `live/` and `TODO.md` back to last midnight also hides this morning's call, rows, `live/` files, radar line and verify lines.
  What today changed that the evening needs comes back: reports, expert log, season note, and the decision rows no scan or afternoon look wrote (chat, 5 am, `did`). `--replace`: the morning's record is committed. The scratch copy can't push.
- **5 am rows cover one day** (Dec 23): the scorer never grades a `/5am` row, even one covering a whole window. The app and `brief_check.py` take the newest row that covers a day, so a longer one would stand for the days after.
- **NWS rows in the evening:** `nws_rows.py` needs every 6 h step of the window. For the next morning's report it fell back to Boulder's 4:45 am grid on Dec 22 and refused Alta. Windows from the day
  after on used that day's newer grids. Left out rather than logged (coordinator, Dec 23): a 12 h old grid beside a 5 pm number is no fair pair.
- **Dry run, Dec 22 evening and 5 am:** what it changed. (1) Monday's GO named Winter Park and Snowmass, and the Tuesday switch went to Copper, which a check of only the named resorts would never
  have read: the check now reads three I-70 resorts. (2) Riverton's 3:30 pm product carried a section from Monday 1:20 am: quote each part's own time. (3) HRRR had 2.7" and NBM 0.6" at
  Winter Park after the lifts close, and most of NBM's 24 h was already down. (4) `brief_check.py` looks for amounts and the after-close line in the region sections, so they stay there.
- **5 am late start:** the desktop app runs a missed task when the PC wakes, so the check stops itself after 6:30 am. The hour is our choice.

### How the trial is judged
**How he compares:** each evening's message against the next morning's brief. Nothing to fill in. On Jan 3 he is asked: did the evening one answer what you needed for the next day; did you still need the morning one; did the 5 am lines come in time?

**What decides it (fixed before the week starts):**

| Measure | Read from | Ready to switch |
|---|---|---|
| Runs that came | the last line of each `live/evening/` brief | at least 6 of 7, none written after 18:30 |
| Skipped steps | the same line, and each file against section 6's `brief_check.py` bullet, read on Jan 3 | no evening without a Tomorrow section; at most 2 misses in the week that the file didn't name itself |
| Cost | the scheduled task's run times and his usage page | shown beside the morning run's; no pass mark, he judges |
| 5 am check | commits, on days with a GO or WATCH | on his phone by 5:25. No such day in the week: the check stays "on trial" after the switch |
| His verdict | his answer on Jan 3 | yes. Without it nothing switches |

Accuracy is not a measure: seven evenings can't show it.

### Trial start
1. The grading rule is merged (PR 164: `issue_record.py --replace`, the `/evening-trial` and `/5am` labels), and `SCAN-EVENING.md`'s first line says "ON TRIAL, Dec 27 to Jan 2".
2. Aybars, scheduled tasks on claude.ai. Both new ones copy "Storm Chaser afternoon look": same project, model, computer, permission mode, push on. Change only:
   - **Storm Chaser evening trial:** daily 17:47 Mountain. Prompt: "Attach tefla1337/Storm-chaser with push access and clone it. Read CLAUDE.md. Follow pipeline/SCAN-EVENING.md section 6 (trial) and section 1 exactly. Finish with the message it asks for."
   - **Storm Chaser 5 am check:** daily 5:07 Mountain. Prompt: "Attach tefla1337/Storm-chaser with push access and clone it. Follow pipeline/SCAN-EVENING.md section 3 exactly, its gate first; until the switch also section 6's 5 am paragraph. If the gate says stop, finish with the one line it gives."
3. **"Storm Chaser daily brief" task prompt: take out "a quiet day is short".** It contradicts `SCAN.md` (§3, "Length") and his Dec 17 decision. Worth doing today, trial or not.
4. His computer must be on with the Claude app open at both times: the resort and OpenSnow pages need its browser.
5. No code change, and no edit to `SCAN.md`, `CLAUDE.md` or `PROJECT_INSTRUCTIONS.md`.

**Trial end, whatever he decides:** pause "evening trial" after its Sat Jan 2 run. No switch within a few days: pause "5 am check" too, or ask him to keep it.

### The switch, in one PR, after his yes
The first evening is the date in `EVENING_START`. **That day has no morning brief, only the morning log.** So the evening before, after the 17:17 look: merge the PR, then Aybars changes both prompts (step 8). Not both done by 9 pm: move `EVENING_START` a day later, or revert.
1. **`pipeline/score_forecasts.py`:** `EVENING_START` = that date. It turns on the grading, the missed-evening alert (fails the freshness check when the evening heading is missing at 9 pm MT) and the app's "No update yet tonight".
2. **`pipeline/SCAN.md`:** Run order "Morning" becomes one line, "do `SCAN-EVENING.md` section 4", so even an old prompt writes no brief on the switch day; "Afternoon" points to section 1; "Afternoon second look" goes, and Write step 1's format gains the Tomorrow section; bump **Method version** (what a forecast reads changes) with its line in `SCAN-NOTES.md`; add `evening`, `evening-late` and `5am` to the `writer` list. `SCAN-EVENING.md` loses its draft line and section 6.
3. **`pipeline/brief_check.py`, an evening edition (to build).** By code: Tomorrow with all its parts, Days lines that start tomorrow; days ahead start tomorrow, so a GO already skied asks for nothing (`IMPROVE.md`); the Tomorrow section's call against `live/decisions.csv`; a window starting tomorrow needs its Data gaps line, not an `nws` row; the overview heading; `writer` labels; the issue record, or no rows on a words-only evening. It drops "yesterday's afternoon update" and the "Afternoon look:" label.
4. **`pipeline/app_data.py`, `app/app.js`:** show the Tomorrow and 5 am check sections, which `brief()` drops today.
5. **`pipeline/brief_visual.py`:** "morning brief" and the am/pm trend note become the evening's.
6. **`pipeline/README.md`, the cloud catch-up's prompt:** it says "the evening steps in `pipeline/SCAN.md`"; point it to `SCAN-EVENING.md` section 1 before that task is created.
7. **Words elsewhere:** `CLAUDE.md` (tiered read, scheduled tasks), `PROJECT_INSTRUCTIONS.md` (the newest brief is last evening's, with a 5 am check on ski days; the next *run* copies rows), `ROADMAP.md` §4 and its daily-scan lines, `playbook/decide.md`, `playbook/method.md` "Answer format", `pipeline/README.md`, `pipeline/REVIEW.md`, `live/briefs/README.md`, root `README.md`. One `DECISIONS.md` line.
8. **Aybars, that same evening, by 9 pm:** "Storm Chaser daily brief": rename to "morning log", 10:07 stays, prompt "Follow pipeline/SCAN-EVENING.md section 4 exactly", push as settled (`TODO.md`). "Storm Chaser afternoon look": prompt "Follow pipeline/SCAN-EVENING.md section 1 exactly", 17:17 stays, push on.
9. **A morning brief ran on the switch day anyway:** its rows are listed, not counted. That evening writes the brief file anew and runs `issue_record.py --replace` (section 1, step 13). The first morning log can't report a missed evening: section 4 skips days before `EVENING_START`.
10. **Wording left from PR 164:** the scorer header's `nws` paragraph (the evening logs no row for tomorrow's report), and the gate's WORDS ONLY line naming `/evening-late`.
11. **Going back:** put the two old prompts back and revert the PR. The logs need no repair.

## Expert log
- So experts can be scored (Aybars, Dec 17 2026).
- Why `url` comes from IEM: its time follows the local issue line and can differ from the path's.

## Method version
- Aybars, Dec 17 2026. Labels are there so a change of method or model splits the scores instead of mixing into them. The scorer prints counted rows by both.
- Why bump when unsure: a needless bump splits a group, a missed one mixes two. The exact files behind any brief are in its footer's `main` commit.
- **Log** (one line per version, newest last):
  - `m1`, from 2026-12-17: the method on `main` at `55ec73c` (the PR that added this section changed no
    playbook file and no amount). Blank labels print as "before versioning" on rows issued before it, "unlabelled" after.
  - `m2`, from 2026-12-22 (PR 104's merge commit; correct the date if it merges later): the scan reads OpenSnow's Daily
    Forecast table (§1), and an `opensnow-model` row is built from it (Write step 4). No rule card changed.
  - `m3`, from 2026-12-22 (the merge commit of the PR that added `pipeline/nws_rows.py`; correct the date if it merges
    later): an NWS total (§2) and an `nws` row (Write step 4) come from the grid's 6 h steps, not the text periods. No rule
    card changed.
  - `m4`, from 2026-12-22 (the merge commit of the PR that added `fcst_point` to `pipeline/flow.json`; correct the date
    if it merges later): the NBM and NWS numbers read (§1) for Copper, A-Basin and Winter Park are at the resort, not at
    the plume site 6 to 8 km off. No rule card changed. (The later `gauge_check` read is no bump: only the scorer uses it.)
  - `m5`, from 2026-12-22 (the merge commit of the PR that added `pipeline/brief_check.py`; correct the date if it merges
    later): single-morning rows for day trips (Write step 4) and a new card, "NBM calling 6" to under 12" the day before"
    (`model-trust.md`). No existing card's Rule, When, Do or Status changed.
  - `m6`, from 2026-12-22 (the merge commit of the PR that added `pipeline/fam_total.py`; correct the date if it merges
    later): the Utah Snow Ensemble's family amounts between two mornings (§1) come from the saved pixel readings, not from
    the picture by eye. No rule card changed.
  - `m7`, from 2026-12-23 (the merge commit of the PR that added the split check to `pipeline/fam_total.py`; correct the date if it
    merges later): a new card, "ECMWF and GEFS far apart, 3 to 8 days out" (`model-trust.md`). No existing card changed.
  - `m8`, from 2026-12-23 (the merge commit of the PR that added `pipeline/snow_hours.py`; correct the date if it merges
    later): the short-range look (§1) can read HRRR and NBM snow by the hour from `flow` `latest/hours.md`. No rule card changed.
  - `m9`, from 2026-12-23 (the merge commit of the PR that added `band_score.py --range`; correct the date if it merges
    later): a 6"+ total first due 4 to 9 mornings out starts its range from past storms' widths by distance and size
    (a new card, "Ranges widen with distance", `model-trust.md`). No existing card changed.
  - `m10`, from 2026-12-23 (the merge commit of the PR that settled ten open points in this file's steps; correct the date if it merges later): the newest NWS
    discussion is read, updates included, and Seth on one trigger (§1); lookalikes may be named to 10 days out (§2); a row's `end` is the day before its
    last report, and `start` is today when only tomorrow's is left (Write step 4), which moves the logged water, not the snow. No rule card changed.
- Not `research/PLAN.md` §7's replay `method` (`pb-<main SHA>+<model ID>`): that labels replay rows by playbook
  copy; here `m…` maps to its `main` SHA in this log, and `writer`'s model is the same model ID shortened.
