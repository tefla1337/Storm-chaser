#!/usr/bin/env python3
"""Print the Utah Snow Ensemble's two family means for a site and its report mornings, from the saved pixel readings.

  python3 pipeline/fam_total.py SITE FIRST LAST [--runs DIR]     e.g. JHRV 2026-12-25 2026-12-27
Run by the scan (pipeline/SCAN.md, Always, "Plume images, last"). SITE: a code in utah_fam_read.SITES. Writes nothing and
never pools the families. Input: utah/<name>-fam/<run>.json (utah_fam_read.py) on runs-<season>, taken with a sparse
clone of only those files into a temporary folder (as obs.yml does), or a checkout given with --runs.

- Window: snow from 12Z (5 am MST) the day before FIRST to 12Z on LAST, nws_rows.needed's edges; one part per morning.
- Run: the newest saved one that holds both ends and gives at least one family a figure. A newer one passed over is named
  with its reason. Older than STALE_H: marked STALE; older than MAX_AGE_H: refused. Only runs already read are seen: once
  the next one should have posted (12 h later, POST_H after its start), a line says it may be up, unread. No fetch of it.
- Earlier runs: the same totals from each saved run back to the first at least 24 h older, so a change since yesterday
  compares the same mornings. A change is printed only when neither total is a range; otherwise both are, without one.
- A step counts only if utah_fam_read.plausible passes it, as in the scorer (at Alta, against the same run's text page).
  Alta before that page is in (Dec 26 2026; it posts about 24 minutes after the picture): the check the other six sites have, the chart's own axis, and a line says so.
  On the 23 saved runs with both (Dec 11 to 26 2026), all 1,143 amounts for 1 to 3 mornings were the same with and without the text, and neither way gave one the other refused.
  A text file that is there but broken still refuses the run, and the scorer still waits for the text.
  A step with no reading gives that family no figure for a window that needs it. Nothing is interpolated.
- Covered lines (Dec 23 2026). Where utah/<name>-lines/<run>.json has a reading of a step (utah_fam_read.py header,
  "COVERED LINES": the American line drawn on top, the European from its visible edge, or hidden within limits), it stands in for the
  shared value or the missing one. Its stated error at most TOL_PX of the chart, the slack every clear reading has: one plain number, with a NOTE
  when it was the European's. More than that: the range it allows, cut to the family's own readings before and after. If these
  readings don't fit the run's clear ones (plausible()), the run is read as below, as is a run with no such file.
- Overlap otherwise (the lines hide each other and both families carry the visible line's value). One line is visible, so if one
  family's own readings rule the value out, it is the other's own. A family whose line may be the hidden one is within T px
  of the value, not below its own earlier readings and not above its own later ones (a running total can't fall). Its
  total prints as the range that allows, with no single figure: nothing here says where in the range the line is. When both
  families' totals are ranges that overlap, the brief line says they can't be told apart.
  (Dec 22 2026, 112 saved readings: the clear readings ruled the shared value out at 117 steps, each time for ECMWF, never
  GEFS, by at most 11.5 px where T is 15.)
- Split check: the two totals 1.5+ times and 4"+ apart, a total of 2 or 3 mornings, the first 3 to 8 days after the run's date, the last 9 at most. Prints the middle of the two, the
  ensembles' one number (playbook/model-trust.md, "ECMWF and GEFS far apart"; 4" stands for the test's 0.30" of water at about
  13:1). Where a total is a range, a split needs both ends to pass; if only some do, it says so and gives no middle.
  At the five Colorado sites the start is Colorado's own, below, and no middle is printed.
- Colorado's start (Dec 30 2026; card "Colorado's start: 70% European, 30% American"), Steamboat, Winter Park, A-Basin, Copper and Snowmass: the ensembles' one number there, in the same windows, split or not: EURO of the European's total and the
  rest of the American's (research/PLAN.md section 94). A total that is a range gives a range. Where the American is the one with far more, but at Snowmass, a second sentence says how such storms have gone: words only.
- Storm temperature (Dec 30 2026; card "Jackson: a mild storm tends to fall short of the number"), Jackson, totals of 2 or 3 mornings first due 4 to 8 days after the run's date, the last 9 at most: C 400 m above the stake from the newest 15-day chart run whose files both hold
  the model's own (`crest`), worked out as Alta's is, and whether that is cold (COLD or colder), mild (WARM or milder) or in between. Words only: no amount or start comes from it. No such run: no line.
- Alta's start (card "Alta's start: the 15-day chart's middle, but in warm storms"): the ensembles' one number there, in the same windows, split or not. The families stay as drawn. Two ways:
  - The 15-day chart's, first morning November 18 to April 10, from CHART_FROM on: the middle of its European and American averages, from the newest run both have in snow15/ (keep_runs.py --snow15; app_radar.py made it), at
    most MAX_AGE_H old. Not used under 5", without such a run, or in a warm storm, where it reads high; a line then says which (research/backtest.md, "Do our odds of a big storm run short?").
    Warm: WARM or more 400 m above the stake, both families together, averaged by water. The temperature is the model's own, `crest` in the file. Files saved before it was added (Dec 2026) have none: there it is read back from each 6 h of the average member's
    snow over its water, `trim` undone, then app_radar.FIT; in a run's first hours `bend` and its level instead. One ratio there fits two temperatures, and the one at the bend's top (-14.5 C) or warmer is taken: a colder storm isn't warm either way.
    Read back it is off by the wind, which the ratio carries too: on past forecasts about 1 C too cold near the line unless the wind is strong, so nearly half the warm totals would have passed for colder ones (research/PLAN.md section 75). The line printed says which it was.
  - Utah's (Dec 24 2026), wherever the chart's isn't used: first morning January 1 to April 10, a middle of 5" or more a tenth higher: on rebuilt past charts
    those months' reports beat Utah's middle 6 to 6.5 times in 10 (research/backtest.md, "Why our European reads twice Utah's at Alta").
- Snow words (Dec 30 2026), Alta and Jackson: inches of snow to one of water on each morning's report, and the app's word for it, worked out as the page does (v2/pages.js, quality(); v2/charts.js, boxes()): the 15-day chart's newest run that all three
  ensembles have, the European's and the American's average snow over their average water, its word by app_ad.density(), no ratio under half an inch. Words only: no amount or start comes from it. When the family totals are refused it is printed all the same.
- Our own early read (Dec 26 2026), Alta and Jackson: while branch `early` (early_ens.py) holds a newer European ensemble run than the Utah chart the figures come from, one line gives its average for these mornings beside the run 12 hours before it, both read by us and
  both at the 15-day chart's level, so the difference is the model's change. Information only: it is no start and its inches aren't Utah's (research/PLAN.md section 56). No line without both runs.
- A refusal prints its reason on stderr and exits 1: then there is no figure.
"""
import argparse
import datetime as dt
import json
import math
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_days as ad  # noqa: E402
import nws_rows as nr  # noqa: E402
import utah_fam_read as uf  # noqa: E402

