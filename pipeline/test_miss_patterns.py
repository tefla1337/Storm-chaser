"""python3 pipeline/test_miss_patterns.py: research/miss_patterns.py on invented storms. No network, no report."""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import miss_patterns as m  # noqa: E402

D = dt.date


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("ok", what)


# ---- which hours make a total ----
wet = np.array(m.past.WET)
check(wet[m.steps("CLN", 4)].tolist() == list(range(90, 133, 6)) and wet[m.steps("CLN", 6)][-1] == 180, "Alta: two mornings are eight 6-hour steps, the last total ends with the file")
check(wet[m.steps("JHRV", 4)].tolist() == list(range(96, 139, 6)) and m.steps("JHRV", 6) is None, "Jackson's day starts 6 hours later, so a total first due 6 days out is left out, not cut short")

# ---- what a forecast says ----
shape = (5, len(m.past.AIR), 5)
x = {"p": np.zeros((5, len(wet), 5)), "t": np.full(shape, -10.), "u": np.full(shape, 6.), "v": np.full(shape, -6.)}
x["p"][:, :4] = 25.4
f = m.features(x, "CLN", 4)
check(abs(f["direction"] - 315) < 1e-9 and abs(f["wind"] - 72 ** .5) < 1e-9 and abs(f["temperature"] + 10) < 1e-9, "wind blowing to the southeast is a northwest wind; its speed; the temperature")
check(m.features(x | {"u": np.full(shape, -1.), "v": np.full(shape, -6.)}, "CLN", 4)["direction"] > 360, "a wind from just east of north goes with the northerly ones")
check(f["apart"] == 0 and abs(f["bunched"] - .5) < 1e-9, "five members alike; half of the water in the wettest 12 hours")
x["t"][:, :3], x["p"][0] = 0., 0.
g = m.features(x, "CLN", 4)
check(abs(g["apart"] - .5) < 1e-9 and g["temperature"] > -7, "a dry member spreads them, and the air counts where the water is")
check(m.features(x, "CLN", 6) is None, "a total no member has water for says nothing")
check(abs(m.made(x, "CLN", 4, (10, 0, 0)) - 4 * 10 * 4 / 5) < 1e-9, "the average member's water times the ratio")
check([m.month(D(2020, 12, 31)), m.month(D(2021, 1, 1)), m.month(D(2021, 3, 1))] == [0, 1, 3], "December 31, January 1, March 1")

# ---- our number, as section 51 has it ----
Row = m.rg.Row
r = Row("CLN", D(2021, 1, 10), 4, 2, 2020, 10., 16., -8., -6., -6., None)
check(m.our_numbers([r])[r.day, 4][0] == 16 and abs(m.our_numbers([r], own=True)[r.day, 4][0] - 11) < 1e-9, "m14 as it runs, and with its warm line read by the model's own temperature")
check(not m.our_numbers([r._replace(n=3), r._replace(first=3)]), "only totals of two mornings first due 4 to 6 days out")

# ---- invented winters ----
rng = np.random.default_rng(5)
n, winters = 63, np.concatenate([np.arange(2004, 2019), np.arange(2020, 2026)])
day = [D(int(w), 12, 1) + dt.timedelta(days=2 * k) for w in winters for k in range(n)]
winter = np.repeat(winters, n).astype(float)
raw = rng.uniform(2, 12, len(day))
feat = {"temperature": rng.uniform(-14, -2, len(day)), "direction": rng.uniform(210, 310, len(day)), "wind": rng.uniform(4, 13, len(day)), "bunched": rng.uniform(.3, .8, len(day)), "apart": rng.uniform(.1, .9, len(day)),
        "winter": np.array([m.month(d + dt.timedelta(4)) for d in day], float)}
