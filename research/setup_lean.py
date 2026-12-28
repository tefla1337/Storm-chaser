#!/usr/bin/env python3
"""Does a forecaster's read of the weather setup say when our snow number will be beaten or missed at Alta and Jackson? Rules: research/PLAN.md section 77. No number of ours comes from here.

Usage (DATA: a checkout of research-data as miss_patterns.py needs it; SKY holds what `pull` saved):
    setup_lean.py pull   DATA SKY                    moisture, stability and jet of every run that has a total of ours to grade, five members of the American ensemble
    setup_lean.py pack   SKY OUT.npz                 every saved run in one file, as research-data keeps it (past-storms/sky.npz)
    setup_lean.py counts DATA SKY                    how many totals and storms lean each way, forecasts only: no snow report is opened
    setup_lean.py trial  DATA SKY                    how often each word comes up on invented reports
    setup_lean.py score  DATA SKY OUT.md --reviewed  the one read

The storms, our number and the readings are miss_patterns.py's (section 78). Tests: pipeline/test_setup_lean.py. Needs numpy; pull needs pygrib and requests.
"""
import collections
import contextlib
import datetime as dt
import multiprocessing
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import miss_patterns as mp  # noqa: E402
import past_storms as past  # noqa: E402

PLACES = list(past.PTS)
JET = np.arange(60, 24.9, -1.0)                                   # latitudes of the 250 mb wind, down each place's own meridian
# what is read: (GRIB name, level): (saved as, the rerun's file). The live runs give relative humidity, the rerun only specific humidity.
WANT = {("TMP", "500 mb"): ("t5", "tmp_pres_abv700mb"), ("SPFH", "700 mb"): ("r7", "spfh_pres_abv700mb"), ("SPFH", "500 mb"): ("r5", "spfh_pres_abv700mb"),
        ("RH", "700 mb"): ("r7", None), ("RH", "500 mb"): ("r5", None), ("UGRD", "250 mb"): ("u", "ugrd_pres_abv700mb"), ("VGRD", "250 mb"): ("v", "vgrd_pres_abv700mb")}
SKY = ("t5", "r7", "r5", "u", "v")


# ---------- the pull ----------
def wanted(day, m):
    """[(saved as, is it specific humidity, hour, url, byte range)] of one member."""
    if day.year < 2020:
        files = [f"{past.REF}/{day:%Y}/{day:%Y%m%d}00/{m}/Days%3A1-10/{f}_{day:%Y%m%d}00_{m}.grib2" for f in sorted({f for _, f in WANT.values() if f})]
    else:
        files = [f"{past.OPS}/gefs.{day:%Y%m%d}/00/atmos/pgrb2ap5/{'gec00' if m == 'c00' else 'ge' + m}.t00z.pgrb2a.0p50.f{h:03d}" for h in past.AIR]
    out = []
    for u in files:
        x = past.get(u + ".idx")
        rows = [r.split(":") for r in x.decode().strip().splitlines()] if x else []
        for n, r in enumerate(rows):
            k, h = WANT.get((r[3], r[4])), r[5].split(" ")[0]
            if k and r[5].endswith("hour fcst") and h.isdigit() and int(h) in past.AIR:
                out.append((k[0], r[3] == "SPFH", int(h), u, (int(r[1]), int(rows[n + 1][1]) - 1 if n + 1 < len(rows) else "")))
    return out


def column(msg):
    """(latitude, place): the wind down each place's meridian, at the nearest half degree."""
    import pygrib
    g = pygrib.fromstring(msg)
    dx, la1, lo1 = g["iDirectionIncrementInDegrees"], g["latitudeOfFirstGridPointInDegrees"], g["longitudeOfFirstGridPointInDegrees"]
    lon = np.rint(np.array([lo for _, lo in past.PTS.values()]) * 2) / 2
    return g.values[np.ix_(np.rint((la1 - JET) / dx).astype(int), np.rint((lon % 360 - lo1) / dx).astype(int))].astype("f4")


