# The look of the storm maps: light, trees, photos (Dec 24 2026)
Aybars asked for sharper terrain and views, liked the Copper test copy, and chose all eight maps. This changes how the maps look. It doesn't change any plan, area, color or score.

**What it is made from**
- Trees: the tallest laser return on each meter, less the ground, one tree per local top, 8 ft to 148 ft. Dropped: tops within 9 m of a lift line, on roads and lots, and ones that aren't green in the photo (the lowest 1.5% on the lower mountain are taken as roofs and poles; the lowest 5% on slopes over 42 degrees as cliff edges). Those two cuts are guesses that looked right, not measured.
- Laser points: USGS 3DEP, the newest survey on each map, and the one before where the newest has no ground (`plan.json` lists every tile). `ept.py` reads the open AWS copy; only CO_CONMGaps_2_D24 (Steamboat, Snowmass, Highlands) and Winter Park's newest came from USGS's own server, which refuses more than about 80 connections (error 429).
- Light: the real sun on Dec 24 at each clock hour's middle, 8 am to 3 pm Mountain, over a 1 m grid of ground (A-Basin's comes from 2 m) with those trees, far ridges from 10 m ground 6 km out, and an overcast picture. The forecast picks the picture hour by hour. At night it is always the overcast one, and so is the flat map drawn without 3D.
- Photos: NAIP 2023 in Colorado, 2024 in Utah and Wyoming.

**Order:** `gp.py` ground and photo, `wide.py` far ridges, `plan.py` then `run.py` (calls `tile.py`) or `ept.py` for the points, `trees2.py <map>`, `cover.py <map>` (trees per 500 m block, shows a survey that didn't load), `lit2.py <map> cloud 8 9 ... 15`, then `patch2.py <old maps> <new maps>` (borrows edits from `patch.py`) for the page. The scripts read work files that aren't here.

**Known gaps**
- The sun is Dec 24's all season. By late January it is about 5 degrees higher at noon, so real shadows are shorter: rerun `lit2.py` with a new date before then.
- Trees stand where they stood when the plane flew (2016 to 2024); newer cuts and glades are missing.
- The Sun view (`-sun.png`) and the flat-light plans still use the older tree maps, not these trees.
- Alta and Snowbird have strips with no trees at the map's top-left corner and along its right edge, where the survey ends.
- With Trees on Flat, and with no 3D, the same trees are painted as flat marks.
- On phones a map draws at most as many trees as Copper's, the only one tried on a real phone.
