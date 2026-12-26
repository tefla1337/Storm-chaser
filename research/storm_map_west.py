#!/usr/bin/env python3
"""The storm maps' wind at Alta, Snowbird and Jackson on past storms, as research/storm_map_wind.py did Colorado's. Rules: research/PLAN.md §55; the result: research/backtest.md.

  python3 research/storm_map_west.py fetch DIR [seconds]   the stations' readings from NOAA's archive, 30 MB an hour of the whole country, read and thrown away but for five stations; about
                                                           half an hour in all, goes on where it stopped. DIR/west/YYYYMMDDHH.json. Needs netCDF4 and DIR/hrrr_00z.csv.gz (hrrr_storm_pull.py)
  python3 research/storm_map_west.py utah DIR              the University of Utah's 00z forecasts for Mt Baldy, January to March 2026: DIR/utah_00z.json
  python3 research/storm_map_west.py read DIR
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import sys
import time

import storm_map_wind as s
from top_wind_winters import MT, redraws, size, spells, winter

STATIONS = ("AMB", "HDP", "JHS", "ALT", "JHR")
HILLS = {"alta": "AMB", "snowbird": "HDP", "jackson": "JHS"}


def hours_wanted(fc):
    """Every second hour (even in UTC) that HRRR has snow in on a storm day at any of the three, and of those days' lift hours."""
    out = set()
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
    out, end = folder / "west", time.time() + seconds
    out.mkdir(exist_ok=True)
    want = hours_wanted(s.forecasts(folder / "hrrr_00z.csv.gz"))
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


def readings(folder):
    """{station: {hour: {"mph", "dir"}}} of the files read: the mean from the hour to 30 minutes after."""
    out = {k: {} for k in STATIONS}
    for path in sorted((folder / "west").glob("*.json")):
        t, x = dt.datetime.strptime(path.stem, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc), {}
        for k, at, mph, _, way, _, flag in json.loads(path.read_text())["rows"]:
            late = (dt.datetime.fromisoformat(at.replace("Z", "+00:00")) - t).total_seconds()
            if mph != "" and flag[0] != "X" and 0 <= late <= 1800:
                x.setdefault(k, {})[at] = (float(mph), float(way) if way != "" else None)
        for k, v in x.items():
            v = list(v.values())
            way = s.toward([(b, a) for a, b in v if b is not None and a > 0] or [(0, 1), (180, 1)])
            out[k][t] = {"mph": sum(a for a, _ in v) / len(v), "dir": way}
    return out


def clean(hours, every_zero=False):
    """Without the iced: two or more 0s running in the hours read (4 hours apart at most), or three or more alike."""
    bad, run = set(), []
    for t in [*sorted(hours), None]:
        x = hours.get(t)
        if run and (t is None or t - run[-1] > dt.timedelta(hours=4) or (x["mph"], x["mph"] and x["dir"]) != (hours[run[-1]]["mph"], hours[run[-1]]["mph"] and hours[run[-1]]["dir"])):
            if len(run) >= (3 if hours[run[0]]["mph"] else 2):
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
    for i, name in enumerate("N NE E SE S SW W NW".split()):
        v = [q for q in x if round(q["way"] / 45) % 8 == i]
        if len(v) >= 60:
            good, gap = s.right(v)[0] / len(v), s.st.median((q["side"] - q["way"] + 180) % 360 - 180 for q in v)
            show(f"     {name}: {len(v)} hours, right {good:.0%}, the station stands {gap:+.0f} from it")
            if good < 0.6:
                leads[name] = 15 * round(gap / 15)
    show(f"  leads for a turn: {leads or 'none'}")
    return leads


def utah_or_not(storm, folder, show=print):
    """Question 7."""
    file = json.loads((folder / "utah_00z.json").read_text())
    runs = {d: file.get(str(d)) or {} for d in storm if d >= dt.date(2026, 1, 1)}
    k = s.factor([x for d, xs in storm.items() if winter(d) != 2026 for x in xs])
    both = {}
    for d, his in runs.items():
        v = [x | {"his": his[f"{x['t']:%Y-%m-%dT%H:%MZ}"]} for x in storm[d] if f"{x['t']:%Y-%m-%dT%H:%MZ}" in his]
        if len(v) >= 3:
            both[d] = v
    groups = spells(both)
    if len(both) < 20 or len(groups) < 12:
        show(f"  Utah's forecast: Too few, {len(both)} storm days, {len(groups)} spells")
        return "Too few"
    month = {m: s.st.mean(x["mph"] for d, xs in storm.items() if winter(d) != 2026 and d.month == m for x in xs) for m in {d.month for d in both}}
    off = lambda f: lambda g: sum(abs(f(d, x) - x["mph"]) for d in g for x in both[d]) / sum(len(both[d]) for d in g)  # noqa: E731
    his, ours, flat = off(lambda d, x: x["his"]), off(lambda d, x: round(x["raw"] * k)), off(lambda d, x: month[d.month])
    ratio, ds = lambda g: sum(x["his"] for d in g for x in both[d]) / sum(x["mph"] for d in g for x in both[d]), list(both)  # noqa: E731
    r = redraws(groups, ratio)
    beats = "Beats the usual" if his(ds) <= 0.9 * flat(ds) and sum(x < 0 for x in redraws(groups, lambda g: his(g) - flat(g))) >= 900 else "Doesn't beat the usual"
    p = sum(x < 0 for x in redraws(groups, lambda g: ours(g) - his(g))) / 1000
    stands = not (ours(ds) <= 0.9 * his(ds) and p >= 0.9)
    strong = [x for d in ds for x in both[d] if x["mph"] >= 25]
    show(f"  Utah's forecast, {len(ds)} storm days, {len(groups)} spells, {sum(map(len, both.values()))} hours: size {ratio(ds):.2f} ({r[50]:.2f} to {r[949]:.2f}) {size(r)}; miss {his(ds):.2f}, HRRR x {k:.2f} {ours(ds):.2f} "
         f"(less in {p:.0%}), the usual {flat(ds):.2f}: {beats}; {'Utah stands' if stands else 'HRRR is better'}; of {len(strong)} hours at 25+ Utah has {sum(x['his'] >= 25 for x in strong)}, HRRR {sum(round(x['raw'] * k) >= 25 for x in strong)}; "
         f"trust {s.trust((size(r), beats)) or 'left alone'}")
    return stands, size(r), beats


def read(folder):
    fc, rows = s.forecasts(folder / "hrrr_00z.csv.gz"), readings(folder)
    for k, station in HILLS.items():
        got = []
        for every_zero in (False, True):
            hours, show = clean(rows[station], every_zero), print if not every_zero else lambda *_: None
            storm, lift, lost = days(k, hours, fc)
            show(f"\n{k}, {station}; {len(lost)} storm days lost")
            v = s.judge(k, storm, lift, days(k, hours, fc, "HDP") if k == "snowbird" else None, show)
            got.append((v, tuple(sides(storm, show).items()), utah_or_not(storm, folder, show) if k == "alta" else None))
        print("  the same with every 0 dropped" if got[0] == got[1] else f"  NOT the same with every 0 dropped:\n     {got[0]}\n     {got[1]}")


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[2])
    if sys.argv[1] == "fetch":
        fetch(folder, *map(int, sys.argv[3:]))
    else:
        {"utah": utah, "read": read}[sys.argv[1]](folder)
