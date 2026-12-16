# Short-range scorer coverage (counts only)

Site-days of the population (ski days Nov 15 to Apr 15 from 2020-12-02; resorts by report morning) scored per series, cell and window, and those left out by their first reason (order: clock-change morning, the observation's reason, the forecast's). No forecast or observed value is used here except to draw the storm blocks, whose counts are printed without who was closer.

## Cells (rebuilt from the points files)

| point | H, m (source) | cell (dj, di) | km | terrain, m | nearest cell terrain, m |
|---|---|---|---|---|---|
| CLN-STAKE | 2,945 (stated, 9,662 ft (alta)) | 0, 1 | 2.0 | 2,929 | 2,825 |
| R-ALTA | 2,945 (stated, 9,662 ft (alta)) | 0, 1 | 2.0 | 2,929 | 2,825 |
| R-SNOWBIRD | 2,999 (stated, 9,840 ft (snowbird)) | 0, 0 | 0.9 | 3,044 | 3,044 |
| R-JACKSON | 2,920 (stated, 9,580 ft (jacksonhole-rendezvous-bowl)) | 0, -1 | 3.3 | 2,891 | 2,719 |
| R-TARGHEE | 2,682 (stated, 8,800 ft (grandtarghee)) | -1, 1 | 2.7 | 2,653 | 2,513 |
| R-STEAMBOAT | 3,225 (stated, 10,580 ft (steamboat-summit)) | 0, 1 | 3.9 | 3,043 | 2,974 |
| R-SNOWMASS-PLUME | 3,234 (stated, 10,610 ft (snowmass)) | 0, 0 | 0.0 | 3,290 | 3,290 |
| R-WINTERPARK | 3,149 (point) | -1, 0 | 2.0 | 3,196 | 2,934 |
| R-ABASIN | 3,696 (point) | 0, 1 | 2.0 | 3,718 | 3,431 |
| R-COPPER | 3,434 (point) | 0, -1 | 1.8 | 3,418 | 3,332 |
| R-HIGHLANDS | 3,222 (point) | -1, 0 | 3.0 | 3,335 | 2,937 |

RRFS terrain at the same cells:

| point | HRRR cell (dj, di) | HRRR terrain, m | RRFS retro-2024 terrain, m | RRFS ops-2026-27 terrain, m |
|---|---|---|---|---|
| CLN-STAKE | 0, 1 | 2,929 | 2,902 | 2,902 |
| R-ALTA | 0, 1 | 2,929 | 2,902 | 2,902 |
| R-SNOWBIRD | 0, 0 | 3,044 | 2,894 | 2,894 |
| R-JACKSON | 0, -1 | 2,891 | 2,707 | 2,707 |
| R-TARGHEE | -1, 1 | 2,653 | 2,668 | 2,668 |
| R-STEAMBOAT | 0, 1 | 3,043 | 3,058 | 3,058 |
| R-SNOWMASS-PLUME | 0, 0 | 3,290 | 3,351 | 3,351 |
| R-WINTERPARK | -1, 0 | 3,196 | 3,293 | 3,293 |
| R-ABASIN | 0, 1 | 3,718 | 3,577 | 3,577 |
| R-COPPER | 0, -1 | 3,418 | 3,382 | 3,382 |
| R-HIGHLANDS | -1, 0 | 3,335 | 3,102 | 3,102 |

## Steps and gauge corrections

| series | step (in) | gauge corrections left out |
|---|---|---|
| Atwater (Alta) (SNOTEL) | 0.1 | 2 |
| Snowbird (SNOTEL) | 0.1 | 2 |
| Phillips Bench (Teton Pass) (SNOTEL) | 0.1 | 2 |
| Grand Targhee (SNOTEL) | 0.1 | 2 |
| Tower (Buffalo Pass) (SNOTEL) | 0.1 | 3 |
| Berthoud Summit (SNOTEL) | 0.1 | 2 |
| Grizzly Peak (SNOTEL) | 0.1 | 2 |
| Loveland Basin (SNOTEL) | 0.1 | 2 |
| Copper Mountain (SNOTEL) | 0.1 | 2 |
| Castle Peak (SNOTEL) | 0.1 | 1 |
| Independence Pass (SNOTEL) | 0.1 | 2 |
| Alta-Collins (stake) water | 0.01 | – |
| Alta-Collins (stake) snow | 0.1 | – |
| Alta | 1.0 | – |
| Snowbird | 1.0 | – |
| Jackson Hole | 1.0 | – |
| Grand Targhee | 1.0 | – |
| Steamboat | 1.0 | – |
| Aspen Snowmass | 1.0 | – |
| Winter Park | 1.0 | – |
| Arapahoe Basin | 1.0 | – |
| Copper Mountain | 1.0 | – |
| Aspen Highlands | 1.0 | – |

