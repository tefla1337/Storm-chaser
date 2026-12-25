#!/usr/bin/env python3
"""The drive home: one change at a time to app_drive.road(up=False), scored as research/PLAN.md section 27 fixes.

  python3 research/drive_home_climb.py CACHE_DIR                  tuning days: the start, and the climb through TRIES
  python3 research/drive_home_climb.py CACHE_DIR --set-aside      then the start and the rule kept, on the days set aside. Once.
  ... --late                                                      part 2: the same with a mid-morning pavement reading
CACHE_DIR holds drive_check.py's forecasts, one file a day (the days set aside in w24 beside it); this script never fetches one, only the pavement readings (kept beside them).
"""
import collections
import csv
import datetime as dt
import io
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import drive_check as dc  # noqa: E402

ad, H = dc.ad, dc.H
TUNE = [("A", dt.date(2025, 12, 1), dt.date(2026, 3, 7)), ("B", dt.date(2026, 11, 10), dt.date(2026, 12, 23)),
        ("C", dt.date(2024, 12, 5), dt.date(2025, 2, 28))]
ASIDE = [("D", dt.date(2023, 12, 1), dt.date(2024, 2, 29))]
# points an hour earns: snowy pavement, other pavement. "wet", "clear" and "unknown" earn nothing
POINTS = {"snow": (1, -7 / 6), "maybe": (1 / 2, -1 / 6)}
LEADS = (11, 12, 13)           # noon to 3 pm, from the 2 am runs
LEAST, SURE, DRAWS = 0.02, 0.95, 4000


def pavement(first, last, cache):
    path = cache / f"pavement-{first}-{last}.csv"
    if not path.exists():
        span = [("sts", f"{first}T07:00Z"), ("ets", f"{last + dt.timedelta(1)}T07:00Z")]
        got = dc.ask("rwis.py", [("network", "CO_RWIS"), ("what", "txt"), ("tz", "UTC"), ("delim", "comma"), ("vars", "tfs0"), ("vars", "tfs0_text"), *span] + [("stations", s) for s in dc.SENSORS])
        out = io.StringIO()
        w = csv.DictWriter(out, ["station", "obtime", "tfs0", "tfs0_text"], extrasaction="ignore")
        w.writeheader()
        w.writerows(got)
        path.write_text(out.getvalue())
    return list(csv.DictReader(path.open()))


def rows(parts, cache, late=False):
    """One dict per sensor and hour with a 2 am forecast, a reading of about 3 am and the pavement's state at the time, as drive_check.py counts them. late: only those with a reading of about 10 am too (part 2)."""
    out = []
    for part, first, last in parts:
        seen, table = collections.defaultdict(list), collections.defaultdict(list)
        for r in pavement(first, last, cache):
            if r["tfs0_text"]:
                seen[r["station"], r["obtime"][:13]].append(r["tfs0_text"])
                table[r["obtime"][:10]].append(r)
        for n in range((last - first).days + 1):
            day = first + dt.timedelta(n)
            if not (path := cache / f"{day}.json").exists():
                print(f"{day} left out: no forecast held")
                continue
            x, run = json.loads(path.read_text()), ad.at(day, dt.time(2))
            text = "station,obtime,tfs0,tfs0_text\n" + "".join(f"{r['station']},{r['obtime']},{r['tfs0']},{r['tfs0_text']}\n" for r in table[f"{run:%Y-%m-%d}"])
            read = {s: y for s, y in ad.pavement(text, run + dt.timedelta(minutes=55)).items() if y["at"] >= ad.am.iso(run - H)}
            then = ad.pavement(text, run + 8.5 * H)                    # the newest reading up to 10:30 am
            then = {s: y for s, y in then.items() if y["at"] >= ad.am.iso(run + 7.5 * H)}
            for f in LEADS:
                for s in dc.SENSORS:
                    states = seen.get((s, f"{run + (f - 1) * H:%Y-%m-%d %H}"))
                    try:
                        hrrr = [0.0] + [x["hrrr"][f"{g}"][s][0] for g in range(1, f + 1)]
                        temp = [x["hrrr"][f"{g}"][s][1] for g in range(1, f + 1)]
                        nbm = [x["nbm"][f"{g}"][s] for g in range(1, f + 1)]
                        if None in nbm:
                            raise KeyError
                    except (KeyError, TypeError):
                        continue
                    temp = [round(t) for t in temp]                                        # whole degrees, as app_drive.hour() gives them
                    if states and s in read and (not late or s in then):
                        snowy = 2 * sum(y in ad.SLICK for y in states) >= len(states)
                        out.append({"part": part, "day": day, "spot": s, "f": f, "truth": "snow" if snowy else "dry" if max(states, key=states.count) == "Dry" else "wet",
                                    "hrrr": hrrr, "temp": temp, "nbm": nbm, "read": read[s], "late": then.get(s)})
    return out


