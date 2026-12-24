#!/usr/bin/env python3
"""Checks for research/rrfs_snow.py (research/PLAN.md §20) on invented forecasts and reports. No network, no real value.
Run from anywhere: python3 pipeline/test_rrfs_snow.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import rrfs_snow as rs  # noqa: E402

DAY = dt.timedelta(1)
J, F = dt.date(2024, 1, 15), dt.date(2026, 11, 10)
RUN = "{:%Y%m%d%H}".format


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------------------------------------------------------------- windows
def w(site, day, ahead):
    run, a, b = rs.window(site, day, ahead)
    return f"{run:%m-%d %H}z {a}-{b}"


check([w("CO070", F, 1), w("CO070", F, 2)] == ["11-09 12z 0-24", "11-08 12z 24-48"], "a 12Z report: 0 to 24 of the 12z run at S, 24 to 48 of the one before")
check([w("CLN", F, 1), w("CLN", F, 2)] == ["11-09 06z 5-29", "11-08 12z 23-47"], "Alta's 11Z report: 5 to 29 of the 06z run, 23 to 47 of the 12z run")
clocks = {"CLN": "04:00 MST"}
for _, s, d, n in rs.site_mornings():
    run, a, b = rs.window(s, d, n)
    if [t.replace(tzinfo=None) for t in rs.sf.report_window(d, clocks.get(s, "05:00"))[:2]] != [run + a * rs.HOUR, run + b * rs.HOUR]:
        check(False, f"{s} {d} day {n}: the window is not the report's 24 h")
check(True,
      "every window ends at the resort's own clock on the report morning and is 24 h long")
first = rs.PERIODS["2024"][0]
check([rs.window("CO070", first, 2), rs.window("CLN", first, 1), rs.window("CLN", first, 2)] == [None] * 3 and rs.window("CO070", first, 1)
      and rs.window("CLN", first + DAY, 2), "Jan 9 2024 has no day 2, and no day 1 at Alta")
hourly = [(h - 1, h) for h in range(1, 60)]
check(rs.nbm_periods("CO070", J, 2) == rs.nbm_periods("CO070", F, 2) == hourly[24:36] + [(36, 42), (42, 48)],
      "NBM day 2 at a 12Z report: 1 h records to hour 36, then two 6 h totals, in both periods")
check(rs.nbm_periods("CLN", J, 2) is None and rs.nbm_periods("CLN", F, 2) == hourly[23:47], "Alta's NBM day 2: none in 2024, 1 h records this fall")
check(rs.nbm_periods("CO070", J, 1) == hourly[:24] and rs.nbm_periods("CLN", J, 1) == hourly[5:29], "NBM day 1 is 1 h records at both clocks")


# ---------------------------------------------------------------- members
def forecast(site, day, ahead, water=0.3, snow=4.5, nbm=2.4, hrrr=3.6, spread=(1,) * 6, v=None):
    """Values holding one window. 7" of snow and 1" of water fall before it, so a run total read as a window shows."""
    v = v or rs.Values()
    run, a, b = rs.window(site, day, ahead)
    period = "2024" if day.year == 2024 else "fall 2026"
    for k, m in zip(spread, ("control",) if period == "2024" else rs.FALL_MEMBERS):
        for var, early, x in (("apcp", 1, water), ("asnow", 7, snow)):
            v.total["rrfs", m, RUN(run), site, var].update({a: early if a else 0, b: (early if a else 0) + k * x})
    v.total["hrrr", "hrrr", RUN(run), site, "asnow"].update({a: 7 if a else 0, b: (7 if a else 0) + hrrr})
    hours = rs.nbm_periods(site, day, ahead) or []
    v.nbm[RUN(run), site].update({p: nbm * (p[1] - p[0]) / 24 for p in hours})
    return v, (period, site, day, ahead)


def got(*a, **k):
    v, key = forecast(*a, **k)
    m, warm = rs.members(v, *key)
    return {x: None if y is None else round(y, 6) for x, y in m.items()}, warm


for site, day, ahead in (("CO070", F, 1), ("CO070", F, 2), ("CLN", F, 1), ("CLN", F, 2), ("CO070", J, 1), ("CO070", J, 2), ("CLN", J, 1)):
    m, warm = got(site, day, ahead)
    check(m == {"U": round(0.3 * rs.RATIO[site], 6), "R": 4.5, "C": m["U"], "D": 4.5, "N": 2.4, "H": 3.6} and not warm,
          f"{site} {day.year} day {ahead}: U is water times the hill's ratio, R, N and H their own snow, all over the window alone")
check(rs.RATIO == {"CLN": 16.3, "JHRV": 14.0, "STORM": 16.2, "SCEC2": 15.0, "CO070": 14.3}, "the five ratios are §20's")
m, _ = got("CLN", J, 2)
check(m["N"] is None and m["U"] and m["H"], "Alta's 2024 day 2 has no N and keeps U and H")
m, _ = got("CO070", F, 1, spread=(4, 1, 1, 1, 1, 1))
check(abs(m["U"] - 0.45 * 14.3) < 1e-6 and abs(m["R"] - 6.75) < 1e-6 and abs(m["C"] - 1.2 * 14.3) < 1e-6 and m["D"] == 18,
      "the fall's U and R are six-run means; the control alone is kept beside")

check(got("CO070", F, 1, water=0.5, snow=5.4)[0]["U"] == 5.4 and got("CO070", F, 1, water=0.5, snow=5.4)[1], "snow under 11 times the water: U is RRFS's own snow")
check(not got("CO070", F, 1, water=0.5, snow=5.5)[1] and got("CO070", F, 1, water=0.5, snow=5.5)[0]["U"] == 7.15, "exactly 11 times is not warm")
check(got("CO070", F, 1, water=0.1, snow=1.1)[1] is False and got("CO070", F, 1, water=0, snow=0)[1] is False, "exactly 11 with inexact decimals, and a dry window, are not warm")
v, key = forecast("CO070", F, 1, water=0.5, snow=6)
run = RUN(rs.window("CO070", F, 1)[0])
for i, s in enumerate((0.5, 6, 6, 6, 6, 6)):                       # one member far under 11 to 1, the mean just over
    v.total["rrfs", rs.FALL_MEMBERS[i], run, "CO070", "asnow"][24] = s + 0.95
check(rs.members(v, *key)[1] is False, "warm is read on the six-run means, never run by run")


# ---------------------------------------------------------------- a missing hour, a missing report
def rows_of(v, rep, only):
    """build()'s rows for the site-mornings in `only`."""
    return [r for r in rs.build(v, rep) if (r["site"], r["day"], r["ahead"]) in only]


