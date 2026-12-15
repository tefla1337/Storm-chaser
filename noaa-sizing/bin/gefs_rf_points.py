"""Read one GEFSv12 reforecast member's APCP file (Days:1-10) by one byte range covering f000-f168,
keep the 6-h buckets, extract the 8 flow.json sites. Sizing test only; forecast values only.
Usage: python3 -I gefs_rf_points.py YYYYMMDDHH MEMBER OUTJSON"""
import sys, json, time, urllib.request, math
import numpy as np, pygrib
init, mem, out = sys.argv[1:4]
FLOW = '/home/claude/storm-chaser/pipeline/flow.json'
sites = [(s['code'], s['lat'], s['lon']) for s in json.load(open(FLOW))['sites']]
url = (f'https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast/{init[:4]}/{init}/{mem}/'
       f'Days:1-10/apcp_sfc_{init}_{mem}.grib2')
st = {'req': 0, 'bytes': 0}
def get(u, rng=None):
    r = urllib.request.Request(u, headers={'Range': f'bytes={rng[0]}-{rng[1]}'} if rng else {})
    d = urllib.request.urlopen(r, timeout=300).read(); st['req'] += 1; st['bytes'] += len(d); time.sleep(0.25); return d
t0 = time.time()
L = get(url + '.idx').decode().strip().split('\n')
k = next(i for i, l in enumerate(L) if ':APCP:surface:162-168 hour acc fcst:' in l)
end = int(L[k + 1].split(':')[1]) - 1
blob = get(url, (0, end))
tmp = out + '.grib2'; open(tmp, 'wb').write(blob)
pts = None; res = {c: [] for c, _, _ in sites}; leads = []
for g in pygrib.open(tmp):
    if g.endStep - g.startStep != 6: continue
    if pts is None:
        lats, lons = g.latlons(); lons = np.where(lons > 180, lons - 360, lons); pts = {}
        for c, la, lo in sites:
            d2 = (lats - la) ** 2 + ((lons - lo) * math.cos(math.radians(la))) ** 2
            j = np.unravel_index(np.argmin(d2), d2.shape); pts[c] = (j, round(math.sqrt(d2[j]) * 111.2, 1))
        grid = (g.Ni, g.Nj, g.gridType)
    leads.append(g.endStep); v = g.values
    for c, _, _ in sites: res[c].append(round(float(v[pts[c][0]]), 1))
s = {'init': init, 'member': mem, 'grid': grid, 'leads': leads, 'requests': st['req'], 'bytes': st['bytes'],
     'wall_s': round(time.time() - t0, 1), 'nearest_km': {c: p[1] for c, p in pts.items()}}
json.dump({**s, 'qpf_mm': res}, open(out, 'w'), indent=1); print(json.dumps(s))
for c in res: print(f'{c:6s}', ' '.join(f'{x:4.1f}' for x in res[c]), f'| sum={sum(res[c]):.1f}')
