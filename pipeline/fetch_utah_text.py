#!/usr/bin/env python3
"""Archive the University of Utah text products: the Utah Snow Ensemble for Alta-Collins (numbers)
and the Great Salt Lake-effect guidance.

Run by .github/workflows/plumes.yml after the plume images. Usage: fetch_utah_text.py <archive_dir>

Layout on the `plumes` branch:
  text/alta/<YYYYMMDDHH>.json   parsed ensemble tables for one run (water, snow, 6 h water, 6 h snow,
                                SLR, wet-bulb 0.5 C height; Min/P10/P25/P50/P75/P90/Max, 6-hourly, 10 days)
  text/lake/<YYYYMMDDHH>.txt    raw lake-effect guidance, one per GFS run
  latest/alta.md                the newest Alta run, short: totals by day, wet 6 h steps, run-to-run trend
  latest/lake-effect.md         hours with a lake-effect probability, from the newest GFS run
  publish-times.csv             fetch_plumes.py's log; one row here per new Alta run, product "alta-text" (log_post)

The Alta page is the 82-member Utah Snow Ensemble (51 ECMWF + 31 GEFS) at the nearest 800 m grid
point to Alta-Collins (9,416 ft). It does not split ECMWF from GEFS members: the plume images do.
"""
import datetime as dt
import email.utils
import html
import json
import pathlib
import re
import sys
import urllib.request
from zoneinfo import ZoneInfo

import utah_ssl

ALTA_URL = "https://weather.utah.edu/text/ensgefsdslccforecast.html"
LAKE_URL = "https://weather.utah.edu/text/LAKE_EFFECT.txt"
UA = "storm-chaser text archiver (github.com/tefla1337/Storm-chaser); once per run"
MT = ZoneInfo("America/Denver")
KEEP_DAYS = 7
TABLES = ["water_total", "snow_total", "water_6h", "snow_6h", "slr", "wetbulb_ft"]
ROWS = ["Min", "P10", "P25", "P50", "P75", "P90", "Max"]


