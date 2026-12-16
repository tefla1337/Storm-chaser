# Live-feed precipitation check: Open-Meteo vs the models' own output (Dec 15-16 2026)

Investigation only. Forecasts compared with forecasts; no observations, no backtest results opened.
Read-only clone at `storm-chaser/` (main `c1e262c`; `flow`, `research-data`, `research/backtest-score-v2`
fetched as remote refs only). Nothing pushed. Scripts in `bin/`, raw inputs in `data/`, outputs in `out/`.

## Verdict

| Model (live id) | Checked? | Run, members | Step changes bracketed | Ratio OM / source | Verdict |
|---|---|---|---|---|---|
| GEFS `ncep_gefs05` | yes, decoded GRIB | 2026-12-15 12z; c00, p01-p04 | 3-hourly -> 6-hourly at 240 h | 0.99-1.04 pooled in every band 96-264 h | **matches** |
| NBM `ncep_nbm_conus` | yes, decoded GRIB vs the live system's own stored fetch | 2026-12-15 16z (deterministic) | hourly -> 3-hourly files at 48 h; 3-hourly -> 6-hourly at 188 h | 0.96-1.20 where NOAA >= 0.04 in (one 2.40 on 0.10 vs 0.04 in) | **matches** (within NBM's 0.01-in packing and OM's 0.1-mm hourly rounding) |
| IFS ENS `ecmwf_ifs025_ensemble` | yes, decoded GRIB (ECMWF open data) | 2026-12-15 12z; pf 1-5 (open data carries no tp control) | 3-hourly -> 6-hourly at 144 h | 1.00-1.05 pooled in every band 96-198 h | **matches** |
| AIFS ENS `ecmwf_aifs025_ensemble` | yes, decoded GRIB (ECMWF open data) | 2026-12-15 12z; cf + pf 1-4 | none (6-hourly throughout) | 1.01-1.03 pooled 96-198 h | **matches** |
| AI GEFS `ncep_aigefs025` | no | – | – | – | **unchecked**: no public copy of the model's own output found (NOAA graphcastgfs bucket has `aigfs.*` deterministic and an old `EAGLE_ensemble/aigefs.2025*` trial, no current AIGEFS; NOMADS returned empty through the proxy) |
| WeatherNext 2 `google_weathernext2_ensemble` | no | – | – | – | **unchecked**: no readily reachable public raw output |

No factor error tied to step length or lead was found in any feed checked. The small >1 drift past 144 h in
IFS (1.02-1.05) and AIFS (1.01-1.03) is on low amounts where the source is packed in 0.24 mm (IFS) /
0.125 mm (AIFS) steps and OM interpolates; it is not a step-switch (it is the same size on both sides of 144 h).

## What the live system reads (from the code)

- `pipeline/fetch_flow.py`: `https://ensemble-api.open-meteo.com/v1/ensemble`, `hourly=` wind/direction/
  temperature/geopotential at 700 hPa **and `precipitation`**, `models=ecmwf_ifs025,ecmwf_aifs025_ensemble,
  ncep_gefs05,ncep_aigefs025,google_weathernext2_ensemble` (flow.json `models[].request`; `ecmwf_ifs025` comes back
  keyed `..._ecmwf_ifs025_ensemble`), `forecast_days=16`, `timezone=GMT`, no elevation parameter (OM's default
  downscaling to the point). `member_series` collects control + `_memberNN` keys; `reduce_days` sums the hourly
  values per MT day (value at t = hour ending t) into member daily water, then p10/p50/p90 and wet share; 6 h wet
  share from 6-hour sums. So the briefs' daily water is a straight sum of OM's hourly precipitation.
- `pipeline/fetch_nbm.py`: `https://api.open-meteo.com/v1/forecast`, `models=ncep_nbm_conus`,
  `hourly=precipitation,...`, `precipitation_unit=inch`, `forecast_days` 11 (then 7), `past_days=1`; 24 h sums to
  6 am MT and 5-/10-morning totals; hourly water stored in `runs/nbm/<stamp>.json` on the `flow` branch.
