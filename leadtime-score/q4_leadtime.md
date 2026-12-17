# Question 4: lead time on the Blend (NOAA archive, 07z run, 6 h totals)

Definitions and reading rules: `research/PLAN.md` (question 4's "Cycle" bullets and "Scoring rules for question 4"), fixed before any result. **Water tiers only** (no ski quality). **Missed windows:** observed cycles of at least the threshold, with whether the run of day S-N (first day S) had a paired signal of at least the threshold. **False alerts:** signals of at least the threshold, dated from their own run (lead = first day minus run date), with whether their paired observed cycle reached it. A false alert is not a wasted trip.

Each cell counts **independent events**: within a lead, members in one region whose windows overlap are one event; it is shown (hit) at every member, at none (missed / false), or split. Shares only at 20 events or more; below that a cell is **too few** and supports no rule-card proposal. Leads are never added together. Columns go by the run date: the pooled runs of 2020-21 to 2024-25 are the headline; the older and post-patch columns split them at the QPF06 patch (which changed the 6 h totals at 54 to 168 h, these leads); 2025-26 is held out. **No column includes v5.x**, the Blend in operation since spring 2026.

Signals are tiered against the observed cuts with no bias correction, as the scan reads them; the Blend's bias (question 1) is in `q1_blend.md` beside this page. A grid cell is not a gauge, and the cell's height is unknown (Jackson is the site to distrust first).

Core seasons present: 2020-21, 2021-22, 2022-23, 2023-24, 2024-25, 2025-26; **missing (not pulled, not empty): none**.

## Tier cuts (observed, seasons through 2024-25)

| series | W | cuts: notable / rare / very rare (in) | seasons used |
|---|---|---|---|
| Alta-Collins (stake) | 3 | 2.17 / 3.30 / 4.30 | 21 (2004-05 to 2024-25) |
| Alta-Collins (stake) | 7 | 4.01 / 5.98 / 6.99 | 21 (2004-05 to 2024-25) |
| Atwater (Alta) (SNOTEL) | 3 | no tiers: 3 seasons, under 8 (left out) | 3 |
| Atwater (Alta) (SNOTEL) | 7 | no tiers: 3 seasons, under 8 (left out) | 3 |
| Berthoud Summit (SNOTEL) | 3 | 1.00 / 1.40 / 2.10 | 47 (1978-79 to 2024-25) |
| Berthoud Summit (SNOTEL) | 7 | 2.00 / 2.70 / 3.50 | 47 (1978-79 to 2024-25) |
| Castle Peak (SNOTEL) | 3 | no tiers: 1 seasons, under 8 (left out) | 1 |
| Castle Peak (SNOTEL) | 7 | no tiers: 1 seasons, under 8 (left out) | 1 |
| Copper Mountain (SNOTEL) | 3 | 0.70 / 1.10 / 1.50 | 47 (1978-79 to 2024-25) |
| Copper Mountain (SNOTEL) | 7 | 1.40 / 2.00 / 2.60 | 47 (1978-79 to 2024-25) |
| Grand Targhee (SNOTEL) | 3 | 1.30 / 1.82 / 2.57 | 19 (2006-07 to 2024-25) |
| Grand Targhee (SNOTEL) | 7 | 2.70 / 3.20 / 4.20 | 19 (2006-07 to 2024-25) |
| Grizzly Peak (SNOTEL) | 3 | 0.80 / 1.30 / 2.00 | 45 (1980-81 to 2024-25) |
| Grizzly Peak (SNOTEL) | 7 | 1.53 / 2.30 / 3.59 | 45 (1980-81 to 2024-25) |
| Independence Pass (SNOTEL) | 3 | 0.80 / 1.10 / 1.70 | 45 (1980-81 to 2024-25) |
| Independence Pass (SNOTEL) | 7 | 1.50 / 2.00 / 2.90 | 45 (1980-81 to 2024-25) |
| Loveland Basin (SNOTEL) | 3 | 0.80 / 1.20 / 1.70 | 33 (1992-93 to 2024-25) |
| Loveland Basin (SNOTEL) | 7 | 1.60 / 2.20 / 2.99 | 33 (1992-93 to 2024-25) |
| Phillips Bench (Teton Pass) (SNOTEL) | 3 | 1.40 / 1.90 / 2.70 | 44 (1980-81 to 2024-25) |
| Phillips Bench (Teton Pass) (SNOTEL) | 7 | 2.70 / 3.40 / 4.40 | 44 (1980-81 to 2024-25) |
| Snowbird (SNOTEL) | 3 | 1.80 / 2.80 / 3.67 | 36 (1989-90 to 2024-25) |
| Snowbird (SNOTEL) | 7 | 3.57 / 4.90 / 5.89 | 36 (1989-90 to 2024-25) |
| Tower (Buffalo Pass) (SNOTEL) | 3 | 1.70 / 2.55 / 3.40 | 46 (1979-80 to 2024-25) |
| Tower (Buffalo Pass) (SNOTEL) | 7 | 3.40 / 4.70 / 6.00 | 46 (1979-80 to 2024-25) |

## Missed windows (recall), 3-day windows, all events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=46: shown 8, split 13, missed 25 (17% / 28% / 54%) | n=15 too few: shown 4, split 5, missed 6 | n=31: shown 4, split 8, missed 19 (13% / 26% / 61%) | n=7 too few: shown 1, split 2, missed 4 |
| notable | 3 | Jackson | n=33: shown 12, split 1, missed 20 (36% / 3% / 61%) | n=11 too few: shown 6, split 0, missed 5 | n=22: shown 6, split 1, missed 15 (27% / 5% / 68%) | n=6 too few: shown 2, split 0, missed 4 |
| notable | 3 | Utah | n=34: shown 11, split 5, missed 18 (32% / 15% / 53%) | n=8 too few: shown 0, split 1, missed 7 | n=26: shown 11, split 4, missed 11 (42% / 15% / 42%) | n=4 too few: shown 2, split 1, missed 1 |
| notable | 5 | Colorado | n=46: shown 6, split 11, missed 29 (13% / 24% / 63%) | n=15 too few: shown 3, split 6, missed 6 | n=31: shown 3, split 5, missed 23 (10% / 16% / 74%) | n=7 too few: shown 1, split 1, missed 5 |
| notable | 5 | Jackson | n=32: shown 11, split 1, missed 20 (34% / 3% / 62%) | n=10 too few: shown 4, split 0, missed 6 | n=22: shown 7, split 1, missed 14 (32% / 5% / 64%) | n=6 too few: shown 2, split 0, missed 4 |
| notable | 5 | Utah | n=33: shown 11, split 2, missed 20 (33% / 6% / 61%) | n=7 too few: shown 0, split 0, missed 7 | n=26: shown 11, split 2, missed 13 (42% / 8% / 50%) | n=4 too few: shown 1, split 1, missed 2 |
| notable | 7 | Colorado | n=46: shown 4, split 10, missed 32 (9% / 22% / 70%) | n=15 too few: shown 3, split 5, missed 7 | n=31: shown 1, split 5, missed 25 (3% / 16% / 81%) | n=7 too few: shown 0, split 0, missed 7 |
| notable | 7 | Jackson | n=33: shown 6, split 2, missed 25 (18% / 6% / 76%) | n=11 too few: shown 5, split 0, missed 6 | n=22: shown 1, split 2, missed 19 (5% / 9% / 86%) | n=6 too few: shown 2, split 0, missed 4 |
| notable | 7 | Utah | n=34: shown 6, split 7, missed 21 (18% / 21% / 62%) | n=8 too few: shown 0, split 0, missed 8 | n=26: shown 6, split 7, missed 13 (23% / 27% / 50%) | n=4 too few: shown 1, split 0, missed 3 |
| rare | 3 | Colorado | n=24: shown 0, split 5, missed 19 (0% / 21% / 79%) | n=7 too few: shown 0, split 3, missed 4 | n=17 too few: shown 0, split 2, missed 15 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 3 | Jackson | n=11 too few: shown 7, split 0, missed 4 | n=4 too few: shown 3, split 0, missed 1 | n=7 too few: shown 4, split 0, missed 3 | n=1 too few: shown 0, split 1, missed 0 |
| rare | 3 | Utah | n=13 too few: shown 3, split 0, missed 10 | n=2 too few: shown 0, split 0, missed 2 | n=11 too few: shown 3, split 0, missed 8 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 5 | Colorado | n=24: shown 0, split 3, missed 21 (0% / 12% / 88%) | n=7 too few: shown 0, split 2, missed 5 | n=17 too few: shown 0, split 1, missed 16 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 5 | Jackson | n=10 too few: shown 2, split 1, missed 7 | n=3 too few: shown 2, split 0, missed 1 | n=7 too few: shown 0, split 1, missed 6 | n=1 too few: shown 1, split 0, missed 0 |
| rare | 5 | Utah | n=13 too few: shown 2, split 2, missed 9 | n=2 too few: shown 0, split 0, missed 2 | n=11 too few: shown 2, split 2, missed 7 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 7 | Colorado | n=24: shown 0, split 1, missed 23 (0% / 4% / 96%) | n=7 too few: shown 0, split 1, missed 6 | n=17 too few: shown 0, split 0, missed 17 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 7 | Jackson | n=11 too few: shown 2, split 0, missed 9 | n=4 too few: shown 2, split 0, missed 2 | n=7 too few: shown 0, split 0, missed 7 | n=1 too few: shown 0, split 0, missed 1 |
| rare | 7 | Utah | n=13 too few: shown 1, split 3, missed 9 | n=2 too few: shown 0, split 0, missed 2 | n=11 too few: shown 1, split 3, missed 7 | n=3 too few: shown 0, split 0, missed 3 |
| very rare | 3 | Colorado | n=8 too few: shown 0, split 0, missed 8 | n=2 too few: shown 0, split 0, missed 2 | n=6 too few: shown 0, split 0, missed 6 | none |
| very rare | 3 | Jackson | n=3 too few: shown 0, split 0, missed 3 | n=1 too few: shown 0, split 0, missed 1 | n=2 too few: shown 0, split 0, missed 2 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 3 | Utah | n=4 too few: shown 1, split 0, missed 3 | none | n=4 too few: shown 1, split 0, missed 3 | n=2 too few: shown 0, split 0, missed 2 |
| very rare | 5 | Colorado | n=8 too few: shown 0, split 0, missed 8 | n=2 too few: shown 0, split 0, missed 2 | n=6 too few: shown 0, split 0, missed 6 | none |
| very rare | 5 | Jackson | n=3 too few: shown 0, split 0, missed 3 | n=1 too few: shown 0, split 0, missed 1 | n=2 too few: shown 0, split 0, missed 2 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 5 | Utah | n=4 too few: shown 0, split 0, missed 4 | none | n=4 too few: shown 0, split 0, missed 4 | n=2 too few: shown 0, split 0, missed 2 |
| very rare | 7 | Colorado | n=8 too few: shown 0, split 0, missed 8 | n=2 too few: shown 0, split 0, missed 2 | n=6 too few: shown 0, split 0, missed 6 | none |
| very rare | 7 | Jackson | n=3 too few: shown 0, split 0, missed 3 | n=1 too few: shown 0, split 0, missed 1 | n=2 too few: shown 0, split 0, missed 2 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 7 | Utah | n=4 too few: shown 0, split 0, missed 4 | none | n=4 too few: shown 0, split 0, missed 4 | n=2 too few: shown 0, split 0, missed 2 |

## Missed windows (recall), 3-day windows, without edge events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=42: shown 8, split 12, missed 22 (19% / 29% / 52%) | n=15 too few: shown 4, split 5, missed 6 | n=27: shown 4, split 7, missed 16 (15% / 26% / 59%) | n=6 too few: shown 1, split 2, missed 3 |
| notable | 3 | Jackson | n=30: shown 11, split 1, missed 18 (37% / 3% / 60%) | n=11 too few: shown 6, split 0, missed 5 | n=19 too few: shown 5, split 1, missed 13 | n=5 too few: shown 1, split 0, missed 4 |
| notable | 3 | Utah | n=32: shown 10, split 5, missed 17 (31% / 16% / 53%) | n=8 too few: shown 0, split 1, missed 7 | n=24: shown 10, split 4, missed 10 (42% / 17% / 42%) | n=4 too few: shown 2, split 1, missed 1 |
| notable | 5 | Colorado | n=42: shown 6, split 11, missed 25 (14% / 26% / 60%) | n=15 too few: shown 3, split 6, missed 6 | n=27: shown 3, split 5, missed 19 (11% / 19% / 70%) | n=6 too few: shown 1, split 1, missed 4 |
| notable | 5 | Jackson | n=29: shown 10, split 1, missed 18 (34% / 3% / 62%) | n=10 too few: shown 4, split 0, missed 6 | n=19 too few: shown 6, split 1, missed 12 | n=5 too few: shown 2, split 0, missed 3 |
| notable | 5 | Utah | n=31: shown 10, split 2, missed 19 (32% / 6% / 61%) | n=7 too few: shown 0, split 0, missed 7 | n=24: shown 10, split 2, missed 12 (42% / 8% / 50%) | n=4 too few: shown 1, split 1, missed 2 |
| notable | 7 | Colorado | n=42: shown 4, split 10, missed 28 (10% / 24% / 67%) | n=15 too few: shown 3, split 5, missed 7 | n=27: shown 1, split 5, missed 21 (4% / 19% / 78%) | n=6 too few: shown 0, split 0, missed 6 |
| notable | 7 | Jackson | n=30: shown 6, split 2, missed 22 (20% / 7% / 73%) | n=11 too few: shown 5, split 0, missed 6 | n=19 too few: shown 1, split 2, missed 16 | n=5 too few: shown 1, split 0, missed 4 |
| notable | 7 | Utah | n=32: shown 7, split 6, missed 19 (22% / 19% / 59%) | n=8 too few: shown 0, split 0, missed 8 | n=24: shown 7, split 6, missed 11 (29% / 25% / 46%) | n=4 too few: shown 1, split 0, missed 3 |
| rare | 3 | Colorado | n=23: shown 0, split 5, missed 18 (0% / 22% / 78%) | n=7 too few: shown 0, split 3, missed 4 | n=16 too few: shown 0, split 2, missed 14 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 3 | Jackson | n=11 too few: shown 7, split 0, missed 4 | n=4 too few: shown 3, split 0, missed 1 | n=7 too few: shown 4, split 0, missed 3 | n=1 too few: shown 0, split 1, missed 0 |
| rare | 3 | Utah | n=13 too few: shown 3, split 0, missed 10 | n=2 too few: shown 0, split 0, missed 2 | n=11 too few: shown 3, split 0, missed 8 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 5 | Colorado | n=23: shown 0, split 3, missed 20 (0% / 13% / 87%) | n=7 too few: shown 0, split 2, missed 5 | n=16 too few: shown 0, split 1, missed 15 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 5 | Jackson | n=10 too few: shown 2, split 1, missed 7 | n=3 too few: shown 2, split 0, missed 1 | n=7 too few: shown 0, split 1, missed 6 | n=1 too few: shown 1, split 0, missed 0 |
| rare | 5 | Utah | n=13 too few: shown 2, split 2, missed 9 | n=2 too few: shown 0, split 0, missed 2 | n=11 too few: shown 2, split 2, missed 7 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 7 | Colorado | n=23: shown 0, split 1, missed 22 (0% / 4% / 96%) | n=7 too few: shown 0, split 1, missed 6 | n=16 too few: shown 0, split 0, missed 16 | n=3 too few: shown 0, split 0, missed 3 |
| rare | 7 | Jackson | n=11 too few: shown 2, split 0, missed 9 | n=4 too few: shown 2, split 0, missed 2 | n=7 too few: shown 0, split 0, missed 7 | n=1 too few: shown 0, split 0, missed 1 |
| rare | 7 | Utah | n=13 too few: shown 1, split 3, missed 9 | n=2 too few: shown 0, split 0, missed 2 | n=11 too few: shown 1, split 3, missed 7 | n=3 too few: shown 0, split 0, missed 3 |
| very rare | 3 | Colorado | n=8 too few: shown 0, split 0, missed 8 | n=2 too few: shown 0, split 0, missed 2 | n=6 too few: shown 0, split 0, missed 6 | none |
| very rare | 3 | Jackson | n=3 too few: shown 0, split 0, missed 3 | n=1 too few: shown 0, split 0, missed 1 | n=2 too few: shown 0, split 0, missed 2 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 3 | Utah | n=4 too few: shown 1, split 0, missed 3 | none | n=4 too few: shown 1, split 0, missed 3 | n=2 too few: shown 0, split 0, missed 2 |
| very rare | 5 | Colorado | n=8 too few: shown 0, split 0, missed 8 | n=2 too few: shown 0, split 0, missed 2 | n=6 too few: shown 0, split 0, missed 6 | none |
| very rare | 5 | Jackson | n=3 too few: shown 0, split 0, missed 3 | n=1 too few: shown 0, split 0, missed 1 | n=2 too few: shown 0, split 0, missed 2 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 5 | Utah | n=4 too few: shown 0, split 0, missed 4 | none | n=4 too few: shown 0, split 0, missed 4 | n=2 too few: shown 0, split 0, missed 2 |
| very rare | 7 | Colorado | n=8 too few: shown 0, split 0, missed 8 | n=2 too few: shown 0, split 0, missed 2 | n=6 too few: shown 0, split 0, missed 6 | none |
| very rare | 7 | Jackson | n=3 too few: shown 0, split 0, missed 3 | n=1 too few: shown 0, split 0, missed 1 | n=2 too few: shown 0, split 0, missed 2 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 7 | Utah | n=4 too few: shown 0, split 0, missed 4 | none | n=4 too few: shown 0, split 0, missed 4 | n=2 too few: shown 0, split 0, missed 2 |

### Missed windows (recall), 3-day windows, per series (ungrouped, edge events included)

| series | threshold | lead | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) | notable | 3 | 11 shown, 17 missed | 0 shown, 7 missed | 11 shown, 10 missed | 2 shown, 2 missed |
| Alta-Collins (stake) | notable | 5 | 10 shown, 18 missed | 0 shown, 7 missed | 10 shown, 11 missed | 1 shown, 3 missed |
| Alta-Collins (stake) | notable | 7 | 5 shown, 23 missed | 0 shown, 7 missed | 5 shown, 16 missed | 1 shown, 3 missed |
| Alta-Collins (stake) | rare | 3 | 2 shown, 9 missed | 0 shown, 2 missed | 2 shown, 7 missed | 0 shown, 3 missed |
| Alta-Collins (stake) | rare | 5 | 1 shown, 10 missed | 0 shown, 2 missed | 1 shown, 8 missed | 0 shown, 3 missed |
| Alta-Collins (stake) | rare | 7 | 0 shown, 11 missed | 0 shown, 2 missed | 0 shown, 9 missed | 0 shown, 3 missed |
| Alta-Collins (stake) | very rare | 3 | 1 shown, 3 missed | none | 1 shown, 3 missed | 0 shown, 1 missed |
| Alta-Collins (stake) | very rare | 5 | 0 shown, 4 missed | none | 0 shown, 4 missed | 0 shown, 1 missed |
| Alta-Collins (stake) | very rare | 7 | 0 shown, 4 missed | none | 0 shown, 4 missed | 0 shown, 1 missed |
| Berthoud Summit (SNOTEL) | notable | 3 | 6 shown, 17 missed | 2 shown, 5 missed | 4 shown, 12 missed | 1 shown, 2 missed |
| Berthoud Summit (SNOTEL) | notable | 5 | 7 shown, 16 missed | 3 shown, 4 missed | 4 shown, 12 missed | 0 shown, 3 missed |
| Berthoud Summit (SNOTEL) | notable | 7 | 4 shown, 19 missed | 2 shown, 5 missed | 2 shown, 14 missed | 0 shown, 3 missed |
| Berthoud Summit (SNOTEL) | rare | 3 | 3 shown, 7 missed | 1 shown, 3 missed | 2 shown, 4 missed | 0 shown, 2 missed |
| Berthoud Summit (SNOTEL) | rare | 5 | 0 shown, 10 missed | 0 shown, 4 missed | 0 shown, 6 missed | 0 shown, 2 missed |
| Berthoud Summit (SNOTEL) | rare | 7 | 0 shown, 10 missed | 0 shown, 4 missed | 0 shown, 6 missed | 0 shown, 2 missed |
| Berthoud Summit (SNOTEL) | very rare | 3 | 0 shown, 5 missed | 0 shown, 1 missed | 0 shown, 4 missed | none |
| Berthoud Summit (SNOTEL) | very rare | 5 | 0 shown, 5 missed | 0 shown, 1 missed | 0 shown, 4 missed | none |
| Berthoud Summit (SNOTEL) | very rare | 7 | 0 shown, 5 missed | 0 shown, 1 missed | 0 shown, 4 missed | none |
| Copper Mountain (SNOTEL) | notable | 3 | 12 shown, 5 missed | 4 shown, 0 missed | 8 shown, 5 missed | 0 shown, 2 missed |
| Copper Mountain (SNOTEL) | notable | 5 | 8 shown, 9 missed | 3 shown, 1 missed | 5 shown, 8 missed | 0 shown, 2 missed |
| Copper Mountain (SNOTEL) | notable | 7 | 4 shown, 13 missed | 0 shown, 4 missed | 4 shown, 9 missed | 0 shown, 2 missed |
| Copper Mountain (SNOTEL) | rare | 3 | 1 shown, 7 missed | 1 shown, 3 missed | 0 shown, 4 missed | 0 shown, 1 missed |
| Copper Mountain (SNOTEL) | rare | 5 | 1 shown, 7 missed | 1 shown, 3 missed | 0 shown, 4 missed | 0 shown, 1 missed |
| Copper Mountain (SNOTEL) | rare | 7 | 0 shown, 8 missed | 0 shown, 4 missed | 0 shown, 4 missed | 0 shown, 1 missed |
| Copper Mountain (SNOTEL) | very rare | 3 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | none |
| Copper Mountain (SNOTEL) | very rare | 5 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | none |
| Copper Mountain (SNOTEL) | very rare | 7 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | none |
| Grand Targhee (SNOTEL) | notable | 3 | 7 shown, 16 missed | 3 shown, 4 missed | 4 shown, 12 missed | 1 shown, 2 missed |
| Grand Targhee (SNOTEL) | notable | 5 | 10 shown, 13 missed | 2 shown, 5 missed | 8 shown, 8 missed | 1 shown, 2 missed |
| Grand Targhee (SNOTEL) | notable | 7 | 6 shown, 17 missed | 3 shown, 4 missed | 3 shown, 13 missed | 1 shown, 2 missed |
| Grand Targhee (SNOTEL) | rare | 3 | 4 shown, 2 missed | 2 shown, 0 missed | 2 shown, 2 missed | 0 shown, 1 missed |
| Grand Targhee (SNOTEL) | rare | 5 | 2 shown, 4 missed | 1 shown, 1 missed | 1 shown, 3 missed | 1 shown, 0 missed |
| Grand Targhee (SNOTEL) | rare | 7 | 1 shown, 5 missed | 1 shown, 1 missed | 0 shown, 4 missed | 0 shown, 1 missed |
| Grand Targhee (SNOTEL) | very rare | 3 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | 0 shown, 1 missed |
| Grand Targhee (SNOTEL) | very rare | 5 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | 0 shown, 1 missed |
| Grand Targhee (SNOTEL) | very rare | 7 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | 0 shown, 1 missed |
| Grizzly Peak (SNOTEL) | notable | 3 | 10 shown, 9 missed | 4 shown, 4 missed | 6 shown, 5 missed | 0 shown, 2 missed |
| Grizzly Peak (SNOTEL) | notable | 5 | 8 shown, 11 missed | 3 shown, 5 missed | 5 shown, 6 missed | 1 shown, 1 missed |
| Grizzly Peak (SNOTEL) | notable | 7 | 9 shown, 10 missed | 4 shown, 4 missed | 5 shown, 6 missed | 0 shown, 2 missed |
| Grizzly Peak (SNOTEL) | rare | 3 | 0 shown, 7 missed | 0 shown, 2 missed | 0 shown, 5 missed | 0 shown, 1 missed |
| Grizzly Peak (SNOTEL) | rare | 5 | 0 shown, 7 missed | 0 shown, 2 missed | 0 shown, 5 missed | 0 shown, 1 missed |
| Grizzly Peak (SNOTEL) | rare | 7 | 0 shown, 7 missed | 0 shown, 2 missed | 0 shown, 5 missed | 0 shown, 1 missed |
| Grizzly Peak (SNOTEL) | very rare | 3 | 0 shown, 1 missed | 0 shown, 1 missed | none | none |
| Grizzly Peak (SNOTEL) | very rare | 5 | 0 shown, 1 missed | 0 shown, 1 missed | none | none |
| Grizzly Peak (SNOTEL) | very rare | 7 | 0 shown, 1 missed | 0 shown, 1 missed | none | none |
| Independence Pass (SNOTEL) | notable | 3 | 11 shown, 6 missed | 5 shown, 0 missed | 6 shown, 6 missed | 1 shown, 1 missed |
| Independence Pass (SNOTEL) | notable | 5 | 8 shown, 9 missed | 4 shown, 1 missed | 4 shown, 8 missed | 1 shown, 1 missed |
| Independence Pass (SNOTEL) | notable | 7 | 4 shown, 13 missed | 2 shown, 3 missed | 2 shown, 10 missed | 0 shown, 2 missed |
| Independence Pass (SNOTEL) | rare | 3 | 1 shown, 6 missed | 1 shown, 0 missed | 0 shown, 6 missed | none |
| Independence Pass (SNOTEL) | rare | 5 | 2 shown, 5 missed | 1 shown, 0 missed | 1 shown, 5 missed | none |
| Independence Pass (SNOTEL) | rare | 7 | 1 shown, 6 missed | 1 shown, 0 missed | 0 shown, 6 missed | none |
| Independence Pass (SNOTEL) | very rare | 3 | 0 shown, 1 missed | none | 0 shown, 1 missed | none |
| Independence Pass (SNOTEL) | very rare | 5 | 0 shown, 1 missed | none | 0 shown, 1 missed | none |
| Independence Pass (SNOTEL) | very rare | 7 | 0 shown, 1 missed | none | 0 shown, 1 missed | none |
| Loveland Basin (SNOTEL) | notable | 3 | 8 shown, 10 missed | 3 shown, 5 missed | 5 shown, 5 missed | 0 shown, 2 missed |
| Loveland Basin (SNOTEL) | notable | 5 | 5 shown, 13 missed | 2 shown, 6 missed | 3 shown, 7 missed | 1 shown, 1 missed |
| Loveland Basin (SNOTEL) | notable | 7 | 5 shown, 13 missed | 2 shown, 6 missed | 3 shown, 7 missed | 0 shown, 2 missed |
| Loveland Basin (SNOTEL) | rare | 3 | 1 shown, 5 missed | 0 shown, 2 missed | 1 shown, 3 missed | none |
| Loveland Basin (SNOTEL) | rare | 5 | 0 shown, 6 missed | 0 shown, 2 missed | 0 shown, 4 missed | none |
| Loveland Basin (SNOTEL) | rare | 7 | 0 shown, 6 missed | 0 shown, 2 missed | 0 shown, 4 missed | none |
| Loveland Basin (SNOTEL) | very rare | 3 | none | none | none | none |
| Loveland Basin (SNOTEL) | very rare | 5 | none | none | none | none |
| Loveland Basin (SNOTEL) | very rare | 7 | none | none | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 3 | 11 shown, 13 missed | 4 shown, 3 missed | 7 shown, 10 missed | 2 shown, 3 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 5 | 8 shown, 15 missed | 3 shown, 3 missed | 5 shown, 12 missed | 2 shown, 3 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 7 | 4 shown, 20 missed | 3 shown, 4 missed | 1 shown, 16 missed | 2 shown, 3 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 3 | 5 shown, 2 missed | 2 shown, 1 missed | 3 shown, 1 missed | 1 shown, 0 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 5 | 2 shown, 4 missed | 2 shown, 0 missed | 0 shown, 4 missed | 1 shown, 0 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 7 | 2 shown, 5 missed | 2 shown, 1 missed | 0 shown, 4 missed | 0 shown, 1 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 3 | 0 shown, 1 missed | none | 0 shown, 1 missed | 0 shown, 1 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 5 | 0 shown, 1 missed | none | 0 shown, 1 missed | 0 shown, 1 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 7 | 0 shown, 1 missed | none | 0 shown, 1 missed | 0 shown, 1 missed |
| Snowbird (SNOTEL) | notable | 3 | 14 shown, 15 missed | 1 shown, 5 missed | 13 shown, 10 missed | 3 shown, 1 missed |
| Snowbird (SNOTEL) | notable | 5 | 12 shown, 16 missed | 0 shown, 5 missed | 12 shown, 11 missed | 2 shown, 2 missed |
| Snowbird (SNOTEL) | notable | 7 | 13 shown, 16 missed | 0 shown, 6 missed | 13 shown, 10 missed | 1 shown, 3 missed |
| Snowbird (SNOTEL) | rare | 3 | 3 shown, 8 missed | 0 shown, 2 missed | 3 shown, 6 missed | 0 shown, 2 missed |
| Snowbird (SNOTEL) | rare | 5 | 4 shown, 7 missed | 0 shown, 2 missed | 4 shown, 5 missed | 0 shown, 2 missed |
| Snowbird (SNOTEL) | rare | 7 | 4 shown, 7 missed | 0 shown, 2 missed | 4 shown, 5 missed | 0 shown, 2 missed |
| Snowbird (SNOTEL) | very rare | 3 | none | none | none | 0 shown, 2 missed |
| Snowbird (SNOTEL) | very rare | 5 | none | none | none | 0 shown, 2 missed |
| Snowbird (SNOTEL) | very rare | 7 | none | none | none | 0 shown, 2 missed |
| Tower (Buffalo Pass) (SNOTEL) | notable | 3 | 5 shown, 24 missed | 1 shown, 8 missed | 4 shown, 16 missed | 1 shown, 5 missed |
| Tower (Buffalo Pass) (SNOTEL) | notable | 5 | 2 shown, 27 missed | 0 shown, 9 missed | 2 shown, 18 missed | 2 shown, 4 missed |
| Tower (Buffalo Pass) (SNOTEL) | notable | 7 | 3 shown, 26 missed | 0 shown, 9 missed | 3 shown, 17 missed | 0 shown, 6 missed |
| Tower (Buffalo Pass) (SNOTEL) | rare | 3 | 1 shown, 16 missed | 0 shown, 5 missed | 1 shown, 11 missed | 0 shown, 2 missed |
| Tower (Buffalo Pass) (SNOTEL) | rare | 5 | 0 shown, 17 missed | 0 shown, 5 missed | 0 shown, 12 missed | 0 shown, 2 missed |
| Tower (Buffalo Pass) (SNOTEL) | rare | 7 | 0 shown, 17 missed | 0 shown, 5 missed | 0 shown, 12 missed | 0 shown, 2 missed |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 3 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 5 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 7 | 0 shown, 2 missed | 0 shown, 1 missed | 0 shown, 1 missed | none |

