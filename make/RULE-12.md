# Measured trees in the Sun view and the flat-light advice (written Dec 24 2026, before any tree-shaded sun or any laser tree reading was computed)
Question: the maps now draw single trees from laser scans, but the Sun view ignores them and the flat-light advice reads a 30 m Forest Service map averaged over 100 m. Can the measured trees replace both?
Already seen: at Copper, trees take 17 to 25% of direct sun on open runs on Dec 24. So sun totals will fall. Nothing by area has been seen.
Trees: `<map>-can.npy`, tallest return above ground per meter, lift lines, roads and roofs removed (make/look/). A "tree" is 3 m (10 ft) or taller.

## Sun
- As sun.py, same dates, 20-minute steps, 10 m cells, 3.2 km ridges, clear sky. Only new step: the direct beam on a cell is multiplied by 1 - 0.8 x (share of the cell's open 2 m squares whose line to the sun meets a tree). Open = no tree on it; a cell with none open keeps the old value and stays uncolored where it was.
- 0.8, not 1: some light passes through crowns. It is a guess. The plans are also made with 0.6 and 1.0; if a day's first pick changes between them, say so.
- Steamboat's and the Aspen mountains' aspens are bare in winter, but the scans may show them in leaf, so shade is likely too strong there. Not corrected; stated.
- First check: with the tree step left out, the new code must give each area's saved totals within 0.3 kWh and its sun class (least, some, most) for at least 95% of area-months. If not, stop and find out why.
- The class lines (CUT) stay where they are. If trees push more than a third of areas on a mountain into "least sun" in any month, the lines no longer tell places apart there; then report it and don't change the lines without a new rule.

## Flat light
- RULE-8's reading, unchanged: points every 20 m, the ground 25 to 60 m to each side, a side counts at 25%+ trees, 60%+ of points is "trees alongside", 30 to 60% "some". Cover at a spot is now the share of a 15 m circle under trees by laser (RULE-8's own definition for its photo judge).
- It is used only if all of these known open places read under 60%: Ballroom, Devil's Castle, Sugarloaf front, Snowbird's Cirque, Parsenn Bowl, North Pole at A-Basin; and at least four of these known wooded places read 60% or more: Long Haul, the easier Winter Park runs, Snowmass Village side blues, Eagle Wind trees, Shadows/Closets trees, Lenawee glades.
  One open place over the line = the old reading stays everywhere, because sending someone to an open bowl in flat light is the harmful mistake.
- Shelter from strong wind (`c`, average tree cover) is not touched.

## Reading the result
- Compare old and new plans on Dec 24 and Dec 25 2026 (real saved forecasts) at all nine mountains, then on made-up days. List every first pick that changes, and look at each on the photo.
- Nobody has skied any of this to check it. Agreement with known places is all the evidence there is.

## What the gates said, and an addendum (Dec 24 2026, ~7 pm ET; area totals and counts seen, no plan or pick seen)
- First check passed: without trees, all 480 area-months keep their class, largest miss 0.1 kWh.
- **Flat light: failed, the old reading stays.** Parsenn Bowl reads 63%, over the 60% line. The other five open places pass (North Pole 0, Cirque 49, Sugarloaf front 50, Devil's Castle 53, Ballroom 54%), and all six wooded places read 81 to 100%, where the old map gave Long Haul and the easier Winter Park runs 25% and Village side 36%. So the laser reading is better in the woods and too generous in thinly treed bowls. Jackson moves most (Casper Bowl 0 to 85%). Moving the line now to let Parsenn through would be fitting the test. A new try needs places judged by someone who has skied them.
- **Sun: the class lines stop working.** With trees, over a third of the areas are "least sun" in some month at seven of eight mountains (Winter Park 0 to 8 of 14 on Feb 1). The rule asks for a new line rule before any plan uses this.
- New line rule: for each month, both lines move so that, over all areas of all mountains pooled, the same number of areas falls in each class as today. Which areas are sunniest can change; how many are called sunny can't. The lines are remade the same way for 0.6 and 1.0. The sentences then mean "less sun than most places on these maps", which is how they were already used.
- This goes to Aybars only if the first pick on Dec 24 and Dec 25 is the same for 0.6, 0.8 and 1.0 at eight or more of the nine map keys, both days. Otherwise only the Sun picture is offered, with the plans left alone.
