"""python3 pipeline/test_alta_chart_swap.py: research/alta_chart_swap.py on invented data. No network."""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import alta_chart_swap as cs  # noqa: E402
import app_radar as ar  # noqa: E402

DAY = dt.timedelta(1)
UP = {700: 100, 600: 1300, 500: 2600, 400: 4200}                                 # each level's meters above the stake
GROUND = cs.am.STAKE["CLN"] * .3048


def column(top, wind=10.):
    """A step of GFS weather: top is C at 700 mb, falling 6.5 C a km."""
    return {p: (GROUND + z, top - .0065 * (z - 100), wind + z / 500) for p, z in UP.items()}


def day(n, month=1, year=2027):
    return dt.date(year, month, n)


def row(d, u=6., n=6., h=6., water=.4, rep=6., warm=False, top=-12., group="this winter"):
    return {"group": group, "day": d, "run": "x", "leads": (5, 29), "m": {"U": u, "N": n, "H": h}, "hours": None if water is None else np.full(24, water / 24), "rep": rep, "warm": warm,
            "wx": None if top is None else cs.by_hour({s: column(top) for s in cs.steps(5, 29)}, 5, 29)}


def ks(fall=1., early=1.):
    days = {day(1, 11, 2026) + i * DAY: 1. for i in range(170)}
    a = cs.Short({d: fall for d in days}, days, 1., 0)
    return {"this winter": a, "section 20, fall 2026": a, "section 20, 2024": cs.Short({d: early for d in days}, days, 1., -1)}


