# Seth Linden — Seth's Weather Report (Facebook group)

Colorado meteorologist and powder skier who runs the Facebook group "Seth's Weather Report".
Aybars weighs his read heavily for Colorado because of his local knowledge (Dec 11 2026). A primary
input for Tier 3 calls alongside Joel Gratz, Sam Collentine and NWS Boulder / Grand Junction.

Track-record harvest: `cases/BACKLOG.md` (agreed Dec 11 2026).
Archive: **sethsweather.com/weather-report** — public, Nov 2024 onward, same text as his Facebook
posts (date stamps included) plus the forecast maps; roughly a quarter to a third of his posts.
Access: Facebook group "Seth's Weather Group" (facebook.com/groups/212623405490878), Aybars's account,
read with Claude in Chrome by the daily scan
when Colorado has a storm (newest one or two posts, once per run; `pipeline/SCAN.md`). Aybars can
still paste posts that matter. Store short paraphrased notes and calls, never copies of posts.

## What he's best at
- Local Colorado knowledge that model data can't give: which ranges and resorts a setup favors.
  `[yours]` `[case:1 colorado-2026-02-18]` (region ranking right at every lead)
- Statewide coverage: one post ranks every range, so it's the quickest read on where a storm favors.
- Calls his own misses in the recap, so his recaps are honest verification sources.
- Short-range placement in NW–N flow: picked Winter Park for the Feb 2025 finale and hit it (7–13" vs
  11"). `[case:1 colorado-2025-02-21]`
- Names the end of a cycle and the dry spell after it, a day or more ahead (P7 tell).
  `[case:1 colorado-2025-02-21]`

## Observed tendencies
- On the short-range models (relayed by Aybars, Dec 15 2026): RRFS is good within 24 h and very unreliable
  beyond, like HRRR; HRRR is better on total precipitation, RRFS on the rain/snow line.
  `[expert: Seth Linden, 2026-12-15]` Untested here; the rule and its tests are in `playbook/model-trust.md`.
- Says northwest flow over-delivers for the north-central mountains; on Dec 9 2026 a Trace–2"
  outlook became 2–6" at the northern ski areas. `[expert: Seth Linden, 2026-12-09]` Held Dec 14–15 2026
  (unforecast 5–6" at WP and A-Basin) `[case:1 colorado-2026-12-12]`; check against more NW-flow cases.

- Ran high on amounts in a multi-day SW-flow cycle: ~20–40% at Aspen, roughly double east of Vail
  Pass, for the 1–2 day map; under-24 h numbers were close. Sam Collentine verified better for
  Aspen. `[case:1 colorado-2026-02-18]` One case: watch for it in SW flow before discounting him.
- Under-called a long, jet-driven NW-flow storm like everyone (Winter Park 10–16" vs 41"; Joel had
  10–20" with "significant upside"). `[case:1 colorado-2025-02-21]` So far he runs high in SW flow and
  low in big NW flow: if it holds, NW flow is where to lean above his numbers.

- Named the finale and the warm, dry week after it at D-3, with resorts north of I-70 favored, in
  NW flow; beat OpenSnow's D-4 by a wide margin. `[case:2 colorado-2025-03-23, colorado-2025-02-21]`
- Away for stretches (holidays, spring break); log "Seth: away" rather than "not found".

Add calls from his posts to `live/` logs and Colorado cases, then score them here.

## Calibration so far
| Case | Call (lead) | Observed | Verdict |
|---|---|---|---|
| colorado-2025-02-21 | Storm 2 map, Sun 8pm – Wed 5am (D-0): Winter Park 10–16, Steamboat 18–26 | Winter Park 41 (Sun night – Wed) | Big miss low (everyone was) |
| colorado-2025-02-21 | Finale map, Thu 2pm – Fri 9am (D-1): Winter Park 7–13, Vail/Breck 5–10 | Winter Park 11 | Hit, right resort favored |
| colorado-2026-02-18 | First wave to 5am Wed (D-1 AM): San Juans 10–16, Elks 9–15, NW 6–12, Summit/Grand/Clear Creek 4–10 | 48 h to Wed AM: San Juans 12–15, Aspen 9–12, Steamboat 9, Vail 7, Copper 6, Breck/A-Basin 4, Winter Park 2 | Hit west and south; low end to below east of Vail Pass |
| colorado-2026-02-18 | Map to 8am Thu (D-1 PM): Aspen 24–36, Wolf Creek 30–40, Steamboat/Vail 12–18, I-70 east of Vail Pass 9–15 | 72 h: Aspen 19–20, Wolf Creek 28, Steamboat/Vail 13, Loveland 10, Copper 8, Breck/Winter Park 6, A-Basin 5 | Ranking right, amounts high (Aspen below his low end; I-70 about half) |
| colorado-2025-03-13 | Two-wave storm (D-2 map): I-70 ski areas 7–15", west of Vail Pass favored; San Juans 14–24" | Vail 16", Snowmass 20", Winter Park 11", most 5–12"; Wolf Creek 30" | Hit, placement right; San Juans low |
| colorado-2025-03-23 | Tue storm (D-1): 6–12" ski areas, west of Vail Pass favored | Winter Park 9", Highlands/Steamboat 8", Vail 5", BC 4" (24 h, plus 1–4") | Amounts in range; placement wrong (he said so) |
| colorado-2025-03-23 | Clipper Thu night – Fri (D-1): 2–6" north-central | Winter Park 5" | Hit (Joel: coating–2") |
| colorado-2025-03-23 | Finale Sat (D-3): 6–12" favoring north of I-70; big warm-up after | Winter Park 12" Fri night – Sat night, A-Basin 9"; warm, dry week | Hit, best call on file at D-3 |
| colorado-2024-12-27 | Finale rest of Mon (D-0): 1–5" north-central | Winter Park 5" by day + 1" | Hit |
| colorado-2024-04-27 | Upslope storm (D-4): strongest Sat – Sun; 1–3" liquid for the Front Range / northern CO; foothills heavy snow | Den/Bou 1.25–3" rain, foothills 10–26"; I-70 resorts 12–20" over 72 h, little on Sat | Hit on where the water went; no resort call |
| colorado-2026-03-06 | Slow low (D-1): west side 7–13", Front Range mtns 6–12", Summit/Grand 4–10" (downslope hole) | Winter Park 14", >12" many Summit/Grand resorts, foothills 9–15" | Low on Summit/Grand (trusted the hole); hit east of the Divide |
| colorado-2026-03-06 | Tue-night wave (D-1 → D-0): T–2" → 1–4" ski areas | 4–9" (Breck 9", WP 7") | Far low (everyone was) |
| colorado-2026-03-06 | Sun wave (D-1): 4–10", A-Basin/Loveland/WP favored | Winter Park 5" | Low end |
| colorado-2026-12-12 | Sat night add-on (D-0, Sat 5 pm): +½–3"; recap said the Fri storm favored NW/W Colorado and gave Loveland–WP "much less than expected" | Sun AM: Steamboat 5", others 0–1" | hit; honest recap |
| colorado-2026-02-18 | Fri wave (D-0): I-70/locals 4–8, Elks–San Juans 6–16, San Juans a foot+ | 48 h to Sat: Wolf Creek 32, Silverton/Purgatory 12, Snowmass 8, Highlands 4, Copper/Winter Park 5, A-Basin 2, Keystone 1 | San Juans hit; Aspen and I-70 at or below the low end |
