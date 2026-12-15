#!/usr/bin/env python3
"""Check each raw/MM-DD.csv against the row count and column sums computed in the page.
File format: comment lines '#date=MM-DD', '#rows=N', '#sum_bowl=X', '#sum_raymer=X', '#sum_midmtn=X',
'#sum_base=X', then 'year,bowl,raymer,midmtn,base' and one row per listed year (NA where the page shows N/A)."""
import sys, glob, os
bad = 0
for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'raw', '*.csv'))):
    meta, rows = {}, []
    for line in open(f):
        line = line.strip()
        if not line: continue
        if line.startswith('#'):
            k, _, v = line[1:].partition('='); meta[k] = v; continue
        if line.startswith('year'): continue
        rows.append(line.split(','))
    cols = ['bowl', 'raymer', 'midmtn', 'base']
    msgs = []
    if any(len(r) != 5 for r in rows): msgs.append('row width')
    if str(len(rows)) != meta.get('rows'): msgs.append(f"rows {len(rows)} vs page {meta.get('rows')}")
    years = [r[0] for r in rows]
    if len(set(years)) != len(years): msgs.append('duplicate year')
    for i, c in enumerate(cols, 1):
        try:
            s = sum(float(r[i]) for r in rows if len(r) == 5 and r[i] not in ('NA', ''))
            if abs(s - float(meta.get('sum_' + c, 'nan'))) > 0.051: msgs.append(f"{c} sum {s:.1f} vs page {meta.get('sum_'+c)}")
        except ValueError as e: msgs.append(f'{c}: {e}')
    if msgs: bad += 1
    print(os.path.basename(f), 'OK' if not msgs else 'FAIL: ' + '; '.join(msgs))
sys.exit(1 if bad else 0)
