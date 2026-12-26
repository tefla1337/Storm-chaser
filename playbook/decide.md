# Decide: GO / WATCH / SKIP

**In a Project chat, read `PROJECT_INSTRUCTIONS.md` first and follow it.** It is the current version of the Project's
instructions; where the text pasted into the Project is older or differs, the repo's version applies (`DECISIONS.md`, Dec 21 2026).

The front door. One page. Rules give the default and the checklist; judgment makes the call.
Never skip a storm that looks exceptional on its own evidence just because a rule says SKIP. Details live in the files linked here; tiers are defined in
`ROADMAP.md` and `chase-rules.md`.

## 1. Which tier, and how much notice?
| Tier | Heads-up | Commit | Bar |
|---|---|---|---|
| 1 (with company) | Soft plan at 5–7 days | 2–3 days | Plausibly the best cycle of the season |
| 2 (solo, Utah or Jackson) | 4–5 days | 2–3 days | Clearly beats Colorado; a top-few cycle |
| 3 (Colorado) | 1–2 days | Day before | Better than the other Colorado options |

Tier 3 on snow that falls while the lifts run: allowed, if the timing is spelled out (`chase-rules.md`, "Storm days").

## 2. What pattern is it? (`patterns.md`)
- **P1 warm AR / ridge:** default SKIP for Tiers 1–2; look for the exit (P8). Already on a trip in it?
  Find the one good window: the cold morning before the warm-up, or sheltered terrain under a wind hold.
- **P4 weak front + lake-effect hopes (Wasatch):** default SKIP unless a band is organized, *or* it's really
  a cold orographic NW-flow event in LCC (lean high, `model-trust.md`). Never chase a forecast band's
  placement, however confident the forecast: bands are a bonus, not a plan.
- **P5 too big:** target the tail and clearing day; check roads and the drive-day wind.
- **P7 finale:** the favorite. Look for "dry from day X" after a base-building run. Commit on the setup.
- **P8 warm → cold change:** time the arrival for the cold side; the cold end is the prize, so don't
  leave the day it arrives.

## 3. Will it ski? (`method.md` step 5)
- Density stack: right side up (P3) raises the score; upside down (P2) lowers it.
- Wind during the heaviest snow (P6): regional 700 mb flow ≥40–50 kt at Jackson means holds; 50–90 kt has
  meant the tram closes. Wind is the most common ski-quality killer on file. (700 mb runs ~100–200 m
  below the JHMR summit: a flow index, as the rule was built, not a summit wind. Where `flow` says
  700 hPa is under the model's ground, it gives no wind.)
- Snow level vs base and mid-mountain; base depth (thin base → discount totals).
- Avalanche danger and road/canyon access (SR-210, Teton Pass, I-80/I-70).

## 4. Which numbers to trust? (`model-trust.md`, `forecasters/`)
- Lead time sets the tool (table at the top of `model-trust.md`).
- Known biases: Teton orographic phases run high vs forecast; NWS Riverton is high on range-wide
  totals in warm storms and low on Teton snow levels; Wasatch warm storms run low SLR (whether they
  also beat water forecasts is unproven: the backtest had too few warm wet days to show a direction); cold
  NW flow in LCC has often beaten the blend in cases, but the backtest could not test it, so treat it as
  a lean, not a given (`research/backtest.md`, items 4–5). Long cold NW flow at Alta: trial lean on the
  RRFS mean (`model-trust.md`).
- Jet-streak front with light model precip: can run 3–4x high. Mention the upside; for Tier 3, check
  the morning report.
- Track decides the destination at D-1 to D-3 (northern/split → Tetons; southern/AR → Wasatch).

## 5. Discretion check
Before a SKIP: is anything about this storm unusual enough to beat the default (much colder, much
calmer, much bigger, a finale on a deep base, an empty week otherwise)? If yes, call it a WATCH
and say which rule you're overriding and why. Surfacing a maybe-great storm beats filtering it out.

## 6. Make the call
In a chat (`method.md`, "Answer format"; the daily updates' format is `pipeline/SCAN.md` Write): REGION — dates — GO / WATCH / SKIP (confidence), why, phases, best
window, what would change it, sources leaned on. Compare against the Colorado baseline and the
season so far (`live/season-*.md`). At WATCH and up, add the two-part rarity read (`pipeline/scan/watch.md`,
"Rarity"): how rare from the resort-window table, what kind from `climo` ("rare ski storm" vs "rare wet storm"). Log it in `live/` if it could change a decision, and its row in `live/decisions.csv` (`method.md` §7).
