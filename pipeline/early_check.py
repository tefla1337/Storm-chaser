#!/usr/bin/env python3
"""The early check's gate and its overnight readings, in one command: python3 pipeline/early_check.py

Run first by the check at about 3:40 am MT (pipeline/SCAN-EARLY.md), from the repo root. The first line is the gate:
  STOP: <why>                     nothing to check, or too late. Nothing else is read; the run ends silently.
  CHECK: Colorado GO CABTP ...    one part per region with a call to check today; then the readings.
With --light (the small run half an hour before, SCAN-NOTES.md "The small run first") nothing is read after it, and a day no GO covers adds one line,
SKIP: and the 3:40 task's schedule without today's weekday, for that run to set. No SKIP line: the schedule is left alone and the full check runs.
The gate: a GO that covers today, in any region, by app_data.decisions(), the app's own reading of live/decisions.csv (each day belongs to its newest
row by `issued` and `time`, wherever it sits in the file), less any row stamped after now. A GO that names another best day
is checked, and the CHECK line says which day. It stops from LATE on, because Aybars has left by then, and when a /5am row is already logged today. /5am is that check's name in the log, whatever its clock (score_forecasts.py).

Readings, for the resorts the call names and, for a Colorado call, the three that share the I-70 drive (I70):
  gauge   SNOTEL (fetch_obs.py's stations, reader and smoothing): depth and water now against 4 pm, when the lifts close. The two are never turned
          into inches of new snow: depth settles, a gauge is not the resort's stake, and nothing here holds a tested ratio.
  Aspen   for Snowmass: the resort's own hourly sensors (aspen_stations.py). "New Snow" counts up until it is cleared (Snowmass at 7 am, the
          Highlands one about midday; read Dec 16 to 23 2026), so what fell since 4 pm is the newest reading less the 4 pm one; one that fell by
          more than half an inch was cleared, and is said so. A sensor, not the snow report.
  Copper  the date of the newest report in Copper's public feed. Its number is printed only if it is today's.
  alerts  the NWS's, on the drive and at the resorts (app_days.py), with the office's own amounts and road impacts. For a Snowmass or Highlands
          call also ASPEN_DRIVE, asked here only, so the app's own list of places stays as it is. "None" names every place that was asked.
  leave   when to be out of his door (LEAVE; the same table with its reasons: SCAN-EARLY.md, "When to leave"), or "now" once that is too close.
Not here: hourly snow still to come (flow latest/hours.md), avalanche.py, and the roads (road_now.py and app_drive.py: SCAN-EARLY.md step 4).
A reading that fails says so in its own line and stops nothing. Standard library only; writes nothing. --now rehearses the gate and the gauges
for a past morning, from what those stations show now; the rest can't be read back. Tests: test_early_check.py."""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_data as ad  # noqa: E402
import app_days as days  # noqa: E402
import aspen_stations as aspen  # noqa: E402
import fetch_obs as fo  # noqa: E402

MT, UTC, H = ad.MT, dt.timezone.utc, dt.timedelta(hours=1)
LATE = dt.time(5, 30)                    # he aims to be out of the door by about 5:15
I70 = ("CABTP", "CO070", "SCEC2")
COPPER = "https://api.coppercolorado.com/api/v1/dor/drupal/snow-reports?sort=date&direction=desc"
NAMES = {"CABTP": "Winter Park", "CO070": "Copper", "SCEC2": "A-Basin", "STORM": "Steamboat", "SMASS": "Snowmass", "CLN": "Alta",
         "JHRV": "Jackson", "GTFM": "Targhee"}
LEAVE = {**dict.fromkeys(I70, dt.time(5, 15)), **dict.fromkeys(("STORM", "SMASS"), dt.time(4, 15))}
SEND = dt.timedelta(minutes=10)          # from here to the message on his phone: a leave time closer than this is "now"
# With Vail Pass and Snowmass itself these reach every NWS forecast zone of the drive past Vail (COZ010, COZ008; api.weather.gov/points, Dec 23 2026).
ASPEN_DRIVE = {"Glenwood Canyon": (39.59, -107.19), "CO-82 at Basalt": (39.37, -107.03)}
ASPEN = (("snowmass", "Timbline", "Snowmass, Timberline"), ("snowmass", "Mid Alt", "Snowmass, mid-mountain"),
         ("highlands", "N.Woods", "Aspen Highlands, in the Bowl"))


