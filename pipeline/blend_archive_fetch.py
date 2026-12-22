#!/usr/bin/env python3
"""One-off pull of National Blend (NBM) point forecasts from NOAA's public archive, for the backtest
(research/PLAN.md section 1, "Which source answers which question" items 2 and 4).

Moves forecast numbers only: no observations, no comparison with what fell, no scoring.

  fetch  --product core|qmd|asnow --season 2023-24 [--months 2024-02,...] [--first YYYY-MM-DD] [--last YYYY-MM-DD]
         --data DIR --sites flow.json
  fetch  --product asnow1h --cycles 00,12,18 (--season 2023-24 [--first/--last] | --first YYYY-MM-DD [--last ...])
         [--max-lead 24] --data DIR --points research/nbm_points.json
  size   --cycles ... --max-lead ... --points ... (the same date options) [--sample N]   (.idx files only, no GRIB)
  points [--out FILE]      (writes research/nbm_points.json from hrrr_points.json and flow.json)
  readme --data DIR        (rewrites DIR/blend/README.md from the per-season stats and logs)
--first/--last keep only the season's run-days in that date range (both ends included), for a trial week.

Product `core` (lead-time question): the deterministic 6 h APCP of the 07z cycle. In the 01z/07z cycles
the 6 h totals end on synoptic hours, at f011, f017, ..., f263 (43 windows); the core files carry no 6 h
total at f006, f012, ... (checked in the .idx files, 2020 to 2025). If any 07z file is missing the whole
run-day comes from the 01z cycle (logged as a fallback); if both are missing it is logged as a gap.
A file whose .idx is there but whose GRIB is not counts as missing.
Runs are never mixed within a run-day, and the percentile (qmd) files are never read for this product.

Product `qmd` (daily range test): 24 h APCP p10/p50/p90 plus the record the .idx leaves unlabelled
("bare"; its GRIB header is a plain forecast, template 4.8, not a percentile or a mean) for every 24 h
period ending at a lead of 24 to 168 h. qmd files exist only at 00/06/12/18z, so the cycle is 06z, the
nearest earlier one with them; 00z is the fallback, logged as such. A run-day whose files lack the 24 h
period at an expected lead is stored and logged as partial, naming the leads. A record the .idx lists more
than once (2023-01-17 to 2023-02-02) is read in every copy: byte-identical copies are used (rule=identical),
else the single copy that passes the header checks (rule=header), else the day is a logged gap; the rule
and its leads are logged for the run-day.

Product `asnow` (research/PLAN.md §8, input N): NBM's own deterministic snowfall (ASNOW) from the core files of
the **06z run** of each run-day, and of no other run: a missing 06z run gives no rows and is counted, never
replaced by 00z. Periods are stored as issued, one row per site and period (start and end lead, length, value,
units), never re-tiled or summed: the 1 h periods (h-1, h) for h = 1..36 and the 6 h periods (h-6, h) for
h = 6, 12, ..., 168, i.e. 64 periods from 58 files (f001-f036 hourly, then f042, f048, ..., f168). The record
is the surface ASNOW whose .idx time is "a-b hour acc fcst" with nothing after it (percentile records read
"acc@(fcst,dt=...)" and probability records carry "prob >..."); `replay.asnow_record` picks it and
`replay.decode_asnow` checks its GRIB header (run, period in hours, parameter 0/1/29 total snowfall, template
4.8) before reading the site values. Units: metres of snow, as in the files (`units` column = m). What the 06z
.idx files show (one or more run-days in each season, checked Dec 20 2026; NOAA bucket below): the label above
is the same from v4.0 to v4.3; 2020-21 to 2022-23 (to Jan 16 2023) list a deterministic ASNOW but no 1 h
percentiles, from Jan 17 2023 the 1 h and 6 h periods also carry percentiles (not read); runs of 2023-01-17 to
2023-02-02 list no 6 h ASNOW at f060 (checked each day; on Jan 17 none from f060 to f168: 19 periods, counted as
no_record); files f037, f038, f040, f043 do not exist and f039, f045 hold no ASNOW (none is read).
Every period not stored is counted by reason in <season>-missing.csv, never filled:
  no_run     no .idx for any of the 58 forecast hours: the 06z run is not in the archive (one line per day)
  no_file    the forecast hour's .idx is missing (one line per period ending at that hour)
  no_grib    the .idx is there but the GRIB file is not (one line per period read from it)
  no_record  the file is there and lists no deterministic ASNOW for the period
  duplicate  the .idx lists the period's record more than once (not read: nothing says which copy is right)
  masked     the value at a site's grid point is masked (one line per site)
A day with every period at every site is `ok` (not logged); one with some is `partial`; one with none is a `gap`.
A rerun skips days logged or complete.

Product `asnow1h` (research/PLAN.md §10, "The same-time pull"): the same deterministic snowfall, 1 h periods only,
(h-1, h) for h = 1..--max-lead (at most 36), from each cycle in --cycles, at every point of --points (a JSON list of
{code, lat, lon}). `research/nbm_points.json` holds the points HRRR is read at (the resorts and the Collins stake,
research/hrrr_points.json) and the eight plume-site points (pipeline/flow.json, own codes); `points` writes it and a test
fails if it drifts from those two files. Record, header checks, units and missing reasons are asnow's. Cycles are kept
apart and never stand in for each other. Differences from asnow:
  files      DIR/blend/asnow1h/<CC>z/<season>.csv, -log.csv, -missing.csv, -stats.json. One folder deeper than the
             other products on purpose: blend_score.grid_points reads every blend/*/*-stats.json and needs one site list.
  dates      --season (Nov 1 to Apr 30, cut by --first/--last), or --first alone (--last defaults to today UTC). A day
             outside Nov-Apr is filed under the season whose July-June year holds it. Runs not yet started are skipped.
  rerun      only periods lacking a row at some point are asked for, so a complete run costs nothing, a missing one is
             tried again on every call, and a larger --max-lead or a new point adds to what is stored. A retry never
             removes a stored row. If nothing changed, no file is written (that call's requests are then not in stats).
             A stored point whose coordinates changed in --points stops the call: old and new rows would mix.
  exit code  1 after 5 failed runs in a row, or when every run attempted failed; else 0, failures as ::warning:: lines.
What the .idx files show (Dec 22 2026): 00z, 06z, 12z and 18z list every period to f036 on three days read in each
season, on every day of 2023-01-16 to 2023-02-03, on 2023-04-26 and from 2026-12-14. By f001 on every day of the six
seasons (00z, 12z, 18z), absent runs are 2021-01-21 18z to 2021-01-23 00z and 2022-01-05 18z; 2020-12-11 18z and
2021-01-17 18z are there with most files missing. A run short of later hours only would not show in that f001 count.
`size` reads the .idx files of the selection (or of N evenly spaced days per season, scaled up to all of them) and prints
the requests and bytes a fetch into an empty folder would take, .idx files included, and every period not listed.

Output (under DIR/blend/<product>/): <season>.csv, <season>-log.csv (fallbacks and gaps),
<season>-stats.json (requests, bytes, grid points; for asnow also rows and periods not stored, by reason),
and for asnow <season>-missing.csv (one line per period not stored, with its reason). GRIB is never written to disk.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import math
import pathlib
import random
import subprocess
import sys
import time
import urllib.error
import urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
BUCKET = "https://noaa-nbm-grib2-pds.s3.amazonaws.com"
PRODUCTS = {
    # cycles in order of preference; leads are the end hours whose .idx files are read
    "core": {"cycles": ("07", "01"), "leads": tuple(range(11, 264, 6)), "acc_h": 6},
    "qmd": {"cycles": ("06", "00"), "leads": tuple(range(24, 169, 6)), "acc_h": 24},
    # asnow: the 06z run only (no fallback); leads = the files read; periods of 1 h and 6 h (asnow_periods())
    "asnow": {"cycles": ("06",), "leads": tuple(range(1, 37)) + tuple(range(42, 169, 6)), "acc_h": None},
    # asnow1h: cycles come from --cycles, leads from --max-lead (up to the last 1 h period, f036)
    "asnow1h": {"cycles": (), "leads": tuple(range(1, 37)), "acc_h": 1},
}
PCTS = (10, 50, 90)
COLUMNS = {
    "core": ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end", "apcp_6h_mm", "grid_km"],
    "qmd": ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end",
            "p10_mm", "p50_mm", "p90_mm", "bare_mm", "grid_km"],
    "asnow": ["run_date", "cycle_utc", "site", "lead_start_h", "lead_end_h", "period_h", "valid_start", "valid_end",
              "asnow", "units", "grid_km"],
}
COLUMNS["asnow1h"] = COLUMNS["asnow"]
LOG_COLUMNS = ["run_date", "status", "cycle_utc", "detail"]
ASNOW_LAST = 168
MISSING_COLUMNS = ["run_date", "reason", "lead_start_h", "lead_end_h", "site"]
MISSING_REASONS = ("no_run", "no_file", "no_grib", "no_record", "duplicate", "masked")


def expected_leads(product, cyc):
    """Leads at which a run of this cycle should carry the product's period. core: all of them. qmd: a 24 h
    period ends every 6 h to f090, then only at 00Z/12Z (checked in the 00z and 06z .idx files, Feb 2024)."""
    leads = PRODUCTS[product]["leads"]
    if product == "core":
        return leads
    return tuple(h for h in leads if h <= 90 or (h + int(cyc)) % 12 == 0)


class NotFound(Exception):
    pass


# ---------------------------------------------------------------- .idx parsing
def parse_idx(text):
    """Records of a wgrib2-style .idx: n:offset:d=YYYYMMDDHH:VAR:LEVEL:FTIME[:EXTRA...].
    `end` is the last byte of the record (None for the file's last record: read to the end)."""
    recs = []
    for line in text.strip().splitlines():
        p = line.split(":")
        if len(p) < 6:
            continue
        recs.append({"n": int(p[0]), "offset": int(p[1]), "date": p[2].removeprefix("d="),
                     "var": p[3], "level": p[4], "ftime": p[5],
                     "extra": ":".join(x for x in p[6:] if x)})
    for i, r in enumerate(recs):
        r["end"] = recs[i + 1]["offset"] - 1 if i + 1 < len(recs) else None
    return recs


def acc_hours(ftime):
    """'5-11 hour acc fcst' -> (5, 11); '1-2 day acc fcst' -> (24, 48); anything else -> None."""
    parts = ftime.split()
    if len(parts) != 4 or parts[2:] != ["acc", "fcst"] or "-" not in parts[0]:
        return None
    a, b = parts[0].split("-")
    mult = {"hour": 1, "day": 24}.get(parts[1])
    if mult is None:
        return None
    return int(a) * mult, int(b) * mult


def apcp_periods(recs, end_h, length_h, keep_dups=False):
    """APCP surface records for the accumulation (end_h - length_h, end_h), keyed by `extra`.
    A second record with the same period and label is an error unless keep_dups: then the first record
    carries the others under "dups" and the caller must settle them (resolve_duplicates)."""
    out = {}
    for r in recs:
        if r["var"] == "APCP" and r["level"] == "surface" and acc_hours(r["ftime"]) == (end_h - length_h, end_h):
            if r["extra"] in out:
                if not keep_dups:
                    raise ValueError(f"duplicate APCP record {r['ftime']} {r['extra']!r}")
                out[r["extra"]].setdefault("dups", []).append(r)
            else:
                out[r["extra"]] = dict(r)
    return out


def wanted_records(product, recs, lead):
    """{name: record} to read from one file. core: exactly one deterministic 6 h total (an error if absent,
    and so is a duplicate). qmd: p10/p50/p90/bare of the 24 h period ending at this lead, or {} if the file
    carries none. A qmd record listed more than once in the .idx comes with the other copies under "dups"
    (06z/00z files of 2023-01-17 to 2023-02-02 list every 24 h field two or three times)."""
    if product == "core":
        per = apcp_periods(recs, lead, 6)
        if "" not in per:
            raise ValueError(f"no deterministic 6 h APCP ending f{lead:03d}")
        return {"apcp_6h": per[""]}
    per = apcp_periods(recs, lead, 24, keep_dups=True)
    if not per:
        return {}
    want = {f"p{p}": f"{p}% level" for p in PCTS}
    want["bare"] = ""
    missing = [k for k, lab in want.items() if lab not in per]
    if missing:
        raise ValueError(f"24 h period ending f{lead:03d} lacks {missing}")
    return {k: per[lab] for k, lab in want.items()}


class Unresolved(Exception):
    """Copies of one .idx record that differ and that nothing in their GRIB headers tells apart."""


def resolve_duplicates(msgs, check):
    """(index of the copy to use, rule) for the GRIB messages of one record listed more than once.
    Rule "identical": every copy is byte-for-byte the same, so any copy is the record; the first is used.
    Rule "header": copies differ and exactly one passes `check` (the decoder's header checks: run, period,
    units, template, percentile); that one is used. Otherwise raises Unresolved: no guessing."""
    if all(m == msgs[0] for m in msgs[1:]):
        return 0, "identical"
    ok = []
    for i, m in enumerate(msgs):
        try:
            check(m)
            ok.append(i)
        except ValueError:
            pass
    if len(ok) == 1:
        return ok[0], "header"
    raise Unresolved(f"{len(msgs)} copies differ and {len(ok)} pass the header checks")


# ---------------------------------------------------------------- run-day and lead-window helpers
def season_days(season, months=None):
    """'2023-24' -> every date from Nov 1 2023 to Apr 30 2024, optionally only the 'YYYY-MM' months given."""
    y = int(season[:4])
    d, end, out = dt.date(y, 11, 1), dt.date(y + 1, 4, 30), []
    while d <= end:
        if not months or d.strftime("%Y-%m") in months:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def window_end_hour(lead_days, window_days, run_hour=7, day_start_utc=7):
    """Hours from a run's start to the end of a window of `window_days` Mountain days whose first day is
    `lead_days` after the run's day. A Mountain day starts at 07Z in standard time (06Z in daylight time)."""
    return 24 * (lead_days + window_days) + day_start_utc - run_hour


def run_holds(lead_days, window_days, max_lead_h=264, run_hour=7, day_start_utc=7):
    return window_end_hour(lead_days, window_days, run_hour, day_start_utc) <= max_lead_h


def lead_windows(leads=(3, 5, 7), windows=(3, 7), **kw):
    """The (lead, window) pairs a run can hold whole."""
    return [(n, w) for n in leads for w in windows if run_holds(n, w, **kw)]


# ---------------------------------------------------------------- network
class Client:
    def __init__(self, threads=2, retries=5, base=BUCKET, opener=None):
        self.base, self.retries = base, retries
        self.pool = cf.ThreadPoolExecutor(max_workers=threads)  # the cap on simultaneous downloads
        self.opener = opener or (lambda req: urllib.request.urlopen(req, timeout=120).read())
        self.requests = self.bytes = 0

    def get(self, path, start=None, end=None):
        req = urllib.request.Request(f"{self.base}/{path}")
        if start is not None:
            req.add_header("Range", f"bytes={start}-" + ("" if end is None else str(end)))
        for k in range(self.retries):
            try:
                data = self.opener(req)
                self.requests += 1
                self.bytes += len(data)
                return data
            except urllib.error.HTTPError as e:
                self.requests += 1
                if e.code in (403, 404):
                    raise NotFound(path) from None
                err = e
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                self.requests += 1
                err = e
            time.sleep(min(60, 2 ** (k + 1)) + random.random())
        raise RuntimeError(f"{path}: {err}")


def file_path(day, cyc, product, lead):
    return f"blend.{day:%Y%m%d}/{cyc}/{product}/blend.t{cyc}z.{product}.f{lead:03d}.co.grib2"


def read_cycle_idx(client, day, cyc, product, leads):
    """{lead: records} for every lead, or raises NotFound naming the first missing file.
    The first lead is read alone so a missing cycle costs one request."""
    out = {}
    first = file_path(day, cyc, product, leads[0])
    out[leads[0]] = parse_idx(client.get(first + ".idx").decode())
    futs = {client.pool.submit(client.get, file_path(day, cyc, product, h) + ".idx"): h for h in leads[1:]}
    missing = []
    for f in cf.as_completed(futs):
        try:
            out[futs[f]] = parse_idx(f.result().decode())
        except NotFound:
            missing.append(futs[f])
    if missing:
        raise NotFound(f"{cyc}z missing f{min(missing):03d}" + (f" (+{len(missing) - 1} more)" if len(missing) > 1 else ""))
    stamp = f"{day:%Y%m%d}{cyc}"
    for h, recs in out.items():
        if any(r["date"] != stamp for r in recs):
            raise ValueError(f"f{h:03d} .idx is not for run {stamp}")
    return out


def choose_cycle(client, day, product, leads=None, cycles=None):
    """(cycle, idx_by_lead, note). Tries the product's cycles in order; cycle None means a gap."""
    cfg = PRODUCTS[product]
    leads = leads or cfg["leads"]
    notes = []
    for cyc in cycles if cycles is not None else cfg["cycles"]:
        try:
            return cyc, read_cycle_idx(client, day, cyc, product, leads), "; ".join(notes)
        except NotFound as e:
            notes.append(str(e) if str(e).startswith(cyc + "z") else f"{cyc}z missing")
    return None, None, "; ".join(notes)


# ---------------------------------------------------------------- GRIB decoding
class Grid:
    """Nearest grid point to each site, recomputed if the grid ever changes."""

    def __init__(self, sites):
        self.sites, self.key, self.points = sites, None, {}

    def locate(self, g):
        import numpy as np
        key = (g["Nx"], g["Ny"], round(g["latitudeOfFirstGridPointInDegrees"], 4),
               round(g["longitudeOfFirstGridPointInDegrees"], 4))
        if key == self.key:
            return self.points
        lats, lons = g.latlons()
        lons = np.where(lons > 180, lons - 360, lons)
        pts = {}
        for s in self.sites:
            la, lo = math.radians(s["lat"]), math.radians(s["lon"])
            a = (np.sin((np.radians(lats) - la) / 2) ** 2
                 + math.cos(la) * np.cos(np.radians(lats)) * np.sin((np.radians(lons) - lo) / 2) ** 2)
            j = np.unravel_index(np.argmin(a), a.shape)
            km = 2 * 6371.0 * math.asin(math.sqrt(float(a[j])))
            pts[s["code"]] = {"ij": (int(j[0]), int(j[1])), "km": round(km, 2),
                              "lat": round(float(lats[j]), 4), "lon": round(float(lons[j]), 4)}
        self.key, self.points = key, pts
        return pts


def decode(msg, run, start_h, end_h, pct, grid):
    """Site values (mm) from one GRIB2 message, after checking it is the record asked for."""
    import numpy as np
    import pygrib
    g = pygrib.fromstring(msg)
    # stepUnits 1 = hours (pygrib's validDate is the start of an accumulation, so steps are checked instead)
    got = (g.analDate, g["stepUnits"], g["startStep"], g["endStep"])
    if got != (run, 1, start_h, end_h):
        raise ValueError(f"message is {got}, wanted {run} {start_h}-{end_h} h")
    if g["units"] != "kg m**-2":
        raise ValueError(f"units {g['units']}")
    if pct is None and g["productDefinitionTemplateNumber"] != 8:
        raise ValueError("expected a plain forecast (template 4.8)")
    if pct is not None and int(g["percentileValue"]) != pct:
        raise ValueError(f"percentile {g['percentileValue']} != {pct}")
    pts = grid.locate(g)
    v = g.values
    out = {}
    for code, p in pts.items():
        x = v[p["ij"]]
        out[code] = None if np.ma.is_masked(x) else round(float(x), 2)
    return out


# ---------------------------------------------------------------- one run-day
def fetch_day(client, day, product, grid, decoder=decode, cycles=None, notes=()):
    """(status, cycle, detail, rows). status: ok | fallback | partial | gap.
    partial: the run's .idx files lack the 24 h period at leads where it is expected (named in detail)."""
    cfg = PRODUCTS[product]
    cycles = cfg["cycles"] if cycles is None else cycles
    cyc, idx, note = choose_cycle(client, day, product, cycles=cycles)
    note = "; ".join([*notes, note] if note else notes)
    if cyc is None:
        return "gap", "", note, []
    run = dt.datetime(day.year, day.month, day.day, int(cyc))
    jobs = []  # (lead, name, record)
    for lead in cfg["leads"]:
        for name, rec in wanted_records(product, idx[lead], lead).items():
            jobs.append((lead, name, rec))
    path = {lead: file_path(day, cyc, product, lead) for lead in cfg["leads"]}
    futs = {}  # every copy of a duplicated record is read, so the copies can be compared
    for l, n, r in jobs:
        for k, c in enumerate([r, *r.get("dups", [])]):
            futs[client.pool.submit(client.get, path[l], c["offset"], c["end"])] = (l, n, k)
    msgs, lost = {}, []
    for f in cf.as_completed(futs):
        lead, name, k = futs[f]
        try:
            msgs.setdefault((lead, name), {})[k] = f.result()
        except NotFound:  # the .idx was there but the GRIB file is not: treat the cycle as missing
            lost.append(lead)
    if lost:
        rest = cycles[cycles.index(cyc) + 1:]
        return fetch_day(client, day, product, grid, decoder, rest,
                         [*([note] if note else []), f"{cyc}z GRIB missing f{min(lost):03d}"])
    vals, rules, bad = {}, {}, []
    for lead, name, rec in sorted(jobs, key=lambda j: (j[0], j[1])):  # decode in this thread only
        pct = int(name[1:]) if name.startswith("p") else None
        dec = lambda m: decoder(m, run, lead - cfg["acc_h"], lead, pct, grid)  # noqa: E731
        copies = [msgs[(lead, name)][k] for k in range(1 + len(rec.get("dups", [])))]
        use = 0
        if len(copies) > 1:
            try:
                use, rule = resolve_duplicates(copies, dec)
            except Unresolved as e:
                bad.append(f"f{lead:03d} {name} (records {', '.join(str(c['n']) for c in [rec, *rec['dups']])}): {e}")
                continue
            rules.setdefault(rule, set()).add(lead)
        vals[(lead, name)] = dec(copies[use])
    if bad:
        return "gap", cyc, "; ".join(x for x in (note, f"{cyc}z unresolved duplicate 24 h records, day not stored: "
                                                + "; ".join(bad[:3]) + (f" (+{len(bad) - 3} more)" if len(bad) > 3 else "")) if x), []
    for rule, leads in sorted(rules.items()):
        what = {"identical": "byte-identical copies, first used",
                "header": "copies differ, the one passing the header checks used"}[rule]
        span = f"f{min(leads):03d}-f{max(leads):03d}" if len(leads) > 1 else f"f{min(leads):03d}"
        note = "; ".join(x for x in (note, f"duplicate 24 h records rule={rule} ({what}) at {len(leads)} leads {span}") if x)
    rows = []
    for lead in sorted({l for l, _, _ in jobs}):
        vs = (run + dt.timedelta(hours=lead - cfg["acc_h"])).strftime("%Y-%m-%dT%HZ")
        ve = (run + dt.timedelta(hours=lead)).strftime("%Y-%m-%dT%HZ")
        for s in grid.sites:
            c = s["code"]
            fields = (["apcp_6h"] if product == "core" else [f"p{p}" for p in PCTS] + ["bare"])
            val = ["" if vals[(lead, k)][c] is None else f"{vals[(lead, k)][c]:.2f}" for k in fields]
            rows.append([f"{day:%Y-%m-%d}", cyc, c, str(lead), vs, ve, *val, f"{grid.points[c]['km']:.2f}"])
    status = "ok" if cyc == cfg["cycles"][0] else "fallback"
    absent = sorted(set(expected_leads(product, cyc)) - {l for l, _, _ in jobs})
    if absent:
        status = "partial"
        note = "; ".join(x for x in (note, f"{cyc}z has no 24 h period at " + " ".join(f"f{h:03d}" for h in absent)) if x)
    return status, cyc, note, rows


# ---------------------------------------------------------------- asnow: the 06z run's snowfall periods
def _replay():
    import replay  # imported here so the core and qmd products never depend on it
    return replay


def asnow_periods():
    """(start lead, end lead) of the periods stored, ordered by end then start: the 1 h periods ending f001-f036
    and the 6 h periods ending f006-f168, the set replay.run_periods gives for a 06z core run, cut at f168."""
    return tuple(sorted(_replay().run_periods(last=ASNOW_LAST), key=lambda p: (p[1], p[0])))


def asnow_decode(msg, run, a, b, grid):
    return _replay().decode_asnow(msg, run, a, b, grid)


def fetch_asnow_day(client, day, grid, decoder=None, cyc=None, periods=None):
    """(status, cycle, detail, rows, missing) for one run-day from one run alone: 06z and all its periods (asnow), or
    the cycle and periods given (asnow1h). status: ok | partial | gap.
    missing: [run_date, reason, lead_start_h, lead_end_h, site] for every period (and site) not stored."""
    rp = _replay()
    decoder = decoder or asnow_decode
    cyc = cyc or PRODUCTS["asnow"]["cycles"][0]
    key = f"{day:%Y-%m-%d}"
    run = dt.datetime(day.year, day.month, day.day, int(cyc))
    if periods is None:
        periods, files = asnow_periods(), PRODUCTS["asnow"]["leads"]
        assert {b for _, b in periods} == set(files)
    else:
        files = sorted({b for _, b in periods})
    futs = {client.pool.submit(client.get, file_path(day, cyc, "core", h) + ".idx"): h for h in files}
    idx, no_file = {}, set()
    for f in cf.as_completed(futs):
        try:
            idx[futs[f]] = parse_idx(f.result().decode())
        except NotFound:
            no_file.add(futs[f])
    if not idx:
        return "gap", "", f"no {cyc}z run (no .idx for any of {len(files)} forecast hours)", [], \
            [[key, "no_run", "", "", ""]]
    stamp = f"{day:%Y%m%d}{cyc}"
    for h, recs in idx.items():
        if any(r["date"] != stamp for r in recs):
            raise ValueError(f"f{h:03d} .idx is not for run {stamp}")
    missing, jobs = [], {}
    for a, b in periods:
        if b in no_file:
            missing.append([key, "no_file", str(a), str(b), ""])
            continue
        try:
            rec = rp.asnow_record(idx[b], a, b)
        except ValueError:  # listed twice
            missing.append([key, "duplicate", str(a), str(b), ""])
            continue
        if rec is None:
            missing.append([key, "no_record", str(a), str(b), ""])
        else:
            jobs[(a, b)] = rec
    gf = {client.pool.submit(client.get, file_path(day, cyc, "core", b), r["offset"], r["end"]): (a, b)
          for (a, b), r in jobs.items()}
    msgs = {}
    for f in cf.as_completed(gf):
        try:
            msgs[gf[f]] = f.result()
        except NotFound:
            a, b = gf[f]
            missing.append([key, "no_grib", str(a), str(b), ""])
    rows = []
    for a, b in periods:  # decode in this thread only
        if (a, b) not in msgs:
            continue
        vals = decoder(msgs[(a, b)], run, a, b, grid)
        vs = (run + dt.timedelta(hours=a)).strftime("%Y-%m-%dT%HZ")
        ve = (run + dt.timedelta(hours=b)).strftime("%Y-%m-%dT%HZ")
        for s in grid.sites:
            c = s["code"]
            if vals.get(c) is None:
                missing.append([key, "masked", str(a), str(b), c])
                continue
            rows.append([key, cyc, c, str(a), str(b), str(b - a), vs, ve, f"{vals[c]:.6f}", "m",
                         f"{grid.points[c]['km']:.2f}"])
    missing.sort(key=lambda m: (MISSING_REASONS.index(m[1]), int(m[3] or 0), int(m[2] or 0), m[4]))
    if not missing:
        return "ok", cyc, "", rows, []
    counts = {r: sum(m[1] == r for m in missing) for r in MISSING_REASONS}
    detail = "; ".join(f"{r} {n}" for r, n in counts.items() if n)
    if no_file:
        detail += " (no file f" + " f".join(f"{h:03d}" for h in sorted(no_file)) + ")"
    return ("partial" if rows else "gap"), cyc, detail, rows, missing


class AsnowStore:
    """Season files of the asnow product: rows, the day log, the per-period missing list and the stats with
    counts by reason. Same layout and resume rule as Store, its own completeness test."""

    def __init__(self, data_dir, product, season):
        self.base = Store(data_dir, product, season)
        self.missing_path = self.base.dir / f"{season}-missing.csv"
        self.missing = {}
        if self.missing_path.exists():
            for r in csv.DictReader(io.StringIO(self.missing_path.read_text())):
                self.missing.setdefault(r["run_date"], []).append([r[c] for c in MISSING_COLUMNS])

    def __getattr__(self, name):
        return getattr(self.base, name)

    def done(self):
        """Days in the log (gap or partial: what is missing is counted) or stored with every period at every site."""
        out = set(self.base.logrows)
        want = len(asnow_periods())
        for d, rows in self.base.rows.items():
            if len({(r[2], r[3], r[4]) for r in rows}) == want * len({r[2] for r in rows}) and not self.missing.get(d):
                out.add(d)
        return out

    def add(self, day, status, cyc, detail, rows, missing=()):
        self.base.add(day, status, cyc, detail, rows)
        key = f"{day:%Y-%m-%d}"
        self.missing.pop(key, None)
        if missing:
            self.missing[key] = [list(m) for m in missing]

    def write(self):
        b = self.base
        b.stats["rows"] = sum(len(r) for r in b.rows.values())
        b.stats["missing_by_reason"] = {r: sum(m[1] == r for ms in self.missing.values() for m in ms)
                                        for r in MISSING_REASONS}
        paths = b.write()
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(MISSING_COLUMNS)
        for d in sorted(self.missing):
            w.writerows(self.missing[d])
        self.missing_path.write_text(buf.getvalue())
        return paths + [self.missing_path]


# ---------------------------------------------------------------- asnow1h: chosen cycles, 1 h periods, a points file
def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def hourly_periods(max_lead):
    """The 1 h periods ending f001 to f<max_lead>; the same whatever the cycle."""
    if not 1 <= max_lead <= PRODUCTS["asnow1h"]["leads"][-1]:
        raise ValueError(f"max lead {max_lead}: NBM's 1 h snowfall ends at f036")
    return tuple((h - 1, h) for h in range(1, max_lead + 1))


def parse_cycles(text):
    out = [c.strip() for c in text.split(",") if c.strip()]
    if not out or len(set(out)) != len(out) or any(c not in {f"{h:02d}" for h in range(24)} for c in out):
        raise ValueError(f"cycles {text!r}: want a comma list of different hours 00 to 23, two digits each")
    return out


def load_points(path):
    pts = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    codes = [p["code"] for p in pts]
    if not codes or len(set(codes)) != len(codes):
        raise ValueError(f"{path}: no points, or a code listed twice")
    return [{"code": p["code"], "lat": float(p["lat"]), "lon": float(p["lon"])} for p in pts]


def build_points(hrrr, flow):
    """The points list of research/nbm_points.json from its two homes: the resort and stake points of
    research/hrrr_points.json, then the sites of pipeline/flow.json, codes and coordinates as they stand there."""
    out = [{"code": p["code"], "lat": p["lat"], "lon": p["lon"], "name": p["name"], "src": "research/hrrr_points.json"}
           for p in hrrr["points"] if p["kind"] in ("resort", "stake")]
    return out + [{"code": s["code"], "lat": s["lat"], "lon": s["lon"], "name": s["name"], "src": "pipeline/flow.json"}
                  for s in flow["sites"]]


def points_text(points):
    return "[\n" + ",\n".join(" " + json.dumps(p) for p in points) + "\n]\n"


def season_of(day):
    y = day.year if day.month >= 7 else day.year - 1
    return f"{y}-{(y + 1) % 100:02d}"


def select_runs(cycles, season="", first="", last="", months="", now=None):
    """[(season, day, cycle)] in time order: the season's days or the plain range --first to --last (default today),
    leaving out runs that have not started yet."""
    now = now or utcnow()
    lo = dt.date.fromisoformat(first) if first else dt.date.min
    hi = min(dt.date.fromisoformat(last) if last else dt.date.max, now.date())
    if season:
        days = [d for d in season_days(season) if lo <= d <= hi]
    elif first:
        days = [lo + dt.timedelta(days=k) for k in range((hi - lo).days + 1)]
    else:
        raise ValueError("give --season, or --first for a plain date range")
    keep = [m for m in months.split(",") if m]
    return [(season or season_of(d), d, c) for d in days if not keep or d.strftime("%Y-%m") in keep
            for c in sorted(cycles) if dt.datetime(d.year, d.month, d.day, int(c)) <= now]


class Asnow1hStore(AsnowStore):
    """One season and cycle of asnow1h. Rows merge by point and period, so a retry can only add."""

    def __init__(self, data_dir, season, cyc, points):
        super().__init__(data_dir, f"asnow1h/{cyc}z", season)
        b = self.base
        b.product = "asnow1h"
        b.stats.update(product="asnow1h", cycle_utc=cyc)
        self.cyc, self.codes, self.dirty = cyc, [p["code"] for p in points], False
        have = b.stats.setdefault("points", {})
        moved = [p["code"] for p in points if have.get(p["code"], [p["lat"], p["lon"]]) != [p["lat"], p["lon"]]]
        if moved:
            raise SystemExit(f"{b.stats_path}: stored at other coordinates: {', '.join(moved)}. Give the moved point a "
                             "new code, or remove the season's files first")
        have.update({p["code"]: [p["lat"], p["lon"]] for p in points})

    def wanted(self, day, max_lead):
        """The periods to ask for: those without a row at every point."""
        have = {(r[2], int(r[3]), int(r[4])) for r in self.base.rows.get(f"{day:%Y-%m-%d}", [])}
        return tuple((a, b) for a, b in hourly_periods(max_lead) if any((c, a, b) not in have for c in self.codes))

    def merge(self, day, asked, rows, missing):
        """Add one fetch of the periods `asked`. Returns (status, detail) of the run-day as it now stands."""
        b, key = self.base, f"{day:%Y-%m-%d}"
        before = (b.rows.get(key), self.missing.get(key), b.logrows.get(key))
        by = {(int(r[4]), r[2]): r for r in b.rows.get(key, [])}
        by.update({(int(r[4]), r[2]): r for r in rows})
        out = [by[k] for k in sorted(by)]
        if missing and missing[0][1] == "no_run":
            # a run that is stored in part is there: the hours asked for have no file
            miss = [[key, "no_file", str(x), str(y), ""] for x, y in asked] if out else missing
        else:
            miss = missing
        if not (miss and miss[0][1] == "no_run"):
            ends = {str(y) for _, y in asked}
            miss = [m for m in self.missing.get(key, []) if m[1] != "no_run" and m[3] not in ends] + miss
        miss = sorted((list(m) for m in miss), key=lambda m: (int(m[3] or 0), MISSING_REASONS.index(m[1]), m[4]))
        counts = [(r, sum(m[1] == r for m in miss)) for r in MISSING_REASONS]
        detail = "; ".join(f"{r} {n}" for r, n in counts if n)
        status = "ok" if not miss else "partial" if out else "gap"
        self.add(day, status, self.cyc if out else "", detail, out, miss)
        self.dirty |= before != (b.rows.get(key), self.missing.get(key), b.logrows.get(key))
        return status, detail


def cmd_fetch_1h(a):
    points, cycles = load_points(a.points), parse_cycles(a.cycles)
    stores, todo = {}, []
    for season, day, cyc in select_runs(cycles, a.season, a.first, a.last, a.months):
        if (season, cyc) not in stores:
            stores[(season, cyc)] = Asnow1hStore(a.data, season, cyc, points)
        asked = stores[(season, cyc)].wanted(day, a.max_lead)
        if asked:
            todo.append((stores[(season, cyc)], day, cyc, asked))
    print(f"asnow1h {','.join(cycles)} to f{a.max_lead:03d}, {len(points)} points: {len(todo)} runs to fetch", flush=True)
    client, grid = Client(threads=a.threads), Grid(points)
    rec = {"run": a.run_id, "started": utcnow().strftime("%Y-%m-%dT%H:%MZ")}
    recs, errors, consecutive, since_pub, tried = {}, [], 0, 0, 0

    def flush():
        paths = []
        for s in stores.values():
            if s.dirty:
                paths += s.write()
                s.dirty = False
        if paths and a.publish:
            publish(a.data, paths, f"Blend archive asnow1h {','.join(cycles)}z" + (f" (run {a.run_id})" if a.run_id else ""))

    start = time.time()
    for store, day, cyc, asked in todo:
        if time.time() - start > a.max_minutes * 60:
            print("::warning::time budget reached; asnow1h is incomplete (rerun resumes)")
            break
        t0, tried = time.time(), tried + 1
        client.requests = client.bytes = 0
        rows = None
        try:
            _, _, _, rows, missing = fetch_asnow_day(client, day, grid, cyc=cyc, periods=asked)
            consecutive = 0
        except Exception as e:  # nothing stored, so the next call tries it again
            errors.append(f"{day} {cyc}z: {e}")
            print(f"::warning::{day} {cyc}z: {e}", flush=True)
            consecutive += 1
        st = store.stats
        st["requests"] += client.requests
        st["bytes"] += client.bytes
        st["seconds"] = round(st["seconds"] + time.time() - t0, 1)
        if rows is None:
            if consecutive >= 5:
                flush()
                sys.exit("5 runs failed in a row; stopping")
            continue
        if id(store) not in recs:
            recs[id(store)] = {**rec, "days": 0}
            st["runs"].append(recs[id(store)])
        recs[id(store)]["days"] += 1
        if grid.points:
            st.setdefault("grid_points", {}).update({c: {k: p[k] for k in ("km", "lat", "lon")}
                                                     for c, p in grid.points.items()})
        status, detail = store.merge(day, asked, rows, missing)
        print(f"{day} {cyc}z {status} {detail} asked={len(asked)} rows=+{len(rows)} req={client.requests} "
              f"MB={client.bytes / 1e6:.1f}", flush=True)
        since_pub += 1
        if since_pub >= a.batch_days * len(cycles):
            flush()
            since_pub = 0
    flush()
    print(f"done: {tried} runs tried, {len(errors)} errors", flush=True)
    if errors and len(errors) == tried:
        sys.exit("every run failed")


def size_run(client, day, cyc, periods):
    """What fetching one run would take, from its .idx files alone: requests and bytes (.idx files and records), the
    end leads listed, and [(reason, end lead)] of the periods that are not. A record that is the file's last has no
    length in the .idx and is counted in `unsized`."""
    rp = _replay()
    out = {"requests": len(periods), "bytes": 0, "listed": [], "missing": [], "unsized": 0}
    futs = {client.pool.submit(client.get, file_path(day, cyc, "core", b) + ".idx"): (a, b) for a, b in periods}
    for f in cf.as_completed(futs):
        a, b = futs[f]
        try:
            text = f.result()
        except NotFound:
            out["missing"].append(("no_file", b))
            continue
        out["bytes"] += len(text)
        try:
            rec = rp.asnow_record(parse_idx(text.decode()), a, b)
        except ValueError:
            out["missing"].append(("duplicate", b))
            continue
        if rec is None:
            out["missing"].append(("no_record", b))
            continue
        out["listed"].append(b)
        out["requests"] += 1
        if rec["end"] is None:
            out["unsized"] += 1
        else:
            out["bytes"] += rec["end"] - rec["offset"] + 1
    out["missing"].sort(key=lambda m: m[1])
    if len(out["missing"]) == len(periods) and all(r == "no_file" for r, _ in out["missing"]):
        out["missing"] = [("no_run", 0)]
    return out


def sample_days(days, n):
    """n evenly spaced days (the middle of n equal parts), or all of them when n is 0 or covers them."""
    return list(days) if not n or n >= len(days) else [days[(2 * i + 1) * len(days) // (2 * n)] for i in range(n)]


def cmd_size(a):
    points, cycles, periods = load_points(a.points), parse_cycles(a.cycles), hourly_periods(a.max_lead)
    runs, seasons = [], [s.strip() for s in a.season.split(",") if s.strip()] or [""]
    for s in seasons:
        runs += select_runs(cycles, s, a.first, a.last)
    client, total, problems = Client(threads=a.threads), {"requests": 0, "bytes": 0, "runs": 0}, []
    print(f"asnow1h {','.join(cycles)} to f{a.max_lead:03d}, {len(points)} points, .idx files only")
    print("season   cycle  runs  read  1 h periods listed  requests       GB")
    for season, cyc in sorted({(s, c) for s, _, c in runs}):
        days = [d for s, d, c in runs if (s, c) == (season, cyc)]
        read = sample_days(days, a.sample)
        got = [(d, size_run(client, d, cyc, periods)) for d in read]
        scale = len(days) / len(read)
        req, size = (round(scale * sum(g[k] for _, g in got)) for k in ("requests", "bytes"))
        print(f"{season}  {cyc}z   {len(days):5d} {len(read):5d}  {sum(len(g['listed']) for _, g in got):7d} of "
              f"{len(read) * len(periods):5d}   {req:9d} {size / 1e9:8.3f}", flush=True)
        total = {"requests": total["requests"] + req, "bytes": total["bytes"] + size, "runs": total["runs"] + len(days)}
        for d, g in got:
            for why in sorted({r for r, _ in g["missing"]}):
                problems.append(f"{d} {cyc}z {why} " + " ".join(f"f{b:03d}" for r, b in g["missing"] if r == why and b))
            if g["unsized"]:
                problems.append(f"{d} {cyc}z {g['unsized']} record(s) of unknown length, not in the bytes")
    est = "estimate, scaled from the days read" if a.sample else "every run read"
    print(f"total: {total['runs']} runs, {total['requests']} requests, {total['bytes'] / 1e9:.2f} GB, at most "
          f"{total['runs'] * len(periods) * len(points)} rows ({est})")
    print(f"not listed ({len(problems)}):" if problems else "not listed: none")
    for x in problems:
        print("  " + x.rstrip())


# ---------------------------------------------------------------- season files
class Store:
    def __init__(self, data_dir, product, season):
        self.dir = pathlib.Path(data_dir).resolve() / "blend" / product
        self.product, self.season = product, season
        self.csv = self.dir / f"{season}.csv"
        self.log = self.dir / f"{season}-log.csv"
        self.stats_path = self.dir / f"{season}-stats.json"
        self.rows, self.logrows = {}, {}
        if self.csv.exists():
            for r in csv.reader(io.StringIO(self.csv.read_text())):
                if r and r[0] != "run_date":
                    self.rows.setdefault(r[0], []).append(r)
        if self.log.exists():
            for r in csv.DictReader(io.StringIO(self.log.read_text())):
                self.logrows[r["run_date"]] = r
        self.stats = json.loads(self.stats_path.read_text()) if self.stats_path.exists() else {
            "product": product, "season": season, "requests": 0, "bytes": 0, "seconds": 0, "runs": []}

    def done(self):
        """Run-days logged as a gap or as partial, or stored with every expected lead. A stored day that is
        short of expected leads and not logged (possible before the partial check existed) is fetched again."""
        out = {d for d, r in self.logrows.items() if r["status"] in ("gap", "partial")}
        for d, rows in self.rows.items():
            if {int(r[3]) for r in rows} >= set(expected_leads(self.product, rows[0][1])):
                out.add(d)
        return out

    def add(self, day, status, cyc, detail, rows):
        key = f"{day:%Y-%m-%d}"
        self.rows.pop(key, None)  # a refetch replaces the day, so a day now a gap keeps no old rows
        if rows:
            self.rows[key] = rows
        self.logrows.pop(key, None)
        if status != "ok" or detail:  # an ok day with a note (e.g. a duplicate rule applied) is logged too
            self.logrows[key] = {"run_date": key, "status": status, "cycle_utc": cyc, "detail": detail}

    def write(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(COLUMNS[self.product])
        for d in sorted(self.rows):
            w.writerows(self.rows[d])
        self.csv.write_text(buf.getvalue())
        buf = io.StringIO()
        w = csv.DictWriter(buf, LOG_COLUMNS, lineterminator="\n")
        w.writeheader()
        for d in sorted(self.logrows):
            w.writerow(self.logrows[d])
        self.log.write_text(buf.getvalue())
        self.stats["run_days_stored"] = len(self.rows)
        self.stats["gap_days"] = sum(r["status"] == "gap" for r in self.logrows.values())
        self.stats["fallback_days"] = sum(r["status"] == "fallback" for r in self.logrows.values())
        self.stats["partial_days"] = sum(r["status"] == "partial" for r in self.logrows.values())
        self.stats_path.write_text(json.dumps(self.stats, indent=1) + "\n")
        return [self.csv, self.log, self.stats_path]


def git(data_dir, *args, check=True):
    return subprocess.run(["git", "-C", str(data_dir), *args], check=check, capture_output=True, text=True)


def publish(data_dir, paths, message, branch="research-data", tries=6):
    """Commit the given files, then pull --rebase and push, retrying (several season jobs share the branch)."""
    git(data_dir, "add", *[str(p) for p in paths])
    if git(data_dir, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    git(data_dir, "commit", "-q", "-m", message)
    for k in range(tries):
        pull = git(data_dir, "pull", "-q", "--rebase", "origin", branch, check=False)
        if pull.returncode == 0 and git(data_dir, "push", "-q", "origin", f"HEAD:{branch}", check=False).returncode == 0:
            return True
        if pull.returncode != 0:
            git(data_dir, "rebase", "--abort", check=False)
        time.sleep(5 * (k + 1) + random.random() * 5)
    raise RuntimeError("publish failed after retries")


def cmd_fetch(a):
    sites = json.loads(pathlib.Path(a.sites).read_text())["sites"]
    months = [m for m in (a.months or "").split(",") if m]
    store = (AsnowStore if a.product == "asnow" else Store)(a.data, a.product, a.season)
    first = dt.date.fromisoformat(a.first) if a.first else dt.date.min
    last = dt.date.fromisoformat(a.last) if a.last else dt.date.max
    todo = [d for d in season_days(a.season, months) if first <= d <= last and f"{d:%Y-%m-%d}" not in store.done()]
    print(f"{a.product} {a.season}: {len(todo)} run-days to fetch", flush=True)
    client, grid = Client(threads=a.threads), Grid(sites)
    t0, errors, since_pub, consecutive = time.time(), [], 0, 0
    run_rec = {"run": a.run_id, "started": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
               "days": 0}
    store.stats["runs"].append(run_rec)

    def flush(final=False):
        nonlocal t0
        el = time.time() - t0
        t0 = time.time()
        store.stats["requests"] += client.requests
        store.stats["bytes"] += client.bytes
        store.stats["seconds"] += round(el)
        client.requests = client.bytes = 0
        store.stats["grid_points"] = grid.points and {c: {k: p[k] for k in ("km", "lat", "lon")}
                                                      for c, p in grid.points.items()} or store.stats.get("grid_points")
        paths = store.write()
        if a.publish:
            msg = f"Blend archive {a.product} {a.season}: {len(store.rows)} run-days" + (" (final)" if final else "")
            publish(a.data, paths, msg + (f" (run {a.run_id})" if a.run_id else ""))

    start = time.time()
    for day in todo:
        if time.time() - start > a.max_minutes * 60:
            print(f"::warning::time budget reached; {a.product} {a.season} is incomplete (rerun resumes)")
            break
        try:
            if a.product == "asnow":
                status, cyc, detail, rows, missing = fetch_asnow_day(client, day, grid)
            else:
                status, cyc, detail, rows = fetch_day(client, day, a.product, grid)
            consecutive = 0
        except Exception as e:  # not stored, so a rerun retries it
            errors.append(f"{day}: {e}")
            print(f"::warning::{day}: {e}", flush=True)
            consecutive += 1
            if consecutive >= 5:
                flush(final=True)
                sys.exit("5 run-days failed in a row; stopping")
            continue
        if a.product == "asnow":
            store.add(day, status, cyc, detail, rows, missing)
        else:
            store.add(day, status, cyc, detail, rows)
        run_rec["days"] += 1
        since_pub += 1
        print(f"{day} {status} {cyc}z {detail} rows={len(rows)} req={client.requests} "
              f"MB={client.bytes / 1e6:.0f}", flush=True)
        if since_pub >= a.batch_days:
            flush()
            since_pub = 0
    flush(final=True)
    print(f"done: stored {len(store.rows)} run-days, {len(errors)} errors", flush=True)
    for e in errors:
        print("error", e)


def readme_1h(root):
    stats = [json.loads(p.read_text()) for p in sorted(root.glob("asnow1h/*/*-stats.json"))]
    if not stats:
        return []
    lines = ["", "## `asnow1h/<CC>z/<season>.csv`", "",
             "NBM's deterministic snowfall as in asnow, 1 h periods only, from the cycles and at the points asked for",
             "(`research/nbm_points.json` on `main`; `research/PLAN.md` section 10). Metres of snow. Each cycle has its own",
             "folder and none stands in for another. `-missing.csv` counts what is not stored; reruns try it again.", "",
             "| cycle | season | run-days stored | partial | gaps | rows | requests | GB | " + " | ".join(MISSING_REASONS) + " |",
             "|" + "---|" * (8 + len(MISSING_REASONS))]
    pts = {}
    for s in stats:
        pts.update(s.get("grid_points") or {})
        lines.append(f"| {s['cycle_utc']}z | {s['season']} | {s['run_days_stored']} | {s['partial_days']} | {s['gap_days']} | "
                     f"{s['rows']} | {s['requests']} | {s['bytes'] / 1e9:.1f} | "
                     + " | ".join(str(s["missing_by_reason"][r]) for r in MISSING_REASONS) + " |")
    lines += ["", "| point | km to grid point | lat | lon |", "|---|---|---|---|"]
    return lines + [f"| {c} | {v['km']} | {v['lat']} | {v['lon']} |" for c, v in sorted(pts.items())]


def cmd_readme(a):
    root = pathlib.Path(a.data).resolve() / "blend"
    stats = sorted(root.glob("*/*-stats.json"))
    lines = [
        "# National Blend archive pull (forecast numbers only)",
        "",
        "Written by `pipeline/blend_archive_fetch.py` (branch `research/blend-archive`) for the backtest in",
        "`research/PLAN.md` section 1. Forecasts only: no observations, nothing compared with what fell.",
        "",
        "**Source:** NOAA's public NBM archive, `https://noaa-nbm-grib2-pds.s3.amazonaws.com`, CONUS grid",
        "(2.54 km Lambert conformal). Each field is read from its GRIB2 file by byte range, using the `.idx`",
        "beside it; GRIB files are not stored. Sites and coordinates: `pipeline/flow.json` on `main`; each",
        "site's value is the nearest grid point (the `grid_km` column; points in the table below).",
        "**Units:** core and qmd: millimetres of water (the files' kg m-2); asnow: metres of snow. Times are UTC; `run_date` is the day of the run",
        "and `cycle_utc` its hour; `lead_h` is the end of the period in hours after the run.",
        "",
        "- **`core/<season>.csv`** (lead-time question): the deterministic 6 h total from the core files of",
        "  the 07z run. In the 01z and 07z runs the 6 h totals end on synoptic hours: f011, f017, ..., f263",
        "  (valid 18Z, 00Z, 06Z, 12Z; 43 periods per run). If any 07z file is missing the whole run-day comes",
        "  from the 01z run (same leads); if both are missing the day is a gap. The percentile files are not used.",
        "- **`qmd/<season>.csv`** (daily range test): 24 h totals from the percentile (qmd) files, p10/p50/p90",
        "  and `bare_mm`, the record the `.idx` leaves unlabelled (its GRIB header is a plain forecast,",
        "  template 4.8, not a percentile or a mean; the sizing found it differs from the sum of the core 6 h",
        "  totals). qmd files exist only at 00/06/12/18z, so the run is 06z (00z if 06z is missing). In the 06z",
        "  files a 24 h period ends every 6 h from f024 to f090, then every 12 h (f102 ... f162): 18 periods",
        "  with leads 24 to 168 h, each with its exact start and end.",
        "- **`asnow/<season>.csv`** (input N of `research/PLAN.md` section 8): NBM's own deterministic snowfall",
        "  (ASNOW) from the core files of the 06z run, never another run, as issued: one row per site and period",
        "  with its start and end lead, length, value and `units` (m, metres of snow, as in the files): the 1 h",
        "  periods to f036 and the 6 h periods to f168 (64 a run). Not re-tiled or summed. Every period not",
        "  stored is a line of **`asnow/<season>-missing.csv`** with its reason (no_run, no_file, no_grib,",
        "  no_record, duplicate, masked); the counts are in the stats file and the table below.",
        "- **`<product>/<season>-log.csv`**: run-days that used the fallback run, are gaps, or are `partial`",
        "  (stored, but the run lacks the 24 h period at leads where it is expected; named), with the reason.",
        "  An `ok` line records a rule applied to the run-day: `rule=identical` when the `.idx` lists a 24 h",
        "  record more than once and the copies are byte-identical (06z/00z qmd files of 2023-01-17 to",
        "  2023-02-02), `rule=header` when they differ and only one passes the header checks. Copies that",
        "  differ with nothing to tell them apart make the day a gap. Days absent from both the CSV and the",
        "  log were not fetched (yet).",
        "- **`<product>/<season>-stats.json`**: requests, bytes and seconds spent, run-days stored.",
        "",
        "Seasons run Nov 1 to Apr 30. A rerun skips run-days already stored (or logged as gaps).",
        "",
        "| product | season | run-days stored | fallback days | partial days | gap days | requests | GB |",
        "|---|---|---|---|---|---|---|---|",
    ]
    pts = None
    for p in stats:
        s = json.loads(p.read_text())
        pts = pts or s.get("grid_points")
        lines.append(f"| {s['product']} | {s['season']} | {s.get('run_days_stored', 0)} | "
                     f"{s.get('fallback_days', 0)} | {s.get('partial_days', 0)} | {s.get('gap_days', 0)} | {s['requests']} | {s['bytes'] / 1e9:.1f} |")
    miss = [json.loads(p.read_text()) for p in stats]
    miss = [s for s in miss if "missing_by_reason" in s]
    if miss:
        lines += ["", "asnow periods not stored, by reason (one line each in `asnow/<season>-missing.csv`):", "",
                  "| season | rows | " + " | ".join(MISSING_REASONS) + " |", "|---|---|" + "---|" * len(MISSING_REASONS)]
        lines += [f"| {s['season']} | {s.get('rows', 0)} | " + " | ".join(str(s['missing_by_reason'].get(r, 0))
                                                                    for r in MISSING_REASONS) + " |" for s in miss]
    if pts:
        lines += ["", "Nearest grid points:", "", "| site | km from site | lat | lon |", "|---|---|---|---|"]
        lines += [f"| {c} | {v['km']} | {v['lat']} | {v['lon']} |" for c, v in pts.items()]
    lines += readme_1h(root)
    out = root / "README.md"
    root.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    if a.publish:
        publish(a.data, [out], "Blend archive README")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--product", choices=PRODUCTS, required=True)
    f.add_argument("--season", default="", help="required except for asnow1h with --first")
    f.add_argument("--months", default="")
    f.add_argument("--first", default="", help="YYYY-MM-DD: skip run-days before this date")
    f.add_argument("--last", default="", help="YYYY-MM-DD: skip run-days after this date")
    f.add_argument("--data", required=True)
    f.add_argument("--sites", default="", help="flow.json; required except for asnow1h")
    f.add_argument("--points", default="", help="asnow1h: JSON list of {code, lat, lon}")
    f.add_argument("--cycles", default="", help="asnow1h: comma list, e.g. 00,12,18")
    f.add_argument("--max-lead", type=int, default=None, help="asnow1h: last period end, 1 to 36 (default 24)")
    f.add_argument("--threads", type=int, default=2)
    f.add_argument("--batch-days", type=int, default=10)
    f.add_argument("--max-minutes", type=float, default=320)
    f.add_argument("--run-id", default="")
    f.add_argument("--publish", action="store_true")
    z = sub.add_parser("size")
    z.add_argument("--season", default="", help="one season or a comma list")
    z.add_argument("--first", default="")
    z.add_argument("--last", default="")
    z.add_argument("--cycles", required=True)
    z.add_argument("--max-lead", type=int, default=24)
    z.add_argument("--points", required=True)
    z.add_argument("--sample", type=int, default=0, help="days read per season and cycle (0 = all)")
    z.add_argument("--threads", type=int, default=2)
    p = sub.add_parser("points")
    p.add_argument("--out", default=str(REPO / "research" / "nbm_points.json"))
    r = sub.add_parser("readme")
    r.add_argument("--data", required=True)
    r.add_argument("--publish", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd in ("fetch", "size") and not 1 <= a.threads <= 4:
        ap.error("--threads must be 1 to 4")
    if a.cmd == "size" or a.cmd == "fetch" and a.product == "asnow1h":
        a.max_lead = 24 if a.max_lead is None else a.max_lead
        try:
            parse_cycles(a.cycles), hourly_periods(a.max_lead)
        except ValueError as e:
            ap.error(str(e))
        if not a.points or not (a.season or a.first):
            ap.error("asnow1h needs --points, and --season or --first")
        (cmd_size if a.cmd == "size" else cmd_fetch_1h)(a)
    elif a.cmd == "fetch":
        if not a.season or not a.sites:
            ap.error(f"--product {a.product} needs --season and --sites")
        if a.points or a.cycles or a.max_lead is not None:
            ap.error("--points, --cycles and --max-lead are for asnow1h only")
        cmd_fetch(a)
    elif a.cmd == "points":
        read = lambda *p: json.loads(REPO.joinpath(*p).read_text(encoding="utf-8"))  # noqa: E731
        pathlib.Path(a.out).write_text(points_text(build_points(read("research", "hrrr_points.json"),
                                                                read("pipeline", "flow.json"))), encoding="utf-8")
    else:
        cmd_readme(a)


if __name__ == "__main__":
    main()
