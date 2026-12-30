"""The reader of nws_peak_text.py on lines from four real products. python3 research/test_nws_peak_text.py"""
import datetime as dt

import nws_peak_text as f

OLD = """
883
FWUS45 KBOU 100902
AVGBOU

AVALANCHE WEATHER GUIDANCE
NATIONAL WEATHER SERVICE DENVER CO
202 AM MST SUN JAN 10 2021


...BERTHOUD PASS (12,477 FT)...

DATE                         MONDAY 01/11            TUESDAY 01/12
TIME (LT)        18 21 00 03 06 09 12 15 18 21 00 03 06 09 12 15 18

TEMPERATURE       3  1  0 -1  0  3 15 15  8  6  8  9  9 11 18 18 15
12 HOUR QPF                0.00        0.01        0.10        1.20
12 HOUR SNOW                0.0         0.1         1.5        12.0
12 HOUR ICE                0.00        0.00        0.00        0.00
SNOW LEVEL (KFT)  3  3  2  2  2  2  2  2  2  2  2  2  2  2  2  2  2


...LONGS PEAK (14,000 FT)...

12 HOUR SNOW                0.0
"""
DENVER = """
089
FWUS45 KBOU 021000
AVGBOU

AVALANCHE WEATHER GUIDANCE
NATIONAL WEATHER SERVICE DENVER CO
300 AM MST SUN MAR 2 2025


...MT. WERNER (9,728 FT)...

DATE                    SUNDAY 03/02/25                         MONDAY 03/03/25                    
TIME (LT)          05   08   11   14   17   20   23   02   05   08   11   14   17   20   23   02   05
                   5A   8A   11A  2P   5P   8P   11P  2A   5A   8A   11A  2P   5P   8P   11P  2A   5A   

PRECIP PROB (%)     0    0    0    0    0    5    5    0   20   20   20   70   90   90   90   90  100
6 HOUR QPF                 0.00      0.00      0.00      0.00      0.01      0.31      0.20      0.14
6 HOUR SNOW                 0.0       0.0       0.0       0.0       0.1       3.6       2.9       2.2
12 HOUR SNOW                          0.0                 0.0                 3.7                 5.1
 LOW END SNOW                         0.0                 0.0                 1.8                 1.4
 HIGH END SNOW                        0.0                 0.1                 4.6                 5.8
SNOW LEVEL (KFT)  7.4  7.4  7.5  7.7  8.1  8.0  7.7  7.3  7.0  6.7  6.4  6.3  5.6  5.4  5.2  5.4  5.0
"""
JACKSON = """
033
FWUS45 KRIW 131000
AVGRIW

Avalanche Weather Guidance
National Weather Service Riverton WY
300 AM MST Mon Jan 13 2025

.DISCUSSION...

Snow of 12 hour lengths is not a row.

...RENDEZVOUS MOUNTAIN (10,318 ft) Teton County WY...

Date                    Monday 01/13/25                         Tuesday 01/14/25                   
Time (LT)          05   08   11   14   17   20   23   02   05   08   11   14   17   20   23   02   05

12 Hour QPF                          0.02                0.00                0.00                0.00
 Low End QPF                         0.00                0.00                0.00                0.00
 High End QPF                        0.04                0.00                0.00                0.00
12 Hour Snow                          0.3                 0.0                 0.0                 0.0

Date               Wed 01/15/25        Thu 01/16/25        Fri 01/17/25        Sat 01/18/25        Sun 01/19/25
Time (LT)          11   17   23   05   11   17   23   05   11   17   23   05   11   17   23   05   11   17
                   11a  5p   11p  5a   11a  5p   11p  5a   11a  5p   11p  5a   11a  5p   11p  5a   11a  5p   

12 Hour QPF           0.00      0.00      0.00      0.00      0.12      0.03      0.00      0.00      0.00
12 Hour Snow           0.0       0.0       0.0       0.0       2.0       0.5       0.0       0.0       0.0
 Low End Snow          0.0       0.0        MM        MM        MM        MM        MM        MM        MM
 High End Snow         0.0       0.0        MM        MM        MM        MM        MM        MM        MM
"""


