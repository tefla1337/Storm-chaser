#!/usr/bin/env python3
"""Is there anything for us in San Diego's West-WRF, at Alta or on its 3 km map? Rules, readings and limits: research/PLAN.md section 104. One-off.

  westwrf.py pull  PICS                       the pictures, each asked for once, slowly (rules: pull()); nothing on a schedule runs this
  westwrf.py gauges OUT.csv                   hourly SNOTEL water at the map's three gauges, summed 12z to 12z
  westwrf.py read  PICS OUT                   chart.csv and maps.csv, read by pixel; opens no report
  westwrf.py check PICS OUT                   line against the chart's own lower panel, map against chart; opens no report
  westwrf.py score OUT RUNS NBM CLIMO GAUGES  the two readings, printed
  westwrf.py after OUT RUNS NBM CLIMO         looks taken once those were in, no say

PICS: a folder outside this repo (the pictures are CW3E's, research use only, and are not republished here). RUNS: a runs-<season> checkout. NBM: the folder
blend_archive_fetch.py wrote (product asnow). CLIMO: a checkout of climo. Needs numpy and Pillow.
"""
import collections
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))

BASE = "https://cw3e.ucsd.edu/images"
SEASON = "2026-2027"
GAP, CAP = 8.5, 200                 # seconds between requests; pictures in all, tries that failed included
CHART_RUNS = dt.date(2026, 11, 17), dt.date(2026, 12, 29)
MAP_RUNS = dt.date(2026, 11, 17), dt.date(2026, 12, 23)
MODELS = "WWRF_3km_GFS", "WWRF_9km_GFS"
LEADS = {1: 36, 3: 84, 5: 132}      # day: the hour its 24 hours end
H = dt.timedelta(hours=1)

# The chart, in pixels (2038 by 1634, the same frame on every one).
LEFT, STEP3, STEPS, ZERO, TOP = 163, 689 / 56, 57, 644, 139     # x of hour 0, pixels in 3 hours, points of the line, y of 0 inches, y of the frame's top
SIZE = 1634, 2038
MAJOR = 10.0                        # inches between the numbered ticks, read off each picture by eye
MAJORS = {"2026122600": 20.0}         # run: another spacing, where the picture has one
AMOUNTS = (0, 1, 2, 4, 6, 8, 12, 18, 24, 36, 48, 72)
SHADES = ((0, 235, 255), (0, 133, 255), (0, 31, 255), (38, 188, 13), (156, 225, 6), (255, 244, 0), (255, 188, 0), (255, 139, 0), (255, 7, 0), (114, 41, 155),
          (174, 133, 198), (215, 194, 226))

# The map, in pixels: plain latitude and longitude.
WEST, NORTH = (108.5, -125.0), (90.5, 50.0)
DEGREE = 1231.5 / 20
BAR_X, BAR_TOP, BAR_END = 1536, 90.5, 1322.5
MM = (.1, 1, 2.5, 5, 7.5, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 225, 250)
LAND = 229
GAUGES = {"1308:UT:SNTL": ("Alta", 40.59124, -111.63775), "766:UT:SNTL": ("Alta", 40.56914, -111.65852), "689:WY:SNTL": ("Jackson", 43.51687, -110.91258)}
PLACES = "Alta", "Jackson"


def days(first, last):
    while first <= last:
        yield f"{first:%Y%m%d}00"
        first += dt.timedelta(1)


def chart_url(run):
    return f"{BASE}/snow_accumulated_meteogram/{SEASON}/WWRF_9km_ENS/ALT/{run}/1/snow_accumulated_meteogram__{SEASON}__WWRF_9km_ENS__ALT__{run}__1__F168.png"


def map_url(model, run, hour):
    return f"{BASE}/snow_24h_map/{SEASON}/{model}/WCQPF/{run}/1/snow_24h_map__{SEASON}__{model}__WCQPF__{run}__1__F{hour:03d}.png"


class Stop(Exception):
    """The site said no, or failed again and again: nothing more is asked of it."""


