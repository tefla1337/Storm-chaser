"""python3 pipeline/test_setup_lean.py: research/setup_lean.py on invented storms. No network, no report."""
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile
import types

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import setup_lean as s  # noqa: E402

mp, D = s.mp, dt.date


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("ok", what)


# ---- the air ----
check(abs(s.saturated(0.) - 610.8) < 1 and abs(s.saturated(-30.) - 38.0) < .5, "saturation at freezing, and over ice in the cold")
check(259.9 < s.saturated(-10.) < 286.6, "between ice and water at -10 C")
q = .622 * s.saturated(-10.) / (70000 - .378 * s.saturated(-10.))
check(abs(s.humidity(q, -10., 700) - 100) < .01 and abs(s.humidity(q / 2, -10., 700) - 50) < .2 and s.humidity(2 * q, -10., 700) == 100, "humidity from specific humidity, never over 100")
check(abs(s.lifted(0.) + 16.7) < .4 and s.lifted(-10.) < -27, "cloudy air raised from 700 to 500 mb cools by about 17 C from freezing, more when it is colder")

# ---- what a forecast says ----
wet, air = np.array(mp.past.WET), len(mp.past.AIR)
W = 10 / 2 ** .5


def storm(u, v, t=-10., rh=(95., 90.), south=40., north=10., t5=None):
    x = {"p": np.full((5, len(wet), 5), 2.54), "t": np.full((5, air, 5), t), "u": np.full((5, air, 5), u), "v": np.full((5, air, 5), v)}
    speed = np.where(s.JET < 41, south, north)[None, None, :, None] * np.ones((5, air, len(s.JET), 5))
    global wind
    wind = {"u": speed, "v": 0 * speed}
    return x, {"t5": np.full((5, air, 5), s.lifted(t) if t5 is None else t5), "r7": np.full((5, air, 5), rh[0]), "r5": np.full((5, air, 5), rh[1]), "jet": s.sides(speed, 0 * speed)}


f = s.measures(*storm(W, -W), "CLN", 4)
check(f["hours"] == 48 and abs(f["still"]) < 1e-6 and 25 < f["jet"] <= 30, "two mornings of deep cloud in northwest wind: all 48 hours count, the air is neutral, the jet is to the south")
check(s.measures(*storm(-W, W), "CLN", 4)["hours"] == 0 and s.measures(*storm(W, -W, rh=(95, 60)), "CLN", 4)["hours"] == 0 and s.measures(*storm(W, -W, rh=(80, 90)), "CLN", 4)["hours"] == 0, "wind off the back of the mountain, a dry top or a dry bottom: none")
check(s.measures(*storm(3, 0), "JHRV", 4)["hours"] == 0 and s.measures(*storm(6, 0), "JHRV", 4)["hours"] == 48, "3 m/s of west wind into the Tetons is too little, 6 is enough")
check(s.measures(*storm(W, -W, south=10, north=40), "CLN", 4)["jet"] < -25, "a jet to the north counts the other way")
u = np.zeros((1, 1, len(s.JET), 5))
u[0, 0, s.JET == 38], u[0, 0, s.JET == 47] = 80, 40
check(s.sides(u, 0 * u)[0, 0, 0] == 80 / 8 - 40 / 8 and s.sides(u, 0 * u)[0, 0, 1] == 80 / 8 - 40 / 8 and s.sides(u, 0 * u)[0, 0, 2] == 80 / 8 - 40 / 8, "eight latitudes either side, each place's own")
check(abs(s.measures(*storm(W, -W, t5=float(s.lifted(-10.)) + 4), "CLN", 4)["still"] + 4) < 1e-6, "air 4 C warmer aloft than cloud raised to it holds the cloud down")
x, sky = storm(W, -W)
x["p"][:] = 0
check(s.measures(x, sky, "CLN", 4) is None, "no water, nothing to say")
x, sky = storm(W, -W)
x["p"][:, :6], sky["t5"][:, 4:] = 0, s.lifted(-10.) + 8
check(s.measures(x, sky, "CLN", 4)["still"] < -4, "it counts where the water is")
size = np.array([6., 8, 12, 20, 30])
more, line = s.for_its_size(10 + 5 * np.log(size), size)
check(np.abs(more).max() < 1e-9 and np.allclose(line, (10, 5)) and s.for_its_size(np.array([10., 10, 40, 10, 10]), size)[0][2] > 15, "hours are read against what a total that size has")
check(np.allclose(s.for_its_size(np.array([99., 10, 10, 10, 10]), np.array([2., 8, 12, 20, 30]))[1], (10, 0)), "the line is made on totals of 6 inches or more")

