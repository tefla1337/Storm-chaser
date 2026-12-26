# Very long range signals against storms (PLAN §36)
Read by `research/longrange.py` on main; findings: `research/backtest.md`, "What very long range signals say about our storms".

| File | What it is |
|---|---|
| `reading.md` | the reading that counts, after Alta's gauge was evened out |
| `reading-first.md` | the first reading, at commit 4bba9e5, with Alta's gauge as it was read |
| `water.csv.gz` | daily water, new snow and mean temperature at the gauges, as downloaded Dec 25 and 26 2026 (Alta's not evened out: the script does that) |
| `near.csv` | Nov 1 to Apr 15 water at 20 mountain gauges around them, to check that a gauge is steady |
| `seasonal.csv` | autumn El Niño index (RONI) and PDO, by year |
| `daily.csv.gz` | NAO, PNA, the MJO's two numbers, and the 10 hPa wind at 60°N |
| `warmings.csv` | dates of major stratospheric warmings (NOAA CSL's list, ERA5 column) |

**Rebuild** (about two minutes, no sign-in): `python3 research/longrange.py fetch DATA`, then `cover DATA`, then `read DATA reading.md --reviewed`. A fresh fetch can differ a little: the indices are revised now and then.
**Sources:** USDA NRCS (SNOTEL), NOAA NCEI (daily observers, PDO), NOAA CPC (RONI, NAO, PNA), IRI Data Library (MJO), NASA MERRA-2 (wind), NOAA CSL (warmings).
**Careful:** Alta's observer (USC00420072) caught about a third less water from 1986-87 to 2006-07. Its new snow is fine.
