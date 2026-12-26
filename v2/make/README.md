# Redrawing the mountain pictures

`scene.py` draws `assets/scene-*.webp` from the storm maps' own files (heights `-h.bin`, light `-lit-*.webp`, trees `-tr.bin`),
which live on branch `storm-maps`. Fetch them with `gh api .../contents/<path> -H 'Accept: application/vnd.github.raw'`:
the public site doesn't serve the `.bin` files. Views: Alta from the south, Jackson from the west, Steamboat from the east, the rest from the south.
`story.json` is the newest written update cut by storm; for the live version the update itself should write it.

# The other data files

- `season.json`: `python3 v2/make/season.py`, from `live/*.csv`. Its totals must match the generated scorecard.
- `alta.json`: `python3 v2/make/alta_storms.py alta_collins_daily.csv > v2/alta.json`, from branch `climo`. A first count, not reviewed.

# Putting it in the artifact

`python3 v2/make/pack.py SITE OUT`, with SITE a checkout of branch `site`. To try it, serve OUT and open `index.html`.
