#!/usr/bin/env python3
"""The overnight surprise alarm: on a morning no GO covers, did a Colorado mountain get a big night nobody called?

  python3 pipeline/surprise_check.py                       the hint, right after early_check.py says "STOP: no GO covers today". First line:
      STOP: <why>        nothing pointed at a surprise, or it can't be told. End silently.
      LOOK: <mountains>  read those stakes (SCAN-EARLY.md, "The surprise alarm"), then:
  python3 pipeline/surprise_check.py ring "Winter Park=6-7" Copper=none      what the eye read, one per mountain on the LOOK line. First line:
      RING: <mountains>  the one message goes out.
      STOP: <why>        no message.
  The hint's numbers wait in the temp folder for `ring`, a few minutes later. Either way `ring` adds a row a mountain to live/surprises.csv, which is how the trial is graded.
  --now 2026-12-16T10:40Z   a past morning: forecasts from NOAA's archive as they stood then, gauges as they read today. Prints only, writes nothing.

THE HINT (asked for by Aybars, Dec 28 2026; tested in research/PLAN.md section 81 and backtest.md, "Would a 4 am alarm"). The test's own numbers, live:
  evening  NBM's 12z run for 5 to 11 am the day before, then the average of HRRR's and NBM's 18z runs to 5 am. At the bar at any of the five, the morning
           was called, or could have been: no alarm. Our own call isn't read: one of 5 to 9 inches without a GO can still ring, so the message never says nobody called it.
  runs     NBM for the day (12z, 18z, to 5 pm), then the average of NBM's 00z and HRRR (00z to 1 am, then its 1 am run to 5 am).
  gauge    water since 5 am the day before to the newest hour by 2 am, the average of the test's SNOTEL gauges for the mountain.
  A mountain hints when runs reach two thirds of its bar OR its gauges GAUGE inches of water. On four past winters that pointed to 27 of 39 surprises on 68 nights:
  a figure counted after the test was read. By itself it is wrong 6 nights in 10, so it never wakes anyone.
  rest     still to come, 4 am to noon: the average of HRRR's 1 am run and NBM's 00z. Noon because he skis about 9 to 1. Never part of a hint.
THE RING: the low end of the stake, as read by eye, at LESS inches under the mountain's bar or more: snow settles, and an hour or more is still to fall. The stake has never
  been tested against a report. Not readable, not read: no ring. One mountain is enough.
  Since Dec 29 2026 ("Keep it 6" but weigh the potential for what is supposed to continue falling", Aybars) it also rings on less, when the low end and `rest` together make the bar.
  Never under FLOOR of the bar on the stake (4"; 6.7" at Snowmass), Claude's choice: a night that is mostly forecast doesn't wake anyone. `rest` counts to the nearest half inch, as the message says it. `rest` not read: the old line.
  On four past winters, the reports standing in for stakes, that is four more wake-ups beside 31, all at Steamboat (backtest.md, "Would a 4 am alarm").
  More to come only ever lowers the line. Little to come never raises it: the message says so, and he decides.
BAR: 6 inches, his for a drive, Steamboat too (Dec 29 2026: he kept 6 over 10 there); 10 at Snowmass, whose stake on his page is Highlands'.
A part that can't be read says so and never counts as a hint; with no evening number at all it can't be told what was called, and the answer is STOP.
Needs numpy and pygrib. Tests: test_surprise_check.py."""
import argparse
import contextlib
import csv
import datetime as dt
import json
import math
import pathlib
import statistics as st
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

MT, UTC, H = ZoneInfo("America/Denver"), dt.timezone.utc, dt.timedelta(hours=1)
SITES = {"CABTP": "Winter Park", "CO070": "Copper", "SCEC2": "A-Basin", "STORM": "Steamboat", "SMASS": "Snowmass"}
BAR = dict.fromkeys(SITES, 6.0) | {"SMASS": 10.0}
GAUGES = {"CABTP": (335, 1186, 970), "CO070": (415, 485, 531), "SCEC2": (505, 602, 935), "STORM": (825, 709, 457), "SMASS": (669, 737, 1101, 542)}   # research/report_hours.py's
SHARE, GAUGE, LESS, FLOOR = 2 / 3, 0.35, 1.0, 2 / 3
SEASON = (11, 12, 1, 2, 3, 4)
FIRST, LAST = dt.time(3), dt.time(5)         # Mountain: the message is no use after he would have had to leave
LATER = ("to4_hrrr", "noon_hrrr", "rest_nbm")   # read by themselves, so a failed file here never costs the hint
LOG = HERE.parent / "live" / "surprises.csv"
FIELDS = ("morning", "resort", "evening", "runs", "gauge", "rest", "stake_low", "stake_high", "rang", "read_at")


def total(*x):
    return None if any(v is None for v in x) else sum(x)


