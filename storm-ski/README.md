# Which past storms skied best (research/PLAN.md §34, Dec 26 2026)
Reading: `research/backtest.md`, "Which past storms skied best". Code: `research/storm_ski.py` on main.

    python3 research/storm_ski.py words|both|storms|ahead|after THIS_FOLDER --reviewed

| File | What |
|---|---|
| `storms.csv` | **The list:** 146 storms at Alta (CLN), 121 at Jackson (JHRV, Rendezvous Bowl). First ski day, snow on its three mornings, good days of the four judged (`g` or `-`, in order), verdict, reasons, how many days failed each check |
| `ratings.csv`, `ratings2.csv`, `words_key.csv` | The blind readers' ratings (Sonnet 5.6; Opus 5.6 on 40) and each row's ski day. The avalanche center's sentences are not kept here: `sample` cuts them again from its pages |
| `RATE.md` | The instructions both readers follow, unchanged between the two tests |
| `gefs.csv.gz` | GEFS control runs, 00z every other day, Nov 10 to Apr 18, winters 2004-05 to 2025-26 but 2019-20: 700 mb t (C), u, v (m/s) and 6 h water (mm) to day 10 at Alta, Jackson, Winter Park, Copper and Steamboat. NOAA's reforecast, then its live runs |
| `raob.csv.gz` | Salt Lake City's balloon, 600 to 760 mb (Iowa State) |
| `alta.csv` | Alta's published Collins record (branch `climo`), as read |
| (Jackson snow) | Read from `rendezvous-bowl/rb_daily.csv` beside this folder |
| `snotel.json` | Snowbird (766) and Phillips Bench (689), daily (NRCS) |
| `closed.csv` | Days the resort or its road was shut, from `cases/` |
