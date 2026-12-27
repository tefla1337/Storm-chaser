#!/usr/bin/env python3
"""The Colorado avalanche center's 2 km model, for the updates to read and comment on (Aybars, Dec 27 2026: "I would hope you're still reading the data and
commenting on it both for me in the app and internally for yourself as it comes in so we're not just ignoring it wholesale until end of season").

  python3 pipeline/center_read.py            run by every main update (SCAN.md, "The CAIC WRF"); writes nothing
  --runs DIR   a checkout of runs-<season> instead of origin
  --now TIME   the page as of this UTC time (2026-12-23T17:30Z), without NBM, HRRR and Utah's RRFS, which are read off the app's newest file

WHAT IT PRINTS
1. The next three report mornings at the five Colorado mountains: the center's inches (app_days.center_snow()), NBM's beside them, HRRR's and Utah RRFS's for the
   first, and what the center's run before had.
2. How it did: the mornings so far where the center, NBM or HRRR had 3"+ from the 12z run as the 24 h began (the members and hours of
   research/PLAN.md section 72's next-morning table), each beside the report, with what the center had two days earlier (hours 48 to 72); then each model's average miss
   at section 72's three mountains. Winter Park gives no report hour and Snowmass is not Aspen Highlands, so those two are shown and not counted.
A running look, not the grade: it moves no number of ours, and section 72's rules and its Apr 30 read don't change because of it. Only a report the resort gave
counts (kind "reported"). A number that is missing is "?", never 0.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_days as days  # noqa: E402
import caic_save  # noqa: E402
import nws_rows as nr  # noqa: E402
import score_forecasts as sf  # noqa: E402
import utah_rrfs_score as urs  # noqa: E402

ROOT, UTC, D = HERE.parent, dt.timezone.utc, dt.timedelta(days=1)
NAMES = {"CABTP": "Winter Park", "SCEC2": "A-Basin", "CO070": "Copper", "SMASS": "Snowmass (CAIC WRF: Aspen Highlands)", "STORM": "Steamboat summit"}
REPORT = {"CABTP": "winterpark", "SCEC2": "arapahoebasin", "CO070": "copper", "SMASS": "snowmass", "STORM": "steamboat-summit"}
GRADED = ("STORM", "SCEC2", "CO070")      # section 72's three; the other two are shown and left out of the averages
AHEAD, START_IN, SHOWN = 3, 3.0, 15


class Folder:
    """app_data.Git's read(), from a checkout."""

    def __init__(self, at):
        self.at = pathlib.Path(at)

    def read(self, _, path):
        return (self.at / path).read_text(encoding="utf-8")


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if r.returncode:
        raise ValueError((r.stderr.strip().splitlines() or ["git failed"])[-1])
    return r.stdout


