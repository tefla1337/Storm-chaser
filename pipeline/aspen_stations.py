#!/usr/bin/env python3
"""Aspen station pages: save the hourly table of Snowmass and Highlands every day.

Aybars, Dec 16 2026 (build-hold exception, DECISIONS.md): the two public pages on weather.aspensnowmass.com hold
only about 25 hourly rows and keep no archive, so each day not saved is lost.

What is stored (branch `obs`, folder `aspen/`; nothing else on the branch is touched):
  <page>-YYYY-MM.csv  one row per page x printed date-time x station group x column, as printed:
                      page, year, date (MM/DD as printed), time (HH:MM as printed), tz, group, column, unit,
                      value, fetched_utc (the fetch that first stored the row).
                      year is resolved from the fetch time (the page prints month/day only): the year that puts
                      the printed date nearest the fetch date, so 12/31 read on Jan 1 is the old year.
                      tz is always `unstated`: the page does not say its clock; nothing is converted.
                      value: "-" or blank on the page is stored empty (missing), never as zero; anything else
                      exactly as printed. No unit conversion, no renaming, no derived numbers.
  revised.csv         every time a re-read shows a different value for a stored cell. The first stored value
                      is kept (kind `changed`), except that a cell stored missing and later printed with a value
                      takes the value (kind `filled`). Each difference is written once.
  log.csv             one line per page per fetch (ok / failed, with the page's "Last refreshed" text and the
                      server's Last-Modified header), and a `gap` line listing any hour missing between the first
                      and last stored hour of the last three days.
  raw/<page>-<UTC>.html.gz   the page as fetched, kept 7 days (also when it failed to parse), for repairs.
  README.md           what each file is.

Merge key: (page, year, date, time, group, column, unit). An hour the page no longer shows is never dropped.
A page whose layout differs from LAYOUT (table count, groups, columns, units, row width, date/time format)
fails loudly: nothing stored for it, the other page is still saved, the job exits 1.

Station facts (checked Dec 21 2026; nothing here is used by the code, and nothing is scored):
  Record so far: 24 ok fetches per page, Dec 16 16:42Z to Dec 21 19:12Z, no failure and no gap line; 148 hours each.
  Cloud 9: every cell of `Cloud 9` and `Cloud 9 7am` has been blank or "-" in all 148 hours, so there is no reading yet.
  Positions: weather.aspensnowmass.com prints none. OpenSnow's pages (opensnow.com/location/snowmass/weather-stations
  and .../aspenhighlands/weather-stations) list these; ground = USGS elevation at that point (epqs.nationalmap.gov).
  That they are the same instruments as our groups is inferred from the names; no readings were compared.
    group     OpenSnow name                     position              height printed  ground
    Timbline  Snowmass Ski Area Timberline      39.1729, -106.9491    11,522 ft       11,471 ft
    Mid Alt   SM Mid ALT                        39.1826, -106.9513    none ("0 ft")   10,398 ft
    N.Woods   Aspen Highlands Nwoods            39.1297, -106.8706    11,800 ft       11,660 ft
    Cloud 9   Aspen Highlands Ski Area Cld 9    39.1512, -106.8695    10,828 ft       10,812 ft
  Two groups have a second listing with no height: "SM Timberline - TLS" 39.1728, -106.9492, and "AH Northwoods" 39.1292,
  -106.8724 (ground 11,867 ft, 207 ft above the other). Which one feeds the resort's page is unknown. Cld 9 was seen
  only in a web-search summary of OpenSnow pages, not on a page itself.
  Clock: "Last refreshed" was the server's Last-Modified (UTC) minus 7 h in all 48 fetches, so the page is on MST in
  winter. That the hourly rows use the same clock, and what happens in daylight time (TODO.md, Mar 2027), is not stated.
  Open: whether `Timbline Snow` 24hr (06:00) and the `7am` groups are what the morning report uses.

Polite reading: the public HTML pages only, a plain user agent naming the repo, no login, key or hidden data
address, no redirect following; a block, redirect or challenge page is a logged failure. The workflow calls this
at most about four times a day (throttle: skip while every page's last ok save is under --min-hours old).

Usage:
  aspen_stations.py run --out <obs checkout> [--publish --branch obs] [--min-hours 5]
"""
import argparse
import csv
import datetime as dt
import gzip
import io
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

