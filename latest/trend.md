# Trend and confidence (lane B, all ensembles)

Latest runs: IFS 2026-12-26 00z; AIFS 2026-12-26 06z; GEFS 2026-12-26 06z; AIGEFS 2026-12-26 06z; WN2 2026-12-26 00z.

Per MT day, for each target. **Signal** = share of members with measurable water that day (≥1 mm), averaged over the models (lowest–highest model). **Water** = median of the models' median daily water (lowest–highest model), raw ~25 km grid: compare runs and models, never use as a mountain total. **Δ 24 h / 48 h** = change vs each model's run 24 / 48 h earlier: net signal change (models averaged, so opposite moves cancel), then in brackets the typical move of one model (mean of the absolute changes), then the median water change. **Confidence** = how far to trust the signal (agreement and stability), not the chance of snow. First-guess heuristic: high = models within 25 points and each moved ≤15 points on average since yesterday; low = spread >50 or a typical move >30; (n) = models counted. Calibrate it in `live/`. **IFS · GEFS** = each family's own daily water (p50/p90, raw grid) and, in bold, which family is wetter that day (p50s ≥2× apart with one ≥0.05", or a wet tail: p90s ≥2× apart with one ≥0.15"). Per day, unlike the Alta plume SKEW flag, which is cumulative and carries an early flag to every later day: use this column to see which days the families disagree on. Raw grid amounts are far too low, and GEFS sits on a coarser 0.5° grid, so it may read drier than IFS in mountain flow: trust the days flagged more than the direction, and check the direction on the plume image.

## CLN Alta-Collins (Alta/Snowbird)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sun 12/27 (D+1) | 37% (13–61) | 0.03" (0.01–0.05) | -18 pts (18 typ), -0.01" | -29 pts (29 typ), -0.01" | medium (5) | 0.05/0.11 · 0.03/0.08 |
| Tue 12/29 (D+3) | 21% (0–35) | 0.01" (0.00–0.02) | +5 pts (14 typ), +0.01" | +2 pts (18 typ), +0.00" | medium (5) | 0.01/0.08 · 0.02/0.10 |
| Wed 12/30 (D+4) | 59% (51–69) | 0.05" (0.04–0.09) | -15 pts (18 typ), -0.08" | -9 pts (17 typ), -0.02" | medium (5) | 0.04/0.22 · 0.09/0.40 **GEFS wetter** |
| Thu 12/31 (D+5) | 84% (67–92) | 0.32" (0.13–0.36) | -7 pts (14 typ), +0.01" | +6 pts (11 typ), +0.04" | high (5) | 0.13/0.51 · 0.34/0.81 **GEFS wetter** |
| Fri 01/01 (D+6) | 75% (67–84) | 0.17" (0.12–0.24) | -1 pts (11 typ), +0.00" | +12 pts (12 typ), +0.03" | high (5) | 0.12/0.50 · 0.24/0.50 **GEFS wetter** |
| Sat 01/02 (D+7) | 95% (90–98) | 0.40" (0.27–0.52) | +6 pts (6 typ), +0.08" | +7 pts (7 typ), +0.08" | high (5) | 0.52/0.97 · 0.30/0.71 |
| Sun 01/03 (D+8) | 58% (45–70) | 0.06" (0.01–0.11) | -7 pts (7 typ), -0.03" | -6 pts (13 typ), +0.00" | high (5) | 0.06/0.32 · 0.01/0.16 **IFS wetter** |
| Mon 01/04 (D+9) | 45% (13–82) | 0.02" (0.00–0.18) | -9 pts (15 typ), +0.00" | -15 pts (23 typ), -0.04" | low (5) | 0.01/0.25 · 0.00/0.05 **IFS wet tail** |

2 other day(s) in the next 10: no model with a signal.

