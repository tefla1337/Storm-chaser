# Sources

## Expert writing (read every run)
| Source | Covers | Access | Notes |
|---|---|---|---|
| Wasatch Weather Weenies — Jim Steenburgh | Wasatch | Public: wasatchweatherweenies.blogspot.com | Academic, strongest on model limits. Not daily. |
| OpenSnow Utah Daily Snow — Evan Thayer | Utah | Subscriber: opensnow.com/dailysnow/utah | Daily in season. Uses OpenSnow PEAKS models + NBM. |
| OpenSnow Jackson Hole–Targhee Daily Snow — Alan Smith | Tetons | Subscriber: opensnow.com/dailysnow/jacksonhole | Daily. Posts measured recaps (SLR, density, peak gusts) — great for verification. |
| NWS Area Forecast Discussions | All | Public: SLC (Utah), RIW (Jackson), BOU/GJT (Colorado), ABQ (Taos) | Forecasters often say which models they discount. |
| Avalanche centers | All | Public: UAC, Bridger-Teton, CAIC, Taos Avalanche Center | Danger level + wind slab info feed the "too big" and "wind board" checks. |

OpenSnow post URLs follow `opensnow.com/dailysnow/<region>/post/<ID>`; IDs are per-region, and each
post links to the previous one. A web search finds older posts by date. Read through the user's
own signed-in account at a modest pace; store rules and short notes, not copies of posts.

## Model and guidance data
| Source | What | Access |
|---|---|---|
| U of Utah Weather Center (weather.utah.edu) | Utah Snow Ensemble (downscaled), HRRR-snow, RRFS snow ensemble, Little Cottonwood text forecasts, lake-effect guidance | Public |
| Open-Meteo ensemble API | ECMWF IFS ENS (51), ECMWF AIFS ENS (51), GFS ensemble (31), AI GFS ensemble (31), Google WeatherNext 2 (64): snowfall, freezing level, winds | Free, non-commercial. Not reachable from the Claude cloud workspace; fetch from GitHub Actions. |
| WeatherBell | Maps, meteograms | Subscriber, no API. Read in browser when useful. |

## Verification data
| Source | What |
|---|---|
| Alta-Collins (MesoWest / Utah Avalanche Center) | Upper Little Cottonwood snowfall and SWE |
| SNOTEL | Snow depth / SWE at nearby sites |
| Resort snow reports | Reported 24h / storm totals |
| Forecaster recaps | Alan Smith posts measured totals, SLR, density and peak gusts after storms |
