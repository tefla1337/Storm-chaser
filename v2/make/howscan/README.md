# The Diving Board story, from the raw scan

What `v2/howmap.js` shows is one 200 m square at Alta: x 5800 to 6000, y 1950 to 2150 in the Alta/Snowbird map's own meters, plus dated
pictures of our live map from one camera. Rebuild the square only if the snow rule, the bare ground, the rock or the trees there change.

The square. Work in an empty folder with a folder `db/` in it (`PYTHONPATH=<here>`), and in `db/`: `live/`, a copy of the live map's
`altabird-*7_2*`, tiles, `altabird-h.bin` (`storm-maps` branch, `maps/`); `<commit>/data.json` and `<commit>/trees.bin` for the versions named in `facts.py`;
`first-h.png`, `altabird-h.png` of eed6e40d.
1. `fetch1.py altabird 0 5780 6020 1930 2170 db/p18.npy`, then `1` and `p23.npy`: every return of both scans with its time, from the open USGS copy on AWS.
2. `once.py`: each hit once. **The open copy of the 2018 scan lists every hit at Alta and Snowbird twice** (not Jackson, Copper, Winter Park, Steamboat or A-Basin).
3. `prep.py`, `tex.py`: ground, snow and rock back out of our own files; the summer photo (USDA NAIP, August 30, 2024).
4. `export.py OUT`: points in the order the plane measured them, two grounds, rock, two tree lists and pictures, for `v2/assets/how3d/`.
5. `facts.py`: prints the counts the cards quote. `green.py`: the trees against the photo. `hold.py 1` and `hold.py 0`: the held-back test of the rock with and without the doubled hits.

The pictures of the map. In `maps/`: `srv.js 8160` serves any past version of the page, `all.sh` shoots each one (`shoot.js`), `fly.js` the flight in.
All from map 5845.53, 1984.92, 3,111.95 m up, looking at 5901, 2048, 3,106 m, 38 degrees; `HOME` in `howmap.js` is the same camera, so they line up.
The black skies of the first two were cut out. `map-flight.mp4`: `f012` to `f083` of `fly.js`, 20 a second (ffmpeg, x264, crf 29). Shoot it and `map-now.webp` again when the live map changes there.

`step-N.webp` (shown where a browser has no 3D) are screenshots of the finished scene, one for each card that isn't a picture already.
`copper/`: the bush jump further down that page (`pose.py`, where the helmet was; `bush.py`, the slice), on `fetch1.py copper 0 1120 1760 3320 3960 sierra.npy`.
`lens.py` bends a picture of the live map to that camera's lens (`how-bush-eye.webp`). `how-bush-map.webp`: `maps/view.js 6b944386 copper 1920 1080 45 "bp=1420,3760,+25/1326.6,3794,+1/40"`, rows 215 to 975.
The Cirque (`how-ground-a.webp`, `-b`): `view.js` of eed6e40d (PRE as in its header) and 6b944386, `altabird:Snowbird 1600 1048`, `2215,2850,3104/2100,2975,3124/44`, rows 240 down; the first one's black sky filled with the second's.
The page plays the helmet video in YouTube's own player, on a tap.
Videos belong to someone else: link to them, never copy a frame here.
