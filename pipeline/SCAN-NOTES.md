# The app's updates: notes and history

Why the steps in `SCAN.md` are what they are: who decided and when, how a problem was found, past examples, superseded
behaviour, and the method-version log. **Not part of a run's read.** Open it when a step is questioned. The steps
themselves live only in `SCAN.md`, under the same headings. Split out Dec 22 2026 (`DECISIONS.md`); until then these passages sat inside the steps.

- The procedure was agreed with Aybars Dec 11 2026. Two written updates of the app instead of a brief: Aybars, Dec 23 (`DECISIONS.md`).

## The grading start
What is left of the switch to two updates: grading by the number standing at 7:00 pm MT. The separate brief stopped after Dec 24 2026 (`DECISIONS.md`); this is asked on its own, Sun Jan 3 (`TODO.md`). No task's clock time changes. Until his yes every row keeps its ending, `/scan`, `/afternoon` or `/5am`, and is graded as before.
- [ ] **Rows, with `STANDING_START = dt.date(2027, 1, 4)` in the same PR** (rule: `score_forecasts.py` header, "Standing forecast"), never one without the other: `/am@`, `/pm@` and `/5am@` rows with it unset are scored nowhere, and untimed rows after it can leave an older number graded. **If his yes comes late: merge after an afternoon update and before the next morning one, with `STANDING_START` that next day.** **Merge it after the Jan 3 afternoon update and before 9 am on Jan 4.** Not Jan 3: that morning's rows end `/scan` with no time, count as logged at 23:59, miss that day's 7 pm cutoff, and an older number would be graded in their place. Through Jan 3 the endings stay `/scan`, `/afternoon` and `/5am`, graded as now (an `/am` or `/pm` row dated before the start isn't scored). In `SCAN.md` "Method version", Write step 4, 5:15 pm item 4, the "Morning missed" row of "Late, missed, twice or refused" (rows `/pm@HH:MM`), and `SCAN-EARLY.md` step 7:
  - `writer` ends `/am@HH:MM` (overnight), `/mid@HH:MM` (morning), `/pm@HH:MM`, `/5am@HH:MM`, or in a chat `/chat@HH:MM` (`PROJECT_INSTRUCTIONS.md` too): MT from `date`, one time per update for all its rows, taken once, before `save_update.py` runs.
  - The overnight update logs a row for every number the page shows, changed or not. The morning and the afternoon log only what changed, report mornings included.
  - A new row replaces an older one only if it starts on the same report morning, not every row it overlaps. A storm that moves or is dropped gets a 0" row for each report morning it leaves (or the amount you still expect there), or the old number is graded. One that grows after its first 7 pm gets its own row for the added mornings. This takes the place of the two "moved" points under the afternoon update's item 4, which fit only the grading through Jan 3.
  - `SCAN.md` Write step 4, "A window can grow, never shrink", and the line under "Owed a number" that repeats it: a storm that moved or shrank may leave a morning still ahead if that morning gets its own row, 0" or what you still expect there; never the whole old window logged again beside the new one. One with neither is still wrong. `brief_check.py` changes to this by itself for rows issued from `STANDING_START` on.
  - A chat that logs a snow number also runs `save_update.py` and commits its file (`PROJECT_INSTRUCTIONS.md` too), or the number is flagged when graded.
- [ ] Going back: revert that PR. The logs need no repair.
- **Bringing the brief back** (not planned): revert the PR that stopped it. Its assembly code is in this file's history before Dec 25 2026.
- `issue_record.py` still writes `live/briefs/<date>.inputs.json`, which the scorer, `nws_rows.py` and `archive_storms.py` read: leave the path.

## Step audit
Dec 23 2026, for the two updates. **Cut** = done in this file's PR. The rest waits for what is named.

| Step in `SCAN.md` | Verdict | Why |
|---|---|---|
| Dispatch, stale branches | Keep; to code later | Hourly jobs dispatch too (cron-job.org), but a run needs the newest page at its own minute |
| Always: playbook, decisions, NWS, WPC, CPC, experts | Keep | Every call rests on them |
| Always: last two briefs | **Cut** | "What changed" compares with `states.md` and `overview.md`: about 40 KB less to read. What was asked before: one `grep` |
| `fam_total.py` and its change lines | Keep; to code | Could run in the flow job and print one page for all seven sites |
| Resort reports, since close, stakes, spot-check | Keep | They are what our numbers are scored on. Copper's feed could be read by code; the others build in a browser |
| Colorado by resort | Keep | `opensnow-model` rows |
| Seth, WeatherBell, storm falling, lake effect | Keep, on their triggers | Read on few days |
| Avalanche and road lines | Keep | His rule, every GO |
| Short-range trial | Keep to Jan 3 | Its review decides; then cut to what survives (`TODO.md`) |
| RRFS rows in the scorecard | **Cut** | It said only that nobody does anything |
| Timing rows, after the lifts close | Keep; to code | The arithmetic is mechanical once the hours page covers the window |
| Rarity | **Moved** to `RARITY.md` §6 | Needed only at WATCH or higher. The table lookup could be code |
| Lookalikes, NWS totals, blind forecast | Keep | Judgment, or already one command |
| Brief format, big picture, On the radar | **Cut** as writing | State detail and overview hold them |
| What fell table by hand | **Cut** | From `reported.csv` by code. So is the grading: `app_data.py` `graded()`, in the app |
| Each day's weather by hand (Days) | **Cut** | The app's Ski days tab has it by code. Best day, day to avoid and why stay, in a sentence or two |
| Picture by code | **Cut** from the steps | The app draws the numbers |
| Band and odds pasted into words | **Cut** | The app shows them from the row |
| Jackson shadow: row / line | **Cut** Dec 26, on his yes | Closed unread: too few cases by April |
| Inputs as issued, forecast, decision, expert rows, verify line | Keep | Scoring |
| "Did you ski" line | Keep; drop once the app's own question has been answered there | The app asks it already |
| Radar line (`live/radar.md`) | **Cut** with the brief, Dec 24 | Only the check of a brief read it; saved updates hold the same |
| Light or full look, practice mode, `## Afternoon update` format | **Cut** | One afternoon update every day |
| Evening gate, quiet morning log, trial in a scratch copy | **Cut** | Superseded Dec 23 |
| `brief_check.py` | Keep | Checks the app's files now that the brief has stopped (PR 210) |
| Final message | **Shortened** | The app is where he reads it |

## Late, missed, twice or refused
Why 3 pm: the NWS offices' afternoon issues start about 2:30, and (until Dec 26 2026; now 2:30) the run has to end before the afternoon one opens at 4:05: saved after 4 pm it would count as the afternoon's. A `call` row stays allowed after 9 pm since the decision log has its own cutoff.
A second `save_update.py` after the commit would keep the same words twice in the app's list of earlier updates.

## Few messages, each a full one
- **Why (measured Dec 27, from the transcripts):** a message rereads everything before it. The morning of Dec 27 sent 91 messages holding 94 calls (23.1 million tokens reread), the afternoon of Dec 26 sent 69 holding 70 (14.5 million), and
  the overnight of Dec 27 sent 38 holding 79 (9.4 million), because it sent its reads side by side. Same file, a different model and setup, so how far the others can follow is not known; the three aims are guesses from those counts, not limits.
- **What else cost messages in the three:** column names looked up before each kind of row; OpenSnow's table format read out of the script (3); expert summaries over 300 characters, refused by the check in all three runs (1 to 3 each);
  a pull over unsaved changes, which ended in a merge conflict (4); two fetches side by side with a wait running, which most likely left git's lock behind (3); output cut with `head`, `tail` or `grep` and asked for again.
- **What a call starts from:** 107,000 tokens in the morning and afternoon, 72,000 overnight, before anything is read. 78,000 of the 107,000 was already cached when the run began, so it is the app's own prompt and tools; this repo's part is `CLAUDE.md`, about 11 KB. Not ours to shorten.
- It replaced "Cost discipline", whose targets (45,000 to 65,000 tokens overnight, 25,000 to 40,000 for the others) no run came near.
- **A practice morning with this text (Dec 27): 16 messages, finished, no MISS.** It opened `SCAN.md` with `cat`, cut before it had read the 28 KB rule, so the way to read the file became its first line (five byte ranges; the kit replaced them the same day); it cut its own reads at 28,000 characters and missed the end of one storm log and all of another; and it skipped `ROADMAP.md` §1–3.
- **The reading kit (`read_kit.py`, Dec 27):** asking for a way of reading didn't work. The scheduled afternoon of Dec 27, the first with that text, sent 70 messages of one call each ($6.79; 69 the day before). It opened `SCAN.md` by `grep` and line ranges, used about 30 messages to read,
  took `decide.md` alone of the playbook with a `grep` in `chase-rules.md`, and read 40 of the 124 lines of "Dated" in `TODO.md`; the Dec 26 one skipped the same cards and cut `DECISIONS.md` at 400 characters a line. So one command now makes the reading, and what is left is opening the files. The three aims are guesses again: a run that opens
  each list in one message needs about 15 to 25 after noon by count. **No `method` bump:** same sources, same order, the scripts' own output; what changes is that the list is read.
- **Sizes and time (real runs, Dec 27, all three updates):** `start` 1 s, 8 files; `runs` 21 to 28 s, 5 files and one for the short range. The Read tool cut test pages at 48 KB of prose and 32 KB of number tables, so a file is sized by what its characters weigh (`weight()`), 52 KB at most; one whole `runs` set and three of the `start` files, the largest among them, read back that way, each came whole.
  `research-data` takes about 50 s to fetch, so its one page comes by a clone without the other files.
- **Order:** every piece that prints a number from HRRR, the RRFS or the CAIC WRF is held back in the `short-range` files: hours, `three_way.py`, the avalanche center's model, `rest_of_storm.py` (it prints the three-model average), the lifts (HRRR's wind) and the RRFS plumes, with the app's word for tomorrow. The trial, read on Jan 3, grades against a provisional call made without them.
  With no candidate there is no provisional call to protect, so they are opened with the rest. After noon `PMDEPD`, `PMDMRD` and Salt Lake's discussion now come after the wait, a newer issue if one is out.
