"""Weak sanity check only (no source data): ensemble median/mean water by lead band, per model, from the
saved Open-Meteo responses. A step-length factor error in one model would show as a ~3x offset vs the others."""
import json, re, statistics as st, sys
bands = [(12, 108), (108, 180), (180, 252), (252, 384)]
models = ['ecmwf_ifs025_ensemble', 'ecmwf_aifs025_ensemble', 'ncep_gefs05', 'ncep_aigefs025', 'google_weathernext2_ensemble']
print('| site | model | n | ' + ' | '.join(f'{a}-{b} h mean (median) mm' for a, b in bands) + ' |')
print('|' + '---|' * (3 + len(bands)))
for code in ['CLN', 'JHRV']:
    h = json.load(open(f'data/om/{code}.json'))['hourly']
    for m in models:
        keys = [k for k in h if re.fullmatch(rf'precipitation(_member\d+)?_{m}', k)]
        cells = []
        for a, b in bands:
            tots = []
            for k in keys:
                v = h[k][a - 11:b - 11]   # index i = hour ending at lead 12 + i (00z Dec 16 for the 12z run), so this is (a, b]
                if len(v) == b - a and all(x is not None for x in v):
                    tots.append(sum(v))
            cells.append(f'{st.mean(tots):.1f} ({st.median(tots):.1f})' if tots else '–')
        print(f'| {code} | {m} | {len(keys)} | ' + ' | '.join(cells) + ' |')
