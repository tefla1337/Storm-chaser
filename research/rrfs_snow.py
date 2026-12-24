#!/usr/bin/env python3
"""Past RRFS snow at Utah's ratio beside HRRR and NBM, at five resorts. Every rule is research/PLAN.md §20, fixed first.

  python3 research/rrfs_snow.py fetch  SAVE RD DATA                      NOAA's records §20 lists as new, as point values in DATA
  python3 research/rrfs_snow.py counts SAVE RD DATA REPORTS REPORTS      rows, storms, losses; report amounts are dropped on loading
  python3 research/rrfs_snow.py read   SAVE RD DATA REPORTS REPORTS --reviewed   the reading; refuses without the flag
SAVE: a checkout of runs-2026-27 (rrfs/). RD: a checkout of research-data (rrfs_det/, hrrr/, blend/). REPORTS: the two private
resort files. DATA gets points.csv (inches; hrrr and rrfs rows are run totals from hour 0, nbm rows one period) and log.csv (one
line per run read, naming what NOAA did not have). A gap stays a gap; a run lost to the network is not logged and a rerun reads it.

Storms, votes and pair figures are pipeline/utah_rrfs_score.py's. Members are its letters: U, N, H, R as §20 has them, "UN" their
mean, and for the control run alone C (as U) and D (as R). A run total that dips by a packing step (hrrr_archive_fetch.NEG_TOL)
is no snow; a larger fall is a missing hour. 6"+ is chosen as in §11: a member of the pair's group says it, never the report.
"""
import argparse
import collections
import csv
import datetime as dt
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import blend_archive_fetch as baf  # noqa: E402
import hrrr_archive_fetch as haf  # noqa: E402
import replay  # noqa: E402
import score_forecasts as sf  # noqa: E402
import shortrange_save as ss  # noqa: E402
import utah_rrfs_score as us  # noqa: E402

RATIO = {"CLN": 16.3, "JHRV": 14.0, "STORM": 16.2, "SCEC2": 15.0, "CO070": 14.3}
WARM = 11
ARCHIVE = {"CLN": "R-ALTA", "JHRV": "R-JACKSON", "STORM": "R-STEAMBOAT", "SCEC2": "R-ABASIN", "CO070": "R-COPPER"}
SAVED = {"CLN": "CLN", "JHRV": "JHRV", "STORM": "STORM", "SCEC2": "SCEC2-resort", "CO070": "CO070-resort"}
PERIODS = {"2024": (dt.date(2024, 1, 9), dt.date(2024, 2, 9)), "fall 2026": (dt.date(2026, 11, 2), dt.date(2026, 12, 11))}
FIRST_2024_RUN = dt.datetime(2024, 1, 8, 12)
FALL_MEMBERS = ("control", "m001", "m002", "m003", "m004", "m005")
AHEAD = (1, 2)
DAY, HOUR = dt.timedelta(1), dt.timedelta(hours=1)
GROUPS = {"UNH": (("UN", "N"), ("U", "N")), "UR": (("U", "R"),)}      # members that pick the mornings: the pairs read on them
SAYS = {"U": "RRFS water at Utah's ratio", "N": "NBM", "H": "HRRR", "R": "RRFS's own snow", "UN": "the U and N average",
        "C": "the control alone, as U", "D": "the control alone, as R"}


# ---------------------------------------------------------------- windows
def window(site, morning, ahead):
    """(run, a, b): the run and the hours of it that make up the report's 24 h. None before NOAA's first 2024 run."""
    end = dt.datetime.combine(morning, dt.time(11 if site == "CLN" else 12))
    start = end - DAY
    if ahead == 2:
        run = start - (23 if site == "CLN" else 24) * HOUR
    else:
        run = start - (5 if site == "CLN" else 0) * HOUR
    if run.year == 2024 and run < FIRST_2024_RUN:
        return None
    a = round((start - run) / HOUR)
    return run, a, a + 24


def nbm_periods(site, morning, ahead):
    """The NBM records that tile the window, or None where 2024 can't build it (no 1 h snow past hour 36)."""
    _, a, b = window(site, morning, ahead)
    if ahead == 2 and site != "CLN":
        return [(h - 1, h) for h in range(25, 37)] + [(36, 42), (42, 48)]
    if ahead == 2 and morning.year == 2024:
        return None
    return [(h - 1, h) for h in range(a + 1, b + 1)]


def site_mornings():
    for period, (first, last) in PERIODS.items():
        for i in range((last - first).days + 1):
            for site in RATIO:
                for ahead in AHEAD:
                    if window(site, first + i * DAY, ahead):
                        yield period, site, first + i * DAY, ahead


