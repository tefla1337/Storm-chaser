#!/usr/bin/env python3
"""Copy the flow lane's reduced run files into a season archive that is never pruned.

Usage: keep_runs.py <flow checkout> <archive checkout> [<plumes checkout>]
       keep_runs.py --snow15 <radar.json> <archive checkout>

The `flow` branch keeps `runs/<model>/<stamp>.json` for 7 days (fetch_flow.py, fetch_nbm.py). Nobody else
archives ensemble forecasts for our points (archive probe, Dec 15 2026), so each run that ages out is gone.
This copies every run file into the archive and never deletes one there. A file already archived is
replaced only by a valid, different copy from `flow` (fetch_flow can rewrite a run while it is the newest).
Reads nothing from the network. Exit 1 if `flow` holds no run files (a broken checkout must not publish).

Utah Snow Ensemble text (Dec 17 2026; Aybars: score the plumes, Alta first). With a third argument, a checkout
of `plumes` holding `text/alta/<YYYYMMDDHH>.json` (fetch_utah_text.py; kept 7 days there), every run file is
also copied to `utah/alta/<YYYYMMDDHH>.json` here and never deleted. APPEND-ONLY: the first valid copy of a run
is the one kept; a later copy that differs is not written, only counted ("differs") and printed, so a score
built on a run can never change under it. Valid = JSON whose "run" is the file name and whose six tables
(fetch_utah_text.TABLES) each carry Min..Max rows as long as their times. A missing or empty plumes checkout
copies nothing and fails nothing (the flow copy above is unaffected). score_forecasts.py reads these files
("Utah Snow Ensemble rows" in its header).

Utah Snow Ensemble pictures (Dec 18 2026; Aybars: read the family means from the plume images, Alta first, then
the seven sites of utah_fam_read.SITES). With the same third argument, every `ens/<YYYYMMDDHH>/<CODE>.png` on plumes
(kept 7 days there) for those sites is also kept here as `utah/<name>-png/<YYYYMMDDHH>.png` (name: utah_fam_read.SITES),
shrunk to a 64-colour palette at full size (rrfs_save.shrink_png, as the RRFS pictures), append-only (a run already
kept is never rewritten; a picture that does not open is counted "unreadable" and not kept). Measured on the 70
pictures on hand (Dec 12-18 2026): 0.17-0.20 MB a picture by site, 0.18 MB on average; 7 sites x 2 runs a day:
~2.6 MB a day, ~390 MB over a 150-day season. A record for eyes: the family means are read from the original on plumes by
utah_fam_read.py (its header says why), into utah/<name>-fam/.

Snow for the next 15 days (Dec 24 2026; Aybars, on the ensemble runs behind the app's chart: "shouldnt we save those?"). --snow15 copies every run in
the app's `data/radar.json` (branch `site`; app_radar.py, which holds the last five) to `snow15/<model>/<YYYYMMDDHH>.json` here: every member's running
snow total at Alta and Jackson every 6 h to hour 360, in tenths of an inch, `water`, the average member's, in hundredths, `raised`, what the model's water was multiplied by, and `trim`, what its snow was (none before Dec 25 2026: 1), and `bend`, by temperature in its first hours, where `trim` doesn't apply (temperatures, factors, hours, level: app_radar.BEND and NEAR; a file without it had none), and `crest`, the average member's temperature 400 m above the stake for each 6 h, in tenths of a degree C (app_radar.mild; none in runs read before it was added, late Dec 2026). The European
deterministic run too, one line a place, to a whole inch. Append-only: the first copy of a run stays.
A run the page shows from our own early read (`early` in radar.json: app_radar.py, EARLY) is left out: Open-Meteo's copy of it comes about three hours later and is the one kept. If that copy is never read, the run is missing here.
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEXT_SITES = ("alta",)   # text/<site>/ on plumes: fetch_utah_text.py writes Alta only (no other site has a text page)
TEXT_TABLES = ("water_total", "snow_total", "water_6h", "snow_6h", "slr", "wetbulb_ft")   # = fetch_utah_text.TABLES
TEXT_ROWS = ("Min", "P10", "P25", "P50", "P75", "P90", "Max")                             # = fetch_utah_text.ROWS


def keep(flow_dir, archive_dir):
    src_root = os.path.join(flow_dir, "runs")
    added = replaced = bad = seen = 0
    for model in sorted(os.listdir(src_root)) if os.path.isdir(src_root) else []:
        mdir = os.path.join(src_root, model)
        if not os.path.isdir(mdir):
            continue
        for name in sorted(os.listdir(mdir)):
            if not name.endswith(".json"):
                continue
            seen += 1
            src = os.path.join(mdir, name)
            try:
                with open(src, "rb") as fh:
                    raw = fh.read()
                json.loads(raw)
            except (OSError, ValueError):
                bad += 1  # never let an unreadable or truncated file replace a good one
                continue
            dst_dir = os.path.join(archive_dir, "runs", model)
            dst = os.path.join(dst_dir, name)
            if os.path.exists(dst):
                with open(dst, "rb") as fh:
                    if fh.read() == raw:
                        continue
                replaced += 1
            else:
                added += 1
            os.makedirs(dst_dir, exist_ok=True)
            shutil.copyfile(src, dst)
    return {"seen": seen, "added": added, "replaced": replaced, "unreadable": bad}


def text_run_ok(name, raw):
    """True if raw is a whole parsed Utah text run named name (YYYYMMDDHH.json)."""
    try:
        j = json.loads(raw)
        if not name.endswith(".json") or j.get("run") != name[:-5] or len(j["run"]) != 10 or not j["run"].isdigit():
            return False
        for t in TEXT_TABLES:
            times, rows = j["tables"][t]["times"], j["tables"][t]["rows"]
            if not times or tuple(rows) != TEXT_ROWS or any(len(rows[k]) != len(times) for k in TEXT_ROWS):
                return False
        return True
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def keep_text(plumes_dir, archive_dir):
    """Copy plumes text/<site>/*.json to utah/<site>/ (append-only: the first valid copy is kept)."""
    added = same = differs = bad = seen = 0
    for site in TEXT_SITES:
        src_dir = os.path.join(plumes_dir, "text", site)
        for name in sorted(os.listdir(src_dir)) if os.path.isdir(src_dir) else []:
            if not name.endswith(".json"):
                continue
            seen += 1
            with open(os.path.join(src_dir, name), "rb") as fh:
                raw = fh.read()
            if not text_run_ok(name, raw):
                bad += 1
                continue
            dst = os.path.join(archive_dir, "utah", site, name)
            if os.path.exists(dst):
                with open(dst, "rb") as fh:
                    old = fh.read()
                if old == raw:
                    same += 1
                elif text_run_ok(name, old):
                    differs += 1
                    print(f"keep_text: {site}/{name} on plumes differs from the kept copy; the kept copy stays")
                else:
                    differs += 1   # a kept file that is not valid is never overwritten either: it is reported
                    print(f"::warning::keep_text: kept {site}/{name} is not a valid run; left as it is")
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as fh:
                fh.write(raw)
            added += 1
    return {"seen": seen, "added": added, "same": same, "differs": differs, "unreadable": bad}


def keep_png(plumes_dir, archive_dir):
    """Copy plumes ens/<run>/<CODE>.png to utah/<name>-png/<run>.png for utah_fam_read.SITES, shrunk; append-only."""
    from rrfs_save import shrink_png
    from utah_fam_read import SITES
    import pathlib
    added = kept = bad = seen = 0
    src = pathlib.Path(plumes_dir) / "ens"
    pics = [(p, name) for code, name in SITES.items() for p in (sorted(src.glob(f"*/{code}.png")) if src.is_dir() else [])]
    for p, name in pics:
        run = p.parent.name
        if len(run) != 10 or not run.isdigit():
            continue
        seen += 1
        dst = pathlib.Path(archive_dir) / "utah" / f"{name}-png" / f"{run}.png"
        if dst.exists():
            kept += 1
            continue
        try:
            shrink_png(p, dst)
        except Exception as e:   # empty, truncated or not a picture: not kept, the next run tries again
            if dst.exists():
                dst.unlink()
            print(f"keep_png: {name} {run} not kept: {type(e).__name__}")
            bad += 1
            continue
        added += 1
    return {"seen": seen, "added": added, "kept": kept, "unreadable": bad}


