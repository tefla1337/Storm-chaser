#!/usr/bin/env python3
"""Can HRRR's wind be used at the mountains that had no test, and does our terrain simulation spread it across a mountain?
  python3 research/summit_test.py SUMMIT_WIND_CHECKOUT CACHE_DIR

RULES (fixed Dec 23 2026, before any forecast of these days was set beside a reading from these stations)
Seen before: a six-day look (Dec 17 to 22) at eight Jackson and Alta/Snowbird stations and at Storm Peak and Mt Baldy (research/top_wind_check.py, first test),
  and a few readings with no forecast beside them. So the days here stop before Dec 17.
Truth: branch `summit-wind`, wind/. An hour's wind is the mean of the readings within 30 minutes of it, direction weighted by speed; exact 0 is dropped (iced),
  and so is a reading whose speed NOAA failed (X). Forecast: HRRR 80 m wind at the station's nearest cell, 00z runs of Nov 1 to Dec 15 2026, hours 12 to 33 by 3.
Learn on hours before Dec 1, test on hours from Dec 1.

TEST 1, one station a mountain: Steamboat STORM, Alta AMB, Snowbird HDP, Jackson JHS, Snowmass CAALP, Highlands CAHPK, A-Basin CALVP (Loveland Pass, 3 miles
  away; its own summit station CAABT stopped about Dec 12 and is printed only).
  Needs 60 hours to learn and 60 to test, else "too few".
  Speed passes if HRRR times one factor (all measured over all forecast wind, learned in November) misses by at least 10% less than the station's own November mean.
    The pass is called thin if it falls under 10% in more than a quarter of 1,000 redraws of the test days.
  Direction passes if at least 80% of the test hours of 10 mph or more, and at least 30 such hours, are within 45 degrees.
  The two are judged apart: the maps can use a direction without a speed. A stand-in station passes only for "near the mountain".
TEST 2, spread across a mountain: hide one of JHS, JHR, JHBRG, JHTTP (Jackson) or AMB, ALT, CLN, HDP (Alta/Snowbird). From the mountain's other stations, November
  only, learn one factor k = all measured / all predicted. Two predictions for the hidden one in December: `plain` = k x HRRR at its cell; `sim` = k x HRRR x the
  WindNinja speed ratio there for HRRR's direction (research/windninja_stations.csv; between its eight directions, straight-line). For a map of now: `others` = mean of
  the other stations that hour; `live` = median of their readings each divided by its own ratio, times the hidden one's ratio.
  Score: mean miss in mph at each hidden station, averaged over the eight. `sim` passes against `plain`, and `live` against `others`, if it misses at least 10% less, is
  more than 10% worse at no more than two of the eight, and is better in at least 90% of 1,000 redraws of the test days.
  A pass earns a place on the experimental maps as "how strong it is here against there". It is no claim about any one spot's mph.
RESULT: see the end of this file.
"""
