# Expert write-up archive (generated, append-only)
Written by `.github/workflows/experts.yml` on main (`pipeline/fetch_experts.py`; sources in
`pipeline/experts.json`). Ordinary commits, never force-pushed: files are only added and index rows
only appended, so the history shows what was known when. Collected so expert calls can be scored
beside ours and blind replays of past storms can see what the experts had written by a given time.
Nothing here reads numbers out of a write-up or scores it.

- `nws/<PIL>/<YYYY-MM>/<PIL>_<YYYYMMDDHHMM>Z.txt`: every issuance, whole text, named by the WMO
  header's issue time (UTC; a correction at the same minute adds `_CCA` etc.). AFDSLC, AFDRIW,
  AFDPIH, AFDBOU, AFDGJT (Area Forecast Discussions), PMDEPD (WPC days 3-7), PMDMRD (CPC 6-10/8-14).
  `nws/index.csv`: issued_utc, pil, office, kind, has_long_term, bytes, path, fetched_utc. `kind`
  (full/update/other) and `has_long_term` are rough tags from the section headings, defined in the
  script's header. Source: Iowa Environmental Mesonet AFOS archive. NWS text is public domain.
  `nws/fallback.csv`: files read from the NWS's own raw-text server (tgftp.nws.noaa.gov) while IEM was
  down: issued_utc, pil, path, fetched_utc. Same text; they have index rows like the rest.
  File names follow the WMO header time; IEM's own product ids follow the local time line in the
  text and can differ by 1-3 minutes, so match a row to an IEM id within a few minutes. Rows are
  appended as files are saved, not in time order across runs: sort by issued_utc.
- `jim/index.csv`: Jim Steenburgh, Wasatch Weather Weenies: published_utc, updated_utc, title, url,
  labels, fetched_utc. An edited post gets a new row. Links only: the posts are copyrighted.
- `seth/index.csv`: Seth Linden, Seth's Weather Report: posted_date (a date, no time), title, url,
  fetched_utc. Links only: the posts are copyrighted.

`fetched_utc` is when this archive first saw the item; for the blogs that is the earliest time we can
show we had it (the post's own published time may be earlier).
