#!/usr/bin/env python3
"""Would new snow and wind have said when Mineral Basin opened late? Rules: research/PLAN.md section 65; the result: research/backtest.md.

  lift_holds.py pull DIR           HRRR's 2 am run, 9 am to 1 pm, at Snowbird's cell -> DIR/hrrr_snowbird.csv (needs numpy, numcodecs, pygrib)
  lift_holds.py read DIR STORMSKI  STORMSKI: the storm-ski folder of the research-data branch (mineral.csv, alta.csv, cold_calm.csv)
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
FIRST, LAST = dt.date(2018, 1, 15), dt.date(2020, 3, 14)      # the account posted nearly every day the lifts ran
SPANS = (dt.date(2018, 1, 15), dt.date(2018, 5, 31)), (dt.date(2018, 11, 1), dt.date(2019, 5, 31)), (dt.date(2019, 11, 1), LAST)
HOURS, FACTOR, GUST, LINE, SNOW = range(9, 14), 1.06, 1.72, 35, 6
D1 = dt.timedelta(days=1)


def pull(out):
    import app_light as al
    import app_maps as am
    import app_wind as aw
    import hrrr_wind_pull as hp
    lat0, lon0 = aw.TOPS["snowbird"]["at"]
    assert aw.TOPS["snowbird"]["by"] == FACTOR
    days = [a + k * D1 for a, b in SPANS for k in range((b - a).days + 1)]
    probe = hp.grib(dt.datetime(2019, 1, 10, 9, tzinfo=al.UTC), 8)
    cell = divmod(am.nearest(probe[1], probe[2], {"lat": lat0, "lon": lon0}), hp.SHAPE[2])
    tile = cell[0] // hp.TILE, cell[1] // hp.TILE

    def one(day):
        run = dt.datetime(day.year, day.month, day.day, 2, tzinfo=al.MT).astimezone(al.UTC)
        got = {n: hp.tiles(run, n, [tile])[tile][:, cell[0] % hp.TILE, cell[1] % hp.TILE] for n in ("u", "v")}
        rows = []
        for h in HOURS:
            f = round((dt.datetime(day.year, day.month, day.day, h, tzinfo=al.MT) - run).total_seconds() / 3600)
            u, v, src = got["u"][f - 1], got["v"][f - 1], "utah"
            if not np.isfinite([u, v]).all():
                g = hp.grib(run, f)
                if g is None:
                    rows.append((day, h, "", "", "missing"))
                    continue
                u, v, src = g[0]["u"][cell], g[0]["v"][cell], "noaa"
            mph, way = aw.wind(u, v, lon0)
            rows.append((day, h, f"{mph * FACTOR:.1f}", round(way), src))
        return rows

    with cf.ThreadPoolExecutor(12) as pool:
        got = list(pool.map(one, days))
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "hrrr_snowbird.csv", "w", newline="") as f:
        csv.writer(f).writerows([("day", "hour_mt", "mph", "dir", "from")] + [r for rows in got for r in rows])
    print(collections.Counter(r[4] for rows in got for r in rows))


def load(work, ski):
    """[{day, late (by 11), late1 (by 1 pm), snow, wind, fsnow, fwind}], nan where not known. The wind is the strongest hour, only from a whole morning."""
    stake = {dt.date.fromisoformat(r["date"]) + D1: float(r["new_snow"] or 0) for r in csv.DictReader(open(ski / "alta.csv"))}   # named by its first day: the report is the next morning's
    wind = collections.defaultdict(list)
    for r in csv.DictReader(open(work / "hrrr_snowbird.csv")):
        if r["mph"]:
            wind[dt.date.fromisoformat(r["day"])].append(float(r["mph"]))
    ahead = {dt.date.fromisoformat(r["ski_day"]): (float(r["forecast_snow_in"]), float(r["wind_kt"])) for r in csv.DictReader(open(ski / "cold_calm.csv"))
             if r["place"] == "CLN" and r["lead"] == "2-3" and r["wind_kt"]}
    out = []
    for r in csv.DictReader(open(ski / "mineral.csv")):
        d = dt.date.fromisoformat(r["date"])
        if not FIRST <= d <= LAST or r["status"] not in ("open", "held", "shut") or (r["status"] == "open" and not r["open_mt"]):
            continue
        at = r["open_mt"] if r["status"] == "open" else "99"
        w = wind.get(d, [])
        fs, fw = ahead.get(d, (np.nan, np.nan))
        out.append({"day": d, "late": at > "11:00", "late1": at > "13:00", "snow": stake.get(d, np.nan), "wind": max(w) if len(w) == len(HOURS) else np.nan, "fsnow": fs, "fwind": fw})
    return out


def rates(flag, late):
    """(flagged days late, the others late, late days caught)"""
    f, y = np.asarray(flag, bool), np.asarray(late, bool)
    return (y[f].mean() if f.any() else np.nan, y[~f].mean() if (~f).any() else np.nan, f[y].mean() if y.any() else np.nan)


def pairs(x, late):
    """How often a late day has more of x than an open one; a tie counts half."""
    a, b = x[late][:, None], x[~late][None]
    return ((a > b) + .5 * (a == b)).mean()


def verdict(hit, low, caught, ratio, ratio_low):
    return "Worth saying as likely" if hit >= .6 and low > .45 and caught >= .5 else "Worth saying as a maybe" if ratio >= 2 and ratio_low > 1.3 else "No use"


def redraw(days, n=4000, seed=65):
    """n lists of row numbers, whole calendar weeks drawn again."""
    weeks = collections.defaultdict(list)
    for i, d in enumerate(days):
        weeks[d.isocalendar()[:2]].append(i)
    weeks, g = [np.array(w) for w in weeks.values()], np.random.default_rng(seed)
    return [np.concatenate([weeks[k] for k in g.integers(len(weeks), size=len(weeks))]) for _ in range(n)]


def say(name, flag, late, days):
    hit, rest, caught = rates(flag, late)
    d = np.array([rates(flag[i], late[i])[:2] for i in redraw(days)])
    lo, hi = np.nanpercentile(d[:, 0], (5, 95))
    with np.errstate(divide="ignore", invalid="ignore"):
        r_lo, r_hi = np.nanpercentile(d[:, 0] / d[:, 1], (5, 95))
        ratio = hit / rest
    print(f"  {name}: {flag.sum()} of {len(flag)} days flagged, {hit:.0%} of them late ({lo:.0%} to {hi:.0%}), others {rest:.0%}, ratio {ratio:.1f} ({r_lo:.1f} to {r_hi:.1f}), "
          f"caught {caught:.0%} of {late.sum()} -> {verdict(hit, lo, caught, ratio, r_lo)}")


def read(work, ski):
    rows = load(work, ski)
    col = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    ok = np.isfinite(col["snow"]) & np.isfinite(col["wind"])
    print(f"{len(rows)} days, {col['late'].sum()} late; with snow and wind {ok.sum()}, with a forecast {np.isfinite(col['fsnow']).sum()}")
    fresh = np.array([not (i and rows[i - 1]["late"] and rows[i - 1]["day"] == r["day"] - D1) for i, r in enumerate(rows)])
    c = {k: v[ok] for k, v in col.items()}
    snow, windy = c["snow"] >= SNOW, c["wind"] * GUST >= LINE
    print("READING 1, known at 4 am, late = not open by 11 am")
    for n, f in (("snow 6 in or more", snow), ("wind", windy), ("either", snow | windy)):
        say(n, f, c["late"], c["day"])
    fin = np.isfinite(col["fsnow"])
    a = {k: v[fin] for k, v in col.items()}
    top = lambda x: x >= np.sort(x)[-round(len(x) / 5)]  # noqa: E731
    print("READING 2, two or three days ahead")
    for n, f in (("most forecast snow", top(a["fsnow"])), ("most forecast wind", top(a["fwind"])), ("either", top(a["fsnow"]) | top(a["fwind"]))):
        say(n, f, a["late"], a["day"])
    print("BESIDE THEM")
    print(f"  late over open: snow {pairs(c['snow'], c['late']):.0%}, wind {pairs(c['wind'], c['late']):.0%}; ahead: snow {pairs(a['fsnow'], a['late']):.0%}, wind {pairs(a['fwind'], a['late']):.0%}")
    for lo, hi in ((0, 1), (1, 3), (3, 6), (6, 12), (12, 99)):
        m = (c["snow"] >= lo) & (c["snow"] < hi)
        print(f"  snow {lo} to under {hi}: " + "; ".join(f"{w} {c['late'][m & s].sum()} late of {(m & s).sum()}" for w, s in (("calm", ~windy), ("windy", windy))))
    print("  not open by 1 pm:")
    for n, f in (("snow", snow), ("wind", windy), ("either", snow | windy)):
        say(n, f, c["late1"], c["day"])
    print("  days after a late day left out:")
    m = fresh[ok]
    for n, f in (("snow", snow), ("wind", windy), ("either", snow | windy)):
        say(n, f[m], c["late"][m], c["day"][m])
    win = np.array([d.year + (d.month > 6) for d in c["day"]])
    for y in sorted(set(win)):
        m = win == y
        print(f"  winter to {y}: snow " + "{:.0%} against {:.0%}, caught {:.0%}".format(*rates(snow[m], c["late"][m])) + "; wind " + "{:.0%} against {:.0%}, caught {:.0%}".format(*rates(windy[m], c["late"][m])))


if __name__ == "__main__":
    cmd, work = sys.argv[1], pathlib.Path(sys.argv[2])
    pull(work) if cmd == "pull" else read(work, pathlib.Path(sys.argv[3]))
