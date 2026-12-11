#!/usr/bin/env python3
"""Station observations from Synoptic (MesoWest): Alta-Collins and any other stations in obs.json.

Run by .github/workflows/obs.yml after fetch_obs.py. Usage: fetch_synoptic.py <obs.json> <archive_dir>
Needs a free Synoptic token in the SYNOPTIC_TOKEN environment variable (GitHub secret of the same
name). Without it the script prints a note and exits 0, so the obs Action keeps working.

Writes on the `obs` branch:
  latest/stations.md   per station: now, new snow 12 h / 24 h / 72 h, depth change, water where the
                       station has it, temperature, and 3-hourly rows for the last 48 h

Why: SNOTEL (Atwater, Snowbird) is the next-door proxy. Alta-Collins is the plot the Utah forecasters
and the Utah Snow Ensemble verify against, so it's the one to score Alta calls on.
Source: Synoptic Data PBC (synopticdata.com), open-access tier; personal, non-commercial use.
"""
import datetime as dt
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

API = "https://api.synopticdata.com/v2/stations/timeseries"
UA = "storm-chaser obs (github.com/tefla1337/Storm-chaser); 3x daily"
MT = ZoneInfo("America/Denver")
VARS = ("snow_interval", "snow_depth", "precip_accum", "precip_accum_one_hour", "air_temp",
        "wind_speed", "wind_gust")


def get_json(params, tries=3):
    url = f"{API}?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {e.read()[:300]!r}")
            if e.code < 500 and e.code != 429:
                return None
        except Exception as e:
            print(f"  error {e}")
        time.sleep(10 * (i + 1))
    return None


def series(obs, var):
    """First set for a variable (e.g. snow_interval_set_1), or None."""
    for k, v in obs.items():
        if k.startswith(var + "_set_") and not k.endswith("_d"):
            return v
    return None


def window_sum(times, vals, t0, t1):
    xs = [v for t, v in zip(times, vals) if t0 < t <= t1 and v is not None]
    return round(sum(xs), 1) if xs else None


def at(times, vals, when, tol_h=2):
    best = None
    for t, v in zip(times, vals):
        if v is None:
            continue
        d = abs((t - when).total_seconds())
        if d <= tol_h * 3600 and (best is None or d < best[0]):
            best = (d, v)
    return best[1] if best else None


def f(v, nd=0, unit=""):
    if v is None:
        return "–"
    return (f"{v:.{nd}f}" if nd else f"{v:.0f}") + unit


def render_station(st, now):
    o = st.get("OBSERVATIONS", {})
    times = [dt.datetime.fromisoformat(t.replace("Z", "+00:00")) for t in o.get("date_time", [])]
    if not times:
        return [f"## {st.get('STID')} · {st.get('NAME')}", "No observations returned.", ""]
    snow_i = series(o, "snow_interval")
    depth = series(o, "snow_depth")
    pcp1 = series(o, "precip_accum_one_hour")
    temp = series(o, "air_temp")
    gust = series(o, "wind_gust")
    last = times[-1]
    lines = [f"## {st.get('STID')} · {st.get('NAME')} ({f(float(st.get('ELEVATION') or 0))} ft)",
             f"Last obs {last.astimezone(MT).strftime('%a %m/%d %H:%M MT')}. Variables: "
             + ", ".join(sorted({k.rsplit('_set_', 1)[0] for k in o if '_set_' in k})) + "."]
    row = []
    for h in (12, 24, 72):
        t0 = now - dt.timedelta(hours=h)
        parts = []
        if snow_i:
            parts.append(f"{f(window_sum(times, snow_i, t0, now), 1)}\" new (interval board)")
        if depth:
            d_now, d_then = at(times, depth, last), at(times, depth, t0)
            if d_now is not None and d_then is not None:
                parts.append(f"depth {d_now - d_then:+.0f}\"")
        if pcp1:
            parts.append(f"{f(window_sum(times, pcp1, t0, now), 2)}\" water")
        row.append(f"**{h} h:** " + (", ".join(parts) or "–"))
    lines.append(" · ".join(row))
    if depth:
        lines.append(f"Depth now: {f(at(times, depth, last))}\"")
    lines += ["", "| 3 h ending (MT) | New snow | Depth | Temp °F | Gust mph |", "|---|---|---|---|---|"]
    t = last.replace(minute=0, second=0, microsecond=0)
    for _ in range(16):
        t0 = t - dt.timedelta(hours=3)
        lines.append("| " + " | ".join([
            t.astimezone(MT).strftime("%a %H:%M"),
            f(window_sum(times, snow_i, t0, t), 1) if snow_i else "–",
            f(at(times, depth, t, 1)) if depth else "–",
            f(at(times, temp, t, 1)) if temp else "–",
            f(max([v for tt, v in zip(times, gust) if t0 < tt <= t and v is not None], default=None)) if gust else "–",
        ]) + " |")
        t = t0
    return lines + [""]


def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    token = os.environ.get("SYNOPTIC_TOKEN", "").strip()
    stids = cfg.get("synoptic", {}).get("stations", [])
    if not token:
        print("Synoptic: no SYNOPTIC_TOKEN secret set; skipping station obs.")
        return
    if not stids:
        print("Synoptic: no stations in obs.json; skipping.")
        return
    now = dt.datetime.now(dt.timezone.utc)
    d = get_json({"stid": ",".join(stids), "recent": 72 * 60, "vars": ",".join(VARS),
                  "units": "english", "obtimezone": "utc", "token": token})
    if not d or not d.get("STATION"):
        print(f"Synoptic: nothing returned ({(d or {}).get('SUMMARY', {}).get('RESPONSE_MESSAGE')})")
        return
    lines = ["# Station observations (Synoptic / MesoWest)", "",
             f"Fetched {now.astimezone(MT).strftime('%a %m/%d %H:%M MT')}. Interval-board snow is the "
             "number the forecasters verify on; depth change includes settling.", ""]
    for st in d["STATION"]:
        lines += render_station(st, now)
    (root / "latest").mkdir(parents=True, exist_ok=True)
    (root / "latest" / "stations.md").write_text("\n".join(lines) + "\n")
    print(f"Synoptic: wrote latest/stations.md ({len(d['STATION'])} station(s))")


if __name__ == "__main__":
    main()
