# Rarity: research notes and design (Dec 11 2026)

**Decided with Aybars, Dec 11:** build the climatology lane (`climo.yml`, `build_climo.py`, `climo`
branch). The read is simple: is this cycle rare for an average season? Ski quality counts slightly
more than water, because AR storms can bring huge water and ski like slop or wind board. No "chance
it's the season's best": seasons vary too much for that to be checkable. Percentiles can be quoted
but aren't the headline. The label has two parts, how rare and what kind of rare: a big AR week is
a "very rare wet storm (ski quality common)", never just "common" (Aybars, Dec 11).

**What's built:** see `pipeline/README.md` (lane G) and `latest/climo.md` on the `climo` branch.
Alta's own daily Collins record (new snow, water, density since 2004–05) turned out to be published
behind the season chart on alta.com/weather; that's now the LCC source, with light snow (≤10%
density) as the headline measure. SNOTEL cold new snow (settled-depth gain on days averaging ≤28 °F) covers every other target; cold
water ranked a record cold Jackson dump (Jan 2023) as common because cold storms carry little water,
while cold new snow ranks it notable and Mar 2024 rare, and calls the warm AR weeks common (Dec 11 check).
The research below led to it.

## 1. Data

| Source | What | Record | Access | Verdict |
|---|---|---|---|---|
| SNOTEL daily (NRCS AWDB API) | Accumulated precip (water), SWE, depth, temp | Snowbird 1989–, Phillips Bench 1979–, Targhee 2006–, Berthoud/Copper/Grizzly/Tower/Independence 1978–80–, Loveland 1992–; Atwater 2022–, Castle Peak 2024– (too short) | Public, no key; reachable from cloud sessions and Actions (tested Dec 11, one call per station) | **Use now** for water |
| JHMR Rendezvous Bowl / Raymer plots (BTAC "white sheet") | Daily new snow and water, by hand | 1974– | BTAC Snowpack Tracker and the archive's historical-data page | **Best Jackson source** for inches; check access before relying on it |
| Alta-Collins study plot | Daily new snow, water, density | 2004–05 on alta.com (plot since 1980) | Alta's season chart (`/ajax/snowfall-history`, one POST per season); older seasons list snow days only | **In use** (lane G) |
| Resort season totals (OnTheSnow, recaps) | Season and month totals | ~10–15 yr | Public | Context only |
| Colorado plot data | — | — | None found like BTAC's | SNOTEL only |

Facts worth keeping (season context, not rules):
- Alta averages 548" at Collins (44 years) with mean density 8.36%. 2025–26 was the least snowy season
  on record (321") but water was 80% of average: a warm season looks far worse in inches than in water.
- Wasserstein & Steenburgh (2024): Alta's top-5% 12-h events are ≥12" or ≥1.1" water. Water
  extremes come in SW and WNW flow about equally; snow extremes favor WNW (colder, higher SLR).

## 2. What the prototype shows

Method: daily new water = day-to-day change in SNOTEL accumulated precip (clamped ≥0). Ski season
Nov 15 – Apr 15. Rolling 3- and 7-day sums, declustered (biggest window first; a window is kept only if its
end date is at least 2W-1 days from every bigger kept one: 5 days for 3-day windows, 13 for 7-day). For each
season: the best and third-best event. Complete seasons only, through 2025–26.

**Depth vs water check (Snowbird SNOTEL, 7 days):** settled-depth gain undercounts big cycles by about
half (Jan 2024: 34" gain vs Alta 87"; Apr 2023: 35" vs 57–63"; Jan 2026: 31" vs ~64"); small storms
come out close. **Water is the ranking unit.** Snow inches need plot data or an SLR estimate.

**Water overrates warm storms:** Phillips Bench's Dec 2025 AR was a 99th-percentile 5-day water event,
with rain well up the mountain. A rarity score needs a warm flag (station temperature, or the forecast
snow level vs resort elevation).

Season-best 7-day water (inches), complete seasons:

| Station (target) | Seasons | Season best p10 / p50 / p90 | 3rd-best p50 | 2026–27 so far |
|---|---|---|---|---|
| Snowbird (LCC) | 37 | 3.7 / 5.2 / 7.4 | 3.4 | 4.1 |
| Phillips Bench (Teton Pass / JHMR) | 46 | 2.9 / 3.6 / 5.5 | 2.5 | 2.7 |
| Grand Targhee | 20 | 2.9 / 3.7 / 4.5 | 2.6 | 3.6 |
| Berthoud Summit (Winter Park) | 47 | 2.1 / 2.9 / 4.2 | 1.9 | 1.6 |
| Copper Mountain | 47 | 1.5 / 2.2 / 3.3 | 1.4 | 1.1 |

How often a season's best 7-day water stayed below X:
- Snowbird: 4" 16%, 5" 46%, 6" 73%, 7" 86%
- Phillips Bench: 3" 15%, 4" 61%, 5" 85%, 6" 93%
- Berthoud: 2.5" 30%, 3" 53%, 3.5" 70%, 4" 79%

Timing: the season's best 7-day event came after Dec 11 in 84% (Snowbird), 80% (Phillips Bench) and
81% (Berthoud) of seasons. January is the most common month at all three.

Spot checks against cases (Snowbird 5-day percentile of all events): Jan 2–9 2026 99th (6.3"),
Jan 2024 90th, Apr 2023 89th, Mar 2025 80th, Feb 2018 49th. These line up with how the cases ranked.
Cycles longer than a week (Jan 2024: 87" over 8 days) need the 7-day or a cycle-length window.

## 3. Design notes (first proposal; superseded where the decision above differs)

1. **Climatology tables (new lane, rebuilt monthly or once a season).** Per target: event
   percentiles (3- and 7-day water), season-best and 3rd-best distributions, by month. A small
   markdown table on a data branch, the same way the other lanes work. No Claude usage.
2. **In the daily scan, for any WATCH:** forecast cycle water at the matching station → event
   percentile, "chance this beats the season's eventual best" and "chance it's top 3", adjusted for
   season-to-date (a season that already had a 4"+ week raises the Tier 1 bar). Flag warm cycles.
   Converting forecast water at the resort point (Utah Snow Ensemble at Collins, NBM) to the station
   needs a ratio per site, fit from past storms (e.g. Collins vs Snowbird SNOTEL).
3. **Later:** inches and SLR from BTAC's Rendezvous Bowl record for Jackson; ask whether Alta-Collins
   12-h data can be shared (Jim or Alta) for LCC.
4. **The bar itself:** with 2–3 chases a season and ~80% of season-bests still to come in
   mid-December, an early-season Tier 1 GO should need roughly a 90th-percentile cycle. The bar
   falls as the season runs out (the limited-choices rule in `chase-rules.md`). Tune with Aybars.

## 4. Still open
- Jackson inches: BTAC Rendezvous Bowl (1974–). The archive form refused a scripted POST (Dec 11);
  try the Snowpack Tracker, or ask BTAC.
- Other resorts' published daily histories (Snowbird, JHMR, Winter Park): check like Alta's.
- Pre-2004 Alta-Collins: Jim likely knows how to get it; low priority.
- Wind isn't in any of these records; the scan applies P6 from the forecast.
