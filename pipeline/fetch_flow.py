#!/usr/bin/env python3
"""Lane B: reduce Open-Meteo ECMWF IFS ENS + AIFS ENS 700 hPa flow to small per-site tables.

Run by .github/workflows/flow.yml. Usage: fetch_flow.py <config.json> <archive_dir> [<a checkout of branch `early`>]

The archive dir is the checked-out `flow` branch. Layout:
  latest/summary.md            one line per site per day (both models): the wettest 6 h step's
                               wet share, 700 hPa direction, wind and temperature
  latest/<CODE>.md             6-hourly table to day 15, both models side by side
  latest/trend.md              per site and day, all five ensembles: signal, water, change vs the runs
                               24 h and 48 h earlier, and a first-guess confidence. Its IFS is our own early read
                               (early_ens.py, water only) while that is newer than Open-Meteo's copy, and says so;
                               the other pages and runs/ never hold it
  runs/<model id>/<YYYYMMDDHH>.json   reduced numbers per run, for run-to-run comparisons
  manifest.json                "early": the run of our own that trend.md shows, if any; newest run per model, last check, stale_runs (models whose newest
                               stored run is past STALE_HOURS; also a warning line on summary/trend)

What is computed (all at 700 hPa, from the raw ~25 km grid, 51 members incl. control):
  dir    ensemble-mean direction (unit-vector mean) and agreement R (0-1; 1 = every member same way)
  wind   p10 / p50 / p90 in knots
  temp   p10 / p50 / p90 in deg C
  wet    share of members with >= wet_mm_6h of precipitation in the 6 h ending at the step.
         Timing and agreement only: the raw grid is far too low on mountain totals.
         Only members with complete data count; below coverage_min of the members it is left blank
         (a missing member is not a dry one; audit F-11, Dec 13 2026).
  z700   ensemble-median 700 hPa height, compared with the site's target and the model's own grid
         height (flow.json): under the model's ground the wind and temperature are hidden; above the
         ground but below the summit they are labeled regional flow (audit F-01, Dec 13 2026).
  control, mean  GEFS only: the unperturbed member's own wind and the members' winds averaged as vectors, each
         [direction, kt], for the east-wind line on trend.md (east_wind.py; from Dec 28 2026).

Models: IFS ENS and AIFS ENS go in the tables; models with "table": false in flow.json (GEFS,
AI GEFS, WeatherNext 2) are reduced the same way and stored in runs/ only, for trend, agreement
and model-trust checks.

Runs: checks each model's meta.json and processes every new cycle (00/06/12/18z). Open-Meteo keeps
only the newest run, so a check that skips the 06z/18z runs loses the 00z/12z for good once they are
replaced (~6 h later), and GitHub drops most scheduled checks. The 06z/18z IFS ENS runs end at
+144 h; Open-Meteo fills the rest with the previous run. The run's own horizon (meta.json
data_end_time) is stored as "own_until" and shown in the headers, so a 06z table reads "06z, older
run after <time>". AIFS ENS and GEFS run to ~15 days at every cycle. If a run changes while the data
is being fetched, the model is dropped and picked up on the next check. A run older than the newest stored one is
not fetched, and one whose water repeats the stored run's waits up to REPEAT_WAIT_H (repeats()). If some sites fail, the run
is stored with a "missing" list and those sites are fetched again on later checks until they work or
a newer run replaces it (audit F-06); the pages say which model has no data for a site.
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
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import east_wind  # noqa: E402

API = "https://ensemble-api.open-meteo.com"
UA = "storm-chaser flow table (github.com/tefla1337/Storm-chaser); twice daily, 8 sites"
VARS = ("wind_speed_700hPa", "wind_direction_700hPa", "temperature_700hPa", "precipitation",
        "geopotential_height_700hPa")
MT = ZoneInfo("America/Denver")
COMPASS = "N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()


# ---------- fetching ----------

def get_json(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:  # stuck handshakes: fail fast, retry
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url[:140]} {e.read()[:300]!r}")
            if e.code < 500 and e.code != 429:
                return None
        except Exception as e:  # network hiccup
            print(f"  error {e} {url[:140]}")
        time.sleep(15 * (i + 1))
    return None


def model_meta(meta_id):
    """(init time, end of that run's own data) from meta.json; (None, None) on failure."""
    meta = get_json(f"{API}/data/{meta_id}/static/meta.json") or {}
    t, e = meta.get("last_run_initialisation_time"), meta.get("data_end_time")
    f = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc) if x else None
    return f(t), f(e)


def model_run(meta_id):
    return model_meta(meta_id)[0]


def fetch_site(site, models, days, past_days=0):
    """One request for the given models. Open-Meteo suffixes keys with the model only when
    more than one model is requested. The response starts at 00 UTC today unless past_days is given."""
    q = {
        "latitude": site["lat"], "longitude": site["lon"],
        "hourly": ",".join(VARS),
        "models": ",".join(m["request"] for m in models),
        "forecast_days": days, "wind_speed_unit": "kn", "timezone": "GMT",
        **({"past_days": past_days} if past_days else {}),
    }
    return get_json(f"{API}/v1/ensemble?{urllib.parse.urlencode(q)}")


# ---------- reduction ----------

