"""python3 pipeline/test_look_on_our_start.py: research/look_on_our_start.py on invented storms. No network, no report."""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import look_on_our_start as l  # noqa: E402

D = dt.date


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("ok", what)


# ---- what the matches say ----
c = l.Case(D(2010, 1, 1), 2009, 20., 9., False, 36.)
start = {D(2005, 1, k): 9. for k in range(1, 7)}
fell = {d: (19. if d.day <= 2 else 9.) for d in start}
pool, near = list(start), [D(2005, 1, 1), D(2005, 1, 2)]
got = l.say([(c, pool, near)], start, fell)[0]
check(abs(got - (39 / 19) / (75 / 55)) < 1e-9, "the matches' snow over what our start gave them, against all storms that size, an inch on both sides")
check(l.say([(c, pool, pool)], start, fell)[0] == 1, "matches no different from the rest add nothing")
check(l.say([(c, near, pool)], start, dict.fromkeys(start, 0.))[0] > 0, "ten dry matches don't make a storm 0")

# ---- fitting without the storm's own winter ----
g = np.random.default_rng(1)
n = 420
w = np.repeat(np.arange(2004, 2025), 20).astype(float)
era, s, x = w >= l.RECENT, g.uniform(12, 40, n), np.where(g.random(n) < .5, .7, 1.3)
y = np.where(era, 1.2, .9) * s * x
mult = x ** l.SHARES[:, None]
alone, new, chosen = l.fitted(y, (s, mult), w, era, l.SHARES)
check(set(chosen.values()) <= {.9, .95, 1.}, "a true look is taken nearly whole")
check(np.abs(new - y).mean() < .2 * np.abs(alone - y).mean(), "and closes most of the miss")
every, up = np.ones(n, bool), x > 1
r = l.reading(y, s, alone, new, w, era, up, ~up, every, 500)
check(r["word"] == "Tells more" and r["winters"] == 21 and r["ahead"] == 21 and abs(r["told"] - 1.3 / .7) < .1, "which reads Tells more, by the size put in, in every winter")
q = y.copy()
q[w == 2010] *= 50
a2, n2, _ = l.fitted(q, (s, mult), w, era, l.SHARES)
check(np.array_equal(a2[w == 2010], alone[w == 2010]) and np.array_equal(n2[w == 2010], new[w == 2010]), "a winter's own reports never reach its own numbers")
check(np.array_equal(a2[era], alone[era]), "the older winters' level never reaches the recent ones")
flat = l.fitted(1.31 * s, (s, np.where(np.arange(n) % 3 == 0, l.TIMES[:, None], 1.)), w, era, l.TIMES)
check(set(flat[2].values()) == {1.}, "a start that is low everywhere is no reason to change the northern storms")
third = np.arange(n) % 3 == 0
r = l.reading(1.31 * s, s, *flat[:2], w, era, ~third, third, third, 200)
check(r["word"] == "Not shown" and abs(r["told"] - 1) < 1e-9 and r["runs"] == third.sum(), "and nothing told reads Not shown")
check(l.reading(y, s, y + 1, y + .98, w, era, up, ~up, every, 200)["word"] == "Tells more, too little to use", "something told that brings the miss down by under 3% is too little to use")
check(l.reading(y, s, y + 1, y + 3, w, era, up, ~up, every, 200)["word"] == "Tells more, too little to use", "or that makes it bigger")
check(l.reading(y, s, y + 1, y, w, era, ~up, up, every, 200)["word"] == "Not shown", "the opposite of a lead is not a yes")
one = np.where((w == 2004) & up, 5 * s, np.where(up, .99, 1) * s)
check(l.reading(one, s, one + 1, one, w, era, up, ~up, every, 2000)["word"] == "Not shown", "one winter alone can't tell")

# ---- fields ----
z = {"p": np.full((5, len(l.past.WET), 5), 25.4), "t": np.full((5, len(l.past.AIR), 5), -10.), "u": np.full((5, len(l.past.AIR), 5), 3.), "v": np.full((5, len(l.past.AIR), 5), 4.)}
p, t, wind = l.fields(z)
check(p.shape == (5, 16) and np.allclose(p, 1) and np.allclose(t, -10) and np.allclose(wind, 5), "an inch each 6 hours, its temperature and wind")
check(abs(l.rebuilt(z, (10, -.5, .2)) - 16 * 16) < 1e-6, "water times the ratio, added over the four mornings")
keep = l.o.WINDOWS
try:
    l.recent(pathlib.Path("/nowhere"))
except (OSError, KeyError):
    pass
check(l.o.WINDOWS is keep, "section 41's windows are put back whatever happens")
print("look_on_our_start: all passed")