# ---------------------------------------------------------------- forecast values
class Values:
    """total[model, member, run id, site, var] = {hour: inches from hour 0}; nbm[run id, site] = {(a, b): inches}."""

    def __init__(self):
        self.total, self.nbm = collections.defaultdict(dict), collections.defaultdict(dict)

    def window(self, key, a, b):
        t = self.total.get(key, {})
        lo, hi = 0.0 if a == 0 else t.get(a), t.get(b)
        if lo is None or hi is None or hi - lo < -haf.NEG_TOL[key[-1]] / 25.4:
            return None
        return max(hi - lo, 0.0)


def check_cells(rd, store):
    """Stop unless the fall's points fall in the cells the 2024 points were read in."""
    for f in ("rrfs_det/points-retro-2024.csv", "hrrr/points-2023-24.csv"):
        cells = haf.read_points_file(rd / f)[1]
        for site in RATIO:
            was, now = cells[ARCHIVE[site]], [float(x) for x in store["points"][SAVED[site]][:2]]
            if abs(was["lat"] - now[0]) > 2e-4 or abs(was["lon"] - now[1]) > 2e-4:
                sys.exit(f"{site}: the fall's cell {now} is not {f}'s ({was['lat']}, {was['lon']})")


def load(save, rd, data=None):
    v, code = Values(), {c: s for s, c in ARCHIVE.items()}
    for model, store in (("rrfs", sf.load_rrfs(save)), ("hrrr", sf.load_hrrr(save))):
        check_cells(rd, store)
        site_of = {c: s for s, c in SAVED.items()}
        for (run, point, member, var), t in store["a"].items():
            if point in site_of:
                v.total[model, member, run, site_of[point], var].update(t)
    for model, member, f in (("rrfs", "control", "rrfs_det/retro-2024.csv"), ("hrrr", "hrrr", "hrrr/2023-24.csv")):
        for (run, point, lead), cells in haf.load_totals((rd / f).read_text()).items():
            for var, mm in cells.items():
                if point in code and mm != "":
                    v.total[model, member, run, code[point], var][lead] = float(mm) / 25.4
    # NBM on research-data: the 12z run's first 24 hours at the resorts, and the 06z run at the plume sites (Alta's is its resort point)
    for f, sites in (("blend/asnow1h/12z/2023-24.csv", code), ("blend/asnow/2023-24.csv", {"CLN": "CLN"})):
        with (rd / f).open() as fh:
            for r in csv.DictReader(fh):
                if r["site"] in sites:
                    run = r["run_date"].replace("-", "") + r["cycle_utc"]
                    v.nbm[run, sites[r["site"]]][int(r["lead_start_h"]), int(r["lead_end_h"])] = float(r["asnow"]) / 0.0254
    if data and (data / "points.csv").exists():
        with (data / "points.csv").open() as fh:
            for r in csv.DictReader(fh):
                a, b, x = int(r["start_h"]), int(r["end_h"]), float(r["inches"])
                if r["model"] == "nbm":
                    v.nbm[r["run_utc"], r["site"]].setdefault((a, b), x)
                else:
                    member = "control" if r["model"] == "rrfs" else "hrrr"
                    v.total[r["model"], member, r["run_utc"], r["site"], r["var"]].setdefault(b, x)
    return v


def members(v, period, site, morning, ahead):
    """({"U", "N", "H", "R", "C", "D": inches or None}, warm). U takes R where R is under 11 times the water, both as means."""
    run, a, b = window(site, morning, ahead)
    rid, names = f"{run:%Y%m%d%H}", ("control",) if period == "2024" else FALL_MEMBERS
    water, snow = ([v.window(("rrfs", m, rid, site, var), a, b) for m in names] for var in ("apcp", "asnow"))
    w, r = (None if None in x else statistics.fmean(x) for x in (water, snow))
    m = {"U": None, "R": r, "C": None, "D": snow[0], "N": None, "H": v.window(("hrrr", "hrrr", rid, site, "asnow"), a, b)}
    warm = None not in (w, r) and r < WARM * w - us.EPS
    if None not in (w, r):
        m["U"], m["C"] = (r, snow[0]) if warm else (w * RATIO[site], water[0] * RATIO[site])
    hours = nbm_periods(site, morning, ahead)
    got = [v.nbm.get((rid, site), {}).get(p) for p in hours or [None]]
    m["N"] = None if None in got else sum(got)
    return m, warm


