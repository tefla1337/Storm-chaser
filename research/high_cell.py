"""Is HRRR's wind better read on the highest ground near a mountain than at the mountain's own grid cell? (Aybars, Dec 23 2026: "And what could be going on at highlands")

LOOKED AT FIRST, at Highlands only (`look`, a description): HRRR at Highlands' own cell, 1,450 ft under the peak, against HRRR at Snowmass's cell. The review of PR 186 then tried the 81 cells
around Highlands and found higher ones did better. So Highlands is used up; the other six mountains have not been looked at this way.

RULE, written and pushed before any wind at the higher cells is read for those six. Stations, runs, leads, readings, learning month and test hours as test 1 of research/summit_test.py.
The high cell is the HRRR cell with the highest model ground within 6 miles of the station (HIGH below, from HRRR's own surface height field). Each cell has its own factor, learned in November.
  Speed passes if, averaged over the six stations, the high cell's December miss is at least 5% under the own cell's, no more than one station is over 10% worse, and it is lower in at least 90%
  of 1,000 redraws of whole days. Direction passes if the high cell is within 45 degrees in at least as many hours in total (10 mph or more), and at no station in over 5 points fewer of its hours.
  Printed: each station, Highlands apart, and hours of 25+ mph called 25+.
A pass would be a reason to move the maps' reading point, after a check on new days Jan 25.
Run: python3 research/high_cell.py <summit-wind checkout> <cache folder of summit_test.py>
"""
HIGH = {  # station: (latitude, longitude, HRRR's ground there in ft; at the station's own cell; the station's height)
    "STORM": (40.4968, -106.6689, 10252, 9757, 10531), "AMB": (40.5274, -111.6798, 10028, 9986, 11066), "HDP": (40.5274, -111.6798, 10028, 9986, 11000),
    "JHS": (43.6733, -110.8133, 9876, 8921, 10328), "CAALP": (39.1169, -106.9804, 12229, 10794, 11970), "CALVP": (39.6377, -105.8186, 12801, 11373, 11890),
    "CAHPK": (39.1169, -106.9804, 12229, 10942, 12392)}
