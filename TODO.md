# To-do

Working list. Check items off and prune as they're done. Structural changes (new playbook files,
roadmap, pipeline design) still need Aybars's OK.

## Priorities (set Dec 11 2026)
1. **Verify the plume Action** (Sat Dec 12, ~9:45 am MT check-in is scheduled).
2. **Check lane B** (700 hPa flow table, built Dec 11): first scheduled runs Sat Dec 12 ~09:47 UTC
   (00z) and ~21:47 UTC (12z) on the `flow` branch. Also `latest/nbm.md` (NBM, added Dec 11). Fold into the Sat check-in. Tune `flow.json`
   (sites, wet threshold, P6 bold) after a real storm.
3. **Calibrate trend and confidence** (built Dec 11: `flow` branch `latest/trend.md`, plumes branch
   `latest/alta.md`). Check the confidence heuristic (spread ≤25 pts and drift ≤15 = high; >50 or >30 =
   low) against the first storms in `live/`; adjust thresholds in `fetch_flow.py`.
4. **Daily scan: built Dec 11** (`pipeline/SCAN.md`; briefs in `live/briefs/`, log in `live/radar.md`;
   scheduled ~10 am MT plus a conditional ~3:15 pm second look; phone notification daily). First run
   was Fri Dec 11 (task created 10:04 am MT, fired at 10:08): check the brief, cost, and that OpenSnow reads worked. Iterate the format with Aybars.
   Original note: one scheduled run ~9:30 am MT reading lanes A–B + OpenSnow,
   following the effort ladder, silent unless a tier threshold is crossed. Biggest functional gap:
   nothing watches the 5–10 day window yet.
5. **Tue Dec 15 verification** of `live/utah-2026-12-12` (scheduled, 9:40 am MT).
6. ~~**Season note** `live/season-2026-27.md`: sets the relative bar for Tier 1–2.~~ First note
   done Dec 11; weekly from Thu Dec 17.
7. Then: lane C (CAIC, five sites already given; January); case harvesting.

## Decided Dec 11, to build into the scan and later lanes
- **Afternoon second look:** if the 00z data shows something interesting within ~24–48 h (mostly
  Colorado day trips), look again after the 12z runs and afternoon NWS discussions (~3 pm MT).
  Short-range signals rarely vanish outright. Obs Action already runs at 3:05 pm MT.
