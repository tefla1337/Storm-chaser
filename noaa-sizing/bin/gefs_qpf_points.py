"""Read GEFS v12 0.25-deg 6-h APCP per member by byte range at the 8 flow.json sites.
Sizing test only; forecast values only. Usage:
python3 -I gefs_qpf_points.py YYYYMMDD HH MEMBERS(comma, e.g. c00,p01) LEADS(e.g. 6-168 or 120) OUTJSON"""
import sys, json, time, urllib.request, math
import numpy as np, pygrib
B = 'https://noaa-gefs-pds.s3.amazonaws.com'
FLOW = '/home/claude/storm-chaser/pipeline/flow.json'
day, cyc, mems, lspec, out = sys.argv[1:6]
sites = [(s['code'], s['lat'], s['lon']) for s in json.load(open(FLOW))['sites']]
if '-' in lspec:
    a, b = map(int, lspec.split('-')); leads = list(range(a, b + 1, 6))
else:
    leads = [int(lspec)]
st = {'req': 0, 'bytes': 0}
def get(url, rng=None):
    req = urllib.request.Request(url, headers={'Range': f'bytes={rng[0]}-{rng[1]}'} if rng else {})
    d = urllib.request.urlopen(req, timeout=120).read(); st['req'] += 1; st['bytes'] += len(d); time.sleep(0.25); return d
t0 = time.time(); pts = None; res = {}
for m in mems.split(','):
    res[m] = {c: [] for c, _, _ in sites}
    for h in leads:
        url = f'{B}/gefs.{day}/{cyc}/atmos/pgrb2sp25/ge{m}.t{cyc}z.pgrb2s.0p25.f{h:03d}'
        L = get(url + '.idx').decode().strip().split('\n')
        i = next(k for k, l in enumerate(L) if f':APCP:surface:{h-6}-{h} hour acc fcst:' in l)
        s, e = int(L[i].split(':')[1]), int(L[i + 1].split(':')[1]) - 1
        g = pygrib.fromstring(get(url, (s, e)))
        if pts is None:
            lats, lons = g.latlons(); lons = np.where(lons > 180, lons - 360, lons)
            pts = {}
            for c, la, lo in sites:
                d2 = (lats - la) ** 2 + ((lons - lo) * math.cos(math.radians(la))) ** 2
                j = np.unravel_index(np.argmin(d2), d2.shape); pts[c] = (j, round(math.sqrt(d2[j]) * 111.2, 1))
        v = g.values
        for c, _, _ in sites: res[m][c].append(round(float(v[pts[c][0]]), 1))
summary = {'cycle': f'{day} {cyc}z', 'members': mems, 'leads': leads, 'requests': st['req'],
           'bytes': st['bytes'], 'wall_s': round(time.time() - t0, 1),
           'nearest_km': {c: p[1] for c, p in pts.items()}}
json.dump({**summary, 'qpf_mm': res}, open(out, 'w'), indent=1)
print(json.dumps(summary))
for m in res:
    for c in res[m]:
        print(m, f'{c:6s}', ' '.join(f'{x:4.1f}' for x in res[m][c]), f'| sum={sum(res[m][c]):.1f}')