def lost(edit, rep=None):
    v, _ = forecast("CO070", F, 1)
    edit(v)
    r = rows_of(v, {("CO070", F): 3.0} if rep is None else rep, {("CO070", F, 1)})
    return [(x["selected"], x["lost"]) for g in rs.GROUPS for x in rs.choose(r, g)]


check(lost(lambda v: None) == [(True, []), (True, [])], "a whole morning is a row in every pair")
gone = lambda model, member, var: lambda v: v.total[model, member, run, "CO070", var].pop(24)  # noqa: E731
check(lost(gone("rrfs", "m003", "apcp")) == [(False, ["no U"]), (False, ["no U"])], "one fall member's missing water hour drops the row for every member")
check(lost(gone("rrfs", "m003", "asnow")) == [(False, ["no U"]), (False, ["no U", "no R"])], "a missing snow hour does too: the warm line can't be read")
check(lost(gone("hrrr", "hrrr", "asnow")) == [(False, ["no H"]), (True, [])], "a missing HRRR hour drops pairs 1 and 2, not pair 3")
check(lost(lambda v: v.nbm[run, "CO070"].pop((11, 12))) == [(False, ["no N"]), (True, [])], "one missing NBM hour drops pairs 1 and 2, never read as zero")
check(lost(lambda v: v.total["hrrr", "hrrr", run, "CO070", "asnow"].update({24: -0.1}))[0] == (False, ["no H"]), "a run total that falls is a missing hour")
check(lost(lambda v: None, {("CO070", F): None}) == [(False, ["no resort number (estimated or blank)"])] * 2, "an estimated report drops the row everywhere")
check(lost(lambda v: None, {("CO070", F - DAY): 9.0, ("CO070", F + DAY): 9.0}) == [(False, ["morning not in the report file"])] * 2,
      "a report on the day before or after is not this morning's")