UTC = dt.timezone.utc
PAGES = {
    "snowmass": "https://weather.aspensnowmass.com/snowmass-summary.html",
    "highlands": "https://weather.aspensnowmass.com/highlands-summary.html",
}
UA = "Storm-chaser station save (+https://github.com/tefla1337/Storm-chaser)"
FIELDS = ["page", "year", "date", "time", "tz", "group", "column", "unit", "value", "fetched_utc"]
REV_FIELDS = ["page", "year", "date", "time", "tz", "group", "column", "unit", "stored_value", "page_value",
              "kind", "fetched_utc"]
LOG_FIELDS = ["fetched_utc", "page", "status", "detail"]
MISSING = {"-", ""}
RAW_DAYS = 7
GAP_DAYS = 3

_T, _H, _D, _P = "Temp|°F", "Rel Hum|%", "Wind Dir|deg", "Baro|inHg"
_SNOW = ["Tot Snow|in", "New Snow|in"]
# The layout read on Dec 16 2026 (pipeline/fixtures/aspen/): group as printed, then column|unit as printed.
LAYOUT = {
    "snowmass": [
        ("Timbline", _SNOW + [_T, _H, _P, "T20|°C", "T Surface|°C", "Net Total|W/m²", "Albedo|"]),
        ("Mid Alt", _SNOW + [_T, _H, "Batt|V"]),
        ("Burn", [_T, _H, _P, "Wind|mph", _D, "Max Gust|mph", "Batt|V"]),
        ("Alpine", [_T, _H, "Wind|mph", _D, "Max Gust|mph", "Batt|V"]),
        ("ElkCamp", [_T, _H, "Wind|mph", _D, "Max Gust|mph", "Batt|V"]),
        ("Baldy", [_T, "Wind|mph", "Max Gust|mph", _D, _P, _H, "Batt|V"]),
        ("Timbline Snow", [f"{q} {w}|{u}" for w in ("1hr", "12hr", "24hr")
                           for q, u in (("HN", "in"), ("SWE", "in"), ("Dens", "%"))]),
    ],
    "highlands": [
        ("Base", [_T, _H, "Batt|V"]),
        ("Cloud 9", [_T, _H, "New Snow|in", "SWE 1hr|in", "Tot Snow|in", "Total SWE|in", _P, "Batt|V"]),
        ("N.Woods", [_T, _H, "New Snow|in", "SWE 1hr|in", "Tot Snow|in", "Total SWE|in", _P, "Batt|V"]),
        ("Loge", [_T, _H, "Wind Spd|mph", _D, "Max Gust|mph", "Net Rad|W/m²", "Batt|V"]),
        ("AHPeak", [_T, _H, "Wind Spd|mph", _D, "Max Gust|mph", "Batt|V"]),
        ("Cloud 9 7am", ["7am HN|in", "7am SWE|in", "Density|%"]),
        ("N.Woods 7am", ["7am HN|in", "7am SWE|in", "Density|%"]),
    ],
}

