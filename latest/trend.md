# Trend and confidence (lane B, all ensembles)

Latest runs: IFS 2027-01-02 06z (older run after Fri 01/08 02h MT); AIFS 2027-01-02 06z; GEFS 2027-01-02 06z; AIGEFS 2027-01-02 06z; WN2 2027-01-02 00z.

Per MT day, for each target. **Signal** = share of members with measurable water that day (≥1 mm), averaged over the models (lowest–highest model). **Water** = median of the models' median daily water (lowest–highest model), raw ~25 km grid: compare runs and models, never use as a mountain total. **Δ 24 h / 48 h** = change vs each model's run 24 / 48 h earlier: net signal change (models averaged, so opposite moves cancel), then in brackets the typical move of one model (mean of the absolute changes), then the median water change. **Confidence** = how far to trust the signal (agreement and stability), not the chance of snow. First-guess heuristic: high = models within 25 points and each moved ≤15 points on average since yesterday; low = spread >50 or a typical move >30; (n) = models counted. Calibrate it in `live/`. **IFS · GEFS** = each family's own daily water (p50/p90, raw grid) and, in bold, which family is wetter that day (p50s ≥2× apart with one ≥0.05", or a wet tail: p90s ≥2× apart with one ≥0.15"). "–" = one of them holds only part of that day. Per day, unlike the Alta plume SKEW flag, which is cumulative and carries an early flag to every later day: use this column to see which days the families disagree on. Raw grid amounts are far too low, and GEFS sits on a coarser 0.5° grid, so it may read drier than IFS in mountain flow: trust the days flagged more than the direction, and check the direction on the plume image.

**Colorado's east wind** (American ensemble's average, 700 mb over Steamboat, each report's 24 hours): none (06z run, reports Mon 1/4 to Sun 1/10).

## CLN Alta-Collins (Alta/Snowbird)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 100% (100–100) | 0.58" (0.53–0.59) | +0 pts (0 typ), -0.04" | +0 pts (0 typ), -0.01" | high (5) | 0.58/0.69 · 0.58/0.66 |
| Sun 01/03 (D+1) | 66% (39–94) | 0.06" (0.03–0.12) | +9 pts (23 typ), +0.02" | +1 pts (18 typ), +0.02" | low (5) | 0.12/0.17 · 0.06/0.11 **IFS wetter** |
| Mon 01/04 (D+2) | 86% (74–100) | 0.10" (0.08–0.18) | -2 pts (5 typ), +0.00" | +12 pts (12 typ), +0.02" | medium (5) | 0.08/0.28 · 0.18/0.29 **GEFS wetter** |
| Tue 01/05 (D+3) | 29% (3–55) | 0.01" (0.00–0.04) | -7 pts (12 typ), +0.00" | +0 pts (8 typ), +0.00" | low (5) | 0.01/0.11 · 0.00/0.09 |
| Wed 01/06 (D+4) | 37% (13–78) | 0.02" (0.00–0.12) | -8 pts (16 typ), +0.00" | -1 pts (15 typ), +0.01" | low (5) | 0.02/0.15 · 0.00/0.18 |
| Thu 01/07 (D+5) | 84% (61–95) | 0.14" (0.07–0.31) | +1 pts (6 typ), -0.04" | +6 pts (10 typ), +0.05" | medium (5) | 0.14/0.32 · 0.07/0.26 **IFS wetter** |
| Fri 01/08 (D+6) | 48% (42–61) | 0.03" (0.00–0.13) | -13 pts (16 typ), -0.03" | -27 pts (27 typ), -0.10" | medium (5) | 0.02/0.24 · 0.13/0.33 **GEFS wetter** |
| Sat 01/09 (D+7) | 23% (3–41) | 0.00" (0.00–0.03) | -15 pts (18 typ), -0.02" | -7 pts (24 typ), +0.01" | medium (5) | 0.00/0.13 · 0.00/0.00 |
| Sun 01/10 (D+8) | 47% (16–69) | 0.04" (0.00–0.08) | -6 pts (9 typ), -0.01" | +7 pts (12 typ), +0.04" | low (5) | 0.04/0.21 · 0.03/0.47 **GEFS wet tail** |
| Mon 01/11 (D+9) | 73% (35–88) | 0.25" (0.01–0.38) | +15 pts (15 typ), +0.15" | +38 pts (38 typ), +0.25" | low (5) | 0.28/0.64 · 0.09/0.36 **IFS wetter** |

