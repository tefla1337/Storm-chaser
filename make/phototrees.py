# Trees from the aerial photos, to judge or replace the tree cover maps (RULE-8.md). python phototrees.py <mountain>  -> <mountain>-pt.npy, tree share in a 15 m circle on the photo's grid
import json, sys, numpy as np, scipy.ndimage as nd
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
m = sys.argv[1]; D = json.load(open('site/data.json'))[m]; X0, Y0 = json.load(open('meta.json'))[m][:2]; b = json.load(open('box.json'))[m]
im = np.asarray(Image.open(f'site/{m}-photo.jpg').convert('RGB')).astype('f4'); H, W = im.shape[:2]; k = D['w'] / W
can = np.load(m + '-g.npz')['can']; ii = np.clip(((np.arange(H) + .5) * k + Y0 - b[3]) // 10, 0, can.shape[0] - 1).astype(int); jj = np.clip(((np.arange(W) + .5) * k + b[0] - X0) // 10, 0, can.shape[1] - 1).astype(int)
c = can[np.ix_(ii, jj)]; lum = im.mean(2); s = nd.uniform_filter(lum, 5); sd = np.sqrt(np.maximum(nd.uniform_filter(lum ** 2, 5) - s ** 2, 0))
F = np.stack([lum, im[..., 1] - im[..., 0], im[..., 1] - im[..., 2], s, sd, np.ones_like(lum)], -1); F[..., :5] = (F[..., :5] - F[..., :5].mean((0, 1))) / F[..., :5].std((0, 1))
rng = np.random.default_rng(0); yes = np.flatnonzero(c >= 45); no = np.flatnonzero(c < (1 if (c < 1).sum() > 10000 else 6)); n = min(len(yes), len(no), 60000); q = np.r_[rng.choice(yes, n, False), rng.choice(no, n, False)]; y = np.r_[np.ones(n), np.zeros(n)]
A = F.reshape(-1, 6)[q]; w = np.zeros(6)
for _ in range(25):
    p = 1 / (1 + np.exp(-A @ w)); w += np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A + 1e-3 * np.eye(6), A.T @ (y - p) - 1e-3 * w)
t = (F @ w > 0); r = int(round(15 / k)); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; kk = (yy ** 2 + xx ** 2 <= r * r).astype('f4')
from scipy.signal import fftconvolve
f = np.clip(fftconvolve(t.astype('f4'), kk / kk.sum(), mode='same'), 0, 1); np.save(m + '-pt.npy', (f * 100).astype('u1')); np.save(m + '-pt1.npy', t)
print(m, n, 'sure places right', round(float(((A @ w > 0) == y).mean()), 3), 'tree share', round(float(t.mean()), 2))
