#!/usr/bin/env python3
"""Winter Park's east-side mornings by one American run's wind and by the ensemble's average. Rules: research/PLAN.md section 76, part 5, "One run, or the average?". One-off.

Usage:
    colorado_wind.py pull DATA REPORTS OUT.csv.gz              the average wind at Steamboat for the runs and hours the test used (NOAA's archive, about 1.5 GB read, nothing big kept); forecasts only
    colorado_wind.py read DATA REPORTS OUT.csv.gz PAGE.md --reviewed
    colorado_wind.py now  DATA FALL                            this fall's Winter Park numbers of 1"+, three to eight mornings out, by the two winds of the same 00z run; forecasts only. FALL: the folder of raw ensembles (colorado_far.py pull)

DATA and REPORTS as in colorado_near.py. Totals and shares only leave. Needs numpy; pull needs pygrib and requests. Tests: pipeline/test_colorado_wind.py.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import colorado_near as near  # noqa: E402
import colorado_regrade as rg  # noqa: E402
import our_start as o  # noqa: E402

OPS = "https://noaa-gefs-pds.s3.amazonaws.com"
POINT = 40.455, 360 - 106.744                                                    # Storm Peak Lab, as storm_ski.py's control run
KT = 1.94384
KINDS = "both east", "only the control run", "only the average", "neither"
PARTS = {"north, 350 to 45": (350, 45), "east, 45 to 135": (45, 135), "south, 135 to 180": (135, 180)}


def held(data):
    """{run date: its saved hours}, the control run's."""
    out = collections.defaultdict(set)
    with gzip.open(data / "storm-ski/gefs.csv.gz", "rt") as h:
        for r in csv.DictReader(h):
            if r["kind"] == "u":
                out[dt.date.fromisoformat(r["run"])].add(int(r["hour"]))
    return out


def day_of(runs, issue, morning):
    """(run date, its hours over the report's 24), the ones colorado_misses.weather uses."""
    for run in (issue, issue - cm.D1):
        if run in runs:
            end = 24 * (morning - run).days + 12
            hours = sorted(h for h in runs[run] if end - 24 <= h <= end)
            if len(hours) >= 2 and max(hours) >= end - 6:
                return run, hours
    return None


def at_winter_park(data, have):
    """{stretch: Winter Park's rows with forecast weather}."""
    out = {}
    for st in (*(x for x in near.load(data, have) if x.name == "B"), far.stretch(far.numbers(data), have, cm.weather(data))):
        m = (st.rs.place == rg.CODES.index("CABTP")) & ~np.isnan(st.rs.t)
        out[st.name] = cm.Rows(*(x[m] for x in st.rs))
    return out


def dates(rs):
    for d, lead in zip(rs.day, rs.lead):
        morning = dt.date.fromordinal(int(d))
        yield morning - dt.timedelta(days=int(lead)), morning


def field(session, run, hour, member="geavg"):
    """(u, v) in m/s at 700 mb over Steamboat, the ensemble's average (gec00: the control run), or None."""
    import pygrib
    f = f"{OPS}/gefs.{run:%Y%m%d}/00/atmos/pgrb2ap5/{member}.t00z.pgrb2a.0p50.f{hour:03d}"
    idx = session.get(f + ".idx", timeout=60)
    if idx.status_code != 200:
        return None
    lines, out = idx.text.splitlines(), []
    for name in ("UGRD", "VGRD"):
        i = next((i for i, x in enumerate(lines) if f":{name}:700 mb:" in x), None)
        if i is None or i + 1 == len(lines):
            return None
        a, b = (int(lines[k].split(":")[1]) for k in (i, i + 1))
        g = pygrib.fromstring(session.get(f, headers={"Range": f"bytes={a}-{b - 1}"}, timeout=60).content)
        out.append(float(g.values[np.abs(g.distinctLatitudes - POINT[0]).argmin(), np.abs(g.distinctLongitudes - POINT[1]).argmin()]))
    return tuple(out)


def session():
    import requests
    s = requests.Session()
    s.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=24, max_retries=3))
    return s


