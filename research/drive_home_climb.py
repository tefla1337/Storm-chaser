#!/usr/bin/env python3
"""The drive home: one change at a time to app_drive.road(up=False), scored as research/PLAN.md section 24 fixes.

  python3 research/drive_home_climb.py CACHE_DIR                  tuning days: the start, and the climb through TRIES
  python3 research/drive_home_climb.py CACHE_DIR --set-aside      then the start and the rule kept, on the days set aside. Once.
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


def rows(parts, cache):
    """One dict per sensor and hour with a 2 am forecast, a reading of about 3 am and the pavement's state at the time, as drive_check.py counts them."""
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
                    if states and s in read:
                        snowy = 2 * sum(y in ad.SLICK for y in states) >= len(states)
                        out.append({"part": part, "day": day, "spot": s, "f": f, "truth": "snow" if snowy else "dry" if max(states, key=states.count) == "Dry" else "wet",
                                    "hrrr": hrrr, "temp": temp, "nbm": nbm, "read": read[s]})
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


INPUTS = ("hrrr", "temp", "nbm", "read", "spot", "f")            # what a rule may see
# (name, why, rules): a grid of up to three values is one try, the best by score counts. In the order tried; filled in after PLAN 24 was checked
TRIES = []


def blind(rule):
    return lambda r: rule({k: r[k] for k in INPUTS})


def climb(rs, tries, say=print):
    """The rule kept at the end and its name. Stops after five tries in a row that fail."""
    best, name, failed = start, "start", 0
    for n, (what, why, grid) in enumerate(tries[:15], 1):
        if failed == 5:
            say(f"stopped before {what}: five in a row without a gain")
            break
        value, rule = max(((k, blind(x)) for k, x in grid.items()), key=lambda x: score(rs, x[1]))
        gain, sure, parts = compare(rs, best, rule)
        hours = [r["truth"] == "snow" for r in rs if rule(r) == "snow"]
        right = sum(hours) / max(1, len(hours))
        passed = gain >= LEAST and sure >= SURE and sum(g > 0 for g in parts.values()) >= 2 and min(parts.values()) >= -0.02 and right >= 0.7
        say(f"{n}. {what} [{value}]: score {score(rs, rule):.3f}, gain {gain:+.3f}, above zero in {sure:.0%} of redraws, " + ", ".join(f"{p} {g:+.3f}" for p, g in parts.items()) + f", likely right {right:.0%} of {len(hours)}: {'KEPT' if passed else 'no'}")
        best, name, failed = (rule, f"{n}. {what} [{value}]", 0) if passed else (best, name, failed + 1)
    return best, name


def main():
    cache = pathlib.Path(sys.argv[1])
    rs = rows(TUNE, cache)
    print(len({r["day"] for r in rs}), "days,", len({r["day"] for r in rs if r["truth"] == "snow"}), "with a snowy road at home time,", len(set(storms(rs).values())), "blocks")
    show("start", rs, start)
    best, name = climb(rs, TRIES)
    if best is start:
        sys.exit("nothing kept: the days set aside stay unread")
    show(name, rs, best)
    if "--set-aside" in sys.argv:
        rs = rows(ASIDE, cache.parent / "w24")
        print("\nSET ASIDE:", len({r["day"] for r in rs}), "days,", len({r["day"] for r in rs if r["truth"] == "snow"}), "with a snowy road at home time")
        show("start", rs, start)
        c = show(name, rs, best)
        gain, sure, _ = compare(rs, start, best)
        right = c["snow"]["snow"] / max(1, sum(c["snow"].values()))
        print(f"gain {gain:+.3f}, above zero in {sure:.0%} of redraws, likely right {right:.0%}: {'PROPOSED' if gain > 0 and sure >= 0.9 and right >= 0.65 else 'NOT SHOWN'}")


if __name__ == "__main__":
    main()
