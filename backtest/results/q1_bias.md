# Question 1: bias (stitched)

Forecast minus observed water, inches, mean over site-days. Stitched Previous Runs leads under the issue cutoff (research/PLAN.md). Cells under 20 site-days print as "too few". Bins come from lead-0 GFS 700 hPa over the same 24 h (mean temperature, vector-mean direction).

**Provisional: Alta-Collins stake water.** Not confirmed that Alta's daily water covers the same 24 h as its snow report (obs.json, CLN "water_note"). Until it is, these numbers go into no fit and support no rule-card proposal. The provisional rows are the ones named "stake, provisional"; SNOTEL rows are not affected.

## Strict

| model | lead | hours used | failed the check | read from previous_day(N+2) |
|---|---|---|---|---|
| IFS 0.25 | 1 | 104904 | 22863 | 22863 |
| IFS 0.25 | 2 | 104640 | 22805 | 22805 |
| IFS 0.25 | 3 | 104376 | 22747 | 22747 |
| IFS 0.25 | 4 | 104112 | 22689 | 22689 |
| IFS 0.25 | 5 | 103848 | 625 | 625 |
| IFS 0.25 | 6 | 94704 | 0 | 0 |
| GEM | 1 | 108888 | 0 | 0 |
| GEM | 2 | 108624 | 0 | 0 |
| GEM | 3 | 108360 | 0 | 0 |
| GEM | 4 | 107520 | 0 | 0 |
| GEM | 5 | 107832 | 0 | 0 |
| GEM | 6 | 107568 | 0 | 0 |
| GFS | 1 | 108864 | 14661 | 14661 |
| GFS | 2 | 108600 | 14625 | 14625 |
| GFS | 3 | 108336 | 14589 | 14589 |
| GFS | 4 | 108072 | 14553 | 14553 |
| GFS | 5 | 107808 | 14517 | 14517 |
| Blend | 1 | 86160 | 300 | 300 |
| Blend | 2 | 86160 | 298 | 298 |
| Blend | 3 | 86160 | 296 | 296 |
| Blend | 4 | 86160 | 294 | 294 |
| Blend | 5 | 86160 | 292 | 292 |
| Blend | 6 | 79200 | 0 | 0 |

### By site, lead and model

