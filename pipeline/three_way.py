#!/usr/bin/env python3
"""Where tomorrow morning's snow number starts: the plain average of NBM, HRRR and the Utah RRFS chart, NBM alone beside it.
(Aybars, Dec 23 2026: DECISIONS.md. The rule card: playbook/model-trust.md, "Tomorrow morning's number".)

Run by every written update (pipeline/SCAN.md, "Tomorrow morning's start"), from the repo root:
  python3 pipeline/three_way.py --write
Prints one page: for each resort's next report, the average, NBM alone, the three members and the run they came from. With --write it
also appends the rows to live/forecasts.csv. It reads no report and scores nothing; score_forecasts.py does that ("Three-model start").
  --runs DIR  a checkout of runs-<season> instead of origin
  --now TIME  the page as of this UTC time (2026-12-23T17:30Z), from whatever the archive holds now; never with --write

DEFINITIONS (fixed Dec 24 2026, before any of these averages was set beside a report)
- Sites: SITES, the five the backtest covered. Every other resort starts from NBM as before.
- The report: the next one whose 24 hours have not ended (obs.json report_mt; Alta ends at 4 am MST, the others at 5 am MT). Never
  one further out. From 4 am on it is tomorrow's: the overnight update opens at 4:05 (Dec 26 2026), and its first number is not for a report that ends at 5.
- Members, points and hours are research/PLAN.md section 11's own, read by its own code: U the Utah chart's mean snow (verified
  charts only, at the chart's point), N NBM's hourly snow, H HRRR's, both at the resort. The start is (U + N + H) / 3, no weights.
- One run for all three, the newest that has all three whole over the report's 24 hours, out of the only two saved for this: the
  newest at or before those hours start (12z in standard time; 06z at Alta all year, and at every resort in daylight time), then that day's 06z.
  A later run starts inside the 24 hours, so it can't give them. Runs are never mixed: the backtest did not test a mix, and HRRR and NBM's 12z
  beside the chart's 06z would let two fresh models hide an old third.
- When they are in (runs-2026-27's own save times, Dec 22 and 23 2026): 06z HRRR and NBM about 2:15 am MST, chart about 4:15 am; 12z about
  8:15 and 10:15 am. So the overnight and morning updates mostly get the 06z, the afternoon one the 12z, the run the backtest's one-day figures rest on.
- A member missing from both runs: NO AVERAGE, and the start is NBM. A two-model average is never made. N is then the newest run's
  that has it; none either: latest/nbm.md.

ROWS (--write). Source `three-way` (the average) and `nbm-alone` (N, same run and hours), all four dates = the report's morning.
Note: run, top (the largest member), each member, and when it was read (MT). Logged where a member says 3"+ (score_forecasts.START_IN,
the backtest's own cut) or the site already has a row today, so a storm that faded during the day is not left on its first numbers. With no average,
the nbm-alone row is logged by itself, so the storm stays whole and the gap is counted. A run already logged today is not repeated.
Refused with --now, and for a morning that is the day it runs (after midnight that report's rows are the evening's).

THE LINE (--write). One comment line above the log's column names, RAN, says when this last ran and what it did, on a quiet day and when the
archive could not be read too. A rerun replaces it, so there is never a second. brief_check.py looks for this update's, and asks for a look when
it starts with NO_DATA: the archive could not be fetched, or it holds no member at any site for the next report. That is not a quiet day.
"""
import argparse
import csv
import datetime as dt
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import jackson_shadow as js  # noqa: E402
import nws_rows as nr  # noqa: E402
import score_forecasts as sf  # noqa: E402
import utah_rrfs_score as urs  # noqa: E402

ROOT = HERE.parent
SITES = sf.START_SITES
AVERAGE, ALONE = sf.START_SOURCES
RAN = "# three_way.py --write last ran "
NO_DATA = "no run data was read"
MEMBERS = {"N": "NBM", "H": "HRRR", "U": "Utah chart"}


def next_report(now, clock):
    """(report morning, start, end) of the next report whose hours have not ended, from 4 am on never today's (header)."""
    t = now.astimezone(sf.MT)
    day = t.date() + dt.timedelta(t.time() >= sf.UPDATE_HOURS["am"][0])
    while urs.window(day, clock)[2] <= now:
        day += dt.timedelta(1)
    return (day, *urs.window(day, clock)[1:])


