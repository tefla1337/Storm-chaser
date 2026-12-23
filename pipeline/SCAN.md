# Daily scan: procedure

Scheduled tasks run this file: the morning scan (~10 am MT, after the expert posts) and the afternoon second look (17:17 MT). Change it here, not in the task prompts. This file is the steps: what to read, run and write. Tiers and rules: `ROADMAP.md` §1–3 (read it). Why a step exists, who decided it, past incidents and the version log: `pipeline/SCAN-NOTES.md`, same headings. **The notes are not part of the scan's read**; open them only when a step is questioned.

## Run order
A checklist of links. It adds no rule; the linked section is the step.

**Morning**
1. [Dispatch `flow`, `plumes`, `obs`](#dispatch-first), first thing.
2. [Always list](#always), with the project-memory sync; [stale or missing branches](#stale-or-missing-branches).
3. [Resort snow reports](#resort-snow-reports) to `live/reported.csv`: ten resorts, [snow since close](#snow-since-the-lifts-closed), [the four named stakes](#the-named-stakes).
4. [Colorado by resort](#colorado-by-resort).
5. What the [effort ladder](#effort-ladder) adds: [signal](#when-a-target-has-a-signal), [storm falling](#while-a-storm-is-falling), [WATCH or higher](#at-watch-or-higher). Its avalanche and road lines wait for item 8.
6. [Short-range trial](#short-range-guidance-trial): provisional call first, then the products.
7. [Think](#2-think): [NWS totals](#nws-totals), [rarity](#rarity), [lookalikes](#lookalikes), then the [draft call](#draft-call-and-live-trips).
8. On the draft call, before it is written up: is a Tier 1–2 trip a [live trip](#draft-call-and-live-trips)? Then its [blind second forecast](#blind-second-forecast-tier-12-at-commit-only) and [avalanche and road lines](#at-watch-or-higher); the **avalanche line for every Tier 3 GO** too, and its roads.
9. [Forecast rows](#write-step-4-forecast-log), [single-morning rows](#single-morning-number), [expert-log rows](#expert-log), [expert rows](#expert-rows); then [timing rows](#when-it-falls) (scaled from the logged total), the words [after the lifts close](#snow-after-the-lifts-close-in-the-brief) and the [trial entry](#after-reading).
10. Lines made by code: `nws_rows.py` ([expert rows](#expert-rows)), [Jackson shadow](#jackson-headline-shadow), [band and odds](#band-and-odds-by-code), [picture](#picture-by-code).
11. [Write step 3](#write-step-3-open-calls-and-the-decision-log): `live/` call, `TODO.md` verify line, **decision-log row**, "Did you ski" line, **[spot-check](#spot-check)**.
12. [The brief](#write-step-1-the-brief), with its [writing rules](#rules-for-the-writing) and a [Days line](#days-line) per region; the [web app's overview](#the-web-apps-overview); [radar line](#write-step-2-radar-line).
13. [Thursday season note](#write-step-5-thursdays-the-weekly-season-note); [system problem](#write-step-6-system-problems).
14. [Inputs as issued](#inputs-as-issued), then **[`brief_check.py` last](#write-step-7-check-for-skipped-steps-then-commit)**, then commit; [final message](#write-step-8-final-message).

**Afternoon** ([section](#afternoon-second-look-1717-mt))
1. [Trial check](#short-range-guidance-trial), then choose the light or full look.
2. Dispatch and read the 12z runs and the **first line of `latest/hours.md`**; light look: `DECISIONS.md` and the availability lines too.
3. **Avalanche line** for a Tier 3 GO for tomorrow.
4. [Expert-log rows](#expert-log).
5. New or changed call: a trip now [live](#draft-call-and-live-trips) for the first time gets what it would in the morning; then **decision-log row**, single-morning rows, new forecast row, **band and odds by code**.
6. [Timing rows](#when-it-falls) and the words [after the lifts close](#snow-after-the-lifts-close-in-the-brief); the [trial entry](#after-reading), even if unchanged.
7. `## Afternoon update`, with the picture; the [overview's](#the-web-apps-overview) sections that changed.
8. **`brief_check.py --afternoon` last**, then commit and the final message.

## 1. Read (text first, images last; read each thing once)

### Effort ladder
Read by how close and how compelling a storm is, and by its tier (ROADMAP §4). Details for each rung: the sections below.

| Radar state | Read |
|---|---|
| Every day | The [Always](#always) list. |
| Dry for the period | Nothing more. |
| Storm signal 3–10 days out | + Colorado plumes for sites with a signal within 5 days, + WeatherBell multi-run QPF (AIFS + ECMWF ENS) at Alta/Jackson, + [Seth](#when-a-target-has-a-signal) on his own trigger |
| WATCH (4–6 days) or Tier 1 possibility | + WeatherBell member view, + lake effect (Utah), + rarity and lookalikes (Think) |
| COMMIT (2–3 days) | + all expert posts, the short-range trial for covered phases; for a [live trip](#draft-call-and-live-trips) (Tier 1–2) also the avalanche and road lines and the blind second forecast |
| EXECUTE (0–1 day) | + lift ops and terrain-opening notes, timing rechecked against observations, roads on departure morning; Colorado day-before trial at both scheduled looks |

### Dispatch first
**First thing every scan: dispatch `flow`, `plumes` and `obs` once each:** `for w in flow plumes obs; do gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/$w.yml/dispatches -f ref=main; done`

Then read the playbook and experts, and fetch the branches ~5–8 min later.

### Always
- **Playbook:** `playbook/decide.md`, `patterns.md`, `model-trust.md`, `chase-rules.md`; `playbook/sites/` for any region with a signal.
- **`DECISIONS.md`** (last ~2 weeks). Sync: read the project memory file `/projects/01a26305-bd18-777f-98e1-c9274386a280/areas/storm-chaser.md` (not in this repo; use the run's own memory or file tool; not found: say "project memory not read" in Data gaps and go on); any decision there that's missing from `DECISIONS.md` gets a line (dated as the memory says, "via chat"), committed with the brief. A `Decision log row:` line there goes to `live/decisions.csv` ([Write step 3](#write-step-3-open-calls-and-the-decision-log)).
- **`live/`:** open (unverified) calls, the latest `live/season-*.md` if any, the last two briefs in `live/briefs/` (for "changed since yesterday").
- **Generated branches** (`git fetch --depth 1 origin <branch>`, then `git show FETCH_HEAD:<path>`):
  - `flow`:
    - `latest/trend.md`, `latest/summary.md` (6-hourly detail `latest/<CODE>.md` only if needed). A 06z/18z IFS header says where the older run takes over.
    - `latest/nbm.md`: NBM by ski morning. Its water is given only within 36 h of the run, and a "–" after that is not a dry day: for later days quote NBM's snow alone and take water from the ensembles, never from an older page, the stored runs or NBM's snow divided by a ratio. The "Gauge check only" line is for the scorer, never a forecast's number.
    - `latest/nws.md`: NWS point forecast: grid issue time, STALE flag, 6 h table through day 3, text periods.
    - `nbm.md` and `nws.md` read Copper, A-Basin and Winter Park at the resort, not the plume site the flow and plume pages use (each page names its point).
    - `manifest.json` (`flow_status`, `nbm` and `nws`): each model's run, fetch time and any site that failed.
    - 700 hPa terrain: a summary title marked "regional flow" (JHRV, STORM) means 700 hPa runs below that summit: quote its wind as regional flow, which is what the P6 rules were built on, not as a summit wind. "Under the model's ground" (CABTP, SCEC2, CO070 on most days) means no 700 hPa wind or temperature exists there in that model: don't cite one for those sites; use the nearest site with real flow and say so.
  - `obs`: `latest/obs.md`, and the top of `latest/scorecard.md` (snow at the resort first, water at SNOTEL beside it; ~10 lines each). If a site or lead time runs consistently high or low against the resort's report, or the NBM is beating us there, adjust today's call for it and say so in the live call. Ignore it until a slice has ~5 storms.
  - `climo` (weekly): `latest/climo.md`, only when something is at WATCH or higher ([Rarity](#rarity)).
  - `research-data`: `rarity/resort_windows.md`, only when something is at WATCH or higher ([Rarity](#rarity)); its run date is at the top.
  - `plumes`: `latest/alta.md`, `manifest.json` (newest complete run).
  - Not read by the scan: `obs` `aspen/`.
- **NWS discussions**, newest issuance each, updates included (IEM: `retrieve.py?pil=AFDSLC&limit=3&fmt=text`); give each part its own "Issued" time; an earlier one only if it has no discussion section: AFDSLC, AFDRIW, AFDBOU, AFDGJT.
- **Pattern discussions** (IEM): `PMDEPD` (WPC, days 3–7), `PMDMRD` (CPC 6–10 / 8–14).
- **IEM down:** read either kind from the NWS raw-text server (URLs: `fallback` in `pipeline/experts.json`; newest issuance only; earlier ones are on the `experts` branch, `nws/index.csv` sorted by `issued_utc`; not there: use the newest saved and say so in data gaps). Never take discussion text from api.weather.gov (it drops dashes: "2–4" can read "24").
- **OpenSnow**, built-in browser (signed in), latest post text, ~6,000 characters each: `utah` (Evan), `jacksonhole` (Alan), `colorado` or `winterpark` (Joel), `aspensnowmass` (Sam). Paraphrase only.
- **Jim Steenburgh's blog:** only if there's a post in the last 3 days.
- **Plume images, last:** `ens/<run>/CLN.png` (Alta) and `ens/<run>/JHRV.png` (Jackson). Read the GEFS vs ECMWF split in the top panels; the Alta numbers cover the rest for Alta.
  - **Every family amount quoted between two mornings comes from `python3 pipeline/fam_total.py JHRV 2026-12-25 2026-12-27`** (site, first and last report morning; writes nothing). Run it for each of the seven sites it reads whose family amounts you quote: CLN, JHRV, STORM, CABTP, SCEC2, CO070, SMASS. Quote its "For the brief" words, any range (never one number picked from it), "can't be told apart" and STALE mark with them. "Changed since yesterday" comes from its earlier-runs lines, not from an amount in an older brief; where they print a range, say no change can be read.
  - The afternoon look uses the same command. If it prints "A NEWER RUN MAY BE UP", check `plumes` for that picture: its amounts can't be quoted until the command reads that run, so name the run the figures are from.
  - The picture is for the shape, the spread and whether there are two clusters, never for an amount between two mornings. If the command refuses, or gives a family no figure, say so in data gaps, and mark any amount still read off the picture "read by eye".
  - If `latest/alta.md` says **SKEW**, open the plume image. Name a family only from the image or `fam_total.py`.
  - Two clusters in the image: give them separately for the days they differ, never the blended P50 or P90. One: the blend stands.
  - `fam_total.py` prints **SPLIT**: the ensembles' one number is the middle it gives, by the card "ECMWF and GEFS far apart" (`playbook/model-trust.md`), unless a NW-flow card it names applies. Run it on the mornings of the total you will log. Name both families and the middle in the brief.
  - The IFS · GEFS column in `flow` `trend.md` says which days the families differ on the raw grid; don't take the wetter family from it alone.

### Stale or missing branches
If another generated branch is missing or stale (newest commit older than ~18 h, or no `latest/`; `climo` only after ~8 days):
- Dispatch its Action once: `gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/<flow|obs|plumes|climo>.yml/dispatches -f ref=main`
- Do the other reading and check back after ~5 min. Still nothing: say so in the brief's data-gaps line.
- Don't run the fetchers from the cloud shell instead: Open-Meteo resets connections from here.

### Colorado by resort
Whenever Colorado has snow in the next 5 days:
- Built-in browser, `opensnow.com/location/<slug>/snow-summary`: `steamboat`, `winterpark`, `arapahoebasin`, `copper`, `snowmass` (Aspen). Take the next-5-day total, the per-day lines and the "Daily Forecast" table (for the `opensnow-model` row, Write step 4). Trust the numbers, not the per-day prose (machine-written, can oversell).
- Also read the Colorado plumes in one image (`python3 pipeline/plume_montage.py <run> <scratch>/co.jpg`, no need to wait for `trend.md`; run `git fetch --depth 1 origin plumes` right before it, since it reads `FETCH_HEAD`) and note where ECMWF and GEFS differ per resort; the amounts come from `fam_total.py` ([Always](#always), "Plume images, last").
- The brief gives one line per resort, not Joel's regional range (it hides splits): its amount, or a dash.

### Resort snow reports
**Every scan**, built-in browser, `opensnow.com/location/<slug>/snow-report`: Alta, Snowbird, Jackson Hole (`jacksonhole`), Grand Targhee (`grandtarghee`), Steamboat, Winter Park, A-Basin (`arapahoebasin`), Copper, Snowmass, Aspen Highlands (`aspenhighlands`).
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
- **In the brief:** Steamboat always gets both numbers, summit and mid-mountain (a poor mid-mountain number means an elevation-driven storm). Jackson: give Raymer beside Rendezvous Bowl whenever they are far apart (4"+ and a third of the larger): Raymer well above the bowl usually means wind in the bowl.

### When a target has a signal
- **Colorado plume images:** one montage, not five images ([Colorado by resort](#colorado-by-resort)). Targhee (GTFM) only if Aybars asks: Jackson stands for it.
- **WeatherBell multi-run (lane E)** when Alta or Jackson has a storm signal 3–10 days out. Built-in browser, signed in. Per site, two images: Multi-run Total QPF from the ECMWF ENS and the AIFS ENS. Each row is one run, newest at the top, so read the drift: growing, steady or shrinking, and whether it's the timing or the amount that moves. Use QPF, not WeatherBell snow. Codes: [WeatherBell](#weatherbell-how-to-read-it).
- **Seth Linden** when Colorado has snow in the next 5 days or a Colorado storm is at WATCH. Claude in Chrome (Aybars is signed in), his main page **`facebook.com/SethsWeatherReport`**, not the group.
  - One JS call after the page loads: click the first few "See more" buttons (`div[role="button"]` with text "See more"), then read `innerText` of the first 3 `div[aria-posinset]` posts (strip the "Facebook" filler). Each post starts with a stamp like "12/11/26 9:45pm".
  - Take posts from the last ~24 h, plus his map if one has it (one screenshot of the image only). No feed scrolling beyond that.
  - Fallback: `sethsweather.com/weather-report` (lags by a day or more).
  - Paraphrase. Log his call in the open Colorado `live/` file so it gets scored.

### While a storm is falling
While a storm with an open `live/` call is falling, and the morning after (Utah or Jackson): OpenSnow `location/<alta|jacksonhole>/weather-stations` page text: new snow in the last 12 h and 12–24 h at the plots the forecasters verify on (Alta-Collins; at Jackson, the mountain stations listed there). Log one line per morning in the open call. The page only shows 24 h, so don't skip a morning.

### At WATCH or higher
(`decide.md` stages)
- **Lake effect** (`plumes` branch `latest/lake-effect.md`) for Utah.
- **WeatherBell** Member View & Mean, Total QPF, ECMWF ENS (`indiv_qpf`), for the WATCH site: are the members one cluster or two (hit vs miss)?
- **Avalanche centers**, once the draft call is made, for a [live trip](#draft-call-and-live-trips) and **every Tier 3 GO** (CAIC): one line per zone as a closure and late-opening signal. UAC Salt Lake, Bridger-Teton, CAIC. Paste the line `python3 pipeline/avalanche.py <site code>` prints, unchanged. The rating that counts is the one for the ski day.
- **Roads**, for a [live trip](#draft-call-and-live-trips): one line per planned route from the official page (Colorado `www.cotrip.org`; Teton Pass and I-80 in Wyoming `www.wyoroad.info`; SR-210 `cottonwoodcanyons.udot.utah.gov`; Utah's I-80: UDOT, no page set): status, time checked, next scheduled update. Refresh it on departure morning. Tier 3: the evening before and the morning of (earlier, the line says when it will be read).
  - The line goes next to the call, not in the footer; if the status can't be read, write "route status unavailable" there.
  - An open road now is no promise it stays open in the storm.

Not automated: Chris Horner, terrain-opening notes. Use them if Aybars has pasted something into the repo or the Project.

### WeatherBell: how to read it
- Page: `https://maps.weatherbell.com/view/meteogram?t=meteogram&p=<product>&pr=<model>&d=<station>`. Load it, then get the chart's URL with page JS: `[...document.images].map(i=>i.src).filter(s=>/meteogram/.test(s))`. Replace the page body with the image in one JS call (`document.body.innerHTML='<img src="…" style="width:100vw">'`), then take one screenshot (~1.5k tokens). Don't open the image URL (it downloads) or screenshot the page around the chart.
- Products: `total_precip_multirun` (Multi-run Total QPF), `indiv_qpf` (Member View & Mean, Total QPF). Models: `ecmwf-ensemble`, `ecmwf-aifs-ensemble`.
- Stations (valley airports are proxies, so read trend, not amount): Alta `ATAU1`; Jackson `KJAC`; Targhee `KDIJ` (Driggs); Winter Park `K0CO` (Berthoud Pass); A-Basin `COET` (Eisenhower Tunnel); Copper `COVP` (Vail Pass); Steamboat `KSBS`; Aspen `KASE`.
- Cap: 6 WeatherBell images per run. Colorado only if Aybars asks.

### Short-range guidance trial
Runs through the January 3, 2027 review. Skip dry periods, dates already ruled out and sites that cannot change the choice. Keep the normal forecast and logging rules.

**Which sites: on by default.** A Tier 1–2 destination at COMMIT or EXECUTE. For Tier 3, the Colorado resorts the morning brief names as tomorrow's candidates: the two leading options, or one if there is no contest. That includes a weather SKIP whose reopen condition the brief states. List them in the footer (`Short-range check: …`, or `none` with the reason, e.g. the storm starts after the RRFS's 60 h end). If Aybars adds or drops sites in any chat, that holds until he changes it (log it in `DECISIONS.md`). Don't ask and wait: run the checks on the listed sites.
- **Tier 1–2:** At COMMIT (2–3 days out), check the phase that could change GO / SKIP, arrival or the best day. Recheck at the afternoon look while that choice is open. At EXECUTE, update the timing against observations, access and lift reports. Keep the second call blind.
- **Tier 3:** Compare snow before opening vs during lift hours, snow level and wind at peak rates. A GO that rests on lift-hours snow is a storm day: follow `playbook/chase-rules.md`, "Storm days" (before first chair, to noon, after noon, and the heaviest hours, with source and run). Mark **Afternoon look: light + trial** even if the morning verdict is a weather SKIP with a stated reopen condition, and revisit at 17:17 MT before settling the destination or skipping. A trip first identified in the afternoon gets one check then. Keep the existing road checks. Do not promise a later evening or pre-departure run.

**First, write down the provisional call** (site, window, verdict, most likely amount) in the storm log, or in the brief's data notes if there is no log, *before* opening any short-range product.

**Then read, in this order, within the cap** (about 5 images per look at most):

| Product | Where | What for | Cap per look |
|---|---|---|---|
| RRFS Snow Ensemble plume (6 members, 60 h on 00/06/12/18z) | `plumes` branch `rrfs/<run>/<CODE>.png`; newest run in `manifest.json` `products.rrfs` | Timing, hourly snow, SLR, wet-bulb line vs the station elevation, member spread | 1 per listed site (2 max) |
| HRRR / HRRR-Snow (48 h on 00/06/12/18z, 18 h otherwise) | weather.utah.edu `t=hrrrext`, `t=hrrrqsf` | Arrival, peak hours and wind for the decisive phase at the resort | 2 frames |
| Deterministic RRFS (84 h) | weather.utah.edu `t=rrfsext` | Tiebreaker only, when HRRR and the RRFS ensemble disagree on timing | 1 frame |

- **HRRR and NBM snow by the hour, as text:** `flow` branch `latest/hours.md`, the Colorado day-trip resorts, Alta and Jackson, this ski day and the next (no image slot used). Read it for when the snow falls; a frame is then only for wind, arrival or another site. "missing" or "part" is a gap, not a dry spell.
- **Which RRFS run:** each site's newest from `manifest.json` `products.rrfs.latest_by_site`, not `latest_complete_run`. Runs post ~5 h after their start: the morning scan usually has 06z (12z lands near 10 MT), the 17:17 look 18z. Check that run's actual age even if the archive job just ran: if it is more than ~12 h old or missing, open the live page once and say so in data gaps.
- **More sites than plume slots:** give the slots to the site with the nearest decision deadline, then to the one where a check could change the call. Log each deferred site as `deferred` (not `unchanged`), with the reason. At 17:17 the starting point is the morning's already-informed call: grade only what the afternoon read changed.
- **Elevation:** read the grid-point elevation in the plot header; it can sit hundreds of feet off the site.
- **Hours:** extended cycles start at 00/06/12/18 UTC. Convert target hours to UTC using the date in `America/Denver`. Use the newest available run covering the **relevant phase**, checking the actual last valid hour: a newer short run can miss tomorrow morning. Compare the same valid hours and quantity. If coverage ends mid-storm, label the overlap and retain longer guidance for the rest.
- **Never** treat missing hours as zero or compare different accumulation periods. Use only plots available at decision time. Avoid rereading an unchanged chart. If stale, unreadable or out of range, record the gap and proceed without waiting. Do not credit an expert's model reference as a direct read.

#### Weighing it
(`model-trust.md`, "Inside 60 hours".) Timing evidence and amount evidence are separate:
- *Timing* (arrival, peak hours, end, snow-level drop, wind at peak rates): RRFS and HRRR carry substantial weight. If timing moves snow from after opening to before it (or the reverse), change the ski window even when the storm total stays put.
- *Amounts*: move the most likely value, or widen the range, only when the comparison uses the same quantity (water vs water, snow vs snow), a comparable elevation (check the grid-point heights) and the same valid hours. Write down the physical reason and the corroborating evidence (e.g. HRRR accumulated water for the same hours, the Utah ensemble's upper members, NWS or an expert). An outlying RRFS mean alone triggers a closer look, not a change. Two HRRR frames of arrival and wind say nothing about amounts.
- *Stale anchor*: when the Utah Snow Ensemble is stale or missing (data gaps), use the freshest guidance for the range and state confidence a notch lower; say which anchor stood in.

#### After reading
Record one compact `Short-range trial` entry per look in the storm log (or the brief's data notes if no log exists):
- Site, check time MT, product and cycle UTC, valid window MT or gap, what the RRFS ensemble showed (mean and spread for the window, timing of the peak), provisional → final call and what changed or stayed unchanged. Write the numbers into the entry.
- Identify the specific evidence for any revision. A single band placement or large deterministic snow total is insufficient. Use the existing “Moved the call” line for material changes.
- End the entry with one line naming the plumes it read, `runs: rrfs/<YYYYMMDDHH> <CODES>` (add `; ens/<run> <CODES>` for a Utah Snow Ensemble plume opened in an update; no plume read, no `runs:` line); the storm archive keeps exactly those runs for that storm's log.
- An afternoon update never edits the morning row or its issue record: a revised number is appended to `live/forecasts.csv` as a new row.

#### When it falls
At either look, for each Tier 3 candidate day inside 60 h and each resort in play there whose timing this run read hour by hour (the RRFS plume or HRRR), append one row to `live/timing.csv` (hours and columns: its header). NWS or NBM 6 h steps can check a split but can't make one.
1. Read the source's snow in each block, the part of the first one that falls by 5 am (4 pm to 5 am, column `to_report`), and its total over the report mornings of our logged total that holds the day (5 am the day before the first report to 5 am of the last). For the RRFS, take them from the saved chart rows once the run is there (`runs-2026-27` `rrfs/<YYYYMMDD>.csv`, member `mean`, var `snow_utah`, a `verified` status, running total by `valid_utc`; 4 pm = 23Z, 9 am = 16Z, 5 am = 12Z in standard time), else off the plume. HRRR (the hour table in `flow` `latest/hours.md`) only if that page holds every hour of the total and of all three blocks: it starts at 4 pm the day before its first ski day, and has after close for that day only. Else take the RRFS as above; a block that is missing or part is never entered as 0. Hours before the run started come from the previous run. If the run ends before a block does, use a longer one.
2. Factor = our most likely ÷ that total. Multiply all three blocks and `to_report` by it, the parts outside those mornings too, and round to the half inch. If only the 5 am value can't be read, leave `to_report` blank.
3. If the factor is below 0.5 or above 2: use the next hourly source, or write no row. With no logged total for the day, write no row.
4. Move a block (`to_report` with it) off that result only for a named reason (e.g. HRRR brings the burst in three hours later).
5. `basis`: source, run, its three blocks, 4 pm to 5 am part and total, the factor, any reason from step 4.

Two ski days in a row: the first day's after close is the second day's before first chair, same number. When the afternoon look changes the total or the timing, it writes a new row. No hourly read: no row, and no guess from the storm total. The brief's words on first chair and lift hours use the same numbers. On a storm day, also split lift hours at noon in words, from the same hourly source and factor; no new column. `brief_visual.py` draws the row and names any it refuses (nothing is drawn in its place): add a corrected one.

#### Snow after the lifts close, in the brief
At both looks, for each Colorado day-trip resort in play (a Tier 3 GO or WATCH, or a named candidate day) inside 60 h; else nothing. No new amount is judged; the 6" grade stays on the 24 h.
- **Forecast:** beside our number for that morning's report, how much falls after the lifts close (4 pm to 5 am): `Winter Park: 6" on Tuesday's report, about 4.5" of it after the lifts close`. First the [single-morning number](#single-morning-number), then the newest timing row's `to_report`; if that is as much or more, "all or nearly all of it after the lifts close", no number.
- **No single-morning number** (a candidate only): give the total and its mornings, then `about 3.5" of it after the lifts close, by Tuesday's report` (same cap). No row for this.
- **No timing row, or `to_report` blank:** "after the lifts close: timing not read". Never a guess, a 0 or a share.
- **Winter Park, Snowmass:** say once, "stake cleared at 4 pm, so its morning number may already be mostly or only snow since the close" (`obs.json`).
- **Reported,** in the morning brief: `Copper: 7" on the report, about 5" of it after the lifts closed`, from `snow_since_close` (Steamboat: the summit's). The others, once: "since the close: not published".
- **Two resorts close on 24 h** (each one's most likely is inside the other's range): name which has more after the lifts close. Information, not a rule for the pick; if either wasn't read, say they can't be compared.

#### RRFS rows in the scorecard
The scorer builds the RRFS and HRRR rows itself. Nobody logs RRFS rows in `live/forecasts.csv`.

#### At verification
- Compare the provisional and revised choices with observed timing, reported snow, wind and openings, including SKIPs. Where the log has them, set the RRFS ensemble's numbers beside the Utah Snow Ensemble's and ours.
- Record helped / hurt / unchanged / unknown and why. Count unavailable products separately.
- Where no storm log exists, use the next brief's “How we did” section when comparable reports arrive.
- End the extra checks after January 3 unless renewed. Draw no conclusion about Tier 1–2 from the sample through Jan 3.

## 2. Think
Follow `playbook/method.md`: big picture, phases, which tools to trust, a range with a most-likely value and confidence, ski quality, then the chase call against the Colorado baseline and the season so far. Apply the [effort ladder](#effort-ladder). Rules are defaults, not vetoes: surface a possibly great storm as a WATCH rather than filter it out.

### NWS totals
An NWS total over several periods comes only from the grid's 6 h steps, never from adding text periods (they print some steps twice).
- For any stored site and report mornings, before any row exists, out to about 7 days: `python3 pipeline/nws_rows.py --total JHRV 2026-12-25 2026-12-27` (writes nothing). If it refuses, there is no total.
- Late in the day it may add a second line, NOT THE NEWEST GRID, with the newer grid's PARTIAL total: quote the first with its issue time, and the partial only as partial.
- A single period may still be quoted as printed.

### Rarity
For anything at WATCH or higher: a simple read of how rare the cycle is in an average season, ski quality first. At a resort in the resort-window table the two parts come from two sources; say which is which. Neither read is a trip threshold.

**How rare: resort snow** (the resorts in `research-data` `rarity/resort_windows.md`; definition and rule 7: `pipeline/RARITY.md` §5, "Changed again: fixed windows").
1. Take the forecast's most-likely total in the resort's report (`snow_ml`, the same inches as the forecast log).
2. Pick the window by the forecast cycle's length: 1–3 days → the 3-day table, 4–5 → 5-day, 6–7 → 7-day; a longer cycle uses its best 7-day stretch against the 7-day table, and the brief gives the cycle's length beside the label.
3. **If that window's "all complete seasons" set prints percentile marks (p10 to p95), lead with the percentile:** the highest mark the total reaches and the next one up, e.g. "between about the 80th and 90th percentile of Alta's 6"+ 5-day storms", never one interpolated figure; at or above the highest mark printed, say "at or above" that mark's own percentile (not the 95th when p95 prints "none").
4. Then the tier: compare with that window's cuts under "all complete seasons" and say which marks (notable, rare, very rare) the total reaches. At or above a cut means at least that tier. Below a cut does not rule that tier out (a forecast is ranked by its own percentile, and just under the cut it can already reach it): say "just under the rare mark", never "not rare" or "not top 3%". With no marks printed (a page from before the rerun, or a set too small) give the cuts read alone, worded the same way.
5. The season check adds scale: at or above its median best, "at least the size of the median season's best 5-day stretch".
6. Read `snow_lo`–`snow_hi` the same way, in words ("reaches the notable mark, the rare mark at the high end").

**Stake mismatch:** the table counts each resort's headline, but `snow_ml` is our scored stake (`pipeline/obs.json` "reports"). Where they differ (Jackson: Rendezvous Bowl vs a headline that leans to the snowier plot; Steamboat: summit vs the mid-mountain headline), rank a headline forecast if the brief has one; otherwise call the read a proxy ("about the rare mark, on our stake against the resort's headline record") and give no tier or percentile.

**Caveats, in words:**
- The all-seasons set warns the very-rare tier rests on fewer than 3 windows: call very rare a rough mark.
- The table says a cut changes tier without 2025–26 and the forecast sits near that cut: note it lightly.
- The page names that resort and window under "Gap share above 15%" (on a page without that list: its "windows skipped for gaps" line shows a large share): say its percentile and tier are less sure.

**What kind of rare, and sites not in that table:** from `latest/climo.md`.
- Put the forecast in the same units (Alta: light snow, i.e. snow at ≤10% density, over 3 or 7 days; other targets: cold new snow, i.e. settled-depth gain at the SNOTEL on days averaging ≤28 °F, roughly half the forecast upper-mountain inches in a cold storm). Tier both the ski measure and water, and give one two-part label, how rare and what kind of rare: "rare ski storm", "notable ski storm (water rare)", "very rare wet storm (ski quality common)".
- Never call a big wet storm common: it's rare, just the wrong kind. Forecast wind (P6) can knock the ski side down a tier. Don't estimate the chance it's the season's best.
- At a resort in the resort-window table, its tier is the "how rare" and the climo tiers say only what kind (ski quality vs water, cold vs wet), e.g. "rare at Alta by resort snow; a cold, light-snow storm (water notable)". Resort snow stays the size reference. When the marks differ, name the measure and window separately (Alta-Collins light snow at Alta, SNOTEL cold new snow elsewhere, or water as applicable).

### Lookalikes
(`cases/INDEX.md`.) Only for a region with a storm within ~10 days. Read that region's rows (not the whole file). Match the storm's phases on the left-hand columns: type and flow first, then 700 mb temperature, track, ensemble families, season stage and base (the flow lane gives these for the coming storm).
- 700 mb: use the **700 mb archive** column (archived short-lead model output, not a measurement). At the Colorado pass sites 700 mb lies under the model's ground on most days, so read those as regional; the case-text 700 T is coarser still.
- Old cases often leave track and families blank; match on what's there and say how close the match is.
- 7–10 days: one line at most ("lookalikes: …, they suggest …"), no case files opened.
- WATCH (4–6 days): open the 1–3 closest case files.
- COMMIT and the day before (1–3 days): match phase by phase on which tool or forecaster was closest.
- What they do: widen the range and name the upside or downside, pick the tool to trust, say how it might ski. The rule cards set the most likely number. Exception: when three or more close lookalikes from different seasons agree on a direction, they can move it; say so and log it in `live/` like a rule override. Read the **Filed** column: busts and chases are over-sampled.
- No close match is information too: say so and hold confidence a notch lower.

### Draft call and live trips
End Think with a draft: each site's most likely and range as they will be logged ([Write step 4](#write-step-4-forecast-log)), and GO, WATCH or SKIP for each window. Then, for every Tier 1–2 trip whose first ski day is 3 days away or less, until it ends, ask in each day's brief whether it is a **live trip**:
- **Live:** the draft call is GO or WATCH; or it is SKIP, but the top of the range still reaches the low end of the inches in `chase-rules.md`, "Target conditions for a Tier 1 or 2 trip". **Not live:** any other SKIP, or a window he has ruled out.
- **Which range:** `snow_lo`–`snow_hi` of today's `system` row at the trip's best site for the trip's report mornings (two such rows: the higher top). It holds only snow still to come, from tomorrow's report on; never add what has already fallen.
- **2–3 days out, live:** the avalanche and road lines ([At WATCH or higher](#at-watch-or-higher)) and, the first time, the [blind second forecast](#blind-second-forecast-tier-12-at-commit-only).
- **0–1 days out:** the same test on that day's draft. Live: the two lines, but no blind forecast is started this late. Not live: neither line, even if it was live before.
- Everything else in the [effort ladder](#effort-ladder) goes by days out, live or not.

## 3. Write

### Write step 1: the brief
**`live/briefs/YYYY-MM-DD.md`** (date in MT). Model: an OpenSnow daily post (Alan, Evan), but for his project. Talk to him first, then the quick list. Sections:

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
like: the same point and window the call used. When only the resort number is in, say the comparison is rough.

## Colorado · ## Utah (Alta/Snowbird) · ## Jackson (JHMR · Targhee)
Every region always gets a section (a quiet region can be one short paragraph). Each call's full reasoning
lives here, once. Prose: what's coming, my call and the reasoning, where I agree or disagree with the experts
and why, the uncertainty and what would change it, confidence vs normal, ski quality (density, wind, terrain
open) and a short season line, then `**Days:** ...` starting its own line ("Days line" below).
Per-resort amounts (bullets are fine) with the best morning. Order the regions by what matters today.

## On the radar
Quick list, no reasoning: `- **Tue 12/29 · Colorado (Tier 3): GO.**` (date, region and call in the bold), then what's
needed from Aybars / when we decide, and "see Colorado".

---
Afternoon look: full / light / light + trial, and why (it runs daily through Jan 3) · Short-range check: <sites> or none · Data gaps · Read today: sources, one line.
Moved the call: the one or two inputs that changed a call, range or radar date today (input → what moved), or "nothing new".
Inputs as issued: <HH:MM>Z · flow IFS/AIFS <cycle> (IFS own data to <time>), GEFS/AIGEFS <cycle>, WN2 <cycle> · NBM run <HH>z fetched <HH:MM>Z · Utah ensemble <cycle> · obs as of <time MT> · SNOTEL for logged sites: <triplets> · main <short SHA>
```

#### Data gaps
From `flow` `manifest.json` (`flow_status` sites_missing; `nbm` status and fetch time), the plume manifest's newest complete run, and any stale notice at the top of `alta.md`. For any input older than ~12 h or missing for a site, give its age and the decision it holds back (e.g. "no ECMWF for JHRV this cycle: Jackson Tuesday wind from GEFS/AIFS only").

#### Jackson headline shadow
A scored test, not the call. After appending today's rows and before `issue_record.py`, run `python3 pipeline/jackson_shadow.py --write`.
- It prints a line: paste it unchanged as the last line of the Jackson section; it moves no number, range or odds of ours and no row we log.
- It prints nothing: the brief says nothing about it. Its message says no 06z run was stored: name that in Data gaps.

#### Band and odds by code
After appending today's rows and before `issue_record.py`, run `python3 pipeline/band_score.py --issued <today>` and paste each site's likely band and odds (or "n/a") from its line unchanged; never work them out by hand.

#### Picture by code
Once today's `live/forecasts.csv` and any `live/timing.csv` rows are in, run `python3 pipeline/brief_visual.py --issued <today>`, paste the one `<picture>` line it prints unchanged under "Our snow forecast", and commit the two `live/briefs/<date>.*.svg` files with the brief.
- If a row is corrected before the commit, run it again. If it fails, leave the section out, say so in Data gaps and send the brief.
- The afternoon look draws its own; this one stays as issued.

#### Inputs as issued
After appending today's rows to `live/forecasts.csv` and just before committing, run `python3 pipeline/issue_record.py`. Paste the line it prints as the footer, and commit the `live/briefs/<date>.inputs.json` it writes with the brief. If the script fails, write the line by hand from the manifests and say so in the data-gaps line.

#### Rules for the writing
- **Every number has a source and a time window.** "18" at Alta" alone is not allowed: say whose number and from when to when.
- **An NWS total over several periods** follows [§2's rule](#nws-totals): quote what `nws_rows.py` prints, with its grid issue time.
- **Reported snow = what the resort reports**, read from OpenSnow's `location/<slug>/snow-report` ("reported by the resort"; per-day history under "Show Snowfall History"). Not experts' recaps (secondhand), not SNOTEL. SNOTEL and Alta-Collins stay for scoring and the `live/` files.
- **Sources with discretion:** name a source when it matters (they disagree, one is notable, or they all agree), not as a bracket after every number. Plain words for models ("the European ensemble"), no codes; the National Blend of Models is always "NBM", never "the Blend".
- **Snow amounts: range, most likely, likely band and odds** of 6", 12" and 18"+, by the rule in `playbook/method.md` §4 as `band_score.py --issued` prints it (above), e.g. "Tue + Wed combined: 11–30", most likely 18", likely 14–24". Odds (est.): 12"+ 85%, 18"+ 50%, 24"+ 25%." A 6"+ total first due 4 to 9 days out is never quoted as a range alone, in the opening either: its likely band and odds go with it. Name the window the odds cover; "n/a" when the rule's 0 < low < most likely < high doesn't hold. The log row stays as it is (`snow_ml`, `snow_lo`, `snow_hi`).
- **Explain the thinking:** why I sit where I do vs OpenSnow, NWS and the models; what I'm unsure of.
- No verdict line for its own sake; say "this is the trip" only when the setup earns it.
- **6"+ calls at Alta or the Steamboat summit:** until six such days are scored, say beside the number that the three biggest reports so far came in at about double our call, two of them three-morning totals: n = 3, a pattern, not a rule, and it moves no number.
- **Our number above NBM the day before:** name the evidence for it (`model-trust.md`, "NBM calling 6"").
- **Length:** whatever the day needs. A quiet day is not a short brief: it still covers the synoptic setup (ridge or trough, how long it holds), the long range and what the experts say about it, and the Days lines. Phases, member counts and table-level model detail still go in the `live/` call, not the brief.
- **Questions:** ask Aybars at most one or two, in "On the radar". A question asked twice with no answer is not asked again: state the default you assume and go on. The "Did you ski" line keeps its own rule (step 3).
- **Tier 1–2 items: give my own call before any question:** "In your shoes: I'd go / I'd save the trip", with the reason, including what spending one of the season's few trips costs at this point in the season (`chase-rules.md`, season-level bar). Then ask.
- **How rare, in conversation (no fixed percentile bar):** for a storm worth talking about, give the cycle's rarity at the resort (the resort-window marks it reaches, read as in Think, "Rarity"; the climo tier where the resort isn't in that table) and think it through in words: what it means in this season so far (snowpack, what's already fallen, how many trips are left) and where we are in the season (early: plenty of chances left; late: fewer).
- **Refundable bookings, casually:** when a Tier 1 or Tier 2 trip is in play, say whether now is a sensible time to hold a bed that cancels free, knowing how he travels (`chase-rules.md`: lodging, dog-friendly for Tier 1), and what the cancellation deadline would force. A suggestion, not a rule.

#### Days line
Every region, every day.
- The next 3 days from the saved NWS page (`latest/nws.md`: sky %, temperature, gusts, snow), then days 4–7 in words from its text periods. Those carry no gusts: a "best" day there either gives NBM's (`latest/nbm.md`, Max gust, in the *next* morning's row) or says "wind not checked".
- Name the best days and the ones to avoid, and why (sun, flat light, wind, cold). Flat light is our inference from sky % and snow: say "likely". It is a ski-day read, not a chase call.
- Colorado's is for the resorts its section names that day; with none, Winter Park (Berthoud point) for I-70, plus any place that clearly differs.

#### The web app's overview
Rewrite `live/overview.md` in the brief's commit, after the brief, for a casual reader of the app. It makes no call or snow number of its own: every claim is in the brief or a source the table names for its section. Long range may also reason, worded as ours ("my read is …"), with no amount. Headings, in this order, with today's date:

| Section | Words, at most | From | What it says |
|---|---|---|---|
| `## Headline (YYYY-MM-DD)` | 30 (aim for 20), 1–2 sentences | The brief's big picture; for the rest of the West, WPC (`PMDEPD`; it starts at day 3, so nothing on the coast now) and CPC (`PMDMRD`) | How the whole West looks, coast to Rockies: stormy, dry, cold, mild, and the part that is the exception. No model names, no amounts |
| `## Overall (YYYY-MM-DD)` | 120, in two paragraphs | The brief: big picture, regions, What fell | Now, then the next several days: who gets snow, who doesn't, the days between. At most one clause on anything later |
| `## Long range (YYYY-MM-DD)` | 240 (aim for 200) | The brief's big picture, WPC, CPC (6–10 and 8–14 day), the experts read; `compare.json` (below; `west` is the whole West, to day 15); `flow` `trend.md` (our places only, to day 10) | About 1 to 2+ weeks out, in the shape below |
| `## Colorado (…)`, `## Utah (…)`, `## Wyoming (…)` | 60 each | The brief's section for the state, its long-range lines, that state's experts | A [standing](#standings-for-the-states) in bold, then two or three sentences: the next snow, what comes after, the catch |
| `## AI and regular European (YYYY-MM-DD, run <run>)` | 240 | `compare.json` | Below |

**Long range, its shape.** A bold statement of how good the pattern is for the West, never an answer ("Yes, …"): nobody asked. Then four short paragraphs, opening with these bold words:
- **Where the snow goes.** The whole West first, and how strong the storms are (California, the Northwest, British Columbia, the interior, as far as the sources say), then our three states in order; who is left out.
- **Why.** Where the trough, the ridge and the jet are, where the moisture comes from, how cold the air is.
- **How sure.** Do the models agree with each other, with yesterday (`trend.md`'s Δ columns), and with the forecasters? What is settled, what is open, and what changed since yesterday's section.
- **What would change it.** One or two things, for better or worse, and about when we will know.

**AI and regular European:** what the AI ensemble does differently, what each would mean for our places (a guess; say so), and its weight. Say if yesterday's difference held. Source: `git fetch --depth 1 origin site`, then `git show FETCH_HEAD:data/compare.json` (its `run`; per day, at the hour in `t`: `match` of the two patterns, `west` heights vs normal in meters and `low` longitude of the trough as [regular, AI], `clear` when the gap is real, `wet` % of members with 0.2"+ of water in the 24 hours before at Alta, Jackson and Winter Park). No branch or a run over 36 h old: leave the section out.

**Rules** (every section but the AI one)
- At most about one number a paragraph (days and dates don't count). No ranges, odds or per-resort lists: the page has those.
- No GO, WATCH or SKIP and no news about our calls ("No call changed").
- Days by name ("Friday"), never "today" or "tomorrow" alone: the words stay up the next morning. Past a week, add the date once ("Wednesday, December 30").
- No run times, member counts, station codes or model names (Long range may say "the European and American models"). Gloss a term once ("a trough, the dip in the jet stream that carries storms") or leave it out.
- Confidence in plain words with its reason: "fairly sure, because every model has it", not "medium confidence". Doubt about how much is not doubt that it snows: a storm every model has is "coming, amount open".
- Say a thing once; a state gets only what is different there.
- A quiet pattern gets the same care: what blocks the storms, how long, what would break it, how it skis meanwhile.
- The words are ours: no expert's phrase, quoted or lightly changed ([copyright](#expert-log)).
- In this order: the claim; why, in one plain sentence; the catch (warm, windy, too far north, too far out); what to watch, and when. Short sentences, no hype, no hedge without a reason.

A good Headline (for Dec 22 2026 only: copy its shape, never its words): "Stormy on the West Coast. In the Rockies, a frigid start to a quiet week, except for one good storm aimed at the Tetons."

##### Standings for the states
Take the first line whose whole test the brief meets, from the top; the last takes what is left. It is about snow at our resorts in the state (Wyoming: Jackson and Targhee) over the 7 days from the ski day the words are for (morning: that day; afternoon and evening: the next), not about a call. A second line that fits goes in the sentences.

**A storm** is one weather system as the brief tells it; report mornings the brief adds into one total are one storm. Its size: the most likely total at the state's best-placed resort, ours, else NBM's.

| Standing | Only when |
|---|---|
| **In the middle of it** | It snows there on that ski day, in a storm of 6"+ |
| **Wet, but on the warm side** | The next storm of 3"+ is mild by the brief's temperatures or snow level: rain, or snow heavy with warmth, at resort height. A heavy rate, or dense snow on a cold front, doesn't count |
| **In the crosshairs** | A storm of 6"+ is aimed at it, and the brief doesn't doubt that it snows (doubt about the amount, or only for the days still to go, doesn't count) |
| **In an active track** | Two or more storms of 3"+ each are aimed at it; one the brief calls a brush isn't |
| **Between storms** | 6"+ fell at one of our resorts in the last 3 days, nothing of 6"+ is due, and the brief names a storm window within about 10 days that favors this state |
| **On the edge of the track** | A storm of 1"+, but its main part passes to one side, or the brief or the forecasters doubt that it gets here |
| **A small refresh** | Any other storm of 1"+ |
| **On the dry side** | No storm of 1"+ here, one in another of our states |
| **Quiet** | Everything else |

### Write step 2: radar line
**`live/radar.md`**: append one line, `YYYY-MM-DD | UT … | WY … | CO … | action`.

### Write step 3: open calls and the decision log
**A storm reaching WATCH, or a change to an open call:** open or update its `live/<region>-<date>.md` from `live/_template.md` before the storm.

**Verify line.** Whenever you open a `live/` call or name a GO or WATCH day, add or update the file's single line under "Dated" in `TODO.md` so it matches the latest call: ``**<Day Mon DD>:** verify `live/<file>` (<report mornings>; fallback <the day after>)``, dated the morning after the last named report morning (not `storm_window`, which may be storm days), once that morning's reports are in.

**Decision log (`live/decisions.csv`).** Whenever the brief or a chat first states, or changes, a GO, WATCH or SKIP for a region with a ski day or window (a change: call, tier, pick, best day or window, or a named alternative added or dropped on purpose), append a `call` row in the same commit, before the ski day (days a moved window drops get their own row too: SKIP, unless their call still stands); `issued` and `time` come from `TZ=America/Denver date '+%F %H:%M'`, never an estimate.
- **A chat** logs its own row right after its answer, a switch on the ski morning included (`PROJECT_INSTRUCTIONS.md`).
- **A chat that couldn't push** leaves one `Decision log row:` line per row due, for calls and for his answers (format: `PROJECT_INSTRUCTIONS.md`). Append each one found in the project memory file as it stands, with the chat's own `issued` and `time`, and add `; row added <HH:MM> MT` to its note (from `date`; with the day if it isn't the chat's). Skip a line only if a row already there equals it in every column but `note`.
- A row past the region's cutoff is still written: the scorer shows it, ungraded.

**"Did you ski" line.** Every brief from the day after a GO or WATCH final call's asked-about day, until he answers or twice asked, carries one line in "On the radar" (it counts as one of its questions): "Did you ski <day> (<call>, <site>)? Where, and worth it 1–5? Any other ski days since the last ask?"
- When yesterday, or a day since the last ask, was a verified 6"+ Colorado morning at a scored stake with no Colorado GO or WATCH, that line's last question names it too ("… including <day>, <n>" at <resort>?"): still one line, no extra question, and his answer for that day gets its `did` row.
- Thursday's brief asks the last question alone if nothing was asked that week.
- The session that gets his reply (a chat, or the next scan reading it) appends one `did` row per day; a chat that can't push leaves a line per day, as above. No reply, no row.

#### Spot-check
After appending today's `live/reported.csv` rows, run `python3 pipeline/score_forecasts.py --spot-check` (prints today's drawn rows), check each on its second page and append the result to `live/reported_check.csv`; a mismatch also gets an `IMPROVE.md` item that day. Draw, pages and what counts as a mismatch: `pipeline/score_forecasts.py` header, "Decision log". Neither the decision log nor the spot-check is a method bump.

### Write step 4: forecast log
**`live/forecasts.csv`, append only.** One row per site per storm window you gave an amount for today, whatever the amount and whatever the call (GO, WATCH, SKIP or none), Tier 3 included. Dry days need no row. Repeat the row on later days as the call evolves. Commit the rows together with the brief and its `.inputs.json`.
- **Window** (`start`..`end`) = the days the snow falls, calendar days MT: the day before the first report morning to the day before the last. `end` is always that day. `start` is never before tomorrow, except when only tomorrow's report is left: then both are today, and the water is all of today's, with what has already fallen. The report mornings go in `snow_from`..`snow_to`. Example, issued Tue 12/22, Steamboat: `start`..`end` 2026-12-25..2026-12-26, `snow_from`..`snow_to` 2026-12-26..2026-12-27 (the Sat and Sun reports); for the Wed and Thu reports, 23..23; for Wed's alone, 22..22. The rows below with their own rule for `start`..`end` keep it.
- **Water** in inches at the site's SNOTEL over `start`..`end` (low–high ≈ 10th–90th percentile), the second measure; `conf` = the confidence you stated.
- **Snow (the primary score):** `snow_ml` and `snow_lo`–`snow_hi` (≈10th–90th) are inches in the resort's own report at the site's primary resort (`pipeline/obs.json` "reports"), summed over the report mornings `snow_from`..`snow_to`: the same number and mornings the brief gives him ("Wednesday morning, Steamboat 3–8, most likely 5" → 5, 3, 8, Wed, Wed). Forecast that stake (Jackson: Rendezvous Bowl; Steamboat: the summit stake), not a summit grid point. A 6"+ total whose first report morning is 4 to 9 days after today starts its range at `python3 pipeline/band_score.py --range <most likely> <days to snow_from>` (`playbook/model-trust.md`, "Ranges widen with distance"); say so in `note` if you move an end.
- **Water at the stake:** where the scored stake has `"water": true` in `obs.json` "reports" (Jackson's Rendezvous Bowl), also give `pw_ml` and `pw_lo`–`pw_hi`: the water at that stake for the same report mornings, i.e. the water the snow number was built from. The scorecard shows the water error and the called and observed snow ratios; on those alone the brief must not say whether the water or the ratio caused a miss.
- **Labels:** end every row with `method` = the current version in [Method version](#method-version) and `writer` = `<model>/<run>` (same section), e.g. `…,2026-12-22,2026-12-23,,,,m10,fable-5.2/scan`: a row with no plot water keeps its three empty `pw` fields so the labels land in the last two columns.

#### Single-morning number
When a Tier 3 GO or WATCH (either look) names one best ski day D, 1 to 3 days after today, each resort the call names (`site` and `alt_sites` in `live/decisions.csv`) also gets a row for the report of morning D alone, the number the 6" grade reads.
- `source` = `system-day`, `start` = `end` = `snow_from` = `snow_to` = D; `snow_ml`, `snow_lo`, `snow_hi` set by judgment like any amount; water and `pw` blank; `method` and `writer` as above.
- Its most likely can't exceed that of a total holding the same morning. If our window is that one morning already, the `system` row is this number: no second row.
- In the brief it stands beside the storm total ("Saturday morning's report alone: 8–20", most likely 13", …", from its `band_score.py` line), followed by its snow [after the lifts close](#snow-after-the-lifts-close-in-the-brief).
- That report also counts lift hours of D−1 ("may count" where `obs.json` calls its hours unconfirmed): if a real share falls then, say so.
- Snow while the lifts run on D goes in words, with its source, when a short-range read exists; no logged number.

#### Expert rows
When an expert gives a number for a scored site's own stake and for report mornings a `system` row of ours covers (never for a `system-day` row's one morning), all after today (first morning tomorrow or later), add a row with the same `site`, `snow_from`..`snow_to`, `snow_ml` and `snow_lo`–`snow_hi`; water and `conf` blank; `start`..`end` = `snow_from`..`snow_to`; `method` and `writer` optional. `source`:
- `opensnow`: the Daily Snow author's stated range for that resort (author in `note`).
- `nws`: the NWS grid's own 6 h snow steps over the same mornings, made only by code: after the day's own rows are appended and before `issue_record.py`, run `python3 pipeline/nws_rows.py --write`. It appends one row per site and window we called today, the most likely only. For a window it refuses, no row; copy its "no nws row, …" line into data gaps. Never add up the text periods.
- `steenburgh`: his Alta-Collins numbers (CLN only).
- `linden`: Seth's numbers, only when he names a scored resort or its stake.
- `opensnow-model`: OpenSnow's per-resort numbers (its model, not a forecaster). One row per resort page read (no call of ours needed), for report mornings issued+1..issued+5, made only by code: save the text of the `snow-summary` page's "Daily Forecast" table (first day header on, at least five days) and append the row that `python3 pipeline/opensnow_row.py <site code> < table.txt` prints, unchanged. If it refuses, no row; say so in data gaps. Never the "Next 1-5 Days" total. Quote no `opensnow-model` score in a brief before the first scorecard reading.

Log it as stated: the middle of a range is `snow_ml` only when no most-likely is given; a zone-wide number or a different window gets no row, never a converted one. One row per source, site and window on each issue day. The `opensnow`, `steenburgh` and `linden` rows are copied from that day's expert-log rows that meet this rule (the discussions' numbers are zone-wide and stay in the log only).

**Feedback.** Per forecast: when our most likely sits outside the expert's range, or differs from their middle by more than a third, the brief says why in one line. Per method: the monthly playbook review updates "Calibration so far" on each expert's `playbook/forecasters/` card from their scores.

#### Expert-log rows
`live/experts.csv`, append only: every expert post this run read (the effort ladder decides which; this adds no reads) gets its rows, by the rules in [Expert log](#expert-log). Commit them with the brief.

### Write step 5: Thursdays, the weekly season note
`live/season-*.md`, from reads this scan already made:
- Rewrite **Standing** (base and % open from today's snow-report pages; a cell today's page doesn't show keeps its old value and date) and **The bar right now**.
- Add the week's storms to the list with their `live/` file or brief; update Chases used, Watching, the "Last updated / Next" line and one Weekly log line.
- Leave the Availability lines alone unless `DECISIONS.md` has a newer ruling. Keep it to one page.
- If Thursday's scan didn't run, the next scan does it.

### Write step 6: system problems
If the run noticed one (a source that keeps failing, an input that was read but useless, an inconsistency, a missing verification), add one item to `IMPROVE.md`. Most days: none.

### Write step 7: check for skipped steps, then commit
With every row, file and the text written, run `python3 pipeline/brief_check.py --issued <today>`. Fix each MISS, or name it in Data gaps; look at each CHECK BY HAND yourself; run it again after fixing. It never holds the brief back.

Then, last before every push, morning and afternoon: `python3 pipeline/preflight.py`. Fix each line it names and run it again; one you can't fix, or the script stopping, goes in Data gaps, and you push all the same.

Commit and push to `main` (message: `Brief YYYY-MM-DD`), including `live/briefs/<date>.inputs.json`, the picture's two `live/briefs/<date>.*.svg` files and the day's `live/experts.csv` rows.

### Write step 8: final message
Finish with the brief as the final message (he gets it as a phone notification every day):
1. The title line.
2. The GitHub link to the brief file (`https://github.com/tefla1337/Storm-chaser/blob/main/live/briefs/YYYY-MM-DD.md`); the file carries the same link under its title.
3. Its bold opening sentences.
4. When there is a picture, one line `[Our snow forecast, in one picture](<that link>#our-snow-forecast)`; never paste the `<picture>` line here.

## Afternoon second look (17:17 MT)
Timed for the 12z runs. **Practice mode until Sun Jan 3 2027: run every day, flagged or not.** On Jan 3 ask Aybars whether to switch back to running only when the morning brief says yes (TODO.md).

**Which look**
- **Trial check:** apply the [short-range triggers](#short-range-guidance-trial) before choosing the branch below, including new candidates since morning. Only the trial flagged: the light look plus the targeted comparison, no unrelated subscriber reads. If on Jan 3 the trial is renewed but the look runs only when flagged, a short-range check counts as a flag.
- **Nothing else flagged (light look):** dispatch `flow`, `plumes` and `obs`, read the 12z runs (`trend.md`, `alta.md`, the NBM), the afternoon NWS discussions, and `DECISIONS.md` plus the season note's availability lines (he may have ruled on a window since; don't re-propose it), and write [the update](#the-update). Target ~25–40k tokens; no forecaster posts (OpenSnow, Seth, Jim) and no WeatherBell reads.
- **Other flags (full look):** the same dispatch, then re-read only what bears on the flagged window: `flow` `trend.md` and the site's `<CODE>.md`, `plumes` `latest/alta.md` (Utah), `obs`, the afternoon NWS discussion for that office, and any new expert post. Don't wait for a late 12z run.

**Either look**
- After the dispatch has published, read the first line under the title of `flow` `latest/hours.md`, HRRR against NBM for the next ski day in Colorado. "Big gap": one bullet under Colorado in the update, the resort and both numbers. "Can't compare", or a line not naming tomorrow, is not "no gap". It says neither model is right and moves no number of ours.
- A Tier 3 GO for tomorrow: run `avalanche.py` again and read the roads.
- Every discussion read, and on a full look every new expert post read, gets its expert-log rows (`scan` = afternoon; [Expert log](#expert-log)).
- Append trial results for qualifying windows even if unchanged. Update any changed storm log.
- If the look states a call not yet logged or changes one, the same commit gets its `call` row under Write step 3's decision-log rule, and a Tier 3 best day its single-morning rows (Write step 4): one for each resort the call newly names, and none for a number that didn't change.
- If it changes a call, a range or the story (a storm added, dropped, moved a day, or clearly stronger, weaker, warmer or colder), rewrite each section of `live/overview.md` that is no longer right, by the [same steps](#the-web-apps-overview), headed `## Utah (YYYY-MM-DD, afternoon)`. Leave the rest.
- If it changes a logged most likely or range, it appends that site and window's new `live/forecasts.csv` row (`writer` ending `/afternoon`).
- Each Colorado day-trip resort in play for a day ahead inside 60 h gets its 24 h number and its snow [after the lifts close](#snow-after-the-lifts-close-in-the-brief), changed or not.
- After appending any row, run Write's [Band and odds by code](#band-and-odds-by-code) step. Don't rerun `issue_record.py`. A window with an `nws` row from the morning gets no second one, on purpose.
- Every day, run `python3 pipeline/brief_visual.py --issued <today> --afternoon` and commit its two `live/briefs/<date>-pm.*.svg` files (if it fails, leave the picture out and say so).
- Last before the commit, run `python3 pipeline/brief_check.py --issued <today> --afternoon` as in Write step 7 (a miss you can't fix is named in the update), then `python3 pipeline/preflight.py`, also as there. Push.
- The message is the update without its `<picture>` line, and one more line at the end: `[Our snow forecast, in one picture](<that link>#afternoon-update)`.

### The update
`## Afternoon update` in today's brief, light look or full, in this order:
1. The brief's GitHub link; then one bold sentence, in words, on what changed for him, or what still stands.
2. The `<picture>` line.
3. One bullet per region, headed `Colorado`, `Utah` or `Jackson`: `- **Jackson, Fri + Sat + Sun:** 12" → 12", held. NBM 11.8" → 9.4".` What it covers, our morning number → the new one, and the input that matters most the same way. Several resorts: a number for each, no input. No snow due: words. A changed call goes in its own region's bullet.
4. Indented under it, only the bullets due, one thing and the resort's name in each, never a paragraph of numbers:
   - a new row's range, likely band and odds, unchanged from `band_score.py` (the last line for its site and window), on one line: `Jackson: 5–22", most likely 12", likely …` (a single morning says "alone");
   - its snow [after the lifts close](#snow-after-the-lifts-close-in-the-brief);
   - the reasons, one input each;
   - for the GO, or a trip newly [live](#draft-call-and-live-trips): the `avalanche.py` line as printed, and a `Roads:` line.
5. `**On the radar:**` one line, only if a date or window moved.
6. One line each: runs in and not in · `Short-range check:` · data gaps, pipeline problems, misses.

## Blind second forecast (Tier 1–2 at COMMIT only)
The first time a trip to Utah or Jackson is a [live trip](#draft-call-and-live-trips) 2–3 days out, before our draft call is written up:
1. Spawn a separate agent with the Agent tool. Give it the region, dates, tier, `cases/INDEX.md`, the data branches, the playbook, the same covering short-range product links and cycles during the trial, and the expert posts' URLs, but **not** our `live/` call, the brief, or our reasoning.
2. Ask for: most likely total and range, best day, ski quality, GO / WATCH / SKIP with confidence, and the one thing most likely to make it wrong.
3. Log its call as a row in the `live/` file ("Blind second forecast") and in `live/forecasts.csv` with `source` = blind, then write ours.
4. Where they differ by more than a third on totals or on the call, say why in one line and tell Aybars in the brief.
5. Score both at verification. A few runs a season; skip for Tier 3.

## Expert log
What the scan keeps from each expert post it read, in `live/experts.csv` (columns: its header). Scoring goes through the rows in Write step 4, "Expert rows".
- **Which posts:** every post the run read: NWS discussions, `PMDEPD`/`PMDMRD`, OpenSnow Daily Snow posts, Jim's blog, Seth's (and Chris's) posts. One row per number-bearing statement about our regions (snow, water or snow level for a place that is or contains a target); a post with none gets one row with the numbers blank. OpenSnow's per-resort `snow-summary` numbers are a model, not a post: they go straight to `opensnow-model` rows in `live/forecasts.csv`, not to this log.
- **One post, one key** (the checker's `post_key`; the only test of "same post", for this rule and the quote limit): `source` plus `ref` for NWS/WPC/CPC (the archive path) and OpenSnow (the post id); `source` plus `url` (the post's own permalink, not a listing or profile page) for Jim, Seth and Chris. A blank `ref` or a shared stamp never makes two posts one. A post whose key is already in the file is not logged again.
- **Log as stated, never convert.** No snow ratio applied, no zone number moved to a site, no range turned into a most likely ("8-14" is lo 8, hi 14, `snow_ml` blank unless they name one). Feet to inches is the only arithmetic. A zone-wide number keeps `site` blank and the zone in `stake` ("mountains", "upper Cottonwoods"). `site` only when they name the resort or its stake. One row per expert, stake and window: "6-12 above 8,000 ft, 2-4 valleys" is two rows.
- **Wording:** "up to 6" is hi 6, lo blank; "6+" or "6 or more" is lo 6, hi blank; "a foot" or "about a foot" is `snow_ml` 12; "1-2 feet" is 12-24; "Trace-2" is lo 0, hi 2 with `note` Trace; "an inch or less" is hi 1. Keep their words for the window in `window_stated`; the dates are our reading of them. Probabilities and other numbers go in `summary` or `confidence`.
- **NWS, WPC and CPC numbers** come from the discussion text on the `experts` branch.
  - `ref` is that product's `path` copied whole from the branch's `nws/index.csv`, never built from a time: a corrected or amended product carries a suffix (`nws/AFDPIH/2026-12/AFDPIH_202612110049Z_CCA.txt`). `issued_utc` is the same row's. Not on the branch yet: dispatch `experts` and wait for the row.
  - `url` is IEM's own permalink for that product (`https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=<PIL>&e=<YYYYMMDDHHMM>`), taken from IEM, not from the file name: the two times can differ by 1-3 minutes. IEM down: use the path's time in the link and say so in `note`.
- **Public repo and copyright (the one home for this rule).** NWS, WPC and CPC text is public domain and is kept whole on the `experts` branch. OpenSnow (paid), Jim's blog and Seth's and Chris's Facebook posts: in the repo only our own summary, at most one verbatim quote of 25 words or fewer per post, the numbers and the link. Never their full text, anywhere in the repo, briefs, `live/` files and cases included.
- **Write** with Python's `csv` module (`csv.writer(open('live/experts.csv', 'a', newline='')).writerow([...])`), never by hand. `python3 pipeline/preflight.py` checks the file before the push.

## Method version
Every row in `live/forecasts.csv` says which method made it and who wrote it.
- **`method`: current `m10`.** Versions are `m1`, `m2`, … in order, never reused. Bump to the next number in the commit that reaches `main` with a change to how a logged amount is made:
  - a rule card's Rule, When or Do line, or its Status, in `playbook/method.md`, `patterns.md`, `model-trust.md`, `sites/` or `forecasters/`; or
  - this file's §1 Read (what a forecast reads), §2 Think, or Write step 4 (what a row means).
  - Not a bump: evidence tags, Reviewed dates, cases, research, wording that changes nothing done, the brief's format, `chase-rules.md` and `decide.md` (they move the call, not the amount), pipeline code. When unsure, bump.
- **`writer`: `<model>/<run>`.** Model = family and version from the model ID the run is given, without `claude-`, version dotted, lower case (`claude-fable-5-2` → `fable-5.2`, `claude-opus-5-5` → `opus-5.5`); `unknown` if the run isn't told, never a guess. Run, one of: `scan` (morning daily scan), `afternoon` (afternoon second look), `chat` (a Storm Chaser Project chat), `blind` (the blind second forecaster, with the spawned agent's model; on `source` = blind rows only, and those always say `blind`).
- **Log** (one line per version, newest last): `pipeline/SCAN-NOTES.md`, "Method version".

## Cost discipline
Text before images; each source read once; no screenshots for reading pages (use page text; the WeatherBell and trial model charts are exceptions, the trial capped at ~5 images a look); stop when the brief is written. Morning run target: roughly 50–75k tokens; a day with WeatherBell reads adds ~5–10k.
