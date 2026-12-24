# Flat light in the storm maps. Fixed Dec 24 2026 before any area's tree reading or any pick was looked at. Only the old area averages of tree cover had been seen.
Why trees. In flat light the sun's beam is gone and light comes from the whole sky, so bumps and dips cast no shadow. Trees and other dark things beside the run give the eye something to judge by
(Steenburgh, Mar 30 2025, "What causes flat light"; Mammoth and Backcountry advice pages say the same). Groomed snow alone does not help: in shade or under cloud its lines are predicted to be close to
invisible (Harrison 2019, i-Perception 10(2), "The (In)visibility of Groomed Ski Runs"). No source found says one side of a mountain is easier to see than another, and light from the whole sky gives no reason for it.
So we go by trees, not by which way a slope faces, and the page says so.
- When (forecast days only): the app's own rule (pipeline/app_light.py) on the file's sun, the direct beam at 9 am to 3 pm: an hour under 120 W/m2 is flat. Four or more flat = flat; else 9, 10 and 11 all flat =
  flat until about noon; else three or more of noon to 3 flat = flat after about noon. Any of the seven missing = no reading. A flat day is never "mostly sunny" on this page, so the two tabs agree.
- Tree reading, per run: points every 20 m along the run; at each, the highest tree cover (USFS, 30 m) within 25 to 60 m on each side; a side counts as trees at 25%+. A point counts if either side does.
  A run mapped as an area (bowls, glades) uses a 20 m grid inside it, and the highest cover within 60 m of each point.
  A run's reading is the share of its points that count; an area's is the average over its runs by length. "Trees alongside" 60%+, "some" 30 to 60%, "open" under 30%.
- Flat all or most of the day, new snow or a cloudy dry day: the list sorts by what you can see. 1 = trees alongside and not thinned by the wind (score over -0.15); 2 = some trees, or trees alongside but likely thinner;
  3 = open slopes. Inside a group: open areas first, then the better wind score. The sentence starts with the best of group 1. If an open-slope area has a better wind score by 0.15+ and is at +0.15 or more, it is named as
  the place to look if the light improves. So wind picks between places you can see, and never sends anyone to an open bowl in flat light. On a dry day the wind score is not used, and lower areas come first inside a group.
- Flat only until noon or only after noon: the day's groups stay as they are; one sentence says which part of the day is flat and the best trees-alongside area for it.
- Strong wind (25 mph+): the trees also cut the wind, so nothing changes but the reason.
- Nothing is trees alongside: say that the mountain has little to help in flat light, name the best "some" area, and say to stay on open, marked runs.
- By hand (no forecast): a snowing day keeps its "if you can't see" sentence, now picked by the tree reading instead of the area average.
- Safety: whenever trees are advised and 6"+ falls, or by hand on a snowing day, add: ski the run beside the trees, not under them; loose snow around a trunk can trap you.
- Words: "likely"; the reading comes from tree cover maps, not from anyone skiing it in flat light. The app found an hour called flat was flat 5 times in 6, and an hour given sun was still flat 1 time in 3.
Details settled while building, still before any pick was read:
- Snow with light wind: no wind score, so the order inside a group is the tree reading. When ratings are picked, an area's reading is remade from the picked runs, weighted by their size.
- In a storm with strong wind but usable light, sorting by tree cover for shelter stays as it was.
- The best trees-alongside area for a half-flat day comes from the open areas not thinned by wind, no harder than the day's first pick where there is one: best wind score first, or best tree reading when wind is not in play.
Changed after reading the first made-up day (flat, 5", west wind) at nine mountains, because sentences were untrue, not to change what is favored:
- Alta had areas with trees that were all likely thinner, and the page said few areas had trees. When no trees-alongside area escapes the wind but one is open, the sentence now says so and starts there: seeing comes first. Extreme terrain is never that pick.
- With only "some" trees, the page names the easiest such area, not the one with the best wind score, since nothing there helps much in flat light.
- Half-flat days read badly ("start at Mineral Basin's Hidden Peak side", which has no trees, in the flat hours). So on a new-snow day that is flat until noon, the sentence starts at the trees and moves to the day's own first pick once it clears. Flat after noon: finish at the trees.
- The first pick on a flat day is no harder than black when such an area is in the first group.
- On a sunny powder day that is flat until noon, clouds hide the morning sun, so slopes with mostly afternoon sun come first once it clears and morning-sun slopes after them (the usual order turned around).
- On a half-flat day the trees pick may be an area the wind likely thinned, if no other has trees alongside.
Tree reading, second look, Dec 24, after the review found lined.py used tree cover averaged over 100 m, not the 30 m cells this rule names (written before the comparison was run):
- Judge: the aerial photos at 2.5 m, sorted into tree and not tree by color and brightness, taught on sure places (average cover 45%+, and average cover under 1%, or under 6% at Highlands, which has nowhere under 1%). A point has trees beside it if trees fill 25%+ of
  a 15 m circle somewhere 25 to 60 m to either side. I look at the photo result by eye at a few areas before using it.
- Between the 30 m cells and the 100 m average, the one with the smaller average miss from the photo reading over all areas is used. If both miss by more than 0.15 on average and the photo result looks right by eye, the
  photo reading itself is used. The 60% and 30% lines stay.
What the second look found (judge.py, phototrees.py): the 30 m cells missed the photo reading by 0.11 on average, the 100 m average by 0.30, so by the line above the 30 m cells would win. They are NOT used. By eye the photo
reading is right in forest but takes green brush (the Hobacks), rock (North Pole at A-Basin, 0.74 with no trees) and shadow edges for trees, so it can't judge the places that matter most. The 30 m cells put trees beside
Ballroom (0.62), Devil's Castle (0.71), Sugarloaf front (0.77), Snowbird's Cirque (0.80) and Parsenn Bowl (0.61), all known as open terrain. Sending someone to an open bowl in flat light is the harmful mistake; missing
some trees is the mild one. The 100 m average keeps every such bowl under 60% and misses a few tree-lined places (Long Haul, the easier Winter Park runs, Snowmass Village side). This is a choice made after seeing
the numbers, resting on what those bowls are known to be; so the last group is worded "few trees", not "open", and the page says a thin strip of trees can be missed. A person's notes from a flat day would settle it.
- Days that go flat after noon (from the review): a second or midday stop is named only if trees are alongside it.
- Spring thaw with clouds until noon: slopes that soften in the late morning may not, so the first stop is the midday group, after lunch.