0 other day(s) in the next 10: no model with a signal.

## JHRV JHMR-Rendezvous Bowl (Jackson Hole)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 100% (100–100) | 0.21" (0.17–0.26) | +0 pts (0 typ), -0.02" | +1 pts (1 typ), -0.03" | high (5) | 0.17/0.24 · 0.23/0.31 |
| Sun 01/03 (D+1) | 97% (90–100) | 0.12" (0.10–0.13) | +6 pts (6 typ), +0.02" | +6 pts (6 typ), +0.01" | high (5) | 0.12/0.18 · 0.12/0.19 |
| Mon 01/04 (D+2) | 99% (96–100) | 0.18" (0.16–0.25) | +0 pts (1 typ), +0.02" | +3 pts (3 typ), +0.02" | high (5) | 0.16/0.32 · 0.18/0.36 |
| Tue 01/05 (D+3) | 95% (90–100) | 0.22" (0.20–0.37) | +11 pts (11 typ), +0.05" | +12 pts (12 typ), +0.10" | high (5) | 0.20/0.55 · 0.22/0.50 |
| Wed 01/06 (D+4) | 98% (94–100) | 0.21" (0.20–0.49) | +4 pts (4 typ), +0.02" | +11 pts (11 typ), +0.10" | high (5) | 0.20/0.46 · 0.40/0.64 **GEFS wetter** |
| Thu 01/07 (D+5) | 98% (97–100) | 0.29" (0.25–0.35) | +2 pts (2 typ), -0.02" | +11 pts (11 typ), +0.13" | high (5) | 0.25/0.45 · 0.29/0.67 |
| Fri 01/08 (D+6) | 84% (76–100) | 0.11" (0.08–0.17) | -6 pts (9 typ), -0.10" | +0 pts (8 typ), -0.03" | high (5) | 0.08/0.22 · 0.17/0.38 **GEFS wetter** |
| Sat 01/09 (D+7) | 53% (13–94) | 0.05" (0.00–0.27) | -12 pts (16 typ), -0.03" | +2 pts (21 typ), +0.02" | low (5) | 0.03/0.26 · 0.00/0.09 **IFS wet tail** |
| Sun 01/10 (D+8) | 69% (58–81) | 0.11" (0.06–0.12) | -5 pts (7 typ), +0.01" | +19 pts (19 typ), +0.07" | high (5) | 0.07/0.21 · 0.11/0.37 |
| Mon 01/11 (D+9) | 79% (61–92) | 0.20" (0.09–0.25) | +9 pts (14 typ), +0.10" | +35 pts (35 typ), +0.19" | medium (5) | 0.20/0.58 · 0.09/0.48 **IFS wetter** |

0 other day(s) in the next 10: no model with a signal.

