#!/usr/bin/env python3
"""Lays the new app (v2/) into a built site, beside today's:   python3 pipeline/app_v2.py SITE_DIR [--front] [--plans DIR] [--scores scored_snow.csv]

SITE_DIR is the folder app.yml builds: app/'s pages, data/ and, when they could be copied, maps/. Run it last, when all of that is in. The two apps share data/, assets/ and maps/;
v2's own scripts and styles go in under names that start with "v2-", so neither can overwrite the other's.
  without --front  today's app stays the page people open, and v2 is at v2.html, on live data
  --front          v2 is the page people open, today's app is at old.html, and v2.html leads to the first. Taking the word out again is the whole way back
Writes, and app.yml publishes:
  v2-*, season.json, alta.json, skiday.json, assets/*   the pages, and the small files they read
  data/hours/       the newest storm track by the hour: head.json is data/track.json without its lines, then one file an hour with that hour's pressure and thickness. The whole
                    file is a megabyte on a phone and the page opens on one hour of it. The run before stays too, for a page that is still open on it
  data/storm-v2.json  storm.json with the light of the days table (v2/make/readings.py), for v2's map only: today's maps keep the file as it is
  sw.js             with --front: what opens the app with no signal, with the list of what each file of assets/ holds filled in (known())
  maps/stage.html   the 3D map without its menus, made from the maps' own page (v2/make/stage.py). maps/ comes fresh every hour, so the last one that could be made is kept in
                    data/ for the hour in which a change to the maps' page breaks stage.py
  data/plans/       each mountain's plan for the ski day and its picture, as DIR has them: branch `plans`, kept fresh by app_plans.yml (v2/make/plans.sh). Without DIR, the last ones
Only the pages must work. If another part fails, that part keeps what it had, the page says nothing wrong, and the script ends with 1 so the job goes red."""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
V2 = ROOT / "v2"
KEPT = 2                                    # storm track runs in data/hours/: the newest, and the one a page opened before it came still asks for
PAGES = (".js", ".css")
NO_WORKER = """<script>/* Beside the app, not in its place (pipeline/app_v2.py): this page must not save itself as the copy that opens with no signal */
Object.defineProperty(navigator, "serviceWorker", { value: undefined });</script>"""
MOVED = """<!DOCTYPE html><meta charset="utf-8"><title>Storm Chaser</title><script>location.replace("./" + location.hash)</script><p><a href="./">Storm Chaser is here now</a></p>
"""                                         # v2.html once v2 is in front: links and tabs from its trial still open it, at the same page
BACK = """<a href="./" style="flex:none;color:#fff;font-weight:600;white-space:nowrap">New app</a>
    """                                     # in old.html's bar, before its "asks" link
LINES = ("p", "c", "t")                     # what an hour of track.json holds besides its picture's name: pressure, highs and lows, thickness


def hours(site):
    """data/track.json by the hour. A run that was partial and is now whole has other picture names, and so other files. Without head.json the page takes the whole track.json, so a
    failure here can't leave it on an older run."""
    to = site / "data" / "hours"
    to.mkdir(exist_ok=True)
    (to / "head.json").unlink(missing_ok=True)
    g = json.loads((site / "data" / "track.json").read_text(encoding="utf-8"))
    for f in g["frames"]:
        f["at"] = f"hours/{pathlib.Path(f['img']).stem}.json"
        lines = {k: f.pop(k) for k in LINES if k in f}
        (site / "data" / f["at"]).write_text(json.dumps(lines, separators=(",", ":")), encoding="utf-8")
    (to / "head.json").write_text(json.dumps(g, separators=(",", ":")), encoding="utf-8")
    keep = sorted({f.name[:10] for f in to.glob("[0-9]*.json")})[-KEPT:]
    for f in to.glob("[0-9]*.json"):
        if f.name[:10] not in keep:
            f.unlink()


def stage(site):
    """maps/stage.html, reading its own copy of storm.json."""
    maps, data = site / "maps", site / "data"
    if not maps.exists():
        return
    if (data / "stage.html").exists():
        shutil.copy(data / "stage.html", maps / "stage.html")
    sys.path.insert(0, str(V2 / "make"))
    import readings
    shutil.copy(data / "storm.json", data / "storm-v2.json")                 # so a table the light can't be read from costs the light, not the hour's forecast
    readings.light(data, data / "storm-v2.json")
    new = maps / "stage-new.html"
    try:
        r = subprocess.run([sys.executable, V2 / "make" / "stage.py", maps, new], capture_output=True, text=True)
        if r.returncode:
            raise ValueError(r.stderr.strip()[-250:])
        h = new.read_text(encoding="utf-8")
        if "../data/storm.json" not in h:
            raise ValueError("the maps' page reads its forecast from another file now")
    finally:
        new.unlink(missing_ok=True)
    for f in (maps / "stage.html", data / "stage.html"):
        f.write_text(h.replace("../data/storm.json", "../data/storm-v2.json"), encoding="utf-8")


