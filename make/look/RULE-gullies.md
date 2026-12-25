# How full are the gullies? Reading rule, written Dec 24 2026, 9:50 pm MT, before either 3 m file was opened
Seen before this: only the 50 m copies of these flights (Highland Bowl middle depth 1.85 m on 35-40 degrees).

**Question.** Our snow rule (light5b.py `snow()`) adds a = S*tanh(r/S) in a hollow, with r = how far the ground lies below its own 5 m smoothing and S = 1.3 x the snow depth. Does measured snow do that?

**Data.** NASA ASO 3 m depth: Highland Bowl side Apr 7 2019 (USCOCM), Copper and A-Basin Apr 19 2019 (USCOBR). Bare ground 0.5 m from bare-ground/. Bring our rule to the 3 m grid by averaging, never the snow to a finer one.

**Cells.** Open ground (no tree over 1 m within 6 m), measured depth over 0.1 m, inside the squares. Local depth D = middle of the measured depth within 45 m. MAIN SET: D 0.7 to 1.6 m (like Feb 1) AND facing northwest through north to east, so spring melt matters least. Also reported, never used to decide: all aspects; D over 1.6 m; by slope.

**Number.** Extra snow measured (depth minus D) against extra snow by our rule run with that same D, both less their own 45 m average. b = slope of a straight line through the hollows (r over 0.3 m on the 3 m grid). 90% range by drawing 200 m blocks. Position error: allow one shift of the whole file up to 3 m, picked on the fitting mountains, same shift for a file.

**Fit and check.** Fit on Highlands and Copper. A-Basin is kept aside and read once.
- b between 0.75 and 1.25 with the range inside 0.6 to 1.5: keep the rule.
- Otherwise fit two things only: the limit (S = c x D, c from 0.2 to 2) and the smoothing width (2, 3, 5, 8 m). Use the fit only if, at A-Basin, it lowers the middle size of the miss in hollows by at least 5% against today's rule AND does not make humps worse by more than 5%.
- If the fit fails at A-Basin: keep today's rule and say it is not backed by the measurements.
- Fewer than 1,500 hollow cells in the main set at a mountain: say it can't answer there.

**Bare rock** (second question, same discipline): share of cells with depth under 0.3 m by bare slope (35-41, 41-47, 47-55, over 55) against the share our rule draws under 0.3 m. Change the steepness limits only if both fitting mountains miss by over 15 points the same way, and A-Basin agrees.

**Known limits.** April, not February: snow has settled, slid and been skied. 3 m cells can't show a gully narrower than about 6 m, so nothing here speaks for those. One winter, a big one.

---
# Change 1, written Dec 24 2026, 10:25 pm MT, after the two fitting mountains and BEFORE any A-Basin comparison
**What the fitting mountains showed.** b = 0.44 (0.34 to 0.58): outside the range, so today's rule fills too much. The two-number fit went to the corner of its grid (2 m, 0.2), which is almost no filling, and follows the measured snow worse (correlation 0.09 and 0.06, against 0.16 and 0.13). The score I had set, the middle miss, rewards doing nothing when cells are noisy. So the fit as planned is a poor rule even if it "passes". I still read it at A-Basin as written, but won't use it on that score alone.
**What replaces it.** Split in two, thinning on steep ground (T) and evening out (A), the filling factor under 41 degrees is 0.58 at Highlands and 0.53 at Copper, and it grows with depth at both: 0.34 at 0.6 m, 0.51 at 1.0, 0.66 at 1.4, 0.98 at 1.9, 1.2 at 2.6. Humps: 0.07, 0.28, 0.26, 0.72, 0.97.
**Candidate.** Today's rule with the evening-out multiplied, D in meters: hollows by 0.5 x D (never under 0.2 or over 1.2), humps by 0.5 x (D - 0.55) (never under 0 or over 1). Thinning, widths and limit unchanged.
**A-Basin, read once, position shift from Copper (same file). Use the candidate only if all hold, main set:**
1. squared miss in hollows at least 5% under today's rule, and under "no evening out" too;
2. squared miss on humps not above today's;
3. the filling factor left over (measured against the candidate, hollows under 41 degrees) between 0.75 and 1.25;
4. all depths, north to east: the factor against today's rule is larger where D is over 1.6 m than where it is under 1.2 m.
If any fails, today's rule stays and I say so.
**Bare rock.** Both fitting mountains show almost no cells under 0.3 m even over 55 degrees, where winter photos of the same cliffs show bare rock. On such slopes 1 m of position error is over 1.4 m of depth and a 3 m cell mixes ledges and faces, so this file can't judge cliffs. The steepness limits stay as they are, whatever A-Basin says. This departs from the plan above.

