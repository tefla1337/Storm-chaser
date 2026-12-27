# Retaking the mountain pictures

The pictures are taken from our own 3D storm maps (branch `storm-maps`, folder `maps/`): real terrain, single trees, no run lines or lifts.
1. Put `maps/` from that branch in an empty folder and serve that folder on port 8151 (`python3 -m http.server 8151`).
2. `node v2/make/views.js OUT [name ...]` takes them at 2400 by 1000, about 30 seconds each without a graphics card. Every camera is in the list at the top.
3. `python3 v2/make/views.py OUT v2/assets` brightens them, gives them a deeper sky and cuts `view-*.webp`, `view-*-s.webp` (phones) and `card-*.webp`.

# The other data files

- `season.json`: `python3 v2/make/season.py scored_snow.csv`, from `live/*.csv` and `scores/scored_snow.csv` on branch `obs`. Its totals must match the generated scorecard.
- `alta.json`: `python3 v2/make/alta_storms.py alta_collins_daily.csv > v2/alta.json`, from branch `climo`.

# Putting it in the artifact

`python3 v2/make/pack.py SITE OUT`, with SITE a checkout of branch `site`. To try it, serve OUT and open `index.html`.

# One number per model (Dec 26 2026)

`oneNumber()` in `pages.js` puts the 15-day ensembles' averages (`radar.json`) in place of the European and American read off Utah's charts at Alta
and Jackson, so tables, charts and violins agree. A storm partly on the ground uses `left` on its call (`pipeline/day_split.py`), as the live app does. `maps.js` differs from the
live app's a little; its total snow map is the same one, by Kuchera's ratio. The list of every number and what became of it: `#thinking`.

# The live 3D maps inside the page (trial, branch `redesign-v2-maps`, Dec 26 2026)

The storm maps' own page is not touched: `python3 v2/make/stage.py MAPS OUT/stage.html` makes a copy of it cut down to the map (MAPS: folder `maps/` of branch
`storm-maps`), adds `stage.js`, and stops if a line it changes is no longer there. `v2/onmountain.js` is the frame around it and prints all the words.
- One number per place: the map is scaled so the resort's stake reads the number the page gives it. Height and wind only set the shape around the stake.
- Put `stage.html` inside MAPS, then `python3 v2/make/pack.py SITE OUT --newest` and `python3 v2/make/pack_maps.py MAPS OUT/maps`. An artifact holds 512 files and 256 MB,
  so the trial leaves out older model runs, other snow depths, aerial photos, five hours of light, Snowmass's finest ground and 3D rock away from named jumps.
- The live site would need none of the packing: `stage.html` beside the maps there reads the same files.
- After a change to the storm maps: retake the pictures (top of this file), run `stage.py`, then pack.
- In an artifact, videos open on YouTube; on github.io they play in the card.