def keep_snow15(radar, archive_dir):
    """Every run in the app's radar.json -> snow15/<model>/<YYYYMMDDHH>.json, once; the number of new ones."""
    with open(radar, encoding="utf-8") as fh:
        j = json.load(fh)
    runs = [(m, run, sums) for m, held in j["runs"].items() for run, sums in held.items() if (m, run) != ("European", j.get("early"))]
    if j.get("single"):
        runs.append(("European deterministic", j["single"]["run"], {c: [[10 * x for x in v]] for c, v in j["single"]["sum"].items()}))
    added = 0
    for model, run, sums in runs:
        stamp = "".join(ch for ch in run if ch.isdigit())[:10]
        dst = os.path.join(archive_dir, "snow15", model.lower().replace(" ", "-"), f"{stamp}.json")
        if os.path.exists(dst):
            continue
        text = json.dumps({"run": run, "model": model, "raised": {c: j["raised"][c][model] for c in sums}} | ({"trim": {c: j["trim"][c] for c in sums}} if "trim" in j else {}) | ({"bend": {c: j["bend"][c] for c in sums if c in j["bend"]}} if "bend" in j else {}) | {"every_h": 6, "sum": sums} | ({"water": j["water"][model][run]} if model in j["water"] else {}) | ({"crest": j["crest"][model][run]} if run in j.get("crest", {}).get(model, {}) else {}), separators=(",", ":"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "w", encoding="utf-8") as fh:
            fh.write(text)
        added += 1
    return added


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--snow15":
        print(json.dumps({"snow15": keep_snow15(*sys.argv[2:])}))
        sys.exit()
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    out = keep(sys.argv[1], sys.argv[2])
    print(json.dumps(out))
    if len(sys.argv) == 4:
        print(json.dumps({"utah_text": keep_text(sys.argv[3], sys.argv[2])}))
        print(json.dumps({"utah_png": keep_png(sys.argv[3], sys.argv[2])}))
    if out["seen"] == 0:
        print("::error::keep_runs: the flow checkout has no run files; nothing published")
        sys.exit(1)
