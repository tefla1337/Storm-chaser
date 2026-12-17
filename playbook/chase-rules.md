# Chase rules (Aybars)

Personal rules the system applies on top of the forecast. Open questions for Aybars are at the bottom.

## Trip tiers
Defined in `ROADMAP.md` §1 (the only copy of the table; `decide.md` carries the notice and bar per
tier for the call). Tier 1 lodging must be dog-friendly. Taos is parked. Below, "Tier 1 destinations"
in older text means Alta/Snowbird and Jackson.

## Home base and targets
- Home: Denver (RiNo). Vehicle: AWD Subaru Outback Wilderness on Blizzaks, so chain laws
  aren't the limit; road closures are.
- **Destinations (Tier 1–2 trips):** Alta/Snowbird, Jackson Hole (Targhee only once a Jackson trip is planned).
- **Tier 3 / local baseline:** Winter Park, Copper, A-Basin; Aspen and Steamboat in drive range.
- **Parked:** Taos.

## Rough drive times from Denver (verify; conditions vary)
| Target | Time |
|---|---|
| Winter Park / Copper / A-Basin | ~1.5–2 hr |
| Steamboat | ~3–3.5 hr |
| Aspen | ~3.5–4 hr |
| Taos | ~4.5–5 hr |
| Alta / Snowbird | ~8 hr |
| Jackson | ~8–9 hr |

## Known failure modes `[yours]`
1. **Marginal temps:** lots of moisture, but warm, dense snow or rain at the base or mid-mountain.
2. **Too big:** so much snow and wind that terrain or roads stay closed while there.
3. **Wind board:** wind compresses the snow so it doesn't ski like powder.

## Decision rules
- **Rules are defaults, not vetoes** `[yours]` (Dec 10 2026): never miss a great storm because a
  rule said SKIP. Override with stated reasons when a storm's own evidence is strong; when unsure,
  surface it as a WATCH rather than filtering it out.
- A Tier 1 or Tier 2 chase has to clearly beat the Colorado baseline for the same days, after the drive.
- Default to skipping pattern P1 (warm southwest flow / AR) and pattern P4 (weak front,
  lake-effect lottery) unless something specific changes the picture.
- For pattern P5 (too big), aim for the tail and the clearing day, not the peak.

