# NBM and GEFS archive sizing for the lead-time backtest (Dec 15 2026)

This is a sizing job only. It reads forecasts only: no observations were fetched and forecast accuracy was not judged.
Sites come from `pipeline/flow.json`, which differs from the brief's list: CABTP = Berthoud Pass 39.798/-105.777, SCEC2 = E Eisenhower Tunnel 39.68/-105.91, CO070 = Vail Pass 39.531/-106.216, SMASS = 39.19/-106.95, JHRV 43.595, GTFM -110.934.
Scripts are in `bin/`. Decoded samples are in `data/`, and the listings and idx files are in `*.txt` and `idx/`. Total downloaded was about 150 MB.

Evidence key: **L** = seen in an S3 listing or idx file. **D** = decoded from GRIB2. **I** = inferred.

## A. NBM (`noaa-nbm-grib2-pds`)
1. **Layout (L).** Core files are at `blend.YYYYMMDD/HH/core/blend.tHHz.core.fFFF.co.grib2`, with a `.idx` beside each. The archive runs from 2020-05-18 to today. Three whole days are missing: 2020-10-23 to 2020-10-25.
   - Each day has 24 hourly cycles, and every cycle runs 259–264 h (about 11 days). The 00/06/12/18z cycles have 100 files: hourly to f036, 3-hourly to f192, then 6-hourly to f264. The 01/07/13/19z cycles are hourly to f264. Other cycles end at f259–f262. The pattern was the same on 2020-11-15 and 2026-02-15.
   - A `qmd/` folder (percentiles) exists at 00/06/12/18z, hourly f001–f276.
   - One 00z CONUS core run is about 9.5 GB in 2020 and 10.6 GB in 2026.
   - Layout changes seen in the listings:
     - **2023-01-17:** the core idx at f168 shrank from 156 to 66 records. Snow percentiles and probabilities beyond about 48 h left the core files (likely NBM v4.1, **I**). By 2023-02-08 the count was 68.
     - Between 2024-02 and 2025-01, a `global` region file appeared.
     - By 2026, qmd had grown to about 0.7 GB per file at f120 (0.34 GB in 2020), adding wind/gust percentiles and more QPF probability thresholds.
2. **Fields (L).** Every file has an idx, so one field can be read by byte range.
   - **Core:** deterministic APCP for 6 h (`(h-6)-h hour acc fcst:`) at every 6-hour lead and 1 h windows; probability of >0.254 mm for 6 h and 12 h; deterministic ASNOW for 6 h; SNOWLR and SNOWLVL. Core has no 24 h deterministic QPF.
   - **Snow percentiles:**
     - Up to 2023-01-16, core had 24, 48 and 72 h ASNOW percentiles (5/10/25/50/75/90/95) and 10 probability thresholds out to day 7 or later.
     - From 2023-01-17, snow percentiles exist only to about f048. At f072 and beyond there is only the deterministic 6 h ASNOW.
   - **Qmd:** APCP 6 h, 12 h and 24 h, each with the 1–99% percentiles (99 levels), an unlabelled ("bare") value and probabilities, at every 6-hour lead to day 11. This is present in both 2020 and 2026.
   - **No terrain or orography field** is in core or qmd, so grid-cell elevation could not be read from these files.
3. **Real read (D).** `bin/nbm_qpf_points.py 20240215 00` read the 6 h QPF for f006–f168 (28 fields).
   - Cost: **56 requests** (idx + range per field), **33.0 MB**, **27.6 s**, about 1.18 MB per message.
   - Grid: Lambert conformal 2345×1597, 2.54 km.
   - Nearest grid point: CLN 0.06 km, JHRV 1.58, GTFM 1.51, STORM 0.59, CABTP 0.76, SCEC2 0.90, CO070 1.47, SMASS 0.99 km.
   - 6 h QPF in mm (forecast only):
