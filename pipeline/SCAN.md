# Daily scan: procedure

Agreed with Aybars Dec 11 2026. Scheduled tasks run this file: the morning scan (~10 am MT, after
the expert posts) and the afternoon second look (17:17 MT). Change it here, not in the task
prompts. Read `ROADMAP.md` §1–3 for tiers and rules; this file says what to read and what to write.

## 1. Read (text first, images last; read each thing once)

### Effort ladder
Data depth scales with how close and how compelling a storm is, and with its tier (ROADMAP §4; agreed
Dec 11). The sections below give the details for each rung.

| Radar state | Read |
|---|---|
| Every day | The **Always** list below. |
| Dry for the period | Nothing more. |
| Storm signal 3–10 days out | + Colorado plumes for sites with a signal within 5 days, + WeatherBell multi-run QPF (AIFS + ECMWF ENS) at Alta/Jackson, + Seth's posts for Colorado |
| WATCH (4–6 days) or Tier 1 possibility | + WeatherBell member view, + lake effect (Utah), + rarity and lookalikes (Think) |
| COMMIT (2–3 days) | + all expert posts, avalanche centers (one line per zone), roads for a Tier 1–2 trip, the short-range trial for covered phases, the blind second forecast (Tier 1–2) |
| EXECUTE (0–1 day) | + lift ops and terrain-opening notes, timing rechecked against observations, roads on departure morning; Colorado day-before trial at both scheduled looks |

**Always**
- Playbook: `playbook/decide.md`, `patterns.md`, `model-trust.md`, `chase-rules.md`; `playbook/sites/`
  for any region with a signal.
- `DECISIONS.md` (last ~2 weeks). Sync: read the project memory file
  `/projects/01a26305-bd18-777f-98e1-c9274386a280/areas/storm-chaser.md`; any decision there that's missing
  from `DECISIONS.md` gets a line (dated as the memory says, "via chat"), committed with the brief.
- `live/`: open (unverified) calls, the latest `live/season-*.md` if any, the last two briefs in
  `live/briefs/` (for "changed since yesterday").