# ---------------------------------------------------------------- the download
def wanted(v):
    """{(model, run): {(a, b)}} that §20's windows need and no store holds. The fall's RRFS is all stored and never asked for."""
    out = collections.defaultdict(set)
    for period, site, morning, ahead in site_mornings():
        run, a, b = window(site, morning, ahead)
        rid = f"{run:%Y%m%d%H}"
        for model, member, variables in (("hrrr", "hrrr", ["asnow"]), ("rrfs", "control", ["apcp", "asnow"])):
            if model == "hrrr" or period == "2024":
                out[model, run] |= {(0, h) for h in (a, b) if h and any(h not in v.total.get((model, member, rid, site, x), {})
                                                                        for x in variables)}
        out["nbm", run] |= {p for p in nbm_periods(site, morning, ahead) or [] if p not in v.nbm.get((rid, site), {})}
    return {k: sorted(p) for k, p in sorted(out.items(), key=lambda x: (x[0][0], x[0][1])) if p}


def read_run(client, grid, model, run, periods):
    """([(site, a, b, var, inches)], notes) of one run, by the archive fetchers' own record choice and header checks."""
    if model == "nbm":
        got, notes = ss.nbm_hours(client, grid, run, periods)
        return [(s, a, b, "asnow", x) for (a, b), at in got.items() for s, x in at.items()], notes
    variables = ("asnow",) if model == "hrrr" else ("apcp", "asnow")
    _, detail, rows, _, _ = haf.fetch_run(client, "hrrr" if model == "hrrr" else "rrfs_retro", run, grid,
                                          leads=[b for _, b in periods], variables=variables)
    return [(s, 0, int(h), var, float(mm) / 25.4) for _, s, h, _, *cells in rows for var, mm in zip(("apcp", "asnow"), cells)
            if mm != ""], [detail] if detail else []


def grids(rd):
    """One grid per model, on the 2024 points; HRRR's and RRFS's start from the stored cells, so another grid stops the run."""
    at = {p["code"].split("/")[0]: p for p in ss.points() if p["code"].endswith("/resort")}
    points = [{**at[s], "code": s} for s in RATIO]
    out = {"nbm": baf.Grid(points)}
    for model, f in (("hrrr", "hrrr/points-2023-24.csv"), ("rrfs", "rrfs_det/points-retro-2024.csv")):
        key, cells, _, _ = haf.read_points_file(rd / f)
        out[model] = haf.Grid(points, key, {s: cells[ARCHIVE[s]] for s in RATIO})
    return out


def clients(threads):
    base = {"nbm": baf.BUCKET, "hrrr": haf.SOURCES["hrrr"]["base"], "rrfs": haf.SOURCES["rrfs_retro"]["base"]}
    return {m: baf.Client(threads=threads, base=b) for m, b in base.items()}