v, _ = forecast("CO070", F, 1, nbm=3, hrrr=0, water=0, snow=0)
check([x["selected"] for g in rs.GROUPS for x in rs.choose(rows_of(v, {("CO070", F): 0.0}, {("CO070", F, 1)}), g)] == [True, False],
      'NBM at exactly 3" makes a row of pairs 1 and 2, and none of pair 3')


# ---------------------------------------------------------------- votes, storms, readings
def row(day, site="CO070", rep=4.0, U=4.0, N=9.0, H=0.0, R=9.0, warm=False, ahead=1):
    return {"period": next(p for p, (a, b) in rs.PERIODS.items() if a <= day <= b), "site": site, "region": rs.sf.SLICE_REGION[site],
            "day": day, "ahead": ahead, "main": {"U": U, "N": N, "H": H, "R": R, "C": U, "D": R}, "warm": warm, "rep": rep, "filed": True}


def votes(rows, group="UNH", pair=("U", "N"), **k):
    p = rs.figures(rs.choose(rows, group), group, (pair,), **k)[pair]
    return p["votes"], p["storms"], p["n"]


WIN, LOSE = {}, {"U": 9.0, "N": 4.0, "R": 4.0}
check(votes([row(F), row(F + DAY, U=6.5, N=1.5), row(F + 2 * DAY)]) == ((1, 0), 1, 3), "a storm of win, tie, win is one vote")
check(votes([row(F), row(F + DAY, **LOSE)]) == ((0, 0), 1, 2), "an even split is no vote")
check(votes([row(F), row(F + DAY, N=None), row(F + 2 * DAY)])[1:] == (1, 2) and votes([row(F), row(F + DAY, rep=None), row(F + 2 * DAY)])[1:] == (1, 2),
      "a morning that can't be used still joins the storm on either side of it")
check(votes([row(F), row(F, "JHRV"), row(F, "CLN")])[1] == 3 and votes([row(F), row(F, "JHRV"), row(F, "CLN")], joined=True)[1] == 1,
      "three regions are three storms, and one with the regions joined")
check(votes([row(F, N=0.5, H=8.0, U=0.5, R=0.5)])[2] == 1 and votes([row(F, N=8.0, U=0.5, R=0.5)], "UR", ("U", "R"))[2] == 0, "pair 3's mornings and storms come from U and R alone")
check(votes([row(F, U=5.0, R=5.0, warm=True)], "UR", ("U", "R")) == ((0, 0), 1, 1), "a warm row ties in pair 3")
old = rs.PERIODS
rs.PERIODS = {"2024": (F - DAY, F - DAY), "fall 2026": (F, F)}
check(all(votes([row(F - DAY), row(F)], joined=j)[1] == 2 for j in (False, True)), "no storm spans the two periods, even on adjacent mornings")
rs.PERIODS = old
SPOTS = [d + 2 * i * DAY for d, n in ((dt.date(2024, 1, 9), 15), (dt.date(2026, 11, 2), 20)) for i in range(n)]


def season(for_u, against, old_for=0, old_against=0, site="CO070", **k):
    """Single-morning storms: the fall's votes for and against U, then 2024's."""
    out = [row(d, site, **(WIN if i < for_u else LOSE), **k) for i, d in enumerate(SPOTS[15:15 + for_u + against])]
    return out + [row(d, site, **(WIN if i < old_for else LOSE), **k) for i, d in enumerate(SPOTS[:old_for + old_against])]


def read(rows, pair=("U", "N"), group="UNH"):
    xs = rs.choose(rows, group)
    return rs.lean(pair, rs.figures(xs, group, (pair,)), rs.figures(xs, group, (pair,), joined=True),
                   [rs.figures(xs, group, (pair,), lambda r, p=p: r["period"] == p) for p in rs.PERIODS])


check([read(season(*x)) for x in ((16, 4), (15, 5), (4, 16), (15, 4))] == ["U", "not shown", "N", "too few storms"], "16 of 20 leans, 15 does not, 19 votes are too few")
check([read(season(*x)) for x in ((13, 2, 6, 4), (15, 1, 4, 5), (15, 1, 4, 4))] == ["U", "not shown", "U"],
      "19 of 25 leans; a period on the other side stops it, a level one does not")
