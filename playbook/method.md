# Method: how to reason about a storm

This is the procedure every forecast run and every chase conversation follows. The goal is
the quality of a good human forecaster: understand what kind of storm it is, know which tools
work for that kind, and say how far to trust each number. Then turn that into a ski decision.

## 1. Big picture first
Where are the ridge and trough? Where is the jet? Where is the moisture coming from
(Pacific northwest flow, subtropical/atmospheric river, southern track)? Is the airmass warm
or cold for the date? Match it to a pattern in `patterns.md` if one fits.

Then look past the storm: what comes after it? A cold pattern change right behind a warm cycle
(pattern P8), or a cool, calm high after the last storm (pattern P7), is often the real target.
Check the 5–10 day ensembles for when the current pattern breaks.

## 2. Split the storm into phases
Most storms are not one event. Typical phases: pre-frontal (often southwest flow, warm,
windy, sometimes dry), warm front / warm sector, cold frontal passage, post-frontal
(northwest flow, colder, showery). For each phase note:
- Timing (local time)
- Flow direction aloft — this decides which sites get loaded (see `sites/`)
- Snow level and temperatures against each resort's base, mid and summit
- Expected snow-to-liquid ratio (density)
- Ridge-top winds during the heaviest snow
- Expected water (SWE) range

## 3. Pick the right tools for each phase
Use `model-trust.md`. Different phases get different trust. Lay out the spread for each
phase in a table: ensemble range and mean, high-resolution runs, global deterministic runs,
AI models, and each expert's call. Say which ones you are leaning on and why.

When the models cannot resolve what matters (e.g. lake-effect bands, convective showers),
say so and fall back on climatology and the site notes, not on any single run.

Check `cases/INDEX.md` for lookalike phases (same region, type, flow, temperature): which tool or
forecaster was closest there, and how far the outcome ran from the D-1 call (procedure in
`pipeline/SCAN.md`, "Lookalikes").

## 4. Make the call
Give a range with the most likely value in the middle, per phase and in total. State
confidence plainly (high / medium / low) and the reason. Name the upside and downside
triggers: what would have to happen for the high or low end. Lookalikes widen the range and
name the triggers; the rule cards set the middle unless several close lookalikes agree.

**Snow amounts in the brief: range, likely band, odds (Aybars, Dec 20 2026).** Every site amount the brief
gives has three parts, all from the same call:
- **Range** (low–high, about the 10th–90th percentile: 1 in 10 below, 1 in 10 above) and **most likely**, the
  middle guess (the report should land above it about half the time). Set by judgment, except far out:
- **Width by distance** (trial, `[prior]`). **When:** a total of 6"+ most likely whose first report morning is 4 to 9
  days after today. **Do:** set the most likely first, then `python3 pipeline/band_score.py --range <most likely> <days
  to the first report morning>` and start the range there. Move an end only for a reason the brief names; when
  ECMWF and GEFS are split, wider only. Never quote that range alone, in the opening either: its likely band and odds go with it.
  Everything else (nearer, further, smaller, single mornings): by judgment, as before.
  **Evidence:** `[backtest: 3 winters, tried on 3 older ones, research/backtest.md "How wide should a range be"]`: past
  storms needed more room further out, and big ones less than middling ones.
  **Against:** water at gauges, not inches; the size step was found after the result.
- **Likely band**: an even chance the report lands inside it (about the 25th–75th). Derive it, don't judge it:
  low = most likely × (low ÷ most likely)^0.53, high = most likely × (high ÷ most likely)^0.53, rounded to
  whole inches (a lognormal shape through the three numbers; 11–30", most likely 18" → likely 14–24").
- **Odds of the lines that matter**: the chance of reaching 6", 12" and 18" (add 24" when the high end
  reaches it; drop lines under the most likely's half or over the high end's 1.5×). Same shape: for a line T at
  or above the most likely, z = ln(T ÷ most likely) ÷ (ln(high ÷ most likely) ÷ 1.28); below it, use the low end's
  side, z = ln(T ÷ most likely) ÷ (ln(most likely ÷ low) ÷ 1.28). Chance = 1 − Φ(z). Round to the nearest
  5%, never past 5% or 95%. These are estimates from the shape, not calibrated odds.
- **Only when 0 < low < most likely < high.** Otherwise (a zero low or most likely, a tie, a missing end) give
  the range and most likely as called and write "band and odds n/a"; don't force the shape.
- **Say the window.** The odds are for the whole logged window (`start`–`end`); a multi-day call's odds say so
  ("Tue + Wed combined") and do not answer whether one morning clears a line. Single-morning odds come only
  from a single-morning call: a day trip gets one (`pipeline/SCAN.md` Write step 4, "Single-morning number").
- Written as: "Alta, Tue + Wed combined: 11–30", most likely 18", likely 14–24". Odds (est.): 12"+ 85%, 18"+ 50%, 24"+ 25%."
  The band and odds add no judgment and no log columns: they follow from `snow_ml`, `snow_lo` and `snow_hi`, so
  they can be scored from the rows already logged. They do not narrow the range: in the blind replay (batch 1)
  the 80% ranges held only 65–71% on snow days, misses mostly above the top (`research/backtest.md`, Replay).
  Narrower ranges must come from a more accurate forecast, not a narrower box.

