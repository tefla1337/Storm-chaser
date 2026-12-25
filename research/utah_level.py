#!/usr/bin/env python3
"""Does our Alta storm total start closer when the Utah Snow Ensemble's middle is raised to what Alta measures? Rules, readings and limits:
research/PLAN.md section 22. One-off.

Usage:
    utah_level.py recipe RUNS OUT.csv    how Utah turns raw model water into its Alta lines, from this fall's charts: forecasts only
    utah_level.py counts DATA RECIPE     totals and splits; sets no forecast beside a stake
    utah_level.py trial  DATA RECIPE     how often the rules say "Raise it" on invented outcomes; opens no stake
    utah_level.py score  DATA RECIPE OUT.md --reviewed
    utah_level.py after  DATA RECIPE     descriptions written after the result: each line alone, our chart's water, and what a perfect ratio or perfect water would give

RUNS is a runs-<season> checkout (utah/alta-fam, alta-png). DATA is a research-data checkout: ensembles/daily/ and backtest/obs/. RECIPE is recipe's file.
Needs numpy; recipe also Pillow, tesseract, xarray, zarr and icechunk (reads about 0.3 GB from dynamical.org, two minutes).
"""
import csv
import datetime as dt
import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import plume15 as p15  # noqa: E402

FAMS = {"ecmwf": "European", "gefs": "American"}
WINDOWS = {3: range(3, 8), 2: range(3, 9)}          # mornings in a total: mornings from the run's date to its first report; the last is 9 at most (the card's own)
STORM = 5                              # inches: Utah's own middle, for both the raise and the reading
SPLIT = (1.5, 4)                       # the two lines apart: this many times and inches (pipeline/fam_total.py)
SIZES = ((5, 10), (10, 15), (15, 99))                # inches, Utah's own middle: the raise covers only the sizes it brings nearer the middle
LEAN = .05                             # the share above must come this much nearer half
DRAWS, SEED = 10_000, 20261226
LINES = {"gefs": (128, 0, 0), "ecmwf": (255, 165, 0)}
CHART = {"ecmwf": 2.76, "gefs": 2.35}  # after: the chart's water over the raw water, at the stake's four points (pipeline/app_radar.py, WATER)
STAKE_RATIO = 12                       # after: inches of snow for an inch of water at the stake, December to March, six winters
STEPS = 40                             # six-hour steps in a whole chart


# ---------- the recipe ----------
def water_lines(picture):
    """{family: inches of water at the chart's right edge} off the Accumulated Precipitation panel, on the scale its own labels give."""
    import rrfs_save as rs
    from PIL import Image
    img = Image.open(picture).convert("RGB")
    a = np.asarray(img).astype(int)
    frame = rs.find_frames(a)[0]
    axis, (_, y0, x1, y1), out = rs.read_y_axis(img, a, frame), frame, {}
    for f in FAMS:
        col = a[y0 + 2:y1 - 1, x1 - 2]
        ys = np.flatnonzero(np.abs(col - np.array(LINES[f])).sum(1) < 60)
        black = lambda q: len(q) and (q.sum(1) < 60).any()  # noqa: E731
        bands = [b for b in np.split(ys, np.flatnonzero(np.diff(ys) > 1) + 1) if len(b) > 4 and black(col[max(b[0] - 3, 0):b[0]]) and black(col[b[-1] + 1:b[-1] + 4])]
        if len(bands) != 1:                                                           # thin member lines pile up in the same color, without the black edges
            raise ValueError(f"no single whole {f} line at the edge of its water panel")
        best = bands[0]
        out[f] = rs.value_at(axis, y0 + 2 + (best[0] + best[-1]) / 2)
    return out


