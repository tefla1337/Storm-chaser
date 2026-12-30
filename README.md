# storm-maps: the experimental wind and sun maps for the web app

What is still open or unproven: [`OPEN.md`](OPEN.md).

`maps/` is a finished page the app copies as it is. It opens on its own at any address, uses only its own files,
and links back with `../`. It is **experimental and not tested on the hill**; a different model reviewed it on Dec 23 2026 and its fixes are in: a guide to compare with what you find, within one
mountain. It never touches GO / WATCH / SKIP and is not for the backcountry.

- **Open on a mountain:** `maps/?m=<key>&day=<0-3>&wind=<0-7>`. Days: snowing, sunny after snow, dry and cold, spring
  thaw. Wind: N, NE, E, SE, S, SW, W, NW. Keys: `copper`, `winterpark`, `abasin`, `steamboat`,
  `highlands`, `altabird:Alta`, `altabird:Snowbird`, `jackson`.
- **Small version for another page:** `maps/?m=copper&embed=1&hour=8` shows only the headline, the plan and Play, opens at that
  clock hour, and loads the 3D map only when "Show it on the mountain" is tapped (`&map=1` opens it at once). It keeps no settings. In a frame on this
  site it also posts `{maps: {m, ok, date, title, plan, care, forecast, wind, warn, height}}` to the page around it, so that page can print the words itself. Print `warn`
  and `care` with the plan, always; `ok` is false, and the plan empty, when there is no fresh forecast (unless `&day=` picks one by hand). Hours 16 to 23 mean the
  evening before. `make/em2.js` and `em3.js` test it.
- **Moving wind:** `<mountain>-flow.png` from `make/flow.py`; rules, station checks and what failed in `make/RULE-9.md`. The lines are a sketch and no plan uses
  them. `make/solver/` holds the slower WindNinja runs that did worse and are not used. The lines are stretched over each mountain's own range on purpose. Every hour shows its wind; the sun is the small dial under the compass.
- **Finished drawing:** the map canvas gets `data-drawn="<key>"` (without the part after the colon).
- **Our forecast:** the page reads `../data/storm.json` (hourly wind, snow, sun and temperature for the top of each mountain) and sets the
  wind and kind of day from it; rules in `make/RULE-6.md` and, for the wind, `make/RULE-7.md` (each snowy hour is scored by its own wind).
  In flat light (sun values in the same file, 9 am to 3 pm) it goes by trees beside the runs, not by slope direction; rules in `make/RULE-8.md`.
  Made-up test storms come from `make/mkstorm.py`. Alta and Snowbird read `alta` and `snowbird`, else `altabird`. A map's `side` and `speed`
  (`good`, `fair`, `rough`) set the trust notes, and `source` names or credits a wind that is not HRRR's. With no file, a broken one or a run
  over 14 hours old, the viewer picks by hand.
- **Open and groomed runs:** `python make/resort.py maps/status.json` reads the resorts' own public lists (no keys) and writes
  `{mountain: {"d": date, "r": {run: g|p|o|h|c}}}`: groomed, partly groomed, open and not groomed, partly open, closed. The page reads it beside
  itself and falls back to the copy in `data.json`. A list that fails, uses a word it doesn't know or shows nothing open is named on stderr, and that mountain keeps
  the entry already in the output file, so run it over the last good copy.
