#!/usr/bin/env python3
"""What the charts on a card of the app's story show, in words, for whoever writes the card (pipeline/SCAN.md, "Overall, its shape").

  python3 pipeline/story_charts.py [--from FOLDER]                 every storm ahead that has a number of ours, with the days the page counts it over (read_kit.py runs this)
  python3 pipeline/story_charts.py FIRST LAST [FIRST LAST ...]     these days and their reports, whatever our numbers cover: a storm with no number yet, or whose mornings changed in this update
  --from   a folder with app.json, lows.json and radar.json (else branch `site`, data/, as last fetched)

Needs only Python and git. It prints what v2/story.js draws, by the same rules (its functions are named here), so that words and chart agree:
  lows        lowsFig(): the time the two ensembles are furthest apart on the low, the share of runs in each place, and where each main run has it
  mornings    morningsFig(): each model's average, a report morning at a time, at Alta and Jackson
  runs        the violin's "middle half" of the European and American runs, and each model's average, over the same mornings
The last two cover the report mornings of our number for that storm at each place, as on the page; with no number yet, the reports of the days asked for (and the page draws neither).
Our numbers are the published page's: one logged since moves the page's charts only if it covers other mornings.
Nothing here moves a number of ours: these are the models' own.
"""
import argparse
import datetime as dt
import json
import math
import pathlib
import subprocess
import sys
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = dt.timedelta(days=1)
ZONES = (                                     # story.js ZONES, by the state lines
    (("north of Utah", lambda x: x and x[1] > 42), ("level with Utah and Colorado", lambda x: x and 37 <= x[1] <= 42), ("south of Utah and Colorado", lambda x: x and x[1] < 37)),
    (("west of Utah", lambda x: x and x[0] < -114), ("over or in line with Utah", lambda x: x and -114 <= x[0] <= -109), ("east of Utah", lambda x: x and x[0] > -109)))
NONE = ("no closed low over the West", lambda x: not x)
PLACES, MIX = {"CLN": "Alta/Snowbird", "JHRV": "Jackson Hole"}, ("European", "American")


def when(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))


def midnight(day):
    return dt.datetime.combine(day, dt.time(0), MT).astimezone(dt.timezone.utc)


def share(m, i, f):
    return sum(1 for x in m["at"][i] if f(x)) / m["n"]


def apart(lows, i):
    """lowApart(): (0 the same to 1 nothing in common, the places it is told by)."""
    a, b = lows["models"].values()
    return max(((sum(abs(share(a, i, f) - share(b, i, f)) for _, f in (*z, NONE)) / 2, (*z, NONE)) for z in ZONES), key=lambda x: x[0])


def low_at(lows, first, last):
    """lowAt() over the days it falls and the half day before (forks()): the step, or None when they agree or there is no low to speak of."""
    at = lambda i: when(lows["run"]) + dt.timedelta(hours=lows["hours"][i])  # noqa: E731
    ok = [i for i in range(len(lows["hours"])) if midnight(first) - DAY / 2 <= at(i) <= midnight(last + DAY) and all(share(m, i, bool) >= .25 for m in lows["models"].values())]
    most = max((apart(lows, i)[0] for i in ok), default=0)
    return None if most < .2 else next(i for i in ok if apart(lows, i)[0] >= .8 * most)


def where(x):
    """whereLow(), and the spot itself: a page gives miles from Alta, a sentence wants the place."""
    if not x:
        return "no closed low here"
    n, e = (x[1] - 40.59) * 69, (x[0] + 111.64) * 69 * math.cos(math.radians(40.6))
    far = math.floor(math.hypot(n, e) / 25 + .5) * 25
    way = ("north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest")[math.floor(math.degrees(math.atan2(e, n)) / 45 + .5) % 8]
    return ("over Alta" if far < 50 else f"{far} miles {way} of Alta") + f" ({x[1]:.1f} N, {-x[0]:.1f} W)"


