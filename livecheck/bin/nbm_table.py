"""Tabulate out/nbm_16z.json: OM/NOAA ratios by NBM file section (hourly <=48, 3-hourly 48-188, 6-hourly >188)."""
import json, sys
d = json.load(open(sys.argv[1]))
bands = [(0, 12), (12, 48), (44, 80), (80, 116), (116, 152), (152, 188), (188, 224), (224, 242)]
print(f"NBM run {d['run']}; nearest NBM points {d['points']}; {d['stats']}\n")
print('| site | ' + ' | '.join(f'{a}-{b} h' for a, b in bands) + ' |')
print('|' + '---|' * (len(bands) + 1))
pool = {}
for c in ['CLN', 'JHRV']:
    cells = []
    for a, b in bands:
        rs = [x for x in d['rows'] if x['site'] == c and x['a'] >= a and x['b'] <= b and x['om_in'] is not None]
        # don't mix 1 h and 6 h rows over the same hours: windows ending <=48 are 1 h, the 44-50 one is 6 h
        rs = [x for x in rs if not (x['b'] <= 48 and x['b'] - x['a'] == 6)]
        o, n = sum(x['om_in'] for x in rs), sum(x['noaa_in'] for x in rs)
        pool.setdefault((a, b), []).append((o, n))
        cells.append(f'{o:.2f} / {n:.2f}' + (f' = **{o / n:.2f}**' if n >= 0.04 else ''))
    print(f'| {c} | ' + ' | '.join(cells) + ' |')
print('\nValues are inches: Open-Meteo (as stored by fetch_nbm.py) / NOAA core-file APCP; ratio shown when NOAA >= 0.04 in.')
