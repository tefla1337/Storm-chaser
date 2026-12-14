#!/usr/bin/env python3
"""Score every logged forecast against SNOTEL, and against the NBM the forecaster saw at issue time.

Run by .github/workflows/obs.yml after fetch_obs.py. No Claude usage.
Usage: score_forecasts.py <main_checkout> <obs_archive_dir> <flow_checkout_or_empty>

Inputs
  <main>/live/forecasts.csv       one row per site per storm window, appended by the daily brief
                                  (pipeline/SCAN.md, "Forecast log"). Water in inches; window in
                                  calendar days MT (midnight to midnight, like SNOTEL's daily water).
  <main>/live/briefs/<issued>.inputs.json   issue-time record (pipeline/issue_record.py): the issue
                                  instant, the NBM snapshot the brief read, and each site's SNOTEL stations
  <obs>/daily/*.json              SNOTEL snapshots from fetch_obs.py (daily_water, daily_depth)
  <flow>/runs/nbm/*.json          NBM by site per fetch (kept 7 days on the flow branch)

Outputs (into the obs archive, so they ride the obs branch)
  scores/ledger.csv               APPEND-ONLY. One row the first time a forecast is scored, with the
                                  per-station daily water it used; a new row (revision + 1) only if the
                                  observations or the station set later change. Never pruned, so a
                                  score survives the 30-day snapshot window (audit F-02, Dec 13 2026).
  scores/nbm_frozen.json          NBM baseline per forecast row, frozen the first time it can be computed:
                                  {value, method, snapshot}. method "matched" = the snapshot named in
                                  the issue record, summed over the forecast's calendar
                                  days MT; "shifted" = older snapshots with ski
                                  mornings only (06-06 MT, six hours late); "legacy" = frozen before
                                  Dec 13 2026's change (audit F-08).
  scores/scored.csv               latest scores. A stored match with no confirming issue ID is "unverified".
  latest/scorecard.md             summary: range hit rate, width, interval score, error vs NBM (matched
                                  windows only), bias, by confidence, lead and site; unscorable rows with
                                  the reason; storms that fell with no forecast logged

Scored population: only rows the brief logs (SCAN rule: most likely water >= 0.15" or the site at WATCH).
Every metric is conditional on that rule (audit F-09). Station set: the stations named in the issue
record, else every station mapped to the site; a day missing at any of them makes the row unscorable,
never a mean of fewer stations (audit F-08). Caveats: SNOTEL sites sit lower and more sheltered than the
resorts; water is the clean measure, depth change is rough (settling). Ski quality and wind are not scored.
"""
import csv
import datetime as dt
import json
import pathlib
import statistics as st
import sys
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
SCORER = "2026-12-13c"
MIN_STORM = 0.5      # inches of water (site mean) in a run of wet days = a storm worth forecasting
WET_DAY = 0.1        # a day counts as wet at this much water
ALPHA = 0.2          # lo-hi is logged as ~P10-P90, a central 80% interval
FIELDS = ["issued", "site", "start", "end", "water_ml", "water_lo", "water_hi", "snow_ml",
          "conf", "source", "note"]
LEDGER = ["key", "revision", "recorded_utc", "scorer", "issued", "site", "start", "end", "source",
          "obs_water", "stations", "daily", "snapshots", "nbm", "nbm_method", "nbm_snapshot", "reason"]


def d(s):
    return dt.date.fromisoformat(s.strip())


def key_of(r):
    return "|".join(r[k] for k in ("issued", "site", "start", "end", "source"))


def load_obs(obs_dir):
    """Merge daily snapshots: per station, date -> water / depth (newest snapshot wins), plus which
    snapshot each water value came from."""
    water, depth, site_of, src = {}, {}, {}, {}
    for f in sorted((obs_dir / "daily").glob("*.json")):
        try:
            snap = json.loads(f.read_text())
        except Exception:
            continue
        for trip, s in snap.get("stations", {}).items():
            site_of[trip] = s.get("site")
            for k, v in (s.get("daily_water") or {}).items():
                if v is not None:
                    water.setdefault(trip, {})[k] = v
                    src.setdefault(trip, {})[k] = f.stem
            for k, v in (s.get("daily_depth") or {}).items():
                if v is not None:
                    depth.setdefault(trip, {})[k] = v
    last_day = max((max(w) for w in water.values() if w), default=None)
    return water, depth, site_of, src, (d(last_day) if last_day else None)


