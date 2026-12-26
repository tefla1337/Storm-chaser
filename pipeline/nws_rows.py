#!/usr/bin/env python3
"""Make the `nws` forecast-log rows from the NWS grid's own 6 h snow steps (no hand math, no text periods).

Run by the scan (pipeline/SCAN.md, Write step 4) after the day's own rows are appended and before issue_record.py:
  python3 pipeline/nws_rows.py [--flow DIR] [--write]
For each of today's (MT) system rows with report mornings it prints one `nws` row for the same site and mornings, and
with --write appends it to live/forecasts.csv. A window with no row gets its reason on stderr: then there is no row,
never one worked out by hand. A row already logged by this script today is not repeated. Reads the flow branch's
stored grids (runs/nws/*.json, written by fetch_nws.py) from origin, or from a checkout given with --flow.

A total for any stored site and report mornings, with no row of ours needed (SCAN.md §2; live questions in a chat):
  python3 pipeline/nws_rows.py --total SITE FIRST LAST     e.g. --total JHRV 2026-12-25 2026-12-27
prints the same number and note by the same rules, reads no forecast log and writes nothing; a refusal prints its reason
on stderr and exits 1. When a newer grid is stored but does not hold the whole window (its first steps are over), a second line says so and
gives that grid's total for the steps still to come, marked PARTIAL,
and says when it was issued inside the first of them. No row is ever made from it.
Where no one grid gives the total (most evenings, for a window that starts with tomorrow's report), it prints pieced()'s, marked PIECED: also never a row.

Rebuild of the text-period rows (once, by hand; never by the scan):
  python3 pipeline/nws_rows.py --rebuild DAY [DAY ...] [--write]
For each `nws` row the scan logged on DAY without this script's tag, the row the definition below gives for the same site
and mornings at that brief's issue instant (`issued_utc` in live/briefs/<DAY>.inputs.json), from flow and, where flow has
pruned them, the season archive (runs-<season>). Aybars, Dec 21 2026 (DECISIONS.md); rules fixed before any was scored:
- Only grids fetched by that instant: a fetch counts once the minute that names it is over. Never a later one, whatever it
  would fill. The refusals below are taken at that instant too; a refused window gets no row and its reason.
- Only the days score_forecasts.rebuilt_day allows, issued Dec 18-21 2026: the text-period rows. No other row is ever made
  after its day.
- Only rows of the morning scan (`writer` .../scan): the issue record holds no instant for any other run.
- The original stays as logged and uncounted; the new row is appended with the same `issued`. That date is an as-of date,
  so the note ends with score_forecasts.REBUILT, when it was made and as of which instant.

Definition (fixed Dec 21 2026, before any `nws` row was scored):
- Why not the text periods. A period's "New snow accumulation" is the total of every 6 h step the period touches, and
  periods change at 6 am/pm while steps change at 5 am/pm MST, so the steps from 5 am and from 5 pm are each printed in
  two periods. Inferred from the fit; no NWS text found says how the sentence is built. Checked on the 114 fetches stored
  Dec 17-22 2026, all four offices, many of them re-issues for the same storms. The cut: each site issue once (its first
  stored fetch), text and grid of the same issue, every "accumulation of A to B inches" after the first period. The range
  held the sum of the touched steps, within half an inch, in 959 of 959. The alternatives fail where a step only partly in
  the period held 1"+ (744 of them): a time-weighted share fits 523, only the steps wholly inside fit 111.
  In daylight time 6 am/pm MDT is a step edge (12Z/00Z), so the periods then share no step; the rule here stays the same.
- Report morning D = the four steps from 12Z on D-1 to 12Z on D (5 am to 5 am MST). snow_ml = the sum over the row's
  mornings, of steps stored to 0.1". No range: the grid is one number.
- Stake clocks (`pipeline/obs.json` "reports", report_mt). 12Z is the step edge nearest every stated report time, winter
  and summer: exact for the 5 am stakes in standard time; one hour late for Alta (04:00 MST all year) and for the
  5 am stakes in daylight time; Targhee (07:00) two hours early in standard time, one in daylight time. Not corrected.
  Winter Park and Snowmass state no report time: the 5 am window is assumed there, as in our own rows.
- One grid per row: the newest stored fetch, made before the read, that holds every step the row needs, so all its steps are one issue. Steps
  start with the one under way at the fetch, so from 11 am MST a row for tomorrow morning falls back to the last grid
  fetched before 11; an issue since then is missed.
- The step under way at the read is used whole. The stored grids always still hold it (no site blank in 114 fetches).
  For next-morning rows a grid issued inside the row's first step is the usual case: 17 of 32 site-days at a 10 am MST
  read, Dec 18-21 2026. Comparing the last issue made inside a step with the last one before it (each site and step
  once, same fetches), the value was the same in 113 of 122, but in only 6 of the 9 that held 1"+; the other three fell.
  A changed value may be a new total or only what is left: the grid doesn't say, so such a row can read low. Its note
  carries IN_STEP; how that mark is read: score_forecasts.py's header, "Expert and outside-model rows".
- The whole stored grid is used, not only the steps on latest/nws.md. Checked on the 114 fetches stored Dec 17-22 2026 (293
  site issues, all four offices): no blank step before a site's last snow step, which held all its 6 hours; no zero on a
  step at 30 F or colder with 0.03"+ of water; median snow-to-water ratios 14-16 past 72 h, 13-16 inside it (Riverton moved
  most, 13 to 16). In the API's own grids (all 8 sites, one read, Dec 21) every snow value after the step under way was issued
  for its own 6 h, to the last. Past 72 h neighbouring steps more often repeat the same snow and water (two to
  four in a row): coarser timing, not padding. Days 4-7 may be guidance no forecaster edited: NWS made Snow Amount
  operational in 2008 in 6 h periods out to 48 h only (its notice TIN 08-50); the current required range is not confirmed.
- Point: every step comes from one point, that of the newest stored fetch of the site by the read; an older grid read
  at another point is skipped, never a fall-back. The note names it ("point <lat> <lon>") when the grid stored one; without
  it the grid was stored before the points moved and read at the plume site. How the scorer shows it: its header, "Forecast point".
- Refused: a missing or blank step in the window, so one that runs past the grid's last whole snow step (6 to 8 days out:
  report mornings to issued+7 in 902 of 912 stored site grids, issued+6 in the rest); no stored grid for the site; a grid
  issued more than `stale_hours` before the read.
- The note starts with score_forecasts.GRID_STEPS, then issue time, cell height, the fetch used and the steps, so a row
  can be recomputed. The scorer counts an `nws` row only with that tag (its header, "Expert and outside-model rows").
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_nws as fn  # noqa: E402
import jackson_shadow as js  # noqa: E402
import score_forecasts as sf  # noqa: E402
from archive_storms import season_branch  # noqa: E402

LOG = HERE.parent / "live" / "forecasts.csv"
IN_STEP = "issued inside its first step"   # in the note when it was (header; read by score_forecasts.py's header rule)
_FLOW = json.loads((HERE / "flow.json").read_text())
CFG = _FLOW["nws"]
PLUME = {x["code"]: f"{x['lat']} {x['lon']}" for x in _FLOW["sites"]}   # a stored grid that names no point is at the plume site


def read_at(g, site):
    """The point a stored grid was read at, "lat lon": its own `point`, else the site's plume coordinates, so a grid
    stored before points were recorded and a later one at the same plume site count as the same point (PR 119 review)."""
    return sf.point_text(g) or PLUME.get(site, "")


def needed(first, last):
    """Start times of the 6 h steps behind report mornings first..last."""
    t0 = dt.datetime.combine(first, dt.time(12), dt.timezone.utc) - dt.timedelta(1)
    return [t0 + dt.timedelta(hours=6 * i) for i in range(4 * ((last - first).days + 1))]


def fetched_by(stem, now):
    """True if the fetch named `stem` (UTC, YYYYMMDDHHMM) was made by `now`: its minute is over."""
    return dt.datetime.strptime(stem + "+0000", "%Y%m%d%H%M%z") + dt.timedelta(minutes=1) <= now


def pick(snaps, site, first, last, now):
    """(fetch stem, grid, its value for each step) for one site and its report mornings at `now` (UTC); ValueError with
    the reason if there is none."""
    if last < first:
        raise ValueError("the last morning is before the first")
    steps = needed(first, last)
    why, at = "no stored grid for this site", None
    for stem, data in sorted(snaps, key=lambda s: s[0], reverse=True):
        g = (data.get("sites") or {}).get(site)
        if not g or not fetched_by(stem, now):   # no grid from after `now` ever makes or refuses a row
            continue
        at = read_at(g, site) if at is None else at
        if read_at(g, site) != at:
            continue
        age = fn.age_hours(now, g.get("update"))
        if age > CFG["stale_hours"]:
            if why.startswith("no stored grid for"):   # the newest one is already too old
                why = f"grid is STALE ({age:.0f} h old)"
            break
        why = "no current grid holds every step of these mornings"
        have = {fn.parse_time(r["t"]): r["snow_in"] for r in g["rows"]}
        xs = [have.get(t) for t in steps]
        if None not in xs:
            return stem, g, xs
    raise ValueError(why)


def pieced(snaps, site, first, last, now):
    """[(fetch stem, grid, value)] for each step, where pick() has none: the newest grid's, and for the steps over or under way
    before it begins, the newest older grid's that holds them. For the app and --total, never a row (header, "One grid per row").
    ValueError with the reason if the newest is stale, was read at another point than the one that fills in, or a step is missing."""
    if last < first:
        raise ValueError("the last morning is before the first")
    mine = [(s, d["sites"][site]) for s, d in sorted(snaps, key=lambda s: s[0], reverse=True)
            if (d.get("sites") or {}).get(site) and fetched_by(s, now)]
    if not mine:
        raise ValueError("no stored grid for this site")
    new = mine[0][1]
    age = fn.age_hours(now, new.get("update"))
    if age > CFG["stale_hours"]:
        raise ValueError(f"grid is STALE ({age:.0f} h old)")
    held = [(s, g, {fn.parse_time(r["t"]): r["snow_in"] for r in g["rows"]}) for s, g in mine if read_at(g, site) == read_at(new, site)]
    out = []
    for t in needed(first, last):
        s, g, have = next((x for x in held if t in x[2]), held[0]) if t < min(held[0][2], default=t) else held[0]
        if have.get(t) is None:
            raise ValueError("no stored grid holds every step of these mornings")
        out.append((s, g, have[t]))
    return out


def pieced_line(snaps, site, first, last, now):
    """(total, note) of pieced(), for --total."""
    got = pieced(snaps, site, first, last, now)
    parts, starts = [], needed(first, last)
    for s in dict.fromkeys(s for s, _, _ in got):
        xs = [(g, x) for q, g, x in got if q == s]
        mark = f" ({IN_STEP}, so that step may hold only what is left)" if fn.parse_time(xs[0][0]["update"]) >= starts[[q for q, _, _ in got].index(s)] else ""
        parts.append(f"{xs[0][0]['wfo']} grid issued {fn.mt(xs[0][0]['update'])}{mark}, fetch {s}Z: steps " + " ".join(f"{x:g}" for _, x in xs))
    return f"{sum(x for _, _, x in got):.1f}", "PIECED, each step from the newest NWS grid that holds it, never a row; " + "; ".join(parts)


def window(snaps, site, first, last, now):
    """(snow_ml, note) from pick()'s grid; ValueError with the reason if no row."""
    steps = needed(first, last)
    stem, g, xs = pick(snaps, site, first, last, now)
    cell = f"{g['elev_ft']} ft" if g.get("elev_ft") is not None else "height unknown"
    mark = f"; {IN_STEP}" if fn.parse_time(g["update"]) >= steps[0] else ""
    return f"{sum(xs):.1f}", (f"{sf.GRID_STEPS} NWS {g['wfo']} grid issued {fn.mt(g['update'])}{mark}; cell {cell}{sf.point_text(g) and f'; point {sf.point_text(g)}'}; "
                              f"fetch {stem}Z; steps " + " ".join(f"{x:g}" for x in xs))


