"""research/westwrf.py (research/PLAN.md section 104) on invented pictures and numbers. python3 pipeline/test_westwrf.py"""
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import westwrf as w  # noqa: E402


def refuses(f, *a):
    try:
        f(*a)
    except (ValueError, w.Stop) as e:
        return str(e)
    raise AssertionError(f"{f.__name__} took it")


# ---------- the pull ----------
def site(answers):
    asked, waits, now = [], [], [1000.0]

    def get(url):
        asked.append(url)
        now[0] += 1
        return answers(url)

    def wait(s):
        waits.append(s)
        now[0] += s
    return asked, waits, dict(get=get, wait=wait, clock=lambda: now[0])


PNG = b"\x89PNG and more"
with tempfile.TemporaryDirectory() as t:
    urls = [f"https://x/{i}.png" for i in range(5)]
    asked, waits, web = site(lambda u: (404, b"", "") if u.endswith("2.png") else (200, PNG, "Tue, 1"))
    assert w.pull(urls, t, **web) == 5 and w.pull(urls, t, **web) == 5
    assert asked == urls, "each asked for once, a missing one too"
    assert all(abs(x - (w.GAP - 1)) < 1e-9 for x in waits[1:]) and w.GAP >= 8, "never closer than 8 seconds"
    assert (pathlib.Path(t) / "0.png").exists() and not (pathlib.Path(t) / "2.png").exists()
for code in (403, 429):
    with tempfile.TemporaryDirectory() as t:
        asked, _, web = site(lambda u, code=code: (code, b"", ""))
        refuses(lambda: w.pull(urls, t, **web))
        assert len(asked) == 1, "a no stops it at once"
with tempfile.TemporaryDirectory() as t:
    asked, _, web = site(lambda u: (500, b"", ""))
    refuses(lambda: w.pull(urls, t, **web))
    assert len(asked) == 3, "three failures in a row stop it"
with tempfile.TemporaryDirectory() as t:
    asked, _, web = site(lambda u: (200, PNG, ""))
    refuses(lambda: w.pull([f"https://x/{i}.png" for i in range(w.CAP + 5)], t, **web))
    assert len(asked) == w.CAP == 200


# ---------- the chart ----------
def chart(values, spacing=93.0, shift=0):
    """A picture with the frame, numbered ticks every `spacing` pixels and a line at `values` pixels above 0."""
    a = np.full((*w.SIZE, 3), 255)
    a[w.TOP - 1:w.ZERO + 1, 153] = 0
    a[w.ZERO, 153:862] = 0
    for i in range(6):
        y = round(w.ZERO - i * spacing)
        if y > w.TOP:
            a[y, 138:153] = 0
    x = np.arange(w.LEFT, w.LEFT + round(56 * w.STEP3) + 1)
    y = np.interp((x - w.LEFT) / w.STEP3, range(w.STEPS), values)
    for i, j in zip(x, y):
        if round(j) > 0:
            a[w.ZERO - round(j), i] = (0, 0, 255)
    return np.roll(a, shift, 1)


up = np.interp(range(57), [0, 10, 30, 56], [0, 0, 200, 390])
for shift in (0, -2):
    a = w.framed(chart(up, shift=shift))
    per = w.scale(a, 10)
    assert abs(per - 10 / 93) < 1e-3
    assert np.abs(np.array(w.line(a, per)) - up * per).max() < 2 * per, "read to about a pixel, two where it leaves the axis"
assert abs(w.scale(w.framed(chart(up)), 5) - 5 / 93) < 1e-3
holed = chart(up)
holed[w.TOP:w.ZERO, 500:540] = 255
assert "lost" in refuses(w.line, holed, per)
assert "falls" in refuses(w.line, chart(np.interp(range(57), [0, 20, 40, 56], [0, 200, 100, 300])), per)
bent = chart(up)
bent[w.ZERO - 130, 138:153] = 0
assert "evenly" in refuses(w.scale, bent, 10)
assert "frame" in refuses(w.framed, np.full((*w.SIZE, 3), 255))

a = np.full((*w.SIZE, 3), 255)
edges = np.linspace(1351, 849, 13).round().astype(int)                       # from the bottom: the most snow first
for i, c in enumerate(reversed(w.SHADES)):
    a[edges[i + 1]:edges[i], 150:865] = c
p = w.shares(a, 30)
assert np.allclose(p, np.arange(12, 0, -1) / 12, atol=.01), p
avg, mid = w.from_shares(p)
assert abs(mid - 12) < 1 and avg > mid + 3, "a long tail pulls the average over the median"

# ---------- the map ----------
m = np.full((1382, 1668, 3), 255)
size = (w.BAR_END - w.BAR_TOP) / len(w.MM)
colors = [(10 * i, 255 - 9 * i, 200) for i in range(len(w.MM))]
colors[13] = colors[14] = colors[12]                                          # 40 to 45, 45 to 50 and 50 to 60 drawn alike
for i, c in enumerate(colors):
    m[round(w.BAR_END - (i + 1) * size):round(w.BAR_END - i * size), 1500:1573] = c