## GTFM Freds Mt (Grand Targhee)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 100% (100–100) | 0.27" (0.23–0.31) | +0 pts (0 typ), -0.01" | +0 pts (0 typ), -0.04" | high (5) | 0.27/0.35 · 0.23/0.31 |
| Sun 01/03 (D+1) | 98% (94–100) | 0.14" (0.12–0.18) | +3 pts (3 typ), +0.02" | +1 pts (2 typ), +0.01" | high (5) | 0.18/0.27 · 0.15/0.21 |
| Mon 01/04 (D+2) | 99% (97–100) | 0.22" (0.14–0.28) | +0 pts (1 typ), +0.01" | +2 pts (2 typ), +0.03" | high (5) | 0.14/0.29 · 0.22/0.46 |
| Tue 01/05 (D+3) | 96% (92–100) | 0.32" (0.23–0.43) | +7 pts (9 typ), +0.10" | +7 pts (7 typ), +0.09" | high (5) | 0.23/0.64 · 0.32/0.68 |
| Wed 01/06 (D+4) | 98% (94–100) | 0.29" (0.21–0.55) | +2 pts (2 typ), +0.03" | +8 pts (8 typ), +0.13" | high (5) | 0.21/0.59 · 0.50/0.76 **GEFS wetter** |
| Thu 01/07 (D+5) | 99% (97–100) | 0.35" (0.29–0.38) | +2 pts (2 typ), -0.07" | +11 pts (11 typ), +0.13" | high (5) | 0.29/0.54 · 0.38/0.71 |
| Fri 01/08 (D+6) | 88% (77–100) | 0.14" (0.11–0.18) | -4 pts (5 typ), -0.07" | +5 pts (10 typ), -0.03" | high (5) | 0.14/0.26 · 0.18/0.46 |
| Sat 01/09 (D+7) | 58% (23–94) | 0.08" (0.01–0.34) | -10 pts (15 typ), -0.04" | +4 pts (18 typ), +0.03" | low (5) | 0.04/0.20 · 0.01/0.16 |
| Sun 01/10 (D+8) | 74% (65–82) | 0.10" (0.08–0.13) | -3 pts (5 typ), -0.02" | +19 pts (19 typ), +0.07" | high (5) | 0.09/0.26 · 0.10/0.43 |
| Mon 01/11 (D+9) | 81% (68–92) | 0.19" (0.13–0.26) | +7 pts (11 typ), +0.07" | +36 pts (36 typ), +0.18" | high (5) | 0.19/0.52 · 0.13/0.59 |

0 other day(s) in the next 10: no model with a signal.

## STORM Storm Peak Lab (Steamboat)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 89% (77–100) | 0.09" (0.08–0.20) | +1 pts (3 typ), +0.01" | +4 pts (5 typ), +0.02" | high (5) | 0.20/0.27 · 0.08/0.11 **IFS wetter** |
| Sun 01/03 (D+1) | 96% (87–100) | 0.16" (0.11–0.29) | -4 pts (4 typ), -0.05" | -2 pts (4 typ), +0.01" | high (5) | 0.29/0.41 · 0.11/0.15 **IFS wetter** |
| Mon 01/04 (D+2) | 90% (74–100) | 0.13" (0.07–0.18) | +5 pts (14 typ), +0.04" | +9 pts (9 typ), +0.03" | medium (5) | 0.18/0.33 · 0.09/0.15 **IFS wetter** |
| Wed 01/06 (D+4) | 12% (0–34) | 0.00" (0.00–0.02) | +2 pts (5 typ), +0.00" | +1 pts (12 typ), +0.00" | medium (5) | 0.00/0.03 · 0.00/0.01 |
| Thu 01/07 (D+5) | 70% (32–100) | 0.07" (0.01–0.16) | +4 pts (11 typ), +0.01" | +17 pts (17 typ), +0.03" | low (5) | 0.07/0.32 · 0.01/0.13 **IFS wetter** |
| Fri 01/08 (D+6) | 67% (52–75) | 0.09" (0.06–0.18) | -11 pts (12 typ), -0.05" | -1 pts (13 typ), +0.01" | high (5) | 0.18/0.41 · 0.07/0.23 **IFS wetter** |
| Sat 01/09 (D+7) | 16% (6–28) | 0.00" (0.00–0.02) | -20 pts (20 typ), -0.01" | -26 pts (26 typ), -0.01" | medium (5) | 0.01/0.08 · 0.00/0.02 |
| Sun 01/10 (D+8) | 33% (16–50) | 0.02" (0.00–0.04) | -11 pts (16 typ), -0.01" | -2 pts (22 typ), +0.01" | medium (5) | 0.02/0.22 · 0.00/0.07 **IFS wet tail** |
| Mon 01/11 (D+9) | 46% (16–67) | 0.06" (0.00–0.09) | -2 pts (12 typ), +0.01" | +20 pts (23 typ), +0.06" | low (5) | 0.06/0.34 · 0.01/0.12 **IFS wetter** |

1 other day(s) in the next 10: no model with a signal.