```
CLN     2.3  2.8 15.5  2.0  1.5  1.8  3.3  2.3  0.5  0.0  0.0  0.0  0.0  0.5  4.3  4.6  1.0  0.0  0.0  0.5  2.0  2.5  2.5  3.8  5.3  4.6  7.1  7.4 | 78.2
JHRV    3.3  8.6  7.6  3.6  5.3  9.9  5.8  1.5  0.3  0.0  0.0  0.0  0.0  0.0  1.0  2.8  1.3  0.3  0.0  0.0  0.3  3.6  2.8  2.8  1.5  2.5  4.3  1.8 | 70.9
GTFM    1.3  7.9  5.6  2.5  3.0  7.6  4.3  1.0  0.3  0.0  0.0  0.0  0.0  0.0  1.0  2.8  1.8  0.3  0.0  0.0  0.3  4.1  3.3  2.5  2.0  2.5  2.5  1.8 | 58.4
STORM   0.8  0.0  0.5  5.6  5.3  3.3  3.0  4.1  2.3  0.8  0.0  0.0  0.0  0.0  0.0  2.3  3.3  1.0  0.5  0.0  0.0  0.0  0.8  1.3  1.0  2.3  2.8  3.8 | 44.7
CABTP   0.0  0.0  0.0  1.3  1.8  0.5  0.8  2.0  2.8  1.3  0.3  0.0  0.0  0.0  0.0  0.5  0.8  0.8  0.0  0.0  0.0  0.0  0.0  0.0  0.0  0.5  0.8  2.5 | 16.5
SCEC2   0.0  0.0  0.0  0.8  0.5  0.3  0.5  1.0  2.0  0.8  0.3  0.0  0.0  0.0  0.0  0.5  0.5  0.3  0.0  0.0  0.0  0.0  0.0  0.0  0.0  0.3  0.5  1.8 |  9.9
CO070   0.0  0.0  0.0  2.3  1.8  0.3  0.8  1.0  1.3  0.8  0.3  0.0  0.0  0.0  0.0  0.5  0.5  0.3  0.0  0.0  0.0  0.0  0.0  0.0  0.0  0.3  1.0  1.3 | 12.2
SMASS   0.0  0.0  0.0  2.0  0.5  0.3  0.0  0.5  0.3  0.0  0.0  0.0  0.0  0.0  0.0  0.5  0.8  0.3  0.0  0.0  0.0  0.0  0.0  0.0  0.0  0.5  0.5  1.3 |  7.4
```
   - **Qmd check (D, `bin/nbm_qmd_check.py`).** The qmd bare 24 h value is **not** the sum of the four core 6 h values for the same 24 h window. Examples: STORM day 2 is 15.7 from core vs 19.6 from qmd; CLN day 7 is 24.4 vs 16.2. They are different products, so pick one and keep it.
   - Each qmd record is about 1.6 MB, and a qmd idx is about 60 KB.
4. **Full-job estimate.** The job is one 00z run per day, Nov 1–Apr 30, over 6 seasons: 1,087 cycles.
   - **Gaps (L, scanned every 00z cycle):** 2021-01-22 (no core at any hour) and 2021-01-23 00z (empty; 06z and 12z exist). Every other cycle reached f264.
   - Rates come from step 3: about 2 requests, 1.18 MB and 1.0 s per field, including 0.25 s pauses.

| Variant | Per cycle | Requests | GB | Hours (1 reader) |
|---|---|---|---|---|
| Core 6 h QPF f006–f240 (40 fields; 3-day windows starting at days 3/5/7, 7-day window starting at day 3) | 80 req / 47 MB | 87k | 51 | ~12 |
| Core 6 h QPF f006–f264 (whole run) | 88 req / 52 MB | 96k | 56 | ~13 |
| Qmd 24 h bare, days 1–10 | 20 req / 17 MB | 22k | 18 | ~3 |
| Qmd 24 h p10/p50/p90 plus bare, days 1–10 | 50 req / 66 MB | 54k | 72 | ~7.5 |

   A 7-day window starting at day 5 or 7 needs f288–f336, which the NBM does not reach (max f264).
   **GitHub Action (I):** the core variant fits as 3 jobs of 2 seasons each (about 4 h each), or one season per job. Nothing needs to be stored except the 8-point values. The pauses dominate the run time.
5. **Spread stand-in (L).** Qmd 6/12/24 h QPF percentiles (1–99%) are present at every lead to day 11 for the whole archive (2020-05 onward).
   - Core 24/48/72 h **snow** percentiles exist to day 7 or later only until 2023-01-16. After that they go only to about 48 h.
   - Caveat: percentiles of daily windows cannot be added up into a 3-day or 7-day percentile. Qmd has no QPF percentile window longer than 24 h. The 72 h snow percentiles exist only before 2023-01-17.

