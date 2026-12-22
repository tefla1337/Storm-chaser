# Short range against NBM, step 0

## Short range against NBM: shape (`research/PLAN.md` section 10, step 0; counts only)

H = HRRR's snowfall; N = NBM's deterministic snowfall, the 06z run of the day before the report, its exact 1 h periods summed at the site's one grid point; X = (H + N) / 2, never fitted. A row exists only where the report, H and N all exist. A window is 1 h shorter where the report ends at 11Z (daylight time, Collins all year).

No closeness and no tie count is computed here. Cuts are by forecast (either of H or N); blocks are section 6's, drawn on each view's all-days table from the report, H and N.

Distance between the point H is asked for (`research/hrrr_points.json`) and the one N is (`pipeline/flow.json`):

| series | H's point | N's site | km |
|---|---|---|---|
| Alta-Collins (stake) snow | CLN-STAKE | CLN | 0.0 |
| Jackson Hole | R-JACKSON | JHRV | 0.0 |
| Steamboat | R-STEAMBOAT | STORM | 0.0 |
| Arapahoe Basin | R-ABASIN | SCEC2 | 6.4 |
| Copper Mountain | R-COPPER | CO070 | 7.3 |
| Grand Targhee | R-TARGHEE | GTFM | 0.0 |
| Aspen Snowmass | R-SNOWMASS-PLUME | SMASS | 1.9 |
| Winter Park | R-WINTERPARK | CABTP | 8.4 |

