# To-do

## Next working session (raise this first; due once Tue Dec 15's verification is in)
- [ ] From `live/utah-2026-12-12` verification: did we lean high enough on Alta, and should the RRFS mean be
      the anchor in long cold NW flow (process audit in that file)? Propose the model-trust change with evidence.
- [ ] First scorecard read (`obs` branch `latest/scorecard.md`): are rows written every storm day, range hit rate.
- [ ] Would the index lookalikes have helped that call? First test of `cases/INDEX.md` on a real storm.
- [ ] Wed Dec 16 Colorado: did "high west of the Divide, low on the Divide" hold?

Working list. Check items off and prune as they're done. Structural changes (new playbook files,
roadmap, pipeline design) still need Aybars's OK.

## Priorities (reset Dec 11 2026, night)
The library is big enough for now (39 cases, audited). Energy goes to the live season: use the
pipeline on real storms, verify calls, and harvest only to fill named gaps.

1. **GitHub schedules are unreliable** (Dec 12: ~3 of ~25 scheduled runs fired since the repo was made).
   **Flow fixed Dec 12** (with Aybars): the fetcher now stores every cycle (00/06/12/18z), so a missed
   check costs freshness, not a run; 06z/18z IFS ENS (+144 h, padded with the older run) are flagged in
   the headers; the scan dispatches `flow` at its start. First IFS ENS run captured (06z Dec 12).
   Plumes and obs don't lose data when late (Utah keeps past runs; SNOTEL any time). Optional, if
   freshness matters for the afternoon look: an external trigger (cron-job.org + fine-grained token
   with Actions write on this repo). **Built Dec 12:** cron-job.org (Aybars's account) POSTs a
   `workflow_dispatch` to `flow` at 09:30/21:30 UTC and `plumes` at 11:30/23:30 UTC; both test runs
   returned 204 and started runs. Token: fine-grained, Storm-chaser only, Actions read/write, expires
   **Dec 12 2027** (renew then). It lives only in cron-job.org. If those runs stop appearing, check the
   cron-job.org job history first.
   **Timing gap: resolved Dec 13.** The 12z IFS ENS and 12z Utah plumes land ~4 pm MT, so the afternoon
   look moved from 3:15 to 5:17 pm MT and now dispatches `flow`, `plumes` and `obs` itself (`SCAN.md`).
   No extra cron-job.org dispatches needed.
2. ~~**Daily brief:** review the first briefs with Aybars~~ **Done:** format reworked Dec 13 (`SCAN.md` §3.1); length check after a week (IMPROVE question).
3. **Mon Dec 14:** first scheduled climo run (`climo` branch).
4. **Tue Dec 15 (9:40 am MT, scheduled):** verify `live/utah-2026-12-12`.
5. **First real rarity test:** `live/jackson-2026-12-16` and the Dec 18–23 signal. Check the light-snow
   and cold-water tiers against what happens. **Dec 19–21: Aybars can't travel (Colorado only, said
   Dec 12)**, so the Dec 19–22 storm is a Tier 3 watch for Colorado ~Dec 21–22; still track Jackson and
   Utah for verification and rarity, but no out-of-state WATCH for those dates.
6. **Terrain-opening interview: first pass done Dec 12** (all regions, in `sites/` + two `[yours]` rules in
   `chase-rules.md`; first research pass done). Jackson zones answered Dec 12; Targhee is out of the decision
   for now (decide on JHMR). Verify site notes on real storm days (rows added to the Utah and Jackson calls and `live/_template.md`). Still open: how often Highland Bowl stays shut after big storms; whether Alta's new Wyssen
   towers speed Castle openings. Verify against real storm days via resort Instagram at EXECUTE.
7. **Harvesting paused (Aybars, Dec 13)** after jackson-2019-02-23 and utah-2021-02-11 (41 cases, 167 index
   rows). Restart only on his word; next targets are in `cases/BACKLOG.md`. Meanwhile, if time allows: the
   Hours backfill for Utah NW-flow rows (IMPROVE, Dec 13), which uses sources already read.
8. **Hold new builds (agreed Dec 12)** until 3–5 live calls are verified; verification and fixes to what
   exists come first. Exception, built Dec 12 (Aybars asked): the automatic forecast log and scorecard
   (`live/forecasts.csv`, `pipeline/score_forecasts.py`), which covers every storm, chased or not, and
   replaces most of the planned model scorecard. First rows: Dec 13 brief. Check it scored by ~Dec 16.
9. **January:** lane C (CAIC 2 km points).
10. **Long range beyond ~10 days (Aybars, Dec 13; low priority, after the build hold):** a few lines
    once a week on weeks 2–4 (CPC 8–14 day and week 3–4, ECMWF extended / weeklies if reachable,
    MJO or other big-pattern drivers when relevant), framed as tendencies with their low skill
    stated. Lightest version first: a "Beyond 10 days" section in the weekly `live/season-*.md`
    note (Thursdays) rather than a new product; the daily brief already covers ~10 days.

## Decided Dec 11, to build into the scan and later lanes
- **Afternoon second look:** if the 00z data shows something interesting within ~24–48 h (mostly
  Colorado day trips), look again after the 12z runs and afternoon NWS discussions (~5:15 pm MT since Dec 13).
  Short-range signals rarely vanish outright. Obs Action already runs at 3:05 pm MT.
