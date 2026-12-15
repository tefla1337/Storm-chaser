#!/usr/bin/env python3
"""Copy the flow lane's reduced run files into a season archive that is never pruned.

Usage: keep_runs.py <flow checkout> <archive checkout>

The `flow` branch keeps `runs/<model>/<stamp>.json` for 7 days (fetch_flow.py, fetch_nbm.py). Nobody else
archives ensemble forecasts for our points (archive probe, Dec 15 2026), so each run that ages out is gone.
This copies every run file into the archive and never deletes one there. A file already archived is
replaced only by a valid, different copy from `flow` (fetch_flow can rewrite a run while it is the newest).
Reads nothing from the network. Exit 1 if `flow` holds no run files (a broken checkout must not publish).
"""
import json, os, shutil, sys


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


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    out = keep(sys.argv[1], sys.argv[2])
    print(json.dumps(out))
    if out["seen"] == 0:
        print("::error::keep_runs: the flow checkout has no run files; nothing published")
        sys.exit(1)