| model | series | lead | season | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | 2023-24 | -0.255 (n=71) | -0.567 (n=31) | -0.519 (n=35) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | 2024-25 | -0.194 (n=152) | -0.637 (n=45) | -0.610 (n=47) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | 2025-26 (stress test) | -0.126 (n=152) | -0.700 (n=30) | -0.706 (n=28) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | 2023-24 | -0.245 (n=70) | -0.548 (n=30) | -0.501 (n=34) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | 2024-25 | -0.195 (n=152) | -0.627 (n=45) | -0.597 (n=47) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | 2025-26 (stress test) | -0.123 (n=152) | -0.689 (n=30) | -0.684 (n=28) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | 2023-24 | -0.242 (n=69) | -0.557 (n=29) | -0.507 (n=33) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | 2024-25 | -0.204 (n=152) | -0.667 (n=45) | -0.635 (n=47) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | 2025-26 (stress test) | -0.125 (n=152) | -0.705 (n=30) | -0.722 (n=28) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | 2023-24 | -0.198 (n=68) | -0.477 (n=28) | -0.437 (n=32) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | 2024-25 | -0.204 (n=152) | -0.680 (n=45) | -0.653 (n=47) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | 2025-26 (stress test) | -0.127 (n=152) | -0.721 (n=30) | -0.747 (n=28) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | 2023-24 | -0.158 (n=67) | -0.399 (n=27) | -0.365 (n=31) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | 2024-25 | -0.209 (n=152) | -0.700 (n=45) | -0.662 (n=47) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | 2025-26 (stress test) | -0.127 (n=152) | -0.753 (n=30) | -0.794 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | 2023-24 | -0.182 (n=71) | -0.472 (n=26) | -0.329 (n=35) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | 2024-25 | -0.166 (n=152) | -0.576 (n=42) | -0.505 (n=47) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | 2025-26 (stress test) | -0.109 (n=152) | -0.620 (n=29) | -0.558 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | 2023-24 | -0.183 (n=70) | -0.498 (n=25) | -0.330 (n=34) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | 2024-25 | -0.167 (n=152) | -0.568 (n=42) | -0.495 (n=47) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | 2025-26 (stress test) | -0.107 (n=152) | -0.615 (n=29) | -0.540 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | 2023-24 | -0.184 (n=69) | -0.516 (n=24) | -0.344 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | 2024-25 | -0.178 (n=152) | -0.621 (n=42) | -0.538 (n=47) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | 2025-26 (stress test) | -0.107 (n=152) | -0.611 (n=29) | -0.565 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | 2023-24 | -0.157 (n=68) | -0.441 (n=24) | -0.308 (n=32) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | 2024-25 | -0.176 (n=152) | -0.623 (n=42) | -0.551 (n=47) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | 2025-26 (stress test) | -0.110 (n=152) | -0.657 (n=29) | -0.596 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | 2023-24 | -0.119 (n=67) | -0.335 (n=24) | -0.232 (n=31) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | 2024-25 | -0.184 (n=152) | -0.653 (n=42) | -0.569 (n=47) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | 2025-26 (stress test) | -0.110 (n=152) | -0.673 (n=29) | -0.653 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | 2023-24 | -0.112 (n=66) | -0.440 (n=23) | -0.276 (n=30) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | 2024-25 | -0.173 (n=152) | -0.643 (n=42) | -0.563 (n=47) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | 2025-26 (stress test) | -0.114 (n=152) | -0.673 (n=29) | -0.621 (n=28) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | 2023-24 | -0.060 (n=71) | too few (15) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | 2024-25 | -0.081 (n=152) | -0.294 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | 2025-26 (stress test) | -0.049 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | 2023-24 | -0.059 (n=70) | too few (15) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | 2024-25 | -0.079 (n=152) | -0.320 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | 2025-26 (stress test) | -0.049 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | 2023-24 | -0.065 (n=69) | too few (15) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | 2024-25 | -0.080 (n=152) | -0.330 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | 2025-26 (stress test) | -0.050 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | 2023-24 | -0.059 (n=68) | too few (15) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | 2024-25 | -0.079 (n=152) | -0.371 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | 2025-26 (stress test) | -0.046 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | 2023-24 | -0.047 (n=67) | too few (14) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | 2024-25 | -0.068 (n=152) | -0.373 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | 2025-26 (stress test) | -0.045 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | 2023-24 | -0.058 (n=66) | too few (14) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | 2024-25 | -0.063 (n=152) | -0.348 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | 2025-26 (stress test) | -0.037 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | 2024-25 | -0.067 (n=152) | -0.298 (n=29) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.041 (n=152) | -0.321 (n=22) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | 2024-25 | -0.068 (n=152) | -0.307 (n=29) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.042 (n=152) | -0.325 (n=22) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | 2024-25 | -0.071 (n=152) | -0.339 (n=29) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.060 (n=152) | -0.381 (n=22) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | 2024-25 | -0.061 (n=152) | -0.308 (n=29) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.058 (n=152) | -0.416 (n=22) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | 2024-25 | -0.054 (n=152) | -0.306 (n=29) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.058 (n=152) | -0.449 (n=22) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | 2024-25 | -0.037 (n=152) | -0.319 (n=29) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | 2025-26 (stress test) | -0.049 (n=152) | -0.453 (n=22) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | 2023-24 | -0.009 (n=71) | too few (7) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | 2024-25 | -0.017 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | 2025-26 (stress test) | -0.002 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | 2023-24 | +0.007 (n=70) | too few (7) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | 2024-25 | -0.020 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | 2025-26 (stress test) | -0.002 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | 2023-24 | +0.007 (n=69) | too few (7) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | 2024-25 | -0.018 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | 2025-26 (stress test) | -0.004 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | 2023-24 | -0.002 (n=68) | too few (7) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | 2024-25 | -0.018 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | 2025-26 (stress test) | -0.008 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | 2023-24 | +0.004 (n=67) | too few (7) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | 2024-25 | -0.005 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | 2025-26 (stress test) | -0.006 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | 2023-24 | +0.012 (n=66) | too few (7) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | 2024-25 | -0.005 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | 2025-26 (stress test) | -0.001 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | 2023-24 | -0.044 (n=71) | too few (19) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | 2024-25 | -0.052 (n=152) | -0.269 (n=36) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | 2025-26 (stress test) | -0.046 (n=94) | too few (13) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | 2023-24 | -0.020 (n=70) | too few (18) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | 2024-25 | -0.056 (n=152) | -0.302 (n=36) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | 2025-26 (stress test) | -0.051 (n=94) | too few (13) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | 2023-24 | -0.032 (n=69) | too few (18) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | 2024-25 | -0.052 (n=152) | -0.296 (n=36) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | 2025-26 (stress test) | -0.046 (n=94) | too few (13) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | 2023-24 | -0.037 (n=68) | too few (17) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | 2024-25 | -0.065 (n=152) | -0.335 (n=36) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | 2025-26 (stress test) | -0.045 (n=94) | too few (13) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | 2023-24 | -0.010 (n=67) | too few (17) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | 2024-25 | -0.058 (n=152) | -0.337 (n=36) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | 2025-26 (stress test) | -0.030 (n=94) | too few (13) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | 2023-24 | +0.051 (n=66) | too few (17) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | 2024-25 | -0.075 (n=152) | -0.411 (n=36) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | 2025-26 (stress test) | -0.043 (n=94) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | 2023-24 | -0.003 (n=71) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | 2024-25 | -0.027 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.005 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | 2023-24 | -0.003 (n=70) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | 2024-25 | -0.030 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.009 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | 2023-24 | -0.000 (n=69) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | 2024-25 | -0.033 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.005 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | 2023-24 | -0.008 (n=68) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | 2024-25 | -0.030 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.005 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | 2023-24 | +0.021 (n=67) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | 2024-25 | -0.021 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.003 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | 2023-24 | +0.010 (n=66) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | 2024-25 | -0.019 (n=152) | too few (19) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | 2025-26 (stress test) | +0.003 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | 2023-24 | -0.023 (n=71) | too few (12) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | 2024-25 | -0.019 (n=152) | -0.208 (n=20) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | 2025-26 (stress test) | +0.022 (n=152) | too few (11) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | 2023-24 | +0.002 (n=70) | too few (12) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | 2024-25 | -0.019 (n=152) | -0.222 (n=20) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | 2025-26 (stress test) | +0.021 (n=152) | too few (11) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | 2023-24 | -0.014 (n=69) | too few (12) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | 2024-25 | -0.023 (n=152) | -0.268 (n=20) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | 2025-26 (stress test) | +0.003 (n=152) | too few (11) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | 2023-24 | -0.006 (n=68) | too few (12) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | 2024-25 | -0.012 (n=152) | -0.240 (n=20) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | 2025-26 (stress test) | +0.005 (n=152) | too few (11) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | 2023-24 | -0.009 (n=67) | too few (12) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | 2024-25 | -0.005 (n=152) | -0.244 (n=20) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | 2025-26 (stress test) | +0.005 (n=152) | too few (11) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | 2023-24 | +0.018 (n=66) | too few (12) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | 2024-25 | +0.011 (n=152) | -0.278 (n=20) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | 2025-26 (stress test) | +0.014 (n=152) | too few (11) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | 2023-24 | -0.002 (n=71) | too few (10) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | 2024-25 | -0.014 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | 2025-26 (stress test) | +0.000 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | 2023-24 | -0.003 (n=70) | too few (10) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | 2024-25 | -0.016 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | 2025-26 (stress test) | -0.004 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | 2023-24 | -0.000 (n=69) | too few (10) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | 2024-25 | -0.019 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | 2025-26 (stress test) | +0.001 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | 2023-24 | -0.007 (n=68) | too few (10) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | 2024-25 | -0.016 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | 2025-26 (stress test) | +0.000 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | 2023-24 | +0.021 (n=67) | too few (10) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | 2024-25 | -0.007 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | 2025-26 (stress test) | +0.002 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | 2023-24 | +0.010 (n=66) | too few (10) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | 2024-25 | -0.005 (n=152) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | 2025-26 (stress test) | +0.008 (n=152) | too few (9) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2023-24 | -0.073 (n=71) | too few (16) | -0.162 (n=21) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2024-25 | -0.066 (n=152) | -0.233 (n=38) | -0.177 (n=49) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2025-26 (stress test) | -0.054 (n=152) | -0.238 (n=32) | -0.135 (n=43) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2023-24 | -0.079 (n=70) | too few (15) | -0.183 (n=20) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2024-25 | -0.075 (n=152) | -0.286 (n=38) | -0.205 (n=49) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2025-26 (stress test) | -0.061 (n=152) | -0.255 (n=32) | -0.151 (n=43) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2023-24 | -0.069 (n=69) | too few (14) | too few (19) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2024-25 | -0.081 (n=152) | -0.312 (n=38) | -0.235 (n=49) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2025-26 (stress test) | -0.061 (n=152) | -0.238 (n=32) | -0.169 (n=43) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2023-24 | -0.066 (n=68) | too few (13) | too few (18) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2024-25 | -0.083 (n=152) | -0.325 (n=38) | -0.243 (n=49) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.065 (n=152) | -0.312 (n=32) | -0.211 (n=43) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2023-24 | -0.016 (n=67) | too few (13) | too few (18) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2024-25 | -0.077 (n=152) | -0.321 (n=38) | -0.243 (n=49) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.057 (n=152) | -0.315 (n=32) | -0.170 (n=43) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2023-24 | +0.016 (n=66) | too few (13) | too few (18) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2024-25 | -0.089 (n=152) | -0.378 (n=38) | -0.262 (n=49) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2025-26 (stress test) | -0.051 (n=152) | -0.332 (n=32) | -0.191 (n=43) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | 2023-24 | -0.144 (n=71) | -0.414 (n=23) | -0.217 (n=35) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | 2024-25 | -0.130 (n=152) | -0.503 (n=38) | -0.386 (n=47) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | 2025-26 (stress test) | -0.103 (n=152) | -0.568 (n=29) | -0.512 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | 2023-24 | -0.134 (n=70) | -0.380 (n=22) | -0.195 (n=34) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | 2024-25 | -0.131 (n=152) | -0.495 (n=38) | -0.376 (n=47) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | 2025-26 (stress test) | -0.101 (n=152) | -0.575 (n=29) | -0.494 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | 2023-24 | -0.135 (n=69) | -0.421 (n=21) | -0.205 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | 2024-25 | -0.142 (n=152) | -0.547 (n=38) | -0.419 (n=47) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | 2025-26 (stress test) | -0.101 (n=152) | -0.570 (n=29) | -0.518 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | 2023-24 | -0.099 (n=68) | -0.394 (n=20) | -0.149 (n=32) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | 2024-25 | -0.140 (n=152) | -0.558 (n=38) | -0.432 (n=47) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | 2025-26 (stress test) | -0.104 (n=152) | -0.605 (n=29) | -0.550 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | 2023-24 | -0.063 (n=67) | -0.348 (n=20) | -0.071 (n=31) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | 2024-25 | -0.148 (n=152) | -0.575 (n=38) | -0.450 (n=47) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | 2025-26 (stress test) | -0.104 (n=152) | -0.645 (n=29) | -0.606 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | 2023-24 | -0.058 (n=66) | -0.324 (n=20) | -0.116 (n=30) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | 2024-25 | -0.137 (n=152) | -0.554 (n=38) | -0.443 (n=47) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | 2025-26 (stress test) | -0.108 (n=152) | -0.638 (n=29) | -0.575 (n=28) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | 2023-24 | -0.115 (n=71) | -0.370 (n=23) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | 2024-25 | -0.138 (n=152) | -0.406 (n=47) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | 2025-26 (stress test) | -0.087 (n=152) | -0.376 (n=31) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | 2023-24 | -0.109 (n=70) | -0.374 (n=23) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | 2024-25 | -0.138 (n=152) | -0.409 (n=47) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | 2025-26 (stress test) | -0.089 (n=152) | -0.423 (n=31) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | 2023-24 | -0.126 (n=69) | -0.380 (n=23) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | 2024-25 | -0.151 (n=152) | -0.460 (n=47) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | 2025-26 (stress test) | -0.095 (n=152) | -0.453 (n=31) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | 2023-24 | -0.125 (n=68) | -0.376 (n=22) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | 2024-25 | -0.152 (n=152) | -0.465 (n=47) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.107 (n=152) | -0.553 (n=31) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | 2023-24 | -0.083 (n=67) | -0.260 (n=21) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | 2024-25 | -0.136 (n=152) | -0.451 (n=47) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.099 (n=152) | -0.553 (n=31) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | 2023-24 | -0.032 (n=66) | -0.240 (n=21) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | 2024-25 | -0.133 (n=152) | -0.465 (n=47) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | 2025-26 (stress test) | -0.086 (n=152) | -0.543 (n=31) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 1 | 2023-24 | -0.157 (n=87) | -0.368 (n=37) | -0.338 (n=41) |
| GEM | Alta-Collins (stake, provisional) | 1 | 2024-25 | -0.088 (n=152) | -0.336 (n=45) | -0.308 (n=47) |
| GEM | Alta-Collins (stake, provisional) | 1 | 2025-26 (stress test) | -0.065 (n=152) | -0.386 (n=30) | -0.399 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 2 | 2023-24 | -0.159 (n=86) | -0.392 (n=36) | -0.345 (n=40) |
| GEM | Alta-Collins (stake, provisional) | 2 | 2024-25 | -0.123 (n=152) | -0.437 (n=45) | -0.415 (n=47) |
| GEM | Alta-Collins (stake, provisional) | 2 | 2025-26 (stress test) | -0.071 (n=152) | -0.456 (n=30) | -0.468 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 3 | 2023-24 | -0.161 (n=85) | -0.432 (n=35) | -0.381 (n=39) |
| GEM | Alta-Collins (stake, provisional) | 3 | 2024-25 | -0.105 (n=152) | -0.385 (n=45) | -0.372 (n=47) |
| GEM | Alta-Collins (stake, provisional) | 3 | 2025-26 (stress test) | -0.061 (n=152) | -0.414 (n=30) | -0.449 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 4 | 2023-24 | -0.169 (n=84) | -0.433 (n=35) | -0.398 (n=39) |
| GEM | Alta-Collins (stake, provisional) | 4 | 2024-25 | -0.129 (n=152) | -0.488 (n=45) | -0.464 (n=47) |
| GEM | Alta-Collins (stake, provisional) | 4 | 2025-26 (stress test) | -0.051 (n=150) | -0.534 (n=29) | -0.540 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 5 | 2023-24 | -0.206 (n=83) | -0.493 (n=35) | -0.449 (n=39) |
| GEM | Alta-Collins (stake, provisional) | 5 | 2024-25 | -0.113 (n=152) | -0.518 (n=45) | -0.478 (n=47) |
| GEM | Alta-Collins (stake, provisional) | 5 | 2025-26 (stress test) | -0.059 (n=152) | -0.586 (n=30) | -0.593 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 6 | 2023-24 | -0.172 (n=82) | -0.449 (n=35) | -0.415 (n=39) |
| GEM | Alta-Collins (stake, provisional) | 6 | 2024-25 | -0.125 (n=152) | -0.506 (n=45) | -0.484 (n=47) |
| GEM | Alta-Collins (stake, provisional) | 6 | 2025-26 (stress test) | -0.068 (n=152) | -0.679 (n=30) | -0.677 (n=28) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | 2023-24 | -0.095 (n=86) | -0.271 (n=31) | -0.171 (n=40) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | 2024-25 | -0.061 (n=152) | -0.276 (n=42) | -0.208 (n=47) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | 2025-26 (stress test) | -0.048 (n=152) | -0.335 (n=29) | -0.274 (n=28) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | 2023-24 | -0.098 (n=85) | -0.302 (n=31) | -0.176 (n=39) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | 2024-25 | -0.096 (n=152) | -0.376 (n=42) | -0.321 (n=47) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | 2025-26 (stress test) | -0.054 (n=152) | -0.386 (n=29) | -0.335 (n=28) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | 2023-24 | -0.098 (n=84) | -0.339 (n=30) | -0.207 (n=39) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | 2024-25 | -0.078 (n=152) | -0.318 (n=42) | -0.278 (n=47) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | 2025-26 (stress test) | -0.044 (n=152) | -0.357 (n=29) | -0.301 (n=28) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | 2023-24 | -0.104 (n=83) | -0.338 (n=30) | -0.221 (n=39) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | 2024-25 | -0.102 (n=152) | -0.453 (n=42) | -0.370 (n=47) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | 2025-26 (stress test) | -0.033 (n=150) | -0.471 (n=28) | -0.378 (n=27) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | 2023-24 | -0.141 (n=82) | -0.417 (n=30) | -0.279 (n=39) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | 2024-25 | -0.086 (n=152) | -0.435 (n=42) | -0.369 (n=47) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | 2025-26 (stress test) | -0.042 (n=152) | -0.492 (n=29) | -0.450 (n=28) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | 2023-24 | -0.103 (n=81) | -0.380 (n=29) | -0.248 (n=38) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | 2024-25 | -0.098 (n=152) | -0.445 (n=42) | -0.382 (n=47) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | 2025-26 (stress test) | -0.051 (n=152) | -0.576 (n=29) | -0.526 (n=28) |
| GEM | Berthoud Summit (SNOTEL) | 1 | 2023-24 | -0.055 (n=86) | too few (16) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | 2024-25 | -0.086 (n=152) | -0.370 (n=30) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | 2025-26 (stress test) | -0.054 (n=152) | too few (18) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | 2023-24 | -0.039 (n=85) | too few (16) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | 2024-25 | -0.088 (n=152) | -0.380 (n=30) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | 2025-26 (stress test) | -0.055 (n=152) | too few (18) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | 2023-24 | -0.049 (n=84) | too few (16) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | 2024-25 | -0.088 (n=152) | -0.370 (n=30) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | 2025-26 (stress test) | -0.036 (n=152) | too few (18) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | 2023-24 | -0.045 (n=83) | too few (16) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | 2024-25 | -0.087 (n=152) | -0.397 (n=30) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | 2025-26 (stress test) | -0.039 (n=150) | too few (18) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | 2023-24 | -0.041 (n=82) | too few (16) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | 2024-25 | -0.071 (n=152) | -0.348 (n=30) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | 2025-26 (stress test) | -0.051 (n=152) | too few (18) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | 2023-24 | -0.058 (n=81) | too few (16) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | 2024-25 | -0.081 (n=152) | -0.407 (n=30) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | 2025-26 (stress test) | -0.044 (n=152) | too few (18) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | 2024-25 | -0.060 (n=152) | -0.294 (n=29) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.071 (n=152) | -0.411 (n=22) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | 2024-25 | -0.063 (n=152) | -0.316 (n=29) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.067 (n=152) | -0.423 (n=22) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | 2024-25 | -0.062 (n=152) | -0.327 (n=29) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.061 (n=152) | -0.431 (n=22) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | 2024-25 | -0.063 (n=152) | -0.345 (n=29) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.066 (n=150) | -0.414 (n=22) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | 2024-25 | -0.039 (n=152) | -0.370 (n=29) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.061 (n=152) | -0.474 (n=22) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | 2024-25 | -0.052 (n=152) | -0.357 (n=29) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | 2025-26 (stress test) | -0.048 (n=152) | -0.519 (n=22) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | 2023-24 | +0.001 (n=86) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | 2024-25 | -0.009 (n=152) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | 2025-26 (stress test) | -0.009 (n=152) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | 2023-24 | -0.005 (n=85) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | 2024-25 | -0.012 (n=152) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | 2025-26 (stress test) | +0.004 (n=152) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | 2023-24 | -0.006 (n=84) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | 2024-25 | -0.006 (n=152) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | 2025-26 (stress test) | +0.003 (n=152) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | 2023-24 | +0.013 (n=83) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | 2024-25 | -0.009 (n=152) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | 2025-26 (stress test) | -0.002 (n=150) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | 2023-24 | -0.010 (n=82) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | 2024-25 | -0.005 (n=152) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | 2025-26 (stress test) | +0.001 (n=152) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | 2023-24 | -0.004 (n=81) | too few (9) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | 2024-25 | -0.005 (n=152) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | 2025-26 (stress test) | +0.010 (n=152) | too few (9) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | 2023-24 | +0.103 (n=86) | +0.110 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | 2024-25 | +0.157 (n=152) | +0.310 (n=36) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | 2025-26 (stress test) | +0.209 (n=94) | too few (13) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | 2023-24 | +0.082 (n=85) | +0.065 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | 2024-25 | +0.138 (n=152) | +0.205 (n=36) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | 2025-26 (stress test) | +0.250 (n=94) | too few (13) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | 2023-24 | +0.090 (n=84) | +0.075 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | 2024-25 | +0.107 (n=152) | +0.100 (n=36) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | 2025-26 (stress test) | +0.267 (n=94) | too few (13) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | 2023-24 | +0.056 (n=83) | -0.048 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | 2024-25 | +0.140 (n=152) | +0.082 (n=36) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | 2025-26 (stress test) | +0.293 (n=92) | too few (13) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | 2023-24 | +0.059 (n=82) | -0.009 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | 2024-25 | +0.168 (n=152) | +0.081 (n=36) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | 2025-26 (stress test) | +0.315 (n=94) | too few (13) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | 2023-24 | +0.086 (n=81) | +0.025 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | 2024-25 | +0.143 (n=152) | +0.167 (n=36) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | 2025-26 (stress test) | +0.259 (n=94) | too few (13) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | 2023-24 | -0.006 (n=86) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | 2024-25 | -0.036 (n=152) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.020 (n=152) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | 2023-24 | +0.003 (n=85) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | 2024-25 | -0.036 (n=152) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.014 (n=152) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | 2023-24 | -0.005 (n=84) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | 2024-25 | -0.034 (n=152) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.003 (n=152) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | 2023-24 | +0.007 (n=83) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | 2024-25 | -0.038 (n=152) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.007 (n=150) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | 2023-24 | -0.007 (n=82) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | 2024-25 | -0.029 (n=152) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.010 (n=152) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | 2023-24 | -0.005 (n=81) | too few (9) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | 2024-25 | -0.031 (n=152) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | 2025-26 (stress test) | -0.004 (n=152) | too few (9) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | 2023-24 | -0.016 (n=86) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | 2024-25 | -0.011 (n=152) | -0.216 (n=20) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | 2025-26 (stress test) | -0.008 (n=152) | too few (11) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | 2023-24 | -0.006 (n=85) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | 2024-25 | -0.014 (n=152) | -0.258 (n=20) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | 2025-26 (stress test) | -0.004 (n=152) | too few (11) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | 2023-24 | -0.006 (n=84) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | 2024-25 | -0.013 (n=152) | -0.258 (n=20) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | 2025-26 (stress test) | +0.002 (n=152) | too few (11) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | 2023-24 | -0.002 (n=83) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | 2024-25 | -0.015 (n=152) | -0.288 (n=20) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | 2025-26 (stress test) | -0.002 (n=150) | too few (11) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | 2023-24 | -0.045 (n=82) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | 2024-25 | +0.009 (n=152) | -0.299 (n=20) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | 2025-26 (stress test) | +0.002 (n=152) | too few (11) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | 2023-24 | -0.026 (n=81) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | 2024-25 | -0.004 (n=152) | -0.273 (n=20) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | 2025-26 (stress test) | +0.015 (n=152) | too few (11) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | 2023-24 | -0.006 (n=86) | too few (12) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | 2024-25 | -0.022 (n=152) | too few (18) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | 2025-26 (stress test) | -0.015 (n=152) | too few (9) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | 2023-24 | +0.003 (n=85) | too few (12) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | 2024-25 | -0.022 (n=152) | too few (18) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | 2025-26 (stress test) | -0.009 (n=152) | too few (9) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | 2023-24 | -0.005 (n=84) | too few (12) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | 2024-25 | -0.020 (n=152) | too few (18) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | 2025-26 (stress test) | +0.002 (n=152) | too few (9) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | 2023-24 | +0.007 (n=83) | too few (12) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | 2024-25 | -0.024 (n=152) | too few (18) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | 2025-26 (stress test) | -0.002 (n=150) | too few (9) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | 2023-24 | -0.005 (n=82) | too few (12) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | 2024-25 | -0.015 (n=152) | too few (18) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | 2025-26 (stress test) | -0.005 (n=152) | too few (9) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | 2023-24 | -0.005 (n=81) | too few (12) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | 2024-25 | -0.018 (n=152) | too few (18) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | 2025-26 (stress test) | +0.002 (n=152) | too few (9) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2023-24 | -0.031 (n=86) | too few (17) | -0.085 (n=24) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2024-25 | -0.032 (n=152) | -0.154 (n=38) | -0.112 (n=49) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2025-26 (stress test) | -0.003 (n=152) | -0.069 (n=32) | -0.015 (n=43) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2023-24 | -0.042 (n=85) | too few (17) | -0.104 (n=24) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2024-25 | -0.033 (n=152) | -0.181 (n=38) | -0.124 (n=49) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2025-26 (stress test) | +0.000 (n=152) | -0.074 (n=32) | -0.027 (n=43) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2023-24 | -0.050 (n=84) | too few (17) | -0.097 (n=24) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2024-25 | -0.042 (n=152) | -0.214 (n=38) | -0.145 (n=49) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2025-26 (stress test) | +0.001 (n=152) | -0.073 (n=32) | -0.022 (n=43) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2023-24 | -0.072 (n=83) | too few (17) | -0.179 (n=23) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2024-25 | -0.030 (n=152) | -0.223 (n=38) | -0.135 (n=49) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.000 (n=150) | -0.096 (n=32) | -0.038 (n=42) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2023-24 | -0.054 (n=82) | too few (17) | -0.179 (n=23) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2024-25 | -0.029 (n=152) | -0.211 (n=38) | -0.162 (n=49) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.004 (n=152) | -0.200 (n=32) | -0.075 (n=43) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2023-24 | -0.034 (n=81) | too few (17) | -0.172 (n=23) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2024-25 | -0.028 (n=152) | -0.210 (n=38) | -0.123 (n=49) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2025-26 (stress test) | +0.004 (n=152) | -0.217 (n=32) | -0.113 (n=43) |
| GEM | Snowbird (SNOTEL) | 1 | 2023-24 | -0.059 (n=86) | -0.216 (n=28) | -0.063 (n=40) |
| GEM | Snowbird (SNOTEL) | 1 | 2024-25 | -0.025 (n=152) | -0.187 (n=38) | -0.089 (n=47) |
| GEM | Snowbird (SNOTEL) | 1 | 2025-26 (stress test) | -0.043 (n=152) | -0.269 (n=29) | -0.228 (n=28) |
| GEM | Snowbird (SNOTEL) | 2 | 2023-24 | -0.059 (n=85) | -0.269 (n=27) | -0.061 (n=39) |
| GEM | Snowbird (SNOTEL) | 2 | 2024-25 | -0.060 (n=152) | -0.296 (n=38) | -0.202 (n=47) |
| GEM | Snowbird (SNOTEL) | 2 | 2025-26 (stress test) | -0.048 (n=152) | -0.346 (n=29) | -0.288 (n=28) |
| GEM | Snowbird (SNOTEL) | 3 | 2023-24 | -0.061 (n=84) | -0.319 (n=27) | -0.092 (n=39) |
| GEM | Snowbird (SNOTEL) | 3 | 2024-25 | -0.042 (n=152) | -0.215 (n=38) | -0.159 (n=47) |
| GEM | Snowbird (SNOTEL) | 3 | 2025-26 (stress test) | -0.038 (n=152) | -0.317 (n=29) | -0.255 (n=28) |
| GEM | Snowbird (SNOTEL) | 4 | 2023-24 | -0.068 (n=83) | -0.308 (n=27) | -0.106 (n=39) |
| GEM | Snowbird (SNOTEL) | 4 | 2024-25 | -0.066 (n=152) | -0.378 (n=38) | -0.251 (n=47) |
| GEM | Snowbird (SNOTEL) | 4 | 2025-26 (stress test) | -0.027 (n=150) | -0.414 (n=28) | -0.330 (n=27) |
| GEM | Snowbird (SNOTEL) | 5 | 2023-24 | -0.105 (n=82) | -0.385 (n=27) | -0.163 (n=39) |
| GEM | Snowbird (SNOTEL) | 5 | 2024-25 | -0.050 (n=152) | -0.384 (n=38) | -0.249 (n=47) |
| GEM | Snowbird (SNOTEL) | 5 | 2025-26 (stress test) | -0.036 (n=152) | -0.459 (n=29) | -0.404 (n=28) |
| GEM | Snowbird (SNOTEL) | 6 | 2023-24 | -0.068 (n=81) | -0.306 (n=27) | -0.132 (n=38) |
| GEM | Snowbird (SNOTEL) | 6 | 2024-25 | -0.062 (n=152) | -0.368 (n=38) | -0.263 (n=47) |
| GEM | Snowbird (SNOTEL) | 6 | 2025-26 (stress test) | -0.045 (n=152) | -0.556 (n=29) | -0.480 (n=28) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | 2023-24 | -0.088 (n=86) | -0.275 (n=25) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | 2024-25 | -0.076 (n=152) | -0.251 (n=47) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | 2025-26 (stress test) | -0.044 (n=152) | -0.200 (n=31) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | 2023-24 | -0.079 (n=85) | -0.320 (n=24) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | 2024-25 | -0.072 (n=152) | -0.248 (n=47) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | 2025-26 (stress test) | -0.030 (n=152) | -0.138 (n=31) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | 2023-24 | -0.082 (n=84) | -0.302 (n=24) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | 2024-25 | -0.093 (n=152) | -0.298 (n=47) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | 2025-26 (stress test) | -0.047 (n=152) | -0.331 (n=31) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | 2023-24 | -0.059 (n=83) | -0.263 (n=24) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | 2024-25 | -0.092 (n=152) | -0.336 (n=47) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.053 (n=150) | -0.361 (n=31) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | 2023-24 | -0.126 (n=82) | -0.456 (n=24) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | 2024-25 | -0.120 (n=152) | -0.458 (n=47) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.012 (n=152) | -0.414 (n=31) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | 2023-24 | -0.112 (n=81) | -0.415 (n=24) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | 2024-25 | -0.080 (n=152) | -0.367 (n=47) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | 2025-26 (stress test) | -0.029 (n=152) | -0.484 (n=31) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 1 | 2023-24 | -0.132 (n=86) | -0.307 (n=36) | -0.288 (n=40) |
| GFS | Alta-Collins (stake, provisional) | 1 | 2024-25 | -0.125 (n=152) | -0.434 (n=45) | -0.416 (n=47) |
| GFS | Alta-Collins (stake, provisional) | 1 | 2025-26 (stress test) | -0.077 (n=152) | -0.434 (n=30) | -0.419 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 2 | 2023-24 | -0.155 (n=85) | -0.389 (n=35) | -0.354 (n=39) |
| GFS | Alta-Collins (stake, provisional) | 2 | 2024-25 | -0.130 (n=152) | -0.481 (n=45) | -0.454 (n=47) |
| GFS | Alta-Collins (stake, provisional) | 2 | 2025-26 (stress test) | -0.068 (n=152) | -0.427 (n=30) | -0.449 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 3 | 2023-24 | -0.161 (n=84) | -0.382 (n=35) | -0.351 (n=39) |
| GFS | Alta-Collins (stake, provisional) | 3 | 2024-25 | -0.155 (n=152) | -0.555 (n=45) | -0.530 (n=47) |
| GFS | Alta-Collins (stake, provisional) | 3 | 2025-26 (stress test) | -0.081 (n=152) | -0.503 (n=30) | -0.532 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 4 | 2023-24 | -0.233 (n=83) | -0.534 (n=35) | -0.493 (n=39) |
| GFS | Alta-Collins (stake, provisional) | 4 | 2024-25 | -0.209 (n=152) | -0.691 (n=45) | -0.663 (n=47) |
| GFS | Alta-Collins (stake, provisional) | 4 | 2025-26 (stress test) | -0.157 (n=152) | -0.824 (n=30) | -0.846 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 5 | 2023-24 | -0.228 (n=82) | -0.541 (n=35) | -0.497 (n=39) |
| GFS | Alta-Collins (stake, provisional) | 5 | 2024-25 | -0.235 (n=152) | -0.758 (n=45) | -0.725 (n=47) |
| GFS | Alta-Collins (stake, provisional) | 5 | 2025-26 (stress test) | -0.163 (n=152) | -0.856 (n=30) | -0.876 (n=28) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | 2023-24 | -0.078 (n=86) | -0.240 (n=31) | -0.139 (n=40) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | 2024-25 | -0.099 (n=152) | -0.366 (n=42) | -0.320 (n=47) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | 2025-26 (stress test) | -0.057 (n=152) | -0.311 (n=29) | -0.284 (n=28) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | 2023-24 | -0.086 (n=85) | -0.285 (n=31) | -0.165 (n=39) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | 2024-25 | -0.101 (n=152) | -0.414 (n=42) | -0.348 (n=47) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | 2025-26 (stress test) | -0.050 (n=152) | -0.333 (n=29) | -0.313 (n=28) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | 2023-24 | -0.095 (n=84) | -0.318 (n=30) | -0.177 (n=39) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | 2024-25 | -0.118 (n=152) | -0.471 (n=42) | -0.406 (n=47) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | 2025-26 (stress test) | -0.053 (n=152) | -0.418 (n=29) | -0.364 (n=28) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | 2023-24 | -0.165 (n=83) | -0.466 (n=30) | -0.321 (n=39) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | 2024-25 | -0.183 (n=152) | -0.640 (n=42) | -0.566 (n=47) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | 2025-26 (stress test) | -0.139 (n=152) | -0.758 (n=29) | -0.695 (n=28) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | 2023-24 | -0.167 (n=82) | -0.479 (n=30) | -0.327 (n=39) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | 2024-25 | -0.206 (n=152) | -0.710 (n=42) | -0.624 (n=47) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | 2025-26 (stress test) | -0.147 (n=152) | -0.801 (n=29) | -0.740 (n=28) |
| GFS | Berthoud Summit (SNOTEL) | 1 | 2023-24 | -0.017 (n=86) | too few (16) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | 2024-25 | -0.054 (n=152) | -0.238 (n=30) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | 2025-26 (stress test) | -0.037 (n=152) | too few (18) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | 2023-24 | -0.021 (n=85) | too few (16) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | 2024-25 | -0.054 (n=152) | -0.251 (n=30) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | 2025-26 (stress test) | -0.041 (n=152) | too few (18) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | 2023-24 | -0.008 (n=84) | too few (16) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | 2024-25 | -0.057 (n=152) | -0.283 (n=30) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | 2025-26 (stress test) | -0.037 (n=152) | too few (18) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | 2023-24 | -0.076 (n=83) | too few (16) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | 2024-25 | -0.112 (n=152) | -0.420 (n=30) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | 2025-26 (stress test) | -0.074 (n=152) | too few (18) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | 2023-24 | -0.091 (n=82) | too few (16) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | 2024-25 | -0.117 (n=152) | -0.435 (n=30) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | 2025-26 (stress test) | -0.080 (n=152) | too few (18) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | 2024-25 | -0.030 (n=152) | -0.196 (n=29) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.036 (n=152) | -0.302 (n=22) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | 2024-25 | -0.038 (n=152) | -0.241 (n=29) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.048 (n=152) | -0.372 (n=22) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | 2024-25 | -0.048 (n=152) | -0.307 (n=29) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.036 (n=152) | -0.346 (n=22) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | 2024-25 | -0.093 (n=152) | -0.416 (n=29) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.091 (n=152) | -0.540 (n=22) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | 2024-25 | -0.095 (n=152) | -0.425 (n=29) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.098 (n=152) | -0.573 (n=22) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | 2023-24 | -0.002 (n=86) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | 2024-25 | -0.011 (n=152) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | 2025-26 (stress test) | -0.011 (n=152) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | 2023-24 | +0.021 (n=85) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | 2024-25 | -0.011 (n=152) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | 2025-26 (stress test) | -0.013 (n=152) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | 2023-24 | +0.012 (n=84) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | 2024-25 | -0.023 (n=152) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | 2025-26 (stress test) | -0.016 (n=152) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | 2023-24 | -0.038 (n=83) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | 2024-25 | -0.060 (n=152) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | 2025-26 (stress test) | -0.042 (n=152) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | 2023-24 | -0.048 (n=82) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | 2024-25 | -0.062 (n=152) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | 2025-26 (stress test) | -0.046 (n=152) | too few (9) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | 2023-24 | -0.005 (n=86) | -0.100 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | 2024-25 | -0.004 (n=152) | -0.189 (n=36) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | 2025-26 (stress test) | -0.025 (n=94) | too few (13) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | 2023-24 | +0.012 (n=85) | -0.037 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | 2024-25 | +0.001 (n=152) | -0.187 (n=36) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | 2025-26 (stress test) | -0.037 (n=94) | too few (13) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | 2023-24 | +0.005 (n=84) | -0.067 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | 2024-25 | -0.018 (n=152) | -0.250 (n=36) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | 2025-26 (stress test) | -0.034 (n=94) | too few (13) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | 2023-24 | -0.047 (n=83) | -0.208 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | 2024-25 | -0.109 (n=152) | -0.438 (n=36) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | 2025-26 (stress test) | -0.100 (n=94) | too few (13) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | 2023-24 | -0.085 (n=82) | -0.290 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | 2024-25 | -0.121 (n=152) | -0.464 (n=36) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | 2025-26 (stress test) | -0.102 (n=94) | too few (13) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | 2023-24 | -0.004 (n=86) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | 2024-25 | -0.034 (n=152) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.017 (n=152) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | 2023-24 | +0.012 (n=85) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | 2024-25 | -0.035 (n=152) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.021 (n=152) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | 2023-24 | +0.002 (n=84) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | 2024-25 | -0.039 (n=152) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.022 (n=152) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | 2023-24 | -0.038 (n=83) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | 2024-25 | -0.082 (n=152) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.049 (n=152) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | 2023-24 | -0.054 (n=82) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | 2024-25 | -0.088 (n=152) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.053 (n=152) | too few (9) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | 2023-24 | +0.030 (n=86) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | 2024-25 | +0.019 (n=152) | -0.087 (n=20) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | 2025-26 (stress test) | +0.027 (n=152) | too few (11) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | 2023-24 | +0.023 (n=85) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | 2024-25 | +0.011 (n=152) | -0.142 (n=20) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | 2025-26 (stress test) | +0.015 (n=152) | too few (11) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | 2023-24 | +0.047 (n=84) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | 2024-25 | +0.000 (n=152) | -0.220 (n=20) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | 2025-26 (stress test) | +0.027 (n=152) | too few (11) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | 2023-24 | -0.023 (n=83) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | 2024-25 | -0.044 (n=152) | -0.347 (n=20) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | 2025-26 (stress test) | -0.028 (n=152) | too few (11) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | 2023-24 | -0.050 (n=82) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | 2024-25 | -0.047 (n=152) | -0.376 (n=20) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | 2025-26 (stress test) | -0.035 (n=152) | too few (11) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | 2023-24 | -0.004 (n=86) | too few (12) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | 2024-25 | -0.020 (n=152) | too few (18) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | 2025-26 (stress test) | -0.012 (n=152) | too few (9) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | 2023-24 | +0.012 (n=85) | too few (12) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | 2024-25 | -0.021 (n=152) | too few (18) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | 2025-26 (stress test) | -0.016 (n=152) | too few (9) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | 2023-24 | +0.002 (n=84) | too few (12) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | 2024-25 | -0.025 (n=152) | too few (18) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | 2025-26 (stress test) | -0.017 (n=152) | too few (9) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | 2023-24 | -0.038 (n=83) | too few (12) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | 2024-25 | -0.068 (n=152) | too few (18) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | 2025-26 (stress test) | -0.044 (n=152) | too few (9) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | 2023-24 | -0.053 (n=82) | too few (12) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | 2024-25 | -0.074 (n=152) | too few (18) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | 2025-26 (stress test) | -0.048 (n=152) | too few (9) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2023-24 | +0.014 (n=86) | too few (17) | -0.020 (n=24) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2024-25 | +0.020 (n=152) | +0.008 (n=38) | +0.007 (n=49) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2025-26 (stress test) | +0.021 (n=152) | +0.042 (n=32) | +0.072 (n=43) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2023-24 | +0.016 (n=85) | too few (17) | +0.005 (n=24) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2024-25 | +0.027 (n=152) | -0.031 (n=38) | -0.005 (n=49) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2025-26 (stress test) | +0.014 (n=152) | +0.011 (n=32) | +0.046 (n=43) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2023-24 | +0.020 (n=84) | too few (17) | -0.000 (n=24) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2024-25 | +0.006 (n=152) | -0.096 (n=38) | -0.037 (n=49) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2025-26 (stress test) | +0.012 (n=152) | -0.048 (n=32) | +0.023 (n=43) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2023-24 | -0.039 (n=83) | too few (17) | -0.114 (n=23) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2024-25 | -0.098 (n=152) | -0.387 (n=38) | -0.279 (n=49) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.084 (n=152) | -0.368 (n=32) | -0.211 (n=43) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2023-24 | -0.072 (n=82) | too few (17) | -0.158 (n=23) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2024-25 | -0.109 (n=152) | -0.422 (n=38) | -0.307 (n=49) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.092 (n=152) | -0.421 (n=32) | -0.253 (n=43) |
| GFS | Snowbird (SNOTEL) | 1 | 2023-24 | -0.042 (n=86) | -0.220 (n=28) | -0.031 (n=40) |
| GFS | Snowbird (SNOTEL) | 1 | 2024-25 | -0.063 (n=152) | -0.298 (n=38) | -0.201 (n=47) |
| GFS | Snowbird (SNOTEL) | 1 | 2025-26 (stress test) | -0.051 (n=152) | -0.285 (n=29) | -0.237 (n=28) |
| GFS | Snowbird (SNOTEL) | 2 | 2023-24 | -0.047 (n=85) | -0.276 (n=27) | -0.050 (n=39) |
| GFS | Snowbird (SNOTEL) | 2 | 2024-25 | -0.065 (n=152) | -0.349 (n=38) | -0.229 (n=47) |
| GFS | Snowbird (SNOTEL) | 2 | 2025-26 (stress test) | -0.044 (n=152) | -0.302 (n=29) | -0.266 (n=28) |
| GFS | Snowbird (SNOTEL) | 3 | 2023-24 | -0.058 (n=84) | -0.312 (n=27) | -0.061 (n=39) |
| GFS | Snowbird (SNOTEL) | 3 | 2024-25 | -0.082 (n=152) | -0.397 (n=38) | -0.286 (n=47) |
| GFS | Snowbird (SNOTEL) | 3 | 2025-26 (stress test) | -0.047 (n=152) | -0.369 (n=29) | -0.317 (n=28) |
| GFS | Snowbird (SNOTEL) | 4 | 2023-24 | -0.129 (n=83) | -0.473 (n=27) | -0.205 (n=39) |
| GFS | Snowbird (SNOTEL) | 4 | 2024-25 | -0.146 (n=152) | -0.573 (n=38) | -0.446 (n=47) |
| GFS | Snowbird (SNOTEL) | 4 | 2025-26 (stress test) | -0.133 (n=152) | -0.710 (n=29) | -0.649 (n=28) |
| GFS | Snowbird (SNOTEL) | 5 | 2023-24 | -0.130 (n=82) | -0.484 (n=27) | -0.212 (n=39) |
| GFS | Snowbird (SNOTEL) | 5 | 2024-25 | -0.169 (n=152) | -0.637 (n=38) | -0.505 (n=47) |
| GFS | Snowbird (SNOTEL) | 5 | 2025-26 (stress test) | -0.141 (n=152) | -0.756 (n=29) | -0.693 (n=28) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | 2023-24 | -0.081 (n=86) | -0.288 (n=25) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | 2024-25 | -0.120 (n=152) | -0.356 (n=47) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | 2025-26 (stress test) | -0.075 (n=152) | -0.323 (n=31) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | 2023-24 | -0.063 (n=85) | -0.229 (n=24) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | 2024-25 | -0.117 (n=152) | -0.360 (n=47) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | 2025-26 (stress test) | -0.087 (n=152) | -0.378 (n=31) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | 2023-24 | -0.089 (n=84) | -0.338 (n=24) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | 2024-25 | -0.136 (n=152) | -0.431 (n=47) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | 2025-26 (stress test) | -0.074 (n=152) | -0.398 (n=31) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | 2023-24 | -0.150 (n=83) | -0.460 (n=24) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | 2024-25 | -0.201 (n=152) | -0.578 (n=47) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.156 (n=152) | -0.659 (n=31) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | 2023-24 | -0.180 (n=82) | -0.529 (n=24) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | 2024-25 | -0.210 (n=152) | -0.608 (n=47) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.157 (n=152) | -0.649 (n=31) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 1 | 2024-25 | -0.043 (n=152) | -0.223 (n=45) | -0.200 (n=47) |
| Blend | Alta-Collins (stake, provisional) | 1 | 2025-26 (stress test) | -0.010 (n=152) | -0.189 (n=30) | -0.206 (n=28) |
| Blend | Alta-Collins (stake, provisional) | 2 | 2024-25 | -0.053 (n=152) | -0.294 (n=45) | -0.266 (n=47) |
| Blend | Alta-Collins (stake, provisional) | 2 | 2025-26 (stress test) | -0.026 (n=152) | -0.289 (n=30) | -0.302 (n=28) |
| Blend | Alta-Collins (stake, provisional) | 3 | 2024-25 | -0.037 (n=152) | -0.259 (n=45) | -0.239 (n=47) |
| Blend | Alta-Collins (stake, provisional) | 3 | 2025-26 (stress test) | -0.033 (n=152) | -0.368 (n=30) | -0.415 (n=28) |
| Blend | Alta-Collins (stake, provisional) | 4 | 2024-25 | -0.046 (n=152) | -0.310 (n=45) | -0.284 (n=47) |
| Blend | Alta-Collins (stake, provisional) | 4 | 2025-26 (stress test) | -0.031 (n=152) | -0.423 (n=30) | -0.472 (n=28) |
| Blend | Alta-Collins (stake, provisional) | 5 | 2024-25 | -0.052 (n=152) | -0.360 (n=45) | -0.323 (n=47) |
| Blend | Alta-Collins (stake, provisional) | 5 | 2025-26 (stress test) | -0.022 (n=152) | -0.436 (n=30) | -0.512 (n=28) |
| Blend | Alta-Collins (stake, provisional) | 6 | 2024-25 | too few (7) | too few (2) | too few (2) |
| Blend | Alta-Collins (stake, provisional) | 6 | 2025-26 (stress test) | too few (7) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | 2024-25 | -0.015 (n=152) | -0.141 (n=42) | -0.100 (n=47) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | 2025-26 (stress test) | +0.007 (n=152) | -0.097 (n=29) | -0.090 (n=28) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | 2024-25 | -0.027 (n=152) | -0.218 (n=42) | -0.168 (n=47) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | 2025-26 (stress test) | -0.008 (n=152) | -0.231 (n=29) | -0.172 (n=28) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | 2024-25 | -0.009 (n=152) | -0.181 (n=42) | -0.138 (n=47) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | 2025-26 (stress test) | -0.016 (n=152) | -0.329 (n=29) | -0.289 (n=28) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | 2024-25 | -0.018 (n=152) | -0.222 (n=42) | -0.180 (n=47) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | 2025-26 (stress test) | -0.015 (n=152) | -0.366 (n=29) | -0.337 (n=28) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | 2024-25 | -0.026 (n=152) | -0.293 (n=42) | -0.224 (n=47) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | 2025-26 (stress test) | -0.004 (n=152) | -0.385 (n=29) | -0.374 (n=28) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | 2024-25 | +0.001 (n=152) | -0.277 (n=42) | -0.216 (n=47) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | 2025-26 (stress test) | +0.004 (n=152) | -0.392 (n=29) | -0.397 (n=28) |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2024-25 | -0.035 (n=152) | -0.207 (n=30) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | 2025-26 (stress test) | -0.014 (n=152) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2024-25 | -0.029 (n=152) | -0.233 (n=30) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | 2025-26 (stress test) | -0.011 (n=152) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2024-25 | -0.022 (n=152) | -0.231 (n=30) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | 2025-26 (stress test) | -0.001 (n=152) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2024-25 | -0.023 (n=152) | -0.254 (n=30) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | 2025-26 (stress test) | -0.007 (n=152) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2024-25 | -0.027 (n=152) | -0.261 (n=30) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | 2025-26 (stress test) | -0.001 (n=152) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2024-25 | -0.022 (n=152) | -0.254 (n=30) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | 2025-26 (stress test) | +0.003 (n=152) | too few (18) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | 2024-25 | -0.063 (n=152) | -0.289 (n=29) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | 2025-26 (stress test) | -0.058 (n=152) | -0.363 (n=22) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | 2024-25 | -0.069 (n=152) | -0.305 (n=29) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | 2025-26 (stress test) | -0.075 (n=152) | -0.429 (n=22) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | 2024-25 | -0.070 (n=152) | -0.325 (n=29) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | 2025-26 (stress test) | -0.074 (n=152) | -0.442 (n=22) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | 2024-25 | -0.070 (n=152) | -0.337 (n=29) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | 2025-26 (stress test) | -0.077 (n=152) | -0.458 (n=22) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | 2024-25 | -0.071 (n=152) | -0.360 (n=29) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | 2025-26 (stress test) | -0.079 (n=152) | -0.497 (n=22) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | 2024-25 | -0.071 (n=152) | -0.369 (n=29) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | 2025-26 (stress test) | -0.079 (n=152) | -0.518 (n=22) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | 2024-25 | +0.008 (n=152) | too few (19) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | 2025-26 (stress test) | +0.004 (n=152) | too few (9) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | 2024-25 | +0.000 (n=152) | too few (19) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | 2025-26 (stress test) | -0.010 (n=152) | too few (9) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | 2024-25 | +0.002 (n=152) | too few (19) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | 2025-26 (stress test) | -0.006 (n=152) | too few (9) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | 2024-25 | -0.001 (n=152) | too few (19) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | 2025-26 (stress test) | -0.010 (n=152) | too few (9) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | 2024-25 | -0.001 (n=152) | too few (19) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | 2025-26 (stress test) | -0.010 (n=152) | too few (9) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | 2024-25 | -0.005 (n=152) | too few (19) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | 2025-26 (stress test) | -0.010 (n=152) | too few (9) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | 2024-25 | +0.022 (n=152) | -0.125 (n=36) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | 2025-26 (stress test) | +0.029 (n=94) | too few (13) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | 2024-25 | -0.011 (n=152) | -0.224 (n=36) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | 2025-26 (stress test) | +0.003 (n=94) | too few (13) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | 2024-25 | -0.010 (n=152) | -0.247 (n=36) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | 2025-26 (stress test) | +0.007 (n=94) | too few (13) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | 2024-25 | -0.016 (n=152) | -0.281 (n=36) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | 2025-26 (stress test) | +0.015 (n=94) | too few (13) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | 2024-25 | -0.016 (n=152) | -0.306 (n=36) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | 2025-26 (stress test) | +0.010 (n=94) | too few (13) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | 2024-25 | -0.010 (n=152) | -0.328 (n=36) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | 2025-26 (stress test) | +0.004 (n=94) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2024-25 | -0.009 (n=152) | too few (19) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | 2025-26 (stress test) | +0.015 (n=152) | too few (9) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2024-25 | -0.014 (n=152) | too few (19) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | 2025-26 (stress test) | +0.008 (n=152) | too few (9) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2024-25 | -0.008 (n=152) | too few (19) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | 2025-26 (stress test) | +0.017 (n=152) | too few (9) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2024-25 | -0.012 (n=152) | too few (19) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | 2025-26 (stress test) | +0.011 (n=152) | too few (9) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2024-25 | -0.013 (n=152) | too few (19) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | 2025-26 (stress test) | +0.015 (n=152) | too few (9) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2024-25 | -0.014 (n=152) | too few (19) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | 2025-26 (stress test) | +0.017 (n=152) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | 2024-25 | -0.014 (n=152) | -0.194 (n=20) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | 2025-26 (stress test) | +0.005 (n=152) | too few (11) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | 2024-25 | -0.020 (n=152) | -0.227 (n=20) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | 2025-26 (stress test) | -0.012 (n=152) | too few (11) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | 2024-25 | -0.021 (n=152) | -0.252 (n=20) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | 2025-26 (stress test) | -0.011 (n=152) | too few (11) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | 2024-25 | -0.021 (n=152) | -0.261 (n=20) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | 2025-26 (stress test) | -0.014 (n=152) | too few (11) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | 2024-25 | -0.023 (n=152) | -0.297 (n=20) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | 2025-26 (stress test) | -0.016 (n=152) | too few (11) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | 2024-25 | -0.023 (n=152) | -0.313 (n=20) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | 2025-26 (stress test) | -0.015 (n=152) | too few (11) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | 2024-25 | +0.005 (n=152) | too few (18) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | 2025-26 (stress test) | +0.021 (n=152) | too few (9) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | 2024-25 | -0.000 (n=152) | too few (18) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | 2025-26 (stress test) | +0.013 (n=152) | too few (9) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | 2024-25 | +0.005 (n=152) | too few (18) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | 2025-26 (stress test) | +0.022 (n=152) | too few (9) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | 2024-25 | +0.001 (n=152) | too few (18) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | 2025-26 (stress test) | +0.016 (n=152) | too few (9) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | 2024-25 | +0.001 (n=152) | too few (18) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | 2025-26 (stress test) | +0.021 (n=152) | too few (9) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | 2024-25 | -0.000 (n=152) | too few (18) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | 2025-26 (stress test) | +0.022 (n=152) | too few (9) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2024-25 | +0.065 (n=152) | +0.125 (n=38) | +0.112 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2025-26 (stress test) | +0.079 (n=152) | +0.194 (n=32) | +0.167 (n=43) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2024-25 | +0.033 (n=152) | +0.001 (n=38) | +0.022 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | 2025-26 (stress test) | +0.028 (n=152) | +0.031 (n=32) | +0.066 (n=43) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2024-25 | +0.038 (n=152) | -0.026 (n=38) | +0.024 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | 2025-26 (stress test) | +0.037 (n=152) | +0.001 (n=32) | +0.064 (n=43) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2024-25 | +0.034 (n=152) | -0.073 (n=38) | +0.000 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | 2025-26 (stress test) | +0.047 (n=152) | +0.006 (n=32) | +0.090 (n=43) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2024-25 | +0.032 (n=152) | -0.118 (n=38) | -0.037 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | 2025-26 (stress test) | +0.049 (n=152) | -0.054 (n=32) | +0.049 (n=43) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2024-25 | +0.041 (n=152) | -0.113 (n=38) | -0.020 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2025-26 (stress test) | +0.047 (n=152) | -0.155 (n=32) | -0.042 (n=43) |
| Blend | Snowbird (SNOTEL) | 1 | 2024-25 | +0.021 (n=152) | -0.073 (n=38) | +0.020 (n=47) |
| Blend | Snowbird (SNOTEL) | 1 | 2025-26 (stress test) | +0.013 (n=152) | -0.055 (n=29) | -0.043 (n=28) |
| Blend | Snowbird (SNOTEL) | 2 | 2024-25 | +0.009 (n=152) | -0.161 (n=38) | -0.049 (n=47) |
| Blend | Snowbird (SNOTEL) | 2 | 2025-26 (stress test) | -0.002 (n=152) | -0.175 (n=29) | -0.125 (n=28) |
| Blend | Snowbird (SNOTEL) | 3 | 2024-25 | +0.027 (n=152) | -0.128 (n=38) | -0.019 (n=47) |
| Blend | Snowbird (SNOTEL) | 3 | 2025-26 (stress test) | -0.010 (n=152) | -0.260 (n=29) | -0.243 (n=28) |
| Blend | Snowbird (SNOTEL) | 4 | 2024-25 | +0.018 (n=152) | -0.158 (n=38) | -0.061 (n=47) |
| Blend | Snowbird (SNOTEL) | 4 | 2025-26 (stress test) | -0.009 (n=152) | -0.324 (n=29) | -0.291 (n=28) |
| Blend | Snowbird (SNOTEL) | 5 | 2024-25 | +0.011 (n=152) | -0.206 (n=38) | -0.105 (n=47) |
| Blend | Snowbird (SNOTEL) | 5 | 2025-26 (stress test) | +0.002 (n=152) | -0.339 (n=29) | -0.328 (n=28) |
| Blend | Snowbird (SNOTEL) | 6 | 2024-25 | +0.037 (n=152) | -0.176 (n=38) | -0.097 (n=47) |
| Blend | Snowbird (SNOTEL) | 6 | 2025-26 (stress test) | +0.010 (n=152) | -0.332 (n=29) | -0.350 (n=28) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2024-25 | -0.058 (n=152) | -0.229 (n=47) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | 2025-26 (stress test) | -0.055 (n=152) | -0.305 (n=31) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2024-25 | -0.076 (n=152) | -0.292 (n=47) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | 2025-26 (stress test) | -0.060 (n=152) | -0.329 (n=31) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2024-25 | -0.071 (n=152) | -0.288 (n=47) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | 2025-26 (stress test) | -0.059 (n=152) | -0.369 (n=31) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2024-25 | -0.067 (n=152) | -0.301 (n=47) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | 2025-26 (stress test) | -0.067 (n=152) | -0.441 (n=31) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2024-25 | -0.071 (n=152) | -0.343 (n=47) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | 2025-26 (stress test) | -0.063 (n=152) | -0.438 (n=31) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2024-25 | -0.066 (n=152) | -0.364 (n=47) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | 2025-26 (stress test) | -0.057 (n=152) | -0.493 (n=31) | too few (0) |