def season(site, scores):
    r = subprocess.run([sys.executable, V2 / "make" / "season.py", *([scores] if scores else [])], cwd=ROOT, check=True, capture_output=True, text=True)
    json.loads(r.stdout)
    (site / "data" / "season.json").write_text(r.stdout, encoding="utf-8")


def plans(site, new):
    """data/plans/ as the `plans` branch has it now."""
    json.loads((new / "skiday.json").read_text(encoding="utf-8"))
    to = site / "data" / "plans"
    to.mkdir(exist_ok=True)
    for f in [new / "skiday.json", *new.glob("day-*.webp")]:
        shutil.copy(f, to / f.name)


def known(site, page):
    """sw.js with what every file of assets/ holds, so a phone downloads one again only when it has changed; the page that goes with it. The day's plans change every two hours: left out."""
    art = {f.relative_to(site).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()[:16]
           for f in sorted((site / "assets").rglob("*")) if f.is_file() and not f.name.startswith("day-")}
    of = hashlib.sha256(json.dumps(art).encode()).hexdigest()[:16]
    sw = (V2 / "sw.js").read_text(encoding="utf-8")
    for was, now in (("ART = {},", f"ART = {json.dumps(art, separators=(',', ':'))},"), ('ART_OF = "",', f'ART_OF = "{of}",')):
        if sw.count(was) != 1:
            raise ValueError(f"v2/sw.js has no single {was!r} to fill in")
        sw = sw.replace(was, now)
    (site / "sw.js").write_text(sw, encoding="utf-8")
    return page.replace("<head>", f'<head>\n<meta name="art" content="{of}">', 1)


def lay(site, front):
    """The pages. Whatever data/ holds of the season and the plans goes over the copies that came with v2."""
    shutil.copytree(V2 / "assets", site / "assets", dirs_exist_ok=True)
    for f in V2.iterdir():
        if f.suffix in PAGES and f.name != "sw.js":
            shutil.copy(f, site / f"v2-{f.name}")
    for f in (V2 / "alta.json", V2 / "season.json", V2 / "skiday.json", site / "data" / "season.json", site / "data" / "plans" / "skiday.json"):
        if f.exists():
            shutil.copy(f, site / f.name)
    for f in (site / "data" / "plans").glob("*.webp"):
        shutil.copy(f, site / "assets" / f.name)
    page, n = re.subn(r'(href|src)="([\w.]+\.(?:css|js))"', r'\1="v2-\2"', (V2 / "index.html").read_text(encoding="utf-8"))
    if not n:
        raise ValueError("no script or style found in v2/index.html")
    if front:
        old = (site / "index.html").read_text(encoding="utf-8")
        if "v2-" in old:
            raise ValueError("this site already opens on v2: copy app/ in again first")
        (site / "old.html").write_text(old.replace("<head>", "<head>\n" + NO_WORKER, 1).replace('<a id="asks"', BACK + '<a id="asks"', 1), encoding="utf-8")
        page = known(site, page)
    (site / ("index.html" if front else "v2.html")).write_text(page, encoding="utf-8")
    if front:
        (site / "v2.html").write_text(MOVED, encoding="utf-8")


def main(site, front=False, new=None, scores=None):
    bad = []
    for name, f in (("the storm track by the hour", lambda: hours(site)), ("the 3D map's page", lambda: stage(site)), ("the season so far", lambda: season(site, scores)),
                    ("the ski day plans", lambda: new and plans(site, new))):
        try:
            f()
        except Exception as e:                  # noqa: BLE001  one part must not hold back a forecast
            print(f"::error::v2: {name}: {str(e)[:300]}")
            bad.append(name)
    lay(site, front)
    return bad


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("site", type=pathlib.Path)
    a.add_argument("--front", action="store_true")
    a.add_argument("--plans", type=pathlib.Path)
    a.add_argument("--scores", type=pathlib.Path)
    a = a.parse_args()
    sys.exit(1 if main(a.site.resolve(), a.front, a.plans and a.plans.resolve(), a.scores and a.scores.resolve()) else 0)
