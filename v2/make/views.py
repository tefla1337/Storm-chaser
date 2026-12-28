"""Finishes the mountain pictures that views.js takes from the 3D storm maps: brighter snow, a deeper sky, and the crops the pages use.
python3 views.py <folder with views.js's png files> ../assets  ->  view-<name>.webp (2400 wide), view-<name>-s.webp (1200, phones), card-<name>.webp"""
import sys
import numpy as np
from PIL import Image, ImageFilter

TOP, LOW = (127, 180, 224), (220, 236, 247)          # the map page's own sky, top to bottom
SKY, HAZE = (58, 121, 181), (190, 219, 238)          # what it becomes here
CROP = {"abasin": (0, 0, 2280, 950)}                 # the map's cut edge shows at the right
PEAK = {"abasin": .27, "altabird": .70, "copper": .62, "highlands": .66, "jackson": .5, "steamboat": .48, "winterpark": .32}  # the card's middle


def finish(path, name, out):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, dtype=np.int16)
    h, w, _ = a.shape
    at = (np.arange(h) / (h - 1))[:, None]
    was = (np.array(TOP) * (1 - at) + np.array(LOW) * at)[:, None, :]
    sky = Image.fromarray(((np.abs(a - was).max(2) <= 4) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.7))
    x = np.arange(256) / 255
    y = np.clip((x - .02) / .87, 0, 1)
    y = y + (y * y * (3 - 2 * y) - y) * .35                                    # a little contrast
    lut = [*(np.clip(y * 1.015, 0, 1) * 255).astype(int), *(y * 255).astype(int), *(y * .985 * 255).astype(int)]
    land = im.point(lut).filter(ImageFilter.UnsharpMask(1.2, 45, 2))
    q = np.minimum(1, at / .5) ** .9                                           # the horizon sits in the upper half
    new = Image.fromarray(np.broadcast_to((np.array(SKY) * (1 - q) + np.array(HAZE) * q)[:, None, :], (h, w, 3)).astype(np.uint8))
    im = Image.composite(new, land, sky)
    if name in CROP:
        im = im.crop(CROP[name]).resize((2400, 1000), Image.LANCZOS)
    im.save(f"{out}/view-{name}.webp", quality=80, method=5)
    im.resize((1200, 500), Image.LANCZOS).save(f"{out}/view-{name}-s.webp", quality=80, method=5)
    left = min(2400 - 1275, max(0, int(PEAK[name] * 2400 - 637)))
    im.crop((left, 30, left + 1275, 880)).resize((750, 500), Image.LANCZOS).save(f"{out}/card-{name}.webp", quality=80, method=5)


if __name__ == "__main__":
    import glob
    import os
    for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
        finish(f, os.path.basename(f)[:-4], sys.argv[2])
