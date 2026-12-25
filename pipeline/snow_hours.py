#!/usr/bin/env python3
"""Snow by the hour at the day-trip resorts: HRRR with NBM beside it, for the current and the next ski day.

  snow_hours.py FLOW_CHECKOUT              (run by flow.yml on every check; needs pygrib and numpy)
  snow_hours.py SCRATCH --now 2026-12-22T12:30Z     (rebuilds the page as it could have stood then; never publish it)
Writes latest/hours.md and hours/ (the point values read, one small file a run, 2 days) into the checkout.

A forecast display. It reads no report, scores nothing and feeds no scorer. It writes nothing under runs/, rrfs/ or
shortrange/, so the season archive and the Utah RRFS test (research/PLAN.md section 11) are untouched. The readers are the
ones those jobs use: hrrr_archive_fetch.fetch_run (snowfall record only) and shortrange_save.nbm_hours, at the test's `resort`
points (shortrange_save.SITES).

SKI DAY D = 4 pm the day before to 4 pm on D, Mountain time (live/timing.csv's hours), cut at 5 am (where most of these
resorts' morning reports end, obs.json "reports"), 9 am and noon. The current one is today's until 4 pm, then tomorrow's. The cuts
are clock times turned into UTC, so the day of a clock change has 23 or 25 h.
WHICH RUN. A run counts once NOAA has posted the hours the page needs (the .idx file's Last-Modified). For each ski day and model:
the run that reaches furthest into the day, the newest of those that reach equally far. Hours before that run started come from
the newest 00/06/12/18z run that had started by then. Runs looked at: 00/06/12/18z (HRRR 48 h; NBM's hourly snow 48 h), and
the ones that start before a storm-morning decision (EARLY: 2, 3 and 4 am MT for HRRR, which
reaches 18 h; 2 and 4 am MT for NBM. The 2 am ones are for the early check at 3:40, SCAN-EARLY.md: up through the 4 pm close
77 to 86 and 41 to 46 min after their start, Dec 13 to 23 2026).
AMOUNTS. HRRR stores a run total, so an hour is the difference of two; NBM stores each hour. Over a missing HRRR hour the
difference spans two hours: it counts in a window that holds both and in neither window when it straddles a cut. A window
missing any hour is never printed as a total: it says how many hours it holds. A missing run is "missing", never 0.
NEXT: the page says when the next run that reaches as far should be up (NEXT_MIN after its start).
BIG GAP (the page's first line; fixed Dec 23 2026 before counting how often it fires). For each Colorado day-trip resort (HOURLY), HRRR's and
NBM's snow over one whole ski day, 4 pm to 4 pm, as printed (to 0.1"). The day is the next one still to be skied: today's until 9 am, then
tomorrow's. A gap is big at GAP_IN or more: 3", half the 6" day-trip bar, so one model alone could turn half a bar into a full one or into
nothing, and more than a skier would shrug off. Either model short of any hour of that day, or STALE: "can't compare", never "no gap". It says that
the two disagree, not which is right, and it moves no number.
STILL TO COME (fixed Dec 24 2026 before it was run on a real morning; for the early check's message, SCAN-EARLY.md). Midnight to 9 am only: per resort one line to
paste, then each model's own numbers. Hours count from the top of the hour the page is written in, to 9 am, to noon, and noon to 4 pm. Each model
is summed, then rounded to the nearest half inch; the line gives the two as a range. Noon to 4 pm is in it when either model has TELL_IN there.
Falling now: that first hour at QUIET_IN or more in both models, in neither, or "models disagree". TAPER, per model: the start of the first three hours in a row under
QUIET_IN each, unless TELL_AGAIN or more still falls after it by 4 pm (that is a lull). The two within 2 h: the later one; further apart: the
span. None before the hours held end, or before a missing hour: "past" the end of the last hour with snow.
After 4 pm each hour comes from the newest run that holds it: today's run is read on to its end (HRRR's 2 am one: 8 pm), an older run only
after that. Still snowing in that run's last hour, quiet in the older one: "past" that hour. Both models quiet from now on: "No real snow through 4 pm",
and when it starts if a model has TELL_AGAIN or more from 4 pm to midnight (its first hour there at QUIET_IN or more). A model that is STALE or short of any hour to 4 pm is left out
and the line says so: one model alone is never put as what will happen.
FAILURES. A listing, a read or an hour NOAA listed but did not give is named at the top of the page. If the page itself cannot be
built, hours.md says so and hours/page-failed stays behind, which check_freshness.py alarms on. The mark is made before anything is
fetched and cleared by a whole page, so a run stopped part-way leaves it too. Files are replaced whole; one that
cannot be parsed counts as not held and is read again.
STALE: the day's run started more than STALE_H ago. The longest healthy wait is 18z to 00z: about 8.3 h with hourly checks
(00z is posted through the next 4 pm about 80 min after it starts, read at the next hourly check). The page prints the time
each run goes stale, so a reader can tell when the job itself has stopped.
Only in SEASON months. Exit 1 if a download failed (the page is still written from what is held) or the page could not be built.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blend_archive_fetch as baf  # noqa: E402
import hrrr_archive_fetch as haf  # noqa: E402
import shortrange_save as srs  # noqa: E402

MT, UTC, H = ZoneInfo("America/Denver"), dt.timezone.utc, dt.timedelta(hours=1)
SITES = {"CABTP": "Winter Park", "CO070": "Copper", "SCEC2": "A-Basin", "STORM": "Steamboat summit", "SMASS": "Snowmass",
         "CLN": "Alta", "JHRV": "Jackson (Rendezvous Bowl)"}
HOURLY = ("CABTP", "CO070", "SCEC2", "STORM", "SMASS")   # the hour table: day-trip resorts only
MODELS = {"hrrr": "HRRR", "nbm": "NBM"}
EARLY = {"hrrr": (2, 3, 4), "nbm": (2, 4)}   # local start hours; why: pipeline/README.md, "Snow by the hour"
STALE_H = 10
GAP_IN = 3.0
QUIET_IN, TELL_AGAIN, TELL_IN = 0.1, 0.5, 1.0   # inches: an hour's; before 4 pm; noon to 4 pm ("STILL TO COME")
SEASON = (11, 12, 1, 2, 3, 4, 5)
# minutes from a run's start until NOAA had posted its hours through the current ski day's close, and through the next one's:
# the longest of 10 runs of each start hour used, Dec 13 to 22 2026
NEXT_MIN = {"hrrr": (88, 116), "nbm": (72, 74)}
CUTS = ((-1, 16, 5), (0, 5, 9), (0, 9, 12), (0, 12, 16))   # (days back, from hour, to hour)
BANNER = "# Snow by the hour at the day-trip resorts (generated)"
RECORD = ("How they have done (descriptions, not tests; `research/backtest.md`, \"Short range against NBM, same time\" and \"Short range: "
          "HRRR at the gauges, the Collins stake and the resorts\"): at A-Basin and Copper HRRR's 24 h snow sat farther from the report than the "
          "same hour's NBM, the morning before, on days either said 3\"+; and on HRRR's bigger days its snow ran high at Steamboat, A-Basin "
          "and Copper pooled; the same hour's NBM ran high on its bigger days too. That NBM was v4.x; today's is v5.x. "
          "Winter Park and Snowmass are not in those counts. Neither section tests the hours within a day.")


def utc(day, hour):
    """A Mountain clock hour as naive UTC."""
    return dt.datetime(day.year, day.month, day.day, hour, tzinfo=MT).astimezone(UTC).replace(tzinfo=None)


def local(t):
    return t.replace(tzinfo=UTC).astimezone(MT)


def ski_days(now):
    t = local(now)
    d = t.date() + dt.timedelta(1 if t.hour >= 16 else 0)
    return [d, d + dt.timedelta(1)]


def windows(day):
    """[(start, end)] of a ski day's windows, naive UTC."""
    return [(utc(day + dt.timedelta(back), a), utc(day, b)) for back, a, b in CUTS]


