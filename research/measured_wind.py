#!/usr/bin/env python3
"""On the morning after a storm, should the storm maps use the wind the summit station measured for the hours already past, not HRRR's? Rules: research/PLAN.md §58; the result: research/backtest.md.

  DIR holds stations.csv.gz (top_wind_winters.py), stations3.csv.gz (storm_map_wind.py), hrrr_00z.csv.gz (hrrr_storm_pull.py), and hrrr_06z, hrrr_look and second.csv.gz (storm_night_pull.py)
  python3 research/measured_wind.py count DIR           how much of each there is; no wind is compared
  python3 research/measured_wind.py try DIR AREAS       the code on made-up summit stations; the real ones are not read against anything
  python3 research/measured_wind.py read DIR AREAS      AREAS: data.json of the storm-maps branch, maps/
  python3 research/measured_wind.py after DIR AREAS     looks taken after the reading
"""
import csv
import datetime as dt
import gzip
import json
import pathlib
import random
import statistics as st
import sys

import top_wind_winters as w
from storm_map_wind import toward, turn
from top_wind_winters import H, MT, UTC, redraws, spells, winter
from turn_timing import turns

# mountain: the station the maps would read, the second stations it is graded at (the first gives the verdict), the page's speed factor and southwest turn (pipeline/app_wind.py, Dec 26 2026)
HILLS = {"winterpark": ("0CO", ("CABTP",), 0.92, 0), "copper": ("CCU", ("CABP6", "CAHSB"), 0.81, 45), "abasin": ("CAABT", ("CALVP", "CAABP"), 0.87, 0),
         "snowmass": ("CAALP", ("CABRN", "CAELK"), 0.45, 0), "highlands": ("CAHPK", ("CALOG",), 0.60, 0), "steamboat": ("STORM", (), 0.70, 45)}
ARMS = ("page", "hrrr", "look", "station", "rule", "side only", "speed only", "no check", "rule on look")
WET, BIG, WINDY = 0.02, 1.0, 12                # the page's: an hour with snow, a storm, an hour that moves snow
SOON, FEWEST, BENT, STUCK = 30, 40, 45, 12     # the vane check: days back, hours it needs, degrees off; and hours in a row at one same direction


def blend(xs):
    """(mean mph, speed-weighted direction) of [(mph, degrees)]."""
    way = toward([(b, a) for a, b in xs])
    return st.mean(a for a, _ in xs), xs[-1][1] if way is None else way


def ended(rows):
    """{hour: {"mph", "dir"}}: the mean of the readings in the hour that ended then, which is what the avalanche center's own rows are."""
    by = {}
    for t, mph, _, way, _ in rows:
        if mph is not None:
            by.setdefault((t - dt.timedelta(minutes=1)).replace(minute=0, second=0) + H, []).append((mph, way))
    out = {}
    for h, x in by.items():
        ways = [(b, a) for a, b in x if b is not None]
        way = toward(ways)
        out[h] = {"mph": st.mean(a for a, _ in x), "dir": (None if not ways else ways[-1][0]) if way is None else way}
    return out


def winds(path):
    """{point: {valid hour: (mph, degrees, snow)}}"""
    out = {}
    with gzip.open(path, "rt") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["point"], {})[dt.datetime.fromisoformat(r["valid_utc"].replace("Z", "+00:00"))] = float(r["mph"]), float(r["dir"]), round(float(r.get("snow_in") or 0), 2)
    return out


