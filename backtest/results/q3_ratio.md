# Question 3: snow-to-water ratio at Alta-Collins

Observed snow per inch of observed water from the same row of Alta's daily history, days with both > 0. "mean" = total snow / total water (the water-weighted mean); "median" and [25th, 75th percentile] are of the daily ratios. Cells under 20 days are marked **thin**. 700 hPa = lead-0 GFS over the row's 24 h. Season columns are all days. The two storm-day tests (PLAN.md) are separate columns, pooled over the seasons before 2025-26 and shown apart for the stress test.

Alta-Collins stake: 04:00 MST to 04:00 MST is assumed all season; not confirmed whether Alta keeps 04:00 on standard time after the March clock change (research-data clocks/CLOCKS.md).

## By 700 hPa temperature

| bin | 2023-24 | 2024-25 | 2025-26 (stress test) | water >= 0.25", before 2025-26 | stake >= 3", before 2025-26 | water >= 0.25", stress test | stake >= 3", stress test |
|---|---|---|---|---|---|---|---|
| cold | n=21: mean 16.4, median 16.1 [14.1, 21.2] | n=19 **thin**: mean 17.5, median 16.7 [16.4, 20.4] | n=8 **thin**: mean 14.5, median 16.5 [13.3, 17.3] | n=27: mean 16.5, median 16.1 [14.9, 18.0] | n=33: mean 16.8, median 16.7 [15.0, 20.0] | n=4 **thin**: mean 14.2, median 15.1 [13.3, 17.1] | n=5 **thin**: mean 14.6, median 16.3 [13.8, 19.3] |
| cool | n=32: mean 11.1, median 11.6 [10.0, 13.1] | n=33: mean 10.2, median 11.3 [8.6, 15.1] | n=12 **thin**: mean 10.1, median 12.9 [9.6, 16.6] | n=51: mean 10.5, median 11.3 [8.7, 12.8] | n=51: mean 10.7, median 11.7 [9.7, 13.3] | n=8 **thin**: mean 9.8, median 10.9 [8.7, 12.5] | n=9 **thin**: mean 9.9, median 11.9 [9.1, 13.8] |
| mild | n=19 **thin**: mean 8.0, median 8.2 [7.0, 10.5] | n=18 **thin**: mean 8.5, median 8.9 [6.4, 11.5] | n=19 **thin**: mean 7.0, median 7.4 [6.0, 8.8] | n=23: mean 7.9, median 8.1 [7.0, 10.1] | n=22: mean 8.2, median 8.3 [7.5, 10.5] | n=14 **thin**: mean 7.0, median 7.4 [6.0, 8.7] | n=11 **thin**: mean 6.9, median 7.3 [5.9, 8.5] |
| very cold | n=2 **thin**: mean 14.4, median 15.0 [14.2, 15.8] | n=3 **thin**: mean 15.4, median 14.3 [13.4, 15.1] | none | n=3 **thin**: mean 14.9, median 16.0 [14.7, 16.3] | n=3 **thin**: mean 14.9, median 16.0 [14.7, 16.3] | none | none |
| warm | n=1 **thin**: mean 4.5, median 4.5 [4.5, 4.5] | none | n=6 **thin**: mean 4.3, median 5.9 [3.5, 8.0] | none | none | n=4 **thin**: mean 4.1, median 4.2 [2.6, 6.2] | n=3 **thin**: mean 4.9, median 5.5 [4.2, 7.0] |

## By 700 hPa wind speed

| bin | 2023-24 | 2024-25 | 2025-26 (stress test) | water >= 0.25", before 2025-26 | stake >= 3", before 2025-26 | water >= 0.25", stress test | stake >= 3", stress test |
|---|---|---|---|---|---|---|---|
| 20-40 kt | n=29: mean 11.0, median 10.9 [8.1, 13.7] | n=24: mean 9.2, median 9.1 [6.8, 11.4] | n=18 **thin**: mean 6.9, median 6.0 [5.1, 7.6] | n=43: mean 10.1, median 10.1 [7.5, 13.3] | n=45: mean 10.2, median 10.6 [7.6, 14.9] | n=16 **thin**: mean 6.9, median 6.0 [5.2, 8.0] | n=14 **thin**: mean 7.2, median 6.5 [5.3, 8.6] |
| <20 kt | n=46: mean 11.7, median 12.5 [10.0, 16.5] | n=49: mean 14.0, median 15.0 [11.5, 16.7] | n=27: mean 12.5, median 12.1 [9.3, 16.5] | n=61: mean 12.4, median 12.7 [10.1, 16.0] | n=64: mean 12.9, median 13.7 [11.4, 16.7] | n=14 **thin**: mean 12.3, median 12.0 [8.9, 13.9] | n=14 **thin**: mean 12.7, median 13.8 [10.5, 15.8] |

