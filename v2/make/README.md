# Redrawing the mountain pictures

`scene.py` draws `assets/scene-*.webp` from the storm maps' own files (heights `-h.bin`, light `-lit-*.webp`, trees `-tr.bin`),
which live on branch `storm-maps`. Fetch them with `gh api .../contents/<path> -H 'Accept: application/vnd.github.raw'`:
the public site doesn't serve the `.bin` files. Views: Alta from the south, Jackson from the west, Steamboat from the east, the rest from the south.
`story.json` is the newest written update cut by storm; for the live version the update itself should write it.