NAMES = {"ecmwf": "European", "gefs": "American"}
STALE_H = 30      # a daily 00z run is 17 h old at the morning scan and 24 h at the afternoon look
MAX_AGE_H = 48
POST_H = 11       # a run's pictures normally post 11-12 h after its start, sometimes 16 (plumes publish-times.csv, Dec 2026)
SPLIT_TIMES, SPLIT_IN, SPLIT_DAYS, SPLIT_MORNINGS, SPLIT_END = 1.5, 4.0, (3, 8), (2, 3), 9   # model-trust.md, "ECMWF and GEFS far apart"
ALTA, RAISE, RAISE_FROM = "CLN", 1.1, 5.0   # model-trust.md, "Alta's start"; RAISE_FROM is the chart's floor too
CHART_FROM = dt.date(2027, 1, 4)            # first report morning that can start from the 15-day chart: the New Year's calls before it stay as they were made
CHART = {"european": "European", "american": "American"}   # snow15/ folders
CHART_AI, CHART_SITES = "european-ai", ("CLN", "JHRV")      # the page draws a run once the AI ensemble has it too, and leaves that one out of its ratio
WARM, COLD = -7.0, -11.0                    # C 400 m above the stake
JACKSON, COLD_FROM = "JHRV", 4              # first mornings, days after the run's date, that the Jackson card was read on
EURO = .7                                   # the European's share at the Colorado sites: model-trust.md, "Colorado's start"
COLORADO = ("STORM", "CABTP", "SCEC2", "CO070", "SMASS")
MST = dt.timezone(dt.timedelta(hours=-7))
CONTRADICTED = ("overlap value above a later own", "falls below an earlier")   # plausible()'s reasons for "not this family's line"


def clock(t):
    return f"{t.astimezone(MST):%a %-m/%-d %-I %p}".replace("AM", "am").replace("PM", "pm")


def run_time(run):
    return dt.datetime.strptime(run + "+0000", "%Y%m%d%H%z")