def newer_line(snaps, site, first, last, now):
    """For --total only: when a newer issue than pick()'s grid is stored, the line that says so, with that grid's total for
    the steps it still holds (partial, never a row); None when pick() used the newest."""
    _, used, xs = pick(snaps, site, first, last, now)
    new = max(((s, d["sites"][site]) for s, d in snaps if (d.get("sites") or {}).get(site) and fetched_by(s, now)),
              key=lambda s: s[0])[1]
    if fn.parse_time(new["update"]) <= fn.parse_time(used["update"]):
        return None
    steps, have = needed(first, last), {fn.parse_time(r["t"]): r["snow_in"] for r in new["rows"]}
    left = [t for t in steps if t >= min(have, default=steps[-1] + dt.timedelta(hours=6))]
    vals = [have.get(t) for t in left]
    head = (f"  NOT THE NEWEST GRID: that total is from the {fn.mt(used['update'])} issue. The {fn.mt(new['update'])} issue "
            "does not hold the whole window")
    if not left or None in vals:
        return head + ", nor every step still to come: no partial total."
    mark = f"; {IN_STEP}, so that step may hold only what is left" if fn.parse_time(new["update"]) >= left[0] else ""
    return (f'{head}. PARTIAL, its last {len(left)} of {len(steps)} steps, from {fn.mt(left[0].isoformat())}: {sum(vals):.1f}" '
            f'(steps {" ".join(f"{x:g}" for x in vals)}{mark}); the older grid has {sum(xs[-len(left):]):.1f}" for those steps.')


