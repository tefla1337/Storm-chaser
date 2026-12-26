# The updates: the next 60 hours, by the hour

Part of [`SCAN.md`](../SCAN.md): opened when [its table](../SCAN.md#run-order) says. From §1 Read: Short-range guidance trial.

### Short-range guidance trial
Through the January 3, 2027 review. Skip dry periods, dates ruled out and sites that cannot change the choice.

**Which sites: on by default.** A Tier 1–2 destination at COMMIT or EXECUTE. For Tier 3, the Colorado resorts the morning update names as tomorrow's candidates: the two leading options, or one if there is no contest. That includes a weather SKIP with a stated reopen condition. List them in `## Notes` (`Short-range check: …`, or `none` with the reason, e.g. the storm starts after the RRFS's 60 h end). Sites Aybars adds or drops in a chat hold until he changes it (log it in `DECISIONS.md`).
- **Tier 1–2:** At COMMIT (2–3 days out), check the phase that could change GO / SKIP, arrival or the best day. Recheck in the afternoon while that choice is open. At EXECUTE, update the timing against observations, access and lift reports. Keep the second call blind.
- **Tier 3:** Compare snow before opening vs during lift hours, snow level and wind at peak rates. A GO that rests on lift-hours snow is a storm day: follow `playbook/chase-rules.md`, "Storm days". Check again in the afternoon before settling the destination or skipping; a trip first seen then gets one check.

**First, write down the provisional call** (site, window, verdict, most likely amount) in the storm log, or in `## Notes` if there is no log, *before* opening any short-range product.

**Then read, in this order, within the cap** (about 5 images per look at most):

| Product | Where | What for | Cap per look |
|---|---|---|---|
| RRFS Snow Ensemble plume (6 members, 60 h on 00/06/12/18z) | `plumes` branch `rrfs/<run>/<CODE>.png`; newest run in `manifest.json` `products.rrfs` | Timing, hourly snow, SLR, wet-bulb line vs the station elevation, member spread | 1 per listed site (2 max) |
| HRRR / HRRR-Snow (48 h on 00/06/12/18z, 18 h otherwise) | weather.utah.edu `t=hrrrext`, `t=hrrrqsf` | Arrival, peak hours and wind for the decisive phase at the resort | 2 frames |
| Deterministic RRFS (84 h) | weather.utah.edu `t=rrfsext` | Tiebreaker only, when HRRR and the RRFS ensemble disagree on timing | 1 frame |

- **HRRR and NBM snow by the hour, as text:** `flow` branch `latest/hours.md`, the Colorado day-trip resorts, Alta and Jackson, this ski day and the next (no image slot used). A frame is then only for wind, arrival or another site. "missing" or "part" is a gap, not a dry spell.
- **Which RRFS run:** each site's newest from `manifest.json` `products.rrfs.latest_by_site`, not `latest_complete_run`. The morning update has 06z, the afternoon one 18z (up about 4 pm). Older than ~12 h or missing: open the live page once and say so in data gaps.
- **More sites than plume slots:** give the slots to the site with the nearest decision deadline, then to the one where a check could change the call. Log each deferred site as `deferred` (not `unchanged`), with the reason. In the afternoon start from the morning call: grade only what this read changed.
- **Hours:** use the newest run covering the **relevant phase**, checking its actual last valid hour in UTC: a newer short run can miss tomorrow morning. If coverage ends mid-storm, label the overlap and keep longer guidance for the rest.
- **Never** treat missing hours as zero, compare different accumulation periods, or count an expert's model reference as a direct read. Don't reread an unchanged chart. Stale, unreadable or out of range: record the gap and go on.