def test_the_ratio_is_the_apps_own():
    """app_radar.snow on the same column of air gives the same inches, 0.94 and both clips included."""
    n = cs.ar.END + 24
    for top in (-28., -16., -9., -2.):
        got = {"time": [f"{dt.datetime(2027, 1, 1) + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(n)], "precipitation": np.full((31, n), 1.)}
        for p, (z, t, w) in column(top).items():
            got |= {f"temperature_{p}hPa": np.full((31, n), t), f"wind_speed_{p}hPa": np.full((31, n), w), f"geopotential_height_{p}hPa": np.full((31, n), z)}
        inches, water = ar.snow(got, dt.datetime(2027, 1, 1), "CLN", "American")
        ours, c = cs.by_hour({s: column(top) for s in cs.steps(5, 29)}, 5, 29)
        assert np.allclose(ours, (inches / water)[0, 5:29]) and np.allclose(c, top - .0065 * 300)


def test_an_hour_takes_the_line_between_steps_at_its_middle():
    assert list(cs.steps(5, 29)) == list(range(3, 31, 3)) and list(cs.steps(6, 30)) == list(range(6, 31, 3))
    run = {s: column(-20. + s / 3) for s in cs.steps(5, 29)}
    ours, _ = cs.by_hour(run, 5, 29)
    ends = [cs.by_hour({s: column(-20. + k / 3) for s in cs.steps(5, 29)}, 5, 29)[0][0] for k in (3, 6)]
    assert len(ours) == 24 and abs(ours[0] - (ends[0] + (ends[1] - ends[0]) * 2.5 / 3)) < 1e-9
    del run[12][500]
    assert cs.by_hour(run, 5, 29) is None and cs.by_hour(None, 5, 29) is None


def test_the_swap_a_warm_window_and_a_gap():
    r = row(day(5))
    assert abs(cs.swapped(r, 1.5) - 1.5 * .4 * r["wx"][0][0]) < 1e-9
    assert cs.swapped(row(day(5), u=3.9, warm=True), 1.5) == 3.9
    assert cs.swapped(row(day(5), water=None), 1.) is None and cs.swapped(row(day(5), top=None, warm=True), 1.) is None
    late = row(day(5))
    late["hours"] = np.zeros(24)
    late["hours"][-1], late["wx"] = .4, (np.arange(24.), late["wx"][1])
    assert abs(cs.swapped(late, 1.) - .4 * 23) < 1e-9                            # the hour's own ratio, not the window's


def test_k_leaves_out_the_storms_days_and_one_either_side():
    days = [day(1) + i * DAY for i in range(20)]
    said = dict.fromkeys(days, 1.)
    for last, gone in ((0, range(day(8).toordinal(), day(13).toordinal() + 1)), (-1, range(day(8).toordinal(), day(12).toordinal() + 1))):
        for d in days:
            k = cs.Short({x: float(x == d) for x in days}, said, 2., last)
            assert abs(k.k() - .1) < 1e-9 and (k.k((day(10), day(12))) == 0) == (d.toordinal() in gone), (last, d)


def test_storms_are_drawn_before_anything_is_dropped_and_never_across_groups():
    rows = [row(day(1), rep=None), row(day(2)), row(day(3), n=None), row(day(4)), row(day(5), u=1., n=1., h=1., water=.01), row(day(6), u=1., n=2.9, h=0., water=.4), row(day(8), rep=None),
            row(day(9), group="section 20, 2024"), row(day(10))]
    got = cs.storms(rows, ks())
    assert {k: (last, [r["day"].day for r in xs]) for k, (last, xs) in got.items()} == {
        ("this winter", day(1)): (day(4), [2, 4]), ("this winter", day(6)): (day(6), [6]), ("this winter", day(8)): (day(8), []),
        ("this winter", day(10)): (day(10), [10]), ("section 20, 2024", day(9)): (day(9), [9])}      # the 6th is in by the swap alone
    assert rows[0]["lost"] == ["no report that counts"] and rows[2]["lost"] == ["no NBM"]


def test_a_storms_score_is_its_mornings_mean_miss():
    rows = [row(day(1), rep=7.), row(day(2), rep=9.), row(day(3), u=2., warm=True, rep=5.)]
    s, = cs.scores(cs.storms(rows, ks(1.5)), ks(1.5))
    new = 1.5 * .4 * rows[0]["wx"][0][0]
    assert abs(s["as_is"] - (1 + 3 + abs(14 / 3 - 5)) / 3) < 1e-9 and abs(s["k"] - 1.5) < 1e-9
    assert abs(s["swap"] - (abs((new + 12) / 3 - 7) + abs((new + 12) / 3 - 9) + abs(14 / 3 - 5)) / 3) < 1e-9
    assert abs(s["chart_swap"] - (abs(new - 7) + abs(new - 9) + 3) / 3) < 1e-9
    assert abs(cs.scores(cs.storms(rows, ks(1.5)), ks(1.5), flat=True)[0]["chart_swap"] - (abs(new / 1.5 - 7) + abs(new / 1.5 - 9) + 3) / 3) < 1e-9


def test_fetch_keeps_nothing_of_a_run_the_network_lost():
    """Weather for the mornings that need it, each run once; a step NOAA lacks is not asked for again, a lost run is."""
    import argparse
    from unittest import mock
    w, asked = pathlib.Path(tempfile.mkdtemp()), []
    rows = [row(day(1)) | {"run": "2027010106"}, row(day(2), u=.1, n=.1, h=.1, water=.01) | {"run": "2027010206"}, row(day(3), u=.1, n=.1, h=.1) | {"run": "2027010306"}, row(day(4)) | {"run": "2027010406"}]

    class Pool:
        __enter__, __exit__, map = lambda s: s, lambda *_: None, lambda s, f, xs: map(f, xs)

    def read(run):
        asked.append(run.day)
        return None if run.day == 1 and len(asked) < 4 else ([[f"{run:%Y%m%d%H}", 3, 700, 1, 2, 3, 4]], ["6: gone"] if run.day == 3 else [])
    with mock.patch.multiple(cs, this_winter=lambda *_: rows, section_20=lambda *_: [], read_run=read), mock.patch.object(cs.cf, "ProcessPoolExecutor", Pool), contextlib.redirect_stdout(io.StringIO()):
        first, second = (cs.fetch(argparse.Namespace(runs=w, rd=w, work=w), day(5)) for _ in range(2))
    assert asked == [1, 3, 4, 1] and "1 runs lost" in first and second is None
    got = cs.load_weather(w)
    assert set(got) == {"2027010106", "2027010306", "2027010406"} and set(got["2027010306"]) == {3}

    http = lambda code: cs.urllib.error.HTTPError("x", code, "", {}, None)       # noqa: E731
    for fault, want in ((cs.http.client.IncompleteRead(b""), ConnectionError), (http(403), ConnectionError), (http(404), cs.urllib.error.HTTPError)):
        with mock.patch.object(cs.urllib.request, "urlopen", side_effect=fault):
            try:
                cs.opened("x")
                raise AssertionError("passed for whole")
            except (ConnectionError, OSError) as e:
                assert type(e) is want, (fault, e)


def test_the_reading():
    up = [.5, .6, .4, .7] * 5
    assert cs.reading(up, up[:8])[:2] == ("BETTER", "the swap is proposed to Aybars")
    assert cs.reading(up, [-.1, -.2])[:2] == ("BETTER", "closed: the chart stays as drawn") == cs.reading(up, [])[:2]
    assert cs.reading([-x for x in up], [1.])[:2] == ("WORSE", "closed: the chart stays as drawn")
    assert cs.reading([1., -1.] * 10, [1.])[:2] == ("NOT SHOWN", "closed: the chart stays as drawn")


def test_when_it_may_be_read():
    whole, late = [row(day(3, 3)) | {"in": True}], [row(day(9, 3), rep=None) | {"in": True}]
    soon = lambda *x, k_to=dt.date(2027, 6, 1), fetched=("x",): cs.too_soon(*x, k_to, fetched)  # noqa: E731
    assert "never fetched" in soon(day(9, 3), day(10, 3), whole, 18, fetched=()) and "K's days end" in soon(day(9, 3), day(10, 3), whole, 18, k_to=day(5, 3)) and not soon(day(9, 3), day(10, 3), whole, 18, k_to=day(6, 3))
    assert not soon(day(9, 3), day(10, 3), whole, 18)
    assert "17 of" in soon(day(9, 3), day(10, 3), whole, 17) and "has not been" in soon(day(9, 3), day(9, 3), whole, 18)
    assert "2027-03-09" in soon(day(9, 3), day(11, 3), late, 18) and not soon(day(9, 3), day(12, 3), late, 18)
    for bad in (day(20, 3), day(9, 5), day(9, 12, 2026)):
        assert "--through" in soon(bad, day(1, 6), whole, 40)
    assert soon(cs.LAST, day(29, 4), whole, 3) and not soon(cs.LAST, day(30, 4), whole, 3)


# ---------------------------------------------------------------- the whole read, from files
def world(truth):
    """An invented winter to Apr 9 with a storm every fifth morning, and early 2024 the same: truth(water, as the average has it, the swap's) is what Alta reports."""
    w = pathlib.Path(tempfile.mkdtemp())
    for d in ("main/live", "main/pipeline", "runs/rrfs", "runs/shortrange", "rd/rrfs_snow", "work/snotel"):
        (w / d).mkdir(parents=True)
    (w / "main/pipeline/obs.json").write_text((ROOT / "pipeline/obs.json").read_text(encoding="utf-8"))
    rng, reports, private, short, rrfs, log, gfs, points, values = np.random.default_rng(5), ["morning,resort,snow_24h,kind,window"], [], ["run_utc,model,site,point,lead_start_h,lead_end_h,inches"], \
        ["run_utc,site,part,member,var,lead_h,value_in,status,point_lat,point_lon,point_km"], ["run_utc,site,part,status,detail"], [",".join(cs.COLS)], ["model,run_utc,site,start_h,end_h,var,inches"], cs.rs.Values()

    def morning(d, wet, live):
        run, top = f"{d - DAY:%Y%m%d}06", rng.uniform(-18, -8)
        water, snow = (rng.uniform(.4, .8), 0) if wet else (0., 0.)
        snow = water * 16.3 if wet else 0.
        ratio = float(cs.by_hour({s: column(top) for s in cs.steps(5, 29)}, 5, 29)[0][0])
        gfs.extend(f"{run},{s},{p},{z},{t + 273.15},{x},0" for s in cs.steps(5, 29) for p, (z, t, x) in column(top).items())
        others = snow * rng.uniform(.7, 1.1)
        rep = round(truth((snow + 2 * others) / 3, (1.5 * water * ratio + 2 * others) / 3) + rng.normal(0, .2), 1) if wet else 0
        if live:
            log.append(f"{run},CLN,B,verified,x")
            rrfs.extend(f"{run},CLN,B,mean,{v},{h},{x * min(max(h - 5, 0), 24) / 24:.5f},verified,1,1,1" for v, x in (("apcp", water), ("snow_utah", snow)) for h in range(31))
            rrfs.extend(f"{run},CLN,A,{m},apcp,{h},{x:.5f},ok,1,1,1" for m in cs.rs.FALL_MEMBERS for h, x in ((2, 0), (26, water)))
            short.extend([*(f"{run},nbm,CLN,resort,{h - 1},{h},{others / 24:.6f}" for h in range(6, 30)), f"{run},hrrr,CLN,resort,0,5,0", f"{run},hrrr,CLN,resort,0,29,{others:.6f}"])
            reports.append(f"{d},alta,{max(rep, 0)},reported,report")
        else:
            points.extend(f"rrfs,{run},CLN,0,{h},apcp,{x}" for h, x in ((5, 0), (29, water)))
            for model, member, var, x in (("rrfs", "control", "apcp", water), ("rrfs", "control", "asnow", water * 12), ("hrrr", "hrrr", "asnow", others)):
                values.total[model, member, run, "CLN", var] = {5: 0., 29: x}
            values.nbm[run, "CLN"] = {(h - 1, h): others / 24 for h in range(6, 30)}
            private.append((d, max(rep, 0)))
        return water

    total, snowbird = 0., ["mst,PREC,TOBS", "2026-11-01 00:00,0,0"]
    for i in range((dt.date(2027, 4, 9) - dt.date(2026, 11, 2)).days + 1):      # Snowbird's gauge catches 1.25 of RRFS, the stake 1.2 of the gauge: K 1.5
        d = dt.date(2026, 11, 2) + i * DAY
        if d >= cs.FIRST:
            total += 1.25 * morning(d, not i % 5, True)
        snowbird.append(f"{d} 00:00,{total:.5f},0")
    stake = ["start,snow,water"]
    for d in (dt.date(2024, 1, 10) + i * DAY for i in range(30)):
        stake.append(f"{d - DAY} 04,0,{1.5 * morning(d, d.day % 4 == 0, False):.5f}")
    for y in range(2004, 2024):                                                  # 2023-24's own boards are too few to move the 20 winters
        (w / f"work/snotel/{y}.csv").write_text(f"mst,PREC,TOBS\n{y}-11-01 00:00,0,0\n{y + 1}-05-01 00:00,1000,0\n")
        stake.append(f"{y}-11-01 04,0,1200")
    (w / "work/snotel/2026.csv").write_text("\n".join(snowbird) + "\n")
    for name, lines in (("main/live/reported.csv", reports), ("runs/rrfs/20261215.csv", rrfs), ("runs/rrfs/20261215-log.csv", log), ("runs/shortrange/20261215.csv", short), ("work/gfs.csv", gfs),
                        ("rd/rrfs_snow/points.csv", points), ("b1.csv", stake), ("b2.csv", ["start,snow,water"])):
        (w / name).write_text("\n".join(lines) + "\n")
    for n in (1, 2):
        with open(w / f"p{n}.csv", "w", newline="") as f:
            csv.writer(f).writerows([["date", "resort", "snow", "status"], *([d, cs.rs.replay.RESORT_NAME["CLN"], x, "observed"] for d, x in private if n == 1)])
    return w, values


def run(w, values, *args, today=dt.date(2027, 4, 10)):
    out, was, read = io.StringIO(), cs.rs.load, cs.rs.replay.read_resort
    cs.rs.load = lambda *_: values
    cs.rs.replay.read_resort = lambda paths: read(paths, {"date": "date", "resort": "resort", "snow": "snow", "status": "status"}, {"observed"})
    try:
        with contextlib.redirect_stdout(out):
            cs.main([args[0], *(str(w / x) for x in ("main", "runs", "rd", "work", "p1.csv", "p2.csv", "b1.csv", "b2.csv")), *args[1:]], today)
        return out.getvalue()
    except SystemExit as e:
        return out.getvalue() + f"EXIT {e}"
    finally:
        cs.rs.load, cs.rs.replay.read_resort = was, read


def test_the_whole_read_both_ways():
    ask = ("read", "--through", "2027-04-09", "--reviewed")
    seen = {}
    for name, truth in (("swap", lambda now, new: new), ("as it is", lambda now, new: now), ("between", lambda now, new: (now + new) / 2)):
        w, values = world(truth)
        got = run(w, values, *ask)
        seen[name] = got
        assert "this winter: 23 mornings in, 23 storms; 23 mornings in 23 storms can be scored" in got, got
        assert "K: this winter's, all days, 1.50 (1.50 to 1.50 with each storm's own days left out); early 2024's 1.50." in got, got
        counts = run(w, values, "counts", "--through", "2027-04-09")
        assert got.startswith(counts) and "Gain" not in counts and "reading" not in counts
    assert "The reading: BETTER." in seen["swap"] and "proposed to Aybars" in seen["swap"], seen["swap"]
    assert "The reading: WORSE." in seen["as it is"] and "closed" in seen["as it is"], seen["as it is"]
    # amounts never reach the counts: every report changed, the same page
    f = w / "main/live/reported.csv"
    f.write_text("\n".join(x.replace(",reported,", "7,reported,") for x in f.read_text().splitlines()) + "\n")
    assert run(w, values, "counts", "--through", "2027-04-09") == counts
    # refused: without the flag, too early, off the rules' dates, and with a report still to come; and no figure is printed
    f.write_text("\n".join(x for x in f.read_text().splitlines() if not x.startswith("2027-04-06")) + "\n")
    for args, today, why in ((ask[:3], dt.date(2027, 4, 12), "--reviewed"), (("read", "--through", "2027-04-10", "--reviewed"), dt.date(2027, 4, 12), "9th"),
                             (("read", "--through", "2027-01-09", "--reviewed"), dt.date(2027, 1, 12), "18 needed"), (ask, dt.date(2027, 4, 11), "2027-04-06")):
        got = run(w, values, *args, today=today)
        assert "EXIT refused" in got and why in got and "The reading" not in got, got
    assert "The reading" in run(w, values, *ask, today=dt.date(2027, 4, 12))
    # a chart that isn't verified, and weather that isn't there, drop the morning and not the storm count's other mornings
    f = w / "runs/rrfs/20261215-log.csv"
    f.write_text(f.read_text().replace("2026122106,CLN,B,verified", "2026122106,CLN,B,unverified"))
    f = w / "work/gfs.csv"
    f_was = f.read_text()
    f.write_text("\n".join(x for x in f_was.splitlines() if not x.startswith("2026122606")) + "\n")
    got = run(w, values, *ask, today=dt.date(2027, 4, 12))
    assert "never fetched for 1 runs" in got and "The reading" not in got, got     # a run never asked for stops the read; a step NOAA lacks drops its morning
    f.write_text(f_was)
    f.write_text("\n".join(x for x in f.read_text().splitlines() if not x.startswith("2026122606,12,")) + "\n")
    got = run(w, values, "counts", "--through", "2027-04-09")
    assert "lost: " in got and "no Utah chart 1" in got and "no swap 1" in got and "no weather for 1 mornings" in got, got


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
