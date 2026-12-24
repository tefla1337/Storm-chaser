#!/usr/bin/env python3
"""The early check's gate and its overnight readings, in one command: python3 pipeline/early_check.py

Run first by the check at about 3:40 am MT (pipeline/SCAN-EARLY.md), from the repo root. The first line is the gate:
  STOP: <why>                     nothing to check, or too late. Nothing else is read; the run ends silently.
  CHECK: Colorado GO CABTP ...    one part per region whose newest call covers today with a GO or a WATCH; then the readings.
The gate: app_data.decisions(), the app's own reading of live/decisions.csv (each day belongs to its newest row). It stops from LATE on, because
Aybars has left by then, and when a /5am row is already logged today. /5am is that check's name in the log, whatever its clock (score_forecasts.py).

Readings, for the resorts the call names and, for a Colorado call, the three that share the I-70 drive (I70):
  gauge   SNOTEL (fetch_obs.py's stations, reader and smoothing): depth and water now against 4 pm, when the lifts close. The two are never turned
          into inches of new snow: depth settles, a gauge is not the resort's stake, and nothing here holds a tested ratio.
  Aspen   for Snowmass: the resort's own hourly sensors (aspen_stations.py). "New Snow" counts up until it is cleared (Snowmass at 7 am, the
          Highlands one about midday; read Dec 16 to 23 2026), so what fell since 4 pm is the newest reading less the 4 pm one; one that fell by
          more than half an inch was cleared, and is said so. A sensor, not the snow report.
  Copper  the date of the newest report in Copper's public feed. Its number is printed only if it is today's.
  alerts  the NWS's, on the drive and at the resorts (app_days.py), with the office's own amounts and road impacts.
Not here: hourly snow still to come (flow latest/hours.md), avalanche.py, and any road status: no source for Colorado is open without a key.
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
ASPEN = (("snowmass", "Timbline", "Snowmass, Timberline"), ("snowmass", "Mid Alt", "Snowmass, mid-mountain"),
         ("highlands", "N.Woods", "Aspen Highlands, in the Bowl"))


def gate(main, now):
    """(why it stops or None, {region key: its call today}). now: aware."""
    t = now.astimezone(MT)
    calls = {k: c for k, v in ad.decisions(main, t.date()).items() for c in v if c["from"] <= f"{t:%F}" <= c["to"] and c["call"] in ("GO", "WATCH")}
    if not calls:
        return "no GO or WATCH covers today", {}
    if t.time() >= LATE:
        return f"started too late ({t:%-H:%M})", {}
    if any(r["kind"] == "call" and r["issued"] == f"{t:%F}" and r["writer"].split("@")[0].endswith("/5am") for r in ad.rows(main / "live" / "decisions.csv")):
        return "already done today", {}
    return None, calls


def in_play(calls):
    """{region key: [site codes]}, the call's own first."""
    return {k: list(dict.fromkeys([x for x in (c["site"], *c["alt"]) if x] + (list(I70) if k == "colorado" else []) or ad.REGIONS[k]["sites"])) for k, c in calls.items()}


def close(now):
    """The last 4 pm, Mountain time, aware."""
    t = now.astimezone(MT)
    return dt.datetime.combine(t.date() - dt.timedelta(t.hour < 16), dt.time(16), MT)


