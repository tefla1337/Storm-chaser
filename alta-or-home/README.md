# Alta or Colorado (PLAN section 63)
Code: `research/alta_or_home.py` on `main`. Findings: `research/backtest.md`, "Alta or stay in Colorado".
- `<winter>-<ensemble>.csv.gz`: every member of the 00z European (51) and American (31) ensembles, December to mid April since 2020-21, at Steamboat, Winter Park, Copper, A-Basin and Snowmass: water a morning, and what the snow ratio needs. Made by `pull` from dynamical.org's archives (about an hour in parallel; Dec 27 2026). 2020's American file has 115 rows with an empty member, dropped by the loader. Alta's own members are in `chase-bar/`.
- `score.md`: the one read. Again: `alta_or_home.py score RESEARCH-DATA REPORTS OUT.md --reviewed` (12 seconds). REPORTS is the private file of the resorts' daily snow, on Aybars's computer only; nothing here lists a report.
- `tries.txt`: what the readings can see, on invented reports.
- `after.py`, `after.txt`: what was asked after the reading. `python3 after.py REPO RESEARCH-DATA REPORTS`, seconds.
- `levels.py`, `fit.py`, `look.py`: how the snow ratio's lines and the clocks were fitted and checked, before the read; their scratch paths are written in.
