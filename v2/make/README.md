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

# The 3D map as each mountain's second page (branch `design/map-and-forecast`, Dec 27 2026)

Going into v2 since the night of Dec 26 2026: the coordinator's choice while Aybars slept, not Aybars's answer, so it stays easy to take out. Not in the live app. What and why, for a reader: `#proposal`. Code: `v2/atlas.js` (the page, the words, the doors from other pages),
`v2/make/stage.js` and `stage.py` (the storm maps' own page cut down to the map; it isn't edited by hand and `stage.py` stops if a line it changes is gone),
`v2/make/skiday.js` (each mountain's plan in words and as a picture, so other pages show them without loading a map).

To make it again after a change to the storm maps or a new forecast:
1. `python3 v2/make/stage.py MAPS MAPS/stage.html` (MAPS: folder `maps/` of branch `storm-maps`, at 02f69667 or later: it has the iPhone panning fix).
2. Serve v2, the site's `data/` and MAPS (as `maps/`) together on port 8200, then `node v2/make/skiday.js OUT [slug ...]`: about 10 seconds a mountain. Save `day-*.png` as webp, quality 80, in `v2/assets`.
3. For an artifact: `pack.py SITE OUT --newest`, then `pack_maps.py MAPS OUT/maps altabird,jackson,copper`. The live site needs no packing.

If the map ships on computers first (Aybars, Dec 27 2026: "that's ok"): set `PHONE_MAP` to false in `atlas.js`. A phone then gets the day's plan in words, the still picture of it and
the known jumps and cliffs with their videos, and loads no map file but `local.json`. `index.html?still#map-alta` on a phone shows it today.

Before it goes live:
- `app.yml` doesn't publish v2. It needs steps for 1 and 2 (about 3 minutes for all eight; one mountain failing must keep its last plan and not stop the others).
- Take out the frozen clock (`at=` on the map's address): it is there because this copy's data stands still.
- `?m=` links to the old map page must forward: `altabird` with no resort, `snowmass` (not in the list here), and `show=snow`, `wind`, `day`, `hour`. The GO page embeds `maps/?m=...&embed=1&hour=8`; it must keep working.
- `app_open.py` checks that the map page opens; point it at the new one.
- A push to `storm-maps` can break `stage.py`, so that branch needs a test that builds `stage.html` and draws one mountain.
- One reading of the light: the days table reads HRRR's direct sun at the resort's point (`app_light.py`), the plan at the ridge-top point (`app_wind.py` TOPS).
- Still to put in: measure a drop, sun by date (both on the Jackson test copy, "Make desktop maps look more real"), the midwinter snow depth, the page on how the maps work.
- In an artifact, videos open on YouTube; on github.io they can play in the card.
- Phone memory (measured on Aybars's iPhone at Jackson, Dec 26): today's map holds 78 MB and runs at about 53 pictures a second; the first half-meter ground with 3D rock held 234 MB, ran at 33, and the page reopened itself once.
  A lighter one at 163 MB is not timed yet. So keep one 3D map at a time (`atlas.js` drops the frame when you leave or change mountain; check on a real iPhone that Safari gives its memory back), and no large pictures on the map page.
- Test in WebKit, not only Chrome: the first copy never drew on Aybars's iPhone because Safari's `e.source` wasn't `parent` for the page's orders. `npx playwright install webkit` works in the cloud container (then `install-deps webkit`).
- Phones draw the 3D rock from `-rock3.bin` (storm-maps 514ffb0). If the page dies while drawing it, the map turns it off for 30 days; Scout then shows a line to turn it back on.