- **Closed runs in the ski plan** (Dec 28 2026, Aybars's yes): the newest list counts until it is over 7 days old. A closed run may be back if it was open in the 7 days
  before the list, or is on hold or expected: it stays in the scores, the plan starts somewhere open and names it under "May be back" or "May still open". Any other closed
  run is left out, and the plan says so. A list read at 11 am or later settles its own day. The site's `status.json` gives `seen` (last open day), `wait` and `at`, from
  `pipeline/app_runs.py` on `main`; without them every closed run is left out. The safety line looks at every steep run, open or not. Undo: revert the one commit.
- **How it is made** (`make/`, in order): terrain and runs `get`, `run`, `extend`, `hi`, `hi2`; wind `wind2` (the average
  of a terrain rule and a WindNinja run); areas `areas`; where an area's name is drawn, `names` (after `blues`); pictures `photo`, `tex`, `draw3`; sun `sun`; `fine`; blue-run areas and per-run scores `blues`; run ratings
  `rates`; trees beside runs `lined.py --write` (after `rates.py --write`); then `appbuild.py <folder>` bundles the font and three.js and adds the "Experimental" line. The page's own
  source is `maps/index.html`. The scripts read work files that are not here, so treat them as the record of the method.
- **Trees, light and photos** (Dec 24 2026, asked for by Aybars): single trees from the laser scans, a light picture per clock hour for Dec 24's sun plus an overcast one, and newer photos, in `make/look/` with its own README and known gaps. It replaced the fixed `-shade.jpg`. Looks only: no plan, area or score changed.
- **Lift cables** (Dec 29 2026): each lift hangs on its own cable, measured from the laser scans for 56 of 99 lifts, estimated for the rest (`maps/data.json`, a lift's 4th field). How, limits, undo: `make/lifts/README.md`.
- **Tree shade in the Sun colors** (`make/RULE-12.md`): `make/look/treesun.py`, then `sunpng.py`. The plans and the flat-light advice failed their tests with these trees and still use the ground alone and the old tree map.
- **Rules fixed before results:** `make/CLAIMS.md`, `RULE-5.md`, `SUN-CLAIMS.md`, `RULE-4.md`, `RULE-6.md`, `RULE-7.md`, `RULE-8.md` (one choice changed after the picks were seen, logged there).
- **Checks:** `make/plans.js` (needs `site/` served on port 8130) writes every plan; `make/chk.py` looks for unsafe or contradictory ones; `make/st7.js` and
  `make/warn.js` print and recompute plans for made-up storms, `make/light.js` prints them for flat-light days. `make/sm1.js`, `sm2.js` and `sm4.js` check the motion between hours (pictures at rest, steadiness, controls). `make/phototrees.py` and `judge.py` compare the tree reading with aerial photos.
- **Sources:** USGS 3DEP terrain and aerial photos, USFS tree cover, OpenStreetMap runs and lifts (ODbL), run ratings
  from each resort's own list and OpenStreetMap where a list lacks the run. three.js r128 is MIT, Barlow is OFL.

## Sharper picture (Dec 27 2026)
Hold the view still and the page draws it again up to 96 times (48 on phones) and averages: real shade, clean edges. Computers draw up to 28 squares of fine ground instead of 12, phones 7
instead of 4, far ones lighter. Expected snowfall is drawn from the inches, with the inches on the edges; the numbers are the same. A run's line is striped orange and black where the ground
under it falls 20 feet or more. How, timings and traps: `make/look/sharp/LOG.md`. Undo: revert the one commit; the ground files work with the older page too.

## Faster to full detail (Dec 28 2026, Aybars's yes)
Squares of finer ground are prepared by helpers beside the page (`maps/square.js`), up to 8 at once, 2 on phones: full detail in about 1 to 4 seconds on a computer, not 3 to 13, and about
half the wait on Aybars's iPhone. Computers now go up to 40 squares, not 28, with 3D rock on 32, not 18. The picture, the plans and the numbers are the same. `?plain=1` opens the older way, which
also takes over by itself if the helpers fail. `maps/square.js` holds copies of the page's own steps: **change both, and raise `?v=`**. How, timings and limits: `make/look/squares/README.md`.
Undo: revert the merge of PR 349.

## Checked against the real mountains (Dec 27 2026)
Aybars asked for the maps to be checked against real terrain. What changed in `maps/`:
- **Jackson without spring snow.** Its laser scan was flown on May 29 and 30, 2021, with snow still on (11 feet in Corbet's). It was taken out with a snow-free scan from August 2008,
  and heights, light, rock and 3D rock were made again. `jackson-h` (the wide 5 m heights), wind, sun and the ski plans did not change. **Any later Jackson redraw must start from the
  cleaned bare ground** (`bgnew/` in the project files, terrain-audit/ready/ready.tar), and `b1.py` must level the scan against the old ground, or the rock lands up to 21 inches low.
- **Phone rock** that was missing at the Dec 24 depth on four maps, **3,000 trees** on runs cut after the scans (Steamboat, A-Basin), **22 run lines** moved off a cliff, **14 run names** spelled as
  the resorts' own lists do, and the drop heights at Broom Closet and Big Kong.
- `make/look/phones/lite.py`, `make/resort.py`, `make/areas.py` and `make/areas.json` go with these. Undo: revert the one commit.

## Copper's bush jump from a photo (Dec 30 2026)
Snow piled on bushes isn't in a summer scan, so its shape is drawn from Aybars's photo, on half-meter ground in one square, with real 3D branches and caps of snow where the photo has them, and the view flies in close to it. How, sizes, what to rerun after a redraw of
Copper's square 1_4: `make/look/bush/README.md`. Undo: revert the pull request.

## Taken off the site (Dec 27 2026)
Aybars agreed to drop three layers to free 332 MB of the site's 1 GB, for ground detail instead. Nothing has to be made
again to bring one back: commit `a999e1b` still holds every file. From the top of the branch:
- **Close-up aerial photos** (134 MB): `git checkout a999e1b -- 'maps/*-photo.webp' ':!maps/snowmass-*'`, then `CLOSE=1` in `maps/index.html`. The wide photo behind
  "Aerial photo" stayed. Made by `make/look/depths/light12.py` (`light11.py` for Alta and Snowbird).
- **Record snow depth, and Alta and Snowbird's thin 16 inches** (121 MB): `git checkout a999e1b -- maps/<map>-d<inches>` (abasin-d91,
  altabird-d16, altabird-d199, copper-d80, highlands-d98, jackson-d111, steamboat-d184, winterpark-d95) and that depth's entry in
  `maps/depths.json` (`git show a999e1b:maps/depths.json`). Made by the same two scripts and `mkdepths.py`.
- **Snowmass's map** (77 MB): `git checkout a999e1b -- 'maps/snowmass-*'`, its `snowmass` entry in `data.json` and `depths.json`, the key in the list at the top of
  `index.html`, take out the places there that turn `snowmass` into `highlands` (old links and saved choices open Highlands),
  and put back the counts near `class="big"` (eight mountains).
  Its forecast and grading never used the map and go on. On `main`, the app's button is in `STORM_MAPS` in `app/app.js`.

If the ground, trees or runs changed since, files brought back show the old ones: draw them again instead. `make/look/depths/live7.sh` and
`packall.py` still write all three layers, so leave them out when copying new files here.

This branch shares no history with `main` and is never merged into it; it only holds the heavy files.

## Our own forecast on the mountain (Dec 28 2026, Aybars's yes)
Forecast snow opens on our own number for a storm (`../data/bands.json`, "call", from `pipeline/app_bands.py` on `main`), spread by height only; the models and a wind guess are choices. Without
"call" it shows the models as before. Highlands has no call or snow stake of its own: it takes Snowmass's of both, and the text says "Snowmass’s snow stake" (Aybars, Dec 28). Rules and checks: `make/snow/RULE-16.md`, last part. Undo: revert the merge.

**For a page around the map.** `?panel=1` leaves only the map. `show=snow|plan`, `storm=<first report morning, YYYY-MM-DD>`, `at=<UTC time, 2026-12-30T18:00Z>`, `view=picture` (the angle
of the still picture, for the mountains listed in `PIC` in `maps/index.html`), `pic=alta|snowbird|mineral|copperbowl|montezuma|vasquez|beavers` (which picture, where one map has several; the last four are Copper's back bowl, A-Basin's back bowl, Winter Park's cirque and A-Basin's Beavers side, whose maps show the front without it; it counts only together with `view=picture`, and Alta and Snowbird's map opens at its usual view without it) and `fit=cover` can be in the address. Messages go through `postMessage`, taken only from the page the map sits in:
- To the map: `{type: "map-set", storm, at, show, view, pic}`; `{type: "map-frame", box: [x, y, w, h] | null, bg: [r, g, b], awake, room: [top, right, bottom, left]}`, where `box` is where that page's
  16:9 picture sits inside the frame, so the two line up, and `awake: false` stops the drawing while the map is hidden; `{type: "map-enter"}`, into the mountain: the camera flies in, the lens widens to the usual one and
  the picture's box grows to the whole frame, together, in 1.3 s (at once with reduced motion; a drag takes over); `{type: "map-home"}`, back to the picture's angle, lens and box, 0.9 s from inside.
  A `map-frame` that comes while inside only keeps the new box for `map-home`.
- From the map: `map-hello`, `map-ready`, `map-sharp`, `map-set-done {showing, storm}` (`storm` is the one it shows now, which is another one once the one asked for is over; null when it shows a model), `map-frame-done {awake}`, `map-enter-done`, `map-home-done`, `map-out` (Escape was pressed).

**If you change `maps/index.html`,** run `v2/make/stage.py` on `main` against it: the new app's 3D map is made from this page.
