# Observation clocks: Alta-Collins daily record and SNOTEL daily values

Investigation, Dec 15 2026. Observations and documentation only; no forecast, backtest result or
scorecard was opened. Raw downloads are in `raw/`, scripts in `scripts/`. About 15 requests in all
(AWDB 8 incl. two 403s retried after a minute, Hive 3, web pages 4).

## Q1. What hours does an Alta-Collins daily row cover?

**Answer.** Alta's daily row for date D is the sum of the two 12 h Collins observations taken at
0400 and 1600 LST on D and 0400 LST on D+1: it covers **04:00 MST on D to 04:00 MST on D+1**, i.e. the
snow that is in the report on the morning of D+1, dated by the day it fell. Snow (board) and water
(core) come from the same two observations, so the water dates line up with the snow exactly.

**Sources (read, not inferred):**
- University of Utah / Steenburgh & Wasserstein, Alta-Collins 2023-24 dataset readme
  (https://hive.utah.edu/records/6hdjr-stw17, file STEENBURGH_readme20250408.txt; landing page
  https://hive.utah.edu/concern/datasets/08612n598):
  - "Observations were collected at 0400 and 1600 LST on a standard snowboard"
  - "LPE was based on a core collected and weighed with a Snowmetrics coring tube."
  - Time stamp is "The start time of a 12-hr observing period" ("apparently has a long history at Alta").
  - Data "derived from ... Alta Ski Area Avalanche Office/Alta Ski Area".
  - The readme does not say in so many words that the core is taken from the same board as the snow
    reading, only that both are made at 0400/1600.
- alta.com: /weather and the 2023-24 and 2024-25 season recaps
  (https://www.alta.com/weather, https://www.alta.com/stories/2023-24-season-recap,
  https://www.alta.com/stories/2024-25-season-recap) describe the Collins plot ("Collins Gulch at an
  elevation of 9,662 feet", daily observations since 1980) but **do not state** observation times, the
  daily window, the water method or how the history chart dates days. obs.json's "4 am and 4 pm"
  is supported by the Hive readme, not (as far as found) by alta.com.

**Data check 1 (observations vs observations, decisive):** alta.com daily rows (climo branch,
`data/alta_collins_daily.csv`) against the Hive 12 h file for Oct 2 2023 - Apr 28 2024, all days with
any snow or water (`scripts/alta_vs_hive.py`):

| Grouping of 12 h obs for alta.com date D | days | snow exact | water exact |
|---|---|---|---|
| 04 D -> 04 D+1 (obs stamped D 04 + D 16) | 94 | **94** | **93** |
| 16 D-1 -> 16 D | 110 | 17 | 3 |
| 04 D-1 -> 04 D | 118 | 9 | 0 |
| 04 D+1 -> 04 D+2 | 118 | 9 | 0 |

The one water miss (2024-03-03: 0.32 vs 0.31) is a 0.01" typo-level difference. Example, Feb 3 2024:
alta.com 12" / 0.80"; Hive D04 3.0"/0.30" + D16 9.0"/0.50".

**Data check 2 (Alta daily water vs Atwater SNOTEL 1308:UT hourly PREC, Nov 11 - Dec 13 2026):**
SNOTEL hourly times are UTC-8 (PST); 04 MST = 03 PST. Each SNOTEL point is the median of three hourly
reads (+-1 h) to damp the gauge's 0.1" jitter (`scripts/alta_vs_snotel.py`). Days with Alta >= 0.15"
or SNOTEL >= 0.2" in any column:

| Alta date D | Alta water | A: SNOTEL day (00-00 PST D = 01-01 MST) | B: 24 h ending 04 MST D | C: 24 h ending 04 MST D+1 |
|---|---|---|---|---|
| 11-13 | 0.25 | 0 | 0 | 0.2 |
| 11-14 | 0.42 | 0.7 | 0.2 | 0.5 |
| 11-15 | 0.00 | 0 | 0.5 | 0 |
| 11-17 | 1.91 | 1.6 | 0 | 1.6 |
| 11-18 | 0.00 | 0.1 | 1.6 | 0.1 |
| 11-19 | 1.00 | 0.7 | 0.1 | 0.8 |
| 11-20 | 0.99 | 0.7 | 0.8 | 0.7 |
| 11-21 | 0.09 | 0.2 | 0.7 | 0.1 |
| 11-27 | 0.07 | 0 | 0 | 0.2 |
| 11-28 | 0.85 | 0.9 | 0.2 | 0.7 |
| 11-29 | 0.00 | 0 | 0.7 | 0 |
| 11-30 | 0.15 | 0.1 | 0 | 0.1 |
| 12-03 | 0.28 | 0 | 0.1 | 0.2 |
| 12-04 | 1.20 | 1.0 | 0.2 | 0.8 |
| 12-05 | 0.63 | 0.6 | 0.8 | 0.6 |
| 12-06 | 0.00 | 0 | 0.6 | 0 |
| 12-11 | 0.48 | 0.3 | 0 | 0.4 |
| 12-12 | 0.59 | 0.7 | 0.4 | 0.6 |
| 12-13 | 0.37 | 0.4 | 0.6 | 0.5 |

All 33 days: A r = 0.96, MAE 0.09"; **B r = 0.03, MAE 0.33"**; **C r = 0.98, MAE 0.07"**. Alta wet days
where SNOTEL had at least half of Alta's water: A 11/13, B 4/13, C 13/13. Decisive against B (the row is
not the 24 h ending on D's own morning). A and C are only 3 h apart, so SNOTEL alone separates them only
weakly (C wins on 11-13 and 12-03, starts between 01 and 04 MST); the Hive match above is what settles it.

**Consequence.** An Alta row dated D is the water and snow of the report on the morning of D+1. The
water uses exactly the same hours as the snow, so the obs.json `water_note` "how its dates line up with
report mornings ... unsettled" can be closed: Alta water for morning M = Alta row dated M-1. Against a
SNOTEL day D the Alta row runs 3 h later in winter (01 MST vs 04 MST at both ends).

## Q2. What does one SNOTEL "day" cover, and does the scorer match it?

**Answer.** An AWDB DAILY PREC or WTEQ value dated D is the reading at **00:00 PST (UTC-8) on D+1**, the
end of day D, for every station in this project (all 11 report dataTimeZone -8). Daily new water for D
(`fetch_obs.daily_water`: PREC[D] - PREC[D-1]) therefore covers 00:00-24:00 PST on D = **01:00 MST D to
01:00 MST D+1** (02:00 MDT to 02:00 MDT in daylight time). The scorer and the forecast window use
00:00-24:00 America/Denver, so the observation day starts and ends **1 h later in standard time and 2 h
later in daylight time**.

**Documentation (read):**
- AWDB REST OpenAPI spec (https://wcc.sc.egov.usda.gov/awdbRestApi/v3/api-docs), /data parameter
  `periodRef`: data returned "with a timestamp at the START ... or the END", default **END**. The
  project's requests (fetch_obs.py, build_climo.py) do not pass periodRef, so they get END.
  `dataTimeZone`: "The timezone offset from GMT of the data for the station".
- TSTool AWDB datastore reference, State of Colorado
  (https://opencdss.state.co.us/tstool/latest/doc-user/datastore-ref/NRCS-AWDB/NRCS-AWDB/): SNOTEL hourly
  data are "recorded in Pacific Standard Time (PST)"; daily values are "a day spanning midnight to
  midnight for PST"; with periodRef=END the 00:00 reading of Apr 28 is assigned to Apr 27. A few
  stations (some Alaska) use local time. Third-party documentation, consistent with the NRCS spec.
- Station metadata (`/stations`): dataTimeZone -8.0 for 1082:WY, 1308:UT, 1326:CO, 335:CO, 415:CO,
  505:CO, 542:CO, 602:CO, 689:WY, 766:UT, 825:CO. No daylight shift: the offset is fixed.

**Data (verified):** for each daily value, which hourly reading (offset from 00:00 of D, station time)
equals it, over days where the hourly value changes within +-24 h (`scripts/match.py`):

| Station | Element | informative days | matches at +24 h (00:00 D+1) | next best |
|---|---|---|---|---|
| Atwater 1308:UT | PREC | 31 | **31** | +22/+23 h: 26 |
| Atwater 1308:UT | WTEQ | 34 | **34** | +23 h: 26 |
| Phillips Bench 689:WY | PREC | 35 | **35** | +22/+23 h: 26 |
| Phillips Bench 689:WY | WTEQ | 35 | **35** | +22/+23 h: 21 |

Examples, Atwater PREC: Dec 12 daily 20.3; hourly Dec 12 23:00 20.0, **Dec 13 00:00 20.3**, Dec 13 01:00
20.0. Nov 17 daily 14.4; hourly Nov 17 00:00 12.8, Nov 18 00:00 14.4. Daily start-of-day (D 00:00) is
ruled out by every storm day.

**Code read (not changed):**
- `pipeline/fetch_obs.py` `daily_water`: water[D] = PREC_daily[D] - PREC_daily[D-1] -> 00-24 PST on D.
  `latest/obs.md` labels it "day ending at midnight" (midnight PST, not MT).
- `pipeline/score_forecasts.py`: header says forecast windows are "calendar days MT (midnight to
  midnight, like SNOTEL's daily water)"; `window_obs` sums water[D] over start..end; `nbm_for` sums NBM
  hours with `MT = ZoneInfo("America/Denver")`, `a = start 00:00 MT`, `b = end+1 00:00 MT`.
  So forecast/NBM window = 00:00 MT start -> 00:00 MT end+1; observed = 00:00 PST start -> 00:00 PST
  end+1 = 01:00 MST (02:00 MDT).

**Consequence.** The observation window starts and ends 1 h after the scorer's window from early
November to the second Sunday in March, 2 h after it from then on. For a window of N days, the forecast
counts the hour(s) just after MT midnight at the start that the observation does not, and the
observation counts the hour(s) just after MT midnight following the end that the forecast does not. At
most 1/24 (2/24 in daylight time) of the window's hours move, and only water falling across those
boundary hours matters; storm-total windows that start and end in dry hours are unaffected. The bias is
not one-signed. The header comment "like SNOTEL's daily water" is wrong by that 1-2 h.

## What would remove remaining doubt
- Q1: a statement from Alta (avalanche office) on whether "0400 LST" is kept as 0400 MST (05 MDT) after
  the March clock change or follows the wall clock; and whether the water core comes from the same board.
  A spring hourly SNOTEL vs Hive 12 h comparison (one more AWDB request) could test the first.
- Q2: an NRCS (not third-party) statement that hourly AWDB timestamps are instantaneous readings at the
  stamped PST time. The daily=00:00 D+1 identity is verified; that 00:00 means 00:00 PST rests on the
  station dataTimeZone and the TSTool doc.

## Deferred
- The Alta `density` column does not equal water/snow on many rows (e.g. Nov 18 2026: snow 0, density 5;
  Dec 13: snow 5, water 0.37, density 0). It looks like it comes from a different observation or is lagged.
  build_climo.py uses density <= 10 for "light snow" and powder days; worth checking before trusting it.
- Alta vs SNOTEL: SNOTEL daily water and the Alta row differ by 3 h in winter (01 vs 04 MST). Any
  comparison of the two (climo lane, sensor notes) should use Alta row D vs SNOTEL 03-03 PST if hourly is
  available.
- `latest/obs.md` heading "day ending at midnight" should say midnight PST (01:00 MST).
- AWDB returned HTTP 403 to two requests 4 s apart; a 60 s pause cleared it. The pipeline's retry logic
  may want a longer back-off.

## Commands
```
git -C storm-chaser fetch --depth 1 origin climo:refs/remotes/origin/climo
git -C storm-chaser show origin/climo:data/alta_collins_daily.csv > raw/alta_daily.csv
A=https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data
curl "$A?stationTriplets=1308:UT:SNTL&elements=PREC,WTEQ&duration=DAILY&beginDate=2026-11-10&endDate=2026-12-15"
curl "$A?stationTriplets=1308:UT:SNTL&elements=PREC,WTEQ&duration=HOURLY&beginDate=2026-11-10%2000:00&endDate=2026-12-15%2023:00"
(same two for 689:WY:SNTL)
curl ".../services/v1/stations?stationTriplets=<all 11>&returnStationElements=false"
curl https://wcc.sc.egov.usda.gov/awdbRestApi/v3/api-docs
curl -L "https://hive.utah.edu/records/6hdjr-stw17/files/STEENBURGH_readme20250408.txt?download=1"
curl -L "https://hive.utah.edu/records/6hdjr-stw17/files/20250409_CLN_2023_2024_complete_Wasserstein.csv?download=1"
python3 -I scripts/match.py raw/atw_daily.json raw/atw_hourly.json      # and phb_*
python3 -I scripts/alta_vs_hive.py raw/alta_daily.csv raw/cln_2324.csv
python3 -I scripts/alta_vs_snotel.py raw/alta_daily.csv raw/atw_hourly.json 2026-11-11 2026-12-13
```