## JHRV JHMR-Rendezvous Bowl (Jackson Hole)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 59% (42–82) | 0.05" (0.03–0.06) | -24 pts (24 typ), -0.02" | -27 pts (28 typ), -0.05" | medium (5) | 0.04/0.08 · 0.05/0.08 |
| Sun 12/27 (D+1) | 100% (100–100) | 0.18" (0.15–0.24) | +1 pts (1 typ), +0.01" | +2 pts (2 typ), +0.00" | high (5) | 0.15/0.20 · 0.24/0.34 |
| Tue 12/29 (D+3) | 12% (0–48) | 0.00" (0.00–0.04) | -3 pts (6 typ), +0.00" | -2 pts (24 typ), +0.00" | medium (5) | 0.00/0.01 · 0.04/0.10 |
| Wed 12/30 (D+4) | 78% (71–83) | 0.15" (0.09–0.18) | -10 pts (11 typ), -0.07" | -6 pts (12 typ), -0.07" | high (5) | 0.16/0.47 · 0.14/0.45 |
| Thu 12/31 (D+5) | 94% (80–100) | 0.42" (0.25–0.46) | -2 pts (8 typ), +0.00" | +9 pts (14 typ), +0.08" | high (5) | 0.25/0.66 · 0.45/0.81 |
| Fri 01/01 (D+6) | 72% (55–80) | 0.14" (0.05–0.22) | +6 pts (9 typ), +0.03" | +7 pts (12 typ), +0.05" | high (5) | 0.22/0.56 · 0.15/0.42 |
| Sat 01/02 (D+7) | 83% (74–92) | 0.16" (0.10–0.18) | +3 pts (6 typ), +0.01" | +1 pts (6 typ), -0.01" | high (5) | 0.16/0.37 · 0.14/0.40 |
| Sun 01/03 (D+8) | 48% (29–62) | 0.05" (0.01–0.07) | -7 pts (7 typ), +0.00" | -13 pts (13 typ), -0.01" | medium (5) | 0.03/0.12 · 0.01/0.16 |
| Mon 01/04 (D+9) | 44% (16–69) | 0.03" (0.00–0.09) | -11 pts (14 typ), -0.01" | -12 pts (21 typ), -0.01" | low (5) | 0.01/0.17 · 0.00/0.08 **IFS wet tail** |

1 other day(s) in the next 10: no model with a signal.

## GTFM Freds Mt (Grand Targhee)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 82% (48–92) | 0.07" (0.04–0.08) | +1 pts (5 typ), +0.00" | -3 pts (8 typ), -0.04" | medium (5) | 0.07/0.12 · 0.07/0.12 |
| Sun 12/27 (D+1) | 100% (98–100) | 0.22" (0.17–0.34) | +1 pts (1 typ), +0.00" | +1 pts (1 typ), +0.03" | high (5) | 0.17/0.24 · 0.34/0.42 **GEFS wetter** |
| Tue 12/29 (D+3) | 14% (0–55) | 0.00" (0.00–0.05) | -2 pts (9 typ), +0.00" | +1 pts (25 typ), +0.00" | low (5) | 0.00/0.02 · 0.05/0.13 **GEFS wetter** |
| Wed 12/30 (D+4) | 81% (74–86) | 0.18" (0.08–0.20) | -9 pts (10 typ), -0.06" | -5 pts (11 typ), -0.05" | high (5) | 0.18/0.45 · 0.14/0.39 |
| Thu 12/31 (D+5) | 95% (82–100) | 0.40" (0.30–0.48) | -1 pts (6 typ), +0.00" | +7 pts (12 typ), +0.11" | high (5) | 0.30/0.64 · 0.40/0.77 |
| Fri 01/01 (D+6) | 72% (52–78) | 0.13" (0.05–0.25) | +7 pts (10 typ), +0.03" | +5 pts (9 typ), -0.01" | medium (5) | 0.25/0.44 · 0.07/0.43 **IFS wetter** |
| Sat 01/02 (D+7) | 85% (77–95) | 0.17" (0.14–0.21) | +1 pts (5 typ), +0.02" | +4 pts (4 typ), -0.04" | high (5) | 0.21/0.57 · 0.16/0.41 |
| Sun 01/03 (D+8) | 57% (26–75) | 0.05" (0.01–0.08) | -8 pts (8 typ), -0.02" | -8 pts (16 typ), -0.03" | medium (5) | 0.04/0.30 · 0.01/0.17 |
| Mon 01/04 (D+9) | 49% (23–78) | 0.02" (0.00–0.10) | -8 pts (11 typ), -0.01" | -8 pts (22 typ), +0.01" | low (5) | 0.01/0.20 · 0.00/0.06 **IFS wet tail** |

1 other day(s) in the next 10: no model with a signal.

