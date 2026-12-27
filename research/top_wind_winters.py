#!/usr/bin/env python3
"""Is HRRR's wind on top right on past powder mornings, for the GO-day page's cold and lift-hold words? Rules: research/PLAN.md §50; the result: research/backtest.md.

  python3 research/top_wind_winters.py fetch DIR            the stations' readings: Iowa State (0CO, CCU) and the avalanche center (CAABT, CALVP, CABTP); a few minutes, about 50 MB read
  python3 research/hrrr_wind_pull.py DIR                    the forecasts (or take hrrr_2am.csv.gz from branch research-data, go-day-wind/)
  python3 research/top_wind_winters.py read DIR STAKES      STAKES: stakes/resort_days_6in.csv on research-data
"""
import csv
import datetime as dt
import gzip
import json
import math
import pathlib
import random
import statistics as st
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import app_light as al  # noqa: E402
import app_wind as aw  # noqa: E402
import ski_day as sd  # noqa: E402

UTC, MT, H, KT = dt.timezone.utc, al.MT, dt.timedelta(hours=1), 1.150779
HILLS = {"0CO": "winterpark", "CCU": "copper", "CAABT": "abasin"}
BY = {"winterpark": 0.92, "copper": 0.81, "abasin": 1.16}                 # the page's factors when this was read (Dec 26 2026); app_wind.py has moved on since
RESORT = {"0CO": "Winter Park", "CCU": "Copper Mountain", "CAABT": "Arapahoe Basin"}
FEET = {"0CO": 12480, "CCU": 12030, "CAABT": 12462}                      # the height a station's temperature is for
AIR = {"0CO": "0CO", "CCU": "CCU", "CAABT": "ABTOP"}                     # the cell the page reads the temperature at
SKI, MONTHS, WINTERS, ENOUGH = tuple(al.HOURS), (12, 1, 2, 3), range(2021, 2027), 5
IOWA = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={s}&data=sknt&data=drct&data=gust&data=tmpf&year1={a}&month1=12&day1=1&year2={y}&month2=4&day2=2"
        "&tz=Etc/UTC&format=onlycomma&latlon=no&missing=M&trace=T&report_type=3&report_type=4")
# Not to be run again without the avalanche center's permission: its terms bar robots (playbook/sources.md). storm_map_wind.py and storm_night_pull.py read this too.
CAIC = "https://api.avalanche.state.co.us/api/v2/weather_stations/{s}/measurements?measured_after={a}T00:00:00Z&measured_before={b}T12:00:00Z&units=imperial"


# ---- the stations
def get(url):
    for wait in (5, 15, 30, 60, 0):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "storm-app"}), timeout=90).read().decode()
        except OSError:
            if not wait:
                raise
            time.sleep(wait)


def fetch(out):
    """DIR/stations.csv.gz: every reading, mph and F."""
    rows, num = [], lambda x, k=1: None if x in ("M", "", None) else round(float(x) * k, 2)
    for y in WINTERS:
        for s in ("0CO", "CCU"):
            for r in csv.DictReader(get(IOWA.format(s=s, a=y - 1, y=y)).splitlines()):
                rows.append((s, r["valid"].replace(" ", "T") + "Z", num(r["sknt"], KT), num(r["gust"], KT), num(r["drct"]), num(r["tmpf"])))
            time.sleep(5)                                                # Iowa refuses quick repeats
        for s in ("CAABT", "CALVP", "CABTP"):
            for m in MONTHS:
                year = y - (m == 12)
                after = dt.date(year, m, 28) + dt.timedelta(days=4)
                for a, b in ((f"{year}-{m:02d}-01", f"{year}-{m:02d}-16"), (f"{year}-{m:02d}-16", f"{after:%Y-%m}-01")):
                    v = lambda r, k: (r.get(k) or {}).get("value")  # noqa: E731
                    rows += [(s, r["measured_at"][:16] + "Z", v(r, "wind_speed_avg"), v(r, "wind_speed_gust"), v(r, "wind_dir_avg"), v(r, "air_temp"))
                             for r in json.loads(get(CAIC.format(s=s, a=a, b=b)))]
                    time.sleep(0.4)
    out.mkdir(parents=True, exist_ok=True)
    with gzip.open(out / "stations.csv.gz", "wt", newline="") as f:
        csv.writer(f).writerows([("station", "time_utc", "mph", "gust", "dir", "temp_f")] + sorted({r[:2]: r for r in rows}.values(), key=lambda r: r[:2]))


