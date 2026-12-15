# Backtest coverage (counts only)

## Site-days with a forecast and an observation (strict / approximate)

All observed series pooled (SNOTEL stations and the Alta-Collins stake), Nov 15 to Apr 15. Models refused by the reconstruction gate are counted here and marked; they enter no table.

| model | lead | 2023-24 | 2024-25 | 2025-26 (stress test) |
|---|---|---|---|---|
| IFS 0.25 | 1 | 781 / 0 | 1824 / 0 | 1766 / 0 |
| IFS 0.25 | 2 | 770 / 0 | 1824 / 0 | 1766 / 0 |
| IFS 0.25 | 3 | 759 / 0 | 1824 / 0 | 1766 / 0 |
| IFS 0.25 | 4 | 748 / 0 | 1824 / 0 | 1766 / 0 |
| IFS 0.25 | 5 | 737 / 0 | 1824 / 0 | 1766 / 0 |
| IFS 0.25 | 6 | 660 / 66 | 1672 / 152 | 1614 / 152 |
| GEM | 1 | 947 / 0 | 1824 / 0 | 1766 / 0 |
| GEM | 2 | 936 / 0 | 1824 / 0 | 1766 / 0 |
| GEM | 3 | 925 / 0 | 1824 / 0 | 1766 / 0 |
| GEM | 4 | 914 / 0 | 1824 / 0 | 1742 / 0 |
| GEM | 5 | 903 / 0 | 1824 / 0 | 1766 / 0 |
| GEM | 6 | 892 / 0 | 1824 / 0 | 1766 / 0 |
| GFS | 1 | 946 / 0 | 1824 / 0 | 1766 / 0 |
| GFS | 2 | 935 / 0 | 1824 / 0 | 1766 / 0 |
| GFS | 3 | 924 / 0 | 1824 / 0 | 1766 / 0 |
| GFS | 4 | 913 / 0 | 1824 / 0 | 1766 / 0 |
| GFS | 5 | 902 / 0 | 1824 / 0 | 1766 / 0 |
| GFS | 6 | 0 / 892 | 0 / 1824 | 0 / 1766 |
| Blend | 1 | – | 1824 / 0 | 1766 / 0 |
| Blend | 2 | – | 1824 / 0 | 1766 / 0 |
| Blend | 3 | – | 1824 / 0 | 1766 / 0 |
| Blend | 4 | – | 1824 / 0 | 1766 / 0 |
| Blend | 5 | – | 1824 / 0 | 1766 / 0 |
| Blend | 6 | – | 1679 / 145 | 1621 / 145 |

## Hours used, failed the cutoff check, and read from previous_day(N+2)

| model | lead | clock | hours used | failed | replaced |
|---|---|---|---|---|---|
| IFS 0.25 | 1 | calendar day | 95904 | 19980 | 19980 |
| IFS 0.25 | 1 | stake, 04 MT | 8997 | 2883 | 2883 |
| IFS 0.25 | 2 | calendar day | 95664 | 19930 | 19930 |
| IFS 0.25 | 2 | stake, 04 MT | 8973 | 2875 | 2875 |
| IFS 0.25 | 3 | calendar day | 95424 | 19880 | 19880 |
| IFS 0.25 | 3 | stake, 04 MT | 8949 | 2867 | 2867 |
| IFS 0.25 | 4 | calendar day | 95184 | 19830 | 19830 |
| IFS 0.25 | 4 | stake, 04 MT | 8925 | 2859 | 2859 |
| IFS 0.25 | 5 | calendar day | 94944 | 0 | 0 |
| IFS 0.25 | 5 | stake, 04 MT | 8901 | 625 | 625 |
| IFS 0.25 | 6 | calendar day | 94704 | 0 | 0 |
| IFS 0.25 | 6 | stake, 04 MT | 8877 | 623 | 0 |
| GEM | 1 | calendar day | 99504 | 0 | 0 |
| GEM | 1 | stake, 04 MT | 9381 | 0 | 0 |
| GEM | 2 | calendar day | 99264 | 0 | 0 |
| GEM | 2 | stake, 04 MT | 9357 | 0 | 0 |
| GEM | 3 | calendar day | 99024 | 0 | 0 |
| GEM | 3 | stake, 04 MT | 9333 | 0 | 0 |
| GEM | 4 | calendar day | 98256 | 0 | 0 |
| GEM | 4 | stake, 04 MT | 9261 | 0 | 0 |
| GEM | 5 | calendar day | 98544 | 0 | 0 |
| GEM | 5 | stake, 04 MT | 9285 | 0 | 0 |
| GEM | 6 | calendar day | 98304 | 0 | 0 |
| GEM | 6 | stake, 04 MT | 9261 | 0 | 0 |
| GFS | 1 | calendar day | 99504 | 12438 | 12438 |
| GFS | 1 | stake, 04 MT | 9357 | 2223 | 2223 |
| GFS | 2 | calendar day | 99264 | 12408 | 12408 |
| GFS | 2 | stake, 04 MT | 9333 | 2217 | 2217 |
| GFS | 3 | calendar day | 99024 | 12378 | 12378 |
| GFS | 3 | stake, 04 MT | 9309 | 2211 | 2211 |
| GFS | 4 | calendar day | 98784 | 12348 | 12348 |
| GFS | 4 | stake, 04 MT | 9285 | 2205 | 2205 |
| GFS | 5 | calendar day | 98544 | 12318 | 12318 |
| GFS | 5 | stake, 04 MT | 9261 | 2199 | 2199 |
| GFS | 6 | calendar day | 98304 | 12288 | 0 |
| GFS | 6 | stake, 04 MT | 9261 | 2199 | 0 |
| Blend | 1 | calendar day | 78864 | 0 | 0 |
| Blend | 1 | stake, 04 MT | 7294 | 300 | 300 |
| Blend | 2 | calendar day | 78864 | 0 | 0 |
| Blend | 2 | stake, 04 MT | 7294 | 298 | 298 |
| Blend | 3 | calendar day | 78864 | 0 | 0 |
| Blend | 3 | stake, 04 MT | 7294 | 296 | 296 |
| Blend | 4 | calendar day | 78864 | 0 | 0 |
| Blend | 4 | stake, 04 MT | 7294 | 294 | 294 |
| Blend | 5 | calendar day | 78864 | 0 | 0 |
| Blend | 5 | stake, 04 MT | 7294 | 292 | 292 |
| Blend | 6 | calendar day | 78864 | 0 | 0 |
| Blend | 6 | stake, 04 MT | 7294 | 290 | 0 |