## CABTP Berthoud Pass (Winter Park)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 50% (29–77) | 0.05" (0.02–0.05) | -10 pts (18 typ), -0.01" | -10 pts (13 typ), -0.01" | medium (5) | 0.05/0.08 · 0.05/0.13 |
| Sun 01/03 (D+1) | 66% (13–94) | 0.06" (0.02–0.09) | -15 pts (16 typ), -0.02" | -9 pts (9 typ), -0.01" | low (5) | 0.05/0.09 · 0.09/0.14 |
| Mon 01/04 (D+2) | 17% (4–39) | 0.02" (0.00–0.02) | -9 pts (16 typ), -0.01" | -17 pts (17 typ), +0.00" | medium (5) | 0.01/0.03 · 0.02/0.07 |
| Thu 01/07 (D+5) | 26% (6–53) | 0.01" (0.00–0.04) | -4 pts (6 typ), +0.00" | +4 pts (6 typ), +0.00" | medium (5) | 0.01/0.06 · 0.00/0.06 |
| Fri 01/08 (D+6) | 46% (13–68) | 0.04" (0.00–0.09) | -13 pts (14 typ), -0.03" | -7 pts (11 typ), +0.00" | low (5) | 0.04/0.18 · 0.09/0.22 **GEFS wetter** |
| Sun 01/10 (D+8) | 18% (3–31) | 0.00" (0.00–0.02) | -11 pts (15 typ), -0.01" | -10 pts (20 typ), +0.01" | medium (5) | 0.00/0.07 · 0.00/0.07 |
| Mon 01/11 (D+9) | 29% (6–44) | 0.02" (0.00–0.03) | -3 pts (7 typ), +0.00" | +7 pts (16 typ), +0.01" | medium (5) | 0.02/0.10 · 0.00/0.09 |

3 other day(s) in the next 10: no model with a signal.

## SCEC2 E Eisenhower Tunnel (A-Basin)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 70% (45–91) | 0.07" (0.03–0.08) | -7 pts (15 typ), -0.02" | -7 pts (18 typ), +0.00" | medium (5) | 0.07/0.11 · 0.08/0.15 |
| Sun 01/03 (D+1) | 71% (42–100) | 0.07" (0.04–0.17) | -18 pts (18 typ), -0.02" | -12 pts (12 typ), -0.01" | low (5) | 0.07/0.11 · 0.04/0.07 |
| Mon 01/04 (D+2) | 32% (10–61) | 0.02" (0.01–0.05) | +2 pts (23 typ), +0.00" | -6 pts (8 typ), +0.00" | low (5) | 0.02/0.05 · 0.01/0.03 |
| Thu 01/07 (D+5) | 38% (10–78) | 0.02" (0.00–0.07) | +2 pts (11 typ), +0.00" | +13 pts (13 typ), +0.01" | low (5) | 0.02/0.08 · 0.00/0.03 |
| Fri 01/08 (D+6) | 57% (29–69) | 0.06" (0.01–0.07) | -8 pts (10 typ), -0.03" | -2 pts (16 typ), +0.00" | medium (5) | 0.07/0.22 · 0.06/0.20 |
| Sat 01/09 (D+7) | 7% (0–22) | 0.00" (0.00–0.00) | -19 pts (19 typ), +0.00" | -21 pts (21 typ), -0.02" | medium (5) | 0.00/0.03 · 0.00/0.01 |
| Sun 01/10 (D+8) | 24% (6–44) | 0.00" (0.00–0.03) | -10 pts (14 typ), -0.01" | -6 pts (20 typ), +0.01" | medium (5) | 0.00/0.10 · 0.00/0.09 |
| Mon 01/11 (D+9) | 32% (6–50) | 0.02" (0.00–0.04) | +0 pts (6 typ), +0.00" | +10 pts (15 typ), +0.02" | medium (5) | 0.02/0.13 · 0.01/0.09 |

2 other day(s) in the next 10: no model with a signal.