def append(path, header, rows):
    new = not path.exists()
    with path.open("a", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows([header] * new + rows)


def fetch(save, rd, data, threads=8, reader=read_run):
    """Exit code: 1 if a run was lost to the network (a rerun reads it again)."""
    data.mkdir(parents=True, exist_ok=True)
    log, lost = data / "log.csv", 0
    done = set()
    if log.exists():
        with log.open() as fh:
            done = {(r["model"], r["run_utc"]) for r in csv.DictReader(fh)}
    todo = {k: p for k, p in wanted(load(save, rd, data)).items() if (k[0], f"{k[1]:%Y%m%d%H}") not in done}
    client, grid = clients(threads), grids(rd)
    print(f"{len(todo)} runs to read, {sum(map(len, todo.values()))} files", flush=True)
    for (model, run), periods in todo.items():
        rid, before = f"{run:%Y%m%d%H}", client[model].bytes
        try:
            got, notes = reader(client[model], grid[model], model, run, periods)
        except Exception as e:  # nothing of the run is kept, so a rerun reads it whole
            lost += 1
            print(f"::warning::{rid} {model}: {type(e).__name__}: {e}", flush=True)
            continue
        variables = ("apcp", "asnow") if model == "rrfs" else ("asnow",)
        have = {x[:4] for x in got}
        gaps = [f"{a}-{b} h {var} at {s}" for a, b in periods for var in variables for s in RATIO if (s, a, b, var) not in have]
        append(data / "points.csv", ["model", "run_utc", "site", "start_h", "end_h", "var", "inches"],
               [[model, rid, s, a, b, var, f"{x:.6f}"] for s, a, b, var, x in sorted(got)])
        used = client[model].bytes - before
        append(log, ["model", "run_utc", "files", "bytes", "missing", "why"], [[model, rid, len(periods), used, "; ".join(gaps), "; ".join(notes)]])
        print(f"{rid} {model} files={len(periods)} MB={used / 1e6:.1f}" + (f" missing {len(gaps)}: {'; '.join(notes)[:200]}" if gaps else ""), flush=True)
    print(f"downloaded {sum(c.bytes for c in client.values()) / 1e9:.2f} GB; {lost} runs lost to the network")
    return 1 if lost else 0


# ---------------------------------------------------------------- rows
def reports(paths, amounts):
    """{(site, morning): inches} of the resorts' own numbers (estimated = no). Without `amounts` each is None-or-True: that a
    number is there, and nothing about it."""
    site = {replay.RESORT_NAME[s]: s for s in RATIO}
    return {(site[r], d): x if amounts or x is None else True for (r, d), x in replay.read_resort(paths).items() if r in site}


def build(v, rep):
    rows = []
    for period, site, morning, ahead in site_mornings():
        m, warm = members(v, period, site, morning, ahead)
        rows.append({"period": period, "site": site, "region": sf.SLICE_REGION[site], "day": morning, "ahead": ahead, "main": m,
                     "warm": warm, "rep": rep.get((site, morning)), "filed": (site, morning) in rep})
    return rows


def choose(rows, group, bar=us.BIG):
    """The rows with what a group of members ("UNH" or "UR") makes of them: `says` draws storms, `selected` is a row."""
    out = []
    for r in rows:
        have = [r["main"][k] for k in group if r["main"][k] is not None]
        lost = [f"no {k}" for k in group if r["main"][k] is None]
        if r["rep"] is None:
            lost.append("no resort number (estimated or blank)" if r["filed"] else "morning not in the report file")
        says = bool(have) and max(have) >= bar - us.EPS
        out.append({**r, "lost": lost, "says": says, "selected": says and not lost})
    return out


def storm_ids(rows, joined=False):
    """utah_rrfs_score.storm_ids, one period at a time, so no storm spans the two."""
    out = {}
    for p in PERIODS:
        out.update({k: (p, *s) for k, s in us.storm_ids([r for r in rows if r["period"] == p], joined).items()})
    return out


def figures(rows, group, pairs, keep=lambda r: True, joined=False):
    """pair_table on the chosen rows that `keep` passes; storms are drawn before that."""
    return us.pair_table([r for r in rows if keep(r)], "main", storm_ids(rows, joined), pairs=pairs, base=group)


def lean(pair, whole, joined, by_period):
    """§20's reading of one pair on one day: "too few storms", "not shown", or the side it leaned to."""
    if sum(whole[pair]["votes"]) < us.MIN_VOTES:
        return "too few storms"
    side = us.passed(whole[pair], joined[pair])
    sign = 1 if side == pair[0] else -1
    if not side or any(sign * (t[pair]["votes"][0] - t[pair]["votes"][1]) < 0 for t in by_period):
        return "not shown"
    return side


def outcome(pair, ahead, got):
    """What §20 lets a reading do, in words. Every one is a proposal; Aybars decides."""
    a, b = pair
    if got == "too few storms":
        said = f"Too few storms: under {us.MIN_VOTES} votes."
    elif got == "not shown":
        said = "Not shown. That is not \"no use\" and not \"as good\"."
    else:
        said = f"Leaned to {SAYS[got]} over {SAYS[b if got == a else a]}."
    if ahead == 2:
        return said + " Day 2 changes nothing alone."
    if pair == ("U", "R"):
        if got == "U":
            return said + (" Proposal: the RRFS snow we show, in our rows and the app, uses Utah's ratio, with the same fall-back to RRFS's "
                           "own snow in a warm window.")
        if got == "R":
            return said + " Proposal: the RRFS snow we show, in our rows and the app, uses RRFS's own snow."
        return said + " The RRFS snow we show stays as it is."
    if got == "N":
        return said + (" Proposal: a brief does not quote the Utah chart's inches as its next-day number before §11's look; its use "
                       "for timing stands.")
    if got == "UN":
        return said + " A hint for the review, and still no weight; §11 decides."
    return said + " It changes nothing."


# ---------------------------------------------------------------- pages
def scopes(rows):
    return [(p, [r for r in rows if r["period"] == p]) for p in PERIODS] + [("both", rows)]


def counts_page(rows):
    out = []
    for ahead in AHEAD:
        for group, pairs in GROUPS.items():
            out += ["", f"Day {ahead}, {' and '.join(' against '.join(p) for p in pairs)}: mornings where {', '.join(group)} said 3\"+"]
            for scope, xs in scopes([r for r in choose(rows, group) if r["ahead"] == ahead]):
                ids = storm_ids(xs)
                lost = [r for r in xs if r["says"] and r["lost"]]
                why = collections.Counter(w for r in lost for w in r["lost"])
                out.append(f"  {scope}: {len(ids)} rows in {len(set(ids.values()))} storms ({len(set(storm_ids(xs, True).values()))} with "
                           f"regions joined); {sum(r['warm'] for r in xs if r['selected'])} warm rows; {len(lost)} rows lost"
                           + (f" ({', '.join(f'{w} {n}' for w, n in sorted(why.items()))})" if lost else ""))
    return out


def table(title, rows, group, pairs, keep=lambda r: True, by=scopes):
    out = ["", title, "| Pair | Where | Rows | Storms | Votes | Mean error | Median miss | Mean forecast | Mean report |", "|---" * 9 + "|"]
    # storms are drawn on all the rows; `by` splits what is counted
    ids = storm_ids(rows)
    for pair in pairs:
        for where, xs in by([r for r in rows if keep(r)]):
            p = us.pair_table(xs, "main", ids, pairs=(pair,), base=group)[pair]
            cells = [p["n"], p["storms"], "{} to {}".format(*p["votes"])]
            if p["n"]:
                two = lambda k, f: f"{p[k + '_a']:{f}} / {p[k + '_b']:{f}}"  # noqa: E731
                cells += [two("me", "+.1f"), two("mae", ".1f"), two("mean", ".1f"), f"{p['mean_rep']:.1f}"]
            out.append(f"| {' against '.join(pair)} | {where} | " + " | ".join(map(str, cells + [""] * (7 - len(cells)))) + " |")
    return out


def regions(rows):
    return [(f"{g}, {p}", [r for r in xs if r["region"] == g]) for g in us.REGIONS for p, xs in scopes(rows)]


def reading_page(rows):
    out = [f"{k} = {SAYS[k]}" for k in SAYS]
    for ahead in AHEAD:
        for group, pairs in GROUPS.items():
            xs = [r for r in choose(rows, group) if r["ahead"] == ahead]
            whole, joined = figures(xs, group, pairs), figures(xs, group, pairs, joined=True)
            by_period = [figures(xs, group, pairs, lambda r, p=p: r["period"] == p) for p in PERIODS]
            for pair in pairs:
                a, b = whole[pair]["votes"]
                out += ["", f"Day {ahead}, {' against '.join(pair)}: {a} to {b}, P {us.binom_p(a, a + b):.3f}, joined "
                        + "{} to {}. ".format(*joined[pair]["votes"]) + outcome(pair, ahead, lean(pair, whole, joined, by_period))]
            name = f"day {ahead}, mornings {' or '.join(group)} said 3\"+"
            beside = (("H", "N"), ("U", "H")) if group == "UNH" else ()
            out += table(f"The pairs read: {name}", xs, group, pairs)
            out.append(f"Warm rows (U is RRFS's own snow): {sum(r['warm'] for r in xs if r['selected'])}")
            if beside:
                out += table(f"Without the warm rows, no reading: {name}", xs, group, pairs, lambda r: not r["warm"])
                out += table(f"Beside, no reading: {name}", xs, group, beside)
            big = {(r["site"], r["day"]) for r in choose(xs, group, us.HUGE) if r["selected"]}
            out += table(f"A member said 6\"+, no reading: {name}", xs, group, (*pairs, *beside), lambda r: (r["site"], r["day"]) in big)
            out += table(f"By region, no reading: {name}", xs, group, (*pairs, *beside), by=regions)
            out += table(f"The fall's control alone against its six-run mean, no reading: {name}", xs, group,
                         (("C", "U"),) if group == "UNH" else (("C", "U"), ("D", "R")), lambda r: r["period"] != "2024",
                         by=lambda x: [("fall 2026", x)])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="step", required=True)
    for step in ("fetch", "counts", "read"):
        p = sub.add_parser(step)
        for name in ("save", "rd", "data"):
            p.add_argument(name, type=pathlib.Path)
        if step == "fetch":
            p.add_argument("--threads", type=int, default=8)
        else:
            p.add_argument("reports", type=pathlib.Path, nargs=2)
        if step == "read":
            p.add_argument("--reviewed", action="store_true")
    a = ap.parse_args(argv)
    if a.step == "read" and not a.reviewed:
        sys.exit("refused: `read` sets forecasts beside reports. Pass --reviewed once this script is reviewed (research/PLAN.md §20)")
    if a.step == "fetch":
        return fetch(a.save, a.rd, a.data, a.threads)
    rows = build(load(a.save, a.rd, a.data), reports(a.reports, a.step == "read"))
    print("\n".join(counts_page(rows) + (reading_page(rows) if a.step == "read" else [])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
