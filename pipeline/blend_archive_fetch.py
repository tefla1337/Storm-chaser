#!/usr/bin/env python3
"""One-off pull of National Blend (NBM) point forecasts from NOAA's public archive, for the backtest
(research/PLAN.md section 1, "Which source answers which question" items 2 and 4).

Moves forecast numbers only: no observations, no comparison with what fell, no scoring.

  fetch  --product core|qmd --season 2023-24 [--months 2024-02,...] --data DIR --sites flow.json
  readme --data DIR        (rewrites DIR/blend/README.md from the per-season stats and logs)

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

Output (under DIR/blend/<product>/): <season>.csv, <season>-log.csv (fallbacks and gaps),
<season>-stats.json (requests, bytes, grid points). GRIB is never written to disk.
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

BUCKET = "https://noaa-nbm-grib2-pds.s3.amazonaws.com"
PRODUCTS = {
    # cycles in order of preference; leads are the end hours whose .idx files are read
    "core": {"cycles": ("07", "01"), "leads": tuple(range(11, 264, 6)), "acc_h": 6},
    "qmd": {"cycles": ("06", "00"), "leads": tuple(range(24, 169, 6)), "acc_h": 24},
}
PCTS = (10, 50, 90)
COLUMNS = {
    "core": ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end", "apcp_6h_mm", "grid_km"],
    "qmd": ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end",
            "p10_mm", "p50_mm", "p90_mm", "bare_mm", "grid_km"],
}
LOG_COLUMNS = ["run_date", "status", "cycle_utc", "detail"]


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
    store = Store(a.data, a.product, a.season)
    todo = [d for d in season_days(a.season, months) if f"{d:%Y-%m-%d}" not in store.done()]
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
        "**Units:** millimetres of water (the files' kg m-2). Times are UTC; `run_date` is the day of the run",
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
    if pts:
        lines += ["", "Nearest grid points:", "", "| site | km from site | lat | lon |", "|---|---|---|---|"]
        lines += [f"| {c} | {v['km']} | {v['lat']} | {v['lon']} |" for c, v in pts.items()]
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
    f.add_argument("--season", required=True)
    f.add_argument("--months", default="")
    f.add_argument("--data", required=True)
    f.add_argument("--sites", required=True)
    f.add_argument("--threads", type=int, default=2)
    f.add_argument("--batch-days", type=int, default=10)
    f.add_argument("--max-minutes", type=float, default=320)
    f.add_argument("--run-id", default="")
    f.add_argument("--publish", action="store_true")
    r = sub.add_parser("readme")
    r.add_argument("--data", required=True)
    r.add_argument("--publish", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        if not 1 <= a.threads <= 4:
            ap.error("--threads must be 1 to 4")
        cmd_fetch(a)
    else:
        cmd_readme(a)


if __name__ == "__main__":
    main()
