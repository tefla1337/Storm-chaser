# Our map as the helmet camera would have seen it: python3 lens.py IN.png OUT.png   (assets/how-bush-eye.webp)
# IN: maps/view.js of 6b944386, copper, 3400 x 2000, a plain lens of 116.4022 degrees (620 px) from Q's spot along Q's aim.
# Q: pose.py's one((1324.5, 3796.5)), 9 feet up the hill from where the bush lands on its place in the video, so the bush is in front and clear of the snow.
import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
Q = [1324.5, 3796.5, 3634.70, 37.51, -47.76, -3.85, 383.26, 0.61]
_, _, _, _, _, rol, f, k = Q
W, H, F = 1600, 901, 620
s = 1193 / W
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), float)
h, w, _ = im.shape
v, u = np.mgrid[0:H, 0:W]
X, Y = ((u + .5) * s - 596.5) / f, ((v + .5) * s - 336) / f
r = np.radians(rol)
X, Y = X * np.cos(r) + Y * np.sin(r), -X * np.sin(r) + Y * np.cos(r)
R = np.hypot(X, Y)
g = np.linspace(0, 30, 300001)
m = np.interp(R, (1 - k) * g + k * np.arctan(g), g) / np.maximum(R, 1e-9)  # undo the lens
o = [map_coordinates(im[..., c], [h / 2 + F * Y * m - .5, w / 2 + F * X * m - .5], order=1) for c in range(3)]
Image.fromarray(np.stack(o, -1).clip(0, 255).astype('uint8')).save(sys.argv[2])