def snow(r, hours):
    """(HRRR's, NBM's) inches in the last so many hours of the row, to the hundredth, as the page has them."""
    return round(max(0.0, r["hrrr"][-1] - r["hrrr"][max(0, len(r["hrrr"]) - 1 - hours)]), 2), round(sum(r["nbm"][-hours:]), 2)


def start(r, hours=3):
    """app_drive.road(up=False) itself."""
    h, n = snow(r, hours)
    return ad.road({"last3": h, "both3": min(h, n), "most3": max(h, n), "nbm": n, "temp": r["temp"][-1]}, [], True, False)


def earned(level, truth):
    return POINTS[level][truth != "snow"] if level in POINTS else 0


def storms(rs):
    """{day: block}: a block is a run of days in a row on which any sensor was snowy at home time; every other day is its own."""
    snowy, out, n = {r["day"] for r in rs if r["truth"] == "snow"}, {}, 0
    for d in sorted({r["day"] for r in rs}):
        n += not (d in snowy and d - dt.timedelta(1) in snowy)
        out[d] = n
    return out


def score(rs, rule):
    return sum(earned(rule(r), r["truth"]) for r in rs) / max(1, sum(r["truth"] == "snow" for r in rs))


def compare(rs, old, new):
    """(gain, share of resampled seasons in which it is above zero, gain in each part)."""
    block, by = storms(rs), collections.defaultdict(lambda: [0.0, 0])
    for r in rs:
        by[block[r["day"]]][0] += earned(new(r), r["truth"]) - earned(old(r), r["truth"])
        by[block[r["day"]]][1] += r["truth"] == "snow"
    v, dice = list(by.values()), random.Random(24)
    up = 0
    for _ in range(DRAWS):
        up += sum(x[0] for x in dice.choices(v, k=len(v))) > 0
    return score(rs, new) - score(rs, old), up / DRAWS, {p: score(x, new) - score(x, old) for p in sorted({r["part"] for r in rs}) for x in [[r for r in rs if r["part"] == p]]}


def show(name, rs, rule):
    c = collections.defaultdict(collections.Counter)
    for r in rs:
        c[rule(r)][r["truth"]] += 1
    whole = sum(x["snow"] for x in c.values())
    print(f"{name}: score {score(rs, rule):.3f}")
    for k in ("snow", "maybe", "wet", "clear", "unknown"):
        if n := sum(c[k].values()):
            print(f"    {k:6}{n:5} hours: " + ", ".join(f"{t} {c[k][t]} ({c[k][t] / n:.0%})" for t in ("snow", "wet", "dry")) + f"; {c[k]['snow'] / max(whole, 1):.0%} of all snowy hours")
    return c


INPUTS = ("hrrr", "temp", "nbm", "read", "spot", "f", "late")    # what a rule may see
SLICK = dc.ad.SLICK
air = lambda r: r["temp"][-1]  # noqa: E731
mean = lambda r, hours=3: sum(snow(r, hours)) / 2  # noqa: E731
slick = lambda r: r["read"]["state"] in SLICK  # noqa: E731