def pull(data, have, out):
    runs, need = held(data), set()                                                # which mornings have a report, never what it says
    for rs in at_winter_park(data, have).values():
        for issue, morning in dates(rs):
            run, hours = day_of(runs, issue, morning)
            need |= {(run, h) for h in hours}
    s = session()
    with cf.ThreadPoolExecutor(24) as ex:
        got = dict(zip(sorted(need), ex.map(lambda k: field(s, *k), sorted(need))))
    with gzip.open(out, "wt", newline="") as h:
        w = csv.writer(h)
        w.writerow(("run", "hour", "u_kt", "v_kt"))
        w.writerows((run, hour, *(round(x * KT, 2) for x in uv)) for (run, hour), uv in got.items() if uv)
    print(f"{sum(map(bool, got.values()))} of {len(need)} fields")


def average(saved, runs, rs):
    """The direction the average wind blows from on each row's day, nan where a field is missing."""
    out = []
    for issue, morning in dates(rs):
        run, hours = day_of(runs, issue, morning)
        uv = [saved.get((run, h)) for h in hours]
        out.append(np.nan if None in uv else float(cm.bearing(*(cm.over_day(hours) @ np.array(uv)))))
    return np.array(out)


def is_east(d):
    return (d >= cm.WEST[1]) | (d < cm.WEST[0])


def kinds(rs, mean):
    """Which of KINDS each row is, -1 without an average wind."""
    one, all_ = is_east(cm.bearing(rs.u, rs.v)), is_east(mean)
    return np.where(np.isnan(mean), -1, np.select([one & all_, one & ~all_, ~one & all_], [0, 1, 2], 3))


def lines(rs, group, names, draws):
    """One line a group: what half does there."""
    years = np.unique(rs.winter)
    L = cm.head("Mornings", "Fell over said", "Average miss, full and half", "Half against full (95%)", *(f"{y}-{(y + 1) % 100:02d}" for y in years), "Above the full number, above half", "6\"+ said / came / both, full", "at half", "Share right, full and half", "Forecasts / blocks")
    for i, n in enumerate(names):
        m = group == i
        if m.sum() < 5:
            L.append(cm.row(n, *["too few"] * (len(years) + 7), f"{m.sum()}"))
            continue
        miss, change, span = rg.compare(rs, rs.f * .5, rs.f, draws, m)
        by = [rg.compare(rs, rs.f * .5, rs.f, draws, m & (rs.winter == y))[1] if (m & (rs.winter == y)).any() else np.nan for y in years]
        L.append(cm.row(n, f"{rs.r[m].sum() / rs.f[m].sum():.2f}", f"{np.abs(rs.r - rs.f)[m].mean():.2f}, {miss:.2f}\"", f"{100 * change:+.0f}% ({100 * span[0]:+.0f} to {100 * span[1]:+.0f})", *("–" if np.isnan(x) else f"{100 * x:+.0f}%" for x in by),
                        f"{cm.pct((rs.r > rs.f)[m].mean())}, {cm.pct((rs.r > rs.f / 2)[m].mean())}", " / ".join(map(str, cm.said_came(rs.f[m], rs.r[m], 6))), " / ".join(map(str, cm.said_came(rs.f[m] / 2, rs.r[m], 6))), ", ".join(cm.pct(rg.right(rs.f[m] * x, rs.r[m], 6)[3]) for x in (1, .5)), f"{m.sum()} / {len(np.unique(draws.block[m]))}"))
    return L


def spells(rs, m):
    """A line on the storms behind the rows of m: days no more than two apart are one spell, a day's number the average of its forecasts."""
    days, at = sorted(set(rs.day[m].tolist())), {}
    for d in days:
        at[d] = rs.f[m & (rs.day == d)].mean(), rs.r[m & (rs.day == d)][0]
    groups = [g.tolist() for g in np.split(np.array(days), np.where(np.diff(days) > 2)[0] + 1)]
    share = np.array([sum(at[d][1] for d in g) / sum(at[d][0] for d in g) for g in groups])
    big = sorted(groups, key=lambda g: -sum(at[d][0] for d in g))[:3]
    name = lambda g: " to ".join(f"{dt.date.fromordinal(d):%b %-d %Y}" for d in dict.fromkeys((g[0], g[-1])))  # noqa: E731
    return (f"The storms behind it: {len(days)} mornings in {len(groups)} spells. Under half of the number fell in {(share < .5).sum()}, half to all of it in {((share >= .5) & (share <= 1)).sum()}, more in {(share > 1).sum()}. "
            f"The biggest numbers: {'; '.join(map(name, big))}.")