def fetch(day, into):
    """caic/ and shortrange/ off the season's archive branch."""
    branch = nr.season_branch(day).replace("storms-", "runs-", 1)
    git("clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "-b", branch, git("-C", str(ROOT), "remote", "get-url", "origin").strip(), str(into))
    git("-C", str(into), "sparse-checkout", "set", "--no-cone", "/caic/", "/shortrange/")
    git("-C", str(into), "checkout", "-q")


def app_file():
    git("-C", str(ROOT), "fetch", "-q", "--depth", "1", "origin", "+refs/heads/site:refs/remotes/origin/site")
    return json.loads(git("-C", str(ROOT), "show", "origin/site:data/app.json"))


def next_report(now):
    end = now.astimezone(UTC).replace(hour=12, minute=0, second=0, microsecond=0)      # 5 am MST, as the app's own table
    return end if end > now else end + D


def ahead(tree, app, now):
    """[(report morning, {site: {"center", "was", "nbm", "hrrr", "rrfs"}})] and {site: the center's run}."""
    out, used = [], {}
    for n in range(AHEAD):
        end = next_report(now) + n * D
        day = end.date().isoformat()
        try:
            snow, runs = days.center_snow(tree, "", now, end)
        except ValueError:
            snow, runs = {}, {}
        used = used or runs
        try:                                    # each mountain's own run before: one the newest run lacks is not set beside itself
            old = days.center_snow(tree, "", now, end, 48, {c: dt.datetime.strptime(t + "+0000", "%Y-%m-%dT%H:%MZ%z") for c, t in runs.items()})[0] if runs else {}
        except ValueError:
            old = {}
        row = {}
        for c in NAMES:
            s = (app or {}).get("sites", {}).get(c, {})
            short = (s.get("short") or {}) if (app or {}).get("short", {}).get("d") == day else {}
            row[c] = {"center": snow.get(c), "was": old.get(c) if c in snow else None, "nbm": next((x.get("nbm") for x in s.get("mornings", []) if x["d"] == day), None),
                      "hrrr": short.get("hrrr"), "rrfs": short.get("rrfs")}
        out.append((day, row))
    return out, used


def sums(tree):
    """{(run, site): {lead: the center's inches, hour by hour, brought up to the run's printed total}}, read as asked."""
    log = {(r["run_utc"], c): r for r in csv.DictReader(tree.read("", "caic/runs.csv").splitlines()) for c, s in days.CENTER.items() if r["site"] == s}

    def over(run, c, a, b):
        r = log.get((run, c))
        if not r:
            return None
        h = {int(x["lead_h"]): float(x["snow_in"]) for x in csv.DictReader(tree.read("", f"caic/{run}/{days.CENTER[c]}.csv").splitlines())}
        whole = sum(h.values())
        return sum(h[k] for k in range(a + 1, b + 1)) * (float(r["total_snow_in"]) / whole if whole else 0)
    return over, {run for run, _ in log}


def record(tree, folder, reported):
    """[{"d", "site", "fell", "center", "nbm", "hrrr", "early"}], oldest first (header, 2)."""
    over, runs = sums(tree)
    short, out = urs.load_short(folder), []
    for run in sorted(r for r in runs if r.endswith("12")):
        s = dt.datetime.strptime(run, "%Y%m%d%H")
        day, early = (s + D).date().isoformat(), f"{s - 2 * D:%Y%m%d%H}"
        for c in NAMES:
            fell = reported.get((day, REPORT[c]))
            n, h = ([short.get((m, run, c, "resort"), {}).get(k) for k in ks] for m, ks in (("nbm", range(1, 25)), ("hrrr", [24])))
            x = {"center": over(run, c, 0, 24), "nbm": None if None in n else sum(n), "hrrr": h[0]}
            if fell is not None and max((v for v in x.values() if v is not None), default=0) >= START_IN:
                out.append({"d": day, "site": c, "fell": fell, **x, "early": over(early, c, 48, 72)})
    return out


def reports(main):
    """{(morning, resort): inches}, the scorer's own reading: the last row for a morning wins, a blank correction takes the report away."""
    return {(day, resort): x["snow"] for (resort, day), x in sf.load_reported(main).items() if x["kind"] == "reported" and x["snow"] is not None}


def page(table, used, rows):
    inch = lambda v: "?" if v is None else f'{v:.1f}"'  # noqa: E731
    runs = ", ".join(f"{t[11:13]}z {int(t[5:7])}/{int(t[8:10])}" for t in sorted(set(used.values()), reverse=True)) or "none"
    out = ["# CAIC WRF 2 km, the avalanche center's own model (read it, comment on it; it moves no number)", "",
           f"Run: {runs}. Snow for each morning's report, the 24 h to 5 am MST. ? is missing, not dry.", "",
           "| Report | Mountain | CAIC WRF 2 km | Its run before | NBM | HRRR | Utah RRFS |", "|---|---|---|---|---|---|---|"]
    for day, row in table:
        out += [f"| {day} | {NAMES[c]} | **{inch(x['center'])}** | " + " | ".join(inch(x[k]) for k in ("was", "nbm", "hrrr", "rrfs")) + " |" for c, x in row.items()]
    out += ["", f"## How it did, mornings a model had {START_IN:g}\"+ the morning before", ""]
    if not rows:
        return "\n".join([*out, "None yet."]) + "\n"
    out += ["| Report | Mountain | Fell | CAIC WRF 2 km | NBM | HRRR | CAIC WRF, two days earlier |", "|---|---|---|---|---|---|---|"]
    out += [f"| {x['d']} | {NAMES[x['site']]} | **{inch(x['fell'])}** | " + " | ".join(inch(x[k]) for k in ("center", "nbm", "hrrr", "early")) + " |" for x in rows[-SHOWN:]]
    whole = [x for x in rows if x["site"] in GRADED and None not in (x["center"], x["nbm"], x["hrrr"])]
    mornings = {x["d"] for x in whole}
    storms = sum((dt.date.fromisoformat(d) - D).isoformat() not in mornings for d in mornings)
    if whole:
        miss = ", ".join(f"{name} {sum(abs(x[k] - x['fell']) for x in whole) / len(whole):.1f}\" ({sum(x[k] - x['fell'] for x in whole) / len(whole):+.1f}\")"
                         for k, name in (("center", "CAIC WRF 2 km"), ("nbm", "NBM"), ("hrrr", "HRRR")))
        out += ["", f"Average miss (and how far over or under) at Steamboat, A-Basin and Copper, {len(whole)} row{'s' * (len(whole) != 1)} with all three models, {storms} storm{'s' * (storms != 1)}: {miss}. "
                    "A first impression until there are 20 or more storms."]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs", type=pathlib.Path)
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    now = dt.datetime.strptime(a.now + "+0000", "%Y-%m-%dT%H:%MZ%z") if a.now else dt.datetime.now(UTC)
    if now.astimezone(days.MT).date() > caic_save.LAST:
        print("The CAIC WRF is no longer saved this season: leave it out of the words and of Data gaps.")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = a.runs or pathlib.Path(tmp) / "runs"
        try:
            if not a.runs:
                fetch(now.date(), folder)
            tree = Folder(folder)
            tree.read("", "caic/runs.csv")
            table, used = ahead(tree, None, now)
            rows = record(tree, folder, reports(ROOT))
        except (ValueError, OSError) as e:
            print(f"The CAIC WRF could not be read: {e}. Name it in Data gaps.")
            return 1
        app = None
        if not a.now:
            try:
                app = app_file()
            except ValueError as e:
                print(f"NBM, HRRR and Utah RRFS are missing below: {e}")
        print(page(*(ahead(tree, app, now) if app else (table, used)), rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