## STORM Storm Peak Lab (Steamboat)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 71% (48–100) | 0.05" (0.04–0.09) | +9 pts (9 typ), +0.01" | +0 pts (18 typ), +0.02" | low (5) | 0.09/0.12 · 0.04/0.05 **IFS wetter** |
| Sun 12/27 (D+1) | 44% (26–80) | 0.03" (0.01–0.06) | -24 pts (24 typ), -0.02" | -35 pts (35 typ), -0.04" | low (5) | 0.06/0.12 · 0.03/0.07 **IFS wetter** |
| Thu 12/31 (D+5) | 30% (18–39) | 0.00" (0.00–0.01) | -23 pts (23 typ), -0.04" | -17 pts (17 typ), -0.02" | medium (5) | 0.00/0.12 · 0.00/0.25 **GEFS wet tail** |
| Fri 01/01 (D+6) | 23% (17–32) | 0.00" (0.00–0.01) | -12 pts (15 typ), -0.01" | -6 pts (13 typ), +0.00" | medium (5) | 0.00/0.10 · 0.01/0.13 |
| Sat 01/02 (D+7) | 84% (74–90) | 0.12" (0.09–0.20) | +13 pts (13 typ), +0.02" | +8 pts (10 typ), -0.01" | high (5) | 0.20/0.60 · 0.09/0.26 **IFS wetter** |
| Sun 01/03 (D+8) | 88% (71–95) | 0.26" (0.12–0.38) | +5 pts (5 typ), +0.06" | +12 pts (12 typ), +0.24" | high (5) | 0.38/0.99 · 0.12/0.30 **IFS wetter** |
| Mon 01/04 (D+9) | 48% (26–59) | 0.04" (0.01–0.07) | -2 pts (2 typ), +0.00" | -1 pts (6 typ), +0.00" | medium (5) | 0.04/0.24 · 0.01/0.09 **IFS wet tail** |

3 other day(s) in the next 10: no model with a signal.

## CABTP Berthoud Pass (Winter Park)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 33% (6–90) | 0.02" (0.01–0.05) | +8 pts (18 typ), +0.01" | +15 pts (17 typ), +0.01" | low (5) | 0.05/0.06 · 0.04/0.05 |
| Sun 12/27 (D+1) | 12% (0–42) | 0.00" (0.00–0.03) | -17 pts (17 typ), -0.01" | -44 pts (44 typ), -0.03" | medium (5) | 0.02/0.04 · 0.03/0.07 |
| Thu 12/31 (D+5) | 7% (2–19) | 0.00" (0.00–0.00) | -10 pts (12 typ), +0.00" | -16 pts (16 typ), +0.00" | high (5) | 0.00/0.01 · 0.00/0.10 |
| Fri 01/01 (D+6) | 9% (3–26) | 0.00" (0.00–0.00) | -5 pts (9 typ), +0.00" | -5 pts (6 typ), +0.00" | high (5) | 0.00/0.03 · 0.00/0.09 |
| Sat 01/02 (D+7) | 77% (71–84) | 0.10" (0.09–0.12) | +8 pts (10 typ), +0.01" | +16 pts (19 typ), +0.03" | high (5) | 0.11/0.25 · 0.12/0.37 |
| Sun 01/03 (D+8) | 84% (75–98) | 0.14" (0.11–0.30) | +3 pts (3 typ), +0.06" | +24 pts (24 typ), +0.16" | high (5) | 0.30/0.76 · 0.14/0.37 **IFS wetter** |
| Mon 01/04 (D+9) | 31% (10–45) | 0.01" (0.00–0.03) | -1 pts (5 typ), +0.00" | -2 pts (5 typ), +0.00" | medium (5) | 0.03/0.16 · 0.01/0.19 |

3 other day(s) in the next 10: no model with a signal.

## SCEC2 E Eisenhower Tunnel (A-Basin)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 51% (13–92) | 0.03" (0.03–0.06) | +16 pts (20 typ), +0.01" | +22 pts (24 typ), +0.01" | low (5) | 0.06/0.07 · 0.03/0.04 **IFS wetter** |
| Sun 12/27 (D+1) | 13% (6–20) | 0.01" (0.00–0.02) | -26 pts (26 typ), -0.01" | -57 pts (57 typ), -0.05" | medium (5) | 0.02/0.05 · 0.02/0.04 |
| Thu 12/31 (D+5) | 12% (8–19) | 0.00" (0.00–0.00) | -12 pts (12 typ), +0.00" | -14 pts (17 typ), +0.00" | high (5) | 0.00/0.02 · 0.00/0.17 **GEFS wet tail** |
| Fri 01/01 (D+6) | 14% (6–32) | 0.00" (0.00–0.01) | -5 pts (13 typ), +0.00" | -6 pts (7 typ), +0.00" | medium (5) | 0.00/0.05 · 0.01/0.11 |
| Sat 01/02 (D+7) | 84% (77–90) | 0.10" (0.10–0.12) | +14 pts (14 typ), +0.02" | +19 pts (19 typ), +0.01" | high (5) | 0.10/0.27 · 0.10/0.29 |
| Sun 01/03 (D+8) | 86% (68–98) | 0.16" (0.08–0.34) | +8 pts (9 typ), +0.07" | +26 pts (26 typ), +0.21" | medium (5) | 0.34/0.95 · 0.08/0.32 **IFS wetter** |
| Mon 01/04 (D+9) | 36% (23–52) | 0.02" (0.00–0.05) | +0 pts (3 typ), +0.00" | -5 pts (5 typ), +0.00" | medium (5) | 0.03/0.20 · 0.00/0.11 |

