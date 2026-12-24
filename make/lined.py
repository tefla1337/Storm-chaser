# Trees beside each run (RULE-8.md): the share of a run where tree cover, averaged over a 100 m circle, is 25%+ somewhere 25 to 60 m to either side. python lined.py [--write]
# Writes areas[i].f = share for the area, runs[i][4][5] = share for the run. Run after rates.py --write.
import json, sys
import numpy as np
from matplotlib.path import Path
COVER, STEP = 25, 20
D = json.load(open('site/data.json')); META = json.load(open('meta.json')); BOX = json.load(open('box.json'))
DISK = [(dx, dy) for dx in range(-60, 61, 10) for dy in range(-60, 61, 10) if dx * dx + dy * dy <= 3600]
def share(path, can, ox, oy, scale=1):
    """(points beside trees, points) of one run's path, in the page's meters."""
    def tree(x, y):
        i, j = np.floor((np.asarray(y) * scale + oy) / 10).astype(int), np.floor((np.asarray(x) * scale + ox) / 10).astype(int)
        return can[np.clip(i, 0, can.shape[0] - 1), np.clip(j, 0, can.shape[1] - 1)]
    hit = n = 0
    for part in path.split('M')[1:]:
        p = np.array([[float(v) for v in q.split()] for q in part.split('L')]) / scale
        if len(p) > 3 and (p[0] == p[-1]).all():
            gx, gy = np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max() + 1, STEP), np.arange(p[:, 1].min(), p[:, 1].max() + 1, STEP))
            q = np.c_[gx.ravel(), gy.ravel()]; q = q[Path(p).contains_points(q)]
            best = np.max([tree(q[:, 0] + a, q[:, 1] + b) for a, b in DISK], axis=0) if len(q) else np.array([])
        elif len(p) > 1:
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            if not d[-1]: continue
            s = np.arange(0, d[-1], STEP); x, y = np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])
            e = np.minimum(s + 10, d[-1]); b = np.maximum(s - 10, 0)
            tx, ty = np.interp(e, d, p[:, 0]) - np.interp(b, d, p[:, 0]), np.interp(e, d, p[:, 1]) - np.interp(b, d, p[:, 1]); l = np.maximum(np.hypot(tx, ty), 1e-6)
            best = np.max([tree(x - ty / l * r, y + tx / l * r) for r in (-60, -50, -40, -30, -25, 25, 30, 40, 50, 60)], axis=0)
        else: continue
        hit += int((best >= COVER).sum()); n += len(best)
    return hit, n
if __name__ == '__main__':
    for m, M in D.items():
        X0, Y0 = META[m][:2]; b = BOX[m]; can = np.load(m + '-g.npz')['can']; got = {}
        for r in M['runs']:
            if len(r) > 4 and r[4]:
                got[r[0]] = share(r[1], can, b[0] - X0, Y0 - b[3]); h, n = got[r[0]]; del r[4][5:]; r[4].append(round(h / max(n, 1), 2))
        for a in M['areas']:
            h, n = np.sum([got[r] for r in a['r'] if r in got], axis=0); a['f'] = round(float(h / max(n, 1)), 2)
            print(m, a['n'], 'f', a['f'], 'c', a['c'], 'max ft', a['e'][:2], 'missing', [r for r in a['r'] if r not in got])
    if '--write' in sys.argv: json.dump(D, open('site/data.json', 'w'), separators=(',', ':'), ensure_ascii=False)
