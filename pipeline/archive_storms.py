#!/usr/bin/env python3
"""Keep the plumes and model numbers for storms with a logged call, before the rolling branches drop them.

Run by .github/workflows/plumes.yml after the plume fetch. No Claude usage, no new requests to anyone:
it only copies files the `plumes` and `flow` branches already hold. Usage:
  archive_storms.py branch                               print the season's archive branch (storms-2026-27)
  archive_storms.py plan <main> <plumes> <flow> <index>  exit 0 if something new should be kept, 1 if not
  archive_storms.py copy <main> <plumes> <flow> <dest>   copy what's missing into <dest>; never deletes

Why (Aybars, Dec 14 2026): `plumes` keeps 7 days (RRFS 4) and `flow` 7, so by the time a storm is verified
the runs the call was made on are gone, and a storm can't be looked at again. Keeping every image would be
about 3 GB a season. This keeps what a call was plausibly made on, for storms that have a `live/` log.

Which storms: every live/<id>.md with `storm_window` and `logged` in its frontmatter, from the day it was
logged (its 00z run included: the morning scan reads it) through the last day of its window. Sites: the `sites:` names mapped to plume codes in
pipeline/plumes.json "storm_archive" (the region's default codes if none map).

Which runs (per storm, for its sites):
  ens   Utah Snow Ensemble plume: every 00z run; 12z runs only from 72 h before the window starts
        (the commit and execute days, when the afternoon look reads them)
  rrfs  RRFS ensemble plume: the 06z and 18z runs (what the morning scan and the 17:17 look read),
        from 60 h before the window starts
  flow  per-model run files (all sites, ~60 kB each): 00z and 12z cycles, same days as ens. These are
        the member-level numbers, which can be re-analysed by code; the images can't.
  text  Alta ensemble numbers and lake-effect text for the same ens runs, when Alta is in the call

Layout of the archive branch (one per season): the files keep their source paths (ens/<run>/<CODE>.png,
rrfs/..., flow/<model>/<cycle>.json, text/...), so two storms that share a run share the file.
storms/<id>.json lists each storm's files and the rule; index.json lists everything and the total size.
Nothing is ever removed, and copying stops at max_mb.
"""
import datetime as dt
import json
import pathlib
import re
import shutil
import sys
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
UTC = dt.timezone.utc


def season_branch(day):
    y = day.year if day.month >= 7 else day.year - 1
    return f"storms-{y}-{str(y + 1)[2:]}"