## The season-level bar (from Aybars's answers below) `[yours]`
- **Out-of-state budget for 2026–27:** 2–3 chases total: one or two Tier 2 solo "ski-bum" trips
  (~3 nights, stretched if it's really good; cheapest decent lodging; SLC is cheaper than Jackson) and
  one Tier 1 trip with Sarah (5–6 nights at most). Days are the real budget. Always driving, never
  flying, for Utah and Jackson alike (Aybars, Dec 13), so lead times assume a full drive day each way.
- **So the real question is relative:** Tier 1, is this plausibly *the* best cycle? Tier 2, is it
  one of the top few? On a bad year the best storm may still be mediocre; on an average year the best is
  usually a big one.
  - System support (built Dec 11, `pipeline/RARITY.md`): a simple rarity read for each cycle (is this
    rare for an average season?), ski quality weighted above water, since big-water AR storms can ski
    like slop. Not a "season's best" probability: seasons vary too much to make that checkable. `[yours]`
  - With a fixed number of chases, the bar starts high early in the season and comes down as the
    season runs out with chases unused. `[yours]` (Dec 13 2026: passed on a decent Dec 22–23 Utah
    storm as "too early to spend a Tier 2 on"; was `[prior]`)
- **Target conditions for a Tier 1 or 2 trip:** 20–40" across the cycle, right-side up, low density
  (not ~9:1 slop), not wind-hammered; 2–3 good days; a bluebird day after is a big plus.
- **Pattern preference:** often better to chase the end of a good cycle (pattern P7) than the
  biggest single storm.
- **Local Colorado chasing:** nearly any day works, so the bar is low.
- **Lead time:** 2–3 days to commit is fine; earlier heads-up (3–5 days) to start tentative
  plans. Tier 1 (with Sarah) needs a soft plan on the radar at 5–7 days, expecting to cancel often,
  and ideally dog-friendly lodging.
- **Weekends:** soft preference for longer chases (easier to flex work); not a hard rule.
- **Lodging:** SLC → cheap, well-reviewed Airbnb. Jackson → Victor/Driggs, Idaho (cheaper);
  Teton Pass conditions therefore matter every day of a Jackson trip.
- **Routes:** prefers I-70 over I-80 to Utah. Roads, not the car, are the limit.
- **Aspen:** get there very early or stay over; car camping is strictly enforced now.

## Trip policy (proposed Dec 17 2026; the numbers wait for Aybars's yes)
Turns a Tier 1 or Tier 2 signal into an action without re-deciding everything. Tiers and notice:
`ROADMAP.md` §1. The windows he can travel: `live/season-*.md`, "Available windows". A signal outside an
open window is tracked for verification only.

### Sliding bar
**Rule:** the rarity a cycle needs before it spends a trip comes down as the season runs out with trips unused.  **Status:** yours (the numbers are a proposal)
**When:** a Tier 1 or Tier 2 signal inside an open window.  **Do:** take the forecast cycle's most likely
total at the destination resort and read its percentile (`pipeline/RARITY.md` §5; until that table is built,
use the climo tiers: top 10% = rare, top 25% = notable). At or above the bar: the brief says it clears and the
soft plan starts. Below: WATCH for the record. Ski quality must pass too (`decide.md` §3): a big wet or
wind-hammered cycle doesn't clear on size. If only the high end of the range clears, say so.

| Cycle starts | Tier 1 | Tier 2 |
|---|---|---|
| To Jan 15 | top 5% | top 10% |
| Jan 16 – Feb 28 | top 10% | top 20% |
| March | top 20% | top 25% |
| April on | any notable cycle that skis well | same |

With one Tier 2 trip left, use the Tier 1 column. A finale (pattern P7) is judged on the whole cycle it ends.
**Evidence:** Aybars, Dec 13 and Dec 17 2026 (the direction; no storm has tested the numbers).  **Against:** none.  **Reviewed:** 2026-12-17

### Hold a bed you can cancel
**Rule:** when a signal clears the bar at heads-up range, book lodging that cancels free, and cancel it if the storm fades.  **Status:** yours (proposed)
**When:** Tier 1 at 5–7 days, Tier 2 at 4–5.  **Do:** the brief names the nights and asks for the listing's
free-cancellation deadline. The COMMIT call (2–3 days) lands before that deadline; if the deadline is earlier,
the brief says it forces an early call. Tier 1: dog-friendly. Tier 2: cheapest decent that still cancels; if
only non-refundable is cheap, wait for COMMIT. Have ready: two or three saved listings per destination
(SLC; Victor/Driggs) with their cancellation terms.
**Evidence:** Aybars, Dec 17 2026.  **Against:** none.  **Reviewed:** 2026-12-17

## Past chases → cases to file (priority)
| Chase | Dates | How it went | Case |
|---|---|---|---|
| SLC | Jan 12, 2024 + | Roads closed (I-80 wind, detour closed), huge snow, high wind, variable, slow openings | utah-2024-01-12 (P5) |
| Jackson with Sarah | Feb 1–9, 2025 | Some good, some bad; very variable; not worth that many days; "chased the wrong storm" | jackson-2025-02-01 |
| Aspen Highlands | ~Feb 18, 2026 | Great snow, low base; fun but not quite worth it; car-camping trouble | colorado-2026-02-18 |
| Alta/Snowbird with a friend | Apr 2–3, 2026 | Solid, variable quality; worth it in a rough season. Apr 3 best day | utah-2026-04-02 |

All four are now filed in `cases/` (Aspen is partial). Two local day trips are filed too: Winter Park Feb 21 2025 and A-Basin Mar 23 2025 (both pattern P7).

## Rules learned from your past chases `[yours]`
- **Big precip ≠ good skiing.** Total water, density stack, wind, access and timing together decide
  it. (Jan 2024, Feb 2025)
- **Don't drive on the wind day.** The frontal / arctic-boundary day closes I-80, US-40 and passes.
  Leave after it passes. The NWS discussions for the route say so the afternoon before (Cheyenne
  and Salt Lake had High Wind Warnings for Jan 12 2024; Grand Junction flagged squalls and ~70 mph
  gusts for the Feb 17 2026 Aspen drive day). `[case:3 utah-2024-01-12, colorado-2026-02-18, jackson-2024-01-09]`
- **Don't arrive for the peak of an outlier cycle.** Extreme danger means SR-210 closures and
  interlodge. Aim for the tail and the cold, calm day after. (Jan 2024)
- **Size long trips to the good window, not the whole active period.** A week in a warm pattern
  spends the trip; arrive for the cold change and stay flexible. (Feb 2025)
- **The warm pattern is usually visible at D-3.** If the forecast says atmospheric river and rain to
  7,500–8,500 ft, believe it. (Feb 2025)
- **Right-side-up double storms into a clearing day work.** (Apr 2026)
- **Base depth matters.** On a thin base, discount the totals; check open terrain. (Feb 2026)
- **Aspen logistics:** arrive very early or book a place; no car camping. (Feb 2026)
- **Terrain opens in order** (interview, Dec 12 2026). Patrol opens the busiest lift-served terrain
  first, plus whatever avalanche terrain sits above it. Steeper, more exposed, wind-loaded zones and
  zones far from the base (longer rescues) come later, often late morning, afternoon or the next
  day. Wind loading usually matters more than the snow amount. Do: on a storm day, plan the morning
  around what opens first and treat the deep zones as a bonus; resort Instagram is the fastest
  source. Details by resort in `sites/`.
- **Late openings can bake.** In a warm storm, or with sun the next day, terrain that opens a day
  late can ski heavy (Jackson, Feb 2025). Low, sun-facing pods (Copper's Resolution, Highlands' Deep
  Temerity) go first, so ski them at opening and move on.
- **Storm days need trees.** In flat light, tree-lined terrain (glades, or chutes with trees on both sides,
  like Jackson's Alta Chutes) skis far better than open slopes. Moderate open pitches are the hardest
  to read, harder than steep ones. Do: score a storm day by how much tree-protected terrain is likely
  to be open; save the open bowls for the clear day after. (Dec 12 2026)
- **The best days are cycle finales.** The last refresh before a forecast dry spell, on a base that recent storms already softened. Even 8–9" can be all-time. (Winter Park Feb 21 2025, A-Basin Mar 23 2025, Alta Apr 3 2026)

## Open questions for Aybars
- [ ] Sliding bar: confirm or change the numbers in the table.
- [ ] Available windows: fill the table in `live/season-2026-27.md`.
- [ ] What the Tier 1 trip needs to be for both of you (Sarah's must-haves and deal-breakers, the dog, work
      from the road, nights, non-ski days):
- [ ] Saved listings: two or three refundable places per destination, dog-friendly for Tier 1.

## Aybars's answers (Dec 2026; the rules above came from these)
- [x] Season pass(es): Ikon / Epic / other?
      Full ikon
- [ ] Fly or drive: is SLC / JAC flying an option, and at what lead time?
      SLC and Jackson are both driveable and im happy to lead time, 2-3 days, but ideally more, at least to be on my radar so i can start making tenative plans before pulling the trigger
- [ ] PTO / work: how much notice is needed, and how many chase days per season?
      This 26/27 season I'll have maybe 2-3 total chases, the total days tbd, but there's basically the "ski-bum" option where i travel solo and cheapily, basically do the minimum time, and cheapest accomodation (slc easier than jackson). Maybe 2-4 days total. Then maybe one longer chase where i convince sarah to join. So basically the bar is fairly high, i gotta know if this storm is worth chasing in the context of a full season, like how likely is it that this is the BEST storm of the season. On a bad year, that might still be pretty shit. But on an average year, that's often a pretty good sized storm. that type of decisionmaking is tough. For local chasing (anywhere in CO on my list) I can make nearly any day work
- [ ] Weekdays vs weekends: any constraints?
      For local chasing (anywhere in co within my list) there are basically no constraints aside from ad-hoc stuff (sarah has an appt and needs the car, i happen to have an uncharacteristic amount of work, etc.) For longer chases, then soft preference for weekends, just to make the drive easier if trying to balance with work (when possible, i dont take PTO and just flex my hours, but if lots of meetings, can be hard. I dont have many meetings but sarah does), but not that big of a deal either way
- [ ] Minimum bar for a Tier 1 trip (e.g. storm total, density, number of good days).
      I think this has to be within the context of the season. I dont really have a great sense of how "rare" a storm is. But if had to throw some figures out, for a tier 1 trip, total snow, lets say 20-40" across the storm cycle. Right side up snow, fairly low density, not some 9:1 slop, or so wind effected that it skis like it barely snowed. Fluffy, very skiable, fun, forgiving. 2-3 good days. I like storm skiing, but i also love a good blue bird the next day. Ive learned that sometimes its better to chase the end of a good cycle, even if that individual storm isnt more than like 12" or something. You get progressively better conditions and then one storm, and then high pressure, and then you get a few days of stellar conditions (especially if it stays cool enough, wind is cooperative etc.) It all kinda depends on how the storm cycle goes (1 big storm and done, 2 in close proximity, a whole broader pattern and then the "last burst" or something)
- [ ] Lodging: where you stay at each target, and how far ahead you book.
      If SLC, I do an airbnb. When im ski bum tripping, as cheap as possible as long as it looks decent. Bedroom in a shared house, basement unit, whatever. Just has to be well reviewed. Dont usually need a ton of lead time to book these, but more is still better. For jackson hole, i stay in victor/driggs idaho usually because its cheaper, airbnb or motel, whatever is cheaper. But that is still more expensive than SLC. If its NOT a ski bum trip ie sarah is coming, its basically same rules for SLC, but ideally 3-5 days lead time (even if its just getting it on the radar, so sarah can begin to think about it) and a bit nicer, ideally dog friendly otherwise we have to figure out dog coverage in denver, which is doable, but just another thing to plan. Sarah likes victor/driggs more and would be willing to go one more time this year (we went in november for Jackson opening and thanksgiving), there it would be an airbnb again
- [ ] Any past chases you remember well, even roughly, to seed the "yours" rules.
In february 2026, roughly the 18th, i chased a storm to Aspen highlands. I remember it was great, but very low base, so it was fun, but nto quite worth, and i had to car camp which went rough because they're very strict about it aspen now. I can drive through anything (extensive winter driving experience, outback wilderness with fresh snow tires, lifted, etc.) but if the roads are closed or get blocked, im still screwed. So for aspen chases in particular, i gotta REALLY get up early, or camp there.
April 2026, chased a storm to Alta/bird with a friend. This one was pretty solid, but variable quality snow. ID say it was worth, but in the context of a rough season. I remember april 2 was pretty good but stormy, April 3rd was my favorite day.
February 2025, chased a storm to Jackson with Sarah. We stayed up there for about a week From feb 1 to feb 8 or 9. Another storm where there was some good and some bad. Very variable snow quality. It was a decent chase, but i definitely came away a little frustrated because for that many days... it wasn't quite worth it. I have often felt like i end up chasing the "wrong" storm
January 2024 had a chase to SLC, this was a memorable one. Left denver on Jan 12, went up through i80 (i dont like this way, i prefer i70 when possible)  i80 shut down due to wind, went down to steamboat, then west again. TLDR: all the roads closed and i was fucked, had to find a hotel and stay somewhere 2 hours away from SLC for the night. From what I remember, there was a shit ton of snow, but the wind was so high, and again, somewhat variable snow, that things took forever to open, mixed quality snow etc. It wa[s an example of chasing big precip... but not all precip is created equal.] *(completed from chat, Dec 10 2026)*