NO_GO = "no GO covers today"
SKEW = dt.timedelta(minutes=15)   # a writer's clock a little ahead must not hide its GO


def without_today(now):
    """The 3:40 task's schedule with today's weekday taken out. Every other day stays in, so if the small run dies, the full check is back tomorrow."""
    return "CRON_TZ=America/Denver 40 3 * * " + ",".join(str(d) for d in range(7) if d != now.astimezone(MT).isoweekday() % 7)


def gate(main, now):
    """(why it stops or None, {region key: its call today}). now: aware."""
    t = now.astimezone(MT)
    calls = {k: c for k, v in ad.decisions(main, t.date(), now + SKEW).items() for c in v if c["from"] <= f"{t:%F}" <= c["to"] and c["call"] == "GO"}
    if not calls:
        return NO_GO, {}
    if t.time() >= LATE:
        return f"started too late ({t:%-H:%M})", {}
    if any(r["kind"] == "call" and r["issued"] == f"{t:%F}" and (r["writer"] or "").split("@")[0].endswith("/5am") and ad.stamp(r) <= now
           for r in ad.rows(main / "live" / "decisions.csv")):
        return "already done today", {}
    return None, calls


def said(k, c):
    best = f", best day {dt.date.fromisoformat(c['best']):%a %F}" if c.get("best") else ""
    return f"{ad.REGIONS[k]['name']} {c['call']} {' '.join([c['site'], *c['alt']]).strip()}{best}"


def leave(codes, now):
    """The line saying when to be out of his door in Denver for each of these resorts."""
    t, at = now.astimezone(MT), {}
    for c in (c for c in codes if c in LEAVE):
        gone = t + SEND > dt.datetime.combine(t.date(), LEAVE[c], MT)
        at.setdefault("now, " + f"{LEAVE[c]:%-H:%M} is too close or past" if gone else f"by {LEAVE[c]:%-H:%M}", []).append(NAMES[c])
    return "Leave Denver: " + "; ".join(f"{', '.join(v)} {k}" for k, v in at.items())


def in_play(calls):
    """{region key: [site codes]}, the call's own first."""
    return {k: list(dict.fromkeys([x for x in (c["site"], *c["alt"]) if x] + (list(I70) if k == "colorado" else []) or ad.REGIONS[k]["sites"])) for k, c in calls.items()}


def close(now):
    """The last 4 pm, Mountain time, aware."""
    t = now.astimezone(MT)
    return dt.datetime.combine(t.date() - dt.timedelta(t.hour < 16), dt.time(16), MT)


def gauge_rows(codes, now, get=fo.get_json):
    """[{site, name, ft, last, depth, water}] of the SNOTEL stations of these sites, change since 4 pm; last None: no reading in the last 4 hours. None: not read."""
    a, end = close(now), time.monotonic() + 90
    st = [(x["code"], s) for x in json.loads((HERE / "obs.json").read_text(encoding="utf-8"))["sites"] if x["code"] in codes for s in x["stations"]]
    if not st:
        return []
    ask = {"stationTriplets": ",".join(s["triplet"] for _, s in st)}
    raw = get("data", {**ask, "elements": "SNWD,PREC", "duration": "HOURLY", "periodRef": "END", "returnFlags": "false",
                       "beginDate": f"{a.date()} 00:00", "endDate": f"{now.astimezone(MT):%F} 23:00"}, "gauges", end)
    if not raw:
        return None
    got = fo.series(raw, "HOURLY")
    out = []
    for code, s in sorted(st, key=lambda x: codes.index(x[0])):
        x = {"site": code, "name": s["name"], "ft": s["elev_ft"], "last": None, "depth": None, "water": None}
        out.append(x)
        v = {el: [(t, p.get("value")) for p in got.get(s["triplet"], {}).get(el, []) if (t := fo.to_utc(p["date"], -8)) <= now] for el in ("SNWD", "PREC")}
        last = max((t for t, x_ in v["SNWD"] if x_ is not None), default=None)
        if not last or last < now - 4 * H:
            continue
        # as in obs.md: the median of the last three hours against that of the three around 4 pm, because the sensors jitter
        depth, water = (fo.diff(fo.value_at(v[el], last - H), fo.value_at(v[el], a), clamp=el == "PREC", nd=n) for el, n in (("SNWD", 0), ("PREC", 1)))
        x |= {"last": last, "depth": depth, "water": water}
    return out