def lows_say(lows, first, last, now):
    z = f"{when(lows['run']):%Hz} {when(lows['run']).month}/{when(lows['run']).day}"
    if now - when(lows["run"]) >= 1.5 * DAY:
        return [f"lows ({z}): nothing to draw, the page drops a run a day and a half old"]
    i = low_at(lows, first, last)
    if i is None:
        return [f"lows ({z}): nothing to draw. The European and American runs agree on the low, or too few have one: don't name it."]
    t = (when(lows["run"]) + dt.timedelta(hours=lows["hours"][i])).astimezone(MT)
    out = [f"lows ({z}): where each model has the low at {t.hour % 12 or 12} {'am' if t.hour < 12 else 'pm'} {t:%A}, {t:%B} {t.day}"]
    for name, m in lows["models"].items():
        out.append(f"  {name}, {m['n']} runs: " + ", ".join(f"{100 * share(m, i, f):.0f}% {k}" for k, f in apart(lows, i)[1]) + f". Its main run: {where(m['one'][i])}")
    return out


def steps(run, first, last):
    """The chart's six-hour steps for report mornings first to last (charts.js over()), or None when the run doesn't cover them."""
    a, b = (math.floor((dt.datetime.combine(d, dt.time(12), dt.timezone.utc) - when(run)).total_seconds() / 21600 + .5) for d in (first - DAY, last))
    return (max(0, a), b) if b <= 60 and b > max(0, a) else None


def pooled(sets, q):
    """charts.js share(): each ensemble counts the same, whatever its size."""
    every, total = sorted((x, 1 / len(v) / len(sets)) for v in sets for x in v), 0
    for x, w in every:
        total += w
        if total >= q - 1e-9:
            return x


def first_morning(app):
    """firstMorning(): today's report until noon, then tomorrow's."""
    made = when(app["made"]).astimezone(MT)
    return made.date() + DAY * (made.hour >= 12)


def falls(storm, calls, fell):
    """fallsOn() in pages.js: the days its snow falls on, without the ends that hold under 15% of it. calls: [(site, number)]; fell: {site: {morning: inches}}."""
    by, seen, start = {}, set(), dt.date.fromisoformat(storm["from"])

    def add(d, v):
        by[d] = by.get(d, 0) + v
    for site, k in calls:
        first, m, left = dt.date.fromisoformat(k["first"]), dt.date.fromisoformat(k["last"]), []
        while m >= start:
            if m in fell[site]:
                if (site, m) not in seen:
                    add(m - DAY, fell[site][m])
            elif m >= first:
                left.append(m - DAY)
            seen.add((site, m))
            m -= DAY
        if k.get("split"):
            for p in k["split"]:
                d = when(p["at"]).astimezone(MT).date()
                if d in left:
                    add(d, p["in"])
        else:
            rest = k["ml"] if k.get("before") or not k.get("left") or k["left"].get("gap") else k["left"]["in"]
            for d in left:
                add(d, rest / len(left))
    a, b, spare = start - DAY, dt.date.fromisoformat(storm["to"]) - DAY, .15 * sum(by.values())
    while spare > 0 and a < b:
        p, q = by.get(a, 0), by.get(b, 0)
        if min(p, q) >= spare:
            break
        spare -= min(p, q)
        a, b = (a + DAY, b) if p <= q else (a, b - DAY)
    return a, b


def to_come(k):
    """toCome() in charts.js: a storm already falling goes by its newest number, the one for the mornings left."""
    return {**k, **k["rest"], "rest": None, "left": None, "before": True} if k.get("rest") else k


def storms(app):
    """findStorms(): [(first and last day it falls, {place: (first, last report morning still to come)})] of the storms ahead."""
    day1, every, out = first_morning(app), app["storms"], []
    d = dt.date.fromisoformat
    shared = lambda k, s: max(0, (min(d(k["last"]), d(s["last"])) - max(d(k["first"]), d(s["first"]))).days + 1)  # noqa: E731
    fell = {c: {d(x["d"]): x["in"] for x in s["fell"]["days"] if x.get("in") is not None} for c, s in app["sites"].items()}
    for s in every:
        calls = [(c, k) for c in s["sites"] for k in map(to_come, app["sites"][c]["calls"]) if k["first"] <= s["to"] and k["last"] >= s["from"]
                 and not any(o is not s and c in o["sites"] and shared(k, o) > shared(k, s) for o in every)]
        calls.sort(key=lambda x: -x[1]["ml"])
        if d(s["last"]) >= day1 and calls:
            mine = {}
            for c, k in calls:
                if d(k["last"]) >= day1:
                    mine.setdefault(c, (max(d(k["first"]), day1), d(k["last"])))
            out.append((falls(s, calls, fell), mine))
    return out


