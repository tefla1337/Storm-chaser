#!/usr/bin/env python3
"""Is HRRR's wind on top right for the storm maps, on past storms? Rules: research/PLAN.md §53; the result: research/backtest.md.

  python3 research/top_wind_winters.py fetch DIR      0CO, CCU and CAABT: DIR/stations.csv.gz
  python3 research/storm_map_wind.py fetch DIR        STORM, CAALP and CAHPK from the avalanche center: DIR/stations3.csv.gz, a few minutes, about 200 MB read
  python3 research/hrrr_storm_pull.py DIR             the forecasts: DIR/hrrr_00z.csv.gz
  python3 research/storm_map_wind.py read DIR
  python3 research/storm_map_wind.py fresh DIR        southwest wind on November and April days (hrrr_storm_pull.py DIR --fresh first); also fetches their readings
  python3 research/storm_map_wind.py after DIR        looks taken after the reading
"""
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import math
import pathlib
import statistics as st
import sys

import top_wind_winters as w
from top_wind_winters import MT, redraws, size, spells, weeks, winter

# mountain: its station, and the station's own HRRR cell where the page reads another
HILLS = {"winterpark": ("0CO", None), "copper": ("CCU", None), "abasin": ("CAABT", None), "steamboat": ("STORM", "STORM"), "snowmass": ("CAALP", "CAALP"), "highlands": ("CAHPK", "CAHPK")}
# the page's speed factor and trust words (speed, side) when this was read, Dec 26 2026; app_wind.py has moved on since
WAS = {"winterpark": (0.92, "good", "good"), "copper": (0.81, "fair", "good"), "abasin": (1.16, "rough", "fair"), "steamboat": (0.70, "good", "fair"),
       "snowmass": (0.45, "good", "good"), "highlands": (0.78, "rough", "rough"),
       "alta": (0.92, "rough", "good"), "snowbird": (1.06, "good", "good"), "jackson": (0.91, "rough", "good")}          # these three: storm_map_west.py
LIFT = range(10, 17)                                  # the stamps of the hours that start 9 am to 3 pm


