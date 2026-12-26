# Redrawing the mountain pictures

`scene.py` draws `assets/scene-*.webp` (and the 5:6 crops `card-*.webp` are cut from them) from the storm maps' own files (heights `-h.bin`, light `-lit-*.webp`, trees `-tr.bin`),
which live on branch `storm-maps`. Fetch them with `gh api .../contents/<path> -H 'Accept: application/vnd.github.raw'`:
the public site doesn't serve the `.bin` files. Views: Alta from the south, Jackson from the west, Steamboat from the east, the rest from the south.

# The other data files

- `season.json`: `python3 v2/make/season.py scored_snow.csv`, from `live/*.csv` and `scores/scored_snow.csv` on branch `obs`. Its totals must match the generated scorecard.
- `alta.json`: `python3 v2/make/alta_storms.py alta_collins_daily.csv > v2/alta.json`, from branch `climo`.

# Putting it in the artifact

`python3 v2/make/pack.py SITE OUT`, with SITE a checkout of branch `site`. To try it, serve OUT and open `index.html`.

# One number per model (Dec 26 2026)

`oneNumber()` in `pages.js` puts the 15-day ensembles' averages (`radar.json`) in place of the European and American read off Utah's charts at Alta
and Jackson, so tables, charts and violins agree. A storm partly on the ground uses `left` on its call (`pipeline/day_split.py`), as the live app does. `maps.js` differs from the
live app's a little; its total snow map is the same one, by Kuchera's ratio. The list of every number and what became of it: `#thinking`.