# ---- just either side of every line; each place its own; members and hours in their places ----
def hours(place, degrees, speed, low, high):
    a = np.radians(degrees)
    return s.measures(*storm(-speed * np.sin(a), -speed * np.cos(a), rh=(low, high)), place, 4)["hours"]


check([hours("CLN", 290, v, 90, 80) for v in (4.9, 5.1)] == [0, 48] and [hours("CLN", 290, 9, v, 80) for v in (84, 86)] == [0, 48] and [hours("CLN", 290, 9, 90, v) for v in (69, 71)] == [0, 48], "5 m/s at the mountain, 85% low down, 70% higher up")
check([hours(c, 225, 10, 90, 80) for c in ("CLN", "JHRV")] == [0, 48] and [hours(c, 330, 10, 90, 80) for c in ("CLN", "JHRV")] == [48, 0], "a southwest wind blows into the Tetons and not up Little Cottonwood, a north-northwest one the other way round")
x, sky = storm(W, -W)
keep = {k: v.copy() for k, v in sky.items()}
for k in ("r7", "r5"):
    sky[k][..., 0] = 0
check(s.measures(x, sky, "CLN", 4)["hours"] == 0 and s.measures(x, sky, "JHRV", 4)["hours"] == 48, "each place reads its own column")
sky = {k: v.copy() for k, v in keep.items()}
sky["r7"][:2] = 0
check(abs(s.measures(x, sky, "CLN", 4)["hours"] - 48 * 3 / 5) < 1e-9, "the average of the five members")
sky = {k: v.copy() for k, v in keep.items()}
sky["jet"][:, :3], x["p"][:, 4:] = -20, 0
check(s.measures(x, sky, "CLN", 4)["jet"] < -15, "the jet counts while it snows")
n, each = s.lean("CLN", {"hours": np.array([99., -99, 0]), "still": np.array([99., -99, -2]), "jet": np.array([99., -99, 0])})
check(n.tolist() == [3, -3, 0] and each["hours"].tolist() == [1, -1, 0], "three votes up, three down, none")

