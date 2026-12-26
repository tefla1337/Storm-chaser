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
- Were these records measured the same way all along (checked Dec 26 2026, `research/backtest.md`, "Is a rarity number skewed by winters when the record was measured differently?")? Nothing found is a reason to change a mark; the short cold-snow records and the resorts' six winters could not be cleared. Berthoud's water reads 9% low before 2005-06, Independence Pass's thermometer 2 F cold before 1990-91; whether Alta's stake reads 16% more snow since 2019-20 is not settled.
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
4. ~~**The bar itself:** with 2–3 chases a season and ~80% of season-bests still to come in
   mid-December, an early-season Tier 1 GO should need roughly a 90th-percentile cycle. The bar
   falls as the season runs out (the limited-choices rule in `chase-rules.md`). Tune with Aybars.~~
   (Superseded Dec 17: no fixed percentile bar. The brief gives the percentile from section 5 and talks it through in the
   context of the season and where we are in it; `pipeline/SCAN.md`, Write step 1.)

## 4. Still open
- Jackson inches: BTAC Rendezvous Bowl (1974–). The archive form refused a scripted POST (Dec 11);
  try the Snowpack Tracker, or ask BTAC.
- Other resorts' published daily histories (Snowbird, JHMR, Winter Park): check like Alta's.
- Pre-2004 Alta-Collins: Jim likely knows how to get it; low priority.
- Wind isn't in any of these records; the scan applies P6 from the forecast.

## 5. Resort-snow cycle rarity (proposed Dec 17 2026; definition for Aybars's yes; not built)
His ask: how rare is this storm cycle, by total snowfall at the resort.

**Superseded in part (Dec 20 2026, Aybars):** the ranked unit is now a fixed 3-, 5- or 7-day window, not a
cycle; see "Changed again: fixed windows" at the end of this section. Struck lines no longer apply; in the lines
left standing, read "cycle" in the ranked set, percentile, cuts, labels, season check and build as "window" of
each length.

**Source:** the resorts' own daily reported snow, about six to seven seasons, ten resorts (Alta, Snowbird,
Jackson Hole, Grand Targhee, Winter Park, Copper, A-Basin, Steamboat, Aspen Snowmass, Aspen Highlands).
The full set is private (`CLAUDE.md`, "Private data").

**Definition**
- ~~**Active (storm) day:** a report morning with 3" or more (1" until the first run; changed Dec 20, see "Changed
  after the first run" below). Under 3" (0, a trace, 1" or 2") is a dry day. A morning with no
  report (closed, missing, or marked estimated) is a gap: it neither adds snow nor counts as dry; a cycle with a
  gap of more than one morning is flagged, and left out of the ranked set if the gap is inside its active days.~~
- ~~**Cycle:** starts on an active day after three or more dry mornings (or the first report of the season) and
  ends on its last active day. Up to two dry mornings in a row inside it do not break it; three end it. So two
  storms within about five days are one cycle, as Aybars described it (Dec 17). Dry mornings inside a cycle
  count toward its length, and their snow toward its total.~~
- ~~**Cycle total:** the sum of every report in the cycle. Also kept: its length in days, first to last active day.~~
- ~~**Ranked set:** per resort, every cycle totalling 6" or more whose first active day falls Nov 15 – Apr 15
  (a cycle running past either date keeps all its days), all seasons pooled.~~
- **Percentile:** the share of cycles in the ranked set with a smaller total (ties count half), so "top 10%"
  means 90th percentile or above. A new or forecast cycle is ranked against the set without being added to it.
  Seasons with fewer than three ranked cycles at a resort are listed but left out of the season check.
- **Labels:** the climo lane's tiers, unchanged: notable = top 25%, rare = top 10%, very rare = top 3%,
  else common.
- **Season check, as in section 2:** the median of each season's best and third-best cycle. At or above the
  median best ≈ Tier 1's "plausibly the best"; at or above the median third-best ≈ Tier 2's "top few".