def gauges(codes, now, get=fo.get_json):
    """A line per SNOTEL station of these sites."""
    rows = gauge_rows(codes, now, get)
    if rows is None:
        return ["- gauges not read"]
    if not rows:
        return ["- no gauge known for " + ", ".join(NAMES.get(c, c) for c in codes)]
    return [f"- {NAMES[x['site']]}, {x['name']} gauge {x['ft']:,} ft" + (f", 4 pm to {x['last'].astimezone(MT):%-I %p}".replace("AM", "am").replace("PM", "pm")
            + f": depth {fo.fmt(x['depth'], 0, True)}\", water {fo.fmt(x['water'], 1)}\"" if x["last"] else ": no reading in the last 4 hours") for x in rows]


def aspen_lines(now, get=aspen.fetch):
    """What fell on Aspen's own sensors since 4 pm. The pages print Mountain standard time (aspen_stations.py, "Clock")."""
    out, cells = [], {}
    clock = lambda t: t.astimezone(dt.timezone(dt.timedelta(hours=-7)))  # noqa: E731
    a = clock(close(now))
    for page, group, name in ASPEN:
        try:
            if page not in cells:
                cells[page] = aspen.parse(page, get(aspen.PAGES[page])[0])[0]
            v = {(d, h): float(x) for d, h, g, c, _, x in cells[page] if g == group and c == "New Snow" and x}
            hour = next((t for n in range(4) if ((t := clock(now) - n * H).strftime("%m/%d"), f"{t:%H}:00") in v), None)
            if hour is None or (f"{a:%m/%d}", f"{a:%H}:00") not in v:
                out.append(f"- {name}: no reading for 4 pm or the last 4 hours")
                continue
            new, old = v[f"{hour:%m/%d}", f"{hour:%H}:00"], v[f"{a:%m/%d}", f"{a:%H}:00"]
            out.append(f"- {name}, the resort's own sensor to {hour.astimezone(MT):%-I} {'am' if hour.astimezone(MT).hour < 12 else 'pm'}: " + (
                f"{max(new - old, 0):.1f}\" since 4 pm" if new >= old - 0.5 else f"cleared since 4 pm; {new:.1f}\" since then"))
        except Exception as e:  # noqa: BLE001  one page down leaves the other
            cells.setdefault(page, [])
            out.append(f"- {name}: not read ({type(e).__name__}: {e})")
    return out


def get_copper():
    with urllib.request.urlopen(COPPER, timeout=20) as r:
        return json.load(r)


def copper(now, get=get_copper):
    try:
        x = get()[0]
        if x["date"][:10] == f"{now.astimezone(MT):%F}":
            return [f"- Copper: report out, {x['amount']}\" in 24 hours, {x['overnight_amount']}\" since the lifts closed"]
        return [f"- Copper: not posted yet; the newest is {x['date'][:10]}'s, not to be quoted"]
    except Exception as e:  # noqa: BLE001
        return [f"- Copper: feed not read ({type(e).__name__})"]