# ---- invented winters ----
rng = np.random.default_rng(7)
k, winters = 63, np.concatenate([np.arange(2004, 2019), np.arange(2020, 2026)])
day = [D(int(w), 12, 1) + dt.timedelta(days=2 * j) for w in winters for j in range(k)]
winter = np.repeat(winters, k).astype(float)
raw = rng.uniform(2, 12, len(day))
number = np.where(winter >= mp.RECENT, raw * 2 * rng.lognormal(0, .3, len(day)), np.nan)          # ours strays from the stand-in, as it does
sky = [dict(zip(s.CHECKS, v)) for v in np.stack([rng.normal(sum(s.VOTES["CLN"][q]) / 2, 1.2 * np.diff(s.VOTES["CLN"][q])[0], len(day)) for q in s.CHECKS], 1)]          # about a third each way
t = s.lay_out("CLN", day, np.full(len(day), 4.), winter, number, rng.uniform(-14, -2, len(day)), raw, {"temperature": rng.uniform(-14, -2, len(day))}, {}, sky)
g, (old, new), dr = t.group["votes"], mp.sides(t), mp.draws(t, 500)
check((t.number >= mp.FLOOR).all() and set(g) == {0, 1, 2} and (t.f["votes"][g == 2] >= s.LEAN).all() and (t.f["votes"][g == 0] <= -s.LEAN).all() and (np.abs(t.f["votes"][g == 1]) < s.LEAN).all(), "the read leans at two votes or more to one side")
check(mp.LINES["CLN"].get("votes") is None and mp.lay_out.__module__ == "miss_patterns", "miss_patterns is left as it was")
a, b = s.levels(t, "votes", 2000)
check(.9 < a < 1.1 and np.percentile(b, 2.5) < 1 < np.percentile(b, 97.5) and .02 < b.std() < .12, "votes that have nothing to do with our number leave the stand-in's levels alike, and their luck is known")
flat = t.how["flat"] * t.made
check(abs(mp.told(np.where(old, flat, t.number)[old], mp.start(t, "votes")[old], g[old]) - 1 / a) < .01, "reports that follow the stand-in at one level read as nothing but the levels")
tied = [m | {"hours": 5 * float(np.log(q)) + 3 * float(np.random.default_rng(j).standard_normal())} for j, (m, q) in enumerate(zip(sky, raw))]
u = s.lay_out("CLN", day, np.full(len(day), 4.), winter, number, rng.uniform(-14, -2, len(day)), raw, {"temperature": rng.uniform(-14, -2, len(day))}, {}, tied)
check(abs(s.levels(u, "hours", 10)[0] - 1) < .12, "many hours for its size doesn't pick storms where our number is under the stand-in")
check(abs(a - t.lift["votes"][2] / t.lift["votes"][0]) < 1e-9, "the levels' luck is that of the very storms the levels are made on")
even = np.ones((2, 6, 2))
even[0, 0, 1] = 4          # one recent winter in six has ours four times the stand-in's for storms leaned up: 1.5 times over all, 1 in the draws without it, 2.5 with it three times
odd = t._replace(how=t.how | {"sums": t.how["sums"] | {"votes": even}})
r = s.look(odd, mp.start(t, "votes"), "votes", False, mp.draws(t, 4000))[1]          # reports that are just what we said: all of the range is the levels' luck
check(np.allclose(r, (1.5 / 2.5, 1.5)), "the levels' luck is in the range, the right way up")
truth, up = mp.start(t, "votes"), np.where(g == 2, 1.25, np.where(g == 0, .8, 1))
check(s.look(t, truth, "votes", True, dr)[3] == "Not shown", "nothing put in, nothing found")
a, r, b, word = s.look(t, truth * up, "votes", True, dr)
check(word == "Tells more" and abs(a - 1.25 / .8) < .06 and abs(b - 1.25 / .8) < .06, "storms leaned up that bring a quarter more, and leaned down a fifth less, are found at that size")
check(s.look(t, truth / up, "votes", True, dr)[3] == "Points the wrong way", "the opposite has its own word")
check(s.look(t, truth * np.where(old, up, 1), "votes", True, dr)[3] == "Not shown", "not when only the stand-in is off")
check([s.said(*v) for v in ((1.3, (1.1, 1.5), 1.05), (1.3, (1.1, 1.5), 1.2), (.8, (.6, .9), .85), (.8, (.6, .9), 1.1), (1.3, (.99, 1.5), 1.3), (1.3, (1.1, 1.5), np.nan))] == ["Not shown", "Tells more", "Points the wrong way", "Not shown", "Not shown", "Not shown"], "both groups of winters have to say it, either way")
m = s.mend(t, truth * up)
check(m["word"] == "Worth moving the number" and m["times"] == 1.25 and m["ahead"] == 21 and min(m["live"].values()) > .8, "one number for both ways would mend it")
warm = truth * up * np.exp(-.08 * t.f["temperature"])
m, w0, start = s.mend(t, warm), t.group["votes"] - 1, mp.start(t, "votes")
miss = lambda number, q: np.abs(number - warm)[q].sum()          # noqa: E731
check(all(abs(m["live"][o] - (1 - miss(start * m["times"] ** w0, q) / miss(start, q))) < 1e-9 for o, q in ((False, old & (w0 != 0)), (True, new & (w0 != 0)))), "the last check is on our number as it is, with the one multiplier")
m = s.mend(t, truth * np.where(old, up, 1 / up))
check(m["gain"] > .03 and m["times"] > 1 and m["live"][True] < 0 and m["word"] == "Tells more, too little to use", "both groups of winters have to gain")
m = s.mend(t, truth * up ** .1)
check(m["times"] == 1 and m["word"] == "Tells more, too little to use", "a tiny lean moves nothing")
m = s.mend(t, truth / up)
check(m["times"] < 1 and m["word"] == "Tells more, too little to use", "nor does a number that would have to go the other way")
z = truth * up ** .5 * np.exp(1.2 * np.random.default_rng(2).standard_normal(len(truth)))
check(s.mend(t, z)["word"] == "Tells more, too little to use", "a real lean under much luck is too little to use")
_, out = s.tried((t, "lean", 2.2, .1, 6, 200))
check(out["Tells more"] == 6 and out["Worth moving the number"] >= 5, "a strong lean is found on made-up luck")