def recipe(runs, out):
    import ens_archive as ea
    import rrfs_save as rs
    lat, lon, _ = ea.places()["CLN"]
    rows = []
    for f in sorted((runs / "utah/alta-fam").glob("*.json")):
        snow = json.loads(f.read_text())
        try:
            if snow["status"] != "read" or len(snow["times"]) < STEPS:
                raise ValueError("its snow lines were not read to the end")
            water = water_lines(runs / "utah/alta-png" / f"{f.stem}.png")
        except (ValueError, OSError, rs.Refused) as e:
            print(f"{f.stem} left out: {e}")
            continue
        rows += [{"run": f.stem, "family": k, "utah_water": round(water[k], 2), "utah_snow": snow[k][-1], "raw_water": ""} for k in FAMS]
    hours = slice(np.timedelta64(0, "h"), np.timedelta64(240, "h"))
    for k in FAMS:
        b = ea.open_id(p15.IDS[k]).sel(latitude=slice(43.75, 40.25), longitude=slice(-111.75, -110.75), lead_time=hours).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        near = ea.corners(lat, lon, b.latitude.values, b.longitude.values)

        def raw(r):
            rates, ends = ea.read_run(b, dt.datetime.strptime(r["run"][:8], "%Y%m%d").date())
            inches = (rates * np.diff([0] + list(ends))[:, None, None, None]).sum(0).mean(0) * 3600 / ea.IN_MM
            r["raw_water"] = round(float(sum(w * inches[i, j] for i, j, w in near)), 3)
        with ThreadPoolExecutor(4) as pool:                                           # the archive keeps 00z runs only
            list(pool.map(raw, [r for r in rows if r["family"] == k and r["run"].endswith("00")]))
    with open(out, "w", newline="") as h:
        w = csv.DictWriter(h, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def lines_from(path, first="", last="3"):
    """{family: Utah's inches of snow for an inch of raw water} = its water over the raw water (00z runs), times its snow over its water (every run)."""
    rows, out = [r for r in csv.DictReader(open(path)) if first <= r["run"][:8] <= last], {}
    for k in FAMS:
        mine = [r for r in rows if r["family"] == k]
        raw = [r for r in mine if r["raw_water"]]
        add = lambda q, c: sum(float(r[c]) for r in q)  # noqa: E731
        out[k] = add(raw, "utah_water") / add(raw, "raw_water"), add(mine, "utah_snow") / add(mine, "utah_water")
    return out


# ---------- the totals ----------
def totals(data, utah):
    """[(issue date, first morning, mornings, {family: Utah's inches})]. Gauge day k is on the report of morning k + 1."""
    fc = p15.load(data, p15.OLD + p15.NEW, reads=("gauge",))
    days = sorted({k[3] for k in fc if k[2] == "CLN"})
    return [(d, m, n, {f: float(fc[f, "gauge", "CLN", d][m - 2:m - 2 + n].sum(0).mean()) * utah[f][0] * utah[f][1] for f in FAMS})
            for d in days if all((f, "gauge", "CLN", d) in fc for f in FAMS) for n, first in WINDOWS.items() for m in first]


def stake(data):
    """Alta's Collins stake, inches of new snow: {the gauge day's date: inches}."""
    with open(data / "backtest/obs/alta_collins_daily.csv") as h:
        return {dt.date.fromisoformat(r["date"]): float(r["new_snow"]) for r in csv.DictReader(h) if r["new_snow"] != ""}


def fell(snow, d, m, n):
    v = [snow.get(d + dt.timedelta(days=m - 1 + i)) for i in range(n)]
    return None if None in v else sum(v)


def middle(pair):
    return sum(pair.values()) / 2


def is_split(pair):
    lo, hi = sorted(pair.values())
    return hi >= SPLIT[0] * lo and hi - lo >= SPLIT[1]


def times(said, y):
    """The one number to multiply `said` by for the smallest average miss: the middle of y / said, each counted by its size."""
    said, y = np.asarray(said), np.asarray(y)
    o = np.argsort(y / said)
    c = np.cumsum(said[o])
    return float((y / said)[o][np.searchsorted(c, c[-1] / 2)])


def others(dates, said, y):
    """{winter: times() of the OTHER winters}."""
    w = np.array([p15.winter(d) for d in dates])
    return {int(s): times(said[w != s], y[w != s]) for s in sorted(set(w))}


def verdict(own, r_own, up, gain, nearer):
    """own, up: the share of reports above Utah's own start and above the raised one. r_own: its 95% range. gain: how much smaller the
    raised start's average miss is. nearer: winters where the raised share is nearer half."""
    if r_own[0] <= .5:
        return "Leave it: Utah's own start is not shown low"
    if abs(up - .5) > abs(own - .5) - LEAN or nearer < 4:
        return "Leave it: raising does not bring it to the middle"
    if gain <= 0:
        return "Leave it: raised, it misses by as much"
    return "Raise it"


def counts(data, utah):
    print("Utah's inches of snow for an inch of raw water: " + "; ".join(f"{n} {utah[f][0]:.2f} x {utah[f][1]:.1f}" for f, n in FAMS.items()))
    rows, have = totals(data, utah), stake(data)
    storm = [r for r in rows if middle(r[3]) >= STORM and fell(have, *r[:3]) is not None]
    print(f"{len(rows)} totals; {sum(fell(have, *r[:3]) is None for r in rows)} with a stake gap; Utah's middle at {STORM}\"+ in {len(storm)} of the rest "
          f"({sum(r[2] == 3 for r in storm)} of three mornings), {len(p15.Draws([r[0] for r in storm], n=1).blocks)} ten-day blocks; split in {sum(is_split(r[3]) for r in storm)}")


def sized(said):
    return [(said >= lo) & (said < hi) for lo, hi in SIZES]


def read(dates, said, y, dr=None):
    """The reading: (words, {name: number}) for storm totals, what Utah's middle said and what fell. covers: the SIZES the raise is for."""
    by = others(dates, said, y)
    w = np.array([p15.winter(d) for d in dates])
    up = said * np.array([by[int(s)] for s in w])
    dr, one = dr or p15.Draws(dates, n=DRAWS, seed=SEED), np.ones(len(y))
    (own, r_own), (high, r_high) = dr.ratio((y > said) * 1., one), dr.ratio((y > up) * 1., one)
    g, rg = dr.ratio(np.abs(up - y), np.abs(said - y))
    closer = lambda q: q.any() and abs((y > up)[q].mean() - .5) < abs((y > said)[q].mean() - .5)  # noqa: E731
    nearer = sum(closer(w == s) for s in by)
    return verdict(own, r_own, high, 1 - g, nearer), dict(own=own, r_own=r_own, high=high, r_high=r_high, gain=1 - g, r_gain=(1 - rg[1], 1 - rg[0]), nearer=nearer, by=by, up=up,
                                                       covers=[z for z, q in zip(SIZES, sized(said)) if closer(q)])


def trial(data, utah, tries=60, draws=400):
    """Invented reports on the real totals: Utah's middle times a lean, times lognormal scatter shared by the totals of the same five days."""
    rows = [r for r in totals(data, utah) if middle(r[3]) >= STORM]
    dates, said = [r[0] for r in rows], np.array([middle(r[3]) for r in rows])
    _, spell = np.unique([(r[0].toordinal() + r[1]) // 5 for r in rows], return_inverse=True)
    dr = p15.Draws(dates, n=draws, seed=SEED)
    print(f"Reports over Utah's middle at {', '.join(name(z) for z in SIZES)}; scatter; \"Raise it\" in {tries} tries; each size covered in those")
    for lean in ((1, 1, 1), (1.1,) * 3, (1.2,) * 3, (1.35,) * 3, (1.35, 1.2, 1), (1.5, 1.2, .9)):
        for sigma in (.5, .7, .9):
            hits = []
            for k in range(tries):
                g = np.random.default_rng(k)
                z = .8 * g.standard_normal(spell.max() + 1)[spell] + .6 * g.standard_normal(len(said))
                words, v = read(dates, said, said * np.select(sized(said), lean) * np.exp(sigma * z), dr)
                hits += [v["covers"]] if words == "Raise it" else []
            print(lean, sigma, len(hits), [sum(z in c for c in hits) for z in SIZES])


def name(size):
    return f"{size[0]} to {size[1]}\"" if size[1] < 99 else f"{size[0]}\"+"


def score(data, utah):
    have = stake(data)
    rows = [(*r, y) for r in totals(data, utah) if middle(r[3]) >= STORM and (y := fell(have, *r[:3])) is not None]
    dates, said, y = [r[0] for r in rows], np.array([middle(r[3]) for r in rows]), np.array([r[4] for r in rows])
    words, v = read(dates, said, y)
    up, w, pc = v["up"], np.array([p15.winter(d) for d in dates]), p15.pc

    def line(what, q):
        return (f"| {what} | {pc((y > said)[q].mean())} | {pc((y > up)[q].mean())} | {np.abs(said - y)[q].mean():.1f}\" / {np.abs(up - y)[q].mean():.1f}\" | "
                f"{said[q].sum() / y[q].sum():.2f} / {up[q].sum() / y[q].sum():.2f} | {q.sum()} / {len(p15.Draws([d for d, k in zip(dates, q) if k], n=1).blocks)} |") if q.any() else f"| {what} | none | | | | |"

    split, three = np.array([is_split(r[3]) for r in rows]), np.array([r[2] == 3 for r in rows])
    L = ["# Alta's start from the middle of Utah's two lines, as drawn and raised", "", "Rules: `research/PLAN.md` section 22. Script: `research/utah_level.py`. Inches at the Collins stake, totals of 2 or 3 mornings. Ranges are 95%.", "",
         f"**{words}.** Reports above Utah's own start: {pc(v['own'])}, {p15.rg(v['r_own'])}. Above the raised one: {pc(v['high'])}, {p15.rg(v['r_high'])}; nearer half in {v['nearer']} of {len(v['by'])} winters. "
         f"Average miss smaller by {pc(v['gain'])}, {p15.rg(v['r_gain'])}. Sizes the raise brings nearer half: {', '.join(name(z) for z in v['covers']) or 'none'}.", "",
         "| Totals | Reports above Utah's own | Above the raised | Average miss, own / raised | Start over what fell, own / raised | Totals / blocks |", "|---|---|---|---|---|---|", line(f"**Utah's middle at {STORM}\"+ (the reading)**", said > 0)]
    L += [line(f"{s}-{(s + 1) % 100}, raised by {m:.2f}", w == s) for s, m in v["by"].items()]
    L += [line(f"Utah's middle {name(z)}" + ("" if z in v["covers"] else ", not covered"), q) for z, q in zip(SIZES, sized(said))]
    L += [line("Three mornings", three), line("Two mornings", ~three), line("Split", split), line("Not split", ~split)]
    L += ["", f"All six winters together: raise by {times(said, y):.2f}."]
    return "\n".join(L) + "\n"


def after(data, utah):
    have, days = stake(data), totals(data, utah)
    with open(data / "backtest/obs/alta_collins_daily.csv") as h:
        wet = {dt.date.fromisoformat(r["date"]): float(r["new_water"]) for r in csv.DictReader(h) if r["new_water"] != ""}
    rows = [(r[0], r[3], y, w) for r in days if middle(r[3]) >= STORM and (y := fell(have, *r[:3])) is not None and (w := fell(wet, *r[:3])) is not None]
    dates, y, w = [r[0] for r in rows], np.array([r[2] for r in rows]), np.array([r[3] for r in rows])
    line = {f: np.array([r[1][f] for r in rows]) for f in FAMS}
    said, season = middle(line), np.array([p15.winter(d) for d in dates])
    ours = {f: line[f] / utah[f][0] / utah[f][1] * CHART[f] * STAKE_RATIO for f in FAMS}
    dr, one = p15.Draws(dates, n=DRAWS, seed=SEED), np.ones(len(y))
    print(f"{len(rows)} totals of {STORM}\"+ with the stake's water too; {y.mean():.1f}\" on average")
    for what, p in [(f"Utah's {n}", line[f]) for f, n in FAMS.items()] + [("Utah's middle", said)] + [(f"the chart's water at {STAKE_RATIO} to 1, {n}", ours[f]) for f, n in FAMS.items()] + [("the chart's water, middle", middle(ours))]:
        (a, ra), (b, rb) = dr.ratio((y > p) * 1., one), dr.ratio(p, y)
        print(f"{what}: reports above {p15.pc(a)}, {p15.rg(ra)}; it over what fell {b:.2f}, {p15.rg(rb)}, by winter " + " ".join(f"{p[season == s].sum() / y[season == s].sum():.2f}" for s in p15.OLD + p15.NEW)
              + f"; average miss {np.abs(p - y).mean():.1f}\"")
    water = middle({f: line[f] / utah[f][1] for f in FAMS})
    real = np.where(w >= .1, y / np.maximum(w, .1), y.sum() / w.sum())
    for what, p in (("Utah's middle", said), ("its water at each storm's measured ratio", water * real), ("the stake's own water at one ratio", w)):
        ok = p > 0
        print(f"{what}, times its own best number: average miss {np.abs(times(p[ok], y[ok]) * p - y).mean():.1f}\"")
    up = read(dates, said, y, dr)[1]["up"]
    for what, p in (("Utah's own", said), ("raised", up)):
        print(f"18\"+ falls the {what} start had at 18\"+: {p15.pc((p >= 18)[y >= 18].mean())}; its 18\"+ starts that came: {p15.pc((y >= 18)[p >= 18].mean())}")
    for what, first, last in (("November's", "20261117", "20261130"), ("those since Dec 10", "20261211", "20261231")):
        now = {f: (utah[f][0], lines_from(utah["file"], first, last)[f][1]) for f in FAMS}
        q = [(r[0], middle(r[3]), z) for r in totals(data, now) if middle(r[3]) >= STORM and (z := fell(have, *r[:3])) is not None]
        words, v = read([r[0] for r in q], np.array([r[1] for r in q]), np.array([r[2] for r in q]))
        print(f"With Utah's snow ratios as {what} ({', '.join(f'{now[f][1]:.1f}' for f in FAMS)}): {words}. Reports above its own {p15.pc(v['own'])}, {p15.rg(v['r_own'])}; "
              f"raises {min(v['by'].values()):.2f} to {max(v['by'].values()):.2f}; average miss smaller by {p15.pc(v['gain'])}")


def main(argv):
    if len(argv) == 3 and argv[0] == "recipe":
        recipe(pathlib.Path(argv[1]), argv[2])
    elif len(argv) == 3 and argv[0] == "counts":
        counts(pathlib.Path(argv[1]), lines_from(argv[2]))
    elif len(argv) == 3 and argv[0] == "trial":
        trial(pathlib.Path(argv[1]), lines_from(argv[2]))
    elif len(argv) == 3 and argv[0] == "after":
        after(pathlib.Path(argv[1]), lines_from(argv[2]) | {"file": argv[2]})
    elif len(argv) == 5 and argv[0] == "score" and argv[4] == "--reviewed":
        pathlib.Path(argv[3]).write_text(score(pathlib.Path(argv[1]), lines_from(argv[2])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