def get(url):
    """(page text, the server's Last-Modified header or None)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60, context=utah_ssl.context()) as r:
        return r.read().decode("utf-8", "replace"), r.headers.get("Last-Modified")


def clean(cell):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", cell))).strip()


def parse_alta(page):
    page = re.sub(r"<style.*?</style>", "", page, flags=re.S)
    m = re.search(r"Initialized (\d{4}) UTC (\d{1,2} \w{3} \d{4})", page)
    if not m:
        raise ValueError("no initialization time on the Alta page")
    init = dt.datetime.strptime(f"{m.group(2)} {m.group(1)}", "%d %b %Y %H%M").replace(tzinfo=dt.timezone.utc)
    point = re.search(r"Guidance for ([^<\[]+?)\s*(?:\[|<)", page)
    tables = re.findall(r"<table.*?</table>", page, flags=re.S)
    if len(tables) != len(TABLES):
        raise ValueError(f"expected {len(TABLES)} tables, found {len(tables)}")
    out = {"run": init.strftime("%Y%m%d%H"), "point": point.group(1).strip() if point else None, "tables": {}}
    for name, t in zip(TABLES, tables):
        rows = [[clean(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, flags=re.S)]
                for r in re.findall(r"<tr.*?</tr>", t, flags=re.S)]
        head, body = rows[0], rows[1:]
        times = [dt.datetime.strptime(h, "%I %p %a %d %b %Y").replace(tzinfo=MT).astimezone(dt.timezone.utc)
                 .strftime("%Y-%m-%dT%H:%MZ") for h in head[1:]]
        got = {r[0]: [float(v) if v not in ("", "-") else None for v in r[1:]] for r in body}
        if list(got) != ROWS:
            raise ValueError(f"{name}: unexpected rows {list(got)}")
        out["tables"][name] = {"times": times, "rows": got}
    return out


def mt(valid, fmt="%a %m/%d %H"):
    return dt.datetime.strptime(valid, "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc).astimezone(MT).strftime(fmt)


def trio(t, i, fmt="{:.2f}"):
    r = t["rows"]
    return "/".join("–" if r[k][i] is None else fmt.format(r[k][i]) for k in ("P10", "P50", "P90"))


SPLIT_RATIO = 2.5     # gap ratio that flags a split (ordinary skewed precip runs ~1.3-2.3; family splits Dec 2026: 3-7)
SPLIT_MIN_IQR = 0.20  # inches of water; below this the spread is too small to matter


def split_at(t, i):
    """Skew check on one total-water step, from pooled percentiles alone.
    Gap ratio = the wider of (P75-P50, P50-P25) over the narrower. A wide gap above the median means a
    wet tail; below it, a dry tail. Pooled percentiles carry no member identity, so this cannot say which
    family (51 ECMWF, 31 GEFS) is wetter, or that there are two clusters at all: a single right-skewed
    precipitation distribution trips it too (audit F-04, Dec 13 2026). It is a trigger to read the plume
    image, nothing more. Returns (ratio, side) or None. Calibration: live/utah-2026-12-12, Dec 12 2026."""
    r = t["rows"]
    p25, p50, p75 = r["P25"][i], r["P50"][i], r["P75"][i]
    if None in (p25, p50, p75) or p75 - p25 < SPLIT_MIN_IQR:
        return None
    lo, hi = p50 - p25, p75 - p50
    ratio = max(lo, hi) / max(min(lo, hi), 0.01)
    if ratio < SPLIT_RATIO:
        return None
    return ratio, ("wet tail" if hi > lo else "dry tail")


def render_alta(cur, history):
    T = cur["tables"]
    times = T["water_total"]["times"]
    lines = [f"# Alta-Collins: Utah Snow Ensemble numbers ({cur['run'][:8]} {cur['run'][8:]}z)", "",
             f"82 members (51 ECMWF + 31 GEFS), downscaled to 800 m; point {cur['point']}. "
             "Percentiles across members (P10/P50/P90). Water in inches, snow in inches, SLR = snow-to-liquid "
             "ratio, wet-bulb = height of the 0.5 °C wet-bulb (ft MSL; snow level proxy, Alta-Collins is 9,662 ft). "
             "ECMWF vs GEFS clusters: see the plume image `ens/<run>/CLN.png`. Times MT.", ""]
    # One row per day at 00 UTC (5 pm MST, 6 pm MDT), plus the last step. Picked by UTC, not by the MT hour
    # string, so the rows survive the switch to daylight time (audit F-12).
    rows = [i for i, v in enumerate(times) if v.endswith("T00:00Z") or i == len(times) - 1]
    splits = {i: split_at(T["water_total"], i) for i in rows}
    hits = [(i, x) for i, x in splits.items() if x]
    if hits:
        i, (ratio, side) = hits[0]
        lines += [f"**SKEW: {side} in total water from {mt(times[i])} on (gap ratio {ratio:.1f}, flag at "
                  f"{SPLIT_RATIO}).** Possibly two clusters, possibly one skewed spread: these percentiles pool all "
                  "82 members and can't tell which. Check the plume image `ens/<run>/CLN.png` before saying the "
                  "families differ, and name a family (ECMWF or GEFS) only from the image. If the image shows two "
                  "clusters, give them separately; if it shows one, the blended P10/P50/P90 stands. The flag is "
                  "cumulative: a skew on one day carries to every later day.", ""]
    else:
        lines += ["No skew flag in total water.", ""]
    lines += ["## Totals since the run started", "",
              "| By | Water P10/P50/P90 | Snow P10/P50/P90 | Skew |", "|---|---|---|---|"]
    for i in rows:
        x = splits[i]
        flag = f"{x[0]:.1f}, {x[1]}" if x else ""
        lines.append(f"| {mt(times[i])} | {trio(T['water_total'], i)} | {trio(T['snow_total'], i, '{:.0f}')} | {flag} |")
    lines += ["", "## Wet 6 h steps (P90 water ≥ 0.05\")", "",
              "| 6 h to (MT) | Water | Snow | SLR P25/P50/P75 | Wet-bulb ft P10/P50/P90 |", "|---|---|---|---|---|"]
    wet = 0
    for i, v in enumerate(times):
        if (T["water_6h"]["rows"]["P90"][i] or 0) >= 0.05:
            wet += 1
            s = T["slr"]["rows"]
            slr = "/".join("–" if s[k][i] is None else f"{s[k][i]:.0f}" for k in ("P25", "P50", "P75"))
            lines.append(f"| {mt(v)} | {trio(T['water_6h'], i)} | {trio(T['snow_6h'], i, '{:.0f}')} | {slr} | "
                         f"{trio(T['wetbulb_ft'], i, '{:.0f}')} |")
    if not wet:
        lines.append("| no wet steps | | | | |")
    lines += ["", "## Run-to-run trend by day (≈ median water, 06 to 06 UTC: 11 pm–11 pm MST, midnight in MDT; "
              "newest run first)", ""]
    runs = history[-5:][::-1]
    lines += ["| Day | " + " | ".join(f"{h['run'][4:6]}/{h['run'][6:8]} {h['run'][8:]}z" for h in runs) + " |",
              "|---|" + "---|" * len(runs)]
    for end in [t for t in times if t.endswith("06:00Z")]:
        start = (dt.datetime.strptime(end, "%Y-%m-%dT%H:%MZ") - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%MZ")
        cells = []
        for h in runs:
            w = h["tables"]["water_total"]
            idx = {tt: i for i, tt in enumerate(w["times"])}
            init = dt.datetime.strptime(h["run"], "%Y%m%d%H").strftime("%Y-%m-%dT%H:%MZ")
            p50 = w["rows"]["P50"]
            a = 0.0 if start == init else (p50[idx[start]] if start in idx else None)
            b = p50[idx[end]] if end in idx else None
            cells.append("–" if a is None or b is None else f"{max(b - a, 0):.2f}")
        if cells and cells[0] != "–":
            lines.append(f"| {mt(end, '%a %m/%d')} | " + " | ".join(cells) + " |")
    lines.append("\nDifferences of cumulative medians, so approximate. A day a run doesn't fully cover shows –.")
    lines += ["", "## Run-to-run trend (10-day totals, P50 and P10–P90)", "",
              "| Run | Water | Snow |", "|---|---|---|"]
    for h in history[-8:]:
        w, s = h["tables"]["water_total"], h["tables"]["snow_total"]
        lines.append(f"| {h['run'][:8]} {h['run'][8:]}z | {w['rows']['P50'][-1]:.2f} ({w['rows']['P10'][-1]:.2f}–"
                     f"{w['rows']['P90'][-1]:.2f}) | {s['rows']['P50'][-1]:.0f} ({s['rows']['P10'][-1]:.0f}–"
                     f"{s['rows']['P90'][-1]:.0f}) |")
    lines.append("\nRuns end at different dates, so this shows each run's whole 10 days, not a fixed storm window.")
    return "\n".join(lines) + "\n"


def lake_run(text):
    m = re.search(r"(\d{2})-(\d{2})-(\d{4}) (\d{2})Z GFS", text)
    return f"{m.group(3)}{m.group(1)}{m.group(2)}{m.group(4)}" if m else None


def render_lake(text, rc):
    lines = [f"# Great Salt Lake-effect guidance (GFS {rc[:8]} {rc[8:]}z)", "",
             "Experimental, automated guidance by Trevor Alcott and Jim Steenburgh (University of Utah), "
             "from the GFS. Hours with a lake-effect probability of 5% or more (last columns), MT. Full text: `text/lake/`.", ""]
    head = None
    rows = []
    for ln in text.splitlines():
        if ln.startswith("FHR"):
            head = ln
        elif head and re.match(r"\s*\d+\s+\w{3} \d", ln):
            pcts = re.findall(r"(\d+)%", ln)  # last % column is the lake-effect probability
            if len(pcts) >= 2 and int(pcts[-1]) >= 5:
                rows.append(ln.rstrip())
    if notes := re.search(r"(DUE TO CHANGES.*?)\n\n", text, flags=re.S):
        lines += [f"Note from the product: {' '.join(notes.group(1).split()).capitalize()}", ""]
    if rows:
        lines += ["```", head, *rows, "```"]
    else:
        lines.append("No hour at 5% or more in the next 120 h.")
    return "\n".join(lines) + "\n"


# A run posts ~11 h after its start, sometimes ~16 h (plumes publish-times.csv, Dec 9-13 2026), and the next one
# starts 12 h later, so the newest run is normally at most ~28 h old. Older than this = at least one cycle missed.
STALE_HOURS = 30


def run_age_h(run, now):
    """Hours from a run's start (YYYYMMDDHH, UTC) to now."""
    return (now - dt.datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc)).total_seconds() / 3600


