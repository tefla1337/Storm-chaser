#!/usr/bin/env python3
"""Does Alta's next-morning number get closer when Utah's RRFS chart gives only its water, raised by what RRFS leaves out, at our own snow ratio? Rules: research/PLAN.md section 27, Parts 2 and 3. One read, Apr 30 2027 or earlier by its rule.

Usage:
    alta_chart_swap.py fetch  RUNS RD WORK                          GFS weather over Alta for every morning that needs it -> WORK/gfs.csv (about 120 MB read a morning, 15 KB kept; run again, it goes on)
    alta_chart_swap.py counts MAIN RUNS RD WORK REPORTS REPORTS BOARDS BOARDS [--through DAY]                storms and what was lost; report amounts are dropped on loading
    alta_chart_swap.py read   MAIN RUNS RD WORK REPORTS REPORTS BOARDS BOARDS --through DAY --reviewed       the one read; refuses without the flag, or before the day the rules set

MAIN: a checkout of main. RUNS: of runs-2026-27 (rrfs/, shortrange/). RD: of research-data (rrfs_snow/, rrfs_det/, hrrr/, blend/). REPORTS: the two private resort files.
WORK: alta_ratio_fit.py's folder; only WORK/snotel is used: the 20 winters `pull` writes, and 2026.csv, the same gauge since Oct 31 2026. BOARDS: Utah's two 12-hour files.

Members, runs and hours are three_way.py's (this winter) and rrfs_snow.py's (section 20's months), read by their code. Readings of the rules are in section 27, "How the code reads Parts 2 and 3".
"""
import argparse
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import http.client
import pathlib
import statistics
import sys
import urllib.error
import urllib.request

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "research"), str(ROOT / "pipeline")]
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
import blend_archive_fetch as baf  # noqa: E402
import rrfs_chart_ratio as rc  # noqa: E402
import rrfs_snow as rs  # noqa: E402
import score_forecasts as sf  # noqa: E402
import three_way as tw  # noqa: E402
import utah_rrfs_score as us  # noqa: E402

SITE, FIRST, LAST, NOVEMBER = "CLN", dt.date(2026, 12, 15), dt.date(2027, 4, 30), dt.date(2026, 11, 1)
BAR, ENOUGH, GRACE = us.BIG, 18, 3              # inches that put a morning in; this winter's storms for an early read; days a report may take
DRY, MOST = .03, 3.                             # inches of chart water that can't make BAR, at 35 to 1 and the largest K allowed
MILD = -10.                                     # C, 400 m above the stake: a storm this warm or warmer is a warm one in the table beside
DAY, HOUR = dt.timedelta(1), dt.timedelta(hours=1)
GFS = "https://noaa-gfs-bdp-pds.s3.amazonaws.com"
FIELDS = {"HGT": ("gh", "gpm"), "TMP": ("t", "K"), "UGRD": ("u", "m s**-1"), "VGRD": ("v", "m s**-1")}
COLS = ["run_utc", "hour", "level", "gh", "t", "u", "v"]