- **Forecast side:** the cycle's most likely total in the resort's report, the same number the forecast log
  already calls (`snow_ml`), ~~summed over the cycle's mornings~~ summed over its mornings and ranked against the
  window of its length (rule 7 of "Changed again: fixed windows"); the low and high (`snow_lo`, `snow_hi`) are
  ranked the same way, so the brief can say "most likely notable, rare at the high end".

**Limits to say out loud**
- Six seasons support "top 10% of the cycles we've seen", not "once a decade". Very rare rests on a
  handful of cycles per resort; a season median rests on six or seven numbers.
- Reported totals depend on each resort's practice (stake, report time, rounding). Compare a resort with
  itself, never across resorts.
- 2025–26 was a record-warm outlier. Publish the cuts with and without it; if they differ by a tier, say so.
- It measures size only: no density, wind or rain line. A long chain of small days can rank beside one big storm;
  give the length with the label.

**With the climo lane:** complement, not replacement. The resort percentile leads "how rare" in the brief,
because the resort's report is what a chase is judged on (`DECISIONS.md`, Dec 16). The climo lane keeps
"what kind of rare" (light or cold snow against water) and the long record (20–47 seasons) as the check on
a short one. When the two differ by a tier or more, give both. Until this is built, the climo read leads as now.

**Build (later; `TODO.md`):** a script run locally that reads `private/` and publishes only the table per
resort: seasons, cycles counted, the three cuts, the two season medians, with and without 2025–26. Never
daily rows or single cycles.

### Fixed before the first run (Dec 20 2026)
Aybars approved the build Dec 20. These details were fixed before any real result was read; the storm-day rule,
the cycle total and the length check were changed after the first run (next section, which the lines below
already follow). `pipeline/rarity_cycles.py` implements them; its tests check each one. The cycle lines are
struck: fixed windows replaced them the same day ("Changed again: fixed windows", below).
- **Report morning:** a row whose `estimated` is "no" (any case, spaces trimmed) and whose `snow_in` is a
  readable value. Readable means a plain non-negative number (digits, optional decimal point) or "T"/"trace"
  (any case), which counts as 0. ~~Under 3.0" is dry; 3.0" or more is active (a storm day). Changed Dec 20 from 1.0"
  (see "Changed after the first run").~~ Every report morning now counts at its value (fixed windows, below).
- **Gap morning:** a row with `estimated` yes, unknown, blank or anything other than "no"; a blank or unreadable
  snow value (including a negative number); or a date with no row at all. Two rows for one resort and date:
  identical, they count as one; different, the date is a gap.
- **Season:** Jul 1 to Jun 30, named by its start year ("2025–26"). Only complete seasons count: every season
  before the one holding the run date. Each resort's days are walked per season from its first to its last
  report morning.
