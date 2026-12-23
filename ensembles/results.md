# ECMWF against GEFS on past storms

Rules: `research/PLAN.md` section 14. Script: `pipeline/ens_score.py`. Water at gauges, not snow. A gain above 0 means ECMWF was closer, below 0 GEFS.

## Verdict, winters 2023-24 to 2025-26

| Window | Reading | Gain | 95% range | 80% range | 2023-24 / 2024-25 / 2025-26 | Older winters, 95% range | Whole-spread (CRPS) gain | Rows | 10-day blocks | Wet storms |
|---|---|---|---|---|---|---|---|---|---|---|
| Days 1 to 2 (supporting) | **ECMWF closer** | +9% | +3% to +14% | +5% to +12% | +17% / +8% / -1% | +8%, +3% to +14% | +7% | 2724 | 48 | 122 |
| Days 3 to 5 | **ECMWF closer** | +10% | +4% to +15% | +6% to +14% | +12% / +9% / +9% | +11%, +7% to +16% | +9% | 2706 | 48 | 127 |
| Days 6 to 8 (supporting) | **ECMWF closer** | +8% | +4% to +13% | +6% to +11% | +9% / +6% / +10% | +9%, +5% to +14% | +8% | 2706 | 46 | 132 |

Wet storms: region storms where the two families averaged 0.50"+ at a place, one per 5 days either side. One weather system can count once in each region.

## When they split

A split: 1.5+ times and 0.30"+ apart after the factors. Average miss in inches of water; one vote a storm.

| Window | Reading | Storms (Utah / Jackson / Colorado) | Miss: ECMWF / GEFS / middle | Without factors | Nearest: ECMWF / GEFS / middle | Without factors | ECMWF minus GEFS, 95% | ECMWF minus middle | GEFS minus middle |
|---|---|---|---|---|---|---|---|---|---|
| Days 3 to 5 | **Not decided** | 88 (35 / 14 / 39) | 0.54 / 0.68 / 0.55 | 0.68 / 0.72 / 0.68 | 44 / 30 / 14 | 49 / 29 / 10 | -0.29 to +0.01 | -0.09 to +0.07 | +0.05 to +0.20 |
| Days 6 to 8 | **Not decided** | 102 (39 / 21 / 42) | 0.54 / 0.67 / 0.55 | 0.50 / 0.56 / 0.51 | 51 / 31 / 20 | 55 / 33 / 14 | -0.25 to -0.02 | -0.08 to +0.05 | +0.06 to +0.17 |

## Which runs wetter (raw forecast over gauge; a description)

| Place | Days 1-2: ECMWF / GEFS (ECMWF over GEFS) | Days 3-5: ECMWF / GEFS (ECMWF over GEFS) | Days 6-8: ECMWF / GEFS (ECMWF over GEFS) |
|---|---|---|---|
| Alta, Collins stake | 0.36 / 0.45 (0.81) | 0.35 / 0.43 (0.81) | 0.36 / 0.43 (0.85) |
| Jackson, Phillips Bench | 0.75 / 0.91 (0.83) | 0.74 / 0.89 (0.83) | 0.74 / 0.85 (0.87) |
| Steamboat, Tower | 0.44 / 0.38 (1.18) | 0.43 / 0.37 (1.16) | 0.45 / 0.37 (1.20) |
| Winter Park, Berthoud Summit | 0.52 / 0.46 (1.15) | 0.50 / 0.47 (1.06) | 0.54 / 0.50 (1.09) |
| A-Basin, Grizzly Peak | 0.75 / 0.65 (1.15) | 0.71 / 0.67 (1.05) | 0.77 / 0.72 (1.08) |
| Copper, Copper Mountain | 0.87 / 0.84 (1.03) | 0.82 / 0.86 (0.96) | 0.89 / 0.90 (0.99) |
| Snowbird gauge (second read) | 0.45 / 0.56 (0.80) | 0.43 / 0.54 (0.80) | 0.45 / 0.53 (0.85) |
| Aspen, Independence Pass (second read) | 0.91 / 0.87 (1.04) | 0.87 / 0.88 (1.00) | 0.96 / 0.93 (1.04) |

## Beside, no verdict

