#!/usr/bin/env python3
"""NBM by site: the National Blend of Models at each target, from Open-Meteo.

Run by .github/workflows/flow.yml after fetch_flow.py. Usage: fetch_nbm.py <flow.json> <archive_dir>
Sites come from flow.json; settings from its "nbm" block. Writes into the `flow` branch checkout:
  latest/nbm.md                  per site: ski-morning table (24 h to 6 am MT, lift hours 6 am-4 pm),
                                 plus 5- and 10-day snow totals; one table per site, ~3k tokens in all
  runs/nbm/<YYYYMMDDHHMM>.json   reduced numbers per fetch (7 days), for run-to-run checks

Why: the NBM is the blend the NWS point forecasts start from, so it's the baseline that forecasters
(and we) adjust from. It is deterministic: no spread. Snowfall carries the NBM's own variable snow
ratio (first live run Dec 11: ~15:1 at Alta Sat, ~50:1 at Jackson Mon), and water and snow are separate
fields, so a light-snow row can show snow with ~0 water. Check both against the NWS point forecast on
the first storms. Each site is read at point_of(): its `fcst_point` in flow.json (the resort: Copper, A-Basin,
Winter Park, whose plume sites are 6 to 8 km off; Aybars, Dec 21 2026), else the plume site (summit or study
plot). The page names the point and the cell's elevation; each stored run keeps every site's `point` (no `point`
= stored before that change, read at the plume site), so the scorer never takes the two points for one series.
A site with a fcst_point is also read at its plume site, for checking NBM water against SNOTEL and beside RRFS and
HRRR only (Aybars, Dec 21 2026): stored under the site's `gauge_check` (same shape as the site: days, hourly_water,
point; null when that read failed), one line on the page. It is never the site's number.

NBM water is given only for a morning whose every hour is within `hourly_water_h` (36 h) of the run (Aybars, Dec 22 2026).
Up to 36 h Open-Meteo reads NBM's hourly amounts; past it, NBM's three- and six-hour totals, which have run well under the
hourly ones since NBM v5.0 (May 2026), so the same storm seemed to grow as it came inside 36 h. A later morning's water is
blank in the page and in the stored `days`, and there are no several-day water totals. NOAA's hourly files end at 48 h and its
24 h mean ran too wet at Alta and Jackson, so nothing takes its place. An unknown run blanks all water. Snow is NBM's own field,
not worked out from its water, and stays for every morning (its six-hour amounts run about 10% under the hourly).
`hourly_water` in runs/ still holds every hour as fetched, for the scorer: past 36 h of the run it is the lower kind.

A water or snow sum is only given when every hour of its window is present; a gap leaves it blank
rather than summing what's there (audit F-11, Dec 13 2026). Run status goes into the flow branch's
manifest.json ("nbm"), and a failed fetch leaves the previous page in place with its own fetch time.

Columns whose values are all missing (e.g. freezing level, if Open-Meteo doesn't carry it for NBM)
are dropped from the table. Runs every time the workflow runs; NBM updates hourly. A check that lands within SETTLE_MIN of
a new run, or while one comes in, is stored with "run_doubt" and says so on the page: its numbers could be the run before's. It never
waits, since a run is the newest for only about an hour and the big day watch needs the 06z one.
"""
import datetime as dt
import json
import math
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

API = "https://api.open-meteo.com"
UA = "storm-chaser NBM table (github.com/tefla1337/Storm-chaser); 4x daily, 8 sites"
MT = ZoneInfo("America/Denver")
VARS = ("precipitation", "snowfall", "temperature_2m", "freezing_level_height", "wind_gusts_10m")


def get_json(url, tries=3, timeout=120):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url[:140]} {e.read()[:300]!r}")
            if e.code < 500 and e.code != 429:
                return None
        except Exception as e:  # network hiccup
            print(f"  error {e} {url[:140]}")
        time.sleep(10 * (i + 1))
    return None


# "To ensure all API calls use the most recent data, please wait 10 minutes after the availability time"
# (open-meteo.com/en/docs/model-updates)
SETTLE_MIN = 10


def model_run(model):
    """(run, when Open-Meteo made it available), each None if unknown."""
    meta = get_json(f"{API}/data/{model}/static/meta.json", tries=1) or {}
    return tuple(dt.datetime.fromtimestamp(t, dt.timezone.utc) if t else None
                 for t in (meta.get("last_run_initialisation_time"), meta.get("last_run_availability_time")))


