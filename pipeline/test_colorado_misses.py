#!/usr/bin/env python3
"""Checks for the tests and words both halves of the Colorado misses share (research/PLAN.md section 76). Invented data only; no network, no pytest.
Run: python3 pipeline/test_colorado_misses.py        (exits 1 on the first failure)"""
import csv
import datetime as dt
import pathlib
import re
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import colorado_misses as cm  # noqa: E402

D, FOUR = dt.date, (2022, 2023, 2024, 2025)
N = 200                                                                           # shifts and redraws: enough for these


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def world(seed=4, leads=(1,), winters=FOUR, luck=.35, swing=0.):
    """Rows of some winters, a morning every other day, whose reports follow the number but for a storm's luck and a winter's level."""
    g, out = np.random.default_rng(seed), []
    for y in winters:
        level = np.exp(g.normal(0, swing)) if swing else 1
        for i in range(0, 150, 2):
            storm, t, u, v = g.lognormal(0, luck) * level, g.normal(-9, 4), g.normal(6, 4), g.normal(0, 5)
            for p in range(6):
                f = g.uniform(1, 9)
                for k in leads:
                    out.append((p, y, k, (D(y, 11, 12) + dt.timedelta(days=i)).toordinal(), f, np.floor(f * storm + .5), t, u, v))
    a = np.array(out).T
    return cm.Rows(*(x.astype(int) for x in a[:4]), *a[4:])


def pages(rs, **more):
    st = cm.Stretch("A", "An invented stretch", "The number: invented.", rs, rs, 0, {'2"': (1.5, 2.5), '3 to 5"': (2.5, 5.5), '6"+': (5.5, np.inf)}, None, (6,), {"Another": (rs, rs, True)})._replace(**more)
    lines, table = cm.section(st, N, N)
    return "\n".join(lines), table


# ---------- the index ----------
rs = world(swing=.4)
sl, dr = cm.slices(rs), cm.redraws(rs, N)
cold, mild = sl["coldest third"] == 1, sl["mildest third"] == 1
check(len(sl) == 9 and all(abs((x == 1).mean() - 1 / 3) < .05 for n, x in sl.items() if "third" in n) and ((sl["southwest side"] == 1) & (sl["east side"] == 1)).sum() == 0, "nine slices: thirds hold a third each, and a wind has one side")
flat = rs._replace(r=rs.f * np.array([1, .5, 2, 1, 1, 1])[rs.place] * np.array([1, 2, .7, 1.4])[rs.winter - 2022])
v = cm.index(flat, sl["coldest third"])
check(np.allclose(v[:, -1], 1, atol=.04) and np.allclose(v[~np.isnan(v)], 1, atol=.09), "a resort's own level and a winter's are no slice's doing: 1.00")
bias = rs._replace(r=rs.f * np.array([1.5, 1, .6])[np.digitize(rs.f, cm.BANDS)])
most = (np.random.default_rng(5).random(len(rs.f)) < np.where(rs.f > 6, .7, .2)).astype(int)
check(np.allclose(cm.index(bias, most)[:, -1], 1, atol=.08) and cm.index(bias, most, sized=False)[-1, -1] < .85, "nor is a miss that goes by size: a slice that holds the big ones is set beside others as big")
plant = flat._replace(r=flat.r * np.where(cold & (rs.place == 2), 1.5, 1))
check(abs(cm.index(plant, sl["coldest third"])[2, -1] - 1.5) < .03 and abs(cm.index(plant, sl["coldest third"])[1, -1] - 1) < .03, "half as much again in one slice at one resort comes back as 1.50 there and 1.00 next door")
six = world(leads=(3, 4, 5))
check(cm.mornings(six, six.f > 0)[0, -1] == (six.place == 0).sum() / 3 == cm.mornings(six, (six.place == 0) & (six.lead == 4))[-1, -1], "a morning counts once, however many runs reached it")
few = cm.slices(six)["coldest third"] * 0
few[np.flatnonzero((six.place == 0) & (six.winter == 2023))[:6]] = 1
check(np.isnan(cm.by_winter(six, few)[0]).sum() == 6 and np.isnan(cm.by_winter(six, few)[0, 3]), "a winter with two mornings in the slice has no index, though six forecasts of them are in")

