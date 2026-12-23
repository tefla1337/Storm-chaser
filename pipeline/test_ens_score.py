#!/usr/bin/env python3
"""Checks for the ECMWF against GEFS test (research/PLAN.md section 14). Invented data only; no network, no pytest.
Run: python3 pipeline/test_ens_score.py   (exits 1 on the first failure)"""
import csv
import datetime as dt
import gzip
import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ens_archive as ea  # noqa: E402
import ens_score as es  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def close(a, b, tol=1e-9):
    return np.allclose(a, b, atol=tol)


# --- the archive reader ---
ends = list(range(3, 241, 3))
one = np.ones((len(ends), 2))
e6, a6 = ea.to_steps(ends, one)
check(e6[47:50] == [144, 150, 156] and a6[47, 0] == 1 and a6[48, 0] == 2 and close(a6.sum(axis=0), 80), "steps past 144 h are joined to 6 h, water kept")
check(close(ea.window_total(e6, a6, 80, 152), 24), "days 3 to 5 at a SNOTEL gauge: 72 h of steady rain is 72 h of water")
ramp = np.zeros((len(ends), 1))
ramp[ends.index(9)] = 3.0                                                         # 3 units between 6 and 9 h
check(close(ea.window_total(ends, ramp, 8, 20), 1.0), "a step across a day's edge is split by hours")
check(ea.span((1, 2), 8) == (32, 80) and ea.span((6, 8), 11) == (155, 227), "window hours: SNOTEL from 08z, the stake from 11z")
blank = one.copy()
blank[20, 1] = np.nan
t = ea.window_total(ends, blank, 32, 80)
check(not np.isnan(t[0]) and np.isnan(t[1]), "a blank step blanks that member only")
try:
    ea.window_total(ends, one, 200, 250)
    check(False, "a window past the run is refused")
except ValueError:
    check(True, "a window past the run is refused")
lats, lons = np.arange(44, 38.7, -0.25), np.arange(-112, -105.2, 0.25)
field = np.add.outer(2 * lats, 3 * lons)
for la, lo in ((40.577, -111.638), (43.51687, -110.91258), (39.5, -106.0)):
    check(close(sum(w * field[i, j] for i, j, w in ea.corners(la, lo, lats, lons)), 2 * la + 3 * lo), f"four-point reading is exact on a plane at {la}, {lo}")
d = ea.issue_days(2023, (3, 5))
check(d[0] == dt.date(2023, 11, 12) and d[-1] == dt.date(2024, 4, 10), "issue days keep the whole window in Nov 15 to Apr 15")
pts = ea.places()
check(len(pts) == 8 and pts["CLN"][2] == 11 and set(pts) == set(es.PLACES) | set(es.SECOND), "the pull and the scorer name the same eight gauges")

# --- the gauges ---
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "backtest/obs").mkdir(parents=True)
(tmp / "ensembles").mkdir()
(tmp / "backtest/obs/snotel_daily.csv").write_text(
    "triplet,date,prec\nA,2024-01-01,5.0\nA,2024-01-02,5.4\nA,2024-01-03,5.3\nA,2024-01-04,5.9\nA,2024-01-06,6.0\nA,2024-01-07,6.0\n")
(tmp / "backtest/obs/alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n2024-01-01,5,0.5,10\n2024-01-02,3,,\n")
g = es.gauge_days(tmp / "backtest/obs")
check(sorted(x.day for x in g["A"]) == [2, 4, 7] and close(g["A"][dt.date(2024, 1, 2)], 0.4), "a fall or a missing day leaves the day out; a date holds its own day's water")
check(list(g["CLN"].values()) == [0.5], "a stake day with no water is out")


