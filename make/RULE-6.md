# Storm view: how forecast hours become a kind of day. Fixed Dec 23 2026 before any real file was read.
Input: storm.json (hours: t = end of hour UTC, dir from, mph, snow in, sun W/m2 direct, temp F at the summit). All times Mountain. An hour belongs to the hour it starts in.
- Ski day D runs 9 am to 4 pm. Its snow counts from 4 pm the day before (lifts closed) to 4 pm on D.
- D is offered if it is today or later, today only before 3 pm, all of 9, 10 and 11 am are in the file, and at most 8 of the 17 hours before 9 am are missing. Missing hours are said ("counts snow only from 11 pm").
- Wind: hours weighted by snow x mph (hours with 0.02" or more). Direction = the weighted average, to the nearest of 8. Steadiness = length of the average over the sum of lengths; under 0.6 no side is favored and the page says the wind turned. Speed = snow-weighted mean.
  Under 12 mph light, 12 to 25 windy, 25 or more strong. Untested mountains: speed x 0.87 first (mean of the Copper and Winter Park factors) and never shown as a number.
- Sunny = direct beam 400 or more in at least half of the hours 9 am to 3 pm.
- Kind of day: total snow 1"+ and (1"+ falls 9 to 4, or not sunny) -> Snowing (worded "cloudy powder day" if under 1" falls 9 to 4). 1"+ and sunny -> Sunny after snow. Under 1": March or April, sunny and summit high 34F+ -> Spring thaw; else Dry and cold.
- Sun date: nearest of Dec 21, Feb 1, Mar 15, Apr 15.
- Default day: the first offered day with 1"+, else the first offered.
- Stepping by hour: hours starting 8 am to 3 pm with 250+ sun show that hour's sun; others show that hour's wind if 12+ mph; else no color.

Changed after the second-model review, Dec 23 (before going live):
- A day also needs its 3 pm hour and at most 2 missing hours from 9 am on. A missing hour is always said. The hour skipped or repeated by daylight saving is not a missing one.
- The wind while the lifts run is said when it averages 25+ mph, or 12+ and a quarter turn or more from the wind that came with the snow. It does not change the plan.
- Summit 36F+ in any hour with snow, or a cloudy day with a high of 36F+: "may be warm enough for rain or wet snow". The file does not carry rain.
- 1"+ of snow and 25+ mph while the lifts run brings the slide warning even if the storm's own wind was light.

Changed after the summit wind test, Dec 23 (research/summit_test.py):
- While the file lacks "side" or "dirTested" (with either, the file's speeds are already corrected), untested speeds get a factor by mountain instead of 0.87: Jackson 0.91 and Snowmass 0.63
  from their stations; Alta/Snowbird, Steamboat and Highlands none, since theirs didn't help; A-Basin 0.87, between Loveland Pass (0.63) and its own summit station (1.16).
  Picked after seeing December, so a judgment.
- The page says where the test found the model weak: direction at Highlands (rough guess, said in the opening sentence) and Steamboat, strength at Alta/Snowbird (off either way). On a day with little new snow the note shows only with 25+ mph. Light stays under 12 mph.
