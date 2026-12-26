#!/usr/bin/env python3
"""Four looks taken AFTER research/top_wind_winters.py was read (PLAN §50), so descriptions, not tests: python3 research/top_wind_after.py DIR STAKES (same files)
1. Is Copper's thermometer right? Each neighbor's air, brought to 12,030 ft at 3.6 F a thousand feet, less Copper's; and the page's cold at Copper graded again on the neighbors' air.
2. Does measured over raw HRRR differ by the time of day? The page's factors were learned on all hours.
3. The page's hold word against the measured one, word by word, with the page's factor, the one learned on the other winters, and the flat one proposed (NEW).
4. The proposed factor beside the station's usual, and the page's wind over the measured where the page says 30 mph or more, and under 10.
"""
import collections
import csv
import datetime as dt
import pathlib
import statistics as st
import sys

import top_wind_winters as t

NEW = {"0CO": 0.92, "CCU": 0.72, "CAABT": 0.97}
FEET = {"0CO": 12480, "CAABT": 12462, "CALVP": 11890, "CABTP": 11861}


def main(folder, stakes):
    rows, fc = t.stations(folder / "stations.csv.gz"), t.forecasts(folder / "hrrr_2am.csv.gz")
    with open(stakes, encoding="utf-8") as f:
        powder = {dt.date.fromisoformat(r["date"]) for r in csv.DictReader(f) if r["resort"] in t.RESORT.values()}
    seen, days, words = {s: t.hourly(x) for s, x in rows.items()}, sorted({k[0] for k in fc}), ("none", "possible", "likely")
    hour = lambda s, d, h: seen[s].get(dt.datetime.combine(d, dt.time(h), t.MT).astimezone(t.UTC))  # noqa: E731

    def there(s, d, h):
        x = hour(s, d, h)
        return None if not x or x["temp"] is None else x["temp"] + 3.6 * (FEET.get(s, 12030) - 12030) / 1000
    for s in FEET:
        for w in ("before Dec 2025", "since"):
            x = [there(s, d, h) - there("CCU", d, h) for d in days if (t.winter(d) < 2026) == (w != "since") for h in t.SKI if None not in (there(s, d, h), there("CCU", d, h))]
            print(f"1. {s} less Copper, {w}: {st.mean(x):+.1f} F over {len(x)} hours")
    got = t.mornings("CCU", rows["CCU"], fc)[0]
    for by in (t.aw.TOPS["copper"]["by"], 0.72):
        xs = []
        for d in (d for d in got if d in powder):
            two = [(t.sd.chill(x[3], round(x[1] * by)), t.sd.chill(round(st.mean(n)), round(x[4]))) for x in got[d]["h"] if (n := [v for s in FEET if (v := there(s, d, x[0])) is not None])]
            if len(two) >= t.ENOUGH:
                xs.append({"cold": round(st.median(a for a, _ in two)) - round(st.median(b for _, b in two))})
        print(f"   Copper's cold on the neighbors' air, factor {by}: {t.cold(xs)}, leans {st.mean(x['cold'] for x in xs):+.1f} F, {len(xs)} mornings")
    for s in t.HILLS:
        part = lambda hs: [(x["mph"], fc[d, h, s][0]) for d in days for h in hs if (x := hour(s, d, h)) and (d, h, s) in fc]  # noqa: E731
        print(f"2. {s}, measured over raw HRRR: " + ", ".join(f"{n} {sum(a for a, _ in x) / sum(b for _, b in x):.2f}" for n, x in (("3 to 8 am", part(range(3, 9))), ("9 to 3", part(t.SKI)), ("4 to 7 pm", part(range(16, 20))))))
        got = t.mornings(s, rows[s], fc)[0]
        ways = t.remedies(got)[0]
        for d, m in got.items():
            ways[d]["flat"] = [round(x[1] * NEW[s]) for x in m["h"]]
        for w in ("page", "factor", "flat"):
            n = collections.Counter((x["said"], x["was"]) for d in got if d in powder for x in [t.day(got[d], ways[d][w])])
            print(f"3. {s}, {w}: " + "; ".join(f"said {a}: " + ", ".join(f"{b} {n[a, b]}" for b in words) for a in words))
        mine, usual = [d for d in got if d in powder], t.usual(got)
        flat = [t.day(got[d], ways[d]["flat"]) for d in mine]
        off = sum(x["miss"] for x in flat)
        print(f"4. {s} at {NEW[s]}: misses by {off / sum(x['n'] for x in flat):.1f} mph, {off / sum(abs(usual[d] - x[4]) for d in mine for x in got[d]['h']):.2f} of the usual's miss; "
              f"cold misses by {t.cold(flat)[1]:.1f} F; holds: {t.holds(flat)}")
        for n, keep in (("30 or more", lambda v: v >= 30), ("under 10", lambda v: v < 10)):
            x = [(h[2], h[4]) for d in mine for h in got[d]["h"] if keep(h[2])]
            print(f"   the page's factor, where it says {n}: page over measured {sum(a for a, _ in x) / sum(b for _, b in x):.2f}, {len(x)} hours")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), sys.argv[2])
