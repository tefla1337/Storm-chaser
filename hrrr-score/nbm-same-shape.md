# Short range against NBM, same time: step 0

## Short range against NBM, same time: shape (`research/PLAN.md` section 10, "The same-time rerun", step 0; counts only)

H = HRRR's snowfall; N′ = NBM's deterministic snowfall from the run that starts when H's does, the exact 1 h periods from f01 that tile the window, summed at the one grid point nearest the resort point H uses (`research/nbm_points.json`); X′ = (H + N′) / 2, never fitted. A row exists only where the report, H and N′ all exist; "either says" is H or N′. A window is 1 h shorter where the report ends at 11Z (daylight time, Collins all year). "Same time" is the same run hour, not the same input: NBM is normally built from model runs older than its own hour and holds some HRRR.

No closeness and no tie count is computed here. Cuts are by forecast (either of H or N′); blocks are section 6's, drawn on each view's all-days table from the report, H and N′.

### Stored run-days against the calendar

| season | run | run-days, Nov 1 to Apr 30 | stored whole | named in the missing list | in neither | stored in part, not named | rows refused |
|---|---|---|---|---|---|---|---|
| 2022-23 | 00z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2022-23 | 12z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2022-23 | 18z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2023-24 | 00z | 182 | 182 | 0 | 0 | 0 | 0 |
| 2023-24 | 12z | 182 | 182 | 0 | 0 | 0 | 0 |
| 2023-24 | 18z | 182 | 182 | 0 | 0 | 0 | 0 |
| 2024-25 | 00z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2024-25 | 12z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2024-25 | 18z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2025-26 | 00z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2025-26 | 12z | 181 | 181 | 0 | 0 | 0 | 0 |
| 2025-26 | 18z | 181 | 181 | 0 | 0 | 0 | 0 |

### Where each is read

