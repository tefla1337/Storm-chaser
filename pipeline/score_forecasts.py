#!/usr/bin/env python3
"""Score every logged forecast against SNOTEL, and against the NBM as it stood when we forecast.

Run by .github/workflows/obs.yml after fetch_obs.py. No Claude usage.
Usage: score_forecasts.py <main_checkout> <obs_archive_dir> <flow_checkout_or_empty>

Inputs
  <main>/live/forecasts.csv       one row per site per storm window, appended by the daily brief
                                  (pipeline/SCAN.md, "Forecast log"). Water in inches; window in
                                  calendar days MT (midnight to midnight, like SNOTEL's daily water).
  <obs>/daily/*.json              SNOTEL snapshots from fetch_obs.py (daily_water, daily_depth)
  <flow>/runs/nbm/*.json          NBM by site per fetch (kept 7 days on the flow branch)

Outputs (into the obs archive, so they ride the obs branch)
  scores/nbm_frozen.json          NBM window total per forecast row, frozen the first time it is seen
                                  (run files expire after 7 days, so freeze early)
  scores/scored.csv               every scored row
  latest/scorecard.md             summary: range hit rate, error vs NBM, bias, by confidence and
                                  lead, and storms that fell with no forecast logged

Why: written verifications cover the 2-3 storms a month worth chasing. This scores every forecast
automatically, so calibration and "do we beat the Blend?" are measured weekly, not guessed.
Caveats: SNOTEL sites sit lower and more sheltered than the resorts; water is the clean measure,
depth change is rough (settling). NBM mornings run 6 am to 6 am MT, so its window is shifted 6 h
later than SNOTEL's calendar day. Ski quality and wind are not scored here.
"""
import csv
import datetime as dt
import json
import pathlib
import statistics as st
import sys

MIN_STORM = 0.5      # inches of water (site mean) in a run of wet days = a storm worth forecasting
WET_DAY = 0.1        # a day counts as wet at this much water
FIELDS = ["issued", "site", "start", "end", "water_ml", "water_lo", "water_hi", "snow_ml",
          "conf", "source", "note"]


def d(s):
    return dt.date.fromisoformat(s.strip())


def load_obs(obs_dir):
    """Merge daily snapshots: per station, date -> water / depth (newest snapshot wins)."""
    water, depth, site_of = {}, {}, {}
    files = sorted((obs_dir / "daily").glob("*.json"))
    for f in files:
        try:
            snap = json.loads(f.read_text())
        except Exception:
            continue
        for trip, s in snap.get("stations", {}).items():
            site_of[trip] = s.get("site")
            for k, v in (s.get("daily_water") or {}).items():
                if v is not None:
                    water.setdefault(trip, {})[k] = v
            for k, v in (s.get("daily_depth") or {}).items():
                if v is not None:
                    depth.setdefault(trip, {})[k] = v
    last_day = None
    for w in water.values():
        if w:
            m = max(w)
            last_day = m if last_day is None or m > last_day else last_day
    return water, depth, site_of, (d(last_day) if last_day else None)


def site_series(site, water, site_of):
    """Mean daily water across a site's stations (dates where all reporting stations agree to exist)."""
    trips = [t for t, s in site_of.items() if s == site]
    out = {}
    dates = set()
    for t in trips:
        dates |= set(water.get(t, {}))
    for k in dates:
        vals = [water[t][k] for t in trips if k in water.get(t, {})]
        if vals:
            out[k] = sum(vals) / len(vals)
    return out


def window_sum(series, start, end):
    days = [(start + dt.timedelta(n)).isoformat() for n in range((end - start).days + 1)]
    if any(x not in series for x in days):
        return None
    return round(sum(series[x] for x in days), 2)