## HRRR, six seasons

| series | cell | window | scored: before 2025-26 / 2025-26 | out, by first reason |
|---|---|---|---|---|
| Atwater (Alta) (SNOTEL) | scored | first24 | 457 / 152 | no observation: 287 |
| Atwater (Alta) (SNOTEL) | scored | short | 457 / 152 | no observation: 287 |
| Atwater (Alta) (SNOTEL) | scored | long | 457 / 152 | no observation: 287 |
| Snowbird (SNOTEL) | scored | first24 | 744 / 152 | none |
| Snowbird (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Snowbird (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | first24 | 744 / 152 | none |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Grand Targhee (SNOTEL) | scored | first24 | 744 / 94 | no observation: 58 |
| Grand Targhee (SNOTEL) | scored | short | 743 / 94 | no observation: 58; run before the first HRRR v4 run (not pulled): 1 |
| Grand Targhee (SNOTEL) | scored | long | 743 / 94 | no observation: 58; run before the first HRRR v4 run (not pulled): 1 |
| Tower (Buffalo Pass) (SNOTEL) | scored | first24 | 743 / 152 | gauge correction: 1 |
| Tower (Buffalo Pass) (SNOTEL) | scored | short | 742 / 152 | gauge correction: 1; run before the first HRRR v4 run (not pulled): 1 |
| Tower (Buffalo Pass) (SNOTEL) | scored | long | 742 / 152 | gauge correction: 1; run before the first HRRR v4 run (not pulled): 1 |
| Berthoud Summit (SNOTEL) | scored | first24 | 744 / 152 | none |
| Berthoud Summit (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Berthoud Summit (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Grizzly Peak (SNOTEL) | scored | first24 | 744 / 152 | none |
| Grizzly Peak (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Grizzly Peak (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Loveland Basin (SNOTEL) | scored | first24 | 744 / 152 | none |
| Loveland Basin (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Loveland Basin (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Copper Mountain (SNOTEL) | scored | first24 | 744 / 152 | none |
| Copper Mountain (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Copper Mountain (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Castle Peak (SNOTEL) | scored | first24 | 152 / 152 | no observation: 592 |
| Castle Peak (SNOTEL) | scored | short | 152 / 152 | no observation: 592 |
| Castle Peak (SNOTEL) | scored | long | 152 / 152 | no observation: 592 |
| Independence Pass (SNOTEL) | scored | first24 | 744 / 152 | none |
| Independence Pass (SNOTEL) | scored | short | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Independence Pass (SNOTEL) | scored | long | 743 / 152 | run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) water | scored | first24 | 743 / 152 | no observation: 1 |
| Alta-Collins (stake) water | scored | short | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) water | scored | long | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) water | scored | long f24-f47 | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) water | nearest | first24 | 743 / 152 | no observation: 1 |
| Alta-Collins (stake) water | nearest | short | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) water | nearest | long | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) water | nearest | long f24-f47 | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) snow | scored | first24 | 743 / 152 | no observation: 1 |
| Alta-Collins (stake) snow | scored | short | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) snow | scored | long | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) snow | scored | long f24-f47 | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) snow | nearest | first24 | 743 / 152 | no observation: 1 |
| Alta-Collins (stake) snow | nearest | short | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) snow | nearest | long | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta-Collins (stake) snow | nearest | long f24-f47 | 742 / 152 | no observation: 1; run before the first HRRR v4 run (not pulled): 1 |
| Alta | scored | first24 | 727 / 151 | Alta Feb 13-18 2021 (stakes/README.md): 6; estimated: 11; run before the first HRRR v4 run (not pulled): 1 |
| Alta | scored | short | 726 / 151 | Alta Feb 13-18 2021 (stakes/README.md): 6; estimated: 11; run before the first HRRR v4 run (not pulled): 2 |
| Alta | scored | long | 726 / 151 | Alta Feb 13-18 2021 (stakes/README.md): 6; estimated: 11; run before the first HRRR v4 run (not pulled): 2 |
| Alta | scored | long f24-f47 | 726 / 151 | Alta Feb 13-18 2021 (stakes/README.md): 6; estimated: 11; run before the first HRRR v4 run (not pulled): 2 |
| Snowbird | scored | first24 | 713 / 133 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 8; run before the first HRRR v4 run (not pulled): 1 |
| Snowbird | scored | short | 712 / 133 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 8; run before the first HRRR v4 run (not pulled): 2 |
| Snowbird | scored | long | 712 / 133 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 8; run before the first HRRR v4 run (not pulled): 2 |
| Snowbird | scored | long f24-f47 | 170 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 8; window not defined at this clock: 639 |
| Jackson Hole | scored | first24 | 682 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; run before the first HRRR v4 run (not pulled): 1 |
| Jackson Hole | scored | short | 681 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; run before the first HRRR v4 run (not pulled): 2 |
| Jackson Hole | scored | long | 681 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; run before the first HRRR v4 run (not pulled): 2 |
| Jackson Hole | scored | long f24-f47 | 154 / 35 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; window not defined at this clock: 634 |
| Jackson Hole | nearest | first24 | 682 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; run before the first HRRR v4 run (not pulled): 1 |
| Jackson Hole | nearest | short | 681 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; run before the first HRRR v4 run (not pulled): 2 |
| Jackson Hole | nearest | long | 681 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; run before the first HRRR v4 run (not pulled): 2 |
| Jackson Hole | nearest | long f24-f47 | 154 / 35 | clock-change morning (23 h or 25 h): 6; estimated: 50; no value: 17; window not defined at this clock: 634 |
| Grand Targhee | scored | first24 | 603 / 145 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; run before the first HRRR v4 run (not pulled): 1 |
| Grand Targhee | scored | short | 602 / 145 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; run before the first HRRR v4 run (not pulled): 2 |
| Grand Targhee | scored | long | 602 / 145 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; run before the first HRRR v4 run (not pulled): 2 |
| Grand Targhee | scored | long f24-f47 | 133 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; window not defined at this clock: 578 |
| Grand Targhee | nearest | first24 | 603 / 145 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; run before the first HRRR v4 run (not pulled): 1 |
| Grand Targhee | nearest | short | 602 / 145 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; run before the first HRRR v4 run (not pulled): 2 |
| Grand Targhee | nearest | long | 602 / 145 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; run before the first HRRR v4 run (not pulled): 2 |
| Grand Targhee | nearest | long f24-f47 | 133 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 128; no value: 13; window not defined at this clock: 578 |
| Steamboat | scored | first24 | 701 / 137 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; run before the first HRRR v4 run (not pulled): 1 |
| Steamboat | scored | short | 700 / 137 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; run before the first HRRR v4 run (not pulled): 2 |
| Steamboat | scored | long | 700 / 137 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; run before the first HRRR v4 run (not pulled): 2 |
| Steamboat | scored | long f24-f47 | 162 / 28 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; window not defined at this clock: 649 |
| Steamboat | nearest | first24 | 701 / 137 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; run before the first HRRR v4 run (not pulled): 1 |
| Steamboat | nearest | short | 700 / 137 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; run before the first HRRR v4 run (not pulled): 2 |
| Steamboat | nearest | long | 700 / 137 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; run before the first HRRR v4 run (not pulled): 2 |
| Steamboat | nearest | long f24-f47 | 162 / 28 | clock-change morning (23 h or 25 h): 6; estimated: 39; no value: 12; window not defined at this clock: 649 |
| Aspen Snowmass | scored | first24 | 703 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 11; run before the first HRRR v4 run (not pulled): 1 |
| Aspen Snowmass | scored | short | 702 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 11; run before the first HRRR v4 run (not pulled): 2 |
| Aspen Snowmass | scored | long | 702 / 140 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 11; run before the first HRRR v4 run (not pulled): 2 |
| Aspen Snowmass | scored | long f24-f47 | 168 / 29 | clock-change morning (23 h or 25 h): 6; estimated: 35; no value: 11; window not defined at this clock: 647 |
| Winter Park | scored | first24 | 735 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; run before the first HRRR v4 run (not pulled): 1 |
| Winter Park | scored | short | 734 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; run before the first HRRR v4 run (not pulled): 2 |
| Winter Park | scored | long | 734 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; run before the first HRRR v4 run (not pulled): 2 |
| Winter Park | scored | long f24-f47 | 172 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; window not defined at this clock: 677 |
| Winter Park | nearest | first24 | 735 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; run before the first HRRR v4 run (not pulled): 1 |
| Winter Park | nearest | short | 734 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; run before the first HRRR v4 run (not pulled): 2 |
| Winter Park | nearest | long | 734 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; run before the first HRRR v4 run (not pulled): 2 |
| Winter Park | nearest | long f24-f47 | 172 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 2; no value: 1; window not defined at this clock: 677 |
| Arapahoe Basin | scored | first24 | 667 / 150 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; run before the first HRRR v4 run (not pulled): 1 |
| Arapahoe Basin | scored | short | 666 / 150 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; run before the first HRRR v4 run (not pulled): 2 |
| Arapahoe Basin | scored | long | 666 / 150 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; run before the first HRRR v4 run (not pulled): 2 |
| Arapahoe Basin | scored | long f24-f47 | 150 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; window not defined at this clock: 630 |
| Arapahoe Basin | nearest | first24 | 667 / 150 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; run before the first HRRR v4 run (not pulled): 1 |
| Arapahoe Basin | nearest | short | 666 / 150 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; run before the first HRRR v4 run (not pulled): 2 |
| Arapahoe Basin | nearest | long | 666 / 150 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; run before the first HRRR v4 run (not pulled): 2 |
| Arapahoe Basin | nearest | long f24-f47 | 150 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 63; no value: 9; window not defined at this clock: 630 |
| Copper Mountain | scored | first24 | 693 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37 |
| Copper Mountain | scored | short | 692 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37; run before the first HRRR v4 run (not pulled): 1 |
| Copper Mountain | scored | long | 692 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37; run before the first HRRR v4 run (not pulled): 1 |
| Copper Mountain | scored | long f24-f47 | 169 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37; window not defined at this clock: 637 |
| Copper Mountain | nearest | first24 | 693 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37 |
| Copper Mountain | nearest | short | 692 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37; run before the first HRRR v4 run (not pulled): 1 |
| Copper Mountain | nearest | long | 692 / 151 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37; run before the first HRRR v4 run (not pulled): 1 |
| Copper Mountain | nearest | long f24-f47 | 169 / 38 | clock-change morning (23 h or 25 h): 6; estimated: 9; no value: 37; window not defined at this clock: 637 |
| Aspen Highlands | scored | first24 | 633 / 127 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40 |
| Aspen Highlands | scored | short | 633 / 127 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40 |
| Aspen Highlands | scored | long | 633 / 127 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40 |
| Aspen Highlands | scored | long f24-f47 | 142 / 22 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40; window not defined at this clock: 596 |
| Aspen Highlands | nearest | first24 | 633 / 127 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40 |
| Aspen Highlands | nearest | short | 633 / 127 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40 |
| Aspen Highlands | nearest | long | 633 / 127 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40 |
| Aspen Highlands | nearest | long f24-f47 | 142 / 22 | clock-change morning (23 h or 25 h): 6; estimated: 90; no value: 40; window not defined at this clock: 596 |