# ---------------------------------------------------------------- weather
def steps(a, b):
    """The run's 3-hourly steps that hours a to b need."""
    return range(a // 3 * 3, -(-b // 3) * 3 + 1, 3)


def read_step(client, grid, run, hour):
    """GFS at Alta's cell: one line of COLS a level."""
    import pygrib
    path = f"gfs.{run:%Y%m%d}/{run:%H}/atmos/gfs.t{run:%H}z.pgrb2.0p25.f{hour:03d}"
    recs = {(r["var"], r["level"]): r for r in baf.parse_idx(client.get(path + ".idx").decode()) if r["date"] == f"{run:%Y%m%d%H}" and r["ftime"] == f"{hour} hour fcst"}
    want = [(v, p) for p in ar.LEVELS for v in FIELDS]
    raw = list(client.pool.map(lambda k: client.get(path, recs[k[0], f"{k[1]} mb"]["offset"], recs[k[0], f"{k[1]} mb"]["end"]), want))
    got = collections.defaultdict(dict)
    for (v, p), msg in zip(want, raw):
        g = pygrib.fromstring(msg)
        if (g.shortName, g.units, g.level, g.typeOfLevel, g.analDate, g["stepUnits"], g["startStep"], g["endStep"]) != (*FIELDS[v], p, "isobaricInhPa", run, 1, hour, hour):
            raise ValueError(f"{path}: {v} at {p} mb is another record")
        got[p][g.shortName] = float(g.values[grid.locate(g)[SITE]["ij"]])
    return [[f"{run:%Y%m%d%H}", hour, p, *(f"{got[p][x]:.3f}" for x in COLS[3:])] for p in ar.LEVELS]


def opened(req):
    """A transfer cut short or refused (403) is a network error, so the client asks again; only 404 is a file NOAA lacks."""
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except (http.client.HTTPException, urllib.error.HTTPError) as e:
        if getattr(e, "code", 0) == 404:
            raise
        raise ConnectionError(repr(e)) from None


def read_run(run):
    """(its lines, the steps NOAA lacks), or None when the network lost it: nothing is kept, and the next fetch reads it whole."""
    client, grid = baf.Client(threads=16, base=GFS, opener=opened), baf.Grid([{"code": SITE, **{k: am.SITES[SITE][k] for k in ("lat", "lon")}}])
    out, gone = [], []
    for h in steps(5, 29):
        try:
            out += read_step(client, grid, run, h)
        except (baf.NotFound, KeyError) as e:       # NOAA lacks the file or the record: the step is missing, and the rules drop the morning
            gone.append(f"{h}: {e}")
        except RuntimeError as e:
            print(f"lost {e}", flush=True)
            return None
    return out, gone


def load_weather(work):
    """{run id: {step: {level: (height m, C, m/s)}}}"""
    out = collections.defaultdict(lambda: collections.defaultdict(dict))
    if (work / "gfs.csv").exists():
        with open(work / "gfs.csv") as f:
            for r in csv.DictReader(f):
                if r["level"]:
                    out[r["run_utc"]][int(r["hour"])][int(r["level"])] = (float(r["gh"]), float(r["t"]) - 273.15, float(np.hypot(float(r["u"]), float(r["v"]))))
    return out


def by_hour(run, a, b):
    """(our ratio, C 400 m above the stake) at the middle of each of the hours a to b, or None with a step missing."""
    at = list(steps(a, b))
    if not run or any(set(run.get(h, {})) != set(ar.LEVELS) for h in at):
        return None
    z, t, w = np.array([[run[h][p] for h in at] for p in ar.LEVELS]).transpose(2, 0, 1)
    ground = am.STAKE[SITE] * .3048
    t400, t2400, w400, w2400 = (am.at_height(v, z, ground + up) for v in (t, w) for up in (400, 2400))
    middle = np.arange(a, b) + .5
    return np.interp(middle, at, rc.corrected(t400, t2400, w400, w2400) * ar.NEAR[SITE][1]), np.interp(middle, at, t400)


# ---------------------------------------------------------------- the mornings
def this_winter(main, runs, through, amounts):
    """One dict a morning, Dec 15 on: "m" the three members, "hours" the chart's water by the hour (None with a gap), "warm", "rep" the report that counts (True for its amount, unless `amounts`)."""
    store, short, clock = sf.load_rrfs(runs), us.load_short(runs), sf.report_clocks(main)[SITE]
    slug, reported, out = sf.load_resorts(main)[0][SITE], sf.load_reported(main), []
    for i in range((min(through, LAST) - FIRST).days + 1):
        day = FIRST + i * DAY
        x = tw.pick(store, short, SITE, day, clock)
        a, b = sf._leads(x["run"], *us.window(day, clock)[1:])
        m, hours = x["got"], None
        if m["U"] is not None:
            curve = [store["b"].get((x["run"], SITE, "apcp"), {}).get(h) for h in range(a, b + 1)]
            hours = None if None in curve or curve[-1] - curve[0] < -sf.RRFS_NEG_IN else np.diff(curve)
        snow, _, prov, _ = sf.snow_obs(slug, reported, day, day)
        rep = snow if sf.verified_report(prov) else None
        out.append({"group": "this winter", "day": day, "run": x["run"], "leads": (a, b), "m": m, "hours": hours, "rep": rep if amounts or rep is None else True,
                    "warm": hours is not None and m["U"] < rs.WARM * sum(hours) - us.EPS})
    return out


def section_20(runs, rd, reports):
    """The same for section 20's months: day 1 at Alta; U is its stand-in for the chart, and "hours" its window's water, spread evenly, which is the plain average of the hourly ratios."""
    v, out = rs.load(runs, rd, rd / "rrfs_snow"), []
    for period, site, day, ahead in rs.site_mornings():
        if (site, ahead) != (SITE, 1):
            continue
        m, warm = rs.members(v, period, site, day, ahead)
        run, a, b = rs.window(site, day, ahead)
        names = ("control",) if period == "2024" else rs.FALL_MEMBERS
        water = [v.window(("rrfs", n, f"{run:%Y%m%d%H}", site, "apcp"), a, b) for n in names]
        out.append({"group": f"section 20, {period}", "day": day, "run": f"{run:%Y%m%d%H}", "leads": (a, b), "m": {k: m[k] for k in "UNH"},
                    "hours": None if None in water else np.full(b - a, statistics.fmean(water) / (b - a)), "rep": reports.get((site, day)), "warm": warm})
    return out


def wants_weather(r):
    """Whether a morning could be in: a member says 3"+, or the chart's water could make it at the highest ratio and K."""
    return any(x is not None and x >= BAR - us.EPS for x in r["m"].values()) or (r["hours"] is not None and sum(r["hours"]) >= DRY)


def swapped(r, k):
    """The chart's place in the average: its water x K x our ratio, or its own snow in a warm window. None with an hour of water or weather missing."""
    if r["hours"] is None or r["wx"] is None:
        return None
    return r["m"]["U"] if r["warm"] else k * max(float(r["hours"] @ r["wx"][0]), 0.)


# ---------------------------------------------------------------- K
class Short:
    """How much water RRFS leaves out: `caught` over `said`, day by day. last: the last day, from a storm's last morning, that holds an hour of the storm."""

    def __init__(self, caught, said, times, last):
        self.days, self.times, self.last = {d: (caught[d], said[d]) for d in set(caught) & set(said)}, times, last

    def k(self, storm=None):
        """storm: its first and last morning. Its own days and one either side are left out. A morning's 24 hours begin the day before."""
        out = lambda d: storm and storm[0] - 2 * DAY <= d <= storm[1] + (self.last + 1) * DAY  # noqa: E731
        got = np.array([x for d, x in self.days.items() if not out(d)])
        return got[:, 0].sum() / got[:, 1].sum() * self.times


def shorts(runs, rd, work, boards, through):
    """{group: Short}"""
    rows = rc.stake(boards)
    before = lambda x: {d: v for d, v in x.items() if d < through}  # noqa: E731
    fall = Short(before(rc.gauge_days(work / "snotel/2026.csv", NOVEMBER)), before(rc.rrfs_days(runs, NOVEMBER)), rc.stake_over_gauge(work, rows)[0], 0)
    early = Short(*rc.early_2024(rd, rows), 1., -1)
    return {"this winter": fall, "section 20, fall 2026": fall, "section 20, 2024": early}


# ---------------------------------------------------------------- storms
def storms(rows, ks):
    """{(group, its first morning): (its last morning, its scored mornings)}, and marks each row "in" and "lost". Which mornings are in is settled with every day in K, since K's own days depend on the storm."""
    wet, out = {}, collections.defaultdict(list)
    for r in rows:
        s = swapped(r, ks[r["group"]].k())
        r["lost"] = [f"no {tw.MEMBERS[n]}" for n in "UNH" if r["m"][n] is None] + (["no swap"] if s is None and r["m"]["U"] is not None else []) + (["no report that counts"] if r["rep"] is None else [])
        r["in"] = any(x is not None and x >= BAR - us.EPS for x in (*r["m"].values(), s))
        if r["in"]:
            wet[r["group"], r["day"]] = r
    for (g, d), r in sorted(wet.items()):
        first = d
        while (g, first - DAY) in wet:
            first -= DAY
        out[g, first].append(r)
    return {(g, first): (xs[-1]["day"], [r for r in xs if not r["lost"]]) for (g, first), xs in out.items()}


def scores(drawn, ks, flat=False):
    """One dict a storm with a scored morning: the mean miss of the average and of the chart alone, as they are and with the swap, inches. flat: K is 1."""
    out = []
    for (g, first), (last, xs) in drawn.items():
        if xs:
            k = 1. if flat else ks[g].k((first, last))
            miss = []
            for r in xs:
                new, others = swapped(r, k), r["m"]["N"] + r["m"]["H"]
                miss.append([abs(x - r["rep"]) for x in ((r["m"]["U"] + others) / 3, (new + others) / 3, r["m"]["U"], new)])
            out.append(dict(zip(("as_is", "swap", "chart", "chart_swap"), np.mean(miss, 0))) | {"group": g, "first": first, "k": k, "c": np.mean([r["wx"][1].mean() for r in xs])})
    return out


def reading(gains, winter, n=10000):
    """(word, what follows, the mean gain's 5th and 95th percentiles) from each storm's gain, both groups together, and this winter's alone."""
    i = np.random.default_rng(27).integers(0, len(gains), (n, len(gains)))
    lo, hi = np.percentile(np.asarray(gains)[i].mean(1), [5, 95])
    word = "BETTER" if lo > 0 else "WORSE" if hi < 0 else "NOT SHOWN"
    passes = word == "BETTER" and len(winter) and np.mean(winter) > 0
    return word, "the swap is proposed to Aybars" if passes else "closed: the chart stays as drawn", lo, hi


def too_soon(through, today, rows, live, k_to, fetched):
    """Why this can't be read yet, or None. live: this winter's scored storms through that morning. k_to: the last day in this winter's K. fetched: the runs with a line in gfs.csv, blank ones too."""
    if through != LAST:
        if through.day != 9 or not dt.date(2027, 1, 9) <= through < LAST:
            return f"--through is {LAST}, or the 9th of an earlier month"
        if live < ENOUGH:
            return f"{live} of this winter's storms, {ENOUGH} needed for an early read"
    if today < through + (through != LAST) * DAY:
        return f"{through} has not been, or not been counted"
    late = [str(r["day"]) for r in rows if r["group"] == "this winter" and r["in"] and r["rep"] is None]
    if late and today < through + GRACE * DAY:
        return f"no report that counts yet for {', '.join(late)}: wait until {through + GRACE * DAY}"
    bare = [r["run"] for r in rows if wants_weather(r) and r["run"] not in fetched]
    if bare:
        return f"weather never fetched for {len(bare)} runs, run fetch: {', '.join(bare)}"
    if k_to < through - GRACE * DAY:
        return f"K's days end {k_to}: update RUNS and the gauge file"


# ---------------------------------------------------------------- pages
def table(ss):
    past = lambda s: s["group"] != "this winter"  # noqa: E731
    cuts = [("all storms", lambda s: True), ("this winter", lambda s: not past(s)), ("section 20's months", past), (f"warm storms, {MILD:g} C and up", lambda s: s["c"] >= MILD), ("cold storms", lambda s: s["c"] < MILD)]
    out = ["| Storms | Number | Average as it is | With the swap | Gain | Won, lost, tied | Chart alone as it is | Chart alone, swapped |", "|---|---|---|---|---|---|---|---|"]
    for name, keep in cuts:
        xs = [s for s in ss if keep(s)]
        if xs:
            g = np.array([s["as_is"] - s["swap"] for s in xs])
            a, b, c, d = (np.mean([s[k] for s in xs]) for k in ("as_is", "swap", "chart", "chart_swap"))
            out.append(f"| {name} | {len(xs)} | {a:.2f}\" | {b:.2f}\" | {g.mean():+.2f}\" | {(g > us.EPS).sum()}, {(g < -us.EPS).sum()}, {(abs(g) <= us.EPS).sum()} | {c:.2f}\" | {d:.2f}\" |")
    return out


def counts_page(rows, drawn):
    out = []
    for g in dict.fromkeys(r["group"] for r in rows):
        xs = [r for r in rows if r["group"] == g and r["in"]]
        why = collections.Counter(w for r in xs for w in r["lost"])
        out.append(f"{g}: {len(xs)} mornings in, {sum(k[0] == g for k in drawn)} storms; {sum(not r['lost'] for r in xs)} mornings in {sum(k[0] == g and bool(v[1]) for k, v in drawn.items())} storms can be scored, "
                   f"{sum(r['warm'] for r in xs if not r['lost'])} in a warm window" + (f"; lost: {', '.join(f'{w} {n}' for w, n in sorted(why.items()))}" if why else ""))
        bare = [str(r["day"]) for r in rows if r["group"] == g and r["wx"] is None and wants_weather(r)]
        if bare:
            out.append(f"  no weather for {len(bare)} mornings that need it (run fetch, or NOAA lacks a step): {', '.join(bare)}")
    return out


def reading_page(drawn, ks):
    ss = scores(drawn, ks)
    gain = lambda s: s["as_is"] - s["swap"]  # noqa: E731
    word, then, lo, hi = reading([gain(s) for s in ss], [gain(s) for s in ss if s["group"] == "this winter"])
    own = [s["k"] for s in ss if s["group"] != "section 20, 2024"]
    return ["", f"The reading: {word}. Mean gain {np.mean([gain(s) for s in ss]):+.2f}\" a storm (5th to 95th percentile {lo:+.2f} to {hi:+.2f}); {then}.",
            f"K: this winter's, all days, {ks['this winter'].k():.2f}" + (f" ({min(own):.2f} to {max(own):.2f} with each storm's own days left out)" if own else "") + f"; early 2024's {ks['section 20, 2024'].k():.2f}.",
            "", *table(ss), "", "Beside it, no reading: our ratio alone, K = 1, the same mornings and storms", *table(scores(drawn, ks, flat=True))]


def rows_of(a, amounts, through):
    past = section_20(a.runs, a.rd, rs.reports(a.reports, amounts))
    rows, wx = this_winter(a.main, a.runs, through, amounts) + past, load_weather(a.work)
    for r in rows:
        r["wx"] = by_hour(wx.get(r["run"]), *r["leads"])
    return rows


def fetched(work):
    """The runs with a line in gfs.csv, a step NOAA lacks included."""
    if not (work / "gfs.csv").exists():
        return set()
    with open(work / "gfs.csv") as f:
        return {r["run_utc"] for r in csv.DictReader(f)}


def fetch(a, today):
    f, done = a.work / "gfs.csv", fetched(a.work)
    # MAIN's reports play no part in which weather is fetched
    need = [r for r in this_winter(ROOT, a.runs, min(today, LAST), False) + section_20(a.runs, a.rd, {}) if wants_weather(r) and r["run"] not in done]
    lost = 0
    print(f"{len(need)} runs to read", flush=True)
    with cf.ProcessPoolExecutor() as pool, open(f, "a", newline="") as o:
        w = csv.writer(o, lineterminator="\n")
        w.writerows([COLS] * (not done and not f.stat().st_size))
        for r, read in zip(need, pool.map(read_run, [dt.datetime.strptime(r["run"], "%Y%m%d%H") for r in need])):
            lost += read is None
            got, gone = read or ([], [])
            w.writerows(got + [[r["run"], g.split(":")[0], *[""] * 5] for g in gone])        # a step NOAA lacks is logged blank, so it isn't asked for again
            o.flush()
            print(r["run"], "lost" if read is None else f"missing {'; '.join(gone)}" if gone else "whole", flush=True)
    return f"{lost} runs lost to the network: run it again" if lost else None


def main(argv=None, today=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="step", required=True)
    for step in ("fetch", "counts", "read"):
        p = sub.add_parser(step)
        for name in ("main",) * (step != "fetch") + ("runs", "rd", "work"):
            p.add_argument(name, type=pathlib.Path)
        if step != "fetch":
            p.add_argument("reports", type=pathlib.Path, nargs=2)
            p.add_argument("boards", type=pathlib.Path, nargs=2)
            p.add_argument("--through", type=dt.date.fromisoformat, required=step == "read")
        if step == "read":
            p.add_argument("--reviewed", action="store_true")
    a = ap.parse_args(argv)
    today = today or dt.datetime.now(sf.MT).date()
    if a.step == "fetch":
        return fetch(a, today)
    if a.step == "read" and not a.reviewed:
        sys.exit("refused: the one read needs --reviewed, once section 27's rules and this file are reviewed")
    through = a.through or min(today, LAST)
    ks = shorts(a.runs, a.rd, a.work, a.boards, through)
    if max(x.k() for x in ks.values()) > MOST:
        sys.exit(f"a K is over {MOST:g}, so DRY may leave out mornings that belong: lower DRY and fetch again")
    for amounts in (False, True)[:1 + (a.step == "read")]:              # `read` counts first and may stop there, before any amount is loaded
        rows = rows_of(a, amounts, through)
        drawn = storms(rows, ks)
        if not amounts:
            print("\n".join(counts_page(rows, drawn)))
            why = a.step == "read" and too_soon(through, today, rows, sum(g == "this winter" and bool(xs) for (g, _), (_, xs) in drawn.items()), max(ks["this winter"].days), fetched(a.work))
            if why:
                sys.exit(f"refused: {why}")
    if a.step == "read":
        print("\n".join(reading_page(drawn, ks)))


if __name__ == "__main__":
    sys.exit(main())
