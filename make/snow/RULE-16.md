# RULE-16: the Forecast snow view (snow bands), updating with each run
Asked by Aybars, Dec 24 2026: "colored band overlays ... reasonable approximations based on the points augmented with some heuristic suggestions of snow distribution on a broad scale". A picture of a forecast: nothing here is scored, and it moves no call.
RULE-15.md holds the formula and its reasons (inches = r x height x wind, step and colors, checks). This file lists only what changed to run it live. Written before the live version was compared with RULE-15's numbers.
- Numbers: `../data/bands.json`, made with every app build by `pipeline/app_bands.py` on main (which run is used for which morning, the wind, the fixed points: its header). The page does the rest.
- At the stake each model is held to the value at the cell the app and the scorer read (app_bands.json "cell"), not to the nearest point. The two differ only for NBM at Jackson, where the nearest cell ran 12% low (app_wind.py, NBM_CELL).
- The wind's lean is half of RULE-15's: W = 1 + (A x w) / 2, kept between 0.85 and 1.15. Changed Dec 24, 11:10 pm MT, after the loop on measured storm snow (wind-loading/loop/RULE-16.md in the project files, a different rule with the same number) found the live wind score at 0.42 at Izas, Spain, but 0.07 at Davos, Switzerland, rank correlation after height. A pattern that weak should move the numbers less; half is a judgment, not a fit. Same night, new ground: 0.39 at Mores Creek, Idaho, though the wind side again missed its bar (true wind beat 5 of 7 turned winds, 6 needed; loop/RULE-17.md). Left at half: raising it back is for Aybars, or for a test on scans about a week apart.
- Our average uses one run that NBM, HRRR and RRFS all have, a third each.
- r is worked out every 200 m and read between; the picture is 5 m a dot, 10 m on a phone.
- An area's number is the mean over its runs by length (RULE-15's page averaged over the points a run is drawn with; the two differ by at most 0.52 inch).
- When HRRR's summit hours have no snow, ECMWF's wind and snow time the lean instead.
- Mornings already past are not offered. No file, or none ahead: the view says so and shows nothing. Older than 12 h: it says how old.
- Until a morning is picked: the first with an inch or more somewhere on the map.
Compared with RULE-15's page on the same runs (00z 12/25, 2,040 area values), before the change to length: the same within 0.001 inch, except Jackson's NBM (the cell above, up to 1.0 inch higher) and ECMWF at Highlands (read from the total map, 0.05).
Never compared with measured snow. A sharper wind pattern failed its one check (RULE-14).
Checked: a second model (Sonnet 5.6) redid 1,408 area values on five mountains from the rule, all within 0.001 inch; after the change to length and before the halved wind, 836 values at Jackson, Highlands and Copper redone with separate code, within 0.002 inch.
Files: snow.js (the view), patchsnow.py (puts it into the page), shot.js, use.js and dump.js (checks), `maps/<map>-soft.png` (the wind maps' slope score blurred 200 m, eight directions stacked; made by mkbands.py, remade only if the wind pictures change).