- Open-Meteo returns every model hourly; inside a native 3 h or 6 h step it spreads the step's water evenly
  (e.g. IFS pf1 JHRV step 108-111 h = 3.66 mm, OM 1.23 x 3; AIFS cf step 150-156 h = 4.12 mm, OM 0.68 x 6;
  NBM 6 h totals spread /6). Summing the hours gives back the step total: the /3 (correct) case, not the /9 one.

## Method

- Runs: Open-Meteo meta.json for GEFS, IFS ENS and AIFS ENS all said 2026-12-15 12z both before and after the
  data request (Dec 16 00:02 UTC). The NBM comparison uses the **live system's own** fetch of 17:15 UTC Dec 15
  (`flow` branch `runs/nbm/202612151715.json`, run 16z), so it is exactly what the briefs got.
- Sources, nearest grid point to the flow.json coordinates (CLN 40.577,-111.638; JHRV 43.595,-110.87):
  - GEFS: `noaa-gefs-pds` `gefs.20261215/12/atmos/pgrb2ap5/ge{c00,p01..p04}.t12z.pgrb2a.0p50.fHHH`, APCP by .idx
    byte range, f096-f264 (3 h to 240, 6 h after). 6 h buckets: second 3 h = 6 h total minus first 3 h.
    Points 40.5,-111.5 (14.5 km) and 43.5,-111.0 (14.9 km).
  - NBM: `noaa-nbm-grib2-pds` `blend.20261215/16/core/blend.t16z.core.fHHH.co.grib2`, deterministic APCP (not the
    prob lines): 1 h totals f001-f048, 6 h totals ending f050-f248. 16z core files: hourly to f048, 3-hourly
    to f188, 6-hourly to f260; files past f048 carry a 1 h total at the file hour plus 6 h totals every 6 h, no 3 h
    total. Points 0.1 km and 1.6 km away.
  - IFS ENS / AIFS ENS: ECMWF open data, `<day>/<HH>z/ifs/0p25/enfo/<day><HH>0000-<step>h-enfo-ef.{index,grib2}`
    and `.../aifs-ens/0p25/enfo/...-enfo-{cf,pf}.*`, tp by JSON-index byte range, differenced between steps.
    IFS steps 3-hourly to 144 h, 6-hourly to 360 h; AIFS 6-hourly. IFS tp in m, AIFS tp in kg m-2.
    The `ecmwf-forecasts` S3 bucket answered 503 SlowDown, so the same files were read from
    `https://data.ecmwf.int/forecasts/` (same layout). Points 40.5,-111.75 (12.8 km) and 43.5,-110.75 (14.3 km).
- Ratio = sum OM / sum source over the band, per member and site, shown when the source has >= 1 mm
  (NBM: >= 0.04 in); pooled = all members and sites with source >= 1 mm.
- Open-Meteo usage: 2 x 429 ("Daily API request limit exceeded") at 23:09 UTC Dec 15, one retry after 65 s also 429;
  stopped. Two data requests succeeded at 00:02 UTC Dec 16 (after the daily reset), plus ~12 static meta.json reads.
  NOAA/ECMWF: about 1,200 byte-range requests, ~0.45 GB in all, one at a time.

## Commands

```
pip install --break-system-packages pygrib numpy
python3 -I bin/nbm_check.py data/flow/runs_nbm_202612151715.json 20261215 16 out/nbm_16z.json
python3 -I bin/nbm_table.py out/nbm_16z.json
python3 -I bin/src_read.py gefs 20261215 12 out/src_gefs_12z.json 96 264
python3 -I bin/src_read.py ifs  20261215 12 out/src_ifs_12z.json 96 198
python3 -I bin/src_read.py aifs 20261215 12 out/src_aifs_12z.json 96 198
curl "https://ensemble-api.open-meteo.com/v1/ensemble?latitude=<lat>&longitude=<lon>&hourly=precipitation&models=ecmwf_ifs025,ecmwf_aifs025_ensemble,ncep_gefs05,ncep_aigefs025,google_weathernext2_ensemble&forecast_days=16&timezone=GMT" > data/om/<CODE>.json
python3 -I bin/compare.py data/om/CLN.json data/om/JHRV.json out/src_gefs_12z.json ncep_gefs05 0:c00,1:p01,2:p02,3:p03,4:p04 96-120,120-144,144-168,168-192,192-216,216-228,228-240,240-252,252-264
python3 -I bin/compare.py data/om/CLN.json data/om/JHRV.json out/src_ifs_12z.json ecmwf_ifs025_ensemble 1:1,2:2,3:3,4:4,5:5 96-120,120-132,132-144,144-156,156-168,168-180,180-198
python3 -I bin/compare.py data/om/CLN.json data/om/JHRV.json out/src_aifs_12z.json ecmwf_aifs025_ensemble 0:0,1:1,2:2,3:3,4:4 96-120,120-144,144-168,168-198
python3 -I bin/om_family_sanity.py
```
Note: the first AIFS read applied IFS's m -> mm factor (x1000) to AIFS, whose tp is already kg m-2 (checked on a
decoded message). `out/src_aifs_12z.json` was rescaled /1000 and the script now takes the factor from the GRIB units.

