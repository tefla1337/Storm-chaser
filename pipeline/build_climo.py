#!/usr/bin/env python3
"""Climatology lane: how rare is a storm cycle, ski quality first, water second.

Run by .github/workflows/climo.yml (weekly). Usage: build_climo.py <obs.json> <archive_dir>

Sources
  - Alta-Collins study plot, daily new snow / water / density since 2004-05, from Alta's own
    snowfall-history endpoint (the chart on alta.com/weather). Past seasons are cached in
    data/alta_collins_daily.csv and never re-fetched; only the current season is pulled each run.
    One request per season, 15 s apart, with a clear User-Agent.
  - SNOTEL daily (NRCS AWDB, public): accumulated precip, SWE, depth, mean temp for the stations in
    obs.json. Used for every target, and the only long record for Jackson and Colorado.

Measures (ski season Nov 15 - Apr 15; 3- and 7-day windows, declustered: biggest window first, a window
kept only if its end date is at least 2W-1 days from every bigger kept one, so each storm counts once and
a storm close behind a bigger one does not count as a second event):
  Alta:   light snow  = new snow on days with density <= 10%      (ski quality, the headline)
          powder days = days with >= 6" new and density <= 10%
          snow, water = totals
  SNOTEL: cold snow   = settled-depth gain on days with mean temp <= 28 F (ski headline; undercounts
                        big totals by ~half, but ranks storms well: Dec 11 checks)
          cold water  = new water on days <= 28 F
          water       = total new water
Tiers per measure: notable >= p75, rare >= p90, very rare >= p97 of declustered events, with how often
a season sees one. Wind isn't in these records: apply P6 from the forecast.

Which seasons count (audit F-03/F-13, Dec 13 2026): every past season with data on at least COVERAGE of its
ski days for that measure, quiet or busy. A missing value stays missing: a SNOTEL day without a
temperature or depth reading has no cold-snow value (it used to count as zero), and a window needs every
day. "Per season" divides by the seasons that count, and "median season's best" includes each season's
biggest window even when it stayed below the event floor. The table says how many seasons were left out
for gaps. Alta's record lists only snow days for older seasons, so there a missing day means no new snow.

Outputs: latest/climo.md (for the scan), latest/climo.json (thresholds), data/ (cache).
"""
import csv
import datetime as dt
import http.cookiejar
import json
import pathlib
import re
import sys
import time
import urllib.request

UA = "storm-chaser climatology (github.com/tefla1337/Storm-chaser); weekly, one request per season"
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data"
ALTA = "https://www.alta.com"
FIRST_ALTA_SEASON = 2004
COLD_F, WARM_F = 28.0, 32.0
LIGHT_DENSITY = 10.0
TIERS = (("notable", 0.75), ("rare", 0.90), ("very rare", 0.97))
COVERAGE = 0.9  # share of a season's ski days that must have a value for the measure


# ---------- helpers ----------
def season_of(d):
    return d.year if d.month >= 7 else d.year - 1


def in_ski(d):
    return d.month in (12, 1, 2, 3) or (d.month == 11 and d.day >= 15) or (d.month == 4 and d.day <= 15)