def http(url):
    """(status, bytes, last-modified)"""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "storm-research-lookup"}), timeout=90) as r:
            return r.status, r.read(), r.headers.get("Last-Modified", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""
    except OSError as e:
        return 0, str(e).encode(), ""


def pull(urls, out, get=http, wait=time.sleep, clock=time.time):
    """Each picture asked for once, ever: one at a time, GAP apart, CAP in all. A picture asked for before is never asked for again, had or missing."""
    out = pathlib.Path(out)
    log = out / "asked.csv"
    asked = [x.split(",") for x in log.read_text().splitlines()] if log.exists() else []
    seen, last, bad = {a[1] for a in asked}, float(asked[-1][0]) if asked else 0, 0
    for url in urls:
        name = url.rsplit("/", 1)[1]
        if name in seen:
            continue
        if len(seen) >= CAP:
            raise Stop(f"{CAP} pictures asked for: the limit")
        wait(max(0, last + GAP - clock()))
        last = clock()
        status, body, when = get(url)
        good = status == 200 and body[:4] == b"\x89PNG"
        if good:
            (out / name).write_bytes(body)
        seen.add(name)
        with log.open("a") as f:
            f.write(f"{last:.0f},{name},{status},{len(body)},{when.replace(',', '')}\n")
        if status in (401, 403, 429):
            raise Stop(f"the site answered {status}")
        bad = 0 if good else bad + 1
        if bad == 3:
            raise Stop("three in a row failed")
    return len(seen)


# ---------- reading ----------
def picture(path):
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGBA").convert("RGB")).astype(int)


def framed(a):
    """The chart moved so its upper left panel's frame sits where the numbers above have it: a few pictures are 2 pixels narrower or 6 wider."""
    if a.shape[0] != SIZE[0] or abs(a.shape[1] - SIZE[1]) > 8:
        raise ValueError(f"size {a.shape}")
    dark = a.sum(2) < 250
    x = [i for i in range(145, 162) if dark[TOP:ZERO, i].mean() > .95]
    y = [i for i in range(636, 653) if dark[i, 160:850].mean() > .95]
    if len(x) != 1 or len(y) != 1:
        raise ValueError(f"no frame: {x} {y}")
    return np.roll(a, (ZERO - y[0], 153 - x[0]), (0, 1))


def scale(a, major):
    """Inches per pixel from the numbered ticks, which must sit at even steps above 0."""
    dark = 255 - a[TOP - 5:ZERO + 8, 140:146].mean((1, 2))
    rows, at = np.where(dark > 80)[0], []
    for r in np.split(rows, np.where(np.diff(rows) > 1)[0] + 1):
        if len(r):
            at.append(TOP - 5 + float((r * dark[r]).sum() / dark[r].sum()))
    if len(at) < 2 or abs(at[-1] - ZERO) > 1.5:
        raise ValueError(f"numbered ticks at {at}")
    step = (at[-1] - at[0]) / (len(at) - 1)
    if any(abs(y - (at[-1] - i * step)) > 1.2 for i, y in enumerate(reversed(at))):
        raise ValueError(f"ticks not evenly spaced: {at}")
    return major / step


def line(a, per):
    """The blue line at every 3 hours, inches. Within 3 pixels of 0 the frame can hide it: the value before stands. A gap higher up is refused."""
    blue = (a[..., 2] > 150) & (a[..., 0] < 130) & (a[..., 1] < 130) & (a[..., 2] - a[..., 0] > 60)
    out = []
    for k in range(STEPS):
        x = round(LEFT + k * STEP3)
        mid = [np.where(blue[TOP:ZERO, c])[0].mean() + TOP for c in range(x - 2, x + 3) if blue[TOP:ZERO, c].any()]
        out.append((ZERO - float(np.mean(mid))) * per if mid else None)
    for k, v in enumerate(out):
        if v is None:
            if k and out[k - 1] > 3 * per:
                raise ValueError(f"the line is lost at step {k}")
            out[k] = out[k - 1] if k else 0.0
    if any(b < a_ - 2.5 * per for a_, b in zip(out, out[1:])):
        raise ValueError("a running total that falls")
    return out


def shares(a, k):
    """Share of members at or over each of AMOUNTS, k steps in, from the lower panel."""
    col = a[849:1351, round(153 + min(k + .5, 55.5) * 708 / 56)]
    gap = np.abs(col[:, None] - np.array(SHADES)[None]).sum(2)
    cls = np.where(gap.min(1) < 60, gap.argmin(1), -1)
    return np.array([(cls >= i).mean() for i in range(len(SHADES))])


def from_shares(p):
    """(average, median) those shares stand for, straight lines between the amounts; 72" and up taken to end at 96."""
    t, q = np.array([*AMOUNTS, 96.0]), np.array([*p, 0.0])
    return float(((q[1:] + q[:-1]) / 2 * np.diff(t)).sum()), float(np.interp(-.5, -q, t))


def steps_of(a):
    """[(color, mm)]: the color bar of this very picture. Where its palette gives several steps one color, their joint middle."""
    size, runs, out = (BAR_END - BAR_TOP) / len(MM), [], []
    for i in range(len(MM)):
        c = tuple(int(v) for v in a[round(BAR_END - (i + .5) * size), BAR_X])
        if runs and runs[-1][0] == c:
            runs[-1][1].append(i)
        else:
            runs.append((c, [i]))
    if len(runs) < 12:
        raise ValueError("color bar not where it should be")
    for c, i in runs:
        out.append((c, (MM[i[0]] + (MM[i[-1] + 1] if i[-1] + 1 < len(MM) else 300)) / 2))
    return out


def pixel(lat, lon):
    return round(WEST[0] + (lon - WEST[1]) * DEGREE), round(NORTH[0] + (NORTH[1] - lat) * DEGREE)


def spot(a, bar, lat, lon, half):
    """Average mm over the square of pixels around a point. Land with no color is 0; a border's pixel is left out.
    A step's edge is drawn in the bar's color and its inside a tenth see-through, the land's gray coming up from under it: both are that step."""
    x, y = pixel(lat, lon)
    box = a[y - half:y + half + 1, x - half:x + half + 1].reshape(-1, 3)
    c = np.array([c for c, _ in bar])
    colors, mm = np.vstack([c, c * .9 + LAND * .1, [LAND] * 3]), np.array([v for _, v in bar] * 2 + [0.0])
    gap = np.abs(box[:, None] - colors[None]).sum(2)
    ok = gap.min(1) <= 24
    if ok.mean() < .5:
        raise ValueError("too few pixels of a known color")
    return float(mm[gap.argmin(1)][ok].mean())


def read(pics, out):
    pics, out = pathlib.Path(pics), pathlib.Path(out)
    rows, bad = [], []
    for run in days(*CHART_RUNS):
        p = pics / chart_url(run).rsplit("/", 1)[1]
        try:
            a = framed(picture(p))
            per = scale(a, MAJORS.get(run, MAJOR))
            rows.append([run, round(per, 5), *(round(v, 2) for v in line(a, per))])
        except (OSError, ValueError) as e:
            bad.append((run, str(e)))
    with (out / "chart.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["run", "inch_per_px", *(f"h{3 * k}" for k in range(STEPS))], *rows])
    maps = []
    for run in days(*MAP_RUNS):
        for h in (36, 84):
            for m in MODELS:
                try:
                    a = picture(pics / map_url(m, run, h).rsplit("/", 1)[1])
                    bar = steps_of(a)
                    for g, (_, lat, lon) in GAUGES.items():
                        maps.append([run, h, m, g, *(round(spot(a, bar, lat, lon, n), 2) for n in (1, 3))])
                except (OSError, ValueError) as e:
                    bad.append((f"{run} {m} {h}", str(e)))
    with (out / "maps.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["run", "hour", "model", "gauge", "mm", "mm_wide"], *maps])
    print(f"{len(rows)} charts and {len(maps) // 3} maps read; not read: {bad or 'none'}")


def charts(out):
    with (pathlib.Path(out) / "chart.csv").open() as f:
        return {r["run"]: {3 * k: float(r[f"h{3 * k}"]) for k in range(STEPS)} | {"per": float(r["inch_per_px"])} for r in csv.DictReader(f)}


def maps_mm(out, col="mm"):
    """{(run, hour, model, place): mm}, a place's gauges averaged"""
    got = collections.defaultdict(list)
    with (pathlib.Path(out) / "maps.csv").open() as f:
        for r in csv.DictReader(f):
            got[r["run"], int(r["hour"]), r["model"], GAUGES[r["gauge"]][0]].append(float(r[col]))
    return {k: sum(v) / len(v) for k, v in got.items()}


def check(pics, out):
    c, m = charts(out), maps_mm(out)
    off, med = [], []
    for run, v in c.items():
        a = framed(picture(pathlib.Path(pics) / chart_url(run).rsplit("/", 1)[1]))
        for k in (12, 28, 44, 55):
            avg, mid = from_shares(shares(a, k))
            if v[3 * k] >= 3:
                off.append((v[3 * k] - avg) / avg)
                med.append((v[3 * k] - mid) / mid)
    off, med = np.array(off), np.array(med)
    print(f"line over the lower panel's average, {len(off)} looks at 3\"+: middle {np.median(off):+.1%}, from {off.min():+.1%} to {off.max():+.1%}; over its median: middle {np.median(med):+.1%}")
    print(f"inches a pixel: {min(v['per'] for v in c.values()):.3f} to {max(v['per'] for v in c.values()):.3f}")
    for h in (36, 84):
        s = sum(c[r][h] - c[r][h - 24] for r in c if (r, h, MODELS[1], "Alta") in m)
        w = {x: sum(m[r, h, x, "Alta"] for r in c if (r, h, x, "Alta") in m) / 25.4 for x in MODELS}
        print(f"hour {h}: chart {s:.1f} in; maps {', '.join(f'{k} {v:.2f} in' for k, v in w.items())}; chart over the 9 km map {s / w[MODELS[1]]:.1f}")


# ---------- what fell ----------
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={}&elements=PREC&duration=HOURLY&beginDate=2026-11-16%2000:00&endDate=2026-12-30%2023:00"


def gauges(path):
    """24 h water to 12z (4 am on the gauges' PST clock), inches. The middle of the readings within 1 hour of each end, since hourly gauges jitter."""
    rows = []
    for g in GAUGES:
        with urllib.request.urlopen(AWDB.format(g), timeout=120) as r:
            v = {dt.datetime.strptime(x["date"], "%Y-%m-%d %H:%M"): x["value"] for x in json.loads(r.read())[0]["data"][0]["values"] if x.get("value") is not None}
        at = {}
        for d in (dt.datetime(2026, 11, 17, 4) + dt.timedelta(i) for i in range(44)):
            near = [v[t] for t in (d - H, d, d + H) if t in v]
            if near:
                at[d.date()] = float(np.median(near))
        rows += [[g, d, round(max(0, at[d] - at[d - dt.timedelta(1)]), 2)] for d in at if d - dt.timedelta(1) in at]
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows([["gauge", "morning", "water_in"], *rows])
    print(len(rows), "gauge days")


# ---------- scoring ----------
def factors(said, fell, weeks):
    """What fell over what was said, on the other weeks."""
    return np.array([fell[weeks != w].sum() / s if (s := said[weeks != w].sum()) > 0 else 1.0 for w in weeks])


def gain(a, b, weeks, seed=104, draws=2000):
    """How much smaller the misses a are than b, as a share of b's, with the 90% range from whole weeks redrawn."""
    u = np.unique(weeks)
    A, B = (np.array([x[weeks == w].sum() for w in u]) for x in (a, b))
    i = np.random.default_rng(seed).integers(0, len(u), (draws, len(u)))
    d = B[i].sum(1)
    g = 1 - A[i].sum(1)[d > 0] / d[d > 0]
    return 1 - A.sum() / B.sum(), *np.quantile(g, (.05, .95))


def chart_word(leads, n_min=30):
    """leads: {day: (n, (a) gain and range over the best held, (b) the same over our start, does (b) beat the mix with NBM)}, days 3 and 5 only."""
    word = "NOTHING SHOWN"
    for n, a, b, beats in leads.values():
        for g, need, ok in ((a, .10, True), (b, .05, beats)):
            if n >= n_min and ok and g[0] >= need:
                if g[1] > 0:
                    return "WORTH FOLLOWING"
                word = "A LEAD"
    return word


def map_word(g):
    return "NOT SHOWN" if g[0] < .10 else "SHARPER HELPS" if g[1] > 0 else "A LEAD"


def fell_at_alta(climo, reported):
    """{report morning: inches}: the Collins stake's day before, then the resort's report."""
    out = {}
    with open(reported) as f:
        for r in csv.reader(x for x in f if not x.startswith("#")):
            if len(r) > 3 and r[1] == "alta" and r[3] in ("reported", "history"):
                out[dt.date.fromisoformat(r[0])] = float(r[2])
    with open(pathlib.Path(climo) / "data/alta_collins_daily.csv") as f:
        for r in csv.DictReader(f):
            if r["new_snow"]:
                out[dt.date.fromisoformat(r["date"]) + dt.timedelta(1)] = float(r["new_snow"])
    return out


def utah(runs, run, end):
    """(middle of the two families over the 24 hours to `end`, widest range), or None"""
    import fam_total as ft
    try:
        r = ft.read_run(pathlib.Path(runs), "CLN", run, [end - 24 * H, end])
    except (ValueError, OSError):
        return None
    if any("total" not in r[f] for f in ("ecmwf", "gefs")):
        return None
    t = [r[f]["total"] for f in ("ecmwf", "gefs")]
    return sum(sum(x) / 2 for x in t) / 2, max(x[1] - x[0] for x in t)


def nbm_days(folder):
    """{(run date, morning): inches at Alta} for whole 12z to 12z days made of 6 h pieces of the 06z run"""
    got = collections.defaultdict(dict)
    for p in pathlib.Path(folder).glob("blend/asnow/????-??.csv"):
        with p.open() as f:
            for r in csv.DictReader(f):
                if r["site"] == "CLN" and r["period_h"] == "6":
                    t = dt.datetime.strptime(r["valid_end"], "%Y-%m-%dT%HZ")
                    got[r["run_date"], (t + 11 * H).date()][t.hour] = float(r["asnow"]) * 39.3701
    return {k: sum(v.values()) for k, v in got.items() if sorted(v) == [0, 6, 12, 18]}


def week(d):
    return d.isocalendar()[1]


def our_calls(path, c, truth, last):
    """(issued, mornings, our inches, West-WRF's from that day's 00z run, fell) for our first call of a day on each finished Alta storm the chart reaches"""
    rows, seen = [], set()
    with open(path) as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            if r["site"] != "CLN" or r["source"] != "system" or not r["snow_from"] or (k := (r["issued"], r["snow_from"], r["snow_to"])) in seen:
                continue
            a, b = (dt.date.fromisoformat(r[x]) for x in ("snow_from", "snow_to"))
            run = f"{dt.date.fromisoformat(r['issued']):%Y%m%d}00"
            h = [int((dt.datetime(d.year, d.month, d.day, 12) - dt.datetime.strptime(run, "%Y%m%d%H")) / H) for d in (a - dt.timedelta(1), b)]
            if b > last or run not in c or h[0] < 0 or h[1] > 168:
                continue
            seen.add(k)
            rows.append((r["issued"], f"{a} to {b}", float(r["snow_ml"]), c[run][h[1]] - c[run][h[0]], sum(truth[a + dt.timedelta(i)] for i in range((b - a).days + 1))))
    return rows


def score(out, runs, nbm, climo, gauge_file):
    c, truth, n6 = charts(out), fell_at_alta(climo, HERE.parent / "live/reported.csv"), nbm_days(nbm)
    word, wide = {}, 0
    for day, end in LEADS.items():
        rows, lost = [], collections.Counter()
        for run in days(*CHART_RUNS):
            t0 = dt.datetime.strptime(run, "%Y%m%d%H")
            t = t0 + end * H
            u, n, w, f = utah(runs, run, t.replace(tzinfo=dt.timezone.utc)), n6.get((f"{t0:%Y-%m-%d}", t.date())), c.get(run), truth.get(t.date())
            if t.date() > dt.date(2026, 12, 30):
                continue
            for name, v in (("Utah", u), ("NBM", n), ("West-WRF", w), ("report", f)):
                lost[name] += v is None
            if None in (u, n, w, f):
                continue
            wide += u[1] > 1
            rows.append((t.date(), w[end] - w[end - 24], u[0], n, (u[0] + n) / 2, f))
        ww, ut, nb, both, fell = np.array([r[1:] for r in rows]).T
        weeks = np.array([week(r[0]) for r in rows])
        said = {"West-WRF": ww, "Utah's middle": ut, "NBM": nb, "Both": both}
        lev = {k: v * factors(v, fell, weeks) for k, v in said.items()}
        print(f"\nDAY {day}: {len(rows)} mornings, {(fell >= 1).sum()} with 1\"+, {(fell >= 6).sum()} with 6\"+, {fell.sum():.1f} in fell; missing {dict(lost)}")
        for k, v in said.items():
            x = lev[k]
            hits = [f"{((z >= 6) & (fell >= 6)).sum()} caught {((z < 6) & (fell >= 6)).sum()} missed {((z >= 6) & (fell < 6)).sum()} false" for z in (v, x)]
            print(f"  {k:14} said {v.sum():6.1f}  miss {np.abs(v - fell).mean():.2f} lean {(v - fell).mean():+.2f} [{hits[0]}]  factor {fell.sum() / v.sum():.2f}"
                  f"  after it: miss {np.abs(x - fell).mean():.2f} [{hits[1]}]  r {np.corrcoef(v, fell)[0, 1]:.2f}")
        miss = {k: np.abs(v - fell) for k, v in lev.items()}
        best = min(("Utah's middle", "NBM", "Both"), key=lambda k: miss[k].sum())
        start = "NBM" if day == 1 else "Utah's middle"
        other = "Utah's middle" if day == 1 else "NBM"
        mix, mix_n = (np.abs((lev[k] + lev[start]) / 2 - fell) for k in ("West-WRF", other))
        a, b, b_n = gain(miss["West-WRF"], miss[best], weeks), gain(mix, miss[start], weeks), gain(mix_n, miss[start], weeks)
        fmt = "{:+.0%} ({:+.0%} to {:+.0%})".format
        print(f"  (a) over the best held ({best}): {fmt(*a)}   (b) half and half with {start}: {fmt(*b)}; the same with {other}: {fmt(*b_n)}")
        for i, r in enumerate(rows):
            if max(r[1:]) >= 3:
                print(f"    {r[0]}  WW {r[1]:4.1f}  Utah {r[2]:4.1f}  NBM {r[3]:4.1f}  fell {r[5]:4.1f}")
        if day > 1:
            word[day] = len(rows), a, b, b[0] > b_n[0]
    print(f"\nREADING 1: {chart_word(word)}   (Utah totals known only within more than 1 inch: {wide})")

    print("Our own calls beside it, no say:")
    for r in our_calls(HERE.parent / "live/forecasts.csv", c, truth, dt.date(2026, 12, 30)):
        print("  issued {} for {}: ours {:.0f}, West-WRF {:.1f}, fell {:.1f}".format(*r))

    water = collections.defaultdict(dict)
    with open(gauge_file) as f:
        for r in csv.DictReader(f):
            place = GAUGES[r["gauge"]][0]
            water[place, dt.date.fromisoformat(r["morning"])][r["gauge"]] = float(r["water_in"])
    need = collections.Counter(p for p, *_ in GAUGES.values())
    for col in ("mm", "mm_wide"):
        m, sharp, flat, wk = maps_mm(out, col), [], [], []
        print(f"\nMAPS, {'3 by 3 pixels' if col == 'mm' else '7 by 7 pixels, no say'}")
        for place in PLACES:
            for h in (36, 84):
                rows = []
                for run in days(*MAP_RUNS):
                    d = (dt.datetime.strptime(run, "%Y%m%d%H") + h * H).date()
                    f, v = water[place, d], [m.get((run, h, x, place)) for x in MODELS]
                    if len(f) == need[place] and None not in v:
                        rows.append((d, v[0] / 25.4, v[1] / 25.4, sum(f.values()) / len(f)))
                s, n, fell = np.array([r[1:] for r in rows]).T
                weeks = np.array([week(r[0]) for r in rows])
                e3, e9 = (np.abs(v * factors(v, fell, weeks) - fell) for v in (s, n))
                sharp, flat, wk = [*sharp, *e3], [*flat, *e9], [*wk, *weeks]
                print(f"  {place:8} day {(h - 12) // 24}: {len(rows)} days, {fell.sum():.1f} in fell; 3 km said {s.sum():.1f} missed {np.abs(s - fell).mean():.3f}, after factor {e3.mean():.3f}; "
                      f"9 km said {n.sum():.1f} missed {np.abs(n - fell).mean():.3f}, after {e9.mean():.3f}; 3 km's gain " + "{:+.0%} ({:+.0%} to {:+.0%})".format(*gain(e3, e9, weeks)))
        g = gain(np.array(sharp), np.array(flat), np.array(wk))
        print("  all: {:+.0%} ({:+.0%} to {:+.0%})".format(*g) + (f"\nREADING 2: {map_word(g)}" if col == "mm" else ""))


def after(out, runs, nbm, climo):
    """Looks taken once the readings were in, no say: the chart's clock against the maps', West-WRF's window 6 hours earlier, the big mornings, and all days beside NBM alone."""
    c, m, truth, n6 = charts(out), maps_mm(out), fell_at_alta(climo, HERE.parent / "live/reported.csv"), nbm_days(nbm)
    for h in (36, 84):
        r = [x for x in days(*MAP_RUNS) if x in c and (x, h, MODELS[1], "Alta") in m]
        print(f"hour {h}: chart against the 9 km map, r by hours the chart's window is moved:", " ".join(
            f"{k:+d}: {np.corrcoef([c[x][h + k] - c[x][h + k - 24] for x in r], [m[x, h, MODELS[1], 'Alta'] for x in r])[0, 1]:.2f}" for k in (-6, -3, 0, 3, 6)))
    for day, end in LEADS.items():
        rows = []
        for run in days(*CHART_RUNS):
            t0 = dt.datetime.strptime(run, "%Y%m%d%H")
            t = t0 + end * H
            n, f, v = n6.get((f"{t0:%Y-%m-%d}", t.date())), truth.get(t.date()), c.get(run)
            if t.date() <= dt.date(2026, 12, 30) and None not in (n, f, v):
                u = utah(runs, run, t.replace(tzinfo=dt.timezone.utc))
                rows.append((week(t.date()), v[end] - v[end - 24], v[end - 6] - v[end - 30], n, f, u[0] if u else np.nan))
        weeks, now, early, n, fell, u = np.array(rows).T
        off = lambda v, k: np.abs(v[k] * factors(v[k], fell[k], weeks[k]) - fell[k])  # noqa: E731
        every, both = np.ones(len(rows), bool), np.isfinite(u)
        big = both & (fell >= 6)
        print(f"day {day}: all {len(rows)} mornings, after the factor: West-WRF {off(now, every).mean():.2f}, NBM {off(n, every).mean():.2f}, gain " + "{:+.0%} ({:+.0%} to {:+.0%})".format(*gain(off(now, every), off(n, every), weeks)))
        x, held, start = off(early, both), off((u + n) / 2, both), n if day == 1 else u
        mix = np.abs((early[both] * factors(early[both], fell[both], weeks[both]) + start[both] * factors(start[both], fell[both], weeks[both])) / 2 - fell[both])
        print(f"  its window 6 hours earlier: r {np.corrcoef(now[both], fell[both])[0, 1]:.2f} to {np.corrcoef(early[both], fell[both])[0, 1]:.2f}, miss {off(now, both).mean():.2f} to {x.mean():.2f}, "
              + "over Both {:+.0%} ({:+.0%} to {:+.0%})".format(*gain(x, held, weeks[both])) + ", mixed with our start {:+.0%} ({:+.0%} to {:+.0%})".format(*gain(mix, off(start, both), weeks[both])))
        print(f"  {big.sum()} mornings of 6\"+: fell {fell[big].sum():.1f}, West-WRF {now[big].sum():.1f}, Utah {u[big].sum():.1f}, NBM {n[big].sum():.1f}; the other {(both & ~big).sum()}: "
              f"fell {fell[both & ~big].sum():.1f}, West-WRF {now[both & ~big].sum():.1f}, Utah {u[both & ~big].sum():.1f}, NBM {n[both & ~big].sum():.1f}")


def main(argv):
    what, *rest = argv
    if what == "pull":
        urls = [chart_url(r) for r in days(*CHART_RUNS)] + [map_url(m, r, h) for r in days(*MAP_RUNS) for h in (36, 84) for m in MODELS]
        print(pull(urls, rest[0]), "pictures asked for in all")
    else:
        {"gauges": gauges, "read": read, "check": check, "score": score, "after": after}[what](*rest)


if __name__ == "__main__":
    main(sys.argv[1:])