## False alerts, 3-day windows, all events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=34: hit 9, split 10, false 15 (26% / 29% / 44%) | n=17 too few: hit 4, split 6, false 7 | n=17 too few: hit 5, split 4, false 8 | n=4 too few: hit 1, split 1, false 2 |
| notable | 3 | Jackson | n=20: hit 8, split 5, false 7 (40% / 25% / 35%) | n=7 too few: hit 1, split 4, false 2 | n=13 too few: hit 7, split 1, false 5 | n=2 too few: hit 2, split 0, false 0 |
| notable | 3 | Utah | n=20: hit 12, split 2, false 6 (60% / 10% / 30%) | n=2 too few: hit 0, split 1, false 1 | n=18 too few: hit 12, split 1, false 5 | n=7 too few: hit 2, split 0, false 5 |
| notable | 5 | Colorado | n=33: hit 6, split 12, false 15 (18% / 36% / 45%) | n=13 too few: hit 2, split 6, false 5 | n=20: hit 4, split 6, false 10 (20% / 30% / 50%) | n=6 too few: hit 1, split 0, false 5 |
| notable | 5 | Jackson | n=16 too few: hit 6, split 2, false 8 | n=6 too few: hit 2, split 1, false 3 | n=10 too few: hit 4, split 1, false 5 | n=3 too few: hit 2, split 0, false 1 |
| notable | 5 | Utah | n=22: hit 13, split 1, false 8 (59% / 5% / 36%) | n=1 too few: hit 0, split 0, false 1 | n=21: hit 13, split 1, false 7 (62% / 5% / 33%) | n=4 too few: hit 2, split 0, false 2 |
| notable | 6 | Colorado | n=35: hit 6, split 8, false 21 (17% / 23% / 60%) | n=16 too few: hit 2, split 5, false 9 | n=19 too few: hit 4, split 3, false 12 | n=4 too few: hit 1, split 0, false 3 |
| notable | 6 | Jackson | n=18 too few: hit 5, split 3, false 10 | n=7 too few: hit 1, split 2, false 4 | n=11 too few: hit 4, split 1, false 6 | n=4 too few: hit 2, split 0, false 2 |
| notable | 6 | Utah | n=25: hit 14, split 1, false 10 (56% / 4% / 40%) | n=2 too few: hit 0, split 0, false 2 | n=23: hit 14, split 1, false 8 (61% / 4% / 35%) | n=5 too few: hit 1, split 0, false 4 |
| notable | 7 | Colorado | n=33: hit 8, split 7, false 18 (24% / 21% / 55%) | n=15 too few: hit 3, split 4, false 8 | n=18 too few: hit 5, split 3, false 10 | n=4 too few: hit 0, split 1, false 3 |
| notable | 7 | Jackson | n=16 too few: hit 5, split 4, false 7 | n=6 too few: hit 1, split 3, false 2 | n=10 too few: hit 4, split 1, false 5 | n=2 too few: hit 1, split 0, false 1 |
| notable | 7 | Utah | n=22: hit 8, split 4, false 10 (36% / 18% / 45%) | n=4 too few: hit 1, split 0, false 3 | n=18 too few: hit 7, split 4, false 7 | n=4 too few: hit 1, split 0, false 3 |
| rare | 3 | Colorado | n=19 too few: hit 5, split 2, false 12 | n=12 too few: hit 2, split 2, false 8 | n=7 too few: hit 3, split 0, false 4 | none |
| rare | 3 | Jackson | n=10 too few: hit 2, split 5, false 3 | n=5 too few: hit 1, split 2, false 2 | n=5 too few: hit 1, split 3, false 1 | n=1 too few: hit 1, split 0, false 0 |
| rare | 3 | Utah | n=5 too few: hit 2, split 1, false 2 | none | n=5 too few: hit 2, split 1, false 2 | n=1 too few: hit 1, split 0, false 0 |
| rare | 5 | Colorado | n=15 too few: hit 3, split 1, false 11 | n=8 too few: hit 1, split 1, false 6 | n=7 too few: hit 2, split 0, false 5 | none |
| rare | 5 | Jackson | n=9 too few: hit 3, split 1, false 5 | n=4 too few: hit 1, split 0, false 3 | n=5 too few: hit 2, split 1, false 2 | none |
| rare | 5 | Utah | n=8 too few: hit 4, split 0, false 4 | n=1 too few: hit 0, split 0, false 1 | n=7 too few: hit 4, split 0, false 3 | none |
| rare | 6 | Colorado | n=19 too few: hit 1, split 0, false 18 | n=10 too few: hit 0, split 0, false 10 | n=9 too few: hit 1, split 0, false 8 | none |
| rare | 6 | Jackson | n=6 too few: hit 2, split 1, false 3 | n=5 too few: hit 1, split 1, false 3 | n=1 too few: hit 1, split 0, false 0 | none |
| rare | 6 | Utah | n=9 too few: hit 2, split 1, false 6 | n=1 too few: hit 0, split 0, false 1 | n=8 too few: hit 2, split 1, false 5 | n=1 too few: hit 0, split 1, false 0 |
| rare | 7 | Colorado | n=16 too few: hit 3, split 0, false 13 | n=9 too few: hit 2, split 0, false 7 | n=7 too few: hit 1, split 0, false 6 | n=1 too few: hit 0, split 0, false 1 |
| rare | 7 | Jackson | n=9 too few: hit 1, split 2, false 6 | n=6 too few: hit 1, split 1, false 4 | n=3 too few: hit 0, split 1, false 2 | n=1 too few: hit 1, split 0, false 0 |
| rare | 7 | Utah | n=8 too few: hit 3, split 1, false 4 | n=1 too few: hit 0, split 0, false 1 | n=7 too few: hit 3, split 1, false 3 | n=1 too few: hit 0, split 0, false 1 |
| very rare | 3 | Colorado | n=6 too few: hit 0, split 1, false 5 | n=4 too few: hit 0, split 0, false 4 | n=2 too few: hit 0, split 1, false 1 | none |
| very rare | 3 | Jackson | none | none | none | none |
| very rare | 3 | Utah | n=2 too few: hit 0, split 1, false 1 | none | n=2 too few: hit 0, split 1, false 1 | none |
| very rare | 5 | Colorado | n=2 too few: hit 0, split 0, false 2 | n=2 too few: hit 0, split 0, false 2 | none | none |
| very rare | 5 | Jackson | n=1 too few: hit 0, split 0, false 1 | n=1 too few: hit 0, split 0, false 1 | none | none |
| very rare | 5 | Utah | n=3 too few: hit 0, split 0, false 3 | none | n=3 too few: hit 0, split 0, false 3 | none |
| very rare | 6 | Colorado | n=4 too few: hit 0, split 0, false 4 | n=3 too few: hit 0, split 0, false 3 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 6 | Jackson | n=3 too few: hit 0, split 0, false 3 | n=3 too few: hit 0, split 0, false 3 | none | none |
| very rare | 6 | Utah | n=5 too few: hit 0, split 0, false 5 | n=1 too few: hit 0, split 0, false 1 | n=4 too few: hit 0, split 0, false 4 | none |
| very rare | 7 | Colorado | n=4 too few: hit 0, split 0, false 4 | n=3 too few: hit 0, split 0, false 3 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 7 | Jackson | n=3 too few: hit 0, split 0, false 3 | n=2 too few: hit 0, split 0, false 2 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 7 | Utah | n=4 too few: hit 0, split 1, false 3 | none | n=4 too few: hit 0, split 1, false 3 | none |

## False alerts, 3-day windows, without edge events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=31: hit 8, split 10, false 13 (26% / 32% / 42%) | n=16 too few: hit 3, split 6, false 7 | n=15 too few: hit 5, split 4, false 6 | n=4 too few: hit 1, split 1, false 2 |
| notable | 3 | Jackson | n=20: hit 8, split 5, false 7 (40% / 25% / 35%) | n=7 too few: hit 1, split 4, false 2 | n=13 too few: hit 7, split 1, false 5 | n=2 too few: hit 2, split 0, false 0 |
| notable | 3 | Utah | n=20: hit 12, split 2, false 6 (60% / 10% / 30%) | n=2 too few: hit 0, split 1, false 1 | n=18 too few: hit 12, split 1, false 5 | n=7 too few: hit 2, split 0, false 5 |
| notable | 5 | Colorado | n=33: hit 6, split 12, false 15 (18% / 36% / 45%) | n=13 too few: hit 2, split 6, false 5 | n=20: hit 4, split 6, false 10 (20% / 30% / 50%) | n=6 too few: hit 1, split 0, false 5 |
| notable | 5 | Jackson | n=16 too few: hit 6, split 2, false 8 | n=6 too few: hit 2, split 1, false 3 | n=10 too few: hit 4, split 1, false 5 | n=3 too few: hit 2, split 0, false 1 |
| notable | 5 | Utah | n=22: hit 13, split 1, false 8 (59% / 5% / 36%) | n=1 too few: hit 0, split 0, false 1 | n=21: hit 13, split 1, false 7 (62% / 5% / 33%) | n=4 too few: hit 2, split 0, false 2 |
| notable | 6 | Colorado | n=34: hit 6, split 8, false 20 (18% / 24% / 59%) | n=15 too few: hit 2, split 5, false 8 | n=19 too few: hit 4, split 3, false 12 | n=4 too few: hit 1, split 0, false 3 |
| notable | 6 | Jackson | n=17 too few: hit 5, split 3, false 9 | n=7 too few: hit 1, split 2, false 4 | n=10 too few: hit 4, split 1, false 5 | n=3 too few: hit 1, split 0, false 2 |
| notable | 6 | Utah | n=23: hit 13, split 1, false 9 (57% / 4% / 39%) | n=2 too few: hit 0, split 0, false 2 | n=21: hit 13, split 1, false 7 (62% / 5% / 33%) | n=5 too few: hit 1, split 0, false 4 |
| notable | 7 | Colorado | n=31: hit 8, split 7, false 16 (26% / 23% / 52%) | n=13 too few: hit 3, split 4, false 6 | n=18 too few: hit 5, split 3, false 10 | n=3 too few: hit 0, split 1, false 2 |
| notable | 7 | Jackson | n=15 too few: hit 5, split 4, false 6 | n=5 too few: hit 1, split 3, false 1 | n=10 too few: hit 4, split 1, false 5 | n=2 too few: hit 1, split 0, false 1 |
| notable | 7 | Utah | n=20: hit 8, split 4, false 8 (40% / 20% / 40%) | n=4 too few: hit 1, split 0, false 3 | n=16 too few: hit 7, split 4, false 5 | n=4 too few: hit 1, split 0, false 3 |
| rare | 3 | Colorado | n=17 too few: hit 4, split 2, false 11 | n=11 too few: hit 1, split 2, false 8 | n=6 too few: hit 3, split 0, false 3 | none |
| rare | 3 | Jackson | n=10 too few: hit 2, split 5, false 3 | n=5 too few: hit 1, split 2, false 2 | n=5 too few: hit 1, split 3, false 1 | n=1 too few: hit 1, split 0, false 0 |
| rare | 3 | Utah | n=5 too few: hit 2, split 1, false 2 | none | n=5 too few: hit 2, split 1, false 2 | n=1 too few: hit 1, split 0, false 0 |
| rare | 5 | Colorado | n=15 too few: hit 3, split 1, false 11 | n=8 too few: hit 1, split 1, false 6 | n=7 too few: hit 2, split 0, false 5 | none |
| rare | 5 | Jackson | n=9 too few: hit 3, split 1, false 5 | n=4 too few: hit 1, split 0, false 3 | n=5 too few: hit 2, split 1, false 2 | none |
| rare | 5 | Utah | n=8 too few: hit 4, split 0, false 4 | n=1 too few: hit 0, split 0, false 1 | n=7 too few: hit 4, split 0, false 3 | none |
| rare | 6 | Colorado | n=18 too few: hit 1, split 0, false 17 | n=9 too few: hit 0, split 0, false 9 | n=9 too few: hit 1, split 0, false 8 | none |
| rare | 6 | Jackson | n=6 too few: hit 2, split 1, false 3 | n=5 too few: hit 1, split 1, false 3 | n=1 too few: hit 1, split 0, false 0 | none |
| rare | 6 | Utah | n=9 too few: hit 2, split 1, false 6 | n=1 too few: hit 0, split 0, false 1 | n=8 too few: hit 2, split 1, false 5 | n=1 too few: hit 0, split 1, false 0 |
| rare | 7 | Colorado | n=15 too few: hit 3, split 0, false 12 | n=8 too few: hit 2, split 0, false 6 | n=7 too few: hit 1, split 0, false 6 | n=1 too few: hit 0, split 0, false 1 |
| rare | 7 | Jackson | n=8 too few: hit 1, split 2, false 5 | n=5 too few: hit 1, split 1, false 3 | n=3 too few: hit 0, split 1, false 2 | n=1 too few: hit 1, split 0, false 0 |
| rare | 7 | Utah | n=8 too few: hit 3, split 1, false 4 | n=1 too few: hit 0, split 0, false 1 | n=7 too few: hit 3, split 1, false 3 | n=1 too few: hit 0, split 0, false 1 |
| very rare | 3 | Colorado | n=6 too few: hit 0, split 1, false 5 | n=4 too few: hit 0, split 0, false 4 | n=2 too few: hit 0, split 1, false 1 | none |
| very rare | 3 | Jackson | none | none | none | none |
| very rare | 3 | Utah | n=2 too few: hit 0, split 1, false 1 | none | n=2 too few: hit 0, split 1, false 1 | none |
| very rare | 5 | Colorado | n=2 too few: hit 0, split 0, false 2 | n=2 too few: hit 0, split 0, false 2 | none | none |
| very rare | 5 | Jackson | n=1 too few: hit 0, split 0, false 1 | n=1 too few: hit 0, split 0, false 1 | none | none |
| very rare | 5 | Utah | n=3 too few: hit 0, split 0, false 3 | none | n=3 too few: hit 0, split 0, false 3 | none |
| very rare | 6 | Colorado | n=4 too few: hit 0, split 0, false 4 | n=3 too few: hit 0, split 0, false 3 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 6 | Jackson | n=3 too few: hit 0, split 0, false 3 | n=3 too few: hit 0, split 0, false 3 | none | none |
| very rare | 6 | Utah | n=5 too few: hit 0, split 0, false 5 | n=1 too few: hit 0, split 0, false 1 | n=4 too few: hit 0, split 0, false 4 | none |
| very rare | 7 | Colorado | n=4 too few: hit 0, split 0, false 4 | n=3 too few: hit 0, split 0, false 3 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 7 | Jackson | n=3 too few: hit 0, split 0, false 3 | n=2 too few: hit 0, split 0, false 2 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 7 | Utah | n=4 too few: hit 0, split 1, false 3 | none | n=4 too few: hit 0, split 1, false 3 | none |

