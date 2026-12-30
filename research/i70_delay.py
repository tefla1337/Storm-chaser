#!/usr/bin/env python3
"""How long will I-70 take? (PLAN.md section 88)

  python3 research/i70_delay.py read TIMES_DIR SNOW_DIR
TIMES_DIR: denverdavis.com's half-hour drive times, one JSON a week (used with the owner's yes; keep them out of this repo, and ask for them slowly).
SNOW_DIR:  NBM 00z hourly snow by day, {"hours": {lead: {"golden"|"idaho"|"tunnel": inches}}}, made with shortrange_save.nbm_hours().
"""
import collections
import datetime as dt
import json
import math
import pathlib
import random
import statistics as st
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import i70_crowds as crowds  # noqa: E402

MT, SLOW = ZoneInfo("America/Denver"), 75
SLOTS = {"w": [h / 2 for h in range(10, 23)], "e": [h / 2 for h in range(22, 41)]}
LEADS = {"w": range(9, 17), "e": range(16, 25)}                          # hours ending, 00z run: 1-9 am and 8 am-5 pm mountain standard time
CLASSES = ("little", "some", "a lot")


def season(d):
    return d.year if d.month < 7 else d.year + 1


def times(root):
    """{(date, way): {slot: minutes or None}}"""
    out = collections.defaultdict(dict)
    for f in sorted(root.glob("20*.json")):
        x = json.loads(f.read_text())
        if x["bucket_seconds"] != 1800:
            sys.exit(f"{f}: buckets of {x['bucket_seconds']} s")
        for t, w, e in zip(x["t"], x["w"], x["e"]):
            when = dt.datetime.fromtimestamp(t, MT)
            for way, v in (("w", w), ("e", e)):
                out[when.date(), way][when.hour + when.minute / 60] = v
    return {k: v for k, v in out.items() if crowds.in_season(k[0])}


def snow(root):
    """{(date, way): inches}; a day missing an hour has none."""
    out = {}
    for f in root.glob("*.json"):
        hours = json.loads(f.read_text())["hours"]
        for way, leads in LEADS.items():
            if all(str(i) in hours for i in leads):
                out[dt.date.fromisoformat(f.stem), way] = sum((hours[str(i)]["idaho"] + hours[str(i)]["tunnel"]) / 2 for i in leads)
    return out


def level(inches):
    return CLASSES[(inches >= 0.5) + (inches >= 2)]


def busy(d):
    return crowds.kind(d) != "Mon-Thu"


def logit(p):
    p = min(max(p, 0.01), 0.99)
    return math.log(p / (1 - p))


class Forecast:
    def __init__(self, days, inches, way):
        self.by = collections.defaultdict(lambda: [0, 0])
        for d, v in days:
            for s in SLOTS[way]:
                if v.get(s) is None:
                    continue
                x = v[s] >= SLOW
                keys = [("wd", crowds.plain_kind(d), s), ("kind", crowds.kind(d), s)]
                if (d, way) in inches:
                    for near in (s - 0.5, s, s + 0.5):
                        keys += [("all", busy(d), near), ("snow", busy(d), level(inches[d, way]), near)]
                for k in keys:
                    self.by[k][0] += x
                    self.by[k][1] += 1

    def weekday(self, d, s, _=None):
        a, n = self.by["wd", crowds.plain_kind(d), s]
        return a / n if n else 0

    def kind(self, d, s, _=None):
        a, n = self.by["kind", crowds.kind(d), s]
        return (a + 5 * self.weekday(d, s)) / (n + 5)

    def snowy(self, d, s, inches):
        p = self.kind(d, s)
        if inches is None:
            return p
        (a, n), (b, m) = self.by["all", busy(d), s], self.by["snow", busy(d), level(inches), s]
        if not m:
            return p
        days = m / 3                                                      # three half hours a day
        move = (logit((b + 0.5) / (m + 1)) - logit((a + 0.5) / (n + 1))) * days / (days + 10)
        return 1 / (1 + math.exp(-logit(p) - move))