def wanted(end):
    """[(name, model, run, first lead, last lead)] of the forecast pieces for the report that ends at `end` (aware UTC), and for the hours from 4 am to noon."""
    mid = end.replace(hour=0)
    n, one = int((end - mid) / H), end - 4 * H
    k = int((one - mid) / H)
    return [("day1", "nbm", mid - 12 * H, 1, 6), ("day2", "nbm", mid - 6 * H, 1, 6), ("eve_nbm", "nbm", mid - 6 * H, 1, 6 + n), ("eve_hrrr", "hrrr", mid - 6 * H, 0, 6 + n),
            ("night_nbm", "nbm", mid, 1, n), ("night_hrrr", "hrrr", mid, 0, k), ("last_hrrr", "hrrr", one, 0, 4),
            ("to4_hrrr", "hrrr", one, 0, 3), ("noon_hrrr", "hrrr", one, 0, 11), ("rest_nbm", "nbm", mid, n, n + 7)]


def forecasts(end, src=None):
    """{name: {site: inches or None}} and what couldn't be read."""
    import snow_hours as sh
    src, got, gaps = src or sh.sources(), {}, []
    need = {}
    for name, model, run, a, b in wanted(end):
        need.setdefault((model, run, name in LATER), set()).update(range(a, b + 1) if model == "nbm" else {b})
    for (model, run, later), leads in need.items():
        client, grid, read = src[model]
        for go in (1, 2):                            # a cut transfer passes on the second try (Dec 1 2026, in the rehearsal)
            try:
                got[model, run, later] = read(client, grid, run.replace(tzinfo=None), sorted(leads), False)[0]
                break
            except Exception as e:  # noqa: BLE001  the other pieces may still tell
                got[model, run, later] = {}
                if go == 2:
                    gaps.append(f"{model} {run:%HZ} {type(e).__name__}")
    out = {}
    for name, model, run, a, b in wanted(end):
        x = got[model, run, name in LATER]
        miss = [h for h in (range(a, b + 1) if model == "nbm" else (b,)) if h not in x]
        if miss and not any(g.startswith(f"{model} {run:%HZ}") for g in gaps):
            gaps.append(f"{model} {run:%HZ} hours {miss}")
        out[name] = {c: total(*(x.get(h, {}).get(c) for h in range(a, b + 1))) if model == "nbm" else x.get(b, {}).get(c) for c in SITES}
    return out, list(dict.fromkeys(gaps))


def gauge_water(end, now, get=None):
    """{site: inches of water since 24 h before `end`, to the newest hour by 3 h before it, or None}."""
    import fetch_obs as fo
    a, b = end - 24 * H, end - 3 * H
    try:
        raw = (get or fo.get_json)("data", {"stationTriplets": ",".join(f"{g}:CO:SNTL" for x in GAUGES.values() for g in x), "elements": "PREC", "duration": "HOURLY", "periodRef": "END",
                                            "returnFlags": "false", "beginDate": f"{(a - 12 * H).date()} 00:00", "endDate": f"{end.date()} 23:00"}, "gauges", time.monotonic() + 60)
    except Exception:  # noqa: BLE001
        raw = None
    if not raw:
        return dict.fromkeys(SITES), ["gauges"]
    got, out = fo.series(raw, "HOURLY"), {}
    for c, ids in GAUGES.items():
        fell = []
        for g in ids:
            v = sorted((t, p["value"]) for p in got.get(f"{g}:CO:SNTL", {}).get("PREC", []) if p.get("value") is not None and (t := fo.to_utc(p["date"], -8)) <= min(b, now))
            start, late = [x for t, x in v if a - 2 * H <= t <= a], [x for t, x in v if t >= b - 3 * H]
            if start and late:                       # the middle of three hours at each end: the sensors jitter
                fell.append(max(st.median(late[-3:]) - st.median(start), 0))
        out[c] = round(st.mean(fell), 2) if fell else None
    return out, [f"gauges at {SITES[c]}" for c, v in out.items() if v is None]


def numbers(f, water):
    out = {}
    for c in SITES:
        x = {k: v[c] for k, v in f.items()}
        eve = None if x["eve_nbm"] is None or x["eve_hrrr"] is None else (x["eve_nbm"] + x["eve_hrrr"]) / 2
        h = total(x["night_hrrr"], x["last_hrrr"])
        night = None if h is None or x["night_nbm"] is None else (h + x["night_nbm"]) / 2
        out[c] = {"evening": total(x["day1"], eve), "runs": total(x["day1"], x["day2"], night), "gauge": water[c],
                  "rest": None if None in (x["to4_hrrr"], x["noon_hrrr"], x["rest_nbm"]) else (max(x["noon_hrrr"] - x["to4_hrrr"], 0) + x["rest_nbm"]) / 2}
    return out


def hints(rows):
    return [c for c, x in rows.items() if x["runs"] is not None and x["runs"] >= SHARE * BAR[c] - 1e-9 or x["gauge"] is not None and x["gauge"] >= GAUGE * BAR[c] / 6 - 1e-9]


def half(x):
    return round(x * 2) / 2