# --- invented winters ---
def table(seed, sharp, bias=(1.0, 1.0), seasons=es.NEW, wins=es.WINDOWS):
    """Storms every few days. sharp[f]: 1 = the family's centre is the truth, 0 = unrelated. bias: what the raw forecast is multiplied by."""
    rng = np.random.default_rng(seed)
    regional = {}
    out = {}
    for ps in es.REGIONS.values():
        for w in wins:
            for s in seasons:
                n = 150
                regional[s] = np.repeat(rng.gamma(0.5, 1.0, n // 3 + 1), 3)[:n], *(np.repeat(rng.gamma(0.5, 1.0, n // 3 + 1), 3)[:n] for _ in range(2))
            for p in ps:
                rows = []
                for s in seasons:
                    y, *other = regional[s]
                    y = y * rng.uniform(0.8, 1.2, len(y))
                    fc = {f: sharp[k] * y + (1 - sharp[k]) * other[k] for k, f in enumerate(es.FAMILIES)}
                    for i in range(len(y)):
                        rows.append((dt.date(s, 11, 12) + i * es.D1, s, float(y[i]),
                                     {f: bias[k] * fc[f][i] * rng.uniform(0.7, 1.3, ea.MEMBERS[f]) for k, f in enumerate(es.FAMILIES)}))
                out[p, w] = es.make_rows(rows, {s: dt.date(s, 11, 12) for s in seasons})
    return out


def swap(t):
    a, b = es.FAMILIES
    return {k: r._replace(x={a: r.x[b], b: r.x[a]}, m={a: r.m[b], b: r.m[a]}, base={a: r.base[b], b: r.base[a]}) for k, r in t.items()}


def read(t, old, w="3-5", n=1000):
    v, vo = es.redraw_gain(t, w, es.block_draws(t, (w,), n)), es.redraw_gain(old, w, es.block_draws(old, (w,), n))
    win = [es.pooled(t, w, pick=lambda r, _, s=s: r.season == s) for s in es.NEW]
    a = (es.pooled(t, w), es.pct(v, 2.5, 97.5), es.pct(v, 10, 90), win, es.pct(vo, 2.5, 97.5), es.pooled(t, w, crps=True))
    return es.label(*a), a


good, old = table(1, (0.9, 0.5)), table(2, (0.9, 0.5), seasons=es.OLD)
name, a = read(good, old)
check(name == "ECMWF much closer", f"a planted better family is found ({name}, {a[0]:+.2f})")
name2, b = read(swap(good), swap(old))
check(name2 == "GEFS much closer" and close(a[0], -b[0]) and close(a[1], [-b[1][1], -b[1][0]]) and close(a[3], [-x for x in b[3]]) and close(a[5], -b[5]),
      "swapping the families flips every sign and mirrors the label")
ties = [read(table(10 + k, (0.6, 0.6)), table(30 + k, (0.6, 0.6), seasons=es.OLD), n=400)[0] for k in range(12)]
check(sum("closer" in x for x in ties) <= 1, f"a planted tie is not called ({', '.join(sorted(set(ties)))})")
wet, _ = read(table(1, (0.9, 0.5), bias=(3.0, 0.4)), table(2, (0.9, 0.5), (3.0, 0.4), es.OLD))
check(wet == "ECMWF much closer", "a family that always runs three times too wet is still judged on its storms")

# --- factors ---
r = good["CLN", "3-5"]
f0 = es.factors(r, "ecmwf")[0]
y2 = r.y.copy()
y2[r.season == 2024] *= 50
f1 = es.factors(r._replace(y=y2), "ecmwf")[0]
check(close(f0[r.season == 2024], f1[r.season == 2024]) and not close(f0[r.season == 2023], f1[r.season == 2023]), "a factor never uses its own winter")
draws = {k: np.ones(3) for k in {(int(s), int(b)) for s, b in zip(r.season, r.block)}}
check(close(es.redraw_gain(good, "3-5", draws), es.pooled(good, "3-5")), "redrawing every block once gives the point value")
d = es.block_draws(good, ("3-5",), 50)
check(all(close(sum(v for (s, _), v in d.items() if s == q), len([1 for s, _ in d if s == q])) for q in es.NEW), "blocks are redrawn within each winter")

sh = es.refit(good, "shared")["CLN", "3-5"]
check(close(es.factors(sh, "ecmwf"), es.factors(sh, "gefs")) and close(es.factors(es.refit(good, "none")["CLN", "3-5"], "gefs"), 1), "stress checks: one factor for both, or none")

# --- fair CRPS ---
rng = np.random.default_rng(5)
y = rng.normal(size=40000)
c51, c31 = (es.fair_crps(rng.normal(size=(40000, m)), y).mean() for m in (51, 31))
check(abs(c51 - c31) < 0.006 and abs(c51 - 1 / np.sqrt(np.pi)) < 0.01, f"51 and 31 draws from one distribution score level ({c51:.3f}, {c31:.3f})")
x = np.array([[0.0, 1.0, 4.0]])
brute = np.abs(x - 2).mean() - sum(abs(p - q) for p in x[0] for q in x[0]) / (2 * 3 * 2)
check(close(es.fair_crps(x, np.array([2.0])), brute), "fair CRPS equals the sum over pairs")

# --- labels ---
L = es.label
ok = ([.1, .3], [.12, .28], [.2, .2, -.1], [-.1, .2], .1)
check(L(.2, *ok) == "ECMWF much closer" and L(.10, [.01, .19], *ok[1:]) == "ECMWF closer", "closer from 5%, much closer from 15%")
check(L(.04, [.01, .07], [.02, .06], [.1, .1, .1], [-.1, .1], .1) == "About the same", "under 5% and the range inside 10%: about the same")
check(L(.2, ok[0], ok[1], [.2, -.1, -.1], ok[3], .1) == "Not decided", "one winter in three is not enough")
check(L(.2, ok[0], ok[1], ok[2], [-.3, -.1], .1) == "Not decided", "older winters clear of 0 the other way block it")
check(L(.2, ok[0], ok[1], ok[2], ok[3], -.01) == "Not decided", "a whole-spread score on the other side blocks it")
check(L(.12, [-.02, .22], [.01, .2], [.1, .1, .1], [-.1, .1], .1) == "Leans ECMWF, not shown" and
      L(-.12, [-.22, .02], [-.2, -.01], [-.1, -.1, -.1], [-.1, .1], -.1) == "Leans GEFS, not shown", "a lean needs the 80% range and all three winters")
check(L(0, [-.12, .12], [-.08, .08], [.1, -.1, 0], [-.1, .1], .0) == "Not decided", "a wide range round 0 is not decided")

# --- splits ---
D = lambda n: dt.date(2024, 1, 1) + dt.timedelta(days=n)  # noqa: E731
check(es.one_vote({D(0): 1, D(5): 3, D(10): 2, D(11): 1, D(30): 1, D(31): 1}) == [D(5), D(11), D(30)], "one vote a storm: widest first, 5 days either side, ties to the earlier day")
st = es.split_storms(good, "3-5")
gaps_ok = all(abs((p[1] - q[1]).days) > 5 for p in st for q in st if p[0] == q[0] and p[1] != q[1])
check(len(st) > 20 and gaps_ok, f"split storms in a region are more than 5 days apart ({len(st)})")
dr = es.block_draws(good, ("3-5",), 2000)
check(es.split_reading(st, dr)[0] == "Follow ECMWF on a split", "a family that wins the splits is followed")
bad_raw = [(*s[:5], {"ecmwf": 2.0, "gefs": 1.0, "middle": 1.0}) for s in st]
check(es.split_reading(bad_raw, dr)[0] == "Not decided", "... not if it is worse without the factors")
check(es.split_reading(st[:19], dr)[0] == "Counts only", "19 storms: counts only")
mid = [(*s[:4], {"ecmwf": 1 + .1 * (i % 2), "gefs": 1 + .1 * (i % 3), "middle": .2 + .05 * (i % 2)}, {"ecmwf": 1.0, "gefs": 1.0, "middle": .9}) for i, s in enumerate(st)]
check(es.split_reading(mid, dr)[0] == "Use the middle", "the middle is named when it beats both")
check(es.misses(3, 1, 1.5) == {"ecmwf": 1.5, "gefs": .5, "middle": .5}, "the middle is the plain average of the two")

# --- load and the whole page ---
days, base = {}, dt.date(2020, 11, 1)
prec = {p: 0.0 for p in es.PLACES + es.SECOND if p != "CLN"}
rng = np.random.default_rng(9)
with open(tmp / "backtest/obs/snotel_daily.csv", "w") as fs, open(tmp / "backtest/obs/alta_collins_daily.csv", "w") as fa:
    fs.write("triplet,date,prec\n")
    fa.write("date,new_snow,new_water,density\n")
    for i in range(6 * 366):
        d = base + i * es.D1
        rain = rng.gamma(0.4, 0.6)
        for p in prec:
            prec[p] = round(prec[p] + rain, 2)
            if not (p == "825:CO:SNTL" and d == dt.date(2024, 1, 10)):
                fs.write(f"{p},{d},{prec[p]}\n")
        fa.write(f"{d},1,{rain:.2f},9\n")
        days[d] = rain
for s in es.OLD + es.NEW:
    for f in es.FAMILIES:
        with gzip.open(tmp / f"ensembles/{s}-{f}.csv.gz", "wt") as fh:
            w = csv.writer(fh)
            w.writerow(["issue"])
            for win in ea.WINDOWS:
                for d in ea.issue_days(s, win):
                    truth = sum(days[d + k * es.D1] for k in range(win[0], win[1] + 1)) * rng.choice((0.3, 1.0, 2.0))
                    for p in es.PLACES + es.SECOND:
                        v = [f"{x:.4f}" for x in truth * rng.uniform(0.3, 1.0, ea.MEMBERS[f])]
                        if p == "CLN" and d == dt.date(2023, 12, 1) and f == "gefs":
                            v[3] = ""
                        w.writerow([d, p, f"{win[0]}-{win[1]}"] + v)
tab, gaps = es.load(tmp, es.OLD + es.NEW)
check(gaps["CLN", "3-5"] == {"a member blank": 1} and gaps["825:CO:SNTL", "3-5"] == {"gauge gap": 4}, "a blank member or gauge day drops the window for both families, and is counted")
check(close(tab["CLN", "1-2"].y[0], round(days[dt.date(2020, 11, 15)], 2) + round(days[dt.date(2020, 11, 16)], 2)), "days 1 to 2 of a Nov 14 run are Nov 15 and 16")
es.DRAWS = 200
es.block_draws.__defaults__ = (200, es.SEED)
page = es.report(tab, gaps)
check(page == es.report(tab, gaps) and "Counts only" not in page and page.count("**") >= 10 and "nan" not in page, "the page builds, twice the same, with no blank numbers")
print("all checks passed")