def saturated(t):
    """Vapor pressure at saturation (Pa) the way the American model writes its relative humidity (t in C): over water at freezing, over ice below -20 C, a mix between. Against a live run's own field: 0.4% apart at 700 mb, 0.2% at 500."""
    r = 273.16 / (t + 273.15)
    over = lambda heat, gain: 610.78 * r ** (gain / 461.5) * np.exp((heat / (461.5 * 273.16) + gain / 461.5) * (1 - r))          # noqa: E731
    wet = np.clip((t + 20.01) / 20, 0, 1)
    return wet * over(2.5e6, 4185.5 - 1846) + (1 - wet) * over(2.5e6 + 3.3358e5, 2106 - 1846)


def humidity(q, t, mb):
    """Relative humidity (%) from specific humidity (kg/kg) and temperature (C)."""
    return np.clip(100 * q * mb * 100 / (.622 + .378 * q) / saturated(t), 0, 100)


def one_run(job):
    out, day, t7 = job
    f = out / f"{day}.npz"
    if f.exists():
        return
    with ThreadPoolExecutor(16) as ex:
        want = [(i, *w) for i, ws in enumerate(ex.map(lambda m: wanted(day, m), past.MEMBERS)) for w in ws]
        got = list(ex.map(lambda w: past.get(w[4], w[5]), want))
    n = (len(past.MEMBERS), len(past.AIR))
    x = {k: np.full((*n, *((len(JET),) if k in "uv" else ()), len(PLACES)), np.nan, "f4") for k in SKY}
    dry = np.zeros(2, bool)
    for (i, k, specific, h, _, _), msg in zip(want, got):
        if msg:
            x[k][i, past.AIR.index(h)] = column(msg) if k in "uv" else past.value(msg, k)
            dry[["r7", "r5"].index(k) if k in ("r7", "r5") else 0] |= specific
    if short := {k: int(np.isnan(v).sum()) for k, v in x.items() if np.isnan(v).any()}:
        return print(day, "not whole:", short, flush=True)
    x["t5"] -= 273.15
    if dry.any():
        x["r7"], x["r5"] = humidity(x["r7"], t7, 700), humidity(x["r5"], x["t5"], 500)
    np.savez_compressed(f.with_suffix(".tmp.npz"), **{k: v.astype("f4") for k, v in x.items()})
    f.with_suffix(".tmp.npz").rename(f)


def pull(data, out):
    out.mkdir(parents=True, exist_ok=True)
    ours, runs, days = mp.rg.gather(data), dict(past.saved(data / "past-storms")), set()
    for c in FACES:
        _, day, _, _, number, _, raw, *_ = rows(data, c, mp.our_numbers(ours[c]))
        seen = ~np.isnan(number)
        days |= {d for d, n, r in zip(day, np.nan_to_num(number), raw * number[seen].sum() / raw[seen].sum()) if max(n, r) >= mp.FLOOR - 1}          # an inch under too: the stand-in's level moves a little
    days = sorted(days)
    with ProcessPoolExecutor(4) as ex:
        for n, _ in enumerate(ex.map(one_run, [(out, d, runs[d]["t"]) for d in days]), 1):
            if n % 20 == 0:
                print(n, "of", len(days), dt.datetime.now().strftime("%H:%M:%S"), flush=True)


# ---------- what a forecaster would look at ----------
FACES = {"CLN": 290, "JHRV": 265}                                 # the way the wind has to come from to run straight up the mountain: west-northwest into Little Cottonwood, west into the Tetons
INTO, LOW_WET, HIGH_WET = 5., 85, 70                              # m/s of 700 mb wind straight at the mountain (10 kt); relative humidity at 700 and at 500 mb: deep cloud
REACH = 8                                                         # degrees of latitude either side in which the jet is looked for
CHECKS = ("hours", "still", "jet")
# The lines between a vote down, none and a vote up: near the thirds of these forecasts, rounded, no report opened. hours: more than a total that size has, up. still, jet: see `measures`.
VOTES = {"CLN": {"hours": (-3, 1.5), "still": (-3, -2), "jet": (7.5, 18)}, "JHRV": {"hours": (-3, 3), "still": (-4, -3), "jet": (3, 14)}}
LEAN = 2                                                          # votes to one side before the read leans


