# The look of the storm maps: light, trees, photos (Dec 24 2026)
Aybars asked for sharper terrain and views, liked the Copper test copy, and chose all eight maps. This changes how the maps look. It doesn't change any plan, area, color or score.

**What it is made from**
- Trees: the tallest laser return on each meter, less the ground, one tree per local top, 8 ft to 148 ft. Dropped: tops within 9 m of a lift line, on roads and lots, and ones that aren't green in the photo (the lowest 1.5% on the lower mountain are taken as roofs and poles; the lowest 5% on slopes over 42 degrees as cliff edges). Those two cuts are guesses that looked right, not measured.
- Cliffs (`trees3.py`, after Aybars saw trees on A-Basin's East Wall, Dec 24): on steep rock the tallest return over the averaged ground looks like a small tree. A tree now has to stand 0.9 times taller than the ground's own drop within 2 m, or 1.6 times where the photo is among the least green quarter. Set on the East Wall, where rock is mostly 0.4 to 0.7 and the Tree Chutes mostly 1 to 2; checked by eye there and at Snowbird, Jackson and Highlands. It drops 1% of trees at Copper and Winter Park, 17% at Alta and Snowbird, and with them real small trees on steep ground: in the check, perhaps 25 to 45% of the dropped points, mostly 10 to 20 ft tall, so steep woods look a bit thinner than they are.
- Laser points: USGS 3DEP, the newest survey on each map, and the one before where the newest has no ground (`plan.json` lists every tile). `ept.py` reads the open AWS copy; only CO_CONMGaps_2_D24 (Steamboat, Snowmass, Highlands) and Winter Park's newest came from USGS's own server, which refuses more than about 80 connections (error 429).
- Light: the real sun on Dec 24 at each clock hour's middle, 8 am to 3 pm Mountain, over a 1 m grid of ground (A-Basin's comes from 2 m) with those trees, far ridges from 10 m ground 6 km out, and an overcast picture. The forecast picks the picture hour by hour. At night it is always the overcast one, and so is the flat map drawn without 3D.
- Photos: NAIP 2023 in Colorado, 2024 in Utah and Wyoming.

**Order:** `gp.py` ground and photo, `wide.py` far ridges, `plan.py` then `run.py` (calls `tile.py`) or `ept.py` for the points, `trees2.py <map>`, `trees3.py <map>`, `cover.py <map>` (trees per 500 m block, shows a survey that didn't load), `lit2.py <map> cloud 8 9 ... 15`, then `patch2.py <old maps> <new maps>` (borrows edits from `patch.py`) for the page. The scripts read work files that aren't here.

**Known gaps**
- The sun is Dec 24's all season. By late January it is about 5 degrees higher at noon, so real shadows are shorter: rerun `lit2.py` with a new date before then.
- Trees stand where they stood when the plane flew (2016 to 2024); newer cuts and glades are missing.
- The ski plans' sun and the flat-light advice still use the ground alone and the older tree maps (`make/RULE-12.md`). The Sun colors use these trees.
- Alta and Snowbird have strips with no trees at the map's top-left corner and along its right edge, where the survey ends.
- With Trees on Flat, and with no 3D, the same trees are painted as flat marks.
- On phones a map draws at most as many trees as Copper's, the only one tried on a real phone.

**Finer ground in squares, drawn as midwinter (Dec 24 2026)**
Aybars wanted every mountain at the finest its scan allows, with summer gullies filled the way they are in winter ("mid-winter avg year"), and one-off fixes where a mountain needs them. Zooming in loads 768 m squares: half-meter light, photo and rock, heights every 2 m. Looks only: plans, scores, the Steepness colors and the tapped steepness still use the 5 m ground.
- Bare ground: `ground5.py` from every laser point, 0.5 m cells. Each map's best survey comes first, a second one fills its holes. On treeless cliffs the unclassified last returns go back in, because the surveys' own ground filters drop them. Kept apart from the snow, in project files `sharper-terrain/bare-ground/`, so another snowpack needs no new download.
- Ground points per square meter: A-Basin 2 to 3 (2016), Copper 2 (2016), Winter Park about 3 (2020), Alta/Snowbird 10 to 15 (2018), Jackson 17 to 19 (2020), Highlands, Snowmass and Steamboat about 10 (2024).
- Snow: `light5.py`, `DEEP` = middle depth on February 1 since 2000 at the nearest SNOTEL stations, rounded, one number a mountain. `snow()` lays it on, evens out hollows and humps, thins it from 41 degrees. The rule was set by eye against A-Basin's own East Wall photo (snowbrains.com/arapahoe-basin-opens-east-wall): the slope under the East Wall Traverse is smooth there. Two Swiss flights over Davos (EnviDat 62 and 189, 0.6 m and 1.7 m of snow) showed much less filling, about a quarter of a hollow's depth at 1.7 m, so real gullies may show more than drawn on windswept slopes.
- Rock: bare ground steeper than about 50 degrees that holds little snow.
- Run lines: `runs5.py` slides a line up to 15 m off rock into the chute beside it, never into the next run's; `applyruns.py` puts them in data.json. The old lines are in git before this change.
- Order: `farr.py <map>` (distant shadows), `ground5.py <map> i,j ...`, `light5.py <map> i,j ...`, `runs5.py`, `index5.py`, then `patch5.py`. `getlaz.py` and `split.py` fetch the 2024 survey, which only USGS's own server has. `lightdrv.py` runs the queue. When the sun date changes, rerun `lit2.py`, `farr.py` and `light5.py`; the bare ground stays.
- `patch4.py`, `fineground.py`, `litfine.py`, `photofine.py` and `epts.py` made the first East Wall patch and are replaced by the above.
