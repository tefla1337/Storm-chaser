"""NBM: Open-Meteo hourly water as the live system stored it (flow branch runs/nbm/<stamp>.json,
fetched by pipeline/fetch_nbm.py) vs NOAA's own NBM core file APCP for the same cycle.
Usage: python3 -I nbm_check.py <runs_nbm json> YYYYMMDD HH OUT.json
Reads 1 h totals f001-f048 (hourly section) and 6 h totals ending f050..f248 (3-hourly and 6-hourly
file sections). Forecast vs forecast only."""
import datetime as dt, json, sys
sys.path.insert(0, '/home/claude/work/livecheck/bin')
import gribpt as G

src, day, cyc, out = sys.argv[1:5]
CODES = ['CLN', 'JHRV']
B = 'https://noaa-nbm-grib2-pds.s3.amazonaws.com'
run = dt.datetime.strptime(day + cyc, '%Y%m%d%H').replace(tzinfo=dt.timezone.utc)
om = json.load(open(src))
assert om['run'].startswith(run.strftime('%Y-%m-%dT%H')), om['run']


def om_sum(code, a, b):
    """Open-Meteo water (inches) over leads (a, b]; value at t covers the hour ending at t."""
    hw = om['sites'][code]['hourly_water']
    t0 = dt.datetime.fromisoformat(hw['t0'].replace('Z', '+00:00'))
    off = int((run - t0).total_seconds() // 3600)
    vals = hw['in'][off + a + 1: off + b + 1]
    if len(vals) < b - a or any(v is None for v in vals):
        return None
    return sum(vals)


rows = []
windows = [(h - 1, h) for h in range(1, 49)] + [(h - 6, h) for h in range(50, 249, 6)]
for a, b in windows:
    url = f'{B}/blend.{day}/{cyc}/core/blend.t{cyc}z.core.f{b:03d}.co.grib2'
    hit = G.find(url, rf':APCP:surface:{a}-{b} hour acc fcst:$')
    if not hit:
        print('no msg', a, b); continue
    v, g = G.read_msg(url, hit[0], hit[1], CODES, 'nbm')
    for c in CODES:
        rows.append({'site': c, 'a': a, 'b': b, 'noaa_in': v[c] / 25.4, 'om_in': om_sum(c, a, b)})
    print(a, b, {c: round(v[c] / 25.4, 3) for c in CODES}, {c: om_sum(c, a, b) for c in CODES}, flush=True)
json.dump({'run': run.isoformat(), 'points': G.points('nbm'), 'stats': G.STATS, 'rows': rows}, open(out, 'w'), indent=1)
print(G.STATS, G.points('nbm'))