def line_at(c, rest=None):
    """Inches the stake's low end must show to ring: LESS under the bar, or less with more to come, never under FLOOR of it."""
    return BAR[c] - LESS if rest is None else max(FLOOR * BAR[c], min(BAR[c] - LESS, BAR[c] - half(rest)))


def coming(rest):
    """For the message; nothing when it isn't known."""
    if rest is None:
        return "still to come: not read"
    return "little more due by noon" if half(rest) < 1 else f"about {half(rest):g}\" more due by noon"


def decide(rows):
    """(first line, the mountains whose stake is read)"""
    called = [f"{SITES[c]} {x['evening']:.1f}\"" for c, x in rows.items() if x["evening"] is not None and x["evening"] >= BAR[c]]
    if called:
        return "STOP: not a surprise, last evening's models had " + ", ".join(called), []
    if all(x["evening"] is None for x in rows.values()):
        return "STOP: last evening's models not read, so what was called can't be told", []
    look = hints(rows)
    return ("LOOK: " + ", ".join(f"{SITES[c]} (rings at {math.ceil(line_at(c, rows[c].get('rest')) * 10 - 1e-6) / 10:g}\" or more; {coming(rows[c].get('rest'))})" for c in look), look) if look else ("STOP: no sign of a surprise", [])


def heard(words):
    """{site: (low, high) or None} from "Winter Park=6-7", "Copper=5", "A-Basin=none"."""
    code, out = {v.lower(): k for k, v in SITES.items()}, {}
    for w in words:
        name, _, x = w.partition("=")
        c = code.get(name.strip().lower())
        if not c or not x:
            raise ValueError(f"not a mountain and a reading: {w}")
        if x.strip().lower() == "none":
            out[c] = None
            continue
        ends = [float(v) for v in x.replace('"', "").split("-")]
        if len(ends) > 2 or ends[0] > ends[-1] or not all(0 <= v <= 60 for v in ends):
            raise ValueError(f"not a reading: {w}")
        out[c] = ends[0], ends[-1]
    return out


def rings(stakes, rows=None):
    return [c for c, x in stakes.items() if x and x[0] >= line_at(c, (rows or {}).get(c, {}).get("rest")) - 1e-9]


def morning(now):
    t = now.astimezone(MT)
    return t, dt.datetime.combine(t.date(), dt.time(5), MT).astimezone(UTC)


def main(argv=None, log=LOG, keep=pathlib.Path(tempfile.gettempdir()) / "surprise-hint.json"):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", nargs="?", choices=("ring",))
    ap.add_argument("stakes", nargs="*")
    ap.add_argument("--now", type=lambda x: dt.datetime.fromisoformat(x.replace("Z", "+00:00")))
    a = ap.parse_args(argv)
    now = a.now or dt.datetime.now(UTC)
    t, end = morning(now)
    if a.what:
        got = heard(a.stakes)
        held = json.loads(keep.read_text()) if keep.exists() else {}
        rows = held.get("rows", {}) if held.get("day") == f"{t:%F}" else {}
        if set(got) - set(held.get("look", []) if rows else []):
            print("STOP: no hint this morning for " + ", ".join(SITES[c] for c in got))
            return 0
        woke = rings(got, rows) if t.time() < LAST else []
        if not a.now:
            new = not log.exists()
            with log.open("a", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                if new:
                    w.writerow(FIELDS)
                for c, x in got.items():
                    r = rows[c]
                    w.writerow([f"{t:%F}", SITES[c], *("" if r.get(k) is None else round(r[k], 2) for k in ("evening", "runs", "gauge", "rest")), *((f"{v:g}" for v in x) if x else ("", "")),
                                "yes" if c in woke else "no", f"{t:%H:%M}"])
        print("RING: " + ", ".join(f"{SITES[c]} {got[c][0]:g} to {got[c][1]:g}\" on {'Aspen Highlands' if c == 'SMASS' else 'the'} stake, {coming(rows[c].get('rest'))}" for c in woke) if woke else
              "STOP: " + ("too late" if t.time() >= LAST else "no stake shows it"))
        return 0
    if t.month not in SEASON:
        print("STOP: out of season")
        return 0
    if not FIRST <= t.time() < LAST:
        print(f"STOP: outside the alarm's hours ({t:%-H:%M})")
        return 0
    with contextlib.redirect_stdout(sys.stderr):              # the readers print their retries; the first line out is the answer
        f, gaps = forecasts(end)
        water, dry = gauge_water(end, now)
    rows = numbers(f, water)
    line, look = decide(rows)
    print(line)
    for c, x in rows.items():
        print(f"- {SITES[c]}: " + ", ".join(f"{k} " + ("not read" if x[k] is None else f"{x[k]:.2f}\" water" if k == "gauge" else f"{x[k]:.1f}\"") for k in ("evening", "runs", "gauge", "rest")))
    if gaps + dry:
        print("Not read: " + "; ".join(gaps + dry))
    if not a.now:
        keep.write_text(json.dumps({"day": f"{t:%F}", "look": look, "rows": rows}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