Expert forecasters are inputs, not answers. Where an expert and the raw models disagree in a
setup the models handle badly, weight the expert. Where the system's own call differs from
the experts, say so and say why.

## 5. Judge the skiing, not just the snow
- **Density stack:** right-side up (dense under light) is good; upside down (light under
  dense) is bad, even with the same total.
- **Wind:** strong ridge-top winds during the heaviest snow mean wind board and lift holds.
  Note which terrain stays sheltered.
- **Too big:** intense multi-day snow plus high avalanche danger means closures (interlodge
  and SR-210 at Alta/Snowbird, Teton Pass, tram holds). Look for the tail and the clearing day.
- **Snow level vs the resort:** rain or dense snow at the base or mid-mountain changes the call
  even when the summit is fine.

## 6. Turn it into a chase decision
Apply `chase-rules.md`. Compare the target against the local baseline (Winter Park,
Copper, A-Basin) for the same days: a long drive only makes sense if the target clearly
wins. Name the best day or window, not just "go".

For Tier 1 and Tier 2 trips, also answer the season-level question: with only 2–3 out-of-state chases a
season, is this likely one of the best cycles of the season? Weigh how big and how good it
is against season-to-date, how much season is left, and how many chases remain. Check whether
it is a cycle finale (pattern P7), which is often the best target.

Decision stages by lead time (tier notice needs in `decide.md`):
- **7–14 days:** pattern signal only. One-line heads-up at most. Tier 1: a soft plan can start
  at 5–7 days; expect to cancel often.
- **4–6 days:** WATCH. Track model agreement and run-to-run trend. Time to hold refundable
  plans or ask for PTO.
- **2–3 days:** COMMIT or SKIP. Downscaled and high-res guidance, expert write-ups and
  forecast discussions come into play.
- **0–1 day:** EXECUTE. Roads, interlodge, avalanche forecasts, lift ops, which day to ski.

## 7. Log it
Every call that could change a decision goes in `live/` before the storm, using the
template, and gets verified after. Lessons go back into the playbook with their evidence
tag updated. A GO / WATCH / SKIP also gets its row in `live/decisions.csv` (a chat: `PROJECT_INSTRUCTIONS.md`; a scan: `pipeline/SCAN.md` Write step 3).

## Live questions (sky tonight, snow tomorrow, the NWS forecast)
Answer from the repo's NWS point forecast, not from weather sites (Aybars, Dec 16 2026):
1. `git clone -q --depth 1 -b flow https://github.com/tefla1337/Storm-chaser sc-flow`, then read the site's
   section of `sc-flow/latest/nws.md` (e.g. `sed -n '/^## CLN/,/^## /p' sc-flow/latest/nws.md`).
2. If its fetch time is more than ~1 h old or the site is marked STALE or not refreshed, dispatch the flow
   workflow and wait for that run, not the previous one, to complete (~3–6 min):
   ```
   T=$(date -u -d '-10 sec' +%FT%TZ); GH_TOKEN= gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/flow.yml/dispatches -f ref=main
   for i in $(seq 20); do sleep 30; GH_TOKEN= gh api 'repos/tefla1337/Storm-chaser/actions/workflows/flow.yml/runs?event=workflow_dispatch&per_page=5' \
     --jq "[.workflow_runs[] | select(.created_at > \"$T\" and .status == \"completed\")] | length" | grep -qv '^0$' && break; done
   ```
   Then `rm -rf sc-flow`, clone again and re-check the site's fetch time. If it is still old, say so and go
   to step 3.
3. Only then fall back to api.weather.gov directly (the cell is on the page:
   `https://api.weather.gov/gridpoints/<WFO>/<x>,<y>/forecast`). Never quote a weather.gov page without its
   issue time.
4. In the answer, say "NWS grid issued <time>", and the cell height if it differs much from the site's
   (both are printed; on Dec 17 the Jackson cell sat ~2,400 ft below Rendezvous Bowl).
5. For snow over several periods, never add the text periods: in a clone of `main` run
   `python3 pipeline/nws_rows.py --total CLN 2026-12-22 2026-12-23` (site, first and last report morning; it fetches the
   `flow` data itself and writes nothing) and quote that. For the Utah Snow Ensemble's two families over the same
   mornings: `python3 pipeline/fam_total.py CLN 2026-12-22 2026-12-23`, not a reading off the plume picture.
6. For **when** it snows on a Colorado day trip, today or tomorrow, read `sc-flow/latest/hours.md`: HRRR and NBM by the hour, to the 5 am
   report, to first chair, to noon and after. Written over 2 h ago, or now past its "newer run due up" or "stale after" time: step 2's dispatch, once, refreshes it too.

## Answer format
The daily brief and the afternoon update follow `pipeline/SCAN.md` (Write; "Afternoon second look"), not this block. A chat
answer about a storm leads with the decision and is as long as the question needs:

```
REGION — dates — GO / WATCH / SKIP (confidence)
One-sentence why.
Phases: what falls when, at what density, with what wind.
Best window: ...
What would change the call: ...
Models / experts leaned on: ...
```

## Style
- Separate what the models say from the judgment.
- Ranges over single numbers, with the likely band and odds (§4). Say "low confidence" when it is.
- No hype. A skipped chase that would have been mediocre is a good call.
