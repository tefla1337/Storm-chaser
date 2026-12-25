# Alta's water in northwest wind: result

Rules and definitions: `research/PLAN.md` section 26. The index is water that fell over what other-flow days' rates say should have; 1.00 = no different.
Days the model had 0.10" or more. Lines marked "beside it" decide nothing.
Inputs (sha256, first 8): reforecast.csv df79f390, alta_collins_daily.csv ee0f6068, snowbird_daily.csv 39b5d50b.

## N1, northwest, warmer than -10 C: shown

- Days / storms: 125 / 106.
- Index 1.16; storms redrawn, 2.5% beyond the bottom 1.04, 1% beyond the top 1.31, 5% beyond the top 1.26; winters redrawn, 5% beyond the bottom 1.07.
- By winter: 2004-05 1.06, 2005-06 1.13, 2006-07 0.88, 2007-08 1.57, 2008-09 1.12, 2009-10 1.22, 2010-11 1.17, 2011-12 1.04, 2012-13 1.59, 2013-14 1.21, 2014-15 1.09, 2015-16 0.97, 2016-17 1.01, 2017-18 1.37, 2018-19 1.72.
- Storm votes (ties dropped): 65.8 of 106. Biggest forecast days: 1.02. Against its own temperature class: 1.17.
- Checks: (a) storms redrawn yes, (b) size yes, (c) winters redrawn yes, (d) winters yes, (e) storm votes yes, (f) biggest days yes, (g) same temperature yes.
- Whole storms: index 1.10, 5% beyond the bottom 1.00 (106 storms against 188 with no northwest day): nothing for storm totals.
- Beside it: snow index 1.07; nearest grid point 1.13; without 4 doubtful dry days 1.17.

| Forecast | days | fell per inch forecast: here | other flow |
|---|---|---|---|
| 0.10" to 0.25" | 62, 180 | 2.74 | 2.04 |
| 0.25" to 0.50" | 37, 164 | 2.17 | 1.84 |
| 0.50" to 1.00" | 22, 110 | 1.70 | 1.62 |
| 1.00"+ | 4, 22 | 1.34 | 1.44 |

## N2, northwest, -10 C or colder: not shown

- Days / storms: 99 / 81.
- Index 1.16; storms redrawn, 2.5% beyond the bottom 1.01, 1% beyond the top 1.36, 5% beyond the top 1.29; winters redrawn, 5% beyond the bottom 1.07.
- By winter: 2005-06 1.55, 2006-07 1.65, 2007-08 1.04, 2008-09 0.90, 2009-10 1.13, 2010-11 1.00, 2011-12 0.85, 2012-13 1.31, 2013-14 0.97, 2014-15 1.67, 2015-16 1.32, 2016-17 1.14, 2017-18 0.88, 2018-19 1.34.
- Storm votes (ties dropped): 53.0 of 81. Biggest forecast days: 0.89. Against its own temperature class: 1.08.
- Checks: (a) storms redrawn yes, (b) size yes, (c) winters redrawn yes, (d) winters yes, (e) storm votes yes, (f) biggest days no, (g) same temperature yes.
- Whole storms: index 1.08, 5% beyond the bottom 0.98 (81 storms against 188 with no northwest day): nothing for storm totals.
- Beside it: snow index 1.66; nearest grid point 1.12; without 4 doubtful dry days 1.18.

| Forecast | days | fell per inch forecast: here | other flow |
|---|---|---|---|
| 0.10" to 0.25" | 52, 180 | 2.58 | 2.04 |
| 0.25" to 0.50" | 36, 164 | 2.29 | 1.84 |
| 0.50" to 1.00" | 11, 110 | 1.38 | 1.62 |
| 1.00"+ | 0, 22 | none | 1.44 |

"At any temperature" may be written: no.

## Water or fluff (described, not tested)

| Days | n | water per inch of water forecast | snow per inch of water | snow per inch of water forecast |
|---|---|---|---|---|
| nw warm | 125 | 2.03 | 10.6 | 21.5 |
| nw cold | 99 | 2.13 | 17.4 | 37.1 |
| other warm | 396 | 1.70 | 10.4 | 17.7 |
| other cold | 80 | 1.96 | 16.1 | 31.5 |