### False alerts, 3-day windows, per series (ungrouped, edge events included)

| series | threshold | lead | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) | notable | 3 | 14 hit, 6 false | 0 hit, 2 false | 14 hit, 4 false | 2 hit, 4 false |
| Alta-Collins (stake) | notable | 5 | 8 hit, 5 false | 0 hit, 1 false | 8 hit, 4 false | 1 hit, 2 false |
| Alta-Collins (stake) | notable | 6 | 10 hit, 8 false | 0 hit, 2 false | 10 hit, 6 false | 1 hit, 2 false |
| Alta-Collins (stake) | notable | 7 | 12 hit, 10 false | 0 hit, 1 false | 12 hit, 9 false | 1 hit, 2 false |
| Alta-Collins (stake) | rare | 3 | 2 hit, 1 false | none | 2 hit, 1 false | none |
| Alta-Collins (stake) | rare | 5 | 1 hit, 2 false | none | 1 hit, 2 false | none |
| Alta-Collins (stake) | rare | 6 | 1 hit, 6 false | 0 hit, 1 false | 1 hit, 5 false | 1 hit, 0 false |
| Alta-Collins (stake) | rare | 7 | 2 hit, 7 false | 0 hit, 1 false | 2 hit, 6 false | none |
| Alta-Collins (stake) | very rare | 3 | 1 hit, 0 false | none | 1 hit, 0 false | none |
| Alta-Collins (stake) | very rare | 5 | none | none | none | none |
| Alta-Collins (stake) | very rare | 6 | 0 hit, 1 false | none | 0 hit, 1 false | none |
| Alta-Collins (stake) | very rare | 7 | 1 hit, 0 false | none | 1 hit, 0 false | none |
| Berthoud Summit (SNOTEL) | notable | 3 | 10 hit, 8 false | 3 hit, 4 false | 7 hit, 4 false | 0 hit, 2 false |
| Berthoud Summit (SNOTEL) | notable | 5 | 7 hit, 14 false | 3 hit, 2 false | 4 hit, 12 false | 0 hit, 3 false |
| Berthoud Summit (SNOTEL) | notable | 6 | 7 hit, 14 false | 2 hit, 2 false | 5 hit, 12 false | 0 hit, 1 false |
| Berthoud Summit (SNOTEL) | notable | 7 | 6 hit, 8 false | 1 hit, 2 false | 5 hit, 6 false | 1 hit, 3 false |
| Berthoud Summit (SNOTEL) | rare | 3 | 4 hit, 3 false | 1 hit, 2 false | 3 hit, 1 false | none |
| Berthoud Summit (SNOTEL) | rare | 5 | 1 hit, 3 false | 0 hit, 1 false | 1 hit, 2 false | none |
| Berthoud Summit (SNOTEL) | rare | 6 | 0 hit, 8 false | 0 hit, 1 false | 0 hit, 7 false | none |
| Berthoud Summit (SNOTEL) | rare | 7 | 1 hit, 6 false | 0 hit, 1 false | 1 hit, 5 false | 0 hit, 2 false |
| Berthoud Summit (SNOTEL) | very rare | 3 | none | none | none | none |
| Berthoud Summit (SNOTEL) | very rare | 5 | none | none | none | none |
| Berthoud Summit (SNOTEL) | very rare | 6 | 0 hit, 1 false | none | 0 hit, 1 false | none |
| Berthoud Summit (SNOTEL) | very rare | 7 | 0 hit, 1 false | none | 0 hit, 1 false | none |
| Copper Mountain (SNOTEL) | notable | 3 | 10 hit, 18 false | 3 hit, 13 false | 7 hit, 5 false | none |
| Copper Mountain (SNOTEL) | notable | 5 | 8 hit, 19 false | 3 hit, 10 false | 5 hit, 9 false | 0 hit, 1 false |
| Copper Mountain (SNOTEL) | notable | 6 | 7 hit, 22 false | 2 hit, 11 false | 5 hit, 11 false | 0 hit, 1 false |
| Copper Mountain (SNOTEL) | notable | 7 | 7 hit, 16 false | 4 hit, 7 false | 3 hit, 9 false | 1 hit, 1 false |
| Copper Mountain (SNOTEL) | rare | 3 | 2 hit, 9 false | 1 hit, 6 false | 1 hit, 3 false | none |
| Copper Mountain (SNOTEL) | rare | 5 | 1 hit, 4 false | 1 hit, 4 false | none | none |
| Copper Mountain (SNOTEL) | rare | 6 | 0 hit, 6 false | 0 hit, 6 false | none | none |
| Copper Mountain (SNOTEL) | rare | 7 | 1 hit, 4 false | 1 hit, 2 false | 0 hit, 2 false | none |
| Copper Mountain (SNOTEL) | very rare | 3 | 1 hit, 4 false | 0 hit, 4 false | 1 hit, 0 false | none |
| Copper Mountain (SNOTEL) | very rare | 5 | 0 hit, 2 false | 0 hit, 2 false | none | none |
| Copper Mountain (SNOTEL) | very rare | 6 | 0 hit, 2 false | 0 hit, 2 false | none | none |
| Copper Mountain (SNOTEL) | very rare | 7 | 0 hit, 2 false | 0 hit, 2 false | none | none |
| Grand Targhee (SNOTEL) | notable | 3 | 9 hit, 9 false | 3 hit, 4 false | 6 hit, 5 false | 1 hit, 0 false |
| Grand Targhee (SNOTEL) | notable | 5 | 6 hit, 9 false | 2 hit, 3 false | 4 hit, 6 false | 0 hit, 1 false |
| Grand Targhee (SNOTEL) | notable | 6 | 8 hit, 13 false | 2 hit, 6 false | 6 hit, 7 false | 1 hit, 1 false |
| Grand Targhee (SNOTEL) | notable | 7 | 9 hit, 14 false | 2 hit, 4 false | 7 hit, 10 false | 1 hit, 0 false |
| Grand Targhee (SNOTEL) | rare | 3 | 5 hit, 5 false | 2 hit, 3 false | 3 hit, 2 false | 1 hit, 0 false |
| Grand Targhee (SNOTEL) | rare | 5 | 3 hit, 4 false | 1 hit, 3 false | 2 hit, 1 false | none |
| Grand Targhee (SNOTEL) | rare | 6 | 2 hit, 5 false | 1 hit, 5 false | 1 hit, 0 false | none |
| Grand Targhee (SNOTEL) | rare | 7 | 2 hit, 8 false | 1 hit, 5 false | 1 hit, 3 false | none |
| Grand Targhee (SNOTEL) | very rare | 3 | none | none | none | none |
| Grand Targhee (SNOTEL) | very rare | 5 | 0 hit, 1 false | 0 hit, 1 false | none | none |
| Grand Targhee (SNOTEL) | very rare | 6 | 0 hit, 4 false | 0 hit, 4 false | none | none |
| Grand Targhee (SNOTEL) | very rare | 7 | 0 hit, 4 false | 0 hit, 2 false | 0 hit, 2 false | none |
| Grizzly Peak (SNOTEL) | notable | 3 | 11 hit, 11 false | 4 hit, 7 false | 7 hit, 4 false | 0 hit, 2 false |
| Grizzly Peak (SNOTEL) | notable | 5 | 10 hit, 17 false | 4 hit, 4 false | 6 hit, 13 false | 0 hit, 3 false |
| Grizzly Peak (SNOTEL) | notable | 6 | 6 hit, 14 false | 2 hit, 4 false | 4 hit, 10 false | 1 hit, 1 false |
| Grizzly Peak (SNOTEL) | notable | 7 | 5 hit, 12 false | 1 hit, 2 false | 4 hit, 10 false | 1 hit, 4 false |
| Grizzly Peak (SNOTEL) | rare | 3 | 1 hit, 6 false | 0 hit, 5 false | 1 hit, 1 false | none |
| Grizzly Peak (SNOTEL) | rare | 5 | 0 hit, 5 false | 0 hit, 2 false | 0 hit, 3 false | none |
| Grizzly Peak (SNOTEL) | rare | 6 | 0 hit, 3 false | 0 hit, 2 false | 0 hit, 1 false | none |
| Grizzly Peak (SNOTEL) | rare | 7 | 0 hit, 6 false | 0 hit, 2 false | 0 hit, 4 false | 0 hit, 2 false |
| Grizzly Peak (SNOTEL) | very rare | 3 | none | none | none | none |
| Grizzly Peak (SNOTEL) | very rare | 5 | none | none | none | none |
| Grizzly Peak (SNOTEL) | very rare | 6 | 0 hit, 1 false | 0 hit, 1 false | none | none |
| Grizzly Peak (SNOTEL) | very rare | 7 | none | none | none | none |
| Independence Pass (SNOTEL) | notable | 3 | 8 hit, 13 false | 3 hit, 10 false | 5 hit, 3 false | 1 hit, 1 false |
| Independence Pass (SNOTEL) | notable | 5 | 9 hit, 13 false | 6 hit, 7 false | 3 hit, 6 false | 1 hit, 2 false |
| Independence Pass (SNOTEL) | notable | 6 | 5 hit, 13 false | 2 hit, 10 false | 3 hit, 3 false | none |
| Independence Pass (SNOTEL) | notable | 7 | 8 hit, 11 false | 6 hit, 9 false | 2 hit, 2 false | 0 hit, 2 false |
| Independence Pass (SNOTEL) | rare | 3 | 3 hit, 11 false | 1 hit, 9 false | 2 hit, 2 false | none |
| Independence Pass (SNOTEL) | rare | 5 | 2 hit, 11 false | 1 hit, 7 false | 1 hit, 4 false | none |
| Independence Pass (SNOTEL) | rare | 6 | 1 hit, 10 false | 0 hit, 8 false | 1 hit, 2 false | none |
| Independence Pass (SNOTEL) | rare | 7 | 2 hit, 9 false | 2 hit, 7 false | 0 hit, 2 false | none |
| Independence Pass (SNOTEL) | very rare | 3 | 0 hit, 2 false | 0 hit, 1 false | 0 hit, 1 false | none |
| Independence Pass (SNOTEL) | very rare | 5 | 0 hit, 1 false | 0 hit, 1 false | none | none |
| Independence Pass (SNOTEL) | very rare | 6 | 0 hit, 3 false | 0 hit, 3 false | none | none |
| Independence Pass (SNOTEL) | very rare | 7 | 0 hit, 3 false | 0 hit, 3 false | none | none |
| Loveland Basin (SNOTEL) | notable | 3 | 8 hit, 14 false | 4 hit, 7 false | 4 hit, 7 false | 0 hit, 2 false |
| Loveland Basin (SNOTEL) | notable | 5 | 5 hit, 22 false | 2 hit, 6 false | 3 hit, 16 false | 0 hit, 3 false |
| Loveland Basin (SNOTEL) | notable | 6 | 6 hit, 14 false | 2 hit, 4 false | 4 hit, 10 false | 1 hit, 1 false |
| Loveland Basin (SNOTEL) | notable | 7 | 4 hit, 13 false | 2 hit, 1 false | 2 hit, 12 false | 1 hit, 4 false |
| Loveland Basin (SNOTEL) | rare | 3 | 2 hit, 8 false | 0 hit, 7 false | 2 hit, 1 false | none |
| Loveland Basin (SNOTEL) | rare | 5 | 0 hit, 6 false | 0 hit, 3 false | 0 hit, 3 false | none |
| Loveland Basin (SNOTEL) | rare | 6 | 0 hit, 6 false | 0 hit, 3 false | 0 hit, 3 false | none |
| Loveland Basin (SNOTEL) | rare | 7 | 0 hit, 7 false | 0 hit, 2 false | 0 hit, 5 false | 0 hit, 2 false |
| Loveland Basin (SNOTEL) | very rare | 3 | 0 hit, 1 false | none | 0 hit, 1 false | none |
| Loveland Basin (SNOTEL) | very rare | 5 | none | none | none | none |
| Loveland Basin (SNOTEL) | very rare | 6 | 0 hit, 1 false | 0 hit, 1 false | none | none |
| Loveland Basin (SNOTEL) | very rare | 7 | 0 hit, 2 false | 0 hit, 1 false | 0 hit, 1 false | none |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 3 | 11 hit, 7 false | 3 hit, 3 false | 8 hit, 4 false | 1 hit, 0 false |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 5 | 6 hit, 6 false | 1 hit, 3 false | 5 hit, 3 false | 3 hit, 0 false |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 6 | 7 hit, 8 false | 3 hit, 3 false | 4 hit, 5 false | 2 hit, 1 false |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 7 | 9 hit, 9 false | 3 hit, 3 false | 6 hit, 6 false | 2 hit, 1 false |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 3 | 6 hit, 3 false | 2 hit, 1 false | 4 hit, 2 false | none |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 5 | 2 hit, 5 false | 0 hit, 2 false | 2 hit, 3 false | none |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 6 | 3 hit, 3 false | 3 hit, 3 false | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 7 | 2 hit, 5 false | 2 hit, 2 false | 0 hit, 3 false | 1 hit, 0 false |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 3 | none | none | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 5 | none | none | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 6 | 0 hit, 2 false | 0 hit, 2 false | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 7 | 0 hit, 3 false | 0 hit, 2 false | 0 hit, 1 false | none |
| Snowbird (SNOTEL) | notable | 3 | 13 hit, 7 false | 1 hit, 2 false | 12 hit, 5 false | 1 hit, 4 false |
| Snowbird (SNOTEL) | notable | 5 | 15 hit, 10 false | 0 hit, 1 false | 15 hit, 9 false | 4 hit, 1 false |
| Snowbird (SNOTEL) | notable | 6 | 17 hit, 9 false | 0 hit, 2 false | 17 hit, 7 false | 1 hit, 3 false |
| Snowbird (SNOTEL) | notable | 7 | 18 hit, 11 false | 1 hit, 3 false | 17 hit, 8 false | 1 hit, 4 false |
| Snowbird (SNOTEL) | rare | 3 | 3 hit, 2 false | none | 3 hit, 2 false | 1 hit, 0 false |
| Snowbird (SNOTEL) | rare | 5 | 5 hit, 4 false | 0 hit, 1 false | 5 hit, 3 false | none |
| Snowbird (SNOTEL) | rare | 6 | 3 hit, 6 false | 0 hit, 1 false | 3 hit, 5 false | 0 hit, 1 false |
| Snowbird (SNOTEL) | rare | 7 | 6 hit, 7 false | 0 hit, 1 false | 6 hit, 6 false | 0 hit, 1 false |
| Snowbird (SNOTEL) | very rare | 3 | 0 hit, 2 false | none | 0 hit, 2 false | none |
| Snowbird (SNOTEL) | very rare | 5 | 0 hit, 3 false | none | 0 hit, 3 false | none |
| Snowbird (SNOTEL) | very rare | 6 | 0 hit, 5 false | 0 hit, 1 false | 0 hit, 4 false | none |
| Snowbird (SNOTEL) | very rare | 7 | 0 hit, 6 false | none | 0 hit, 6 false | none |
| Tower (Buffalo Pass) (SNOTEL) | notable | 3 | 6 hit, 3 false | 1 hit, 0 false | 5 hit, 3 false | 1 hit, 1 false |
| Tower (Buffalo Pass) (SNOTEL) | notable | 5 | 5 hit, 6 false | none | 5 hit, 6 false | 2 hit, 0 false |
| Tower (Buffalo Pass) (SNOTEL) | notable | 6 | 2 hit, 10 false | 0 hit, 2 false | 2 hit, 8 false | 1 hit, 1 false |
| Tower (Buffalo Pass) (SNOTEL) | notable | 7 | 6 hit, 11 false | 0 hit, 1 false | 6 hit, 10 false | 1 hit, 0 false |
| Tower (Buffalo Pass) (SNOTEL) | rare | 3 | 2 hit, 0 false | 1 hit, 0 false | 1 hit, 0 false | none |
| Tower (Buffalo Pass) (SNOTEL) | rare | 5 | none | none | none | none |
| Tower (Buffalo Pass) (SNOTEL) | rare | 6 | 0 hit, 2 false | 0 hit, 1 false | 0 hit, 1 false | none |
| Tower (Buffalo Pass) (SNOTEL) | rare | 7 | none | none | none | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 3 | none | none | none | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 5 | none | none | none | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 6 | none | none | none | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 7 | none | none | none | none |

## Missed windows (recall), 7-day windows, all events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=24: shown 1, split 4, missed 19 (4% / 17% / 79%) | n=7 too few: shown 1, split 2, missed 4 | n=17 too few: shown 0, split 2, missed 15 | n=2 too few: shown 0, split 0, missed 2 |
| notable | 3 | Jackson | n=14 too few: shown 6, split 2, missed 6 | n=6 too few: shown 3, split 1, missed 2 | n=8 too few: shown 3, split 1, missed 4 | n=1 too few: shown 1, split 0, missed 0 |
| notable | 3 | Utah | n=16 too few: shown 6, split 0, missed 10 | n=3 too few: shown 0, split 0, missed 3 | n=13 too few: shown 6, split 0, missed 7 | n=2 too few: shown 0, split 0, missed 2 |
| rare | 3 | Colorado | n=13 too few: shown 0, split 2, missed 11 | n=4 too few: shown 0, split 1, missed 3 | n=9 too few: shown 0, split 1, missed 8 | n=1 too few: shown 0, split 0, missed 1 |
| rare | 3 | Jackson | n=7 too few: shown 3, split 0, missed 4 | n=3 too few: shown 2, split 0, missed 1 | n=4 too few: shown 1, split 0, missed 3 | n=1 too few: shown 0, split 1, missed 0 |
| rare | 3 | Utah | n=11 too few: shown 1, split 0, missed 10 | n=2 too few: shown 0, split 0, missed 2 | n=9 too few: shown 1, split 0, missed 8 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 3 | Colorado | n=4 too few: shown 0, split 0, missed 4 | n=2 too few: shown 0, split 0, missed 2 | n=2 too few: shown 0, split 0, missed 2 | none |
| very rare | 3 | Jackson | n=1 too few: shown 0, split 0, missed 1 | none | n=1 too few: shown 0, split 0, missed 1 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 3 | Utah | n=1 too few: shown 0, split 0, missed 1 | none | n=1 too few: shown 0, split 0, missed 1 | n=1 too few: shown 0, split 0, missed 1 |

## Missed windows (recall), 7-day windows, without edge events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=23: shown 1, split 4, missed 18 (4% / 17% / 78%) | n=7 too few: shown 1, split 2, missed 4 | n=16 too few: shown 0, split 2, missed 14 | n=2 too few: shown 0, split 0, missed 2 |
| notable | 3 | Jackson | n=14 too few: shown 6, split 1, missed 7 | n=6 too few: shown 3, split 0, missed 3 | n=8 too few: shown 3, split 1, missed 4 | n=1 too few: shown 1, split 0, missed 0 |
| notable | 3 | Utah | n=15 too few: shown 6, split 0, missed 9 | n=3 too few: shown 0, split 0, missed 3 | n=12 too few: shown 6, split 0, missed 6 | n=2 too few: shown 0, split 0, missed 2 |
| rare | 3 | Colorado | n=13 too few: shown 0, split 2, missed 11 | n=4 too few: shown 0, split 1, missed 3 | n=9 too few: shown 0, split 1, missed 8 | n=1 too few: shown 0, split 0, missed 1 |
| rare | 3 | Jackson | n=7 too few: shown 3, split 0, missed 4 | n=3 too few: shown 2, split 0, missed 1 | n=4 too few: shown 1, split 0, missed 3 | n=1 too few: shown 0, split 1, missed 0 |
| rare | 3 | Utah | n=10 too few: shown 1, split 0, missed 9 | n=2 too few: shown 0, split 0, missed 2 | n=8 too few: shown 1, split 0, missed 7 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 3 | Colorado | n=4 too few: shown 0, split 0, missed 4 | n=2 too few: shown 0, split 0, missed 2 | n=2 too few: shown 0, split 0, missed 2 | none |
| very rare | 3 | Jackson | n=1 too few: shown 0, split 0, missed 1 | none | n=1 too few: shown 0, split 0, missed 1 | n=1 too few: shown 0, split 0, missed 1 |
| very rare | 3 | Utah | n=1 too few: shown 0, split 0, missed 1 | none | n=1 too few: shown 0, split 0, missed 1 | n=1 too few: shown 0, split 0, missed 1 |

### Missed windows (recall), 7-day windows, per series (ungrouped, edge events included)