### By 700 hPa flow direction (all seasons)

| model | series | lead | dbin | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | E | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | N | -0.053 (n=39) | too few (5) | too few (7) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | NE | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | NW | -0.173 (n=95) | -0.568 (n=28) | -0.529 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | S | -0.143 (n=26) | too few (6) | too few (6) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | SW | -0.148 (n=101) | -0.590 (n=28) | -0.565 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | W | -0.319 (n=93) | -0.752 (n=39) | -0.786 (n=37) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | E | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | N | -0.057 (n=39) | too few (5) | too few (7) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | NE | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | NW | -0.176 (n=95) | -0.583 (n=28) | -0.537 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | S | -0.106 (n=25) | too few (5) | too few (5) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | SW | -0.142 (n=101) | -0.548 (n=28) | -0.521 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | W | -0.318 (n=93) | -0.738 (n=39) | -0.767 (n=37) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | E | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | N | -0.044 (n=39) | too few (5) | too few (7) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | NE | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | NW | -0.176 (n=95) | -0.585 (n=28) | -0.543 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | S | -0.071 (n=24) | too few (4) | too few (4) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | SW | -0.164 (n=101) | -0.636 (n=28) | -0.608 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | W | -0.326 (n=93) | -0.767 (n=39) | -0.798 (n=37) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | E | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | N | -0.036 (n=39) | too few (5) | too few (7) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | NE | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | NW | -0.174 (n=95) | -0.586 (n=28) | -0.536 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | S | -0.056 (n=24) | too few (4) | too few (4) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | SW | -0.148 (n=101) | -0.626 (n=28) | -0.604 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | W | -0.324 (n=92) | -0.764 (n=38) | -0.795 (n=36) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | E | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | N | -0.034 (n=39) | too few (5) | too few (7) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | NE | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | NW | -0.162 (n=95) | -0.563 (n=28) | -0.526 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | S | -0.045 (n=24) | too few (4) | too few (4) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | SW | -0.138 (n=100) | -0.624 (n=27) | -0.598 (n=29) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | W | -0.326 (n=92) | -0.776 (n=38) | -0.795 (n=36) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | N | -0.063 (n=39) | too few (6) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | NW | -0.181 (n=93) | -0.643 (n=24) | -0.535 (n=29) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | S | -0.064 (n=27) | too few (5) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | SW | -0.117 (n=99) | -0.530 (n=25) | -0.390 (n=34) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | W | -0.230 (n=94) | -0.589 (n=36) | -0.579 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | N | -0.069 (n=39) | too few (6) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | NW | -0.193 (n=93) | -0.684 (n=24) | -0.565 (n=29) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | S | -0.037 (n=26) | too few (4) | too few (6) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | SW | -0.106 (n=99) | -0.483 (n=25) | -0.339 (n=34) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | W | -0.234 (n=94) | -0.597 (n=36) | -0.575 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | N | -0.050 (n=39) | too few (6) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | NW | -0.191 (n=93) | -0.685 (n=24) | -0.571 (n=29) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | S | -0.016 (n=25) | too few (3) | too few (5) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | SW | -0.132 (n=99) | -0.552 (n=25) | -0.418 (n=34) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | W | -0.242 (n=94) | -0.639 (n=36) | -0.609 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | N | -0.045 (n=39) | too few (6) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | NW | -0.186 (n=93) | -0.680 (n=24) | -0.555 (n=29) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | S | +0.004 (n=25) | too few (3) | too few (5) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | SW | -0.120 (n=98) | -0.593 (n=25) | -0.450 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | W | -0.246 (n=94) | -0.627 (n=36) | -0.610 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | N | -0.049 (n=39) | too few (6) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | NW | -0.172 (n=93) | -0.642 (n=24) | -0.537 (n=29) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | S | -0.003 (n=25) | too few (3) | too few (5) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | SW | -0.103 (n=97) | -0.529 (n=25) | -0.420 (n=32) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | W | -0.260 (n=94) | -0.673 (n=36) | -0.643 (n=33) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | N | -0.057 (n=39) | too few (6) | too few (7) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | NW | -0.183 (n=92) | -0.701 (n=23) | -0.587 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | S | +0.046 (n=25) | too few (3) | too few (5) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | SW | -0.104 (n=97) | -0.562 (n=25) | -0.401 (n=32) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | W | -0.245 (n=94) | -0.647 (n=36) | -0.628 (n=33) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | E | too few (5) | too few (2) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | N | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | NW | -0.053 (n=74) | too few (12) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | SE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | SW | too few (11) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | W | -0.071 (n=272) | -0.258 (n=47) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | E | too few (5) | too few (2) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | N | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | NW | -0.059 (n=74) | too few (12) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | SE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | SW | too few (11) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | W | -0.068 (n=271) | -0.263 (n=47) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | E | too few (5) | too few (2) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | N | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | NW | -0.058 (n=74) | too few (12) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | SE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | SW | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | W | -0.071 (n=271) | -0.292 (n=47) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | E | too few (5) | too few (2) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | N | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | NW | -0.038 (n=74) | too few (12) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | SE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | SW | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | W | -0.071 (n=270) | -0.324 (n=47) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | E | too few (5) | too few (2) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | N | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | NW | -0.036 (n=74) | too few (12) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | SE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | SW | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | W | -0.061 (n=269) | -0.296 (n=46) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | E | too few (5) | too few (2) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | N | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | NW | -0.015 (n=74) | too few (12) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | SE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | SW | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | W | -0.059 (n=268) | -0.335 (n=46) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | N | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | NW | -0.022 (n=88) | too few (7) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | S | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | SW | -0.063 (n=89) | too few (19) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | W | -0.075 (n=113) | -0.356 (n=23) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | N | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | NW | -0.024 (n=88) | too few (7) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | S | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | SW | -0.069 (n=89) | too few (19) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | W | -0.073 (n=113) | -0.359 (n=23) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | N | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | NW | -0.021 (n=88) | too few (7) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | S | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | SW | -0.084 (n=89) | too few (19) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | W | -0.093 (n=113) | -0.405 (n=23) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | N | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | NW | -0.023 (n=88) | too few (7) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | S | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | SW | -0.075 (n=89) | too few (19) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | W | -0.081 (n=113) | -0.393 (n=23) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | N | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | NW | -0.019 (n=88) | too few (7) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | S | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | SW | -0.063 (n=89) | too few (19) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | W | -0.088 (n=113) | -0.429 (n=23) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | N | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | NW | -0.002 (n=88) | too few (7) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | S | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | SW | -0.049 (n=89) | too few (19) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | W | -0.079 (n=113) | -0.450 (n=23) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | E | too few (3) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | N | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | NW | +0.000 (n=105) | too few (5) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | S | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | SE | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | SW | +0.008 (n=48) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | W | -0.024 (n=200) | -0.176 (n=27) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | E | too few (3) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | N | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | NW | +0.005 (n=105) | too few (5) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | S | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | SE | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | SW | +0.018 (n=47) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | W | -0.022 (n=200) | -0.188 (n=27) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | E | too few (3) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | N | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | NW | -0.000 (n=105) | too few (5) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | SE | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | SW | +0.025 (n=47) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | W | -0.023 (n=200) | -0.175 (n=27) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | E | too few (3) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | N | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | NW | +0.005 (n=105) | too few (5) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | SE | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | SW | +0.030 (n=47) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | W | -0.033 (n=199) | -0.225 (n=27) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | E | too few (3) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | N | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | NW | +0.012 (n=105) | too few (5) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | SE | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | SW | +0.022 (n=47) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | W | -0.019 (n=198) | -0.208 (n=27) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | E | too few (3) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | N | too few (4) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | NW | +0.022 (n=105) | too few (5) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | SE | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | SW | +0.037 (n=47) | too few (1) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | W | -0.023 (n=197) | -0.255 (n=27) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | E | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | N | too few (14) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | NE | too few (5) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | NW | -0.038 (n=47) | too few (6) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | S | too few (5) | too few (3) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | SW | -0.031 (n=95) | too few (17) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | W | -0.071 (n=146) | -0.288 (n=40) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | E | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | N | too few (14) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | NE | too few (5) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | NW | -0.037 (n=47) | too few (6) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | S | too few (5) | too few (3) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | SW | -0.026 (n=94) | too few (16) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | W | -0.069 (n=146) | -0.308 (n=40) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | E | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | N | too few (14) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | NE | too few (5) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | NW | -0.051 (n=47) | too few (6) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | S | too few (4) | too few (3) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | SW | -0.026 (n=94) | too few (16) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | W | -0.059 (n=146) | -0.288 (n=40) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | E | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | N | too few (14) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | NE | too few (5) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | NW | -0.045 (n=47) | too few (6) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | S | too few (4) | too few (3) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | SW | -0.025 (n=93) | too few (15) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | W | -0.076 (n=146) | -0.355 (n=40) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | E | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | N | too few (14) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | NE | too few (5) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | NW | -0.020 (n=47) | too few (6) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | S | too few (4) | too few (3) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | SW | +0.001 (n=92) | too few (15) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | W | -0.071 (n=146) | -0.352 (n=40) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | E | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | N | too few (14) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | NE | too few (5) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | NW | -0.018 (n=47) | too few (6) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | S | too few (4) | too few (3) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | SW | +0.028 (n=92) | too few (15) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | W | -0.094 (n=145) | -0.410 (n=40) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | NW | -0.019 (n=96) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | SW | +0.026 (n=28) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | W | -0.017 (n=231) | -0.201 (n=26) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | NW | -0.017 (n=96) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | SW | +0.017 (n=27) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | W | -0.020 (n=231) | -0.235 (n=26) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | NW | -0.016 (n=96) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | SW | +0.046 (n=27) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | W | -0.023 (n=231) | -0.267 (n=26) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | NW | -0.011 (n=96) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | SW | +0.048 (n=27) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | W | -0.025 (n=230) | -0.293 (n=26) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | NW | -0.012 (n=96) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | SW | +0.034 (n=27) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | W | -0.008 (n=229) | -0.272 (n=26) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | NW | +0.007 (n=96) | too few (7) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | SW | +0.056 (n=27) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | W | -0.015 (n=228) | -0.341 (n=26) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | E | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | N | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | NE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | NW | -0.003 (n=103) | too few (5) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | S | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | SE | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | SW | +0.016 (n=112) | too few (14) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | W | -0.022 (n=135) | -0.156 (n=23) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | E | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | N | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | NE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | NW | -0.003 (n=103) | too few (5) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | S | too few (8) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | SE | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | SW | +0.018 (n=112) | too few (14) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | W | -0.015 (n=135) | -0.131 (n=23) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | E | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | N | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | NE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | NW | -0.000 (n=103) | too few (5) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | S | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | SE | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | SW | -0.003 (n=112) | too few (14) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | W | -0.031 (n=135) | -0.177 (n=23) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | E | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | N | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | NE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | NW | +0.002 (n=103) | too few (5) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | S | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | SE | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | SW | +0.002 (n=111) | too few (14) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | W | -0.015 (n=135) | -0.146 (n=23) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | E | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | N | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | NE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | NW | -0.000 (n=103) | too few (5) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | S | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | SE | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | SW | +0.004 (n=111) | too few (14) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | W | -0.013 (n=134) | -0.117 (n=23) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | E | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | N | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | NE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | NW | +0.024 (n=103) | too few (5) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | S | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | SE | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | SW | +0.029 (n=111) | too few (14) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | W | -0.014 (n=133) | -0.188 (n=23) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | NW | -0.021 (n=96) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | SW | +0.019 (n=28) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | W | -0.003 (n=231) | -0.106 (n=24) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | NW | -0.019 (n=96) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | S | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | SW | +0.006 (n=27) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | W | -0.006 (n=231) | -0.151 (n=24) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | NW | -0.018 (n=96) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | SW | +0.034 (n=27) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | W | -0.009 (n=231) | -0.196 (n=24) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | NW | -0.013 (n=96) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | SW | +0.037 (n=27) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | W | -0.010 (n=230) | -0.212 (n=24) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | NW | -0.014 (n=96) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | SW | +0.023 (n=27) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | W | +0.007 (n=229) | -0.176 (n=24) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | E | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | NW | +0.005 (n=96) | too few (9) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | S | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | SW | +0.045 (n=27) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | W | -0.001 (n=228) | -0.248 (n=24) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | E | too few (5) | too few (1) | too few (1) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | N | -0.009 (n=23) | too few (1) | too few (2) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NW | -0.013 (n=77) | too few (3) | too few (6) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | S | too few (10) | too few (2) | too few (5) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | SW | -0.111 (n=81) | -0.312 (n=27) | -0.187 (n=35) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | W | -0.071 (n=173) | -0.203 (n=52) | -0.149 (n=64) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | E | too few (5) | too few (1) | too few (1) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | N | -0.007 (n=23) | too few (1) | too few (2) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NW | -0.011 (n=77) | too few (3) | too few (6) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | S | too few (10) | too few (2) | too few (5) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | SW | -0.129 (n=80) | -0.361 (n=26) | -0.234 (n=34) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | W | -0.080 (n=173) | -0.239 (n=52) | -0.165 (n=64) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | E | too few (5) | too few (1) | too few (1) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | N | -0.015 (n=23) | too few (1) | too few (2) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NW | -0.017 (n=77) | too few (3) | too few (6) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | S | too few (9) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | SW | -0.121 (n=80) | -0.363 (n=26) | -0.238 (n=34) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | W | -0.082 (n=173) | -0.252 (n=52) | -0.190 (n=64) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | E | too few (5) | too few (1) | too few (1) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | N | -0.013 (n=23) | too few (1) | too few (2) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NW | -0.017 (n=77) | too few (3) | too few (6) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | S | too few (9) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | SW | -0.126 (n=79) | -0.413 (n=25) | -0.266 (n=33) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | W | -0.091 (n=173) | -0.296 (n=52) | -0.219 (n=64) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | E | too few (5) | too few (1) | too few (1) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | N | -0.011 (n=23) | too few (1) | too few (2) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NW | -0.004 (n=77) | too few (3) | too few (6) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | S | too few (9) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | SW | -0.092 (n=79) | -0.346 (n=25) | -0.211 (n=33) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | W | -0.080 (n=172) | -0.284 (n=52) | -0.191 (n=64) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | E | too few (5) | too few (1) | too few (1) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | N | -0.004 (n=23) | too few (1) | too few (2) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NE | too few (6) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NW | +0.009 (n=77) | too few (3) | too few (6) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | S | too few (9) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | SW | -0.081 (n=79) | -0.374 (n=25) | -0.214 (n=33) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | W | -0.090 (n=171) | -0.322 (n=52) | -0.229 (n=64) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | N | -0.043 (n=39) | too few (4) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | NW | -0.099 (n=93) | -0.353 (n=22) | -0.270 (n=29) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | S | -0.164 (n=27) | too few (7) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | SW | -0.145 (n=99) | -0.613 (n=25) | -0.443 (n=34) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | W | -0.164 (n=94) | -0.501 (n=31) | -0.431 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | N | -0.049 (n=39) | too few (4) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | NW | -0.110 (n=93) | -0.398 (n=22) | -0.300 (n=29) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | S | -0.114 (n=26) | too few (6) | too few (6) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | SW | -0.134 (n=99) | -0.548 (n=25) | -0.392 (n=34) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | W | -0.168 (n=94) | -0.512 (n=31) | -0.426 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | N | -0.029 (n=39) | too few (4) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | NW | -0.108 (n=93) | -0.398 (n=22) | -0.305 (n=29) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | S | -0.096 (n=25) | too few (5) | too few (5) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | SW | -0.160 (n=99) | -0.642 (n=25) | -0.471 (n=34) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | W | -0.176 (n=94) | -0.549 (n=31) | -0.460 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | N | -0.024 (n=39) | too few (4) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | NW | -0.103 (n=93) | -0.412 (n=22) | -0.289 (n=29) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | S | -0.076 (n=25) | too few (5) | too few (5) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | SW | -0.144 (n=98) | -0.694 (n=24) | -0.489 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | W | -0.180 (n=94) | -0.558 (n=31) | -0.461 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | N | -0.028 (n=39) | too few (4) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | NW | -0.090 (n=93) | -0.427 (n=22) | -0.271 (n=29) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | S | -0.083 (n=25) | too few (5) | too few (5) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | SW | -0.128 (n=97) | -0.656 (n=24) | -0.463 (n=32) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | W | -0.194 (n=94) | -0.593 (n=31) | -0.494 (n=33) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | E | too few (9) | too few (1) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | N | -0.037 (n=39) | too few (4) | too few (7) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | NE | too few (10) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | NW | -0.102 (n=92) | -0.414 (n=22) | -0.319 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | S | -0.034 (n=25) | too few (5) | too few (5) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | SW | -0.129 (n=97) | -0.644 (n=24) | -0.444 (n=32) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | W | -0.179 (n=94) | -0.550 (n=31) | -0.480 (n=33) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | E | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | N | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | NE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | NW | -0.044 (n=44) | too few (6) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | SW | -0.074 (n=58) | too few (10) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | W | -0.140 (n=254) | -0.402 (n=84) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | E | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | N | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | NE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | NW | -0.047 (n=44) | too few (6) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | S | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | SW | -0.073 (n=57) | too few (10) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | W | -0.140 (n=254) | -0.411 (n=84) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | E | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | N | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | NE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | NW | -0.042 (n=44) | too few (6) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | S | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | SW | -0.092 (n=57) | too few (10) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | W | -0.153 (n=254) | -0.451 (n=84) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | E | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | N | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | NE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | NW | -0.033 (n=44) | too few (6) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | S | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | SW | -0.075 (n=57) | too few (10) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | W | -0.167 (n=253) | -0.492 (n=83) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | E | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | N | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | NE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | NW | -0.039 (n=44) | too few (6) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | S | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | SW | -0.048 (n=57) | too few (10) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | W | -0.145 (n=252) | -0.466 (n=82) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | E | too few (5) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | N | too few (6) | too few (1) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | NE | too few (4) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | NW | +0.008 (n=44) | too few (6) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | S | too few (2) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | SW | -0.061 (n=57) | too few (10) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | W | -0.129 (n=251) | -0.459 (n=82) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 1 | E | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 1 | N | -0.044 (n=41) | too few (5) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 1 | NE | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 1 | NW | -0.127 (n=99) | -0.419 (n=30) | -0.385 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 1 | S | -0.048 (n=31) | too few (7) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 1 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 1 | SW | -0.035 (n=104) | -0.193 (n=30) | -0.194 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 1 | W | -0.181 (n=95) | -0.457 (n=40) | -0.470 (n=38) |
| GEM | Alta-Collins (stake, provisional) | 2 | E | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 2 | N | -0.043 (n=41) | too few (5) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 2 | NE | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 2 | NW | -0.124 (n=99) | -0.434 (n=30) | -0.397 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 2 | S | -0.098 (n=31) | too few (7) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 2 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 2 | SW | -0.058 (n=103) | -0.308 (n=29) | -0.278 (n=31) |
| GEM | Alta-Collins (stake, provisional) | 2 | W | -0.211 (n=95) | -0.521 (n=40) | -0.556 (n=38) |
| GEM | Alta-Collins (stake, provisional) | 3 | E | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 3 | N | -0.041 (n=41) | too few (5) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 3 | NE | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 3 | NW | -0.139 (n=99) | -0.476 (n=30) | -0.436 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 3 | S | -0.067 (n=31) | too few (7) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 3 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 3 | SW | -0.034 (n=102) | -0.253 (n=28) | -0.246 (n=30) |
| GEM | Alta-Collins (stake, provisional) | 3 | W | -0.192 (n=95) | -0.499 (n=40) | -0.523 (n=38) |
| GEM | Alta-Collins (stake, provisional) | 4 | E | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 4 | N | -0.036 (n=41) | too few (5) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 4 | NE | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 4 | NW | -0.100 (n=99) | -0.465 (n=30) | -0.419 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 4 | S | -0.077 (n=30) | too few (7) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 4 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 4 | SW | -0.062 (n=100) | -0.385 (n=27) | -0.388 (n=29) |
| GEM | Alta-Collins (stake, provisional) | 4 | W | -0.225 (n=95) | -0.573 (n=40) | -0.578 (n=38) |
| GEM | Alta-Collins (stake, provisional) | 5 | E | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 5 | N | -0.014 (n=41) | too few (5) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 5 | NE | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 5 | NW | -0.106 (n=99) | -0.468 (n=30) | -0.438 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 5 | S | -0.110 (n=30) | too few (7) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 5 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 5 | SW | -0.059 (n=101) | -0.415 (n=28) | -0.398 (n=30) |
| GEM | Alta-Collins (stake, provisional) | 5 | W | -0.245 (n=95) | -0.664 (n=40) | -0.669 (n=38) |
| GEM | Alta-Collins (stake, provisional) | 6 | E | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 6 | N | -0.030 (n=41) | too few (5) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 6 | NE | too few (9) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 6 | NW | -0.097 (n=99) | -0.437 (n=30) | -0.401 (n=32) |
| GEM | Alta-Collins (stake, provisional) | 6 | S | -0.097 (n=30) | too few (7) | too few (7) |
| GEM | Alta-Collins (stake, provisional) | 6 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 6 | SW | -0.082 (n=101) | -0.519 (n=28) | -0.496 (n=30) |
| GEM | Alta-Collins (stake, provisional) | 6 | W | -0.244 (n=94) | -0.645 (n=40) | -0.657 (n=38) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | E | too few (9) | too few (1) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | N | -0.054 (n=42) | too few (6) | too few (7) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | NW | -0.139 (n=95) | -0.505 (n=25) | -0.412 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | S | -0.027 (n=33) | too few (7) | too few (8) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | SW | +0.010 (n=101) | -0.109 (n=26) | -0.036 (n=36) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | W | -0.092 (n=96) | -0.278 (n=37) | -0.243 (n=34) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | E | too few (9) | too few (1) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | N | -0.056 (n=42) | too few (6) | too few (7) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | NW | -0.136 (n=95) | -0.535 (n=25) | -0.424 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | S | -0.055 (n=33) | too few (7) | too few (8) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | SW | -0.017 (n=100) | -0.222 (n=26) | -0.122 (n=35) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | W | -0.123 (n=96) | -0.345 (n=37) | -0.339 (n=34) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | E | too few (9) | too few (1) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | N | -0.054 (n=42) | too few (6) | too few (7) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | NW | -0.138 (n=95) | -0.557 (n=25) | -0.448 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | S | -0.048 (n=32) | too few (6) | too few (8) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | SW | +0.021 (n=100) | -0.117 (n=26) | -0.046 (n=35) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | W | -0.122 (n=96) | -0.352 (n=37) | -0.337 (n=34) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | E | too few (9) | too few (1) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | N | -0.047 (n=42) | too few (6) | too few (7) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | NW | -0.114 (n=95) | -0.559 (n=25) | -0.444 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | S | +0.001 (n=31) | too few (6) | too few (8) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | SW | -0.024 (n=98) | -0.365 (n=25) | -0.199 (n=34) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | W | -0.140 (n=96) | -0.419 (n=37) | -0.377 (n=34) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | E | too few (9) | too few (1) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | N | -0.045 (n=42) | too few (6) | too few (7) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | NW | -0.106 (n=95) | -0.543 (n=25) | -0.454 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | S | -0.047 (n=31) | too few (6) | too few (8) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | SW | -0.014 (n=100) | -0.268 (n=26) | -0.186 (n=35) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | W | -0.172 (n=95) | -0.537 (n=37) | -0.502 (n=34) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | E | too few (9) | too few (1) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | N | -0.056 (n=42) | too few (6) | too few (7) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | NW | -0.110 (n=95) | -0.543 (n=25) | -0.436 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | S | -0.014 (n=31) | too few (6) | too few (8) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | SW | -0.066 (n=100) | -0.414 (n=26) | -0.318 (n=35) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | W | -0.131 (n=94) | -0.481 (n=36) | -0.434 (n=33) |
| GEM | Berthoud Summit (SNOTEL) | 1 | E | too few (5) | too few (2) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | N | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | NW | -0.043 (n=80) | too few (13) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | S | too few (3) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | SE | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | SW | too few (13) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | W | -0.081 (n=278) | -0.333 (n=47) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | E | too few (5) | too few (2) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | N | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | NW | -0.043 (n=80) | too few (13) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | S | too few (3) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | SE | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | SW | too few (13) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | W | -0.080 (n=277) | -0.331 (n=47) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | E | too few (5) | too few (2) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | N | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | NW | -0.045 (n=80) | too few (13) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | S | too few (3) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | SE | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | SW | too few (12) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | W | -0.074 (n=277) | -0.330 (n=47) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | E | too few (5) | too few (2) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | N | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | NW | -0.029 (n=80) | too few (13) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | S | too few (3) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | SE | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | SW | too few (11) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | W | -0.078 (n=275) | -0.366 (n=47) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | E | too few (5) | too few (2) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | N | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | NW | -0.019 (n=80) | too few (13) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | S | too few (3) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | SE | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | SW | too few (11) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | W | -0.067 (n=276) | -0.338 (n=47) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | E | too few (5) | too few (2) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | N | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | NW | -0.031 (n=79) | too few (13) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | S | too few (3) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | SE | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | SW | too few (11) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | W | -0.073 (n=276) | -0.374 (n=47) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | N | too few (5) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | NW | -0.017 (n=88) | too few (7) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | S | too few (4) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | SW | -0.097 (n=89) | too few (19) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | W | -0.090 (n=113) | -0.394 (n=23) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | N | too few (5) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | NW | -0.007 (n=88) | too few (7) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | S | too few (4) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | SW | -0.098 (n=89) | too few (19) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | W | -0.093 (n=113) | -0.416 (n=23) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | N | too few (5) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | NW | -0.017 (n=88) | too few (7) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | S | too few (4) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | SW | -0.085 (n=89) | too few (19) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | W | -0.084 (n=113) | -0.406 (n=23) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | N | too few (5) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | NW | -0.017 (n=88) | too few (7) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | S | too few (4) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | SW | -0.072 (n=87) | too few (19) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | W | -0.104 (n=113) | -0.455 (n=23) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | N | too few (5) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | NW | -0.003 (n=88) | too few (7) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | S | too few (4) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | SW | -0.053 (n=89) | too few (19) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | W | -0.096 (n=113) | -0.496 (n=23) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | N | too few (5) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | NW | +0.003 (n=88) | too few (7) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | S | too few (4) | too few (1) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | SW | -0.058 (n=89) | too few (19) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | W | -0.092 (n=113) | -0.472 (n=23) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | E | too few (3) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | N | too few (4) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | NW | +0.012 (n=111) | too few (6) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | S | too few (9) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | SE | too few (8) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | SW | +0.015 (n=50) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | W | -0.025 (n=205) | -0.176 (n=27) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | E | too few (3) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | N | too few (4) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | NW | +0.010 (n=111) | too few (6) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | S | too few (9) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | SE | too few (8) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | SW | +0.014 (n=50) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | W | -0.024 (n=204) | -0.179 (n=27) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | E | too few (3) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | N | too few (4) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | NW | +0.019 (n=111) | too few (6) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | S | too few (9) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | SE | too few (8) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | SW | +0.042 (n=49) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | W | -0.029 (n=204) | -0.177 (n=27) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | E | too few (3) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | N | too few (4) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | NW | +0.021 (n=111) | too few (6) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | S | too few (8) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | SE | too few (8) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | SW | +0.043 (n=47) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | W | -0.028 (n=204) | -0.205 (n=27) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | E | too few (3) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | N | too few (4) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | NW | +0.028 (n=111) | too few (6) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | S | too few (8) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | SE | too few (8) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | SW | +0.024 (n=49) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | W | -0.026 (n=203) | -0.287 (n=27) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | E | too few (3) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | N | too few (4) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | NW | +0.027 (n=110) | too few (6) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | S | too few (8) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | SE | too few (8) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | SW | +0.035 (n=49) | too few (1) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | W | -0.021 (n=203) | -0.255 (n=27) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | E | too few (4) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | N | too few (14) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | NE | too few (5) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | NW | +0.029 (n=49) | too few (6) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | S | too few (7) | too few (3) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | SW | +0.185 (n=103) | too few (19) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | W | +0.208 (n=149) | +0.399 (n=40) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | E | too few (4) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | N | too few (14) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | NE | too few (5) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | NW | +0.025 (n=49) | too few (6) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | S | too few (7) | too few (3) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | SW | +0.175 (n=102) | too few (19) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | W | +0.217 (n=149) | +0.386 (n=40) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | E | too few (4) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | N | too few (14) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | NE | too few (5) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | NW | -0.018 (n=49) | too few (6) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | S | too few (7) | too few (3) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | SW | +0.173 (n=101) | too few (19) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | W | +0.222 (n=149) | +0.399 (n=40) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | E | too few (4) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | N | too few (14) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | NE | too few (5) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | NW | +0.017 (n=49) | too few (6) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | S | too few (7) | too few (3) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | SW | +0.201 (n=98) | too few (19) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | W | +0.215 (n=149) | +0.299 (n=40) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | E | too few (4) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | N | too few (14) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | NE | too few (5) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | NW | +0.056 (n=49) | too few (6) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | S | too few (7) | too few (3) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | SW | +0.233 (n=99) | too few (19) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | W | +0.231 (n=149) | +0.247 (n=40) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | E | too few (4) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | N | too few (14) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | NE | too few (5) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | NW | +0.095 (n=49) | too few (6) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | S | too few (7) | too few (3) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | SW | +0.195 (n=99) | too few (19) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | W | +0.193 (n=148) | +0.099 (n=40) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | E | too few (6) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | NW | -0.007 (n=102) | too few (8) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | S | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | SW | +0.024 (n=29) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | W | -0.040 (n=237) | -0.307 (n=26) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | E | too few (6) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | NW | -0.001 (n=102) | too few (8) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | S | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | SW | +0.029 (n=29) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | W | -0.036 (n=236) | -0.308 (n=26) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | E | too few (6) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | NW | -0.005 (n=102) | too few (8) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | S | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | SW | +0.063 (n=28) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | W | -0.032 (n=236) | -0.312 (n=26) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | E | too few (6) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | NW | -0.002 (n=102) | too few (8) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | S | too few (6) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | SW | +0.034 (n=26) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | W | -0.031 (n=236) | -0.343 (n=26) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | E | too few (6) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | NW | +0.003 (n=102) | too few (8) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | S | too few (6) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | SW | +0.017 (n=28) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | W | -0.028 (n=235) | -0.376 (n=26) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | E | too few (6) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | NW | +0.004 (n=101) | too few (8) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | S | too few (6) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | SW | +0.040 (n=28) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | W | -0.030 (n=235) | -0.368 (n=26) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | E | too few (2) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | N | too few (8) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | NE | too few (1) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | NW | +0.007 (n=107) | too few (6) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | S | too few (11) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | SE | too few (6) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | SW | -0.016 (n=115) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | W | -0.029 (n=140) | -0.189 (n=23) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | E | too few (2) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | N | too few (8) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | NE | too few (1) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | NW | +0.018 (n=107) | too few (6) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | S | too few (11) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | SE | too few (6) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | SW | -0.015 (n=115) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | W | -0.030 (n=139) | -0.216 (n=23) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | E | too few (2) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | N | too few (8) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | NE | too few (1) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | NW | +0.006 (n=107) | too few (6) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | S | too few (11) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | SE | too few (6) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | SW | -0.010 (n=114) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | W | -0.024 (n=139) | -0.180 (n=23) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | E | too few (2) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | N | too few (8) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | NE | too few (1) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | NW | +0.006 (n=107) | too few (6) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | S | too few (10) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | SE | too few (6) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | SW | +0.001 (n=112) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | W | -0.032 (n=139) | -0.223 (n=23) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | E | too few (2) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | N | too few (8) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | NE | too few (1) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | NW | +0.017 (n=107) | too few (6) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | S | too few (10) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | SE | too few (6) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | SW | +0.009 (n=114) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | W | -0.038 (n=138) | -0.278 (n=23) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | E | too few (2) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | N | too few (8) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | NE | too few (1) | too few (0) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | NW | +0.030 (n=107) | too few (6) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | S | too few (10) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | SE | too few (6) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | SW | +0.009 (n=114) | too few (14) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | W | -0.037 (n=137) | -0.276 (n=23) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | E | too few (6) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | NW | -0.010 (n=102) | too few (10) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | S | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | SW | +0.017 (n=29) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | W | -0.026 (n=237) | -0.213 (n=24) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | E | too few (6) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | NW | -0.004 (n=102) | too few (10) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | S | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | SW | +0.022 (n=29) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | W | -0.023 (n=236) | -0.211 (n=24) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | E | too few (6) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | NW | -0.008 (n=102) | too few (10) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | S | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | SW | +0.056 (n=28) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | W | -0.018 (n=236) | -0.222 (n=24) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | E | too few (6) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | NW | -0.005 (n=102) | too few (10) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | S | too few (6) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | SW | +0.026 (n=26) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | W | -0.017 (n=236) | -0.255 (n=24) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | E | too few (6) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | NW | -0.000 (n=102) | too few (10) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | S | too few (6) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | SW | +0.010 (n=28) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | W | -0.013 (n=235) | -0.269 (n=24) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | E | too few (6) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | NW | +0.000 (n=101) | too few (10) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | S | too few (6) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | SE | too few (5) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | SW | +0.033 (n=28) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | W | -0.015 (n=235) | -0.285 (n=24) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | E | too few (5) | too few (1) | too few (1) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | N | +0.005 (n=24) | too few (1) | too few (2) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NE | too few (6) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NW | +0.005 (n=79) | too few (3) | too few (6) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | S | too few (12) | too few (2) | too few (5) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | SW | -0.054 (n=86) | -0.214 (n=27) | -0.116 (n=36) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | W | -0.023 (n=178) | -0.091 (n=53) | -0.060 (n=66) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | E | too few (5) | too few (1) | too few (1) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | N | -0.003 (n=24) | too few (1) | too few (2) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NE | too few (6) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NW | +0.010 (n=79) | too few (3) | too few (6) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | S | too few (12) | too few (2) | too few (5) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | SW | -0.073 (n=85) | -0.263 (n=27) | -0.154 (n=36) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | W | -0.018 (n=178) | -0.116 (n=53) | -0.058 (n=66) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | E | too few (5) | too few (1) | too few (1) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | N | +0.005 (n=24) | too few (1) | too few (2) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NE | too few (6) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NW | -0.011 (n=79) | too few (3) | too few (6) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | S | too few (12) | too few (2) | too few (5) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | SW | -0.066 (n=84) | -0.274 (n=27) | -0.160 (n=36) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | W | -0.021 (n=178) | -0.120 (n=53) | -0.057 (n=66) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | E | too few (5) | too few (1) | too few (1) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | N | +0.008 (n=24) | too few (1) | too few (2) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NE | too few (6) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NW | +0.004 (n=79) | too few (3) | too few (6) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | S | too few (12) | too few (2) | too few (5) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | SW | -0.070 (n=82) | -0.302 (n=27) | -0.174 (n=35) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | W | -0.029 (n=177) | -0.152 (n=53) | -0.082 (n=65) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | E | too few (5) | too few (1) | too few (1) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | N | -0.006 (n=24) | too few (1) | too few (2) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NE | too few (6) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NW | +0.006 (n=79) | too few (3) | too few (6) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | S | too few (12) | too few (2) | too few (5) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | SW | -0.060 (n=84) | -0.315 (n=27) | -0.215 (n=36) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | W | -0.023 (n=176) | -0.179 (n=53) | -0.098 (n=65) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | E | too few (5) | too few (1) | too few (1) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | N | +0.014 (n=24) | too few (1) | too few (2) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NE | too few (6) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NW | +0.037 (n=78) | too few (3) | too few (6) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | S | too few (12) | too few (2) | too few (5) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | SW | -0.069 (n=84) | -0.294 (n=27) | -0.188 (n=36) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | W | -0.022 (n=176) | -0.211 (n=53) | -0.118 (n=65) |
| GEM | Snowbird (SNOTEL) | 1 | E | too few (9) | too few (1) | too few (0) |
| GEM | Snowbird (SNOTEL) | 1 | N | -0.032 (n=42) | too few (4) | too few (7) |
| GEM | Snowbird (SNOTEL) | 1 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 1 | NW | -0.052 (n=95) | -0.195 (n=23) | -0.138 (n=30) |
| GEM | Snowbird (SNOTEL) | 1 | S | -0.115 (n=33) | too few (9) | too few (8) |
| GEM | Snowbird (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 1 | SW | -0.018 (n=101) | -0.178 (n=27) | -0.089 (n=36) |
| GEM | Snowbird (SNOTEL) | 1 | W | -0.027 (n=96) | -0.178 (n=31) | -0.096 (n=34) |
| GEM | Snowbird (SNOTEL) | 2 | E | too few (9) | too few (1) | too few (0) |
| GEM | Snowbird (SNOTEL) | 2 | N | -0.035 (n=42) | too few (4) | too few (7) |
| GEM | Snowbird (SNOTEL) | 2 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 2 | NW | -0.050 (n=95) | -0.234 (n=23) | -0.151 (n=30) |
| GEM | Snowbird (SNOTEL) | 2 | S | -0.142 (n=33) | too few (9) | too few (8) |
| GEM | Snowbird (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 2 | SW | -0.044 (n=100) | -0.304 (n=26) | -0.171 (n=35) |
| GEM | Snowbird (SNOTEL) | 2 | W | -0.058 (n=96) | -0.269 (n=31) | -0.192 (n=34) |
| GEM | Snowbird (SNOTEL) | 3 | E | too few (9) | too few (1) | too few (0) |
| GEM | Snowbird (SNOTEL) | 3 | N | -0.033 (n=42) | too few (4) | too few (7) |
| GEM | Snowbird (SNOTEL) | 3 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 3 | NW | -0.052 (n=95) | -0.262 (n=23) | -0.175 (n=30) |
| GEM | Snowbird (SNOTEL) | 3 | S | -0.145 (n=32) | too few (9) | too few (8) |
| GEM | Snowbird (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 3 | SW | -0.006 (n=100) | -0.204 (n=26) | -0.095 (n=35) |
| GEM | Snowbird (SNOTEL) | 3 | W | -0.056 (n=96) | -0.256 (n=31) | -0.190 (n=34) |
| GEM | Snowbird (SNOTEL) | 4 | E | too few (9) | too few (1) | too few (0) |
| GEM | Snowbird (SNOTEL) | 4 | N | -0.026 (n=42) | too few (4) | too few (7) |
| GEM | Snowbird (SNOTEL) | 4 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 4 | NW | -0.027 (n=95) | -0.267 (n=23) | -0.170 (n=30) |
| GEM | Snowbird (SNOTEL) | 4 | S | -0.102 (n=31) | too few (9) | too few (8) |
| GEM | Snowbird (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 4 | SW | -0.052 (n=98) | -0.441 (n=25) | -0.249 (n=34) |
| GEM | Snowbird (SNOTEL) | 4 | W | -0.075 (n=96) | -0.341 (n=31) | -0.229 (n=34) |
| GEM | Snowbird (SNOTEL) | 5 | E | too few (9) | too few (1) | too few (0) |
| GEM | Snowbird (SNOTEL) | 5 | N | -0.024 (n=42) | too few (4) | too few (7) |
| GEM | Snowbird (SNOTEL) | 5 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 5 | NW | -0.020 (n=95) | -0.284 (n=23) | -0.180 (n=30) |
| GEM | Snowbird (SNOTEL) | 5 | S | -0.150 (n=31) | too few (9) | too few (8) |
| GEM | Snowbird (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 5 | SW | -0.041 (n=100) | -0.351 (n=26) | -0.235 (n=35) |
| GEM | Snowbird (SNOTEL) | 5 | W | -0.105 (n=95) | -0.485 (n=31) | -0.355 (n=34) |
| GEM | Snowbird (SNOTEL) | 6 | E | too few (9) | too few (1) | too few (0) |
| GEM | Snowbird (SNOTEL) | 6 | N | -0.035 (n=42) | too few (4) | too few (7) |
| GEM | Snowbird (SNOTEL) | 6 | NE | too few (10) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 6 | NW | -0.024 (n=95) | -0.254 (n=23) | -0.163 (n=30) |
| GEM | Snowbird (SNOTEL) | 6 | S | -0.117 (n=31) | too few (9) | too few (8) |
| GEM | Snowbird (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 6 | SW | -0.093 (n=100) | -0.510 (n=26) | -0.366 (n=35) |
| GEM | Snowbird (SNOTEL) | 6 | W | -0.065 (n=94) | -0.397 (n=31) | -0.285 (n=33) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | E | too few (5) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | N | too few (6) | too few (1) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | NE | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | NW | -0.043 (n=47) | too few (6) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | S | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | SW | -0.046 (n=60) | too few (10) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | W | -0.080 (n=263) | -0.231 (n=86) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | E | too few (5) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | N | too few (6) | too few (1) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | NE | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | NW | -0.041 (n=47) | too few (6) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | S | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | SW | -0.022 (n=60) | too few (10) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | W | -0.072 (n=262) | -0.226 (n=85) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | E | too few (5) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | N | too few (6) | too few (1) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | NE | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | NW | -0.027 (n=47) | too few (6) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | S | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | SW | -0.048 (n=60) | too few (10) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | W | -0.097 (n=261) | -0.315 (n=85) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | E | too few (5) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | N | too few (6) | too few (1) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | NE | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | NW | +0.003 (n=47) | too few (6) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | S | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | SW | -0.064 (n=57) | too few (10) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | W | -0.089 (n=261) | -0.324 (n=85) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | E | too few (5) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | N | too few (6) | too few (1) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | NE | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | NW | -0.020 (n=47) | too few (6) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | S | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | SW | +0.015 (n=59) | too few (10) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | W | -0.115 (n=260) | -0.464 (n=85) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | E | too few (5) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | N | too few (6) | too few (1) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | NE | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | NW | +0.005 (n=47) | too few (6) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | S | too few (4) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | SW | -0.021 (n=59) | too few (10) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | W | -0.094 (n=259) | -0.414 (n=85) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 1 | E | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 1 | N | -0.019 (n=41) | too few (5) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 1 | NE | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 1 | NW | -0.109 (n=99) | -0.354 (n=30) | -0.325 (n=32) |
| GFS | Alta-Collins (stake, provisional) | 1 | S | -0.095 (n=31) | too few (7) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 1 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 1 | SW | -0.085 (n=103) | -0.319 (n=29) | -0.307 (n=31) |
| GFS | Alta-Collins (stake, provisional) | 1 | W | -0.197 (n=95) | -0.477 (n=40) | -0.507 (n=38) |
| GFS | Alta-Collins (stake, provisional) | 2 | E | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 2 | N | -0.034 (n=41) | too few (5) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 2 | NE | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 2 | NW | -0.101 (n=99) | -0.363 (n=30) | -0.340 (n=32) |
| GFS | Alta-Collins (stake, provisional) | 2 | S | -0.107 (n=31) | too few (7) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 2 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 2 | SW | -0.070 (n=102) | -0.365 (n=28) | -0.337 (n=30) |
| GFS | Alta-Collins (stake, provisional) | 2 | W | -0.228 (n=95) | -0.550 (n=40) | -0.592 (n=38) |
| GFS | Alta-Collins (stake, provisional) | 3 | E | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 3 | N | -0.002 (n=41) | too few (5) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 3 | NE | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 3 | NW | -0.111 (n=99) | -0.409 (n=30) | -0.384 (n=32) |
| GFS | Alta-Collins (stake, provisional) | 3 | S | -0.117 (n=30) | too few (7) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 3 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 3 | SW | -0.104 (n=102) | -0.473 (n=28) | -0.457 (n=30) |
| GFS | Alta-Collins (stake, provisional) | 3 | W | -0.258 (n=95) | -0.614 (n=40) | -0.638 (n=38) |
| GFS | Alta-Collins (stake, provisional) | 4 | E | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 4 | N | -0.053 (n=41) | too few (5) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 4 | NE | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 4 | NW | -0.163 (n=99) | -0.554 (n=30) | -0.524 (n=32) |
| GFS | Alta-Collins (stake, provisional) | 4 | S | -0.160 (n=30) | too few (7) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 4 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 4 | SW | -0.194 (n=101) | -0.722 (n=28) | -0.687 (n=30) |
| GFS | Alta-Collins (stake, provisional) | 4 | W | -0.340 (n=95) | -0.781 (n=40) | -0.816 (n=38) |
| GFS | Alta-Collins (stake, provisional) | 5 | E | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 5 | N | -0.052 (n=41) | too few (5) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 5 | NE | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 5 | NW | -0.174 (n=99) | -0.583 (n=30) | -0.549 (n=32) |
| GFS | Alta-Collins (stake, provisional) | 5 | S | -0.137 (n=30) | too few (7) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 5 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 5 | SW | -0.206 (n=101) | -0.766 (n=28) | -0.730 (n=30) |
| GFS | Alta-Collins (stake, provisional) | 5 | W | -0.371 (n=94) | -0.849 (n=40) | -0.875 (n=38) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | E | too few (9) | too few (1) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | N | -0.033 (n=42) | too few (6) | too few (7) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | NW | -0.118 (n=95) | -0.418 (n=25) | -0.350 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | S | -0.039 (n=33) | too few (7) | too few (8) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | SW | -0.032 (n=101) | -0.168 (n=26) | -0.119 (n=36) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | W | -0.136 (n=96) | -0.364 (n=37) | -0.357 (n=34) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | E | too few (9) | too few (1) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | N | -0.035 (n=42) | too few (6) | too few (7) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | NW | -0.119 (n=95) | -0.453 (n=25) | -0.361 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | S | -0.039 (n=33) | too few (7) | too few (8) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | SW | -0.007 (n=100) | -0.163 (n=26) | -0.101 (n=35) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | W | -0.159 (n=96) | -0.450 (n=37) | -0.442 (n=34) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | E | too few (9) | too few (1) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | N | -0.011 (n=42) | too few (6) | too few (7) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | NW | -0.119 (n=95) | -0.493 (n=25) | -0.404 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | S | -0.025 (n=32) | too few (6) | too few (8) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | SW | -0.035 (n=100) | -0.340 (n=26) | -0.197 (n=35) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | W | -0.184 (n=96) | -0.499 (n=37) | -0.473 (n=34) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | E | too few (9) | too few (1) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | N | -0.069 (n=42) | too few (6) | too few (7) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | NW | -0.184 (n=95) | -0.673 (n=25) | -0.570 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | S | -0.071 (n=31) | too few (6) | too few (8) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | SW | -0.151 (n=100) | -0.655 (n=26) | -0.456 (n=35) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | W | -0.255 (n=96) | -0.650 (n=37) | -0.636 (n=34) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | E | too few (9) | too few (1) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | N | -0.064 (n=42) | too few (6) | too few (7) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | NW | -0.196 (n=95) | -0.711 (n=25) | -0.603 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | S | -0.061 (n=31) | too few (6) | too few (8) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | SW | -0.180 (n=100) | -0.742 (n=26) | -0.526 (n=35) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | W | -0.269 (n=95) | -0.694 (n=37) | -0.665 (n=34) |
| GFS | Berthoud Summit (SNOTEL) | 1 | E | too few (5) | too few (2) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | N | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | NW | -0.029 (n=80) | too few (13) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | S | too few (3) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | SE | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | SW | too few (13) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | W | -0.053 (n=278) | -0.192 (n=47) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | E | too few (5) | too few (2) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | N | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | NW | -0.008 (n=80) | too few (13) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | S | too few (3) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | SE | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | SW | too few (13) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | W | -0.055 (n=277) | -0.230 (n=47) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | E | too few (5) | too few (2) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | N | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | NW | -0.006 (n=80) | too few (13) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | S | too few (3) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | SE | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | SW | too few (12) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | W | -0.053 (n=277) | -0.231 (n=47) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | E | too few (5) | too few (2) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | N | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | NW | -0.075 (n=80) | too few (13) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | S | too few (3) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | SE | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | SW | too few (11) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | W | -0.093 (n=277) | -0.373 (n=47) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | E | too few (5) | too few (2) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | N | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | NW | -0.081 (n=80) | too few (13) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | S | too few (3) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | SE | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | SW | too few (11) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | W | -0.099 (n=276) | -0.405 (n=47) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | N | too few (5) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | NW | +0.015 (n=88) | too few (7) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | S | too few (4) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | SW | -0.065 (n=89) | too few (19) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | W | -0.050 (n=113) | -0.292 (n=23) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | N | too few (5) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | NW | +0.004 (n=88) | too few (7) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | S | too few (4) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | SW | -0.068 (n=89) | too few (19) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | W | -0.066 (n=113) | -0.354 (n=23) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | N | too few (5) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | NW | +0.004 (n=88) | too few (7) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | S | too few (4) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | SW | -0.060 (n=89) | too few (19) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | W | -0.071 (n=113) | -0.413 (n=23) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | N | too few (5) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | NW | -0.044 (n=88) | too few (7) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | S | too few (4) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | SW | -0.113 (n=89) | too few (19) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | W | -0.122 (n=113) | -0.518 (n=23) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | N | too few (5) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | NW | -0.046 (n=88) | too few (7) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | S | too few (4) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | SW | -0.117 (n=89) | too few (19) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | W | -0.129 (n=113) | -0.546 (n=23) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | E | too few (3) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | N | too few (4) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | NW | +0.013 (n=111) | too few (6) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | S | too few (9) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | SE | too few (8) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | SW | +0.002 (n=50) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | W | -0.030 (n=205) | -0.180 (n=27) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | E | too few (3) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | N | too few (4) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | NW | +0.021 (n=111) | too few (6) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | S | too few (9) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | SE | too few (8) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | SW | +0.010 (n=50) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | W | -0.030 (n=204) | -0.192 (n=27) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | E | too few (3) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | N | too few (4) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | NW | +0.009 (n=111) | too few (6) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | S | too few (9) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | SE | too few (8) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | SW | +0.014 (n=49) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | W | -0.034 (n=204) | -0.225 (n=27) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | E | too few (3) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | N | too few (4) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | NW | -0.027 (n=111) | too few (6) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | S | too few (8) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | SE | too few (8) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | SW | -0.016 (n=49) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | W | -0.069 (n=204) | -0.337 (n=27) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | E | too few (3) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | N | too few (4) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | NW | -0.032 (n=111) | too few (6) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | S | too few (8) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | SE | too few (8) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | SW | -0.020 (n=49) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | W | -0.075 (n=203) | -0.383 (n=27) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | E | too few (4) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | N | too few (14) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | NE | too few (5) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | NW | -0.016 (n=49) | too few (6) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | S | too few (7) | too few (3) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | SW | +0.003 (n=103) | too few (19) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | W | -0.026 (n=149) | -0.186 (n=40) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | E | too few (4) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | N | too few (14) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | NE | too few (5) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | NW | -0.009 (n=49) | too few (6) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | S | too few (7) | too few (3) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | SW | +0.010 (n=102) | too few (19) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | W | -0.022 (n=149) | -0.187 (n=40) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | E | too few (4) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | N | too few (14) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | NE | too few (5) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | NW | -0.015 (n=49) | too few (6) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | S | too few (7) | too few (3) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | SW | +0.015 (n=101) | too few (19) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | W | -0.039 (n=149) | -0.245 (n=40) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | E | too few (4) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | N | too few (14) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | NE | too few (5) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | NW | -0.052 (n=49) | too few (6) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | S | too few (7) | too few (3) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | SW | -0.084 (n=100) | too few (19) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | W | -0.114 (n=149) | -0.406 (n=40) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | E | too few (4) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | N | too few (14) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | NE | too few (5) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | NW | -0.067 (n=49) | too few (6) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | S | too few (7) | too few (3) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | SW | -0.100 (n=99) | too few (19) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | W | -0.131 (n=149) | -0.445 (n=40) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | E | too few (6) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | NW | +0.001 (n=102) | too few (8) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | S | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | SW | +0.016 (n=29) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | W | -0.039 (n=237) | -0.283 (n=26) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | E | too few (6) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | NW | +0.008 (n=102) | too few (8) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | S | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | SW | +0.021 (n=29) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | W | -0.040 (n=236) | -0.288 (n=26) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | E | too few (6) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | NW | +0.001 (n=102) | too few (8) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | S | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | SW | +0.013 (n=28) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | W | -0.039 (n=236) | -0.308 (n=26) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | E | too few (6) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | NW | -0.049 (n=102) | too few (8) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | S | too few (6) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | SW | -0.017 (n=28) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | W | -0.070 (n=236) | -0.423 (n=26) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | E | too few (6) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | NW | -0.058 (n=102) | too few (8) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | S | too few (6) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | SW | -0.020 (n=28) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | W | -0.074 (n=235) | -0.468 (n=26) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | E | too few (2) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | N | too few (8) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | NE | too few (1) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | NW | +0.038 (n=107) | too few (6) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | S | too few (11) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | SE | too few (6) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | SW | +0.023 (n=115) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | W | +0.012 (n=140) | -0.013 (n=23) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | E | too few (2) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | N | too few (8) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | NE | too few (1) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | NW | +0.026 (n=107) | too few (6) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | S | too few (11) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | SE | too few (6) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | SW | +0.024 (n=115) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | W | -0.003 (n=139) | -0.084 (n=23) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | E | too few (2) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | N | too few (8) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | NE | too few (1) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | NW | +0.032 (n=107) | too few (6) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | S | too few (11) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | SE | too few (6) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | SW | +0.032 (n=114) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | W | +0.002 (n=139) | -0.097 (n=23) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | E | too few (2) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | N | too few (8) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | NE | too few (1) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | NW | -0.018 (n=107) | too few (6) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | S | too few (10) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | SE | too few (6) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | SW | -0.030 (n=114) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | W | -0.049 (n=139) | -0.250 (n=23) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | E | too few (2) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | N | too few (8) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | NE | too few (1) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | NW | -0.027 (n=107) | too few (6) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | S | too few (10) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | SE | too few (6) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | SW | -0.035 (n=114) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | W | -0.065 (n=138) | -0.315 (n=23) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | E | too few (6) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | NW | -0.002 (n=102) | too few (10) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | S | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | SW | +0.009 (n=29) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | W | -0.025 (n=237) | -0.207 (n=24) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | E | too few (6) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | NW | +0.005 (n=102) | too few (10) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | S | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | SW | +0.014 (n=29) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | W | -0.026 (n=236) | -0.214 (n=24) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | E | too few (6) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | NW | -0.002 (n=102) | too few (10) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | S | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | SW | +0.006 (n=28) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | W | -0.025 (n=236) | -0.214 (n=24) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | E | too few (6) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | NW | -0.052 (n=102) | too few (10) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | S | too few (6) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | SW | -0.024 (n=28) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | W | -0.056 (n=236) | -0.343 (n=24) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | E | too few (6) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | NW | -0.061 (n=102) | too few (10) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | S | too few (6) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | SW | -0.028 (n=28) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | W | -0.060 (n=235) | -0.383 (n=24) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | E | too few (5) | too few (1) | too few (1) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | N | +0.020 (n=24) | too few (1) | too few (2) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NE | too few (6) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NW | +0.008 (n=79) | too few (3) | too few (6) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | S | too few (12) | too few (2) | too few (5) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | SW | +0.002 (n=86) | -0.052 (n=27) | -0.024 (n=36) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | W | +0.035 (n=178) | +0.044 (n=53) | +0.064 (n=66) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | E | too few (5) | too few (1) | too few (1) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | N | +0.008 (n=24) | too few (1) | too few (2) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NE | too few (6) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NW | +0.009 (n=79) | too few (3) | too few (6) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | S | too few (12) | too few (2) | too few (5) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | SW | +0.010 (n=85) | -0.085 (n=27) | -0.027 (n=36) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | W | +0.032 (n=178) | +0.024 (n=53) | +0.045 (n=66) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | E | too few (5) | too few (1) | too few (1) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | N | +0.009 (n=24) | too few (1) | too few (2) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NE | too few (6) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NW | +0.013 (n=79) | too few (3) | too few (6) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | S | too few (12) | too few (2) | too few (5) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | SW | +0.004 (n=84) | -0.139 (n=27) | -0.011 (n=36) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | W | +0.019 (n=178) | -0.028 (n=53) | +0.008 (n=66) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | E | too few (5) | too few (1) | too few (1) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | N | -0.010 (n=24) | too few (1) | too few (2) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NE | too few (6) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NW | -0.007 (n=79) | too few (3) | too few (6) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | S | too few (12) | too few (2) | too few (5) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | SW | -0.137 (n=84) | -0.458 (n=27) | -0.264 (n=36) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | W | -0.097 (n=177) | -0.307 (n=53) | -0.210 (n=65) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | E | too few (5) | too few (1) | too few (1) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | N | -0.012 (n=24) | too few (1) | too few (2) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NE | too few (6) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NW | -0.020 (n=79) | too few (3) | too few (6) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | S | too few (12) | too few (2) | too few (5) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | SW | -0.148 (n=84) | -0.492 (n=27) | -0.287 (n=36) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | W | -0.116 (n=176) | -0.368 (n=53) | -0.260 (n=65) |
| GFS | Snowbird (SNOTEL) | 1 | E | too few (9) | too few (1) | too few (0) |
| GFS | Snowbird (SNOTEL) | 1 | N | -0.011 (n=42) | too few (4) | too few (7) |
| GFS | Snowbird (SNOTEL) | 1 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 1 | NW | -0.032 (n=95) | -0.120 (n=23) | -0.077 (n=30) |
| GFS | Snowbird (SNOTEL) | 1 | S | -0.126 (n=33) | too few (9) | too few (8) |
| GFS | Snowbird (SNOTEL) | 1 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 1 | SW | -0.061 (n=101) | -0.262 (n=27) | -0.172 (n=36) |
| GFS | Snowbird (SNOTEL) | 1 | W | -0.071 (n=96) | -0.306 (n=31) | -0.210 (n=34) |
| GFS | Snowbird (SNOTEL) | 2 | E | too few (9) | too few (1) | too few (0) |
| GFS | Snowbird (SNOTEL) | 2 | N | -0.014 (n=42) | too few (4) | too few (7) |
| GFS | Snowbird (SNOTEL) | 2 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 2 | NW | -0.033 (n=95) | -0.182 (n=23) | -0.088 (n=30) |
| GFS | Snowbird (SNOTEL) | 2 | S | -0.127 (n=33) | too few (9) | too few (8) |
| GFS | Snowbird (SNOTEL) | 2 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 2 | SW | -0.034 (n=100) | -0.288 (n=26) | -0.149 (n=35) |
| GFS | Snowbird (SNOTEL) | 2 | W | -0.093 (n=96) | -0.368 (n=31) | -0.295 (n=34) |
| GFS | Snowbird (SNOTEL) | 3 | E | too few (9) | too few (1) | too few (0) |
| GFS | Snowbird (SNOTEL) | 3 | N | +0.011 (n=42) | too few (4) | too few (7) |
| GFS | Snowbird (SNOTEL) | 3 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 3 | NW | -0.033 (n=95) | -0.222 (n=23) | -0.130 (n=30) |
| GFS | Snowbird (SNOTEL) | 3 | S | -0.122 (n=32) | too few (9) | too few (8) |
| GFS | Snowbird (SNOTEL) | 3 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 3 | SW | -0.062 (n=100) | -0.419 (n=26) | -0.246 (n=35) |
| GFS | Snowbird (SNOTEL) | 3 | W | -0.118 (n=96) | -0.433 (n=31) | -0.326 (n=34) |
| GFS | Snowbird (SNOTEL) | 4 | E | too few (9) | too few (1) | too few (0) |
| GFS | Snowbird (SNOTEL) | 4 | N | -0.047 (n=42) | too few (4) | too few (7) |
| GFS | Snowbird (SNOTEL) | 4 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 4 | NW | -0.098 (n=95) | -0.421 (n=23) | -0.297 (n=30) |
| GFS | Snowbird (SNOTEL) | 4 | S | -0.174 (n=31) | too few (9) | too few (8) |
| GFS | Snowbird (SNOTEL) | 4 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 4 | SW | -0.178 (n=100) | -0.732 (n=26) | -0.505 (n=35) |
| GFS | Snowbird (SNOTEL) | 4 | W | -0.189 (n=96) | -0.604 (n=31) | -0.489 (n=34) |
| GFS | Snowbird (SNOTEL) | 5 | E | too few (9) | too few (1) | too few (0) |
| GFS | Snowbird (SNOTEL) | 5 | N | -0.043 (n=42) | too few (4) | too few (7) |
| GFS | Snowbird (SNOTEL) | 5 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 5 | NW | -0.109 (n=95) | -0.475 (n=23) | -0.330 (n=30) |
| GFS | Snowbird (SNOTEL) | 5 | S | -0.164 (n=31) | too few (9) | too few (8) |
| GFS | Snowbird (SNOTEL) | 5 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 5 | SW | -0.207 (n=100) | -0.788 (n=26) | -0.575 (n=35) |
| GFS | Snowbird (SNOTEL) | 5 | W | -0.202 (n=95) | -0.653 (n=31) | -0.518 (n=34) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | E | too few (5) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | N | too few (6) | too few (1) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | NE | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | NW | -0.023 (n=47) | too few (6) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | S | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | SW | -0.086 (n=60) | too few (10) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | W | -0.115 (n=263) | -0.327 (n=86) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | E | too few (5) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | N | too few (6) | too few (1) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | NE | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | NW | -0.017 (n=47) | too few (6) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | S | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | SW | -0.086 (n=60) | too few (10) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | W | -0.117 (n=262) | -0.340 (n=85) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | E | too few (5) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | N | too few (6) | too few (1) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | NE | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | NW | -0.005 (n=47) | too few (6) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | S | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | SW | -0.088 (n=60) | too few (10) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | W | -0.129 (n=261) | -0.401 (n=85) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | E | too few (5) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | N | too few (6) | too few (1) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | NE | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | NW | -0.074 (n=47) | too few (6) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | S | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | SW | -0.143 (n=59) | too few (10) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | W | -0.207 (n=261) | -0.585 (n=85) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | E | too few (5) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | N | too few (6) | too few (1) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | NE | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | NW | -0.071 (n=47) | too few (6) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | S | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | SW | -0.156 (n=59) | too few (10) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | W | -0.219 (n=260) | -0.612 (n=85) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 1 | E | too few (5) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 1 | N | -0.026 (n=33) | too few (3) | too few (4) |
| Blend | Alta-Collins (stake, provisional) | 1 | NE | too few (8) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 1 | NW | -0.059 (n=78) | too few (19) | -0.236 (n=21) |
| Blend | Alta-Collins (stake, provisional) | 1 | S | too few (18) | too few (3) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 1 | SE | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 1 | SW | +0.042 (n=77) | too few (18) | too few (18) |
| Blend | Alta-Collins (stake, provisional) | 1 | W | -0.078 (n=83) | -0.260 (n=32) | -0.308 (n=29) |
| Blend | Alta-Collins (stake, provisional) | 2 | E | too few (5) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 2 | N | -0.021 (n=33) | too few (3) | too few (4) |
| Blend | Alta-Collins (stake, provisional) | 2 | NE | too few (8) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 2 | NW | -0.045 (n=78) | too few (19) | -0.218 (n=21) |
| Blend | Alta-Collins (stake, provisional) | 2 | S | too few (18) | too few (3) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 2 | SE | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 2 | SW | +0.036 (n=77) | too few (18) | too few (18) |
| Blend | Alta-Collins (stake, provisional) | 2 | W | -0.136 (n=83) | -0.384 (n=32) | -0.426 (n=29) |
| Blend | Alta-Collins (stake, provisional) | 3 | E | too few (5) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 3 | N | -0.001 (n=33) | too few (3) | too few (4) |
| Blend | Alta-Collins (stake, provisional) | 3 | NE | too few (8) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 3 | NW | -0.017 (n=78) | too few (19) | -0.174 (n=21) |
| Blend | Alta-Collins (stake, provisional) | 3 | S | too few (18) | too few (3) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 3 | SE | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 3 | SW | +0.035 (n=77) | too few (18) | too few (18) |
| Blend | Alta-Collins (stake, provisional) | 3 | W | -0.155 (n=83) | -0.434 (n=32) | -0.489 (n=29) |
| Blend | Alta-Collins (stake, provisional) | 4 | E | too few (5) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 4 | N | -0.020 (n=33) | too few (3) | too few (4) |
| Blend | Alta-Collins (stake, provisional) | 4 | NE | too few (8) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 4 | NW | -0.020 (n=78) | too few (19) | -0.193 (n=21) |
| Blend | Alta-Collins (stake, provisional) | 4 | S | too few (18) | too few (3) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 4 | SE | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 4 | SW | +0.050 (n=77) | too few (18) | too few (18) |
| Blend | Alta-Collins (stake, provisional) | 4 | W | -0.183 (n=83) | -0.518 (n=32) | -0.566 (n=29) |
| Blend | Alta-Collins (stake, provisional) | 5 | E | too few (5) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 5 | N | -0.010 (n=33) | too few (3) | too few (4) |
| Blend | Alta-Collins (stake, provisional) | 5 | NE | too few (8) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 5 | NW | -0.022 (n=78) | too few (19) | -0.219 (n=21) |
| Blend | Alta-Collins (stake, provisional) | 5 | S | too few (18) | too few (3) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 5 | SE | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 5 | SW | +0.046 (n=77) | too few (18) | too few (18) |
| Blend | Alta-Collins (stake, provisional) | 5 | W | -0.188 (n=83) | -0.558 (n=32) | -0.596 (n=29) |
| Blend | Alta-Collins (stake, provisional) | 6 | N | too few (1) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | NW | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | S | too few (1) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | SW | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 6 | W | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | E | too few (5) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | N | -0.023 (n=33) | too few (4) | too few (4) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | NW | -0.066 (n=76) | too few (16) | -0.251 (n=20) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | S | too few (17) | too few (2) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | SW | +0.061 (n=77) | too few (18) | +0.028 (n=21) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | W | -0.015 (n=84) | -0.105 (n=31) | -0.094 (n=27) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | E | too few (5) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | N | -0.020 (n=33) | too few (4) | too few (4) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | NW | -0.056 (n=76) | too few (16) | -0.222 (n=20) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | S | too few (17) | too few (2) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | SW | +0.054 (n=77) | too few (18) | -0.066 (n=21) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | W | -0.076 (n=84) | -0.282 (n=31) | -0.251 (n=27) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | E | too few (5) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | N | +0.002 (n=33) | too few (4) | too few (4) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | NW | -0.024 (n=76) | too few (16) | -0.173 (n=20) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | S | too few (17) | too few (2) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | SW | +0.058 (n=77) | too few (18) | -0.111 (n=21) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | W | -0.107 (n=84) | -0.370 (n=31) | -0.351 (n=27) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | E | too few (5) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | N | -0.026 (n=33) | too few (4) | too few (4) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | NW | -0.031 (n=76) | too few (16) | -0.193 (n=20) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | S | too few (17) | too few (2) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | SW | +0.065 (n=77) | too few (18) | -0.152 (n=21) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | W | -0.114 (n=84) | -0.418 (n=31) | -0.394 (n=27) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | E | too few (5) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | N | -0.021 (n=33) | too few (4) | too few (4) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | NW | -0.037 (n=76) | too few (16) | -0.247 (n=20) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | S | too few (17) | too few (2) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | SW | +0.046 (n=77) | too few (18) | -0.249 (n=21) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | W | -0.101 (n=84) | -0.419 (n=31) | -0.375 (n=27) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | E | too few (5) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | N | -0.006 (n=33) | too few (4) | too few (4) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | NW | -0.041 (n=76) | too few (16) | -0.265 (n=20) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | S | too few (17) | too few (2) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | SW | +0.093 (n=77) | too few (18) | -0.244 (n=21) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | W | -0.092 (n=84) | -0.406 (n=31) | -0.384 (n=27) |
| Blend | Berthoud Summit (SNOTEL) | 1 | E | too few (2) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | N | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | NW | -0.007 (n=61) | too few (10) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | S | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | SW | too few (6) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | W | -0.037 (n=227) | -0.182 (n=37) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | E | too few (2) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | N | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | NW | +0.009 (n=61) | too few (10) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | S | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | SW | too few (6) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | W | -0.039 (n=227) | -0.231 (n=37) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | E | too few (2) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | N | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | NW | +0.012 (n=61) | too few (10) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | S | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | SW | too few (6) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | W | -0.030 (n=227) | -0.250 (n=37) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | E | too few (2) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | N | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | NW | +0.009 (n=61) | too few (10) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | S | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | SW | too few (6) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | W | -0.030 (n=227) | -0.273 (n=37) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | E | too few (2) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | N | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | NW | +0.006 (n=61) | too few (10) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | S | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | SW | too few (6) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | W | -0.025 (n=227) | -0.274 (n=37) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | E | too few (2) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | N | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | NW | +0.014 (n=61) | too few (10) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | S | too few (1) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | SW | too few (6) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | W | -0.023 (n=227) | -0.274 (n=37) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | N | too few (5) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | NW | -0.017 (n=88) | too few (7) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | S | too few (4) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | SW | -0.076 (n=89) | too few (19) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | W | -0.087 (n=113) | -0.382 (n=23) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | N | too few (5) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | NW | -0.030 (n=88) | too few (7) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | S | too few (4) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | SW | -0.088 (n=89) | too few (19) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | W | -0.099 (n=113) | -0.408 (n=23) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | N | too few (5) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | NW | -0.029 (n=88) | too few (7) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | S | too few (4) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | SW | -0.077 (n=89) | too few (19) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | W | -0.109 (n=113) | -0.453 (n=23) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | N | too few (5) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | NW | -0.034 (n=88) | too few (7) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | S | too few (4) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | SW | -0.072 (n=89) | too few (19) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | W | -0.113 (n=113) | -0.472 (n=23) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | N | too few (5) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | NW | -0.038 (n=88) | too few (7) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | S | too few (4) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | SW | -0.070 (n=89) | too few (19) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | W | -0.118 (n=113) | -0.506 (n=23) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | N | too few (5) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | NW | -0.041 (n=88) | too few (7) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | S | too few (4) | too few (1) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | SW | -0.074 (n=89) | too few (19) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | W | -0.113 (n=113) | -0.499 (n=23) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | N | too few (3) | too few (1) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | NW | +0.013 (n=88) | too few (5) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | S | too few (3) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | SW | +0.027 (n=39) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | W | -0.011 (n=165) | -0.113 (n=22) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | N | too few (3) | too few (1) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | NW | +0.009 (n=88) | too few (5) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | S | too few (3) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | SW | +0.038 (n=39) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | W | -0.030 (n=165) | -0.202 (n=22) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | N | too few (3) | too few (1) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | NW | +0.011 (n=88) | too few (5) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | S | too few (3) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | SW | +0.059 (n=39) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | W | -0.031 (n=165) | -0.218 (n=22) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | N | too few (3) | too few (1) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | NW | +0.010 (n=88) | too few (5) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | S | too few (3) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | SW | +0.065 (n=39) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | W | -0.035 (n=165) | -0.250 (n=22) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | N | too few (3) | too few (1) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | NW | +0.007 (n=88) | too few (5) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | S | too few (3) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | SW | +0.072 (n=39) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | W | -0.034 (n=165) | -0.292 (n=22) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | N | too few (3) | too few (1) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | NW | +0.007 (n=88) | too few (5) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | S | too few (3) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | SE | too few (5) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | SW | +0.082 (n=39) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | W | -0.040 (n=165) | -0.301 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | N | too few (12) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | NW | -0.013 (n=38) | too few (3) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | S | too few (1) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | SE | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | SW | +0.069 (n=66) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | W | +0.011 (n=124) | -0.140 (n=33) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | N | too few (12) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | NW | -0.037 (n=38) | too few (3) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | S | too few (1) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | SE | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | SW | +0.039 (n=66) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | W | -0.021 (n=124) | -0.211 (n=33) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | N | too few (12) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | NW | -0.040 (n=38) | too few (3) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | S | too few (1) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | SE | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | SW | +0.062 (n=66) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | W | -0.030 (n=124) | -0.250 (n=33) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | N | too few (12) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | NW | -0.037 (n=38) | too few (3) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | S | too few (1) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | SE | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | SW | +0.059 (n=66) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | W | -0.033 (n=124) | -0.272 (n=33) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | N | too few (12) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | NW | -0.036 (n=38) | too few (3) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | S | too few (1) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | SE | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | SW | +0.071 (n=66) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | W | -0.040 (n=124) | -0.309 (n=33) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | N | too few (12) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | NW | -0.014 (n=38) | too few (3) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | S | too few (1) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | SW | +0.058 (n=66) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | W | -0.041 (n=124) | -0.352 (n=33) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | E | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | NW | +0.017 (n=82) | too few (6) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | S | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | SW | +0.050 (n=20) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | W | -0.015 (n=191) | -0.230 (n=21) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | E | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | NW | +0.012 (n=82) | too few (6) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | S | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | SW | +0.070 (n=20) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | W | -0.024 (n=191) | -0.307 (n=21) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | E | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | NW | +0.010 (n=82) | too few (6) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | S | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | SW | +0.118 (n=20) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | W | -0.018 (n=191) | -0.348 (n=21) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | E | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | NW | +0.004 (n=82) | too few (6) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | S | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | SW | +0.119 (n=20) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | W | -0.020 (n=191) | -0.355 (n=21) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | E | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | NW | +0.008 (n=82) | too few (6) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | S | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | SW | +0.153 (n=20) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | W | -0.020 (n=191) | -0.364 (n=21) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | E | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | NW | +0.013 (n=82) | too few (6) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | S | too few (2) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | SW | +0.159 (n=20) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | W | -0.022 (n=191) | -0.373 (n=21) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | E | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | N | too few (5) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | NE | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | NW | +0.002 (n=88) | too few (5) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | S | too few (4) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | SW | +0.012 (n=89) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | W | -0.026 (n=113) | too few (17) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | E | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | N | too few (5) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | NE | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | NW | -0.011 (n=88) | too few (5) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | S | too few (4) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | SW | -0.000 (n=89) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | W | -0.038 (n=113) | too few (17) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | E | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | N | too few (5) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | NE | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | NW | -0.010 (n=88) | too few (5) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | S | too few (4) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | SW | +0.010 (n=89) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | W | -0.048 (n=113) | too few (17) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | E | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | N | too few (5) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | NE | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | NW | -0.015 (n=88) | too few (5) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | S | too few (4) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | SW | +0.016 (n=89) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | W | -0.052 (n=113) | too few (17) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | E | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | N | too few (5) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | NE | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | NW | -0.018 (n=88) | too few (5) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | S | too few (4) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | SW | +0.017 (n=89) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | W | -0.057 (n=113) | too few (17) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | N | too few (5) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | NE | too few (1) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | NW | -0.021 (n=88) | too few (5) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | S | too few (4) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | SW | +0.014 (n=89) | too few (9) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | W | -0.052 (n=113) | too few (17) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | E | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | N | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | NW | +0.012 (n=82) | too few (7) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | S | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | SW | +0.045 (n=20) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | W | +0.003 (n=191) | too few (19) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | E | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | N | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | NW | +0.007 (n=82) | too few (7) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | S | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | SW | +0.065 (n=20) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | W | -0.007 (n=191) | too few (19) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | E | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | N | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | NW | +0.005 (n=82) | too few (7) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | S | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | SW | +0.113 (n=20) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | W | -0.001 (n=191) | too few (19) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | E | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | N | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | NW | -0.001 (n=82) | too few (7) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | S | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | SW | +0.114 (n=20) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | W | -0.003 (n=191) | too few (19) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | E | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | N | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | NW | +0.003 (n=82) | too few (7) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | S | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | SW | +0.148 (n=20) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | W | -0.002 (n=191) | too few (19) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | E | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | NW | +0.008 (n=82) | too few (7) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | S | too few (2) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | SW | +0.154 (n=20) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | W | -0.005 (n=191) | too few (19) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | E | too few (2) | too few (1) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | N | too few (18) | too few (1) | too few (2) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NE | too few (5) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | NW | +0.010 (n=68) | too few (2) | too few (4) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | S | too few (5) | too few (1) | too few (3) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | SW | +0.066 (n=58) | too few (19) | +0.082 (n=26) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | W | +0.111 (n=148) | +0.210 (n=46) | +0.183 (n=56) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | E | too few (2) | too few (1) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | N | too few (18) | too few (1) | too few (2) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NE | too few (5) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | NW | +0.002 (n=68) | too few (2) | too few (4) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | S | too few (5) | too few (1) | too few (3) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | SW | +0.031 (n=58) | too few (19) | +0.002 (n=26) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | W | +0.045 (n=148) | +0.060 (n=46) | +0.067 (n=56) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | E | too few (2) | too few (1) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | N | too few (18) | too few (1) | too few (2) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NE | too few (5) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | NW | -0.002 (n=68) | too few (2) | too few (4) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | S | too few (5) | too few (1) | too few (3) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | SW | +0.057 (n=58) | too few (19) | +0.036 (n=26) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | W | +0.048 (n=148) | +0.030 (n=46) | +0.051 (n=56) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | E | too few (2) | too few (1) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | N | too few (18) | too few (1) | too few (2) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NE | too few (5) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | NW | +0.004 (n=68) | too few (2) | too few (4) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | S | too few (5) | too few (1) | too few (3) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | SW | +0.071 (n=58) | too few (19) | +0.051 (n=26) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | W | +0.043 (n=148) | -0.008 (n=46) | +0.039 (n=56) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | E | too few (2) | too few (1) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | N | too few (18) | too few (1) | too few (2) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NE | too few (5) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | NW | +0.021 (n=68) | too few (2) | too few (4) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | S | too few (5) | too few (1) | too few (3) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | SW | +0.071 (n=58) | too few (19) | +0.017 (n=26) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | W | +0.035 (n=148) | -0.068 (n=46) | -0.009 (n=56) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | E | too few (2) | too few (1) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | N | too few (18) | too few (1) | too few (2) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NE | too few (5) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NW | +0.047 (n=68) | too few (2) | too few (4) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | S | too few (5) | too few (1) | too few (3) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | SW | +0.042 (n=58) | too few (19) | -0.001 (n=26) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | W | +0.035 (n=148) | -0.122 (n=46) | -0.057 (n=56) |
| Blend | Snowbird (SNOTEL) | 1 | E | too few (5) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 1 | N | -0.020 (n=33) | too few (4) | too few (4) |
| Blend | Snowbird (SNOTEL) | 1 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 1 | NW | -0.012 (n=76) | too few (16) | -0.041 (n=20) |
| Blend | Snowbird (SNOTEL) | 1 | S | too few (17) | too few (3) | too few (3) |
| Blend | Snowbird (SNOTEL) | 1 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 1 | SW | +0.021 (n=77) | too few (18) | -0.068 (n=21) |
| Blend | Snowbird (SNOTEL) | 1 | W | +0.052 (n=84) | +0.050 (n=26) | +0.072 (n=27) |
| Blend | Snowbird (SNOTEL) | 2 | E | too few (5) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 2 | N | -0.017 (n=33) | too few (4) | too few (4) |
| Blend | Snowbird (SNOTEL) | 2 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 2 | NW | -0.002 (n=76) | too few (16) | -0.012 (n=20) |
| Blend | Snowbird (SNOTEL) | 2 | S | too few (17) | too few (3) | too few (3) |
| Blend | Snowbird (SNOTEL) | 2 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 2 | SW | +0.014 (n=77) | too few (18) | -0.161 (n=21) |
| Blend | Snowbird (SNOTEL) | 2 | W | -0.010 (n=84) | -0.142 (n=26) | -0.084 (n=27) |
| Blend | Snowbird (SNOTEL) | 3 | E | too few (5) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 3 | N | +0.005 (n=33) | too few (4) | too few (4) |
| Blend | Snowbird (SNOTEL) | 3 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 3 | NW | +0.030 (n=76) | too few (16) | +0.037 (n=20) |
| Blend | Snowbird (SNOTEL) | 3 | S | too few (17) | too few (3) | too few (3) |
| Blend | Snowbird (SNOTEL) | 3 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 3 | SW | +0.018 (n=77) | too few (18) | -0.206 (n=21) |
| Blend | Snowbird (SNOTEL) | 3 | W | -0.040 (n=84) | -0.251 (n=26) | -0.184 (n=27) |
| Blend | Snowbird (SNOTEL) | 4 | E | too few (5) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 4 | N | -0.023 (n=33) | too few (4) | too few (4) |
| Blend | Snowbird (SNOTEL) | 4 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 4 | NW | +0.023 (n=76) | too few (16) | +0.017 (n=20) |
| Blend | Snowbird (SNOTEL) | 4 | S | too few (17) | too few (3) | too few (3) |
| Blend | Snowbird (SNOTEL) | 4 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 4 | SW | +0.025 (n=77) | too few (18) | -0.247 (n=21) |
| Blend | Snowbird (SNOTEL) | 4 | W | -0.047 (n=84) | -0.293 (n=26) | -0.227 (n=27) |
| Blend | Snowbird (SNOTEL) | 5 | E | too few (5) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 5 | N | -0.018 (n=33) | too few (4) | too few (4) |
| Blend | Snowbird (SNOTEL) | 5 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 5 | NW | +0.017 (n=76) | too few (16) | -0.037 (n=20) |
| Blend | Snowbird (SNOTEL) | 5 | S | too few (17) | too few (3) | too few (3) |
| Blend | Snowbird (SNOTEL) | 5 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 5 | SW | +0.006 (n=77) | too few (18) | -0.345 (n=21) |
| Blend | Snowbird (SNOTEL) | 5 | W | -0.034 (n=84) | -0.279 (n=26) | -0.208 (n=27) |
| Blend | Snowbird (SNOTEL) | 6 | E | too few (5) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 6 | N | -0.003 (n=33) | too few (4) | too few (4) |
| Blend | Snowbird (SNOTEL) | 6 | NE | too few (9) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 6 | NW | +0.013 (n=76) | too few (16) | -0.055 (n=20) |
| Blend | Snowbird (SNOTEL) | 6 | S | too few (17) | too few (3) | too few (3) |
| Blend | Snowbird (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 6 | SW | +0.052 (n=77) | too few (18) | -0.339 (n=21) |
| Blend | Snowbird (SNOTEL) | 6 | W | -0.026 (n=84) | -0.263 (n=26) | -0.217 (n=27) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | E | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | N | too few (4) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | NW | +0.024 (n=35) | too few (3) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | S | too few (1) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | SW | -0.025 (n=44) | too few (6) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | W | -0.081 (n=214) | -0.276 (n=68) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | E | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | N | too few (4) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | NW | +0.021 (n=35) | too few (3) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | S | too few (1) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | SW | +0.017 (n=44) | too few (6) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | W | -0.106 (n=214) | -0.341 (n=68) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | E | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | N | too few (4) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | NW | +0.029 (n=35) | too few (3) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | S | too few (1) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | SW | +0.037 (n=44) | too few (6) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | W | -0.107 (n=214) | -0.360 (n=68) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | E | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | N | too few (4) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | NW | +0.035 (n=35) | too few (3) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | S | too few (1) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | SW | +0.058 (n=44) | too few (6) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | W | -0.113 (n=214) | -0.399 (n=68) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | E | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | N | too few (4) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | NW | +0.020 (n=35) | too few (3) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | S | too few (1) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | SW | +0.052 (n=44) | too few (6) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | W | -0.112 (n=214) | -0.409 (n=68) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | E | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | N | too few (4) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | NE | too few (3) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | NW | +0.035 (n=35) | too few (3) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | S | too few (1) | too few (0) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | SW | +0.083 (n=44) | too few (6) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | W | -0.115 (n=214) | -0.437 (n=68) | too few (0) |

### By 700 hPa temperature (all seasons)

| model | series | lead | tbin | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | cold | -0.288 (n=43) | too few (19) | -0.464 (n=26) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | cool | -0.337 (n=107) | -0.692 (n=51) | -0.682 (n=52) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | mild | -0.137 (n=123) | -0.583 (n=30) | -0.626 (n=27) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 1 | warm | -0.009 (n=96) | too few (4) | too few (3) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | cold | -0.290 (n=43) | too few (19) | -0.465 (n=26) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | cool | -0.319 (n=107) | -0.654 (n=51) | -0.640 (n=52) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | mild | -0.135 (n=122) | -0.583 (n=29) | -0.616 (n=26) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 2 | warm | -0.017 (n=96) | too few (4) | too few (3) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | cold | -0.286 (n=43) | too few (19) | -0.464 (n=26) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | cool | -0.331 (n=107) | -0.680 (n=51) | -0.665 (n=52) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | mild | -0.138 (n=121) | -0.625 (n=28) | -0.677 (n=25) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 3 | warm | -0.015 (n=96) | too few (4) | too few (3) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | cold | -0.294 (n=43) | too few (19) | -0.471 (n=26) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | cool | -0.315 (n=106) | -0.656 (n=50) | -0.645 (n=51) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | mild | -0.135 (n=121) | -0.637 (n=28) | -0.695 (n=25) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 4 | warm | -0.006 (n=96) | too few (4) | too few (3) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | cold | -0.301 (n=43) | too few (19) | -0.496 (n=26) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | cool | -0.315 (n=105) | -0.667 (n=49) | -0.649 (n=50) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | mild | -0.120 (n=121) | -0.624 (n=28) | -0.671 (n=25) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 5 | warm | -0.010 (n=96) | too few (4) | too few (3) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | cold | -0.280 (n=43) | too few (19) | -0.493 (n=23) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | cool | -0.261 (n=107) | -0.658 (n=40) | -0.480 (n=54) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | mild | -0.111 (n=125) | -0.463 (n=32) | -0.437 (n=28) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 1 | warm | -0.001 (n=94) | too few (4) | too few (3) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | cold | -0.290 (n=43) | too few (19) | -0.510 (n=23) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | cool | -0.255 (n=107) | -0.645 (n=40) | -0.457 (n=54) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | mild | -0.110 (n=124) | -0.455 (n=31) | -0.413 (n=27) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 2 | warm | -0.005 (n=94) | too few (4) | too few (3) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | cold | -0.264 (n=43) | too few (19) | -0.465 (n=23) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | cool | -0.269 (n=107) | -0.698 (n=40) | -0.495 (n=54) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | mild | -0.116 (n=123) | -0.503 (n=30) | -0.488 (n=26) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 3 | warm | -0.008 (n=94) | too few (4) | too few (3) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | cold | -0.268 (n=43) | too few (19) | -0.468 (n=23) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | cool | -0.260 (n=106) | -0.663 (n=40) | -0.495 (n=53) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | mild | -0.118 (n=123) | -0.539 (n=30) | -0.509 (n=26) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 4 | warm | +0.004 (n=94) | too few (4) | too few (3) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | cold | -0.279 (n=43) | too few (19) | -0.506 (n=23) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | cool | -0.263 (n=105) | -0.670 (n=40) | -0.510 (n=52) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | mild | -0.103 (n=123) | -0.511 (n=30) | -0.485 (n=26) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 5 | warm | -0.004 (n=94) | too few (4) | too few (3) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | cold | -0.258 (n=42) | too few (18) | -0.480 (n=22) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | cool | -0.257 (n=105) | -0.697 (n=40) | -0.512 (n=52) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | mild | -0.106 (n=123) | -0.535 (n=30) | -0.510 (n=26) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Atwater (Alta) (SNOTEL) | 6 | warm | +0.007 (n=94) | too few (4) | too few (3) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | cold | -0.052 (n=35) | too few (6) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | cool | -0.111 (n=104) | -0.268 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | mild | -0.065 (n=133) | -0.251 (n=22) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 1 | warm | -0.021 (n=96) | too few (5) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | cold | -0.057 (n=35) | too few (6) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | cool | -0.106 (n=104) | -0.282 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | mild | -0.066 (n=132) | -0.275 (n=22) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 2 | warm | -0.020 (n=96) | too few (5) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | cold | -0.045 (n=35) | too few (6) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | cool | -0.110 (n=104) | -0.293 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | mild | -0.071 (n=132) | -0.303 (n=22) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 3 | warm | -0.019 (n=95) | too few (5) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | cold | -0.048 (n=35) | too few (6) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | cool | -0.106 (n=104) | -0.317 (n=30) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | mild | -0.068 (n=131) | -0.320 (n=22) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 4 | warm | -0.018 (n=95) | too few (5) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | cold | -0.045 (n=35) | too few (6) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | cool | -0.089 (n=103) | -0.282 (n=29) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | mild | -0.062 (n=131) | -0.331 (n=22) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 5 | warm | -0.016 (n=95) | too few (5) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | cold | -0.015 (n=35) | too few (6) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | cool | -0.111 (n=102) | -0.356 (n=29) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | mild | -0.060 (n=131) | -0.330 (n=22) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Berthoud Summit (SNOTEL) | 6 | warm | +0.000 (n=95) | too few (5) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | cold | -0.062 (n=25) | too few (3) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | cool | -0.092 (n=72) | -0.310 (n=20) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | mild | -0.065 (n=105) | -0.306 (n=24) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 1 | warm | -0.015 (n=95) | too few (4) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | cold | -0.069 (n=25) | too few (3) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | cool | -0.083 (n=72) | -0.309 (n=20) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | mild | -0.074 (n=105) | -0.318 (n=24) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 2 | warm | -0.010 (n=95) | too few (4) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | cold | -0.058 (n=25) | too few (3) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | cool | -0.093 (n=72) | -0.332 (n=20) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | mild | -0.103 (n=105) | -0.405 (n=24) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 3 | warm | -0.011 (n=95) | too few (4) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | cold | -0.057 (n=25) | too few (3) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | cool | -0.087 (n=72) | -0.307 (n=20) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | mild | -0.090 (n=105) | -0.387 (n=24) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 4 | warm | -0.011 (n=95) | too few (4) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | cold | -0.074 (n=25) | too few (3) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | cool | -0.075 (n=72) | -0.311 (n=20) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | mild | -0.100 (n=105) | -0.421 (n=24) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 5 | warm | +0.007 (n=95) | too few (4) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | cold | -0.047 (n=25) | too few (3) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | cool | -0.076 (n=72) | -0.290 (n=20) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | mild | -0.084 (n=105) | -0.441 (n=24) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Castle Peak (SNOTEL) | 6 | warm | +0.019 (n=95) | too few (4) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | cold | +0.015 (n=31) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | cool | -0.026 (n=106) | too few (18) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | mild | -0.012 (n=134) | too few (13) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 1 | warm | -0.001 (n=97) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | cold | +0.015 (n=31) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | cool | -0.019 (n=106) | too few (18) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | mild | -0.012 (n=133) | too few (13) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 2 | warm | -0.001 (n=97) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | cold | +0.011 (n=31) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | cool | -0.019 (n=106) | too few (18) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | mild | -0.019 (n=133) | too few (13) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 3 | warm | +0.009 (n=96) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | cold | +0.011 (n=31) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | cool | -0.026 (n=106) | too few (18) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | mild | -0.022 (n=132) | too few (13) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 4 | warm | +0.006 (n=96) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | cold | +0.033 (n=31) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | cool | -0.014 (n=105) | too few (18) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | mild | -0.013 (n=132) | too few (13) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 5 | warm | +0.004 (n=96) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | cold | +0.023 (n=31) | too few (2) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | cool | -0.018 (n=104) | too few (18) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | mild | -0.013 (n=132) | too few (13) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Copper Mountain (SNOTEL) | 6 | warm | +0.020 (n=96) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | cold | -0.086 (n=69) | -0.321 (n=21) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | cool | -0.043 (n=106) | -0.217 (n=30) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | mild | -0.041 (n=94) | too few (14) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | very cold | too few (19) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 1 | warm | -0.035 (n=29) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | cold | -0.061 (n=69) | -0.300 (n=21) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | cool | -0.052 (n=105) | -0.275 (n=29) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | mild | -0.044 (n=94) | too few (14) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | very cold | too few (19) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 2 | warm | -0.039 (n=29) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | cold | -0.078 (n=69) | -0.312 (n=21) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | cool | -0.044 (n=105) | -0.265 (n=29) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | mild | -0.041 (n=93) | too few (14) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | very cold | too few (19) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 3 | warm | -0.028 (n=29) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | cold | -0.095 (n=69) | -0.359 (n=21) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | cool | -0.051 (n=104) | -0.284 (n=28) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | mild | -0.044 (n=93) | too few (14) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | very cold | too few (19) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 4 | warm | -0.020 (n=29) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | cold | -0.100 (n=68) | -0.380 (n=21) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | cool | -0.024 (n=104) | -0.232 (n=28) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | mild | -0.028 (n=93) | too few (14) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | very cold | too few (19) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 5 | warm | -0.025 (n=29) | too few (1) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | cold | -0.087 (n=67) | -0.354 (n=21) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | cool | -0.042 (n=104) | -0.326 (n=28) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | mild | -0.032 (n=93) | too few (14) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | very cold | too few (19) | too few (2) | too few (0) |
| IFS 0.25 | Grand Targhee (SNOTEL) | 6 | warm | +0.009 (n=29) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | cold | +0.020 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | cool | -0.039 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | mild | -0.019 (n=137) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 1 | warm | +0.005 (n=94) | too few (3) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | cold | +0.019 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | cool | -0.036 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | mild | -0.027 (n=136) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 2 | warm | +0.004 (n=94) | too few (3) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | cold | +0.024 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | cool | -0.034 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | mild | -0.026 (n=136) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 3 | warm | +0.003 (n=93) | too few (3) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | cold | +0.019 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | cool | -0.023 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | mild | -0.034 (n=135) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 4 | warm | +0.001 (n=93) | too few (3) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | cold | +0.035 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | cool | -0.010 (n=102) | too few (18) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | mild | -0.023 (n=135) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 5 | warm | +0.003 (n=93) | too few (3) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | cold | +0.040 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | cool | -0.037 (n=101) | too few (18) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | mild | -0.014 (n=135) | too few (13) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Grizzly Peak (SNOTEL) | 6 | warm | +0.017 (n=93) | too few (3) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | cold | +0.022 (n=26) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | cool | -0.012 (n=98) | too few (17) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | mild | +0.003 (n=139) | -0.101 (n=21) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | very cold | too few (7) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 1 | warm | -0.006 (n=105) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | cold | +0.015 (n=26) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | cool | -0.000 (n=98) | too few (17) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | mild | +0.004 (n=138) | -0.091 (n=21) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | very cold | too few (7) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 2 | warm | -0.001 (n=105) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | cold | +0.025 (n=26) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | cool | -0.010 (n=98) | too few (17) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | mild | -0.024 (n=138) | -0.190 (n=21) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | very cold | too few (7) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 3 | warm | -0.003 (n=104) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | cold | +0.027 (n=26) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | cool | +0.006 (n=98) | too few (17) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | mild | -0.015 (n=137) | -0.210 (n=21) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | very cold | too few (7) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 4 | warm | -0.007 (n=104) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | cold | +0.011 (n=26) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | cool | +0.023 (n=97) | too few (17) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | mild | -0.029 (n=137) | -0.204 (n=21) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | very cold | too few (7) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 5 | warm | +0.009 (n=104) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | cold | +0.036 (n=26) | too few (2) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | cool | +0.024 (n=96) | too few (17) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | mild | -0.008 (n=137) | -0.195 (n=21) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | very cold | too few (7) | too few (1) | too few (0) |
| IFS 0.25 | Independence Pass (SNOTEL) | 6 | warm | +0.024 (n=104) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | cold | +0.002 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | cool | -0.030 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | mild | -0.003 (n=137) | too few (16) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 1 | warm | +0.012 (n=94) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | cold | +0.001 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | cool | -0.027 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | mild | -0.012 (n=136) | too few (16) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 2 | warm | +0.011 (n=94) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | cold | +0.006 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | cool | -0.026 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | mild | -0.011 (n=136) | too few (16) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 3 | warm | +0.010 (n=93) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | cold | +0.001 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | cool | -0.014 (n=103) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | mild | -0.017 (n=135) | too few (16) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 4 | warm | +0.008 (n=93) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | cold | +0.018 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | cool | -0.002 (n=102) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | mild | -0.007 (n=135) | too few (16) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 5 | warm | +0.011 (n=93) | too few (2) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | cold | +0.022 (n=34) | too few (1) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | cool | -0.029 (n=101) | too few (18) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | mild | +0.003 (n=135) | too few (16) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| IFS 0.25 | Loveland Basin (SNOTEL) | 6 | warm | +0.024 (n=93) | too few (2) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cold | -0.055 (n=65) | too few (16) | -0.117 (n=25) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cool | -0.097 (n=142) | -0.235 (n=50) | -0.167 (n=62) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | mild | -0.059 (n=113) | too few (19) | -0.190 (n=22) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | very cold | too few (19) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 1 | warm | +0.018 (n=36) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cold | -0.057 (n=65) | too few (16) | -0.121 (n=25) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cool | -0.115 (n=141) | -0.299 (n=49) | -0.211 (n=61) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | mild | -0.059 (n=113) | too few (19) | -0.187 (n=22) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | very cold | too few (19) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 2 | warm | +0.007 (n=36) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cold | -0.071 (n=65) | too few (16) | -0.141 (n=25) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cool | -0.115 (n=141) | -0.312 (n=49) | -0.221 (n=61) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | mild | -0.051 (n=112) | too few (18) | -0.208 (n=21) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | very cold | too few (19) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 3 | warm | +0.010 (n=36) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cold | -0.082 (n=65) | too few (16) | -0.177 (n=25) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cool | -0.117 (n=140) | -0.332 (n=48) | -0.227 (n=60) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | mild | -0.050 (n=112) | too few (18) | -0.244 (n=21) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | very cold | too few (19) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 4 | warm | +0.007 (n=36) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cold | -0.068 (n=64) | too few (16) | -0.187 (n=25) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cool | -0.093 (n=140) | -0.297 (n=48) | -0.185 (n=60) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | mild | -0.038 (n=112) | too few (18) | -0.171 (n=21) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | very cold | too few (19) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 5 | warm | +0.003 (n=36) | too few (0) | too few (0) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cold | -0.062 (n=63) | too few (16) | -0.166 (n=25) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cool | -0.098 (n=140) | -0.346 (n=48) | -0.222 (n=60) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | mild | -0.041 (n=112) | too few (18) | -0.245 (n=21) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | very cold | too few (19) | too few (1) | too few (4) |
| IFS 0.25 | Phillips Bench (Teton Pass) (SNOTEL) | 6 | warm | +0.032 (n=36) | too few (0) | too few (0) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | cold | -0.191 (n=43) | too few (16) | -0.327 (n=23) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | cool | -0.226 (n=107) | -0.543 (n=41) | -0.406 (n=54) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | mild | -0.089 (n=125) | -0.447 (n=27) | -0.351 (n=28) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | very cold | too few (6) | too few (1) | too few (2) |
| IFS 0.25 | Snowbird (SNOTEL) | 1 | warm | -0.019 (n=94) | too few (5) | too few (3) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | cold | -0.201 (n=43) | too few (16) | -0.345 (n=23) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | cool | -0.219 (n=107) | -0.518 (n=41) | -0.383 (n=54) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | mild | -0.081 (n=124) | -0.421 (n=26) | -0.298 (n=27) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | very cold | too few (6) | too few (1) | too few (2) |
| IFS 0.25 | Snowbird (SNOTEL) | 2 | warm | -0.023 (n=94) | too few (5) | too few (3) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | cold | -0.175 (n=43) | too few (16) | -0.299 (n=23) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | cool | -0.233 (n=107) | -0.577 (n=41) | -0.421 (n=54) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | mild | -0.088 (n=123) | -0.476 (n=25) | -0.368 (n=26) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | very cold | too few (6) | too few (1) | too few (2) |
| IFS 0.25 | Snowbird (SNOTEL) | 3 | warm | -0.026 (n=94) | too few (5) | too few (3) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | cold | -0.180 (n=43) | too few (16) | -0.303 (n=23) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | cool | -0.220 (n=106) | -0.562 (n=40) | -0.410 (n=53) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | mild | -0.090 (n=123) | -0.521 (n=25) | -0.390 (n=26) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | very cold | too few (6) | too few (1) | too few (2) |
| IFS 0.25 | Snowbird (SNOTEL) | 4 | warm | -0.014 (n=94) | too few (5) | too few (3) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | cold | -0.191 (n=43) | too few (16) | -0.341 (n=23) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | cool | -0.223 (n=105) | -0.565 (n=40) | -0.425 (n=52) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | mild | -0.075 (n=123) | -0.516 (n=25) | -0.365 (n=26) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | very cold | too few (6) | too few (1) | too few (2) |
| IFS 0.25 | Snowbird (SNOTEL) | 5 | warm | -0.022 (n=94) | too few (5) | too few (3) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | cold | -0.172 (n=42) | too few (16) | -0.316 (n=22) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | cool | -0.217 (n=105) | -0.583 (n=40) | -0.428 (n=52) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | mild | -0.078 (n=123) | -0.503 (n=25) | -0.391 (n=26) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | very cold | too few (6) | too few (1) | too few (2) |
| IFS 0.25 | Snowbird (SNOTEL) | 6 | warm | -0.012 (n=94) | too few (5) | too few (3) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | cold | -0.170 (n=46) | too few (19) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | cool | -0.185 (n=109) | -0.422 (n=45) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | mild | -0.081 (n=138) | -0.323 (n=33) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | very cold | too few (14) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 1 | warm | -0.044 (n=68) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | cold | -0.163 (n=46) | too few (19) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | cool | -0.189 (n=109) | -0.437 (n=45) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | mild | -0.082 (n=137) | -0.343 (n=33) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | very cold | too few (14) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 2 | warm | -0.038 (n=68) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | cold | -0.165 (n=46) | too few (19) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | cool | -0.191 (n=109) | -0.453 (n=45) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | mild | -0.104 (n=137) | -0.426 (n=33) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | very cold | too few (14) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 3 | warm | -0.043 (n=67) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | cold | -0.159 (n=46) | too few (19) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | cool | -0.196 (n=109) | -0.463 (n=45) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | mild | -0.123 (n=136) | -0.516 (n=32) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | very cold | too few (14) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 4 | warm | -0.033 (n=67) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | cold | -0.118 (n=46) | too few (19) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | cool | -0.172 (n=108) | -0.461 (n=44) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | mild | -0.109 (n=136) | -0.463 (n=32) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | very cold | too few (14) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 5 | warm | -0.029 (n=67) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | cold | -0.083 (n=46) | too few (19) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | cool | -0.192 (n=107) | -0.491 (n=44) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | mild | -0.066 (n=136) | -0.408 (n=32) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | very cold | too few (14) | too few (2) | too few (0) |
| IFS 0.25 | Tower (Buffalo Pass) (SNOTEL) | 6 | warm | -0.033 (n=67) | too few (2) | too few (0) |
| GEM | Alta-Collins (stake, provisional) | 1 | cold | -0.245 (n=44) | -0.496 (n=20) | -0.385 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 1 | cool | -0.183 (n=114) | -0.412 (n=53) | -0.390 (n=54) |
| GEM | Alta-Collins (stake, provisional) | 1 | mild | -0.034 (n=127) | -0.201 (n=33) | -0.219 (n=30) |
| GEM | Alta-Collins (stake, provisional) | 1 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Alta-Collins (stake, provisional) | 1 | warm | -0.005 (n=100) | too few (4) | too few (3) |
| GEM | Alta-Collins (stake, provisional) | 2 | cold | -0.248 (n=44) | -0.498 (n=20) | -0.394 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 2 | cool | -0.196 (n=114) | -0.457 (n=53) | -0.428 (n=54) |
| GEM | Alta-Collins (stake, provisional) | 2 | mild | -0.076 (n=126) | -0.362 (n=32) | -0.397 (n=29) |
| GEM | Alta-Collins (stake, provisional) | 2 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Alta-Collins (stake, provisional) | 2 | warm | +0.001 (n=100) | too few (4) | too few (3) |
| GEM | Alta-Collins (stake, provisional) | 3 | cold | -0.244 (n=44) | -0.506 (n=20) | -0.393 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 3 | cool | -0.191 (n=114) | -0.446 (n=53) | -0.419 (n=54) |
| GEM | Alta-Collins (stake, provisional) | 3 | mild | -0.046 (n=125) | -0.283 (n=31) | -0.339 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 3 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Alta-Collins (stake, provisional) | 3 | warm | -0.004 (n=100) | too few (4) | too few (3) |
| GEM | Alta-Collins (stake, provisional) | 4 | cold | -0.202 (n=44) | -0.451 (n=20) | -0.343 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 4 | cool | -0.215 (n=113) | -0.476 (n=53) | -0.452 (n=54) |
| GEM | Alta-Collins (stake, provisional) | 4 | mild | -0.067 (n=124) | -0.510 (n=30) | -0.574 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 4 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Alta-Collins (stake, provisional) | 4 | warm | +0.006 (n=99) | too few (4) | too few (3) |
| GEM | Alta-Collins (stake, provisional) | 5 | cold | -0.219 (n=44) | -0.478 (n=20) | -0.359 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 5 | cool | -0.207 (n=112) | -0.493 (n=53) | -0.475 (n=54) |
| GEM | Alta-Collins (stake, provisional) | 5 | mild | -0.101 (n=125) | -0.633 (n=31) | -0.674 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 5 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Alta-Collins (stake, provisional) | 5 | warm | +0.025 (n=100) | too few (4) | too few (3) |
| GEM | Alta-Collins (stake, provisional) | 6 | cold | -0.231 (n=44) | -0.472 (n=20) | -0.375 (n=27) |
| GEM | Alta-Collins (stake, provisional) | 6 | cool | -0.200 (n=111) | -0.520 (n=53) | -0.505 (n=54) |
| GEM | Alta-Collins (stake, provisional) | 6 | mild | -0.099 (n=125) | -0.604 (n=31) | -0.637 (n=28) |
| GEM | Alta-Collins (stake, provisional) | 6 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Alta-Collins (stake, provisional) | 6 | warm | +0.019 (n=100) | too few (4) | too few (3) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | cold | -0.232 (n=43) | too few (19) | -0.410 (n=23) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | cool | -0.103 (n=115) | -0.297 (n=44) | -0.188 (n=57) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | mild | -0.020 (n=128) | -0.187 (n=33) | -0.108 (n=30) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Atwater (Alta) (SNOTEL) | 1 | warm | +0.001 (n=98) | too few (4) | too few (3) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | cold | -0.226 (n=43) | too few (19) | -0.403 (n=23) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | cool | -0.130 (n=115) | -0.395 (n=44) | -0.251 (n=57) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | mild | -0.054 (n=127) | -0.272 (n=33) | -0.248 (n=29) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Atwater (Alta) (SNOTEL) | 2 | warm | +0.009 (n=98) | too few (4) | too few (3) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | cold | -0.219 (n=43) | too few (19) | -0.398 (n=23) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | cool | -0.115 (n=114) | -0.383 (n=43) | -0.238 (n=57) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | mild | -0.033 (n=127) | -0.205 (n=33) | -0.181 (n=29) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Atwater (Alta) (SNOTEL) | 3 | warm | +0.002 (n=98) | too few (4) | too few (3) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | cold | -0.177 (n=43) | too few (19) | -0.336 (n=23) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | cool | -0.151 (n=113) | -0.454 (n=43) | -0.295 (n=57) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | mild | -0.045 (n=126) | -0.415 (n=32) | -0.351 (n=28) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Atwater (Alta) (SNOTEL) | 4 | warm | +0.017 (n=97) | too few (4) | too few (3) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | cold | -0.197 (n=43) | too few (19) | -0.356 (n=23) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | cool | -0.140 (n=112) | -0.443 (n=43) | -0.303 (n=57) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | mild | -0.077 (n=127) | -0.480 (n=33) | -0.473 (n=29) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Atwater (Alta) (SNOTEL) | 5 | warm | +0.035 (n=98) | too few (4) | too few (3) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | cold | -0.199 (n=43) | too few (19) | -0.360 (n=23) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | cool | -0.140 (n=111) | -0.534 (n=42) | -0.370 (n=56) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | mild | -0.075 (n=127) | -0.422 (n=33) | -0.391 (n=29) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | very cold | too few (6) | too few (2) | too few (2) |
| GEM | Atwater (Alta) (SNOTEL) | 6 | warm | +0.033 (n=98) | too few (4) | too few (3) |
| GEM | Berthoud Summit (SNOTEL) | 1 | cold | -0.058 (n=35) | too few (6) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | cool | -0.119 (n=110) | -0.324 (n=31) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | mild | -0.064 (n=140) | -0.311 (n=22) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 1 | warm | -0.020 (n=98) | too few (5) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | cold | -0.061 (n=35) | too few (6) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | cool | -0.116 (n=110) | -0.349 (n=31) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | mild | -0.058 (n=139) | -0.282 (n=22) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 2 | warm | -0.025 (n=98) | too few (5) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | cold | -0.058 (n=35) | too few (6) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | cool | -0.108 (n=110) | -0.325 (n=31) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | mild | -0.061 (n=138) | -0.320 (n=22) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 3 | warm | -0.008 (n=98) | too few (5) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | cold | -0.079 (n=35) | too few (6) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | cool | -0.120 (n=110) | -0.347 (n=31) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | mild | -0.052 (n=137) | -0.314 (n=22) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 4 | warm | +0.001 (n=96) | too few (5) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | cold | -0.064 (n=35) | too few (6) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | cool | -0.092 (n=109) | -0.308 (n=31) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | mild | -0.062 (n=137) | -0.338 (n=22) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 5 | warm | -0.015 (n=98) | too few (5) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | cold | -0.062 (n=35) | too few (6) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | cool | -0.118 (n=108) | -0.357 (n=31) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | mild | -0.070 (n=137) | -0.392 (n=22) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Berthoud Summit (SNOTEL) | 6 | warm | +0.006 (n=98) | too few (5) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | cold | -0.044 (n=25) | too few (3) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | cool | -0.074 (n=72) | -0.266 (n=20) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | mild | -0.101 (n=105) | -0.390 (n=24) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 1 | warm | -0.030 (n=95) | too few (4) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | cold | -0.034 (n=25) | too few (3) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | cool | -0.076 (n=72) | -0.286 (n=20) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | mild | -0.100 (n=105) | -0.423 (n=24) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 2 | warm | -0.030 (n=95) | too few (4) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | cold | -0.040 (n=25) | too few (3) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | cool | -0.075 (n=72) | -0.303 (n=20) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | mild | -0.095 (n=105) | -0.425 (n=24) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 3 | warm | -0.025 (n=95) | too few (4) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | cold | -0.071 (n=25) | too few (3) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | cool | -0.094 (n=72) | -0.339 (n=20) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | mild | -0.091 (n=105) | -0.411 (n=24) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 4 | warm | -0.017 (n=93) | too few (4) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | cold | -0.023 (n=25) | too few (3) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | cool | -0.078 (n=72) | -0.369 (n=20) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | mild | -0.080 (n=105) | -0.436 (n=24) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 5 | warm | -0.011 (n=95) | too few (4) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | cold | -0.049 (n=25) | too few (3) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | cool | -0.097 (n=72) | -0.413 (n=20) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | mild | -0.086 (n=105) | -0.435 (n=24) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Castle Peak (SNOTEL) | 6 | warm | +0.015 (n=95) | too few (4) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | cold | +0.024 (n=31) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | cool | -0.025 (n=112) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | mild | -0.007 (n=142) | too few (14) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 1 | warm | -0.001 (n=98) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | cold | +0.018 (n=31) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | cool | -0.014 (n=112) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | mild | -0.008 (n=141) | too few (14) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 2 | warm | +0.002 (n=98) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | cold | +0.013 (n=31) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | cool | -0.009 (n=112) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | mild | -0.015 (n=140) | too few (14) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 3 | warm | +0.013 (n=98) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | cold | +0.006 (n=31) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | cool | -0.029 (n=112) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | mild | +0.002 (n=139) | too few (14) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 4 | warm | +0.015 (n=96) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | cold | +0.030 (n=31) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | cool | -0.011 (n=111) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | mild | -0.017 (n=139) | too few (14) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 5 | warm | +0.005 (n=98) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | cold | +0.018 (n=31) | too few (2) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | cool | -0.026 (n=110) | too few (19) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | mild | -0.006 (n=139) | too few (14) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Copper Mountain (SNOTEL) | 6 | warm | +0.029 (n=98) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | cold | +0.127 (n=69) | +0.076 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | cool | +0.286 (n=115) | +0.467 (n=32) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | mild | +0.112 (n=99) | too few (14) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | very cold | too few (19) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 1 | warm | -0.049 (n=30) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | cold | +0.101 (n=69) | -0.062 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | cool | +0.276 (n=114) | +0.467 (n=32) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | mild | +0.130 (n=99) | too few (14) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | very cold | too few (19) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 2 | warm | -0.030 (n=30) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | cold | +0.083 (n=69) | -0.062 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | cool | +0.247 (n=113) | +0.402 (n=32) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | mild | +0.142 (n=99) | too few (14) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | very cold | too few (19) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 3 | warm | -0.035 (n=30) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | cold | +0.104 (n=69) | -0.060 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | cool | +0.241 (n=112) | +0.254 (n=32) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | mild | +0.180 (n=97) | too few (14) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | very cold | too few (19) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 4 | warm | -0.027 (n=30) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | cold | +0.113 (n=69) | -0.120 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | cool | +0.270 (n=111) | +0.295 (n=32) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | mild | +0.213 (n=99) | too few (14) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | very cold | too few (19) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 5 | warm | -0.016 (n=30) | too few (1) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | cold | +0.100 (n=69) | -0.049 (n=21) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | cool | +0.231 (n=110) | +0.263 (n=32) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | mild | +0.163 (n=99) | too few (14) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | very cold | too few (19) | too few (2) | too few (0) |
| GEM | Grand Targhee (SNOTEL) | 6 | warm | +0.013 (n=30) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | cold | +0.016 (n=34) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | cool | -0.041 (n=109) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | mild | -0.039 (n=144) | too few (14) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 1 | warm | -0.001 (n=96) | too few (3) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | cold | +0.015 (n=34) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | cool | -0.035 (n=109) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | mild | -0.030 (n=143) | too few (14) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 2 | warm | -0.003 (n=96) | too few (3) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | cold | +0.015 (n=34) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | cool | -0.030 (n=109) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | mild | -0.032 (n=142) | too few (14) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 3 | warm | +0.008 (n=96) | too few (3) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | cold | +0.000 (n=34) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | cool | -0.045 (n=109) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | mild | -0.024 (n=141) | too few (14) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 4 | warm | +0.015 (n=94) | too few (3) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | cold | +0.016 (n=34) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | cool | -0.033 (n=108) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | mild | -0.032 (n=141) | too few (14) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 5 | warm | +0.002 (n=96) | too few (3) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | cold | +0.014 (n=34) | too few (1) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | cool | -0.049 (n=107) | too few (19) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | mild | -0.028 (n=141) | too few (14) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Grizzly Peak (SNOTEL) | 6 | warm | +0.024 (n=96) | too few (3) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | cold | +0.039 (n=26) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | cool | +0.004 (n=103) | too few (18) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | mild | -0.022 (n=148) | -0.162 (n=22) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | very cold | too few (7) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 1 | warm | -0.022 (n=106) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | cold | +0.049 (n=26) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | cool | +0.006 (n=103) | too few (18) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | mild | -0.019 (n=147) | -0.199 (n=22) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | very cold | too few (7) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 2 | warm | -0.021 (n=106) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | cold | +0.044 (n=26) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | cool | +0.013 (n=103) | too few (18) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | mild | -0.023 (n=146) | -0.224 (n=22) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | very cold | too few (7) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 3 | warm | -0.011 (n=106) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | cold | +0.014 (n=26) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | cool | -0.003 (n=103) | too few (18) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | mild | -0.012 (n=145) | -0.181 (n=22) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | very cold | too few (7) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 4 | warm | -0.011 (n=104) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | cold | +0.061 (n=26) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | cool | -0.001 (n=103) | too few (18) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | mild | -0.019 (n=144) | -0.261 (n=22) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | very cold | too few (7) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 5 | warm | -0.009 (n=106) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | cold | +0.035 (n=26) | too few (2) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | cool | -0.010 (n=102) | too few (18) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | mild | -0.016 (n=144) | -0.249 (n=22) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | very cold | too few (7) | too few (1) | too few (0) |
| GEM | Independence Pass (SNOTEL) | 6 | warm | +0.014 (n=106) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | cold | -0.001 (n=34) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | cool | -0.034 (n=109) | too few (19) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | mild | -0.024 (n=144) | too few (17) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 1 | warm | +0.007 (n=96) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | cold | -0.003 (n=34) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | cool | -0.028 (n=109) | too few (19) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | mild | -0.014 (n=143) | too few (17) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 2 | warm | +0.004 (n=96) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | cold | -0.003 (n=34) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | cool | -0.022 (n=109) | too few (19) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | mild | -0.016 (n=142) | too few (17) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 3 | warm | +0.015 (n=96) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | cold | -0.018 (n=34) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | cool | -0.038 (n=109) | too few (19) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | mild | -0.009 (n=141) | too few (17) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 4 | warm | +0.022 (n=94) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | cold | -0.001 (n=34) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | cool | -0.024 (n=108) | too few (19) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | mild | -0.017 (n=141) | too few (17) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 5 | warm | +0.009 (n=96) | too few (2) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | cold | -0.004 (n=34) | too few (1) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | cool | -0.042 (n=107) | too few (19) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | mild | -0.012 (n=141) | too few (17) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GEM | Loveland Basin (SNOTEL) | 6 | warm | +0.031 (n=96) | too few (2) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cold | -0.032 (n=65) | too few (16) | -0.071 (n=25) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cool | -0.045 (n=151) | -0.167 (n=51) | -0.097 (n=65) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | mild | +0.010 (n=118) | too few (19) | +0.008 (n=22) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | very cold | too few (19) | too few (1) | too few (4) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 1 | warm | -0.002 (n=37) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cold | -0.043 (n=65) | too few (16) | -0.095 (n=25) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cool | -0.056 (n=150) | -0.198 (n=51) | -0.110 (n=65) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | mild | +0.015 (n=118) | too few (19) | -0.010 (n=22) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | very cold | too few (19) | too few (1) | too few (4) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 2 | warm | +0.016 (n=37) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cold | -0.047 (n=65) | too few (16) | -0.096 (n=25) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cool | -0.068 (n=149) | -0.220 (n=51) | -0.127 (n=65) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | mild | +0.020 (n=118) | too few (19) | +0.007 (n=22) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | very cold | too few (19) | too few (1) | too few (4) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 3 | warm | -0.001 (n=37) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cold | -0.059 (n=65) | too few (16) | -0.124 (n=25) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cool | -0.068 (n=148) | -0.245 (n=51) | -0.130 (n=64) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | mild | +0.019 (n=116) | too few (19) | -0.036 (n=21) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | very cold | too few (19) | too few (1) | too few (4) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 4 | warm | +0.015 (n=37) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cold | -0.048 (n=65) | too few (16) | -0.123 (n=25) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cool | -0.071 (n=147) | -0.272 (n=51) | -0.158 (n=64) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | mild | +0.026 (n=118) | too few (19) | -0.082 (n=22) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | very cold | too few (19) | too few (1) | too few (4) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 5 | warm | +0.020 (n=37) | too few (0) | too few (0) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cold | -0.036 (n=65) | too few (16) | -0.158 (n=25) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cool | -0.064 (n=146) | -0.249 (n=51) | -0.138 (n=64) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | mild | +0.033 (n=118) | too few (19) | -0.074 (n=22) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | very cold | too few (19) | too few (1) | too few (4) |
| GEM | Phillips Bench (Teton Pass) (SNOTEL) | 6 | warm | +0.031 (n=37) | too few (0) | too few (0) |
| GEM | Snowbird (SNOTEL) | 1 | cold | -0.144 (n=43) | too few (16) | -0.245 (n=23) |
| GEM | Snowbird (SNOTEL) | 1 | cool | -0.064 (n=115) | -0.183 (n=44) | -0.106 (n=57) |
| GEM | Snowbird (SNOTEL) | 1 | mild | -0.001 (n=128) | -0.157 (n=29) | -0.038 (n=30) |
| GEM | Snowbird (SNOTEL) | 1 | very cold | too few (6) | too few (1) | too few (2) |
| GEM | Snowbird (SNOTEL) | 1 | warm | -0.016 (n=98) | too few (5) | too few (3) |
| GEM | Snowbird (SNOTEL) | 2 | cold | -0.138 (n=43) | too few (16) | -0.238 (n=23) |
| GEM | Snowbird (SNOTEL) | 2 | cool | -0.091 (n=115) | -0.292 (n=44) | -0.169 (n=57) |
| GEM | Snowbird (SNOTEL) | 2 | mild | -0.033 (n=127) | -0.269 (n=28) | -0.169 (n=29) |
| GEM | Snowbird (SNOTEL) | 2 | very cold | too few (6) | too few (1) | too few (2) |
| GEM | Snowbird (SNOTEL) | 2 | warm | -0.008 (n=98) | too few (5) | too few (3) |
| GEM | Snowbird (SNOTEL) | 3 | cold | -0.130 (n=43) | too few (16) | -0.233 (n=23) |
| GEM | Snowbird (SNOTEL) | 3 | cool | -0.077 (n=114) | -0.274 (n=44) | -0.155 (n=57) |
| GEM | Snowbird (SNOTEL) | 3 | mild | -0.011 (n=127) | -0.182 (n=28) | -0.102 (n=29) |
| GEM | Snowbird (SNOTEL) | 3 | very cold | too few (6) | too few (1) | too few (2) |
| GEM | Snowbird (SNOTEL) | 3 | warm | -0.015 (n=98) | too few (5) | too few (3) |
| GEM | Snowbird (SNOTEL) | 4 | cold | -0.088 (n=43) | too few (16) | -0.171 (n=23) |
| GEM | Snowbird (SNOTEL) | 4 | cool | -0.114 (n=113) | -0.347 (n=44) | -0.212 (n=57) |
| GEM | Snowbird (SNOTEL) | 4 | mild | -0.024 (n=126) | -0.425 (n=27) | -0.269 (n=28) |
| GEM | Snowbird (SNOTEL) | 4 | very cold | too few (6) | too few (1) | too few (2) |
| GEM | Snowbird (SNOTEL) | 4 | warm | -0.001 (n=97) | too few (5) | too few (3) |
| GEM | Snowbird (SNOTEL) | 5 | cold | -0.108 (n=43) | too few (16) | -0.191 (n=23) |
| GEM | Snowbird (SNOTEL) | 5 | cool | -0.103 (n=112) | -0.358 (n=44) | -0.221 (n=57) |
| GEM | Snowbird (SNOTEL) | 5 | mild | -0.056 (n=127) | -0.486 (n=28) | -0.394 (n=29) |
| GEM | Snowbird (SNOTEL) | 5 | very cold | too few (6) | too few (1) | too few (2) |
| GEM | Snowbird (SNOTEL) | 5 | warm | +0.018 (n=98) | too few (5) | too few (3) |
| GEM | Snowbird (SNOTEL) | 6 | cold | -0.110 (n=43) | too few (16) | -0.194 (n=23) |
| GEM | Snowbird (SNOTEL) | 6 | cool | -0.103 (n=111) | -0.411 (n=44) | -0.288 (n=56) |
| GEM | Snowbird (SNOTEL) | 6 | mild | -0.054 (n=127) | -0.455 (n=28) | -0.311 (n=29) |
| GEM | Snowbird (SNOTEL) | 6 | very cold | too few (6) | too few (1) | too few (2) |
| GEM | Snowbird (SNOTEL) | 6 | warm | +0.016 (n=98) | too few (5) | too few (3) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | cold | -0.136 (n=46) | too few (19) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | cool | -0.119 (n=115) | -0.290 (n=46) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | mild | -0.027 (n=147) | -0.093 (n=34) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | very cold | too few (14) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 1 | warm | -0.027 (n=68) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | cold | -0.132 (n=46) | too few (19) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | cool | -0.110 (n=115) | -0.273 (n=46) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | mild | -0.009 (n=146) | -0.084 (n=33) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | very cold | too few (14) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 2 | warm | -0.025 (n=68) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | cold | -0.109 (n=46) | too few (19) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | cool | -0.092 (n=115) | -0.285 (n=46) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | mild | -0.067 (n=145) | -0.331 (n=33) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | very cold | too few (14) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 3 | warm | -0.034 (n=68) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | cold | -0.111 (n=46) | too few (19) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | cool | -0.128 (n=115) | -0.341 (n=46) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | mild | -0.035 (n=144) | -0.291 (n=33) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | very cold | too few (14) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 4 | warm | -0.027 (n=66) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | cold | -0.128 (n=46) | too few (19) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | cool | -0.159 (n=114) | -0.443 (n=46) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | mild | -0.045 (n=144) | -0.470 (n=33) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | very cold | too few (14) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 5 | warm | -0.000 (n=68) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | cold | -0.117 (n=46) | too few (19) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | cool | -0.138 (n=113) | -0.405 (n=46) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | mild | -0.032 (n=144) | -0.425 (n=33) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | very cold | too few (14) | too few (2) | too few (0) |
| GEM | Tower (Buffalo Pass) (SNOTEL) | 6 | warm | +0.007 (n=68) | too few (2) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 1 | cold | -0.162 (n=44) | -0.359 (n=20) | -0.267 (n=27) |
| GFS | Alta-Collins (stake, provisional) | 1 | cool | -0.213 (n=114) | -0.444 (n=53) | -0.443 (n=54) |
| GFS | Alta-Collins (stake, provisional) | 1 | mild | -0.066 (n=126) | -0.319 (n=32) | -0.335 (n=29) |
| GFS | Alta-Collins (stake, provisional) | 1 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Alta-Collins (stake, provisional) | 1 | warm | -0.018 (n=100) | too few (4) | too few (3) |
| GFS | Alta-Collins (stake, provisional) | 2 | cold | -0.168 (n=44) | -0.335 (n=20) | -0.263 (n=27) |
| GFS | Alta-Collins (stake, provisional) | 2 | cool | -0.216 (n=114) | -0.477 (n=53) | -0.466 (n=54) |
| GFS | Alta-Collins (stake, provisional) | 2 | mild | -0.079 (n=125) | -0.437 (n=31) | -0.483 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 2 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Alta-Collins (stake, provisional) | 2 | warm | -0.010 (n=100) | too few (4) | too few (3) |
| GFS | Alta-Collins (stake, provisional) | 3 | cold | -0.170 (n=44) | -0.358 (n=20) | -0.291 (n=27) |
| GFS | Alta-Collins (stake, provisional) | 3 | cool | -0.240 (n=113) | -0.514 (n=53) | -0.497 (n=54) |
| GFS | Alta-Collins (stake, provisional) | 3 | mild | -0.113 (n=125) | -0.516 (n=31) | -0.571 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 3 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Alta-Collins (stake, provisional) | 3 | warm | -0.002 (n=100) | too few (4) | too few (3) |
| GFS | Alta-Collins (stake, provisional) | 4 | cold | -0.304 (n=44) | -0.617 (n=20) | -0.485 (n=27) |
| GFS | Alta-Collins (stake, provisional) | 4 | cool | -0.333 (n=112) | -0.685 (n=53) | -0.677 (n=54) |
| GFS | Alta-Collins (stake, provisional) | 4 | mild | -0.177 (n=125) | -0.723 (n=31) | -0.780 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 4 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Alta-Collins (stake, provisional) | 4 | warm | -0.021 (n=100) | too few (4) | too few (3) |
| GFS | Alta-Collins (stake, provisional) | 5 | cold | -0.317 (n=44) | -0.640 (n=20) | -0.508 (n=27) |
| GFS | Alta-Collins (stake, provisional) | 5 | cool | -0.362 (n=111) | -0.744 (n=53) | -0.727 (n=54) |
| GFS | Alta-Collins (stake, provisional) | 5 | mild | -0.182 (n=125) | -0.751 (n=31) | -0.804 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 5 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Alta-Collins (stake, provisional) | 5 | warm | -0.023 (n=100) | too few (4) | too few (3) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | cold | -0.148 (n=43) | too few (19) | -0.270 (n=23) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | cool | -0.152 (n=115) | -0.394 (n=44) | -0.274 (n=57) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | mild | -0.043 (n=128) | -0.190 (n=33) | -0.183 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Atwater (Alta) (SNOTEL) | 1 | warm | -0.005 (n=98) | too few (4) | too few (3) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | cold | -0.133 (n=43) | too few (19) | -0.234 (n=23) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | cool | -0.145 (n=115) | -0.416 (n=44) | -0.285 (n=57) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | mild | -0.062 (n=127) | -0.328 (n=33) | -0.313 (n=29) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Atwater (Alta) (SNOTEL) | 2 | warm | +0.001 (n=98) | too few (4) | too few (3) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | cold | -0.119 (n=43) | too few (19) | -0.226 (n=23) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | cool | -0.173 (n=114) | -0.509 (n=43) | -0.328 (n=57) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | mild | -0.078 (n=127) | -0.385 (n=33) | -0.360 (n=29) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Atwater (Alta) (SNOTEL) | 3 | warm | +0.012 (n=98) | too few (4) | too few (3) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | cold | -0.291 (n=43) | too few (19) | -0.514 (n=23) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | cool | -0.267 (n=113) | -0.693 (n=43) | -0.506 (n=57) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | mild | -0.147 (n=127) | -0.582 (n=33) | -0.557 (n=29) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Atwater (Alta) (SNOTEL) | 4 | warm | -0.012 (n=98) | too few (4) | too few (3) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | cold | -0.309 (n=43) | too few (19) | -0.554 (n=23) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | cool | -0.294 (n=112) | -0.758 (n=43) | -0.552 (n=57) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | mild | -0.155 (n=127) | -0.612 (n=33) | -0.586 (n=29) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Atwater (Alta) (SNOTEL) | 5 | warm | -0.012 (n=98) | too few (4) | too few (3) |
| GFS | Berthoud Summit (SNOTEL) | 1 | cold | -0.018 (n=35) | too few (6) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | cool | -0.067 (n=110) | -0.188 (n=31) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | mild | -0.037 (n=140) | -0.153 (n=22) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 1 | warm | -0.024 (n=98) | too few (5) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | cold | -0.032 (n=35) | too few (6) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | cool | -0.056 (n=110) | -0.173 (n=31) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | mild | -0.058 (n=139) | -0.309 (n=22) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 2 | warm | -0.011 (n=98) | too few (5) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | cold | -0.025 (n=35) | too few (6) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | cool | -0.059 (n=110) | -0.196 (n=31) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | mild | -0.057 (n=138) | -0.278 (n=22) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 3 | warm | +0.000 (n=98) | too few (5) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | cold | -0.082 (n=35) | too few (6) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | cool | -0.144 (n=110) | -0.370 (n=31) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | mild | -0.095 (n=137) | -0.418 (n=22) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 4 | warm | -0.029 (n=98) | too few (5) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | cold | -0.085 (n=35) | too few (6) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | cool | -0.160 (n=109) | -0.416 (n=31) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | mild | -0.100 (n=137) | -0.446 (n=22) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 5 | warm | -0.034 (n=98) | too few (5) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | cold | -0.004 (n=25) | too few (3) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | cool | -0.026 (n=72) | -0.143 (n=20) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | mild | -0.067 (n=105) | -0.318 (n=24) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 1 | warm | -0.013 (n=95) | too few (4) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | cold | -0.007 (n=25) | too few (3) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | cool | -0.055 (n=72) | -0.215 (n=20) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | mild | -0.078 (n=105) | -0.361 (n=24) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 2 | warm | -0.010 (n=95) | too few (4) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | cold | -0.014 (n=25) | too few (3) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | cool | -0.049 (n=72) | -0.274 (n=20) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | mild | -0.099 (n=105) | -0.435 (n=24) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 3 | warm | +0.013 (n=95) | too few (4) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | cold | -0.085 (n=25) | too few (3) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | cool | -0.142 (n=72) | -0.437 (n=20) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | mild | -0.125 (n=105) | -0.497 (n=24) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 4 | warm | -0.026 (n=95) | too few (4) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | cold | -0.095 (n=25) | too few (3) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | cool | -0.144 (n=72) | -0.449 (n=20) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | mild | -0.136 (n=105) | -0.529 (n=24) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 5 | warm | -0.025 (n=95) | too few (4) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | cold | +0.027 (n=31) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | cool | -0.011 (n=112) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | mild | -0.016 (n=142) | too few (14) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 1 | warm | -0.013 (n=98) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | cold | +0.023 (n=31) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | cool | -0.013 (n=112) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | mild | -0.008 (n=141) | too few (14) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 2 | warm | -0.003 (n=98) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | cold | +0.011 (n=31) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | cool | -0.023 (n=112) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | mild | -0.022 (n=140) | too few (14) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 3 | warm | +0.000 (n=98) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | cold | -0.030 (n=31) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | cool | -0.074 (n=112) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | mild | -0.058 (n=139) | too few (14) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 4 | warm | -0.015 (n=98) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | cold | -0.022 (n=31) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | cool | -0.085 (n=111) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | mild | -0.061 (n=139) | too few (14) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 5 | warm | -0.020 (n=98) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | cold | -0.013 (n=69) | -0.201 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | cool | +0.019 (n=115) | -0.153 (n=32) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | mild | -0.040 (n=99) | too few (14) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | very cold | too few (19) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 1 | warm | -0.034 (n=30) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | cold | -0.013 (n=69) | -0.201 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | cool | +0.011 (n=114) | -0.162 (n=32) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | mild | -0.029 (n=99) | too few (14) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | very cold | too few (19) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 2 | warm | -0.020 (n=30) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | cold | -0.046 (n=69) | -0.233 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | cool | +0.008 (n=113) | -0.186 (n=32) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | mild | -0.039 (n=99) | too few (14) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | very cold | too few (19) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 3 | warm | -0.013 (n=30) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | cold | -0.150 (n=69) | -0.462 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | cool | -0.092 (n=112) | -0.345 (n=32) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | mild | -0.079 (n=99) | too few (14) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | very cold | too few (19) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 4 | warm | -0.041 (n=30) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | cold | -0.166 (n=69) | -0.501 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | cool | -0.121 (n=111) | -0.399 (n=32) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | mild | -0.086 (n=99) | too few (14) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | very cold | too few (19) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 5 | warm | -0.044 (n=30) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | cold | +0.014 (n=34) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | cool | -0.036 (n=109) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | mild | -0.031 (n=144) | too few (14) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 1 | warm | -0.008 (n=96) | too few (3) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | cold | +0.009 (n=34) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | cool | -0.023 (n=109) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | mild | -0.039 (n=143) | too few (14) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 2 | warm | -0.001 (n=96) | too few (3) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | cold | -0.002 (n=34) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | cool | -0.028 (n=109) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | mild | -0.050 (n=142) | too few (14) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 3 | warm | +0.009 (n=96) | too few (3) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | cold | -0.025 (n=34) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | cool | -0.094 (n=109) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | mild | -0.078 (n=141) | too few (14) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 4 | warm | -0.013 (n=96) | too few (3) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | cold | -0.027 (n=34) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | cool | -0.110 (n=108) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | mild | -0.081 (n=141) | too few (14) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 5 | warm | -0.018 (n=96) | too few (3) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | cold | +0.077 (n=26) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | cool | +0.057 (n=103) | too few (18) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | mild | +0.010 (n=148) | -0.050 (n=22) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | very cold | too few (7) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 1 | warm | +0.000 (n=106) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | cold | +0.075 (n=26) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | cool | +0.027 (n=103) | too few (18) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | mild | +0.007 (n=147) | -0.105 (n=22) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | very cold | too few (7) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 2 | warm | +0.001 (n=106) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | cold | +0.069 (n=26) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | cool | +0.052 (n=103) | too few (18) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | mild | -0.007 (n=146) | -0.171 (n=22) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | very cold | too few (7) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 3 | warm | +0.018 (n=106) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | cold | -0.000 (n=26) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | cool | -0.035 (n=103) | too few (18) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | mild | -0.048 (n=145) | -0.304 (n=22) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | very cold | too few (7) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 4 | warm | -0.021 (n=106) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | cold | -0.010 (n=26) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | cool | -0.051 (n=103) | too few (18) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | mild | -0.060 (n=144) | -0.355 (n=22) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | very cold | too few (7) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 5 | warm | -0.020 (n=106) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | cold | -0.003 (n=34) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | cool | -0.029 (n=109) | too few (19) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | mild | -0.015 (n=144) | too few (17) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 1 | warm | -0.001 (n=96) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | cold | -0.009 (n=34) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | cool | -0.016 (n=109) | too few (19) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | mild | -0.024 (n=143) | too few (17) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 2 | warm | +0.007 (n=96) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | cold | -0.020 (n=34) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | cool | -0.021 (n=109) | too few (19) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | mild | -0.035 (n=142) | too few (17) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 3 | warm | +0.016 (n=96) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | cold | -0.043 (n=34) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | cool | -0.086 (n=109) | too few (19) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | mild | -0.062 (n=141) | too few (17) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 4 | warm | -0.005 (n=96) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | cold | -0.045 (n=34) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | cool | -0.102 (n=108) | too few (19) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | mild | -0.065 (n=141) | too few (17) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 5 | warm | -0.011 (n=96) | too few (2) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cold | +0.023 (n=65) | too few (16) | +0.004 (n=25) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cool | +0.021 (n=151) | +0.005 (n=51) | +0.037 (n=65) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | mild | +0.018 (n=118) | too few (19) | +0.026 (n=22) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | very cold | too few (19) | too few (1) | too few (4) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 1 | warm | +0.002 (n=37) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cold | +0.027 (n=65) | too few (16) | +0.025 (n=25) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cool | +0.013 (n=150) | -0.034 (n=51) | +0.019 (n=65) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | mild | +0.024 (n=118) | too few (19) | +0.007 (n=22) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | very cold | too few (19) | too few (1) | too few (4) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 2 | warm | +0.013 (n=37) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cold | -0.015 (n=65) | too few (16) | -0.062 (n=25) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cool | +0.017 (n=149) | -0.022 (n=51) | +0.015 (n=65) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | mild | +0.010 (n=118) | too few (19) | -0.027 (n=22) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | very cold | too few (19) | too few (1) | too few (4) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 3 | warm | +0.022 (n=37) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cold | -0.097 (n=65) | too few (16) | -0.230 (n=25) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cool | -0.113 (n=148) | -0.330 (n=51) | -0.221 (n=64) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | mild | -0.068 (n=118) | too few (19) | -0.230 (n=22) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | very cold | too few (19) | too few (1) | too few (4) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 4 | warm | +0.005 (n=37) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cold | -0.105 (n=65) | too few (16) | -0.219 (n=25) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cool | -0.135 (n=147) | -0.398 (n=51) | -0.271 (n=64) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | mild | -0.079 (n=118) | too few (19) | -0.282 (n=22) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | very cold | too few (19) | too few (1) | too few (4) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 5 | warm | +0.005 (n=37) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 1 | cold | -0.059 (n=43) | too few (16) | -0.105 (n=23) |
| GFS | Snowbird (SNOTEL) | 1 | cool | -0.113 (n=115) | -0.300 (n=44) | -0.191 (n=57) |
| GFS | Snowbird (SNOTEL) | 1 | mild | -0.024 (n=128) | -0.204 (n=29) | -0.113 (n=30) |
| GFS | Snowbird (SNOTEL) | 1 | very cold | too few (6) | too few (1) | too few (2) |
| GFS | Snowbird (SNOTEL) | 1 | warm | -0.022 (n=98) | too few (5) | too few (3) |
| GFS | Snowbird (SNOTEL) | 2 | cold | -0.044 (n=43) | too few (16) | -0.069 (n=23) |
| GFS | Snowbird (SNOTEL) | 2 | cool | -0.106 (n=115) | -0.324 (n=44) | -0.203 (n=57) |
| GFS | Snowbird (SNOTEL) | 2 | mild | -0.040 (n=127) | -0.345 (n=28) | -0.234 (n=29) |
| GFS | Snowbird (SNOTEL) | 2 | very cold | too few (6) | too few (1) | too few (2) |
| GFS | Snowbird (SNOTEL) | 2 | warm | -0.016 (n=98) | too few (5) | too few (3) |
| GFS | Snowbird (SNOTEL) | 3 | cold | -0.030 (n=43) | too few (16) | -0.060 (n=23) |
| GFS | Snowbird (SNOTEL) | 3 | cool | -0.135 (n=114) | -0.393 (n=44) | -0.245 (n=57) |
| GFS | Snowbird (SNOTEL) | 3 | mild | -0.057 (n=127) | -0.403 (n=28) | -0.281 (n=29) |
| GFS | Snowbird (SNOTEL) | 3 | very cold | too few (6) | too few (1) | too few (2) |
| GFS | Snowbird (SNOTEL) | 3 | warm | -0.005 (n=98) | too few (5) | too few (3) |
| GFS | Snowbird (SNOTEL) | 4 | cold | -0.202 (n=43) | too few (16) | -0.349 (n=23) |
| GFS | Snowbird (SNOTEL) | 4 | cool | -0.230 (n=113) | -0.585 (n=44) | -0.424 (n=57) |
| GFS | Snowbird (SNOTEL) | 4 | mild | -0.125 (n=127) | -0.609 (n=28) | -0.478 (n=29) |
| GFS | Snowbird (SNOTEL) | 4 | very cold | too few (6) | too few (1) | too few (2) |
| GFS | Snowbird (SNOTEL) | 4 | warm | -0.029 (n=98) | too few (5) | too few (3) |
| GFS | Snowbird (SNOTEL) | 5 | cold | -0.220 (n=43) | too few (16) | -0.389 (n=23) |
| GFS | Snowbird (SNOTEL) | 5 | cool | -0.257 (n=112) | -0.632 (n=44) | -0.470 (n=57) |
| GFS | Snowbird (SNOTEL) | 5 | mild | -0.134 (n=127) | -0.645 (n=28) | -0.506 (n=29) |
| GFS | Snowbird (SNOTEL) | 5 | very cold | too few (6) | too few (1) | too few (2) |
| GFS | Snowbird (SNOTEL) | 5 | warm | -0.029 (n=98) | too few (5) | too few (3) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | cold | -0.126 (n=46) | too few (19) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | cool | -0.144 (n=115) | -0.343 (n=46) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | mild | -0.076 (n=147) | -0.306 (n=34) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | very cold | too few (14) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 1 | warm | -0.043 (n=68) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | cold | -0.124 (n=46) | too few (19) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | cool | -0.147 (n=115) | -0.365 (n=46) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | mild | -0.072 (n=146) | -0.301 (n=33) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | very cold | too few (14) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 2 | warm | -0.045 (n=68) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | cold | -0.131 (n=46) | too few (19) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | cool | -0.156 (n=115) | -0.407 (n=46) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | mild | -0.087 (n=145) | -0.402 (n=33) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | very cold | too few (14) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 3 | warm | -0.040 (n=68) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | cold | -0.221 (n=46) | too few (19) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | cool | -0.249 (n=115) | -0.591 (n=46) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | mild | -0.161 (n=144) | -0.595 (n=33) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | very cold | too few (14) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 4 | warm | -0.057 (n=68) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | cold | -0.218 (n=46) | too few (19) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | cool | -0.283 (n=114) | -0.644 (n=46) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | mild | -0.160 (n=144) | -0.595 (n=33) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | very cold | too few (14) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 5 | warm | -0.064 (n=68) | too few (2) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 1 | cold | -0.143 (n=36) | too few (15) | -0.259 (n=20) |
| Blend | Alta-Collins (stake, provisional) | 1 | cool | -0.098 (n=75) | -0.245 (n=33) | -0.249 (n=32) |
| Blend | Alta-Collins (stake, provisional) | 1 | mild | +0.032 (n=98) | -0.064 (n=22) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 1 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 1 | warm | +0.020 (n=90) | too few (4) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 2 | cold | -0.124 (n=36) | too few (15) | -0.242 (n=20) |
| Blend | Alta-Collins (stake, provisional) | 2 | cool | -0.135 (n=75) | -0.342 (n=33) | -0.339 (n=32) |
| Blend | Alta-Collins (stake, provisional) | 2 | mild | +0.012 (n=98) | -0.175 (n=22) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 2 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 2 | warm | +0.020 (n=90) | too few (4) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 3 | cold | -0.114 (n=36) | too few (15) | -0.230 (n=20) |
| Blend | Alta-Collins (stake, provisional) | 3 | cool | -0.122 (n=75) | -0.320 (n=33) | -0.331 (n=32) |
| Blend | Alta-Collins (stake, provisional) | 3 | mild | +0.008 (n=98) | -0.215 (n=22) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 3 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 3 | warm | +0.026 (n=90) | too few (4) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 4 | cold | -0.120 (n=36) | too few (15) | -0.242 (n=20) |
| Blend | Alta-Collins (stake, provisional) | 4 | cool | -0.152 (n=75) | -0.400 (n=33) | -0.411 (n=32) |
| Blend | Alta-Collins (stake, provisional) | 4 | mild | +0.018 (n=98) | -0.291 (n=22) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 4 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 4 | warm | +0.028 (n=90) | too few (4) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 5 | cold | -0.132 (n=36) | too few (15) | -0.261 (n=20) |
| Blend | Alta-Collins (stake, provisional) | 5 | cool | -0.150 (n=75) | -0.433 (n=33) | -0.445 (n=32) |
| Blend | Alta-Collins (stake, provisional) | 5 | mild | +0.013 (n=98) | -0.379 (n=22) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 5 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 5 | warm | +0.042 (n=90) | too few (4) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 6 | cold | too few (1) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 6 | cool | too few (4) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 6 | mild | too few (3) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | warm | too few (6) | too few (0) | too few (0) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | cold | -0.146 (n=36) | too few (15) | too few (17) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | cool | -0.021 (n=76) | -0.078 (n=30) | -0.043 (n=35) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | mild | +0.035 (n=100) | -0.030 (n=21) | too few (19) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 1 | warm | +0.030 (n=87) | too few (4) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | cold | -0.103 (n=36) | too few (15) | too few (17) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | cool | -0.071 (n=76) | -0.226 (n=30) | -0.161 (n=35) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | mild | +0.012 (n=100) | -0.177 (n=21) | too few (19) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 2 | warm | +0.035 (n=87) | too few (4) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | cold | -0.083 (n=36) | too few (15) | too few (17) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | cool | -0.066 (n=76) | -0.247 (n=30) | -0.177 (n=35) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | mild | +0.010 (n=100) | -0.218 (n=21) | too few (19) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 3 | warm | +0.041 (n=87) | too few (4) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | cold | -0.118 (n=36) | too few (15) | too few (17) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | cool | -0.068 (n=76) | -0.272 (n=30) | -0.213 (n=35) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | mild | +0.012 (n=100) | -0.279 (n=21) | too few (19) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 4 | warm | +0.041 (n=87) | too few (4) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | cold | -0.128 (n=36) | too few (15) | too few (17) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | cool | -0.072 (n=76) | -0.342 (n=30) | -0.258 (n=35) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | mild | +0.013 (n=100) | -0.359 (n=21) | too few (19) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 5 | warm | +0.053 (n=87) | too few (4) | too few (3) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | cold | -0.118 (n=36) | too few (15) | too few (17) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | cool | -0.068 (n=76) | -0.370 (n=30) | -0.297 (n=35) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | mild | +0.043 (n=100) | -0.296 (n=21) | too few (19) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Atwater (Alta) (SNOTEL) | 6 | warm | +0.069 (n=87) | too few (4) | too few (3) |
| Blend | Berthoud Summit (SNOTEL) | 1 | cold | -0.011 (n=31) | too few (5) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | cool | -0.050 (n=77) | -0.173 (n=21) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | mild | -0.036 (n=101) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 1 | warm | -0.005 (n=88) | too few (4) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | cold | -0.000 (n=31) | too few (5) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | cool | -0.048 (n=77) | -0.220 (n=21) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | mild | -0.037 (n=101) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 2 | warm | +0.006 (n=88) | too few (4) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | cold | -0.005 (n=31) | too few (5) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | cool | -0.037 (n=77) | -0.223 (n=21) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | mild | -0.027 (n=101) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 3 | warm | +0.017 (n=88) | too few (4) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | cold | -0.019 (n=31) | too few (5) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | cool | -0.051 (n=77) | -0.253 (n=21) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | mild | -0.029 (n=101) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 4 | warm | +0.023 (n=88) | too few (4) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | cold | -0.019 (n=31) | too few (5) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | cool | -0.049 (n=77) | -0.241 (n=21) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | mild | -0.032 (n=101) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 5 | warm | +0.031 (n=88) | too few (4) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | cold | -0.008 (n=31) | too few (5) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | cool | -0.056 (n=77) | -0.254 (n=21) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | mild | -0.036 (n=101) | too few (18) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Berthoud Summit (SNOTEL) | 6 | warm | +0.051 (n=88) | too few (4) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | cold | -0.054 (n=25) | too few (3) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | cool | -0.078 (n=72) | -0.273 (n=20) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | mild | -0.089 (n=105) | -0.355 (n=24) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 1 | warm | -0.021 (n=95) | too few (4) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | cold | -0.064 (n=25) | too few (3) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | cool | -0.103 (n=72) | -0.328 (n=20) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | mild | -0.101 (n=105) | -0.385 (n=24) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 2 | warm | -0.022 (n=95) | too few (4) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | cold | -0.071 (n=25) | too few (3) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | cool | -0.103 (n=72) | -0.335 (n=20) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | mild | -0.105 (n=105) | -0.418 (n=24) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 3 | warm | -0.019 (n=95) | too few (4) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | cold | -0.076 (n=25) | too few (3) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | cool | -0.112 (n=72) | -0.359 (n=20) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | mild | -0.108 (n=105) | -0.425 (n=24) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 4 | warm | -0.012 (n=95) | too few (4) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | cold | -0.076 (n=25) | too few (3) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | cool | -0.114 (n=72) | -0.369 (n=20) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | mild | -0.115 (n=105) | -0.469 (n=24) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 5 | warm | -0.007 (n=95) | too few (4) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | cold | -0.089 (n=25) | too few (3) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | cool | -0.118 (n=72) | -0.376 (n=20) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | mild | -0.114 (n=105) | -0.486 (n=24) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Castle Peak (SNOTEL) | 6 | warm | -0.001 (n=95) | too few (4) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | cold | +0.018 (n=29) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | cool | +0.010 (n=80) | too few (14) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | mild | -0.004 (n=100) | too few (10) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 1 | warm | +0.004 (n=88) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | cold | +0.015 (n=29) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | cool | -0.006 (n=80) | too few (14) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | mild | -0.021 (n=100) | too few (10) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 2 | warm | +0.002 (n=88) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | cold | +0.014 (n=29) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | cool | -0.006 (n=80) | too few (14) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | mild | -0.018 (n=100) | too few (10) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 3 | warm | +0.008 (n=88) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | cold | +0.007 (n=29) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | cool | -0.021 (n=80) | too few (14) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | mild | -0.019 (n=100) | too few (10) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 4 | warm | +0.011 (n=88) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | cold | +0.007 (n=29) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | cool | -0.021 (n=80) | too few (14) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | mild | -0.020 (n=100) | too few (10) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 5 | warm | +0.015 (n=88) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | cold | +0.001 (n=29) | too few (2) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | cool | -0.031 (n=80) | too few (14) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | mild | -0.024 (n=100) | too few (10) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Copper Mountain (SNOTEL) | 6 | warm | +0.025 (n=88) | too few (2) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | cold | -0.029 (n=53) | too few (14) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | cool | +0.101 (n=73) | -0.014 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | mild | +0.012 (n=79) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | very cold | too few (16) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 1 | warm | -0.035 (n=25) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | cold | -0.082 (n=53) | too few (14) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | cool | +0.052 (n=73) | -0.106 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | mild | +0.003 (n=79) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | very cold | too few (16) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 2 | warm | -0.037 (n=25) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | cold | -0.085 (n=53) | too few (14) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | cool | +0.049 (n=73) | -0.118 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | mild | +0.011 (n=79) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | very cold | too few (16) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 3 | warm | -0.033 (n=25) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | cold | -0.066 (n=53) | too few (14) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | cool | +0.030 (n=73) | -0.151 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | mild | +0.011 (n=79) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | very cold | too few (16) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 4 | warm | -0.029 (n=25) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | cold | -0.086 (n=53) | too few (14) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | cool | +0.022 (n=73) | -0.195 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | mild | +0.020 (n=79) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | very cold | too few (16) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 5 | warm | -0.020 (n=25) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | cold | -0.051 (n=53) | too few (14) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | cool | +0.024 (n=73) | -0.229 (n=22) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | mild | -0.021 (n=79) | too few (11) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | very cold | too few (16) | too few (1) | too few (0) |
| Blend | Grand Targhee (SNOTEL) | 6 | warm | +0.015 (n=25) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | cold | +0.029 (n=30) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | cool | +0.008 (n=78) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | mild | -0.025 (n=103) | too few (12) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 1 | warm | +0.013 (n=86) | too few (2) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | cold | +0.031 (n=30) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | cool | -0.008 (n=78) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | mild | -0.035 (n=103) | too few (12) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 2 | warm | +0.018 (n=86) | too few (2) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | cold | +0.030 (n=30) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | cool | +0.001 (n=78) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | mild | -0.028 (n=103) | too few (12) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 3 | warm | +0.027 (n=86) | too few (2) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | cold | +0.015 (n=30) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | cool | -0.015 (n=78) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | mild | -0.028 (n=103) | too few (12) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 4 | warm | +0.028 (n=86) | too few (2) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | cold | +0.013 (n=30) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | cool | -0.014 (n=78) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | mild | -0.023 (n=103) | too few (12) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 5 | warm | +0.032 (n=86) | too few (2) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | cold | +0.020 (n=30) | too few (1) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | cool | -0.028 (n=78) | too few (13) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | mild | -0.025 (n=103) | too few (12) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Grizzly Peak (SNOTEL) | 6 | warm | +0.045 (n=86) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | cold | +0.030 (n=25) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | cool | +0.009 (n=72) | too few (12) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | mild | -0.012 (n=105) | too few (15) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | very cold | too few (7) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 1 | warm | -0.014 (n=95) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | cold | +0.020 (n=25) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | cool | -0.015 (n=72) | too few (12) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | mild | -0.024 (n=105) | too few (15) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | very cold | too few (7) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 2 | warm | -0.015 (n=95) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | cold | +0.013 (n=25) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | cool | -0.015 (n=72) | too few (12) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | mild | -0.028 (n=105) | too few (15) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | very cold | too few (7) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 3 | warm | -0.013 (n=95) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | cold | +0.008 (n=25) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | cool | -0.025 (n=72) | too few (12) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | mild | -0.031 (n=105) | too few (15) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | very cold | too few (7) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 4 | warm | -0.006 (n=95) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | cold | +0.008 (n=25) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | cool | -0.026 (n=72) | too few (12) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | mild | -0.038 (n=105) | too few (15) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | very cold | too few (7) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 5 | warm | -0.000 (n=95) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | cold | -0.005 (n=25) | too few (2) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | cool | -0.031 (n=72) | too few (12) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | mild | -0.037 (n=105) | too few (15) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | very cold | too few (7) | too few (1) | too few (0) |
| Blend | Independence Pass (SNOTEL) | 6 | warm | +0.005 (n=95) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | cold | +0.012 (n=30) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | cool | +0.022 (n=78) | too few (12) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | mild | -0.006 (n=103) | too few (13) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 1 | warm | +0.020 (n=86) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | cold | +0.014 (n=30) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | cool | +0.006 (n=78) | too few (12) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | mild | -0.017 (n=103) | too few (13) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 2 | warm | +0.025 (n=86) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | cold | +0.013 (n=30) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | cool | +0.015 (n=78) | too few (12) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | mild | -0.009 (n=103) | too few (13) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 3 | warm | +0.034 (n=86) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | cold | -0.002 (n=30) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | cool | -0.001 (n=78) | too few (12) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | mild | -0.010 (n=103) | too few (13) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 4 | warm | +0.035 (n=86) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | cold | -0.003 (n=30) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | cool | +0.000 (n=78) | too few (12) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | mild | -0.004 (n=103) | too few (13) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 5 | warm | +0.039 (n=86) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | cold | +0.003 (n=30) | too few (1) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | cool | -0.014 (n=78) | too few (12) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | mild | -0.006 (n=103) | too few (13) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| Blend | Loveland Basin (SNOTEL) | 6 | warm | +0.052 (n=86) | too few (1) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cold | +0.048 (n=53) | too few (12) | +0.050 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | cool | +0.091 (n=106) | +0.152 (n=40) | +0.154 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | mild | +0.091 (n=97) | too few (18) | +0.196 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | very cold | too few (16) | too few (0) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | warm | +0.015 (n=32) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cold | +0.017 (n=53) | too few (12) | -0.003 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | cool | +0.032 (n=106) | +0.022 (n=40) | +0.050 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | mild | +0.043 (n=97) | too few (18) | +0.075 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | very cold | too few (16) | too few (0) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 2 | warm | +0.014 (n=32) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cold | +0.018 (n=53) | too few (12) | -0.014 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | cool | +0.032 (n=106) | +0.000 (n=40) | +0.039 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | mild | +0.061 (n=97) | too few (18) | +0.115 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | very cold | too few (16) | too few (0) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 3 | warm | +0.019 (n=32) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cold | +0.035 (n=53) | too few (12) | -0.002 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | cool | +0.023 (n=106) | -0.039 (n=40) | +0.018 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | mild | +0.070 (n=97) | too few (18) | +0.148 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | very cold | too few (16) | too few (0) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 4 | warm | +0.021 (n=32) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cold | +0.019 (n=53) | too few (12) | -0.049 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | cool | +0.014 (n=106) | -0.113 (n=40) | -0.033 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | mild | +0.081 (n=97) | too few (18) | +0.138 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | very cold | too few (16) | too few (0) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 5 | warm | +0.029 (n=32) | too few (0) | too few (0) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cold | +0.076 (n=53) | too few (12) | -0.013 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cool | +0.020 (n=106) | -0.123 (n=40) | -0.047 (n=49) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | mild | +0.036 (n=97) | too few (18) | -0.006 (n=21) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | very cold | too few (16) | too few (0) | too few (1) |
| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 6 | warm | +0.058 (n=32) | too few (0) | too few (0) |
| Blend | Snowbird (SNOTEL) | 1 | cold | -0.059 (n=36) | too few (13) | too few (17) |
| Blend | Snowbird (SNOTEL) | 1 | cool | -0.003 (n=76) | -0.053 (n=29) | +0.002 (n=35) |
| Blend | Snowbird (SNOTEL) | 1 | mild | +0.053 (n=100) | +0.007 (n=20) | too few (19) |
| Blend | Snowbird (SNOTEL) | 1 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Snowbird (SNOTEL) | 1 | warm | +0.030 (n=87) | too few (4) | too few (3) |
| Blend | Snowbird (SNOTEL) | 2 | cold | -0.017 (n=36) | too few (13) | too few (17) |
| Blend | Snowbird (SNOTEL) | 2 | cool | -0.054 (n=76) | -0.186 (n=29) | -0.115 (n=35) |
| Blend | Snowbird (SNOTEL) | 2 | mild | +0.030 (n=100) | -0.132 (n=20) | too few (19) |
| Blend | Snowbird (SNOTEL) | 2 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Snowbird (SNOTEL) | 2 | warm | +0.035 (n=87) | too few (4) | too few (3) |
| Blend | Snowbird (SNOTEL) | 3 | cold | +0.003 (n=36) | too few (13) | too few (17) |
| Blend | Snowbird (SNOTEL) | 3 | cool | -0.049 (n=76) | -0.202 (n=29) | -0.131 (n=35) |
| Blend | Snowbird (SNOTEL) | 3 | mild | +0.028 (n=100) | -0.164 (n=20) | too few (19) |
| Blend | Snowbird (SNOTEL) | 3 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Snowbird (SNOTEL) | 3 | warm | +0.041 (n=87) | too few (4) | too few (3) |
| Blend | Snowbird (SNOTEL) | 4 | cold | -0.032 (n=36) | too few (13) | too few (17) |
| Blend | Snowbird (SNOTEL) | 4 | cool | -0.051 (n=76) | -0.221 (n=29) | -0.167 (n=35) |
| Blend | Snowbird (SNOTEL) | 4 | mild | +0.030 (n=100) | -0.261 (n=20) | too few (19) |
| Blend | Snowbird (SNOTEL) | 4 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Snowbird (SNOTEL) | 4 | warm | +0.041 (n=87) | too few (4) | too few (3) |
| Blend | Snowbird (SNOTEL) | 5 | cold | -0.042 (n=36) | too few (13) | too few (17) |
| Blend | Snowbird (SNOTEL) | 5 | cool | -0.055 (n=76) | -0.283 (n=29) | -0.212 (n=35) |
| Blend | Snowbird (SNOTEL) | 5 | mild | +0.031 (n=100) | -0.333 (n=20) | too few (19) |
| Blend | Snowbird (SNOTEL) | 5 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Snowbird (SNOTEL) | 5 | warm | +0.053 (n=87) | too few (4) | too few (3) |
| Blend | Snowbird (SNOTEL) | 6 | cold | -0.032 (n=36) | too few (13) | too few (17) |
| Blend | Snowbird (SNOTEL) | 6 | cool | -0.050 (n=76) | -0.301 (n=29) | -0.252 (n=35) |
| Blend | Snowbird (SNOTEL) | 6 | mild | +0.061 (n=100) | -0.247 (n=20) | too few (19) |
| Blend | Snowbird (SNOTEL) | 6 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Snowbird (SNOTEL) | 6 | warm | +0.069 (n=87) | too few (4) | too few (3) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | cold | -0.088 (n=38) | too few (16) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | cool | -0.101 (n=85) | -0.282 (n=34) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | mild | -0.047 (n=106) | -0.236 (n=25) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | very cold | too few (14) | too few (2) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 1 | warm | -0.010 (n=61) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | cold | -0.109 (n=38) | too few (16) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | cool | -0.126 (n=85) | -0.333 (n=34) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | mild | -0.063 (n=106) | -0.301 (n=25) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | very cold | too few (14) | too few (2) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 2 | warm | +0.010 (n=61) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | cold | -0.092 (n=38) | too few (16) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | cool | -0.130 (n=85) | -0.347 (n=34) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | mild | -0.057 (n=106) | -0.343 (n=25) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | very cold | too few (14) | too few (2) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 3 | warm | +0.013 (n=61) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | cold | -0.113 (n=38) | too few (16) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | cool | -0.141 (n=85) | -0.389 (n=34) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | mild | -0.053 (n=106) | -0.361 (n=25) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | very cold | too few (14) | too few (2) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 4 | warm | +0.022 (n=61) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | cold | -0.116 (n=38) | too few (16) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | cool | -0.160 (n=85) | -0.442 (n=34) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | mild | -0.037 (n=106) | -0.344 (n=25) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | very cold | too few (14) | too few (2) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 5 | warm | +0.020 (n=61) | too few (1) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | cold | -0.109 (n=38) | too few (16) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | cool | -0.165 (n=85) | -0.490 (n=34) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | mild | -0.031 (n=106) | -0.378 (n=25) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | very cold | too few (14) | too few (2) | too few (0) |
| Blend | Tower (Buffalo Pass) (SNOTEL) | 6 | warm | +0.038 (n=61) | too few (1) | too few (0) |

## Approximate (supports no rule-card proposal)

| model | lead | hours used | failed the check | read from previous_day(N+2) |
|---|---|---|---|---|
| IFS 0.25 | 6 | 8880 | 623 | 0 |
| GFS | 6 | 107568 | 14487 | 0 |
| Blend | 6 | 6960 | 290 | 0 |

### By site, lead and model

| model | series | lead | season | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | 2023-24 | -0.154 (n=66) | -0.480 (n=26) | -0.415 (n=30) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | 2024-25 | -0.200 (n=152) | -0.694 (n=45) | -0.661 (n=47) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | 2025-26 (stress test) | -0.131 (n=152) | -0.749 (n=30) | -0.762 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 6 | 2023-24 | -0.220 (n=82) | -0.552 (n=35) | -0.507 (n=39) |
| GFS | Alta-Collins (stake, provisional) | 6 | 2024-25 | -0.238 (n=152) | -0.770 (n=45) | -0.734 (n=47) |
| GFS | Alta-Collins (stake, provisional) | 6 | 2025-26 (stress test) | -0.158 (n=152) | -0.828 (n=30) | -0.851 (n=28) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | 2023-24 | -0.151 (n=81) | -0.475 (n=29) | -0.331 (n=38) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | 2024-25 | -0.211 (n=152) | -0.724 (n=42) | -0.637 (n=47) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | 2025-26 (stress test) | -0.140 (n=152) | -0.762 (n=29) | -0.708 (n=28) |
| GFS | Berthoud Summit (SNOTEL) | 6 | 2023-24 | -0.092 (n=81) | too few (16) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | 2024-25 | -0.120 (n=152) | -0.455 (n=30) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | 2025-26 (stress test) | -0.077 (n=152) | too few (18) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | 2024-25 | -0.104 (n=152) | -0.458 (n=29) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | 2025-26 (stress test) | -0.098 (n=152) | -0.609 (n=22) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | 2023-24 | -0.050 (n=81) | too few (9) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | 2024-25 | -0.068 (n=152) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | 2025-26 (stress test) | -0.044 (n=152) | too few (9) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | 2023-24 | -0.089 (n=81) | -0.344 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | 2024-25 | -0.134 (n=152) | -0.499 (n=36) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | 2025-26 (stress test) | -0.102 (n=94) | too few (13) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | 2023-24 | -0.054 (n=81) | too few (9) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | 2024-25 | -0.089 (n=152) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | 2025-26 (stress test) | -0.049 (n=152) | too few (9) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | 2023-24 | -0.045 (n=81) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | 2024-25 | -0.055 (n=152) | -0.397 (n=20) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | 2025-26 (stress test) | -0.035 (n=152) | too few (11) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | 2023-24 | -0.054 (n=81) | too few (12) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | 2024-25 | -0.076 (n=152) | too few (18) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | 2025-26 (stress test) | -0.044 (n=152) | too few (9) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2023-24 | -0.077 (n=81) | too few (17) | -0.229 (n=23) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2024-25 | -0.119 (n=152) | -0.456 (n=38) | -0.326 (n=49) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | 2025-26 (stress test) | -0.093 (n=152) | -0.422 (n=32) | -0.266 (n=43) |
| GFS | Snowbird (SNOTEL) | 6 | 2023-24 | -0.115 (n=81) | -0.443 (n=27) | -0.216 (n=38) |
| GFS | Snowbird (SNOTEL) | 6 | 2024-25 | -0.175 (n=152) | -0.651 (n=38) | -0.518 (n=47) |
| GFS | Snowbird (SNOTEL) | 6 | 2025-26 (stress test) | -0.134 (n=152) | -0.717 (n=29) | -0.661 (n=28) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | 2023-24 | -0.180 (n=81) | -0.526 (n=24) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | 2024-25 | -0.212 (n=152) | -0.620 (n=47) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | 2025-26 (stress test) | -0.161 (n=152) | -0.682 (n=31) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | 2024-25 | -0.052 (n=145) | -0.370 (n=43) | -0.339 (n=45) |
| Blend | Alta-Collins (stake, provisional) | 6 | 2025-26 (stress test) | -0.015 (n=145) | -0.464 (n=30) | -0.534 (n=28) |

### By 700 hPa flow direction (all seasons)

| model | series | lead | dbin | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | E | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | N | -0.035 (n=39) | too few (5) | too few (7) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | NE | too few (9) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | NW | -0.174 (n=94) | -0.607 (n=27) | -0.566 (n=29) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | S | -0.009 (n=24) | too few (4) | too few (4) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | SE | too few (3) | too few (0) | too few (0) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | SW | -0.130 (n=100) | -0.587 (n=27) | -0.548 (n=29) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | W | -0.325 (n=92) | -0.795 (n=38) | -0.813 (n=36) |
| GFS | Alta-Collins (stake, provisional) | 6 | E | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 6 | N | -0.043 (n=41) | too few (5) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 6 | NE | too few (9) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 6 | NW | -0.178 (n=99) | -0.607 (n=30) | -0.573 (n=32) |
| GFS | Alta-Collins (stake, provisional) | 6 | S | -0.125 (n=30) | too few (7) | too few (7) |
| GFS | Alta-Collins (stake, provisional) | 6 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Alta-Collins (stake, provisional) | 6 | SW | -0.201 (n=101) | -0.764 (n=28) | -0.730 (n=30) |
| GFS | Alta-Collins (stake, provisional) | 6 | W | -0.368 (n=94) | -0.840 (n=40) | -0.863 (n=38) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | E | too few (9) | too few (1) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | N | -0.056 (n=42) | too few (6) | too few (7) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | NW | -0.198 (n=95) | -0.743 (n=25) | -0.627 (n=30) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | S | -0.044 (n=31) | too few (6) | too few (8) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | SW | -0.175 (n=100) | -0.716 (n=26) | -0.527 (n=35) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | W | -0.266 (n=94) | -0.688 (n=36) | -0.657 (n=33) |
| GFS | Berthoud Summit (SNOTEL) | 6 | E | too few (5) | too few (2) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | N | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | NW | -0.076 (n=79) | too few (13) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | S | too few (3) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | SE | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | SW | too few (11) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | W | -0.100 (n=276) | -0.418 (n=47) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | E | too few (1) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | N | too few (5) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | NE | too few (1) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | NW | -0.047 (n=88) | too few (7) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | S | too few (4) | too few (1) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | SE | too few (3) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | SW | -0.129 (n=89) | too few (19) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | W | -0.131 (n=113) | -0.566 (n=23) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | E | too few (3) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | N | too few (4) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | NW | -0.031 (n=110) | too few (6) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | S | too few (8) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | SE | too few (8) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | SW | -0.020 (n=49) | too few (1) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | W | -0.077 (n=203) | -0.396 (n=27) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | E | too few (4) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | N | too few (14) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | NE | too few (5) | too few (1) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | NW | -0.043 (n=49) | too few (6) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | S | too few (7) | too few (3) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | SW | -0.106 (n=99) | too few (19) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | W | -0.148 (n=148) | -0.498 (n=40) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | E | too few (6) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | NW | -0.054 (n=101) | too few (8) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | S | too few (6) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | SW | -0.019 (n=28) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | W | -0.075 (n=235) | -0.483 (n=26) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | E | too few (2) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | N | too few (8) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | NE | too few (1) | too few (0) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | NW | -0.029 (n=107) | too few (6) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | S | too few (10) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | SE | too few (6) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | SW | -0.044 (n=114) | too few (14) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | W | -0.068 (n=137) | -0.322 (n=23) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | E | too few (6) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | N | too few (2) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | NE | too few (2) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | NW | -0.058 (n=101) | too few (10) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | S | too few (6) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | SE | too few (5) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | SW | -0.026 (n=28) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | W | -0.061 (n=235) | -0.399 (n=24) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | E | too few (5) | too few (1) | too few (1) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | N | -0.011 (n=24) | too few (1) | too few (2) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NE | too few (6) | too few (0) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | NW | -0.005 (n=78) | too few (3) | too few (6) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | S | too few (12) | too few (2) | too few (5) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | SW | -0.153 (n=84) | -0.497 (n=27) | -0.299 (n=36) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | W | -0.132 (n=176) | -0.411 (n=53) | -0.302 (n=65) |
| GFS | Snowbird (SNOTEL) | 6 | E | too few (9) | too few (1) | too few (0) |
| GFS | Snowbird (SNOTEL) | 6 | N | -0.034 (n=42) | too few (4) | too few (7) |
| GFS | Snowbird (SNOTEL) | 6 | NE | too few (10) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 6 | NW | -0.112 (n=95) | -0.475 (n=23) | -0.354 (n=30) |
| GFS | Snowbird (SNOTEL) | 6 | S | -0.147 (n=31) | too few (9) | too few (8) |
| GFS | Snowbird (SNOTEL) | 6 | SE | too few (4) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 6 | SW | -0.202 (n=100) | -0.763 (n=26) | -0.576 (n=35) |
| GFS | Snowbird (SNOTEL) | 6 | W | -0.200 (n=94) | -0.631 (n=31) | -0.509 (n=33) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | E | too few (5) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | N | too few (6) | too few (1) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | NE | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | NW | -0.061 (n=47) | too few (6) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | S | too few (4) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | SE | too few (1) | too few (0) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | SW | -0.154 (n=59) | too few (10) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | W | -0.226 (n=259) | -0.630 (n=85) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | E | too few (5) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | N | +0.007 (n=32) | too few (3) | too few (4) |
| Blend | Alta-Collins (stake, provisional) | 6 | NE | too few (8) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | NW | -0.020 (n=76) | too few (19) | -0.217 (n=21) |
| Blend | Alta-Collins (stake, provisional) | 6 | S | too few (17) | too few (3) | too few (3) |
| Blend | Alta-Collins (stake, provisional) | 6 | SE | too few (2) | too few (0) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | SW | +0.069 (n=72) | too few (17) | too few (17) |
| Blend | Alta-Collins (stake, provisional) | 6 | W | -0.201 (n=78) | -0.605 (n=31) | -0.654 (n=28) |

### By 700 hPa temperature (all seasons)

| model | series | lead | tbin | all days | water >= 0.25" | stake >= 3" |
|---|---|---|---|---|---|---|
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | cold | -0.275 (n=42) | too few (18) | -0.461 (n=25) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | cool | -0.312 (n=105) | -0.684 (n=49) | -0.662 (n=50) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | mild | -0.123 (n=121) | -0.669 (n=28) | -0.712 (n=25) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | very cold | too few (6) | too few (2) | too few (2) |
| IFS 0.25 | Alta-Collins (stake, provisional) | 6 | warm | -0.006 (n=96) | too few (4) | too few (3) |
| GFS | Alta-Collins (stake, provisional) | 6 | cold | -0.301 (n=44) | -0.629 (n=20) | -0.496 (n=27) |
| GFS | Alta-Collins (stake, provisional) | 6 | cool | -0.372 (n=111) | -0.774 (n=53) | -0.757 (n=54) |
| GFS | Alta-Collins (stake, provisional) | 6 | mild | -0.171 (n=125) | -0.710 (n=31) | -0.760 (n=28) |
| GFS | Alta-Collins (stake, provisional) | 6 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Alta-Collins (stake, provisional) | 6 | warm | -0.016 (n=100) | too few (4) | too few (3) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | cold | -0.284 (n=43) | too few (19) | -0.527 (n=23) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | cool | -0.307 (n=111) | -0.796 (n=42) | -0.590 (n=56) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | mild | -0.144 (n=127) | -0.568 (n=33) | -0.534 (n=29) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | very cold | too few (6) | too few (2) | too few (2) |
| GFS | Atwater (Alta) (SNOTEL) | 6 | warm | -0.004 (n=98) | too few (4) | too few (3) |
| GFS | Berthoud Summit (SNOTEL) | 6 | cold | -0.078 (n=35) | too few (6) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | cool | -0.164 (n=108) | -0.435 (n=31) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | mild | -0.100 (n=137) | -0.456 (n=22) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Berthoud Summit (SNOTEL) | 6 | warm | -0.032 (n=98) | too few (5) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | cold | -0.091 (n=25) | too few (3) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | cool | -0.155 (n=72) | -0.477 (n=20) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | mild | -0.139 (n=105) | -0.566 (n=24) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Castle Peak (SNOTEL) | 6 | warm | -0.026 (n=95) | too few (4) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | cold | -0.020 (n=31) | too few (2) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | cool | -0.093 (n=110) | too few (19) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | mild | -0.062 (n=139) | too few (14) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Copper Mountain (SNOTEL) | 6 | warm | -0.016 (n=98) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | cold | -0.167 (n=69) | -0.497 (n=21) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | cool | -0.136 (n=110) | -0.460 (n=32) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | mild | -0.093 (n=99) | too few (14) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | very cold | too few (19) | too few (2) | too few (0) |
| GFS | Grand Targhee (SNOTEL) | 6 | warm | -0.038 (n=30) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | cold | -0.027 (n=34) | too few (1) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | cool | -0.113 (n=107) | too few (19) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | mild | -0.080 (n=141) | too few (14) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Grizzly Peak (SNOTEL) | 6 | warm | -0.014 (n=96) | too few (3) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | cold | -0.006 (n=26) | too few (2) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | cool | -0.058 (n=102) | too few (18) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | mild | -0.060 (n=144) | -0.368 (n=22) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | very cold | too few (7) | too few (1) | too few (0) |
| GFS | Independence Pass (SNOTEL) | 6 | warm | -0.020 (n=106) | too few (2) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | cold | -0.045 (n=34) | too few (1) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | cool | -0.105 (n=107) | too few (19) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | mild | -0.064 (n=141) | too few (17) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | very cold | too few (7) | too few (0) | too few (0) |
| GFS | Loveland Basin (SNOTEL) | 6 | warm | -0.006 (n=96) | too few (2) | too few (0) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cold | -0.102 (n=65) | too few (16) | -0.242 (n=25) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | cool | -0.149 (n=146) | -0.434 (n=51) | -0.308 (n=64) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | mild | -0.086 (n=118) | too few (19) | -0.289 (n=22) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | very cold | too few (19) | too few (1) | too few (4) |
| GFS | Phillips Bench (Teton Pass) (SNOTEL) | 6 | warm | +0.009 (n=37) | too few (0) | too few (0) |
| GFS | Snowbird (SNOTEL) | 6 | cold | -0.196 (n=43) | too few (16) | -0.362 (n=23) |
| GFS | Snowbird (SNOTEL) | 6 | cool | -0.270 (n=111) | -0.648 (n=44) | -0.508 (n=56) |
| GFS | Snowbird (SNOTEL) | 6 | mild | -0.123 (n=127) | -0.604 (n=28) | -0.455 (n=29) |
| GFS | Snowbird (SNOTEL) | 6 | very cold | too few (6) | too few (1) | too few (2) |
| GFS | Snowbird (SNOTEL) | 6 | warm | -0.021 (n=98) | too few (5) | too few (3) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | cold | -0.212 (n=46) | too few (19) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | cool | -0.291 (n=113) | -0.662 (n=46) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | mild | -0.164 (n=144) | -0.612 (n=33) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | very cold | too few (14) | too few (2) | too few (0) |
| GFS | Tower (Buffalo Pass) (SNOTEL) | 6 | warm | -0.062 (n=68) | too few (2) | too few (0) |
| Blend | Alta-Collins (stake, provisional) | 6 | cold | -0.127 (n=35) | too few (14) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 6 | cool | -0.166 (n=71) | -0.493 (n=32) | -0.506 (n=31) |
| Blend | Alta-Collins (stake, provisional) | 6 | mild | +0.024 (n=95) | -0.341 (n=22) | too few (19) |
| Blend | Alta-Collins (stake, provisional) | 6 | very cold | too few (5) | too few (1) | too few (1) |
| Blend | Alta-Collins (stake, provisional) | 6 | warm | +0.049 (n=84) | too few (4) | too few (3) |