def now(data, fall):
    fc = o.load(data, (2026,), ("utah",), folder=fall.resolve())
    num = {}
    for (f, c, issue), v in fc.items():
        if c == "CABTP":
            for m in range(3, 9):
                num.setdefault((issue, issue + cm.D1 * m), {})[f] = float(v["utah"][m - o.MORNINGS[0]].mean()) * cm.LEVEL[c, f]
    num = {k: sum(v.values()) / 2 for k, v in sorted(num.items()) if len(v) == 2}
    s, keep = session(), [k for k, x in num.items() if x >= cm.WET]
    hours = {k: [24 * (k[1] - k[0]).days + 12 - h for h in (24, 18, 12, 6, 0)] for k in keep}
    jobs = sorted({(k[0], h, w) for k in keep for h in hours[k] for w in ("gec00", "geavg")})
    with cf.ThreadPoolExecutor(24) as ex:
        got = dict(zip(jobs, ex.map(lambda j: field(s, *j), jobs)))
    count, last = collections.Counter(), max(k[0] for k in keep)
    for k in keep:
        d = [float(cm.bearing(*(cm.over_day(hours[k]) @ np.array([got[k[0], h, w] for h in hours[k]])))) for w in ("gec00", "geavg")]
        kind = KINDS[np.select([is_east(d[0]) & is_east(d[1]), is_east(d[0]), is_east(d[1])], [0, 1, 2], 3)]
        count[kind] += 1
        if k[0] == last or kind != "neither":
            print(f"{k[0]} for {k[1]}: {num[k]:.1f}\", control {d[0]:.0f}, average {d[1]:.0f}: {kind}")
    print(f"{len(keep)} numbers of 1\"+, runs {min(k[0] for k in keep)} to {last}:", dict(count))


def read(data, have, saved, page, draws=cm.DRAWS):
    with gzip.open(saved, "rt") as h:
        got = {(dt.date.fromisoformat(r["run"]), int(r["hour"])): (float(r["u_kt"]), float(r["v_kt"])) for r in csv.DictReader(h)}
    runs, L = held(data), ["# One American run's wind, or the average of all 31? Winter Park", "", "Rules: `research/PLAN.md` section 76, part 5. Script: `research/colorado_wind.py`. Half goes on a kind of morning only if it misses by less in C with the whole range on that side, and in more than half its winters.", ""]
    for name, rs in at_winter_park(data, have).items():
        mean = average(got, runs, rs)
        dr, k = cm.redraws(rs, draws), kinds(rs, mean)
        d = cm.bearing(rs.u, rs.v)
        part = np.select([is_east(d) & ((d >= a) | (d < b) if a > b else (d >= a) & (d < b)) for a, b in PARTS.values()], range(len(PARTS)), -1)
        L += [f"## {name}", "", f"{(k < 0).sum()} forecasts of {len(k)} without an average wind.", "", *lines(rs, k, KINDS, dr), "", "The control run's east side in three parts (described only):", "", *lines(rs, part, PARTS, dr), "", "The cut as proposed: the average on the east side, whatever the one run says.", "", *lines(rs, np.where((k == 0) | (k == 2), 0, -1), ["the average east"], dr), "", spells(rs, (k == 0) | (k == 2)), ""]
    page.write_text("\n".join(L))


def main(a):
    if len(a) == 5 and a[1] == "pull":
        pull(pathlib.Path(a[2]), cm.reports(a[3]), pathlib.Path(a[4]))
    elif len(a) == 7 and a[1] == "read" and a[6] == "--reviewed":
        read(pathlib.Path(a[2]), cm.reports(a[3]), pathlib.Path(a[4]), pathlib.Path(a[5]))
    elif len(a) == 4 and a[1] == "now":
        now(pathlib.Path(a[2]), pathlib.Path(a[3]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