def plan(chance, way):
    slots = [s for s in SLOTS[way] if (5.5 <= s <= 8 if way == "w" else 13.5 <= s <= 19.5)]
    ok = [s for s in slots if chance(s) < 0.2]
    return (max(ok) if ok else 5.5) if way == "w" else (min(ok) if ok else 19.5)


def main():
    t, inches = times(pathlib.Path(sys.argv[2])), snow(pathlib.Path(sys.argv[3]))
    winters = sorted({season(d) for d, _ in t if season(d) <= 2026})
    rows, plans = [], collections.defaultdict(list)
    names = ("weekday", "kind", "snowy")
    for way in "we":
        days = [(d, v) for (d, b), v in t.items() if b == way and season(d) in winters]
        for w in winters:
            f = Forecast([(d, v) for d, v in days if season(d) != w], inches, way)
            for d, v in days:
                if season(d) != w or not busy(d):
                    continue
                q = inches.get((d, way))
                for s in SLOTS[way]:
                    if v.get(s) is not None:
                        rows.append((way, w, d, s, v[s], [getattr(f, n)(d, s, q) for n in names]))
                picks = [("6:00 / 1:30", 6 if way == "w" else 13.5)] + [(n, plan(lambda s, n=n: getattr(f, n)(d, s, q), way)) for n in names]
                if all(v.get(slot) is not None for _, slot in picks):         # the same days for every plan
                    for name, slot in picks:
                        plans[way, crowds.kind(d), name].append((slot, v[slot]))
                        plans[way, "all", name].append((slot, v[slot]))
    every = [(d, way, s, v.get(s)) for (d, way), v in t.items() if season(d) in winters and busy(d) for s in SLOTS[way]]
    print(f"winters {winters}; half hours scored {len(rows)}, without a reading {sum(x[3] is None for x in every)}; days with a snow forecast {len({d for d, _ in inches})}")

    for c in CLASSES:
        x = [v is None for d, way, s, v in every if (d, way) in inches and level(inches[d, way]) == c]
        print(f"    snow forecast {c}: {st.mean(x):.1%} of {len(x)} half hours without a reading")

    def miss(rr, i):
        return st.mean((r[5][i] - (r[4] >= SLOW)) ** 2 for r in rr)
    weeks = collections.defaultdict(list)
    for r in rows:
        weeks[r[2].isocalendar()[:2]].append(r)
    sums = {k: [sum((r[5][i] - (r[4] >= SLOW)) ** 2 for r in rr) for i in range(3)] for k, rr in weeks.items()}
    rng, keys = random.Random(88), list(sums)
    draws = [[sum(sums[k][i] for k in pick) for i in range(3)] for pick in (rng.choices(keys, k=len(keys)) for _ in range(2000))]
    for label, a, b in (("A. kind against weekday", 0, 1), ("B. snow against kind", 1, 2), ("B. snow against weekday", 0, 2)):
        gain = 1 - miss(rows, b) / miss(rows, a)
        sure = st.mean(x[b] < x[a] for x in draws)
        won = {w: 1 - miss([r for r in rows if r[1] == w], b) / miss([r for r in rows if r[1] == w], a) for w in winters}
        print(f"{label}: miss {miss(rows, a):.4f} to {miss(rows, b):.4f}, {gain:+.1%}; smaller in {sure:.1%} of redraws; by winter "
              + ", ".join(f"{w} {g:+.1%}" for w, g in won.items()) + "; up {:+.1%}, home {:+.1%}".format(*(1 - miss([r for r in rows if r[0] == x], b) / miss([r for r in rows if r[0] == x], a) for x in "we")))
        for g, ok in (("holidays", lambda k: "holiday" in k), ("long weekends", lambda k: "long" in k), ("ordinary", lambda k: " " not in k)):
            rr = [r for r in rows if ok(crowds.kind(r[2]))]
            print(f"    {g:14} {miss(rr, a):.4f} to {miss(rr, b):.4f} ({len({r[2] for r in rr})} days)")
        for c in CLASSES:
            rr = [r for r in rows if (r[2], r[0]) in inches and level(inches[r[2], r[0]]) == c]
            print(f"    {c:14} {miss(rr, a):.4f} to {miss(rr, b):.4f} ({len({r[2] for r in rr})} days); slow {st.mean(r[4] >= SLOW for r in rr):.0%}")
    print("C. words")
    for (i, n), way in ((x, y) for x in enumerate(names) for y in "we"):
        for lo, hi, word in ((0, .1, "clear"), (.1, .3, ""), (.3, .5, ""), (.5, 1.01, "likely slow")):
            rr = [r for r in rows if r[0] == way and lo <= r[5][i] < hi]
            if rr:
                print(f"    {way} {n:8} {lo:.0%}-{hi:.0%} {word:12} {len(rr):5} half hours, {len({r[2] for r in rr}):3} days, slow {st.mean(r[4] >= SLOW for r in rr):.0%}")
    print("D. plans: average start, average minutes, share slow")
    for (way, k, n), x in sorted(plans.items()):
        print(f"    {way} {k:16} {n:12} {len(x):3} days  {st.mean(a for a, _ in x):5.2f}  {st.mean(b for _, b in x):5.1f}  {st.mean(b >= SLOW for _, b in x):.0%}")
    print("Every kind of day, all winters: typical minutes, and the 9-in-10 minutes")
    for way in "we":
        for k in sorted({crowds.kind(d) for d, _ in t}):
            vs = [v for (d, b), v in t.items() if b == way and season(d) in winters and crowds.kind(d) == k]
            cells = []
            for s in SLOTS[way][::2]:
                x = sorted(v[s] for v in vs if v.get(s) is not None)
                cells.append(f"{int(s)}:{st.median(x):.0f}/{x[min(len(x) - 1, int(.9 * len(x)))]:.0f}")
            print(f"    {way} {k:16} {len(vs):3}  " + "  ".join(cells))
    print("By weekday, all winters, holidays in: typical minutes, 9-in-10 minutes, share slow (the mockup's numbers)")
    for way in "we":
        for k in ("Mon-Thu", "Fri", "Sat", "Sun"):
            vs = [v for (d, b), v in t.items() if b == way and season(d) in winters and crowds.plain_kind(d) == k]
            cells = []
            for s in SLOTS[way]:
                x = sorted(v[s] for v in vs if v.get(s) is not None)
                cells.append(f"{s:g}:{st.median(x):.0f}/{x[min(len(x) - 1, int(.9 * len(x)))]:.0f}/{st.mean(a >= SLOW for a in x):.0%}")
            print(f"    {way} {k:8} {len(vs):3}  " + " ".join(cells))
    print("Past last Sundays of the holidays")
    for (d, way), v in sorted(t.items(), key=lambda x: (x[0][1], x[0][0])):
        if d == crowds.last_sunday(d.year) or (d.month == 1 and d.day in (1, 2, 3) and d.weekday() == 6):
            print(f"    {d} {way} snow {inches.get((d, way), float('nan')):.1f}\"  " + " ".join(f"{int(s)}:{'-' if v.get(s) is None else round(v[s])}" for s in SLOTS[way][::2]))
    print("Sunday, Jan 3 2027: chance of slow, by snow, from all five winters")
    for way in "we":
        f = Forecast([(d, v) for (d, b), v in t.items() if b == way and season(d) in winters], inches, way)
        for name, q in (("little", 0), ("some", 1), ("a lot", 3)):
            print(f"    {way} {name:7}" + " ".join(f"{s:g}:{f.snowy(dt.date(2027, 1, 3), s, q):.0%}" for s in SLOTS[way]))


if __name__ == "__main__":
    main()
