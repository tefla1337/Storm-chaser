# Summit wind and lift status, kept for the storm maps

Saved so the 3D storm maps can one day use measured wind speed and direction (Aybars, Dec 23 2026), and so HRRRCast can be tested. Written by
`.github/workflows/summit_wind.yml` (`pipeline/summit_wind.py` on main). **Raw and unscored.** No forecast, brief or page uses it.
Never pruned. All `_utc` times are UTC. An empty cell means no reading; a 0 is a zero the station sent.

- `wind/YYYY-MM.csv`: every reading NOAA's public MADIS archive holds for the stations below: `time_utc, station, mph, gust_mph, dir`
  (degrees the wind comes from)`, temp_f, flags` (NOAA's check of the speed, then of the direction: V, S, C passed; Q questioned;
  X failed; Z not checked; - none). About two days behind.
- `wind/hours.csv`: each hourly NOAA file asked for: `ok`, `missing` (NOAA does not have it) or `failed`, the readings kept from it, and when.
- `lifts/sensors-YYYY-MM.csv`: wind and temperature the resorts show live, about once an hour. No archive of these was found.
  `feed_time` and `dir` as printed.
- `lifts/status-YYYY-MM.csv`: one row each time a lift's status changes, and one the first time it is seen. Status as printed
  (Alta: open or closed); `(not in feed)` = the resort stopped listing it. `feed_updated` as printed (Copper and Snowbird: unix
  seconds; Alta: mountain time; Jackson prints none per lift).
- `lifts/log.csv`: each look at each resort, `ok` or `failed`. A lift with no new status row did not change on the `ok` looks.
- `cast/YYYY-MM.csv`: **a forecast, not a measurement**: HRRRCast, NOAA's experimental AI version of HRRR, 00z runs, at the stations below
  plus KCCU (Copper's top) and K0CO (Berthoud Pass): `run_utc, lead_h` (hours after the run)`, station, member, mph, dir` (80 m above the
  model's ground; true degrees the wind comes from)`, water_in` (inches of water since the run began). `avg` is the mean of the members'
  u and v, so it reads slow where they disagree on direction; `m00` is one member. The bucket keeps a run about two days.
- `cast/runs.csv`: each run asked for: `ok` (every lead of both members held), `partial` or `missing`, its rows, and when that was last so.

| Station | Mountain | Place | Height ft | Lat | Lon | Note |
|---|---|---|---|---|---|---|
| STORM | Steamboat | Storm Peak Laboratory | 10,531 | 40.4551 | -106.7443 | every 5 minutes |
| AMB | Alta/Snowbird | Mt Baldy | 11,066 | 40.5677 | -111.6374 |  |
| ALT | Alta/Snowbird | top of Collins | 10,443 | 40.571 | -111.631 |  |
| CLN | Alta/Snowbird | Collins | 9,662 | 40.5763 | -111.6383 | mid-mountain, sheltered |
| HDP | Alta/Snowbird | Hidden Peak | 11,000 | 40.5611 | -111.6452 |  |
| IFF | Alta/Snowbird | Cardiff Peak | 10,059 | 40.595 | -111.6519 | across the road from Alta |
| SOLHP | Alta/Snowbird | Honeycomb Peak (Solitude) | 10,488 | 40.6017 | -111.6142 | one ridge north |
| JHS | Jackson | top of the tram | 10,328 | 43.5965 | -110.8691 |  |
| JHR | Jackson | Raymer | 9,657 | 43.6038 | -110.8559 | below the summit; read southeast while the tram top read northwest (Dec 12 and 17 2026) |
| JHBRG | Jackson | Bridger | 9,080 | 43.601 | -110.854 | below the summit |
| JHTTP | Jackson | Teton Top | 8,900 | 43.608 | -110.84 | below the summit |
| JHSSR | Jackson | summit, summer station | 10,400 | 43.597 | -110.871 | stuck at zero much of Dec 2026: do not trust its zeros |
| MGSWY | Jackson | Mt Glory (Teton Pass) | 10,059 | 43.507 | -110.95 | 6 miles southwest of the resort |
| CAABT | A-Basin | summit | 12,462 | 39.6245 | -105.8763 | stopped reporting about Dec 12 2026 |
| CAABP | A-Basin | Pallavicini | 11,920 | 39.6333 | -105.8787 | reported in Jan 2024 and Feb 2025; not seen in Nov or Dec 2026 |
| CALVP | A-Basin | Loveland Pass | 11,890 | 39.6747 | -105.8939 | 3 miles north of the resort |
| CABTP | Winter Park | Berthoud Pass | 11,861 | 39.8019 | -105.7839 | 6 miles south of the resort |
| DDWPE | Winter Park | Eagle Wind | 11,516 | 39.855 | -105.782 | not seen in Nov or Dec 2026; the resort's own feed (lifts/) has an Eagle Wind sensor |
| CAHSB | Copper | Breckenridge Horseshoe Bowl | 11,900 | 39.4753 | -106.0915 | next ridge east of Copper |
| CABP6 | Copper | Breckenridge Peak 6 | 12,573 | 39.4936 | -106.1114 | next ridge east of Copper; long runs of zeros in Dec 2026 |
| CABP8 | Copper | Breckenridge Peak 8 | 12,998 | 39.4727 | -106.1025 | next ridge east of Copper; some runs of zeros |
| CAALP | Aspen | Snowmass Alpine | 11,970 | 39.1682 | -106.9522 |  |
| CABRN | Aspen | Snowmass Big Burn | 11,933 | 39.1694 | -106.9711 |  |
| CAELK | Aspen | Snowmass Elk Camp | 11,379 | 39.1687 | -106.9262 |  |
| CAHPK | Aspen | Highlands Peak | 12,392 | 39.1292 | -106.8769 |  |
| CALOG | Aspen | Highlands Loge | 11,625 | 39.1426 | -106.8736 |  |