def lift(test, level, over=("maybe", "wet", "clear", "unknown")):
    """The rule so far, but `level` where the test holds and the rule said one of `over`. {value: rule so far -> rule} is what a try is made of."""
    return lambda old: lambda r: level if (said := old(r)) in over and test(r) else said


def index(r, credit):
    """New snow that can lie on the road: the models' average over three hours, all of it at 20 F or below and less as the air warms, plus a credit in cold air for a road snowy at 3 am."""
    return mean(r) * max(0.3, min(1, 1 - 0.08 * (air(r) - 20))) + credit * (slick(r) and air(r) <= 25)


def summed(r, credit, likely=0.5, possible=0.2):
    n = index(r, credit)
    return "snow" if n >= likely else "maybe" if n >= possible else "wet" if max(snow(r, 3)) >= dc.ad.SOME else "clear"


# (name, why, {value: change}): a grid of up to three values is one try, the best by score counts. In the order tried; filled in after PLAN 27 was checked
TRIES = [
    ("likely when the two models' average is enough", "asking both models for 0.5\" throws away hours where one has much and the other a little less",
     {x: (lambda x: lift(lambda r: mean(r) >= x and air(r) <= 25, "snow"))(x) for x in (0.5, 0.6, 0.7)}),
    ("likely on a road already snowy at 3 am, with less new snow", "a cold road that starts snowy needs little to stay so",
     {x: (lambda x: lift(lambda r: slick(r) and mean(r) >= x and air(r) <= 20, "snow"))(x) for x in (0.2, 0.3, 0.4)}),
    ("possible on a road snowy at 3 am with a little new snow, in cold air", "the misses under wet and clear are nearly all roads that were snowy before dawn",
     {x: (lambda x: lift(lambda r: slick(r) and mean(r) >= x and air(r) <= 20, "maybe", ("wet", "clear", "unknown")))(x) for x in (0.02, 0.05, 0.1)}),
    ("possible only in air at some F or colder, unless the road was snowy at 3 am", "by afternoon, sun and salt clear a dry-start road that is near freezing",
     {x: (lambda x: lift(lambda r: not slick(r) and air(r) > x, "wet", ("maybe",)))(x) for x in (20, 25, 30)}),
    ("one sum for snow, cold and the 3 am road: likely from 0.5, possible from 0.2", "the three work together: warmer air needs more snow, a snowy start needs less, and steps at one temperature lose that",
     {x: (lambda x: lambda old: lambda r: summed(r, x))(x) for x in (0.05, 0.1, 0.15)}),
]


def blind(rule):
    return lambda r: rule({k: r[k] for k in INPUTS})            # no truth, day or part; "late" is None in part 1


# Part 2: the rule may use r["late"], the reading of about 10 am
def going_up(r):
    """app_drive.road(up=True) with the later reading and HRRR's three hours of snow."""
    h, n = snow(r, 3)
    return ad.road({"last3": h, "both3": min(h, n), "most3": max(h, n), "nbm": n, "temp": air(r)}, [r["late"]], True, True)


still = lambda r: r["late"]["state"] in SLICK  # noqa: E731
pave = lambda r, x: r["late"]["temp"] is not None and r["late"]["temp"] <= x  # noqa: E731


DOWN = {"snow": "maybe", "maybe": "wet"}


def lower(test):
    """The rule so far, one step down where the test holds: likely to possible, possible to wet."""
    return lambda old: lambda r: DOWN.get(old(r), old(r)) if test(r) else old(r)


