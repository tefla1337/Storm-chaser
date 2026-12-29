# Lift cables on the live maps (Dec 29 2026)

**What was wrong.** Outside Jackson the page hung every lift like one rope pulled tight over the ground, from hill to hill. A real lift follows the ground from tower to tower. So a lift crossing a dip floated: Supreme by up to 448 ft (a real one is never more than about 85), 85 ft too high at the Diving Board. 58 of 85 lifts were over 100 ft up somewhere. Jackson's lifts had real tower places but guessed heights. The 2018 Alta scan counting its hits twice has nothing to do with it.

**What is there now.** Each lift in `maps/data.json` has a 4th field, its own cable: `[[x, height, z, r], ...]` in meters (x east, z south, as the lines). One entry a tower or station; the span up to it hangs with curve radius r, so at share u of a span of length L it hangs `L*L/(2r)*u*(1-u)` under the straight line. The page draws exactly that. A lift without the field (a new one) is drawn about 30 ft over the ground, following it. Magic carpets and surface lifts are drawn as lines on the ground, as before.

**Where a cable comes from** (`export.py` prints it for each lift):
- *scan*, 56 of 99: read out of the laser hits, both trams included. Where a scan is thin (Copper, 2016) it shows little more than the towers; the spans between them then simply hang.
- *towers*, 40: the lift is newer than the scan, or the scan had its lifts cleaned out (most of Winter Park and A-Basin, some of Copper). OpenStreetMap's towers with typical heights (about 43 ft at a tower).
- *moved*, 1: **Supreme.** The scan (Aug 2023) has it with its bend. Alta put it up again on a straight line in summer 2025 (https://www.alta.com/stories/supreme-realignment), up to 156 ft to the side. The map had been moved onto the old line on Dec 26; it is now OpenStreetMap's straight one, with each tower as far along and as high over the ground as the scan had it. The new tower places aren't mapped anywhere we found. Trees cut for the new line may still be drawn.
- *typical*, 2 (Mahogany Ridge, Spirit): no towers mapped either.

`cables.csv` lists every lift with its scan. A scan can fit perfectly and still show the lift that stood there before: American Eagle and Timberline at Copper did (found in review). So look up the build year of every lift against the scan's date: Copper and A-Basin Aug and Sep 2016, Alta and Snowbird Aug 2018 and Aug 2023, Winter Park Aug 2020, Steamboat Sep 2020 and Sep 2024, Jackson May 2021, Highlands Sep 2024. Done Dec 29 2026 from Wikipedia's lift tables, Lift Blog and the resorts. Not settled: Chickadee's new bottom station (2026) isn't mapped, so its old line is drawn; Timberline's mapped towers may be the old lift's. Watch Sunshine Express (Steamboat), approved for a new six-pack.

**How good.** Trams against their own hits: middle miss 1.4 ft; 9 in 10 within 3.3 ft (Jackson), 7.7 ft (Snowbird). Two scans of the same Alta and Snowbird lifts, 2018 and 2023: middle difference 2 to 8 ft. The estimates, tried on lifts we can measure: middle miss 6 to 9 ft, 9 in 10 within 13 to 18 ft. A gondola can be far off its estimate: Wild Blue II's upper two thirds are an estimate, and its measured lower third hangs up to 135 ft up, twice what the estimate said. Storm Peak is an estimate between 1,000 and 1,850 ft from the bottom (`MEND`).

**Do it again** (a new lift, or a new scan), in an empty work folder; about 6 GB, an hour or two:
1. `ov.py`: OpenStreetMap's lifts and towers. `mkdir pts tl fit fit2 png`
2. `corr.py <map> <survey>` (open copy on AWS) or `tiles.py <map>` (2024 scan, only on USGS's server: Highlands, Steamboat): hits within 14 m of each lift. Surveys used: `arms.txt` in `/mnt/project-files/lift-cables/fits.tgz`. Then `split.py`.
3. `arms.py > arms.txt`: do hits stand at the towers more often than beside them? If not, that scan has no such lift.
4. `all.py <map>:<lift number>` for each, then again with `OLD=1` (second pass, into `fit2/`). `trams.py` for the two trams.
5. `OUT=new.json export.py`, then LOOK: `sheet.py png/x.png <map>` draws every cable over its hits. `treed.py` finds trees standing in a lift's line, so a scan from before it was built. What was decided by eye is in `HAND` and `MEND` at the top of `export.py`.

`fits.tgz` holds steps 1, 3 and 4 ready made. `patch.py` is the one-time change to the page. `make/snow/call/patchlive.py` still has Jackson's old guessed towers: don't run it again.

**Undo:** revert the commit. An old page ignores the 4th field, and a new page works without it.
