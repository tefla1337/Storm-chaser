#!/usr/bin/env python3
"""Observations lane: SNOTEL snow depth, SWE, precipitation and temperature near each target.

Run by .github/workflows/obs.yml. Usage: fetch_obs.py <config.json> <archive_dir>

Layout on the `obs` branch:
  latest/obs.md            now / 24 h / 72 h / 7 d changes per station, plus daily new water for
                           the last 10 days (how much the base has been built or refreshed: P7)
  daily/<YYYY-MM-DD>.json  the day's last snapshot (keep_days), for verification and the season note

Source: NRCS AWDB REST API (wcc.sc.egov.usda.gov), public. Station depth is settled depth at the
station, not the resort's base. New water = change in accumulated precipitation (PREC), which keeps
counting when snow settles or melts; small negative jitter is clamped to 0.

Time limits (Dec 21 2026): a socket timeout only limits the wait for the next byte, so an answer that trickles in
held the job until its 10-minute limit cancelled it. Each try now has REQUEST_S in all, and every request, retry
and wait together has BUDGET_S (the rest of the job took 10 s or less through Dec 21). If the daily or the hourly
request finally fails, or its answer holds no reading (no daily PREC, no hourly SNWD), nothing is written: each
fills its own half of the page and snapshot, and a missing half would replace good numbers with blanks (Dec 20 2026
22:05Z). The station list only gives each station's UTC
offset, -8 at all 11 stations (checked Dec 21 2026) and the default without it, so it is asked for last and may fail.

Observer in town (Dec 25 2026): latest/town-observer.csv, one co-op observer's daily water and snow for Winter Park (obs.json
"town_observer"; what it is for: score_forecasts.py's header, "Observer in town"), from ACIS (data.rcc-acis.org, public, no key).
ACIS keeps every day, so each run asks once for the whole season so far and rewrites the file: a late or corrected reading comes in
by itself and there is no ledger to keep. One try of TOWN_S. Any failure is a warning: the file stays as it was and the rest runs.
"""
import csv
import datetime as dt
import json
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

API = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
UA = "storm-chaser obs (github.com/tefla1337/Storm-chaser); 3x daily, ~12 stations"
MT = ZoneInfo("America/Denver")
ELEMENTS = ("SNWD", "WTEQ", "PREC", "TOBS")
REQUEST_S = 90   # one try, from connecting to the last byte (a whole fetch normally takes 5-50 s)
BUDGET_S = 360   # all tries of all requests and the waits between them; obs.yml's job limit is 600 s
RETRY_WAIT_S = 15
ACIS = "https://data.rcc-acis.org/StnData"
TOWN_S = 30      # the observer's one try, before BUDGET_S starts
TOWN_FILE = "latest/town-observer.csv"


def within(seconds, fn):
    """fn()'s result, or TimeoutError after `seconds` whatever fn is stuck on. The stuck call is left on a daemon
    thread, which cannot keep the process from exiting."""
    box = {}

    def run():
        try:
            box["value"] = fn()
        except Exception as e:
            box["error"] = e

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(seconds)
    if "error" in box:
        raise box["error"]
    if "value" not in box:
        raise TimeoutError(f"no complete answer in {seconds:.0f} s")
    return box["value"]


def get_json(path, params, what, end, tries=3):
    """The parsed answer, or None. `what` names the request in the log; no try or wait goes past `end` (monotonic)."""
    req = urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(params)}",
                                 headers={"User-Agent": UA, "Accept": "application/json"})

    def fetch():
        with urllib.request.urlopen(req, timeout=REQUEST_S) as r:
            return json.load(r)

    for i in range(tries):
        left = end - time.monotonic()
        if left <= 0:
            print(f"  {what}: no time left for try {i + 1} of {tries}", flush=True)
            return None
        try:
            return within(min(REQUEST_S, left), fetch)
        except Exception as e:  # flush: a cancelled job loses buffered lines
            print(f"  {what}: try {i + 1} of {tries} failed: {type(e).__name__}: {e}", flush=True)
            if isinstance(e, urllib.error.HTTPError) and e.code < 500 and e.code != 429:
                return None
        if i + 1 < tries:
            time.sleep(max(0, min(RETRY_WAIT_S * (i + 1), end - time.monotonic())))
    return None


def series(payload, dur):
    """{triplet: {element: [(utc datetime, value)]}} from a /data response."""
    out = {}
    for st in payload or []:
        for d in st.get("data", []):
            el = d["stationElement"]["elementCode"]
            out.setdefault(st["stationTriplet"], {})[el] = d["values"]
    return out


def has_reading(data, el):
    """True when any station in a series() result has a non-null value for element `el`."""
    return any(p.get("value") is not None for st in data.values() for p in st.get(el, []))


def to_utc(stamp, tz_hours):
    fmt = "%Y-%m-%d %H:%M" if " " in stamp else "%Y-%m-%d"
    return dt.datetime.strptime(stamp, fmt).replace(tzinfo=dt.timezone(dt.timedelta(hours=tz_hours))).astimezone(dt.timezone.utc)