def nights(folder):
    """{mountain: {day: [hour]}} of every night both runs cover to 7 am. An hour: t, snow, and what the maps would have had: page (its own reading), hrrr and look (the mean of the hour's two ends)."""
    old, new, look = (winds(folder / f"hrrr_{n}.csv.gz") for n in ("00z", "06z", "look"))
    out = {}
    for k, (_, _, by, swing) in HILLS.items():
        a, b, wet_a, wet_b = (x.get(k + n, x[k + "-top"]) for n in ("-wind", "-top") for x in (old, new))
        seen = look.get(k + "-wind", look[k + "-top"])
        for d in sorted({t.date() for t in a}):
            zero = dt.datetime.combine(d, dt.time(0), UTC)
            hours = [zero + n * H for n in range(1, 15) if (zero + n * H).astimezone(MT).hour <= 7 or n < 7]
            feed = {t: a.get(t) if t <= zero + 6 * H else b.get(t) for t in hours}
            snow = {t: (wet_a if t <= zero + 6 * H else wet_b).get(t) for t in hours}
            if None in feed.values() or None in snow.values():
                continue
            night = []
            for t in hours:
                wet = snow[t][2]
                put = lambda x: (x[0] * by, (x[1] - swing) % 360 if wet >= WET and 203 <= x[1] <= 247 else x[1])  # noqa: B023, E731
                ends = [put(x) for x in (feed.get(t - H), feed[t]) if x]
                near = [put(x) for x in (seen.get(t - H), seen.get(t)) if x]
                night.append({"t": t, "snow": wet, "page": put(feed[t]), "hrrr": blend(ends), "look": blend(near) if len(near) == 2 else None})
            out.setdefault(k, {})[d] = night
    return out


def readings(folder):
    return {k: v for n in ("stations", "stations3", "second") for k, v in w.stations(folder / f"{n}.csv.gz").items()}


def stuck(hours):
    """The hours of a run of STUCK or more, one after the other, with one same direction while the wind blows."""
    out, run = set(), []
    for h in [*sorted(hours), None]:
        if run and (h is None or h - run[-1] != H or hours[h]["dir"] != hours[run[-1]]["dir"]):
            out |= set(run) if len(run) >= STUCK else set()
            run = []
        if h and hours[h]["dir"] is not None and hours[h]["mph"]:
            run.append(h)
    return out


def usable(hours, last, every_zero=False):
    """{hour: (mph, degrees or None)} as known at `last`: the ice rule and the stuck vane see nothing later. A calm hour has no side."""
    held = {last - n * H: hours[last - n * H] for n in range(48) if last - n * H in hours}
    bad = stuck(held)
    return {t: (x["mph"], x["dir"] if x["mph"] and t not in bad else None) for t, x in w.clean(held, every_zero).items()}


def bent(all_nights, seen, day):
    """The vane check: the median angle between the station and the feed over the SOON days before, None under FEWEST hours of 10 mph or more at both."""
    gaps = [(seen[q["t"]][1] - q["page"][1] + 180) % 360 - 180 for n in range(1, SOON + 1) for q in all_nights.get(day - dt.timedelta(days=n), ())
            if q["t"] in seen and seen[q["t"]][1] is not None and min(seen[q["t"]][0], q["page"][0]) >= 10]
    return st.median(gaps) if len(gaps) >= FEWEST else None


def storms(folder, every_zero=False, swap=None):
    """{mountain: {storm day: [hour with snow]}}: every arm's wind in each, what the second stations had ("at"), and whether the station was usable. swap: made-up stations, {id: {hour: {"mph", "dir"}}}."""
    fc, rows, out, trips = nights(folder), readings(folder), {}, {}
    hourly = {s: ended(rows[s]) for v in HILLS.values() for s in (v[0], *v[1])} | (swap or {})
    truth = {s: {t: x for t, x in w.clean(hourly[s], every_zero).items() if t not in bad} for v in HILLS.values() for s in v[1] for bad in [stuck(hourly[s])]}
    for k, (s, seconds, _, _) in HILLS.items():
        whole = {t: (x["mph"], x["dir"]) for t, x in w.clean(hourly[s], every_zero).items()}
        for d, night in fc[k].items():
            if sum(q["snow"] for q in night) < BIG:
                continue
            have, off = usable(hourly[s], night[-1]["t"] - H, every_zero), bent(fc[k], whole, d)
            trip = off is not None and abs(off) > BENT
            if trip:
                trips.setdefault((k, winter(d), d.month), []).append(round(off))
            keep = []
            for q in night:
                if q["snow"] < WET:
                    continue
                if q["t"] == night[-1]["t"]:                  # neither its reading nor its analysis is on the page yet
                    q = q | {"look": q["look"] and q["hrrr"]}
                x, fill = have.get(q["t"]), q["look"] or q["hrrr"]
                put = lambda f, check=True: f if not x else (x[0], f[1] if x[1] is None or check and trip else x[1])  # noqa: B023, E731
                q = q | {"station": x if x and x[1] is not None else None, "rule": put(q["hrrr"]), "no check": put(q["hrrr"], False), "rule on look": put(fill)}
                q |= {"side only": (q["hrrr"][0], q["rule"][1]), "speed only": (q["rule"][0], q["hrrr"][1])}
                q["at"] = {h: (y["mph"], y["dir"]) for h in seconds if (y := truth[h].get(q["t"])) and y["dir"] is not None}
                keep.append(q)
            out.setdefault(k, {})[d] = keep
    return out, trips


