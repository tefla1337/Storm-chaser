#!/usr/bin/env python3
"""Room before the inch mark, set in the two fonts themselves:   python3 v2/make/inch_mark.py      (needs fonttools and brotli)

As drawn, both fonts set " against the number before it: a pixel of air at 21 px, so the mark read as part of the last digit (Aybars, Dec 29 2026). Kept in the font, the room is the same
in words, tables, charts and on the maps, which are drawn and take no spacing from the styles. Run it again whenever a font file is cut anew; a font that has the room is left alone."""
import pathlib

from fontTools.ttLib import TTFont

ASSETS = pathlib.Path(__file__).resolve().parents[1] / "assets"
ROOM = {"stake-figures.woff2": 0.079, "national-park.woff2": 0.065}      # empty space left of the mark, in em; as drawn 0.044 and 0.04

for name, em in ROOM.items():
    font = TTFont(ASSETS / name, recalcTimestamp=False)
    cmap, glyf, hmtx = font.getBestCmap(), font["glyf"], font["hmtx"]
    moved = 0
    for g in {cmap[ord(c)] for c in '"″' if ord(c) in cmap}:
        wide, left = hmtx[g]
        by = round(em * font["head"].unitsPerEm) - left
        if by <= 0:
            continue
        shape = glyf[g]
        if shape.isComposite():
            for part in shape.components:
                part.x += by
        else:
            shape.coordinates.translate((by, 0))
        shape.recalcBounds(glyf)
        hmtx[g] = (wide + by, left + by)
        moved += 1
    if moved:
        font.save(ASSETS / name)
    print(f"{name}: {moved} marks moved")
