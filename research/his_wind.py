#!/usr/bin/env python3
"""Should a ski day's word take its gusts from 9 am to 1 pm? Rules: research/PLAN.md section 83; the result: research/backtest.md.

  python3 research/his_wind.py pull DIR STORM_SKI_DIR            NBM's hourly gusts, into DIR/gusts.json (no reading, no rating is opened but for its date)
  python3 research/his_wind.py count DIR STORM_SKI_DIR
  python3 research/his_wind.py try DIR STORM_SKI_DIR             the measure on made-up forecasts: the stations' own gusts, and noise
  python3 research/his_wind.py read DIR STORM_SKI_DIR CACHE --reviewed      CACHE: day_words.py's, filled by its own pull
DIR also holds stations.csv.gz and stations3.csv.gz (project files, go-day-wind/ and storm-map-wind/).
"""
import collections
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import random
import statistics as st
import sys
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "pipeline"), str(HERE)]
import app_light as al  # noqa: E402
import day_words as dw  # noqa: E402
import storm_map_wind as sm  # noqa: E402
import top_wind_winters as w  # noqa: E402

UTC, MT, H, D1, MPH = dt.timezone.utc, al.MT, dt.timedelta(hours=1), dt.timedelta(1), 2.23694
WHOLE, HIS = range(5, 18), range(9, 14)
SITE = {"winterpark": "CABTP", "copper": "CO070", "abasin": "SCEC2", "steamboat": "STORM", "snowmass": "SMASS", "highlands": "SMASS"}
APART, DAYS, DRAWS, SEED, SURE, LOSS = 5, 60, 300, 83, 0.95, 0.02


def at(d, h):
    return dt.datetime.combine(d, dt.time(h), MT).astimezone(UTC)


def summit_days():
    for y in w.WINTERS:
        d = dt.date(y - 1, 12, 1)
        while d <= dt.date(y, 3, 31):
            yield d
            d += 3 * D1


def one(job):
    d, h = job
    run, why = dt.datetime.combine(d, dt.time(6), UTC), None
    for _ in range(3):
        try:
            x = al.read(run, int((at(d, h) - run) / H), dw.POINTS, {"gust": ("GUST", "10 m above ground")}, dw.NBM)
            return f"{d} {h}", x and x["gust"]
        except Exception as e:  # noqa: BLE001  tried again
            why = e
    return f"{d} {h}", f"failed: {type(why).__name__} {why}"[:120]


def pull(out, work):
    path = out / "gusts.json"
    got = json.loads(path.read_text()) if path.exists() else {}
    days = sorted(set(summit_days()) | {r["day"] for r in dw.accounts()} | {d for _, d in dw.snow_words(work)})
    jobs = [(d, h) for d in days for h in WHOLE if not isinstance(got.get(f"{d} {h}"), dict)]
    with cf.ProcessPoolExecutor(16) as pool:
        for n, (k, v) in enumerate(pool.map(one, jobs, chunksize=4), 1):
            got[k] = v
            if n % 500 == 0 or n == len(jobs):
                path.write_text(json.dumps(got))
    bad = [v for v in got.values() if not isinstance(v, dict)]
    print(len(days), "days,", len(got), "hours,", len(bad), "without a forecast", collections.Counter(map(str, bad)).most_common(2))


def arms(gusts, site, d):
    """(whole, his) mph, or None with an hour missing."""
    x = [gusts.get(f"{d} {h}") for h in WHOLE]
    if not all(isinstance(v, dict) for v in x):
        return None
    v = {h: y[site] * MPH for h, y in zip(WHOLE, x)}
    return max(v.values()), max(v[h] for h in HIS)


def later(gusts, site, d):
    return round(max(gusts[f"{d} {h}"][site] * MPH for h in range(14, 18)))


def summits(out, gusts):
    """{mountain: [(day, whole, his, measured 9 to 1)]}"""
    rows, got = w.stations(out / "stations.csv.gz") | w.stations(out / "stations3.csv.gz"), {}
    for k, (station, _) in sm.HILLS.items():
        hours = w.clean(w.hourly(rows[station]))
        for d in summit_days():
            a, m = arms(gusts, SITE[k], d), [hours.get(at(d, h)) for h in HIS]
            if a and all(m):
                got.setdefault(k, []).append((d, *a, max(x["gust"] for x in m)))
    return got


def order(rows, arm):
    """Of two days whose measured gusts differ by APART or more, how often the windier is called higher; a tie is half."""
    n = hit = 0
    for i, a in enumerate(rows):
        for b in rows[:i]:
            if abs(a[3] - b[3]) >= APART:
                n += 1
                x = (a[arm] - b[arm]) * (a[3] - b[3])
                hit += 1 if x > 0 else .5 if x == 0 else 0
    return hit / n if n else None


def mean(got, arm):
    by = collections.defaultdict(list)                        # by forecast point: Snowmass and Highlands share one
    for k, v in got.items():
        if (x := order(v, arm)) is not None:
            by[SITE[k]].append(x)
    return st.mean(st.mean(x) for x in by.values())


