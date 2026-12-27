# Late lift openings at Snowbird and Alta (research/PLAN.md section 68, Dec 27 2026)
Reading: `research/backtest.md`, "Which lifts open late on a storm day". Code: `research/lift_holds.py` on main.

    python3 research/lift_holds.py read THIS_FOLDER ../storm-ski
    python3 research/lift_holds.py lifts THIS_FOLDER ../storm-ski THIS_FOLDER/snowbird_days.txt

- `snowbird_days.txt`: eight upper lifts at 10, 11 and 1 by day, Nov 25 2018 to Mar 14 2020; its first lines say how to read it. Mineral Basin's own hand-read record is `../storm-ski/mineral.csv`.
- `alta_late.csv`: late openings @AltaAlerts posted, winters 2024-25 to Dec 27 2026, by eye. Mostly late days only: no row does not mean on time. Lightning and repair holds left out.
- `hrrr_snowbird.csv`: HRRR's 2 am run, 80 m wind at Snowbird's cell times 1.06, 9 am to 1 pm (`lift_holds.py pull`, 2 minutes).
- `result.txt`, `result_lifts.txt`: both runs' output.

**How the posts were read.** X's search (`from:SnowbirdAlerts since: until:`, latest) in Aybars's signed-in Chrome, on his yes of Dec 27 2026, reading only. A script in the page scrolled the list and turned each post into lift states; no post is kept.
- Each line of a post is read for lift names and one of three states; a heading ("Delayed lifts") covers the lines under it; "all lifts ... with the exception of X" holds X back. The last state by 11 am counts. A lift first heard of that day as "now loading" was not open before.
- Left out: High Baldy, Peruvian Gulch, the tunnel, Little Cloud Bowl, the touring boundary at Gad 2 (terrain, not lifts).
- **Trap:** X allows about five of these searches in 15 minutes. Past that it says "Something went wrong", or stops the list early with no message: a search counts only if its oldest post reaches the first day asked for. A failed search is remembered: change the dates.