| series | threshold | lead | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) | notable | 3 | 5 shown, 10 missed | 0 shown, 3 missed | 5 shown, 7 missed | 0 shown, 2 missed |
| Alta-Collins (stake) | rare | 3 | 1 shown, 9 missed | 0 shown, 2 missed | 1 shown, 7 missed | 0 shown, 1 missed |
| Alta-Collins (stake) | very rare | 3 | 0 shown, 1 missed | none | 0 shown, 1 missed | none |
| Berthoud Summit (SNOTEL) | notable | 3 | 1 shown, 9 missed | 0 shown, 3 missed | 1 shown, 6 missed | 0 shown, 1 missed |
| Berthoud Summit (SNOTEL) | rare | 3 | 0 shown, 5 missed | 0 shown, 1 missed | 0 shown, 4 missed | none |
| Berthoud Summit (SNOTEL) | very rare | 3 | 0 shown, 2 missed | none | 0 shown, 2 missed | none |
| Copper Mountain (SNOTEL) | notable | 3 | 3 shown, 5 missed | 1 shown, 2 missed | 2 shown, 3 missed | 0 shown, 1 missed |
| Copper Mountain (SNOTEL) | rare | 3 | 0 shown, 5 missed | 0 shown, 2 missed | 0 shown, 3 missed | none |
| Copper Mountain (SNOTEL) | very rare | 3 | 0 shown, 1 missed | 0 shown, 1 missed | none | none |
| Grand Targhee (SNOTEL) | notable | 3 | 3 shown, 6 missed | 2 shown, 2 missed | 1 shown, 4 missed | none |
| Grand Targhee (SNOTEL) | rare | 3 | 0 shown, 3 missed | 0 shown, 1 missed | 0 shown, 2 missed | 0 shown, 1 missed |
| Grand Targhee (SNOTEL) | very rare | 3 | 0 shown, 1 missed | none | 0 shown, 1 missed | none |
| Grizzly Peak (SNOTEL) | notable | 3 | 2 shown, 6 missed | 1 shown, 1 missed | 1 shown, 5 missed | 0 shown, 1 missed |
| Grizzly Peak (SNOTEL) | rare | 3 | 0 shown, 5 missed | 0 shown, 1 missed | 0 shown, 4 missed | none |
| Grizzly Peak (SNOTEL) | very rare | 3 | 0 shown, 1 missed | none | 0 shown, 1 missed | none |
| Independence Pass (SNOTEL) | notable | 3 | 1 shown, 10 missed | 1 shown, 2 missed | 0 shown, 8 missed | none |
| Independence Pass (SNOTEL) | rare | 3 | 1 shown, 2 missed | 1 shown, 0 missed | 0 shown, 2 missed | none |
| Independence Pass (SNOTEL) | very rare | 3 | none | none | none | none |
| Loveland Basin (SNOTEL) | notable | 3 | 3 shown, 5 missed | 2 shown, 1 missed | 1 shown, 4 missed | none |
| Loveland Basin (SNOTEL) | rare | 3 | 0 shown, 2 missed | none | 0 shown, 2 missed | none |
| Loveland Basin (SNOTEL) | very rare | 3 | none | none | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 3 | 7 shown, 4 missed | 3 shown, 1 missed | 4 shown, 3 missed | 1 shown, 0 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 3 | 3 shown, 1 missed | 2 shown, 0 missed | 1 shown, 1 missed | 1 shown, 0 missed |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 3 | none | none | none | 0 shown, 1 missed |
| Snowbird (SNOTEL) | notable | 3 | 6 shown, 7 missed | 0 shown, 3 missed | 6 shown, 4 missed | 0 shown, 2 missed |
| Snowbird (SNOTEL) | rare | 3 | 0 shown, 5 missed | 0 shown, 1 missed | 0 shown, 4 missed | 0 shown, 1 missed |
| Snowbird (SNOTEL) | very rare | 3 | none | none | none | 0 shown, 1 missed |
| Tower (Buffalo Pass) (SNOTEL) | notable | 3 | 2 shown, 13 missed | 0 shown, 4 missed | 2 shown, 9 missed | 0 shown, 2 missed |
| Tower (Buffalo Pass) (SNOTEL) | rare | 3 | 1 shown, 7 missed | 0 shown, 2 missed | 1 shown, 5 missed | 0 shown, 1 missed |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 3 | 0 shown, 1 missed | 0 shown, 1 missed | none | none |

## False alerts, 7-day windows, all events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=22: hit 3, split 4, false 15 (14% / 18% / 68%) | n=11 too few: hit 2, split 2, false 7 | n=11 too few: hit 1, split 2, false 8 | n=1 too few: hit 0, split 0, false 1 |
| notable | 3 | Jackson | n=10 too few: hit 2, split 5, false 3 | n=5 too few: hit 1, split 3, false 1 | n=5 too few: hit 1, split 2, false 2 | n=1 too few: hit 1, split 0, false 0 |
| notable | 3 | Utah | n=9 too few: hit 4, split 2, false 3 | n=1 too few: hit 0, split 0, false 1 | n=8 too few: hit 4, split 2, false 2 | n=3 too few: hit 0, split 0, false 3 |
| rare | 3 | Colorado | n=8 too few: hit 1, split 1, false 6 | n=5 too few: hit 1, split 1, false 3 | n=3 too few: hit 0, split 0, false 3 | none |
| rare | 3 | Jackson | n=6 too few: hit 0, split 2, false 4 | n=4 too few: hit 0, split 1, false 3 | n=2 too few: hit 0, split 1, false 1 | n=1 too few: hit 1, split 0, false 0 |
| rare | 3 | Utah | n=6 too few: hit 0, split 1, false 5 | none | n=6 too few: hit 0, split 1, false 5 | none |
| very rare | 3 | Colorado | n=4 too few: hit 0, split 0, false 4 | n=3 too few: hit 0, split 0, false 3 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 3 | Jackson | n=2 too few: hit 0, split 0, false 2 | n=1 too few: hit 0, split 0, false 1 | n=1 too few: hit 0, split 0, false 1 | n=1 too few: hit 1, split 0, false 0 |
| very rare | 3 | Utah | n=3 too few: hit 0, split 0, false 3 | none | n=3 too few: hit 0, split 0, false 3 | none |

## False alerts, 7-day windows, without edge events

| threshold | lead | region | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| notable | 3 | Colorado | n=22: hit 3, split 4, false 15 (14% / 18% / 68%) | n=11 too few: hit 2, split 2, false 7 | n=11 too few: hit 1, split 2, false 8 | n=1 too few: hit 0, split 0, false 1 |
| notable | 3 | Jackson | n=10 too few: hit 2, split 5, false 3 | n=5 too few: hit 1, split 3, false 1 | n=5 too few: hit 1, split 2, false 2 | n=1 too few: hit 1, split 0, false 0 |
| notable | 3 | Utah | n=9 too few: hit 4, split 2, false 3 | n=1 too few: hit 0, split 0, false 1 | n=8 too few: hit 4, split 2, false 2 | n=3 too few: hit 0, split 0, false 3 |
| rare | 3 | Colorado | n=8 too few: hit 1, split 1, false 6 | n=5 too few: hit 1, split 1, false 3 | n=3 too few: hit 0, split 0, false 3 | none |
| rare | 3 | Jackson | n=6 too few: hit 0, split 2, false 4 | n=4 too few: hit 0, split 1, false 3 | n=2 too few: hit 0, split 1, false 1 | n=1 too few: hit 1, split 0, false 0 |
| rare | 3 | Utah | n=6 too few: hit 0, split 1, false 5 | none | n=6 too few: hit 0, split 1, false 5 | none |
| very rare | 3 | Colorado | n=4 too few: hit 0, split 0, false 4 | n=3 too few: hit 0, split 0, false 3 | n=1 too few: hit 0, split 0, false 1 | none |
| very rare | 3 | Jackson | n=2 too few: hit 0, split 0, false 2 | n=1 too few: hit 0, split 0, false 1 | n=1 too few: hit 0, split 0, false 1 | n=1 too few: hit 1, split 0, false 0 |
| very rare | 3 | Utah | n=3 too few: hit 0, split 0, false 3 | none | n=3 too few: hit 0, split 0, false 3 | none |

### False alerts, 7-day windows, per series (ungrouped, edge events included)

| series | threshold | lead | runs 2020-21 to 2024-25 (headline) | older Blend (runs before 2022-07-19) | post-patch through 2024-25 | 2025-26 (stress test, held out) |
|---|---|---|---|---|---|---|
| Alta-Collins (stake) | notable | 3 | 16 hit, 13 false | 0 hit, 3 false | 16 hit, 10 false | 0 hit, 2 false |
| Alta-Collins (stake) | rare | 3 | 5 hit, 2 false | none | 5 hit, 2 false | none |
| Alta-Collins (stake) | very rare | 3 | 0 hit, 3 false | none | 0 hit, 3 false | none |
| Berthoud Summit (SNOTEL) | notable | 3 | 2 hit, 8 false | 1 hit, 3 false | 1 hit, 5 false | 0 hit, 1 false |
| Berthoud Summit (SNOTEL) | rare | 3 | 0 hit, 1 false | none | 0 hit, 1 false | none |
| Berthoud Summit (SNOTEL) | very rare | 3 | none | none | none | none |
| Copper Mountain (SNOTEL) | notable | 3 | 3 hit, 13 false | 3 hit, 7 false | 0 hit, 6 false | none |
| Copper Mountain (SNOTEL) | rare | 3 | 1 hit, 3 false | 1 hit, 3 false | none | none |
| Copper Mountain (SNOTEL) | very rare | 3 | 0 hit, 3 false | 0 hit, 3 false | none | none |
| Grand Targhee (SNOTEL) | notable | 3 | 5 hit, 7 false | 4 hit, 2 false | 1 hit, 5 false | none |
| Grand Targhee (SNOTEL) | rare | 3 | 0 hit, 7 false | 0 hit, 4 false | 0 hit, 3 false | none |
| Grand Targhee (SNOTEL) | very rare | 3 | 0 hit, 1 false | 0 hit, 1 false | none | none |
| Grizzly Peak (SNOTEL) | notable | 3 | 1 hit, 14 false | 1 hit, 5 false | 0 hit, 9 false | 0 hit, 2 false |
| Grizzly Peak (SNOTEL) | rare | 3 | 0 hit, 2 false | 0 hit, 2 false | none | none |
| Grizzly Peak (SNOTEL) | very rare | 3 | none | none | none | none |
| Independence Pass (SNOTEL) | notable | 3 | 7 hit, 10 false | 4 hit, 8 false | 3 hit, 2 false | none |
| Independence Pass (SNOTEL) | rare | 3 | 1 hit, 8 false | 1 hit, 6 false | 0 hit, 2 false | none |
| Independence Pass (SNOTEL) | very rare | 3 | 0 hit, 6 false | 0 hit, 5 false | 0 hit, 1 false | none |
| Loveland Basin (SNOTEL) | notable | 3 | 2 hit, 11 false | 2 hit, 3 false | 0 hit, 8 false | 0 hit, 1 false |
| Loveland Basin (SNOTEL) | rare | 3 | 0 hit, 3 false | 0 hit, 3 false | none | none |
| Loveland Basin (SNOTEL) | very rare | 3 | none | none | none | none |
| Phillips Bench (Teton Pass) (SNOTEL) | notable | 3 | 6 hit, 5 false | 2 hit, 4 false | 4 hit, 1 false | 1 hit, 0 false |
| Phillips Bench (Teton Pass) (SNOTEL) | rare | 3 | 3 hit, 1 false | 1 hit, 1 false | 2 hit, 0 false | 1 hit, 0 false |
| Phillips Bench (Teton Pass) (SNOTEL) | very rare | 3 | 0 hit, 2 false | 0 hit, 1 false | 0 hit, 1 false | 1 hit, 0 false |
| Snowbird (SNOTEL) | notable | 3 | 11 hit, 5 false | none | 11 hit, 5 false | 0 hit, 3 false |
| Snowbird (SNOTEL) | rare | 3 | 0 hit, 8 false | none | 0 hit, 8 false | none |
| Snowbird (SNOTEL) | very rare | 3 | 0 hit, 4 false | none | 0 hit, 4 false | none |
| Tower (Buffalo Pass) (SNOTEL) | notable | 3 | 0 hit, 2 false | none | 0 hit, 2 false | none |
| Tower (Buffalo Pass) (SNOTEL) | rare | 3 | none | none | none | none |
| Tower (Buffalo Pass) (SNOTEL) | very rare | 3 | none | none | none | none |

## Left out (not scored, not counted as missed or false)

| series | W | kind | lead | reason | notable-or-bigger left out |
|---|---|---|---|---|---|
| Grand Targhee (SNOTEL) | 3 | alert | 3 | observation gap | 2 |
| Grand Targhee (SNOTEL) | 3 | alert | 5 | observation gap | 3 |
| Grand Targhee (SNOTEL) | 7 | alert | 3 | observation gap | 1 |
| Grand Targhee (SNOTEL) | 7 | recall | 3 | paired signal over an observation gap, at notable | 1 |
| Phillips Bench (Teton Pass) (SNOTEL) | 3 | recall | 5 | no run that day | 1 |
| Snowbird (SNOTEL) | 3 | recall | 5 | no run that day | 1 |

## Storm by storm: rare and bigger

Recall: every observed cycle of at least that tier at each lead scored, with the paired signal of that lead's run (none = no signal of the run overlapped it; "over a gap" = the signal lies over a missing observation day, so the cycle is left out at the thresholds the signal reaches and missed above them).

