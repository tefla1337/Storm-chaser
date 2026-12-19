# Trend and confidence (lane B, all ensembles)

Latest runs: IFS 2026-12-19 00z; AIFS 2026-12-19 06z; GEFS 2026-12-19 06z; AIGEFS 2026-12-16 12z; WN2 2026-12-19 00z.

Per MT day, for each target. **Signal** = share of members with measurable water that day (≥1 mm), averaged over the models (lowest–highest model). **Water** = median of the models' median daily water (lowest–highest model), raw ~25 km grid: compare runs and models, never use as a mountain total. **Δ 24 h / 48 h** = change vs each model's run 24 / 48 h earlier: net signal change (models averaged, so opposite moves cancel), then in brackets the typical move of one model (mean of the absolute changes), then the median water change. **Confidence** = how far to trust the signal (agreement and stability), not the chance of snow. First-guess heuristic: high = models within 25 points and each moved ≤15 points on average since yesterday; low = spread >50 or a typical move >30; (n) = models counted. Calibrate it in `live/`. **IFS · GEFS** = each family's own daily water (p50/p90, raw grid) and, in bold, which family is wetter that day (p50s ≥2× apart with one ≥0.05", or a wet tail: p90s ≥2× apart with one ≥0.15"). Per day, unlike the Alta plume SKEW flag, which is cumulative and carries an early flag to every later day: use this column to see which days the families disagree on. Raw grid amounts are far too low, and GEFS sits on a coarser 0.5° grid, so it may read drier than IFS in mountain flow: trust the days flagged more than the direction, and check the direction on the plume image.

## CLN Alta-Collins (Alta/Snowbird)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Mon 12/21 (D+2) | 99% (94–100) | 0.23" (0.15–0.39) | +7 pts (7 typ), -0.01" | +0 pts (0 typ), -0.02" | high (5) | 0.23/0.33 · 0.39/0.55 |
| Tue 12/22 (D+3) | 89% (55–100) | 0.14" (0.05–0.62) | +3 pts (5 typ), -0.03" | +4 pts (4 typ), -0.01" | medium (5) | 0.15/0.25 · 0.62/0.89 **GEFS wetter** |
| Wed 12/23 (D+4) | 54% (29–71) | 0.05" (0.01–0.09) | +1 pts (10 typ), -0.01" | -1 pts (10 typ), +0.00" | medium (5) | 0.03/0.12 · 0.09/0.26 **GEFS wetter** |
| Thu 12/24 (D+5) | 15% (3–27) | 0.00" (0.00–0.01) | -10 pts (10 typ), +0.00" | -19 pts (19 typ), +0.00" | high (5) | 0.00/0.08 · 0.00/0.01 |
| Fri 12/25 (D+6) | 56% (10–86) | 0.08" (0.00–0.13) | +6 pts (14 typ), +0.00" | +9 pts (12 typ), +0.02" | low (5) | 0.08/0.21 · 0.00/0.09 **IFS wetter** |
| Sat 12/26 (D+7) | 18% (13–33) | 0.01" (0.00–0.02) | +3 pts (8 typ), +0.01" | -8 pts (11 typ), +0.01" | high (5) | 0.00/0.13 · 0.01/0.04 |
| Sun 12/27 (D+8) | 30% (14–45) | 0.00" (0.00–0.02) | +16 pts (16 typ), +0.00" | +11 pts (18 typ), +0.02" | medium (5) | 0.00/0.15 · 0.00/0.18 |
| Mon 12/28 (D+9) | 13% (2–26) | 0.00" (0.00–0.01) | -4 pts (5 typ), +0.00" | -1 pts (4 typ), +0.00" | high (5) | 0.00/0.09 · 0.01/0.13 |

5 other day(s) in the next 10: no model with a signal.