- **The look back (Dec 28):** its first half is settled before any resort report is opened, so what `lookbacks.py` prints is in `start`, and with a storm due so are the setup's two pages as they stood when its last `before` row was written, made again by their own scripts from the
  season archive (runs from 7 hours or more before the row, since `flow` keeps a week and its pages are overwritten). A report of that storm's last morning that is logged already, as after a missed morning, stays out of `start` and comes with `runs`. Our own words can still tell of it.
- Not printing "hold out for" is Claude's reading of Aybars's Dec 26 note on how an open trip is written, not his ruling; he can ask for it back.
- To make room, who asked and when was cut from the steps: hold out for (Dec 25); parking, Colorado on the same mornings, a powder day in flat light ("you're still going to have a good time. You're just going to have to change what runs you ski") and Overall's order, the tie-breaker between two Alta chases (Dec 26);
  warnings, run names and Next 15 days (Dec 24); past winters at Alta and past storms like it (Dec 27). Trips are told in paragraphs because he tracks a storm for days, then wonders if it is good or if he has talked himself into it (Dec 26).
  The evidence behind the past-winters line, "Past day 15" and "Past day 8" is in `research/backtest.md` ("Alta or stay in Colorado", "What very long range signals say about our storms", "The 15-day snow chart past day 8").

## 1. Read (text first, images last; read each thing once)

### Effort ladder
Agreed Dec 11.

### Dispatch first
- GitHub drops most scheduled runs here (Dec 12), so the scan is the reliable trigger. Each job only fetches what's new.
- The flow fetcher stores whatever cycle is newest (00/06/12/18z).