| W | series | cycle | observed (in) | tier | edge | lead | run | signal (in) | signal tier |
|---|---|---|---|---|---|---|---|---|---|
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.10 | rare |  | 3 | 2020-11-10 | 2.54 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.10 | rare |  | 5 | 2020-11-08 | 3.78 | very rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.10 | rare |  | 7 | 2020-11-06 | 4.00 | very rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-01-27 to 2021-01-29 | 2.00 | rare |  | 3 | 2021-01-24 | 1.81 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-01-27 to 2021-01-29 | 2.00 | rare |  | 7 | 2021-01-20 | 0.36 | common |
| 3 | Berthoud Summit (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.50 | rare |  | 3 | 2021-01-31 | 0.97 | common |
| 3 | Berthoud Summit (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.50 | rare |  | 5 | 2021-01-29 | 1.04 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.50 | rare |  | 7 | 2021-01-27 | 0.58 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.40 | rare |  | 3 | 2021-01-31 | 1.14 | rare |
| 3 | Copper Mountain (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.40 | rare |  | 5 | 2021-01-29 | 1.20 | rare |
| 3 | Copper Mountain (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.40 | rare |  | 7 | 2021-01-27 | 0.70 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-04 to 2021-02-06 | 2.90 | rare |  | 3 | 2021-02-01 | 1.46 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-04 to 2021-02-06 | 2.90 | rare |  | 5 | 2021-01-30 | 1.41 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-04 to 2021-02-06 | 2.90 | rare |  | 7 | 2021-01-28 | 0.92 | common |
| 3 | Grand Targhee (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.00 | rare |  | 3 | 2021-02-08 | 1.88 | rare |
| 3 | Grand Targhee (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.00 | rare |  | 5 | 2021-02-06 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.00 | rare |  | 7 | 2021-02-04 | – | none |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.80 | rare |  | 3 | 2021-02-08 | 2.12 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.80 | rare |  | 5 | 2021-02-06 | 0.49 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.80 | rare |  | 7 | 2021-02-04 | – | none |
| 3 | Alta-Collins (stake) | 2021-02-15 to 2021-02-17 | 4.00 | rare |  | 3 | 2021-02-12 | 2.16 | common |
| 3 | Alta-Collins (stake) | 2021-02-15 to 2021-02-17 | 4.00 | rare |  | 5 | 2021-02-10 | 2.04 | common |
| 3 | Alta-Collins (stake) | 2021-02-15 to 2021-02-17 | 4.00 | rare |  | 7 | 2021-02-08 | – | none |
| 3 | Snowbird (SNOTEL) | 2021-02-15 to 2021-02-17 | 3.30 | rare |  | 3 | 2021-02-12 | 1.82 | notable |
| 3 | Snowbird (SNOTEL) | 2021-02-15 to 2021-02-17 | 3.30 | rare |  | 5 | 2021-02-10 | – | none |
| 3 | Snowbird (SNOTEL) | 2021-02-15 to 2021-02-17 | 3.30 | rare |  | 7 | 2021-02-08 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2021-03-12 to 2021-03-14 | 2.80 | very rare |  | 3 | 2021-03-09 | 1.10 | notable |
| 3 | Copper Mountain (SNOTEL) | 2021-03-12 to 2021-03-14 | 2.80 | very rare |  | 5 | 2021-03-07 | 0.64 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-03-12 to 2021-03-14 | 2.80 | very rare |  | 7 | 2021-03-05 | 0.54 | common |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-13 to 2021-03-15 | 1.70 | rare |  | 3 | 2021-03-10 | 2.37 | very rare |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-13 to 2021-03-15 | 1.70 | rare |  | 5 | 2021-03-08 | 0.97 | common |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-13 to 2021-03-15 | 1.70 | rare |  | 7 | 2021-03-06 | 0.51 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-08 to 2021-12-10 | 3.00 | rare |  | 3 | 2021-12-05 | 1.56 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-08 to 2021-12-10 | 3.00 | rare |  | 5 | 2021-12-03 | 0.89 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-08 to 2021-12-10 | 3.00 | rare |  | 7 | 2021-12-01 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.30 | rare |  | 3 | 2021-12-19 | 0.91 | notable |
| 3 | Copper Mountain (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.30 | rare |  | 5 | 2021-12-17 | 0.91 | notable |
| 3 | Copper Mountain (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.30 | rare |  | 7 | 2021-12-15 | 0.62 | common |
| 3 | Independence Pass (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.50 | rare |  | 3 | 2021-12-19 | 1.42 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.50 | rare |  | 5 | 2021-12-17 | 1.50 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.50 | rare |  | 7 | 2021-12-15 | 1.40 | rare |
| 3 | Loveland Basin (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.30 | rare |  | 3 | 2021-12-19 | 0.53 | common |
| 3 | Loveland Basin (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.30 | rare |  | 5 | 2021-12-17 | 0.42 | common |
| 3 | Loveland Basin (SNOTEL) | 2021-12-22 to 2021-12-24 | 1.30 | rare |  | 7 | 2021-12-15 | – | none |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-22 to 2021-12-24 | 2.60 | rare |  | 3 | 2021-12-19 | 0.89 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-22 to 2021-12-24 | 2.60 | rare |  | 5 | 2021-12-17 | 0.79 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-22 to 2021-12-24 | 2.60 | rare |  | 7 | 2021-12-15 | 0.35 | common |
| 3 | Grizzly Peak (SNOTEL) | 2021-12-24 to 2021-12-26 | 1.80 | rare |  | 3 | 2021-12-21 | 0.93 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2021-12-24 to 2021-12-26 | 1.80 | rare |  | 5 | 2021-12-19 | 0.53 | common |
| 3 | Grizzly Peak (SNOTEL) | 2021-12-24 to 2021-12-26 | 1.80 | rare |  | 7 | 2021-12-17 | 0.42 | common |
| 3 | Berthoud Summit (SNOTEL) | 2021-12-27 to 2021-12-29 | 1.40 | rare |  | 3 | 2021-12-24 | 0.30 | common |
| 3 | Berthoud Summit (SNOTEL) | 2021-12-27 to 2021-12-29 | 1.40 | rare |  | 5 | 2021-12-22 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2021-12-27 to 2021-12-29 | 1.40 | rare |  | 7 | 2021-12-20 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2022-01-04 to 2022-01-06 | 1.30 | rare |  | 3 | 2022-01-01 | 0.85 | notable |
| 3 | Copper Mountain (SNOTEL) | 2022-01-04 to 2022-01-06 | 1.30 | rare |  | 5 | 2021-12-30 | 0.80 | notable |
| 3 | Copper Mountain (SNOTEL) | 2022-01-04 to 2022-01-06 | 1.30 | rare |  | 7 | 2021-12-28 | 0.47 | common |
| 3 | Grizzly Peak (SNOTEL) | 2022-01-04 to 2022-01-06 | 2.00 | very rare |  | 3 | 2022-01-01 | 0.76 | common |
| 3 | Grizzly Peak (SNOTEL) | 2022-01-04 to 2022-01-06 | 2.00 | very rare |  | 5 | 2021-12-30 | 0.42 | common |
| 3 | Grizzly Peak (SNOTEL) | 2022-01-04 to 2022-01-06 | 2.00 | very rare |  | 7 | 2021-12-28 | 0.23 | common |
| 3 | Loveland Basin (SNOTEL) | 2022-01-04 to 2022-01-06 | 1.40 | rare |  | 3 | 2022-01-01 | 0.76 | common |
| 3 | Loveland Basin (SNOTEL) | 2022-01-04 to 2022-01-06 | 1.40 | rare |  | 5 | 2021-12-30 | 0.42 | common |
| 3 | Loveland Basin (SNOTEL) | 2022-01-04 to 2022-01-06 | 1.40 | rare |  | 7 | 2021-12-28 | 0.23 | common |
| 3 | Snowbird (SNOTEL) | 2022-01-04 to 2022-01-06 | 2.90 | rare |  | 3 | 2022-01-01 | 1.27 | common |
| 3 | Snowbird (SNOTEL) | 2022-01-04 to 2022-01-06 | 2.90 | rare |  | 5 | 2021-12-30 | 1.41 | common |
| 3 | Snowbird (SNOTEL) | 2022-01-04 to 2022-01-06 | 2.90 | rare |  | 7 | 2021-12-28 | 0.79 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2022-01-04 to 2022-01-06 | 5.70 | very rare |  | 3 | 2022-01-01 | 1.12 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2022-01-04 to 2022-01-06 | 5.70 | very rare |  | 5 | 2021-12-30 | 1.10 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2022-01-04 to 2022-01-06 | 5.70 | very rare |  | 7 | 2021-12-28 | 0.49 | common |
| 3 | Alta-Collins (stake) | 2022-01-05 to 2022-01-07 | 3.80 | rare |  | 3 | 2022-01-02 | 1.52 | common |
| 3 | Alta-Collins (stake) | 2022-01-05 to 2022-01-07 | 3.80 | rare |  | 5 | 2021-12-31 | 1.01 | common |
| 3 | Alta-Collins (stake) | 2022-01-05 to 2022-01-07 | 3.80 | rare |  | 7 | 2021-12-29 | 1.74 | common |
| 3 | Berthoud Summit (SNOTEL) | 2022-01-05 to 2022-01-07 | 3.00 | very rare |  | 3 | 2022-01-02 | 0.79 | common |
| 3 | Berthoud Summit (SNOTEL) | 2022-01-05 to 2022-01-07 | 3.00 | very rare |  | 5 | 2021-12-31 | 0.43 | common |
| 3 | Berthoud Summit (SNOTEL) | 2022-01-05 to 2022-01-07 | 3.00 | very rare |  | 7 | 2021-12-29 | 0.52 | common |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.70 | very rare |  | 3 | 2022-01-02 | 1.94 | rare |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.70 | very rare |  | 5 | 2021-12-31 | 1.92 | rare |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.70 | very rare |  | 7 | 2021-12-29 | 2.14 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.70 | rare |  | 3 | 2022-01-02 | 2.34 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.70 | rare |  | 5 | 2021-12-31 | 2.15 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.70 | rare |  | 7 | 2021-12-29 | 2.27 | rare |
| 3 | Alta-Collins (stake) | 2022-12-30 to 2023-01-01 | 4.47 | very rare |  | 3 | 2022-12-27 | 5.42 | very rare |
| 3 | Alta-Collins (stake) | 2022-12-30 to 2023-01-01 | 4.47 | very rare |  | 5 | 2022-12-25 | 3.49 | rare |
| 3 | Alta-Collins (stake) | 2022-12-30 to 2023-01-01 | 4.47 | very rare |  | 7 | 2022-12-23 | – | none |
| 3 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-01 | 3.10 | rare |  | 3 | 2022-12-27 | 5.56 | very rare |
| 3 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-01 | 3.10 | rare |  | 5 | 2022-12-25 | 3.67 | rare |
| 3 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-01 | 3.10 | rare |  | 7 | 2022-12-23 | 4.15 | very rare |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2022-12-30 to 2023-01-01 | 2.90 | rare |  | 3 | 2022-12-27 | 2.15 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2022-12-30 to 2023-01-01 | 2.90 | rare |  | 5 | 2022-12-25 | 1.31 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2022-12-30 to 2023-01-01 | 2.90 | rare |  | 7 | 2022-12-23 | 1.49 | common |
| 3 | Alta-Collins (stake) | 2023-01-09 to 2023-01-11 | 4.36 | very rare |  | 3 | 2023-01-06 | 1.10 | common |
| 3 | Alta-Collins (stake) | 2023-01-09 to 2023-01-11 | 4.36 | very rare |  | 5 | 2023-01-04 | 1.26 | common |
| 3 | Alta-Collins (stake) | 2023-01-09 to 2023-01-11 | 4.36 | very rare |  | 7 | 2023-01-02 | 0.50 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-09 to 2023-01-11 | 3.30 | rare |  | 3 | 2023-01-06 | 0.33 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-09 to 2023-01-11 | 3.30 | rare |  | 5 | 2023-01-04 | 0.41 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-09 to 2023-01-11 | 3.30 | rare |  | 7 | 2023-01-02 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2023-01-26 to 2023-01-28 | 1.90 | rare |  | 3 | 2023-01-23 | 0.38 | common |
| 3 | Grand Targhee (SNOTEL) | 2023-01-26 to 2023-01-28 | 1.90 | rare |  | 5 | 2023-01-21 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2023-01-26 to 2023-01-28 | 1.90 | rare |  | 7 | 2023-01-19 | – | none |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-28 to 2023-01-30 | 3.20 | rare |  | 3 | 2023-01-25 | 1.15 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-28 to 2023-01-30 | 3.20 | rare |  | 5 | 2023-01-23 | 0.74 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-28 to 2023-01-30 | 3.20 | rare |  | 7 | 2023-01-21 | 0.43 | common |
| 3 | Grand Targhee (SNOTEL) | 2023-02-19 to 2023-02-21 | 2.00 | rare |  | 3 | 2023-02-16 | 2.44 | rare |
| 3 | Grand Targhee (SNOTEL) | 2023-02-19 to 2023-02-21 | 2.00 | rare |  | 5 | 2023-02-14 | 1.59 | notable |
| 3 | Grand Targhee (SNOTEL) | 2023-02-19 to 2023-02-21 | 2.00 | rare |  | 7 | 2023-02-12 | 0.70 | common |
| 3 | Snowbird (SNOTEL) | 2023-03-04 to 2023-03-06 | 2.80 | rare |  | 3 | 2023-03-01 | 0.62 | common |
| 3 | Snowbird (SNOTEL) | 2023-03-04 to 2023-03-06 | 2.80 | rare |  | 5 | 2023-02-27 | 0.49 | common |
| 3 | Snowbird (SNOTEL) | 2023-03-04 to 2023-03-06 | 2.80 | rare |  | 7 | 2023-02-25 | 0.95 | common |
| 3 | Independence Pass (SNOTEL) | 2023-03-10 to 2023-03-12 | 1.50 | rare |  | 3 | 2023-03-07 | 0.94 | notable |
| 3 | Independence Pass (SNOTEL) | 2023-03-10 to 2023-03-12 | 1.50 | rare |  | 5 | 2023-03-05 | – | none |
| 3 | Independence Pass (SNOTEL) | 2023-03-10 to 2023-03-12 | 1.50 | rare |  | 7 | 2023-03-03 | 0.47 | common |
| 3 | Snowbird (SNOTEL) | 2023-03-22 to 2023-03-24 | 2.80 | rare |  | 3 | 2023-03-19 | 2.97 | rare |
| 3 | Snowbird (SNOTEL) | 2023-03-22 to 2023-03-24 | 2.80 | rare |  | 5 | 2023-03-17 | 3.27 | rare |
| 3 | Snowbird (SNOTEL) | 2023-03-22 to 2023-03-24 | 2.80 | rare |  | 7 | 2023-03-15 | 4.99 | very rare |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-03-22 to 2023-03-24 | 2.90 | rare |  | 3 | 2023-03-19 | 1.46 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-03-22 to 2023-03-24 | 2.90 | rare |  | 5 | 2023-03-17 | 1.45 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-03-22 to 2023-03-24 | 2.90 | rare |  | 7 | 2023-03-15 | 2.03 | notable |
| 3 | Alta-Collins (stake) | 2023-04-02 to 2023-04-04 | 3.45 | rare |  | 3 | 2023-03-30 | 2.35 | notable |
| 3 | Alta-Collins (stake) | 2023-04-02 to 2023-04-04 | 3.45 | rare |  | 5 | 2023-03-28 | 2.40 | notable |
| 3 | Alta-Collins (stake) | 2023-04-02 to 2023-04-04 | 3.45 | rare |  | 7 | 2023-03-26 | – | none |
| 3 | Snowbird (SNOTEL) | 2023-04-03 to 2023-04-05 | 2.90 | rare |  | 3 | 2023-03-31 | 2.46 | notable |
| 3 | Snowbird (SNOTEL) | 2023-04-03 to 2023-04-05 | 2.90 | rare |  | 5 | 2023-03-29 | 2.33 | notable |
| 3 | Snowbird (SNOTEL) | 2023-04-03 to 2023-04-05 | 2.90 | rare |  | 7 | 2023-03-27 | 1.82 | notable |
| 3 | Alta-Collins (stake) | 2023-12-01 to 2023-12-03 | 4.88 | very rare |  | 3 | 2023-11-28 | 1.90 | common |
| 3 | Alta-Collins (stake) | 2023-12-01 to 2023-12-03 | 4.88 | very rare |  | 5 | 2023-11-26 | 1.65 | common |
| 3 | Alta-Collins (stake) | 2023-12-01 to 2023-12-03 | 4.88 | very rare |  | 7 | 2023-11-24 | 0.45 | common |
| 3 | Berthoud Summit (SNOTEL) | 2023-12-01 to 2023-12-03 | 2.20 | very rare |  | 3 | 2023-11-28 | 0.27 | common |
| 3 | Berthoud Summit (SNOTEL) | 2023-12-01 to 2023-12-03 | 2.20 | very rare |  | 5 | 2023-11-26 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2023-12-01 to 2023-12-03 | 2.20 | very rare |  | 7 | 2023-11-24 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2023-12-01 to 2023-12-03 | 1.30 | rare |  | 3 | 2023-11-28 | 0.24 | common |
| 3 | Copper Mountain (SNOTEL) | 2023-12-01 to 2023-12-03 | 1.30 | rare |  | 5 | 2023-11-26 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2023-12-01 to 2023-12-03 | 1.30 | rare |  | 7 | 2023-11-24 | – | none |
| 3 | Snowbird (SNOTEL) | 2023-12-01 to 2023-12-03 | 3.10 | rare |  | 3 | 2023-11-28 | 1.88 | notable |
| 3 | Snowbird (SNOTEL) | 2023-12-01 to 2023-12-03 | 3.10 | rare |  | 5 | 2023-11-26 | 1.58 | common |
| 3 | Snowbird (SNOTEL) | 2023-12-01 to 2023-12-03 | 3.10 | rare |  | 7 | 2023-11-24 | 0.53 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-12-02 to 2023-12-04 | 3.30 | rare |  | 3 | 2023-11-29 | 1.15 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-12-02 to 2023-12-04 | 3.30 | rare |  | 5 | 2023-11-27 | 0.71 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-12-02 to 2023-12-04 | 3.30 | rare |  | 7 | 2023-11-25 | – | none |
| 3 | Alta-Collins (stake) | 2024-01-12 to 2024-01-14 | 4.15 | rare |  | 3 | 2024-01-09 | 4.10 | rare |
| 3 | Alta-Collins (stake) | 2024-01-12 to 2024-01-14 | 4.15 | rare |  | 5 | 2024-01-07 | 2.75 | notable |
| 3 | Alta-Collins (stake) | 2024-01-12 to 2024-01-14 | 4.15 | rare |  | 7 | 2024-01-05 | 2.13 | common |
| 3 | Copper Mountain (SNOTEL) | 2024-01-12 to 2024-01-14 | 1.20 | rare |  | 3 | 2024-01-09 | 0.92 | notable |
| 3 | Copper Mountain (SNOTEL) | 2024-01-12 to 2024-01-14 | 1.20 | rare |  | 5 | 2024-01-07 | 0.50 | common |
| 3 | Copper Mountain (SNOTEL) | 2024-01-12 to 2024-01-14 | 1.20 | rare |  | 7 | 2024-01-05 | 0.50 | common |
| 3 | Snowbird (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.90 | rare |  | 3 | 2024-01-09 | 4.05 | very rare |
| 3 | Snowbird (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.90 | rare |  | 5 | 2024-01-07 | 2.90 | rare |
| 3 | Snowbird (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.90 | rare |  | 7 | 2024-01-05 | 2.25 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.80 | rare |  | 3 | 2024-01-09 | 2.70 | rare |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.80 | rare |  | 5 | 2024-01-07 | 1.83 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.80 | rare |  | 7 | 2024-01-05 | 1.52 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-01-13 to 2024-01-15 | 2.90 | very rare |  | 3 | 2024-01-10 | 1.43 | rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-01-13 to 2024-01-15 | 2.90 | very rare |  | 5 | 2024-01-08 | 0.27 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-01-13 to 2024-01-15 | 2.90 | very rare |  | 7 | 2024-01-06 | 0.84 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.90 | rare |  | 3 | 2024-01-10 | 1.20 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.90 | rare |  | 5 | 2024-01-08 | 0.69 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.90 | rare |  | 7 | 2024-01-06 | 0.74 | common |
| 3 | Loveland Basin (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.50 | rare |  | 3 | 2024-01-10 | 1.20 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.50 | rare |  | 5 | 2024-01-08 | 0.69 | common |
| 3 | Loveland Basin (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.50 | rare |  | 7 | 2024-01-06 | 0.74 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-17 to 2024-01-19 | 2.70 | rare | edge | 3 | 2024-01-14 | 1.32 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-17 to 2024-01-19 | 2.70 | rare | edge | 5 | 2024-01-12 | 0.46 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-17 to 2024-01-19 | 2.70 | rare | edge | 7 | 2024-01-10 | 0.76 | common |
| 3 | Independence Pass (SNOTEL) | 2024-02-01 to 2024-02-03 | 1.40 | rare |  | 3 | 2024-01-29 | 0.69 | common |
| 3 | Independence Pass (SNOTEL) | 2024-02-01 to 2024-02-03 | 1.40 | rare |  | 5 | 2024-01-27 | 0.58 | common |
| 3 | Independence Pass (SNOTEL) | 2024-02-01 to 2024-02-03 | 1.40 | rare |  | 7 | 2024-01-25 | 0.38 | common |
| 3 | Alta-Collins (stake) | 2024-02-05 to 2024-02-07 | 3.60 | rare |  | 3 | 2024-02-02 | 2.39 | notable |
| 3 | Alta-Collins (stake) | 2024-02-05 to 2024-02-07 | 3.60 | rare |  | 5 | 2024-01-31 | 1.94 | common |
| 3 | Alta-Collins (stake) | 2024-02-05 to 2024-02-07 | 3.60 | rare |  | 7 | 2024-01-29 | – | none |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-05 to 2024-02-07 | 2.10 | rare |  | 3 | 2024-02-02 | 1.30 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-05 to 2024-02-07 | 2.10 | rare |  | 5 | 2024-01-31 | 1.13 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-05 to 2024-02-07 | 2.10 | rare |  | 7 | 2024-01-29 | 0.77 | common |
| 3 | Snowbird (SNOTEL) | 2024-02-05 to 2024-02-07 | 2.80 | rare |  | 3 | 2024-02-02 | 2.40 | notable |
| 3 | Snowbird (SNOTEL) | 2024-02-05 to 2024-02-07 | 2.80 | rare |  | 5 | 2024-01-31 | 1.99 | notable |
| 3 | Snowbird (SNOTEL) | 2024-02-05 to 2024-02-07 | 2.80 | rare |  | 7 | 2024-01-29 | – | none |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-02-14 to 2024-02-16 | 2.90 | rare |  | 3 | 2024-02-11 | 0.29 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-02-14 to 2024-02-16 | 2.90 | rare |  | 5 | 2024-02-09 | – | none |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-02-14 to 2024-02-16 | 2.90 | rare |  | 7 | 2024-02-07 | – | none |
| 3 | Alta-Collins (stake) | 2024-02-19 to 2024-02-21 | 3.30 | rare |  | 3 | 2024-02-16 | 1.80 | common |
| 3 | Alta-Collins (stake) | 2024-02-19 to 2024-02-21 | 3.30 | rare |  | 5 | 2024-02-14 | 1.86 | common |
| 3 | Alta-Collins (stake) | 2024-02-19 to 2024-02-21 | 3.30 | rare |  | 7 | 2024-02-12 | 1.77 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-29 to 2024-03-02 | 2.50 | rare |  | 3 | 2024-02-26 | 2.65 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-29 to 2024-03-02 | 2.50 | rare |  | 5 | 2024-02-24 | 1.65 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-29 to 2024-03-02 | 2.50 | rare |  | 7 | 2024-02-22 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2024-03-01 to 2024-03-03 | 1.90 | rare |  | 3 | 2024-02-27 | 2.38 | rare |
| 3 | Grand Targhee (SNOTEL) | 2024-03-01 to 2024-03-03 | 1.90 | rare |  | 5 | 2024-02-25 | 2.18 | rare |
| 3 | Grand Targhee (SNOTEL) | 2024-03-01 to 2024-03-03 | 1.90 | rare |  | 7 | 2024-02-23 | 1.45 | notable |
| 3 | Independence Pass (SNOTEL) | 2024-03-02 to 2024-03-04 | 1.20 | rare |  | 3 | 2024-02-28 | 0.59 | common |
| 3 | Independence Pass (SNOTEL) | 2024-03-02 to 2024-03-04 | 1.20 | rare |  | 5 | 2024-02-26 | 0.40 | common |
| 3 | Independence Pass (SNOTEL) | 2024-03-02 to 2024-03-04 | 1.20 | rare |  | 7 | 2024-02-24 | 0.36 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-12 to 2024-03-14 | 2.20 | very rare |  | 3 | 2024-03-09 | 1.74 | rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-12 to 2024-03-14 | 2.20 | very rare |  | 5 | 2024-03-07 | 1.39 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-12 to 2024-03-14 | 2.20 | very rare |  | 7 | 2024-03-05 | 1.39 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-03-12 to 2024-03-14 | 1.40 | rare |  | 3 | 2024-03-09 | 1.28 | rare |
| 3 | Loveland Basin (SNOTEL) | 2024-03-12 to 2024-03-14 | 1.40 | rare |  | 5 | 2024-03-07 | 1.01 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-03-12 to 2024-03-14 | 1.40 | rare |  | 7 | 2024-03-05 | 1.07 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.80 | rare |  | 3 | 2024-03-10 | 1.22 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.80 | rare |  | 5 | 2024-03-08 | 1.10 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.80 | rare |  | 7 | 2024-03-06 | 1.07 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-04-05 to 2024-04-07 | 2.80 | rare |  | 3 | 2024-04-02 | 2.01 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-04-05 to 2024-04-07 | 2.80 | rare |  | 5 | 2024-03-31 | 1.47 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-04-05 to 2024-04-07 | 2.80 | rare |  | 7 | 2024-03-29 | 0.83 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.50 | rare |  | 3 | 2024-11-21 | 0.78 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.50 | rare |  | 5 | 2024-11-19 | 1.33 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.50 | rare |  | 7 | 2024-11-17 | 0.40 | common |
| 3 | Copper Mountain (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.90 | very rare |  | 3 | 2024-11-21 | 0.78 | notable |
| 3 | Copper Mountain (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.90 | very rare |  | 5 | 2024-11-19 | 1.05 | notable |
| 3 | Copper Mountain (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.90 | very rare |  | 7 | 2024-11-17 | 0.32 | common |
| 3 | Independence Pass (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.70 | very rare |  | 3 | 2024-11-21 | 1.04 | notable |
| 3 | Independence Pass (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.70 | very rare |  | 5 | 2024-11-19 | 1.32 | rare |
| 3 | Independence Pass (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.70 | very rare |  | 7 | 2024-11-17 | 0.50 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.90 | rare |  | 3 | 2024-11-22 | 0.94 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.90 | rare |  | 5 | 2024-11-20 | 1.06 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.90 | rare |  | 7 | 2024-11-18 | 0.88 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.50 | rare |  | 3 | 2024-11-22 | 0.94 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.50 | rare |  | 5 | 2024-11-20 | 1.06 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.50 | rare |  | 7 | 2024-11-18 | 0.88 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-11-25 to 2024-11-27 | 3.40 | rare |  | 3 | 2024-11-22 | 1.36 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-11-25 to 2024-11-27 | 3.40 | rare |  | 5 | 2024-11-20 | 2.31 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-11-25 to 2024-11-27 | 3.40 | rare |  | 7 | 2024-11-18 | 1.96 | notable |
| 3 | Snowbird (SNOTEL) | 2024-12-26 to 2024-12-28 | 3.30 | rare |  | 3 | 2024-12-23 | 1.38 | common |
| 3 | Snowbird (SNOTEL) | 2024-12-26 to 2024-12-28 | 3.30 | rare |  | 5 | 2024-12-21 | 1.26 | common |
| 3 | Snowbird (SNOTEL) | 2024-12-26 to 2024-12-28 | 3.30 | rare |  | 7 | 2024-12-19 | 2.92 | rare |
| 3 | Alta-Collins (stake) | 2024-12-27 to 2024-12-29 | 4.68 | very rare |  | 3 | 2024-12-24 | 2.41 | notable |
| 3 | Alta-Collins (stake) | 2024-12-27 to 2024-12-29 | 4.68 | very rare |  | 5 | 2024-12-22 | 1.48 | common |
| 3 | Alta-Collins (stake) | 2024-12-27 to 2024-12-29 | 4.68 | very rare |  | 7 | 2024-12-20 | 2.37 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-12-27 to 2024-12-29 | 1.70 | rare |  | 3 | 2024-12-24 | 0.32 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-12-27 to 2024-12-29 | 1.70 | rare |  | 5 | 2024-12-22 | 0.40 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-12-27 to 2024-12-29 | 1.70 | rare |  | 7 | 2024-12-20 | 0.24 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 2.00 | rare |  | 3 | 2024-12-24 | 2.37 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 2.00 | rare |  | 5 | 2024-12-22 | 1.79 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 2.00 | rare |  | 7 | 2024-12-20 | 1.53 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 4.10 | very rare |  | 3 | 2024-12-24 | 1.50 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 4.10 | very rare |  | 5 | 2024-12-22 | 0.78 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 4.10 | very rare |  | 7 | 2024-12-20 | 1.05 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-12-28 to 2024-12-30 | 1.60 | rare |  | 3 | 2024-12-25 | 0.70 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-12-28 to 2024-12-30 | 1.60 | rare |  | 5 | 2024-12-23 | 0.40 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-12-28 to 2024-12-30 | 1.60 | rare |  | 7 | 2024-12-21 | – | none |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-01 to 2025-02-03 | 2.90 | very rare |  | 3 | 2025-01-29 | 2.47 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-01 to 2025-02-03 | 2.90 | very rare |  | 5 | 2025-01-27 | 1.52 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-01 to 2025-02-03 | 2.90 | very rare |  | 7 | 2025-01-25 | 0.69 | common |
| 3 | Alta-Collins (stake) | 2025-02-13 to 2025-02-15 | 3.69 | rare |  | 3 | 2025-02-10 | 2.64 | notable |
| 3 | Alta-Collins (stake) | 2025-02-13 to 2025-02-15 | 3.69 | rare |  | 5 | 2025-02-08 | 2.97 | notable |
| 3 | Alta-Collins (stake) | 2025-02-13 to 2025-02-15 | 3.69 | rare |  | 7 | 2025-02-06 | 3.17 | notable |
| 3 | Independence Pass (SNOTEL) | 2025-02-13 to 2025-02-15 | 1.40 | rare |  | 3 | 2025-02-10 | 1.06 | notable |
| 3 | Independence Pass (SNOTEL) | 2025-02-13 to 2025-02-15 | 1.40 | rare |  | 5 | 2025-02-08 | 1.01 | notable |
| 3 | Independence Pass (SNOTEL) | 2025-02-13 to 2025-02-15 | 1.40 | rare |  | 7 | 2025-02-06 | 0.81 | notable |
| 3 | Snowbird (SNOTEL) | 2025-02-13 to 2025-02-15 | 2.90 | rare |  | 3 | 2025-02-10 | 2.64 | notable |
| 3 | Snowbird (SNOTEL) | 2025-02-13 to 2025-02-15 | 2.90 | rare |  | 5 | 2025-02-08 | 3.00 | rare |
| 3 | Snowbird (SNOTEL) | 2025-02-13 to 2025-02-15 | 2.90 | rare |  | 7 | 2025-02-06 | 3.21 | rare |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2025-02-14 to 2025-02-16 | 3.10 | rare |  | 3 | 2025-02-11 | 1.91 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2025-02-14 to 2025-02-16 | 3.10 | rare |  | 5 | 2025-02-09 | 1.55 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2025-02-14 to 2025-02-16 | 3.10 | rare |  | 7 | 2025-02-07 | 1.72 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2025-02-15 to 2025-02-17 | 2.20 | very rare |  | 3 | 2025-02-12 | 0.83 | common |
| 3 | Berthoud Summit (SNOTEL) | 2025-02-15 to 2025-02-17 | 2.20 | very rare |  | 5 | 2025-02-10 | 0.95 | common |
| 3 | Berthoud Summit (SNOTEL) | 2025-02-15 to 2025-02-17 | 2.20 | very rare |  | 7 | 2025-02-08 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2025-02-15 to 2025-02-17 | 1.50 | rare |  | 3 | 2025-02-12 | 0.85 | notable |
| 3 | Copper Mountain (SNOTEL) | 2025-02-15 to 2025-02-17 | 1.50 | rare |  | 5 | 2025-02-10 | 0.99 | notable |
| 3 | Copper Mountain (SNOTEL) | 2025-02-15 to 2025-02-17 | 1.50 | rare |  | 7 | 2025-02-08 | 1.03 | notable |
| 3 | Grand Targhee (SNOTEL) | 2025-02-15 to 2025-02-17 | 3.10 | very rare |  | 3 | 2025-02-12 | 0.95 | common |
| 3 | Grand Targhee (SNOTEL) | 2025-02-15 to 2025-02-17 | 3.10 | very rare |  | 5 | 2025-02-10 | 1.36 | notable |
| 3 | Grand Targhee (SNOTEL) | 2025-02-15 to 2025-02-17 | 3.10 | very rare |  | 7 | 2025-02-08 | 1.38 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2025-02-15 to 2025-02-17 | 1.60 | rare |  | 3 | 2025-02-12 | 0.69 | common |
| 3 | Grizzly Peak (SNOTEL) | 2025-02-15 to 2025-02-17 | 1.60 | rare |  | 5 | 2025-02-10 | 0.82 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2025-02-15 to 2025-02-17 | 1.60 | rare |  | 7 | 2025-02-08 | 0.81 | notable |
| 3 | Loveland Basin (SNOTEL) | 2025-02-16 to 2025-02-18 | 1.50 | rare |  | 3 | 2025-02-13 | 0.80 | notable |
| 3 | Loveland Basin (SNOTEL) | 2025-02-16 to 2025-02-18 | 1.50 | rare |  | 5 | 2025-02-11 | 0.73 | common |
| 3 | Loveland Basin (SNOTEL) | 2025-02-16 to 2025-02-18 | 1.50 | rare |  | 7 | 2025-02-09 | 0.36 | common |
| 3 | Independence Pass (SNOTEL) | 2025-03-02 to 2025-03-04 | 1.10 | rare |  | 3 | 2025-02-27 | 0.26 | common |
| 3 | Independence Pass (SNOTEL) | 2025-03-02 to 2025-03-04 | 1.10 | rare |  | 5 | 2025-02-25 | 0.55 | common |
| 3 | Independence Pass (SNOTEL) | 2025-03-02 to 2025-03-04 | 1.10 | rare |  | 7 | 2025-02-23 | 0.44 | common |
| 3 | Berthoud Summit (SNOTEL) | 2025-12-04 to 2025-12-06 | 1.60 | rare |  | 3 | 2025-12-01 | 0.39 | common |
| 3 | Berthoud Summit (SNOTEL) | 2025-12-04 to 2025-12-06 | 1.60 | rare |  | 5 | 2025-11-29 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2025-12-04 to 2025-12-06 | 1.60 | rare |  | 7 | 2025-11-27 | 0.42 | common |
| 3 | Grizzly Peak (SNOTEL) | 2025-12-04 to 2025-12-06 | 1.40 | rare |  | 3 | 2025-12-01 | 0.41 | common |
| 3 | Grizzly Peak (SNOTEL) | 2025-12-04 to 2025-12-06 | 1.40 | rare |  | 5 | 2025-11-29 | – | none |
| 3 | Grizzly Peak (SNOTEL) | 2025-12-04 to 2025-12-06 | 1.40 | rare |  | 7 | 2025-11-27 | 0.32 | common |
| 3 | Copper Mountain (SNOTEL) | 2025-12-05 to 2025-12-07 | 1.30 | rare |  | 3 | 2025-12-02 | 0.51 | common |
| 3 | Copper Mountain (SNOTEL) | 2025-12-05 to 2025-12-07 | 1.30 | rare |  | 5 | 2025-11-30 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2025-12-05 to 2025-12-07 | 1.30 | rare |  | 7 | 2025-11-28 | – | none |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2025-12-05 to 2025-12-07 | 3.40 | rare |  | 3 | 2025-12-02 | 1.78 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2025-12-05 to 2025-12-07 | 3.40 | rare |  | 5 | 2025-11-30 | 0.67 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2025-12-05 to 2025-12-07 | 3.40 | rare |  | 7 | 2025-11-28 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2025-12-19 to 2025-12-21 | 3.30 | very rare |  | 3 | 2025-12-16 | 1.76 | notable |
| 3 | Grand Targhee (SNOTEL) | 2025-12-19 to 2025-12-21 | 3.30 | very rare |  | 5 | 2025-12-14 | 1.99 | rare |
| 3 | Grand Targhee (SNOTEL) | 2025-12-19 to 2025-12-21 | 3.30 | very rare |  | 7 | 2025-12-12 | 1.56 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-12-19 to 2025-12-21 | 2.80 | very rare |  | 3 | 2025-12-16 | 2.31 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-12-19 to 2025-12-21 | 2.80 | very rare |  | 5 | 2025-12-14 | 2.24 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-12-19 to 2025-12-21 | 2.80 | very rare |  | 7 | 2025-12-12 | 1.69 | notable |
| 3 | Alta-Collins (stake) | 2026-01-03 to 2026-01-05 | 3.85 | rare |  | 3 | 2025-12-31 | 1.68 | common |
| 3 | Alta-Collins (stake) | 2026-01-03 to 2026-01-05 | 3.85 | rare |  | 5 | 2025-12-29 | 1.28 | common |
| 3 | Alta-Collins (stake) | 2026-01-03 to 2026-01-05 | 3.85 | rare |  | 7 | 2025-12-27 | 0.78 | common |
| 3 | Snowbird (SNOTEL) | 2026-01-03 to 2026-01-05 | 4.30 | very rare |  | 3 | 2025-12-31 | 1.81 | notable |
| 3 | Snowbird (SNOTEL) | 2026-01-03 to 2026-01-05 | 4.30 | very rare |  | 5 | 2025-12-29 | 1.23 | common |
| 3 | Snowbird (SNOTEL) | 2026-01-03 to 2026-01-05 | 4.30 | very rare |  | 7 | 2025-12-27 | 0.80 | common |
| 3 | Alta-Collins (stake) | 2026-02-16 to 2026-02-18 | 4.72 | very rare |  | 3 | 2026-02-13 | 2.54 | notable |
| 3 | Alta-Collins (stake) | 2026-02-16 to 2026-02-18 | 4.72 | very rare |  | 5 | 2026-02-11 | 1.97 | common |
| 3 | Alta-Collins (stake) | 2026-02-16 to 2026-02-18 | 4.72 | very rare |  | 7 | 2026-02-09 | 1.76 | common |
| 3 | Snowbird (SNOTEL) | 2026-02-16 to 2026-02-18 | 4.40 | very rare |  | 3 | 2026-02-13 | 2.68 | notable |
| 3 | Snowbird (SNOTEL) | 2026-02-16 to 2026-02-18 | 4.40 | very rare |  | 5 | 2026-02-11 | 1.90 | notable |
| 3 | Snowbird (SNOTEL) | 2026-02-16 to 2026-02-18 | 4.40 | very rare |  | 7 | 2026-02-09 | 1.73 | common |
| 3 | Berthoud Summit (SNOTEL) | 2026-02-24 to 2026-02-26 | 1.40 | rare |  | 3 | 2026-02-21 | 0.44 | common |
| 3 | Berthoud Summit (SNOTEL) | 2026-02-24 to 2026-02-26 | 1.40 | rare |  | 5 | 2026-02-19 | 0.96 | common |
| 3 | Berthoud Summit (SNOTEL) | 2026-02-24 to 2026-02-26 | 1.40 | rare |  | 7 | 2026-02-17 | 0.87 | common |
| 3 | Alta-Collins (stake) | 2026-03-31 to 2026-04-02 | 3.34 | rare |  | 3 | 2026-03-28 | 2.58 | notable |
| 3 | Alta-Collins (stake) | 2026-03-31 to 2026-04-02 | 3.34 | rare |  | 5 | 2026-03-26 | 2.71 | notable |
| 3 | Alta-Collins (stake) | 2026-03-31 to 2026-04-02 | 3.34 | rare |  | 7 | 2026-03-24 | 2.28 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2026-04-01 to 2026-04-03 | 2.80 | rare |  | 3 | 2026-03-29 | 1.64 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2026-04-01 to 2026-04-03 | 2.80 | rare |  | 5 | 2026-03-27 | 1.73 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2026-04-01 to 2026-04-03 | 2.80 | rare |  | 7 | 2026-03-25 | 1.17 | common |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-10 to 2020-11-16 | 3.50 | rare |  | 3 | 2020-11-07 | 6.62 | very rare |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-06 to 2021-02-12 | 5.00 | rare |  | 3 | 2021-02-03 | 1.43 | common |
| 7 | Alta-Collins (stake) | 2021-02-11 to 2021-02-17 | 6.76 | rare |  | 3 | 2021-02-08 | 2.81 | common |
| 7 | Copper Mountain (SNOTEL) | 2021-03-11 to 2021-03-17 | 3.10 | very rare |  | 3 | 2021-03-08 | 1.06 | common |
| 7 | Independence Pass (SNOTEL) | 2021-12-22 to 2021-12-28 | 2.30 | rare |  | 3 | 2021-12-19 | 3.15 | very rare |
| 7 | Copper Mountain (SNOTEL) | 2021-12-23 to 2021-12-29 | 2.10 | rare |  | 3 | 2021-12-20 | 1.90 | notable |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-12-23 to 2021-12-29 | 3.80 | rare |  | 3 | 2021-12-20 | 3.97 | rare |
| 7 | Grizzly Peak (SNOTEL) | 2021-12-24 to 2021-12-30 | 2.70 | rare |  | 3 | 2021-12-21 | 1.23 | common |
| 7 | Alta-Collins (stake) | 2021-12-30 to 2022-01-05 | 6.34 | rare |  | 3 | 2021-12-27 | 1.26 | common |
| 7 | Snowbird (SNOTEL) | 2021-12-30 to 2022-01-05 | 4.90 | rare |  | 3 | 2021-12-27 | 1.44 | common |
| 7 | Berthoud Summit (SNOTEL) | 2021-12-31 to 2022-01-06 | 3.40 | rare |  | 3 | 2021-12-28 | 0.78 | common |
| 7 | Grand Targhee (SNOTEL) | 2021-12-31 to 2022-01-06 | 3.20 | rare |  | 3 | 2021-12-28 | 2.29 | common |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2021-12-31 to 2022-01-06 | 6.50 | very rare |  | 3 | 2021-12-28 | 1.50 | common |
| 7 | Alta-Collins (stake) | 2022-12-27 to 2023-01-02 | 6.66 | rare |  | 3 | 2022-12-24 | 7.80 | very rare |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2022-12-27 to 2023-01-02 | 5.40 | rare |  | 3 | 2022-12-24 | 2.32 | common |
| 7 | Alta-Collins (stake) | 2023-01-09 to 2023-01-15 | 6.01 | rare | edge | 3 | 2023-01-06 | 2.16 | common |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2023-01-25 to 2023-01-31 | 4.90 | rare |  | 3 | 2023-01-22 | 0.62 | common |
| 7 | Snowbird (SNOTEL) | 2023-02-27 to 2023-03-05 | 5.40 | rare |  | 3 | 2023-02-24 | 2.47 | common |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2023-03-20 to 2023-03-26 | 4.70 | rare |  | 3 | 2023-03-17 | 2.05 | common |
| 7 | Alta-Collins (stake) | 2023-03-29 to 2023-04-04 | 6.18 | rare |  | 3 | 2023-03-26 | 3.07 | common |
| 7 | Snowbird (SNOTEL) | 2023-03-29 to 2023-04-04 | 5.40 | rare |  | 3 | 2023-03-26 | 3.00 | common |
| 7 | Alta-Collins (stake) | 2023-12-02 to 2023-12-08 | 6.19 | rare |  | 3 | 2023-11-29 | 2.68 | common |
| 7 | Berthoud Summit (SNOTEL) | 2023-12-02 to 2023-12-08 | 2.70 | rare |  | 3 | 2023-11-29 | 0.48 | common |
| 7 | Alta-Collins (stake) | 2024-01-09 to 2024-01-15 | 6.83 | rare |  | 3 | 2024-01-06 | 5.07 | notable |
| 7 | Berthoud Summit (SNOTEL) | 2024-01-12 to 2024-01-18 | 4.60 | very rare |  | 3 | 2024-01-09 | 2.21 | notable |
| 7 | Copper Mountain (SNOTEL) | 2024-01-12 to 2024-01-18 | 2.30 | rare |  | 3 | 2024-01-09 | 1.62 | notable |
| 7 | Grizzly Peak (SNOTEL) | 2024-01-12 to 2024-01-18 | 3.60 | very rare |  | 3 | 2024-01-09 | 1.99 | notable |
| 7 | Loveland Basin (SNOTEL) | 2024-01-12 to 2024-01-18 | 2.40 | rare |  | 3 | 2024-01-09 | 1.99 | notable |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2024-01-12 to 2024-01-18 | 5.60 | rare |  | 3 | 2024-01-09 | 4.74 | rare |
| 7 | Alta-Collins (stake) | 2024-02-01 to 2024-02-07 | 6.28 | rare |  | 3 | 2024-01-29 | 4.10 | notable |
| 7 | Snowbird (SNOTEL) | 2024-02-01 to 2024-02-07 | 4.90 | rare |  | 3 | 2024-01-29 | 4.38 | notable |
| 7 | Independence Pass (SNOTEL) | 2024-02-26 to 2024-03-03 | 2.00 | rare |  | 3 | 2024-02-23 | 1.49 | common |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-29 to 2024-03-06 | 4.40 | rare |  | 3 | 2024-02-26 | 3.18 | notable |
| 7 | Copper Mountain (SNOTEL) | 2024-11-24 to 2024-11-30 | 2.20 | rare |  | 3 | 2024-11-21 | 1.20 | common |
| 7 | Grizzly Peak (SNOTEL) | 2024-11-24 to 2024-11-30 | 2.30 | rare |  | 3 | 2024-11-21 | 1.15 | common |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2024-12-23 to 2024-12-29 | 6.00 | rare |  | 3 | 2024-12-20 | 1.58 | common |
| 7 | Alta-Collins (stake) | 2024-12-26 to 2025-01-01 | 7.13 | very rare |  | 3 | 2024-12-23 | 2.27 | common |
| 7 | Snowbird (SNOTEL) | 2024-12-26 to 2025-01-01 | 5.00 | rare |  | 3 | 2024-12-23 | 2.25 | common |
| 7 | Berthoud Summit (SNOTEL) | 2024-12-27 to 2025-01-02 | 2.80 | rare |  | 3 | 2024-12-24 | 1.04 | common |
| 7 | Grizzly Peak (SNOTEL) | 2024-12-27 to 2025-01-02 | 2.70 | rare |  | 3 | 2024-12-24 | 0.96 | common |
| 7 | Grand Targhee (SNOTEL) | 2024-12-29 to 2025-01-04 | 3.50 | rare |  | 3 | 2024-12-26 | 2.55 | common |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-01 to 2025-02-07 | 4.10 | rare |  | 3 | 2025-01-29 | 4.59 | very rare |
| 7 | Independence Pass (SNOTEL) | 2025-02-11 to 2025-02-17 | 2.00 | rare |  | 3 | 2025-02-08 | 1.40 | common |
| 7 | Alta-Collins (stake) | 2025-02-13 to 2025-02-19 | 6.10 | rare |  | 3 | 2025-02-10 | 4.62 | notable |
| 7 | Grand Targhee (SNOTEL) | 2025-02-13 to 2025-02-19 | 4.20 | very rare |  | 3 | 2025-02-10 | 2.30 | common |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2025-02-13 to 2025-02-19 | 5.70 | rare |  | 3 | 2025-02-10 | 3.45 | notable |
| 7 | Berthoud Summit (SNOTEL) | 2025-02-14 to 2025-02-20 | 4.10 | very rare |  | 3 | 2025-02-11 | 1.69 | common |
| 7 | Copper Mountain (SNOTEL) | 2025-02-14 to 2025-02-20 | 2.30 | rare |  | 3 | 2025-02-11 | 1.67 | notable |
| 7 | Grizzly Peak (SNOTEL) | 2025-02-14 to 2025-02-20 | 3.30 | rare |  | 3 | 2025-02-11 | 1.37 | common |
| 7 | Loveland Basin (SNOTEL) | 2025-02-14 to 2025-02-20 | 2.90 | rare |  | 3 | 2025-02-11 | 1.37 | common |
| 7 | Tower (Buffalo Pass) (SNOTEL) | 2025-12-03 to 2025-12-09 | 5.30 | rare |  | 3 | 2025-11-30 | 1.04 | common |
| 7 | Grand Targhee (SNOTEL) | 2025-12-15 to 2025-12-21 | 3.80 | rare |  | 3 | 2025-12-12 | 2.90 | notable, over a gap |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-12-16 to 2025-12-22 | 4.90 | very rare |  | 3 | 2025-12-13 | 3.49 | rare |
| 7 | Alta-Collins (stake) | 2026-01-01 to 2026-01-07 | 6.31 | rare |  | 3 | 2025-12-29 | 1.81 | common |
| 7 | Snowbird (SNOTEL) | 2026-01-01 to 2026-01-07 | 6.60 | very rare |  | 3 | 2025-12-29 | 1.80 | common |

False alerts: every scored signal of at least that tier, with its paired cycle.

| W | series | signal window | signal (in) | tier | edge | lead | run | observed cycle (in) | cycle tier |
|---|---|---|---|---|---|---|---|---|---|
| 3 | Alta-Collins (stake) | 2020-11-13 to 2020-11-15 | 3.75 | rare |  | 6 | 2020-11-07 | 1.62 | common |
| 3 | Alta-Collins (stake) | 2020-11-13 to 2020-11-15 | 3.77 | rare |  | 7 | 2020-11-06 | 1.62 | common |
| 3 | Copper Mountain (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.77 | very rare |  | 6 | 2020-11-07 | 0.40 | common |
| 3 | Copper Mountain (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.74 | very rare |  | 7 | 2020-11-06 | 0.40 | common |
| 3 | Grand Targhee (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.48 | rare |  | 3 | 2020-11-10 | 1.20 | common |
| 3 | Grand Targhee (SNOTEL) | 2020-11-13 to 2020-11-15 | 3.82 | very rare |  | 6 | 2020-11-07 | 1.20 | common |
| 3 | Grand Targhee (SNOTEL) | 2020-11-13 to 2020-11-15 | 3.89 | very rare |  | 7 | 2020-11-06 | 1.20 | common |
| 3 | Grizzly Peak (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.31 | rare |  | 6 | 2020-11-07 | 1.00 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.31 | rare |  | 7 | 2020-11-06 | 1.00 | notable |
| 3 | Independence Pass (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.28 | rare |  | 3 | 2020-11-10 | 0.30 | common |
| 3 | Independence Pass (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.99 | very rare |  | 6 | 2020-11-07 | 0.30 | common |
| 3 | Independence Pass (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.89 | very rare |  | 7 | 2020-11-06 | 0.30 | common |
| 3 | Loveland Basin (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.31 | rare |  | 6 | 2020-11-07 | 1.00 | notable |
| 3 | Loveland Basin (SNOTEL) | 2020-11-13 to 2020-11-15 | 1.31 | rare |  | 7 | 2020-11-06 | 1.00 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.54 | rare |  | 3 | 2020-11-10 | 2.10 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 3.94 | very rare |  | 6 | 2020-11-07 | 2.10 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 4.00 | very rare |  | 7 | 2020-11-06 | 2.10 | rare |
| 3 | Snowbird (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.90 | rare |  | 5 | 2020-11-08 | 1.80 | common |
| 3 | Snowbird (SNOTEL) | 2020-11-13 to 2020-11-15 | 3.79 | very rare |  | 6 | 2020-11-07 | 1.80 | common |
| 3 | Snowbird (SNOTEL) | 2020-11-13 to 2020-11-15 | 3.64 | rare |  | 7 | 2020-11-06 | 1.80 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2020-11-13 to 2020-11-15 | 2.65 | rare |  | 6 | 2020-11-07 | 1.60 | common |
| 3 | Grand Targhee (SNOTEL) | 2020-11-14 to 2020-11-16 | 3.64 | very rare |  | 6 | 2020-11-08 | 1.20 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-11-14 to 2020-11-16 | 3.78 | very rare |  | 6 | 2020-11-08 | 2.10 | rare |
| 3 | Grand Targhee (SNOTEL) | 2020-11-18 to 2020-11-20 | 2.04 | rare | edge | 7 | 2020-11-11 | 0.70 | common |
| 3 | Berthoud Summit (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.64 | rare |  | 3 | 2020-11-17 | 1.20 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.92 | rare |  | 7 | 2020-11-13 | 1.20 | notable |
| 3 | Copper Mountain (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.66 | very rare |  | 3 | 2020-11-17 | 0.70 | common |
| 3 | Copper Mountain (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.40 | rare |  | 5 | 2020-11-15 | 0.70 | common |
| 3 | Copper Mountain (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.38 | rare |  | 6 | 2020-11-14 | 0.70 | common |
| 3 | Copper Mountain (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.96 | very rare |  | 7 | 2020-11-13 | 0.70 | common |
| 3 | Grizzly Peak (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.59 | rare |  | 3 | 2020-11-17 | 0.60 | common |
| 3 | Grizzly Peak (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.85 | rare |  | 7 | 2020-11-13 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.28 | rare |  | 3 | 2020-11-17 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.47 | rare |  | 5 | 2020-11-15 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.51 | rare |  | 6 | 2020-11-14 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.86 | very rare |  | 7 | 2020-11-13 | 0.60 | common |
| 3 | Loveland Basin (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.59 | rare |  | 3 | 2020-11-17 | 1.00 | notable |
| 3 | Loveland Basin (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.22 | rare |  | 5 | 2020-11-15 | 1.00 | notable |
| 3 | Loveland Basin (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.23 | rare |  | 6 | 2020-11-14 | 1.00 | notable |
| 3 | Loveland Basin (SNOTEL) | 2020-11-20 to 2020-11-22 | 1.85 | very rare |  | 7 | 2020-11-13 | 1.00 | notable |
| 3 | Grand Targhee (SNOTEL) | 2020-12-20 to 2020-12-22 | 2.44 | rare |  | 5 | 2020-12-15 | 1.20 | common |
| 3 | Grand Targhee (SNOTEL) | 2020-12-20 to 2020-12-22 | 2.74 | very rare |  | 6 | 2020-12-14 | 1.20 | common |
| 3 | Grand Targhee (SNOTEL) | 2020-12-20 to 2020-12-22 | 3.80 | very rare |  | 7 | 2020-12-13 | 1.20 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-12-20 to 2020-12-22 | 2.12 | rare |  | 5 | 2020-12-15 | – | none |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-12-20 to 2020-12-22 | 2.46 | rare |  | 6 | 2020-12-14 | – | none |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-12-20 to 2020-12-22 | 3.80 | very rare |  | 7 | 2020-12-13 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2021-01-03 to 2021-01-05 | 2.11 | rare |  | 3 | 2020-12-31 | 1.60 | notable |
| 3 | Grand Targhee (SNOTEL) | 2021-01-03 to 2021-01-05 | 2.68 | very rare |  | 5 | 2020-12-29 | 1.60 | notable |
| 3 | Grand Targhee (SNOTEL) | 2021-01-03 to 2021-01-05 | 2.65 | very rare |  | 6 | 2020-12-28 | 1.60 | notable |
| 3 | Grand Targhee (SNOTEL) | 2021-01-03 to 2021-01-05 | 2.32 | rare |  | 7 | 2020-12-27 | 1.60 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-01-03 to 2021-01-05 | 2.22 | rare |  | 5 | 2020-12-29 | 1.00 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-01-03 to 2021-01-05 | 2.24 | rare |  | 6 | 2020-12-28 | 1.00 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-01-03 to 2021-01-05 | 1.94 | rare |  | 7 | 2020-12-27 | 1.00 | common |
| 3 | Independence Pass (SNOTEL) | 2021-01-05 to 2021-01-07 | 1.20 | rare |  | 6 | 2020-12-30 | 0.40 | common |
| 3 | Independence Pass (SNOTEL) | 2021-01-05 to 2021-01-07 | 1.42 | rare |  | 7 | 2020-12-29 | 0.40 | common |
| 3 | Independence Pass (SNOTEL) | 2021-01-22 to 2021-01-24 | 1.39 | rare |  | 3 | 2021-01-19 | – | none |
| 3 | Independence Pass (SNOTEL) | 2021-01-22 to 2021-01-24 | 1.49 | rare |  | 5 | 2021-01-17 | – | none |
| 3 | Independence Pass (SNOTEL) | 2021-01-22 to 2021-01-24 | 1.43 | rare |  | 6 | 2021-01-16 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2021-01-28 to 2021-01-30 | 1.82 | rare |  | 3 | 2021-01-25 | 1.00 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.14 | rare |  | 3 | 2021-01-31 | 1.40 | rare |
| 3 | Copper Mountain (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.20 | rare |  | 5 | 2021-01-29 | 1.40 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-02-03 to 2021-02-05 | 1.19 | rare |  | 5 | 2021-01-29 | 1.10 | notable |
| 3 | Grand Targhee (SNOTEL) | 2021-02-11 to 2021-02-13 | 1.88 | rare |  | 3 | 2021-02-08 | 2.00 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-02-11 to 2021-02-13 | 2.07 | rare |  | 3 | 2021-02-08 | 1.00 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-02-12 to 2021-02-14 | 2.08 | very rare |  | 3 | 2021-02-09 | 0.40 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-02-12 to 2021-02-14 | 2.14 | very rare |  | 5 | 2021-02-07 | 0.40 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-02-12 to 2021-02-14 | 1.19 | rare |  | 6 | 2021-02-06 | 0.40 | common |
| 3 | Grizzly Peak (SNOTEL) | 2021-02-12 to 2021-02-14 | 1.53 | rare |  | 3 | 2021-02-09 | 0.80 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2021-02-12 to 2021-02-14 | 1.53 | rare |  | 5 | 2021-02-07 | 0.80 | notable |
| 3 | Independence Pass (SNOTEL) | 2021-02-12 to 2021-02-14 | 2.15 | very rare |  | 3 | 2021-02-09 | – | none |
| 3 | Independence Pass (SNOTEL) | 2021-02-12 to 2021-02-14 | 2.25 | very rare |  | 5 | 2021-02-07 | – | none |
| 3 | Independence Pass (SNOTEL) | 2021-02-12 to 2021-02-14 | 1.72 | very rare |  | 6 | 2021-02-06 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2021-02-12 to 2021-02-14 | 1.53 | rare |  | 3 | 2021-02-09 | 0.50 | common |
| 3 | Loveland Basin (SNOTEL) | 2021-02-12 to 2021-02-14 | 1.53 | rare |  | 5 | 2021-02-07 | 0.50 | common |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2021-02-12 to 2021-02-14 | 2.60 | rare |  | 3 | 2021-02-09 | 2.80 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-02-14 to 2021-02-16 | 1.59 | rare |  | 3 | 2021-02-11 | 0.70 | common |
| 3 | Grand Targhee (SNOTEL) | 2021-02-18 to 2021-02-20 | 1.83 | rare |  | 5 | 2021-02-13 | 1.20 | common |
| 3 | Grand Targhee (SNOTEL) | 2021-02-18 to 2021-02-20 | 1.95 | rare |  | 6 | 2021-02-12 | 1.20 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-02-18 to 2021-02-20 | 1.94 | rare |  | 6 | 2021-02-12 | 0.80 | common |
| 3 | Independence Pass (SNOTEL) | 2021-03-10 to 2021-03-12 | 1.38 | rare |  | 7 | 2021-03-03 | 1.10 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-12 to 2021-03-14 | 1.63 | rare |  | 3 | 2021-03-09 | 1.70 | rare |
| 3 | Grizzly Peak (SNOTEL) | 2021-03-12 to 2021-03-14 | 1.36 | rare |  | 3 | 2021-03-09 | 1.10 | notable |
| 3 | Loveland Basin (SNOTEL) | 2021-03-12 to 2021-03-14 | 1.36 | rare |  | 3 | 2021-03-09 | 1.00 | notable |
| 3 | Independence Pass (SNOTEL) | 2021-03-16 to 2021-03-18 | 1.23 | rare |  | 7 | 2021-03-09 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.51 | rare |  | 3 | 2021-03-18 | 1.10 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.51 | rare |  | 5 | 2021-03-16 | 1.10 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2021-03-21 to 2021-03-23 | 2.05 | rare |  | 6 | 2021-03-15 | 1.10 | notable |
| 3 | Copper Mountain (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.52 | very rare |  | 3 | 2021-03-18 | 0.60 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.58 | very rare |  | 5 | 2021-03-16 | 0.60 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-03-21 to 2021-03-23 | 2.12 | very rare |  | 6 | 2021-03-15 | 0.60 | common |
| 3 | Grizzly Peak (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.47 | rare |  | 3 | 2021-03-18 | 0.40 | common |
| 3 | Grizzly Peak (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.53 | rare |  | 5 | 2021-03-16 | 0.40 | common |
| 3 | Grizzly Peak (SNOTEL) | 2021-03-21 to 2021-03-23 | 2.00 | very rare |  | 6 | 2021-03-15 | 0.40 | common |
| 3 | Independence Pass (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.18 | rare |  | 3 | 2021-03-18 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.28 | rare |  | 5 | 2021-03-16 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2021-03-21 to 2021-03-23 | 2.05 | very rare |  | 6 | 2021-03-15 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.95 | very rare |  | 7 | 2021-03-14 | 0.50 | common |
| 3 | Loveland Basin (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.47 | rare |  | 3 | 2021-03-18 | 0.40 | common |
| 3 | Loveland Basin (SNOTEL) | 2021-03-21 to 2021-03-23 | 1.53 | rare |  | 5 | 2021-03-16 | 0.40 | common |
| 3 | Loveland Basin (SNOTEL) | 2021-03-21 to 2021-03-23 | 2.00 | very rare |  | 6 | 2021-03-15 | 0.40 | common |
| 3 | Independence Pass (SNOTEL) | 2021-03-25 to 2021-03-27 | 1.43 | rare |  | 5 | 2021-03-20 | 0.50 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-03-26 to 2021-03-28 | 1.10 | rare |  | 6 | 2021-03-20 | 0.50 | common |
| 3 | Copper Mountain (SNOTEL) | 2021-04-13 to 2021-04-15 | 1.26 | rare |  | 3 | 2021-04-10 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2021-04-13 to 2021-04-15 | 1.27 | rare |  | 3 | 2021-04-10 | 0.90 | notable |
| 3 | Copper Mountain (SNOTEL) | 2021-12-09 to 2021-12-11 | 1.39 | rare |  | 5 | 2021-12-04 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2021-12-09 to 2021-12-11 | 1.58 | rare |  | 5 | 2021-12-04 | 0.90 | notable |
| 3 | Independence Pass (SNOTEL) | 2021-12-09 to 2021-12-11 | 1.30 | rare |  | 6 | 2021-12-03 | 0.90 | notable |
| 3 | Independence Pass (SNOTEL) | 2021-12-23 to 2021-12-25 | 1.39 | rare | edge | 3 | 2021-12-20 | 1.50 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-12-23 to 2021-12-25 | 1.42 | rare |  | 5 | 2021-12-18 | 1.50 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-12-23 to 2021-12-25 | 1.44 | rare |  | 7 | 2021-12-16 | 1.50 | rare |
| 3 | Grand Targhee (SNOTEL) | 2021-12-24 to 2021-12-26 | 1.92 | rare |  | 7 | 2021-12-17 | 1.20 | common |
| 3 | Independence Pass (SNOTEL) | 2021-12-24 to 2021-12-26 | 1.50 | rare |  | 7 | 2021-12-17 | 1.50 | rare |
| 3 | Independence Pass (SNOTEL) | 2021-12-29 to 2021-12-31 | 1.39 | rare | edge | 6 | 2021-12-23 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2021-12-29 to 2021-12-31 | 1.47 | rare | edge | 7 | 2021-12-22 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2021-12-30 to 2022-01-01 | 1.57 | rare |  | 3 | 2021-12-27 | – | none |
| 3 | Copper Mountain (SNOTEL) | 2022-01-05 to 2022-01-07 | 1.14 | rare |  | 7 | 2021-12-29 | 1.30 | rare |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 1.94 | rare |  | 3 | 2022-01-02 | 2.70 | very rare |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 1.92 | rare |  | 5 | 2021-12-31 | 2.70 | very rare |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.26 | rare |  | 6 | 2021-12-30 | 2.70 | very rare |
| 3 | Grand Targhee (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.14 | rare |  | 7 | 2021-12-29 | 2.70 | very rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.34 | rare |  | 3 | 2022-01-02 | 2.70 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.44 | rare |  | 6 | 2021-12-30 | 2.70 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-01-05 to 2022-01-07 | 2.27 | rare |  | 7 | 2021-12-29 | 2.70 | rare |
| 3 | Copper Mountain (SNOTEL) | 2022-02-21 to 2022-02-23 | 1.58 | very rare |  | 3 | 2022-02-18 | 0.60 | common |
| 3 | Grizzly Peak (SNOTEL) | 2022-02-21 to 2022-02-23 | 1.37 | rare |  | 3 | 2022-02-18 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2022-02-21 to 2022-02-23 | 1.39 | rare |  | 3 | 2022-02-18 | 1.10 | notable |
| 3 | Loveland Basin (SNOTEL) | 2022-02-21 to 2022-02-23 | 1.37 | rare |  | 3 | 2022-02-18 | 0.50 | common |
| 3 | Copper Mountain (SNOTEL) | 2022-04-11 to 2022-04-13 | 1.36 | rare |  | 3 | 2022-04-08 | 0.50 | common |
| 3 | Copper Mountain (SNOTEL) | 2022-04-11 to 2022-04-13 | 1.10 | rare |  | 6 | 2022-04-05 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2022-04-11 to 2022-04-13 | 1.22 | rare |  | 3 | 2022-04-08 | 0.60 | common |
| 3 | Loveland Basin (SNOTEL) | 2022-04-11 to 2022-04-13 | 1.30 | rare |  | 3 | 2022-04-08 | 0.60 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-12-01 to 2022-12-03 | 1.93 | rare |  | 5 | 2022-11-26 | 1.40 | notable |
| 3 | Alta-Collins (stake) | 2022-12-02 to 2022-12-04 | 3.37 | rare |  | 6 | 2022-11-26 | 1.30 | common |
| 3 | Snowbird (SNOTEL) | 2022-12-02 to 2022-12-04 | 3.39 | rare |  | 6 | 2022-11-26 | 1.10 | common |
| 3 | Independence Pass (SNOTEL) | 2022-12-03 to 2022-12-05 | 1.36 | rare |  | 6 | 2022-11-27 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2022-12-03 to 2022-12-05 | 1.50 | rare |  | 7 | 2022-11-26 | 0.50 | common |
| 3 | Independence Pass (SNOTEL) | 2022-12-27 to 2022-12-29 | 1.18 | rare | edge | 3 | 2022-12-24 | – | none |
| 3 | Alta-Collins (stake) | 2022-12-28 to 2022-12-30 | 4.94 | very rare |  | 7 | 2022-12-21 | 4.47 | very rare |
| 3 | Grand Targhee (SNOTEL) | 2022-12-28 to 2022-12-30 | 3.03 | very rare |  | 7 | 2022-12-21 | 1.10 | common |
| 3 | Independence Pass (SNOTEL) | 2022-12-28 to 2022-12-30 | 1.41 | rare |  | 5 | 2022-12-23 | 0.70 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-12-28 to 2022-12-30 | 3.04 | very rare |  | 7 | 2022-12-21 | 1.20 | common |
| 3 | Snowbird (SNOTEL) | 2022-12-28 to 2022-12-30 | 4.15 | very rare |  | 5 | 2022-12-23 | 3.10 | rare |
| 3 | Snowbird (SNOTEL) | 2022-12-28 to 2022-12-30 | 5.45 | very rare |  | 7 | 2022-12-21 | 3.10 | rare |
| 3 | Alta-Collins (stake) | 2022-12-29 to 2022-12-31 | 4.23 | rare |  | 7 | 2022-12-22 | 4.47 | very rare |
| 3 | Grand Targhee (SNOTEL) | 2022-12-29 to 2022-12-31 | 2.61 | very rare |  | 7 | 2022-12-22 | 1.10 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2022-12-29 to 2022-12-31 | 2.49 | rare |  | 7 | 2022-12-22 | – | none |
| 3 | Snowbird (SNOTEL) | 2022-12-29 to 2022-12-31 | 4.15 | very rare |  | 7 | 2022-12-22 | 3.10 | rare |
| 3 | Alta-Collins (stake) | 2022-12-30 to 2023-01-01 | 5.42 | very rare |  | 3 | 2022-12-27 | 4.47 | very rare |
| 3 | Alta-Collins (stake) | 2022-12-30 to 2023-01-01 | 3.49 | rare |  | 5 | 2022-12-25 | 4.47 | very rare |
| 3 | Alta-Collins (stake) | 2022-12-30 to 2023-01-01 | 4.03 | rare |  | 6 | 2022-12-24 | 4.47 | very rare |
| 3 | Independence Pass (SNOTEL) | 2022-12-30 to 2023-01-01 | 1.31 | rare |  | 5 | 2022-12-25 | 0.70 | common |
| 3 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-01 | 5.56 | very rare |  | 3 | 2022-12-27 | 3.10 | rare |
| 3 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-01 | 3.67 | rare |  | 5 | 2022-12-25 | 3.10 | rare |
| 3 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-01 | 4.09 | very rare |  | 6 | 2022-12-24 | 3.10 | rare |
| 3 | Copper Mountain (SNOTEL) | 2022-12-31 to 2023-01-02 | 1.24 | rare |  | 3 | 2022-12-28 | 0.80 | notable |
| 3 | Independence Pass (SNOTEL) | 2022-12-31 to 2023-01-02 | 1.89 | very rare |  | 3 | 2022-12-28 | 0.70 | common |
| 3 | Independence Pass (SNOTEL) | 2022-12-31 to 2023-01-02 | 1.38 | rare |  | 5 | 2022-12-26 | 0.70 | common |
| 3 | Grand Targhee (SNOTEL) | 2023-02-20 to 2023-02-22 | 2.14 | rare |  | 3 | 2023-02-17 | 2.00 | rare |
| 3 | Grand Targhee (SNOTEL) | 2023-02-20 to 2023-02-22 | 1.94 | rare |  | 5 | 2023-02-15 | 2.00 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2023-02-20 to 2023-02-22 | 2.16 | rare |  | 3 | 2023-02-17 | 1.80 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2023-02-20 to 2023-02-22 | 2.04 | rare |  | 5 | 2023-02-15 | 1.80 | notable |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2023-02-20 to 2023-02-22 | 2.60 | rare |  | 6 | 2023-02-14 | 0.80 | common |
| 3 | Alta-Collins (stake) | 2023-03-14 to 2023-03-16 | 3.79 | rare |  | 6 | 2023-03-08 | 2.29 | notable |
| 3 | Alta-Collins (stake) | 2023-03-14 to 2023-03-16 | 4.07 | rare |  | 7 | 2023-03-07 | 2.29 | notable |
| 3 | Snowbird (SNOTEL) | 2023-03-14 to 2023-03-16 | 3.10 | rare |  | 3 | 2023-03-11 | 2.70 | notable |
| 3 | Snowbird (SNOTEL) | 2023-03-14 to 2023-03-16 | 3.07 | rare |  | 5 | 2023-03-09 | 2.70 | notable |
| 3 | Snowbird (SNOTEL) | 2023-03-14 to 2023-03-16 | 3.83 | very rare |  | 6 | 2023-03-08 | 2.70 | notable |
| 3 | Snowbird (SNOTEL) | 2023-03-14 to 2023-03-16 | 4.07 | very rare |  | 7 | 2023-03-07 | 2.70 | notable |
| 3 | Alta-Collins (stake) | 2023-03-19 to 2023-03-21 | 3.53 | rare |  | 7 | 2023-03-12 | – | none |
| 3 | Snowbird (SNOTEL) | 2023-03-19 to 2023-03-21 | 3.42 | rare |  | 7 | 2023-03-12 | – | none |
| 3 | Alta-Collins (stake) | 2023-03-20 to 2023-03-22 | 3.40 | rare |  | 3 | 2023-03-17 | 3.04 | notable |
| 3 | Alta-Collins (stake) | 2023-03-20 to 2023-03-22 | 3.60 | rare |  | 7 | 2023-03-13 | 3.04 | notable |
| 3 | Snowbird (SNOTEL) | 2023-03-20 to 2023-03-22 | 3.27 | rare |  | 3 | 2023-03-17 | 2.80 | rare |
| 3 | Snowbird (SNOTEL) | 2023-03-20 to 2023-03-22 | 3.56 | rare |  | 7 | 2023-03-13 | 2.80 | rare |
| 3 | Alta-Collins (stake) | 2023-03-21 to 2023-03-23 | 4.75 | very rare |  | 6 | 2023-03-15 | 3.04 | notable |
| 3 | Alta-Collins (stake) | 2023-03-21 to 2023-03-23 | 4.11 | rare |  | 7 | 2023-03-14 | 3.04 | notable |
| 3 | Copper Mountain (SNOTEL) | 2023-03-21 to 2023-03-23 | 1.17 | rare |  | 7 | 2023-03-14 | 0.60 | common |
| 3 | Independence Pass (SNOTEL) | 2023-03-21 to 2023-03-23 | 1.29 | rare |  | 5 | 2023-03-16 | 0.80 | notable |
| 3 | Independence Pass (SNOTEL) | 2023-03-21 to 2023-03-23 | 1.33 | rare |  | 6 | 2023-03-15 | 0.80 | notable |
| 3 | Independence Pass (SNOTEL) | 2023-03-21 to 2023-03-23 | 1.32 | rare |  | 7 | 2023-03-14 | 0.80 | notable |
| 3 | Loveland Basin (SNOTEL) | 2023-03-21 to 2023-03-23 | 1.20 | rare |  | 7 | 2023-03-14 | 0.60 | common |
| 3 | Snowbird (SNOTEL) | 2023-03-21 to 2023-03-23 | 4.70 | very rare |  | 5 | 2023-03-16 | 2.80 | rare |
| 3 | Snowbird (SNOTEL) | 2023-03-21 to 2023-03-23 | 4.99 | very rare |  | 6 | 2023-03-15 | 2.80 | rare |
| 3 | Snowbird (SNOTEL) | 2023-03-21 to 2023-03-23 | 4.19 | very rare |  | 7 | 2023-03-14 | 2.80 | rare |
| 3 | Berthoud Summit (SNOTEL) | 2023-04-13 to 2023-04-15 | 1.50 | rare |  | 5 | 2023-04-08 | 0.40 | common |
| 3 | Grizzly Peak (SNOTEL) | 2023-04-13 to 2023-04-15 | 1.33 | rare |  | 5 | 2023-04-08 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2023-04-13 to 2023-04-15 | 1.33 | rare |  | 5 | 2023-04-08 | – | none |
| 3 | Alta-Collins (stake) | 2024-01-12 to 2024-01-14 | 4.10 | rare |  | 3 | 2024-01-09 | 4.15 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-01-12 to 2024-01-14 | 1.90 | rare |  | 3 | 2024-01-09 | – | none |
| 3 | Snowbird (SNOTEL) | 2024-01-12 to 2024-01-14 | 4.05 | very rare |  | 3 | 2024-01-09 | 2.90 | rare |
| 3 | Snowbird (SNOTEL) | 2024-01-12 to 2024-01-14 | 2.90 | rare |  | 5 | 2024-01-07 | 2.90 | rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-01-13 to 2024-01-15 | 1.43 | rare |  | 3 | 2024-01-10 | 2.90 | very rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.93 | rare |  | 3 | 2024-01-30 | 1.20 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.92 | rare |  | 7 | 2024-01-26 | 1.20 | notable |
| 3 | Copper Mountain (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.16 | rare |  | 3 | 2024-01-30 | 0.70 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.44 | rare |  | 3 | 2024-01-30 | 0.80 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.55 | rare |  | 5 | 2024-01-28 | 0.80 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.33 | rare |  | 7 | 2024-01-26 | 0.80 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.44 | rare |  | 3 | 2024-01-30 | 0.80 | common |
| 3 | Loveland Basin (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.55 | rare |  | 5 | 2024-01-28 | 0.80 | common |
| 3 | Loveland Basin (SNOTEL) | 2024-02-02 to 2024-02-04 | 1.33 | rare |  | 7 | 2024-01-26 | 0.80 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-02-03 to 2024-02-05 | 2.31 | very rare |  | 6 | 2024-01-28 | 1.20 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2024-02-03 to 2024-02-05 | 2.73 | very rare |  | 7 | 2024-01-27 | 1.20 | notable |
| 3 | Copper Mountain (SNOTEL) | 2024-02-03 to 2024-02-05 | 1.25 | rare |  | 7 | 2024-01-27 | 0.70 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2024-02-03 to 2024-02-05 | 1.80 | rare |  | 7 | 2024-01-27 | 0.80 | notable |
| 3 | Loveland Basin (SNOTEL) | 2024-02-03 to 2024-02-05 | 1.80 | very rare |  | 7 | 2024-01-27 | 0.80 | common |
| 3 | Copper Mountain (SNOTEL) | 2024-02-26 to 2024-02-28 | 1.13 | rare |  | 3 | 2024-02-23 | 0.30 | common |
| 3 | Grand Targhee (SNOTEL) | 2024-02-26 to 2024-02-28 | 1.96 | rare |  | 5 | 2024-02-21 | 0.60 | common |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-26 to 2024-02-28 | 2.11 | rare |  | 5 | 2024-02-21 | 0.40 | common |
| 3 | Snowbird (SNOTEL) | 2024-02-26 to 2024-02-28 | 3.02 | rare |  | 6 | 2024-02-20 | 0.40 | common |
| 3 | Snowbird (SNOTEL) | 2024-02-26 to 2024-02-28 | 2.82 | rare |  | 7 | 2024-02-19 | 0.40 | common |
| 3 | Grand Targhee (SNOTEL) | 2024-02-29 to 2024-03-02 | 2.50 | rare |  | 3 | 2024-02-26 | 1.90 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-02-29 to 2024-03-02 | 2.65 | rare |  | 3 | 2024-02-26 | 2.50 | rare |
| 3 | Grand Targhee (SNOTEL) | 2024-03-01 to 2024-03-03 | 2.38 | rare |  | 3 | 2024-02-27 | 1.90 | rare |
| 3 | Grand Targhee (SNOTEL) | 2024-03-01 to 2024-03-03 | 2.18 | rare |  | 5 | 2024-02-25 | 1.90 | rare |
| 3 | Grand Targhee (SNOTEL) | 2024-03-01 to 2024-03-03 | 1.84 | rare |  | 6 | 2024-02-24 | 1.90 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-03-01 to 2024-03-03 | 2.36 | rare |  | 3 | 2024-02-27 | 2.50 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-03-01 to 2024-03-03 | 2.14 | rare |  | 5 | 2024-02-25 | 2.50 | rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.76 | rare |  | 3 | 2024-03-10 | 2.20 | very rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.70 | rare |  | 5 | 2024-03-08 | 2.20 | very rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.57 | rare |  | 7 | 2024-03-06 | 2.20 | very rare |
| 3 | Loveland Basin (SNOTEL) | 2024-03-13 to 2024-03-15 | 1.22 | rare |  | 3 | 2024-03-10 | 1.40 | rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-24 to 2024-03-26 | 1.75 | rare |  | 5 | 2024-03-19 | 0.60 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-24 to 2024-03-26 | 1.55 | rare |  | 6 | 2024-03-18 | 0.60 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-03-24 to 2024-03-26 | 1.39 | rare |  | 5 | 2024-03-19 | 0.30 | common |
| 3 | Loveland Basin (SNOTEL) | 2024-03-24 to 2024-03-26 | 1.39 | rare |  | 5 | 2024-03-19 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2024-03-24 to 2024-03-26 | 1.24 | rare |  | 6 | 2024-03-18 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-30 to 2024-04-01 | 1.46 | rare |  | 6 | 2024-03-24 | 0.80 | common |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-30 to 2024-04-01 | 1.64 | rare |  | 7 | 2024-03-23 | 0.80 | common |
| 3 | Grizzly Peak (SNOTEL) | 2024-03-30 to 2024-04-01 | 1.34 | rare |  | 6 | 2024-03-24 | – | none |
| 3 | Grizzly Peak (SNOTEL) | 2024-03-30 to 2024-04-01 | 1.33 | rare |  | 7 | 2024-03-23 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2024-03-30 to 2024-04-01 | 1.34 | rare |  | 6 | 2024-03-24 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2024-03-30 to 2024-04-01 | 1.33 | rare |  | 7 | 2024-03-23 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2024-03-31 to 2024-04-02 | 1.50 | rare |  | 6 | 2024-03-25 | 0.80 | common |
| 3 | Loveland Basin (SNOTEL) | 2024-03-31 to 2024-04-02 | 1.24 | rare |  | 6 | 2024-03-25 | – | none |
| 3 | Independence Pass (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.32 | rare |  | 5 | 2024-11-19 | 1.70 | very rare |
| 3 | Independence Pass (SNOTEL) | 2024-11-24 to 2024-11-26 | 1.15 | rare |  | 6 | 2024-11-18 | 1.70 | very rare |
| 3 | Independence Pass (SNOTEL) | 2024-11-25 to 2024-11-27 | 1.15 | rare |  | 3 | 2024-11-22 | 1.70 | very rare |
| 3 | Berthoud Summit (SNOTEL) | 2024-11-26 to 2024-11-28 | 1.94 | rare |  | 3 | 2024-11-23 | 1.50 | rare |
| 3 | Copper Mountain (SNOTEL) | 2024-11-26 to 2024-11-28 | 1.56 | very rare |  | 3 | 2024-11-23 | 1.90 | very rare |
| 3 | Grizzly Peak (SNOTEL) | 2024-11-26 to 2024-11-28 | 1.72 | rare |  | 3 | 2024-11-23 | 1.90 | rare |
| 3 | Independence Pass (SNOTEL) | 2024-11-26 to 2024-11-28 | 1.70 | rare |  | 3 | 2024-11-23 | 1.70 | very rare |
| 3 | Loveland Basin (SNOTEL) | 2024-11-26 to 2024-11-28 | 1.72 | very rare |  | 3 | 2024-11-23 | 1.50 | rare |
| 3 | Tower (Buffalo Pass) (SNOTEL) | 2024-11-26 to 2024-11-28 | 2.67 | rare |  | 3 | 2024-11-23 | 3.40 | rare |
| 3 | Snowbird (SNOTEL) | 2024-12-26 to 2024-12-28 | 2.92 | rare |  | 7 | 2024-12-19 | 3.30 | rare |
| 3 | Grand Targhee (SNOTEL) | 2024-12-27 to 2024-12-29 | 2.06 | rare |  | 3 | 2024-12-24 | 1.70 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-12-27 to 2024-12-29 | 2.37 | rare |  | 3 | 2024-12-24 | 2.00 | rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2024-12-28 to 2024-12-30 | 1.98 | rare |  | 5 | 2024-12-23 | 2.00 | rare |
| 3 | Grand Targhee (SNOTEL) | 2025-02-01 to 2025-02-03 | 2.10 | rare |  | 3 | 2025-01-29 | 1.40 | notable |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-01 to 2025-02-03 | 2.47 | rare |  | 3 | 2025-01-29 | 2.90 | very rare |
| 3 | Alta-Collins (stake) | 2025-02-05 to 2025-02-07 | 3.91 | rare |  | 5 | 2025-01-31 | 3.14 | notable |
| 3 | Alta-Collins (stake) | 2025-02-05 to 2025-02-07 | 3.78 | rare |  | 6 | 2025-01-30 | 3.14 | notable |
| 3 | Snowbird (SNOTEL) | 2025-02-05 to 2025-02-07 | 3.13 | rare |  | 3 | 2025-02-02 | 2.60 | notable |
| 3 | Snowbird (SNOTEL) | 2025-02-05 to 2025-02-07 | 3.98 | very rare |  | 5 | 2025-01-31 | 2.60 | notable |
| 3 | Snowbird (SNOTEL) | 2025-02-05 to 2025-02-07 | 3.79 | very rare |  | 6 | 2025-01-30 | 2.60 | notable |
| 3 | Snowbird (SNOTEL) | 2025-02-13 to 2025-02-15 | 3.00 | rare |  | 5 | 2025-02-08 | 2.90 | rare |
| 3 | Snowbird (SNOTEL) | 2025-02-13 to 2025-02-15 | 2.86 | rare |  | 6 | 2025-02-07 | 2.90 | rare |
| 3 | Snowbird (SNOTEL) | 2025-02-13 to 2025-02-15 | 3.21 | rare |  | 7 | 2025-02-06 | 2.90 | rare |
| 3 | Grand Targhee (SNOTEL) | 2025-02-14 to 2025-02-16 | 1.86 | rare |  | 7 | 2025-02-07 | 3.10 | very rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-14 to 2025-02-16 | 2.08 | rare |  | 7 | 2025-02-07 | 1.40 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2025-03-03 to 2025-03-05 | 1.47 | rare |  | 6 | 2025-02-25 | 1.00 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2025-03-03 to 2025-03-05 | 1.72 | rare |  | 7 | 2025-02-24 | 1.00 | notable |
| 3 | Grizzly Peak (SNOTEL) | 2025-03-03 to 2025-03-05 | 1.34 | rare |  | 7 | 2025-02-24 | 0.90 | notable |
| 3 | Loveland Basin (SNOTEL) | 2025-03-03 to 2025-03-05 | 1.34 | rare |  | 7 | 2025-02-24 | 1.00 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2025-03-04 to 2025-03-06 | 1.45 | rare |  | 6 | 2025-02-26 | 1.00 | notable |
| 3 | Alta-Collins (stake) | 2025-03-10 to 2025-03-12 | 3.57 | rare |  | 7 | 2025-03-03 | – | none |
| 3 | Alta-Collins (stake) | 2025-03-11 to 2025-03-13 | 3.96 | rare |  | 6 | 2025-03-05 | 3.29 | notable |
| 3 | Alta-Collins (stake) | 2025-03-11 to 2025-03-13 | 4.06 | rare |  | 7 | 2025-03-04 | 3.29 | notable |
| 3 | Snowbird (SNOTEL) | 2025-03-11 to 2025-03-13 | 4.31 | very rare |  | 7 | 2025-03-04 | 2.10 | notable |
| 3 | Alta-Collins (stake) | 2025-03-12 to 2025-03-14 | 3.51 | rare |  | 5 | 2025-03-07 | 3.29 | notable |
| 3 | Snowbird (SNOTEL) | 2025-03-12 to 2025-03-14 | 3.86 | very rare |  | 7 | 2025-03-05 | 2.10 | notable |
| 3 | Snowbird (SNOTEL) | 2025-03-13 to 2025-03-15 | 3.11 | rare |  | 5 | 2025-03-08 | 2.10 | notable |
| 3 | Snowbird (SNOTEL) | 2025-03-13 to 2025-03-15 | 3.54 | rare |  | 6 | 2025-03-07 | 2.10 | notable |
| 3 | Snowbird (SNOTEL) | 2025-03-13 to 2025-03-15 | 3.03 | rare |  | 7 | 2025-03-06 | 2.10 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2025-03-17 to 2025-03-19 | 1.49 | rare |  | 7 | 2025-03-10 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2025-04-01 to 2025-04-03 | 1.86 | rare |  | 7 | 2025-03-25 | – | none |
| 3 | Berthoud Summit (SNOTEL) | 2025-04-04 to 2025-04-06 | 1.52 | rare |  | 6 | 2025-03-29 | – | none |
| 3 | Grand Targhee (SNOTEL) | 2025-12-17 to 2025-12-19 | 1.99 | rare |  | 3 | 2025-12-14 | 3.30 | very rare |
| 3 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-12-21 to 2025-12-23 | 2.24 | rare |  | 7 | 2025-12-14 | 2.80 | very rare |
| 3 | Snowbird (SNOTEL) | 2025-12-24 to 2025-12-26 | 2.84 | rare |  | 7 | 2025-12-17 | 1.50 | common |
| 3 | Snowbird (SNOTEL) | 2026-02-17 to 2026-02-19 | 2.93 | rare |  | 3 | 2026-02-14 | 4.40 | very rare |
| 3 | Alta-Collins (stake) | 2026-03-31 to 2026-04-02 | 3.37 | rare |  | 6 | 2026-03-25 | 3.34 | rare |
| 3 | Snowbird (SNOTEL) | 2026-03-31 to 2026-04-02 | 3.29 | rare |  | 6 | 2026-03-25 | 2.50 | notable |
| 3 | Berthoud Summit (SNOTEL) | 2026-04-10 to 2026-04-12 | 1.87 | rare |  | 7 | 2026-04-03 | 0.60 | common |
| 3 | Grizzly Peak (SNOTEL) | 2026-04-10 to 2026-04-12 | 1.55 | rare |  | 7 | 2026-04-03 | – | none |
| 3 | Loveland Basin (SNOTEL) | 2026-04-10 to 2026-04-12 | 1.55 | rare |  | 7 | 2026-04-03 | 0.50 | common |
| 3 | Berthoud Summit (SNOTEL) | 2026-04-12 to 2026-04-14 | 1.70 | rare |  | 7 | 2026-04-05 | 0.60 | common |
| 3 | Grizzly Peak (SNOTEL) | 2026-04-12 to 2026-04-14 | 1.33 | rare |  | 7 | 2026-04-05 | 0.60 | common |
| 3 | Loveland Basin (SNOTEL) | 2026-04-12 to 2026-04-14 | 1.33 | rare |  | 7 | 2026-04-05 | 0.50 | common |
| 7 | Copper Mountain (SNOTEL) | 2020-11-09 to 2020-11-15 | 3.01 | very rare |  | 3 | 2020-11-06 | 0.90 | common |
| 7 | Grizzly Peak (SNOTEL) | 2020-11-09 to 2020-11-15 | 2.34 | rare |  | 3 | 2020-11-06 | 1.60 | notable |
| 7 | Independence Pass (SNOTEL) | 2020-11-09 to 2020-11-15 | 3.51 | very rare |  | 3 | 2020-11-06 | – | none |
| 7 | Loveland Basin (SNOTEL) | 2020-11-09 to 2020-11-15 | 2.34 | rare |  | 3 | 2020-11-06 | 1.70 | notable |
| 7 | Grand Targhee (SNOTEL) | 2020-11-14 to 2020-11-20 | 3.53 | rare |  | 3 | 2020-11-11 | 2.90 | notable |
| 7 | Grand Targhee (SNOTEL) | 2020-12-16 to 2020-12-22 | 4.62 | very rare |  | 3 | 2020-12-13 | 2.70 | notable |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2020-12-16 to 2020-12-22 | 4.45 | very rare |  | 3 | 2020-12-13 | 1.70 | common |
| 7 | Independence Pass (SNOTEL) | 2021-01-21 to 2021-01-27 | 2.40 | rare |  | 3 | 2021-01-18 | – | none |
| 7 | Grand Targhee (SNOTEL) | 2021-01-27 to 2021-02-02 | 3.54 | rare |  | 3 | 2021-01-24 | 1.70 | common |
| 7 | Independence Pass (SNOTEL) | 2021-02-09 to 2021-02-15 | 2.96 | very rare |  | 3 | 2021-02-06 | 1.10 | common |
| 7 | Copper Mountain (SNOTEL) | 2021-02-10 to 2021-02-16 | 3.53 | very rare |  | 3 | 2021-02-07 | 0.70 | common |
| 7 | Grizzly Peak (SNOTEL) | 2021-02-10 to 2021-02-16 | 2.47 | rare |  | 3 | 2021-02-07 | 1.40 | common |
| 7 | Independence Pass (SNOTEL) | 2021-02-10 to 2021-02-16 | 4.00 | very rare |  | 3 | 2021-02-07 | 1.10 | common |
| 7 | Loveland Basin (SNOTEL) | 2021-02-10 to 2021-02-16 | 2.47 | rare |  | 3 | 2021-02-07 | 0.70 | common |
| 7 | Copper Mountain (SNOTEL) | 2021-02-12 to 2021-02-18 | 3.21 | very rare |  | 3 | 2021-02-09 | 0.70 | common |
| 7 | Independence Pass (SNOTEL) | 2021-02-12 to 2021-02-18 | 3.78 | very rare |  | 3 | 2021-02-09 | 1.10 | common |
| 7 | Loveland Basin (SNOTEL) | 2021-02-12 to 2021-02-18 | 2.24 | rare |  | 3 | 2021-02-09 | 0.70 | common |
| 7 | Copper Mountain (SNOTEL) | 2021-03-12 to 2021-03-18 | 2.19 | rare |  | 3 | 2021-03-09 | 3.10 | very rare |
| 7 | Independence Pass (SNOTEL) | 2021-03-12 to 2021-03-18 | 2.04 | rare |  | 3 | 2021-03-09 | 1.50 | notable |
| 7 | Grand Targhee (SNOTEL) | 2021-12-23 to 2021-12-29 | 3.91 | rare |  | 3 | 2021-12-20 | – | none |
| 7 | Independence Pass (SNOTEL) | 2021-12-23 to 2021-12-29 | 3.35 | very rare |  | 3 | 2021-12-20 | 2.30 | rare |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2021-12-23 to 2021-12-29 | 3.97 | rare |  | 3 | 2021-12-20 | 3.80 | rare |
| 7 | Independence Pass (SNOTEL) | 2022-11-29 to 2022-12-05 | 2.27 | rare |  | 3 | 2022-11-26 | 1.30 | common |
| 7 | Alta-Collins (stake) | 2022-12-24 to 2022-12-30 | 6.34 | rare |  | 3 | 2022-12-21 | 6.66 | rare |
| 7 | Alta-Collins (stake) | 2022-12-25 to 2022-12-31 | 6.46 | rare |  | 3 | 2022-12-22 | 6.66 | rare |
| 7 | Alta-Collins (stake) | 2022-12-26 to 2023-01-01 | 7.30 | very rare |  | 3 | 2022-12-23 | 6.66 | rare |
| 7 | Alta-Collins (stake) | 2022-12-27 to 2023-01-02 | 7.80 | very rare |  | 3 | 2022-12-24 | 6.66 | rare |
| 7 | Grand Targhee (SNOTEL) | 2022-12-27 to 2023-01-02 | 3.37 | rare |  | 3 | 2022-12-24 | 1.60 | common |
| 7 | Snowbird (SNOTEL) | 2022-12-27 to 2023-01-02 | 7.57 | very rare |  | 3 | 2022-12-24 | 4.50 | notable |
| 7 | Alta-Collins (stake) | 2022-12-30 to 2023-01-05 | 7.43 | very rare |  | 3 | 2022-12-27 | 6.66 | rare |
| 7 | Snowbird (SNOTEL) | 2022-12-30 to 2023-01-05 | 7.43 | very rare |  | 3 | 2022-12-27 | 4.50 | notable |
| 7 | Independence Pass (SNOTEL) | 2022-12-31 to 2023-01-06 | 2.96 | very rare |  | 3 | 2022-12-28 | 1.20 | common |
| 7 | Alta-Collins (stake) | 2023-03-10 to 2023-03-16 | 6.72 | rare |  | 3 | 2023-03-07 | 3.56 | common |
| 7 | Snowbird (SNOTEL) | 2023-03-10 to 2023-03-16 | 6.64 | very rare |  | 3 | 2023-03-07 | 3.60 | notable |
| 7 | Snowbird (SNOTEL) | 2023-03-15 to 2023-03-21 | 5.49 | rare |  | 3 | 2023-03-12 | 3.60 | notable |
| 7 | Snowbird (SNOTEL) | 2024-01-09 to 2024-01-15 | 5.01 | rare |  | 3 | 2024-01-06 | 4.80 | notable |
| 7 | Berthoud Summit (SNOTEL) | 2024-02-02 to 2024-02-08 | 2.93 | rare |  | 3 | 2024-01-30 | 1.70 | common |
| 7 | Grand Targhee (SNOTEL) | 2025-01-31 to 2025-02-06 | 3.29 | rare |  | 3 | 2025-01-28 | 2.00 | common |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-01-31 to 2025-02-06 | 3.95 | rare |  | 3 | 2025-01-28 | 4.10 | rare |
| 7 | Grand Targhee (SNOTEL) | 2025-02-01 to 2025-02-07 | 3.97 | rare |  | 3 | 2025-01-29 | 2.00 | common |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-02-01 to 2025-02-07 | 4.59 | very rare |  | 3 | 2025-01-29 | 4.10 | rare |
| 7 | Snowbird (SNOTEL) | 2025-02-01 to 2025-02-07 | 5.25 | rare |  | 3 | 2025-01-29 | 1.30 | common |
| 7 | Alta-Collins (stake) | 2025-03-06 to 2025-03-12 | 6.03 | rare |  | 3 | 2025-03-03 | 5.51 | notable |
| 7 | Snowbird (SNOTEL) | 2025-03-06 to 2025-03-12 | 6.23 | very rare |  | 3 | 2025-03-03 | 3.10 | common |
| 7 | Snowbird (SNOTEL) | 2025-03-13 to 2025-03-19 | 5.45 | rare |  | 3 | 2025-03-10 | 4.20 | notable |
| 7 | Phillips Bench (Teton Pass) (SNOTEL) | 2025-12-17 to 2025-12-23 | 4.76 | very rare |  | 3 | 2025-12-14 | 4.90 | very rare |

