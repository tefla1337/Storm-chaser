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

# The 3D map as each mountain's second page (branch `v2-map-build`, Dec 27 2026)

In v2 since the night of Dec 26 2026, for all seven maps (eight mountains): the coordinator's choice while Aybars slept, not Aybars's answer, so it stays easy to take out (below). Not in the live app.
Why it is laid out this way: branch `design/map-and-forecast`, `#proposal`. The code:
- `v2/atlas.js`: the page, its words, and the doors to it (a mountain's page and a trip, nowhere else). `v2/skiday.json` and `assets/day-*.webp`: each mountain's plan, so other pages show it without loading a map.
- `make/stage.py` builds `stage.html`, a copy of the storm maps' page cut down to the map, with `stage.js` (takes orders from the page), `sundate.js` (sun and shade at any date and hour), `measure.js` (measure a drop) and `names.js` (names along the runs) put in. The maps' own page is never edited, and `stage.py` stops with the line's text if one it changes is gone.
- `make/readings.py` puts the newest open and closed reading into the copy's `data.json`, and the days table's sun into its `storm.json`, so the two pages can't disagree about the light.
- `make/skiday.js` and `plans.py` draw the plans.

**Again on a new forecast, or after a change to the maps:** `v2/make/again.sh WORK MAPS [NEWER]` does all of it, about 3 minutes without a graphics card, and prints every plan. Read them, serve `WORK/app` and look, commit `v2/`. MAPS is folder `maps/` of branch `storm-maps` (499d3f6e or later: the overnight set of Dec 27 is live there); NEWER is a folder of map files that aren't there yet, and usually isn't needed.
For an artifact: `pack.py WORK/site OUT --newest`, then `pack_maps.py WORK/maps OUT/maps` (`WORK/maps-new` if you gave NEWER). An artifact holds 512 files and 268,435,456 bytes: `pack_maps.py` takes what `pack.py` left (so run it second) and gives up the far squares of full 3D rock first. The live site needs no packing.

**Rules it follows.** Closed terrain isn't in a plan, and the page says under the plan what was left out. The exception (Aybars, Dec 27 2026: a run closed for wind today must not drop out of tomorrow's plan) is a closed run that was open in the week before the list, or is on hold: it stays in the list as "may be back", and the plan never starts there without saying "if the resort opens it". A list read at 11 am or later settles its own day. The rule itself is `make/openlist.py`, a copy of the storm maps' own change; once that is live in `maps/index.html`, delete the file and the block in `stage.py` that runs it. An area is called by the runs that are open in it. Where under half of an area's listed runs are open, its line says how many, and the plan's sentence goes to a fuller area of the same kind if there is one. The list used is always the newest one, also for tomorrow, from the live site's `maps/status.json` (read through the day) before `groomed.json` (mornings only); the live maps use it only on the day itself. Highlands is skied and Snowmass only graded, so Snowmass has no map.

**Names and search (branch `v2-run-names`, Dec 27 2026).** `make/names.js` writes run and lift names along their own lines, with the run's hardest rating in front, in place of the maps' flat labels; how one gets its place is at the top of that file. About one run name for every 31,000 square pixels of map (`ROOM`), a third of that over the numbered areas of the ski plan. The Names button clears them, and the choice is kept. The search box in `atlas.js` is over the map in both views ("/" opens it) and finds runs, lifts, areas and `local.json`'s named spots; the map sends it the list (`find()` in `stage.js`). `atlas.js` tells the map which parts its own boxes cover (`keep`), so no name is written there.
Check after any change to these, or to the maps' lines: `node v2/make/names-check.js [slug ...]`, about a minute a mountain; `SIZE=390x844` for a phone, `WEBKIT=1` for Safari's engine.

**Phones.** They get the live map now (`PHONE_MAP` in `atlas.js`). Set it to false and a phone gets the plan in words, a still picture and the known jumps and cliffs with their videos, and loads no map file but `local.json`. `index.html?still#map-alta` shows that today.

**To take it out:** remove the `atlas.js` line in `index.html`. The doors to the map are put in by `atlas.js` itself, so they go with it; then `atlas.js`, `skiday.json`, `assets/day-*.webp` and `make/`'s six map files can be deleted.

Before it goes live:
- `app.yml` doesn't publish v2. It needs a step like `again.sh` (one mountain failing must keep its last plan and not stop the others).
- Take out the frozen clock (`at=` on the map's address): it is there because this copy's data stands still.
- `?m=` links to the old map page must forward: `altabird` with no resort, `snowmass` (not in the list here), and `show=snow`, `wind`, `day`, `hour`. The GO page embeds `maps/?m=...&embed=1&hour=8`; it must keep working.
- `app_open.py` checks that the map page opens; point it at the new one.
- A push to `storm-maps` can break `stage.py`, so that branch needs a test that builds `stage.html` and draws one mountain.
- Still to put in: the midwinter snow depth, and the page on how the maps work.
- In an artifact, videos open on YouTube; on github.io they can play in the card.
- Phone memory (Aybars's iPhone at Jackson, Dec 26): the live map with 3D rock holds 163 MB at about 38 pictures a second; the first heavy version held 235 MB and the page closed itself once. So one 3D map at a time (`atlas.js` drops the frame when you leave or change mountain), and no large pictures on the map page. This page itself has not been timed on an iPhone.
- Test in WebKit, not only Chrome: the first copy never drew on Aybars's iPhone because Safari's `e.source` wasn't `parent` for the page's orders. `npx playwright install webkit` works in the cloud container (then `install-deps webkit`).
- Phones draw the 3D rock from `-rock3.bin` (storm-maps 514ffb0). If the page dies while drawing it, the map turns it off for 30 days; Scout then shows a line to turn it back on.

**Two front pages to compare (Dec 27).** `#short` is a shorter Home: the answer and its three choices, the 15 mornings, the story, one line a storm. About 5 phone screens instead of 18; the case for the trip is its own page, `#trip`. The switch above both is only for comparing. If Aybars keeps today's, take out the block `shortHome` in `pages.js`, its two routes, `versions()` in `home()` and the last block of `v2.css`.
