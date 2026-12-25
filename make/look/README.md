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

**Finer ground that loads as you zoom (Dec 24 2026, A-Basin's East Wall first)**
Aybars: "getting more definition out of the coulouirs would be sick". Within about 2 km of the wall the page loads a patch: ground from a 0.5 m grid drawn every 2 m (3 m on phones), light pictures and photo at 0.6 m, run lines a third as wide, bare rock painted where it is steeper than about 55 degrees (steepness, not today's snow). Looks only: plans, scores and the steepness readout still use the 5 m ground.
Order: `epts.py` (all points of one survey in a box), `fineground.py` (ground; puts back unclassified last returns on treeless slopes over 32 degrees, which the survey's own filter drops on cliffs), `litfine.py base cloud 8 ... 15`, `photofine.py`, then `patch4.py <old maps> <new maps>`.
Limit: the 2016 survey is the only one there, 2.8 ground points per square meter, so real detail stops near 1 m. Rerun `litfine.py` with `lit2.py` when the sun date changes.