north = feat["direction"] > 275
number = np.where(winter >= m.RECENT, raw * 2 * np.where(north, .8, 1), np.nan)
t = m.lay_out("CLN", day, np.full(len(day), 4.), winter, number, feat["temperature"] - 2, raw, feat)
check((t.number >= m.FLOOR).all() and len(t.day) == len(t.made) == t.leans.shape[1] and t.ours.sum() > 200, "cases at 6 inches or more, ours on the recent winters")
check(abs(t.lift["direction"][2] / t.lift["direction"][0] - .8) < .01 and abs(t.how["shift"] + 2) < 1e-9, "the stand-in comes down on northerly storms where our number does, so that isn't taken for a miss")
check(set(t.lift["size"]) == {t.how["flat"]}, "no level of its own by size")
old, new = m.sides(t)
dr = m.draws(t, 500)
truth = m.start(t, "direction")
check(m.look(t, truth, "direction", True, dr)[3] == "Not shown", "what our number already does is no miss")
g = t.group["direction"]
a, q, b, word = m.look(t, truth * np.where(g == 2, .7, 1), "direction", True, dr)
check(word == "A miss of its own" and q[1] < 1 and abs(a - .7) < .03 and abs(b - .7) < .03, "northerly storms that bring 0.7 of it are, by the size put in")
check(m.look(t, truth * np.where((g == 2) & old, .7, 1), "direction", True, dr)[3] == "Not shown", "not when only the stand-in misses")
check(m.look(t, truth * np.where(g == 2, np.where(old, .7, 1.3), 1), "direction", True, dr)[3] == "Not shown", "nor when ours misses the other way")
check(m.look(t, truth * np.where(g == 2, np.where(old, .6, .9), 1), "direction", True, dr)[3] == "Not shown", "nor when ours misses by less than half as much")
one = np.where((t.winter == 2004) & (g == 2), 9, 1) * truth
check(m.look(t, one, "direction", True, dr)[3] == "Not shown", "one winter alone can't show it")
check(m.pattern(1.2, (.98, 1.5), 1.2) == "Not shown" and m.pattern(1.2, (1.02, 1.5), np.nan) == "Not shown", "the older range has to be clear of 1, and the recent winters have to say something")

# ---- temperature in disguise ----
lean = t.leans[int(np.flatnonzero(m.LEANS == -.06)[0])]
s = m.start(t, "direction")
flat, by = m.even(t, s * lean, s)
check(abs(by[False] + .06) < .011 and abs(by[True] + .06) < .011, "a lean of 6% a degree is found for each group of winters")
tied = t._replace(group=t.group | {"direction": t.group["temperature"]})
check(m.look(tied, m.start(tied, "direction") * lean, "direction", False, dr)[3] == "A miss of its own" and m.look(tied, m.start(tied, "direction") * lean, "direction", True, dr)[3] == "Not shown", "a feature that is only temperature reads as a miss before the lean is taken out, and not after")

# ---- the correction ----
y = truth * np.where(g == 2, .7, 1)
r = m.correct(t, y, "direction")
check(r["word"] == "Worth a correction" and r["times"] == .7 and r["end"] == "northerly" and r["winters"] == 21 and r["ahead"] == 21 and min(r["live"].values()) > .5 and r["range"][0] > .5, "the northerly storms times 0.7, which would mend them")
r = m.correct(t, truth * np.where(g == 2, .97, 1), "direction")
check(r["times"] in (.95, 1.) and r["word"] == ("Worth a correction" if r["gain"] >= m.GAIN and min(r["live"].values()) > 0 and r["times"] < 1 else "Real, too little to use"), "a small miss is judged by what mending it gains")
z = truth * np.where(g == 2, .8, 1) * np.exp(1.2 * np.random.default_rng(2).standard_normal(len(truth)))
check(m.correct(t, z, "direction")["word"] == "Real, too little to use", "a real miss under much luck is too little to use")
check(m.end(t, truth * np.where(g == 0, 1.5, 1), "direction") == (0, True) and m.end(t, truth * np.where(g == 2, .8, 1), "direction") == (2, False), "the end that stands further from the rest is the one corrected, and which way it stands")
warm = t.leans[int(np.argmin(np.abs(m.LEANS + .06)))]
r = m.correct(t, truth * warm, "winter")
check(r["times"] == 1. and r["word"] == "Real, too little to use", "a lean with temperature alone earns no correction by time of winter")
r = m.correct(t, truth * warm * np.where(g == 2, .8, 1), "direction")
check(r["times"] == .8 and r["end"] == "northerly", "a pattern keeps its own size with a lean with temperature beside it")
z = [((truth[q], t.number[q])) for q in (old, new)]
check(m.offered(*z, "Centered") == "" and "1.20" in m.offered((1.2 * z[0][1], z[0][1]), (1.2 * z[1][1], z[1][1]), "Runs low") and "goes on" in m.offered((1.2 * z[0][1], z[0][1]), (1.2 * z[1][1], z[1][1]), "Runs low"), "one factor, made on the recent winters")
check("no number is proposed" in m.offered((z[0][1], z[0][1]), (1.2 * z[1][1], z[1][1]), "Runs low"), "and not when the older ones miss by more with it")
check("can't be told" in m.explains(.82, .84, (-.05, .1)) and "sits low" in m.explains(.82, .91, (.02, .15)) and "above the middle" in m.explains(.96, .84, (-.2, -.03)), "what a forecast over what fell means, said only when its range is clear")
g5, w5 = np.random.default_rng(5), np.repeat(np.arange(2010, 2016), 80)
s5 = g5.uniform(6, 20, 480)
half = s5 * np.exp(.6 * g5.standard_normal(480))
check(m.spread(half, s5, w5)[0] < 0 < m.spread(half, s5, w5)[1] and m.spread(1.4 * half, s5, w5)[0] > 0 and m.spread(half / 1.4, s5, w5)[1] < 0, "a centered number's range holds 0; one that sits a third low or high is clear of it")
# the one that goes live is the one tried: a multiplier a winter would hide a bad one
y8 = truth * np.where(g == 2, .8, 1) * np.exp(1.2 * np.random.default_rng(0).standard_normal(len(truth)))
r = m.correct(t, y8, "direction")
raw = m.start(t, "direction")
want = {o_: 1 - np.abs(np.where(g == 2, r["times"], 1) * raw - y8)[(g == 2) & (t.ours == o_)].sum() / np.abs(raw - y8)[(g == 2) & (t.ours == o_)].sum() for o_ in (False, True)}
check(len(set(r["chosen"].values())) > 1 and all(abs(r["live"][k] - v) < 1e-9 for k, v in want.items()), "where the winters' own multipliers differ, the one multiplier fitted on all winters is the one tried by itself")

