#!/usr/bin/env python3
"""NBM and HRRR snowfall for the Utah RRFS test (research/PLAN.md section 11), kept on runs-<season> under
shortrange/. Forecast numbers only: nothing here reads a report or scores anything (utah_rrfs_score.py does).

  shortrange_save.py --out DIR [--first YYYY-MM-DD] [--last YYYY-MM-DD] [--max-minutes M]
  DIR is a checkout of runs-<season>. Every check looks at each run from Dec 14 2026 on that started at least
  EARLIEST_H ago and downloads only what its file does not hold yet; a run already complete costs no request.
  Exit 1 if a run was lost to network errors (what was read is written first; the next check retries the rest).
  A record NOAA has not posted, or never will, is named in the log and tried again at the next check.
  After SEASON_END it makes no request and exits 0: the archive branch is then next season's (archive_storms.py), and an
  empty shortrange/ there would otherwise be refilled with this season.

ROW FORMAT, shortrange/<YYYYMMDD>.csv (the UTC day the run started; append-only, a stored row is never changed)
  run_utc       YYYYMMDDHH of the run start (06, 12 and 18z)
  model         hrrr | nbm
  site          plume code (CLN, JHRV, ...)
  point         resort = the site's point in research/hrrr_points.json (SITES below; the study plot at Alta)
                chart  = the point the Utah RRFS chart is drawn for (CHART_POINTS below)
  lead_start_h, lead_end_h   hours after the run. hrrr: 0 to h, a run total (a window is the difference of two).
                nbm: h-1 to h, one hour's snow (a window is the sum of its hours).
  inches        model snowfall (ASNOW) at the nearest grid cell
HOURS KEPT (section 11's windows: a 05:00 MT report starts on the 12z run in standard time and on the 06z run in
daylight time, Alta's 04:00 MST on the 06z run all year; the 06z table reads f06 to f30; the night runs from lift
close, 23Z or 22Z, to 12Z or 11Z on the 18z run). test_utah_rrfs.py checks them against every day of the season.
Reads: HRRR through hrrr_archive_fetch.fetch_run (its record choice and header checks; it also fetches the water
record, which is not kept). NBM through replay.asnow_record and replay.decode_asnow, in nbm_hours() alone, so a
shared NBM fetcher can replace that one function (IMPROVE.md; blend_archive_fetch.py reads the same hours).
"""
import argparse
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend_archive_fetch as baf  # noqa: E402
import hrrr_archive_fetch as haf  # noqa: E402
import replay  # noqa: E402

FIRST, LAST = dt.date(2026, 12, 14), dt.date(2027, 4, 30)
SEASON_END = dt.date(2027, 6, 30)   # the last day runs-2026-27 is the season's branch
EARLIEST_H = 3      # HRRR f30 and NBM f30 are up well within 3 h of the run start; a late file waits for the next check
SITES = {"CLN": "CLN-STAKE", "JHRV": "R-JACKSON", "STORM": "R-STEAMBOAT", "SCEC2": "R-ABASIN", "CO070": "R-COPPER",
         "CABTP": "R-WINTERPARK", "SMASS": "R-SNOWMASS"}
# Latitude and longitude printed in each chart's title, as rrfs_save.py stores them (part B point_lat, point_lon; the
# same in every chart of Dec 14 to 21 2026). rrfs_save.py refuses to verify a chart drawn 0.5 km or more elsewhere.
CHART_POINTS = {"CLN": (40.585, -111.656), "JHRV": (43.586, -110.871), "STORM": (40.465, -106.736),
                "SCEC2": (39.687, -105.895), "CO070": (39.527, -106.227), "CABTP": (39.804, -105.768),
                "SMASS": (39.173, -106.953)}
HRRR_LEADS = {6: (5, 6, 29, 30), 12: (23, 24), 18: (4, 5, 17, 18)}
NBM_ENDS = {6: tuple(range(6, 31)), 12: tuple(range(1, 25)), 18: tuple(range(5, 19))}
COLUMNS = ["run_utc", "model", "site", "point", "lead_start_h", "lead_end_h", "inches"]
POINTS_FILE = pathlib.Path(__file__).resolve().parent.parent / "research" / "hrrr_points.json"


def points(path=POINTS_FILE):
    """[{code: "<site>/<point>", lat, lon}] for the 7 sites at both points."""
    by = {p["code"]: p for p in json.loads(pathlib.Path(path).read_text())["points"]}
    return ([{"code": f"{s}/resort", "lat": by[c]["lat"], "lon": by[c]["lon"]} for s, c in SITES.items()]
            + [{"code": f"{s}/chart", "lat": la, "lon": lo} for s, (la, lo) in CHART_POINTS.items()])


def due_runs(now, first=None, last=None):
    out, d = [], max(first or FIRST, FIRST)
    while d <= min(last or LAST, LAST):
        for h in sorted(HRRR_LEADS):
            r = dt.datetime(d.year, d.month, d.day, h)
            if r <= now - dt.timedelta(hours=EARLIEST_H):
                out.append(r)
        d += dt.timedelta(1)
    return out


