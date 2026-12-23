# RRFS save (generated)

Written by `.github/workflows/rrfs_save.yml` with `pipeline/rrfs_save.py` on main; the row format,
the window rule and the self-check tolerance are in that script's header. Never pruned.
`<YYYYMMDD>.csv`: NOAA RRFS control and member run totals (part A) and the Utah plume read by pixel
(part B) for runs starting that UTC day, and HRRR run totals (part H, Dec 16 2026, for the scorecard's
HRRR rows); `<YYYYMMDD>-log.csv`: members found, gaps, downloads, refusals.
Site `<CODE>-plume` is the point the Utah plume is drawn for, `<CODE>-resort` the resort itself, each only
where it differs from `<CODE>` (`-resort` in runs from Dec 22 2026, earlier ones only where filled in later).
`png/<YYYYMMDD>18/<CODE>.png`: the 18z Utah plume, shrunk to 64 colours. Sources: NOAA RRFS
(noaa-rrfs-ops-pds), NOAA HRRR (noaa-hrrr-bdp-pds) and the University of Utah Weather Center.