## GEFS (`ncep_gefs05`), 12z Dec 15, step change at 240 h
### Band totals (mm) and ratio OM/source (ratio shown when source >= 1 mm)

| site | member (OM/src) | 96-120 h | 120-144 h | 144-168 h | 168-192 h | 192-216 h | 216-228 h | 228-240 h | 240-252 h | 252-264 h |
|---|---|---|---|---|---|---|---|---|---|---|
| CLN | 0/c00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.30 / 0.30 | 9.72 / 9.70 = **1.00** | 0.39 / 0.40 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| CLN | 1/p01 | 1.17 / 1.20 = **0.97** | 0.00 / 0.00 | 10.89 / 10.90 = **1.00** | 8.07 / 8.10 = **1.00** | 0.36 / 0.40 | 0.00 / 0.00 | 0.27 / 0.30 | 0.18 / 0.10 | 1.38 / 1.30 = **1.06** |
| CLN | 2/p02 | 0.00 / 0.00 | 0.00 / 0.00 | 9.51 / 9.50 = **1.00** | 4.80 / 4.80 = **1.00** | 1.50 / 1.50 = **1.00** | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| CLN | 3/p03 | 0.00 / 0.00 | 0.00 / 0.00 | 6.00 / 6.00 = **1.00** | 1.92 / 1.90 = **1.01** | 0.09 / 0.10 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.18 / 0.20 |
| CLN | 4/p04 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 8.88 / 8.90 = **1.00** | 4.38 / 4.40 = **1.00** | 0.18 / 0.20 | 0.00 / 0.00 | 0.18 / 0.10 | 0.78 / 0.70 |
| JHRV | 0/c00 | 13.59 / 13.60 = **1.00** | 2.58 / 2.60 = **0.99** | 2.79 / 2.80 = **1.00** | 9.99 / 10.00 = **1.00** | 0.27 / 0.30 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| JHRV | 1/p01 | 5.40 / 5.40 = **1.00** | 3.42 / 3.40 = **1.01** | 9.69 / 9.70 = **1.00** | 1.08 / 1.00 = **1.08** | 0.00 / 0.00 | 0.09 / 0.10 | 3.51 / 3.50 = **1.00** | 3.60 / 3.60 = **1.00** | 3.42 / 3.30 = **1.04** |
| JHRV | 2/p02 | 13.20 / 13.20 = **1.00** | 0.09 / 0.10 | 6.81 / 6.80 = **1.00** | 3.09 / 3.10 = **1.00** | 0.96 / 1.00 = **0.96** | 0.00 / 0.00 | 0.00 / 0.00 | 2.22 / 2.10 = **1.06** | 3.18 / 3.10 = **1.03** |
| JHRV | 3/p03 | 7.50 / 7.50 = **1.00** | 0.00 / 0.00 | 4.41 / 4.40 = **1.00** | 2.40 / 2.40 = **1.00** | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| JHRV | 4/p04 | 9.81 / 9.80 = **1.00** | 13.53 / 13.40 = **1.01** | 12.51 / 12.50 = **1.00** | 18.39 / 18.40 = **1.00** | 1.68 / 1.70 = **0.99** | 0.00 / 0.00 | 0.00 / 0.00 | 1.80 / 1.60 = **1.12** | 13.20 / 13.10 = **1.01** |

Pooled over members and sites (sum OM / sum source, cells with source >= 1 mm):