# ---- what fell ----
have = {d + dt.timedelta(4 + i): 1. for d in t.day for i in range(2)}
gone = t.day[-1] + dt.timedelta(5)
del have[gone]
k, fell = m.reported(t, have)
check(len(k.day) == len(fell) < len(t.day) and set(fell) == {2.} and k.leans.shape[1] == len(fell) == len(k.group["wind"]), "a total with a missing report goes, everywhere at once")
have = {d: v for d, v in have.items() if d.year > 2006}
check((m.reported(t, have)[1][:20] == 0).all(), "in Alta's older file a day not listed had no snow")
check(len(m.reported(t._replace(place="JHRV"), have)[1]) < len(fell), "at Jackson it is a gap")

# ---- how a number sits ----
w = np.repeat(np.arange(21), 100)
s = rng.uniform(6, 30, 2100)
y = s * np.exp(.6 * rng.standard_normal(2100))
v = m.level(y, s, w, 500)
check(abs(v["above"] - .5) < .04 and v["range"][0] < .5 < v["range"][1] and .78 < v["over"] < .9 and abs(v["middle"] - 1) < .06, "a number half of the reports beat still adds up to about 0.84 of what falls")
v = m.level(1.3 * y, s, w, 500)
check(abs(v["middle"] - 1.3) < .08 and abs(v["above_centered"] - .5) < .03 and .78 < v["centered"] < .9 and v["miss"][1] < v["miss"][0], "one that sits low, and the same once centered")
h = m.without(np.where(w == 3, 100, 1) * s, s, w, m.middle)
check(h[w == 3].max() == 1 and h[w != 3].min() == 1, "a winter's own reports don't reach its factor")
for want, args in (("Runs low", (.6, (.52, .68), .58)), ("Not settled", (.6, (.49, .7), .58)), ("Not settled", (.6, (.52, .68), .5)), ("Runs high", (.4, (.3, .48), .42)), ("Centered", (.54, (.51, .57), .47)), ("Not settled", (.54, (.4, .6), .56))):
    check(m.sits(*args) == want, f"{want}: {args[0]:.0%} older, {args[2]:.0%} recent")

# ---- the runs on made-up luck ----
luck = m.luck(t, np.random.default_rng(1), 0.)
check(.9 < np.mean([m.luck(t, np.random.default_rng(i), 0.).mean() for i in range(40)]) < 1.1 and .45 < np.log(luck).std() < .75, "luck averages 1, with 0.6 of scatter")
_, out, hits = m.tried((t, "pattern", .5, .1, 8, 200))
check(out["direction"]["A miss of its own"] >= 7 and out["direction"]["Worth a correction"] >= 6 and hits == 8, "half the snow in a group is found")
_, words, over = m.seated((t, 1.6, .1, 8, 200))
check(words["Runs low"] >= 7 and over[1] < .7, "a number far too low reads Runs low")

# ---- the page ----
have = {t.day[i] + dt.timedelta(4 + j): v for i, v in enumerate(truth * np.where(g == 2, .7, 1) / 2) for j in range(2)}
text = m.page({"CLN": t}, {"CLN": have}, {"CLN": [("beside", s, y, w)]})
row = next(x for x in text.splitlines() if x.startswith("| direction"))
check("A miss of its own" in row and "**direction: " in text and "| beside | 2100 |" in text and "known: no correction" in text, "a line a feature, a correction for what is found, the level lines")
check("—" not in text, "no long dashes")
code = pathlib.Path(m.__file__)
p = subprocess.run([sys.executable, str(code), "score", "/nowhere", "/nowhere/out.md"], capture_output=True, text=True)
check(p.returncode == 1 and "reviewed" in p.stderr and "Traceback" not in p.stderr, "score refuses before the review, without opening anything")
print("miss_patterns: all passed")
