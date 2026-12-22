#!/usr/bin/env python3
"""Make the `nws` forecast-log rows from the NWS grid's own 6 h snow steps (no hand math, no text periods).

Run by the scan (pipeline/SCAN.md, Write step 4) after the day's own rows are appended and before issue_record.py:
  python3 pipeline/nws_rows.py [--flow DIR] [--write]
For each of today's (MT) system rows with report mornings it prints one `nws` row for the same site and mornings, and
with --write appends it to live/forecasts.csv. A window with no row gets its reason on stderr: then there is no row,
never one worked out by hand. A row already logged by this script today is not repeated. Reads the flow branch's
stored grids (runs/nws/*.json, written by fetch_nws.py) from origin, or from a checkout given with --flow.

Definition (fixed Dec 21 2026, before any `nws` row was scored):
- Why not the text periods. A period's "New snow accumulation" is the total of every 6 h step the period touches, and
  periods change at 6 am/pm while steps change at 5 am/pm MST, so the steps from 5 am and from 5 pm are each printed in
  two periods. Checked on the 113 fetches stored Dec 17-21 2026 (849 printed amounts topping 2"+, all four offices, many
  of them re-issues for the same storms): the range held the sum of the touched steps, within half an inch, 99% of the time.
- Report morning D = the four steps from 12Z on D-1 to 12Z on D (5 am to 5 am MST). snow_ml = the sum over the row's
  mornings, of steps stored to 0.1". No range: the grid is one number.
- Stake clocks (`pipeline/obs.json` "reports", report_mt). 12Z is the step edge nearest every stated report time, winter
  and summer: exact for the 5 am stakes in standard time; one hour late for Alta (04:00 MST all year) and for the
  5 am stakes in daylight time; Targhee (07:00) two hours early in standard time, one in daylight time. Not corrected.
  Winter Park and Snowmass state no report time: the 5 am window is assumed there, as in our own rows.
- One grid per row: the newest stored fetch that holds every step the row needs, so all its steps are one issue. Steps
  start with the one under way at the fetch, so from 11 am MST a row for tomorrow morning falls back to the last grid
  fetched before 11; an issue since then is missed.
- The step under way at the read is used whole. The stored grids always still hold it (no site blank in 113 fetches). The
  last issue inside a step repeated the value from before it in 113 of 122 site-steps, but in only 6 of the 9 that held
  1"+; the other three fell. A changed value may be a new total or only what is left: the grid doesn't say, so such a
  row can read low.
- The whole stored grid is used, not only the 72 h on latest/nws.md. Checked on the 114 fetches stored Dec 17-22 2026 (293
  site issues, all four offices): no blank step before a site's last snow step, which held all its 6 hours; no zero on a
  step at 30 F or colder with 0.03"+ of water; median snow-to-water ratios 14-16 past 72 h, 13-16 inside it (Riverton moved
  most, 13 to 16). In the API's own grids (all 8 sites, one read, Dec 21) every snow value after the step under way was issued
  for its own 6 h, to the last. Past 72 h neighbouring steps more often repeat the same snow and water (two to
  four in a row): coarser timing, not padding.
- Refused: a missing or blank step in the window, so one that runs past the grid's last whole snow step (6 to 8 days out:
  report mornings to issued+7 in 902 of 912 stored site grids, issued+6 in the rest); no stored grid for the site; a grid
  issued more than `stale_hours` before the read.
- The note starts with score_forecasts.GRID_STEPS, then issue time, cell height, the fetch used and the steps, so a row
  can be recomputed. The scorer counts an `nws` row only with that tag (its header, "Expert and outside-model rows").
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_nws as fn  # noqa: E402
import jackson_shadow as js  # noqa: E402
import score_forecasts as sf  # noqa: E402

LOG = HERE.parent / "live" / "forecasts.csv"
CFG = json.loads((HERE / "flow.json").read_text())["nws"]


def needed(first, last):
    """Start times of the 6 h steps behind report mornings first..last."""
    t0 = dt.datetime.combine(first, dt.time(12), dt.timezone.utc) - dt.timedelta(1)
    return [t0 + dt.timedelta(hours=6 * i) for i in range(4 * ((last - first).days + 1))]


def window(snaps, site, first, last, now):
    """(snow_ml, note) for one site and its report mornings at `now` (UTC); ValueError with the reason if no row."""
    why = "no stored grid for this site"
    for stem, data in sorted(snaps, key=lambda s: s[0], reverse=True):
        g = (data.get("sites") or {}).get(site)
        if not g:
            continue
        age = fn.age_hours(now, g.get("update"))
        if age > CFG["stale_hours"]:
            if why.startswith("no stored grid for"):   # the newest one is already too old
                why = f"grid is STALE ({age:.0f} h old)"
            break
        why = "no current grid holds every step of these mornings"
        have = {fn.parse_time(r["t"]): r["snow_in"] for r in g["rows"]}
        xs = [have.get(t) for t in needed(first, last)]
        if None not in xs:
            cell = f"{g['elev_ft']} ft" if g.get("elev_ft") is not None else "height unknown"
            return f"{sum(xs):.1f}", (f"{sf.GRID_STEPS} NWS {g['wfo']} grid issued {fn.mt(g['update'])}; cell {cell}; fetch "
                                      f"{stem}Z; steps " + " ".join(f"{x:g}" for x in xs))
    raise ValueError(why)


def rows(log_rows, snaps, now):
    """(rows to add, reasons for the windows without one) for today's system rows."""
    today = now.astimezone(sf.MT).date().isoformat()
    mine = [r for r in log_rows if r["issued"] == today]
    done = {(r["site"], r["snow_from"], r["snow_to"]) for r in mine
            if r["source"] == "nws" and (r["note"] or "").startswith(sf.GRID_STEPS)}
    out, refused = [], []
    for r in mine:
        a, b = r.get("snow_from"), r.get("snow_to")
        if (r["source"] or "system") != "system" or not a or not b or (r["site"], a, b) in done:
            continue
        done.add((r["site"], a, b))
        try:
            ml, note = window(snaps, r["site"], dt.date.fromisoformat(a), dt.date.fromisoformat(b), now)
        except ValueError as e:
            refused.append(f"no nws row, {r['site']} {a}..{b}: {e}")
            continue
        out.append({"issued": today, "site": r["site"], "start": a, "end": b, "snow_from": a, "snow_to": b,
                    "source": "nws", "snow_ml": ml, "note": note})
    return out, refused


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--flow", type=pathlib.Path, help="a flow checkout instead of origin")
    ap.add_argument("--write", action="store_true", help="append the rows to live/forecasts.csv")
    a = ap.parse_args(argv)
    now = now or dt.datetime.now(dt.timezone.utc)
    day = now.date()   # UTC, as the fetches are named: that day's and the day before's are read
    snaps = js.snaps_from_dir(a.flow, day, "nws") if a.flow else js.snaps_from_origin(day, "nws")
    lines = [ln for ln in LOG.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    head = next(csv.reader(lines[:1]))
    out, refused = rows(list(csv.DictReader(lines)), snaps, now)
    new = [[r.get(k, "") for k in head] for r in out]
    csv.writer(sys.stdout, lineterminator="\n").writerows(new)
    if a.write and new:
        with LOG.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(new)
    print("\n".join(refused + [f"{len(new)} nws row(s) {'appended' if a.write else 'made, not written'}"]), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
