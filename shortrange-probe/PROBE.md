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