def unsettled(run, ready, now, before=None):
    """Why the numbers may not be this run's, or "" if they should be."""
    if run and before and run != before:
        return f"the run changed from {before:%d %HZ} to {run:%d %HZ} during the fetch"
    if run and ready and now - ready < dt.timedelta(minutes=SETTLE_MIN):
        return f"the {run:%d %HZ} run was made available at {ready:%H:%MZ}, under {SETTLE_MIN} min before"
    return ""


def point_of(site):
    """Where the point-forecast lanes read this site: its fcst_point if it has one, else the plume site."""
    p = site.get("fcst_point") or site
    return {k: p[k] for k in ("lat", "lon", "name")}


def read_at(site):
    """The point in words, for the pages."""
    p = point_of(site)
    if not site.get("fcst_point"):
        return "read at the plume site"
    a, b = math.radians(site["lat"]), math.radians(p["lat"])
    h = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(math.radians(p["lon"] - site["lon"]) / 2) ** 2
    return (f"read at the resort ({p['name']} {p['lat']}, {p['lon']}), {2 * 6371 * math.asin(math.sqrt(h)):.1f} km from "
            f"the plume site {site['name']}")


def plume_point(site):
    return {k: site[k] for k in ("lat", "lon", "name")}


def fetch(site, cfg, p=None, **net):
    p = p or point_of(site)
    for days in cfg["forecast_days"]:
        q = {
            "latitude": p["lat"], "longitude": p["lon"],
            "hourly": ",".join(VARS), "models": cfg["model"],
            "forecast_days": days, "past_days": 1, "timezone": "GMT",
            "precipitation_unit": "inch", "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
        }
        d = get_json(f"{API}/v1/forecast?{urllib.parse.urlencode(q)}", **net)
        if d and "hourly" in d:
            return d
    return None


def periods(now_mt, n):
    """Ski mornings: 24 h ending 6 am MT, from the next 6 am on."""
    first = now_mt.replace(hour=6, minute=0, second=0, microsecond=0)
    if now_mt >= first:
        first += dt.timedelta(days=1)
    return [first + dt.timedelta(days=i) for i in range(n)]


def reduce(d, now_mt, n_days, water_to):
    """water_to: the last hour (aware) whose water is NBM's hourly amount; None = the run is unknown, so no water is given."""
    h = d["hourly"]
    # Requested in GMT and converted here: Open-Meteo's local times use one fixed offset for the whole
    # response, which is an hour off across a DST change (audit F-12).
    times = [dt.datetime.fromisoformat(t).replace(tzinfo=dt.timezone.utc).astimezone(MT) for t in h["time"]]
    col = {v: h.get(v) or [None] * len(times) for v in VARS}

    def pick(var, t0, t1):
        return [x for t, x in zip(times, col[var]) if t0 < t <= t1 and x is not None]

    def hours(t0, t1):
        return sum(1 for t in times if t0 < t <= t1)

    def total(var, t0, t1, nd):
        """Sum over the window, or None if any hour in it is missing."""
        vals = [x for t, x in zip(times, col[var]) if t0 < t <= t1]
        if not vals or any(x is None for x in vals):
            return None
        return round(sum(vals), nd)

    rows = []
    for morning in periods(now_mt, n_days):
        prev = morning - dt.timedelta(hours=24)
        lifts = morning + dt.timedelta(hours=10)
        # past the end of the forecast? (a DST day is 23 or 25 hours, so count real hours, not 24)
        if hours(prev, morning) < round((morning - prev.astimezone(dt.timezone.utc)).total_seconds() / 3600):
            break
        temps = pick("temperature_2m", prev, morning)
        fzl = pick("freezing_level_height", prev, morning)
        gust = pick("wind_gusts_10m", prev, morning)
        rows.append({
            "morning": morning.strftime("%Y-%m-%d"),
            "water_in": total("precipitation", prev, morning, 2) if water_to and morning <= water_to else None,
            "snow_in": total("snowfall", prev, morning, 1),
            "snow_day_in": total("snowfall", morning, lifts, 1) if hours(morning, lifts) >= 10 else None,
            "t_lo_f": round(min(temps)) if temps else None,
            "t_hi_f": round(max(temps)) if temps else None,
            "fzl_min_ft": round(min(fzl) * 3.281 / 100) * 100 if fzl else None,
            "gust_max_mph": round(max(gust)) if gust else None,
        })
    return {"grid_elev_ft": round((d.get("elevation") or 0) * 3.281), "days": rows}


def fmt(x, nd=0):
    if x is None:
        return "–"
    return f"{x:.{nd}f}" if nd else f"{x:.0f}"