def gauges(codes, now, get=fo.get_json):
    """A line per SNOTEL station of these sites."""
    a, end = close(now), time.monotonic() + 90
    st = [(x["code"], s) for x in json.loads((HERE / "obs.json").read_text(encoding="utf-8"))["sites"] if x["code"] in codes for s in x["stations"]]
    ask = {"stationTriplets": ",".join(s["triplet"] for _, s in st)}
    raw = get("data", {**ask, "elements": "SNWD,PREC", "duration": "HOURLY", "periodRef": "END", "returnFlags": "false",
                       "beginDate": f"{a.date()} 00:00", "endDate": f"{now.astimezone(MT):%F} 23:00"}, "gauges", end)
    if not raw:
        return ["- gauges not read"]
    got = fo.series(raw, "HOURLY")
    out = []
    for code, s in sorted(st, key=lambda x: codes.index(x[0])):
        name = f"{NAMES[code]}, {s['name']} gauge {s['elev_ft']:,} ft"
        v = {el: [(t, p.get("value")) for p in got.get(s["triplet"], {}).get(el, []) if (t := fo.to_utc(p["date"], -8)) <= now] for el in ("SNWD", "PREC")}
        last = max((t for t, x in v["SNWD"] if x is not None), default=None)
        if not last or last < now - 4 * H:
            out.append(f"- {name}: no reading in the last 4 hours")
            continue
        # as in obs.md: the median of the last three hours against that of the three around 4 pm, because the sensors jitter
        depth, water = (fo.diff(fo.value_at(v[el], last - H), fo.value_at(v[el], a), clamp=el == "PREC", nd=n) for el, n in (("SNWD", 0), ("PREC", 1)))
        out.append(f"- {name}, 4 pm to {last.astimezone(MT):%-I %p}".replace("AM", "am").replace("PM", "pm")
                   + f": depth {fo.fmt(depth, 0, True)}\", water {fo.fmt(water, 1)}\"")
    return out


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
            out.append(f"- {name}, the resort's own sensor to {hour.hour} am: " + (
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


def alert_lines(sites, now, get=days.get_alerts):
    """The alerts of the regions in sites: {region: [codes]}, with the office's WHAT and IMPACTS words."""
    text = {}

    def keep(lat, lon):
        got = get(lat, lon)
        for p in got:
            if p.get("description"):
                text.setdefault((p["event"], ad.when(p.get("onset") or p["effective"]).astimezone(UTC)), {})[p["description"]] = 1
        return got
    at = days.av.sites()                 # {code: (name, the resort's own point)}
    where = {k: {c: (at[c][1]["lat"], at[c][1]["lon"]) for c in v} for k, v in sites.items()}
    try:
        found, missed = days.alerts(where, now, keep)
    except Exception as e:  # noqa: BLE001
        return [f"- NWS alerts not read ({type(e).__name__})"]
    out = []
    for x in (x for x in found if x["region"] in sites):
        a, b = (ad.when(x[k]).astimezone(MT) for k in ("from", "to"))
        said = " ".join(re.sub(r"\s+", " ", m[1]).strip() for d in text.get((x["event"], ad.when(x["from"])), ()) for k in ("WHAT", "IMPACTS")
                        if (m := re.search(rf"\* {k}\.\.\.(.*?)(?=\n\s*\n|\n\* |\Z)", d, re.S)))
        out.append(f"- {x['event']}, {a:%a %-H:%M} to {b:%a %-H:%M}: {', '.join(x['on'] + [NAMES[c] for c in x['at']])}. {said}")
    for k in (k for k in sites if k in missed):
        out.append("- alerts not read for " + (f"any place in {ad.REGIONS[k]['name']}" if missed[k] is True else ", ".join(NAMES.get(n, n) for n in missed[k])))
    return out or ["- none on the drive or at the resorts"]


def main(argv=None, root=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", type=ad.when, help="rehearse a past morning, e.g. 2026-12-22T10:50Z: gate and gauges only")
    a = ap.parse_args(argv)
    now = a.now or dt.datetime.now(UTC)
    why, calls = gate(root or HERE.parent, now)
    if why:
        print(f"STOP: {why}")
        return 0
    sites = in_play(calls)
    every = [c for v in sites.values() for c in v]
    print("CHECK: " + "; ".join(f"{ad.REGIONS[k]['name']} {c['call']} {' '.join([c['site'], *c['alt']]).strip()} (logged {c['issued']} {c['time']})" for k, c in calls.items()))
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