## JHRV JHMR-Rendezvous Bowl (Jackson Hole)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Thu 12/17 (D+-2) | 26% (26–26) | 0.02" (0.02–0.02) | -13 pts (13 typ), +0.00" | – | – (1) | – |
| Fri 12/18 (D+-1) | 94% (94–94) | 0.09" (0.09–0.09) | +7 pts (7 typ), +0.01" | – | – (1) | – |
| Sat 12/19 (D+0) | 99% (94–100) | 0.31" (0.22–0.38) | +2 pts (2 typ), -0.04" | +8 pts (8 typ), +0.10" | high (5) | 0.31/0.43 · 0.22/0.29 |
| Sun 12/20 (D+1) | 44% (10–75) | 0.03" (0.01–0.09) | -24 pts (24 typ), -0.02" | -2 pts (14 typ), +0.01" | low (5) | 0.02/0.07 · 0.01/0.04 |
| Mon 12/21 (D+2) | 99% (94–100) | 0.20" (0.18–0.33) | +0 pts (0 typ), -0.02" | +0 pts (0 typ), -0.03" | high (5) | 0.18/0.26 · 0.33/0.55 **GEFS wet tail** |
| Tue 12/22 (D+3) | 76% (23–98) | 0.10" (0.01–0.12) | -1 pts (8 typ), +0.00" | +22 pts (22 typ), +0.04" | low (5) | 0.08/0.13 · 0.10/0.28 **GEFS wet tail** |
| Wed 12/23 (D+4) | 13% (0–31) | 0.01" (0.00–0.02) | -16 pts (16 typ), -0.01" | -22 pts (22 typ), -0.01" | medium (5) | 0.01/0.03 · 0.00/0.02 |
| Thu 12/24 (D+5) | 50% (3–91) | 0.06" (0.00–0.15) | -6 pts (15 typ), +0.00" | +0 pts (14 typ), +0.00" | low (5) | 0.06/0.15 · 0.01/0.08 **IFS wetter** |
| Fri 12/25 (D+6) | 81% (32–100) | 0.25" (0.01–0.43) | +11 pts (12 typ), +0.10" | +12 pts (12 typ), +0.12" | low (5) | 0.25/0.49 · 0.17/0.48 |
| Sat 12/26 (D+7) | 62% (49–74) | 0.07" (0.04–0.10) | +10 pts (14 typ), +0.03" | +10 pts (13 typ), +0.04" | high (5) | 0.04/0.16 · 0.10/0.32 **GEFS wetter** |
| Sun 12/27 (D+8) | 60% (39–86) | 0.09" (0.02–0.17) | +19 pts (19 typ), +0.08" | +21 pts (26 typ), +0.13" | medium (5) | 0.02/0.16 · 0.09/0.51 **GEFS wetter** |
| Mon 12/28 (D+9) | 26% (11–52) | 0.00" (0.00–0.05) | -1 pts (4 typ), -0.01" | -5 pts (6 typ), +0.01" | medium (5) | 0.00/0.12 · 0.05/0.24 **GEFS wetter** |

1 other day(s) in the next 10: no model with a signal.

## GTFM Freds Mt (Grand Targhee)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Thu 12/17 (D+-2) | 32% (32–32) | 0.03" (0.03–0.03) | -10 pts (10 typ), +0.00" | – | – (1) | – |
| Fri 12/18 (D+-1) | 87% (87–87) | 0.10" (0.10–0.10) | +3 pts (3 typ), +0.00" | – | – (1) | – |
| Sat 12/19 (D+0) | 99% (97–100) | 0.26" (0.14–0.35) | +1 pts (1 typ), -0.01" | +10 pts (10 typ), +0.16" | high (5) | 0.26/0.35 · 0.14/0.22 |
| Sun 12/20 (D+1) | 59% (39–73) | 0.05" (0.03–0.10) | -20 pts (20 typ), -0.03" | -1 pts (10 typ), +0.01" | medium (5) | 0.05/0.10 · 0.03/0.06 |
| Mon 12/21 (D+2) | 99% (94–100) | 0.22" (0.20–0.39) | -1 pts (1 typ), -0.03" | +0 pts (0 typ), -0.04" | high (5) | 0.22/0.31 · 0.39/0.52 |
| Tue 12/22 (D+3) | 74% (26–98) | 0.10" (0.01–0.14) | +0 pts (7 typ), -0.01" | +17 pts (17 typ), +0.04" | low (5) | 0.10/0.18 · 0.08/0.18 |
| Thu 12/24 (D+5) | 51% (3–94) | 0.06" (0.00–0.17) | -5 pts (17 typ), -0.01" | -5 pts (19 typ), -0.03" | low (5) | 0.06/0.20 · 0.01/0.12 **IFS wetter** |
| Fri 12/25 (D+6) | 83% (39–100) | 0.29" (0.02–0.45) | +10 pts (12 typ), +0.10" | +11 pts (11 typ), +0.13" | low (5) | 0.30/0.52 · 0.16/0.50 |
| Sat 12/26 (D+7) | 64% (48–77) | 0.07" (0.03–0.12) | +10 pts (14 typ), +0.02" | +8 pts (18 typ), +0.05" | medium (5) | 0.03/0.16 · 0.12/0.30 **GEFS wetter** |
| Sun 12/27 (D+8) | 64% (42–86) | 0.14" (0.02–0.19) | +21 pts (21 typ), +0.09" | +20 pts (25 typ), +0.13" | medium (5) | 0.03/0.24 · 0.14/0.60 **GEFS wetter** |
| Mon 12/28 (D+9) | 29% (11–58) | 0.00" (0.00–0.06) | -1 pts (3 typ), +0.00" | -1 pts (4 typ), +0.00" | medium (5) | 0.00/0.10 · 0.06/0.33 **GEFS wetter** |

