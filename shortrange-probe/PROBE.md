# Short-range archives: what NOAA holds (probe, Dec 15 2026)
Read with plain HTTPS listings and `.idx` files from the cloud session; no data downloaded.

## HRRR, `noaa-hrrr-bdp-pds`
- First folder `hrrr.20140730/`.
- `hrrr.YYYYMMDD/conus/hrrr.t00z.wrfsfcfHH.grib2(.idx)`.
- 2020-11-01 00z: f24 present (151 records), **f48 absent (404)**. 2021-01-15 and 2026-12-14 00z: f24 and f48 present (173 records).
- Records and sizes (MB), 00z:

| Run | File | APCP run total | APCP last hour | ASNOW run total | WEASD run total |
|---|---|---|---|---|---|
| 2020-11-01 | f24 | 0.75 | 0.34 | 0.24 | 0.25 |
| 2021-01-15 | f24 | 0.83 | 0.49 | 0.54 | 0.53 |
| 2021-01-15 | f48 | 1.25 | 0.51 | 0.92 | 0.92 |
| 2026-12-14 | f24 | 1.21 | 0.47 | 0.54 | 0.53 |
| 2026-12-14 | f48 | 1.48 | 0.61 | 0.50 | 0.74 |

## RRFS operational, `noaa-rrfs-ops-pds`
- Folders by product and day: `rrfs.` and `refs.` 2026-08-12 to date, `firewx.` 2026-08-13 to date, `rrfsens.` 2026-09-09 to date.
- Deterministic, e.g. `rrfs.20261214/12/rrfs.t12z.2dfld.3km.f024.conus.grib2`: 314 records; APCP 0-1 day 0.7 MB, APCP 23-24 h 0.2 MB, ASNOW 0-1 day 0.3 MB, WEASD 0.4 MB. The `prslev.3km` file has no APCP.
- Members, e.g. `rrfsens.20261214/12/m001/rrfs.t12z.m001.2dfldnomads.3km.f024.conus.grib2`: 56 records; APCP 0-1 day 0.7 MB, ASNOW 0-1 day 0.4 MB; hours f000 to f060; members m001 to at least m005 listed.

## RRFS prototype and retrospective, `noaa-rrfs-pds`
- Top level now holds only `retro_output_final/`, `rrfs_retro_maps/`, `sample_rotlat_awips/`. The daily prototype folders (`rrfs_a/…`) are not listed.
- `retro_output_final/winter/`: `rrfs.20240108/` to `rrfs.20240208/` (32 days); cycles 00, 06, 12, 18 on the three days sampled (the first day has 12 and 18 only); `rrfs.tHHz.prslev.fNNN.conus.grib2`, f000 to f084; f024 has 995 records with APCP 0-1 day 0.6 MB, APCP 23-24 h 0.1 MB, ASNOW 0-1 day 0.7 MB, WEASD 0.8 MB.
- Also `spring/` (2024-05-02 to 05-31) and `summer/` (2023-07-01 to 07-31).

## Not checked
Whether HRRR has stayed at version 4 since Dec 2020; NOAA's retention of the operational RRFS bucket; the third-party Zarr copies of RRFS; grid-point values at our sites.

## The Utah "RRFS Snow Ensemble" plume against NOAA's members (Dec 15 2026)
One run, one site: 18z Dec 15 2026, Storm Peak Lab (STORM), 60 h totals. The plume image is `plumes` branch `rrfs/2026121518/STORM.png`, titled "6 Members", grid point 40.465N -106.736W; NOAA's nearest 3 km grid point is the same coordinates.

| | Water (in) | Snow (in) |
|---|---|---|
| NOAA control (`rrfs.…2dfld.3km.f060.conus`) | 0.13 | 2.48 (model ASNOW) |
| NOAA m001 | 0.27 | 5.31 |
| NOAA m002 | 0.24 | 5.08 |
| NOAA m003 | 0.25 | 4.65 |
| NOAA m004 | 0.49 | 9.69 |
| NOAA m005 | 0.26 | 5.31 |
| NOAA mean of six | 0.27 | 5.42 |
| Utah image, by pixel: mean | 0.27 | 4.41 |
| Utah image, by pixel: visible members | 0.50, 0.13 (others under the mean line) | 7.93, 4.10, 4.02, 3.78, 2.01 (one under the mean line) |

- Water matches: the plume is NOAA's control plus members m001 to m005 at the same grid point. There is no m006.
- Snow differs: Utah applies its own snow-to-liquid ratio (about 16:1 here); NOAA's ASNOW is the model's own snowfall (about 20:1 here). One run; not a general ratio.
- Pixel reading: image 1984 x 1962; the top panels' axes span 497 px, so 0.006 in of water and 0.020 in of snow per pixel at these axis ranges (0 to 3 and 0 to 10). The axis ranges were typed in for this test, not read from the tick labels; a member under the mean line is not recoverable.