### Always
- **Short reads (`read_parts.py`, Dec 26):** an update took in an estimated 165,000 to 225,000 tokens before it thought; the commands take about 45,000 to 55,000 off. A forecast
  reads less than before (older decisions, a log's middle updates, earlier discussions), so it is `m19`. What each prints and leaves out, and when it sends the run to the whole file: its header. On the six updates of Dec 24 to
  26, nothing written was found to need a part of `DECISIONS.md`, the discussions or the open Jackson logs that is left out.
  A short update's commit subject must not be `Update <date>` with only overnight, morning or afternoon after it: `decisions` finds the last main update by exactly that.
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
- Don't run the fetchers from a cloud shell instead of the Action: Open-Meteo resets connections there.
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
- **Road pages:** the ones the web app links (`pipeline/app_days.py`). COtrip can't be read from a cloud run by itself, but can in the browser on his PC (Dec 24; `road_now.py` header).
- **Avalanche line:** `avalanche.py` prints the danger with its valid period, tomorrow's danger and the top problem when the center's feed gives them (UAC's doesn't).
- **Roads** (Aybars: road status once a chase is confirmed; audit F-18, Dec 13 2026). Read only for a live trip or a Tier 3 GO: usage.

### WeatherBell: how to read it
- Codes checked Dec 11. The stations are the nearest WeatherBell has.
- Superseded: opening the chart's image URL and taking one screenshot there (1226×808). Dec 12: in the built-in browser that started a download, so the page body is replaced instead.

### Short-range guidance trial
- Approved by Aybars on Dec 14 2026 as a build-hold exception (grading the system needs short-range data), running from merge.
- It tests whether short-range guidance changes a trip decision in time to act, and it keeps what that guidance said so it can be checked afterward. The trial grades against the provisional call.
- The afternoon look is the last scheduled look before an early drive.
- RRFS posting times, Dec 14: 00z at ~22 MT, 06z at ~04 MT. `latest_complete_run` is not used because one failing site holds it back.
- Plume fetching has no end date (Aybars, Dec 15; `DECISIONS.md`).
- More sites than plume slots, e.g. Jackson at COMMIT plus two Colorado candidates.
- Grid-point elevation, Dec 14: the Alta-Collins point is 9,287 ft vs the 9,662 ft plot.
- Last valid hour, for example: Monday 12 UTC HRRR at +48 h ends Wednesday 05:00 MST, before a 09:00 opening.

#### Weighing it
Aybars signed off Dec 14.

#### After reading
- Numbers go in the entry because the archive keeps RRFS images only 4 days. The storm archive that reads the `runs:` line: `pipeline/archive_storms.py`.
- A second row the same day: the scorer counts the morning update's row where there is one, else the first, and shows the last revision beside it (`score_forecasts.py` header, "Same-day revisions").

#### When it falls
- Aybars, Dec 21 2026: fine that it is rough "as long as it's still based on some decent reasoning".
- Why 6 h steps can't make a split: they end at 5 and 11 am MST, so neither NWS nor NBM says what fell by 9 am.
- The factor: the shape is the source's, the size is ours. Below 0.5 or above 2 means the source is telling another story.

#### Snow after the lifts close, in words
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

### Write step 1: the state detail
- **Its home, `live/states.md` (Dec 23):** its own file, not more sections in `overview.md`, because the overview is a casual reader's page and an unknown heading there shows as a problem in the app.
- The brief's format, which its fields come from, was reworked with Aybars, Dec 13 2026 (replaces the Dec 11 "at a glance" format).
- Every region always gets a section: all are reachable, and season progress matters even when quiet.
- "What fell", like for like: a call for Alta-Collins through Sat evening is scored on Alta-Collins through Sat evening, not on the resort's Sat + Sun
  mornings. The Dec 13 brief's "17" vs 9–14"" mixed the two.

#### Data gaps
Audit F-06.

#### Jackson headline shadow
**Step removed Dec 26 2026 (Aybars).** Aybars, Dec 21 2026. What it computed and how it was scored: `pipeline/score_forecasts.py` header, "Jackson Hole headline shadow". He picked a labelled line he can read; Notes sit folded under the app's system notes, so it stands in Wyoming's Why (Dec 24).

#### Band and odds by code
Aybars, Dec 21 2026. `band_score.py` prints the report mornings each line covers and marks a "single morning".

#### Picture by code
Aybars, Dec 21 2026. It draws the same rows as the band and odds: a multi-morning call is one total, never split by day.

#### Inputs as issued
Audit F-08/F-14; every brief from Dec 14 2026. The scorer uses the `.inputs.json` file's NBM snapshot and SNOTEL stations for every row issued that day, so the
baseline is the NBM you actually saw and the station set can't drift.

#### Why: plain words, few numbers
Dec 23, after the first run by these steps: 354 to 479 words and 64 to 75 numbers a state. Aybars, Dec 23, on numbers in paragraphs: "word salad", "format it for readability or move/remove it"; Dec 17: a quiet day is still not a short brief. So the figures moved and the reasoning stayed. "About three" is Claude's choice, not a tested limit.
- **Why Sources holds the figures:** the page shows it behind its own tap, `save_update.py` keeps it with every update, and the next update compares with it. A storm with an open `live/` log already had them in a table. No script reads a number from Why or Sources: `brief_check.py` takes our amounts from the rows, `rules_check.py` the "Moved the call:" line.
- No method bump: how it is written, not how an amount is made.

#### Nothing personal
A companion's name: Dec 23. Lodging and booking notes, kept out Dec 23 and 24, are welcome again: Aybars, Dec 24 (`DECISIONS.md`); so questions about them sit in the words, where a `grep` finds them. Confirmation numbers and payment details stay out as plain care, not a ruling of his.

#### Rules for the writing
- The rules as a set: Aybars, Dec 13. "NBM", never "the Blend": Dec 21. Likely band and odds: Dec 20 2026. Quiet days: Dec 17.
  A question asked twice is not asked again: Dec 21. Own call before any question: Dec 13. How rare, in conversation: Dec 17.

#### Days
Aybars, Dec 17 and 21.

#### The web app's overview
Rewritten Dec 23 2026 on his notes about the app; no method bump (it logs no amount).
- **What he said:** he didn't want a headline about our calls, but "just a quick sentence or two on how things are looking across the west broadly". The afternoon paragraph was "word salad". The long range should open with "your overall thoughts" and "identify the real synoptic trends", and each state should get "a simple takeaway section like that".
- **His to change, all Claude's choice:** the word limits, the standings and their tests. 6", 3" and 1" are there to stop loose use; they were not fitted to anything.
- **Long range's sources reach different distances:** `trend.md` stops at day 10; CPC's text and `compare.json` cover the second week.
- **Overall as cards, and a title for Home (Dec 28 2026):** he asked for "more detail for how it plays out", one card at a time, "graphs, tables, whatever might be the case" set in the text, and a card on what the models do where the low pinches off; then a Home headline "more descriptive/short". His words, our reading: the lengths, the tables of maps and charts, and that the full telling of the fork moved from the trip to the card.
  Tried on that afternoon's forecast and drawn in the new app: every chart named came up under its paragraph. `story_charts.py` exists because the first draft, written off `setup.md`, had the American run open the trough up on Saturday evening while the card's own chart had it closing a low near the Grand Canyon (a shallow one, past one page's line and not the other's). Its times and ranges were the page's own on all 29 stretches tried. No method bump: it logs no amount.
- **The headings are read by code** (`pipeline/app_data.py`): it skips a heading it doesn't know and lists it as a problem on the page, so change it there first. On Dec 23 the AI section's heading said "afternoon" as well as its run, and the page left it out.
- **Next 15 days,** what he asked for (Dec 24): "What's your read? What are the trends? Things that impact your confidence? What you might dismiss?"
- **For later, `brief_check.py`:** the seven headings with their dates, words per section, GO/WATCH/SKIP outside the 5 am sentence, "today" or "tomorrow", a standing from the list (its last line takes what is left, so one always fits), the same sentence in two sections. The afternoon update: one bold sentence, one bullet per region.

### The second opinion
Aybars, Dec 25 2026: he gets stuck at "Is this actually good? Have I just convinced myself that it is good because I've invested so much time into tracking it?", and wants "a layer of interpretation and expertise that I can bounce off of". Dec 28: "I always need this to be a discussion", and yes to it on each longer trip.
- **Why a fresh agent:** the updates follow a storm for a week too. One that reads its own paragraphs first agrees with them.
- **Tried on five past trips,** each as of two or three days before leaving, by a writer who knew how they came out: Alta January 2024 and Jackson February 1 2025, "Big, not good"; Jackson mid-February 2025 and Alta April 2026, "Yes, it's good"; Highlands February 2026, no useful answer. A second model, partly blind, gave the same on four of five. That shows it is useful, not that it is right: the trip rows in `live/lookbacks.csv` are the test.
- **First written on a storm ahead** Dec 28 2026, New Year's at Alta, as a test copy he was shown: "Good, not a trip", 25%. It isn't logged: he had no live version to go by. It called Steamboat's snow about the same as Alta's off one storm's two numbers, which past winters don't bear out; question 5 now says how to compare.
- **Left out on its first day live:** the Dec 28 2026 afternoon update turned New Year's from WATCH to SKIP in the same run, and the rule then asked for none on a SKIP. Written by hand that afternoon it said "Yes, but not those days" (leave Friday), and in its text "If it has to be locked in now, stay home". Two changes came of it: our SKIP no longer ends it, only his word does, and better days that can't be known by his deadline no longer make a yes.
- **The test it names (Dec 29 2026):** the 9:52 am opinion would turn "if the midday European backs" Salt Lake's 15 inches; the 1:26 pm update read that run, up 14% on 13.9, and left the opinion standing, since nothing had moved by a third. It was redone only because he asked. The next one's test sat on Utah's 12z charts, which never came that day.
  Hence a number, a source and an hour. A miss gets one sentence and no agent: an opinion costs about 127,000 tokens. Replayed over the eight scheduled updates from the first opinion to Dec 29, 4:40 pm, it asks for one more look, at 1:26 pm.
- **No new method version:** it moves no amount, like the open trip's paragraphs and `chase-rules.md`.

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

#### Owed a number
- Aybars, Dec 24 2026 (decision card, "Yes, 3' or more"). On Dec 23 Alta had no number for the Dec 26 to 28 reports while NBM, the European and the American each had 6" or more there; had it surprised, no score would have shown it.
- Replayed on the six updates of Dec 21 to 23: 2, 4 and 3 more rows a day, and Steamboat's window a morning wider on two days; up to 3 more where a chart's hidden lines leave it open. The table: the PR that added `owed.py`.
- **0.5" a morning, not 1" (review, Dec 24):** at 1", 13 of 156 NBM and NWS wet spells of 3"+ (Dec 18 to 23) had no owed storm in that source; at 0.5", 6, and those are printed when nothing else is owed there. Any snow at all
  would catch every one, but with rows at three more resorts than 1" on Dec 22 and four on Dec 23, and storms of six and seven mornings. At 1" the same replay gave 2, 2 and 1 rows.
- **Why widen, not add:** the scorer groups rows that share a morning into one storm, and grades only a row that covers all of it. On the Dec 24 log, a Steamboat row for Dec 23 and 24, issued with the storm already under
  way, would have cost that storm its final call; one for the added morning alone does not.
- **Why a window never shrinks:** three rows for one storm, 6" on two mornings, 7" on three, then 14" on two again: the scorer's final call was the stale 7" (review, Dec 24). From the standing forecast's start a dropped first morning does the same, unless it gets its own row ("The Jan 3 switch").
  Holds for every row of ours, not just owed ones; `brief_check.py` checks it. The real log has it on Dec 14 and 15.
- **What it does to the scores:** low numbers that verify low enter "every row" and the storms line and lift their hit rate, as dry days do. The 3"+ and 6"+ slices take them only when 3" or 6" was forecast or fell, so a brush-by that surprises now counts there as a miss.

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
A link in the message: Aybars, Dec 14 (then the brief's; the app's since the brief stopped).

## The overnight update
- Aybars, Dec 26 2026, by decision card ("Yes, three updates a day", tried through Jan 3): about 4:35 am on the 00z ensembles, nothing to his phone, and a shorter one about 9:35 for posts and reports.
- **Labels:** the overnight one took the day's first label (`(date)`, `/scan`) because the code gives that one the full check and `issue_record.py`; the morning one got new ones. If the overnight one is dropped, the morning
  goes back to `(date)` and `/scan`.
- **Cutoff 5:15 am:** Utah's overnight charts were on time on 8 of 9 nights (Dec 18 to 26), the latest of those posted at 5:01 am.
- **No `call` row for today:** Colorado's graded call is the last one before 5:00 am, so a 4:45 row would take the place of the evening's, on which he decided.
- **What is graded until the 7 pm rule starts:** the number after the posts and reports, as before: a `/morning` row counts in place of the overnight one for the same window (`score_forecasts.py` header, "Same-day revisions"). A window the morning changes
  makes a second counted row beside the overnight one, as an afternoon's already did.
- **The task's prompt,** kept here word for word; change it with the task: "Storm Chaser overnight update for Aybars. 1. Attach the GitHub repo tefla1337/Storm-chaser with push access (add_repo) and clone it. Read CLAUDE.md.
  2. Open pipeline/SCAN.md, read it from the top, and do its section "The overnight update", whole. Today's date is the current date in America/Denver. 3. Commit and push to main. Send no notification and no message to
  anyone, unless that section asks for one: end with one line saying what changed."
- **It runs in the cloud:** nothing it reads needs his PC. OpenSnow, WeatherBell, the stakes and the reports do, or aren't up yet.

## The morning update
### Before the posts
- **Why (Aybars, Dec 30 2026):** they'd like, in the long run, to go by our own reasons and learn from the forecasters apart, "in the same way that we kind of blind ourselves when we're doing testing". Until then the morning update read a newer NBM and the posts in one go, so nothing could say what a post had added
  (`research/backtest.md`, "Where the forecasters moved our numbers": in all 12 number changes that named one, the models had moved the same way or already held the new number).
- **Why the newer runs now come first:** a run read after the posts would be credited to them, or they to it. The cost is one message (`lock`) and one at the end (`close`), and the posts a few minutes later.
- **Tried on Dec 30's morning** (its files as they stood before that update, its real rows after): the lock wrote 13 numbers; the close named the two the update had moved, Steamboat 9 to 10" and Snowmass 6 to 7". NBM's newer run had moved both as well, so in the new order the lock would have taken part of that first. The browser half can't be rehearsed in the cloud.
  Then a fresh Sonnet 5.6 agent did that whole morning update on a stand-in copy, by the task's words, with short texts in place of the browser's pages: it read the runs, moved two weekend numbers on them, locked 13, opened all six posts after that, and closed with 13 held. It named no doubt about these steps; they took two messages.
- **The teaser on the resort pages (Dec 31):** the first live morning loaded three `snow-summary` pages, each with a forecaster's first lines on it, three seconds after its lock; nothing said it had to be after. The pages' numbers are OpenSnow's model, which may be read before the lock, so the order stays and the teaser is cut in the reading call. Tried on that morning's captured text of three pages and on the five pages as served later that morning: no forecaster's name left, the "Daily Forecast" heading kept. No method bump: no number is made differently.
- **Not on a morning that does the overnight's work:** that one follows the Overnight list, which opens the posts with everything else. Rare, so its order stays.
- **Off switch:** revert the change to `SCAN.md`, `brief_check.py` and `test_preflight.py` of the PR that added `pipeline/before_posts.py`, and bump the method; `preflight.py`'s check and the rows stay.

## The short updates
- Aybars, Dec 26 2026: an update "every time a major new thing comes out, which matches how I typically operate", tried through Jan 3 with the usage watched (`DECISIONS.md`). The steps are all in `pipeline/SCAN-SHORT.md`, so that a run reads that and not `SCAN.md`:
  the morning update of Dec 26 made 130 calls and cost $11 at list price, an old light afternoon look 31 calls and $2.15 (measured Dec 26). Target here: about 25 calls and $2.
- **Labels:** a short update dates no section of the words. It leaves the last main update's headings, so nothing can take it for that update, and adds one, `## Latest look`, which the page shows until a main update is written. Its rows end `/short@HH:MM`, and its
  file in `live/updates/` says `"short"` and, when nothing moved, `"quiet"`: the page's list, "What changed" and "newer runs" then go on from the update before it. Grading: `score_forecasts.py` header, "Short updates".
- **One missed is no alert.** The main update after it reads the same runs. The afternoon one missed is made up by the 4:35 one (`SCAN-SHORT.md` step 1); no email before 4 pm.
- **Clock:** the task opens a little before its run is due and waits (`wait_runs.py` header has when each run landed). All four open at a quarter past, with one prompt; the run finds its job from the clock (`short_read.py --due`).
- **From Mar 14 2027** (daylight time) every run lands an hour later: the three of the day open at 1:15, 5:15 and 7:15 pm, with the hours and cutoffs in `SCAN-SHORT.md` moved by one. The 00z European run then lands about 12:35 am, after midnight, where that file's day no longer fits: drop the 11:30 one.
- **The tasks.** Two, with one prompt: `CRON_TZ=America/Denver 15 12,16,18 * * *` with the phone on, and `CRON_TZ=America/Denver 15 23 * * *` with notifications off. Afternoon update: `CRON_TZ=America/Denver 5 13 * * *`. Each run opens as a thread of the project "Storm Chaser Beta", and its message is posted there.
- **Switching on, in this order:** (1) merge; (2) from Dec 28, move the afternoon task to 1:05 pm; (3) only then create or widen the task that opens at 4:15 pm. The other way round, the 4:15 one finds no afternoon update and does a second one beside the one that opens at 4:05. On Dec 27 the afternoon update still opens at 4:05 pm, so only 12:15, 6:15 and 11:15 pm run (`15 12,18` for that day); `short_read.py --due` refuses the 4:15 one before `PM_EARLY_FROM` (`score_forecasts.py`, Dec 28), the day the 4 pm missed-update alert starts too.
- **What a number is set against:** the update that last logged it (`short_read.py` header), not the newest one: an update that leaves a number alone would otherwise start the count again, and moves just under the bar would pile up unseen.
- **The prompt,** kept here word for word; change it with the task: "Storm Chaser short update for Aybars. 1. Attach the GitHub repo tefla1337/Storm-chaser with push access (add_repo) and clone it. 2. Open pipeline/SCAN-SHORT.md and do it, whole; it tells you from the clock which
  update this is. Read no other file of the repo unless it sends you there. Today's date is the current date in America/Denver. 3. Commit and push to main. End with the message its step 6 asks for and nothing else. If it says to be quiet, send no notification and no message to anyone: end with the one line it gives."

## The afternoon update
- **At 1:25 pm, not 4:35 (Aybars, Dec 26 2026, with the short updates):** the European ensemble is now read from ECMWF's own files about three hours sooner (`pipeline/early_ens.py`). What it gives up is made up at 4:35 and 6:20: Utah's 12z charts, the afternoon discussions of Riverton, Grand Junction and Boulder, Colorado's
  avalanche rating for tomorrow, tomorrow's drive and the stake baseline after the 4 pm clearing. The next points are from before that. **The task's prompt:** "Storm Chaser afternoon update for Aybars. 1. Attach the GitHub repo tefla1337/Storm-chaser with push access (add_repo) and clone it. Read CLAUDE.md.
  2. Open pipeline/SCAN.md, read it from the top, and do its section "The afternoon update", whole. Today's date is the current date in America/Denver. 3. Commit and push to main. End with the message its Write step 8 asks for."
- **Starts when the runs are in (Aybars, Dec 26 2026):** it was 5:17 pm by the clock, the morning one 10:07 am. Measured Dec 18 to 26 (MST): the European ensemble is parsed about 4:10 to 4:22, Utah's
  chart readings about 4:32 when the charts post on time (3 of 8 afternoons, Dec 18 to 25; some never). Of 28 changes to Alta and Jackson numbers since mid-December, "Moved the call" named NBM in 18, an ensemble in 17, NWS in 14, a forecaster in 8.
  The prompt can't be edited, so the task opens at 4:05 pm and step 1 waits (`wait_runs.py`). What it gives up: Boulder's late discussion (4:34 to 5:24 pm) is often not out yet. The morning's 9:35 is
  when the forecasters' posts are up (6:20 to 9:30); the 12z `three_way.py` chart (about 10:15) then waits for the afternoon.
- Moved from 3:15 pm with Aybars, Dec 13: the 12z IFS ENS reaches Open-Meteo ~4 pm MT and the 12z Utah plumes post ~4–4:15 pm MT (`plumes`
  `publish-times.csv`; one came at ~9 pm). At 3:15 the look saw neither.
- Until Dec 23 it was a "second look" with a light and a full form, in practice mode to Jan 3. No paragraph of numbers: Aybars, Dec 23 ("Either format it for readability or move/remove it").
- **12z Utah charts** (`plumes` `publish-times.csv`, `ens` rows, Dec 9 to 22): there at 5:17 on 7 of 14 evenings; three came at 9:02 to 9:12 pm; four days have no 12z row at all. The family reading follows our fetch by about 11 minutes: hence `fam_total.py` after it.
- **When it lands:** the run starts 17:20 to 17:27, and its commits so far came between 17:20 and 17:32. A grading cut at exactly 5:30 pm would miss some of them.
- **The heading label is `, afternoon`** because `app_data.py` already reads it. Not `, evening`: `score_forecasts.py` and `check_freshness.py` take that as the evening edition's done marker.
- **No method bump:** the same sources feed the logged amounts, and hours by HRRR and NBM were already in (`m8`).
- **What the dry run changed (Dec 22's 5:15 pm and Dec 23's 10 am, from the stored branches and the real briefs):** a trip window that spans two states needed one home; "GO or WATCH" in Next ski day set off the check; all three states had to be rewritten at 5:15 on Dec 22, so "only what moved" saves little on a day like that.
- **Every section dated by both updates (Dec 23):** the page shows only sections of the newest day (`app_data.py`), so one left with its old date would vanish the next time the others moved on. The early check changes no date for the same reason: its words sit on the evening's page.
- **The HRRR against NBM line:** on Dec 22 they were 3.7" and 0.2" at A-Basin for the next day, and the look had no reason to open the page. What counts as big, and why: `snow_hours.py` header, "BIG GAP". No method bump: information only.
- Which posts: the afternoon rows logged through Dec 22 are all NWS, WPC or CPC.
- One `nws` row a day: the first row of the day is the one graded (PR 107).
- **A storm that moved (Dec 23), tried on invented rows.** Display: an afternoon row drops the morning's window only where the two share a report morning (PR 183), so a window left with none in common stays until its own dates are logged again. Logging an overlapped old window again brings it back in place of the new one.
  Grading through Jan 3: nothing withdraws a row. The first row for each set of dates counts, so the morning's number and the new window's both do. The old window logged again at 0" is a same-day revision, in no count but its storm's final call, which it corrects. A row for only part of the old window would be a new counted row: hence none. A storm that moved with a morning in common has no final call unless one row covers all its mornings. No method bump: when a row is due, not how an amount is made.

## Early check
- **Time (Aybars, Dec 23 2026):** "honestly … like 4am or something", because the roads are bad when it snows: "Out the door by like 515am if it's a proper snow day. Earlier if I'm chasing Aspen especially." It replaces 5:07 and 5:45. One run serves Aspen too.
- **What that costs: no resort has reported.** Of about 90 resort mornings in `live/reported.csv` (Dec 15 to 23), the earliest page time is 4:38 (Steamboat, Dec 19); Copper is 5:00 or 5:02 every day, Snowbird from 5:06, Winter Park and A-Basin from 5:05 and 5:10 but often after 6, Snowmass never before 7:05. "5:00" on the Jackson and Steamboat stakes is the end of their 24 h, not when the page came up. So the check rests on gauges, and names the report to look at before he leaves.
- **What is up at 3:40 to 3:55, as read Dec 19 to 23:**
  - SNOTEL: hourly, about 1 to 2 hours behind (at 5:22 am on Dec 22 most stood at 5:00, some at 4:00). It carries depth and water; no ratio for a gauge is tested here, so it is never turned into new snow.
  - Aspen's sensor pages: refreshed at five past every hour (3:05 am on Dec 22). On that storm Timberline had 4.8" since 4 pm by 3 am; Snowmass then reported 7" for its 24 h.
  - HRRR and NBM: the 2 am MT runs were up by 3:26 and 2:46 at the latest (77 to 86 and 41 to 46 min after their start through the 4 pm close, the widest of two counts, Dec 13 to 23). Before Dec 23 `snow_hours.py` read none between 11 pm and 3 am, so the page would have been the 11 pm one.
  - A `flow` dispatch: 0.6 to 4.7 min from asking to published, 2 to 5 am MT, Dec 19 to 23. If it fails, the timer's own check at 3:17 is no stand-in for HRRR's 2 am run, which is usually posted just after it; the page then has an older one, and says so.
  - RRFS: its 06z run posts about 4 am, so the newest is the evening's.
  - Avalanche: Colorado's forecast (4:30 pm) covers the morning; Utah's and Bridger-Teton's are the day before's until about 7.
  - NWS: grids and discussions of about 11:30 pm to 3 am; alerts live, with road words for the I-70 mountains and Berthoud Pass.
- **Roads:** COtrip's page builds itself on screen and its data service answers "Not Authorized" without a key (Dec 23). A free key would add road conditions, closures and incidents by highway, so the message could say "I-70 open at 3:45"; until then the check opens the page itself, in the browser on his PC, as he would (Aybars, Dec 24, `DECISIONS.md`: "check it yourself" defeats the section). On Dec 22 he drove a variable to snow-covered road from downtown Denver on, and our first version had Denver dry (`app_drive.py` header), hence the cameras. Tried at noon Dec 24 and at 3:46 and 3:18 am Dec 25 and 26, light snow the second night: it works in the dark at eight spots (`road_now.py` header), two to four minutes; not yet in a real storm or inside a full check's clock; the caps in step 4 are our choice. `road-now.json` goes to `main` because the app is built from there. Wyoming's and the Cottonwoods' pages can be read as text.
- **Rows cover one day:** the app and `brief_check.py` take the newest row (by `issued` and `time`) that covers a day, so a longer one would stand for the days after.
- **Three I-70 resorts:** the Dec 21 GO named Winter Park and Snowmass, and the switch went to Copper, which a check of only the named resorts would never have read.
- **Late start:** past 5:30 he has left. The hour is our choice. A leave time under 10 minutes off is printed as `now`.
- **Which calls (Aybars, Dec 23):** GO days only, "since that is usually decided the night before and just confirmed in the morning (or decided for what resort since often times the CO resorts closest to Denver are dependent on just small differences)". So the evening settles a Colorado WATCH, and a GO is checked every day it covers, saying so when its best day is another.
- **"Just as good" (our choice, Dec 23, not tested):** 1" because a gauge's depth is read to the inch and jitters; to noon because he often leaves then on a weekday. It never moves the pick, only names the report to look at.
- **Alerts on the Aspen drive:** Glenwood Canyon and CO-82 at Basalt are asked in `early_check.py`, not in the app's list (`app_days.py` `ROUTES`), which would change the app's page. With Vail Pass and Snowmass they reach each NWS forecast zone past Vail; a small warning drawn between the points (a snow squall) can still be missed.
- **Stake cams (Aybars, Dec 23):** the test on Aspen's two cams is `research/stake_test.py`: Snowmass 6 of 6, all dry mornings, so too thin to call; Highlands failed on its one snowy morning, when the report, taken in the Bowl, had 3" and the board at Cloud Nine none. After it, their player's robots.txt was found to turn Claude away by name, so no run fetches them. Copper, Snowbird and Jackson have never been set beside a report, hence "experimental" and the log. Who may be fetched and why: the header of `stake_cams.py`. The 2" and the time caps are our choice.
- **One page for every stake (Aybars, Dec 23, `DECISIONS.md`):** his OpenSnow favorite cams, tried that evening about 9:50 pm: 40 seconds, legible in two columns at 780 x 800; pictures load only once scrolled to; a click on a cam opens a video player. On it: Snowbird, Jackson Hole, Alta (no label), Aspen Highlands and Steamboat Summit (cleared 4 pm), Copper (4 am), A-Basin (5 am; marks too small and dim), Winter Park (12 pm; `obs.json` has 4 pm). Read at 3:27 am on Dec 24, all eight stakes. A-Basin alone at about 500 wide (one column) is untried. The 5:15 pm update reads the same page before a GO, so the morning's stake can be taken against the same stake the evening before: the only way to the same hours when each is cleared at its own time. It replaces the picture tool of the same evening.
- **A silent day and a failed run look the same.** The evening's plan is written to stand alone for that reason.

- **The GO-day page (Aybars, Dec 23 and 24 2026):** a page rather than only a text, because it is read half awake while packing. Aybars picked its ninth picture (Dec 24): stakes first, then a short write-up, snow to come, how it'll ski, the drive, avalanche. `early_page.py` was rehearsed on Dec 22 (the same gauges, snow to come, wind and lifts as that picture, which was filled by hand), Dec 24, and live at 3:42 am on Dec 25: every part answered in 17 s, `finish` took 2 s. It reads the hours of snow itself, so it doesn't wait for the `flow` run. Only the I-70 three: the drive's data and the wind rules cover no other.

**The scheduled run.** A scheduled message into one standing thread of this project, "Check GO days at 4 am" (since Dec 24; a fresh session each time before that), daily at `CRON_TZ=America/Denver 40 3 * * *` (Mountain time, so nothing to change in March), phone notification on. Nothing in the repo has to change when it is switched on or off. Its prompt is below.
- **Why one thread:** the cams page needs a thread connected to his PC. He allowed that once, in this one, on Dec 24.
- **Never mark it resolved:** that probably drops the connection. On Dec 24 a thread resolved the evening before had lost its browser tools at 3:25 am, while one left open read all eight stakes at 3:27. The cause is not proven.
- **His PC must be on with the Claude app open.** Otherwise the check falls back to `stake_cams.py`.
- **Tested unattended Dec 25, 3:28 to 3:49 am:** the browser was still connected overnight, all eight stakes and both COtrip lists loaded, and the 3:40 check ran by itself. If the connection is ever lost: a scheduled task tied to his PC instead.

- **The surprise alarm (Aybars, Dec 28 2026):** asked for with "a system for what determines this. Short range runs, radar, actual snowstake, etc.", and picked as "Let it wake me now" over a silent trial. Radar added nothing in the test (`research/backtest.md`), so it isn't read. Rehearsed on Nov 20 to Dec 28 2026: it would have looked at a stake on six of 39 mornings, five of them Steamboat's. From Dec 12, when our reports begin, three mornings were surprises by its own rule (Dec 12, 15, 16); it would have looked on the 12th and 16th and missed the 15th (Winter Park 6", Steamboat's summit 8"). On Dec 12 our own call was 5 to 9" at Steamboat without a GO, so that one was a surprise to the models only. No stake was read then, so the ring itself has never been seen. **On and off:** the prompt below, step 2; the sentence about the surprise alarm out, and it is off.

The prompt (this is the copy; the live scheduled message is updated to match it after the merge, not before):

> This is the Storm Chaser early check for today (America/Denver). It must be quiet on most days. Work from the files, not from what earlier mornings in this thread said.
> 1. Attach the GitHub repository tefla1337/Storm-chaser with push access if it isn't attached, and get a fresh copy of its main branch (pull, or clone again if the folder is gone). If it can't be attached, try once more, then clone the public repository and go on without pushing.
> 2. From the clone's root, run `python3 pipeline/early_check.py` before reading anything else. If its first line starts with CHECK or with "STOP: no GO covers today", open the project memory if you can and look for a `Decision log row:` line whose days include today; if it is stamped later than that region's latest row for today in `live/decisions.csv` (latest by `issued` and `time`, not the lowest line), append it there as `pipeline/SCAN.md` Write step 3 says (it trims anything personal from the note), run the command again and use its new first line. If the line is then "STOP: no GO covers today", do "The surprise alarm" in `pipeline/SCAN-EARLY.md`, only that section and the parts it links to, and end the turn: silent unless `surprise_check.py ring` prints RING. Any other STOP: end now, post no message, commit and push nothing, and end the turn silently. If the command fails, or its first line is neither STOP nor CHECK, that is not a STOP: go to step 3 and use that file's "If something is missing".
> 3. On CHECK, read `pipeline/SCAN-EARLY.md` and follow it exactly. He reads your message in bed at about 3:55 am and may drive on it: post it in this thread by then, as one short message in that file's shape, before you log anything or write the app's words; only the GO-day page is pushed before it, as that file says.
> 4. Then log, save, check and push to main as the file says. Post nothing more unless the push failed.
> Never mark this thread resolved, on a STOP day either: it holds the connection to his PC. Never post a connect card at this hour.
> Work alone: no browser but the pages `SCAN-EARLY.md` names (if it names none, no browser), no questions to him, no other workflow than the one the file names, no pull request.

## Expert log
- So experts can be scored (Aybars, Dec 17 2026).
- Why `url` comes from IEM: its time follows the local issue line and can differ from the path's.

## Method version
- When a change may land: `pipeline/REVIEW.md`, "When a change to the method or the grading lands".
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
  - `m11`, from 2026-12-24 (the merge commit of the PR that added `pipeline/owed.py`; correct the date if it merges later): every resort with 3"+ for a storm in NBM, the NWS
    or an ensemble family gets a row (Write step 4), so the logged rows hold more low calls than before. No rule card changed.
  - `m12`, from 2026-12-24 (the merge commit of the PR that added `pipeline/three_way.py`; correct the date if it merges later): at five resorts the next morning's number starts from
    the average of NBM, HRRR and the Utah RRFS chart, not from NBM (§1, §2; a new card, "Tomorrow morning's number", with a pointer in "Inside 60 hours" and "NBM calling 6" to under 12"", `model-trust.md`).
  - `m13`, from 2026-12-24 (the merge commit of the PR that added ALTA'S START to `pipeline/fam_total.py`; correct the date if it merges later): at Alta, January to April 10, 3 to 9 days out, the ensembles'
    one number is the middle of Utah's two families plus a tenth, split or not (§1; a new card, "Alta's start, January to April", with a pointer in "ECMWF and GEFS far apart", `model-trust.md`).
  - `m14`, from 2026-12-26 (the merge commit of the PR that added the 15-day chart to ALTA'S START in `pipeline/fam_total.py`; correct the date if it merges later): at Alta, totals first due January 4 2027 or later, November 18 to April 10, 3 to 9
    days out, start at the middle of the 15-day chart's European and American averages; in a warm storm, under 5" or without a saved run as in `m13` (§1; the card "Alta's start, January to April" is now "Alta's start: the 15-day chart's middle, but in warm storms", `model-trust.md`).
  - `m15`, from 2026-12-26 (the merge commit of the PR that made the updates start when the runs are in; correct the date if it merges later): the same sources and rules, read at another hour. The morning's at 9:35, not 10:07;
    the afternoon's once the 12z ensembles are in (about 4:32 to 4:45 pm, not 5:17), so often before Boulder's late discussion (§1).
  - `m16`, from 2026-12-26 (the merge commit of the PR that added `pipeline/rest_of_storm.py`; correct the date if it merges later): once a storm's first morning is reported, each update logs what is left of it as a row
    of its own, started from the newest NBM (tomorrow's report at five resorts: the three-model average) with a starting range (Write step 4, "The rest of a falling storm"; a new card of that name, `model-trust.md`). The call from before the storm stays the graded one.
  - `m17`, from 2026-12-26 (the merge commit of the PR that added the overnight update; correct the date if it merges later): the day's numbers are made about 4:35 am from the 00z ensembles and the overnight discussions,
    before the forecasters' posts and the resort reports; the 9:35 update moves only what those change (§1).
  - `m18`, from 2026-12-27 (the merge commit of the PR that added the short updates; correct the date if it merges later): the afternoon's numbers are made about 1:25 pm on the 12z European ensemble, before Utah's 12z charts and the afternoon discussions (§1); between the main updates a number moves when the
    average of NBM, the European and the American ensemble has moved by 5", or by 2" and a third, by about what the average moved (`SCAN-SHORT.md`).
  - `m19`, from 2026-12-27 (the merge commit of the PR that added `pipeline/read_parts.py`; correct the date if it merges later): the same sources and rules, less of four of them read: `DECISIONS.md`, open logs, the discussions
    and the resort windows by command, whole only to verify a log or change its call, or when the command says so (§1).
  - `m20`, from 2026-12-27 (the merge commit of the PR that added `pipeline/center_read.py`; correct the date if it merges later): every main update also reads the Colorado avalanche center's 2 km model and comments on it. It is told to move no number, range or call by it; the bump is because the writer now sees one more forecast before the rows.
  - `m21`, from 2026-12-27, late evening (the merge commit of the PR that added `research/warm_line.py`; correct the date if it merges later): at Alta a storm counts as warm by the
    model's own temperature, saved with each run of the 15-day chart since then, not by the one read back from its snow ratio. On six winters of past forecasts that came out about 1 C too cold near -7 C, so nearly half the warm totals would have passed for colder ones and got the chart's number, 2.4" higher on the totals it changes; no call had started from it yet (§1; the card "Alta's start: the 15-day chart's middle, but in warm storms", `model-trust.md`; `research/PLAN.md` section 75).
  - `m22`, from 2026-12-28 (the merge commit of the PR that added `pipeline/east_wind.py`; correct the date if it merges later): on a report morning 3 to 8 out where the American ensemble's average wind is east, the ensembles' number at Winter Park counts half,
    and Copper, A-Basin and Highlands lean low (§1 "Always"; the card "East wind: half of the ensembles' number at Winter Park", `model-trust.md`; `research/PLAN.md` section 76). On the runs of December 27 it cuts nothing: for January 3 and 4 the control run has an east wind and the average does not.
    Also in `m22`, merged the same night before any main update had run on it, so the live record starts over once and not twice (if one ran in between, this part is `m23`): for a 6"+ storm at Alta, at Jackson or in Colorado 2 to 7 days away, the main updates also read where the trough, low and jet are in the European's and the American's own run (`pipeline/setup_table.py`). It is told to move no number by it; it counts for the same reason as `m20`.
    *What was tried for it and left out (Dec 27):* what each track of a low brings at each mountain, members south of 39 N beside members north of it, on 13 past storms and three quiet dates. It called a gap clear where nothing fell (Alta and Jackson, early November 2024), mixed in lows of other storms, and changed with the run: before the storm of March 6, 2026 the southern track was clearly better for Copper and A-Basin on the February 28 runs and could be luck on the March 2 ones, and Copper then got the least. Water at the public gauges, Berthoud Pass, Grizzly Peak (A-Basin) and Copper: 2.2", 1.8" and 0.7" on March 12 to 15, 2024, and 1.2", 0.7" and 0.6" on March 4 to 7, 2026, both with upslope wind from the east. A warm run beside a cold one in `setup.md` told the most.
    *Its first live update (Dec 28, 4:35 am) made that claim anyway,* in Overall, Colorado's Why and its words in the overview: a low over Nebraska wraps snow back into Steamboat and Winter Park, one across Texas leaves them much less. It had stood in every update since Dec 27, 4:32 am, before the rule, and was carried over. In the European's own members (00z 12/28; 13 with the low south of 39 N, 35 north; water from 5 am January 2 to 5 am January 4) the southern track had more water, not less: a median of 0.60" against 0.31" at Winter Park, 0.56" and 0.27" at A-Basin, 0.56" and 0.29" at Copper; Steamboat (0.38" and 0.51") and all of the American members could be luck. The words were corrected on `main` at 5 am, the saved update left as issued, and `brief_check.py` (`tracks`) asks about the plain cases of it. That is one run: it doesn't make the southern track the better one.
  - `m23`, from 2026-12-28 (the merge commit of the PR that added `by_temperature` to `research/colorado_regrade.py`; correct the date if it merges later): two to eight mornings out, Steamboat's Why says when a storm is mild (past ones fell short) or cold (a better chance of a big one), by the card "Steamboat: a mild storm tends to fall short of the number" (`model-trust.md`).
    It is told to move no number, range or call; the bump is for the same reason as `m20`.
  - `m24`, from 2026-12-29, evening (the merge commit of the PR that added "The next morning (trial)" to the card "Steamboat: a mild storm tends to fall short of the number", `model-trust.md`; correct the date if it merges later): in the afternoon and evening updates, on a cold evening with 2 to 6" said for tomorrow's report (the card has the exact conditions), Steamboat's Why says how often past nights like it brought 6"+ (`research/PLAN.md` section 87).
    It is told to move no number, range or call; the bump is for the same reason as `m20`.
  - `m25`, from 2026-12-30 (the merge commit of the PR that added "Colorado's start" to `pipeline/fam_total.py`; correct the date if it merges later): at the Colorado resorts, 3 to 8 days out, the ensembles' one number is 70% of the European average and 30% of the American, split or not, in place of the plain middle rounded to the European's side on a split (`research/PLAN.md` section 94).
    Also in it, words only: a sentence in Why where the American is the one with far more in Colorado, and Jackson's cold and mild storms (`model-trust.md`, the two cards). On the 00z 12/29 charts, for the reports of January 2 to 4: Steamboat 11" to 12 to 13", Winter Park 9" to 10", A-Basin 7" to 8", Copper 6" to 7", Snowmass 8" as before.
  - `m26`, from 2026-12-30 (the merge commit of the PR that added `--at` to `band_score.py --range`; correct the date if it merges later): in Colorado the range starts from past storms for totals of 2 or 3 mornings first due 3 to 8 out and for tomorrow's report (not A-Basin's) (`model-trust.md`, "Colorado's ranges come from past storms"; `research/PLAN.md` section 99). No most likely changes.
    On the rows of Dec 30 for January 2 to 4: Steamboat 3 to 19" becomes 4 to 16", Winter Park 2 to 15" 3 to 14", A-Basin 2 to 13" 2 to 11", Copper 1 to 11" 2 to 11", Snowmass 2 to 13" 2 to 12".
  - `m27`, from 2026-12-30 (the merge commit of the PR that added `with_nws` to `pipeline/three_way.py`; correct the date if it merges later): at Alta, to April 30 2027, the start for the next report is the average of NBM, HRRR, Utah's RRFS chart and the Weather Service's grid, and for the report after it the average of NBM and that grid (`research/PLAN.md` section 97; `model-trust.md`, "Alta: the Weather Service in the start").
    On the morning of December 30: December 31's start 6.4" to 5.7", January 1's 27.6" to 34.0". On December's earlier storm mornings the next report's start would have moved 0 to 0.9", down or level.
  - `m28`, from 2026-12-31 (the merge commit of the PR that added `pipeline/before_posts.py`; correct the date if it merges later): the morning update settles the reports and the newer runs, and locks its numbers and reasons, before it opens a forecaster's post (`SCAN.md`, "Before the posts"; `research/PLAN.md` section 103).
    What a post may do to a number is unchanged; the bump is because the order may change what we make of it.
- Not `research/PLAN.md` §7's replay `method` (`pb-<main SHA>+<model ID>`): that labels replay rows by playbook
  copy; here `m…` maps to its `main` SHA in this log, and `writer`'s model is the same model ID shortened.
