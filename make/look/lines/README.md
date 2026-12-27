# Sharp run lines (Dec 26 2026)
Aybars, on the Jackson test copy: "the sharp run lines are great, we need those pushed". Up close the run lines were paint on each square's picture and turned into thick blurry bars. On the finer squares they are now thin ribbons over the ground, on all eight maps, computers and phones.
- `python3 lines.py <index.html in> <index.html out>` puts lines.js into the page. No new files on the site. Undo: revert the commit.
- Farther than the finer squares, and with no 3D, lines are painted as before. So are ski zones (dashed), roads and lifts low to the ground.
- If a browser can't draw the ribbons, the paint comes back by itself.
- Lines follow the ground as drawn: half-meter or 2 m on computers, every 4 m on phones, easing to the coarse ground along a side with no loaded neighbour.
- Checked on an RTX 3090 on all eight maps in snow, photo and ratings, on a phone-sized screen at Jackson and Alta/Snowbird, and read by Sonnet 5.6 (two fixes: lines sinking at a square's edge, a picked run covered by others).
