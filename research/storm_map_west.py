#!/usr/bin/env python3
"""The storm maps' wind at Alta, Snowbird and Jackson on past storms, as research/storm_map_wind.py did Colorado's. Rules: research/PLAN.md §55; the result: research/backtest.md.

  python3 research/storm_map_west.py fetch DIR [seconds]   the stations' readings from NOAA's archive, 30 MB an hour of the whole country, read and thrown away but for five stations; about
                                                           half an hour in all, goes on where it stopped. DIR/west/YYYYMMDDHH.json. Needs netCDF4 and DIR/hrrr_00z.csv.gz (hrrr_storm_pull.py)
  python3 research/storm_map_west.py utah DIR              the University of Utah's 00z forecasts for Mt Baldy, January to March 2026: DIR/utah_00z.json
  python3 research/storm_map_west.py read DIR
  python3 research/storm_map_west.py turn DIR HILL SIDE ANGLE   question 8's one try of a lead, as SW -45, on November and April (hrrr_storm_pull.py DIR --fresh first); fetches what it needs
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import sys
import time

import storm_map_wind as s
from top_wind_winters import MT, redraws, size, weeks, winter

STATIONS = ("AMB", "HDP", "JHS", "ALT", "JHR")
LEAD, SIDES = 0.6, "N NE E SE S SW W NW".split()
HILLS = {"alta": "AMB", "snowbird": "HDP", "jackson": "JHS"}


def hours_wanted(fc):
    """Every second hour (even in UTC) that HRRR has snow in on a storm day at any of the three, of those days' lift hours, and of every lift day from January to March 2026 (Utah's forecast)."""
    out = {t for d, x in fc["alta-top"].items() if d >= dt.date(2026, 1, 1) for t in x if t.hour % 2 == 0 and t.astimezone(MT).hour in s.LIFT}
    for k in HILLS:
        for d, x in fc[k + "-top"].items():
            if len(x) >= 19 and sum(v[2] for v in x.values()) >= 1:
                out |= {t for t, v in x.items() if t.hour % 2 == 0 and (v[2] >= 0.02 or t.astimezone(MT).hour in s.LIFT)}
    return sorted(out)


def one(t):
    import summit_wind as sw
    for wait in (0, 5, 20):
        time.sleep(wait)
        status, rows, why = sw.read_hour(t)
        if status != "failed":
            break
    return t, status, [[r[k] for k in ("station", "time_utc", "mph", "gust_mph", "dir", "temp_f", "flags")] for r in rows if r["station"] in STATIONS], why


def fetch(folder, seconds=540):
    save(folder / "west", hours_wanted(s.forecasts(folder / "hrrr_00z.csv.gz")), seconds)


def save(out, want, seconds):
    end = time.time() + seconds
    out.mkdir(exist_ok=True)
    todo = [t for t in want if not (out / f"{t:%Y%m%d%H}.json").exists()]
    print(f"{len(want)} hours wanted, {len(todo)} to read", flush=True)
    with cf.ProcessPoolExecutor(4) as pool:
        while todo and time.time() < end:
            batch, todo = todo[:40], todo[40:]
            for t, status, rows, why in pool.map(one, batch):
                if status == "failed":
                    print(t, why)
                else:
                    (out / f"{t:%Y%m%d%H}.json").write_text(json.dumps({"status": status, "rows": rows}))
    print(f"{len(todo)} left", flush=True)


def utah(folder):
    import app_wind as aw
    got = {}
    for k in range(90):
        run = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(days=k)
        got[f"{run:%Y-%m-%d}"] = aw.utah(run)
        time.sleep(0.3)
    (folder / "utah_00z.json").write_text(json.dumps(got))
    print(f"{sum(x is not None for x in got.values())} of {len(got)} runs")


def readings(folder, name="west"):
    """{station: {hour: {"mph", "dir"}}} of the files read: the mean from the hour to 30 minutes after."""
    out = {k: {} for k in STATIONS}
    for path in sorted((folder / name).glob("*.json")):
        t, x = dt.datetime.strptime(path.stem, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc), {}
        for k, at, mph, _, way, _, flag in json.loads(path.read_text())["rows"]:
            late = (dt.datetime.fromisoformat(at.replace("Z", "+00:00")) - t).total_seconds()
            if mph != "" and flag[0] != "X" and 0 <= late <= 1800:
                x.setdefault(k, {})[at] = (float(mph), float(way) if way != "" else None)
        for k, v in x.items():
            v = list(v.values())
            way = s.toward([(b, a) for a, b in v if b is not None and a > 0] or [(0, 1), (180, 1)])
            out[k][t] = {"mph": round(sum(a for a, _ in v) / len(v), 1), "dir": None if way is None else round(way) % 360}
    return out


def clean(hours, every_zero=False):
    """Without the iced: two or more 0s running in the hours read (4 hours apart at most), or three or more alike."""
    same = lambda x: (round(x["mph"]), x["dir"] if round(x["mph"]) else None)  # noqa: E731
    bad, run = set(), []
    for t in [*sorted(hours), None]:
        x = hours.get(t)
        if run and (t is None or t - run[-1] > dt.timedelta(hours=4) or same(x) != same(hours[run[-1]])):
            if len(run) >= (3 if round(hours[run[0]]["mph"]) else 2):
                bad |= set(run)
            run = []
        run.append(t)
    return {t: x for t, x in hours.items() if t not in bad and not (every_zero and x["mph"] == 0)}


def days(k, hours, fc, cell=None):
    """As storm_map_wind.days(), on even hours and with lift hours of storm days only."""
    wind, snow = fc[cell or (k + "-wind")], fc[k + "-top"]
    storm, lift, lost = {}, {}, []
    for d in sorted(wind.keys() & snow.keys()):
        if len(wind[d]) < 19 or sum(x[2] for x in snow[d].values()) < 1:
            continue
        got = [{"t": t, "raw": a, "way": b, "snow": snow[d][t][2], "mph": hours[t]["mph"], "side": hours[t]["dir"], "lift": t.astimezone(MT).hour in s.LIFT}
               for t, (a, b, _) in sorted(wind[d].items()) if t.hour % 2 == 0 and t in hours and t in snow[d]]
        wet, have = sum(x[2] >= 0.02 for t, x in snow[d].items() if t.hour % 2 == 0), [x for x in got if x["snow"] >= 0.02]
        if len(have) >= max(3, wet / 2):
            storm[d] = have
            if sum(x["lift"] for x in got) >= 2:
                lift[d] = [x for x in got if x["lift"]]
        elif wet >= 3:
            lost.append(d)
    return storm, lift, lost


def sides(storm, show=print):
    """Question 8: {HRRR's side: turn} of the leads."""
    x, leads = [q for xs in storm.values() for q in xs if q["mph"] >= 10 and q["side"] is not None], {}
    for i, name in enumerate(SIDES):
        v = [q for q in x if round(q["way"] / 45) % 8 == i]
        if len(v) >= 60:
            good, gap = s.right(v)[0] / len(v), s.st.median((q["side"] - q["way"] + 180) % 360 - 180 for q in v)
            show(f"     {name}: {len(v)} hours, right {good:.0%}, the station stands {gap:+.0f} from it")
            if good < LEAD:
                leads[name] = 15 * round(gap / 15)
    show(f"  leads for a turn: {leads or 'none'}")
    return leads


def utah_or_not(storm, hours, fc, folder, show=print):
    """Question 7: ("Too few",) or (Utah stands, size, skill)."""
    file, both = json.loads((folder / "utah_00z.json").read_text()), {}
    for d, x in fc["alta-wind"].items():
        his = file.get(str(d)) or {}
        if d < dt.date(2026, 1, 1):
            continue
        snowy = {q["t"] for q in storm.get(d, [])}
        v = [{"raw": raw, "mph": hours[t]["mph"], "his": his[f"{t:%Y-%m-%dT%H:%MZ}"], "storm": t in snowy} for t, (raw, _, _) in sorted(x.items())
             if t in hours and f"{t:%Y-%m-%dT%H:%MZ}" in his and (t in snowy or t.hour % 2 == 0 and t.astimezone(MT).hour in s.LIFT)]
        if len(v) >= 3:
            both[d] = v
    groups = weeks(both)
    if len(both) < 40 or len(groups) < 10:
        show(f"  Utah's forecast: Too few, {len(both)} days, {len(groups)} weeks")
        return ("Too few",)
    k = s.factor([x for d, xs in storm.items() if winter(d) != 2026 for x in xs])
    usual = {d: s.st.mean(x["mph"] for h in groups if h is not g for e in h for x in both[e]) for g in groups for d in g}
    ways = {"his": lambda d, x: x["his"], "ours": lambda d, x: round(x["raw"] * k), "usual": lambda d, x: usual[d]}
    wrong = {n: {d: sum(abs(f(d, x) - x["mph"]) for x in xs) for d, xs in both.items()} for n, f in ways.items()}
    n, ds = {d: len(xs) for d, xs in both.items()}, list(both)
    miss = lambda w, g: sum(wrong[w][d] for d in g) / sum(n[d] for d in g)  # noqa: E731
    less = lambda a, b: sum(x < 0 for x in redraws(groups, lambda g: miss(a, g) - miss(b, g))) / 1000  # noqa: E731
    ratio = lambda g: sum(x["his"] for d in g for x in both[d]) / sum(x["mph"] for d in g for x in both[d])  # noqa: E731
    r = redraws(groups, ratio)
    beats = "Beats the usual" if miss("his", ds) <= 0.9 * miss("usual", ds) and less("his", "usual") >= 0.9 else "Doesn't beat the usual"
    stands = not (miss("ours", ds) <= 0.9 * miss("his", ds) and less("ours", "his") >= 0.9)
    show(f"  Utah's forecast, {len(ds)} days, {len(groups)} weeks, {sum(n.values())} hours: size {ratio(ds):.2f} ({r[50]:.2f} to {r[949]:.2f}) {size(r)}; miss {miss('his', ds):.2f}, HRRR x {k:.2f} {miss('ours', ds):.2f} "
         f"(less in {less('ours', 'his'):.0%}), the usual {miss('usual', ds):.2f}: {beats}; {'Utah stands' if stands else 'HRRR IS BETTER'}; speed's trust word with Utah's file {s.trust((size(r), beats)) or 'left alone'} (now fair)")
    for name, v in (("storm hours", [x for xs in both.values() for x in xs if x["storm"]]), ("measured at 25+", [x for xs in both.values() for x in xs if x["mph"] >= 25])):
        if v:
            show(f"     {len(v)} {name}, measured {s.st.mean(x['mph'] for x in v):.1f}: Utah {s.st.mean(x['his'] for x in v):.1f}, 25+ in {sum(x['his'] >= 25 for x in v)}; HRRR {s.st.mean(round(x['raw'] * k) for x in v):.1f}, 25+ in {sum(round(x['raw'] * k) >= 25 for x in v)}")
    return stands, size(r), beats


def tried(storm, side, angle, show=print):
    """Question 8's try: does turning HRRR's wind on this side by the lead put it right more often?"""
    on = {d: [x for x in xs if round(x["way"] / 45) % 8 == SIDES.index(side)] for d, xs in storm.items()}
    was, new = ({d: s.right([x | {"way": (x["way"] + a) % 360} for x in xs]) for d, xs in on.items()} for a in (0, angle))
    n, groups = sum(b for _, b in was.values()), s.spells(storm)
    a, b = (sum(g for g, _ in v.values()) for v in (was, new))
    p = sum(x > 0 for x in redraws(groups, lambda g: s.rate(new, g) - s.rate(was, g))) / 1000 if n else 0
    yes = n >= 40 and b >= a + 0.1 * n and p >= 0.9
    show(f"{side}: {len(storm)} storm days, {len(groups)} spells, {n} hours; right as it is {a}, turned {angle:+d} {b}, more in {p:.0%} of redraws: {'TURN IT' if yes else 'leave it'}")
    return yes


def turn(folder, k, side, angle, cell=None):
    fc = s.forecasts(folder / "hrrr_00z_fresh.csv.gz")
    want = sorted({t for d, x in fc[k + "-top"].items() if len(x) >= 19 and sum(v[2] for v in x.values()) >= 1 for t, v in x.items() if t.hour % 2 == 0 and v[2] >= 0.02})
    save(folder / "west_fresh", want, 3300)
    hours = readings(folder, "west_fresh")[HILLS[k]]
    for every_zero in (False, True):
        tried(days(k, clean(hours, every_zero), fc, cell)[0], side, int(angle))


def read(folder):
    fc, rows = s.forecasts(folder / "hrrr_00z.csv.gz"), readings(folder)
    for k, station in HILLS.items():
        got = []
        for every_zero in (False, True):
            hours, show = clean(rows[station], every_zero), print if not every_zero else lambda *_: None
            storm, lift, lost = days(k, hours, fc)
            show(f"\n{k}, {station}; {len(lost)} storm days lost")
            own = days(k, hours, fc, "HDP") if k == "snowbird" else None
            v = s.judge(k, storm, lift, own, show)                      # its "every day" lift hours are storm days' here
            got.append((v, tuple(sides(own[0] if own and len(v) > 1 and v[-3] else storm, show).items()), utah_or_not(storm, hours, fc, folder, show) if k == "alta" else None))
        print("  the same with every 0 dropped" if got[0] == got[1] else f"  NOT the same with every 0 dropped:\n     {got[0]}\n     {got[1]}")


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[2])
    if sys.argv[1] == "fetch":
        fetch(folder, *map(int, sys.argv[3:]))
    elif sys.argv[1] == "turn":
        turn(folder, *sys.argv[3:])
    else:
        {"utah": utah, "read": read}[sys.argv[1]](folder)