def depth_gain(site, depth, site_of, start, end):
    """Rough: max depth in the window minus depth the day before. Settling makes this low-biased."""
    gains = []
    for t, s in site_of.items():
        if s != site:
            continue
        dd = depth.get(t, {})
        before = dd.get((start - dt.timedelta(1)).isoformat())
        inside = [dd.get((start + dt.timedelta(n)).isoformat()) for n in range((end - start).days + 1)]
        inside = [x for x in inside if x is not None]
        if before is not None and inside:
            gains.append(max(inside) - before)
    return round(sum(gains) / len(gains), 1) if gains else None


def nbm_for(row, flow_dir):
    """NBM window total from the newest NBM fetch at or before the brief (~18:30 UTC on issue day)."""
    if not flow_dir:
        return None
    runs = sorted((flow_dir / "runs" / "nbm").glob("*.json"))
    cutoff = d(row["issued"]).strftime("%Y%m%d") + "1830"
    runs = [r for r in runs if r.stem <= cutoff]
    if not runs:
        return None
    try:
        data = json.loads(runs[-1].read_text())
    except Exception:
        return None
    days = (data.get("sites", {}).get(row["site"]) or {}).get("days") or []
    by_morning = {x["morning"]: x.get("water_in") for x in days}
    start, end = d(row["start"]), d(row["end"])
    mornings = [(start + dt.timedelta(n + 1)).isoformat() for n in range((end - start).days + 1)]
    if any(by_morning.get(m) is None for m in mornings):
        return None
    return round(sum(by_morning[m] for m in mornings), 2)


def find_storms(series, since, until):
    """Runs of wet days summing to MIN_STORM or more, ending on or before `until`."""
    storms, run = [], []
    day = since
    while day <= until:
        v = series.get(day.isoformat())
        if v is not None and v >= WET_DAY:
            run.append((day, v))
        else:
            if run and sum(x[1] for x in run) >= MIN_STORM:
                storms.append((run[0][0], run[-1][0], round(sum(x[1] for x in run), 2)))
            run = []
        day += dt.timedelta(1)
    if run and sum(x[1] for x in run) >= MIN_STORM and run[-1][0] < until:
        storms.append((run[0][0], run[-1][0], round(sum(x[1] for x in run), 2)))
    return storms


def pct(n, k):
    return f"{100 * k / n:.0f}%" if n else "—"