- ~~**Cycle:** opens on an active day when none is open. It stays open until three dry mornings have been seen
  since its last active day; gap mornings are skipped in that count (neither dry nor active) and never close a
  cycle. It ends on its last active day; one still open at the season's last report ends at its last active
  day. Total = the sum of every report morning from its first to its last active day, dry mornings inside
  included (§5's "the sum of every report in the cycle"; changed Dec 20 from "dry mornings inside add 0"); dry
  mornings after its last active day add nothing. Length = calendar days from first to last active day, inclusive.~~
- ~~**Gaps and cycles:** a cycle with more than one gap morning in total between its first and last active day
  is left out of the ranked set ("excluded for gaps"). A cycle with more than one gap morning combined in the
  three calendar days before its first active day and the three after its last active day is "flagged": kept
  in the set, and counted. Those six days are read by the same rule even outside the walked days, so a date
  with no row there is a gap (a cycle on opening or closing day is usually flagged).~~
- ~~**Ranked set:** per resort, cycles totalling 6.0" or more whose first active day falls Nov 15 – Apr 15
  inclusive, not excluded for gaps, from complete seasons, pooled.~~
- **Percentile** of a total x against a set S of n cycles: 100 × (count below x + half the count equal to x) / n.
  A forecast is ranked without being added.
- **Cuts:** notable 75, rare 90, very rare 97. The cut for p is the smallest member of S whose own percentile is
  p or more; if there is none, the table says "none (no member reaches threshold)". Label, from the total's own percentile:
  97 or more very rare, 90 or more rare, 75 or more notable, else common; "unavailable" for an empty set. A tier
  is given only when S has a cut for it: a total above every member of a set with no very-rare cut gets the
  highest tier that has a cut, or common if none (a set of fewer than 17 cycles never gives very rare; one
  cycle gives only common). For a member of S this matches the cuts; between members the cuts are descriptive only. Each
  resort's table says how many cycles the very-rare tier rests on, with a plain warning when it is fewer than 3.
- **Season check:** seasons with at least three ranked cycles at that resort; per season the best and
  third-best ranked totals; the table gives their medians and the number of seasons. Seasons with fewer are
  listed by name.
- **Without 2025–26:** the same computation with that season left out entirely, both sets' cuts printed. The
  table marks a resort when, for any tier, its cut in one set gets a different label (the label rule above)
  ranked against the other set than against its own, and separately any cut that exists in only one set. This
  tier test replaces the earlier "cut differs by more than 1.0 inch" mark (Dec 20, PR 77 revision 3), which
  §5's "if they differ by a tier" did not ask for.
- **`--check`:** prints the four required column names and only a count of any other columns, and counts
  `estimated` and `snow_in` values by category, never printing a raw value or header cell. A file missing a
  column, or with a date-like resort name, is refused without echoing any cell. The default run prints the same
  unreadable-date and `estimated` category counts to the screen, and stops without writing (nonzero exit) when a
  file has no report morning at all.
- ~~**Output:** per resort, aggregates only: seasons used, set size, cycles excluded and flagged, the three cuts
  with the count at or above each, the two season medians, and the median length of cycles at or above the
  rare cut, and the length check's result (below). Never daily rows or any cycle's dates. Each published cut and season median is one cycle's total
  (a median over an even number of seasons is the mean of two), with no date or other detail of that cycle; on
  a small set the very-rare cut is often the resort's largest cycle on record. Resort names are the one value
  from the files that is published (in `--check`, the headings and the JSON keys): they are the table's keys.~~

### Changed after the first run (Dec 20 2026, Aybars; superseded the same day by fixed windows, below)
This is a definition change made after real results were seen, on Aybars's decision, not a tuning step. The
first run (1" active day) chained cycles into multi-week stretches: the median length of cycles at or above the
rare cut was 14 to 34.5 days across the ten resorts (Jackson Hole 34.5, Grand Targhee 26, Alta 23, Steamboat
23). Resorts report 1" or more on about half of mid-winter mornings, in whole inches, so the three dry mornings
that close a cycle came seldom, and a "cycle" read as a stretch of a season rather than a storm cycle. What
changed:
- ~~**Storm day:** an active day is a report morning of 3.0" or more, the scorecard's storm morning (`SLICE_WET`
  in `pipeline/score_forecasts.py`). A dry morning is a report morning under 3.0" (0, 1" and 2" alike); three
  since the last storm day end the cycle. Gaps are read as before.~~
- ~~**Cycle total:** the sum of every report morning from the first to the last storm day, the 1–2" mornings
  inside included, as §5's definition says. This replaces "dry mornings inside add 0".~~
- ~~**Length check:** for each resort, the all-seasons median length of cycles at or above the rare cut must be
  10 days or less. If any resort is over, the table opens with "Length check failed: not for publishing
  (RARITY.md §5)" naming the resorts, the JSON lists them, and the run exits 3 after writing both files. A
  failed table is not published. The bound was fixed before the re-run.~~
~~The ranked-set floor (6.0"), window, gap rules, tiers and everything else above are unchanged.~~

### Changed again: fixed windows (Dec 20 2026, Aybars)
A second definition change after real results were seen, on Aybars's decision. Neither run was published. The 1"
run gave rare cycles (at or above the rare cut, all seasons) a median length of 14 to 34.5 days. The 3" run failed
the 10-day length check fixed before it at six resorts: Alta and Snowbird 17.5 days, Jackson Hole and Steamboat 16,
Grand Targhee 12, Winter Park 11. A forecast covers about a week at most, so
a forecast total has to be compared with stretches of the same length. This departs from §5's original "total
over the cycle": cycles sprawled, so the ranked unit is now a fixed window, and a long forecast cycle is handled
by rule 7. What was decided ("Best 3-, 5- and 7-day totals"):
1. **Window lengths:** W = 3, 5 and 7 calendar days, each ranked on its own, per resort.
2. **Window total:** the sum of the W report mornings (each at its reported value; no storm-day threshold). A
   window holding any gap morning (the gap rule above, a date with no row included) is skipped. The table gives,
   per resort and W, how many windows starting Nov 15 – Apr 15 inside each season's walked days (first to last
   report morning) were skipped for gaps, out of how many.
3. **One window per storm:** declustered as the climo lane does (section 2, `pipeline/build_climo.py`
   `events()`): biggest window first; a window is kept only if its end date is at least 2W−1 days from every
   bigger kept one (5 days for W = 3, 9 for W = 5, 13 for W = 7). Ties: earlier end date first. Declustering
   runs over every window at the resort; the ranked set is then picked from the kept windows.
4. **Ranked set, per W:** kept windows totalling 6.0" or more whose first day falls Nov 15 – Apr 15, from
   complete seasons, pooled. A window's season is its first day's.
5. **Percentile, cuts, labels** (with the small-set cap) and the very-rare "rests on" warning: as in "Fixed
   before the first run", per W.
6. **Season check, per W:** each season's best and third-best ranked window (seasons with 3+ ranked windows);
   the table gives the two medians and the season count.
7. **Forecast use (read by hand: the scan applies it to the published table, `pipeline/SCAN.md` Think, "Rarity"; no code calls `window_for()`):** a forecast cycle of 1–3 days is ranked against W = 3, 4–5 days
   against W = 5, 6–7 days against W = 7. A longer cycle is ranked by its best 7-day stretch against W = 7, and
   the brief gives the cycle's length beside the label.
8. **Removed:** the storm-day threshold, the cycle's open and close rules, cycle gap exclusion and flagging, and
   the length check; none applies to a fixed window.
9. **Output:** `resort_windows.md` / `.json` (the script keeps its name, `pipeline/rarity_cycles.py`). Per resort
   and per W, for all complete seasons and without 2025–26: seasons, n, windows skipped for gaps, the three cuts
   with the count at or above each, the rests-on count and warning, the season-check medians and season count,
   and the 2025–26 tier mark. Aggregates only, never daily rows or any window's dates. Each published cut and
   season median is one window's total (a median over an even number of seasons is the mean of two), with no
   date or other detail of that window; on a small set the very-rare cut is often the resort's largest window on
   record. Resort names are the one value from the files that is published.
The report-morning, gap-morning, season, complete-season, percentile, cut, label, season-check, without-2025–26
and `--check` rules of "Fixed before the first run" are unchanged. These rules were fixed before any windowed
result was read. Known limit carried from the climo lane: a storm close behind a bigger one can come back as a
smaller window holding its tail (`IMPROVE.md`, "Back-to-back storms may leave tail windows").

### Added: percentile marks and gap naming (Dec 21 2026; for Aybars's yes, fixed before the run)
Aybars asked for the percentile itself (Dec 17), and three cuts can't give it. This adds to the output (rule 9) and
changes no window, ranked set, percentile, cut, tier or label. Known when it was fixed, from the Dec 20 table: Alta's
all-seasons sets hold 49 to 93 windows and other resorts fewer, and the 7-day gap shares were Grand Targhee 39%,
A-Basin 37%, Aspen Highlands 23%, Copper 21% (the last two about a fifth at 5 days too). No decile had been computed.
1. **Marks:** p10, p20 … p90 and p95, per resort and window length, for the "all complete seasons" set only (the
   scan reads no other), each by the cut rule above (the smallest member whose own percentile, ties half, is at or
   above it; "none" when no member is). p90 is the rare cut. The "without 2025–26" set keeps its cuts and no marks.
2. **Minimum set: 40 windows;** a smaller set prints its cuts and no marks. The sampling error of a percentile is about
   √(p(1−p)/n): at the 90th it is 5 points, half a decile, at n = 36, rounded up to 40. At 40 it is 4.7 points at the
   90th and 7.9 at the 50th, four windows sit between deciles, and p95 rests on 2 windows with no ties. Storms bunch
   within seasons, so the real error is larger. When p95 rests on fewer than 3 windows the table calls it a rough mark.
3. **What this publishes:** each mark is one window's total, no date. The marks add at most 9 inch figures per resort
   and window length (ten marks, p90 already published). The page prints two season sets, one inside the other, so
   count both: from at most 10 figures (three cuts and two medians in each) to at most 19. Worst case with no tied
   totals, a marked set of 40: 17 figures are window totals as printed, and the other two are medians over an even
   number of seasons (the mean of two windows), each of which can let one more total be worked out: 19 of the 40
   (48%). The share falls as the set grows. Ties give away more windows than that: those ranked between two equal
   marks have that total too. Still no daily rows and no listing of windows, but it shows the shape of each set, which
   the cuts did not.
4. **Reading a forecast total:** the percentile is among that resort's 6"+ windows of that length, not all days. Take
   the highest mark the total reaches and the next one up: "between about the 80th and 90th percentile". Never an
   interpolated single figure: the set's error is about as wide as the step between marks. Less than 1" under the next
   mark (resorts report in whole inches): "just under the 90th-percentile mark". At or above the highest mark printed:
   "at or above the Nth percentile", N being that mark's own (95 only when p95 has a value; with p95 "none" it is 90
   or lower); under p10: "below about the 10th percentile"; under 6.0": below the table's floor, no percentile.
   "About" because a total at a mark is at least that percentile, but one under it can already reach it, by up to half
   the tie at the next smaller total (0.8 points at n = 64 with no tie).
