# Colorado on the 15-day chart (PLAN section 66)
Code: `research/colorado_chart.py` on `main` (on branch `research/colorado-15-day` until it is merged).
- `<winter>-<ensemble>.csv.gz`: every member of the 00z European (51) and American (31) ensembles, Nov 14 to Apr 2 since 2020-21, report mornings 2 to 14, at Steamboat, Winter Park, Copper, A-Basin and Snowmass. Read from dynamical.org's archives Dec 27 2026.
  `water`: raw inches in the one cell the app's chart would read. `snow`: that times Utah's ratio at the resort's stake, before any factor. `around`: the same snow from the four points around, mornings 10 to 14 (2 to 9 are in `alta-or-home/`). 2020's American file has 175 rows with an empty member, on 12 runs, dropped by the loader. Forecasts only.
- Past hour 240 the archive's American fields are half-degree ones spread to quarter points, so their ground is another one: `research/gefs_ground_co_half.csv`. Anything that works out air temperature from its pressure and heights past day 10 needs it (`our-start/far/` was made without it: about 5% low in inches at Alta).
- `score.md`: the one read against the resorts' reports (Dec 27 2026, on Aybars's computer; script at 38ffc4bc). Again: `colorado_chart.py score RESEARCH-DATA REPORTS OUT.md --reviewed`, 10 to 60 seconds; numpy only.
- `gauges.md`: the readings in water at the public gauges (Dec 27 2026), which give no word. Again: `colorado_chart.py gauges RESEARCH-DATA OUT.md --reviewed`, 10 seconds.

Rebuild: `python3 research/colorado_chart.py pull OUT` (about 50 GB read with one repeat of the American, 15 minutes in four processes, 17 MB kept).
- `words-gauges.md`: PLAN section 67's page in water at the gauges (Dec 27 2026; script at 24c6bfa), which gives no word. Again: `far_words.py gauges RESEARCH-DATA OUT.md --reviewed`, 10 seconds.
- `words.md`: section 67's one read against the resorts' reports (Dec 27 2026, on Aybars's computer; script at 24c6bfa). Again: `far_words.py score RESEARCH-DATA REPORTS OUT.md --reviewed`, 5 seconds.