def count(folder):
    got, _ = storms(folder)
    for k, days in got.items():
        hrs = [q for x in days.values() for q in x]
        print(f"{k}: {len(days)} storm nights, {len(spells(days))} spells, {len(hrs)} hours with snow; station usable {sum(q['station'] is not None for q in hrs)}, HRRR's own look {sum(q['look'] is not None for q in hrs)}; "
              + "; ".join(f"{h} {sum(h in q['at'] for q in hrs)}, both {sum(h in q['at'] and q['station'] is not None for q in hrs)}, at 10+ mph {sum(h in q['at'] and q['at'][h][0] >= 10 for q in hrs)} hours on "
                          f"{sum(any(h in q['at'] and q['at'][h][0] >= 10 for q in x) for x in days.values())} nights" for h in HILLS[k][1])
              + "; by winter " + ", ".join(f"{y} {sum(winter(d) == y for d in days)}" for y in w.WINTERS))


# ---- grading at the second stations
def graded(got, n=0):
    """[(mountain, day, hour)] of the storm hours the mountain's n-th second station has."""
    return [(k, d, q | {"was": q["at"][HILLS[k][1][n]]}) for k, days in got.items() if len(HILLS[k][1]) > n for d, x in days.items() for q in x if HILLS[k][1][n] in q["at"]]


def sides(hrs, arm):
    """{(mountain, day): (hours right, hours)}: within 45 degrees, of the hours the second station had 10 mph or more. An hour the arm lacks isn't counted."""
    out = {}
    for k, d, q in hrs:
        if q["was"][0] >= 10 and q[arm]:
            a, b = out.get((k, d), (0, 0))
            out[k, d] = a + (turn(q[arm][1], q["was"][1]) <= 45), b + 1
    return out


def misses(hrs, arm):
    """{(mountain, day): (mph missed, hours)}, the arm first brought to the second station's level by a factor from the other winters."""
    out, level = {}, {}
    for k in {k for k, _, _ in hrs}:
        for y in w.WINTERS:
            x = [q for m, d, q in hrs if m == k and winter(d) != y and q[arm]]
            level[k, y] = sum(q["was"][0] for q in x) / sum(q[arm][0] for q in x) if x else 1
    for k, d, q in hrs:
        if q[arm]:
            a, b = out.get((k, d), (0, 0))
            out[k, d] = a + abs(q[arm][0] * level[k, winter(d)] - q["was"][0]), b + 1
    return out