def stale_note(run, now, failed=False):
    """A STALE line for the top of alta.md when no newer run has posted (IMPROVE, Dec 14 2026). The failed-fetch
    notice only covers our side; this covers the site not posting. None when the run is fresh enough."""
    age = run_age_h(run, now)
    if age <= STALE_HOURS:
        return None
    return (f"**STALE: the {run[:8]} {run[8:]}z run is {age:.0f} h old at this check "
            f"({now.astimezone(MT):%a %m/%d %H:%M} MT); "
            f"{'no newer run archived (our fetch failed, so whether one posted is unknown)' if failed else 'no newer run has posted'}"
            f". Runs normally post 11-16 h after "
            f"their start, so the newest should be under ~28 h old. Treat these numbers as a stale anchor "
            f"(scan/short-range.md, Weighing it).**")


def prune(folder, suffix, now):
    for f in folder.glob(f"*{suffix}"):
        try:
            t = dt.datetime.strptime(f.stem, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
        if t < now - dt.timedelta(days=KEEP_DAYS):
            f.unlink()


def log_post(root, run, last_modified, fetched):
    """Append one Alta text run to publish-times.csv in fetch_plumes.py's columns, as product "alta-text" (the
    pictures are "ens"; the text can post well after them). The first row for a run is kept: a re-post adds nothing.
    No or an unreadable Last-Modified leaves that cell blank. Never raises: the log must not cost us the data."""
    try:
        try:
            posted = email.utils.parsedate_to_datetime(last_modified).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        except (TypeError, ValueError):
            posted = ""
        log = root / "publish-times.csv"
        old = log.read_text() if log.exists() else ""
        if any(ln.startswith(f"alta-text,{run},") for ln in old.splitlines()):
            return
        header = "" if old else "product,run,first_last_modified,first_fetched,sites_at_first_seen\n"
        with log.open("a") as f:
            f.write(f"{header}alta-text,{run},{posted},{fetched.isoformat(timespec='minutes')},1\n")
    except Exception as e:
        print(f"::warning::Alta text: posting time of run {run} not logged: {e}")


def main():
    root = pathlib.Path(sys.argv[1])
    now = dt.datetime.now(dt.timezone.utc)
    latest = root / "latest"
    latest.mkdir(parents=True, exist_ok=True)

    alta_dir = root / "text" / "alta"
    alta_dir.mkdir(parents=True, exist_ok=True)
    failed = None
    try:
        text, last_modified = get(ALTA_URL)
        fetched = dt.datetime.now(dt.timezone.utc)
        cur = parse_alta(text)
        path = alta_dir / f"{cur['run']}.json"
        new = not path.exists()
        print(f"Alta text: run {cur['run']} ({'new' if new else 'already archived'})")
        path.write_text(json.dumps(cur, separators=(",", ":")) + "\n")
        if new:  # a run archived before this log began gets no row: its first fetch time is not known here
            log_post(root, cur["run"], last_modified, fetched)
    except Exception as e:
        failed = str(e)[:120]
        print(f"Alta text: failed: {e}")
        utah_ssl.note_failure(e, ALTA_URL)
    prune(alta_dir, ".json", now)
    history = [json.loads(f.read_text()) for f in sorted(alta_dir.glob("*.json"))]
    if history:
        page = render_alta(history[-1], history)
        if failed:  # say so on the page, so a fresh branch doesn't pass off an old run (audit F-06)
            head, rest = page.split("\n", 1)
            page = (f"{head}\n\n**The fetch at {now.astimezone(MT):%a %m/%d %H:%M} MT failed ({failed}); "
                    f"this is still the {history[-1]['run'][:8]} {history[-1]['run'][8:]}z run.**\n{rest}")
        if note := stale_note(history[-1]["run"], now, failed=bool(failed)):
            head, rest = page.split("\n", 1)
            page = f"{head}\n\n{note}\n{rest}"
        (latest / "alta.md").write_text(page)

    lake_dir = root / "text" / "lake"
    lake_dir.mkdir(parents=True, exist_ok=True)
    try:
        text, _ = get(LAKE_URL)
        rc = lake_run(text)
        if not rc:
            raise ValueError("no GFS run line")
        (lake_dir / f"{rc}.txt").write_text(text)
        (latest / "lake-effect.md").write_text(render_lake(text, rc))
        print(f"Lake effect: GFS {rc}")
    except Exception as e:
        print(f"Lake effect: failed: {e}")
        utah_ssl.note_failure(e, LAKE_URL)
    prune(lake_dir, ".txt", now)


if __name__ == "__main__":
    main()