def gauge_line(site, r):
    """The one line on the page for a moved site's second read; None for a site read at one point."""
    if not site.get("fcst_point"):
        return None
    g, head = r.get("gauge_check"), f"Gauge check only, not the resort's number: NBM at the plume site {site['name']}"
    if not g:
        return f"{head}: no data this fetch."
    days = {x["morning"]: x for x in g["days"]}
    cells = [f"{dt.date.fromisoformat(x['morning']):%m/%d} " + (f"{fmt(y['water_in'], 2)}/{fmt(y['snow_in'], 1)}" if y else "–")
             for x in r["days"] for y in [days.get(x["morning"])]]
    return f"{head} ({site['lat']}, {site['lon']}; cell {g['grid_elev_ft']:,} ft), 24 h to 6 am, water/snow in: " + " · ".join(cells)


def render(cfg, sites, results, run, fetched, doubt=""):
    lines = [
        "# NBM by site (generated)",
        "",
        f"National Blend of Models via Open-Meteo (`{cfg['model']}`), 2.5 km, deterministic. "
        f"Run: {run.strftime('%Y-%m-%d %H:%MZ') if run else 'unknown'}; fetched "
        f"{fetched.astimezone(MT).strftime('%a %m/%d %H:%M MT')}.",
        *([f"**The numbers may be from the run before or after the one named: {doubt}.**"] if doubt else []),
        "Rows are ski mornings: **24 h to 6 am MT** (overnight + previous day), then **lift hours** "
        "(6 am-4 pm). Snow uses the NBM's own snow ratio; water and snow are separate fields. "
        "No spread: this is the baseline, not the range.",
        f"**Water is given only for mornings within {cfg['hourly_water_h']} h of the run; \"–\" after that is not a dry day.** Past "
        "there NBM's water comes in longer totals that run low, so a storm would seem to grow as it got closer. Read later days "
        "by snow here, and take their water from the ensembles.",
        "**Read across as a ski day:** Water and Snow are what fell in the 24 h *before* that morning's report; Lift-hrs snow, Lo/Hi, "
        "frz lvl and Max gust are the named day itself (the last three from its 6 am to the next). Never shift them: Tue's gust is Tuesday's, and the snow that falls in it is in Wed's row.",
        "",
    ]
    for s in sites:
        r = results.get(s["code"])
        lines.append(f"## {s['code']} · {point_of(s)['name']} ({s['for']})")
        if not r or not r["days"]:
            lines += ["No data this fetch.", ""]
            continue
        days = r["days"]
        def tot(k, n, f):
            xs = [x[k] for x in days[:n]]
            return "–" if any(v is None for v in xs) else format(sum(xs), f)
        lines.append(
            f"Cell {r['grid_elev_ft']:,} ft, {read_at(s)} · next 5 mornings: "
            f"{tot('snow_in', 5, '.0f')}\" snow · {len(days)} mornings: "
            f"{tot('snow_in', len(days), '.0f')}\" snow (– = a gap in the hours)")
        # In the stored rows every value but Lift-hrs snow is the 24 h ending 6 am (reduce()), and readers of runs/nbm rely on that. Here the
        # weather of the day is printed on its own day, off the next row: with only a label, gusts were quoted a day late on Dec 19 and 26 2026.
        weather = ("t_lo_f", "t_hi_f", "fzl_min_ft", "gust_max_mph")
        today = dt.date.fromisoformat(days[0]["morning"]) - dt.timedelta(days=1)
        lines.append(f"{today:%a %m/%d} itself (6a→6a): Lo/Hi {fmt(days[0]['t_lo_f'])}/{fmt(days[0]['t_hi_f'])} °F, max gust {fmt(days[0]['gust_max_mph'])} mph")
        days = [x | {k: y.get(k) for k in weather} for x, y in zip(days, [*days[1:], {}])]
        cols = [("Morning", None, None), ("Water (prev 6a→6a)", "water_in", 2), ("Snow (prev 6a→6a)", "snow_in", 1),
                ("Lift-hrs snow (6a-4p)", "snow_day_in", 1), ("Lo/Hi °F (that day 6a→6a)", "temps", None),
                ("Min frz lvl ft (that day 6a→6a)", "fzl_min_ft", 0), ("Max gust mph (that day 6a→6a)", "gust_max_mph", 0)]
        keep = [c for c in cols if c[1] in (None, "temps") or any(x[c[1]] is not None for x in days)]
        lines.append("| " + " | ".join(c[0] for c in keep) + " |")
        lines.append("|" + "---|" * len(keep))
        for x in days:
            cells = []
            for name, k, nd in keep:
                if name == "Morning":
                    cells.append(dt.date.fromisoformat(x["morning"]).strftime("%a %m/%d"))
                elif k == "temps":
                    cells.append(f"{fmt(x['t_lo_f'])}/{fmt(x['t_hi_f'])}")
                else:
                    v = fmt(x[k], nd)
                    cells.append(f"**{v}**" if k == "water_in" and (x[k] or 0) >= cfg["bold_water_in"] else v)
            lines.append("| " + " | ".join(cells) + " |")
        extra = gauge_line(s, r)
        lines += ["", extra, ""] if extra else [""]
    return "\n".join(lines)