def pct(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    i = (len(xs) - 1) * p
    lo = int(i)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def window_sums(daily, key, W):
    """{end date: {measure: W-day sum}} for ski days whose whole window has a value for `key`."""
    sums = {}
    for d in sorted(d for d in daily if in_ski(d)):
        win = [d - dt.timedelta(i) for i in range(W)]
        if all(w in daily and daily[w].get(key) is not None for w in win):
            sums[d] = {k: sum(daily[w].get(k) or 0 for w in win) for k in daily[d]}
    return sums


def events(daily, key, W, floor, sums=None):
    """Declustered W-day windows ranked by sum of daily[key]; daily = {date: {key: value}}."""
    sums = window_sums(daily, key, W) if sums is None else sums
    used, out = set(), []
    for d, v in sorted(sums.items(), key=lambda x: -x[1][key]):
        if v[key] < floor:
            break
        span = {d - dt.timedelta(i) for i in range(-W + 1, W)}
        if span & used:
            continue
        used |= span
        out.append((d, v))
    return out


def tier(value, thresholds):
    name = "common"
    for t, cut in thresholds:
        if cut is not None and value >= cut:
            name = t
    return name


ORDER = ["common", "notable", "rare", "very rare"]


def label(ski, water):
    """Two-part read (Aybars, Dec 11): how rare, and what kind of rare. A big wet storm is still rare;
    it's the wrong kind of rare for skiing, and the label says so instead of calling it common."""
    if ski == "common" and water == "common":
        return "common"
    if ORDER.index(ski) >= ORDER.index(water):
        return f"{ski} ski storm" + (f" (water {water})" if water != "common" else "")
    return f"{water} wet storm (ski quality {ski})"


def season_lines(daily, ski_key, ski_floor, water_floor, fmt_ski):
    """This season's biggest 7-day windows by either measure, with the two-part label."""
    cs, cw = climo(daily, ski_key, 7, ski_floor), climo(daily, "water", 7, water_floor)
    picks = {}
    for d, v in cs["current"] + cw["current"]:
        if not any(abs((d - k).days) < 7 for k in picks):
            picks[d] = v
    out = []
    for d, v in sorted(picks.items()):
        out.append(f"week to {d:%b %d}: {fmt_ski(v)}, {v['water']:.1f}\" water → "
                   f"{label(tier(v[ski_key], cs['cuts']), tier(v['water'], cw['cuts']))}")
    return out


# ---------- sources ----------
def alta_history(root):
    cache = root / "data" / "alta_collins_daily.csv"
    rows = {}
    if cache.exists():
        with cache.open() as f:
            for r in csv.DictReader(f):
                rows[r["date"]] = r
    today = dt.date.today()
    current = season_of(today)
    have = {season_of(dt.date.fromisoformat(d)) for d in rows}
    want = [y for y in range(FIRST_ALTA_SEASON, current + 1) if y not in have or y == current]
    if not want:
        return rows
    try:
        cj = http.cookiejar.CookieJar()
        op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        page = op.open(urllib.request.Request(f"{ALTA}/weather", headers={"User-Agent": UA}), timeout=60).read().decode()
        token = re.search(r'name="csrf-token" content="([^"]+)"', page).group(1)
    except Exception as e:
        print(f"Alta: page fetch failed ({e}); using cache only")
        return rows
    for y in want:
        body = json.dumps({"season": f"{y}{y + 1}"}).encode()
        req = urllib.request.Request(f"{ALTA}/ajax/snowfall-history", data=body, method="POST", headers={
            "User-Agent": UA, "Content-Type": "application/json", "X-CSRF-TOKEN": token,
            "X-Requested-With": "XMLHttpRequest", "Accept": "application/json"})
        try:
            data = json.loads(op.open(req, timeout=60).read())["snowfallHistory"]
            for r in data:
                rows[r["reported_at"]] = {"date": r["reported_at"], "new_snow": r["new_snow"] or 0,
                                          "new_water": r["new_water"] or 0, "density": r["density"] or 0}
            print(f"Alta {y}-{y + 1}: {len(data)} rows")
        except Exception as e:
            print(f"Alta {y}-{y + 1}: failed ({e})")
        time.sleep(15)
    cache.parent.mkdir(parents=True, exist_ok=True)
    with cache.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "new_snow", "new_water", "density"])
        w.writeheader()
        for d in sorted(rows):
            w.writerow({k: rows[d][k] for k in w.fieldnames})
    return rows


def snotel(triplet):
    url = (f"{AWDB}?stationTriplets={triplet}&elements=PREC,TAVG,SNWD&duration=DAILY"
           f"&beginDate=1978-10-01&endDate={dt.date.today()}")
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            payload = json.loads(urllib.request.urlopen(req, timeout=180).read())
            out = {}
            for e in payload[0]["data"]:
                out[e["stationElement"]["elementCode"]] = {
                    dt.date.fromisoformat(v["date"][:10]): v["value"] for v in e["values"] if v.get("value") is not None}
            return out
        except Exception as e:
            print(f"  SNOTEL {triplet}: {e}")
            time.sleep(20 * (i + 1))
    return {}


# ---------- daily tables ----------
def alta_daily(rows):
    if not rows:
        return {}
    dates = [dt.date.fromisoformat(d) for d in rows]
    out = {}
    for y in sorted({season_of(d) for d in dates}):
        d, end = dt.date(y, 11, 1), dt.date(y + 1, 4, 30)
        while d <= end:  # older seasons list only snow days: missing = no new snow
            r = rows.get(d.isoformat())
            snow = float(r["new_snow"]) if r else 0.0
            water = float(r["new_water"]) if r else 0.0
            dens = water / snow * 100 if snow > 0 and water > 0 else (float(r["density"]) if r else 0.0)
            light = snow if snow > 0 and 0 < dens <= LIGHT_DENSITY else 0.0
            out[d] = {"light": light, "powder_days": 1.0 if snow >= 6 and 0 < dens <= LIGHT_DENSITY else 0.0,
                      "snow": snow, "water": water}
            d += dt.timedelta(1)
    return out