2 other day(s) in the next 10: no model with a signal.

## STORM Storm Peak Lab (Steamboat)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Mon 12/21 (D+2) | 99% (96–100) | 0.18" (0.13–0.21) | +2 pts (3 typ), -0.04" | +4 pts (5 typ), -0.02" | high (5) | 0.21/0.30 · 0.14/0.24 |
| Tue 12/22 (D+3) | 84% (52–96) | 0.11" (0.04–0.15) | +7 pts (11 typ), +0.01" | -7 pts (9 typ), -0.02" | medium (5) | 0.15/0.36 · 0.04/0.09 **IFS wetter** |
| Wed 12/23 (D+4) | 65% (26–90) | 0.06" (0.02–0.11) | +3 pts (9 typ), +0.00" | +11 pts (12 typ), +0.01" | low (5) | 0.11/0.18 · 0.04/0.07 **IFS wetter** |
| Thu 12/24 (D+5) | 29% (16–50) | 0.02" (0.00–0.04) | -26 pts (26 typ), -0.04" | -28 pts (28 typ), -0.03" | medium (5) | 0.02/0.07 · 0.00/0.06 |
| Fri 12/25 (D+6) | 53% (10–91) | 0.08" (0.00–0.16) | +1 pts (13 typ), +0.00" | +2 pts (16 typ), +0.00" | low (5) | 0.08/0.27 · 0.00/0.08 **IFS wetter** |
| Sat 12/26 (D+7) | 34% (16–55) | 0.02" (0.00–0.05) | +4 pts (9 typ), +0.00" | -9 pts (11 typ), -0.01" | medium (5) | 0.03/0.17 · 0.00/0.05 **IFS wet tail** |
| Sun 12/27 (D+8) | 29% (12–53) | 0.00" (0.00–0.05) | +12 pts (13 typ), +0.00" | +6 pts (22 typ), +0.02" | medium (5) | 0.00/0.07 · 0.00/0.09 |

6 other day(s) in the next 10: no model with a signal.

## CABTP Berthoud Pass (Winter Park)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Mon 12/21 (D+2) | 74% (64–100) | 0.05" (0.05–0.14) | -3 pts (9 typ), +0.00" | +3 pts (5 typ), -0.02" | medium (5) | 0.05/0.14 · 0.14/0.19 **GEFS wetter** |
| Tue 12/22 (D+3) | 90% (68–100) | 0.25" (0.06–0.33) | +8 pts (8 typ), +0.06" | -2 pts (8 typ), +0.10" | medium (5) | 0.27/0.42 · 0.06/0.12 **IFS wetter** |
| Wed 12/23 (D+4) | 47% (13–71) | 0.04" (0.01–0.05) | +0 pts (7 typ), +0.00" | +4 pts (6 typ), +0.00" | low (5) | 0.05/0.09 · 0.04/0.07 |
| Fri 12/25 (D+6) | 33% (3–64) | 0.03" (0.00–0.05) | -3 pts (13 typ), +0.00" | -1 pts (18 typ), +0.00" | low (5) | 0.03/0.09 · 0.00/0.06 |
| Sat 12/26 (D+7) | 22% (0–41) | 0.01" (0.00–0.02) | +3 pts (9 typ), +0.00" | -6 pts (9 typ), -0.01" | medium (5) | 0.02/0.11 · 0.00/0.05 |
| Sun 12/27 (D+8) | 20% (6–36) | 0.00" (0.00–0.02) | +10 pts (10 typ), +0.00" | +2 pts (15 typ), +0.01" | medium (5) | 0.00/0.09 · 0.00/0.06 |

7 other day(s) in the next 10: no model with a signal.

## SCEC2 E Eisenhower Tunnel (A-Basin)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Mon 12/21 (D+2) | 89% (84–100) | 0.10" (0.08–0.11) | +4 pts (9 typ), +0.00" | +6 pts (9 typ), +0.00" | high (5) | 0.10/0.25 · 0.10/0.18 |
| Tue 12/22 (D+3) | 89% (61–100) | 0.23" (0.06–0.33) | +4 pts (4 typ), +0.06" | -4 pts (8 typ), +0.03" | medium (5) | 0.23/0.36 · 0.06/0.23 **IFS wetter** |
| Wed 12/23 (D+4) | 48% (10–90) | 0.04" (0.02–0.06) | -7 pts (10 typ), +0.00" | +1 pts (10 typ), +0.00" | low (5) | 0.06/0.10 · 0.03/0.05 **IFS wetter** |
| Thu 12/24 (D+5) | 15% (3–30) | 0.01" (0.00–0.02) | -20 pts (20 typ), -0.02" | -28 pts (28 typ), -0.01" | medium (5) | 0.01/0.02 · 0.00/0.03 |
| Fri 12/25 (D+6) | 38% (3–78) | 0.03" (0.00–0.10) | +0 pts (10 typ), +0.00" | +6 pts (11 typ), +0.00" | low (5) | 0.03/0.11 · 0.00/0.02 |
| Sat 12/26 (D+7) | 26% (10–45) | 0.02" (0.00–0.03) | +2 pts (9 typ), +0.01" | -8 pts (10 typ), +0.00" | medium (5) | 0.02/0.12 · 0.00/0.03 |
| Sun 12/27 (D+8) | 21% (6–44) | 0.00" (0.00–0.02) | +8 pts (9 typ), +0.00" | +5 pts (16 typ), +0.00" | medium (5) | 0.00/0.07 · 0.00/0.03 |
| Mon 12/28 (D+9) | 13% (8–20) | 0.00" (0.00–0.00) | +3 pts (3 typ), +0.00" | +3 pts (7 typ), +0.00" | high (5) | 0.00/0.03 · 0.00/0.04 |

