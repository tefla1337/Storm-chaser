# Lodges, patrol huts and restrooms on the storm maps

Seven maps, about 765 buildings, 48 of them named. Page: `patch.py` puts `bld.js` and ten small edits into `maps/index.html`.
Data: one `maps/<map>-bld.json` a map (1.3 MB in all).

**Steps** (paths in the scripts are `/home/user/w` and `/home/user/maps`; change them if yours differ)
1. `osm.py`: building outlines, lift ends and names from OpenStreetMap.
2. `want.py`, `getusgs.py`, `fetch.py`, `fetchx.py`, `lazin.py`: laser points around them (USGS 3DEP). Re-downloads, not kept.
3. `ncol.py`: roof and wall colors from NAIP air photos. `img.py`, `naip.py`: pictures to look at.
4. `build.py <map>`: moves each outline onto its scanned roof, cuts the roof into levels, adds lone roofs listed in `yes.json`.
5. `hand.py`: what no scan has: The Aerie, The Nest, Koko's Hut, Steilhang Hut and others, each with its source.
6. `export.py <maps>`: writes the JSON. Names in `names.json`, one line about each in `say.json`.
7. `patch.py <in> <out>`, then look: `shot.js`, `ui.js`; `faults.js` repeats the faults a review found (old graphics, view buttons, switching mountains, a missing file). `mkcopy.py` packs a copy for claude.ai (`trycopy.js` tries it).

`words.js` compares the words on the page with the live one (the plan must not change).

Outlines and the built models (steps 1 and 4): project files, `map-buildings/keep.tar`.

**Years of the scans**: Copper and A-Basin 2016, Winter Park 2020, Steamboat 2020 and 2024, Highlands 2024, Alta/Snowbird 2018 and 2023, Jackson 2020 and 2021. Anything newer must go in by hand.

**Less sure**
- The Nest: outline from an October 2024 photo with the roof on, height from its shadow.
- The Aerie: August 2023 photo, height from its shadow. Glass on both is a pattern.
- Winter Park's new building near 1940, 1309 and three Copper townhouses: height guessed.
- Jackson: the 2021 flight was over snow, so roofs there use the map's own ground.
- Albion Day Lodge's new east wing is not drawn: no photo or scan shows it yet.
- Restrooms missing from OpenStreetMap and far from a lift can be missing here. No patrol hut could be told apart at Steamboat.

**After a redraw of heights**: rerun `export.py` (walls and hut heights use the drawn snow). To take it all out: revert the commit.