def fetch(out):
    """DIR/stations3.csv.gz, as top_wind_winters.fetch() writes it."""
    def job(j):
        s, a, b = j
        v = lambda r, k: (r.get(k) or {}).get("value")  # noqa: E731
        return [(s, r["measured_at"][:16] + "Z", v(r, "wind_speed_avg"), v(r, "wind_speed_gust"), v(r, "wind_dir_avg"), v(r, "air_temp"))
                for r in json.loads(w.get(w.CAIC.format(s=s, a=a, b=b).replace("T12:00:00Z", "T00:00:00Z")))]
    jobs = []
    for s in ("STORM", "CAALP", "CAHPK"):
        for y in w.WINTERS:
            a, end = dt.date(y - 1, 12, 1), dt.date(y, 4, 2)
            while a < end:
                b = min(a + dt.timedelta(days=5 if s == "STORM" else 15), end)
                jobs.append((s, a, b))
                a = b
    with cf.ThreadPoolExecutor(4) as pool:
        rows = [r for x in pool.map(job, jobs) for r in x]
    with gzip.open(out / "stations3.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("station", "time_utc", "mph", "gust", "dir", "temp_f")] + sorted({r[:2]: r for r in rows}.values(), key=lambda r: r[:2]))


def forecasts(path):
    """{point: {ski day: {hour: (raw mph, direction, snow)}}}, hours to 4 pm that day."""
    out = {}
    with gzip.open(path, "rt") as f:
        for r in csv.DictReader(f):
            day, t = dt.date.fromisoformat(r["run_utc"][:10]), dt.datetime.fromisoformat(r["valid_utc"].replace("Z", "+00:00"))
            if t.astimezone(MT) <= dt.datetime.combine(day, dt.time(16), MT):
                out.setdefault(r["point"], {}).setdefault(day, {})[t] = float(r["mph"]), float(r["dir"]), round(float(r["snow_in"]), 2)
    return out


def days(k, hours, fc, cell=None):
    """({storm day: [hour]}, {any day: [hour]} for lift hours, [storm days lost]). An hour: its raw wind and direction, snow, measured wind and direction, and whether it is a lift hour."""
    wind, snow = fc[cell or (k + "-wind" if k + "-wind" in fc else k + "-top")], fc[k + "-top"]
    storm, lift, lost = {}, {}, []
    for d in sorted(wind.keys() & snow.keys()):
        if len(wind[d]) < 19:                         # a day has 22 or 23 hours to 4 pm
            continue
        got = [{"raw": a, "way": b, "snow": snow[d][t][2], "mph": hours[t]["mph"], "side": hours[t]["dir"], "lift": t.astimezone(MT).hour in LIFT}
               for t, (a, b, _) in sorted(wind[d].items()) if t in hours and t in snow[d]]
        if sum(x["lift"] for x in got) >= 5:
            lift[d] = [x for x in got if x["lift"]]
        if sum(x[2] for x in snow[d].values()) >= 1:
            wet, have = sum(x[2] >= 0.02 for x in snow[d].values()), [x for x in got if x["snow"] >= 0.02]
            if len(have) >= max(5, wet / 2):
                storm[d] = have
            elif wet >= 5:
                lost.append(d)
    return storm, lift, lost


def factor(xs):
    return sum(x["mph"] for x in xs) / sum(x["raw"] for x in xs)


def learn(storm, lift, by):
    """{way: {winter: (the factor for lift hours, for the rest)}}, each learned on the other winters."""
    out = {"page": {}, "storm": {}, "two": {}}
    for y in {winter(d) for d in [*storm, *lift]}:
        s = [x for d, xs in storm.items() if winter(d) != y for x in xs]
        a = [x for d, xs in lift.items() if winter(d) != y for x in xs]
        out["page"][y], out["storm"][y], out["two"][y] = (by, by), (factor(s),) * 2, (factor(a), factor([x for x in s if not x["lift"]]))
    return out


def put(xs, k):
    return [round(x["raw"] * k[not x["lift"]]) for x in xs]


def miss(xs, k):
    return sum(abs(a - x["mph"]) for a, x in zip(put(xs, k), xs)), len(xs)


def off(days_, k, ds):
    x = [miss(days_[d], k[winter(d)]) for d in ds]
    return sum(a for a, _ in x) / sum(b for _, b in x)


def word(mph):
    return 0 if mph < 12 else 1 if mph < 25 else 2


def says(xs, mph):
    """The page's word for a storm: its snow-weighted mean, and windy at least when half the snow comes at 12 mph or more."""
    return max(word(mean(xs, mph)), int(sum(x["snow"] for x, m in zip(xs, mph) if m >= 12) >= 0.5 * sum(x["snow"] for x in xs)))


def mean(xs, mph):
    return sum(x["snow"] * m for x, m in zip(xs, mph)) / sum(x["snow"] for x in xs)


def turn(a, b):
    return abs((a - b + 180) % 360 - 180)


def toward(xs):
    """The direction of [(degrees, weight)], None when they cancel out."""
    e, n = sum(q * math.sin(math.radians(a)) for a, q in xs), sum(q * math.cos(math.radians(a)) for a, q in xs)
    return math.degrees(math.atan2(e, n)) % 360 if math.hypot(e, n) > 1e-9 else None


def right(xs):
    """(hours with HRRR's side right, hours that count)"""
    use = [x for x in xs if x["mph"] >= 10 and x["side"] is not None]
    return sum(turn(x["way"], x["side"]) <= 45 for x in use), len(use)


def rate(by_day, ds):
    a, b = map(sum, zip(*(by_day[d] for d in ds)))
    return a / b if b else 0


def helps(storm, lift, new, old, groups):
    """[why not], empty when it helps."""
    ds, no = list(storm), []
    if off(storm, new, ds) > 0.9 * off(storm, old, ds):
        no.append("under 10%")
    if (p := sum(x < 0 for x in redraws(groups, lambda g: off(storm, new, g) - off(storm, old, g))) / 1000) < 0.9:
        no.append(f"better in {p:.0%} of redraws")
    ws = [y for y in w.WINTERS if sum(winter(d) == y for d in ds) >= 5]
    won = sum(off(storm, new, x) < off(storm, old, x) for y in ws for x in [[d for d in ds if winter(d) == y]])
    if len(ws) < 4 or won < (3 if len(ws) == 4 else 4):
        no.append(f"better in {won} of {len(ws)} winters")
    if words(storm, new)[0] < words(storm, old)[0]:
        no.append("fewer days' words right")
    if off(lift, new, lift) > off(lift, old, lift):
        no.append("worse on lift hours")
    return no


def words(storm, k):
    """(days with the right word, two steps off, {(said, was): days}, share of the snow on the right side of 12 mph)"""
    table, ok, all_ = {}, 0, 0
    for d, xs in storm.items():
        said = put(xs, k[winter(d)])
        key = says(xs, said), says(xs, [x["mph"] for x in xs])
        table[key] = table.get(key, 0) + 1
        ok += sum(x["snow"] for x, a in zip(xs, said) if (a >= 12) == (x["mph"] >= 12))
        all_ += sum(x["snow"] for x in xs)
    return sum(n for (a, b), n in table.items() if a == b), table.get((0, 2), 0) + table.get((2, 0), 0), table, ok / all_


def trust(verdict, rate=None):
    """The page's trust word, None to leave it as it is. verdict: (size, skill), or direction's with its rate."""
    if rate is not None:
        return None if verdict == "Too few" else "rough" if rate < 0.65 else "good" if verdict == "Holds" else "fair" if verdict == "Fails" else None
    return "rough" if verdict[1].startswith("Doesn't") else {"About right": "good", "Not settled": None}.get(verdict[0], "fair")


def speed(storm, k, groups):
    """(size, skill, what to print) of these factors on storm hours."""
    month, ds = {}, list(storm)
    for d, xs in storm.items():
        month.setdefault((winter(d), d.month), []).extend(x["mph"] for x in xs)
    usual = {d: st.mean(v for (y, m), vs in month.items() if m == d.month and y != winter(d) for v in vs) for d in ds}
    said, true = {d: sum(put(storm[d], k[winter(d)])) for d in ds}, {d: sum(x["mph"] for x in storm[d]) for d in ds}
    wrong, flat = {d: miss(storm[d], k[winter(d)])[0] for d in ds}, {d: sum(abs(usual[d] - x["mph"]) for x in storm[d]) for d in ds}
    part = lambda a, b: lambda g: sum(a[d] for d in g) / sum(b[d] for d in g)  # noqa: E731
    r, ratio, skill = redraws(groups, part(said, true)), part(said, true)(ds), part(wrong, flat)(ds)
    beats = "Beats the usual" if skill <= 0.9 and sum(x < 1 for x in redraws(groups, part(wrong, flat))) >= 900 else "Doesn't beat the usual"
    return size(r), beats, f"size {ratio:.2f} ({r[50]:.2f} to {r[949]:.2f}) {size(r)}; miss {off(storm, k, ds):.2f} mph, {skill:.2f} of the usual's: {beats}"


def judge(k, storm, lift, own, show):
    """The verdicts of one mountain. own: days() read at the station's own cell, or None."""
    ds, groups = list(storm), spells(storm)
    if len(ds) < 40 or len(groups) < 25:
        show(f"  Too few: {len(ds)} storm days, {len(groups)} spells")
        return ("Too few",)
    ways = learn(storm, lift, WAS[k][0])
    page, hrs = ways["page"], [x for xs in storm.values() for x in xs]
    out, state, good = [], {}, {}
    show(f"  {len(ds)} storm days, {len(groups)} spells, {len(hrs)} storm hours ({sum(x['lift'] for x in hrs)} of them lift hours); {len(lift)} days of lift hours; measured {st.mean(x['mph'] for x in hrs):.1f} mph")
    for y, f in ways.items():
        state[y] = speed(storm, f, groups)
        ok, far, table, line = words(storm, f)
        show(f"  {y}: {state[y][2]}; lift hours {off(lift, f, lift):.2f} mph")
        show(f"     day's word right on {ok} of {len(ds)}, two steps off on {far}; {line:.0%} of the snow on the right side of 12 mph; (said, was): " + ", ".join(f"{'LWS'[a]}{'LWS'[b]} {n}" for (a, b), n in sorted(table.items())))
        said = [(a, x) for d in ds for a, x in zip(put(storm[d], f[winter(d)]), storm[d])]
        show(f"     hours measured at 25+: {sum(x['mph'] >= 25 for _, x in said)}, the page has {sum(a >= 25 for a, x in said if x['mph'] >= 25)}; said 25+ on {sum(a >= 25 for a, _ in said)}; "
             + "; ".join(f"{n} hours: size {sum(a for a, _ in v) / sum(x['mph'] for _, x in v):.2f}, miss {st.mean(abs(a - x['mph']) for a, x in v):.2f}" for n, v in (("lift", [q for q in said if q[1]["lift"]]), ("other", [q for q in said if not q[1]["lift"]]))))
        out += state[y][:2]
        if y != "page":
            no = helps(storm, lift, f, page, groups)
            show("     " + ("HELPS" if not no else "doesn't help: " + ", ".join(no)) + "; taught " + ", ".join(f"{q} {a:.2f}/{b:.2f}" for q, (a, b) in sorted(f.items())))
            good[y] = not no
            out.append(not no)
    stands = "storm" if good["storm"] else "two" if good["two"] else "page"
    if good["storm"] and good["two"]:
        gain = off(storm, ways["two"], ds) / off(storm, ways["storm"], ds)
        stands = "two" if gain <= 0.95 else "storm"
        show(f"  both help; two misses {gain:.2f} of storm: {stands} is put forward")
    out.append(stands)
    s = [x for x in hrs]
    a = [x for xs in lift.values() for x in xs]
    show(f"  on all winters: storm {factor(s):.2f}; two {factor(a):.2f} (lift hours) and {factor([x for x in s if not x['lift']]):.2f} (the rest); storm hours that are lift hours {factor([x for x in s if x['lift']]):.2f}")
    show("  each winter: " + ", ".join(f"{y} {len(g)} days, factor {factor([x for d in g for x in storm[d]]):.2f}, miss " + "/".join(f"{off(storm, ways[q], g):.1f}" for q in ways)
                                       for y in w.WINTERS if (g := [d for d in ds if winter(d) == y])))
    # direction
    side = {d: right(storm[d]) for d in ds}
    n = sum(b for _, b in side.values())
    r = redraws(groups, lambda g: rate(side, g))
    v = "Too few" if n < 100 else "Holds" if rate(side, ds) >= 0.8 and r[50] >= 0.75 else "Fails" if r[949] < 0.8 else "Not settled"
    part = lambda f: "{} of {}".format(*right([x for x in hrs if f(x)]))  # noqa: E731
    show(f"  direction: {rate(side, ds):.0%} of {n} hours within 45 ({r[50]:.0%} to {r[949]:.0%}): {v}; lift hours {part(lambda x: x['lift'])}, the rest {part(lambda x: not x['lift'])}; "
         f"all lift hours, storm or not {'{} of {}'.format(*right(a))}")
    out.append(v)
    final = state[stands][:2], (v, rate(side, ds))
    show("     by HRRR's side: " + ", ".join(f"{q} {part(lambda x: round(x['way'] / 45) % 8 == i)}" for i, q in enumerate("N NE E SE S SW W NW".split())))
    gaps = []
    for d in ds:
        said = put(storm[d], page[winter(d)])
        seen = [(x, m) for x, m in zip(storm[d], said) if x["side"] is not None]
        use = [q for q in seen if q[1] >= 12] or seen
        p, q = toward([(x["way"], x["snow"] * m) for x, m in use]), toward([(x["side"], x["snow"] * x["mph"]) for x, m in use])
        if p is not None and q is not None:
            gaps.append(turn(p, q))
    show(f"     the storm's side, {len(gaps)} days: within 45 on {sum(g <= 45 for g in gaps)}, 90 or more off on {sum(g >= 90 for g in gaps)}")
    if own:
        o_storm = {d: own[0][d] for d in ds if d in own[0]}
        both = list(o_storm)
        here = {d: storm[d] for d in both}
        mine, g2 = learn(o_storm, own[1], 1)["storm"], spells(both)
        high = ways[stands]
        a, b = off(here, high, both), off(o_storm, mine, both)
        p = sum(x < 0 for x in redraws(g2, lambda g: off(o_storm, mine, g) - off(here, high, g))) / 1000
        s2, wa, wb = {d: right(o_storm[d]) for d in both}, words(here, high)[0], words(o_storm, mine)[0]
        ra, rb, la, lb = rate(side, both), rate(s2, both), off(lift, high, lift), off(own[1], mine, own[1])
        q = sum(x > 0 for x in redraws(g2, lambda g: rate(s2, g) - rate(side, g))) / 1000
        better = [n for n, ok in (("speed", b <= 0.95 * a and p >= 0.9 and rb >= ra), ("direction", rb >= ra + 0.05 and q >= 0.9 and b <= a)) if ok and wb >= wa and lb <= la]
        now = speed(o_storm, mine, g2)
        r2 = redraws(g2, lambda g: rate(s2, g))
        v2 = "Holds" if rb >= 0.8 and r2[50] >= 0.75 else "Fails" if r2[949] < 0.8 else "Not settled"
        show(f"  own cell (factor {factor([x for xs in o_storm.values() for x in xs]):.2f}) against the high one as it stands: {now[2]}")
        show(f"     miss {b:.2f} against {a:.2f}, less in {p:.0%}; side {rb:.0%} ({r2[50]:.0%} to {r2[949]:.0%}, {v2}) against {ra:.0%}, more in {q:.0%}; days' words {wb} against {wa}; lift hours {lb:.2f} against {la:.2f}: "
             + (" and ".join(better) + " better: THE OWN CELL IS BETTER" if better else "the choice stands"))
        out.append(tuple(better))
        if better:
            final = now[:2], (v2, rb)
    words_now = WAS[k][1:]
    show(f"  trust words, on the wind as it would then stand: speed {trust(final[0]) or 'left alone'} (now {words_now[0]}), side {trust(*final[1]) or 'left alone'} (now {words_now[1]})")
    out += [trust(final[0]), trust(*final[1])]
    if k == "steamboat":
        was, new = southwest(storm, 0, 60).values()
        n = sum(b for _, b in was.values())
        gain = redraws(groups, lambda g: rate(new, g) - rate(was, g)) if n else [0] * 1000
        yes = n >= 40 and rate(new, ds) >= rate(was, ds) + 0.1 and sum(x > 0 for x in gain) >= 900
        show(f"  southwest wind: {n} hours; right as it is {rate(was, ds):.0%}, turned 60 degrees toward south {rate(new, ds):.0%}, more in {sum(x > 0 for x in gain) / 10:.0f}%: {'Turn it' if yes else 'Leave it'}")
        out.append(yes)
    # lift hours, a description
    x = [q for xs in lift.values() for q in xs]
    r = redraws(weeks(lift), lambda g: sum(sum(put(lift[d], page[winter(d)])) for d in g) / sum(q["mph"] for d in g for q in lift[d]))
    m = {d: (word(st.mean(put(xs, page[winter(d)]))), word(st.mean(q["mph"] for q in xs))) for d, xs in lift.items()}
    show(f"  lift hours, every day: page over measured {sum(sum(put(xs, page[winter(d)])) for d, xs in lift.items()) / sum(q['mph'] for q in x):.2f} ({r[50]:.2f} to {r[949]:.2f}); the word of their mean right on {sum(a == b for a, b in m.values())} of {len(m)}")
    return tuple(out)


def southwest(storm, *turns):
    """({turn: {day: (right, hours)}}) of the storm hours HRRR has at 203 to 247 degrees."""
    return {a: {d: right([x | {"way": (x["way"] - a) % 360} for x in xs if 203 <= x["way"] <= 247]) for d, xs in storm.items()} for a in turns}


def fresh(folder):
    path, fc = folder / "stations_fresh.csv.gz", forecasts(folder / "hrrr_00z_fresh.csv.gz")
    if not path.exists():
        num, rows = lambda x, k=1: None if x in ("M", "", None) else round(float(x) * k, 2), []
        for y in w.WINTERS:
            for m in (4, 11):
                if (y, m) == (2026, 11):
                    continue
                url = w.IOWA.format(s="CCU", a=y, y=y).replace("month1=12", f"month1={m}").replace("month2=4&day2=2", f"month2={m + 1}&day2=1")
                rows += [("CCU", r["valid"].replace(" ", "T") + "Z", num(r["sknt"], w.KT), num(r["gust"], w.KT), num(r["drct"]), num(r["tmpf"])) for r in csv.DictReader(w.get(url).splitlines())]
                for a in range(1, 31, 5):
                    b = dt.date(y, m, a) + dt.timedelta(days=5)
                    v = lambda r, k: (r.get(k) or {}).get("value")  # noqa: E731
                    rows += [("STORM", r["measured_at"][:16] + "Z", v(r, "wind_speed_avg"), v(r, "wind_speed_gust"), v(r, "wind_dir_avg"), v(r, "air_temp"))
                             for r in json.loads(w.get(w.CAIC.format(s="STORM", a=dt.date(y, m, a), b=b).replace("T12:00:00Z", "T00:00:00Z")))]
        with gzip.open(path, "wt", newline="") as f:
            csv.writer(f).writerows([("station", "time_utc", "mph", "gust", "dir", "temp_f")] + sorted({r[:2]: r for r in rows}.values(), key=lambda r: r[:2]))
    rows = w.stations(path)
    for k, s in (("steamboat", "STORM"), ("copper", "CCU")):
        storm, _, _ = days(k, w.clean(w.hourly(rows[s])), fc)
        x, groups, ds = southwest(storm, 0, 30, 45, 60), spells(storm), list(storm)
        n = sum(b for _, b in x[0].values())
        print(f"{k}: {len(ds)} storm days, {len(groups)} spells, {n} hours of southwest wind; right " + ", ".join(f"turned {a}: {sum(q for q, _ in v.values())}" for a, v in x.items()))
        if n:
            print("  more often right than left alone, in 1,000 redraws: " + ", ".join(f"{a} in {sum(g > 0 for g in redraws(groups, lambda g: rate(x[a], g) - rate(x[0], g))) / 10:.0f}%" for a in (30, 45, 60)))


def after(folder):
    """Looks taken after the reading: descriptions. The station's side against HRRR's by winter and by HRRR's side; Highlands' vane and speed beside Snowmass's; the page's word with the new factors."""
    rows, fc = w.stations(folder / "stations.csv.gz") | w.stations(folder / "stations3.csv.gz"), forecasts(folder / "hrrr_00z.csv.gz")
    hours, off_ = {s: w.clean(w.hourly(rows[s])) for s, _ in HILLS.values()}, lambda a, b: (b - a + 180) % 360 - 180
    a, b, bad = hours["CAALP"], hours["CAHPK"], set()
    print("Highlands beside Snowmass, hours of 10+ mph at both: how far its vane stands from Snowmass's (median), its wind over Snowmass's")
    for y in w.WINTERS:
        for m in w.MONTHS:
            x = [h for h in a.keys() & b.keys() if winter(h) == y and h.month == m and min(a[h]["mph"], b[h]["mph"]) >= 10 and None not in (a[h]["dir"], b[h]["dir"])]
            if len(x) >= 30:
                gap = st.median(off_(a[h]["dir"], b[h]["dir"]) for h in x)
                bad |= {(y, m)} if abs(gap) > 45 else set()
                print(f"  {y - (m == 12)}-{m:02d}: {len(x)} hours, {gap:+.0f}, {sum(b[h]['mph'] for h in x) / sum(a[h]['mph'] for h in x):.2f}")
    for k, (s, _) in HILLS.items():
        storm = days(k, hours[s], fc)[0]
        x = [(d, q) for d, xs in storm.items() for q in xs if q["mph"] >= 10 and q["side"] is not None]
        print(f"{k}: side right by winter " + ", ".join("{} {} of {}".format(y, *right([q for d, q in x if winter(d) == y])) for y in w.WINTERS))
        parts = {}
        for _, q in x:
            parts.setdefault(int(q["way"] // 15 * 15), []).append(q)
        print("   by HRRR's side (hours, right, how far the station stands from it): " + ", ".join(f"{g} {len(v)} {right(v)[0] / len(v):.0%} {st.median(off_(q['way'], q['side']) for q in v):+.0f}" for g, v in sorted(parts.items()) if 165 <= g <= 330))
        if k == "highlands":
            print("   without the months its vane stood over 45 from Snowmass's: {} of {}; factor {:.2f}".format(
                *right([q for d, q in x if (winter(d), d.month) not in bad]), factor([q for d, xs in storm.items() if (winter(d), d.month) not in bad for q in xs])))


def read(folder):
    rows, fc = w.stations(folder / "stations.csv.gz") | w.stations(folder / "stations3.csv.gz"), forecasts(folder / "hrrr_00z.csv.gz")
    for k, (s, cell) in HILLS.items():
        got = []
        for every_zero in (False, True):
            hours = w.clean(w.hourly(rows[s]), every_zero)
            storm, lift, lost = days(k, hours, fc)
            show = print if not every_zero else lambda *_: None
            show(f"\n{k}, {s}")
            got.append(judge(k, storm, lift, days(k, hours, fc, cell) if cell else None, show))
            if not every_zero and lost:
                wind = fc[k + "-wind" if k + "-wind" in fc else k + "-top"]
                raw = lambda ds: WAS[k][0] * st.mean(x[0] for d in ds for t, x in wind[d].items() if fc[k + "-top"][d].get(t, (0, 0, 0))[2] >= 0.02)  # noqa: B023, E731
                print(f"  lost {len(lost)} storm days for want of readings: the page's wind on them {raw(lost):.1f} mph, on the rest {raw(storm):.1f}")
        print("  the same with every 0 dropped" if got[0] == got[1] else f"  NOT the same with every 0 dropped:\n     {got[0]}\n     {got[1]}")


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[2])
    {"fetch": fetch, "read": read, "fresh": fresh, "after": after}[sys.argv[1]](folder)
