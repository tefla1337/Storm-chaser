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
"""
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

API = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
UA = "storm-chaser obs (github.com/tefla1337/Storm-chaser); 3x daily, ~12 stations"
MT = ZoneInfo("America/Denver")
ELEMENTS = ("SNWD", "WTEQ", "PREC", "TOBS")


def get_json(path, params, tries=3):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url[:160]}")
            if e.code < 500 and e.code != 429:
                return None
        except Exception as e:
            print(f"  error {e} {url[:160]}")
        time.sleep(15 * (i + 1))
    return None


def series(payload, dur):
    """{triplet: {element: [(utc datetime, value)]}} from a /data response."""
    out = {}
    for st in payload or []:
        for d in st.get("data", []):
            el = d["stationElement"]["elementCode"]
            out.setdefault(st["stationTriplet"], {})[el] = d["values"]
    return out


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


def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    now = dt.datetime.now(dt.timezone.utc)
    triplets = [s["triplet"] for site in cfg["sites"] for s in site["stations"]]

    meta = get_json("stations", {"stationTriplets": ",".join(triplets), "returnForecastPointMetadata": "false",
                                 "returnReservoirMetadata": "false", "returnStationElements": "false"}) or []
    tz = {m["stationTriplet"]: m.get("dataTimeZone", -8) for m in meta}

    today = now.astimezone(dt.timezone(dt.timedelta(hours=-8))).date()
    common = {"stationTriplets": ",".join(triplets), "elements": ",".join(ELEMENTS),
              "periodRef": "END", "returnFlags": "false"}
    daily = series(get_json("data", dict(common, duration="DAILY",
                                         beginDate=str(today - dt.timedelta(days=16)), endDate=str(today))), "DAILY")
    hourly = series(get_json("data", dict(common, duration="HOURLY",
                                          beginDate=f"{today - dt.timedelta(days=8)} 00:00",
                                          endDate=f"{today} 23:00")), "HOURLY")
    if not daily and not hourly:
        print("no data from AWDB; leaving the archive as it is")
        return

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
