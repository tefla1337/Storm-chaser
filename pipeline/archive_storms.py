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

Which storms: every live/<id>.md with `storm_window` and `logged` in its frontmatter. Sites: the `sites:`
names mapped to plume codes in pipeline/plumes.json "storm_archive" (the region's default codes if none map).

Which runs (per storm). Three sources, in order of how sure we are the run mattered (ChatGPT review of
PR 7, Dec 14: the cycle rule alone missed the 12z RRFS that moved a call, and four issue-recorded runs):
  cited   runs a log says it read: a line `runs: rrfs/2026121412 STORM SMASS; ens/2026121300 CLN` in the
          live file (pipeline/SCAN.md asks for it with every update that reads a plume). Kept whatever
          the hour and even after the window has passed.
  issued  runs named in a brief's issue record (live/briefs/<date>.inputs.json: the flow cycle per model,
          the Utah ensemble run, the Alta text run), for every brief from the day the call was logged
          until the log is verified (at most 7 days past its window). Any cycle hour.
  cycle   the fallback for a missed brief or an uncited read, from the day the call was logged (its 00z
          run included) through the last day of its window, for its sites:
            ens   Utah Snow Ensemble plume: every 00z run; 12z runs only from 72 h before the window
                  starts (the commit and execute days, when the afternoon look reads them)
            rrfs  RRFS ensemble plume: the 06z and 18z runs (what the morning scan and the 17:17 look
                  usually read), from 60 h before the window starts
            flow  per-model run files (all sites, ~60 kB each): 00z and 12z cycles, same days as ens.
                  These are the member-level numbers, which can be re-analysed by code; images can't.
            text  Alta ensemble numbers and lake-effect text for the same ens runs, when Alta is in the call

Layout of the archive branch (one per season): the files keep their source paths (ens/<run>/<CODE>.png,
rrfs/..., flow/<model>/<cycle>.json, text/...), so two storms that share a run share the file.
storms/<id>.json lists each storm's files, why each is kept, and cited runs that were already gone;
index.json lists every file with a content hash, each storm's membership, and the total size.
Nothing is ever removed or overwritten, and copying stops at max_mb. A flow run stored with sites still
missing is left for a day so the completed file is the one kept; if a kept file later changes upstream,
the original stays and the newer content is saved beside it as <name>.latest<ext>.
"""
import datetime as dt
import hashlib
import json
import pathlib
import re
import shutil
import sys
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
UTC = dt.timezone.utc
KEPT = ("ens", "rrfs", "flow", "text")
OPEN_DAYS_PAST_WINDOW = 7   # an unverified log keeps collecting issue-recorded runs this long
PARTIAL_WAIT_H = 24         # a flow run with sites missing is left this long for the fetcher to complete


def season_branch(day):
    y = day.year if day.month >= 7 else day.year - 1
    return f"storms-{y}-{str(y + 1)[2:]}"


def sha(path):
    return hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()[:16]


def latest_name(rel):
    p = pathlib.PurePosixPath(rel)
    return (p.parent / f"{p.stem}.latest{p.suffix}").as_posix()


def frontmatter(text):
    if not text.startswith("---"):
        return {}
    out = {}
    for line in text.split("---")[1].splitlines():
        m = re.match(r"^(\w+):\s*(.*?)\s*(?:#.*)?$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def cited_runs(text):
    """Runs a log says it read: lines like `runs: rrfs/2026121412 STORM SMASS; ens/2026121300 CLN`.
    -> [(product, run, [codes])]; no codes = the call's own sites."""
    out = []
    for line in re.findall(r"(?im)^[\s>*-]*runs:\s*(.+)$", text):
        for part in line.split(";"):
            m = re.match(r"\s*(ens|rrfs)/(\d{10})\b([A-Za-z0-9 ,]*)", part.strip())
            if m:
                out.append((m.group(1), m.group(2), re.findall(r"[A-Z][A-Z0-9]{2,5}", m.group(3))))
    return out


def calls(main, cfg):
    """Logged storms: id, plume codes, window (MT dates), the day the call was logged, cited runs."""
    sa = cfg["storm_archive"]
    out = []
    for f in sorted((main / "live").glob("*.md")):
        text = f.read_text()
        fm = frontmatter(text)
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
                        "end": end, "logged": dt.date.fromisoformat(lg.group(0)),
                        "verified": fm.get("verified", "").lower().startswith("yes"), "cited": cited_runs(text)})
    return out


def issue_records(main):
    out = {}
    for f in sorted((main / "live" / "briefs").glob("*.inputs.json")):
        try:
            out[dt.date.fromisoformat(f.name[:10])] = json.loads(f.read_text())
        except Exception:
            continue
    return out


def run_time(name):
    try:
        return dt.datetime.strptime(name[:10], "%Y%m%d%H").replace(tzinfo=UTC)
    except ValueError:
        return None


def partial(path):
    """A flow run stored with sites still missing (fetch_flow retries those on later checks)."""
    try:
        return bool(json.loads(path.read_text()).get("missing"))
    except Exception:
        return False