# ---------- the words ----------
nan = np.nan
check(cm.spell(.8, .001, .001, [nan, nan, .7, .7, 1.3, 1.3]) == (cm.CALM, 2), "two of four winters is two of four: a winter without the slice is no vote for a miss that goes down")
check(cm.spell(.8, .001, .001, [nan, nan, .7, .7, .9, .9])[0] == "Steady miss" and cm.spell(.8, .001, .03, [nan, nan, .7, .7, .9, .9])[0] == "Lead", "every one of four; and a steady miss is one the whole list hardly gives by chance")
check(cm.spell(1.3, .01, .01, [1.2, 1.2, 1.2, 1.2, 1.2, .9])[0] == "Steady miss" and cm.spell(1.3, .01, .01, [1.2, 1.2, 1.2, 1.2, .9, .9])[0] == cm.CALM and cm.spell(1.1, .001, .001, [1.1] * 6)[0] == cm.CALM, "of six, five; and 10% is too little for a word")

# ---------- chance ----------
turn = cm.turned(rs, sl, N)
got = {(s.name, s.place): s for s in cm.read(rs._replace(r=np.floor(rs.r * np.where(cold & (rs.place == 0), 2, 1))), sl, dr, turn)}
check(got["coldest third", "Steamboat"].word == "Steady miss" and got["coldest third", "Winter Park"].word != "Steady miss", "a slice that brings twice as much at one resort is a steady miss there and not elsewhere")
check(all(s.whole >= s.own - .02 for s in got.values()) and np.mean([s.whole for s in got.values()]) > np.mean([s.own for s in got.values()]) + .2, "chance anywhere is chance among all nine slices at every place")
day = np.unique(rs.day[rs.winter == 2023], return_inverse=True)[1]
same = np.zeros(len(rs.f), int)
same[rs.winter == 2023] = day < 20                                                # one spell of 20 mornings
hits = [cm.index(rs, same)[-1, 3], *cm.turned(rs, {"spell": same}, 50)[:, 0, -1, 3]]
check(np.nanstd(hits) > .02 and turn.shape == (N, 9, 7, 7), "the weather is turned round within a winter, so a spell stays a spell")
hole = {"x": np.where((rs.place == 3) & (rs.day % 4 == 0), -1, sl["coldest third"])}
check(np.allclose(cm.over_day([36, 42, 48, 60]), [.125, .25, .375, .25]) and np.allclose(cm.over_day([60, 72, 84]), [.25, .5, .25]), "a day's weather is weighed by time, though the run keeps its first hours closer together")
check(np.isfinite(cm.turned(rs, hole, 5)[:, 0, 3, -1]).all(), "a resort's morning without weather borrows another's, and doesn't spoil the turn")
some = [cm.by_luck(q := world(k, luck=.6), cm.slices(q), cm.turned(q, cm.slices(q), N), 60) for k in (1, 2)]
check(all(0 < a < 6 and b < .4 for a, b in some), "chance alone gives a few leads a page and hardly a steady miss")
zero = rs._replace(r=np.where(sl["east side"] == 1, 0, rs.r))
check(all(np.isfinite(x) for x in cm.by_luck(zero, sl, cm.turned(zero, sl, 60), 30)), "a slice where nothing fell spoils nothing")
b = cm.redraws(rs, 50)
check(all(np.allclose(b.times[:, [i for i in range(b.times.shape[1]) if (rs.winter[b.block == i] == y).any()]].sum(1), len(np.unique(b.block[rs.winter == y]))) for y in FOUR), "blocks are redrawn within their winter")

