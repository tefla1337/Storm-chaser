#!/usr/bin/env python3
"""On the morning after a storm, does the wind speed measured on top find wind-loaded slopes that HRRR's speed misses? Rules: research/PLAN.md §59; the result: research/backtest.md.

  DIR holds what measured_wind.py read (hrrr_00z, hrrr_06z, stations, stations3, second, hrrr_look), the fresh months (hrrr_00z_fresh: hrrr_storm_pull.py DIR --fresh; hrrr_06z_fresh and
  stations_fresh_all: storm_night_pull.py DIR fresh-forecasts | fresh-stations), and west/, the Utah readings (storm_map_west.py). All are in the project files, storm-map-wind/.
  python3 research/measured_speed.py count DIR AREAS     how many nights; no arm is graded
  python3 research/measured_speed.py try DIR AREAS       the code on made-up summit stations
  python3 research/measured_speed.py read DIR AREAS      AREAS: maps/data.json of the storm-maps branch
  python3 research/measured_speed.py after DIR AREAS     Colorado by the size of the night, these nights and section 58's; looked at after the reading, so a description
"""
import datetime as dt
import json
import pathlib
import random
import sys

import storm_map_west as west
import top_wind_winters as w
from measured_wind import (
    BIG,
    HILLS,
    WET,
    blend,
    ended,
    graded,
    mix,
    scores,
    storms,
    stuck,
    usable,
    winds,
)
from top_wind_winters import MT, UTC, H, redraws, spells

COLORADO = {k: (s, h[0], by, swing, k) for k, (s, h, by, swing) in HILLS.items() if h}
# the map's own wind for each side: station, the other summit it is graded at, the page's factor (pipeline/app_wind.py), no turn, its areas
UTAH = {"alta": ("AMB", "HDP", 0.92, 0, "altabird"), "snowbird": ("HDP", "AMB", 1.06, 0, "altabird")}
ARMS, LOADED = ("hrrr", "speed", "strong"), 0.15


def season(d):
    """April belongs to the winter before it, November to the one after."""
    return d.year + (d.month >= 11)


def feed(old, new, k, by, swing, ended_=True):
    """{day: [{"t", "snow", "hrrr"}]}: the maps' feed at 7 am, as measured_wind.nights() builds it. ended_: the mean of the hour's two ends; else the wind at t, for Utah's readings, which are of t to 30 minutes after."""
    a, b, wet_a, wet_b = (x.get(k + n, x[k + "-top"]) for n in ("-wind", "-top") for x in (old, new))
    out = {}
    for d in sorted({t.date() for t in a}):
        zero = dt.datetime.combine(d, dt.time(0), UTC)
        hours = [zero + n * H for n in range(1, 15) if (zero + n * H).astimezone(MT).hour <= 7 or n < 7]
        wind = {t: (a if t <= zero + 6 * H else b).get(t) for t in hours}
        snow = {t: (wet_a if t <= zero + 6 * H else wet_b).get(t) for t in hours}
        if None in wind.values() or None in snow.values():
            continue
        night = []
        for t in hours:
            put = lambda x: (x[0] * by, (x[1] - swing) % 360 if snow[t][2] >= WET and 203 <= x[1] <= 247 else x[1])  # noqa: B023, E731
            night.append({"t": t, "snow": snow[t][2], "hrrr": blend([put(x) for x in (wind.get(t - H) if ended_ else None, wind[t]) if x])})
        out[d] = night
    return out