bar = w.steps_of(m)
assert bar[0][1] == .55 and abs(bar[5][1] - 11) < 1e-9 and bar[12][1] == 50, bar[12]
assert w.pixel(41, -111.05) == (967, 645) and w.pixel(50, -125)[1] == 90, "the corner of Utah and Wyoming, seen at 967, 644"
x, y = w.pixel(40.59, -111.64)
m[y - 10:y + 11, x - 10:x + 11] = 229
assert w.spot(m, bar, 40.59, -111.64, 1) == 0, "bare land is 0"
m[y - 1:y + 2, x - 1:x + 2] = colors[5]
m[y, x] = 0
assert abs(w.spot(m, bar, 40.59, -111.64, 1) - 11) < 1e-9, "a border line's pixel is left out"
m[y - 1:y + 2, x - 1:x + 2] = (100, 107, 237)
real = [((86, 114, 243), 13.5), ((88, 88, 238), 17.5), ((90, 70, 235), 25.0)]
assert w.spot(m, real, 40.59, -111.64, 1) == 17.5, "the inside of a step, though its color is nearer the bar's step below"
m[y - 1:y + 2, x - 1:x + 2] = (103, 88, 234)
assert w.spot(m, real, 40.59, -111.64, 1) == 25, "and here nearer one that is two edges away"
m[y - 1:y + 2, x - 1:x + 2] = colors[5]
assert 0 < w.spot(m, bar, 40.59, -111.64, 3) < 11
m[y - 10:y + 11, x - 10:x + 11] = 0
refuses(w.spot, m, bar, 40.59, -111.64, 1)

# ---------- the numbers ----------
weeks = np.repeat([1, 2, 3], 4)
said, fell = np.ones(12), np.repeat([1.0, 2.0, 6.0], 4)
assert np.allclose(w.factors(said, fell, weeks)[[0, 4, 8]], [4, 3.5, 1.5]), "a week never sets its own factor"
g = w.gain(np.full(12, .8), np.ones(12), weeks)
assert np.allclose(g, .2)
one = np.ones(12)
one[weeks == 3] = .1
assert w.gain(one, np.ones(12), weeks)[1] < .01, "a gain from one week alone has a range that reaches 0"

no, lean, sure = (.0, -.2, .2), (.12, -.1, .3), (.12, .02, .3)
assert w.chart_word({3: (35, no, no, True), 5: (35, no, no, True)}) == "NOTHING SHOWN"
assert w.chart_word({3: (35, lean, no, True), 5: (35, no, no, True)}) == "A LEAD"
assert w.chart_word({3: (35, sure, no, True), 5: (35, no, no, True)}) == "WORTH FOLLOWING"
assert w.chart_word({3: (29, sure, sure, True), 5: (35, no, no, True)}) == "NOTHING SHOWN", "under 30 days"
assert w.chart_word({3: (35, no, sure, False), 5: (35, no, no, True)}) == "NOTHING SHOWN", "no better than mixing in NBM"
assert w.chart_word({3: (35, no, (.06, .01, .1), True), 5: (35, no, no, True)}) == "WORTH FOLLOWING"
assert w.chart_word({3: (35, (.06, .01, .1), no, True), 5: (35, no, no, True)}) == "NOTHING SHOWN"
assert [w.map_word(x) for x in ((.09, .05, .2), lean, sure)] == ["NOT SHOWN", "A LEAD", "SHARPER HELPS"]

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    (t / "data").mkdir()
    (t / "data/alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n2026-12-11,8,.5,6\n2026-12-12,,,\n")
    (t / "r.csv").write_text("# a note\n2026-12-12,alta,7,history,\n2026-12-13,alta,9,reported,\n2026-12-14,alta,5,estimated,\n2026-12-13,snowbird,3,reported,\n")
    f = {str(k): v for k, v in w.fell_at_alta(t, t / "r.csv").items()}
    assert f == {"2026-12-12": 8, "2026-12-13": 9}, "the stake's day is the next morning's report, and comes first"
    (t / "blend/asnow").mkdir(parents=True)
    head = "run_date,cycle_utc,site,lead_start_h,lead_end_h,period_h,valid_start,valid_end,asnow,units,grid_km\n"
    ends = "2026-12-01T18Z", "2026-12-02T00Z", "2026-12-02T06Z", "2026-12-02T12Z", "2026-12-02T18Z"
    (t / "blend/asnow/2026-27.csv").write_text(head + "".join(f"2026-12-01,06,CLN,0,0,6,x,{e},0.0254,m,1\n" for e in ends) + "2026-12-01,06,CLN,0,0,1,x,2026-12-02T12Z,9,m,1\n")
    n = w.nbm_days(t)
    assert {(a, str(b)): round(v, 2) for (a, b), v in n.items()} == {("2026-12-01", "2026-12-02"): 4}, "12z to 12z, whole days only"
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t) / "f.csv"
    t.write_text("# note\nissued,site,source,snow_ml,snow_from,snow_to\n2026-12-10,CLN,system,9,2026-12-12,2026-12-13\n2026-12-10,CLN,system,11,2026-12-12,2026-12-13\n"
                 "2026-12-10,CLN,nws,5,2026-12-12,2026-12-13\n2026-12-10,CLN,system,7,2026-12-12,2026-12-31\n2026-12-10,JHRV,system,7,2026-12-12,2026-12-13\n")
    D = w.dt.date
    got = w.our_calls(t, {"2026121000": {h: h / 10 for h in range(0, 169, 3)}}, {D(2026, 12, 12): 3, D(2026, 12, 13): 4}, D(2026, 12, 30))
    assert [(r[2], round(r[3], 6), r[4]) for r in got] == [(9, 4.8, 7)], "the day's first call, the same mornings, finished storms only"
print("ok")