def value_at(points, when, tolerance_h=3, window_h=1.5):
    """Median of the readings within +-window_h of `when` (hourly gauges jitter by 0.1-0.3");
    falls back to the nearest reading within tolerance_h."""
    near = sorted(v for t, v in points if v is not None and abs((t - when).total_seconds()) / 3600 <= window_h)
    if near:
        return near[len(near) // 2]
    best = None
    for t, v in points:
        if v is None:
            continue
        gap = abs((t - when).total_seconds()) / 3600
        if gap <= tolerance_h and (best is None or gap < best[0]):
            best = (gap, v)
    return best[1] if best else None


def diff(a, b, clamp=False, nd=1):
    if a is None or b is None:
        return None
    d = round(a - b, nd)
    return max(d, 0.0) if clamp else d


def fmt(v, nd=0, sign=False):
    if v is None:
        return "–"
    if round(v, nd) == 0:
        return f"{0:.{nd}f}"
    return f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"


def daily_water(d_prec):
    """{date: new water} from end-of-day accumulated precipitation {date: value}. Only consecutive dates:
    an omitted date would otherwise fold two days into one (audit F-13). Small negative jitter -> 0."""
    days = sorted(d_prec)
    return {d: diff(d_prec[d], d_prec[p], clamp=True) for p, d in zip(days, days[1:])
            if d_prec[d] is not None and d_prec[p] is not None
            and dt.date.fromisoformat(d) - dt.date.fromisoformat(p) == dt.timedelta(days=1)}


def town_rows(payload):
    """[(date, water, water hour, snow, snow hour)] from an ACIS StnData answer, values as ACIS writes them ("0.15", "T", "M", "0.40A")."""
    return [(day, *(str(x).strip() for x in water), *(str(x).strip() for x in snow)) for day, water, snow in payload["data"]]


def town_observer(cfg, root, today):
    """Rewrite TOWN_FILE from ACIS (header, "Observer in town"). Never raises; never replaces a file with one of fewer readings."""
    t = cfg.get("town_observer")
    if not t:
        return
    try:
        body = {"sid": t["sid"], "sdate": t["first_day"], "edate": str(today), "meta": [],
                "elems": [{"name": "pcpn", "add": "t"}, {"name": "snow", "add": "t"}]}
        req = urllib.request.Request(ACIS, data=json.dumps(body).encode(),
                                     headers={"User-Agent": "snow-observations", "Content-Type": "application/json"})

        def fetch():
            with urllib.request.urlopen(req, timeout=TOWN_S) as r:
                return json.load(r)

        rows = town_rows(within(TOWN_S, fetch))
        p = root / TOWN_FILE

        def readings(rs):
            return sum(1 for r in rs if r[1] not in ("", "M"))

        had = list(csv.reader(p.read_text().splitlines()))[1:] if p.exists() else []
        if not readings(rows) or readings(rows) < readings(had):
            raise ValueError(f"{readings(rows)} readings, {readings(had)} on file")
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([("date", "water_in", "water_hour", "snow_in", "snow_hour"), *rows])
        print(f"town observer: {readings(rows)} readings to {rows[-1][0]}", flush=True)
    except Exception as e:
        print(f"::warning::fetch_obs: no town observer this run ({type(e).__name__}: {e}); its file stays as it was", flush=True)


def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    now = dt.datetime.now(dt.timezone.utc)
    triplets = [s["triplet"] for site in cfg["sites"] for s in site["stations"]]

    town_observer(cfg, root, now.astimezone(MT).date())
    end = time.monotonic() + BUDGET_S
    today = now.astimezone(dt.timezone(dt.timedelta(hours=-8))).date()
    common = {"stationTriplets": ",".join(triplets), "elements": ",".join(ELEMENTS),
              "periodRef": "END", "returnFlags": "false"}
    daily = series(get_json("data", dict(common, duration="DAILY",
                                         beginDate=str(today - dt.timedelta(days=16)), endDate=str(today)),
                            "DAILY data", end), "DAILY")
    got_daily = has_reading(daily, "PREC")
    hourly = series(get_json("data", dict(common, duration="HOURLY",
                                          beginDate=f"{today - dt.timedelta(days=8)} 00:00",
                                          endDate=f"{today} 23:00"), "HOURLY data", end), "HOURLY") if got_daily else {}
    if not got_daily or not has_reading(hourly, "SNWD"):
        print(f"::warning::fetch_obs: no {'HOURLY' if got_daily else 'DAILY'} data from AWDB; "
              "leaving the archive as it is", flush=True)
        return
    meta = get_json("stations", {"stationTriplets": ",".join(triplets), "returnForecastPointMetadata": "false",
                                 "returnReservoirMetadata": "false", "returnStationElements": "false"},
                    "stations", end) or []
    tz = {m["stationTriplet"]: m.get("dataTimeZone", -8) for m in meta}

    snap = {"fetched": now.isoformat(timespec="minutes"), "stations": {}}
    for site in cfg["sites"]:
        for s in site["stations"]:
            t = s["triplet"]
            z = tz.get(t, -8)
            H = {el: [(to_utc(p["date"], z), p.get("value")) for p in hourly.get(t, {}).get(el, [])] for el in ELEMENTS}
            D = {el: [(p["date"], p.get("value")) for p in daily.get(t, {}).get(el, [])] for el in ELEMENTS}
            last = max((tt for tt, v in H["SNWD"] if v is not None), default=None)
            rec = {"site": site["code"], "name": s["name"], "elev_ft": s["elev_ft"],
                   "as_of": last.isoformat(timespec="minutes") if last else None}
            if last:
                for el in ("SNWD", "WTEQ", "PREC"):
                    rec[f"{el}_now"] = value_at(H[el], last - dt.timedelta(hours=1), 1.5)
                for h in (24, 72, 168):
                    when = last - dt.timedelta(hours=h)
                    rec[f"depth_chg_{h}h"] = diff(rec["SNWD_now"], value_at(H["SNWD"], when), nd=0)
                    rec[f"swe_chg_{h}h"] = diff(rec["WTEQ_now"], value_at(H["WTEQ"], when))
                    rec[f"water_{h}h"] = diff(rec["PREC_now"], value_at(H["PREC"], when), clamp=True)
                temps = [v for tt, v in H["TOBS"] if v is not None and tt >= last - dt.timedelta(hours=24)]
                rec["temp_now_f"] = value_at(H["TOBS"], last, 0.5, window_h=0)
                rec["temp_min24_f"] = min(temps) if temps else None
            d_depth = dict(D["SNWD"])
            d_prec = dict(D["PREC"])
            days = sorted(d_prec)
            if last:  # 7 d from the same hourly gauge series as 24 h / 72 h (consistent basis)
                rec["depth_chg_7d"] = rec.pop("depth_chg_168h", None)
                rec["water_7d"] = rec.pop("water_168h", None)
                rec.pop("swe_chg_168h", None)
            rec["daily_water"] = daily_water(d_prec)
            rec["daily_depth"] = {d: d_depth[d] for d in days if d_depth.get(d) is not None}
            snap["stations"][t] = rec

    # store the day's last snapshot and prune
    ddir = root / "daily"
    ddir.mkdir(parents=True, exist_ok=True)
    (ddir / f"{now.astimezone(MT).date()}.json").write_text(json.dumps(snap, indent=1) + "\n")
    for f in ddir.glob("*.json"):
        if dt.date.fromisoformat(f.stem) < now.astimezone(MT).date() - dt.timedelta(days=cfg.get("keep_days", 30)):
            f.unlink()

    # render
    lines = ["# Snow observations (SNOTEL)", "",
             f"Fetched {now.astimezone(MT):%a %m/%d %H:%M} MT. Station depth is settled depth at the SNOTEL "
             "site, not the resort base. New water = precipitation gauge change (inches of water). "
             "Depth change goes negative as snow settles. Times MT.", "",
             "| Target | Station, ft | As of | Depth in (24h / 72h / 7d) | New water in (24h / 72h / 7d) | SWE in | °F now / 24h min |",
             "|---|---|---|---|---|---|---|"]
    for site in cfg["sites"]:
        for s in site["stations"]:
            r = snap["stations"][s["triplet"]]
            asof = dt.datetime.fromisoformat(r["as_of"]).astimezone(MT).strftime("%a %H:%M") if r.get("as_of") else "no data"
            lines.append(
                f"| {site['for']} | {r['name']}, {r['elev_ft']:,} | {asof} | "
                f"{fmt(r.get('SNWD_now'))} ({fmt(r.get('depth_chg_24h'), sign=True)} / {fmt(r.get('depth_chg_72h'), sign=True)} / "
                f"{fmt(r.get('depth_chg_7d'), sign=True)}) | {fmt(r.get('water_24h'), 1)} / {fmt(r.get('water_72h'), 1)} / "
                f"{fmt(r.get('water_7d'), 1)} | {fmt(r.get('WTEQ_now'), 1)} | {fmt(r.get('temp_now_f'))} / {fmt(r.get('temp_min24_f'))} |")
    days = sorted({d for r in snap["stations"].values() for d in r["daily_water"]})[-10:]
    lines += ["", "## Daily new water, last 10 days (inches; day ending at midnight)", "",
              "| Station | " + " | ".join(dt.date.fromisoformat(d).strftime("%m/%d") for d in days) + " | Total |",
              "|---|" + "---|" * (len(days) + 1)]
    for site in cfg["sites"]:
        for s in site["stations"]:
            dw = snap["stations"][s["triplet"]]["daily_water"]
            vals = [dw.get(d) for d in days]
            tot = sum(v for v in vals if v)
            lines.append(f"| {s['name']} | " + " | ".join("·" if not v else f"{v:.1f}" for v in vals)
                         + f" | {tot:.1f} |")
    lines.append("\n`·` = none measured. Gauges can read a little high in wind or when snow caps the gauge.")
    latest = root / "latest"
    latest.mkdir(parents=True, exist_ok=True)
    (latest / "obs.md").write_text("\n".join(lines) + "\n")
    print(f"done: {len(snap['stations'])} stations")


if __name__ == "__main__":
    main()