def hourly(rows):
    """{hour: {"mph", "gust", "dir", "temp"}} from [(time, mph, gust, dir, temp)]: the readings within 30 minutes of the hour."""
    near, out = {}, {}
    for t, *x in rows:
        if x[0] is None:
            continue
        for h in {(t + H / 2).replace(minute=0, second=0), (t - H / 2).replace(minute=0, second=0) + H}:
            if abs(h - t) <= H / 2:
                near.setdefault(h, []).append(x)
    for h, x in near.items():
        w, temps = [(m, math.radians(d)) for m, _, d, _ in x if d is not None], [t for *_, t in x if t is not None]
        way = round(math.degrees(math.atan2(sum(a * math.sin(b) for a, b in w), sum(a * math.cos(b) for a, b in w)))) % 360 if w else None
        out[h] = {"mph": sum(a[0] for a in x) / len(x), "gust": max(max(a[0], a[1] or 0) for a in x), "dir": way, "temp": sum(temps) / len(temps) if temps else None}
    return out


def clean(hours, every_zero=False):
    """Without the iced hours: three or more 0s in a row, or six or more alike in speed and direction. every_zero: without any 0."""
    bad, spell = set(), []
    for h in [*sorted(hours), None]:
        x = hours.get(h)
        if spell and (h is None or h - spell[-1] != H or (x["mph"], x["mph"] and x["dir"]) != (hours[spell[-1]]["mph"], hours[spell[-1]]["mph"] and hours[spell[-1]]["dir"])):
            if len(spell) >= (6 if hours[spell[0]]["mph"] else 3):
                bad |= set(spell)
            spell = []
        spell.append(h)
    return {h: x for h, x in hours.items() if h not in bad and not (every_zero and x["mph"] == 0)}


def stations(path):
    rows = {}
    with gzip.open(path, "rt") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["station"], []).append((dt.datetime.fromisoformat(r["time_utc"].replace("Z", "+00:00")), *(float(r[k]) if r[k] else None for k in ("mph", "gust", "dir", "temp_f"))))
    return rows


def three_am(rows, station):
    """{day: the station's wind in hand at 3:40 am}: the mean from 2:15 to 3:15, or the avalanche center's row stamped 3:00."""
    got = {}
    for t, mph, *_ in rows:
        t = t.astimezone(MT)
        minute = t.hour * 60 + t.minute
        if mph is not None and (minute == 180 if station.startswith("CA") else 135 <= minute <= 195):
            got.setdefault(t.date(), []).append(mph)
    return {d: st.mean(x) for d, x in got.items()}


# ---- the page
def forecasts(path):
    """{(day, local hour, point): (raw mph, raw F)} of each day's 2 am run."""
    out = {}
    with gzip.open(path, "rt") as f:
        for r in csv.DictReader(f):
            run, t = (dt.datetime.fromisoformat(r[k].replace("Z", "+00:00")).astimezone(MT) for k in ("run_utc", "valid_utc"))
            if t.date() == run.date():
                out[t.date(), t.hour, r["point"]] = float(r["mph"]), float(r["temp_f_2m"])
    return out


def word(gust):
    return "likely" if gust >= sd.LIKELY else "possible" if gust >= sd.POSSIBLE else "none"


def winter(d):
    return d.year + (d.month == 12)


def mornings(station, rows, fc, every_zero=False):
    """{day: {"h": [(hour, raw, page mph, page F, measured mph, measured F, measured gust)], "now": 3 am's difference or None}} with ENOUGH hours or more; and the days without."""
    p, hours, now = aw.TOPS[HILLS[station]], clean(hourly(rows), every_zero), three_am(rows, station)
    out, lost = {}, []
    for d in sorted({k[0] for k in fc}):
        got = []
        for h in SKI:
            x, a, t = hours.get(dt.datetime.combine(d, dt.time(h), MT).astimezone(UTC)), fc.get((d, h, station)), fc.get((d, h, AIR[station]))
            if x and x["temp"] is not None and a and t:
                got.append((h, a[0], round(a[0] * BY[HILLS[station]]), round(t[1] - 3.6 * (FEET[station] - p["ground"]) / 1000), x["mph"], round(x["temp"]), x["gust"]))
        if len(got) < ENOUGH:
            lost.append(d)
            continue
        a = fc.get((d, 3, station))
        out[d] = {"h": got, "now": now[d] - round(a[0] * BY[HILLS[station]]) if d in now and a else None}
    return out, lost


def page(m, station):
    return [x[2] for x in m["h"]]