### W1, morning before (12Z of the day before to the report; N 6 h older than H): all mornings

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2020-21 | 134 (46) [134 (46)] | 35 (16) [35 (16)] | 20 (11) [20 (11)] | 1 of 135 (1%) | no N: no 06z run stored: 1 |
| Alta-Collins (stake) snow | 2021-22 | 151 (43) [151 (43)] | 34 (13) [34 (13)] | 25 (9) [25 (9)] | 0 of 151 (0%) | no observation: 1 |
| Alta-Collins (stake) snow | 2022-23 | 152 (51) [152 (51)] | 54 (17) [53 (17)] | 43 (16) [43 (16)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2023-24 | 153 (43) [153 (45)] | 51 (19) [53 (20)] | 35 (17) [36 (18)] | 0 of 153 (0%) | none |
| Alta-Collins (stake) snow | 2024-25 | 152 (44) [152 (44)] | 47 (19) [48 (19)] | 30 (16) [31 (16)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2025-26 | 152 (41) [152 (41)] | 38 (17) [38 (17)] | 24 (13) [23 (13)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 609 (179) [609 (181)] | 190 (72) [192 (73)] | 132 (62) [133 (63)] | 0 of 609 (0%) | none |
| Jackson Hole | 2020-21 | 126 (45) [126 (47)] | 40 (18) [39 (18)] | 23 (11) [22 (11)] | 1 of 127 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 6 |
| Jackson Hole | 2021-22 | 135 (41) [135 (41)] | 33 (13) [29 (11)] | 17 (7) [16 (6)] | 0 of 135 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; no value: 11 |
| Jackson Hole | 2022-23 | 136 (44) [136 (44)] | 54 (18) [54 (18)] | 28 (14) [29 (14)] | 0 of 136 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15 |
| Jackson Hole | 2023-24 | 143 (46) [143 (46)] | 39 (16) [37 (16)] | 19 (10) [18 (9)] | 0 of 143 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9 |
| Jackson Hole | 2024-25 | 141 (42) [141 (42)] | 44 (16) [42 (15)] | 31 (12) [29 (11)] | 0 of 141 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10 |
| Jackson Hole | 2025-26 | 140 (39) [140 (40)] | 40 (13) [38 (13)] | 25 (11) [22 (11)] | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Jackson Hole | **2022-23 to 2025-26** | 560 (171) [560 (172)] | 177 (63) [171 (62)] | 103 (47) [98 (45)] | 0 of 560 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45 |
| Steamboat | 2020-21 | 128 (42) [128 (42)] | 47 (17) [47 (17)] | 25 (11) [23 (11)] | 1 of 129 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 4 |
| Steamboat | 2021-22 | 137 (45) [137 (43)] | 40 (16) [39 (16)] | 24 (10) [23 (9)] | 0 of 137 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; no value: 8 |
| Steamboat | 2022-23 | 144 (52) [144 (52)] | 64 (25) [63 (25)] | 38 (20) [37 (19)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Steamboat | 2023-24 | 146 (43) [146 (43)] | 48 (18) [47 (18)] | 30 (14) [29 (14)] | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2024-25 | 145 (42) [145 (40)] | 53 (18) [52 (18)] | 26 (13) [26 (13)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2025-26 | 137 (48) [137 (48)] | 34 (16) [34 (16)] | 21 (14) [21 (14)] | 0 of 137 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14 |
| Steamboat | **2022-23 to 2025-26** | 572 (185) [572 (183)] | 199 (77) [196 (77)] | 115 (61) [113 (60)] | 0 of 572 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33 |
| Arapahoe Basin | 2020-21 | 125 (49) [125 (50)] | 27 (18) [21 (15)] | 11 (8) [7 (6)] | 1 of 126 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 7 |
| Arapahoe Basin | 2021-22 | 147 (55) [147 (57)] | 31 (17) [28 (16)] | 10 (7) [9 (6)] | 0 of 147 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2; no value: 2 |
| Arapahoe Basin | 2022-23 | 130 (63) [130 (63)] | 36 (20) [30 (19)] | 9 (9) [7 (7)] | 0 of 130 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21 |
| Arapahoe Basin | 2023-24 | 116 (55) [116 (55)] | 28 (19) [26 (17)] | 12 (10) [11 (10)] | 0 of 116 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36 |
| Arapahoe Basin | 2024-25 | 148 (55) [148 (55)] | 30 (14) [30 (14)] | 15 (10) [13 (10)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Arapahoe Basin | 2025-26 | 150 (52) [150 (52)] | 27 (17) [27 (17)] | 11 (8) [10 (8)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Arapahoe Basin | **2022-23 to 2025-26** | 544 (225) [544 (225)] | 121 (70) [113 (67)] | 47 (37) [41 (35)] | 0 of 544 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61 |
| Copper Mountain | 2020-21 | 111 (50) [111 (50)] | 18 (10) [18 (10)] | 3 (3) [3 (3)] | 1 of 112 (1%) | clock-change morning (23 h or 25 h): 1; no N: no 06z run stored: 1; no value: 22 |
| Copper Mountain | 2021-22 | 135 (55) [135 (55)] | 28 (14) [27 (14)] | 12 (6) [9 (5)] | 0 of 135 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; no value: 15 |
| Copper Mountain | 2022-23 | 144 (61) [144 (61)] | 37 (21) [34 (21)] | 11 (9) [8 (8)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Copper Mountain | 2023-24 | 151 (47) [151 (47)] | 36 (16) [34 (15)] | 20 (10) [17 (10)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Copper Mountain | 2024-25 | 151 (53) [151 (53)] | 28 (15) [26 (14)] | 19 (12) [19 (12)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | 2025-26 | 151 (56) [151 (56)] | 21 (14) [21 (14)] | 10 (8) [8 (7)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | **2022-23 to 2025-26** | 597 (217) [597 (217)] | 122 (66) [115 (64)] | 60 (39) [52 (37)] | 0 of 597 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8 |
| Pool: Colorado | 2020-21 | 364 (35) [364 (36)] | 92 (16) [86 (16)] | 39 (11) [33 (11)] | 3 of 367 (1%) | clock-change morning (23 h or 25 h): 3; no H: run before the first HRRR v4 run (not pulled): 2; no N: no 06z run stored: 3; no value: 33 |
| Pool: Colorado | 2021-22 | 419 (45) [419 (45)] | 99 (18) [94 (18)] | 46 (12) [41 (11)] | 0 of 419 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; no value: 25 |
| Pool: Colorado | 2022-23 | 418 (52) [418 (52)] | 137 (23) [127 (23)] | 58 (20) [52 (19)] | 0 of 418 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35 |
| Pool: Colorado | 2023-24 | 413 (45) [413 (45)] | 112 (18) [107 (18)] | 62 (14) [57 (14)] | 0 of 413 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43 |
| Pool: Colorado | 2024-25 | 444 (47) [444 (47)] | 111 (19) [108 (18)] | 60 (13) [58 (13)] | 0 of 444 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9 |
| Pool: Colorado | 2025-26 | 438 (48) [438 (48)] | 82 (15) [82 (15)] | 42 (14) [39 (14)] | 0 of 438 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15 |
| Pool: Colorado | **2022-23 to 2025-26** | 1713 (192) [1713 (192)] | 442 (75) [424 (74)] | 222 (61) [206 (60)] | 0 of 1713 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102 |
| Grand Targhee | 2020-21 | 127 (45) [127 (45)] | 44 (17) [42 (16)] | 25 (12) [24 (12)] | 1 of 128 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 5 |
| Grand Targhee | 2021-22 | 136 (50) [136 (50)] | 33 (15) [31 (15)] | 21 (11) [18 (10)] | 0 of 136 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; no value: 8 |
| Grand Targhee | 2022-23 | 94 (52) [94 (52)] | 35 (22) [33 (22)] | 17 (14) [15 (13)] | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57 |
| Grand Targhee | 2023-24 | 97 (42) [97 (42)] | 31 (15) [28 (15)] | 15 (10) [14 (9)] | 0 of 97 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55 |
| Grand Targhee | 2024-25 | 148 (44) [148 (44)] | 48 (16) [46 (15)] | 31 (12) [30 (11)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Grand Targhee | 2025-26 | 145 (43) [145 (45)] | 35 (14) [35 (13)] | 20 (9) [19 (9)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Grand Targhee | **2022-23 to 2025-26** | 484 (181) [484 (183)] | 149 (67) [142 (65)] | 83 (45) [78 (42)] | 0 of 484 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121 |
| Aspen Snowmass | 2020-21 | 128 (53) | 23 (18) | 7 (6) | 1 of 129 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 4 |
| Aspen Snowmass | 2021-22 | 144 (47) | 33 (16) | 22 (11) | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; no value: 7 |
| Aspen Snowmass | 2022-23 | 146 (51) | 45 (17) | 21 (13) | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5 |
| Aspen Snowmass | 2023-24 | 140 (40) | 29 (15) | 16 (8) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12 |
| Aspen Snowmass | 2024-25 | 144 (48) | 23 (13) | 12 (8) | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Aspen Snowmass | 2025-26 | 140 (41) | 20 (13) | 14 (10) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Aspen Snowmass | **2022-23 to 2025-26** | 570 (180) | 117 (58) | 63 (39) | 0 of 570 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35 |
| Winter Park | 2020-21 | 132 (46) [132 (46)] | 24 (16) [18 (12)] | 5 (4) [4 (4)] | 1 of 133 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1 |
| Winter Park | 2021-22 | 150 (53) [150 (53)] | 27 (16) [24 (15)] | 12 (8) [10 (7)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; no value: 1 |
| Winter Park | 2022-23 | 150 (60) [150 (60)] | 31 (19) [23 (16)] | 6 (6) [3 (3)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2023-24 | 151 (51) [151 (49)] | 29 (17) [26 (15)] | 16 (11) [15 (11)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2024-25 | 151 (49) [151 (49)] | 29 (13) [28 (13)] | 15 (8) [14 (8)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | 2025-26 | 151 (54) [151 (54)] | 24 (16) [22 (15)] | 9 (7) [7 (6)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | **2022-23 to 2025-26** | 603 (214) [603 (212)] | 113 (65) [99 (59)] | 46 (32) [39 (28)] | 0 of 603 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2 |

### W2, eve (18Z to the report; N 12 h older than H): quiet mornings

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2020-21 | 107 (51) [107 (51)] | 13 (13) [13 (13)] | 7 (7) [7 (7)] | 1 of 108 (1%) | no N: no 06z run stored: 1; not a quiet morning: 26; not a quiet morning (unknown): 1 |
| Alta-Collins (stake) snow | 2021-22 | 122 (44) [122 (44)] | 16 (14) [16 (14)] | 13 (12) [13 (12)] | 0 of 122 (0%) | no observation: 1; not a quiet morning: 29 |
| Alta-Collins (stake) snow | 2022-23 | 101 (52) [101 (52)] | 18 (17) [18 (17)] | 15 (15) [15 (15)] | 0 of 101 (0%) | not a quiet morning: 51 |
| Alta-Collins (stake) snow | 2023-24 | 113 (48) [113 (48)] | 16 (14) [15 (13)] | 9 (8) [9 (8)] | 0 of 113 (0%) | not a quiet morning: 40 |
| Alta-Collins (stake) snow | 2024-25 | 118 (51) [118 (51)] | 22 (20) [22 (20)] | 13 (12) [13 (12)] | 0 of 118 (0%) | not a quiet morning: 34 |
| Alta-Collins (stake) snow | 2025-26 | 131 (39) [131 (39)] | 17 (15) [17 (15)] | 9 (9) [9 (9)] | 0 of 131 (0%) | not a quiet morning: 21 |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 463 (190) [463 (190)] | 73 (66) [72 (65)] | 46 (44) [46 (44)] | 0 of 463 (0%) | not a quiet morning: 146 |
| Jackson Hole | 2020-21 | 92 (47) [92 (47)] | 13 (13) [13 (13)] | 4 (4) [4 (4)] | 0 of 92 (0%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no value: 6; not a quiet morning: 34; not a quiet morning (unknown): 1 |
| Jackson Hole | 2021-22 | 110 (45) [110 (45)] | 12 (12) [12 (12)] | 5 (5) [5 (5)] | 0 of 110 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; no value: 11; not a quiet morning: 25 |
| Jackson Hole | 2022-23 | 82 (48) [82 (48)] | 10 (9) [9 (8)] | 6 (6) [4 (4)] | 0 of 82 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15; not a quiet morning: 54 |
| Jackson Hole | 2023-24 | 108 (53) [108 (53)] | 9 (8) [7 (6)] | 3 (3) [3 (3)] | 0 of 108 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9; not a quiet morning: 35 |
| Jackson Hole | 2024-25 | 94 (48) [94 (48)] | 11 (11) [11 (11)] | 6 (6) [5 (5)] | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10; not a quiet morning: 47 |
| Jackson Hole | 2025-26 | 109 (49) [109 (49)] | 14 (13) [13 (12)] | 8 (7) [7 (6)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet morning: 31 |
| Jackson Hole | **2022-23 to 2025-26** | 393 (198) [393 (198)] | 44 (41) [40 (37)] | 23 (22) [19 (18)] | 0 of 393 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45; not a quiet morning: 167 |
| Steamboat | 2020-21 | 95 (46) [95 (46)] | 22 (17) [21 (17)] | 9 (8) [9 (8)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no value: 4; not a quiet morning: 33; not a quiet morning (unknown): 1 |
| Steamboat | 2021-22 | 109 (53) [109 (53)] | 16 (15) [16 (15)] | 10 (10) [9 (9)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; no value: 8; not a quiet morning: 28 |
| Steamboat | 2022-23 | 96 (57) [96 (57)] | 24 (21) [23 (20)] | 13 (13) [10 (10)] | 0 of 96 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet morning: 48 |
| Steamboat | 2023-24 | 116 (50) [116 (50)] | 17 (15) [16 (14)] | 10 (10) [10 (10)] | 0 of 116 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet morning: 30 |
| Steamboat | 2024-25 | 117 (53) [117 (51)] | 30 (21) [29 (21)] | 12 (10) [12 (10)] | 0 of 117 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet morning: 28 |
| Steamboat | 2025-26 | 112 (51) [112 (51)] | 13 (12) [13 (12)] | 6 (6) [7 (7)] | 0 of 112 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14; not a quiet morning: 25 |
| Steamboat | **2022-23 to 2025-26** | 441 (211) [441 (209)] | 84 (69) [81 (67)] | 41 (39) [39 (37)] | 0 of 441 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33; not a quiet morning: 131 |
| Arapahoe Basin | 2020-21 | 99 (51) [99 (51)] | 10 (9) [10 (9)] | 1 (1) [0 (0)] | 1 of 100 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 7; not a quiet morning: 25; not a quiet morning (unknown): 1 |
| Arapahoe Basin | 2021-22 | 120 (59) [120 (59)] | 11 (11) [10 (10)] | 2 (2) [1 (1)] | 0 of 120 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2; no value: 2; not a quiet morning: 27 |
| Arapahoe Basin | 2022-23 | 104 (62) [104 (62)] | 14 (12) [12 (10)] | 2 (2) [2 (2)] | 0 of 104 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21; not a quiet morning: 26 |
| Arapahoe Basin | 2023-24 | 95 (56) [95 (54)] | 11 (10) [9 (8)] | 4 (4) [4 (4)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36; not a quiet morning: 21 |
| Arapahoe Basin | 2024-25 | 118 (62) [118 (62)] | 12 (11) [9 (9)] | 4 (4) [4 (4)] | 0 of 118 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet morning: 30 |
| Arapahoe Basin | 2025-26 | 127 (60) [127 (58)] | 13 (12) [12 (11)] | 4 (4) [3 (3)] | 0 of 127 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 23 |
| Arapahoe Basin | **2022-23 to 2025-26** | 444 (240) [444 (236)] | 50 (45) [42 (38)] | 14 (14) [13 (13)] | 0 of 444 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61; not a quiet morning: 100 |
| Copper Mountain | 2020-21 | 90 (48) [90 (48)] | 7 (7) [7 (7)] | 1 (1) [0 (0)] | 1 of 91 (1%) | clock-change morning (23 h or 25 h): 1; no N: no 06z run stored: 1; no value: 22; not a quiet morning: 20; not a quiet morning (unknown): 1 |
| Copper Mountain | 2021-22 | 107 (58) [107 (58)] | 7 (7) [6 (6)] | 1 (1) [1 (1)] | 0 of 107 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; no value: 15; not a quiet morning: 28 |
| Copper Mountain | 2022-23 | 109 (62) [109 (62)] | 12 (12) [12 (12)] | 2 (2) [2 (2)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet morning: 35 |
| Copper Mountain | 2023-24 | 128 (50) [128 (50)] | 17 (12) [17 (12)] | 6 (6) [6 (6)] | 0 of 128 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 23 |
| Copper Mountain | 2024-25 | 121 (57) [121 (57)] | 13 (12) [12 (11)] | 7 (7) [7 (7)] | 0 of 121 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 30 |
| Copper Mountain | 2025-26 | 128 (62) [128 (60)] | 8 (7) [8 (7)] | 3 (3) [3 (3)] | 0 of 128 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 23 |
| Copper Mountain | **2022-23 to 2025-26** | 486 (231) [486 (229)] | 50 (43) [49 (42)] | 18 (18) [18 (18)] | 0 of 486 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8; not a quiet morning: 111 |
| Pool: Colorado | 2020-21 | 284 (43) [284 (43)] | 39 (20) [38 (20)] | 11 (9) [9 (8)] | 2 of 286 (1%) | clock-change morning (23 h or 25 h): 3; no H: run before the first HRRR v4 run (not pulled): 2; no N: no 06z run stored: 2; no value: 33; not a quiet morning: 78; not a quiet morning (unknown): 3 |
| Pool: Colorado | 2021-22 | 336 (61) [336 (61)] | 34 (22) [32 (22)] | 13 (11) [11 (9)] | 0 of 336 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; no value: 25; not a quiet morning: 83 |
| Pool: Colorado | 2022-23 | 309 (64) [309 (64)] | 50 (24) [47 (24)] | 17 (14) [14 (11)] | 0 of 309 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35; not a quiet morning: 109 |
| Pool: Colorado | 2023-24 | 339 (55) [339 (53)] | 45 (17) [42 (16)] | 20 (10) [20 (10)] | 0 of 339 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43; not a quiet morning: 74 |
| Pool: Colorado | 2024-25 | 356 (61) [356 (57)] | 55 (22) [50 (22)] | 23 (11) [23 (11)] | 0 of 356 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; not a quiet morning: 88 |
| Pool: Colorado | 2025-26 | 367 (62) [367 (58)] | 34 (16) [33 (16)] | 13 (7) [13 (8)] | 0 of 367 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15; not a quiet morning: 71 |
| Pool: Colorado | **2022-23 to 2025-26** | 1371 (242) [1371 (232)] | 184 (79) [172 (78)] | 73 (42) [70 (40)] | 0 of 1371 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102; not a quiet morning: 342 |
| Grand Targhee | 2020-21 | 94 (54) [94 (54)] | 17 (15) [17 (15)] | 7 (7) [7 (7)] | 1 of 95 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 5; not a quiet morning: 32; not a quiet morning (unknown): 1 |
| Grand Targhee | 2021-22 | 107 (49) [107 (49)] | 11 (11) [11 (11)] | 6 (6) [4 (4)] | 0 of 107 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; no value: 8; not a quiet morning: 29 |
| Grand Targhee | 2022-23 | 59 (41) [59 (41)] | 8 (8) [8 (8)] | 4 (4) [4 (4)] | 0 of 59 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57; not a quiet morning: 35 |
| Grand Targhee | 2023-24 | 67 (44) [67 (44)] | 8 (7) [8 (7)] | 1 (1) [1 (1)] | 0 of 67 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55; not a quiet morning: 30 |
| Grand Targhee | 2024-25 | 102 (48) [102 (47)] | 14 (13) [14 (13)] | 8 (8) [8 (8)] | 0 of 102 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet morning: 46 |
| Grand Targhee | 2025-26 | 112 (50) [112 (50)] | 10 (10) [9 (9)] | 5 (5) [3 (3)] | 0 of 112 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet morning: 33 |
| Grand Targhee | **2022-23 to 2025-26** | 340 (183) [340 (182)] | 40 (38) [39 (37)] | 18 (18) [16 (16)] | 0 of 340 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121; not a quiet morning: 144 |
| Aspen Snowmass | 2020-21 | 106 (54) | 9 (9) | 4 (4) | 1 of 107 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 4; not a quiet morning: 21; not a quiet morning (unknown): 1 |
| Aspen Snowmass | 2021-22 | 111 (47) | 5 (5) | 3 (3) | 0 of 111 (0%) | clock-change morning (23 h or 25 h): 1; no value: 7; not a quiet morning: 33 |
| Aspen Snowmass | 2022-23 | 106 (57) | 13 (12) | 6 (6) | 0 of 106 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; not a quiet morning: 40 |
| Aspen Snowmass | 2023-24 | 106 (47) | 12 (10) | 2 (2) | 0 of 106 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12; not a quiet morning: 34 |
| Aspen Snowmass | 2024-25 | 121 (51) | 11 (11) | 3 (3) | 0 of 121 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet morning: 23 |
| Aspen Snowmass | 2025-26 | 122 (44) | 9 (9) | 4 (4) | 0 of 122 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet morning: 18 |
| Aspen Snowmass | **2022-23 to 2025-26** | 455 (199) | 45 (42) | 15 (15) | 0 of 455 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35; not a quiet morning: 115 |
| Winter Park | 2020-21 | 114 (47) [114 (47)] | 13 (8) [10 (8)] | 3 (3) [2 (2)] | 1 of 115 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; not a quiet morning: 17; not a quiet morning (unknown): 1 |
| Winter Park | 2021-22 | 122 (54) [122 (54)] | 12 (12) [10 (10)] | 1 (1) [1 (1)] | 0 of 122 (0%) | clock-change morning (23 h or 25 h): 1; no value: 1; not a quiet morning: 28 |
| Winter Park | 2022-23 | 121 (66) [121 (66)] | 12 (12) [10 (10)] | 1 (1) [0 (0)] | 0 of 121 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 29 |
| Winter Park | 2023-24 | 127 (53) [127 (53)] | 12 (10) [11 (10)] | 4 (4) [4 (4)] | 0 of 127 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet morning: 24 |
| Winter Park | 2024-25 | 132 (53) [132 (53)] | 18 (14) [15 (12)] | 6 (6) [6 (6)] | 0 of 132 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 19 |
| Winter Park | 2025-26 | 133 (54) [133 (54)] | 12 (11) [12 (11)] | 2 (2) [2 (2)] | 0 of 133 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet morning: 18 |
| Winter Park | **2022-23 to 2025-26** | 513 (226) [513 (226)] | 54 (47) [48 (43)] | 13 (13) [12 (12)] | 0 of 513 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2; not a quiet morning: 90 |

### W2, eve: all mornings (a description: the report's first 6 or 7 h are in neither forecast)

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2020-21 | 134 (48) [134 (48)] | 24 (14) [24 (14)] | 16 (11) [15 (11)] | 1 of 135 (1%) | no N: no 06z run stored: 1 |
| Alta-Collins (stake) snow | 2021-22 | 151 (43) [151 (43)] | 31 (12) [31 (12)] | 20 (9) [20 (9)] | 0 of 151 (0%) | no observation: 1 |
| Alta-Collins (stake) snow | 2022-23 | 152 (47) [152 (47)] | 46 (16) [45 (16)] | 35 (15) [34 (15)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2023-24 | 153 (43) [153 (43)] | 44 (18) [43 (18)] | 31 (15) [29 (15)] | 0 of 153 (0%) | none |
| Alta-Collins (stake) snow | 2024-25 | 152 (42) [152 (42)] | 40 (18) [40 (18)] | 25 (14) [25 (14)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | 2025-26 | 152 (39) [152 (39)] | 29 (16) [29 (16)] | 18 (13) [18 (13)] | 0 of 152 (0%) | none |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 609 (171) [609 (171)] | 159 (68) [157 (68)] | 109 (57) [106 (57)] | 0 of 609 (0%) | none |
| Jackson Hole | 2020-21 | 126 (45) [126 (47)] | 33 (15) [33 (16)] | 14 (9) [11 (6)] | 1 of 127 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 6 |
| Jackson Hole | 2021-22 | 135 (41) [135 (41)] | 26 (11) [26 (11)] | 16 (8) [16 (8)] | 0 of 135 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; no value: 11 |
| Jackson Hole | 2022-23 | 136 (46) [136 (46)] | 37 (15) [32 (15)] | 23 (15) [19 (14)] | 0 of 136 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15 |
| Jackson Hole | 2023-24 | 143 (48) [143 (48)] | 28 (12) [23 (11)] | 14 (7) [14 (7)] | 0 of 143 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9 |
| Jackson Hole | 2024-25 | 141 (43) [141 (43)] | 34 (13) [34 (13)] | 23 (9) [20 (8)] | 0 of 141 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10 |
| Jackson Hole | 2025-26 | 140 (40) [140 (40)] | 34 (14) [31 (13)] | 18 (8) [18 (9)] | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Jackson Hole | **2022-23 to 2025-26** | 560 (177) [560 (177)] | 133 (54) [120 (52)] | 78 (39) [71 (38)] | 0 of 560 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45 |
| Steamboat | 2020-21 | 128 (43) [128 (43)] | 38 (17) [36 (16)] | 19 (9) [19 (9)] | 1 of 129 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 4 |
| Steamboat | 2021-22 | 137 (45) [137 (45)] | 32 (14) [33 (15)] | 17 (8) [16 (8)] | 0 of 137 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; no value: 8 |
| Steamboat | 2022-23 | 144 (54) [144 (54)] | 49 (23) [47 (23)] | 29 (18) [26 (16)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Steamboat | 2023-24 | 146 (43) [146 (43)] | 38 (18) [37 (18)] | 23 (14) [23 (14)] | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2024-25 | 145 (44) [145 (42)] | 45 (18) [43 (18)] | 19 (9) [19 (9)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Steamboat | 2025-26 | 137 (48) [137 (48)] | 29 (17) [29 (17)] | 13 (9) [14 (10)] | 0 of 137 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14 |
| Steamboat | **2022-23 to 2025-26** | 572 (189) [572 (187)] | 161 (76) [156 (76)] | 84 (50) [82 (49)] | 0 of 572 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33 |
| Arapahoe Basin | 2020-21 | 125 (50) [125 (50)] | 21 (14) [20 (14)] | 5 (4) [4 (3)] | 1 of 126 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 7 |
| Arapahoe Basin | 2021-22 | 147 (57) [147 (57)] | 23 (16) [22 (16)] | 6 (4) [5 (3)] | 0 of 147 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2; no value: 2 |
| Arapahoe Basin | 2022-23 | 130 (63) [130 (63)] | 24 (16) [21 (14)] | 3 (3) [3 (3)] | 0 of 130 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21 |
| Arapahoe Basin | 2023-24 | 116 (57) [116 (55)] | 21 (15) [18 (13)] | 8 (7) [6 (6)] | 0 of 116 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36 |
| Arapahoe Basin | 2024-25 | 148 (55) [148 (55)] | 23 (11) [20 (11)] | 9 (8) [7 (7)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Arapahoe Basin | 2025-26 | 150 (58) [150 (56)] | 24 (16) [22 (16)] | 7 (6) [5 (4)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Arapahoe Basin | **2022-23 to 2025-26** | 544 (233) [544 (229)] | 92 (58) [81 (54)] | 27 (24) [21 (20)] | 0 of 544 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61 |
| Copper Mountain | 2020-21 | 111 (50) [111 (50)] | 12 (8) [12 (8)] | 3 (3) [1 (1)] | 1 of 112 (1%) | clock-change morning (23 h or 25 h): 1; no N: no 06z run stored: 1; no value: 22 |
| Copper Mountain | 2021-22 | 135 (55) [135 (55)] | 23 (11) [22 (12)] | 6 (3) [5 (3)] | 0 of 135 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; no value: 15 |
| Copper Mountain | 2022-23 | 144 (63) [144 (65)] | 25 (18) [26 (18)] | 4 (4) [4 (4)] | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Copper Mountain | 2023-24 | 151 (46) [151 (46)] | 31 (14) [30 (14)] | 8 (7) [8 (7)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Copper Mountain | 2024-25 | 151 (51) [151 (51)] | 23 (12) [22 (12)] | 13 (9) [12 (9)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | 2025-26 | 151 (58) [151 (56)] | 17 (11) [17 (11)] | 7 (6) [7 (6)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Copper Mountain | **2022-23 to 2025-26** | 597 (218) [597 (218)] | 96 (55) [95 (55)] | 32 (26) [31 (26)] | 0 of 597 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8 |
| Pool: Colorado | 2020-21 | 364 (36) [364 (36)] | 71 (16) [68 (16)] | 27 (8) [24 (8)] | 3 of 367 (1%) | clock-change morning (23 h or 25 h): 3; no H: run before the first HRRR v4 run (not pulled): 2; no N: no 06z run stored: 3; no value: 33 |
| Pool: Colorado | 2021-22 | 419 (45) [419 (45)] | 78 (19) [77 (19)] | 29 (9) [26 (8)] | 0 of 419 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; no value: 25 |
| Pool: Colorado | 2022-23 | 418 (54) [418 (54)] | 98 (23) [94 (23)] | 36 (18) [33 (16)] | 0 of 418 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35 |
| Pool: Colorado | 2023-24 | 413 (47) [413 (45)] | 90 (16) [85 (16)] | 39 (14) [37 (14)] | 0 of 413 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43 |
| Pool: Colorado | 2024-25 | 444 (49) [444 (45)] | 91 (18) [85 (18)] | 41 (9) [38 (9)] | 0 of 444 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9 |
| Pool: Colorado | 2025-26 | 438 (52) [438 (48)] | 70 (16) [68 (16)] | 27 (12) [26 (11)] | 0 of 438 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15 |
| Pool: Colorado | **2022-23 to 2025-26** | 1713 (202) [1713 (192)] | 349 (73) [332 (73)] | 143 (53) [134 (50)] | 0 of 1713 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102 |
| Grand Targhee | 2020-21 | 127 (45) [127 (45)] | 35 (14) [35 (14)] | 18 (11) [17 (11)] | 1 of 128 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 5 |
| Grand Targhee | 2021-22 | 136 (48) [136 (48)] | 28 (14) [27 (14)] | 17 (10) [12 (7)] | 0 of 136 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; no value: 8 |
| Grand Targhee | 2022-23 | 94 (52) [94 (52)] | 24 (17) [24 (17)] | 11 (9) [10 (9)] | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57 |
| Grand Targhee | 2023-24 | 97 (42) [97 (42)] | 23 (14) [24 (14)] | 10 (7) [10 (7)] | 0 of 97 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55 |
| Grand Targhee | 2024-25 | 148 (40) [148 (40)] | 36 (12) [34 (12)] | 22 (9) [21 (9)] | 0 of 148 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3 |
| Grand Targhee | 2025-26 | 145 (45) [145 (45)] | 30 (13) [28 (12)] | 15 (9) [13 (9)] | 0 of 145 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6 |
| Grand Targhee | **2022-23 to 2025-26** | 484 (179) [484 (179)] | 113 (56) [110 (55)] | 58 (34) [54 (34)] | 0 of 484 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121 |
| Aspen Snowmass | 2020-21 | 128 (55) | 18 (14) | 7 (7) | 1 of 129 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 4 |
| Aspen Snowmass | 2021-22 | 144 (48) | 24 (13) | 12 (6) | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; no value: 7 |
| Aspen Snowmass | 2022-23 | 146 (49) | 37 (17) | 17 (12) | 0 of 146 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5 |
| Aspen Snowmass | 2023-24 | 140 (40) | 28 (14) | 7 (6) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12 |
| Aspen Snowmass | 2024-25 | 144 (48) | 20 (12) | 7 (4) | 0 of 144 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7 |
| Aspen Snowmass | 2025-26 | 140 (43) | 19 (13) | 8 (7) | 0 of 140 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11 |
| Aspen Snowmass | **2022-23 to 2025-26** | 570 (180) | 104 (56) | 39 (29) | 0 of 570 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35 |
| Winter Park | 2020-21 | 132 (46) [132 (46)] | 21 (11) [17 (11)] | 6 (5) [4 (4)] | 1 of 133 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1 |
| Winter Park | 2021-22 | 150 (51) [150 (51)] | 22 (15) [17 (13)] | 6 (6) [5 (5)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; no value: 1 |
| Winter Park | 2022-23 | 150 (60) [150 (60)] | 19 (16) [16 (14)] | 3 (3) [1 (1)] | 0 of 150 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2023-24 | 151 (49) [151 (49)] | 25 (16) [23 (16)] | 9 (7) [8 (7)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1 |
| Winter Park | 2024-25 | 151 (49) [151 (49)] | 25 (14) [22 (13)] | 9 (6) [7 (6)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | 2025-26 | 151 (54) [151 (54)] | 20 (14) [17 (12)] | 4 (4) [4 (4)] | 0 of 151 (0%) | clock-change morning (23 h or 25 h): 1 |
| Winter Park | **2022-23 to 2025-26** | 603 (212) [603 (212)] | 89 (60) [78 (55)] | 25 (20) [20 (18)] | 0 of 603 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2 |

### W3, overnight (00Z to the report; N 18 h older than H): quiet days (a description, never a reading)

Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.

| series | season | all days | either says 3"+ | either says 6"+ | N gaps of H's rows | out, by first reason |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) snow | 2020-21 | 96 (47) [96 (47)] | 7 (7) [7 (7)] | 1 (1) [1 (1)] | 0 of 96 (0%) | not a quiet day: 38; not a quiet day (unknown): 1 |
| Alta-Collins (stake) snow | 2021-22 | 112 (39) [112 (38)] | 7 (7) [7 (7)] | 5 (5) [5 (5)] | 0 of 112 (0%) | no observation: 1; not a quiet day: 39 |
| Alta-Collins (stake) snow | 2022-23 | 88 (44) [88 (44)] | 6 (6) [6 (6)] | 4 (4) [4 (4)] | 0 of 88 (0%) | not a quiet day: 64 |
| Alta-Collins (stake) snow | 2023-24 | 101 (40) [101 (40)] | 6 (6) [6 (6)] | 2 (2) [2 (2)] | 0 of 101 (0%) | not a quiet day: 52 |
| Alta-Collins (stake) snow | 2024-25 | 105 (44) [105 (44)] | 12 (12) [12 (12)] | 7 (7) [7 (7)] | 0 of 105 (0%) | not a quiet day: 47 |
| Alta-Collins (stake) snow | 2025-26 | 123 (37) [123 (37)] | 10 (10) [10 (10)] | 5 (5) [5 (5)] | 0 of 123 (0%) | not a quiet day: 29 |
| Alta-Collins (stake) snow | **2022-23 to 2025-26** | 417 (165) [417 (165)] | 34 (34) [34 (34)] | 18 (18) [18 (18)] | 0 of 417 (0%) | not a quiet day: 192 |
| Jackson Hole | 2020-21 | 84 (42) [84 (42)] | 5 (5) [5 (5)] | 0 (0) [0 (0)] | 0 of 84 (0%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no value: 6; not a quiet day: 42; not a quiet day (unknown): 1 |
| Jackson Hole | 2021-22 | 92 (34) [92 (34)] | 4 (4) [4 (4)] | 2 (2) [2 (2)] | 0 of 92 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; no value: 11; not a quiet day: 43 |
| Jackson Hole | 2022-23 | 68 (40) [68 (40)] | 2 (2) [2 (2)] | 1 (1) [1 (1)] | 0 of 68 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 15; not a quiet day: 68 |
| Jackson Hole | 2023-24 | 95 (49) [95 (49)] | 4 (4) [4 (4)] | 1 (1) [0 (0)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 9; not a quiet day: 48 |
| Jackson Hole | 2024-25 | 86 (44) [86 (44)] | 7 (7) [6 (6)] | 2 (2) [2 (2)] | 0 of 86 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 10; not a quiet day: 55 |
| Jackson Hole | 2025-26 | 95 (39) [95 (39)] | 2 (2) [2 (2)] | 0 (0) [0 (0)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet day: 45 |
| Jackson Hole | **2022-23 to 2025-26** | 344 (172) [344 (172)] | 15 (15) [14 (14)] | 4 (4) [3 (3)] | 0 of 344 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 45; not a quiet day: 216 |
| Steamboat | 2020-21 | 85 (46) [85 (46)] | 13 (12) [13 (12)] | 4 (4) [4 (4)] | 0 of 85 (0%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no value: 4; not a quiet day: 43; not a quiet day (unknown): 1 |
| Steamboat | 2021-22 | 103 (48) [103 (48)] | 11 (11) [11 (11)] | 5 (5) [5 (5)] | 0 of 103 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; no value: 8; not a quiet day: 34 |
| Steamboat | 2022-23 | 76 (48) [76 (48)] | 8 (7) [8 (7)] | 2 (2) [2 (2)] | 0 of 76 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet day: 68 |
| Steamboat | 2023-24 | 103 (49) [103 (49)] | 8 (8) [8 (8)] | 5 (5) [5 (5)] | 0 of 103 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet day: 43 |
| Steamboat | 2024-25 | 99 (42) [99 (42)] | 14 (12) [14 (12)] | 6 (5) [5 (4)] | 0 of 99 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet day: 46 |
| Steamboat | 2025-26 | 109 (49) [109 (49)] | 11 (11) [11 (11)] | 4 (4) [5 (5)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 14; not a quiet day: 28 |
| Steamboat | **2022-23 to 2025-26** | 387 (188) [387 (188)] | 41 (38) [41 (38)] | 17 (16) [17 (16)] | 0 of 387 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 33; not a quiet day: 185 |
| Arapahoe Basin | 2020-21 | 85 (48) [85 (48)] | 5 (5) [4 (4)] | 0 (0) [0 (0)] | 1 of 86 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 7; not a quiet day: 39; not a quiet day (unknown): 1 |
| Arapahoe Basin | 2021-22 | 111 (51) [111 (51)] | 5 (5) [5 (5)] | 0 (0) [0 (0)] | 0 of 111 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 2; no value: 2; not a quiet day: 36 |
| Arapahoe Basin | 2022-23 | 82 (52) [82 (52)] | 5 (4) [4 (3)] | 2 (2) [1 (1)] | 0 of 82 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 21; not a quiet day: 48 |
| Arapahoe Basin | 2023-24 | 83 (51) [83 (51)] | 3 (3) [2 (2)] | 1 (1) [1 (1)] | 0 of 83 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 36; not a quiet day: 33 |
| Arapahoe Basin | 2024-25 | 104 (50) [104 (50)] | 5 (5) [5 (5)] | 1 (1) [1 (1)] | 0 of 104 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet day: 44 |
| Arapahoe Basin | 2025-26 | 115 (55) [115 (55)] | 5 (5) [4 (4)] | 1 (1) [1 (1)] | 0 of 115 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 35 |
| Arapahoe Basin | **2022-23 to 2025-26** | 384 (208) [384 (208)] | 18 (17) [15 (14)] | 5 (5) [4 (4)] | 0 of 384 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 61; not a quiet day: 160 |
| Copper Mountain | 2020-21 | 75 (46) [75 (46)] | 3 (2) [3 (2)] | 0 (0) [0 (0)] | 1 of 76 (1%) | clock-change morning (23 h or 25 h): 1; no N: no 06z run stored: 1; no value: 22; not a quiet day: 35; not a quiet day (unknown): 1 |
| Copper Mountain | 2021-22 | 101 (53) [101 (53)] | 4 (4) [4 (4)] | 0 (0) [0 (0)] | 0 of 101 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; no value: 15; not a quiet day: 34 |
| Copper Mountain | 2022-23 | 89 (49) [89 (49)] | 3 (3) [3 (3)] | 1 (1) [1 (1)] | 0 of 89 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet day: 55 |
| Copper Mountain | 2023-24 | 113 (53) [113 (52)] | 6 (6) [6 (6)] | 1 (1) [1 (1)] | 0 of 113 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 38 |
| Copper Mountain | 2024-25 | 109 (49) [109 (49)] | 6 (6) [5 (5)] | 1 (1) [1 (1)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 42 |
| Copper Mountain | 2025-26 | 117 (54) [117 (54)] | 4 (4) [4 (4)] | 0 (0) [0 (0)] | 0 of 117 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 34 |
| Copper Mountain | **2022-23 to 2025-26** | 428 (205) [428 (204)] | 19 (19) [18 (18)] | 3 (3) [3 (3)] | 0 of 428 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 8; not a quiet day: 169 |
| Pool: Colorado | 2020-21 | 245 (51) [245 (51)] | 21 (14) [20 (14)] | 4 (4) [4 (4)] | 2 of 247 (1%) | clock-change morning (23 h or 25 h): 3; no H: run before the first HRRR v4 run (not pulled): 2; no N: no 06z run stored: 2; no value: 33; not a quiet day: 117; not a quiet day (unknown): 3 |
| Pool: Colorado | 2021-22 | 315 (61) [315 (61)] | 20 (14) [20 (14)] | 5 (5) [5 (5)] | 0 of 315 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; no value: 25; not a quiet day: 104 |
| Pool: Colorado | 2022-23 | 247 (62) [247 (62)] | 16 (9) [15 (8)] | 5 (5) [4 (4)] | 0 of 247 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 35; not a quiet day: 171 |
| Pool: Colorado | 2023-24 | 299 (54) [299 (54)] | 17 (10) [16 (10)] | 7 (5) [7 (5)] | 0 of 299 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 43; not a quiet day: 114 |
| Pool: Colorado | 2024-25 | 312 (52) [312 (52)] | 25 (14) [24 (14)] | 8 (6) [7 (5)] | 0 of 312 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 9; not a quiet day: 132 |
| Pool: Colorado | 2025-26 | 341 (61) [341 (61)] | 20 (13) [19 (13)] | 5 (4) [6 (5)] | 0 of 341 (0%) | clock-change morning (23 h or 25 h): 3; estimated: 15; not a quiet day: 97 |
| Pool: Colorado | **2022-23 to 2025-26** | 1199 (229) [1199 (229)] | 78 (46) [74 (45)] | 25 (20) [24 (19)] | 0 of 1199 (0%) | clock-change morning (23 h or 25 h): 12; estimated: 102; not a quiet day: 514 |
| Grand Targhee | 2020-21 | 85 (48) [85 (48)] | 9 (9) [9 (9)] | 3 (3) [3 (3)] | 0 of 85 (0%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no value: 5; not a quiet day: 42; not a quiet day (unknown): 1 |
| Grand Targhee | 2021-22 | 95 (40) [95 (40)] | 6 (6) [6 (6)] | 1 (1) [0 (0)] | 0 of 95 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; no value: 8; not a quiet day: 41 |
| Grand Targhee | 2022-23 | 52 (36) [52 (36)] | 3 (3) [3 (3)] | 1 (1) [1 (1)] | 0 of 52 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 57; not a quiet day: 42 |
| Grand Targhee | 2023-24 | 57 (39) [57 (39)] | 3 (3) [3 (3)] | 0 (0) [0 (0)] | 0 of 57 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 55; not a quiet day: 40 |
| Grand Targhee | 2024-25 | 93 (40) [93 (40)] | 8 (7) [6 (6)] | 3 (3) [3 (3)] | 0 of 93 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 3; not a quiet day: 55 |
| Grand Targhee | 2025-26 | 101 (40) [101 (41)] | 3 (3) [3 (3)] | 0 (0) [0 (0)] | 0 of 101 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 6; not a quiet day: 44 |
| Grand Targhee | **2022-23 to 2025-26** | 303 (155) [303 (156)] | 17 (16) [15 (15)] | 4 (4) [4 (4)] | 0 of 303 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 121; not a quiet day: 181 |
| Aspen Snowmass | 2020-21 | 96 (49) | 7 (6) | 1 (1) | 1 of 97 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; no value: 4; not a quiet day: 31; not a quiet day (unknown): 1 |
| Aspen Snowmass | 2021-22 | 105 (44) | 4 (4) | 4 (4) | 0 of 105 (0%) | clock-change morning (23 h or 25 h): 1; no value: 7; not a quiet day: 39 |
| Aspen Snowmass | 2022-23 | 94 (54) | 7 (7) | 3 (3) | 0 of 94 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 5; not a quiet day: 52 |
| Aspen Snowmass | 2023-24 | 98 (43) | 7 (7) | 1 (1) | 0 of 98 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 12; not a quiet day: 42 |
| Aspen Snowmass | 2024-25 | 108 (47) | 6 (5) | 2 (2) | 0 of 108 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 7; not a quiet day: 36 |
| Aspen Snowmass | 2025-26 | 114 (38) | 3 (3) | 1 (1) | 0 of 114 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 11; not a quiet day: 26 |
| Aspen Snowmass | **2022-23 to 2025-26** | 414 (182) | 23 (22) | 7 (7) | 0 of 414 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 35; not a quiet day: 156 |
| Winter Park | 2020-21 | 97 (46) [97 (46)] | 3 (3) [2 (2)] | 0 (0) [0 (0)] | 1 of 98 (1%) | clock-change morning (23 h or 25 h): 1; no H: run before the first HRRR v4 run (not pulled): 1; no N: no 06z run stored: 1; not a quiet day: 34; not a quiet day (unknown): 1 |
| Winter Park | 2021-22 | 109 (48) [109 (47)] | 4 (4) [4 (4)] | 0 (0) [0 (0)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; no value: 1; not a quiet day: 41 |
| Winter Park | 2022-23 | 101 (59) [101 (59)] | 5 (5) [6 (6)] | 2 (2) [2 (2)] | 0 of 101 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 49 |
| Winter Park | 2023-24 | 113 (48) [113 (49)] | 4 (4) [4 (4)] | 1 (1) [1 (1)] | 0 of 113 (0%) | clock-change morning (23 h or 25 h): 1; estimated: 1; not a quiet day: 38 |
| Winter Park | 2024-25 | 109 (51) [109 (51)] | 5 (5) [4 (4)] | 2 (2) [1 (1)] | 0 of 109 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 42 |
| Winter Park | 2025-26 | 124 (51) [124 (51)] | 6 (6) [6 (6)] | 0 (0) [0 (0)] | 0 of 124 (0%) | clock-change morning (23 h or 25 h): 1; not a quiet day: 27 |
| Winter Park | **2022-23 to 2025-26** | 447 (209) [447 (210)] | 20 (20) [20 (20)] | 5 (5) [4 (4)] | 0 of 447 (0%) | clock-change morning (23 h or 25 h): 4; estimated: 2; not a quiet day: 156 |

### Bounds

W1 no more rows than section 6's first24 table (series, season, cell); W2-quiet no more than section 6's quiet pairs (Alta-Collins (stake) snow 693, Jackson Hole 595, Pool: Colorado 1,993); N missing on under 15% of H's rows per season.

All inside.

### Reading cells that cannot reach 20 non-tied blocks (under 20 blocks in all, 2022-23 to 2025-26, at either cell)

- W2-quiet, Jackson Hole, either says 6"+ (both pairs)
- W2-quiet, Arapahoe Basin, either says 6"+ (both pairs)
- W2-quiet, Copper Mountain, either says 6"+ (both pairs)

Reading cells: 48 (6 of them on this list).
