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
  `[case:8 jackson-2025-12-17, jackson-2025-12-24, jackson-2026-01-03, jackson-2025-02-01, jackson-2025-02-13, jackson-2025-03-13, jackson-2020-01-08, jackson-2021-02-02]`
  `[contradicted: 1 jackson-2024-03-01]` (a jet-driven SW storm where RIW's mountain and valley calls beat Alan's)
- Its mountain range can hit in moderate NW-flow events (Dec 2025: 1–2 ft vs 18–19").
  `[case:1 jackson-2025-12-04]`
- NWS long-term sections state the post-storm dry pattern plainly (SLC Feb 19 2025 "high
  confidence"; BOU Mar 22 2025 "dry and progressively warmer"; RIW Jan 8 2025 ridge from Tue):
  use them as a second source for the P7 finale tell.
  `[case:5 utah-2025-02-13, colorado-2025-03-23, jackson-2025-01-10, utah-2019-02-02, utah-2021-12-14]`
- Salt Lake City's ensemble ranges for the Cottonwoods have been good (Christmas 2025, Jan 8 2026),
  but its headline level (advisory vs warning) and wording ("moderate") can understate a big
  storm up high, warm or cold. `[case:7 utah-2025-12-24, utah-2026-01-02, utah-2023-02-26, utah-2021-02-11, utah-2026-12-12, utah-2021-12-14, utah-2020-01-08]`

## Calibration so far
| Case | Office | Call (lead) | Observed | Verdict |
|---|---|---|---|---|
| utah-2019-11-25 (front) | SLC | Mountains 5–10", high end 14" (D-1) | Collins 10.5" | hit |
| utah-2019-11-25 (main storm) | SLC | "1-3 feet" many mountain areas Wed – Fri night (D-1) | Collins 53.5" Nov 27–29 | low (above the top) |
| jackson-2019-11-27 (main storm, D-2 → D-1) | RIW | 6–12" → 8–16" → 10–20" mountains, isolated 2 ft | Rendezvous 19" (archive Nov 30), 25" by RIW's own Fri–Sat report, 20" resort 24 h | hit (top of range or just over; early calls low) |
| jackson-2019-11-27 (lead waves, D-0) | RIW | 4–8", locally 12" through Thu night | Rendezvous 14" (archive Nov 28–29) | low (marginal) |
| jackson-2025-12-17 (Wed storm) | RIW | 8–14" above 8,500 ft in the Tetons/Gros Ventre/Winds, peaks 16–20" (D-1) | 5–8" JHMR, 5" Targhee | high (range-wide number vs. resort obs; Alan Smith's 2–5" was closer) |
| jackson-2025-12-17 (Wed wind) | RIW | 700 mb winds 60–80 kt → surface gusts 50–60, 70–80 possible (D-1) | 90 mph tram top, 60 mph JH airport | ridge-top gusts above their surface-gust range, as expected for an exposed summit |
| jackson-2025-12-24 (snow level) | RIW | "around 8,000 ft" (D-2), ~7,000 ft by Christmas sunrise (D-0) | Rain to ~9,000 ft JHMR, 9,500–10,000 ft elsewhere | low by 1,000–2,000 ft |
| jackson-2025-12-24 (cold half) | RIW | Fri ≥4 in 5 for 6"+, <1 in 4 for 12"+; Sat continental, Tetons 1 in 3 for 6"+ (D-1) | 12–17" two-day at resorts | low (cold orographic) |
| jackson-2025-12-27 (Sat wind) | RIW | 700 mb below 50 kt; high gusts isolated (D-0) | Significant JHMR lift closures | public-impact wind call, not a ridgetop forecast |
| utah-2025-12-24 (snow level) | SLC | Rain below 9,000–9,500 ft N Utah through Thu AM (D-1) | Rain to 9,600 ft at Collins | hit |
| utah-2025-12-24 (cold half) | SLC | 6–12", up to 20" upper Cottonwoods; high confidence (D-0) | Alta 16", Snowbird 19" storm totals | hit |
| utah-2026-01-02 (storm 2) | SLC | Warm, moisture-rich; Winter Weather Advisory only (D-1) | 27–35" Cottonwoods, 3.6" water | under-signaled |
| utah-2026-01-02 (storm 3) | SLC | Upper Cottonwoods 8" to >20" depending on NW-flow duration (D-1) | Alta 22", Snowbird 27" | hit (top of range) |
| jackson-2026-01-03 (storm 2) | RIW | 8–16" mtns, 18–24" locally Tetons, through Mon AM (D-1) | 7–13" by Mon AM | high |
| jackson-2026-01-03 (storm 3) | RIW | 4–8" Tue + 12–18"+ Tue night – Wed; Thu "much lighter" (D-1) | 8–14" two-day; Thu 8" Targhee | high Tue–Wed, low Thu |
| jackson-2025-02-01 (AR, D-3) | RIW | 3–4 ft favored slopes Fri night – Sun night; 30% chance of valley rain | 20–30" to Mon AM; rain to 7,000–7,500 ft, 0.8" in Jackson | high on totals, low on snow level |
| jackson-2025-02-13 (storm 1, D-1) | RIW | 50–80% chance of 1 ft+ western mtns | 8–21" | hit |
| jackson-2025-02-13 (storm 2, D-1) | RIW | ≥8 in 10 chance of >1 ft through Mon night | 47" four-day | low (cold orographic) |
| jackson-2019-02-23 (D-0, Sat PM) | RIW | ~4 ft storm total western mountains, 2 ft valleys | Rendezvous 63", Raymer 62" (6 pm Sat – 5 pm Wed) | low (mild orographic); Tue update ~5.5 ft close |
| jackson-2020-01-08 (weekend, D-3) | RIW | Upslope decreasing, "minimizing snowfall chances into the weekend" | 24–29" above 9,000 ft Fri night – Mon AM | wrong; reversed by D-2 |
| jackson-2020-01-08 (storm 1, D-2 → D-1) | RIW | Tetons 10–15" → advisories, "as much as 2 feet" in NW mountains; discounted model SLRs | Rendezvous 28–32" (archive) | low (cold orographic); headline understated |
| jackson-2021-02-02 (storm 1, D-0) | RIW | 6–10" mountains, locally higher with the WNW wind shift | Rendezvous 17–18" | low (upside flagged) |
| jackson-2021-02-02 (storm 2, D-1 → D-0) | RIW | 2–6" by Fri AM → 6–12" mountains; warning upgrade overnight | ~2 ft in under 24 h both sides of the Tetons; Rendezvous 28", Raymer 37" | far low (cold NW orographic) |
| jackson-2021-02-02 (storm 3, D-0) | RIW | Advisory; guidance overestimating vs radar and webcams | Rendezvous 13", Raymer 7.5" | hit (right to trim) |
| jackson-2020-01-08 (weekend, D-3) | PIH | Eastern Idaho mountains 8–16" Sat, similar Mon, "a few feet" by early next week; nearly all GFS/ECMWF members | 24–29" Tetons Fri night – Mon AM, more Tue | hit |
| jackson-2025-12-04 (D-1) | RIW | 1–2 ft mtns, 8–12" valleys | 18–19" upper mtn | hit (mtns) |
| utah-2025-02-13 (final storm, D-1) | SLC | 4–8" (25th–75th pct); dry pattern after, high confidence | 10–13" Cottonwoods; dry into March | low on snow, hit on pattern |
| colorado-2026-02-18 (D-3) | GJT | Gusty Mon–Tue; decent mountain snow Tue through much of the week, details uncertain | 21–28" Aspen resorts Tue–Fri; windy Tue | hit (qualitative) |
| colorado-2025-02-21 (D-3) | BOU | A few inches above 8,000 ft Thu–Fri; then "prolonged drying" | 11" Winter Park; dry Feb 22 – Mar 2 | low on the finale, hit on the dry spell |
| colorado-2024-04-27 (D-1) | BOU | Warnings; ~2"/hr for 6+ h in the upper foothills and eastern mountains | >25" near Mt Audubon; 2–6" along the Divide (Winter Park) | hit for the zones named; not a Winter Park forecast |
| colorado-2024-12-27 (D-1) | BOU | 6–12" most mountains, ~1 ft Park Range; more rounds Wed night – Thu | ~8" Winter Park mid-mtn; Thu 2–5" came | high on Winter Park, hit on the pattern |
| colorado-2025-03-23 (D-2) | BOU | 6–12" Sat, locally more; "prolonged warming" next week | 8–12" at most I-70 resorts; dry, mild week | hit |
| colorado-2025-03-23 (D-1) | BOU | 5–10" passes; dry and warmer through Thu | 2–12" I-70, ~8–9" A-Basin | hit |
| jackson-2023-01-26 (D-1) | RIW | "Several feet possible" in the western mountains | 34–46" | hit (qualitative) |
| jackson-2024-03-01 (D-1) | RIW | >90% for 18"+ mtns, isolated 3 ft; warning for Jackson Hole valley | 22–42" mtns; 16–21" in town | hit (beat Alan on the valley) |
| utah-2023-04-03 (D-1) | SLC | Significant storm, rates to 3"/hr, moist unstable NW flow | 18–36" most, 60"+ LCC | hit (qualitative) |
| utah-2024-02-15 (D-1) | SLC | 9–14" (25th–75th), "ceiling relatively low" | 15–21" at several resorts | low; percentiles too tight |
| jackson-2024-12-26 (D-1) | RIW | 84+ h of snow, "impressive" totals (80%); 40% chance of valley rain/snow mix Sun | ~3 ft at 8–9k; valley rain Sun | hit (qualitative) |
| jackson-2025-01-01 (D-1) | RIW | 60–80% for 6"+ in the Tetons Wed – Thu AM; advisories | 12–13" | hit |
| jackson-2025-01-10 (D-1) | RIW | 8–14" Tetons; high pressure Mon night – end of week | 9–14" JHMR, 17" Targhee; dry Tue–Thu | hit (Targhee slightly over) |
| jackson-2025-03-13 (weekend, D-3) | RIW | Light snow showers in the west; gusty wind Sat PM, stronger Sun | 17–30" Thu–Sat night; 71 mph summit gust Sun night | far low on snow, hit on wind |
| jackson-2025-03-13 (Sun wind, D-1) | RIW | High Wind Warnings; 700 mb to 75 kt Sun evening; >3 in 5 for 6"+ Tetons Sun | 71 mph JHMR summit; 5–11" dense | hit |
| utah-2024-01-12 (D-3) | SLC | Mountains 5–8 ft, 3–6" SWE Fri–Sun (AR-fed NW flow) | 87" at Alta Jan 8–15 | hit (order of magnitude) |
| utah-2024-01-12 (D-1, route) | CYS | High Wind Warnings on I-80 corridors Fri; snow squalls Fri PM | I-80 closed for wind on the drive day | hit |
| utah-2023-02-21 (D-3) | SLC | Terrain 1–2 ft widespread, locally 3 ft+; "moderate to high impact" | 26–30" Central Wasatch by Thu AM, 36" Provo mtns | hit |
| utah-2023-02-26 (D-1) | SLC | Advisories; intense Mon band north of I-80; "more moderate" midweek amounts in the central/northern mountains | Upper Cottonwoods 34" / 2.7" by Wed AM | low (under-signaled) |
| utah-2024-12-13 (weekend, D-3) | SLC | Track split 54% south / 46% north (Canadian-led) | North track verified; Wasatch 4–8", Tetons 23" | useful flag |
| utah-2024-12-13 (D-2) | SLC | Clipper 1–4" mtns; weekend ~70% for >0.5" SWE / 5–8", Cottonwoods 0.6–1.2" SWE | LCC 12" Fri; weekend 4–8" | far low (clipper); low end (weekend) |
| utah-2025-03-17 (D-2) | SLC | Mountains 6–12", locally more in upper Cottonwoods; lake-effect showers possible | LCC 30" / 2.05"; valley band transient | low |
| jackson-2024-01-09 (D-3) | RIW | "More potent system" late Tue; ensembles split on timing and amounts | 17–20" by Thu AM | vague but right direction |
| jackson-2024-01-09 (D-1, storm 2) | RIW | Weekend amounts decreased; High Wind / blizzard west of the Divide Fri (80–90%) | 14–17" Thu–Fri; 66 mph tram; weekend storm went south | hit on wind and the weekend trend |
| jackson-2017-02-06 (D-1) | RIW | Up to 20" Tetons through Fri, then 12–22" heavy wet snow; 2.75–3" water mtns, 1.5–2" valley mostly rain; flood watch | 1.8" / 24 h at Rendezvous; 76" in 7 days; ~1.6" rain in town | high-impact call right; snow total low for the week |
| jackson-2017-02-06 (wind, D-0) | RIW | 700 mb SW to 70 kt; wind products east of the Divide only | 90+ mph valley gusts reported, poles down | missed the Jackson valley windstorm |
| jackson-2017-12-27 (D-3) | RIW | Fri–Sat: models "in general disagreement", took the Canadian middle | ~2" | useful flag |
| jackson-2017-12-27 (D-1) | RIW | Winter Storm Warning; 20–28" above 9,500 ft, locally 34" | ~2" (5–6" for Dec 27–30) | far high |
| utah-2017-02-06 (D-0) | SLC | Winter Storm Warning N of I-70: 1–2 ft, ridge gusts >80 mph | Alta 5", N Wasatch 14–23"; Ogden Peak 94 mph | hit north and on wind; far high in LCC |
| utah-2017-02-06 (D-3) | SLC | Mid-week jet drifting north, significance "waning"; WAA areas of the north favored | Plume went north; LCC skunked | right direction |
| utah-2025-12-05 (D-1) | SLC | Mountains 1–3 ft of heavy, wet snow; Winter Storm Warning | Alta 15", Snowbird 13", 8–12" elsewhere | high on snow (SLR <10:1) |
| utah-2018-02-18 (D-1) | SLC | Significant, very cold storm; questioned models' dry Monday QPF | 12–23" resorts; Monday snow showers came | hit |
| utah-2018-02-18 (D-0) | SLC | Lake band the "biggest question mark", low confidence; warnings extended | Alta 3" Mon night; benches >20" storm total | honest (low confidence was right) |
| utah-2021-02-11 (cycle, D-1) | SLC | Widespread 2–3" SWE in the mountains, locally up to 5", over 7 days; storm 2 10–20" higher terrain | LCC 4.0–6.65" SWE (Feb 12–18); Alta 19" storm 2 | low on the cycle (LCC above "locally up to 5""); storm 2 hit |
| utah-2021-02-11 (storm 3, D-1) | SLC | Winter Weather Advisory, several 12 h periods of ~4–8" through Tue night | Alta 65" Mon 11 pm – Thu AM; Extreme danger, SR-210 closed 2 days | far low (headline and amounts) |
| utah-2019-02-02 (storm 1, D-3) | SLC | "Very preliminary" 9–18" mountains, snow levels 6–7 kft Sat | Collins 15.5" / 2.37"; rain/snow ~7–8 kft | hit |
| utah-2019-02-02 (storm 1, D-2 → D-1) | SLC | Advisory range in the north, amounts suppressed by very low ratios; snow level 7–8 kft | 15.5" from 2.37" (~6.5:1) | hit |
| utah-2019-02-02 (cold storm, D-5 → D-1) | SLC | "Exceptionally cold", low-density, high accumulation (Jan 31); Winter Storm Warning, long duration (Feb 4) | Collins 34" / 2.22" Feb 5–6 at 6–7% | hit (no mountain number given) |
| utah-2019-02-02 (pattern, D-5 → D-4) | SLC | Ridging by Fri (Feb 2); dry by Thu AM (Feb 3) | Dry Thu – Sat AM | hit |
| utah-2021-12-14 (storm 1, D-1) | SLC | Warnings all mountains; 10–18", locally higher in the Cottonwoods | Collins 22.5" / 2.14"; LCC 18–23" (UAC) | hit (upper end; Cottonwoods flag right) |
| utah-2021-12-14 (storm 2, D-1) | SLC | Around a foot or slightly more, northern mountains; then "a major decrease in expectations", advisory | Collins 20" / 1.11" | low (×1.7); headline understated |
| utah-2021-12-14 (pattern, D-6 → D-3) | SLC | Sat largely dry under a ridge (Dec 12); dry, cold weekend, good agreement (Dec 15) | Dry Sat – Tue | hit |
| utah-2020-01-08 (storm 1, D-1) | SLC | 4–8" most northern mountains Wed PM – Fri AM, "nothing to get excited about" | Collins 25.5" / 1.10" (Jan 8–10) | far low (×4.2; cold, ~23:1) |
| utah-2020-01-08 (storm 2, D-1) | SLC | Mountains 7–15", locally higher; Winter Weather Advisory | Collins 24" / 1.16" in a day; Alta 25" in 24 h | low (×2.2); headline understated |
| utah-2020-01-08 (cycle, D-4 → D-3) | SLC | GFS 3–5.5" water, "could exceed 6 feet" vs ECMWF ~1 ft (Jan 7); "potential of 3 to 6 feet" north and central mountains through Wed (Jan 8) | Collins 73" / 3.29" Jan 8–14; advisories only all week | hit (sided with the GFS range) |
| utah-2020-01-08 (pattern, D-5 → D-4) | SLC | Brief high Wed, then a "caboose" storm Thu night – Fri | Dry Wed – Thu; Collins 15" Fri Jan 17 | hit |
| utah-2020-02-05 (warm AR in NW flow, D-1 → D-0) | SLC | 10–20" Wasatch → 1–2 ft; pockets over 2" of water; higher density; advisory | Collins 33" / 5.52" (17%), Snowbird 29"; Big Cottonwood 12–18", Park City 9–13" | low in Little Cottonwood (×2.2 → ×1.8); elsewhere 7–18", mostly at or under the range; density right in kind; headline understated |
| utah-2020-11-07 (front, D-2) | SLC | 4–8" above 6,500 ft through Sat night | Collins 6" / 1.04" by 8 am Sun | right (middle of the range) |
| utah-2020-11-07 (storm, D-1 → D-0) | SLC | Wasatch 8–14", locally higher, by Sun 11 pm, watch cut to an advisory; Sun 2:59 am 2–6" more | Collins 27" by Sun 4 pm (21" of it after 8 am), Snowbird 21", UDOT Alta 19", Spruces 10" by Mon AM | low in Little Cottonwood (×2.5 Collins, ×1.9 Snowbird); inside at Spruces; headline understated |
| utah-2024-03-23 (front and Sun, D-0) | SLC | Advisory, Sat 3 pm – Sun midnight: 6–12", to 15" upper Cottonwoods | By Sun 4:30 pm: Collins 24", Snowbird 21", Brighton 20", Solitude 14", Park City 11" | low in upper Little Cottonwood (×2.5 or more), near or just over the range elsewhere |
| utah-2024-03-23 (Sun showers, that morning) | SLC | 2–8" more by midnight; showers widespread after 10 am, graupel | Dawn to about 4 pm: Collins 12.5", Snowbird 10.5", UDOT Alta 7.5", Brighton 6", Spruces 3" | process right; amount low at Collins and Snowbird only |
| utah-2025-03-03 (storm 1, D-2 → D-0) | SLC | Mountains 7–14", more in the Cottonwoods (early Mar 1); by that afternoon Wasatch 6–12", locally higher in the upper Cottonwoods, by Tue 11 am, uncertainty "unusually high"; cut to 5–10" at D-0; Mon 4:34 pm up to 6" more by Tue 11 am | Collins 17.5" by 4 am and 23.5" / 2.14" by 4 pm Tue; after Mon 4:36 pm at least 10" by 4 am and about 16" by 4 pm; Snowbird 21", Solitude 10", Park City 7" | low in Little Cottonwood (6–12": ×1.9 to ×2.6; 5–10": ×2.3 to ×3.1; "up to 6"": ×1.7 to ×2.7 the top; the higher figures run five hours past the call); inside or near the range elsewhere; the cuts went the wrong way |
| utah-2025-03-03 (storm 2, D-1 → D-0) | SLC | 1–2 ft, up to 3 ft then 30" in the upper Cottonwoods, by Fri 5 pm; warning | Collins 28" / 2.24" by Fri 4 pm, Snowbird 25", Brighton Crest 29", Solitude 15" | hit |
| utah-2022-11-28 (D-0) | SLC | Lake band >80%, CAMs near-unanimous; central Wasatch upgraded to warning | Band formed, went to north/east Salt Lake Valley; Cottonwoods 14–15" | band yes, placement no; warning-level total reached anyway |
| jackson-2026-03-10 (Thu wind, D-1) | RIW | 700 mb 50–90 kt; 40–60 mph gusts, isolated 70; 60–90% for >55 mph | Tram 69 mph by early Thu, 110 Surprise Pinnacle | hit |
| utah-2026-04-02 (D-0) | SLC | Progressively colder storms; advisory 4–8" more through Fri AM | ~12" storm 2 | low end / slightly low |
| colorado-2026-03-06 (D-1) | BOU | 6–14" mountains and foothills; warnings for two zones | Winter Park 14", >12" Summit/Grand | hit |
| colorado-2026-03-06 (Tue wave, D-0) | BOU | Northern mountains up to 3" | 4–9" | low |
| colorado-2025-03-13 (D-1) | BOU | Several inches Thu night, a few more Sat PM | Winter Park 11" | low-ish (qualitative) |
| utah-2026-12-12 | SLC | 5–9" Cottonwoods, locally >12" upper Cottonwoods; confident lake-effect band, most mountain snow from it (D-1) | Alta 17–18", Snowbird 16", BCC 8–13"; band 4–5 h over Davis Co., not LCC | hit on upper LCC amount and band placement; wrong on why LCC got it (orographic) |
| utah-2026-12-12 | SLC | Stepped back: confidence "quite low", no advisories (D-0) | as above | under-signaled |
| colorado-2026-12-12 (Fri night) | BOU / GJT | Mountains 2–6" (BOU), 4–6" with "anemic" moisture (GJT) (D-0) | Divide 2–3"; Steamboat 10–13", Snowmass 7"; GJT: models underperformed | BOU hit on the Divide; GJT low west of it |
| colorado-2026-12-12 (Sun night) | BOU / GJT | 0.5–2" north (BOU); Park Range under 3" (GJT) (D-1) | WP/A-Basin 1", Steamboat 3" | hit |
| jackson-2026-12-16 (Fri–Sat, D-0) | RIW | 6–12" Tetons / SW Yellowstone through Sat | Rendezvous and Raymer 7", Targhee 16" | hit (low end at JHMR, above at Targhee) |
| jackson-2026-12-16 (Sun–Mon, D-1) | RIW | 4–8" NW mountains; 60–80% for 6"+ Tetons by Mon PM | Raymer 11–13", Targhee 15–17", Rendezvous 5–7" | hit range-wide |
| jackson-2026-12-16 (Tue front, D-0) | RIW | 40–80% for 4"+, best odds of 6"+ Tetons; 700 mb jet 55–65 kt; gusts 30–45 widely | 4–7"; JHMR summit gust 58 mph | hit |