def site_series(site, water, site_of):
    """Mean daily water across a site's stations, on dates any station has (for the missed-storm list)."""
    trips = [t for t, s in site_of.items() if s == site]
    out = {}
    for k in {k for t in trips for k in water.get(t, {})}:
        vals = [water[t][k] for t in trips if k in water.get(t, {})]
        out[k] = sum(vals) / len(vals)
    return out


def window_obs(stations, water, src, start, end):
    """Site water for the window from a FIXED station set: (total, daily, snapshots, reason).
    Any station missing any day -> (None, ..., reason)."""
    days = [(start + dt.timedelta(n)).isoformat() for n in range((end - start).days + 1)]
    if not stations:
        return None, {}, [], "no SNOTEL station mapped to this site"
    daily, snaps = {}, set()
    for t in stations:
        for x in days:
            if x not in water.get(t, {}):
                return None, {}, [], f"no water for {t} on {x}"
            daily.setdefault(t, {})[x] = water[t][x]
            snaps.add(src[t][x])
    total = sum(sum(daily[t].values()) for t in stations) / len(stations)
    return round(total, 2), daily, sorted(snaps), None


def depth_gain(stations, depth, start, end):
    """Rough: max depth in the window minus depth the day before. Settling makes this low-biased."""
    gains = []
    for t in stations:
        dd = depth.get(t, {})
        before = dd.get((start - dt.timedelta(1)).isoformat())
        inside = [dd.get((start + dt.timedelta(n)).isoformat()) for n in range((end - start).days + 1)]
        inside = [x for x in inside if x is not None]
        if before is not None and inside:
            gains.append(max(inside) - before)
    return round(sum(gains) / len(gains), 1) if gains else None


def issue_record(main_dir, issued):
    try:
        return json.loads((main_dir / "live" / "briefs" / f"{issued}.inputs.json").read_text())
    except Exception:
        return None


def issued_snapshot(rec):
    """Only the recorded snapshot can establish which NBM run to compare."""
    nbm = rec.get("nbm") if isinstance(rec, dict) else None
    stem = nbm.get("snapshot") if isinstance(nbm, dict) else None
    return stem if isinstance(stem, str) and len(stem) == 12 and stem.isdigit() else None


def nbm_for(row, flow_dir, rec):
    """Return (value, method, snapshot) or None. Never substitute another run."""
    stem = issued_snapshot(rec)
    if not flow_dir or not stem:
        return None
    try:
        data = json.loads((flow_dir / "runs" / "nbm" / f"{stem}.json").read_text())
    except Exception:
        return None
    site = (data.get("sites", {}).get(row["site"]) or {})
    start, end = d(row["start"]), d(row["end"])
    hw = site.get("hourly_water")
    if hw and hw.get("in"):
        t0 = dt.datetime.fromisoformat(hw["t0"].replace("Z", "+00:00"))
        a = dt.datetime.combine(start, dt.time(0), MT)
        b = dt.datetime.combine(end + dt.timedelta(1), dt.time(0), MT)
        vals = [v for i, v in enumerate(hw["in"]) if a < t0 + dt.timedelta(hours=i) <= b]
        # Count elapsed hours, including 23/25-hour Denver days.
        need = round((b.timestamp() - a.timestamp()) / 3600)
        if len(vals) == need and all(v is not None for v in vals):
            return round(sum(vals), 2), "matched", stem
        return None
    by_morning = {x["morning"]: x.get("water_in") for x in site.get("days") or []}
    mornings = [(start + dt.timedelta(n + 1)).isoformat() for n in range((end - start).days + 1)]
    if any(by_morning.get(m) is None for m in mornings):
        return None
    return round(sum(by_morning[m] for m in mornings), 2), "shifted", stem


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


def interval_score(lo, hi, obs, alpha=ALPHA):
    """Gneiting & Raftery (2007) interval score for a central (1-alpha) interval: width plus 2/alpha
    times the miss distance. Lower is better."""
    return (hi - lo) + (2 / alpha) * max(lo - obs, 0) + (2 / alpha) * max(obs - hi, 0)


def pct(n, k):
    return f"{100 * k / n:.0f}%" if n else "—"