def frontmatter(text):
    if not text.startswith("---"):
        return {}
    out = {}
    for line in text.split("---")[1].splitlines():
        m = re.match(r"^(\w+):\s*(.*?)\s*(?:#.*)?$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def calls(main, cfg):
    """Logged storms: id, plume codes, window (MT dates) and the day the call was logged."""
    sa = cfg["storm_archive"]
    out = []
    for f in sorted((main / "live").glob("*.md")):
        fm = frontmatter(f.read_text())
        w = re.match(r"(\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})", fm.get("storm_window", ""))
        lg = re.match(r"\d{4}-\d{2}-\d{2}", fm.get("logged", ""))
        if not fm.get("id") or not w or not lg or f.stem.startswith("_"):
            continue
        names = [n.strip().lower() for n in fm.get("sites", "").strip("[]").split(",") if n.strip()]
        codes = sorted({sa["site_names"][n] for n in names if n in sa["site_names"]})
        codes = codes or sa["region_default"].get(fm.get("region", ""), [])
        start, end = dt.date.fromisoformat(w.group(1)), dt.date.fromisoformat(w.group(2))
        if codes and start <= end:
            out.append({"id": fm["id"], "region": fm.get("region", ""), "codes": codes, "start": start,
                        "end": end, "logged": dt.date.fromisoformat(lg.group(0))})
    return out


def run_time(name):
    try:
        return dt.datetime.strptime(name[:10], "%Y%m%d%H").replace(tzinfo=UTC)
    except ValueError:
        return None


def wanted(call, plumes, flow, cfg):
    """{archive path: source file} this storm should keep, from what the rolling branches hold now."""
    sa = cfg["storm_archive"]
    first = dt.datetime.combine(call["logged"], dt.time(0), UTC)  # the 00z run of the day it was logged counts
    last = dt.datetime.combine(call["end"] + dt.timedelta(1), dt.time(0), MT)
    onset = dt.datetime.combine(call["start"], dt.time(0), MT)

    def ens_rule(run):
        return first <= run < last and (run.hour == 0 or (run.hour == 12 and run >= onset - dt.timedelta(hours=sa["ens_12z_within_h"])))

    out = {}
    for d in sorted((plumes / "ens").glob("*")) if (plumes / "ens").is_dir() else []:
        run = run_time(d.name)
        if run and ens_rule(run):
            for c in call["codes"]:
                if (d / f"{c}.png").exists():
                    out[f"ens/{d.name}/{c}.png"] = d / f"{c}.png"
    for d in sorted((plumes / "rrfs").glob("*")) if (plumes / "rrfs").is_dir() else []:
        run = run_time(d.name)
        if (run and first <= run < last and run.hour in sa["rrfs_hours"]
                and run >= onset - dt.timedelta(hours=sa["rrfs_within_h"])):
            for c in call["codes"]:
                if (d / f"{c}.png").exists():
                    out[f"rrfs/{d.name}/{c}.png"] = d / f"{c}.png"
    for d in sorted((flow / "runs").glob("*")) if (flow / "runs").is_dir() else []:
        if d.name == "nbm" or not d.is_dir():
            continue  # NBM snapshots are named by fetch time and frozen by the scorer already
        for f in sorted(d.glob("*.json")):
            run = run_time(f.stem)
            if run and first <= run < last and run.hour in sa["flow_hours"]:
                out[f"flow/{d.name}/{f.name}"] = f
    if "CLN" in call["codes"]:
        for sub in ("alta", "lake"):
            for f in sorted((plumes / "text" / sub).glob("*")) if (plumes / "text" / sub).is_dir() else []:
                run = run_time(f.stem)
                if run and ens_rule(run):
                    out[f"text/{sub}/{f.name}"] = f
    return out


def plan(main, plumes, flow, cfg):
    """(per-storm wanted files, the union)."""
    per = {c["id"]: (c, wanted(c, plumes, flow, cfg)) for c in calls(main, cfg)}
    union = {}
    for _, w in per.values():
        union.update(w)
    return per, union


def main():
    mode = sys.argv[1]
    today = dt.datetime.now(UTC).astimezone(MT).date()
    if mode == "branch":
        print(season_branch(today))
        return 0
    main_dir, plumes, flow = (pathlib.Path(x) for x in sys.argv[2:5])
    cfg = json.loads((main_dir / "pipeline" / "plumes.json").read_text())
    per, union = plan(main_dir, plumes, flow, cfg)
    if mode == "plan":
        try:
            have = set(json.loads(pathlib.Path(sys.argv[5]).read_text()).get("files", []))
        except Exception:
            have = set()
        new = sorted(set(union) - have)
        print(f"{len(per)} logged storm(s); {len(new)} new file(s) to keep")
        return 0 if new else 1

    dest = pathlib.Path(sys.argv[5])
    cap = cfg["storm_archive"]["max_mb"] * 1e6
    size = sum(f.stat().st_size for f in dest.rglob("*") if f.is_file() and ".git" not in f.parts)
    copied, full = 0, False
    for rel, src in sorted(union.items()):
        out = dest / rel
        if out.exists():
            continue
        if size + src.stat().st_size > cap:
            full = True
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, out)
        size += src.stat().st_size
        copied += 1
    (dest / "storms").mkdir(parents=True, exist_ok=True)
    sa = cfg["storm_archive"]
    for sid, (c, w) in per.items():
        p = dest / "storms" / f"{sid}.json"
        old = json.loads(p.read_text()).get("files", []) if p.exists() else []
        files = sorted(set(old) | {rel for rel in w if (dest / rel).exists()})  # a manifest never shrinks
        p.write_text(json.dumps({
            "id": sid, "region": c["region"], "codes": c["codes"], "logged": c["logged"].isoformat(),
            "window": [c["start"].isoformat(), c["end"].isoformat()],
            "rule": {"ens": f"00z daily; 12z from {sa['ens_12z_within_h']} h before the window",
                     "rrfs": f"{sa['rrfs_hours']}z from {sa['rrfs_within_h']} h before the window",
                     "flow": f"{sa['flow_hours']}z cycles, all models, all sites"},
            "files": files}, indent=1) + "\n")
    allfiles = sorted(str(f.relative_to(dest)) for f in dest.rglob("*")
                      if f.is_file() and ".git" not in f.parts and f.parts[len(dest.parts)] in ("ens", "rrfs", "flow", "text"))
    (dest / "index.json").write_text(json.dumps({
        "updated": dt.datetime.now(UTC).isoformat(timespec="minutes"), "mb": round(size / 1e6, 1),
        "max_mb": sa["max_mb"], "full": full, "storms": sorted(p.stem for p in (dest / "storms").glob("*.json")),
        "files": allfiles}, indent=1) + "\n")
    (dest / "README.md").write_text(
        "# Storm archive (generated)\n"
        "Plumes and model numbers kept for storms with a logged call (`live/`), copied from the rolling `plumes`\n"
        "and `flow` branches by `pipeline/archive_storms.py` (run in `.github/workflows/plumes.yml` on main).\n"
        "One branch per season; nothing is removed. `storms/<id>.json` lists each storm's files and the rule;\n"
        "`index.json` lists everything. Sources: University of Utah Weather Center (weather.utah.edu) plume\n"
        "images; Open-Meteo ensemble data in `flow/`.\n")
    print(f"{len(per)} logged storm(s); copied {copied} file(s); archive {size / 1e6:.1f} MB"
          + (" (FULL: at max_mb, nothing more is kept)" if full else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
