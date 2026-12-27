# Hour-by-hour wind in the storm view. Fixed Dec 23 2026 before any plan made with it was read. Replaces the "Wind" line of RULE-6.md.
- Each hour with 0.02"+ of snow counts by its share of the storm's snow. An hour at 12+ mph adds that share times each slope's score for that hour's own direction (straight line between the
  two nearest of the eight). A lighter hour adds nothing. So a front that swings the wind blends both sides, and wind from everywhere cancels out.
- Strength word: snow-weighted mean speed, 12 and 25 mph as before; "windy" at least if half the snow or more falls at 12+ mph.
- Words: "turns from A to B" if the wind of the first and second half of the snow differ by 60 degrees or more (first set at 90; a made-up front turning 85 degrees then read "mostly from the west", where no hour's wind came from); "keeps changing direction" if not but the hours cancel by 40% or more; else "mostly from A".
- The map's whole-day colors are the same blend, from the drawn classes (nothing, a bit, a lot = 0, 0.32, 0.75), cut at 0.15 and 0.4 like the list.
- Trust: `side` and `speed` ("good", "fair", "rough") from the file. Without them: side rough at Highlands, fair at Steamboat and A-Basin; speed rough at Alta/Snowbird, A-Basin, Highlands and Jackson.
This is a reasoned change. No reading of snow on the slopes has tested it.
After the second-model review, Dec 23:
- The direction words use only the hours at 12+ mph (all hours if there are none), and "turns" needs each half to point one way (hours cancel by less than 25%).
- The slide warning adds up, for each steep area, the snow that falls with any wind that loads it, and speaks at 0.3"+, also on days with under 1" in all. A blend can cancel; a loaded slope does not.
- An unknown trust word counts as missing. A mountain's own wind entry that gives no day falls back to the shared one.
- The University of Utah's Alta wind is credited in the forecast box with a link; it gives the strength, HRRR the direction.
Steamboat, Dec 23, from the summit wind thread's comparison (a description, unreviewed; set before any plan with it was read):
- Of the snow that falls at 12+ mph (or, with no such storm, the wind while lifts run), if 30% or more comes with HRRR from 203 to 248 degrees, the note says the station on top often has the wind more from the south: HRRR's side was right in 11 of 44 such hours. Else if half or more comes from 248 to 293, no direction note: right in 148 of 168. Else the general "fair" note. A side the file calls rough keeps the rough note. The arrow and scores are not turned.
- The trust section says a change of wind can come about three hours earlier or later than shown: 12 of the 13 turns HRRR had were within 3 hours (project file summit-wind/turn-timing.py; 20 turns, unreviewed).
Highlands, Dec 23: a rough side there reads "hasn't been tested enough here yet", since HRRR's side at its forecast point was right in 48 of 62 hours but no new days have confirmed it (app thread). Elsewhere rough still reads "often wrong".
Deep cold, Dec 23, written after the first real file read badly ("once the sun has loosened it" with a high of 5) and before any plan with it was read:
- With a forecast high on top under 20°F the page never says the sun will soften or loosen snow, or turn powder heavy. Dry day: shade is still softest; the sunny side is the place to warm up, unless the wind is strong (25 mph+) or the chill is at the frostbite line. The 20 is a judgement, not tested.
- When the National Weather Service wind chill formula, on the mean temperature and wind of the lift hours, gives -19°F or colder, the forecast box says bare skin can get frostbite in 30 minutes or less (its chart's 30-minute line). Our wind is 80 m up, stronger than at face height, so this leans careful.

## Moving between hours on the map (Dec 23 2026, Aybars asked for smoother transitions)
- The map at one hour now shows that hour's wind at its real angle, a straight-line mix of the two nearest of the eight simulated winds, as the scores above do. Before, it showed the nearest of the eight.
- Between two windy hours the wind turns the shorter way round, at an even pace, and the colors follow. Between anything else (wind to sun, light wind to wind) one picture fades into the other. In-between moments are drawing only: no score, plan or sentence uses them.
- A slope that goes from deeper to thinner passes through no color.
Six winters of storms, Dec 26 2026 (repo main, `research/PLAN.md` section 53, `research/backtest.md`): the file's speeds are lower at A-Basin and Highlands, and at Copper and Steamboat it turns HRRR's southwest wind
(203 to 247 degrees) 45 degrees toward south in hours with snow. So at Steamboat the southwest note above now speaks only for dry days, whose wind is not turned. Highlands' side stays rough because the station's
vane was off for months. The page's words follow (trust section and the Highlands note).
The same at Alta, Snowbird and Jackson, Dec 26 2026 (`research/PLAN.md` section 55): nothing about the wind moved; the file now calls the strength "good" at Alta and Jackson, so Jackson's plans give mph and the rough-guess note goes. Instead, when a day's lift hours average 25 mph or more
there, the note says the tram's station usually has about a fifth less: on 103 such storm days in six winters it said 31 and the station had 25, less in every winter (0.73 to 0.84). It shows on dry windy days too, which were not read.
Turns of the wind, six winters in Colorado, Dec 26 2026 (repo main, `research/PLAN.md` section 57): the three hours above hold (86% of the turns HRRR had), with no lean early or late, but it had only 41% of the 60-degree turns a station on top measured, so the trust section says a change of wind can be missing (Aybars's yes, Dec 26).