def alert_rows(sites, now, get=days.get_alerts):
    """([app_days.alerts()'s rows for the regions in sites, each with "said": the office's WHAT and IMPACTS words], [the places with no answer, in words], {region: {place: point}} asked).
    sites: {region: [codes]}. Raises when nothing answered."""
    text = {}

    def keep(lat, lon):
        got = get(lat, lon)
        for p in got:
            if p.get("description"):
                text.setdefault((p["event"], ad.when(p.get("onset") or p["effective"]).astimezone(UTC)), {})[p["description"]] = 1
        return got
    at = days.av.sites()                 # {code: (name, the resort's own point)}
    where = {k: {c: (at[c][1]["lat"], at[c][1]["lon"]) for c in v if c in at} | (ASPEN_DRIVE if "SMASS" in v else {}) for k, v in sites.items()}
    found, missed = days.alerts(where, now, keep)
    rows = [x | {"said": " ".join(re.sub(r"\s+", " ", m[1]).strip() for d in text.get((x["event"], ad.when(x["from"])), ()) for k in ("WHAT", "IMPACTS")
                                  if (m := re.search(rf"\* {k}\.\.\.(.*?)(?=\n\s*\n|\n\* |\Z)", d, re.S)))} for x in found if x["region"] in sites]
    gaps = []
    for k, v in sites.items():
        gap = missed.get(k, [])
        if gap is True or (gap := gap + [c for c in v if c not in at]):
            gaps.append(f"any place in {ad.REGIONS[k]['name']}" if gap is True else ", ".join(NAMES.get(n, n) for n in gap))
    return rows, gaps, where


def alert_lines(sites, now, get=days.get_alerts):
    """The alerts of the regions in sites: {region: [codes]}, with the office's WHAT and IMPACTS words."""
    try:
        rows, gaps, where = alert_rows(sites, now, get)
    except Exception as e:  # noqa: BLE001
        return [f"- NWS alerts not read ({type(e).__name__})"]
    out = []
    for x in rows:
        a, b = (ad.when(x[k]).astimezone(MT) for k in ("from", "to"))
        out.append(f"- {x['event']}, {a:%a %-H:%M} to {b:%a %-H:%M}: {', '.join(x['on'] + [NAMES.get(c, c) for c in x['at']])}. {x['said']}")
    out += [f"- alerts not read for {g}" for g in gaps]
    return out or ["- none at " + ", ".join(NAMES.get(n, n) for k in sites for n in (*days.ROUTES[k]["points"], *where[k]))]


def main(argv=None, root=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", type=ad.when, help="rehearse a past morning, e.g. 2026-12-22T10:50Z: gate and gauges only. The hours still to come can't be replayed: "
                    "flow keeps no history")
    ap.add_argument("--light", action="store_true", help="the gate only, and on a day no GO covers the schedule that skips today's full check")
    a = ap.parse_args(argv)
    now = a.now or dt.datetime.now(UTC)
    why, calls = gate(root or HERE.parent, now)
    if why:
        print(f"STOP: {why}")
        if a.light and why == NO_GO:
            print(f"SKIP: {without_today(now)}")
        return 0
    sites = in_play(calls)
    every = [c for v in sites.values() for c in v]
    print("CHECK: " + "; ".join(f"{said(k, c)} (logged {c['issued']} {c['time']})" + (", NOT TODAY: say so in line 1" if c.get("best") and c["best"] != f"{now.astimezone(MT):%F}" else "")
                                 for k, c in calls.items()))
    if a.light:
        return 0
    if "colorado" in sites:
        print(leave(sites["colorado"], now))
    print(f"\nOvernight at the gauges, read {now.astimezone(MT):%-H:%M} MT (settled depth and water; not a snow report):")
    try:
        print("\n".join(gauges(every, now)))
    except Exception as e:  # noqa: BLE001
        print(f"- gauges not read ({type(e).__name__})")
    if a.now:
        return 0
    if "SMASS" in every:
        print("\n".join(aspen_lines(now)))
    if "CO070" in every:
        print("\nReports:\n" + "\n".join(copper(now)))
    print("\nNWS alerts:\n" + "\n".join(alert_lines(sites, now)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
