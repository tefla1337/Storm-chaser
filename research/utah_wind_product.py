"""Does the University of Utah's Little Cottonwood wind forecast beat ours on top of Alta? (Aybars, Dec 23 2026: "I wonder if Jim steenurbgh (sp) has anything on the Utah wind component")

His group corrects HRRR by machine learning at Mt Baldy (AMB) and posts it as text, kept back at least to November: home.chpc.utah.edu/~steenburgh/ml/hrrrlccforecast_YYYYMMDDHH.txt.
RULE, written and pushed before any of it is set beside a reading. Same runs, leads (12 to 33), December test hours and readings as research/summit_test.py. His mph is used as posted: it is already
corrected, so no November factor. Compared at AMB on hours all three have: HRRR times its November factor; the mean of HRRR and NBM, each times its own; his.
  Passes if his average miss is at least 10% under both, and it is lower than each in at least 90% of 1,000 redraws of whole days.
  Printed, deciding nothing: hours of 25+ mph called 25+ and the average lean in them, false calls of 25+, direction within 45 degrees at 10 mph or more, and the same table for November.
One station, one half-December; a pass says use it at Alta and test it further, not that it holds at Snowbird, where he posts no forecast.
Run: python3 research/utah_wind_product.py <summit-wind checkout> <cache folder of summit_test.py>
"""