def mix(hrs, wind):
    """The page's blend (make/RULE-7.md): the share of the snow that comes at 12 mph or more from each of eight sides."""
    out, snow = [0.0] * 8, sum(q["snow"] for q in hrs)
    for q in hrs:
        mph, way = wind(q)
        if round(mph) >= WINDY:
            i, f = int(way // 45) % 8, way / 45 % 1
            out[i] += q["snow"] / snow * (1 - f)
            out[(i + 1) % 8] += q["snow"] / snow * f
    return out


def scores(m, areas):
    return [sum(a * b for a, b in zip(m, x["w"])) for x in areas]


def picks(hrs, arm, areas, to="station", loaded=True):
    """{(mountain, day): (1 if the area the arm loads most is a loaded one, 0.15 or more, by the second station's wind, 1)}, for nights that station shows a loaded area. Its speed is first brought to the
    level of `to`, the summit station, by a factor from the other winters. loaded=False: for the nights it shows none, 1 if the arm names one."""
    out, nights_, level = {}, {}, {}
    for k, d, q in hrs:
        nights_.setdefault((k, d), []).append(q)
    for k in {k for k, _ in nights_}:
        for y in w.WINTERS:
            x = [q for (m, d), v in nights_.items() if m == k and winter(d) != y for q in v if q[to]]
            level[k, y] = sum(q[to][0] for q in x) / sum(q["was"][0] for q in x) if x else 1
    for (k, d), x in nights_.items():
        true = scores(mix(x, lambda q: (q["was"][0] * level[k, winter(d)], q["was"][1])), areas[k]["areas"])  # noqa: B023
        said = scores(mix(x, lambda q: q[arm]), areas[k]["areas"])  # noqa: B023
        if not loaded:
            if max(true) < 0.15:
                out[k, d] = int(max(said) >= 0.15), 1
        elif max(true) >= 0.15:
            out[k, d] = int(max(said) >= 0.15 and true[said.index(max(said))] >= 0.15), 1
    return out


def rate(by, keys):
    a, b = (sum(x) for x in zip(*(by[q] for q in keys))) if keys else (0, 0)
    return a / b if b else 0.0


def against(new, old):
    """(new's rate, old's, how often new is higher in redraws of whole spells, the 90% range of the difference), on the nights both have; every mountain's night of a spell stays together."""
    keys, by = new.keys() & old.keys(), {}
    for q in sorted(keys):
        by.setdefault(q[1], []).append(q)
    r = redraws(spells(by), lambda g: rate(new, x := [q for d in g for q in by[d]]) - rate(old, x))
    return rate(new, keys), rate(old, keys), sum(x > 0 for x in r) / len(r), r[len(r) // 20], r[-len(r) // 20 - 1]


def verdict(hrs, new, old, areas):
    """((side, speed, picks), what to print) of one arm against another."""
    hrs = [x for x in hrs if x[2][new] and x[2][old]]
    a, b, p, low, high = against(sides(hrs, new), sides(hrs, old))
    side = "Better" if a - b >= 0.05 and p >= 0.9 else "No use" if high < 0.05 else "Not settled"
    c, d, less, lo, hi = against(misses(hrs, new), misses(hrs, old))
    speed = "Better" if c <= 0.9 * d and less <= 0.1 else "Worse" if c > d and less >= 0.9 else "No use" if lo > -0.1 * d else "Not settled"
    e, f, _, lo2, hi2 = against(picks(hrs, new, areas), picks(hrs, old, areas))
    return (side, speed, e >= f), (f"{new} against {old}: side right {a:.1%} against {b:.1%} ({100 * low:+.1f} to {100 * high:+.1f} points, higher in {p:.0%}): {side}; "
                                   f"miss {c:.2f} against {d:.2f} mph ({lo:+.2f} to {hi:+.2f}): {speed}; first pick a loaded one {e:.0%} against {f:.0%} of {len(picks(hrs, new, areas))} nights ({100 * lo2:+.0f} to {100 * hi2:+.0f} points)")


def answer(hrs, areas, show=print):
    """The verdicts, and what they put forward."""
    n = {k: sum(b for (m, _), (_, b) in sides(hrs, "hrrr").items() if m == k) for k in {k for k, _, _ in hrs}}
    hrs = [x for x in hrs if n[x[0]] >= 100]
    out, line = {}, None
    for arm, old in (("rule", "hrrr"), ("look", "hrrr"), ("rule", "look")):
        out[arm, old], line = verdict(hrs, arm, old, areas)
        show("  " + line)
    more = lambda arm: (lambda a, b, *_: a >= b)(*against(picks(hrs, arm, areas), picks(hrs, "hrrr", areas)))  # noqa: E731
    side, speed, _ = out["rule", "hrrr"]
    mine = ("rule" if speed != "Worse" else "side only") if side == "Better" else "speed only" if speed == "Better" else None
    good = lambda arm: arm and (arm == mine or out[arm, "hrrr"][0] == "Better" and out[arm, "hrrr"][1] != "Worse") and more(arm)  # noqa: E731
    have = [x for x in hrs if x[2]["look"]]
    a, b, p, *_ = against(sides(have, "rule"), sides(have, "look"))
    ahead = side == "Better" and a - b >= 0.03 and p >= 0.9
    first = mine if good(mine) and (ahead or not good("look")) else "look" if good("look") else "nothing"
    arm, part, out_ = first if first in ARMS else "rule", misses if first == "speed only" else sides, []
    for k in HILLS:
        if x := [q for q in hrs if q[0] == k]:
            new, old, p, low, high = against(part(x, arm), part(x, "hrrr"))
            out_ += [k] if (new > old and p >= 0.9 if part is misses else new < old and high < 0) else []
    show(f"  PUT FORWARD: {first}" + (f"; not at {', '.join(out_)}, where it is worse" if out_ and first != "nothing" else "") + "".join(f"; {k} left out, {v} hours" for k, v in n.items() if v < 100))
    return first, tuple(out_), out


def turned(got):
    """Hours with snow in the 3 hours after a 60-degree turn at the second station: how often each arm's side is right."""
    out = {a: [0, 0] for a in ARMS}
    for k, days in got.items():
        for x in days.values():
            seen = {q["t"]: q["at"][HILLS[k][1][0]] for q in x if HILLS[k][1] and HILLS[k][1][0] in q["at"]}
            after = {t + (n + 0.5) * H for t, _ in turns(seen, 60, 8) for n in range(3)}
            for q in x:
                if q["t"] in after and q["t"] in seen and seen[q["t"]][0] >= 10:
                    for a in ARMS:
                        if q[a]:
                            out[a][0] += turn(q[a][1], seen[q["t"]][1]) <= 45
                            out[a][1] += 1
    return out


def beside(got, trips, areas):
    """Printed, deciding nothing."""
    hrs = graded(got)
    for k in HILLS:
        for n, h in enumerate(HILLS[k][1]):
            x = [q for q in graded(got, n) if q[0] == k]
            both = [q for q in x if q[2]["station"] and q[2]["look"]]
            print(f"  {k} at {h}, {len(x)} hours: side right " + ", ".join(f"{a} {rate(s, s):.0%}" for a in ARMS if (s := sides(x, a))) + f" of {sum(b for _, b in sides(x, 'hrrr').values())}; miss "
                  + ", ".join(f"{a} {rate(s, s):.1f}" for a in ARMS if (s := misses(x, a))) + "; where all are in hand " + ", ".join(f"{a} {rate(s, s):.0%}" for a in ("page", "hrrr", "look", "station") if (s := sides(both, a))))
            if not n:
                print("     first pick a loaded one: " + ", ".join(f"{a} {rate(s, s):.0%}" for a in ("hrrr", "look", "rule") if (s := picks(x, a, areas))) + f" of {len(picks(x, 'hrrr', areas))} nights")
            off = lambda a: st.median((q[a][1] - q["was"][1] + 180) % 360 - 180 for _, _, q in x if q["was"][0] >= 10 and q[a])  # noqa: B023, E731
            fix = {a: off(a) for a in ("hrrr", "look", "station")}
            y = [(m, d, q | {a: (q[a][0], (q[a][1] - v) % 360) if q[a] else None for a, v in fix.items()}) for m, d, q in x]
            print("     standing off it by (median) " + ", ".join(f"{a} {v:+.0f}" for a, v in fix.items()) + "; with that taken out, right " + ", ".join(f"{a} {rate(s, s):.0%}" for a in fix if (s := sides(y, a))))
    for y in w.WINTERS:
        x = [q for q in hrs if winter(q[1]) == y]
        print(f"  {y}: side right " + ", ".join(f"{a} {rate(s, s):.0%}" for a in ("hrrr", "look", "rule") if (s := sides(x, a))) + f" of {sum(b for _, b in sides(x, 'hrrr').values())}")
    print("  in the 3 hours after a turn at the second station: " + ", ".join(f"{a} {b} of {c}" for a, (b, c) in turned(got).items()))
    print("  the vane check spoke: " + ("; ".join(f"{k} {y}-{m:02d}, {len(v)} nights, {st.median(v):+.0f}" for (k, y, m), v in sorted(trips.items())) or "never"))
    for k, days in got.items():
        x = [q for v in days.values() for q in v]
        gone, slow = [q for q in x if q["rule"] == q["hrrr"]], [q for q in x if q["station"] and q["page"][0] >= 15 and q["station"][0] < q["page"][0] / 3]
        bare = sum(all(q["rule"] == q["hrrr"] for q in v) for v in days.values())
        print(f"  {k}: usable in {1 - len(gone) / len(x):.0%} of {len(x)} hours with snow, never on {bare} of {len(days)} nights; the page's wind when it is {st.mean(q['page'][0] for q in x if q['rule'] != q['hrrr']):.0f} mph, when not "
              + (f"{st.mean(q['page'][0] for q in gone):.0f}" if gone else "-") + f"; under a third of the page's 15+ mph in {len(slow)} hours"
              + (f", the second station then {st.mean(q['at'][HILLS[k][1][0]][0] for q in slow if HILLS[k][1][0] in q['at']):.0f} on {sum(HILLS[k][1][0] in q['at'] for q in slow)}" if HILLS[k][1] and any(HILLS[k][1][0] in q["at"] for q in slow) else ""))
        a = [(scores(mix(v, lambda q: q["page"]), areas[k]["areas"]), scores(mix(v, lambda q: q["rule"]), areas[k]["areas"])) for v in days.values()]
        said = lambda s: s.index(max(s)) if max(s) >= 0.15 else None  # noqa: E731
        print(f"     the area loaded most differs, page and rule, on {sum(said(p) != said(r) for p, r in a)} of {len(a)} nights (one of them has none on {sum((said(p) is None) != (said(r) is None) for p, r in a)}); "
              f"the page's is a thinned one, -0.15 or less, by the rule on {sum(said(p) is not None and r[said(p)] <= -0.15 for p, r in a)}")


def read(folder, areas):
    areas = json.loads(pathlib.Path(areas).read_text(encoding="utf-8"))
    print("At the second stations")
    got, trips = storms(folder)
    first = answer(graded(got), areas)
    print("With every 0 dropped")
    again = answer(graded(storms(folder, True)[0]), areas, lambda *_: None)
    print("  the same" if first[:2] == again[:2] else f"  NOT the same, so Not settled: {again}")
    print("Printed beside")
    beside(got, trips, areas)


def after(folder, areas):
    """Looks taken after the reading: descriptions."""
    areas = json.loads(pathlib.Path(areas).read_text(encoding="utf-8"))
    hrs = graded(storms(folder)[0])
    print("hours the station's side and HRRR's are more than 45 degrees apart, 10+ mph at the second station: within 45 degrees of it, station / HRRR / neither")
    for k in [k for k in HILLS if HILLS[k][1]]:
        far = [q for m, _, q in hrs if m == k and q["station"] and q["was"][0] >= 10 and turn(q["station"][1], q["hrrr"][1]) > 45]
        a, b = ([turn(q[n][1], q["was"][1]) <= 45 for q in far] for n in ("station", "hrrr"))
        near = [turn(q["hrrr"][1], q["was"][1]) <= 45 for m, _, q in hrs if m == k and q["station"] and q["was"][0] >= 10 and turn(q["station"][1], q["hrrr"][1]) <= 45]
        print(f"  {k}: {len(far)} hours apart: {sum(a)} / {sum(b)} / {sum(not x and not y for x, y in zip(a, b))}; together in {len(near)}, right in {sum(near) / len(near):.0%}")
    vane = {(2023, 12), (2024, 12), (2024, 1), (2024, 2), (2025, 2)}                             # Highlands' five months, known from section 53
    for name, x in (("without Highlands' five bad vane months", [q for q in hrs if not (q[0] == "highlands" and (winter(q[1]), q[1].month) in vane)]), ("without Highlands", [q for q in hrs if q[0] != "highlands"])):
        print(f"{name}: " + verdict(x, "rule", "hrrr", areas)[1])
    print("each mountain, rule against hrrr")
    for k in [k for k in HILLS if HILLS[k][1]]:
        print(f"  {k}: " + verdict([q for q in hrs if q[0] == k], "rule", "hrrr", areas)[1])
    print("the first pick, taken apart: nights the arm's is right, wrong, or it names none")
    for arm in ("hrrr", "rule", "side only", "speed only"):
        good, bad, none = 0, 0, 0
        for (k, d), v in picks(hrs, arm, areas).items():
            m = max(scores(mix([q for a, b, q in hrs if (a, b) == (k, d)], lambda q: q[arm]), areas[k]["areas"]))  # noqa: B023
            good, bad, none = good + v[0], bad + (not v[0] and m >= 0.15), none + (m < 0.15)
        print(f"  {arm}: right {good}, a wrong area {bad}, names none {none}")
    print("nights the second station's wind loads no area, and the arm names one: " + ", ".join(f"{a} {sum(v for v, _ in x.values())} of {len(x)}" for a in ("hrrr", "look", "rule", "speed only") if (x := picks(hrs, a, areas, loaded=False))))
    print("the first pick, the second station's speed brought to HRRR's level instead of the summit station's")
    for arm in ("hrrr", "rule", "speed only"):
        x = picks(hrs, arm, areas, "hrrr")
        print(f"  {arm}: {rate(x, x):.0%} of {len(x)} nights")


def made_up(folder, areas):
    """Second stations and summit stations made from HRRR's forecast alone, at the hours the real ones report. The mountain's true wind is HRRR's turned by a night's own error (35 degrees, and a factor of about 1.4); a good summit
    station has that wind jostled (20 degrees, 20%), a useless one an error of its own; a bad vane is a good one 90 degrees off."""
    areas, fc, rows = json.loads(pathlib.Path(areas).read_text(encoding="utf-8")), nights(folder), readings(folder)
    for kind in ("good", "useless", "bad vane"):
        rng, swap = random.Random(58), {}
        for k, (s, seconds, _, _) in HILLS.items():
            real = {h: ended(rows[h]) for h in (s, *seconds)}
            for night in fc[k].values():
                true, own, hard, soft = rng.gauss(0, 35), rng.gauss(0, 35), 2 ** rng.gauss(0, 0.5), 2 ** rng.gauss(0, 0.5)
                for q in night:
                    mph, way = q["hrrr"]
                    for h in real:
                        off = 0 if h == s and kind == "useless" else true
                        off += own if h == s and kind == "useless" else 90 if h == s and kind == "bad vane" else 0
                        if q["t"] in real[h]:
                            swap.setdefault(h, {})[q["t"]] = {"mph": mph * rng.uniform(0.8, 1.2) * (soft if h == s and kind == "useless" else hard), "dir": (way + off + rng.gauss(0, 20)) % 360}
        print(f"made up, a {kind} summit station")
        got, trips = storms(folder, swap=swap)
        answer(graded(got), areas)
        print(f"  the vane check spoke on {sum(map(len, trips.values()))} of {sum(map(len, got.values()))} nights")


if __name__ == "__main__":
    {"count": count, "try": made_up, "read": read, "after": after}[sys.argv[1]](pathlib.Path(sys.argv[2]), *sys.argv[3:])