| band | n cells | OM mm | source mm | ratio |
|---|---|---|---|---|
| 96-120 h | 6 | 50.7 | 50.7 | **1.00** |
| 120-144 h | 3 | 19.5 | 19.4 | **1.01** |
| 144-168 h | 8 | 62.6 | 62.6 | **1.00** |
| 168-192 h | 10 | 68.3 | 68.3 | **1.00** |
| 192-216 h | 4 | 8.5 | 8.6 | **0.99** |
| 216-228 h | 0 | – | – | – |
| 228-240 h | 1 | 3.5 | 3.5 | **1.00** |
| 240-252 h | 3 | 7.6 | 7.3 | **1.04** |
| 252-264 h | 4 | 21.2 | 20.8 | **1.02** |

Hourly values inside native steps, JHRV member 0/c00 (first wet steps per section):

- step 90-96 h: source 4.10 mm; OM hours 0.53 0.53 0.53 0.83 0.83 0.83
- step 96-99 h: source 1.40 mm; OM hours 0.47 0.47 0.47
- step 102-105 h: source 1.40 mm; OM hours 0.47 0.47 0.47

The 240 h change is bracketed by few wet cells (one >= 1 mm cell in 228-240 h, three in 240-252 h), but JHRV p01
(3.51/3.50 then 3.60/3.60) and p04 (252-264 h: 13.20/13.10) show no switch. In the 5-7 day range (96-192 h) the
match is to 0.1 mm per member.

## NBM (`ncep_nbm_conus`), 16z Dec 15, step changes at 48 h and 188 h
| site | 0-12 h | 12-48 h | 44-80 h | 80-116 h | 116-152 h | 152-188 h | 188-224 h | 224-242 h |
|---|---|---|---|---|---|---|---|---|
| CLN | 0.15 / 0.15 = **1.02** | 0.01 / 0.01 | 0.00 / 0.00 | 0.00 / 0.00 | 0.19 / 0.20 = **0.96** | 0.31 / 0.28 = **1.11** | 0.00 / 0.00 | 0.02 / 0.02 |
| JHRV | 0.32 / 0.33 = **0.98** | 0.00 / 0.00 | 0.00 / 0.00 | 0.41 / 0.39 = **1.05** | 0.48 / 0.41 = **1.17** | 0.10 / 0.04 = **2.40** | 0.00 / 0.00 | 0.07 / 0.06 = **1.20** |

Values are inches: Open-Meteo (as stored by fetch_nbm.py) / NOAA core-file APCP; ratio shown when NOAA >= 0.04 in.

Windows near the step changes and every wet window (OM to 3 decimals; NOAA packs NBM QPF in 0.01 in):

| window (h) | file section | CLN OM / NOAA (in) | JHRV OM / NOAA (in) |
|---|---|---|---|
| 2-3 | 1 h | 0.000 / 0.00 | 0.039 / 0.03 |
| 3-4 | 1 h | 0.000 / 0.00 | 0.071 / 0.06 |
| 4-5 | 1 h | 0.000 / 0.00 | 0.059 / 0.06 |
| 5-6 | 1 h | 0.000 / 0.00 | 0.091 / 0.08 |
| 6-7 | 1 h | 0.012 / 0.01 | 0.031 / 0.04 |
| 7-8 | 1 h | 0.051 / 0.05 | 0.020 / 0.02 |
| 8-9 | 1 h | 0.051 / 0.05 | 0.000 / 0.01 |
| 9-10 | 1 h | 0.039 / 0.04 | 0.000 / 0.01 |
| 46-47 | 1 h | 0.000 / 0.00 | 0.000 / 0.00 |
| 47-48 | 1 h | 0.000 / 0.00 | 0.000 / 0.00 |
| 44-50 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.000 / 0.00 |
| 50-56 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.000 / 0.00 |
| 80-86 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.024 / 0.02 |
| 86-92 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.072 / 0.07 |
| 92-98 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.096 / 0.10 |
| 98-104 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.096 / 0.09 |
| 104-110 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.072 / 0.07 |
| 110-116 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.048 / 0.04 |
| 116-122 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.024 / 0.02 |
| 122-128 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.024 / 0.02 |
| 128-134 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.024 / 0.02 |
| 134-140 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.120 / 0.10 |
| 140-146 | 6 h total, 3-hourly files | 0.024 / 0.03 | 0.168 / 0.15 |
| 146-152 | 6 h total, 3-hourly files | 0.168 / 0.17 | 0.120 / 0.10 |
| 152-158 | 6 h total, 3-hourly files | 0.120 / 0.11 | 0.024 / 0.02 |
| 158-164 | 6 h total, 3-hourly files | 0.048 / 0.04 | 0.024 / 0.01 |
| 164-170 | 6 h total, 3-hourly files | 0.072 / 0.06 | 0.024 / 0.01 |
| 170-176 | 6 h total, 3-hourly files | 0.048 / 0.04 | 0.024 / 0.00 |
| 176-182 | 6 h total, 3-hourly files | 0.024 / 0.03 | 0.000 / 0.00 |
| 182-188 | 6 h total, 3-hourly files | 0.000 / 0.00 | 0.000 / 0.00 |
| 188-194 | 6 h total, 6-hourly files | 0.000 / 0.00 | 0.000 / 0.00 |
| 194-200 | 6 h total, 6-hourly files | 0.000 / 0.00 | 0.000 / 0.00 |
| 230-236 | 6 h total, 6-hourly files | 0.000 / 0.00 | 0.048 / 0.04 |
| 236-242 | 6 h total, 6-hourly files | 0.024 / 0.02 | 0.024 / 0.02 |
| 242-248 | 6 h total, 6-hourly files | – | – |

