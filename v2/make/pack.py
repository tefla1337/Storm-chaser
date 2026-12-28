"""Pack v2 for its artifact: python3 v2/make/pack.py SITE OUT   (SITE: a checkout of branch `site`; OUT: a new folder outside /tmp)

An artifact holds 512 files and 256 MB, and the maps' frames for five runs are over a thousand. So frames go twenty to a file, as text, and a few lines in front of
the page's scripts hand them out again when maps.js asks for a picture. The newest long run's storm track, which the page opens on, goes eight to a file so
the first ones come quickly. With --newest only the newest long and short run go in (and two long ones of total snow, to compare), which leaves room for the 3D maps. The live site needs none of this."""
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
site, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
EACH = 20
SKIP = {"drive.json", "groomed.json", "light.json", "run-status.json", "status.json", "wind.json"}  # the live app's road page and extras; bands.json and storm.json are for the 3D maps

out.mkdir(parents=True)
for f in HERE.iterdir():
    if f.suffix in {".js", ".css", ".html", ".json"}:
        shutil.copy(f, out / f.name)
shutil.copytree(site / "assets", out / "assets", ignore=lambda d, n: [x for x in n if re.match(r"fonts?$", x)])
for f in (HERE / "assets").iterdir():
    shutil.copy(f, out / "assets" / f.name)
(out / "data").mkdir()
for f in (site / "data").glob("*.json"):
    if f.name not in SKIP:
        shutil.copy(f, out / "data" / f.name)

runs = json.loads((site / "data" / "runs.json").read_text())
first = re.sub(r"\D", "", runs["track"][0])[:10]
kept = None
if "--newest" in sys.argv:
    for k in ("flow", "ai", "track", "total", "snow"):
        runs[k] = runs[k][:1]
    runs["short"] = {k: v[:1] for k, v in runs["short"].items()}
    # total snow is the exception: two long runs, or Explore's Compare two runs has nothing to compare, and no short one to make room
    runs["total"] = json.loads((site / "data" / "runs.json").read_text())["total"][:2]
    runs["short"]["total"] = []
    # the newest run of each kind by itself: just after a run lands the track has it hours before the total snow does
    kept = {k: {re.sub(r"\D", "", t)[:10] for t in runs[k] + runs["short"].get(k, [])} for k in ("track", "total")}
    kept["runs"] = kept["track"] | {re.sub(r"\D", "", t)[:10] for k in ("flow", "ai") for t in runs[k]}
    (out / "data" / "runs.json").write_text(json.dumps(runs, separators=(",", ":")))
where = {}
(out / "data" / "pack").mkdir()


def pack(name, fs):
    """One file of many, end to end. Named .wasm only because an artifact won't hand a page a .bin."""
    at = 0
    with (out / "data" / "pack" / f"{name}.wasm").open("wb") as to:
        for f in fs:
            to.write(f.read_bytes())
            where[f.relative_to(site).as_posix()] = [name, at, f.stat().st_size]
            at += f.stat().st_size


for kind in ("track", "total"):
    groups = {}
    for f in sorted((site / "data" / kind).glob("*.webp")):
        groups.setdefault((f.name[:10], "full" in f.name), []).append(f)
    for (run, full), fs in groups.items():
        if kept and run not in kept[kind]:
            continue
        each = 8 if (kind, run, full) == ("track", first, True) else EACH
        for i in range(0, len(fs), each):
            pack(f"{'sum' if kind == 'total' else kind}-{run}{'-full' if full else ''}-{i // each}", fs[i : i + each])
for d in sorted((site / "data" / "runs").iterdir()):
    if kept and d.name not in kept["runs"]:
        if d.name in kept["total"]:
            pack(f"run-{d.name}-total", [d / "total.json"])
        continue
    for name, fs in ((f"run-{d.name}-track", [d / "track.json"] if not kept or d.name in kept["track"] else []), (f"run-{d.name}", [f for f in sorted(d.iterdir()) if f.name != "track.json"])):
        fs = [f for f in fs if f.exists()]
        if fs:
            pack(name, fs)
(out / "packs.js").write_text(
    "/* Frames packed twelve to a file for the artifact (make/pack.py). */\n(() => {\n  const WHERE = "
    + json.dumps(where, separators=(",", ":"))
    + """,
    got = {},
    real = window.fetch.bind(window);
  window.fetch = async (u, o) => {
    if (!WHERE[u]) return real(u, o);
    const [p, at, size] = WHERE[u],
      all = await (got[p] ||= real(`data/pack/${p}.wasm`)
        .then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(Error(`${p}: ${r.status}`))))
        .catch((e) => (delete got[p], Promise.reject(e))));
    return new Response(new Uint8Array(all, at, size), { headers: { "content-type": u.endsWith(".json") ? "application/json" : "image/webp" } });
  };
})();
"""
)
h = (out / "index.html").read_text()
assert h.count('<script src="bands.js">') == 1
(out / "index.html").write_text(h.replace('<script src="bands.js">', '<script src="packs.js"></script>\n<script src="bands.js">'))
fs = [f for f in out.rglob("*") if f.is_file()]
print(len(fs), "files,", round(sum(f.stat().st_size for f in fs) / 1e6, 1), "MB")