5. **Gap naming:** the top of the page names every resort and window length whose skipped share (rule 2 above, all
   complete seasons) is above 15%; exactly 15% is not named. Reason: if every storm lost to gaps were bigger than the
   rare cut, a share s lost puts that cut at 90 × (1 − s) in the full record. That falls below the notable line, 75,
   at s above 16.7%, rounded down to 15%. It assumes storms are lost at the same rate as windows. From the Dec 20 page
   already published, it names 11 of the 30 resort-windows, at four resorts: Grand Targhee and Arapahoe Basin at 3, 5
   and 7 days, Aspen Highlands at 3, 5 and 7, Copper at 5 and 7. The shares quoted above were known when 15% was set,
   and all exceed it.

## 6. Reading it for a forecast
The steps an update or a chat follows (moved here from `SCAN.md` §2 on Dec 23 2026, unchanged: they are needed only at WATCH or higher).

For anything at WATCH or higher: a simple read of how rare the cycle is in an average season, ski quality first. At a resort in the resort-window table the two parts come from two sources; say which is which. Neither read is a trip threshold.

**How rare: resort snow** (the resorts in `research-data` `rarity/resort_windows.md`; definition and rule 7: §5, "Changed again: fixed windows").
1. Take the forecast's most-likely total in the resort's report (`snow_ml`, the same inches as the forecast log).
2. Pick the window by the forecast cycle's length: 1–3 days → the 3-day table, 4–5 → 5-day, 6–7 → 7-day; a longer cycle uses its best 7-day stretch against the 7-day table, and the words give the cycle's length beside the label.
3. **If that window's "all complete seasons" set prints percentile marks (p10 to p95), lead with the percentile:** the highest mark the total reaches and the next one up, e.g. "between about the 80th and 90th percentile of Alta's 6"+ 5-day storms", never one interpolated figure; at or above the highest mark printed, say "at or above" that mark's own percentile (not the 95th when p95 prints "none").
4. Then the tier: compare with that window's cuts under "all complete seasons" and say which marks (notable, rare, very rare) the total reaches. At or above a cut means at least that tier. Below a cut does not rule that tier out (a forecast is ranked by its own percentile, and just under the cut it can already reach it): say "just under the rare mark", never "not rare" or "not top 3%". With no marks printed (a page from before the rerun, or a set too small) give the cuts read alone, worded the same way.
5. The season check adds scale: at or above its median best, "at least the size of the median season's best 5-day stretch".
6. Read `snow_lo`–`snow_hi` the same way, in words ("reaches the notable mark, the rare mark at the high end").

