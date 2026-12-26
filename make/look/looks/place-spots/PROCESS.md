# Placing a known jump, cliff or chute, and fixing the trees and ground round it
Written Dec 26 2026 from the work at Alta and Snowbird, then tried at A-Basin's West Turbo. Not for Snowmass (Aybars tabled it).
**What Aybars wants** (Dec 26, 4:35 pm ET): start with the obvious ones that get the traffic, narrow down by zone, and get trees and ground right round these spots and on expert terrain: "getting that right is something that would really set this apart", even if it takes longer.

## Rules
- A name goes on the map only if the ground lines up with a video, photo or exact directions. A good guess gets "?" (`g:1`) and says "our best match". Otherwise leave it off and list it as open.
- Never invent a cliff. Snow lips and rolls (Zuma Cornice, West Ridge, Onion Roll) aren't in a summer scan: a line or mark, and the text says it's made of snow and changes through the winter.
- Outside the resort, or a place not to jump (Point and Shoot): say it first in the text. No size bigger than we measured or a source states.
- Work on a copy. Live only after Aybars's yes, pushed by the thread that handles storm-maps, after a read by a different model.

## Setup (5 minutes)
`pip install laspy lazrs pyproj rasterio scipy pillow`. Copy scripts/ to a local folder. `bash fetch.sh <map> <storm-maps clone> <maps folder>`, then `export MAPS=<maps folder>/ WORK=<work folder>/`. Coordinates are map metres: x east, y south, from the map's north west corner.

## Steps for one spot
1. **Clues.** /mnt/project-files/famous-cliffs/spots.json has them for the other mountains. Note the run, lift, side, size, and what stands beside it.
2. **Candidates.** `python drops.py <map>` lists every rock step (8 s). `python plan.py <map> x0 x1 y0 y1 2 out.png` shows the zone from above with runs, lifts, trees and step sizes. Usually 2 to 10 candidates are left.
3. **Watch the video.** YouTube refuses this cloud machine. What works: the built-in browser in Aybars's Claude desktop app (their computer must be on, tools named Claude_Browser). Open the video page, run scripts/yt.js there, ask for `sheet(12)`, take a screenshot, then close in on the seconds that matter. No sign in, no saving the video, close the tab. One video at a time.
4. **Read a frame.** Write down what is fixed: skyline, other rock bands, cables, towers, single trees and gaps, which way it faces, where the sun is.
5. **Draw the same view.** `python view.py <map> out.png "x,y,up,tx,ty,pitch,fov" ...` (a second or so each, six at a time) for each candidate. Pitch is minus when looking down. Helmet cameras: up 1.7, fov 90 to 110. Drop those whose skyline is wrong.
   When the frame shows a skyline and a nearer ridge, `python fitpose.py job.json` finds the camera by itself: click 5 or more points on each, give a box to search (wave-example.json). At The Wave it matched 12 points within 1 to 5 pixels and put the camera within about 10 m across the view and 25 m along it, in under a minute. This is the strongest proof we have, use it whenever a ridge is in the picture.
6. **Settle it from the raw laser points.** `pts.py` for a box of about 100 m, then looks/trees-near-names/pov.py (draws every point, so cables, bushes and single trees show). Accept when at least three separate things line up: for example rock shape, tree gap, cable, skyline. One is not enough.
7. **Measure.** Drop within 20 ft from drops.json, checked against class 2 points at the lip and the landing. Write it as a round range ("about 30 to 40 ft in 20 ft").
8. **Write the entry** in maps/local.json under the map's key: `n` name, `k` jump, line or area, `x`,`y`, `t` text for a tap, `g:1` for a best match, `p` path for a line, `f` [near, far] camera distances. Chutes: looks/local-lines/names/route.py finds the way down between two or three points. Lines and jumps show on phones too.
9. **Ask Aybars once**, for the spots they know, with a picture. Their hints settled Diving Board and Big Kong faster than any search.

## Two finds from A-Basin (Granddad's)
- **The scan's own ground layer can drop narrow rock.** Granddad's is a fin 10 ft wide, and every point on it is class 1 with a single return, so the bare ground, the cliff list and the map all miss it. If a video shows a rock where drops.py has nothing, look at class 1 single returns in that box before ruling the spot out. `abasin/fin.py` is a hand fix that adds them to the ground.
- **A camera inside trees** can be found from the tree tops in one frame, good to a few feet: `abasin/treefit2.py`.