5 other day(s) in the next 10: no model with a signal.

## CO070 Vail Pass (Copper)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Mon 12/21 (D+2) | 92% (80–100) | 0.11" (0.10–0.12) | +1 pts (8 typ), -0.03" | +5 pts (11 typ), -0.01" | high (5) | 0.10/0.21 · 0.10/0.18 |
| Tue 12/22 (D+3) | 90% (61–100) | 0.22" (0.06–0.32) | +5 pts (5 typ), +0.06" | -4 pts (7 typ), +0.04" | medium (5) | 0.22/0.38 · 0.06/0.23 **IFS wetter** |
| Wed 12/23 (D+4) | 41% (13–80) | 0.03" (0.02–0.07) | -14 pts (14 typ), +0.00" | -5 pts (5 typ), +0.00" | low (5) | 0.04/0.09 · 0.03/0.05 |
| Thu 12/24 (D+5) | 12% (3–25) | 0.01" (0.00–0.02) | -24 pts (24 typ), -0.01" | -29 pts (29 typ), -0.01" | medium (5) | 0.01/0.03 · 0.00/0.03 |
| Fri 12/25 (D+6) | 40% (3–81) | 0.03" (0.00–0.09) | +1 pts (12 typ), +0.00" | +8 pts (13 typ), +0.00" | low (5) | 0.03/0.11 · 0.00/0.02 |
| Sat 12/26 (D+7) | 25% (10–41) | 0.01" (0.00–0.03) | +5 pts (7 typ), +0.00" | -11 pts (13 typ), -0.01" | medium (5) | 0.02/0.10 · 0.00/0.03 |
| Sun 12/27 (D+8) | 20% (0–44) | 0.00" (0.00–0.02) | +10 pts (14 typ), +0.00" | +6 pts (17 typ), +0.00" | medium (5) | 0.00/0.07 · 0.00/0.03 |

6 other day(s) in the next 10: no model with a signal.

## SMASS Snowmass Cirque (Aspen/Snowmass)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Mon 12/21 (D+2) | 98% (94–100) | 0.17" (0.14–0.25) | +0 pts (2 typ), -0.02" | +1 pts (4 typ), +0.00" | high (5) | 0.25/0.44 · 0.25/0.39 |
| Tue 12/22 (D+3) | 97% (87–100) | 0.27" (0.11–0.38) | +8 pts (8 typ), +0.03" | +1 pts (1 typ), +0.05" | high (5) | 0.27/0.48 · 0.11/0.19 **IFS wetter** |
| Wed 12/23 (D+4) | 49% (23–78) | 0.04" (0.01–0.06) | -1 pts (8 typ), +0.00" | +6 pts (6 typ), +0.01" | low (5) | 0.02/0.07 · 0.05/0.07 **GEFS wetter** |
| Thu 12/24 (D+5) | 13% (2–24) | 0.00" (0.00–0.02) | -21 pts (22 typ), -0.02" | -26 pts (26 typ), -0.01" | medium (5) | 0.00/0.02 · 0.00/0.02 |
| Fri 12/25 (D+6) | 41% (6–77) | 0.03" (0.00–0.09) | +1 pts (13 typ), +0.00" | +0 pts (10 typ), +0.01" | low (5) | 0.03/0.10 · 0.00/0.07 |
| Sat 12/26 (D+7) | 20% (6–41) | 0.00" (0.00–0.02) | +2 pts (7 typ), +0.00" | -11 pts (11 typ), -0.01" | medium (5) | 0.00/0.04 · 0.00/0.02 |
| Sun 12/27 (D+8) | 21% (6–36) | 0.00" (0.00–0.01) | +10 pts (14 typ), +0.00" | +7 pts (14 typ), +0.00" | medium (5) | 0.00/0.04 · 0.00/0.09 |

6 other day(s) in the next 10: no model with a signal.

