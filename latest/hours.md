# Snow by the hour at the day-trip resorts (generated)

**HRRR against NBM, Sat 12/26 ski day (4 pm Fri to 4 pm Sat; HRRR 12z, NBM 12z): no big gap (3"+) at Winter Park, Copper, A-Basin, Steamboat summit, Snowmass.** Information only: it doesn't say which is right.

Written Sat 12/26 7:21 am MT. The models' own snowfall in inches, a forecast only. **If this was written over 2 hours ago, or it is now past a "newer run due up" or "stale after" time below, dispatch the flow workflow once and read this again** (`playbook/method.md`, "Live questions").
"missing" and "part" mean hours we do not have: never read them as no snow.

How they have done (descriptions, not tests; `research/backtest.md`, "Short range against NBM, same time" and "Short range: HRRR at the gauges, the Collins stake and the resorts"): at A-Basin and Copper HRRR's 24 h snow sat farther from the report than the same hour's NBM, the morning before, on days either said 3"+; and on HRRR's bigger days its snow ran high at Steamboat, A-Basin and Copper pooled; the same hour's NBM ran high on its bigger days too. That NBM was v4.x; today's is v5.x. Winter Park and Snowmass are not in those counts. Neither section tests the hours within a day.

The 5 am cut is where the Copper, A-Basin, Steamboat and Jackson morning reports end (Alta's: 4 am MST; Winter Park and Snowmass state no hours; `pipeline/obs.json`): the first column is the one to set beside a resort's "since the lifts closed" number.

## Still to come today, from 7 am

To paste, then each model's own. Rounded to the half inch; what each word means: `pipeline/snow_hours.py`, "STILL TO COME".
Snow between a gauge's last reading and 7 am is in neither the gauge nor these numbers: an hour or two.

- **Winter Park:** Little falling now. Under 0.5" more by 9, under 0.5" by noon. No real snow through 4 pm.
  - HRRR 0.01 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.04 this hour, 0.1 by 9, 0.1 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am
- **Copper:** Little falling now. No more by noon. No real snow through 4 pm.
  - HRRR 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am
- **A-Basin:** Little falling now. No more by noon. No real snow through 4 pm.
  - HRRR 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am
- **Steamboat summit:** Little falling now. Under 0.5" more by 9, under 0.5" by noon. No real snow through 4 pm.
  - HRRR 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.04 this hour, 0.1 by 9, 0.1 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am
- **Snowmass:** Little falling now. No more by noon. No real snow through 4 pm.
  - HRRR 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am
- **Alta:** Little falling now. No more by noon. No real snow through 4 pm.
  - HRRR 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am
- **Jackson (Rendezvous Bowl):** Little falling now. No more by noon. No real snow through 4 pm.
  - HRRR 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am; NBM 0.00 this hour, 0.0 by 9, 0.0 by noon, 0.0 noon to 4, tapers Sat 12/26 7:00 am

## Current ski day: Sat 12/26 (from 4 pm Fri)

- HRRR: 12z run (started Sat 12/26 5:00 am), read Sat 12/26 7:15 am; stale after Sat 12/26 3:00 pm; hours before it started from the 18z, 00z, 06z runs. Newer run (18z) due up by Sat 12/26 12:28 pm.
- NBM: 12z run (started Sat 12/26 5:00 am), read Sat 12/26 6:17 am; stale after Sat 12/26 3:00 pm; hours before it started from the 18z, 00z, 06z runs. Newer run (18z) due up by Sat 12/26 12:12 pm.

| Resort | Model | Lifts' close to report, 4 pm to 5 am | Report to first chair, 5 to 9 am | 9 am to noon | Noon to close, 4 pm | Heaviest three hours |
|---|---|---|---|---|---|---|
| Winter Park | HRRR | 0.1 | 0.0 | 0.0 | 0.0 | 8 pm to 11 pm: 0.1 |
| Winter Park | NBM | 0.4 | 0.2 | 0.0 | 0.0 | 11 pm to 2 am: 0.2 |
| Copper | HRRR | 1.2 | 0.1 | 0.0 | 0.0 | 2 am to 5 am: 0.6 |
| Copper | NBM | 0.7 | 0.0 | 0.0 | 0.0 | 9 pm to 12 am: 0.5 |
| A-Basin | HRRR | 0.2 | 0.1 | 0.0 | 0.0 | 3 am to 6 am: 0.1 |
| A-Basin | NBM | 0.1 | 0.0 | 0.0 | 0.0 | 12 am to 3 am: 0.1 |
| Steamboat summit | HRRR | 2.1 | 0.1 | 0.0 | 0.0 | 8 pm to 11 pm: 2.1 |
| Steamboat summit | NBM | 2.9 | 0.2 | 0.0 | 0.0 | 9 pm to 12 am: 1.5 |
| Snowmass | HRRR | 0.2 | 0.0 | 0.0 | 0.0 | 9 pm to 12 am: 0.2 |
| Snowmass | NBM | 0.7 | 0.0 | 0.0 | 0.0 | 9 pm to 12 am: 0.4 |
| Alta | HRRR | 1.6 | 0.0 | 0.0 | 0.0 | 4 pm to 7 pm: 1.4 |
| Alta | NBM | 1.6 | 0.0 | 0.0 | 0.0 | 4 pm to 7 pm: 1.3 |
| Jackson (Rendezvous Bowl) | HRRR | 2.6 | 0.0 | 0.0 | 0.0 | 4 pm to 7 pm: 2.0 |
| Jackson (Rendezvous Bowl) | NBM | 1.9 | 0.0 | 0.0 | 0.0 | 4 pm to 7 pm: 1.4 |

Each hour, HRRR / NBM (the hour starting at the time shown; 0.0 = under 0.05; – = missing):

| MT | Winter Park | Copper | A-Basin | Steamboat summit | Snowmass |
|---|---|---|---|---|---|
| Fri 4 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Fri 5 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Fri 6 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Fri 7 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Fri 8 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Fri 9 pm | 0.0 / 0.0 | 0.1 / 0.1 | 0.0 / 0.0 | 0.8 / 0.5 | 0.1 / 0.1 |
| Fri 10 pm | 0.1 / 0.0 | 0.2 / 0.2 | 0.1 / 0.0 | 1.4 / 0.5 | 0.1 / 0.2 |
| Fri 11 pm | 0.0 / 0.1 | 0.1 / 0.2 | 0.0 / 0.0 | 0.0 / 0.6 | 0.1 / 0.1 |
| Sat 12 am | 0.0 / 0.1 | 0.1 / 0.0 | 0.0 / 0.0 | 0.0 / 0.5 | 0.0 / 0.1 |
| Sat 1 am | 0.0 / 0.1 | 0.1 / 0.0 | 0.0 / 0.0 | 0.0 / 0.4 | 0.0 / 0.0 |
| Sat 2 am | 0.0 / 0.1 | 0.2 / 0.0 | 0.0 / 0.0 | 0.0 / 0.2 | 0.0 / 0.0 |
| Sat 3 am | 0.0 / 0.0 | 0.1 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 |
| Sat 4 am | 0.0 / 0.0 | 0.3 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 |
| Sat 5 am | 0.0 / 0.0 | 0.1 / 0.0 | 0.1 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 |
| Sat 6 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 7 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 8 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 9 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 10 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 11 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 12 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 1 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 2 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 3 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |

## Next ski day: Sun 12/27 (from 4 pm Sat)

- HRRR: 12z run (started Sat 12/26 5:00 am), read Sat 12/26 7:15 am; stale after Sat 12/26 3:00 pm. Newer run (18z) due up by Sat 12/26 12:56 pm.
- NBM: 12z run (started Sat 12/26 5:00 am), read Sat 12/26 6:17 am; stale after Sat 12/26 3:00 pm. Newer run (18z) due up by Sat 12/26 12:14 pm.

| Resort | Model | Lifts' close to report, 4 pm to 5 am | Report to first chair, 5 to 9 am | 9 am to noon | Noon to close, 4 pm | Heaviest three hours |
|---|---|---|---|---|---|---|
| Winter Park | HRRR | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| Winter Park | NBM | 0.0 | 0.0 | 0.0 | 0.2 | 11 am to 2 pm: 0.1 |
| Copper | HRRR | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| Copper | NBM | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| A-Basin | HRRR | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| A-Basin | NBM | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| Steamboat summit | HRRR | 0.0 | 0.0 | 0.0 | 1.5 | 1 pm to 4 pm: 1.5 |
| Steamboat summit | NBM | 0.0 | 0.0 | 0.4 | 0.7 | 11 am to 2 pm: 0.7 |
| Snowmass | HRRR | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| Snowmass | NBM | 0.0 | 0.0 | 0.0 | 0.0 | none reach 0.1 |
| Alta | HRRR | 0.2 | 1.1 | 0.0 | 0.0 | 3 am to 6 am: 0.9 |
| Alta | NBM | 1.1 | 1.1 | 0.0 | 0.0 | 4 am to 7 am: 1.5 |
| Jackson (Rendezvous Bowl) | HRRR | 3.1 | 0.6 | 0.7 | 0.0 | 12 am to 3 am: 1.6 |
| Jackson (Rendezvous Bowl) | NBM | 1.9 | 1.1 | 0.4 | 0.1 | 2 am to 5 am: 1.2 |

Each hour, HRRR / NBM (the hour starting at the time shown; 0.0 = under 0.05; – = missing):

| MT | Winter Park | Copper | A-Basin | Steamboat summit | Snowmass |
|---|---|---|---|---|---|
| Sat 4 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 5 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 6 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 7 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 8 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 9 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 10 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sat 11 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 12 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 1 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 2 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 3 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 4 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 5 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 6 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 7 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 8 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 9 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| Sun 10 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 |
| Sun 11 am | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.2 | 0.0 / 0.0 |
| Sun 12 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.2 | 0.0 / 0.0 |
| Sun 1 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.2 | 0.0 / 0.0 |
| Sun 2 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.7 / 0.2 | 0.0 / 0.0 |
| Sun 3 pm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.5 / 0.1 | 0.0 / 0.0 |

## Points
Each model is read at its cell nearest the resort's point (`research/hrrr_points.json`), not at the stake.

| Resort | Snow stake | HRRR cell | NBM cell |
|---|---|---|---|
| Winter Park | 10,350 ft | 9,627 ft | 10,361 ft |
| Copper | 11,250 ft | 10,931 ft | 11,349 ft |
| A-Basin | 11,500 ft | 11,257 ft | 12,094 ft |
| Steamboat summit | 10,580 ft | 9,757 ft | 10,447 ft |
| Snowmass | 10,610 ft | 8,929 ft | 9,712 ft |
| Alta | 9,662 ft | 9,269 ft | 9,485 ft |
| Jackson (Rendezvous Bowl) | 9,580 ft | 8,921 ft | 10,247 ft |
