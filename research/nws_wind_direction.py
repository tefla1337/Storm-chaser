"""Does the National Weather Service's own forecast help with which way the wind blows on top? (Aybars, Dec 23 2026: "NWS forecast discussions could also yield some directional help")

The discussions, read first: 2,511 saved since Oct 1 (`experts` branch) seldom name a mountain wind's direction (by a word search, 16 of Salt Lake's 431, 8 of Riverton's 620, 36 of Boulder's 481, and many
of those are about something else), so there is too little to test. What the forecasters draw on their maps is kept hour by hour in NOAA's public archive (NDFD, 2.5 km, 10 m wind), and that is tested here.

RULE, written and pushed before any of it is set beside a reading or HRRR. Stations, readings and December test hours of test 1 in research/summit_test.py; HRRR's 00z run at the station's own cell against the
last NDFD issue before 01z the same evening, same hours, the 2.5 km cell nearest the station. Hours measured at 10 mph or more; right means within 45 degrees.
  A. The Weather Service's direction replaces HRRR's if it is right in at least as many of the hours in total, and at no station in over 5 points fewer.
  B. It serves as a warning if HRRR is right in at least 85% of the hours where the two agree within 45 degrees and in at most 60% where they do not, with at least 40 hours apart.
December only: no factor is learned, so November is not needed (about 0.5 GB read, not kept).
Run: python3 research/nws_wind_direction.py <summit-wind checkout> <cache folder of summit_test.py>
"""
