# The app's updates: procedure

**First, before you read anything: `python3 pipeline/read_kit.py start overnight`** (or `morning`, `afternoon`: yours). It pulls and writes what you read before the runs, this file too, to a few numbered files. **Open every one it names, whole, with the Read tool, all in one message,** then go on from [Few messages](#few-messages-each-a-full-one). If it fails, the last lines there say what to read.

Three scheduled runs a day write the web app's words, snow numbers and calls by this file; four short ones between them read one new release each, by `pipeline/SCAN-SHORT.md` alone. Each starts when its news is in: the **overnight update** (opens at 4:05 am MT, in the cloud, waits for the 00z ensembles; it does the day's numbers, and nothing goes to his phone unless a GO or WATCH appears or falls), the **morning update** (9:35 am, when the forecasters' posts and most resort reports are up; shorter) and the **afternoon update** (opens at 1:05 pm, [waits for the 12z European ensemble](#wait-for-the-runs), writes by about 2). The short ones open at 12:15, 4:15, 6:15 and 11:15 pm. The early check, about 3:40 am, silent unless a GO covers that day: `pipeline/SCAN-EARLY.md`. Change steps here, not in the task prompts. Tiers and rules: `ROADMAP.md` §1–3. Why a step exists: `pipeline/SCAN-NOTES.md`, same headings. **The notes aren't part of the run's read.**

## What your prompt's words mean here
The task prompts were written for the old brief and can't be changed. **Where a prompt and this file differ, this file wins.**

| The prompt says | Do |
|---|---|
| "Read", "Think" and "Write" sections | [The morning update](#the-morning-update), whole |
| "The overnight update" | [That section](#the-overnight-update), with the Overnight list |
| "Afternoon second look" | [The afternoon update](#the-afternoon-update), whole. There is no light or full look and no practice mode: ignore an "Afternoon look" line |
| Write `live/briefs/YYYY-MM-DD.md`; append `## Afternoon update` to it | Write `live/states.md` and `live/overview.md` instead. **Never make or change a `.md` or picture in `live/briefs/`.** The `.md` already there under today's name is a standing note: leave it as it is. Only [`issue_record.py`](#inputs-as-issued) writes there, and `brief_pointer.py` when a check tells you to run it |
| Open today's brief; if it doesn't exist, reply one line and change nothing | It is that standing note, or there is none: go on either way. What tells you the morning update was missed is [below](#late-missed-twice-or-refused) |
| Append a line to `live/radar.md` ("Write step 2") | Nothing: that log is closed |
| Finish with the brief or update, the GitHub link to the brief file, "section 3.1", "a quiet day is short" | [Write step 8](#write-step-8-final-message) is the message, with the app's link; a quiet day keeps [every part](#rules-for-the-writing) |

## Few messages, each a full one
Each message rereads the whole run so far: aim for 20 overnight, 35 in the morning, 25 after noon. This changes how things are read, never what, nor [the order](#run-order).
- **What doesn't wait on an answer goes in one message,** as calls side by side; commands sharing a call are joined by `;`. Page text, not screenshots (but the WeatherBell and trial charts).
- **The kit's files are the reading, whole:** no `grep` or `head`, no rereading what is whole in them. A source it names as missing, stale or in part: open it when a step needs it.
- **A call of your own prints 28 KB at most,** or its end is lost. Below that print it whole, no `head` or `grep` first. **A read cut at the limit, by the tool or by you, is finished in the next message, never left.**
- **Never side by side:** two calls that fetch (`git pull`, `git fetch`, the kit, `read_parts.py` but its `log`, the number scripts: they lock each other out), or two that use the browser. One of each is fine.
- **Pull before your first write,** then not until the push: unsaved changes stop it. The kit pulls in `start`, and in `runs`, not in the morning or over unsaved changes.

| Message | Its calls |
|---|---|
| Start | `python3 pipeline/read_kit.py start <update>` · the project memory · *Morning:* the browser skill, and one tool search for `browser_batch`, `navigate`, `javascript_tool`, `computer` (Chrome's and its tab tools too, if Seth is due) |
| Our side | Every file it named. Overnight: after the [wait](#wait-for-the-runs) and `runs`, together with theirs. *Morning:* a [look back](#the-setup) due has its first half settled here, before any report page |
| Morning pages | One `browser_batch` each, about five pages: the ten reports (two) · the stakes, Jackson's and Copper's own pages · `snow-summary` · the station page, WeatherBell. Rows go out beside the next pages. **No post yet** |
| Runs | `python3 pipeline/read_kit.py runs <update>`, time limit 10 minutes. Then every file it named, but the `short-range` ones as below |
| Short range | At every update, its `short-range` files (HRRR, RRFS and CAIC WRF numbers): with a candidate for the [trial](#short-range-guidance-trial), once the provisional call is written down; with none, together with the rest · listed sites' RRFS plumes |
| Posts | *Morning:* [the lock](#before-the-posts), alone; then OpenSnow's, Jim's and Seth's two, in one `browser_batch` |
| Live trip | On the [draft call](#draft-call-and-live-trips) and its paragraphs, [item 8](#run-order): the blind forecast and [the second opinion](#the-second-opinion), whichever is due, side by side; then avalanche and roads. The rows wait for their answers |
| Rows | One: rows, `live/` logs, `TODO.md`, the scripts that follow the rows, *Morning:* [the close](#before-the-posts) last. Then both word files, the state detail first, in one message |
| Check | One: `day_split.py`, `save_update.py`, `brief_check.py`, `preflight.py`. Then one with every fix, ending in the same four |

**The kit fails:** `git pull`; this file with the Read tool, to its last line; the [Always](#always) list, `ROADMAP.md` §1–3, "Dated" in `TODO.md`, and the header and last 3 rows of each `live/*.csv` you will write, `setup_reads.csv` and `lookbacks.csv` too, with `python3 pipeline/lookbacks.py`. After the wait, fetch `flow`, `plumes`, `obs`, `site`, `experts` and `climo` one after another (`git fetch -q --depth 1 origin +flow:refs/remotes/origin/flow`), then each script as its step says.

## Run order
The linked section is the step.

**Overnight** (the overnight update: everything written anew, [but what belongs to the morning](#the-overnight-update))
1. [Wait for the runs](#wait-for-the-runs).
2. [Always list](#always); [stale or missing branches](#stale-or-missing-branches).
3. *Morning:* [Resort snow reports](#resort-snow-reports) to `live/reported.csv`: ten resorts, [snow since close](#snow-since-the-lifts-closed), [the four named stakes](#the-named-stakes), then the [spot-check](#spot-check).
4. *Morning:* [Colorado by resort](#colorado-by-resort).
5. What the [effort ladder](#effort-ladder) adds: [signal](#when-a-target-has-a-signal), [storm falling](#while-a-storm-is-falling), [WATCH or higher](#at-watch-or-higher). Its avalanche and road lines wait for item 8.
6. [Short-range trial](#short-range-guidance-trial): provisional call first, then the products.
7. [Think](#2-think): [tomorrow morning's start](#tomorrow-mornings-start) (`three_way.py --write`), [the CAIC WRF](#the-caic-wrf), [NWS totals](#nws-totals), [rarity](#rarity), [lookalikes](#lookalikes), [past storms like it](#past-storms-like-it), [the setup](#the-setup), then the [draft call](#draft-call-and-live-trips) with each open Tier 1–2 window's [words](#an-open-trip-told-in-paragraphs).
8. On the draft call, before it is written up: is a Tier 1–2 trip a [live trip](#draft-call-and-live-trips)? Then its [blind second forecast](#blind-second-forecast-tier-12-at-commit-only) and [avalanche and road lines](#at-watch-or-higher). For any Tier 1–2 window he may still be considering, live trip or not, a SKIP too: is [the second opinion](#the-second-opinion) due, by the day he decides? The **avalanche line for every Tier 3 GO** too, and its roads.
9. Rows: [who is owed one](#owed-a-number) (`owed.py`), [what is left of a falling storm](#the-rest-of-a-falling-storm) (*Morning:* `rest_of_storm.py`, after the reports), [forecast](#write-step-4-forecast-log), [single morning](#single-morning-number), [expert log](#expert-log), [expert rows](#expert-rows) (`nws_rows.py`), then [timing](#when-it-falls) (scaled from the logged total); [the setup's guess and `before` row](#the-setup), if due; the [trial entry](#after-reading).
10. [Write step 3](#write-step-3-open-calls-and-the-decision-log): `live/` call, `TODO.md` verify line, **decision-log row**.
11. [Inputs as issued](#inputs-as-issued).
12. Words: [state detail](#write-step-1-the-state-detail) first, then the [overview](#the-web-apps-overview), which restates it.
13. *Morning:* [Thursday season note](#write-step-5-thursdays-the-weekly-season-note). Any run: [system problem](#write-step-6-system-problems).
14. [Finish](#write-step-7-check-save-then-commit): save, check, pre-push check, commit; [message](#write-step-8-final-message).

**Morning** (reports, newer runs, [the lock](#before-the-posts), posts, then what moved): [its section](#the-morning-update). It uses items 3 and 4 above.

**Afternoon** (tomorrow first, then what moved): [its section](#the-afternoon-update).

### Late, missed, twice or refused
The kit's `start` pulls and prints the clock (MT) and the dates in `live/states.md`:

| What | Do |
|---|---|
| Run twice: this update's sections are already on `main` | Stop: `Already written.` |
| Overnight late | Started before 7 am: all of it. Later: stop, `Overnight update missed.` The morning one does its work |
| Morning late | Started 9 to 11:45 am: the morning update, all of it. Any other hour: stop, `Morning update missed.` The afternoon one does its reports and posts |
| Overnight missed (in the morning, no section of `live/states.md` or `live/overview.md` has today's date) | The Overnight list in full, its *Morning* items and `issue_record.py` included, started with [Dispatch first](#dispatch-first) in place of the wait, with the morning's own sources. Headings `, morning`, rows `/morning`. No [lock](#before-the-posts) that day: Data gaps says so. `brief_check.py --morning` doesn't ask for the `nws` rows or yesterday's afternoon file: look yourself |
| Both missed (in the afternoon, no section has today's date) | The same, with the wait, the afternoon's sources and Next ski day. Headings `, afternoon`, rows `/afternoon` |
| Only the morning missed | The afternoon as usual, and first the resort reports and today's posts ([the morning's](#the-morning-update) items 1 and 3, without the lock) |
| Afternoon late | Started before 9 pm: all of it, the wait included (past its cutoff it takes one look), unless a section already ends `(<today>, afternoon)`: the 4:35 short update does it when it was missed. To midnight, the others missed or not: words and a `call` row, no other row, no `issue_record.py`; our numbers named by the day logged. After midnight: stop |
| Push refused | Fetch, rebase (keep both runs' rows), the [pre-push check](#write-step-7-check-save-then-commit) again, push; no second `save_update.py` unless words or rows changed. Never force. Another run has written this update: push nothing. No network: every 5 minutes, 6 times, then the message, `Not saved to GitHub` first |

## 1. Read (text first, images last; read each thing once)

### Effort ladder
Read by how close and how compelling a storm is, and by its tier.

| Radar state | Read |
|---|---|
| Every day | The [Always](#always) list; dry for the period, nothing more |
| Storm signal 3–10 days out | + Colorado plumes for sites with a signal within 5 days, + WeatherBell multi-run QPF (AIFS + ECMWF ENS) at Alta/Jackson, + [Seth](#when-a-target-has-a-signal) on his own trigger |
| WATCH (4–6 days) or Tier 1 possibility | + WeatherBell member view, + lake effect (Utah), + rarity and lookalikes (Think) |
| COMMIT (2–3 days) | + all expert posts, the short-range trial for covered phases; for a live trip (Tier 1–2) also the avalanche and road lines and the blind second forecast |
| EXECUTE (0–1 day) | + lift ops and terrain-opening notes, timing rechecked against observations, roads on departure morning; Colorado day-before trial at every update |

### Dispatch first
**First thing, once each (the overnight and afternoon updates [wait](#wait-for-the-runs) instead):** `for w in flow plumes obs; do gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/$w.yml/dispatches -f ref=main; done`

The kit's `runs` ~5–8 min later.

### Wait for the runs
The overnight and afternoon updates. Other jobs fetch each run within minutes of its posting: wait for them, don't start them:
1. `gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/obs.yml/dispatches -f ref=main`.
2. Afternoon: `python3 pipeline/wait_runs.py --for euro --until 13:35`; overnight: `python3 pipeline/wait_runs.py --until 05:15`; **with the command's time limit set to 10 minutes** (it waits up to 8 a call). Exit 3: the same command again, at once. **Any other exit: go on.** 0: all in, and its last line names the run. 4: the cutoff came; paste its last line in Data gaps. Anything else: "couldn't check which runs are in".
3. `python3 pipeline/read_kit.py runs overnight` (or `afternoon`): it pulls and fetches the branches (`obs` takes two minutes from its dispatch). Only if it said the European ensemble isn't in, or couldn't look: [dispatch](#dispatch-first) all three once, run it 5–8 min later, and go on with what is there.

A run that lands after the cutoff is the next update's; nothing is rerun for it. In daylight time (from Mar 14 2027) runs land an hour later on the clock: `--until 14:35` and `--until 06:15`, and the two open at 2:05 pm and 5:05 am.

### Always
The kit reads all but the *Morning* items and the project memory; what each source is for is here. `…` is `python3 pipeline/read_parts.py`: it prints what an update needs of a big file, word for word. Each says what it left out, `LEFT OUT`; no such line: it was cut, read the rest. `READ WHOLE`: open that file. Any other exit 1: use what it printed and do what its lines say.
- **Playbook:** `playbook/decide.md`, `patterns.md`, `method.md`, `model-trust.md`, `chase-rules.md`; `playbook/sites/` for any region with a signal.
- **`DECISIONS.md`:** `… decisions`. Before you propose or rule out anything: `… decisions --find <words>`. Sync: read the project memory file `/projects/01a26305-bd18-777f-98e1-c9274386a280/areas/storm-chaser.md` (the run's own memory or file tool; not found: "project memory not read" in Data gaps); any decision there that's missing from `DECISIONS.md` (not printed, and `--find` has nothing under two sets of its words) gets a line (dated as the memory says, "via chat"), committed with the update, without what a [public page](#nothing-personal) can't hold; one that overturns an older line says "replaces", and the old one is struck through. A `Decision log row:` line there goes to `live/decisions.csv` ([Write step 3](#write-step-3-open-calls-and-the-decision-log)).
- **`live/`:** open (unverified) calls, each by `… log live/<file>.md` (its first lines: the call, and whether it changed; whole to verify one, or before changing its call), the latest `live/season-*.md` and, whole, `live/states.md` and `live/overview.md`.
- **Generated branches** (the kit's `runs`; one page by hand: `git show origin/<branch>:<path>`):
  - `flow`:
    - `latest/trend.md`, `latest/summary.md` (6-hourly detail `latest/<CODE>.md` only if needed). A 06z/18z IFS header says where the older run takes over.
    - `latest/nbm.md`: NBM by ski morning. Its water stops 36 h after the run, and a "–" after that is not a dry day: for later days quote NBM's snow alone and take water from the ensembles, never from an older page or run, or from snow divided by a ratio. The "Gauge check only" line is for the scorer, never a forecast's number.
    - `latest/nws.md`: NWS point forecast: grid issue time, STALE flag, 6 h table through day 3, text periods.
    - `nbm.md` and `nws.md` read Copper, A-Basin and Winter Park at the resort, not the plume site the flow and plume pages use (each page names its point).
    - `latest/cold_calm.md` (Alta, once a day from 00z): only for an Alta/Snowbird storm at WATCH or GO ([Cold and calm](#cold-and-calm)).
    - `latest/similar.md` (Alta, once a day from 00z): only for an open Alta trip or a Tier 1–2 Alta storm 4 to 7 days away ([Past storms like it](#past-storms-like-it)).
    - `latest/setup.md` (Alta, Jackson, the I-70 divide; after each 00z and 12z run): only for a storm [The setup](#the-setup) covers, or for the wind on I-70 (below). `latest/setup_lows.md` with it: which way the members take the low, the wind over northern Colorado, and four models. The kit brings both every time: it can't tell from the logged rows what today's draft covers.
    - `manifest.json` (`flow_status`, `nbm` and `nws`): each model's run, fetch time and any site that failed.
    - 700 hPa terrain: a summary title marked "regional flow" (JHRV, STORM) means 700 hPa runs below that summit: quote its wind as regional flow, never as a summit wind. "Under the model's ground" (CABTP, SCEC2, CO070 on most days) means that model has no 700 hPa wind or temperature there: use the I-70 divide in `setup.md` (600 hPa, above the ground there), or the nearest site with real flow, and say which.
  - `obs`: `latest/obs.md`, and the top of `latest/scorecard.md` (snow at the resort first, water at SNOTEL beside it; ~10 lines each). If a site or lead time runs consistently high or low against the resort's report, or the NBM is beating us there, adjust today's call for it and say so in the live call. Ignore it until a slice has ~5 storms.
  - `climo` (weekly): `latest/climo.md`, only at WATCH or higher ([Rarity](#rarity)).
  - `research-data` `rarity/resort_windows.md`, only at WATCH or higher: `… windows <site code>`.
  - `plumes`: `latest/alta.md`; `… plumes` (`manifest.json` itself only if it says `READ WHOLE`).
- **NWS discussions:** `… discussions`: each office's newest one whole, with the `ref` for the expert log. An office it names as `FAILED`: once more, then its last lines. Give each part its own "Issued" time.
- **Pattern discussions** (IEM; the kit's `runs`): `QPFHSD` (WPC's heavy snow, days 1–3; its Western part), `PMDEPD` (WPC, days 3–7), `PMDMRD` (CPC 6–10 / 8–14).
- **IEM down:** `… discussions` turns to the NWS raw-text server, then the newest saved, and says so: name it in Data gaps. Pattern discussions: that server by hand (`fallback` in `pipeline/experts.json`), else the `experts` branch (`QPFHSD` isn't saved there). Never take discussion text from api.weather.gov (it drops dashes: "2–4" can read "24").
- *Morning:* **OpenSnow**, built-in browser (signed in), latest post text, ~6,000 characters each: `utah` (Evan), `jacksonhole` (Alan), `colorado` or `winterpark` (Joel), `aspensnowmass` (Sam). Paraphrase only.
- *Morning:* **Jim Steenburgh's blog:** only if there's a post in the last 3 days.
- **Plume images, last:** `ens/<run>/CLN.png` (Alta) and `ens/<run>/JHRV.png` (Jackson). Read the GEFS vs ECMWF split in the top panels; the Alta numbers cover the rest for Alta.
  - **Every family amount quoted between two mornings comes from `python3 pipeline/fam_total.py JHRV 2026-12-25 2026-12-27`** (site, first and last report morning; writes nothing). Run it for each of the seven sites it reads whose family amounts you quote: CLN, JHRV, STORM, CABTP, SCEC2, CO070, SMASS. Quote its "For the brief" words, any range (never one number picked from it), "can't be told apart" and STALE mark with them. "What changed" comes from its earlier-runs lines, not from an amount in older words; where they print a range, say no change can be read.
  - If it prints "A NEWER RUN MAY BE UP", check `plumes` for that picture: its amounts can't be quoted until the command reads that run, so name the run the figures are from.
  - The picture is for the shape, the spread and whether there are two clusters, never for an amount between two mornings. If the command refuses, or gives a family no figure, say so in data gaps, and mark any amount still read off the picture "read by eye".
  - If `latest/alta.md` says **SKEW**, open the plume image. Name a family only from the image or `fam_total.py`.
  - Two clusters in the image: give them separately for the days they differ, never the blended P50 or P90. One: the blend stands.
  - `fam_total.py` prints **SPLIT**: the ensembles' one number is the middle it gives (at Alta and in Colorado the start on the line under it, next two), by the card "ECMWF and GEFS far apart" (`playbook/model-trust.md`), unless a NW-flow card it names applies. Run it on the mornings of the total you will log. Name both families and that number in Why.
  - At Alta it may also print **ALTA'S START**, split or not: that replaces the SPLIT line's middle as the ensembles' one number, by the card "Alta's start: the 15-day chart's middle, but in warm storms" (same file), unless "Long cold NW flow at Alta" applies. Name it in Why beside the two families, which stay as drawn.
  - In Colorado it prints **COLORADO'S START**, split or not: that is the ensembles' one number there, by the card "Colorado's start: 70% European, 30% American" (same file). Name it in Why on a split or where it moves the number, not at every resort on every update; if the line says the American is the one with far more, its one sentence too.
  - At Jackson it may print **STORM TEMPERATURE**: cold or mild gets one sentence in Why, by the card "Jackson: a mild storm tends to fall short of the number" (same file), and moves no number.
  - At Winter Park, first read the line above the places in `flow` `latest/trend.md`, "Colorado's east wind", whatever the days ahead. A morning it names **EAST** without "no cut" beside it counts half of the ensembles' number there, by the card "East wind: half of the ensembles' number at Winter Park" (same file), which also says who leans low and what Why says. Never write that upslope or an east wind favors Winter Park, Copper or A-Basin.
  - The IFS · GEFS column in `flow` `trend.md` says which days the families differ on the raw grid; don't take the wetter family from it alone.

### Stale or missing branches
If another generated branch is missing or stale (newest commit older than ~18 h, or no `latest/`; `climo` only after ~8 days):
- Dispatch its Action once ([as above](#dispatch-first); `climo` too). Still nothing after ~5 min: Data gaps.

### Colorado by resort
Whenever Colorado has snow in the next 5 days (else `Colorado: OpenSnow pages not read, dry` in Data gaps):
- Built-in browser, `opensnow.com/location/<slug>/snow-summary`: `steamboat`, `winterpark`, `arapahoebasin`, `copper`, `snowmass` (Aspen). Take the next-5-day total, the per-day lines and the "Daily Forecast" table (for the `opensnow-model` row, Write step 4). Trust the numbers, not the per-day prose (machine-written, can oversell).
- These pages are read before the [lock](#before-the-posts), and each carries the local forecaster's teaser ("Local Expert", with their name and first lines). Cut it in the call that reads the page: `document.querySelector('main').innerText.replace(/Local Expert[\s\S]*?(Read More|$)/g, '')`, slicing from that if you like. Never the uncut page text or a screenshot of it. The whole post is read with the others, after the lock.
- Also read the Colorado plumes in one image (`python3 pipeline/plume_montage.py <run> <scratch>/co.jpg`, run `git fetch --depth 1 origin plumes` right before it, since it reads `FETCH_HEAD`) and note where ECMWF and GEFS differ per resort; the amounts come from `fam_total.py` ([Always](#always), "Plume images, last").
- Colorado's Why goes by resort, not by Joel's regional range (it hides splits).

### Resort snow reports
**Every morning update**, built-in browser, `opensnow.com/location/<slug>/snow-report`: Alta, Snowbird, Jackson Hole (`jacksonhole`), Grand Targhee (`grandtarghee`), Steamboat, Winter Park, A-Basin (`arapahoebasin`), Copper, Snowmass, Aspen Highlands (`aspenhighlands`).
- One JS call per page, after it loads: click "Show Snowfall History", then take `main` innerText from "Recent Snow" to "Season Snowfall" (24 h, 5 days, base, % open, report time, per-day reported snow this month).
- Append one row per resort to `live/reported.csv`:
  - `morning` = today (MT).
  - `kind` = `reported` if the page says "Reported at …" this morning, `estimated` if it says "Estimated at …" (OpenSnow's model; never scored).
  - Base, % open and report time as shown; `window` = `report` (the resort's own morning number).
- An earlier morning this month with no row: add it from the history panel with `kind` = `history`.
- To correct a value, append a new row (the last one wins).
- What each resort's number measures (stake, height, hours): `pipeline/obs.json` "reports". When a storm day shows an entry is wrong or still unconfirmed, fix it there.

### Snow since the lifts closed
`snow_since_close`, the last column: the source's own number, blank when it prints none; never subtracted, summed or estimated. Read today for:
- The two Steamboat stakes ([below](#the-named-stakes)).
- `jacksonhole`: the resort's `https://www.jacksonhole.com/mountain-report` (built-in browser), "Snow Totals", check its "Updated" date is today (empty or another day: blank, even if the page shows 0), row OVERNIGHT, Summit value.
- `copper`: `https://www.coppercolorado.com/the-mountain/conditions-weather/snow-report`, tile "Overnight"; if it won't load, the feed's `overnight_amount` (address: `obs.json`). Only if the report's date is today, the row is `reported` and Copper's own "24 Hour" tile (feed: `amount`) equals the `snow_24h` logged; else blank, with a note saying which failed.
- Other resorts: blank, and why (`obs.json` `since_close`).

### The named stakes
Two sites are scored on a stake, not the headline, so log those too, each as its own row, `kind` = `reported`, `window` = `report`. Built-in browser, one JS call each after the page loads; details in `obs.json`.
- **Jackson:** `jacksonhole-rendezvous-bowl` (forecast and score this one) and `jacksonhole-raymer`, from `https://view.btjhwxavyproject.com/` (the avalanche center's 5AM–5AM sheet).
  - Check the "For <date>" line is today, then take the rows `RBowl 9,580` and `Raymer 9,360`: New Snow is cell 13, water 14 (log it as `swe_24h`), density 15: `[...document.querySelectorAll('tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>c.innerText.trim())).filter(c=>/^(Summit|RBowl|Raymer|Mid Mtn)/.test(c[0]||''))`
  - For the wind check in the open call, from the `Summit 10,450` row: 24 h average wind (cells 6–7, not 4–5, the *current* wind), highest hour (time, speed, direction: cells 9–11) and max gust (cell 12).
  - Past mornings: the page's "Previous" button steps the date back a day.
- **Steamboat:** `steamboat-summit` (forecast and score this one) and `steamboat-mid`, from `https://www.steamboat.com/the-mountain/mountain-report`, the Daily Message ("snow report from 5am"): "At Mid Mountain, we've had N new inches … past 24 hours" and "At the Summit, we've had N new inches … past 24 hours". Check its date is today. The tiles show mid-mountain only.
  - When it also says how much of that fell since close, log each stake's figure as `snow_since_close`; "all since close" means that stake's 24 h figure and "none since close" means 0; any other wording, or none, blank.
- **A page fails** and only an automated station's rolling 24 h is on hand: log that with `window` = `rolling-10am` (shown, not scored).
- **In the words:** Steamboat always gets both numbers, summit and mid-mountain (a poor mid-mountain number means an elevation-driven storm). Jackson: give Raymer beside Rendezvous Bowl whenever they are far apart (4"+ and a third of the larger): Raymer well above the bowl usually means wind in the bowl.

### When a target has a signal
- **Targhee's plume (GTFM)** only if Aybars asks: Jackson stands for it.
- **WeatherBell multi-run (lane E)** when Alta or Jackson has a storm signal 3–10 days out. Built-in browser, signed in. Per site, two images: Multi-run Total QPF from the ECMWF ENS and the AIFS ENS. Each row is one run, newest at the top, so read the drift: growing, steady or shrinking, and whether it's the timing or the amount that moves. Use QPF, not WeatherBell snow. Codes: [WeatherBell](#weatherbell-how-to-read-it).
- **Seth Linden** when Colorado has snow in the next 5 days or a Colorado storm is at WATCH. Claude in Chrome (Aybars is signed in), his main page **`facebook.com/SethsWeatherReport`**, not the group.
  - One JS call after the page loads: click the first few "See more" buttons (`div[role="button"]` with text "See more"), then read `innerText` of the first 3 `div[aria-posinset]` posts (strip the "Facebook" filler). Each post starts with a stamp like "12/11/26 9:45pm".
  - Take posts from the last ~24 h, plus his map if one has it (one screenshot). No more scrolling.
  - Fallback: `sethsweather.com/weather-report` (lags by a day or more).
  - Paraphrase. Log his call in the open Colorado `live/` file so it gets scored.

### While a storm is falling
While a storm with an open `live/` call is falling, and the morning after (Utah or Jackson): OpenSnow `location/<alta|jacksonhole>/weather-stations` page text: new snow in the last 12 h and 12–24 h at the plots the forecasters verify on (Alta-Collins; at Jackson, the mountain stations listed there). Log one line per morning in the open call. It only shows 24 h: don't skip a morning.

### At WATCH or higher
- **Lake effect** (`plumes` branch `latest/lake-effect.md`) for Utah.
- **WeatherBell** Member View & Mean, Total QPF, ECMWF ENS (`indiv_qpf`), for the WATCH site: are the members one cluster or two (hit vs miss)?
- **Avalanche centers**, once the draft call is made, for a [live trip](#draft-call-and-live-trips) and **every Tier 3 GO** (CAIC): one line per zone as a closure and late-opening signal. UAC Salt Lake, Bridger-Teton, CAIC. Paste the line `python3 pipeline/avalanche.py <site code>` prints, unchanged. The rating that counts is the one for the ski day.
- **Roads**, for a [live trip](#draft-call-and-live-trips): one line per planned route from the official page (Colorado COtrip, below; Teton Pass and I-80 in Wyoming `www.wyoroad.info`; SR-210 `cottonwoodcanyons.udot.utah.gov`; Utah's I-80: UDOT, no page set): status, time checked, next scheduled update. Refresh it on departure morning. Tier 3: the evening before and the morning of (earlier, the line says when it will be read).
  - **Read it for him; never tell him to check a road.** The line gives the surface now by stretch, closures or a traction law. Colorado: COtrip's list and closures, by step 1 of "READING COTRIP" in the header of `pipeline/road_now.py` (no cameras, no file). The drive up to Winter Park, Copper or A-Basin: `trips.<code>.up.says` in `data/drive.json` on the `site` branch, if its `day` is that ski day (after 4 pm it is tomorrow).
  - The line goes next to the call, not in the footer. A status that can't be read: what sensors, alerts and forecast do say, and what isn't known.

Chris Horner and terrain-opening notes: only if Aybars has pasted something into the repo or the Project.

### WeatherBell: how to read it
- Page: `https://maps.weatherbell.com/view/meteogram?t=meteogram&p=<product>&pr=<model>&d=<station>`. Load it, then get the chart's URL with page JS: `[...document.images].map(i=>i.src).filter(s=>/meteogram/.test(s))`. Replace the page body with the image in one JS call (`document.body.innerHTML='<img src="…" style="width:100vw">'`), then take one screenshot. Don't open the image URL (it downloads) or screenshot the page around the chart.
- Products: `total_precip_multirun` (Multi-run Total QPF), `indiv_qpf` (Member View & Mean, Total QPF). Models: `ecmwf-ensemble`, `ecmwf-aifs-ensemble`.
- Stations (valley airports are proxies, so read trend, not amount): Alta `ATAU1`; Jackson `KJAC`; Targhee `KDIJ` (Driggs); Winter Park `K0CO` (Berthoud Pass); A-Basin `COET` (Eisenhower Tunnel); Copper `COVP` (Vail Pass); Steamboat `KSBS`; Aspen `KASE`.
- Cap: 6 WeatherBell images per run. Colorado only if Aybars asks.

### Short-range guidance trial
Through the January 3, 2027 review. Skip dry periods, dates ruled out and sites that cannot change the choice.

**Which sites: on by default.** A Tier 1–2 destination at COMMIT or EXECUTE. For Tier 3, the Colorado resorts the morning update names as tomorrow's candidates: the two leading options, or one if there is no contest. That includes a weather SKIP with a stated reopen condition. List them in `## Notes` (`Short-range check: …`, or `none` with the reason, e.g. the storm starts after the RRFS's 60 h end). Sites Aybars adds or drops in a chat hold until he changes it (log it in `DECISIONS.md`).
- **Tier 1–2:** At COMMIT (2–3 days out), check the phase that could change GO / SKIP, arrival or the best day. Recheck in the afternoon while that choice is open. At EXECUTE, update the timing against observations, access and lift reports. Keep the second call blind.
- **Tier 3:** Compare snow before opening vs during lift hours, snow level and wind at peak rates. A GO that rests on lift-hours snow is a storm day: follow `playbook/chase-rules.md`, "Storm days". Check again in the afternoon before settling the destination or skipping; a trip first seen then gets one check.

**First, write down the provisional call** (site, window, verdict, most likely amount) in the storm log, or in `## Notes` if there is no log, *before* opening any short-range product.

**Then read, in this order, within the cap** (about 5 images per look at most):

| Product | Where | What for | Cap per look |
|---|---|---|---|
| RRFS Snow Ensemble plume (6 members, 60 h on 00/06/12/18z) | `plumes` branch `rrfs/<run>/<CODE>.png`; newest run: below | Timing, hourly snow, SLR, wet-bulb line vs the station elevation, member spread | 1 per listed site (2 max) |
| HRRR / HRRR-Snow (48 h on 00/06/12/18z, 18 h otherwise) | weather.utah.edu `t=hrrrext`, `t=hrrrqsf` | Arrival, peak hours and wind for the decisive phase at the resort | 2 frames |
| Deterministic RRFS (84 h) | weather.utah.edu `t=rrfsext` | Tiebreaker only, when HRRR and the RRFS ensemble disagree on timing | 1 frame |

- **HRRR and NBM snow by the hour, as text:** `flow` branch `latest/hours.md`, the Colorado day-trip resorts, Alta and Jackson, this ski day and the next (no image slot used). A frame is then only for wind, arrival or another site. "missing" or "part" is a gap, not a dry spell.
- **Which RRFS run:** each site's newest from `read_parts.py plumes`, "by site", not the newest complete run. The overnight and morning updates have 06z (up about 4 am), the afternoon one 12z (18z comes about 4 pm). Older than ~12 h or missing: open the live page once and say so in data gaps.
- **More sites than plume slots:** give the slots to the site with the nearest decision deadline, then to the one where a check could change the call. Log each deferred site as `deferred` (not `unchanged`), with the reason. In the afternoon start from the morning call: grade only what this read changed.
- **Hours:** use the newest run covering the **relevant phase**, checking its actual last valid hour in UTC: a newer short run can miss tomorrow morning. If coverage ends mid-storm, label the overlap and keep longer guidance for the rest.
- **Never** treat missing hours as zero, compare different accumulation periods, or count an expert's model reference as a direct read. Don't reread an unchanged chart. Stale, unreadable or out of range: record the gap and go on.

#### Weighing it
(`model-trust.md`, "Inside 60 hours".) Timing and amount are separate:
- *Timing* (arrival, peak hours, end, snow-level drop, wind at peak rates): RRFS and HRRR carry substantial weight. If timing moves snow from after opening to before it (or the reverse), change the ski window even when the storm total stays put.
- *Amounts*: move the most likely value, or widen the range, only when the comparison uses the same quantity (water vs water, snow vs snow), a comparable elevation (the plot header has the grid point's; it can sit hundreds of feet off the site) and the same valid hours. Write down the physical reason and what else supports it (HRRR water for the same hours, the Utah ensemble's upper members, NWS, an expert). An outlying RRFS mean alone means a closer look, not a change. **Tomorrow's report** at the five resorts of Tomorrow morning's start: the runs on the page are already in the average and don't move it again; a newer NBM or HRRR run that changes the storm may (the card).
- *Stale anchor*: Utah Snow Ensemble stale or missing: the freshest guidance sets the range, confidence a notch lower; say which stood in.

#### After reading
Record one compact `Short-range trial` entry per look in the storm log (or `## Notes` if no log exists):
- Site, check time MT, product and cycle UTC, valid window MT or gap, what the RRFS ensemble showed (mean and spread for the window, timing of the peak), provisional → final call and what changed or stayed unchanged. Write the numbers into the entry.
- Name the evidence for any revision; one band placement or one large deterministic total isn't enough. Material changes also go in "Moved the call".
- End the entry with one line naming the plumes it read, `runs: rrfs/<YYYYMMDDHH> <CODES>` (add `; ens/<run> <CODES>` for a Utah Snow Ensemble plume opened in an update; no plume read, no `runs:` line).

#### When it falls
At every update, for each Tier 3 candidate day inside 60 h and each resort in play there whose timing this run read hour by hour (the RRFS plume or HRRR), append one row to `live/timing.csv` (hours and columns: its header). NWS or NBM 6 h steps can check a split but can't make one.
1. Read the source's snow in each block, the part of the first one that falls by 5 am (4 pm to 5 am, column `to_report`), and its total over the report mornings of our logged total that holds the day (5 am the day before the first report to 5 am of the last). For the RRFS, take them from the saved chart rows once the run is there (`runs-2026-27` `rrfs/<YYYYMMDD>.csv`, member `mean`, var `snow_utah`, a `verified` status, running total by `valid_utc`; 4 pm = 23Z, 9 am = 16Z, 5 am = 12Z in standard time), else off the plume. HRRR (the hour table in `flow` `latest/hours.md`) only if that page holds every hour of the total and of all three blocks: it starts at 4 pm the day before its first ski day, and has after close for that day only. Else take the RRFS as above; a block that is missing or part is never entered as 0. Hours before the run started come from the previous run. If the run ends before a block does, use a longer one.
2. Factor = our most likely ÷ that total. Multiply all three blocks and `to_report` by it, the parts outside those mornings too, and round to the half inch. If only the 5 am value can't be read, leave `to_report` blank.
3. If the factor is below 0.5 or above 2: use the next hourly source, or write no row. With no logged total for the day, write no row.
4. Move a block (`to_report` with it) off that result only for a named reason (e.g. HRRR brings the burst in three hours later).
5. `basis`: source, run, its three blocks, 4 pm to 5 am part and total, the factor, any reason from step 4.

Two ski days in a row: the first day's after close is the second day's before first chair, same number. When the afternoon update changes the total or the timing, it writes a new row. No hourly read: no row, and no guess from the storm total. Words on first chair and lift hours use the same numbers; on a storm day also split lift hours at noon, in words only. A row a check refuses: add a corrected one.

#### Snow after the lifts close, in words
The page draws it from the timing row. In words only under Next ski day, for a Colorado day-trip resort in play inside 60 h. No new amount is judged; the 6" grade stays on the 24 h.
- Beside that morning's number, the newest timing row's `to_report`: `Winter Park: 6" on Tuesday's report, about 4.5" of it after the lifts close`. As much as the number or more: "all or nearly all of it", no number. No [single-morning number](#single-morning-number): the total and its mornings, then `about 3.5" of it after the lifts close, by Tuesday's report`.
- **Two resorts close on 24 h** (each one's most likely is inside the other's range): name which has more after the lifts close. Information, not a rule for the pick; if either wasn't read, say they can't be compared.
- No timing row, or `to_report` blank: "after the lifts close: timing not read". Overnight, in the morning, or for a day after the next one, there is no Next ski day to say it under: with no row, put "<resort>: timing not read" in Data gaps, one per resort. Never a guess, a 0 or a share.
- Winter Park, Snowmass: say once, "stake cleared at 4 pm, so its morning number may already be mostly or only snow since the close" (`obs.json`).

#### At verification
- Compare the provisional and revised choices, SKIPs too, with observed timing, reported snow, wind and openings. Where logged, set the RRFS ensemble's numbers beside the Utah Snow Ensemble's and ours.
- Record helped / hurt / unchanged / unknown and why. Count unavailable products separately.
- With no storm log: one `Short-range result:` line in that update's `## Notes`. `live/updates/` keeps it, and the entry it grades (`grep -rh "Short-range" live/updates`).
- Draw no conclusion about Tier 1–2 from the sample through Jan 3.

## 2. Think
Follow `playbook/method.md`: big picture, phases, which tools to trust, a range with a most-likely value and confidence, ski quality, then the chase call against the Colorado baseline and the season so far. Apply the [effort ladder](#effort-ladder). Rules are defaults, not vetoes: surface a possibly great storm as a WATCH rather than filter it out.

### Tomorrow morning's start
**Every update, after the branches have built:** `python3 pipeline/three_way.py --write`. It prints one page and logs its own rows; never type them. Card: "Tomorrow morning's number" (`playbook/model-trust.md`).
- **Alta, Jackson, Steamboat, A-Basin and Copper, the next morning's report only:** the most likely starts from the page's **Start from** column, in a `system-day` or one-morning row, as that morning's share of a longer total, and in a row that is [owed](#owed-a-number). Move off it only for a reason the card allows, named in Why. The range: at Steamboat and Copper by "Colorado's ranges come from past storms", elsewhere judged as before.
- **Alta, to April 30** (card: "Alta: the Weather Service in the start"): the column already holds the Weather Service as a fourth voice, and the line under the table gives the start for the report after tomorrow's, NBM averaged with that office. Use it the same way, for that morning's share of a longer total too. Either start at 18" or more: look for a reason to be under it (the card). In Why it is one short clause at most, never a lesson on averages.
- "NO AVERAGE": start that resort from the NBM number shown and name it in Data gaps. Never average by hand or mix runs; a newer run that changes the storm moves our number, not the average (the card).
- In the afternoon start from the new page, not the morning one: it may use a newer run. An afternoon update started after 9 pm runs it without `--write`, so it logs no late rows.
- Every other resort and every later morning (Alta's second one apart): as before.

### The CAIC WRF
Aybars, Dec 27 2026: "I would hope you're still reading the data and commenting on it both for me in the app and internally for yourself as it comes in". Every main update, morning and afternoon too, through Apr 30 2027, runs `python3 pipeline/center_read.py`: the Colorado Avalanche Information Center's 2 km model at the five Colorado mountains for the next three report mornings, beside NBM, HRRR and Utah's RRFS, then how it has done so far. It is the only model this fine past HRRR's 48 h.
- **For him, in Colorado's words:** when it, NBM or HRRR has 3" or more at one of the five on one of those mornings, a sentence or two in [the voice](#the-voice): what it has, whether it backs our number or argues with it, and what I make of that for this setup (which slopes the wind favors, whether its own run before agreed). For tomorrow in the afternoon, under Next ski day; else in Why. Call it "CAIC WRF 2 km" (Aybars, Dec 27: "Label it as the actual model", "And 2km").
- **When the page has a new morning in "How it did":** one sentence there on how it did beside NBM and HRRR, once per storm. One storm is a story, not a verdict: no "better" or "worse" in general, and say how many storms there are so far.
- **For us, in `## Notes`, every update:** `CAIC WRF:` its run, what it has where it matters (or "dry"), what I make of it, and how it did on any new morning. `live/updates/` keeps the lines, and the Feb 10 and Mar 10 looks read them (`grep -rh "CAIC WRF:" live/updates`).
- **It moves no number, range or call yet,** and isn't in tomorrow morning's average: its grade is `research/PLAN.md` §72's.
- **What we expect of it,** to check each storm against (`research/PLAN.md` §72, "What we expect"): about level with HRRR the next morning, most use on the third day out, short on cold light snow and high on warm dense snow; only a guess, best at which neighbor gets more when the flow is weak. Say when a storm goes against that.
- Bear in mind: its point is about 800 ft below Steamboat's summit stake and 500 ft below Copper's; 300 ft below Winter Park's; Snowmass's is read at Aspen Highlands; it never makes snow lighter than 15:1. Not read, or a run over a day old: Data gaps.

### NWS totals
An NWS total over several periods comes only from the grid's 6 h steps, never from adding text periods (they print some steps twice).
- For any stored site and report mornings, before any row exists, out to about 7 days: `python3 pipeline/nws_rows.py --total JHRV 2026-12-25 2026-12-27` (writes nothing). If it refuses, there is no total.
- Late in the day it may add a second line, NOT THE NEWEST GRID, with the newer grid's PARTIAL total: quote the first with its issue time (in Sources), and the partial only as partial.
- A single period may still be quoted as printed.

### Rarity
At WATCH or higher only: how rare the cycle is, by the steps in [`RARITY.md` §6](RARITY.md#6-reading-it-for-a-forecast).

**Hold out for:** a Tier 1–2 trip to Utah or Jackson at WATCH or GO: `python3 pipeline/hold_out.py <the storm's first report morning, YYYY-MM-DD>`.
- **Weigh it when you make the call; never print it**. It says what the forecast should show, not what has to fall, and it hasn't been shown to pay off on real forecasts.
- **Never set our amount against it:** it was made from the ensembles, so ours is only a rough match, and within about 3" don't call the storm above or below it.
- Never a pass mark, and never the point a trip rests on. It moves no call, amount or row.

### Cold and calm
The rule card is "Cold and calm days at Alta" in `playbook/chase-rules.md`. For an Alta/Snowbird storm at WATCH or GO, never Jackson or Colorado: read `flow` `latest/cold_calm.md` for the storm's ski days 5 days away or less that have a yes or a no under cold and calm together.
- **One plain sentence right after the storm's inches in its "Ahead" bullet, before the paragraphs.** Some do: "If the snow shows up, Saturday and Sunday look cold and calm, and days like that have tended to ski better at Alta." None do: "None of Alta's days look cold and calm yet, though most of those still ski well." Some days of the storm more than 5 days away: name the days you speak of, and say the rest are too early: "Thursday and Friday don't look cold and calm, though most days like that still ski well, and it's too early to say for Saturday and Sunday." Never "best", and never more sure for a day 2 or 3 days out: the test was at 4 and 5.
- **Say nothing** for "no snow forecast", MISSING, no file, or a run older than yesterday's.
- **If it disagrees with the snow or wind in our own words** for the same day (we say warm or windy, it says yes), leave its sentence out of the bullet and say in `### Why` which one to go by and why. No percentages, no degrees or knots from the file.
- It moves no call, amount or row. A no is never a point against the trip.
- **Tie-breaker between two Alta chases** (a trial), by the card "Cold and calm as a tie-breaker between Alta chases" in `chase-rules.md`: only when its When holds for the pair. Here read the first three ski days of each storm, days 6 and 7 too. One plain sentence with the word "tie-breaker", in the trip's paragraphs where the other storm comes up: "The two look about the same size, so the tie-breaker goes to this one: it looks colder and calmer, which skied a little better in past winters, though that could be luck." The other storm has no answer yet: "This one looks cold and calm and it's too early to say for the next, so the tie-breaker leans a little to this one, though that could be luck." It is never the point a trip rests on, and never sets Alta against Jackson. No second storm, or no lean: no sentence.

### Lookalikes
(`cases/INDEX.md`.) Only for a region with a storm within ~10 days. Read that region's rows (not the whole file). Match the storm's phases on the left-hand columns: type and flow first, then 700 mb temperature, track, ensemble families, season stage and base (the flow lane gives these for the coming storm).
- 700 mb: use the **700 mb archive** column (model output, not a measurement). At the Colorado pass sites read it as regional (under the model's ground on most days); the case-text 700 T is coarser still.
- Old cases often leave track and families blank; match on what's there and say how close the match is.
- 7–10 days: one line at most ("lookalikes: …, they suggest …"), no case files opened.
- WATCH (4–6 days): open the 1–3 closest case files.
- COMMIT and the day before (1–3 days): match phase by phase on which tool or forecaster was closest.
- They widen the range, name the upside or downside, pick the tool to trust, say how it might ski. The rule cards set the most likely number, unless three or more close lookalikes from different seasons agree on a direction: say so and log it in `live/` like a rule override. Read the **Filed** column: busts and chases are over-sampled.
- No close match: say so and hold confidence a notch lower.

### Past storms like it
Alta only: `flow` `latest/similar.md` finds, for each 00z run, the ten storms since 2004 whose forecast looked most like its four report mornings, and says what they brought and how they skied. The lookalikes above are filed cases picked by hand; these are not, and never count toward "three or more close lookalikes".
- **When:** an open Alta window, or a Tier 1–2 Alta storm at WATCH, whose first snow morning is 4 to 7 days away. **Which list:** of those that say "Counts", the one that covers the most of the storm's first four snow mornings, and at least two of them (the only one, if it has one); a tie: the newest. No such list, MISSING, or no word (worse, ordinary, better): say nothing.
- **New Year's (Dec 31 to Jan 3)** gets it in every main update from the morning one of Dec 27 until we make the call GO or SKIP, always from the 00z 12/27 list, the one that covers all four mornings.
- **What:** one of [the trip's paragraphs](#an-open-trip-told-in-paragraphs) (still five at most), after the wave it is about, in [the voice](#the-voice): how the ten came out, the best and the worst by month and year with their inches, and what that does to how much I like the trip, by the page's word: *better*, a little more; *worse*, a little less; *ordinary*, no more or less. Then a morning they agree on, if any: a good ski day in 2 or fewer of the ten, or 7 or more.
- Only what the page says. Where a storm went, or why it failed, comes from its file in `cases/`, or is left out. Its inches are the ten storms', never a sign of how much we'll get.
- **It moves no inches, row or call.** Where it disagrees with our own words on how the storm will ski, ours stand, and Why says so in a sentence.
- The model, for New Year's. Aybars said yes to this one (where the 2006 low went: NOAA's reanalysis, along 32.5N on Dec 28 to 30, and Colorado's second blizzard of that Christmas), so use it nearly as it is, changing only what our own words have overtaken; for any other storm copy how it talks, not its facts:

> I went looking for the past storms that looked most like this one four days out, and they were all or nothing. The best was January 2023, when Alta got 57" in four mornings and the last three skied well. The worst was the week after Christmas in 2006, when the low dropped to the Mexican border, gave Denver a blizzard instead and left Alta with 4.5". About half of them were worth the trip, which is normal for a storm this size, so they don't make me like it any more or less. What they do agree on is New Year's Eve. It was almost never the day to be there, and the good skiing came on the mornings after.

### The setup
What drives a storm and what it hangs on, read off the maps and not off someone's words about them. `flow` `latest/setup.md`: the trough, any closed low, the jet, the wind, how cold and how deep the moisture, in the European's and the American's own run, every 12 hours to day 7; then where the two part and what moved in a day. What each column is: `pipeline/setup_table.py`.
Aybars, Dec 27 2026: "Yes, for each storm we track", "for Colorado storms too", and "*this* voice is the one that goes beyond regurgitating ensemble numbers".
- **When:** every main update, for each Alta, Jackson or Colorado storm with 6" or more of ours over two report mornings in a row, the first of them 2 to 7 days away: its newest row, or today's draft (over more mornings: the biggest two, by NBM's shares; one morning: with the wetter neighbor). Colorado is one storm and one read, at whichever scored resort has the most; its table is the I-70 divide's. No such storm, no page, or both runs marked OLD: say nothing. One model missing or OLD: use the other, and leave out where they part; a source marked OLD or MISSING on `setup_lows.md` doesn't count.
- **What:** one full telling, the ["hangs on" card](#overall-its-shape) of Overall. What brings the snow; the one thing it hangs on, and what each model does there; what each way would mean for how it skis (light or heavy, wind, which day), read off the runs that go that way and never off the track by itself; what to look for, and by when. The [paragraphs](#an-open-trip-told-in-paragraphs) of a trip it falls in get a sentence or two: which way we lean, and what that means for the trip. Two such storms: the card is about the one the most hangs on, a trip's first; the other's fork is a sentence in its own card. Where it argues with something we said, say so. For example, Colorado on Dec 27 2026 (how it talks, never its facts): "It comes down to which way the low leaves. Most of the American members cut it off over the Texas Panhandle, and one of them even swings the wind over northern Colorado around to the north and east, and on that wind Winter Park has tended to fall short of what was promised. The European leans the other way, out over Nebraska with a real west wind behind it. I wouldn't pick a mountain off either one, and Monday's midday runs are the next real look."
- A time's water is what fell in the 12 hours before it: 5 am holds the night, 5 pm the day.
- **The one thing it hangs on** is the gap in "Where the two part" or "What moved" that would change the skiing most: a warm run beside a cold one first, which told the most on 13 past storms. No gap there: take it from the ensembles or a forecaster, or say it hangs on little. These are two single runs: how likely each way is comes from the ensembles (`fam_total.py`, `trend.md`, and the page below). The trough's place can jump from one trough to the next between two rows, so don't tell its path from it.
- **Which way the low goes:** `flow` `latest/setup_lows.md` counts it over the European and the American members, morning by morning, with the last day's older runs beside it, then four single runs. Speak of a low only when half of one ensemble or more has one on a morning when any of the four models has 0.10" or more at the storm's place (that page's last table): on others it is another storm's. Say in words how many lean each way ("most", "about four in five": in Overall too) and whether the two ensembles agree; a few members' change since the last run is nothing, a third of all its members over two or three runs is worth a sentence (it moved; not where it goes next). **A track names no mountain and no amount, and isn't cold or mild by itself:** tried on 13 past storms, what a track seemed to bring where changed from run to run (`SCAN-NOTES.md`). How cold each run ends is its own column. This holds for every line we write, a state's Why and its words in the overview too, and for one carried over from the last update, ours or a forecaster's. **Never** "over Nebraska and it wraps snow back into Steamboat and Winter Park, across Texas and they get much less": a line like it is carried from one update to the next, and the members didn't bear it out. Say where the low may go, and that it doesn't pick a mountain. `brief_check.py` catches the plain cases only.
- **What the four models drop** may be told as wet or nearly dry at a place, naming the one that stands alone, never as inches or water.
- **An east-side wind** (marked on that page: over Steamboat, the 24 hours to 5 am) on a snowy morning: Winter Park has tended to come in well under what was said, Copper, A-Basin and Highlands likely too. What it does to our number, and when, is the card "East wind: half of the ensembles' number at Winter Park" (`model-trust.md`) by `trend.md`'s line, never this page. In words: where the American average is on the east side, say so; the control is one run of 31, marked alone it is worth a clause, told as "one of the American members", never as most of them. It picks no mountain either: in the easterly storms of March 2024 and March 2026 Winter Park's gauge still caught the most of the three on I-70 (`SCAN-NOTES.md`). Never call an easterly good for them.
- **The setup moves no number,** and doesn't say ours is too high or too low. The east-wind card does that at Winter Park, on its own line. In 21 past winters the jet, the moist wind and the stability didn't tell which storms beat it (`research/backtest.md`, "Does a forecaster's read of the weather setup say when our number will be beaten?"); Colorado hasn't been tested. No inches, range, row or call moves by it.
- In [the voice](#the-voice), with no degrees, knots, miles or "mb": "One model keeps the trough parked off Oregon, and that's what would keep it warm." Models by name, here and in a trip's paragraphs: the ones that part.
- **Then log a guess, out of sight:** one row in `live/setup_reads.csv` (columns and rules: its header) at the first main update with the first of those two mornings 4 to 6 days away (Jackson 4 or 5); in Colorado for the resort with the most. A row for that place (Colorado is one place) whose mornings overlap or touch these is the same storm: write no second one. Never in the words, the message or the app.
- **And a look back, one a storm** (`live/lookbacks.csv`; columns, order and rules: its header). `python3 pipeline/lookbacks.py` prints what is open and what is due. With the words, a `before` row: the one thing it hangs on, which way we lean, the chance; again only when one of them or its mornings change. For each storm due, whatever fell, the morning update writes an `after` row: whether the runs we had already showed it and whether the reasoning held are settled **before any report is opened**, the rest after. Then a sentence or two to him, the first bullet of that state's Why: what we hung it on, which way it went, and whether the runs showed it when we wrote. One storm changes no number, rule or habit.
- **Why a number of ours moved** is kept in the same file, a `move` row (its header, "MOVE ROWS", says which moves need one): written in the commit that moves the number, with the reason as we see it then and how sure we are, "not known" included. After the day's rows: `python3 pipeline/lookbacks.py --moves` names each one owed, and how much of the move is water and how much is snow to water where our rows can tell; look there first. An open trip's words tell the same reason. `lookbacks.py` says when the storm's `after` row is due: right for the right reason, right by luck, or missed, and which part, the measurement included.

### Late lifts at Snowbird
Aybars, Dec 27 2026. Snowbird's lifts only: Alta's, Jackson's and Colorado's have no past record to go by, so say nothing of theirs from this. For an open Alta/Snowbird window, each ski day of it from tomorrow to 3 days away (the morning update: today too) whose own report has **6" or more** as our newest most likely number (a row over several mornings is split by NBM's shares on the day it was logged; for today, Alta's own report). For today and tomorrow, first `python3 pipeline/read_parts.py lifts`: is the wind on top of Snowbird OVER the line that morning?
- **Today or tomorrow, 6" and OVER:** "If you ski Snowbird on Saturday, Mineral Basin and Baldy likely won't open before 11 if the snow comes in, and when Mineral Basin is that late it usually isn't open by 1 either. Peruvian and the Tram are more likely on time than not, and Gadzoom and Gad 2 nearly always are." With the report in, leave out "if the snow comes in".
- **Today or tomorrow, 6" but UNDER, or no wind to read; or 2 or 3 days away:** "If you ski Snowbird on Saturday, Mineral Basin may open late." No hour and no other lift. (In light wind it was late on 6 of 16 such mornings; saying it then is Claude's reading, his to drop.)
- **Anything else** (under 6", 4 or more days away, a day that is over): nothing, and never that the lifts will be on time.
- Once in [the trip's paragraphs](#an-open-trip-told-in-paragraphs), where the wind or closed terrain comes up; days that read the same share one sentence. "Late" is wind or avalanche work, the posts often didn't say which, so don't either. No percentages.
- It moves no call, amount or row, and is never the point a trip rests on. (`research/backtest.md`, "Which lifts open late on a storm day")

### Draft call and live trips
End Think with a draft: each site's most likely and range as they will be logged ([Write step 4](#write-step-4-forecast-log)), and GO, WATCH or SKIP for each window. Write [the paragraphs](#an-open-trip-told-in-paragraphs) for each open Tier 1–2 window now, before any row; if they change your mind, change the draft first. Then, for every Tier 1–2 trip whose first ski day is 3 days away or less, until it ends, ask in each update whether it is a **live trip**:
- **Live:** the draft call is GO or WATCH; or it is SKIP, but the top of the range still reaches the low end of the inches in `chase-rules.md`, "Target conditions for a Tier 1 or 2 trip". **Not live:** any other SKIP, or a window he has ruled out.
- **Which range:** `snow_lo`–`snow_hi` of today's `system` row at the trip's best site for the trip's report mornings (two such rows: the higher top). It holds only snow still to come, from tomorrow's report on; never add what has already fallen.
- **2–3 days out, live:** the avalanche and road lines and, the first time, the blind second forecast.
- **0–1 days out:** the same test on that day's draft. Live: the two lines, but no blind forecast is started this late. Not live: neither line, even if it was live before.

## 3. Write

### The voice
For [an open trip](#an-open-trip-told-in-paragraphs), [Overall](#overall-its-shape), Long range, AI and regular European, and Next 15 days; what each covers is in its own part. Read both models right before you write. Aybars, Dec 26 2026: "V2 was just better overall"; "I like that the v2 is just kind of flowing paragraphs." **Copy how it talks, never its words, numbers or facts.** Where a rule in this file would change how it talks, the models win.
- It tells one story in order, each sentence picking up from the last.
- It takes a side as it goes: "I'm not in love with that first wave", "The one I care about is Saturday."
- Short plain sentences sit among longer ones, and the inches sit inside the story, place by place.
- It says once, at the end, what would change my mind, or what I don't believe.
- No labels, bold, statistics, percentages, ranks or lists of evidence (AI and regular European, and Next 15 days, may give a few numbers or member shares from the models).

**Overall** (December 28's afternoon, told as cards):

> <!-- days: 2026-12-29 to 2026-12-29; show: snow, days -->
> Tuesday is the last quiet day, and Jackson is the place to have it. The sun is out, the wind is light, and Monday's 5" of light snow at Rendezvous Bowl is still soft.
>
> Alta is sunny too, with a little more wind on top. Northern Colorado is mostly groomers on a thin, firm base, and the high cloud makes the light patchy on I-70, so home can wait for the weekend.
>
> <!-- days: 2026-12-30 to 2027-01-01; show: snow, amounts, timing -->
> On Wednesday the pattern opens up. A deep trough, the dip in the jet stream that carries storms, sits off the West Coast and aims river after river of moisture at California. What gets past the Sierra reaches Utah and the Tetons, and it grew this afternoon. I have about 14" at Rendezvous Bowl and 12" at Alta by New Year's morning.
>
> I'm not in love with how it skis. It's mild and windy out of the southwest, with snow levels near 6,000 to 7,000 feet, and it comes in dense at Jackson and heavy at Alta. At Jackson the most falls Wednesday night, which makes Thursday the deep morning there, in flat light. Alta gets more of its share on Thursday, so its deep morning is New Year's Day, and that's when the wind starts to ease.
>
> Colorado mostly watches this one go by to the north.
>
> <!-- days: 2027-01-02 to 2027-01-03; show: snow, amounts, timing -->
> The one I care about lands Saturday, January 2. It's the colder storm, and it falls on top of that dense layer, which is the right order. I have about 13" at Alta by Sunday morning, a bit dense for Alta but a good deal better than what's under it. Jackson only gets the edge, about 5".
>
> It's also Colorado's first real storm of the year, about 11" at Steamboat and 9" at Winter Park by Monday morning. It starts Saturday night and keeps going through Sunday, so Sunday is new snow with cold and wind on top, and Monday is the calm morning after.
>
> <!-- days: 2027-01-02 to 2027-01-03; hangs on; show: models, lows, runs, forecasters -->
> What it hangs on is whether that trough crosses in one piece or pinches off a low to the south. By Saturday evening most of the American runs have closed one off, level with Utah or south of it. About half of the European runs haven't closed one at all yet. The two main runs show it best: the European has its low almost over Alta, and the American has its down near the Grand Canyon.
>
> At Alta the main European run snows right through Saturday night, and the main American one leaves it nearly dry. That dry run is mostly on its own, though. Nearly all the other American runs still bring Alta a real storm, about 15" on average over the two mornings against the European's 21". So I don't doubt the storm, only its size. My 13" sits near the bottom of the pile because I start from Utah's own charts, which count less snow, and because Salt Lake's forecast dropped by a third today.
>
> Salt Lake's forecasters have most of their guidance taking the low across Arizona or southern Utah. In Colorado the two models carry it out over Nebraska or over Kansas, and that doesn't tell me which mountain wins. Tuesday's midday runs are the next real look. If the main American run comes back toward the rest of its own, I'll feel better about Alta.

**What changed** (December 28's: copy its shape, never its facts or links; what it says is [its row](#the-web-apps-overview)'s):

> Evan Thayer, OpenSnow's Utah forecaster ([the post](https://opensnow.com/dailysnow/utah/post/46014)), and Jim Steenburgh, who writes the Wasatch Weather Weenies blog ([the post](https://wasatchweatherweenies.blogspot.com/2026/12/return-of-southern-track-storms.html)), both see a real chance that the January 2 storm slides south of Alta. I kept Alta at 14" because I'd already come down from 16" overnight for the same reason, and the newest NBM run held steady. A stronger NBM run took A-Basin and Copper up an inch. No other snow numbers moved.

**A trip** (any bed and the parking sentence come after it):

> I'd keep New Year's at Alta penciled in, but as a short trip. Drive out New Year's Eve, ski January 1 to 3, and don't worry about missing the front end. It's warm and windy, it'll ski heavy, and the European cut it in half overnight anyway.
>
> What I'd be going for is Sunday. The January 2 storm is colder, just about every model has it, and it lands on top of that dense layer, so you'd be skiing better snow on a 61" base with most of the mountain open. I have 16" at Alta from that one and about 25" for the whole stretch. That's a good storm for Alta, not a rare one, so I wouldn't go just for the total.
>
> What makes me hesitate is home. Colorado gets the same storm, and I have about 12" at Steamboat and 9" at Snowmass. Alta still gets more, but you could ski that without a full day's drive each way, and you'd still have the trip for later.
>
> So I'm waiting on the cold. If Sunday's and Monday's runs still bring it in on time, I'd go. If it slips a day or breaks off to the south, I'd stay home and ski Colorado that weekend.

### Write step 1: the state detail
**`live/states.md`: the one home for each state's number, reasoning, ski quality and sources.** Code splits it at these headings: write them exactly, in this order, and leave out one that isn't due. Our numbers, when each day's snow falls, what fell and how our calls did are drawn from the rows: never write them out. Overnight, write the file anew.

```
# State detail
Written by the overnight, morning and afternoon updates (pipeline/SCAN.md, Write step 1). Reasoning lives here; amounts come from live/forecasts.csv.

## Colorado (YYYY-MM-DD)
### Next ski day (Thu 12/24)
### Ahead
### Avalanche and roads
### Why
### Skiing
### Days
### Sources

## Utah (YYYY-MM-DD)
## Wyoming (YYYY-MM-DD)
## Notes (YYYY-MM-DD)
```

| Under a state | When | What |
|---|---|---|
| Next ski day | Afternoon only | [Its section](#the-afternoon-update) |
| Ahead | A call or a date to plan for | One bullet each, in exactly this shape: `- **Sat 12/26 · Steamboat (Tier 3): WATCH.** ~5" on the summit. Decide Friday.` Dates, a middle dot, place, tier; the call only if there is one (a near Tier 1–2 window [must have one](#write-step-3-open-calls-and-the-decision-log)). After it: why it matters in a few words, with [cold and calm days](#cold-and-calm) at Alta; when we decide; then any `**Question:** …` a public page can hold. Under a Tier 1–2 window still open, its paragraphs. A window that spans two states stands once, under the likelier one, naming both |
| Avalanche and roads | A Tier 3 GO, or a live trip | The `avalanche.py` line as printed; `Roads:` with the time checked ([rules](#at-watch-or-higher)) |
| Why | Always; sits behind a tap | In [its shape](#why-plain-words-few-numbers): what's coming, my call and the reasoning; where I agree or disagree with the experts; confidence, with [what is uncertain in this setup](#warnings); what would change it. Per resort where they differ |
| Skiing | Always | Density, wind, light, terrain open, base; one line on the season so far |
| Days | Always | Two or three sentences on the next seven days: [the best, the one to avoid, why](#days) |
| Sources | Always; behind a tap | **The input numbers' one home.** A bullet per storm: each input's figure over the same mornings, now and at the last update. A storm with an open `live/` log keeps them instead, in a new dated table under that update (never the `(as of logging)` one); the bullet names the file. Then one line: the runs, grids and posts this state rests on, each with its time |

**`## Notes`:** one line each, none left out: `Short-range check:` · [`CAIC WRF:`](#the-caic-wrf) · `Data gaps:` · `Moved the call:` (input → what moved, or "nothing new") · `Did you ski` when due (step 3) · `Inputs as issued:`.
**Data gaps:** from `flow` `manifest.json` (`flow_status` sites_missing; `nbm` status and fetch time), `read_parts.py plumes`, and any stale notice at the top of `alta.md`. For any input older than ~12 h or missing for a site, give its age and the decision it holds back.

#### An open trip, told in paragraphs
At every update, every Tier 1–2 window still open (GO, WATCH, or a heads-up with no call yet; not SKIP or ruled out) is told under its bullet in two to five plain paragraphs in [the voice](#the-voice), about as long as the model. No labels, bold or lists. The bullet itself keeps its bold head, our amounts and, last, `Decide …`; each paragraph is indented two spaces, with an empty line before it:

```
- **Jan 9–11 · Alta (Tier 2): WATCH.** ~14" over the Jan 10 and Jan 11 reports. Decide Wednesday 1/6.

  First paragraph.

  Second paragraph.
```

- **One piece, in this order:** where I stand, what's good, what isn't, what home gets, what would change my mind. The first sentence says where I stand and names the trip by its place or dates, since it may be shown by itself: I'd go, save the trip or, too early for either, keep it penciled in. Early on, say too whether it is worth one of the season's few trips, which a better, smaller storm can be.
- **Weigh both sides honestly with the draft call, before any row is logged.** Either can reopen the draft, up or down: never log a call its own text argues against, and [never bury a maybe-great storm](../playbook/decide.md#5-discretion-check).
- **What's good, look at:** cold, right-side-up snow; how many days ski well, with terrain open and a clearing day; a finale on a deep base; how it stands against this season ([rarity](#rarity)).
- **What isn't, look at:** warm, dense, upside-down or rained-on snow; wind and closed terrain ([Snowbird's late lifts](#late-lifts-at-snowbird)); whether a day later is better; the best other window in the next 15 days, and what a trip used now costs later (`chase-rules.md`, season-level bar); whether we'd list it if it were new today (its first numbers: `live/updates/`).
- **Our number moved, for the trip's storms or the one right before them: say what changed in the weather or the snow,** beside the number. A later start, a front or a band somewhere else, warmer air, less water, denser snow. "The runs trimmed it" is what happened to the models, not a reason. Start with our own rows, then and now: did the water move, or the snow to water? Then the hours: the older runs in `flow` `hours/`, cut where the resort's report closes (`pipeline/obs.json`), since snow after that was never in the number. Then the office's newest discussion beside the one from when the number was higher. The biggest part goes first. Nothing there shows it: say so plainly, and never offer a guess as the cause. The reason stays in the paragraphs, with the first number and today's, until that snow has been reported. Its voice, on made-up numbers: "I'm down to 11" from 15" at the bowl by Friday morning. The band that was going to sit over the Tetons Thursday night now sets up north of them, so it's done by midnight. The runs are also lighter in the afternoon, and I can't tell why."
- Only the points that could change the decision; invent none for balance. Two possible places: the pick gets the argument, the other a sentence.
- **Colorado on the same mornings, for every open Utah or Jackson window.** A real storm at home counts against the trip, by the bar in `chase-rules.md`, "Decision rules": weighed honestly, never a veto, since Alta and Jackson usually still get more. In words alone where we have no number of ours yet. A dry Colorado can count for it.
  - **The paragraphs must name it** when our newest number for a Colorado resort, on report mornings that overlap the trip's (all the days he might ski, the bed's dates included), is most likely 6" or more (Snowmass: 10"), rows for different mornings at one resort added up.
  - **What past winters say, for Alta:** when they name Colorado, Alta's newest number is 12" or more over three mornings of the trip in a row (its biggest three), and the first of those is 3 to 5 days away, one sentence gives the past count. Take that number less Colorado's highest over three mornings: the same ones or, if its storm is later, a day later (a row that covers more or fewer is split by NBM's shares). **6" or more above:** Alta got at least 6" more about seven times in ten, Colorado got more one in seven. **0 to 6" above:** a little over half, and about one in four; with Colorado a day later, four in ten, and one in three. **Below:** three in ten, and half. It says how it went, never which to pick, and moves no number, row or call.
- **Here and in [Overall](#overall-its-shape):**
  - **Look it up first:** a "deepest", "most", "only" or "busiest", or a day named for wind or snow, is checked against `live/reported.csv` or the state's detail before it is written. Not there: leave it out.
  - **A day of snow is named one way, and the words say which:** the report it is on ("on Sunday's report", "by Sunday morning") or when it falls ("falls Saturday night").
  - **Our own inches for another place** come with the open trip's place too, same storm against same storm.
  - **Aspen:** words about skiing name Highlands. Snowmass is the graded number, and an amount alone can stay there.
  - No [generic warnings](#warnings), no road advice.
- **The last paragraph, in the same talk:** any bed to hold, then, for every open Utah window, a heads-up included, parking: one sentence by `playbook/chase-rules.md`, "Utah parking", for the resort we'd ski (Alta, unless we say why not). For Jan 15–18: "Alta needs a [parking reservation](https://reserve.altaparking.com) all four days, so look now and again when more go on sale Sunday, January 10, at 3 pm; you get the money back if you cancel before 8 am on the day you'd park." A second only for Solitude or Brighton as a named ski day or fallback, or to say why a paid spot at Snowbird is worth it that day. Once he says he has it, only when to cancel by.
  - **The window becomes a SKIP, is ruled out, moves, or goes elsewhere:** in that update, the last sentence there and one in the message: "If you booked Alta parking for those days, cancel it before 8 am on each one, since a no-show can cost $100." Another resort: its own time, from the table.

#### The second opinion
"Is this actually good? Have I just convinced myself?" Aybars, Dec 28 2026: "Yes, on each longer trip I'm weighing." A fresh reader answers it, by [`SECOND-OPINION.md`](SECOND-OPINION.md), its whole brief.
- **Which trips:** every Tier 1–2 window that has been a WATCH, a GO or a heads-up, until he settles it himself, **whatever our call: a SKIP doesn't end it.** Aybars, Dec 28 2026: "if I'm even considering a trip, then this second opinion should be active." `python3 pipeline/considering.py` (in the kit's `start`) prints each that has been a WATCH or GO, and what he said (a heads-up has no row there: he is asked once it is a WATCH). He hasn't said: take it as yes. He said no, or rules the window out: none, until he says otherwise.
- **Asking him** is the daytime short updates' job ([`SCAN-SHORT.md`](SCAN-SHORT.md), steps 5 and 6), once when a window first is a WATCH or GO and once more near it; a main update never asks. Whoever hears his answer, any time, logs it: `python3 pipeline/considering.py --log yes --days <first ski day>..<last> --who solo`. **Solo is Tier 2, with company Tier 1:** a window under the other tier gets its bullet, its notice and bar (`ROADMAP.md`) and a new `call` row by his answer, and a second look at the opinion, which was written for another trip.
- **When:** at the first main update with the day to decide 3 days away or less (none said: the first ski day 5 days away or less). **A second look** once, at the last main update before he has to decide, if the first is from an earlier day and newer runs are in; sooner if our amount for the trip has moved by a third, our call has changed, or something it said has to go right has failed. Nothing of that: no new one, it still stands. The day to decide has passed and he hasn't settled it: still due under a GO or WATCH, up to the day before the first ski day; under a SKIP no longer.
- **The test it named** (`turns_if` in its row; `lookbacks.py`, in the kit's `start`, prints it as `TEST` while he still has to decide; no second opinion under the trip any more, nothing to do). Its run is in: hold the number against it, once, yourself. Our early read counts as the European's run: its change, times the inches the test starts from.
  - **It came in, on the side that would turn it:** a second look is due in this update, whatever the lines above say, also when his hour passes while it is written (then `decide_by` by the file's header).
  - **It didn't:** no agent. One sentence replaces the one that names the test: "The midday European came in at 13 inches, short of the 15 that would turn me, so this stands." "So this stands" marks it as read.
  - **Not in, or it can't be read as that number:** nothing; the next update looks. No longer possible before he decides: the same sentence, saying so.
  - **At most three opinions a trip from the updates,** the first included (his own asks don't count; `lookbacks.py` counts them). After the third, the sentence alone, either way: "..., past the 15 that would turn me; I haven't looked again, so this stands."
- **How:** once our paragraphs and draft amounts are written, a separate agent (the Agent tool, on your model). Give it the path of its brief, what that brief says it is given (solo or with company, by the tier; his wishes copied from the trip's `live/` file; the amounts you are about to log, with those of the last days), and how to read the branches; for a second look, the last one's row and words too, and the test that came in with its number. Never our call, our paragraphs or which way he leans. No agent can be started: write none, and say so in Data gaps.
- **Where:** under the trip's own paragraphs, indented like them and not counted among them (a SKIP has none: straight under its bullet), opening `**Second opinion: good, not a trip.**` (its answer, word for word) and then its text. Check each number and day in it against the page it came from; a wrong one is mended in as few words as it takes, and named in Notes. Its view is never softened, nor bent toward ours.
- **It moves no inches, row or call.** Something true we had missed: reopen the draft, as for any source. Where we still differ, both stand; ours says nothing of it. A new one, or one whose answer changed, gets a sentence in [the message](#write-step-8-final-message).
- **Afterward** its words stay as they are, whatever moves: only a second look replaces them, or the one sentence on its test. Out they go when the window is ruled out, he has settled it either way, or it is a SKIP and the day to decide has passed.
- **Log it** each time: one `trip` row in `live/lookbacks.csv` (its header), its test and hour from CHANGES MY MIND, in the same commit, for the pick alone where two places are open. The morning update after the last ski day grades it once, whether he went or not, [as for a storm](#the-setup). In public view: the hour he decides by, never why.

#### Why: plain words, few numbers
The page already draws every model's amounts.
- **A bullet per point, opening with the point itself in bold plain words:** "**I'm staying at 5" for Steamboat.**", not "**Steamboat, Friday night:**". Then why, in one to four short sentences.
- **About three numbers a bullet at most,** ours included (days and dates don't count): the ones the reasoning turns on. For the rest say who is higher, lower or moved, and which I trust and why.
- **No codes or shorthand:** no "raw grid", "700 mb", "signal rose 15 points", "n = 3" or issue times. Say "cold wind from the west-northwest", "more of the models' members have it"; a run, where it matters, as "the 12z 12/24 run".
- **No input or reason is left out,** only its figures: they go in Sources. A quiet state gets the same shape.

#### Inputs as issued
Once a day, in the first update (overnight), after the day's rows: `python3 pipeline/issue_record.py`. Paste the line it prints in `## Notes` and commit the `live/briefs/<date>.inputs.json` it writes. It fails: write the line by hand from the manifests and say so in Data gaps. Never rerun it: that day's rows are held against it.

#### Nothing personal
The app and this repo are public. No file a run writes (words, `live/` logs, season note, row notes, commit message) names a companion: say "with company". No confirmation number or payment detail either. **Lodging is welcome:** with a trip in play, holds, booking dates and cancellation deadlines go in the words, under Ahead.

#### Warnings
For every word he reads, the overview and the early check's message too. Keep a warning or an uncertainty only if it is **specific to this situation** and **not common knowledge** for an experienced skier, storm chaser and weather enthusiast without formal training. Then name what is uncertain in this setup and what will settle it, and when. Never a generic line: models can't be trusted this far out, there is always uncertainty, an open road can close. Nothing specific: say nothing.

#### Light or dense
For every word on how snow still to fall will ski at Alta/Snowbird or Jackson, the second opinion's too. The app prints a snow ratio and a word beside ours, so ours come from the same place: the `SNOW WORDS` line of `fam_total.py`, morning by morning and for the storm.
- **The word is the line's,** and its end says where each begins: heavy, dense, medium, light, blower. Medium may go unsaid, or as its ratio ("about 13 to 1", Alta's usual). "Dense first, better on top" needs the two mornings' ratios to say so.
- **Cold isn't light.** Cold air, a falling snow level or the ratio in `alta.md` (Utah's own, without our correction for Alta) never makes the word. "Colder" is always free to say, "lighter than what's under it" when the line bears it out. A ratio we give for a morning is this line's.
- A small amount is "a little snow", never "light snow". No ratio for a morning: say cold or mild, and none of these words.
- Words only: no inches, range, row or call moves by it. Snow already down, and Colorado, are not covered.

#### Rules for the writing
For the state detail, but not an open trip's paragraphs, which go by [the voice](#the-voice); the overview has its own rules below.
- **Every number has a source and a time window:** whose it is, and from when to when. An NWS total over several periods follows [§2's rule](#nws-totals).
- **Reported snow = what the resort reports**, never an expert's recap or SNOTEL.
- **Name a source** when it matters (they disagree, one is notable, they all agree), not after every number. Plain words for models ("the European ensemble"), no codes; always "NBM", never "the Blend".
- **Our snow amounts:** at most the row's most likely and its mornings; the page draws the rest. Give a range only when it is the point, never alone for a 6"+ total first due 4 to 9 days out.
- **A model run goes by its z start and date** ("12z 12/24", the date in UTC), never "this morning's run" or "the 5 pm run". The times a forecast is for stay Mountain.
- **Days by name**, never "today" or "tomorrow" alone: the words stay up overnight.
- **Our number above NBM the day before:** name the evidence for it (`model-trust.md`, "NBM calling 6""). At the five resorts of Tomorrow morning's start, our number off the average, up or down: name it.
- **Length:** whatever the day needs. **A quiet day is not a short one:** the setup, the long range and every state's parts are still written.
- **Questions:** at most one or two a day. One about company says "with company", never a name. One asked on two days with no answer is not asked again: state the default you assume, in the place the question went. **Asked before?** `grep -rlsi "<its key words>" live/updates live/briefs`. One date, one ask. "Did you ski" keeps its own rule (step 3).
- **Tier 1–2 items: my own call before any question** (where I stand). Say "this is the trip" only when the setup earns it.
- **How rare** (a storm worth talking about): the marks it reaches, then what that means for this season so far and what is left of it.

#### Days
The page gives each day a word by code (great, good, OK, rough), new snow included. Say only what it can't, in two or three sentences on the **next seven days, days 4 to 7 included** and named: which day is best, which to avoid, and why (new snow and whether it's heavy, sun, likely flat light, wind, cold). A ski-day read, not a chase call.
- **A powder day isn't one to avoid for flat light, wind or cold alone.** From about 6" new, say what to ski instead: the trees by name, from the page's own line or `playbook/sites/`. Avoid it when several stack up, when gusts of 45+ will likely hold the lifts, in rain, or when the snow is heavy and wind-packed. With 2 or 3", flat light and wind count in full.
- A best day that isn't the page's best word needs its reason (thin base, terrain still shut, crowds).
- From the saved NWS page (`latest/nws.md`), then its text periods; those carry no gusts, so a best day there gives NBM's (`latest/nbm.md`, Max gust, in that day's own row, as the page's header says; never move it) or says "wind not checked".
- Colorado's is for the resorts its section names; with none, Winter Park for I-70, plus any place that clearly differs.

#### The web app's overview
`live/overview.md`, after the state detail, for a casual reader. It makes no call or snow number of its own: every claim is in `live/states.md` or a source the table names for its section. Long range may also reason, worded as ours ("my read is …"), with no amount. Headings, in this order. **Every update dates every section of this file and of `live/states.md` with its own label, a re-read section left unchanged too:** `(YYYY-MM-DD)` overnight, `(YYYY-MM-DD, morning)`, `(YYYY-MM-DD, afternoon)`. The page hides one with an older date. Only the AI and 15-day sections keep their run headings, and the 15-day one the date it was written (below):

| Section | Words, at most | From | What it says |
|---|---|---|---|
| `## What changed (YYYY-MM-DD)` | 80, two to four plain sentences | This update against the last; for a post, its `url` in `live/experts.csv` | **Why** things moved, like [the model](#the-voice). A view shifted and our number didn't: say it held, and why. A forecaster by name, with who that is and a link to the post, never "both Utah forecasters". Last, when it's true: "No other snow numbers moved." That follows a reason; "No call changed" alone is no What changed. The page lists every number and call that moved right below, so name only the ones whose reason you give; do name a best day newly named or withdrawn inside a call that stands, which that list leaves out |
| `## Headline (YYYY-MM-DD)` | A title of 25 to 45 characters (60 at most), then one sentence, two at most, 30 words in all | Think; for the rest of the West, WPC (`QPFHSD` to day 3, then `PMDEPD`) and CPC (`PMDMRD`) | [Below](#headline-its-shape) |
| `## Overall (YYYY-MM-DD)` | 650 (aim for 400 to 550; a quiet week 200 to 300) | The three states; `live/reported.csv`; `story_charts.py` (in the kit) | The whole story, told once, as cards (three to five; a quiet week one or two), in [its shape](#overall-its-shape) |
| `## Long range (YYYY-MM-DD)` | 240 (aim for 200) | WPC, CPC (6–10 and 8–14 day), the experts read; `compare.json` (below; `west` is the whole West, to day 15); `flow` `trend.md` (our places only, to day 10) | About 1 to 2+ weeks out, in the shape below |
| `## Colorado (…)`, `## Utah (…)`, `## Wyoming (…)` | 60 each | The state's detail, that state's experts | A [standing](#standings-for-the-states) in bold, then two or three sentences: the next snow, what comes after, the catch |
| `## AI and regular European (YYYY-MM-DD, run <run>)`, at every update; **never ", morning" or ", afternoon"**, or the page drops it | 240 | `compare.json` | Below |
| `## Next 15 days (YYYY-MM-DD, run <run>)`, at every update; **never ", morning" or ", afternoon"** | 200 (aim for 150) | `app_radar.py` on the page's own numbers (below); the state detail; `trend.md` | Our read of the 15-day snow chart at Alta/Snowbird and Jackson, right above it |

**Long range, its shape.** Three to five paragraphs in [the voice](#the-voice). The first sentence says how good the pattern is for the West, never an answer ("Yes, …"). Then, in order:
1. Where the snow goes: the whole West first, and how strong the storms are (California, the Northwest, British Columbia, the interior, as far as the sources say), then our three states; who is left out.
2. Why: where the trough, the ridge and the jet are, where the moisture comes from, how cold the air is.
3. What I trust and what I don't: do the models agree with each other, yesterday (`trend.md`'s Δ columns) and the forecasters? What changed since yesterday's section?
4. One or two things that would change it, either way, and about when we will know.

**Past day 15,** only when it adds something, never a daily line. The one signal that leaned at our places is El Niño: a drier I-70 divide and Steamboat from mid-December through February, gone on the divide by March. A lean, not proven; this winter's El Niño is one of the strongest since 1950. Never give the PDO, NAO, PNA, MJO, polar vortex or a stratospheric warming as a reason for more or less snow at our places more than two weeks out. Inside the models' 15 days, the ridge or trough they put over the West (the PNA) is fair to cite.

**AI and regular European:** two to four paragraphs in [the voice](#the-voice): what the AI ensemble does differently and if yesterday's difference held, what each would mean for our places (a guess; say so), and how much weight it gets in this setup, never how such models do in general. Source: `git show origin/site:data/compare.json` (its `run`; per day, at the Mountain hour in `day`, the only time to write (`t` is UTC: 00Z is 5 pm the day *before*): `match` of the two patterns, `west` heights vs normal in meters and `low` longitude of the trough as [regular, AI], `clear` when the gap is real, `wet` % of members with 0.2"+ of water in the 24 hours before at Alta, Jackson and Winter Park). No branch or a run over 36 h old: leave the section out.

**Next 15 days**. The chart below it has every number, so interpret, don't recite. `git show origin/site:data/radar.json > /tmp/radar.json`, then `python3 pipeline/app_radar.py /tmp/radar.json`: it prints the run for the heading and every number you need. Two to five paragraphs in [the voice](#the-voice), in this order; leave out a point with nothing specific to say:
1. What the 15 days bring each place, against a normal 15: which storm matters, which place it favors. Late snow every ensemble spreads thin over many days is a wet pattern, not a storm: say so.
2. Which way each ensemble moved for the same days, and whether the storm's day held. With one run held, use `trend.md`'s Δ columns and say so.
3. What moves my confidence in this setup: ensembles apart on a day, members split into two camps (only where the command says "a split"), the deterministic run away from its own ensemble, mild air that makes the ratio matter.
4. What the chart shows and I don't believe, and why: one wild member, one model alone on a day, a dry deterministic run after a day most members have snow.

**Past day 8** (six winters): through day 13 the averages ran neither high nor low, so take no extra off for distance, but single storms missed widely: an average is not a likely amount. A big storm (18"+ in three days at Alta, 12"+ at Jackson; the command prints the share) that 25% or more of the members have came about as often as they said: twice the usual rate at Alta, about half again at Jackson. Jackson's numbers run about a fifth high in mild storms (about 12:1 or denser) and a fifth low in cold ones (about 14:1 or lighter).
Past 60% of members, say about even odds, not likely or near certain: 18" of measured snow at Alta's stake then came about half the time. (The test turned water to snow at 13.5 to 1; the command uses each day's own ratio, so its share reads higher in light snow.) One-day shares of 3"+ held up to about 6 in 10 at Alta and 4 in 10 at Jackson, and ran high above that. Name a day only where the command says it stands out, and as the likeliest day, never "solid": it was the snowiest of days 9 to 13 about 3 times in 10, it or a day beside it about half the time (4 in 10 and 6 in 10 when that day averages 7"+).
Otherwise give a stretch ("around New Year's"). Days 14 and 15, and the AI ensemble alone that far out, are untested: rest nothing on either.

It makes no call and moves no logged number: where it differs from our own number for the same mornings, say which one he should go by and why. It may name models, their runs ("12z 12/24") and a few amounts. Long range points to it rather than say the same. If `radar.json` is missing or the command fails or says no run is shared (name that in Data gaps), or the run is the one the section already names and nothing else moved, leave the section as it is and don't redate it: the page dates it and drops it after two days. A number of ours that it quotes and that has since moved counts as something moved: rewrite it, the same run or not.

**Rules** (every section but the AI and 15-day ones; Overall keeps only those marked †; What changed keeps all but the number limit, and may name a call and the model or run behind a move, never a run-by-run list)
- At most about one number a paragraph (days and dates don't count). No ranges, odds or per-resort lists: the page has those.
- † No GO, WATCH or SKIP and no news about our calls ("No call changed").
- † **Quiet or snowy where?** The paragraph plays beside a map of the whole West for its days, so the words should fit what's on it. Say which region is quiet or snowy, and give the biggest thing elsewhere in the frame a few words: "The Rockies get two quiet days while California's next storm comes ashore." A light habit, not a checklist. `QPFHSD` has the other regions for the next three days, `PMDEPD` after that.
- † Days by name. Past a week, add the date once ("Wednesday, December 30").
- † No run times, member counts, station codes or model names (Long range may say "the European and American models"; Overall may name one that changed the story, and its "hangs on" card names the ones that part).
- Gloss a term once ("a trough, the dip in the jet stream that carries storms") or leave it out.
- Confidence in plain words with its reason: "fairly sure, because every model has it", not "medium confidence". Doubt about how much is not doubt that it snows: a storm every model has is "coming, amount open".
- Say a thing once; a state gets only what is different there.
- A 12z run that is out by the morning update (the American, the HRRR) is the "morning" run in words, never "midday": it starts at 5 am here (6 am from Mar 14).
- A quiet pattern gets the same care: what blocks the storms (ridge or trough), how long, what would break it, how it skis meanwhile.
- † The words are ours: no expert's phrase, quoted or lightly changed ([copyright](#expert-log)). The view is theirs, so name them, here and in a trip's paragraphs, with who they are the first time ("Evan Thayer, OpenSnow's Utah forecaster"): "both Utah forecasters" tells him nothing. Only What changed needs the link.
- Except in Long range, in this order: the claim; why, in one plain sentence; the catch (warm, windy, too far north); what to watch, and when. Short sentences, no hype, no hedge without a reason.

##### Headline, its shape
Home sets the first sentence very large and the rest small under it. Aybars, Dec 28 2026: "Our current headline is three lines", so make it "more descriptive/short".
- **The title:** who gets what, and when, the way a skier would say it aloud. One statement, no full stop, colon or dash inside it, a full stop after it. The next thing worth knowing at our mountains, never the whole West, a list of places or a mood ("A pattern to watch"). No amounts, model names or calls.
- **The sentence under it:** the rest of the West, and what comes after. It doesn't say the title again.

| | Title | Under it |
|---|---|---|
| Two storms coming | Dense snow Wednesday, a colder storm Saturday. | California takes the brunt midweek. Tuesday is the last quiet day in the Rockies. |
| A quiet week | Dry until Sunday, with sun at Jackson. | A ridge holds over the Rockies, and what storms there are go into British Columbia. |
| A big one | The Tetons get the big storm Friday. | It reaches Alta that night, and Colorado only on its last day. |
| Snowing now | Alta's best morning is Thursday. | The snow ends overnight, and the whole West dries out for the weekend. |

##### Overall, its shape
Plain paragraphs in [the voice](#the-voice), no bold, labels or list (the early check's dated first sentence is the only bold allowed: [`SCAN-EARLY.md`](SCAN-EARLY.md), "Write it in two places"), by the rules under "Here and in Overall" in [an open trip](#an-open-trip-told-in-paragraphs). In this order:
1. What has fallen and how it skis (overnight that ends with yesterday's reports: name the day). In the afternoon start from the next ski day instead, and what fell is only what he'd be skiing on.
2. What is happening now, and why.
3. What is coming, storm by storm, and when it dries out.
4. What it hangs on, and when we'll know more. An open trip gets a sentence at most; one already a SKIP or ruled out isn't mentioned.

Inches are our own numbers or snow already fallen; in the "hangs on" card also what a model's runs average at a place, a rounded number or two for our own mornings, with ours beside it; a single run stays in words ("nearly dry").

**Told as cards.** The app shows Overall as a stack of cards, one open at a time, filling the space beside the map, with charts set between its paragraphs. Aybars, Dec 28 2026: "I want more detail for how it plays out", and "I don't want to be just optimizing this for today's forecast, but for all future forecasts". So the storm decides how many cards there are and what is on them:
- **One card a stretch:** the quiet days before, each storm whole (never cut over two cards, or its charts go with only one), the dry-out after. A lone dry day between storms goes with the one before it.
- **Two or three short paragraphs a card,** 30 to 70 words each, a quiet stretch often one. The first says what happens and where; the next ones how it skis, which morning, why, or who is left out. Detail, never padding: a card with nothing more to say is short.
- **The "hangs on" card,** one at most, for the storm [the setup](#the-setup) covers, right after that storm's own card when no later storm has one, else right before it: the page gives it the charts of the next storm told. It says what each model does and where (the European closes the low over Utah, the American lets it pinch off over Arizona), then what those runs do to the snow, then whom we lean toward, why, and when we'll know. A main run that stands apart from its own ensemble is worth saying. When nothing real hangs, no such card.

**The days line** opens each card, right above its first paragraph, and no page shows it: `<!-- days: 2026-12-30 to 2027-01-01; show: snow, amounts, timing -->`. Mountain calendar days, first and last included, when the weather happens and not the report mornings; none more than 15 days away.
- Each line starts the day after the one before it ends: no gap, no overlap. The first may cover days already past.
- The "hangs on" card repeats its storm's days and sits outside that count: `<!-- days: 2027-01-02 to 2027-01-03; hangs on; show: models, lows, runs -->`.
- The card's other paragraphs get no line, or they would become cards of their own.

**`show`** names one map, then one to three charts in the order the paragraphs argue from them: the first chart lands under the first paragraph, the second under the second. Choose what the point rests on, and say in the words what it shows, so that nobody needs the chart to follow the story or the legend to follow the chart. No chart fits: name only the map, and the page picks.

| Map | When the paragraph is about |
|---|---|
| `snow` | Snow crossing the West, or none. The usual one |
| `pattern` | A trough, a ridge, or why it stays dry |
| `models` | The European's and the American's main runs, one above the other: where they part |
| `jet` | Where the jet stream points a storm |
| `moisture` | How far inland an atmospheric river, or any wet stretch, reaches |

| Chart | Shows | Name it when |
|---|---|---|
| `days` | How each mountain skis, up to three days | A quiet stretch: where to be |
| `amounts` | Our number and its range, place by place | A storm with several places in it |
| `timing` | Day and night halves, and light or heavy snow, at the two places that get the most | Which morning, or how it skis |
| `size` | Our number against that mountain's own past | A storm big or small for the place is the point |
| `runs` | Every run of the three ensembles, with our number through them. Alta and Jackson only | How sure we are, or why ours is lower |
| `mornings` | Each model's average, morning by morning. Alta and Jackson only | The models pick different days |
| `lows` | Where each model has the low at the time they part most | On the "hangs on" card, when the fork is the low's place |
| `forecasters` | What the state's forecasters say | One of them parts from us or from the models |

`amounts`, `timing`, `size`, `runs` and `mornings` need a storm with a number of ours. The page draws `lows`, `runs` and `mornings` from the models, and the kit's `story_charts.py` says what they will show, storm by storm, with the days the page counts each storm over: use those days in its days line. A storm it doesn't have, or whose mornings you changed: `python3 pipeline/story_charts.py <first day> <last day>`. Say what it shows in words ("most", "about half"), and where it has nothing to draw, don't name that chart. The [setup](#the-setup) pages count lows by another line and at other hours: whether there is a low to speak of is theirs to say; where each model has it, on this card, is the chart's.

##### Standings for the states
Take the first line whose whole test the state's detail meets, from the top; the last takes what is left. It is about snow at our resorts in the state (Wyoming: Jackson and Targhee) over the 7 days from the ski day the words are for (overnight and morning: that day; afternoon: the next), not about a call. A second line that fits goes in the sentences.

**A storm** is one weather system as the state's detail tells it; report mornings it adds into one total are one storm. Its size: the most likely total at the state's best-placed resort, ours, else NBM's.

| Standing | Only when |
|---|---|
| **In the middle of it** | It snows there on that ski day, in a storm of 6"+ |
| **Wet, but on the warm side** | The next storm of 3"+ is mild by its temperatures or snow level: rain, or snow heavy with warmth, at resort height. A heavy rate, or dense snow on a cold front, doesn't count |
| **In the crosshairs** | A storm of 6"+ is aimed at it, and we don't doubt that it snows (doubt about the amount, or only for the days still to go, doesn't count) |
| **In an active track** | Two or more storms of 3"+ each are aimed at it; one we call a brush isn't |
| **Between storms** | 6"+ fell at one of our resorts in the last 3 days, nothing of 6"+ is due, and we name a storm window within about 10 days that favors this state |
| **On the edge of the track** | A storm of 1"+, but its main part passes to one side, or we or the forecasters doubt that it gets here |
| **A small refresh** | Any other storm of 1"+ |
| **On the dry side** | No storm of 1"+ here, one in another of our states |
| **Quiet** | Everything else |

### Write step 3: open calls and the decision log
**A near trip window needs a call (Tier 1–2).** At every update: a Tier 1 or 2 window that we tell him to hold a bed or dates for, or that has a decide-by date, always carries GO, WATCH or SKIP once its first ski day is 6 days away or less, counted from today. With the call come its `call` row, its `live/` log (WATCH or higher) and its verify line, as below. This rule says a call must be stated, never which one.
- **More than 6 days away:** a heads-up needs no call.
- **"(Tier 1 heads-up)"** is a label, not a call. It may stay; the call goes after the colon.
- **Two states:** one bullet with one call, and a `call` row, log and verify line for each state it names. When he or we pick one, or drop one, the same commit gives the state left out its own `call` row for the same days, the note naming the pick: SKIP at the same tier, unless its own call still stands (then it gets its own bullet). Its log records that and closes at its verification, on its verify line, as after any SKIP.
- **A window he has ruled out** needs none. If it is still listed, say "ruled out", with no bed to hold and no decide-by date.

**A storm reaching WATCH, or a change to an open call:** open or update its `live/<region>-<date>.md` from `live/_template.md` before the storm. An update's heading there ends with the call: `(…; WATCH low unchanged)` or `(…; WATCH to SKIP)`.

**Verify line.** Whenever you open a `live/` call or name a GO or WATCH day, add or update the file's single line under "Dated" in `TODO.md` so it matches the latest call: ``**<Day Mon DD>:** verify `live/<file>` (<report mornings>; fallback <the day after>)``, dated the morning after the last named report morning (not `storm_window`, which may be storm days), once that morning's reports are in.

**Decision log (`live/decisions.csv`).** Whenever an update or a chat first states, or changes, a GO, WATCH or SKIP for a region with a ski day or window (a change: call, tier, pick, best day or window, or a named alternative added or dropped on purpose), append a `call` row in the same commit, before the ski day (days a moved window drops get their own row too: SKIP, unless their call still stands); `issued` and `time` come from `TZ=America/Denver date '+%F %H:%M'`, never an estimate.
- **A chat that couldn't push** leaves one `Decision log row:` line per row due, for calls and for his answers (format: `PROJECT_INSTRUCTIONS.md`). Append each one found in the project memory file as it stands (but cut from its note anything a public page can't hold), with the chat's own `issued` and `time`, and add `; row added <HH:MM> MT` to its note (from `date`; with the day if it isn't the chat's). Skip a line only if a row already there equals it in every column but `note`.
- A row past the region's cutoff is still written: the scorer shows it, ungraded.

**"Did you ski" line.** From the day after a GO or WATCH final call's asked-about day, until he answers or it was asked on two days (the same [`grep`](#rules-for-the-writing)), each morning update carries one line in `## Notes` and the message (one of the day's questions): "Did you ski <day> (<call>, <site>)? Where, and worth it 1–5? Any other ski days since the last ask?"
- When yesterday, or a day since the last ask, was a verified 6"+ Colorado morning at a scored stake with no Colorado GO or WATCH, that line's last question names it too ("… including <day>, <n>" at <resort>?"): still one line.
- Thursday's update asks the last question alone if nothing was asked that week.
- The session that gets his reply (a chat, or the next scan reading it) appends one `did` row per day; a chat that can't push leaves a line per day, as above. No reply, no row.

#### Spot-check
In the call that appends the **last** of today's `live/reported.csv` rows, run `python3 pipeline/score_forecasts.py --spot-check` (prints today's drawn rows) and `grep -A20 "^  Spot-check of" pipeline/score_forecasts.py`; check each on its second page and append the result to `live/reported_check.csv`; a mismatch also gets an `IMPROVE.md` item that day.

### Write step 4: forecast log
**`live/forecasts.csv`, append only.** One row per site per storm window you gave an amount for today, or that is [owed a number](#owed-a-number), whatever the amount or call, Tier 3 included. Dry days need no row. Repeat it on later days.
- **Window** (`start`..`end`) = the days the snow falls, calendar days MT: the day before the first report morning to the day before the last. `end` is always that day. `start` is never before tomorrow, except when only tomorrow's report is left: then both are today, and the water is all of today's, with what has already fallen. The report mornings go in `snow_from`..`snow_to`. Example, issued Tue 12/22, Steamboat: `start`..`end` 2026-12-25..2026-12-26, `snow_from`..`snow_to` 2026-12-26..2026-12-27 (the Sat and Sun reports); for the Wed and Thu reports, 23..23; for Wed's alone, 22..22. The rows below with their own rule for `start`..`end` keep it.
  **A window can grow, never shrink:** while all its report mornings are still ahead, every later row for that storm holds them all, one that looks dry now too (0" in the total). Otherwise the scorer grades the older, wider row.
- **Water** in inches at the site's SNOTEL over `start`..`end` (low–high ≈ 10th–90th percentile), the second measure; `conf` = the confidence you stated.
- **Snow (the primary score):** `snow_ml` and `snow_lo`–`snow_hi` (≈10th–90th) are inches in the resort's own report at the site's primary resort (`pipeline/obs.json` "reports"), summed over the report mornings `snow_from`..`snow_to`: the same number and mornings the words give him ("Wednesday morning, Steamboat 3–8, most likely 5" → 5, 3, 8, Wed, Wed). Forecast that stake (Jackson: Rendezvous Bowl; Steamboat: the summit stake), not a summit grid point. A 6"+ total whose first report morning is 4 to 9 days after today starts its range at `python3 pipeline/band_score.py --range <most likely> <days to snow_from>` (`playbook/model-trust.md`, "Ranges widen with distance"). Steamboat, Winter Park, Copper, A-Basin and Snowmass: add `--at <site code> <report mornings>` for a total of 2 or 3 mornings first due 3 to 8 days out, 3 to 24", and, but for A-Basin, for tomorrow's report by itself ("Colorado's ranges come from past storms"). What is left of a falling storm keeps the range `rest_of_storm.py` prints. Say so in `note` if you move an end.
- **Water at the stake:** where the scored stake has `"water": true` in `obs.json` "reports" (Jackson's Rendezvous Bowl), also give `pw_ml` and `pw_lo`–`pw_hi`: the water at that stake for the same report mornings, i.e. the water the snow number was built from. On the scorecard's water error and snow ratios alone, never say which of the two caused a miss.
- **Labels:** end every row with `method` = the current version in [Method version](#method-version) and `writer` = `<model>/<run>` (same section), e.g. `…,2026-12-22,2026-12-23,,,,m28,fable-5.2/scan`: a row with no plot water keeps its three empty `pw` fields so the labels land in the last two columns.

#### Owed a number
3"+ for a storm in NBM, the NWS or either ensemble family: that resort gets our own number and a row, a SKIP or a brush-by too. What counts: `pipeline/owed.py`, header.
- **Before the rows are written, at every update** (not one [started after 9 pm](#late-missed-twice-or-refused), which writes none): `python3 pipeline/owed.py` (`--targhee` once a Jackson trip is planned). Log a row for each resort under "OWED"; commit the `live/owed.json` it writes.
- The number is judged like any other. The source's total is not a starting point: 0–2" is a fine answer.
- One window per storm: widen the row you would log, not a second row beside it, and only until it holds the source's wettest morning and half its total. Like any window it then [never shrinks](#write-step-4-forecast-log). A storm already falling is the next section's.
- "UNKNOWN": look for 3"+ in what you read some other way (`nbm.md`, `nws.md`, the plume image). It shows, or you can't tell: log a row. "Not owed, for you to judge": a row if you see one storm there. "Not read": a data gap, no row.
- The words needn't name these resorts.

#### The rest of a falling storm
A storm's number is fixed once its first report morning comes, and stays the graded one. From then until its last, at the morning and afternoon updates, log what is **left** as a row of its own; the app shows it on the storm's card as "still to come". Card: "The rest of a falling storm" (`playbook/model-trust.md`).
- **After today's resort reports and `three_way.py --write`, before the rows:** `python3 pipeline/rest_of_storm.py` (writes nothing). For each storm it lists, one `system` row with the `snow_from` and `snow_to` it prints; `start`..`end` by the [Window](#write-step-4-forecast-log) rule as for any row. 0" is a fine answer and still gets its row, or the app goes back to the old total.
- Start the most likely and the range where it prints them, never from the call less the reports. Move them only for a named reason (a newer run, the NWS or an expert, what the gauges show), said in Why. REFUSED: read the amount yourself and name the gap in Data gaps.
- **The storm now lasts longer:** run `snow_to` on to its new last morning, and give the added mornings a second row of their own, which is what grades them. Log that row first, above the longer one, or `brief_check.py` reports a MISS.
- In words: what is reported, then what is still to come ("14" so far and about 3" more by Sunday morning"). Never the old total as if it still stood.

#### Single-morning number
When a Tier 3 GO or WATCH (any update) names one best ski day D, 1 to 3 days after today, each resort the call names (`site` and `alt_sites` in `live/decisions.csv`) also gets a row for the report of morning D alone, the number the 6" grade reads.
- `source` = `system-day`, `start` = `end` = `snow_from` = `snow_to` = D; `snow_ml`, `snow_lo`, `snow_hi` set like any amount (tomorrow's report in Colorado, but for A-Basin's: the range by "Colorado's ranges come from past storms", `playbook/model-trust.md`); water and `pw` blank; `method` and `writer` as above.
- Its most likely can't exceed that of a total holding the same morning. If our window is that one morning already, the `system` row is this number: no second row.
- In words, not logged: a real share of that report falling in D−1's lift hours ("may count" where `obs.json` calls its hours unconfirmed), and snow while the lifts run on D, with its source, when a short-range read exists.

#### Expert rows
When an expert gives a number for a scored site's own stake and for report mornings a `system` row of ours covers (never for a `system-day` row's one morning), all after today (first morning tomorrow or later), add a row with the same `site`, `snow_from`..`snow_to`, `snow_ml` and `snow_lo`–`snow_hi`; water and `conf` blank; `start`..`end` = `snow_from`..`snow_to`; `method` and `writer` optional. `source`:
- `opensnow`: the Daily Snow author's stated range for that resort (author in `note`).
- `nws`: the NWS grid's own 6 h snow steps over the same mornings, made only by code: after the day's own rows are appended and before `issue_record.py`, run `python3 pipeline/nws_rows.py --write`. It appends one row per site and window we called today, the most likely only. For a window it refuses, no row; copy its "no nws row, …" line into data gaps. Never add up the text periods.
- `steenburgh`: his Alta-Collins numbers (CLN only).
- `linden`: Seth's numbers, only when he names a scored resort or its stake.
- `opensnow-model`: OpenSnow's per-resort numbers (its model, not a forecaster). One row per resort page read (no call of ours needed), for report mornings issued+1..issued+5, made only by code: save the `snow-summary` page's "Daily Forecast" table (five days from today; the script reads only each day's name and number, each `19 °F 16:1` line and the snow line under it) and append the row that `python3 pipeline/opensnow_row.py <site code> < table.txt` prints, unchanged. If it refuses, no row; say so in data gaps. Never the "Next 1-5 Days" total. Quote no `opensnow-model` score before the first scorecard reading.

Log it as stated: the middle of a range is `snow_ml` only when no most-likely is given; a zone-wide number or a different window gets no row. One row per source, site and window on each issue day. The `opensnow`, `steenburgh` and `linden` rows are copied from that day's expert-log rows that meet this rule (the discussions' numbers are zone-wide and stay in the log only).

**Feedback.** When our most likely sits outside the expert's range, or differs from their middle by more than a third, Why says so in one line. The monthly playbook review updates "Calibration so far" on each expert's `playbook/forecasters/` card from their scores.

### Write step 5: Thursdays, the weekly season note
`live/season-*.md`, from reads this scan already made:
- Rewrite **Standing** (base and % open from today's snow-report pages; a cell with no value today keeps its old one and date) and **The bar right now**.
- Add the week's storms with their `live/` file or day; update Chases used, Watching, the "Last updated / Next" line and one Weekly log line.
- Availability lines change only on a newer ruling in `DECISIONS.md` (`--find` each of trip, window, away, travel); what you write holds nothing a public page can't. One page. Missed on Thursday: the next morning update does it.

### Write step 6: system problems
A source that keeps failing, a useless input, an inconsistency, a missing verification: one item in `IMPROVE.md`. Most days: none.

### Write step 7: check, save, then commit
With every row and word written, in this order:
1. `python3 pipeline/day_split.py`: the days and nights each of our totals falls in, as the app's boxes will show them. Make every share of a storm total in both word files ("about half", "most of it", an amount for one day) agree with it, and name that share by when the snow falls ("Sunday during the day"); report mornings stay the way to name a window. For a storm under way it splits our number [still to come](#the-rest-of-a-falling-storm); with no such row, the line below gives what is left of our total, as the app boxes it: words about what is still to fall agree with that. A reason to expect other timing goes in Why. The first chair and lift-hours blocks stay with [When it falls](#when-it-falls).
2. Look yourself: every section dated for this update; every state has Why, Skiing, Days and Sources.
3. `python3 pipeline/save_update.py`, then `python3 pipeline/brief_check.py --issued <today>` (morning: add `--morning`; afternoon: `--afternoon`). After a fix or any later edit, both again, in that order.
   - The save prints the split it kept: where a line differs from item 1's, fix the words.
   - The check reads `live/states.md`, `live/overview.md`, the rows and the saved update. Fix each MISS there; one you can't fix is named in Data gaps. Each CHECK BY HAND is fixed the same way, or answered in Data gaps, before the push. None of it holds an update back.
4. **Pre-push check**, last before every push: `python3 pipeline/preflight.py`. Fix each line it names and run it again (words or rows changed: from item 1); one you can't fix, or the script stopping, goes in Data gaps, and you push all the same.
5. One commit with the rows, `live/owed.json`, both word files, the `live/updates/` file `save_update.py` named and the `.inputs.json` (`Update YYYY-MM-DD overnight`, `… morning` or `… afternoon`). Push to `main`; [refused](#late-missed-twice-or-refused).

### Write step 8: final message
His phone shows the first line. In this order:
1. A GO or a new WATCH, if there is one: call, place, day. Then what changed, in one sentence with no link (morning: [its own](#the-morning-update)).
2. The Headline (afternoon: the Next ski day's first sentence for each state that has one).
3. Any question and the "Did you ski" line. With a Tier 1 or 2 trip in play, here and under Ahead, say whether now is a sensible time to hold a bed that cancels free, how he travels (`chase-rules.md`), and what the cancellation deadline would force. The [parking sentence](#an-open-trip-told-in-paragraphs) too. **In the morning update of a Sunday whose 3 pm release covers Alta days** of an open window, or of a Utah trip in the season note (storm or not), it opens the message instead, behind only a GO or a new WATCH.
4. The app: `https://tefla1337.github.io/Storm-chaser/`.

Then stop: nothing more once it is saved and sent.

## The overnight update
Every day, the Overnight list above, headings `(YYYY-MM-DD)`, rows `/scan`, expert log `scan` = overnight. It has no browser and few people are awake, so:
- **The *Morning* items aren't read or written:** resort reports, stakes, what fell and how our calls did, the "Did you ski" line, OpenSnow, Jim, WeatherBell, the weather-station page [while a storm falls](#while-a-storm-is-falling), the Thursday season note. Name none of them in Data gaps; "posts and reports come with the morning update" once in Notes. Words that rest on yesterday's posts stay, dated.
- **A storm already falling** keeps yesterday's "still to come" row: the new one needs this morning's reports.
- **Today is decided.** No `call` row, no new or changed call and no snow number for a ski day that is today: he decided last evening, or the early check tells him. How today looks to ski (Overall, Days) is written as usual.
- **A GO for today** (`python3 pipeline/early_check.py` says `CHECK`, or a `/5am` row is there): his page is in use until he leaves about 5:15. Start writing only once the early check's commit is on `main`, or at 5:15. Keep word for word, under the new date: that state's `### Early check`, `### Next ski day` and `### Avalanche and roads` parts, its bullet for today, and the first paragraph of `## Overall`, the check's sentence and its days line included (mend the line if the next one no longer starts the day after it).
- **A new or changed call** for any later day is made and logged here as at any update; the morning's message tells him. A blind second forecast due is made here, before our call is written up, from what this run has: neither has today's posts.
- **Avalanche and road lines:** Colorado's as printed. Utah's and Bridger-Teton's ratings come out about 7 am: "today's rating comes with the morning update".
- No message: end with one line, what changed. Only if a GO or WATCH appeared or fell since the last message: that, in one or two sentences, and the app's link.

## The morning update
The overnight update did the numbers; this one adds what people saw and wrote. Steps as above, but:
1. The kit's `start` (it has our words as the overnight left them), then [dispatch](#dispatch-first). A [look back](#the-setup) due (`start` says so, and brings what `lookbacks.py` prints and the runs we had): its first half now, before any report. Then [resort snow reports](#resort-snow-reports) and what fell ([after a storm](#write-step-3-open-calls-and-the-decision-log)), [Colorado by resort](#colorado-by-resort), the station page [while a storm is falling](#while-a-storm-is-falling), the "Did you ski" line.
2. **Newer numbers** (the kit's `runs`): `nbm.md`, `nws.md`, `hours.md` for the next 60 hours; the [trial check](#short-range-guidance-trial). `trend.md`, the plumes and the 15-day chart only if their run is newer than the one in the `Inputs as issued:` line; `setup.md` and `setup_lows.md` for a storm [the setup](#the-setup) covers. WeatherBell where the [effort ladder](#effort-ladder) asks; any NWS discussion newer than the overnight read.
3. **[Before the posts](#before-the-posts): the lock.** Then the **posts:** OpenSnow, Jim, Seth on his trigger; nothing new: "no new posts" in Data gaps. [Expert log](#expert-log) `scan` = morning, and the [expert rows](#expert-rows) of what it read: `opensnow`, `steenburgh`, `linden`, and `opensnow-model` for each resort page.
   Then avalanche and road lines for every Tier 3 GO and live trip, whether or not anything else moved.
4. **Think:** does a post, a report or a newer run move a number, a call, a best day or its reason? Our number moves on evidence, not because a forecaster differs. Each open trip's paragraphs are weighed again before the rows; words that still hold stay. [The setup](#the-setup) is told anew where its pages moved, or where a storm it covers has no such lines yet. A trip that is a live trip only now gets its blind second forecast here, and one whose [second opinion](#the-second-opinion) is due gets that.
5. **Rows,** `writer` ending `/morning`, only what moved, by the same rules as the [afternoon's](#the-afternoon-update) item 4 (but the expert rows of item 3); `three_way.py --write`, `owed.py` and, for a storm under way, `rest_of_storm.py` every day; no `nws_rows.py --write`, no `issue_record.py`. Last, [the close](#before-the-posts).
6. **Words:** as the afternoon's item 6, headings `, morning`. Always written: `## What changed` (since the overnight update), `## Overall`, `## Notes` (its `Inputs as issued:` line stays) and each state's Sources. No Next ski day part; an `### Early check` part stays.
7. The Thursday season note, then [Finish](#write-step-7-check-save-then-commit). The [message](#write-step-8-final-message)'s change sentence is written fresh, not copied from What changed: he got none overnight, so it, and any GO or new WATCH, covers all **since the last one that sent a message** (yesterday's short update of about 6:20 pm, else the afternoon's; files in `live/updates/`). A change made at 4:35 is new to him.

### Before the posts
So that we learn what the forecasters add to our numbers (Aybars, Dec 30 2026; how it is graded: `research/PLAN.md` section 103). The morning update only, a late one too; not one that does the overnight's work.
1. **Lock,** once the reports and the newer runs are read and before any post is opened (OpenSnow's four, Jim, Seth, Chris; the teaser of one on a [`snow-summary` page](#colorado-by-resort) stays cut). Settle first what the reports and runs do to each storm number still ahead, as if no post were coming; then
   `python3 pipeline/before_posts.py lock --writer <model>/morning --why Utah "…" --why Wyoming "…" --why Colorado "…"`, and `--number CLN 2027-01-02 2027-01-03 16` for each number they move or make, what is left of a falling storm (`rest_of_storm.py`) among them. A `--why` is our own reason for that state's numbers, under 200 characters, from the runs, the reports and how the storm is built. It names no forecaster; one that rests on yesterday's post alone isn't ours yet: say what the runs say.
2. **Read the posts,** then [think](#2-think) again. A number moves on a post only for what it brings, as always.
3. **Close,** after the expert and forecast rows: `python3 pipeline/before_posts.py close --writer <model>/morning`. It names each number that no longer matches, one that now covers other mornings too: give `--moved <site> <from> <to> "<author>" <what it brought> "<why>"`, `--not-posts` for a change something else made. What it brought, one word: `amount` only their number · `setup` how the storm is built · `place` how that mountain does in such a storm · `model` a run we hadn't read · `ground` something seen · `other`.

`read_utc` in the [expert log](#expert-log) is when the post was opened. A post opened first by mistake: no lock, one line in Data gaps, go on. The words don't mention any of this.

## The afternoon update
Every day. Steps as above, but:

1. **Read, then wait, then write:** the kit's `start`; [wait for the runs](#wait-for-the-runs); its `runs`, the rest of the table, and the [trial check](#short-range-guidance-trial), new candidates since the morning included. A trip now a live trip for the first time gets what it would in the morning.
2. Read, text first. **Every source is quoted with its time.** What [Always](#always) has and this table doesn't (plume pictures, Colorado's `snow-summary` pages) stays as the morning read it, unless a window is flagged.

| Source | In the afternoon |
|---|---|
| `read_parts.py decisions`, the season note's availability lines, `live/decisions.csv` | Again: he may have ruled on a window since |
| NWS discussions | The newest there is, by its own "Issued" line (its parts can be a day apart). Only Salt Lake's afternoon issue is out (about noon to 1 pm); Riverton's (1:30 to 4), Grand Junction's (4:20 to 5:10) and Boulder's (4:35 to 5:25) come later and the short updates read them. Never wait for one, and say once in Notes that Colorado's are the morning's |
| `flow`: `trend.md`, `nbm.md`, `nws.md`; `plumes`: `alta.md` | 12z IFS, AIFS, GEFS; the newest NBM; each NWS grid's own issue time. Name a 12z run that isn't in; don't wait |
| `flow` `latest/hours.md` | **Every day**, the newest page (HRRR 18z is usually in by 1 pm; older: use it and name its run in Data gaps): when the next ski day's snow falls. Its first line under the title sets HRRR against NBM. "Big gap": one bullet under Colorado's Next ski day (none there: its Why), the resort and both numbers. "Can't compare", or a line not naming that day, is not "no gap". It says neither model is right and moves no number of ours |
| `flow`: `setup.md`, `setup_lows.md` | For a storm [the setup](#the-setup) covers: 12z American, Canadian and usually European by now; told anew where they moved, or where it has no such lines yet |
| [`fam_total.py`](#always) | It still reads Utah's 00z charts (the 12z ones post after 4 pm, if at all): say so. What the 12z ensembles changed since comes from `trend.md` |
| Resort reports | From `live/reported.csv`; reopen a page only for a resort logged `estimated` |
| Forecasters' posts, WeatherBell | Not reopened, unless a window is flagged (a call that could change, or a storm clearly stronger or weaker): then any new post and what bears on that window |
| Avalanche and roads | For a Tier 3 GO ahead, or a live trip. Read last. Bridger-Teton's line gives the next day. Colorado's rating for tomorrow comes at 4:30 pm: "Colorado's rating for tomorrow comes at 4:30", and the 4:35 short update puts it in; Utah's comes in the morning: "Thursday's rating isn't out yet", with the link. [Roads](#at-watch-or-higher): the surface and closures now; tomorrow's drive up comes with the short update |

3. **Think: the next ski day first**, then the week, then the long range, and any [second opinion](#the-second-opinion) due. A Colorado WATCH for it is settled now, GO or SKIP, wherever the sources allow: no early check follows a WATCH. The short updates of 4:35 and 6:20 look at it again, with the discussions of Grand Junction and Boulder. One that has to stay (the hourly sources split, ["Storm days"](../playbook/chase-rules.md#storm-days-tier-3-yours)) says what he can look at in the morning. A GO with two I-70 resorts [close](#snow-after-the-lifts-close-in-words): the `call` row names both, `site` and `alt_sites`. Each open trip's paragraphs are weighed again on the new runs before the rows; words that still hold stay.
4. Rows, `writer` ending `/afternoon`: expert log for every discussion and new post read (`scan` = afternoon); a [forecast row](#write-step-4-forecast-log) for each site and window whose most likely, range or report mornings are new or changed since the day's last update (a storm that moved with the same numbers too), for [what is left of a falling storm](#the-rest-of-a-falling-storm), and for each one [still owed a number](#owed-a-number); for a new or changed call, or a window that [now needs one](#write-step-3-open-calls-and-the-decision-log), its `call` row and single-morning rows; [timing](#when-it-falls) and the [trial entry](#after-reading); any changed storm log and `TODO.md` verify line. No `nws` or `opensnow-model` row, no `issue_record.py`.
   - **A storm that moved to mornings its window from earlier today doesn't share:** log the old window again too, or the app keeps its old number up. Same site and dates, the most likely and range you now expect there (0" if nothing, though it is a dry day); its single-morning row, if any, the same way.
   - **At least one morning shared:** the new row replaces the old window and [keeps its mornings](#write-step-4-forecast-log). No row for the old window, nor for one morning of it. A best day that moved inside an unchanged window needs only its new single-morning row.
   - **A GO for tomorrow, any region:** its stake baseline waits for the 4 pm clearing: the 4:35 short update reads it.
5. **`### Next ski day (Thu 12/24)`, first in every state with a resort in play that day;** with none in play, in the one state with the best day. In this order:
   - One sentence: is it worth it, where, and when the snow falls. Nothing to chase: "nothing to chase", and whether it is a great, good, OK or rough day to be out, and why (the app's own tag: `git show origin/site:data/app.json`, `sites.<CODE>.days`).
   - A bullet per resort in play: the 24 h number for that morning's report (ours if logged, else NBM's, called NBM's); in words, how much is already down (NBM's 24 h against its 4 pm to 5 am in `hours.md`); [after the lifts close](#snow-after-the-lifts-close-in-words), to first chair, to noon, after noon, the heaviest hours, with source and run. Snow after 5 am is on the next day's report.
   - The top I-70 mountains nearly level on new snow: [call it a tie](../playbook/chase-rules.md#near-ties-on-i-70-tier-3-yours), then pick by terrain, wind and the road. The same wherever an update names a best I-70 mountain for new snow.
   - Lift-hours snow behind the call: the ["Storm days"](../playbook/chase-rules.md#storm-days-tier-3-yours) rule, by name. Wind, temperature and light while the lifts run.
   - On a day we send him somewhere: when to leave, in one clause ([times](SCAN-EARLY.md#when-to-leave)). For Snowmass, Aspen Highlands or Steamboat settle it here: the early check comes too late to change that drive.
   - What would change it overnight, and where he can look before leaving (the resort's own report). The plan has to stand on its own: never promise the early check, which can fail. Don't write "GO or WATCH" here; `brief_check.py` reads it as a call.
6. **Then re-read every section of `live/states.md` and `live/overview.md`** and ask: did a number, a call, a day or the reason in it move? Yes: write it anew. No: the words stay. [Date them all](#the-web-apps-overview) either way, but the 15-day section only when you write it anew. Always written: `## What changed`, [`## Overall`](#overall-its-shape) and `## Notes`, which keeps the morning's `Inputs as issued:` line and says which 12z runs were in.
7. [Finish](#write-step-7-check-save-then-commit). After it only the short updates run; a chat that changes a call logs its own row.

## Blind second forecast (Tier 1–2 at COMMIT only)
The first time a trip to Utah or Jackson is a [live trip](#draft-call-and-live-trips) 2–3 days out, before our draft call is written up:
1. Spawn a separate agent with the Agent tool. Give it the region, dates, tier, `cases/INDEX.md`, the data branches, the playbook, the same covering short-range product links and cycles during the trial, and the expert posts' URLs, but **not** our `live/` call, `live/states.md`, `live/overview.md`, or our reasoning.
2. Ask for: most likely total and range, best day, ski quality, GO / WATCH / SKIP with confidence, and the one thing most likely to make it wrong.
3. Log its call as a row in the `live/` file ("Blind second forecast") and in `live/forecasts.csv` with `source` = blind, then write ours.
4. Where they differ by more than a third on totals or on the call, say why in one line, in that state's Why.
5. Score both at verification.

## Expert log
`live/experts.csv`, append only (columns: its header).
- **Which posts:** every post the run read: NWS discussions, `PMDEPD`/`PMDMRD`, OpenSnow Daily Snow posts, Jim's blog, Seth's (and Chris's) posts; not `QPFHSD`, which the `experts` branch doesn't save. One row per number-bearing statement about our regions (snow, water or snow level for a place that is or contains a target); a post with none gets one row with the numbers blank. OpenSnow's `snow-summary` numbers are a model, not a post: `opensnow-model` rows only.
- **One post, one key** (the checker's `post_key`; the only test of "same post", for this rule and the quote limit): `source` plus `ref` for NWS/WPC/CPC (the archive path) and OpenSnow (the post id); `source` plus `url` (the post's own permalink, not a listing or profile page) for Jim, Seth and Chris. A blank `ref` or a shared stamp never makes two posts one. A post whose key is already in the file is not logged again.
- **Log as stated, never convert.** No snow ratio applied, no zone number moved to a site, no range turned into a most likely ("8-14" is lo 8, hi 14, `snow_ml` blank unless they name one). Feet to inches is the only arithmetic. A zone-wide number keeps `site` blank and the zone in `stake` ("mountains", "upper Cottonwoods"). `site` only when they name the resort or its stake. One row per expert, stake and window: "6-12 above 8,000 ft, 2-4 valleys" is two rows.
- **Wording:** "up to 6" is hi 6, lo blank; "6+" or "6 or more" is lo 6, hi blank; "a foot" or "about a foot" is `snow_ml` 12; "1-2 feet" is 12-24; "Trace-2" is lo 0, hi 2 with `note` Trace; "an inch or less" is hi 1. Keep their words for the window in `window_stated`; the dates are our reading of them. Probabilities and other numbers go in `summary` or `confidence`.
- **NWS, WPC and CPC numbers** come from the discussion text on the `experts` branch.
  - `ref` is that product's `path` on the branch, copied whole as `read_parts.py discussions` prints it (`PMD…`: `grep` its last lines in `nws/index.csv`), never built from a time: a corrected or amended product carries a suffix (`_CCA`). `issued_utc` is the same row's. Not on the branch yet: dispatch `experts` once and look again in 3 minutes; still not: log the newest that is there and say so in Data gaps.
  - `url` is IEM's own permalink for that product (`https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=<PIL>&e=<YYYYMMDDHHMM>`), taken from IEM, not from the file name: the two times can differ by 1-3 minutes. IEM down: use the path's time in the link and say so in `note`.
- **Public repo and copyright (the one home for this rule).** NWS, WPC and CPC text is public domain and is kept whole on the `experts` branch. OpenSnow (paid), Jim's blog and Seth's and Chris's Facebook posts: in the repo only our own summary, at most one verbatim quote of 25 words or fewer per post, the numbers and the link. Never their full text, anywhere in the repo.
- **`summary`: 300 characters at most.** Write with Python's `csv` module (`csv.writer(open('live/experts.csv', 'a', newline='')).writerow([...])`), never by hand. The pre-push check reads the file ([Write step 7](#write-step-7-check-save-then-commit)).

## Method version
Every row in `live/forecasts.csv` says which method made it and who wrote it.
- **`method`: current `m28`.** Versions are `m1`, `m2`, … in order, never reused. Bump to the next number in the commit that reaches `main` with a change to how a logged amount is made:
  - a rule card's Rule, When or Do line, or its Status, in `playbook/method.md`, `patterns.md`, `model-trust.md`, `sites/` or `forecasters/`; or
  - this file's §1 Read (what a forecast reads), §2 Think, or Write step 4 (what a row means).
  - Not a bump: evidence tags, Reviewed dates, cases, research, wording that changes nothing done, the words' format, `chase-rules.md` and `decide.md` (they move the call, not the amount), pipeline code. When unsure, bump.
- **`writer`: `<model>/<run>`.** Model = family and version from the model ID the run is given, without `claude-`, version dotted, lower case (`claude-fable-5-2` → `fable-5.2`, `claude-opus-5-5` → `opus-5.5`); `unknown` if the run isn't told, never a guess. Run, one of: `scan` (overnight update; the morning's until Dec 2026), `morning`, `afternoon`, `short@HH:MM` (a short update, always with its clock: `SCAN-SHORT.md`), `5am` (the early check, whatever its clock; `call` rows only), `chat` (a Storm Chaser Project chat), `blind` (the blind second forecaster, with the spawned agent's model; on `source` = blind rows only, and those always say `blind`).
- **Log** (one line per version, newest last): `pipeline/SCAN-NOTES.md`, "Method version".