def pick(store, short, site, day, clock):
    """{"run", "got": {member: inches or None}, "why": what each run lacked}: the newest of the two runs with all three members, else
    the newest with NBM."""
    looks = []
    for early in (False, True):
        run, s, e = urs.window(day, clock, early)
        if any(x["run"] == run for x in looks):
            continue
        u, _, why = sf.utah_mean(store, run, site, s, e)
        got = {"N": urs.nbm_sum(short, run, site, "resort", s, e), "H": urs.hrrr_diff(short, run, site, "resort", s, e), "U": u}
        looks.append({"run": run, "got": got, "lack": [f"{run[-2:]}z {MEMBERS[k]}" + (f" ({why})" if k == "U" else "") for k, v in got.items() if v is None]})
    whole = [x for x in looks if not x["lack"]]
    best = (whole or [x for x in looks if x["got"]["N"] is not None] or looks)[0]
    return {"run": best["run"], "got": best["got"], "why": [w for x in looks for w in x["lack"]]}


def build(main_dir, runs_dir, now):
    """[{"site", "clock", "day", "run", "got", "average", "why"}] for SITES."""
    store, short, clocks, out = sf.load_rrfs(runs_dir), urs.load_short(runs_dir), sf.report_clocks(main_dir), []
    for site in SITES:
        day, _, end = next_report(now, clocks[site])
        x = pick(store, short, site, day, clocks[site])
        v = x["got"].values()
        out.append({"site": site, "day": day, "end": end, **x, "average": None if None in v else sum(v) / 3})
    return out


def when(t):
    x = t.astimezone(sf.MT)
    return f"{x:%a} {x.month}/{x.day} {x.hour % 12 or 12}:{x:%M} {x:%p}".replace("AM", "am").replace("PM", "pm")


def page(xs, now, rebuilt=False):
    inch = lambda v: "missing" if v is None else f'{v:.1f}"'  # noqa: E731
    out = ["# Where tomorrow morning's snow number starts (trial)", "",
           *(["**A rebuild from what the archive holds now, not a live page.**", ""] if rebuilt else []),
           f"Read {when(now)} MT. Forecasts only. Start from the average and leave it only for a named reason (`playbook/model-trust.md`, "
           "\"Tomorrow morning's number\"). Every other resort, and every later morning, starts from NBM as before.", "",
           "| Resort | Report, for the 24 h to | **Start from** | NBM alone | HRRR | Utah chart | Run, all three |", "|---|---|---|---|---|---|---|"]
    for x in xs:
        g, run = x["got"], dt.datetime.strptime(x["run"] + "+0000", "%Y%m%d%H%z")
        start = f"**{inch(x['average'])}** average" if x["average"] is not None else (
            f"**{inch(g['N'])}** NBM, NO AVERAGE" if g["N"] is not None else "NO AVERAGE: `latest/nbm.md`")
        out.append(f"| {urs.NAMES[x['site']]} | {when(x['end'])} | {start} | " + " | ".join(inch(g[k]) for k in MEMBERS)
                   + f" | {run:%H}z ({when(run)}) |")
    for x in xs:
        if x["average"] is None:
            out.append(f"\n{urs.NAMES[x['site']]}: no average, no run has all three. Missing: {'; '.join(x['why'])}. Start from NBM; never average "
                       "the ones that are left.")
    return "\n".join(out) + "\n"


def rows_for(xs, now, logged):
    """The rows due (header, ROWS). logged: today's rows already in the log."""
    today, out = now.astimezone(sf.MT).date(), []
    for x in xs:
        top = max((v for v in x["got"].values() if v is not None), default=None)
        mine = [r for r in logged if sf.is_start(r) and r["site"] == x["site"] and r["issued"] == today.isoformat()]
        if x["day"] <= today or x["got"]["N"] is None or not (mine or round(top, 2) >= sf.START_IN):
            continue
        day = x["day"].isoformat()
        note = (f"run={x['run']} top={top:.2f} " + " ".join(f"{k}={'missing' if v is None else f'{v:.2f}'}" for k, v in x["got"].items())
                + f" read={now.astimezone(sf.MT):%Y-%m-%dT%H:%M}MT")
        new = {AVERAGE: x["average"], ALONE: x["got"]["N"]}
        if any(f"run={x['run']} " in r["note"] and r["source"] == (AVERAGE if x["average"] is not None else ALONE) for r in mine):
            continue
        out += [{"issued": today.isoformat(), "site": x["site"], "start": day, "end": day, "snow_from": day, "snow_to": day,
                 "snow_ml": f"{v:.2f}", "source": s, "note": note} for s, v in new.items() if v is not None]
    return out