def models_say(radar, first, last, mine):
    names = list(radar["members"])
    runs = sorted(set.intersection(*(set(radar["runs"].get(n, {})) for n in names)), reverse=True)
    if not runs:
        return ["runs, mornings: nothing to draw. No run that all three ensembles share."]
    t, asked = runs[0], (first + DAY, last + DAY)
    out = [f"runs, mornings ({when(t):%Hz} {when(t).month}/{when(t).day}): new snow on the 5 am reports, inches"]
    for c, place in PLACES.items():
        a, b = mine.get(c) or asked
        if not steps(t, a, b):
            out.append(f"  {place}: nothing to draw, the newest run doesn't cover those mornings")
            continue

        def fell(n, d, e):
            i, k = steps(t, d, e)
            return [(m[k] - m[i]) / 10 for m in radar["runs"][n][t][c]]
        whole = {n: fell(n, a, b) for n in names}
        half = [math.floor(pooled([whole[n] for n in MIX], q) + .5) for q in (.25, .75)]
        out.append(f"  {place}: the European and American runs' middle half {half[0]} to {half[1]}\"" + ("" if c in mine else ". No number of ours for these mornings yet: without one the page draws neither chart here") + (". One morning: no `mornings` chart" if a == b else ""))
        for n in names:
            each = [(d, fell(n, d, d) if steps(t, d, d) else None) for d in (a + DAY * k for k in range((b - a).days + 1))]
            out.append(f"    {n:12} average {sum(whole[n]) / len(whole[n]):4.1f}\": " + ", ".join(f"{d:%a} {d.month}/{d.day} " + (f"{sum(v) / len(v):.1f}" if v else "over") for d, v in each))
    return out


def say(first, last, read, mine, made):
    out = [f"SNOW FALLING {first:%a} {first.month}/{first.day} to {last:%a} {last.month}/{last.day}"]
    for name, f in (("lows", lambda j: lows_say(j, first, last, made)), ("radar", lambda j: models_say(j, first, last, mine))):
        try:
            out += f(json.loads(read(name)))
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError, IndexError) as e:
            out.append(f"{name}.json can't be read ({type(e).__name__}): don't name {'lows' if name == 'lows' else 'runs or mornings'}, and say so in Data gaps")
    return out


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("days", nargs="*", type=dt.date.fromisoformat, metavar="YYYY-MM-DD")
    ap.add_argument("--from", dest="folder", type=pathlib.Path)
    o = ap.parse_args(argv)
    pairs = list(zip(o.days[::2], o.days[1::2]))
    if len(o.days) % 2 or any(b < a for a, b in pairs):
        ap.error("days come in pairs, the first day and the last")
    read = (lambda n: (o.folder / f"{n}.json").read_text(encoding="utf-8")) if o.folder else (  # noqa: E731
        lambda n: subprocess.run(["git", "show", f"origin/site:data/{n}.json"], cwd=ROOT, check=True, capture_output=True, encoding="utf-8").stdout)
    now, ahead = now or dt.datetime.now(dt.timezone.utc), []
    try:
        ahead = storms(json.loads(read("app")))
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as e:
        print(f"our own numbers can't be read off the page ({type(e).__name__}): give the days yourself")
    if pairs:
        numbered = lambda a, b: {c for (x, y), mine in ahead if x <= b and y >= a for c in mine}  # noqa: E731
        ahead = [((a, b), {c: (a + DAY, b + DAY) for c in numbered(a, b)}) for a, b in pairs]
    print("\n\n".join("\n".join(say(a, b, read, mine, now)) for (a, b), mine in ahead) or "No storm ahead with a number of ours: `days`, or the map alone.")


if __name__ == "__main__":
    main()
