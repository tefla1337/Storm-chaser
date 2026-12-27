# Past storms that looked like this one (PLAN section 60)
Code: `research/past_storms.py` on `main`. Findings: `research/backtest.md`, "Do past storms that looked like this one say how it will go?".
- `runs.npz`: 1,469 runs of NOAA's five-member American ensemble (00z, every other day, 21 winters), cut down to what the look needs at Alta and Jackson and rounded. Made by `pack`; the unrounded runs come back with `pull` (hours). Rounding moves a storm or two in or out of a size group.
- `score.md`: the one read, on the unrounded runs. Again: `past_storms.py score past-storms . --reviewed` (about 15 minutes).
- `after.py`, `after.txt`: what was asked after the reading. `python3 after.py REPO/research past-storms .`, seconds.
- `new-year/like.json`: the page's list for 00z 12/27/2026 (mornings Dec 31 to Jan 3), made by `like`; the actual 500 mb maps (dam) were added by `actual_maps.py`, a one-off with its paths written in. The snow is the Collins stake and Rendezvous Bowl, already on this branch.
- `colorado/` (PLAN section 62, `research/colorado_days.py`): `gauges.csv.gz`, daily water and snow depth at Berthoud Summit, Copper Mountain and Tower from the USDA; `more.md`, the one read for Jackson's smaller storms and Colorado (`past_storms.py more past-storms . --reviewed`, about 4 minutes).
- `south/` (PLAN section 61, `research/how_far_south.py`): `ncep.npz`, NCEP reanalysis 500 mb heights at 12z on the days the runs cover; `south.txt`, the one read; `north.py`, `north.txt`, what was asked after it; `center.json`, the New Year's storm in the thirty members of 00z 12/27/2026.