LATE = [
    ("the drive up's own rule", "it already weighs a reading, its pavement temperature and the snow to come", {"": lambda old: going_up}),
    ("one step down where the road wasn't snowy at 10 am, unless the models average some snow", "a road still bare after a morning of snow is being kept clear; it takes much more to cover it by 3 pm",
     {x: (lambda x: lower(lambda r: not still(r) and mean(r) < x))(x) for x in (0.5, 1, 99)}),
    ("likely where the road was snowy at 10 am on pavement at 20 F or colder, with less new snow", "salt works poorly that cold, so what falls stays",
     {x: (lambda x: lift(lambda r: still(r) and pave(r, 20) and mean(r) >= x, "snow"))(x) for x in (0.2, 0.3, 0.4)}),
    ("likely where the road was snowy at 10 am and the models average enough, whatever the pavement", "a covered road with steady snow has no chance to clear",
     {x: (lambda x: lift(lambda r: still(r) and mean(r) >= x, "snow"))(x) for x in (0.5, 0.6, 0.7)}),
    ("possible where the road was snowy at 10 am on pavement at 25 F or colder, with a little new snow", "the snowy hours missed under wet and clear are these",
     {x: (lambda x: lift(lambda r: still(r) and pave(r, 25) and mean(r) >= x, "maybe", ("wet", "clear", "unknown")))(x) for x in (0.02, 0.05, 0.1)}),
    ("wet, not possible, where the pavement at 10 am was above 25 F and the models average little", "warm pavement melts light snow under the noon sun",
     {x: (lambda x: lift(lambda r: r["late"]["temp"] is not None and not pave(r, 25) and mean(r) < x, "wet", ("maybe",)))(x) for x in (0.2, 0.3, 0.4)}),
    ("likely where the road was snowy at 10 am: enough snow is less on colder pavement", "tries 3 and 4 as one line: the amount on pavement at 20 F or colder, 0.2\" more up to 25 F, 0.4\" more above",
     {x: (lambda x: lift(lambda r: still(r) and mean(r) >= x + (0 if pave(r, 20) else 0.2 if pave(r, 25) else 0.4), "snow"))(x) for x in (0.3, 0.4, 0.5)}),
    ("likely where the road was snowy at both 3 and 10 am, with enough snow", "a road snowy all morning is one the plows aren't winning",
     {x: (lambda x: lift(lambda r: still(r) and slick(r) and pave(r, 25) and mean(r) >= x, "snow"))(x) for x in (0.3, 0.4, 0.5)}),
    ("possible where the road was snowy at 10 am on pavement at 20 F or colder, in air that stays cold", "nothing melts it, new snow or not",
     {x: (lambda x: lift(lambda r: still(r) and pave(r, 20) and air(r) <= x, "maybe", ("wet", "clear", "unknown")))(x) for x in (10, 15, 20)}),
    ("possible, not likely, where the pavement at 10 am was above some F", "the sun has it by afternoon",
     {x: (lambda x: lift(lambda r: r["late"]["temp"] is not None and not pave(r, x) and mean(r) < 1, "maybe", ("snow",)))(x) for x in (25, 28, 30)}),
]


def climb(rs, tries, say=print):
    """The rule kept at the end and its name. Stops after five tries in a row that fail."""
    best, name, failed = start, "start", 0
    for n, (what, why, grid) in enumerate(tries[:15], 1):
        if failed == 5:
            say(f"stopped before {what}: five in a row without a gain")
            break
        value, rule = max(((k, blind(change(best))) for k, change in grid.items()), key=lambda x: score(rs, x[1]))
        gain, sure, parts = compare(rs, best, rule)
        hours = [r["truth"] == "snow" for r in rs if rule(r) == "snow"]
        right = sum(hours) / max(1, len(hours))
        passed = gain >= LEAST and sure >= SURE and sum(g > 0 for g in parts.values()) >= 2 and min(parts.values()) >= -0.02 and right >= 0.7
        say(f"{n}. {what} [{value}]: score {score(rs, rule):.3f}, gain {gain:+.3f}, above zero in {sure:.0%} of redraws, " + ", ".join(f"{p} {g:+.3f}" for p, g in parts.items()) + f", likely right {right:.0%} of {len(hours)}: {'KEPT' if passed else 'no'}")
        best, name, failed = (rule, f"{n}. {what} [{value}]", 0) if passed else (best, name, failed + 1)
    return best, name


