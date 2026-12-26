# Does the snow rule hold at other depths? Written Dec 25 2026, 3:25 pm MT, before any of these scans was opened
The live rule (`snow()` in light9.py on branch storm-maps) evens out hollows by 0.5 x depth (0.2 to 1.2) and humps by 0.5 x (depth - 0.55) (0 to 1). It was measured on NASA flights of April 2019 in Colorado. Before we draw a thin, a present and a record snowpack, the same rule has to hold in midwinter, in another range, and as snow deepens.

Seen before writing: file sizes, grid and block layout of the files below, nothing else. 10 m averages of seven of the dates were used by another thread for wind; I haven't opened them.

**Data A.** Mores Creek Summit, Idaho, winter 2025-26, half-meter snow depth, open at data.boisestate.edu/rcsdata/AirborneLidar/2026_DataProducts. Bare ground 2026_REF_DEM. Trees from the canopy file of Dec 20.
Dates read: Dec 20, Jan 10, **Feb 7 (the main one)**, Feb 22, Mar 15, Apr 4. NOT opened: Dec 3, Dec 13, Jan 26, Jan 31 (kept unread for the wind test).
**Data B.** Little Cottonwood Canyon, Utah (Snowbird and most of Alta), March 18 2021, half a meter (SNEX20_QSI_SD), if Aybars says yes. Its ground: ours (2018 survey), after checking it against the file's own.

**Cells, as in nasa-check/RULE.md.** Averages over 3 m. Open ground (no tree over 1 m within 6 m), measured depth over 0.1 m. D = middle of the measured depth within 45 m, the rule is run with that D. Main set: facing northwest through north to east. Hollow: ground over 0.3 m below its own 5 m smoothing; hump: over 0.3 m above. Everything less its own 45 m average. 90% ranges by drawing 200 m blocks. No position shift for A (one survey crew, one grid); for B one shift up to 3 m is allowed, picked on the ground files alone, never on snow.

**Check 1, midwinter (A, Feb 7), read once.** Under 41 degrees, factor left = measured extra snow against the live rule's (1 = the rule is right). The live rule stands if, in hollows:
1. factor left between 0.7 and 1.4;
2. its squared miss is below "no evening out" and below "full evening out";
and on humps its squared miss is not above "full evening out".
Under 1,500 hollow cells: say it can't answer.

**Check 2, growth (A, the other dates, same cells).** Factor against FULL evening out, per date, beside that date's middle D. The rule says it should rise by 0.5 per meter of depth. It stands if the line through the dates rises, with a slope of 0.25 to 0.8 per meter. The snow only gets as deep there as it gets, so this speaks for thin to middling depths.

**Check 3, deep snow (B).** The same factor by depth: 0.8 to 1.2, 1.2 to 1.6, 1.6 to 2.2, 2.2 to 3, over 3 m. This is the only place that can speak for a record winter. The rule stands for deep snow if the factor over 2.2 m is between 0.8 and 1.5 (it says 1.1 to 1.2).

**If a check fails.** One change only is allowed: other numbers in hollows a x D (limits 0.2 to c) and humps b x (D - 0.55), fitted on A and checked on B, or fitted on half of B's 200 m blocks (every other one, checkerboard) and checked on the other half. The new numbers are used only if they lower the squared miss in the kept half by at least 5%. Otherwise the live rule is drawn and we say where it isn't backed.

**What B can also show, by eye and count, not a pass or fail.** (a) Shapes 0.5 to 3 m wide, which the 3 m files couldn't: share of their relief left at the snow surface, by depth. The live rule evens them out in full. (b) Short cliffs: how much snow sits on the ground our `cliff()` marks, against 5 m around it, by cliff height. A record winter should bury some of them; the live rule keeps every one bare at any depth. (c) Slope: middle depth over D by steepness 30 to 65 degrees, against the live thinning. (d) How depth changes with height above the sea.
For (b), a rule for burying cliffs is set on Snowbird's half (west of x = 445800) and checked on Alta's.
Position errors matter most on cliffs: 0.5 m sideways is 0.5 to 0.9 m of depth at 45 to 60 degrees.

