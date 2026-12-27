"""Pack v2 for its artifact: python3 v2/make/pack.py SITE OUT   (SITE: a checkout of branch `site`; OUT: a new folder outside /tmp)

An artifact holds 512 files and 256 MB, and the maps' frames for five runs are over a thousand. So frames go twenty to a file, as text, and a few lines in front of
the page's scripts hand them out again when maps.js asks for a picture. The newest long run's storm track, which the page opens on, goes eight to a file so
the first ones come quickly. With --newest only the newest long and short run go in, which leaves room for the 3D maps. The live site needs none of this."""
import base64
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
site, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
EACH = 20
SKIP = {"drive.json", "groomed.json", "light.json", "run-status.json", "wind.json"}  # the live app's road page and extras; bands.json and storm.json are for the 3D maps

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
    kept = {first} | {re.sub(r"\D", "", t)[:10] for v in runs["short"].values() for t in v}
    (out / "data" / "runs.json").write_text(json.dumps(runs, separators=(",", ":")))
where = {}
(out / "data" / "pack").mkdir()
for kind in ("track", "total"):
    groups = {}
    for f in sorted((site / "data" / kind).glob("*.webp")):
        groups.setdefault((f.name[:10], "full" in f.name), []).append(f)
    for (run, full), fs in groups.items():
        if kept and run not in kept:
            continue
        each = 8 if (kind, run, full) == ("track", first, True) else EACH
        for i in range(0, len(fs), each):
            name = f"{kind}-{run}{'-full' if full else ''}-{i // each}"
            pack = {f"data/{kind}/{f.name}": base64.b64encode(f.read_bytes()).decode() for f in fs[i : i + each]}
            (out / "data" / "pack" / f"{name}.json").write_text(json.dumps(pack, separators=(",", ":")))
            where |= {u: name for u in pack}
for d in sorted((site / "data" / "runs").iterdir()):
    if kept and d.name not in kept:
        continue
    for name, fs in ((f"run-{d.name}-track", [d / "track.json"]), (f"run-{d.name}", [f for f in sorted(d.iterdir()) if f.name != "track.json"])):
        pack = {f"data/runs/{d.name}/{f.name}": base64.b64encode(f.read_bytes()).decode() for f in fs if f.exists()}
        if pack:
            (out / "data" / "pack" / f"{name}.json").write_text(json.dumps(pack, separators=(",", ":")))
            where |= {u: name for u in pack}
(out / "packs.js").write_text(
    "/* Frames packed twelve to a file for the artifact (make/pack.py). */\n(() => {\n  const WHERE = "
    + json.dumps(where, separators=(",", ":"))
    + """,
    got = {},
    real = window.fetch.bind(window);
  window.fetch = async (u, o) => {
    const p = WHERE[u];
    if (!p) return real(u, o);
    const all = await (got[p] ||= real(`data/pack/${p}.json`).then((r) => r.json()).catch((e) => (delete got[p], Promise.reject(e))));
    return new Response(Uint8Array.from(atob(all[u]), (c) => c.charCodeAt(0)), { headers: { "content-type": u.endsWith(".json") ? "application/json" : "image/webp" } });
  };
})();
"""
)
h = (out / "index.html").read_text()
assert h.count('<script src="bands.js">') == 1
(out / "index.html").write_text(h.replace('<script src="bands.js">', '<script src="packs.js"></script>\n<script src="bands.js">'))
fs = [f for f in out.rglob("*") if f.is_file()]
print(len(fs), "files,", round(sum(f.stat().st_size for f in fs) / 1e6, 1), "MB")