def length(model, run):
    return 48 if model == "nbm" or run.hour % 6 == 0 else 18


def looked_at(model, run):
    return run.hour % 6 == 0 or local(run).hour in EARLY[model]


def candidates(model, now):
    """Runs the page may use, newest first: from the last 00/06/12/18z run at or before the current ski day's start."""
    r, floor, out = now.replace(minute=0, second=0, microsecond=0), windows(ski_days(now)[0])[0][0] - 6 * H, []
    while r > floor:
        if looked_at(model, r):
            out.append(r)
        r -= H
    return out


# ------------------------------------------------------------------ which run fills which hours
def choose(held, a, b):
    """[(run, start, end)] in time order covering what can be covered of a..b. held: {run: leads available}."""
    def reach(r):
        return min(max((r + h * H for h in held[r]), default=r), b)
    runs = [r for r in held if reach(r) > max(r, a)]
    if not runs:
        return []
    main = max(runs, key=lambda r: (reach(r), r))
    out, t = [(main, max(main, a), reach(main))], a
    earlier = []
    while t < main:
        r = max((r for r in runs if r.hour % 6 == 0 and r <= t and r + ((t - r) // H + 1) * H <= reach(r)), default=None)
        if r is not None:
            if earlier and earlier[-1][0] == r and earlier[-1][2] == t:
                earlier[-1] = (r, earlier[-1][1], t + H)
            else:
                earlier.append((r, t, t + H))
        t += H
    return earlier + out


def leads(model, run, s, e):
    """Leads whose records give the hours s..e of a run: NBM an hour each, HRRR also the total at s."""
    a, b = (s - run) // H, (e - run) // H
    return [h for h in range(a + (model == "nbm"), b + 1) if h > 0]


def steps(model, run, s, e, snow, site):
    """[(start, end, inches)] a run holds for a site inside s..e. HRRR over a missing hour: one step of two hours or more."""
    vals = {int(h): v[site] for h, v in snow.items() if v.get(site) is not None}
    if model == "nbm":
        got = [(run + (h - 1) * H, run + h * H, v) for h, v in vals.items()]
    else:
        vals[0] = 0.0
        ks = sorted(vals)
        tol = haf.NEG_TOL["asnow"] / 25.4   # a run total may dip by a packing step; a larger fall is a bad record
        got = [(run + p * H, run + q * H, max(vals[q] - vals[p], 0.0)) for p, q in zip(ks, ks[1:]) if vals[q] - vals[p] >= -tol]
    return sorted(x for x in got if x[0] >= s and x[1] <= e)


def window(st, a, b):
    """(inches, hours held, hours wanted) from the steps lying wholly inside a..b."""
    mine = [x for x in st if x[0] >= a and x[1] <= b]
    return sum(x[2] for x in mine), sum((x[1] - x[0]) // H for x in mine), (b - a) // H


def heaviest(st, a, b):
    """(start, end, inches) of the three hours in a row with the most snow in a..b (the first on a tie); None if no such
    three are held or none reaches 0.1"."""
    by = {x[0]: x[2] for x in st if x[1] - x[0] == H and a <= x[0] and x[1] <= b}
    best = None
    for t in sorted(by):
        if t + H in by and t + 2 * H in by:
            v = by[t] + by[t + H] + by[t + 2 * H]
            if v >= 0.1 and (best is None or v > best[2] + 1e-9):
                best = (t, t + 3 * H, v)
    return best


# ------------------------------------------------------------------ NOAA
def posted(client, model, run, now):
    """{lead: posting time} of a run's hourly files up by `now`, from one bucket listing."""
    if model == "hrrr":
        prefix, pat = f"hrrr.{run:%Y%m%d}/conus/hrrr.t{run:%H}z.wrfsfcf", r"wrfsfcf(\d+)\.grib2\.idx$"
    else:
        prefix, pat = f"blend.{run:%Y%m%d}/{run:%H}/core/blend.t{run:%H}z.core.f0", r"\.f(\d+)\.co\.grib2\.idx$"
    text = client.get(f"?list-type=2&max-keys=1000&prefix={prefix}").decode()
    out = {}
    for key, when in re.findall(r"<Key>([^<]*)</Key><LastModified>([^<]*)<", text):
        m, t = re.search(pat, key), dt.datetime.strptime(when[:19], "%Y-%m-%dT%H:%M:%S")
        if m and 1 <= int(m[1]) <= length(model, run) and t <= now:
            out[int(m[1])] = t
    return out


def read_hrrr(client, grid, run, todo, want_cells):
    """({lead: {site: run-total inches}}, notes, {site: cell height ft} or None)."""
    _, detail, rows, hgt, _ = haf.fetch_run(client, "hrrr", run, grid, leads=todo, variables=("asnow",), want_hgt=want_cells)
    out = {}
    for _, code, h, _, _, mm in rows:
        if mm != "":
            out.setdefault(int(h), {})[code] = round(float(mm) / 25.4, 4)
    return out, detail, hgt and {c: round(v[(0, 0)] / 0.3048) for c, v in hgt["values"].items()}


def read_nbm(client, grid, run, todo, want_cells):
    got, notes = srs.nbm_hours(client, grid, run, [(h - 1, h) for h in todo])
    return {b: {c: round(x, 4) for c, x in v.items()} for (_, b), v in got.items()}, "; ".join(notes), None


def points():
    return [{**p, "code": p["code"].split("/")[0]} for p in srs.points() if p["code"].endswith("/resort")]


def sources():
    pts = points()
    return {"hrrr": (baf.Client(threads=4, retries=3, base=haf.SOURCES["hrrr"]["base"]), haf.Grid(pts), read_hrrr),
            "nbm": (baf.Client(threads=4, retries=3), baf.Grid(pts), read_nbm)}


def name(model, run):
    return f"{model}-{run:%Y%m%d%H}.json"


def read_json(path):
    """A stored JSON file, or {} if it is absent or cannot be parsed (cut short)."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except ValueError as e:
        print(f"::warning::snow_hours: {path.name} cannot be read, taken as not held: {e}")
        return {}


def put(path, text):
    """Replace a file whole: a stop part-way leaves the old one."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def load(root):
    """{model: {run: stored file}}"""
    out = {m: {} for m in MODELS}
    for f in sorted((root / "hours").glob("*-*.json")):
        m, stamp = f.stem.split("-")
        if x := read_json(f):
            out[m][dt.datetime.strptime(stamp, "%Y%m%d%H")] = x
    return out


def fetch(root, now, src):
    """Read what the page needs and does not hold. Returns {model: the runs not read, or not in full}."""
    failed, d = {}, root / "hours"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*-*.json"):
        if dt.datetime.strptime(f.stem.split("-")[1], "%Y%m%d%H") < now - 48 * H:
            f.unlink()
    for f in d.glob("*.tmp"):
        f.unlink()
    store, cells_path = load(root), d / "cells.json"
    cells = read_json(cells_path)
    for model, (client, grid, read) in src.items():
        up = {}
        for run in candidates(model, now):
            up[run] = {int(h) for h in store[model].get(run, {}).get("snow", {})}
            try:
                up[run] |= set(posted(client, model, run, now))
            except baf.NotFound:
                pass
            except Exception as e:
                failed.setdefault(model, set()).add(run)
                print(f"::warning::snow_hours: listing {model} {run:%Y%m%d%H}: {type(e).__name__}: {e}")
        need = {}
        for day in ski_days(now):
            w = windows(day)
            for run, s, e in choose(up, w[0][0], w[-1][1]):
                need.setdefault(run, set()).update(h for h in leads(model, run, s, e) if h in up[run])
        (_, four), (_, end) = (windows(day)[-1] for day in ski_days(now))
        if local(now).hour < 9 and (seg := choose(up, windows(ski_days(now)[0])[0][0], four)):   # "STILL TO COME": today's run, on to its end
            need[seg[-1][0]].update(h for h in up[seg[-1][0]] if four < seg[-1][0] + h * H <= end)
        for run in sorted(need, reverse=True):
            have = store[model].get(run, {"snow": {}})
            todo = sorted(h for h in need[run] if str(h) not in have["snow"])
            if not todo:
                continue
            b0 = client.bytes
            try:
                got, notes, ft = read(client, grid, run, todo, model not in cells)
            except Exception as e:   # nothing stored for these hours; the next check asks again
                failed.setdefault(model, set()).add(run)
                print(f"::warning::snow_hours: {model} {run:%Y%m%d%H}: {type(e).__name__}: {e}")
                continue
            print(f"snow_hours: {model} {run:%Y%m%d%H} hours={len(got)} of {len(todo)} MB={(client.bytes - b0) / 1e6:.1f}"
                  + (f" ({notes[:300]})" if notes else ""), flush=True)
            if set(todo) - set(got):   # hours NOAA lists but did not give
                failed.setdefault(model, set()).add(run)
            if ft:
                cells[model] = ft
                put(cells_path, json.dumps(cells, sort_keys=True) + "\n")
            if got:
                have["snow"].update({str(h): v for h, v in got.items()})
                have["read"] = f"{now:%Y-%m-%dT%H:%MZ}"
                put(d / name(model, run), json.dumps(have, sort_keys=True) + "\n")
                store[model][run] = have
    return failed


# ------------------------------------------------------------------ the page
def clock(t):
    x = local(t)
    return f"{x.hour % 12 or 12} {'am' if x.hour < 12 else 'pm'}"


def when(t):
    x = local(t)
    return f"{x:%a} {x.month}/{x.day} {x.hour % 12 or 12}:{x:%M} {'am' if x.hour < 12 else 'pm'}"


def cell(st, a, b):
    v, held, want = window(st, a, b)
    return f"{v:.1f}" if held == want else "missing" if held == 0 else f"part: {v:.1f} in {held} of {want} h"


def day_steps(model, runs, day):
    """(segments, {site: steps}) of one model for a ski day, from the stored runs."""
    w = windows(day)
    seg = choose({r: {int(h) for h in x["snow"]} for r, x in runs.items()}, w[0][0], w[-1][1])
    return seg, {s: [x for r, a, b in seg for x in steps(model, r, a, b, runs[r]["snow"], s)] for s in SITES}


def nbm_heights(root):
    """{site: ft} of NBM's cells from the newest stored nbm.md read (fetch_nbm.py), where it read the same point."""
    files, want = sorted((root / "runs" / "nbm").glob("*.json")), {p["code"]: (p["lat"], p["lon"]) for p in points()}
    sites = read_json(files[-1]).get("sites", {}) if files else {}
    return {c: x["grid_elev_ft"] for c, x in sites.items() if x.get("grid_elev_ft") and x.get("point")
            and (x["point"]["lat"], x["point"]["lon"]) == want.get(c)}


def next_run(model, run, end, k):
    """(start, when it should be up) of the next run looked at that reaches as far as this one does. k: 0 the current ski day,
    1 the next."""
    r = run + H
    while not (looked_at(model, r) and r + length(model, r) * H >= end):
        r += H
    return r, r + dt.timedelta(minutes=NEXT_MIN[model][k])


def run_line(model, seg, runs, day, now, k):
    if not seg:
        return f"- {MODELS[model]}: **missing**, no run read for this day."
    run, _, end = seg[-1]
    close, limit = windows(day)[-1][1], run + STALE_H * H
    line = (f"- {MODELS[model]}: {'**STALE** ' if now > limit else ''}{run:%H}z run (started {when(run)}), read "
            f"{when(dt.datetime.strptime(runs[run]['read'], '%Y-%m-%dT%H:%MZ'))}; stale after {when(limit)}")
    if end < close:
        line += f"; **ends {when(end)}, before the lifts close**"
    if len(seg) > 1:
        line += "; hours before it started from the " + ", ".join(dict.fromkeys(f"{r:%H}z" for r, _, _ in seg[:-1])) + " run" + "s" * (len(seg) > 2)
    r, up = next_run(model, run, end, k)
    return line + f". Newer run ({r:%H}z) due up by {when(up)}."


def gap_line(store, now):
    """The page's first line: where HRRR and NBM are far apart for the next ski day (header, "BIG GAP")."""
    day = ski_days(now)[1 if 9 <= local(now).hour < 16 else 0]
    w = windows(day)
    a, b, st, names, stale = w[0][0], w[-1][1], {}, [], []
    for m in MODELS:
        seg, st[m] = day_steps(m, store[m], day)
        run = f"{MODELS[m]} {f'{seg[-1][0]:%H}z' if seg else 'missing'}"
        if seg and now > seg[-1][0] + STALE_H * H:
            run += " STALE"
            stale.append(f"{MODELS[m]}'s run started over {STALE_H} h ago")
        names.append(run)
    big, small, cannot = [], [], []
    for s in HOURLY:
        got = {m: window(st[m][s], a, b) for m in MODELS}
        short = [f"{MODELS[m]} has {held} of {want} h" for m, (_, held, want) in got.items() if held != want]
        h, n = (round(got[m][0], 1) for m in MODELS)
        if short or stale:
            cannot.append(SITES[s] + (f" ({', '.join(short)})" if short else ""))
        elif round(abs(h - n), 1) >= GAP_IN:
            big.append(f'{SITES[s]} (HRRR {h:.1f}", NBM {n:.1f}")')
        else:
            small.append(SITES[s])
    said = [f'big gap ({GAP_IN:g}"+) at {", ".join(big)}'] if big else [f'no big gap ({GAP_IN:g}"+) at {", ".join(small)}'] if small else []
    said += [f"can't compare {', '.join(cannot)}" + (f": {' and '.join(stale)}" if stale else "")] if cannot else []
    return (f"**HRRR against NBM, {day:%a} {day.month}/{day.day} ski day (4 pm {local(a):%a} to 4 pm {local(b):%a}; {', '.join(names)}): "
            f"{'; '.join(said)}.** Information only: it doesn't say which is right.")


def half(x):
    return int(x * 2 + 0.5 + 1e-6) / 2


def inches(vals):
    """The models' amounts as one range, to the half inch."""
    lo, hi = half(min(vals)), half(max(vals))
    if hi == 0:
        return "under 0.5\"" if max(vals) >= 0.05 else "none"
    return f'about {hi:g}"' if lo == hi else f'{lo:g}–{hi:g}"'


def taper(st, a, close, end):
    """(hour, True) where a model's snow tapers from a on; (the end of its last hour with snow, False) if that is not in the hours held,
    or if it is still snowing at `end`, where today's run stops and an older one goes on."""
    by, t, last = {x[0]: x[2] for x in st if x[1] - x[0] == H}, a, a
    snows = lambda x: by[x] >= QUIET_IN - 1e-6   # noqa: E731
    while t in by:
        if all(x in by and not snows(x) for x in (t, t + H, t + 2 * H)) and sum(v for x, v in by.items() if t <= x < close) < TELL_AGAIN - 1e-6:
            return t, not (t == end and t > a and snows(t - H))
        t += H
        last = t if snows(t - H) else last
    return last, False


def evening(st, four, midnight):
    """The hour snow starts between 4 pm and midnight, if TELL_AGAIN or more falls there."""
    mine = [x for x in st if x[1] - x[0] == H and four <= x[0] < midnight]
    return min((x[0] for x in mine if x[2] >= QUIET_IN - 1e-6), default=None) if sum(x[2] for x in mine) >= TELL_AGAIN - 1e-6 else None


def taper_words(tapers, a, later):
    """later: {model: the hour snow starts after 4 pm, or None}"""
    day = lambda t: clock(t) + ("" if local(t).date() == local(a).date() else f" {local(t):%a}")   # noqa: E731
    (t0, _), (t1, sure) = min(tapers), max(tapers)
    if t1 == a and sure:
        starts = {m: t for m, t in later.items() if t is not None}
        who = "snow" if len(starts) == len(later) else f"{' and '.join(MODELS[m] for m in starts)} has snow"
        return "No real snow through 4 pm" + (f"; {who} from about {day(min(starts.values()))}" if starts else "")
    if not min(tapers)[1] and sure:
        return f"Tapers past {day(t0)}"
    if t1 - t0 <= 2 * H or not min(tapers)[1]:
        return f"Tapers {'about' if all(k for _, k in tapers) else 'past'} {day(t1)}"
    return f"Tapers {'any time from now' if t0 == a else day(t0)} to {'' if sure else 'past '}{day(t1)}"


def coming(store, now):
    """The numbers under "Still to come today": (the hour they count from, {site: None if not read, else {model: [this hour, by 9, by noon, noon to 4, taper()'s pair]}},
    {site: taper_words()}). Also what the GO-day page is made from (early_page.py), so the two always agree."""
    today, tomorrow = ski_days(now)
    a, (_, (_, nine), (_, noon), (_, four)) = now.replace(minute=0, second=0, microsecond=0), windows(today)
    st, ends_at, stale, out, ends = {}, {}, set(), {}, {}
    for m in MODELS:
        (seg, one), (_, two) = (day_steps(m, store[m], d) for d in (today, tomorrow))
        st[m] = {}
        for s in SITES:   # after 4 pm: today's run while it lasts, then the older one
            own = [x for x in steps(m, seg[-1][0], four, windows(tomorrow)[-1][1], store[m][seg[-1][0]]["snow"], s) if x[1] - x[0] == H] if seg else []
            ends_at[m, s] = max((x[1] for x in own), default=four)
            st[m][s] = sorted(one[s] + own + [x for x in two[s] if x[0] not in {y[0] for y in own}])
        if seg and now > seg[-1][0] + STALE_H * H:
            stale.add(m)
    for s in SITES:
        have = [m for m in MODELS if m not in stale and window(st[m][s], a, four)[1:] == ((four - a) // H,) * 2 and any(x[:2] == (a, a + H) for x in st[m][s])]
        out[s] = {m: [window(st[m][s], x, y)[0] for x, y in ((a, a + H), (a, nine), (a, noon), (noon, four))] + [taper(st[m][s], a, four, ends_at[m, s])] for m in have} or None
        ends[s] = taper_words([v[4] for v in out[s].values()], a, {m: evening(st[m][s], four, utc(tomorrow, 0)) for m in have}) if have else None
    return a, out, ends


def to_come(store, now):
    """The page's lines on the snow still to come today ("STILL TO COME")."""
    if local(now).hour >= 9:
        return []
    a, read, ends = coming(store, now)
    out = [f"## Still to come today, from {clock(a)}", "", "To paste, then each model's own. Rounded to the half inch; what each word means: `pipeline/snow_hours.py`, \"STILL TO COME\".",
           f"Snow between a gauge's last reading and {clock(a)} is in neither the gauge nor these numbers: an hour or two.", ""]
    for s, label in SITES.items():
        got = read[s]
        if not got:
            out.append(f"- **{label}:** not read.")
            continue
        have = list(got)
        first, by9, by12, after, _ = zip(*got.values())
        falls = {v >= QUIET_IN - 1e-6 for v in first}
        now_ = "Models disagree on snow now" if len(falls) > 1 else "Should still be snowing" if falls == {True} else "Little falling now"
        line = f"{now_}. " + (f"{inches(by9).capitalize()} more by 9, {inches(by12)} by noon" if max(by12) >= 0.05 else "No more by noon") + (f", another {inches(after)} by 4" if max(after) >= TELL_IN - 1e-6 else "") + f". {ends[s]}."
        if len(have) < 2:
            line = f"{MODELS[have[0]]} only, the other not read: {line}"
        out += [f"- **{label}:** {line}", "  - " + "; ".join(
            f"{MODELS[m]} {v[0]:.2f} this hour, {v[1]:.1f} by 9, {v[2]:.1f} by noon, {v[3]:.1f} noon to 4, tapers {'' if v[4][1] else 'past '}{when(v[4][0])}" for m, v in got.items())]
    return out + [""]


def page(root, now, rebuilt=False, failed=None):
    if local(now).month not in SEASON:
        return f"{BANNER}\n\nOff season: nothing is read from June to October. Written {when(now)} MT.\n"
    store = load(root)
    out = [BANNER, "", gap_line(store, now), ""]
    if rebuilt:
        out += [f"**A rebuild of how the page could have stood at {when(now)} MT, from runs posted by then. Not a live page.**", ""]
    out += [f"Written {when(now)} MT. The models' own snowfall in inches, a forecast only. **If this was written over 2 hours ago, or it is "
            "now past a \"newer run due up\" or \"stale after\" time below, dispatch the flow workflow once and read this again** "
            "(`playbook/method.md`, \"Live questions\").",
            "\"missing\" and \"part\" mean hours we do not have: never read them as no snow.", ""]
    if failed:
        out += ["**This check could not read everything it needed from NOAA: " + "; ".join(
            f"{MODELS[m]} {', '.join(f'{r:%H}z' for r in sorted(rs))}" for m, rs in failed.items())
            + ". What is below may rest on older runs.**", ""]
    out += [RECORD, "", "The 5 am cut is where the Copper, A-Basin, Steamboat and Jackson morning reports end (Alta's: 4 am MST; Winter Park and Snowmass "
            "state no hours; `pipeline/obs.json`): the first column is the one to set beside a resort's \"since the lifts closed\" number.", ""]
    out += to_come(store, now)
    for k, day in enumerate(ski_days(now)):
        w, seg, st = windows(day), {}, {}
        for m in MODELS:
            seg[m], st[m] = day_steps(m, store[m], day)
        a, b = w[0][0], w[-1][1]
        out += [f"## {'Current' if k == 0 else 'Next'} ski day: {day:%a} {day.month}/{day.day} (from 4 pm {local(a):%a})", ""]
        out += [run_line(m, seg[m], store[m], day, now, k) for m in MODELS]
        out += ["", "| Resort | Model | Lifts' close to report, 4 pm to 5 am | Report to first chair, 5 to 9 am | 9 am to noon | Noon to close, 4 pm | Heaviest three hours |",
                "|---|---|---|---|---|---|---|"]
        for s, label in SITES.items():
            for m in MODELS:
                top, (_, held, want) = heaviest(st[m][s], a, b), window(st[m][s], a, b)
                top = (f"{clock(top[0])} to {clock(top[1])}: {top[2]:.1f}" if top else "none reach 0.1") if held else "missing"
                out.append(f"| {label} | {MODELS[m]} | " + " | ".join(cell(st[m][s], x, y) for x, y in w) + " | "
                           + top + (f" (of the {held} h held)" if 0 < held < want else "") + " |")
        out += ["", "Each hour, HRRR / NBM (the hour starting at the time shown; 0.0 = under 0.05; – = missing):", "",
                "| MT | " + " | ".join(SITES[s] for s in HOURLY) + " |", "|---" * (len(HOURLY) + 1) + "|"]
        by = {m: {s: {x[0]: x[2] for x in st[m][s] if x[1] - x[0] == H} for s in HOURLY} for m in MODELS}
        t = a
        while t < b:
            out.append(f"| {local(t):%a} {clock(t)} | " + " | ".join(
                " / ".join(f"{by[m][s][t]:.1f}" if t in by[m][s] else "–" for m in MODELS) for s in HOURLY) + " |")
            t += H
        out.append("")
    cells = read_json(root / "hours" / "cells.json").get("hrrr", {})
    nbm, reports = nbm_heights(root), json.loads((HERE / "obs.json").read_text())["reports"]
    ft = lambda x: f"{x:,} ft" if x else "height unknown"   # noqa: E731
    out += ["## Points", "Each model is read at its cell nearest the resort's point (`research/hrrr_points.json`), not at the stake.", "",
            "| Resort | Snow stake | HRRR cell | NBM cell |", "|---|---|---|---|"]
    for s, label in SITES.items():
        stake = next(r for r in reports[s] if r.get("primary"))["stake_ft"]
        out.append(f"| {label} | {ft(stake)} | {ft(cells.get(s))} | {ft(nbm.get(s))} |")
    return "\n".join(out) + "\n"


def main(argv=None, now=None, src=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", type=pathlib.Path)
    ap.add_argument("--now", help="rebuild as of this UTC time (YYYY-MM-DDTHH:MMZ), into a scratch folder")
    a = ap.parse_args(argv)
    if a.now:
        now = dt.datetime.strptime(a.now, "%Y-%m-%dT%H:%MZ")
    now = now or dt.datetime.now(UTC).replace(tzinfo=None, second=0, microsecond=0)
    latest, flag = a.root / "latest" / "hours.md", a.root / "hours" / "page-failed"
    for f in (latest, flag):
        f.parent.mkdir(parents=True, exist_ok=True)
    flag.write_text("snow_hours.py did not finish hours.md\n")   # before the fetch; taken away once the page is written
    failed = fetch(a.root, now, src or sources()) if local(now).month in SEASON else {}
    try:
        put(latest, page(a.root, now, bool(a.now), failed))
        flag.unlink()
    except Exception as e:
        print(f"::warning::snow_hours: the page could not be written: {type(e).__name__}: {e}")
        put(latest, f"{BANNER}\n\n**MISSING: the check at {when(now)} MT could not build this page. Use the RRFS plume, `latest/nbm.md` and "
            "`latest/nws.md` instead.**\n")
        return 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
