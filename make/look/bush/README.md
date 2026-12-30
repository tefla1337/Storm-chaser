# Copper's bush jump, shaped after a photo (Dec 30 2026)

Aybars sent a photo of it: the map showed a small bush on an even slope, the photo a flat pillow of snow on bushes with a steep front. The scan (2016, summer) has the bushes but not the snow they
catch, and our snow rule lays snow on bare ground only, so no redraw would ever make it. Its place on the map was right (Aybars says so too).

**How big.** `fit.py` finds where the photo was taken from our own map: both ropes of Sierra, the slope's skyline and the lip. It lands 11 to 12 m east of the pin, and the cable, the slope and the
trees behind all fall where the photo has them. `pfit.py` then finds the shape with the photo's outline: 1.5 to 2.1 m over the slope at the lip, a front of about 60 to 64 degrees. Drawn: about 6 ft over
the slope, front about 10 ft high, top nearly flat. Good to a foot or two along the slope. Its width across the slope can't be seen in the photo (from a helmet video, about 3 to 4 m). The size on
Dec 24's 17 inches (about 3 1/2 ft, front 6 to 7 ft) is by eye. The photo's date isn't known.

**What was made**
- `mk.py`: half-meter heights for square 1_4 at both snow depths (`copper-t1_4-fine.webp`, all other ground exactly as before), its line in `copper-fine.json`, and the words, twigs (`b`) and viewpoint (`s`) in `local.json`.
- `light.py`: the jump's light and shade in that square's light pictures. Only 24 m round it changes; saving again moves other pixels by under 1 of 255 on average.
- `patch.py`: the page. `sharp` in a `-fine.json` lists 16 m blocks always drawn at half a meter, on phones too, at mountains without 3D rock as well. `b` in `local.json` = twigs poking out of the snow.
  `s` = where to look from (x, y, meters over the snow, height of the top to look at); once such a spot is picked, and within 90 m of it, the view may come down to 2 m over the snow and look up a little. Everywhere else the limits are as before.
- `ui.js`: picks the jump from the list like a person would and takes a picture.

**After any redraw of Copper's square 1_4** run `python3 mk.py`, then `python3 light.py` ONCE on fresh light pictures (twice would shade it twice). `patch.py` was a one-time change.
Phones that have the 3D detail switched off (too little memory) show the plain slope and no twigs.
Undo: revert the pull request. The photo is Aybars's own and isn't in this repository.