#### Weighing it
(`model-trust.md`, "Inside 60 hours".) Timing and amount are separate:
- *Timing* (arrival, peak hours, end, snow-level drop, wind at peak rates): RRFS and HRRR carry substantial weight. If timing moves snow from after opening to before it (or the reverse), change the ski window even when the storm total stays put.
- *Amounts*: move the most likely value, or widen the range, only when the comparison uses the same quantity (water vs water, snow vs snow), a comparable elevation (the plot header has the grid point's; it can sit hundreds of feet off the site) and the same valid hours. Write down the physical reason and what else supports it (HRRR water for the same hours, the Utah ensemble's upper members, NWS, an expert). An outlying RRFS mean alone means a closer look, not a change. **Tomorrow's report** at the five resorts of [Tomorrow morning's start](../SCAN.md#tomorrow-mornings-start): the runs on the page are already in the average and don't move it again; a newer NBM or HRRR run that changes the storm may (the card).
- *Stale anchor*: Utah Snow Ensemble stale or missing: the freshest guidance sets the range, confidence a notch lower; say which stood in.

#### After reading
Record one compact `Short-range trial` entry per look in the storm log (or `## Notes` if no log exists):
- Site, check time MT, product and cycle UTC, valid window MT or gap, what the RRFS ensemble showed (mean and spread for the window, timing of the peak), provisional → final call and what changed or stayed unchanged. Write the numbers into the entry.
- Name the evidence for any revision; one band placement or one large deterministic total isn't enough. Material changes also go in "Moved the call".
- End the entry with one line naming the plumes it read, `runs: rrfs/<YYYYMMDDHH> <CODES>` (add `; ens/<run> <CODES>` for a Utah Snow Ensemble plume opened in an update; no plume read, no `runs:` line).

#### When it falls
At either update, for each Tier 3 candidate day inside 60 h and each resort in play there whose timing this run read hour by hour (the RRFS plume or HRRR), append one row to `live/timing.csv` (hours and columns: its header). NWS or NBM 6 h steps can check a split but can't make one.
1. Read the source's snow in each block, the part of the first one that falls by 5 am (4 pm to 5 am, column `to_report`), and its total over the report mornings of our logged total that holds the day (5 am the day before the first report to 5 am of the last). For the RRFS, take them from the saved chart rows once the run is there (`runs-2026-27` `rrfs/<YYYYMMDD>.csv`, member `mean`, var `snow_utah`, a `verified` status, running total by `valid_utc`; 4 pm = 23Z, 9 am = 16Z, 5 am = 12Z in standard time), else off the plume. HRRR (the hour table in `flow` `latest/hours.md`) only if that page holds every hour of the total and of all three blocks: it starts at 4 pm the day before its first ski day, and has after close for that day only. Else take the RRFS as above; a block that is missing or part is never entered as 0. Hours before the run started come from the previous run. If the run ends before a block does, use a longer one.
2. Factor = our most likely ÷ that total. Multiply all three blocks and `to_report` by it, the parts outside those mornings too, and round to the half inch. If only the 5 am value can't be read, leave `to_report` blank.
3. If the factor is below 0.5 or above 2: use the next hourly source, or write no row. With no logged total for the day, write no row.
4. Move a block (`to_report` with it) off that result only for a named reason (e.g. HRRR brings the burst in three hours later).
5. `basis`: source, run, its three blocks, 4 pm to 5 am part and total, the factor, any reason from step 4.

Two ski days in a row: the first day's after close is the second day's before first chair, same number. When the afternoon update changes the total or the timing, it writes a new row. No hourly read: no row, and no guess from the storm total. Words on first chair and lift hours use the same numbers; on a storm day also split lift hours at noon, in words only. A row a check refuses: add a corrected one.

#### Snow after the lifts close, in words
The page draws it from the timing row. In words only under Next ski day, for a Colorado day-trip resort in play inside 60 h. No new amount is judged; the 6" grade stays on the 24 h.
- Beside that morning's number, the newest timing row's `to_report`: `Winter Park: 6" on Tuesday's report, about 4.5" of it after the lifts close`. As much as the number or more: "all or nearly all of it", no number. No [single-morning number](../SCAN.md#single-morning-number): the total and its mornings, then `about 3.5" of it after the lifts close, by Tuesday's report`.
- **Two resorts close on 24 h** (each one's most likely is inside the other's range): name which has more after the lifts close. Information, not a rule for the pick; if either wasn't read, say they can't be compared.
- No timing row, or `to_report` blank: "after the lifts close: timing not read". In the morning, or for a day after the next one, there is no Next ski day to say it under: with no row, put "<resort>: timing not read" in Data gaps, one per resort. Never a guess, a 0 or a share.
- Winter Park, Snowmass: say once, "stake cleared at 4 pm, so its morning number may already be mostly or only snow since the close" (`obs.json`).

#### At verification
- Compare the provisional and revised choices, SKIPs too, with observed timing, reported snow, wind and openings. Where logged, set the RRFS ensemble's numbers beside the Utah Snow Ensemble's and ours.
- Record helped / hurt / unchanged / unknown and why. Count unavailable products separately.
- With no storm log: one `Short-range result:` line in that update's `## Notes`. `live/updates/` keeps it, and the entry it grades (`grep -rh "Short-range" live/updates`).
- End the extra checks after January 3 unless renewed. Draw no conclusion about Tier 1–2 from the sample through Jan 3.