- **NBM at every key site: built Dec 11** (`fetch_nbm.py`, `flow` branch `latest/nbm.md`; in the scan
  and the brief's layering). Still to do: check its snow against the NWS point forecast on the first
  storms; model-trust research pass (NBM, PEAKS, AI vs physics ensembles).
- **Avalanche centers: light lift only** (agreed Dec 11). One line per relevant zone (danger rating
  and top problem) as a closure / late-opening signal, read at COMMIT and EXECUTE only, not daily.
  UAC (Salt Lake), Bridger-Teton, CAIC. No bulk data pulls.
- **Roads: only once a chase is confirmed** (agreed Dec 11). Check SR-210, Teton Pass, I-70 / I-80
  for drive days only; no road status or road outlook otherwise.
- [ ] **Interview Aybars on terrain-opening patterns**, then research to fill gaps: per resort, what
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
- [x] First `live/season-2026-27.md` weekly note (Dec 11): bases and snowpack by site, storms so
      far, chases used (none), the bar. Nov Jackson trip doesn't count as the Tier 1 (Aybars).
- [ ] Storm check: Jackson Fri–Sat (Dec 11–12) plus an active pattern from Sun into next week
      (Alan, Dec 10). Open `live/jackson-…` if next week's storm reaches WATCH (4–6 days).
- [ ] Snapshot spec (ROADMAP §4 step 1): now folded into `pipeline/PROPOSAL.md` (lanes); lane B's
      format is in `pipeline/fetch_flow.py` (docstring) and `pipeline/README.md`.
- [x] Brief format: reworked with Aybars Dec 11 (`SCAN.md` §3). Keep iterating as briefs come in.
- [ ] Paste `PROJECT_INSTRUCTIONS.md` into the claude.ai Project (its instructions predate the tiers).
- [x] Cloud allowed sites (Dec 11): ensemble-api.open-meteo.com, mesonet.agron.iastate.edu,
      looper.avalanche.state.co.us and wasatchweatherweenies.blogspot.com work from cloud sessions.
      weather.utah.edu works through `pipeline/utah_get.sh` (emSign root trusted for that host only).
- [x] Harvest 3 (Dec 11): utah-2017-02-06, utah-2022-11-28, jackson-2026-03-10.
- [x] Dec 11 (later): Seth backfill step 1 done (all five Colorado cases); utah-2018-02-18 (lake bands).
- [x] Dec 11 (night): colorado-2026-03-06 (Seth step 3), utah-2025-12-05; forecast lake-band hit searched, none found.
- [x] **Rarity lane built** (Dec 11): `climo.yml`, `build_climo.py`, scan reads it at WATCH+.
- [ ] Rarity follow-ups: check the first scheduled run (Mon Dec 14); check light-snow and cold-water
      tiers against the first live WATCH; Jackson inches from BTAC (Snowpack Tracker or ask); other
      resorts' published histories (Snowbird, JHMR, Winter Park); optional: ask Jim about older
      Alta-Collins data (pre-2004).
- [ ] Next harvest: more Seth step 3 cycles (Copper / A-Basin finales); a big-total Jackson wind bust.

- [ ] **~Dec 26: review Utah plume publish times** (`plumes` branch `publish-times.csv`, logged since
      Dec 11). 12z runs post late or not at all (Dec 9 12z: ~4:00 pm MT; 00z: ~4:05 am MT). Decide
      whether the afternoon look (3:17 pm MT) should move later or add a later plume check. Keep the
      current time until then.

## Sat Dec 12
- [ ] ~9:45 am MT: verify the Dec 12 00z plume run was archived (check-in scheduled in the Dec 11 chat).
- [ ] Same check-in: `flow` branch has the Dec 12 00z runs (5 models); `obs` branch filled; plumes branch has
      `latest/alta.md` and `latest/lake-effect.md`, and the 2-hourly plume runs skip images already archived.

## Tue Dec 15
- [ ] Verify `live/utah-2026-12-12` (fallback Wed Dec 16): Alta-Collins, UAC, Evan and Jim recaps;
      score NWS vs Jim/Evan on the band, ENS vs GEFS clusters, RRFS; update P4 and the lake-effect
      cards. (Scheduled task, 9:40 am MT.)

## Thu Dec 17
- [ ] Cadence check with Aybars: keep 3–5 cases a day?
- [ ] Second weekly season note.

## ~Jan 10 2027 — monthly playbook review (scheduled task set)
- [ ] Promote / demote / prune per the ladder in `ROADMAP.md`; check size limits; keep `decide.md`
      to one page.
- [ ] Candidates: "Split or northern-track troughs" (now 3 seasons) → trusted?; "Ridge-topping jet"
      needs a second case.

## Done
- Dec 11 (afternoon): Alta ensemble numbers + lake-effect text (plume Action), lane B + GEFS / AI GEFS /
  WeatherNext 2, SNOTEL obs Action (`obs` branch), WPC/CPC pattern discussions confirmed; cloud
  access to Open-Meteo, IEM, CAIC, Jim's blog, weather.utah.edu (via `pipeline/utah_get.sh`).
- Dec 11 (later): lane B flow table Action (`flow.yml`, `fetch_flow.py`, `flow.json`, `flow` branch).
- Dec 11: D-1 re-check of the Utah call (SKIP held; 9–14" after plumes); plume Action live (lane A);
  pipeline proposal and status pages; timing rule (after ~9:30 am MT); effort ladder; lane B/C
  decisions; AIFS ENS, Open-Meteo and CAIC notes; repo stays public; README refreshed.
- Dec 10: jackson-2024-01-09 (paired with utah-2024-01-12), jackson-2017-12-27 (big-call bust);
  live/utah-2026-12-12 marked pending.