def main():
    main_dir, obs_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    flow_dir = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else None
    log = main_dir / "live" / "forecasts.csv"
    rows = []
    if log.exists():
        with log.open() as f:
            for r in csv.DictReader(line for line in f if not line.startswith("#")):
                if r.get("site") and r.get("start"):
                    rows.append(r)

    water, depth, site_of, last_day = load_obs(obs_dir)
    (obs_dir / "scores").mkdir(parents=True, exist_ok=True)
    (obs_dir / "latest").mkdir(parents=True, exist_ok=True)
    frozen_p = obs_dir / "scores" / "nbm_frozen.json"
    frozen = json.loads(frozen_p.read_text()) if frozen_p.exists() else {}

    scored, pending = [], 0
    for r in rows:
        key = "|".join(r[k] for k in ("issued", "site", "start", "end", "source"))
        if key not in frozen:
            v = nbm_for(r, flow_dir)
            if v is not None:
                frozen[key] = v
        start, end = d(r["start"]), d(r["end"])
        if last_day is None or end > last_day:
            pending += 1
            continue
        obs = window_sum(site_series(r["site"], water, site_of), start, end)
        if obs is None:
            continue
        ml, lo, hi = float(r["water_ml"]), float(r["water_lo"]), float(r["water_hi"])
        nbm = frozen.get(key)
        scored.append({
            **r, "lead": (start - d(r["issued"])).days, "obs_water": obs,
            "hit": lo <= obs <= hi, "err": round(ml - obs, 2),
            "nbm": nbm, "nbm_err": None if nbm is None else round(nbm - obs, 2),
            "obs_depth_gain": depth_gain(r["site"], depth, site_of, start, end),
        })
    frozen_p.write_text(json.dumps(frozen, indent=1, sort_keys=True))

    cols = FIELDS + ["lead", "obs_water", "hit", "err", "nbm", "nbm_err", "obs_depth_gain"]
    with (obs_dir / "scores" / "scored.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)

    # Storms that fell with no forecast logged at 1+ day lead (last 30 days)
    sites = sorted({s for s in site_of.values() if s})
    missed = []
    if last_day:
        since = last_day - dt.timedelta(29)
        for s in sites:
            for a, b, tot in find_storms(site_series(s, water, site_of), since, last_day):
                covered = any(r["site"] == s and d(r["start"]) <= b and d(r["end"]) >= a
                              and d(r["issued"]) < a for r in rows)
                first_log = min((d(r["issued"]) for r in rows), default=None)
                if not covered and first_log and a > first_log:
                    missed.append((s, a, b, tot))

    sysrows = [x for x in scored if x.get("source", "system") in ("", "system")]
    out = ["# Forecast scorecard (generated)", "",
           f"Updated {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%MZ}. Water at SNOTEL (site mean), calendar days MT. "
           f"Last full obs day: {last_day}. Rows logged: {len(rows)}; scored: {len(scored)}; pending: {pending}.",
           "Range = our low-high; if it's meant as roughly 10th-90th percentile, ~80% should hit. "
           "Error = forecast minus observed (positive = too wet). NBM = the Blend at issue time (6 h-shifted window).", ""]
    if not sysrows:
        out.append("No scored forecasts yet.")
    else:
        def block(title, xs):
            n = len(xs)
            hits = sum(1 for x in xs if x["hit"])
            mae = st.mean(abs(x["err"]) for x in xs)
            bias = st.mean(x["err"] for x in xs)
            paired = [x for x in xs if x["nbm_err"] is not None]
            nb = (f"{st.mean(abs(x['err']) for x in paired):.2f} vs NBM {st.mean(abs(x['nbm_err']) for x in paired):.2f} "
                  f"(n={len(paired)}, we're closer in {sum(1 for x in paired if abs(x['err']) < abs(x['nbm_err']))})"
                  if paired else "no NBM pairs")
            storms = len({(x['site'], x['end']) for x in xs})
            return f"| {title} | {n} ({storms} storms) | {pct(n, hits)} | {mae:.2f} | {bias:+.2f} | {nb} |"
        out += ["| Slice | Rows | Range hit | Mean abs err | Bias | Us vs NBM, mean abs err |", "|---|---|---|---|---|---|",
                block("All", sysrows)]
        for c in ("high", "medium", "low"):
            xs = [x for x in sysrows if x["conf"].strip().lower().startswith(c[:3])]
            if xs:
                out.append(block(f"Confidence {c}", xs))
        for name, a, b in (("Lead 1 day", 0, 1), ("Lead 2-3 days", 2, 3), ("Lead 4+ days", 4, 99)):
            xs = [x for x in sysrows if a <= x["lead"] <= b]
            if xs:
                out.append(block(name, xs))
        for s in sites:
            xs = [x for x in sysrows if x["site"] == s]
            if xs:
                out.append(block(f"Site {s}", xs))
        blind = [x for x in scored if x.get("source") == "blind"]
        if blind:
            out.append(block("Blind second forecaster", blind))
        out += ["", "## Latest scored (newest 10)", "| Issued | Site | Window | Ours (lo-hi) | Obs | NBM | Hit |", "|---|---|---|---|---|---|---|"]
        for x in sorted(scored, key=lambda x: (x["end"], x["issued"]))[-10:]:
            out.append(f"| {x['issued']} | {x['site']} | {x['start']}..{x['end']} | {x['water_ml']} ({x['water_lo']}-{x['water_hi']}) "
                       f"| {x['obs_water']} | {x['nbm'] if x['nbm'] is not None else '—'} | {'yes' if x['hit'] else 'no'} |")
    out += ["", f"## Storms with no forecast logged (>= {MIN_STORM}\" water, last 30 days, since logging began)"]
    out += [f"- {s}: {a}..{b}, {t}\"" for s, a, b, t in missed] or ["- none"]
    (obs_dir / "latest" / "scorecard.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:12]))


if __name__ == "__main__":
    main()
