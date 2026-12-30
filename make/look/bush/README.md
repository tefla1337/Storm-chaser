# Copper's bush jump, shaped after a photo (Dec 30 2026)

Aybars sent a photo of it: the map showed a small bush on an even slope, the photo a flat pillow of snow on bushes with a steep front. The scan (2016, summer) has the bushes but not the snow they
catch, and our snow rule lays snow on bare ground only, so no redraw would ever make it. Its place on the map was right (Aybars says so too).

**How big.** `fit.py` finds where the photo was taken from our own map: both ropes of Sierra, the slope's skyline and the lip. It lands 11 to 12 m east of the pin, and the cable, the slope and the
trees behind all fall where the photo has them. `pfit.py` finds a shape with the photo's outline; `LIP` in `mk.py` was fitted the same way again on Dec 30, with the half-meter grid's rounding in it. Drawn: about 5 ft over
the slope, front about 7 ft high at about 61 degrees, top nearly flat. Good to a foot or two along the slope. Its width across the slope can't be seen in the photo (from a helmet video, about 3 to 4 m). The size on
Dec 24's 17 inches (about 3 ft, front about 4 ft) is by eye. The photo's date isn't known. (The first version, live for an evening, was a foot higher and a yard too far down the slope, and was nearly all snow.)

**The bush.** Aybars: "bush with lots of snow on it, or like immersed in snow". `branches.py` puts about 1,700 shoots where the photo is dark, and 52 caps of snow where branches carry it. The bush's far side, and how far
it stands out toward the camera, are by eye. The page makes two crossed blades of each shoot, cut to needles in the shader, and a lumpy round of each cap (about 16,000 triangles in all, one draw). They stand on the half-meter ground, so on
thinner snow more of the bush shows.

**What was made**
- `mk.py`: half-meter heights for square 1_4 at both snow depths (`copper-t1_4-fine.webp`, all other ground exactly as before), its line in `copper-fine.json`, and the words, bush file (`b`) and viewpoint (`s`) in `local.json`.
- `branches.py PHOTO`: `maps/copper-bush.json`. Only needed again if the shape in `mk.py` changes. The photo is kept in the project's files, not here.
- `light.py`: the jump's light and shade in that square's light pictures. Only 24 m round it changes; saving again moves other pixels by under 1 of 255 on average.
- `patch.py`, then `patch2.py`: the page. `sharp` in a `-fine.json` lists 16 m blocks always drawn at half a meter, on phones too, at mountains without 3D rock as well. `b` in `local.json` = the file with a spot's branches (`BUSH` in the page says what's in it).
  `s` = where to look from (x, y, meters over the snow, height of the top to look at, x, y to look at if not the pin); once such a spot is picked, and within 90 m of it, the view may come down to 1.4 m over the snow and look up a little. Everywhere else the limits are as before.
  Closer than 30 m such a spot's name and pin are left off, so they don't lie over it.
- `ui.js`: picks the jump from the list like a person would and takes a picture.

**After any redraw of Copper's square 1_4** run `python3 mk.py`, then `python3 light.py` ONCE on fresh light pictures (twice would shade it twice). The two patches were one-time changes.
Phones that have the 3D detail switched off (too little memory) show the plain slope with the scanned bush as a small tree, from the usual distance.
Undo: revert the pull request. The photo is Aybars's own and isn't in this repository.
