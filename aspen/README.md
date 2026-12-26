# Aspen station pages (raw)

Written by `.github/workflows/aspen_stations.yml` (`pipeline/aspen_stations.py` on main). The hourly table of
weather.aspensnowmass.com `snowmass-summary.html` and `highlands-summary.html`, saved because the pages hold
only about 25 hours and keep no archive (Aybars, Dec 16 2026).

**Raw, unverified station readings, as the resort's page prints them ("This equipment can, and does, produce
inaccurate results from time to time"). Nothing here is scored.** The page states neither the stations' positions
and heights nor its clock; what is known from elsewhere is in the header of `pipeline/aspen_stations.py`.

- `<page>-YYYY-MM.csv`: one row per printed date-time, station group and column; value as printed, empty =
  "-" or blank (missing). `year` is resolved from the fetch time; `date` and `time` are as printed; `tz` =
  `unstated` (not converted). `fetched_utc` = the fetch that first stored the row.
- `revised.csv`: a later read showed a different value. The first value stays in the monthly file (`changed`);
  a cell first seen missing takes the later value (`filled`).
- `log.csv`: each fetch per page (ok or failed, with the page's "Last refreshed" text and the server's
  Last-Modified time), and `gap` lines: hours missing in the last three days of the record.
- `raw/`: each fetched page, gzipped, kept 7 days so a parser fault can be repaired by re-reading.

Format and rules: the header of `pipeline/aspen_stations.py`.
