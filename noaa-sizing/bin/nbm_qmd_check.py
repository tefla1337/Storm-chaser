"""Read NBM qmd 24-h QPF records (bare + 10/50/90 percentile) at one lead and compare the bare
record with the sum of the core 6-h QPF already read. Forecast values only.
Usage: python3 -I nbm_qmd_check.py YYYYMMDD HH LEAD SAMPLEJSON"""
import sys, json, time, urllib.request
import numpy as np, pygrib
B = 'https://noaa-nbm-grib2-pds.s3.amazonaws.com'
day, cyc, h, sj = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
S = json.load(open(sj)); st = {'req': 0, 'bytes': 0}
def get(url, rng=None):
    req = urllib.request.Request(url, headers={'Range': f'bytes={rng[0]}-{rng[1]}'} if rng else {})
    d = urllib.request.urlopen(req, timeout=120).read(); st['req'] += 1; st['bytes'] += len(d); time.sleep(0.25); return d
url = f'{B}/blend.{day}/{cyc}/qmd/blend.t{cyc}z.qmd.f{h:03d}.co.grib2'
L = get(url + '.idx').decode().strip().split('\n')
per = f'{h//24-1}-{h//24} day acc fcst:'
want = {'bare': per, 'p10': per + '10% level', 'p50': per + '50% level', 'p90': per + '90% level'}
lats = lons = None; out = {}
for name, w in want.items():
    i = next(k for k, l in enumerate(L) if l.split(':', 3)[3].endswith('APCP:surface:' + w) or l.split(':', 3)[3] == 'APCP:surface:' + w)
    s, e = int(L[i].split(':')[1]), int(L[i + 1].split(':')[1]) - 1
    g = pygrib.fromstring(get(url, (s, e)))
    if lats is None:
        lats, lons = g.latlons(); lons = np.where(lons > 180, lons - 360, lons)
    v = g.values; out[name] = {}
    for c, n in S['nearest'].items():
        j = np.unravel_index(np.argmin((lats - n['lat'])**2 + (lons - n['lon'])**2), lats.shape)
        out[name][c] = round(float(v[j]), 1)
k = S['leads'].index(h); sums = {c: round(sum(S['qpf_mm'][c][k-3:k+1]), 1) for c in S['qpf_mm']}
print('lead', h, 'requests', st['req'], 'bytes', st['bytes'])
print('site   core_sum4x6h  qmd_bare  p10  p50  p90')
for c in sums:
    print(f"{c:6s} {sums[c]:8.1f} {out['bare'][c]:9.1f} {out['p10'][c]:5.1f} {out['p50'][c]:5.1f} {out['p90'][c]:5.1f}")
