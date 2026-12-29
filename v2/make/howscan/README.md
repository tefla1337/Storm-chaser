# The Copper story's scene, from the raw scan

What `v2/howmap.js` shows is one 640 m square of Sierra at Copper: x 1120 to 1760, y 3320 to 3960 in the Copper map's own meters.
Rebuild it only if the square, the snow rule or the bare ground there changes. Work in an empty folder that holds `maps/`, a copy of the
live maps' Copper files (`storm-maps` branch, `maps/`), and run these in order:

1. `fetch1.py copper 0 1120 1760 3320 3960 sierra.npy`: every return in the box with its time, from the open USGS copy on AWS.
2. `pose.py`: where the helmet was at 0:14 of the video, from seven landmarks; writes `pose.json` and the grid of tries.
3. `tex.py`, `stitch.py`: the summer photo (USDA NAIP, 2023), the 10 m national grid, the live map's winter picture.
4. `export.py OUT`: the points in the order the plane measured them, three grounds, trees and pictures, for `v2/assets/how3d/`.
5. `facts.py`: prints the counts the cards quote.

The bare ground comes from project files, `sharper-terrain/bare-ground/`. The still pictures (`step-0..9.webp`, shown where a browser has no
3D) are screenshots of the finished scene, one a step. The video belongs to someone else: link to it, never copy a frame here.