def snotel_daily(series):
    prec, tavg, depth = series.get("PREC", {}), series.get("TAVG", {}), series.get("SNWD", {})
    out = {}
    for d in sorted(prec):
        p = d - dt.timedelta(1)
        if p not in prec:
            continue
        w = prec[d] if (d.month == 10 and d.day == 1) else prec[d] - prec[p]
        w = max(0.0, min(w, 6.0))
        t = tavg.get(d)
        cold = t is not None and t <= COLD_F
        gain = depth[d] - depth[p] if (d in depth and p in depth) else None
        # Missing temperature or depth = unknown, not zero (audit F-13)
        out[d] = {"cold_snow": None if t is None or gain is None else (max(0.0, gain) if cold else 0.0),
                  "cold_water": None if t is None else (w if cold else 0.0),
                  "water": w, "warm_water": None if t is None else (w if t > WARM_F else 0.0),
                  "has_temp": 1.0 if t is not None else 0.0}
    return out


# ---------- climatology ----------
def ski_days(y):
    d, out = dt.date(y, 11, 15), []
    while d <= dt.date(y + 1, 4, 15):
        out.append(d)
        d += dt.timedelta(1)
    return out


def eligible_seasons(daily, key, current):
    """Past seasons with a value for `key` on at least COVERAGE of their ski days, and those left out."""
    seen = {season_of(d) for d in daily if in_ski(d)} - {current}
    ok, gaps = [], []
    for y in sorted(seen):
        days = ski_days(y)
        have = sum(1 for d in days if d in daily and daily[d].get(key) is not None)
        (ok if have >= COVERAGE * len(days) else gaps).append(y)
    return ok, gaps


def climo(daily, key, W, floor):
    current = season_of(dt.date.today())
    full, gaps = eligible_seasons(daily, key, current)
    sums = window_sums(daily, key, W)
    ev = events(daily, key, W, floor, sums)
    by = {}
    for d, v in ev:
        by.setdefault(season_of(d), []).append((d, v))
    vals = [v[key] for y in full for _, v in by.get(y, [])]
    cuts = [(n, pct(vals, p)) for n, p in TIERS]
    per = {n: (sum(1 for x in vals if c is not None and x >= c) / len(full) if full else None) for n, c in cuts}
    best = [max((v[key] for d, v in sums.items() if season_of(d) == y), default=0.0) for y in full]
    cur = sorted(by.get(current, []), key=lambda x: -x[1][key])[:3]
    return {"seasons": len(full), "left_out": len(gaps), "span": f"{min(full)}–{max(full) + 1}" if full else "–",
            "typical": pct(vals, 0.5), "cuts": cuts, "per_season": per,
            "season_best_median": pct(best, 0.5), "current": cur}


def fmt(x, nd=1):
    return "–" if x is None else f"{x:.{nd}f}"


def section(title, note, measures):
    out = [f"### {title}", note, "",
           "| Measure | Typical storm | Notable ≥ | Rare ≥ | Very rare ≥ | Rare+ per season | Median season's best | Seasons (left out: gaps or before the sensor) |",
           "|---|---|---|---|---|---|---|---|"]
    for label, c, nd in measures:
        cuts = dict(c["cuts"])
        out.append(f"| {label} | {fmt(c['typical'], nd)} | {fmt(cuts['notable'], nd)} | {fmt(cuts['rare'], nd)} | "
                   f"{fmt(cuts['very rare'], nd)} | {fmt(c['per_season']['rare'], 1)} | {fmt(c['season_best_median'], nd)} | "
                   f"{c['seasons']} ({c.get('left_out', 0)}) |")
    return out