def fresh(folder, every_zero=False, swap=None):
    """{"Colorado" or "Utah": [(mountain, day, hour)]}: hours with snow that the second station has, on storm nights with two or more of them. An hour's "station" is the mph in hand, None without."""
    old, new = winds(folder / "hrrr_00z_fresh.csv.gz"), winds(folder / "hrrr_06z_fresh.csv.gz")
    rows = w.stations(folder / "stations_fresh_all.csv.gz")
    hourly = {s: ended(rows[s]) for v in COLORADO.values() for s in v[:2]} | (swap or {})
    even = {s: (swap or {}).get(s, x) for s, x in west.readings(folder).items()}
    out = {}
    for place, hills, a, b in (("Colorado", COLORADO, old, new), ("Utah", UTAH, winds(folder / "hrrr_00z.csv.gz"), winds(folder / "hrrr_06z.csv.gz"))):
        out[place] = []
        for k, (s, h, by, swing, _) in hills.items():
            if place == "Colorado":
                bad = stuck(hourly[h])
                truth = {t: x for t, x in w.clean(hourly[h], every_zero).items() if t not in bad}
            else:
                truth, mine = west.clean(even[h], every_zero), {t: (x["mph"], None) for t, x in west.clean(even[s], every_zero).items()}
            for d, night in feed(a, b, k, by, swing, place == "Colorado").items():
                if sum(q["snow"] for q in night) < BIG:
                    continue
                last = night[-1]["t"]
                have = usable(hourly[s], last - H, every_zero) if place == "Colorado" else {t: x for t, x in mine.items() if t < last}
                got = [(k, d, q | {"station": have[q["t"]][0] if q["t"] in have else None, "was": (truth[q["t"]]["mph"], truth[q["t"]]["dir"])})
                       for q in night if q["snow"] >= WET and q["t"] in truth and truth[q["t"]]["dir"] is not None]
                out[place] += got if len(got) >= 2 else []
    return out


def by_night(hrs):
    out = {}
    for k, d, q in hrs:
        out.setdefault((k, d), []).append(q)
    return out


def level(hrs):
    """{mountain: the summit station's speed over the second one's}"""
    out = {}
    for k in {k for k, _, _ in hrs}:
        x = [q for m, _, q in hrs if m == k and q["station"] is not None]
        out[k] = sum(q["station"] for q in x) / sum(q["was"][0] for q in x)
    return out


def named(hrs, areas, mph):
    """The area these hours load most, by HRRR's side and the speed mph(hour), or None when none is a loaded one."""
    s = scores(mix(hrs, lambda q: (mph(q), q["hrrr"][1])), areas)
    return s.index(max(s)) if max(s) >= LOADED else None


SPEED = lambda q: q["hrrr"][0] if q["station"] is None else q["station"]  # noqa: E731


def raised(nights_, areas):
    """The least factor on HRRR's speed, from 1 in steps of 0.05, that names a slope on as many of these nights as the measured speed does."""
    want = sum(named(x, areas[k], SPEED) is not None for (k, _), x in nights_.items())
    for n in range(20, 60):
        if sum(named(x, areas[k], lambda q: q["hrrr"][0] * n / 20) is not None for (k, _), x in nights_.items()) >= want:  # noqa: B023
            return n / 20
    return 3.0


def grade(hrs, areas, taught=None, own=True):
    """({(mountain, day): {"loaded": the second station's wind loads an area, arm: (names one, right)}}. Right: names one that is loaded by the second station, or none when none is; the raised factors). The second station's level
    and the raised factor come from `taught` hours, or from these hours' other winters. own=False: the second station brought to HRRR's level, not the summit station's."""
    nights_, out = by_night(hrs), {}
    learn = lambda x: (level(x), {k: raised(by_night([q for q in x if q[0] == k]), areas) for k in {q[0] for q in x}})  # noqa: E731
    if not own:
        same = lambda x: [(k, d, q | {"station": q["hrrr"][0]}) for k, d, q in x]  # noqa: E731
        learn = lambda x: (level(same(x)), {k: raised(by_night([q for q in x if q[0] == k]), areas) for k in {q[0] for q in x}})  # noqa: E731
    fixed = learn(taught) if taught else None
    sets = {y: fixed or learn([q for q in hrs if season(q[1]) != y]) for y in {season(d) for _, d in nights_}}
    for (k, d), x in nights_.items():
        lev, up = sets[season(d)]
        true = scores(mix(x, lambda q: (q["was"][0] * lev[k], q["was"][1])), areas[k])  # noqa: B023
        got = {"loaded": max(true) >= LOADED}
        for arm, mph in (("hrrr", lambda q: q["hrrr"][0]), ("speed", SPEED), ("strong", lambda q: q["hrrr"][0] * up[k])):  # noqa: B023
            i = named(x, areas[k], mph)
            got[arm] = i is not None, (i is None) != got["loaded"] and (i is None or true[i] >= LOADED)
        out[k, d] = got
    return out, sets


