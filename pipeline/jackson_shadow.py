#!/usr/bin/env python3
"""Jackson Hole headline shadow: the update's one labelled line and its forecast-log row (Aybars, Dec 21 2026).

**Closed Dec 26 2026 (score_forecasts.py's header): no run writes a row any more.** The file stays because nws_rows.py and
three_way.py use its functions. It was run by the morning scan, after the day's own rows and before issue_record.py. Usage, from the repo root:
  python3 pipeline/jackson_shadow.py [--issued YYYY-MM-DD] [--flow DIR] [--write]
Reads the flow branch's stored NBM fetches (runs/nbm/*.json; fetched from origin like issue_record.py, or from a
checkout given with --flow). On a qualifying morning it prints the line for Wyoming's Why (live/states.md), and with
--write appends the row to live/forecasts.csv. Otherwise it prints nothing on stdout and says why on stderr:
no 06z run stored (no row, never another run), or N outside 6 to under 12. --write is refused for any day but
today (MT), and when a shadow row for that day is already logged.

Every definition (the run, the mornings, the band, 1.55, the stake, the scoring and the reading rule) lives in
pipeline/score_forecasts.py's header, "Jackson Hole headline shadow", and its functions; nothing is defined here.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_forecasts as sf  # noqa: E402

ROOT = HERE.parent


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def snaps_from_origin(issued, lane="nbm", branch="flow"):
    """[(stem, data)] for the stored fetches named on issued-1 or issued (UTC), from origin's flow branch. nws_rows.py
    reads runs/nws/ with lane="nws", and its rebuild also the season archive with branch="runs-<season>"."""
    ref = f"refs/remotes/origin/{branch}"
    git("fetch", "-q", "--depth", "1", "origin", f"+{branch}:{ref}")
    names = (git("ls-tree", "--name-only", ref, f"runs/{lane}/") or "").split()
    days = {(issued - dt.timedelta(1)).strftime("%Y%m%d"), issued.strftime("%Y%m%d")}
    out = []
    for p in names:
        stem = pathlib.PurePosixPath(p).stem
        if stem[:8] in days:
            try:
                out.append((stem, json.loads(git("show", f"{ref}:{p}") or "")))
            except ValueError:
                continue
    return out


def snaps_from_dir(flow, issued, lane="nbm"):
    days = {(issued - dt.timedelta(1)).strftime("%Y%m%d"), issued.strftime("%Y%m%d")}
    out = []
    for f in sorted((flow / "runs" / lane).glob("*.json")):
        if f.stem[:8] in days:
            try:
                out.append((f.stem, json.loads(f.read_text())))
            except ValueError:
                continue
    return out


def append_row(log, row):
    """Append the row by the log's own header; refuse a second shadow row for the same issue day."""
    with log.open(encoding="utf-8") as f:
        lines = [ln for ln in f if not ln.startswith("#")]
    head = next(csv.reader(lines[:1]))
    if any(sf.is_shadow(r) and r["issued"] == row["issued"] for r in csv.DictReader(lines)):
        return f"a {sf.SHADOW_SOURCE} row for {row['issued']} is already logged; nothing written"
    with log.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerow([row.get(k, "") for k in head])
    return None


def run(issued, snaps, write=False, today=None, log=None):
    """(line or None, message for stderr, exit code)."""
    pick = sf.shadow_pick(snaps, issued)
    if "reason" in pick:
        return None, pick["reason"], 0
    line = sf.shadow_line(issued, pick)
    if line is None:
        return None, f"no shadow row: NBM {pick['run']}z gives {pick['n']:g}\" for the two mornings, outside " \
                     f"{sf.SHADOW_LO:g} to under {sf.SHADOW_HI:g}", 0
    if write:
        if issued != today:
            return line, f"--write refused: rows are written only for today ({today}), not {issued}", 2
        why = append_row(log, sf.shadow_row(issued, pick))
        if why:
            return line, why, 2
        return line, f"wrote the {sf.SHADOW_SOURCE} row for {issued} to {log}", 0
    return line, "qualifies (not written; --write appends the row)", 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    today = dt.datetime.now(dt.timezone.utc).astimezone(sf.MT).date()
    ap.add_argument("--issued", type=dt.date.fromisoformat, default=today)
    ap.add_argument("--flow", type=pathlib.Path, help="a flow checkout instead of origin")
    ap.add_argument("--write", action="store_true", help="append the row to live/forecasts.csv (today only)")
    a = ap.parse_args(argv)
    snaps = snaps_from_dir(a.flow, a.issued) if a.flow else snaps_from_origin(a.issued)
    line, msg, code = run(a.issued, snaps, a.write, today, ROOT / "live" / "forecasts.csv")
    if line:
        print(line)
    print(msg, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
