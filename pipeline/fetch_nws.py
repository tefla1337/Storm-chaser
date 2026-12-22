#!/usr/bin/env python3
"""NWS point forecast by site: the forecast grid each NWS office issues, from api.weather.gov.

Run by .github/workflows/flow.yml after fetch_nbm.py. Usage: fetch_nws.py <flow.json> <archive_dir>
Sites come from flow.json; settings from its "nws" block. Writes into the `flow` branch checkout:
  latest/nws.md                  per site: office and grid cell, the grid's issue time (NWS `updateTime`)
                                 and our fetch time, a STALE flag, a 6-hourly table through the next 3 full days in
                                 Mountain Time (`page_steps`), then the office's text periods (the public point forecast)
  runs/nws/<YYYYMMDDHHMM>.json   reduced numbers per site for the whole grid (~7 days), written only when
                                 some office issued a new grid since the newest file (the season archive,
                                 keep_runs.py, never prunes, so hourly copies of one grid would pile up);
                                 7 days kept here like runs/nbm
Run status goes into the flow branch's manifest.json ("nws"), with each site's grid issue time and
last good fetch time.

Why: live questions in the Project's chats ("sky cover tonight?") need the NWS point forecast, and a chat
cannot reliably reach weather.gov (blocked or cached pages; Dec 16 2026). Chats can clone this repo.
The NBM (fetch_nbm.py) is the blend the offices start from; this is what they issued after adjusting it.

Each site is read at fetch_nbm.point_of(): the resort for Copper, A-Basin and Winter Park (`fcst_point` in
flow.json), else the plume site; the page says which. Each stored site keeps its `point` (none = stored before
the point moved, at the plume site). Stored data read at another point is never carried forward, compared or used
for its cell: at_point().

Requests, per site: GET /points/{lat},{lon} (office and grid cell), then /gridpoints/{wfo}/{x},{y} (the raw
grid) and .../forecast (the text periods). The cell is looked up every run rather than stored: NWS can
re-map a point when an office changes its grid, and a stored cell would then go quietly wrong. If the
lookup fails, the cell from the newest runs/ file is used. Retries back off on 5xx/429/network errors
(api.weather.gov returns intermittent 500/503).

Freshness: api.weather.gov sometimes serves an old grid from cache. A grid older than the one already
stored for a site is not used (the stored one is kept and marked). A grid older than `stale_hours` after
one re-fetch is used but flagged STALE.

Grid values come as ISO-8601 intervals (`2026-12-16T12:00:00+00:00/PT3H`, `.../P2DT18H`) in SI units. Each
is spread to hourly values (a level such as sky cover or temperature repeats; an amount such as QPF or snow
is split evenly over its hours), then summarised per 6 h step aligned to 00/06/12/18 UTC (5 and 11 am/pm
MST), which matches the offices' 6 h QPF and snow blocks. Sky cover is the mean of each 3 h half (RIW, GJT
and BOU issue it hourly). An amount is given only when every hour of the step is covered; otherwise "–". A failed site keeps its previous data with its own fetch time; if every
site fails, the previous page stays in place (a site that answered with an older grid counts as answered,
so the page is rewritten to say so).
"""
import datetime as dt
import json
import math
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_nbm import point_of, read_at  # noqa: E402

API = "https://api.weather.gov"
UA = "storm-chaser NWS point table (github.com/tefla1337/Storm-chaser); hourly at most, 8 sites"
MT = ZoneInfo("America/Denver")
LEVELS = ("skyCover", "temperature", "windSpeed", "windGust", "windDirection", "probabilityOfPrecipitation",
          "snowLevel")
AMOUNTS = ("quantitativePrecipitation", "snowfallAmount")
SLEEP = time.sleep  # tests replace it
DEADLINE = None     # monotonic time after which no retry or new site is started (set by run())


def past_deadline():
    return DEADLINE is not None and time.monotonic() > DEADLINE


# ---------- fetching ----------

