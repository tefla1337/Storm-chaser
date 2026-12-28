"""How often Alta gets a storm this size, winter by winter, for v2. From Alta's own daily record (branch climo, data/alta_collins_daily.csv:
4 am to 4 am, dated by the day it fell). Run: python3 v2/make/alta_storms.py alta_collins_daily.csv > v2/alta.json

A storm is the best DAYS days in a row with nothing bigger within APART days either side, the rule of research/chase_bar.py (offers), so one long
storm isn't counted twice. December to April only: November's record is
patchy. Winters with more than a dozen days missing are left out, which leaves 2019-20 on. ratio: inches of snow to one of water over those days.
Of 24 inches and more this finds 4 to 7 a winter, 5.3 on average; the reviewed count in research/backtest.md, "When is a storm good enough to spend
a chase on?", has 4 to 8 and 5.4."""
import csv
import json
import sys
from collections import defaultdict
from datetime import date, timedelta

DAYS, MIN, APART = 4, 12, 2 * 4 - 2
snow, water = {}, {}
for r in csv.DictReader(open(sys.argv[1])):
    d = date.fromisoformat(r["date"])
    snow[d], water[d] = float(r["new_snow"] or 0), float(r["new_water"] or 0)

out = defaultdict(list)
for season in range(2004, max(d.year for d in snow) + 1):
    first, last = date(season, 12, 1), date(season + 1, 4, 30)
    days = [first + timedelta(i) for i in range((last - first).days + 1)]
    have = sum(d in snow for d in days)
    if have < 140:
        continue
    sums = sorted(((sum(snow.get(d + timedelta(k), 0) for k in range(DAYS)), d) for d in days[: -DAYS + 1]), key=lambda x: (-x[0], x[1]))
    kept = []
    for total, d in sums:
        # its own storm only if no four days within APART days of it brought more (or as much, and were taken first)
        if total < MIN or any(abs((d - e).days) <= APART and (t > total or e in kept) for t, e in sums if t >= total and e != d):
            continue
        kept.append(d)
        span = [d + timedelta(k) for k in range(DAYS)]
        w = sum(water.get(x, 0) for x in span)
        out[f"{season}-{(season + 1) % 100:02d}"].append({"from": d.isoformat(), "in": total, "ratio": round(total / w, 1) if w else None})
    out[f"{season}-{(season + 1) % 100:02d}"].append({"total": sum(snow.get(d, 0) for d in days), "days": have})
print(json.dumps(out, separators=(",", ":")))