# ---- the page, the files ----
have = {t.day[i] + dt.timedelta(4 + j): v for i, v in enumerate(truth * up / 2) for j in range(2)}
text = s.page({"CLN": t}, {"CLN": have})
check(all(w in text for w in ("## Alta", "leans up", "- hours:", "- still:", "- jet:")) and "\u2014" not in text, "the page has its lines and no long dashes")
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    for j in range(3):
        np.savez_compressed(d / f"2010-01-0{j + 1}.npz", **{q: v + j for q, v in (storm(W, -W)[1] | wind).items() if q != "jet"})
    s.pack(d, d / "sky.npz")
    a, b = s.load(d), s.load(d / "sky.npz")
    check(list(a) == list(b) == [D(2010, 1, j) for j in (1, 2, 3)] and max(np.abs(a[q][v] - b[q][v]).max() for q in a for v in s.READ) < .0051, "packed and read back to a hundredth")

# ---- one run pulled, all of it invented ----
K, H = 273.15, mp.past.AIR
with tempfile.TemporaryDirectory() as d:
    d, real = pathlib.Path(d), (s.wanted, mp.past.get, mp.past.value, s.column)
    s.wanted = lambda day, m: [(k, k in ("r7", "r5"), h, k, (h, mp.past.MEMBERS.index(m))) for k in s.SKY for h in H]
    mp.past.get = lambda u, rng=None: (u, *rng)
    mp.past.value = lambda msg, k: np.full(5, {"t5": K - 30 + msg[2], "r7": 1e-3 * (1 + msg[2]), "r5": 1e-4 * (1 + msg[2])}[k])
    s.column = lambda msg: np.full((len(s.JET), 5), msg[1] + 100 * msg[2])
    t7 = np.full((5, len(H), 5), -5.)
    s.one_run((d, D(2010, 1, 1), t7))
    z = np.load(d / "2010-01-01.npz")
    s.wanted, mp.past.get, mp.past.value, s.column = real
check(np.allclose(z["r7"][1], s.humidity(2e-3, -5, 700)) and np.allclose(z["r5"][1], s.humidity(2e-4, -29, 500), atol=1e-3) and np.allclose(z["t5"][3], -27) and (z["u"][2, 4] == H[4] + 200).all(), "each level's humidity with its own temperature, each member and hour in its place")

# ---- each total gets its own run's sky ----
with tempfile.TemporaryDirectory() as d:
    d, days = pathlib.Path(d), [D(2010 + 11 * (j // 30), 1, 1) + dt.timedelta(days=2 * (j % 30)) for j in range(60)]
    runs = {}
    for j, q in enumerate(days):
        x, sky = storm(W, -W, t5=float(s.lifted(-10.)) + j / 10)
        runs[q] = x
        if j != 7:
            np.savez(d / f"{q}.npz", **{k: v for k, v in (sky | wind).items() if k != "jet"})
    n = len(days)
    now = np.array([q.year > 2019 for q in days])
    real = mp.rg.gather, mp.past.saved, mp.our_numbers, s.rows
    mp.rg.gather, mp.past.saved, mp.our_numbers = lambda data: {"CLN": [], "JHRV": []}, lambda p: runs.items(), lambda r: {}
    s.rows = lambda data, place, ours: (place, days, np.full(n, 4), np.array([q.year - 1 for q in days], float), np.where(now, 10. + np.arange(n) % 3, np.nan), np.full(n, -12.), 4. + np.arange(n) % 5, {"temperature": np.linspace(-12, -3, n)}, {})
    got = s.tables(d, d)
    mp.rg.gather, mp.past.saved, mp.our_numbers, s.rows = real
    q = got["CLN"]
    check(set(got) == {"CLN", "JHRV"} and q.how["left"] == 1 and days[7] not in q.day and len(q.day) > 40 and all(abs(v + days.index(k) / 10) < .01 for k, v in zip(q.day, q.f["still"])), "the total whose run is missing is left out, and every other keeps its own")

p = subprocess.run([sys.executable, s.__file__, "score", "/nowhere", "/nowhere", "/nowhere/out.md"], capture_output=True, text=True)
check(p.returncode == 1 and "reviewed" in p.stderr and "Traceback" not in p.stderr, "score refuses before the review, without opening anything")
print("setup_lean: all passed")