## Storm blocks per comparison (all-days pairs; before 2025-26 / 2025-26)

| comparison | pairs and blocks |
|---|---|
| (b) Atwater (Alta) (SNOTEL) | 609 pairs; 140 / 38 blocks |
| (b) Snowbird (SNOTEL) | 894 pairs; 244 / 35 blocks |
| (b) Phillips Bench (Teton Pass) (SNOTEL) | 894 pairs; 255 / 46 blocks |
| (b) Grand Targhee (SNOTEL) | 836 pairs; 251 / 35 blocks |
| (b) Tower (Buffalo Pass) (SNOTEL) | 893 pairs; 239 / 51 blocks |
| (b) Berthoud Summit (SNOTEL) | 894 pairs; 249 / 65 blocks |
| (b) Grizzly Peak (SNOTEL) | 894 pairs; 315 / 70 blocks |
| (b) Loveland Basin (SNOTEL) | 894 pairs; 285 / 61 blocks |
| (b) Copper Mountain (SNOTEL) | 894 pairs; 285 / 73 blocks |
| (b) Castle Peak (SNOTEL) | 304 pairs; 51 / 53 blocks |
| (b) Independence Pass (SNOTEL) | 894 pairs; 283 / 69 blocks |
| (b) Alta-Collins (stake) water | 893 pairs; 231 / 40 blocks |
| (e) Alta-Collins (stake) snow (rule's cell), together (24 h pairs 0, 23 h pairs 894) | 894 pairs; 225 / 44 blocks |
| (e) Alta-Collins (stake) snow (nearest cell), together (24 h pairs 0, 23 h pairs 894) | 894 pairs; 231 / 44 blocks |
| (e) Snowbird (rule's cell), together (24 h pairs 637, 23 h pairs 208) | 845 pairs; 207 / 32 blocks |
| (e) Jackson Hole (rule's cell), together (24 h pairs 632, 23 h pairs 189) | 821 pairs; 217 / 39 blocks |
| (e) Jackson Hole (nearest cell), together (24 h pairs 632, 23 h pairs 189) | 821 pairs; 221 / 40 blocks |
| (e) Grand Targhee (rule's cell), together (24 h pairs 576, 23 h pairs 171) | 747 pairs; 222 / 46 blocks |
| (e) Grand Targhee (nearest cell), together (24 h pairs 576, 23 h pairs 171) | 747 pairs; 222 / 47 blocks |
| (e) Steamboat (rule's cell), together (24 h pairs 647, 23 h pairs 190) | 837 pairs; 213 / 43 blocks |
| (e) Steamboat (nearest cell), together (24 h pairs 647, 23 h pairs 190) | 837 pairs; 217 / 45 blocks |
| (e) Aspen Snowmass (rule's cell), together (24 h pairs 645, 23 h pairs 197) | 842 pairs; 236 / 43 blocks |
| (e) Winter Park (rule's cell), together (24 h pairs 675, 23 h pairs 210) | 885 pairs; 256 / 54 blocks |
| (e) Winter Park (nearest cell), together (24 h pairs 675, 23 h pairs 210) | 885 pairs; 260 / 52 blocks |
| (e) Arapahoe Basin (rule's cell), together (24 h pairs 628, 23 h pairs 188) | 816 pairs; 275 / 54 blocks |
| (e) Arapahoe Basin (nearest cell), together (24 h pairs 628, 23 h pairs 188) | 816 pairs; 280 / 54 blocks |
| (e) Copper Mountain (rule's cell), together (24 h pairs 636, 23 h pairs 207) | 843 pairs; 266 / 60 blocks |
| (e) Copper Mountain (nearest cell), together (24 h pairs 636, 23 h pairs 207) | 843 pairs; 266 / 60 blocks |
| (e) Aspen Highlands (rule's cell), together (24 h pairs 596, 23 h pairs 164) | 760 pairs; 228 / 40 blocks |
| (e) Aspen Highlands (nearest cell), together (24 h pairs 596, 23 h pairs 164) | 760 pairs; 228 / 36 blocks |
| (e) Pool: Jackson (rule's cell), together (24 h pairs 632, 23 h pairs 189) | 821 pairs; 217 / 39 blocks |
| (e) Pool: Jackson (nearest cell), together (24 h pairs 632, 23 h pairs 189) | 821 pairs; 221 / 40 blocks |
| (e) Pool: Colorado (rule's cell), together (24 h pairs 1911, 23 h pairs 585) | 2496 pairs; 227 / 50 blocks |
| (e) Pool: Colorado (nearest cell), together (24 h pairs 1911, 23 h pairs 585) | 2496 pairs; 236 / 50 blocks |
| (e) Atwater (Alta) (SNOTEL) (water, the weaker test) | 609 pairs; 150 / 36 blocks |
| (e) Snowbird (SNOTEL) (water, the weaker test) | 895 pairs; 247 / 33 blocks |
| (e) Phillips Bench (Teton Pass) (SNOTEL) (water, the weaker test) | 895 pairs; 256 / 50 blocks |
| (e) Grand Targhee (SNOTEL) (water, the weaker test) | 837 pairs; 255 / 35 blocks |
| (e) Tower (Buffalo Pass) (SNOTEL) (water, the weaker test) | 894 pairs; 231 / 57 blocks |
| (e) Berthoud Summit (SNOTEL) (water, the weaker test) | 895 pairs; 249 / 67 blocks |
| (e) Grizzly Peak (SNOTEL) (water, the weaker test) | 895 pairs; 318 / 74 blocks |
| (e) Loveland Basin (SNOTEL) (water, the weaker test) | 895 pairs; 291 / 61 blocks |
| (e) Copper Mountain (SNOTEL) (water, the weaker test) | 895 pairs; 290 / 77 blocks |
| (e) Castle Peak (SNOTEL) (water, the weaker test) | 304 pairs; 57 / 53 blocks |
| (e) Independence Pass (SNOTEL) (water, the weaker test) | 895 pairs; 290 / 73 blocks |
| (e) Alta-Collins (stake) water (water, the weaker test) | 894 pairs; 229 / 38 blocks |

## RRFS: RRFS v1 retrospective, Jan 8 to Feb 8 2024 (beside HRRR and the Blend)

| series | cell | window | scored | out, by first reason |
|---|---|---|---|---|
| Atwater (Alta) (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Atwater (Alta) (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Atwater (Alta) (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Snowbird (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Snowbird (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Snowbird (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Grand Targhee (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Grand Targhee (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Grand Targhee (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Tower (Buffalo Pass) (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Tower (Buffalo Pass) (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Tower (Buffalo Pass) (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Berthoud Summit (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Berthoud Summit (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Berthoud Summit (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Grizzly Peak (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Grizzly Peak (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Grizzly Peak (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Loveland Basin (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Loveland Basin (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Loveland Basin (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Copper Mountain (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Copper Mountain (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Copper Mountain (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Castle Peak (SNOTEL) | scored | first24 | 0 | no observation: 34 |
| Castle Peak (SNOTEL) | scored | short | 0 | no observation: 34 |
| Castle Peak (SNOTEL) | scored | long | 0 | no observation: 34 |
| Independence Pass (SNOTEL) | scored | first24 | 32 | missing run total: 2 |
| Independence Pass (SNOTEL) | scored | short | 30 | missing run total: 4 |
| Independence Pass (SNOTEL) | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) water | scored | first24 | 32 | missing run total: 2 |
| Alta-Collins (stake) water | scored | short | 30 | missing run total: 4 |
| Alta-Collins (stake) water | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) water | scored | long f24-f47 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) water | nearest | first24 | 32 | missing run total: 2 |
| Alta-Collins (stake) water | nearest | short | 30 | missing run total: 4 |
| Alta-Collins (stake) water | nearest | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) water | nearest | long f24-f47 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) snow | scored | first24 | 32 | missing run total: 2 |
| Alta-Collins (stake) snow | scored | short | 30 | missing run total: 4 |
| Alta-Collins (stake) snow | scored | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) snow | scored | long f24-f47 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) snow | nearest | first24 | 32 | missing run total: 2 |
| Alta-Collins (stake) snow | nearest | short | 30 | missing run total: 4 |
| Alta-Collins (stake) snow | nearest | long | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta-Collins (stake) snow | nearest | long f24-f47 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Alta | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Alta | scored | long | 32 | run before the pull's first run: 2 |
| Alta | scored | long f24-f47 | 32 | run before the pull's first run: 2 |
| Snowbird | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Snowbird | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Snowbird | scored | long | 32 | run before the pull's first run: 2 |
| Jackson Hole | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Jackson Hole | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Jackson Hole | scored | long | 32 | run before the pull's first run: 2 |
| Jackson Hole | nearest | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Jackson Hole | nearest | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Jackson Hole | nearest | long | 32 | run before the pull's first run: 2 |
| Grand Targhee | scored | first24 | 20 | estimated: 12; missing run total: 1; run before the pull's first run: 1 |
| Grand Targhee | scored | short | 18 | estimated: 12; missing run total: 3; run before the pull's first run: 1 |
| Grand Targhee | scored | long | 20 | estimated: 12; run before the pull's first run: 2 |
| Grand Targhee | nearest | first24 | 20 | estimated: 12; missing run total: 1; run before the pull's first run: 1 |
| Grand Targhee | nearest | short | 18 | estimated: 12; missing run total: 3; run before the pull's first run: 1 |
| Grand Targhee | nearest | long | 20 | estimated: 12; run before the pull's first run: 2 |
| Steamboat | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Steamboat | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Steamboat | scored | long | 32 | run before the pull's first run: 2 |
| Steamboat | nearest | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Steamboat | nearest | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Steamboat | nearest | long | 32 | run before the pull's first run: 2 |
| Aspen Snowmass | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Aspen Snowmass | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Aspen Snowmass | scored | long | 32 | run before the pull's first run: 2 |
| Winter Park | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Winter Park | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Winter Park | scored | long | 32 | run before the pull's first run: 2 |
| Winter Park | nearest | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Winter Park | nearest | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Winter Park | nearest | long | 32 | run before the pull's first run: 2 |
| Arapahoe Basin | scored | first24 | 25 | estimated: 7; missing run total: 1; run before the pull's first run: 1 |
| Arapahoe Basin | scored | short | 24 | estimated: 7; missing run total: 2; run before the pull's first run: 1 |
| Arapahoe Basin | scored | long | 26 | estimated: 7; run before the pull's first run: 1 |
| Arapahoe Basin | nearest | first24 | 25 | estimated: 7; missing run total: 1; run before the pull's first run: 1 |
| Arapahoe Basin | nearest | short | 24 | estimated: 7; missing run total: 2; run before the pull's first run: 1 |
| Arapahoe Basin | nearest | long | 26 | estimated: 7; run before the pull's first run: 1 |
| Copper Mountain | scored | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Copper Mountain | scored | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Copper Mountain | scored | long | 32 | run before the pull's first run: 2 |
| Copper Mountain | nearest | first24 | 32 | missing run total: 1; run before the pull's first run: 1 |
| Copper Mountain | nearest | short | 30 | missing run total: 3; run before the pull's first run: 1 |
| Copper Mountain | nearest | long | 32 | run before the pull's first run: 2 |
| Aspen Highlands | scored | first24 | 31 | estimated: 1; missing run total: 1; run before the pull's first run: 1 |
| Aspen Highlands | scored | short | 29 | estimated: 1; missing run total: 3; run before the pull's first run: 1 |
| Aspen Highlands | scored | long | 31 | estimated: 1; run before the pull's first run: 2 |
| Aspen Highlands | nearest | first24 | 31 | estimated: 1; missing run total: 1; run before the pull's first run: 1 |
| Aspen Highlands | nearest | short | 29 | estimated: 1; missing run total: 3; run before the pull's first run: 1 |
| Aspen Highlands | nearest | long | 31 | estimated: 1; run before the pull's first run: 2 |

## RRFS: RRFS 2026-27 (NOAA's pre-launch parallel to Nov 2, operational from Nov 3 2026): unpaired until matching runs are pulled

| series | cell | window | scored | out, by first reason |
|---|---|---|---|---|
| Atwater (Alta) (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Atwater (Alta) (SNOTEL) | scored | short | 0 | no observation: 77 |
| Atwater (Alta) (SNOTEL) | scored | long | 0 | no observation: 77 |
| Snowbird (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Snowbird (SNOTEL) | scored | short | 0 | no observation: 77 |
| Snowbird (SNOTEL) | scored | long | 0 | no observation: 77 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | short | 0 | no observation: 77 |
| Phillips Bench (Teton Pass) (SNOTEL) | scored | long | 0 | no observation: 77 |
| Grand Targhee (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Grand Targhee (SNOTEL) | scored | short | 0 | no observation: 77 |
| Grand Targhee (SNOTEL) | scored | long | 0 | no observation: 77 |
| Tower (Buffalo Pass) (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Tower (Buffalo Pass) (SNOTEL) | scored | short | 0 | no observation: 77 |
| Tower (Buffalo Pass) (SNOTEL) | scored | long | 0 | no observation: 77 |
| Berthoud Summit (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Berthoud Summit (SNOTEL) | scored | short | 0 | no observation: 77 |
| Berthoud Summit (SNOTEL) | scored | long | 0 | no observation: 77 |
| Grizzly Peak (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Grizzly Peak (SNOTEL) | scored | short | 0 | no observation: 77 |
| Grizzly Peak (SNOTEL) | scored | long | 0 | no observation: 77 |
| Loveland Basin (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Loveland Basin (SNOTEL) | scored | short | 0 | no observation: 77 |
| Loveland Basin (SNOTEL) | scored | long | 0 | no observation: 77 |
| Copper Mountain (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Copper Mountain (SNOTEL) | scored | short | 0 | no observation: 77 |
| Copper Mountain (SNOTEL) | scored | long | 0 | no observation: 77 |
| Castle Peak (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Castle Peak (SNOTEL) | scored | short | 0 | no observation: 77 |
| Castle Peak (SNOTEL) | scored | long | 0 | no observation: 77 |
| Independence Pass (SNOTEL) | scored | first24 | 0 | no observation: 77 |
| Independence Pass (SNOTEL) | scored | short | 0 | no observation: 77 |
| Independence Pass (SNOTEL) | scored | long | 0 | no observation: 77 |
| Alta-Collins (stake) water | scored | first24 | 65 | no observation: 12 |
| Alta-Collins (stake) water | scored | short | 65 | no observation: 12 |
| Alta-Collins (stake) water | scored | long | 65 | no observation: 12 |
| Alta-Collins (stake) water | scored | long f24-f47 | 65 | no observation: 12 |
| Alta-Collins (stake) water | nearest | first24 | 65 | no observation: 12 |
| Alta-Collins (stake) water | nearest | short | 65 | no observation: 12 |
| Alta-Collins (stake) water | nearest | long | 65 | no observation: 12 |
| Alta-Collins (stake) water | nearest | long f24-f47 | 65 | no observation: 12 |
| Alta-Collins (stake) snow | scored | first24 | 65 | no observation: 12 |
| Alta-Collins (stake) snow | scored | short | 65 | no observation: 12 |
| Alta-Collins (stake) snow | scored | long | 65 | no observation: 12 |
| Alta-Collins (stake) snow | scored | long f24-f47 | 65 | no observation: 12 |
| Alta-Collins (stake) snow | nearest | first24 | 65 | no observation: 12 |
| Alta-Collins (stake) snow | nearest | short | 65 | no observation: 12 |
| Alta-Collins (stake) snow | nearest | long | 65 | no observation: 12 |
| Alta-Collins (stake) snow | nearest | long f24-f47 | 65 | no observation: 12 |
| Alta | scored | first24 | 48 | estimated: 28; no value: 1 |
| Alta | scored | short | 48 | estimated: 28; no value: 1 |
| Alta | scored | long | 48 | estimated: 28; no value: 1 |
| Alta | scored | long f24-f47 | 48 | estimated: 28; no value: 1 |
| Snowbird | scored | first24 | 35 | clock-change morning (23 h or 25 h): 1; estimated: 40; no value: 1 |
| Snowbird | scored | short | 35 | clock-change morning (23 h or 25 h): 1; estimated: 40; no value: 1 |
| Snowbird | scored | long | 35 | clock-change morning (23 h or 25 h): 1; estimated: 40; no value: 1 |
| Snowbird | scored | long f24-f47 | 2 | clock-change morning (23 h or 25 h): 1; estimated: 40; no value: 1; window not defined at this clock: 33 |
| Jackson Hole | scored | first24 | 36 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1 |
| Jackson Hole | scored | short | 36 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1 |
| Jackson Hole | scored | long | 36 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1 |
| Jackson Hole | scored | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1; window not defined at this clock: 33 |
| Jackson Hole | nearest | first24 | 36 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1 |
| Jackson Hole | nearest | short | 36 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1 |
| Jackson Hole | nearest | long | 36 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1 |
| Jackson Hole | nearest | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 39; no value: 1; window not defined at this clock: 33 |
| Grand Targhee | scored | first24 | 33 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1 |
| Grand Targhee | scored | short | 33 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1 |
| Grand Targhee | scored | long | 33 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1 |
| Grand Targhee | scored | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1; window not defined at this clock: 30 |
| Grand Targhee | nearest | first24 | 33 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1 |
| Grand Targhee | nearest | short | 33 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1 |
| Grand Targhee | nearest | long | 33 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1 |
| Grand Targhee | nearest | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 42; no value: 1; window not defined at this clock: 30 |
| Steamboat | scored | first24 | 29 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1 |
| Steamboat | scored | short | 29 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1 |
| Steamboat | scored | long | 29 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1 |
| Steamboat | scored | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1; window not defined at this clock: 26 |
| Steamboat | nearest | first24 | 29 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1 |
| Steamboat | nearest | short | 29 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1 |
| Steamboat | nearest | long | 29 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1 |
| Steamboat | nearest | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 46; no value: 1; window not defined at this clock: 26 |
| Aspen Snowmass | scored | first24 | 41 | clock-change morning (23 h or 25 h): 1; estimated: 34; no value: 1 |
| Aspen Snowmass | scored | short | 41 | clock-change morning (23 h or 25 h): 1; estimated: 34; no value: 1 |
| Aspen Snowmass | scored | long | 41 | clock-change morning (23 h or 25 h): 1; estimated: 34; no value: 1 |
| Aspen Snowmass | scored | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 34; no value: 1; window not defined at this clock: 38 |
| Winter Park | scored | first24 | 38 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1 |
| Winter Park | scored | short | 38 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1 |
| Winter Park | scored | long | 38 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1 |
| Winter Park | scored | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1; window not defined at this clock: 35 |
| Winter Park | nearest | first24 | 38 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1 |
| Winter Park | nearest | short | 38 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1 |
| Winter Park | nearest | long | 38 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1 |
| Winter Park | nearest | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 37; no value: 1; window not defined at this clock: 35 |
| Arapahoe Basin | scored | first24 | 44 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1 |
| Arapahoe Basin | scored | short | 44 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1 |
| Arapahoe Basin | scored | long | 44 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1 |
| Arapahoe Basin | scored | long f24-f47 | 5 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1; window not defined at this clock: 39 |
| Arapahoe Basin | nearest | first24 | 44 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1 |
| Arapahoe Basin | nearest | short | 44 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1 |
| Arapahoe Basin | nearest | long | 44 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1 |
| Arapahoe Basin | nearest | long f24-f47 | 5 | clock-change morning (23 h or 25 h): 1; estimated: 31; no value: 1; window not defined at this clock: 39 |
| Copper Mountain | scored | first24 | 43 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1 |
| Copper Mountain | scored | short | 43 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1 |
| Copper Mountain | scored | long | 43 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1 |
| Copper Mountain | scored | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1; window not defined at this clock: 40 |
| Copper Mountain | nearest | first24 | 43 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1 |
| Copper Mountain | nearest | short | 43 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1 |
| Copper Mountain | nearest | long | 43 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1 |
| Copper Mountain | nearest | long f24-f47 | 3 | clock-change morning (23 h or 25 h): 1; estimated: 32; no value: 1; window not defined at this clock: 40 |
| Aspen Highlands | scored | first24 | 52 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1 |
| Aspen Highlands | scored | short | 52 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1 |
| Aspen Highlands | scored | long | 52 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1 |
| Aspen Highlands | scored | long f24-f47 | 9 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1; window not defined at this clock: 43 |
| Aspen Highlands | nearest | first24 | 52 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1 |
| Aspen Highlands | nearest | short | 52 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1 |
| Aspen Highlands | nearest | long | 52 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1 |
| Aspen Highlands | nearest | long f24-f47 | 9 | clock-change morning (23 h or 25 h): 1; estimated: 23; no value: 1; window not defined at this clock: 43 |

## Tables built in memory (not written by `coverage`)

| file | characters |
|---|---|
| paired.md | 101,396 |
| rrfs.md | 108,327 |
| snow.md | 336,806 |
| water.md | 183,466 |