def get_json(url, tries=3):
    """GET with backoff on 5xx/429/network errors; None on failure or a 4xx. No retry past DEADLINE."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/geo+json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url[:140]}")
            if e.code < 500 and e.code != 429:
                return None
        except Exception as e:  # network hiccup or a truncated body
            print(f"  error {e} {url[:140]}")
        if i == tries - 1 or past_deadline():
            break
        SLEEP(5 * 2 ** i)
    return None


def parse_time(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


DUR = re.compile(r"^P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$")


def duration_hours(s):
    """ISO-8601 duration to whole hours: PT3H -> 3, P2DT18H -> 66, P1D -> 24. Rounds up a part hour."""
    m = DUR.match(s)
    if not m or s in ("P", "PT"):
        raise ValueError(f"bad duration {s!r}")
    w, d, h, mi, se = (int(x or 0) for x in m.groups())
    return max(1, math.ceil(((w * 7 + d) * 24 + h) + mi / 60 + se / 3600 - 1e-9))


def interval(valid):
    start, dur = valid.split("/")
    return parse_time(start), duration_hours(dur)


def to_display(uom, v):
    """SI grid values to the repo's page units (°F, mph, in, ft); percent and degrees pass through."""
    if v is None:
        return None
    u = (uom or "").split(":")[-1]
    if u == "degC":
        return v * 9 / 5 + 32
    if u == "degF":
        return v
    if u == "km_h-1":
        return v / 1.609344
    if u == "m_s-1":
        return v * 2.236936
    if u == "mm":
        return v / 25.4
    if u == "m":
        return v * 3.28084
    if u in ("percent", "degree_(angle)"):
        return v
    raise ValueError(f"unknown unit {uom!r}")


def hourly(layer, amount=False):
    """{hour (UTC datetime): value} from a grid layer, in display units."""
    out = {}
    if not layer:
        return out
    uom = layer.get("uom")
    for x in layer.get("values") or []:
        t0, n = interval(x["validTime"])
        v = to_display(uom, x.get("value"))
        if v is not None and amount:
            v = v / n
        for k in range(n):
            out[t0 + dt.timedelta(hours=k)] = v
    return out


COVER = {"slight_chance": "sl chc", "chance": "chc", "likely": "lkly", "definite": "", "isolated": "isol",
         "scattered": "sct", "numerous": "num", "occasional": "ocnl", "widespread": "wdsp",
         "periods": "pds of", "areas": "areas of", "patchy": "patchy"}


def weather_text(value):
    parts = []
    for w in value or []:
        if not w or not w.get("weather"):
            continue
        cov = COVER.get(w.get("coverage") or "", (w.get("coverage") or "").replace("_", " "))
        inten = {"very_light": "v lt", "light": "lt", "moderate": "", "heavy": "hvy"}.get(
            w.get("intensity") or "", (w.get("intensity") or "").replace("_", " "))
        txt = " ".join(p for p in (cov, inten, w["weather"].replace("_", " ")) if p)
        if txt not in parts:
            parts.append(txt)
    return " / ".join(parts)


def weather_hourly(layer):
    out = {}
    for x in (layer or {}).get("values") or []:
        t0, n = interval(x["validTime"])
        txt = weather_text(x.get("value"))
        for k in range(n):
            out[t0 + dt.timedelta(hours=k)] = txt
    return out


COMPASS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def compass(deg):
    return None if deg is None else COMPASS[int((deg % 360) / 22.5 + 0.5) % 16]