def lifted(t, steps=40):
    """Temperature (C) at 500 mb of cloudy air raised from 700 mb."""
    t, p, dp = np.asarray(t, float) + 273.15, 7e4, -2e4 / steps
    for _ in range(steps):
        e = 611.2 * np.exp(17.67 * (t - 273.15) / (t - 29.65))
        r = .622 * e / (p - e)
        t, p = t + dp * (287 * t + 2.5e6 * r) / (p * (1004 + 2.5e6 ** 2 * r * .622 / (287 * t * t))), p + dp
    return t - 273.15


def measures(x, sky, place, first):
    """What the forecast says of one total, over the five members. hours: with deep cloud and wind into the mountain. still: how much warmer the air at 500 mb is than cloudy air raised to it (C; high: it won't rise by itself), counted where the water is, sign turned so
    that more means freer. jet: 250 mb wind over the 8 degrees south less the 8 north (m/s; more: the jet is south and the place on its cold side)."""
    k, i, mid = mp.steps(place, first), PLACES.index(place), np.array(past.WET) - 3
    at = lambda v: np.array([np.interp(mid, past.AIR, m) for m in v])[:, k]          # noqa: E731
    p, u, v = x["p"][:, k, i], at(x["u"][:, :, i]), at(x["v"][:, :, i])
    if p.sum() <= 0:
        return None
    a, over = np.radians(FACES[place]), lambda z: float((p * z).sum() / p.sum())
    up = -(u * np.sin(a) + v * np.cos(a)) >= INTO
    return {"hours": float(6 * (up & (at(sky["r7"][:, :, i]) >= LOW_WET) & (at(sky["r5"][:, :, i]) >= HIGH_WET)).sum(1).mean()),
            "still": over(at(lifted(x["t"][:, :, i]) - sky["t5"][:, :, i])), "jet": over(at(sky["jet"][:, :, i]))}


def sides(u, v):
    """(member, hour, place): 250 mb wind speed over the REACH degrees to the south less those to the north, down the place's meridian."""
    speed, out = np.hypot(u, v), []
    for i, (lat, _) in enumerate(past.PTS.values()):
        out.append(speed[:, :, (JET < lat) & (JET >= lat - REACH), i].mean(-1) - speed[:, :, (JET > lat) & (JET <= lat + REACH), i].mean(-1))
    return np.stack(out, -1)


def for_its_size(hours, size):
    """(hours beyond what a total that size has, the line: hours = a + b ln(inches)), fitted to the forecasts of FLOOR or more."""
    x, q = np.stack([np.ones(len(size)), np.log(np.maximum(size, 1))], 1), size >= mp.FLOOR
    line = np.linalg.lstsq(x[q], hours[q], rcond=None)[0]
    return hours - x @ line, tuple(float(v) for v in line)


def lean(place, f):
    """(votes added up, {check: -1, 0 or 1})"""
    each = {k: np.searchsorted(np.array(VOTES[place][k], float), f[k], side="right") - 1 for k in CHECKS}
    return sum(each.values()), each


