"""Pack v2 for its artifact: python3 v2/make/pack.py SITE OUT   (SITE: a checkout of branch `site`; OUT: a new folder outside /tmp)

An artifact takes a few hundred files, and the maps' frames for five runs are over a thousand. So frames go twelve to a file, as text, and a few lines
in front of the page's scripts hand them out again when maps.js asks for a picture. The newest long run's storm track stays as plain files, since that is
what the page opens on. The live site needs none of this."""
import base64
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
site, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
EACH = 12
SKIP = {"bands.json", "drive.json", "groomed.json", "light.json", "run-status.json", "storm.json", "wind.json"}  # the live app's 3D maps and road page

out.mkdir(parents=True)
for f in HERE.iterdir():
    if f.suffix in {".js", ".css", ".html", ".json"}:
        shutil.copy(f, out / f.name)
shutil.copytree(site / "assets", out / "assets", ignore=lambda d, n: [x for x in n if re.match(r"go-|drive-|fonts?$", x)])
for f in (HERE / "assets").iterdir():
    shutil.copy(f, out / "assets" / f.name)
(out / "data").mkdir()
for f in (site / "data").glob("*.json"):
    if f.name not in SKIP:
        shutil.copy(f, out / "data" / f.name)
shutil.copytree(site / "data" / "runs", out / "data" / "runs")

first = json.loads((site / "data" / "runs.json").read_text())["track"][0]
first = re.sub(r"\D", "", first)[:10]
where = {}
(out / "data" / "pack").mkdir()
for kind in ("track", "total"):
    (out / "data" / kind).mkdir()
    groups = {}
    for f in sorted((site / "data" / kind).glob("*.webp")):
        if kind == "track" and f.name.startswith(first) and "full" in f.name:
            shutil.copy(f, out / "data" / kind / f.name)
        else:
            groups.setdefault((f.name[:10], "full" in f.name), []).append(f)
    for (run, full), fs in groups.items():
        for i in range(0, len(fs), EACH):
            name = f"{kind}-{run}{'-full' if full else ''}-{i // EACH}"
            pack = {f"data/{kind}/{f.name}": base64.b64encode(f.read_bytes()).decode() for f in fs[i : i + EACH]}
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
    return new Response(Uint8Array.from(atob(all[u]), (c) => c.charCodeAt(0)), { headers: { "content-type": "image/webp" } });
  };
})();
"""
)
h = (out / "index.html").read_text()
assert h.count('<script src="bands.js">') == 1
(out / "index.html").write_text(h.replace('<script src="bands.js">', '<script src="packs.js"></script>\n<script src="bands.js">'))
fs = [f for f in out.rglob("*") if f.is_file()]
print(len(fs), "files,", round(sum(f.stat().st_size for f in fs) / 1e6, 1), "MB")