def set_status(root, status):
    """Record this fetch in the flow branch's manifest.json, keeping the last good fetch time."""
    mpath = root / "manifest.json"
    try:
        manifest = json.loads(mpath.read_text()) if mpath.exists() else {}
    except ValueError:
        manifest = {}
    old = manifest.get("nbm") or {}
    if "fetched" not in status and old.get("fetched"):
        status["fetched"] = old["fetched"]
        status["run"] = old.get("run")
    manifest["nbm"] = status
    mpath.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


def stored(d, now, cfg, point, run):
    """One read as kept in runs/nbm."""
    water_to = run + dt.timedelta(hours=cfg["hourly_water_h"]) if run else None
    return {**reduce(d, now.astimezone(MT), cfg["mornings"], water_to), "point": point,
            # Hourly water in UTC, kept in runs/ only, so the scorer can sum the Blend over exactly the
            # forecast's own window (audit F-08). Value at hour t covers the hour ending at t.
            "hourly_water": {"t0": d["hourly"]["time"][0] + "Z", "in": d["hourly"].get("precipitation")}}


def main():
    cfg_all = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    cfg = cfg_all["nbm"]
    sites = cfg_all["sites"]
    now = dt.datetime.now(dt.timezone.utc)
    run, ready = model_run(cfg["model"])
    doubt = unsettled(run, ready, now)
    results = {}
    for s in sites:
        d = fetch(s, cfg)
        if d:
            results[s["code"]] = stored(d, now, cfg, point_of(s), run)
            print(f"  NBM {s['code']}: {len(results[s['code']]['days'])} mornings")
        else:
            print(f"  NBM {s['code']}: no data")
    # The gauge-check reads come last, one short try each: they must not cost the page its time limit (flow.yml).
    for s in sites:
        if s.get("fcst_point") and s["code"] in results:
            d = fetch(s, cfg, plume_point(s), tries=1, timeout=20)
            results[s["code"]]["gauge_check"] = stored(d, now, cfg, plume_point(s), run) if d else None
            print(f"  NBM {s['code']} gauge check at {s['name']}: {'ok' if d else 'no data'}")
    # Again after the fetch: the run may have turned over on the way. An unanswered second look leaves the first one's.
    after, ready = model_run(cfg["model"]) if results else (None, None)
    doubt = unsettled(after, ready, now, run) or doubt
    if doubt:
        print(f"NBM: the numbers may not be the named run's: {doubt}")
    missing = [s["code"] for s in sites if s["code"] not in results]
    set_status(root, {"status": "ok" if results else "failed", "run": run.isoformat() if run else None,
                      "attempted": now.isoformat(timespec="minutes"),
                      **({"fetched": now.isoformat(timespec="minutes")} if results else {}),
                      "sites_missing": missing, "source_sha": os.environ.get("GITHUB_SHA")})
    if not results:
        print("NBM: nothing fetched; leaving the previous latest/nbm.md in place")
        return
    (root / "latest").mkdir(parents=True, exist_ok=True)
    (root / "latest" / "nbm.md").write_text(render(cfg, sites, results, run, now, doubt))  # render ignores hourly_water
    rdir = root / "runs" / "nbm"
    rdir.mkdir(parents=True, exist_ok=True)
    stamp = now.strftime("%Y%m%d%H%M")
    (rdir / f"{stamp}.json").write_text(json.dumps(
        {"run": run.isoformat() if run else None, "fetched": now.isoformat(), **({"run_doubt": doubt} if doubt else {}), "sites": results},
        separators=(",", ":")))
    cutoff = (now - dt.timedelta(days=cfg_all.get("keep_days", 7))).strftime("%Y%m%d%H%M")
    for f in rdir.glob("*.json"):
        if f.stem < cutoff:
            f.unlink()
    print(f"NBM: wrote latest/nbm.md ({len(results)} sites)")


if __name__ == "__main__":
    main()