def rows(log_rows, snaps, now):
    """(rows to add, reasons for the windows without one) for today's system rows."""
    today = now.astimezone(sf.MT).date().isoformat()
    mine = [r for r in log_rows if r["issued"] == today]
    done = {(r["site"], r["snow_from"], r["snow_to"]) for r in mine
            if r["source"] == "nws" and (r["note"] or "").startswith(sf.GRID_STEPS)}
    out, refused = [], []
    for r in mine:
        a, b = r.get("snow_from"), r.get("snow_to")
        if (r["source"] or "system") != "system" or not a or not b or (r["site"], a, b) in done:
            continue
        done.add((r["site"], a, b))
        try:
            ml, note = window(snaps, r["site"], dt.date.fromisoformat(a), dt.date.fromisoformat(b), now)
        except ValueError as e:
            refused.append(f"no nws row, {r['site']} {a}..{b}: {e}")
            continue
        out.append(row(today, r["site"], a, b, ml, note))
    return out, refused


def row(issued, site, a, b, ml, note):
    return {"issued": issued, "site": site, "start": a, "end": b, "snow_from": a, "snow_to": b, "source": "nws",
            "snow_ml": ml, "note": note}


def issue_instant(day):
    """The instant `day`'s brief was issued (its issue record); ValueError if there is none on that day."""
    p = LOG.parent / "briefs" / f"{day}.inputs.json"
    if not p.exists():
        raise ValueError(f"no issue record for {day}")
    asof = fn.parse_time(json.loads(p.read_text())["issued_utc"])
    if asof.astimezone(sf.MT).date() != day:
        raise ValueError(f"the issue record for {day} was written on another day ({asof:%Y-%m-%dT%H:%MZ})")
    return asof


