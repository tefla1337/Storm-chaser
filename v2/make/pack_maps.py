"""Put the live map into v2's artifact: python3 v2/make/pack_maps.py MAPS OUT/maps   (MAPS: folder `maps/` of branch `storm-maps`, with stage.html made by stage.py)

The maps are 3,000 files and 550 MB; an artifact holds 512 files and 256 MB, so MAPS OUT/maps BUDGET (MB for the maps; else what the rest of the copy leaves, 238 at most) is met like this. A mountain's own files go into
one, two squares of its close-up ground (and of the lighter 3D rock) into another, the heights and trees squeezed, and a few lines at the top of stage.html hand them out.
Packed files are named .wasm only because an artifact won't hand a page a .bin. Left out: the other snow depths, five of the eight hours of light (the nearest hour kept stands in),
and, farthest from any named jump, cliff or chute first, the full 3D rock of as many squares as it takes: the phones' lighter copy of the same rock (90% of it within 5 inches) stands
in there. The live site needs none of this."""
import json
import math
import pathlib
import re
import shutil
import sys
import zlib

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
LEFT = 268_435_456 - 2e6 - sum(f.stat().st_size for f in out.parent.rglob("*") if f.is_file())  # what the rest of the copy leaves of the artifact's limit
BUDGET = float(sys.argv[3]) * 1e6 if len(sys.argv) > 3 else min(238e6, LEFT)
out.mkdir(parents=True)
BASE = ("h.bin", "tr.bin", "snow.jpg", "wind.png", "flow.png", "soft.png", "sun.png", "woods.png", "tiles.json", "fine.json", "tint.webp", "lit-cloud.webp")
LIT = ("lit-10.webp", "lit-12.webp", "lit-15.webp")
SQUARE = 768  # meters


def pack(to, fs):
    """One file of many: the length of the list, the list of names and sizes (and 1 where squeezed), then the files."""
    names, parts = [], []
    for f in fs:
        b = f.read_bytes()
        z = zlib.compress(b, 9) if f.suffix == ".bin" else b
        if len(z) < 0.9 * len(b):
            names.append([f.name, len(z), 1])
            parts.append(z)
        else:
            names.append([f.name, len(b)])
            parts.append(b)
    head = json.dumps(names, separators=(",", ":")).encode()
    (out / to).write_bytes(len(head).to_bytes(4, "little") + head + b"".join(parts))


data, spots, rock = (json.loads((src / f).read_text()) for f in ("data.json", "local.json", "cliffs.json"))
full = []  # (how far from a named spot, file) of every square's full rock
for m in data:
    pack(f"{m}-base.wasm", [f for k in BASE if (f := src / f"{m}-{k}").exists()])
    for k in LIT:
        shutil.copy(src / f"{m}-{k}", out / f"{m}-{k}")
    pairs = {}
    for f in src.glob(f"{m}-t[0-9]*"):
        a, b, k = re.fullmatch(rf"({m}-t\d+)_(\d+)-(.+)", f.name).groups()
        if k == "cliff.bin":
            x, y = ((int(v) + 0.5) * SQUARE for v in (a.split("-t")[1], b))
            full.append((min((math.hypot(s["x"] - x, s["y"] - y) for s in spots.get(m, [])), default=9e9), f))
        elif k == "rock3.bin":
            pairs.setdefault(f"{a}_{int(b) // 2 * 2}-r", []).append(f)
        elif not k.startswith("photo") and (not k.startswith("lit") or k in (*LIT, "lit-cloud.webp")):
            pairs.setdefault(f"{a}_{int(b) // 2 * 2}", []).append(f)
    for t, fs in pairs.items():
        pack(f"{t}.wasm", sorted(fs))
for f in ("data.json", "status.json", "local.json", "cliffs.json", "three.min.js"):
    shutil.copy(src / f, out / f)
for f in (*src.glob("*-bld.json"), *src.glob("barlow*"), *src.glob("trees*"), *src.glob("grain-*")):
    shutil.copy(f, out / f.name)
left = BUDGET - sum(f.stat().st_size for f in out.iterdir())
lite = []  # squares where a computer gets the lighter rock too
for _, f in sorted(full):
    n = f.stat().st_size
    if n > left:
        lite.append(f.name.replace("-cliff.bin", ""))
        continue
    left -= n
    shutil.copy(f, out / f.name.replace(".bin", ".wasm"))
(out / "depths.json").write_text("{}")
h = (src / "stage.html").read_text(encoding="utf-8")
was = "DP[S.m]?x.replace("
assert h.count(was) == 1, "the map's page names its light another way now"
h = h.replace(was, "1?x.replace(")
SHIM = """<script>/* Many files packed into one for the artifact (make/pack_maps.py) */
{const got={},real=fetch.bind(window),T=/^(.*-t\\d+_)(\\d+)-(?!cliff)(.+)$/,B=/^([a-z]+)-(BASE_)$/,NEAR={8:10,9:10,11:12,13:12,14:15},LITE=new Set(LITE_),
near=u=>typeof u=='string'?u.replace(/-lit-(\\d+)\\.webp$/,(a,h)=>`-lit-${NEAR[h]||h}.webp`).replace(/^(.*)-cliff\\.bin$/,(a,k)=>LITE.has(k)?k+'-rock3.bin':k+'-cliff.wasm'):u,
at=u=>{if(typeof u!='string')return;let q=T.exec(u);if(q)return q[1]+(q[2]&~1)+(q[3]=='rock3.bin'?'-r':'')+'.wasm';q=B.exec(u);return q&&q[1]+'-base.wasm'},
part=async u=>{const t=at(u),b=await(got[t]||=real(t).then(r=>{if(!r.ok)throw Error(t);return r.arrayBuffer()}).catch(e=>{delete got[t];throw e}).finally(()=>setTimeout(()=>delete got[t],2e4))),n=new DataView(b).getUint32(0,true);let o=4+n;for(const[a,z,s]of JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)))){if(a==u){const p=new Blob([new Uint8Array(b,o,z)],{type:/webp$/.test(u)?'image/webp':/jpg$/.test(u)?'image/jpeg':'image/png'});return s?new Response(p.stream().pipeThrough(new DecompressionStream('deflate'))).blob():p}o+=z}return null};
window.fetch=async(u,o)=>{u=near(u);if(!at(u))return real(u,o);const b=await part(u);return b?new Response(b):new Response('',{status:404})};
const P=HTMLImageElement.prototype,D=Object.getOwnPropertyDescriptor(P,'src');Object.defineProperty(P,'src',{...D,set(u){u=near(u);if(!at(u))return D.set.call(this,u);part(u).then(b=>{if(!b)throw 0;const x=URL.createObjectURL(b);this.addEventListener('load',()=>URL.revokeObjectURL(x),{once:true});D.set.call(this,x)}).catch(()=>this.dispatchEvent(new Event('error')))}})}</script>
""".replace("BASE_", "|".join(map(re.escape, BASE))).replace("LITE_", json.dumps(lite))
assert h.count("<head>") == 1
(out / "stage.html").write_text(h.replace("<head>", "<head>" + SHIM), encoding="utf-8")
fs = [f for f in out.rglob("*") if f.is_file()]
print(len(fs), "files,", round(sum(f.stat().st_size for f in fs) / 1e6, 1), "MB")
print("full 3D rock on", len(full) - len(lite), "of", len(full), "squares; the nearest without it is", round(min((d for d, f in full if f.name.replace("-cliff.bin", "") in lite), default=0)), "m from a named spot")