## B. GEFS
6. **Operational `noaa-gefs-pds` (L/D).** The archive runs from 2017-01-01 to today with no missing day folders.
   - **GEFSv12 layout from 2020-09-23** (v11 `pgrb2a/` through 2020-09-22). All 6 seasons are v12.
   - Structure: 4 cycles a day. Under `atmos/`, `pgrb2sp25` (0.25°, to f240, 3-hourly) and `pgrb2ap5` (0.5°, to f840 at 00z). Each has **31 members** (gec00 plus gep01–30) and also `geavg` (ensemble mean) and `gespr` (ensemble standard deviation). Every file has an idx.
   - The 6 h APCP record is about 265 KB at 0.25° and about 92 KB at 0.5°. Mean and standard-deviation APCP records exist too.
   - **Real read (D, `bin/gefs_qpf_points.py`):**
     - c00 + p01, f006–f168: 112 requests, 15.2 MB, 51.5 s.
     - All 31 members at f120: 62 requests, 8.3 MB, 27 s.
     - Nearest 0.25° point is 4.5–14.3 km away (CLN 12.8, JHRV 14.3).

| GEFS operational variant (1,087 × 00z) | Requests | GB | Hours (1 reader) |
|---|---|---|---|
| 31 members × 28 leads (to f168), 0.25° | 1.89M | 256 | ~240 |
| 31 members × 40 leads (to f240), 0.25° | 2.70M | 366 | ~345 |
| Same at 0.5° (to f168) | 1.89M | ~90 | ~240 |
| geavg + gespr only, 28 leads | 122k | ~33 | ~16 |

   The standard deviation of 6 h amounts cannot be combined into a 3-day spread. Only the members can.
7. **Reforecast `noaa-gefs-retrospective/GEFSv12/reforecast/` (L/D).**
   - **Coverage:** daily 00z runs 2000-01-01 to 2019-12-31. The `2020/` folder holds a single stray 2010070100.
   - **Members:** 5 (c00, p01–p04) daily and **11 on Wednesdays**.
   - **File layout:** one file per variable per member, holding all leads. `c00/Days:1-10/apcp_sfc_<init>_c00.grib2` (0.25°, 80 records alternating 3 h and 6 h buckets to f240, about 15–24 MB) and `Days:10-16/` (0.5°). Each has an idx.
   - **No overlap** with the operational v12 archive (2020-09-23 onward), and none with the 6 NBM seasons.
   - **Real read (D, `bin/gefs_rf_points.py 2019010200 p07`):** idx plus one range covering f000–f168 = **2 requests, 14.8 MB, 2.3 s**. Same 0.25° points as operational.
   - **Sizing (precip only, 8 points):** Nov–Apr dates 2000–2019 = 3,625 dates (516 Wednesdays).

| Reforecast variant | Files | Requests | GB | Hours (I) |
|---|---|---|---|---|
| All members, f000–f168 range | 21.2k | 42k | ~330 | ~14 |
| Whole file to f240 | 21.2k | 21k | ~500 | ~14 |
| Wednesdays only, 11 members, f000–f168 | 5.7k | 11k | ~88 | ~4 |

8. **Verdict.**
   - **(a) Six seasons of whole-run lead-time checks:** the cheapest honest route is NBM core 6 h QPF from one 00z run per day. That is about 87k requests, 51 GB and 12 h, so 2–3 Action jobs.
   - **(b) Multi-season spread record:**
     - The cheapest honest route is the GEFSv12 reforecast, Wednesdays only: 11 members summed into true 3-day and 7-day totals, 19 seasons, about 88 GB and 4 h. But it covers 2000–2019 at 0.25° with points 5–14 km off.
     - Qmd percentiles cover the same six seasons more cheaply, but only as per-day percentiles, which cannot be summed.
     - Full operational GEFS members (1.9M requests) is not worth it.
   - **What would make it not worth doing:** too few big cycles per site-season to count lead-time hits meaningfully, or 0.25° GEFS cells too far off the target elevation for the site threshold to mean anything (this is not checked: the NBM files have no terrain field). Mixing products across the 2023-01-17 NBM change or core vs qmd would also break it.

## Deferred (not pursued)
- When the qmd layout changed (2020 vs 2026 differ). Not bracketed.
- Grid-cell elevation. NBM needs an external terrain file. GEFS has `landsfc.pgrb2.0p25` and `hgt_sfc` in the reforecast.
- Member-by-member completeness of operational GEFS cycles. Only day folders were checked.
- 06z/12z NBM runs as fallbacks on gap days. NBM text bulletins (`text/`) could be a cheaper station-point route.
- Whether a version note for NBM v4.2/v4.3 shows in the data.
- The reforecast `Description_of_reforecast_data.pdf` was not read.