def main():
    cache = pathlib.Path(sys.argv[1])
    late = "--late" in sys.argv
    rs = rows(TUNE, cache, late)
    print(len({r["day"] for r in rs}), "days,", len({r["day"] for r in rs if r["truth"] == "snow"}), "with a snowy road at home time,", len(set(storms(rs).values())), "blocks")
    show("start", rs, start)
    best, name = climb(rs, LATE if late else TRIES)
    if best is start:
        sys.exit("nothing kept: the days set aside stay unread")
    show(name, rs, best)
    if "--set-aside" in sys.argv:
        rs = rows(ASIDE, cache.parent / "w24", late)
        print("\nSET ASIDE:", len({r["day"] for r in rs}), "days,", len({r["day"] for r in rs if r["truth"] == "snow"}), "with a snowy road at home time")
        show("start", rs, start)
        c = show(name, rs, best)
        gain, sure, _ = compare(rs, start, best)
        right = c["snow"]["snow"] / max(1, sum(c["snow"].values()))
        print(f"gain {gain:+.3f}, above zero in {sure:.0%} of redraws, likely right {right:.0%}: {'PROPOSED' if gain > 0 and sure >= 0.9 and right >= 0.65 else 'NOT SHOWN'}")


if __name__ == "__main__":
    main()

# PART 1, 4 am (Dec 24 2026)
# 227 days, 50 with a snowy road at home time, 209 blocks
# start: score 0.240
#     snow    179 hours: snow 128 (72%), wet 38 (21%), dry 13 (7%); 34% of all snowy hours
#     maybe   399 hours: snow 131 (33%), wet 151 (38%), dry 117 (29%); 35% of all snowy hours
#     wet     721 hours: snow 72 (10%), wet 304 (42%), dry 345 (48%); 19% of all snowy hours
#     clear  6049 hours: snow 41 (1%), wet 833 (14%), dry 5175 (86%); 11% of all snowy hours
# 1. likely when the two models' average is enough [0.7]: score 0.242, gain +0.002, above zero in 58% of redraws, A +0.008, B +0.006, C -0.004, likely right 72% of 193: no
# 2. likely on a road already snowy at 3 am, with less new snow [0.4]: score 0.224, gain -0.016, above zero in 21% of redraws, A -0.059, B -0.006, C +0.012, likely right 68% of 241: no
# 3. possible on a road snowy at 3 am with a little new snow, in cold air [0.1]: score 0.253, gain +0.013, above zero in 91% of redraws, A +0.001, B +0.008, C +0.023, likely right 72% of 179: no
# 4. possible only in air at some F or colder, unless the road was snowy at 3 am [30]: score 0.238, gain -0.002, above zero in 37% of redraws, A +0.004, B -0.019, C +0.002, likely right 72% of 179: no
# 5. one sum for snow, cold and the 3 am road: likely from 0.5, possible from 0.2 [0.05]: score 0.254, gain +0.014, above zero in 64% of redraws, A +0.010, B +0.060, C -0.005, likely right 70% of 268: no