- Generated branches (`git fetch --depth 1 origin <branch>`, then `git show FETCH_HEAD:<path>`):
  - `flow`: `latest/trend.md`, `latest/summary.md` (6-hourly detail `latest/<CODE>.md` only if needed),
    `latest/nbm.md` (NBM by ski morning: the baseline the NWS and forecasters adjust from;
    snow carries the NBM's own snow ratio; its water is given only within 36 h of the run, and a "–" after that is not a
    dry day: for later days quote NBM's snow alone and take water from the ensembles, never from an older page, the stored
    runs or NBM's snow divided by a ratio), `latest/nws.md` (NWS point forecast: grid issue time, STALE flag,
    6 h table through day 3, text periods); both read Copper, A-Basin and Winter Park at the resort, not the plume site the flow
    and plume pages use (each page names its point; the "Gauge check only" line on `nbm.md` is for the scorer, never a forecast's number),
    `manifest.json` (`flow_status`, `nbm` and `nws`: each model's run,
    fetch time and any site that failed). 700 hPa terrain (audit F-01): a summary title marked
    "regional flow" means 700 hPa runs below that summit (JHRV, STORM): quote its wind as regional flow,
    which is what the P6 rules were built on, not as a summit wind. "Under the model's ground"
    (CABTP, SCEC2, CO070 on most days) means no 700 hPa wind or temperature exists there in that model:
    don't cite one for those sites; use the nearest site with real flow and say so.
  - `obs`: `latest/obs.md`, and the top of `latest/scorecard.md` (snow at the resort first, water at
    SNOTEL beside it; ~10 lines each). If a site or lead time runs consistently high or low against the
    resort's report, or the NBM is beating us there, adjust today's call for it and say so in the live
    call. Ignore it until a slice has ~5 storms.
  - `climo` (weekly): `latest/climo.md`, only when something is at WATCH or higher (see Think)
  - `research-data` (rerun by hand on Aybars's PC, not on a schedule): `rarity/resort_windows.md`, only when
    something is at WATCH or higher (see Think, "Rarity"); its run date is at the top
  - `plumes`: `latest/alta.md`, `manifest.json` (newest complete run)
  - Not read by the scan: `obs` `aspen/` (Aspen station pages, raw and unscored; `IMPROVE.md`, Aspen item).
- NWS discussions, latest full issuance each (IEM: `retrieve.py?pil=AFDSLC&limit=3&fmt=text`; skip
  short updates without a long-term section): AFDSLC, AFDRIW, AFDBOU, AFDGJT.
- Pattern discussions (IEM): `PMDEPD` (WPC, days 3–7), `PMDMRD` (CPC 6–10 / 8–14).
- IEM down: read either kind from the NWS raw-text server (URLs: `fallback` in `pipeline/experts.json`; newest issuance only;
  an earlier full one is on the `experts` branch, `nws/index.csv` sorted by `issued_utc`; not there: use the newest saved
  and say so in data gaps). Never take discussion text from api.weather.gov: it drops
  long dashes, so "2–4 inches" can read "24 inches" (`fetch_experts.py` header).
- OpenSnow, built-in browser (signed in), latest post text, ~6,000 characters each: `utah` (Evan),
  `jacksonhole` (Alan), `colorado` or `winterpark` (Joel), `aspensnowmass` (Sam). Paraphrase only.
- Jim Steenburgh's blog: only if there's a post in the last 3 days.
- Plume images, last: `ens/<run>/CLN.png` (Alta) and `ens/<run>/JHRV.png` (Jackson). Read the GEFS vs
  ECMWF split in the top panels; the Alta numbers cover the rest for Alta. If `latest/alta.md` says
  **SKEW**, open the plume image: the flag comes from pooled percentiles and fires on any lopsided
  spread (it said "GEFS wetter" in 5 of 5 runs Dec 11–13; audit F-04). Name a family only from the image.
  If the image shows two clusters, give them separately for the days they differ, never the blended
  P50 or P90; if it shows one, the blend stands. The IFS · GEFS column in `flow` `trend.md` says which
  days the families differ on the raw grid; its direction is unproven (IMPROVE.md), so don't take the
  wetter family from it alone.

**First thing every scan: dispatch `flow`, `plumes` and `obs` once each**
(`for w in flow plumes obs; do gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/$w.yml/dispatches -f ref=main; done`),
then read the playbook and experts and fetch the branches ~5–8 min later. GitHub drops most
scheduled runs here (Dec 12), so the scan is the reliable trigger. Each job only fetches what's new.
The flow fetcher stores whatever cycle is newest (00/06/12/18z); a 06z/18z IFS header says where the
older run takes over.

**If another generated branch is missing or stale** (newest commit older than ~18 h, or no `latest/`):
dispatch its Action once (`gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/<flow|obs|plumes|climo>.yml/dispatches -f ref=main`; `climo` is stale only after ~8 days),
do the other reading, and check back after ~5 min. Still nothing: say so in the brief's data-gaps line.
Don't run the fetchers from the cloud shell instead: Open-Meteo resets connections from here.
(SNOTEL and alta.com did answer from a cloud session on Dec 11 late evening, but keep it in the Actions.) The Utah text script works locally only with the emSign root added
(`SSL_CERT_FILE` = the normal bundle + `pipeline/certs/emsign-root-ca-g1.pem`).

**Colorado by resort** (built-in browser, `opensnow.com/location/<slug>/snow-summary`, ~3,200
characters each): `steamboat`, `winterpark`, `arapahoebasin`, `copper`, `snowmass` (Aspen) whenever
Colorado has snow in the next 5 days. Take the next-5-day total, the per-day lines and the "Daily Forecast"
table (for the `opensnow-model` row, Write step 4). The per-day
prose is machine-written and can oversell ("solid dump" on a 5" week): trust the numbers. Joel's
regional range hides splits (Dec 11: "3–6" north" while Steamboat's point forecast was 4–8"), so
the brief gives one line per resort.
OpenSnow's numbers are only the starting point; Aybars sees them on his favorites page. Whenever
Colorado has snow in the next 5 days, also read the Colorado plumes in one image
(`python3 pipeline/plume_montage.py <run> <scratch>/co.jpg`, no need to wait for `trend.md`) and note
the ECMWF vs GEFS means per resort. Dec 11: ECMWF ran about twice GEFS for Fri night at every
Colorado site, the reverse of the Utah split.

**Resort snow reports, every scan** (built-in browser, `opensnow.com/location/<slug>/snow-report`;
Aybars, Dec 13): Alta, Snowbird, Jackson Hole (`jacksonhole`), Grand Targhee (`grandtarghee`),
Steamboat, Winter Park, A-Basin (`arapahoebasin`), Copper, Snowmass, Aspen Highlands
(`aspenhighlands`). One JS call per page, after it loads: click "Show Snowfall History", then take
`main` innerText from "Recent Snow" to "Season Snowfall" (24 h, 5 days, base, % open, report time,
per-day reported snow this month). ~150 tokens each. These are the numbers the brief reports.
Then append one row per resort to `live/reported.csv` (Aybars, Dec 14: resort-reported snow is the primary
score): `morning` = today (MT); `kind` = `reported` if the page says "Reported at …" this morning,
`estimated` if it says "Estimated at …" (OpenSnow's model; never scored); base, % open and report time as
shown; `window` = `report` (the resort's own morning number). If an earlier morning this month has no row,
add it from the history panel with `kind` = `history` (shown beside the call, never counted in a rate).
To correct a value, append a new row (the last one wins). What each resort's number measures (which
stake, how high, which hours) is written down in `pipeline/obs.json` "reports": when a storm day shows
an entry is wrong or still unconfirmed, fix it there.
**Snow since the lifts closed** (`snow_since_close`, the last column): the source's own number, blank when it prints
none; never subtracted, summed or estimated. Read today for the two Steamboat stakes (below), `jacksonhole` and `copper`. `jacksonhole`: the
resort's `https://www.jacksonhole.com/mountain-report` (built-in browser), "Snow Totals", check its "Updated" date is
today (empty or another day: blank, even if the page shows 0), row OVERNIGHT, Summit value.
`copper`: `https://www.coppercolorado.com/the-mountain/conditions-weather/snow-report`, tile "Overnight"; if it won't load, the
feed's `overnight_amount` (address: `obs.json`). Only if the report's date is today, the row is `reported` and Copper's own
"24 Hour" tile (feed: `amount`) equals the `snow_24h` logged; else blank, with a note saying which failed.
Other resorts: blank, and why (`obs.json` `since_close`).
Two sites are scored on a stake Aybars named, not the headline (Dec 14), so log those too, each as its own
row: **Jackson** `jacksonhole-rendezvous-bowl` (forecast and score this one) and `jacksonhole-raymer`;
**Steamboat** `steamboat-summit` (forecast and score this one) and `steamboat-mid`. Read them here (built-in
browser, one JS call each after the page loads; checked Dec 14 2026, details in `obs.json`), `kind` =
`reported`, `window` = `report`:
- **Jackson:** `https://view.btjhwxavyproject.com/` (the avalanche center's 5AM–5AM sheet; the resort's own
  report shows only "Summit", which is the higher plot). Check the "For <date>" line is today, then take the
  rows `RBowl 9,580` and `Raymer 9,360`: New Snow is cell 13, water 14 (log it as `swe_24h`), density 15
  (`[...document.querySelectorAll('tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>c.innerText.trim())).filter(c=>/^(Summit|RBowl|Raymer|Mid Mtn)/.test(c[0]||''))`).
  The `Summit 10,450` row's 24 h average wind (cells 6–7; cells 4–5 are the *current* wind, misread as the
  average on Dec 15 and 17), highest hour (time, speed, direction: cells 9–11) and max gust (cell 12) go in the
  open call for the wind check. Past mornings: the page's "Previous" button steps the date back a day.
- **Steamboat:** `https://www.steamboat.com/the-mountain/mountain-report`, the Daily Message ("snow report
  from 5am"): "At Mid Mountain, we've had N new inches … past 24 hours" and "At the Summit, we've had N new
  inches … past 24 hours". Check its date is today. The tiles show mid-mountain only. When it also says how much
  of that fell since close, log each stake's figure as `snow_since_close`; "all since close" means that stake's 24 h
  figure and "none since close" means 0; any other wording, or none, blank.
If a page fails and only an automated station's rolling 24 h is on hand, log that with `window` =
`rolling-10am`: it is shown, not scored, because five hours can move snow from one ski day to the next. In the brief, **Steamboat always gets both numbers**,
summit and mid-mountain (a poor mid-mountain number means an elevation-driven storm, which matters even
when the summit did well). For Jackson give Raymer beside Rendezvous Bowl whenever they are far apart (4"+
and a third of the larger): Raymer well above the bowl usually means wind in the bowl.

**When a target has a signal**
- Colorado plume images: see "Colorado by resort" above (one montage, not five images). Targhee (GTFM) only if Aybars asks: Jackson stands for it.
- **WeatherBell multi-run (lane E)** when Alta or Jackson has a storm signal 3–10 days out (Tier 1–2
  destinations). Built-in browser, signed in (Dec 11). Per site, two images: Multi-run Total QPF from
  the ECMWF ENS and the AIFS ENS. Each row is one run, newest at the top, so the read is the drift:
  growing, steady or shrinking, and whether it's the timing or the amount that moves. Use QPF, not
  WeatherBell snow (10:1 ratio). Details and codes: "WeatherBell" below.
- **Seth Linden** when Colorado has snow in the next 5 days or a Colorado storm is at WATCH (Aybars,
  Dec 12: his live posts are on Facebook, not the website). Claude in Chrome (Aybars is signed in),
  his main page **`facebook.com/SethsWeatherReport`**: the group only reshares some of these, and the
  website lags by a day or more. One JS call after the page loads: click the first few "See more"
  buttons (`div[role="button"]` with text "See more"), then read `innerText` of the first 3
  `div[aria-posinset]` posts (strip the "Facebook" filler). Each post starts with a stamp like
  "12/11/26 9:45pm". Take posts from the last ~24 h, plus his map if one has it (one screenshot of
  the image only). No feed scrolling beyond that. Fallback: `sethsweather.com/weather-report`.
  Paraphrase. Log his call in the open Colorado `live/` file so it gets scored.

**While a storm with an open `live/` call is falling, and the morning after** (Utah or Jackson)
- OpenSnow `location/<alta|jacksonhole>/weather-stations` page text (~2,500 characters): new snow in
  the last 12 h and 12–24 h at the plots the forecasters verify on (Alta-Collins; at Jackson, the
  mountain stations listed there). Log one line per morning in the open call, so the storm total is
  on file by verification day. The page only shows 24 h, so don't skip a morning.

**At WATCH or higher** (`decide.md` stages)
- Lake effect (`plumes` branch `latest/lake-effect.md`) for Utah.
- WeatherBell Member View & Mean, Total QPF, ECMWF ENS (`indiv_qpf`), for the WATCH site: are the
  members one cluster or two (hit vs miss)?
- Avalanche centers at COMMIT / EXECUTE only, and **every Tier 3 GO counts** (CAIC): one line per zone as a closure
  and late-opening signal. UAC Salt Lake, Bridger-Teton, CAIC. Paste the line `python3 pipeline/avalanche.py <site code>` prints,
  unchanged: the danger with its valid period, tomorrow's danger and the top problem when the center's feed gives them (UAC's doesn't).
  The rating that counts is the one for the ski day.
- **Roads at COMMIT** (Aybars: road status once a chase is confirmed; audit F-18, Dec 13 2026). For a
  Tier 1–2 trip at COMMIT, one line per planned route from the official source (UDOT for SR-210 and
  I-80, WYDOT for WY-22 Teton Pass, CDOT for I-70): status, time checked, next scheduled update.
  Refresh it on departure morning. Tier 3: the evening before and the morning of (earlier, the line says when it will be read). The line goes next
  to the call, not in the footer; if the status can't be read, write "route status unavailable" there.
  An open road now is no promise it stays open in the storm. Not at RADAR or WATCH: usage.

Not automated yet: Chris Horner, terrain-opening notes. Use them if Aybars has pasted something into
the repo or the Project.

**WeatherBell: how to read it** (codes checked Dec 11)
- Page: `https://maps.weatherbell.com/view/meteogram?t=meteogram&p=<product>&pr=<model>&d=<station>`.
  Load it, get the chart's URL with page JS
  (`[...document.images].map(i=>i.src).filter(s=>/meteogram/.test(s))`), open that image URL and
  take one screenshot (1226×808, ~1.5k tokens). Don't screenshot the page around it.
  Dec 12: in the built-in browser, opening the image URL started a download instead. Replace the
  page body with the image instead (`document.body.innerHTML='<img src="…" style="width:100vw">'`,
  one JS call after the page loads), then take one screenshot.
- Products: `total_precip_multirun` (Multi-run Total QPF), `indiv_qpf` (Member View & Mean, Total QPF).
  Models: `ecmwf-ensemble`, `ecmwf-aifs-ensemble`.
- Stations (nearest WeatherBell has; valley airports are proxies, so read trend, not amount): Alta
  `ATAU1`; Jackson `KJAC`; Targhee `KDIJ` (Driggs); Winter Park `K0CO` (Berthoud Pass); A-Basin
  `COET` (Eisenhower Tunnel); Copper `COVP` (Vail Pass); Steamboat `KSBS`; Aspen `KASE`.
- Cap: 6 WeatherBell images per run. Colorado only if Aybars asks.

### Short-range guidance trial

Approved by Aybars on Dec 14 2026 as a build-hold exception (grading the system needs short-range
data). Runs from merge through the January 3, 2027 review. It tests whether short-range guidance
changes a trip decision in time to act, and it keeps what that guidance said so it can be checked
afterward. Skip dry periods, dates already ruled out and sites that cannot change the choice. Keep the
normal forecast and logging rules. How to weigh it: `playbook/model-trust.md`, "Inside 60 hours".

**Which sites: on by default.** A Tier 1–2 destination at COMMIT or EXECUTE. For Tier 3, the Colorado
resorts the morning brief names as tomorrow's candidates: the two leading options, or one if there is
no contest. That includes a weather SKIP whose reopen condition the brief states. List them in the
footer (`Short-range check: …`, or `none`). Aybars can add or drop sites in any chat, and that holds
until he changes it (log it in `DECISIONS.md`). Don't ask and wait: run the checks on the listed sites.

- **Tier 1–2:** At COMMIT (2–3 days out), check the phase that could change GO / SKIP, arrival
  or the best day. Recheck at the existing afternoon look while that choice is open. At EXECUTE,
  update the timing against observations, access and lift reports. Keep the second call blind.
- **Tier 3:** Compare snow before opening vs during lift hours, snow level and wind at peak rates.
  Mark **Afternoon look: light + trial** even if the morning verdict is a weather SKIP with a stated
  reopen condition, and revisit at 17:17 MT before settling the destination or skipping. A trip first
  identified in the afternoon gets one check then. This is the last scheduled look before an early
  drive. Keep the existing road checks. Do not promise a later evening or pre-departure run.

**First, write down the provisional call** (site, window, verdict, most likely amount) in the storm log,
or in the brief's data notes if there is no log, *before* opening any short-range product. The trial
grades against this line.

**Then read, in this order, within the cap:**

| Product | Where | What for | Cap per look |
|---|---|---|---|
| RRFS Snow Ensemble plume (6 members, 60 h on 00/06/12/18z) | `plumes` branch `rrfs/<run>/<CODE>.png`; newest run in `manifest.json` `products.rrfs` | Timing, hourly snow, SLR, wet-bulb line vs the station elevation, member spread | 1 per listed site (2 max) |
| HRRR / HRRR-Snow (48 h on 00/06/12/18z, 18 h otherwise) | weather.utah.edu `t=hrrrext`, `t=hrrrqsf` | Arrival, peak hours and wind for the decisive phase at the resort | 2 frames |
| Deterministic RRFS (84 h) | weather.utah.edu `t=rrfsext` | Tiebreaker only, when HRRR and the RRFS ensemble disagree on timing | 1 frame |

That is about 5 images per look at most. RRFS runs post ~5 h after their start (Dec 14: 00z at ~22 MT,
06z at ~04 MT): the morning scan usually has 06z (12z lands near 10 MT), and the 17:17 look has 18z.
Take each site's newest run from `manifest.json` `products.rrfs.latest_by_site`, not
`latest_complete_run` (one failing site holds that back). Check that run's actual age even if the
archive job just ran: if it is more than ~12 h old or missing, open the live page once and say so in
data gaps. Plume fetching has no end date (Aybars, Dec 15; `DECISIONS.md`).

**More sites than plume slots** (e.g. Jackson at COMMIT plus two Colorado candidates): give the slots
to the site with the nearest decision deadline, then to the one where a check could change the call.
Log each deferred site as `deferred` (not `unchanged`), with the reason. At 17:17 the starting point is
the morning's already-informed call: grade only what the afternoon read changed.
Read the grid-point elevation in the plot header: it can sit hundreds of feet off the site (Alta-Collins
point 9,287 ft vs the 9,662 ft plot, Dec 14).

Extended cycles start at 00/06/12/18 UTC. Convert target hours to UTC using the date in
`America/Denver`. Use the newest available run covering the **relevant phase**, checking the
actual last valid hour. A newer short run can miss tomorrow morning. Compare the same valid hours
and quantity. For example, Monday 12 UTC HRRR at +48 h ends Wednesday 05:00 MST, before a 09:00 opening.
If coverage ends mid-storm, label the overlap and retain longer guidance for the rest.
Never treat missing hours as zero or compare different accumulation periods. Use only plots
available at decision time. Avoid rereading an unchanged chart. If stale, unreadable or out of range, record the gap and proceed
without waiting. Do not credit an expert's model reference as a direct read.

**Weighing it** (`model-trust.md`, "Inside 60 hours"; Aybars signed off Dec 14). Timing
evidence and amount evidence are separate:
- *Timing* (arrival, peak hours, end, snow-level drop, wind at peak rates): RRFS and HRRR carry
  substantial weight. If timing moves snow from after opening to before it (or the reverse), change
  the ski window even when the storm total stays put.
- *Amounts*: move the most likely value, or widen the range, only when the comparison uses the same
  quantity (water vs water, snow vs snow), a comparable elevation (check the grid-point heights) and
  the same valid hours. Write down the physical reason and the corroborating evidence (e.g. HRRR
  accumulated water for the same hours, the Utah ensemble's upper members, NWS or an expert).
  An outlying RRFS mean alone triggers a closer look, not a change. Two HRRR frames of arrival and
  wind say nothing about amounts.
- *Stale anchor*: when the Utah Snow Ensemble is stale or missing (data gaps), use the freshest
  guidance for the range and state confidence a notch lower; say which anchor stood in.

**After reading**, record one compact `Short-range trial` entry per look in the storm log
(or the brief's data notes if no log exists). Include site, check time MT, product and cycle UTC,
valid window MT or gap, what the RRFS ensemble showed (mean and spread for the window, timing of
the peak), provisional → final call and what changed or stayed unchanged. Write the numbers into
the entry: the archive keeps RRFS images only 4 days. End the entry with one line naming the plumes it
read, `runs: rrfs/<YYYYMMDDHH> <CODES>` (add `; ens/<run> <CODES>` for a Utah Snow Ensemble plume opened in
an update): the storm archive keeps exactly those runs for that storm's log (`pipeline/archive_storms.py`). Identify the specific evidence for any revision.
A single band placement or large deterministic snow total is insufficient. Use the existing “Moved
the call” line for material changes. An afternoon update never edits
the morning row or its issue record: a revised number is appended to `live/forecasts.csv` as a new row, and the scorer
counts the first row and shows the revision beside it (`score_forecasts.py` header, "Same-day revisions").

**When it falls** (Aybars, Dec 21 2026: fine that it is rough "as long as it's still based on some decent reasoning").
At either look, for each Tier 3 candidate day inside 60 h and each resort in play there whose timing this run read hour by
hour (the RRFS plume or HRRR), append one row to `live/timing.csv` (hours and columns: its header). NWS or NBM 6 h steps
end at 5 and 11 am MST, so they check a split but can't make one: neither says what fell by 9 am.
1. Read the source's snow in each block, and its total over the report mornings of our logged total that holds the day
   (5 am the day before the first report to 5 am of the last). For the RRFS, take them from the saved chart rows once the
   run is there (`runs-2026-27` `rrfs/<YYYYMMDD>.csv`, member `mean`, var `snow_utah`, a `verified` status, running total by
   `valid_utc`; 4 pm = 23Z, 9 am = 16Z, 5 am = 12Z in standard time), else off the plume. Hours before the run started
   come from the previous run. If the run ends before a block does, use a longer one.
2. Factor = our most likely ÷ that total. Multiply all three blocks by it, the parts outside those mornings too, and round
   to the half inch. The shape is the source's, the size is ours.
3. If the factor is below 0.5 or above 2, the source is telling another story: use the next hourly source, or write no row.
   With no logged total for the day, write no row.
4. Move a block off that result only for a named reason (e.g. HRRR brings the burst in three hours later).
5. `basis`: source, run, its three blocks and total, the factor, any reason from step 4.
For two ski days in a row, the first day's after close is the second day's before first chair: same number. When the
afternoon look changes the total or the timing, it writes a new row. No hourly read: no row, and no guess from the storm
total. The brief's words on first chair and lift hours use the same numbers. `brief_visual.py` draws the row and names any
it refuses: fix that row's typing with a new one.

**RRFS rows in the scorecard (Dec 16).** The scorer builds them itself from the daily RRFS save
(`pipeline/rrfs_save.py`, `runs-<season>` `rrfs/`): `rrfs` (NOAA water mean against SNOTEL water for the station
day, a night-before and a morning-of run), and `rrfs-model` (NOAA snowfall mean) and `rrfs-utah` (the plume's mean
snow, verified charts only) against the resort report, one run per morning. Nobody logs RRFS rows in `live/forecasts.csv`. The two prerequisites
are met there: windows matched to the observation's own clock (where they can't be, no row and a note), and a
regression test that RRFS never counts as coverage in the missed-storm list (`test_rrfs_score.py`). Windows,
run rule and points: `score_forecasts.py` header. HRRR rows (Dec 16) use the same runs and windows, and a pairing
table sets RRFS beside HRRR, NBM and our own single-day call on the same site-days (same header).

At verification compare the provisional and revised choices with observed timing, reported snow,
wind and openings, including SKIPs. Where the log has them, set the RRFS ensemble's numbers beside
the Utah Snow Ensemble's and ours. Record helped / hurt / unchanged / unknown and why. Count
unavailable products separately. Where no storm log exists, use the next brief's “How we did”
section when comparable reports arrive. End the extra checks after January 3 unless renewed.
Expect the sample through Jan 3 to be almost all Colorado day trips (Dec 19–21 is Colorado only;
Dec 22–23 was passed): draw no conclusion about Tier 1–2 from it.

## 2. Think
Follow `playbook/method.md`: big picture, phases, which tools to trust, a range with a most-likely
value and confidence, ski quality, then the chase call against the Colorado baseline and the season
so far. Apply the effort ladder (top of section 1). Rules are defaults, not vetoes: surface a
possibly great storm as a WATCH rather than filter it out.

**An NWS total over several periods** comes only from the grid's 6 h steps, never from adding text periods (they print
some steps twice). For any stored site and report mornings, before any row exists, out to about 7 days:
`python3 pipeline/nws_rows.py --total JHRV 2026-12-25 2026-12-27` (writes nothing). If it refuses, there is no total. Late in the
day it may add a second line, NOT THE NEWEST GRID, with the newer grid's PARTIAL total: quote the first with its issue
time, and the partial only as partial. A single period may still be quoted as printed.

**Rarity (for anything at WATCH or higher; Aybars, Dec 11, Dec 17 and Dec 20):** a simple read of how rare
the cycle is in an average season, ski quality first. At a resort in the resort-window table the two parts
come from two sources; say which is which.

*How rare: resort snow* (the resorts in `research-data` `rarity/resort_windows.md`; definition and rule 7:
`pipeline/RARITY.md` §5, "Changed again: fixed windows"). Take the forecast's most-likely total in the resort's
report (`snow_ml`, the same inches as the forecast log). Pick the window by the forecast cycle's length: 1–3 days
→ the 3-day table, 4–5 → 5-day, 6–7 → 7-day; a longer cycle uses its best 7-day stretch against the 7-day table,
and the brief gives the cycle's length beside the label. **If that window's "all complete
seasons" set prints percentile marks (p10 to p95), lead with the percentile** (`pipeline/RARITY.md` §5, "Added:
percentile marks and gap naming", item 4): the highest mark the total reaches and the next one up, e.g. "between about
the 80th and 90th percentile of Alta's 6"+ 5-day storms", never one interpolated figure; at or above the highest mark printed, say "at or above"
that mark's own percentile (not the 95th when p95 prints "none"). Then the tier: compare with that window's cuts under "all complete
seasons" and say which marks (notable, rare, very rare) the total reaches. At or above a cut means at least that
tier. Below a cut does not rule that tier out: a forecast is ranked by its own percentile, and between the cut and
the next smaller window total it can already reach it (illustration on the Alta 5-day shape, Dec 20 run, n = 64: if
all 58 smaller totals sit below 54.9", then 54.9" against the 55" rare cut ranks p90.6, rare). With no marks
printed (a page from before the rerun, or a set too small) give the cuts read alone. Either way say "just under the rare mark", never "not rare" or "not top 3%".
The season check adds scale: at or above its median best, "at least the size of the median season's best 5-day
stretch". Read `snow_lo`–`snow_hi` the same way, in words ("reaches the notable mark, the rare mark at the high end").
**Stake mismatch:** the table counts each resort's headline, but `snow_ml` is our scored stake (`pipeline/obs.json`
"reports"). Where they differ (Jackson: Rendezvous Bowl vs a headline that leans to the snowier plot; Steamboat:
summit vs the mid-mountain headline), rank a headline forecast if the brief has one; otherwise call the read a proxy
("about the rare mark, on our stake against the resort's headline record") and give no tier or percentile. Caveats, in words:
- the all-seasons set warns the very-rare tier rests on fewer than 3 windows: call very rare a rough mark;
- the table says a cut changes tier without 2025–26 and the forecast sits near that cut: note it lightly;
- the page names that resort and window under "Gap share above 15%" (on a page without that list: its "windows
  skipped for gaps" line shows a large share, as at Grand Targhee and Arapahoe Basin in the Dec 20 run): say its
  percentile and tier are less sure.

*What kind of rare, and sites not in that table:* from `latest/climo.md`: put the forecast in the same units
(Alta: light snow, i.e. snow at ≤10% density, over 3 or 7 days; other targets: cold new snow, i.e.
settled-depth gain at the SNOTEL on days averaging ≤28 °F, roughly half the forecast upper-mountain
inches in a cold storm), tier both the ski measure and water, and give one two-part label: how rare,
and what kind of rare (Aybars, Dec 11). E.g. "rare ski storm", "notable ski storm (water rare)",
"very rare wet storm (ski quality common)". Never call a big wet storm common: it's rare, just the
wrong kind. Forecast wind (P6) can knock the ski side down a tier. Don't estimate the chance it's
the season's best: seasons vary too much for that to be checkable.
At a resort in the resort-window table, its tier is the "how rare" and the climo tiers say only what kind (ski
quality vs water, cold vs wet), e.g. "rare at Alta by resort snow; a cold, light-snow storm (water notable)".
The two sets rank different populations, so their labels may not mean the same (open, `TODO.md`): resort snow stays
the size reference. When the marks differ, name the measure and window separately (Alta-Collins light snow at Alta,
SNOTEL cold new snow elsewhere, or water as applicable).
Neither read is a trip threshold.

**Lookalikes (agreed Dec 13; `cases/INDEX.md`).** Only for a region with a storm within ~7 days.
Read that region's rows (not the whole file). Match the storm's phases on the left-hand columns:
type and flow first, then 700 mb temperature (use the **700 mb archive** column: archived short-lead
model output, not a measurement (audit F-10); at the Colorado pass sites 700 mb lies under the
model's ground on most days, so read those as regional; the case-text 700 T is coarser still), track, ensemble families, season stage and base (the flow lane gives
these for the coming storm). Old cases often leave track and families blank; match on what's there
and say how close the match is.
- 7–10 days: one line at most ("lookalikes: …, they suggest …"), no case files opened.
- WATCH (4–6 days): open the 1–3 closest case files.
- COMMIT (1–3 days): match phase by phase on which tool or forecaster was closest.
- What they do: widen the range and name the upside or downside, pick the tool to trust, say how
  it might ski. The rule cards set the most likely number. Exception: when three or more close
  lookalikes from different seasons agree on a direction, they can move it; say so and log it in
  `live/` like a rule override. Read the **Filed** column: busts and chases are over-sampled.
- No close match is information too: say so and hold confidence a notch lower.

## 3. Write
1. **`live/briefs/YYYY-MM-DD.md`** (date in MT). **Format reworked with Aybars, Dec 13 2026**
   (replaces the Dec 11 "at a glance" format). Model: an OpenSnow daily post (Alan, Evan), but
   for his project. Talk to him first, then the quick list. Sections:

   ```
   # Daily brief — Sun 12/13
   https://github.com/tefla1337/Storm-chaser/blob/main/live/briefs/2026-12-13.md

   **Two or three plain sentences: the most important thing today** (phone banner = first line).
   A GO or new WATCH goes here; otherwise what's worth knowing, not a forced verdict. Headline only.

   ## Our snow forecast
   The line `brief_visual.py` prints ("Picture by code" below). No ranged amount today: leave the section out.

   ## The big picture
   Prose, 2–4 paragraphs: what the pattern is doing and why, what comes after, the phases of
   the next real storm. Say how confident you are *relative to normal for that lead time*, and why.

   ## What fell (resort-reported, <window with dates>)
   Table, every destination, one row per resort: the resort's reported 24 h for each morning of the
   storm, storm total, base, % open. Then a few lines: how our last calls did against it, like for
   like: the same point and window the call used (a call for Alta-Collins through Sat evening is
   scored on Alta-Collins through Sat evening, not on the resort's Sat + Sun mornings). When only
   the resort number is in, say the comparison is rough. (Dec 13: "17" vs 9–14"" mixed the two.)

   ## Colorado · ## Utah (Alta/Snowbird) · ## Jackson (JHMR · Targhee)
   Every region always gets a section (all are reachable; season progress matters even when quiet;
   a quiet region can be one short paragraph). Each call's full reasoning lives here, once. Prose: what's coming, my call and the reasoning,
   where I agree or disagree with the experts and why, the uncertainty and what would change it,
   confidence vs normal, ski quality (density, wind, terrain open) and a short season line, then `**Days:** ...` starting its own line ("Days line" below).
   Per-resort amounts (bullets are fine) with the best morning. Order the regions by what matters
   today.

   ## On the radar
   Quick list, no reasoning: `- **Tue 12/29 · Colorado (Tier 3): GO.**` (date, region and call in the bold), then what's
   needed from Aybars / when we decide, and "see Colorado".

   ---
   Afternoon look: full / light / light + trial, and why (it runs daily through Jan 3) · Short-range check: <sites> or none · Data gaps · Read today: sources, one line.
   Moved the call: the one or two inputs that changed a call, range or radar date today (input → what moved), or "nothing new".
   Inputs as issued: <HH:MM>Z · flow IFS/AIFS <cycle> (IFS own data to <time>), GEFS/AIGEFS <cycle>, WN2 <cycle> · NBM run <HH>z fetched <HH:MM>Z · Utah ensemble <cycle> · obs as of <time MT> · SNOTEL for logged sites: <triplets> · main <short SHA>
   ```
   **Data gaps** (audit F-06): from `flow` `manifest.json` (`flow_status` sites_missing; `nbm` status
   and fetch time), the plume manifest's newest complete run, and any stale notice at the top of
   `alta.md`. For any input older than ~12 h or missing for a site, give its age and the decision it
   holds back (e.g. "no ECMWF for JHRV this cycle: Jackson Tuesday wind from GEFS/AIFS only").
   **Jackson headline shadow** (Aybars, Dec 21 2026; a scored test, not the call): after appending today's rows and
   before `issue_record.py`, run `python3 pipeline/jackson_shadow.py --write`. If it prints a line, paste it unchanged
   as the last line of the Jackson section; it moves no number, range or odds of ours and no row we log. If it prints
   nothing, the brief says nothing about it; if its message says no 06z run was stored, name that in Data gaps. What it
   computes and how it is scored: `pipeline/score_forecasts.py` header, "Jackson Hole headline shadow".
   **Band and odds by code** (Aybars, Dec 21 2026): after appending today's rows and before `issue_record.py`, run
   `python3 pipeline/band_score.py --issued <today>` and paste each site's likely band and odds (or "n/a") from its
   line unchanged; never work them out by hand. It prints the report mornings each line covers and marks a "single morning".
   **Picture by code** (Aybars, Dec 21 2026): once today's `live/forecasts.csv` and any `live/timing.csv` rows are in, run
   `python3 pipeline/brief_visual.py --issued <today>`, paste the one `<picture>` line it prints unchanged under
   "Our snow forecast", and commit the two `live/briefs/<date>.*.svg` files with the brief. It draws the same rows
   as the band and odds: a multi-morning call is one total, never split by day. If a row is corrected before the commit,
   run it again. If it fails, leave the section out, say so in Data gaps and send the brief. The afternoon look draws
   its own; this one stays as issued.
   **Inputs as issued** (audit F-08/F-14; every brief from Dec 14 2026): after appending today's rows
   to `live/forecasts.csv` and just before committing, run `python3 pipeline/issue_record.py`. Paste
   the line it prints as the footer, and commit the `live/briefs/<date>.inputs.json` it writes with the
   brief. The scorer uses that file's NBM snapshot and SNOTEL stations for every row issued that day,
   so the baseline is the NBM you actually saw and the station set can't drift. If the script fails,
   write the line by hand from the manifests and say so in the data-gaps line.

   Rules for the writing (Aybars, Dec 13):
   - **Every number has a source and a time window.** "18" at Alta" alone is not allowed: say whose
     number and from when to when.
   - **An NWS total over several periods** follows §2's rule: quote what `nws_rows.py` prints, with its grid issue time.
   - **Reported snow = what the resort reports**, read from OpenSnow's `location/<slug>/snow-report`
     ("reported by the resort"; per-day history under "Show Snowfall History"). Not experts' recaps
     (secondhand), not SNOTEL. SNOTEL and Alta-Collins stay for scoring and the `live/` files.
   - **Sources with discretion:** name a source when it matters (they disagree, one is notable, or
     they all agree), not as a bracket after every number. Plain words for models ("the European
     ensemble"), no codes; the National Blend of Models is always "NBM", never "the Blend" (Aybars, Dec 21).
   - **Snow amounts: range, most likely, likely band and odds** of 6", 12" and 18"+, by the rule in
     `playbook/method.md` §4 (Aybars, Dec 20 2026) as `band_score.py --issued` prints it (above), e.g. "Tue + Wed
     combined: 11–30", most likely 18", likely 14–24". Odds (est.): 12"+ 85%, 18"+ 50%, 24"+ 25%." Name the window the odds cover; "n/a" when the rule's
     0 < low < most likely < high doesn't hold. The log row stays as it is (`snow_ml`, `snow_lo`, `snow_hi`).
   - **Explain the thinking:** why I sit where I do vs OpenSnow, NWS and the models; what I'm unsure of.
   - No verdict line for its own sake; say "this is the trip" only when the setup earns it.
   - **6"+ calls at Alta or the Steamboat summit:** until six such days are scored, say beside the number that the three
     biggest reports so far came in at about double our call, two of them three-morning totals: n = 3, a pattern, not a rule,
     and it moves no number.
   - **Our number above NBM the day before:** name the evidence for it (`model-trust.md`, "NBM calling 6"").
   - **Days line, every region, every day** (Aybars, Dec 17 and 21): the next 3 days from the saved NWS page (`latest/nws.md`:
     sky %, temperature, gusts, snow), then days 4–7 in words from its text periods. Those carry no gusts: a "best" day there
     either gives NBM's (`latest/nbm.md`, Max gust, in the *next* morning's row) or says "wind not checked". Name the best days and the ones to avoid,
     and why (sun, flat light, wind, cold). Flat light is our inference from sky % and snow: say "likely". It is a ski-day
     read, not a chase call. Colorado's is for the resorts its section names that day; with none, Winter Park (Berthoud point)
     for I-70, plus any place that clearly differs.
   - Length: whatever the day needs. A quiet day is not a short brief: it still covers the synoptic setup (ridge or trough, how long it holds), the long range and what the experts say about it, and the Days lines (Aybars, Dec 17). Phases, member counts and table-level
     model detail still go in the `live/` call, not the brief.
   - Ask Aybars at most one or two questions, in "On the radar". A question asked twice with no answer is not asked again:
     state the default you assume and go on (Aybars, Dec 21). The "Did you ski" line keeps its own rule (step 3).
   - **Tier 1–2 items: give my own call before any question** (Aybars, Dec 13): "In your shoes: I'd
     go / I'd save the trip", with the reason, including what spending one of the season's few
     trips costs at this point in the season (`chase-rules.md`, season-level bar). Then ask.
   - **How rare, in conversation (Aybars, Dec 17; no fixed percentile bar):** for a storm worth talking about,
     give the cycle's rarity at the resort (the resort-window marks it reaches, read as in Think, "Rarity";
     the climo tier where the resort isn't in that table) and think it through in words: what it means in this season so far (snowpack, what's already
     fallen, how many trips are left) and where we are in the season (early: plenty of chances left; late: fewer).
   - **Refundable bookings, casually:** when a Tier 1 or Tier 2 trip is in play, say whether now is a sensible
     time to hold a bed that cancels free, knowing how he travels (`chase-rules.md`: lodging, dog-friendly for
     Tier 1), and what the cancellation deadline would force. A suggestion, not a rule.
2. **`live/radar.md`**: append one line, `YYYY-MM-DD | UT … | WY … | CO … | action`.
3. A storm reaching WATCH (or a change to an open call): open or update its `live/<region>-<date>.md`
   from `live/_template.md` before the storm. Whenever you open a `live/` call or name a GO or WATCH day,
   add or update the file's single line under "Dated" in `TODO.md` so it matches the latest call:
   ``**<Day Mon DD>:** verify `live/<file>` (<report mornings>; fallback <the day after>)``, dated the
   morning after the last named report morning (not `storm_window`, which may be storm days), once that
   morning's reports are in (§1 logs station lines "while a storm … is falling, and the morning after")
   (Aybars, Dec 21).
   **Decision log (`live/decisions.csv`; TODO.md item D; from Dec 21 2026).** Whenever the brief or a chat first states, or changes, a GO, WATCH or SKIP for a region with a ski day
   or window, append a `call` row in the same commit, before the ski day (a moved window also writes its dropped days); `time` comes from `TZ=America/Denver date +%H:%M`, never an estimate.
   Every brief from the day after a GO or WATCH final call's asked-about day, until he answers or twice asked, carries one line in "On the radar" (it counts as one of
   its questions): "Did you ski <day> (<call>, <site>)? Where, and worth it 1–5? Any other ski days since the last
   ask?" When yesterday, or a day since the last ask, was a verified 6"+ Colorado morning at a scored stake with no
   Colorado GO or WATCH, that line's last question names it too ("… including <day>, <n>" at <resort>?"): still one line,
   no extra question, and his answer for that day gets its `did` row. Thursday's brief asks the last question alone if nothing was asked that week. The session that gets his reply (a chat, or the next scan reading it) appends one `did` row per day; a
   chat that can't push leaves it in the project memory file for the next scan to copy. No reply, no row.
   **Spot-check:** after appending today's `live/reported.csv` rows, run
   `python3 pipeline/score_forecasts.py --spot-check` (prints today's drawn rows), check each on its second page and
   append the result to `live/reported_check.csv`; a mismatch also gets an `IMPROVE.md` item that day. Draw, pages
   and what counts as a mismatch: `pipeline/score_forecasts.py` header, "Decision log". Neither is a method bump.
4. **Forecast log (`live/forecasts.csv`, append only):** one row per site per storm window you gave
   an amount for today, whatever the amount and whatever the call (GO, WATCH, SKIP or none), Tier 3
   included (Aybars, Dec 17: every forecast is scored; was ≥ 0.15" or WATCH). Window = calendar days MT starting tomorrow or later; water in inches at
   the site's SNOTEL (low–high ≈ 10th–90th percentile); `conf` = the confidence you stated. Repeat
   the row on later days as the call evolves (lead-time scoring needs it). **Snow (the primary score,
   Dec 14):** `snow_ml` and `snow_lo`–`snow_hi` (≈10th–90th) are inches in the resort's own report at the
   site's primary resort (`pipeline/obs.json` "reports"), summed over the report mornings
   `snow_from`..`snow_to`: the same number and mornings the brief gives him ("Wednesday morning,
   Steamboat 3–8, most likely 5" → 5, 3, 8, Wed, Wed). Forecast that stake (Jackson: Rendezvous Bowl; Steamboat: the summit stake), not a summit grid point.
   Where the scored stake has `"water": true` in `obs.json` "reports" (Jackson's Rendezvous Bowl), also
   give `pw_ml` and `pw_lo`–`pw_hi`: the water at that stake for the same report mornings, i.e. the water the
   snow number was built from. The scorecard then shows the water error and the called and observed
   ratios side by side; it does not say which one caused a miss, and neither should the brief on that alone.
   Water at SNOTEL stays in the row as the second measure. Dry days need no row;
   storms that fall with no row show up as misses. The scorer is automatic (obs workflow) and keeps
   every score in an append-only ledger on the `obs` branch. Commit the rows together with the brief
   and its `.inputs.json` (see "Inputs as issued").
   **Single-morning number (Aybars, Dec 21 2026):** when a Tier 3 GO or WATCH (either look) names one best ski day D, 1 to 3 days
   after today, each resort the call names (`site` and `alt_sites` in `live/decisions.csv`) also gets a row for the report
   of morning D alone, the number the 6" grade reads: `source` = `system-day`, `start` = `end` = `snow_from` = `snow_to` =
   D, `snow_ml`, `snow_lo`, `snow_hi` set by judgment like any amount, water and `pw` blank, `method` and `writer` as below. Its
   most likely can't exceed that of a total holding the same morning. If our window is that one morning already, the
   `system` row is this number: no second row. In the brief it stands beside the storm total ("Saturday morning's report
   alone: 8–20", most likely 13", …", from its `band_score.py` line). That report also counts lift hours of D−1 ("may count" where
   `obs.json` calls its hours unconfirmed): if a real share falls then, say so. Snow while the lifts run on D goes in words, with its source, when a short-range read exists; no
   logged number. Scored apart, never in our tallies: `score_forecasts.py` header, "Single-morning calls".
   **Labels (Dec 17):** end every row with `method` = the current version in [Method version](#method-version)
   and `writer` = `<model>/<run>` (same section), e.g. `…,2026-12-22,2026-12-23,,,,m5,fable-5.2/scan`: a row
   with no plot water keeps its three empty `pw` fields so the labels land in the last two columns.
   **Expert rows (Aybars, Dec 17 2026: score the experts against the resort reports like our own rows, Seth
   included, and track OpenSnow's per-resort model numbers; rows count from issue date Dec 18 2026, `EXPERT_START`
   in the scorer).** When an expert gives a number for a scored site's own stake and for report mornings a `system`
   row of ours covers (never for a `system-day` row's one morning), all after today (first morning tomorrow or later: today's report is already out), add a row with the same `site`, `snow_from`..`snow_to`,
   `snow_ml` and `snow_lo`–`snow_hi`; water and `conf` blank; `start`..`end` = `snow_from`..`snow_to` (keeps the
   scorer's key, issued|site|start|end|source, one per row); `method` and `writer` optional. `source`:
   - `opensnow`: the Daily Snow author's stated range for that resort (author in `note`);
   - `nws`: the NWS grid's own 6 h snow steps over the same mornings, made only by code: after the day's own rows are
     appended and before `issue_record.py`, run `python3 pipeline/nws_rows.py --write`. It appends one row per site and
     window we called today, the most likely only, from the whole stored grid (about 7 days, not only the page's table). For a
     window it refuses, no row; copy its "no nws row, …" line into data gaps. Never add
     up the text periods: they print some steps twice, and the scorer counts no row without the script's tag. What the
     number is, what it misses and why: the script's header;
   - `steenburgh`: his Alta-Collins numbers (CLN only);
   - `linden`: Seth's numbers, only when he names a scored resort or its stake;
   - `opensnow-model`: OpenSnow's per-resort numbers (OpenSnow's model, not a forecaster; scored in a block beside
     NBM, not with the experts). One row per resort page read (no call of ours needed), for report mornings
     issued+1..issued+5, made only by code: save the text of the `snow-summary` page's "Daily Forecast" table (first
     day header on, at least five days) and append the row that
     `python3 pipeline/opensnow_row.py <site code> < table.txt` prints, unchanged. If it refuses, no row; say so in
     data gaps. Never the "Next 1-5 Days" total: it covers other hours, and the scorer counts no row without the
     script's tag. What the number is and why: the script's header. Quote no `opensnow-model` score in a brief
     before the first scorecard reading.
   Log it as stated: the middle of a range is `snow_ml` only when no most-likely is given; a zone-wide number or a
   different window gets no row, never a converted one. One row per source, site and window on each issue day.
   The `opensnow`, `steenburgh` and `linden` rows are copied from that day's expert-log rows that meet this rule
   (the `nws` rows come from the grid, above; the discussions' numbers are zone-wide and stay in the log
   only). How they are scored (one-sided bounds, pairing with our row, our slices on each source's own rows, kept
   out of our tallies and slices): the header of
   `pipeline/score_forecasts.py`.
   **Feedback.** Per forecast: when our most likely sits outside the expert's range, or differs from their
   middle by more than a third, the brief says why in one line. Per method: each expert is scored over time
   like NBM, and the monthly playbook review updates "Calibration so far" on their
   `playbook/forecasters/` card from those scores.
   **Expert log (`live/experts.csv`, append only).** Every expert post
   this run read (the effort ladder decides which; this adds no reads) gets its rows, by the rules in
   [Expert log](#expert-log). Commit them with the brief.
5. **Thursdays: the weekly season note** (`live/season-*.md`; ROADMAP §2 asks for it weekly and no run
   wrote it until Dec 14). From reads this scan already made: rewrite **Standing** (base and % open from
   today's snow-report pages; a cell today's page doesn't show keeps its old value and date) and **The bar
   right now**; add the week's storms to the list with their `live/` file or brief; update Chases used,
   Watching, the "Last updated / Next" line and one Weekly log line. Leave the Availability lines alone
   unless `DECISIONS.md` has a newer ruling. Keep it to one page. If Thursday's scan didn't run, the next
   scan does it.
6. If the run noticed a system problem (a source that keeps failing, an input that was read but
   useless, an inconsistency, a missing verification), add one item to `IMPROVE.md`. Most days: none.
7. **Check for skipped steps, then commit** (Aybars, Dec 21). With every row, file and the text written, run
   `python3 pipeline/brief_check.py --issued <today>`. Fix each MISS, or name it in Data gaps; look at each CHECK BY HAND
   yourself; run it again after fixing. It never holds the brief back. Commit and push to `main` (message: `Brief YYYY-MM-DD`), including `live/briefs/<date>.inputs.json`, the picture's two
   `live/briefs/<date>.*.svg` files and the day's `live/experts.csv` rows.
8. Finish with the brief as the final message: the title line, then the GitHub link to the brief file
   (`https://github.com/tefla1337/Storm-chaser/blob/main/live/briefs/YYYY-MM-DD.md`; Aybars, Dec 14), then
   its bold opening sentences (Aybars gets it as a phone notification every day), then, when there is a picture, one
   line `[Our snow forecast, in one picture](<that link>#our-snow-forecast)`; never paste the `<picture>` line here. The file carries the same
   link under its title.

## Afternoon second look (17:17 MT)
Timed for the 12z runs (moved from 3:15 pm with Aybars, Dec 13): the 12z IFS ENS reaches Open-Meteo
~4 pm MT and the 12z Utah plumes post ~4–4:15 pm MT (`plumes` `publish-times.csv`; one came at ~9 pm).
At 3:15 the look saw neither.
**Practice mode until Sun Jan 3 2027 (Aybars, Dec 13): run every day, flagged or not**, to get reps on
the data pulls, the analysis and the format. On Jan 3 ask Aybars whether to switch back to running
only when the morning brief says yes (TODO.md).
- **Trial check:** apply the [short-range triggers](#short-range-guidance-trial) before choosing the
  branch below, including new candidates since morning. If only the trial is flagged, do the
  light look plus the targeted comparison. Skip unrelated subscriber reads. On Jan 3, if Aybars
  renews the trial but the afternoon look goes back to running only when flagged, a short-range
  check counts as a flag (Aybars is leaning toward keeping the look daily; decide Jan 3).
- **Nothing else flagged:** dispatch `flow`, `plumes` and `obs`, read the 12z runs (`trend.md`, `alta.md`, the
  NBM), the afternoon NWS discussions, and `DECISIONS.md` plus the season note's availability lines (Aybars may have ruled on a window
  since the morning; don't re-propose it), and append a short `## Afternoon update`: one line per region
  on what the 12z runs changed versus the morning, whether any call or radar date moved, which runs
  were in, and any pipeline problem seen. Target ~25–40k tokens; no OpenSnow or WeatherBell reads.
- **Other flags:** the full look below.
- Either look, a Tier 3 GO for tomorrow standing: run `avalanche.py` again and paste its line in the update.
- Either look: the afternoon NWS discussions and any new expert post read get their expert-log rows
  (`scan` = afternoon; [Expert log](#expert-log)).

Full look: first dispatch `flow`, `plumes` and `obs` (as in Read), then re-read only what bears on the
flagged window: `flow` `trend.md` and the site's `<CODE>.md`, `plumes` `latest/alta.md` (Utah),
`obs`, the afternoon NWS discussion for that office, and any new expert post. Name which 12z runs
were in; if one isn't, say so rather than waiting.

For either look, append trial results for qualifying windows even if unchanged. Update today's
`## Afternoon update` and any changed storm log, push, and finish with the update, opening with the
same GitHub link to today's brief file (Aybars, Dec 14). If the look states a call not yet logged or changes
one (call, tier, site, best day or window), the same commit gets its `call` row under Write step 3's decision-log
rule, and a Tier 3 best day its single-morning rows (Write step 4): one for each resort the call newly names, and none for
a number that didn't change. If it changes a logged most likely or range, it appends that site and window's new `live/forecasts.csv` row (`writer` ending
`/afternoon`), and after appending any row, run Write's **Band and odds by code** step and paste that
row's line (the last one for its site and window); don't rerun `issue_record.py`. A window with an `nws` row from the morning
gets no second one, on purpose: the first row of the day is the one graded (PR 107). Then, every day, run `python3 pipeline/brief_visual.py --issued <today> --afternoon`, paste the line it prints under the update's
opening sentences, and commit its two `live/briefs/<date>-pm.*.svg` files (the day's newest calls and what moved since the
morning; if it fails, leave it out and say so). Last before the commit, run `python3 pipeline/brief_check.py --issued <today> --afternoon`
as in Write step 7 (a miss you can't fix is named in the update). Finish with one more line,
`[Our snow forecast, in one picture](<that link>#afternoon-update)`, and never paste the `<picture>` line in the message.

## Blind second forecast (Tier 1–2 at COMMIT only)
When a Utah or Jackson storm reaches COMMIT (2–3 days out) for a Tier 1 or Tier 2 trip, before writing
our call: spawn a separate agent with the Agent tool. Give it the region, dates, tier, `cases/INDEX.md`, the data
branches, the playbook, the same covering short-range product links and cycles during the trial,
and the expert posts' URLs, but **not** our `live/` call, the brief, or our
reasoning. Ask for: most likely total and range, best day, ski quality, GO / WATCH / SKIP with
confidence, and the one thing most likely to make it wrong. Log its call as a row in the `live/` file
("Blind second forecast") and in `live/forecasts.csv` with `source` = blind, then write ours. Where they differ by more than a third on totals or on
the call, say why in one line and tell Aybars in the brief. Score both at verification. A few runs a
season; skip for Tier 3.

## Expert log
What the scan keeps from each expert post it read, in `live/experts.csv` (columns: its header), so experts can be
scored (Aybars, Dec 17 2026). Scoring goes through the rows in Write step 4, "Expert rows".
- **Which posts:** every post the run read: NWS discussions, `PMDEPD`/`PMDMRD`, OpenSnow Daily Snow posts, Jim's
  blog, Seth's (and Chris's) posts. One row per number-bearing statement about our regions (snow, water or snow
  level for a place that is or contains a target); a post with none gets one row with the numbers blank.
  OpenSnow's per-resort `snow-summary` numbers are OpenSnow's model, not a post: they go straight to
  `opensnow-model` rows in `live/forecasts.csv` (Write step 4, "Expert rows"), not to this log.
- **One post, one key** (the checker's `post_key`; the only test of "same post", for this rule and the quote
  limit): `source` plus `ref` for NWS/WPC/CPC (the archive path) and OpenSnow (the post id); `source` plus `url`
  (the post's own permalink, not a listing or profile page) for Jim, Seth and Chris. A blank `ref` or a shared
  stamp never makes two posts one. A post whose key is already in the file is not logged again.
- **Log as stated, never convert.** No snow ratio applied, no zone number moved to a site, no range turned into a
  most likely ("8-14" is lo 8, hi 14, `snow_ml` blank unless they name one). Feet to inches is the only
  arithmetic. A zone-wide number keeps `site` blank and the zone in `stake` ("mountains", "upper Cottonwoods").
  `site` only when they name the resort or its stake. One row per expert, stake and window: "6-12 above 8,000 ft,
  2-4 valleys" is two rows.
- **Wording:** "up to 6" is hi 6, lo blank; "6+" or "6 or more" is lo 6, hi blank; "a foot" or "about a foot" is
  `snow_ml` 12; "1-2 feet" is 12-24; "Trace-2" is lo 0, hi 2 with `note` Trace; "an inch or less" is hi 1. Keep
  their words for the window in `window_stated`; the dates are our reading of them. Probabilities and other
  numbers go in `summary` or `confidence`.
- **NWS, WPC and CPC numbers** come from the discussion text on the `experts` branch. `ref` is that product's
  `path` copied whole from the branch's `nws/index.csv`, never built from a time: a corrected or amended product
  carries a suffix (`nws/AFDPIH/2026-12/AFDPIH_202612110049Z_CCA.txt`), and `issued_utc` is the same row's. Not
  on the branch yet: dispatch `experts` and wait for the row. `url` is IEM's own permalink for that product
  (`https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=<PIL>&e=<YYYYMMDDHHMM>`), taken from IEM, not from the
  file name: IEM's time follows the local issue line and can differ from the path's by 1-3 minutes. IEM down: use the
  path's time in the link and say so in `note`.
- **Public repo and copyright (the one home for this rule).** NWS, WPC and CPC text is public domain and is kept
  whole on the `experts` branch. OpenSnow (paid), Jim's blog and Seth's and Chris's Facebook posts: in the repo
  only our own summary, at most one verbatim quote of 25 words or fewer per post, the numbers and the link. Never
  their full text, anywhere in the repo, briefs, `live/` files and cases included.
- **Write** with Python's `csv` module (`csv.writer(open('live/experts.csv', 'a', newline='')).writerow([...])`),
  never by hand. `python3 pipeline/test_experts_log.py` checks the file; run it before committing.

## Method version
Aybars, Dec 17 2026: every row in `live/forecasts.csv` says which method made it and who wrote it, so a change
of method or model splits the scores instead of mixing into them. The scorer prints counted rows by both.
- **`method`: current `m5`.** Versions are `m1`, `m2`, … in order, never reused. Bump to the next number in
  the commit that reaches `main` with a change to how a logged amount is made: a rule card's Rule, When or
  Do line, or its Status, in `playbook/method.md`, `patterns.md`, `model-trust.md`, `sites/` or
  `forecasters/`; or this file's §1 Read (what a forecast reads), §2 Think, or Write step 4 (what a row
  means). Not a bump: evidence tags, Reviewed dates, cases, research, wording that changes nothing done,
  the brief's format, `chase-rules.md` and `decide.md` (they move the call, not the amount), pipeline code.
  When unsure, bump: a needless bump splits a group, a missed one mixes two. The exact files behind any
  brief are in its footer's `main` commit.
- **`writer`: `<model>/<run>`.** Model = family and version from the model ID the run is given, without
  `claude-`, version dotted, lower case (`claude-fable-5-2` → `fable-5.2`, `claude-opus-5-5` → `opus-5.5`);
  `unknown` if the run isn't told, never a guess. Run, one of: `scan` (morning daily scan), `afternoon`
  (afternoon second look), `chat` (a Storm Chaser Project chat), `blind` (the blind second forecaster, with
  the spawned agent's model; on `source` = blind rows only, and those always say `blind`).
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
- Not `research/PLAN.md` §7's replay `method` (`pb-<main SHA>+<model ID>`): that labels replay rows by playbook
  copy; here `m…` maps to its `main` SHA in this log, and `writer`'s model is the same model ID shortened.

## Cost discipline
Text before images; each source read once; no screenshots for reading pages (use page text; the
WeatherBell and trial model charts are exceptions, the trial capped at ~5 images a look); stop when the brief is written. Morning run target:
roughly 50–75k tokens; a day with WeatherBell reads adds ~5–10k.
