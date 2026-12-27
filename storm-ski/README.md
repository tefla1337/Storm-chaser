# Which past storms skied best (research/PLAN.md §34, Dec 26 2026)
Reading: `research/backtest.md`, "Which past storms skied best". Code: `research/storm_ski.py` on main.

    python3 research/storm_ski.py words|both|storms|ahead|after|lead THIS_FOLDER --reviewed
    python3 research/storm_ski.py openings|flag THIS_FOLDER

| File | What |
|---|---|
| `storms.csv` | **The list:** 146 storms at Alta (CLN), 121 at Jackson (JHRV, Rendezvous Bowl). First ski day, snow on its three mornings, good days of the four judged (`g` or `-`, in order), verdict, reasons, how many days failed each check |
| `ratings.csv`, `ratings2.csv`, `words_key.csv` | The blind readers' ratings (Sonnet 5.6; Opus 5.6 on 40) and each row's ski day. The avalanche center's sentences are not kept here: `sample` cuts them again from its pages |
| `rest_ratings.csv`, `rest_ratings2.csv`, `rest_words_key.csv` | The same for the 409 fresh days the first sample left, read Dec 26 2026 for the "cold and calm" test (Sonnet 5.6 all 361 with words; Opus 5.6 sixty): `lead THIS_FOLDER --reviewed` |
| `cold_calm.csv` | **The tested flag by date,** every ski day Nov 15 to Apr 15 at both places, at 2-3, 4-5 and 6-7 days: the run used, average 700 mb temperature of the 48 hours' water (C), wind (kt, 5 pm the day before to 5 pm), forecast snow (inches, before the stake's scale), cold and calm at 20 kt (the line tested, at Alta, 4-5 days) and 25 kt. Written by `flag THIS_FOLDER`. No run for winter 2019-20 |
| `RATE.md` | The instructions both readers follow, unchanged between the two tests |
| `jackson_ratings.csv`, `jackson_ratings2.csv`, `jackson_words_key.csv`, `RATE-JACKSON.md` | The same for Jackson's 153 fresh days since 2022-23 (PLAN §47, Dec 26 2026; Sonnet 5.6 all 142 with words, Opus 5.6 forty), with the instructions both followed. `field_report` 1: someone out that day wrote about the surface or the riding |
| `pull_jackson_words.py` | Fetches those words again (field reports and bulletins; people's reports are not kept here): then `jwords THIS_FOLDER REPORTS BULLETINS` and `jackson THIS_FOLDER --reviewed` |
| `colorado_ratings.csv`, `colorado_ratings2.csv`, `colorado_words_key.csv`, `RATE-COLORADO.md` | The same for Winter Park, Copper and Steamboat (PLAN §64, Dec 27 2026): 312 of 1,120 fresh days since 2010-11 with words (Sonnet 5.6 all, Opus 5.6 sixty), from the Colorado Avalanche Information Center's field reports within 25 km. All 181 rated days are READ: tune on them, don't test |
| `pull_colorado_words.py` | Fetches those reports again (90 seconds; the texts are not kept here): then `research/colorado_days.py words THIS_BRANCH REPORTS OUT` |
| `colorado_check.txt`, `after_colorado.py`, `after_colorado.txt` | The one reading, and what was asked after it: each check at each mountain, how often it says no |
| `summit_cover.py`, `summit_cover.txt`, `summit_wind_days.csv`, `summit_look.txt` | Measured wind on top on Winter Park's and Copper's fresh days (Dec 27 2026): which stations have it, each day's wind, and the one look at it beside the rated days, which told nothing (PLAN §64). 183 fresh days with words only 25 to 40 km out are still UNREAD. Its `pull` gets the airport stations back in two minutes |
| `gefs.csv.gz` | GEFS control runs, 00z every other day, Nov 10 to Apr 18, winters 2004-05 to 2025-26 but 2019-20: 700 mb t (C), u, v (m/s) and 6 h water (mm) to day 10 at Alta, Jackson, Winter Park, Copper and Steamboat. NOAA's reforecast, then its live runs |
| `raob.csv.gz` | Salt Lake City's balloon, 600 to 760 mb (Iowa State) |
| `alta.csv` | Alta's published Collins record (branch `climo`), as read |
| (Jackson snow) | Read from `rendezvous-bowl/rb_daily.csv` beside this folder |
| `snotel.json` | Snowbird (766) and Phillips Bench (689), daily (NRCS) |
| `mineral.csv` | When Snowbird's alert account on X (@SnowbirdAlerts) said Mineral Basin opened, Jan 2018 to Apr 2026, read by hand from its search pages on Dec 26 2026; no post is copied. `status`: open, shut (all day), held (delayed or on hold, no opening posted), not yet (before its season), repair, season over. `open_mt`, `shut_mt`: Mountain time of the post (09:00 = with the 9 am opening; blank open_mt = open, hour not posted). A 9 am opening taken back by a hold before 11 carries the later opening. A date not listed had no post that says. Nearly every day has one from Jan 15 2018 to Mar 14 2020 (from Dec 21 2018 and Dec 20 2019 in those winters); later, mostly days when something was late |
| `closed.csv` | Days the resort or its road was shut, from `cases/` |