for against, joined, want in ((4, (7, 4), "U"), (7, (7, 7), "not shown"), (8, (7, 8), "not shown")):
    xs = [row(d, s) for s in ("CO070", "JHRV", "CLN") for d in SPOTS[15:22]] + [row(d, **LOSE) for d in SPOTS[22:22 + against]]
    check((votes(xs)[0], votes(xs, joined=True)[0], read(xs)) == ((21, against), joined, want), f"21 to {against}, joined {joined[0]} to {joined[1]}: {want}")

for pair, ahead, side, words in (
        (("UN", "N"), 1, "N", "does not quote the Utah chart's inches"), (("U", "N"), 1, "N", "does not quote the Utah chart's inches"),
        (("UN", "N"), 1, "UN", "still no weight"), (("U", "R"), 1, "U", "uses Utah's ratio, with the same fall-back"),
        (("U", "R"), 1, "R", "uses RRFS's own snow"), (("U", "R"), 1, "too few storms", "stays as it is"), (("U", "R"), 1, "not shown", "stays as it is"),
        (("U", "N"), 1, "U", "It changes nothing"), (("UN", "N"), 1, "not shown", 'not "no use" and not "as good"'), (("U", "R"), 2, "U", "Day 2 changes nothing alone"),
        (("UN", "N"), 2, "N", "Day 2 changes nothing alone"), (("UN", "N"), 1, "too few storms", "under 20 votes")):
    said = rs.outcome(pair, ahead, side)
    check(words in said and ("Proposal" in said) == (ahead == 1 and (side in ("N", "R") or (pair, side) == (("U", "R"), "U"))),
          f"day {ahead}, {' against '.join(pair)}, {side}: {words}")


# ---------------------------------------------------------------- the pages, end to end on invented files
def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        csv.writer(fh).writerows([header, *rows])


def world(t, amount):
    """Invented stores and reports: every window of both periods snows; `amount` gives each reported number."""
    cell = "point,lat,lon,elev_m,dj,di,cell_j,cell_i,cell_lat,cell_lon,km,model_hgt_m".split(",")
    at = {s: (40 + i, -110 + i) for i, s in enumerate(rs.RATIO)}
    for f in ("rrfs_det/points-retro-2024.csv", "hrrr/points-2023-24.csv"):
        write(t / "rd" / f, cell, [(c, *at[s], 3000, 0, 0, 1, 1, *at[s], 1, "") for s, c in rs.ARCHIVE.items()])
        (t / "rd" / f).write_text("# cells grid=[3, 3, 0, 0]\n" + (t / "rd" / f).read_text())
    v = rs.Values()
    for period, site, day, ahead in rs.site_mornings():
        forecast(site, day, ahead, v=v)
    fall, log, retro, hrrr, plume, resort, data = [], set(), {}, {}, [], [], []
    for (model, member, run, site, var), hours in v.total.items():
        for h, x in hours.items():
            if h and run[:4] == "2026":
                fall.append((run, rs.SAVED[site], "A" if model == "rrfs" else "H", member, var, h, x, *at[site], 1))
                log.add((run, "*", "A", "members", "n=5: m001 m002 m003 m004 m005"))
            elif h:
                (retro if model == "rrfs" else hrrr).setdefault((run, rs.ARCHIVE[site], h), {})[var] = x * 25.4
    for (run, site), hours in v.nbm.items():
        for (a, b), x in hours.items():
            day = f"{run[:4]}-{run[4:6]}-{run[6:8]}"
            if run[:4] == "2024" and b <= 24 and run[8:] == "12":
                resort.append((day, "12", rs.ARCHIVE[site], a, b, x * 0.0254))
            elif run[:4] == "2024" and run[8:] == "06":
                plume.append((day, "06", "CLN", a, b, x * 0.0254))
            else:
                data.append(("nbm", run, site, a, b, "asnow", x))
    write(t / "save/rrfs/a.csv", "run_utc,site,part,member,var,lead_h,value_in,point_lat,point_lon,point_km".split(","), fall)
    write(t / "save/rrfs/a-log.csv", "run_utc,site,part,status,detail".split(","), log)
    for f, d in (("rrfs_det/retro-2024.csv", retro), ("hrrr/2023-24.csv", hrrr)):
        write(t / "rd" / f, "run_utc,point,lead_h,apcp_mm,asnow_mm".split(","), [(*k, x.get("apcp", ""), x["asnow"]) for k, x in d.items()])
    head = "run_date,cycle_utc,site,lead_start_h,lead_end_h,asnow".split(",")
    write(t / "rd/blend/asnow1h/12z/2023-24.csv", head, resort)
    write(t / "rd/blend/asnow/2023-24.csv", head, plume)
    write(t / "data/points.csv", "model,run_utc,site,start_h,end_h,var,inches".split(","), data)
    name = rs.replay.RESORT_NAME
    for f, sites in (("resort_daily_snow.csv", ("STORM", "SCEC2", "CO070")), ("resort_daily_snow_wy_ut.csv", ("CLN", "JHRV"))):
        write(t / f, ["resort", "date", "snow_in", "estimated"], sorted({(name[s], d, amount(d), "yes" if d == J else "no")
                                                                         for _, s, d, _ in rs.site_mornings() if s in sites}))
    return [str(t / x) for x in ("save", "rd", "data", "resort_daily_snow.csv", "resort_daily_snow_wy_ut.csv")]