@contextlib.contextmanager
def swapped(**new):
    old = {k: getattr(mp, k) for k in new}
    for k, v in new.items():
        setattr(mp, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(mp, k, v)


def lay_out(place, day, first, winter, number, warm, raw, f, how, sky):
    """miss_patterns' Table with this section's two features in place of its own: the lean, and temperature to take out.
    The size that hours are read against is the stand-in's in every winter, ours never: with ours in the recent winters alone, "many hours for its size" there would pick storms where the American model is wetter than our number, and the level made on them would be handed to older storms picked
    no such way (found in review)."""
    seen = ~np.isnan(number)
    size = np.nansum(number) / raw[seen].sum() * raw
    f = {"temperature": f["temperature"], **{k: np.array([m[k] for m in sky]) for k in CHECKS}}
    f["hours"], line = for_its_size(f["hours"], size)
    f["votes"], _ = lean(place, f)
    lines = {"temperature": mp.LINES[place]["temperature"], "votes": (.5 - LEAN, LEAN - .5), **{k: VOTES[place][k] for k in CHECKS}}
    with swapped(LINES={place: lines}):
        t = mp.lay_out(place, day, first, winter, number, warm, raw, f, how)
    both, ws, sums = seen & (np.nan_to_num(number) + size >= 2 * mp.FLOOR), sorted(set(winter[seen])), {}          # the storms mp.lay_out makes the levels on
    for k in ("votes", *CHECKS):
        g = np.searchsorted(np.array(lines[k], float), f[k], side="right")
        sums[k] = np.array([[[v[both & (winter == w) & (g == i)].sum() for i in (0, 2)] for w in ws] for v in (number, raw)])          # ours or the stand-in, winter, first or last group
    return t._replace(how=t.how | {"line": line, "sums": sums})


def rows(data, place, ours):
    """What miss_patterns.table lays out, before it does."""
    with swapped(lay_out=lambda *a: a):
        return mp.table(data, place, ours)


READ = ("t5", "r7", "r5", "jet")


def load(sky):
    """{run date: what `measures` reads}, from pull's folder or pack's file."""
    if sky.suffix == ".npz":
        z = np.load(sky)
        v = {k: z[k].astype("f4") / 100 for k in READ}
        return {dt.date.fromordinal(int(d)): {k: v[k][i] for k in READ} for i, d in enumerate(z["day"])}
    out = {}
    for f in sorted(sky.glob("20??-??-??.npz")):
        z = np.load(f)
        out[dt.date.fromisoformat(f.stem)] = {k: z[k] for k in READ[:3]} | {"jet": sides(z["u"], z["v"])}
    return out


def pack(sky, out):
    x = load(sky)
    np.savez_compressed(out, day=np.array([d.toordinal() for d in x]), **{k: np.stack([np.rint(v[k] * 100) for v in x.values()]).astype("i2") for k in READ})
    print(len(x), "runs")


def tables(data, sky):
    """{place: Table}, every total of section 78 whose run was pulled, and how many weren't."""
    ours, seen, runs = mp.rg.gather(data), load(sky), dict(past.saved(data / "past-storms"))
    out = {}
    for c in FACES:
        place, day, first, winter, number, warm, raw, f, how = rows(data, c, mp.our_numbers(ours[c]))
        ms = [measures(runs[d], seen[d], c, int(m)) if d in seen else None for d, m in zip(day, first)]
        q = np.array([m is not None for m in ms])
        cut = lambda v: v[q]          # noqa: E731,B023
        out[c] = lay_out(place, [d for d, k in zip(day, q) if k], cut(first), cut(winter), cut(number), cut(warm), cut(raw), {k: cut(v) for k, v in f.items()}, how | {"left": int((~q).sum())}, [m for m in ms if m])
    return out
# ---------- the readings ----------
STEPS = np.round(np.arange(.8, 1.601, .05), 2)                    # what the number is multiplied by when the read leans up, and divided by when it leans down


def said(a, r, b):
    """Does the lean tell something our number doesn't, on the older winters and again where the number is really ours?"""
    again = b > 0 and a != 1 and np.log(b) / np.log(a) >= mp.HALF
    return "Not shown" if not again or r[0] <= 1 <= r[1] else "Tells more" if r[0] > 1 else "Points the wrong way"


def levels(t, k, n):
    """(the stand-in's level where the read leans up over its level where it leans down, that ratio with the recent winters redrawn): six winters of forecasts, so it has luck of its own."""
    a = t.how["sums"][k]
    ratio = lambda v: v[0, ..., 1] / v[1, ..., 1] / (v[0, ..., 0] / v[1, ..., 0])          # noqa: E731
    m = a.shape[1]
    drawn = np.einsum("dw,vwg->vdg", np.random.default_rng(mp.SEED + 1).multinomial(m, np.full(m, 1 / m), n).astype(float), a)
    with np.errstate(invalid="ignore", divide="ignore"):
        return float(ratio(a.sum(1))), ratio(drawn)


def look(t, y, k, held, dr):
    """miss_patterns' reading of the last group over the first, its range widened by the luck in the stand-in's levels."""
    (old, new), s, g = mp.sides(t), mp.start(t, k), t.group[k]
    if held:
        s, _ = mp.even(t, y, s)
    a, b = mp.told(y[old], s[old], g[old]), mp.told(y[new], s[new], g[new])
    (_, up), (_, upsaid), (_, down), (_, downsaid) = dr.sums(*[v[old] * (g[old] == i) for i, v in ((2, y), (2, s), (0, y), (0, s))])
    at, drawn = levels(t, k, len(up))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = tuple(float(v) for v in np.nanpercentile(up / upsaid / (down / downsaid) * at / drawn, (2.5, 97.5)))
    return a, r, b, said(a, r, b)


def mend(t, y):
    """One number for both leans, up and down alike: chosen with the lean with temperature taken out, by section 73's own fit (each winter's made without it, one level for each group of winters on both sides). Then the one fitted on all the winters, by itself on our number as it is, since that is
    what would go live: on the recent six, where the number is ours, and on the older winters, where it is the stand-in."""
    way, raw, w = t.group["votes"] - 1, mp.start(t, "votes"), t.winter.astype(float)
    alone, new, _, chosen, whole = mp.l.fitted(y, (mp.even(t, y, raw)[0], STEPS[:, None] ** way), w, t.ours, STEPS)
    a, b, moved = np.abs(alone - y), np.abs(new - y), way != 0
    each = [(a[q].sum(), b[q].sum()) for x in sorted(set(w)) if (q := moved & (w == x)).any()]
    was, now = np.abs(raw - y), np.abs(raw * whole[0] ** way - y)
    live = {ours: float(1 - now[q].sum() / was[q].sum()) for ours in (False, True) if (q := moved & (t.ours == ours)).any()}
    gain, ahead = 1 - b[moved].sum() / a[moved].sum(), int(sum(q < p for p, q in each))
    ok = gain >= mp.GAIN and ahead > len(each) / 2 and len(live) == 2 and min(live.values()) > 0 and whole[0] > 1
    return {"word": "Worth moving the number" if ok else "Tells more, too little to use", "times": whole[0], "chosen": chosen, "gain": float(gain), "miss": (float(a[moved].mean()), float(b[moved].mean())), "ahead": ahead, "winters": len(each), "live": live}


# ---------- the runs ----------
def counts(data, sky):
    for c, t in tables(data, sky).items():
        (old, new), g = mp.sides(t), t.group["votes"]
        both = lambda q: f"{q.sum()} / {mp.storms(t, q)}"          # noqa: E731,B023
        print(f"{mp.NAMES[c]}, totals / storms: older winters {both(old)}, recent {both(new)}; {t.how['left']} smaller or without a sky, left out")
        print(f"  the read leans down, not at all, up: older {', '.join(both(old & (g == i)) for i in range(3))}; recent {', '.join(both(new & (g == i)) for i in range(3))}; the stand-in's level {', '.join(f'{v / t.how['flat']:.2f}' for v in t.lift['votes'])}, up over down "
              + "{:.2f} ({:.2f} to {:.2f})".format(levels(t, "votes", mp.DRAWS)[0], *np.nanpercentile(levels(t, "votes", mp.DRAWS)[1], (2.5, 97.5))) + f"; a total of x inches has {t.how['line'][0]:.1f} + {t.how['line'][1]:.1f} ln(x) hours")
        for k in ("votes", *CHECKS):
            v, tie = t.f[k], lambda z: f"{np.corrcoef(t.f[k], z)[0, 1]:+.2f}"          # noqa: E731,B023
            print(f"  {k}: tenths " + " ".join(f"{q:.1f}" for q in np.percentile(v, range(10, 91, 10))) + f"; average older {v[old].mean():.1f}, recent {v[new].mean():.1f}; goes with temperature {tie(t.f['temperature'])}, our number {tie(t.number)}"
                  + ("" if k == "votes" else f"; down / none / up older {'/'.join(f'{(t.group[k][old] == i).mean():.0%}' for i in range(3))}, recent {'/'.join(f'{(t.group[k][new] == i).mean():.0%}' for i in range(3))}"))
        print("  checks beside each other: " + ", ".join(f"{a} and {b} {np.corrcoef(t.f[a], t.f[b])[0, 1]:+.2f}" for a, b in (("hours", "still"), ("hours", "jet"), ("still", "jet"))))


MENDED = 200                                                      # tries of each kind that go on to `mend`: the slow part


def tried(job):
    """How often each word comes up over tries of made-up reports. size: what the storms leaned up bring over those leaned down, beyond our number."""
    t, name, size, swing, tries, n = job
    dr, old, way, out = mp.draws(t, n), ~t.ours, t.group["votes"] - 1, collections.Counter()
    if name == "temperature":
        put = t.leans[int(np.argmin(np.abs(mp.LEANS - size)))]
    elif name == "level":
        put = np.where(old, t.how["flat"] * t.made / mp.start(t, "votes"), 1)
    else:
        put = np.where(old | (name == "lean"), size ** (way / 2), 1)
    s, sd, run = mp.start(t, "votes"), mp.APART * t.how["apart"], np.unique([d.toordinal() for d in t.day], return_inverse=True)[1]
    for j in range(tries):
        stray = np.where(old, np.exp(sd * np.random.default_rng(5000 + j).standard_normal(run.max() + 1)[run] - sd ** 2 / 2), 1)          # as far as the stand-in is from our number, which the older reports would follow
        y = np.floor(s * mp.luck(t, np.random.default_rng(1000 + j), swing) * put * stray + .5)
        w = look(t, y, "votes", True, dr)[3]
        out[w] += 1
        if w == "Tells more" and j < MENDED:
            out[mend(t, y)["word"]] += 1
    return job, out


def trial(data, sky, tries=1000, n=1000):
    jobs = [(t, *what, tries, n) for t in tables(data, sky).values() for what in (("nothing", 1, .15), ("nothing", 1, .2), ("temperature", -.06, .15), ("level", 1, .15), ("stand-in", 1.35, .15), *(("lean", x, .15) for x in (.67, .8, 1.15, 1.25, 1.35, 1.5, 1.75)))]
    say = {"nothing": "nothing to find", "temperature": "a lean of {:.0%} a degree warmer, nothing else", "level": "nothing, and the older reports follow the stand-in at one level", "stand-in": "only the stand-in off, by {}", "lean": "storms leaned up bring {} times those leaned down"}
    with multiprocessing.Pool(3) as pool:
        for (t, name, size, swing, *_), out in pool.imap(tried, jobs):
            worth, little = out["Worth moving the number"], out["Tells more, too little to use"]
            print(f"{mp.NAMES[t.place]}, {say[name].format(size)}, winters swing {swing}: " + ", ".join(f"{w} {out[w] / tries:.1%}" for w in ("Tells more", "Not shown", "Points the wrong way")) + f"; worth moving the number {worth} of the {worth + little} finds in the first {MENDED} tries", flush=True)


def page(ts, have):
    pct, span = lambda v: f"{100 * v:.0f}%", lambda r: f"{r[0]:.2f} to {r[1]:.2f}"          # noqa: E731
    L = ["# Does a read of the setup say when our number will be beaten?", "", "Rules: `research/PLAN.md` section 77. Script: `research/setup_lean.py`. Snow for each inch we said, storms the read leaned up over those it leaned down; the lean with temperature taken out; ranges 95%, whole winters redrawn.", ""]
    for c, t in ts.items():
        t, y = mp.reported(t, have[c])
        (old, new), dr, g = mp.sides(t), mp.draws(t), t.group["votes"]
        a, r, b, word = look(t, y, "votes", True, dr)
        p, q, z, _ = look(t, y, "votes", False, dr)
        L += [f"## {mp.NAMES[c]}", "", f"Older winters: {old.sum()} totals, {mp.storms(t, old)} storms. Recent six: {new.sum()}, {mp.storms(t, new)}.", "",
              f"**{word}.** Older winters {a:.2f} ({span(r)}), the recent six {b:.2f}. Before temperature's lean is taken out: {p:.2f} ({span(q)}) and {z:.2f}.", ""]
        if word == "Tells more":
            m = mend(t, y)
            L += [f"**{m['word']}.** Our number times {m['times']} when the read leans up, divided by it when down. Average miss on the storms with a lean, temperature's lean out: {m['miss'][0]:.2f}\" to {m['miss'][1]:.2f}\" ({m['gain']:+.1%} smaller), smaller in {m['ahead']} of {m['winters']} winters. By itself on our number as it is: "
                  + ", ".join(f"{'recent six' if k else 'older winters'} {v:+.1%} smaller" for k, v in m["live"].items()) + ". Chosen winter by winter: " + ", ".join(f"{v} in {n}" for v, n in sorted(collections.Counter(m["chosen"].values()).items())) + ".", ""]
        s = mp.start(t, "votes")
        L += ["| The read | Totals / storms, older | Snow for each inch the stand-in said | Reports above it | Totals / storms, recent | Snow for each inch we said | Reports above our number |", "|---|---|---|---|---|---|---|"]
        for i, name in enumerate(("leans down", "no lean", "leans up")):
            L.append(f"| {name} | " + " | ".join(f"{k.sum()} / {mp.storms(t, k)} | {y[k].sum() / s[k].sum():.2f} | {pct((y > s)[k].mean())}" if k.any() else "0 | none | none" for k in (old & (g == i), new & (g == i))) + " |")
        at, drawn = levels(t, "votes", mp.DRAWS)
        L += ["", "Temperature's lean is still in this table. The stand-in's level where the read leans up over where it leans down: {:.2f} ({:.2f} to {:.2f}, the recent winters redrawn).".format(at, *np.nanpercentile(drawn, (2.5, 97.5)))
              + f" A total of x inches has {t.how['line'][0]:.1f} + {t.how['line'][1]:.1f} ln(x) hours of deep, moist wind."]
        L += ["", "Beside it, no reading. Each check alone, voted up over voted down, temperature's lean taken out:"]
        for k in CHECKS:
            a, r, b, _ = look(t, y, k, True, dr)
            L.append(f"- {k}: {a:.2f} ({span(r)}), recent {b:.2f}")
        L.append("")
    return "\n".join(L)


def main(a):
    P = pathlib.Path
    if len(a) == 3 and a[0] in ("pull", "pack", "counts", "trial"):
        globals()[a[0]](P(a[1]), P(a[2]))
    elif len(a) in (4, 5) and a[0] == "score":
        if a[4:] != ["--reviewed"]:
            sys.exit("The rules (research/PLAN.md section 77) are reviewed before any result is read: add --reviewed once they are.")
        text = page(tables(P(a[1]), P(a[2])), mp.o.reports(P(a[1])))
        P(a[3]).write_text(text)
        print(text)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