README = """# Aspen station pages (raw)

Written by `.github/workflows/aspen_stations.yml` (`pipeline/aspen_stations.py` on main). The hourly table of
weather.aspensnowmass.com `snowmass-summary.html` and `highlands-summary.html`, saved because the pages hold
only about 25 hours and keep no archive (Aybars, Dec 16 2026).

**Raw, unverified station readings, as the resort's page prints them ("This equipment can, and does, produce
inaccurate results from time to time"). Nothing here is scored.** The page states neither the stations' positions
and heights nor its clock; what is known from elsewhere is in the header of `pipeline/aspen_stations.py`.

- `<page>-YYYY-MM.csv`: one row per printed date-time, station group and column; value as printed, empty =
  "-" or blank (missing). `year` is resolved from the fetch time; `date` and `time` are as printed; `tz` =
  `unstated` (not converted). `fetched_utc` = the fetch that first stored the row.
- `revised.csv`: a later read showed a different value. The first value stays in the monthly file (`changed`);
  a cell first seen missing takes the later value (`filled`).
- `log.csv`: each fetch per page (ok or failed, with the page's "Last refreshed" text and the server's
  Last-Modified time), and `gap` lines: hours missing in the last three days of the record.
- `raw/`: each fetched page, gzipped, kept 7 days so a parser fault can be repaired by re-reading.

Format and rules: the header of `pipeline/aspen_stations.py`.
"""


class LayoutError(Exception):
    pass


class FetchError(Exception):
    pass


# ---------------------------------------------------------------- fetch

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # a redirect becomes an HTTPError: logged as a failure, never followed


def vet(status, url, ctype, body):
    """Raise FetchError unless this is the public page itself."""
    if status != 200:
        raise FetchError(f"HTTP {status}")
    if url not in PAGES.values():
        raise FetchError(f"unexpected address {url}")
    if "html" not in (ctype or ""):
        raise FetchError(f"content type {ctype}")
    low = body.lower()
    for mark in ("captcha", "incapsula incident", "request unsuccessful", "access denied", "login", "sign in"):
        if mark in low:
            raise FetchError(f"block, challenge or login page ('{mark}')")


def fetch(url, timeout=30):
    """Return (html text, Last-Modified header) or raise FetchError."""
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with opener.open(req, timeout=timeout) as r:
            raw = r.read()
            status, ctype, lm, final = r.status, r.headers.get("Content-Type", ""), r.headers.get("Last-Modified", ""), r.geturl()
    except urllib.error.HTTPError as e:
        where = e.headers.get("Location", "") if e.headers else ""
        raise FetchError(f"HTTP {e.code}" + (f" to {where}" if where else ""))
    except Exception as e:  # network, timeout, TLS
        raise FetchError(f"{type(e).__name__}: {e}")
    body = raw.decode("utf-8", errors="replace")
    vet(status, final, ctype, body)
    return body, lm


# ---------------------------------------------------------------- parse

class _Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self.cur, self.row, self.cell, self.unit, self.in_unit = [], None, None, None, None, False
        self.refreshed = ""
        self._strong = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            self.cur = {"groups": None, "cols": None, "rows": []}
            self.tables.append(self.cur)
        elif tag == "tr" and self.cur is not None:
            self.row, self.row_cls = [], a.get("class")
        elif tag in ("td", "th") and self.row is not None:
            self.cell, self.unit, self.span = "", None, int(a.get("colspan", 1) or 1)
        elif tag == "span" and self.cell is not None and "units" in (a.get("class") or "").split():
            self.in_unit, self.unit = True, ""
        elif tag == "strong":
            self._strong = ""

    def handle_endtag(self, tag):
        if tag == "span" and self.in_unit:
            self.in_unit = False
        elif tag in ("td", "th") and self.cell is not None:
            self.row.append((self.cell.strip(), (self.unit or "").strip(), self.span))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row_cls == "groups":
                self.cur["groups"] = self.row
            elif self.row_cls == "cols":
                self.cur["cols"] = self.row
            else:
                self.cur["rows"].append([c for c, _, _ in self.row])
            self.row = None
        elif tag == "table":
            self.cur = None
        elif tag == "strong" and self._strong is not None:
            if self._strong.strip().startswith("Last refreshed"):
                self.refreshed = self._strong.strip()[len("Last refreshed"):].strip()
            self._strong = None

    def handle_data(self, d):
        if self._strong is not None:
            self._strong += d
        if self.cell is not None:
            if self.in_unit:
                self.unit += d
            else:
                self.cell += d


