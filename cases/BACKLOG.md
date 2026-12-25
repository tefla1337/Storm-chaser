# Case backlog

## Priority 1 — Aybars's own chases (all filed Dec 10 2026; see Done for gaps)
These matter most: we know how they actually skied for him.

| Case id | Region | Dates | Sources to pull |
|---|---|---|---|
| utah-2024-01-12 | utah | ~Jan 10–16, 2024 | OpenSnow Utah, AFDSLC, WWW, UDOT/road closures, Alta-Collins |
| jackson-2025-02-01 | jackson | ~Jan 29 – Feb 9, 2025 | OpenSnow Jackson (Alan Smith's Feb 3, 2025 post already describes heavy, wet, dense snow, strong winds and valley rain), AFDRIW, AFDPIH |
| utah-2026-04-02 | utah | ~Mar 30 – Apr 4, 2026 | OpenSnow Utah, AFDSLC, WWW, Alta-Collins |
| colorado-2026-02-18 | colorado | ~Feb 15–20, 2026 | OpenSnow Colorado, AFDGJT |

## Gaps to fill (harvesting restarted Dec 15 by Aybars; how candidates are chosen: ROADMAP §2)
The library leans on 2025–26, a record-warm season. Balance it.

| Gap | Why it matters | Candidates |
|---|---|---|
| Missing seasons 2018–19 to 2021–22 (added Dec 13) | No cases from these four seasons; regimes differ by season | filed: jackson-2019-02-23, utah-2021-02-11, utah-2019-02-02, jackson-2020-01-08, jackson-2021-02-02, utah-2021-12-14, utah-2020-01-08 (the Jan 2020 Utah pair). Next: a 2021–22 Jackson storm; a Colorado one from any of the four |
| Normal and cold seasons, Utah | Most Utah cases are 2025–26 | utah-2024-12 / 2025-01 storms |
| Normal and cold seasons, Jackson | Same | filed: jackson-2024-01-09 (cold, nearly 4 ft; paired with utah-2024-01-12). More 2022–23 and 2023–24 storms welcome |
| Wind busts (good totals, bad skiing) | P6 thresholds | filed: jackson-2025-03-13, jackson-2026-03-10 (wind week, little snow), utah-2017-02-06 (Utah SW wind). jackson-2017-02-06 (record AR week, valley windstorm, resort closed). Still wanted: a cold big-total Jackson storm ruined by ridge-top wind |
| Colorado local finales and busts | Tier 3 decisions, baseline | filed: colorado-2024-12-27, colorado-2024-04-27; more Copper / A-Basin cycles welcome |
| Lake-effect hits and misses | P4 vs cold NW-flow rule | live/utah-2026-12-12 verification (after Dec 14); filed: utah-2025-03-17 (lake-enhanced hit), utah-2022-11-28 (confident band missed LCC). utah-2018-02-18 (unforecast frontal band hit LCC; forecast band added 3"). Still wanted: a forecast band that hit. Searched Jim's archive Dec 11 2026 and found none: Nov 25–26 2019 (forecast band went to the Oquirrhs) and Feb 1–2 2022 (western valley) were more misses; LCC band hits on record were unforecast (Feb 2018 frontal band, Dec 30 2021 SW-flow band off the Oquirrhs, Apr 2011). Leave this open for the live logs. Second weak-trough miss lead: Feb 1–2 2022 (Jim's "About Last Night": Alta 1" at -2°F, heaviest in the western valley and Oquirrhs) |
| Forecast busts (big call, small storm) | Calibration in the other direction | filed: utah-2024-12-13 (mild), colorado-2024-04-27, jackson-2017-12-27 (consensus 12–28", ~2" fell), utah-2017-02-06 (1–2 ft called, Alta 5") |
| Cold NW flow, short vs long duration | utah-2022-11-28 went against the LCC card | A short (≤12 h) cold NW-flow event that over-delivered, or another that under-delivered |

Other candidates: (utah-2025-12-05 filed Dec 11 2026.)

## Alta storms the forecasts under-called: how they are picked (Dec 25 2026)
Why: Aybars wants to know why forecasts run low on big Alta storms, above all in warm, wet northwest flow. Two get
written up. The rule was committed before any storm was looked at; it is run by `research/pick_alta_low.py`.
- **Pool:** 3-day windows at Collins (branch `climo`, `data/alta_collins_daily.csv`), Nov 15 to Apr 15, winters 2020-21 to
  2025-26, 2.2" or more of water (`climo.md`'s "notable"). Windows are taken from the wettest down; any that shares or
  touches a day of one already taken, or a day of an already filed case, is dropped.
- **Low:** the stake got at least 1.5 times NBM's own snowfall for the same 72 h, from the 06z run of the day before the
  window opens (`research-data` `blend/asnow`; clock and matching as in `pipeline/flow_claims.py`).
- **Warm northwest:** 700 mb wind over the window (`backtest/l0_700/CLN_*.csv`), averaged as a vector, from 280 to 340 deg,
  mean temperature warmer than -10 C.
- **Pick:** low and warm northwest, the wettest two. If fewer than two, fill from low storms of any flow whose mean
  direction is nearest that range. A fill is called a fill.
- **Controls,** for later comparison: every pool storm, filed cases included, where the stake got 0.8 to 1.25 times NBM.
- If a winter lacks the data, that is said; the rule is not bent.

How the loose points are read, also fixed beforehand:
- A row dated D is 4 am MST on D to 4 am on D+1. All three dates are in the record and inside Nov 15 to Apr 15. "Touches" =
  the day right before or after. Equal water: more snow first, then the earlier window. Filed = the Utah cases' `dates:` lines.
- Filed storms can't be picked but can be controls, so they get a second pass after the first: windows that share or touch a
  filed day, wettest down, dropping any that shares or touches one taken in either pass.
- The run is the one dated the day before the window's first date (06z is 11 pm MST the evening before that date). It has only
  6 h periods that far out, so its 72 h run 5 am to 5 am MST, an hour late. Water: the 07z run of the same date, same hours.
  The run dated the first date itself, the one `flow_claims.py` uses for a single day, is shown beside it and picks nothing.
- Classes: low 1.5 and up; called well 0.8 to 1.25; high under 0.8; between 1.25 and 1.5. A missing period = no class.
- Wind needs 60 of the 72 hours. Fills go by degrees outside 280 to 340 (0 when inside but too cold), then by water.
- Known before the run: Alta's 700 mb file starts in 2021-22, so no 2020-21 storm can be picked, as a match or a fill.

## Forecaster track record: Seth Linden (Colorado) — agreed Dec 11 2026
Goal: learn how Seth forecasts and where he's right, then pull Colorado-specific knowledge into the
playbook. Counts toward the 3–5 a day. Method: `HOW-TO-HARVEST.md` §2b. Chris Horner's posts in the
same group get the same treatment.

| Step | What | Output |
|---|---|---|
| 1 | Backfill his calls into the five Colorado cases (website for Nov 2024 on, Aybars pastes older; done: colorado-2026-02-18, colorado-2025-02-21, colorado-2025-03-23, colorado-2024-12-27 (Seth away for its D-2+), colorado-2024-04-27 — step 1 complete): colorado-2026-02-18 (yours), colorado-2025-02-21 (yours), colorado-2025-03-23 (yours), colorado-2024-12-27, colorado-2024-04-27 (bust) | A Seth line per lead time in each case; scorecard rows in `forecasters/seth-linden.md` |
| 2 | Score `live/colorado-2026-12-12` once verified | Scorecard row |
| 3 | (started Dec 11: colorado-2026-03-06, colorado-2025-03-13) New Colorado cycles chosen from his posts: his big calls, his busts, finales at Copper / A-Basin / Winter Park / Steamboat | New cases that also fill the Colorado gap above |
| 4 | After ~8 scored cycles: what he's best and worst at; Colorado tidbits (which flow favors which resort, upslope vs. westerly, I-70 corridor timing) | `[expert: Seth Linden, date]` cards in `sites/colorado-local.md`; promoted only as our cases back them |

## NWS backfill
Done Dec 10 2026 for jackson-2025-02-01, jackson-2025-02-13, jackson-2025-12-04, utah-2025-02-13 and
the three Colorado cases (one or two AFDs each). jackson-2025-12-17 (D-3 RIW) and utah-2024-01-12 (D-3 and D-1 SLC, D-1 Cheyenne) backfilled Dec 10 2026.

## Done
- jackson-2025-12-17 (pilot)
- utah-2024-01-12 (yours) — Evan's posts not found by search (IDs ~33,300–33,600); low priority, case covered by Jim/NWS/UAC
- jackson-2025-02-01 (yours)
- utah-2026-04-02 (yours)
- colorado-2026-02-18 (yours) — key Aspen posts and AFDGJT D-3 read Dec 10 2026

- jackson-2025-02-13 (pair to jackson-2025-02-01)
- utah-2025-02-13 (replaces the utah-2025-02-20 candidate; a news report had conflated the storms)
- jackson-2025-12-04
- colorado-2025-02-21, colorado-2025-03-23 (yours) — full posts read Dec 10 2026
- jackson-2025-12-24, jackson-2025-12-27 (one cycle, two cases: warm half + forecast arc; wind-hold Saturday + finale Sunday)
- utah-2025-12-24 (same system as the Jackson pair; split-trough comparison)
- utah-2026-01-02, jackson-2026-01-03 (paired; Utah finale was the better out-of-state target)
- jackson-2023-01-26, jackson-2024-03-01, utah-2023-04-03 (gap cases: other seasons; cold record dump, Jackson too-big, Utah too-big)
- utah-2024-02-15 (gap case: normal season, modest orographic storm)
- jackson-2024-12-26 (gap case: normal season; upside-down middle, cold finish)
- jackson-2025-01-10 (gap case: normal season; cold NW storm on a fresh base, then a high)
- utah-2023-02-21 (gap case: cold season; pivoting front, 26–30" right side up)
- jackson-2025-03-13 (gap case: wind; 2–4 ft cycle with a windy, upside-down middle)
- colorado-2024-12-27 (gap case: Colorado finale, normal season; pairs with jackson-2024-12-26)
- utah-2024-12-13 (gap case: forecast busts both ways; northern track favored Jackson)
- utah-2023-02-26 (gap case: cold season; westerly orographic, too big at the peak, cold culmination day)
- jackson-2025-01-01 (gap case: normal season; cold dump, warm wobble, refills, then high pressure)
- utah-2025-03-17 (gap case: lake-enhanced cold NW flow; LCC 30" vs 6–16" forecast)
- colorado-2024-04-27 (gap case: big-call bust; east-wind upslope stayed east of the Divide)
- jackson-2024-01-09 (gap case: cold season; nearly 4 ft, right side up; same week as utah-2024-01-12, track split favored Jackson) — OpenSnow IDs found via JHMR's Jan 13–19 conditions report (post 33483)
- jackson-2017-12-27 (gap case: big-call bust; ridge-topping jet, mild; NWS 20–28" and OpenSnow 12–18" vs ~2")
- utah-2017-02-06 (gap case: Utah big-call bust; WSW AR skunked LCC; Dec 11 2026)
- utah-2022-11-28 (gap case: confident lake band missed LCC; front gave 14"; Dec 11 2026)
- jackson-2026-03-10 (gap case: wind week; jet-streak upside surprise; Dec 11 2026)
- utah-2018-02-18 (gap case: lake bands both ways on a strong cold front; Dec 11 2026)
- colorado-2026-03-06 (Seth step 3: over-performing slow low, jet-streak wave, then heat; Dec 11 2026)
- utah-2025-12-05 (dense AR base-builder; ENS beat GEFS on the next week's track; Dec 11 2026)
- colorado-2025-03-13 (Seth step 3: two-wave storm, west of Vail Pass favored as called; base for the Mar 23 finale; Dec 11 2026)
- jackson-2017-02-06 (record AR week, valley windstorm closed JHMR five days; pairs with utah-2017-02-06; Dec 11 2026)
- jackson-2019-02-23 (missing-seasons gap: ~7 ft in mild SW flow, under-called back half, bluebird finale; picked as a wind-bust candidate but wasn't one; Dec 13 2026)
- utah-2021-02-11 (missing-seasons gap: La Niña thin base, three colder storms, 103" at Alta, 60 h interlodge; NWS advisory far low on the NW-flow finale; Dec 13 2026)
- utah-2019-02-02 (missing-seasons gap, chosen from the snow record: warm AR then very cold front, ~5 ft right side up at Collins, 5-star clearing day; Evan ×2 low, NWS headlines right; Jim away, no post; Dec 15 2026)
- jackson-2020-01-08 (missing-seasons gap, chosen from the snow record: ~6.5 ft at Rendezvous in cold westerly flow, two bluebird days inside the cycle, Teton Pass avalanche closure; Jackson Daily Snow posts not found, OpenSnow via Sam's Mountain Collective posts and Alan via Buckrail; Dec 15 2026)
- jackson-2021-02-02 (missing-seasons gap, from the snow-record candidate list: three storms in six days, ~5 ft at Rendezvous in cold NW flow; Alan and RIW low on both orographic storms, Alan inside on the jet storm; no day-by-day ski report found; Dec 16 2026)
- utah-2021-12-14 (missing-seasons gap, from the snow-record candidate list: AR-fed cold front with thundersnow, then a "weak" second storm that gave Collins 20" vs ~10–12" called; 42.5" right side up, cold clear Sat finale on a thin faceted pack; Jim away for storm 1, Evan summaries only; Dec 16 2026)
- utah-2020-01-08 (missing-seasons gap, from the snow-record candidate list; pairs with jackson-2020-01-08: a train of cold, "weak" waves gave Collins 73" at ~22:1 in a week under advisories only; NWS ×4.2 low on storm 1 and ×2.2 on Sat; best days were the light-wind storm days and a mid-cycle bluebird day, a WSW gale spoiled the clearing day; SR-210 closed to ~2 pm Sun after a slide hit a car; Jim away Jan 11–15, Evan summaries only; Dec 16 2026)
- jackson-2019-11-27 (snow-record candidate list; Jackson half of utah-2019-11-25: 33" at Rendezvous Bowl in three days while only three lower lifts were open and the tram was two weeks out; 19–25" on the last night, at or just over the top of RIW's D-1 range; interstates closed Fri – Sat; Jackson Daily Snow posts gated, no day-by-day ski report found; Dec 25 2026)
- utah-2020-02-05 (snow-record candidate list, the wet one: a warm atmospheric river in NW flow gave Collins 33" from 5.52" of water, 17%; density called a day ahead, the water missed by every SREF member; Little Cottonwood shut 54 h, interlodge 52 h, heavy upside-down snow at the reopening; Evan summaries and UAC excerpts only; Dec 25 2026)
- utah-2020-11-07 (snow-record candidate list; checked as a possible second utah-2020-02-05 and is not one: a cold, unstable trough in light SSW flow gave Collins 33.5" from 2.54" of water, 21" of it in 8 hours; 27" by 4 pm Sun, three times the middle of Jim's 6–12"; bare ground and no lifts open; Evan summaries and UAC excerpts only; Dec 25 2026)
- utah-2024-03-23 (picked by the "Alta storms the forecasts under-called" rule: front on Sat called about right, then unstable northwest-flow showers on Sun gave Collins 16" where NBM had 3.6"; the miss was mostly water; only that morning's HRRR had it; Mon the best ski day; Evan summaries only, no avalanche rating found; Dec 25 2026)
- utah-2025-03-03 (the FILL pick under "Alta storms the forecasts under-called"; mean wind 276 deg, 4 outside the rule's range: the picked 72 h spans two storms. Storm 1, a messy closed low then a night of light NW flow, gave Collins 25" against 6–12"; the miss was all water, about twice NBM's, and mostly in Little Cottonwood. Storm 2 gave 28", as called; Evan summaries only, ski days from Alta's own account; Dec 25 2026)
- Seth backfill step 1 complete (Dec 11 2026): colorado-2025-03-23, colorado-2024-12-27, colorado-2024-04-27
