# NWS forecast offices

Office-to-site mapping and archive URLs are in `playbook/sources.md`.

## What the discussions are good for
- Key messages and probabilities (e.g. "70% chance of 2"/hr rates Wed AM").
- Explicit physical reasoning: 700 mb winds and temperatures, frontal timing, lake-effect setup.
- Which guidance they lean on ("hi-res guidance has been consistently modeling...").
- How the call moves between issuances.

## Things to watch for
- NWS totals are usually for a whole range or elevation band ("above 8,500 ft across the Tetons,
  Gros Ventre and Wind River Ranges"), not a specific resort. Compare like with like.
- They forecast for public impacts (roads, valleys, warnings), not ski quality.
- Riverton runs low on Teton snow levels in AR storms and low on cold orographic totals
  ("continental front, little moisture"), and high on range-wide totals in warm storms.
  `[case:2 jackson-2025-12-17, jackson-2025-12-24]`

## Calibration so far
| Case | Office | Call (lead) | Observed | Verdict |
|---|---|---|---|---|
| jackson-2025-12-17 (Wed storm) | RIW | 8–14" above 8,500 ft in the Tetons/Gros Ventre/Winds, peaks 16–20" (D-1) | 5–8" JHMR, 5" Targhee | high (range-wide number vs. resort obs; Alan Smith's 2–5" was closer) |
| jackson-2025-12-17 (Wed wind) | RIW | 700 mb winds 60–80 kt → surface gusts 50–60, 70–80 possible (D-1) | 90 mph tram top, 60 mph JH airport | ridge-top gusts above their surface-gust range, as expected for an exposed summit |
| jackson-2025-12-24 (snow level) | RIW | "around 8,000 ft" (D-2), ~7,000 ft by Christmas sunrise (D-0) | Rain to ~9,000 ft JHMR, 9,500–10,000 ft elsewhere | low by 1,000–2,000 ft |
| jackson-2025-12-24 (cold half) | RIW | Fri ≥4 in 5 for 6"+, <1 in 4 for 12"+; Sat continental, Tetons 1 in 3 for 6"+ (D-1) | 12–17" two-day at resorts | low (cold orographic) |
| jackson-2025-12-27 (Sat wind) | RIW | 700 mb below 50 kt; high gusts isolated (D-0) | Significant JHMR lift closures | public-impact wind call, not a ridgetop forecast |
| utah-2025-12-24 (snow level) | SLC | Rain below 9,000–9,500 ft N Utah through Thu AM (D-1) | Rain to 9,600 ft at Collins | hit |
| utah-2025-12-24 (cold half) | SLC | 6–12", up to 20" upper Cottonwoods; high confidence (D-0) | Alta 16", Snowbird 19" storm totals | hit |
| utah-2026-12-12 | SLC | 5–9" Cottonwoods, locally >12" upper Cottonwoods; confident lake-effect band (D-1) | pending | |