def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    root = pathlib.Path(sys.argv[2])
    now = dt.datetime.now(dt.timezone.utc)
    result = {"built": now.isoformat(timespec="minutes"), "targets": {}}
    lines = ["# Storm rarity: climatology (generated)", "",
             f"Built {now:%Y-%m-%d %H:%M} UTC. Ski quality first: **light snow** (Alta, new snow at ≤10% density) "
             f"and **cold new snow** (SNOTEL settled-depth gain on days averaging ≤ {COLD_F:.0f} °F; it undercounts big "
             "totals by about half but ranks storms well) are the headline; water is context. "
             "Thresholds are percentiles of all storms in the record (declustered 3- and 7-day windows, "
             "Nov 15 – Apr 15): notable = top 25%, rare = top 10%, very rare = top 3%. \"Rare+ per season\" "
             "= how many rare-or-bigger storms an average season sees. Every past season with data on ≥90% of "
             "its ski days counts, quiet ones included; seasons with gaps are left out and counted in the last "
             "column, and a missing reading is never read as zero. Wind isn't in these records: apply P6.",
             "",
             "**How the scan uses it:** convert the forecast cycle to the same units (Alta: light snow; other "
             "targets: cold new snow, roughly half the forecast upper-mountain inches in a cold storm), call it "
             "common / notable / rare / very rare on the ski "
             "measure and on water, and give both in one label: how rare, and what kind of rare. "
             "Examples: \"rare ski storm\", \"very rare wet storm (ski quality common)\", \"notable ski storm "
             "(water rare)\". A big wet storm is still rare; it's the wrong kind of rare for skiing. A simple "
             "read, not a promise about the season's best.", ""]

    rows = alta_history(root)
    ad = alta_daily(rows)
    if ad:
        meas = []
        for W in (3, 7):
            for key, label, floor, nd in (("light", "light snow, in", 2, 0), ("powder_days", "powder days (≥6\", ≤10%)", 1, 0),
                                          ("snow", "all new snow, in", 2, 0), ("water", "new water, in", 0.2, 1)):
                c = climo(ad, key, W, floor)
                meas.append((f"{W}-day {label}", c, nd))
                result["targets"].setdefault("alta-collins", {})[f"{key}_{W}d"] = {
                    k: (dict(v) if k == "cuts" else v) for k, v in c.items() if k != "current"}
        lines += section("Alta-Collins (study plot, 9,662 ft)",
                         f"Alta's daily record, {meas[0][1]['span']} ({meas[0][1]['seasons']} seasons). Light = new snow "
                         f"on days ≤ {LIGHT_DENSITY:.0f}% density (Alta's long-run mean is ~8.4%).", meas)
        cur = season_lines(ad, "light", 2, 0.2, lambda v: f"{v['light']:.0f}\" light of {v['snow']:.0f}\"")
        if cur:
            lines += ["", "This season so far (biggest 7-day windows): " + "; ".join(cur)]
        lines.append("")

    for site in cfg["sites"]:
        for st in site["stations"]:
            sd = snotel_daily(snotel(st["triplet"]))
            time.sleep(3)
            if not sd:
                lines += [f"### {site['for']}: {st['name']}", "No SNOTEL data this run.", ""]
                continue
            meas = []
            for W in (3, 7):
                for key, label, floor, nd in (("cold_snow", "cold new snow (settled), in", 2, 0),
                                              ("cold_water", "cold water, in", 0.1, 1), ("water", "new water, in", 0.2, 1)):
                    c = climo(sd, key, W, floor)
                    if c["seasons"] >= 8:
                        meas.append((f"{W}-day {label}", c, nd))
                        result["targets"].setdefault(st["triplet"], {"name": st["name"], "for": site["for"]})[f"{key}_{W}d"] = {
                            k: (dict(v) if k == "cuts" else v) for k, v in c.items() if k != "current"}
            if not meas:
                lines += [f"### {site['for']}: {st['name']}", "Record too short for percentiles (fewer than 8 seasons).", ""]
                continue
            lines += section(f"{site['for']}: {st['name']} SNOTEL ({st['elev_ft']:,} ft)",
                             f"{meas[0][1]['span']}, {meas[0][1]['seasons']} seasons with ≥90% of ski days covered for cold new "
                             "snow (temperature and depth); see the last column per measure.", meas)
            cur = season_lines(sd, "cold_snow", 2, 0.2, lambda v: f"{v['cold_snow']:.0f}\" cold new snow")
            if cur:
                lines += ["", "This season so far (biggest 7-day windows): " + "; ".join(cur)]
            lines.append("")

    (root / "latest").mkdir(parents=True, exist_ok=True)
    (root / "latest" / "climo.md").write_text("\n".join(lines) + "\n")
    (root / "latest" / "climo.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    print("done")


if __name__ == "__main__":
    main()
