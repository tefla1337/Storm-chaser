# Real 3D cliff faces, second version: all of Jackson and Alta/Snowbird (Dec 26, 2026)
Bare rock from the raw laser points, no snow in it. The page draws it under the snow surface and leaves the snow out where that depth's rock picture shows rock, so one file a square serves every snow depth. The first version (one square, snow drawn into the cliff) is in the folder above.

## Rebuild (work folder /root/w: sm = clone of storm-maps, bg = ../../bare-ground tifs, dem = far terrain)
1. dem2.py jackson, dem3.py altabird : 10 m terrain around the map, for shadows (USGS, open).
2. run.py <map> <i,j> <i,j> ... : three steps for each square, about 80 s a square with 4 cores. Files land in cb/.
   - b1.py : zone = rock in any depth's picture (Alta/Snowbird: 16 in, 35 in, 65 in), plus steep treeless ground at Jackson; laser points from the open AWS copy (Jackson NConverse_5, holes filled from NConverse_3; Alta/Snowbird Central Utah 2018, then NV_USFSR4_2_D23); plants removed; 12 m past the square's edge so neighbors match.
   - b2.py (DEPTH=11) : screened Poisson surface, cut to the zone, thinned to 4 triangles a square meter of face (PER).
   - b4.py : light for 8 hours, sky, rock or ledge, laser brightness, packed file. It also marks where the ground may be left out: only where the faces really cover it.
3. b3.py <tag> on a `holdout` build : distance from held-back laser points to the drawn faces. seam.py <map> : how well squares meet.
4. patch2.py <page> <page out> : what the live page needs (fits the page with the depth buttons, aba8a0f5). Add `c` for the split view (compare3.py, views2.json). Beside the page it needs <map>-cliff.json (list of squares) and <map>-t<i>_<j>-cliff.bin.

## Traps
- altabird-6_4: fill the lake south of Alta to 2,871 m in the bare tif first (85 m pit).
- lib.py's T is 1536 cells, not 768 m.
- Must be rerun for a square if its bare ground changes. A snow redraw alone does NOT need a rerun.

## Added later the same night
- Tall walls: points are kept if they lie between the lowest and highest ground within 1.5 m (b1.py), walls with no laser point near are filled with the bare ground's own surface, and at Alta/Snowbird NV_USFSR4_2_D23 (Aug and Sep 2023, no snow) is added on ground over 58 degrees. Without this Devil's Castle had holes and lost its wall points.
- The page also leaves out snow that would stand over about 57 degrees on a bare wall (second mask in the file), and draws today's surface 4 m deeper behind the cut so no gap can show the far side of the mountain.
- run.py is now `run.py jackson:1,2 altabird:3,3 ...` and writes to cb2/. All 66 files are in files/ here (89 MB). Two hours for all, 4 cores.
- hold.sh : held-back check. asm.sh : packs the test copy (one pack a square). final.js : clicks through the test copy.

## Measured (10% of laser points held back; distance to the drawn surface, 90% within)
| square | new | today's half-meter ground | over 75 degrees, new | today |
|---|---|---|---|---|
| jackson 1_2 | 10 cm | 53 cm | 12 | 114 |
| jackson 3_1 | 12 | 66 | 14 | 121 |
| altabird 3_3 | 15 | 56 | 18 | 98 |
| altabird 6_3 | 15 | 54 | 17 | 102 |
Square joins: 90% within 11 to 12 cm. At Alta/Snowbird a few small rocks end at a join (2% of the edge length); today's look fills in there.

## Before it goes live
STATE Dec 25, 10:40 pm MT: Aybars said yes to both mountains (10:28 pm). Handed to "Get sharper terrain for storm maps" to push.
- `ready/`: index.html (storm-maps 46e7ea2's page with patch2.py, no `compare`), cliffs.json (one list for all mountains, replaces the <map>-cliff.json files), manifest.json (sha256 of all 68 files). The 66 .bin files are in `files/`. All go in maps/; scripts go under make/look/cliffs/. If the page changed since 46e7ea2, rerun patch2.py on the new one: it stops if a spot it changes has moved.
- Read by Sonnet 5.6 (Dec 25): decoder ran right on all 66 files, no crash, leak or mix-up found. Its four suggestions are in: cliffs behind you aren't drawn; the file downloads on its own (one at a time, given up after a minute, cancelled on a switch, tried 3 times); the list doesn't hold up finer ground; nothing is fetched that can't be used. A second Sonnet 5.6 read of those four edits (Dec 25, 10:32 pm MT) caught the culling limit with two axes swapped (cliffs could vanish at some angles); fixed, and decode_check.js finds 0 of 9.48 million vertices outside their limit in all 66 files (1.07 million before).
- Tested in a software browser: Jackson at 31, 56, 111 in and Mount Baldy at 35, 65, 199 in by picture; quick mountain switches; graphics reset (lost.js); slow, failed and missing files (slow.js); phone size loads no cliffs, pan.js and pinch.js as today's page.
- NOT tested: a real graphics chip (up to about 7 million triangles close to a big wall, about 3 million today; the page's slow-computer switch shortens how far they load).
- A snow redraw needs no rebuild: Jackson's new depths (Dec 25) are covered 98% or better by the same files. Its baked light still comes from the older, slightly higher snow; no visible fault at Corbet's or Tensleep.
- TRAP: Limber Pine's rocks are buried at Jackson's new average depth, so it left the test copy's buttons.