Both sides of 48 h and of 188 h were dry at both sites in this run, so the bracketing is by section, not by
adjacent wet windows: the hourly section (leads 2-10, wet) matches hour by hour, the 3-hourly-file section
(80-182 h, wet at both sites) matches window by window, and the 6-hourly-file section (230-242 h, light) matches.
OM spreads each 6 h total evenly over its 6 hours (it does not use the file-hour 1 h total). JHRV 152-188 h
(0.10 vs 0.04 in) is OM's 0.1 mm hourly rounding plus interpolation on near-zero amounts, not a factor.

## IFS ENS (`ecmwf_ifs025_ensemble`), 12z Dec 15, step change at 144 h
### Band totals (mm) and ratio OM/source (ratio shown when source >= 1 mm)

| site | member (OM/src) | 96-120 h | 120-132 h | 132-144 h | 144-156 h | 156-168 h | 168-180 h | 180-198 h |
|---|---|---|---|---|---|---|---|---|
| CLN | 1/1 | 0.00 / 0.00 | 0.00 / 0.00 | 2.01 / 1.95 = **1.03** | 2.40 / 2.44 = **0.98** | 0.18 / 0.24 | 1.80 / 1.71 = **1.05** | 0.36 / 0.49 |
| CLN | 2/2 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 4.02 / 3.91 = **1.03** | 3.60 / 3.42 = **1.05** | 3.42 / 3.42 = **1.00** | 4.38 / 4.39 = **1.00** |
| CLN | 3/3 | 0.00 / 0.00 | 0.00 / 0.00 | 0.99 / 0.98 | 7.02 / 6.84 = **1.03** | 2.04 / 1.95 = **1.04** | 1.62 / 1.46 = **1.11** | 0.60 / 0.49 |
| CLN | 4/4 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 3.18 / 3.17 = **1.00** | 1.20 / 1.22 = **0.98** | 0.00 / 0.00 | 0.00 / 0.00 |
| CLN | 5/5 | 0.00 / 0.00 | -0.21 / -0.24 | 1.02 / 0.98 | 6.42 / 6.35 = **1.01** | 0.00 / 0.00 | 0.60 / 0.49 | 0.60 / 0.49 |
| JHRV | 1/1 | 9.78 / 9.77 = **1.00** | 0.21 / 0.24 | 9.81 / 9.77 = **1.00** | 0.60 / 0.49 | 0.18 / 0.24 | 0.00 / 0.00 | 0.18 / 0.24 |
| JHRV | 2/2 | 13.23 / 13.18 = **1.00** | 0.00 / 0.00 | 4.92 / 4.88 = **1.01** | 1.62 / 1.46 = **1.11** | 3.00 / 2.93 = **1.02** | 1.62 / 1.46 = **1.11** | 0.00 / 0.00 |
| JHRV | 3/3 | 5.49 / 5.37 = **1.02** | 0.51 / 0.49 | 5.91 / 5.86 = **1.01** | 0.60 / 0.49 | 0.00 / 0.00 | 1.20 / 0.98 | 0.00 / 0.00 |
| JHRV | 4/4 | 4.62 / 4.64 = **1.00** | 0.00 / 0.00 | 1.71 / 1.71 = **1.00** | 1.20 / 1.22 = **0.98** | 0.78 / 0.73 | 0.78 / 0.73 | 0.60 / 0.49 |
| JHRV | 5/5 | 3.33 / 3.42 = **0.97** | -0.21 / -0.24 | 3.48 / 3.42 = **1.02** | 0.60 / 0.49 | 0.00 / 0.00 | 0.00 / 0.00 | 0.60 / 0.49 |