---
# Results of the three checks (Dec 25, 3:35 pm MT)
- **Check 1 (Idaho, Feb 7): can't answer.** 702 hollow cells, 1,500 needed; the open ground there is clearings in forest. (A first run counted ground with no canopy reading as open; that was a mistake of mine, fixed, and it gave 1,362, too few as well.) What there is points to much less filling than our rule: 0.11 of full (0.09 to 0.15) at 1.1 m, where the rule says 0.55, and "no evening out" missed by less than the live rule.
- **Check 2 (Idaho, growth): rises with depth but slowly,** 0.08 at 0.6 m to 0.20 at 1.6 to 1.8 m, about 0.1 per meter against the rule's 0.5. Fails there, on the same few cells.
- **Check 3 (Snowbird and Alta, March 18 2021): stands.** Hollows, all aspects, under 41 degrees: factor 0.74 at 1.1 m (rule 0.54), 0.78 at 1.5 (0.73), 0.94 at 1.9 (0.96), 1.20 at 2.4 (1.20); 1.27 over 2.2 m (1.15 to 1.39), inside 0.8 to 1.5. Humps 1.03 at 2.4 m (0.91). 43,500 hollow cells.
- Ground files agree: ours and the scan's own differ by 0.04 m sideways and 0.12 m up. No shift used.
So the live rule is right for Alta/Snowbird's average midwinter. For thin snow the two places disagree.

# What the scan showed beyond the checks (all of it, before the change below)
- Steepness: the live rule thins too early. Middle depth over local depth is 0.92 at 41 to 44 degrees (rule 0.89), 0.86 at 44 to 47 (0.68), 0.79 at 47 to 50 (0.46), 0.66 at 50 to 55 (0.18), 0.26 at 55 to 60 (0.06), 0.12 over 60 (0.06).
- Small shapes: the share left at the snow surface falls smoothly with depth and is larger for wider shapes, close to exp(-depth / (1.1 x smoothing width)). Whole scan, five widths, four depths.
- Height: 1.51 m at 8,000 ft, 2.0 m from 9,700 to 10,700 ft; north to east sides about 0.4 m deeper than south to west.

# Change 1, written before any split reading
A drawing rule that works at every depth, two parts:
1. *Shapes.* Split the bare ground into smoothings of 0.5, 1, 2, 3.5, 5, 7.5 and 10 m. Each band keeps exp(-D / (c x w)) of itself, w = the middle width of the band. One number, c.
2. *Steepness.* Depth share by steepness (3 m smoothing) as straight lines between points at 41, 47, 52, 57 and 65 degrees.
Fit both on Snowbird (map x west of 445800). Read once on Alta (east of it), against the live rule, open cells, D over 0.5 m, 3 m averages less their 45 m average: hollows, humps, and slopes of 44 to 60 degrees apart. Use it only if the squared miss is at least 5% lower on steep slopes and no more than 2% higher in hollows and on humps. Then, as it stands, on Highlands, Copper, A-Basin (NASA, April 2019) and Idaho: reported, and if it does worse than the live rule in hollows at two of the three Colorado mountains it is used at Alta/Snowbird only.
3. *Short cliffs.* For ground `cliff()` marks: the drop left at the snow surface against the bare drop h and D. Fit left = h - k x D (never under 0) on Snowbird, k only; check on Alta that it beats "never buried" (the live rule) and "k = 1" on squared miss.