def parse(page, html):
    """Return (cells, refreshed): cells = [(date, time, group, column, unit, value)] in page order.
    Raise LayoutError if the page is not laid out as LAYOUT[page]."""
    p = _Tables()
    p.feed(html)
    if len(p.tables) != 1:
        raise LayoutError(f"{len(p.tables)} tables (expected 1)")
    t = p.tables[0]
    if not t["groups"] or not t["cols"]:
        raise LayoutError("no group or column header row")
    groups = [(g, span) for g, _, span in t["groups"]]
    cols = [(c, u) for c, u, _ in t["cols"]]
    if cols[:2] != [("Date", ""), ("Time", "")] or groups[0] != ("", 2):
        raise LayoutError(f"first columns {cols[:2]}")
    expect = LAYOUT[page]
    seen = [(g, s) for g, s in groups[1:]]
    if [g for g, _ in seen] != [g for g, _ in expect]:
        raise LayoutError(f"station groups {[g for g, _ in seen]} (expected {[g for g, _ in expect]})")
    names, i = [], 2
    for (g, span), (_, ecols) in zip(seen, expect):
        got = [f"{c}|{u}" for c, u in cols[i:i + span]]
        if got != ecols:
            raise LayoutError(f"columns of {g}: {got} (expected {ecols})")
        names += [(g, *c.split("|", 1)) for c in got]
        i += span
    if len(cols) != i:
        raise LayoutError(f"{len(cols)} columns (expected {i})")
    if not t["rows"]:
        raise LayoutError("no rows")
    cells = []
    for r in t["rows"]:
        if len(r) != len(cols):
            raise LayoutError(f"row {r[:2]} has {len(r)} cells (expected {len(cols)})")
        if not re.fullmatch(r"\d{2}/\d{2}", r[0]) or not re.fullmatch(r"\d{2}:\d{2}", r[1]):
            raise LayoutError(f"date/time not MM/DD HH:MM: {r[:2]}")
        for (g, c, u), v in zip(names, r[2:]):
            cells.append((r[0], r[1], g, c, u, "" if v.strip() in MISSING else v.strip()))
    return cells, p.refreshed


def resolve_year(mmdd, fetched):
    """The year that puts the printed MM/DD nearest the fetch date (UTC)."""
    m, d = int(mmdd[:2]), int(mmdd[3:])
    best = None
    for y in (fetched.year - 1, fetched.year, fetched.year + 1):
        try:
            gap = abs((dt.date(y, m, d) - fetched.date()).days)
        except ValueError:  # 02/29 in a non-leap year
            continue
        if best is None or gap < best[0]:
            best = (gap, y)
    if best is None:
        raise LayoutError(f"impossible date {mmdd}")
    return best[1]


# ---------------------------------------------------------------- store

def _read(path, fields):
    if not path.exists():
        return []
    with path.open(newline="") as fh:
        rd = csv.DictReader(fh)
        if rd.fieldnames != fields:
            raise RuntimeError(f"{path}: header {rd.fieldnames} (expected {fields})")
        return list(rd)


