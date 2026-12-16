"""Shared helper: read one GRIB2 message by byte range (from a .idx line match) and return
values at the grid point nearest each site. Forecast data only."""
import json, math, re, time, urllib.request
import numpy as np, pygrib

FLOW = '/home/claude/work/livecheck/storm-chaser/pipeline/flow.json'
SITES = {s['code']: (s['lat'], s['lon']) for s in json.load(open(FLOW))['sites']}
STATS = {'req': 0, 'bytes': 0}
_pts = {}
_idx = {}


def get(url, rng=None, tries=6):
    req = urllib.request.Request(url, headers={'Range': f'bytes={rng[0]}-{rng[1]}'} if rng else {})
    for i in range(tries):
        try:
            d = urllib.request.urlopen(req, timeout=120).read()
            STATS['req'] += 1; STATS['bytes'] += len(d); time.sleep(0.5)
            return d
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(15 * (i + 1))


def idx_lines(url):
    if url not in _idx:
        _idx[url] = get(url + '.idx').decode().strip().split('\n')
    return _idx[url]


def find(url, pattern):
    """Byte range of the first idx line matching regex `pattern` (NCEP-style idx)."""
    L = idx_lines(url)
    for k, l in enumerate(L):
        if re.search(pattern, l):
            s = int(l.split(':')[1])
            e = int(L[k + 1].split(':')[1]) - 1 if k + 1 < len(L) else None
            return s, e, l
    return None


def read_msg(url, s, e, codes, key):
    data = get(url, (s, e if e is not None else s + 50_000_000))
    g = pygrib.fromstring(data)
    if key not in _pts:
        lats, lons = g.latlons(); lons = np.where(lons > 180, lons - 360, lons)
        d = {}
        for c in codes:
            la, lo = SITES[c]
            d2 = (lats - la) ** 2 + ((lons - lo) * math.cos(math.radians(la))) ** 2
            j = np.unravel_index(int(np.argmin(d2)), d2.shape)
            d[c] = (j, round(math.sqrt(float(d2[j])) * 111.2, 1), float(lats[j]), float(lons[j]))
        _pts[key] = d
    v = g.values
    return {c: float(v[_pts[key][c][0]]) for c in codes}, g


def points(key):
    return {c: {'km': p[1], 'lat': p[2], 'lon': p[3]} for c, p in _pts.get(key, {}).items()}