def read_log(log):
    """(column names, rows)"""
    r = csv.DictReader(x for x in log.read_text(encoding="utf-8").splitlines() if not x.startswith("#"))
    rows = [{k: v or "" for k, v in x.items() if k} for x in r]
    return r.fieldnames, rows


def leave_line(log, now, what):
    """Puts THE LINE (header) above the column names, in the place of any older one. Every other byte stays."""
    lines = log.read_bytes().splitlines(keepends=True)
    lines = [x for x in lines if not x.startswith(RAN.encode())]
    at = next((n for n, x in enumerate(lines) if not x.startswith(b"#")), len(lines))
    lines.insert(at, f"{RAN}{now.astimezone(sf.MT):%Y-%m-%d %H:%M} MT: {what}\n".encode())
    log.write_bytes(b"".join(lines))


def last_ran(log):
    """(when THE LINE says this last ran (MT) or None, what it says it did)"""
    m = re.search(rf"(?m)^{re.escape(RAN)}(\d{{4}}-\d\d-\d\d \d\d:\d\d) MT: (.*)", log.read_text(encoding="utf-8"))
    return (dt.datetime.strptime(m[1], "%Y-%m-%d %H:%M").replace(tzinfo=sf.MT), m[2]) if m else (None, "")


def fetch(days, into):
    """The two or three day files needed, off the season's archive branch."""
    branch = nr.season_branch(days[-1]).replace("storms-", "runs-", 1)
    url = (js.git("remote", "get-url", "origin") or "").strip()
    want = [f"/{p.format(d=f'{d:%Y%m%d}')}" for d in days for p in ("rrfs/{d}.csv", "rrfs/{d}-log.csv", "shortrange/{d}.csv")]
    for cmd in (["clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "-b", branch, url, str(into)],
                ["-C", str(into), "sparse-checkout", "set", "--no-cone", *want], ["-C", str(into), "checkout", "-q"]):
        r = subprocess.run(["git", *cmd], capture_output=True, text=True)
        if r.returncode:
            raise ValueError(f"could not fetch {branch}: {(r.stderr.strip().splitlines() or ['git failed'])[-1]}")


def main(argv=None, now=None, log=ROOT / "live" / "forecasts.csv"):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs", type=pathlib.Path)
    ap.add_argument("--now")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    if a.now and a.write:
        ap.error("rows are only logged live: not with --now")
    if a.now:
        now = dt.datetime.strptime(a.now + "+0000", "%Y-%m-%dT%H:%MZ%z")
    now = now or dt.datetime.now(dt.timezone.utc)
    with tempfile.TemporaryDirectory() as tmp:
        if not a.runs:
            day = now.date()
            try:
                fetch([day - dt.timedelta(1), day], pathlib.Path(tmp) / "runs")
            except ValueError as e:
                print(f"NO AVERAGE: {e}. Start every resort from NBM (`latest/nbm.md`) and name it in Data gaps.")
                if a.write:
                    leave_line(log, now, f"{NO_DATA}, the season archive could not be fetched.")
                return 1
        xs = build(ROOT, a.runs or pathlib.Path(tmp) / "runs", now)
    print(page(xs, now, bool(a.now)))
    if a.write:
        head, logged = read_log(log)
        new = rows_for(xs, now, logged)
        with log.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows([r.get(k, "") for k in head] for r in new)
        did = f"logged {len(new)} rows: " + (", ".join(f"{r['site']} {r['source']} {r['snow_ml']}" for r in new) or
                                             f"no resort has {sf.START_IN:g}\"+ in a model, or this run is logged already") + "."
        if all(v is None for x in xs for v in x["got"].values()):
            did = f"{NO_DATA}, the archive holds none for the next report at any resort."
        leave_line(log, now, did)
        print(did[0].upper() + did[1:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