## CO070 Vail Pass (Copper)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 88% (71–100) | 0.08" (0.07–0.10) | +0 pts (9 typ), +0.00" | -3 pts (12 typ), -0.01" | medium (5) | 0.09/0.12 · 0.08/0.15 |
| Sun 01/03 (D+1) | 74% (42–100) | 0.05" (0.04–0.15) | -16 pts (16 typ), -0.01" | -14 pts (15 typ), -0.01" | low (5) | 0.05/0.11 · 0.04/0.07 |
| Mon 01/04 (D+2) | 43% (10–65) | 0.03" (0.01–0.05) | +8 pts (27 typ), +0.01" | +3 pts (10 typ), +0.00" | low (5) | 0.03/0.07 · 0.01/0.03 |
| Thu 01/07 (D+5) | 42% (10–81) | 0.02" (0.00–0.08) | -1 pts (9 typ), +0.01" | +11 pts (11 typ), +0.02" | low (5) | 0.02/0.08 · 0.00/0.03 |
| Fri 01/08 (D+6) | 62% (45–75) | 0.06" (0.03–0.09) | -9 pts (10 typ), -0.03" | -3 pts (15 typ), +0.01" | medium (5) | 0.05/0.19 · 0.06/0.20 |
| Sat 01/09 (D+7) | 9% (0–20) | 0.00" (0.00–0.01) | -20 pts (20 typ), +0.00" | -18 pts (18 typ), -0.01" | medium (5) | 0.00/0.03 · 0.00/0.01 |
| Sun 01/10 (D+8) | 24% (6–42) | 0.00" (0.00–0.03) | -13 pts (14 typ), -0.01" | -6 pts (18 typ), +0.00" | medium (5) | 0.00/0.08 · 0.00/0.09 |
| Mon 01/11 (D+9) | 37% (10–55) | 0.03" (0.00–0.06) | +2 pts (6 typ), +0.00" | +16 pts (22 typ), +0.03" | medium (5) | 0.03/0.18 · 0.01/0.09 **IFS wet tail** |

2 other day(s) in the next 10: no model with a signal.

## SMASS Snowmass Cirque (Aspen/Snowmass)

| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |
|---|---|---|---|---|---|---|
| Sat 01/02 (D+0) | 100% (100–100) | 0.22" (0.19–0.26) | +1 pts (1 typ), -0.01" | +1 pts (1 typ), -0.01" | high (5) | 0.19/0.27 · 0.26/0.34 |
| Sun 01/03 (D+1) | 99% (96–100) | 0.16" (0.10–0.18) | -1 pts (1 typ), -0.04" | -1 pts (2 typ), +0.00" | high (5) | 0.13/0.19 · 0.10/0.18 |
| Mon 01/04 (D+2) | 73% (59–96) | 0.07" (0.05–0.14) | +2 pts (22 typ), +0.02" | +9 pts (11 typ), +0.03" | medium (5) | 0.05/0.10 · 0.05/0.13 |
| Thu 01/07 (D+5) | 56% (23–91) | 0.03" (0.00–0.16) | -4 pts (9 typ), +0.00" | +10 pts (10 typ), +0.02" | low (5) | 0.03/0.11 · 0.00/0.11 |
| Fri 01/08 (D+6) | 67% (58–76) | 0.07" (0.05–0.11) | -6 pts (12 typ), -0.04" | -6 pts (11 typ), +0.01" | high (5) | 0.05/0.17 · 0.07/0.28 |
| Sat 01/09 (D+7) | 9% (0–20) | 0.00" (0.00–0.00) | -15 pts (15 typ), -0.01" | -19 pts (19 typ), -0.01" | medium (5) | 0.00/0.02 · 0.00/0.01 |
| Sun 01/10 (D+8) | 29% (16–41) | 0.00" (0.00–0.03) | -10 pts (13 typ), -0.01" | -1 pts (16 typ), +0.01" | high (5) | 0.00/0.08 · 0.00/0.21 **GEFS wet tail** |
| Mon 01/11 (D+9) | 49% (13–69) | 0.05" (0.00–0.10) | +9 pts (12 typ), +0.02" | +26 pts (26 typ), +0.06" | low (5) | 0.05/0.23 · 0.04/0.17 |

2 other day(s) in the next 10: no model with a signal.