def read_ledger(path):
    if not path.exists():
        return []
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    main_dir, obs_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    flow_dir = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else None
    now = dt.datetime.now(dt.timezone.utc)
    log = main_dir / "live" / "forecasts.csv"
    rows = []
    if log.exists():
        with log.open() as f:
            for r in csv.DictReader(line for line in f if not line.startswith("#")):
                if r.get("site") and r.get("start"):
                    rows.append(r)

    water, depth, site_of, src, last_day = load_obs(obs_dir)
    (obs_dir / "scores").mkdir(parents=True, exist_ok=True)
    (obs_dir / "latest").mkdir(parents=True, exist_ok=True)
    frozen_p = obs_dir / "scores" / "nbm_frozen.json"
    frozen = json.loads(frozen_p.read_text()) if frozen_p.exists() else {}
    frozen = {k: (v if isinstance(v, dict) else {"value": v, "method": "legacy", "snapshot": None})
              for k, v in frozen.items()}
    ledger_p = obs_dir / "scores" / "ledger.csv"
    ledger = read_ledger(ledger_p)
    latest = {}
    for e in ledger:
        latest[e["key"]] = e
    new_entries = []

    scored, pending, unscorable = [], 0, []
    for r in rows:
        key = key_of(r)
        rec = issue_record(main_dir, r["issued"])
        if key not in frozen:
            v = nbm_for(r, flow_dir, rec)
            if v is not None:
                frozen[key] = {"value": v[0], "method": v[1], "snapshot": v[2]}
        start, end = d(r["start"]), d(r["end"])
        stations = ((rec or {}).get("snotel") or {}).get(r["site"]) or sorted(
            t for t, s in site_of.items() if s == r["site"])
        obs, daily, snaps, reason = (None, {}, [], None)
        if last_day is not None and end <= last_day:
            obs, daily, snaps, reason = window_obs(stations, water, src, start, end)
        prev = latest.get(key)
        nb = frozen.get(key) or {}
        if obs is not None and (prev is None or abs(float(prev["obs_water"]) - obs) >= 0.005
                                or prev["stations"] != " ".join(stations)):
            entry = {"key": key, "revision": 0 if prev is None else int(prev["revision"]) + 1,
                     "recorded_utc": now.isoformat(timespec="minutes"), "scorer": SCORER,
                     **{k: r[k] for k in ("issued", "site", "start", "end", "source")},
                     "obs_water": obs, "stations": " ".join(stations),
                     "daily": json.dumps(daily, separators=(",", ":"), sort_keys=True),
                     "snapshots": f"{snaps[0]}..{snaps[-1]}" if snaps else "",
                     "nbm": nb.get("value"), "nbm_method": nb.get("method"), "nbm_snapshot": nb.get("snapshot"),
                     "reason": "first score" if prev is None else "observations or stations changed"}
            new_entries.append(entry)
            latest[key] = prev = entry
        if prev is None:
            if last_day is None or end > last_day:
                pending += 1
            else:
                unscorable.append((r, reason))
            continue
        ml, lo, hi = float(r["water_ml"]), float(r["water_lo"]), float(r["water_hi"])
        o = float(prev["obs_water"])
        nbm = None if prev.get("nbm") in (None, "") else float(prev["nbm"])
        method = prev.get("nbm_method") or ""
        # Older scorers could freeze a substitute. Keep the audit trail but exclude it.
        if method == "matched" and (not prev.get("nbm_snapshot") or prev["nbm_snapshot"] != issued_snapshot(rec)):
            method = "unverified"
        scored.append({
            **r, "lead": (start - d(r["issued"])).days, "obs_water": o, "revision": prev["revision"],
            "hit": lo <= o <= hi, "err": round(ml - o, 2), "width": round(hi - lo, 2),
            "iscore": round(interval_score(lo, hi, o), 2),
            "nbm": nbm, "nbm_method": method,
            "nbm_err": None if nbm is None else round(nbm - o, 2),
            "obs_depth_gain": depth_gain(prev["stations"].split(), depth, start, end),
        })

    frozen_p.write_text(json.dumps(frozen, indent=1, sort_keys=True))
    if new_entries:
        exists = ledger_p.exists()
        with ledger_p.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LEDGER)
            if not exists:
                w.writeheader()
            w.writerows(new_entries)

    cols = FIELDS + ["lead", "obs_water", "revision", "hit", "err", "width", "iscore", "nbm", "nbm_method",
                     "nbm_err", "obs_depth_gain"]
    with (obs_dir / "scores" / "scored.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(scored)

    # Storms that fell with no forecast logged at 1+ day lead (last 30 days)
    sites = sorted({s for s in site_of.values() if s})
    missed = []
    if last_day:
        since = last_day - dt.timedelta(29)
        first_log = min((d(r["issued"]) for r in rows), default=None)
        for s in sites:
            for a, b, tot in find_storms(site_series(s, water, site_of), since, last_day):
                covered = any(r["site"] == s and d(r["start"]) <= b and d(r["end"]) >= a
                              and d(r["issued"]) < a for r in rows)
                if not covered and first_log and a > first_log:
                    missed.append((s, a, b, tot))

    sysrows = [x for x in scored if x.get("source", "system") in ("", "system")]
    out = ["# Forecast scorecard (generated)", "",
           f"Updated {now:%Y-%m-%d %H:%MZ}. Water at SNOTEL (site mean over the stations fixed at issue), calendar "
           f"days MT. Last full obs day: {last_day}. Rows logged: {len(rows)}; scored: {len(scored)}; "
           f"pending: {pending}; unscorable: {len(unscorable)}.",
           "Scored population: only the rows the brief logs (most likely water ≥ 0.15\" or the site at WATCH), so "
           "every number here is conditional on that rule; storms outside it show only in the last list.",
           "Range = our low-high, logged as ~P10-P90, so ~80% should hit. Width = hi - lo. Interval score = width "
           f"plus {2 / ALPHA:.0f}× the distance outside the range (lower is better). Error = forecast minus observed "
           "(positive = too wet). NBM comparisons require the recorded issue snapshot and complete hourly water "
           "over the same days. Shifted, legacy and unverified values are excluded.", ""]
    if not sysrows:
        out.append("No scored forecasts yet.")
    else:
        def block(title, xs):
            n = len(xs)
            hits = sum(1 for x in xs if x["hit"])
            mae = st.mean(abs(x["err"]) for x in xs)
            bias = st.mean(x["err"] for x in xs)
            width = st.mean(x["width"] for x in xs)
            isc = st.mean(x["iscore"] for x in xs)
            paired = [x for x in xs if x["nbm_err"] is not None and x["nbm_method"] == "matched"]
            nb = (f"{st.mean(abs(x['err']) for x in paired):.2f} vs NBM {st.mean(abs(x['nbm_err']) for x in paired):.2f} "
                  f"(n={len(paired)}, we're closer in {sum(1 for x in paired if abs(x['err']) < abs(x['nbm_err']))})"
                  if paired else "no matched NBM pairs")
            storms = len({(x['site'], x['end']) for x in xs})
            return (f"| {title} | {n} ({storms} storms) | {pct(n, hits)} | {width:.2f} | {isc:.2f} | {mae:.2f} | "
                    f"{bias:+.2f} | {nb} |")
        out += ["| Slice | Rows | Range hit | Mean width | Interval score | Mean abs err | Bias | Us vs NBM, mean abs err |",
                "|---|---|---|---|---|---|---|---|", block("All", sysrows)]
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
        out += ["", "## Latest scored (newest 10)", "| Issued | Site | Window | Ours (lo-hi) | Obs | NBM | Hit |",
                "|---|---|---|---|---|---|---|"]
        for x in sorted(scored, key=lambda x: (x["end"], x["issued"]))[-10:]:
            nbt = "—" if x["nbm"] is None else f"{x['nbm']}{'' if x['nbm_method'] == 'matched' else ' (' + x['nbm_method'] + ')'}"
            out.append(f"| {x['issued']} | {x['site']} | {x['start']}..{x['end']} | {x['water_ml']} ({x['water_lo']}-{x['water_hi']}) "
                       f"| {x['obs_water']} | {nbt} | {'yes' if x['hit'] else 'no'} |")
    if unscorable:
        out += ["", "## Unscorable (window over, observations incomplete)"]
        out += [f"- {r['issued']} {r['site']} {r['start']}..{r['end']}: {why}" for r, why in unscorable]
    out += ["", f"## Storms with no forecast logged (>= {MIN_STORM}\" water, last 30 days, since logging began)"]
    out += [f"- {s}: {a}..{b}, {t}\"" for s, a, b, t in missed] or ["- none"]
    (obs_dir / "latest" / "scorecard.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:12]))


if __name__ == "__main__":
    main()