**Stake mismatch:** the table counts each resort's headline, but `snow_ml` is our scored stake (`pipeline/obs.json` "reports"). Where they differ (Jackson: Rendezvous Bowl vs a headline that leans to the snowier plot; Steamboat: summit vs the mid-mountain headline), rank a headline forecast if we have one; otherwise call the read a proxy ("about the rare mark, on our stake against the resort's headline record") and give no tier or percentile.

**Caveats, in words:**
- The all-seasons set warns the very-rare tier rests on fewer than 3 windows: call very rare a rough mark.
- The table says a cut changes tier without 2025–26 and the forecast sits near that cut: note it lightly.
- The page names that resort and window under "Gap share above 15%" (on a page without that list: its "windows skipped for gaps" line shows a large share): say its percentile and tier are less sure.

**What the words come to in a winter** (Dec 26 2026, a description: `research/rarity_same_word.py`, rules in its header, fixed before it ran). Storms a winter that reach each mark, the middle of ten resorts
(six winters of reports, 6"+ storms, windows skipped for gaps allowed for), and of the gauges paired with them (ski measure, 16 to 24 winters):

| Mark | 3-day, resorts | 3-day, gauges | 7-day, resorts | 7-day, gauges |
|---|---|---|---|---|
| notable | 3.9 | 4.8 | 2.1 | 2.4 |
| rare | 1.6 | 1.8 | 0.9 | 0.9 |
| very rare | 0.5 | 0.6 | 0.2 | 0.3 |

So for 3- and 7-day storms (the gauges have no 5-day) a word comes round about as often in both tables: the middle resort reaches the six marks 0.79 to 0.92 times as often as its gauge, inside the 2/3 to 3/2 set beforehand.
"Rare" is no once-a-decade word: a rare 3-day storm comes once or twice a winter, a rare 7-day stretch about once. Limits:
- Both tables cut at the top 25, 10 and 3% of their own list, so this mostly says the two lists hold about as many storms a winter. The three words agreeing is one result, not three.
- Single resorts run from 0.34 to 1.21 times, 6 of 60 under 2/3; one (Copper, 3-day notable) is beyond chance (5%). Very rare rests on one to three storms a resort, too few to show a difference.
- Without the allowance for gaps the six run 0.61 to 0.80, and 7-day very rare falls outside the range.
- It doesn't say one storm gets the same word from both, so the split below (how rare from the resort, what kind from the gauges) stays.

**What kind of rare, and sites not in that table:** from `latest/climo.md`.
- Put the forecast in the same units (Alta: light snow, i.e. snow at ≤10% density, over 3 or 7 days; other targets: cold new snow, i.e. settled-depth gain at the SNOTEL on days averaging ≤28 °F, roughly half the forecast upper-mountain inches in a cold storm). Tier both the ski measure and water, and give one two-part label, how rare and what kind of rare: "rare ski storm", "notable ski storm (water rare)", "very rare wet storm (ski quality common)".
- Never call a big wet storm common: it's rare, just the wrong kind. Forecast wind (P6) can knock the ski side down a tier. Don't estimate the chance it's the season's best.
- At a resort in the resort-window table, its tier is the "how rare" and the climo tiers say only what kind (ski quality vs water, cold vs wet), e.g. "rare at Alta by resort snow; a cold, light-snow storm (water notable)". Resort snow stays the size reference. When the marks differ, name the measure and window separately (Alta-Collins light snow at Alta, SNOTEL cold new snow elsewhere, or water as applicable).