def steps(g, start, n_steps, step_h=6):
    """Summarise the grid per step. start: a UTC hour on a step boundary."""
    lv = {k: hourly(g.get(k)) for k in LEVELS}
    am = {k: hourly(g.get(k), amount=True) for k in AMOUNTS}
    wx = weather_hourly(g.get("weather"))
    have = set().union(*lv.values(), *am.values())
    rows = []
    for i in range(n_steps):
        t0 = start + dt.timedelta(hours=i * step_h)
        hrs = [t0 + dt.timedelta(hours=k) for k in range(step_h)]
        if not any(h in have for h in hrs):
            break

        def vals(d):
            return [d[h] for h in hrs if d.get(h) is not None]

        def total(d):
            xs = [d.get(h) for h in hrs]
            return None if any(x is None for x in xs) else round(sum(xs), 2)

        sky = []                                                # mean of each 3 h block's hours
        for k in range(0, step_h, 3):
            xs = [lv["skyCover"][h] for h in hrs[k:k + 3] if lv["skyCover"].get(h) is not None]
            sky.append(sum(xs) / len(xs) if xs else None)
        temp, spd, gust = vals(lv["temperature"]), vals(lv["windSpeed"]), vals(lv["windGust"])
        pop, slev = vals(lv["probabilityOfPrecipitation"]), vals(lv["snowLevel"])
        wtxt = []
        for h in hrs:
            if wx.get(h) and wx[h] not in wtxt:
                wtxt.append(wx[h])
        rows.append({
            "t": t0.strftime("%Y-%m-%dT%H:%MZ"),
            "sky": [None if s is None else round(s) for s in sky],
            "t_lo_f": round(min(temp)) if temp else None,
            "t_hi_f": round(max(temp)) if temp else None,
            "wind_mph": round(sum(spd) / len(spd)) if spd else None,
            "wind_dir": compass(lv["windDirection"].get(hrs[step_h // 2])),
            "gust_mph": round(max(gust)) if gust else None,
            "pop": round(max(pop)) if pop else None,
            "qpf_in": total(am["quantitativePrecipitation"]),
            "snow_in": None if total(am["snowfallAmount"]) is None else round(total(am["snowfallAmount"]), 1),
            "snow_level_ft": round(min(slev) / 100) * 100 if slev else None,
            "wx": " / ".join(wtxt),
        })
    return rows


def step_start(now, step_h=6):
    return now.replace(hour=now.hour - now.hour % step_h, minute=0, second=0, microsecond=0)


def fetch_site(site, cfg, now, prev_grid):
    """Reduced data for one site, or None. prev_grid: (wfo, x, y) from the newest runs file, if any."""
    at = point_of(site)
    pt = get_json(f"{API}/points/{at['lat']},{at['lon']}")
    if pt and "properties" in pt:
        p = pt["properties"]
        cell = (p["gridId"], p["gridX"], p["gridY"])
    elif prev_grid:
        print(f"  NWS {site['code']}: point lookup failed; using the stored cell {prev_grid}")
        cell = tuple(prev_grid)
    else:
        return None
    base = f"{API}/gridpoints/{cell[0]}/{cell[1]},{cell[2]}"
    grid = get_json(base)
    if grid and "properties" in grid and not past_deadline() and \
            age_hours(now, grid["properties"].get("updateTime")) > cfg["stale_hours"]:
        SLEEP(15)  # an old grid may be a cache artefact: try once more, keep the newer
        again = get_json(base)
        if again and "properties" in again and (again["properties"].get("updateTime") or "") > \
                (grid["properties"].get("updateTime") or ""):
            grid = again
    if not grid or "properties" not in grid:
        return None
    fc = get_json(base + "/forecast")
    return reduce_site(cell, grid["properties"], (fc or {}).get("properties"), cfg, now)


def at_point(stored, site):
    """True if a stored site grid was read at the point this site is read at now (no `point`: the plume site)."""
    a, b = stored.get("point") or site, point_of(site)
    return (a["lat"], a["lon"]) == (b["lat"], b["lon"])


def age_hours(now, iso):
    if not iso:
        return float("inf")
    return (now - parse_time(iso)).total_seconds() / 3600


def reduce_site(cell, g, fc, cfg, now):
    elev = (g.get("elevation") or {}).get("value")
    elev_ft = None if elev is None else round(to_display((g.get("elevation") or {}).get("unitCode"), elev))
    start = step_start(now)
    periods = []
    for p in ((fc or {}).get("periods") or [])[:cfg["periods"]]:
        periods.append({"name": p.get("name"), "start": p.get("startTime"), "day": p.get("isDaytime"),
                        "temp_f": p.get("temperature") if p.get("temperatureUnit", "F") == "F" else None,
                        "pop": (p.get("probabilityOfPrecipitation") or {}).get("value"),
                        "short": p.get("shortForecast") or "",
                        "text": p.get("detailedForecast") or p.get("shortForecast") or ""})
    return {
        "wfo": cell[0], "x": cell[1], "y": cell[2], "elev_ft": elev_ft,
        "update": g.get("updateTime"),
        "text_update": (fc or {}).get("updateTime"),
        "fetched": now.isoformat(timespec="minutes"),
        "rows": steps(g, start, cfg["keep_steps"]),
        "periods": periods,
    }


# ---------- rendering ----------

def fmt(x, nd=0):
    if x is None:
        return "–"
    return "0" if nd and x == 0 else f"{x:.{nd}f}"


def mt(iso, f="%a %m/%d %H:%M MT"):
    return parse_time(iso).astimezone(MT).strftime(f)


def render(cfg, sites, data, now):
    lines = [
        "# NWS point forecast by site (generated)",
        "",
        f"api.weather.gov, the grid each NWS office issues (2.5 km), at the point named under each site. Page written "
        f"{now.astimezone(MT).strftime('%a %m/%d %H:%M MT')}. **Grid issued** = the office's `updateTime`; "
        f"STALE = issued more than {cfg['stale_hours']} h before our fetch. Quote it as "
        f"\"NWS grid issued <time>\".",
        f"Steps are 6 h in Mountain Time. Sky % = mean of each 3 h half (a/b). Temp lo/hi °F; wind mph mean, "
        f"dir at mid-step; gust max; PoP max %; QPF and snow in inches over the step (– = not covered); snow level min ft. "
        f"The first row is the step now under way.",
        "",
    ]
    for s in sites:
        d = data.get(s["code"])
        lines.append(f"## {s['code']} · {point_of(s)['name']} ({s['for']})")
        if not d:
            lines += [f"No data: never fetched at this point ({read_at(s)}).", ""]
            continue
        age = age_hours(parse_time(d["fetched"]), d["update"])
        flags = []
        if age > cfg["stale_hours"]:
            flags.append(f"**STALE** ({age:.0f} h old at fetch)")
        if d.get("carried"):
            flags.append(f"**not refreshed this run** ({d['carried']})")
        elev = f", cell {d['elev_ft']:,} ft" if d.get("elev_ft") is not None else ""
        site_m = (s.get("fcst_point") or {}).get("elev_m") or s.get("target_m")
        if elev and site_m:
            elev += f" (site {round(site_m * 3.28084):,} ft)"
        lines.append(f"{d['wfo']} {d['x']},{d['y']}{elev}, {read_at(s)} · grid issued {mt(d['update']) if d['update'] else '?'}"
                     f" · fetched {mt(d['fetched'])}" + ("" if not flags else " · " + " · ".join(flags)))
        rows = d["rows"][:cfg["page_steps"]]
        if rows:
            cols = [("MT", lambda r: parse_time(r["t"]).astimezone(MT).strftime("%a %-I%p")
                     .replace("AM", "a").replace("PM", "p"), None),
                    ("Sky %", lambda r: "/".join(fmt(x) for x in r["sky"]), "sky"),
                    ("°F", lambda r: f"{fmt(r['t_lo_f'])}/{fmt(r['t_hi_f'])}", "t_lo_f"),
                    ("Wind", lambda r: f"{r['wind_dir'] or ''} {fmt(r['wind_mph'])}".strip(), "wind_mph"),
                    ("Gust", lambda r: fmt(r["gust_mph"]), "gust_mph"),
                    ("PoP", lambda r: fmt(r["pop"]), "pop"),
                    ("QPF", lambda r: fmt(r["qpf_in"], 2), "qpf_in"),
                    ("Snow", lambda r: fmt(r["snow_in"], 1), "snow_in"),
                    ("Snow lvl", lambda r: fmt(r["snow_level_ft"]), "snow_level_ft"),
                    ("Weather", lambda r: r["wx"], "wx")]
            # a column with nothing in it for this site is left out (as latest/nbm.md does)
            cols = [c for c in cols if c[2] is None or any(
                (any(x is not None for x in r[c[2]]) if c[2] == "sky" else r[c[2]] not in (None, ""))
                for r in rows)]
            lines.append("| " + " | ".join(c[0] for c in cols) + " |")
            lines.append("|" + "---|" * len(cols))
            for r in rows:
                lines.append("| " + " | ".join(c[1](r) for c in cols) + " |")
        else:
            lines.append("Grid has no values for the steps this table covers.")
        if d["periods"]:
            tu = d.get("text_update")
            note = f" (text issued {mt(tu)})" if tu and tu != d["update"] else ""
            lines.append(f"Text{note}:")
            for i, p in enumerate(d["periods"]):
                txt = p["text"] if i < cfg["detail_periods"] else brief_period(p)
                lines.append(f"- **{p['name']}**: {txt}")
        else:
            lines.append("Text periods: not returned this fetch.")
        lines.append("")
    return "\n".join(lines)


AMOUNT = re.compile(r"[^.]*\b(accumulation|amounts?)\b[^.]*\.")


def brief_period(p):
    """A later period in one line: short forecast, high/low, PoP, and the office's amount sentences."""
    bits = [p.get("short") or p["text"]]
    if p.get("temp_f") is not None:
        bits.append(f"{'hi' if p.get('day') else 'lo'} {p['temp_f']}")
    if p.get("pop"):
        bits.append(f"{p['pop']}%")
    for m in AMOUNT.finditer(p["text"]):
        a = m.group(0).strip().rstrip(".")
        a = re.sub(r"^New (snow|ice|rainfall) (accumulation|amounts?) (of )?(.+?)( possible)?$", r"\1 \4", a)
        a = re.sub(r"^Little or no (snow|ice|rainfall) (accumulation|amounts?) expected$", r"\1 little or none", a)
        bits.append(a.replace(" inches", " in").replace(" inch", " in"))
    return ", ".join(bits)


# ---------- state ----------

def newest_run(rdir):
    files = sorted(rdir.glob("*.json")) if rdir.exists() else []
    for f in reversed(files):
        try:
            return json.loads(f.read_text())
        except ValueError:
            continue
    return None


def load_manifest(root):
    mpath = root / "manifest.json"
    try:
        return json.loads(mpath.read_text()) if mpath.exists() else {}
    except ValueError:
        return {}


def set_status(root, status):
    """Record this fetch in manifest.json, keeping the last good fetch time (as fetch_nbm.py does)."""
    manifest = load_manifest(root)
    old = manifest.get("nws") or {}
    if "fetched" not in status and old.get("fetched"):
        status["fetched"] = old["fetched"]
    manifest["nws"] = status
    (root / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


def run(cfg_all, root, now, fetch=fetch_site):
    global DEADLINE
    cfg = cfg_all["nws"]
    DEADLINE = time.monotonic() + cfg["budget_s"]
    sites = cfg_all["sites"]
    rdir = root / "runs" / "nws"
    prev = (newest_run(rdir) or {}).get("sites") or {}
    prev = {s["code"]: prev[s["code"]] for s in sites if s["code"] in prev and at_point(prev[s["code"]], s)}
    data, fresh, missing, older, errors = {}, [], [], [], {}
    for s in sites:
        code = s["code"]
        p = prev.get(code)
        if past_deadline():  # stop early enough to write the page inside the step's time limit
            print(f"  NWS {code}: skipped, over the {cfg['budget_s']} s budget")
            d = None
        else:
            try:  # one bad unit or duration fails only this site
                d = fetch(s, cfg, now, (p["wfo"], p["x"], p["y"]) if p else None)
            except Exception as e:
                print(f"  NWS {code}: error {type(e).__name__}: {e}")
                errors[code] = f"error: {type(e).__name__}"
                d = None
        if d and p and p.get("update") and d.get("update") and parse_time(d["update"]) < parse_time(p["update"]):
            print(f"  NWS {code}: API served an older grid ({d['update']} < {p['update']}); keeping the stored one")
            older.append(code)
            d = None
        if d:
            d["point"] = point_of(s)
            data[code] = d
            fresh.append(code)
            print(f"  NWS {code}: {d['wfo']} {d['x']},{d['y']} issued {d['update']}, {len(d['rows'])} steps")
        else:
            missing.append(code)
            if p:
                data[code] = dict(p, carried="served an older grid" if code in older else errors.get(code, "fetch failed"))
    stale = [c for c, d in data.items() if age_hours(parse_time(d["fetched"]), d["update"]) > cfg["stale_hours"]]
    set_status(root, {"status": "ok" if fresh else "failed", "attempted": now.isoformat(timespec="minutes"),
                      **({"fetched": now.isoformat(timespec="minutes")} if fresh else {}),
                      "sites_missing": missing, "sites_stale": stale,
                      "sites": {c: {"update": d["update"], "fetched": d["fetched"]} for c, d in data.items()},
                      "source_sha": os.environ.get("GITHUB_SHA")})
    if not fresh and not older:
        print("NWS: nothing fetched; leaving the previous latest/nws.md in place")
        return None
    (root / "latest").mkdir(parents=True, exist_ok=True)
    (root / "latest" / "nws.md").write_text(render(cfg, sites, data, now))
    new_grid = any((prev.get(c) or {}).get("update") != data[c]["update"] for c in fresh)
    if new_grid:
        rdir.mkdir(parents=True, exist_ok=True)
        keep = {c: {k: v for k, v in d.items() if k != "carried"} for c, d in data.items()}
        (rdir / f"{now.strftime('%Y%m%d%H%M')}.json").write_text(json.dumps(
            {"fetched": now.isoformat(), "sites": keep}, separators=(",", ":")))
    cutoff = (now - dt.timedelta(days=cfg_all.get("keep_days", 7))).strftime("%Y%m%d%H%M")
    files = sorted(rdir.glob("*.json")) if rdir.exists() else []
    for f in files[:-1]:  # never prune the newest: it carries the sites forward
        if f.stem < cutoff:
            f.unlink()
    print(f"NWS: wrote latest/nws.md ({len(fresh)} fresh, {len(missing)} not refreshed, "
          f"{'new grid saved' if new_grid else 'no new grid'})")
    return data


def main():
    cfg_all = json.loads(pathlib.Path(sys.argv[1]).read_text())
    run(cfg_all, pathlib.Path(sys.argv[2]), dt.datetime.now(dt.timezone.utc).replace(second=0, microsecond=0))


if __name__ == "__main__":
    main()
