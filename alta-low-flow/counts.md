# Alta's water in northwest wind: counts only

Rules: `research/PLAN.md` section 26. Forecasts alone; the stake was never opened. Days / storms with 0.10"+ of water forecast. Forecast days missing: 1 (2006-02-06).

The biggest forecast days (top quarter): 0.49" and up.

| Winter | nw warm | nw cold | other warm | other cold | counts for |
|---|---|---|---|---|---|
| 2004-05 | 8 / 6 | 1 / 1 | 26 / 15 | 3 / 2 | N1 |
| 2005-06 | 3 / 3 | 8 / 7 | 39 / 25 | 7 / 6 | N1, N2 |
| 2006-07 | 6 / 5 | 10 / 7 | 20 / 14 | 5 / 3 | N1, N2 |
| 2007-08 | 7 / 7 | 8 / 7 | 28 / 18 | 8 / 5 | N1, N2 |
| 2008-09 | 7 / 7 | 9 / 5 | 25 / 15 | 12 / 9 | N1, N2 |
| 2009-10 | 7 / 6 | 5 / 4 | 22 / 15 | 4 / 3 | N1, N2 |
| 2010-11 | 15 / 10 | 7 / 6 | 35 / 23 | 6 / 4 | N1, N2 |
| 2011-12 | 9 / 8 | 4 / 4 | 18 / 12 | 6 / 4 | N1, N2 |
| 2012-13 | 7 / 7 | 11 / 8 | 22 / 16 | 5 / 4 | N1, N2 |
| 2013-14 | 13 / 10 | 4 / 4 | 28 / 15 | 3 / 3 | N1, N2 |
| 2014-15 | 8 / 7 | 6 / 5 | 15 / 14 | 1 / 1 | N1, N2 |
| 2015-16 | 12 / 11 | 9 / 7 | 22 / 16 | 3 / 3 | N1, N2 |
| 2016-17 | 6 / 6 | 5 / 4 | 34 / 20 | 7 / 5 | N1, N2 |
| 2017-18 | 8 / 7 | 5 / 5 | 23 / 14 | 3 / 3 | N1, N2 |
| 2018-19 | 9 / 6 | 7 / 7 | 39 / 18 | 7 / 6 | N1, N2 |
| **All** | 125 / 106 | 99 / 81 | 396 / 250 | 80 / 61 | |
| **Biggest** | 28 / 27 | 12 / 12 | 124 / 100 | 11 / 9 | |

| Forecast | nw warm | nw cold | other warm | other cold |
|---|---|---|---|---|
| 0.10" to 0.25" | 62 / 57 | 52 / 44 | 138 / 115 | 42 / 38 |
| 0.25" to 0.50" | 37 / 34 | 36 / 36 | 137 / 119 | 27 / 25 |
| 0.50" to 1.00" | 22 / 22 | 11 / 11 | 100 / 84 | 10 / 8 |
| 1.00"+ | 4 / 4 | 0 / 0 | 21 / 19 | 1 / 1 |

Storms: 357; with no northwest day: 188; with a warm northwest day 106, a cold one 81.

- N1 (northwest, warmer than -10 C): enough to score; 15 winters count; bands used 4; check (g) can block.
- N2 (northwest, -10 C or colder): enough to score; 14 winters count; bands used 4; check (g) can block.

# The rules tried on invented falls

400 tries a cell. In 100 tries: shown / no / opposite, N1 then N2. `alta_low_flow.py power`.

| Scatter | True index | N1 | N2 |
|---|---|---|---|
| less | 1.00 | 1.5 / 25.2 / 1.2 | 1.5 / 21.0 / 1.8 |
| less | 1.10 | 14.2 / 7.0 / 0.5 | 10.2 / 5.0 / 0.0 |
| less | 1.25 | 50.2 / 0.5 / 0.0 | 49.8 / 0.2 / 0.0 |
| less | 1.50 | 94.0 / 0.0 / 0.0 | 92.0 / 0.0 / 0.0 |
| more | 1.00 | 1.2 / 19.8 / 2.0 | 1.0 / 17.0 / 2.8 |
| more | 1.10 | 8.0 / 8.2 / 0.8 | 5.5 / 6.5 / 1.2 |
| more | 1.25 | 26.2 / 1.0 / 0.2 | 22.5 / 1.2 / 0.0 |
| more | 1.50 | 69.8 / 0.2 / 0.0 | 66.8 / 0.0 / 0.0 |