def fetch(name, day, into):
    """Only this site's readings (at Alta its text runs, there and at Jackson the 15-day chart's last days too) of day's season branch, checked out in `into`."""
    branch = nr.season_branch(day).replace("storms-", "runs-", 1)
    url = (nr.js.git("remote", "get-url", "origin") or "").strip()
    chart = [f"/snow15/{f}/{day + dt.timedelta(days=n):%Y%m%d}*.json" for f in (*CHART, CHART_AI) for n in range(-2, 2)] if name in [uf.SITES[s] for s in CHART_SITES] else []
    for cmd in (["clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "-b", branch, url, str(into)],
                ["-C", str(into), "sparse-checkout", "set", "--no-cone", f"/utah/{name}-fam/*.json",
                 f"/utah/{name}-lines/*.json", "/utah/alta/*.json", *chart],
                ["-C", str(into), "checkout", "-q"]):
        r = subprocess.run(["git", *cmd], capture_output=True, text=True)
        if r.returncode:
            raise ValueError(f"could not fetch {branch}: {(r.stderr.strip().splitlines() or ['git failed'])[-1]}")


def fetch_early(into):
    """Branch `early` checked out in `into`, or None: it is only information, so no answer costs nothing."""
    url = (nr.js.git("remote", "get-url", "origin") or "").strip()
    return into if subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", "early", url, str(into)], capture_output=True).returncode == 0 else None


def uncover(j, lines, text):
    """(j, its plausible() checks) with the covered-line readings put in (header, Covered lines). A reading as good as a
    clear one takes the step's place under the flag "covered"; a wider one goes to "wide" as (least, most)."""
    old, tol = {f: uf.plausible(j, text, f) for f in NAMES}, uf.TOL_PX * j["in_per_px"]
    if not lines:
        return j, old
    new = {**j, **{f: list(j[f]) for f in NAMES}, "flags": {f: list(j["flags"][f]) for f in NAMES}, "wide": {}, "err": {}}
    for f in NAMES:
        for i, z in enumerate(lines[f]):
            if z and z[1] <= tol:
                new[f][i], new["flags"][f][i], new["err"][f, i] = z[0], "covered", z[1]
            elif z:
                new["wide"][f, i] = (max(0.0, z[0] - z[1]), z[0] + z[1])
    chk = {f: uf.plausible(new, text, f) for f in NAMES}
    fits = all(chk[f][t][0] is not None for f in NAMES for i, t in enumerate(j["times"])
               if (f, i) in new["err"] or (old[f][t][0] is not None and j["flags"][f][i] != "overlap"))
    return (new, chk) if fits else (j, old)


def edge(j, chk, f, t):
    """(least, most) of family f's running total at t (header, Overlap); ValueError if it has none."""
    if t == run_time(j["run"]):
        return 0.0, 0.0
    key, o = f"{t:%Y-%m-%dT%H:%MZ}", next(x for x in NAMES if x != f)
    i = j["times"].index(key)
    v, ok, why = j[f][i], chk[f][key][0] is not None, chk[f][key][1]
    shared, wide = j["flags"][f][i] == "overlap", j.get("wide", {}).get((f, i))
    if not wide and not ok and not (shared and why.startswith(CONTRADICTED)):
        raise ValueError(f"no reading at {clock(t)} ({why})")
    if not wide and (not shared or ok and chk[o][key][0] is None and chk[o][key][1].startswith(CONTRADICTED)):
        return v, v
    own = [(n, chk[f][k][0]) for n, k in enumerate(j["times"]) if j["flags"][f][n] != "overlap" and chk[f][k][0] is not None]
    off = max(j["T"].values()) * j["in_per_px"]
    least, most = wide or (v - off, v + off)
    lo, hi = max([0.0, least] + [x for n, x in own if n < i]), min([most] + [x for n, x in own if n > i])
    if lo > hi + uf.TOL_PX * j["in_per_px"]:
        raise ValueError(f"the two lines hide each other at {clock(t)} and its own readings either side disagree")
    return min(lo, hi), hi


def change(a, b):
    return max(0.0, b[0] - a[1]), max(0.0, b[1] - a[0])


def ranged(x):
    return f"{x[0]:.1f}" != f"{x[1]:.1f}"


def read_run(runs, site, run, ends):
    """{"j", "no_text": Alta's text page isn't in, family: {"total", "days", "note"} or {"why"}} for one saved run; ValueError if it gives neither family."""
    name, t0 = uf.SITES[site], run_time(run)
    try:
        j = json.loads((runs / "utah" / f"{name}-fam" / f"{run}.json").read_text())
        if j["run"] != run:
            raise ValueError("the file names another run")
        if j["status"] != "read":
            raise ValueError(f"picture refused: {j['reason']}")
        if ends[0] < t0:
            raise ValueError(f"it began after the window starts ({clock(ends[0])})")
        for t in (ends[0], ends[-1]):
            if t != t0 and f"{t:%Y-%m-%dT%H:%MZ}" not in j["times"]:
                raise ValueError(f"its chart ends {clock(run_time(run) + dt.timedelta(hours=6 * len(j['times'])))}, before {clock(t)}")
        text, p = None, runs / "utah" / name / f"{run}.json"
        if site in uf.TEXT_SITES and p.exists():
            text = json.loads(p.read_text())
            if text["run"] != run:       # another run's Min and Max are no check of this one
                text = None
        if site in uf.TEXT_SITES and text is None:
            j.setdefault("y_range", [0.0, math.inf])      # the first reader's files hold no axis range
        p = runs / "utah" / f"{name}-lines" / f"{run}.json"
        lines = json.loads(p.read_text()) if p.exists() else {}
        j, chk = uncover(j, lines if lines.get("status") == "read" else None, text)
        out = {"j": j, "no_text": site in uf.TEXT_SITES and text is None}
    except (KeyError, TypeError, IndexError, json.JSONDecodeError) as e:
        raise ValueError(f"unreadable file ({type(e).__name__})") from None
    for f in NAMES:
        got = []
        for t in ends:
            try:
                got.append(edge(j, chk, f, t))
            except ValueError as e:
                got.append(e)
        bad = [x for x in (got[0], got[-1]) if isinstance(x, ValueError)]
        if bad:
            out[f] = {"why": str(bad[0])}
            continue
        hid = [t for t, x in ((ends[0], got[0]), (ends[-1], got[-1])) if x[0] < x[1]]
        total, note = change(got[0], got[-1]), ""
        if hid:
            # what subtracting the two printed readings by hand gives: named when it is outside the range
            raw = [0.0 if t == t0 else j[f][j["times"].index(f"{t:%Y-%m-%dT%H:%MZ}")] for t in (ends[0], ends[-1])]
            note = f'the two lines hide each other at {" and ".join(map(clock, hid))}'
            plain = None if None in raw else raw[1] - raw[0]
            if plain is not None and not round(total[0], 1) <= round(plain, 1) <= round(total[1], 1):
                note += f'. The bare subtraction, {plain:.1f}", is ruled out by its own clear readings'
        cov = [(t, j["err"][f, i]) for t in (ends[0], ends[-1]) if t != t0
               for i in [j["times"].index(f"{t:%Y-%m-%dT%H:%MZ}")] if f == "ecmwf" and (f, i) in j.get("err", {})]
        if cov:
            note += "; " * bool(note) + "read from under the American line at " + " and ".join(f'{clock(t)} (+-{x:.1f}")' for t, x in cov)
        out[f] = {"total": total, "note": note,
                  "days": [None if isinstance(a, ValueError) or isinstance(b, ValueError) else change(a, b)
                           for a, b in zip(got, got[1:])]}
    if all("why" in out[f] for f in NAMES):
        raise ValueError("; ".join(f"{NAMES[f]}: {out[f]['why']}" for f in NAMES))
    return out


def span(x):
    return f'{x[0]:.1f} to {x[1]:.1f}"' if ranged(x) else f'{x[0]:.1f}"'


def words(r):
    """A family's amount in the brief's words: whole inches from 3" up; a range where the lines hide each other
    (to the tenth when whole inches would hide it)."""
    if "why" in r:
        return "no figure"
    lo, hi = (f"{x:.0f}" if r["total"][0] >= 3 else f"{x:.1f}" for x in r["total"])
    return f'{lo} to {hi}"' if lo != hi else span(r["total"]) if ranged(r["total"]) else f'{lo}"'


def brief(r):
    text, (e, g) = f"European ensemble {words(r['ecmwf'])}, American {words(r['gefs'])}", (r[f].get("total") for f in NAMES)
    if e and g and ranged(e) and ranged(g) and round(max(e[0], g[0]), 1) < round(min(e[1], g[1]), 1):
        text += "; the two lines overlap, so the families can't be told apart"
    return text


def covered_window(lead, mornings):
    return SPLIT_DAYS[0] <= lead <= SPLIT_DAYS[1] and mornings in SPLIT_MORNINGS and lead + mornings - 1 <= SPLIT_END


def middle(r):
    """(least, most) of the middle of the two families, or None when one has no figure or the two lines hide each other."""
    e, g = (r[f].get("total") for f in NAMES)
    if not e or not g or ranged(e) and ranged(g) and max(e[0], g[0]) < min(e[1], g[1]):
        return None
    return tuple((a + b) / 2 for a, b in zip(e, g))


def alta_start(r, site, first, lead, mornings):
    """Alta's number to start from by Utah's lines (header, Alta's start), or None. first: the date of the first morning."""
    mid = middle(r) if site == ALTA and (1, 1) <= (first.month, first.day) <= (4, 10) and covered_window(lead, mornings) else None
    if not mid or mid[0] < RAISE_FROM:
        return None
    lo, hi, was, top = (f"{x:.0f}" for x in (mid[0] * RAISE, mid[1] * RAISE, *mid))
    dash = lambda a, b: f'{a} to {b}"' if a != b else f'{a}"'  # noqa: E731
    return (f"ALTA'S START: {dash(lo, hi)}, the middle of the two ({dash(was, top)}) raised by a tenth, split or not: on rebuilt past charts, January to April, Alta's report beat that middle 6 to 6.5 times in 10. "
            "Quote the families as they are; \"Long cold NW flow at Alta\" still goes first.")


def colorado_start(r, site, lead, mornings):
    """Colorado's number to start from (header, Colorado's start), or None."""
    if site not in COLORADO or not covered_window(lead, mornings) or not middle(r):
        return None
    e, g = (r[f]["total"] for f in NAMES)
    lo, hi = (f"{math.floor(round(EURO * a + (1 - EURO) * b, 2) + .5)}" for a, b in zip(e, g))
    far = site != "SMASS" and all(b - a >= SPLIT_IN and b >= SPLIT_TIMES * a for a in e for b in g)      # at Snowmass such storms beat the number four times in ten
    return (f"COLORADO'S START: {lo + ' to ' + hi if lo != hi else lo}\", {100 * EURO:.0f}% of the European and {100 - 100 * EURO:.0f}% of the American, split or not. Quote the families as they are."
            + " The American is the one with far more: past storms like it beat this number one time in four and came in under half of it four times in ten. Say so in Why; it moves no number." * far)


def storm_temperature(runs, site, ends, now, lead, mornings):
    """Jackson's line on how cold the storm is (header, Storm temperature), or None."""
    if site != JACKSON or lead < COLD_FROM or not covered_window(lead, mornings):
        return None
    try:
        got = chart(runs, ends, now, site)
    except ImportError:
        return None
    if not got:
        return None
    warm = round(got[2], 1)
    kind = f"COLD, {COLD:.0f} or colder" if warm <= COLD else f"MILD, {WARM:.0f} or milder" if warm >= WARM else "in between: say nothing of it"
    return (f"STORM TEMPERATURE: about {warm:.1f} C 400 m above the stake over these mornings, {kind} (15-day chart, {got[0][8:]}z {run_time(got[0]):%a %-m/%-d} run, the model's own). "
            "For the card \"Jackson: a mild storm tends to fall short of the number\": words only, and only where our number is 6\"+.")


def warmth(snow, water, trim, bend, every):
    """C 400 m above the stake for each step of a chart run from the average member's running inches and water (header, Alta's start); a step without water means nothing."""
    import app_radar as ar      # here and in chart(), so only Alta needs numpy
    import numpy as np
    at, times, hours, level = bend
    ratio = np.diff(snow) / np.maximum(np.diff(water), .001)
    c = np.linspace(at[times.index(max(times))], ar.FIT[0], 500)          # from the bend's top up to where the ratio runs out: here a warmer step always has a lower ratio
    made = level * np.exp(np.interp(c, at, np.log(times))) * (c - ar.FIT[0]) / ar.FIT[1]
    return np.where(np.arange(1, len(snow)) * every <= hours, np.interp(ratio, made[::-1], c[::-1]), ar.FIT[0] + ar.FIT[1] * ratio / trim)


def chart(runs, ends, now, site=ALTA):
    """(run, {family: inches}, C 400 m above the stake, whether that is the model's own in both files) between ends in the newest chart run both families have, or None (header, Alta's start). At another site a run counts only if both files hold the model's own temperature."""
    import numpy as np
    for run in sorted((p.stem for p in (runs / "snow15" / "european").glob("*.json")), reverse=True):
        t0, inches, wet, heat, own = run_time(run), {}, 0, 0, True
        if not 0 <= (now - t0).total_seconds() / 3600 <= MAX_AGE_H:
            continue
        try:
            for f in CHART:
                j = json.loads((runs / "snow15" / f / f"{run}.json").read_text())
                snow, water, every = np.mean(j["sum"][site], 0) / 10, np.array(j["water"][site]) / 100, j["every_h"]
                a, b = (int((t - t0).total_seconds() // 3600 // every) for t in ends)
                if a < 0:
                    raise ValueError("it began after the window starts")
                inches[f], fell = snow[b] - snow[a], np.diff(water)[a:b]
                wet += fell.sum()
                if site in j.get("crest", {}):
                    c = np.array(j["crest"][site]) / 10
                    if c.shape != (len(water) - 1,):
                        raise ValueError("a step without its temperature")
                elif site != ALTA:
                    raise ValueError("no temperature of the model's own")
                else:
                    c, own = warmth(snow, water, j.get("trim", {}).get(ALTA, 1), j.get("bend", {}).get(ALTA, ([0, 1], [1, 1], 0, 1)), every), False
                heat += (fell * c[a:b]).sum()
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, ZeroDivisionError):     # a broken file is no run
            continue
        return run, inches, heat / wet if wet > 0 else 0.0, own
    return None


def chart_start(runs, site, first, lead, mornings, ends, now):
    """Alta's number to start from by the 15-day chart (header, Alta's start), as (its line, None), or (None, the line that says why not). Neither where the rule doesn't reach."""
    if site != ALTA or first < CHART_FROM or (4, 10) < (first.month, first.day) < (11, 18) or not covered_window(lead, mornings):
        return None, None
    no = "The 15-day chart isn't used for Alta's start: "
    try:
        got = chart(runs, ends, now)
    except ImportError as e:
        return None, no + f"{e}; `pip install numpy` and run this again."
    if not got:
        return None, no + f"no saved run from the last {MAX_AGE_H} h holds these mornings for both the European and the American."
    run, inches, warm, how = got[0], got[1], round(got[2], 1), "the model's own temperature" if got[3] else "read back from the chart's snow ratio, since the run was saved without its temperature"
    mid, age = round(sum(inches.values()) / 2, 1), (now - run_time(run)).total_seconds() / 3600
    label = f"{run[8:]}z {run_time(run):%a %-m/%-d} run" + f", STALE, {age:.0f} h old" * (age > STALE_H)
    if mid < RAISE_FROM:
        return None, no + f'its middle is {mid:.1f}", under {RAISE_FROM:.0f}" ({label}).'
    if warm >= WARM:
        return None, no + f"a warm storm, where it reads high: about {warm:.1f} C 400 m above the stake, {how}, and {WARM:.0f} C or warmer counts ({label})."
    each = " and ".join(f'{n} ({inches[f]:.1f}")' for f, n in CHART.items())
    return (f"ALTA'S START: {mid:.0f}\", the middle of the 15-day chart's {each} averages for these mornings, split or not ({label}; about {warm:.1f} C 400 m above the stake, {how}: not a warm storm). "
            "Quote Utah's families as they are; \"Long cold NW flow at Alta\" still goes first."), None


def snow_words(runs, site, ends, now):
    """The line with the app's own ratio and word for each morning between `ends`, and for all of them (header, Snow words); None at a site the 15-day chart doesn't have."""
    if site not in CHART_SITES:
        return None

    def ratio(j, a, b):
        """(both, {family: its own}) to one between two steps, whole numbers as the page rounds; None where the page gives none."""
        snow = {f: sum(m[b] - m[a] for m in j[f]["sum"][site]) / len(j[f]["sum"][site]) / 10 for f in CHART}
        wet = {f: (j[f]["water"][site][b] - j[f]["water"][site][a]) / 100 for f in CHART}
        whole = lambda s, w: math.floor(s / w + .5) if w > 0 else None  # noqa: E731
        return (whole(sum(snow.values()), sum(wet.values())), {f: whole(snow[f], wet[f]) for f in CHART}) if sum(snow.values()) / 2 >= .5 and sum(wet.values()) > 0 else None

    def said(got):
        n, each = got
        return f"{n} to 1, {ad.density(n)}" + (f" ({', '.join(f'{CHART[f]} {x}' for f, x in each.items())})" if None not in each.values() and len(set(each.values())) > 1 else "")

    for run in sorted((p.stem for p in (runs / "snow15" / CHART_AI).glob("*.json")), reverse=True):
        t0 = run_time(run)
        age = (now - t0).total_seconds() / 3600
        if not 0 <= age <= MAX_AGE_H:
            continue
        try:
            j = {f: json.loads((runs / "snow15" / f / f"{run}.json").read_text()) for f in CHART}
            step = [int((t - t0).total_seconds() // 3600 // j["european"]["every_h"]) for t in ends]
            last, days = len(j["european"]["water"][site]) - 1, []
            for t, a, b in zip(ends[1:], step, step[1:]):
                got = None if b > last or b <= 0 else ratio(j, max(a, 0), b)
                days.append(f"{t.astimezone(MST):%a %-m/%-d} " + (said(got) if got else "past the chart's end" if b > last else "over before the run began" if b <= 0 else "too little snow for a ratio"))
            whole = ratio(j, max(step[0], 0), step[-1]) if len(days) > 1 and 0 < step[-1] <= last else None
        except (OSError, ValueError, KeyError, TypeError, IndexError, ZeroDivisionError):     # a broken file is no run
            continue
        return (f"SNOW WORDS, as the app has them (15-day chart, {run[8:]}z {t0:%a %-m/%-d} run" + f", STALE, {age:.0f} h old" * (age > STALE_H) + f"): {'; '.join(days)}." + (f" All together {said(whole)}." if whole else "")
                + f" Inches of snow to one of water. The words: {', '.join(f'{w} to {top}' if top < math.inf else f'{w} above that' for top, w in ad.DENSITY)} (SCAN.md, \"Light or dense\").")
    return f"SNOW WORDS: none, no run of the 15-day chart from the last {MAX_AGE_H} h is saved whole. Say cold or mild, and none of its words."


def own_read(folder, site, ends, used):
    """The line on our own early read of the European ensemble (header), or None. used: the start of the run the figures above come from."""
    def amount(run):
        j = json.loads((folder / "european" / f"{run:%Y%m%d%H}.json").read_text())
        a, b = ((t - run).total_seconds() / 3600 / j["every_h"] for t in (ends[0], ends[-1]))
        if a < 0 or b * j["every_h"] > j["hours"]:
            raise ValueError("it doesn't hold these mornings")
        each = [m[int(b)] - m[int(a)] for m in j["sum"][site]]
        return round(sum(each) / len(each) / 10, 1), [j[k] for k in ("raised", "trim", "bend")]
    try:
        run = run_time(json.loads((folder / "manifest.json").read_text())["run"])
        if run <= used:
            return None
        (now, made), (was, before) = amount(run), amount(run - dt.timedelta(hours=12))
        near = dt.timedelta(hours=(made[2].get(site) or [0, 0, 0])[2])           # Alta's correction by temperature holds for a run's first hours, so it reaches 12 hours further in the new run
        shift = near and ends[0] < run + near and ends[-1] > run + near - dt.timedelta(hours=12)
    except (OSError, ValueError, KeyError, TypeError, IndexError):       # not there, not this site, or too short: there is simply no line
        return None
    if made != before:
        return None
    by = round(now - was, 1)
    return (f'INFORMATION, NOT A START: our own early read of the {run:%Hz %a} {run.month}/{run.day} European ensemble averages {now:.1f}" for these mornings, against {was:.1f}" in the run 12 hours before: '
            + (f'{"up" if by > 0 else "down"} {abs(by):.1f}"' + (f", {100 * abs(by) / was:.0f}%." if was >= 1 else ".") if by else "no change.")
            + " Both are at the 15-day chart's level, not Utah's: use the direction and the share, not the inches."
            + f" Part of the change can be the chart's own: its correction by temperature, for a run's first {near.total_seconds() / 3600:.0f} hours, now reaches further into these mornings." * bool(shift))


def split_check(r, site, lead, mornings, start=None, charted=False):
    """The line that says whether the families split, and the middle when they do. lead: days from the run's date to the first morning. start: Alta's or Colorado's start, printed under this one; charted: Alta's comes from the 15-day chart."""
    e, g = (r[f].get("total") for f in NAMES)
    if not e or not g:
        return "Split check: can't be made, a family has no figure."
    hits = [abs(a - b) >= SPLIT_IN and max(a, b) >= SPLIT_TIMES * min(a, b) for a in e for b in g]
    if not any(hits):
        return "Split check: no split."
    if max(e[0], g[0]) < min(e[1], g[1]):
        return "Split check: can't be made, the two lines hide each other."
    if not SPLIT_DAYS[0] <= lead <= SPLIT_DAYS[1]:
        return (f"Split check: far apart, but the rule covers first mornings {SPLIT_DAYS[0]} to {SPLIT_DAYS[1]} days after the run's date "
                f"and this is {lead}. No middle.")
    if mornings not in SPLIT_MORNINGS:
        return f"Split check: far apart, but the rule covers a storm total of 2 or 3 mornings and this is {mornings}. No middle."
    if lead + mornings - 1 > SPLIT_END:
        return f"Split check: far apart, but the rule stops at the morning {SPLIT_END} days after the run's date. No middle."
    if site in COLORADO and start:
        return ("SPLIT: the two are far apart. " if all(hits) else "Split check: may be a split, but a range leaves it open. ") + "Give both families; start the most likely at Colorado's start below, never at the American alone."
    if not all(hits):
        return "Split check: may be a split, but a range leaves it open. Give both families; " + ("no middle." if not start else "start at Alta's start below." if charted else "start at Alta's start below, whose middle is a range.")
    lo, hi = ((a + b) / 2 for a, b in zip(e, g))
    mid = f'{lo:.0f} to {hi:.0f}"' if f"{lo:.0f}" != f"{hi:.0f}" else f'{lo:.0f}"'
    where = "Alta's start below" if start else "the middle"
    return f"SPLIT: the middle of the two is {mid}. Give both families; start the most likely at {where}, never at the American alone."


def versus(old, new):
    """An earlier run's total beside the used run's, with the change only when neither is a range."""
    if "why" in old:
        return "no figure"
    if "why" in new:
        return span(old["total"])
    if ranged(old["total"]) or ranged(new["total"]):
        return f"{span(old['total'])}, now {span(new['total'])} (a range: no change in inches can be read)"
    return f"{span(old['total'])}, now {new['total'][0] - old['total'][0]:+.1f}"


def edges(first, last):
    """5 am MST (12Z) the day before the first morning, then on each morning."""
    return nr.needed(first, last)[::4] + [nr.needed(last, last)[-1] + dt.timedelta(hours=6)]


def report(runs, site, first, last, now, early=None):
    """The lines to print (early: a checkout of branch `early`, or None); ValueError with the reason when there is no figure."""
    if site not in uf.SITES:
        raise ValueError(f"no family readings for this site (only {', '.join(uf.SITES)})")
    if last < first:
        raise ValueError("the last morning is before the first")
    ends = edges(first, last)
    saved = [p.stem for p in (runs / "utah" / f"{uf.SITES[site]}-fam").glob("*.json") if run_time(p.stem) <= now]
    if not saved:
        raise ValueError("no saved run")
    used, lines, passed = None, [], []
    for run in sorted(saved, reverse=True):
        age = (now - run_time(run)).total_seconds() / 3600
        if used is None and age > MAX_AGE_H:
            raise ValueError("; ".join(passed + [f"the newest other saved run, {run[8:]}z {run[4:6]}/{run[6:8]}, is {age:.0f} h old: too old"]))
        label = f"{run[8:]}z {run_time(run):%a %-m/%-d}"
        try:
            r = read_run(runs, site, run, ends)
        except ValueError as e:
            passed.append(f"run {label} not used: {e}")
            if used:
                lines.append(f"    {label}: no figure ({e})")
        else:
            pt = "{lat} {lon}".format(**r["j"]["title"])
            if used is None:
                used, at, t_used = r, pt, run_time(run)
                stale = f"STALE, {age:.0f} h old" if age > STALE_H else f"started {age:.0f} h ago"
                lines += [*("  NOT THE NEWEST RUN: " + x for x in passed),
                          f"  run {label} ({stale}); grid point {pt}; 1 px = {r['j']['in_per_px']:.2f}\""]
                nxt = run_time(max(saved)) + dt.timedelta(hours=12)
                if now - nxt >= dt.timedelta(hours=POST_H):
                    lines.append(f"  A NEWER RUN MAY BE UP: {nxt:%Hz %a %-m/%-d} should have posted on `plumes` but is not read yet; "
                                 "these figures are not from its picture")
                if r["no_text"]:
                    lines.append(f"  NOTE Alta's check against Utah's text page wasn't in yet for run {label}: these amounts are read with the chart's own check only. Quote them as usual.")
                for f, n in NAMES.items():
                    if "why" in r[f]:
                        lines.append(f"  {n}: NO FIGURE, {r[f]['why']}")
                        continue
                    days = ", ".join(f"{t.astimezone(MST):%a %-m/%-d} " + ("no reading" if d is None else span(d))
                                     for t, d in zip(ends[1:], r[f]["days"]))
                    lines.append(f"  {n}: {span(r[f]['total'])}. By report morning: {days}"
                                 + (f"\n    NOTE {r[f]['note']}" if r[f]["note"] else ""))
                lines.append(f"  For the brief: {brief(r)} ({label} run{', STALE' if age > STALE_H else ''}).")
                lines += ["  " + x for x in [snow_words(runs, site, ends, now)] if x]
                window = (first - t_used.date()).days, (last - first).days + 1
                charted, why = chart_start(runs, site, first, *window, (ends[0], ends[-1]), now)
                start = charted or alta_start(r, site, first, *window) or colorado_start(r, site, *window)
                heat = storm_temperature(runs, site, (ends[0], ends[-1]), now, *window)
                lines += ["  " + x for x in (split_check(r, site, *window, start, bool(charted)), start, why, heat, early and own_read(early, site, ends, t_used)) if x]
                lines.append("  Same mornings, earlier runs:")
                continue
            lines.append(f"    {label}: " + ", ".join(f"{n} {versus(r[f], used[f])}" for f, n in NAMES.items())
                + ("" if pt == at else f"; read at another point ({pt})") + "; no text page, the chart's own check only" * r["no_text"])
        if used and t_used - run_time(run) >= dt.timedelta(hours=24):
            break
    if used is None:
        raise ValueError("; ".join(passed))
    if lines[-1].endswith("earlier runs:"):
        lines.append("    none saved")
    return [f"{site} report mornings {first}..{last}: snow {clock(ends[0])} to {clock(ends[-1])} MST, "
            "Utah Snow Ensemble family means (pixel reading, unverified)", *lines]


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("site", metavar="SITE")
    ap.add_argument("first", metavar="FIRST", type=dt.date.fromisoformat, help="first report morning, YYYY-MM-DD")
    ap.add_argument("last", metavar="LAST", type=dt.date.fromisoformat, help="last report morning")
    ap.add_argument("--runs", type=pathlib.Path, help="a runs-<season> checkout instead of origin")
    a = ap.parse_args(argv)
    now = now or dt.datetime.now(dt.timezone.utc)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            runs, early = a.runs or pathlib.Path(tmp, "runs"), None
            if not a.runs and a.site in uf.SITES:
                fetch(uf.SITES[a.site], now.astimezone(MST).date(), runs)
                early = fetch_early(pathlib.Path(tmp, "early"))
            try:
                print("\n".join(report(runs, a.site, a.first, a.last, now, early)))
            except ValueError:
                words = snow_words(runs, a.site, edges(a.first, a.last), now) if a.last >= a.first else None
                if words and " to 1" in words:
                    print(words)
                raise
    except ValueError as e:
        print(f"no family total, {a.site} report mornings {a.first}..{a.last}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