## Trees round it
1. **Lifts first.** A real lift hangs straight between its stations, so a mapped line that bends by more than 2 or 3 m without an angle station is wrong. Supreme's bent 48 m and ran up to 150 ft off, which made trees out of chairs and removed real ones. The other 17 lifts at Alta and Snowbird are straight (Collins has its real angle), and where the ropes can be told from trees (Collins lower half, Baldy, Sugarloaf, Mineral Basin, Little Cloud, Peruvian, the Tram) they hang within 5 m of our line. `python cables.py <map> "Lift"` measures the offset; ropes.py is the stricter version for lifts in the woods (needs points saved by trees-near-names/all2.py). Fix a wrong path in data.json.
2. `pts.py` for a box 60 to 150 m round the spot, `findtrees.py <map> pts.npz box out.npz` (add `sparse` at A-Basin and Copper).
3. `photo.py` puts old and new trees on the summer photo. Look for dots on bare rock, roofs, towers and parked cars, and for crowns with no dot. The photo leans a few metres on steep ground, so judge the pattern, not single metres.
4. `merge.py` writes the new list: only the box changes, 6 m in from its edge, old trees full of returns stay, no two within 4 ft.
5. Low bushes: findtrees drops anything under about 5 ft (8 ft without `sparse`). For a bush jump look at the points themselves (0.5 to 2 m up, several returns) and say "bushes" in the text.
6. What an independent check caught at Alta and Snowbird: x is stored in 16 bits as tenths of a metre, so trees beyond 6553 m wrap round to the west edge (drop them); parked cars and buses read as 8 to 13 ft trees (drop short ones on lots and roads with no tall tree within 25 ft); tall firs with a bare lower trunk were dropped until the rule for them was added.
7. Known leftover: the tree shade painted into the light pictures still comes from the old trees until the squares are redrawn (light10.py family).

## Ground and rock round it
- Rock shows in 3D only where the square has half-meter ground (`-fine.webp` and its entry in `<map>-fine.json`), a rock picture (`-rock.webp`, last value 1 in `<map>-tiles.json`) and a cliff file listed in cliffs.json, at each snow depth. If one is missing you see a dark smear: that happened at Big Kong. Fix: looks/README.md, "BIG KONG'S ROCK".
- 3D rock exists at Jackson and Alta/Snowbird. Worth building at Highlands, Winter Park and Steamboat (cliffs3d/next-four/PLAN.md, 33 squares, needs Aybars's yes). Not at A-Basin or Copper: their scan is too thin to beat what is drawn now.

## What each mountain's scan allows
| Map | Scan | Pulses per m2, measured in 150 m boxes | Placing rocks | Trees and bushes |
|---|---|---|---|---|
| Jackson | 2020 | 32 to 44 | very good | very good |
| Alta/Snowbird | 2018, 2023 | 27 and up | very good | very good |
| Highlands | 2024, USGS server only | not measured here, about 10 ground points | good | good |
| Winter Park | 2020 | 10 to 12 | good | good |
| Steamboat | 2020 up high, 2024 lower | 7 to 10 | good | good |
| A-Basin | 2016 | 2.0 to 4.3 (1.5 to 2.6 on the ground) | position yes, shape no | trees yes, bushes poor |
| Copper | 2016 | 1.9 to 2.1 (1.7 to 1.9 on the ground) | position yes, shape no | trees yes, bushes poor |

**How small a rock?** Test: Alta's and Snowbird's dense scan thinned at random (thin2.py, 574 steps). Share found within 8 ft of the true spot and within 35% of the true height:
| Ground points per m2 | 5 to 8 ft | 8 to 12 ft | 12 to 18 ft | over 18 ft |
|---|---|---|---|---|
| 5 | 87% | 92% | 94% | 95% |
| 3 | 79% | 88% | 91% | 94% |
| 2 (A-Basin, Copper) | 74% | 85% | 90% | 86% |
| 1.2 | 59% | 81% | 79% | 82% |

Almost nothing was drawn that isn't there, and a random spot would "match" 4% of the time. This is the best case: a real 2016 scan is also blurrier, and its ground filter drops points on steep rock. So a 9 ft rock at A-Basin can be placed, but check it against a photo or video, and don't quote its size closer than "about 10 ft".

**Trees and bushes, same test** (share still found within 6 ft):
| Pulses per m2 | 4 to 8 ft | 8 to 16 ft | 16 to 30 ft | over 30 ft |
|---|---|---|---|---|
| 10 | 61% | 90% | 93% | 95% |
| 4 | 39% | 68% | 90% | 90% |
| 2 | 25% | 47% | 85% | 87% |

So Copper's Sierra bush jump can't be found from the scan alone: three bushes in four would be missing. Use the summer photo, the lift towers and the video.

## What redoing the trees takes
- Round one spot: a few minutes of machine time and one look at the photo.
- A whole mountain: 256 m blocks as in trees-near-names/all.py. Alta and Snowbird, 540 blocks, took under half an hour with 4 workers. Smaller maps less. Highlands needs its USGS files first (3.7 GB for 18 files).
- Then, for all of them: check buildings, parking lots and lift lines, compare with photos in 10 places, a read by a different model, a look on a phone.
- Order: named spots, then runs marked double black, then the rest.

## Tried at A-Basin (a test, nothing placed)
- drops.py: 2,429 steps in 8 s. Round the top of West Turbo it shows a tight group of 8 to 14 ft steps, x 1485 to 1535, y 1025 to 1080, right beside the Pallavicini lift: that fits "8 ft rock above a chute" in spots.json. Next step there: the video.
- Trees in a 200 by 140 m box there: 239 on the map, 420 found, and nearly all sit on crowns in the photo. So A-Basin's glades gain a lot too.
- cables.py did not work there (thin scan, trees either side).

## Share the work
One thread a mountain: A-Basin, Copper, Winter Park, Highlands, Steamboat, Jackson. Files that threads would share: local.json (each thread edits only its own map's key) and data.json (only its lift). Hand over a folder with files, a list of checksums and a short README, as in looks/ready-1/. Write each placed spot, its evidence and what was ruled out in place-spots/<map>.md, so nobody repeats a search.