| Cut | Days 1-2 | Days 3-5 | Days 6-8 |
|---|---|---|---|
| Utah alone, 95% | -10%, -23% to +6% | +1%, -10% to +12% | +5%, -4% to +13% |
| Jackson alone, 95% | +6%, -3% to +13% | +7%, -1% to +14% | +6%, +1% to +11% |
| Colorado alone, 95% | +20%, +15% to +25% | +18%, +11% to +25% | +13%, +8% to +20% |
| Snowbird gauge (second read) alone, 95% | -1%, -14% to +11% | +5%, -5% to +14% | +2%, -5% to +10% |
| Aspen, Independence Pass (second read) alone, 95% | +5%, -1% to +12% | +8%, -0% to +16% | +11%, +3% to +18% |
| Only windows averaging 0.50"+ (forecast) | +16%, n=591 | +13%, n=916 | +14%, n=943 |

## Odds of 0.50"+ in the window, against how often it happened

Six places pooled, factored members. Each cell: average odds given, then how often it happened (n rows).

| Window | Family | Brier score (lower is better) | 0-10% | 10-30% | 30-50% | 50-70% | 70-90% | 90-100% |
|---|---|---|---|---|---|---|---|---|
| Days 1-2 | ecmwf | 0.0768 | 1% / 4% (1869) | 20% / 22% (179) | 40% / 42% (102) | 60% / 55% (95) | 80% / 66% (129) | 98% / 89% (350) |
| Days 1-2 | gefs | 0.0904 | 1% / 4% (1815) | 20% / 25% (240) | 41% / 45% (121) | 60% / 47% (112) | 80% / 63% (130) | 97% / 88% (306) |
| Days 3-5 | ecmwf | 0.1162 | 2% / 4% (1272) | 19% / 24% (359) | 40% / 37% (229) | 60% / 52% (212) | 80% / 73% (232) | 97% / 88% (402) |
| Days 3-5 | gefs | 0.1362 | 2% / 6% (1232) | 20% / 24% (418) | 40% / 43% (267) | 60% / 53% (225) | 80% / 67% (243) | 97% / 88% (321) |
| Days 6-8 | ecmwf | 0.1511 | 3% / 7% (966) | 20% / 23% (560) | 40% / 35% (400) | 60% / 50% (316) | 79% / 70% (282) | 96% / 91% (182) |
| Days 6-8 | gefs | 0.1699 | 3% / 11% (992) | 20% / 24% (580) | 40% / 32% (395) | 59% / 52% (305) | 79% / 68% (284) | 95% / 85% (150) |

## After the result was seen: the same gain with other corrections (stress check, no verdict)

| Correction | Region | Days 1-2, 95% | Days 3-5, 95% | Days 6-8, 95% |
|---|---|---|---|---|
| One factor for both families | All | +8%, +2% to +13% | +11%, +6% to +16% | +10%, +5% to +14% |
| One factor for both families | Utah | -5%, -18% to +10% | +4%, -6% to +13% | +8%, +1% to +15% |
| One factor for both families | Jackson | +7%, -2% to +15% | +11%, +2% to +18% | +10%, +6% to +15% |
| One factor for both families | Colorado | +15%, +10% to +20% | +17%, +9% to +24% | +10%, +2% to +18% |
| None, raw grid output | All | -0%, -4% to +4% | +3%, -1% to +6% | +5%, +3% to +8% |
| None, raw grid output | Utah | -11%, -16% to -7% | -7%, -9% to -4% | -2%, -4% to +0% |
| None, raw grid output | Jackson | -4%, -13% to +6% | +1%, -7% to +9% | +6%, +1% to +11% |
| None, raw grid output | Colorado | +13%, +9% to +16% | +13%, +9% to +16% | +11%, +8% to +15% |

Split storms with one shared factor: average miss in inches, ECMWF / GEFS / middle.
- Days 3-5: 101 storms, 0.49 / 0.69 / 0.52; ECMWF minus GEFS -0.35 to -0.07, GEFS minus middle +0.10 to +0.25, ECMWF minus middle -0.11 to +0.05
- Days 6-8: 114 storms, 0.56 / 0.68 / 0.57; ECMWF minus GEFS -0.22 to -0.02, GEFS minus middle +0.06 to +0.16, ECMWF minus middle -0.07 to +0.04

## Windows left out (all six winters)

- Steamboat, Tower, days 1-2: gauge gap 2
- Steamboat, Tower, days 3-5: gauge gap 3
- Steamboat, Tower, days 6-8: gauge gap 3
- Alta, Collins stake, days 1-2: gauge gap 2
- Alta, Collins stake, days 3-5: gauge gap 3
- Alta, Collins stake, days 6-8: gauge gap 3