Both are asked for at the same point; each reads its own grid (HRRR's rule cell is chosen by height, so the nearest cell is the like-for-like one):

| series | point | point to N′'s grid point, km | H's rule cell to it, km | H's nearest cell to it, km |
|---|---|---|---|---|
| Alta-Collins (stake) snow | CLN-STAKE | 0.1 | 2.0 | 1.7 |
| Jackson Hole | R-JACKSON | 1.6 | 4.2 | 1.2 |
| Steamboat | R-STEAMBOAT | 0.6 | 3.5 | 0.7 |
| Arapahoe Basin | R-ABASIN | 0.5 | 1.5 | 1.5 |
| Copper Mountain | R-COPPER | 0.5 | 1.4 | 1.7 |
| Grand Targhee | R-TARGHEE | 1.5 | 4.2 | 0.1 |
| Aspen Snowmass | R-SNOWMASS-PLUME | 1.7 | 1.6 | 1.6 |
| Winter Park | R-WINTERPARK | 0.9 | 2.6 | 0.6 |
| Snowbird | R-SNOWBIRD | 1.5 | 2.2 | 2.2 |
| Aspen Highlands | R-HIGHLANDS | 1.3 | 2.2 | 0.8 |

### W1, morning before (12Z of the day before to the report; both from the 12z run): all mornings

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N′ gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2022-23 | 152 (51) [152 (51)] | 57 (17) [56 (17)] | 44 (16) [43 (16)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2023-24 | 153 (43) [153 (45)] | 50 (19) [52 (20)] | 35 (17) [36 (17)] | 0 of 153 (0%) | none |
| Alta-Collins (stake) snow | 2024-25 | 152 (42) [152 (42)] | 46 (16) [47 (16)] | 30 (15) [31 (15)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2025-26 | 152 (43) [152 (43)] | 35 (17) [35 (17)] | 21 (13) [20 (13)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 609 (179) [609 (181)] | 188 (69) [190 (70)] | 130 (61) [130 (61)] | 0 of 609 (0%) | none |
| Jackson Hole | 2022-23 | 136 (44) [136 (44)] | 54 (18) [53 (18)] | 28 (14) [29 (14)] | 0 of 136 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15 |
| Jackson Hole | 2023-24 | 143 (44) [143 (44)] | 39 (15) [37 (15)] | 19 (10) [18 (9)] | 0 of 143 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9 |
| Jackson Hole | 2024-25 | 141 (46) [141 (46)] | 44 (16) [42 (15)] | 29 (12) [27 (11)] | 0 of 141 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10 |
| Jackson Hole | 2025-26 | 140 (39) [140 (40)] | 40 (13) [38 (13)] | 27 (11) [24 (11)] | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Jackson Hole | **2022-23 to 2025-26** | 560 (173) [560 (174)] | 177 (62) [170 (61)] | 103 (47) [98 (45)] | 0 of 560 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45 |
| Steamboat | 2022-23 | 144 (52) [144 (52)] | 62 (24) [61 (24)] | 37 (19) [36 (18)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Steamboat | 2023-24 | 146 (43) [146 (43)] | 47 (17) [46 (17)] | 29 (14) [27 (14)] | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2024-25 | 145 (42) [145 (40)] | 53 (18) [53 (18)] | 26 (13) [26 (13)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2025-26 | 137 (46) [137 (46)] | 32 (16) [32 (16)] | 22 (15) [22 (15)] | 0 of 137 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14 |
| Steamboat | **2022-23 to 2025-26** | 572 (183) [572 (181)] | 194 (75) [192 (75)] | 114 (61) [111 (60)] | 0 of 572 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33 |
| Arapahoe Basin | 2022-23 | 130 (62) [130 (62)] | 34 (19) [27 (18)] | 8 (8) [6 (6)] | 0 of 130 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21 |
| Arapahoe Basin | 2023-24 | 116 (55) [116 (55)] | 28 (19) [25 (17)] | 12 (10) [11 (10)] | 0 of 116 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36 |
| Arapahoe Basin | 2024-25 | 148 (54) [148 (54)] | 30 (16) [29 (16)] | 12 (8) [10 (8)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Arapahoe Basin | 2025-26 | 150 (54) [150 (54)] | 24 (16) [24 (16)] | 10 (7) [8 (7)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Arapahoe Basin | **2022-23 to 2025-26** | 544 (225) [544 (225)] | 116 (70) [105 (67)] | 42 (33) [35 (31)] | 0 of 544 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61 |
| Copper Mountain | 2022-23 | 144 (59) [144 (59)] | 35 (20) [32 (20)] | 9 (7) [6 (6)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Copper Mountain | 2023-24 | 151 (46) [151 (48)] | 34 (15) [31 (15)] | 18 (10) [15 (11)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Copper Mountain | 2024-25 | 151 (51) [151 (51)] | 26 (15) [24 (14)] | 12 (10) [11 (10)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | 2025-26 | 151 (54) [151 (54)] | 19 (12) [19 (12)] | 9 (7) [6 (5)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | **2022-23 to 2025-26** | 597 (210) [597 (212)] | 114 (62) [106 (61)] | 48 (34) [38 (32)] | 0 of 597 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8 |
| Pool: Colorado | 2022-23 | 418 (52) [418 (52)] | 131 (23) [120 (23)] | 54 (19) [48 (18)] | 0 of 418 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35 |
| Pool: Colorado | 2023-24 | 413 (45) [413 (45)] | 109 (18) [102 (17)] | 59 (14) [53 (14)] | 0 of 413 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43 |
| Pool: Colorado | 2024-25 | 444 (47) [444 (47)] | 109 (20) [106 (19)] | 50 (13) [47 (13)] | 0 of 444 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9 |
| Pool: Colorado | 2025-26 | 438 (46) [438 (46)] | 75 (16) [75 (16)] | 41 (15) [36 (14)] | 0 of 438 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15 |
| Pool: Colorado | **2022-23 to 2025-26** | 1713 (190) [1713 (190)] | 424 (77) [403 (75)] | 204 (61) [184 (59)] | 0 of 1713 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102 |
| Grand Targhee | 2022-23 | 94 (52) [94 (52)] | 33 (21) [31 (21)] | 16 (13) [14 (12)] | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57 |
| Grand Targhee | 2023-24 | 97 (42) [97 (42)] | 31 (14) [28 (14)] | 16 (10) [15 (9)] | 0 of 97 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55 |
| Grand Targhee | 2024-25 | 148 (44) [148 (44)] | 48 (16) [45 (15)] | 31 (12) [30 (11)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Grand Targhee | 2025-26 | 145 (42) [145 (42)] | 32 (12) [32 (12)] | 20 (9) [19 (9)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Grand Targhee | **2022-23 to 2025-26** | 484 (180) [484 (180)] | 144 (63) [136 (62)] | 83 (44) [78 (41)] | 0 of 484 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121 |
| Aspen Snowmass | 2022-23 | 146 (51) | 45 (17) | 21 (13) | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5 |
| Aspen Snowmass | 2023-24 | 140 (40) | 29 (15) | 16 (8) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12 |
| Aspen Snowmass | 2024-25 | 144 (48) | 24 (13) | 12 (8) | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Aspen Snowmass | 2025-26 | 140 (42) | 19 (12) | 12 (10) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Aspen Snowmass | **2022-23 to 2025-26** | 570 (181) | 117 (57) | 61 (39) | 0 of 570 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35 |
| Winter Park | 2022-23 | 150 (62) [150 (62)] | 29 (20) [20 (17)] | 6 (6) [2 (2)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2023-24 | 151 (51) [151 (49)] | 26 (16) [23 (14)] | 14 (10) [12 (10)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2024-25 | 151 (45) [151 (45)] | 28 (14) [26 (14)] | 9 (5) [7 (4)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | 2025-26 | 151 (52) [151 (52)] | 19 (13) [16 (12)] | 10 (8) [8 (7)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | **2022-23 to 2025-26** | 603 (210) [603 (208)] | 102 (63) [85 (57)] | 39 (29) [29 (23)] | 0 of 603 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2 |
| Snowbird | 2022-23 | 149 (53) | 58 (20) | 45 (18) | 0 of 149 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2 |
| Snowbird | 2023-24 | 147 (38) | 52 (17) | 35 (15) | 0 of 147 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5 |
| Snowbird | 2024-25 | 141 (39) | 43 (15) | 28 (13) | 0 of 141 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10 |
| Snowbird | 2025-26 | 133 (32) | 33 (13) | 21 (11) | 0 of 133 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 18 |
| Snowbird | **2022-23 to 2025-26** | 570 (162) | 186 (65) | 129 (57) | 0 of 570 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35 |
| Aspen Highlands | 2022-23 | 142 (61) [142 (61)] | 40 (20) [36 (22)] | 15 (14) [11 (10)] | 0 of 142 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9 |
| Aspen Highlands | 2023-24 | 131 (40) [131 (42)] | 28 (14) [26 (13)] | 16 (8) [10 (5)] | 0 of 131 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21 |
| Aspen Highlands | 2024-25 | 120 (37) [120 (37)] | 22 (12) [20 (12)] | 10 (6) [8 (5)] | 0 of 120 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 31 |
| Aspen Highlands | 2025-26 | 127 (38) [127 (38)] | 14 (10) [14 (10)] | 8 (6) [6 (5)] | 0 of 127 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 24 |
| Aspen Highlands | **2022-23 to 2025-26** | 520 (176) [520 (178)] | 104 (56) [96 (57)] | 49 (34) [35 (25)] | 0 of 520 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 85 |

### W2, eve (18Z to the report; both from the 18z run): quiet mornings

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N′ gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2022-23 | 101 (54) [101 (54)] | 17 (17) [17 (17)] | 15 (15) [15 (15)] | 0 of 101 (0%) | not a quiet morning: 51 |
| Alta-Collins (stake) snow | 2023-24 | 113 (50) [113 (50)] | 16 (14) [15 (13)] | 8 (7) [7 (6)] | 0 of 113 (0%) | not a quiet morning: 40 |
| Alta-Collins (stake) snow | 2024-25 | 118 (52) [118 (52)] | 21 (18) [21 (18)] | 13 (13) [13 (13)] | 0 of 118 (0%) | not a quiet morning: 34 |
| Alta-Collins (stake) snow | 2025-26 | 131 (41) [131 (41)] | 15 (13) [15 (13)] | 7 (7) [7 (7)] | 0 of 131 (0%) | not a quiet morning: 21 |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 463 (197) [463 (197)] | 69 (62) [68 (61)] | 43 (42) [42 (41)] | 0 of 463 (0%) | not a quiet morning: 146 |
| Jackson Hole | 2022-23 | 82 (48) [82 (48)] | 9 (8) [8 (7)] | 7 (6) [5 (5)] | 0 of 82 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15; not a quiet morning: 54 |
| Jackson Hole | 2023-24 | 108 (52) [108 (52)] | 9 (8) [7 (6)] | 3 (3) [3 (3)] | 0 of 108 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9; not a quiet morning: 35 |
| Jackson Hole | 2024-25 | 94 (47) [94 (47)] | 11 (11) [10 (10)] | 6 (6) [6 (6)] | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10; not a quiet morning: 47 |
| Jackson Hole | 2025-26 | 109 (49) [109 (49)] | 16 (13) [15 (12)] | 7 (7) [6 (6)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet morning: 31 |
| Jackson Hole | **2022-23 to 2025-26** | 393 (196) [393 (196)] | 45 (40) [40 (35)] | 23 (22) [20 (20)] | 0 of 393 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45; not a quiet morning: 167 |
| Steamboat | 2022-23 | 96 (57) [96 (57)] | 22 (21) [21 (20)] | 12 (12) [10 (10)] | 0 of 96 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet morning: 48 |
| Steamboat | 2023-24 | 116 (49) [116 (49)] | 15 (13) [15 (13)] | 9 (9) [9 (9)] | 0 of 116 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet morning: 30 |
| Steamboat | 2024-25 | 117 (50) [117 (48)] | 28 (19) [26 (19)] | 10 (8) [10 (8)] | 0 of 117 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet morning: 28 |
| Steamboat | 2025-26 | 112 (49) [112 (49)] | 13 (13) [13 (13)] | 5 (5) [6 (6)] | 0 of 112 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14; not a quiet morning: 25 |
| Steamboat | **2022-23 to 2025-26** | 441 (205) [441 (203)] | 78 (66) [75 (65)] | 36 (34) [35 (33)] | 0 of 441 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33; not a quiet morning: 131 |
| Arapahoe Basin | 2022-23 | 104 (63) [104 (61)] | 14 (12) [12 (11)] | 2 (2) [1 (1)] | 0 of 104 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21; not a quiet morning: 26 |
| Arapahoe Basin | 2023-24 | 95 (56) [95 (54)] | 11 (10) [8 (8)] | 4 (4) [4 (4)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36; not a quiet morning: 21 |
| Arapahoe Basin | 2024-25 | 118 (59) [118 (59)] | 11 (11) [10 (10)] | 4 (4) [4 (4)] | 0 of 118 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet morning: 30 |
| Arapahoe Basin | 2025-26 | 127 (57) [127 (55)] | 10 (9) [9 (8)] | 2 (2) [1 (1)] | 0 of 127 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 23 |
| Arapahoe Basin | **2022-23 to 2025-26** | 444 (235) [444 (229)] | 46 (42) [39 (37)] | 12 (12) [10 (10)] | 0 of 444 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61; not a quiet morning: 100 |
| Copper Mountain | 2022-23 | 109 (60) [109 (59)] | 10 (10) [10 (10)] | 2 (2) [1 (1)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet morning: 35 |
| Copper Mountain | 2023-24 | 128 (51) [128 (51)] | 16 (11) [15 (10)] | 4 (4) [4 (4)] | 0 of 128 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 23 |
| Copper Mountain | 2024-25 | 121 (54) [121 (54)] | 12 (11) [11 (10)] | 2 (2) [2 (2)] | 0 of 121 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 30 |
| Copper Mountain | 2025-26 | 128 (59) [128 (57)] | 5 (4) [5 (4)] | 1 (1) [1 (1)] | 0 of 128 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 23 |
| Copper Mountain | **2022-23 to 2025-26** | 486 (224) [486 (221)] | 43 (36) [41 (34)] | 9 (9) [8 (8)] | 0 of 486 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8; not a quiet morning: 111 |
| Pool: Colorado | 2022-23 | 309 (64) [309 (62)] | 46 (25) [43 (24)] | 16 (13) [12 (11)] | 0 of 309 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35; not a quiet morning: 109 |
| Pool: Colorado | 2023-24 | 339 (54) [339 (52)] | 42 (15) [38 (14)] | 17 (9) [17 (9)] | 0 of 339 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43; not a quiet morning: 74 |
| Pool: Colorado | 2024-25 | 356 (58) [356 (56)] | 51 (20) [47 (20)] | 16 (10) [16 (10)] | 0 of 356 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; not a quiet morning: 88 |
| Pool: Colorado | 2025-26 | 367 (59) [367 (55)] | 28 (15) [27 (15)] | 8 (7) [8 (8)] | 0 of 367 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15; not a quiet morning: 71 |
| Pool: Colorado | **2022-23 to 2025-26** | 1371 (235) [1371 (225)] | 167 (75) [155 (73)] | 57 (39) [53 (38)] | 0 of 1371 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102; not a quiet morning: 342 |
| Grand Targhee | 2022-23 | 59 (41) [59 (41)] | 8 (8) [8 (8)] | 4 (4) [4 (4)] | 0 of 59 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57; not a quiet morning: 35 |
| Grand Targhee | 2023-24 | 67 (44) [67 (44)] | 7 (6) [7 (6)] | 1 (1) [1 (1)] | 0 of 67 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55; not a quiet morning: 30 |
| Grand Targhee | 2024-25 | 102 (47) [102 (48)] | 12 (12) [12 (12)] | 7 (7) [7 (7)] | 0 of 102 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet morning: 46 |
| Grand Targhee | 2025-26 | 112 (46) [112 (46)] | 9 (9) [8 (8)] | 5 (5) [3 (3)] | 0 of 112 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet morning: 33 |
| Grand Targhee | **2022-23 to 2025-26** | 340 (178) [340 (179)] | 36 (35) [35 (34)] | 17 (17) [15 (15)] | 0 of 340 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121; not a quiet morning: 144 |
| Aspen Snowmass | 2022-23 | 106 (59) | 12 (11) | 6 (6) | 0 of 106 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; not a quiet morning: 40 |
| Aspen Snowmass | 2023-24 | 106 (47) | 12 (10) | 2 (2) | 0 of 106 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12; not a quiet morning: 34 |
| Aspen Snowmass | 2024-25 | 121 (51) | 9 (9) | 3 (3) | 0 of 121 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet morning: 23 |
| Aspen Snowmass | 2025-26 | 122 (43) | 8 (8) | 2 (2) | 0 of 122 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet morning: 18 |
| Aspen Snowmass | **2022-23 to 2025-26** | 455 (200) | 41 (38) | 13 (13) | 0 of 455 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35; not a quiet morning: 115 |
| Winter Park | 2022-23 | 121 (66) [121 (66)] | 11 (10) [8 (7)] | 1 (1) [0 (0)] | 0 of 121 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 29 |
| Winter Park | 2023-24 | 127 (53) [127 (53)] | 11 (9) [10 (9)] | 5 (5) [4 (4)] | 0 of 127 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 24 |
| Winter Park | 2024-25 | 132 (51) [132 (51)] | 19 (15) [16 (13)] | 4 (4) [4 (4)] | 0 of 132 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 19 |
| Winter Park | 2025-26 | 133 (52) [133 (52)] | 8 (8) [8 (8)] | 1 (1) [1 (1)] | 0 of 133 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 18 |
| Winter Park | **2022-23 to 2025-26** | 513 (222) [513 (222)] | 49 (42) [42 (37)] | 11 (11) [9 (9)] | 0 of 513 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2; not a quiet morning: 90 |
| Snowbird | 2022-23 | 97 (50) | 17 (17) | 15 (15) | 0 of 97 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2; not a quiet morning: 52 |
| Snowbird | 2023-24 | 111 (44) | 17 (14) | 14 (12) | 0 of 111 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; not a quiet morning: 36 |
| Snowbird | 2024-25 | 113 (48) | 23 (19) | 12 (12) | 0 of 113 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10; not a quiet morning: 28 |
| Snowbird | 2025-26 | 113 (33) | 12 (11) | 7 (7) | 0 of 113 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 18; not a quiet morning: 20 |
| Snowbird | **2022-23 to 2025-26** | 434 (175) | 69 (61) | 48 (46) | 0 of 434 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35; not a quiet morning: 136 |
| Aspen Highlands | 2022-23 | 105 (61) [105 (63)] | 10 (10) [8 (8)] | 3 (3) [2 (2)] | 0 of 105 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9; not a quiet morning: 37 |
| Aspen Highlands | 2023-24 | 103 (46) [103 (46)] | 13 (10) [9 (8)] | 4 (3) [1 (1)] | 0 of 103 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21; not a quiet morning: 28 |
| Aspen Highlands | 2024-25 | 101 (41) [101 (43)] | 8 (8) [7 (7)] | 4 (4) [3 (3)] | 0 of 101 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 31; not a quiet morning: 19 |
| Aspen Highlands | 2025-26 | 112 (35) [112 (34)] | 6 (5) [4 (4)] | 1 (1) [2 (2)] | 0 of 112 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 24; not a quiet morning: 15 |
| Aspen Highlands | **2022-23 to 2025-26** | 421 (183) [421 (186)] | 37 (33) [28 (27)] | 12 (11) [8 (8)] | 0 of 421 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 85; not a quiet morning: 99 |

### W2, eve: all mornings (a description: the report's first 6 or 7 h are in neither forecast)

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N′ gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2022-23 | 152 (49) [152 (49)] | 44 (17) [43 (17)] | 33 (16) [33 (16)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2023-24 | 153 (45) [153 (45)] | 41 (16) [40 (16)] | 29 (14) [27 (13)] | 0 of 153 (0%) | none |
| Alta-Collins (stake) snow | 2024-25 | 152 (42) [152 (42)] | 36 (16) [36 (16)] | 22 (12) [22 (12)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2025-26 | 152 (42) [152 (42)] | 29 (16) [29 (16)] | 15 (10) [15 (10)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 609 (178) [609 (178)] | 150 (65) [148 (65)] | 99 (52) [97 (51)] | 0 of 609 (0%) | none |
| Jackson Hole | 2022-23 | 136 (46) [136 (46)] | 36 (15) [31 (15)] | 23 (14) [20 (13)] | 0 of 136 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15 |
| Jackson Hole | 2023-24 | 143 (48) [143 (48)] | 28 (12) [23 (11)] | 14 (7) [13 (7)] | 0 of 143 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9 |
| Jackson Hole | 2024-25 | 141 (43) [141 (43)] | 35 (13) [34 (13)] | 22 (9) [21 (9)] | 0 of 141 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10 |
| Jackson Hole | 2025-26 | 140 (40) [140 (40)] | 35 (14) [31 (13)] | 16 (8) [15 (8)] | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Jackson Hole | **2022-23 to 2025-26** | 560 (177) [560 (177)] | 134 (54) [119 (52)] | 75 (38) [69 (37)] | 0 of 560 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45 |
| Steamboat | 2022-23 | 144 (54) [144 (54)] | 50 (23) [48 (23)] | 25 (17) [23 (16)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Steamboat | 2023-24 | 146 (43) [146 (43)] | 35 (17) [35 (17)] | 21 (13) [21 (13)] | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2024-25 | 145 (42) [145 (40)] | 45 (17) [42 (17)] | 17 (8) [17 (8)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2025-26 | 137 (44) [137 (44)] | 32 (17) [31 (17)] | 12 (9) [13 (10)] | 0 of 137 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14 |
| Steamboat | **2022-23 to 2025-26** | 572 (183) [572 (181)] | 162 (74) [156 (74)] | 75 (47) [74 (47)] | 0 of 572 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33 |
| Arapahoe Basin | 2022-23 | 130 (64) [130 (62)] | 22 (15) [18 (13)] | 3 (3) [2 (2)] | 0 of 130 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21 |
| Arapahoe Basin | 2023-24 | 116 (57) [116 (55)] | 20 (15) [16 (13)] | 8 (7) [6 (6)] | 0 of 116 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36 |
| Arapahoe Basin | 2024-25 | 148 (53) [148 (53)] | 19 (11) [17 (11)] | 9 (8) [8 (7)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Arapahoe Basin | 2025-26 | 150 (56) [150 (54)] | 20 (13) [18 (13)] | 4 (4) [3 (3)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Arapahoe Basin | **2022-23 to 2025-26** | 544 (230) [544 (224)] | 81 (54) [69 (50)] | 24 (22) [19 (18)] | 0 of 544 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61 |
| Copper Mountain | 2022-23 | 144 (61) [144 (63)] | 21 (16) [21 (16)] | 4 (4) [3 (3)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Copper Mountain | 2023-24 | 151 (48) [151 (48)] | 27 (13) [25 (13)] | 6 (6) [6 (6)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Copper Mountain | 2024-25 | 151 (49) [151 (49)] | 21 (11) [20 (11)] | 6 (6) [5 (5)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | 2025-26 | 151 (56) [151 (54)] | 15 (11) [15 (11)] | 4 (4) [4 (4)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | **2022-23 to 2025-26** | 597 (214) [597 (214)] | 84 (51) [81 (51)] | 20 (20) [18 (18)] | 0 of 597 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8 |
| Pool: Colorado | 2022-23 | 418 (54) [418 (54)] | 93 (23) [87 (23)] | 32 (17) [28 (16)] | 0 of 418 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35 |
| Pool: Colorado | 2023-24 | 413 (47) [413 (45)] | 82 (16) [76 (16)] | 35 (13) [33 (13)] | 0 of 413 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43 |
| Pool: Colorado | 2024-25 | 444 (47) [444 (45)] | 85 (17) [79 (17)] | 32 (9) [30 (9)] | 0 of 444 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9 |
| Pool: Colorado | 2025-26 | 438 (50) [438 (46)] | 67 (17) [64 (17)] | 20 (11) [20 (11)] | 0 of 438 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15 |
| Pool: Colorado | **2022-23 to 2025-26** | 1713 (198) [1713 (190)] | 327 (73) [306 (73)] | 119 (50) [111 (49)] | 0 of 1713 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102 |
| Grand Targhee | 2022-23 | 94 (52) [94 (52)] | 23 (16) [23 (17)] | 11 (9) [10 (9)] | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57 |
| Grand Targhee | 2023-24 | 97 (42) [97 (42)] | 21 (12) [21 (12)] | 8 (5) [9 (6)] | 0 of 97 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55 |
| Grand Targhee | 2024-25 | 148 (40) [148 (42)] | 33 (12) [33 (12)] | 20 (9) [20 (9)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Grand Targhee | 2025-26 | 145 (41) [145 (41)] | 28 (11) [25 (10)] | 14 (9) [12 (9)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Grand Targhee | **2022-23 to 2025-26** | 484 (175) [484 (177)] | 105 (51) [102 (51)] | 53 (32) [51 (33)] | 0 of 484 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121 |
| Aspen Snowmass | 2022-23 | 146 (51) | 34 (17) | 17 (12) | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5 |
| Aspen Snowmass | 2023-24 | 140 (40) | 27 (13) | 7 (6) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12 |
| Aspen Snowmass | 2024-25 | 144 (48) | 17 (10) | 6 (4) | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Aspen Snowmass | 2025-26 | 140 (42) | 18 (12) | 6 (5) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Aspen Snowmass | **2022-23 to 2025-26** | 570 (181) | 96 (52) | 36 (27) | 0 of 570 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35 |
| Winter Park | 2022-23 | 150 (62) [150 (62)] | 17 (15) [13 (11)] | 2 (2) [0 (0)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2023-24 | 151 (49) [151 (49)] | 23 (15) [20 (14)] | 9 (8) [6 (6)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2024-25 | 151 (47) [151 (47)] | 25 (13) [22 (12)] | 7 (4) [6 (4)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | 2025-26 | 151 (52) [151 (52)] | 15 (12) [11 (10)] | 2 (2) [2 (2)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | **2022-23 to 2025-26** | 603 (210) [603 (210)] | 80 (55) [66 (47)] | 20 (16) [14 (12)] | 0 of 603 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2 |
| Snowbird | 2022-23 | 149 (47) | 44 (18) | 35 (17) | 0 of 149 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2 |
| Snowbird | 2023-24 | 147 (38) | 42 (16) | 32 (15) | 0 of 147 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5 |
| Snowbird | 2024-25 | 141 (39) | 37 (16) | 23 (12) | 0 of 141 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10 |
| Snowbird | 2025-26 | 133 (34) | 25 (14) | 15 (11) | 0 of 133 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 18 |
| Snowbird | **2022-23 to 2025-26** | 570 (158) | 148 (64) | 105 (55) | 0 of 570 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35 |
| Aspen Highlands | 2022-23 | 142 (57) [142 (61)] | 29 (16) [23 (17)] | 8 (7) [7 (7)] | 0 of 142 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9 |
| Aspen Highlands | 2023-24 | 131 (42) [131 (43)] | 27 (17) [19 (12)] | 9 (6) [5 (5)] | 0 of 131 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21 |
| Aspen Highlands | 2024-25 | 120 (37) [120 (39)] | 15 (9) [12 (8)] | 7 (5) [5 (4)] | 0 of 120 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 31 |
| Aspen Highlands | 2025-26 | 127 (35) [127 (35)] | 14 (10) [12 (9)] | 3 (2) [4 (3)] | 0 of 127 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 24 |
| Aspen Highlands | **2022-23 to 2025-26** | 520 (171) [520 (178)] | 85 (52) [66 (46)] | 27 (20) [21 (19)] | 0 of 520 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 85 |

### W3, overnight (00Z to the report; both from the 00z run of the report's date): quiet days

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N′ gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2022-23 | 88 (45) [88 (45)] | 5 (5) [5 (5)] | 4 (4) [4 (4)] | 0 of 88 (0%) | not a quiet day: 64 |
| Alta-Collins (stake) snow | 2023-24 | 101 (40) [101 (40)] | 6 (6) [6 (6)] | 3 (3) [3 (3)] | 0 of 101 (0%) | not a quiet day: 52 |
| Alta-Collins (stake) snow | 2024-25 | 105 (44) [105 (44)] | 11 (11) [11 (11)] | 5 (5) [5 (5)] | 0 of 105 (0%) | not a quiet day: 47 |
| Alta-Collins (stake) snow | 2025-26 | 123 (37) [123 (37)] | 8 (8) [8 (8)] | 5 (5) [5 (5)] | 0 of 123 (0%) | not a quiet day: 29 |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 417 (166) [417 (166)] | 30 (30) [30 (30)] | 17 (17) [17 (17)] | 0 of 417 (0%) | not a quiet day: 192 |
| Jackson Hole | 2022-23 | 68 (40) [68 (40)] | 1 (1) [1 (1)] | 1 (1) [1 (1)] | 0 of 68 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15; not a quiet day: 68 |
| Jackson Hole | 2023-24 | 95 (48) [95 (48)] | 3 (3) [3 (3)] | 1 (1) [0 (0)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9; not a quiet day: 48 |
| Jackson Hole | 2024-25 | 86 (45) [86 (45)] | 6 (6) [5 (5)] | 3 (3) [3 (3)] | 0 of 86 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10; not a quiet day: 55 |
| Jackson Hole | 2025-26 | 95 (39) [95 (39)] | 3 (3) [3 (3)] | 0 (0) [0 (0)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet day: 45 |
| Jackson Hole | **2022-23 to 2025-26** | 344 (172) [344 (172)] | 13 (13) [12 (12)] | 5 (5) [4 (4)] | 0 of 344 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45; not a quiet day: 216 |
| Steamboat | 2022-23 | 76 (48) [76 (48)] | 6 (5) [7 (6)] | 2 (2) [2 (2)] | 0 of 76 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet day: 68 |
| Steamboat | 2023-24 | 103 (49) [103 (49)] | 8 (8) [8 (8)] | 4 (4) [4 (4)] | 0 of 103 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet day: 43 |
| Steamboat | 2024-25 | 99 (43) [99 (43)] | 11 (10) [11 (10)] | 5 (4) [4 (3)] | 0 of 99 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet day: 46 |
| Steamboat | 2025-26 | 109 (51) [109 (51)] | 11 (11) [11 (11)] | 2 (2) [3 (3)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14; not a quiet day: 28 |
| Steamboat | **2022-23 to 2025-26** | 387 (191) [387 (191)] | 36 (34) [37 (35)] | 13 (12) [13 (12)] | 0 of 387 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33; not a quiet day: 185 |
| Arapahoe Basin | 2022-23 | 82 (52) [82 (50)] | 5 (4) [4 (3)] | 1 (1) [0 (0)] | 0 of 82 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21; not a quiet day: 48 |
| Arapahoe Basin | 2023-24 | 83 (51) [83 (51)] | 3 (3) [2 (2)] | 1 (1) [1 (1)] | 0 of 83 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36; not a quiet day: 33 |
| Arapahoe Basin | 2024-25 | 104 (49) [104 (49)] | 4 (4) [4 (4)] | 1 (1) [1 (1)] | 0 of 104 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet day: 44 |
| Arapahoe Basin | 2025-26 | 115 (53) [115 (53)] | 4 (4) [3 (3)] | 0 (0) [0 (0)] | 0 of 115 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 35 |
| Arapahoe Basin | **2022-23 to 2025-26** | 384 (205) [384 (203)] | 16 (15) [13 (12)] | 3 (3) [2 (2)] | 0 of 384 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61; not a quiet day: 160 |
| Copper Mountain | 2022-23 | 89 (48) [89 (48)] | 3 (3) [3 (3)] | 0 (0) [0 (0)] | 0 of 89 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet day: 55 |
| Copper Mountain | 2023-24 | 113 (52) [113 (51)] | 4 (4) [4 (4)] | 1 (1) [1 (1)] | 0 of 113 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 38 |
| Copper Mountain | 2024-25 | 109 (48) [109 (48)] | 5 (5) [4 (4)] | 0 (0) [0 (0)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 42 |
| Copper Mountain | 2025-26 | 117 (52) [117 (52)] | 4 (4) [3 (3)] | 0 (0) [0 (0)] | 0 of 117 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 34 |
| Copper Mountain | **2022-23 to 2025-26** | 428 (200) [428 (199)] | 16 (16) [14 (14)] | 1 (1) [1 (1)] | 0 of 428 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8; not a quiet day: 169 |
| Pool: Colorado | 2022-23 | 247 (62) [247 (60)] | 14 (8) [14 (7)] | 3 (3) [2 (2)] | 0 of 247 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35; not a quiet day: 171 |
| Pool: Colorado | 2023-24 | 299 (55) [299 (55)] | 15 (10) [14 (10)] | 6 (4) [6 (4)] | 0 of 299 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43; not a quiet day: 114 |
| Pool: Colorado | 2024-25 | 312 (50) [312 (50)] | 20 (12) [19 (12)] | 6 (5) [5 (4)] | 0 of 312 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; not a quiet day: 132 |
| Pool: Colorado | 2025-26 | 341 (61) [341 (61)] | 19 (12) [17 (12)] | 2 (2) [3 (3)] | 0 of 341 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15; not a quiet day: 97 |
| Pool: Colorado | **2022-23 to 2025-26** | 1199 (228) [1199 (226)] | 68 (42) [64 (41)] | 17 (14) [16 (13)] | 0 of 1199 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102; not a quiet day: 514 |
| Grand Targhee | 2022-23 | 52 (36) [52 (36)] | 3 (3) [3 (3)] | 1 (1) [1 (1)] | 0 of 52 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57; not a quiet day: 42 |
| Grand Targhee | 2023-24 | 57 (39) [57 (39)] | 2 (2) [2 (2)] | 0 (0) [0 (0)] | 0 of 57 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55; not a quiet day: 40 |
| Grand Targhee | 2024-25 | 93 (39) [93 (39)] | 6 (6) [4 (4)] | 2 (2) [2 (2)] | 0 of 93 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet day: 55 |
| Grand Targhee | 2025-26 | 101 (40) [101 (40)] | 1 (1) [1 (1)] | 0 (0) [0 (0)] | 0 of 101 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet day: 44 |
| Grand Targhee | **2022-23 to 2025-26** | 303 (154) [303 (154)] | 12 (12) [10 (10)] | 3 (3) [3 (3)] | 0 of 303 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121; not a quiet day: 181 |
| Aspen Snowmass | 2022-23 | 94 (54) | 7 (7) | 3 (3) | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; not a quiet day: 52 |
| Aspen Snowmass | 2023-24 | 98 (43) | 7 (7) | 1 (1) | 0 of 98 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12; not a quiet day: 42 |
| Aspen Snowmass | 2024-25 | 108 (47) | 4 (4) | 1 (1) | 0 of 108 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet day: 36 |
| Aspen Snowmass | 2025-26 | 114 (38) | 3 (3) | 1 (1) | 0 of 114 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet day: 26 |
| Aspen Snowmass | **2022-23 to 2025-26** | 414 (182) | 21 (21) | 6 (6) | 0 of 414 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35; not a quiet day: 156 |
| Winter Park | 2022-23 | 101 (58) [101 (58)] | 6 (6) [7 (7)] | 2 (2) [2 (2)] | 0 of 101 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 49 |
| Winter Park | 2023-24 | 113 (48) [113 (47)] | 4 (4) [4 (4)] | 1 (1) [1 (1)] | 0 of 113 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 38 |
| Winter Park | 2024-25 | 109 (49) [109 (49)] | 5 (5) [4 (4)] | 2 (2) [1 (1)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 42 |
| Winter Park | 2025-26 | 124 (51) [124 (51)] | 4 (4) [4 (4)] | 0 (0) [0 (0)] | 0 of 124 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 27 |
| Winter Park | **2022-23 to 2025-26** | 447 (206) [447 (205)] | 19 (19) [19 (19)] | 5 (5) [4 (4)] | 0 of 447 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2; not a quiet day: 156 |
| Snowbird | 2022-23 | 83 (40) | 7 (7) | 6 (6) | 0 of 83 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2; not a quiet day: 66 |
| Snowbird | 2023-24 | 99 (37) | 8 (8) | 6 (6) | 0 of 99 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; not a quiet day: 48 |
| Snowbird | 2024-25 | 98 (41) | 11 (11) | 5 (5) | 0 of 98 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10; not a quiet day: 43 |
| Snowbird | 2025-26 | 105 (27) | 9 (9) | 3 (3) | 0 of 105 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 18; not a quiet day: 28 |
| Snowbird | **2022-23 to 2025-26** | 385 (145) | 35 (35) | 20 (20) | 0 of 385 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35; not a quiet day: 185 |
| Aspen Highlands | 2022-23 | 93 (56) [93 (56)] | 5 (5) [4 (4)] | 3 (3) [1 (1)] | 0 of 93 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9; not a quiet day: 49 |
| Aspen Highlands | 2023-24 | 90 (40) [90 (40)] | 6 (6) [5 (5)] | 1 (1) [1 (1)] | 0 of 90 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21; not a quiet day: 41 |
| Aspen Highlands | 2024-25 | 88 (38) [88 (38)] | 2 (2) [2 (2)] | 1 (1) [1 (1)] | 0 of 88 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 31; not a quiet day: 32 |
| Aspen Highlands | 2025-26 | 103 (31) [103 (31)] | 1 (1) [0 (0)] | 0 (0) [0 (0)] | 0 of 103 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 24; not a quiet day: 24 |
| Aspen Highlands | **2022-23 to 2025-26** | 374 (165) [374 (165)] | 14 (14) [11 (11)] | 5 (5) [3 (3)] | 0 of 374 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 85; not a quiet day: 146 |

### Bounds

Every run-day stored whole or named; N′ missing on under 5% of H's rows per season and window; no all-days table with more rows than H alone gives; both asked for at the same point.

All inside.

### Reading cells that cannot pass (under 20 blocks in all, or under three seasons with 10+ site-days from 3+ blocks, at either cell)

- W1, Arapahoe Basin, either says 6"+: under three counting seasons (both pairs)
- W1, Copper Mountain, either says 6"+: under three counting seasons (both pairs)
- W2-quiet, Alta-Collins (stake) snow, either says 6"+: under three counting seasons (both pairs)
- W2-quiet, Jackson Hole, either says 3"+: under three counting seasons (both pairs)
- W2-quiet, Jackson Hole, either says 6"+: under three counting seasons (both pairs)
- W2-quiet, Steamboat, either says 6"+: under three counting seasons (both pairs)
- W2-quiet, Arapahoe Basin, either says 3"+: under three counting seasons (both pairs)
- W2-quiet, Arapahoe Basin, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W2-quiet, Copper Mountain, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Alta-Collins (stake) snow, either says 3"+: under three counting seasons (both pairs)
- W3, Alta-Collins (stake) snow, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Jackson Hole, either says 3"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Jackson Hole, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Steamboat, either says 3"+: under three counting seasons (both pairs)
- W3, Steamboat, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Arapahoe Basin, either says 3"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Arapahoe Basin, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Copper Mountain, either says 3"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Copper Mountain, either says 6"+: under 20 blocks and under three counting seasons (both pairs)
- W3, Pool: Colorado, either says 6"+: under 20 blocks and under three counting seasons (both pairs)

Reading cells: 72 (40 of them on this list).
