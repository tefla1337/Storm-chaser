"""Open-Meteo hourly ensemble precipitation (raw /v1/ensemble response, as fetch_flow.py requests it)
vs the model's own output read by src_read.py. Usage:
  python3 -I compare.py <om CLN.json> <om JHRV.json> <src.json> <om model suffix> <member map> <bands>
member map: om:src pairs, e.g. 0:c00,1:p01  (om 0 = the control key without _memberNN)
bands: a-b,a-b,... in lead hours (a, b]. Prints per-step and per-band tables (markdown)."""
import datetime as dt, json, re, sys

omf = {'CLN': sys.argv[1], 'JHRV': sys.argv[2]}
src = json.load(open(sys.argv[3]))
suffix = sys.argv[4]
mmap = [p.split(':') for p in sys.argv[5].split(',')]
bands = [tuple(map(int, b.split('-'))) for b in sys.argv[6].split(',')]
run = dt.datetime.strptime(src['run'], '%Y%m%d%H').replace(tzinfo=dt.timezone.utc)


def om_series(path, m):
    d = json.load(open(path))
    h = d['hourly']
    key = f'precipitation_{suffix}' if m == '0' else f'precipitation_member{int(m):02d}_{suffix}'
    if key not in h:  # single-model request: no suffix
        key = 'precipitation' if m == '0' else f'precipitation_member{int(m):02d}'
    t = [dt.datetime.fromisoformat(x).replace(tzinfo=dt.timezone.utc) for x in h['time']]
    return {int((ti - run).total_seconds() // 3600): v for ti, v in zip(t, h[key])}


def om_sum(s, a, b):
    vals = [s.get(L) for L in range(a + 1, b + 1)]
    return None if any(v is None for v in vals) else sum(vals)


def src_sum(steps, code, a, b):
    tot, cov = 0.0, 0
    for x, y, v in steps:
        if x >= a and y <= b:
            tot += v[code]; cov += y - x
    return tot if cov == b - a else None


def r(x):
    return '–' if x is None else f'{x:.2f}'


print(f'## {src["model"]} run {src["run"]}: Open-Meteo `{suffix}` vs source\n')
print('### Band totals (mm) and ratio OM/source (ratio shown when source >= 1 mm)\n')
hdr = '| site | member (OM/src) | ' + ' | '.join(f'{a}-{b} h' for a, b in bands) + ' |'
print(hdr); print('|' + '---|' * (2 + len(bands)))
summary = []
for code in ['CLN', 'JHRV']:
    for om_m, src_m in mmap:
        s = om_series(omf[code], om_m)
        cells = []
        for a, b in bands:
            o, n = om_sum(s, a, b), src_sum(src['steps'][src_m], code, a, b)
            rat = o / n if (o is not None and n and n >= 1.0) else None
            summary.append((code, src_m, a, b, o, n, rat))
            cells.append(f'{r(o)} / {r(n)}' + (f' = **{rat:.2f}**' if rat is not None else ''))
        print(f'| {code} | {om_m}/{src_m} | ' + ' | '.join(cells) + ' |')
print()
# pooled ratio per band (all members, both sites, where source >= 1 mm)
print('Pooled over members and sites (sum OM / sum source, cells with source >= 1 mm):\n')
print('| band | n cells | OM mm | source mm | ratio |'); print('|---|---|---|---|---|')
for a, b in bands:
    xs = [(o, n) for c, m, x, y, o, n, rt in summary if (x, y) == (a, b) and rt is not None]
    if xs:
        so, sn = sum(o for o, _ in xs), sum(n for _, n in xs)
        print(f'| {a}-{b} h | {len(xs)} | {so:.1f} | {sn:.1f} | **{so / sn:.2f}** |')
    else:
        print(f'| {a}-{b} h | 0 | – | – | – |')
print()
# hourly shape inside native steps (does OM spread a step evenly over its hours?)
code, (om_m, src_m) = 'JHRV', mmap[0]
s = om_series(omf[code], om_m)
print(f'Hourly values inside native steps, {code} member {om_m}/{src_m} (first wet steps per section):\n')
shown = {}
for x, y, v in src['steps'][src_m]:
    sec = y - x
    if v[code] >= 1.0 and shown.get(sec, 0) < 2:
        shown[sec] = shown.get(sec, 0) + 1
        print(f'- step {x}-{y} h: source {v[code]:.2f} mm; OM hours ' +
              ' '.join(r(s.get(L)) for L in range(x + 1, y + 1)))