def rebuild(log_rows, snaps, day, asof, now):
    """(rows to add, reasons for the rows left out) for the text-period `nws` rows issued on `day` (header, "Rebuild")."""
    if not sf.rebuilt_day(day):
        raise ValueError(f"{day} is not one of the days whose nws rows were summed from text periods")
    mine = [r for r in log_rows if r["issued"] == day.isoformat() and r["source"] == "nws"]
    done = {(r["site"], r["snow_from"], r["snow_to"]) for r in mine if (r["note"] or "").startswith(sf.GRID_STEPS)}
    out, refused = [], []
    for r in mine:
        a, b = r["snow_from"], r["snow_to"]
        what = f"not rebuilt, {day} {r['site']} {a}..{b}"
        if (r["note"] or "").startswith(sf.GRID_STEPS):
            continue
        if not (r["writer"] or "").endswith("/scan"):
            refused.append(f"{what}: written by {r['writer'] or 'an unnamed run'}, and the issue record holds only the "
                           "morning brief's instant")
            continue
        if (r["site"], a, b) in done:
            continue
        done.add((r["site"], a, b))
        try:
            ml, note = window(snaps, r["site"], dt.date.fromisoformat(a), dt.date.fromisoformat(b), asof)
        except ValueError as e:
            refused.append(f"{what}: {e}")
            continue
        out.append(row(day.isoformat(), r["site"], a, b, ml,
                       f"{note}; {sf.REBUILT} {now:%Y-%m-%dT%H:%MZ} as of the brief's issue {asof:%Y-%m-%dT%H:%M:%SZ} "
                       "from grids fetched by then; replaces a text-period sum"))
    return out, refused