# PART 2, a second look at 11:30 am (Dec 25 2026), with the set-aside winter read once
# 225 days, 50 with a snowy road at home time, 207 blocks
# start: score 0.235
#     snow    177 hours: snow 126 (71%), wet 38 (21%), dry 13 (7%); 34% of all snowy hours
#     maybe   398 hours: snow 130 (33%), wet 151 (38%), dry 117 (29%); 35% of all snowy hours
#     wet     718 hours: snow 72 (10%), wet 301 (42%), dry 345 (48%); 20% of all snowy hours
#     clear  5979 hours: snow 41 (1%), wet 818 (14%), dry 5120 (86%); 11% of all snowy hours
# 1. the drive up's own rule []: score -1.102, gain -1.337, above zero in 0% of redraws, A -1.266, B -1.021, C -1.548, likely right 35% of 921: no
# 2. one step down where the road wasn't snowy at 10 am, unless the models average some snow [1]: score 0.345, gain +0.110, above zero in 100% of redraws, A +0.157, B +0.068, C +0.095, likely right 81% of 146: KEPT
# 3. likely where the road was snowy at 10 am on pavement at 20 F or colder, with less new snow [0.3]: score 0.364, gain +0.019, above zero in 86% of redraws, A +0.012, B +0.043, C +0.013, likely right 79% of 207: no
# 4. likely where the road was snowy at 10 am and the models average enough, whatever the pavement [0.5]: score 0.370, gain +0.025, above zero in 81% of redraws, A +0.071, B +0.043, C -0.019, likely right 78% of 228: no
# 5. possible where the road was snowy at 10 am on pavement at 25 F or colder, with a little new snow [0.05]: score 0.377, gain +0.032, above zero in 98% of redraws, A +0.011, B +0.004, C +0.062, likely right 81% of 146: KEPT
# 6. wet, not possible, where the pavement at 10 am was above 25 F and the models average little [0.3]: score 0.379, gain +0.002, above zero in 95% of redraws, A +0.003, B +0.002, C +0.001, likely right 81% of 146: no
# 7. likely where the road was snowy at 10 am: enough snow is less on colder pavement [0.3]: score 0.397, gain +0.020, above zero in 75% of redraws, A +0.052, B +0.068, C -0.028, likely right 77% of 257: no
# 8. likely where the road was snowy at both 3 and 10 am, with enough snow [0.5]: score 0.393, gain +0.016, above zero in 99% of redraws, A +0.008, B +0.019, C +0.021, likely right 81% of 176: no
# 9. possible where the road was snowy at 10 am on pavement at 20 F or colder, in air that stays cold [10]: score 0.375, gain -0.002, above zero in 41% of redraws, A -0.001, B +0.016, C -0.011, likely right 81% of 146: no
# 10. possible, not likely, where the pavement at 10 am was above some F [25]: score 0.388, gain +0.011, above zero in 98% of redraws, A +0.028, B +0.000, C +0.003, likely right 83% of 139: no
# 5. possible where the road was snowy at 10 am on pavement at 25 F or colder, with a little new snow [0.05]: score 0.377
#     snow    146 hours: snow 118 (81%), wet 27 (18%), dry 1 (1%); 32% of all snowy hours
#     maybe   365 hours: snow 172 (47%), wet 150 (41%), dry 43 (12%); 47% of all snowy hours
#     wet     783 hours: snow 39 (5%), wet 313 (40%), dry 431 (55%); 11% of all snowy hours
#     clear  5978 hours: snow 40 (1%), wet 818 (14%), dry 5120 (86%); 11% of all snowy hours
# SET ASIDE: 70 days, 16 with a snowy road at home time
# start: score 0.198
#     snow     79 hours: snow 54 (68%), wet 20 (25%), dry 5 (6%); 43% of all snowy hours
#     maybe   106 hours: snow 27 (25%), wet 51 (48%), dry 28 (26%); 21% of all snowy hours
#     wet     205 hours: snow 28 (14%), wet 99 (48%), dry 78 (38%); 22% of all snowy hours
#     clear  1386 hours: snow 18 (1%), wet 358 (26%), dry 1010 (73%); 14% of all snowy hours
# 5. possible where the road was snowy at 10 am on pavement at 25 F or colder, with a little new snow [0.05]: score 0.430
#     snow     67 hours: snow 54 (81%), wet 10 (15%), dry 3 (4%); 43% of all snowy hours
#     maybe    89 hours: snow 46 (52%), wet 32 (36%), dry 11 (12%); 36% of all snowy hours
#     wet     234 hours: snow 9 (4%), wet 128 (55%), dry 97 (41%); 7% of all snowy hours
#     clear  1386 hours: snow 18 (1%), wet 358 (26%), dry 1010 (73%); 14% of all snowy hours
# gain +0.232, above zero in 100% of redraws, likely right 81%: PROPOSED