def rows(text, office):
    got, wrong = f.read(text, office)
    assert not wrong, wrong
    return [dict(zip(f.COLUMNS, r)) for r in got]


old = rows(OLD, "BOU")
assert [(r["end_local"], r["snow"], r["water"]) for r in old] == [("2021-01-11 06", "0.0", "0.00"), ("2021-01-11 18", "0.1", "0.01"), ("2021-01-12 06", "1.5", "0.10"),
                                                                ("2021-01-12 18", "12.0", "1.20")]
assert {(r["peak"], r["elev_ft"], r["issued_utc"], r["hours"]) for r in old} == {("BERTHOUD PASS", "12477", "2021-01-10T09:02Z", 12)} and old[0]["end_utc"] == "2021-01-11 13"
den = rows(DENVER, "BOU")
twelve = {r["end_utc"]: (r["snow"], r["snow_low"], r["snow_high"], r["water"]) for r in den if r["hours"] == 12}
assert twelve == {"2025-03-03 00": ("0.0", "0.0", "0.0", ""), "2025-03-03 12": ("0.0", "0.0", "0.1", ""), "2025-03-04 00": ("3.7", "1.8", "4.6", ""), "2025-03-04 12": ("5.1", "1.4", "5.8", "")}
assert [(r["end_local"], r["snow"], r["water"]) for r in den if r["hours"] == 6][-2:] == [("2025-03-03 23", "2.9", "0.20"), ("2025-03-04 05", "2.2", "0.14")] and len(den) == 12
jac = rows(JACKSON, "RIW")
assert len(jac) == 13 and jac[0]["water_high"] == "0.04" and jac[0]["snow_high"] == "" and jac[4]["end_local"] == "2025-01-15 17" and jac[4]["snow_low"] == "0.0"
assert (jac[8]["end_local"], jac[8]["snow"], jac[8]["snow_low"]) == ("2025-01-17 17", "2.0", "") and jac[12]["end_utc"] == "2025-01-20 00"
# Denver, Dec 2023 to Jan 2024: the range for 12 hours under a 6 hour row
odd = rows("\n".join(x for x in DENVER.splitlines() if not x.startswith("12 HOUR")), "BOU")
assert [(r["end_local"], r["snow_low"], r["snow_high"], r["snow"]) for r in odd if r["hours"] == 12][2:] == [("2025-03-03 17", "1.8", "4.6", ""), ("2025-03-04 05", "1.4", "5.8", "")]
assert not any(r["snow_low"] for r in odd if r["hours"] == 6)
# a clock called GMT that is the office's own; December read in January; summer left out
assert rows(DENVER.replace("300 AM MST", "300 AM GMT"), "BOU") == den
turn = OLD.replace("SUN JAN 10 2021", "THU DEC 31 2020").replace("MONDAY 01/11 ", "FRIDAY 01/01 ").replace("TUESDAY 01/12", "SATURDAY 01/02")
assert [r["end_local"][:10] for r in rows(turn, "BOU")] == ["2021-01-01"] * 2 + ["2021-01-02"] * 2
assert f.issue_time("300 AM MDT Mon Jul 1 2024") == dt.datetime(2024, 7, 1, 9, tzinfo=dt.timezone.utc)
# what doesn't fit is said, never guessed
for a, b in (("SUNDAY 03/02/25", "MONDAY 03/02/25"), ("MONDAY 03/03/25", "TUESDAY 03/04/25"), ("     3.7", "   3.7  "), ("0.0                 3.7", "0.0        -9.9     3.7"),
             ("TIME (LT)", "HOURS (L)")):
    assert a in DENVER and f.read(DENVER.replace(a, b), "BOU")[1], (a, b)
assert f.read(DENVER.replace("300 AM MST SUN MAR 2 2025", ""), "BOU") == ([], ["no issue time"])
print("ok")
