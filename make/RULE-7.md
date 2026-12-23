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