def wanted(call, plumes, flow, cfg, records=None, now=None):
    """({archive path: (source file, why)}, cited runs already gone, flow runs left to complete)."""
    sa = cfg["storm_archive"]
    now = now or dt.datetime.now(UTC)
    first = dt.datetime.combine(call["logged"], dt.time(0), UTC)  # the 00z run of the day it was logged counts
    last = dt.datetime.combine(call["end"] + dt.timedelta(1), dt.time(0), MT)
    onset = dt.datetime.combine(call["start"], dt.time(0), MT)
    out, gone, waiting = {}, [], []

    def add(rel, src, why):
        if not src.exists():
            return False
        if rel.startswith("flow/") and partial(src) and now - (run_time(src.stem) or now) < dt.timedelta(hours=PARTIAL_WAIT_H):
            waiting.append(rel)
            return True
        out.setdefault(rel, (src, why))
        return True

    # cited: exactly what a log says it read, whatever the hour or the window
    for product, rc, codes in call["cited"]:
        for c in codes or call["codes"]:
            if not add(f"{product}/{rc}/{c}.png", plumes / product / rc / f"{c}.png", "cited"):
                gone.append(f"{product}/{rc}/{c}.png")
    # issued: what each brief's issue record names, while the log is open
    open_until = call["end"] if call["verified"] else call["end"] + dt.timedelta(OPEN_DAYS_PAST_WINDOW)
    for day, rec in sorted((records or {}).items()):
        if not call["logged"] <= day <= open_until:
            continue
        for model, cycle in (((rec.get("flow") or {}).get("runs")) or {}).items():
            add(f"flow/{model}/{cycle}.json", flow / "runs" / model / f"{cycle}.json", "issued")
        pl = rec.get("plumes") or {}
        if pl.get("ens_run"):
            for c in call["codes"]:
                add(f"ens/{pl['ens_run']}/{c}.png", plumes / "ens" / pl["ens_run"] / f"{c}.png", "issued")
        if pl.get("alta_run") and "CLN" in call["codes"]:
            for f in sorted((plumes / "text" / "alta").glob(f"{pl['alta_run']}.*")) if (plumes / "text" / "alta").is_dir() else []:
                add(f"text/alta/{f.name}", f, "issued")

    # cycle: the fallback rule
    def ens_rule(run):
        return first <= run < last and (run.hour == 0 or (run.hour == 12 and run >= onset - dt.timedelta(hours=sa["ens_12z_within_h"])))

    for d in sorted((plumes / "ens").glob("*")) if (plumes / "ens").is_dir() else []:
        run = run_time(d.name)
        if run and ens_rule(run):
            for c in call["codes"]:
                add(f"ens/{d.name}/{c}.png", d / f"{c}.png", "cycle")
    for d in sorted((plumes / "rrfs").glob("*")) if (plumes / "rrfs").is_dir() else []:
        run = run_time(d.name)
        if (run and first <= run < last and run.hour in sa["rrfs_hours"]
                and run >= onset - dt.timedelta(hours=sa["rrfs_within_h"])):
            for c in call["codes"]:
                add(f"rrfs/{d.name}/{c}.png", d / f"{c}.png", "cycle")
    for d in sorted((flow / "runs").glob("*")) if (flow / "runs").is_dir() else []:
        if d.name == "nbm" or not d.is_dir():
            continue  # NBM snapshots are named by fetch time and frozen by the scorer already
        for f in sorted(d.glob("*.json")):
            run = run_time(f.stem)
            if run and first <= run < last and run.hour in sa["flow_hours"]:
                add(f"flow/{d.name}/{f.name}", f, "cycle")
    if "CLN" in call["codes"]:
        for sub in ("alta", "lake"):
            for f in sorted((plumes / "text" / sub).glob("*")) if (plumes / "text" / sub).is_dir() else []:
                run = run_time(f.stem)
                if run and ens_rule(run):
                    add(f"text/{sub}/{f.name}", f, "cycle")
    return out, sorted(set(gone)), sorted(set(waiting))


def meta_of(c):
    return {"region": c["region"], "codes": c["codes"], "logged": c["logged"].isoformat(),
            "window": [c["start"].isoformat(), c["end"].isoformat()]}


def plan(main, plumes, flow, cfg, now=None):
    """{storm id: (call, wanted, gone, waiting)}"""
    records = issue_records(main)
    return {c["id"]: (c, *wanted(c, plumes, flow, cfg, records, now)) for c in calls(main, cfg)}