def periods(model, hour):
    """The (lead_start_h, lead_end_h) kept for a cycle."""
    return [(0, h) for h in HRRR_LEADS[hour]] if model == "hrrr" else [(h - 1, h) for h in NBM_ENDS[hour]]


def stored(path):
    """Keys already in a day file: (run_utc, model, site/point, lead_start_h, lead_end_h)."""
    if not path.exists():
        return set()
    return {(r["run_utc"], r["model"], f"{r['site']}/{r['point']}", int(r["lead_start_h"]), int(r["lead_end_h"]))
            for r in csv.DictReader(io.StringIO(path.read_text()))}


def hrrr_totals(client, grid, run, todo):
    """({(0, lead): {code: inches}}, notes) from one HRRR run."""
    _, detail, rows, _, _ = haf.fetch_run(client, "hrrr", run, grid, leads=[b for _, b in todo])
    out = {}
    for _, code, lead, _, _, asnow_mm in rows:
        if asnow_mm != "":
            out.setdefault((0, int(lead)), {})[code] = float(asnow_mm) / 25.4
    return out, [detail] if detail else []


def nbm_hours(client, grid, run, todo):
    """({(a, b): {code: inches}}, notes) from one NBM core run. The only place that reads NBM (header)."""
    day, cyc, notes = run.date(), f"{run:%H}", []
    path = {b: baf.file_path(day, cyc, "core", b) for _, b in todo}

    def results(futs):
        for (a, b), f in futs.items():
            try:
                yield a, b, f.result()
            except baf.NotFound:
                notes.append(f"f{b:03d} file missing")

    recs = {}
    for a, b, raw in results({(a, b): client.pool.submit(client.get, path[b] + ".idx") for a, b in todo}):
        try:
            r = replay.asnow_record(baf.parse_idx(raw.decode()), a, b)
        except ValueError as e:
            notes.append(str(e))
            continue
        if r is None:
            notes.append(f"f{b:03d} lists no ASNOW {a}-{b} h")
        else:
            recs[(a, b)] = r
    out = {}
    for a, b, msg in results({k: client.pool.submit(client.get, path[k[1]], r["offset"], r["end"]) for k, r in recs.items()}):
        try:
            vals = replay.decode_asnow(msg, run, a, b, grid)
        except ValueError as e:
            notes.append(f"f{b:03d} header check failed ({e})")
            continue
        out[(a, b)] = {c: v / 0.0254 for c, v in vals.items() if v is not None}
    return out, notes


def save_run(root, run, model, client, grid, codes, fetch):
    """Fetch what one run still lacks and append it. (rows added, periods asked for, notes)."""
    ru, path = f"{run:%Y%m%d%H}", root / f"{run:%Y%m%d}.csv"
    have = stored(path)
    todo = [p for p in periods(model, run.hour) if any((ru, model, c, *p) not in have for c in codes)]
    if not todo:
        return 0, 0, []
    got, notes = fetch(client, grid, run, todo)
    new = [[ru, model, *c.split("/"), a, b, f"{got[(a, b)][c]:.5f}"] for a, b in todo for c in codes
           if c in got.get((a, b), {}) and (ru, model, c, a, b) not in have]
    if new:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        if not path.exists():
            root.mkdir(parents=True, exist_ok=True)
            w.writerow(COLUMNS)
        w.writerows(new)
        with path.open("a") as fh:
            fh.write(buf.getvalue())
    return len(new), len(todo), notes


def main(argv=None, now=None, sources=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--first", type=dt.date.fromisoformat)
    ap.add_argument("--last", type=dt.date.fromisoformat)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--max-minutes", type=float, default=40)
    a = ap.parse_args(argv)
    now = now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    if now.date() > SEASON_END:
        print(f"shortrange_save: the test's season ended on {SEASON_END}; nothing to save")
        return 0
    pts, root = points(), pathlib.Path(a.out) / "shortrange"
    codes = [p["code"] for p in pts]
    sources = sources or {
        "hrrr": (baf.Client(threads=a.threads, base=haf.SOURCES["hrrr"]["base"]), haf.Grid(pts), hrrr_totals),
        "nbm": (baf.Client(threads=a.threads), baf.Grid(pts), nbm_hours)}
    t0, failed, added = time.time(), 0, 0
    for run in due_runs(now, a.first, a.last):
        if time.time() - t0 > a.max_minutes * 60:
            print("::warning::time budget reached; the next check resumes")
            break
        for model, (client, grid, fetch) in sources.items():
            b0 = client.bytes
            try:
                n, asked, notes = save_run(root, run, model, client, grid, codes, fetch)
            except Exception as e:  # nothing stored for this run and model; the next check retries it
                failed += 1
                print(f"::warning::{run:%Y%m%d%H} {model}: {type(e).__name__}: {e}", flush=True)
                continue
            added += n
            if asked:
                print(f"{run:%Y%m%d%H} {model} rows={n} periods={asked} MB={(client.bytes - b0) / 1e6:.1f}"
                      + (f" missing: {'; '.join(notes)[:300]}" if notes else ""), flush=True)
    total = " and ".join(f"{c.bytes / 1e6:.1f} MB in {c.requests} requests ({m})" for m, (c, _, _) in sources.items())
    print(f"added {added} rows; downloaded {total}; {time.time() - t0:.0f} s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