def run_it(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = rs.main(list(argv))
    return code, out.getvalue()


pages = []
for amount in (lambda d: 4, lambda d: 1 + d.day % 17):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        files = world(t, amount)
        pages.append(run_it("counts", *files)[1])
        if len(pages) == 1:
            check(not rs.wanted(rs.load(*(pathlib.Path(f) for f in files[:3]))), "with every window stored, nothing is asked for")
            check(all(x is True or x is None for x in rs.reports(files[3:], False).values()), "the counts step drops every amount on loading")
            page = run_it("read", *files, "--reviewed")[1]
            try:
                run_it("read", *files)
                check(False, "read ran without the flag")
            except SystemExit as e:
                check("refused" in str(e), "the reading refuses without --reviewed")

            # the download, with a reader that never touches the network
            (t / "data/points.csv").unlink()
            asked = rs.wanted(rs.load(*(pathlib.Path(f) for f in files[:3])))
            check({m for m, _ in asked} == {"nbm"} and (36, 42) in asked["nbm", dt.datetime(2024, 1, 20, 12)]
                  and (46, 47) in asked["nbm", dt.datetime(2026, 11, 20, 12)], "only what is not stored is asked for: NBM day 2 of 2024 and this fall")
            calls = []

            def reader(client, grid, model, run, periods):
                calls.append(run)
                if run.day == 20 and len(calls) < 100:
                    raise RuntimeError("cut off")
                return [(s, a, b, "asnow", 0.1) for a, b in periods for s in rs.RATIO if (a, b) != (36, 42)], ["f042 file missing"]

            args = [pathlib.Path(f) for f in files[:3]]
            with contextlib.redirect_stdout(io.StringIO()):
                codes = [rs.fetch(*args, reader=reader)]
                n = len(calls)
                calls += [None] * 100
                codes.append(rs.fetch(*args, reader=reader))
            again = [c for c in calls[n:] if c]
            check(codes == [1, 0] and {r.day for r in again} == {20}, "a run lost to the network is read again by a rerun; a logged gap is not")
            m = rs.members(rs.load(*args), "2024", "CO070", dt.date(2024, 1, 20), 2)[0]
            check(m["N"] is None and m["U"] and "36-42 h asnow at CO070" in (t / "data/log.csv").read_text(), "a missing record is logged and gives no N, never a zero")
            (t / "save/rrfs/a.csv").write_text((t / "save/rrfs/a.csv").read_text().replace(",44,-106,", ",44.01,-106,"))
            try:
                rs.load(*args)
                check(False, "a moved cell was read")
            except SystemExit as e:
                check("CO070" in str(e), "a fall point in another cell than 2024's stops the script")
check(pages[0] == pages[1], "the counts page is the same whatever the reports say")
check(not any(x in pages[0].lower() for x in ("vote", "tie", "error", "miss", "mean")), "the counts page prints no vote, tie or error")
check("estimated or blank" in pages[0], "the counts page gives losses by reason")
check(all(x in page for x in ("Day 1, UN against N", "Day 2, U against R", "| H against N | both |", "Without the warm rows", 'A member said 6"+',
                              "| UN against N | Utah, 2024 |", "| C against U | fall 2026 |")), "the reading page has each pair and what is printed beside")
print("all ok")