def day(m, mph):
    """What the page says from these winds, and what was measured."""
    cold, true = [sd.chill(x[3], w) for x, w in zip(m["h"], mph)], [sd.chill(x[5], round(x[4])) for x in m["h"]]
    mixed = [[sd.chill(x[5], w) for x, w in zip(m["h"], mph)], [sd.chill(x[3], round(x[4])) for x in m["h"]]]
    mid = lambda c: round(st.median(c))  # noqa: E731
    return {"said": word(max(mph) * sd.GUST), "was": word(max(x[6] for x in m["h"])), "top": max(mph), "cold": mid(cold) - mid(true), "worst": round(min(cold)) - round(min(true)),
            "wind only": mid(mixed[0]) - mid(true), "air only": mid(mixed[1]) - mid(true), "miss": sum(abs(w - x[4]) for w, x in zip(mph, m["h"])), "n": len(mph)}


# ---- the remedies, learned on the other winters
def learn(days):
    """({"factor"}, [the share for the morning, for the afternoon]) from {day: morning}."""
    x = [h for m in days for h in m["h"]]
    shares = []
    for early in (True, False):
        use = [(h[2], h[4], m["now"]) for m in days if m["now"] is not None for h in m["h"] if (h[0] < 12) == early]
        shares.append(min((k / 10 for k in range(11)), key=lambda k: sum(abs(max(0, a + k * d) - b) for a, b, d in use)))
    return sum(h[4] for h in x) / sum(h[1] for h in x), shares


def remedies(got):
    """{day: {"page", "factor", "now": [mph]}} and what each winter's others taught."""
    out, taught = {}, {}
    for w in sorted({winter(d) for d in got}):
        k, s = taught[w] = learn([m for d, m in got.items() if winter(d) != w])
        for d, m in got.items():
            if winter(d) == w:
                out[d] = {"page": page(m, None), "factor": [round(x[1] * k) for x in m["h"]],
                          "now": [round(max(0, x[2] + s[x[0] >= 12] * (m["now"] or 0))) for x in m["h"]]}
    return out, taught


# ---- the questions
def spells(days):
    out = []
    for d in sorted(days):
        if out and (d - out[-1][-1]).days <= 2:
            out[-1].append(d)
        else:
            out.append([d])
    return out


def redraws(groups, f, n=1000):
    rng = random.Random(50)
    return sorted(f([d for g in rng.choices(groups, k=len(groups)) for d in g]) for _ in range(n))


def size(r):
    lo, hi = r[50], r[949]
    return "Runs high" if lo > 1.10 else "Runs low" if hi < 0.90 else "About right" if lo >= 0.80 and hi <= 1.25 else "Not settled"


def holds(xs):
    """(verdict, {word: (mornings, of them 45+)})"""
    n = {w: (sum(x["said"] == w for x in xs), sum(x["said"] == w and x["was"] == "likely" for x in xs)) for w in ("none", "possible", "likely")}
    bad = [w for w, ok in (("none", n["none"][1] <= 0.2 * n["none"][0]), ("likely", n["likely"][1] >= 0.6 * n["likely"][0])) if n[w][0] >= 10 and not ok]
    return ("Don't hold up: " + " and ".join(bad) if bad else "Hold up" if min(n["none"][0], n["likely"][0]) >= 10 else "Too few"), n


def cold(xs):
    miss, far = st.mean(abs(x["cold"]) for x in xs), sum(abs(x["cold"]) > 10 for x in xs) / len(xs)
    return ("Holds up" if miss <= 5 and far <= 0.1 else "Doesn't hold up"), miss, far


def helps(new, old, groups):
    """[why not], empty when the remedy helps. new, old: {day: day()}."""
    off = lambda x, ds: sum(x[d]["miss"] for d in ds) / sum(x[d]["n"] for d in ds)  # noqa: E731
    ds, no = list(old), []
    if off(new, ds) > 0.9 * off(old, ds):
        no.append("under 10%")
    share = sum(x < 0 for x in redraws(groups, lambda g: off(new, g) - off(old, g))) / 1000
    if share < 0.9:
        no.append(f"better in {share:.0%} of redraws")
    ws = [w for w in WINTERS if sum(winter(d) == w for d in ds) >= 5]
    won = sum(off(new, x) < off(old, x) for w in ws for x in [[d for d in ds if winter(d) == w]])
    if len(ws) < 4 or won < (3 if len(ws) == 4 else 4):
        no.append(f"better in {won} of {len(ws)} winters")
    a, b = holds(new.values())[1], holds(old.values())[1]
    part = lambda n: n[1] / n[0] if n[0] else 0  # noqa: E731
    if a["none"][0] >= 10 and part(a["none"]) > part(b["none"]):
        no.append("more 45+ on 'none'")
    if a["likely"][0] >= 10 and part(a["likely"]) < part(b["likely"]):
        no.append("less 45+ on 'likely'")
    if cold(list(new.values()))[1] > cold(list(old.values()))[1]:
        no.append("cold worse")
    return no


