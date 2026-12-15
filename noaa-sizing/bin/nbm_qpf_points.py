"""Read NBM CONUS 6-h QPF for one cycle by byte range and pull 8 site values.
Sizing test only. Usage: python3 -I nbm_qpf_points.py YYYYMMDD HH OUTDIR
Forecast values only; no observations."""
import sys, json, time, urllib.request, math
import numpy as np, pygrib

B = 'https://noaa-nbm-grib2-pds.s3.amazonaws.com'
FLOW = '/home/claude/storm-chaser/pipeline/flow.json'
day, cyc, out = sys.argv[1], sys.argv[2], sys.argv[3]
sites = [(s['code'], s['lat'], s['lon']) for s in json.load(open(FLOW))['sites']]
leads = list(range(6, 169, 6))  # 28 six-hour windows, f006..f168
stats = {'requests': 0, 'bytes': 0}

def get(url, rng=None):
    req = urllib.request.Request(url, headers={'Range': f'bytes={rng[0]}-{rng[1]}'} if rng else {})
    data = urllib.request.urlopen(req, timeout=120).read()
    stats['requests'] += 1; stats['bytes'] += len(data); time.sleep(0.25)
    return data

t0 = time.time(); idxpt = None; rows = {c: [] for c, _, _ in sites}; meta = []
for h in leads:
    url = f'{B}/blend.{day}/{cyc}/core/blend.t{cyc}z.core.f{h:03d}.co.grib2'
    lines = get(url + '.idx').decode().strip().split('\n')
    want = f'APCP:surface:{h-6}-{h} hour acc fcst:'
    i = next(k for k, l in enumerate(lines) if l.split(':', 3)[3].rstrip(':') + ':' == want
             or (want in l and l.endswith(want)))
    start = int(lines[i].split(':')[1]); end = int(lines[i + 1].split(':')[1]) - 1
    msg = get(url, (start, end))
    g = pygrib.fromstring(msg)
    if idxpt is None:
        lats, lons = g.latlons(); lons = np.where(lons > 180, lons - 360, lons)
        idxpt = {}
        for c, la, lo in sites:
            d2 = (lats - la) ** 2 + ((lons - lo) * math.cos(math.radians(la))) ** 2
            j = np.unravel_index(np.argmin(d2), d2.shape)
            idxpt[c] = (j, round(math.sqrt(d2[j]) * 111.2, 2), float(lats[j]), float(lons[j]))
        gridinfo = (g.Nx, g.Ny, g.gridType, getattr(g, 'DxInMetres', None))
    vals = g.values
    for c, _, _ in sites:
        rows[c].append(float(vals[idxpt[c][0]]))
    meta.append((h, g.units, len(msg)))
wall = time.time() - t0
res = {'cycle': f'{day} {cyc}z', 'leads': leads, 'grid': gridinfo, 'units': meta[0][1],
       'requests': stats['requests'], 'bytes': stats['bytes'], 'wall_s': round(wall, 1),
       'msg_bytes_mean': int(sum(m[2] for m in meta) / len(meta)),
       'nearest': {c: {'km': v[1], 'lat': v[2], 'lon': v[3]} for c, v in idxpt.items()},
       'qpf_mm': rows}
json.dump(res, open(f'{out}/sample_{day}{cyc}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'qpf_mm'}, indent=1))
for c in rows:
    print(f'{c:6s}', ' '.join(f'{v:4.1f}' for v in rows[c]), f'| 7d={sum(rows[c]):.1f}')