def pct(vals, q):
    s = sorted(vals)
    if not s:
        return None
    k = (len(s) - 1) * q
    f = math.floor(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def member_series(hourly, var, suffix):
    """All member series (control + perturbed) for one variable and model, in member order."""
    pat = re.compile(rf"^{re.escape(var)}(?:_member(\d+))?{re.escape(suffix)}$")
    found = []
    for k, v in hourly.items():
        m = pat.match(k)
        if m:
            found.append((int(m.group(1) or 0), v))
    return [v for _, v in sorted(found)]


def reduce_days(h, pcp, i0, wet_day_mm, cover=0.9):
    """Per MT day: member daily water totals (inches, percentiles) and share of members >= wet_day_mm.
    Hourly precipitation at time t covers the hour ending at t. Only members with every hour of the
    day count (a missing member is no evidence of a dry one); n_valid / n_members say how many did.
    Below `cover` of the members, water_in and p_wet are None."""
    days = {}
    for j in range(i0 + 1, len(h["time"])):
        t = dt.datetime.strptime(h["time"][j], "%Y-%m-%dT%H:%M").replace(tzinfo=dt.timezone.utc)
        day = (t - dt.timedelta(minutes=30)).astimezone(MT).date().isoformat()
        vals = [m[j] for m in pcp]
        if sum(v is not None for v in vals) < len(pcp) / 2:
            break
        d = days.setdefault(day, {"hours": 0, "sums": [0.0] * len(pcp), "ok": [True] * len(pcp)})
        d["hours"] += 1
        for k, v in enumerate(vals):
            if v is None:
                d["ok"][k] = False
            else:
                d["sums"][k] += v
    out = {}
    for day, d in days.items():
        sums = [x for x, ok in zip(d["sums"], d["ok"]) if ok]
        rec = {"hours": d["hours"], "n_valid": len(sums), "n_members": len(pcp), "water_in": None, "p_wet": None}
        if sums and len(sums) >= cover * len(pcp):
            rec["water_in"] = [round(pct(sums, q) / 25.4, 2) for q in (0.1, 0.5, 0.9)]
            rec["p_wet"] = round(sum(x >= wet_day_mm for x in sums) / len(sums), 2)
        out[day] = rec
    return out


def reduce_site(data, model_id, init, wet_mm, suffix, wet_day_mm=1.0, cover=0.9):
    h = data["hourly"]
    index = {t: i for i, t in enumerate(h["time"])}
    spd = member_series(h, "wind_speed_700hPa", suffix)
    drc = member_series(h, "wind_direction_700hPa", suffix)
    tmp = member_series(h, "temperature_700hPa", suffix)
    pcp = member_series(h, "precipitation", suffix)
    zz = member_series(h, "geopotential_height_700hPa", suffix)
    if not spd:
        raise ValueError(f"no {model_id} members in response")
    i0 = index.get(init.strftime("%Y-%m-%dT%H:%M"))
    if i0 is None:
        raise ValueError(f"run time {init} not in response")
    steps = []
    for i in range(i0, len(h["time"]), 6):
        s = [m[i] for m in spd if m[i] is not None]
        if len(s) < len(spd) / 2:
            break  # past the end of this model's data
        d = [m[i] for m in drc if m[i] is not None]
        t = [m[i] for m in tmp if m[i] is not None]
        x = sum(math.sin(math.radians(a)) for a in d) / len(d) if d else 0.0
        y = sum(math.cos(math.radians(a)) for a in d) / len(d) if d else 0.0
        z = [m[i] for m in zz if m[i] is not None]
        wet = wet_n = None
        if i - 5 > i0:
            sums = []
            for m in pcp:
                w = m[i - 5:i + 1]
                if all(v is not None for v in w):
                    sums.append(sum(w))
            wet_n = len(sums)
            if sums and len(sums) >= cover * len(pcp):
                wet = round(sum(v >= wet_mm for v in sums) / len(sums), 2)
        steps.append({
            "valid": h["time"][i] + "Z",
            "dir": round(math.degrees(math.atan2(x, y)) % 360) if d else None,
            "agree": round(math.hypot(x, y), 2) if d else None,
            "wind": [round(pct(s, q)) for q in (0.1, 0.5, 0.9)],
            "temp": [round(pct(t, q), 1) for q in (0.1, 0.5, 0.9)] if t else None,
            "wet": wet,
            "wet_n": wet_n,
            "n": len(s),
            "z700": round(pct(z, 0.5)) if z else None,
        })
        if model_id == east_wind.MODEL:
            own = [(h.get(f"wind_{x}_700hPa{suffix}") or [None] * (i + 1))[i] for x in ("direction", "speed")]      # the unperturbed member: its key has no "_memberNN"
            steps[-1] |= {"control": None if None in own else own, "mean": east_wind.mean(d, s)}
    return {"grid": [data.get("latitude"), data.get("longitude")], "steps": steps,
            "days": reduce_days(h, pcp, i0, wet_day_mm, cover) if pcp else {}}


# ---------- rendering ----------

def compass(deg):
    return "–" if deg is None else COMPASS[int((deg + 11.25) // 22.5) % 16]


def utc(valid):
    return dt.datetime.strptime(valid, "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)


def mt_label(valid, with_day=True):
    t = utc(valid).astimezone(MT)
    return t.strftime("%a %m/%d %H") if with_day else t.strftime("%H")


def run_label(rc):
    return f"{rc[:4]}-{rc[4:6]}-{rc[6:8]} {rc[8:]}z" if rc else "none yet"


def clock(t):
    return dt.datetime.fromisoformat(t).astimezone(MT).strftime("%-I:%M %p").replace("AM", "am").replace("PM", "pm")


def run_desc(r):
    """Run label for headers; flags a short run (06z/18z IFS) that Open-Meteo pads with the older run."""
    if not r:
        return run_label(None)
    if r.get("early"):
        return f"{run_label(r['run'])} (our own early read from ECMWF's files, saved {clock(r['early'])} MT; Open-Meteo's copy replaces it)"
    own = r.get("own_until")
    if not own:
        return run_label(r["run"])
    t = dt.datetime.fromisoformat(own).astimezone(MT)
    return f"{run_label(r['run'])} (older run after {t.strftime('%a %m/%d %H')}h MT)"


def fmt_temp(t):
    return "–" if not t else f"{t[1]:.0f} ({t[0]:.0f}/{t[2]:.0f})"


def terrain_class(site, model_id, z700):
    """Where 700 hPa sits at this step: 'ground' (under the model's own ground: extrapolated, not a
    real wind), 'below' (real, but below the site's summit or plot: regional flow), 'ok', or None
    (no height in this run, or no terrain numbers for this model in flow.json)."""
    grid = (site.get("grid_m") or {}).get(model_id)
    target = site.get("target_m")
    if z700 is None or grid is None:
        return None
    if z700 < grid:
        return "ground"
    if target is not None and z700 < target:
        return "below"
    return "ok"


def terrain_note(site, model_id, label, steps):
    """One clause per model for a page header: how this run's 700 hPa sat against the terrain."""
    cls = [(terrain_class(site, model_id, st.get("z700")), st.get("z700")) for st in steps]
    known = [(c, z) for c, z in cls if c]
    if not known:
        return f"{label}: no 700 hPa height in this run (terrain check not possible)"
    n = len(known)
    ground = sum(1 for c, _ in known if c == "ground")
    below = [site["target_m"] - z for c, z in known if c == "below"]
    parts = []
    if ground:
        parts.append(f"under the model's ground on {ground}/{n} steps (wind and temperature hidden there)")
    if below:
        parts.append(f"regional flow on {len(below)}/{n} steps, {min(below):.0f}–{max(below):.0f} m below the target")
    if n - ground - len(below):
        parts.append(f"at or above the target on {n - ground - len(below)}/{n} steps")
    return f"{label}: " + "; ".join(parts)


def headline_terrain(site, runs, cfg):
    """Short label for a site's summary title, from the table models' steps in the summary window."""
    known = []
    for m in cfg["models"]:
        r = runs.get(m["id"])
        for st in (r["sites"].get(site["code"], {}).get("steps", []) if r else []):
            c = terrain_class(site, m["id"], st.get("z700"))
            if c:
                known.append((c, st.get("z700")))
    if not known:
        return ""
    ground = sum(1 for c, _ in known if c == "ground")
    below = [site["target_m"] - z for c, z in known if c == "below"]
    if ground * 2 >= len(known):
        return " · 700 hPa under the model's ground on most steps: no wind or temperature"
    if len(below) * 2 >= len(known):
        return f" · 700 hPa = regional flow, ~{sorted(below)[len(below) // 2]:.0f} m below the summit"
    return ""


def missing_note(site, runs, cfg):
    gone = [m["label"] for m in cfg["models"]
            if runs.get(m["id"]) and runs[m["id"]]["sites"].get(site["code"], {}).get("error")]
    return f"No {' or '.join(gone)} data for this site in this run (fetch failed; retried next check)." if gone else ""


def fmt_wind(st, flag, cls=None):
    if cls == "ground":
        return "below ground"
    w = f"{st['wind'][0]}/{st['wind'][1]}/{st['wind'][2]}"
    if st["wet"] is not None and st["wet"] >= flag["wet_fraction"] and st["wind"][1] >= flag["wind_p50_kt"]:
        return f"**{w}**"
    return w


def fmt_wet(wet, n=None):
    if wet is None:
        return "– (few members)" if n else "–"
    return f"{round(wet * 100)}%"


LEGEND = (
    "700 hPa, ECMWF ensembles on the raw ~25 km grid (51 members each). **Dir**: ensemble-mean "
    "direction and agreement (100% = all members the same way). **kt**: wind p10/p50/p90. "
    "**°C**: temperature p50 (p10/p90). **Wet**: share of members with ≥{wet} mm in the 6 h ending "
    "at that time: timing and agreement only, never amounts; \"few members\" = under {cov}% of members "
    "had complete data, so no share is given. **Bold** wind: median ≥{fw} kt while "
    "≥{fp}% of members are wet (P6 check, not a call). **below ground**: 700 hPa is under this model's "
    "own terrain here, so its wind and temperature are extrapolated and hidden. Times MT."
)


def render_site(site, runs, cfg, dupes):
    labels = [m["label"] for m in cfg["models"]]
    ids = {m["label"]: m["id"] for m in cfg["models"]}
    lines = [f"# {site['code']} {site['name']} ({site['for']}): 700 hPa flow", ""]
    grid = next((r["sites"][site["code"]]["grid"] for r in runs.values()
                 if r and r["sites"][site["code"]].get("grid")), None)
    g = f"Grid cell {grid[0]:.2f}, {grid[1]:.2f}" if grid else "Grid cell unknown"
    if dupes:
        g += f" (same cell as {', '.join(dupes)})"
    lines.append(g + ". Runs: " + "; ".join(
        f"{m['label']} ENS {run_desc(runs[m['id']])}"
        for m in cfg["models"]) + ".")
    miss = missing_note(site, runs, cfg)
    if miss:
        lines += ["", f"**{miss}**"]
    if site.get("target_m") and site.get("grid_m"):
        grids = ", ".join(f"{m['label']} {site['grid_m'][m['id']]:,} m" for m in cfg["models"] if m["id"] in site["grid_m"])
        notes = "; ".join(terrain_note(site, m["id"], m["label"], runs[m["id"]]["sites"][site["code"]].get("steps", []))
                          for m in cfg["models"] if runs.get(m["id"]))
        lines += ["", f"Terrain: target {site['target_m']:,} m; model ground {grids}. 700 hPa this run: {notes}. "
                  "Regional flow is what the P6 wind rules were built on; it is not a measured summit wind."]
    lines += ["", LEGEND.format(wet=cfg["wet_mm_6h"], fw=cfg["flag"]["wind_p50_kt"],
                                fp=round(cfg["flag"]["wet_fraction"] * 100),
                                cov=round(cfg.get("coverage_min", 0.9) * 100)), ""]
    by_valid = {}
    for m in cfg["models"]:
        r = runs[m["id"]]
        for st in (r["sites"][site["code"]]["steps"] if r else []):
            by_valid.setdefault(st["valid"], {})[m["label"]] = st
    head = "| MT |" + "".join(f" {l} dir | {l} kt | {l} °C | {l} wet |" for l in labels)
    lines += [head, "|---|" + "---|" * (4 * len(labels))]
    for v in sorted(by_valid):
        row = f"| {mt_label(v)} |"
        for l in labels:
            st = by_valid[v].get(l)
            if not st:
                row += " | | | |"
                continue
            cls = terrain_class(site, ids[l], st.get("z700"))
            if cls == "ground":
                row += f" – | below ground | – | {fmt_wet(st['wet'], st.get('wet_n'))} |"
                continue
            agree = "" if st["agree"] is None else f" {round(st['agree'] * 100)}%"
            row += (f" {compass(st['dir'])}{agree} | {fmt_wind(st, cfg['flag'])} | "
                    f"{fmt_temp(st['temp'])} | {fmt_wet(st['wet'], st.get('wet_n'))} |")
        lines.append(row)
    return "\n".join(lines) + "\n"


def day_cell(steps, flag, site=None, model_id=None):
    """Wettest 6 h step of the day; if nothing is meaningfully wet, the day's max median wind.
    Steps where 700 hPa is under the model's ground show no wind, direction or temperature."""
    if not steps:
        return ""
    cls = (lambda st: terrain_class(site, model_id, st.get("z700"))) if site else (lambda st: None)
    wet_steps = [s for s in steps if s["wet"] is not None]
    best = max(wet_steps, key=lambda s: (s["wet"], s["wind"][1]), default=None)
    if best is None or best["wet"] < 0.2:
        aloft = [s for s in steps if cls(s) != "ground"]
        if not aloft:
            return "dry · 700 hPa below model ground"
        top = max(aloft, key=lambda s: s["wind"][1])
        return f"dry · max {compass(top['dir'])} {top['wind'][1]} kt"
    head = f"{fmt_wet(best['wet'])} wet in 6 h to {mt_label(best['valid'], False)}h"
    if cls(best) == "ground":
        return head + " · 700 hPa below model ground"
    temp = f" · {best['temp'][1]:.0f}°C" if best["temp"] else ""
    return f"{head} · {compass(best['dir'])} {fmt_wind(best, flag)} kt{temp}"


def render_summary(runs, cfg, dupes, stale=()):
    labels = [m["label"] for m in cfg["models"]]
    newest = max((dt.datetime.strptime(r["run"], "%Y%m%d%H").replace(tzinfo=dt.timezone.utc)
                  for r in runs.values() if r), default=None)
    lines = ["# 700 hPa flow summary (lane B)", "",
             "Runs: " + "; ".join(f"{m['label']} ENS {run_desc(runs[m['id']])}"
                                  for m in cfg["models"]) + ".", "",
             *([stale_line(stale), ""] if stale else []),
             "Each cell is the day's wettest 6 h step (MT): share of members wet, then 700 hPa "
             "direction, wind p10/p50/p90 kt and median °C at that step. \"dry\" = no step ≥20% wet; "
             "then the day's strongest median wind. Raw grid: timing, flow and agreement, not amounts. "
             "A title marked \"regional flow\" means 700 hPa runs below that summit (the P6 rules were built "
             "on that kind of number; it is not a summit wind); \"under the model's ground\" means there is no "
             "real 700 hPa wind there in this model. 6-hourly detail and the terrain line per site: "
             "`latest/<CODE>.md`.", ""]
    if newest is None:
        return "\n".join(lines + ["No runs yet."]) + "\n"
    end = newest + dt.timedelta(days=cfg["summary_days"])
    for site in cfg["sites"]:
        code = site["code"]
        title = f"## {code} {site['name']} ({site['for']})"
        if dupes.get(code):
            title += f" (same grid cell as {', '.join(dupes[code])})"
        title += headline_terrain(site, runs, cfg)
        lines += [title, ""]
        miss = missing_note(site, runs, cfg)
        if miss:
            lines += [f"**{miss}**", ""]
        lines += ["| Day |" + "".join(f" {l} |" for l in labels), "|---|" + "---|" * len(labels)]
        days = {}
        for m in cfg["models"]:
            r = runs[m["id"]]
            for st in (r["sites"][code]["steps"] if r else []):
                if utc(st["valid"]) > end:
                    continue
                day = utc(st["valid"]).astimezone(MT).strftime("%a %m/%d")
                days.setdefault((utc(st["valid"]).astimezone(MT).date(), day), {}).setdefault(
                    m["id"], []).append(st)
        for (_, day), per in sorted(days.items()):
            lines.append(f"| {day} |" + "".join(f" {day_cell(per.get(m['id'], []), cfg['flag'], site, m['id'])} |"
                                                for m in cfg["models"]))
        lines.append("")
    return "\n".join(lines)


# ---------- trend and confidence ----------

def load_history(root, model_id):
    return {f.stem: json.loads(f.read_text()) for f in sorted((root / "runs" / model_id).glob("*.json"))}


def back(rc, hours):
    t = dt.datetime.strptime(rc, "%Y%m%d%H") - dt.timedelta(hours=hours)
    return t.strftime("%Y%m%d%H")


def confidence(spread, drift, n):
    """First-guess heuristic, to calibrate against live/ logs: agreement across models (spread of the
    wet-day share, in points) and run-to-run drift (change vs the run 24 h earlier, in points)."""
    if n < 3:
        return "–"
    if spread > 50 or (drift is not None and drift > 30):
        c = "low"
    elif spread <= 25 and (drift is None or drift <= 15):
        c = "high"
    else:
        c = "medium"
    return c + (" (no trend yet)" if drift is None else "")


FAMILIES = ("ecmwf_ifs025_ensemble", "ncep_gefs05")


def family_cell(latest, code, d):
    """IFS ENS vs GEFS daily water at one site: 'p50/p90 · p50/p90', plus which family is wetter.
    Per day, so a split on one day doesn't carry to the next (the Utah plume SKEW flag is cumulative)."""
    v = []
    for mid in FAMILIES:
        x = latest.get(mid, {}).get("sites", {}).get(code, {}).get("days", {}).get(d)
        if not x or x["hours"] < 23 or not x.get("water_in"):   # a whole day (23 h in March), as app_data.py: a 12z run's today is 19 h
            return "–"
        v.append(x["water_in"])
    (i10, i50, i90), (g10, g50, g90) = v
    cell = f"{i50:.2f}/{i90:.2f} · {g50:.2f}/{g90:.2f}"

    def ratio(a, b):
        return max(a, b) / max(min(a, b), 0.01)
    if max(i50, g50) >= 0.05 and ratio(i50, g50) >= 2:
        cell += f" **{'IFS' if i50 > g50 else 'GEFS'} wetter**"
    elif max(i90, g90) >= 0.15 and ratio(i90, g90) >= 2:
        cell += f" **{'IFS' if i90 > g90 else 'GEFS'} wet tail**"
    return cell


def render_trend(cfg, hist, stale=()):
    """hist: {model id: {run: data}}. One table per site: days with a signal in any model."""
    labels = {m["id"]: m["label"] for m in cfg["models"]}
    latest = {mid: runs[max(runs)] for mid, runs in hist.items() if runs}
    if not latest:
        return "# Trend and confidence\n\nNo runs yet.\n"
    newest = max(r["run"] for r in latest.values())
    horizon = (dt.datetime.strptime(newest, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc)
               + dt.timedelta(days=cfg.get("trend_days", 10))).astimezone(MT).date().isoformat()
    lines = ["# Trend and confidence (lane B, all ensembles)", "",
             "Latest runs: " + "; ".join(f"{labels[m]} {run_desc(r)}" for m, r in latest.items()) + ".", "",
             *([stale_line(stale), ""] if stale else []),
             "Per MT day, for each target. **Signal** = share of members with measurable water that day "
             "(≥1 mm), averaged over the models (lowest–highest model). **Water** = median of the models' median daily "
             "water (lowest–highest model), raw ~25 km grid: compare runs and models, never use as a "
             "mountain total. **Δ 24 h / 48 h** = change vs each model's run 24 / 48 h earlier: net signal "
             "change (models averaged, so opposite moves cancel), then in brackets the typical move of one model "
             "(mean of the absolute changes), then the median water change. **Confidence** = how far to trust the "
             "signal (agreement and stability), not the chance of snow. First-guess heuristic: high = models "
             "within 25 points and each moved ≤15 points on average since yesterday; low = spread >50 or a "
             "typical move >30; (n) = models counted. Calibrate it in `live/`. "
             "**IFS · GEFS** = each family's own daily water (p50/p90, raw grid) and, in bold, which family is "
             "wetter that day (p50s ≥2× apart with one ≥0.05\", or a wet tail: p90s ≥2× apart with one ≥0.15\"). "
             "\"–\" = one of them holds only part of that day. Per day, unlike the Alta plume SKEW flag, which is cumulative and carries an early flag to every "
             "later day: use this column to see which days the families disagree on. Raw grid amounts are far too "
             "low, and GEFS sits on a coarser 0.5° grid, so it may read drier than IFS in mountain flow: trust "
             "the days flagged more than the direction, and check the direction on the plume image.", ""]
    if east_wind.MODEL in labels:
        lines += [east_wind.line(latest.get(east_wind.MODEL), compass), ""]
    for site in cfg["sites"]:
        code = site["code"]
        days = sorted({d for r in latest.values() for d, v in r["sites"].get(code, {}).get("days", {}).items()
                       if v["hours"] >= 18 and d <= horizon})
        rows, quiet, thin = [], 0, []
        gone = [labels[mid] for mid, r in latest.items() if r["sites"].get(code, {}).get("error")
                or (code not in r["sites"] and r["sites"])]
        for d in days:
            now, d24, d48, wat24, wat48 = {}, [], [], [], []
            for mid, r in latest.items():
                v = r["sites"].get(code, {}).get("days", {}).get(d)
                if not v or v["hours"] < 18:
                    continue
                if v.get("p_wet") is None:
                    thin.append(f"{labels[mid]} {dt.date.fromisoformat(d):%a %m/%d} ({v.get('n_valid')}/{v.get('n_members')})")
                    continue
                now[mid] = v
                for hrs, dsig, dwat in ((24, d24, wat24), (48, d48, wat48)):
                    old = hist[mid].get(back(r["run"], hrs))
                    ov = old and old["sites"].get(code, {}).get("days", {}).get(d)
                    if ov and ov["hours"] >= 18 and ov.get("p_wet") is not None:
                        dsig.append(v["p_wet"] - ov["p_wet"])
                        dwat.append(v["water_in"][1] - ov["water_in"][1])
            if not now:
                continue
            sig = [v["p_wet"] for v in now.values()]
            wat = sorted(v["water_in"][1] for v in now.values())
            if max(sig) < 0.2 and max(v["water_in"][2] for v in now.values()) < 0.1:
                quiet += 1
                continue
            mean_sig = sum(sig) / len(sig)
            med_w = wat[len(wat) // 2]
            spread = (max(sig) - min(sig)) * 100
            # Typical move of one model, not the net move: +40 / -40 / 0 is 27 points of churn, not 0 (audit F-05)
            drift = sum(abs(x) for x in d24) / len(d24) * 100 if d24 else None

            def delta(ds, ws):
                if not ds:
                    return "–"
                net = round(sum(ds) / len(ds) * 100) + 0  # + 0 turns -0 into 0
                return (f"{net:+d} pts ({sum(abs(x) for x in ds) / len(ds) * 100:.0f} typ), "
                        f"{sorted(ws)[len(ws) // 2]:+.2f}\"")
            lead = (dt.date.fromisoformat(d) - dt.datetime.strptime(newest, "%Y%m%d%H").date()).days
            fam = family_cell(latest, code, d)
            rows.append(f"| {dt.date.fromisoformat(d):%a %m/%d} (D+{lead}) | {mean_sig * 100:.0f}% "
                        f"({min(sig) * 100:.0f}–{max(sig) * 100:.0f}) | {med_w:.2f}\" ({wat[0]:.2f}–{wat[-1]:.2f}) | "
                        f"{delta(d24, wat24)} | {delta(d48, wat48)} | {confidence(spread, drift, len(now))} ({len(now)}) | {fam} |")
        lines += [f"## {code} {site['name']} ({site['for']})", ""]
        if rows:
            lines += ["| Day | Signal | Water (raw grid) | Δ 24 h | Δ 48 h | Confidence | IFS · GEFS p50/p90 |",
                      "|---|---|---|---|---|---|---|", *rows]
        lines += [f"{'' if not rows else chr(10)}{quiet} other day(s) in the next {cfg.get('trend_days', 10)}: "
                  f"no model with a signal."]
        if gone:
            lines.append(f"**No data for this site in the latest {', '.join(gone)} run (fetch failed; retried next "
                         "check): the columns above use the other models only.**")
        if thin:
            lines.append("Left out for missing members (complete/total): " + "; ".join(thin) + ".")
        lines.append("")
    return "\n".join(lines) + "\n"


# ---------- main ----------

def past_days_for(inits, now):
    """Days of past data the request needs so that every run's start hour is in the response.
    Without it the response starts at 00 UTC today, and a run that lands after midnight UTC (AIGEFS 12z
    lands ~23-24Z, its 18z the next morning) fails every site with "run time ... not in response" and is
    dropped on every check until a run lands the same UTC day (AIGEFS stuck, Dec 19-21 2026)."""
    return max([(now.date() - t.date()).days for t in inits] + [0])


# Stale-run flag. A model's newest stored run older than this many hours at the check is flagged in the
# manifest ("stale_runs") and on summary.md / trend.md. 6-hourly models land ~6-11 h after their start
# time, so the newest run is normally under ~17 h old; 30 h means about four cycles in a row were lost.
# WeatherNext 2 runs 00z/12z only and lands ~10 h after, so it is normally under ~22 h old: 36 h.
STALE_HOURS = 30
STALE_HOURS_BY_MODEL = {"google_weathernext2_ensemble": 36}


def stale_runs(allruns, models, now):
    """Models whose newest stored run is older than its limit, or that have no stored run at all."""
    out = []
    for m in models:
        limit = STALE_HOURS_BY_MODEL.get(m["id"], STALE_HOURS)
        r = allruns.get(m["id"])
        run = dt.datetime.strptime(r["run"], "%Y%m%d%H").replace(tzinfo=dt.timezone.utc) if r else None
        age = round((now - run).total_seconds() / 3600) if run else None
        if run is None or age > limit:
            out.append({"model": m["id"], "label": m["label"], "run": r["run"] if r else None,
                        "age_h": age, "limit_h": limit})
    return out


def stale_line(stale):
    """One warning line for the pages, or "" when every model is current."""
    if not stale:
        return ""
    parts = [f"{x['label']} {run_label(x['run'])} ({x['age_h']} h old, limit {x['limit_h']} h)" if x["run"]
             else f"{x['label']} (no stored run)" for x in stale]
    return ("**Stale run: " + "; ".join(parts) + ". Newer runs of this model are not reaching the archive; "
            "its numbers here are old.**")


REPEAT_WAIT_H = 2       # Open-Meteo replaces a run after ~6 h, so a longer wait could lose it
REPEAT_MIN_DAYS = 10    # wet site-days needed to call it a repeat: fewer is a dry pattern, where equal numbers mean nothing


def repeats(new, old):
    """How many wet site-days the two runs share if the water is the same on every one, else 0. Open-Meteo can name
    a new run while still serving the last one's precipitation (AIGEFS 06z Dec 16 and 12z Dec 21 2026: wind new, water old)."""
    end = min([dt.datetime.fromisoformat(r["own_until"]).astimezone(MT).date().isoformat()
               for r in (new, old) if r.get("own_until")] + ["9999"])   # from there on a short run is the older run by design
    n = 0
    for code, s in new["sites"].items():
        was = old["sites"].get(code, {}).get("days", {})
        for d, x in s.get("days", {}).items():
            y = was.get(d)
            if d >= end or not y or x["hours"] != y["hours"] or not x["water_in"] or not y["water_in"] \
                    or not max(x["water_in"] + y["water_in"]):
                continue
            if (x["water_in"], x["p_wet"]) != (y["water_in"], y["p_wet"]):
                return 0
            n += 1
    return n if n >= REPEAT_MIN_DAYS else 0


def early_run(folder, cfg):
    """early_ens.py's newest run as a run of runs/, for trend.md: each day's water, worked out as every other run's. Its six-hour water is spread evenly over the hours, as Open-Meteo spreads it past hour 144."""
    j = json.loads((folder / "european" / f"{json.loads((folder / 'manifest.json').read_text())['run']}.json").read_text())
    start, every = dt.datetime.strptime(j["run"], "%Y%m%d%H"), j["every_h"]
    hours = [(start + dt.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M") for h in range(j["hours"] + 1)]
    sites = {}
    for s in cfg["sites"]:
        each = [[0.0, *((b - a) / 100 / every for a, b in zip(m, m[1:]) for _ in range(every))] for m in j["cells"][s["code"]]]
        if any(len(m) != len(hours) for m in each):
            raise ValueError(f"{s['code']}: a member doesn't reach hour {j['hours']}")
        sites[s["code"]] = {"steps": [], "days": reduce_days({"time": hours}, each, 0, cfg.get("wet_day_mm", 1.0), cfg.get("coverage_min", 0.9))}
    return {"run": j["run"], "early": j["saved"], "sites": sites}


def load_latest(root, model_id):
    files = sorted((root / "runs" / model_id).glob("*.json"))
    return json.loads(files[-1].read_text()) if files else None


def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    now = dt.datetime.now(dt.timezone.utc)
    mpath = root / "manifest.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else {}
    models = cfg["models"]
    shown = [m for m in models if m.get("table", True)]

    # 1. Which models have a new full-length run, or a stored run with sites still missing?
    codes = [s["code"] for s in cfg["sites"]]
    todo, own, need, prev = {}, {}, {}, {}
    for m in models:
        run, end = model_meta(m.get("meta", m["id"]))
        rc = run.strftime("%Y%m%d%H") if run else None
        path = root / "runs" / m["id"] / f"{rc}.json" if rc else None
        have = bool(path and path.exists())
        old = json.loads(path.read_text()) if have else None
        missing = (old or {}).get("missing") or []
        short = bool(run and end and end < run + dt.timedelta(days=cfg["forecast_days"] - 2))
        print(f"{m['label']}: latest run {rc}; ends {end:%m-%d %HZ}{' (short run)' if short else ''}; archived={have}"
              f"{'; missing ' + ','.join(missing) if missing else ''}"
              if end else f"{m['label']}: latest run {rc}; archived={have}")
        newest = max((f.stem for f in (root / "runs" / m["id"]).glob("*.json") if f.stem <= f"{now:%Y%m%d%H}"), default="")
        if rc and rc < newest:
            # Open-Meteo serves only its newest run, so an older name is a wrong label, never a missed run to fill in
            # (GEFS "00z" of Dec 22 2026 was the 18z); the same goes for that older run's missing sites.
            print(f"{m['label']}: not fetched, Open-Meteo names {rc} but {newest} is already stored; retry next check")
            continue
        if run and run.hour in cfg["run_hours_utc"] and (not have or missing):
            todo[m["id"]] = run
            need[m["id"]] = set(missing) if have else set(codes)
            if have:
                prev[m["id"]] = old
            if short:
                own[m["id"]] = end.isoformat(timespec="minutes")

    # 2. Fetch and reduce (a stored run with missing sites only fetches those)
    new = {mid: prev.get(mid) or {"model": mid, "run": run.strftime("%Y%m%d%H"), "fetched": now.isoformat(timespec="minutes"),
                                  **({"own_until": own[mid]} if mid in own else {}), "sites": {}}
           for mid, run in todo.items()}
    for site in cfg["sites"] if todo else []:
        want = [m for m in models if m["id"] in todo and site["code"] in need[m["id"]]]
        if not want:
            continue
        suffix = {m["id"]: (f"_{m.get('suffix', m['id'])}" if len(want) > 1 else "") for m in want}
        data = fetch_site(site, want, cfg["forecast_days"], past_days_for([todo[m["id"]] for m in want], now))
        time.sleep(2)
        if data and site.get("target_m") and data.get("elevation") is not None \
                and abs(data["elevation"] - site["target_m"]) > 50:
            print(f"  {site['code']}: Open-Meteo target elevation is now {data['elevation']} m, flow.json says "
                  f"{site['target_m']} m: recheck target_m and grid_m")
        for m in want:
            mid = m["id"]
            try:
                if not data:
                    raise ValueError("no response")
                new[mid]["sites"][site["code"]] = reduce_site(data, mid, todo[mid], cfg["wet_mm_6h"], suffix[mid],
                                                              cfg.get("wet_day_mm", 1.0), cfg.get("coverage_min", 0.9))
            except Exception as e:
                print(f"  {site['code']} {mid}: {e}")
                new[mid]["sites"][site["code"]] = {"grid": None, "steps": [], "error": str(e)}

    # 3. Keep a model only if its run didn't change mid-fetch and at least one site worked; a run with
    #    failed sites is stored with "missing" and those sites are retried on later checks.
    meta_of = {m["id"]: m.get("meta", m["id"]) for m in models}
    waiting = {k: v for k, v in (manifest.get("flow_waiting") or {}).items() if k not in todo}     # a check that skipped a model leaves its clock running
    for mid, run in todo.items():
        after = model_run(meta_of[mid])
        sites = new[mid]["sites"]
        ok = sum(1 for c in codes if sites.get(c, {}).get("steps"))
        if after != run or ok == 0:
            print(f"{mid}: dropped (run now {after}, {ok} site(s) ok); retry next check")
            continue
        last = None if mid in prev else load_latest(root, mid)
        same = repeats(new[mid], last) if last else 0
        if same:
            w = (manifest.get("flow_waiting") or {}).get(mid) or {}
            since = w["since"] if w.get("run") == new[mid]["run"] else now.isoformat(timespec="minutes")
            why = f"water is the same as {last['run']}'s on all {same} wet site-days, first seen {since}"
            if now - dt.datetime.fromisoformat(since) < dt.timedelta(hours=REPEAT_WAIT_H):
                waiting[mid] = {"run": new[mid]["run"], "since": since}
                print(f"{mid}: {new[mid]['run']} not stored yet: {why}; retry next check, stored anyway after {REPEAT_WAIT_H} h")
                continue
            new[mid]["water_repeats"] = last["run"]
            print(f"{mid}: storing {new[mid]['run']} though its {why}: waited {REPEAT_WAIT_H} h")
        missing = [c for c in codes if not sites.get(c, {}).get("steps")]
        if missing:
            new[mid]["missing"] = missing
        else:
            new[mid].pop("missing", None)
        if mid in prev:
            new[mid]["patched"] = now.isoformat(timespec="minutes")
        out = root / "runs" / mid / f"{new[mid]['run']}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(new[mid], separators=(",", ":")) + "\n")
        print(f"{mid}: stored run {new[mid]['run']} ({ok}/{len(codes)} sites"
              f"{'; missing ' + ','.join(missing) + ', retried next check' if missing else ''})")

    # 4. Prune old runs
    cutoff = now - dt.timedelta(days=cfg.get("keep_days", 7))
    # Model folders only: runs/nbm/ is fetch_nbm.py's (12-digit stamps) and it prunes its own.
    for m in models:
        for f in (root / "runs" / m["id"]).glob("*.json"):
            if dt.datetime.strptime(f.stem, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc) < cutoff:
                f.unlink()

    # 5. Render latest/
    allruns = {m["id"]: load_latest(root, m["id"]) for m in models}
    runs = {m["id"]: allruns[m["id"]] for m in shown}
    tcfg = dict(cfg, models=shown)
    cells = {}
    for site in cfg["sites"]:
        for r in runs.values():
            g = r and r["sites"].get(site["code"], {}).get("grid")
            if g:
                cells.setdefault(tuple(g), []).append(site["code"])
                break
    dupes = {c: [o for o in codes if o != c] for codes in cells.values() for c in codes if len(codes) > 1}
    stale = stale_runs(allruns, models, now)
    early = None
    if any(runs.values()):
        latest = root / "latest"
        latest.mkdir(parents=True, exist_ok=True)
        for f in latest.glob("*.md"):  # this script's pages only: nbm.md and nws.md have their own steps (audit F-06)
            if f.name not in ("nbm.md", "nws.md"):
                f.unlink()
        for site in cfg["sites"]:
            if all(r and site["code"] in r["sites"] for r in runs.values() if r):
                (latest / f"{site['code']}.md").write_text(render_site(site, runs, tcfg, dupes.get(site["code"], [])))
        (latest / "summary.md").write_text(render_summary(runs, tcfg, dupes, stale))
        hist = {m["id"]: load_history(root, m["id"]) for m in models}
        try:
            early = early_run(pathlib.Path(sys.argv[3]), cfg) if len(sys.argv) > 3 else None
        except Exception as e:  # noqa: BLE001  a spare: without it the page is what it always was
            print(f"::warning::our own early European read is not used: {type(e).__name__}: {e}")
        if early and early["run"] > max(hist[FAMILIES[0]], default=""):
            hist[FAMILIES[0]][early["run"]] = early
        else:
            early = None
        (latest / "trend.md").write_text(render_trend(cfg, hist, stale))

    manifest.update({
        "last_check": now.isoformat(timespec="minutes"),
        "source_sha": os.environ.get("GITHUB_SHA"),
        "latest_runs": {m["id"]: (allruns[m["id"]] or {}).get("run") for m in models},
        "flow_status": {m["id"]: {"run": r["run"], "fetched": r.get("fetched"), "patched": r.get("patched"),
                                  "own_until": r.get("own_until"), "sites_missing": r.get("missing", [])}
                        for m in models if (r := allruns[m["id"]])},
        "flow_waiting": waiting,
        "early": early and early["run"],
        "stale_runs": [{k: x[k] for k in ("model", "run", "age_h", "limit_h")} for x in stale],
        "stored_this_check": sorted(k for k in todo if (root / "runs" / k / f"{new[k]['run']}.json").exists()),
        "sites": [s["code"] for s in cfg["sites"]],
    })
    mpath.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print("done:", json.dumps(manifest["latest_runs"]))


if __name__ == "__main__":
    main()