def needs_work(per, index):
    """Why a copy pass is needed, judged against the archive's index alone ([] = nothing to do)."""
    files, storms, why = index.get("files") or {}, index.get("storms") or {}, []
    if isinstance(files, list):  # an index from before hashes: treat as unknown content
        files = {f: None for f in files}
    for sid, (c, w, gone, waiting) in per.items():
        entry = storms.get(sid)
        if entry is None:
            why.append(f"{sid}: no manifest")
            continue
        if (entry.get("meta") != meta_of(c) or sorted(entry.get("cited_missing", [])) != gone
                or sorted(entry.get("waiting_for_complete_run", [])) != waiting):
            why.append(f"{sid}: details changed")
        have = set(entry.get("files", []))
        for rel, (src, _) in w.items():
            if rel in files and rel not in have:
                why.append(f"{sid}: {rel} kept for another storm, not listed here")
            elif rel not in files and not index.get("full"):
                why.append(f"new {rel}")
            elif rel in files and files[rel] != sha(src) and files.get(latest_name(rel)) != sha(src) and not index.get("full"):
                why.append(f"changed upstream {rel}")
    return sorted(set(why))


def main():
    mode = sys.argv[1]
    now = dt.datetime.now(UTC)
    if mode == "branch":
        print(season_branch(now.astimezone(MT).date()))
        return 0
    main_dir, plumes, flow = (pathlib.Path(x) for x in sys.argv[2:5])
    cfg = json.loads((main_dir / "pipeline" / "plumes.json").read_text())
    per = plan(main_dir, plumes, flow, cfg, now)
    if mode == "plan":
        try:
            index = json.loads(pathlib.Path(sys.argv[5]).read_text())
        except Exception:
            index = {}
        why = needs_work(per, index)
        print(f"{len(per)} logged storm(s); {len(why)} thing(s) to do" + ("".join(f"\n  {x}" for x in why[:20])))
        return 0 if why else 1

    dest = pathlib.Path(sys.argv[5])
    sa = cfg["storm_archive"]
    cap = sa["max_mb"] * 1e6

    def kept_files():
        return sorted(f for f in dest.rglob("*") if f.is_file() and f.relative_to(dest).parts[0] in KEPT)

    size = sum(f.stat().st_size for f in kept_files())
    copied, full = 0, False
    union = {}
    for _, w, _, _ in per.values():
        union.update(w)
    for rel, (src, _) in sorted(union.items()):
        out = dest / rel
        if out.exists():
            if sha(out) == sha(src):
                continue
            out = dest / latest_name(rel)  # never overwrite: the newer content goes beside the original
            if out.exists() and sha(out) == sha(src):
                continue
        if size + src.stat().st_size > cap:
            full = True
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, out)
        size += src.stat().st_size
        copied += 1
    (dest / "storms").mkdir(parents=True, exist_ok=True)
    old_index = {}
    if (dest / "index.json").exists():
        old_index = json.loads((dest / "index.json").read_text())
    storms = dict(old_index.get("storms") or {})
    for sid, (c, w, gone, waiting) in per.items():
        old = storms.get(sid, {})
        why = dict(old.get("why", {}))
        for rel, (_, reason) in w.items():
            for r in (rel, latest_name(rel)):
                if (dest / r).exists():
                    why.setdefault(r, reason)  # a manifest never shrinks, and the first reason stands
        storms[sid] = {"meta": meta_of(c), "files": sorted(why), "why": dict(sorted(why.items())),
                       "cited_missing": gone, "waiting_for_complete_run": waiting}
        text = json.dumps({"id": sid, **storms[sid], "rule": {
            "cited": "runs named on a `runs:` line in the live file", "issued": "runs named in a brief's issue record",
            "cycle": {"ens": f"00z daily; 12z from {sa['ens_12z_within_h']} h before the window",
                      "rrfs": f"{sa['rrfs_hours']}z from {sa['rrfs_within_h']} h before the window",
                      "flow": f"{sa['flow_hours']}z cycles, all models, all sites"}}}, indent=1) + "\n"
        p = dest / "storms" / f"{sid}.json"
        if not p.exists() or p.read_text() != text:
            p.write_text(text)
    index = {"mb": round(size / 1e6, 1), "max_mb": sa["max_mb"], "full": full,
             "files": {f.relative_to(dest).as_posix(): sha(f) for f in kept_files()}, "storms": storms}
    if {k: v for k, v in old_index.items() if k != "updated"} != index:  # an unchanged pass writes nothing
        (dest / "index.json").write_text(json.dumps({"updated": now.isoformat(timespec="minutes"), **index}, indent=1) + "\n")
    readme = (
        "# Storm archive (generated)\n"
        "Plumes and model numbers kept for storms with a logged call (`live/`), copied from the rolling `plumes`\n"
        "and `flow` branches by `pipeline/archive_storms.py` (run in `.github/workflows/plumes.yml` on main).\n"
        "One branch per season; nothing is removed or overwritten. `storms/<id>.json` lists each storm's files and\n"
        "why each is kept; `index.json` lists everything. Sources: University of Utah Weather Center\n"
        "(weather.utah.edu) plume images; Open-Meteo ensemble data in `flow/`.\n")
    if not (dest / "README.md").exists() or (dest / "README.md").read_text() != readme:
        (dest / "README.md").write_text(readme)
    print(f"{len(per)} logged storm(s); copied {copied} file(s); archive {size / 1e6:.1f} MB"
          + (" (FULL: at max_mb, nothing more is kept)" if full else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
