#!/usr/bin/env python3
"""Stack the accumulation panels (top ~36%: title, water, snow) of several plume images into one
JPEG, so one image read covers several sites (~3k tokens instead of ~3k per site).

Usage (from the repo, after `git fetch --depth 1 origin plumes`):
  python3 pipeline/plume_montage.py <run, e.g. 2026121100> <out.jpg> [CODE ...]
Default codes: the Colorado sites (STORM CABTP SCEC2 CO070 SMASS KSBS).
"""
import io
import subprocess
import sys

from PIL import Image

run, out = sys.argv[1], sys.argv[2]
codes = sys.argv[3:] or ["STORM", "CABTP", "SCEC2", "CO070", "SMASS", "KSBS"]
tiles = []
for code in codes:
    png = subprocess.run(["git", "show", f"FETCH_HEAD:ens/{run}/{code}.png"],
                         capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    tile = im.crop((0, 0, im.width, int(im.height * 0.36)))
    tile.thumbnail((1000, 1000))
    tiles.append(tile)
rows = (len(tiles) + 1) // 2
w = max(t.width for t in tiles)
h = max(t.height for t in tiles)
sheet = Image.new("RGB", (w * 2, h * rows), "white")
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i // rows) * w, (i % rows) * h))
sheet.save(out, quality=78)
print(out, sheet.size)
