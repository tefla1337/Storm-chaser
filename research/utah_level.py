#!/usr/bin/env python3
"""Does our Alta storm total start closer when the Utah Snow Ensemble's two family lines are raised to what Alta measures? Rules, readings and limits:
research/PLAN.md section 22. One-off.

Usage:
    utah_level.py recipe RUNS OUT.csv    how Utah turns raw model water into its Alta lines, from this December's charts: forecasts only
    utah_level.py counts DATA RECIPE     windows and splits; sets no forecast beside a stake
    utah_level.py score  DATA RECIPE OUT.md --reviewed

RUNS is a runs-<season> checkout (utah/alta, alta-fam, alta-png). DATA is a research-data checkout: ensembles/daily/ and backtest/obs/. RECIPE is recipe's file.
Needs numpy; recipe also Pillow, xarray, zarr and icechunk (reads about 0.1 GB from dynamical.org).
"""
import csv
import datetime as dt
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plume15 as p15  # noqa: E402

FAMS = {"ecmwf": "European", "gefs": "American"}
FIRST = range(3, 8)                    # mornings from the run's date to a total's first report
LONG = 3                               # mornings in a total; the last is then 9 at most
STORM = 6                              # inches: a total one of the two starts calls a storm
SPLIT = (1.5, 4)                       # the two lines apart: this many times and inches (pipeline/fam_total.py)
LEAN = .05                             # raising must bring the level this much nearer to matter
DRAWS, SEED = 10_000, 20261226
TOP = 1.26                             # Utah's charts end at 1.26 times the largest member (1.259 to 1.261 on the ten runs whose snow axis was read)
WATER = {"box": (114, 964), "gefs": (128, 0, 0), "ecmwf": (255, 165, 0)}          # the top left panel: its columns, its two thick lines


# ---------- the recipe ----------
def water_lines(picture, most):
    """{family: inches of water at the chart's right edge} off the Accumulated Precipitation panel. most: the largest member's, from the text page."""
    from PIL import Image
    a = np.array(Image.open(picture).convert("RGB")).astype(int)
    x0, x1 = WATER["box"]
    edge = [y for y in range(60, 700) if (a[y, x0 + 30:x1 - 30].sum(1) < 90).mean() > .9]
    y0, y1, out = min(edge), max(edge), {}
    for f in FAMS:
        ys = np.flatnonzero(np.abs(a[y0 + 2:y1 - 1, x1 - 4] - np.array(WATER[f])).sum(1) < 60)
        best = max(np.split(ys, np.flatnonzero(np.diff(ys) > 1) + 1), key=len) if len(ys) else ys
        if len(best) < 5:
            raise ValueError(f"no {f} line at the edge of {picture}")
        out[f] = (y1 - (best[0] + best[-1]) / 2 - y0 - 2) / (y1 - y0) * TOP * most
    return out