3 other day(s) in the next 10: no model with a signal.

## CO070 Vail Pass (Copper)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 56% (13–90) | 0.04" (0.03–0.05) | +18 pts (20 typ), +0.01" | +22 pts (22 typ), +0.01" | low (5) | 0.05/0.07 · 0.03/0.04 |
| Sun 12/27 (D+1) | 14% (3–33) | 0.01" (0.00–0.03) | -30 pts (30 typ), -0.01" | -55 pts (55 typ), -0.05" | medium (5) | 0.03/0.07 · 0.02/0.04 |
| Thu 12/31 (D+5) | 14% (8–19) | 0.00" (0.00–0.00) | -15 pts (15 typ), -0.01" | -16 pts (19 typ), +0.00" | high (5) | 0.00/0.02 · 0.00/0.17 **GEFS wet tail** |
| Fri 01/01 (D+6) | 17% (8–32) | 0.00" (0.00–0.01) | -4 pts (12 typ), +0.00" | -4 pts (7 typ), +0.00" | high (5) | 0.00/0.07 · 0.01/0.11 |
| Sat 01/02 (D+7) | 90% (86–94) | 0.15" (0.10–0.18) | +9 pts (9 typ), +0.03" | +14 pts (14 typ), +0.01" | high (5) | 0.13/0.30 · 0.10/0.29 |
| Sun 01/03 (D+8) | 85% (68–97) | 0.15" (0.08–0.29) | +10 pts (10 typ), +0.04" | +24 pts (24 typ), +0.17" | medium (5) | 0.23/0.63 · 0.08/0.32 **IFS wetter** |
| Mon 01/04 (D+9) | 37% (23–50) | 0.03" (0.00–0.04) | -2 pts (5 typ), +0.00" | -5 pts (5 typ), +0.00" | medium (5) | 0.03/0.15 · 0.00/0.11 |

3 other day(s) in the next 10: no model with a signal.

## SMASS Snowmass Cirque (Aspen/Snowmass)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 12/26 (D+0) | 50% (37–70) | 0.04" (0.03–0.05) | -2 pts (18 typ), +0.01" | +8 pts (30 typ), +0.01" | medium (5) | 0.04/0.06 · 0.04/0.05 |
| Sun 12/27 (D+1) | 12% (3–25) | 0.01" (0.00–0.03) | -34 pts (34 typ), -0.02" | -51 pts (51 typ), -0.03" | low (5) | 0.03/0.06 · 0.01/0.04 |
| Tue 12/29 (D+3) | 9% (0–23) | 0.00" (0.00–0.01) | -4 pts (8 typ), +0.00" | -4 pts (9 typ), +0.01" | high (5) | 0.00/0.01 · 0.01/0.08 |
| Wed 12/30 (D+4) | 25% (6–47) | 0.01" (0.00–0.04) | -17 pts (17 typ), -0.01" | -19 pts (22 typ), +0.00" | medium (5) | 0.00/0.02 · 0.01/0.09 |
| Thu 12/31 (D+5) | 32% (12–52) | 0.01" (0.00–0.04) | -12 pts (19 typ), -0.01" | -16 pts (16 typ), -0.01" | medium (5) | 0.00/0.05 · 0.04/0.63 **GEFS wet tail** |
| Fri 01/01 (D+6) | 29% (14–52) | 0.00" (0.00–0.07) | -2 pts (15 typ), +0.00" | -5 pts (14 typ), -0.01" | medium (5) | 0.00/0.19 · 0.07/0.35 **GEFS wetter** |
| Sat 01/02 (D+7) | 94% (87–97) | 0.24" (0.21–0.30) | +2 pts (4 typ), +0.05" | +3 pts (6 typ), +0.00" | high (5) | 0.22/0.47 · 0.24/0.45 |
| Sun 01/03 (D+8) | 90% (74–97) | 0.18" (0.07–0.31) | +8 pts (8 typ), +0.01" | +18 pts (18 typ), +0.06" | high (5) | 0.17/0.39 · 0.07/0.35 **IFS wetter** |
| Mon 01/04 (D+9) | 40% (13–65) | 0.02" (0.00–0.09) | -10 pts (10 typ), -0.01" | -12 pts (18 typ), -0.01" | low (5) | 0.01/0.13 · 0.00/0.07 |

1 other day(s) in the next 10: no model with a signal.