## By 700 hPa wind direction

| bin | 2023-24 | 2024-25 | 2025-26 (stress test) | water >= 0.25", before 2025-26 | stake >= 3", before 2025-26 | water >= 0.25", stress test | stake >= 3", stress test |
|---|---|---|---|---|---|---|---|
| E | none | n=1 **thin**: mean 15.6, median 15.6 [15.6, 15.6] | none | none | none | none | none |
| N | n=6 **thin**: mean 20.4, median 23.7 [15.6, 25.0] | n=5 **thin**: mean 20.4, median 22.2 [19.5, 28.6] | n=4 **thin**: mean 16.7, median 16.7 [14.5, 17.4] | n=5 **thin**: mean 18.8, median 19.5 [13.3, 22.4] | n=8 **thin**: mean 19.8, median 20.9 [14.6, 23.1] | n=2 **thin**: mean 16.7, median 13.9 [10.9, 16.8] | n=1 **thin**: mean 19.7, median 19.7 [19.7, 19.7] |
| NE | n=1 **thin**: mean 16.1, median 16.1 [16.1, 16.1] | none | none | n=1 **thin**: mean 16.1, median 16.1 [16.1, 16.1] | n=1 **thin**: mean 16.1, median 16.1 [16.1, 16.1] | none | none |
| NW | n=20: mean 12.1, median 13.0 [10.0, 15.4] | n=23: mean 15.0, median 15.7 [12.2, 17.1] | n=7 **thin**: mean 14.8, median 16.3 [13.2, 19.6] | n=32: mean 13.3, median 13.7 [11.5, 16.6] | n=31: mean 13.5, median 14.9 [12.1, 16.7] | n=4 **thin**: mean 14.1, median 14.2 [11.0, 17.1] | n=6 **thin**: mean 14.7, median 15.3 [12.7, 18.5] |
| S | n=8 **thin**: mean 9.4, median 10.3 [8.0, 13.1] | n=4 **thin**: mean 10.9, median 15.8 [13.3, 17.5] | n=4 **thin**: mean 3.4, median 5.8 [4.0, 7.5] | n=7 **thin**: mean 9.0, median 8.3 [7.9, 11.5] | n=8 **thin**: mean 9.3, median 9.4 [8.0, 13.1] | n=2 **thin**: mean 2.9, median 3.2 [2.4, 4.0] | n=1 **thin**: mean 4.8, median 4.8 [4.8, 4.8] |
| SW | n=19 **thin**: mean 10.8, median 11.4 [8.9, 14.6] | n=14 **thin**: mean 10.5, median 10.4 [8.3, 12.3] | n=15 **thin**: mean 7.6, median 8.3 [6.7, 9.5] | n=20: mean 10.5, median 11.2 [9.3, 12.8] | n=23: mean 10.8, median 11.4 [9.8, 14.6] | n=11 **thin**: mean 7.6, median 8.6 [7.2, 9.5] | n=10 **thin**: mean 7.6, median 8.0 [7.2, 9.0] |
| W | n=21: mean 10.8, median 10.9 [9.6, 13.7] | n=26: mean 9.4, median 9.1 [6.9, 15.8] | n=15 **thin**: mean 8.5, median 9.8 [5.8, 12.8] | n=39: mean 10.0, median 10.1 [8.0, 13.6] | n=38: mean 10.3, median 11.0 [8.3, 15.0] | n=11 **thin**: mean 8.3, median 8.1 [5.4, 11.9] | n=10 **thin**: mean 8.4, median 8.9 [5.3, 11.9] |