def usual(got):
    """{day: the station's mean for that month over the other winters}"""
    x = {}
    for d, m in got.items():
        for h in m["h"]:
            x.setdefault((winter(d), d.month), []).append(h[4])
    return {d: st.mean(v for (w, mo), vs in x.items() if mo == d.month and w != winter(d) for v in vs) for d in got}


def weeks(days):
    """For all mornings, where the two-day rule would chain a winter into one spell."""
    out = {}
    for d in days:
        out.setdefault(d.toordinal() // 7, []).append(d)
    return list(out.values())


def judge(station, got, days, show=print, group=spells):
    """The verdicts of one station on these days."""
    groups = group(days)
    if len(days) < 40 or len(groups) < 25:
        show(f"  Too few: {len(days)} mornings, {len(groups)} spells")
        return ("Too few",)
    ways, taught = remedies(got)
    seen = {w: {d: day(got[d], ways[d][w]) for d in days} for w in ("page", "factor", "now")}
    p, hrs = seen["page"], [(d, x) for d in days for x in got[d]["h"]]
    ratio = lambda ds: sum(x[2] for d in ds for x in got[d]["h"]) / sum(x[4] for d in ds for x in got[d]["h"])  # noqa: E731
    r = redraws(groups, ratio)
    show(f"  {len(days)} mornings, {len(groups)} spells, {len(hrs)} hours; page {st.mean(x[2] for _, x in hrs):.1f} mph, measured {st.mean(x[4] for _, x in hrs):.1f}")
    show(f"  1 size: {ratio(days):.2f} (90% {r[50]:.2f} to {r[949]:.2f}): {size(r)}")
    u = usual(got)
    off = lambda ds: sum(p[d]["miss"] for d in ds) / sum(abs(u[d] - x[4]) for d in ds for x in got[d]["h"])  # noqa: E731
    share = sum(x < 1 for x in redraws(groups, off)) / 1000
    skill = "Beats the usual" if off(days) <= 0.9 and share >= 0.9 else "Doesn't beat the usual"
    show(f"  2 skill: misses by {sum(p[d]['miss'] for d in days) / len(hrs):.1f} mph, {off(days):.2f} of the usual's miss, less in {share:.0%} of redraws: {skill}")
    out = [size(r), skill]
    for w, x in seen.items():
        h, n = holds(x.values())
        c, miss, far = cold(list(x.values()))
        v = list(x.values())
        no = helps(x, p, groups) if w != "page" else None
        show(f"  {w}: miss {sum(a['miss'] for a in v) / len(hrs):.2f} mph; holds " + ", ".join(f"{k} {a} ({b} at 45+)" for k, (a, b) in n.items()) + f": {h}; cold misses by {miss:.1f} F, over 10 F on {far:.0%}: {c}"
             + ("" if no is None else "; HELPS" if not no else "; doesn't help: " + ", ".join(no)))
        show(f"     coldest hour misses by {st.mean(abs(a['worst']) for a in v):.1f}; leans {st.mean(a['cold'] for a in v):+.1f} F; 7 F or more too cold on {sum(a['cold'] <= -7 for a in v)}, too warm on {sum(a['cold'] >= 7 for a in v)};"
             f" wind forecast and air measured {st.mean(abs(a['wind only']) for a in v):.1f}, air forecast and wind measured {st.mean(abs(a['air only']) for a in v):.1f}")
        out += [h, c] + ([] if no is None else ["helps" if not no else "doesn't help"])
    if out[6] == out[9] == "helps":
        a, b = (sum(x["miss"] for x in seen[w].values()) for w in ("now", "factor"))
        show(f"  both help; station now is {a / b:.2f} of factor's miss")
    show("  taught: " + "; ".join(f"{w} factor {k:.2f}, shares {s[0]:.1f} {s[1]:.1f}" for w, (k, s) in taught.items()))
    calm = [d for d in days if p[d]["top"] >= 20 and max(x[4] for x in got[d]["h"]) < 10]
    gusts = [max(x[6] for x in got[d]["h"]) / m for d in days if (m := max(x[4] for x in got[d]["h"])) >= 17.5]
    show(f"  measured 45+ on {sum(x['was'] == 'likely' for x in p.values())}, 35 to 45 on {sum(x['was'] == 'possible' for x in p.values())}; page 20+ but every hour under 10 on {len(calm)}: {', '.join(map(str, calm))}")
    show(f"  strongest gust over strongest hour, hours of 17.5+: {st.median(gusts):.2f} ({len(gusts)})")
    for w in WINTERS:
        if ds := [d for d in days if winter(d) == w]:
            show(f"     {w}: {len(ds)} mornings, ratio {ratio(ds):.2f}, miss " + ", ".join(f"{k} {sum(x[d]['miss'] for d in ds) / sum(x[d]['n'] for d in ds):.1f}" for k, x in seen.items()))
    return tuple(out)


def corr(x):
    return st.correlation(*zip(*x)) if len(x) > 9 else float("nan")


def read(folder, stakes):
    rows, fc = stations(folder / "stations.csv.gz"), forecasts(folder / "hrrr_2am.csv.gz")
    powder = {}
    for r in csv.DictReader(open(stakes, encoding="utf-8")):
        d = dt.date.fromisoformat(r["date"])
        if r["resort"] in RESORT.values() and d.month in MONTHS and dt.date(2020, 12, 3) <= d <= dt.date(2026, 3, 31):
            powder.setdefault(d, set()).add(r["resort"])
    print(f"{len(powder)} powder mornings, {len(spells(powder))} spells")
    errors = {}
    for s in HILLS:
        verdicts = []
        for every_zero in (False, True):
            got, lost = mornings(s, rows[s], fc, every_zero)
            days = [d for d in got if d in powder]
            print(f"\n{s}, {RESORT[s]}{', every 0 dropped' if every_zero else ''}")
            verdicts.append(judge(s, got, days, print if not every_zero else lambda *_: None))
            if not every_zero:
                gone = [d for d in lost if d in powder]
                said = lambda ds: st.mean(fc[d, h, s][0] * BY[HILLS[s]] for d in ds for h in SKI if (d, h, s) in fc)  # noqa: E731
                print(f"  lost {len(gone)} powder mornings" + (f": the page's wind on them {said(gone):.1f}, on the rest {said(days):.1f}" if gone else ""))
                print(" All mornings (a description)")
                judge(s, got, list(got), group=weeks)
                own = [d for d in days if RESORT[s] in powder[d]]
                print(f" Its own {len(own)} powder mornings (a description)")
                x = [day(got[d], page(got[d], s)) for d in own]
                h, c = holds(x), cold(x)
                print(f"  ratio {sum(a[2] for d in own for a in got[d]['h']) / sum(a[4] for d in own for a in got[d]['h']):.2f}; holds {h[1]}; cold misses by {c[1]:.1f} F, over 10 F on {c[2]:.0%}")
        same = verdicts[0] == verdicts[1]
        print(f"  {'the same' if same else 'NOT the same'} with every 0 dropped: {verdicts[0]}" + ("" if same else f" against {verdicts[1]}"))
    print("\nHow alike are two stations' daily errors (measured less HRRR times its own overall factor)?")
    for s in (*HILLS, "CALVP", "CABTP"):
        hours = clean(hourly(rows[s]))
        x = {}
        for d in sorted({k[0] for k in fc}):
            pairs = [(hours[t]["mph"], fc[d, h, s][0]) for h in SKI if (t := dt.datetime.combine(d, dt.time(h), MT).astimezone(UTC)) in hours and (d, h, s) in fc]
            if len(pairs) >= ENOUGH:
                x[d] = st.mean(a for a, _ in pairs), st.mean(b for _, b in pairs)
        k = sum(a for a, _ in x.values()) / sum(b for _, b in x.values())
        errors[s] = {d: (a - k * b, a) for d, (a, b) in x.items()}
        print(f"  {s}: factor {k:.2f}, {len(x)} mornings")
    names = list(errors)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = sorted(errors[a].keys() & errors[b].keys())
            print(f"  {a} and {b}: errors {corr([(errors[a][d][0], errors[b][d][0]) for d in both]):.2f} on all {len(both)}, "
                  f"{corr([(errors[a][d][0], errors[b][d][0]) for d in both if d in powder]):.2f} on powder mornings; the winds themselves {corr([(errors[a][d][1], errors[b][d][1]) for d in both]):.2f}")


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[2])
    fetch(folder) if sys.argv[1] == "fetch" else read(folder, sys.argv[3])
