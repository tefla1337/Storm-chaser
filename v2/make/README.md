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