def snaps_as_of(asof, flow=None):
    """Stored grids of asof's UTC day and the day before: a checkout, or origin's flow plus the season archive."""
    if flow:
        return js.snaps_from_dir(flow, asof.date(), "nws")
    archive = season_branch(asof.astimezone(sf.MT).date()).replace("storms-", "runs-", 1)
    return list({**dict(js.snaps_from_origin(asof.date(), "nws", archive)),
                 **dict(js.snaps_from_origin(asof.date(), "nws"))}.items())


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--flow", type=pathlib.Path, help="a flow checkout instead of origin")
    ap.add_argument("--write", action="store_true", help="append the rows to live/forecasts.csv")
    ap.add_argument("--total", nargs=3, metavar=("SITE", "FIRST", "LAST"),
                    help="only print the total for this site and these report mornings (YYYY-MM-DD); writes nothing")
    ap.add_argument("--rebuild", nargs="+", metavar="DAY", type=dt.date.fromisoformat,
                    help="remake these issue days' text-period nws rows as of their brief's issue (header, Rebuild)")
    a = ap.parse_args(argv)
    if a.total and a.rebuild:
        ap.error("--total and --rebuild are two jobs")
    if a.total:
        if a.write:
            ap.error("--total writes nothing; leave out --write")
        try:
            first, last = (dt.date.fromisoformat(x) for x in a.total[1:])
        except ValueError as e:
            ap.error(str(e))
    now = now or dt.datetime.now(dt.timezone.utc)
    day = now.date()   # UTC, as the fetches are named: that day's and the day before's are read
    if not a.rebuild:
        snaps = js.snaps_from_dir(a.flow, day, "nws") if a.flow else js.snaps_from_origin(day, "nws")
    if a.total:
        what = f"{a.total[0]} report mornings {first}..{last}"
        try:
            ml, note = window(snaps, a.total[0], first, last, now)
        except ValueError as e:
            try:
                ml, note = pieced_line(snaps, a.total[0], first, last, now)
            except ValueError:
                print(f"no NWS total, {what}: {e}", file=sys.stderr)
                return 1
            print(f'{what}: {ml}" ({note})')
            return 0
        print(f'{what}: {ml}" ({note})')
        newer = newer_line(snaps, a.total[0], first, last, now)
        if newer:
            print(newer)
        return 0
    lines = [ln for ln in LOG.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    head = next(csv.reader(lines[:1]))
    logged = list(csv.DictReader(lines))
    if a.rebuild:
        out, refused = [], []
        for d in sorted(set(a.rebuild)):
            try:
                asof = issue_instant(d)
                more, why = rebuild(logged, snaps_as_of(asof, a.flow), d, asof, now)
            except ValueError as e:
                ap.error(str(e))   # nothing is written for any day
            out, refused = out + more, refused + why
    else:
        out, refused = rows(logged, snaps, now)
    new = [[r.get(k, "") for k in head] for r in out]
    csv.writer(sys.stdout, lineterminator="\n").writerows(new)
    if a.write and new:
        with LOG.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(new)
    print("\n".join(refused + [f"{len(new)} nws row(s) {'appended' if a.write else 'made, not written'}"]), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