Pooled over members and sites (sum OM / sum source, cells with source >= 1 mm):

| band | n cells | OM mm | source mm | ratio |
|---|---|---|---|---|
| 96-120 h | 5 | 36.5 | 36.4 | **1.00** |
| 120-132 h | 0 | – | – | – |
| 132-144 h | 6 | 27.8 | 27.6 | **1.01** |
| 144-156 h | 7 | 25.9 | 25.4 | **1.02** |
| 156-168 h | 4 | 9.8 | 9.5 | **1.03** |
| 168-180 h | 4 | 8.5 | 8.1 | **1.05** |
| 180-198 h | 1 | 4.4 | 4.4 | **1.00** |

Hourly values inside native steps, JHRV member 1/1 (first wet steps per section):

- step 108-111 h: source 3.66 mm; OM hours 1.23 1.23 1.23
- step 111-114 h: source 1.46 mm; OM hours 0.50 0.50 0.50

## AIFS ENS (`ecmwf_aifs025_ensemble`), 12z Dec 15 (6-hourly, no step change)
### Band totals (mm) and ratio OM/source (ratio shown when source >= 1 mm)

| site | member (OM/src) | 96-120 h | 120-144 h | 144-168 h | 168-198 h |
|---|---|---|---|---|---|
| CLN | 0/0 | 0.12 / 0.12 | 0.00 / 0.00 | 11.10 / 11.00 = **1.01** | 3.24 / 3.12 = **1.04** |
| CLN | 1/1 | 0.12 / 0.12 | 0.78 / 0.75 | 5.82 / 5.75 = **1.01** | 4.74 / 4.50 = **1.05** |
| CLN | 2/2 | 0.60 / 0.62 | 4.80 / 4.75 = **1.01** | 0.42 / 0.38 | 2.16 / 2.25 = **0.96** |
| CLN | 3/3 | 0.12 / 0.12 | 0.00 / 0.00 | 9.36 / 9.25 = **1.01** | 5.64 / 5.50 = **1.03** |
| CLN | 4/4 | 0.00 / 0.00 | 0.00 / 0.00 | 10.38 / 10.25 = **1.01** | 0.78 / 0.75 |
| JHRV | 0/0 | 0.24 / 0.25 | 2.04 / 2.00 = **1.02** | 7.50 / 7.50 = **1.00** | 0.54 / 0.50 |
| JHRV | 1/1 | 4.14 / 4.12 = **1.00** | 8.40 / 8.38 = **1.00** | 5.28 / 5.25 = **1.01** | 1.62 / 1.50 = **1.08** |
| JHRV | 2/2 | 1.32 / 1.25 = **1.06** | 6.30 / 6.25 = **1.01** | 3.30 / 3.25 = **1.02** | 0.72 / 0.75 |
| JHRV | 3/3 | 0.42 / 0.38 | 1.26 / 1.25 = **1.01** | 10.08 / 10.00 = **1.01** | 5.58 / 5.50 = **1.01** |
| JHRV | 4/4 | 2.70 / 2.62 = **1.03** | -0.12 / -0.12 | 4.44 / 4.25 = **1.04** | 0.60 / 0.50 |

Pooled over members and sites (sum OM / sum source, cells with source >= 1 mm):

| band | n cells | OM mm | source mm | ratio |
|---|---|---|---|---|
| 96-120 h | 3 | 8.2 | 8.0 | **1.02** |
| 120-144 h | 5 | 22.8 | 22.6 | **1.01** |
| 144-168 h | 9 | 67.3 | 66.5 | **1.01** |
| 168-198 h | 6 | 23.0 | 22.4 | **1.03** |

