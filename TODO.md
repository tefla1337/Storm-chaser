# To-do

Working list. Check items off and prune as they're done. Structural changes (new playbook files,
roadmap, pipeline design) still need Aybars's OK.

## Priorities (set Dec 11 2026)
1. **Verify the plume Action** (Sat Dec 12, ~9:45 am MT check-in is scheduled).
2. **Check lane B** (700 hPa flow table, built Dec 11): first scheduled runs Sat Dec 12 ~09:47 UTC
   (00z) and ~21:47 UTC (12z) on the `flow` branch. Fold into the Sat check-in. Tune `flow.json`
   (sites, wet threshold, P6 bold) after a real storm.
3. **Daily scan** (ROADMAP §4 step 3): one scheduled run ~9:30 am MT reading lanes A–B + OpenSnow,
   following the effort ladder, silent unless a tier threshold is crossed. Biggest functional gap:
   nothing watches the 5–10 day window yet.
4. **Tue Dec 15 verification** of `live/utah-2026-12-12` (scheduled, 9:40 am MT).
5. **Season note** `live/season-2026-27.md`: sets the relative bar for Tier 1–2.
6. Then: brief format; lane C (CAIC, five sites already given); case harvesting.

## Open now
- [ ] First `live/season-2026-27.md` weekly note: snowpack and base by region (resort reports),
      notable storms so far, chases used (none).
- [ ] Storm check: Jackson Fri–Sat (Dec 11–12) plus an active pattern from Sun into next week
      (Alan, Dec 10). Open `live/jackson-…` if next week's storm reaches WATCH (4–6 days).
- [ ] Snapshot spec (ROADMAP §4 step 1): now folded into `pipeline/PROPOSAL.md` (lanes); lane B's
      format is in `pipeline/fetch_flow.py` (docstring) and `pipeline/README.md`.
- [ ] Brief format: rework with Aybars (what goes first, length, numbers vs. words).
- [ ] Paste `PROJECT_INSTRUCTIONS.md` into the claude.ai Project (its instructions predate the tiers).
- [ ] Cloud allowed sites: weather.utah.edu and ensemble-api.open-meteo.com still blocked in a new
      session (Dec 11, proxy 403): recheck the claude.ai allowed-domains list; consider adding
      ensemble-api.open-meteo.com, looper.avalanche.state.co.us, mesonet.agron.iastate.edu and
      wasatchweatherweenies.blogspot.com so scheduled runs need no browser for public sources.
- [ ] Harvest 3: weak-front, band-only lake-effect case (P4); Utah big-call bust (lead: Feb 6–7 2017,
      Jim's "Forecast Hits and Misses"); wind bust jackson-2026-03-12. Then 3–5 a day against
      `cases/BACKLOG.md` gaps (older-season Utah, Colorado finales and busts at Copper / A-Basin,
      utah-2025-12-05).

## Sat Dec 12
- [ ] ~9:45 am MT: verify the Dec 12 00z plume run was archived (check-in scheduled in the Dec 11 chat).
- [ ] Same check-in: `flow` branch has the Dec 12 00z IFS + AIFS runs; skim `latest/summary.md`.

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
- Dec 11 (later): lane B flow table Action (`flow.yml`, `fetch_flow.py`, `flow.json`, `flow` branch).
- Dec 11: D-1 re-check of the Utah call (SKIP held; 9–14" after plumes); plume Action live (lane A);
  pipeline proposal and status pages; timing rule (after ~9:30 am MT); effort ladder; lane B/C
  decisions; AIFS ENS, Open-Meteo and CAIC notes; repo stays public; README refreshed.
- Dec 10: jackson-2024-01-09 (paired with utah-2024-01-12), jackson-2017-12-27 (big-call bust);
  live/utah-2026-12-12 marked pending.