def first(got):
    got = {k: v for k, v in got.items() if len(v) >= DAYS}
    weeks = collections.defaultdict(list)
    for k, v in got.items():
        for r in v:
            weeks[r[0] - dt.timedelta(r[0].weekday())].append((k, r))
    rng, names, diff, coin = random.Random(SEED), sorted(weeks), [], []
    for _ in range(DRAWS):
        s = collections.defaultdict(list)
        for n in rng.choices(names, k=len(names)):
            for k, r in weeks[n]:
                s[k].append(r)
        his = mean(s, 2)
        coin.append(his > .5)
        diff.append(his - mean(s, 1))
    diff.sort()
    whole, his = mean(got, 1), mean(got, 2)
    return whole, his, diff[int(.05 * DRAWS)], diff[int(.95 * DRAWS) - 1], sum(x > 0 for x in diff) / DRAWS, st.mean(coin)


def word(site, d, snow, cache, account, gust):
    """day_words.words_of()'s new word with this gust in place of its own."""
    real = dw.ad.tag
    with mock.patch.object(dw.ad, "tag", lambda sky, _, *a, **k: real(sky, round(gust), *a, **k)):
        x = dw.words_of(site, d, snow, cache, account)
    return x and x["new"]


def second(gusts, work, cache):
    look, out = dw.inches(work), {}
    sets = {"account": [r | {"group": r["case"]} for r in dw.accounts()],
            "fresh": [{"site": c, "day": d, "rating": r, "group": f"{c}{d:%Y%m}"} for (c, d), r in sorted(dw.snow_words(work).items())]}
    for name, days in sets.items():
        got = []
        for r in days:
            a = arms(gusts, r["site"], r["day"])
            snow = look(r["site"], r["day"], r.get("snow_report_in")), look(r["site"], r["day"] - D1)
            x = a and [word(r["site"], r["day"], snow, cache, name == "account", g) for g in a]
            if x and all(x):
                got.append(r | {"whole": x[0][0], "his": x[1][0], "gusts": a, "later": later(gusts, r["site"], r["day"])})
        out[name] = got
        print(f"   {name}: {len(days) - len(got)} of {len(days)} days left out for a missing hour or record")
    return out


def main():
    what, out, work = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    if what == "pull":
        return pull(out, work)
    gusts = json.loads((out / "gusts.json").read_text())
    got = summits(out, gusts)
    if what == "count":
        print({k: len(v) for k, v in got.items()}, "account days", sum(arms(gusts, r["site"], r["day"]) is not None for r in dw.accounts()), "of", len(dw.accounts()),
              "fresh days", sum(arms(gusts, c, d) is not None for c, d in dw.snow_words(work)))
        return None
    if what == "try":
        rng = random.Random(1)
        for name, f in (("his perfect, whole noise", lambda r: (r[0], rng.random(), r[3], r[3])), ("both noise", lambda r: (r[0], rng.random(), rng.random(), r[3]))):
            print(name, [round(x, 3) for x in first({k: [f(r) for r in v] for k, v in got.items()})])
        return None
    if what != "read" or "--reviewed" not in sys.argv:
        raise SystemExit("read needs --reviewed")
    whole, his, lo, hi, sure, coin = first(got)
    print(f"1. windier day called higher: whole {whole:.3f}, his {his:.3f}, his less whole {his - whole:+.3f} ({lo:+.3f} to {hi:+.3f}), above 0 in {sure:.1%} of redraws; his over a coin in {coin:.1%}")
    for k, v in got.items():
        print(f"   {k:11}{len(v):4} days  whole {order(v, 1):.3f}  his {order(v, 2):.3f}")
    loss = []
    for name, x in second(gusts, work, pathlib.Path(sys.argv[4])).items():
        key = lambda arm: lambda g: dw.RANK[g[arm]]  # noqa: E731
        a, b, d = dw.spread(x, key("his"), key("whole"))
        if name == "account":
            loss.append(d[0])
        up, down = ([g for g in x if (dw.RANK[g["his"]] - dw.RANK[g["whole"]]) * s > 0] for s in (1, -1))
        print(f"2. {name}: {len(x)} days  his {a[0]:.3f}  whole {b[0]:.3f}  difference {d[0]:+.3f} ({d[1]:+.3f} to {d[2]:+.3f}); word up on {len(up)}, down on {len(down)}; "
              f"up though 45+ later {sum(g['later'] >= 45 for g in up)}")
        print("   average rating by word:", {arm: {k: (len(v), round(st.mean(v), 1)) for k in dw.RANK if (v := [g["rating"] for g in x if g[arm] == k])} for arm in ("whole", "his")})
        if name == "account":
            for g in up + down:
                print(f"   {g['day']} {g['site']} rated {g['rating']:g}{' (Aybars)' if g['aybars'] == '1' else ''}: {g['whole']} to {g['his']}, gusts {g['gusts'][0]:.0f} and {g['gusts'][1]:.0f}")
            own = [g for g in x if g["aybars"] == "1"]
            print(f"   his own {len(own)} days: his {dw.right(own, key('his')):.2f}, whole {dw.right(own, key('whole')):.2f}")
    ok = min(loss) >= -LOSS and coin >= SURE
    print("READING:", "Goes to Aybars as better" if ok and his > whole and sure >= SURE else "Goes to him as a matter of taste" if ok and his >= whole else "Dropped")
    return None


if __name__ == "__main__":
    main()