Hourly values inside native steps, JHRV member 0/0 (first wet steps per section):

- step 138-144 h: source 1.12 mm; OM hours 0.18 0.18 0.18 0.18 0.18 0.18
- step 150-156 h: source 4.12 mm; OM hours 0.68 0.68 0.68 0.68 0.68 0.68

## AI GEFS and WeatherNext 2: weak sanity only (not a check)

Ensemble mean (median) water by lead band from the same Open-Meteo responses. A step-length factor in one model
would show as a ~3x offset against the others at both sites. Neither AIGEFS nor WN2 shows one consistently:
AIGEFS is about half the others at CLN 108-180 h but in family at JHRV; WN2 is in family at both.
This is inference, not verification.

| site | model | n | 12-108 h mean (median) mm | 108-180 h mean (median) mm | 180-252 h mean (median) mm | 252-384 h mean (median) mm |
|---|---|---|---|---|---|---|
| CLN | ecmwf_ifs025_ensemble | 51 | 1.4 (1.4) | 10.1 (9.7) | 3.0 (2.4) | – |
| CLN | ecmwf_aifs025_ensemble | 51 | 0.9 (0.8) | 11.5 (11.8) | 4.9 (2.6) | – |
| CLN | ncep_gefs05 | 31 | 3.7 (3.2) | 12.1 (12.8) | 4.9 (2.0) | 18.5 (13.1) |
| CLN | ncep_aigefs025 | 31 | 1.4 (1.2) | 5.0 (4.4) | 2.2 (1.0) | 4.3 (2.7) |
| CLN | google_weathernext2_ensemble | 64 | 1.3 (1.2) | 10.7 (9.6) | 5.7 (3.4) | – |
| JHRV | ecmwf_ifs025_ensemble | 51 | 7.9 (7.0) | 13.6 (11.9) | 4.6 (1.4) | – |
| JHRV | ecmwf_aifs025_ensemble | 51 | 7.7 (6.8) | 11.5 (11.0) | 6.5 (2.2) | – |
| JHRV | ncep_gefs05 | 31 | 9.5 (8.7) | 22.0 (19.5) | 4.8 (2.0) | 28.1 (25.0) |
| JHRV | ncep_aigefs025 | 31 | 11.1 (10.3) | 17.7 (18.2) | 2.6 (0.9) | 8.6 (4.7) |
| JHRV | google_weathernext2_ensemble | 64 | 12.6 (12.4) | 12.8 (10.6) | 6.7 (4.2) | – |

## Are today's 5-7-day water numbers affected?

No error was found in any feed that was checked, so nothing found here changes them. Verified by decoded reads:
GEFS, IFS ENS, AIFS ENS (12z Dec 15 run through the same Open-Meteo endpoint and model ids the pipeline uses)
and the NBM (the live system's own stored 16z fetch). Inferred: that the runs actually in today's briefs (00z/06z
ensembles on the `flow` branch) behave the same; the ingest path is the same, and the check is not tied to a run,
but those runs were not compared directly. AIGEFS and WN2 remain unverified; they are not in the 6-hourly site tables
(`table: false` in flow.json) but they do feed `trend.md` (**Water** = median of the five models' median daily
water; **Signal** averaged over the models). As one of five in a median, a factor error in either would move the
trend Water only when it lands in the middle; the sanity table shows no 3x offset.

## Deferred

- AIGEFS and WeatherNext 2 against their own output (needs a source: NOMADS AIGEFS, or Google's Earth Engine/
  BigQuery release with credentials).
- IFS ENS 06z/18z runs (end at +144 h; the pipeline pads with the older run): padding not checked here.
- The 00z/06z Dec 15 runs actually in today's briefs were not compared directly (flow branch keeps only percentiles,
  so a direct check needs all members from source).
- IFS ENS control: not in ECMWF open data for tp; perturbed members 1-5 used instead.
- NBM hourly section past 10 h and the 48 h / 188 h edges were dry in this run; a wetter run would bracket them
  with adjacent wet windows.
- `api.open-meteo.com` / `ensemble-api` daily request limit from this cloud egress was exhausted on Dec 15 (shared
  IP): worth knowing for any check run from a cloud session late in the UTC day.