# ---------- Alta's pattern ----------
mild = sl["mildest third"] == 1
alta = {s.place: s for s in cm.mild_cold(rs._replace(r=rs.r * np.where(mild, .6, 1)), sl, dr, N)}
other = {s.place: s for s in cm.mild_cold(rs._replace(r=rs.r * np.where(mild, 1.6, 1)), sl, dr, N)}
check(alta["All of them"].word == cm.ALTA and abs(alta["All of them"].index / {s.place: s for s in cm.mild_cold(rs, sl, dr, 20)}["All of them"].index - .6) < .02, "mild storms that bring 0.6 as much are Alta's pattern, and come back as 0.6")
check(other["All of them"].word == cm.CALM, "mild storms that bring more are not")
lone = {s.place: s for s in cm.mild_cold(rs._replace(r=rs.r * np.where(mild & (rs.place == 1), .4, 1)), sl, dr, N)}
check(lone["Winter Park"].word == "Lead" and lone["All of them"].word == cm.CALM, "one resort's alone, when all of them together don't show it, is a lead")

# ---------- the level ----------
g = np.random.default_rng(1)
many = world(3, luck=.6)
right = many._replace(f=np.repeat(g.uniform(1, 9, len(many.f) // 6), 6))
right = right._replace(r=np.floor(right.f * np.exp(g.normal(0, .6, len(right.f))) + .5))
lev = cm.levels(right, cm.redraws(right, N), {'2"': (1.5, 2.5), '6"+': (5.5, np.inf)})
check(abs(lev["every size", "All of them"].share - .5) < .04 and lev["every size", "All of them"].ratio > 1.1 and not lev["every size", "All of them"].word.startswith("Runs"), "a number in the middle of what falls has half the reports above it, though more falls than it says")
check(lev["every size", "Steamboat"].n == ((right.place == 0) & (right.f >= 1.5)).sum(), "a number counts from where it says 2\"")
short = cm.levels(right._replace(f=right.f / 1.6), cm.redraws(right, N), {'2"': (1.5, 2.5), '6"+': (5.5, np.inf)})
check(short["every size", "All of them"].word == "Runs low" and cm.levels(right._replace(f=right.f * 1.6), cm.redraws(right, N), {'2"': (1.5, np.inf)})["every size", "All of them"].word == "Runs high", "one well under it runs low, one well over runs high")
part = right._replace(r=np.where(right.winter < 2024, 3, .5) * right.f)
check(not cm.levels(part, cm.redraws(part, N), {'2"': (1.5, np.inf)})["every size", "All of them"].word.startswith("Runs"), "two winters each way is no level")
check(list(cm.above(np.array([2.4, 2.5, 3.4]), np.array([2., 2., 4.]))) == [.5, 0, 1] and cm.said_came(np.array([5.4, 5.5, 9]), np.array([6., 5., 6.]), 6) == (2, 2, 1), "above in whole inches, a tie counts half; 6\" is said from 5.5")

# ---------- the fix ----------
rs = world(5)
sl, dr = cm.slices(rs), cm.redraws(rs, N)
cold, mild = sl["coldest third"] == 1, sl["mildest third"] == 1
every = rs.f > 0
low = rs._replace(r=rs.r * 2)
check(cm.helps(low, dr, every).word == "Helps" and abs(cm.helps(low, dr, every).factor - 2) < .25, "a number at half of what falls is helped by a factor near 2")
two = rs._replace(r=rs.f * np.where(rs.winter < 2024, 1.6, .6))
check(cm.helps(two, dr, every).word == cm.CALM, "a factor that is right only for the winters it was made on doesn't help")
own = cm.own_factor(low)
check(cm.helps(low, dr, cold, own).over < .05 and cm.helps(low._replace(r=low.r * np.where(cold, 1.6, 1)), dr, cold, cm.own_factor(low._replace(r=low.r * np.where(cold, 1.6, 1)))).over > .05, "a slice's factor is set against the resort's own")
swap = rs._replace(r=rs.f * np.where(rs.winter == 2022, 1, 3))
check(np.allclose((cm.own_factor(swap) / swap.f)[swap.winter == 2022], 3, atol=.02), "which never learns from the winter it is tried on")
check(cm.follows("Steady miss", "Helps", True) == cm.follows(cm.ALTA, "Helps", True) == cm.follows("Lead", "Helps", True, cm.HOLDS) == "put to Aybars" and "old version" in cm.follows("Steady miss", "Helps", False) and "not proposed" in cm.follows("Steady miss", "Helps", True, "Goes the other way")
      and "never a multiplier" in cm.follows("Steady miss", cm.CALM, True) and "lead" in cm.follows("Lead", "Helps", True, "Can't tell") and cm.follows("Runs low", cm.CALM, True) == "told, nothing changes", "what follows from each word")

# ---------- invented reports ----------
q = cm.invented(six, np.random.default_rng(1), cm.slices(six))
key = six.place * 10_000_000 + six.day
check(all(len(set(q[key == x])) == 1 for x in np.unique(key)[:60]), "one report a morning, whichever run it is set beside")
big = six._replace(f=np.full(len(six.f), 40.))
check(abs(np.mean([np.median(cm.invented(big, np.random.default_rng(k))) for k in range(40)]) / 40 - 1) < .06 and abs(np.mean([np.median(cm.invented(big, np.random.default_rng(k), low=.2)) for k in range(40)]) / 50 - 1) < .06, "whose middle is the number, or the number is so far under it")

# ---------- the page ----------
strong = rs._replace(r=np.floor(rs.r * np.where(cold & (rs.place == 0), 2.5, 1)))
text, table = pages(strong, others={"Same version now": (strong, strong, True), "Changed since": (rs, rs, False)}, extra=(["Older"], lambda s, p, up: ["Holds in older winters: 1.4" if up else "Can't tell"]))
three, four = text.split("**3. ")[1].split("**4. ")[0], text.split("**4. ")[1]
check("| Steady miss, coldest third | Steamboat |" in three and "Holds in older winters" in three and "Today's versions too" in three and "put to Aybars" in next(x for x in four.splitlines() if x.startswith("| Steady miss, coldest third | Steamboat")), "a steady miss is set beside the other forecasts and the older winters, its fix is tried, and the page says what follows")
gone, _ = pages(strong, others={"Same version now": (rs, rs, True), "Changed since": (strong, strong, False)})
check("May be the old version's" in next(x for x in gone.split("**3. ")[1].splitlines() if x.startswith("| Steady miss, coldest third | Steamboat")), "one that only a changed forecast shows may be the old version's")
melt = rs._replace(r=rs.r * np.where(mild, .85, np.where(cold, 1.12, 1)))
warm, _ = pages(melt, others={"Same version now": (melt, melt, True)}, extra=(["Older"], lambda s, p, up: [f"{s}, up {up}"]))
line = next(x for x in warm.split("**3. ")[1].splitlines() if x.startswith("| Alta's pattern, mild beside cold | All of them"))
check("mild beside cold, up False" in line and "Today's versions too" in line, "Alta's pattern is checked as itself, mild beside cold, and not as two thirds against the rest")
low, _ = pages(rs._replace(r=rs.r * 2))
check("| Runs low, every size | All of them |" in low.split("**3. ")[1] and "**Helps**" in low.split("**4. ")[1], "a level that is off has its check and its fix too")
check(not re.search(r"20\d\d-\d\d-\d\d", text) and not any(re.search(r"20\d\d-\d\d-\d\d", str(x)) for r in table for x in r) and all(len(r) == len(cm.COLUMNS) for r in table), "no date on the page or in the table, whose rows are whole")

# ---------- the reports ----------
tmp = pathlib.Path(tempfile.mkdtemp()) / "r.csv"
with tmp.open("w", newline="") as f:
    csv.writer(f).writerows([["resort", "date", "snow_in", "estimated"], ["Steamboat", "2024-01-10", 5, "no"], ["Steamboat", "2024-01-11", 9, "yes"], ["Steamboat", "2026-12-05", 40, "no"], ["Steamboat", "2024-01-12", "", "no"]])
check(cm.reports(tmp)["STORM"] == {D(2024, 1, 10): 5.} and np.isnan(cm.exists(cm.reports(tmp))["STORM"][D(2024, 1, 10)]), "no estimated report, none from this winter, and before the read only whether there is one")
print("all good")