def recipe(runs, out):
    import ens_archive as ea
    lat, lon, _ = ea.places()["CLN"]
    rows = []
    for f in sorted((runs / "utah/alta").glob("*.json")):
        fam, pic = (runs / f"utah/alta-{k}" / f"{f.stem}.{e}" for k, e in (("fam", "json"), ("png", "png")))
        snow = json.loads(fam.read_text()) if fam.exists() else {}
        if snow.get("status") == "read" and pic.exists():
            water = water_lines(pic, json.loads(f.read_text())["tables"]["water_total"]["rows"]["Max"][-1])
            rows += [{"run": f.stem, "family": k, "utah_water": round(water[k], 2), "utah_snow": snow[k][-1], "raw_water": ""} for k in FAMS]
    hours = slice(np.timedelta64(0, "h"), np.timedelta64(240, "h"))
    for k in FAMS:
        b = ea.open_id(p15.IDS[k]).sel(latitude=slice(43.75, 40.25), longitude=slice(-111.75, -110.75), lead_time=hours).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        near = ea.corners(lat, lon, b.latitude.values, b.longitude.values)
        for r in rows:
            if r["family"] == k and r["run"].endswith("00"):                      # the archive keeps 00z runs only
                rates, ends = ea.read_run(b, dt.datetime.strptime(r["run"][:8], "%Y%m%d").date())
                inches = (rates * np.diff([0] + list(ends))[:, None, None, None]).sum(0).mean(0) * 3600 / ea.IN_MM
                r["raw_water"] = round(float(sum(w * inches[i, j] for i, j, w in near)), 3)
    with open(out, "w", newline="") as h:
        w = csv.DictWriter(h, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def lines_from(path):
    """{family: Utah's inches of snow for an inch of raw water} = its water over the raw water (00z runs), times its snow over its water (every run)."""
    rows, out = list(csv.DictReader(open(path))), {}
    for k in FAMS:
        mine = [r for r in rows if r["family"] == k]
        raw = [r for r in mine if r["raw_water"]]
        add = lambda q, c: sum(float(r[c]) for r in q)  # noqa: E731
        out[k] = add(raw, "utah_water") / add(raw, "raw_water"), add(mine, "utah_snow") / add(mine, "utah_water")
    return out


# ---------- the totals ----------
def totals(data, utah):
    """[(issue date, first morning, {family: Utah's inches})]. Gauge day k is on the report of morning k + 1."""
    fc = p15.load(data, p15.OLD + p15.NEW, reads=("gauge",))
    days = sorted({k[3] for k in fc if k[2] == "CLN"})
    return [(d, m, {f: float(fc[f, "gauge", "CLN", d][m - 2:m - 2 + LONG].sum(0).mean()) * utah[f][0] * utah[f][1] for f in FAMS})
            for d in days if all((f, "gauge", "CLN", d) in fc for f in FAMS) for m in FIRST]


def stake(data):
    """Alta's Collins stake, inches of new snow: {the gauge day's date: inches}."""
    with open(data / "backtest/obs/alta_collins_daily.csv") as h:
        return {dt.date.fromisoformat(r["date"]): float(r["new_snow"]) for r in csv.DictReader(h) if r["new_snow"] != ""}


def fell(snow, d, m):
    v = [snow.get(d + dt.timedelta(days=m - 1 + i)) for i in range(LONG)]
    return None if None in v else sum(v)


def raised(rows):
    """rows: [(date, first morning, {family: inches}, what fell)]. Each family times what fell over what it said in the OTHER winters."""
    by = {}
    for s in {p15.winter(r[0]) for r in rows}:
        other = [r for r in rows if p15.winter(r[0]) != s]
        by[s] = {f: sum(r[3] for r in other) / sum(r[2][f] for r in other) for f in FAMS}
    return [{f: r[2][f] * by[p15.winter(r[0])][f] for f in FAMS} for r in rows]


def middle(pair):
    return sum(pair.values()) / 2


def is_split(pair):
    lo, hi = sorted(pair.values())
    return hi >= SPLIT[0] * lo and hi - lo >= SPLIT[1]


def verdict(level, r_level, up, r_gain, nearer):
    """level: Utah's own; up: raised. r_: 95% ranges. nearer: winters where raised is nearer level."""
    if r_level[1] >= 1:
        return "Leave it: Utah's own start is not shown low"
    if abs(up - 1) > abs(level - 1) - LEAN or nearer < 4:
        return "Leave it: raising does not bring it level often enough"
    if r_gain[1] < 0:
        return "Leave it: raised, it misses by more"
    return "Raise it"


def counts(data, utah):
    print("Utah's inches of snow for an inch of raw water: " + "; ".join(f"{n} {utah[f][0]:.2f} x {utah[f][1]:.1f}" for f, n in FAMS.items()))
    rows, have = totals(data, utah), stake(data)
    storm = [r for r in rows if middle(r[2]) >= STORM]
    print(f"{len(rows)} totals; {sum(fell(have, r[0], r[1]) is None for r in rows)} with a stake gap; Utah's middle at {STORM}\"+ in {len(storm)}, {len(p15.Draws([r[0] for r in storm], n=1).blocks)} ten-day blocks; split in {sum(is_split(r[2]) for r in storm)}")


def score(data, utah):
    have = stake(data)
    rows = [(*r, y) for r in totals(data, utah) if (y := fell(have, r[0], r[1])) is not None]
    up = raised(rows)
    rows = [(d, m, a, b, y) for (d, m, a, y), b in zip(rows, up)]
    keep = [r for r in rows if max(middle(r[2]), middle(r[3])) >= STORM]

    def line(name, q):
        y, a, b = np.array([r[4] for r in q]), np.array([middle(r[2]) for r in q]), np.array([middle(r[3]) for r in q])
        dr = p15.Draws([r[0] for r in q], n=DRAWS, seed=SEED)
        (la, ra), (lb, rb) = dr.ratio(a, y), dr.ratio(b, y)
        g, rg = dr.ratio(np.abs(b - y), np.abs(a - y))
        return (la, ra, lb, rb, 1 - g, (1 - rg[1], 1 - rg[0])), f"| {name} | {la:.2f}, {p15.rg(ra)} | {lb:.2f}, {p15.rg(rb)} | {np.abs(a - y).mean():.1f}\" / {np.abs(b - y).mean():.1f}\" | {p15.pc(1 - g)}, {p15.rg((1 - rg[1], 1 - rg[0]))} | {len(q)} / {len(dr.blocks)} |"

    (la, ra, lb, _, _, rg), main = line(f"**Totals of {STORM}\"+ (the reading)**", keep)
    by = {s: line(f"{s}-{(s + 1) % 100}", q) for s in p15.OLD + p15.NEW if (q := [r for r in keep if p15.winter(r[0]) == s])}
    nearer = sum(abs(v[2] - 1) < abs(v[0] - 1) for v, _ in by.values())
    L = ["# Alta's start from Utah's two lines, as drawn and raised", "", "Rules: `research/PLAN.md` section 22. Script: `research/utah_level.py`. Inches at the Collins stake, three mornings together. Ranges are 95%.", "",
         f"**{verdict(la, ra, lb, rg, nearer)}.** Raised is nearer level in {nearer} of {len(by)} winters.", "",
         "| Totals | Utah's middle over what fell | Raised | Average miss, Utah's / raised | Raised closer by | Totals / blocks |", "|---|---|---|---|---|---|", main]
    L += [t for _, t in by.values()]
    for name, q in ((f"Raised middle {lo} to {hi}\"", [r for r in keep if lo <= middle(r[3]) < hi]) for lo, hi in ((6, 12), (12, 18), (18, 99))):
        L.append(line(name, q)[1] if q else f"| {name} | none | | | | |")
    L += [line(n, q)[1] for n, q in (("Split as Utah draws them", [r for r in keep if is_split(r[2])]), ("Split once raised", [r for r in keep if is_split(r[3])])) if q]
    whole = {f: sum(r[4] for r in rows) / sum(r[2][f] for r in rows) for f in FAMS}
    L += ["", "What fell over each of Utah's lines, all totals, six winters (what raising multiplies by): " + ", ".join(f"{n} {whole[f]:.2f}" for f, n in FAMS.items())
          + ". Left out one winter at a time: " + "; ".join(f"{n} " + ", ".join(f"{sum(r[4] for r in q) / sum(r[2][f] for r in q):.2f}" for s in p15.OLD + p15.NEW if (q := [r for r in rows if p15.winter(r[0]) != s])) for f, n in FAMS.items()) + "."]
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) == 3 and argv[0] == "recipe":
        recipe(pathlib.Path(argv[1]), argv[2])
    elif len(argv) == 3 and argv[0] == "counts":
        counts(pathlib.Path(argv[1]), lines_from(argv[2]))
    elif len(argv) == 5 and argv[0] == "score" and argv[4] == "--reviewed":
        pathlib.Path(argv[3]).write_text(score(pathlib.Path(argv[1]), lines_from(argv[2])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