- **NBM at every key site: built Dec 11** (`fetch_nbm.py`, `flow` branch `latest/nbm.md`; in the scan
  and the brief's layering). Still to do: check its snow against the NWS point forecast on the first
  storms; model-trust research pass (NBM, PEAKS, AI vs physics ensembles).
- **Avalanche centers: light lift only** (agreed Dec 11). One line per relevant zone (danger rating
  and top problem) as a closure / late-opening signal, read at COMMIT and EXECUTE only, not daily.
  UAC (Salt Lake), Bridger-Teton, CAIC. No bulk data pulls.
- **Roads: only once a chase is confirmed** (agreed Dec 11). Check SR-210, Teton Pass, I-70 / I-80
  for drive days only; no road status or road outlook otherwise.
- [x] **Interview Aybars on terrain-opening patterns** (first pass Dec 12; see priority 6), then research to fill gaps: per resort, what
      opens late or stays closed after storms and why (e.g. Highlands Bowl opens most days but late
      after storms; Mineral Basin slow at Snowbird; Wildcat at Alta after mitigation). Sources to
      research: resort social posts (same-day timing the websites don't carry), resort ops pages,
      past cases. Goes into `playbook/sites/`.
- [x] **Seth's Weather Report** (decided Dec 11): built-in browser, Aybars's account, newest 1–2 posts
      only when Colorado has a storm, once per run (`SCAN.md`). No feed scrolling. First run: check
      the built-in browser is signed in to Facebook; if not, Aybars signs in once.
- [x] **Alta-Collins station data** (Dec 11): Synoptic's free tier needs a .edu address, so no API. The scan reads
      Alta-Collins from OpenSnow's weather-stations page each storm morning and logs it in the open call.
- **WeatherBell trend reads: built Dec 11** (lane E in `SCAN.md`; built-in browser signed in). First
  real use: the Dec 18–23 signal.

## Open now
- [ ] Rarity follow-ups: check light-snow and cold-water tiers against the first live WATCH (priority 5);
      Jackson inches from BTAC (built-in browser one window at a time, or ask BTAC for a CSV); optional:
      ask Jim about older Alta-Collins data (pre-2004). Other resorts' histories checked Dec 11: none
      worth pulling (`pipeline/README.md`).
- [ ] Monthly review item: `model-trust.md` is the biggest playbook file (130 lines); fine for now, recheck
      at ~Jan 10.

## Case index (agreed Dec 13; exception to the build hold)
Phase-level index of cases and verified live calls (`cases/build_index.py` → `cases/INDEX.md`).
- [x] Script, template, lint check; pilot on utah-2024-12-13, jackson-2025-12-24, colorado-2024-12-27.
- [x] Backfill done Dec 13: 155 phase rows, 39 cases; number and ratio checks run (`cases/INDEX.md`).
- [x] Wired in Dec 13: `SCAN.md` (Lookalikes), `method.md` steps 3–4, `live/_template.md` (score + Index
      section), ROADMAP monthly review. Open calls (utah-2026-12-12, jackson-2026-12-16) get their Index
      rows at verification.
- [x] Archived 700 mb column added Dec 13 (`cases/archive700.json`, `pipeline/fetch_case_700.py`): 35 of 39
      cases; GFS vs ECMWF 0.7 °C apart; 9 of 10 case-text numbers agree. Pre-2021 cases: no archive.
- [ ] After each verification: dispatch `archive700` so verified live calls get the column too
      (`gh api -X POST repos/tefla1337/Storm-chaser/actions/workflows/archive700.yml/dispatches -f ref=main`,
      then copy `archive700.json` from that branch to `cases/` and rebuild the index).
- [ ] Harvest toward the missing seasons (2018–19 to 2021–22) once Aybars restarts harvesting (paused Dec 13, ROADMAP).

## Tue Dec 15
- [ ] Verify `live/utah-2026-12-12` (fallback Wed Dec 16): Alta-Collins, UAC, Evan and Jim recaps;
      score NWS vs Jim/Evan on the band, ENS vs GEFS clusters, RRFS; update P4 and the lake-effect
      cards. (Scheduled task, 9:40 am MT.)
- [ ] Same run: close `live/colorado-2026-12-12` (no verification was ever scheduled; its observations are
      already in the file). Fill WP/A-Basin/Copper from resort reports, Score and lessons, `verified: yes`,
      Index rows. (Review Dec 13)

## Sun Jan 3 2027
- [ ] Afternoon look practice mode ends: ask Aybars whether to switch back to running only when flagged (`SCAN.md`). He's leaning toward keeping it daily (Dec 14).
- [ ] Short-range trial ends: review it (`pipeline/REVIEW.md`), reweigh `model-trust.md` "Inside 60 hours", and ask Aybars to renew, narrow or drop; empty `rrfs_sites` if dropped.

## Fri Dec 18
- [ ] Verify `live/jackson-2026-12-16` (scheduled task, 9:40 am MT).

## Thu Dec 17
- [ ] Second weekly season note.

## ~Jan 10 2027 — monthly playbook review (scheduled task set)
- [ ] Promote / demote / prune per the ladder in `ROADMAP.md`; check size limits; keep `decide.md`
      to one page.
- [ ] Drop the review run from twice a week to weekly (Sun) unless the build is still heavy.
- [ ] Candidates: "Split or northern-track troughs" (now 3 seasons) → trusted?; "Ridge-topping jet"
      needs a second case.

## Done
Dec 13: afternoon look moved to 5:17 pm MT for the 12z runs (plume publish-time review settled early); per-day
IFS · GEFS column in `trend.md` (SPLIT flag fix); harvesting paused after two missing-season cases (ROADMAP).
Dec 10–11: roadmap and tiers; lanes A (plumes), B (flow, NBM, trend), obs, G (climo/rarity); daily scan
and brief; season note; WeatherBell and Seth reads; cases to 39 (Seth step 1, lake bands, AR weeks,
jet-streak waves); case audit and lint (`cases/AUDIT-2026-12-11.md`, `cases/lint_cases.py`, runs on every
push); `decide.md` updated with the audit and harvest insights. Details in git history.