def _write(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def _append(path, fields, rows):
    if not rows:
        return
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows(rows)


def _key(r):
    return (r["year"], r["date"], r["time"], r["group"], r["column"], r["unit"])


def _hour(r):
    return dt.datetime(int(r["year"]), int(r["date"][:2]), int(r["date"][3:]), int(r["time"][:2]), int(r["time"][3:]))


def _month_file(root, page, year, mmdd):
    return root / f"{page}-{year}-{mmdd[:2]}.csv"


def merge(root, page, cells, fetched):
    """Merge one parsed page into root (the aspen/ folder). Returns counts and gap hours."""
    stamp = fetched.strftime("%Y-%m-%dT%H:%MZ")
    new_rows = []
    for date, tm, g, c, u, v in cells:
        y = resolve_year(date, fetched)
        new_rows.append({"page": page, "year": str(y), "date": date, "time": tm, "tz": "unstated", "group": g,
                         "column": c, "unit": u, "value": v, "fetched_utc": stamp})
    files = {}
    for r in new_rows:
        files.setdefault(_month_file(root, page, r["year"], r["date"]), []).append(r)
    rev_path = root / "revised.csv"
    seen_rev = {(r["page"],) + _key(r) + (r["page_value"],) for r in _read(rev_path, REV_FIELDS)}
    revs, n = [], {"new": 0, "filled": 0, "changed": 0, "same": 0}
    for path, rows in sorted(files.items()):
        store = {_key(r): r for r in _read(path, FIELDS)}
        for r in rows:
            k = _key(r)
            old = store.get(k)
            if old is None:
                store[k] = r
                n["new"] += 1
                continue
            if old["value"] == r["value"]:
                n["same"] += 1
                continue
            kind = "filled" if old["value"] == "" else "changed"
            rk = (page,) + k + (r["value"],)
            if rk not in seen_rev:
                seen_rev.add(rk)
                revs.append({**{f: old[f] for f in ("page", "year", "date", "time", "tz", "group", "column", "unit")},
                             "stored_value": old["value"], "page_value": r["value"], "kind": kind,
                             "fetched_utc": stamp})
            n[kind] += 1
            if kind == "filled":
                store[k] = {**old, "value": r["value"]}
        out = sorted(store.values(), key=lambda r: (r["year"], r["date"], r["time"]))  # stable: page order kept
        _write(path, FIELDS, out)
    _append(rev_path, REV_FIELDS, revs)
    return n, gaps(root, page)


def gaps(root, page):
    """Hours missing between the first and last stored hour of the last GAP_DAYS days of the record."""
    files = sorted(root.glob(f"{page}-[0-9][0-9][0-9][0-9]-[0-9][0-9].csv"))[-2:]
    hours = {_hour(r) for f in files for r in _read(f, FIELDS)}
    if not hours:
        return []
    last = max(hours)
    first = max(min(hours), last - dt.timedelta(days=GAP_DAYS))
    out, h = [], first
    while h < last:
        if h not in hours:
            out.append(h)
        h += dt.timedelta(hours=1)
    return out


def prune_raw(root, now):
    gone = 0
    for f in (root / "raw").glob("*.html.gz"):
        m = re.search(r"-(\d{8}T\d{4})Z\.html\.gz$", f.name)
        if m and dt.datetime.strptime(m.group(1), "%Y%m%dT%H%M").replace(tzinfo=UTC) < now - dt.timedelta(days=RAW_DAYS):
            f.unlink()
            gone += 1
    return gone


def save_raw(root, page, html, fetched):
    p = root / "raw" / f"{page}-{fetched:%Y%m%dT%H%M}Z.html.gz"
    p.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        gz.write(html.encode("utf-8"))
    p.write_bytes(buf.getvalue())


def last_ok(root):
    """{page: datetime of the last ok save} from log.csv."""
    out = {}
    for r in _read(root / "log.csv", LOG_FIELDS):
        if r["status"] == "ok":
            t = dt.datetime.strptime(r["fetched_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
            out[r["page"]] = max(out.get(r["page"], t), t)
    return out


def due(root, now, min_hours):
    """False while every page's last ok save is under min_hours old."""
    lo = last_ok(root)
    return any(p not in lo or now - lo[p] >= dt.timedelta(hours=min_hours) for p in PAGES)


def apply(root, results, now):
    """Write this job's fetches into root (aspen/). results: {page: dict(fetched, html, last_modified, error)}.
    Returns the pages that failed."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text(README)
    log, failed = [], []
    for page in PAGES:
        res = results.get(page)
        if res is None:
            continue
        stamp = res["fetched"].strftime("%Y-%m-%dT%H:%MZ")
        if res.get("html") is not None:
            save_raw(root, page, res["html"], res["fetched"])
        err = res.get("error")
        if err is None:
            try:
                cells, refreshed = parse(page, res["html"])
                for date, *_ in cells:
                    resolve_year(date, res["fetched"])
            except LayoutError as e:
                err = f"layout changed: {e}"
        if err is not None:
            failed.append(page)
            log.append({"fetched_utc": stamp, "page": page, "status": "failed", "detail": err})
            continue
        n, gap = merge(root, page, cells, res["fetched"])
        hrs = sorted({(d, t) for d, t, *_ in cells})
        log.append({"fetched_utc": stamp, "page": page, "status": "ok",
                    "detail": (f"hours={len(hrs)} first={hrs[0][0]} {hrs[0][1]} last={hrs[-1][0]} {hrs[-1][1]} "
                               f"new={n['new']} same={n['same']} filled={n['filled']} changed={n['changed']} "
                               f"refreshed={refreshed or '?'} last_modified={res.get('last_modified') or '?'}")})
        if gap:
            log.append({"fetched_utc": stamp, "page": page, "status": "gap",
                        "detail": f"{len(gap)} hours missing: " + " ".join(f"{h:%m/%d %H:%M}" for h in gap)})
    _append(root / "log.csv", LOG_FIELDS, log)
    prune_raw(root, now)
    for r in log:
        print(f"{r['page']} {r['status']}: {r['detail']}")
    return failed


# ---------------------------------------------------------------- publish

def git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], check=check, capture_output=True, text=True)


def publish(out, branch, results, now, tries=6):
    """Rebuild aspen/ on top of the published branch and push (never force). obs.yml force-pushes the whole
    branch with whatever it checked out, and this lane may overlap itself: so each try starts from the branch as
    published, applies this job's fetches again (merge is idempotent) and pushes; a rejected push retries."""
    failed = None
    for k in range(tries):
        if git(out, "fetch", "-q", "origin", branch, check=False).returncode == 0:
            git(out, "reset", "-q", "--hard", f"origin/{branch}")
        elif k == 0 and git(out, "rev-parse", "-q", "--verify", "HEAD", check=False).returncode != 0:
            pass  # a branch that does not exist yet: first run starts it
        else:
            time.sleep(5 * (k + 1))
            continue
        failed = apply(pathlib.Path(out) / "aspen", results, now)
        git(out, "add", "-A", "aspen")
        if git(out, "diff", "--cached", "--quiet", check=False).returncode == 0:
            return failed
        git(out, "commit", "-q", "-m", f"Aspen station pages {now:%Y-%m-%dT%H:%MZ}")
        if git(out, "push", "-q", "origin", f"HEAD:{branch}", check=False).returncode == 0:
            return failed
        time.sleep(5 * (k + 1))
    raise RuntimeError("publish failed after retries")


def cmd_run(a):
    out = pathlib.Path(a.out)
    now = dt.datetime.now(UTC).replace(second=0, microsecond=0)
    if a.min_hours > 0 and not due(out / "aspen", now, a.min_hours):
        print(f"skip: every page saved within the last {a.min_hours} h")
        return 0
    results = {}
    for page, url in PAGES.items():
        fetched = dt.datetime.now(UTC).replace(second=0, microsecond=0)
        try:
            html, lm = fetch(url)
            results[page] = {"fetched": fetched, "html": html, "last_modified": lm, "error": None}
        except FetchError as e:
            results[page] = {"fetched": fetched, "html": None, "error": f"fetch: {e}"}
        time.sleep(2)
    if a.publish:
        failed = publish(out, a.branch, results, now)
    else:
        failed = apply(out / "aspen", results, now)
    for p in failed:
        print(f"::error::{p}: not saved this run (see aspen/log.csv)")
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True, help="checkout of the obs branch")
    r.add_argument("--publish", action="store_true")
    r.add_argument("--branch", default="obs")
    r.add_argument("--min-hours", type=float, default=0, help="skip while every page was saved this recently")
    a = ap.parse_args(argv)
    return cmd_run(a)


if __name__ == "__main__":
    sys.exit(main())