def rate(g, keys, arm, n=1):
    return sum(g[q][arm][n] for q in keys) / len(keys) if keys else 0.0


def differ(g, keys, a, b, n=1):
    """(a's rate less b's, how often it is more in redraws of whole spells, the 90% range)"""
    by = {}
    for q in sorted(keys):
        by.setdefault(q[1], []).append(q)
    f = lambda x: rate(g, x, a, n) - rate(g, x, b, n)  # noqa: E731
    r = redraws(spells(by), lambda days: f([q for d in days for q in by[d]]))
    return f(keys), sum(x > 0 for x in r) / len(r), r[len(r) // 20], r[-len(r) // 20 - 1]


def judge(g, show=print):
    full, bare = [q for q in g if g[q]["loaded"]], [q for q in g if not g[q]["loaded"]]
    line = lambda keys, n=1: ", ".join(f"{a} {sum(g[q][a][n] for q in keys)}" for a in ARMS) + f" of {len(keys)}"  # noqa: E731
    show(f"  nights the second station's wind loads an area, the first pick a loaded one: {line(full)}")
    show(f"  nights it loads none, a slope named all the same: {line(bare, 0)}")
    show(f"  all nights right: {line(list(g))}")
    if len(full) < 100 or len(spells({d for _, d in full})) < 25:
        show("  Too few")
        return "Too few"
    d, p, low, high = differ(g, full, "speed", "hrrr")
    more = rate(g, bare, "speed", 0) - rate(g, bare, "hrrr", 0)
    plain = rate(g, list(g), "speed") >= rate(g, list(g), "strong")
    out = "No use" if high < 0.05 else "Not settled" if d < 0.05 or p < 0.9 else "Louder, not better" if more > 0.05 or not plain else "Finds them"
    show(f"  measured speed less HRRR's: {100 * d:+.1f} points ({100 * low:+.1f} to {100 * high:+.1f}, more in {p:.0%}); false names {100 * more:+.1f} points on {len(bare)} nights; against HRRR raised, all nights, "
         + "{:+.1f} points ({:+.1f} to {:+.1f})".format(*(100 * x for x in (lambda v: (v[0], *v[2:]))(differ(g, list(g), "speed", "strong")))) + f": {out}")
    return out


def places(areas):
    a = json.loads(pathlib.Path(areas).read_text(encoding="utf-8"))
    return {k: a[v[4]]["areas"] for k, v in (COLORADO | UTAH).items()}


def taught(folder, every_zero=False):
    """The winters already read, for Colorado's levels and raised factors."""
    return [(k, d, q | {"station": q["speed only"][0] if q["speed only"] != q["hrrr"] else None}) for k, d, q in graded(storms(folder, every_zero)[0])]


def read(folder, areas, swap=None):
    areas, quiet = places(areas), lambda *_: None
    first, again, old, old0 = fresh(folder, swap=swap), fresh(folder, True, swap), taught(folder), taught(folder, True)
    for place in first:
        here = place == "Colorado"
        g, sets = grade(first[place], areas, old if here else None)
        print(f"{place}: {len(g)} storm nights, {len(spells({d for _, d in g}))} spells; HRRR raised by " + ", ".join(f"{k} {'/'.join(map(str, sorted({v[1][k] for v in sets.values()})))}" for k in (COLORADO if here else UTAH)))
        a = judge(g)
        b = judge(grade(again[place], areas, old0 if here else None)[0], quiet)
        print("  the same with every 0 dropped" if a == b else f"  NOT the same with every 0 dropped ({b}): Not settled")
        print("  beside, the second station brought to HRRR's level:")
        judge(grade(first[place], areas, old if here else None, False)[0])
        print("  beside, each:")
        for name, f in [(k, lambda q, k=k: q[0] == k) for k in (COLORADO if here else UTAH)] + [(f"month {m}", lambda q, m=m: q[1].month == m) for m in sorted({d.month for _, d in g})] + [
                (str(y), lambda q, y=y: season(q[1]) == y) for y in sorted({season(d) for _, d in g})]:
            x = [q for q in g if f(q)]
            full, bare = [q for q in x if g[q]["loaded"]], [q for q in x if not g[q]["loaded"]]
            print(f"     {name}: right on loaded nights " + ", ".join(f"{a} {sum(g[q][a][1] for q in full)}" for a in ARMS) + f" of {len(full)}; false names " + ", ".join(f"{a} {sum(g[q][a][0] for q in bare)}" for a in ARMS) + f" of {len(bare)}")
        used = [q["station"] is not None for _, _, q in first[place]]
        print(f"     the station's speed in hand in {sum(used) / len(used):.0%} of {len(used)} hours")


def after(folder, areas):
    areas, old = places(areas), taught(folder)
    for name, hrs, learn in (("November and April", fresh(folder)["Colorado"], old), ("section 58's nights", old, None)):
        g, n = grade(hrs, areas, learn)[0], by_night(hrs)
        size = {q: sum(h["snow"] for h in n[q]) for q in g}
        for label, lo, hi in (("under 3 inches", 0, 3), ("3 inches or more", 3, 999), ("6 inches or more", 6, 999), ("all", 0, 999)):
            x = [q for q in g if lo <= size[q] < hi]
            full, bare = [q for q in x if g[q]["loaded"]], [q for q in x if not g[q]["loaded"]]
            up, down = (sum(g[q][a][1] > g[q][b][1] for q in x) for a, b in (("speed", "hrrr"), ("hrrr", "speed")))
            d, _, lo90, hi90 = differ(g, x, "speed", "hrrr")
            print(f"{name}, {label}: {len(x)} nights; loaded, right " + ", ".join(f"{a} {sum(g[q][a][1] for q in full)}" for a in ARMS) + f" of {len(full)}; false names " + ", ".join(f"{a} {sum(g[q][a][0] for q in bare)}" for a in ARMS)
                  + f" of {len(bare)}; the speed turned {up} wrong nights right and {down} right ones wrong, {100 * d:+.1f} points ({100 * lo90:+.1f} to {100 * hi90:+.1f})")


def count(folder, areas):
    for place, hrs in fresh(folder).items():
        n = by_night(hrs)
        print(place, len(n), "storm nights,", len(spells({d for _, d in n})), "spells,", {k: sum(m == k for m, _ in n) for k in {k for k, _ in n}}, "hours in hand", sum(q["station"] is not None for *_, q in hrs), "of", len(hrs))


def made_up(folder, areas):
    """Every station made from HRRR at the hours the real ones report. The true wind is HRRR's with a night's own factor; a good summit station has it jostled 20%, a useless one a factor of its own, and one
    is good but reads HRRR's nights 1.35 times too strong throughout (then raising HRRR does as well)."""
    rows, sat = w.stations(folder / "stations_fresh_all.csv.gz"), west.readings(folder)
    old, new = winds(folder / "hrrr_00z_fresh.csv.gz"), winds(folder / "hrrr_06z_fresh.csv.gz")
    win = winds(folder / "hrrr_00z.csv.gz"), winds(folder / "hrrr_06z.csv.gz")
    for kind in ("good", "useless", "only stronger"):
        rng, swap = random.Random(59), {}
        for hills, (a, b), real in ((COLORADO, (old, new), {s: ended(rows[s]) for v in COLORADO.values() for s in v[:2]}), (UTAH, win, sat)):
            for k, (s, h, by, swing, _) in hills.items():
                if k == "snowbird":
                    continue                                                      # its two stations are Alta's two
                for night in feed(a, b, k, by, swing, hills is COLORADO).values():
                    true, own = (2 ** rng.gauss(0, 0.7) for _ in range(2))
                    for q in night:
                        for i in (s, h):
                            if q["t"] in real[i]:
                                f = 1.35 if kind == "only stronger" else own if kind == "useless" and i == s else true
                                swap.setdefault(i, {})[q["t"]] = {"mph": q["hrrr"][0] * f * rng.uniform(0.8, 1.2), "dir": (q["hrrr"][1] + rng.gauss(0, 20)) % 360}
        print(f"MADE UP, a {kind} summit station")
        read(folder, areas, swap)


if __name__ == "__main__":
    {"after": after, "count": count, "read": read, "try": made_up}[sys.argv[1]](pathlib.Path(sys.argv[2]), sys.argv[3])
