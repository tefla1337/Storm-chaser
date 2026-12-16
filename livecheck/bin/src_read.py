"""Read a model's own precipitation for one run at CLN and JHRV, per member and native step.
Usage: python3 -I src_read.py gefs|ifs|aifs YYYYMMDD HH OUT.json [first_lead last_lead]
  gefs: NOAA GEFS 0.5 deg pgrb2a APCP (3 h to 240 h, 6 h beyond; buckets reset every 6 h)
  ifs : ECMWF open data IFS ENS 0.25 deg tp (accumulated from 0; 3 h to 144 h, 6 h beyond)
  aifs: ECMWF open data AIFS ENS 0.25 deg tp (6 h)
Writes {member: [[a, b, mm at nearest grid point per site], ...]} with (a, b] native steps."""
import json, sys
sys.path.insert(0, '/home/claude/work/livecheck/bin')
import gribpt as G

model, day, cyc, out = sys.argv[1:5]
lo, hi = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (96, 264)
CODES = ['CLN', 'JHRV']
res = {'model': model, 'run': f'{day}{cyc}', 'steps': {}}

if model == 'gefs':
    B = 'https://noaa-gefs-pds.s3.amazonaws.com'
    leads = [h for h in range(lo, hi + 1, 3) if h <= 240 or h % 6 == 0]
    for m in ['c00', 'p01', 'p02', 'p03', 'p04']:
        steps, prev6 = [], None
        for h in leads:
            url = f'{B}/gefs.{day}/{cyc}/atmos/pgrb2ap5/ge{m}.t{cyc}z.pgrb2a.0p50.f{h:03d}'
            hit = G.find(url, r':APCP:surface:(\d+)-(\d+) hour acc fcst:')
            a, b = map(int, hit[2].split(':APCP:surface:')[1].split(' ')[0].split('-'))
            v, _ = G.read_msg(url, hit[0], hit[1], CODES, 'gefs')
            if b - a == 3 and b % 6 == 3:          # first half of a 6 h bucket
                prev6 = (a, b, v); steps.append([a, b, v])
            elif b - a == 6 and prev6 and prev6[0] == a and h <= 240:   # second half = 6 h minus first 3 h
                steps.append([a + 3, b, {c: v[c] - prev6[2][c] for c in CODES}]); prev6 = None
            else:
                steps.append([a, b, v])
        res['steps'][m] = steps
        print(m, len(steps), G.STATS, flush=True)
else:
    B = 'https://data.ecmwf.int/forecasts'  # same layout as the ecmwf-forecasts bucket, which answered 503 SlowDown on Dec 15
    if model == 'ifs':
        stepsl = [h for h in range(lo - (lo % 6), hi + 1, 3) if h <= 144 or h % 6 == 0]
        files = lambda h: [(f'{B}/{day}/{cyc}z/ifs/0p25/enfo/{day}{cyc}0000-{h}h-enfo-ef', None)]
    else:
        stepsl = list(range(lo - (lo % 6), hi + 1, 6))
        files = lambda h: [(f'{B}/{day}/{cyc}z/aifs-ens/0p25/enfo/{day}{cyc}0000-{h}h-enfo-cf', 'cf'),
                           (f'{B}/{day}/{cyc}z/aifs-ens/0p25/enfo/{day}{cyc}0000-{h}h-enfo-pf', 'pf')]
    # IFS ENS open data carries no control for tp (only pf 1-50, checked Dec 15 12z); AIFS has cf + pf
    mems = ['1', '2', '3', '4', '5'] if model == 'ifs' else ['0', '1', '2', '3', '4']
    acc = {m: [] for m in mems}
    for h in stepsl:
        for base, kind in files(h):
            idx = [json.loads(l) for l in G.get(base + '.index').decode().splitlines() if '"tp"' in l]
            for r in idx:
                if r['param'] != 'tp':
                    continue
                m = r.get('number', '0') if r['type'] == 'pf' else '0'
                if m not in mems:
                    continue
                s = r['_offset']; e = s + r['_length'] - 1
                v, g = G.read_msg(base + '.grib2', s, e, CODES, model)
                f = 1000.0 if g.units == 'm' else 1.0    # IFS ENS tp is in m; AIFS ENS tp is in kg m-2 (= mm)
                res.setdefault('units', g.units)
                acc[m].append((h, {c: v[c] * f for c in CODES}))   # mm, accumulated from 0
        print(h, G.STATS, flush=True)
    for m in mems:
        a = sorted(acc[m], key=lambda x: x[0])
        res['steps'][m] = [[a[i - 1][0], a[i][0], {c: a[i][1][c] - a[i - 1][1][c] for c in CODES}]
                           for i in range(1, len(a))]
res['points'] = G.points(model if model != 'gefs' else 'gefs')
res['stats'] = G.STATS
json.dump(res, open(out, 'w'), indent=1)
print(res['points'], G.STATS)
