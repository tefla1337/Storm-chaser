#!/usr/bin/env python3
"""What the charts on a card of the app's story show, in words, for whoever writes the card (pipeline/SCAN.md, "Overall, its shape").

  python3 pipeline/story_charts.py FIRST LAST [FIRST LAST ...] [--from FOLDER]     a storm's days, as in its card's days line, one pair a storm
  --from   a folder with lows.json and radar.json (else branch `site`, data/, as last fetched)

Needs only Python and git. It prints what v2/story.js draws, by the same rules (its functions are named here), so that words and chart agree:
  lows        lowsFig(): the time the two ensembles are furthest apart on the low, the share of runs in each place, and where each main run has it
  mornings    morningsFig(): each model's average, a report morning at a time, at Alta and Jackson
  runs        the violin's "middle half" of the European and American runs, and each model's average, over the same mornings
The last two cover the report mornings of our newest number for that storm at each place, as on the page; with no number yet, the reports of the days asked for (and the page draws neither).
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


def lows_say(lows, first, last):
    z = f"{when(lows['run']):%Hz} {when(lows['run']).month}/{when(lows['run']).day}"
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


def ours(today):
    """{place: [(first, last report morning)]} of our standing numbers still to come."""
    sys.path.insert(0, str(ROOT / "pipeline"))
    import read_kit
    out = {}
    for site, a, b, _ in read_kit.windows(ROOT, today):
        out.setdefault(site, []).append((dt.date.fromisoformat(a), dt.date.fromisoformat(b)))
    return out


def models_say(radar, first, last, mine):
    names = list(radar["members"])
    runs = sorted(set.intersection(*(set(radar["runs"].get(n, {})) for n in names)), reverse=True)
    if not runs:
        return ["runs, mornings: nothing to draw. No run that all three ensembles share."]
    t, asked = runs[0], (first + DAY, last + DAY)
    out = [f"runs, mornings ({when(t):%Hz} {when(t).month}/{when(t).day}): new snow on the 5 am reports, inches"]
    for c, place in PLACES.items():
        both = lambda w: (min(w[1], asked[1]) - max(w[0], asked[0])).days  # noqa: E731
        near = max((w for w in mine.get(c, []) if both(w) >= 0), key=both, default=None)
        a, b = near or asked
        if not steps(t, a, b):
            out.append(f"  {place}: nothing to draw, the newest run doesn't cover those mornings")
            continue

        def fell(n, d, e):
            i, k = steps(t, d, e)
            return [(m[k] - m[i]) / 10 for m in radar["runs"][n][t][c]]
        whole = {n: fell(n, a, b) for n in names}
        half = [math.floor(pooled([whole[n] for n in MIX], q) + .5) for q in (.25, .75)]
        out.append(f"  {place}: the European and American runs' middle half {half[0]} to {half[1]}\"" + ("" if near else ". No number of ours for these mornings yet: without one the page draws neither chart here"))
        for n in names:
            each = [(d, fell(n, d, d) if steps(t, d, d) else None) for d in (a + DAY * k for k in range((b - a).days + 1))]
            out.append(f"    {n:12} average {sum(whole[n]) / len(whole[n]):4.1f}\": " + ", ".join(f"{d:%a} {d.month}/{d.day} " + (f"{sum(v) / len(v):.1f}" if v else "over") for d, v in each))
    return out


def say(first, last, read, mine):
    out = [f"SNOW FALLING {first:%a} {first.month}/{first.day} to {last:%a} {last.month}/{last.day}"]
    for name, f in (("lows", lambda j: lows_say(j, first, last)), ("radar", lambda j: models_say(j, first, last, mine))):
        try:
            out += f(json.loads(read(name)))
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError, IndexError) as e:
            out.append(f"{name}.json can't be read ({type(e).__name__}): don't name {'lows' if name == 'lows' else 'runs or mornings'}, and say so in Data gaps")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("days", nargs="+", type=dt.date.fromisoformat, metavar="YYYY-MM-DD")
    ap.add_argument("--from", dest="folder", type=pathlib.Path)
    o = ap.parse_args(argv)
    pairs = list(zip(o.days[::2], o.days[1::2]))
    if len(o.days) % 2 or any(b < a for a, b in pairs):
        ap.error("days come in pairs, the first day and the last")
    read = (lambda n: (o.folder / f"{n}.json").read_text()) if o.folder else (  # noqa: E731
        lambda n: subprocess.run(["git", "show", f"origin/site:data/{n}.json"], cwd=ROOT, check=True, capture_output=True, text=True).stdout)
    try:
        mine = ours(dt.datetime.now(MT).date())
    except Exception as e:  # noqa: BLE001  the charts can still be told
        mine = {}
        print(f"our own numbers can't be read ({type(e).__name__}: {e})")
    print("\n\n".join("\n".join(say(a, b, read, mine)) for a, b in pairs))


if __name__ == "__main__":
    main()