# A-Basin, read once
All four hold: hollows 0.923 against 1.153 today (20% less) and 0.974 with no evening out; humps 0.735 against 1.098; factor left 0.94 (0.70 to 1.23); factor 0.45 under 1.2 m, 0.93 over 1.6 m. The first plan's fit (2 m, 0.2) also "passes" on the middle miss (0.558 against 0.718) but follows the snow worse (correlation 0.22 against 0.29), so it isn't used, as said in Change 1.

# Change 2, written after A-Basin, before drawing
The file can't see gullies under about 6 m wide, and the East Wall photo shows the small ones smooth. So the factor goes only on shapes wider than that (5 m smoothing less 2 m smoothing); narrower ones stay filled as now. Accept only if the squared miss, hollows and humps, is within 3% of the candidate's or better at all three mountains; otherwise the plain candidate is used.
Result: 4 to 9% worse, so not used.

# Fault found while testing the drawn version
The candidate was tested with one factor per 3 m cell. Drawn with the factor switching at every half meter it scores 0.993 in A-Basin's hollows, which fails check 1 (no evening out: 0.974). So the factor must go by the hollow's 3 m average, as tested. The drawn version has to pass check 1 and 2 again at A-Basin, whole, or today's rule stays.
Cause: not the switching (0.993 again with a 3 m factor) but the corner rounding, which smoothed the bare ground at full strength. With the factor on evening out AND rounding together, as tested, the drawn rule scores, against today's: hollows 0.69 Highlands, 0.80 Copper, 0.78 A-Basin (0.898, under 0.974 for no evening out); humps 0.54, 0.65, 0.71. Checks 1 and 2 pass. This is the version to draw.

# Change 3, small bumps
Looking at the East Wall slope (picture eastwall.png: measured surface beside both rules), the measured snow keeps much more gully than today's rule, but the candidate also lets boulders and bumps a meter or two across show at full size, which 1.1 m of snow would bury and the file can't see. So: shapes narrower than a smoothing of s are evened out fully (up to the same limits), the factor goes on the rest. s = the widest of 0.75, 1 and 1.5 m that costs under 3% against the tested version in hollows and on humps at both FITTING mountains; then it must cost under 3% and still pass checks 1 and 2 at A-Basin.
Result: s = 1 m (1.5 m costs 3.9 and 4.3% on humps). At A-Basin it costs 1.7% in hollows and 2.9% on humps; hollows 0.913 against 1.153 today and 0.974 for none, humps 0.801 against 1.098. Passes. Final rule: `snow()` in scripts/light7.py. A-Basin has now been read several times, so a new idea needs a new place to be checked.

# Change 4, low bumps 1 to 4 m wide (found by the Copper and Winter Park thread on Winter Park 2,6)
With s = 1 m those bumps keep twice today's relief (3.1 against 1.4 cm). So also even out fully what lies between smoothings of 1 and 2 m, up to a height of L x D (easing toward it), so low bumps are buried and tall ones follow the measured factor. L = the largest of 0.1, 0.15, 0.25 that costs under 3% against the tested version, hollows and humps, at both FITTING mountains; then under 4% at A-Basin with checks 1 and 2 still passing, or it isn't used.
Result: not used. The smallest L costs 3.5 and 4.9% on humps at the fitting mountains, and only takes the bumps from 3.1 to 2.5 cm. The rule stays as in Change 3; low bumps about 3 m wide and up do show faintly.
Pictures: eastwall.png, highland-bowl.png (bare, live, new, measured), highlands-in-the-map.jpg.

# The version to draw: s = 2 m, a choice by eye
Aybars (Dec 24, 10:25 pm MT) likes the new rule more, but sees NASA's as "a haaaaair softer in some areas". Both other threads saw bumps a few meters wide on slopes that a winter photo shows smooth. The file can't judge shapes that small, so s goes from 1 to 2 m BY EYE, past the 3% limit set above: it costs 6 to 8% on humps at the fitting mountains, 9% at A-Basin. Still better than the old rule everywhere: A-Basin hollows 0.949 against 1.153 (18% less; no evening out 0.974), humps 0.845 against 1.098 (23% less). 2.5 m would lose the gain over no evening out (0.969).

# DECIDED (Aybars, Dec 24, 10:31 pm MT)
After seeing the softer one: "Let's go back to the new rule original version before my suggested edit and roll with that." So the rule drawn is Change 3, s = 1 m, in scripts/light7.py.