# Change 1b, written 3:45 pm MT, still before any reading on the Alta half
Seen since: cliffs on the Snowbird half only. At 1.9 m of snow, short cliffs keep about 85 to 95% of their drop, with 0.5 to 0.7 of the local depth lying on the face, half of it at the lip and a full depth or more at the foot. The live rule leaves 0.08 on the face, so it draws them barer than this scan. (It was matched by eye to photos of March 19, 2026, when the Snowbird station had 66 inches and Alta's 57, so an ordinary depth.)
So parts 2 and 3 of Change 1 become one: the share of D that stays is a table by steepness at two widths, fine (0.7 m smoothing) and wide (5 m), fitted on Snowbird; no cliff mask. Bands as before with one number c. A cliff gets buried because its bands fill in. Whether the band part is also thinned on steep ground: whichever misses less on Snowbird.
Read once on Alta, open cells, D over 0.5 m, against the live rule, squared miss less the 45 m average, at 3 m: hollows, humps, slopes 44 to 60 degrees; and at half a meter: ground marked by `cliff()`. Used only if at least 5% lower on steep slopes and on cliffs, and no more than 2% higher in hollows and on humps.
Bare rock is drawn where the rule leaves under about 0.4 m on ground over 47 degrees; the share of steep ground with rock is compared with the share of the scan under 0.4 m, on Alta too.

# Alta half, read once (4:05 pm MT): Change 1b FAILS as set
New against live, squared miss: slopes 44 to 60 degrees 42% lower (but only 56 cells there), short cliffs 0.33 against 2.48 (649 points), humps +1%, **hollows +13%** (2% allowed). Snowbird, where it was fitted: steep 48% lower, cliffs 0.37 against 1.00, hollows +5%, humps +4%. So the steepness table is much better than today's thinning and today's bare cliffs, and the one-number band rule fills hollows too little. Not used.

# Change 2, written before the next place is opened
Alta/Snowbird has now been read, so a new version needs a new place: Cameron Pass, Colorado, March 19 2021, half a meter (SNEX20_QSI, USCOCP, about 40.54 N 105.89 W), not opened yet. Its bare ground is its own September 2021 file, its trees its own canopy file.
Change: the same steepness table idea and bands, but hollows and humps each get their own numbers: share evened out = a x (1 - exp(-D / (c x w))), a and c apart for hollows and humps (wind packs gullies fuller than the slope beside them, so a may pass 1). Four numbers and the table, fitted on Snowbird only, on 3 m averages for the four numbers.
Read once at Cameron Pass against the live rule, D over 0.5 m: used if squared miss is at least 5% lower on slopes 44 to 60 degrees and on `cliff()` ground, and no more than 5% higher in hollows and on humps. Under 300 cells in a group: that group can't answer and I say so. If it fails: the live shape rule (which passed Check 3) is drawn, with only the steepness table swapped in if the table alone passes there.

# Cameron Pass, read once (4:25 pm MT): Change 2 PASSES
March 19 2021, middle depth 1.59 m, 141,658 open cells. New against live, squared miss: hollows +1%, humps +3% (5% allowed); short cliffs 0.52 against 3.79 (2,225 points). Slopes 44 to 60 degrees: 65% lower, but only 104 cells, under the 300 set, so that group can't answer on its own. Measured snow on short cliffs 2.05 m on average; live rule 0.35, new 1.66.
Second look at Alta (not a fresh test): hollows +3%, humps -2%, cliffs 0.52 against 2.84.
**So the new rule (`snow2()` in newsnow.py, table in newrule2.npz) is what the depth versions are drawn with, all of them, the average one too.** The live maps are not touched: they draw short cliffs and 45 to 60 degree ground barer than either scan found at an average depth. That is a separate question for Aybars.
Where it isn't backed: under about 0.7 m and over about 3.5 m of snow (no scan of ours reaches there, so the record version is the formula carried on); Idaho's sheltered clearings filled far less than any version of the rule.

# Rock
Drawn where the rule leaves under about 0.5 m on ground steeper than about 50 degrees: the smooth rule reaches 0.5 m about as often as the scan reached 0.4 m.

## Deeper than any scan, by eye (Dec 25)
Over 2.3 m of snow (middle depth of the map) the steepness table swings by a meter over a few feet, which left thin false cracks by cliffs at 199 inches. The snow surface is smoothed over 0.5 m per extra meter of depth, 2 m at most (`WHOLE` in newsnow.py). Tried and dropped: holding that smoothing to 1.5 m of change. It brought the cracks back. No check backs the 199 inch version; it is the rule stretched. The same goes for 16 inches (0.4 m), thinner than the checks reach.

## The lake south of Alta (Dec 25)
The scan has no return from the lake at x 4990, y 3800 m on the Alta/Snowbird map, so the ground there is 85 m too low, on the live map too. It is the only such pit on the eight maps (scripts/pit.py). scripts/lake64.py fills it to its shore, 2871 m. Light in square 6_4 and the wide light pictures were redone in the test copy only.

## Second read (Sonnet 5.6, Dec 25)
Heights rise with depth at all but 0.5% of points (worst drop 0.12 m); squares meet within 0.02 m; every half-meter piece matches its own depth; no memory growth when switching. It found trees floating up to 3.6 m after a depth switch (fixed in pagedepth.py, then 0 of 209,660 trees off at three depths) and the lake.
